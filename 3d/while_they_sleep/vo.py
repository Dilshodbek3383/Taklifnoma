import sys; sys.path=[p for p in sys.path if p]
from kokoro_onnx import Kokoro; import soundfile as sf
K=Kokoro('../tts/kokoro-v1.0.onnx','../tts/voices-v1.0.bin')
L=[('n1','They were laughing before the race even started.','af_heart',.98),
('n2','My old car, against the fastest man on this mountain.','af_heart',1.0),
('n3','Then I hit the brakes.','af_heart',.95),('n3b','And nothing happened.','af_heart',.88),
('n4','They said I lost. And they all went home.','af_heart',.92),
('n5','But my brake line didn\'t break.','af_heart',.92),('n5b','It was cut.','af_heart',.82),
('n6','And someone had stayed behind.','af_heart',.9),
('r1','Elara.','am_onyx',.8),('r2','You were supposed to go over the edge.','am_onyx',.85)]
for i,(v) in enumerate(['am_michael','am_puck','af_bella','am_fenrir','af_nova','am_eric']): L.append((f'h{i}',['Ha ha ha ha ha!','Hahahaha! Oh man!','Ha ha ha, look at that car!','Heh heh heh heh.','Hahaha! No way!','Ha ha! Good luck!'][i],v,1.1))
for n,t,v,s in L:
    a,sr=K.create(t,voice=v,speed=s,lang='en-us'); sf.write(f'vo/{n}.wav',a,sr); print(n,round(len(a)/sr,2),t)
