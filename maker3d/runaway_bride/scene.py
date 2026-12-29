"""The runaway bride: church, street, back yard, wedding van, a child's bike, laundry cart, six people. Metres.
Everybody travels towards -y (people and van face -y). Church at x=0, street at x=60, yard at x=-60."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; H2=math.pi/2; SX,YX=60.,-60.
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
grass=mat('grass','#4d8a2c',.9,'#7bb243',3,.6,40); blade=mat('blade','#5b9a30',.7,'#8cc44e',2); path=mat('path','#cdbfa6',.85,'#e2d6c0',2,.3,25); stone=mat('stone','#d9ccb2',.85,'#efe6d3',1.6,.35,12); trim=mat('trim','#f4efe4',.7,'#fffdf6',5,.1); slate=mat('slate','#4a5566',.7,'#66738a',5,.4,20); oak=mat('oak','#7a4424',.45,'#a3643a',4,.2,None,coat=.3,stretch=(7,7,.6)); dark=mat('dark','#17181c',.8); asph=mat('asph','#4c4f55',.85,'#676a70',2,.25,60); line=mat('line','#f3f0e4',.7); kerb=mat('kerb','#b9b7b0',.8,'#d2d0c8',4,.2)
white=mat('white','#f6f5f0',.35,coat=.4); mint=mat('mint','#5cc7b4',.3,coat=.8); chrome=mat('chrome','#dfe4e8',.15,metal=1); steel=mat('steel','#a8aeb6',.35,metal=.8); rub=mat('rub','#141416',.8); glas=mat('glas','#26323c',.06,coat=1); redl=mat('redl','#e0201a',.3,emit=.8); pink=mat('pink','#ff4f9a',.3,coat=.8); pink2=mat('pink2','#ffb3d1',.4); yel=mat('yel','#ffd23c',.4,coat=.4); redp=mat('redp','#d4242a',.5); tin=mat('tin','#c9ccd2',.25,metal=.9)
brick=mat('brick','#9c4a34',.9,'#b9634a',5,.4,14,stretch=(1,1,3)); mort=mat('mort','#c9b8a4',.9); doorm=mat('doorm','#3c6a86',.45,'#4a7d9b',3,.05); dump=mat('dump','#2f7a4a',.5,'#3d9159',2,.2,10); alarm=mat('alarm','#ff1a10',.3,emit=7); alarmo=mat('alarmo','#7a1410',.3,coat=.6)
canv=mat('canv','#2f6fc0',.8,'#3f82d6',5,.2,60); sheet=mat('sheet','#f4f5f8',.85,'#ffffff',3,.25,9,sheen=.3); wick=mat('wick','#b98545',.7,'#dcae6c',18,.6,30); pet=[mat('pet0','#ff5c93',.6,sheen=.3),mat('pet1','#ffd0e0',.6,sheen=.3),mat('pet2','#ffffff',.6,sheen=.3)]; leaf=mat('leaf','#3f7a2c',.7,'#5fa040',6); bark=mat('bark','#5a4130',.9,'#7a5c44',5,.6); ink=mat('ink','#d6205c',.5); inkd=mat('inkd','#1f4a33',.5); board=mat('board','#fbf6e6',.6)
AF=bpy.data.fonts.load(subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True))
def text(t,size,loc,rot,m,par=None,ext=.006):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=AF; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); s.collection.objects.link(o); o.parent=par; return o
FN=(H2,0,0); FB=(H2,0,math.pi)      # text read from -y / from +y
def cyl(p,q,r,m,par=None,n=28):
    p,q=Vector(p),Vector(q); d=(q-p); e=d.to_track_quat('Z','Y').to_matrix(); v=[p+k*d+e@Vector((r*math.cos(a),r*math.sin(a),0)) for k in(0,1) for a in np.linspace(0,2*math.pi,n+1)[:-1]]
    return new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],m,False,par)
def tree(x,y,h,r=1.3):
    rod((x,y,0),(x,y,h),.13,bark,r2=.08)
    for i in range(4): a=R.normal(size=(1500,3)); a/=np.linalg.norm(a,axis=1)[:,None]; c=np.array([x+R.uniform(-.7,.7),y+R.uniform(-.7,.7),h+R.uniform(-.2,1.3)]); ball(*c,r*.72,leaf,n=16); strands(c+a*r*R.uniform(.6,.95,(1500,1)),a,.26,.075,[leaf,blade][i%2],None,.4,1.2,'leaf')
def lawn(x0,x1,y0,y1,n):
    B(x0,x1,y0,y1,-.1,0,grass,0); p=np.stack([R.uniform(x0,x1,n),R.uniform(y0,y1,n),np.zeros(n)],1); strands(p,np.tile([0,0,1.],(n,1)),.09,.012,blade,None,.25,.8,'gr')
def flowers(c,n,r,sq=(1,1,1),sz=.055):
    for i in range(n):
        a=R.normal(size=3); a/=np.linalg.norm(a); p=np.array(c)+a*np.array(sq)*r; ball(*p,sz*R.uniform(.8,1.25),pet[i%3],(1,1,.8),n=10)
        if i%2: ball(*(np.array(c)+R.normal(size=3)*np.array(sq)*r*.6),sz*1.2,leaf,(1,1,.4),n=8)
# ---------- church
with part('church'):
    lawn(-14,-1.3,-22,1,16000); lawn(1.3,14,-22,1,16000); B(-1.3,1.3,-22,0,-.1,.01,path,0)
    B(-5,-1.0,0,1,0,5.2,stone,.02); B(1.0,5,0,1,0,5.2,stone,.02); B(-1,1,0,1,3.0,5.2,stone,.0); new('gab',[(-5.3,0,5.2),(5.3,0,5.2),(0,0,9.2),(-5.3,1,5.2),(5.3,1,5.2),(0,1,9.2)],[(0,1,2),(3,5,4)],stone); [B(-3.45+sd*3.3-(-3.45),-3.45+sd*3.3-(-3.45)+.001,0,0,0,0,stone,0) for sd in()]
    for sd in(-1,1): B(sd*2.75-3.5,sd*2.75+3.5,-.3,1.2,7.15,7.35,slate,.02,rot=(0,sd*math.atan2(4,5.3),0)); B(sd*1.12-.14,sd*1.12+.14,-.12,.1,.3,3.2,trim,.02); B(sd*4.9-.25,sd*4.9+.25,-.2,.2,0,5.2,trim,.02)
    B(-1.3,1.3,-.12,.1,3.0,3.3,trim,.02); B(-1,1,.9,1.0,0,3,mat('nave','#7a4a26',.8,'#a8703c',1.2,emit=.0),0); B(-.45,.45,.85,.9,1.5,2.9,mat('navew','#ffd9a0',.6,emit=1.6),0); B(-1,1,-.1,1,0,.45,path,0)
    [B(-1.7-i*.25,1.7+i*.25,-.5-i*.38,0,0,.45-i*.15,trim,.015) for i in range(3)]
    for sd in(-1,1): g=group('d',(sd*.98,.25,.45)); B(min(0,-sd*.95),max(0,-sd*.95),-.04,.04,0,2.5,oak,.01,g); g.rotation_euler=(0,0,sd*1.9*-1)
    cyl((0,-.06,5.55),(0,.02,5.55),.62,trim); cyl((0,-.09,5.55),(0,.02,5.55),.54,white); [rod((0.46*math.cos(a),-.1,5.55+.46*math.sin(a)),(.5*math.cos(a),-.1,5.55+.5*math.sin(a)),.014,dark,n=6) for a in np.linspace(0,2*math.pi,13)]
    rod((0,-.11,5.55),(-.17,-.11,5.55+.25),.022,dark,n=8); rod((0,-.12,5.55),(-.34,-.12,5.55+.22),.016,dark,n=8)
    for sd in(-1,1):
        B(sd*3.05-.5,sd*3.05+.5,-.03,.05,1.5,3.9,trim,.02); B(sd*3.05-.4,sd*3.05+.4,-.05,0,1.6,3.8,mat('win','#4f7fae',.1,'#c96f8a',4,coat=1),0); [rod((sd*3.05-.4,-.06,z),(sd*3.05+.4,-.06,z),.02,trim,n=6) for z in(2.2,2.8,3.4)]; rod((sd*3.05,-.06,1.6),(sd*3.05,-.06,3.8),.02,trim,n=6)
        for z in np.arange(.5,3.3,.28): flowers((sd*1.18,-.25,z),9,.17)
        for y in(-3.2,-5.6,-8.,-10.4): rod((sd*1.55,y,0),(sd*1.55,y,.75),.03,trim,n=8); flowers((sd*1.55,y,.85),16,.17)
        [tree(sd*x,y,h) for x,y,h in((7.5,-1.5,2.8),(9.5,-7,2.6),(8,4,3.6))]
    for x in np.arange(-1.1,1.2,.24): flowers((x,-.25,3.22+.12*math.cos(x*1.3)),9,.17)
# ---------- street
with part('street'):
    B(SX-3,SX+3,-70,40,-.1,.0,asph,0); [B(SX-.07,SX+.07,y,y+1.6,0,.006,line,0) for y in np.arange(-70,40,3.4)]
    cols=['#f2a48c','#f6d27a','#9ccfd8','#c7b2e0','#a9d49a','#f4c3cf']
    for sd in(-1,1):
        B(min(SX+sd*3,SX+sd*3.2),max(SX+sd*3,SX+sd*3.2),-70,40,-.1,.13,kerb,.02); B(min(SX+sd*3.2,SX+sd*5),max(SX+sd*3.2,SX+sd*5),-70,40,-.1,.11,path,0); B(min(SX+sd*5,SX+sd*20),max(SX+sd*5,SX+sd*20),-70,40,-.1,.1,grass,0)
        for i,y in enumerate(np.arange(-68,36,8.2)):
            c=cols[(i*2+(sd>0)*3)%6]; m=mat('h'+c,c,.8,None,3,.05,30); a,b=sorted((SX+sd*6.6,SX+sd*13)); B(a,b,y,y+6.4,0,4.6,m,.03); f=SX+sd*6.58; new('rf',[(a-.3,y-.3,4.6),(b+.3,y-.3,4.6),(b+.3,y+6.7,4.6),(a-.3,y+6.7,4.6),((a+b)/2,y-.3,7.),((a+b)/2,y+6.7,7.)],[(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4)],slate if i%2 else redp)
            for yy in(1.3,5.1):
                for z in(1.0,3.0): B(f-.04,f+.04,y+yy-.55,y+yy+.55,z,z+1.2,trim,.01); B(f-.06,f+.06,y+yy-.45,y+yy+.45,z+.1,z+1.1,glas,0)
            B(f-.05,f+.05,y+2.7,y+3.7,.1,2.3,[oak,mint,redp][i%3],.01)
            if i%2==0: tree(SX+sd*4.6,y+7.2,2.6,1.1)
# ---------- yard behind the building
with part('yard'):
    B(YX-14,YX+14,-24,0,-.1,0,asph,0)
    B(YX-14,YX-1.05,0,1,0,7,brick,0); B(YX+1.05,YX+14,0,1,0,7,brick,0); B(YX-1.05,YX+1.05,0,1,2.35,7,brick,0); B(YX-1.05,YX+1.05,1.6,1.7,0,2.4,mat('hall','#e8dcae',.7,emit=.6),0)
    for z in np.arange(.17,7,.17): 
        for a,b in(((-14,-1.05),(1.05,14)) if z<2.35 else ((-14,14),)): B(YX+a,YX+b,-.004,0,z,z+.018,mort,0)
    r2=np.random.default_rng(1)
    for z in np.arange(0,5,.17):
        for x in np.arange(-6,6,.42): xx=x+(.21 if int(round(z/.17))%2 else 0); (abs(xx)>1.05 or z>2.35) and B(YX+xx,YX+xx+.018,-.0035,0,z,z+.17,mort,0)
    for sd in(-1,1): B(YX+sd*1.1-.06,YX+sd*1.1+.06,-.06,.05,0,2.42,steel,.01)
    B(YX-1.16,YX+1.16,-.06,.05,2.33,2.45,steel,.01); B(YX-1.6,YX+1.6,-1.3,0,-.02,.03,kerb,.02)
    B(YX-.17,YX+.17,-.08,0,2.72,2.80,steel,.01); 
    for sd in(-1,1): B(YX+sd*2.9-.6,YX+sd*2.9+.6,-.05,.02,3.4,4.9,trim,.02); B(YX+sd*2.9-.5,YX+sd*2.9+.5,-.06,0,3.5,4.8,glas,0)
    B(YX+2.15,YX+3.95,-3.9,-2.8,.12,1.12,dump,.03); B(YX+2.1,YX+4.0,-3.95,-2.75,1.12,1.2,dump,.02); [B(YX+x,YX+x+.06,-3.95,-3.9,.12,1.12,dump,.01) for x in(2.4,2.8,3.2,3.6)]
    B(YX-3.0,YX-1.55,-.09,-.02,1.35,2.25,board,.02); text('SUNNY OAKS',.31,(YX-2.27,-.1,1.97),FN,inkd); text('RETIREMENT HOME',.215,(YX-2.27,-.1,1.62),FN,ink)
    for x in(-9,9): tree(YX+x,-6,3)
with part('bulb'): O['bulb']=ball(YX,-.09,2.88,.13,alarm,(1,1,1.1)); 
with part('bulbo'): ball(YX,-.09,2.88,.13,alarmo,(1,1,1.1))
O['ydoor']=[]
with part('yard'):
    for sd in(-1,1): g=group('yd',(YX+sd*1.03,.0,.02)); B(min(0,-sd*1.02),max(0,-sd*1.02),-.03,.03,0,2.3,doorm,.01,g); B(min(-sd*.3,-sd*.75),max(-sd*.3,-sd*.75),-.035,.035,1.35,1.95,glas,.01,g); B(min(-sd*.1,-sd*.95),max(-sd*.1,-sd*.95),-.09,-.05,1.0,1.06,steel,.01,g); O['ydoor'].append((sd,g))
# ---------- van (rear at y=+2.3, front towards -y)
VAN=O['van']=group('van'); O['vd']=[]
with part('van'):
    for sd in(-1,1):
        a,b=sorted((sd*.96,sd*1.0)); B(a,b,-.9,2.3,.42,1.15,mint,.02,VAN); B(a,b,-.9,2.3,1.15,2.18,white,.02,VAN); B(sd*1.0-.012,sd*1.0+.012,-.9,2.3,1.13,1.17,chrome,.004,VAN)
        for y in(-1.45,1.45): cyl((sd*.74,y,.36),(sd*1.01,y,.36),.36,rub,VAN); cyl((sd*.8,y,.36),(sd*1.03,y,.36),.2,chrome,VAN)
        ball(sd*.68,-2.42,.78,.14,mat('hl','#fff6dd',.2,emit=2),(1,.4,1),VAN); B(sd*.985-.02,sd*.985+.02,-1.75,-1.0,1.3,1.95,glas,.02,VAN)
        g=group('vd',(sd*.98,2.3,.45)); g.parent=VAN; O['vd'].append((sd,g)); a,b=sorted((-sd*.02,-sd*.97)); B(a,b,-.02,.03,0,.72,mint,.015,g); B(a,b,-.02,.03,.72,1.72,white,.015,g); B(a+.14,b-.14,.02,.04,1.02,1.52,glas,.02,g); B(a+(.03 if sd>0 else .86),a+(.09 if sd>0 else .92),.03,.06,.55,.75,chrome,.01,g)
        B(sd*.93-.05,sd*.93+.05,2.3,2.35,.62,.95,redl,.01,VAN)
    B(-1,1,-.9,2.3,2.16,2.24,white,.04,VAN); B(-.98,.98,-2.0,2.3,.38,.46,rub,.01,VAN); B(-.98,.98,-.92,-.86,.46,2.18,dark,.01,VAN); B(-1,1,2.27,2.42,.34,.46,chrome,.03,VAN)
    new('cab',[(q*x,y,z) for y,z,x in((-.9,.4,1),(-.9,2.2,.98),(-1.65,2.12,.95),(-2.1,1.25,.98),(-2.45,1.08,.95),(-2.5,.4,.95)) for q in(-1,1)],[(0,2,4,6,8,10),(1,11,9,7,5,3)]+[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],white,par=VAN); new('ws',[(-.86,-1.70,2.06),(.86,-1.70,2.06),(.9,-2.1,1.32),(-.9,-2.1,1.32)],[(0,1,2,3)],glas,par=VAN)
    B(-.98,.98,-2.55,-2.42,.36,.52,chrome,.03,VAN)
with part('vsign'):
    B(-.9,.9,2.345,2.365,.60,1.10,board,.01,VAN); text('JUST MARRIED',.30,(0,2.37,.85),FB,ink,VAN); O['cans']=[]
    for i in range(5): x=-.6+i*.3; y=2.9+.28*(i%2)+.1*i%.3; rod((x*.6,2.4,.4),(x,y-.07,.07),.006,line,VAN,n=5); O['cans'].append(cyl((x-.05,y,.06),(x+.05,y+.02,.06),.055,tin,VAN,16))
    for x in(-.88,.88): 
        for i in range(14): a=R.normal(size=3)*.09; o=ball(x+a[0],2.40+abs(a[1]),1.20+a[2],.05,pet[i%3],(1,1,.8),VAN,n=10)
# ---------- a child's bike (origin on the ground below the saddle)
BIKE=O['bike']=group('bike'); WR=.20
with part('bike'):
    for y in(-.52,.30):
        P=[(0,y+WR*math.cos(a),WR+.02+WR*math.sin(a)) for a in np.linspace(0,2*math.pi,25)]; [rod(p,q,.026,white if 0 else rub,BIKE,n=8) for p,q in zip(P,P[1:])]; [rod((0,y,WR+.02),P[i],.004,chrome,BIKE,n=5) for i in range(0,24,3)]; ball(0,y,WR+.02,.03,chrome,par=BIKE,n=12)
    for sd in(-1,1): rod((sd*.03,-.52,.22),(sd*.03,-.44,.50),.014,pink,BIKE); rod((sd*.02,.30,.22),(0,.10,.46),.012,pink,BIKE); rod((sd*.02,.30,.22),(0,-.05,.20),.012,pink,BIKE); cyl((sd*.03,.30+.0,.10),(sd*.13,.44,.10),.0001,chrome,BIKE,6)
    rod((0,-.44,.50),(0,-.05,.20),.02,pink,BIKE); rod((0,-.43,.46),(0,.06,.40),.02,pink,BIKE); rod((0,-.05,.20),(0,.12,.58),.018,pink,BIKE); ball(0,.14,.60,.11,pink2,(.8,1.2,.4),BIKE)
    rod((0,-.44,.50),(0,-.38,.74),.016,chrome,BIKE); rod((-.26,-.33,.80),(-.0,-.38,.74),.013,chrome,BIKE); rod((.26,-.33,.80),(0,-.38,.74),.013,chrome,BIKE)
    for sd in(-1,1):
        rod((sd*.20,-.34,.79),(sd*.30,-.30,.81),.02,pink2,BIKE)
        for i in range(9): a=i*.7; rod((sd*.30,-.30,.81),(sd*(.37+.02*math.sin(a)),-.27+.05*math.cos(a),.66+.03*math.sin(a*2)),.005,[pink,yel,mint][i%3],BIKE,n=5)
    B(-.14,.14,-.72,-.52,.52,.70,wick,.02,BIKE); flowers_=[ball(R.uniform(-.1,.1),-.62+R.uniform(-.07,.07),.71,.045,pet[i%3],par=BIKE,n=10) for i in range(8)]
    cyl((-.02,-.05,.20),(.02,-.05,.20),.06,chrome,BIKE,18)
O['crank']=group('crank',(0,-.05,.20)); O['crank'].parent=BIKE
with part('bike'):
    for sd in(-1,1): rod((sd*.04,0,0),(sd*.05,0,sd*.10),.010,chrome,O['crank'],n=8); B(sd*.10-.05,sd*.10+.05,-.04,.04,sd*.10-.012,sd*.10+.012,rub,.005,O['crank'])
# ---------- laundry cart: 1.15 long (y), .8 wide, rim at .86; handle at y=+.72
CART=O['cart']=group('cart'); RIM=.86
with part('cart'):
    v=[(x*q,y*q2,z) for z,q,q2 in((.26,.33,.48),(RIM,.40,.57),(RIM,.37,.54),(.30,.31,.46)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    new('tub',v,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(3) for j in range(4)]+[(12,13,14,15)],canv,par=CART)
    c=[(-.41,-.58),(.41,-.58),(.41,.58),(-.41,.58)]
    for a,b in zip(c,c[1:]+c[:1]): rod((*a,RIM),(*b,RIM),.02,steel,CART); rod((a[0]*.84,a[1]*.84,.24),(b[0]*.84,b[1]*.84,.24),.018,steel,CART); rod((*a,RIM),(a[0]*.84,a[1]*.84,.18),.016,steel,CART); cyl((a[0]*.84-.02,a[1]*.84,.08),(a[0]*.84+.02,a[1]*.84,.08),.08,rub,CART,18)
    for x in(-.36,.36): rod((x,.57,RIM),(x,.74,1.0),.016,steel,CART)
    rod((-.36,.74,1.0),(.36,.74,1.0),.02,redp,CART); text('LAUNDRY',.17,(0,-.565,.62),(H2+.13,0,0),line,CART)
def cloth(n,f,m=sheet,x=(-.47,.47),y=(-.64,.62),k=64,par=CART):
    with part(n):
        X=np.linspace(*x,k); Y=np.linspace(*y,k); v=[(a,b,f(a,b)) for b in Y for a in X]; o=new('cloth',v,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(k-1) for i in range(k-1)],m,True,par); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.008; O[n]=o
def lump(hx_,hy,hz,wob):
    def f(a,b):
        z=.92+.03*math.sin(a*9+b*7+wob)+.02*math.sin(b*17-a*5+wob*2); d=math.hypot(a-hx_,b-hy); th=math.atan2(b-hy,a-hx_); fold=.018*math.sin(9*th+wob*3)*min(1,d*4); z=max(z,hz-1.9*d*d if d<.17 else hz-.055-1.55*(d-.17)+fold); d2=math.hypot((a-hx_*.5)/.40,(b-hy-.02)/.26); z=max(z,hz-.24-.10*d2**2-.5*max(0,d2-.9)+fold)
        e=max(0,max(abs(a)/.435,abs(b)/.605)-1); return max(max(z,.905)-e*2.2,.70)
    return f
for i,q in enumerate(((0,.12,1.42,0),(-.11,.06,1.44,1.3),(.10,.15,1.34,2.4),(.0,.02,1.50,3.3))): cloth(f'lump{i}',lump(*q))
cloth('heap',lambda a,b:max(.70,max(.905,.91+.10*math.exp(-((a/.36)**4+((b-.02)/.42)**4))+.035*math.sin(a*12+b*5)+.03*math.sin(b*15-a*7)+.02*math.sin(a*31+b*23))-2.2*max(0,max(abs(a)/.435,abs(b)/.605)-1)))
for i in range(4):       # the sheet being pulled away: rises and streams to the groom's side (+x)
    u=(i+1)/4; cloth(f'pull{i}',lambda a,b,u=u:1.45+.55*u+.55*u*(a+.2)+.16*math.sin(a*7+u*4)+.08*math.sin(b*9+a*6),x=(-.55+.75*u,.75+.85*u),y=(-.55,.55))
# ---------- people (x = the person's left, y up, z forward)
L=PP.LEGS; TUX='toigo_suit_with_dinner_jacket'; H=PP.Human
GRM=H(gender=1,age=.12,african=1,caucasian=0,muscle=.55,weight=.45,height=.6,skin='young_african_male',hair='short01',hairColor='#2a1c16',eyebrowColor='#120c0a',clothes=[TUX,'shoes04'])
BRD=H(gender=0,age=.10,african=.4,caucasian=.6,muscle=.45,weight=.42,skin='young_caucasian_female2',hair='rehmanpolanski_hair_bun_brown',hairColor='#5a3420',eyes='green',eyebrowColor='#2c1a10',clothes=['gown01','shoes01'],colors={'gown01':'#ffffff'})
BST=H(gender=1,age=.14,asian=1,caucasian=0,muscle=.5,weight=.55,skin='young_asian_male',hair='short04',hairColor='#1c1512',eyebrowColor='#120c0a',clothes=['toigo_male_suit_3','shoes04'])
GMA=H(gender=0,age=.86,african=1,caucasian=0,muscle=.4,weight=.5,height=.3,skin='middleage_african_female',hair='toigo_curled_under_bob',hairColor='#e9e6e2',eyebrowColor='#a8a29c',clothes=['toigo_female_suit_2','shoes01'],skinTint='#e6f2ee')
GRD=H(gender=1,age=.42,muscle=.5,weight=.8,skin='middleage_caucasian_male',hair='short01',hairColor='#5a4a3c',clothes=['male_worksuit01','shoes02'])
tulle=bpy.data.materials.new('tulle'); tulle.use_nodes=True; _b=tulle.node_tree.nodes['Principled BSDF'].inputs; _b['Base Color'].default_value=(1,1,1,1); _b['Alpha'].default_value=.42; _b['Roughness'].default_value=.9
def V3(q): return Vector((q[0],-q[2],q[1]))
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,par=None,veil=None,basket=None):
    with part(n):
        g=Hu.build(n,pose,face); g.location=loc; g.rotation_euler=(0,0,rz); g.parent=par; O[n]=g
        if Hu is BRD:                      # row of small pearls along the neckline
            me=next(c for c in g.children if '_clothes' in c.name and len(c.data.vertices)>1500).data; cnt={}
            for q in me.polygons:
                for a,b in q.edge_keys: cnt[(a,b)]=cnt.get((a,b),0)+1
            nz=V3(Hu.joint('Neck')); pts=[me.vertices[i].co for e_,c in cnt.items() if c==1 for i in e_]; pts=[p for p in pts if (p-nz).length<.17 and p.z>nz.z-.13]
            G=[(math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)) for a in(.01,.8,1.57,2.35,3.13) for b in np.linspace(0,2*math.pi,8,endpoint=False)]; v=[];f=[]
            for p in pts:
                k=len(v); v+=[(p.x+.007*x,p.y+.007*y,p.z+.007*z) for x,y,z in G]; f+=[(k+i*8+j,k+(i+1)*8+j,k+(i+1)*8+(j+1)%8,k+i*8+(j+1)%8) for i in range(4) for j in range(8)]
            if v: new('pearls',v,f,white,True,g)
        if veil is not None:
            h=V3(Hu.joint('Head')); k=26; v=[]
            for i in range(k):
                u=i/(k-1)
                for j in range(k): w=(j/(k-1)-.5)*2; a=w*1.45; r=.115+.10*u; v.append((h.x+(r+.12*u)*math.sin(a)*(1+.25*u),h.y+.02+(r+.0)*math.cos(a)*.95+veil*u**1.2+.02*u*math.sin(w*14),h.z+.165-u*(.80-.30*veil)-.05*w*w+.03*math.sin(u*9)*veil))
            new('veil',v,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(k-1) for j in range(k-1)],tulle,True,g)
            for i in range(9): a=(i/8-.5)*2.3; ball(h.x+.105*math.sin(a),h.y-.045,h.z+.105+.105*math.cos(a),.021,pet[i%3],par=g,n=10)
        if basket: 
            p=V3(Hu.joint(basket+'Hand')) if isinstance(basket,str) else Vector(basket); b=group('bk',(p.x,p.y-.05,p.z-.24)); b.parent=g; cyl((0,0,0),(0,0,.12),.10,wick,b,20); P=[(.10*math.cos(a),0,.12+.13*math.sin(a)) for a in np.linspace(0,math.pi,13)]; [rod(x,y,.009,wick,b,n=6) for x,y in zip(P,P[1:])]; [ball(R.uniform(-.075,.075),R.uniform(-.075,.075),.125+R.uniform(0,.02),.03,pet[i%3],(1,1,.5),b,n=8) for i in range(22)]
    return g
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.8,eyeWideRight=.8,mouthFrown=.3); shock=dict(fear,browOuterUpLeft=.8,browOuterUpRight=.8,eyeWideLeft=1,eyeWideRight=1,mouthFrown=0)
grin=dict(mouthSmile=.9,browOuterUpLeft=.4,browOuterUpRight=.4,eyeSquintLeft=.3,eyeSquintRight=.3); effort=dict(browDownLeft=.8,browDownRight=.8,mouthStretch=.5,jawOpen=.16,mouthUpperUp=.5,eyeWideLeft=.3,eyeWideRight=.3)
def run(ph,lean=10,arms=1,long=0,**k):
    """ph: 0 left leg in front, 1 passing, 2 right leg in front, 3 passing"""
    q=.62 if long else 1.; f=((.05,-.75,.70*q),(.02,-.95,-.25)); b=((.05,-1,-.38*q),(.02,-.62*(1+.5*long),-.85*q)); m1=((.05,-1,.08),(.02,-1,-.08)); m2=((.05,-.9,.42*q),(.02,-.55,-.85*q)); l,r=((f,b),(m1,m2),(b,f),(m2,m1))[ph]; mir=lambda v:(-v[0],v[1],v[2])
    sw=(1,0,-1,0)[ph]; A=dict(LeftUpLeg=l[0],LeftLeg=l[1],RightUpLeg=mir(r[0]),RightLeg=mir(r[1]))
    if arms: A.update(LeftArm=(.28,-1,-.75*sw),LeftForeArm=(.05,-.1+.25*(sw<0),1),RightArm=(-.28,-1,.75*sw),RightForeArm=(-.05,-.1+.25*(sw>0),1))
    d=dict(aim=A,turn={'Spine':((1,0,0),lean),'Neck':((1,0,0),-lean*.5),'Spine1':((0,1,0),-9*sw)},curl=dict(Left=.8,Right=.8),root=(0,-.03 if ph%2==0 else .02,0)); d.update(k); return d
for i in range(4):
    man(f'bR{i}',BRD,run(i,8,long=1),dict(shock,jawOpen=.25,mouthSmile=.3),veil=.75,basket='Right'); man(f'mR{i}',BST,run((i+2)%4,10),dict(fear,jawOpen=.3))
HH=dict(Left=((.19,1.74,.02),(1,.0,.25)),Right=((-.19,1.74,.02),(-1,.0,.25))); HA=dict(L,LeftHand=(-.55,.9,.0),RightHand=(.55,.9,.0))
# groom at the church door
man('gStop',GRM,dict(aim=dict(L,LeftArm=(.35,-.12,1),LeftForeArm=(.1,.12,1),RightArm=(-.6,.75,.35),RightForeArm=(-.15,1,.3)),curl=dict(Left=.05,Right=.05),turn={'Spine':((1,0,0),6)}),dict(shock,jawOpen=.55))
man('gFace',GRM,dict(hand=HH,aim=HA,curl=dict(Left=.35,Right=.35)),dict(shock,jawOpen=.6))
# groom on the bike
def ride(a,lean=30):
    y,z=.10*math.cos(a),.10*math.sin(a); return dict(root=(0,-.29,-.10),turn={'Spine':((1,0,0),lean),'Neck':((1,0,0),-14),'Head':((1,0,0),-8)},hand=dict(Left=((.25,.86,.31),(1,.2,-.4)),Right=((-.25,.86,.31),(-1,.2,-.4))),foot=dict(Left=((.11,.29+y,.02+z),(.75,.5,1)),Right=((-.11,.29-y,.02-z),(-.75,.5,1))),curl=dict(Left=.9,Right=.9))
for i in range(4): man(f'gB{i}',GRM,ride(i*H2),dict(effort,jawOpen=(.12,.3)[i%2]),(0,.0,0),0,BIKE)
# yard
man('gHide',GRM,dict(root=(0,-.30,0),foot=dict(Left=((.14,.09,.12),(.3,.2,1)),Right=((-.14,.09,-.15),(-.3,.2,1))),hand=dict(Left=((.20,1.24,.34),(1,-.5,-.2)),Right=((-.20,1.24,.34),(-1,-.5,-.2))),aim={'LeftHand':(0,-.1,1),'RightHand':(0,-.1,1)},curl=dict(Left=.4,Right=.4),turn={'Neck':((0,1,0),-12)}),dict(fear,browDownLeft=.3,browDownRight=.3,mouthPress=.3),(YX+2.75,-2.36,0),0)
HND=dict(Left=((.24,1.03,.40),(.8,-.6,-.2)),Right=((-.24,1.03,.40),(-.8,-.6,-.2)))
for i in range(4):
    hp=lambda x:dict(Left=((x+.10,1.03,.40),(.8,-.6,-.2)),Right=((x-.10,1.03,.40),(-.8,-.6,-.2)))
    man(f'bP{i}',BRD,run(i,16,0,1,hand=hp(-.12)),dict(shock,jawOpen=.3),(-.30,1.16,0),0,CART,veil=.7); man(f'mP{i}',BST,run((i+2)%4,18,0,hand=hp(.12)),dict(fear,jawOpen=.35),(.30,1.16,0),0,CART)
for n,j,e in(('a',.42,.3),('b',.18,0),('c',.05,0)): man('bS'+n,BRD,dict(aim=dict(L),hand=dict(Left=((.0,1.03,.42),(.8,-.6,-.2)),Right=((-.22,1.38,.44),(-.9,-.6,0))),turn={'Spine':((1,0,0),12),'Neck':((1,0,0),-4)},curl=dict(Left=.8,Right=.1)),dict(fear,browDownLeft=.35,browDownRight=.35,jawOpen=j,mouthStretch=.3*(j>.1),mouthFrown=.2),(-.30,1.16,0),0,CART,veil=.12)
man('mS',BST,dict(aim=dict(L),hand=dict(Left=((.06,1.03,.42),(.8,-.6,-.2)),Right=((-.16,1.03,.42),(-.8,-.6,-.2))),turn={'Spine':((1,0,0),10),'Neck':((0,1,0),28)},curl=dict(Left=.8,Right=.8)),dict(fear,jawOpen=.12),(.34,1.16,0),0,CART)
for n in('bJ','mJ'): bride=n=='bJ'; man(n,BRD if bride else BST,dict(aim=dict(L),hand=dict(Left=((.18,1.03,.42),(.8,-.6,-.2)),Right=((-.18,1.03,.42),(-.8,-.6,-.2))),turn={'Neck':((0,1,0),-14 if bride else 10)},curl=dict(Left=.8,Right=.8)),dict(grin,mouthSmile=1,jawOpen=.15),(-.42 if bride else .42,1.18,0),0,CART,veil=.12 if bride else None)
for i in range(4): man(f'guR{i}',GRD,run(i,12,arms=0,hand=dict(Right=((-.42,1.9,.35),(-1,-.2,.2)),Left=((.30,1.1,.35),(.6,-1,-.4)))),dict(browDownLeft=1,browDownRight=1,jawOpen=(.5,.3)[i%2],mouthStretch=.4))
GP=(.90,-.02,0)
def gm(h,cl,tr=0): return dict(aim=dict(L),hand=h,turn={'Spine':((1,0,0),16),'Neck':((1,0,0),4),'Head':((0,1,0),tr)},curl=dict(Left=cl,Right=cl))
man('gG',GRM,gm(dict(Left=((.16,1.14,.62),(.9,-.4,0)),Right=((-.16,1.18,.62),(-.9,-.4,0))),.5),dict(fear,mouthPress=.5),GP,-H2,CART); man('gU',GRM,gm(dict(Left=((.25,1.75,.20),(.9,-.4,0)),Right=((-.2,1.80,.25),(-.9,-.4,0))),.9),dict(effort),GP,-H2,CART)
for n,j in(('a',.62),('b',.32),('c',.15)): man('gX'+n,GRM,dict(aim=HA,hand=HH,curl=dict(Left=.35,Right=.35),turn={'Neck':((0,1,0),22),'Spine':((1,0,0),4)}),dict(shock,jawOpen=j),GP,-H2,CART)
# grandma: sits in the cart, hips at .52
SIT=dict(root=(0,-.20,0),foot=dict(Left=((.12,.42,.44),(.1,.6,1)),Right=((-.12,.42,.44),(-.1,.6,1))))
GRN=dict(mouthSmile=.85,mouthDimple=.4,browInnerUpLeft=.6,browInnerUpRight=.6,browOuterUpLeft=.7,browOuterUpRight=.7,eyeWideLeft=.35,eyeWideRight=.35)
def glasses(n):
    ey=[GMA.skin(GMA.P[[k]],GMA.wb[[k]])[0] for k in EYES]; a,b=[V3(q) for q in ey]; c=(a+b)/2; X=(a-b).normalized(); hd=V3(GMA.Rw[PP.BI['Head']]@np.array((0,0,1.))); Y=(hd-X*hd.dot(X)).normalized(); Z=Y.cross(X); Z=Z if Z.z>0 else -Z; w=(a-b).length
    with part(n):
        g=O[n]; 
        for sd in(-1,1):
            P=[]
            for k in np.linspace(0,2*math.pi,29): P.append(c+X*(sd*w*.5+.00185*16*math.sin(k)**3)+Z*(.0019*(13*math.cos(k)-5*math.cos(2*k)-2*math.cos(3*k)-math.cos(4*k))-.002)+Y*.030)
            [rod(p,q,.0042,pink,g,n=8) for p,q in zip(P,P[1:])]; rod(c+X*sd*(w*.5+.028)+Y*.028+Z*.012,c+X*sd*(w*.5+.045)-Y*.07+Z*.012,.004,pink,g,n=8)
        rod(c-X*(w*.5-.028)+Y*.031+Z*.010,c+X*(w*.5-.028)+Y*.031+Z*.010,.004,pink,g,n=8)
def _eye(sd):      # skin point nearest to the middle of the eyeball, seen from the front
    d=next(p for p in GMA.px if p[0]=='eyes'); m=d[1]; q=d[3]; r_=q['_REFS'].astype(int); w_=q['_REFW']; V=(GMA.P[r_]*w_[...,None]).sum(1); c=V[V[:,0]*sd>0].mean(0); D_=((GMA.P-c)**2*np.array((1,1,.0))).sum(1)+(GMA.P[:,2]<c[2])*9; return int(D_.argmin())
EYES=[_eye(1),_eye(-1)]
def gma(n,j,h,t=0,f=None,cl=.5,bk=None): man(n,GMA,dict(SIT,hand=h,turn={'Neck':((0,1,0),t),'Head':((0,0,1),4)},curl=dict(Left=.8,Right=cl)),dict(f or GRN,jawOpen=j),(0,.12,0),0,CART,basket=bk); glasses(n)
HT=dict(Left=((.36,1.16,.26),(.9,-.5,-.2)),Right=((-.26,1.10,.30),(-.9,-.5,-.2)))
HB=dict(Left=((.23,1.22,.30),(.9,-.5,-.2)),Right=((-.26,1.10,.30),(-.9,-.5,-.2)))
for n,j in(('a',.34),('b',.16),('c',.03)): gma('oT'+n,j,HT,16,bk='Left'); gma('oF'+n,j,HB,0,bk='Left')
UPA=dict(Left=((.23,1.24,.30),(.9,-.5,-.2)),Right=((-.36,1.86,.12),(-1,.2,-.2)))
for n,j in(('a',.42),('b',.20)): gma('oU'+n,j,UPA,0,dict(GRN),.05,'Left')
man('gW0',GRM,run(0,2,0,hand=None) if 0 else dict(aim=dict(L,RightArm=(-.2,-1,.1),RightForeArm=(-.1,-1,.3),LeftArm=(.3,.8,.15),LeftForeArm=(-.05,1,.1))),dict(grin,mouthSmile=1,jawOpen=.3),(-.80,.62,0),.12,CART); man('bW0',BRD,dict(PP.STAND),dict(grin,mouthSmile=1,jawOpen=.25),(.80,.62,0),-.12,CART,veil=.3)
O['petal']=[]
with part('petals'):
    r3=np.random.default_rng(8)
    for i in range(170): o=ball(0,0,0,.034,pet[i%3],(1,.75,.18),n=8); O['petal'].append((o,r3.uniform(-1,1,3),r3.uniform(.7,1.3),r3.uniform(0,6.28,3)))
def petals(p,org):      # p: seconds after the throw
    for o,d,sp,a in O['petal']:
        v=Vector((d[0]*1.5+.0,-1.5-1.3*abs(d[1]),2.3+1.0*d[2]))*sp; k=min(p,1.6); q=Vector(org)+v*k*(1-.22*k)+Vector((0,0,-1.6*k*k)); q.z=max(q.z,.02); o.location=q; o.rotation_euler=(a[0]+p*4*d[0],a[1]+p*5*d[1],a[2])
# ---------- light, sky, camera
O['sun']=sun((math.radians(48),0,math.radians(-32)),3.6,'#fff1d6',.02); O['fill']=area(0,0,0,1.6,1.6,0,'#fff2e2'); O['red']=area(YX,-.7,2.9,.4,.4,0,'#ff2015',(math.radians(-60),0,0))
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#dff0fb'); e[1].position=.45; e[1].color=(.10,.34,.78,1); bg.inputs[1].default_value=.95
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.15; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=300
def at(o,p,t): o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=(),van=None,vopen=0.,bike=None,crank=0,cart=None,pos={},door=0.,red=0,pt=None,fill=None,f=0):
    """parts: sets shown; cam_: (position, target, vertical angle); van/bike/cart: ground position; pos: {person:(x,y,z,rz)}; door: 0..1; pt: (seconds, origin) petals"""
    p,t,a=cam_; at(co,p,t); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length
    vis=set()
    for n in list(parts)+list(who): vis|=set(SETS[n])
    if 'yard' in parts: vis|=set(SETS['bulb' if red else 'bulbo'])
    if pt: vis|=set(SETS['petals']); petals(*pt)
    for o in ALL: o.hide_render=o not in vis
    if van: VAN.location=van
    if bike: BIKE.location=bike[:3]; BIKE.rotation_euler=(0,0,bike[3] if len(bike)>3 else 0)
    if cart: CART.location=cart[:3]
    O['crank'].rotation_euler=(-crank,0,0)
    for n,q in pos.items(): O[n].location=q[:3]; O[n].rotation_euler=(0,0,q[3] if len(q)>3 else 0)
    for sd,g in O['vd']: g.rotation_euler=(0,0,sd*2.2*vopen)
    for sd,g in O['ydoor']: g.rotation_euler=(0,0,sd*1.75*door)
    O['red'].data.energy=60*red
    if fill: at(O['fill'],*fill[:2]); O['fill'].data.energy=fill[2]
    else: O['fill'].data.energy=0
    O['sun'].rotation_euler=(math.radians(48),0,math.radians(-32))
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2
