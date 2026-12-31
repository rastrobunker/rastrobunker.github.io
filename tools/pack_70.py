"""70 publicaciones variadas para Búnker 3 y 70 para Gaby (30-dic): lo nuevo + Soluto + piezas que les faltan, mezcladas.
Lo que no entra queda en tools/pendientes_<vendedor>.json para combinarlo con los próximos lotes."""
import json,re,os,collections,subprocess,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s=open('index.html',encoding='utf-8').read();k='const PRODUCTOS_INICIALES = '
P,_=json.JSONDecoder().raw_decode(s,s.index(k+'[')+len(k));C={p['codigo']:p for p in P};vj=json.load(open('vendidos.json'))['d']
def leer(f):
    t=open(f,encoding='utf-8').read();a=t.index('const D=')+8;return json.JSONDecoder().raw_decode(t,a)[0]
viva=lambda x:x['c'] not in C or not(C[x['c']]['vendido'] or vj.get(x['c'],0)>=(C[x['c']].get('cantidad') or 1))
es_sol=lambda x:'soluto/' in x['i'] or x['c'].startswith(('RH-','SOLUTO'))
es_mot=lambda x:x['c'] in C and C[x['c']]['categoria']=='Motor de Ventilador'
cat=lambda x:'Soluto' if es_sol(x) else C[x['c']]['categoria'];carro=lambda x:'Soluto' if es_sol(x) else C[x['c']]['marca']+C[x['c']]['modelo'].split()[0].upper()
def variar(L):
    """reparte cada categoría a lo largo de la lista y evita dos seguidas de la misma categoría o del mismo carro"""
    g=collections.defaultdict(list)
    for x in L:g[cat(x)].append(x)
    q=[x for *_,x in sorted((((i+.5)/len(l),c,i,x) for c,l in g.items() for i,x in enumerate(l)),key=lambda z:z[:3])];o=[]
    while q:
        n=next((i for i,x in enumerate(q) if not o or(cat(x)!=cat(o[-1]) and carro(x)!=carro(o[-1]))),None)
        if n is None:n=next((i for i,x in enumerate(q) if cat(x)!=cat(o[-1])),0)
        o.append(q.pop(n))
    return o
def escoge(L,n,ya):
    """n piezas dando turno a las categorías que menos hay"""
    u=collections.Counter(cat(x) for x in ya);L=list(L);o=[]
    while len(o)<n and L:
        x=min(L,key=lambda x:(u[cat(x)],L.index(x)));L.remove(x);o.append(x);u[cat(x)]+=1
    return o,L
def pagina(D,PRE,NOM,PACK,arch):
    for x in D:
        if es_sol(x):x['k']=1
    t=open('tools/pack_plantilla.html',encoding='utf-8').read();a=t.index('const D=')+8;_,e=json.JSONDecoder().raw_decode(t,a)
    h=t[:a]+json.dumps(D,ensure_ascii=False)+t[e:]
    h=h.replace('Gaby',NOM).replace('lote 27-dic + 40 variadas (69 piezas)',f'{len(D)} publicaciones · variadas 30-dic').replace('GB-lote27dic',f'{PRE}-{PACK}').replace('lote 27-dic','variadas 30-dic')
    assert f'rb-facil-{PRE}-{PACK}' in h and 'SIN-REPETIR' in h;open(arch,'w',encoding='utf-8').write(h)
def guarda(L,f):json.dump(L,open(f,'w',encoding='utf-8'),ensure_ascii=False)
MOT=8
# Gaby
hoy=[x for x in leer('pub/GB-lote28dic.html') if viva(x)];pend=[x for x in json.load(open('tools/pendientes_gaby.json',encoding='utf-8')) if viva(x)]
m=[x for x in hoy if es_mot(x)];van=[x for x in hoy if not es_mot(x)]+m[:MOT];resto=m[MOT:]+[x for x in pend if es_mot(x)]
ex,q=escoge([x for x in pend if not es_mot(x)],70-len(van),van);G=variar(van+ex);guarda(resto+q,'tools/pendientes_gaby.json');pagina(G,'GB','Gaby','30dic70','pub/GB-lote28dic.html')
# Búnker 3
hoy=[x for x in leer('pub/B3-lote30dic.html') if viva(x)];m=[x for x in hoy if es_mot(x)]
van=[x for x in hoy if not es_mot(x)]+m[:MOT]+[x for x in leer('pub/B3-soluto30dic.html') if viva(x)]
n=70-len(van);subprocess.run([sys.executable,'tools/pack_variadas.py','B3','x','30-dic',f'--n={n}','--json=/tmp/b3v.json'],check=True)
ex=json.load(open('/tmp/b3v.json',encoding='utf-8'))
for x in ex:x['z']=1.045;x['e']='Nuevo' if 'NEW' in C[x['c']]['condicion'] else 'Usado'
B=variar(van+ex);guarda(m[MOT:],'tools/pendientes_b3.json');pagina(B,'B3','Búnker Nº3','30dic70','pub/B3-lote30dic.html')
t=open('pub/lote30dic.html',encoding='utf-8').read()
t=re.sub(r'(Búnker Nº3<small>WhatsApp [\d-]+ · ).*?</small>',rf'\g<1>{len(B)} publicaciones variadas</small>',t);t=re.sub(r'(Gaby<small>WhatsApp [\d-]+ · ).*?</small>',rf'\g<1>{len(G)} publicaciones variadas</small>',t)
open('pub/lote30dic.html','w',encoding='utf-8').write(t)
for n,L in(('GABY',G),('B3',B)):
    cs=[x['r'] for x in L];assert len(cs)==len(set(cs))==70,len(cs);cc=[x['c'] for x in L if not es_sol(x)];assert len(cc)==len(set(cc))
    print(n,len(L),collections.Counter(cat(x) for x in L).most_common());print([x['c'] for x in L])
print('quedan gaby',len(resto+q),'b3',len(m[MOT:]))
