# Edición suave: foto real, sin recorte de la pieza. Encuadre con margen, lona suavizada solo lejos de la pieza.
import numpy as np, cv2, sys
from PIL import Image, ImageOps
sys.path.insert(0,'/home/claude'); import proc4
def process(base,n,deg,M=0.09):
    im=np.array(ImageOps.exif_transpose(Image.open(f'{base}/src/{n}.jpg')).convert('RGB'))
    m=np.array(Image.open(f'{base}/masks/{n}.png').convert('L'))
    im=proc4.rot(im,deg); m=proc4.rot(m,deg); h,w=m.shape; L=max(h,w)
    b=(m>20).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(b)
    big=st[1:,4].max(); keep=np.zeros_like(b)
    for i in range(1,k):
        if st[i,4]>=0.01*big: keep[lab==i]=1
    ys,xs=np.where(keep); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    # lona lisa: mezcla de fondo muy suavizado (sin la pieza) + un poco de textura
    f=im.astype(np.float32); near=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.03*L)|1,)*2))
    wbg=(1-near).astype(np.float32); s=.05*L
    num=cv2.GaussianBlur(f*wbg[...,None],(0,0),s); den=cv2.GaussianBlur(wbg,(0,0),s)[...,None]+1e-3
    bg=num/den; tex=f-cv2.GaussianBlur(f,(0,0),.01*L)
    bgs=bg.copy(); bg=bg+0.25*tex
    far=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.07*L)|1,)*2))
    a=cv2.GaussianBlur((1-far).astype(np.float32),(0,0),.025*L)[...,None]
    out=f*(1-a)+bg*a
    # encuadre 4:3 con margen, sin cortar la pieza
    cx,cy=(x0+x1)/2,(y0+y1)/2; bw=(x1-x0)*(1+2*M); bh=(y1-y0)*(1+2*M)
    if bw/bh>4/3: bh=bw*3/4
    else: bw=bh*4/3
    X0,Y0=int(round(cx-bw/2)),int(round(cy-bh/2)); X1,Y1=X0+int(bw),Y0+int(bh)
    pl,pt,pr,pb=max(0,-X0),max(0,-Y0),max(0,X1-w),max(0,Y1-h)
    o=np.clip(out,0,255).astype(np.uint8)
    if pl or pt or pr or pb:
        # lo agregado fuera de la foto: lona lisa (fondo sin la pieza), nunca reflejo de la pieza
        fill=cv2.copyMakeBorder(np.clip(bgs,0,255).astype(np.uint8),pt,pb,0,0,cv2.BORDER_REFLECT)
        fill=cv2.copyMakeBorder(fill,0,0,pl,pr,cv2.BORDER_REPLICATE).astype(np.float32)
        fill=cv2.GaussianBlur(fill,(0,0),.04*L)
        lona=np.median(f[(1-far).astype(bool)],axis=0) if (1-far).sum()>100 else np.median(f.reshape(-1,3),axis=0)
        dev=np.abs(fill-lona).max(axis=2,keepdims=True); wl=cv2.GaussianBlur(np.clip((dev-30)/30,0,1),(0,0),.03*L)[...,None]
        fill=fill*(1-wl)+lona*wl  # si el borde de la foto es oscuro o raro, usar el color de la lona
        oo=fill.copy(); oo[pt:pt+h,pl:pl+w]=o
        pad=np.ones(oo.shape[:2],np.float32); pad[pt:pt+h,pl:pl+w]=0
        pad=cv2.GaussianBlur(pad,(0,0),.015*L)[...,None]
        o=np.clip(oo*(1-pad)+fill*pad,0,255).astype(np.uint8)
    o=o[Y0+pt:Y1+pt,X0+pl:X1+pl]
    return Image.fromarray(o).resize((760,570),Image.LANCZOS)
