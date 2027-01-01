"""Modelling helpers: materials, builders, tubes, IK."""
import bpy, bmesh, numpy as np, math
from mathutils import Matrix, Vector, noise
V=lambda *a: np.array(a,float)
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def ss(a,b,x):
    x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def keys(t,*ks):
    """smooth keyframes: (time,value),..."""
    if t<=ks[0][0]: return np.asarray(ks[0][1],float)
    for (a,u),(b,w) in zip(ks,ks[1:]):
        if t<=b: return lerp(u,w,ss(a,b,t))
    return np.asarray(ks[-1][1],float)
def wob(t,seed,f=1.): return V(*[noise.noise(Vector((t*f,seed*7.3+i*3.1,.5))) for i in range(3)])

def mat(name,c1,c2=None,rough=.7,scale=4,bump=0,bscale=None,metal=0,emit=None,es=0,tex='noise',wet=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c1,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if c2 or bump:
        tc=N.new('ShaderNodeTexCoord')
        n=N.new('ShaderNodeTexNoise' if tex=='noise' else 'ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value=scale
        if tex=='noise': n.inputs['Detail'].default_value=3; out=n.outputs[0]
        else: n.feature='DISTANCE_TO_EDGE'; out=n.outputs[0]
        L.new(tc.outputs['Object'],n.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB'); L.new(out,r.inputs[0])
        lo,hi=(.32,.68) if tex=='noise' else (.0,.14)
        r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi
        r.color_ramp.elements[0].color=(*(c2 or c1),1); r.color_ramp.elements[1].color=(*c1,1)
        L.new(r.outputs[0],b.inputs['Base Color'])
        if wet:
            n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.55; L.new(tc.outputs['Object'],n2.inputs['Vector'])
            q=N.new('ShaderNodeMapRange'); q.inputs[1].default_value=.42; q.inputs[2].default_value=.56; q.inputs[3].default_value=.07; q.inputs[4].default_value=rough
            L.new(n2.outputs[0],q.inputs[0]); L.new(q.outputs[0],b.inputs['Roughness'])
        if bump:
            k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.05
            L.new(r.outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
            if wet: L.new(q.outputs[0],k.inputs['Strength'])
    m['b']=b.name; return m
def emat(name,c,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; N.clear()
    e=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0],o.inputs[0])
    e.name='E'; setE(m,s,c); return m
def setE(m,s,c=None):
    e=m.node_tree.nodes['E']; e.inputs[1].default_value=s
    if c is not None: e.inputs[0].default_value=(*c,1)

def obj(name,v,f,m,smooth=True,mods=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for x in (m if isinstance(m,list) else [m]): me.materials.append(x)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def upd(o,v):
    o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def rbox(name,size,m,bev=.05,center=(0,0,0),seg=3,taper=1.):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        k=taper if v.co.z<0 else 1
        v.co=Vector((v.co.x*size[0]*k,v.co.y*size[1]*k,v.co.z*size[2]))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    for v in bm.verts: v.co+=Vector(center)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
class Builder:
    """Accumulates boxes/prisms into one mesh per material."""
    def __init__(s): s.d={}
    def add(s,m,v,f):
        V_,F=s.d.setdefault(m.name,([],[])); n=len(V_); V_.extend(v); F.extend([tuple(i+n for i in q) for q in f])
    def box(s,m,c,sz,rz=0,rx=0,ry=0,taper=1):
        M=Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y')
        v=[M@Vector((x*sz[0]/2*(taper if z>0 else 1),y*sz[1]/2*(taper if z>0 else 1),z*sz[2]/2)) for z in(-1,1) for y in(-1,1) for x in(-1,1)]
        s.add(m,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    def gable(s,m,c,w,d,h,rz=0,wall=None):
        M=Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')
        v=[M@Vector(p) for p in[(-w/2,-d/2,0),(w/2,-d/2,0),(0,-d/2,h),(-w/2,d/2,0),(w/2,d/2,0),(0,d/2,h)]]
        s.add(m,v,[(0,2,5,3),(1,4,5,2),(0,3,4,1)]); s.add(wall or m,v,[(0,1,2),(3,5,4)])
    def cone(s,m,a,b,r0,r1,n=8):
        v,f=tube([a,b],[r0,r1],n); s.add(m,[Vector(x) for x in v],f)
    def build(s,pre):
        return [obj(pre+k,v,f,bpy.data.materials[k],smooth=False) for k,(v,f) in s.d.items()]

def tube_v(P,R,n=10,flat=1.,nz=None,ref=(0,0,1)):
    P=np.asarray(P,float); R=np.asarray(R,float); m=len(P)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    ref=nrm(ref); a=np.cross(T,ref); bad=np.linalg.norm(a,axis=1)<.15
    a[bad]=np.cross(T[bad],nrm((.3,1,.1))); a/=np.linalg.norm(a,axis=1,keepdims=True)
    for i in range(1,m):
        if np.dot(a[i],a[i-1])<0: a[i]=-a[i]
    b=np.cross(T,a); th=np.arange(n)*2*np.pi/n
    r=R[:,None]*(1 if nz is None else nz)
    v=P[:,None]+a[:,None]*(np.cos(th)*r)[...,None]+b[:,None]*(np.sin(th)*r*flat)[...,None]
    return np.concatenate([v.reshape(-1,3),P[:1],P[-1:]])
def tube_f(m,n):
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]
    return f+[(m*n,(j+1)%n,j) for j in range(n)]+[(m*n+1,(m-1)*n+j,(m-1)*n+(j+1)%n) for j in range(n)]
def tube(P,R,n=10,flat=1.): return tube_v(P,R,n,flat),tube_f(len(P),n)
def resample(P,m):
    """smooth (catmull) resample of a polyline"""
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for u in np.linspace(0,len(P)-1-1e-6,m):
        i=int(u); k=u-i; a,b,c,d=Q[i:i+4]
        o.append(.5*(2*b+(c-a)*k+(2*a-5*b+4*c-d)*k*k+(3*b-a-3*c+d)*k**3))
    return np.array(o)
def ik(a,t,l1,l2,pole):
    a=np.asarray(a,float); t=np.asarray(t,float); d=t-a; L=np.linalg.norm(d); L2=min(L,(l1+l2)*.999); u=d/(L+1e-9); t=a+u*L2
    c=(l1*l1+L2*L2-l2*l2)/(2*l1*L2+1e-9); c=max(-1,min(1,c))
    p=np.asarray(pole,float); p=nrm(p-u*np.dot(p,u))
    return a+u*l1*c+p*l1*math.sqrt(1-c*c),t
def frame(o,z,fwd):
    """matrix with +Z axis z, -Y axis ~ fwd, origin o"""
    z=nrm(z); y=-np.asarray(fwd,float); y=nrm(y-z*np.dot(y,z)); x=np.cross(y,z)
    return Matrix(((x[0],y[0],z[0],o[0]),(x[1],y[1],z[1],o[1]),(x[2],y[2],z[2],o[2]),(0,0,0,1)))
def T(*p): return Matrix.Translation(p)
def R(a,ax): return Matrix.Rotation(a,4,ax)
def ap(M,p): return np.array(M@Vector(p))
def blob(name,parts,m,vox,amp,fr):
    """union of ellipsoids -> voxel remesh -> noise displaced organic mesh. parts: (center,radii)"""
    bm=bmesh.new()
    for c,r in parts:
        bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1,matrix=T(*c)@Matrix.Diagonal((*r,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    a=o.modifiers.new('r','REMESH'); a.mode='VOXEL'; a.voxel_size=vox
    s=o.modifiers.new('s','SMOOTH'); s.iterations=6; s.factor=.5
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); n=bpy.data.meshes.new_from_object(e); o.modifiers.clear(); o.data=n
    for v in n.vertices:
        v.co+=v.normal*(noise.ridged_multi_fractal(v.co*fr,1,2,3,1,2)-1.2)*amp
    n.materials.clear(); n.materials.append(m); n.polygons.foreach_set('use_smooth',[True]*len(n.polygons)); n.update(); return o
def text(name,s,font,size,m,ext=.006,split=False):
    """returns list of (object, x-centre); glyph meshes lie in local XZ, readable from -Y"""
    out=[]; cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.font=font; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.transform(R(math.pi/2,'X')); bm=bmesh.new(); bm.from_mesh(me)
    if not split: groups=[set(bm.verts)]
    else:
        seen=set(); groups=[]
        for v in bm.verts:
            if v in seen: continue
            st=[v]; g=set()
            while st:
                q=st.pop()
                if q in g: continue
                g.add(q); st+= [e.other_vert(q) for e in q.link_edges]
            seen|=g; groups.append(g)
    for g in groups:
        b2=bm.copy(); ids={v.index for v in g}; b2.verts.ensure_lookup_table()
        bmesh.ops.delete(b2,geom=[v for v in b2.verts if v.index not in ids],context='VERTS')
        m2=bpy.data.meshes.new(name); b2.to_mesh(m2); b2.free(); m2.materials.clear(); m2.materials.append(m)
        ob=bpy.data.objects.new(name,m2); bpy.context.scene.collection.objects.link(ob)
        out.append((ob,sum(v.co.x for v in m2.vertices)/len(m2.vertices)))
    bm.free(); return out
