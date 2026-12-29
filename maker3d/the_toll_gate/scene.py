"""The toll gate: tunnel mouth, wet road, booth, barrier, an old car, one woman at four ages, the gate keeper. Metres.
Road runs along y, tunnel mouth at y=TY, car drives towards -y, booth on the +x side (driver's side)."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; TY=17.
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
road=mat('road','#101318',.22,'#22272d',1.6,.12,60,coat=.25); conc=mat('conc','#4d4f4e',.8,'#77776f',1.3,.3,14); tile=mat('tile','#57594f',.35,'#7c7c6c',.8,.1,9); rock=mat('rock','#4c525a',.95,'#7e7c74',.5,.8,3); kerb=mat('kerb','#8d8d86',.7,'#b0afa5',5,.2)
cream=mat('cream','#d8cfb4',.45,'#c4b999',3,.08,20); green=mat('green','#1f5a4c',.4,'#2a6f5e',3,.06,20,coat=.3); woodp=mat('woodp','#4a2c18',.5,'#74492a',4,.15,stretch=(6,6,.6)); blk=mat('blk','#0b0c0e',.4); chrome=mat('chrome','#dfe4e8',.12,metal=1); steel=mat('steel','#9aa2aa',.35,metal=.9)
paint=mat('paint','#7fb8c4',.22,'#8ac3ce',2,0,coat=1); inner=mat('inner','#3a2420',.7,'#4c302a',6,.15); rub=mat('rub','#0a0a0b',.7); white=mat('white','#eeeae0',.5); red=mat('red','#c51f1a',.35,coat=.5); redw=mat('redw','#c9241d',.5); yel=mat('yel','#c9a53a',.6); pine=mat('pine','#0d1a16',.95,'#1a3028',3,.5); ledb=mat('ledb','#050506',.9); trunk=mat('trunk','#1c1510',.9)
hl=mat('hl','#fff0cf',.3,emit=30); chl=mat('chl','#f2f6ff',.3,emit=60); lampm=mat('lampm','#ffb765',.5,emit=9); led=mat('led','#ff0a02',.5,emit=.5); warm=mat('warm','#ffd9a0',.5,emit=6); brass=mat('brass','#e0b862',.42,'#cfa04a',5,.01,30,metal=.75); ink=mat('ink','#1a1206',.6); petal=mat('petal','#f6f4ee',.6,sheen=.3); leaf=mat('leaf','#2e5a2c',.6,'#437a3c',9); paper=mat('paper','#b9966a',.8); rust=mat('rust','#4a3a2c',.9,'#7d4a2a',2.2,.5,12); oldp=mat('oldp','#8d8872',.85,'#5c4c38',2.0,.4,10); tail=mat('tail','#ff2010',.4,emit=12); truckm=mat('truck','#15171a',.4,coat=.4)
AF=bpy.data.fonts.load(subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True)); SF=bpy.data.fonts.load(subprocess.check_output(['fc-match','-f','%{file}','Crimson Text'],text=True))
def text(t,size,loc,rot,m,par=None,font=AF,ext=.004):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=font; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); s.collection.objects.link(o); o.parent=par; return o
H2=math.pi/2; FX=(H2,0,-H2); FY=(H2,0,0)     # text facing -x, text facing -y
def light(kind,p,e,c,r=.05,par=None,rot=(0,0,0),ang=60,blend=.6):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=blend
    o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=rot; s.collection.objects.link(o); o.parent=par; return o
def tree(x,y,z,h):
    v=[];f=[];n=16
    for i in range(9):
        u=i/9; r=h*.2*(1-u)**.85+.1; z0=z+h*(.08+u*.85); k=len(v); v.append((x,y,z0+h*.2))
        for j in range(n): a=2*math.pi*j/n; q=r*(1.15 if j%2 else .7)*R.uniform(.85,1.15); v.append((x+q*math.cos(a),y+q*math.sin(a),z0-R.uniform(0,.05)*h))
        f+=[(k,k+1+j,k+1+(j+1)%n) for j in range(n)]
    new('tree',v,f,pine); rod((x,y,z-1),(x,y,z+h*.5),h*.018,trunk,n=8)
# ---------- road, tunnel, hill
AR,AH=3.3,1.9        # arch radius, wall height
arch=[(AR,0.)]+[(AR*math.cos(a),AH+AR*.86*math.sin(a)) for a in np.linspace(0,math.pi,21)]+[(-AR,0.)]
with part('world'):
    new('ground',[(-60,-60,0),(60,-60,0),(60,80,0),(-60,80,0)],[(0,1,2,3)],mat('soil','#12160f',.95,'#232a1c',2,.5))
    new('road',[(-3.3,-60,.01),(3.3,-60,.01),(3.3,80,.01),(-3.3,80,.01)],[(0,1,2,3)],road)
    for y in np.arange(-40,TY+50,3.): B(-2.75,-2.65,y,y+1.5,.012,.016,yel,0)
    for sd in(-1,1): B(sd*3.3-.12,sd*3.3+.12,-60,TY,0,.14,kerb,.02)
    n=len(arch); ys=np.arange(TY,TY+61,4.); new('tun',[(x,y,z) for y in ys for x,z in arch],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(ys)-1) for j in range(n-1)],tile,True)
    o2=[(x*1.34,z*1.20+(.0 if z==0 else .35)) for x,z in arch]; new('portal',[(x,TY-.5,z) for x,z in arch]+[(x,TY-.5,z) for x,z in o2]+[(x,TY+.1,z) for x,z in arch]+[(x,TY+.3,z) for x,z in o2],[(j,j+1,n+j+1,n+j) for j in range(n-1)]+[(j,2*n+j,2*n+j+1,j+1) for j in range(n-1)]+[(n+j,n+j+1,3*n+j+1,3*n+j) for j in range(n-1)],conc)
    xs=np.arange(-26,26.1,.8); zs=np.arange(-.4,15,.8); v=[]; 
    for z in zs:
        for x in xs:
            q=max(abs(x)/(AR*1.13),1e-3); w=R.uniform(-.5,.5); d=abs(x)/3.9+max(0,z-1)/6.5; v.append((x+R.uniform(-.2,.2),TY+.15+max(0,z-3)*.35+(0 if d<1.25 else w+.4*math.sin(x*.7+z)),z+R.uniform(-.2,.2)))
    k=len(xs); ins=lambda x,z:abs(x)<AR*1.12 and z<AH+AR*.9*math.sqrt(max(0,1-(x/(AR*1.12))**2))
    f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(zs)-1) for j in range(k-1) if not any(ins(xs[j+a],zs[i+b]) for a in(0,1) for b in(0,1))]; new('hill',v,f,rock,True)
    for y in np.arange(TY+2,TY+58,5.): O.setdefault('tl',[]).append(B(-.25,.25,y,y+1.6,AH+AR*.86-.16,AH+AR*.86-.08,lampm,.02))
    O['tll']=[area(0,TY+y+1,4.5,.8,2,0,'#ffa552') for y in(3,13,28)]
    for x in list(np.arange(-25,-4,2.3))+list(np.arange(5.5,26,2.3)): tree(x+R.uniform(-.7,.7),TY-2+R.uniform(-4,0)*(abs(x)>7),0,R.uniform(5,9)); tree(x,TY+7,13,R.uniform(5,8))
    for y in np.arange(-30,12,3.1): tree(-7-R.uniform(0,2),y,0,R.uniform(5,9)); tree(8.5+R.uniform(0,2),y,0,R.uniform(5,9))
    for y in np.arange(-30,TY,2.4): rod((-3.75,y,0),(-3.75,y,.75),.05,steel,n=8)
    B(-3.72,-3.66,-30,TY,.5,.75,steel,.01)
    rod((-4.2,2.5,0),(-4.2,2.5,5.2),.06,steel); rod((-4.2,2.5,5.2),(-2.9,2.5,5.4),.045,steel); B(-3.1,-2.5,2.35,2.65,5.33,5.42,blk,.02); B(-3.05,-2.55,2.4,2.6,5.31,5.34,warm,0); O['street']=light('SPOT',(-2.8,2.5,5.25),420,'#ffcf94',.12,None,(0,.25,0),125)
# ---------- booth, twice: tonight and as it really is
X0,X1,YA,YB,FL=1.38,2.95,-.85,.85,.15
def booth(ruin):
    c,g,w=(oldp,rust,rust) if ruin else (cream,green,woodp)
    if not ruin: B(X0-.18,X1+.3,YA-1.9,YB+.7,0,FL,kerb,.04)
    else: B(X0-.18,X1+.3,YA-1.9,YB+.7,0,FL,rust,.04)
    B(X0,X0+.06,YA,YB,FL,1.05,c,.01); B(X0-.012,X0,YA,YB,FL+.05,FL+.28,g,.005); B(X0-.012,X0,YA,YB,.92,1.0,g,.005); B(X0,X1,YA,YA+.06,FL,1.05,c,.01); B(X0,X1,YA-.012,YA,.92,1.0,g,.005); B(X0,X1,YB-.06,YB,FL,1.05,c,.01); B(X1-.06,X1,YA,YB,FL,2.35,w,.01); B(X0,X1,YA,YB,FL-.02,FL+.01,w,0)
    for x in(X0,X1-.07):
        for y in(YA,YB-.07): B(x,x+.07,y,y+.07,FL,2.35,g,.008)
    B(X0,X0+.05,YA,YB,2.1,2.35,c,.01); B(X0,X1,YA,YA+.05,2.1,2.35,c,.01); B(X0,X1,YB-.05,YB,2.1,2.35,c,.01)
    B(X0-.28,X1+.2,YA-.3,YB+.3,2.35,2.47,g,.03,rot=(.0,.09,.03) if ruin else None); B(X0-.1,X0+.38,YA+.05,YB-.05,1.03,1.075,w,.01)
    if ruin:
        for i,(z,a) in enumerate(((1.25,.05),(1.55,-.07),(1.86,.03))): B(X0-.03,X0,YA-.05,YB+.05,z,z+.16,mat('board','#5a4a38',.95,'#7d6b52',5,.4,stretch=(1,1,8)),.005,rot=(a,0,0)); B(X0,X1,YA-.03,YA,z,z+.16,bpy.data.materials['board'],.005,rot=(0,a,0))
        p=np.stack([np.full(2600,X0-.02),YB-R.uniform(0,1,2600)**1.6*.75,R.uniform(.15,2.4,2600)],1); strands(p,np.tile([-1.,0,.3],(2600,1)),.10,.022,leaf,None,.6,1.6,'ivy')
        p=np.stack([R.uniform(X0-.1,X1,2200),np.full(2200,YA-.02),FL+R.uniform(0,1,2200)**2*1.2],1); strands(p,np.tile([0,-1.,.3],(2200,1)),.10,.02,leaf,None,.6,1.6,'ivy')
        text('TOLL',.26,(X0-.02,.0,2.225),FX,rust)
    else:
        text('TOLL',.24,(X0-.01,-.0,2.225),FX,red); B(X0+.45,X0+1.2,YA-.03,YA,2.11,2.34,blk,.01); text('1:07',.21,(X0+.825,YA-.035,2.225),FY,led)
        B(X1-.12,X1-.06,-.22,.36,1.99,2.24,ledb,.02); text('1:07',.21,(X1-.125,.07,2.115),FX,led); 
        B(X1-.07,X1-.055,-.62,-.32,1.55,1.98,white,0); B(X1-.075,X1-.07,-.62,-.32,1.88,1.98,redw,0); text('OCTOBER',.055,(X1-.078,-.47,1.93),FX,white,ext=.001); text('1966',.1,(X1-.075,-.47,1.72),FX,ink,ext=.001)
        O['bl']=area((X0+X1)/2,0,2.33,.7,.9,34,'#ffcf8f'); B(X0+.4,X1-.4,-.1,.1,2.31,2.345,warm,0)
        ball(X0+.10,-.27,1.075,.075,blk,(1,1,.35),n=24); O['but']=ball(X0+.10,-.27,1.10,.055,mat('butm','#e0261c',.25,emit=.6,coat=1),(1,1,.55),n=28)
        B(X0+.16,X0+.34,.30,.62,1.075,1.10,white,.004,rot=(0,0,.2)); rod((X0+.18,.12,1.075),(X0+.18,.12,1.17),.04,white,n=20)
with part('booth'): booth(0)
with part('ruin'):
    booth(1); PZ=.68; PY=-.30; B(X0-.045,X0-.012,PY-.20,PY+.20,PZ-.27,PZ+.27,brass,.012)
    [ball(X0-.047,PY+a*.18,PZ+b*.25,.009,steel,n=10) for a in(-1,1) for b in(-1,1)]
    [text(q,z_,(X0-.048,PY,PZ+dz),FX,ink,ext=.002) for q,z_,dz in(('IN LOVING MEMORY',.050,.225),('TOM REED',.085,-.075),('1941 - 1966',.055,-.155),('HE OPENED THE GATE FOR ME',.030,-.215))]
    pp='/tmp/r3/portrait.jpg'; PH=(PY-.082,PY+.082,PZ-.025,PZ+.19)
    if os.path.exists(pp):
        im=bpy.data.images.load(pp); m=bpy.data.materials.new('photo'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; b=m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.3
        B(X0-.052,X0-.044,PH[0]-.008,PH[1]+.008,PH[2]-.008,PH[3]+.008,steel,.003); x=X0-.0535; o=O['ph']=new('ph',[(x,PH[1],PH[2]),(x,PH[0],PH[2]),(x,PH[0],PH[3]),(x,PH[1],PH[3])],[(0,1,2,3)],m); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
GY=-2.85
def barrier(n,broken=0):
    with part(n):
        B(1.32,1.62,GY-.17,GY+.17,FL,1.12,redw if not broken else rust,.03); g=O[n]=group(n,(1.45,GY-.2,1.0)); L_=4.2 if not broken else 1.1
        for i in range(int(L_/.42)): B(-.42*(i+1),-.42*i,-.02,.02,-.055,.055,(redw if i%2 else white) if not broken else rust,.004,g)
        if not broken: ball(-L_,-.04,0,.05,mat('tipl','#ff3018',.4,emit=20),par=g,n=14)
barrier('gate'); barrier('gateR',1); O['gateR'].rotation_euler=(0,.35,0)
# ---------- car (origin on the ground, front towards -y)
CAR=O['car']=group('car')
with part('car'):
    st=[(-2.17,.62,.60,.30),(-2.12,.72,.70,.26),(-1.95,.78,.76,.22),(-1.4,.81,.81,.21),(-.75,.82,.84,.21),(-.62,.82,.85,.21),(-.6,.82,.85,.21),(1.3,.81,.86,.21),(1.32,.81,.86,.21),(1.75,.79,.83,.22),(2.05,.73,.78,.26),(2.14,.62,.70,.30)]; V=[]; F=[]
    for i,(y,w,b,lo) in enumerate(st):
        ck=6<=i<=7; t=.42 if ck else b+.035; h=[(0,lo),(.86*w,lo),(w,lo+.13),(w*1.005,.56),(w*.985,b-.05),(w*.93,b),(w*.87,b if ck else b+.012),(w*.87 if ck else w*.6,t if ck else b+.028),(0,t)]
        ring=h+[(-a,z) for a,z in h[-2:0:-1]]; V+=[(a,y,z) for a,z in ring]
    m=len(ring); F=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(len(st)-1) for j in range(m)]+[tuple(range(m)),tuple(range(len(V)-1,len(V)-m-1,-1))]
    o=new('body',V,F,paint,True,CAR); o.data.materials.append(inner)
    for p in o.data.polygons:
        if 6*m<=p.index<7*m and p.index%m in(6,7,8,9): p.material_index=1
    q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=math.radians(38)
    # roof + pillars
    v=[(x,y,z) for y,w,z in((-.16,.56,1.375),(.0,.60,1.42),(.5,.62,1.44),(1.0,.59,1.41),(1.16,.54,1.35)) for x in(-w,-w*.5,0,w*.5,w) for z in(z-(.035 if abs(x)>w*.9 else 0)+(.012 if x==0 else 0),)]
    o=new('roof',v,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(4) for j in range(4)],paint,True,CAR); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.035
    for sd in(-1,1):
        rod((sd*.735,-.62,.86),(sd*.555,-.14,1.35),.018,chrome,CAR,n=10); rod((sd*.70,1.30,.86),(sd*.54,1.12,1.33),.045,paint,CAR,n=10); rod((sd*.755,.62,.86),(sd*.60,.60,1.39),.017,paint,CAR,n=10); rod((sd*.565,-.14,1.355),(sd*.545,1.14,1.335),.014,chrome,CAR,n=8)
        rod((sd*.80,-2.0,.62),(sd*.818,-.7,.64),.010,chrome,CAR,n=6); rod((sd*.822,-.7,.64),(sd*.80,1.9,.64),.010,chrome,CAR,n=6)
        ball(sd*.56,-2.13,.555,.125,chrome,(1,.35,1),CAR,n=24); O.setdefault('hl',[]).append(ball(sd*.56,-2.155,.555,.098,hl,(1,.35,1),CAR,n=24)); B(sd*.60-.09,sd*.60+.09,2.10,2.15,.52,.62,tail,.015,CAR)
        for y in(-1.35,1.35): 
            for x0,x1,r,mm in((.60,.835,.315,rub),(.80,.842,.235,white),(.80,.848,.17,chrome),(.55,.827,.375,blk)):
                a=[(x,y+r*math.cos(t),max(.315+r*math.sin(t),.012)) for x in(sd*x0,sd*x1) for t in np.linspace(0,2*math.pi,33)[:-1]]; new('wh',a,[(j,(j+1)%32,32+(j+1)%32,32+j) for j in range(32)]+[tuple(range(32)),tuple(range(32,64))],mm,False,CAR)
        O.setdefault('spots',[]).append(light('SPOT',(sd*.56,-2.25,.56),0,'#ffe6bd',.06,CAR,(math.radians(84),0,math.pi),62))
        rod((sd*.80,-.45,.93),(sd*.93,-.47,.98),.008,chrome,CAR,n=6); ball(sd*.94,-.46,1.0,.055,chrome,(1,.35,1),CAR,n=16)
    rod((-.735,-.62,.86),(.735,-.62,.86),.014,chrome,CAR,n=8); rod((-.555,-.14,1.355),(.555,-.14,1.355),.018,chrome,CAR,n=8)
    rod((-.76,-2.2,.40),(.76,-2.2,.40),.055,chrome,CAR); rod((-.74,2.2,.42),(.74,2.2,.42),.055,chrome,CAR); B(-.40,.40,-2.185,-2.1,.46,.63,blk,.02,CAR); [B(-.40,.40,-2.2,-2.17,z,z+.014,chrome,.004,CAR) for z in(.47,.505,.54,.575,.61)]
    B(-.70,.70,-.58,-.40,.62,.85,inner,.04,CAR); [B(x-.27,x+.27,.36,.50,.42,.92,inner,.05,CAR,3) for x in(-.38,.38)]; [B(x-.27,x+.27,-.12,.42,.36,.46,inner,.04,CAR,3) for x in(-.38,.38)]
    c=Vector((.38,-.27,.86)); ax=Vector((0,.42,.9)).normalized(); e1=Vector((1,0,0)); e2=ax.cross(e1); P=[c+.165*(math.cos(a)*e1+math.sin(a)*e2) for a in np.linspace(0,2*math.pi,25)]
    for a,b in zip(P,P[1:]): rod(a,b,.012,white,CAR,n=8)
    rod(P[0],P[12],.009,chrome,CAR,n=8); rod(c,c-ax*.2,.02,blk,CAR,n=10); O['dash']=light('POINT',(.1,-.38,.95),0,'#ffc98a',.05,CAR)
def bouquet(n,par=None,loc=(0,0,0),rot=(0,0,0)):
    with part(n):
        g=O[n]=group(n,loc); g.rotation_euler=rot; g.parent=par; R2=np.random.default_rng(4); v=[(r*math.cos(a),r*math.sin(a)*.8,z) for z,r in((-.20,.03),(.10,.125)) for a in np.linspace(0,2*math.pi,17)[:-1]]; new('pap',v,[(j,(j+1)%16,16+(j+1)%16,16+j) for j in range(16)],paper,True,g)
        for i in range(15):
            a=i*2.4; r=.03+.027*math.sqrt(i); p=(r*math.cos(a),r*math.sin(a)*.8,.14+.05*(1-r*6)+R2.uniform(-.01,.01)); rod((0,0,-.1),p,.004,leaf,g,n=5)
            for j in range(7): b=j*.9; ball(p[0]+.022*math.cos(b),p[1]+.022*math.sin(b),p[2]+.004*(j%2),.019,petal,(1,1,.55),g,n=10)
            ball(p[0],p[1],p[2]+.010,.010,yel,par=g,n=8)
        for i in range(9): a=i*.7; ball(.11*math.cos(a),.09*math.sin(a),.10,.045,leaf,(1,.4,1.1),g,(.4*math.sin(a),.5*math.cos(a),a),n=10)
bouquet('flCar',CAR,(-.36,.10,.56),(1.15,.0,.35))
# ---------- the lights that follow (truck)
with part('chase'):
    g=O['chase']=group('chase'); [ball(x,-.05,1.05,.17,chl,(1,.3,1),g,n=24) for x in(-.95,.95)]; O['chl']=[light('SPOT',(x,-.25,1.05),0,'#eef3ff',.15,g,(math.radians(86),0,math.pi),75) for x in(-.95,.95)]
    O['trk']=[B(-1.25,1.25,0,5,.5,3.3,truckm,.12,g),B(-.8,.8,-.06,.02,.65,1.5,blk,.03,g),B(-1.3,1.3,-.18,.0,.38,.62,steel,.04,g),B(-1.1,1.1,-.03,.02,1.95,2.85,mat('wsd','#05070a',.05,coat=1),.04,g)]
# ---------- people
L=PP.LEGS; COAT='toigo_female_suit_2'
AGES=dict(w25=(.08,'young_asian_female','#120d0b','toigo_blunt_bob','#1c1310',{}),w45=(.44,'middleage_asian_female','#4a3a32','toigo_curled_under_bob','#2a1e18',{}),w65=(.66,'old_asian_female','#7c7873','toigo_blunt_bob','#6d655d',{}),w85=(.96,'old_asian_female','#ffffff','toigo_curled_under_bob','#c9c5be',{}))
W={k:PP.Human(gender=0,age=a,asian=1,caucasian=0,muscle=.45,weight=.45,skin=sk,hair=h,hairColor=hc,eyebrowColor=eb,eyes='brown',clothes=[COAT,'shoes01'],colors={COAT:'#ff2a22'}) for k,(a,sk,hc,h,eb,_) in AGES.items()}
TOM=PP.Human(gender=1,age=.08,muscle=.5,weight=.45,skin='young_caucasian_male2',hair='short01',hairColor='#5a3a22',eyes='blue',eyebrowColor='#4a2e1a',clothes=['male_casualsuit01','shoes02'],colors={'male_casualsuit01':'#c9d6ea'})
def man(n,H,pose,face,loc,rz=0,par=None):
    with part(n): g=H.build(n,pose,face); g.location=loc; g.rotation_euler=(0,0,rz); g.parent=par
    O[n]=g; return g
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.75,eyeWideRight=.75,mouthFrown=.35)
cry=lambda j:dict(fear,jawOpen=j,mouthStretch=.25,mouthUpperUp=.2*(j>.2),mouthLowerDown=.3*(j>.2))
SEAT=dict(root=(0,-.40,0),foot=dict(Left=((.09,.20,.62),(.1,1,.4)),Right=((-.09,.20,.62),(-.1,1,.4))))
def sit(turn=0,lean=0,hands=None,tilt=0,curl=1.0):
    global TI; TI=tilt
    return dict(SEAT,turn={'Spine':((1,0,0),4+lean),'Spine1':((0,1,0),turn*.25),'Neck':((0,1,0),turn*.6),'Head':((1,0,-.45*(turn>0)),-(5 if turn else 0)-tilt*3),'Spine2':((1,0,0),-tilt),'LeftHand':((0,0,1),-80),'RightHand':((0,0,1),80)},hand=hands or dict(Left=((.165,.86,.43),(.8,-.6,-.2)),Right=((-.165,.86,.43),(-.8,-.6,-.2))),aim={'LeftHand':(-.3,.35,.9),'RightHand':(.3,.35,.9)},curl=dict(Left=curl,Right=curl))
SP=(.38,.22,.0); sill=None; UP=22      # chin up, to look at the man in the booth
def shaky(n): return cry(0) if n!='w65' else dict(browInnerUpLeft=1,browInnerUpRight=1,mouthFrown=.55,eyeBlinkLeft=.15,eyeBlinkRight=.15,jawOpen=.06)
for n in('w25','w45','w65','w85'):
    man(n+'d',W[n],sit(),cry(.34) if n!='w65' else shaky(n),SP,0,CAR); man(n+'t',W[n],sit(62,2,sill,4),shaky(n) if n!='w85' else dict(browInnerUpLeft=.6,browInnerUpRight=.6,mouthSmile=.45,eyeSquintLeft=.2,eyeSquintRight=.2),SP,0,CAR)
for n in('w25','w45'):
    man(n+'a',W[n],sit(62,7,sill,4),cry(.42),SP,0,CAR); man(n+'b',W[n],sit(60,8,sill,4),cry(.18),SP,0,CAR)
sm=lambda j:dict(browInnerUpLeft=.75,browInnerUpRight=.75,mouthSmile=.55,jawOpen=j,eyeSquintLeft=.25,eyeSquintRight=.25)
man('w85n',W['w85'],sit(62,2,None,4),dict(browInnerUpLeft=1,browInnerUpRight=1,mouthFrown=.4,eyeWideLeft=.5,eyeWideRight=.5,jawOpen=.1),SP,0,CAR); man('w85a',W['w85'],sit(60,3,sill,4),sm(.13),SP,0,CAR); man('w85b',W['w85'],sit(62,3,sill,4),sm(.24),SP,0,CAR)
pq=dict(sit(55,3,dict(Left=((.60,1.13,.26),(.3,-1,.0)),Right=((-.15,.93,.40),(-.8,-.6,-.2))),4),aim={'LeftHand':(.9,.35,.15),'RightHand':(.3,.35,.9)},curl=dict(Left=.15,Right=1.)); pq['turn']={**pq['turn']}; pq['turn'].pop('LeftHand'); man('w85p',W['w85'],pq,sm(.05),SP,0,CAR)
# the keeper in his booth (faces the car), pressing, in the road, at her window
KP=(2.02,.0,FL); LG=dict(aim=dict(L)); LEDGE=1.075-FL
def kp(rh=((-.30,LEDGE+.06,.40),(-.8,-.5,-.3)),lean=4,head=0,nod=6): return dict(aim=dict(L,LeftHand=(-.1,-.15,1),RightHand=(.1,-.15,1)),turn={'Spine':((1,0,0),lean),'Spine1':((1,0,0),lean),'Neck':((1,0,0),nod),'Head':((0,1,0),head)},hand=dict(Left=((.25,LEDGE+.06,.40),(.8,-.5,-.3)),Right=rh),curl=dict(Left=.25,Right=.25))
KW=-H2
man('k0',TOM,kp(),dict(browInnerUpLeft=.5,browInnerUpRight=.5,eyeWideLeft=.4,eyeWideRight=.4,jawOpen=.06),KP,KW)
man('kS',TOM,kp(lean=7,nod=10),dict(fear,browOuterUpLeft=.6,browOuterUpRight=.6,eyeWideLeft=1,eyeWideRight=1,jawOpen=.33),KP,KW)
man('kD',TOM,kp(lean=2,nod=0,head=40),dict(browDownLeft=.6,browDownRight=.6,mouthPress=.6,eyeWideLeft=.3,eyeWideRight=.3),KP,KW)
man('kL',TOM,kp(lean=3,nod=2,head=38),dict(fear,jawOpen=.15),KP,KW)     # looks towards the tunnel
BX=(-.27,1.10-FL+.075,2.02-(X0+.10)-.13)
for n,d in(('pU',.10),('pD',.0)): q=kp(((BX[0],BX[1]+d,BX[2]),(-.8,-.4,-.3)),6,0); q['aim']['RightHand']=(.0,-.38,1); q['curl']['Right']=.12; man(n,TOM,q,dict(fear,jawOpen=.2),KP,KW)
man('kR',TOM,dict(aim=dict(LeftArm=(.8,.25,.35),LeftForeArm=(.5,.85,.4),RightArm=(-.8,.25,.35),RightForeArm=(-.5,.85,.4),LeftUpLeg=(.16,-1,.05),LeftLeg=(.08,-1,-.05),RightUpLeg=(-.16,-1,.0),RightLeg=(-.08,-1,-.05)),turn={'Spine':((1,0,0),5)},curl=dict(Left=.05,Right=.05)),dict(fear,jawOpen=.45,eyeWideLeft=1,eyeWideRight=1),(.1,-1.0-2.3,0),math.pi)
for n,j in(('kPa',.38),('kPb',.16)): man(n,TOM,dict(aim=dict(L,LeftHand=(-.2,-.2,1),RightHand=(.2,-.2,1)),turn={'Spine':((1,0,0),24),'Spine1':((1,0,0),14),'Neck':((1,0,0),-8),'Head':((1,0,0),-4)},hand=dict(Left=((.24,.93,.50),(.8,-.5,-.3)),Right=((-.24,.93,.50),(-.8,-.5,-.3))),curl=dict(Left=.5,Right=.5)),cry(j),(1.27,-.06,0),KW)
man('kG',TOM,dict(aim=PP.STAND['aim'],curl=PP.STAND['curl'],turn={'Neck':((1,0,0),14),'Head':((1,0,0),6)}),dict(browInnerUpLeft=1,browInnerUpRight=1,mouthFrown=.4,eyeWideLeft=.6,eyeWideRight=.6,jawOpen=.12),(.35,-.95,0),H2)
man('kSm',TOM,PP.STAND,dict(PP.SMILE,mouthSmile=.75),(300,0,0),0)
WP=(.70,-.30,0)
for n,le,h in(('w85s',8,((.0,1.02,.34))),('w85l',34,((.0,.55,.52)))):
    man(n,W['w85'],dict(aim=dict(L,LeftHand=(-.6,0,.6),RightHand=(.6,0,.6)),turn={'Spine':((1,0,0),le),'Spine1':((1,0,0),le*.5),'Neck':((1,0,0),10)},hand=dict(Left=((.06,h[1],h[2]),(.8,-.6,-.2)),Right=((-.06,h[1]-.03,h[2]),(-.8,-.6,-.2))),curl=dict(Left=.75,Right=.75)),sm(.0),WP,H2); bouquet(n+'f',None,(WP[0]+h[2]+.05,WP[1],h[1]+.12-.0),(0,.25 if n=='w85s' else .5,0)); SETS[n]+=SETS[n+'f']
bouquet('flGr',None,(X0-.17,PY-.06,.30),(0,.22,0)); bouquet('flGr2',None,(X0-.17,PY+.26,.29),(.18,.25,.8)); SETS['flGr']+=SETS['flGr2']
# ---------- light, sky, camera
O['moon']=sun((math.radians(-48),0,math.radians(28)),.55,'#9fb8ff',.03); O['hillw']=[area(x,TY-9,1.,3,3,650,'#6f8fd0',(math.radians(115),0,0)) for x in(-11,11)]; O['fill']=area(0,0,0,2.2,2.2,0,'#8fa8e8'); O['key']=area(0,0,0,.6,.6,0,'#ffd09a'); O['rim']=area(0,0,0,.8,.8,0,'#a9c4ff')
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0]); bg.inputs[0].default_value=hx('#46597a'); bg.inputs[1].default_value=.22
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.85; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=400
def at(o,p,t): o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
off=((0,0,-50),(0,0,-60),0)
FW=((1.5,-.9,1.9),(.38,.1,1.1),9); FK=((1.7,.75,1.35),(.38,.1,1.1),9); FR=((-.6,.9,1.7),(.4,.2,1.2),9)
# name: camera, target, vertical angle, parts, fill, key, rim, f-stop
SH=dict(
 tun=((-1.5,-5.6,.80),(.75,8,1.70),46,['booth','gate','car'],((-3,-6,4),(0,2,1),90),off,off,0),
 low=((-1.2,6.0,.5),(.35,TY,1.35),50,['car'],((-3,6,4),(0,10,1),60),off,off,0),
 win=((1.40,-.48,1.33),(.41,.14,.985),27,['car'],((1.5,-.9,1.9),(.38,.1,1.1),7),((1.7,.75,1.35),(.38,.1,1.1),7),FR,2.8),
 point=((1.62,-.80,1.42),(.50,.12,1.04),34,['car'],((1.5,-.9,1.9),(.38,.1,1.1),7),((1.7,.75,1.35),(.38,.1,1.1),7),FR,4),
 front=((.14,-1.62,1.34),(.37,.12,.99),30,['car'],((-.7,-1.2,1.9),(.38,.1,1.1),7),((1.3,-.9,1.2),(.38,.1,1.1),8),FR,2.8),
 keep=((.35,-.70,1.50),(2.08,.10,1.67),44,['booth'],((.3,-.9,2.0),(2,0,1.6),8),((.7,.9,1.5),(2,0,1.7),10),off,2.8),
 face=((1.05,-.42,1.66),(2.0,.0,1.72),36,['booth'],((.6,-.8,2.1),(2,0,1.6),6),((.9,.8,1.5),(2,0,1.7),9),off,2.8),
 btn=((X0-.42,-.62,1.52),(X0+.12,-.22,1.12),42,['booth'],((X0-.4,-.9,1.9),(X0+.1,-.2,1.1),5),((X0-.5,.3,1.5),(X0+.1,-.2,1.1),5),off,4),
 gate=((-2.5,-7.6,.75),(.25,-1.5,1.35),46,['booth','gate','car'],((-3,-7,4),(0,-2,1),70),off,off,0),
 back=((-.10,-1.55,1.30),(.42,6,1.10),56,['car'],((-1.2,-1.6,2.0),(.38,.1,1.1),8),((.9,-1.3,1.2),(.38,.1,1.1),6),off,0),
 dark=((-.4,3.0,1.6),(0,30,1.75),44,[],((0,2,6),(0,14,2),110),off,off,0),
 high=((-3.2,-6.2,4.6),(.75,3.2,.9),50,['booth','gate','car'],((-4,-6,6),(0,0,1),110),off,off,0),
 flow=((.22,-.50,1.36),(-.33,.02,.60),30,['car'],((-.2,-.9,1.8),(-.4,.1,.6),8),((.4,.3,1.3),(-.4,.1,.6),6),off,4),
 hands=((.02,.46,1.26),(.40,-.25,.86),40,['car'],((.38,-.9,1.5),(.38,-.2,.9),5),((-.4,.2,1.4),(.38,-.2,.9),5),off,4),
 eat=((0,-9.5,1.9),(0,TY,3.0),42,['car','gate'],((-3,8,9),(0,TY,3),320),off,off,0),
 road=((-.65,-.2,1.02),(.08,-3.3,1.40),42,['booth','gate'],((.6,.2,.8),(.1,-3.3,1.3),105),((-.6,-.1,.7),(.1,-3.3,1.5),60),off,0),
 rev=((-.75,-6.0,1.55),(.25,6,1.45),44,['booth','gate','car'],((-3,-6,4),(0,2,1),60),off,off,0),
 huge=((-.45,-3.7,1.34),(.20,2,1.22),44,['car'],((-1.5,-2.4,2.2),(.38,.1,1.1),16),((1.2,-2.2,1.2),(.38,.1,1.1),8),off,0),
 plead=((-.62,-2.25,1.56),(.62,.02,1.22),36,['car'],((-.6,-1.8,2.2),(.7,0,1.2),14),((1.9,-1.4,1.6),(1.0,0,1.3),12),((.2,1.6,2.1),(1,0,1.3),18),0),
 clock=((1.65,-.02,1.92),(X1-.1,.07,2.10),24,['booth'],((1.6,-.3,2.0),(2.9,.3,1.8),2),off,off,0),
 lay=((-1.75,-2.75,1.35),(1.0,-.1,1.02),44,['ruin','gateR'],((-2.5,-3,3),(1,0,1),34),((-.9,2.6,1.2),(1.0,-.2,1),60),((1.0,-3.2,2.6),(.8,-.3,1.3),22),0),
 grief=((X0-.12,-1.55,1.50),(.42,-.95,1.52),40,[],((1.6,-1.7,2),(.35,-.95,1.5),6),((1.5,-.3,1.3),(.35,-.95,1.5),9),((-.6,-.2,2),(.35,-.95,1.6),12),2.8),
 plq=((.36,-.72,1.00),(X0,PY-.0,.56),44,['ruin','flGr'],((.2,-1.2,1.8),(X0,PY,.6),12),((.3,.7,1.1),(X0,PY,.7),12),off,0),
 plqc=((.70,PY-.06,.76),(X0,PY,PZ+.0),47,['ruin'],((.3,-1.0,1.5),(X0,PY,.7),9),((.2,.6,1.0),(X0,PY,.7),9),off,0),
 port=((300-.12,-.95,1.70),(300,0,1.60),17,[],((299,-1.6,2.4),(300,0,1.6),50),((301.2,-1.2,1.7),(300,0,1.6),30),off,0))
ALL=[o for v in SETS.values() for o in v]
def state(sh,who=(),car=None,g=0.,ch=None,cam_=0.,tl=1,box_=0,head=1,shake=0):
    """car: y of the car (0 = window at the booth), g: gate 0 closed..1 open, ch: y of the following lights, tl: tunnel lamps on"""
    p,t,fov,parts,fl,ky,rm,fs=SH[sh]; p2=Vector(p).lerp(Vector(t),cam_); at(co,p2,t); cam.angle=math.radians(fov); cam.dof.use_dof=fs>0; cam.dof.aperture_fstop=fs or 8; cam.dof.focus_distance=(p2-Vector(t)).length
    vis=set(SETS['world']) if sh!='port' else set()
    for n in list(parts)+list(who)+(['car'] if car is not None and sh=='lay' else [])+(['chase'] if ch is not None else []): vis|=set(SETS[n])
    if any(w[:3] in('w45','w65','w85') for w in who) and 'car' in vis or sh=='flow' or O.get('fl_'): vis|=set(SETS['flCar'])
    if sh in('lay','plq','plqc'): vis-=set(SETS['flCar'])
    if ch is not None and not box_: vis-=set(O['trk'])
    for o in ALL: o.hide_render=o not in vis
    if sh=='lay': O['ph'].hide_render=True      # his face only at the very end
    CAR.location=(0,car or 0,0); O['gate'].rotation_euler=(0,math.radians(82)*g,0); O['chase'].location=(0,ch if ch is not None else 90,0)
    for k,q in(('fill',fl),('key',ky),('rim',rm)): at(O[k],*q[:2]); O[k].data.energy=q[2]
    for o in O['spots']: o.data.energy=(260 if sh in('tun','high','gate','rev','eat','low','lay') else 60)*head; o.hide_render='car' not in parts and sh!='lay'
    for o in O['chl']: o.data.energy=2600 if ch is not None else 0; o.hide_render=ch is None
    O['dash'].data.energy=1.2; O['but'].location.z=1.10-(.014 if 'pD' in who else 0)
    for i,o in enumerate(O['tll']): o.data.energy=(420 if tl else 0); 
    bpy.data.materials['lampm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9 if tl else .02
    O['street'].data.energy=420 if tl or sh!='lay' else 160
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=3
T=dict(tun=dict(sh='tun',who=['w25d'],car=9,ch=30),win=dict(sh='win',who=['w25t']),win45=dict(sh='win',who=['w45a']),win65=dict(sh='win',who=['w65t']),win85=dict(sh='win',who=['w85b']),front=dict(sh='front',who=['w25d'],car=0,ch=20),keep=dict(sh='keep',who=['kS']),face=dict(sh='face',who=['kD']),btn=dict(sh='btn',who=['pD']),gate=dict(sh='gate',who=['w25d'],car=-1.5,g=.8),back=dict(sh='back',who=['w25d'],ch=11),dark=dict(sh='dark'),high=dict(sh='high',who=['w45d'],car=5),flow=dict(sh='flow',who=['w45t']),eat=dict(sh='eat',who=['w65d'],car=13,g=1,tl=0),road=dict(sh='road',who=['kR'],car=5),rev=dict(sh='rev',who=['kR','w85d'],car=6,ch=16,box_=1),huge=dict(sh='huge',who=['w85d'],ch=4.5,box_=1),plead=dict(sh='plead',who=['kPa','w85t'],ch=7),point=dict(sh='point',who=['w85p']),clock=dict(sh='clock'),low=dict(sh='low',who=['w45d'],car=11),tun2=dict(sh='tun',who=['w45d'],car=-1.6,g=1),lay=dict(sh='lay',who=['w85s'],car=6,tl=0),lay2=dict(sh='lay',who=['w85l'],car=6,tl=0),grief=dict(sh='grief',who=['kG'],tl=0),plq=dict(sh='plq',tl=0),plqc=dict(sh='plqc',tl=0))
if __name__=='__main__':
    fast(); w=sys.argv[1].split(',') if len(sys.argv)>1 else list(T)
    if w==['portrait']: O['fill'].data.size=1; bpy.data.worlds[0]; state('port',['kSm']); bg.inputs[0].default_value=hx('#8a94a0'); bg.inputs[1].default_value=1; render('/tmp/r3/portrait.jpg',420,40,560); sys.exit()
    for n in w: t0=time.time(); state(**T[n]); render(f'/tmp/r3/t_{n}.jpg',360,8); print(n,round(time.time()-t0,1),flush=True)
