"""Shared sets, characters, lights, camera and render loop for every episode (Blender/Cycles).
usage: python film.py|film2.py OUT --range a b [--step n] | --times t,t,..   [--res w h] [--spp n] [--threads n]"""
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
# ---------- camera
def setcam(p,tg,fov,roll=0,shake=0,t=0,hand=.012):
    p=V(*p)+wob(t*1.,1,.55)*hand*2+wob(t,2,9)*shake; tg=V(*tg)+wob(t,3,.5)*hand*2+wob(t,4,11)*shake*1.3
    cam.matrix_world=Matrix.Translation(p)@Vector(tg-p).to_track_quat('-Z','Y').to_matrix().to_4x4()@R(roll+.02*shake*wob(t,5,8)[0]*10,'Z'); cam.data.angle=math.radians(fov)
# ---------- render
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; c.denoising_quality=A.q
c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=A.gb; c.transparent_max_bounces=6; c.sample_clamp_indirect=2; c.sample_clamp_direct=12; c.caustics_reflective=c.caustics_refractive=False; c.use_light_tree=not A.nolt; c.seed=0; c.pixel_filter_type='BLACKMAN_HARRIS'
r=sc.render; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=A.threads; r.resolution_x,r.resolution_y=A.res; r.resolution_percentage=100; r.use_motion_blur=False
bpy.context.view_layer.use_pass_z=True; i=r.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'
os.makedirs(A.out,exist_ok=True); import time
frames=[round(float(x)*FPS) for x in A.times.split(',')] if A.times else range(A.range[0],A.range[1],A.step)
def run(update,extra=lambda:{}):
  for fr in frames:
      fn=f'{A.out}/{fr:05d}.exr'
      if os.path.exists(fn) and not A.times: continue
      t=fr/FPS; a=time.time(); update(t); bpy.context.view_layer.update(); sc.frame_set(fr) if False else None
      # Cycles refuses EXR 'write_still' suffixing; write to temp then rename so partial files never count as done
      r.filepath=f'{A.out}/tmp{fr:05d}.exr'; b_=time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath,fn)
      json.dump(dict(extra(),md=list(map(float,MDN[0])),M=[list(q) for q in cam.matrix_world],fov=math.degrees(cam.data.angle),t=t,hand=list(map(float,ap(boy.handM[0],(0,.05,-.07)))),mon=list(map(float,mon.hp)) if not mon.torso.hide_render else None),open(fn[:-3]+'json','w')); print('F',fr,round(b_-a,2),round(time.time()-b_,2),flush=True)
