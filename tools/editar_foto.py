# EDICIÓN DE FOTOS APROBADA POR EL DUEÑO (3-dic-2026) — usar SIEMPRE para fotos de piezas.
# Igual que las fotos de los refuerzos R004-R008: foto completa en 760x570, la pieza intacta (nunca se corta
# ni se difumina, aunque toque el borde de la foto), la lona se mezcla 55% hacia gris claro neutro
# 214,211,206 (arriba) -> 170,166,160 (abajo) conservando un poco su textura; relleno suave del mismo gris.
# Zona de la pieza = máscara rembg (isnet-general-use, solo como guía) + todo lo que no parezca lona.
# Uso: python3 tools/editar_foto.py <foto.jpg> <mascara_rembg.png> <grados: 0|90|-90|180> <salida.webp>
#   (girar para que la cinta se lea derecha; webp calidad 75)
# Edición aprobada 2026-11-07 (la de siempre): foto completa, pieza intacta, la lona se mezcla 55% hacia un gris neutro 214,211,206 (arriba) -> 170,166,160 (abajo).
# La zona de la pieza se calcula como en proc4 (rembg + todo lo que no parece lona), para no cortar nada.
import cv2,numpy as np,json,sys
from PIL import Image,ImageOps
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import editar_foto_proc4 as proc4
W,H=760,570
def keepmask(base,n,deg):
    # reutiliza el cálculo de proc4 pero devolviendo imagen rotada y máscara
    _,keep=proc4.process(base,n,deg)
    im=np.array(ImageOps.exif_transpose(Image.open(f'{base}/src/{n}.jpg')).convert('RGB'))
    return proc4.rot(im,deg),keep
def process(base,n,deg):
    im,keep=keepmask(base,n,deg); h,w=keep.shape; L=max(h,w)
    r=max(12,int(0.02*L))
    alpha=cv2.GaussianBlur(keep.astype(np.float32),(0,0),r/2)
    alpha=np.maximum(alpha,cv2.erode(keep,np.ones((r,r),np.uint8)).astype(np.float32))[...,None]
    t=np.linspace(0,1,h)[:,None,None]
    grad=np.array([214,211,206],np.float32)*(1-t)+np.array([170,166,160],np.float32)*t
    imf=im.astype(np.float32)
    # quitar la luz desigual de la lona antes de mezclar (conserva su textura)
    low=cv2.GaussianBlur(cv2.resize(imf,(w//8,h//8)),(0,0),6); low=cv2.resize(low,(w,h))
    tex=imf-low+low.mean((0,1))
    bgm=0.45*tex+0.55*grad
    out=imf*alpha+bgm*(1-alpha)
    sc=min(W/w,H/h); nw,nh=round(w*sc),round(h*sc)
    o=cv2.resize(out,(nw,nh),interpolation=cv2.INTER_AREA)
    if (nw,nh)==(W,H): can=o
    else:
        x0,y0=(W-nw)//2,(H-nh)//2
        sm=cv2.resize(np.clip(bgm,0,255).astype(np.uint8),(max(8,w//6),max(8,h//6)),interpolation=cv2.INTER_AREA)
        km=cv2.resize(cv2.dilate(keep,np.ones((15,15),np.uint8)),(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
        cl=cv2.inpaint(sm,km*255,7,cv2.INPAINT_TELEA).astype(np.float32)
        cl=cv2.resize(cv2.GaussianBlur(cl,(0,0),4),(nw,nh),interpolation=cv2.INTER_CUBIC)
        ext=cv2.copyMakeBorder(cl,y0,H-nh-y0,x0,W-nw-x0,cv2.BORDER_REPLICATE)
        band=cv2.GaussianBlur(ext,(0,0),sigmaX=45,sigmaY=30)
        band=cv2.GaussianBlur(band,(0,0),20)
        fm=np.ones((nh,nw),np.float32);e=70;rp=np.linspace(0,1,e)**1.5
        if nh<H: fm[:e,:]*=rp[:,None];fm[-e:,:]*=rp[::-1][:,None]
        if nw<W: fm[:,:e]*=rp[None,:];fm[:,-e:]*=rp[::-1][None,:]
        a_s=cv2.resize(alpha[...,0],(nw,nh),interpolation=cv2.INTER_AREA)
        fm=np.maximum(fm,a_s)
        can=band.copy()
        can[y0:y0+nh,x0:x0+nw]=o*fm[...,None]+band[y0:y0+nh,x0:x0+nw]*(1-fm[...,None])
    return Image.fromarray(np.clip(can,0,255).astype(np.uint8))
if __name__=='__main__':
    # una foto: editar_foto.py foto.jpg mascara.png grados salida.webp  (usa carpeta temporal base/src y base/masks)
    import tempfile,shutil,os
    foto,mask,deg,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
    b=tempfile.mkdtemp(); os.makedirs(b+'/src'); os.makedirs(b+'/masks')
    shutil.copy(foto,b+'/src/x.jpg'); shutil.copy(mask,b+'/masks/x.png')
    process(b,'x',deg).save(out,quality=75)
