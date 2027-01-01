"""Original score + sound design + final mix. python score.py VO_DIR WORK OUT.wav"""
import sys,json,subprocess,numpy as np,soundfile as sf,mido
from scipy.signal import butter,sosfilt,fftconvolve
VO,WK,OUT=sys.argv[1:4]; SR=48000; DUR=60.0; N=int(SR*DUR); rg=np.random.default_rng(3)
# ------------------------------------------------ orchestra (MIDI -> FluidSynth), D minor
TR={}
def n(ins,t,d,p,v,bend=None): TR.setdefault(ins,[]).append((t,d,p,int(v)))
PIANO,STR,TREM,CELLO,CB,CHOIR,AAH,HORN,TBN,TIMP,PIZZ,BELL,HARP,BR,VOX=0,48,44,42,43,52,53,60,57,47,45,14,46,61,91
D2,F2,A2=38,41,45
# 0-7  lonely piano over low drone
for t,p,v in[(.15,38,70),(.15,50,60),(.55,62,58),(1.15,65,56),(1.75,69,60),(2.35,76,64),(3.2,74,52),(3.9,34,66),(3.9,46,56),(4.0,65,54),(4.5,70,56),(5.0,69,60),(5.6,64,56),(6.2,62,62),(6.75,61,48)]: n(PIANO,t,2.6,p,v)
n(CB,0,7.4,26,62); n(STR,1.5,3,50,34); n(STR,3.9,3.4,46,38)
# 7-18 dark strings, rising
for t,d,ch in[(7.3,3.5,(38,50,57,65)),(10.8,2.4,(34,46,58,65)),(13.15,2.0,(36,48,55,64)),(15.15,2.9,(37,49,55,64,70))]:
    for p in ch: n(STR,t,d+.25,p,52+(t-7)*2.2)
    n(CELLO,t,d+.2,ch[0],66); n(CB,t,d+.2,ch[0]-12+12*(ch[0]<36),70)
for i in range(22):   # ostinato
    t=7.3+i*.5
    if t<15: n(CELLO,t,.3,[50,57,53,57][i%4]-(4 if 10.8<=t<13.1 else 0),48+i*1.6)
for t,p in[(7.9,69),(9.3,65),(10.9,62),(12.2,70),(13.3,67),(14.2,64)]: n(PIANO,t,2.5,p,60); n(PIANO,t+.25,2.2,p+12,40)
n(BELL,15.05,4,50,90); n(PIANO,15.05,4,26,110); n(PIANO,15.05,4,27,80)
for p in(74,75,81,82): n(TREM,15.3,2.8,p,58)
# 18-32 drums + menace
for i in range(6): n(TREM,18+i*.43,.6,50+i,70+i*5); n(TREM,18+i*.43,.6,56+i,66+i*5)
CH=[(20.7,2.5,(26,38,50,53,57)),(23.2,2.55,(25,37,49,52,55)),(25.8,1.25,(26,38,50,57,62,65)),(27.05,1.25,(22,34,46,58,62,65)),(28.3,1.0,(25,37,49,55,61,64)),(29.3,1.1,(26,38,50,57,65,69)),(30.4,1.55,(21,33,45,57,61,64,69))]
for t,d,ch in CH:
    for p in ch: n(STR,t,d,p if p>35 else p+12,84); n(TBN,t,d,p if 33<p<60 else 45,92 if t>25 else 72)
    n(CB,t,d,ch[0]+ (12 if ch[0]<24 else 0),112); n(HORN,t,d,ch[2],96 if t>25 else 70)
    for p in ch[3:]: n(CHOIR,t,d,p,70 if t>25 else 54)
st=.215
for i in range(int((32-20.7)/st)): t=20.7+i*st; c=[c for c in CH if c[0]<=t+.01][-1][2]; n(CELLO,t,.15,c[1]+12+[0,0,3,0,7,0,3,1][i%8]-(0),82+(i%4==0)*26+(i>24)*6); 
for i in range(16): n(TREM,30.2+i*.11,.14,57+i,70+i*3)
# 32 DROP, then weightless, then crescendo to 47
for p in(26,38,45,50,57,62,65,69,74): n(STR,32,3.0,p,112); n(CHOIR,32,2.9,max(p,48),110)
for p in(38,45,50): n(TBN,32,2.6,p,118); n(HORN,32,2.6,p+12,112)
n(BELL,32,4,62,100)
for i,p in enumerate([74,77,81,86,89,86,81,77]*4): n(HARP,35+i*.235,1.8,p,62-(i%8)*2); n(BELL,35+i*.94,2.,p+0,22) if i<8 else None
for t,d,ch in[(35,2.3,(50,57,65,69)),(37.3,2.7,(46,53,62,65)),(40.0,2.4,(48,55,64,67))]:
    for p in ch: n(VOX,t,d+.5,p,60); n(AAH,t,d+.5,p+12,52); n(STR,t,d+.4,p,44)
n(PIANO,35.1,3,62,62);n(PIANO,36.3,3,69,58);n(PIANO,37.4,3,70,60);n(PIANO,38.7,3,65,56);n(PIANO,40.3,3,76,74);n(PIANO,40.3,3,64,66)
CR=[(42.4,1.15,(38,50,57,62,65)),(43.55,1.15,(41,53,57,60,65)),(44.7,1.15,(46,53,58,62,70)),(45.85,1.15,(45,52,57,61,69,73))]
for k,(t,d,ch) in enumerate(CR):
    for p in ch: n(STR,t,d+.05,p,78+k*13); n(CHOIR,t,d+.05,max(p,50),64+k*14); n(HORN,t,d,p if p>44 else p+12,70+k*14)
    n(CB,t,d,ch[0]-12+(12 if ch[0]<40 else 0),90+k*9)
    for i in range(5): n(CELLO,t+i*.23,.17,ch[1]+[0,7,12,7,3][i],80+k*10)
# 47 kneel: full choir + brass theme
KN=[(47.0,1.7,(38,50,57,62,65,69,74)),(48.7,1.1,(46,53,58,62,65,70,74)),(49.8,1.15,(41,48,53,60,65,69,72)),(50.95,1.0,(45,52,57,61,64,69,73))]
for t,d,ch in KN:
    for p in ch: n(STR,t,d+.1,p,116); n(CHOIR,t,d+.1,max(p,50),120); n(AAH,t,d+.1,max(p,50),108)
    for p in ch[:4]: n(HORN,t,d,p+(12 if p<44 else 0),118); n(TBN,t,d,p if p<56 else p-12,118)
    n(CB,t,d,ch[0]-12+(12 if ch[0]<40 else 0),124)
for t,d,p in[(47.0,.8,74),(47.8,.45,77),(48.25,.45,76),(48.7,1.1,82),(49.8,.6,81),(50.4,.55,77),(50.95,1.0,76)]: n(BR,t,d,p-12,112); n(HORN,t,d,p-12,118)
for p in(37,38,49,61,62,73,74): n(TREM,51.95,1.7,p,100); n(CHOIR,52.4,1.2,max(p,50),80)
for p in(26,38,45,50,56,62,68): n(STR,53.75,1.1,p,120); n(CHOIR,53.75,1.0,max(p,50),116)
n(PIANO,53.75,3,26,120)
for i in range(13): n(TREM,54.9+i*.26,.34,50+i,50+i*6); n(TREM,54.9+i*.26,.34,56+i,46+i*6)
for p in(50,53,56,59): n(CHOIR,55,3.2,p,76)
n(CB,54.9,3.3,26,100); n(PIANO,58.72,1.3,26,92); n(PIANO,58.72,1.3,33,60)
for t,v in[(18.7,70),(19.2,90),(20.7,118),(23.2,105),(25.8,122),(27.05,118),(28.3,112),(28.95,127),(30.4,118),(32,127),(42.4,104),(43.55,110),(44.7,116),(45.85,122),(47.0,127),(48.7,118),(49.8,118),(50.95,120),(53.75,127)]: n(TIMP,t,1.4,38,v)
for i in range(18): n(TIMP,45.95+i*.06,.1,45 if i%2 else 38,50+i*4)
GAIN={PIANO:1.25,STR:.8,TREM:.7,CELLO:.95,CB:1.0,CHOIR:1.0,AAH:.75,HORN:.8,TBN:.75,TIMP:1.2,BELL:.6,HARP:.9,BR:.7,VOX:.6}
def render(ins,ev):
    m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000)); tr.append(mido.Message('program_change',program=ins)); E=[]
    for t,d,p,v in ev: E+=[(t,1,p,min(127,max(1,v))),(t+d,0,p,0)]
    E.sort(key=lambda e:(e[0],e[1])); c=0
    for t,on,p,v in E: k=int(round(t*960)); tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=v,time=max(0,k-c))); c=max(c,k)
    f=f'{WK}/i{ins}'; m.save(f+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','.5','-r',str(SR),'-F',f+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    a,_=sf.read(f+'.wav'); o=np.zeros((N,2)); k=min(N,len(a)); o[:k]=a[:k]; return o*GAIN[ins]
def IR(sec,br,pre=.02): 
    k=int(sec*SR); t=np.arange(k)/SR; x=rg.standard_normal((k,2))*np.exp(-6.9*t/sec)[:,None]; x=sosfilt(butter(1,br,'low',fs=SR,output='sos'),x,axis=0); x=np.vstack([np.zeros((int(pre*SR),2)),x]); return x/np.sqrt((x**2).sum(0))
HALL,CAVE=IR(2.8,4200),IR(4.5,2600,.05)
def rev(x,ir,w): return x+np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)*w
def flt(a,lo=None,hi=None,o=2):
    if lo: a=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),a,axis=0)
    if hi: a=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),a,axis=0)
    return a
mus=sum(render(i,e) for i,e in TR.items()); mus=rev(mus,HALL,.42)
# ------------------------------------------------ sound design
fx=np.zeros((N,2)); wetb=np.zeros((N,2))
def put(t,a,g=1,pan=0,wet=.3):
    i=int(t*SR); a=np.asarray(a); a=a if a.ndim==2 else np.stack([a*min(1,1-pan),a*min(1,1+pan)],1)
    if i<0: a=a[-i:]; i=0
    k=min(len(a),N-i); fx[i:i+k]+=a[:k]*g; wetb[i:i+k]+=a[:k]*g*wet
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rg.standard_normal(int(d*SR))
def heart(g=1):
    o=np.zeros(int(.7*SR))
    for s,a in((0,1),(.24,.7)): t=T(.3); b=np.sin(2*np.pi*(46*t+14*(1-np.exp(-t*28))/28*2))*np.exp(-t*15)*a; i=int(s*SR); o[i:i+len(b)]+=b
    return np.tanh(o*2.2)*g
def boom(d=2.6,f0=95,f1=27,drive=2.5): t=T(d); return np.tanh(np.sin(2*np.pi*(f1*t+(f0-f1)*(1-np.exp(-t*9))/9))*np.exp(-t*2.1)*drive)+flt(nz(d),None,900)*np.exp(-t*16)*.9
def thunder(d=4.5,near=1.):
    t=T(d); a=flt(nz(d),None,170,2)*3.2; m=np.zeros(len(t))
    for k in range(9): s=rg.uniform(0,1.8)*(k>0); m+=np.where(t>s,np.exp(-(t-s)*rg.uniform(1.6,4)),0)*rg.uniform(.4,1)
    return np.tanh(a*m*.8)+near*flt(nz(d),900,7000)*(np.exp(-t*13)+.5*np.exp(-abs(t-.09)*40))*.55
def taiko(g=1,f=62): t=T(.9); return (np.tanh(np.sin(2*np.pi*(f*t+45*(1-np.exp(-t*30))/30))*np.exp(-t*6)*2.4)+flt(nz(.9),200,2600)*np.exp(-t*45)*.6)*g
def riser(d,lo=200,hi=5000): 
    t=T(d); x=nz(d); o=np.zeros(len(t)); B=24
    for b in range(B): i,j=b*len(t)//B,(b+1)*len(t)//B; f=lo*(hi/lo)**(b/B); w=x[max(0,i-800):j]; o[i:j]=flt(w,f*.6,min(20000,f*1.6),1)[-(j-i):]
    return flt(o,None,9000)*(t/d)**2.2
def growl(d,f=46,rough=27,seed=0):
    t=T(d); r=np.random.default_rng(seed); j=np.interp(t,np.linspace(0,d,int(d*9)+2),r.uniform(.84,1.2,int(d*9)+2)); ph=2*np.pi*np.cumsum(f*j)/SR; s=sum(np.sin(ph*k+r.uniform(0,6))/k**.75 for k in range(1,26)); s*=1+.75*np.sin(2*np.pi*rough*t+2*np.sin(2*np.pi*3.1*t))
    o=sum(flt(s,a,b,2)*g for a,b,g in((60,260,1.),(380,760,.8),(1050,1700,.45)))+flt(nz(d),300,2200)*.5*(1+np.sin(ph))*.5
    return np.tanh(o/np.abs(o).max()*3.2)*np.sin(np.pi*np.clip(t/d,0,1))**.45
def stone(d): t=T(d); m=np.interp(t,np.linspace(0,d,int(d*40)),rg.random(int(d*40))**2.2); return np.tanh(flt(nz(d),90,1100)*m*2.6)*np.sin(np.pi*t/d)**.5
def crack(): 
    o=np.zeros(int(1.5*SR))
    for k in range(34): s=rg.exponential(.16); i=int(min(1.3,s)*SR); b=flt(nz(.06),700*rg.uniform(.5,2),9000)*np.exp(-T(.06)*80)*rg.uniform(.3,1); o[i:i+len(b)]+=b[:len(o)-i]
    return np.tanh(o*1.6)
def tick(): t=T(.05); return (np.sin(2*np.pi*2300*t)*np.exp(-t*170)+np.sin(2*np.pi*3900*t)*np.exp(-t*260)*.6+flt(nz(.05),3000)*np.exp(-t*400)*.5)
def zap(d=.35): t=T(d); return flt(np.sign(np.sin(2*np.pi*np.cumsum(90+60*rg.random(len(t)))/SR))*(rg.random(len(t))>.4)*np.interp(t,np.linspace(0,d,40),rg.random(40)**2),900,9000)*np.exp(-t*6)
def shimmer(d,base=587): t=T(d); return sum(np.sin(2*np.pi*base*r*t+3*np.sin(2*np.pi*(.2+.13*i)*t))*(1+np.sin(2*np.pi*(.7+.4*i)*t+i))/(i+2) for i,r in enumerate((1,1.5,2,2.52,3,4,5.04)))*np.sin(np.pi*t/d)**.7*.25
def step(): t=T(.16); return flt(nz(.16),250,2600)*np.exp(-t*34)*.5+np.sin(2*np.pi*75*t)*np.exp(-t*40)*.7
def breath(d=.55): t=T(d); return flt(nz(d),900,3800)*np.sin(np.pi*t/d)**2
def whoosh(d=.7,c=.6): t=T(d); return flt(nz(d),150,1800)*np.exp(-((t-c*d)/(d*.17))**2)
def flap(): t=T(.5); return flt(nz(.5),50,500)*np.exp(-((t-.15)/.09)**2)*2
# rain + wind beds; rain dies with time at 32.0 and returns at 42.4
t=np.arange(N)/SR; rain=np.stack([flt(nz(DUR),1100,9500)*.55+flt(nz(DUR),250,900)*.5 for _ in(0,1)],1); wind=np.stack([flt(nz(DUR),130,520)*(1.1+.8*np.sin(2*np.pi*.11*t+c)+.4*np.sin(2*np.pi*.31*t)) for c in(0,1.4)],1)
ev=lambda *k:np.interp(t,[a for a,_ in k],[b for _,b in k])[:,None]
fx+=rain*ev((0,.5),(.2,1),(31.95,1),(32.35,.0),(42.4,0),(42.75,1),(54.9,.9),(58.1,.45),(58.25,0))*.052+wind*ev((0,1),(7,.9),(18,1.2),(31.9,1.1),(32.3,.35),(42.4,.9),(58.2,1.1),(58.26,0))*.12
for a,g,c in[(.12,.8,1),(1.35,.6,.6),(5.25,.4,.2),(9.1,.45,.3),(16.5,.3,0),(19.2,.8,1),(21.5,.9,1),(23.6,.5,.4),(25.9,.9,1),(27.1,.7,.8),(28.9,.8,1),(30.6,.6,.6),(43.1,.7,.7),(47.05,.9,.8),(52.0,.6,.6),(53.75,.7,.8),(55.6,.35,.2)]: put(a,thunder(near=c),g*.62,rg.uniform(-.3,.3))
for a in np.arange(.5,7.2,1.12): put(a,heart(),.60,0,.1)
for a in np.arange(15.95,18,.62): put(a,heart(),.75,0,.1)
for i,a in enumerate(np.arange(35.1,42.2,1.75)): put(a,heart(),.62,0,.5)
for a in np.arange(54.95,58.1,.42): put(a,heart(),.62,0,.1)
for a in(.9,1.95): put(a,flap(),.5,-.3); 
put(.25,growl(2.1,58,31,5),.20,-.3,1.5); put(2.3,whoosh(1.5,.5),.5)
for i in range(13): put(4.0+i*.47,step(),.10+.018*min(i,8),.1*(-1)**i)
for i in range(7): put(7.55+i*.46,step(),.26,.15*(-1)**i)
for i in range(3): put(10.9+i*.5,step(),.28)
for i,a in enumerate(np.arange(7.3,18,.5)): put(a,tick(),.10+.008*i,.35*(-1)**i,.5)
for a,d in((13.25,.45),(13.75,.45),(14.2,.35)): put(a,flt(nz(d),500,4200)*np.sin(np.pi*T(d)/d),.11,0,.1)
put(13.2,riser(1.85,150,3000),.20); put(15.05,boom(),.75); put(15.05,stone(1.1),.25)
put(16.1,breath(.5),.30); 
for i,a in enumerate(np.arange(16.75,18,.38)): put(a,breath(.3),.15)
for i in range(17): put(18.02+i*.10,flt(nz(.16),700,5000)*np.exp(-T(.16)*22),.14,rg.uniform(-.7,.7),.5)
put(18.6,flt(nz(2.4),None,75,2)*6*np.sin(np.pi*T(2.4)/2.4)**.6,.42); [put(19.1+.14*i,stone(1.2),.34,rg.uniform(-.7,.7),.5) for i in range(7)]
put(20.0,riser(.75,80,1400),.35); put(20.7,boom(),.8); put(20.9,growl(2.0,38,22,1),.42,0,.8); put(21.9,whoosh(1.6,.45),.8,0,.6)
DR=[(0,1),(.43,.55),(.645,.6),(1.075,.9),(1.29,.5),(1.505,.55)]
a=20.7
while a<31.7:
    for o,g in DR:
        if a+o<31.8 and not 28.8<a+o<29.25: put(a+o,taiko(g*(.55 if a<25.5 else .85),rg.uniform(56,66)),.62,rg.uniform(-.25,.25),.35)
    a+=1.72
put(25.9,growl(1.5,64,37,2),.85,0,.9); put(26.0,growl(1.3,97,52,3),.5,.2,.9); put(27.15,whoosh(1.1,.75),1.1,-.2); put(27.6,growl(.8,58,33,7),.5)
put(28.95,boom(3,110,25,3),1.05); put(28.95,crack(),.6); put(29.05,stone(.8),.5); put(28.6,whoosh(.7),.7,.3); put(29.4,step(),.7); put(30.3,growl(1.6,44,26,4),.5,0,.7)
for a in(30.5,31.0,31.45): put(a,breath(.3),.20)
put(30.4,riser(1.6,120,7000),.42)
put(32,boom(4.2,140,24,3.4),1.25); put(32,shimmer(4.0),.42,0,1.2); put(32,flt(nz(1.2),1500,12000)*np.exp(-T(1.2)*4.5),.28,0,.8)
for a in np.arange(32.2,38.8,.37): put(a+rg.uniform(0,.15),zap(),.16 if a<35 else .05,rg.uniform(-.5,.5),.5)
put(32.1,np.sin(2*np.pi*np.cumsum(55+4*np.sin(2*np.pi*.5*T(10.2)))/SR)*np.sin(np.pi*T(10.2)/10.2)**.3,.14); put(35,shimmer(7.2,440),.20,0,1.3)
put(34.6,riser(1.1,300,2500)[::-1],.2); put(39.5,riser(.9,400,9000),.3); put(40.35,boom(2.2,120,40,2),.55); put(40.35,shimmer(2.4,880),.35,0,1)
put(41.8,riser(.6,200,6000),.35); put(42.45,boom(1.8),.6); put(42.5,growl(1.3,52,29,8),.55,0,.8); put(43.4,step(),.6); put(44.0,stone(.6),.2)
a=42.4
while a<46.9:
    for o,g in((0,1),(.2875,.45),(.575,.7),(.8625,.55)): put(a+o,taiko(g*(.5+.12*(a-42.4))),.7,rg.uniform(-.25,.25),.35)
    a+=1.15
put(46.0,riser(1.0,120,8000),.45); put(47.02,boom(4,125,23,3.6),1.25); put(47.02,stone(.9),.55); put(47.05,crack(),.35)
for a,g in((47.85,.7),(48.28,.5),(48.7,1),(49.13,.6),(49.8,1),(50.1,.55),(50.38,.6),(50.95,1),(51.4,.7)): put(a,taiko(g),.62,0,.35)
put(51.9,crack(),.95); put(51.95,boom(2),.7); put(52.0,stone(1.1),.6); put(52.55,shimmer(1.6,660),.28,0,1); put(53.1,riser(.65,150,6000),.4); put(53.75,boom(2.4),.75)
put(54.9,riser(3.3,90,9000),.55); [put(55.1+.13*i,flt(nz(.12),1800,7000)*np.exp(-T(.12)*40),.07,rg.uniform(-.9,.9),.7) for i in range(18)]; put(55.3,growl(2.9,41,24,9),.4,0,.8)
put(58.66,boom(1.4,80,28,2),.55,0,.5)
fx+=np.stack([fftconvolve(wetb[:,c],CAVE[:,c])[:N] for c in(0,1)],1)*.55
# ------------------------------------------------ dialogue
E=json.load(open('env.json')); vo=np.zeros((N,2)); vw=np.zeros((N,2)); G=dict(n1=1,n1b=1,n2=1.2,n2b=1.3,c1=1.05,c2=1.45,c2b=1.5,v1=.5,v1b=.55,b1=1.3,end=.55); WET=dict(c1=.20,c2=.22,c2b=.18,v1=.8,v1b=.65,b1=.22,end=.35); act=np.zeros(N)
for k,e in E.items():
    a,_=sf.read(f'{VO}/p_{k}.wav'); a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.17*G[k]; i=int(e['t']*SR); a=a[:N-i]; a[-400:]*=np.linspace(1,0,400); vo[i:i+len(a)]+=a[:,None]; vw[i:i+len(a)]+=a[:,None]*WET.get(k,.10); act[max(0,i-4800):i+len(a)+2400]=1.35 if k in('c1','c2','c2b','b1') else 1
    if k in('v1','v1b'): r_=a[::-1]; r_=fftconvolve(r_,CAVE[:,0])[:len(a)+SR][::-1]; j=max(0,i-SR); vw[j:j+len(r_)]+=(r_*.35)[:N-j,None]
vo+=np.stack([fftconvolve(vw[:,c],CAVE[:,c])[:N] for c in(0,1)],1)
k_=int(.12*SR); duck=np.convolve(act,np.ones(k_)/k_,'same')[:,None]
# carve the speech band out of the bed under every line
def carve(x,d):
    b=flt(flt(x,350),None,4800); return x-b*np.minimum(.85,d*.55)
# hard silence after the cut to black (58.25), only the tail of the last words, the hit, and the whisper
cut=ev((0,1),(58.20,1),(58.27,0),(60,0)); tail=ev((0,0),(58.6,0),(58.62,1),(60,1))
mus=mus/np.percentile(np.abs(mus),99.5)*.50; M=mus*(1-.52*duck)*np.maximum(cut,tail*.8)*ev((0,3.4),(6.8,3.0),(7.4,2.1),(17.8,1.9),(18.2,1.25),(31.9,1.3),(32,1.45),(46.9,1.35),(47,1.6),(54.8,1.5),(58.2,1.5),(60,2.2)); F=fx*.42*(1-.48*duck)*np.maximum(cut,tail)
M=carve(M,duck); F=carve(F,duck); mix=M+F+vo*.95
def limit(x,c=.89):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    p=np.abs(x).max(1); w=int(.006*SR); g=np.minimum(1,c/np.maximum(maximum_filter1d(p,w*2+1),1e-6)); return x*uniform_filter1d(g,w)[:,None]
mix=flt(mix,28)
def lufs(x): # gated BS.1770 loudness (K-weighting approximated by shelf+highpass)
    y=flt(x,60)+.58*flt(x,1700,None,1); h=int(.1*SR); p=np.array([(y[i:i+4*h]**2).mean(0).sum() for i in range(0,N-4*h,h)]); l=-.691+10*np.log10(p+1e-12); g=p[l>-70]; g2=g[-.691+10*np.log10(g)>-.691+10*np.log10(g.mean())-10]; return -.691+10*np.log10(g2.mean())
for _ in range(3): mix=limit(mix*10**((-13.5-lufs(mix))/20),.84)
mix[-2400:]*=np.linspace(1,0,2400)[:,None]
sf.write(OUT,mix,SR,subtype='PCM_24')
for a,b in((0,7),(7,18),(18,32),(32,47),(47,58.2),(58.25,60)):
    db=lambda x:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1); print(a,b,'mix',db(mix),'mus',db(M),'fx',db(F),'vo',db(vo*.95))
for k,e in E.items():
    i=int(e['t']*SR); j=i+int(len(e['e'])*SR/48); r=lambda x:np.sqrt((flt(x[i:j],300,4000)**2).mean()); print(k,'speech-band voice/bed dB',round(20*np.log10(r(vo*.95)/r(M+F)),1))
