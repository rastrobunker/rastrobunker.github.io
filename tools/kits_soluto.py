"""Fotos de los combos de Kia Soluto (piezas nuevas RH-) para Marketplace y la hoja de precios para talleres.
Fotos: pub/soluto/*.jpg (1080x810). Hoja: /tmp/r/oferta_soluto.jpg"""
import os
from PIL import Image,ImageDraw,ImageFont,ImageChops
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FP='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(n,w=800):
    f=ImageFont.truetype(FP,n); f.set_variation_by_axes([w]); return f
def rec(im,tol=12):
    d=ImageChops.difference(im,Image.new('RGB',im.size,'white')).convert('L').point(lambda v:255 if v>tol else 0)
    return im.crop(d.getbbox())
o=lambda i:Image.open(f'o/{i}.jpg').convert('RGB')
def blanco(im,*c):
    d=ImageDraw.Draw(im); [d.polygon(p,fill='white') for p in c]; return im
L=o(222);T=o(224);D7=o(229);W,H=D7.size
PZ={'def':o(228).crop((30,80,615,330)),'par':rec(o(219)),'ld':rec(L.crop((4,120,316,400))),'rd':rec(L.crop((325,120,638,400))),
    'lt':rec(T.crop((4,120,316,400))),'cl':rec(o(226)),'cr':rec(o(227)),'sop':rec(blanco(o(220),[(0,0),(480,0),(480,300),(420,286),(350,259),(265,217),(185,172),(145,149),(145,130),(0,130)])),
    'dt':rec(blanco(D7.crop((0,int(H*.56),W,H)),[(95,0),(425,0),(425,20),(95,22)])),'car':rec(D7.crop((0,0,W,int(H*.55))))}
def mete(C,im,x,y,w,h):
    k=min(w/im.width,h/im.height); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS)
    C.paste(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)))
def lam2(w,h):   # par de lámparas delanteras lado a lado
    c=Image.new('RGB',(w,h),'white'); mete(c,PZ['ld'],0,0,w//2-8,h); mete(c,PZ['rd'],w//2+8,0,w//2-8,h); return c
def cov2(w,h):
    c=Image.new('RGB',(w,h),'white'); mete(c,PZ['cl'],0,0,w//2-8,h); mete(c,PZ['cr'],w//2+8,0,w//2-8,h); return c
def tras(w,h):   # lámpara trasera + el carro por detrás
    c=Image.new('RGB',(w,h),'white'); mete(c,PZ['lt'],0,0,int(w*.58),h); mete(c,PZ['car'],int(w*.6),0,int(w*.4),h); return c
def foto(nom,titulo,tiles):
    C=Image.new('RGB',(1080,810),'white'); d=ImageDraw.Draw(C)
    d.text((452,62),titulo,font=F(38,900),fill='#c8102e',anchor='mm')
    for im,(x,y,w,h),t in tiles:
        d.rounded_rectangle((x,y,x+w,y+h),16,outline='#d9d4cc',width=2,fill='white')
        im=im(w-30,h-62) if callable(im) else im; mete(C,im,x+15,y+12,w-30,h-62)
        d.text((x+w/2,y+h-26),t,font=F(24,700),fill='#141414',anchor='mm')
    os.makedirs('pub/soluto',exist_ok=True); C.save(f'pub/soluto/{nom}.jpg',quality=88)
if __name__=='__main__':
    foto('frente','KIT FRENTE · SOLUTO',[(PZ['def'],(50,125,480,300),'Defensa delantera'),(PZ['par'],(550,125,480,300),'Parrilla'),
        (lam2,(50,440,480,270),'2 lámparas delanteras'),(cov2,(550,440,270,270),'2 covers halógena'),(PZ['sop'],(835,440,195,270),'2 soportes')])
    foto('trasero','KIT TRASERO · SOLUTO',[(PZ['dt'],(50,125,980,310),'Defensa trasera'),(tras,(50,450,980,260),'2 lámparas traseras (izquierda y derecha)')])
    foto('completo','FRENTE + TRASERO',[(PZ['def'],(50,125,480,285),'Defensa delantera'),(PZ['dt'],(550,125,480,285),'Defensa trasera'),
        (PZ['par'],(50,425,310,285),'Parrilla'),(lam2,(375,425,330,285),'2 lámparas delanteras'),(PZ['lt'],(720,425,310,285),'2 lámparas traseras')])
    foto('lamparas4','LAS 4 LÁMPARAS',[(lam2,(50,125,980,290),'2 delanteras'),(tras,(50,430,980,280),'2 traseras')])
    foto('par-del','PAR DELANTERO',[(PZ['ld'],(50,125,980,290),'Izquierda'),(PZ['rd'],(50,430,980,280),'Derecha')])
    foto('par-tras','PAR TRASERO',[(PZ['lt'],(50,125,600,585),'2 lámparas: izquierda y derecha'),(PZ['car'],(665,125,365,585),'Kia Soluto')])
    foto('covers','PAR DE COVERS',[(PZ['cl'],(50,125,480,585),'Izquierdo'),(PZ['cr'],(550,125,480,585),'Derecho')])
    # hoja de precios
    OF=[('completo','FRENTE + TRASERO','Todo lo del kit frente y del kit trasero',320,385),('frente','KIT FRENTE','Defensa, parrilla, 2 lámparas, 2 covers y 2 soportes',195,230),
        ('trasero','KIT TRASERO','Defensa trasera y 2 lámparas',135,155),('lamparas4','LAS 4 LÁMPARAS','2 delanteras y 2 traseras',170,210),
        ('par-del','PAR DELANTERO','2 lámparas delanteras',95,110),('par-tras','PAR TRASERO','2 lámparas traseras',85,100)]
    A=1610;C=Image.new('RGB',(1080,A),'#f3f1ed');d=ImageDraw.Draw(C)
    d.rectangle((0,0,1080,190),fill='#141414'); d.text((540,68),'KIA SOLUTO 2020-26',font=F(60,900),fill='white',anchor='mm')
    d.text((540,140),'PIEZAS NUEVAS · PRECIO POR COMBO',font=F(36,800),fill='#ff3b4e',anchor='mm')
    for n,(f,t,s,p,a) in enumerate(OF):
        x=30+(n%2)*520;y=215+(n//2)*425
        d.rounded_rectangle((x,y,x+500,y+405),18,fill='white',outline='#d9d4cc',width=2)
        im=Image.open(f'pub/soluto/{f}.jpg').crop((40,115,1040,720)); mete(C,im,x+12,y+10,476,240)
        d.text((x+20,y+280),t,font=F(29,900),fill='#141414',anchor='lm')
        z=F(19,600); ln=[];
        for w in s.split():
            if ln and d.textlength(ln[-1]+' '+w,font=z)<290: ln[-1]+=' '+w
            else: ln.append(w)
        for i,l in enumerate(ln): d.text((x+20,y+312+i*26),l,font=z,fill='#555',anchor='lm')
        d.text((x+480,y+335),f'${p}',font=F(58,900),fill='#1a8f3f',anchor='rm')
        q=f'sueltas ${a}';d.text((x+480,y+380),q,font=F(20,600),fill='#777',anchor='rm')
    d.rectangle((0,A-110,1080,A),fill='#141414')
    d.text((540,A-74),'WhatsApp 6160-1991',font=F(40,900),fill='white',anchor='mm');d.text((540,A-32),'Waze: Rastro Búnker · 8:00 a. m. a 5:00 p. m. · Fotos de referencia',font=F(22,600),fill='#ccc',anchor='mm')
    C.save('/tmp/r/oferta_soluto.jpg',quality=90)
    M=Image.new('RGB',(1640,1230),'gray')
    for i,f in enumerate(['completo','frente','trasero','lamparas4','par-del','par-tras','covers']): M.paste(Image.open(f'pub/soluto/{f}.jpg').resize((540,405)),(i%3*547,i//3*410))
    M.save('/tmp/r/kits.jpg')
