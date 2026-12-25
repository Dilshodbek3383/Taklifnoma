import sys; sys.path=[p for p in sys.path if p]
import numpy as np, soundfile as sf; from kokoro_onnx import Kokoro
K=Kokoro('../tts/kokoro-v1.0.onnx','../tts/voices-v1.0.bin'); S=24000
def say(t,v,s): a,_=K.create(t,voice=v,speed=s,lang='en-us'); i=np.nonzero(np.abs(a)>.01)[0]; a=a[max(0,i[0]-300):i[-1]+700]; return a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.14
hs,_=sf.read('vo/x0.wav'); hs=hs[::2]*.55; z=lambda d:np.zeros(int(d*S)); out=[]
for i,(v,n) in enumerate((('am_puck','One'),('am_michael','Two'),('am_fenrir','Three'),('am_adam','Four'))):
    T=['On your eighteenth birthday, you get a divine power.','My best friend Elara got water.','My neighbor got lightning.',"He hasn't paid an electric bill since."]
    P=[say(t,v,1.0) for t in T]; w=sum(len(t.split()) for t in T); k=w/(sum(map(len,P))/S)*60; s=min(1.4,240/k); P=[say(t,v,s) for t in T]; print(v,'natural wpm',round(k),'speed',round(s,2),'now',round(w/(sum(map(len,P))/S)*60))
    out+=[say(n+'.',v,1),z(.45),P[0],z(.12),hs,z(.15),P[1],z(.18),P[2],z(.16),P[3],z(.2),hs,z(1.1)]
o=np.concatenate(out); sf.write('vtest.wav',o/np.abs(o).max()*.85,S); print(len(o)/S)
