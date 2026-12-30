"""Combos de Kia Soluto (piezas nuevas RH-) para Búnker 1, Búnker 3 y Gaby. 30-dic-2026.
Un combo se apunta en marketplace.json en su pieza principal ('kit') y en las demás con 'grupo'."""
import json,re,os,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s=open('index.html',encoding='utf-8').read();k='const PRODUCTOS_INICIALES = ';i=s.index(k+'[')+len(k);P,j=json.JSONDecoder().raw_decode(s,i);C={p['codigo']:p for p in P}
for c in('RH-001','RH-005-L','RH-005-R'): C[c]['vendido']=False
C['RH-001']['detalle']='Nueva. También en kit con defensa y lámparas.'
C['RH-006']['detalle']='Nueva. También en kit con parrilla y lámparas.'
C['RH-007']['detalle']='Nueva. También en kit con las 2 lámparas traseras.'
C['RH-003']['detalle']=C['RH-004']['detalle']='Nuevas. Hay izquierda (LH) y derecha (RH): elige tu lado. El par sale a mejor precio.'
h=s[:i]+json.dumps(P,ensure_ascii=False,separators=(',',':'))+s[j:];assert len(h)>1500000;open('index.html','w',encoding='utf-8').write(h)
mk=json.load(open('marketplace.json',encoding='utf-8'));vj=json.load(open('vendidos.json'))['d']
fi=open('fotos-idx.js',encoding='utf-8').read();FM=json.loads(fi[len('RB_FOTOS('):fi.rindex(')')])
F1=['RH-006','RH-001','RH-003','RH-005-L','RH-005-R','RH-002-L','RH-002-R'];T1=['RH-007','RH-004']
tF='Trae: defensa delantera, parrilla, 2 lámparas delanteras, 2 covers de halógena y 2 soportes.';tT='Trae: defensa trasera y 2 lámparas traseras (izquierda y derecha).'
# clave: (foto, códigos, qué trae, precio combo, títulos A/B/C)
K={'completo':('completo',F1+T1,'Trae el frente: defensa, parrilla, 2 lámparas, 2 covers de halógena y 2 soportes. Y lo de atrás: defensa y 2 lámparas.',320,
   ('Kit completo Kia Soluto 2020-26: frente y trasero, piezas nuevas','Kia Soluto 2020-26: defensas, parrilla y 4 lámparas nuevas','Kia Soluto 2020-26 - juego completo delantero y trasero nuevo')),
 'frente':('frente',F1,tF,195,('Kit frente Kia Soluto 2020-26: defensa, parrilla y lámparas nuevas','Kia Soluto 2020-26: frente completo nuevo','Kia Soluto 2020-26 - defensa, parrilla y 2 lámparas delanteras nuevas')),
 'trasero':('trasero',T1,tT,135,('Kit trasero Kia Soluto 2020-26: defensa y 2 lámparas nuevas','Kia Soluto 2020-26: defensa trasera con lámparas, todo nuevo','Kia Soluto 2020-26 - juego trasero nuevo, defensa y stops')),
 'cuatro':('lamparas4',['RH-003','RH-004'],'Trae: 2 lámparas delanteras y 2 traseras.',170,('Juego de 4 lámparas Kia Soluto 2020-26, nuevas','Kia Soluto 2020-26: las 4 lámparas nuevas','Kia Soluto 2020-26 - 2 faros y 2 stops nuevos')),
 'pardel':('par-del',['RH-003'],'Trae: izquierda y derecha. También se venden por unidad.',95,('Par de lámparas delanteras Kia Soluto 2020-26, nuevas','Kia Soluto 2020-26: par de faros delanteros nuevos','Kia Soluto 2020-26 - 2 lámparas delanteras nuevas, ambos lados')),
 'partras':('par-tras',['RH-004'],'Trae: izquierda y derecha. También se venden por unidad.',85,('Par de lámparas traseras Kia Soluto 2020-26, nuevas','Kia Soluto 2020-26: par de stops nuevos','Kia Soluto 2020-26 - 2 lámparas traseras nuevas, ambos lados')),
 'covers':('covers',['RH-005-L','RH-005-R'],'Trae: izquierdo y derecho. También se venden por unidad.',20,('Par de covers de halógena Kia Soluto 2020-26, nuevos','Kia Soluto 2020-26: covers de halógena nuevos, el par','Kia Soluto 2020-26 - 2 covers de halógena nuevos')),
 'RH-001':(None,['RH-001'],'',38,('Parrilla Kia Soluto 2020-26, nueva','Kia Soluto 2020-26: parrilla delantera nueva','Kia Soluto 2020-26 - parrilla nueva')),
 'RH-006':(None,['RH-006'],'',50,('Defensa delantera Kia Soluto 2020-26, nueva','Kia Soluto 2020-26: defensa delantera nueva','Kia Soluto 2020-26 - defensa delantera nueva')),
 'RH-007':(None,['RH-007'],'',55,('Defensa trasera Kia Soluto 2020-26, nueva','Kia Soluto 2020-26: defensa trasera nueva','Kia Soluto 2020-26 - defensa trasera nueva'))}
hoy=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=5)).date().isoformat()
def armar(PRE,NOM,WA,st,Z,ks):
    n=max(int(x['ref'].split('-')[1]) for l in mk['piezas'].values() for x in l if re.fullmatch(PRE+r'-\d+',x['ref']));D=[]
    for q in ks:
        n+=1;ref=f'{PRE}-{n}';fo,cs,trae,pr,ts=K[q];T=ts['ABC'.index(st)];combo=bool(fo)
        fem='nuevas' if q in('cuatro','pardel','partras','frente','trasero','completo') else 'nuevos' if q=='covers' else 'nueva'
        cod=' + '.join(dict.fromkeys(re.sub(r'(RH-00[25])-[LR]',r'\1',c) for c in cs))
        L=[T+'.','💬 Precio por mensaje: escríbenos y te lo damos al momento.','📸 Fotos de referencia. Pídenos fotos reales.',f'🔧 Condición: {"piezas nuevas" if fem=="nuevas" else fem}.','📅 Año: 2020-26.']
        if trae: L.append('📦 '+trae)
        if q in('completo','frente','trasero','cuatro'): L.append('💰 El kit sale más barato que por separado. También vendemos cada pieza suelta.')
        L+=[f'📲 WhatsApp {WA}: envíanos captura de esta publicación (código {cod}).','🕗 Horario: 8:00 a. m. a 5:00 p. m.','📍 Búscanos en Waze como "Rastro Búnker".','🚗 Tenemos más de 4,000 piezas de carrocería: faros, defensas, capós, puertas, guardafangos, parrillas y más. Pregunta por la de tu carro.',f'Código: {cod} · Ref: {ref}']
        D.append({'r':ref,'c':cs[0] if len(cs)==1 or q=='covers' else 'SOLUTO '+q,'i':f'soluto/{fo}.jpg' if fo else '../'+FM[str(C[cs[0]]['id'])],'z':1.0 if fo else Z,'t':T,'p':'1','d':'\n'.join(L),'w':WA,'e':'Nuevo'})
        for x in cs: mk['piezas'].setdefault(x,[]).append({'ref':ref,'vendedor':NOM,'fecha':hoy,'precio':C[x]['precio'],**({'kit':f'{q} ${pr}'} if combo else {}),**({'grupo':cs[0]} if x!=cs[0] else {})})
    return D
def pagina(D,PRE,NOM,PACK,txt,arch=None):
    t=open('tools/pack_plantilla.html',encoding='utf-8').read();a=t.index('const D=')+8;_,e=json.JSONDecoder().raw_decode(t,a)
    h=t[:a]+json.dumps(D,ensure_ascii=False)+t[e:]
    h=h.replace('Gaby',NOM).replace('lote 27-dic + 40 variadas (69 piezas)',f'{len(D)} publicaciones · {txt}').replace('GB-lote27dic',f'{PRE}-{PACK}').replace('lote 27-dic',txt)
    if NOM!='Gaby': assert 'Gaby' not in h
    assert f"rb-facil-{PRE}-{PACK}" in h
    open(f'pub/{arch or PRE+"-"+PACK}.html','w',encoding='utf-8').write(h)
B=['completo','pardel','frente','partras','trasero','cuatro','RH-001','covers']
D1=armar('B1','Búnker Nº1','6160-1991','A',1.0,B+['RH-006','RH-007']);pagina(D1,'B1','Búnker Nº1','soluto30dic','Soluto 30-dic')
D3=armar('B3','Búnker Nº3','6160-1991','C',1.045,['pardel','completo','partras','frente','covers','cuatro','trasero','RH-001']);pagina(D3,'B3','Búnker Nº3','soluto30dic','Soluto 30-dic')
Dg=armar('GB','Gaby','6512-0680','B',1.075,['frente','partras','completo','pardel','RH-001','trasero','cuatro','covers','RH-007'])
pe=json.load(open('tools/pendientes_gaby.json',encoding='utf-8'))
pe=[x for x in pe if x['c'] not in C or not(C[x['c']]['vendido'] or vj.get(x['c'],0)>=(C[x['c']].get('cantidad') or 1))]
q=50-len(Dg);van,quedan=pe[:q],pe[q:];G=[]
while Dg or van:                       # un combo de Soluto cada dos piezas variadas, para que Marketplace no las vea repetidas
    if Dg: G.append(Dg.pop(0))
    G+=van[:2];van=van[2:]
pagina(G,'GB','Gaby','30dic','30-dic',arch='GB-lote28dic')
json.dump(quedan,open('tools/pendientes_gaby.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump(mk,open('marketplace.json','w',encoding='utf-8'),ensure_ascii=False)
i=open('pub/lote27dic.html',encoding='utf-8').read();h=i[:i.index('<h1>')].replace('lote 27-dic','Soluto 30-dic')+f'''<h1>🚗 Kia Soluto · piezas nuevas · 30-dic</h1><p>Combos y piezas sueltas de Kia Soluto. Toca TU cuenta para abrir tus publicaciones. Publica 3 o 4 por día, no todas seguidas, para que Marketplace no las marque repetidas.</p>
<a class="b1" href="B1-soluto30dic.html">Búnker Nº1<small>WhatsApp 6160-1991 · {len(D1)} publicaciones</small></a>
<a class="b3" href="B3-soluto30dic.html">Búnker Nº3<small>WhatsApp 6160-1991 · {len(D3)} publicaciones</small></a>
<a class="gb" href="GB-lote28dic.html">Gaby<small>WhatsApp 6512-0680 · {len(G)} publicaciones: 9 de Soluto mezcladas con sus pendientes</small></a>
</body></html>
'''
open('pub/soluto30dic.html','w',encoding='utf-8').write(h)
print(len(D1),D1[0]['r'],D1[-1]['r'],len(D3),D3[0]['r'],D3[-1]['r'],len(G),'pend',len(quedan),max(len(x['t']) for x in D1+D3+G));print(D1[0]['d'])
