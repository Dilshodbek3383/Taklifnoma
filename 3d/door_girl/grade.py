# grade.py IN.exr OUT.png haze exposure [caption] : haze + bloom + film grade, 1080x1920
import OpenEXR,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
W,H=1080,1920; FD='/usr/share/fonts/opentype/inter/'
def rs(x,w,h,f=Image.BICUBIC): return np.stack([np.asarray(Image.fromarray(x[...,c].astype(np.float32)).resize((w,h),f)) for c in range(3)],-1)
def blur(x,s):
    k=max(1,int(s/3))
    if k==1: return gaussian_filter(x,(s,s,0))
    return rs(gaussian_filter(rs(x,x.shape[1]//k,x.shape[0]//k,Image.BOX),(s/k,s/k,0)),x.shape[1],x.shape[0])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=1-.34*np.clip(((xx/W-.5)**2*1.3+(yy/H-.5)**2*1.5)*2,0,1)[...,None]
F=ImageFont.truetype(FD+'Inter-ExtraBold.otf',66)
def grade(src,haze=.34,ex=1.3,seed=0,fogc=(.01,.013,.02),bloom=1):
    P={p.name():p.channels for p in OpenEXR.File(src).parts}
    x=np.clip(np.nan_to_num(np.asarray(P['ViewLayer.Combined']['ViewLayer.Combined'].pixels)[...,:3].astype(np.float32)),0,40); m=np.asarray(P['ViewLayer.Mist']['ViewLayer.Mist.Z'].pixels).astype(np.float32); s=x.shape[0]/960
    m=np.clip(gaussian_filter(m,1.2*s),0,1)[...,None]**.8; lum=np.minimum(x,4); fog=.5*blur(lum,26*s)+.5*blur(lum,90*s)+np.array(fogc); mm=m*haze; y=x*(1-mm)+fog*mm*1.05
    hot=np.maximum(np.minimum(x,12)-1.0,0); y+=bloom*(.08*blur(hot,2.5*s)+.07*blur(hot,10*s)+.06*blur(hot,36*s))
    y=np.minimum(y,2.2+.12*np.maximum(y-2.2,0)); y=np.clip(rs(y/(1+y),W,H,Image.LANCZOS),0,.93); y=y/(1-y)*ex
    g=np.clip((y*(2.51*y+.03))/(y*(2.43*y+.59)+.14),0,1)**(1/2.2)
    l=g.mean(-1,keepdims=True); g=g+(1-l)**3*np.array([-.004,.003,.012])+l**2*np.array([.015,.004,-.012]); g=l+(g-l)*1.05; g*=vig
    g+=.35*(g-gaussian_filter(g,(1.3,1.3,0))); return g+np.random.default_rng(seed).normal(0,.010,(H,W,1))
def cap(g,tx,col=(1,1,1),y=1330,F=F,lh=82):
    ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov); L=tx.split('|')
    for i,q in enumerate(L): d.text((W/2,y+(i-(len(L)-1)/2)*lh),q,font=F,fill=255,anchor='mm')
    A=np.asarray(ov,np.float32)[...,None]/255; S=np.clip(gaussian_filter(A[...,0],9)*2.2,0,1)[...,None]; g=g*(1-.75*S); return g*(1-A)+A*np.array(col)
if __name__=='__main__':
    a=sys.argv; g=grade(a[1],float(a[3]),float(a[4]))
    if len(a)>5: g=cap(g,a[5])
    Image.fromarray((np.clip(g,0,1)*255).astype('uint8')).save(a[2])
