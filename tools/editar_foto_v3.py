# Edición 2026-12-07 tarde ("como los refuerzos R005-R007"): foto limpia SIN recorte de la pieza (no se pega sobre un fondo),
# la lona se aclara y alisa hacia gris claro conservando un poco su textura y la sombra real; transición suave sin halo;
# encuadre justo a la pieza para que se vea grande (si el encuadre se sale de la foto, la lona se continúa en espejo sin la pieza).
import cv2,numpy as np,sys
from scipy import ndimage
from PIL import Image,ImageOps
sys.path.insert(0,'/home/claude'); import proc4,proc6
W,H=760,570
def process(base,n,deg,hueco=False):
    im=np.array(ImageOps.exif_transpose(Image.open(f'{base}/src/{n}.jpg')).convert('RGB'))
    m=np.array(Image.open(f'{base}/masks/{n}.png').convert('L'))
    im=proc4.rot(im,deg); m=proc4.rot(m,deg); h,w=m.shape; L=max(h,w)
    keep,lonaF=proc6.mask(im,m)
    rem=(m>25).astype(np.uint8)
    imf0=im.astype(np.float32); bl=cv2.GaussianBlur(imf0,(0,0),2)
    V=bl.max(2); Vl=np.maximum(lonaF.max(2),1)
    sat=cv2.cvtColor(im,cv2.COLOR_RGB2HSV)[...,1].astype(np.float32); lsat=cv2.cvtColor(np.clip(lonaF,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV)[...,1].astype(np.float32)
    # sombras sobre la lona (más oscuras pero del mismo color) que no son pieza: no se conservan como pieza
    r=V/Vl; sh=((r>0.3)&(r<0.9)&((sat-lsat)<25)&(rem==0)).astype(np.uint8)
    keep=(keep&(1-sh)).astype(np.uint8)
    # manchas sueltas fuera de lo que rembg ve como pieza (mugre de la lona): se quitan
    ext=cv2.morphologyEx((keep&(1-rem)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.008*L)|1,)*2))
    keep=((keep&rem)|ext).astype(np.uint8)
    k,lab,st,_=cv2.connectedComponentsWithStats(keep); big=st[1:,4].max() if k>1 else 0
    keep=np.isin(lab,[i for i in range(1,k) if st[i,4]>=0.02*big]).astype(np.uint8)
    # lona que se ve por dentro de la pieza (centro de defensas, ventanas): si tiene la misma textura arrugada que la lona, es fondo
    diff=np.abs(bl-lonaF).max(2)
    lk=(((diff<26)|((r>0.35)&(r<1.05)))&((sat-lsat)<20)).astype(np.uint8)&keep
    lk=cv2.morphologyEx(lk,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.012*L)|1,)*2))
    hp=np.abs(imf0-cv2.GaussianBlur(imf0,(0,0),max(3,L/300))).mean(2)
    out_l=(cv2.dilate(keep,np.ones((int(.03*L)|1,)*2,np.uint8))==0)
    hpl=np.median(hp[out_l]) if out_l.sum()>1000 else 1e9
    k,lab,st,_=cv2.connectedComponentsWithStats(lk) if hueco else (0,None,None,None)
    for i in range(1,k):
        if st[i,4]>0.015*h*w:
            c=lab==i
            if np.median(hp[c])>=0.7*hpl:
                reg=cv2.morphologyEx(c.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.04*L)|1,)*2))
                reg=ndimage.binary_fill_holes(reg)&((diff<55)|((r>0.3)&(r<1.1)&((sat-lsat)<25)))&(keep>0)
                ring=(cv2.dilate(reg.astype(np.uint8),np.ones((int(.015*L)|1,)*2,np.uint8))>0)&~reg&(keep>0)
                lkp=((diff<26)|((r>0.35)&(r<1.05)))&((sat-lsat)<20)
                if ring.sum()>200 and V[ring].mean()-V[reg].mean()>45 and lkp[reg].mean()>0.8: keep[ndimage.binary_fill_holes(reg)]=0
    ys,xs=np.where(keep>0); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    pad=int(.05*max(x1-x0,y1-y0)); x0-=pad;x1+=pad;y0-=pad;y1+=pad; bw,bh=x1-x0,y1-y0
    if bw/bh>W/H: nh=bw*H/W; y0-=(nh-bh)/2; bh=nh
    else: nw=bh*W/H; x0-=(nw-bw)/2; bw=nw
    x0,y0,bw,bh=int(round(x0)),int(round(y0)),int(round(bw)),int(round(bh))
    P=min(max(0,-x0,-y0,x0+bw-w,y0+bh-h)+2,min(h,w)-1)
    R=cv2.BORDER_REFLECT
    imP=cv2.copyMakeBorder(im,P,P,P,P,R).astype(np.float32)
    lP=cv2.copyMakeBorder(lonaF,P,P,P,P,R)
    kP=cv2.copyMakeBorder(keep,P,P,P,P,cv2.BORDER_CONSTANT,value=0)
    gP=cv2.copyMakeBorder(keep,P,P,P,P,R)-kP          # reflejos de la pieza fuera de la foto
    inside=np.zeros(kP.shape,np.float32); inside[P:P+h,P:P+w]=1
    sl=(slice(y0+P,y0+P+bh),slice(x0+P,x0+P+bw))
    I,Lo,K,G,In=imP[sl],lP[sl],kP[sl].astype(np.float32),gP[sl].astype(np.float32),inside[sl]
    hh,ww=K.shape; LL=max(hh,ww); s=max(3,.006*LL)
    A=cv2.GaussianBlur(cv2.dilate(K,np.ones((int(s)|1,)*2,np.uint8)),(0,0),s)
    A=np.maximum(A,cv2.erode(K,np.ones((3,3),np.uint8)))[...,None]
    Gs=np.clip(cv2.GaussianBlur(cv2.dilate(G,np.ones((int(3*s)|1,)*2,np.uint8)),(0,0),2*s),0,1)[...,None]
    q=8; sm=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(max(8,ww//q),max(8,hh//q))),(0,0),5),(ww,hh))
    low=sm(I); lowL=sm(Lo)
    lowb=low*(1-np.maximum(A,Gs))+lowL*np.maximum(A,Gs)
    # lo que no es lona (piso, pared, otras piezas, pies) fuera de la pieza: se vuelve fondo liso sin textura
    ring=(cv2.dilate(K,np.ones((int(6*s)|1,)*2,np.uint8))>0)&(cv2.dilate(K,np.ones((int(2*s)|1,)*2,np.uint8))==0)&(In>0.5)&(G<0.5)
    ref=np.median(I[ring],0) if ring.sum()>100 else np.median(I.reshape(-1,3),0)
    Ib=cv2.GaussianBlur(I,(0,0),max(2,LL/400))
    off=((np.abs(Ib-ref).max(2)>42)|(In<0.5)).astype(np.uint8)
    off=cv2.morphologyEx(off,cv2.MORPH_OPEN,np.ones((int(s)|1,)*2,np.uint8))
    off=cv2.dilate(off,np.ones((int(2*s)|1,)*2,np.uint8))
    off=np.maximum(off.astype(np.float32),G)
    offs=np.clip(cv2.GaussianBlur(off,(0,0),3*s),0,1)[...,None]*(1-A)
    Gs=np.maximum(Gs,offs)
    tex=(I-lowb)*(1-Gs)
    t=np.linspace(0,1,hh)[:,None,None]
    grad=np.array([220,217,212],np.float32)*(1-t)+np.array([184,180,174],np.float32)*t
    shade=np.clip(lowb.mean(2,keepdims=True)-cv2.GaussianBlur(lowL,(0,0),max(10,LL/60)).mean(2,keepdims=True),-60,0)*(1-Gs)
    bg=grad+0.18*cv2.GaussianBlur(tex,(0,0),1.5)+0.25*shade
    # fuera de la foto: transición suave al mismo gris
    Ins=cv2.GaussianBlur(In,(0,0),max(5,LL/150))[...,None]
    bg=bg*Ins+(grad+0.1*tex)*(1-Ins)
    out=I*A+bg*(1-A)
    out=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
