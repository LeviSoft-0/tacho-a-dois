import urllib.request,re,gzip,html,time
UA='TachoADois/1.0 (app pessoal; +https://github.com/LeviSoft-0/tacho-a-dois)'
def get(u):
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60).read()
        return (gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b).decode('utf8','replace')
    except Exception as e:print('ERRO',u,e);return ''
K={'ovos':r'ovos[^/]*(classe-m|-m-)','arroz':'arroz-agulha','farinha':'farinha[^/]*(t55|t65|tipo-55|tipo-65|trigo)','grao':'/grao-','frade':'feijao-frade','atum':'/atum[^/]*oleo','leite':'leite[^/]*meio-?gordo','oleo':'/oleo-','sal':'/sal-','fermento':'fermento|levedura','aveia':'flocos[^/]*aveia|aveia[^/]*flocos','carne':'carne-picada|picada','vinagre':'/vinagre-','acucar':'/acucar-'}
urls=set()
for n in(0,1):urls|=set(re.findall(r'<loc>(.*?)</loc>',get(f'https://www.auchan.pt/sitemap_{n}-product.xml')))
for k,r in K.items():
    l=sorted((u for u in urls if re.search(r,u) and not re.search('bio|sem-gluten|sem-lactose|animal|bebe',u)),key=lambda u:(not re.search('auchan|polegar',u.split('/')[-2]),len(u)));print('##',k,len(l));[print(u.split('.pt',1)[1]) for u in l[:10]]
P='''https://www.continente.pt/produto/oleo-alimentar-continente-5045342.html
https://www.continente.pt/produto/frango-inteiro-com-miudos-continente-8780471.html
https://www.continente.pt/produto/ovos-de-solo-classe-m-continente-7284496.html
https://www.continente.pt/produto/alface-frisada-continente-2647366.html
https://www.continente.pt/produto/atum-em-oleo-tritao-8061419.html
https://www.auchan.pt/pt/produtos-frescos/legumes/batatas-alho-e-cebola/cebola-kg/21946.html
https://www.auchan.pt/pt/alimentacao/produtos-lacteos/iogurtes/magros-e-naturais/iogurte-auchan-natural-8x125g/1042304.html
https://www.pingodoce.pt/home/produtos/as-nossas-marcas/pingo-doce/ovos-de-solo-classe-m-pingo-doce-889027.html
https://www.pingodoce.pt/home/produtos/mercearia/azeite-oleo-e-vinagre/oleo/oleo-alimentar-pingo-doce-884221.html'''.split()
for u in P:
    t=get(u);time.sleep(1);t=re.sub(r'<(script|style)(?![^>]*ld\+json).*?</\1>','',t,flags=re.S);h=t.find('<h1');x=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t[h:h+14000])))
    print('=====',u);print(x[:900])
