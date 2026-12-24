# post.py INDIR OUTDIR f0 f1 [step]
import OpenEXR,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,zoom
I,O,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); st=int(sys.argv[5]) if len(sys.argv)>5 else 1
W,H=1920,1080; os.makedirs(O,exist_ok=True); FD='/usr/share/fonts/opentype/inter/'
def blur(x,s):  # downsample for wide blurs
    k=max(1,int(s/3)); y=x[::k,::k] if k==1 else np.stack([np.asarray(Image.fromarray(x[...,c]).resize((x.shape[1]//k,x.shape[0]//k),Image.BOX)) for c in range(3)],-1)
    y=gaussian_filter(y,(s/k,s/k,0)); return y if k==1 else rs(y,x.shape[1],x.shape[0])
def rs(x,w,h,f=Image.BICUBIC): return np.stack([np.asarray(Image.fromarray(x[...,c].astype(np.float32)).resize((w,h),f)) for c in range(3)],-1)
rng=np.random.default_rng(5); N=900
R=np.c_[rng.random(N)*1.3-.15,rng.random(N),rng.random(N)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=1-.42*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)*2,0,1)[...,None]
KEY=[(0,3.2),(3.2,6.4),(6.4,9.6)]; BEAT=.4
for f in range(a,b,st):
    o=f'{O}/p{f:04d}.png'
    t=f/24; P={p.name():p.channels for p in OpenEXR.File(f'{I}/f{f:04d}.exr').parts}
    x=np.nan_to_num(np.asarray(P['ViewLayer.Combined']['ViewLayer.Combined'].pixels)[...,:3].astype(np.float32)); m=np.asarray(P['ViewLayer.Mist']['ViewLayer.Mist.Z'].pixels).astype(np.float32)
    x=np.clip(x,0,30); h0=x.shape[0]; s=h0/540
    m=np.clip(gaussian_filter(m,1.2*s),0,1)[...,None]**.75
    lum=np.minimum(x,6); w1=blur(lum,26*s); w2=blur(lum,70*s)
    fog=(.55*w1+.55*w2)*1.15+np.array([.022,.012,.05]); y=x*(1-.62*m)+fog*(.66*m)      # light scattering in wet air
    hot=np.maximum(np.minimum(x,14)-.9,0); y+=.10*blur(hot,2.5*s)+.09*blur(hot,9*s)+.07*blur(hot,30*s)
    # anamorphic streak from the brightest lamps
    hs=np.maximum(np.minimum(x,20)-6,0).mean(-1); y+=(gaussian_filter(hs,(.8*s,60*s))*.35)[...,None]*np.array([.45,.6,1.])
    y=np.minimum(y,2.2+.12*np.maximum(y-2.2,0)); y=rs(y/(1+y),W,H,Image.LANCZOS); y=np.clip(y,0,.93); y=y/(1-y); y=np.maximum(y,0)
    # rain
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); lit=np.clip(blur(rs(np.minimum(x,4),W,H),40).mean(-1),0,1.5)
    sl=[.05,.16,-.10][min(2,int(t//3.2+1e-6))]
    for u,v,z in R:
        L=22+110*z**2; sp=1.5+2.6*z; py=((v+t*sp)%1.25-.12)*H; px=(u*W+py*sl)%(W*1.1); d.line((px,py,px+L*sl,py+L),fill=int(34+90*z),width=1+int(z*2.2))
    r=gaussian_filter(np.asarray(im,np.float32)/255,.8); y+=(r*(.05+.75*lit))[...,None]*np.array([.85,.92,1.1])
    y*=1+(.10*math.exp(-((t-3.2)%BEAT)*9) if t>=3.2 else 0)
    y*=1.18; g=np.clip((y*(2.51*y+.03))/(y*(2.43*y+.59)+.14),0,1)**(1/2.2)
    l=g.mean(-1,keepdims=True); g=g+(1-l)**3*np.array([-.004,.002,.018]); g=l+(g-l)*1.06; g*=vig
    # sharpen the upscale lightly, then grain
    g+=.35*(g-gaussian_filter(g,(1.3,1.3,0))); g+=np.random.default_rng(f).normal(0,.011,(H,W,1))
    if t<.5: g*=t/.5
    if 3.2<=t<3.36: g+=(1-(t-3.2)/.16)*.75
    if 6.4<=t<6.5: g+=(1-(t-6.4)/.1)*.4
    if t>9.1: g*=max(0,(9.6-t)/.5)
    im=Image.fromarray((np.clip(g,0,1)*255).astype('uint8')); 
    if t>=7.6:
        k=min(1,(t-7.6)/.35)*min(1,max(0,(9.5-t)/.4)); ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov)
        F=ImageFont.truetype(FD+'Inter-ExtraBold.otf',132); F2=ImageFont.truetype(FD+'Inter-Bold.otf',34)
        def sp(tx,F,yy,gap):
            ww=sum(F.getlength(c) for c in tx)+gap*(len(tx)-1); q=(W-ww)/2
            for c in tx: d.text((q,yy),c,font=F,fill=255); q+=F.getlength(c)+gap
        sp('ELARA DRIFTS',F,150,18); sp('ELARA REMIX',F2,318,16)
        A=np.asarray(ov,np.float32)/255; gl=gaussian_filter(A,16); G=np.asarray(im,np.float32)/255
        G=G+k*gl[...,None]*np.array([1,.1,.55])*1.1; G=G*(1-k*A[...,None])+k*A[...,None]*np.array([1,.95,.98]); im=Image.fromarray((np.clip(G,0,1)*255).astype('uint8'))
    im.save(o,compress_level=1)
