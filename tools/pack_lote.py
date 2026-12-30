"""Publicaciones de un lote nuevo para varios vendedores (modo 'publicar fácil').
Los rines iguales van en UNA publicación con '(N disponibles)' para que Marketplace no las marque repetidas.
GABY: tools/pendientes_gaby.json guarda sus publicaciones ya armadas y sin mandar (con ref y ya anotadas en marketplace.json).
Con cada lote nuevo: lo nuevo primero + pendientes hasta ~50, quitando las vendidas, y sacar del json las que se manden."""
import json,re,os,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s=open('index.html',encoding='utf-8').read();k='const PRODUCTOS_INICIALES = '
P,_=json.JSONDecoder().raw_decode(s,s.index(k+'[')+len(k)); C={p['codigo']:p for p in P}
mk=json.load(open('marketplace.json',encoding='utf-8')); vj=json.load(open('vendidos.json'))['d']
fi=open('fotos-idx.js',encoding='utf-8').read(); FM=json.loads(fi[len('RB_FOTOS('):fi.rindex(')')])
src=open('tools/packs7dic.py',encoding='utf-8').read(); exec(src[src.index('UP={'):src.index("logo=Image")])
GR=[['RIN001','RIN002','RIN003','RIN004','RIN005','RIN006','RIN007','RIN016'],['RIN009','RIN011'],['RIN008','RIN012','RIN025'],['RIN022','RIN023','RIN024']]
resto={c for g in GR for c in g[1:]}; G={g[0]:g for g in GR}
LOTE=[p['codigo'] for p in P if 4117<=p['id']<=4159 and p['codigo'] not in resto and p['codigo'] not in vj and not p['vendido']]
rin=[c for c in LOTE if c.startswith('RIN')]; otras=[c for c in LOTE if not c.startswith('RIN')]
# mezclar: un rin cada tanto entre las demás piezas
def mezcla(a,b):
    L=[((i+.5)/len(a),0,c) for i,c in enumerate(a)]+[((i+.5)/len(b),1,c) for i,c in enumerate(b)]; return [c for _,_,c in sorted(L)]
MODR={'RIN008':('Nissan Maxima','2000-02','15x6, 5 huecos'),'RIN026':('Hyundai','','14x5, 4 huecos'),'RIN018':('Chevrolet N400','','14x5, 4 huecos'),'RIN029':('Toyota Land Cruiser','','18x7.5, 6 huecos'),'RIN014':('Kia Bongo 3 / K2700 / K2500','','14x5, 5 huecos')}
def tit(p,st):
    c=p['codigo']
    if p['categoria']!='Rin':
        if st!='C': return titulo(p,st)
        cond=COND.get(p['condicion'],''); return f"{veh(p).strip()} {p['anio']} - {pieza(p)}{lado(p)} {cond}".strip()
    d=p['detalle']; mat=re.match(r'Rin de (hierro|aluminio)',d).group(0); m=re.search(r'(\d\d(?:x[\d.]+)?)[JF]*, (\d) huecos',d)
    v,an,med=MODR.get(c,(veh(p).strip(),p['anio'],f'{m[1]}, {m[2]} huecos')); an=(' '+an) if an else ''
    n=len(G.get(c,[c])); q=f' ({n} disponibles)' if n>1 else ''
    return {'A':f'{mat} {med} {v}{an}, original{q}','B':f'{v}{an}: {mat[0].lower()+mat[1:]} {med} original{q}','C':f'{mat} original {v}{an} - {med}{q}'}[st]
hoy=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=5)).date().isoformat()
def armar(PRE,NOM,WA,ST,Z,cods):
    n0=max(int(x['ref'].split('-')[1]) for l in mk['piezas'].values() for x in l if re.fullmatch(PRE+r'-\d+',x['ref']));D=[]
    for i,c in enumerate(cods):
        p=C[c];assert not any(x['vendedor']==NOM for x in mk['piezas'].get(c,[])) or c=='HA127',c
        ref=f'{PRE}-{n0+1+i}';T=tit(p,ST).replace('Cr-V','CR-V').replace('GOL /','Gol /').replace('NX200T','NX200t').replace('Santa FE','Santa Fe');cond=COND.get(p['condicion'],'')
        if cond and pieza(p).startswith(FEM): cond=cond.replace('nuevo','nueva').replace('genérico','genérica')
        L=[T+'.','💬 Precio por mensaje: escríbenos y te lo damos al momento.','📸 Pídenos más fotos.',f'🔧 Condición: {cond}.']
        if p['anio']: L.append(f"📅 Año: {p['anio']}.")
        if lado(p): L.append('↔️ Lado'+(' izquierdo.' if p['lado']=='LH' else ' derecho.'))
        if p.get('detalle'): L.append('ℹ️ '+p['detalle'].strip())
        g=G.get(c,[c])
        if len(g)>1: L.append(f'📦 Tenemos {len(g)} iguales. Se venden por unidad.')
        L+=['✅ Pieza revisada.',f'📲 WhatsApp {WA}: envíanos captura de esta publicación (código {c}).','🕗 Horario: 8:00 a. m. a 5:00 p. m.','📍 Búscanos en Waze como "Rastro Búnker".','🚗 Tenemos más de 4,000 piezas de carrocería: faros, defensas, capós, puertas, guardafangos, parrillas y más. Pregunta por la de tu carro.',f'Código: {c} · Ref: {ref}']
        D.append({'r':ref,'c':c,'i':'../'+FM[str(p['id'])],'z':Z,'t':T,'p':'1','d':'\n'.join(L),'w':WA})
        for x in g: mk['piezas'].setdefault(x,[]).append({'ref':ref,'vendedor':NOM,'fecha':hoy,'precio':C[x]['precio'],**({'grupo':c} if x!=c else {})})
    return D
def pagina(D,PRE,NOM,PACK,txt):
    t=open('tools/pack_plantilla.html',encoding='utf-8').read();a=t.index('const D=')+8;_,e=json.JSONDecoder().raw_decode(t,a)
    h=t[:a]+json.dumps(D,ensure_ascii=False)+t[e:]
    h=h.replace('Gaby',NOM).replace('lote 27-dic + 40 variadas (69 piezas)',f'{len(D)} piezas · {txt}').replace('GB-lote27dic',f'{PRE}-{PACK}').replace('lote 27-dic',txt)
    open(f'pub/{PRE}-{PACK}.html','w',encoding='utf-8').write(h)
base=mezcla(otras,rin); n=len(base)
b1=['LD080','LD081','LT097','LT098','LT099','CDP010','HA127']
D1=armar('B1','Búnker Nº1','6160-1991','A',1.0,b1+base); pagina(D1,'B1','Búnker Nº1','lote29dic','lote 29-dic')
D3=armar('B3','Búnker Nº3','6160-1991','C',1.045,base[n//2:]+base[:n//2]); pagina(D3,'B3','Búnker Nº3','lote29dicb','lote 29-dic')
Dg=armar('GB','Gaby','6512-0680','B',1.075,base[n//3:]+base[:n//3])
f='pub/GB-lote28dic.html';t=open(f,encoding='utf-8').read();a=t.index('const D=')+8;old,e=json.JSONDecoder().raw_decode(t,a)
old=[x for x in old if x['c'] not in vj and not C[x['c']]['vendido']]
open(f,'w',encoding='utf-8').write(t[:a]+json.dumps(Dg+old,ensure_ascii=False)+t[e:])
t=open(f,encoding='utf-8').read();open(f,'w',encoding='utf-8').write(re.sub(r'Gaby · \d+ piezas',f'Gaby · {len(Dg)+len(old)} piezas',t,count=1))
json.dump(mk,open('marketplace.json','w',encoding='utf-8'),ensure_ascii=False)
i=open('pub/lote27dic.html',encoding='utf-8').read(); h=i[:i.index('<h1>')].replace('27-dic','29-dic')+f'''<h1>📦 Publicaciones nuevas · 29-dic</h1><p>Lo que entró hoy: defensas, parrillas, capó y rines. Toca TU cuenta para abrir tus publicaciones.</p>
<a class="b1" href="B1-lote29dic.html">Búnker Nº1<small>WhatsApp 6160-1991 · {len(D1)} publicaciones</small></a>
<a class="b3" href="B3-lote29dicb.html">Búnker Nº3<small>WhatsApp 6160-1991 · {len(D3)} publicaciones</small></a>
<a class="gb" href="GB-lote28dic.html">Gaby<small>WhatsApp 6512-0680 · {len(Dg)+len(old)} publicaciones: las {len(Dg)} de hoy primero y luego las pendientes</small></a>
</body></html>
'''
open('pub/lote29dic.html','w',encoding='utf-8').write(h)
for D in(D1,D3,Dg): print(len(D),D[0]['r'],D[-1]['r']); [print('  ',x['c'],x['t'],len(x['t'])) for x in D]
print('Gaby total',len(Dg)+len(old)); print(D3[0]['d'])
