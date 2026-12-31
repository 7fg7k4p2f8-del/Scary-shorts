"""Who woke up in his bed: narrow hallway (x -.8..1.0, y 0..6, front door at y=6), kitchen table with laptop at x=20, shelf with the hidden camera at x=40. Metres.
Realism: hidden-camera look (infrared light from the lens), daylight through the door, screen light on the face, shallow depth of field."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, cv2, subprocess
from contextlib import contextmanager
from mathutils import Euler
from faces import *
pi=math.pi; TMP='/tmp/r4'; s=reset(); s.cycles.transparent_max_bounces=10; B=box; O={}; SETS={}; KX=20.; SX=40.; q_=np.random.default_rng(8)
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
wall=mat('wall','#b7b1a4',.85,'#aea796',1.6,.10,90); trim=mat('trim','#e2ddd2',.45); ceil=mat('ceil','#cfcac0',.9,'#c8c2b6',2,.08,60); planks=[mat(f'pl{i}',a,.38,b,2.2,.18,24,stretch=(9,.7,1)) for i,(a,b) in enumerate((('#6d4a2e','#59391f'),('#74502f','#5d3d24'),('#664327','#53351e'),('#7a5535','#634329'),('#6a4830','#573a25')))]
rug=mat('rug','#4e2b28',.98,'#39302f',26,.6,120); doorm=mat('doorm','#4b5a55',.42,'#45534f',3,.08,30); steel=mat('steel','#b9babc',.28,metal=1); dark=mat('dark','#17181a',.45); oak=mat('oak','#8a623c',.45,'#75502f',3,.15,20,stretch=(1,9,9)); coat1=mat('coat1','#2c3440',.95,'#242b36',8,.5,60); coat2=mat('coat2','#5a4632',.95,'#4b3a29',8,.5,60); shoe=mat('shoe','#2b2320',.55); paint1=mat('paint1','#54707a',.7,'#c9b48c',3.2,.1); glass=mat('glass','#dfe9ee',.12,coat=1); ceramic=mat('ceramic','#d8d4cb',.25,coat=.5); alu=mat('alu','#8d9094',.35,metal=1); keym=mat('keym','#1b1c1e',.55); led=mat('led','#ff1408',.4,emit=14); lensm=mat('lensm','#08080c',.05,coat=1); brick=mat('path','#4a4845',.9,'#3a3937',5,.4,30); lampsh=mat('lampsh','#efe2c4',.8)
def light(kind,p,e,c,r=.05,ang=60):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.8
    o=bpy.data.objects.new('l',l); o.location=p; s.collection.objects.link(o); return o
def cloth(x,y,z0,z1,w,d,m,seed,par=None):      # hanging coat with folds
    n=60; k=26; v=[]; g=np.random.default_rng(seed); ph=g.uniform(0,6,4)
    for i in range(k+1):
        u=i/k; r=.35+.65*min(1,u*3.2); 
        for j in range(n): a=2*pi*j/n; f=1+(.10*math.sin(5*a+ph[0])+.07*math.sin(9*a+ph[1]+u*2))*u; v.append((x+w*r*f*math.cos(a),y+d*r*f*math.sin(a),z1-(z1-z0)*u-.02*math.sin(3*a+ph[2])*u))
    return new('coat',v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(k) for j in range(n)],m,True,par)
X0,X1,Y1,ZC=-.8,1.0,6.,2.55
with part('hall'):
    x=X0; i=0
    while x<X1:
        y=-1.-q_.uniform(0,.9)
        while y<Y1: l=q_.uniform(1.1,1.7); B(x+.0015,x+.1185,y+.0015,min(y+l,Y1)-.0015,-.03,0,planks[q_.integers(5)],.003,seg=1); y+=l
        x+=.12
    B(X0-.1,X0,-1,1.05,0,ZC,wall,0); B(X0-.1,X0,1.95,Y1,0,ZC,wall,0); B(X0-.1,X0,1.05,1.95,2.06,ZC,wall,0); B(X1,X1+.1,-1,Y1,0,ZC,wall,0); B(X0-.1,X1+.1,-1,Y1,ZC,ZC+.1,ceil,0); B(X0-.1,X1+.1,-1.1,-1,0,ZC,wall,0)
    for a,b in((-1,.97),(2.03,Y1)): B(X0,X0+.016,a,b,0,.11,trim,.004)
    B(X1-.016,X1,-1,Y1,0,.11,trim,.004); [B(X0-.02,X0+.022,a,a+.08,0,2.12,trim,.005) for a in(.97,1.95)]; B(X0-.02,X0+.022,.97,2.03,2.06,2.14,trim,.005)
    B(X0-1.8,X0-.1,.4,2.6,-.03,0,planks[0],0); B(X0-1.9,X0-1.8,.4,2.6,0,ZC,wall,0)      # dark bedroom behind the opening
    # end wall round the front door
    B(X0,-.42,Y1,Y1+.12,0,ZC,wall,0); B(.62,X1,Y1,Y1+.12,0,ZC,wall,0); B(-.42,.62,Y1,Y1+.12,2.1,ZC,wall,0); [B(a,a+.08,Y1-.02,Y1+.12,0,2.18,trim,.005) for a in(-.5,.62)]; B(-.5,.70,Y1-.02,Y1+.12,2.1,2.18,trim,.005)
    n=40; v=[]; W_=30
    for i in range(W_+1):
        for j in range(n*3+1): v.append((-.42+.84*i/W_,1.2+3.6*j/(n*3),.008+.003*math.sin(j*.9+i)*(j<6)+.0015*math.sin(i*1.7+j*.31)))
    m=n*3+1; new('rug',v,[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(W_) for j in range(n*3)],rug,True); [B(-.42,.42,y,y+.05,.004,.0125,mat('rugb','#a08a68',.95,'#8c7755',30,.5,120),.002) for y in(1.28,4.67)]
    # console table, bowl, keys, lamp, picture, coats, shoes, switch
    B(.70,.985,3.55,4.55,.76,.79,oak,.006); [B(a,a+.035,b,b+.035,0,.76,oak,.004) for a in(.72,.94) for b in(3.58,4.49)]; B(.72,.975,3.6,4.5,.66,.76,oak,.004); ball(.84,3.85,.82,.075,ceramic,(1,1,.45)); rod((.80,4.02,.80),(.86,4.08,.80),.005,steel,n=8)
    rod((.86,4.35,.79),(.86,4.35,1.05),.010,steel); v=[(.86+r*math.cos(a),4.35+r*math.sin(a),z) for z,r in((1.02,.11),(1.22,.075)) for a in np.linspace(0,2*pi,33)[:-1]]; new('shade',v,[(j,(j+1)%32,32+(j+1)%32,32+j) for j in range(32)],lampsh,True)
    B(.975,.995,3.72,4.30,1.42,1.86,dark,.004); B(.968,.976,3.76,4.26,1.46,1.82,paint1,0)
    B(-.79,-.765,4.35,5.45,1.68,1.76,oak,.004); [rod((-.77,y,1.71),(-.70,y,1.74),.008,steel,n=8) for y in(4.5,4.8,5.1,5.35)]; cloth(-.67,4.55,.80,1.72,.13,.20,coat1,1); cloth(-.67,5.05,.95,1.72,.12,.19,coat2,2)
    for y in(4.45,4.57,4.95,5.07): ball(-.62,y,.045,.05,shoe,(2.4,.85,.95),n=24); ball(-.70,y,.075,.045,shoe,(1.1,.85,1.4),n=20)
    B(.985,1.0,5.35,5.43,1.08,1.20,trim,.004)
with part('door'):
    g=O['door']=group('door',(-.42,Y1+.03,0)); B(0,1.04,0,.045,.008,2.095,doorm,.004,g)
    for a,b,c,d in((.14,.90,.22,.90),(.14,.90,1.05,1.35)): B(a,b,-.006,.002,c,d,doorm,.012,g)
    B(.30,.74,-.008,.053,1.50,1.86,mat('frost','#aeb8ba',.3,coat=.6),.006,g); rod((.965,-.045,1.02),(.85,-.045,1.02),.010,steel,g); rod((.965,0,1.02),(.965,-.045,1.02),.012,steel,g); B(.94,.99,-.006,0,.93,1.10,steel,.004,g); o=ball(.965,-.008,1.20,.022,steel,(1,.5,1),g,n=20); rod((.965,-.015,1.20),(.965,-.035,1.20),.006,steel,g)
    rod((.05,-.05,1.55),(.05,-.05,1.55),.001,steel,g)
with part('out'): B(-3,3,Y1+.12,Y1+14,-.12,-.02,brick,0); B(-.45,.65,Y1,Y1+.2,-.03,.008,oak,.004)
# kitchen table
with part('kit'):
    K=KX; B(K-3,K+3,2.6,2.7,0,2.6,wall,0); B(K-3,K+3,-3,2.6,-.05,0,planks[1],0); B(K-1.0,K+1.0,-.95,-.10,.72,.755,oak,.006); [B(K+a-.03,K+a+.03,b,b+.06,0,.72,oak,.004) for a in(-.94,.94) for b in(-.9,-.2)]
    # counter, shelf and window behind, out of focus
    B(K-2.6,K+2.6,2.0,2.6,.0,.90,mat('cab','#59645f',.5),.01); B(K-2.6,K+2.6,1.97,2.6,.90,.94,oak,.006); B(K-2.2,K-.75,2.42,2.6,1.55,1.58,oak,.004); [ball(K-2.0+.17*i,2.5,1.63,.055,[ceramic,paint1,ceramic,doorm,ceramic,coat2,ceramic][i],(1,1,1.2),n=16) for i in range(7)]
    cyl_=lambda x,y,z0,z1,r,m:rod((x,y,z0+r*.0),(x,y,z1),r,m,n=24); cyl_(K+1.6,2.3,.96,1.18,.07,steel); cyl_(K+1.25,2.35,.96,1.10,.05,ceramic)
    B(K+.35,K+1.45,2.585,2.60,1.15,2.15,mat('sky','#8fa6c4',.5,emit=1.2),0); [B(K+a,K+b,2.55,2.60,c,d,trim,.004) for a,b,c,d in((.29,.35,1.09,2.21),(1.45,1.51,1.09,2.21),(.29,1.51,1.09,1.15),(.29,1.51,2.15,2.21),(.88,.92,1.15,2.15))]
    # laptop: base, keys, lid
    g=O['lap']=group('lap',(K,-.62,.757)); B(-.165,.165,-.115,.115,0,.014,alu,.005,g); B(-.145,.145,-.03,.095,.0135,.0145,keym,0,g)
    for r in range(5):
        for c in range(14): B(-.142+c*.0205,-.142+c*.0205+.017,-.026+r*.024,-.026+r*.024+.020,.0145,.0175,keym,.002,g,seg=1)
    l=O['lid']=group('lid',(0,-.118,.012)); l.parent=g; l.rotation_euler=(math.radians(-20),0,0); l.rotation_euler=(math.radians(18),0,0); B(-.165,.165,-.006,0,0,.225,alu,.004,l); B(-.160,.160,0,.0015,.004,.221,dark,.001,l)
    # mug
    n=32; v=[(K-.30+r*math.cos(2*pi*j/n),-.55+r*math.sin(2*pi*j/n),z) for z,r in((.756,.036),(.850,.040),(.850,.036),(.765,.033)) for j in range(n)]; new('mug',v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)],ceramic,True); P=[(K-.34-.026*math.sin(a),-.55,.805-.026*math.cos(a)) for a in np.linspace(0,pi,9)]; [rod(a,b,.0045,ceramic,n=8) for a,b in zip(P,P[1:])]
scr=bpy.data.materials.new('scr'); scr.use_nodes=True; nt=scr.node_tree; nt.nodes.clear(); T_=nt.nodes.new('ShaderNodeTexImage'); E_=nt.nodes.new('ShaderNodeEmission'); E_.inputs[1].default_value=1.5; o_=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(T_.outputs[0],E_.inputs[0]); nt.links.new(E_.outputs[0],o_.inputs[0])
with part('kit'):
    o=new('screen',[(.152,.0025,.012),(-.152,.0025,.012),(-.152,.0025,.214),(.152,.0025,.214)],[(0,1,2,3)],scr,par=O['lid']); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
def screen_img(f): T_.image=bpy.data.images.load(f,check_existing=False)
# shelf with the hidden camera
with part('shelf'):
    B(SX-1,SX+1,.22,.26,0,3,wall,0); B(SX-1,SX+1,-.02,.22,1.38,1.41,oak,.004); B(SX-1,SX+1,-.02,.22,1.78,1.81,oak,.004); cols=[mat(f'bk{i}',c,.75,d,9,.15,60) for i,(c,d) in enumerate((('#5d2622','#4d1f1c'),('#27443d','#203a34'),('#2c3553','#252d47'),('#8a6a3c','#7a5c33'),('#3b3330','#2f2927'),('#a49a86','#958b77')))]
    x=SX-.95
    while x<SX+.95:
        w=q_.uniform(.018,.045); h=q_.uniform(.19,.29); d=q_.uniform(.13,.17)
        if x+w<SX-.045 or x>SX+.040: o=B(x,x+w-.0015,.2-d,.2,1.41,1.41+h,cols[q_.integers(6)],.003,rot=(0,q_.uniform(-.01,.01),0)); [B(x-.0005,x+w-.001,.2-d-.0008,.2-d+.002,1.41+z,1.414+z,mat('gilt','#b99a55',.4,metal=.7),0) for z in((.03,h-.035) if q_.random()<.5 else ())]
        x+=w
    B(SX-.026,SX+.026,.055,.10,1.411,1.468,dark,.010,seg=4); rod((SX,.058,1.443),(SX,.046,1.443),.017,dark,n=32); ball(SX,.046,1.443,.0125,lensm,(1,.5,1),n=32); ball(SX+.017,.0545,1.422,.0022,led,n=12)
# ---------- Daniel
H=PP.Human(gender=1,age=.24,muscle=.56,weight=.52,skin='middleage_caucasian_male',hair='short04',hairColor='#5a4030',eyebrows='eyebrow010',eyebrowColor='#3a281c',eyes='brown',clothes=['male_casualsuit06'],detail={}); H.R0=marks(H); real_face(H,'dan'); TEE=sleepwear()
for k in H.px:
    if k[0]=='clothes': k[1]['texture']=TEE
def man(n,pose,face):
    with part(n): g=H.build(n,pose,face); O[n]=g
    m=H.R0; EY[n]=V3(H.Rw[PP.BI['Head']]@((m['L']+m['R'])/2-H.J[PP.BI['Head']])+H.T[PP.BI['Head']])
EY={}; ST=PP.STAND; L=PP.LEGS
fear=dict(browInnerUpLeft=.8,browInnerUpRight=.8,eyeWideLeft=.5,eyeWideRight=.5,mouthFrown=.25); shock=dict(browInnerUpLeft=.9,browInnerUpRight=.9,eyeWideLeft=.9,eyeWideRight=.9,jawOpen=.16)
def step_(a,b,sw):      # a: stride of the left leg -1..1, b: bend of the leg that swings
    f=lambda k,bend:((.0,-1,.42*k),(.0,-1,.42*k-.10-bend)); l,l2=f(a,b if sw=='L' else 0); r,r2=f(-a,b if sw=='R' else 0)
    return dict(aim=dict(LeftUpLeg=(.03,*l[1:]),LeftLeg=(.01,*l2[1:]),RightUpLeg=(-.03,*r[1:]),RightLeg=(-.01,*r2[1:]),LeftArm=(.13,-1,-.22*a),LeftForeArm=(.05,-1,.14-.2*a),RightArm=(-.13,-1,.22*a),RightForeArm=(-.05,-1,.14+.2*a)),root=(0,-.035*abs(a),0),curl=dict(Left=.35,Right=.35),turn={'Neck':((1,0,0),7)})
WK=[step_(1,.0,'R'),step_(.45,.75,'R'),step_(-.35,.6,'R'),step_(-1,0,'L'),step_(-.45,.75,'L'),step_(.35,.6,'L')]
for i,p in enumerate(WK): man(f'w{i}',p,{})
man('stand',ST,{}); man('slump',dict(ST,turn={'Neck':((1,0,0),8),'Head':((1,0,0),6)}),{})
man('worry',dict(ST,gaze=(3,-2)),dict(fear,jawOpen=.05)); man('stare',dict(ST,turn={'Neck':((1,0,0),-6),'Head':((1,0,0),-9)},gaze=(0,3)),dict(eyeWideLeft=.25,eyeWideRight=.25)); man('smile',dict(ST,turn={'Neck':((1,0,0),-6),'Head':((1,0,0),-9)},gaze=(0,3)),dict(mouthSmile=.75,eyeWideLeft=.6,eyeWideRight=.6))
man('place',dict(aim=dict(ST['aim']),hand=dict(Right=((-.20,1.52,.40),(-.8,-.6,0))),curl=dict(Left=.35,Right=.45),turn={'Neck':((1,0,0),-3)},gaze=(-6,4)),dict(browDownLeft=.3,browDownRight=.3,mouthPress=.3))
man('grab',dict(aim=dict(ST['aim'],**L),hand=dict(Right=((-.16,1.02,.52),(-.7,-.7,-.2))),curl=dict(Left=.35,Right=.6)),{})
SIT=dict(LeftUpLeg=(.12,-.12,1),LeftLeg=(.02,-1,.05),RightUpLeg=(-.12,-.12,1),RightLeg=(-.02,-1,.05))
sit=lambda **k:dict(dict(aim=dict(SIT),root=(0,-.40,0),hand=dict(Left=((.09,.80,.40),(.8,-.5,-.3)),Right=((-.09,.80,.40),(-.8,-.5,-.3))),curl=dict(Left=.45,Right=.45)),**k)
man('s0',sit(turn={'Spine':((1,0,0),5),'Neck':((1,0,0),8),'Head':((1,0,0),6)},gaze=(0,-10)),dict(browDownLeft=.2,browDownRight=.2)); man('s1',sit(turn={'Spine':((1,0,0),8),'Neck':((1,0,0),6),'Head':((1,0,0),5)},gaze=(0,-10)),dict(shock))
def look(n,u,sm):      # head and eyes come up from the screen to the viewer, then the smile
    e=u*u*(3-2*u); man(n,sit(turn={'Spine':((1,0,0),6),'Neck':((1,0,0),10-6*e),'Head':((1,0,0),9-8*e)},gaze=(0,-14+6*min(1,e*1.5))),dict(eyeWideLeft=.1+.25*e+.2*sm,eyeWideRight=.1+.25*e+.2*sm,mouthSmile=.62*sm,browInnerUpLeft=.1*sm))
for i in range(17): look(f'f{i}',i/16,0)
for i in range(1,8): look(f'g{i}',1,i/7)
for m in bpy.data.materials:      # less plastic: rougher hair and cloth, softer skin
    if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
    I=m.node_tree.nodes['Principled BSDF'].inputs
    if m.name.startswith('short04'): I['Roughness'].default_value=.75; I['Specular IOR Level'].default_value=.2
    if m.name.startswith('skin'): I['Roughness'].default_value=.52; I['Specular IOR Level'].default_value=.45; I['Subsurface Weight'].default_value=.22; I['Subsurface Radius'].default_value=(.012,.005,.003)
    if 'casualsuit' in m.name: I['Sheen Weight'].default_value=.15; I['Roughness'].default_value=.92
# ---------- light and camera
for k_ in('fill','key','rim'): O[k_]=area(0,0,0,.6,.6,0,'#ffffff')
O['ir']=light('SPOT',(0,0,0),0,'#ffffff',.012,120); O['lamp']=light('POINT',(.86,4.35,1.12),0,'#ffc37a',.05); O['ceil']=area(.1,2.6,ZC-.06,.35,.35,0,'#ffd7a4'); O['day']=area(.1,Y1+1.6,1.7,2.4,2.8,0,'#dfe8f5',(pi/2,0,pi)); O['sun']=sun((0,0,0),0,'#ffe6c4',.02); O['scr']=area(KX,-.60,.93,.30,.20,0,'#a9c4ea'); O['win']=area(KX+.9,2.45,1.7,1.1,1.0,0,'#9db7dd',(pi/2,0,pi))
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.02
def at(o,p,t,roll=0): o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def eye(n,p): return Vector(p[:3])+Matrix.Rotation(p[3],3,'Z')@EY[n]
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=None,pos=None,door=0,lights={},area_={},amb=('#1b2433',.05),exp=0,f=0,foc=None,roll=0):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=foc or (Vector(p)-Vector(t)).length; s.view_settings.exposure=exp
    vis=set(o for n in list(parts)+([who] if who else []) for o in SETS[n])
    for o in ALL: o.hide_render=o not in vis
    if who: O[who].location=pos[:3]; O[who].rotation_euler=(0,0,pos[3])
    O['door'].rotation_euler=(0,0,-math.radians(door))
    for k in('ir','lamp','ceil','day','sun','scr','win'): e=lights.get(k,0); O[k].data.energy=e; O[k].hide_render=not e
    at(O['scr'],(KX,-.60,.92),(KX,-.02,1.17))
    if 'ir' in lights: at(O['ir'],(p[0]+.02,p[1]-.01,p[2]+.03),t)
    if lights.get('sun'): at(O['sun'],(1.2,Y1+4,3.4),(.2,Y1-1.2,0))
    for k in('fill','key','rim'):
        q=area_.get(k); O[k].data.energy=q[2] if q else 0; O[k].hide_render=not q
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3])[:3]; O[k].data.size=O[k].data.size_y=q[4] if len(q)>4 else .5
    bg.inputs[0].default_value=hx(amb[0]); bg.inputs[1].default_value=amb[1]
def render(path,w=810,spp=16): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.denoising_quality='HIGH' if spp>12 else 'FAST'; c.denoising_prefilter='FAST'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96; s.render.filepath=path; bpy.ops.render.render(write_still=True)
