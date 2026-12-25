# post.py IN OUT f0 f1 step [scale]  : grade every frame, captions, title -> PNG
import sys,os; A=sys.argv; SC=float(A[6]) if len(A)>6 else 1
import grade as G,numpy as np,tl; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter
W,H=round(1080*SC)//2*2,round(1920*SC)//2*2; G.W,G.H=W,H; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); G.vig=1-.34*np.clip(((xx/W-.5)**2*1.3+(yy/H-.5)**2*1.5)*2,0,1)[...,None]
f_=lambda s:ImageFont.truetype(G.FD+'Inter-ExtraBold.otf',round(s*SC)); F1,FB,FT=f_(66),f_(104),f_(150); FS=f_(42)
LOOK=dict(city=(.6,1.25),dark=(.5,1.5),lake=(.45,1.15),splash=(.45,1.15),bolt=(.1,1.35),plaza=(.22,1.4),laugh=(.2,1.4),store=(.12,1.3),face=(.05,1.35),fridge=(.05,1.35),lift=(.05,1.3),vault=(.12,1.3),gate=(.4,1.8),eyes=(.4,1.7))
Wt=(1,1,1); R=(1,.30,.22); Yl=(1,.80,.22)
C=[(.3,1.6,'On your eighteenth birthday,',Wt),(1.6,2.65,'you get a divine power.',Wt),(2.7,3.65,'HUSS. HUSS. HUSS.',Yl),(3.85,5.7,'My best friend Elara|got water.',Wt),(6.0,7.1,'My neighbor got lightning.',Wt),(7.2,9.0,"He hasn't paid|an electric bill since.",Wt),(9.25,10.6,'At midnight, it was my turn.',Wt),(10.68,12.12,'HUSS. HUSS. HUSS.',Yl),(14.75,15.65,'*ding dong*',Yl),(15.95,16.85,"That's it?",Wt),(17.05,17.75,"That's my power?",Wt),(17.75,18.65,'DOORS?',Wt),(18.8,19.75,'Fridge doors.',Wt),(19.95,21.0,'Elevator doors.',Wt),(21.2,22.15,'The bank vault.',Wt),(22.45,23.95,"We don't talk about|the bank vault.",Wt),(24.2,25.3,'They call me DOORMAN.',Wt),(25.35,26.1,'HUSS. HUSS. HUSS.',Yl),(27.0,28.45,'Then I walked past|the old temple.',Wt),(28.55,30.5,'That door had been shut|for a thousand years.',Wt),(30.9,31.95,'*ding dong*',Yl),(32.15,33.0,'Oh no.',Wt),(33.25,34.95,'And every power in town|went out.',Wt),(37.95,39.1,'"Finally."',R),(39.2,40.35,'"The key."',R)]
def draw(g,tx,font,y,col,k=1,lh=82,dy=0,sh=.75):
    ov=Image.new('L',(W,H)); d=ImageDraw.Draw(ov); L=tx.split('|')
    for i,q in enumerate(L): d.text((W/2,(y+(i-(len(L)-1)/2)*lh+dy)*SC),q,font=font,fill=255,anchor='mm')
    A=np.asarray(ov,np.float32)[...,None]/255; S=np.clip(gaussian_filter(A[...,0],9*SC)*2.2,0,1)[...,None]; g=g*(1-sh*k*S); return g*(1-k*A)+k*A*np.array(col)
I,O=A[1],A[2]; os.makedirs(O,exist_ok=True)
for f in range(int(A[3]),int(A[4]),int(A[5])):
    o=f'{O}/p{f:04d}.png'; t=f/24+1e-6; p=f'{I}/f{f:04d}.exr'
    if os.path.exists(o): continue
    sh=next((k for k,(a,b) in tl.SH.items() if round(a*24)<=f<round(b*24)),'title')
    if sh=='title': g=np.zeros((H,W,3),np.float32)
    elif os.path.exists(p): g=G.grade(p,*LOOK[sh],seed=f)
    else: continue
    a,b=tl.SH[sh]
    if sh=='eyes': g=g*min(1,(t-a)/.5) if t-a<.5 else g
    if sh=='gate' and t-a<.3: g=g*(.3+.7*(t-a)/.3)
    if sh=='plaza': 
        q=t-a; 
        if 3.05<q<3.45: g=g+(1-g)*.75*max(0,1-(q-3.08)/.37)
    for c0,c1,tx,cl in C:
        if c0<=t<c1:
            k=min(1,(t-c0)/.09); big=cl!=Wt and tx[0]!='"'; y=1400 if sh in('city','dark') else 1450 if sh=='face' else 400
            g=draw(g,tx,f_(66+(1-k)*14) if not big else f_((78 if len(tx)>8 else 120)+(1-k)*22),y,cl,k)
    if t<2.6: k=min(1,t/.2)*(1-max(0,min(1,(t-2.3)/.3))); g=draw(g,'DOORMAN',f_(120),300,(1,.97,.9),k); g=draw(g,'EPISODE 1',FS,400,(1,.85,.4),k)
    if sh=='title':
        k=min(1,(t-a)/.12); g=draw(g,'WHO DID HE|LET OUT?',f_(150),860,(.98,.14,.10),k,lh=168)
        if t-a>.8: g=draw(g,'EPISODE 2 COMING NEXT',FS,1130,Wt,min(1,(t-a-.8)/.2))
    Image.fromarray((np.clip(g,0,1)*255).astype('uint8')).save(o,compress_level=1)
