# Edición aprobada: foto completa, pieza intacta (zona = envolvente convexa dilatada de cada pieza), lona real alisada fuera de esa zona.
import cv2,numpy as np,json,sys
from PIL import Image,ImageOps
W,H=760,570
def rot(a,deg):
    return {90:lambda a:np.rot90(a,1),-90:lambda a:np.rot90(a,-1),180:lambda a:a[::-1,::-1]}.get(deg,lambda a:a)(a).copy()
def process(base,n,deg):
    im=np.array(ImageOps.exif_transpose(Image.open(f'{base}/src/{n}.jpg')).convert('RGB'))
    m=np.array(Image.open(f'{base}/masks/{n}.png').convert('L'))
    im=rot(im,deg); m=rot(m,deg); h,w=m.shape
    hard=(m>25).astype(np.uint8)
    k,lab,st,_=cv2.connectedComponentsWithStats(hard)
    keep=np.zeros_like(hard)
    if k>1:
        big=st[1:,4].max()
        for i in range(1,k):
            if st[i,4]>=0.004*big:
                pts=cv2.findNonZero((lab==i).astype(np.uint8)); hull=cv2.convexHull(pts); cv2.fillConvexPoly(keep,hull,1)
    r=max(15,int(0.03*max(h,w)))
    keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    alpha=cv2.GaussianBlur(keep.astype(np.float32),(0,0),r/2)
    alpha=np.maximum(alpha,cv2.erode(keep,np.ones((r,r),np.uint8)).astype(np.float32))[...,None]
    s=0.25; sm=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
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
    return Image.fromarray(np.clip(can,0,255).astype(np.uint8))
if __name__=='__main__':
    base,js=sys.argv[1],sys.argv[2]
    for p in json.load(open(js)):
        process(base,p['src'],p['rot']).save(f"{base}/out/{p['id']}.webp",quality=80)
