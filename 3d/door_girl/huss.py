# huss.py : dry, fast "huss-huss-huss" built from our own TTS voices -> vo/x0..x7.wav (three in .75 s)
import numpy as np,soundfile as sf,librosa
from scipy.signal import butter,sosfilt
SR=48000; rng=np.random.default_rng(3); bp=lambda y,a,b:sosfilt(butter(3,(a,b),'band',fs=SR,output='sos'),y)
def one(x,k,last):
    lo=np.convolve(np.abs(bp(x,150,1200)),np.ones(480)/480,'same'); i=int(np.argmax(lo)); a=max(0,i-int(.055*SR)); v=x[a:a+int(.13*SR)].copy(); v=librosa.effects.pitch_shift(v,sr=SR,n_steps=k) if k else v
    t=np.arange(len(v))/SR; v*=np.minimum(1,t/.006)*np.exp(-np.maximum(0,t-.06)*32); v/=np.abs(v).max()+1e-9
    n=int((.23 if not last else .27)*SR); o=np.zeros(n); o[:len(v)]+=v
    br=bp(rng.standard_normal(n),900,3500); q=np.arange(n)/SR; o+=.10*br/br.std()*np.exp(-((q-.012)/.016)**2)      # breathy H
    s=bp(rng.standard_normal(n),4600,10500); s/=s.std(); e=np.clip((q-.055)/.03,0,1)*np.clip((n/SR-.012-q)/.05,0,1); return o+.17*s*e
for i in range(8):
    x,sr=sf.read(f'vo/h{i}.wav'); x=librosa.resample(x.astype(float),orig_sr=sr,target_sr=SR); o=np.zeros(int(.80*SR))
    for j,k in enumerate((1,0,-1)): y=one(x,k,j==2); a=int(.25*j*SR); y=y[:len(o)-a]; o[a:a+len(y)]+=y*(1,.92,1.05)[j]
    o=np.tanh(o*1.5); sf.write(f'vo/x{i}.wav',o/np.abs(o).max()*.8,SR)
