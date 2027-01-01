"""Knock under the sea: undersea station. Window wall at y=0 (round window r .52 at z 1.50), room at y<0 with a round steel door at y=-3.4, sea at y>0.
The same walls are the living room (warm lamp) and, with other furniture and red light, the wet room with the diving hatch. Station seen from outside at x=60. Metres."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, cv2
from contextlib import contextmanager
from PIL import Image,ImageDraw,ImageFont
from faces import *
pi=math.pi; TMP='/tmp/r6'; s=reset(); s.cycles.transparent_max_bounces=14; B=box; O={}; SETS={}; EY={}; q_=np.random.default_rng(8); ZW=1.50; RW=.52; YB=-3.4; XS=2.1; EX=60.
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
def haze(m,D,c,k_=.75):      # water between the camera and far things
    nt=m.node_tree; L=nt.links.new; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; cd=nt.nodes.new('ShaderNodeCameraData'); a=nt.nodes.new('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-D; L(cd.outputs[2],a.inputs[0]); e=nt.nodes.new('ShaderNodeMath'); e.operation='EXPONENT'; L(a.outputs[0],e.inputs[0]); q=nt.nodes.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[0].default_value=1; L(e.outputs[0],q.inputs[1])
    lp=nt.nodes.new('ShaderNodeLightPath'); k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; L(q.outputs[0],k.inputs[0]); L(lp.outputs[0],k.inputs[1]); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=hx(c); em.inputs[1].default_value=k_; mx=nt.nodes.new('ShaderNodeMixShader'); L(k.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); return m
wall=mat('wall','#8fa39a',.55,'#6f847c',2.2,.10,30); wall2=mat('wall2','#7b9088',.5,'#5e716a',2.6,.10,30); rib=mat('rib','#5c6b66',.45,'#48544f',5,.1,40); steel=mat('steel','#9a9ea0',.34,'#77706a',5,.05,metal=.9); brass=mat('brass','#b58a3e',.32,'#8a6428',6,.05,metal=1); dark=mat('dark','#15171a',.5); rub=mat('rub','#1b1d20',.72,'#26282b',9,.25,60); flo=mat('flo','#3f4645',.6,'#2d3332',3,.3,60); pipeR=mat('pipeR','#9c3324',.45,'#7c2618',4,.1); pipeY=mat('pipeY','#c79a2c',.45,'#a47c1e',4,.1); oak=mat('oak','#7d5a38',.5,'#654628',3,.15,20,stretch=(1,8,8)); blank=mat('blank','#7a2f2a',.95,'#5f2420',14,.6,60); white=mat('white','#d9d6cc',.6); paper=mat('paper','#cfc6ad',.85); green=mat('green','#3f6b3a',.7,'#2c4d2a',8); lampM=mat('lampM','#ffcf8a',.4,emit=9); redM=mat('redM','#ff1a0c',.4,emit=9); ledG=mat('ledG','#38e06a',.4,emit=5); ledR=mat('ledR','#ff3018',.4,emit=6); ledA=mat('ledA','#ffae2a',.4,emit=5); mug=mat('mug','#c9b9a0',.3,coat=.5); glove=mat('glove','#7a5c3e',.8,'#5c432c',9,.25,60); suitO=mat('suitO','#d9731a',.7,'#b85c12',6,.35,50); yel=mat('yel','#dba51e',.32,'#c08a14',5,.05,coat=.4)
SEA='#04283a'; silt=haze(mat('silt','#5f6a62',.95,'#3f4a46',1.4,.7,5),4.2,SEA,.35); rock=haze(mat('rock','#3c4643',.95,'#252d2b',3,.9,5),4.2,SEA,.35)
def light(kind,p,e,c,r=.05,ang=60,par=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.8
    o=bpy.data.objects.new('l',l); o.location=p; s.collection.objects.link(o); o.parent=par; return o
def glassmat(n,gl=.05,tint='#ffffff'):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=hx(tint); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=gl; lp=nt.nodes.new('ShaderNodeLightPath'); k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=gl; nt.links.new(lp.outputs[0],k.inputs[0]); nt.links.new(k.outputs[0],x.inputs[0]); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); return m
glass=glassmat('glass',.045,'#eef7f6'); visor=glassmat('visor',.05)
def fogmat(n,img,em=.10):      # white mist on glass or in cold air; strength is the value node
    f=f'{TMP}/{n}.png'; cv2.imwrite(f,img); m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); t.image.colorspace_settings.name='Non-Color'; v=nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value=1; k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; L(t.outputs[0],k.inputs[0]); L(v.outputs[0],k.inputs[1]); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=hx('#e8eef0'); tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=hx('#e8eef0'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=hx('#c9dbe4'); e.inputs[1].default_value=em; a=nt.nodes.new('ShaderNodeAddShader'); b=nt.nodes.new('ShaderNodeMixShader'); L(d.outputs[0],b.inputs[1]); L(tr.outputs[0],b.inputs[2]); L(b.outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); x=nt.nodes.new('ShaderNodeMixShader'); T=nt.nodes.new('ShaderNodeBsdfTransparent'); L(k.outputs[0],x.inputs[0]); L(T.outputs[0],x.inputs[1]); L(a.outputs[0],x.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); m['v']=0; return m,v
def blob(n=512,sx=.30,sy=.26,rough=.35,seed=1):
    g=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n]/n-.5; z=sum(cv2.resize(g.normal(size=(k,k)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)*w for k,w in((5,1),(11,.6),(23,.35),(60,.2))); r=np.sqrt((x/sx)**2+(y/sy)**2)+rough*.25*z; return np.clip(1.25-r,0,1)**.8*(np.hypot(x,y)<.49)
_f=blob(sx=.34,sy=.30,rough=.16)
im=Image.new('L',(512,512),0); d=ImageDraw.Draw(im); d.arc((170,170,342,342),0,360,255,16); d.ellipse((218,222,238,250),fill=255); d.ellipse((276,222,296,250),fill=255); d.arc((208,215,306,310),25,155,255,14); _s=cv2.GaussianBlur(np.array(im).astype('f4')/255,(0,0),2)
FOG,FOGv=fogmat('fog',(255*_f*.86).astype('u1')); FOGS,FOGSv=fogmat('fogs',(255*_f*.9*(1-.9*_s)).astype('u1'),.42); PUF,PUFv=fogmat('puf',(255*.62*blob(sx=.34,sy=.24,rough=.9,seed=5)**1.5).astype('u1'),.22); VIS,VISv=fogmat('visf',(255*.6*blob(sx=.42,sy=.20,rough=.5,seed=7)).astype('u1'),.05)
def quad(w,h,m,par=None):      # faces -y and +y, centre at the origin
    o=new('q',[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,par=par); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return o
def lathe(P,m,c,n=72,par=None,ax='y'):      # profile (radius, depth) turned round the y axis
    v=[(r*math.cos(2*pi*j/n),y,r*math.sin(2*pi*j/n)) for r,y in P for j in range(n)]; o=new('lathe',v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)],m,True,par); o.location=c; q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.6; return o
def holewall(x0,x1,z0,z1,cx,cz,R,y,m,n=96):      # wall with a round hole
    v=[]; 
    A=sorted(list(np.linspace(0,2*pi,n,endpoint=False))+[math.atan2(b-cz,a-cx)%(2*pi) for a in(x0,x1) for b in(z0,z1)]); n=len(A)
    for a in A: v.append((cx+R*math.cos(a),y,cz+R*math.sin(a)))
    for a in A:
        c,d=math.cos(a),math.sin(a); t=min((x1-cx)/c if c>1e-6 else 1e9,(x0-cx)/c if c<-1e-6 else 1e9,(z1-cz)/d if d>1e-6 else 1e9,(z0-cz)/d if d<-1e-6 else 1e9); v.append((cx+t*c,y,cz+t*d))
    return new('hw',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m)
def tube(P,r,m,par=None,n=10): return [rod(a,b,r,m,par,n=n) for a,b in zip(P,P[1:])]
def bolts(c,R,n,y,r=.016,m=steel,par=None): return [ball(c[0]+R*math.cos(2*pi*i/n),y,c[1]+R*math.sin(2*pi*i/n),r,m,(1,.6,1),par,n=10) for i in range(n)]
def gauge(x,y,z,r,a,par=None,side=-1):
    rod((x,y,z),(x,y+side*.03,z),r,brass,par,n=28); rod((x,y+side*.031,z),(x,y+side*.0315,z),r*.84,white,par,n=28); rod((x,y+side*.034,z),(x+r*.7*math.sin(a),y+side*.034,z+r*.7*math.cos(a)),.0022,ledR if a>1.5 else dark,par,n=6); [rod((x+r*.66*math.sin(b),y+side*.0335,z+r*.66*math.cos(b)),(x+r*.78*math.sin(b),y+side*.0335,z+r*.78*math.cos(b)),.0013,dark,par,n=4) for b in np.linspace(-2.2,2.2,12)]
# ---------- walls shared by both rooms
with part('win'):
    holewall(-XS-.1,XS+.1,0,2.7,0,ZW,RW+.02,0,wall); lathe([(RW+.20,-.0),(RW+.20,-.045),(RW+.165,-.065),(RW+.05,-.065),(RW+.02,-.045),(RW,.0),(RW,.14),(RW+.10,.16),(RW+.14,.16)],steel,(0,0,ZW)); bolts((0,ZW),RW+.11,16,-.068,.020); lathe([(RW+.015,.045),(RW-.022,.045),(RW-.022,.075),(RW+.015,.075)],rub,(0,0,ZW))
    for x in(-1.25,1.25): B(x-.03,x+.03,-.03,0,0,2.6,rib,.006); [ball(x+a,-.032,.15+.2*i,.010,steel,n=8) for i in range(12) for a in(-.05,.05)]
    B(-XS,XS,-.03,0,.62,.68,rib,.006); tube([(-XS,-.09,2.30),(XS,-.09,2.30)],.045,pipeR,n=16); tube([(-XS,-.10,2.42),(XS,-.10,2.42)],.03,steel,n=14); tube([(-.98,-.07,0),(-.98,-.07,2.30)],.030,pipeY,n=14); [B(x-.035,x+.035,-.15,0,2.24,2.36,rib,.005) for x in(-1.7,-.5,.6,1.7)]; lathe([(.055,-.0),(.055,-.03),(.03,-.03)],brass,(-.98,-.09,1.05),24)
    gauge(-.79,-.04,2.06,.085,-.6); gauge(.84,-.04,2.08,.085,.8); gauge(1.02,-.04,1.84,.06,-1.1)
    rod((-.98,-.105,1.05),(-.98,-.14,1.05),.012,steel); tube([(-.98+.075*math.cos(a),-.14,1.05+.075*math.sin(a)) for a in np.linspace(0,2*pi,17)],.010,pipeR)
    # switch box of the outside light
    B(.80,1.0,-.075,0,1.22,1.52,rib,.012); B(.84,.96,-.080,-.07,1.26,1.48,dark,.004); ball(.90,-.082,1.455,.010,ledA,n=12)
    B(-.55,.55,-.34,-.0,.66,.72,steel,.012); [B(-.5+.085*i,-.5+.085*i+.05,-.30,-.24,.72,.735,[dark,white,pipeR,dark,ledG,dark,white,ledA,dark,dark,ledR,dark][i],.004) for i in range(12)]; [rod((-.45+.18*i,-.16,.72),(-.45+.18*i,-.17,.775),.008,steel,n=8) for i in range(6)]
with part('pane'): o=lathe([(.0001,0),(RW,0)],glass,(0,.06,ZW),64)
with part('leverU'): rod((.90,-.08,1.36),(.90,-.14,1.43),.010,steel,n=12); ball(.90,-.145,1.435,.018,pipeR,n=16)
with part('leverD'): rod((.90,-.08,1.36),(.90,-.14,1.29),.010,steel,n=12); ball(.90,-.145,1.285,.018,pipeR,n=16)
with part('shell'):      # side walls that bend into the ceiling, ribs, pipes
    A=[(XS,0),(XS,1.55)]+[(XS-1.0+1.0*math.cos(a),1.55+1.0*math.sin(a)) for a in np.linspace(.15,pi/2,10)]; A=A+[(-x,z) for x,z in A[::-1]]; k=len(A); v=[(x,y,z) for y in(YB,.0) for x,z in A]; o=new('sh',v,[(i,i+1,k+i+1,k+i) for i in range(k-1)],wall2,True)
    for y in(-.85,-1.7,-2.55): [rod((a[0]*.985,y,a[1]*.99),(b[0]*.985,y,b[1]*.99),.032,rib,n=8) for a,b in zip(A,A[1:])]
    tube([(1.96,0,1.95),(1.96,YB,1.95)],.05,steel,n=14); tube([(1.90,0,2.10),(1.90,YB,2.10)],.03,pipeY,n=12); tube([(-1.96,0,1.95),(-1.96,YB,1.95)],.05,pipeR,n=14); tube([(.55,0,2.47),(.55,YB,2.47)],.028,dark,n=10); tube([(.62,0,2.46),(.62,YB,2.46)],.02,dark,n=10)
DC=(0,1.06); DR=.80
with part('back'): holewall(-XS,XS,0,2.56,*DC,DR,YB,wall); lathe([(DR+.14,.0),(DR+.14,.05),(DR,.05),(DR,-.12)],steel,(DC[0],YB,DC[1])); bolts(DC,DR+.07,20,YB+.055,.018); B(-XS,XS,YB,YB+.03,2.2,2.26,rib,.005)
with part('door'):      # round steel door, hinge at the left, small window
    g=O['door']=group('door',(-DR-.03,YB+.07,DC[1])); c=DR+.03; R_=.19; ZP=.55
    o=holewall(-DR,DR,-DR,DR,0,ZP,R_,0,wall); o.parent=g; o.location=(c,.05,0)
    for vtx in o.data.vertices:
        r=math.hypot(vtx.co.x,vtx.co.z)
        if r>DR*.99: vtx.co.x*=DR/r; vtx.co.z*=DR/r
    lathe([(DR,.05),(DR+.02,.03),(DR+.02,-.02),(DR-.02,-.04)],steel,(c,0,0),72,g); lathe([(R_+.05,.05),(R_+.05,.075),(R_,.085),(R_-.005,.05),(R_-.005,-.04)],steel,(c,0,ZP),48,g); bolts((c,ZP),R_+.027,10,.080,.010,par=g); lathe([(.0001,0),(R_,0)],glass,(c,.02,ZP),48,g)
    tube([(c+.20*math.cos(a),.15,-.12+.20*math.sin(a)) for a in np.linspace(0,2*pi,25)],.014,pipeR,g); [rod((c,.15,-.12),(c+.2*math.cos(a),.15,-.12+.2*math.sin(a)),.010,pipeR,g,n=8) for a in(0,pi/2,pi,1.5*pi)]; rod((c,.05,-.12),(c,.16,-.12),.03,steel,g); [B(c+math.cos(a)*.62-.05,c+math.cos(a)*.62+.05,.05,.09,math.sin(a)*.62-.03,math.sin(a)*.62+.03,steel,.008,g) for a in(.5,2.64,-.5,-2.64)]
with part('beh'):      # lit room behind the door, seen through its window
    B(-1.6,1.6,YB-2.4,YB-2.3,0,2.6,wall,0); [B(x-.03,x+.03,YB-2.3,YB-2.27,0,2.6,rib,.005) for x in(-.9,0,.9)]; tube([(-1.6,YB-2.25,2.0),(1.6,YB-2.25,2.0)],.05,pipeR,n=12); gauge(.85,YB-2.28,1.75,.09,.6,side=1); gauge(-.85,YB-2.28,1.72,.07,-.6,side=1); B(-1.6,1.6,YB-2.3,YB-.1,-.05,0,flo,0)
# ---------- living room furniture
with part('floA'): B(-XS,XS,YB-.1,0,-.05,0,flo,0); [B(-XS,XS,YB+.28*i,YB+.28*i+.012,0,.004,rib,0) for i in range(13)]
with part('live'):
    B(-2.05,-1.25,-3.2,-1.15,.42,.50,rib,.01); B(-2.03,-1.28,-3.15,-1.2,.50,.62,white,.05,seg=3); B(-2.05,-1.24,-2.75,-1.2,.58,.66,blank,.04,seg=3); B(-1.95,-1.40,-3.12,-2.80,.62,.74,white,.06,seg=4); B(-2.05,-1.25,-3.2,-3.16,.3,1.0,oak,.01)
    B(1.25,2.05,-2.6,-1.1,.72,.76,oak,.01); [B(a,a+.05,b,b+.05,0,.72,steel,.004) for a in(1.3,1.95) for b in(-2.55,-1.2)]; lathe([(.0001,-.04),(.036,-.04),(.040,.045),(.034,.045),(.03,-.03)],mug,(1.5,-1.35,.80),24).rotation_euler=(pi/2,0,0)
    for i,(w,h,c) in enumerate(((.03,.22,'#8a2f2a'),(.045,.25,'#2c4a6b'),(.03,.2,'#b08a3c'),(.05,.24,'#37553f'),(.025,.21,'#6b4a7a'))): B(1.95-.17,1.95,-2.5+i*.06,-2.5+i*.06+w,.76,.76+h,mat(f'bk{i}',c,.8),.003)
    rod((1.75,-1.6,.76),(1.75,-1.6,.86),.05,mat('pot','#9a5a3a',.8),r2=.06); strands(np.array([[1.75,-1.6,.88]]*60),np.array([[0,0,1.]]*60),.26,.008,green,None,.7,1.6)
    B(2.02,2.06,-1.9,-1.5,1.25,1.55,oak,.004); B(2.0,2.03,-1.87,-1.53,1.28,1.52,mat('pho','#7fa7b8',.6,'#d8c29a',5),0); [B(x,x+.14,YB+.01,YB+.014,z,z+.18,paper,0,rot=(0,a,0)) for x,z,a in((1.15,1.45,.05),(1.34,1.50,-.07),(1.2,1.72,-.03))]; rod((-1.5,-3.3,2.0),(-1.5,-3.2,1.95),.02,brass); ball(-1.5,-3.17,1.93,.035,lampM,n=14)
with part('lampW'):      # caged wall lamp beside the window
    rod((1.45,0,1.98),(1.45,-.04,1.98),.075,steel,n=24); ball(1.45,-.09,1.98,.052,lampM,(1,1.1,1.25),n=20); [tube([(1.45+.072*math.sin(a)*math.cos(b),-.05-.115*math.cos(a),1.98+.085*math.sin(a)*math.sin(b)) for a in np.linspace(-pi/2,pi/2,11)],.0035,steel,n=6) for b in(0,pi/3,2*pi/3)]
# ---------- wet room: pool with hatch, suits, beacon
PC=(0.,-1.75); PR=.62
with part('floB'):
    o=holewall(-XS,XS,YB,0,PC[0],PC[1],PR,0,flo); 
    for v_ in o.data.vertices: v_.co=(v_.co.x,v_.co.z,0)
    o=lathe([(PR+.12,0),(PR+.12,.05),(PR,.05),(PR,-.9)],steel,(PC[0],PC[1],0)); o.rotation_euler=(pi/2,0,0); [ball(PC[0]+(PR+.06)*math.cos(a),PC[1]+(PR+.06)*math.sin(a),.052,.014,brass,n=8) for a in np.linspace(0,2*pi,17)]
with part('pool'):
    g=np.random.default_rng(3); n=70; v=[]; 
    for i in range(n+1):
        for j in range(n+1): x,y=(i/n-.5)*1.3,(j/n-.5)*1.3; r=math.hypot(x,y); v.append((PC[0]+x,PC[1]+y,-.05+.014*math.sin(26*r)+.008*math.sin(31*x+2)*math.cos(27*y)))
    f=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n) if math.hypot((i+.5)/n-.5,(j+.5)/n-.5)*1.3<PR+.02]; new('w',v,f,mat('poolw','#06303a',.06,'#0a4450',5,coat=1),True)
with part('splash'):
    m=mat('drop','#cfe6ee',.05,coat=1)
    for i in range(130): a=q_.uniform(0,2*pi); r=q_.uniform(.28,.75); h=q_.uniform(.0,1.)**1.4*.75; ball(PC[0]+r*math.cos(a),PC[1]+r*math.sin(a),h,q_.uniform(.002,.006),m,(1,1,q_.uniform(1,3)),n=8)
with part('lid'):
    g=O['lid']=group('lid',(PC[0],PC[1]-PR-.06,.06)); o=lathe([(.0001,.05),(PR*.8,.05),(PR+.04,.02),(PR+.04,-.02),(.0001,-.02)],rib,(0,0,0),60,g); o.rotation_euler=(pi/2,0,0); o.location=(0,PR+.06,0); tube([(-.16,PR*1.75,.03),(-.16,PR*1.75,.12),(.16,PR*1.75,.12),(.16,PR*1.75,.03)],.016,pipeR,g)
with part('wetd'):
    for x,y,sd in((-1.75,-.95,1),(-1.75,-1.75,1),(1.78,-2.5,1)):
        rod((x,y,2.05),(x,y,1.78),.008,steel); k=26; nn=48; v=[]
        for i in range(k+1):
            u=i/k; w=(.10+.16*min(1,u*5))*(1-.25*u); [v.append((x+.10*(.5+.5*min(1,u*4))*math.sin(2*pi*j/nn)*(1+.12*math.sin(5*2*pi*j/nn+u*3)),y+w*math.cos(2*pi*j/nn)*(1+.06*math.sin(7*2*pi*j/nn)),1.80-1.25*u)) for j in range(nn)]
        new('hs',v,[(i*nn+j,(i+1)*nn+j,(i+1)*nn+(j+1)%nn,i*nn+(j+1)%nn) for i in range(k) for j in range(nn)],suitO,True)
    B(1.6,2.05,-1.6,-.6,.0,.45,rib,.02); [rod((1.82,-1.45+.24*i,.45),(1.82,-1.45+.24*i,1.05),.085,yel if i%2 else steel,n=20) for i in range(4)]; tube([(-.45+.05*math.sin(i),-3.25,2.0-.05*i) for i in range(8)],.012,dark)
with part('beacon'): rod((1.45,0,1.98),(1.45,-.05,1.98),.07,dark,n=24); ball(1.45,-.09,1.98,.055,redM,(1,1,1.2),n=20)
# ---------- sea
def ground(x0,x1,y0,y1,n,z,seed,m,amp=.16):
    g=np.random.default_rng(seed); f=sum(cv2.resize(g.normal(size=(k,k)).astype('f4'),(n+1,n+1),interpolation=cv2.INTER_CUBIC)*w for k,w in((5,1),(12,.5),(40,.16),(90,.07)))*amp; v=[(x0+(x1-x0)*i/n,y0+(y1-y0)*j/n,z+f[i,j]) for i in range(n+1) for j in range(n+1)]; return new('gr',v,[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)],m,True)
def rocks(P,m):
    for k,(x,y,z,r) in enumerate(P):
        o=ball(x,y,z,r,m,(1.3,1,.8),n=24); g=np.random.default_rng(k); ph=g.uniform(0,6,6)
        for v in o.data.vertices: c=v.co/r; v.co*=1+.16*math.sin(3*c.x+ph[0])*math.sin(4*c.y+ph[1])+.09*math.sin(7*c.z+ph[2])*math.sin(8*c.x+ph[3])
def snow(P,r,m): 
    v=[];f=[]
    for p in P: a=q_.normal(size=3); a/=np.linalg.norm(a); b=np.cross(a,q_.normal(size=3)); b/=np.linalg.norm(b); k=len(v); w=r*q_.uniform(.4,1.3); v+=[p+a*w,p+b*w,p-a*w,p-b*w]; f.append((k,k+1,k+2,k+3))
    return new('snow',v,f,m)
snm=mat('snm','#a9c3c6',.9,emit=.06)
with part('sea'):
    ground(-12,12,.4,26,120,-.25,2,silt); rocks([(-2.2,3.6,-.1,.7),(2.6,5.,-.1,1.),(-4,8,0,1.6),(1.2,2.9,-.15,.28),(4,3.4,-.1,.5)],rock); P=np.stack([q_.uniform(-3,3,900),.25+q_.uniform(0,1,900)**1.3*7,q_.uniform(-.2,3.4,900)],1); snow(P,.006,snm)
with part('ext'):      # the station from outside
    X=EX; hull=haze(mat('hull','#a9a48f',.55,'#6e6a58',1.1,.25,7),15.,SEA,.35); hullr=haze(mat('hullr','#8a3b22',.6,'#54301f',1.3,.25,7),15.,SEA,.35); exd=haze(mat('exd','#2a3032',.7),15.,SEA,.35); silt2=haze(mat('silt2','#5f6a62',.95,'#3f4a46',.5,.7,2),13.,SEA,.35); rock2=haze(mat('rock2','#3c4643',.95,'#252d2b',1,.9,2),13.,SEA,.35); wing=mat('wing','#ffb860',.4,emit=2.6)
    o=ground(X-30,X+30,-22,40,170,-1.3,4,silt2,.32); rocks([(X-5,-3,-1.2,1.1),(X+5.4,-1.5,-1.2,1.5),(X+4,-6,-1.3,.8),(X-9,6,-1,3),(X+10,9,-1,4),(X-3.4,-7,-1.35,.5)],rock2)
    n=64; P=[(.0001,-5.3),(.9,-5.2),(1.6,-4.8),(2.0,-4.1),(2.1,-3.6),(2.1,3.6),(2.0,4.1),(1.6,4.8),(.9,5.2),(.0001,5.3)]; o=lathe(P,hull,(X,0,1.5),n); o.rotation_euler=(0,0,pi/2); 
    for x in(-3.4,-1.7,1.7,3.4): o=lathe([(2.1,-.08),(2.2,-.08),(2.2,.08),(2.1,.08)],hullr,(X+x,0,1.5),n); o.rotation_euler=(0,0,pi/2)
    for x in(-3.2,3.2):
        for y in(-1.4,1.4): rod((X+x,y,.4),(X+x*1.12,y*1.35,-1.4),.13,exd); rod((X+x*1.12,y*1.35,-1.25),(X+x*1.12,y*1.35,-1.45),.4,exd,n=20)
    c=(X,-2.16,1.75); lathe([(.50,.3),(.66,.25),(.66,-.10),(.52,-.14),(.50,-.10)],exd,c,48); lathe([(.0001,0),(.52,0)],wing,(c[0],c[1]-.02,c[2]),48); [rod((X-.52,c[1]-.08,c[2]),(X+.52,c[1]-.08,c[2]),.012,exd) for _ in(0,)]; rod((X,c[1]-.08,c[2]-.52),(X,c[1]-.08,c[2]+.52),.012,exd)
    for x in(-2.55,2.55): lathe([(.0001,-.02),(.22,-.02)],wing,(X+x,-2.13,1.95),32); lathe([(.22,.2),(.31,.2),(.31,-.05),(.22,-.05)],exd,(X+x,-2.1,1.95),32)
    rod((X+1,.0,3.5),(X+1,0,4.6),.5,hull,n=32); rod((X+1,0,4.5),(X+1,0,16),.06,exd); rod((X-2,0,3.5),(X-2,0,5.6),.03,exd); ball(X-2,0,5.65,.07,haze(mat('bcn','#ff2410',.4,emit=12),40,SEA,.3),n=12); [rod((X-4.2,-1.3-.5*i,3.0-.9*i),(X+4.2,-1.3-.5*i,3.0-.9*i),.05,exd,n=8) for i in(0,)]; [rod((X+4.4+.0*i,-1.2+.8*i,-1.1),(X+4.4,-1.2+.8*i,.9),.33,hullr,n=24) for i in range(3)]
    P=np.stack([X+q_.uniform(-7,7,1600),-13+q_.uniform(0,1,1600)*13,q_.uniform(-1,8,1600)],1); snow(P,.012,snm)
# ---------- people
V3_=V3; C3=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); ST=PP.STAND; LG=PP.LEGS
def attach(h,g,bone):
    b=PP.BI[bone]; R3=C3@h.Rw[b]@C3.T; t=V3(h.T[b])-Matrix(R3.tolist())@V3(h.J[b]); q=group('att'); q.parent=g; q.matrix_local=Matrix.Translation(t)@Matrix(R3.tolist()).to_4x4(); return q
def cloth_tex(n,top,bot,rib_=0):      # plain knitted jumper and work trousers in the layout of male_casualsuit01
    a=cv2.imread(f'{PP.D}/textures/clothes-male_casualsuit01.webp')[...,:3].astype('f4'); H_,W_=a.shape[:2]; g=np.random.default_rng(3); l=a.mean(2); l/=np.median(l); y,x=np.mgrid[0:H_,0:W_]/H_; jeans=(x>.34)&(x<.715); z=cv2.GaussianBlur(g.normal(size=(H_,W_)).astype('f4'),(0,0),.6); z/=z.std(); hi=lambda c:np.float32([int(c[i:i+2],16) for i in(5,3,1)]); o=np.where(jeans[...,None],hi(bot),hi(top))*np.clip(.55+.45*l,.5,1.5)[...,None]*(1+.05*z)[...,None]
    if rib_: o*=(1+.07*np.sign(np.sin(x*W_*.9))*(~jeans))[...,None]
    f=f'{TMP}/{n}.png'; cv2.imwrite(f,np.clip(o,0,255)); return f
def soft_face(h,name,beard=0,pale=0):      # uneven skin for the woman, short beard for the man
    if beard: real_face(h,name,TMP); im=cv2.imread(h.o['skin']).astype('f4'); _,pos=raster_keep[name]; 
    else: im,pos=raster(h)
    m=marks(h); ok=np.isfinite(pos[...,0]); p=np.nan_to_num(pos,nan=9.); x,y,z=p[...,0],p[...,1],p[...,2]; g=np.random.default_rng(6); H_,W_=x.shape; my=m['M'][1]; ey=(m['L'][1]+m['R'][1])/2; ex=abs(m['L'][0])
    def mix(a,c): q=(np.clip(a,0,1)*ok)[...,None]; im[:]=im*(1-q)+np.float32(c)*q
    if beard:
        lp=np.hypot(x/.0245,(y-my)/.0078); jaw=sst(ey-.034,ey-.056,y)*sst(.016,.036,abs(x)+.55*np.clip(my+.016-y,0,1)+.022*(y<my-.012)); mus=1-sst(.75,1.05,np.hypot(x/.036,(y-my-.016)/.010)); b=np.clip(np.maximum(jaw,mus),0,1)*sst(.85,1.15,lp)*sst(my-.085,my-.055,y); n=cv2.GaussianBlur((g.random((H_,W_))>.6).astype('f4'),(0,0),.8); mix(b*np.clip(.42+.5*n,0,.88),(28,40,62))
    else:
        for sg in(1.6,14): n=cv2.GaussianBlur(g.normal(size=(H_,W_)).astype('f4'),(0,0),sg); n/=n.std(); im*=(1+.028*n*ok)[...,None]
        for sd in(-1,1): mix(.22*np.exp(-(((x-sd*ex)/.017)**2+((y-(ey-.017))/.007)**2)),(70,60,110)); mix(.13*np.exp(-(((x-sd*(ex+.012))/.019)**2+((y-(ey-.040))/.015)**2)),(84,78,200))
        mix(.42*(1-sst(.6,1.1,np.hypot(x/.0265,(y-my)/.0105)))*(z>m['M'][2]-.03),(62,58,168)); fr=cv2.GaussianBlur((g.random((H_,W_))>.9975).astype('f4'),(0,0),1.1)*5; mix(.30*np.clip(fr,0,1)*(y>my+.01)*(y<ey+.01),(50,74,120))
    f=f'{TMP}/skin_{name}.png'; cv2.imwrite(f,np.clip(im,0,255)); h.o['skin']=f
raster_keep={}
def texture(h,f): [k[1].__setitem__('texture',f) for k in h.px if k[0]=='clothes' and k[1]['id'].startswith('male_casualsuit')]
TK=dict(gender=1,age=.30,muscle=.62,weight=.55,skin='middleage_caucasian_male',hair='short02',hairColor='#6b4f34',eyebrows='eyebrow006',eyebrowColor='#4a3422',eyes='grey')
MK=dict(gender=0,age=.14,muscle=.45,weight=.42,african=.1,caucasian=.9,skin='young_caucasian_female',hair='long01',hairColor='#4c3226',eyebrows='eyebrow009',eyebrowColor='#4a2e20',eyes='brown',skinTint='#f3dccb')
import copy; CL=['male_casualsuit01','shoes02']
def mk(k,f): 
    h=PP.Human(clothes=CL,**k); h.px=[(a,dict(b),c,d) for a,b,c,d in h.px]; texture(h,f); return h
JT,JM,SU=cloth_tex('jt','#3d4a46','#2b2d31',1),cloth_tex('jm','#8c3a26','#2c3644',1),cloth_tex('su','#d9731a','#d9731a')
TOM=mk(TK,JT); MIA=mk(MK,JM); TOMD=mk(TK,SU); MIAD=mk(MK,SU)
raster_keep['tom']=raster(TOM); soft_face(TOM,'tom',1); TOMD.o['skin']=TOM.o['skin']; soft_face(MIA,'mia'); MIAD.o['skin']=MIA.o['skin']
for h in(TOM,MIA,TOMD,MIAD): h.R0=marks(h)
def board_img(n,t):
    im=Image.new('RGB',(900,640),'#e9e8e0'); d=ImageDraw.Draw(im); g=np.random.default_rng(4); F='/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf'; L_=t.split('|'); sz=min(210,int(560/len(L_)*.86))
    while max(ImageFont.truetype(F,sz).getlength(l) for l in L_)>800: sz-=6
    for i,l in enumerate(L_):
        ft=ImageFont.truetype(F,sz); x=450-ft.getlength(l)/2
        for c in l:
            q=Image.new('L',(sz*2,sz*2),0); ImageDraw.Draw(q).text((sz,sz),c,255,ft,'mm',stroke_width=3); q=q.rotate(g.uniform(-7,7)); w=ft.getlength(c); im.paste((22,24,40),(int(x+w/2-sz),int(320+(i-(len(L_)-1)/2)*sz*1.12-sz+g.uniform(-6,6))),q); x+=w
    a=np.array(im).astype('f4'); a*=(1+.03*g.normal(size=a.shape[:2]))[...,None]; f=f'{TMP}/bd_{n}.png'; cv2.imwrite(f,np.clip(a,0,255)[...,::-1]); return f
def imgmat(n,f,em):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; I=nt.nodes['Principled BSDF'].inputs; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); nt.links.new(t.outputs[0],I['Base Color']); nt.links.new(t.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=em; I['Roughness'].default_value=.5; return m
def air_img(n,t):
    im=Image.new('RGB',(400,300),'#04120c'); d=ImageDraw.Draw(im); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',64); d.text((200,62),'AIR LEFT',(70,230,140),F.font_variant(size=58),'mm'); d.text((200,180),t,(255,70,40),F.font_variant(size=124),'mm'); f=f'{TMP}/air_{n}.png'; im.save(f); return f
BD={n:imgmat('bd'+n,board_img(n,t),.10) for n,t in dict(a="THAT'S|NOT ME|IN THERE!",b='THE|DARK',c="THAT'S|NOT ME").items()}; AR={n:imgmat('ar'+n,air_img(n,t),1.6) for n,t in dict(a='4:00',b='2:00').items()}
visD=mat('visD','#020304',.06,coat=1)
def helmet(h,g,lampon=True,black=False):
    q=attach(h,g,'Head'); k=h.R0; P=h.P[h.P[:,1]>k['L'][1]-.02]; zc=(P[:,2].max()+P[:,2].min())/2; c=V3((0,k['L'][1]-.012,zc+.012)); r=.172; n=64; m_=40; cut=math.radians(56); V=[];F=[]
    for i in range(m_+1):      # polar axis points forward (-y)
        a=cut+(pi-cut)*i/m_
        for j in range(n): b=2*pi*j/n; V.append((c.x+r*math.sin(a)*math.cos(b),c.y-r*1.02*math.cos(a),c.z+r*1.08*math.sin(a)*math.sin(b)))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m_) for j in range(n)]; new('helm',V,F,yel,True,q)
    o=new('helmin',[tuple(c+(Vector(v)-c)*.965) for v in V],F,rub,True,q)
    R=r*math.sin(cut); yf=c.y-r*1.02*math.cos(cut); pts=[(c.x+(R+.004)*math.cos(a),yf,c.z+(R+.004)*1.08*math.sin(a)) for a in np.linspace(0,2*pi,49)]; tube(pts,.013,brass,q,n=10); [ball(c.x+(R+.006)*math.cos(a),yf-.012,c.z+(R+.006)*1.08*math.sin(a),.0055,steel,par=q,n=8) for a in np.linspace(0,2*pi,13)[:-1]]
    V=[];k_=10
    for i in range(k_+1):
        a=cut*i/k_; [V.append((c.x+r*math.sin(a)*math.cos(2*pi*j/n),c.y-r*1.02*math.cos(a)*1.0,c.z+r*1.08*math.sin(a)*math.sin(2*pi*j/n))) for j in range(n)]
    new('vis',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k_) for j in range(n)],visD if black else visor,True,q)
    o=quad(.20,.15,VIS,q); o.location=(c.x,c.y-r*.90,c.z-.088); o.name='visfog'
    for sd in(-1,1): rod((c.x+sd*(r+.02),c.y+.02,c.z+.10),(c.x+sd*(r+.02),c.y-.07,c.z+.095),.026,dark,q,n=18); rod((c.x+sd*(r+.02),c.y-.071,c.z+.095),(c.x+sd*(r+.02),c.y-.075,c.z+.095),.021,mat('hl','#eaf6ff',.3,emit=16) if lampon else white,q,n=18)
    if lampon: l=light('POINT',(c.x+.03,c.y-.150,c.z+.085),1.1,'#ffe3c4',.03,par=q); l.name='hlight'
    q2=attach(h,g,'Spine2'); j=h.J[PP.BI['Neck']]; cc=V3((0,j[1]-.055,j[2]+.012)); o=lathe([(.16,-.05),(.165,-.03),(.15,.02),(.13,.03)],rub,tuple(cc),48,q2); o.rotation_euler=(-pi/2,0,0)
    # straps, weight belt, tank, hose
    y1=h.J[PP.BI['Spine2']][1]; zb=h.P[(abs(h.P[:,1]-y1)<.05)&(abs(h.P[:,0])<.12)][:,2]
    for sd in(-1,1): x=sd*.10; zf=h.P[(abs(h.P[:,0]-x)<.02)&(abs(h.P[:,1]-y1)<.02)][:,2].max()+.052; tube([V3((x,j[1]-.03,j[2]-.02)),V3((x,j[1]-.055,j[2]+.085)),V3((x,y1,zf)),V3((x*1.15,y1-.16,zf-.01))],.017,rub,q2,n=10); B(x-.022,x+.022,V3((0,0,zf+.02)).y-.006,V3((0,0,zf+.02)).y+.006,y1-.02,y1+.02,steel,.004,q2)
    b=V3((0,y1,zb.min()-.13)); rod(b+Vector((0,0,-.30)),b+Vector((0,0,.20)),.088,yel,q2,n=28); rod(b+Vector((0,0,.2)),b+Vector((0,0,.28)),.03,brass,q2)
    a0=b+Vector((0,0,.28)); tube([a0,a0+Vector((.12,0,.03)),a0+Vector((.20,-.10,.0)),Vector((c.x+.17,c.y+.07,c.z-.09))],.016,rub,q2,n=10)
def dress(n,h,g,helm,lampon,black):
    J=h.T; names=PP.BN; hand=[i for i,b in enumerate(names) if 'Hand' in b]
    for o in list(g.children):
        if o.name.startswith(n+'_body'):
            o.data.materials.append(glove); me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); JB=np.stack([J[:,0],-J[:,2],J[:,1]],1); nr=np.argmin(np.linalg.norm(co[:,None]-JB[None],axis=2),1); hh=np.isin(nr,hand); 
            for p in me.polygons:
                if hh[p.vertices[0]]: p.material_index=1
        if o.name.startswith(n+'_clothes'): q=o.modifiers.new('d','DISPLACE'); q.strength=.020; q.mid_level=0
        if o.name.startswith(n+'_hair') and helm and h is MIAD:      # long hair tucked into the suit
            me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); z=co.reshape(-1,3)[:,2]; import bmesh; b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); zc=h.joint('Neck')[1]+.02; bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<zc],context='VERTS'); b.to_mesh(me); b.free()
    for sd in('Left','Right'): a=Vector((*[JB_:=V3(h.joint(sd+'Hand'))],)[0]); b=V3(h.joint(sd+'ForeArm')); d=(b-a).normalized(); rod(a-d*.005,a+d*.05,.040,glove,g,n=24); rod(a+d*.022,a+d*.15,.067,glove,g,r2=.073,n=32); rod(a+d*.085,a+d*.088,.0725,rub,g,n=32)
    if helm: helmet(h,g,lampon,black)
def man(n,h,pose,face={},diver=0,helm=1,lampon=True,black=False,board=None,air=None):
    with part(n):
        g=O[n]=h.build(n,pose,face)
        if diver: dress(n,h,g,helm,lampon,black)
        if board: p,w=board; o=group('bd'); o.parent=g; o.location=p; o.rotation_euler=(-.12,0,0); B(-.20,.20,-.0,.014,-.145,.145,dark,.006,o); q=quad(.38,.272,BD[w],o); q.location=(0,-.001,0)
        if air: p,w=air; o=group('ar'); o.parent=g; o.location=p; o.rotation_euler=(-.1,0,0); B(-.060,.060,0,.03,-.052,.065,rub,.012,o); q=quad(.10,.075,AR[w],o); q.location=(0,-.0015,.012); tube([Vector((0,.015,-.05)),Vector((.01,.05,-.14)),Vector((.10,.12,-.2)),Vector((.22,.22,-.1))],.010,rub,o)
    k=h.R0; f=lambda p:V3(h.Rw[PP.BI['Head']]@(p-h.J[PP.BI['Head']])+h.T[PP.BI['Head']]); EY[n]=f((k['L']+k['R'])/2); MO_[n]=f(k['M'])
MO_={}
W_=lambda w:dict(eyeWideLeft=w,eyeWideRight=w); BI_=lambda w:dict(browInnerUpLeft=w,browInnerUpRight=w); BD_=lambda w:dict(browDownLeft=w,browDownRight=w)
FEAR=dict(BI_(.8),**W_(.55),mouthFrown=.3,jawOpen=.05); SHOCK=dict(BI_(.9),**W_(.95),jawOpen=.22); GRIN=dict(mouthSmile=.95,**W_(.75)); JOY=dict(BI_(.5),mouthSmile=.75,jawOpen=.12); PLEAD=dict(BI_(1.),**W_(.5),jawOpen=.14,mouthFrown=.2)
hd=lambda p,y=0:{'Neck':((1,0,0),p*.5),'Head':((1,0,0),p*.5)} if not y else {'Neck':((0,1,0),y*.5),'Head':((0,1,0),y*.5)}
S0=lambda **k:dict(dict(ST),**k)
def exported():
    # Mia
    man('mKnock',MIA,S0(gaze=(0,3),turn=hd(3)),dict(SHOCK,jawOpen=.10)); man('mLook',MIA,S0(gaze=(0,0)),FEAR); man('mShock',MIA,S0(gaze=(0,2),turn=hd(-3)),SHOCK); man('mAsk',MIA,S0(gaze=(-4,0)),dict(FEAR,jawOpen=.2,**BD_(.2))); man('mSide',MIA,S0(gaze=(26,-2),turn=hd(0,10)),dict(FEAR,jawOpen=.03))
    man('mTurn',MIA,S0(gaze=(20,2),turn=dict(hd(0,58),Spine1=((0,1,0),22))),FEAR); man('mSee',MIA,S0(gaze=(20,-4),turn=hd(0,22)),dict(SHOCK,jawOpen=.10)); [man(f'mLever{i}',MIA,dict(aim=dict(ST['aim']),hand=dict(Right=((-.10,1.40-.11*i,.42),(-.8,-.6,0))),curl=dict(Left=.35,Right=.85),gaze=(0,0)),FEAR) for i in(0,1)]
    man('mPalm',MIA,dict(aim=dict(ST['aim'],RightHand=(.05,1,.12)),hand=dict(Right=((-.27,1.40,.38),(-.8,-.6,0))),curl=dict(Left=.35,Right=.05),gaze=(0,0)),PLEAD)
    f=lambda a,bd:dict(aim=dict(LeftUpLeg=(.03,-1,.75*a+.15),LeftLeg=(.01,-1,.55*a-.25-(0 if a>0 else .9)),RightUpLeg=(-.03,-1,-.75*a+.15),RightLeg=(-.01,-1,-.55*a-.25-(0 if a<0 else .9)),LeftArm=(.25,-1,-.8*a),LeftForeArm=(-.1,-.15,1),RightArm=(-.25,-1,.8*a),RightForeArm=(.1,-.15,1)),curl=dict(Left=.6,Right=.6),turn={'Spine':((1,0,0),14),'Neck':((1,0,0),-7)})
    [man(f'mRun{i}',MIA,f(a,0),dict(SHOCK,jawOpen=.35)) for i,a in enumerate((1,-1))]
    man('mPush',MIA,dict(aim=dict(LeftUpLeg=(.08,-1,.5),LeftLeg=(.02,-1,-.35),RightUpLeg=(-.08,-1,-.35),RightLeg=(-.02,-1,-.45)),hand=dict(Left=((.16,1.25,.50),(.8,-.5,-.3)),Right=((-.16,1.25,.50),(-.8,-.5,-.3))),turn={'Spine':((1,0,0),16)},root=(0,-.06,0),curl=dict(Left=.1,Right=.1)),FEAR)
    for i,(z,l,y) in enumerate(((.42,52,.46),(.62,30,.42))): man(f'mPull{i}',MIA,dict(aim=dict(LeftUpLeg=(.22,-1,.75-.3*i),LeftLeg=(.05,-1,-.55+.2*i),RightUpLeg=(-.22,-1,.75-.3*i),RightLeg=(-.05,-1,-.55+.2*i)),root=(0,-.14+.08*i,-.1),hand=dict(Left=((.13,z,y),(.8,-.3,-.3)),Right=((-.13,z,y),(-.8,-.3,-.3))),turn={'Spine':((1,0,0),l),'Neck':((1,0,0),-20)},curl=dict(Left=.9,Right=.9)),dict(FEAR,**BD_(.4),jawOpen=.15))
    man('mJoy',MIA,S0(gaze=(0,-8),turn=hd(8)),JOY); man('mWin',MIA,S0(gaze=(0,2)),dict(FEAR,jawOpen=.03)); man('mBreath',MIA,S0(gaze=(0,-8),turn=hd(4)),dict(BI_(.6),jawOpen=.30,mouthPucker=.7))
    for i in range(7): e=i/6; man(f'mEnd{i}',MIA,S0(gaze=(0,-10+12*min(1,e*1.6)),turn=hd(4-6*e)),dict(BI_(.6*(1-e)),jawOpen=.30*(1-e)**2+.02,mouthPucker=.7*(1-e)**2,mouthSmile=.95*max(0,e-.3)/.7,**W_(.15+.6*e)))
    # Tom inside (the copy)
    man('tStand',TOM,S0(),{}); man('tCalm',TOM,S0(gaze=(0,1),turn=hd(3)),W_(.2)); [man(f'tTalk{i}',TOM,S0(gaze=(0,2),turn=hd(5)),dict(BD_(.25),**W_(.25),jawOpen=j)) for i,j in enumerate((.03,.14,.26))]; [man(f'tWh{i}',TOM,S0(gaze=(-16,-6),turn=hd(0,-14)),dict(W_(.35),jawOpen=j,mouthSmile=.15)) for i,j in enumerate((.02,.12))]
    LEAN=dict(ST,turn={'Spine':((1,0,0),9),'Neck':((1,0,0),2),'Head':((1,0,0),-5)},gaze=(0,0)); man('tLean',TOM,LEAN,dict(W_(.3),jawOpen=.07)); [man(f'tLt{i}',TOM,dict(LEAN,gaze=(24,0)),dict(W_(.35),jawOpen=j,mouthSmile=.12)) for i,j in enumerate((.04,.16))]; man('tGrin',TOM,S0(gaze=(0,2),turn=hd(6)),GRIN); man('tGrin0',TOM,S0(gaze=(0,0),turn=hd(4)),dict(W_(.3),mouthSmile=.2))
    # divers
    D=lambda n,p,f,h=TOMD,**k:man(n,h,p,f,diver=1,**k)
    KR=float(os.environ.get('KR',-70)); KN=lambda z:dict(aim=dict(ST['aim'],RightHand=(.06,1,.10)),hand=dict(Right=((-.07,1.42,z),(-.9,-.7,0))),curl=dict(Left=.3,Right=.06),turn=dict(hd(12),RightHand=((0,1,0),KR))); D('dKn0',KN(.43),{},lampon=False,black=True); D('dKn1',KN(.545),{},lampon=False,black=True)
    for i in range(5): e=i/4; D(f'dUp{i}',S0(turn=hd(27*(1-e)**1.2-2*e),gaze=(0,-6*(1-e))),dict(PLEAD,jawOpen=.12*e),black=i==0); D(f'xUp{i}',S0(turn=hd(27*(1-e)**1.2-2*e),gaze=(0,-6*(1-e))),dict(PLEAD,jawOpen=.12*e),MIAD,black=i==0)
    HB=lambda y:dict(Left=((.245,y,.36),(.9,-.5,-.2)),Right=((-.245,y,.36),(-.9,-.5,-.2))); BP=lambda y:dict(aim=dict(ST['aim'],LeftHand=(-.35,.5,.8),RightHand=(.35,.5,.8)),hand=HB(y),curl=dict(Left=.55,Right=.55),turn=hd(2),gaze=(0,2))
    D('dBa',BP(1.20),PLEAD,board=((0,-.40,1.27),'a')); D('dBb',BP(1.20),dict(PLEAD,jawOpen=.3),board=((0,-.40,1.27),'b')); D('xBc',BP(1.14),PLEAD,MIAD,board=((0,-.40,1.20),'c'))
    AI=lambda:dict(aim=dict(ST['aim'],RightHand=(.9,.35,.3)),hand=dict(Left=((.10,1.22,.36),(.8,-.6,-.1)),Right=((-.19,1.24,.36),(-.9,-.4,0))),curl=dict(Left=.7,Right=.35),turn=hd(8),gaze=(0,-4)); D('dAa',AI(),PLEAD,air=((.06,-.43,1.33),'a')); D('dAb',AI(),dict(PLEAD,eyeBlinkLeft=.3,eyeBlinkRight=.3),air=((.06,-.43,1.33),'b'))
    D('dPalm',dict(aim=dict(ST['aim'],RightHand=(.0,1,.1),LeftHand=(0,1,.1)),hand=dict(Right=((-.25,1.42,.42),(-.9,-.5,0)),Left=((.25,1.36,.42),(.9,-.5,0))),curl=dict(Left=.05,Right=.05),turn=hd(0)),dict(PLEAD,jawOpen=.3))
    CLB=dict(aim=dict(LG),hand=dict(Left=((.40,1.14,.34),(.8,.3,-.4)),Right=((-.40,1.14,.34),(-.8,.3,-.4))),curl=dict(Left=.1,Right=.1),turn={'Spine':((1,0,0),18),'Neck':((1,0,0),-16)}); D('cHelm',CLB,PLEAD); [D(f'cGasp{i}',CLB,dict(BI_(.8),jawOpen=j,**W_(.2)),helm=0) for i,j in enumerate((.55,.25))]
    D('rTom',S0(gaze=(0,1)),dict(BI_(.6),jawOpen=.12,mouthSmile=.25),helm=0); D('rTomF',S0(gaze=(0,2),turn=hd(-3)),dict(SHOCK,jawOpen=.16),helm=0); D('rBack',dict(ST,aim=dict(ST['aim'],RightArm=(-.5,-1,.35),RightForeArm=(-.3,-.2,1),LeftArm=(.5,-1,.3),LeftForeArm=(.3,-.2,1),RightHand=(-.1,.8,.6),LeftHand=(.1,.8,.6)),curl=dict(Left=.1,Right=.1),turn={'Spine':((1,0,0),-7)}),SHOCK,helm=0); [D(f'rTk{i}',S0(gaze=(0,1),turn=hd(3)),dict(FEAR,jawOpen=j),helm=0) for i,j in enumerate((.04,.24))]
exported()
for m in bpy.data.materials:
    if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
    I=m.node_tree.nodes['Principled BSDF'].inputs
    if m.name.startswith(('short','long')): L_=m.name.startswith('long'); I['Roughness'].default_value=.48 if L_ else .72; I['Specular IOR Level'].default_value=.5 if L_ else .25
    if m.name.startswith('skin'): I['Roughness'].default_value=.50; I['Specular IOR Level'].default_value=.45; I['Subsurface Weight'].default_value=.22; I['Subsurface Radius'].default_value=(.012,.005,.003)
    if 'casualsuit' in m.name: I['Sheen Weight'].default_value=.15; I['Roughness'].default_value=.9
# ---------- fog patches, flood water, light, camera
with part('fog'): O['fog']=quad(.34,.30,FOG); O['fog'].location=(0,.055,ZW)
with part('fogS'): O['fogS']=quad(.34,.34,FOGS); O['fogS'].location=(0,.055,ZW)
with part('puff'): O['puff']=quad(.34,.26,PUF)
with part('flood'):      # water behind the window of the door
    fm=glassmat('fm',.02,'#9fdcd8'); o=O['flood']=group('flood',(0,YB-.06,0)); B(-.9,.9,0,.001,-1.6,0,fm,0,o); tube([(-.5+.05*i,0,.004*math.sin(i*1.7)) for i in range(21)],.0035,mat('men','#bfe8ea',.2,emit=.2),o,n=8); q=new('fs',[(-.9,0,0),(.9,0,0),(.9,-2,0),(-.9,-2,0)],[(0,1,2,3)],glassmat('fs',.25,'#c4ecec'),par=o)
for k_ in('fill','key','rim'): O[k_]=area(0,0,0,.6,.6,0,'#ffffff'); O[k_].visible_glossy=False
O['lamp']=light('POINT',(1.43,-.24,1.98),0,'#ffbf78',.06); O['bunk']=light('POINT',(-1.45,-3.0,1.9),0,'#ffb870',.05); O['ceil']=area(0,-1.7,2.45,.5,1.2,0,'#cfe6e6'); O['red']=light('POINT',(1.40,-.26,1.98),0,'#ff2a14',.06); O['red2']=light('POINT',(-1.6,-3.0,2.2),0,'#ff2a14',.06); O['cold']=area(0,-1.7,2.45,.4,.4,0,'#bfe4ff'); O['floodl']=light('SPOT',(.25,.22,2.75),0,'#d5f0ff',.05,80); O['beh']=area(0,YB-1.0,2.4,.6,.6,0,'#ffd09a'); O['deep']=area(0,7,6,6,6,0,'#2f7f9c',(0,0,0)); O['moon']=sun((.35,.15,0),0,'#4f9fb8',.3); O['wglow']=light('SPOT',(EX,-2.3,1.75),0,'#ffbf70',.3,120); O['eflood']=light('SPOT',(EX-2.3,-2.6,4.2),0,'#cfeaff',.1,70)
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.02
def at(o,p,t,roll=0): o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def eye(n,p,m=0): return Vector(p[:3])+Matrix.Rotation(p[3],3,'Z')@(MO_ if m else EY)[n]
ALL=[o for v in SETS.values() for o in v]; LT=('lamp','bunk','ceil','red','red2','cold','floodl','beh','deep','moon','wglow','eflood'); HL=[o for o in ALL if o.name.startswith('hlight')]
def state(parts,cam_,who=(),lights={},area_={},amb=('#0c2a38',.05),exp=0,f=0,foc=None,roll=0,door=0,lid=0,fog=None,puff=None,vis=.0,flood=0,hl=1.):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=foc or (Vector(p)-Vector(t)).length; s.view_settings.exposure=exp; parts=list(parts)
    if fog: parts.append('fogS' if len(fog)>4 else 'fog'); o=O[parts[-1]]; o.location=(fog[0],.055,fog[1]); o.scale=(fog[2],1,fog[2]); FOGv.outputs[0].default_value=FOGSv.outputs[0].default_value=fog[3]
    if puff: parts.append('puff'); o=O['puff']; at(o,puff[0],p); o.rotation_euler=((Vector(p)-Vector(puff[0])).to_track_quat('-Y','Z')).to_euler(); o.scale=(puff[1],)*3; PUFv.outputs[0].default_value=puff[2]
    if flood: parts.append('flood'); O['flood'].location.z=flood
    VISv.outputs[0].default_value=vis; on=set(o for n in parts+[w[0] for w in who] for o in SETS[n])
    for o in ALL: o.hide_render=o not in on
    for w in who: O[w[0]].location=w[1][:3]; O[w[0]].rotation_euler=(0,0,w[1][3]); O[w[0]].scale=(w[2],)*3 if len(w)>2 else (1,1,1)
    for o in HL: o.data.energy=.42*hl
    O['door'].rotation_euler=(0,0,math.radians(door)); O['lid'].rotation_euler=(math.radians(lid),0,0)
    for k in LT: e=lights.get(k,0); O[k].data.energy=e; O[k].hide_render=not e
    at(O['floodl'],(.25,.22,2.75),(0,.95,1.3)); at(O['deep'],(0,7,6),(0,3,0)); at(O['wglow'],(EX,-2.3,1.75),(EX,-6,-.5)); at(O['eflood'],(EX-2.3,-2.6,4.2),(EX-1.,-3.6,-1))
    for k in('fill','key','rim'):
        q=area_.get(k); O[k].data.energy=q[2] if q else 0; O[k].hide_render=not q
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3])[:3]; O[k].data.size=O[k].data.size_y=q[4] if len(q)>4 else .5
    bg.inputs[0].default_value=hx(amb[0]); bg.inputs[1].default_value=amb[1]
def render(path,w=720,spp=14): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2; c.denoising_quality='FAST' if spp<=12 else 'HIGH'; c.denoising_prefilter='FAST'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96; s.render.filepath=path; bpy.ops.render.render(write_still=True)
