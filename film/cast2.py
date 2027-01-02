"""New characters for Part 2: the King (Rowan's own face), Isolde (alive / spirit), the army, the giant shadow, coins and the cage."""
from sets import *
def haircap(m,lock=None,long=0):
    B=Builder(); out=[rbox('cap',(.55,.455,.36),m,.09,(0,.05,.385),4)]; rg=random.Random(6)
    for i,a in enumerate(np.linspace(-2.45,2.45,17)):
        sx,cy=math.sin(a),math.cos(a); p=V(sx*.262,cy*.235+.035,0); k=rg.uniform(-.03,.03)
        if long: P=[(p[0]*.55,p[1]*.55,.545),(p[0]*1.0,p[1]*1.0,.46),(p[0]*1.06,p[1]*1.06,.10),(p[0]*1.0+k,p[1]*1.02+.03,-.22),(p[0]*.86+k*2,p[1]*.95+.06,-.50-.08*rg.random())]; R_=[.05,.062,.066,.055,.012]
        else: P=[(p[0]*.6,p[1]*.6,.555),(p[0]*1.02,p[1]*1.02,.47),(p[0]*1.08,p[1]*1.08,.27),(p[0]*1.02+k,p[1]*1.12,.07+.05*(i%3))]; R_=[.05,.06,.05,.006]
        P=resample(P,10); v,f=tube_v(P,np.interp(np.linspace(0,1,10),np.linspace(0,1,len(R_)),R_),8,.6),tube_f(10,8); B.add(lock if lock and i==14 else m,[Vector(q) for q in v],f)
    o=B.build('hl_'); [x.data.polygons.foreach_set('use_smooth',[True]*len(x.data.polygons)) for x in o]; return out+o
class King(Boy):
    def __init__(s):
        super().__init__(); cr=mat('kcloth',(.16,.012,.016),(.07,.005,.01),.7,14,.25); gold=mat('kgold',(.85,.52,.14),(.55,.30,.07),.28,18,.15,metal=1); fur=mat('kfur',(.62,.58,.52),(.30,.27,.24),.95,26,.6); ruby=emat('ruby',(1,.03,.02),5)
        for o in(s.torso,*s.ua,*s.la): o.data.materials[0]=cr
        s.cape.data.materials[0]=cr; s.scarf.data.materials[0]=fur; s.strap.data.materials[0]=s.belt.data.materials[0]=gold; [o.data.materials.__setitem__(0,gold) for o in s.cf]
        B=Builder(); th=np.linspace(0,2*np.pi,41); ring=lambda z,k=1.:[(math.copysign(abs(math.cos(a))**.72,math.cos(a))*.300*k,math.copysign(abs(math.sin(a))**.72,math.sin(a))*.278*k+.005,z) for a in th]
        for z,w,k in((.455,.020,1.),(.50,.030,1.005),(.545,.018,1.02)): v,f=tube(ring(z,k),[w]*41,8); B.add(gold,[Vector(q) for q in v],f)
        for i in range(10):
            a=-math.pi/2+i*2*math.pi/10; p=V(math.copysign(abs(math.cos(a))**.72,math.cos(a))*.305,math.copysign(abs(math.sin(a))**.72,math.sin(a))*.283+.005,.53) if abs(math.cos(a))>1e-6 else V(0,math.copysign(.283,math.sin(a)),.53); h=.27 if i==0 else .19 if i%2==0 else .13
            B.cone(gold,p,p+V(p[0]*.18,p[1]*.18,h),.040,.004,6); B.cone(ruby,p+V(p[0]*.06,p[1]*.08,-.045),p+V(p[0]*.13,p[1]*.16,-.03),.017,.006,6)
        s.crown=B.build('crown'); s.cap=haircap(s.hair[0].data.materials[0],s.hair[1].data.materials[0]); s.extra=[*s.crown,*s.cap]; s.all=[o for o in s.all if o not in(s.hood,s.trim,s.rune,s.rune2)]+s.extra; hide([s.hood,s.trim,s.rune,s.rune2],True)
    def pose(s,t,**k):
        super().pose(t,**k); hide([s.rune,s.rune2],True)
        for o in s.extra: o.matrix_world=s.H
class Mother(Boy):
    """Isolde. ghost=1 spirit light, 0 alive; fade 0..1 dissolves her"""
    def __init__(s):
        super().__init__(); s.mats=[]; 
        def g(c1,c2,b=.3,sc=14): m=mat('mm',c1,c2,.75,sc,b); s.mats.append(m); return m
        gown=g((.20,.25,.36),(.10,.13,.21)); skin=g((.80,.58,.48),(.74,.52,.42),0); hr=g((.020,.020,.032),(.012,.012,.02),0); wl=g((.66,.70,.78),(.55,.6,.7),0); trim=g((.55,.52,.45),(.4,.38,.33))
        for m in s.mats:   # shared dissolve + spirit glow
            N=m.node_tree.nodes; L=m.node_tree.links; out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); bs=N[m['b']]; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(.16,.48,1,1); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.name='G'; mu.inputs[1].default_value=0; mu.inputs[2].default_value=0
            ad=N.new('ShaderNodeAddShader'); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); ge=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); mr=N.new('ShaderNodeMapRange'); mr.name='Z'; nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; a2=N.new('ShaderNodeMath'); a2.operation='MULTIPLY_ADD'; a2.inputs[1].default_value=.35
            L.new(lw.outputs['Facing'],mu.inputs[0]); L.new(mu.outputs[0],em.inputs[1]); L.new(bs.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); L.new(ge.outputs['Position'],sp.inputs[0]); L.new(ge.outputs['Position'],nz.inputs['Vector']); L.new(nz.outputs[0],a2.inputs[0]); L.new(sp.outputs[2],a2.inputs[2]); L.new(a2.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(ad.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
        for o in(s.torso,*s.ua,*s.la): o.data.materials[0]=gown
        for o in(s.head,*s.palm,*s.fing[0],*s.fing[1]): o.data.materials[0]=skin
        for o in(s.belt,*s.cf): o.data.materials[0]=trim
        s.hair[0].data.materials[0]=hr; s.hair[1].data.materials[0]=wl; s.cape.data.materials[0]=gown
        n,m_=48,14; v=[]
        for j in range(m_):
            k=j/(m_-1); r_=lerp(.27,.60,k**1.25); z=.06-.90*k
            for i in range(n): a=2*math.pi*i/n; q=r_*(1+.07*k*math.sin(a*11+k*2)); v.append((math.cos(a)*q,math.sin(a)*q*.86,z))
        s.skirt=obj('skirt',v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m_-1) for i in range(n)],gown); s.cap=haircap(hr,wl,1)
        s.babe=blob('babe',[((0,0,0),(.25,.14,.14)),((.20,-.01,.03),(.125,.125,.125))],mat('wrap',(.55,.60,.72),(.40,.45,.58),.8,16,.5,emit=(.10,.40,1),es=.45),.022,.006,9)
        drop=[s.hood,s.trim,s.scarf,s.tail,s.strap,s.buck,*s.th,*s.sh,*s.bo,*s.ba,s.rune,s.rune2]; hide(drop,True); s.all=[o for o in s.all if o not in drop]+[s.skirt,*s.cap]
    def pose(s,t,ghost=1.,fade=0.,bundle=False,**k):
        super().pose(t,**k); hide([s.rune,s.rune2],True); S_=Matrix.Diagonal((.86,.88,1,1)); s.torso.matrix_world=s.torso.matrix_world@S_; s.skirt.matrix_world=s.belt.matrix_world.copy(); s.belt.matrix_world=s.belt.matrix_world@S_
        for o in s.cap: o.matrix_world=s.H
        for m in s.mats:
            N=m.node_tree.nodes; N['G'].inputs[1].default_value=.95*ghost; N['G'].inputs[2].default_value=.07*ghost; z=-1 if ghost<.01 else lerp(.15,2.6,fade); N['Z'].inputs[1].default_value=float(z); N['Z'].inputs[2].default_value=float(z)+(.01 if ghost<.01 else .75)
        s.babe.hide_render=not bundle
        if bundle: s.babe.matrix_world=s.torso.matrix_world@T(.02,-.33,.37)@R(.22,'Y')
# ---------- baking a posed creature into one mesh
def bake(objs,name,pick):
    bpy.context.view_layer.update(); ms=[]; bm=bmesh.new()
    for o in objs:
        m=pick(o); 
        if m is None: continue
        if m not in ms: ms.append(m)
        me=o.data.copy(); me.transform(o.matrix_world); me.polygons.foreach_set('material_index',[ms.index(m)]*len(me.polygons)); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return me
def inst(me,name): o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def armymat():
    m=mat('army',(.024,.022,.032),(.007,.007,.012),.42,2.,.5); N=m.node_tree.nodes; L=m.node_tree.links; b=N[m['b']]; out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); M_=lambda op,**k:(lambda n:(setattr(n,'operation',op),[n.inputs.__getitem__(int(i[1:])).__setattr__('default_value',v) for i,v in k.items()],n)[2])(N.new('ShaderNodeMath'))
    oi=N.new('ShaderNodeObjectInfo'); sp=N.new('ShaderNodeSeparateColor'); L.new(oi.outputs['Color'],sp.inputs[0]); tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.15; nz.inputs['Detail'].default_value=3; L.new(tc.outputs['Object'],nz.inputs['Vector'])
    sub=M_('SUBTRACT'); L.new(nz.outputs[0],sub.inputs[0]); L.new(sp.outputs[0],sub.inputs[1]); vis=M_('GREATER_THAN',i1=0.); L.new(sub.outputs[0],vis.inputs[0]); ed=N.new('ShaderNodeMapRange'); ed.inputs[1].default_value=.10; ed.inputs[2].default_value=.0; L.new(sub.outputs[0],ed.inputs[0]); on=M_('GREATER_THAN',i1=.02); L.new(sp.outputs[0],on.inputs[0]); es=M_('MULTIPLY'); L.new(ed.outputs[0],es.inputs[0]); L.new(on.outputs[0],es.inputs[1]); es2=M_('MULTIPLY',i1=5.); L.new(es.outputs[0],es2.inputs[0])
    vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=1.3; L.new(tc.outputs['Object'],vo.inputs['Vector']); vr=N.new('ShaderNodeMapRange'); vr.inputs[2].default_value=.04; vr.inputs[3].default_value=.42; vr.inputs[4].default_value=0; L.new(vo.outputs[0],vr.inputs[0]); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.5; L.new(tc.outputs['Object'],n2.inputs['Vector']); m2=N.new('ShaderNodeMapRange'); m2.inputs[1].default_value=.5; m2.inputs[2].default_value=.64; L.new(n2.outputs[0],m2.inputs[0]); ve=M_('MULTIPLY'); L.new(vr.outputs[0],ve.inputs[0]); L.new(m2.outputs[0],ve.inputs[1])
    e1=N.new('ShaderNodeEmission'); e1.inputs[0].default_value=(.10,.45,1,1); L.new(es2.outputs[0],e1.inputs[1]); b.inputs['Emission Color'].default_value=(1,.05,.02,1); L.new(ve.outputs[0],b.inputs['Emission Strength']); ad=N.new('ShaderNodeAddShader'); L.new(b.outputs[0],ad.inputs[0]); L.new(e1.outputs[0],ad.inputs[1]); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(vis.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(ad.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    e=emat('armyeye',(1,.035,.012),1); N=e.node_tree.nodes; L=e.node_tree.links; oi=N.new('ShaderNodeObjectInfo'); sp=N.new('ShaderNodeSeparateColor'); L.new(oi.outputs['Color'],sp.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=42; L.new(sp.outputs[1],mu.inputs[0]); L.new(mu.outputs[0],N['E'].inputs[1]); return m,e
def hz(y): return .26*(math.sqrt(max(0,y-11)**2+16)-4) if y>11 else 0.   # the hillside behind the graves
class Army:
    """~90 instances sharing baked poses. colour channel R = dissolve, G = eye glow"""
    NP=11
    def __init__(s,mon):
        s.m,s.e=armymat(); pick=lambda o:s.e if o in mon.ey or o is mon.thr else s.m; s.pm=[]
        for i in range(s.NP):
            k=i/(s.NP-1); mon.pose(1.3,pos=(0,0,lerp(4.0,1.95,k)),lean=lerp(.16,.62,k),head=(lerp(-.05,-.22,k),0,0),jaw=.08,fold=lerp(.30,.74,k),flap=.05,hands=[lerp((-2.5,-1.5,2.6),(-1.35,-2.95,.35),k),lerp((2.5,-1.5,2.6),(1.25,-1.7,2.1),k)],feet=[(-1.3,lerp(-.3,1.6,k),0),(1.25,lerp(.3,-1.4,k),0)],reach=[lerp((-.2,-.3,-1),(0,-.75,-.65),k),None],claw=.45); s.pm.append(bake(mon.all,f'arm{i}',pick))
        mon.pose(1.3,pos=(0,0,4.0),lean=.42,head=(-.25,0,0),jaw=1.0,fold=.05,flap=.25,hands=[(-3.2,-3.2,5.2),(3.1,-3.4,4.6)],feet=[(-1.5,-1.5,0),(1.4,1.2,0)],claw=.5); s.roar=bake(mon.all,'armr',pick); s.lead=s.roar
        for me in [*s.pm,s.roar]:   # lighter copies: they are seen small and through fog
            o=inst(me,'tmp'); d=o.modifiers.new('d','DECIMATE'); d.ratio=.30; n=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); i=s.pm.index(me) if me in s.pm else -1
            if i>=0: s.pm[i]=n
            else: s.roar=n
        rg=random.Random(12); s.P=[]
        for r_ in range(9):
            y=15+r_*7.2; w=int(3+r_*1.25)
            for c_ in range(-w,w+1):
                x=c_*6.6+(3.3 if r_%2 else 0)+rg.uniform(-1.2,1.2); yy=y+rg.uniform(-1.8,1.8)
                if abs(x)>42: continue
                s.P.append((x,yy,rg.uniform(.78,1.05),rg.uniform(-.14,.14)+x*.012,rg.uniform(0,.45),rg.random()))
        s.P+=[(x,y,sc_,rz,rg.uniform(0,.3),rg.random()) for x,y,sc_,rz in((-9.5,9.5,.95,.35),(9.8,10.2,1.,-.35),(-15,4,.9,.7),(15.5,4.5,.95,-.7))]; s.o=[inst(s.pm[0],f'so{i}') for i in range(len(s.P))]; s.D=[math.hypot(x,y+1) for x,y,*_ in s.P]
    def pose(s,t,kneel=lambda d,j:0.,diss=lambda d:0.,eye=1.,roar=False):
        for o,(x,y,k,rz,j,q),d in zip(s.o,s.P,s.D):
            kn=kneel(d,j); me=s.roar if roar and q<.55 else s.pm[int(round(kn*(s.NP-1)))]; 
            if o.data is not me: o.data=me
            a=float(diss(d)); o.hide_render=a>.86; push=1.6*a*a; u=V(x,y+1,0)/max(1,d); z=.10*math.sin(t*1.3+q*9)*(1-kn)+hz(y); o.matrix_world=T(x+u[0]*push,y+u[1]*push,z-.05)@R(rz+.05*math.sin(t*.8+q*20),'Z')@R(-.35*a,'X')@Matrix.Scale(k,4); o.color=(a,eye*(.75+.25*math.sin(t*5+q*40)),0,1)
class Giant:
    """the King's shadow: his crowned silhouette, many storeys high, with the creature's wings"""
    def __init__(s,king,mon):
        m=mat('void',(.010,.007,.010),(.004,.003,.005),.55,1.1,.5); N=m.node_tree.nodes; L=m.node_tree.links; b=N[m['b']]; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.22; p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=2.5; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1.1; L.new(lw.outputs['Facing'],p.inputs[0]); L.new(p.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1,.05,.02,1)
        s.e=emat('gianteye',(1,.03,.01),0); s.c=emat('giantcrown',(1,.10,.02),.0); eyes_=[x[k] for x in king.eyes for k in('sc',)]; drop=[x for x in king.facial if x not in eyes_]
        king.pose(2.,pos=(0,0,0),lean=.10,head=(.10,0,0),hands=[(-.82,-.35,.66),(.82,-.35,.66)],curl=(.25,.25),open=.30,iris=1,brow=-.9,mouth=0,wind=1.3); s.body=inst(bake([o for o in king.all if o not in drop],'giant',lambda o:s.e if o in eyes_ else m),'giant')
        mon.pose(2.,pos=(0,0,0),lean=.0,fold=.0,flap=.12,hands=[(-2,0,0),(2,0,0)],feet=[(-1,0,-3),(1,0,-3)]); s.wing=inst(bake([*mon.wm,*[x for h in mon.wb for x in h]],'gwing',lambda o:m),'gwing'); s.all=[s.body,s.wing]
    def pose(s,t,y,z,k,eye,flap=0): s.body.matrix_world=T(0,y,z)@Matrix.Scale(k,4); s.wing.matrix_world=T(0,y+1.1*k*.3,z+.62*k-1.2*k*.3)@R(flap,'X')@Matrix.Scale(k*.34,4); setE(s.e,eye*15)
def coin(i):
    g=bpy.data.materials.get('kgold'); B=Builder(); v,f=tube([(0,0,-.007),(0,0,.007)],[.062,.062],40); B.add(g,[Vector(q) for q in v],f); a=np.linspace(0,2*np.pi,41); v,f=tube([(math.cos(x)*.058,math.sin(x)*.058,.007) for x in a],[.005]*41,6); B.add(g,[Vector(q) for q in v],f); o=B.build(f'coin{i}')[0]; r_=rune(f'crune{i}',.050,.0035,g); return o,r_
def cage():
    m=emat('cage',(.10,.50,1),0); B=Builder()
    for a in np.linspace(0,2*np.pi,9)[:-1]: P=resample([(math.cos(a)*.06,math.sin(a)*.05,.66),(math.cos(a)*.40,math.sin(a)*.29,.52),(math.cos(a)*.44,math.sin(a)*.32,.30),(math.cos(a)*.40,math.sin(a)*.29,.10),(math.cos(a)*.06,math.sin(a)*.05,-.04)],16); v,f=tube(P,[.008]*16,6); B.add(m,[Vector(q) for q in v],f)
    for z,k in((.47,.415),(.30,.44),(.14,.415)): a=np.linspace(0,2*np.pi,33); v,f=tube([(math.cos(x)*k,math.sin(x)*k*.73,z) for x in a],[.0065]*33,6); B.add(m,[Vector(q) for q in v],f)
    r_=emat('heart',(1,.04,.015),0); return B.build('cage')[0],m,rune('heart',.155,.010,r_),r_
