"""PART 2 compositor: EXR colour+depth -> graded 1080x1920 frames. python comp2.py SRC OUT.mp4|DIR [--range a b] [--times ..]"""
import sys,os,json,math,argparse,subprocess,numpy as np,cv2,OpenEXR
from PIL import Image,ImageDraw,ImageFont
A=argparse.ArgumentParser(); A.add_argument('src'); A.add_argument('out'); A.add_argument('--range',type=int,nargs=2,default=[0,1440]); A.add_argument('--times'); A.add_argument('--fonts',default='fonts'); A.add_argument('--threads',type=int,default=2); A.add_argument('--size',type=int,nargs=2,default=[1080,1920])
A=A.parse_args(); cv2.setNumThreads(A.threads); W,H=A.size; FPS=24; K=W/1080
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
MD=np.array([0,1,.30]); MD=MD/np.linalg.norm(MD)
FA,FZ=18.0,27.6; GH=(27.6,37.1); SLAM=41.04
BOLTS=[(2.55,.9),(3.72,1.3),(6.9,.5),(12.9,.5),(37.25,1.0),(38.0,1.2),(39.35,.8),(41.0,1.0),(54.95,.9),(56.2,.8),(57.3,1.3)]
# tileable fbm
r=np.random.default_rng(1); fx=np.fft.fftfreq(512)[:,None]; fy=np.fft.fftfreq(512)[None]; f=np.hypot(fx,fy); f[0,0]=1; NO=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((512,512)))/f**1.7*(f>1/300))); NO=((NO-NO.mean())/NO.std()*.22+.5).clip(0,1).astype(np.float32)
NR=6500; RB=np.array([13.,13.,11.]); R0=r.random((NR,3))*RB; RV=np.array([.9,-.5,-10.5]); RJ=r.uniform(.8,1.2,NR)
EM=r.random((900,6)); BM=r.random((700,6))
def rainy(t): return 0. if FA<=t<FZ else 1.-float(ss(41.0,41.5,t)) if t<54.9 else 1.
def clock(t): # rain time and speed factor: every drop hangs still while his mother is here
    a,b=GH; d=.35
    if t<a: return t,1.
    if t<b: u=t-a; return a+d*(1-math.exp(-u/d))+.004*u, math.exp(-u/d)+.004
    u=t-b; k=min(1,u/.4); return a+d+.004*(b-a)+(.5*u*u/.4 if u<.4 else .2+(u-.4)),k
def droplet(n=33):
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; q=np.hypot(x,y); a=ss(1.,.86,q); rim=ss(.55,1,q)
    c=(.10+.85*ss(-.1,.95,y)*ss(1,.55,q)+.35*rim)[...,None]*np.array([.62,.80,1.]); c+=(np.exp(-((x+.36)**2+(y+.42)**2)/.022)*2.6)[...,None]; return (c*a[...,None]).astype(np.float32),(a*.62).astype(np.float32)
DR,DA=droplet()
def frame(fn,t):
    d=json.load(open(fn[:-3]+'json')); ch={p.name()+'/'+k:c for p in OpenEXR.File(fn,separate_channels=True).parts for k,c in p.channels.items()}; g=lambda e:next(ch[k].pixels for k in ch if k.endswith(e))
    im=np.stack([g('Combined.R'),g('Combined.G'),g('Combined.B')],2).astype(np.float32); z=next(ch[k].pixels for k in ch if 'Depth' in k or k.endswith('.Z')).astype(np.float32); im=np.nan_to_num(im,posinf=50)
    MD=np.array(d['md']); h,w=z.shape; M=np.array(d['M']); C=M[:3,3]; Rm=M[:3,:3]; fl=.5/math.tan(math.radians(d['fov'])/2)  # in units of height
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=(xx+.5-w/2)/h/fl; Y=(h/2-yy-.5)/h/fl; D=(X[...,None]*Rm[:,0]+Y[...,None]*Rm[:,1]-Rm[:,2]).astype(np.float32); ln=np.linalg.norm(D,axis=2); sky=z>250
    zc=np.minimum(z,160); L=zc*ln; moonw=np.clip((D@MD)/ln,0,1).astype(np.float32); tw,sp=clock(t); frz=ss(27.5,27.6,t)*(1-ss(37.05,37.4,t)); fb=FA<=t<FZ
    # --- height fog with drifting noise
    town=False; army=3.7<=t<8 or 10.42<=t<13.05 or 37.1<=t<46; base=.011 if 10.42<=t<13.05 or 37.1<=t<39.32 else .017 if 3.7<=t<5.52 else .026 if army else .030 if t>=54.9 else .026 if fb else .075; hh=2.4 if army else .9 if fb else .85; dz=D[...,2]*zc; z0=max(C[2],0.); e0=math.exp(-z0/hh); q=np.clip(dz/hh,-20,20); q=np.where(abs(q)<1e-3,1e-3,q); tau=base*L*e0*(1-np.exp(-q))/q
    mid=np.minimum(zc,7.)*.6; Px=C[0]+D[...,0]*mid; Py=C[1]+D[...,1]*mid; s=9 if town else 46
    n1=cv2.remap(NO,((Px*s+tw*14)%512).astype(np.float32),((Py*s+tw*6)%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); n2=cv2.remap(NO,((Px*s*.37-tw*5)%512).astype(np.float32),((Py*s*.37+40)%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    boost=1+.8*(1-fb); tau=tau*(.35+1.5*n1*n2*2.2)*boost+(.0030 if town else .0042)*L*(.6+.8*n2)
    a=(1-np.exp(-tau)); a[sky]*=.35; a=np.minimum(a,.93); m6=moonw**7; bolt=sum(k*math.exp(-(t-b)*7)*(1 if (t-b)%.11<.07 or t-b>.25 else .25) for b,k in BOLTS if 0<=t-b<1.)
    fc=(np.array([.020,.028,.050])[None,None]*(1-m6[...,None])+m6[...,None]*np.array([.20,.030,.022]))*(1-.8*(t<3.7))+np.array([.10,.13,.20])*bolt*.9
    if fb: fc=np.array([.20,.085,.030])*(1-m6[...,None])+m6[...,None]*np.array([.95,.42,.12])
    bl=frz*.8+.9*(SLAM<=t<46)*(1-ss(43,46,t))+.55*(46<=t<54.9); fc=fc*(1-.45*bl)+np.array([.012,.05,.12])*bl*.55
    rg_=.8 if t<14.4 else .5 if 37.1<=t<41 else 1. if t>=54.9 else 0
    if rg_ and not fb: fc=fc+np.array([.085,.009,.005])*rg_*(2.6 if 3.7<=t<5.52 or 37.1<=t<39.32 else 1.5 if army else 1.25)*np.exp(-np.maximum(0,C[2]+dz)/(9. if army or t>=54.9 else 1.))[...,None]
    im=im*(1-a[...,None])+fc.astype(np.float32)*a[...,None]
    cb=(.80,1.0,1.18) if 8<=t<10.42 or 13.05<=t<14.4 or 39.32<=t<41 else (.95,1.,1.07) if 31.32<=t<33.12 else (.86,1.,1.14) if GH[0]<=t<GH[1] else (.86,1.,1.12) if 46<=t<54.92 else (1.03,.90,.98) if 20.7<=t<22.92 else (1.13,.89,.72) if fb else None
    if cb: im=im*np.array(cb,np.float32)
    if SLAM<=t<46:   # the blue wave, measured in the real space of the scene
        W_=C+D*zc[...,None]; rr=np.hypot(W_[...,0]-.05,W_[...,1]+.48); fr_=(t-SLAM)*24; k=math.exp(-(t-SLAM)*.55); wd=.5+.045*fr_; rg=np.exp(-((rr-fr_)/wd)**2)*np.exp(-np.maximum(0,W_[...,2])/(2.5+.12*fr_))*1.9+.20*np.exp(-np.maximum(0,fr_-rr)/(3+fr_*.3))*(rr<fr_)*np.exp(-np.maximum(0,W_[...,2])/3)
        rg=np.where(sky,0,rg)*k; im=im+(rg[...,None]*np.array([.30,1.05,2.6])).astype(np.float32)
    # --- depth of field on close shots
    foc=None
    for a_,b_,f_,r_ in((.5,1.3,.9,2.5),(5.52,8,3.6,3.5),(8,10.42,1.0,6),(10.42,13.05,4.4,3),(13.05,14.4,1.0,6),(14.4,16.02,1.2,3),(16.02,18,1.0,6),(20.7,22.92,.9,6),(24.9,27.6,2.3,1.6),(27.6,29.62,1.9,3.5),(29.62,33.12,1.0,6),(33.12,37.1,1.6,3.5),(39.32,40.5,1.0,6),(48.72,51.72,.75,8),(51.72,54.92,1.0,6),(54.92,58.3,3.2,.9)):
        if a_<=t<b_: foc=(f_,r_)
    if foc:
        co=np.clip((zc-foc[0]*1.75)/(foc[0]*5),0,1); rad=foc[1]*h/960; b=cv2.GaussianBlur(np.minimum(im,6),(0,0),rad); m=cv2.GaussianBlur((co>0.02).astype(np.float32)*np.maximum(co,.4),(0,0),1.1)[...,None]
        wgt=(z>foc[0]*1.75).astype(np.float32); nb=cv2.GaussianBlur(np.minimum(im,6)*wgt[...,None],(0,0),rad)/(cv2.GaussianBlur(wgt,(0,0),rad)[...,None]+1e-3); im=im*(1-m)+nb*m
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC); im=np.maximum(im+(im-cv2.GaussianBlur(im,(0,0),1.6*K))*np.clip(1-im.max(2),0,1)[...,None]*.45,0); Z=cv2.resize(z,(W,H),interpolation=cv2.INTER_LINEAR)
    pr=lambda P:(lambda c:(W/2+c[:,0]/-c[:,2]*fl*H,H/2-c[:,1]/-c[:,2]*fl*H,-c[:,2]))((P-C)@Rm)
    fx=np.zeros((H,W,3),np.float32)
    # --- rain (one continuous simulation; speed scale drives streak length, so it freezes into droplets)
    dens=(NR if not town else NR); P=R0+RV[None]*RJ[:,None]*tw; ctr=C-Rm[:,2]*4.5; P=(P-ctr+RB/2)%RB-RB/2+ctr; x,y,zz=pr(P); tail=P-RV[None]*RJ[:,None]*(.017*sp); x2,y2,z2=pr(tail); ok=(zz>.28)&(z2>.2)&(x>-50)&(x<W+50)&(y>-200)&(y<H+200)&(P[:,2]>.0)
    ix=np.clip(x.astype(int),0,W-1); iy=np.clip(y.astype(int),0,H-1); ok&=zz<Z[iy,ix]; rk=rainy(t); ok&=EM[np.arange(NR)%900,5]<rk; stk=np.zeros((H,W),np.float32); fa=max(0,1-frz)
    for i in np.nonzero(ok)[0]:
        zi=zz[i]
        if sp>.12:
            b=.085*min(1.,zi/1.6)*min(1,5/zi)*(.5+sp*.5); th=1 if zi>2.2 else 2; cv2.line(stk,(int(x[i]*8),int(y[i]*8)),(int(x2[i]*8),int(y2[i]*8)),float(b+stk[iy[i],ix[i]]*0),max(1,int(th*K+.4)),cv2.LINE_AA,3)
        if sp<.5:
            rd=(.0105+.006*EM[i%900,0])*fl*H/zi*(1-sp*1.6)
            if rd<.9: 
                if 0<=x[i]<W and 0<=y[i]<H: fx[iy[i],ix[i]]+=np.array([.3,.4,.5],np.float32)
                continue
            if zi<.55: continue
            q=int(min(70,2*rd+1)); xa,ya=int(x[i]-q/2),int(y[i]-q/2)
            if xa<0 or ya<0 or xa+q>=W or ya+q>=H: continue
            c=cv2.resize(DR,(q,q),interpolation=cv2.INTER_AREA); al=cv2.resize(DA,(q,q),interpolation=cv2.INTER_AREA)[...,None]; rg=im[ya:ya+q,xa:xa+q]; bgd=rg[::-1,::-1]
            rg[:]=rg*(1-al)+(bgd*.9+c*.55)*al
    im+=cv2.GaussianBlur(stk,(0,0),.7*K)[...,None]*(np.array([.75,.85,1.1],np.float32)*(1+bolt*2.2)+np.array([.5,-.05,-.15],np.float32)*(.0 if town else .3))
    def spark(P,c,sz,mx=9):
        x,y,zz=pr(P); ok=(zz>.3)&(x>=2)&(x<W-2)&(y>=2)&(y<H-2); ix=x.astype(int).clip(0,W-1); iy=y.astype(int).clip(0,H-1); ok&=zz<Z[iy,ix]
        for i in np.nonzero(ok)[0]: cv2.circle(fx,(int(x[i]*8),int(y[i]*8)),int(8*min(mx,max(.8,sz[i]*fl*H/zz[i]))),tuple(float(v) for v in c[i]),-1,cv2.LINE_AA,3)
    e=.55*(1.6<t<8)+.5*(10.42<=t<13.05)+.8*(37.1<=t<39.32)+.9*(t>=54.92)
    if e>0 and not town:
        n=int(900*e); E=EM[:n]; life=(tw*(.10+.12*E[:,3])+E[:,2])%1; P=np.stack([(E[:,0]-.5)*11+np.sin(tw*1.3+E[:,4]*20)*.5,-3+E[:,1]*15,life*7],1); k=np.sin(np.pi*life)*(.5+.5*np.sin(tw*9+E[:,5]*40)); spark(P,np.array([[5.,.75,.12]])*k[:,None]*.8,.008+.010*E[:,4])
    bb=.55*ss(27.6,28.2,t)*(1-ss(36.7,37.1,t)) if t<40 else 0
    if bb>0:
        E=BM; life=(t*(.05+.1*E[:,3])+E[:,2])%1; an=E[:,0]*6.283+t*.25; rr=.35+2.6*E[:,1]**.7; P=np.stack([np.cos(an)*rr,-1.+np.sin(an)*rr,life*3.2],1); k=np.sin(np.pi*life)*bb; spark(P,np.array([[.25,1.6,4.2]])*k[:,None]*.75,.004+.006*E[:,4],7)
    if fb:   # golden dust in the last light
        E=EM[:650]; life=(t*(.03+.05*E[:,3])+E[:,2])%1; P=np.stack([(E[:,0]-.5)*9+np.sin(t*.7+E[:,4]*20)*.4+t*.25,-4+E[:,1]*13,.1+life*4.5],1); k=np.sin(np.pi*life)*(.4+.6*np.sin(t*3+E[:,5]*40)**2); spark(P,np.array([[3.2,1.5,.42]])*k[:,None]*.55,.003+.006*E[:,4],6)
    if 41.5<=t<54.92:   # what is left of the army: falling ash, dying blue sparks
        n=int(900*ss(41.5,44,t)); E=EM[:n]; life=(t*(.045+.05*E[:,3])+E[:,2])%1; ctr_=C-Rm[:,2]*3.2; P=np.stack([ctr_[0]+(E[:,0]-.5)*7+np.sin(t*.9+E[:,4]*20)*.45,ctr_[1]+(E[:,1]-.5)*7,3.6-life*3.7],1); g_=(.07+.12*E[:,5])*(1.3 if 46<=t else 1.); spark(P,np.stack([g_*.95,g_,g_*1.12],1),.004+.008*E[:,4],6)
        s_=1-ss(45,49,t)
        if s_>0: E=BM; life=(t*(.10+.14*E[:,3])+E[:,2])%1; P=np.stack([(E[:,0]-.5)*13+np.sin(t*1.3+E[:,4]*20)*.5,-2+E[:,1]*16,life*7],1); k=np.sin(np.pi*life)*(.5+.5*np.sin(t*8+E[:,5]*40))*s_; spark(P,np.array([[.25,1.5,4.]])*k[:,None]*.9,.007+.010*E[:,4])
    im+=fx
    if 'tear' in d and t>31.75:   # tears: a bright bead and the wet line it leaves
        for j,q_ in enumerate(d['tear']):
            g_=float(ss(31.75+.35*j,33.0+.5*j,t))*(.120 if j else .145)
            if g_<.004: continue
            q_=np.array(q_); td=np.array(d['tdir']); up_=-td; a0=q_+td*.066+np.array([.030*(1 if j else -1)*0,0,0]); ps=[a0+td*g_*k_/9+np.array([math.sin(k_*.9)*.0025,0,0]) for k_ in range(10)]; x_,y_,z_=pr(np.array(ps)); pt=np.stack([x_,y_],1); S=fl*H/z_[0]; lay=np.zeros((H,W),np.float32); cv2.polylines(lay,[(pt*8).astype(np.int32)],False,1.,max(1,int(.0050*S)),cv2.LINE_AA,3); lay=cv2.GaussianBlur(lay,(0,0),.0015*S+.3); im+=lay[...,None]*np.array([.07,.115,.155],np.float32)
            bx,by=pt[-1]; lay=np.zeros((H,W),np.float32); cv2.ellipse(lay,(int(bx),int(by)),(int(.0062*S),int(.0095*S)),0,0,360,1.,-1,cv2.LINE_AA); im=im*(1-.25*lay[...,None])+lay[...,None]*np.array([.09,.15,.21],np.float32); cv2.circle(im,(int(bx-.002*S),int(by-.004*S)),max(1,int(.0030*S)),(1.6,1.8,2.),-1,cv2.LINE_AA)
    # --- shockwave + energy arcs from the symbol
    hx,hy,hz=pr(np.array([d['hand2'] if 'hand2' in d else d.get('slam') if t>=SLAM and 'slam' in d else d['hand']])); hx,hy,hz=hx[0],hy[0],hz[0]; rd_='hand2' in d
    if SLAM<=t<41.9 and hz>0:
        u=(t-SLAM)*1.3; Yy,Xx=np.mgrid[0:H,0:W].astype(np.float32); q=np.hypot(Xx-hx,Yy-hy)/H; rw=u*1.35; ring=np.exp(-((q-rw)/(.018+.05*u))**2)*math.exp(-u*2.2); im+=ring[...,None]*np.array([.35,1.3,3.2],np.float32); im+=np.exp(-q*3.5)[...,None]*np.array([.25,.9,2.2],np.float32)*math.exp(-u*5)*2.2
    if hz>0 and (39.4<=t<43.1 or 14.9<=t<16.02 or 50.0<=t<51.72):
        rn=np.random.default_rng(int(t*12)); al=.8 if not rd_ else 1.1*math.exp(-abs(t-50.35)*1.2)+.25; arc=np.zeros((H,W),np.float32); S=fl*H/hz
        for j in range(5):
            th=rn.uniform(0,6.28); p=[(hx+math.cos(th)*.05*S,hy+math.sin(th)*.05*S)]
            for k in range(7): th+=rn.uniform(-.8,.8); p.append((p[-1][0]+math.cos(th)*.020*S,p[-1][1]+math.sin(th)*.020*S))
            cv2.polylines(arc,[(np.array(p)*8).astype(np.int32)],False,1.,max(1,int(.0022*S)),cv2.LINE_AA,3)
        arc*=(Z>hz-.2); im+=arc[...,None]*np.array((4.5,.5,.25) if rd_ else (.7,2.2,4.5),np.float32)*float(al)
    if d.get('ey',0)>.02:   # the king opens his eyes
        for q_ in d['geye']:
            x_,y_,z_=pr(np.array([q_])); Yy,Xx=np.mgrid[0:H,0:W].astype(np.float32); im+=((np.exp(-np.abs(Yy-y_[0])/(.0022*H))*np.exp(-np.abs(Xx-x_[0])/(.13*W))*.55+np.exp(-np.hypot(Xx-x_[0],Yy-y_[0])/(.017*H))*.40)*d['ey'])[...,None]*np.array([2.4,.20,.06],np.float32)
    # --- lightning bolts in the sky
    for b,k in BOLTS:
        u=t-b
        if 0<=u<.30 and (u%.11<.07):
            rn=np.random.default_rng(int(b*100)); az=rn.choice([-1,1])*rn.uniform(.12,.42); lay=np.zeros((H,W),np.float32)
            def branch(p,dr,n,wd):
                for _ in range(n):
                    q=p+np.array([dr+rn.uniform(-9,9),0,-rn.uniform(5,11)]); s_=pr(np.array([p,q]));
                    if s_[2].min()>0 and max(abs(s_[0]).max(),abs(s_[1]).max())<9000: cv2.line(lay,(int(s_[0][0]*8),int(s_[1][0]*8)),(int(s_[0][1]*8),int(s_[1][1]*8)),1.,max(1,int(wd*K)),cv2.LINE_AA,3)
                    if wd>2 and rn.random()<.3: branch(q.copy(),rn.uniform(-9,9),rn.integers(3,8),1)
                    p=q
            branch(np.array([C[0]+math.tan(az)*300,C[1]+300,235.]),0,24,4); lay*=(Z>230); im+=lay[...,None]*np.array([3.2,3.8,6.],np.float32)*k
    # --- bloom / halation
    s2=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.minimum(np.maximum(s2-.75,0),9); gl=0
    for sg,wt in((2.2,.30),(7,.20),(22,.14),(60,.075)): gl=gl+cv2.GaussianBlur(hi,(0,0),sg*K)*wt
    im+=cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR)
    # --- impact frames: radial blur + chroma
    imp=max([0]+[a_*max(0,1-(t-b)/l) for b,a_,l in((2.6,.5,.3),(3.72,1.,.4),(18.0,.6,.4),(37.5,.7,.5),(38.1,.8,.5),(39.7,.8,.5),(41.0,1.2,.7),(50.3,.7,.35),(52.5,.7,.3),(57.3,.9,.4)) if 0<=t-b<l]); zz_=.55*math.exp(-((t-1.5)/.55)**2)*(.7<t<2.5); imp=max(imp,zz_)
    if imp>.02:
        sm=cv2.resize(im,(W//2,H//2)); ac=sm.copy()
        for k in range(1,7): s_=1+k*.011*imp; ac+=cv2.warpAffine(sm,np.array([[s_,0,(1-s_)*W/4],[0,s_,(1-s_)*H/4]]),(W//2,H//2),borderMode=cv2.BORDER_REPLICATE)
        ac=cv2.resize(ac/7,(W,H)); Yy,Xx=np.mgrid[0:H,0:W].astype(np.float32); m=np.clip(np.hypot((Xx/W-.5)*1.3,Yy/H-.5)*2.4-.15,0,1)[...,None]*min(1,imp*1.5); im=im*(1-m)+ac*m
        s_=1+.007*imp; im[...,0]=cv2.warpAffine(im[...,0],np.array([[s_,0,(1-s_)*W/2],[0,s_,(1-s_)*H/2]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    # --- grade
    ex=1.75*(1+.10*bl); x=im*ex
    if 3.7<=t<8 or 10.42<=t<13.05 or 37.1<=t<39.32: x*=1.45 if t<5.52 else 1.25
    if fb: x*=.92
    if 46<=t<48.72: x*=1.25
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1); lu=(x@np.array([.3,.59,.11],np.float32))[...,None]; x=lu+(x-lu)*1.12
    x+=np.array([-.004,.004,.016],np.float32)*(1-lu)**3; Yy,Xx=np.mgrid[0:H,0:W].astype(np.float32); x*=(1-.42*np.clip(np.hypot((Xx/W-.5)*1.15,Yy/H-.5)*1.45,0,1)**2.6)[...,None]
    fd=1.
    if 3.45<=t<3.7: fd=1-.75*float(ss(3.45,3.68,t))
    for c in(10.42,46.0,48.72):
        if abs(t-c)<.13: fd=min(fd,.25+.75*abs(t-c)/.13)   # quick dips
    x=np.clip(x*fd,0,1)
    for c,a_,z_,cl in((3.70,.0,.16,(.8,.9,1.)),(18.0,.55,.45,(1.,.80,.42)),(27.6,.28,.55,(.62,.86,1.)),(41.0,.0,.30,(.75,.92,1.)),(57.3,.0,.10,(.55,.08,.04))):   # flashes into and out of light
        k=float(ss(c-a_,c,t)) if c-a_<=t<c else max(0,1-(t-c)/z_)**1.6 if c<=t<c+z_ else 0
        if k>0: x=x+(1-x)*np.array(cl)*k*.95
    x=np.clip(x,0,1)**(1/2.2)*.985+.004+np.random.default_rng(int(t*24)).standard_normal((H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None]*.010
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def card(t):
    im=Image.new('RGB',(W,H),(0,0,0)); u=t-58.65
    if u<0: return np.array(im)
    f=ImageFont.truetype(A.fonts+'/CinzelDeco.ttf',int(150*K*(1+.02*u))); d=ImageDraw.Draw(im); s='PART 3?'; b=d.textbbox((0,0),s,font=f); x=(W-b[2]+b[0])/2-b[0]; y=H*.43
    lay=Image.new('RGB',(W,H)); ImageDraw.Draw(lay).text((x,y),s,font=f,fill=(190,14,10)); a=np.array(lay).astype(np.float32); a=a+cv2.GaussianBlur(a,(0,0),26*K)*1.3+cv2.GaussianBlur(a,(0,0),9*K)*.7
    im2=Image.new('RGB',(W,H)); ImageDraw.Draw(im2).text((x,y),s,font=f,fill=(250,236,228)); q=np.array(im2).astype(np.float32); m=q.max(2,keepdims=True)/250; a=a*(1-m)+q
    ef=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109); ei=Image.new('RGBA',(140,130),(0,0,0,0)); ImageDraw.Draw(ei).text((2,2),'👀',font=ef,embedded_color=True); ei=ei.crop(ei.getbbox()); sz=int(190*K); ei=ei.resize((sz,int(sz*ei.height/ei.width)),Image.LANCZOS); pop=float(ss(.25,.42,u))
    a*=float(ss(0,.18,u)); e=np.array(ei).astype(np.float32); ey=int(H*.55); ex=(W-sz)//2; al=e[...,3:]/255*pop; rg=a[ey:ey+e.shape[0],ex:ex+sz]; rg[:]=rg*(1-al)+e[...,:3]*al
    return np.clip(a,0,255).astype(np.uint8)
def get(fr):
    t=fr/FPS
    return np.zeros((H,W,3),np.uint8) if 58.25<=t<58.65 else card(t) if t>=58.65 else frame(f'{A.src}/{fr:05d}.exr',t)
if __name__=='__main__':
    if A.times:
        os.makedirs(A.out,exist_ok=True)
        for s in A.times.split(','): fr=round(float(s)*FPS); cv2.imwrite(f'{A.out}/{fr:05d}.jpg',get(fr)[...,::-1],[1,92])
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-threads',str(A.threads),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',A.out],stdin=subprocess.PIPE)
        for fr in range(*A.range): p.stdin.write(get(fr).tobytes())
        p.stdin.close(); sys.exit(p.wait())
