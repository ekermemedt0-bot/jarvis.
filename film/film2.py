"""PART 2 - timeline, performance and shots. Same command line as sets.py (use --vo env2.json)."""
from cast2 import *
# ---------- timeline
BOLTS=[(2.55,.9),(3.72,1.3),(6.9,.5),(12.9,.5),(37.25,1.0),(38.0,1.2),(39.35,.8),(41.0,1.0),(54.95,.9),(56.2,.8),(57.3,1.3)]
def bolt(t): return sum(a*(math.exp(-(t-b)*7)*(1 if (t-b)%.11<.07 or t-b>.25 else .25)) for b,a in BOLTS if 0<=t-b<1.2)
SLAM=41.0; WAVE=24.; FB=(18.0,27.6)
# ---------- cast and props
king=King(); mom=Mother(); army=Army(mon); giant=Giant(king,mon); LD=inst(army.lead,'lead'); coins=[coin(0),coin(1)]; CG,cgm,HT,htm=cage()
blk=mat('pitblack',(.004,.003,.003),rough=.9); soil2=mat('soil2',(.16,.10,.06),(.07,.045,.03),.85,3.,.8)
FP=[rbox('fpit',(.98,2.0,.03),blk,.004) for _ in(0,1)]; MND=[blob(f'mound{i}',[((0,0,0),(.42,.95,.26)),((.1,.5,.02),(.36,.5,.24)),((-.06,-.5,0),(.38,.5,.22))],soil2,.06,.05,2.2) for i in(0,1)]
B=Builder(); [B.box(soil2,c,z) for c,z in(((0,-1.15,-1.5),(2.2,.3,3.0)),((0,1.15,-1.5),(2.2,.3,3.0)),((-.65,0,-1.5),(.3,2.6,3.0)),((.65,0,-1.5),(.3,2.6,3.0)))]; WALL=B.build('gwall_'); MND2=[*WALL]
HILL=ground('hill',earth,lambda x,y:hz(y)-.10+(.5*noise.noise(Vector((x*.12,y*.12,5)))+.12*noise.noise(Vector((x*.6,y*.6,2))))*ss(12,18,y),(-75,75),(11.2,95),90,70); sc.cycles.transparent_max_bounces=14
Lrim=light('POINT','rim',(.5,.7,1),0,size=.35)
CMN={o.name:o for o in CEM}; OLDWORLD=[o for n,o in CMN.items() if n.startswith('cm_') and not(n.endswith('grass') or n.endswith('bark'))]; SOIL=CMN['soil']
WR=[x for x in sc.world.node_tree.nodes if x.type=='VALTORGB']; MR=next(x for x in moonm.node_tree.nodes if x.type=='VALTORGB')
SKY=[[tuple(e.color) for e in q.color_ramp.elements] for q in(*WR,MR)]
GOLD=[[(.15,.055,.022,1),(.42,.17,.055,1)],[(.34,.28,.36,1),(2.5,.92,.22,1)],[(1,.34,.06,1),(1,.52,.15,1)]]
NAMES=[x[0] for x in TX]+[x[0] for x in MT]; STONES=[WHOLE,HL,HR,OLD,BASE,RT,RO,GR,*NAMES]
LT=[Lkey,Lrune,Leye,Lmom,Lrim,Ltoday]
OUT={}; boy.pose(0)
def extra(): return OUT
mth=lambda k,t,a=1.1,lo=.03: max(lo,min(1,a*env(k,t)))
blink=lambda t,*b: 1-.95*max([0]+[math.exp(-((t-x)/.045)**2) for x in b])
def put(l,p,e,c=None): l.location=tuple(p); l.data.energy=max(0,e); (c and setattr(l.data,'color',c))
def stones(show,ck=1.):
    """the black tombstone lies split, mother's stone stands between the halves"""
    hide(STONES,not show); hide([WHOLE,RT,GR],True)
    if not show: return
    F=T(0,TY,.16)@R(math.pi,'Z'); HL.matrix_world=F@T(-.62*ck,0,-.05*ck)@T(-.5,0,0)@R(-.62*ck,'Y')@T(.5,0,0); HR.matrix_world=F@T(.62*ck,0,-.05*ck)@T(.5,0,0)@R(.62*ck,'Y')@T(-.5,0,0); BASE.matrix_world=T(0,TY,0); OLD.matrix_world=F@T(0,0,.02)
    for o,x,z,m in TX: o.matrix_world=(HL if x<0 else HR).matrix_world@T(0,-.131,z)
    for o,z in MT: o.matrix_world=F@T(0,-.103,.02+z)
    RO.matrix_world=F@T(0,-.103,1.32)
def graveside(t):
    """one thousand years ago: two fresh graves on an empty hill"""
    hide(STONES,True); hide([WHOLE,OLD,RT,RO],False); WHOLE.matrix_world=T(-1.15,3.5,-.05); OLD.matrix_world=T(1.15,3.5,-.03); RT.matrix_world=T(-1.15,3.5,-.05)@T(0,-.135,1.05)@Matrix.Scale(1.9,4); RO.matrix_world=T(1.15,3.5,-.03)@T(0,-.105,1.0)@Matrix.Scale(1.9,4)
    for i,x in enumerate((-1.15,1.15)): FP[i].matrix_world=T(x,2.15,.035); MND[i].matrix_world=T(x*1.92,2.2,.05)
STAND=dict(pos=(0,6.9,4.0),lean=.10,hands=[(-2.6,5.2,2.8),(2.6,5.2,2.8)],feet=[(-1.3,6.5,0),(1.25,7.2,0)],claw=.45)
KNEEL=dict(pos=(0,6.3,1.95),lean=.62,hands=[(-1.35,3.35,.35),(1.25,4.6,2.1)],feet=[(-1.3,7.9,0),(1.25,4.9,0)],claw=.45)
def lord(t,k,jaw=.05,head=(0,0,0),eye=1.,flap=0,roar=0):
    D={n:lerp(STAND[n],KNEEL[n],k) if n in('pos','lean') else [lerp(a,b,k) for a,b in zip(STAND[n],KNEEL[n])] for n in('pos','lean','hands','feet')}
    if roar: D['hands']=[lerp(a,b,roar) for a,b in zip(D['hands'],[(-3.5,4.3,5.4),(3.5,4.3,5.0)])]; D['lean']=D['lean']-.28*roar
    hide(mon.all,False); mon.pose(t,**D,head=(lerp(.02,.42,k)+head[0],head[1],head[2]),jaw=jaw,fold=lerp(.18,.72,k)*(1-roar),flap=flap,eye=eye,vein=.55,claw=.45,reach=[lerp((-.1,-.4,-1),(0,-.75,-.65),k) if not roar else None,None])
def eyecam(b,right=0): e=ap(b.H,(0,-.24,.27)); f=ap(b.H.to_3x3().to_4x4(),(0,-1,0)); s=ap(b.H.to_3x3().to_4x4(),(1,0,0)); return e,nrm(f),nrm(s)
KN=dict(hip=.44,feet=[(-.17,-.34,0),(.17,.34,0)])          # one knee down
CROUCH=dict(hip=.40,lean=.62,feet=[(-.20,-.30,0),(.20,.36,0)])
def update(t):
    OUT.clear(); fb=FB[0]<=t<FB[1]; b=0 if fb else bolt(t); u=t
    # ---- neutral state, every frame
    hide(TOWN+[EY]+DEB,True); hide(CEM,False); hide([*FL,*CL,GR],True); hide(OLDWORLD+SL,fb); hide([*FP,*MND,*WALL],True); hide([x for c_ in coins for x in c_],True); hide([CG,HT],True)
    for q in(boy,king,mom): hide(q.all,True)
    hide([mom.babe],True); hide([HILL],fb or t<3.7); hide([o for n,o in CMN.items() if n in('cm_roof','cm_win')],True); hide(mon.all,True); hide(army.o+[LD],True); hide(giant.all,True)
    for l in LT: l.data.energy=0
    for i,(x,y) in enumerate(PITS): sg=1 if x>0 else -1; SL[i].matrix_world=T(x+sg*.95,y+.12,.35)@R(sg*.42,'Y')@R(sg*.15,'Z')
    lit=1-ss(41.2,42.6,t); setE(pit,2.4*lit*(.85+.3*wob(t,77,4)[0])); setE(eng2,2.6); setE(red,2.2*(1-.7*ss(41,43,t)))
    el=.17 if fb else .42; md=nrm((-.10 if fb else 0,1,el)); msk=1.
    Lmoon.data.energy=3.4 if fb else 1.0 if 8<=t<10.42 or 13.05<=t<14.4 or 39.32<=t<40.5 or 27.6<=t<31.32 else 1.3 if 46<=t<54.92 else 3.0; Lmoon.data.color=(1,.56,.22) if fb else tuple(lerp((.50,.64,1),(1,.17,.09),0.)) if 46<=t<54.92 else (1,.17,.09); Lfill.data.energy=.9 if fb else .30; Lfill.data.color=(1,.66,.42) if fb else (.30,.45,1); Lbolt.data.energy=b*5.5
    for q,cs in zip((*WR,MR),GOLD if fb else SKY):
        for e_,c_ in zip(q.color_ramp.elements,cs): e_.color=c_
    moonm.node_tree.nodes['E'].inputs[1].default_value=1.15 if fb else 1.; bg=(1.25 if fb else 1.)+b*2.2; eng2_=1
    show=lambda q:hide([o for o in q.all if o not in(q.rune,q.rune2)],False)
    F=dict(blue=1,glow=.55,open=1.,iris=.88,brow=.25)
    if t<3.70:    # 1. out of the eye: thousands of eyes look back
        show(boy); stones(False); k=ss(.45,2.75,t)**.9; boy.pose(t,pos=(0,-1.1,0),lean=.10*(1-k),head=(-.02,0,.01*math.sin(t*9)),breath=2.2*(1-k)+.8,**dict(F,open=1.22*blink(t,.24)-.15*k,iris=.68+.22*math.exp(-t*6)+.1*k,brow=1.1*(1-k),bh=.8*(1-k),mouth=.16*(1-k)+.03,mw=.3,smile=-.5,glow=1.),rune=.8*k,wind=.9)
        e,f,s=eyecam(boy); T0_=ap(boy.H,(.112,-.24,.285)); d=lerp(.52,5.7,k**1.25); tg=lerp(T0_,V(0,-1.1,1.55+.55*ss(2,3.7,t)),ss(.5,2.0,t)); setcam((lerp(T0_[0]+.02,.35,k),T0_[1]-d,lerp(T0_[2],.85,ss(.9,3.0,t))),tg,lerp(25,54,ss(.3,2.6,t)),t=t,hand=.004+.008*k,shake=.05*math.exp(-abs(t-2.6)*4)*(t>2.55))
        put(Lkey,(-.6,-2.9-.9*k,1.8+.5*k),lerp(20,30,k),(.66,.80,1)); put(Lrune,ap(boy.handM[0],(0,-.0,-.07))+V(-.1,-.25,0),3*k); hide([EY],False); eyes(3.3+t); bg=.07+b*1.5; Lmoon.data.energy=1.1+.8*k; Lfill.data.energy=.2; setE(pit,1.5*k); hide([moon],True)
    elif t<5.52:  # 2. the army, and the wave of knees
        u=t-3.7; show(boy); stones(False); k=ss(4.15,4.95,t); lord(t,k,flap=.2*math.sin(t*2)*(1-k)); hide(army.o,False); army.pose(t,kneel=lambda d,j:ss(4.25+d*.016+j*.5,4.85+d*.016+j*.5,t)); boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=.0,**F,rune=.9,wind=1.6,curl=(.15,.35)); z=ss(-.1,1.5,u)
        setcam((1.05-.9*z,-4.3-6.2*z,.72+7.6*z),(0,6.5+9*z,4.1-1.1*z),lerp(70,58,z),t=t,shake=.07*math.exp(-u*3)+.02); put(Lkey,(1.7,-3.6,3.0),38,(.55,.68,1)); put(Leye,(0,4.4,6.2),90); Lfill.data.energy=.95; Lmoon.data.energy=5.5
    elif t<8.0:   # 3. the first of them speaks
        u=t-5.52; stones(False); lord(t,1-.10*ss(6.3,7.0,t),jaw=.04+.75*env('c1',t),head=(.06-.30*ss(6.5,7.0,t),.05*math.sin(t*.9),0),eye=1.15); hide(army.o,False); army.pose(t,kneel=lambda d,j:ss(4.25+d*.016+j*.5,4.85+d*.016+j*.5,t)); h=mon.hp
        setcam((h[0]+1.55-.35*u,h[1]-5.1+.28*u,h[2]-1.25+.05*u),(h[0]-.10,h[1]-.3,h[2]-.02),44-1.6*u,t=t); put(Lkey,(h[0]+2.1,h[1]-3.0,h[2]+1.2),75,(.55,.68,1)); put(Leye,(h[0],h[1]-1.6,h[2]-.6),16); Lfill.data.energy=.6
    elif t<10.42: # 4. where is my mother
        u=t-8; show(boy); stones(False); s_=env('b1',t); boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=.05+.06*ss(8.4,9.4,t),head=(-.06+.07*ss(8.3,9.5,t),.10-.10*ss(8.1,8.6,t),.025*math.sin(t*2.3)),**dict(F,open=blink(t,8.28)*1.08,brow=-.15-.55*ss(8.5,9.3,t)+.9*ss(9.6,10.1,t),bh=.15,mouth=mth('b1',t,.85),mw=.42,smile=-.55,glow=.7),rune=.9); e,f,s=eyecam(boy)
        setcam(e+f*(1.42-.15*u)+s*.22+V(0,0,-.06),e+V(0,0,-.03),44-1.2*u,t=t,hand=.007); put(Lkey,e+f*1.0+s*.75+V(0,0,.5),15,(.66,.80,1)); put(Lrim,e-f*.9-s*.8+V(0,0,.5),16,(1,.14,.06)); put(Lrune,e+f*.7-s*.5+V(0,0,-.6),.9)
    elif t<13.05: # 5. she died hiding you
        u=t-10.42; stones(False); j_=env('c2',t); lord(t,1,jaw=.03+.62*j_,head=(.10-.24*ss(12.0,13.0,t),.04*math.sin(t*.8),.05*ss(11.2,12,t)),eye=.95+.3*ss(13.0,13.7,t)); hide(army.o,False); army.pose(t,kneel=lambda d,j:1); h=mon.hp
        z=ss(0,4,u); setcam((.50-.10*z,-3.15+.75*z,1.22+.16*z),(.02,h[1],h[2]-.75+.15*z),lerp(50,41,z),t=t); put(Lkey,(h[0]+2.3,h[1]-3.2,h[2]+1.0),70,(.55,.68,1)); put(Leye,(h[0],h[1]-1.5,h[2]-.7),14); put(Lrim,(-1.5,-.2,2.4),14,(.4,.6,1)); Lfill.data.energy=.6
    elif t<14.4:  # 5b. ...from us: he understands
        u=t-13.05; show(boy); stones(False); k=ss(13.15,13.55,t); q=ss(13.6,14.3,t); boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=.05+.04*q,head=(-.05+.10*q,-.05*k,.02*math.sin(t*11)*k),breath=2.4,**dict(F,open=(1.0+.30*k-.22*q)*blink(t,13.62),iris=.88-.26*k,brow=.3+.75*k,bh=.2+.7*k,mouth=.03+.15*k-.06*q,mw=.34,smile=-.7,look=(0,-.25*q),glow=.55+.45*k),rune=.9,wind=.8); e,f,s=eyecam(boy)
        setcam(e+f*(1.50-.22*u)-s*.16+V(0,0,-.04),e+V(0,0,-.03),43-1.5*u,t=t,hand=.007); put(Lkey,e+f*1.0-s*.7+V(0,0,.5),15,(.66,.80,1)); put(Lrim,e-f*.9+s*.8+V(0,0,.5),16,(1,.14,.06)); put(Lrune,e+f*.7+V(0,0,-.6),.9)
    elif t<16.02: # 6. his hand on her stone
        u=t-14.4; show(boy); stones(True); k=ss(14.35,15.0,t); hy=TY+.155; p0=V(-.34,-1.30,.38); boy.pose(t,pos=p0,lean=.16,head=(.15,-.15,0),**dict(F,mouth=mth('b2',t,.8)),hands=[lerp((-.25,-.45,.95),V(.02,hy,1.335)-p0,k),(.40,-.30,.62)],palm=[((.05,-.18,1),(0,-1,0)),None],curl=(.06,.3),rune=lerp(.6,1.1,ss(14.9,15.5,t)),armk=1.72,capefloor=0); hide(boy.all,True); hide([boy.ua[0],boy.la[0],boy.cf[0],boy.palm[0],*boy.fing[0],boy.rune],False)
        g=ss(14.95,15.6,t); setE(eng2,1.0+1.5*g+1.5*ss(15.6,16,t)); setcam((.62-.10*u,-.72-.10*u,1.50-.04*u),(-.02,TY,1.15),53-2.5*u,t=t,hand=.006); put(Lkey,(.9,-.7,2.3),6,(.6,.75,1)); put(Lmom,(.15,TY+.6,1.05),.8+2.6*g,(.35,.62,1)); put(Lrune,(.1,TY+.42,1.55),.8+1.8*g); Lmoon.data.energy=.7
    elif t<18.0:  # 7. show me
        u=t-16.02; show(boy); stones(False); g=ss(16.7,17.9,t); boy.pose(t,pos=(0,-1.12,0),lean=.22-.10*g,head=(.12-.20*g,0,.02*math.sin(t*3)),**KN,**dict(F,open=(1.0+.28*g)*blink(t,16.25,16.95),iris=.9-.14*g,look=(0,-.35+.25*g),brow=.75,bh=.35+.4*g,mouth=mth('b2',t,.85,.04+.10*g),mw=.35,smile=-.5,glow=.5+.5*g),hands=[(-.50,-.30,.52),(.50,-.25,.52)],wind=.7); e,f,s=eyecam(boy)
        setcam((.10,e[1]-1.36+.14*u,e[2]-.20),e+V(0,0,-.02),46-2*u,t=t,hand=.006); put(Lkey,(.55,e[1]-1.1,e[2]+.35),13*(1-.4*g),(.66,.80,1)); put(Lmom,(-.1,e[1]-.75,e[2]-.55),.8+15*g,(1,.66,.24)); put(Lrim,(-.8,e[1]+.9,e[2]+.5),12,(1,.14,.06))
    elif t<20.7:  # 8. a thousand years ago
        u=t-18; show(king); graveside(t); hide([*FP,*MND],False); king.pose(t,pos=(0,0,0),yaw=math.pi,lean=.02,head=(.08,0,0),hands=[(-.46,-.10,.64),(.46,-.10,.64)],wind=1.5); a=lerp(-.38,.16,u/2.7)
        setcam((math.sin(a)*4.6,-math.cos(a)*4.6+.2,.72+.10*u),(0,2.0,1.62),lerp(52,46,u/2.7),t=t); put(Lkey,(1.8,-2.6,2.3),14,(1,.72,.45))
    elif t<22.92: # 9. the king has Rowan's face
        u=t-20.7; show(king); graveside(t); k=ss(21.05,22.15,t); hx=V(-.16,-.52,1.02); king.pose(t,pos=(0,0,0),yaw=math.pi,lean=.03,head=(.30-.34*ss(21.3,22.3,t),0,0),hands=[hx,(.48,-.05,.62)],palm=[((.1,-1,.25),(0,-.15,-1)),None],curl=(.25,.3),open=blink(t,21.95)*.70,iris=.90,red=(1,1),glow=.25+.5*ss(22.0,22.35,t),brow=-1.15,bh=-.35,mouth=.02,mw=.38,smile=.65*ss(22.2,22.8,t),wind=1.2); e,f,s=eyecam(king); h=ap(king.handM[0],(0,-.055,-.10))
        for x in coins[0]: hide([x],False)
        M_=T(*(h+V(0,0,.055+.10*abs(math.sin(t*5))*(1-k))))@R(t*11*(1-k)+.9,'X')@R(.4,'Z'); coins[0][0].matrix_world=M_; coins[0][1].matrix_world=M_@T(0,0,.0075)@R(math.pi/2,'X')
        setcam(lerp(h+V(.16,.62,.16),e+f*(1.30-.10*u)+V(.14,0,-.14),k),lerp(h+V(0,0,.05),e+V(0,0,.03),k),lerp(40,47,k),t=t,hand=.006); put(Lkey,e+f*1.3-s*.9+V(0,0,.35),4,(1,.76,.50)); put(Lrim,e-f*.9+s*.7+V(0,0,.6),12,(1,.5,.2))
    elif t<24.9:  # 10. one for himself: seen from inside the grave
        u=t-22.92; show(king); graveside(t); hide([WHOLE,OLD,RT,RO,SOIL,CMN['cm_grass']],True); hide(WALL,False); [setattr(o,'matrix_world',T(-1.15,2.15,0)) for o in WALL]; d=ss(23.2,23.45,t); king.pose(t,pos=(-1.25,.80,0),yaw=math.pi,lean=.30,head=(.42,0,0),hands=[lerp((-.44,-.58,.70),(-.44,-.66,.72),d),(.46,-.05,.62)],palm=[((.1,-1,.1),(0,-.1,-1)),None],curl=(lerp(.85,.45,d),.3),open=.85,iris=.95,red=(1,1),glow=1.,brow=-.8,smile=.3,wind=1.1)
        h=ap(king.handM[0],(0,-.07,-.10)); q=max(0,t-23.35); z_=h[2]-.03-1.15*q-.55*q*q
        if t>23.3:
            for x in coins[0]: hide([x],False)
            M_=T(lerp(h[0],-1.09,ss(0,1.0,q)),lerp(h[1],2.42,ss(0,1.0,q)),z_)@R(q*7.5+.3,'X')@R(.5,'Z'); coins[0][0].matrix_world=M_; coins[0][1].matrix_world=M_@T(0,0,.0075)@R(math.pi/2,'X')
        setcam((-1.20,2.72,-.72),(-1.10,1.2,.92),62-3*u,t=t,hand=.006); put(Lkey,(-.9,2.2,1.1),9,(1,.72,.42)); put(Lrim,(-1.1,2.3,-.4),1.5,(1,.6,.3))
    elif t<27.6:  # 11. one for the woman who betrayed him
        u=t-24.9; show(king); show(mom); graveside(t); hide([*FP,*MND],False); w=t*4.2; run_=ss(25.9,26.2,t); king.pose(t,pos=(-.74,1.9-.25*ss(26,27.6,t),0),yaw=.12,lean=.04,head=(.06,-.05,0),hands=[(-.46,-.10,.64),lerp((.46,-.10,.64),(.30,-.62,1.28),ss(25.6,26.5,t))],palm=[None,((0,-1,.12),(0,-.1,-1))],open=.85,iris=.95,red=(1,1),glow=.7+.5*ss(26.6,27.3,t),brow=-.9,mouth=.02,smile=-.2,wind=1.3)
        hy=lerp(0,-.55,ss(25.6,27.6,t)); mom.pose(t,ghost=0,bundle=True,pos=(.26,-.85+hy,0),yaw=.10,lean=.10,roll=.02*math.sin(w),head=(.18-.14*ss(25.9,26.4,t),-1.0*(1-ss(25.7,26.35,t)),0),hands=[(-.24,-.44,1.12),(.27,-.40,1.00)],palm=[((1,-.1,.1),(0,1,0)),((-1,-.1,.1),(0,1,0))],curl=(.5,.5),open=1.12*blink(t,26.75),iris=.8,blue=.85,glow=.3,look=(0,-.3+.35*ss(26.3,26.7,t)),brow=1.1,bh=.7,mouth=.12+.05*math.sin(t*8),mw=.28,smile=-.5,wind=1.5)
        setcam((.04+.04*u,-3.80,1.55),(-.04,0,1.40),45-1.2*u,t=t,hand=.012); put(Lkey,(1.4,-3.0,2.1),20,(1,.78,.55)); put(Lmom,(.26,-1.4+hy,1.15),2.0,(.25,.55,1))
        if t>26.2:
            for x in coins[1]: hide([x],False)
            q=t-26.45; h=ap(king.handM[1],(0,-.06,-.10)); M_=T(h[0],h[1],h[2]-(1.2*max(0,q)**2*2.2 if q>0 else 0)+.05)@R(max(0,q)*9+1.2,'X'); coins[1][0].matrix_world=M_; coins[1][1].matrix_world=M_@T(0,0,.0075)@R(math.pi/2,'X')
    elif t<37.1:  # mother's spirit
        fa=1-ss(27.75,28.6,t)+ss(36.55,37.05,t); G=V(.06,-1.66,.13+.025*math.sin(t*1.4)); RP=V(-.40,-.42,0); tc=ss(33.9,34.6,t); near=dict(pos=G,yaw=math.pi,ghost=1.,fade=fa,wind=.35,open=.96*blink(t,29.35,33.0,35.9),iris=.9,blue=.9,glow=.75,brow=.55,bh=.25,smile=.25,mw=.36)
        show(mom); show(boy)
        arm=[(-.44,-.12,.68),lerp((.40,-.20,.74),(RP-G)[[0,1,2]]*V(-1,-1,0)+V(.0,.34,.97),tc)]; mom.pose(t,**near,head=(.10,-.03+.05*math.sin(t*.9),.04),mouth=mth('m1',t,.72)*(t<32)+mth('m2',t,.72)*(t>=32),hands=arm,palm=[None,((0,-1,.25),(0,-.3,-1)) if tc>.02 else None],curl=(.2,.08))
        sc.cycles.transparent_max_bounces=48 if .02<fa<.98 else 14; hide(mom.facial,fa>.66); bm=dict(pos=RP,lean=-.02,head=(-.05,0,0),rune=.9,wind=.35)
        if t<29.62:   # 12. she forms out of the light
            u=t-27.6; stones(True); setE(eng2,3.5); boy.pose(t,**bm,**F); setcam((.66-.10*u,1.30-.12*u,1.74),(-.03,-1.62,1.40),43-2*u,t=t,hand=.006); put(Lkey,(1.2,-.3,2.5),9,(.6,.76,1)); put(Lmom,(.25,-.95,1.9),5*(1-.8*fa),(.30,.60,1)); put(Lrim,(-1.2,.6,2.2),8,(1,.16,.08))
        elif t<31.32: # 13. you were never their king
            u=t-29.62; stones(False); hide(boy.all,True); Lmoon.data.energy=.45; e,f,s=eyecam(mom); setcam(e+f*(1.34-.10*u)-s*.16+V(0,0,-.02),e+V(0,0,-.06),45-1.5*u,t=t,hand=.005); put(Lkey,e+f*1.1+s*.6+V(0,0,.4),4.2,(.70,.84,1)); put(Lrim,e-f*.8-s*.6+V(0,0,.5),9,(.3,.6,1)); put(Lmom,e+f*.5+V(0,0,-.6),1.2,(.3,.6,1))
        elif t<33.12: # 14. then what am I
            u=t-31.32; stones(False); hide(mom.all,True); boy.pose(t,**dict(bm,head=(-.07,.02*math.sin(t*2),.03)),**dict(F,open=1.10*blink(t,31.62),brow=.95,bh=.55,mouth=mth('b3',t,.85,.05),mw=.36,smile=-.6,look=(0,.05),glow=.8)); e,f,s=eyecam(boy); setcam(e+f*(1.34-.12*u)+s*.14+V(0,0,-.05),e+V(0,0,-.03),45-1.5*u,t=t,hand=.005); put(Lkey,e+f*1.0+V(.15,0,.25),13,(.60,.78,1)); put(Lrim,e-f*.8+s*.7+V(0,0,.5),14,(1,.16,.08)); OUT['tear']=[list(map(float,ap(boy.H,(.112*q,-.236,.285)))) for q in(-1,1)]; OUT['tdir']=[float(x) for x in ap(boy.H.to_3x3().to_4x4(),(0,0,-1))]
        elif t<34.50: # 15. you are the cage
            u=t-33.12; stones(False); hide(boy.all,True); Lmoon.data.energy=.45; e,f,s=eyecam(mom); setcam(e+f*(1.62-.16*u)+s*.20+V(0,0,-.22),e+V(0,0,-.10),45-1.5*u,t=t,hand=.005); put(Lkey,e+f*1.1-s*.6+V(0,0,.4),4.6,(.70,.84,1)); put(Lrim,e-f*.8+s*.6+V(0,0,.5),9,(.3,.6,1)); put(Lmom,e+f*.5+V(0,0,-.6),1.2,(.3,.6,1))
        else:         # 15b. that holds him
            u=t-34.5; stones(False); boy.pose(t,**dict(bm,head=(-.02+.20*ss(34.6,35.2,t),0,0)),**dict(F,open=1.05+.2*ss(34.8,35.1,t),brow=.9,bh=.5,mouth=.10*ss(34.8,35.1,t)+.03,look=(0,-.4*ss(34.7,35.1,t)),glow=.8)); To=boy.torso.matrix_world; k=ss(34.45,35.3,t); z=ss(34.5,36.9,t); p=ap(To,(0,-.15,.33))
            hide([CG,HT],k<.01); hb=.75+.5*abs(math.sin((t-34.5)*4.4))**6; CG.matrix_world=To@T(0,0,.31)@Matrix.Scale(.86+.20*k,4)@T(0,0,-.31); HT.matrix_world=To@T(0,-.275,.33)@Matrix.Scale((.7+.3*k)*(1+.06*hb),4); setE(cgm,2.0*k); setE(htm,7*k*hb)
            setcam(lerp((2.10,-1.92,1.62),p+V(1.42,-.92,.16),z),lerp((-.28,-.72,1.30),p+V(.03,-.06,.10),z),lerp(50,48,z),t=t,hand=.006); put(Lkey,(1.3,-1.5,2.3),15,(.62,.80,1)); put(Lmom,p+V(.25,-.55,.35),2.0,(.3,.6,1)); put(Leye,p+V(.12,-.42,0),3.5*k*hb,(1,.06,.03)); put(Lrim,(-1.3,-.2,2.2),9,(1,.16,.08)); OUT['heart']=list(map(float,p))
    elif t<39.32: # 16. free our king
        u=t-37.1; show(boy); stones(False); up=ss(37.1,37.7,t); rr=ss(37.25,37.6,t); lord(t,1-up,jaw=.12+1.0*max(env('c3',t),.75*ss(38.5,38.7,t)),head=(-.16*rr,.08*math.sin(t*17)*rr*.4,0),flap=.15+.5*math.sin(t*4.2)*rr,roar=rr,eye=1.3); hide(army.o,False); army.pose(t,kneel=lambda d,j:1-ss(37.15+d*.006,37.7+d*.006,t),roar=t>38.15,eye=1.3); yw=math.pi*(1-.0); boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=-.03,hands=[(-.55,-.15,.72),(.55,-.15,.72)],curl=(.1,.1),feet=[(-.2,0,0),(.2,.08,0)],**F,rune=1.2,wind=2.)
        setcam((-1.25+.15*u,-4.9+.25*u,.55),(.10,4.5,4.2),61-2*u,t=t,roll=-.04,shake=.14*max(env('c3',t),ss(38.1,38.3,t)*.8)); put(Lkey,(-1.9,-3.9,2.7),60,(.55,.68,1)); put(Leye,(0,3.6,7.4),170); Lfill.data.energy=.85
    elif t<40.5:  # 17. NO!
        u=t-39.32; show(boy); stones(False); s_=mth('b4',t,1.1); k=ss(39.5,39.68,t); boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=.06+.12*k,head=(-.04-.06*k,0,.03*math.sin(t*37)*k),**dict(F,open=1.05+.22*k,iris=.86-.08*k,brow=-1.05,bh=-.1,mouth=max(.05,s_),mw=.52,smile=-.7,glow=1.),hands=[lerp((-.45,-.3,.9),(-.42,-.28,1.82),ss(39.75,40.4,t)),(.5,-.2,.7)],rune=1.6,wind=2.4); e,f,s=eyecam(boy)
        setcam(e+f*(1.52-.34*ss(0,1.1,u))+s*.20+V(0,0,-.16),e+V(0,0,-.05),lerp(49,45,u),t=t,roll=.04,shake=.06*k); put(Lkey,e+f*1.0+s*.5+V(0,0,.45),14,(.66,.80,1)); put(Lrune,e+f*.55-s*.55+V(0,0,-.3),2.0+4*k); put(Lrim,e-f*.9+s*.7+V(0,0,.5),16,(1,.14,.06))
    elif t<46.0:
        show(boy); stones(False); dn=ss(40.5,40.98,t)**1.6; HX=V(-.14,-.60,.05); slam=dict(pos=(0,-1.1,0),yaw=math.pi,hip=lerp(.78,.40,dn),lean=lerp(-.10,.66,dn),head=(lerp(-.1,.10,dn),0,0),feet=[(-.20,lerp(0,-.26,dn),0),(.20,lerp(.1,.40,dn),0)],hands=[lerp((-.42,-.25,1.85),(.14*-1,-.62,.10),dn),lerp((.55,-.1,1.0),(.50,.18,.58),dn)],palm=[((.0,-.3,-1) if dn<.6 else (0,-1,-.12),(0,-1,0) if dn<.6 else (0,-.1,-1)),None],curl=(.05,.3),rune=2.2 if t<43 else 1.6,wind=lerp(1.4,3.0,ss(41,41.2,t)*(1-ss(43,45,t))))
        boy.pose(t,**slam,**dict(F,open=.84,brow=-1.2,bh=-.3,mouth=.72,mw=.55,smile=-.8,glow=1.)); OUT['slam']=[0.05,-.48,.05]; rw=(t-SLAM-.04)*WAVE
        ds=lambda d:ss(0,.95,(t-SLAM-.04)-d/WAVE); hide(army.o,False); army.pose(t,kneel=lambda d,j:0,diss=ds,roar=True,eye=1.3)
        if t<SLAM:      # 18. the fist comes down
            u=t-40.5; lord(t,0,jaw=1.,flap=.4*math.sin(t*5),roar=1,eye=1.3); setcam((.34,1.05,.24),(.0,-.9,lerp(1.42,.62,dn)),60,t=t,roll=.05,shake=.04); put(Lkey,(.9,.5,2.0),13,(.64,.80,1)); put(Lrune,ap(boy.handM[0],(0,.0,-.07))+V(.1,.22,.05),5); Lmoon.data.energy=.9; Lfill.data.energy=.6
        elif t<43.15:   # 19. the wave goes out
            u=t-SLAM; hide([LD],False); a=ds(6.8)*.999; LD.matrix_world=T(0,6.9,-.05); LD.color=(a,1.2,0,1); LD.hide_render=a>.86; setcam((.5-.3*u,-7.6-1.9*u,5.6+2.9*u),(0,9+2.0*u,2.1),lerp(64,60,u/2),t=t,shake=.5*math.exp(-u*3.2)); put(Lrune,(0,-.3,.9),240*math.exp(-u*1.5)+30); put(Lkey,(1.7,-3.6,3.0),30,(.55,.68,1)); Lfill.data.energy=.8+2.2*math.exp(-u*1.4); Lrune.data.shadow_soft_size=.06
        else:           # 20. the last of them reaches for him and turns to ash
            u=t-43.15; hide(army.o,True); hide([LD],False); a=ss(43.5,45.8,t); LD.matrix_world=T(.10,7.6-.6*ss(43.15,44.2,t),-.05)@Matrix.Scale(.86,4)@R(.10*a,'Z')@R(-.18*a,'X'); LD.color=(.22*ss(43.2,43.6,t)+.58*a,1.3*max(0,1-1.3*a),0,1); LD.hide_render=a>.93; setcam((1.55-.10*u,-3.5+.12*u,.66+.06*u),(.0,1.6,2.35-.25*u),64-1.5*u,t=t,shake=.05*(1-ss(0,1.5,u))); put(Lkey,(1.9,-2.9,2.4),26,(.55,.72,1)); put(Lrune,(0,.6,1.7),60*(1-.65*ss(43.2,45.6,t))); Lfill.data.energy=.8
    elif t<48.72: # 21. silence and ash
        u=t-46; show(boy); stones(True); setE(eng2,1.3); up=ss(46.5,48.3,t); boy.pose(46+u*.5,pos=(0,-.9,0),yaw=math.pi,hip=lerp(.40,.80,up),lean=lerp(.58,.10,up),head=(lerp(.10,.24,up),.0,0),feet=[(-.20,lerp(-.26,-.02,up),0),(.20,lerp(.40,.05,up),0)],hands=[lerp((-.14,-.62,.10),(-.46,-.06,.62),up),lerp((.50,.18,.58),(.46,-.06,.62),up)],rune=lerp(1.,.18,ss(46,48,t)),breath=1.5,**dict(F,open=.72,brow=.7,glow=.55,mouth=.06),wind=.25)
        setcam((-1.35+.14*u,2.55+.10*u,.62+.06*u),(.10,-1.2,1.22),51,t=t,hand=.008); put(Lkey,(-1.4,1.3,2.6),15,(.58,.74,1)); put(Lrim,(1.2,-1.6,2.2),14,(.35,.55,1)); Lfill.data.energy=.45
    elif t<51.72: # 22. the other hand
        u=t-48.72; show(boy); stones(False); g=ss(49.75,50.35,t); tr=.012*math.sin(t*33)*g; boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=.10,head=(.35,0,0),**F,hands=[(-.46,-.05,.62),(.10+tr,-.56,1.20+.02*math.sin(t*2))],palm=[None,((-.05,-.25,1),(0,-1,-.12))],curl=(.3,.12+.18*g),rune=.12,rune2=g*(1+.9*math.exp(-max(0,t-50.3)*4)*(t>50.3))*(.9+.12*math.sin(t*6)),wind=.4); h=ap(boy.handM[1],(0,0,-.07)); hide([boy.hood,boy.trim,boy.head,boy.scarf,boy.tail,*boy.hair,*boy.facial],True)
        setcam(h+V(-.14+.05*u,-.80+.05*u,.42-.02*u),h,lerp(38,32,u/3),t=t,hand=.005,shake=.04*math.exp(-abs(t-50.3)*5)); put(Lkey,h+V(-.5,-.8,.5),2.4,(.6,.76,1)); put(Lrune,h+V(0,-.24,.08),.9*g,(1,.06,.03)); bg=.35; Lfill.data.energy=.15; OUT['hand2']=list(map(float,ap(boy.handM[1],(0,.05,-.07))))
    elif t<54.92: # 23. a second voice in his mouth
        u=t-51.72; show(boy); stones(False); g=ss(52.35,52.75,t); s_=mth('k1',t,.9,.02); tw=.05*math.sin(t*29)*math.exp(-((t-52.5)/.3)**2); boy.pose(t,pos=(0,-1.1,0),yaw=math.pi,lean=.04,head=(.20-.25*ss(51.8,52.6,t)+.05*ss(54.2,54.8,t),tw,-.02-.10*ss(53.2,54.6,t)+tw),**dict(F,open=1.12*blink(t,52.12),iris=.84,brow=1.0-.7*ss(53,54,t),bh=.45,mouth=s_,mw=.46,smile=-.4+1.5*ss(52.6,53.4,t),look=(0,.02),glow=.75,red=(0,g)),rune2=1.2,wind=.5); e,f,s=eyecam(boy)
        setcam(e+f*(1.46-.13*u)+V(0,0,-.05),e+V(0,0,-.035),44-1.0*u,t=t,hand=.005,shake=.03*math.exp(-abs(t-52.5)*6)); put(Lkey,e+f*1.1-s*.55+V(0,0,.35),10,(.64,.80,1)); put(Leye,e+f*.75+s*.75+V(0,0,-.15),.3+2.6*g,(1,.07,.04)); put(Lrim,e-f*.8+s*.6+V(0,0,.5),4+14*g,(1,.12,.05)); OUT['eyeR']=list(map(float,ap(boy.H,(.112,-.25,.285))))
    else:         # 24. and the king is awake
        u=t-54.92; show(boy); stones(False); k=ss(54.95,57.0,t); ey_=ss(57.15,57.4,t); md=nrm((.0,1,.56)); hide(giant.all,False); giant.pose(t,31,lerp(-27,-5.2,k),15.5+.9*u/3.3,ey_*(1+.15*math.sin(t*23)),flap=.10*math.sin(t*1.7)); boy.pose(t,pos=(0,-1.1,0),yaw=0,hip=.79,lean=.06,head=(.10-.10*ey_,0,-.04),**dict(F,open=1.0+.15*ey_,iris=.84,brow=.6,bh=.3,mouth=.05,smile=.6,glow=.8,red=(0,1)),rune=.25,rune2=1.3,wind=2.2)
        setcam((.42-.06*u,-4.45+.22*u,.66),(0,3.8,lerp(2.9,4.75,ss(0,2.3,u))),lerp(56,64,ss(0,2.6,u)),t=t,roll=.02*math.sin(u),shake=.05*k+.10*math.exp(-abs(t-57.3)*4)); put(Lkey,(-1.2,-3.5,2.0),30,(.66,.80,1)); put(Leye,(1.1,-2.6,1.5),5,(1,.07,.04)); put(Lrim,(0,14,13),300+1500*ey_,(1,.07,.03)); Lfill.data.energy=.5; setE(pit,3)
        OUT['geye']=[list(map(float,ap(giant.body.matrix_world,(q*.112,-.25,1.74)))) for q in(-1,1)]; OUT['ey']=float(ey_)
    moon.location=md*400; dt.inputs[1].default_value=md; MDN[0]=md; hide([moon],t<3.7)
    Lmoon.rotation_euler=Vector(-md*V(1,1,2.2)+V(.25,0,0)).to_track_quat('-Z','Y').to_euler(); sc.world.node_tree.nodes['BG'].inputs[1].default_value=bg
    for l in LT: l.hide_render=l.data.energy<=0
run(update,extra)
