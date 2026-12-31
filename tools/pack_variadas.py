"""Pack 'publicar fácil' variado para un vendedor, según lo que más se vende.
Uso: python3 tools/pack_variadas.py GB lote28dic 28-dic  (parte de la página anterior del vendedor, ver BASE)"""
import json,re,sys,collections,os,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRE,PACK,FECHA=sys.argv[1:4]
V={'GB':('Gaby','6512-0680','B'),'B3':('Búnker Nº3','6160-1991','A')}; NOM,WA,ST=V[PRE]
BASE='tools/pack_plantilla.html'
s=open('index.html',encoding='utf-8').read();k='const PRODUCTOS_INICIALES = '
P,_=json.JSONDecoder().raw_decode(s,s.index(k+'[')+len(k)); C={p['codigo']:p for p in P}
mk=json.load(open('marketplace.json')); vj=json.load(open('vendidos.json'))['d']
fi=open('fotos-idx.js',encoding='utf-8').read(); FM=json.loads(fi[len('RB_FOTOS('):fi.rindex(')')])
src=open('tools/packs7dic.py',encoding='utf-8').read()
exec(src[src.index('UP={'):src.index("logo=Image")])   # veh, pieza, lado, titulo
QUOTA={'Lámpara Delantera':9,'Defensa Delantera':8,'Parrilla':7,'Defensa Trasera':4,'Lámpara Trasera':4,'Flare':3,'Cover de Alógena':2,'Marco de Radiador':2,'Retrovisor':2,'Guardafango':2,'Halógenas / Faros antiniebla':2,'Cubrepolvo':1,'Tapa de Baúl':1,'Capó':1,'Puerta':1,'Refuerzo Delantero':1}
# foto mala, cinta al revés o dato en duda (28-dic): quitar de aquí cuando se arregle
FOTO={'DT127','730','101','723','134','148','832','HA070','CH005','CH113','RV021','LT051','CH036','RV004','LT059','HA073','CH037','LT063','CH063','HA014','HA100','RV022','DT080','DDI010','TM021','HA057','HA101'}
EXC={'878','860','DT270','DT271','112','LT100'}|FOTO|{t['codigo'] for t in json.load(open('tools/codigos_tareas.json'))}
MALO=re.compile(r'solo sirve|rajad|quebrad|rot[ao]\b|partid|no enciende|dañad|falta|sin foco|detalle|reparad|incomplet',re.I)
def mod(p): return re.sub(r'[^A-Z0-9]+',' ',(p['modelo'] or '').upper()).split()[:2]
def key(p): return (p['marca'],tuple(mod(p)),p['categoria'],p['lado'])
APARTE=set(json.load(open('tools/publicadas_aparte.json')).get(NOM,[]))  # publicadas por Chrome, fuera de marketplace.json (tabla publicaciones)
def suya(c): return c in APARTE or any(x['vendedor']==NOM for x in mk['piezas'].get(c,[]))
ventas=collections.Counter((C[c]['marca'],mod(C[c])[0] if mod(C[c]) else '') for c in vj if c in C)
marcas=collections.Counter(C[c]['marca'] for c in vj if c in C)
usadas={key(C[c]) for c in set(mk['piezas'])|APARTE if c in C and suya(c)}
OTROS=set()
for a in sys.argv[4:]:
    if a.startswith('--sin='):
        z=open(a[6:],encoding='utf-8').read(); OTROS|={q['c'] for q in json.JSONDecoder().raw_decode(z,z.index('const D=')+8)[0]}
FIJAS=[c for a in sys.argv[4:] if a.startswith('--con=') for c in a[6:].split(',')]
def ok(p):
    if p['codigo'] in OTROS: return False
    if p['categoria']=='Lámpara Trasera' and p['lado'] not in ('LH','RH'): return False
    if p['vendido'] or p['codigo'] in vj or p['codigo'] in EXC or suya(p['codigo']) or str(p['id']) not in FM: return False
    if not p['precio'] or not p['anio'] or MALO.search(p.get('detalle') or ''): return False
    return not (p['categoria']=='Lámpara Delantera' and 'PRADO' in p['modelo'].upper())
pool=collections.defaultdict(list)
for p in P:
    if ok(p): pool[p['categoria']].append(p)
sel=[C[c] for c in FIJAS];porv=collections.Counter()
for cat,n in QUOTA.items():
    n=max(0,n-sum(C[c]['categoria']==cat for c in FIJAS))
    puesto=set();L=pool[cat]
    while n:
        def pt(p):
            m0=(p['marca'],mod(p)[0] if mod(p) else '')
            return (key(p) in usadas,-min(ventas[m0],8)*1.0-min(marcas[p['marca']],40)/20+4*porv[m0]+len({x['vendedor'] for x in mk['piezas'].get(p['codigo'],[])})*.4,p['codigo'])
        L2=[p for p in L if p['codigo'] not in puesto and not any(key(p)[:3]==key(q)[:3] for q in sel)]
        if not L2: break
        p=min(L2,key=pt); puesto.add(p['codigo']); sel.append(p); porv[(p['marca'],mod(p)[0] if mod(p) else '')]+=1; n-=1
N=next((int(a[4:]) for a in sys.argv[4:] if a.startswith('--n=')),50); TOT=max(50,N)
catv=collections.Counter(C[c]['categoria'] for c in vj if c in C)
cats=sorted(pool,key=lambda c:-catv[c]); usoc=collections.Counter(p['categoria'] for p in sel)
if '--ver' in sys.argv: print({c:len(pool[c]) for c in cats})
while len(sel)<TOT:
    antes=len(sel)
    for cat in cats:
        if len(sel)>=TOT or usoc[cat]>=QUOTA.get(cat,3)+3: continue
        L2=[p for p in pool[cat] if p not in sel and not any(key(p)[:3]==key(q)[:3] for q in sel)]
        if L2:
            p=min(L2,key=lambda p:(key(p) in usadas,-ventas[(p['marca'],mod(p)[0] if mod(p) else '')]+3*porv[(p['marca'],mod(p)[0] if mod(p) else '')],p['codigo']))
            sel.append(p);usoc[cat]+=1;porv[(p['marca'],mod(p)[0] if mod(p) else '')]+=1
    if len(sel)==antes: break
# mezclar categorías para que no salgan seguidas
g=collections.defaultdict(list)
for p in sel: g[p['categoria']].append(p)
orden=sorted(((i+.5)/len(l),c,i) for c,l in g.items() for i in range(len(l)))
sel=[g[c][i] for _,c,i in orden]; sel=[C[c] for c in FIJAS]+[p for p in sel if p['codigo'] not in FIJAS]; sel=sel[:N]
t=open(BASE,encoding='utf-8').read(); a=t.index('const D=')+8; old,e=json.JSONDecoder().raw_decode(t,a)
n0=max(int(x['ref'].split('-')[1]) for l in mk['piezas'].values() for x in l if x['ref'].startswith(PRE+'-'))
hoy=datetime.date.today().isoformat();D=[]
for i,p in enumerate(sel):
    ref=f'{PRE}-{n0+1+i}'; T=titulo(p,ST).replace('Cr-V','CR-V').replace('Hr-V','HR-V'); cond=COND.get(p['condicion'],'')
    if cond and pieza(p).startswith(FEM): cond=cond.replace('nuevo','nueva').replace('genérico','genérica')
    L=[T+'.','💬 Precio por mensaje: escríbenos y te lo damos al momento.','📸 Pídenos más fotos.']
    if cond: L.append(f'🔧 Condición: {cond}.')
    L.append(f"📅 Año: {p['anio']}.")
    if lado(p) and p['lado']!='LH/RH': L.append('↔️ Lado'+(' izquierdo.' if p['lado']=='LH' else ' derecho.'))
    if p.get('detalle') and not re.search(r'[$#]',p['detalle']): L.append('ℹ️ '+p['detalle'].strip())
    L+=['✅ Pieza revisada.',f"📲 WhatsApp {WA}: envíanos captura de esta publicación (código {p['codigo']}).",'🕗 Horario: 8:00 a. m. a 5:00 p. m.','📍 Búscanos en Waze como "Rastro Búnker".','🚗 Tenemos más de 4,000 piezas de carrocería: faros, defensas, capós, puertas, guardafangos, parrillas y más. Pregunta por la de tu carro.',f"Código: {p['codigo']} · Ref: {ref}"]
    D.append({'r':ref,'c':p['codigo'],'i':'../'+FM[str(p['id'])],'z':old[0]['z'],'t':T,'p':'1','d':'\n'.join(L),'w':WA})
    mk['piezas'].setdefault(p['codigo'],[]).append({'ref':ref,'vendedor':NOM,'fecha':hoy,'precio':p['precio']})
SJ=next((a[7:] for a in sys.argv[4:] if a.startswith('--json=')),None)
if SJ:   # solo entrega los anuncios (los usa pack_70.py), sin página
    json.dump(D,open(SJ,'w',encoding='utf-8'),ensure_ascii=False)
    if '--prueba' not in sys.argv: json.dump(mk,open('marketplace.json','w'),ensure_ascii=False)
    print(len(D),'anuncios'); sys.exit()
h=t[:a]+json.dumps(D,ensure_ascii=False)+t[e:]
h=h.replace('Gaby',NOM).replace('lote 27-dic + 40 variadas (69 piezas)',f'{len(D)} variadas {FECHA}').replace('GB-lote27dic',f'{PRE}-{PACK}').replace('lote 27-dic',f'variadas {FECHA}')
open(f'pub/{PRE}-{PACK}.html','w',encoding='utf-8').write(h)
if '--prueba' not in sys.argv: json.dump(mk,open('marketplace.json','w'),ensure_ascii=False)
for x in D: print(x['r'],x['c'],x['t'],'|',C[x['c']].get('detalle') or '',len(x['t']), 'IGUAL' if key(C[x['c']]) in usadas else '')
