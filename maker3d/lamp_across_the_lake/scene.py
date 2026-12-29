"""The lamp across the lake: jetty + lake + far cabin, rowing boat, and the old man's room. Metres, scale 1."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}
from contextlib import contextmanager
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
wd=mat('wd','#4a3423',.7,'#7a5a3c',5,.25,None,stretch=(1,8,8)); wdx=mat('wdx','#3d2b1d',.75,'#6b4d33',5,.25,None,stretch=(8,1,8)); log=mat('log','#2e2118',.8,'#54402e',4,.4,stretch=(.6,6,6))
wall=mat('wall','#5c4330',.7,'#7d5d42',4,.2,stretch=(6,6,.6)); tab=mat('tab','#5d3820',.4,'#8d5a34',5,.1,stretch=(1,8,8),coat=.3); roofm=mat('roof','#1c2128',.8,'#30373f',5,.4,20)
brass=mat('brass','#c79a45',.28,metal=1); blk=mat('blk','#14161a',.4); steel=mat('steel','#aab2ba',.3,metal=.9); cloth=mat('cloth','#7a2f2a',.9,'#94423a',8,.2,40,sheen=.5); paint=mat('paint','#2f5f6b',.5,'#3f7683',4,.15,20); pine=mat('pine','#0f1f17',.95,'#1d3628',3,.5); hill=mat('hill','#0c1420',1,'#121d2c',1,.3)
warmw=mat('warmw','#ffb45e',.5,emit=5); flame=mat('flame','#ffb050',.5,emit=45); lens=mat('lens','#ffd9a0',.4,emit=.01); sig=mat('sig','#ffcf80',.4,emit=.01); darkg=mat('darkg','#0b1118',.08,coat=1)
def glas(n,c,r=.03): return mat(n,c,r,trans=1)
B=box
def pt(x,y,z,p,c,r=.05): l=bpy.data.lights.new('p','POINT'); l.energy=p; l.color=hx(c)[:3]; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); o.location=(x,y,z); s.collection.objects.link(o); return o
def tree(x,y,z,h):
    v=[];f=[];n=18
    for i in range(9):
        u=i/9; r=h*.2*(1-u)**.85+.1; z0=z+h*(.08+u*.85); k=len(v); v.append((x,y,z0+h*.2))
        for j in range(n): a=2*math.pi*j/n; q=r*(1.15 if j%2 else .7)*R.uniform(.85,1.15); v.append((x+q*math.cos(a),y+q*math.sin(a),z0-R.uniform(0,.05)*h))
        f+=[(k,k+1+j,k+1+(j+1)%n) for j in range(n)]
    new('tree',v,f,pine); rod((x,y,z-1),(x,y,z+h*.5),h*.018,log)
def lantern(name,loc,par=None):
    g=group(name,loc); g.parent=par
    for z,r,h in((0,.062,.03),(.185,.058,.02),(.21,.04,.03)): o=ball(0,0,z+h/2,r,blk,(1,1,h/r*.6),g,n=20)
    for i in range(4): a=i*math.pi/2+.78; rod((.056*math.cos(a),.056*math.sin(a),.02),(.056*math.cos(a),.056*math.sin(a),.19),.004,blk,g,n=6)
    ball(0,0,.085,.018,flame,(1,1,2),g,n=14); 
    P=[(.058*math.cos(a),0,.2+.13*math.sin(a)) for a in np.linspace(0,math.pi,9)]
    for a,b in zip(P,P[1:]): rod(a,b,.004,steel,g,n=6)
    l=pt(0,0,.1,9,'#ffa14a',.03); l.parent=g; return g
# ---------- outside, always there: water, hills, moon
X=300.
with part('out'):
    w=mat('water','#04080f',.07,None,.9,.0); nt=w.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.5,1); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.1; n.inputs['Detail'].default_value=5; u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.35; u.inputs['Distance'].default_value=.10; O['wmap']=mp
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],u.inputs['Height']); nt.links.new(u.outputs[0],b.inputs['Normal'])
    new('water',[(-300,-60,0),(700,-60,0),(700,500,0),(-300,500,0)],[(0,1,2,3)],w)
    for j,(y,h,m) in enumerate(((150,20,hill),(95,9,hill))):
        xs=np.arange(-220,540,5.); z=[h*(.6+.3*math.sin(x*.035+j*2)+.2*math.sin(x*.09+j)) for x in xs]; k=len(xs); new('hill',[(x,y,-1) for x in xs]+[(x,y+8,q) for x,q in zip(xs,z)],[(i,i+1,k+i+1,k+i) for i in range(k-1)],m)
    mb=ball(-13,140,46,2.6,mat('moon','#e6edff',.9,'#aab6d6',.5,emit=1),n=32); mb.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5
# ---------- the two shores
with part('shore'):
    for x in np.arange(-26,27,2.1):
        if abs(x-1)>4.6: tree(x+R.uniform(-.7,.7),52+R.uniform(0,3),.4,R.uniform(7,12))
    for x in np.arange(-24,25,3.): tree(x+R.uniform(-1,1),58+R.uniform(0,3),1,R.uniform(10,15))
    v=[];xs=np.arange(-60,61,2.)
    for x in xs: q=46+1.2*math.sin(x*.3); v+=[(x,q,-.3),(x,q+3,.7),(x,q+30,2)]
    new('bank',v,[(3*i+a,3*i+3+a,3*i+4+a,3*i+1+a) for i in range(len(xs)-1) for a in(0,1)],mat('bank','#141a16',.95,'#232c22',2,.5))
    for i in range(12): B(-2.2,4.2,48+.02*(i%2),52,.8+i*.24,.8+i*.24+.225,log,.06)
    new('rf',[(-2.7,47.2,3.5),(4.7,47.2,3.5),(4.7,50,5.6),(-2.7,50,5.6),(-2.7,47.2,3.35),(4.7,47.2,3.35)],[(0,1,2,3),(4,5,1,0)],roofm)
    B(-.75,.75,47.9,48,1.5,3.0,wd,.02); O['far']=B(-.6,.6,47.86,47.92,1.62,2.88,darkg,0); O['sigw']=B(-.6,.6,47.84,47.9,1.62,2.88,sig,0)
    B(-.03,.03,47.8,47.9,1.6,2.9,wd,0); B(-.6,.6,47.8,47.9,2.2,2.26,wd,0); B(2.0,3.0,47.88,48,.85,2.95,wd,.02)
    B(1.9,3.1,41,48,.62,.7,wdx,.01); [rod((x,y,-.5),(x,y,1.0),.07,log) for x in(1.9,3.1) for y in(41.2,44)]
    O['sigl']=area(0,47.6,2.2,1.2,1.2,0,'#ffc070',(math.pi/2,0,0))
with part('home'):
    for i in range(26): B(-.75,.75,-.02-i*.2,.165-i*.2,.40,.44,wd,.008)     # jetty planks, end at y=.165
    for y in(.05,-2,-4): [rod((q*.7,y,-.5),(q*.7,y,.62 if y>-1 else .5),.055,log) for q in(-1,1)]
    B(-3.4,1.6,-15,-12,.6,3.4,log,.05); new('rf2',[(-4,-11.3,3.3),(2.2,-11.3,3.3),(2.2,-13.5,5.2),(-4,-13.5,5.2)],[(0,1,2,3)],roofm); B(-2.4,-1.2,-12,-11.95,1.5,2.7,warmw,0); B(-1.83,-1.77,-11.95,-11.9,1.5,2.7,blk,0); B(.1,1.0,-12,-11.94,.7,2.7,wd,.02)
    for x in np.arange(-14,15,1.7):
        if abs(x+1)>3.6: tree(x+R.uniform(-.5,.5),-15+R.uniform(-2,2),.4,R.uniform(6,10))
    [tree(x,-20,1,R.uniform(9,13)) for x in np.arange(-15,16,2.2)]
    v=[(x,y,z) for x in(-40,40) for y,z in((-5,-.2),(-8,.6),(-40,1.6))]; new('bank2',v,[(0,3,4,1),(1,4,5,2)],bpy.data.materials['bank'])
O['lanJ']=None
with part('lanJ'): lantern('lanJ',(.45,-.05,.44))
# ---------- people
SAD=dict(browInnerUpLeft=.9,browInnerUpRight=.9,mouthFrown=.35,eyeWideLeft=.25,eyeWideRight=.25)
EVA=PP.Human(gender=0,age=.27,muscle=.45,weight=.45,skin='middleage_caucasian_female',hair='long01',hairColor='#8a3d1a',eyebrowColor='#5a2c16',eyes='green',clothes=['male_casualsuit05','shoes01'])
SAM=PP.Human(gender=1,age=.8,muscle=.4,weight=.5,african=1,caucasian=0,skin='old_african_male',skinTint='#ffffff',hair='short02',hairColor='#d8d5ce',eyebrowColor='#b8b4ac',eyes='ice',clothes=['male_casualsuit01','shoes02'],colors={'male_casualsuit01':'#e0c9a8'})
V3=lambda q:(q[0],-q[2],q[1]); L=PP.LEGS
def man(n,H,pose,face,loc,rz=0):
    with part(n): g=H.build(n,pose,face); g.location=loc; g.rotation_euler=(0,0,rz)
    O[n]=g; return g
def torch(hand): return dict(aim=dict(L,LeftArm=(.16,-1,.02),LeftForeArm=(.08,-1,.18)),hand=dict(Right=((-.23,1.33,.30),(-.8,-.7,-.2))),aim_=0,curl=dict(Left=.35,Right=.85))
def flash(n,g,on):
    with part(n):
        a,b=(-.20,1.355,.29),(-.19,1.37,.50); rod(V3(a),V3(b),.017,blk,g,n=16); c=(-.189,1.372,.525); rod(V3(b),V3(c),.027,blk,g,n=20); o=ball(*V3((-.188,1.373,.555)),.027,lens,(1,.35,1),g,n=20)
J=.44
g=man('evaT',EVA,torch(0),dict(PP.SMILE,mouthSmile=.85),(0,-.25,J),math.pi); flash('evaT',g,1)
g=man('evaB',EVA,dict(torch(0),turn={'Head':((0,1,0),-14)}),{},(0,-.3,J),math.pi); flash('evaB',g,1)
man('evaW',EVA,dict(aim=dict(L,LeftArm=(.16,-1,.02),LeftForeArm=(.08,-1,.18),RightArm=(-.16,-1,.02),RightForeArm=(-.08,-1,.18)),curl=dict(Left=.4,Right=.4)),dict(SAD,jawOpen=.18),(0,-.25,J),math.pi)
sit=lambda y,z,fy=.0:dict(Left=((.10,y,z),(.1,1,.6)),Right=((-.10,y,z),(-.1,1,.6)))
man('evaS',EVA,dict(root=(0,-.80,0),foot=sit(-.27,.42),turn={'Spine':((1,0,0),8),'Neck':((1,0,0),-6)},hand=dict(Left=((.05,.33,.26),(.8,-.4,-.4)),Right=((-.05,.33,.26),(-.8,-.4,-.4))),curl=dict(Left=.6,Right=.6)),dict(PP.SMILE,mouthSmile=.6),(0,-.12,J),math.pi)
with part('evaS'): q=(-0,.235,.98); rod((0,.12,J+.32),(0,.12,J+.40),.04,cloth,n=20)
# rowing: boat local frame, seat at y=0, she faces -y (stern); bow points to the far cabin
BY=22.; 
with part('boat'):
    g=O['boat']=group('boat',(0,BY,0)); t=np.linspace(-1,1,25); P=[]
    prof=[(1,.46),(.96,.34),(.82,.16),(.5,-.02),(0,-.07)]
    for i,a in enumerate(t):
        w=.66*(1-max(0,a)**2.4)*(1-.28*max(0,-a)**2)+.012; r=.16*max(0,a)**2+.05*max(0,-a)**2
        P.append([(sg*w*k,a*2.0,z*1.0+r) for sg,pr in((-1,prof),(1,prof[::-1][1:])) for k,z in pr])
    m=len(P[0]); v=[q for p in P for q in p]; o=new('hull',v,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(24) for j in range(m-1)],paint,True,g); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.025
    for sd in(0,m-1): [rod(P[i][sd],P[i+1][sd],.022,tab,g,n=8) for i in range(24)]
    B(-.6,.6,-.16,.16,.27,.31,tab,.01,g); B(-.42,.42,1.05,1.3,.32,.36,tab,.01,g)
    for sd in(-1,1): rod((sd*.655,-.30,.44),(sd*.655,-.30,.54),.016,steel,g,n=8)
    lantern('lanB',(.0,-.62,.0),g)
NR=10; O['row']=[]
for i in range(NR):
    f=2*math.pi*i/NR; c,sn=math.cos(f),math.sin(f); hz=.47+.17*c; hy=.60+.05*sn     # body space, floor of the boat = 0
    lean=16*c+2; n=f'row{i}'
    g=man(n,EVA,dict(root=(0,-.62,0),foot=sit(.10,.62),turn={'Spine':((1,0,0),lean*.6),'Spine1':((1,0,0),lean*.4),'Neck':((1,0,0),-lean*.3),'Head':((0,1,0),10*sn)},hand=dict(Left=((.17,hy,hz),(.8,-.5,-.3)),Right=((-.17,hy,hz),(-.8,-.5,-.3))),aim={'LeftHand':(-.35,0,1),'RightHand':(.35,0,1)},curl=dict(Left=1.05,Right=1.05)),dict(browInnerUpLeft=.8,browInnerUpRight=.8,browDownLeft=.3,browDownRight=.3,jawOpen=.12+.16*max(0,-c),mouthFrown=.3),(0,0,0)); g.parent=O['boat']
    with part(n):
        for sd in(-1,1):
            S_='Left' if sd>0 else 'Right'; a=Vector(V3((EVA.joint(S_+'HandMiddle1')+EVA.joint(S_+'HandMiddle3')+EVA.joint(S_+'HandIndex2'))/3)); l=Vector((sd*.655,-.30,.52)); d=(l-a).normalized(); a=a-d*.07; rod(a,a+d*2.3,.019,wd,g,n=10); e=a+d*2.45; o=B(-.07,.07,-.01,.01,-.22,.22,wd,.005,g); o.location=e; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
# ---------- the old man's room (origin X): window in the back wall, table under it, he sits left and faces right
with part('room'):
    F0=.9; Y1=1.0
    for a in((-1.9,-.55),(.75,2.2)): B(X+a[0],X+a[1],Y1,Y1+.12,F0,F0+2.6,wall,0)
    B(X-.55,X+.75,Y1,Y1+.12,F0,F0+.98,wall,0); B(X-.55,X+.75,Y1,Y1+.12,F0+2.05,F0+2.6,wall,0)
    for i in range(24): xx=X-1.9+i*.175; [B(xx-.004,xx+.004,Y1-.004,Y1+.01,F0+z0,F0+z1,blk,0) for z0,z1 in (((0,.98),(2.05,2.6)) if -.55<xx-X<.75 else ((0,2.6),))]
    for a in((-.60,-.54),(.74,.80)): B(X+a[0],X+a[1],Y1-.03,Y1+.1,F0+.94,F0+2.09,tab,.01)
    for a in((.93,.99),(2.04,2.10)): B(X-.6,X+.8,Y1-.03,Y1+.1,F0+a[0],F0+a[1],tab,.01)
    B(X+.085,X+.115,Y1+.03,Y1+.07,F0+.98,F0+2.05,tab,0); B(X-.55,X+.75,Y1+.03,Y1+.07,F0+1.5,F0+1.53,tab,0)
    for i in range(24): B(X-1.9+i*.175,X-1.9+i*.175+.17,-3.4,Y1,F0-.05,F0,wdx,.004)
    B(X-2.0,X-1.9,-3.4,Y1,F0,F0+2.6,wall,0); B(X-2,X+2.2,-3.4,Y1,F0+2.6,F0+2.7,wall,0); B(X+2.1,X+2.2,-3.4,Y1,F0,F0+2.6,wall,0)
    TZ=F0+.76; B(X-.25,X+.95,.22,.95,TZ-.04,TZ,tab,.012); [B(X+a-.03,X+a+.03,b-.03,b+.03,F0,TZ-.04,tab,.005) for a in(-.18,.88) for b in(.3,.88)]
    # chair
    B(X-.84,X-.36,.33,.79,F0+.42,F0+.46,tab,.01); [B(X+a-.02,X+a+.02,b-.02,b+.02,F0,F0+(.95 if a<-.7 else .42),tab,.005) for a in(-.82,-.38) for b in(.35,.77)]; [B(X-.84,X-.805,.35,.77,F0+z,F0+z+.07,tab,.01) for z in(.6,.75,.9)]
    # lamp: wooden box, brass button, bare dead bulb
    LX,LY=X+.17,.56; B(LX-.21,LX+.13,LY-.085,LY+.25,TZ,TZ+.06,wd,.008); BT=TZ+.06; rod((LX+.02,LY+.16,BT),(LX+.02,LY+.16,BT+.07),.022,brass,n=24)
    O['btn']=ball(LX-.12,LY,BT+.004,.034,brass,(1,1,.45),n=28)
    O['bulb']=ball(LX+.02,LY+.16,BT+.145,.062,mat('dead','#8d8883',.05,trans=.85,coat=1),(1,1,1.12),n=32); ball(LX+.02,LY+.16,BT+.115,.036,mat('soot','#15110f',.9),(1.1,1.1,1.2),n=16)
    # white cane against the table, single cup, coat hook
    rod((X+.62,.12,F0+.02),(X+.70,.26,F0+1.02),.011,mat('cane','#f4f4f4',.3),n=12); rod((X+.62,.12,F0+.02),(X+.632,.14,F0+.16),.0125,mat('caner','#c22a22',.3),n=12)
    O['spark']=ball(X+.52,90,2.3,.32,mat('spark','#ffb45e',.5,emit=60),n=12)
hp=lambda d:(0.03,.875-d,.60)      # his hand on the button, body space (filled by HX below)
SEAT=dict(root=(0,-.44,0),foot=sit(.09,.44)); SP=(X-.60,.56,F0)
def samp(d,turn={},look=0):
    # button in his body space: forward = +x world, his left = +y world
    fz=(LX-.12)-SP[0]; up=BT-F0
    return dict(SEAT,turn=dict({'Spine':((1,0,0),10),'Spine1':((1,0,0),6)},**turn),hand=dict(Right=((-.035,up+.052-d,fz-.118),(-.6,-.9,-.1)),Left=((.16,.76+.045,.50),(.7,-.7,-.2))),curl=dict(Left=.2,Right=.12),aim={'RightHand':(.0,-.30,1),'LeftHand':(-.1,-.1,1)})
BL=dict(browInnerUpLeft=.35,browInnerUpRight=.35)
for k,d in(('samU',0),('samD',.012)): man(k,SAM,samp(d),BL,SP,math.pi/2)
hd={'Spine':((1,0,0),4),'Spine1':((0,1,0),-14),'Neck':((0,1,0),-48),'Head':((1,0,0),-9)}
for k,j in(('samA',.02),('samB',.11),('samC',.22)): man(k,SAM,samp(0,hd),dict(SAD,mouthFrown=.15,jawOpen=j,eyeWideLeft=.1,eyeWideRight=.1),SP,math.pi/2)
# her inside
EP=(X+.02,-1.25,F0)
def evin(n,face): 
    g=man(n,EVA,dict(aim=dict(L,LeftArm=(.16,-1,.02),LeftForeArm=(.05,-1,.2)),hand=dict(Right=((-.27,1.22,.34),(-.8,-.6,-.2))),curl=dict(Left=.4,Right=.85),turn={'Head':((0,1,0),6)}),face,EP,math.pi)
    with part(n): lantern(n+'l',V3((-.25,.88,.40)),g)
evin('evaI',dict(SAD,jawOpen=.06)); 
with part('evaI'):
    tr=mat('tear','#ffffff',.02,trans=1); hdp=EVA.joint('Head')
# final: her hand over his, both press together
for k,d in(('endU',0),('endD',.012)):
    man('s'+k,SAM,samp(d,{'Neck':((0,1,0),-6),'Head':((1,0,0),-10)}),dict(PP.SMILE,mouthSmile=.8 if d==0 else 1,browInnerUpLeft=.8,browInnerUpRight=.8),SP,math.pi/2)
    ex,ey=LX-.10,.03; f=(LY-ey); 
    man('e'+k,EVA,dict(root=(0,-.36,0),foot=dict(Left=((.1,.09,-.25),(0,0,1)),Right=((-.1,.09,-.25),(0,0,1))),turn={'Spine':((1,0,0),8),'Neck':((0,1,0),22),'Head':((0,1,0),22)},hand=dict(Right=((.035,BT-F0+.088-d,f-.055),(-.9,-.5,0)),Left=((.2,.55,.15),(.8,-.5,0))),aim={'RightHand':(.05,-.25,1)},curl=dict(Left=.3,Right=.18)),dict(PP.SMILE,mouthSmile=.6,browInnerUpLeft=.8,browInnerUpRight=.8),(ex,ey,F0),math.pi)
with part('lanE'): lantern('lanE',(X-.13,.86,TZ))
# ---------- light, sky, camera
for m in bpy.data.materials:
    if m.node_tree and any(getattr(n,'image',None) and 'ice' in n.image.filepath for n in m.node_tree.nodes):
        N_=m.node_tree; bs=N_.nodes['Principled BSDF']; src=bs.inputs['Base Color'].links[0].from_socket; x=N_.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[0].default_value=.55; N_.links.new(src,x.inputs[6]); x.inputs[7].default_value=hx('#59666b'); N_.links.new(x.outputs[2],bs.inputs['Base Color'])
O['shf']=area(0,24,16,20,8,0,'#7f9be0',(math.radians(65),0,0))
O['moonL']=sun((math.radians(-62),0,math.radians(8)),.9,'#9fb8ff',.02); O['fill']=area(0,0,0,3,3,0,'#8fa8e8')
O['key']=area(0,0,0,.6,.6,0,'#ffb870')
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#3d5a8c'); e[1].position=.55; e[1].color=hx('#0b1230')
vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=95; nt.links.new(tc.outputs['Generated'],vo.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.02; mr.inputs['From Max'].default_value=.11; mr.inputs['To Min'].default_value=1.6; mr.inputs['To Max'].default_value=0; nt.links.new(vo.outputs['Distance'],mr.inputs[0])
ad=nt.nodes.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1; nt.links.new(rp.outputs[0],ad.inputs[6]); nt.links.new(mr.outputs[0],ad.inputs[7]); nt.links.new(ad.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.55
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.45; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=1000
def at(o,p,t): o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
# name: camera, target, vertical angle, people, parts, fill(pos,target,power), key(pos,target,power), f-stop or 0
Hh=J+1.55
SH=dict(
 over=((.75,-2.9,2.35),(-1.1,12,1.35),44,['home'],((2,-3,3),(0,-.3,1.6),40),((1.4,-1.4,2.2),(0,-.3,1.8),7),0),
 face=((.24,1.25,1.93),(-.05,-.25,1.80),40,['home'],((-1.6,1.8,2.6),(0,-.25,1.8),26),((1.2,.9,1.7),(0,-.25,1.9),11),2.8),
 side=((.85,-3.3,1.6),(.22,1.2,1.12),44,['shore','home','lanJ'],((2.5,-2.5,3),(0,0,.9),40),((1,.6,1.1),(0,0,1),2),0),
 cab=((-1,14,1.6),(.9,48,3.2),24,['shore'],((0,20,14),(0,48,2),1500),((0,0,-50),(0,0,-60),0),0),
 row=((.16,BY-2.0,1.34),(0,BY,.96),54,['shore','boat'],((-1.6,BY-2,2.4),(0,BY,1),22),((.3,BY-1.0,.35),(0,BY,1.0),6),0),
 door=((X+.12,-2.5,F0+1.45),(X-.08,.6,F0+1.05),46,['room'],((X-.9,-1.6,F0+2.3),(X-.2,.6,F0+1),16),((X+.5,-1.7,F0+1.5),(X-.2,.6,F0+1),24),0),
 hand=((LX+.05,LY-.75,TZ+.36),(LX-.05,LY,TZ+.10),42,['room'],((LX-.4,LY-.8,TZ+.7),(LX,LY,TZ),5),((LX+.5,LY-.6,TZ+.5),(LX,LY,TZ+.1),7),4),
 blind=((X+.10,-.14,F0+1.22),(X-.49,.50,F0+1.18),36,['room'],((X-.9,-.6,F0+1.6),(X-.45,.5,F0+1.2),6),((X+.45,-.2,F0+1.2),(X-.45,.5,F0+1.2),15),2.8),
 her=((X-.12,-.30,F0+1.56),(X+.02,-1.25,F0+1.42),38,['room'],((X-1.0,-.4,F0+1.9),(X,-1.2,F0+1.4),8),((X+.6,-.5,F0+1.2),(X,-1.2,F0+1.5),8),2.8),
 end=((X+1.8,.90,F0+1.45),(X-.10,.33,F0+1.04),42,['room','lanE'],((X+1.5,-.2,F0+2),(X-.2,.3,F0+1),16),((X+.75,.85,F0+1.35),(X-.5,.45,F0+1.2),17),0),
 press=((LX+.50,LY-.16,TZ+.50),(LX-.15,LY-.03,TZ+.085),34,['room','lanE'],((X+1.5,-.2,F0+2),(X-.2,.3,F0+1),14),((X+.75,.85,F0+1.35),(X-.1,.45,F0+.9),7),0))
ALL=[o for v in SETS.values() for o in v]
def state(sh,who,on=0,dn=0,row=None,cam_=0.,wave=0.,**k):
    p,t,fov,parts,fl,ky,fs=SH[sh]; p2=Vector(p).lerp(Vector(t),cam_); at(co,p2,t); cam.angle=math.radians(fov); cam.dof.use_dof=fs>0; cam.dof.aperture_fstop=fs or 8
    vis=set(); 
    for n in ['out']+parts+who: vis|=set(SETS[n])
    if row is not None:
        vis|=set(SETS[f'row{row}']); a=2*math.pi*row/NR; O['boat'].location.z=.02*math.sin(a); O['boat'].rotation_euler=(.018*math.cos(a),0,0)
    for o in ALL: o.hide_render=o not in vis
    if fs and who: g=O[who[0]]; cam.dof.focus_distance=(Vector(p2)-Vector(t)).length
    at(O['fill'],*fl[:2]); O['fill'].data.energy=fl[2]; at(O['key'],*ky[:2]); O['key'].data.energy=ky[2]
    E=lambda m,v:setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',v)
    O['sigw'].hide_render=not('shore' in parts or sh=='over') or on<=0; E(sig,14*on); O['sigl'].hide_render=O['sigw'].hide_render; O['sigl'].data.energy=900*on; O['far'].hide_render='shore' not in parts
    O['shf'].data.energy=dict(row=6000,over=3500,side=3500,cab=9000,face=0).get(sh,0); E(lens,60*k.get('fl',0)+.05); O['btn'].location.z=BT+.004-(.012 if dn else 0); O['wmap'].inputs['Location'].default_value=(0,wave,wave*.5)
SH['over'][3].append('shore')
def render(path,w=720,spp=24): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=3
T=dict(over=('over',['evaB'],1),face=('face',['evaT'],0,0,None,0,0,1),side=('side',['evaS'],1),big=('row',[],0,0,2),cab=('cab',[],0),worry=('face',['evaW'],0),row0=('row',[],0,0,0),row5=('row',[],0,0,5),door=('door',['samU'],0),hand=('hand',['samD'],0,1),blind=('blind',['samB'],0),her=('her',['evaI'],0),end=('end',['sendD','eendD'],0),press=('press',['sendU','eendU'],0))
if __name__=='__main__':
    fast(); w=set(sys.argv[1].split(',')) if len(sys.argv)>1 else set(T)
    for n,q in T.items():
        if n not in w: continue
        a=dict(zip(('sh','who','on','dn','row','cam_','wave','fl'),q)); t0=time.time(); state(**a); render(f'/tmp/r3/t_{n}.jpg',400,10); print(n,round(time.time()-t0,1),flush=True)
