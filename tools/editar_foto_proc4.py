# Edición: foto completa; se conserva TODO lo que no parezca lona (rembg + diferencia contra la lona), solo se alisa la lona lejos de la pieza.
import cv2,numpy as np,json,sys
from PIL import Image,ImageOps
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from editar_foto_proc3 import rot,W,H
from scipy import ndimage
def process(base,n,deg):
    im=np.array(ImageOps.exif_transpose(Image.open(f'{base}/src/{n}.jpg')).convert('RGB'))
    m=np.array(Image.open(f'{base}/masks/{n}.png').convert('L'))
    im=rot(im,deg); m=rot(m,deg); h,w=m.shape; L=max(h,w)
    rem=(m>25).astype(np.uint8)
    # modelo de la lona: imagen sin la pieza, muy suavizada
    s=0.25; sm=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
    rk=cv2.resize(cv2.dilate(rem,np.ones((25,25),np.uint8)),(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
    lona=cv2.inpaint(sm,rk*255,9,cv2.INPAINT_TELEA); lona=cv2.medianBlur(lona,31)
    lona=cv2.GaussianBlur(lona.astype(np.float32),(0,0),20); lonaF=cv2.resize(lona,(w,h),interpolation=cv2.INTER_CUBIC)
    imf=cv2.GaussianBlur(im.astype(np.float32),(0,0),2)
    diff=np.abs(imf-lonaF).max(2)
    hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV); sat=hsv[...,1].astype(np.float32)
    lsat=cv2.cvtColor(np.clip(lonaF,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV)[...,1].astype(np.float32)
    distinto=((diff>48)|((sat-lsat)>55)).astype(np.uint8)
    distinto=cv2.morphologyEx(distinto,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    # quedarse con lo distinto que forma piezas (pegado a rembg o grande)
    k,lab,st,_=cv2.connectedComponentsWithStats(distinto)
    near=cv2.dilate(rem,np.ones((int(.03*L)|1,)*2,np.uint8))
    keepd=np.zeros_like(distinto)
    for i in range(1,k):
        comp=lab==i
        if st[i,4]>0.01*h*w or (near[comp].any() and st[i,4]>0.0005*h*w): keepd[comp]=1
    keep=(rem|keepd).astype(np.uint8)
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.02*L)|1,)*2))
    keep=ndimage.binary_fill_holes(keep).astype(np.uint8)
    r=max(12,int(0.025*L))
    keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    alpha=cv2.GaussianBlur(keep.astype(np.float32),(0,0),r/2)
    alpha=np.maximum(alpha,cv2.erode(keep,np.ones((r,r),np.uint8)).astype(np.float32))[...,None]
    # fondo: la misma lona alisada
    km=cv2.resize(keep,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
    bg=cv2.inpaint(sm,km*255,9,cv2.INPAINT_TELEA); bg=cv2.medianBlur(bg,21)
    bg=cv2.GaussianBlur(bg.astype(np.float32),(0,0),14)
    med=np.median(bg.reshape(-1,3),0); bg=0.5*bg+0.5*cv2.GaussianBlur(bg,(0,0),45)
    lum=bg.mean(2,keepdims=True); ml=med.mean(); bg=bg-(lum-ml)+np.clip(lum-ml,-14,14)
    bg=cv2.resize(bg,(w,h),interpolation=cv2.INTER_CUBIC)
    out=im.astype(np.float32)*alpha+bg*(1-alpha)
    sc=min(W/w,H/h); nw,nh=round(w*sc),round(h*sc)
    o=cv2.resize(out,(nw,nh),interpolation=cv2.INTER_AREA)
    if (nw,nh)==(W,H): can=o
    else:
        b=cv2.resize(bg,(nw,nh),interpolation=cv2.INTER_AREA); x0,y0=(W-nw)//2,(H-nh)//2
        can=cv2.GaussianBlur(cv2.resize(bg,(W,H),interpolation=cv2.INTER_AREA),(0,0),25)
        can=can*(np.median(b.reshape(-1,3),0)/np.maximum(np.median(can.reshape(-1,3),0),1))[None,None,:]
        fm=np.ones((nh,nw),np.float32);e=40;rp=np.linspace(0,1,e)
        fm[:,:e]*=rp[None,:];fm[:,-e:]*=rp[::-1][None,:];fm[:e,:]*=rp[:,None];fm[-e:,:]*=rp[::-1][:,None]
        can[y0:y0+nh,x0:x0+nw]=o*fm[...,None]+can[y0:y0+nh,x0:x0+nw]*(1-fm[...,None])
    return Image.fromarray(np.clip(can,0,255).astype(np.uint8)), keep
if __name__=='__main__':
    base,js=sys.argv[1],sys.argv[2]
    for p in json.load(open(js)):
        im,_=process(base,p['src'],p['rot']); im.save(f"{base}/out/{p['id']}.webp",quality=80)
