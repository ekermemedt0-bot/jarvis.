import sys,soundfile as sf, numpy as np
VO,MD=sys.argv[1:3]
from kokoro_onnx import Kokoro
k=Kokoro(MD+'/kokoro-v1.0.onnx',MD+'/voices-v1.0.bin')
L=[('n1','In this town, everyone knew the day they would die...','bm_george',.86,'en-gb'),
('n1b','except... one boy.','bm_george',.8,'en-gb'),
('n2','But the truth about his death...','bm_george',.88,'en-gb'),
('n2b','was only the beginning.','bm_george',.85,'en-gb'),
('c1','You were never supposed to find this place.','bm_lewis',.9,'en-gb'),
('c1w','You were never supposed to find this place.','af_nicole',.95,'en-us'),
('v1','Finally...','af_nicole',.8,'en-us'),
('v1b','The last bloodline has awakened.','af_nicole',.9,'en-us'),
('c2','My king.','bm_lewis',.75,'en-gb'),
('c2b','We have been waiting one thousand years.','bm_lewis',.95,'en-gb'),
('b0','No... that is my name.','am_puck',.9,'en-us'),
('b1','Mother?!','am_puck',.85,'en-us'),('b1x','MOTHER!!','am_michael',.75,'en-us'),('b1y','Mother?!','am_fenrir',.8,'en-us')]
for n,t,v,s,l in L:
    a,sr=k.create(t,voice=v,speed=s,lang=l)
    i=np.where(abs(a)>.01)[0]; a=a[max(0,i[0]-500):i[-1]+1500]
    sf.write(f'{VO}/{n}.wav',a,sr); print(n,v,round(len(a)/sr,2),'peak',round(float(abs(a).max()),2))
