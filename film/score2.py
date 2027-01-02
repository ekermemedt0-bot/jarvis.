"""PART 2 score + sound design + final mix. python score2.py VO_DIR WORK OUT.wav   (voices always sit in front of everything)"""
import sys,json,subprocess,numpy as np,soundfile as sf,mido
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
VO,WK,OUT=sys.argv[1:4]; SR=48000; DUR=60.0; N=int(SR*DUR); rg=np.random.default_rng(5)
# ------------------------------------------------ orchestra (MIDI -> FluidSynth), D minor
TR={}
def n(ins,t,d,p,v): TR.setdefault(ins,[]).append((t,d,p,int(v)))
PIANO,STR,TREM,CELLO,CB,CHOIR,AAH,HORN,TBN,TIMP,PIZZ,BELL,HARP,BR,VOX,MBOX,EHORN,GLASS=0,48,44,42,43,52,53,60,57,47,45,14,46,61,91,10,69,92
def ch(ins,t,d,ps,v): [n(ins,t,d,p,v) for p in ps]
# 0-3.7 the eye
n(PIANO,.02,3.5,26,120); n(PIANO,.02,3.5,38,100); n(CB,0,3.8,26,80); ch(TREM,.0,1.9,(62,63),54); ch(TREM,1.6,2.1,(62,63,68,69),66)
for i,p in enumerate((74,75,81,80)): n(PIANO,.55+i*.52,1.6,p,46)
for i in range(13): n(TREM,2.2+i*.115,.15,57+i,60+i*4)
# 3.7-8 the army
ch(STR,3.7,2.1,(38,50,53,57,62),108); ch(CHOIR,3.7,2.1,(50,57,62,65),104); ch(TBN,3.7,1.6,(38,45,50),112); ch(HORN,3.7,1.8,(50,57,62),104); n(CB,3.7,2.,26,118)
ch(STR,5.8,2.3,(34,46,50,53,58),72); ch(CHOIR,5.8,2.2,(46,53,58),58); n(CB,5.8,2.3,34,92); [n(CELLO,3.7+i*.2425,.18,(50,57,53,57)[i%4],86-i*1.5) for i in range(18)]
for t,v in((3.7,127),(4.67,96),(5.15,104),(5.64,112),(6.6,70)): n(TIMP,t,1.4,38,v)
# 8-10.4 alone with the question      10.4-14.4 the answer
ch(STR,8.0,2.5,(50,57),40); [n(PIANO,t,2.2,p,v) for t,p,v in((8.05,62,56),(9.72,65,50),(10.05,64,46))]
for t,d,c in((10.45,2.,(34,46,53,58,62)),(12.45,2.1,(33,45,52,57,61))): ch(STR,t,d+.2,c,56); n(CB,t,d,c[0],66)
[n(CELLO,t,d,p,v) for t,d,p,v in((10.5,.95,62,74),(11.45,.9,65,76),(12.45,.7,64,80),(13.15,.6,61,78),(13.75,.7,57,70))]
# 14.4-18 the stone answers
ch(VOX,14.5,3.6,(50,57,62),58); [n(HARP,15.0+i*.16,1.6,(62,65,69,74,77,81)[i%6]+12*(i//6%2),50+i*2) for i in range(18)]; ch(STR,15.0,3.0,(50,57,65,69),50); ch(CHOIR,16.2,1.9,(62,69,74),58); n(BELL,15.0,3,74,62)
# 18-27.6 a thousand years ago
[n(BELL,t,4,p,v) for t,p,v in((18.0,50,104),(20.7,50,82),(22.92,45,86),(24.9,46,86),(26.3,45,80))]
for t,d,c in((18.0,2.7,(38,50,57,62)),(20.7,2.2,(39,51,58,63)),(22.9,2.0,(38,50,57,62)),(24.9,1.4,(34,46,53,62)),(26.3,1.35,(33,45,52,61))): ch(STR,t,d+.15,c,62); ch(CHOIR,t,d+.1,[max(50,p) for p in c[1:]],58); n(CB,t,d,c[0]-12 if c[0]>37 else c[0],76); ch(HORN,t,d,(c[1],),58)
[n(EHORN,t,d,p,v) for t,d,p,v in((18.35,.9,69,78),(19.25,.45,70,74),(19.7,.95,69,76),(20.7,.65,67,74),(21.35,.4,66,72),(21.75,1.1,67,80),(22.95,1.2,62,76),(24.2,.6,63,72),(24.9,.9,65,82),(25.8,.5,64,78),(26.3,1.25,61,84))]
[n(HARP,18.0+i*.45,1.4,(50,57,62,65,62,57)[i%6]+(1 if 20.7<=18+i*.45<22.9 and i%6 in(0,1,2) else 0),48) for i in range(21)]
# 27.6-37.1 his mother
ML=((27.75,65,54),(28.6,69,58),(29.05,72,60),(29.5,74,62),(30.4,72,54),(31.35,69,52),(31.85,70,54),(32.35,69,54),(33.15,65,58),(33.65,67,60),(34.5,69,66),(35.0,74,72),(35.5,77,74),(36.0,76,74),(36.5,73,70))
for t,p,v in ML: n(MBOX,t,2.4,p+12,v); n(PIANO,t,2.4,p,v-4)
for i,(t,d,c) in enumerate(((27.6,1.9,(46,53,58,62)),(29.5,1.85,(41,53,57,60)),(31.35,1.75,(48,55,60,64)),(33.1,1.4,(38,50,57,65)),(34.5,1.45,(46,53,58,65,70)),(35.95,1.2,(45,52,57,61,69)))): ch(VOX,t,d+.4,c,52); ch(STR,t,d+.3,c,40+i*9); ch(AAH,t,d+.3,[p+12 for p in c[1:4]],38+i*9); n(CB,t,d,c[0]-(12 if c[0]>40 else 0),44+i*9)
# 37.1-41 war
WAR=((37.1,1.0,(38,50,53,57,62)),(38.1,1.0,(34,46,53,58,62)),(39.1,.55,(43,50,55,58,62)),(39.65,1.2,(45,52,57,61,64,69)))
for k,(t,d,c) in enumerate(WAR): ch(STR,t,d,c,96+k*8); ch(TBN,t,d,c[:3],104+k*6); ch(HORN,t,d,c[1:4],100+k*6); ch(CHOIR,t,d,[max(50,p) for p in c[1:]],84+k*10); n(CB,t,d,c[0]-12 if c[0]>40 else c[0],118)
[n(CELLO,37.1+i*.125,.1,WAR[min(3,int(i*.125>=1)+int(i*.125>=2)+int(i*.125>=2.55))][2][0]+12+(0,0,7,0,3,0,7,12)[i%8],84+i) for i in range(30)]
[n(TREM,39.3+i*.1,.12,60+i,76+i*3) for i in range(15)]
# 41 DROP: the theme from his first power, now at full size
DP=((41.04,1.15,(26,38,50,57,62,65,69,74)),(42.19,1.15,(34,46,53,58,62,65,70,74)),(43.34,1.15,(29,41,48,53,60,65,69,72)),(44.49,1.4,(33,45,52,57,61,64,69,73)))
for k,(t,d,c) in enumerate(DP):
    g=1 if k<3 else .86
    ch(STR,t,d+.1,[p for p in c if p>35],118*g); ch(CHOIR,t,d+.1,[max(50,p) for p in c[1:]],122*g); ch(AAH,t,d+.1,[max(50,p) for p in c[2:]],104*g); ch(HORN,t,d,c[2:5],120*g); ch(TBN,t,d,c[1:4],120*g); n(CB,t,d,c[0] if c[0]>27 else 26,124*g); n(TIMP,t,1.3,38 if k!=3 else 45,126*g)
    [n(CELLO,t+i*.144,.11,c[1]+12+(0,7,12,7,3,7,12,15)[i],94*g) for i in range(8)]
[ (n(BR,t,d,p-12,112),n(HORN,t,d,p-12,116),n(STR,t,d,p+12,96)) for t,d,p in((41.04,.75,74),(41.79,.4,77),(42.19,.72,82),(42.91,.43,81),(43.34,.72,81),(44.06,.43,77),(44.49,1.5,76))]
# 46-51.7 silence
[n(PIANO,t,3.2,p,v) for t,p,v in((46.25,62,46),(47.15,69,40),(48.1,65,38))]; n(STR,46.0,3.6,50,26)
ch(TREM,49.6,2.2,(61,62),50); n(CB,49.7,2.2,26,76); n(BELL,50.3,3,49,72); n(PIANO,50.3,3,26,104); n(PIANO,50.3,3,27,74)
# 51.7-54.9 two voices in one mouth: her music box, out of tune with itself
for i,p in enumerate((77,76,73,77,74,70,73)): n(MBOX,51.85+i*.45,1.6,p,52); n(GLASS,51.85+i*.45,1.4,p-11,34)
ch(CHOIR,52.5,2.5,(50,51,56),56); n(CB,52.5,2.5,27,86); ch(TREM,53.4,1.6,(62,63,68),60)
# 54.9-58.25 the king
for t,d,c,v in((54.92,1.15,(26,38,45,50,53),96),(56.07,1.2,(27,39,46,51,54),108),(57.3,.95,(26,38,45,50,57,62,65,68),127)): ch(STR,t,d,[p for p in c if p>35],v); ch(TBN,t,d,c[1:4],v); ch(CHOIR,t,d,[max(50,p) for p in c[2:]],v); ch(HORN,t,d,c[2:5],v); n(CB,t,d,c[0],v); n(TIMP,t,1.2,38,v)
[n(TREM,55.4+i*.15,.18,56+i,58+i*4) for i in range(18)]; n(PIANO,58.66,1.3,26,96); n(PIANO,58.66,1.3,33,62)
GAIN={PIANO:1.25,STR:.8,TREM:.65,CELLO:.95,CB:1.0,CHOIR:1.0,AAH:.75,HORN:.8,TBN:.75,TIMP:1.2,BELL:.6,HARP:.9,BR:.7,VOX:.6,MBOX:.75,EHORN:.85,GLASS:.4}
def render(ins,ev):
    m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000)); tr.append(mido.Message('program_change',program=ins)); E=[]
    for t,d,p,v in ev: E+=[(t,1,p,min(127,max(1,v))),(t+d,0,p,0)]
    E.sort(key=lambda e:(e[0],e[1])); c=0
    for t,on,p,v in E: k=int(round(t*960)); tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=v,time=max(0,k-c))); c=max(c,k)
    f=f'{WK}/j{ins}'; m.save(f+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','.5','-r',str(SR),'-F',f+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    a,_=sf.read(f+'.wav'); o=np.zeros((N,2)); k=min(N,len(a)); o[:k]=a[:k]; return o*GAIN[ins]
def flt(a,lo=None,hi=None,o=2):
    if lo: a=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),a,axis=0)
    if hi: a=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),a,axis=0)
    return a
def IR(sec,br,pre=.02,lo=None):
    k=int(sec*SR); t=np.arange(k)/SR; x=rg.standard_normal((k,2))*np.exp(-6.9*t/sec)[:,None]; x=flt(x,lo,br,1); x=np.vstack([np.zeros((int(pre*SR),2)),x]); return x/np.sqrt((x**2).sum(0))
HALL,CAVE,ROOM=IR(2.8,4200),IR(4.5,2600,.05),IR(.55,5200,.012,220)
conv=lambda x,ir:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
mus=sum(render(i,e) for i,e in TR.items()); mus=mus+conv(mus,HALL)*.42
# ------------------------------------------------ sound design
fx=np.zeros((N,2)); wetb=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR; nz=lambda d:rg.standard_normal(int(d*SR))
def put(t,a,g=1,pan=0,wet=.3):
    i=int(t*SR); a=np.asarray(a); a=a if a.ndim==2 else np.stack([a*min(1,1-pan),a*min(1,1+pan)],1)
    k=min(len(a),N-i); fx[i:i+k]+=a[:k]*g; wetb[i:i+k]+=a[:k]*g*wet
def heart():
    o=np.zeros(int(.7*SR))
    for s,a in((0,1),(.24,.7)): t=T(.3); b=np.sin(2*np.pi*(46*t+14*(1-np.exp(-t*28))/28*2))*np.exp(-t*15)*a; i=int(s*SR); o[i:i+len(b)]+=b
    return np.tanh(o*2.2)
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
def crackle(d,rate=60,lo=900): # thousands of bodies breaking into ash
    o=np.zeros(int((d+.1)*SR))
    for _ in range(int(d*rate)): i=int(rg.uniform(0,d)*SR); b=flt(nz(.05),lo*rg.uniform(.6,2.5),9500)*np.exp(-T(.05)*rg.uniform(60,160))*rg.uniform(.1,1)**2; o[i:i+len(b)]+=b
    return np.tanh(o*1.4)
def coin(f=3100,d=1.3): t=T(d); return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*a for r,q,a in((1,5,.5),(1.51,7,.35),(2.27,9,.3),(2.94,13,.2),(.52,11,.2)))+flt(nz(d),5000)*np.exp(-t*180)*.3
def metal(d=2.6,f=196): t=T(d); return sum(np.sin(2*np.pi*f*r*t+i)*np.exp(-t*(1.3+.5*i))/(1+.35*i) for i,r in enumerate((1,1.41,2.09,2.77,3.52,4.31,5.9,7.2)))*.3+flt(nz(d),2500,9000)*np.exp(-t*30)*.35
def shimmer(d,base=587): t=T(d); return sum(np.sin(2*np.pi*base*r*t+3*np.sin(2*np.pi*(.2+.13*i)*t))*(1+np.sin(2*np.pi*(.7+.4*i)*t+i))/(i+2) for i,r in enumerate((1,1.5,2,2.52,3,4,5.04)))*np.sin(np.pi*t/d)**.7*.25
def zap(d=.35): t=T(d); return flt(np.sign(np.sin(2*np.pi*np.cumsum(90+60*rg.random(len(t)))/SR))*(rg.random(len(t))>.4)*np.interp(t,np.linspace(0,d,40),rg.random(40)**2),900,9000)*np.exp(-t*6)
def step(): t=T(.16); return flt(nz(.16),250,2600)*np.exp(-t*34)*.5+np.sin(2*np.pi*75*t)*np.exp(-t*40)*.7
def breath(d=.55): t=T(d); return flt(nz(d),900,3800)*np.sin(np.pi*t/d)**2
def whoosh(d=.7,c=.6,hi=1800): t=T(d); return flt(nz(d),150,hi)*np.exp(-((t-c*d)/(d*.17))**2)
def flap(): t=T(.5); return flt(nz(.5),50,500)*np.exp(-((t-.15)/.09)**2)*2
def sizzle(d): t=T(d); return flt(nz(d),3500,11000)*(.5+.5*rg.random(len(t)))*np.sin(np.pi*t/d)**.6*.5
t=np.arange(N)/SR; ev=lambda *k:np.interp(t,[a for a,_ in k],[b for _,b in k])[:,None]
rain=np.stack([flt(nz(DUR),1100,9500)*.55+flt(nz(DUR),250,900)*.5 for _ in(0,1)],1); wind=np.stack([flt(nz(DUR),130,520)*(1.1+.8*np.sin(2*np.pi*.11*t+c)+.4*np.sin(2*np.pi*.31*t)) for c in(0,1.4)],1)
fx+=rain*ev((0,.25),(1.,.5),(3.6,.8),(3.7,1),(17.5,.85),(18,0),(27.6,0),(37.05,0),(37.2,1),(40.95,1),(41.5,0),(54.9,0),(55.2,.9),(58.2,1),(58.25,0))*.050+wind*ev((0,.7),(3.7,1.1),(14.4,.9),(17.9,.9),(18.2,1.1),(27.5,1.0),(27.7,.3),(37,.35),(37.2,1.1),(41,.4),(43,1.3),(46,.95),(51.7,.8),(54.9,1.),(58.2,1.3),(58.26,0))*.12
for a,g,c in((2.55,.8,1),(3.70,.95,1),(6.9,.4,.3),(12.9,.35,.2),(37.25,.7,.8),(38.0,.8,.8),(39.35,.5,.5),(54.95,.8,.7),(56.2,.6,.5),(57.3,.9,1)): put(a,thunder(near=c),g*.60,rg.uniform(-.3,.3))
# opening: a hit in the first tenth of a second, then a heart, then eyes opening everywhere
put(.0,boom(2.4,130,30,3),.85); put(.0,whoosh(.5,.25,6000),.5); put(.02,heart(),.9); [put(a,heart(),.62+.10*i,0,.1) for i,a in enumerate((.95,1.75,2.45,3.05))]; put(.45,whoosh(2.3,.55,2600),.75); put(1.5,riser(2.15,110,6500),.48)
for i in range(46): a=.9+2.4*rg.random()**.8; put(a,flt(nz(.09),1600,8000)*np.exp(-T(.09)*48),.11,rg.uniform(-.9,.9),.6)
put(1.2,growl(2.3,34,19,4),.30,-.4,.9); put(1.7,growl(1.9,41,24,6),.25,.5,.9)
# the army: wings, a wave of knees
put(3.7,boom(3,110,25,3),1.0); put(3.72,whoosh(1.0,.4,2400),.8); [put(3.8+.33*i,flap(),.45,(-.5,.5)[i%2],.5) for i in range(4)]
put(4.55,boom(1.6,90,30,2.4),.7); put(4.55,stone(.7),.5)
for i in range(26): a=4.45+i*.062+rg.uniform(0,.05); put(a,taiko(1-.022*i,rg.uniform(44,66)),.40,rg.uniform(-.8,.8),.7)
put(4.5,flt(nz(2.2),None,80,2)*6*np.sin(np.pi*T(2.2)/2.2)**.6,.38); put(5.1,growl(.9,39,22,1),.30,0,.5); put(7.85,growl(.8,36,20,3),.20,0,.5)
for a in(8.25,9.75): put(a,breath(.35),.16)
for a in(8.0,8.9,9.8): put(a,heart(),.34,0,.1)
put(10.42,growl(.7,38,21,8),.18,0,.6); put(13.95,growl(.6,35,18,9),.18,0,.6)
# the stone and the vision
put(14.9,boom(1.2,80,40,1.6),.30); put(14.95,shimmer(3.1,440),.34,0,1.2); put(14.95,np.sin(2*np.pi*np.cumsum(55+3*np.sin(2*np.pi*.6*T(3.)))/SR)*np.sin(np.pi*T(3.)/3.)**.6,.14); [put(15.0+.17*i,zap(),.05,rg.uniform(-.4,.4),.5) for i in range(6)]
put(16.5,riser(1.5,250,9000),.42); put(18.0,boom(2.6,90,30,2),.55); put(18.0,shimmer(2.4,880),.25,0,1.2)

put(20.75,coin(3000),.10,-.1,.4); put(21.1,coin(3300,.8),.07,.1,.4); put(23.35,coin(3150),.13,0,.4)
q=2400*(1-.35*T(1.15)/1.15); put(23.4,np.sin(2*np.pi*np.cumsum(q)/SR)*(1+np.sign(np.sin(2*np.pi*(7+5*T(1.15))*T(1.15))))*.5*(T(1.15)/1.15)**1.5,.045,0,.6); put(24.55,boom(1.4,85,32,2),.5); put(24.58,coin(1900,1.5),.16,0,1.)
put(25.1,flt(nz(1.9),400,2500)*np.abs(np.sin(2*np.pi*1.35*T(1.9)))**3,.05); put(26.45,coin(3050),.10,-.3,.5); put(26.95,coin(1950,1.4),.14,-.2,1.); put(26.6,riser(1.0,200,5000)[::1],.30)
# the spirit: the rain stops in the air
put(27.6,shimmer(5.0,523),.26,0,1.3); put(27.6,boom(3.2,70,30,1.5),.42); put(27.62,whoosh(1.2,.3,3000)[::-1],.3); put(32.2,shimmer(4.9,587),.20,0,1.3); [put(a,heart(),.36,0,.3) for a in(31.5,32.3,33.1,33.9)]
put(34.45,metal(2.8,196),.36,.1,.9); put(34.47,boom(1.4,80,36,2),.45); [put(34.5+.12*i,metal(.7,330+55*i),.13,(-.4,.4)[i%2],.7) for i in range(5)]
for a in np.arange(35.0,37.0,.43): put(a,heart(),.55+.18*(a-35),0,.15)
put(36.4,shimmer(.9,1175)[::-1],.25,0,1)
# war
put(37.1,boom(2.2,100,28,2.6),.75); put(37.02,growl(.5,62,35,2),.35,0,.9); [put(38.46+.07*i,growl(1.4+.1*i,(58,74,49,88,66,95,53)[i],26+4*i,20+i),.22,(-.8,.7,-.4,.5,.9,-.9,0)[i],1.) for i in range(7)]; [put(37.2+.27*i,flap(),.5,(-.6,.6)[i%2],.5) for i in range(7)]
a=37.1
while a<40.85:
    for o,g in((0,1),(.25,.45),(.375,.5),(.5,.85),(.75,.5),(.875,.6)):
        if a+o<40.88 and not 39.3<a+o<39.6: put(a+o,taiko(g*(.55+.10*(a-37.1)),rg.uniform(54,66)),.60,rg.uniform(-.3,.3),.35)
    a+=1.
put(39.3,riser(1.62,120,8500),.52); [put(39.6+.16*i,zap(),.16,rg.uniform(-.5,.5),.5) for i in range(8)]; put(40.55,whoosh(.45,.8,3500),.9)
# 41: the hand hits the ground
put(SL:=41.0,boom(5,150,23,3.8),1.45); put(SL,flt(nz(1.5),1400,12000)*np.exp(-T(1.5)*4),.34,0,.8); put(SL,stone(1.1),.6); put(SL+.03,whoosh(2.9,.22,3200),1.2,0,.6); put(SL+.05,shimmer(4.2,330),.30,0,1.2); put(41.3,crackle(4.3,170),.42,0,.5); put(41.35,riser(1.3,2000,300)[::-1],.3)
for i in range(9): put(41.35+.2*i,growl(.8,rg.uniform(60,110),30,40+i),.17*(1-.06*i),rg.uniform(-.9,.9),1.2)
a=41.04
while a<45.4:
    for o,g in((0,1),(.2875,.5),(.575,.8),(.719,.45),(.8625,.65)): put(a+o,taiko(g*.95),.62,rg.uniform(-.25,.25),.35)
    a+=1.15
put(43.5,growl(1.9,57,31,12),.42,.2,1.); put(44.3,crackle(1.9,120,1500),.35,.2,.6); put(45.2,whoosh(1.1,.4),.4)
# silence, ash, the other hand
put(46.9,breath(.6),.22); put(47.8,breath(.5),.17); put(47.0,step(),.35); put(48.0,step(),.35); [put(a,heart(),g,0,.15) for a,g in((48.75,.35),(49.5,.5),(50.3,.85),(51.0,.7),(51.55,.75))]
put(49.6,sizzle(1.3),.30); put(49.3,riser(1.0,300,7000),.28); put(50.3,boom(1.8,85,27,2.6),.7); [put(50.0+.15*i,zap(),.13,rg.uniform(-.4,.4),.5) for i in range(8)]; put(50.3,growl(1.3,36,19,15),.22,0,.9)
# the second voice
put(52.4,boom(1.6,75,29,2.2),.60); put(51.75,np.sin(2*np.pi*np.cumsum(41+1.5*np.sin(2*np.pi*.7*T(3.2)))/SR)*np.sin(np.pi*T(3.2)/3.2)**.4,.17); [put(a,heart(),.42,0,.1) for a in np.arange(52.5,54.8,.62)]; put(54.15,riser(.75,150,5000),.35)
# the king rises
put(54.92,boom(3.2,90,22,3),.95); put(54.95,flt(nz(3.3),None,70,2)*6*(T(3.3)/3.3)**.5,.34); [put(55.05+.16*i,stone(1.2),.30,rg.uniform(-.7,.7),.6) for i in range(9)]; put(55.1,growl(2.1,31,17,16),.38,0,1.); put(56.05,boom(1.8,95,26,2.8),.8); put(57.3,boom(1.6,120,22,3.4),1.15); put(57.3,metal(1.2,98),.3,0,.9); put(56.5,riser(.8,200,8000),.45); put(57.35,riser(.88,300,9500),.42)
for a in np.arange(55.0,57.3,.46): put(a,heart(),.5,0,.1)
put(58.66,boom(1.4,80,28,2),.55,0,.5)
fx+=conv(wetb,CAVE)*.55
# ------------------------------------------------ dialogue: dry, close, always on top
E=json.load(open('env2.json')); vo=np.zeros((N,2)); rm=np.zeros((N,2)); cv=np.zeros((N,2)); act=np.zeros(N)
G=dict(n1=1.,n1b=1.22,c1=1.12,b1=1.10,c2=1.12,b2=.95,n2=1.,n3=1.,n3b=1.,m1=.98,b3=1.05,m2=1.,c3=1.45,b4=1.5,k1=1.15,n4=1.38,end=.75); WET=dict(c1=.10,c2=.09,c3=.16,m1=.20,m2=.20,k1=.10,b4=.16,b2=.06,b1=.05,b3=.05,end=.25)
for k,e in E.items():
    a,_=sf.read(f'{VO}/p_{k}.wav'); a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.17*G[k]; i=int(e['t']*SR); a=a[:N-i]; a[-400:]*=np.linspace(1,0,400); vo[i:i+len(a)]+=a[:,None]; rm[i:i+len(a)]+=a[:,None]*.16; cv[i:i+len(a)]+=a[:,None]*WET.get(k,.03); act[max(0,i-5800):i+len(a)+2400]=1.42 if k in('n1b','n4','b4','c3') else 1
    if k in('m1','m2'): r_=fftconvolve(a[::-1],HALL[:,0])[:len(a)+SR][::-1]; j=max(0,i-SR); cv[j:j+len(r_)]+=(r_*.10)[:N-j,None]   # a breath of her voice arrives before she speaks
vo+=conv(rm,ROOM)+conv(cv,CAVE); w_=int(.14*SR); duck=np.convolve(act,np.ones(w_)/w_,'same')[:,None]
carve=lambda x,d:x-flt(flt(x,320),None,5200)*d*.66                    # takes the speech band out of music and effects under each line
cut=ev((0,1),(58.20,1),(58.26,0),(60,0)); tail=ev((0,0),(58.6,0),(58.62,1),(60,1)); gap=ev((0,1),(40.88,1),(40.94,.12),(41.0,.12),(41.005,1),(60,1))
mus=mus/np.percentile(np.abs(mus),99.5)*.50; M=mus*(1-.42*duck)*np.maximum(cut,tail*.8)*gap*ev((0,1.9),(3.6,1.9),(3.7,1.3),(7.9,1.35),(8.1,2.3),(14.4,2.0),(18,1.9),(27.5,1.9),(27.6,2.3),(33,2.0),(37,1.7),(37.1,1.3),(40.9,1.4),(41,1.65),(45.8,1.6),(46.2,2.5),(51.7,2.3),(54.8,2.0),(54.9,1.35),(58.2,1.4),(60,2.2)); F=fx*.42*(1-.42*duck)*np.maximum(cut,tail)*gap
M=carve(M,duck); F=carve(F,duck); V_=vo*1.12; mix=M+F+V_
def limit(x,c=.89): p=np.abs(x).max(1); w=int(.006*SR); g=np.minimum(1,c/np.maximum(maximum_filter1d(p,w*2+1),1e-6)); return x*uniform_filter1d(g,w)[:,None]
def lufs(x):
    y=flt(x,60)+.58*flt(x,1700,None,1); h=int(.1*SR); p=np.array([(y[i:i+4*h]**2).mean(0).sum() for i in range(0,N-4*h,h)]); l=-.691+10*np.log10(p+1e-12); g=p[l>-70]; g2=g[-.691+10*np.log10(g)>-.691+10*np.log10(g.mean())-10]; return -.691+10*np.log10(g2.mean())
mix=flt(mix,28)
for _ in range(3): mix=limit(mix*10**((-13.5-lufs(mix))/20),.84)
mix[-2400:]*=np.linspace(1,0,2400)[:,None]; sf.write(OUT,mix,SR,subtype='PCM_24')
db=lambda x,a,b:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
for a,b in((0,3.7),(3.7,8),(8,14.4),(14.4,18),(18,27.6),(27.6,37.1),(37.1,41),(41,46),(46,51.7),(51.7,54.9),(54.9,58.2),(58.25,60)): print(a,b,'mix',db(mix,a,b),'mus',db(M,a,b),'fx',db(F,a,b),'vo',db(V_,a,b))
for k,e in E.items(): i=int(e['t']*SR); j=i+int(len(e['e'])*SR/48); r=lambda x:np.sqrt((flt(x[i:j],300,4000)**2).mean()); print(k,'voice over bed dB',round(20*np.log10(r(V_)/r(M+F)),1))
