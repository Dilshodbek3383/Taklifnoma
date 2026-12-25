# huss.py : dry, fast "huss-huss-huss" from our own TTS voices -> vo/x0..x7.wav. Keeps the H breath; the word is time-compressed (WSOLA)
import numpy as np,soundfile as sf,librosa,subprocess
from scipy.signal import butter,sosfilt
SR=48000; rng=np.random.default_rng(3); bp=lambda y,a,b:sosfilt(butter(3,(a,b),'band',fs=SR,output='sos'),y)
def tempo(y,r): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={r}','-f','f32le','-'],input=y.astype('f4').tobytes(),capture_output=True,check=True).stdout,'f4').astype(float)
for i in range(8):
    x,sr=sf.read(f'vo/h{i}.wav'); x=librosa.resample(x.astype(float),orig_sr=sr,target_sr=SR); x/=np.abs(x).max()
    en=np.convolve(np.abs(x),np.ones(480)/480,'same'); lo=np.convolve(np.abs(bp(x,150,1200)),np.ones(480)/480,'same'); k=np.where(en>.006)[0]; pk=int(np.argmax(lo)); on=np.where(lo[:pk]<.12*lo[pk])[0]; on=on[-1] if len(on) else 0
    a=max(k[0],on-int(.075*SR)); w=x[a:min(k[-1],a+int(.50*SR))]
    H=on-a; w[:H]*=1.6; o=np.zeros(int(.82*SR))
    for j,st in enumerate((.6,0,-.6)):
        L=.25 if j<2 else .29; y=tempo(librosa.effects.pitch_shift(w,sr=SR,n_steps=st),len(w)/SR/L); q=np.arange(len(y))/SR; s=bp(rng.standard_normal(len(y)),4600,10500); s/=s.std()
        y=y+.05*s*np.clip((q-.12)/.04,0,1)*np.clip((L-.01-q)/.04,0,1); y*=np.minimum(1,q/.004)*np.clip((L-q)/.02,0,1); c=int(.25*j*SR); y=y[:len(o)-c]; o[c:c+len(y)]+=y
    sf.write(f'vo/x{i}.wav',np.tanh(o*1.3)/np.tanh(np.abs(o*1.3).max())*.8,SR)
