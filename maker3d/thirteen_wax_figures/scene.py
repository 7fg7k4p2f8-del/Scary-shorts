"""Thirteen wax figures: long museum hall at night (figures on both sides, doors and clock at the end), a pillar near the entrance, the boss's office at x=60.
Hall x -2.3..2.3, y -4..12. Figures at x=+-1.55 on plinths of .26 m, y = 1+1.5k. Metres."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess, cv2
from contextlib import contextmanager
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; pi=math.pi; OX=60.; TMP='/tmp/r3'
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
# ---------- materials
marW=mat('marW','#b9b09c',.16,'#d8d0bd',2.2,coat=.5); marB=mat('marB','#15130f',.14,'#2a2520',2.6,coat=.5); wallr=mat('wallr','#6b1f25',.7,'#842a30',5,.12,40); wood=mat('wood','#2e1a10',.42,'#4a2c1a',3,.2,16,stretch=(6,6,.6),coat=.25); woodh=mat('woodh','#2e1a10',.42,'#4a2c1a',3,.2,16,stretch=(.6,6,6),coat=.25); plin=mat('plin','#191512',.35,'#28211b',4,coat=.4); brass=mat('brass','#c99a45',.28,metal=1); goldm=mat('goldm','#e2b04a',.22,metal=1); velvet=mat('velvet','#7a0f16',.85,'#94161f',9,sheen=.1); band=mat('band','#a01218',.85,'#7d0d14',30,.2,60); carpet=mat('carpet','#5c1015',.95,'#74181d',12,.4,70); ink=mat('ink','#140c05',.6); stonep=mat('stonep','#9b9484',.35,'#b9b2a2',2.4,.08,10); ceil=mat('ceil','#1c1614',.9); whitem=mat('whitem','#ece7da',.8,'#ddd6c6',8,.3,50); redm=mat('redm','#c40d12',.25,coat=.8); blackm=mat('blackm','#0b0b0d',.5); face_=mat('face_','#efe6cf',.5,emit=.25); screw=mat('screw','#050403',.9); exitm=mat('exitm','#25d06a',.4,emit=2.2); silver=mat('silver','#c9ccd2',.25,metal=1); shade=mat('shade','#1f5a3c',.4,emit=.5); paper=mat('paper','#d9ceb0',.85); phg=mat('phg','#8fc4ff',.4,emit=2.4); lens=mat('lens','#fff3d0',.3,emit=9); jew=mat('jew','#b00f2a',.1,coat=1)
tearm=mat('tearm','#eaf4ff',.03,coat=1); tearm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.30; tearm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.8,.9,1,1); tearm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.06
def light(kind,p,e,c,r=.05,ang=60,rot=(0,0,0)):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.7
    o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=rot; s.collection.objects.link(o); return o
def cyl(x,y,z0,z1,r0,r1,m,par=None,n=32,sm=True):
    v=[(x+r*math.cos(2*pi*j/n),y+r*math.sin(2*pi*j/n),z) for z,r in((z0,r0),(z1,r1)) for j in range(n)]; o=new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n,2*n)),tuple(range(n))[::-1]],m,False,par)
    o.data.polygons.foreach_set('use_smooth',[sm]*n+[False]*2); return o
FNT=bpy.data.fonts.load(subprocess.check_output(['fc-match','-f','%{file}','Crimson Text:bold'],text=True))
def text(t,size,loc,rot,m,par=None,ext=.0006):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=FNT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); s.collection.objects.link(o); o.parent=par; return o
# ---------- hall
PY=lambda k:1+1.5*k; W_=2.05; Y1=12.; ZC=3.7
with part('hall'):
    for i in range(-4,5):
        for j in range(-8,24):
            x,y=i*.58,j*.58+.3
            if abs(x)<2.6 and y<Y1+.2: B(x-.289,x+.289,y-.289,y+.289,-.05,0,marW if(i+j)%2 else marB,.004,seg=1)
    B(-.50,.50,-3.6,Y1-.4,0,.014,carpet,.005)
    for sd in(-1,1):
        x=sd*W_; B(min(x,x+sd*.1),max(x,x+sd*.1),-4.2,Y1,0,ZC,wallr,0); B(min(x,x-sd*.04),max(x,x-sd*.04),-4.2,Y1,0,.95,wood,.005); B(min(x,x-sd*.07),max(x,x-sd*.07),-4.2,Y1,.95,1.02,wood,.012); B(min(x,x-sd*.12),max(x,x-sd*.12),-4.2,Y1,ZC-.18,ZC,wood,.02)
        for k in range(-3,8):      # flat pilasters and golden frames between the figures
            y=PY(k)-.75; B(min(x,x-sd*.11),max(x,x-sd*.11),y-.10,y+.10,0,ZC-.15,wood,.012); B(min(x,x-sd*.15),max(x,x-sd*.15),y-.13,y+.13,ZC-.5,ZC-.36,goldm,.01)
            if k<7:
                y=PY(k); f0,f1,z0,z1=y-.42,y+.42,1.35,2.75
                for a,b,c,d in((f0,f1,z0-.05,z0),(f0,f1,z1,z1+.05),(f0-.05,f0,z0-.05,z1+.05),(f1,f1+.05,z0-.05,z1+.05)): B(min(x,x-sd*.05),max(x,x-sd*.05),a,b,c,d,goldm,.01)
    B(-2.5,2.5,-4.3,Y1+.1,ZC,ZC+.1,ceil,0); [B(-2.05,2.05,PY(k)-.83,PY(k)-.67,ZC-.16,ZC,woodh,.01) for k in range(-3,8)]
    B(-2.5,2.5,-4.3,-4.2,0,ZC,wallr,0); B(-1,1,-4.2,-4.12,0,2.6,wood,.02)
    # doors at the end
    B(-2.5,2.5,Y1,Y1+.1,0,ZC,wallr,0); B(-1.02,-.9,Y1-.1,Y1,0,2.55,wood,.01); B(.9,1.02,Y1-.1,Y1,0,2.55,wood,.01); B(-1.02,1.02,Y1-.1,Y1,2.45,2.6,wood,.01)
    # ropes in front of the plinths
    for sd in(-1,1):
        for k in range(8):
            y=PY(k)-.75; x=sd*.70; cyl(x,y,0,.03,.12,.11,brass); rod((x,y,0),(x,y,.80),.016,brass,n=10); ball(x,y,.83,.032,brass,n=14)
            if k<7:
                P=[(x,y+1.5*u,.74-.62*u*(1-u)) for u in np.linspace(0,1,9)]; [rod(a,b,.019,velvet,n=8) for a,b in zip(P,P[1:])]
with part('exit'): B(-.24,.24,Y1-.13,Y1-.08,2.66,2.84,blackm,.01); text('EXIT',.17,(0,Y1-.135,2.75),(pi/2,0,0),exitm)
with part('ddoor'):
    for sd in(-1,1):
        g=O[f'dd{sd}']=group(f'dd{sd}',(sd*.9,Y1-.05,0)); B(min(0,-sd*.895),max(0,-sd*.895),-.03,.03,.01,2.45,wood,.006,g)
        for z0,z1 in((.2,1.0),(1.25,2.25)): B(min(-sd*.15,-sd*.75),max(-sd*.15,-sd*.75),-.045,-.03,z0,z1,wood,.012,g)
        rod((-sd*.80,-.10,.95),(-sd*.80,-.10,1.30),.014,brass,g,n=10); [rod((-sd*.80,-.03,z),(-sd*.80,-.10,z),.010,brass,g,n=8) for z in(.98,1.27)]
with part('clock'):
    g=O['clock']=group('clock',(0,Y1-.12,3.18)); o=cyl(0,0,-.03,.03,.36,.36,brass,g,48); o.rotation_euler=(pi/2,0,0); o=cyl(0,0,.03,.036,.32,.32,face_,g,48); o.rotation_euler=(pi/2,0,0)
    for i in range(12): a=i*pi/6; l=.05 if i%3==0 else .028; rod((.29*math.sin(a),-.040,.29*math.cos(a)),((.29-l)*math.sin(a),-.040,(.29-l)*math.cos(a)),.008,ink,g,n=6)
    for n,l,w in(('hh',.15,.014),('mh',.25,.009)): q=O[n]=group(n); q.parent=g; q.location=(0,-.05,0); rod((0,0,-.03),(0,0,l),w,ink,q,n=8)
with part('pillar'): cyl(1.0,-1.6,.18,3.3,.30,.27,stonep); cyl(1.0,-1.6,0,.18,.42,.38,stonep); cyl(1.0,-1.6,3.3,ZC,.30,.42,stonep)
# ---------- office of the boss
with part('office'):
    B(OX-2.5,OX+2.5,1.9,2.,0,3,wallr,0); B(OX-2.5,OX+2.5,-3,2,-.05,0,wood,0); B(OX-1.6,OX+1.6,1.55,1.9,0,.08,wood,.01)
    for z in(.5,1.0,1.5,2.0,2.5): B(OX-1.6,OX+1.6,1.5,1.9,z-.02,z+.02,wood,.005)
    for x in(-1.6,-.55,.55,1.6): B(OX+x-.03,OX+x+.03,1.5,1.9,0,2.6,wood,.005)
    q=np.random.default_rng(4); cols=[mat(f'bk{i}',c,.7) for i,c in enumerate(('#5b1a1a','#1f3a34','#2a2f4f','#6a4a22','#3a2a3a'))]
    for z in(.52,1.02,1.52,2.02):
        x=-1.55
        while x<1.5:
            w=q.uniform(.03,.06); h=q.uniform(.26,.40)
            if min(abs(x+.55),abs(x+w-.55),abs(x-.55))>.07 and not(z==1.52 and -.5<x<.5): B(OX+x,OX+x+w-.004,1.58,1.80,z,z+h,cols[q.integers(5)],.004,seg=1)
            x+=w
    B(OX-.8,OX+.8,-.55,.15,.72,.78,wood,.01); B(OX-.75,OX+.75,-.5,.1,0,.72,wood,.01); cyl(OX+.55,-.2,.78,.80,.09,.09,brass); rod((OX+.55,-.2,.8),(OX+.55,-.2,1.05),.010,brass); cyl(OX+.55,-.2,1.03,1.16,.15,.07,shade)
O['desk']=light('POINT',(OX+.45,-.30,.98),0,'#ffd08a',.08)
# ---------- people
H=PP.Human; C3=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)      # body axes -> blender axes
def V3(q): return Vector((q[0],-q[2],q[1]))
XP='expr/'+next(u for u,a in PP.M['expressions'].items() if a=='mouthPucker')
def marks(h):
    P=h.P; e=next(x for x in h.px if x[0]=='eyes'); r=e[3]['_REFS'].astype(int); w=e[3]['_REFW']; sc=[abs(P[a,k]-P[b,k])/z for k,(a,b,z) in enumerate(e[1]['scale'])]; V=(P[r]*w[...,None]).sum(1)+e[3]['_OFFS']*sc
    L_,R_=[(V[q].max(0)+V[q].min(0))/2 for q in(V[:,0]>0,V[:,0]<=0)]; m=PP.MO[XP]; n=m['count']; i=PP.u16(m['offset'],n,False); D=np.zeros_like(P); PP.morph(D,XP,1.); q=np.linalg.norm(D,axis=1); q=np.where(q>.6*q.max())[0]; M_=P[q].mean(0); M_[2]=P[q,2].max(); M_[0]=0
    c=P[(abs(P[:,0])<.012)&(P[:,1]>M_[1]+.012)&(P[:,1]<L_[1])]; N_=c[c[:,2].argmax()].copy(); N_[0]=0; top=P[:,1].max(); return dict(L=L_,R=R_,M=M_,N=N_,top=top)
def surf(h,x,y,off=0):       # front of the face or chest at (x,y)
    P=h.P; q=np.where((abs(P[:,0]-x)<.014)&(abs(P[:,1]-y)<.010))[0]; return np.array([x,y,P[q,2].max()+off])
def attach(h,g,bone):       # group that follows a bone; children in rest coordinates turned to blender axes: V3(p)
    b=PP.BI[bone]; R3=C3@h.Rw[b]@C3.T; t=V3(h.T[b])-Matrix(R3.tolist())@V3(h.J[b]); q=group('att'); q.parent=g; q.matrix_local=Matrix.Translation(t)@Matrix(R3.tolist()).to_4x4(); return q
def raster(h):       # texture-space map of body positions for the head
    f=f'{PP.D}/skins/{h.o["skin"]}_2k.webp'; im=cv2.imread(f); Hh,Ww=im.shape[:2]; T=PP.BODY['tri']; uv=PP.BODY['TEXCOORD_0']; P=h.P[h.mh]; y0=h.J[PP.BI['Head']][1]-.03; T=T[(P[T][:,:,1]>y0).all(1)&(P[T][:,:,2]>h.J[PP.BI['Head']][2]-.02).all(1)]; pos=np.full((Hh,Ww,3),np.nan,np.float32)
    for t in T:
        a=uv[t]*(Ww,Hh); x0,y0_=np.floor(a.min(0)).astype(int)-1; x1,y1=np.ceil(a.max(0)).astype(int)+2
        if x1-x0>400 or y1-y0_>400: continue
        X,Y=np.meshgrid(np.arange(max(0,x0),min(Ww,x1))+.5,np.arange(max(0,y0_),min(Hh,y1))+.5); d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9: continue
        u=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d; v=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d; w=1-u-v; k=(u>-.06)&(v>-.06)&(w>-.06); q=u[...,None]*P[t[0]]+v[...,None]*P[t[1]]+w[...,None]*P[t[2]]; r=pos[max(0,y0_):min(Hh,y1),max(0,x0):min(Ww,x1)]; r[k]=q[k]
    return im.astype(np.float32),pos
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def paint(h,name,kind,lip=(38,30,150)):       # wax make-up drawn on the skin (BGR)
    im,pos=raster(h); m=marks(h); ok=np.isfinite(pos[...,0]); p=np.nan_to_num(pos,nan=9.); x,y,z=p[...,0],p[...,1],p[...,2]; o=im.copy()
    def mix(a,c): 
        q=(np.clip(a,0,1)*ok)[...,None]; o[:]=o*(1-q)+np.float32(c)*q
    ey=(m['L'][1]+m['R'][1])/2; ex=abs(m['L'][0]); mx,my=0,m['M'][1]
    if kind=='clown':
        front=sst(m['M'][2]-.085,m['M'][2]-.055,z); mix(front*.94*sst(my-.075,my-.055,y),(236,240,244))
        for sg in(-1,1):
            dx=abs(x-sg*ex); mix(1-sst(.9,1.06,dx/.017+abs(y-ey-.006)/.050),(150,48,20)); mix(1-sst(.9,1.05,np.hypot(x-sg*(ex+.022),y-(ey-.048))/.017),(40,30,205))
        t=x/.052; yy=my-.002+.020*t*t; hw=.0165*np.sqrt(np.clip(1-t*t,0,1))+.002; mix((1-sst(.9,1.08,abs(y-yy)/hw))*(abs(t)<1.02),(22,14,190)); yy2=yy; mix((1-sst(0,.0022,abs(y-my-.012*t*t)))*(abs(t)<.92),(10,6,40))
    elif kind=='girl':
        mix(.5*(1-sst(.6,1.1,np.hypot((x-mx)/.0265,(y-my)/.0110)))*(z>m['M'][2]-.03),lip); [mix(.16*np.exp(-(((x-sg*(ex+.012))/.019)**2+((y-(ey-.040))/.015)**2)),(90,80,215)) for sg in(-1,1)]
    else:
        mix(np.full_like(x,.16),(196,214,240))
        for sg in(-1,1): mix((.12 if kind=='beard' else .36)*np.exp(-(((x-sg*(ex+.012))/.017)**2+((y-(ey-.040))/.014)**2)),(80,70,215))
        if kind=='f': mix(.85*(1-sst(.75,1.1,np.hypot((x-mx)/.0275,(y-my)/.0115)))*(z>m['M'][2]-.03),lip); [mix(.55*np.exp(-(((x-sg*ex)/.016)**2+((y-ey-.009)/.007)**2)),(120,70,60)) for sg in(-1,1)]
    if kind=='beard': q=np.hypot(x/.058,(y-(my-.012))/.050); lp=np.hypot(x/.026,(y-my)/.0095); mix(.80*(1-sst(.72,1.05,q))*sst(.9,1.25,lp)*(y<my+.026),(22,26,34))
    f=f'{TMP}/skin_{name}.jpg'; cv2.imwrite(f,np.clip(o,0,255),[1,95]); h.o['skin']=f
def waxy(g):
    for o in g.children:
        for m in (o.data.materials if o.data else ()):
            if m and m.name.startswith('skin'): I=m.node_tree.nodes['Principled BSDF'].inputs; I['Roughness'].default_value=.27; I['Coat Weight'].default_value=.35; I['Coat Roughness'].default_value=.18; I['Subsurface Weight'].default_value=.3
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,sc=1.,acc=None,wax=False):
    with part(n):
        g=Hu.build(n,pose,face,sc); g.location=loc; g.rotation_euler=(0,0,rz); O[n]=g
        if acc: acc(Hu,g)
    if wax: waxy(g)
    EY[n]=V3(Hu.Rw[PP.BI['Head']]@((marks_(Hu)['L']+marks_(Hu)['R'])/2-Hu.J[PP.BI['Head']])+Hu.T[PP.BI['Head']])*sc; return g
EY={}; _mk={}
def marks_(h):
    if id(h) not in _mk: _mk[id(h)]=marks(h)
    return _mk[id(h)]
L=PP.LEGS; ST=PP.STAND
A_=lambda l,r,**k: dict(dict(aim=dict(L),hand=dict(Left=l,Right=r),curl=dict(Left=.35,Right=.35)),**k)
rest=dict(aim=ST['aim'],curl=ST['curl'])
# accessories, all in rest coordinates of the head
def crown(h,g,r=.092,ht=.055,jw=True):
    q=attach(h,g,'Head'); m=marks_(h); c=V3((0,m['top']-.030,m['L'][2]-.075)); cyl(c.x,c.y,c.z,c.z+.022,r,r*1.02,goldm,q,40)
    for i in range(10): a=i*pi/5; x,y=c.x+r*math.cos(a),c.y+r*math.sin(a); rod((x,y,c.z+.01),(x*1.0+.012*math.cos(a),y+.012*math.sin(a),c.z+ht),.011,goldm,q,.003,n=8); ball(x+.012*math.cos(a),y+.012*math.sin(a),c.z+ht+.006,.009,jew if i%2 else goldm,par=q,n=10)
def tophat(h,g): q=attach(h,g,'Head'); m=marks_(h); c=V3((0,m['top']-.032,m['L'][2]-.078)); cyl(c.x,c.y,c.z,c.z+.010,.150,.150,blackm,q,40); cyl(c.x,c.y,c.z,c.z+.17,.096,.108,blackm,q,40); cyl(c.x,c.y,c.z+.01,c.z+.040,.099,.101,velvet,q,40)
def clownx(h,g):
    q=attach(h,g,'Head'); m=marks_(h); p=V3(m['N']+np.array([0,0,.006])); ball(p.x,p.y,p.z,.023,redm,par=q,n=24)
    q=attach(h,g,'Spine2'); j=h.J[PP.BI['Neck']]; n=72; v=[]
    for r,dz in((.055,.03),(.135,.012),(.055,-.004)):
        for i in range(n): a=2*pi*i/n; w=.018*math.sin(a*14)*(r>.1); v.append(V3((r*1.1*math.cos(a),j[1]+.012+dz+w,j[2]+.018+r*math.sin(a))))
    new('ruff',v,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(2) for i in range(n)],whitem,True,q); [ball(*V3(surf(h,0,j[1]-.17-.12*i,.03)),.024,redm,par=q,n=16) for i in range(2)]
def pirate(h,g):
    collar(h,g,band,.092,.002,.010,.014)
    q=attach(h,g,'Head'); m=marks_(h); p=V3(m['L']+np.array([.002,.002,.016])); ball(p.x,p.y,p.z,.024,blackm,(1,.32,1.05),q,n=20)
    c=V3((0,m['top']-.052,m['L'][2]-.083)); o=ball(c.x,c.y,c.z,.101,band,(.86,1.10,.72),q,n=36); rod((c.x-.084,c.y+.05,c.z-.01),(c.x-.12,c.y+.12,c.z-.10),.018,band,q,.006)
    pts=[surf(h,x,y,.004) for x,y in((m['L'][0]-.02,m['L'][1]+.016),(0.,m['L'][1]+.034),(-.035,m['L'][1]+.048))]; [rod(V3(a),V3(b),.0028,blackm,q,n=6) for a,b in zip(pts,pts[1:])]
def collar(h,g,m,r1=.105,w=0.,z=0.,th=.022):
    q=attach(h,g,'Spine2'); j=h.J[PP.BI['Neck']]; n=48; P=[V3((r1*math.cos(2*pi*i/n),j[1]+.004+z-.030*math.sin(2*pi*i/n),j[2]+.022+r1*.95*math.sin(2*pi*i/n))) for i in range(n+1)]; [rod(a,b,th+w*(i%2),m,q,n=12) for i,(a,b) in enumerate(zip(P,P[1:]))]
def glasses(h,g):
    q=attach(h,g,'Head'); m=marks_(h)
    for e in(m['L'],m['R']): P=[V3(e+np.array([.024*math.cos(a),.020*math.sin(a)-.003,.026])) for a in np.linspace(0,2*pi,25)]; [rod(a,b,.0018,blackm,q,n=6) for a,b in zip(P,P[1:])]
    rod(V3(m['L']+np.array([-.024,0,.026])),V3(m['R']+np.array([.024,0,.026])),.0018,blackm,q,n=6); [rod(V3(e+np.array([sg*.024,0,.026])),V3(e+np.array([sg*.043,.004,-.07])),.0016,blackm,q,n=6) for e,sg in((m['L'],1),(m['R'],-1))]
def pearls(h,g):
    q=attach(h,g,'Spine2'); j=h.J[PP.BI['Neck']]
    for i in range(26): a=pi*(-.02+1.04*i/25); x=.075*math.cos(a); y=j[1]-.005-.055*math.sin(a); p=surf(h,x,y,.007) if abs(x)<.068 else np.array([x,y,j[2]+.02]); ball(*V3(p),.0062,whitem,par=q,n=10)
def badge(h,g):
    q=attach(h,g,'Spine2'); y=h.J[PP.BI['LeftArm']][1]-.10; p=surf(h,.078,y,.030); c=V3(p); B(c.x-.026,c.x+.026,c.y-.004,c.y+.004,c.z-.016,c.z+.016,mat('bdg','#e8bd55',.35,emit=.12),.003,q); text('GUARD',.014,(c.x,c.y-.0045,c.z),(pi/2,0,0),ink,q)
def tears(h,g):
    q=attach(h,g,'Head'); m=marks_(h)
    for e,sg,k in((m['L'],1,.052),(m['R'],-1,.036)):
        P=[surf(h,e[0]+sg*.004,e[1]-.014-k*u,.0005) for u in np.linspace(0,1,7)]; [rod(V3(a),V3(b),.0012,tearm,q,n=6) for a,b in zip(P,P[1:])]; p=V3(P[-1]); ball(p.x,p.y,p.z,.0031,tearm,(1,.7,1.35),q,n=14)
# the twelve
young,old,mid='young','old','middleage'
def W(k,g,skin,hair,hc,clothes,colors={},age=.15,kind=None,**kw):
    r='african' if 'african' in skin else 'asian' if 'asian' in skin else 'caucasian'; h=H(gender=g,age=age,skin=skin,hair=hair,hairColor=hc,clothes=clothes,colors=colors,african=r=='african',asian=r=='asian',caucasian=r=='caucasian',eyebrowColor=kw.pop('eb',hc),**kw); paint(h,k,kind or('m' if g else 'f')); return h
FIG=[  # name, side, row, human, pose, accessory, plate
 ('queen',-1,0,W('queen',0,'middleage_caucasian_female','rehmanpolanski_hair_bun_brown','#8a4a24',['gown01'],{'gown01':'#7a1322'},.4),A_(((.03,1.0,.22),(.8,-.4,-.4)),((-.03,1.02,.24),(-.8,-.4,-.4))),lambda h,g:(crown(h,g,.082),pearls(h,g)),'THE QUEEN'),
 ('clown',-1,1,W('clown',1,'middleage_caucasian_male','afro01','#e8481a',['male_worksuit01','shoes02'],{},.3,'clown',eb='#1a1008',weight=.6),A_(((.42,1.22,.30),(.6,-.8,0)),((-.20,.92,.18),(-.8,-.3,-.5)),curl=dict(Left=.1,Right=.4)),clownx,'THE CLOWN'),
 ('prof',-1,2,W('prof',1,'old_asian_male','short04','#d9d6d0',['toigo_male_double-breasted_suit','shoes02'],{},.8),A_(((.06,1.12,.26),(.8,-.5,-.2)),((-.10,.98,.22),(-.8,-.4,-.4))),glasses,'THE PROFESSOR'),
 ('diva',-1,3,W('diva',0,'young_african_female','rehmanpolanski_hair_bun_brown','#1c100a',['toigo_halter_dress_with_fluted_skirt'],{},.2),A_(((.38,1.30,.30),(.5,-.8,0)),((-.38,1.26,.30),(-.5,-.8,0)),curl=dict(Left=.1,Right=.1)),pearls,'THE DIVA'),
 ('judge',-1,4,W('judge',1,'old_caucasian_male','toigo_curled_under_bob','#e9e6df',['jalabiya01','shoes02'],{'jalabiya01':'#17171c'},.75,eb='#cfcac0'),A_(((.05,1.02,.26),(.8,-.4,-.4)),((-.05,1.05,.28),(-.8,-.4,-.4))),lambda h,g:collar(h,g,whitem,.092,.003,.012),'THE JUDGE'),
 ('bride',-1,5,W('bride',0,'young_caucasian_female','long01','#c79a56',['gown01'],{'gown01':'#efeae0'},.08),A_(((.03,1.04,.24),(.8,-.4,-.4)),((-.03,1.02,.24),(-.8,-.4,-.4))),None,'THE BRIDE'),
 ('king',1,0,W('king',1,'old_african_male','short04','#d8d4cc',['jalabiya01','shoes02'],{'jalabiya01':'#4a1d6e'},.7,weight=.65,eb='#8a857c'),A_(((.20,.96,.14),(.9,-.2,-.5)),((-.16,1.12,.28),(-.8,-.4,-.3))),lambda h,g:(crown(h,g,.098,.07),collar(h,g,whitem,.112,.004)),'THE KING'),
 ('pirate',1,1,W('pirate',1,'middleage_caucasian_male','long01','#17100c',['jalabiya01','shoes02'],{'jalabiya01':'#3a2616'},.45,'beard',muscle=.8,weight=.6),A_(((.20,.95,.12),(.9,-.2,-.5)),((-.30,1.30,.34),(-.6,-.8,0)),curl=dict(Left=.4,Right=.75)),pirate,'THE PIRATE'),
 ('jazz',1,2,W('jazz',0,'young_african_female','braid01','#0d0a0a',['toigo_strapless_ruffle_top_dress','shoes02'],{},.12),A_(((.20,.95,.10),(.9,-.2,-.5)),((-.10,1.30,.28),(-.8,-.5,-.2)),curl=dict(Left=.3,Right=.7)),pearls,'THE SINGER'),
 ('magic',1,4,W('magic',1,'young_asian_male','short02','#0d0a0a',['toigo_suit_with_dinner_jacket','shoes02'],{},.2),A_(((.36,1.24,.34),(.6,-.8,0)),((-.20,1.0,.22),(-.8,-.4,-.4)),curl=dict(Left=.05,Right=.4)),tophat,'THE MAGICIAN'),
 ('gran',1,5,W('gran',0,'old_caucasian_female','rehmanpolanski_hair_bun_brown','#dcd8d2',['dress_maxi01','shoes02'],{'dress_maxi01':'#4c5a3a'},.85,eb='#b5b0a8'),A_(((.05,.98,.24),(.8,-.4,-.4)),((-.05,1.0,.26),(-.8,-.4,-.4))),lambda h,g:(glasses(h,g),pearls(h,g)),'THE GRANDMOTHER'),
 ('star',1,6,W('star',0,'young_caucasian_female2','toigo_blunt_bob','#e6cf96',['toigo_female_suit_2','shoes02'],{},.15,eb='#8a6a3a'),A_(((.20,.95,.10),(.9,-.2,-.5)),((-.36,1.30,.30),(-.5,-.8,0)),curl=dict(Left=.3,Right=.15)),None,'THE FILM STAR')]
PH=.26; TG=(0.,-2.6); XF=1.28; HATP=(XF,PY(3)); POS={}
def spot(n,x,y,rz):
    O['sp_'+n]=o=light('SPOT',(x*.45,y-.55,ZC-.2),0,'#ffd9a0',.10,44); d=Vector((x,y,1.15))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def plinth(n,x,y,plate,rz):
    with part('pl_'+n):
        cyl(x,y,0,PH-.03,.44,.42,plin,n=48); cyl(x,y,PH-.03,PH,.45,.45,plin,n=48); g=O['pl_'+n]=group('pl_'+n,(x,y,.125)); g.rotation_euler=(0,0,rz)
        if plate: B(-.17,.17,-.445,-.428,-.045,.045,brass,.004,g); text(plate,.056 if len(plate)<12 else .040,(0,-.4465,0),(pi/2,0,0),ink,g,.0004)
        else: [ball(sx*.15,-.430,0,.007,screw,(1,.4,1),g,n=10) for sx in(-1,1)]; B(-.17,.17,-.436,-.428,-.045,.045,mat('ghost','#3a322a',.7),.002,g)
def yaw_to(x,y,rz,t=TG):      # how far the head must turn (positive = to the person's left)
    a=math.atan2(t[0]-x,-(t[1]-y)); d=(a-rz+pi)%(2*pi)-pi; return max(-78,min(78,math.degrees(d)))
def turned(pose,w): p=dict(pose); p['turn']={**pose.get('turn',{}),'Spine2':((0,1,0),w*.12),'Neck':((0,1,0),w*.36),'Head':((0,1,0),w*.46)}; p['gaze']=(max(-28,min(28,w*.3)),0); return p
calm=dict(mouthSmile=.25,browOuterUpLeft=.15,browOuterUpRight=.15); grin=dict(mouthSmile=1.,eyeWideLeft=.75,eyeWideRight=.75,browInnerUpLeft=.15,browDownRight=.35,browDownLeft=.35,mouthStretch=.25)
RUN=[dict(LeftUpLeg=(.05,-.8,.6*a),LeftLeg=(.02,-.95,-.25 if a>0 else -.9),RightUpLeg=(-.05,-.8,-.6*a),RightLeg=(-.02,-.95,-.25 if a<0 else -.9)) for a in(1,-1)]
RN=['clown','king','judge','pirate','magic','queen','prof','star']
def reach(i,k): return dict(aim=dict(RUN[i]),hand=dict(Left=((.16+.05*(k%2),1.38+.1*i,.62),(.8,-.5,0)),Right=((-.18,1.48-.1*i,.60),(-.8,-.5,0))),turn={'Spine':((1,0,0),14),'Neck':((1,0,0),-8),'Head':((0,0,1),(-1)**k*10)},curl=dict(Left=.3,Right=.3))
for k,(n,sd,row,h,pose,acc,plate) in enumerate(FIG):
    x,y=sd*XF,PY(row); rz=-sd*math.radians(62); POS[n]=(x,y,PH,rz); plinth(n,x,y,plate,rz); spot(n,x,y,rz); w=yaw_to(x,y,rz)
    man(n,h,pose,calm,(x,y,PH),rz,acc=acc,wax=True); man(n+'T',h,turned(pose,w),grin,(x,y,PH),rz,acc=acc)
    man(n+'S',h,pose,grin,(x,y,PH),rz,acc=acc)
    if n in RN: [man(f'{n}R{i}',h,reach(i,k),dict(grin,jawOpen=.25),acc=acc) for i in(0,1)]
h=dict((f[0],f) for f in FIG)['clown']; man('clownG',h[3],dict(turned(h[4],0),gaze=(-26,0)),calm,POS['clown'][:3],POS['clown'][3],acc=clownx); man('clown1',h[3],turned(h[4],-48),dict(calm,mouthSmile=.6,eyeWideLeft=.4,eyeWideRight=.4),POS['clown'][:3],POS['clown'][3],acc=clownx)
NAMES=[f[0] for f in FIG]
# the man in the hat (the old guard)
HX,HY=HATP; HRZ=-math.radians(62); POS['hat']=(HX,HY,PH,HRZ); plinth('hat',HX,HY,None,HRZ); spot('hat',HX,HY,HRZ)
MANH=H(gender=1,age=.38,skin='middleage_caucasian_male',hair='short01',hairColor='#4a3a2c',eyebrowColor='#3a2c20',eyes='grey',clothes=['male_elegantsuit01','shoes02','fedora01'],colors={'fedora01':'#d6dae2'})
MANB=H(gender=1,age=.38,skin='middleage_caucasian_male',hair='short01',hairColor='#4a3a2c',eyebrowColor='#3a2c20',eyes='grey',clothes=['male_elegantsuit01','shoes02'])
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.8,eyeWideRight=.8,mouthFrown=.35); shock=dict(fear,browOuterUpLeft=.8,browOuterUpRight=.8,eyeWideLeft=1,eyeWideRight=1,mouthFrown=0); sad=dict(browInnerUpLeft=1,browInnerUpRight=1,mouthFrown=.6,eyeSquintLeft=.25,eyeSquintRight=.25)
hp=A_(((.22,.92,.10),(.9,-.2,-.5)),((-.22,.92,.10),(-.9,-.2,-.5)))
hatp=lambda n,pose,f,acc=None:man(n,MANH,pose,f,(HX,HY,PH),HRZ,acc=acc)
hatp('hat0',hp,{}); hatp('hat1',dict(hp,turn={'Spine1':((1,0,0),-3)},root=(0,.004,0)),dict(jawOpen=.10,nostrilFlareLeft=1,nostrilFlareRight=1)); hatp('hatTear',dict(hp,gaze=(-20,-6)),sad,tears); hatp('hatG',dict(hp,gaze=(-24,-6)),{})
[hatp(f'hatTk{i}',dict(hp,gaze=(-20,-8),turn={'Neck':((1,0,0),6),'Head':((0,1,0),-10)}),dict(sad,jawOpen=j,mouthFrown=.3,eyeWideLeft=.5,eyeWideRight=.5),tears) for i,j in enumerate((.06,.30))]
give=dict(aim=dict(L),hand=dict(Left=((.13,1.47,.42),(.8,-.6,0)),Right=((-.13,1.47,.42),(-.8,-.6,0))),turn={'Neck':((1,0,0),10)},curl=dict(Left=.35,Right=.35))
man('manGive',MANB,give,dict(shock,jawOpen=.2)); [man(f'manPl{i}',MANB,dict(aim=dict(ST['aim']),hand=dict(Right=((-.06,1.36,.34),(-.8,-.6,-.2))),turn={'Spine':((1,0,0),6),'Neck':((1,0,0),6)},curl=dict(Left=.4,Right=.2)),dict(shock,jawOpen=j,browDownLeft=.3,browDownRight=.3)) for i,j in enumerate((.08,.36))]
def run_arms(i): a=1 if i==0 else -1; return dict(aim=dict(RUN[i],LeftArm=(.25,-.9,-.5*a),LeftForeArm=(-.1,-.1,1),RightArm=(-.25,-.9,.5*a),RightForeArm=(.1,-.1,1)),turn={'Spine':((1,0,0),14)},curl=dict(Left=.8,Right=.8))
[man(f'manRun{i}',MANB,run_arms(i),dict(shock,jawOpen=.35)) for i in(0,1)]
# the girl
GC=['male_casualsuit01','shoes02']; GT={'male_casualsuit01':'#9fb4ff'}
gk=dict(gender=0,age=.10,asian=1,caucasian=0,muscle=.4,weight=.42,skin='young_asian_female',hairColor='#1a1210',eyebrowColor='#17100c',eyes='brown')
GIRL=H(hair='toigo_blunt_bob_with_bangs',clothes=GC,colors=GT,**gk); GHAT=H(hair='toigo_blunt_bob_with_bangs',clothes=GC+['fedora01'],colors=dict(GT,fedora01='#d6dae2'),**gk)
[paint(h_,'girl'+str(i_),'girl',(70,60,165)) for i_,h_ in enumerate((GIRL,GHAT))]
_m=marks(GHAT); GHAT.cut=_m['L'][1]+.058
def ear(h): m=marks_(h); return (-.112,m['M'][1]-.075,m['L'][2]-.030)
def torch(h,g): 
    a,b=V3(h.joint('RightHand')),V3(h.joint('RightHandMiddle1')); f=V3(h.Rw[PP.BI['RightForeArm']]@(h.E[PP.BI['RightForeArm']]-h.J[PP.BI['RightForeArm']])).normalized(); p=b+Vector((0,-.02,-.025)); rod(p-f*.07,p+f*.10,.017,blackm,g,n=14); rod(p+f*.09,p+f*.135,.020,blackm,g,.029,n=16); ball(*(p+f*.150),.021,lens,par=g,n=16)
def phone(h,g):
    q=attach(h,g,'Head'); m=marks_(h); c=V3((-.090,m['M'][1]+.035,m['L'][2]-.055)); o=B(-.006,.006,-.036,.036,-.078,.078,blackm,.004,q); o.location=c; o.rotation_euler=(math.radians(-24),0,math.radians(8)); o2=B(.0055,.0075,-.030,.030,-.068,.068,phg,.002,o)
def gA(h,g): badge(h,g)
def gT(h,g): badge(h,g); torch(h,g)
def gP(h,g): badge(h,g); phone(h,g)
TH=dict(Right=((-.20,1.10,.36),(-.8,-.6,-.3)))
def gs(turn=0,nod=0,lean=0,hand=TH,**k): return dict(dict(aim=ST['aim'],curl=dict(Left=.4,Right=.9),hand=hand,turn={'Spine':((1,0,0),lean),'Neck':((0,1,0),turn*.5),'Head':((0,1,0),turn*.5)} if not nod else {'Spine':((1,0,0),lean),'Neck':((1,0,0),nod*.5),'Head':((1,0,0),nod*.5)}),**k)
man('gCount',GIRL,gs(18,gaze=(12,2)),dict(browInnerUpLeft=.4,browInnerUpRight=.4,jawOpen=.12),acc=gT); man('gGasp',GIRL,gs(0,0,-3),dict(shock,jawOpen=.42),acc=gT); man('gHappy',GIRL,gs(-8),dict(mouthSmile=.7,browOuterUpLeft=.3,browOuterUpRight=.3),acc=gT); man('gDoubt',GIRL,gs(-10),dict(browDownLeft=.5,browOuterUpRight=.6,mouthLeft=.2),acc=gT)
man('gStiff',GIRL,gs(0,gaze=(24,0)),dict(fear,mouthPress=.5),acc=gT); man('gFake',GIRL,gs(0,gaze=(-22,2)),dict(browInnerUpLeft=.9,browInnerUpRight=.9,mouthPucker=.9,eyeWideLeft=.7,eyeWideRight=.7),acc=gT); man('gSee',GIRL,gs(0,0,4),dict(shock,jawOpen=.2),acc=gT)
def walk(i): a=1 if i==0 else -1; return dict(aim=dict(ST['aim'],LeftUpLeg=(.04,-1,.36*a),LeftLeg=(.02,-1,.12*a-.18),RightUpLeg=(-.04,-1,-.36*a),RightLeg=(-.02,-1,-.12*a-.18),LeftArm=(.14,-1,-.3*a),LeftForeArm=(.06,-1,.1)),hand=TH,curl=dict(Left=.4,Right=.9),gaze=(20*a,0))
[man(f'gW{i}',GIRL,walk(i),dict(browInnerUpLeft=.9,browInnerUpRight=.9,mouthPucker=.9,eyeWideLeft=.6,eyeWideRight=.6),acc=gT) for i in(0,1)]
UPH=dict(ST['aim'],RightHand=(.06,1,-.12)); EAR=dict(Right=(ear(GIRL),(-.8,-.6,.1)),Left=((-.02,1.12,.20),(.8,-.5,-.1)))
man('gPhone',GIRL,dict(gs(0,8,6,EAR,gaze=(20,0)),aim=UPH),dict(fear,jawOpen=.14),acc=gP); man('gPhone2',GIRL,dict(gs(0,0,0,EAR),aim=UPH),dict(shock,jawOpen=.10,mouthFrown=.3),acc=gP)
man('gBack',GIRL,gs(-60),dict(fear,jawOpen=.1),acc=gA); man('gUp',GIRL,dict(rest,turn={'Neck':((1,0,0),-10),'Head':((1,0,0),-10)}),dict(shock,jawOpen=.2),acc=gA)
[man(f'gPull{i}',GIRL,dict(aim=dict(LeftUpLeg=(.08,-1,.35),LeftLeg=(.02,-1,-.2),RightUpLeg=(-.08,-1,-.1),RightLeg=(-.02,-1,-.3)),root=(0,-.05,-.05*i),hand=dict(Left=((.10,1.12,.44),(.8,-.5,-.3)),Right=((-.10,1.12,.44),(-.8,-.5,-.3))),turn={'Spine':((1,0,0),4-12*i)},curl=dict(Left=.9,Right=.9)),dict(fear),acc=gA) for i in(0,1)]
man('gClimb',GHAT,dict(aim=dict(LeftUpLeg=(.10,-.55,.85),LeftLeg=(.0,-1,-.05),RightUpLeg=(-.06,-1,-.08),RightLeg=(-.02,-1,-.12),LeftArm=(.4,-.9,.2),LeftForeArm=(.3,-.8,.5),RightArm=(-.4,-.9,.1),RightForeArm=(-.3,-.8,.4)),turn={'Spine':((1,0,0),14)},curl=ST['curl']),fear,acc=gA)
gh=lambda n,f,p={},acc=gA:man(n,GHAT,dict(hp,**p),f,(HX,HY,PH),HRZ,acc=acc)
gh('gH0',dict(mouthPress=.3,browInnerUpLeft=.5,browInnerUpRight=.5,eyeWideLeft=.5,eyeWideRight=.5)); T2=lambda h,g:(badge(h,g),tears(h,g)); gh('gH1',dict(browInnerUpLeft=1,browInnerUpRight=1,mouthFrown=.5,eyeWideLeft=.7,eyeWideRight=.7),dict(gaze=(-24,0)),T2); gh('gH2',dict(shock,mouthFrown=.5,jawOpen=.05),dict(gaze=(22,0)),T2)
man('gHgive',GHAT,rest,dict(shock,jawOpen=.25),acc=gA); man('gHfz',GHAT,hp,dict(fear,mouthPress=.7),acc=gA)
# boss
BOSS=H(gender=1,age=.62,skin='old_caucasian_male',hair='short02',hairColor='#7d7a76',eyebrowColor='#4a4642',eyes='ice',weight=.35,clothes=['toigo_male_suit_3','shoes02'],colors={'toigo_male_suit_3':'#8a7a78'})
man('bStern',BOSS,A_(((.03,1.02,.25),(.8,-.4,-.4)),((-.03,1.04,.27),(-.8,-.4,-.4))),dict(browDownLeft=.4,browDownRight=.4,mouthPress=.3),wax=True)
[man(f'bTalk{i}',BOSS,dict(aim=dict(ST['aim']),hand=dict(Right=((-.10,1.36,.36),(-.8,-.6,-.2))),turn={'Neck':((1,0,0),8)},curl=dict(Left=.35,Right=.7)),dict(browDownLeft=.7,browDownRight=.7,jawOpen=j,eyeWideLeft=.3,eyeWideRight=.3)) for i,j in enumerate((.04,.16,.28))]
man('bPhone',BOSS,dict(aim=UPH,hand=dict(Right=(ear(BOSS),(-.8,-.6,.1))),curl=dict(Left=.35,Right=.85)),dict(mouthSmile=.8,browDownLeft=.5,browDownRight=.5),acc=phone); man('bGrin',BOSS,dict(aim=UPH,hand=dict(Right=(ear(BOSS),(-.8,-.6,.1))),curl=dict(Left=.35,Right=.85)),dict(grin,jawOpen=.08),acc=phone)
# the next guard
NEW=H(gender=1,age=.07,african=1,caucasian=0,skin='young_african_male',hair='short04',hairColor='#120c0a',eyebrowColor='#120c0a',eyes='brown',clothes=GC,colors=GT)
[man(f'nW{i}',NEW,dict(walk(i),gaze=(0,0)),dict(mouthSmile=.2),acc=gT) for i in(0,1)]; man('nCount',NEW,dict(gs(8),hand=dict(TH,Left=((.10,1.36,.46),(.8,-.6,-.2))),curl=dict(Left=.55,Right=.9)),dict(browDownLeft=.4,browOuterUpRight=.7,jawOpen=.12),acc=gT)
[man(f'nPh{i}',NEW,dict(aim=UPH,hand=dict(Right=(ear(NEW),(-.8,-.6,.1)),Left=((.10,1.18,.22),(.8,-.5,0))),turn={'Neck':((1,0,0),6)},gaze=(24,0),curl=dict(Left=.3,Right=.85)),dict(fear,jawOpen=j),acc=lambda h,g:(badge(h,g),phone(h,g))) for i,j in enumerate((.05,.24))]
# ---------- light, sky, camera
for k_ in('fill','key','rim'): O[k_]=area(0,0,0,.6,.6,0,'#ffffff')
O['torch']=light('SPOT',(0,0,0),0,'#ffe9c0',.02,34); O['house']=[area(0,y,ZC-.25,1.2,2.2,0,'#ffb878') for y in(-1.5,3,7.5)]; O['red']=[area(sx*1.9,y,ZC-.35,.5,.8,0,'#ff1408',(0,sx*.5,0)) for sx,y in((-1,1),(1,5),(-1,9))]+[area(0,Y1-.5,2.9,.8,.4,0,'#ff1408',(-.9,0,0))]
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=300; cam.clip_start=.03
def at(o,p,t,roll=0):
    o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def eye(n,pos=None):      # world place of the eyes of a built person
    g=O[n]; p=pos or HOME.get(n) or (*g.location,g.rotation_euler[2]); return Vector(p[:3])+Matrix.Rotation(p[3],3,'Z')@EY[n]
ALL=[o for v in SETS.values() for o in v]; HOME={n:(*O[n].location,O[n].rotation_euler[2]) for n in EY}; SP=[k for k in O if k.startswith('sp_')]
SPK,HOK,AMK=4.2,2.2,3.2
def state(parts,cam_,who=(),pos={},sp=70,only=None,house=14,red=0,fill=None,key=None,rim=None,torch=None,desk=0,clock=(2,0),dd=0,roll=0,f=0,exp=.5,amb=('#28344a',.10)):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length; s.view_settings.exposure=exp; vis=set()
    for n in list(parts)+list(who): vis|=set(SETS[n])
    for o in ALL: o.hide_render=o not in vis
    for n in who: q=pos.get(n,HOME.get(n)); O[n].location=q[:3]; O[n].rotation_euler=(0,0,q[3])
    for k,q in(('fill',fill),('key',key),('rim',rim)):
        O[k].data.energy=q[2] if q else 0; O[k].hide_render=not q
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3] if len(q)>3 else '#ffe2c0')[:3]
    for k in SP: e=sp*SPK if(only is None or k[3:] in only) else 0; O[k].data.energy=e; O[k].hide_render=not e
    for o in O['house']: o.data.energy=house*HOK; o.hide_render=not house
    for o in O['red']: o.data.energy=red; o.hide_render=not red
    O['torch'].hide_render=not torch; O['desk'].data.energy=desk; O['desk'].hide_render=not desk
    if torch: at(O['torch'],*torch[:2]); O['torch'].data.energy=torch[2]
    h,m=clock; O['hh'].rotation_euler=(0,math.radians(30*h+m/2),0); O['mh'].rotation_euler=(0,math.radians(6*m),0); O['dd-1'].rotation_euler=(0,0,math.radians(dd)); O['dd1'].rotation_euler=(0,0,-math.radians(dd))
    bg.inputs[0].default_value=hx(amb[0]); bg.inputs[1].default_value=amb[1]*AMK
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2
