import re,collections,os
from PIL import Image, ImageDraw, ImageFont, ImageOps
os.chdir('/home/claude/rastrobunker.github.io')
exec(open('/home/claude/load2.py').read())
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=lambda s,b=False: ImageFont.truetype(FB if b else F,s)
NAME={'CRO':'Crossmember','TT':'Tren trasero','':'Números (sin letra)','DT':'Defensas traseras','FL':'Flares','CH':'Covers de halógena','GF':'Guardafangos','HA':'Halógenas','R':'Refuerzos','CP':'Cubrepolvos','TM':'Capós','LD':'Lámparas delanteras','TB':'Tapas de baúl','PT':'Puertas traseras','DTI':'Def. traseras inferiores','DA':'Depósitos de agua','MLT':'Molduras traseras','MR':'Marcos de radiador','RV':'Retrovisores','P':'Parrillas','DDI':'Def. delanteras inferiores','RB':'Estribos','TA':'Tolvas','VA':'Vidrios','MLP':'Molduras de puerta','LT':'Lámparas traseras','PD':'Puertas delanteras','DD':'Defensas delanteras','PCH':'Pecheras','MLD':'Molduras delanteras','GFT':'Guardafangos traseros','EDT':'Ext. defensa trasera','MCI':'Molduras interiores de baúl','CDP':'Tapicerías de puerta','AMR':'Amortiguadores','VR':'Electroventiladores','MV':'Molduras de parabrisas (NUEVA)','EDD':'Ext. defensa delantera','CPF':'Tableros','EN':'Accesorios nuevos','CR':'Deflectores de radiador','COPA':'Copas','KR':'Molduras cromadas','MOFLE':'Mofles','CERR':'Cerraduras de puerta','TT':'Trenes traseros','DF':'Discos de freno','PNP':'Paneles de puerta','TAPIZ':'Tapices de baúl','LTN':'Latones (paneles)','FOM':'Absorbedores (foam)'}
PFX={'PCH':'PCh'}
S=collections.defaultdict(dict)
for p in P:
    m=re.match(r'^([A-Za-z]*)(\d+)$',p['codigo'] or '')
    if m and m.group(1).upper()!='SINCODIGO': S[m.group(1).upper()][int(m.group(2))]=p
order=list(NAME)
cols=6; cw,chh=300,350; pad=20
rows=(len(order)+cols-1)//cols
W=cols*cw+2*pad
def foto(p,w,h):
    im=Image.open(f"f/{p['id']}.webp").convert('RGB'); im=ImageOps.fit(im,(w,h)); return im
cards=Image.new('RGB',(W,rows*chh+10),'white'); d=ImageDraw.Draw(cards)
for i,k in enumerate(order):
    v=S[k]; mx=max(v); p=v[mx]; x=pad+(i%cols)*cw; y=(i//cols)*chh
    d.rounded_rectangle((x+6,y+6,x+cw-6,y+chh-6),14,outline=(210,205,198),width=2,fill=(250,249,247))
    d.text((x+16,y+14),NAME[k],font=f(19,True),fill=(30,30,30))
    cards.paste(foto(p,cw-32,170),(x+16,y+44))
    pre=PFX.get(k,k); last=p['codigo']; nxt=f"{pre}{mx+1:03d}" if k else f"{mx+1:03d}"
    d.text((x+16,y+222),'Último: '+last,font=f(22,True),fill=(21,101,192))
    mm=(p['marca']+' '+p['modelo']).strip()
    if len(mm)>30: mm=mm[:29]+'…'
    d.text((x+16,y+254),mm,font=f(15),fill=(90,90,90))
    d.text((x+16,y+286),'Siguiente: '+nxt,font=f(24,True),fill=(46,125,50))
# huecos
huecos=[]
for k in order:
    v=S[k]; mx=max(v)
    h=[i for i in range(1,mx+1) if i not in v and not (k=='' and i==777)]
    if h: huecos.append((k,h))
HU={('CDP',10):'vacío: usar en la próxima tapicería de puerta',('FOM',19):'no llegó foto de la FOM019: mándala si existe',('CRO',2):'CRO002 a CRO013 vacíos: se rellenan con los próximos crossmember'}
# tasks
T=[]

def pp(c): return next(p for p in P if p['codigo']==c)
T.append(dict(t='Falta el LADO del travesaño Toyota Rush (cinta R118)',fotos=[(pp('R118'),'✓ SE QUEDA CON SU CINTA R118','Travesaño piso trasero Toyota Rush',(46, 125, 50))],pasos=['El Picanto que cambiaron a R122 está bien: así se queda (ya lo cambié en el catálogo).','El travesaño Toyota Rush se queda con su cinta R118.','Solo escribir en esa cinta de qué LADO es (LH o RH).','Mandarme el lado por WhatsApp.']))
for a,b,m in [('FL198','FL193','KIA SPORTAGE 2023-25 ORG Tra LH'),('FL199','FL194','KIA SELTOS 2019-23 ORG Del RH'),('FL200','FL195','JEEP COMPASS 2019-24 ORG Del RH'),('FL201','FL196','CHERY TIGGO 4 ORG Del LH'),('FL202','FL197','KIA K3 2023-25 ORG Del LH')]:
    pass
# render tasks
tw=W; blocks=[]
for n,tk in enumerate(T,1):
    nf=len(tk['fotos']); ph=300; pw=(tw-2*pad-20*(nf-1))//nf if nf>1 else 620
    hpas=len(tk['pasos'])*58+20
    hb=70+ph+80+hpas+30
    b=Image.new('RGB',(tw,hb),'white'); dd=ImageDraw.Draw(b)
    dd.rounded_rectangle((pad,8,tw-pad,hb-8),16,outline=(198,40,40),width=3)
    dd.text((pad+20,22),f'TAREA {n}: '+tk['t'],font=f(30,True),fill=(198,40,40))
    for j,(p,cap,sub,col) in enumerate(tk['fotos']):
        x=pad+20+j*(pw+20) if nf>1 else pad+20
        w=pw-20 if nf>1 else pw
        b.paste(foto(p,w,ph),(x,70)); dd.rectangle((x-4,66,x+w+4,70+ph+4),outline=col,width=8)
        dd.text((x,70+ph+14),cap,font=f(22,True),fill=col); dd.text((x,70+ph+44),sub,font=f(20),fill=(60,60,60))
    y=70+ph+90
    for k2,ps in enumerate(tk['pasos'],1):
        dd.ellipse((pad+24,y,pad+68,y+44),fill=(198,40,40)); dd.text((pad+46,y+22),str(k2),font=f(24,True),fill='white',anchor='mm')
        dd.text((pad+84,y+8),ps,font=f(23),fill=(25,25,25)); y+=58
    blocks.append(b)
# assemble
top=150; hh=60+40*max(1,len(huecos))+30
tot=top+cards.height+hh+90+sum(b.height for b in blocks)+40
im=Image.new('RGB',(W,tot),'white'); D=ImageDraw.Draw(im)
D.text((pad,24),'Último código de cada serie y el próximo número a usar (15-dic-2026)',font=f(40,True),fill=(20,20,20))
D.text((pad,84),f'Catálogo: {len(P)} piezas · Azul = último que existe · Verde = el siguiente que hay que escribir en la cinta',font=f(22),fill=(90,90,90))
im.paste(cards,(0,top)); y=top+cards.height+10
D.text((pad,y),'HUECOS (códigos vacíos dentro de una serie):',font=f(28,True),fill=(20,20,20)); y+=50
for k,h in huecos:
    if len(h)>3:
        pre=PFX.get(k,k)
        D.text((pad+20,y),f'• {pre}{h[0]:03d} a {pre}{h[-1]:03d} ({len(h)} códigos) — faltan las fotos de esos códigos',font=f(24,True),fill=(198,40,40)); y+=40; continue
    for i in h:
        pre=PFX.get(k,k); c=f"{pre}{i:03d}"
        exp=HU.get((k,i),'vacío: usar en la próxima pieza de esa serie')
        D.text((pad+20,y),f'• {c} — {exp}',font=f(24),fill=(40,40,40)); y+=40
y+=20
D.rectangle((0,y,W,y+70),fill=(198,40,40))
D.text((pad,y+14),(f'CAMBIOS DE HOY — {len(T)} tarea(s): huecos y datos que faltan' if T else 'CAMBIOS DE HOY — Sin tareas hoy'),font=f(32,True),fill='white'); y+=80
for b in blocks: im.paste(b,(0,y)); y+=b.height
im=im.crop((0,0,W,y+20))
im.save('/home/claude/work/codigos_siguientes_y_huecos_15dic.jpg',quality=85)
print(im.size, huecos)
