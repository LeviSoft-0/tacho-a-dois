import urllib.request,re,gzip
UA='TachoADois/1.0 (app pessoal; +https://github.com/LeviSoft-0/tacho-a-dois)'
def get(u):
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60).read()
        return (gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b).decode('utf8','replace')
    except Exception as e:print('ERRO',u,e);return ''
K={'frango':'frango-inteiro|frango-c-miudos|frango-com-miudos|/frango-(kg|continente|auchan)','ovos':r'ovos[^/]*(classe-m|-m-)','batata':r'/batata-(branca|vermelha|para|nova|conservacao|auchan|continente|pingo|kg)','arroz':'arroz-agulha','farinha':'farinha[^/]*(t55|t65|tipo-55|tipo-65|trigo|usos)','grao':'/grao-(de-bico|bico)(?!.*cozid)','frade':'feijao-frade(?!.*cozid)','atum':'/atum[^/]*oleo','leite':'leite[^/]*meio-?gordo','iogurte':'/iogurte[^/]*natural','cebola':'/cebola-(nova|kg|continente|auchan|pingo|branca|granel|zero)','cenoura':'/cenoura-','couve':'/couve-(coracao|portuguesa|lombarda|penca)','tomate':'/tomate-(redondo|kg|salada|chucha|rama|granel)','alface':'/alface-(frisada|lisa|iceberg|kg)','fruta':'/banana-(continente|kg|importada|auchan|pingo|granel|da-am|del)','alho':'/alho-seco|/alho-','oleo':'/oleo-(alimentar|girassol|de-girassol|vegetal)','sal':'/sal-(marinho|grosso|fino|refinado)','fermento':'fermento[^/]*(padeiro|seco)|levedura','aveia':'flocos-(de-)?aveia','carne':'carne-picada|picado','queijo':'queijo-flamengo[^/]*fatia','vinagre':'/vinagre-(de-)?(vinho|branco)','acucar':'/acucar-(branco|granulado)'}
BR='continente|auchan|pingo-doce|polegar|nosso|nossa|equilibrio|gesi|kg|granel'
for root in['https://www.continente.pt/sitemap_index.xml','https://www.auchan.pt/sitemap_index.xml','https://www.pingodoce.pt/home/sitemap_index.xml']:
    maps=re.findall(r'<loc>(.*?)</loc>',get(root));print('=====',root,len(maps),maps[:12]);urls=set()
    for m in maps:
        if re.search('image|content|folder|receita|blog',m):continue
        urls|={x for x in re.findall(r'<loc>(.*?)</loc>',get(m)) if x.endswith('.html')}
    print('urls',len(urls))
    for k,r in K.items():
        l=sorted((u for u in urls if re.search(r,u) and not re.search('bio|sem-gluten|sem-lactose|cao|gato|pet|bebe',u)),key=lambda u:(not re.search(BR,u.split('/')[-2 if 'auchan.pt' in u else -1]),len(u)))
        print('##',k,len(l));[print(u.split('.pt',1)[1]) for u in l[:9]]
