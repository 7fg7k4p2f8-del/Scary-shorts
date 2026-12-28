import sys,time; sys.path.insert(0,'.'); from kit import *
from PIL import Image,ImageDraw
s=reset(); s.cycles.transparent_max_bounces=10; O={}
X0,X1,Z0,Z1,D=-4.2,4.2,-7.7,-3.0,3.2; SX=-2.9; SW=.62     # room, depth, ladder shaft
soil=mat('soil','#3a2114',.95,'#7a4c2c',2.2,.9,9); dark=mat('dark','#24140c',.98,'#4a2d1b',3,.9,8)
conc=mat('conc','#8d9096',.8,'#a9abae',1.6,.25,14); edge=mat('edge','#b4b6b8',.75,'#c6c7c8',4,.2,20)
wood=mat('wood','#7a4524',.45,'#b87a45',2.5,.12,None,coat=.25,stretch=(.5,6,6)); plank=mat('plank','#a03228',.6,'#c24a3a',3,.25,None,stretch=(.6,5,9)); roofm=mat('roof','#2f3642',.8,'#4a5362',5,.4,20)
white=mat('white','#e9e6de',.6,'#f7f5ef',4,.1); stone=mat('stone','#6d655c',.8,'#a69b8c',2.5,.4); steel=mat('steel','#d8a83a',.35,metal=.6); black=mat('black','#101114',.35)
velvet=mat('velvet','#8a1226',.85,'#a81c34',3,.1,30,sheen=.8); gold=mat('gold','#d9a441',.3,metal=.9); red=mat('red','#b81f1c',.3,coat=.6); glass=mat('glass','#ffffff',.03,trans=1); pc=mat('pc','#fff0c4',.8,emit=.35)
# --- earth around the room
B=lambda *a,m=soil,b=.02:box(*a,m,b)
B(-8,X0,0,6,-13,0);B(X1,8,0,6,-13,0);B(X0,X1,0,6,-13,Z0);B(X0,SX-SW,0,6,Z1,0);B(SX+SW,X1,0,6,Z1,0);B(X0,X1,D,6,Z0,0)
B(SX-SW,SX+SW,1.3,D,Z1,0)
def cav(x,z,p=.12): return (X0-p<x<X1+p and Z0-p<z<Z1+p) or (abs(x-SX)<SW+p and z>Z1-p)
for i in range(420):
    x,z=R.uniform(-6,6),R.uniform(-12,-.15); r=abs(R.normal(.05,.07))+.03
    if not cav(x,z,r+.05): ball(x,.02,z,r,stone if i%3 else soil,(R.uniform(.8,1.5),.6,R.uniform(.6,1)),rot=(0,R.uniform(0,3),0),n=12)
# crumbly earth surface
n=26000; x=R.uniform(-6,6,n); z=R.uniform(-12,0,n); k=np.array([not cav(a,b,.02) for a,b in zip(x,z)]); p=np.stack([x,np.zeros(n)+.005,z],1)[k]; strands(p,np.tile([0,-1.,0],(len(p),1)),.05,.028,soil,None,.2,1.6,'crumbs')
# earth that gets dug out: chunks, sorted by digging order
O['chunks']=[]
def chunk(x,z,r,o):
    v=ball(x,.55,z,r,dark if R.random()<.5 else soil,(1,1,1),n=10); me=v.data; a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); a*=1+R.normal(0,.13,(len(a),1)); me.vertices.foreach_set('co',a.ravel()); O['chunks'].append((o,v))
for z in np.arange(-.3,Z1,-.42):
    for x in(SX-.32,SX+.32): chunk(x,z,.36,-z)
for z in np.arange(Z1-.2,Z0,-.47):
    for x in np.arange(X0+.2,X1,.47): chunk(x+R.uniform(-.12,.12),z+R.uniform(-.1,.1),R.uniform(.3,.42),10+abs(x-SX)*1.0-z*.35+R.uniform(0,.9))
O['fill']=box(X0,X1,.7,D,Z0,Z1,dark,.0); O['fill2']=box(SX-SW,SX+SW,.7,1.3,Z1,0,dark,.0)
O['chunks'].sort(key=lambda q:q[0]); O['chunks']=[q[1] for q in O['chunks']]
# --- concrete
g=O['wall']=group('wall'); t=.12
box(X0,X1,D-.1,D,Z0,Z1,conc,0,g); box(X0,X0+t,0-.03,D,Z0,Z1,edge,0,g); box(X1-t,X1,-.03,D,Z0,Z1,edge,0,g); box(SX+SW-t,X1,-.03,D,Z1-t,Z1,edge,0,g); box(X0,SX-SW+t,-.03,D,Z1-t,Z1,edge,0,g); box(X0,X1,-.03,D,Z0,Z0+t,edge,0,g)
for q in(-1,1): xx=SX+q*SW; box(min(xx,xx-q*t),max(xx,xx-q*t),-.03,1.3,Z1-t,.06,edge,0,g)
box(SX-SW,SX+SW,1.2,1.3,Z1,.0,conc,0,g)
for x in(-1.4,1.4): box(x-.012,x+.012,D-.115,D-.09,Z0,Z1,black,0,g)
g=O['ladder']=group('ladder')
for q in(-.3,.3): rod((SX+q,.62,Z0+.25),(SX+q,.62,.35),.045,steel,g)
for z in np.arange(Z0+.5,.3,.42): rod((SX-.3,.62,z),(SX+.3,.62,z),.032,steel,g)
O['floor']=[]; F=Z0+t+.1
for i in range(14): w=(X1-X0-2*t)/14; O['floor'].append(box(X0+t+i*w+.012,X0+t+(i+1)*w-.012,-.03,D-.1,Z0+t,F,wood,.015))
g=O['lights']=group('lights'); bulb=mat('bulb','#ffb35a',.4,emit=16); L0=[]
for i in range(41): u=i/40; x=-2.0+u*5.9; L0.append((x,.5,Z1-.22-.22*abs(math.sin(u*math.pi*5))))
for a,b in zip(L0,L0[1:]): rod(a,b,.012,black,g,n=6)
for a in L0[1::2]: ball(a[0],a[1],a[2]-.09,.055,bulb,(1,1,1.3),g,n=12)
O['warm']=area(.6,1.4,Z1-.2,5.5,1.6,0,'#ffb878'); O['fillL']=area(0,-7,-4.6,7,4,0,'#ffdcb8',(math.pi/2,0,0))
# --- screen
def movie(k):
    im=Image.new('RGB',(640,360)); d=ImageDraw.Draw(im); c=(((255,150,70),(90,40,110)),((90,190,255),(20,50,120)),((255,190,120),(150,40,70)))[k]
    for y in range(360): u=y/360; d.line([(0,y),(640,y)],tuple(int(c[1][i]*(1-u)+c[0][i]*u) for i in range(3)))
    d.ellipse((280+k*60,90,380+k*60,190),(255,244,210))
    for j,(col,am) in enumerate((((70,50,90),50),((40,30,60),36),((18,14,30),26))): d.polygon([(0,360)]+[(x,250+j*32+am*math.sin(x*.011*(j+1)+j*2+k)+am*.4*math.sin(x*.035+j)) for x in range(0,641,8)]+[(640,360)],col)
    d.rectangle((0,0,640,30),(0,0,0)); d.rectangle((0,330,640,360),(0,0,0)); return np.array(im)
g=O['screen']=group('screen',(1.55,D-.25,-4.75)); box(-1.95,1.95,-.05,.08,-1.13,1.13,black,.04,g); O['pics']=[screen(-1.88,1.88,-.06,-1.06,1.06,picture(f'm{i}',movie(i),2.6),g) for i in range(3)]; O['idle']=screen(-1.88,1.88,-.058,-1.06,1.06,mat('idle','#0c1016',.15),g)
O['scrL']=area(1.55,D-.45,-4.75,3.6,2,0,'#ffc9a0',(math.pi/2,0,0))
# --- chairs, popcorn machine
def chair(x):
    g=group('chair',(x,1.35,F)); box(-.62,.62,-.5,.5,.14,.58,velvet,.13,g,6); box(-.56,.56,-.56,.32,.5,.76,velvet,.12,g,6); box(-.62,.62,.28,.62,.4,1.75,velvet,.16,g,6)
    for q in(-1,1): box(q*.78-.16,q*.78+.16,-.55,.5,.1,.98,velvet,.13,g,6); box(q*.78-.12,q*.78+.12,-.45,.4,0,.12,black,.02,g)
    for i in range(3):
        for k in(-1,0,1): ball(k*.32,.275,1.0+i*.24,.028,gold,par=g,n=10)
    return g
O['ch1'],O['ch2']=chair(.35),chair(2.75)
g=O['pop']=group('pop',(-1.35,1.6,F)); box(-.5,.5,-.4,.4,.1,1.1,red,.05,g); box(-.5,.5,-.4,.4,2.1,2.25,red,.04,g); box(-.56,.56,-.46,.46,2.24,2.34,gold,.03,g); ball(0,0,2.34,.4,red,(1.15,.9,.45),g)
for a in(-1,1):
    for b in(-1,1): rod((a*.46,b*.36,1.1),(a*.46,b*.36,2.1),.025,gold,g,n=8)
    rod((a*.4,-.42,.62),(a*.4+.001,.42,.62),.13,black,g) if 0 else None
new('gl',[(-.45,-.37,1.1),(.45,-.37,1.1),(.45,-.37,2.1),(-.45,-.37,2.1)],[(0,1,2,3)],glass,par=g)
for i in range(170): a,b=R.uniform(-.4,.4),R.uniform(-.3,.3); ball(a,b,1.13+R.uniform(0,.42-abs(a)*.4),R.uniform(.045,.07),pc,(1,1,.85),g,n=8)
ball(0,0,2.02,.07,mat('hot','#ffd28a',emit=30),par=g,n=12)
for i,c in enumerate('POP'): 
    cu=bpy.data.curves.new('t','FONT'); cu.body=c; cu.size=.42; cu.extrude=.02; cu.align_x='CENTER'; o=bpy.data.objects.new('t',cu); o.data.materials.append(white); o.location=(-.3+i*.3,-.42,.45); o.rotation_euler=(math.pi/2,0,0); s.collection.objects.link(o); o.parent=g
# --- garden
gm=[mat('g%d'%i,a,.6,b,3,sss=.1) for i,(a,b) in enumerate((('#2c5a1c','#5d9a33'),('#3c7024','#7cb545'),('#24491a','#4c8429')))]
tf=mat('turf','#2c4a1a',.9,'#466f2a',6,.5); box(-9,SX-SW,0,1.3,-.06,.02,tf,0); box(SX+SW,9,0,1.3,-.06,.02,tf,0); box(-9,9,1.3,14,-.06,.02,tf,0); O['hole']=box(SX-SW,SX+SW,0,1.3,-.06,.02,tf,0)
for i in range(3):
    n=15000; x=R.uniform(-6.5,6.5,n); y=R.uniform(0,1,n)**1.6*7-.03; k=~((abs(x-SX)<SW+.06)&(y<1.36)); q=np.stack([x,y,np.zeros(n)+.01],1)[k]; strands(q,np.tile([0,0,1.],(len(q),1)),.24,.013,gm[i],None,.25,.75,'grass')
x=R.uniform(SX-SW,SX+SW,2600); y=R.uniform(0,1.3,2600); O['patch']=strands(np.stack([x,y,x*0+.01],1),np.tile([0,0,1.],(2600,1)),.24,.013,gm[1],None,.25,.75)
for i in range(14): x=-6.4+i*.62; box(x-.23,x+.23,3.6,3.68,.05,1.5+.03*(i%2),white,.03); 
box(-7,2.2,3.7,3.78,.45,.6,white,.02); box(-7,2.2,3.7,3.78,1.1,1.25,white,.02)
wl=mat('wl','#d9c39a',.8,'#e8d6b2',2,.15,30); box(1.9,8,6,10,0,4.2,wl,.03)
for i in range(16): box(1.88,8,5.96,6.0,i*.27,i*.27+.25,wl,.01)
v=[(1.2,5.4,4.1),(8.6,5.4,4.1),(8.6,8,6.6),(1.2,8,6.6),(1.2,5.4,3.95),(8.6,5.4,3.95)]; new('rf',v,[(0,1,2,3),(4,5,1,0)],mat('rf','#7d3524',.8,'#a94f38',4,.5,18))
O['win']=mat('win','#7fa9c4',.1,emit=.01)
for x in(2.9,): box(x-.62,x+.62,5.9,5.97,1.6,3.3,white,.03); box(x-.5,x+.5,5.87,5.92,1.72,3.18,O['win'],0); box(x-.03,x+.03,5.84,5.9,1.7,3.2,white,0); box(x-.5,x+.5,5.84,5.9,2.42,2.48,white,0)
box(4.2,5.3,5.9,5.97,0,2.6,mat('door','#4d2c1c',.5,'#6d4229',3,.1,stretch=(6,1,.6)),.03)
bark=mat('bark','#3c2a1e',.9,'#5e4632',6,.8); rod((-4.6,6.5,0),(-4.5,6.5,4),.3,bark,r2=.18)
for i in range(5): a=R.normal(size=(5200,3)); a/=np.linalg.norm(a,axis=1)[:,None]; c=np.array([(-5.4,6.4,4.6),(-3.6,6.2,4.8),(-4.5,6.6,6.0),(-5.6,6.8,5.9),(-3.5,6.9,5.9)][i]); strands(c+a*R.uniform(.7,1.25,(5200,1)),a,.2,.06,gm[i%3],None,.4,1.2,'leaf')
# --- doghouse (origin at the middle of its base)
g=O['dh']=group('dh',(SX,.85,.02))
for i in range(7):
    z=i*.245
    if i<5: box(-1.05,-.42,-.8,-.7,z,z+.235,plank,.02,g); box(.42,1.05,-.8,-.7,z,z+.235,plank,.02,g)
    else: box(-1.05,1.05,-.8,-.7,z,z+.235,plank,.02,g)
    for q in(-1,1): box(q*1.0-.05,q*1.0+.05,-.7,.8,z,z+.235,plank,.02,g)
box(-1,1,.7,.8,0,1.7,plank,.02,g); new('gab',[(-1.05,-.78,1.7),(1.05,-.78,1.7),(0,-.78,2.65)],[(0,1,2)],plank,par=g); box(-1,1,-.6,.7,1.6,1.68,black,0,g)
for q in(-1,1):
    for i in range(6): u=i/6; xm=q*(1.42-u*1.36); zm=1.42+u*1.16; o=box(xm-.17,xm+.17,-1.0,.95,zm-.03,zm+.03,roofm,.015,g,rot=(0,q*.70,0))
box(-.52,-.42,-.84,-.74,0,1.25,white,.02,g); box(.42,.52,-.84,-.74,0,1.25,white,.02,g); box(-.52,.52,-.84,-.74,1.22,1.34,white,.02,g); box(-.5,.5,-.88,-.8,1.5,1.82,wood,.03,g)
cu=bpy.data.curves.new('t','FONT'); cu.body='BUDDY'; cu.size=.27; cu.extrude=.015; cu.align_x='CENTER'; o=bpy.data.objects.new('t',cu); o.data.materials.append(white); o.location=(0,-.89,1.57); o.rotation_euler=(math.pi/2,0,0); s.collection.objects.link(o); o.parent=g
# --- dirt pile
g=O['pile']=group('pile',(2.6,1.0,0)); 
for i in range(230): a=R.uniform(0,6.28); q=R.uniform(0,1)**.6; r=R.uniform(.09,.24); ball(1.35*q*math.cos(a),.8*q*math.sin(a),1.25*(1-q)*R.uniform(.5,1),r,soil if i%2 else dark,(1,1,.85),g,n=9)
# --- builder: poses are separate groups
import people as PP; eyeb=mat('eyeb','#1c120c',.1,coat=1)
BEN=PP.Human(clothes=['male_worksuit01','shoes02'],hair='short02',hairColor='#4a2e1c',muscle=.6,african=.1,caucasian=.9); V3=lambda q:(q[0],-q[2],q[1]); steel2=mat('blade','#9aa3ad',.3,metal=.9)
def person(name,pose):
    L=dict(PP.LEGS); face=dict(PP.SMILE); ps=dict(PP.STAND); shovel=None
    if pose in('dig1','dig2'):
        dn=.0 if pose=='dig1' else -.16; A=np.array((-.16,1.16+dn,.30)); B_=np.array((.10,.86+dn*1.4,.46)); shovel=(A,A+(B_-A)*2.75)
        ps=dict(turn={'Spine':((1,0,0),12 if dn==0 else 24),'Spine1':((1,0,0),6),'Neck':((1,0,0),6)},hand=PP.grip(A,B_),foot=dict(Left=((.17,.09,.16),(0,0,1)),Right=((-.16,.09,-.16),(0,0,1))),curl=dict(Left=.95,Right=.95),root=(0,-.05 if dn==0 else -.11,0)); face=dict(mouthPress=.4,browDownLeft=.4,browDownRight=.4)
    elif pose=='push': ps=dict(turn={'Spine':((1,0,0),16),'Neck':((1,0,0),-8)},hand=dict(Left=((.2,1.25,.62),(.8,-.6,0)),Right=((-.2,1.25,.62),(-.8,-.6,0))),foot=dict(Left=((.1,.09,.28),(0,0,1)),Right=((-.1,.13,-.42),(0,0,1))),curl=dict(Left=.05,Right=.05),root=(0,-.06,0)); face=dict(mouthPress=.5,browDownLeft=.3,browDownRight=.3)
    elif pose in('climb','climb2'):
        q=1 if pose=='climb' else -1; f=dict(Left=((.13,.42 if q>0 else .11,.24),(.15,0,1)),Right=((-.13,.11 if q>0 else .42,.24),(-.15,0,1))); ps=dict(hand=dict(Left=((.22,1.62 if q>0 else 1.32,.34),(.8,-.6,-.2)),Right=((-.22,1.32 if q>0 else 1.62,.34),(-.8,-.6,-.2))),foot=f,curl=dict(Left=.9,Right=.9),turn={'Neck':((0,1,0),18*q)})
    elif pose=='cheer': ps=dict(aim=dict(L,LeftArm=(.5,.75,.25),LeftForeArm=(-.1,1,.15),RightArm=(-.16,-1,.02),RightForeArm=(-.08,-1,.2)),curl=dict(Left=1,Right=.4)); face=dict(PP.SMILE,mouthSmile=1,jawOpen=.25)
    elif pose=='shock': ps=dict(aim=dict(L,LeftArm=(.16,-1,.02),LeftForeArm=(.08,-1,.18)),hand=dict(Right=((-.13,1.67,.04),(-1,.1,.2))),curl=dict(Left=.3,Right=.15)); face=dict(jawOpen=.55,eyeWideLeft=.8,eyeWideRight=.8,browInnerUpLeft=.9,browInnerUpRight=.9,browOuterUpLeft=.8,browOuterUpRight=.8)
    g=BEN.build(name,ps,face,1.33)
    if shovel:
        a,b=shovel; rod(V3(a),V3(b),.017,wood,g,n=10); d=Vector(V3(b))-Vector(V3(a)); o=box(-.12,.12,-.012,.012,-.17,.17,steel2,.01,g); o.location=Vector(V3(b))+d.normalized()*.13; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); rod(V3(a+np.array((-.07,.0,.0))),V3(a+np.array((.07,.0,.0))),.016,wood,g,n=10)
    return g
O['man']={k:person(k,k) for k in('stand','dig1','dig2','climb','climb2','cheer','push','shock')}
# --- dog with popcorn, sitting on chair 1
fur=mat('fur','#a8662c',.7,'#d39a55',5,sheen=.3); fur2=mat('fur2','#e9d6b4',.7,'#f7ebd2',5,sheen=.3); fur3=mat('fur3','#6d3d1a',.7,'#8f5528',5,sheen=.3); nose=mat('nose','#15100e',.2,coat=1); tong=mat('tong','#d8586a',.35,sss=.2)
g=O['dog']=group('dog',(.35,1.0,F+.72)); furball(0,.08,.42,.37,fur,(1,.85,1.2),g,3800); furball(0,-.16,.42,.24,fur2,(.95,.8,1.4),g,2000)
hd=O['head']=group('head',(0,-.08,1.12)); hd.parent=g; furball(0,0,0,.33,fur,(1.05,.95,.95),hd,4200,.07); furball(0,-.27,-.1,.16,fur2,(1.15,1.1,.8),hd,1500,.05); ball(0,-.45,-.04,.062,nose,(1.25,.8,.85),hd)
for q in(-1,1): furball(q*.34,.02,-.08,.17,fur3,(.45,.7,1.6),hd,1700,.08,rot=(0,q*-.18,0)); ball(q*.13,-.275,.085,.055,eyeb,par=hd,n=20); ball(q*.118,-.325,.11,.013,mat('spark','#ffffff',.2,emit=2),par=hd,n=8); furball(q*.2,-.32,.1,.12,fur2,(1,1.4,.8),g,900,.05); rod((q*.2,-.12,.6),(q*.2,-.3,.18),.1,fur,g)
ball(0,-.40,-.235,.055,tong,(1,.7,1.5),hd)
O['bucket']=k=group('bk',(1.02,.72,F+.98)); 
for i in range(16):
    a,b=2*math.pi*i/16,2*math.pi*(i+1)/16; new('b',[(.17*math.cos(a),.17*math.sin(a),0),(.17*math.cos(b),.17*math.sin(b),0),(.25*math.cos(b),.25*math.sin(b),.52),(.25*math.cos(a),.25*math.sin(a),.52)],[(0,1,2,3)],red if i%2 else white,par=k)
for i in range(60): a=R.uniform(0,6.28); q=R.uniform(0,.23); ball(q*math.cos(a),q*math.sin(a),.52+R.uniform(0,.16)*(1-q*2),.05,pc,(1,1,.85),k,n=8)
# --- light, sky, camera
O['sun']=sun((math.radians(52),0,math.radians(-28)),4.2,'#fff0d8'); O['front']=area(-3,-16,6,12,12,900,'#dfeaff',(math.radians(70),0,math.radians(-10)))
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0]); O['ramp']=rp; O['bg']=bg
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24
CAMS=dict(wide=((.0,-30,.6),(0,0,-1.7),16.6),room=((.1,-26,-2.6),(.0,.5,-4.2),14.6),top=((-1.6,-24,3.2),(-1.6,0,.9),12.0),seat=((.2,-17,-4.3),(.15,1,-5.35),7.2))
def setcam(n):
    p,t,hh=CAMS[n]; p,t=Vector(p),Vector(t); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cam.angle=2*math.atan(hh/2/(t-p).length)
def night(v):
    O['sun'].data.energy=0 if v else 4.2; O['front'].data.energy=420 if v else 900; O['front'].data.color=(.45,.55,1) if v else (.86,.92,1); e=O['ramp'].color_ramp.elements
    e[0].position=.0; e[1].position=.3; e[0].color=hx('#3a3a6a' if v else '#dff0fb'); e[1].color=hx('#0a1030' if v else '#4a9be0'); O['bg'].inputs[1].default_value=.9 if v else 1.0
    b=O['win'].node_tree.nodes['Principled BSDF'].inputs; b['Emission Color'].default_value=hx('#ffc46a'); b['Emission Strength'].default_value=5 if v else 0
def state(cam='wide',dug=1.,wall=1.,ladder=1.,floor=14,lights=1,screen=1.,movie=-1,ch1=1.,ch2=1.,pop=1.,dh=0.,man=None,dog=0.,head=0.,nite=0,pile=0.):
    """everything one frame needs; the same values always give the same picture"""
    setcam(cam); night(nite); n=int(dug*len(O['chunks'])+.5)
    for i,c in enumerate(O['chunks']): c.hide_render=i<n or wall>.99
    show(O['fill'],dug<1) ; show(O['fill2'],dug<1)
    O['fill'].location.y=(.7+D)/2 if dug<1 else D+.6; O['hole'].hide_render=dug>0; O['patch'].hide_render=dug>0
    show(O['wall'],wall>0); O['wall'].scale=(1,1,max(wall,.02))
    for k in('ladder',): show(O[k],ladder>0); O[k].location.z=(1-ladder)*5
    for i,o in enumerate(O['floor']): o.hide_render=i>=floor
    show(O['lights'],lights>0); O['warm'].data.energy=lights*(170 if not nite else 95); O['fillL'].data.energy=(60 if wall>0 else 25) if not nite else 34
    for k,v in(('screen',screen),('ch1',ch1),('ch2',ch2),('pop',pop)): show(O[k],v>0); O[k].scale=(max(v,.01),)*3
    for i,o in enumerate(O['pics']): o.hide_render=not(screen>0 and movie==i)
    O['idle'].hide_render=not(screen>0 and movie<0); O['scrL'].data.energy=150 if movie>=0 and screen>0 else 0; O['scrL'].data.color=((1,.6,.4),(.45,.75,1),(1,.7,.5))[max(movie,0)]
    O['dh'].location.x=SX+dh; show(O['pile'],pile>0); O['pile'].scale=(max(pile,.01)**.5,1,max(pile,.01))
    for k,o in O['man'].items(): show(o,man is not None and man[0]==k); 
    if man: o=O['man'][man[0]]; o.location=man[1:4]; o.rotation_euler=(0,0,man[4] if len(man)>4 else 0)
    show(O['dog'],dog>0); show(O['bucket'],dog>0); O['dog'].scale=(max(dog,.01),)*3; O['head'].rotation_euler=(0,head,0)
def render(path,w=720,spp=24): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2
    CAMS['face']=((SX+.6,-14,-5.2),(SX+.3,0,-6.0),4.2)
    B0=dict(dug=0.,wall=0.,ladder=0.,floor=0,lights=0,screen=0.,ch1=0.,ch2=0.,pop=0.)
    tests=[dict(B0,cam='top',dh=1.2,man=('push',SX-1.0+1.2,-.1,.02,1.45)),dict(B0,cam='wide',dug=.4,dh=2.4,pile=.4,man=('dig2',-1.4,-.25,-5.4,.75)),dict(cam='room',ch2=0,man=('cheer',SX,.2,F,.3)),dict(cam='wide',nite=1,movie=1,man=('climb',SX,.16,-4.2,math.pi)),dict(cam='seat',nite=1,movie=0,dog=1,man=('shock',SX+1.05,.5,F,.95))]
    CAMS['seat']=((.0,-17,-4.4),(-.35,1,-5.35),7.4)
    for i,q in enumerate(tests): T=time.time(); state(**q); render(f'/tmp/r3/t{i}.jpg',540,8); print(i,round(time.time()-T,1))
