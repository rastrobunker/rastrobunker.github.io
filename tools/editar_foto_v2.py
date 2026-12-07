# Edición 2026-12-07 (pedido del dueño): fondo liso y suave en TODA la foto (sin lona arrugada alrededor de la pieza),
# la pieza intacta (nunca se corta) y grande: la foto se encuadra justo a la pieza con margen chico.
import cv2,numpy as np,json,sys
from PIL import Image,ImageOps
from scipy import ndimage
sys.path.insert(0,'/home/claude'); import proc4
W,H=760,570
def mask(im,m):
    h,w=m.shape; L=max(h,w)
    rem=(m>25).astype(np.uint8)
    s=0.25; sm=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
    rk=cv2.resize(cv2.dilate(rem,np.ones((25,25),np.uint8)),(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
    lona=cv2.inpaint(sm,rk*255,9,cv2.INPAINT_TELEA); lona=cv2.medianBlur(lona,31)
    lona=cv2.GaussianBlur(lona.astype(np.float32),(0,0),20); lonaF=cv2.resize(lona,(w,h),interpolation=cv2.INTER_CUBIC)
    imf=cv2.GaussianBlur(im.astype(np.float32),(0,0),2)
    diff=np.abs(imf-lonaF).max(2)
    sat=cv2.cvtColor(im,cv2.COLOR_RGB2HSV)[...,1].astype(np.float32)
    lsat=cv2.cvtColor(np.clip(lonaF,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV)[...,1].astype(np.float32)
    dist=((diff>48)|((sat-lsat)>55)).astype(np.uint8)
    dist=cv2.morphologyEx(dist,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(dist)
    near=cv2.dilate(rem,np.ones((int(.03*L)|1,)*2,np.uint8)); keepd=np.zeros_like(dist)
    for i in range(1,k):
        c=lab==i
        if st[i,4]>0.0005*h*w and near[c].any(): keepd[c]=1
    keep=(rem|keepd).astype(np.uint8)
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.012*L)|1,)*2))
    # rellenar huecos chicos; los huecos grandes que son lona (ej. el centro de una defensa) quedan como fondo
    fill=ndimage.binary_fill_holes(keep).astype(np.uint8); hol=fill-keep
    k,lab,st,_=cv2.connectedComponentsWithStats(hol)
    for i in range(1,k):
        c=lab==i
        if st[i,4]<0.003*h*w or rem[c].mean()>0.5: keep[c]=1
    # quitar pedazos sueltos que no son pieza (pliegues de la lona, palitos)
    k,lab,st,_=cv2.connectedComponentsWithStats(keep); big=st[1:,4].max() if k>1 else 0
    keep=np.isin(lab,[i for i in range(1,k) if st[i,4]>=0.2*big]).astype(np.uint8)
    keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.004*L)|1,)*2))
    return keep,lonaF
def process(base,n,deg):
    im=np.array(ImageOps.exif_transpose(Image.open(f'{base}/src/{n}.jpg')).convert('RGB'))
    m=np.array(Image.open(f'{base}/masks/{n}.png').convert('L'))
    im=proc4.rot(im,deg); m=proc4.rot(m,deg); h,w=m.shape; L=max(h,w)
    keep,lonaF=mask(im,m)
    ys,xs=np.where(keep>0); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    pad=int(.045*max(x1-x0,y1-y0)); x0-=pad;x1+=pad;y0-=pad;y1+=pad
    bw,bh=x1-x0,y1-y0
    if bw/bh>W/H: nh=bw*H/W; y0-= (nh-bh)/2; bh=nh
    else: nw=bh*W/H; x0-=(nw-bw)/2; bw=nw
    x0,y0=int(round(x0)),int(round(y0)); bw,bh=int(round(bw)),int(round(bh))
    # lienzo del encuadre (puede salir de la foto: se rellena con el mismo fondo liso)
    P=max(0,-x0,-y0,x0+bw-w,y0+bh-h)+2
    imP=cv2.copyMakeBorder(im,P,P,P,P,cv2.BORDER_REPLICATE).astype(np.float32)
    kP=cv2.copyMakeBorder(keep,P,P,P,P,cv2.BORDER_CONSTANT,value=0)
    lP=cv2.copyMakeBorder(lonaF,P,P,P,P,cv2.BORDER_REPLICATE)
    cx,cy=x0+P,y0+P
    I=imP[cy:cy+bh,cx:cx+bw]; K=kP[cy:cy+bh,cx:cx+bw].astype(np.float32); Lo=lP[cy:cy+bh,cx:cx+bw]
    sc=W/bw
    I=cv2.resize(I,(W,H),interpolation=cv2.INTER_AREA); K=cv2.resize(K,(W,H),interpolation=cv2.INTER_AREA); Lo=cv2.resize(Lo,(W,H),interpolation=cv2.INTER_AREA)
    a=np.clip(cv2.GaussianBlur(K,(0,0),1.2),0,1); a=np.maximum(a,(K>0.5).astype(np.float32)*cv2.erode((K>0.5).astype(np.uint8),np.ones((3,3),np.uint8)))[...,None]
    t=np.linspace(0,1,H)[:,None,None]
    grad=np.array([222,219,214],np.float32)*(1-t)+np.array([182,178,172],np.float32)*t
    Lo=cv2.GaussianBlur(Lo,(0,0),40); Lo=Lo-Lo.mean((0,1))+grad.mean((0,1))
    bg=0.75*grad+0.25*Lo
    # sombra suave debajo de la pieza para que no se vea pegada
    sh=cv2.GaussianBlur(np.roll(K,(10,4),(0,1)),(0,0),14)[...,None]
    bg=bg*(1-0.22*np.clip(sh,0,1))
    out=I*a+bg*(1-a)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
