"""Lê o preço público de cada produto nas páginas das lojas e escreve prices.json.
Só abre páginas de produto (permitidas no robots.txt), uma de cada vez e com pausa."""
import datetime, gzip, html, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = 'TachoADois/1.0 (app pessoal; +https://github.com/LeviSoft-0/tacho-a-dois)'
STORES = ['Continente', 'Pingo Doce', 'Auchan', 'Mercadona', 'Lidl', 'Aldi', 'Intermarché']  # mesma ordem da app
C, P, A = 'https://www.continente.pt/produto/', 'https://www.pingodoce.pt/home/produtos/', 'https://www.auchan.pt/pt/'
LEG = P + 'frutas-e-vegetais/vegetais/'
MER = P + 'mercearia/'
AL, AM = A + 'produtos-frescos/legumes/', A + 'alimentacao/mercearia/'
# id: (modo, mínimo, máximo aceitável, páginas). Fica o mais barato de cada loja.
# modos: kg (por kg ou litro), 100g, duzia, lata (preço da embalagem), un (à unidade), banana (0,2 kg)
ITEMS = {
 'frango': ('kg', 1.5, 4.5, [C+'frango-inteiro-com-miudos-continente-8780471.html', C+'frango-inteiro-com-miudos-continente-8220653.html', P+'talho/aves/frango/frango-inteiro-com-miudos-nosso-talho-378378.html', P+'talho/aves/frango/frango-inteiro-com-miudos-embalado-nosso-talho-378379.html', A+'produtos-frescos/talho/frango-e-galinha/frango-inteiro-com-miudos-em-saco-auchan-kg/2696374.html', A+'produtos-frescos/talho/frango-e-galinha/frango-inteiro-auchan-sem-miudos-kg/3549163.html']),
 'ovos': ('duzia', 1.5, 6, [C+'ovos-de-solo-classe-m-continente-7284496.html', C+'ovos-de-solo-classe-m-continente-6455524.html', P+'as-nossas-marcas/pingo-doce/ovos-de-solo-classe-m-pingo-doce-889028.html', P+'as-nossas-marcas/pingo-doce/ovos-de-solo-classe-m-pingo-doce-889027.html', A+'alimentacao/produtos-lacteos/ovos/ovos-galinhas-criadas-no-solo/ovos-galinhas-solo-auchan-classe-m-12un/3931445.html', A+'alimentacao/produtos-lacteos/ovos/ovos-galinhas-criadas-no-solo/ovos-galinhas-solo-auchan-classe-m-24un/446856.html']),
 'batata': ('kg', .4, 2.5, [C+'batata-branca-continente-7577946.html', C+'batata-branca-continente-5454781.html', C+'batata-vermelha-continente-7577954.html', LEG+'batatas-cebolas-e-alhos/batata-branca-embalada-nossa-fruta-e-legumes-694769.html', LEG+'batatas-cebolas-e-alhos/batata-vermelha-embalada-nossa-fruta-e-legumes-910262.html', LEG+'batatas-cebolas-e-alhos/batata-branca-a-granel-nossa-fruta-e-legumes-690986.html', AL+'batatas-alho-e-cebola/batata-auchan-5-kg/3483252.html', AL+'batatas-alho-e-cebola/batata-branca-auchan-3-kg/3858440.html', AL+'batatas-alho-e-cebola/batata-para-cozer-auchan-3kg/3482966.html']),
 'arroz': ('kg', .6, 3, [C+'arroz-agulha-continente-6927230.html', C+'arroz-agulha-pack-poupanca-continente-8252351.html', MER+'arroz-massa-e-leguminosas/arroz/arroz-agulha-uruguai-pingo-doce-967454.html', MER+'arroz-massa-e-leguminosas/arroz/arroz-agulha-europa-pingo-doce-651178.html', AM+'arroz-e-massa/arroz/arroz-agulha-auchan-extra-longo-suriname-1kg/4080842.html', AM+'arroz-e-massa/arroz/arroz-agulha-auchan-extra-longo-branqueado-1kg/1193801.html', AM+'arroz-e-massa/arroz/arroz-agulha-vida-auchan-extra-longo-branqueado-cultivamos-o-bom1kg/1105426.html']),
 'farinha': ('kg', .3, 2, [C+'farinha-de-trigo-t65-sem-fermento-continente-7442081.html', C+'farinha-de-trigo-t55-sem-fermento-continente-2388667.html', C+'farinha-de-trigo-t65-sem-fermento-pack-poupanca-continente-7557692.html', MER+'farinha-fermento-e-acucar/farinha-fermento-e-pao-ralado/farinha-de-trigo-tipo-55-sem-fermento-pingo-doce-650222.html', MER+'farinha-fermento-e-acucar/farinha-fermento-e-pao-ralado/farinha-de-trigo-tipo-65-sem-fermento-espiga-11006.html', AM+'farinha/farinha-trigo/farinha-de-trigo-t55-auchan-1kg/4039834.html', AM+'farinha/farinha-trigo/farinha-de-trigo-polegar-sem-fermento-para-usos-culinarios-1kg/3438705.html']),
 'grao': ('kg', 1, 6, [C+'grao-de-bico-continente-3795692.html', C+'grao-de-bico-continente-2733489.html', MER+'arroz-massa-e-leguminosas/leguminosas/grao-de-bico-seco-pingo-doce-906319.html', AM+'conservas/vegetais-secos/grao-de-bico-seco-auchan-500g/4042208.html', AM+'conservas/vegetais-secos/grao-auchan-seco-500g/387451.html']),
 'frade': ('kg', 1, 6, [C+'feijao-frade-continente-7690852.html', MER+'arroz-massa-e-leguminosas/leguminosas/feijao-frade-seco-pingo-doce-906316.html', AM+'conservas/vegetais-secos/feijao-frade-seco-auchan-500g/4042200.html']),
 'atum': ('lata', .5, 2.2, [C+'atum-em-oleo-piteu-6470303.html', C+'atum-em-oleo-tritao-8613074.html', C+'atum-posta-em-oleo-vegetal-continente-8061421.html', C+'atum-posta-em-oleo-vegetal-continente-7241158.html', MER+'conservas/atum/atum-posta-em-oleo-pingo-doce-753720.html', MER+'conservas/atum/atum-posta-em-oleo-pingo-doce-649509.html', MER+'conservas/atum/atum-em-oleo-homem-do-leme-920840.html', AM+'conservas/atum/atum-polegar-em-oleo-110-%2872%29g/3877262.html', AM+'conservas/atum/atum-posta-auchan-em-oleo-120-%2878%29-g/3871046.html']),
 'leite': ('kg', .5, 1.6, [C+'leite-uht-meio-gordo-continente-8504295.html', C+'leite-uht-meio-gordo-continente-7062996.html', C+'leite-uht-meio-gordo-continente-8952652.html', P+'leite-e-bebidas-vegetais/leite/leite-meio-gordo-e-gordo%E2%80%8B/leite-uht-meio-gordo-pingo-doce-48150.html', A+'alimentacao/produtos-lacteos/leites/leite-uht/leite-uht-auchan-meio-gordo-1l/3010403.html', A+'campanhas/super-poupanca/super-poupanca-3/leite-uht-meio-gordo-auchan-1l/3992934.html']),
 'iogurte': ('kg', .9, 4, [C+'iogurte-natural-continente-6804954.html', P+'iogurtes-e-sobremesas/iogurtes/iogurtes-naturais%E2%80%8B/iogurte-natural-pack-8-pingo-doce-969872.html', P+'iogurtes-e-sobremesas/iogurtes/iogurtes-naturais%E2%80%8B/iogurte-magro-natural-pingo-doce-431961.html', A+'alimentacao/produtos-lacteos/iogurtes/magros-e-naturais/iogurte-auchan-natural-8x125g/1042304.html']),
 'cebola': ('kg', .5, 3, [C+'cebola-continente-5063153.html', C+'cebola-zero-desperdicio-continente-3618608.html', AL+'batatas-alho-e-cebola/cebola-kg/21946.html', AL+'batatas-alho-e-cebola/cebola-auchan-2-kg/3653518.html']),
 'cenoura': ('kg', .4, 2.5, [C+'cenoura-continente-2885107.html', C+'cenoura-continente-5063155.html', LEG+'cenouras-couves-e-brocolos/cenoura-nossa-fruta-e-legumes-515982.html', LEG+'cenouras-couves-e-brocolos/cenoura-nossa-fruta-e-legumes-638809.html', LEG+'cenouras-couves-e-brocolos/cenoura-embalada-os-nossos-frescos-906668.html', AL+'abobora-cenoura-e-alho-frances/cenoura-auchan-cultivamos-o-bom-kg/3374234.html']),
 'couve': ('kg', .5, 4, [C+'couve-lombarda-saboia-continente-2076771.html', C+'couve-portuguesa-penca-continente-2076774.html', LEG+'cenouras-couves-e-brocolos/couve-portuguesa-nossa-fruta-e-legumes-56575.html', LEG+'cenouras-couves-e-brocolos/couve-lombarda-nossa-fruta-e-legumes-587388.html', AL+'couves-brocolos-e-espinafres/couve-portuguesa-kg/22005.html', AL+'couves-brocolos-e-espinafres/couve-lombarda-auchan-kg/4009914.html']),
 'tomate': ('kg', .8, 4.5, [C+'tomate-redondo-continente-2076841.html', C+'tomate-chucha-continente-2076838.html', LEG+'tomates-pepinos-e-pimentos/tomate-redondo-70%2F95-nossa-fruta-e-legumes-32816.html', AL+'tomate-pepino-e-pimentos/tomate-kg/294878.html', AL+'tomate-pepino-e-pimentos/tomate-chucha-kg/234040.html']),
 'alface': ('un', .4, 3, [C+'alface-frisada-continente-2647366.html', C+'alface-lisa-continente-6579810.html', LEG+'alfaces/alface-frisada-embalada-pingo-doce-262753.html', LEG+'alfaces/alface-lisa-embalada-pingo-doce-921121.html', AL+'alface-e-agriao/alface-frisada-kg/233974.html', AL+'alface-e-agriao/alface-frisada-kg-produto-local/22036.html']),
 'fruta': ('banana', .1, .6, [C+'banana-continente-2597619.html', P+'frutas-e-vegetais/frutas/fruta-da-epoca/banana-importada-nossa-fruta-e-legumes-43218.html', A+'produtos-frescos/fruta/banana-e-frutos-tropicais/banana-del-monte-kg/234229.html']),
 'alho': ('kg', 2, 14, [C+'alho-seco-continente-8448252.html', C+'alho-seco-continente-4599477.html', C+'alho-seco-continente-5104239.html', LEG+'batatas-cebolas-e-alhos/alho-seco-nossa-fruta-e-legumes-906848.html', LEG+'batatas-cebolas-e-alhos/alho-seco-embalado-os-nossos-frescos-930853.html', AL+'batatas-alho-e-cebola/alho-seco-auchan-kg/3482536.html', AL+'batatas-alho-e-cebola/alho-seco-auchan-400g/3482479.html']),
 'oleo': ('kg', .9, 4, [C+'oleo-alimentar-continente-5045342.html', C+'oleo-alimentar-gesi-4603911.html', MER+'azeite-oleo-e-vinagre/oleo/oleo-alimentar-pingo-doce-922815.html', MER+'azeite-oleo-e-vinagre/oleo/oleo-alimentar-pingo-doce-884221.html', AM+'azeite-oleo-e-vinagre/oleo-girassol-amendoim-e-vegetal/oleo-alimentar-auchan-1l/3994247.html']),
 'sal': ('kg', .15, 2, [C+'sal-fino-continente-5621157.html', C+'sal-grosso-continente-5621031.html', C+'sal-marinho-grosso-continente-8645306.html', MER+'temperos-e-molhos/sal/sal-fino-pingo-doce-1805.html', MER+'temperos-e-molhos/sal/sal-grosso-pingo-doce-1960.html', AM+'sal-ervas-e-temperos/sal/sal-marinho-polegar-1-kg/3427047.html', AM+'sal-ervas-e-temperos/sal/sal-marinho-auchan-grosso-1kg/4055031.html']),
 'fermento': ('100g', .5, 9, [C+'fermento-de-padeiro-continente-8785678.html', C+'fermento-de-padeiro-fermipan-5053383.html', MER+'farinha-fermento-e-acucar/farinha-fermento-e-pao-ralado/fermento-de-padeiro-em-po-fermipan-924371.html', AM+'leite-condensado-e-preparado-para-bolos/aromas-fermento-e-corantes/fermento-fermipan-44g/1149042.html']),
 'aveia': ('kg', .8, 5, [C+'flocos-de-aveia-finos-continente-equilibrio-9001945.html', C+'flocos-aveia-finos-integral-pack-poupanca-continente-equilibrio-7246729.html', P+'bolachas-cereais-e-guloseimas/cereais-barras-e-bolsas-de-fruta/cereais-linha-e-fibra/flocos-aveia-finos-integral-pingo-doce-967450.html', P+'bolachas-cereais-e-guloseimas/cereais-barras-e-bolsas-de-fruta/cereais-linha-e-fibra/flocos-de-aveia-integral-finos-pingo-doce-1011748.html', AM+'cereais-e-barras/flocos-cereais/flocos-de-aveia-auchan-finos-e-integrais-1-kg/3910508.html', AM+'cereais-e-barras/flocos-cereais/flocos-de-aveia-auchan-finos-e-integrais-500g/3910503.html']),
 'carne': ('kg', 5, 20, [C+'preparado-de-carne-picada-mista-continente-7993967.html', C+'preparado-de-carne-picada-mista-continente-8442977.html', P+'talho/especialidades-picados-e-salsichas/carne-picada-mista-pingo-doce-1001449.html', A+'produtos-frescos/talho/hamburgueres-e-carne-picada/preparado-de-carne-picada-de-bovino-1kg/3667063.html']),
 'queijo': ('kg', 5, 16, [C+'queijo-flamengo-fatiado-continente-2888438.html', C+'queijo-flamengo-fatiado-continente-6184775.html', P+'charcutaria-e-queijos/queijos/queijo-fatiado-e-bola%E2%80%8B/queijo-flamengo-fatiado-pingo-doce-996980.html', P+'charcutaria-e-queijos/queijos/queijo-fatiado-e-bola%E2%80%8B/queijo-flamengo-fatiado-pingo-doce-900685.html', A+'produtos-frescos/queijaria/queijo-fatiado-e-barra/queijo-flamengo-polegar-fatias-400gr/3704359.html']),
 'vinagre': ('kg', .4, 4, [C+'vinagre-de-vinho-branco-continente-2004658.html', C+'vinagre-de-vinho-tinto-continente-2649341.html', MER+'azeite-oleo-e-vinagre/vinagre/vinagre-de-vinho-branco-pingo-doce-648564.html', AM+'azeite-oleo-e-vinagre/vinagre/vinagre-auchan-de-vinho-branco-1l/847356.html']),
 'acucar': ('kg', .5, 2.5, [C+'acucar-branco-continente-8786957.html', C+'acucar-branco-continente-5038799.html', P+'as-nossas-marcas/pingo-doce/acucar-branco-pingo-doce-634839.html', MER+'farinha-fermento-e-acucar/acucar-e-adocante/acucar-branco-granulado-pingo-doce-643460.html', AM+'acucar-e-adocante/acucar/acucar-auchan-branco-granulado-1kg/4002514.html', AM+'acucar-e-adocante/acucar/acucar-auchan-branco-granulado-1kg/4002491.html']),
}
NUM = r'(\d+)\s*[.,]\s*(\d{1,2})'
val = lambda m: float(f'{m[1]}.{m[2]}')

def get(url):
    for tent in range(2):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'pt-PT'}), timeout=40).read()
            return (gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b).decode('utf8', 'replace')
        except Exception as e:
            err = e; time.sleep(4)
    print('  falhou', url, err); return ''

def pack(text):
    """tamanho da embalagem em kg ou litros"""
    m = re.search(r'(\d+)\s*x\s*(\d+(?:[.,]\d+)?)\s*(kg|gr?|cl|ml|lt?)\b', text, re.I)
    n = 1
    if m: n, m = int(m[1]), (m[2], m[3])
    else:
        m = re.search(r'(\d+(?:[.,]\d+)?)\s*(kg|gr?|cl|ml|lt?)\b', text, re.I)
        if not m: return None
        m = (m[1], m[2])
    f = {'k': 1, 'g': .001, 'c': .01, 'm': .001, 'l': 1}[m[1][0].lower()]
    return n * float(m[0].replace(',', '.')) * f or None

def parse(t, mode):
    h = t.find('<h1')
    if h < 0: return None
    body = re.sub(r'<(script|style|svg)\b.*?</\1>', ' ', t[h:h+120000], flags=re.S)
    x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', ' ', body))).strip()
    name = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', ' ', re.search(r'<h1.*?</h1>', t[h:h+5000], re.S)[0]))).strip()
    x = re.split(r'Quantidade no carrinho|Quantidade máxima|Deixe-nos uma nota|Adicionar nota|Produtos relacionados', x)[0][:2500]
    if re.search(r'schema.org/(OutOfStock|Discontinued)', t): return None
    ld = re.search(r'"offers":\{.*?"price":"?([\d.]+)', t, re.S)
    unit = {m[3].lower()[0]: val(m) for m in reversed(list(re.finditer(NUM + r'\s*€\s*/\s*(kg|lt|l|un)\b', x, re.I)))}
    packs = [val(m) for m in re.finditer(NUM + r'\s*€(?!\s*/)', x)]
    price = float(ld[1]) if ld else (packs[-1] if packs else None)
    per = unit.get('k') or unit.get('l')
    if mode in ('kg', '100g', 'banana'):
        if not per:
            size = pack(x.split('€')[0][len(name):]) or pack(name)
            per = price / size if price and size else None
        if not per: return None
        return name, per * {'kg': 1, '100g': .1, 'banana': .2}[mode]
    if mode == 'lata':
        size = pack(name) or pack(x.split('€')[0][len(name):])
        return (name, price) if price and (not size or size < .16) else None
    if mode == 'duzia':
        m = re.search(r'(\d+)\s*un\b', name + ' ' + x.split('€')[0], re.I)
        return (name, price / int(m[1]) * 12) if price and m and int(m[1]) >= 6 else None
    return (name, unit.get('u') or price) if (unit.get('u') or price) and not (per and not unit.get('u')) else None

def store_of(u): return 'Continente' if 'continente.pt' in u else 'Pingo Doce' if 'pingodoce.pt' in u else 'Auchan'

def run(store):
    out = []
    for i, (mode, lo, hi, urls) in ITEMS.items():
        best = None
        for u in urls:
            if store_of(u) != store: continue
            t = get(u); time.sleep(1.5)
            try: r = parse(t, mode) if t else None
            except Exception as e: print('  erro', u, e); r = None
            ok = r and lo <= r[1] <= hi
            print(f'{store:10} {i:9} {"%.2f" % r[1] if r else "--":>6} {"" if ok else "IGNORADO"} {r[0] if r else u.split("/")[-1]}', flush=True)
            if ok and (not best or r[1] < best[1]): best = (r[0], r[1], u)
        if best: out.append((i, *best))
    return store, out

def main():
    old = json.load(open('prices.json', encoding='utf8')) if os.path.exists('prices.json') else {'web': {}}
    age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(old['at'])).total_seconds() / 3600 if old.get('at') else 99
    if age < 3.5 and not os.environ.get('FORCAR'): return print(f'preços com {age:.1f} h: ainda recentes')
    web, today, n = old['web'], datetime.date.today().isoformat(), 0
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(run, ['Continente', 'Pingo Doce', 'Auchan']))
    for store, rows in res:
        for i, name, p, url in rows:
            k, p = f'{i}__{STORES.index(store)}', round(p, 2); o = web.get(k, {})
            d = {'v': [p, today, 0], 'n': name[:70], 'url': url, 'doubt': 0}
            if o.get('v') and abs(o['v'][0] - p) > .004: d.update(prev=o['v'][0], chg=today)
            elif o.get('prev'): d.update(prev=o['prev'], chg=o['chg'])
            web[k] = d; n += 1
    print('preços lidos:', n)
    if n < 15: sys.exit('Poucos preços lidos: mantenho os anteriores.')
    json.dump({'at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 'web': dict(sorted(web.items()))}, open('prices.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

main()
