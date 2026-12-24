# post1.py IN OUT f0 f1 step : grade + captions, 1080x1920
import OpenEXR,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
I,O,a,b,st=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); W,H=1080,1920; os.makedirs(O,exist_ok=True); FD='/usr/share/fonts/opentype/inter/'
def rs(x,w,h,f=Image.BICUBIC): return np.stack([np.asarray(Image.fromarray(x[...,c].astype(np.float32)).resize((w,h),f)) for c in range(3)],-1)
def blur(x,s):
    k=max(1,int(s/3)); 
    if k==1: return gaussian_filter(x,(s,s,0))
    return rs(gaussian_filter(rs(x,x.shape[1]//k,x.shape[0]//k,Image.BOX),(s/k,s/k,0)),x.shape[1],x.shape[0])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=1-.40*np.clip(((xx/W-.5)**2*1.3+(yy/H-.5)**2*1.5)*2,0,1)[...,None]
CAP=[(.45,1.65,'They were laughing'),(1.65,2.95,'before the race even started.'),(3.45,4.55,'My old car,'),(4.55,6.6,'against the fastest man\non this mountain.'),(7.35,8.85,'Then I hit the brakes.'),(9.25,10.7,'And nothing happened.'),(12.45,13.6,'They said I lost.'),(13.6,15.0,'And they all went home.'),(15.35,17.15,"But my brake line\ndidn't break."),(17.35,18.7,'It was CUT.'),(19.05,20.95,'And someone had\nstayed behind.'),(21.6,22.65,'"Elara."'),(22.7,24.0,'"You were supposed'),(24.0,25.8,'to go over the edge."')]
F=ImageFont.truetype(FD+'Inter-ExtraBold.otf',68); FB=ImageFont.truetype(FD+'Inter-ExtraBold.otf',112); FS=ImageFont.truetype(FD+'Inter-Bold.otf',40); FM=ImageFont.truetype(FD+'Inter-ExtraBold.otf',84)
def sp(d,tx,F,y,gap,fill=255):
    ww=sum(F.getlength(c) for c in tx)+gap*(len(tx)-1); q=(W-ww)/2
    for c in tx: d.text((q,y),c,font=F,fill=fill); q+=F.getlength(c)+gap
def over(g,ov,colr,k,glow=None,sh=.75):
    A=np.asarray(ov,np.float32)[...,None]/255; S=np.clip(gaussian_filter(A[...,0],9)*2.2,0,1)[...,None]
    g=g*(1-sh*k*S)
    if glow is not None: g=g+k*gaussian_filter(A[...,0],20)[...,None]*np.array(glow)
    return g*(1-k*A)+k*A*np.array(colr)
ex=lambda t0,t,r: min(1,max(0,(t-t0)/r))
for f in range(a,b,st):
    o=f'{O}/p{f:04d}.png'; t=f/24
    if os.path.exists(o): continue
    if 276<=f<288 or f>=622: g=np.zeros((H,W,3),np.float32)
    else:
        P={p.name():p.channels for p in OpenEXR.File(f'{I}/f{f:04d}.exr').parts}
        x=np.clip(np.nan_to_num(np.asarray(P['ViewLayer.Combined']['ViewLayer.Combined'].pixels)[...,:3].astype(np.float32)),0,30); m=np.asarray(P['ViewLayer.Mist']['ViewLayer.Mist.Z'].pixels).astype(np.float32)
        s=x.shape[0]/960; macro=15.2<=t<18.8
        m=np.clip(gaussian_filter(m,1.2*s),0,1)[...,None]**.8*(0 if macro else 1); far=(m>.97)   # sky keeps its own colour
        lum=np.minimum(x,5); fog=.5*blur(lum,26*s)+.55*blur(lum,80*s)+np.array([.010,.013,.022]); mm=m*.34; y=x*(1-mm)+fog*mm*1.05
        hot=np.maximum(np.minimum(x,14)-.9,0); y+=.10*blur(hot,2.5*s)+.08*blur(hot,10*s)+.07*blur(hot,34*s)
        hs=np.maximum(np.minimum(x,20)-6,0).mean(-1); y+=(gaussian_filter(hs,(.8*s,50*s))*.28)[...,None]*np.array([.5,.65,1.])
        y=np.minimum(y,2.2+.12*np.maximum(y-2.2,0)); y=np.clip(rs(y/(1+y),W,H,Image.LANCZOS),0,.93); y=y/(1-y)*1.32
        g=np.clip((y*(2.51*y+.03))/(y*(2.43*y+.59)+.14),0,1)**(1/2.2)
        l=g.mean(-1,keepdims=True); g=g+(1-l)**3*np.array([-.004,.004,.014])+l**2*np.array([.02,.005,-.015]); g=l+(g-l)*1.03; g*=vig
        g+=.35*(g-gaussian_filter(g,(1.3,1.3,0))); g+=np.random.default_rng(f).normal(0,.012,(H,W,1))
        if t<.25: g*=.4+.6*t/.25
        if 11.42<=t<11.5: g=g+(1-g)*.85
        if 12<=t<12.4: g*=(t-12)/.4
        if t>=25.45: g*=.7
    for c0,c1,tx in CAP:
        if c0<=t<c1:
            k=ex(c0,t,.10); ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov); L=tx.split('\n'); big=tx=='It was CUT.'; ff=FB if big else F; lh=84 if not big else 130; y0=1330-len(L)*lh/2+(1-k)*14
            for i,q in enumerate(L): d.text((W/2,y0+i*lh),q,font=ff,fill=255,anchor='mm')
            riv=tx[0]=='"' or tx[-1]=='"'; g=over(g,ov,(1,.30,.24) if riv or big else (1,1,1),k)
    if t<2.9:
        k=ex(.15,t,.3)*(1-ex(2.5,t,.35)); ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov); sp(d,'WHILE THEY SLEEP',FM.font_variant(size=70),262,7); sp(d,'EPISODE 1',FS,356,12); g=over(g,ov,(1,.97,.94),k,(.25,.05,.05),.45)
    if t>=26.05:
        k=ex(26.05,t,.2); ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov); sp(d,'WHO CUT',FB.font_variant(size=140),700,8); sp(d,'THE LINE?',FB.font_variant(size=140),856,8); g=over(g,ov,(.96,.12,.10),k,(.5,.03,.02),0)
        k=ex(26.7,t,.25); ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov); sp(d,'EPISODE 2 COMING NEXT',FS,1080,8); g=over(g,ov,(1,1,1),k,None,0)
    Image.fromarray((np.clip(g,0,1)*255).astype('uint8')).save(o,compress_level=1)
