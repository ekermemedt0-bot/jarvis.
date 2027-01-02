"""PART 1 - timeline, performance and shots. Same command line as sets.py."""
from sets import *
# ---------- timeline
TFREEZE=(32.0,42.4)
BOLTS=[(.15,1.0),(1.35,.7),(5.2,.5),(9.0,.5),(16.3,.35),(19.2,.9),(21.5,1.1),(23.6,.8),(25.9,1.2),(27.1,.9),(28.9,1.2),(30.6,.7),(43.1,.8),(47.02,1.2),(49.3,.35),(52.0,.9),(53.75,.8),(55.6,.5),(57.3,.7)]
def bolt(t): return sum(a*(math.exp(-(t-b)*7)*(1 if (t-b)%.11<.07 or t-b>.25 else .25)) for b,a in BOLTS if 0<=t-b<1.2)
STAND=dict(pos=(0,8,4),lean=.12,hands=[(-3.0,5.6,3.6),(3.0,5.6,3.6)],feet=[(-1.3,7.6,0),(1.3,8.2,0)])
def update(t):
    town=t<7.3
    hide(TOWN,not town); hide(CEM,town); hide([EY],not(t>=54.6)); hide(DEB,not(28.9<t<31.5 or 51.9<t<54)); hide([Ltoday],not(14.5<t<20)); hide(SL,town)
    el=float(keys(t,(20.69,.30),(20.7,.66))) if t<30.2 else .50 if t<42.4 else lerp(.62,.44,ss(43.5,47,t)) if t<50.95 else .36
    md=nrm((0,1,el)); moon.location=md*400; dt.inputs[1].default_value=md; MDN[0]=md; b=bolt(t); Lbolt.data.energy=b*5.5; sc.world.node_tree.nodes['BG'].inputs[1].default_value=1+b*2.2
    Lmoon.data.energy=3.0; Lfill.data.energy=.24; Lkey.data.energy=0; Lkey.data.color=(.55,.68,1) if t<53.75 else (1,.86,.80); Lrune.data.energy=0; Leye.data.energy=0; Lmom.data.energy=0; rune_=0; mv=False
    tw=t if t<TFREEZE[0] else TFREEZE[0]+(t-TFREEZE[0])*.06 if t<TFREEZE[1] else t-TFREEZE[1]+TFREEZE[0]+.62   # world clock: nearly stops
    sh=0; M=dict(STAND); M['eye']=1.
    # candles
    cout=[18.0+.10*i for i in range(len(CA))]; order=sorted(range(len(CA)),key=lambda i:CA[i][1]); cb=0
    for r_,i in enumerate(order):
        on=1-ss(cout[r_],cout[r_]+.12,t); fl=on*(.8+.3*wob(t,20+i,7)[0]); CL[i].data.energy=14*max(0,fl); hide([FL[i],CL[i]],town or on<.02)
        if not town and on>=.02: x,y,h=CA[i]; FL[i].matrix_world=T(x,y,.16+h)@R(.25*wob(t,i,5)[1],'X')@R(.25*wob(t,i,5)[0],'Y')@Matrix.Diagonal((1,1,(.85+.3*wob(t,i+40,8)[0])*max(on,.05),1))@T(-x,-y,-.16-h)
    # opened graves
    go=ss(19.2,20.6,t); setE(pit,7*ss(19.2,20.2,t)*(.85+.3*wob(t,77,4)[0])*(1-.55*ss(32,33,t)))
    if not town:
        for i,(x,y) in enumerate(PITS): k=ss(19.1+.09*i,20.3+.09*i,t); jit=.03*wob(t,i+60,14)*ss(18.5,19,t)*(1-k); sg=1 if x>0 else -1; SL[i].matrix_world=T(x+sg*.95*k+jit[0],y+.12*k,.47-.12*k+.25*math.sin(math.pi*k)+abs(jit[1]))@R(sg*.42*k,'Y')@R(sg*.15*k,'Z')
    # tombstone state
    ck=ss(51.9,52.9,t); rise=ss(51.9,52.7,t); up_=-1.7+1.72*rise
    FACE=T(0,TY,.16)@R(math.pi,'Z')  # local -Y face -> world +Y
    hl=FACE@T(-.62*ck,-.0,-.05*ck)@T(-.5,0,0)@R(-.62*ck,'Y')@T(.5,0,0); hr=FACE@T(.62*ck,0,-.05*ck)@T(.5,0,0)@R(.62*ck,'Y')@T(-.5,0,0)
    HL.matrix_world=hl; HR.matrix_world=hr; WHOLE.matrix_world=FACE; hide([WHOLE],town or t>=51.95); hide([HL,HR],town or t<51.95); BASE.matrix_world=T(0,TY,0); OLD.matrix_world=FACE@T(0,.0,up_); hide([OLD,RO]+[x[0] for x in MT],town or t<51.5)
    ty=ss(14.75,15.35,t)
    for o,x,z,m in TX: o.matrix_world=(hl if x<0 else hr)@T(0,-.131,z)
    setE(red,(5.5*ty*(1+.3*math.sin(t*7)) + 22*math.exp(-((t-15.05)/.12)**2))*(1-.5*ck)); hide([o for o,_ in TD],town or t<14.7)
    RT.matrix_world=(hl)@T(0,-.13,1.43); hide([RT],town or ck>.0)
    for o,z in MT: o.matrix_world=FACE@T(0,-.103,up_+z)
    RO.matrix_world=FACE@T(0,-.103,up_+1.30); g=ss(52.5,53.0,t); setE(eng2,2.6*g+.2); Lmom.location=(0,TY+.75,1.1); Lmom.data.energy=16*g
    GR.matrix_world=FACE@T(0,-.1405,0); wx=keys(t,(13.25,-.1),(13.2,-.50),(14.55,.80)); WP.inputs[1].default_value=-9 if t<13.25 else wx; WP.inputs[2].default_value=-8.9 if t<13.25 else wx+.12; hide([GR],town or t>14.6)
    Ltoday.location=(0,TY+.45,.55); Ltoday.data.energy=9*ty
    # debris
    t0=28.95 if t<40 else 51.95; org=V(0,1.1,.1) if t<40 else V(0,TY+.1,.7)
    for (v,s_),o in zip(DV,DEB):
        d=max(0,t-t0); k=.9 if t<40 else .55; p=org+v*k*d+V(0,0,-4.9*d*d); p[2]=max(.05,p[2]); o.matrix_world=T(*p)@R(s_*d if p[2]>.06 else s_,'X')@R(s_*.7*min(d,.8),'Z')
    # ------------------------------------------------------------------ shots
    F=dict(open=.85,brow=.2)
    def walk(y0,spd,tt,x=0):
        ph=tt*spd*3.6; f=lambda p:(max(0,math.sin(p))*.11, -math.cos(p)*.27)
        a,b_=f(ph),f(ph+math.pi); sg=lambda p:p
        return dict(pos=(x,y0-spd*tt,0),hip=.785+.018*math.cos(2*ph),lean=.07,roll=.02*math.sin(ph),feet=[(-.14,a[1],a[0]),(.14,b_[1],b_[0])],hands=[(-.47,-.06-.16*math.sin(ph+1.2),.64),(.47,-.06+.16*math.sin(ph+1.2),.64)])
    if t<7.3: Lfill.data.energy=lerp(.85,.30,ss(2.6,4.4,t))
    if t<7.3:   # 1. flight over the town -> the boy
        sf=52.3; mv=t<3.3
        M=dict(pos=(-7+5*t,66,31+1.5*math.sin(t*2)),yaw=.5,lean=.9,hands=[(-9+5*t,61,26),(-4+5*t,61,26)],feet=[(-8+5*t,70,26),(-6+5*t,70,26)],fold=.0,flap=.55*math.sin(t*5.5),eye=1)
        boy.pose(t,**walk(sf+.55*7.3,.55,t),head=(.30-.36*ss(5.6,6.7,t),0,0),**F)
        by=sf+.55*(7.3-t); u=t
        p=[(0,V(0,-16,24)),(1.5,V(.4,-4,19.5)),(3.0,V(-.7,18,7.5)),(4.3,V(.5,36,2.6)),(5.6,V(-.35,49.0,1.5)),(7.3,V(.12,50.35,1.52))]
        P=resample([q for _,q in p],140); ts=np.interp(np.linspace(0,1,140),np.linspace(0,1,len(p)),[a for a,_ in p]); pos=V(*[np.interp(u,ts,P[:,k]) for k in range(3)])
        tg=keys(u,(0,V(0,80,35)),(1.4,V(0,80,31)),(3.2,V(0,62,6)),(4.9,V(0,58,3.0)),(6.2,V(0,by,1.56)),(7.3,V(0,by,1.60)))
        setcam(pos,tg,keys(u,(0,50),(3,62),(5.5,48),(7.3,40)),roll=.16*math.sin(u*1.5)*(1-ss(3.5,5,u)),t=t); Lkey.location=(.9,pos[1]-.3,2.3); Lkey.data.energy=55*ss(4.6,6,t)
    elif t<10.8:  # 2. walking the cemetery path
        u=t-7.3; boy.pose(t,**walk(8.2,.95,u),head=(.02,.35*math.sin(u*1.3),0),**dict(F,open=.95,bh=.2)); by=8.2-.95*u
        setcam((-1.0+.35*u,by-3.5+.22*u,.55+.18*u),(.1,by,1.25),50-1.5*u,t=t,hand=.02); Lkey.location=(-1.5,by-2,2.5); Lkey.data.energy=14
    elif t<13.15: # 3. over the shoulder: the black stone
        u=t-10.8; y=.55-1.2*ss(0,1.5,u); w_=walk(.55,.8,min(u,1.5)); k=ss(1.0,1.5,u); w_.update(pos=(-.28,y,0)); 
        rh=lerp(w_['hands'][0],(.28,-.60,1.10),ss(1.45,2.3,u)); w_['hands']=[rh,w_['hands'][1]]; w_['feet']=[lerp(a,c,k) for a,c in zip(w_['feet'],[(-.15,0,0),(.15,.1,0)])]; w_['lean']=.07+.12*ss(1.3,2.2,u)
        boy.pose(t,head=(.15,0,0),curl=(.1,.4),**w_,**F)
        setcam((1.42-.10*u,y+2.0-.25*u,2.05-.08*u),(-.02,TY+.3,1.14),54-2*u,t=t,hand=.02); Lkey.location=(1.3,-.6,2.3); Lkey.data.energy=12
    elif t<15.9:  # 4. the name... TODAY
        u=t-13.15; wxp=-max(-.31,float(keys(t,(13.2,-.50),(14.55,.80))))  # world x of hand (stone faces +Y => mirrored)
        bx=lerp(.25,0,ss(13.25,14.5,t)); boy.pose(t,pos=(bx,-.78,-.50),armk=1.32,lean=.22,head=(.2,0,0),hands=[(wxp-bx,-.47,1.53+.10*math.sin(t*9)),(.47,-.05,.62)],palm=[((.15,-.25,1),(0,-1,0)),None],curl=(.05,.4),feet=[(-.15,0,0),(.15,.1,0)],capefloor=0,**F)
        hide(boy.all,True); hide([*boy.ua,*boy.la,*boy.cf,*boy.palm,*boy.fing[0],*boy.fing[1]],t>14.75); k=ss(14.5,15.2,t)
        setcam((.10-.1*u,lerp(-.08,-.30,ss(0,2.7,u)),lerp(1.15,.95,k)),(0,TY,lerp(1.05,.86,k)),lerp(56,59,k),shake=.03*math.exp(-((t-15.1)/.18)**2),t=t); Lkey.location=(.7,-.9,2.1); Lkey.data.energy=13*(1-.6*k)
    elif t<18.0:  # 5. terror
        u=t-15.9; k=ss(.25,.6,u); boy.pose(t,pos=(0,-.95,0),lean=.10-.10*k,head=(.22-.16*k,0,.03*math.sin(t*23)*k*.25),breath=1+2.5*k,open=.8+.48*k,iris=1-.42*k,look=(0,-.5+.35*k),brow=.35+1.0*k,bh=.2+.9*k,mouth=.34*k+.05*math.sin(t*9)*k,mw=.35,smile=-.6)
        setcam((.10-.03*u,TY+.03,1.40),(0,-.95,1.68),lerp(56,42,ss(0,2.1,u)),t=t,shake=.004*k); Lkey.location=(-.7,TY+.1,2.2); Lkey.data.energy=7; Ltoday.location=(0,-1.75,.9); Ltoday.data.energy=7
    elif t<20.7:  # 6. candles die, graves open
        u=t-18; sh=.10*ss(.7,1.1,u); boy.pose(t,pos=(0,-.95,0),yaw=keys(t,(18.5,0),(19.4,.9)),hip=.76,lean=.12,head=(.05,.3*math.sin(u*2.4),0),feet=[(-.24,0,0),(.24,.05,0)],hands=[(-.55,-.22,.78),(.55,-.22,.78)],open=1.25,iris=.65,brow=1,bh=.8,mouth=.3)
        setcam((lerp(-2.0,-2.9,u/2.7),-4.1+.1*u,1.5+.42*u),(1.45,2.2,.80),62,shake=sh*.6,t=t); Lfill.data.energy=.42; Ltoday.data.energy=.5; Lkey.location=(-2.6,-2.6,2.6); Lkey.data.energy=14
    elif t<25.8:  # 7. the shadow rises behind him
        u=t-20.7; mv=True; k=ss(20.6,23.2,t); sp=ss(21.9,23.6,t); tn=ss(24.7,25.6,t)
        M.update(pos=(0,7.2,-5.6+9.6*k),lean=.45-.22*k,head=(.05+.25*ss(22.8,24,t),.10*math.sin(t*1.1),0),jaw=.10*sp+.55*env('c1',t),fold=1-sp,flap=-.1+.10*math.sin(t*2.1),hands=[(lerp(-1.2,-3.1,sp),5.6,lerp(-1,3.9,k)),(lerp(1.2,3.1,sp),5.6,lerp(-1,3.9,k))],feet=[(-1.4,6.8,-.1),(1.4,7.6,-.1)],eye=ss(21.3,21.7,t),claw=.55)
        boy.pose(t,pos=(0,-.95,0),yaw=.0+2.5*tn,lean=.05,head=(.04-.05*tn,.55*ss(24.1,24.8,t)*(1-tn),0),breath=3,hands=[(-.5,-.2,.74),(.5,-.2,.74)],feet=[(-.18,0,0),(.18,.05,0)],open=1.3,iris=.55,look=(.0+.8*ss(22.5,23,t),.0),brow=1.1,bh=1,mouth=.16+.04*math.sin(t*9),mw=.3)
        setcam((.62-.07*u,-3.35-.22*u,1.28-.10*u),(float(keys(t,(21,.20),(23.3,.0))),0,keys(t,(20.7,1.6),(22.7,3.05),(25.8,3.5))),keys(t,(20.7,46),(23.5,66),(25.8,70)),shake=.05*math.exp(-((t-21.5)/.5)**2)+.02,t=t); Lkey.location=(.5,-3.2,2.1); Lkey.data.energy=34; Leye.location=(0,4.6,7.6); Leye.data.energy=160*M['eye']; Lfill.data.energy=.75
    elif t<28.3:  # 8. roar + lunge at camera
        u=t-25.8; mv=True; l=ss(27.1,28.25,t); rr=ss(25.9,26.3,t)*(1-.35*ss(27.4,28,t))
        M.update(pos=(0,7.2-3.2*l,4-.9*l),lean=.15-.3*ss(25.9,26.4,t)+.8*l,head=(-.35*rr+.25*l,.1*math.sin(t*19)*rr*.4,.05*math.sin(t*23)*rr),jaw=1.15*rr,fold=.0,flap=.15+.55*math.sin(t*4.4),hands=[keys(t,(26.3,(-3.2,5.4,4.5)),(27.2,(-2.9,6.2,8.6)),(28.2,(-.25,-.1,2.6))),(3.3,4.8-2*l,4.2)],feet=[(-1.5,5.6-2*l,0),(1.4,8,0)],claw=.5,reach=[None if l<.05 else (.15,-1,-.35),None])
        boy.pose(t,pos=(0,-.95,0),yaw=math.pi,**F); hide(boy.all,True)
        setcam((.25,-1.35-.25*l,1.25),(0,5,lerp(5.6,4.4,l)),66+6*l,roll=.10*l,shake=.16*rr,t=t); Leye.location=(0,3.9-2.5*l,7.3-2*l); Leye.data.energy=200; Lfill.data.energy=.95
    elif t<30.2:  # 9. slam, the boy is thrown back (side)
        u=t-28.3; mv=True; s_=ss(28.35,28.95,t); j=ss(28.55,29.35,t); 
        M.update(pos=(0,5.2,3.0),lean=.95,head=(.15,0,0),jaw=.75,fold=.25,hands=[keys(t,(28.3,(-.6,1.9,4.4)),(28.95,(0,1.3,.35)),(30.2,(0,1.2,.35))),(2.2,2.6,2.2)],feet=[(-1.5,5.2,0),(1.5,7.5,0)],reach=[(0,-.9,-.5+.1*s_),None],claw=.45)
        by=-.1-1.0*j; hz=.45*math.sin(math.pi*min(1,j*1.02)); f=ss(.35,1,j)
        boy.pose(t,pos=(0,by,hz*.9),yaw=math.pi,hip=lerp(.8,.17,f),lean=lerp(.05,-.72,ss(0,.8,j)),head=(.3*j,0,0),hands=[lerp((-.5,-.5,1.2),(-.42,-.55,.85),j),lerp((.5,-.5,1.2),(.52,.50,.05),f)],feet=[lerp((-.16,0,0),(-.17,-.78,.0),j),lerp((.16,0,0),(.2,-.62,.04),j)],curl=(.1,.1),open=1.3,iris=.6,brow=1,bh=1,mouth=.9*(1-.4*j),wind=2)
        setcam((-2.3,-4.7-.1*u,.85),(.05,.3,1.75),64,roll=-.05,shake=.35*math.exp(-max(0,t-28.95)*3.2)*(t>28.95)+.02,t=t); Leye.location=(-.3,1.9,4.9); Leye.data.energy=120; Lfill.data.energy=.9; Lkey.location=(-1.7,-3.9,2.6); Lkey.data.energy=60
    elif t<51.95 and True:
        mv=True; rise_=ss(43.9,45.7,t); rune_=ss(31.55,32.15,t)*(1+.9*math.exp(-max(0,t-32.05)*4)*(t>32.05))*(.9+.12*math.sin(t*6)); bl=ss(40.0,40.7,t); 
        bp=dict(pos=(0,-1.1+.0*rise_,0),yaw=math.pi,hip=lerp(.17,.80,rise_),lean=lerp(-.60,-.0,rise_)+.35*math.sin(math.pi*rise_),head=(lerp(.28,.0,rise_),0,0),hands=[lerp((-.30,-.58,.92),(-.50,-.22,.66),ss(44.6,45.8,t)),lerp((.52,.50,.05),(.47,-.05,.62),rise_)],feet=[lerp((-.17,-.78,0),(-.16,0,0),rise_),lerp((.2,-.62,.0),(.16,-.1,0),rise_)],palm=[((.05,-.25,1),(0,-1,-.12)) if t<44.8 else None,None],curl=(.12,.15),rune=rune_,blue=bl,glow=bl*(1-.55*ss(45,48,t)),open=1.2,iris=.7,brow=.9,bh=.8,mouth=.25,wind=.4)
        # the creature, frozen mid-strike -> recoils -> kneels
        q=ss(42.5,43.5,t); kn=ss(44.9,47.02,t); dp=47.02
        H0=(-.12,.75,1.85); 
        M.update(pos=lerp(lerp((0,4.6,3.2),(0,6.6,4.1),q),(0,6.3,1.95),kn),lean=lerp(lerp(.85,.0,q),.62,kn),head=(lerp(lerp(.1,-.15,q),.42,kn),0,0),jaw=lerp(.85,.05,q)+.5*max(env('c2',t),env('c2b',t)),fold=lerp(.1,.72,kn),flap=.25*(1-kn),
          hands=[lerp(lerp(keys(t,(30.2,(-.5,1.9,4.2)),(31.9,H0)),(-2.9,4.8,4.6),q),(-1.35,3.35,.35),kn),lerp(lerp((2.3,2.8,2.8),(2.9,5,4.6),q),(1.25,4.6,2.1),kn)],
          feet=[(-1.3,lerp(5.0,7.9,kn),0),(1.25,lerp(7.2,4.9,kn),0)],reach=[lerp((.0,-1,-.45),(0,-.75,-.65),kn),None],claw=.45,eye=1-.35*kn)
        boyt=t if not(TFREEZE[0]<t<TFREEZE[1]) else t
        mt=tw; Leye.location=(0,2.6,5.0); Leye.data.energy=110; Lfill.data.energy=.8; rl=boy
        if t<32.0:   # 10a. over the boy, claw descending
            u=t-30.2; boy.pose(t,**dict(bp,breath=4,hands=[lerp((-.42,-.5,.72),bp['hands'][0],ss(30.5,31.3,t)),bp['hands'][1]]))
            setcam((.95-.12*u,-3.0+.22*u,.62),(-.38,1.2,lerp(1.9,1.75,u/1.8)),62-3*u,shake=.05,t=t); Lkey.location=(1.7,-3.0,2.3); Lkey.data.energy=42
        elif t<35.0: # 10b. the symbol ignites
            u=t-32; boy.pose(32+u*.25,**bp); h=ap(boy.handM[0],(0,0,-.07)); setcam(h+V(.14-.07*u,-.80+.08*u,.50-.03*u),h+V(.0,.0,.0),lerp(36,31,u/3),shake=.05*math.exp(-u*3),t=t)
        elif t<39.0: # 11. frozen world, orbit
            u=t-35; boy.pose(33+u*.25,**dict(bp,look=(.5*math.sin(u*1.6),.6),mouth=.12,brow=.8)); a=lerp(1.25,.42,ss(-.3,4.3,u)); rr=4.1-.1*u; setcam((math.sin(a)*rr,-.6-math.cos(a)*rr,.95+.10*u),(0,-.85,1.28),60,t=t); Lkey.location=(math.sin(a)*2.6+.8,-.6-math.cos(a)*2.9,2.7); Lkey.data.energy=46
        elif t<42.4: # 12. eyes turn electric
            u=t-39; boy.pose(34+u*.25,**dict(bp,open=.95+.3*bl,iris=.72+.32*bl,look=(0,.25),brow=.8-1.1*bl,bh=.5,mouth=.06+.05*bl,head=(.30,0,0)),); e=ap(boy.H,(0,-.24,.265)); f=ap(boy.H.to_3x3().to_4x4(),(0,-1,0)); setcam(e+f*(.98-.13*u)+V(.05,0,-.02),e+V(0,0,-.012),lerp(58,53,ss(0,3.4,u)),t=t,hand=.004); Lkey.location=e+f*.9+V(-.7,0,.5); Lkey.data.energy=3*(1-.4*bl); mv=False; Leye.data.energy=12
        elif t<50.95: # 13/14. recoil and kneel
            boy.pose(t,**dict(bp,wind=1)); u=t-42.4; k=ss(42.4,47,t); k2=ss(47.3,51,t)
            setcam(lerp(lerp((1.25,-3.7,.75),(.85,-4.0,1.25),k),(.55,-2.75,1.75),k2),lerp(lerp((0,2,3.0),(0,2.5,2.75),k),(0,3.0,2.75),k2),lerp(68,lerp(62,50,k2),k),shake=.28*math.exp(-max(0,t-47.02)*3.5)*(t>47.02)+.02,t=t); hide([WHOLE,HL,HR,BASE,RT,*[x[0] for x in TX]],True)
            Lkey.location=(1.7,-3.3,2.8); Lkey.data.energy=40; Leye.location=(0,3.2,lerp(5,3.4,kn)); Leye.data.energy=70
        else:       # 15. confused
            u=t-50.95; boy.pose(t,**dict(bp,hands=None,palm=None,head=(.0,.12+.38*ss(51.4,51.9,t),.10*ss(51,51.3,t)),open=1.05,iris=.85,look=(.25*math.sin(u*7),.1),brow=.75,bh=.5,mouth=.10,mw=.25,glow=.35)); setcam((.28,.35-.1*u,1.58),(0,-1.1,1.69),44-2*u,t=t); Lkey.location=(.9,.3,2.3); Lkey.data.energy=8; mv=False; Leye.data.energy=14
        if 30.2<=t<50.95:
            h=ap(boy.handM[0],(0,.0,-.07)); Lrune.location=h+V(0,-.16,.02); Lrune.data.energy=rune_*9
            if 32<=t<35: Lrune.location=h+V(.0,-.22,.08); Lrune.data.energy=rune_*.5; Lkey.location=h+V(.5,-.8,.5); Lkey.data.energy=2.2
            if t>=39 and t<42.4: Lrune.location=e+f*.35+V(0,0,-.35); Lrune.data.energy=.35+.6*bl
    elif t<53.75: # 16. the stone splits: mother's name
        u=t-51.95; boy.pose(t,pos=(0,0,0),**F); hide(boy.all,True); setcam((.12,lerp(.55,-.25,ss(.5,1.8,u)),1.25),(0,TY,lerp(1.0,1.02,u)),lerp(54,46,ss(.4,1.8,u)),shake=.10*math.exp(-u*2.2),t=t); Lkey.location=(.9,-.5,2.2); Lkey.data.energy=9; Lmoon.data.energy=.9
    else:         # 17/18. MOTHER?! -> push into the eye, the darkness looks back
        u=t-53.75; s_=env('b1',t); k=ss(53.72,53.95,t); af=ss(54.9,55.5,t); z=ss(54.9,58.3,t)
        boy.pose(t,pos=(0,-1.1,0),lean=.12*k,head=(-.06*k+.04*af,0,.02*math.sin(t*31)*k*(1-.6*af)),breath=3,open=1.25+.1*k,iris=.78-.1*af,look=(0,-.05),brow=1.25,bh=.9,mouth=max(.16,min(1,1.25*s_)) if t<55.2 else .2+.05*math.sin(t*8),mw=.55-.2*af,smile=-.6,blue=1,glow=.55+.45*af,wind=.7)
        e=ap(boy.H,(0,-.24,.27)); tgt=lerp(e+V(0,0,-.06),ap(boy.H,(.112,-.24,.28)),ss(56.9,58.3,t)); d=lerp(1.75,.62,ss(54.9,56.1,t)*.35+.65*ss(56.3,58.3,t)); setcam((lerp(.12,tgt[0],z),e[1]-d,lerp(e[2]-.10,tgt[2],z)),tgt+V(0,0,lerp(.10,0,z)),lerp(50,lerp(46,25,ss(56.5,58.25,t)),af),shake=.03*k*(1-af),t=t,hand=.006)
        Lkey.location=(-.55,-2.75,1.72); Lkey.data.energy=17*(1-.40*af); Lrune.location=(0,TY+.5,1.1); Lrune.data.energy=2.5; eyes(t-55.0); Lmoon.data.energy=3.0*(1-.6*af); Lfill.data.energy=.2; hide([WHOLE,HL,HR,BASE,OLD,RO,*[x[0] for x in TX],*[x[0] for x in MT]],True); setE(pit,2)
        sc.world.node_tree.nodes['BG'].inputs[1].default_value=(1-.93*af)*(1+b*1.5)
    SHOWB=not((13.15<=t<15.9) or 25.8<=t<28.3 or 51.95<=t<53.75)
    if SHOWB: hide([o for o in boy.all if o not in(boy.rune,boy.rune2)],False)
    elif 13.15<=t<14.75: hide([boy.ua[0],boy.la[0],boy.cf[0],boy.palm[0],*boy.fing[0]],False)
    if 32<=t<35: hide([boy.hood,boy.trim,boy.head,boy.scarf,boy.tail,*boy.hair,*boy.facial],True)   # camera sits where the head is
    if A.nohair: hide([*boy.hair,boy.hood,boy.trim],True)
    hide(mon.all,not mv)
    if mv: mon.pose(tw,**M)
    setM=moonm.node_tree.nodes['E'].inputs[1]; setM.default_value=1.0*(1-ss(54.9,55.5,t))
    if 15.9<=t<20.7 or 20.7<=t<51.0: hide([WHOLE,HL,HR,BASE,GR,RT,*[x[0] for x in TX]],True)
    if t>=54.9: hide([moon],t>=55.5)
    for l in(Lkey,Lrune,Leye,Lmom): l.hide_render=l.data.energy<=0
run(update)
