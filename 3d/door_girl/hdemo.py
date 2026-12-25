import numpy as np,soundfile as sf,librosa; from huss import six,SR
v,sr=sf.read('vtest.wav')
import sys
o=[]
def say(f): y,s=sf.read(f); return librosa.resample(y.astype(float),orig_sr=s,target_sr=SR)*.8
for n,(k,sc) in zip(('One','Two','Three'),(('af_bella',1),('af_bella',.84),('am_michael',1))): o+=[say(f'hc/n{n}.wav'),np.zeros(SR//2),six(k,sc),np.zeros(SR//3),six(k,sc),np.zeros(SR)]
sf.write('hdemo.wav',np.concatenate(o),SR); print(sum(map(len,o))/SR)
