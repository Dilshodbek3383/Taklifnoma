import numpy as np,soundfile as sf,librosa
from scipy.signal import butter,sosfiltfilt
x,sr=sf.read('../yt/st.wav'); x=x.mean(1); y=librosa.resample(x[int(55.7*sr):int(57.62*sr)],orig_sr=sr,target_sr=48000); y=sosfiltfilt(butter(2,110,'high',fs=48000,output='sos'),y); S=48000
h=480; e=20*np.log10([y[i:i+h].std()+1e-7 for i in range(0,len(y)-h,h)]); print(''.join(' .:-=+*#%@'[int(np.clip((q-e.max()+40)/40*9.99,0,9))] for q in e))
def cut(a,b): z=y[int(a*S):int(b*S)].copy(); z[:240]*=np.linspace(0,1,240); z[-1200:]*=np.linspace(1,0,1200); return z/np.abs(z).max()*.8
sf.write('vo/m6.wav',cut(.13,1.92),S); sf.write('vo/m3.wav',cut(.13,.93),S)
