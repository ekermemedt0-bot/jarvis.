"""The boy (blocky hero) and the Shadow (winged creature). Both are posed procedurally every frame."""
from kit import *
import random
def hide(os,h):
    for o in os:
        if o.hide_render!=h: o.hide_render=h
RUNE=[[(math.cos(a)*.5,math.sin(a)*.5) for a in np.linspace(0,2*math.pi,49)],
      [(-.3,-.2),(-.34,.2),(-.14,.0),(0,.34),(.14,.0),(.34,.2),(.3,-.2),(-.3,-.2)],[(0,.5),(0,.68)],[(0,-.5),(0,-.68)],[(.5,0),(.68,0)],[(-.5,0),(-.68,0)],
      [(0,-.14),(.06,-.06),(0,.04),(-.06,-.06),(0,-.14)]]
def rune(name,size,w,m):
    b=Builder()
    for p in RUNE:
        v,f=tube([(x*size,0,z*size) for x,z in p],[w]*len(p),6); b.add(m,[Vector(q) for q in v],f)
    return b.build(name)[0]

class Boy:
    def __init__(s):
        cloth=mat('cloth',(.018,.02,.028),(.008,.009,.014),.75,30,.25); s.cape_m=mat('cape',(.016,.016,.022),(.007,.007,.012),.6,18,.3)
        skin=mat('skin',(.72,.47,.36),(.66,.41,.31),.42,5); pants=mat('pants',(.035,.035,.05),(.02,.02,.03),.8,25,.2); boot=mat('boot',(.05,.028,.018),(.025,.014,.01),.45,12,.3)
        lea=mat('leather',(.12,.055,.025),(.06,.028,.014),.5,14,.3); gold=mat('brass',(.6,.38,.12),rough=.3,metal=1)
        hood=mat('hoodm',(.030,.030,.038),(.016,.016,.022),.92,26,.45); trim=mat('trim',(.13,.125,.15),(.08,.075,.095),.8,30,.3); hair=mat('hair',(.012,.014,.024),rough=.58); wh=mat('hairw',(.6,.66,.75),rough=.35); scarf=mat('scarf',(.2,.012,.016),(.11,.006,.01),.8,22,.3)
        s.torso=rbox('torso',(.60,.34,.64),cloth,.07,(0,0,.31)); s.belt=rbox('belt',(.63,.37,.075),lea,.02,(0,0,.05)); s.buck=rbox('buckle',(.10,.03,.10),gold,.012,(0,-.195,.05))
        s.strap=rbox('strap',(.07,.03,.76),lea,.01); s.scarf=rbox('scarf',(.47,.42,.13),scarf,.055,(0,-.01,.66)); s.tail=rbox('sctail',(.11,.035,.30),scarf,.015,(0,0,-.15))
        s.head=rbox('head',(.50,.46,.50),skin,.085,(0,0,.27),5)
        # hood: superellipsoid shell with a face opening
        nu,nv=56,22; v=[]; rx,ry,rz,ex=.365,.365,.365,2.9
        for j in range(nv):
            a=lerp(math.radians(50),math.pi,j/(nv-1))
            for i in range(nu):
                p=2*math.pi*i/nu; d=V(math.sin(a)*math.cos(p),-math.cos(a),math.sin(a)*math.sin(p))
                r=(abs(d[0]/rx)**ex+abs(d[1]/ry)**ex+abs(d[2]/rz)**ex)**(-1/ex); q=d*r
                up=max(0,d[2]); q[1]-=(.10*up+.035)*(1-j/nv)**2; q[2]+=.085*up**2*max(0,1-abs(q[0])/.30)*(1-.35*j/nv); q[1]+=.13*max(0,d[1])**3*(.6+up); q[2]-=.05*max(0,d[1])**3
                q*=1+.012*math.sin(p*9+j*.7)*(j/nv)*(1-j/nv)*3; v.append(q+V(0,.01,.285))
        f=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]
        rim=[v[i]+V(0,-.012,0) for i in range(nu)]+[v[0]+V(0,-.012,0)]; s.trim=obj('trim',*tube(rim,[.020]*(nu+1),8),trim); s.hood=obj('hood',v,f,hood); so=s.hood.modifiers.new('s','SOLIDIFY'); so.thickness=.04; so.offset=1
        # hair
        random.seed(4); B=Builder()
        for i,x in enumerate(np.linspace(-.205,.205,8)):
            L=.055+.028*((i*5)%3)+(.17 if i in(0,7) else 0); k=(-.02-.05*(i%2))*(1 if x<0 else -1)
            P=resample([(x*.95,-.17,.53),(x*1.02,-.262,.49),(x+k*.5,-.272,.47-L*.5),(x+k*1.3,-.262,.47-L)],8)
            vv,ff=tube_v(P,[.045,.05,.05,.045,.036,.026,.014,.002],8,.45,ref=(0,1,0)),tube_f(8,8); B.add(wh if i==5 else hair,[Vector(q) for q in vv],ff)
        B.box(hair,(0,.02,.5),(.47,.42,.09)); s.hair=B.build('hair'); [o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)) for o in s.hair]
        # face
        s.sclera=mat('sclera',(.86,.88,.92),rough=.25); s.sclera.node_tree.nodes[s.sclera['b']].inputs['Emission Color'].default_value=(.8,.87,1,1)
        s.iris=[s.iris_mat(),s.iris_mat()]; s.pup=mat('pupil',(.004,.004,.008),rough=.15); s.hl=emat('hl',(1,1,1),1.6); dark=mat('lash',(.01,.008,.012),rough=.5)
        inn=mat('mouthin',(.09,.008,.012),rough=.5); teeth=mat('teeth',(.8,.78,.74),rough=.3); ton=mat('tongue',(.5,.1,.1),rough=.4); nose=mat('nose',(.42,.22,.16),rough=.6)
        n=40; s.n=n; fan=[tuple(range(n))]; z=[(0,0,0)]*n; s.eyes=[]
        for e in(-1,1):
            s.eyes.append(dict(s=e,sc=obj('sc',z,fan,s.sclera),ir=obj('ir',z,fan,s.iris[e>0]),pu=obj('pu',z,fan,s.pup),h1=obj('h1',z,fan,s.hl),h2=obj('h2',z,fan,s.hl),
              la=obj('la',[(0,0,0)]*(14*6+2),tube_f(14,6),dark),lo=obj('lo',[(0,0,0)]*(14*6+2),tube_f(14,6),nose),br=obj('br',[(0,0,0)]*(10*6+2),tube_f(10,6),hair)))
        s.mo=obj('mo',z,fan,inn); s.te=obj('te',z,fan,teeth); s.to=obj('to',z,fan,ton); s.li=obj('li',[(0,0,0)]*(n+1)*6+[(0,0,0)]*2,tube_f(n+1,6),nose)
        s.no=obj('no',*tube([(.0,-.229,.235),(.012,-.243,.222),(-.006,-.234,.214)],[.003,.006,.003],6),nose)
        s.facial=[s.mo,s.te,s.to,s.li,s.no]+[x[k] for x in s.eyes for k in('sc','ir','pu','h1','h2','la','lo','br')]
        # limbs
        s.ua=[rbox('ua',(.205,.215,.37),cloth,.05,(0,0,-.155)) for _ in'LR']; s.la=[rbox('fa',(.19,.20,.33),cloth,.045,(0,0,-.135)) for _ in'LR']; s.cf=[rbox('cuff',(.208,.218,.07),lea,.02,(0,0,-.27)) for _ in'LR']
        s.palm=[rbox('palm',(.155,.085,.15),skin,.03,(0,0,-.065)) for _ in'LR']
        s.fing=[[rbox('fi',(.034,.05,.105 if i<4 else .09),skin,.015,(0,0,-.045)) for i in range(5)] for _ in'LR']
        s.th=[rbox('th',(.25,.27,.45),pants,.05,(0,0,-.19)) for _ in'LR']; s.sh=[rbox('sh',(.235,.25,.40),pants,.045,(0,0,-.16)) for _ in'LR']; s.bo=[rbox('bo',(.265,.40,.20),boot,.05,(0,-.05,-.31)) for _ in'LR']
        s.ba=[rbox('ba',(.262,.275,.06),lea,.02,(0,0,-.18)) for _ in'LR']
        # cape
        s.cu,s.cv=46,20; s.cape=obj('cape',[(0,0,0)]*(s.cu*s.cv),[(j*s.cu+i,j*s.cu+i+1,(j+1)*s.cu+i+1,(j+1)*s.cu+i) for j in range(s.cv-1) for i in range(s.cu-1)],s.cape_m)
        s.cape.modifiers.new('s','SOLIDIFY').thickness=.018
        s.rm=emat('runeB',(.08,.45,1),0); s.rune=rune('rune',.084,.0036,s.rm); s.rm2=emat('runeR',(1,.05,.02),0); s.rune2=rune('rune2',.084,.0036,s.rm2)
        s.all=[s.torso,s.belt,s.buck,s.strap,s.scarf,s.tail,s.head,s.hood,s.trim,*s.hair,*s.facial,*s.ua,*s.la,*s.cf,*s.palm,*s.fing[0],*s.fing[1],*s.th,*s.sh,*s.bo,*s.ba,s.cape,s.rune,s.rune2]
    def iris_mat(s):
        # vertical anime gradient (dark top, luminous bottom) driven by generated coords
        m=emat('iris',(1,1,1),1); N=m.node_tree.nodes; L=m.node_tree.links; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeMapRange')
        r.inputs[1].default_value=.15; r.inputs[2].default_value=.95; r.inputs[3].default_value=1.9; r.inputs[4].default_value=.22
        st=N.new('ShaderNodeMath'); st.operation='MULTIPLY'; st.name='S'; L.new(tc.outputs['Generated'],sp.inputs[0]); L.new(sp.outputs[2],r.inputs[0]); L.new(r.outputs[0],st.inputs[0]); L.new(st.outputs[0],N['E'].inputs[1])
        return m
    def face(s,H,t,open=1.,iris=1.,look=(0,0),brow=0.,bh=0.,mouth=0.,mw=.5,smile=-.3,blue=0.,glow=0.,red=(0,0)):
        y=-.2315; n=s.n; th=np.arange(n)*2*np.pi/n; W=lambda P:[H@Vector(p) for p in P]
        for e in s.eyes:
            sg=e['s']; cx=.112*sg; cz=.285; ew=.062; eh=.078*open
            c,sn=np.cos(th),np.sin(th); X=np.sign(c)*abs(c)**.75*ew; Z=np.sign(sn)*abs(sn)**.85*np.where(sn>0,eh,.062*min(1.1,.35+.65*open))
            upd(e['sc'],W([(cx+a,y-.002,cz+b) for a,b in zip(X,Z)]))
            def clip(r,ox,oz,d,rz=1.):
                P=[]
                for a in th:
                    px,pz=ox+math.cos(a)*r,oz+math.sin(a)*r*rz; q=abs(px)/ew; q=min(.995,q)
                    lim=(1-q**(2/.75))**(.85/2); pz=min(pz,eh*lim); pz=max(pz,-.062*min(1.1,.35+.65*open)*lim); P.append((cx+math.copysign(min(abs(px),ew*.985),px),y-d,cz+pz))
                return W(P)
            ix,iz=look[0]*.026,look[1]*.028; r=.046*iris
            upd(e['ir'],clip(r,ix,iz,.0035,1.22)); upd(e['pu'],clip(r*.48,ix,iz+.002,.005,1.25)); upd(e['h1'],clip(.0125*iris**.5,ix-.016*iris,iz+.026*iris,.0065,1.2)); upd(e['h2'],clip(.006,ix+.017*iris,iz-.024*iris,.0065))
            u=np.linspace(-1,1,14); q=(1-np.minimum(1,abs(u*.97))**(2/.75))**(.85/2)
            P=[(cx+a*ew*1.08,y-.007,cz+eh*b+.003-(.014 if a*sg>.8 else 0)) for a,b in zip(u,q)]; upd(e['la'],W(tube_v(P,.0045+.0055*np.sqrt(1-.9*u*u),6,ref=(0,1,0))))
            P=[(cx+a*ew*.8,y-.004,cz-.062*min(1.1,.35+.65*open)*b) for a,b in zip(u,q)]; upd(e['lo'],W(tube_v(P,np.full(14,.0018),6,ref=(0,1,0))))
            u=np.linspace(0,1,10); P=[(sg*(.05+.115*a),y-.012,cz+.103+.028*bh+.02*math.sin(a*math.pi)+brow*.035*(.5-a)) for a in u]; upd(e['br'],W(tube_v(P,.0045+.009*np.sin(np.pi*(u*.8+.1)),6,ref=(0,1,0))))
        mz=.125; w=.03+.05*mw; h=.002+.075*mouth; c,sn=np.cos(th),np.sin(th); X=np.sign(c)*abs(c)**.8*w
        arc=lambda x: smile*.018*((x/w)**2)
        Zt=h*.35*abs(sn)**.7; Zb=-h*abs(sn)**.7; Z=np.where(sn>0,Zt,Zb)+arc(X)
        upd(s.mo,W([(a,y-.002,mz+b) for a,b in zip(X,Z)])); P=[(a*1.03,y-.004,mz+b) for a,b in zip(X,Z)]; P.append(P[0]); upd(s.li,W(tube_v(P,np.full(n+1,.0022+.0012*min(1,mouth*3)),6,ref=(0,1,0))))
        upd(s.te,W([(a*.86,y-.003,mz+max(b*.9,h*.35-.016*min(1,mouth*3)) if mouth>.1 else mz) for a,b in zip(X,Z)]))
        upd(s.to,W([(a*.6,y-.003,mz-h+min(.028,h*.45)*(1+b_)*.5+.003 if mouth>.1 else mz) for a,b_ in zip(X,sn)]))
        col=lerp((.20,.10,.045),(.01,.32,1.),blue); [(setE(m,1,lerp(col,(1,.02,.008),q)),setattr(m.node_tree.nodes['S'].inputs[1],'default_value',.55+1.5*glow+.35*blue+.9*q)) for m,q in zip(s.iris,red)]; setE(s.hl,1.2+1.5*glow)
        b=s.sclera.node_tree.nodes[s.sclera['b']]; b.inputs['Emission Strength'].default_value=.10+.18*glow
        nd=s.pup.node_tree.nodes[s.pup['b']]; nd.inputs['Emission Color'].default_value=(*lerp((.2,.7,1),(.30,.0,.0),min(red)),1); nd.inputs['Emission Strength'].default_value=.35*glow
    def pose(s,t,pos=(0,0,0),yaw=0,hip=.80,lean=0,twist=0,roll=0,head=(0,0,0),hands=None,feet=None,palm=None,curl=(.35,.35),wind=1.,rune=0.,rune2=0.,breath=1.,capefloor=0.,armk=1.,**face):
        Rt=T(*pos)@R(yaw,'Z'); br=math.sin(t*2.1*breath)*.006*breath
        H0=Rt@T(0,0,hip)@R(roll,'Y')@R(lean,'X')@R(twist,'Z'); To=H0@T(0,0,br)
        for o in(s.torso,s.scarf): o.matrix_world=To
        s.belt.matrix_world=s.buck.matrix_world=H0; s.strap.matrix_world=To@T(0,-.178,.33)@R(.75,'Y')
        s.tail.matrix_world=To@T(.13,-.2,.64)@R(-.12+.1*math.sin(t*3),'X')@R(.1*math.sin(t*2.3),'Y')
        H=To@T(0,0,.66)@R(head[1],'Z')@R(head[0],'X')@R(head[2],'Y'); s.H=H
        for o in(s.head,s.hood,s.trim,*s.hair): o.matrix_world=H
        s.face(H,t,**face)
        fw=ap(Rt.to_3x3().to_4x4(),(0,-1,0)); tfw=ap(To.to_3x3().to_4x4(),(0,-1,0)); tx=ap(To.to_3x3().to_4x4(),(1,0,0))
        hands=hands or [(-.47,-.05,.62),(.47,-.05,.62)]   # body space (x, y fwd=-, z), [his right = -x]
        s.handM=[]
        for i,sg in enumerate((-1,1)):
            sh=ap(To,(sg*.395,0,.545)); tg=ap(Rt,hands[i]); el,w=ik(sh,tg,.31*armk,.30*armk,nrm(tx*sg*.55-tfw*.8-V(0,0,.35)))
            K=Matrix.Diagonal((1,1,armk,1)); s.ua[i].matrix_world=frame(sh,sh-el,tfw)@K; M=frame(el,el-w,tfw)@K; s.la[i].matrix_world=s.cf[i].matrix_world=M
            if palm and palm[i] is not None: d,f=palm[i]; w=w+nrm(ap(Rt.to_3x3().to_4x4(),d))*.085; Mh=frame(w,-np.asarray(ap(Rt.to_3x3().to_4x4(),d)),ap(Rt.to_3x3().to_4x4(),f))
            else: Mh=frame(w,el-w,tfw)
            s.palm[i].matrix_world=Mh; s.handM.append(Mh)
            for k in range(4): s.fing[i][k].matrix_world=Mh@T((k-1.5)*.039,0,-.135+.008*abs(k-1.5))@R((k-1.5)*.07*(1-curl[i]),'Y')@R(-curl[i]*1.5-.05*math.sin(t*5+k),'X')
            s.fing[i][4].matrix_world=Mh@T(-sg*.078,0,-.045)@R(sg*(.75-.4*curl[i]),'Y')@R(-curl[i]*.6,'X')
        s.rune.matrix_world=s.handM[0]@T(0,.0455,-.072)@R(math.pi,'X')  # back of right hand (+Y side)
        setE(s.rm,rune*9); s.rune.hide_render=rune<.01 or s.torso.hide_render
        s.rune2.matrix_world=s.handM[1]@T(0,.0455,-.072)@R(math.pi,'X'); setE(s.rm2,rune2*9); s.rune2.hide_render=rune2<.01 or s.torso.hide_render
        feet=feet or [(-.15,0,0),(.15,0,0)]
        for i,sg in enumerate((-1,1)):
            h=ap(H0,(sg*.15,0,0)); ft=ap(Rt,feet[i][:3])+V(0,0,.4*0); k,a=ik(h,ft,.40,.40,fw+V(0,0,.15)+tfw*.2)
            s.th[i].matrix_world=frame(h,h-k,tfw); M=frame(k,k-a,fw+V(0,0,.01)); s.sh[i].matrix_world=s.bo[i].matrix_world=s.ba[i].matrix_world=M
        # cape: hangs from shoulders, falls with gravity & wind
        u=np.linspace(-1,1,s.cu); P=np.zeros((s.cv,s.cu,3)); back=-tfw*1.; d=-ap(To.to_3x3().to_4x4(),(0,0,1))
        top=np.array([ap(To,(.40*a,.19-.16*abs(a)**4,.60-.05*abs(a)**3)) for a in u]); P[0]=top; seg=.064
        for j in range(1,s.cv):
            k=j/(s.cv-1); ph=u*9+k*1.5
            out=back*(.28+.14*np.sin(t*1.7)*wind)+nrm(d)*.15
            dirs=V(0,0,-1)+out[None]*(.55+.5*wind*k*(.6+.4*np.sin(t*2.6+u*2)))[:,None]+tx[None]*(u*.20)[:,None]+back[None]*(np.sin(ph+t*2.2*wind)*.30*k)[:,None]
            dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); P[j]=P[j-1]+dirs*seg
            low=P[j,:,2]<.03; P[j,low]=P[j-1,low]+(back*V(1,1,0)+tx*V(1,1,0)*.2)[None]*seg; P[j,low,2]=.03+.02*np.sin(ph[low])
        upd(s.cape,P.reshape(-1,3))

class Shadow:
    LEN=14
    def __init__(s):
        m=mat('hide',(.022,.02,.03),(.006,.006,.01),.42,2.2,.6); N=m.node_tree.nodes; L=m.node_tree.links; b=N[m['b']]
        tc=N.new('ShaderNodeTexCoord'); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=1.5
        nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.5; mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.0; mr.inputs[2].default_value=.045; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0
        m2=N.new('ShaderNodeMapRange'); m2.inputs[1].default_value=.5; m2.inputs[2].default_value=.62; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; s.vein=N.new('ShaderNodeMath'); s.vein.operation='MULTIPLY'
        L.new(tc.outputs['Object'],vo.inputs['Vector']); L.new(tc.outputs['Object'],nz.inputs['Vector']); L.new(vo.outputs[0],mr.inputs[0]); L.new(nz.outputs[0],m2.inputs[0]); L.new(mr.outputs[0],mu.inputs[0]); L.new(m2.outputs[0],mu.inputs[1]); L.new(mu.outputs[0],s.vein.inputs[0]); L.new(s.vein.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1,.05,.02,1)
        s.hide=mat('hide2',(.02,.019,.028),(.006,.006,.01),.4,3,.5); s.mem=mat('membrane',(.045,.012,.02),(.014,.006,.012),.5,1.5,.5); bone=mat('bone',(.085,.075,.075),(.03,.026,.03),.35,4,.4)
        s.eye=emat('meye',(1,.03,.01),0); s.glow=emat('mglow',(1,.07,.015),0); tooth=mat('tooth',(.42,.36,.30),(.2,.15,.12),.3,6)
        s.torso=blob('mt',[((0,0,.25),(.72,.55,.55)),((0,-.05,1.0),(.62,.5,.7)),((0,-.1,1.9),(1.05,.75,.85)),((.55,-.3,2.15),(.62,.48,.55)),((-.55,-.3,2.15),(.62,.48,.55)),((1.05,0,2.65),(.62,.55,.5)),((-1.05,0,2.65),(.62,.55,.5)),((0,.25,2.6),(.9,.55,.6)),((0,-.15,3.1),(.42,.42,.6)),
            *[((sx*.42,-.5,1.05+.28*k),(.34,.14,.09)) for k in range(3) for sx in(-1,1)]],m,.085,.085,1.1)
        B=Builder()
        for k in range(8):
            z=.3+k*.42; B.cone(bone,(0,.45+.25*math.sin(k/7*3),z),(0,1.0+.45*math.sin(k/7*3),z+.35),.13,.01,7)
        for sx in(-1,1):
            for k in range(3): B.cone(bone,(sx*(1.0+.2*k),.05,3.0-.1*k),(sx*(1.25+.35*k),.15,3.75-.28*k),.13,.01,7)
        s.spk=B.build('mspk')
        s.head=blob('mh',[((0,.1,.35),(.52,.62,.45)),((0,-.55,.22),(.34,.62,.24)),((0,-1.0,.16),(.25,.28,.17)),((.34,-.12,.5),(.24,.36,.17)),((-.34,-.12,.5),(.24,.36,.17)),((.42,.05,.12),(.2,.35,.26)),((-.42,.05,.12),(.2,.35,.26)),((0,-.5,.44),(.1,.55,.12))],s.hide,.05,.045,1.9)
        s.jaw=blob('mj',[((0,-.15,-.05),(.36,.4,.14)),((0,-.62,-.07),(.25,.45,.1)),((0,-.95,-.03),(.17,.16,.12))],s.hide,.05,.03,2.2)
        B=Builder(); J=Builder()
        for sx in(-1,1):
            P=resample([(sx*.3,.15,.7),(sx*.75,.5,1.15),(sx*1.05,.45,1.85),(sx*.85,.05,2.5)],12); v,f=tube(P,np.linspace(.2,.015,12),9); B.add(bone,[Vector(q) for q in v],f)
            P=resample([(sx*.45,.25,.45),(sx*.9,.6,.55),(sx*1.2,.55,.95)],8); v,f=tube(P,np.linspace(.12,.01,8),7); B.add(bone,[Vector(q) for q in v],f)
            for k in range(6):
                y=-1.12+.16*k; x=sx*(.13+.035*k); l=.26 if k in(0,1) else .16
                B.cone(tooth,(x,y,.06),(x*.96,y-.02,.06-l),.045,.004,6); J.cone(tooth,(x*.85,y+.08,0),(x*.85,y+.05,l*.8),.038,.004,6)
        s.horn=B.build('mhorn'); s.jt=J.build('mjt')
        B=Builder()
        for sx in(-1,1):
            P=[(sx*.16,-.63,.385),(sx*.27,-.55,.45),(sx*.40,-.42,.52)]; v,f=tube(P,[.02,.075,.015],10); B.add(s.eye,[Vector(q) for q in v],f)
        s.ey=B.build('meye')
        s.thr=obj('thr',*tube([(0,.05,.03),(0,-.3,.03),(0,-.6,.03)],[.2,.2,.1],8,.4),s.glow)
        s.head_os=[s.head,*s.horn,*s.ey]; s.jaw_os=[s.jaw,*s.jt]
        rng=np.random.default_rng(2); L_=s.LEN; f=tube_f(L_,12); z=[(0,0,0)]*(L_*12+2)
        mk=lambda n:[obj(n,z,f,m) for _ in'LR']; s.arm=mk('marm'); s.leg=mk('mleg'); s.nz=1+.16*rng.standard_normal((L_,12)).clip(-1.5,1.5); s.neck=obj('mneck',z,f,m)
        c=[(0,0,0)]*(7*7+2); s.claw=[[obj('mcl',c,tube_f(7,7),[s.hide,bone][0]) for _ in range(5)] for _ in'LR']; s.nail=[[obj('mna',c,tube_f(7,7),bone) for _ in range(5)] for _ in'LR']; s.toe=[[obj('mto',c,tube_f(7,7),bone) for _ in range(3)] for _ in'LR']
        s.nf=5; s.gs,s.gt=14,7; q=[]; nv=0
        for i in range(s.nf):
            q+=[(nv+a*s.gt+b_,nv+a*s.gt+b_+1,nv+(a+1)*s.gt+b_+1,nv+(a+1)*s.gt+b_) for a in range(s.gs-1) for b_ in range(s.gt-1)]; nv+=s.gs*s.gt
        s.wm=[obj('mwm',[(0,0,0)]*nv,q,s.mem) for _ in'LR']; s.wb=[[obj('mwb',[(0,0,0)]*(10*8+2),tube_f(10,8),s.hide) for _ in range(s.nf+1)] for _ in'LR']
        s.all=[s.torso,*s.spk,*s.head_os,*s.jaw_os,s.thr,s.neck,*s.arm,*s.leg,*s.wm,*[x for g in(s.claw,s.nail,s.toe,s.wb) for h in g for x in h]]
    def pose(s,t,pos=(0,8,4),yaw=0,lean=.15,roll=0,head=(0,0,0),jaw=0.,hands=None,feet=None,fold=0.,flap=0.,eye=1.,vein=1.,claw=.35,reach=None,chin=0):
        """pos = pelvis (world). hands/feet world targets. fold 0=spread 1=folded"""
        Rt=T(*pos)@R(yaw,'Z'); To=Rt@R(roll,'Y')@R(lean,'X')@T(0,0,math.sin(t*1.6)*.05); rot=To.to_3x3().to_4x4(); fw=ap(rot,(0,-1,0)); gx=ap(Rt.to_3x3().to_4x4(),(1,0,0)); gf=ap(Rt.to_3x3().to_4x4(),(0,-1,0))
        s.torso.matrix_world=To; [setattr(o,'matrix_world',To) for o in s.spk]
        nk=ap(To,(0,-.15,3.2)); hp=nk+ap(rot,(0,-.55,.55)); Mh=T(*hp)@(Rt.to_3x3().to_4x4())@R(roll*.5,'Y')@R(head[1],'Z')@R(head[0],'X')@R(head[2],'Y')@Matrix.Scale(1.15,4); s.Mh=Mh; s.hp=hp
        for o in s.head_os: o.matrix_world=Mh
        Mj=Mh@T(0,.15,0)@R(jaw*.75,'X')@T(0,-.15,0); [setattr(o,'matrix_world',Mj) for o in s.jaw_os]; s.thr.matrix_world=Mh@R(jaw*.35,'X')
        upd(s.neck,tube_v(resample([ap(To,(0,0,2.7)),nk,ap(Mh,(0,.35,.2))],s.LEN),np.linspace(.62,.36,s.LEN),12,nz=s.nz))
        setE(s.eye,eye*16); setE(s.glow,(.15+jaw*2.5)*min(1,eye)); s.vein.inputs[1].default_value=3.2*vein
        for i,sg in enumerate((-1,1)):
            sh=ap(To,(sg*1.25,0,2.65)); tg=np.asarray(hands[i],float); el,w=ik(sh,tg,2.15,2.15,nrm(gx*sg*.9-gf*.5-V(0,0,.25)))
            upd(s.arm[i],tube_v(resample([sh,lerp(sh,el,.5),el,lerp(el,w,.5),w],s.LEN),[.5,.52,.48,.42,.34,.27,.28,.34,.33,.28,.23,.19,.17,.2],12,nz=s.nz))
            d=nrm(w-el) if reach is None or reach[i] is None else nrm(reach[i]); side=nrm(np.cross(d,V(0,0,1)) if abs(d[2])<.9 else gx); nup=nrm(np.cross(side,d)); nup=nup if nup[2]>=0 or abs(d[2])>.9 else -nup
            if abs(d[2])>.9: nup=nrm(-gf-d*np.dot(-gf,d))
            for k in range(5):
                a=(k-1.5)*.36 if k<4 else -sg*1.25; dd=nrm(d*math.cos(a)+side*math.sin(a)); p0=w+dd*.08; p1=p0+nrm(dd+nup*.25)*.45; p2=p1+nrm(dd-nup*claw)*.40; p3=p2+nrm(dd-nup*(claw*2.2))*.5
                upd(s.claw[i][k],tube_v(resample([p0,p1,p2],7),[.13,.12,.10,.115,.095,.08,.075],7)); upd(s.nail[i][k],tube_v(resample([p2-nrm(p3-p2)*.06,lerp(p2,p3,.5)+nup*.05,p3],7),[.085,.08,.07,.055,.04,.022,.003],7))
            h=ap(Rt,(sg*.48,0,.1)); ft=np.asarray(feet[i],float); k_,a=ik(h,ft+V(0,0,.25),2.15,2.15,gf+V(0,0,.25)+gx*sg*.25)
            upd(s.leg[i],tube_v(resample([h,lerp(h,k_,.5),k_,lerp(k_,a,.5),a],s.LEN),[.55,.62,.6,.52,.42,.34,.34,.40,.38,.31,.25,.22,.22,.28],12,nz=s.nz))
            for k in range(3):
                dd=nrm(gf+gx*(k-1)*.5); upd(s.toe[i][k],tube_v(resample([a,a+dd*.45+V(0,0,.06),np.r_[(a+dd*.95)[:2],max(.02,a[2]-.24)]],7),[.22,.2,.18,.15,.11,.07,.01],7))
            # wings
            wr=ap(To,(sg*.55,.45,2.75)); out=ap(rot,(sg*math.cos(flap),.25+.35*fold+math.sin(flap),0)); up=ap(rot,(0,.18,1)); PL=lambda u,v:wr+out*u+up*v
            e1=(lerp(1.9,.9,fold),lerp(1.3,1.5,fold)); e2=(lerp(3.3,1.3,fold),lerp(3.9,3.4,fold)); tips=[]
            A=np.radians([76,40,8,-26,-58]); AF=np.radians([-62,-68,-74,-80,-88]); Ls=[3.6,5.0,5.4,5.0,4.3]
            for j in range(s.nf):
                a=lerp(A[j],AF[j],fold); l=Ls[j]*lerp(1,.86,fold); tips.append((e2[0]+math.cos(a)*l,e2[1]+math.sin(a)*l))
            def finger(j):
                tx,tz=tips[j]; mx,mz=(e2[0]+tx)/2,(e2[1]+tz)/2; dx,dz=tx-e2[0],tz-e2[1]
                return resample([PL(*e2),PL(mx-dz*.10,mz+dx*.10),PL(tx,tz)],s.gs)
            F=[finger(j) for j in range(s.nf)]; F.append(resample([PL(*e1),PL(.45,-.6),ap(To,(sg*.25,.5,.1))-V(0,0,.0)],s.gs))
            vs=[]; bn=-nrm(np.cross(out,up))*sg
            for j in range(s.nf):
                for a in range(s.gs):
                    for b_ in range(s.gt):
                        k=b_/(s.gt-1); u=a/(s.gs-1); p=lerp(F[j][a],F[j+1][a],k); c_=lerp(F[j][0],F[j+1][0],k); p=p+(c_-p)*.26*math.sin(math.pi*k)*u**2; vs.append(p+bn*(.42*math.sin(math.pi*k)*math.sin(math.pi*min(1,u*1.1))+.1*math.sin(t*3+u*5+j)*u))
            upd(s.wm[i],vs)
            upd(s.wb[i][0],tube_v(resample([wr,PL(*e1),PL(*e2)],10),[.34,.3,.26,.22,.24,.2,.17,.16,.17,.16],8))
            for j in range(s.nf): upd(s.wb[i][j+1],tube_v(F[j][np.linspace(0,s.gs-1,10).astype(int)],np.linspace(.13,.018,10),8))
