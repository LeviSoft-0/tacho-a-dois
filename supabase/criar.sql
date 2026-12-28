-- Tacho a Dois: colar tudo no SQL Editor do Supabase e carregar em Run.
-- No fim aparece o código da casa. Guardem-no: é a chave dos vossos dados.
create sequence if not exists public.tacho_rev;
create table if not exists public.tacho_casas (casa text primary key);
create table if not exists public.tacho_docs (
  casa text not null references public.tacho_casas on delete cascade,
  col text not null, id text not null, val jsonb,
  rev bigint not null default nextval('public.tacho_rev'),
  primary key (casa, col, id));
create index if not exists tacho_docs_rev on public.tacho_docs (casa, rev);

-- Ninguém lê nem escreve nas tabelas diretamente: só pela função, e só com o código.
alter table public.tacho_casas enable row level security;
alter table public.tacho_docs enable row level security;
revoke all on public.tacho_casas, public.tacho_docs from public, anon, authenticated;
revoke all on sequence public.tacho_rev from public, anon, authenticated;

create or replace function public.tacho_sync(p_code text, p_since bigint default 0, p_docs jsonb default '[]')
returns jsonb language plpgsql security definer set search_path = '' as $$
declare h text := encode(sha256(convert_to(upper(regexp_replace(coalesce(p_code, ''), '[^0-9A-Za-z]', '', 'g')), 'UTF8')), 'hex');
begin
  if not exists (select 1 from public.tacho_casas c where c.casa = h) then
    raise exception 'codigo errado' using errcode = '28000'; end if;
  if jsonb_typeof(p_docs) <> 'array' or jsonb_array_length(p_docs) > 500 or pg_column_size(p_docs) > 1000000 then
    raise exception 'pedido demasiado grande' using errcode = '22023'; end if;
  perform pg_advisory_xact_lock(hashtext(h));
  insert into public.tacho_docs (casa, col, id, val)
    select distinct on (d->>'c', d->>'i') h, d->>'c', d->>'i', nullif(d->'v', 'null'::jsonb)
    from jsonb_array_elements(p_docs) d
    where d->>'c' ~ '^[a-z]{1,20}$' and d->>'i' ~ '^[\w-]{1,80}$'
  on conflict (casa, col, id) do update set val = excluded.val, rev = nextval('public.tacho_rev');
  return (select jsonb_build_object('rev', greatest(p_since, coalesce(max(t.rev), 0)),
      'docs', coalesce(jsonb_agg(jsonb_build_object('c', t.col, 'i', t.id, 'v', t.val)), '[]'::jsonb))
    from public.tacho_docs t where t.casa = h and t.rev > p_since);
end $$;
revoke all on function public.tacho_sync(text, bigint, jsonb) from public;
grant execute on function public.tacho_sync(text, bigint, jsonb) to anon, authenticated;

with novo as (select upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 12) || substr(replace(gen_random_uuid()::text, '-', ''), 1, 4)) as k),
     grava as (insert into public.tacho_casas select encode(sha256(convert_to(k, 'UTF8')), 'hex') from novo returning 1)
select substr(k,1,4)||'-'||substr(k,5,4)||'-'||substr(k,9,4)||'-'||substr(k,13,4) as "CÓDIGO DA CASA" from novo, grava;
