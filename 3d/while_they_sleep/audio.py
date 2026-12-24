import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000; T=28.6; n=int(T*SR); rng=np.random.default_rng(3); tt=np.arange(n)/SR
mix=np.zeros((n,2)); vo=np.zeros((n,2))
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,n-i)]; b[i:i+len(x)]+=x[:,None]*g*np.array([min(1,1-pan),min(1,1+pan)])
def noise(d): return rng.standard_normal(int(d*SR))
def env(d,a,r): 
    m=int(d*SR); e=np.ones(m); A=int(a*SR); R=int(r*SR); e[:A]=np.linspace(0,1,A)**1.5; e[m-R:]*=np.linspace(1,0,R)**1.5; return e
def ir(d,dec,lpf): x=noise(d)*np.exp(-np.arange(int(d*SR))/SR*dec); return lp(x,lpf)/np.sqrt((x**2).sum())
def rev(x,I,w): y=fftconvolve(np.r_[x,np.zeros(len(I))],I); y[:len(x)]=y[:len(x)]*w+x; y[len(x):]*=w; return y
HALL=ir(2.6,2.4,3500); OUTD=ir(1.1,5,2500)
def load(p):
    x,sr=sf.read(f'vo/{p}.wav'); x=resample_poly(x,2,1); return x/np.abs(x).max()
# wind bed, crickets
w=lp(noise(T),420)*(.6+.4*np.sin(tt*.7)+.25*np.sin(tt*1.9)); wind=np.ones(n); wind[(tt>11.5)&(tt<12)]=.0
add(mix,w*wind,0,.10); add(mix,bp(noise(T),4200,4700)*(np.sin(tt*2*np.pi*13)>.3)*(np.sin(tt*2*np.pi*.8)>0)*((tt<3.2)|((tt>12)&(tt<15.2))|((tt>18.8)&(tt<21.1))),0,.035,.4)
# engines: sum of firing harmonics with jitter
def engine(rpm,seed,load_):
    r=np.random.default_rng(seed); f=rpm/60*2; ph=2*np.pi*np.cumsum(f)/SR; x=0
    for h,a in ((.5,.7),(1,1),(1.5,.55),(2,.8),(2.5,.35),(3,.5),(4,.4),(5,.25),(6,.2),(8,.12)): x=x+a*np.sin(ph*h+r.uniform(0,6)+.35*np.sin(ph*.5))
    x=np.tanh(x*(.6+1.1*load_)); x+=.22*load_*bp(r.standard_normal(len(f)),300,2600)*(.5+.5*np.sin(ph)); return lp(x,900+3800*0+2600*np.mean(load_))
def curve(pts,d): p=np.array(pts); return np.interp(np.arange(int(d*SR))/SR,p[:,0],p[:,1])
idle=curve([(0,950),(3.2,980)],3.2); add(mix,engine(idle,1,np.full(len(idle),.15))*env(3.2,.3,.05),0,.055,-.4); add(mix,engine(idle*1.13,2,np.full(len(idle),.15))*env(3.2,.3,.05),0,.055,.4)
rv=curve([(0,1000),(.35,4200),(.7,1500),(1.0,1300),(1.35,5200),(1.75,1700),(2.0,5600),(2.35,5300),(2.75,6400),(3.1,4300),(3.8,6600)],3.8)
g=curve([(0,.3),(.35,.8),(.7,.3),(1.35,.9),(1.75,.35),(2.0,1),(2.35,1),(3.75,1),(3.8,0)],3.8); vol=curve([(0,.45),(2.3,.7),(3.35,1.35),(3.8,.5)],3.8)
add(mix,engine(rv,3,g)*vol,3.2,.13,-.35); add(mix,engine(rv[::1]*1.12+80*np.sin(np.arange(len(rv))/SR*9),4,g)*vol,3.2,.13,.35)
ch=curve([(0,4300),(1.1,6600),(1.15,4700),(1.62,6000),(1.7,4200),(4.5,3300)],4.5); gl=curve([(0,1),(1.6,1),(1.7,.18),(4.5,.12)],4.5); add(mix,engine(ch,5,gl)*(.35+.65*gl),7.0,.16)
add(mix,lp(engine(curve([(0,5200),(2.4,6800),(4.5,6000)],4.5),6,np.ones(int(4.5*SR))),900)*curve([(0,.9),(4.5,.1)],4.5),7.0,.07,-.4)
# tyres
def screech(d,f0,s): 
    r=np.random.default_rng(s); m=int(d*SR); f=f0*(1+.05*np.sin(np.arange(m)/SR*23)+.03*lp(r.standard_normal(m),30)*8); ph=2*np.pi*np.cumsum(f)/SR
    return (np.tanh(np.sin(ph)+.6*np.sin(ph*2.02)+.35*np.sin(3.01*ph))*.5+bp(r.standard_normal(m),f0*.8,f0*3))*.6
add(mix,screech(1.25,780,1)*env(1.25,.04,.6),5.5,.11,-.2); add(mix,screech(1.1,930,2)*env(1.1,.04,.6),5.55,.09,.2); add(mix,screech(1.5,860,3)*env(1.5,.9,.03),10.0,.16)
add(mix,lp(noise(4.5),1100)*curve([(0,.3),(4.5,1)],4.5),7,.10)
for i in range(7):   # useless pedal pumping
    t=8.65+i/2.6; add(mix,lp(noise(.09),260)*np.exp(-np.arange(int(.09*SR))/SR*45),t,1.1); 
# impact
m=int(1.6*SR); q=np.arange(m)/SR; boom=np.sin(2*np.pi*(38+60*np.exp(-q*14))*q)*np.exp(-q*4.5)*1.1; cr=noise(1.6)*np.exp(-q*11)*.9
met=sum(np.sin(2*np.pi*f*q+i)*np.exp(-q*(5+i)) for i,f in enumerate((311,523,877,1240,1733,2411,3170)))*.13
gls=np.zeros(m); 
for i in range(60): j=int(rng.uniform(.05,1.1)*SR); k=int(.05*SR); gls[j:j+k]+=np.sin(2*np.pi*rng.uniform(3500,9000)*np.arange(k)/SR)*np.exp(-np.arange(k)/SR*90)*rng.uniform(.03,.16)
add(mix,rev(np.tanh(boom+cr+met+gls),HALL,.35),11.48,.62)
ring=np.sin(2*np.pi*3900*np.arange(int(2.6*SR))/SR)*env(2.6,.02,2.4); add(mix,ring,11.6,.018)
# steam hiss, brake drip, lamp clunk, footsteps
add(mix,hp(noise(3.2),3000)*env(3.2,.4,.3),12,.018,.4)
def drip(): q=np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*(900+2600*q/.12)*q)*np.exp(-q*42)
for t in (16.2,17.4,18.6): add(mix,rev(drip(),HALL,.5),t,.22,.1)
clk=noise(.05)*np.exp(-np.arange(int(.05*SR))/SR*120)
for t,g_ in ((21.2,.3),(21.36,.55),(25.45,.55)): add(mix,rev(lp(clk,2600)+0,HALL,.6),t,g_)
hum=np.sin(2*np.pi*100*np.arange(int(4.1*SR))/SR)+.5*np.sin(2*np.pi*200*np.arange(int(4.1*SR))/SR); add(mix,hum*env(4.1,.05,.03),21.36,.012)
for i in range(5): 
    t=22.5+i*.62; s=lp(noise(.11),900)*np.exp(-np.arange(int(.11*SR))/SR*38); add(mix,rev(s,OUTD,.5),t,.16+.05*i,-.05)
# heartbeat and breath under the end, non-musical tension bed (low rumble cluster + riser)
def hb(): q=np.arange(int(.22*SR))/SR; return np.sin(2*np.pi*(46+30*np.exp(-q*30))*q)*np.exp(-q*17)
t=9.1
while t<11.3: add(mix,hb(),t,.42); add(mix,hb(),t+.19,.28); t+=.58
t=18.9
while t<25.4: add(mix,hb(),t,.34+.02*(t-19)); add(mix,hb(),t+.21,.22); t+=.92-.05*(t-18.9)
def bed(d,fs): q=np.arange(int(d*SR))/SR; return lp(sum(np.sin(2*np.pi*f*q+1.5*np.sin(q*.37*(i+1))) for i,f in enumerate(fs)),500)
add(mix,bed(8.4,(41,43.6,61.7,65))*env(8.4,2.5,.05),3.2,.045); add(mix,bed(7.1,(36.7,38.9,55,58.3,77))*env(7.1,2.5,.03),18.8,.06); add(mix,bed(6.6,(49,51.9))*env(6.6,1.5,.4),12.1,.04)
rs_=bp(noise(2.4),500,5000)*env(2.4,2.3,.02)**2; add(mix,rs_,9.05,.10); add(mix,bp(noise(1.6),300,3000)*env(1.6,1.5,.02)**2,24.25,.09)
q=np.arange(int(2.6*SR))/SR; add(mix,rev(np.sin(2*np.pi*(33+45*np.exp(-q*9))*q)*np.exp(-q*1.9),HALL,.3),25.85,.75)
# crowd laughter
for i,(t,p,g_) in enumerate(((.0,-.6,.3),(.25,.5,.26),(1.0,.2,.2),(.75,-.3,.24),(1.7,.7,.22),(2.05,-.7,.24),(.1,.1,.2),(1.3,-.5,.2),(2.3,.4,.2),(3.3,.6,.12),(3.9,-.6,.12))): x=load(f'h{i%6}'); add(mix,rev(bp(x,180,5200),OUTD,.7),t,g_*.75,p)
# voices
D={}
for p,t in (('n1',.45),('n2',3.45),('n3',7.35),('n3b',9.25),('n4',12.45),('n5',15.35),('n5b',17.35),('n6',19.05)): x=hp(load(p),85); add(vo,rev(x,OUTD,.08),t,.62); D[p]=(t,len(x)/SR)
for p,t in (('r1',21.6),('r2',22.7)):
    x=load(p); m=len(x); x=np.interp(np.arange(0,m,.90),np.arange(m),x); x=hp(np.tanh(x*1.6)*.75,70); x=x+.4*lp(x,250); add(vo,rev(x,HALL,.32),t,.56); D[p]=(t,len(x)/SR)
e=np.sqrt(lp((vo.mean(1))**2,6).clip(0)); duck=1-.55*np.clip(e/.08,0,1); out=mix*duck[:,None]+vo
out[(tt>11.95)&(tt<12.0)]*=1; out*=np.interp(tt,[0,.05,T-.6,T],[0,1,1,0])[:,None]; out=np.tanh(out*1.25); out*=.89/np.abs(out).max(); sf.write('mix.wav',out,SR); sf.write('vo_only.wav',vo/np.abs(vo).max()*.8,SR); print(D)
for a in np.arange(0,28,2): print(int(a),round(20*np.log10(np.sqrt((out[int(a*SR):int((a+2)*SR)]**2).mean())+1e-9),1),end=' | ')
