"""The lake that went down the drain (true story, Louisiana 1980). Metres.
Lake centre (0,0), water z=0, shore ring at r=170, oil rig in the middle; drained lake bed 'bed'; salt mine at x=3000; lift at x=3400; cross-section at x=-3000."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP,cv2
from contextlib import contextmanager
from faces import *
pi=math.pi; TMP='/tmp/r5'; s=reset(); s.cycles.transparent_max_bounces=14; B=box; O={}; SETS={}; g_=np.random.default_rng(8)
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
def haze(m,D=900.,c='#c9cfd0'):      # air between camera and far things
    nt=m.node_tree; L=nt.links.new; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; cd=nt.nodes.new('ShaderNodeCameraData'); a=nt.nodes.new('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-D; L(cd.outputs[2],a.inputs[0]); e=nt.nodes.new('ShaderNodeMath'); e.operation='EXPONENT'; L(a.outputs[0],e.inputs[0]); q=nt.nodes.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[0].default_value=1; L(e.outputs[0],q.inputs[1])
    lp=nt.nodes.new('ShaderNodeLightPath'); k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; L(q.outputs[0],k.inputs[0]); L(lp.outputs[0],k.inputs[1]); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=hx(c); em.inputs[1].default_value=.75; mx=nt.nodes.new('ShaderNodeMixShader'); L(k.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); return m
steel=mat('steel','#7c7f80',.5,'#5c5650',3,.1,metal=.5); rust=mat('rust','#7a3f2a',.75,'#57301f',1.2,.2,9); rust2=mat('rust2','#5b6468',.7,'#6b4a38',.8,.2,9); redp=mat('redp','#a8321f',.55,'#7c2a1c',2.5,.1); whitep=mat('whitep','#cfcabd',.6,'#a59c8c',1.6,.08); yel=mat('yel','#d59a1e',.5,'#a87518',3,.06); dark=mat('dark','#15171a',.5); deckm=mat('deckm','#5a554c',.8,'#3c3a36',1.5,.3,14); pipem=mat('pipem','#8b8f92',.3,'#5d5a55',5,.1,metal=.9); wood=mat('wood','#6a5238',.85,'#4c3b29',3,.3,20,stretch=(1,8,8)); glass=mat('glass','#27343a',.08,coat=1)
leaf=mat('leaf','#46592c',.75,'#2f4020',.6); leaf2=mat('leaf2','#5d6a34',.75,'#3c4a24',.6); bark=mat('bark','#5b4f42',.95,'#3f362d',2,.6,10); grassm=mat('grassm','#66703a',.85,'#8a7f4a',1.2); moss=mat('moss','#8f9680',.95)
land=mat('land','#5d6237',.95,'#6f6340',.05,.5,1.2); mud=mat('mud','#6b5138',.55,'#4a3828',.12,.7,.5)
for m in(rust,rust2,redp,whitep,steel,leaf,leaf2,bark,moss,land,mud,grassm): haze(m)
def rails(x0,x1,y0,y1,z,par,m=yel,step=2.):
    for h in(.55,1.05): rod((x0,y0,z+h),(x1,y1,z+h),.025,m,par,n=6)
    n=max(1,int(math.hypot(x1-x0,y1-y0)/step)); [rod((x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,z),(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,z+1.05),.03,m,par,n=6) for i in range(n+1)]
# ---------- water: polar mesh, funnel depth and swirl change per frame
RR=np.r_[0,np.geomspace(1.2,210,230)]; NA=300; TH=np.linspace(0,2*pi,NA,endpoint=False); rr,tt=np.meshgrid(RR,TH,indexing='ij'); WX,WY=rr*np.cos(tt),rr*np.sin(tt); g1=np.random.default_rng(3); WV=[(g1.uniform(2.5,16),g1.uniform(0,2*pi),g1.uniform(0,6)) for _ in range(26)]
def quads(n,m,wrap=True): i,j=np.meshgrid(np.arange(n-1),np.arange(m if wrap else m-1),indexing='ij'); j2=(j+1)%m; return np.stack([i*m+j,(i+1)*m+j,(i+1)*m+j2,i*m+j2],-1).reshape(-1,4)
def funnel(r,D,a=15.): return -D/(1+(r/a)**1.7)
def watermat(name,c1,c2,foamc,rough=.15):
    m=mat(name,c1,rough); nt=m.node_tree; L=nt.links.new; b=nt.nodes['Principled BSDF']; A=nt.nodes.new('ShaderNodeAttribute'); A.attribute_name='sw'; F=nt.nodes.new('ShaderNodeAttribute'); F.attribute_name='fo'
    def noi(v,sc,de=6,ro=.6): n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; n.inputs['Roughness'].default_value=ro; L(v,n.inputs['Vector']); return n.outputs[0]
    def mth(op,x,y): n=nt.nodes.new('ShaderNodeMath'); n.operation=op; [L(v,n.inputs[i]) if hasattr(v,'links') or not isinstance(v,(int,float)) else setattr(n.inputs[i],'default_value',v) for i,v in enumerate((x,y))]; return n.outputs[0]
    n1=noi(A.outputs[1],.16,9,.68); th=mth('SUBTRACT',.80,mth('MULTIPLY',F.outputs[2],.40)); k=mth('DIVIDE',mth('SUBTRACT',n1,th),.16); cl=nt.nodes.new('ShaderNodeClamp'); L(k,cl.inputs[0]); k=mth('MULTIPLY',cl.outputs[0],mth('MINIMUM',mth('MULTIPLY',F.outputs[2],3.),1.))
    x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=hx(c1); x.inputs[7].default_value=hx(c2); L(noi(A.outputs[1],.05,4),x.inputs[0]); y=nt.nodes.new('ShaderNodeMix'); y.data_type='RGBA'; L(k,y.inputs[0]); L(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=hx(foamc); L(y.outputs[2],b.inputs['Base Color']); L(mth('ADD',rough,mth('MULTIPLY',k,.5)),b.inputs['Roughness'])
    u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.38; u.inputs['Distance'].default_value=.30; L(mth('ADD',noi(A.outputs[1],.55,6,.62),mth('MULTIPLY',k,.5)),u.inputs['Height']); L(u.outputs[0],b.inputs['Normal']); return m
wat=haze(watermat('wat','#3b4636','#54523c','#d9d3c0'),1400.)
with part('water'):
    o=new('water',np.zeros((rr.size,3)),quads(len(RR),NA),wat,True); W_=o; o.data.attributes.new('sw','FLOAT_VECTOR','POINT'); o.data.attributes.new('fo','FLOAT','POINT')
def water(D=0.,ph=0.,K=4.6,foam=1.,amp=1.,lev=0.,splash=()):
    r=rr; z=funnel(r,D)+lev if D>0 else np.zeros_like(r)+lev; w=sum(.0035*l*np.sin(2*pi/l*(WX*math.cos(a)+WY*math.sin(a))+p+ph*3) for l,a,p in WV); z=z+w*amp*np.clip((r-3)/20,.1,1)
    f=np.clip(1.35/(1+(r/52)**2.2),0,1)*min(1,D/12)*foam+.10*min(1,amp); an=K*np.log(r+4)*(1 if D>0 else 0)+ph; X,Y=WX*np.cos(an)-WY*np.sin(an),WX*np.sin(an)+WY*np.cos(an)
    for x,y,R_,k in splash: d=np.hypot(WX-x,WY-y); f=np.maximum(f,k*np.exp(-(d/R_)**2)); z=z+.9*k*np.exp(-((d-R_*.9)/(R_*.25))**2)*np.sin(tt*40+ph*9)*.6
    me=W_.data; me.vertices.foreach_set('co',np.stack([WX,WY,z],-1).astype('f4').ravel()); me.attributes['sw'].data.foreach_set('vector',np.stack([X,Y,0*X+ph*.4],-1).astype('f4').ravel()); me.attributes['fo'].data.foreach_set('value',np.clip(f,0,1).astype('f4').ravel()); me.update()
# ---------- land round the lake
def fbm(x,y,sc,seed,o=4):
    q=np.random.default_rng(seed); z=0
    for i in range(o):
        for _ in range(5): a=q.uniform(0,2*pi); l=sc/2**i*q.uniform(.7,1.4); z=z+np.sin(2*pi/l*(x*math.cos(a)+y*math.sin(a))+q.uniform(0,6))*.5**i/5
    return z
def shore(t): return 172+7*np.sin(3*t+1)+4*np.sin(7*t)+2*np.sin(13*t+2)
def polar(radii,na,fz,m,name):
    t=np.linspace(0,2*pi,na,endpoint=False); r,t=np.meshgrid(radii,t,indexing='ij'); x,y=r*np.cos(t),r*np.sin(t); return new(name,np.stack([x,y,fz(x,y,r,t)],-1).reshape(-1,3),quads(len(radii),na),m,True)
def zland(x,y,r,t): d=r-shore(t); return np.where(d<0,d*.35,np.clip(d*.30,0,1.7)+np.clip(d/40,0,1)*(.9*fbm(x,y,60,4)))+.15*fbm(x,y,7,9)
with part('land'): polar(np.r_[np.linspace(150,215,60),np.geomspace(220,1600,26)],420,zland,land,'land')
def gz(x,y): r=math.hypot(x,y); return float(zland(np.array(x),np.array(y),np.array(r),np.array(math.atan2(y,x))))
def tree_mesh(seed,par,lf):      # live oak: short trunk, wide arms, clusters of leaves, hanging moss
    q=np.random.default_rng(seed); rod((0,0,-.6),(0,0,2.6),.55,bark,par,.42,10); C=[]
    for i in range(7):
        a=i*2*pi/7+q.uniform(-.3,.3); l=q.uniform(3,5.5); e=(l*math.cos(a),l*math.sin(a),q.uniform(4.6,7.4)); rod((0,0,2.3),e,.28,bark,par,.10,8); C.append((e,q.uniform(1.9,2.7)))
    C+=[((q.uniform(-2,2),q.uniform(-2,2),q.uniform(7,9)),2.5) for _ in range(4)]; P=[];N=[];M=[]
    for c,r in C: p=q.normal(size=(620,3)); p/=np.linalg.norm(p,axis=1)[:,None]; P.append(np.array(c)+p*r*q.uniform(.55,1.05,(620,1))*(1,1,.62)); N.append(p+[0,0,.3]); k=p[:60]*r*.8*(1,1,.5); M.append(np.array(c)+k)
    N=np.concatenate(N); N/=np.linalg.norm(N,axis=1)[:,None]; strands(np.concatenate(P),N,.62,.15,lf,par,.25,1.3); M=np.concatenate(M); strands(M,np.tile([0,0,-1.],(len(M),1)),1.7,.05,moss,par,.1,.25)
def clone(o,par):
    c=bpy.data.objects.new(o.name,o.data); c.matrix_local=o.matrix_local.copy(); c.parent=par; s.collection.objects.link(c)
    for m_ in o.modifiers:
        if m_.type=='BEVEL': b=c.modifiers.new('b','BEVEL'); b.width=m_.width; b.segments=m_.segments; b.limit_method='NONE'
    return c
TR=[]
for i,lf in enumerate((leaf,leaf2,leaf)):
    with part('_tm'): t=group('tree'); tree_mesh(i+1,t,lf); TR.append(t)
bpy.context.view_layer.update()
def tree(i,x,y,z,k=1.,a=0.,tilt=0.):
    t=group('t',(x,y,z)); t.scale=(k,)*3; t.rotation_euler=(tilt,0,a); [clone(c,t) for c in TR[i%3].children]; return t
with part('trees'):
    for i in range(185):
        a=g_.uniform(0,2*pi); r=shore(a)+g_.uniform(14,20)+abs(g_.normal(0,42)); x,y=r*math.cos(a),r*math.sin(a)
        if y<-120 and abs(x)<16: continue
        tree(i,x,y,gz(x,y)-.1,g_.uniform(.9,1.6),g_.uniform(0,6))
with part('grass'):
    p=np.stack([g_.uniform(-14,14,15000),g_.uniform(-200,-165,15000),np.zeros(15000)],-1); rad=np.hypot(p[:,0],p[:,1]); p[:,2]=zland(p[:,0],p[:,1],rad,np.arctan2(p[:,1],p[:,0])); p=p[p[:,2]>.15]; strands(p,np.tile([0,0,1.],(len(p),1)),.30,.008,grassm,None,.25,.7)
# ---------- drained lake with crater, canal and waterfall (canal comes from +y)
def zbed(x,y,r,t):
    d=r-shore(t); base=np.where(d<0,-3.2+np.clip((d+30)/30,0,1)*2.2,np.clip(d*.30-1,-1,1.7)); R_=52+5*np.sin(5*t)+3*np.sin(11*t+1)+2*np.sin(23*t); c=np.clip((R_-r)/9,0,1); z=base+.35*fbm(x,y,14,5)-c**.8*(46+5*fbm(x,y,9,6))-np.clip((R_-10-r)/40,0,1)*18
    cn=np.clip((11-abs(x))/3,0,1)*(y>0); return np.where(y>0,z*(1-cn)+np.minimum(z,-5.5)*cn,z)
with part('bed'):
    polar(np.r_[np.linspace(1,40,18),np.linspace(41,62,60),np.linspace(63,215,90),np.geomspace(220,1600,20)],560,zbed,mud,'bed')
    a=watermat('cwat','#6b5b42','#84735a','#efe9dc',.15); haze(a,1400.)
    def flow(name,V,n,m_,fo,sc):
        o=new(name,V,quads(n,m_,False),a,True); u=o.data.attributes.new('sw','FLOAT_VECTOR','POINT'); u.data.foreach_set('vector',sc.astype('f4').ravel()); u=o.data.attributes.new('fo','FLOAT','POINT'); u.data.foreach_set('value',fo.astype('f4').ravel()); return o
    yy=np.r_[np.geomspace(50,1500,80)][::-1]; xx=np.linspace(-10,10,24); Y,X=np.meshgrid(yy,xx,indexing='ij'); Z=np.where(Y<1e9,-2.6,0)+.12*fbm(X,Y,5,3); flow('canal',np.stack([X,Y,Z],-1).reshape(-1,3),80,24,np.clip(.45+.5*np.exp(-(Y-50)/40),0,1),np.stack([X*1.6,Y*.25,X*0],-1)); CAN=bpy.data.objects['canal']
    u=np.linspace(0,1,70); U,X=np.meshgrid(u,np.linspace(-10,10,60),indexing='ij'); Y=50-13*np.sqrt(U)*1.0-1.6*fbm(X*3,U*6,9,7)*U; Z=-2.6-52*U; FALL=flow('fall',np.stack([X*(1+.25*U)+.6*fbm(X*4,U*9,8,2)*U,Y,Z],-1).reshape(-1,3),70,60,np.clip(.72+.3*U,0,1),np.stack([X*3.2,Z*.30,X*0],-1))
# ---------- oil rig
def lattice(w0,w1,z0,z1,n,m,par,r=.09):
    f=lambda z:w0+(w1-w0)*(z-z0)/(z1-z0); C=((-1,-1),(1,-1),(1,1),(-1,1)); [rod((a*w0,b*w0,z0),(a*w1,b*w1,z1),r*1.5,m,par,n=6) for a,b in C]; zs=np.linspace(z0,z1,n+1)
    for z,z2 in zip(zs,zs[1:]):
        for (a,b),(c,d) in zip(C,C[1:]+C[:1]): u,v=f(z),f(z2); rod((a*u,b*u,z),(c*u,d*u,z),r*.8,m,par,n=5); rod((a*u,b*u,z),(c*v,d*v,z2),r*.6,m,par,n=5); rod((c*u,d*u,z),(a*v,b*v,z2),r*.6,m,par,n=5)
def disc(x,y,z0,z1,r_,m,par):
    n=40; a=np.linspace(0,2*pi,n,endpoint=False); V=[(x+q*math.cos(b),y+q*math.sin(b),z) for z,q in((z0,r_),(z1-.03,r_),(z1,r_-.03)) for b in a]; return new('disc',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(2) for j in range(n)]+[tuple(range(2*n,3*n))],m,False,par)
def rig(par):
    for a in(-7,7):
        for b in(-7,0,7): rod((a,b,-4),(a,b,4),.45,rust,par,n=12)
    B(-9,9,-9,9,3.4,4.0,rust2,.05,par); B(-9,9,-9,9,4.0,4.06,deckm,0,par); [rails(*q,4.06,par) for q in((-9,9,-9,-9),(-9,9,9,9),(-9,-9,-9,9),(9,9,-9,9))]
    B(-8.4,-4.6,3,8.4,4.06,7.0,whitep,.05,par); B(-7.6,-5.4,2.96,3.02,5.3,6.3,glass,.02,par); B(4.6,8.4,4,8.4,4.06,6.6,redp,.05,par); [rod((5+.9*i,-8,4.3),(5+.9*i,-2.5,4.3),.16,pipem,par,n=10) for i in range(4)]
    lattice(3.6,.8,4.06,43,9,redp,par,.10); B(-1.1,1.1,-1.1,1.1,43,43.6,whitep,.03,par); rod((0,0,-3),(0,0,38),.14,pipem,par,n=12); disc(0,0,4.0,4.22,.75,yel,par); disc(0,0,4.2,4.5,.30,steel,par); B(-.5,.5,-.4,.4,20,21.8,yel,.08,par); [rod((a,0,21.8),(a,0,43),.03,dark,par,n=5) for a in(-.3,.3)]
    B(1.9,3.1,-1.2,.2,4.06,5.15,yel,.05,par); [rod((2.1+.28*i,-1.1,5.1),(2.1+.28*i,-1.25,5.65),.025,steel,par,n=6) for i in range(4)]
    for x,y in((-6.5,-6),(-5.7,-6.4),(-6.2,-5.1)): drum(par,(x,y,4.5),redp if x<-6 else rust2)
def drum(par,loc,m,rx=0,ry=0,rz=0):
    g=group('drum',loc); g.parent=par; n=32; z=np.r_[-.44,-.44,-.15,-.13,-.11,.11,.13,.15,.44,.44]; r=np.r_[.26,.29,.29,.305,.29,.29,.305,.29,.29,.26]; v=[(q*math.cos(2*pi*j/n),q*math.sin(2*pi*j/n),h) for h,q in zip(z,r) for j in range(n)]; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(z)-1) for j in range(n)]; f+=[tuple(range(n))[::-1],tuple(range((len(z)-1)*n,len(z)*n))]; new('drum',v,f,m,False,g); g.rotation_euler=(rx,ry,rz); return g
with part('rig'): O['rig']=group('rig'); rig(O['rig'])
with part('tong'): O['tong']=group('tong',(0,0,5.25)); B(-.05,1.9,-.05,.05,-.07,.07,redp,.02,O['tong']); rod((0,0,-.14),(0,0,.14),.27,redp,O['tong'],n=20)
# barges, tug, truck, boat
def barge(par,m,cargo=True):
    L_,w,h=15,4.6,1.9; v=[(x,y,z) for x,z in((-L_,.9),(-L_,2.),(-L_+4,-h*.5),(L_-4,-h*.5),(L_,.9),(L_,2.)) for y in(-w,w)]; f=[(0,1,3,2),(0,4,5,1),(4,6,7,5),(6,8,9,7),(8,10,11,9),(0,2,10,8,6,4),(1,5,7,9,11,3)]; o=new('hull',v,f,m,par=par); B(-L_,L_,-w,w,1.85,2.0,deckm,.02,par); [B(-L_+2,L_-2,a-.12,a+.12,2,3.1,m,.03,par) for a in(-w+.6,w-.6)]; [B(a-.12,a+.12,-w+.6,w-.6,2,3.1,m,.03,par) for a in(-L_+2,L_-2)]
    if cargo: n=26; X,Y=np.meshgrid(np.linspace(-L_+2,L_-2,n),np.linspace(-w+.6,w-.6,9),indexing='ij'); new('salt',np.stack([X,Y,2.5+.7*np.cos(Y/w*1.5)*(1+.3*np.sin(X*1.3))],-1).reshape(-1,3),quads(n,9,False),mat('saltp','#d8d5cc',.9,'#b9b4a8',1.5,.4,8),True,par)
    [rod((a,b,2),(a,b,2.6),.14,dark,par,n=8) for a in(-L_+1,L_-1) for b in(-3,3)]
NB=9
for i in range(NB):
    with part(f'b{i}'): O[f'b{i}']=group(f'b{i}'); barge(O[f'b{i}'],(rust,rust2)[i%2],i%3!=2)
with part('truck'):
    g=O['truck']=group('truck'); tp=mat('tp','#3f6d86',.35,'#35596d',2,.03,coat=.5); B(-.92,.92,-2.6,2.6,.55,1.0,tp,.10,g,4); B(-.86,.86,-.9,.8,1.0,1.75,tp,.16,g,4); B(-.78,.78,-.94,-.86,1.1,1.62,glass,.03,g); B(-.78,.78,.76,.84,1.1,1.62,glass,.03,g); [B(a,a+.05,-.7,.6,1.1,1.6,glass,.02,g) for a in(-.89,.84)]; B(-.92,.92,-2.6,-.9,.98,1.12,tp,.06,g,4); [B(a,a+.08,.8,2.6,1.,1.35,tp,.02,g) for a in(-.92,.84)]; B(-.92,.92,2.52,2.6,1,1.35,tp,.02,g)
    for a in(-.95,.72):
        for b in(-1.7,1.7): rod((a,b,.38),(a+.23,b,.38),.38,dark,g,n=20)
    [ball(a,-2.62,.82,.12,whitep,(1,.4,1),g,n=16) for a in(-.62,.62)]; B(-.95,.95,-2.72,-2.58,.48,.62,steel,.03,g)
with part('boat'):
    g=O['boat']=group('boat'); n=17; m_=7; V=[]; 
    for i in range(n):
        u=i/(n-1); w=.85*min(1,(u*2.6)**.6+.0) if u>0 else .03
        for j in range(m_): a=-1+2*j/(m_-1); V.append((a*w,-2.5+5*u,-.22+.72*abs(a)**2.6+.28*(1-u)**4+(abs(a)>.99)*.0))
    o=new('hull',V,quads(n,m_,False),mat('boatp','#7f8f86',.45,'#66756c',2,.1),True,g); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.05; [B(-.8,.8,y-.16,y+.16,.18,.22,wood,.01,g) for y in(-.6,.8,1.9)]; B(-.22,.22,2.45,2.8,.1,.95,dark,.08,g,4)
with part('wake'):
    g=O['wake']=group('wake'); p=[]
    for k in range(7000): d=g_.uniform(0,9); a=g_.choice((-1,1)); p.append((a*(.62+.26*d)*g_.normal(1,.10),-1.7+d*1.3,abs(g_.normal(0,.10))*(1+.0*d)))
    strands(np.array(p),np.tile([0,.5,.8],(len(p),1)),.065,.006,mat('foam','#f2f0e8',.8),g,.4,1.2)
# splash: thin drops thrown up in a ring
def splashring(par,R_,H_,n,seed,m):
    q=np.random.default_rng(seed); a=q.uniform(0,2*pi,n); h=q.power(.6,n)*H_; r=R_*(.85+.35*h/H_*q.uniform(.4,1.4,n)); p=np.stack([r*np.cos(a)*1.0,r*np.sin(a),h],-1); d=np.stack([np.cos(a)*.35,np.sin(a)*.35,np.ones(n)],-1); return strands(p,d/np.linalg.norm(d,axis=1)[:,None],H_*.085,H_*.0042,m,par,.2,.6)
with part('spl'):
    for i in range(3): O[f'spl{i}']=group(f'spl{i}'); splashring(O[f'spl{i}'],1.,1.,16000,i,mat('foam','#f2f0e8',.8))
# ---------- salt mine
MX=3000.; salt=mat('salt','#d3cfc6',.5,'#99938a',.35,.7,1.6,stretch=(.25,.25,2.2)); saltf=mat('saltf','#aaa498',.75,'#7f776b',.5,.5,2.); mudw=watermat('mudw','#55412a','#735a3b','#d6c9ae',.10); bulb=mat('bulb','#ffd59a',.4,emit=22)
def wallmesh(name,P,nu,nv,m,amp,seed,nrm):
    q=P.reshape(-1,3); d=amp*(fbm(q[:,0]+q[:,2]*1.3,q[:,1]-q[:,2],7,seed)+.6*fbm(q[:,0]*1.7,q[:,1]+q[:,2]*2,2.4,seed+1)); return new(name,q+np.array(nrm)*d[:,None],quads(nu,nv,False),m,True)
with part('mine'):
    W,HH,Y0,Y1=9.,10.,-20.,120.; n=150
    for sg in(-1,1): U,Z=np.meshgrid(np.linspace(Y0,Y1,n),np.linspace(-.5,HH+.5,26),indexing='ij'); wallmesh('wl',np.stack([0*U+MX+sg*(W+.0*Z),U,Z],-1),n,26,salt,.8,3+sg,(sg,0,0))
    U,X=np.meshgrid(np.linspace(Y0,Y1,n),np.linspace(-W-1,W+1,30),indexing='ij'); wallmesh('ce',np.stack([X+MX,U,0*U+HH],-1),n,30,salt,.7,9,(0,0,1)); wallmesh('fl',np.stack([X+MX,U,0*U],-1),n,30,saltf,.10,12,(0,0,1)); B(MX-W-1,MX+W+1,Y1,Y1+.5,0,HH+1,dark,0)
    for y in range(-14,118,12):
        for sg in(-1,1): rod((MX+sg*(W-1.2),y,4.6),(MX+sg*(W-1.2),y+12,4.6),.02,dark,n=5); ball(MX+sg*(W-1.2),y,4.42,.11,bulb,n=12); rod((MX+sg*(W-1.2),y,4.5),(MX+sg*(W-.2),y,4.9),.03,dark,n=6)
LAMPS=[]
for y in(-2,22,46,70,94):
    for sg in(-1,1): l=bpy.data.lights.new('ml','POINT'); l.color=hx('#ffdcb0')[:3]; l.shadow_soft_size=.12; o=bpy.data.objects.new('ml',l); o.location=(MX+sg*7.5,y,4.3); s.collection.objects.link(o); LAMPS.append(o)
def sheetwater(name,x0,x1,y0,y1,nx,ny,z,am,sc=1.,fo=.55,edge=None):
    Y,X=np.meshgrid(np.linspace(y0,y1,ny),np.linspace(x0,x1,nx),indexing='ij'); Z=z+am*(fbm(X,Y,2.6,4)+.5*fbm(X,Y,1.1,6)); F=fo+.2*fbm(X,Y,4,8)
    if edge: e=np.clip((Y-y0)/edge,0,1); Z=Z*e**.5+(1-e)*-.05; F=np.clip(F+.6*(1-e),0,1)
    o=new(name,np.stack([X,Y,Z],-1).reshape(-1,3),quads(ny,nx,False),mudw,True); u=o.data.attributes.new('sw','FLOAT_VECTOR','POINT'); u.data.foreach_set('vector',(np.stack([X-x0,Y*.5,X*0],-1)*3*sc).astype('f4').ravel()); u=o.data.attributes.new('fo','FLOAT','POINT'); u.data.foreach_set('value',np.clip(F,0,1).astype('f4').ravel()); return o
with part('flood'): O['flood']=group('flood',(MX,0,0)); sheetwater('fw',-W-.3,W+.3,0,110,110,520,.55,.13,fo=.48,edge=5.).parent=O['flood']
with part('drums'):
    for i in range(7): O[f'd{i}']=drum(None,(0,0,0),[redp,rust2,yel][i%3])
with part('jet'):      # water bursting through the roof, with falling lumps of salt
    O['jet']=group('jet',(MX,30,0)); U,A=np.meshgrid(np.linspace(0,1,60),np.linspace(0,2*pi,48,endpoint=False),indexing='ij'); R_=(1.5+1.6*U**2)*(1+.16*fbm(np.cos(A)*6,np.sin(A)*6+U*5,5,3)); V=np.stack([R_*np.cos(A),R_*np.sin(A),HH+.6-(HH+.6)*U],-1).reshape(-1,3); o=new('jet',V,quads(60,48),mudw,True,O['jet']); u=o.data.attributes.new('sw','FLOAT_VECTOR','POINT'); u.data.foreach_set('vector',np.stack([np.cos(A)*9,np.sin(A)*9,U*3.],-1).astype('f4').ravel()); u=o.data.attributes.new('fo','FLOAT','POINT'); u.data.foreach_set('value',np.full(U.size,.85,'f4'))
    splashring(O['jet'],3.4,3.2,4200,5,mat('foam2','#b9a98c',.7)); q=g_; p=np.stack([q.normal(0,2.6,2600),q.normal(0,2.6,2600),q.uniform(0,HH,2600)],-1); strands(p,np.tile([0,0,-1.],(2600,1)),.5,.018,mat('foam2','#b9a98c',.7),O['jet'],.0,.35)
    for i in range(26): a=q.uniform(0,2*pi); r=q.uniform(1.6,3.4); k=q.uniform(.15,.6); o=ball(r*math.cos(a),r*math.sin(a),q.uniform(1,HH-.5),k,salt,(1,q.uniform(.6,1),q.uniform(.6,1)),O['jet'],(q.uniform(0,3),q.uniform(0,3),0),n=7); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
with part('jeep'):
    g=O['jeep']=group('jeep'); jp=mat('jp','#b88a22',.55,'#8f6a1b',3,.1); B(-.85,.85,-1.9,-.55,.55,1.05,jp,.08,g,4); B(-.85,.85,-.55,1.9,.45,.72,jp,.05,g); [B(a,a+.07,-.55,1.9,.7,1.02,jp,.02,g) for a in(-.85,.78)]; [rod((a,-.6,1.0),(a,-.45,1.78),.03,dark,g,n=8) for a in(-.8,.8)]; rod((-.8,-.45,1.78),(.8,-.45,1.78),.03,dark,g,n=8); B(-.5,.5,-1.93,-1.88,.62,.98,dark,.02,g); [B(-.5+.12*i,-.46+.12*i,-1.95,-1.9,.64,.96,jp,0,g) for i in range(9)]; B(-.95,.95,-2.05,-1.95,.45,.6,steel,.02,g)
    for a in(-.98,.72):
        for b in(-1.3,1.3): rod((a,b,.40),(a+.26,b,.40),.40,dark,g,n=20)
    hl=mat('hl','#fff2d6',.3,emit=14); [rod((a,-1.90,.86),(a,-1.97,.86),.105,hl,g,n=20) for a in(-.66,.66)]; a=np.linspace(0,2*pi,17); [rod((.38+.17*math.cos(a[i]),-.22,.92+.17*math.sin(a[i])),(.38+.17*math.cos(a[i+1]),-.22,.92+.17*math.sin(a[i+1])),.014,dark,g,n=6) for i in range(16)]
    for sg in(-.66,.66): l=bpy.data.lights.new('jl','SPOT'); l.energy=500; l.spot_size=1.1; l.spot_blend=.6; l.color=(1,.9,.72); l.shadow_soft_size=.06; o=bpy.data.objects.new('jl',l); o.location=(sg,-2.02,.86); o.rotation_euler=(pi/2-.06,0,pi); o.rotation_euler=(pi/2-.03,0,pi); s.collection.objects.link(o); o.parent=g
    sp=O['jspray']=group('jspray'); sp.parent=g; p=[];
    for k in range(1700): a=g_.choice((-1,1)); u=g_.power(.7); p.append((a*(.8+1.5*u),-1.2+2.2*u+g_.normal(0,.25),.05+1.0*math.sin(pi*min(1,u))*g_.uniform(.2,1)))
    strands(np.array(p),np.tile([0,.4,.9],(len(p),1)),.16,.010,mat('foam2','#b9a98c',.7),sp,.4,1.4)
with part('helm'): O['helm']=group('helm')
# lift
EX=3400.; 
with part('lift'):
    B(EX-3,EX-1.35,1.1,1.5,0,4,salt,.05); B(EX+1.35,EX+3,1.1,1.5,0,4,salt,.05); B(EX-3,EX+3,1.1,1.5,2.55,4,salt,.05); B(EX-4,EX+4,-6,3.6,-.1,0,saltf,0); B(EX-1.3,EX+1.3,1.3,3.4,0,.06,steel,0); B(EX-1.3,EX+1.3,1.3,3.4,2.42,2.5,rust2,0); B(EX-1.3,EX+1.3,3.34,3.4,0,2.5,rust2,0); [B(EX+a,EX+a+.05,1.3,3.4,0,2.5,rust2,0) for a in(-1.3,1.25)]; [B(EX+a,EX+a+.1,1.02,1.12,0,2.6,yel,.02) for a in(-1.42,1.32)]; B(EX-1.42,EX+1.42,1.02,1.12,2.5,2.64,yel,.02); ball(EX,2.0,2.36,.09,bulb,n=12)
    O['gate']=group('gate',(EX,1.0,0)); [rod((-1.3+.13*i,0,.05),(-1.3+.13*i,0,2.0),.012,yel,O['gate'],n=6) for i in range(21)]; [rod((-1.3,0,z),(1.3,0,z),.022,yel,O['gate'],n=6) for z in(.08,1.,1.95)]
with part('liftw'): sheetwater('lw',EX-3.2,EX+3.2,-7,3.3,60,90,.24,.05,fo=.5)
# ---------- cross-section (1:10 model look): lake on top, rock, salt dome with chambers
CX=-3000.
with part('cut'):
    soil=mat('soil','#5a4330',.95,'#77593d',.5,.8,3,stretch=(.4,1,2.5)); soil2=mat('soil2','#7d6a4c',.95,'#5f4f39',.4,.8,3,stretch=(.3,1,3)); saltc=mat('saltc','#c9c4b8',.6,'#a39c8f',.5,.6,2.5,stretch=(.5,1,1.6)); glow=mat('glow','#ffbe6e',.5,emit=14)
    B(CX-60,CX+60,2,30,-6,-1.0,soil,0); B(CX-60,CX+60,2.05,30,-14,-6,soil2,0); B(CX-60,CX+60,1.95,30,-15.2,-14,soil,0)
    lv=[(-21,-17),(-28.5,-24.5)]; zc=[-15.2]+[z for a,b in lv for z in(b,a)]+[-40]
    for z1,z0 in zip(zc[::2],zc[1::2]): B(CX-60,CX+60,2,14,z0,z1,saltc,0)
    for a,b in lv:
        x=-58
        while x<60: w=2.2; B(CX+x,CX+x+w,2,14,a,b,saltc,.12); x+=w+6.2
        B(CX-60,CX+60,13.5,14,a,b,saltc,0); [ball(CX-58+8.4*i+5.2,6,b-.35,.16,glow,n=10) for i in range(14)]
    w=watermat('cutw','#3f5a5c','#54685c','#d9d3c0'); B(CX-60,CX+60,1.9,30,-1.0,-.02,mat('cutside','#3e6468',.25,'#4d7270',1,.0,coat=1),0); CR=O['crig']=group('crig',(CX,4.2,-.2)); CR.scale=(.26,)*3; rig(CR); O['pipe']=rod((CX,1.75,0.5),(CX,1.75,-16.4),.10,pipem,n=10); B(CX-.25,CX+.25,1.85,2.1,-15.4,-.5,dark,0); O['bit']=rod((CX,1.75,-16.3),(CX,1.75,-16.9),.2,yel,n=10)
    for i in range(16): x=CX+(-1)**i*(13+2.4*i); t=tree(i,x,16+(i%3)*3,-1.0,.34,i); 
    B(CX-60,CX-11,3,30,-1.1,-.0,land,.1); B(CX+11,CX+60,3,30,-1.1,-.0,land,.1)
with part('cutflow'):
    st_=strands(np.stack([CX+g_.normal(0,.22,9000)*1.,1.7+g_.normal(0,.12,9000),g_.uniform(-20.8,-16.8,9000)],-1),np.tile([0,0,-1.],(9000,1)),.42,.008,mat('blue','#b9d2d4',.3),None,0,.25); splashring(group('q',(CX,2.1,-20.9)),.9,1.3,6000,9,mat('blue','#8fb7bd',.3)).parent.rotation_euler=(0,0,0)
# ---------- soft clouds of spray: pictures that always face the camera
def puffmat():
    m=bpy.data.materials.new('puff'); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; nt.nodes.clear(); tc=nt.nodes.new('ShaderNodeTexCoord'); oi=nt.nodes.new('ShaderNodeObjectInfo'); v=nt.nodes.new('ShaderNodeVectorMath'); v.operation='LENGTH'; L(tc.outputs['Object'],v.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=1.7; n.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n.inputs['Vector']); k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=40; L(oi.outputs['Random'],k.inputs[0]); L(k.outputs[0],n.inputs['W'])
    def M(op,a,b): q=nt.nodes.new('ShaderNodeMath'); q.operation=op; [L(x,q.inputs[i]) if not isinstance(x,(int,float)) else setattr(q.inputs[i],'default_value',x) for i,x in enumerate((a,b))]; return q.outputs[0]
    a=M('MAXIMUM',M('SUBTRACT',1.,v.outputs[1]),0.); a=M('MULTIPLY',M('POWER',a,1.3),M('MAXIMUM',M('MULTIPLY',M('SUBTRACT',n.outputs[0],.30),2.6),0.)); a=M('MULTIPLY',a,oi.outputs['Alpha']); a=M('MINIMUM',a,.9); t=nt.nodes.new('ShaderNodeBsdfTransparent'); e=nt.nodes.new('ShaderNodeEmission'); L(oi.outputs['Color'],e.inputs[0]); mx=nt.nodes.new('ShaderNodeMixShader'); L(a,mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0]); return m
pm=puffmat(); PU=[new('puff',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],pm) for _ in range(22)]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'folk.py')).read())
# ---------- light and camera
for k_ in('fill','key','rim'): O[k_]=area(0,0,0,.6,.6,0,'#ffffff')
SUN=sun((0,0,0),4,'#ffe0b4',.02)
nt=s.world.node_tree; nt.nodes.clear(); L_=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L_(tc.outputs['Generated'],sp.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); L_(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#d9cdb8'); e[1].position=.55; e[1].color=hx('#5f83a8'); q=e.new(.12); q.color=hx('#b4bfc6')
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,7); L_(tc.outputs['Generated'],mp.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.5; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; L_(mp.outputs[0],n.inputs['Vector']); r2=nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.42; r2.color_ramp.elements[1].position=.68; L_(n.outputs[0],r2.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L_(r2.outputs[0],mx.inputs[0]); L_(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=hx('#dfd9cf'); tint=nt.nodes.new('ShaderNodeMix'); tint.data_type='RGBA'; tint.blend_type='MULTIPLY'; tint.inputs[0].default_value=1; L_(mx.outputs[2],tint.inputs[6]); bg=nt.nodes.new('ShaderNodeBackground'); L_(tint.outputs[2],bg.inputs[0]); ow=nt.nodes.new('ShaderNodeOutputWorld'); L_(bg.outputs[0],ow.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.05; cam.clip_end=4000
def at(o,p,t,roll=0): o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,ppl=(),place={},sky=(1.,'#ffffff'),sunp=(4.,(-60,-80,45),'#ffe0b4'),area_={},mine=0.,mlamps=None,wat_=None,puffs=(),exp=0,f=0,foc=None,roll=0,ph=0.,call=()):
    """place: object -> (x,y,z[,rx,ry,rz[,scale]]) ; ppl: (name,x,y,z,turn)"""
    for fn,*a in call: globals()[fn](*a)
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=foc or (Vector(p)-Vector(t)).length; s.view_settings.exposure=exp
    vis=set(o for n in list(parts)+[q[0] for q in ppl] for o in SETS[n])
    for o in ALL: o.hide_render=o not in vis
    for o in SETS['_tm']: o.hide_render=True
    for n,x,y,z,r in ppl: O[n].location=(x,y,z); O[n].rotation_euler=(0,0,r)
    for n,q in place.items(): O[n].location=q[:3]; O[n].rotation_euler=q[3:6] if len(q)>3 else (0,0,0); O[n].scale=(q[6] if isinstance(q[6],tuple) else (q[6],)*3) if len(q)>6 else (1,1,1)
    if 'water' in parts: water(**(wat_ or {}))
    SUN.data.energy=sunp[0]; SUN.hide_render=sunp[0]<=0; SUN.data.color=hx(sunp[2])[:3]; at(SUN,sunp[1],(0,0,0))
    for i,l in enumerate(LAMPS): e=mine*(mlamps[i//2] if mlamps else 1); l.data.energy=e; l.hide_render=e<=0
    bulb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=22*(mine>0 or 'lift' in parts)
    for i,o in enumerate(PU):
        o.hide_render=i>=len(puffs)
        if i<len(puffs): x,y,z,r,al,c=puffs[i]; o.location=(x,y,z); o.rotation_euler=(Vector(p)-Vector((x,y,z))).to_track_quat('Z','Y').to_euler(); o.scale=(r,r,r); o.color=(*hx(c)[:3],al); o.visible_shadow=False; o.visible_glossy=False; o.visible_diffuse=False
    for k in('fill','key','rim'):
        q=area_.get(k); O[k].data.energy=q[2] if q else 0; O[k].hide_render=not q
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3])[:3]; O[k].data.size=O[k].data.size_y=q[4] if len(q)>4 else .5
    bg.inputs[1].default_value=sky[0]; tint.inputs[7].default_value=hx(sky[1])
def render(path,w=810,spp=16): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.denoising_quality='HIGH' if spp>12 else 'FAST'; c.denoising_prefilter='FAST'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
with part('xtree'): O['xtree']=tree(0,0,0,0)
ALL+=SETS['xtree']
def flowshift(u):
    for n,sx,sy in(('canal',0,1.5),('fall',0,0)):
        o=bpy.data.objects[n]; a=o.data.attributes['sw'].data; 
        if n not in BASE_: v=np.zeros(len(a)*3,'f4'); a.foreach_get('vector',v); BASE_[n]=v.reshape(-1,3)
        v=BASE_[n].copy(); v[:,1]+=u*(2.2 if n=='fall' else 1.2); a.foreach_set('vector',v.ravel()); o.data.update()
BASE_={}
def go(xtree=None,**k):
    if xtree: k['parts']=list(k['parts'])+['xtree']; x,y,z,sc,rz,tilt=xtree; k['place']=dict(k['place'],xtree=(x,y,z,tilt,0.,rz,sc))
    state(**k)
