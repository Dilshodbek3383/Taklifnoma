# audio.py OUT.wav : voices + synthesized SFX, 48 kHz stereo, placed on film time
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000; D=48.4; N=int(D*SR); mix=np.zeros((N,2)); wet=np.zeros((N,2)); voc=np.zeros(N); rng=np.random.default_rng(5)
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
for n,t in dict(n1=.35,n2=4.8,n3=7.55,n3b=9.0,n4=11.4,n5=18.6,n5b=19.75,n6=22.15,n6b=23.45,n6c=24.85,n6d=26.3,n7=28.3,n8=31.4,n8b=33.2,n9=37.1,n10=38.15).items(): vo(n,t)
def huss(t,g=.5,n=8):
    for i in range(n): vo(f'h{i}',t+rng.uniform(0,.05),g/ n**.5*1.3,.5,rng.choice([.94,1,1.06]),rng.uniform(-.8,.8),False)
def meme(t,g=1.25,v=0): vo(f'x{v}',t,g,.0,1,0,False)          # one dry voice, very close
def crowd(t,g=.7,rv=.55):
    for i in range(8): vo(f'x{i}',t+rng.uniform(0,.025),g/8**.5*1.3,rv,rng.choice([.97,1,1.03]),rng.uniform(-.8,.8),False)
meme(3.42); meme(12.86); crowd(13.52,1.0); meme(13.52,.7); meme(29.55,1.1); crowd(29.55,.45,.05)
for i in range(8): vo(f'l{i}',30.3+rng.uniform(0,.35),.32,.35,1,rng.uniform(-.8,.8),False)
def ding(t,g=.35):
    for f,o in((880,0),(698.5,.42)):
        q=T(1.6); put(sum(a*np.sin(2*np.pi*f*m*q)*np.exp(-q*k) for m,a,k in((1,1,3.2),(2.0,.35,5),(3.01,.18,8),(5.2,.06,14)))*np.minimum(1,q/.003),t+o,g*.5,0,.25)
def whoosh(t,d,g,a=300,b=3000): put(filt(nz(d),a,b)*np.sin(np.pi*T(d)/d)**2,t,g,0,.2)
def boom(t,g=.8,f=48,d=2.2): q=T(d); put(np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*9))))*np.exp(-q*2.4)+.25*filt(nz(d),60,400)*np.exp(-q*6),t,g,0,.3)
def bed(t0,t1,a,b,g,mod=.3): d=t1-t0; q=T(d); x=filt(nz(d),a,b); x/=x.std(); put(x*(1-mod+mod*np.sin(2*np.pi*.37*q))*env(d,.12,.12),t0,g)
def clack(t,g=.4,f=900): q=T(.18); put((np.sin(2*np.pi*f*q)*.4+filt(nz(.18),300,5000))*np.exp(-q*45),t,g,0,.12)
def pad(t0,t1,fs,g): # soft detuned chords
    d=t1-t0; q=T(d); put(filt(sum(np.sin(2*np.pi*f*q+rng.uniform(0,6))+.4*np.sin(2*np.pi*f*2.003*q) for f in fs),1800,None,'low')*env(d,.3,.35),t0,g,0,.4)
# city / lake / bolt
bed(0,4.6,200,1400,.022); pad(0,4.6,(146.8,220,293.7,370),.028); whoosh(.2,1.5,.35); whoosh(1.7,1.2,.25)
bed(4.6,7.4,150,2500,.05); pad(4.6,7.4,(164.8,246.9,329.6),.028); whoosh(4.7,2.4,.45,80,900)
for i in range(60): f=rng.uniform(500,1500); q=T(.06); put(np.sin(2*np.pi*(f*q+6000*q*q))*np.exp(-q*50),rng.uniform(4.7,7.3),.04,rng.uniform(-.7,.7),.2)
for t in np.arange(7.75,11.1,1/12):
    if rng.random()<.86: put(filt(nz(.08),1800,9000)*np.exp(-T(.08)*rng.uniform(25,70)),t,.10,.1)
q=T(3.4); put(np.sign(np.sin(2*np.pi*100*q))*env(3.4,.03,.05),7.75,.018)
# midnight beam
bed(11.2,16.4,120,900,.03); pad(11.2,14.2,(110,164.8,220),.03); whoosh(13.4,.9,.5,200,6000); boom(14.27,.75); pad(14.27,16.1,(220,277.2,329.6,440,659.3),.05)
q=T(.5); put(np.sin(2*np.pi*(300*q-220*q*q))*np.exp(-q*5),15.8,.2,0,.2)
# shop: silence, doors
bed(16.4,22.0,90,260,.018)
def steps(t0,t1,dt,g=.10):
    for t in np.arange(t0,t1,dt): put(filt(nz(.07),200,1800)*np.exp(-T(.07)*60),t,g,0,.1)
steps(16.45,17.35,.6); ding(17.35); whoosh(17.35,.7,.12,400,2500)
for t in (17.0,20.0): pass
# montage
steps(22,23.3,.56); clack(22.2); 
for k in range(8): clack(22.08+.09*k,.22,500+60*k)
bed(22.3,23.3,100,240,.03); steps(23.3,24.7,.56); ding(23.42,.25); whoosh(23.46,.5,.2,200,1500)
for k in range(9): clack(24.62+.05*k,.16,1500)
clack(25.0,.7,140); boom(25.05,.35,60,1.0); whoosh(25.05,.8,.3,80,700)
q=T(2.15); put(filt(np.sign(np.sin(2*np.pi*np.cumsum(np.where((q*2.1)%1<.5,740,560))/SR)),2200,None,'low')*env(2.15,.02,.1),25.85,.055,0,.35)
steps(26.45,28,.42)
bed(28,31.2,250,1800,.04); whoosh(28,1.2,.12)
# gate
bed(31.2,38,60,420,.05); pad(31.2,38,(55,58.3,82.4),.045); steps(31.3,35.0,.68,.12); ding(35.7,.38)
q=T(2.2); put(filt(nz(2.2),50,300)*env(2.2,.3,.5)*(1+.5*np.sin(2*np.pi*11*q)),35.75,.5,0,.4); put(np.sin(2*np.pi*np.cumsum(150+60*np.sin(q*3)+25*np.sin(q*37))/SR)*env(2.2,.4,.5),35.75,.05,0,.6)
# power down, splash, fall
q=T(1.2); put(np.sin(2*np.pi*np.cumsum(420*np.exp(-q*2.4)+30)/SR)*env(1.2,.01,.3),38.6,.25,0,.3); bed(38,40.3,150,900,.03); clack(38.75,.6,120)
for k in range(5): q=T(1.0); put(np.sin(2*np.pi*np.cumsum(1300-650*q+k*90)/SR)*env(1.0,.1,.3),39.0+.13*k,.03,rng.uniform(-.7,.7),.3)
whoosh(40.35,.9,.4,100,1500); q=T(1.3); put(filt(nz(1.3),120,6000)*np.minimum(1,q/.04)*np.exp(-q*2.6),41.1,.5,0,.3); boom(41.12,.5,42,1.2)
# voice behind the gate
bed(41.9,45.6,40,120,.035); pad(41.9,45.6,(41.2,43.7,61.7),.05); boom(42.85,.45,38)
for n,t in(('r1',43.0),('r2',44.35)): x=vo(n,t,1.5,.45,1.14); put(filt(x,60,300),t,.9)
boom(45.6,1.0,40,2.6); 
ir=nz(1.6)*np.exp(-T(1.6)*3.6); ir=filt(ir,250,5000); ir/=np.sqrt((ir**2).sum())
wet=np.stack([fftconvolve(wet[:,c],np.roll(ir,c*331))[:N] for c in(0,1)],1); out=mix+wet*.8
out*=np.minimum(1,(D-np.arange(N)/SR)/.3)[:,None]; out*=.8/np.abs(out).max()**.0
np.save('voc.npy',voc[::480]); sf.write(sys.argv[1],out/ max(1,np.abs(out).max()/.98),SR); print('peak',np.abs(out).max())
