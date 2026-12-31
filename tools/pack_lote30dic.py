"""Publicaciones del lote 30-dic (motores de ventilador y variadas) para Búnker 1, Búnker 3 y Gaby.
Motores del mismo carro van en UNA publicación con '(N disponibles)'. LT100 no va hasta confirmar el modelo."""
import json,re,os,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s=open('index.html',encoding='utf-8').read();k='const PRODUCTOS_INICIALES = '
P,_=json.JSONDecoder().raw_decode(s,s.index(k+'[')+len(k)); C={p['codigo']:p for p in P}
mk=json.load(open('marketplace.json',encoding='utf-8')); vj=json.load(open('vendidos.json'))['d']
fi=open('fotos-idx.js',encoding='utf-8').read(); FM=json.loads(fi[len('RB_FOTOS('):fi.rindex(')')])
src=open('tools/packs7dic.py',encoding='utf-8').read(); exec(src[src.index('UP={'):src.index("logo=Image")])
G={g[0]:g for g in [['MV019','MV018','MV007','MV013','MV033'],['MV005','MV008','MV029','MV026'],['MV017','MV028'],['MV015','MV031','MV023'],['MV024','MV025']]}
resto={c for g in G.values() for c in g[1:]}
LOTE=[p['codigo'] for p in P if 4160<=p['id']<=4228 and p['codigo'] not in resto and p['codigo']!='LT100' and p['codigo'] not in vj and not p['vendido']]
mot=[c for c in LOTE if c.startswith('MV')]; otras=[c for c in LOTE if not c.startswith('MV')]
def mezcla(a,b):
    L=[((i+.5)/len(a),0,c) for i,c in enumerate(a)]+[((i+.5)/len(b),1,c) for i,c in enumerate(b)]; return [c for _,_,c in sorted(L)]
VH={'MITSUBISHI / SUZUKI':'Mitsubishi Xpander Cross / Suzuki XL7','GEELY / PROTON':'Geely Coolray / Proton X50'}
VC={'MV005':'Kia Rio / Hyundai Accent','MV021':'Hyundai Venue / Kia Sonet','MV036':'Hyundai HB20'}
PZ={'TA069':'soporte de parrilla','MLT076':'tapa del gancho de remolque','P074':'parrilla inferior','DA065':'depósito de refrigerante','LT101':'tercera luz de freno','LT102':'lámpara de defensa trasera','HA155':'luz de día LED','HA153':'lámpara inferior','HA154':'lámpara inferior','FLA049':'toma de aire completa','CPA022':'cerradura de puerta trasera','CPA023':'cerradura de puerta delantera','CPA024':'cerradura de puerta delantera','TA070':'cubierta de radiador (tolva)','TB078':'compuerta con emblema','LD082':'faro delantero LED','LD083':'faro delantero LED','RV074':'retrovisor sin tapa'}
F2=FEM+('Tercera','Luz','Toma','Cerradura','Cubierta','Aspa')
def tit(p,st):
    c=p['codigo'];v=VC.get(c) or VH.get(p['marca']) or veh(p).strip();an=p['anio'];v=v.replace('Kia RIO','Kia Rio').replace('I30','i30').replace('Santa FE','Santa Fe')
    if c=='MV019': an='2017-24'
    z=PZ.get(c) or ('motor de electroventilador' if p['categoria']=='Motor de Ventilador' else pieza(p));z=z[0].lower()+z[1:];Zz=z[0].upper()+z[1:];fem=Zz.startswith(F2)
    l={'LH':' izquierd','RH':' derech'}.get(p['lado'],'');l=l and l+('a' if fem else 'o')
    co=COND.get(p['condicion'],'');co=(co.replace('nuevo','nueva').replace('genérico','genérica') if fem else co)
    n=len(G.get(c,[c]));q=f' ({n} disponibles)' if n>1 else '';cc=f', {co}' if co else ''
    return {'A':f'{Zz}{l} {v} {an}{cc}{q}','B':f'{v} {an}: {z}{l} {co}'.strip()+q,'C':f'{v} {an} - {z}{l} {co}'.strip()+q}[st],co
hoy=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=5)).date().isoformat()
def armar(PRE,NOM,WA,ST,Z,cods):
    n0=max(int(x['ref'].split('-')[1]) for l in mk['piezas'].values() for x in l if re.fullmatch(PRE+r'-\d+',x['ref']));D=[]
    for i,c in enumerate(cods):
        p=C[c];assert not mk['piezas'].get(c) or not any(x['vendedor']==NOM for x in mk['piezas'][c]),c
        ref=f'{PRE}-{n0+1+i}';T,co=tit(p,ST);g=G.get(c,[c])
        L=[T+'.','💬 Precio por mensaje: escríbenos y te lo damos al momento.','📸 Pídenos más fotos.']
        if co: L.append(f'🔧 Condición: {co}.')
        L.append(f"📅 Año: {'2017-24' if c=='MV019' else p['anio']}.")
        if p['lado'] in('LH','RH'): L.append('↔️ Lado'+(' izquierdo.' if p['lado']=='LH' else ' derecho.'))
        if len(g)>1: L+=['ℹ️ Solo motor, sin aspa ni marco.',f'📦 Tenemos {len(g)} para este carro. Mándanos foto del tuyo y buscamos el que tiene el mismo conector.']
        elif p.get('detalle'): L.append('ℹ️ '+re.sub(r' ?(Va con el (aspa|motor) \w+\.)','',p['detalle']).replace(' (la RV029 le sirve)','').strip())
        L+=['✅ Pieza revisada.',f'📲 WhatsApp {WA}: envíanos captura de esta publicación (código {c}).','🕗 Horario: 8:00 a. m. a 5:00 p. m.','📍 Búscanos en Waze como "Rastro Búnker".','🚗 Tenemos más de 4,000 piezas de carrocería: faros, defensas, capós, puertas, guardafangos, parrillas y más. Pregunta por la de tu carro.',f'Código: {c} · Ref: {ref}']
        D.append({'r':ref,'c':c,'i':'../'+FM[str(p['id'])],'z':Z,'t':T,'p':'1','d':'\n'.join(L),'w':WA,'e':'Nuevo' if 'NEW' in p['condicion'] else 'Usado'})
        for x in g: mk['piezas'].setdefault(x,[]).append({'ref':ref,'vendedor':NOM,'fecha':hoy,'precio':C[x]['precio'],**({'grupo':c} if x!=c else {})})
    return D
def pagina(D,PRE,NOM,PACK,txt,arch=None):
    t=open('tools/pack_plantilla.html',encoding='utf-8').read();a=t.index('const D=')+8;_,e=json.JSONDecoder().raw_decode(t,a)
    h=t[:a]+json.dumps(D,ensure_ascii=False)+t[e:]
    h=h.replace('Gaby',NOM).replace('lote 27-dic + 40 variadas (69 piezas)',f'{len(D)} publicaciones · {txt}').replace('GB-lote27dic',f'{PRE}-{PACK}').replace('lote 27-dic',txt)
    assert f'rb-facil-{PRE}-{PACK}' in h
    open(f'pub/{arch or PRE+"-"+PACK}.html','w',encoding='utf-8').write(h)
base=mezcla(otras,mot);n=len(base)
D1=armar('B1','Búnker Nº1','6160-1991','A',1.0,base);pagina(D1,'B1','Búnker Nº1','lote30dic','lote 30-dic')
D3=armar('B3','Búnker Nº3','6160-1991','C',1.045,base[n//2:]+base[:n//2]);pagina(D3,'B3','Búnker Nº3','lote30dic','lote 30-dic')
Dg=armar('GB','Gaby','6512-0680','B',1.075,base[n//3:]+base[:n//3])
# Gaby: lo nuevo variado + 6 motores + sus combos de Soluto + pendientes hasta 50; lo demás queda pendiente
t=open('pub/GB-lote28dic.html',encoding='utf-8').read();a=t.index('const D=')+8;old,_=json.JSONDecoder().raw_decode(t,a)
viva=lambda x:x['c'] not in C or not(C[x['c']]['vendido'] or vj.get(x['c'],0)>=(C[x['c']].get('cantidad') or 1))
sol=[x for x in old if x['i'].startswith('soluto/') or x['c'].startswith('RH-')];pend=[x for x in old if x not in sol and viva(x)]
gm=[x for x in Dg if x['c'].startswith('MV')];go=[x for x in Dg if not x['c'].startswith('MV')]
van=go+gm[:6];cola=sol+pend[:max(0,50-len(van)-len(sol))];quedan=gm[6:]+[x for x in pend if x not in cola]+json.load(open('tools/pendientes_gaby.json',encoding='utf-8'))
van=[x for _,_,x in sorted([((i+.5)/len(go),0,x) for i,x in enumerate(go)]+[((i+.5)/6,1,x) for i,x in enumerate(gm[:6])],key=lambda q:q[:2])]
pagina(van+cola,'GB','Gaby','lote30dic','lote 30-dic',arch='GB-lote28dic')
json.dump(quedan,open('tools/pendientes_gaby.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump(mk,open('marketplace.json','w',encoding='utf-8'),ensure_ascii=False)
i=open('pub/lote27dic.html',encoding='utf-8').read();h=i[:i.index('<h1>')].replace('lote 27-dic','lote 30-dic').replace('27-dic','30-dic')+f'''<h1>📦 Publicaciones nuevas · 30-dic</h1><p>Lo que entró hoy: compuertas, faros, guardafangos, motores de ventilador y más. Toca TU cuenta para abrir tus publicaciones.</p>
<a class="b1" href="B1-lote30dic.html">Búnker Nº1<small>WhatsApp 6160-1991 · {len(D1)} publicaciones</small></a>
<a class="b3" href="B3-lote30dic.html">Búnker Nº3<small>WhatsApp 6160-1991 · {len(D3)} publicaciones</small></a>
<a class="gb" href="GB-lote28dic.html">Gaby<small>WhatsApp 6512-0680 · {len(van+cola)} publicaciones: lo de hoy primero y luego Soluto y pendientes</small></a>
</body></html>
'''
open('pub/lote30dic.html','w',encoding='utf-8').write(h)
print(len(D1),D1[0]['r'],D1[-1]['r'],'|',len(D3),D3[0]['r'],D3[-1]['r'],'| Gaby',len(van),len(cola),'quedan',len(quedan))
for x in D1: print(x['c'],'|',x['t'],'|',len(x['t']))
print([x['t'] for x in Dg[:4]],[x['t'] for x in D3[:4]]);print(D1[1]['d'])
