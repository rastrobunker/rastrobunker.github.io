import json,re,base64,io,os
from PIL import Image, ImageDraw, ImageFont
os.chdir('/home/claude/rastrobunker.github.io')
exec(open('/home/claude/load2.py').read())
C={p['codigo']:p for p in P}
C['IN001']=dict(id='IN001',codigo='IN001',categoria='Interior y Eléctrico',marca='FIAT',modelo='Pulse',anio='2023',lado='N/A',condicion='ORG',precio=0,vendido=False,cantidad=1,detalle='Lote de partes interiores y eléctricas: tablero de instrumentos (cluster), pantalla multimedia, módulo de radio, caja de fusibles interna (BCM), 2 módulos electrónicos, switch de luces y limpiaparabrisas con cinta de bolsa de aire (clock spring), switch de encendido con llave, 2 parasoles, luz de techo y 2 amortiguadores de compuerta. Se venden por separado: pregunta por la que necesitas.')
mk=json.load(open('marketplace.json'))
import json as _j
VR=[n['codigo'] for n in _j.load(open('/home/claude/l1204/new.json'))]+[n['codigo'] for n in _j.load(open('/home/claude/l1207/new.json'))]
NEW=[]

import collections
vj=json.load(open('vendidos.json'))
fi=open('fotos-idx.js',encoding='utf-8').read(); FM=json.loads(fi[len('RB_FOTOS('):fi.rindex(')')])
pubby=collections.defaultdict(set)
for c,v in mk['piezas'].items():
    for e in v: pubby[c].add(e['vendedor'])
EXC={'878','860','DT271','DT270'}
TODAY=set(VR+NEW+['TM028'])
SKIP={'Disco de freno','Soporte de Defensa','Cover de Vagón','Ventilador','Accesorio Nuevo'}
def ok(p): 
    if p['vendido'] or str(p['id']) not in FM or p['codigo'] in EXC or p['codigo'] in TODAY or p['categoria'] in SKIP: return False
    if p['categoria']=='Lámpara Delantera' and 'PRADO' in (p['modelo'] or '').upper(): return False
    return (p.get('cantidad') or 1)>0
def variadas(nom,seed):
    global NVAR
    pool=collections.defaultdict(list)
    for p in P:
        if ok(p) and nom not in pubby[p['codigo']]: pool[p['categoria']].append(p)
    for c in pool: pool[c].sort(key=lambda p:(len(pubby[p['codigo']]),-(p['precio'] or 0),p['codigo']))
    cats=sorted(pool,key=lambda c:-len(pool[c])); cats=cats[seed%len(cats):]+cats[:seed%len(cats)]
    out=[];k=0
    while len(out)<NVAR and any(pool[c] for c in cats):
        c=cats[k%len(cats)]
        if pool[c]: out.append(pool[c].pop(0)['codigo'])
        k+=1
    return out
import collections
import collections
vj=json.load(open('vendidos.json'))
fi=open('fotos-idx.js',encoding='utf-8').read(); FM=json.loads(fi[len('RB_FOTOS('):fi.rindex(')')])
pubby=collections.defaultdict(set)
for c,v in mk['piezas'].items():
    for e in v: pubby[c].add(e['vendedor'])
EXC={'878','860','DT271','DT270'}
TODAY=set(VR)
SKIP={'Disco de freno','Soporte de Defensa','Cover de Vagón','Ventilador','Accesorio Nuevo'}
def ok(p): 
    if p['vendido'] or str(p['id']) not in FM or p['codigo'] in EXC or p['codigo'] in TODAY or p['categoria'] in SKIP: return False
    if p['categoria']=='Lámpara Delantera' and 'PRADO' in (p['modelo'] or '').upper(): return False
    return (p.get('cantidad') or 1)>0
def variadas(nom,seed):
    global NVAR
    pool=collections.defaultdict(list)
    for p in P:
        if ok(p) and nom not in pubby[p['codigo']]: pool[p['categoria']].append(p)
    for c in pool: pool[c].sort(key=lambda p:(len(pubby[p['codigo']]),-(p['precio'] or 0),p['codigo']))
    cats=sorted(pool,key=lambda c:-len(pool[c])); cats=cats[seed%len(cats):]+cats[:seed%len(cats)]
    out=[];k=0
    while len(out)<NVAR and any(pool[c] for c in cats):
        c=cats[k%len(cats)]
        if pool[c]: out.append(pool[c].pop(0)['codigo'])
        k+=1
    return out
V={'B1':('Búnker Nº1','6160-1991','A'),'B2':('Búnker Nº2','6710-5120','B'),'B3':('Búnker Nº3','6458-1652','A')}
def lastref(pre):
    n=0
    for c,v in mk['piezas'].items():
        for e in v:
            m=re.match(pre+r'-(\d+)$',e['ref'])
            if m: n=max(n,int(m.group(1)))
    return n
UP={'BMW','DFSK','MG','GAC','BYD','JAC','KIA'}
def _w(w):
    if w in UP and w!='KIA': return w
    lw=w.lower()
    if lw in ('i10','i20','i3','ix35','ix25'): return lw
    if any(ch.isdigit() for ch in w) or (len(w)<=3 and w.isalpha() and w not in ('KIA','RAM','UNO','SEL')): return w.upper()
    if not (w.isupper() or w.islower()): return w
    return '-'.join(x.capitalize() for x in w.split('-'))
def tc(s): return ' '.join(_w(w) for w in s.split())
def veh(p): return (tc(p['marca'])+' '+tc(p['modelo'])).replace('Kia / Hyundai Sportage / Tucson','Kia Sportage / Hyundai Tucson').replace('Hyundai / Kia Staria / Sorento','Hyundai Staria / Kia Sorento').replace('Kia / Hyundai Picanto','Kia Picanto')
COND={'NEW':'nuevo','ORG':'original','ORG NEW':'original nuevo','GEN':'genérico','GEN NEW':'genérico nuevo','':''}
def pieza(p):
    c=p['categoria']; d=(p.get('detalle') or '').lower()
    if c=='Ventilador':
        if 'solo aspa' in d: return 'Aspa de electroventilador'
        if 'aspa con motor' in d: return 'Aspa con motor de electroventilador (sin marco)'
        if 'solo marco doble' in d: return 'Marco doble de electroventilador (sin motores ni aspas)'
        if 'marco doble con' in d: return 'Marco doble de electroventilador con sus dos aspas'
        if 'solo marco' in d: return 'Marco de electroventilador (sin motor ni aspa)'
        if 'sin aspa' in d: return 'Marco de electroventilador con motor (sin aspa)'
        if 'lámina' in d: return 'Electroventilador completo con lámina y depósito'
        return 'Electroventilador completo'
    if c=='Tapicería de Puerta': return 'Tapicería (forro) de puerta '+('trasera' if p.get('posicion')=='Trasera' else 'delantera')
    if c=='Amortiguador': return 'Amortiguador trasero'
    if c=='Eje Trasero': return 'Eje trasero completo'
    if c=='Retrovisor' and 'cover' in d: return 'Cover (tapa) de retrovisor'
    if c=='Puerta': return 'Puerta '+('trasera' if p.get('posicion')=='Trasera' else 'delantera')
    if c=='Tapa de Baúl' and 'compuerta' in d: return 'Compuerta trasera'
    if p['categoria']=='Interior y Eléctrico': return 'Partes interiores y eléctricas'
    if p['categoria']=='Vidrio': return 'Vidrio de puerta delantera'
    if p['categoria']=='Lámpara Trasera' and 'interior' in d: return 'Lámpara trasera interior (de compuerta)'
    if p['categoria']=='Lámpara Trasera' and 'exterior' in d: return 'Lámpara trasera exterior'
    if p['categoria']=='Defensa Trasera' and 'desarmada' in d: return 'Defensa trasera completa'
    M={'Halógenas / Faros antiniebla':'Halógena (faro antiniebla)','Cover de Alógena':'Cover de halógena','Tapa Superior de Radiador':'Tapa superior de radiador (tolva)','Protector Inferior':'Pechera (protector inferior)','Estribo':'Estribo / rolling board','Moldura Delantera':'Moldura de defensa delantera','Moldura Trasera':'Moldura de defensa trasera','Moldura de Parabrisas':'Rejilla de parabrisas','Moldura Interior de Baúl':'Moldura interior de baúl','Refuerzo Delantero':'Refuerzo de defensa delantera','Refuerzo Trasero':'Refuerzo de defensa trasera','Copa':'Copa de rin'}
    return M.get(c, c[0]+c[1:].lower())
FEM=('Tapicería','Compuerta','Parrilla','Lámpara','Defensa','Puerta','Tapa','Moldura','Extensión','Halógena','Copa','Pechera','Rejilla')
def lado(p):
    if p['lado']=='LH/RH': return ' (izquierda y derecha)'
    l={'LH':' izquierdo','RH':' derecho'}.get(p['lado'],'')
    if l and pieza(p).startswith(FEM): l=l[:-1]+'a'
    return l
def titulo(p,st):
    pz=pieza(p); cond=COND.get(p['condicion'],''); lad=lado(p)
    if cond and pz.startswith(FEM): cond=cond.replace('nuevo','nueva').replace('genérico','genérica')
    an=(' '+p['anio']) if p['anio'] else ''
    if st=='A': t=f"{pz}{lad} {veh(p).strip()}{an}"+(f", {cond}" if cond else '')
    else: t=f"{veh(p).strip()}{an}: {pz[0].lower()+pz[1:]}{lad}"+(f" {cond}" if cond else '')
    if p['categoria']=='Vidrio' and cond and st=='B': t=t.replace(' original',' original')
    return t
logo=Image.open('/home/claude/logo_t.png').convert('RGBA'); logo=logo.resize((80,int(80*logo.height/logo.width)),Image.LANCZOS)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
grp={}
def foto(p,ref,wa):
    im=Image.open(f"f/{p['id']}.webp" if str(p['id']).isdigit() else f"pub/img/{p['id']}.webp").convert('RGB').resize((1080,810),Image.LANCZOS)
    key=(p['marca'],p['modelo'],pieza(p)); k=grp.get((ref.split('-')[0],key),0); grp[(ref.split('-')[0],key)]=k+1
    if k:
        from PIL import ImageFilter
        z=max(0.80,1-0.03*k); w,h=int(1080*z),int(810*z)
        fondo=im.resize((1080,810)).filter(ImageFilter.GaussianBlur(40)); fondo.paste(im.resize((w,h),Image.LANCZOS),((1080-w)//2,(810-h)//2)); im=fondo
    d=ImageDraw.Draw(im); im.paste(logo,(30,30),logo)
    def tag(txt,font,xy,anchor,fill,bg,pad=10):
        b=d.textbbox(xy,txt,font=font,anchor=anchor); d.rounded_rectangle((b[0]-pad,b[1]-pad,b[2]+pad,b[3]+pad),8,fill=bg); d.text(xy,txt,font=font,anchor=anchor,fill=fill)
    tag('Ref. '+ref,F,(1050,50),'rt','white',(17,17,17))
    tag('WhatsApp '+wa,F,(30,780),'lb','white',(31,160,70))
    tag('Ubícanos: Rastro Búnker · Waze',FS,(1050,775),'rb','white',(17,17,17))
    bio=io.BytesIO(); im.save(bio,'JPEG',quality=80); return 'data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()
def desc(p,t,ref,wa):
    cond=COND.get(p['condicion'],''); L=[t+'.','💬 Precio por mensaje: escríbenos y te lo damos al momento.','📸 Pídenos más fotos.']
    if cond and pieza(p).startswith(FEM): cond=cond.replace('nuevo','nueva').replace('genérico','genérica')
    if cond: L.append(f'🔧 Condición: {cond}.')
    if p['anio']: L.append(f"📅 Año: {p['anio']}.")
    if lado(p) and p['lado']!='LH/RH': L.append('↔️ Lado'+lado(p)+'.')
    if p.get('detalle'): L.append('ℹ️ '+p['detalle'].strip()+(' Trae: '+', '.join(x['n'] for x in p['partes'])+'. Se venden también por separado.' if p.get('partes') else ''))
    L+=['✅ Pieza revisada.',f"📲 WhatsApp {wa} — envíanos captura de esta publicación (código {p['codigo']}).",'🕗 Horario: 8:00 a. m. a 5:00 p. m.','📍 Búscanos en Waze como "Rastro Búnker".','🚗 Tenemos más de 2,000 piezas de carrocería: faros, defensas, capós, puertas, guardafangos, parrillas y más. Pregunta por la de tu carro.',f"Código: {p['codigo']} · Ref: {ref}"]
    return '\n'.join(L)
out={};VAR={}
for v,(nom,wa,st) in V.items():
    if v=='MX':
        NVAR=50
        ya=sorted([(int(e['ref'].split('-')[1]),c) for c,es in mk['piezas'].items() for e in es if e['vendedor']==nom and e['fecha']=='2026-12-03' and 1446<=int(e['ref'].split('-')[1])<=1495])
        cods=[c for _,c in ya] if len(ya)==50 else (globals().__setitem__('NVAR',50) or variadas(nom,9))
    else: cods=NEW+VR
    assert not any(C[c]['vendido'] for c in cods)
    n=lastref(v); D=[]
    for c in cods:
        p=C[c]
        old=[e for e in mk['piezas'].get(c,[]) if e['vendedor']==nom]
        if old: ref=old[0]['ref']
        else:
            n+=1; ref=f'{v}-{n}'; mk['piezas'].setdefault(c,[]).append({'ref':ref,'vendedor':nom,'fecha':'2026-12-07','precio':p['precio']})
        t=titulo(p,st)
        D.append({'r':ref,'c':c,'i':foto(p,ref,wa),'t':t,'p':'1','d':desc(p,t,ref,wa)})
    tpl=open(f'pub/{v}-lotes26nov.html',encoding='utf-8').read()
    i=tpl.index('const D=')+len('const D='); _,e=json.JSONDecoder().raw_decode(tpl,i)
    h=tpl[:i]+json.dumps(D,ensure_ascii=False)+tpl[e:]
    h=h.replace('lotes26nov','lote7dic').replace('26-nov','4 y 7-dic')
    open(f'pub/{v}-lote7dic.html','w',encoding='utf-8').write(h)
    out[v]=(len(D),D[0]['r'],D[-1]['r'],D[0]['t'],D[25]['t'] if len(D)>25 else '')
json.dump(mk,open('marketplace.json','w'),ensure_ascii=False)
L=open('pub/lotes26nov.html',encoding='utf-8').read().replace('26-nov','4 y 7-dic').replace('lotes26nov','lote7dic')
L=re.sub(r'<a class="[^"]*" href="MX-lote7dic.html">.*?</a>\n?','',L)
L=re.sub(r'<p>.*?</p>','<p>Lotes del 4 y 7-dic: '+str(len(VR))+' piezas nuevas para Búnker Nº1, Nº2 y Nº3 (electroventiladores, estribos y retrovisores Hino del 4-dic; defensas, cubrepolvos, flares, tapicerías, molduras, guardafangos, crossmember Fiat Pulse y más del 7-dic).</p>',L,1,flags=re.S)
for v,(cnt,*_ ) in out.items(): L=re.sub(rf'(href="{v}-lote7dic.html">[^<]*<small>WhatsApp [\d-]+ · )\d+ piezas',rf'\g<1>{cnt} piezas',L)
open('pub/lote7dic.html','w',encoding='utf-8').write(L)
for k,x in out.items(): print(k,x[:4])
