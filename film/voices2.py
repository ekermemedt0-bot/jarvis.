"""PART 2 voices: cast blended stock voices, several takes per phrase, light processing that keeps them human.
python voices2.py takes VO MODELS  -> raw takes    |   python voices2.py master VO  -> processed lines + env2.json"""
import sys,json,glob,os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,stft,istft,fftconvolve
MODE,VO=sys.argv[1:3]; SR=48000
CAST=dict(narr={'bm_george':.62,'bm_fable':.38},boy={'am_puck':.55,'am_eric':.45},mom={'bf_emma':.5,'af_heart':.5},beast={'bm_lewis':.75,'am_onyx':.25},whis={'af_nicole':1.})
# line: role, phrases (variants), pause after each phrase
L=dict(
 n1=('narr',[(['He did not find that grave... by accident.','He did not find that grave by accident.','He did not find that grave, by accident.'],0)]),
 n1b=('narr',[(['He paid for it.','He... paid for it.','He paid, for it.'],0)]),
 c1=('beast',[(['Your army.','Your army...','Your army!'],.28),(['My king.','My king...','My king!'],0)]),
 b1=('boy',[(['Where is my mother?','Where is my mother?!','Where... is my mother?!'],0)]),
 c2=('beast',[(['She died.','She died...'],.34),(['Trying to hide you... from us.','Trying to hide you from us.','Trying to hide you, from us.'],0)]),
 b2=('boy',[(['Mother...','Mother,','Mother?'],.26),(['Show me.','Show me...','Show me!'],0)]),
 n2=('narr',[(['A thousand years ago...','A thousand years ago,','A thousand years ago.'],.16),(['a dying king bought two graves.','A dying king, bought two graves.','A dying king... bought two graves.'],0)]),
 n3=('narr',[(['One for himself.','One, for himself.','One... for himself.'],0)]),
 n3b=('narr',[(['And one for the woman... who betrayed him.','And one, for the woman who betrayed him.','And one for the woman who betrayed him.'],0)]),
 m1=('mom',[(['Rowan...','Rowan.','Rowan,'],.30),(['You were never their king.','You were never... their king.','You were never, their king.'],0)]),
 b3=('boy',[(['Then what am I?','Then... what am I?','Then, what am I?!'],0)]),
 m2=('mom',[(['You are the cage...','You are the cage.','You are the cage,'],.24),(['that holds him.','that holds him...','That holds him.'],0)]),
 c3=('beast',[(['Free our king!','Free! Our king!','Free our king!!'],0)]),
 b4=('boy',[(['No!','No!!','Nooo!','No! '],0)]),
 k1=('boy',[(['Did you think...','Did you think,','Did you think?'],.22),(['the power was yours?','The power, was yours?','the power was... yours?'],0)]),
 n4=('narr',[(['And the king...','And the king,','And the king.'],.22),(['is awake.','is... awake.','Is awake.'],0)]),
 end=('whis',[(['Kneel.','Kneel...'],0)]))
def cut(a,sr): i=np.where(abs(a)>.012*abs(a).max()/.5)[0]; return a[max(0,i[0]-int(.02*sr)):i[-1]+int(.07*sr)]
if MODE=='takes':
    from kokoro_onnx import Kokoro
    M=sys.argv[3]; k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin'); ST={r:sum(k.get_voice_style(v)*w for v,w in c.items()) for r,c in CAST.items()}; SP=dict(narr=(.84,.92),boy=(.86,.96),mom=(.82,.90),beast=(.84,.94),whis=(.75,.85))
    sel=sys.argv[4].split(',') if len(sys.argv)>4 else L
    for n in sel:
        r,ph=L[n]
        for i,(vs,_) in enumerate(ph):
            for j,x in enumerate(vs):
                for q,s in enumerate(SP[r]): a,sr=k.create(x,voice=ST[r],speed=s,lang='en-us' if r in('boy','whis') else 'en-gb'); sf.write(f'{VO}/t-{n}-{i}-{j}{q}.wav',cut(a,sr),sr)
    sys.exit()
def rb(a,semi=0,tempo=1.,keep=True):
    if abs(semi)<.01 and abs(tempo-1)<.005: return a
    p=f'{VO}/_{os.getpid()}'; sf.write(p+'a.wav',a,SR); subprocess.run(['rubberband','-q','-3','-p',str(semi),'-T',str(tempo),*(['-F'] if keep else []),p+'a.wav',p+'b.wav'],check=True,stderr=subprocess.DEVNULL); return sf.read(p+'b.wav')[0]
B=lambda a,f,k,o=2: sosfilt(butter(o,f,k,fs=SR,output='sos'),a)
def eq(a,f,q,g): # peaking filter
    A=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); b=np.array([1+al*A,-2*np.cos(w),1-al*A]); c=np.array([1+al/A,-2*np.cos(w),1-al/A]); return sosfilt(np.r_[b,c][None]/c[0],a)
nm=lambda a,p=.9: a/abs(a).max()*p
def env(a,ms=10): k=int(ms*SR/1000); return np.sqrt(np.convolve(a*a,np.ones(k)/k,'same'))+1e-7
def comp(a,th=.16,r=2.5,ms=18): e=env(a,ms); g=np.where(e>th,(e/th)**(1/r-1),1); k=int(.012*SR); return nm(a*np.convolve(g,np.ones(k)/k,'same'))
def deess(a): s=B(B(a,5200,'high'),10500,'low'); e=env(s,6); t=np.percentile(e,93)*.8; g=np.minimum(1,t/e); return a-s*(1-g)*.8
def air(a): h=B(a,3500,'high'); return a+B(np.tanh(h*6)*.16*env(a,20)/env(a,20).max(),9000,'high')*.5      # restores the top octave above 12 kHz
def breathy(a,f=900): 
    _,_,Z=stft(a,SR,nperseg=1024); M=abs(Z); K=np.ones(7)/7; M=np.apply_along_axis(lambda c:np.convolve(c,K,'same'),0,M); _,x=istft(M*np.exp(2j*np.pi*np.random.default_rng(0).random(Z.shape)),SR,nperseg=1024); return B(np.pad(x,(0,max(0,len(a)-len(x))))[:len(a)],f,'high')
def add(a,*xs):
    n=max([len(a)]+[len(x) for x,_ in xs]); o=np.zeros(n); o[:len(a)]+=a
    for x,g in xs: o[:len(x)]+=x*g
    return o
def finish(a,lo=75): return nm(air(deess(comp(B(a,lo,'high'),.17,2.4))))
def narr(a,**k): a=rb(a,-1.3,1.); a=eq(eq(eq(a,130,.8,3.0),380,1.,-2.),3200,.9,2.2); return finish(add(a,(breathy(a),.035)),60)
def boy(a,up=.8,hot=1.25): a=rb(a,up,1.); a=eq(eq(a,280,1.,-1.5),3000,.8,2.5); return finish(np.tanh(nm(a)*hot)/np.tanh(hot),110)
def mom(a): a=eq(eq(a,210,.9,1.5),4200,.8,1.8); return finish(add(a,(breathy(a,1500),.10)),120)
def beast(a,hot=1.3):
    d=rb(a,-2.5,1.,False); s=B(rb(d,-12,1.,False),190,'low'); m=add(nm(d),(nm(s),.32),(nm(breathy(d,700)),.07)); m=eq(eq(m,2400,.8,4.),320,.9,-1.5); e=env(m,25); t=np.arange(len(m))/SR; m=m*(1+.16*np.sin(2*np.pi*31*t+2*np.sin(2*np.pi*2.7*t))*np.minimum(1,e/e.max()*2)); return finish(np.tanh(nm(m)*hot),42)
def king(a): # the boy speaks, something far older speaks with him
    b=boy(a,.3,1.1); d=beast(a,1.2); d=np.r_[np.zeros(int(.018*SR)),d]; u=rb(a,-5,1.,False); return nm(comp(add(b*.75,(d,.62),(nm(u),.22)),.2,2.))
FX=dict(narr=narr,boy=boy,mom=mom,beast=beast,whis=lambda a:finish(add(a,(breathy(a),.5)),200))
T0=json.load(open('times2.json')); PK=json.load(open('picks2.json')); E={}
for n,(r,ph) in L.items():
    o=np.zeros(0)
    for i,(vs,pz) in enumerate(ph): a,sr=sf.read(f'{VO}/t-{n}-{i}-{PK[n][i]}.wav'); f_=int(.045*sr); a=a.copy(); a[-f_:]*=np.linspace(1,0,f_)**1.5; a[:120]*=np.linspace(0,1,120); o=np.r_[o,resample_poly(a/np.sqrt((a**2).mean())*.1,SR,sr),np.zeros(int(pz*SR))]
    a=(king if n=='k1' else FX[r])(o) if n!='b4' else boy(rb(o,1.6,1/1.25),0,2.2); h=SR//48; e=np.array([np.sqrt((a[i:i+h*2]**2).mean()) for i in range(0,len(a),h)]); e=np.convolve(e,[.25,.5,.25],'same'); e=np.clip(e/np.percentile(e,92),0,1)**.8
    sf.write(f'{VO}/p_{n}.wav',a,SR); E[n]=dict(t=T0[n],e=[round(float(x),3) for x in e]); print(n,T0[n],'->',round(T0[n]+len(a)/SR,2))
json.dump(E,open('env2.json','w'))
