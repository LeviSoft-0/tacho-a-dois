import urllib.request,re,urllib.robotparser,gzip
UA='TachoADois/1.0 (app pessoal; +https://github.com/LeviSoft-0/tacho-a-dois)'
def get(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept-Language':'pt-PT','Accept':'text/html'}),timeout=30);return r.status,r.read().decode('utf8','replace')
    except Exception as e:return str(e),''
for h in['www.continente.pt','www.auchan.pt','www.pingodoce.pt','www.mercadona.pt','www.lidl.pt','www.aldi.pt','www.intermarche.pt']:
    s,t=get(f'https://{h}/robots.txt');print('=====ROBOTS',h,s);print(t[:1800])
for u in['https://www.continente.pt/pesquisa/?q=arroz+agulha','https://www.continente.pt/produto/oleo-alimentar-continente-5045342.html','https://www.auchan.pt/pt/produtos-frescos/legumes/','https://www.auchan.pt/pt/pesquisa?q=arroz+agulha','https://www.pingodoce.pt/home/produtos/talho/aves/frango','https://www.pingodoce.pt/home/produtos/talho/aves/frango/frango-inteiro-com-miudos-nosso-talho-378378.html']:
    s,t=get(u);print('=====PAGE',u,s,len(t))
    for m in list(re.finditer(r'application/ld\+json[^>]*>(.*?)</script>',t,re.S))[:3]:print('LD',m[1][:700].replace('\n',' '))
    for k in['tile-impression','data-gtm','"price"','€/kg','€ /Kg','/Kg','sales']:
        i=t.find(k);print('--',k,t.count(k),repr(t[max(0,i-250):i+350]) if i>=0 else '')
