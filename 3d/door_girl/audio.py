# audio.py OUT.wav : voices + synthesized SFX, 48 kHz stereo, placed on film time
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000; D=43.0; N=int(D*SR); mix=np.zeros((N,2)); wet=np.zeros((N,2)); voc=np.zeros(N); rng=np.random.default_rng(5)
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,a,b=None,k='band'): return sosfilt(butter(2,a if b is None else (a,b),k,fs=SR,output='sos'),x)
def env(d,a,r): t=T(d); return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t)/r))
nz=lambda d:rng.standard_normal(int(d*SR))
def put(x,t,g=1,pan=0,rv=0):
    i=int(t*SR); x=x[:max(0,N-i)]*g; s=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.414; mix[i:i+len(x)]+=s; wet[i:i+len(x)]+=s*rv
def vo(n,t,g=1,rv=.06,rate=1,pan=0,duck=True):
    x,sr=sf.read(f'vo/{n}.wav'); x=x if x.ndim==1 else x.mean(1); x=resample_poly(x,int(SR*rate),sr); x=x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.15
    put(x,t,g,pan,rv); i=int(t*SR)
    if duck: voc[i:i+len(x)]=1
    return x
D0=None
for n,t in dict(n1=.3,n2=3.85,n3=6.0,n3b=7.2,n4=9.25,n5=16.0,n5b=17.05,n6=18.8,n6b=19.95,n6c=21.2,n6d=22.45,n7=24.2,n8=27.0,n8b=28.55,n9=32.2,n10=33.25).items(): vo(n,t)
vo('m3',2.72,1.3,0,1,0,False); vo('m6',10.68,1.35,0,1,0,False); vo('m3',25.33,1.3,0,1,0,False)
for i in range(8): vo(f'l{i}',25.95+rng.uniform(0,.3),.32,.3,1,rng.uniform(-.8,.8),False)
def ding(t,g=.35):
    for f,o in((880,0),(698.5,.42)):
        q=T(1.6); put(sum(a*np.sin(2*np.pi*f*m*q)*np.exp(-q*k) for m,a,k in((1,1,3.2),(2.0,.35,5),(3.01,.18,8),(5.2,.06,14)))*np.minimum(1,q/.003),t+o,g*.5,0,.25)
def whoosh(t,d,g,a=300,b=3000): put(filt(nz(d),a,b)*np.sin(np.pi*T(d)/d)**2,t,g,0,.2)
def boom(t,g=.8,f=48,d=2.2): q=T(d); put(np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*9))))*np.exp(-q*2.4)+.25*filt(nz(d),60,400)*np.exp(-q*6),t,g,0,.3)
def bed(t0,t1,a,b,g,mod=.3): d=t1-t0; q=T(d); x=filt(nz(d),a,b); x/=x.std(); put(x*(1-mod+mod*np.sin(2*np.pi*.37*q))*env(d,.12,.12),t0,g)
def clack(t,g=.4,f=900): q=T(.18); put((np.sin(2*np.pi*f*q)*.4+filt(nz(.18),300,5000))*np.exp(-q*45),t,g,0,.12)
def pad(t0,t1,fs,g): # soft detuned chords
    d=t1-t0; q=T(d); put(filt(sum(np.sin(2*np.pi*f*q+rng.uniform(0,6))+.4*np.sin(2*np.pi*f*2.003*q) for f in fs),1800,None,'low')*env(d,.3,.35),t0,g,0,.4)
def steps(t0,t1,dt,g=.10):
    for t in np.arange(t0,t1,dt): put(filt(nz(.07),200,1800)*np.exp(-T(.07)*60),t,g,0,.1)

# city / lake / bolt
bed(0,3.7,200,1400,.022); pad(0,3.7,(146.8,220,293.7,370),.028); whoosh(.2,1.4,.35); whoosh(1.5,1.2,.25)
bed(3.7,5.9,150,2500,.05); pad(3.7,5.9,(164.8,246.9,329.6),.028); whoosh(3.75,2.1,.45,80,900)
for i in range(50): f=rng.uniform(500,1500); q=T(.06); put(np.sin(2*np.pi*(f*q+6000*q*q))*np.exp(-q*50),rng.uniform(3.8,5.8),.04,rng.uniform(-.7,.7),.2)
for t in np.arange(6.25,9.02,1/12):
    if rng.random()<.86: put(filt(nz(.08),1800,9000)*np.exp(-T(.08)*rng.uniform(25,70)),t,.10,.1)
q=T(2.8); put(np.sign(np.sin(2*np.pi*100*q))*env(2.8,.03,.05),6.25,.018)
# midnight beam
bed(9.1,13.8,120,900,.03); pad(9.1,12.1,(110,164.8,220),.03); whoosh(11.35,.85,.45,200,6000); boom(12.17,.75); pad(12.17,13.7,(220,277.2,329.6,440,659.3),.05)
q=T(.5); put(np.sin(2*np.pi*(300*q-220*q*q))*np.exp(-q*5),13.35,.2,0,.2)
# shop: silence, doors, his face
bed(13.8,18.7,90,260,.018); steps(13.85,14.75,.6); ding(14.75); whoosh(14.75,.7,.12,400,2500)
q=T(2.9); put(np.sin(2*np.pi*120*q)*.6*env(2.9,.2,.1)+.3*np.sin(2*np.pi*240*q)*env(2.9,.2,.1),15.75,.012)   # fridge hum of an empty shop
# montage
steps(18.7,19.85,.56); clack(18.85)
for k in range(8): clack(18.76+.09*k,.22,500+60*k)
bed(18.95,19.85,100,240,.03); steps(19.85,21.1,.56); ding(19.97,.25); whoosh(20.01,.5,.2,200,1500)
for k in range(9): clack(21.02+.05*k,.16,1500)
clack(21.4,.7,140); boom(21.45,.35,60,1.0); whoosh(21.45,.8,.3,80,700)
q=T(1.75); put(filt(np.sign(np.sin(2*np.pi*np.cumsum(np.where((q*2.1)%1<.5,740,560))/SR)),2200,None,'low')*env(1.75,.02,.1),22.25,.055,0,.35)
steps(22.85,24,.42)
bed(24,26.9,250,1800,.04); whoosh(24,1.2,.12)
# gate
bed(26.9,33.1,60,420,.05); pad(26.9,33.1,(55,58.3,82.4),.045); steps(27.0,30.2,.68,.12); ding(30.9,.38)
q=T(2.1); put(filt(nz(2.1),50,300)*env(2.1,.3,.5)*(1+.5*np.sin(2*np.pi*11*q)),30.95,.5,0,.4); put(np.sin(2*np.pi*np.cumsum(150+60*np.sin(q*3)+25*np.sin(q*37))/SR)*env(2.1,.4,.5),30.95,.05,0,.6)
# power down, splash, fall
q=T(1.2); put(np.sin(2*np.pi*np.cumsum(420*np.exp(-q*2.4)+30)/SR)*env(1.2,.01,.3),33.65,.25,0,.3); bed(33.1,35.3,150,900,.03); clack(33.8,.6,120)
for k in range(5): q=T(1.0); put(np.sin(2*np.pi*np.cumsum(1300-650*q+k*90)/SR)*env(1.0,.1,.3),34.0+.13*k,.03,rng.uniform(-.7,.7),.3)
whoosh(35.35,.9,.4,100,1500); q=T(1.3); put(filt(nz(1.3),120,6000)*np.minimum(1,q/.04)*np.exp(-q*2.6),36.25,.55,0,.3); boom(36.27,.5,42,1.2)
# voice behind the gate
bed(36.9,40.4,40,120,.035); pad(36.9,40.4,(41.2,43.7,61.7),.05); boom(37.85,.45,38)
for n,t in(('r1',38.0),('r2',39.25)): x=vo(n,t,1.5,.45,1.14); put(filt(x,60,300),t,.9)
boom(40.4,1.0,40,2.4)
ir=nz(1.6)*np.exp(-T(1.6)*3.6); ir=filt(ir,250,5000); ir/=np.sqrt((ir**2).sum())
wet=np.stack([fftconvolve(wet[:,c],np.roll(ir,c*331))[:N] for c in(0,1)],1); out=mix+wet*.8
out*=np.minimum(1,(D-np.arange(N)/SR)/.3)[:,None]; out*=.8/np.abs(out).max()**.0
np.save('voc.npy',voc[::480]); sf.write(sys.argv[1],out/ max(1,np.abs(out).max()/.98),SR); print('peak',np.abs(out).max())
