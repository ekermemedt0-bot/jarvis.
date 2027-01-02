"""Process raw TTS into characters, place on the timeline, export lip-sync envelopes. python voices.py VO_DIR"""
import sys,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,stft,istft
D=sys.argv[1]; SR=48000
def load(n): a,sr=sf.read(f'{D}/{n}.wav'); return resample_poly(a,SR,sr)
def rb(a,semi=0,tempo=1.,formant=False):
    sf.write(f'{D}/_a.wav',a,SR); subprocess.run(['rubberband','-q','-p',str(semi),'-T',str(tempo),*(['-F'] if formant else []),f'{D}/_a.wav',f'{D}/_b.wav'],check=True,stderr=subprocess.DEVNULL); return sf.read(f'{D}/_b.wav')[0]
def flt(a,lo=None,hi=None): 
    if lo: a=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),a)
    if hi: a=sosfilt(butter(3,hi,'low',fs=SR,output='sos'),a)
    return a
def whisper(a):
    f,t,Z=stft(a,SR,nperseg=1024); M=np.abs(Z); k=np.ones(9)/9; M=np.apply_along_axis(lambda c:np.convolve(c,k,'same'),0,M); _,x=istft(M*np.exp(2j*np.pi*np.random.default_rng(0).random(Z.shape)),SR,nperseg=1024); return flt(x[:len(a)],900)
def nm(a,p=.9): return a/np.abs(a).max()*p
def comp(a,th=.18,r=3.): 
    e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same'))+1e-6; return nm(a*np.minimum(1,(e/th)**(1/r-1)))
def mix(*xs):
    n=max(len(x) for x,_ in xs); o=np.zeros(n)
    for x,g in xs: o[:len(x)]+=x*g
    return o
def narr(n,tempo): a=rb(load(n),-3.0,tempo); return comp(mix((a,1),(flt(a,None,180),.7),(flt(a,3500),.35)))
def beast(n,tempo):  # deep body keeps its formants so the words stay readable; sub-octave and breath add the menace
    a=load(n); lo=rb(a,-5,tempo,True); sub=flt(rb(a,-17,tempo),None,260); w=whisper(rb(a,-2,tempo)); m=mix((nm(lo),.9),(nm(sub),.38),(nm(w),.16)); m=mix((m,1),(flt(m,1800,5500),.9)); return comp(np.tanh(m*1.15),.2,2.2)
def boyv(n):
    a=load(n); b=rb(a,2.0,min(1.,len(a)/SR/.95),True); return comp(np.tanh(nm(b)*1.6),.25,2.)
V=[('n1',.35,narr('n1',1.0)),('n1b',4.35,narr('n1b',.98)),('c1',22.5,beast('c1',.85)),('v1',35.7,comp(mix((rb(load('v1'),0,.85),1)))),('v1b',37.4,comp(rb(load('v1b'),0,1.02))),
('c2',47.75,beast('c2',.95)),('c2b',49.02,beast('c2b',1.15)),('b1',53.84,boyv('b1')),('n2',54.9,narr('n2',1.18)),('n2b',56.98,narr('n2b',1.1)),('end',59.05,nm(whisper(rb(load('c2'),-4,1.1)),.8))]
E={}
for n,t,a in V:
    sf.write(f'{D}/p_{n}.wav',a,SR); h=SR//48; e=np.array([np.sqrt((a[i:i+h*2]**2).mean()) for i in range(0,len(a),h)]); e=np.convolve(e,[.25,.5,.25],'same'); e=np.clip(e/np.percentile(e,92),0,1)**.8
    E[n]=dict(t=t,e=[round(float(x),3) for x in e]); print(n,t,'->',round(t+len(a)/SR,2))
json.dump(E,open('env.json','w'))
