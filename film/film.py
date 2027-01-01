"""THE BOY WHO BOUGHT HIS OWN GRAVE - scene assembly, performance, cameras, render loop (Blender/Cycles).
usage: python film.py OUT --range a b [--step n] | --times t,t,..   [--res w h] [--spp n] [--threads n]"""
import sys,os,json,argparse,random
from kit import *; from actors import *
A=argparse.ArgumentParser(); A.add_argument('out'); A.add_argument('--range',type=int,nargs=2); A.add_argument('--step',type=int,default=1); A.add_argument('--times'); A.add_argument('--res',type=int,nargs=2,default=[540,960]); A.add_argument('--spp',type=int,default=8); A.add_argument('--threads',type=int,default=4); A.add_argument('--fonts',default='fonts'); A.add_argument('--vo',default='env.json')
A.add_argument('--nolt',action='store_true'); A.add_argument('--gb',type=int,default=1); A.add_argument('--q',default='FAST'); A.add_argument('--nohair',action='store_true'); A=A.parse_args(); FPS=24
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(7)
ENV=json.load(open(A.vo)) if os.path.exists(A.vo) else {}
def env(k,t):
    """voice loudness envelope for lip sync"""
    if k not in ENV: return 0
    i=int((t-ENV[k]['t'])*FPS*2); e=ENV[k]['e']; return e[i] if 0<=i<len(e) else 0
MD=nrm((0,1,.30))
# ---------- materials
stone=mat('stone',(.17,.17,.19),(.07,.07,.085),.6,3,.5); dstone=mat('dstone',(.030,.031,.038),(.013,.013,.018),.22,5,.25); old=mat('oldstone',(.30,.31,.33),(.13,.14,.15),.6,4,.6)
earth=mat('earth',(.05,.042,.038),(.02,.018,.018),.75,2.2,.7,wet=True); cob=mat('cobble',(.10,.10,.115),(.018,.018,.022),.5,2.6,.9,tex='voro',wet=True)
plaster=mat('plaster',(.20,.17,.14),(.11,.095,.085),.85,1.5,.3); wood=mat('wood',(.045,.028,.018),(.02,.013,.009),.6,6,.4); roof=mat('roof',(.055,.05,.065),(.02,.018,.026),.45,3.2,.7,tex='voro'); 
def tiles(m):  # staggered courses of roof tiles, mapped by height
    N=m.node_tree.nodes; L=m.node_tree.links; b=N[m['b']]; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); ad=N.new('ShaderNodeMath'); cb=N.new('ShaderNodeCombineXYZ'); bt=N.new('ShaderNodeTexBrick')
    L.new(tc.outputs['Object'],sp.inputs[0]); L.new(sp.outputs[0],ad.inputs[0]); L.new(sp.outputs[1],ad.inputs[1]); L.new(ad.outputs[0],cb.inputs[0]); L.new(sp.outputs[2],cb.inputs[1]); L.new(cb.outputs[0],bt.inputs['Vector'])
    bt.inputs['Scale'].default_value=1; bt.inputs['Brick Width'].default_value=.55; bt.inputs['Row Height'].default_value=.34; bt.inputs['Mortar Size'].default_value=.035; bt.inputs['Color1'].default_value=(.15,.13,.17,1); bt.inputs['Color2'].default_value=(.065,.055,.085,1); bt.inputs['Mortar'].default_value=(.012,.01,.016,1); L.new(bt.outputs[0],b.inputs['Base Color'])
tiles(roof); bark=mat('bark',(.028,.024,.024),(.012,.01,.011),.7,5,.6)
iron=mat('iron',(.02,.02,.024),rough=.35,metal=.6); wax=mat('wax',(.55,.46,.34),rough=.4); grass=mat('grass',(.03,.042,.028),rough=.6)
win=emat('win',(1,.42,.12),5); lan=emat('lan',(1,.5,.16),14); flame=emat('flame',(1,.48,.12),22); pit=emat('pit',(1,.06,.015),0); cwin=emat('cwin',(.12,.3,.8),.7)
moonm=emat('moon',(1,.09,.035),1); N=moonm.node_tree.nodes; L=moonm.node_tree.links
tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.021; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.62
r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.34; r.color_ramp.elements[1].position=.66; r.color_ramp.elements[0].color=(.16,.004,.003,1); r.color_ramp.elements[1].color=(1,.045,.022,1)
L.new(tc.outputs['Object'],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],N['E'].inputs[0]); N['E'].inputs[1].default_value=1.0
# ---------- sky
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; N.clear()
tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.6; n.inputs['Detail'].default_value=5; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.2)
r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.38; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(.004,.005,.012,1); r.color_ramp.elements[1].color=(.045,.045,.085,1)
dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=MD; mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.72; mr.inputs[2].default_value=1.
r2=N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].color=(.35,.4,.7,1); r2.color_ramp.elements[1].color=(4.2,.34,.22,1); mx=N.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; bg=N.new('ShaderNodeBackground'); bg.name='BG'; o=N.new('ShaderNodeOutputWorld')
L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); L.new(tc.outputs['Generated'],dt.inputs[0]); L.new(dt.outputs['Value'],mr.inputs[0]); L.new(mr.outputs[0],r2.inputs[0]); L.new(r.outputs[0],mx.inputs[0]); L.new(r2.outputs[0],mx.inputs[1]); L.new(mx.outputs[0],bg.inputs[0]); L.new(bg.outputs[0],o.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=84); moon=bpy.context.object; moon.data.materials.append(moonm); moon.data.polygons.foreach_set('use_smooth',[True]*len(moon.data.polygons)); moon.visible_diffuse=False
def light(kind,name,c,e,loc=(0,0,0),d=None,size=.1):
    l=bpy.data.lights.new(name,kind); l.color=c; l.energy=e; o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc
    if kind=='SUN': l.angle=size
    elif kind=='POINT': l.shadow_soft_size=size
    if d is not None: o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
    return o
Lmoon=light('SUN','moon',(1,.17,.09),3.0,d=-MD*V(1,1,2.2)+V(.25,0,0),size=.12); Lfill=light('SUN','fill',(.30,.45,1),.22,d=(.35,.8,-.75),size=.6); Lbolt=light('SUN','bolt',(.70,.80,1),0,d=(-.6,.5,-.9),size=.05)
Lrune=light('POINT','rune',(.08,.42,1),0,size=.06); Ltoday=light('POINT','today',(1,.06,.03),0,size=.25); Leye=light('POINT','eyes',(1,.05,.02),0,size=.4); Lkey=light('POINT','key',(.55,.68,1),0,size=.5); Lmom=light('POINT','mom',(.45,.7,1),0,size=.2)
# ---------- helpers for sets
TOWN=[];CEM=[];MDN=[MD]
def tree(B,x,y,h,seed):
    rg=random.Random(seed)
    def br(p,d,l,r,k):
        q=p+d*l; m=(p+q)/2+V(*[rg.uniform(-.12,.12)*l for _ in range(3)]); v,f=tube(resample([p,m,q],5),np.linspace(r,r*.62,5),6); B.add(bark,[Vector(a) for a in v],f)
        if k: 
            for i in range(3 if k>1 else 2): br(q,nrm(d+V(rg.uniform(-.95,.95),rg.uniform(-.8,.8),rg.uniform(-.25,.6))),l*rg.uniform(.6,.8),r*.6,k-1)
    br(V(x,y,-.1),V(rg.uniform(-.1,.1),0,1),h*.34,h*.035,4)
def ground(name,m,f,xs,ys,nx,ny):
    X=np.linspace(*xs,nx);Y=np.linspace(*ys,ny); v=[(x,y,f(x,y)) for y in Y for x in X]
    return obj(name,v,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],m)
def flamemesh(ps,s=1):
    B=Builder()
    for p in ps: v,f=tube([V(*p),V(*p)+V(0,0,.05*s),V(*p)+V(0,0,.10*s),V(*p)+V(0,0,.17*s)],np.array([.012,.032,.022,.002])*s,8); B.add(flame,[Vector(a) for a in v],f)
    return B
# ---------- TOWN
HR_=[0]; B=Builder()
def house(x,y,rz,w,d,h,rg):
    M=T(x,y,0)@R(rz,'Z'); P=lambda *p:tuple(M@Vector(p)); h1=h*.45
    B.box(stone,P(0,0,.3),(w+.15,d+.15,.9),rz); B.box(plaster,P(0,0,h1/2),(w,d,h1),rz); B.box(plaster,P(0,-.2,h1+(h-h1)/2),(w+.25,d+.45,h-h1),rz)
    f1=-d/2; f2=-.2-(d+.45)/2
    for z in(h1,h): B.box(wood,P(0,f2-.03,z),(w+.4,.16,.2),rz)
    n=3
    for i in range(n+1):
        xx=-w/2+w*i/n; B.box(wood,P(xx,f2-.03,(h1+h)/2),(.16,.12,h-h1),rz); B.box(wood,P(xx,f1-.03,h1/2),(.16,.1,h1),rz)
    for i in range(n):
        xx=-w/2+w*(i+.5)/n
        if rg.random()<.75:
            lit=rg.random()<.62; B.box(win if lit else iron,P(xx,f2-.01,h1+(h-h1)*.52),(.62,.1,.95),rz); B.box(wood,P(xx,f2-.08,h1+(h-h1)*.52),(.05,.06,1.0),rz); B.box(wood,P(xx,f2-.08,h1+(h-h1)*.55),(.7,.06,.05),rz)
            for sx in(-1,1): B.box(wood,P(xx+sx*.46,f2-.06,h1+(h-h1)*.52),(.24,.06,1.05),rz)
        else: B.box(wood,P(xx,f2-.04,(h1+h)/2),(.12,.1,(h-h1)*1.1),rz,0,.7)
        if i==1: B.box(wood,P(xx,f1-.04,1.05),(.95,.12,2.1),rz)
        elif rg.random()<.6: B.box(win,P(xx,f1-.01,1.6),(.6,.08,.7),rz); B.box(wood,P(xx,f1-.07,1.6),(.05,.06,.75),rz)
    rh=w*rg.uniform(.62,.95); HR_[0]=rh; B.gable(roof,P(0,-.2,h),w+1.0,d+1.1,rh,rz,plaster); 
    for sx in(-1,1): B.box(wood,P(sx*(w+1)/4,f2-.38,h+rh/2),(math.hypot((w+1)/2,rh),.12,.22),rz,0,sx*math.atan2(rh,(w+1)/2))
    B.box(win if rg.random()<.5 else iron,P(0,f2-.02,h+rh*.35),(.45,.1,.6),rz); B.box(stone,P(w*.28,.5,h+rh*.8),(.6,.6,1.6),rz)
def dormer(x,y,z,lit):
    B.box(plaster,(x,y+.45,z),(1.15,1.5,1.25)); B.gable(roof,(x,y+.45,z+.6),1.55,1.8,.8,0,plaster); B.box(win if lit else iron,(x,y-.31,z+.02),(.62,.06,.8)); B.box(wood,(x,y-.35,z+.02),(.06,.05,.85)); B.box(wood,(x,y-.35,z+.02),(.7,.05,.06))
rg=random.Random(11); LN=[]; rd=random.Random(4)
for sx in(-1,1):
    y=-22.
    while y<76:
        wd=rg.uniform(4.6,6.2); xh=sx*rg.uniform(6.4,7.0); hh_=rg.uniform(5.6,7.6); house(xh,y+wd/2,-sx*math.pi/2+math.pi if sx<0 else math.pi*1.5,wd,5.2,hh_,rg)
        for dx in(-1.35,1.35): dormer(xh+dx,y+wd/2-(wd+1)*.27,hh_+HR_[0]*.44,rd.random()<.7)
        y+=0; y+=wd+rg.uniform(.1,.7)
    for k in range(40): house(sx*rg.uniform(15,62),rg.uniform(-10,140),rg.choice([0,0,.15,-.2,math.pi/2]),rg.uniform(5,8),6,rg.uniform(5,8.5),rg)
    for k in range(9):
        y=-14+k*11+(4 if sx>0 else 0); x=sx*3.15; B.box(iron,(x,y,1.6),(.1,.1,3.2)); B.box(iron,(x-sx*.3,y,3.2),(.7,.07,.07)); B.box(iron,(x-sx*.55,y,3.02),(.34,.34,.06)); B.box(lan,(x-sx*.55,y,2.78),(.2,.2,.36)); B.box(iron,(x-sx*.55,y,2.56),(.3,.3,.05)); LN.append((x-sx*.55,y,2.78))
def tower(x,y,w,h,sp):
    B.box(stone,(x,y,h/2),(w,w,h)); B.box(stone,(x,y,h),(w+.8,w+.8,.7)); B.cone(roof,(x,y,h+.3),(x,y,h+sp),w*.78,.03,8)
    for z in(h*.55,h*.8): B.box(win,(x,y-w/2,z),(w*.16,.12,h*.09)); 
    for a in(-1,1):
        for b in(-1,1): B.cone(roof,(x+a*w/2,y+b*w/2,h),(x+a*w/2,y+b*w/2,h+sp*.35),w*.16,.02,6)
tower(-20,112,8,30,20); tower(21,128,7,24,18); tower(-38,90,6,20,15); tower(33,80,5,17,13)
B.gable(roof,(-20,126,16),13,22,9,0,stone); B.box(stone,(-20,126,8),(13,22,16))
TOWN+=B.build('tw_'); TOWN.append(ground('street',cob,lambda x,y:.06*noise.noise(Vector((x*.4,y*.4,1)))-.02*x*x/10,(-80,80),(-60,170),120,170))
for i,p in enumerate(LN): TOWN.append(light('POINT',f'ln{i}',(1,.45,.14),85,p,size=.12))
# ---------- CEMETERY
TY=-2.2; B=Builder(); rg=random.Random(5); CA=[]
gh=lambda x,y:(.16*noise.noise(Vector((x*.25,y*.25,3)))+.35*noise.noise(Vector((x*.07,y*.07,8))))*ss(1.5,7,abs(x))+.012*noise.noise(Vector((x*2,y*2,0)))
def grave(x,y,k,s,rz):
    z=gh(x,y)-.06; tl=rg.uniform(-.13,.13); M=T(x,y,z)@R(rz,'Z')@R(tl,'X')@R(rg.uniform(-.1,.1),'Y')
    if k<2:
        W,H,D=.8*s,1.15*s,.2; p=[(-W/2,0),(W/2,0)]+[(W/2*math.cos(a)*(1),H*.68+W*.5*(1.25 if k else 1)*math.sin(a)) for a in np.linspace(0,math.pi,11)]; n=len(p)
        B.add(stone,[M@Vector((a,-D/2,b)) for a,b in p]+[M@Vector((a,D/2,b)) for a,b in p],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
        q=M@Vector((0,0,.08)); B.box(stone,q,(W*1.25,.42,.22),rz)
    elif k==2:
        for c,sz in[((0,0,.75*s),(.18,.16,1.5*s)),((0,0,1.08*s),(.8*s,.16,.18)),((0,0,.12),(.6,.5,.25))]: q=M@Vector(c); B.box(stone,q,sz,rz,tl)
    else:
        for c,sz in[((0,0,.3),(.9,.9,.6)),((0,0,1.5*s),(.42,.42,2.2*s))]: q=M@Vector(c); B.box(stone,q,sz,rz,0,0,.8)
        q=M@Vector((0,0,2.6*s)); B.cone(stone,q,q+Vector((0,0,.5)),.26,.01,4)
PITS=[(-2.45,.9),(2.5,1.6),(-2.6,4.2),(2.7,4.9),(-4.4,-1.2),(4.5,-.4),(-5.,7.5),(5.1,8.2)]
for i in range(230):
    x=rg.uniform(-20,20); y=rg.uniform(-15,42)
    if abs(x)<1.9 or (abs(x)<4.6 and 2.5<y<13) or any(math.hypot(x-a,y-b)<1.7 for a,b in PITS) or math.hypot(x,y+.6)<5.2 or (abs(x)<2.6 and -6<y<0) or (abs(x)<5 and y<-6 and False): continue
    grave(x,y,rg.choice([0,0,1,1,2,2,3]),rg.uniform(.8,1.35),rg.uniform(-.3,.3))
for i in range(16):
    x,y=rg.choice([-1,1])*rg.uniform(7,18),rg.uniform(-14,36); tree(B,x,y,rg.uniform(6,10),i)
tree(B,-4.2,-7.5,8,91); tree(B,4.6,-9,9,92); tree(B,-5.5,15,9,93); tree(B,6,18,10,94)
for i in range(900):
    x=rg.uniform(-7,7); y=rg.uniform(-9,16)
    if abs(x)<1.15 and y>-1.2: continue
    for k in range(3): a=V(x+rg.uniform(-.08,.08),y+rg.uniform(-.08,.08),gh(x,y)-.02); B.cone(grass,a,a+V(rg.uniform(-.1,.1),rg.uniform(-.1,.1),rg.uniform(.12,.34)),.013,.001,3)
for sx in(-1,1):
    for k in range(7): CA.append((sx*(1.42+.12*((k*7)%3)),-1.0+k*1.55,rg.uniform(.10,.24)))
CA+=[(-.78,TY+.28,.2),(-.95,TY+.36,.12),(.82,TY+.3,.16)]
for x,y,h in CA: B.box(stone,(x,y,.07),(.3,.3,.16),rg.uniform(-.4,.4)); v,f=tube([(x,y,.14),(x,y,.15+h)],[.05,.045],10); B.add(wax,[Vector(a) for a in v],f)
# ruined chapel (behind the tomb) + gate
B.box(stone,(0,-19,5),(11,1,10)); B.gable(stone,(0,-19,10),11.6,1.2,7); B.box(cwin,(0,-18.45,6),(2.2,.1,5)); [B.box(stone,(x,-18.4,6),(.16,.2,5.2)) for x in(-.55,.0,.55)]; B.box(stone,(0,-18.4,6.6),(2.4,.2,.16)); B.box(iron,(0,-18.45,1.5),(2.2,.1,3.2))
for sx in(-1,1): B.box(stone,(sx*6,-19,6.5),(1.6,1.6,13)); B.cone(stone,(sx*6,-19,13),(sx*6,-19,17),1.1,.02,6); B.box(cwin,(sx*3.7,-18.45,5),(.8,.1,3))
# distant town silhouette
for i in range(46):
    x=rg.uniform(-70,70); y=rg.uniform(60,110); h=rg.uniform(3,7); ww=rg.uniform(4,7); B.box(roof,(x,y,h/2),(ww,6,h)); B.gable(roof,(x,y,h),ww+.6,6.6,ww*.8); B.box(win,(x+rg.uniform(-1,1),y-3.05,h*.55),(.7,.1,1))
TWB=B; tower(-23,92,7,20,15); tower(25,88,6,16,13)
# open graves: curb + glowing pit
for x,y in PITS:
    for c,sz in[((0,-1.0),(1.15,.16)),((0,1.0),(1.15,.16)),((-.52,0),(.14,2.1)),((.52,0),(.14,2.1))]: B.box(stone,(x+c[0],y+c[1],.17),(sz[0],sz[1],.42))
    B.box(pit,(x,y,.06),(.9,1.86,.03))
CEM+=B.build('cm_'); CEM.append(ground('soil',earth,gh,(-45,45),(-30,120),150,200))
SL=[rbox('slab',(1.25,2.2,.17),stone,.03) for _ in PITS]; CEM+=SL
FL=[flamemesh([(x,y,.16+h)]).build(f'fl{i}')[0] for i,(x,y,h) in enumerate(CA)]; CEM+=FL
CL=[light('POINT',f'cl{i}',(1,.46,.15),14,(x,y,.32+h),size=.05) for i,(x,y,h) in enumerate(CA)]; CEM+=CL
# the black tombstone (two halves) and the one beneath it
def prof(W,H): return [(-W/2,0)]+[(-W/2+W/2*(1-math.cos(a)),H-.52+.52*math.sin(a)**.85) for a in np.linspace(0,math.pi/2,9)],[(W/2,0)]+[(W/2-W/2*(1-math.cos(a)),H-.52+.52*math.sin(a)**.85) for a in np.linspace(0,math.pi/2,9)]
rg2=random.Random(3); CR=[((.05 if i%2 else -.05)+rg2.uniform(-.03,.03),z) for i,z in enumerate(np.linspace(0,1.72,11))]; CR[-1]=(0,1.72)
LP,RP=prof(1.16,1.72)
def slab(name,poly,D,m):
    n=len(poly); o=obj(name,[(a,-D/2,b) for a,b in poly]+[(a,D/2,b) for a,b in poly],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m,smooth=False); b=o.modifiers.new('b','BEVEL'); b.width=.016; b.segments=2; return o
WHOLE=slab('whole',LP+RP[::-1][1:],.26,dstone); HL=slab('hl',LP[:-1]+CR[::-1],.26,dstone); HR=slab('hr',RP[:-1]+CR[::-1],.26,dstone); OLD=slab('old',prof(1.0,1.6)[0][:-1]+prof(1.0,1.6)[1][::-1],.2,old)
BASE=rbox('base',(1.5,.62,.2),dstone,.03,(0,0,.1)); font=bpy.data.fonts.load(os.path.abspath(A.fonts)+'/CinzelDeco.ttf'); font2=bpy.data.fonts.load(os.path.abspath(A.fonts)+'/Cinzel.ttf')
eng=mat('eng',(.66,.64,.60),rough=.4,emit=(.8,.78,.7),es=.10); red=emat('red',(1,.035,.015),0); eng2=emat('eng2',(.20,.50,1),0); rn=mat('rn',(.30,.30,.34),rough=.4)
TX=[] # (obj, xcentre, local z)
for s,sz,z,m in[('Rowan',.25,1.02,eng),('Vale',.25,.77,eng)]:
    TX+=[(o,x,z,m) for o,x in text(s,s,font,sz,m,.007,True)]
TD=text('TODAY','Today',font,.27,red,.008,True)
TX+=[(o,x,.36,red) for o,x in TD]
MT=[(o,z) for s,sz,z in[('Isolde',.225,.92),('Vale',.225,.66)] for o,_ in text(s,s,font,sz,eng2,.006)]
RT=rune('trune',.13,.006,rn); RO=rune('orune',.11,.006,eng2)
# grime covering the name: alpha mask wiped by the hand
gr=mat('grime',(.05,.042,.034),(.022,.02,.018),.5,7,.5); N=gr.node_tree.nodes; L=gr.node_tree.links; out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); bs=N[gr['b']]; tr=N.new('ShaderNodeBsdfTransparent'); mix=N.new('ShaderNodeMixShader'); tc=N.new('ShaderNodeTexCoord'); sx_=N.new('ShaderNodeSeparateXYZ'); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=9
ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.22; WP=N.new('ShaderNodeMapRange'); WP.inputs[3].default_value=0; WP.inputs[4].default_value=1
L.new(tc.outputs['Object'],sx_.inputs[0]); L.new(tc.outputs['Object'],ns.inputs['Vector']); L.new(ns.outputs[0],ma.inputs[0]); L.new(sx_.outputs[0],ma.inputs[2]); L.new(ma.outputs[0],WP.inputs[0]); 
ed=[]
for k,(c_,a_,b_) in {0:(0,.56,.40),2:(.96,.34,.24)}.items():
    q1=N.new('ShaderNodeMath'); q1.operation='SUBTRACT'; q1.inputs[1].default_value=c_; q2=N.new('ShaderNodeMath'); q2.operation='ABSOLUTE'; q3=N.new('ShaderNodeMapRange'); q3.inputs[1].default_value=a_; q3.inputs[2].default_value=b_; L.new(sx_.outputs[k],q1.inputs[0]); L.new(q1.outputs[0],q2.inputs[0]); L.new(q2.outputs[0],q3.inputs[0]); ed.append(q3)
m1=N.new('ShaderNodeMath'); m1.operation='MULTIPLY'; m3=N.new('ShaderNodeMath'); m3.operation='MULTIPLY'; L.new(ed[0].outputs[0],m1.inputs[0]); L.new(ed[1].outputs[0],m1.inputs[1]); L.new(m1.outputs[0],m3.inputs[0]); L.new(WP.outputs[0],m3.inputs[1]); L.new(m3.outputs[0],mix.inputs[0]); L.new(tr.outputs[0],mix.inputs[1]); L.new(bs.outputs[0],mix.inputs[2]); L.new(mix.outputs[0],out.inputs[0])
GR=obj('grime',[(x,0,z) for z in np.linspace(.62,1.3,8) for x in np.linspace(-.56,.56,12)],[(j*12+i,j*12+i+1,j*12+i+13,j*12+i+12) for j in range(7) for i in range(11)],gr)
CEM+=[WHOLE,HL,HR,OLD,BASE,RT,RO,GR]+[x[0] for x in TX]+[x[0] for x in MT]
# debris for the crack / claw slam
DEB=[rbox('deb',(rg.uniform(.05,.16),rg.uniform(.05,.14),rg.uniform(.04,.1)),dstone,.01) for _ in range(40)]; DV=[(V(rg.uniform(-2.2,2.2),rg.uniform(-1.2,2.4),rg.uniform(2,6)),rg.uniform(-9,9)) for _ in DEB]
# thousands of eyes
nr=np.random.default_rng(8); NE=1150; ey_y=5+45*nr.random(NE)**.8; EP=np.stack([nr.uniform(-.55,.55,NE)*(ey_y+6),ey_y,.4+nr.random(NE)**1.3*(ey_y+4)*.62],1); ES=.72*(.055+.06*nr.random(NE))*(1+ey_y*.045); ET=nr.random(NE)*1.5*(.35+.65*(1-(ey_y-5)/45)); BL=nr.random(NE)*9
ef=[];ev=emat('eyes',(1,.03,.012),5.5)
for i in range(NE*2): ef.append(tuple(range(i*8,i*8+8)))
EY=obj('eyes',[(0,0,0)]*(NE*16),ef,ev,smooth=False)
def eyes(t):
    op=np.clip((t-ET)/.22,0,1); op=op*op*(3-2*op); op*=np.where(((t*1.0+BL)%3.1)<.10,.1,1); th=np.arange(8)*np.pi/4; o=np.zeros((NE,2,8,3))
    for k,sg in enumerate((-1,1)):
        X=np.cos(th)[None]*ES[:,None]; Z=np.sin(th)[None]*ES[:,None]*.42*op[:,None]+X*sg*.42
        o[:,k,:,0]=EP[:,0,None]+sg*ES[:,None]*1.7+X; o[:,k,:,1]=EP[:,1,None]; o[:,k,:,2]=EP[:,2,None]+Z*np.maximum(op,.001)[:,None]
    upd(EY,o)
boy=Boy(); mon=Shadow()
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.clip_end=2000; cam.data.clip_start=.03
# ---------- timeline
TFREEZE=(32.0,42.4)
BOLTS=[(.15,1.0),(1.35,.7),(5.2,.5),(9.0,.5),(16.3,.35),(19.2,.9),(21.5,1.1),(23.6,.8),(25.9,1.2),(27.1,.9),(28.9,1.2),(30.6,.7),(43.1,.8),(47.02,1.2),(49.3,.35),(52.0,.9),(53.75,.8),(55.6,.5),(57.3,.7)]
def bolt(t): return sum(a*(math.exp(-(t-b)*7)*(1 if (t-b)%.11<.07 or t-b>.25 else .25)) for b,a in BOLTS if 0<=t-b<1.2)
def setcam(p,tg,fov,roll=0,shake=0,t=0,hand=.012):
    p=V(*p)+wob(t*1.,1,.55)*hand*2+wob(t,2,9)*shake; tg=V(*tg)+wob(t,3,.5)*hand*2+wob(t,4,11)*shake*1.3
    cam.matrix_world=Matrix.Translation(p)@Vector(tg-p).to_track_quat('-Z','Y').to_matrix().to_4x4()@R(roll+.02*shake*wob(t,5,8)[0]*10,'Z'); cam.data.angle=math.radians(fov)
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
    if SHOWB: hide([o for o in boy.all if o is not boy.rune],False)
    elif 13.15<=t<14.75: hide([boy.ua[0],boy.la[0],boy.cf[0],boy.palm[0],*boy.fing[0]],False)
    if 32<=t<35: hide([boy.hood,boy.trim,boy.head,boy.scarf,boy.tail,*boy.hair,*boy.facial],True)   # camera sits where the head is
    if A.nohair: hide([*boy.hair,boy.hood,boy.trim],True)
    hide(mon.all,not mv)
    if mv: mon.pose(tw,**M)
    setM=moonm.node_tree.nodes['E'].inputs[1]; setM.default_value=1.0*(1-ss(54.9,55.5,t))
    if 15.9<=t<20.7 or 20.7<=t<51.0: hide([WHOLE,HL,HR,BASE,GR,RT,*[x[0] for x in TX]],True)
    if t>=54.9: hide([moon],t>=55.5)
    for l in(Lkey,Lrune,Leye,Lmom): l.hide_render=l.data.energy<=0
# ---------- render
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; c.denoising_quality=A.q
c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=A.gb; c.transparent_max_bounces=6; c.sample_clamp_indirect=2; c.sample_clamp_direct=12; c.caustics_reflective=c.caustics_refractive=False; c.use_light_tree=not A.nolt; c.seed=0; c.pixel_filter_type='BLACKMAN_HARRIS'
r=sc.render; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=A.threads; r.resolution_x,r.resolution_y=A.res; r.resolution_percentage=100; r.use_motion_blur=False
bpy.context.view_layer.use_pass_z=True; i=r.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'
os.makedirs(A.out,exist_ok=True); import time
frames=[round(float(x)*FPS) for x in A.times.split(',')] if A.times else range(A.range[0],A.range[1],A.step)
for fr in frames:
    fn=f'{A.out}/{fr:05d}.exr'
    if os.path.exists(fn) and not A.times: continue
    t=fr/FPS; a=time.time(); update(t); bpy.context.view_layer.update(); sc.frame_set(fr) if False else None
    # Cycles refuses EXR 'write_still' suffixing; write to temp then rename so partial files never count as done
    r.filepath=f'{A.out}/tmp{fr:05d}.exr'; b_=time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath,fn)
    json.dump(dict(md=list(map(float,MDN[0])),M=[list(q) for q in cam.matrix_world],fov=math.degrees(cam.data.angle),t=t,hand=list(map(float,ap(boy.handM[0],(0,.05,-.07)))),mon=list(map(float,mon.hp)) if not mon.torso.hide_render else None),open(fn[:-3]+'json','w')); print('F',fr,round(b_-a,2),round(time.time()-b_,2),flush=True)
