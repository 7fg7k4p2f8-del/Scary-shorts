"""The captain outside the window (true story, 1990): generic jet, cockpit, cabin, runway, window bolts. Metres.
The plane flies towards -y (people face -y, their left is +x). Outside plane at x=0, cockpit at x=60, cabin at x=-60, bolts at x=120."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; CX,KX,BX=60.,-60.,120.
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
white=mat('white','#eef0f2',.3,coat=.6); navy=mat('navy','#1b2f5c',.3,coat=.6); redm=mat('redm','#b3262b',.3,coat=.6); alu=mat('alu','#aeb4bc',.32,metal=.85); dark=mat('dark','#101216',.6); glas=mat('glas','#1a242e',.05,coat=1); rub=mat('rub','#141416',.8); hole=mat('hole','#050608',.9)
pan=mat('pan','#4a535b',.6,'#535d66',6,.05); pan2=mat('pan2','#23282d',.55); wall=mat('wall','#8d9690',.7,'#9aa39d',4,.08); trimc=mat('trimc','#6d767a',.6); seat=mat('seat','#33465f',.85,'#3d5270',14,.25,60); seat2=mat('seat2','#2c4f86',.9,'#3a62a0',14,.25,60); cab=mat('cab','#e2ddd0',.6); carp=mat('carp','#3a3f4c',.95,'#4b5162',30,.3); metal=mat('metal','#c9ccd1',.28,metal=1); asph=mat('asph','#4c4f55',.85,'#63666c',2,.25,60); line=mat('line','#f3f0e4',.7); grass=mat('grass','#5a8a3a',.9,'#7ba64c',.6,.4,20); gold=mat('gold','#d8ae4a',.3,metal=1); red=mat('red','#ff2015',.4,emit=5); green=mat('green','#59e07a',.4,emit=1.5); amber=mat('amber','#ffb02e',.4,emit=2.5); dialw=mat('dialw','#f2f2ea',.5,emit=.5); blackw=mat('blackw','#0a0b0c',.35,coat=.4); bench=mat('bench','#5c4634',.7,'#76593f',5,.3,None,stretch=(1,9,1)); skywin=mat('skywin','#a9d3f5',.4,emit=1.3)
def cyl(p,q,r,m,par=None,n=28,r2=None):
    p,q=Vector(p),Vector(q); d=(q-p); e=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2
    v=[p+k*d+e@Vector((w*math.cos(a),w*math.sin(a),0)) for k,w in((0,r),(1,r2)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]
    return new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],m,False,par)
# ---------- the jet from outside. Fuselage = loft: y, radius, centre height
PL=O['plane']=group('plane'); LY=[-4.3,-4.2,-3.95,-3.5,-2.9,-2.3,-1.6,-.7,.5,14,18,21,23.5,24.2]; LR=[.01,.22,.46,.75,1.03,1.28,1.52,1.66,1.7,1.7,1.5,1.0,.45,.1]; LZ=[-.42,-.42,-.41,-.36,-.27,-.18,-.08,-.02,0,0,.2,.62,.98,1.1]
from scipy.interpolate import PchipInterpolator as PI_
fr_,fz_=PI_(LY,LR),PI_(LY,LZ)
def P(y,a,o=0):          # a: angle from the top, + = left side (+x); o: distance outside the skin
    r=float(fr_(y))+o; return (r*math.sin(a),y,float(fz_(y))+r*math.cos(a))
def patch(y0,y1,a0,a1,m,o=.012,par=PL,k=10,ytop=0):
    v=[]; 
    for i in range(k+1):
        for j in range(k+1): a=a0+(a1-a0)*j/k; f=i/k; v.append(P(y0+(y1-y0)*f,a,o))
    return new('patch',v,[(i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j) for i in range(k) for j in range(k)],m,True,par)
with part('plane'):
    n=72; Y=np.r_[np.linspace(-4.3,1,60),np.linspace(1.5,13.5,20),np.linspace(14,24.2,40)]; A=np.linspace(0,2*math.pi,n+1)[:-1]
    f=new('fus',[P(y,a) for y in Y for a in A],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(Y)-1) for j in range(n)],white,True,PL); f.data.materials.append(alu); f.data.materials.append(navy)
    mid=[Y[i]+.1 for i in range(len(Y)-1) for j in range(n)]
    for i,p in enumerate(f.data.polygons): a=abs(((i%n+.5)/n*2*math.pi+math.pi)%(2*math.pi)-math.pi); p.material_index=1 if a>2.0 else 2 if 1.5<a<1.72 and mid[i]>-3.2 else 0
    # cockpit windows: 0 = captain's (left, +x)
    for sd in(-1,1):
        patch(-3.02,-2.42,*sorted((sd*.04,sd*.60)),dark,.008); patch(-2.88,-2.18,*sorted((sd*.66,sd*1.12)),dark,.008); patch(-2.80,-2.25,*sorted((sd*.70,sd*1.08)),glas,.02); patch(-2.1,-1.75,*sorted((sd*.8,sd*1.12)),dark,.008); patch(-2.06,-1.79,*sorted((sd*.83,sd*1.09)),glas,.02)
    patch(-2.96,-2.48,-.56,-.08,glas,.02); patch(-2.97,-2.47,.07,.57,hole,.018)
    for y in np.arange(1.2,16.5,.62):
        for sd in(-1,1): patch(y,y+.27,*sorted((sd*1.22,sd*1.40)),glas,.012,k=3)
    for sd in(-1,1): patch(-.9,-.1,*sorted((sd*1.0,sd*1.9)),trimc,.006); patch(-.86,-.14,*sorted((sd*1.02,sd*1.88)),white,.009)
    for sd in(-1,1):
        new('wing',[(sd*x,y,z) for x,y,z in((1.2,6,-1.15),(1.2,11.2,-1.2),(13.5,12.6,-.3),(13.5,10.9,-.3),(1.2,6.4,-.75),(1.2,11.2,-1.1),(13.5,12.6,-.25),(13.5,10.9,-.2))],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(3,2,6,7)],alu,False,PL)
        cyl((sd*2.45,14.2,.5),(sd*2.45,18.6,.55),.62,white,PL,36,.45); cyl((sd*2.45,14.12,.5),(sd*2.45,14.3,.5),.64,alu,PL,36); cyl((sd*2.45,14.08,.5),(sd*2.45,14.13,.5),.5,dark,PL,30); B(min(sd*1.3,sd*2.2),max(sd*1.3,sd*2.2),15,17.4,.42,.6,white,.04,PL)
        new('stab',[(sd*x,y,z) for x,y,z in((0,23.4,5.3),(0,25.6,5.3),(4.4,26.6,5.2),(4.4,25.4,5.2),(0,23.4,5.5),(0,25.6,5.4),(4.4,26.6,5.25),(4.4,25.4,5.28))],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(3,2,6,7)],white,False,PL)
    new('fin',[(x,y,z) for x in(-.14,.14) for y,z in((18.6,1.5),(23.3,1.5),(25.6,5.4),(23.4,5.4))],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(3,2,6,7)],navy,False,PL)
    new('finr',[(x,y,z) for x in(-.15,.15) for y,z in((21.0,3.45),(24.45,3.45),(24.95,4.35),(22.2,4.35))],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(3,2,6,7)],redm,False,PL)
with part('glassx'): patch(-2.96,-2.48,.08,.56,glas,.024)
with part('gear'):
    for x,y in((0,-1.6),(-2.2,10),(2.2,10)):
        rod((x,y,-1.0),(x,y,-2.55),.09,alu,PL)
        for q in(-.17,.17): cyl((x+q-.09,y,-2.55),(x+q+.09,y,-2.55),.40 if y>0 else .3,rub,PL)
O['pane']=group('pane')
with part('pane'): new('pn',[(-.36,0,-.24),(.40,0,-.2),(.34,.0,.24),(-.32,0,.24),(-.36,.04,-.24),(.40,.04,-.2),(.34,.04,.24),(-.32,.04,.24)],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat('pgl','#7fa6c0',.05,coat=1),False,O['pane'])
# ---------- runway
with part('runway'):
    B(-16,16,-260,120,-.1,0,asph,0); B(-400,-16,-260,120,-.12,-.02,grass,0); B(16,400,-260,120,-.12,-.02,grass,0); [B(-.4,.4,y,y+15,0,.01,line,0) for y in range(-255,110,28)]; [B(sd*14.6-.3,sd*14.6+.3,-260,120,0,.01,line,0) for sd in(-1,1)]; B(-400,400,-270,-262,0,9,mat('trees','#2f4a2b',.95,'#456a3a',.25,.5,2),0)
    for x in range(-90,91,45): B(x-18,x+18,-262,-255,0,10+5*(x%2),mat('bld','#a3aab0',.8),0)
# ---------- cockpit. Floor z=0, front panel y=-1.0; captain x=+.52, copilot x=-.52 (relative to CX)
WX=[(-1.16,-.62,-.52),(-.56,-.05,0),(.05,.90,0)]; YB,ZB,YT,ZT=-1.18,1.16,-.80,1.80
def gy(z): return YB+(YT-YB)*(z-ZB)/(ZT-ZB)
with part('ck'):
    B(CX-1.25,CX+1.25,-1.6,1.5,-.1,0,carp,0); B(CX-1.3,CX+1.3,-.84,1.5,2.08,2.16,wall,.02)
    B(CX-1.1,CX+1.1,-1.10,-.92,.35,1.04,pan,.02); B(CX-1.18,CX+1.18,-1.30,-.80,1.03,1.13,pan2,.03); B(CX-.17,CX+.17,-.95,.35,.0,.62,pan,.02)
    r4=np.random.default_rng(4)
    for x in(-.86,-.66,-.46,-.26,.26,.46,.66,.86):
        for z in(.92,.73): cyl((CX+x,-.925,z),(CX+x,-.905,z),.078,blackw,n=26); cyl((CX+x,-.906,z),(CX+x,-.903,z),.066,dark,n=26); a=r4.uniform(0,6.28); rod((CX+x,-.898,z),(CX+x+.05*math.cos(a),-.898,z+.05*math.sin(a)),.0045,dialw,n=6); [rod((CX+x+.056*math.cos(q),-.9,z+.056*math.sin(q)),(CX+x+.064*math.cos(q),-.9,z+.064*math.sin(q)),.0025,dialw,n=5) for q in np.linspace(0,5.8,10)]
    for x in(-.08,0,.08): 
        for z in(.95,.88,.81,.74): B(CX+x-.028,CX+x+.028,-.925,-.905,z-.022,z+.022,[green,amber,dialw][int(r4.integers(3))],.004)
    for x in(-.06,.06): rod((CX+x,-.45,.62),(CX+x,-.40,.78),.012,metal); B(CX+x-.03,CX+x+.03,-.43,-.37,.77,.83,dark,.015)
    for y in np.arange(-.2,.3,.09): [B(CX+x-.03,CX+x+.03,y-.03,y+.03,.62,.64,blackw,.005) for x in(-.1,0,.1)]
    # window frame: posts and sills
    for x in(-1.2,-.03+.03,.94,1.2): rod((CX+x,gy(ZB),ZB),(CX+x,gy(ZT),ZT),.045,trimc)
    B(CX-1.25,CX+1.25,YB-.05,YB+.07,1.10,1.17,trimc,.02); B(CX-1.25,CX+1.25,YT-.06,YT+.08,1.78,2.12,trimc,.03)
    for y in np.arange(-.5,.7,.13): [B(CX+x-.035,CX+x+.035,y-.04,y+.04,2.05,2.085,blackw,.006) for x in(-.18,-.06,.06,.18)]; 
def seat_(x,y,m=seat,par=None,arms=True):
    B(x-.25,x+.25,y-.28,y+.22,.36,.50,m,.05,par,3); B(x-.25,x+.25,y+.18,y+.32,.46,1.12,m,.06,par,3); B(x-.15,x+.15,y+.2,y+.32,1.13,1.36,m,.05,par,3); B(x-.1,x+.1,y-.1,y+.1,0,.37,pan2,.01,par)
def yoke(x): rod((CX+x,-.93,.52),(CX+x,-.62,.80),.022,dark); rod((CX+x-.15,-.60,.86),(CX+x+.15,-.60,.86),.017,dark); [rod((CX+x+q*.15,-.60,.80),(CX+x+q*.15,-.62,.96),.02,dark) for q in(-1,1)]
with part('ck'): seat_(CX+.52,.05); seat_(CX-.52,.05); yoke(-.52); yoke(.52)
for sd,nm in((-1,'ckR'),(1,'ckL')):
    with part(nm):
        a,b=sorted((CX+sd*1.18,CX+sd*1.28)); B(a,b,-1.6,1.5,0,1.14,wall,.01); B(a,b,-1.3,1.5,1.72,2.12,wall,.01); B(a,b,.1,1.5,1.1,1.75,wall,.01); B(a,b,-.5,-.42,1.1,1.75,trimc,.01); B(min(CX+sd*.85,CX+sd*1.18),max(CX+sd*.85,CX+sd*1.18),-.9,.4,0,.62,pan,.02)
with part('ckB'):
    B(CX-1.25,CX-.36,1.4,1.5,0,2.1,wall,.01); B(CX+.36,CX+1.25,1.4,1.5,0,2.1,wall,.01); B(CX-.36,CX+.36,1.5,1.55,0,2.1,mat('hallw','#cfc7b4',.7,emit=.35),0); [B(CX+x-.2,CX+x+.2,1.36,1.4,1.2,1.8,pan2,.01) for x in(-.75,.75)]; [B(CX+x+q,CX+x+q+.05,1.34,1.36,z,z+.03,[green,amber,dialw,blackw][int(r4.integers(4))],.003) for x in(-.75,.75) for q in(-.15,-.07,.01,.09) for z in(1.3,1.42,1.54,1.66)]
gls=bpy.data.materials.new('gls'); gls.use_nodes=True; _b=gls.node_tree.nodes['Principled BSDF'].inputs; _b['Base Color'].default_value=(.8,.9,1,1); _b['Alpha'].default_value=.07; _b['Roughness'].default_value=.02
with part('glass0'): new('g0',[(CX+.05,gy(ZB),ZB),(CX+.92,gy(ZB),ZB),(CX+.92,gy(ZT),ZT),(CX+.05,gy(ZT),ZT)],[(0,1,2,3)],gls)
with part('papers'):
    pm=mat('paper','#f7f5ec',.8)
    for i in range(16): o=B(-.07,.07,-.1,.1,-.001,.001,pm,0); o.location=(CX+r4.uniform(-.9,.9),r4.uniform(-.7,.6),r4.uniform(.8,1.95)); o.rotation_euler=r4.uniform(0,6,3); O.setdefault('pap',[]).append(o)
# ---------- cabin
with part('cabin'):
    B(KX-1.5,KX+1.5,-8,6,-.1,0,carp,0); 
    for sd in(-1,1):
        a,b=sorted((KX+sd*1.5,KX+sd*1.6)); B(a,b,-8,6,0,2.0,cab,.0); B(min(KX+sd*1.0,KX+sd*1.5),max(KX+sd*1.0,KX+sd*1.5),-8,6,1.72,2.05,cab,.08)
        for y in np.arange(-7.6,6,.8): B(min(KX+sd*1.47,KX+sd*1.5),max(KX+sd*1.47,KX+sd*1.5),y-.14,y+.14,1.02,1.42,skywin,.0)
        for y in np.arange(0,5,.8): [seat_(KX+sd*x,y,seat2) for x in(.62,1.14)]
    B(KX-1.6,KX+1.6,-8,6,2.05,2.15,cab,0); B(KX-.25,KX+.25,-8,6,2.02,2.05,mat('lamp','#fff3dc',.5,emit=1.6),0); B(KX-1.6,KX+1.6,5.9,6,0,2.1,cab,0)
# ---------- two bolts on a workbench
def bolt(x,y,z,r,l,m,par=None):
    cyl((x,y,z),(x,y,z+l),r,m,par,40,r); [cyl((x,y,q),(x,y,q+.008),r*1.13,m,par,36,r*1.0) for q in np.arange(z+.005,z+l*.72,.016)]; cyl((x,y,z+l),(x,y,z+l+r*.95),r,m,par,40,r*2.0); cyl((x,y,z+l+r*.95),(x,y,z+l+r*1.1),r*2.0,m,par,40)
with part('bolts'):
    B(BX-3,BX+3,-2,3,-.2,0,bench,0); bolt(BX-.17,0,0,.078,.42,metal); bolt(BX+.17,0,0,.058,.42,metal)
    for i in range(26): x,y=r4.uniform(-1.,1.),r4.uniform(.35,1.7); a=r4.uniform(0,6.28); g=group('b',(BX+x,y,.06)); bolt(0,0,-.2,.05,.34,metal,g); g.rotation_euler=(math.pi/2,0,a)
AF=bpy.data.fonts.load(subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True))
# ---------- people
L=PP.LEGS; H=PP.Human; EL='male_elegantsuit01'
CAP=H(gender=1,age=.36,muscle=.5,weight=.5,skin='middleage_caucasian_male',hair='short04',hairColor='#4a3a2c',eyebrowColor='#3a2a1c',eyes='blue',clothes=[EL,'shoes04'],colors={EL:'#5c74b8'})
COP=H(gender=1,age=.30,muscle=.5,weight=.45,skin='young_caucasian_male2',hair='short02',hairColor='#6a4a2c',eyebrowColor='#6a4a24',eyes='green',clothes=[EL,'shoes04'],colors={EL:'#5c74b8'})
ST1=H(gender=1,age=.22,muscle=.55,weight=.45,skin='young_caucasian_male',hair='short01',hairColor='#241a14',eyebrowColor='#1a120c',eyes='brown',clothes=['toigo_male_suit_3','shoes04'])
ST2=H(gender=1,age=.45,muscle=.6,weight=.7,skin='middleage_caucasian_male',hair='short02',hairColor='#7c766e',eyebrowColor='#5c554c',eyes='grey',clothes=['toigo_male_suit_3','shoes04'])
PA=[H(gender=0,age=.2,african=1,caucasian=0,skin='young_african_female',hair='braid01',hairColor='#1a1210',clothes=['toigo_female_suit','shoes01']),H(gender=1,age=.75,skin='old_caucasian_male',hair='short04',hairColor='#dcd8d2',eyebrowColor='#a8a29c',clothes=['male_casualsuit05','shoes02']),H(gender=0,age=.12,asian=1,caucasian=0,skin='young_asian_female',hair='long01',hairColor='#17110e',clothes=['toigo_shift_dress','shoes01'])]
def V3(q): return Vector((q[0],-q[2],q[1]))
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,par=None,rx=0):
    with part(n):
        g=Hu.build(n,pose,face); g.location=loc; g.rotation_euler=(rx,0,rz); g.parent=par; O[n]=g
        if Hu in(CAP,COP):      # gold sleeve rings
            for sd in('Left','Right'):
                a,b=V3(Hu.joint(sd+'ForeArm')),V3(Hu.joint(sd+'Hand')); d=(b-a).normalized(); q=d.to_track_quat('Z','Y').to_matrix(); l=(b-a).length
                for k in((.66,.72,.78,.84) if Hu is CAP else (.72,.78)):
                    c=a+d*l*k; pts=[c+q@Vector((.045*math.cos(t),.045*math.sin(t),0)) for t in np.linspace(0,2*math.pi,22)]; [rod(x,y,.0045,gold,g,n=6) for x,y in zip(pts,pts[1:])]
    return g
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.8,eyeWideRight=.8,mouthFrown=.3); shock=dict(fear,browOuterUpLeft=.8,browOuterUpRight=.8,eyeWideLeft=1,eyeWideRight=1,mouthFrown=0)
calm=dict(mouthSmile=.25); grin=dict(mouthSmile=.85,browOuterUpLeft=.3,browOuterUpRight=.3,eyeSquintLeft=.3,eyeSquintRight=.3); effort=dict(browDownLeft=.8,browDownRight=.8,mouthStretch=.6,jawOpen=.16,mouthUpperUp=.5,eyeSquintLeft=.5,eyeSquintRight=.5,browInnerUpLeft=.4,browInnerUpRight=.4)
out_=dict(eyeBlinkLeft=1,eyeBlinkRight=1,jawOpen=.22)
SITF=dict(Left=((.13,.12,.62),(.15,.8,1)),Right=((-.13,.12,.62),(-.15,.8,1)))
def sit(h=None,**k): return dict(dict(root=(0,-.40,0),foot=SITF,hand=h or dict(Left=((.15,.93,.60),(.8,-.6,-.2)),Right=((-.15,.93,.60),(-.8,-.6,-.2))),curl=dict(Left=.85,Right=.85)),**k)
def pilot(n,Hu,x,p,f): man(n,Hu,p,f,(CX+x,.05,.0))
pilot('capSit',CAP,.52,sit(turn={'Neck':((0,1,0),-20)}),calm); pilot('copSit',COP,-.52,sit(turn={'Neck':((0,1,0),18)}),dict(calm,mouthSmile=.45))
for i,j in enumerate((.1,.45,.25)): pilot(f'cop{i}',COP,-.52,sit(turn={'Spine':((1,0,0),9),'Neck':((0,1,0),(4,22,30)[i])}),dict(shock if i else effort,jawOpen=j))
pilot('capEnd',CAP,.52,sit(turn={'Neck':((0,1,0),-12)}),grin); pilot('capWink',CAP,.52,sit(dict(Left=((.15,.93,.60),(.8,-.6,-.2)),Right=((-.30,1.28,.44),(-.8,-.8,-.1))),curl=dict(Left=.85,Right=.9),turn={'Neck':((0,1,0),-24)}),dict(grin,mouthSmile=1))
# the captain out of the window: hips on the sill, back bent over the roof, arms blown backwards
def blown(i,b=74):
    w=(0,7,-6)[i]; A=dict(LeftUpLeg=(.07,-1,-.10),LeftLeg=(.02,-1,-.35),RightUpLeg=(-.07,-1,.05),RightLeg=(-.02,-1,-.5),LeftArm=(.75,.35+.02*w,-.95),LeftForeArm=(.35+.04*w,.25,-1),RightArm=(-.6,.52-.02*w,-1),RightForeArm=(-.15-.04*w,.5,-1))
    return dict(aim=A,turn={'Hips':((1,0,0),-14),'Spine':((1,0,0),-b*.26),'Spine1':((1,0,0),-b*.24),'Spine2':((1,0,0),-b*.22),'Neck':((1,0,0),-10+w*.6),'Head':((0,1,0),w*1.5)},curl=dict(Left=.3,Right=.3))
for i in range(3): man(f'capO{i}',CAP,blown(i),out_,par=PL)
def inside(i):
    w=(0,4,-4)[i]; A=dict(LeftUpLeg=(.10,-.80,-.62),LeftLeg=(.02,-1,-.12-.03*w),RightUpLeg=(-.10,-.80,-.55),RightLeg=(-.02,-1,-.25+.03*w),LeftArm=(.5,1,.2),LeftForeArm=(.2,1,0),RightArm=(-.5,1,.2),RightForeArm=(-.2,1,0)); return dict(aim=A,turn={'Hips':((1,0,0),16)},curl=dict(Left=.3,Right=.3))
for i in range(3): man(f'capI{i}',CAP,inside(i),out_)
# stewards holding on
def hold(tg,lean=16,t=0,**k): return dict(dict(hand=tg,aim=dict(L,LeftUpLeg=(.12,-1,.15),RightUpLeg=(-.10,-1,-.2)),turn={'Spine':((1,0,0),lean),'Neck':((0,1,0),t)},curl=dict(Left=.75,Right=.75)),**k)
HL=dict(Left=((.13,1.28,.50),(.9,-.5,-.1)),Right=((-.13,1.12,.50),(-.9,-.5,-.1)))
for i,f in enumerate((dict(effort,jawOpen=.3),dict(effort,mouthPress=.3,jawOpen=.02),dict(shock,jawOpen=.45))): man(f'stA{i}',ST1,hold(HL,(16,20,13)[i],(0,6,-8)[i]),f)
for i,f in enumerate((dict(effort,jawOpen=.25),dict(fear,jawOpen=.35))): man(f'stB{i}',ST2,hold(dict(Left=((.12,1.02,.50),(.9,-.5,-.1)),Right=((-.12,.86,.50),(-.9,-.5,-.1))),(20,24)[i]),f)
for i,(f,q) in enumerate(((dict(effort,jawOpen=.3),-34),(dict(shock,jawOpen=.4),-28),(dict(effort,jawOpen=.08),-40))): man(f'stF{i}',ST1,hold(HL,16,q),f)
man('stRun',ST1,dict(aim=dict(LeftArm=(.4,-.35,1),LeftForeArm=(.0,.2,1),RightArm=(-.4,-.35,1),RightForeArm=(0,.2,1),LeftUpLeg=(.05,-.75,.6),LeftLeg=(.02,-.95,-.25),RightUpLeg=(-.05,-1,-.35),RightLeg=(-.02,-.6,-.8)),turn={'Spine':((1,0,0),14)},curl=dict(Left=.15,Right=.15)),dict(shock,jawOpen=.5))
for q,(Hu,x,y) in enumerate(zip(PA,(.62,1.14,.62),(-.0,-.0,.8))):
    lap=dict(Left=((.14,.62,.32),(.8,-.6,-.2)),Right=((-.14,.62,.32),(-.8,-.6,-.2))); arm=dict(Left=((.27,.74,.36),(.8,-.6,-.3)),Right=((-.27,.74,.36),(-.8,-.6,-.3)))
    ft=dict(Left=((.12,.10,.52),(.15,.8,1)),Right=((-.12,.10,.52),(-.15,.8,1)))
    man(f'pa{q}',Hu,sit(lap,foot=ft,curl=dict(Left=.3,Right=.3)),dict(mouthSmile=.5),(KX+x,y-.0,0)); man(f'pb{q}',Hu,sit(arm,foot=ft,curl=dict(Left=.9,Right=.9),turn={'Neck':((0,1,0),(-22,-26,-10)[q])}),dict(shock,jawOpen=(.4,.2,.5)[q]),(KX+x,y,0))
CAP.solve(blown(0)); print('HEAD',V3(CAP.joint('Head')),'HIPS',V3(CAP.joint('Hips'))); CAP.solve(inside(0)); print('IN hips',V3(CAP.joint('Hips')),V3(CAP.joint('LeftLeg')),V3(CAP.joint('LeftFoot')))
# ---------- light, sky with moving clouds, camera
O['sun']=sun((math.radians(50),0,math.radians(35)),3.8,'#fff1d6',.02); O['fill']=area(0,0,0,1.2,1.2,0,'#fff2e2'); O['fill2']=area(CX,.6,1.98,1.2,.8,0,'#dfe9ff'); O['alarm']=area(CX,-.2,2.0,.5,.5,0,'#ff2015')
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); LK=nt.links.new; LK(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); LK(tc.outputs['Generated'],sp.inputs[0]); LK(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#79b6e8'); e[1].position=.5; e[1].color=(.04,.17,.55,1)
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,2.6); LK(tc.outputs['Generated'],mp.inputs[0]); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.6; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.56; LK(mp.outputs[0],nz.inputs['Vector'])
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.47; cr.color_ramp.elements[1].position=.60; LK(nz.outputs[0],cr.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; LK(cr.outputs[0],mx.inputs[0]); LK(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1.1,1.1,1.12,1); LK(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.95
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.1; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=900; cam.clip_start=.03
def at(o,p,t,roll=0):
    o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=(),pos={},plane=None,pane=None,sky=0,fill=None,fill2=0,alarm=0,roll=0,pap=0,sunz=35,f=0):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); vis=set(); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length
    for n in list(parts)+list(who): vis|=set(SETS[n])
    for o in ALL: o.hide_render=o not in vis
    PL.location=(plane or (0,0,0))[:3]; PL.rotation_euler=(plane[3] if plane and len(plane)>3 else 0,plane[4] if plane and len(plane)>4 else 0,0)
    if pane: O['pane'].location=pane[:3]; O['pane'].rotation_euler=pane[3:]
    for n,q in pos.items(): O[n].location=q[:3]; O[n].rotation_euler=(q[4] if len(q)>4 else 0,0,q[3] if len(q)>3 else 0)
    mp.inputs['Location'].default_value=(.3,sky,.0)
    for i,o in enumerate(O['pap']): o.rotation_euler=(i+pap*2,i*2+pap*3,i+pap); o.location.z=.8+((i*.377+pap*.23)%1.15)
    if fill: at(O['fill'],*fill[:2]); O['fill'].data.energy=fill[2]
    else: O['fill'].data.energy=0
    O['fill2'].data.energy=fill2; O['alarm'].data.energy=alarm; O['sun'].rotation_euler=(math.radians(50),0,math.radians(sunz))
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2
