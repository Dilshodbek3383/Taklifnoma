import sys; sys.path=[p for p in sys.path if p]
import numpy as np, soundfile as sf; from kokoro_onnx import Kokoro
K=Kokoro('../tts/kokoro-v1.0.onnx','../tts/voices-v1.0.bin'); N='am_puck'
L=[('n1','On your eighteenth birthday, you get a divine power.',N,1.12),
('n2','My best friend Elara got water.',N,1.15),
('n3','My neighbor got lightning.',N,1.15),('n3b',"He hasn't paid an electric bill since.",N,1.19),
('n4','At midnight, it was my turn.',N,1.07),
('n5',"That's it?",N,.9),('n5b',"That's my power? Doors?",N,1.07),
('n6','Fridge doors.',N,1.19),('n6b','Elevator doors.',N,1.19),('n6c','The bank vault.',N,1.13),('n6d',"We don't talk about the bank vault.",N,1.24),
('n7','They call me Doorman.',N,1.04),
('n8','Then I walked past the old temple.',N,1.11),('n8b','That door had been shut for a thousand years.',N,1.11),
('n9','Oh no.',N,.85),('n10','And every power in town went out.',N,1.07),
('r1','Finally.','am_onyx',.75),('r2','The key.','am_onyx',.72)]
for i,v in enumerate(['am_michael','af_bella','am_fenrir','af_nova','am_eric','bf_emma','bm_george','af_sky']):
    L+=[(f'h{i}',['Huss!','Huss!','Huss!','Huss!'][i%4],v,1.0),(f'l{i}',['Ha ha ha ha ha!','Hahahaha! Doors!','Ha ha ha! No way!','Hahaha! Oh my gosh!','Heh heh heh heh.','Ha ha ha ha!','Ha ha ha! Doorman!','Hahaha!'][i],v,1.1)]
L=[q for q in L if len(sys.argv)<2 or q[0].startswith(sys.argv[1])]
for n,t,v,s in L:
    a,sr=K.create(t,voice=v,speed=s,lang='en-us'); i=np.nonzero(np.abs(a)>.01)[0]; a=a[max(0,i[0]-600):i[-1]+1800]; sf.write(f'vo/{n}.wav',a,sr); print(n,round(len(a)/sr,2),t)
