import sys; sys.path=[p for p in sys.path if p]
import numpy as np,soundfile as sf; from kokoro_onnx import Kokoro
K=Kokoro('../tts/kokoro-v1.0.onnx','../tts/voices-v1.0.bin')
for v in 'af_bella af_nova af_sky af_heart am_puck am_michael am_fenrir am_adam bm_fable am_echo'.split():
    for n,p in(('s','hˈʌs!'),('S','hˈʌʃ!')):
        a,sr=K.create(p,voice=v,speed=1.25,is_phonemes=True); sf.write(f'hc/{v}_{n}.wav',a,sr)
