# huss.py : fast dry meme huss (3+3). Natural TTS words, raised by plain varispeed (no vocoder), set on an uneven grid
import numpy as np,soundfile as sf,librosa,sys,math
from scipy.signal import butter,sosfilt
SR=48000; GRID=(0,.215,.395); F0=(312,378,374); bp=lambda y,a,b:sosfilt(butter(3,(a,b),'band',fs=SR,output='sos'),y)
def word(f,target):
    x,sr=sf.read(f); x=librosa.resample(x.astype(float),orig_sr=sr,target_sr=SR); lo=np.convolve(np.abs(bp(x,200,1500)),np.ones(480)/480,'same'); p=int(lo.argmax())
    f0=np.median(librosa.yin(x[max(0,p-1500):p+3500],fmin=80,fmax=450,sr=SR,frame_length=2400,hop_length=240)); r=min(target/f0,2.0); y=librosa.resample(x,orig_sr=int(SR*r),target_sr=SR); p=int(p/r)
    return y,p,r
def rms(y): return np.sqrt((y**2).mean()+1e-12)
def triple(v,scale=1.0,VL=.062,SG=-13):
    """H + short vowel, then the word's own hiss pulled forward so every huss ends in a full 's'"""
    o=np.zeros(int(.74*SR)); X=int(.016*SR)
    for j,(g,f) in enumerate(zip(GRID,F0)):
        y,p,r=word(f'hc/{v}_{"S" if j==0 else "s"}.wav',f*scale); a=max(0,p-int(.060*SR)); L=(GRID[j+1]-g if j<2 else .24)+.018
        cut=p+int(VL*SR); hd=y[a:cut].copy(); hd[-X:]*=np.linspace(1,0,X)
        hi=np.convolve(np.abs(bp(y,3000 if j==0 else 5000,14000)),np.ones(960)/960,'same'); lo=np.convolve(np.abs(bp(y,200,1500)),np.ones(960)/960,'same'); q=hi*(lo<.12*lo.max()); q[:p]=0; m=int(q.argmax()); n=int(L*SR)-len(hd)+X
        w=int(.035*SR); core=y[max(p,m-w):m+w]; sg=core
        while len(sg)<n: k=min(len(core)//2,700); core2=core[::1]; sg=np.concatenate([sg[:-k],sg[-k:]*np.linspace(1,0,k)**.5+core2[:k]*np.linspace(0,1,k)**.5,core2[k:]])
        sg=sg[:n].copy(); sg=bp(sg,1500,15000); t=np.arange(n)/SR; sg*=np.minimum(1,t/.016)*np.clip((n/SR-t)/.045,0,1); sg*=rms(hd[-int(.09*SR):])*10**(SG/20)*2.0/rms(sg)
        z=np.zeros(len(hd)-X+n); z[:len(hd)]+=hd; z[len(hd)-X:]+=sg; q=np.arange(len(z))/SR; z*=np.minimum(1,q/.005); z/=np.abs(z).max(); c=int(g*SR); z=z[:len(o)-c]; o[c:c+len(z)]+=z*(.95,1,1)[j]
    return o/np.abs(o).max()*.8
def six(v,scale=1.0): t=triple(v,scale); o=np.zeros(int(1.76*SR)); [o.__setitem__(slice(int(c*SR),int(c*SR)+len(t)),t) for c in(0,.965)]; return o
if __name__=='__main__':
    for v in sys.argv[1:]: sf.write(f'hc/six_{v}.wav',six(v),SR); print(v,[round(word(f'hc/{v}_{k}.wav',375)[2],2) for k in 'Ss'])
