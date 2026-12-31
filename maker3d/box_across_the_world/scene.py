"""The man who mailed himself home (true story, 1964). Sets: tarmac x=0, London garage 200, cargo hold 240, warehouse 280, road 400, kitchen 160, office 320, inserts 360, sky y=2000. Metres. People face -y, their left is +x."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
from PIL import Image,ImageDraw,ImageFont
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; TA,KI,LO,HO,WA,OF,IN,RO=0.,160.,200.,240.,280.,320.,360.,500.; rg=np.random.default_rng(4)
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
def cyl(p,q,r,m,par=None,n=28,r2=None,sm=True):
    p,q=Vector(p),Vector(q); d=(q-p); e=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2
    v=[p+k*d+e@Vector((w*math.cos(a),w*math.sin(a),0)) for k,w in((0,r),(1,r2)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]
    return new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],m,False,par)
def fnt(n,sz): return ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}',n],text=True),sz)
def imgmat(name,im,rough=.8):
    im=im.convert('RGB'); a=np.ones((im.height,im.width,4),np.float32); a[...,:3]=np.array(im)[::-1]/255.; b=bpy.data.images.new(name,im.width,im.height); b.pixels.foreach_set(a.ravel()); b.pack()
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=b; p=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; return m
steel=mat('steel','#c3ccc8',.45,'#b4beba',3,.05); steelg=mat('steelg','#5f7f74',.5,'#567469',3,.05); trim=mat('trim','#8f9a97',.4); lino=mat('lino','#6a3b32',.55,'#75443a',5,.05); grey=mat('grey','#7d8a94',.5,'#73808a',1.4,.08); greyd=mat('greyd','#4c565e',.6,'#444d55',2,.1); dark=mat('dark','#14161a',.6); metal=mat('metal','#d5d8dc',.2,metal=1); brass=mat('brass','#c79a45',.3,metal=1); gold=mat('gold','#e0b040',.3,metal=1); white=mat('white','#f3f3ef',.6); wool=mat('wool','#51606f',.95,'#5a6a7a',30,.3); red=mat('red','#ff2412',.4,emit=5); redm=mat('redm','#b9272a',.45); drape=mat('drape','#4f9484',.9,'#478a7b',5,.35,30); wood=mat('wood','#7a4d2c',.5,'#5f3a20',4,.12,None,stretch=(1,1,9)); woodh=mat('woodh','#8a5a34',.4,'#6c4325',3,.1,None,stretch=(1,9,1)); lampm=mat('lampm','#fff4d8',.4,emit=9); warm=mat('warm','#ffd9a0',.5,emit=5); gowm=None; sky_=mat('skyw','#bfe0ff',.4,emit=2.2); sea_p=mat('seap','#7fb4d8',.3,emit=1.3); bra=mat('rail','#c9ced2',.4); rope=mat('rope','#cdb58a',.9); paper=mat('paper','#ece4cd',.8); green=mat('green','#59e07a',.4,emit=2); glassm=mat('glassm','#dfe9ee',.05,trans=.9); beer=mat('beer','#c9822a',.1,coat=1); wallk=mat('wallk','#e6d59a',.8,'#dfcd8f',3,.04); tile=mat('tile','#5f9a8c',.5); fridge=mat('fridge','#f2eee2',.3,coat=.7); red2=mat('red2','#c33d34',.8); panel=mat('panel','#8b5e3b',.45,'#6e4628',3,.1,None,stretch=(9,1,1)); tooth=mat('tooth','#fbf3dc',.3,coat=.6); leather=mat('leather','#7c3a28',.45,'#6c3020',8,.1)
steel=mat('steel','#8f9ba1',.5,'#87949a',3,.05); trim=mat('trim','#aab3b2',.4); grey=mat('grey','#7d8a94',.5); greyd=mat('greyd','#4c565e',.6,'#444d55',2,.1); dark=mat('dark','#14161a',.6); metal=mat('metal','#d5d8dc',.25,metal=1); brass=mat('brass','#c79a45',.3,metal=1); gold=mat('gold','#e0b040',.3,metal=1); white=mat('white','#f3f3ef',.6); redm=mat('redm','#b9272a',.45); wool=mat('wool','#51606f',.95,'#5a6a7a',30,.3); wood=mat('wood','#7a4d2c',.5,'#5f3a20',4,.12,None,stretch=(1,1,9)); lampm=mat('lampm','#fff4d8',.4,emit=9); warm=mat('warm','#ffd9a0',.5,emit=5); sky_=mat('skyw','#bfe0ff',.4,emit=2.2); rope=mat('rope','#b59f74',.9); paper=mat('paper','#ece4cd',.8); beer=mat('beer','#6b3a12',.1,coat=1); wallk=mat('wallk','#cfe0d2',.8,'#c5d8c9',3,.04); tile=mat('tile','#d98a3a',.5); fridge=mat('fridge','#f2eee2',.3,coat=.7); red2=mat('red2','#e0b23a',.8); leather=mat('leather','#7c4a28',.45,'#6c3820',8,.1); green=mat('green','#3f7a4a',.7)
PW='#c49a63'; plank=mat('plank',PW,.75,'#a87b48',3,.25,30,stretch=(1,6,6)); plankd=mat('plankd','#a0733f',.8,'#8a6032',3,.25,30,stretch=(1,6,6)); conc=mat('conc','#8d8c86',.85,'#7c7b76',.6,.15,8); teal=mat('teal','#0f7f86',.35,coat=.6); wht=mat('planew','#eef0ee',.3,coat=.6); alu=mat('alu','#b9bec2',.3,metal=.8); brick=mat('brick','#7d4b3a',.9,'#6b3f31',5,.3,20); canv=mat('canv','#4f5a3c',.95,'#465034',12,.3); strap=mat('strap','#23262b',.7)
def room(cx,w,y0,y1,h,wl,lo,fl,ce):
    B(cx-w,cx+w,y0,y1,-.1,0,fl,0); B(cx-w,cx+w,y1,y1+.1,0,h,wl,0); B(cx-w-.1,cx-w,y0,y1,0,h,wl,0); B(cx+w,cx+w+.1,y0,y1,0,h,wl,0); B(cx-w,cx+w,y0,y1,h,h+.1,ce,0); B(cx-w-.1,cx+w+.1,y0-.1,y0,0,h,wl,0)
    if lo: B(cx-w,cx+w,y1-.02,y1,0,1.05,lo,0); B(cx-w,cx-w+.02,y0,y1,0,1.05,lo,0); B(cx+w-.02,cx+w,y0,y1,0,1.05,lo,0); B(cx-w,cx+w,y1-.03,y1,1.05,1.09,trim,0)
# ---------- the crate: origin in the middle of its floor; x +-.79, y +-.42, z 0..1.0
CR=O['cr']=group('cr'); CL=O['crl']=group('crl',(0,0,.97)); CL.parent=CR; X,Y,Z=.79,.42,.97
def planks(u0,u1,n,f): 
    w=(u1-u0)/n; [f(u0+i*w+.004,u0+(i+1)*w-.004) for i in range(n)]
with part('crb'):
    planks(0,Z,6,lambda a,b:B(-X,X,Y-.03,Y,a,b,plank,.006,CR)); B(-X,X,-Y,Y,-.03,.0,plankd,.004,CR)
    for sd in(-1,1): planks(0,Z,6,lambda a,b:B(min(sd*X,sd*(X-.03)),max(sd*X,sd*(X-.03)),-Y,Y,a,b,plank,.006,CR)); [B(min(sd*X,sd*(X+.03)),max(sd*X,sd*(X+.03)),y0,y0+.08,-.03,Z,plankd,.006,CR) for y0 in(-Y,Y-.08)]
    [B(-X,X,-Y+.0,-Y+.10,z,z+.03,plankd,.004,CR) for z in(-.06,)]
def front():
    W,H=1580,1000; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); r=np.random.default_rng(2)
    for i in range(6):
        c=[int(v*(.90+.16*r.random())) for v in(200,155,99)]; y=i*H//6; d.rectangle((0,y,W,y+H//6),fill=tuple(c))
        for _ in range(60): yy=y+int(r.integers(4,H//6-4)); x0=int(r.integers(0,W)); k=.80+.12*r.random(); d.line((x0,yy,x0+int(r.integers(80,700)),yy+int(r.integers(-4,5))),fill=tuple(int(v*k) for v in c),width=2)
        d.line((0,y,W,y),fill=(60,38,20),width=7)
    k=(35,28,24); R_=(170,30,22)
    d.text((620,300),'PAINT',fill=R_,font=fnt('Anton',400),anchor='mm'); d.text((620,640),'TO: AUSTRALIA',fill=k,font=fnt('Anton',165),anchor='mm'); d.text((620,840),'PAY ON ARRIVAL',fill=k,font=fnt('Anton',120),anchor='mm')
    for x in(1290,): d.polygon([(x,130),(x-120,310),(x-45,310),(x-45,560),(x+45,560),(x+45,310),(x+120,310)],fill=k)
    d.text((1290,650),'THIS',fill=k,font=fnt('Anton',120),anchor='mm'); d.text((1290,780),'SIDE',fill=k,font=fnt('Anton',120),anchor='mm'); d.text((1290,905),'UP',fill=k,font=fnt('Anton',120),anchor='mm'); return imgmat('front',im,.75)
with part('crf'):
    B(-X,X,-Y,-Y+.03,0,Z,plank,.004,CR); screen(-X,X,-Y-.004,0,Z,front(),CR)
    for sd in(-1,1): a,b=sorted((sd*X,sd*(X-.075))); B(a,b,-Y-.028,-Y-.002,-.03,Z,plankd,.006,CR); [ball(sd*(X-.037),-Y-.03,z,.011,metal,(1,.5,1),CR,n=10) for z in(.08,.3,.67,.9)]
with part('crl'):
    planks(-Y,Y,4,lambda a,b:B(-X-.02,X+.02,a,b,0,.03,plank,.006,CL)); [B(x,x+.09,-Y,Y,.03,.055,plankd,.006,CL) for x in(-.6,.5)]
    for x in(-.25,.25): rod((x,-.10,.05),(x,.10,.05),.012,rope,CL)
with part('crin'):  # blanket, pillow, bottle and tins inside
    B(-.70,.70,-.33,.33,0,.03,wool,.015,CR,seg=3); B(-.755,-.67,-.2,.2,.30,.62,white,.04,CR,seg=4); cyl((.62,.27,.02),(.62,.27,.25),.045,mat('btl','#a8c8d0',.15,coat=1),CR,20); cyl((.62,.27,.25),(.62,.27,.29),.018,white,CR,14)
    [cyl((.45+.1*i,.30,.02),(.45+.1*i,.30,.14),.042,metal,CR,18) for i in range(1)]; [cyl((.45,.30,.04),(.45,.30,.12),.0435,redm,CR,18)]
CN=O['can']=group('can')
with part('can'): cyl((0,0,0),(0,0,.15),.055,metal,CN,30); cyl((0,0,.03),(0,0,.12),.0565,teal,CN,30); cyl((0,0,.15),(0,0,.152),.045,dark,CN,24); [rod((.055*math.cos(a),.0,.15),(.055*math.cos(a),0,.15),.004,metal,CN) for a in(0,)]
# ---------- the aeroplane: nose at -y, middle at the origin, made-up colours, no company name
PL=O['pl']=group('pl')
with part('pl'):
    ys=np.array([-20,-19.7,-19,-17.8,-16,-13.5,10,14,18,21,22]); rr=np.array([.02,.45,.95,1.4,1.75,1.9,1.9,1.6,1.05,.5,.2]); cz=np.array([-.45,-.42,-.3,-.18,-.06,0,0,.2,.6,.95,1.1]); n=48; A=np.linspace(0,2*math.pi,n+1)[:-1]; Vv=[]
    for y,r,c in zip(ys,rr,cz): Vv+=[(r*math.cos(a),y,c+r*math.sin(a)) for a in A]
    k=len(ys)
    top=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]; up=lambda f:(f[0]%n)
    new('fus',Vv,[f for f in top if -3<=((up(f)+12)%n-12)<27],wht,True,PL); new('fub',Vv,[f for f in top if not -3<=((up(f)+12)%n-12)<27],alu,True,PL)
    Vs=[(1.008*r*math.cos(a),y,c+1.008*r*math.sin(a)) for y,r,c in zip(ys,rr,cz) for a in A]; new('str',Vs,[f for f in top if up(f) in(46,47,22,23,24,25) and up(f) not in(24,25)],teal,True,PL)
    for sd in(-1,1):
        for y in np.arange(-12.5,12.6,.95): ball(sd*1.87,y,.42,.2,dark,(.12,.75,1.05),PL,n=12)
        new('wing',[(sd*1.2,-4,-.9),(sd*1.2,4.2,-.9),(sd*19,11.5,.5),(sd*19,9.4,.5),(sd*1.2,-4,-.45),(sd*1.2,4.2,-.65),(sd*19,11.5,.62),(sd*19,9.4,.62)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],alu,False,PL)
        for x,y in((6.5,-.5),(12,4)): cyl((sd*x,y-1.2,-1.0),(sd*x,y+2.6,-.95),.62,wht,PL,26,.40); cyl((sd*x,y-1.22,-1.0),(sd*x,y-1.19,-1.0),.52,dark,PL,26); B(sd*x-.09,sd*x+.09,y,y+2.4,-.6,.0,alu,.02,PL)
        new('tp',[(sd*.3,17.5,.9),(sd*.3,20.5,1.0),(sd*6,22.3,1.4),(sd*6,21,1.4),(sd*.3,17.5,1.1),(sd*.3,20.5,1.1),(sd*6,22.3,1.48),(sd*6,21,1.48)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],alu,False,PL)
    new('fin',[(-.14,15.5,1.7),(-.14,20.8,1.4),(-.1,23.2,7.4),(-.1,21,7.4),(.14,15.5,1.7),(.14,20.8,1.4),(.1,23.2,7.4),(.1,21,7.4)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],teal,False,PL)
    new('cock',[(1.02*x,y,z) for x,y,z in((-.8,-18.35,.62),(.8,-18.35,.62),(1.02,-17.4,1.12),(-1.02,-17.4,1.12))],[(0,1,2,3)],dark,False,PL); [new('cock',[(sd*x,y,z) for x,y,z in((.86,-18.35,.60),(1.33,-17.3,.60),(1.10,-17.2,1.10))],[(0,1,2)],dark,False,PL) for sd in(-1,1)]
    # cargo door, open and dark, on the side that faces the camera when parked (rz=-90deg -> +x side faces -y)
    B(1.70,1.93,-9.6,-6.9,-1.05,.05,dark,.06,PL); [B(1.80,1.97,a,b,c,d,trim,.02,PL) for a,b,c,d in((-9.7,-9.55,-1.1,.12),(-6.95,-6.8,-1.1,.12),(-9.7,-6.8,.02,.12))]
with part('gear'):
    for x,y in((0,-15),(-2.6,2),(2.6,2)):
        rod((x,y,-1.2),(x,y,-3.2),.12,metal,PL); [cyl((x+q-.12,y,-3.35),(x+q+.12,y,-3.35),.5,dark,PL,26) for q in(-.22,.22)]
PARK=(9,13.5,3.85,-math.pi/2)
# ---------- tarmac, loader, background
with part('ta'):
    B(-300,300,-60,400,-.2,0,conc,0); [B(-60+i*6,-59.92+i*6,-20,60,0,.004,greyd,0) for i in range(22)]; [B(-80,80,-9+i*6,-8.92+i*6,0,.004,greyd,0) for i in range(8)]; B(-90,90,6.2,6.45,0,.006,mat('yel','#d8b02c',.7),0)
def belt(): # rises from (y=.6,z=.55) to the cargo door
    pass
BA,BB=Vector((-1.7,3.0,.55)),Vector((.75,11.3,2.80))
with part('belt'):
    d=(BB-BA); sx=Vector((d.y,-d.x,0)).normalized()
    for w,m,h in((.55,strap,0),(.70,redm,-.10)): V=[p+sx*q*w+Vector((0,0,h+e)) for p in(BA,BB) for q in(-1,1) for e in(-.05,.05)]; new('bt',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    [rod(BA+d*f+sx*q*.5+Vector((0,0,-.12)),(BA+d*g+sx*q*.6)*1.0-Vector((0,0,(BA+d*g).z)),.05,greyd) for q in(-1,1) for f,g in((.15,.15),(.75,.45),(.45,.55))]; [cyl(BA+d*g+sx*(q*.6-.1)-Vector((0,0,(BA+d*g).z-.3)),BA+d*g+sx*(q*.6+.1)-Vector((0,0,(BA+d*g).z-.3)),.3,dark) for q in(-1,1) for g in(.15,.5)]
with part('palms'):
    lf=mat('leaf','#4d6b2a',.7,'#5f7a30',4); tr=mat('trunk','#8a6d4a',.9)
    for x,y,h in((-9,46,9),(-4.5,52,11),(5,48,10),(11,55,12),(-15,58,12)):
        rod((x,y,0),(x+.8,y,h),.22,tr,r2=.14)
        for a in np.linspace(0,2*math.pi,12)[:-1]:
            P=[Vector((x+.8+math.cos(a)*t*3.4,y+math.sin(a)*t*3.4,h+1.5*t-3.0*t*t)) for t in np.linspace(0,1,7)]; q=Vector((-math.sin(a),math.cos(a),0)); w=[.05,.35,.42,.40,.32,.2,.03]; new('lf',[p+q*k*v for p,v in zip(P,w) for k in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(6)],lf)
    B(-40,-16,60,70,0,7,mat('bld','#e8d9b8',.8),.1); [B(-39+i*3,-37+i*3,59.9,60.1,3.6,5.6,dark,.02) for i in range(7)]; B(15,45,62,72,0,8,mat('bld2','#dcc79c',.8),.1)
# ---------- cargo hold: long tube along y, door opening towards +y
hold=mat('hold','#7d8b86',.55,'#74827d',3,.05)
with part('ho'):
    A=np.linspace(-.35,math.pi+.35,25); V=[(HO+2.05*math.cos(a),y,1.05+1.35*math.sin(a)) for y in(-4,5.2) for a in A]; new('tube',V,[(j,j+1,26+j,25+j) for j in range(24)],hold,True); B(HO-2.1,HO+2.1,-4,5.2,-.1,0,greyd,0)
    for y in np.arange(-3.6,5.3,.8): [rod((HO+2.0*math.cos(a),y,1.05+1.30*math.sin(a)),(HO+2.0*math.cos(b),y,1.05+1.30*math.sin(b)),.035,trim,n=8) for a,b in zip(A,A[1:])]
    [cyl((HO+x,-4,z),(HO+x,5.2,z),.03,q) for x,z,q in((-1.45,1.95,redm),(1.45,1.95,trim),(-1.3,2.05,trim))]; B(HO-.25,HO+.25,1.0,1.6,2.30,2.34,warm,.02)
    B(HO-1.85,HO-1.0,.9,2.0,0,.85,plankd,.02); B(HO-1.75,HO-1.05,1.0,1.8,.87,1.45,plank,.02); B(HO+1.05,HO+1.85,1.1,2.2,0,1.0,canv,.06,seg=3); B(HO+1.1,HO+1.7,1.2,2.0,1.02,1.5,leather,.05,seg=3)
with part('hoe'): B(HO-2.2,HO+2.2,5.2,5.3,-.1,2.6,hold,0); [B(HO-2.2,HO+2.2,5.16,5.2,z,z+.05,trim,.01) for z in(.6,1.2,1.8)]
with part('hod'): B(HO-.8,HO+.8,5.2,5.25,0,1.95,mat('dawn','#ffd2a0',.5,emit=2.4),0); [B(HO+a,HO+b,5.1,5.24,c,d,hold,.02) for a,b,c,d in((-2.2,-.8,0,2.6),(.8,2.2,0,2.6),(-2.2,2.2,1.95,2.6))]; [B(HO+a,HO+b,5.05,5.12,c,d,trim,.02) for a,b,c,d in((-.88,-.8,0,2.0),(.8,.88,0,2.0),(-.88,.88,1.95,2.03))]
# ---------- London: brick garage with workbench
def calendar():
    im=Image.new('RGB',(600,760),'#f4eedd'); d=ImageDraw.Draw(im); d.rectangle((0,0,600,150),fill='#a8261f'); d.text((300,75),'OCTOBER 1964',fill='#fff6e0',font=fnt('Anton',84),anchor='mm')
    for i in range(31):
        x=48+((i+3)%7)*84; y=208+((i+3)//7)*98; d.text((x,y),str(i+1),fill='#2b2622',font=fnt('Anton',54),anchor='mm')
    return im,d
CI,d_=calendar(); CX,CY=48+((23+3)%7)*84,215+((23+3)//7)*105
CM=imgmat('cal',CI)
with part('lo'):
    room(LO,2.2,-3.2,1.6,2.5,brick,None,mat('lofl','#6d6a64',.9,'#605d58',2,.2),mat('loce','#5a5048',.9)); B(LO-2.1,LO-.9,1.0,1.6,.82,.88,wood,.01); [B(LO+a,LO+a+.08,1.05,1.13,0,.82,wood,.01) for a in(-2.05,-1.05)]; screen(LO+.62,LO+1.06,1.58,1.3,1.86,CM)
    [rod((LO-1.8+i*.22,1.55,1.75),(LO-1.8+i*.22,1.55,1.42),.018,wood) for i in range(4)]; [B(LO-1.84+i*.22,LO-1.76+i*.22,1.5,1.58,1.74,1.80,metal,.01) for i in range(4)]; B(LO+1.3,LO+2.1,1.2,1.55,0,2.0,plankd,.01); cyl((LO,0,2.5),(LO,0,2.25),.012,dark); ball(LO,0,2.20,.06,lampm)
    [B(LO-1.95+i*.06,LO-1.93+i*.06,.6+.1*i,1.1,0,1.7-.1*i,plank,.004) for i in range(4)]
# ---------- Perth: corrugated warehouse
corr=mat('corr','#9fb0ae',.45,'#94a5a3',2,.04,metal=.4)
def corrug(x0,x1,y,z0,z1,m=corr,skip=None):
    xs=np.arange(x0,x1+.001,.025); V=[(x,y+.018*math.sin(x*2*math.pi/.15),z) for x in xs for z in np.linspace(z0,z1,2)]
    return new('co',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(xs)-1)],m,True)
with part('wa'):
    B(WA-4,WA+4,-4,2.4,-.1,0,conc,0); corrug(WA-4,WA+4,2.4,0,3.2); [B(WA+x-.05,WA+x+.05,2.25,2.38,0,3.2,redm,.01) for x in(-2.4,0,2.4)]; B(WA-4,WA+4,2.25,2.38,2.3,2.42,redm,.01); B(WA-4,WA+4,-4,2.4,3.2,3.3,greyd,0)
    B(WA-2.2,WA-1.0,1.0,2.1,0,.9,plank,.02); B(WA-2.0,WA-1.2,1.1,1.9,.92,1.5,plankd,.02); B(WA+1.0,WA+2.1,1.1,2.1,0,1.1,plankd,.02); B(WA+1.15,WA+1.95,1.2,2.0,1.12,1.75,plank,.02); B(WA-.45,WA+.45,2.32,2.39,1.95,2.25,sky_,0)
with part('bcr'): # box of beer bottles
    B(WA+.45,WA+.95,-.2,.2,0,.55,plankd,.01); B(WA+.47,WA+.93,-.18,.18,.55,.75,plank,.01); [(cyl((WA+.53+i*.085,-.12+j*.08,.7),(WA+.53+i*.085,-.12+j*.08,.88),.03,beer,n=14),cyl((WA+.53+i*.085,-.12+j*.08,.88),(WA+.53+i*.085,-.12+j*.08,.98),.012,beer,n=10)) for i in range(5) for j in range(4)]
with part('dor'): # locked door
    B(WA-.62,WA+.62,2.28,2.36,0,2.1,mat('dgr','#5a4a3a',.6,'#4e4032',3,.1),.02); [B(WA-.62,WA+.62,2.22,2.30,z,z+.09,metal,.01) for z in(.5,1.55)]; B(WA-.10,WA+.10,2.10,2.24,1.02,1.22,brass,.03); [rod((WA-.06,2.17,1.2),(WA-.06,2.17,1.32),.014,metal),rod((WA+.06,2.17,1.2),(WA+.06,2.17,1.32),.014,metal),rod((WA-.06,2.17,1.32),(WA+.06,2.17,1.32),.014,metal)]
HX=WA+30
with part('hole'): # outside wall with a ragged hole
    xs=np.arange(HX-3,HX+3.001,.025); r1=np.random.default_rng(5); 
    def edge(a): return 1+.13*math.sin(5*a+1)+.10*math.sin(11*a)
    V=[];F=[]; zs=np.arange(0,3.21,.04); m_=len(zs)
    for x in xs:
        for z in zs: V.append((x,.018*math.sin(x*2*math.pi/.15),z))
    ok=lambda x,z: math.hypot((x-HX)/.44,(z-1.22)/.52)>edge(math.atan2(z-1.22,x-HX))
    for i in range(len(xs)-1):
        for j in range(m_-1):
            if ok(xs[i]+.0125,zs[j]+.02): F.append((i*m_+j,(i+1)*m_+j,(i+1)*m_+j+1,i*m_+j+1))
    new('hw',V,F,corr,True); B(HX-3,HX+3,.9,1.0,0,3.2,dark,0); B(HX-6,HX+6,-8,.0,-.1,0,mat('dirt','#a8623a',.95,'#8f5230',1.2,.4,9),0)
    for a in np.linspace(0,2*math.pi,15)[:-1]: # bent metal teeth
        e_=edge(a); p=Vector((HX+.44*e_*math.cos(a),-.01,1.22+.52*e_*math.sin(a))); t=Vector((-math.sin(a),0,math.cos(a)))*.06; o_=Vector((math.cos(a)*.05,-.07,math.sin(a)*.05)); new('th',[p-t,p+t,p+o_],[(0,1,2)],corr)
# ---------- road in the outback with a small truck
with part('ro'):
    dirt=mat('dirt','#a8623a',.95,'#8f5230',1.2,.4,9); B(RO-200,RO+200,-60,500,-.2,-.01,dirt,0); B(RO-2.2,RO+2.2,-60,500,-.1,.0,mat('road','#5e5650',.9,'#6b6058',2,.2,20),0); [B(RO-.06,RO+.06,-20+i*5,-17.6+i*5,0,.004,white,0) for i in range(40)]
    gm=mat('gum','#d8c9b0',.8); lf2=mat('gl','#6d7d4c',.8,'#7d8a55',5); r2=np.random.default_rng(6)
    for x,y,h in((-7,22,5),(-12,40,7),(9,30,6),(14,55,8),(-20,70,9),(24,90,9),(6.5,14,3.5)):
        rod((RO+x,y,0),(RO+x+.4,y,h),.16,gm,r2=.08); [ball(RO+x+.4+r2.normal()*h*.2,y+r2.normal()*h*.2,h+r2.normal()*h*.09,h*.17,lf2,(1.2,1.2,.7),n=12) for _ in range(9)]
    P=[];r3=np.random.default_rng(9)
    for _ in range(260):
        x=r3.choice([-1,1])*r3.uniform(2.6,18); y=r3.uniform(0,60); P+=[(RO+x+r3.normal()*.12,y+r3.normal()*.12,0) for _ in range(28)]
    strands(np.array(P),np.tile([0,0,1.],(len(P),1)),.38,.007,mat('dry','#c9a860',.9),None,.3,.9)
TR=O['tr']=group('tr',(RO,20,0))
with part('tr'):
    tb=mat('trk','#2f6f8f',.35,coat=.8); B(-.85,.85,-1.9,-.6,.55,1.15,tb,.18,TR,seg=4); B(-.80,.80,-.7,.7,.55,1.85,tb,.16,TR,seg=4); B(-.70,.70,-.74,-.66,1.2,1.72,mat('wsc','#20303a',.08,coat=1),.05,TR); B(-.9,.9,.7,3.0,.6,1.1,wood,.02,TR); B(-.62,.62,-1.95,-1.88,.68,.98,metal,.03,TR); B(-.95,.95,-2.05,-1.93,.42,.56,metal,.04,TR)
    [(cyl((x,-1.88,.86),(x,-1.97,.86),.13,metal,TR,24),cyl((x,-1.97,.86),(x,-1.98,.86),.11,warm,TR,24)) for x in(-.72,.72)]; [cyl((x-.1,y,.40),(x+.1,y,.40),.40,dark,TR,28) for x in(-.78,.78) for y in(-1.25,2.0)]; [B(x-.15,x+.15,-1.75,-.75,.75,.92,tb,.08,TR,seg=3) for x in(-.82,.82)]
with part('ki'):
    room(KI,2.4,-3.4,1.6,2.6,wallk,None,mat('kfl','#b9a68a',.5,'#a8957a',2,.03),white); B(KI-2.4,KI+.9,1.0,1.6,0,.88,tile,.01); B(KI-2.4,KI+.95,.96,1.6,.88,.93,white,.01); [B(KI-2.3+i*.6,KI-1.78+i*.6,.98,1.0,.1,.82,mat('cupb','#74ab9d',.5),.02) for i in range(5)]
    B(KI+1.1,KI+1.85,.9,1.6,0,1.62,fridge,.10,seg=5); B(KI+1.16,KI+1.2,.84,.9,.9,1.25,metal,.01); B(KI-1.5,KI-.1,1.56,1.6,1.15,2.1,sky_,0); [B(KI-1.55+q,KI-1.48+q,1.52,1.6,1.1,2.15,white,.01) for q in(0,.72,1.44)]; [B(KI-1.55,KI-.04,1.52,1.6,z,z+.06,white,.01) for z in(1.1,1.6,2.1)]
    for sd in(0,1): o=B(KI-1.75+sd*1.45,KI-1.35+sd*1.45,1.46,1.52,1.05,2.2,red2,.02)
    cyl((KI+.4,1.3,.93),(KI+.4,1.3,1.12),.10,redm,None,30,.075); rod((KI+.5,1.3,1.0),(KI+.58,1.3,1.1),.015,redm); [cyl((KI+x,1.35,.93),(KI+x,1.35,1.1),.055,[white,redm,tile][i]) for i,x in enumerate((-.0,.14,-.14))]
    B(KI+.15,KI+.75,1.3,1.6,1.4,2.1,tile,.01)
with part('kt'): B(KI-.8,KI+.8,-.95,-.32,.70,.74,redm,.02); [cyl((KI+a,b,0),(KI+a,b,.7),.02,metal) for a in(-.7,.7) for b in(-.85,-.42)]; cyl((KI+.45,-.6,.74),(KI+.45,-.6,.82),.045,white); cyl((KI+.45,-.6,.735),(KI+.45,-.6,.745),.075,white); B(KI-.24,KI+.24,.12,.2,.4,1.0,wood,.03); B(KI-.24,KI+.24,-.28,.2,.42,.46,wood,.02)
with part('cake'):
    cyl((KI-.02,-.60,.74),(KI-.02,-.60,.755),.21,white,n=40); cyl((KI-.02,-.60,.755),(KI-.02,-.60,.87),.17,mat('icing','#f7c6cf',.5),n=40); cyl((KI-.02,-.60,.87),(KI-.02,-.60,.95),.12,white,n=40)
    [ball(KI-.02+.17*math.cos(a),-.60+.17*math.sin(a),.872,.016,redm,n=10) for a in np.linspace(0,2*math.pi,17)[:-1]]; [(rod((KI-.02+.07*math.cos(a),-.60+.07*math.sin(a),.95),(KI-.02+.07*math.cos(a),-.60+.07*math.sin(a),1.03),.006,teal,n=8),ball(KI-.02+.07*math.cos(a),-.60+.07*math.sin(a),1.05,.010,lampm,(1,1,1.8),n=10)) for a in np.linspace(0,2*math.pi,5)[:-1]]
    for i in range(13): x=KI-2.2+i*.36; new('fl',[(x,1.40,2.42),(x+.28,1.40,2.42),(x+.14,1.40,2.14)],[(0,1,2)],[redm,teal,gold][i%3])
# ---------- office of the airline
with part('of'):
    room(OF,2.2,-3.2,1.4,2.6,mat('ofw','#b9cdd6',.8,'#b0c5cf',3,.04),None,wood,white); B(OF-1.1,OF+1.1,-.85,-.25,.72,.78,wood,.02); B(OF-1.05,OF+1.05,-.80,-.76,.05,.72,wood,.01); cyl((OF-.75,-.55,.78),(OF-.75,-.55,.80),.10,redm); B(OF-.86,OF-.64,-.62,-.48,.80,.88,redm,.03,seg=3); rod((OF-.89,-.55,.93),(OF-.61,-.55,.93),.025,redm)
    [B(OF+.45+i*.02,OF+.80+i*.02,-.70,-.42,.78+i*.03,.805+i*.03,paper,.003) for i in range(5)]; B(OF+.7,OF+1.6,1.36,1.4,1.0,2.0,sky_,0); [B(OF+.66+q,OF+.73+q,1.32,1.4,.95,2.05,white,.01) for q in(0,.45,.9)]
    g=group('mod',(OF-.95,1.0,1.55)); B(OF-1.5,OF-.4,.85,1.4,1.10,1.14,wood,.01); cyl((OF-1.3,1.1,1.42),(OF-.6,1.1,1.50),.055,white); ball(OF-1.3,1.1,1.42,.055,white,(1.6,1,1)); new('w',[(OF-1.0,1.05,1.45),(OF-.88,1.05,1.46),(OF-.80,.80,1.44),(OF-.86,.80,1.44)],[(0,1,2,3)],metal); new('f',[(OF-.72,1.1,1.52),(OF-.62,1.1,1.54),(OF-.55,1.1,1.70),(OF-.62,1.1,1.70)],[(0,1,2,3)],teal); rod((OF-.95,1.1,1.14),(OF-.95,1.1,1.42),.01,metal)
def sheet_(m,w,h,name,back=paper):
    """folded paper, readable side to -y"""
    g=O[name]=group(name)
    for i in(0,1):
        a,b=(-w/2,0) if i==0 else (0,w/2); za,zb=(.03,0) if i==0 else (0,.03); o=new('n',[(a,za,-h/2),(b,zb,-h/2),(b,zb,h/2),(a,za,h/2)],[(0,1,2,3)],m,par=g); u=o.data.uv_layers.new()
        for k,c in enumerate(((i*.5,0),(i*.5+.5,0),(i*.5+.5,1),(i*.5,1))): u.data[k].uv=c
        new('n',[(a,za+.003,-h/2),(b,zb+.003,-h/2),(b,zb+.003,h/2),(a,za+.003,h/2)],[(0,1,2,3)],back,par=g)
    return g
def news(name,big,sub):
    im=Image.new('RGB',(900,1200),'#e4dcc3'); d=ImageDraw.Draw(im); C='Crimson Text'; d.text((450,70),'THE DAILY NEWS',fill='#1c1916',font=fnt(C+':bold',92),anchor='mm'); d.line((30,125,870,125),fill='#1c1916',width=5)
    for i,t in enumerate(big): d.text((450,215+i*140),t,fill='#14110f',font=fnt('Anton',134),anchor='mm')
    y0=215+len(big)*140-30; d.text((450,y0),sub,fill='#1c1916',font=fnt(C+':bold',46),anchor='mm'); y0+=45
    d.rectangle((200,y0,700,y0+300),fill='#a39b88'); d.polygon([(250,y0+90),(560,y0+90),(560,y0+260),(250,y0+260)],fill='#4a453b'); d.polygon([(250,y0+90),(330,y0+40),(640,y0+40),(560,y0+90)],fill='#6a6456'); d.polygon([(560,y0+90),(640,y0+40),(640,y0+210),(560,y0+260)],fill='#38342d'); d.text((405,y0+175),'?',fill='#e4dcc3',font=fnt('Anton',150),anchor='mm')
    r_=np.random.default_rng(1)
    for x in(34,320,606):
        for y in range(y0+325,1170,17): d.line((x,y,x+258-int(r_.integers(0,60))*(r_.random()<.2),y),fill='#6a6456',width=5)
    return imgmat(name,im)
def bill(st=None):
    im=Image.new('RGB',(900,1200),'#efe6cd'); d=ImageDraw.Draw(im); d.rectangle((40,40,860,1160),outline='#1f4f55',width=8); d.text((450,140),'FREIGHT BILL',fill='#1f4f55',font=fnt('Anton',140),anchor='mm'); d.line((40,240,860,240),fill='#1f4f55',width=6)
    T_=fnt('DejaVu Sans Mono:bold',50)
    for i,(a,b) in enumerate((('FROM','LONDON'),('TO','PERTH'),('ITEM','1 BOX'),('INSIDE','PAINT'),('ALIVE?','YES!'))): d.text((90,320+i*100),a,fill='#4a443a',font=T_,anchor='lm'); d.text((810,320+i*100),b,fill='#1c1916' if i<4 else '#b01c14',font=T_,anchor='rm')
    d.line((90,830,810,830),fill='#4a443a',width=4); d.text((450,940),'PAY NOW!',fill='#b01c14',font=fnt('Anton',150),anchor='mm')
    if st: i2=Image.new('RGBA',(900,330),(0,0,0,0)); dd=ImageDraw.Draw(i2); dd.rectangle((50,30,850,300),fill=(239,230,205,235),outline='#c81f18',width=20); dd.text((450,160),st,fill='#c81f18',font=fnt('Anton',220),anchor='mm'); i2=i2.rotate(11,expand=True); im.paste(i2,(-20,420),i2)
    return imgmat('bill'+(st or ''),im)
def fare():
    im=Image.new('RGB',(900,1200),'#0f6f78'); d=ImageDraw.Draw(im); d.rectangle((36,36,864,1164),outline='#f4e6c0',width=10); d.text((450,170),'FLY HOME!',fill='#f4e6c0',font=fnt('Anton',190),anchor='mm'); d.polygon([(120,520),(640,430),(760,300),(800,310),(770,420),(800,430),(780,470),(480,560),(420,760),(370,760),(380,580),(150,560)],fill='#f7f3e6'); d.text((450,850),'LONDON - AUSTRALIA',fill='#f4e6c0',font=fnt('Anton',92),anchor='mm'); d.text((450,1020),'£244',fill='#ffd23c',font=fnt('Anton',250),anchor='mm'); return imgmat('fare',im,.5)
with part('ins'): B(IN-3,IN+3,.15,.25,-1,3,wood,0)
for nm,m in(('newsI',news('nw',['MAN MAILS','HIMSELF HOME'],'He crossed the world inside a wooden box')),('billI',bill()),('billU',bill('UNPAID')),('fareI',fare())):
    with part(nm): sheet_(m,.75,1.0,nm); O[nm].location=(IN,0,1.)
im=CI.copy(); d=ImageDraw.Draw(im); d.text((300,700),'BIRTHDAY SOON!',fill='#d0201a',font=fnt('Anton',78),anchor='mm')
with part('calI'): sheet_(imgmat('cal2',im),.78,.99,'calI'); O['calI'].location=(IN,0,1.)
with part('billH'): sheet_(bill('PAY!'),.21,.28,'billH')
# ---------- people
L=PP.LEGS; H=PP.Human; UN='toigo_male_double-breasted_suit'; EL='male_elegantsuit01'; WS='male_worksuit01'; SH='male_casualsuit01'
_pl={}
def plain(cid,col,rough=.85):
    k=(cid,col)
    if k in _pl: return _pl[k]
    m=next(p for p in PP.M['proxies'] if p['id']==cid); q=PP.material('clothes','plain_'+cid+col,m['texture'],m.get('normalTexture'),col,rough); nt=q.node_tree; i=nt.nodes['Principled BSDF'].inputs['Base Color']; [nt.links.remove(l) for l in list(i.links)]; i.default_value=hx(col); _pl[k]=q; return q
HK=dict(gender=1,age=.09,muscle=.72,weight=.42,skin='young_caucasian_male2',hair='short02',hairColor='#c08a48',eyebrowColor='#8a5c2c',eyes='blue')
HE=H(clothes=['male_casualsuit03','shoes04'],**HK); HS=H(clothes=[EL,'shoes04'],**HK)
FR=H(gender=1,age=.14,muscle=.5,weight=.45,skin='young_caucasian_male',hair='short04',hairColor='#3a1f12',eyebrowColor='#2c180e',eyes='green',clothes=['male_casualsuit05','shoes04'])
PA=[H(gender=1,age=.3,muscle=.55,weight=.6,skin='middleage_caucasian_male',hair='short01',hairColor='#2a211b',eyebrows='eyebrow002',eyes='brown',clothes=[WS,'shoes04']),H(gender=1,age=.12,muscle=.45,weight=.35,skin='young_caucasian_male',hair='short02',hairColor='#4a2f1c',eyes='brown',clothes=[WS,'shoes04'])]
IA=dict(gender=1,asian=.25,african=.2,caucasian=.55,eyes='brown',hairColor='#15100d',eyebrowColor='#15100d',skin='young_caucasian_male',skinTint='#c08a62',eyebrows='eyebrow002'); ID=[H(age=.15,hair='short04',clothes=[SH,'shoes04'],**IA),H(age=.22,weight=.4,hair='short01',clothes=[SH,'shoes04'],**IA)]
AU=[H(gender=1,age=.38,muscle=.7,weight=.8,skin='middleage_caucasian_male',hair='short01',hairColor='#9a5a2c',eyebrowColor='#8a4c22',eyes='blue',clothes=[WS,'shoes04']),H(gender=1,age=.2,muscle=.75,weight=.5,skin='young_caucasian_male2',hair='short04',hairColor='#6a4a2c',eyes='green',clothes=[WS,'shoes04'])]
WI=H(gender=0,age=.10,weight=.45,skin='young_caucasian_female2',hair='toigo_curled_under_bob',hairColor='#7a2f18',eyebrowColor='#6a3018',eyes='green',clothes=['toigo_shift_dress','shoes01'])
BO=H(gender=1,age=.5,weight=.72,skin='middleage_caucasian_male',hair='short04',hairColor='#5a544c',eyebrows='eyebrow002',eyebrowColor='#3c3630',eyes='brown',clothes=[UN,'shoes04'])
def V3(q): return Vector((q[0],-q[2],q[1]))
def held(Hu,g,side='Right'):  # point between thumb and index finger
    return (V3(Hu.joint(side+'HandIndex3'))+V3(Hu.joint(side+'HandThumb3')))/2
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.8,eyeWideRight=.8,mouthFrown=.3); shock=dict(fear,browOuterUpLeft=.8,browOuterUpRight=.8,eyeWideLeft=1,eyeWideRight=1,mouthFrown=0,jawOpen=.4)
calm=dict(mouthSmile=.3); grin=dict(mouthSmile=.9,browOuterUpLeft=.3,browOuterUpRight=.3,eyeSquintLeft=.3,eyeSquintRight=.3); effort=dict(browDownLeft=.8,browDownRight=.8,eyeSquintLeft=.4,eyeSquintRight=.4); smirk=dict(mouthSmileLeft=.9,browOuterUpLeft=.7,mouthSmile=.35,eyeSquintRight=.4); pain=dict(browDownLeft=.9,browDownRight=.9,browInnerUpLeft=.7,browInnerUpRight=.7,eyeBlinkLeft=.85,eyeBlinkRight=.85,mouthStretch=.7,jawOpen=.25,mouthUpperUp=.4)
yell=dict(mouthSmile=.9,jawOpen=.6,browOuterUpLeft=.6,browOuterUpRight=.6)
def P_(hand=None,lean=0,neck=0,nod=0,curl=(.4,.4),**k):
    A=dict(PP.STAND['aim']) if hand is None else dict(L)
    if hand and len(hand)==1: sd='Left' if 'Left' in hand else 'Right'; ot='Right' if sd=='Left' else 'Left'; A.update({ot+'Arm':PP.STAND['aim'][ot+'Arm'],ot+'ForeArm':PP.STAND['aim'][ot+'ForeArm']})
    d=dict(aim=A,turn={'Spine':((1,0,0),lean),'Neck':((0,1,0),neck),'Head':((1,0,0),nod)},curl=dict(Left=curl[0],Right=curl[1]))
    if hand: d['hand']={k_:(v,((.8,-.6,-.3) if k_=='Left' else (-.8,-.6,-.3))) for k_,v in hand.items()}
    d.update(k); return d
def sit(h,**k): d=P_(h,**k); d['root']=(0,-.40,0); d['foot']=dict(Left=((.13,.10,.48),(.15,.8,1)),Right=((-.13,.10,.48),(-.15,.8,1))); return d
PLC={id(PA[0]):{WS:'#3d5f8f'},id(PA[1]):{WS:'#3d5f8f'},id(ID[0]):{SH:'#b59a68'},id(ID[1]):{SH:'#b59a68'},id(AU[0]):{WS:'#7a7a44'},id(AU[1]):{WS:'#7a7a44'},id(WI):{'toigo_shift_dress':'#e07a2c'},id(HS):{},id(BO):{UN:'#3a2f4a'}}
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,par=None):
    with part(n):
        g=Hu.build(n,pose,face); g.location=loc; g.rotation_euler=(0,0,rz); O[n]=g
        for ob in g.children:
            for cid,col in PLC.get(id(Hu),{}).items():
                if ob.data.materials and ob.data.materials[0].name.split('.')[0]==cid and len(ob.data.polygons)>0: ob.data.materials[0]=plain(cid,col)
        if par: g.parent=par
    return g
T_=lambda sp=0,ny=0,hy=0,nod=0,lean=0:{'Spine':((0,1,0),sp),'Spine1':((1,0,0),lean),'Neck':((0,1,0),ny),'Head':((.0,1,0),hy) if not nod else ((1,0,0),nod)}
def boxpose(lh,rh,sp=-14,ny=-34,hy=-26,lean=0,curl=(.4,.8),k=.0):
    d=dict(aim=dict(LeftUpLeg=(.05,.34+k,1),LeftLeg=(.0,-.40-k,1),RightUpLeg=(-.07,.26+k,1),RightLeg=(.0,-.32-k,1)),hand=dict(Left=(lh,(.8,-.5,-.3)),Right=(rh,(-.8,-.5,-.3))),turn=T_(sp,ny,hy,0,lean),curl=dict(Left=curl[0],Right=curl[1]),root=(0,-.86,0)); return d
BXL=(-.50,.02,.0); RZ=math.pi/2
def bx(n,Hu,p,f,torch=True,z=.0):
    g=man(n,Hu,p,f,(BXL[0],BXL[1],z+.02),RZ,CR)
    if torch:
        with part(n): q=held(Hu,g); d=Vector((-.18,-.92,.55)).normalized(); cyl(q-d*.08,q+d*.07,.017,strap,g,16); cyl(q+d*.07,q+d*.10,.019,strap,g,20,.030); cyl(q+d*.10,q+d*.103,.028,lampm,g,20)
    return g
RT=(-.16,.40,.38); LT=(.20,.22,.42)
bx('bA',HE,boxpose(LT,RT),dict(shock,jawOpen=.22)); bx('bB',HE,boxpose(LT,RT,ny=-26,hy=-20),dict(fear,mouthFrown=.5)); bx('bC',HE,boxpose(LT,RT,ny=-10,hy=-6),dict(fear,eyeWideLeft=.4,browDownLeft=.3))
bx('bD',HE,boxpose((.10,.55,.20),RT,ny=-36,hy=-28,curl=(.3,.8)),dict(calm,mouthSmile=.5,browOuterUpLeft=.5))   # listening
bx('bE',HE,boxpose((.10,.55,.20),RT,ny=-36,hy=-28,curl=(.3,.8)),dict(grin,mouthSmile=1,jawOpen=.25,eyeWideLeft=.5,eyeWideRight=.5))
bx('bF',HE,boxpose((.24,.30,.44),(-.14,.32,.44),ny=-36,hy=-28,curl=(.7,.7)),dict(fear,eyeWideLeft=1,eyeWideRight=1),torch=False)  # hands over mouth
UPH=dict(sp=-12,ny=-32,hy=-24)
for i,f in enumerate((dict(pain,jawOpen=.35),dict(fear,mouthStretch=.7,jawOpen=.15),dict(fear,eyeWideLeft=1,eyeWideRight=1,mouthPress=.8))): bx(f'uA{i}',HE,boxpose((.34,1.04-.03*i,.20),(-.24,.27+.02*i,.40),curl=(.2,.95),**UPH),f,False)
with part('straps'):
    for x,h in((-.12,.36),(.18,.36)): pts=[(x,-.30,.02),(x,-.24,h-.06),(x,-.12,h),(x,.14,h),(x,.24,h-.06),(x,.30,.02)]; new('st',[(p[0]+k*.03,p[1],p[2]) for p in pts for k in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],strap,False,CR)
    pts=[(-.36,-.385,.30),(-.30,-.25,.40),(-.265,-.1,.44),(-.265,.12,.44),(-.30,.27,.40),(-.40,.38,.30)]; new('st',[(p[0],p[1],p[2]+k*.03) for p in pts for k in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],strap,False,CR)
# London
man('brA',HE,P_(dict(Left=(.12,1.16,.36),Right=(-.12,1.16,.36)),0,0,10,(.6,.6)),dict(fear,mouthFrown=.7),(LO,0,0)); man('brB',HE,P_(dict(Left=(.12,1.16,.36),Right=(-.12,1.16,.36)),0,0,-2,(.6,.6)),dict(shock,jawOpen=.35),(LO,0,0))
for n in('brA','brB'):
    with part(n):
        q=(LO,-.42,1.16); B(LO-.12,LO+.12,-.44,-.42,1.12,1.23,leather,.008); B(LO-.12,LO+.12,-.40,-.38,1.10,1.21,leather,.008); B(LO-.12,LO+.12,-.44,-.38,1.10,1.12,leather,.006)
man('idea',HE,P_(dict(Right=(-.10,1.42,.22)),0,8,0,(.4,.55)),dict(smirk,mouthSmile=.7,browOuterUpRight=.6),(LO,0,0))
man('hiB',HE,dict(boxpose((.28,.62,.18),(-.26,.62,.22),sp=-16,ny=-30,hy=-22,curl=(.4,.4))),dict(grin),(BXL[0],0,.02),RZ,CR)
man('frL',FR,P_(dict(Left=(.42,1.12,.40),Right=(-.42,1.12,.40)),14,0,10,(.7,.7)),dict(effort,mouthPress=.5),(LO+.05,1.0,0)); man('frT',FR,P_(dict(Right=(-.16,1.55,.34)),6,0,8,(.4,.05)),dict(fear,mouthSmile=.5),(LO+.05,1.0,0))
# hold: standing in the crate with the lid
S_=dict(L)
man('pkA',HE,P_(dict(Left=(.40,1.70,.10),Right=(-.40,1.70,.10)),0,14,0,(.1,.1)),dict(fear,browOuterUpLeft=.8,mouthPress=.5),(0,.0,.02),0,CR); man('pkB',HE,P_(dict(Left=(.40,1.70,.10),Right=(-.40,1.70,.10)),0,-20,0,(.1,.1)),dict(fear,browOuterUpRight=.8),(0,.0,.02),0,CR)
man('peA',HE,P_(dict(Right=(-.20,1.36,.40)),0,-6,0,(.4,.8)),dict(grin,eyeBlinkLeft=.5,eyeBlinkRight=.5),(0,.0,.02),0,CR); man('peB',HE,P_(dict(Left=(.50,1.05,.30),Right=(-.50,1.05,.30)),4,0,0,(.4,.4)),dict(shock,jawOpen=.75),(0,.0,.02),0,CR)
def holdcan(n,Hu):
    with part(n): q=held(Hu,O[n]); [cyl(q+Vector((0,-.02,a)),q+Vector((0,-.02,b)),r_,m,O[n],28) for a,b,r_,m in((-.09,.07,.052,metal),(-.05,.04,.0535,teal),(.07,.072,.043,dark))]
# Paris workers in the door, seen from inside: they face -y
man('paA',PA[0],P_(None,8,-6,10),dict(browDownLeft=.8,browDownRight=.8,mouthFrown=.6),(HO-.34,3.2,0),.05); man('paB',PA[1],P_(None,8,6,12),dict(shock,jawOpen=.1),(HO+.36,3.4,0),-.05)
man('paC',PA[0],P_(dict(Right=(-.14,1.38,.42)),-4,14,-4,(.4,.75)),dict(browDownLeft=.7,browDownRight=.7,noseSneerLeft=1,noseSneerRight=1,mouthFrown=1,eyeSquintLeft=.6,eyeSquintRight=.6,mouthUpperUp=.5),(HO-.10,1.6,0),.1); holdcan('paC',PA[0]); man('paD',PA[1],P_(dict(Left=(.20,1.40,.36)),0,10,0,(.15,.4)),dict(grin,jawOpen=.5),(HO+.42,2.1,0),-.15)
man('paE',PA[0],P_(dict(Right=(-.62,1.58,.30)),0,-10,0,(.4,.35)),dict(browDownLeft=1,browDownRight=1,jawOpen=.55,mouthStretch=.5),(HO-.05,1.6,0),.0)
# India
WLK=lambda a:dict(LeftUpLeg=(.05,-1,math.tan(a)),LeftLeg=(.02,-1,math.tan(a)-.35),RightUpLeg=(-.05,-1,-math.tan(a)),RightLeg=(-.02,-1,-math.tan(a)-.35))
for i in range(4):
    for w in(0,1): p=P_(None); p['aim'].update(WLK(math.radians(22)*(1,0,-1,0)[(i+w)%4])); man(f'in{w}{i}',ID[w],p,calm,(0,0,0),math.pi)
man('inP0',ID[0],P_(dict(Left=(.30,1.0,.42),Right=(-.30,1.0,.42)),12,0,6,(.2,.2)),effort,(.95+.55,0,0),-math.pi/2); man('inP1',ID[1],P_(dict(Left=(.30,1.0,.42),Right=(-.30,1.0,.42)),12,0,6,(.2,.2)),effort,(-1.5,0,0),math.pi/2)
# Perth
for i in(0,1):
    man(f'auA{i}',AU[0],P_(dict(Right=(-.45,1.25+.35*i,.35),Left=(.35,1.0,.20)),0,-16+8*i,0,(.4,.3)),dict(browDownLeft=1,browDownRight=1,jawOpen=(.65,.3)[i],mouthStretch=.4),(-.55,.0,0),.35); man(f'auB{i}',AU[1],P_(dict(Left=(.45,1.45-.35*i,.30),Right=(-.30,1.1,.2)),0,18,0,(.2,.4)),dict(browDownLeft=.8,browDownRight=.8,jawOpen=(.25,.7)[i],mouthStretch=.4),(.55,.05,0),-.35)
man('win',HE,P_(dict(Left=(.42,1.98,.10),Right=(-.42,1.96,.12)),0,0,-6,(.95,.95)),dict(grin,mouthSmile=1,jawOpen=.35),(0,0,.02),0,CR); man('stk',HE,P_(dict(Left=(.24,1.80,.02),Right=(-.24,1.80,.02)),0,0,0,(.3,.3)),dict(shock,jawOpen=.4),(WA,.6,0))
def bottle(n,Hu,d,side='Right'):
    with part(n): q=held(Hu,O[n]); d=Vector(d).normalized(); cyl(q-d*.10,q+d*.06,.032,beer,O[n],20); cyl(q+d*.06,q+d*.10,.032,beer,O[n],20,.014); cyl(q+d*.10,q+d*.17,.013,beer,O[n],16); cyl(q-d*.06,q+d*.03,.0328,gold,O[n],20)
man('br1',HE,P_(dict(Right=(-.05,1.47,.27)),-6,0,-18,(.4,.85)),dict(eyeBlinkLeft=1,eyeBlinkRight=1,mouthPress=.3),(WA,.1,0)); bottle('br1',HE,(.28,.62,.42)); man('br2',HE,P_(dict(Right=(-.26,1.36,.36)),0,-6,0,(.4,.85)),dict(grin,jawOpen=.35),(WA,.1,0)); bottle('br2',HE,(0,0,1))
man('ho1',HS,P_(dict(Left=(.36,1.10,.32),Right=(-.36,1.10,.32)),26,0,-14,(.8,.8)),dict(grin,browOuterUpLeft=.8,browOuterUpRight=.8),(HX,.20,-.14))
man('hi0',HS,P_(dict(Right=(-.55,1.18,.30)),0,-6,0,(.95,.95)),grin,(RO-1.35,0,0),.15)
with part('hi0'): B(RO-1.02,RO-.92,-.25,.25,.45,.78,leather,.03) if 0 else None; B(RO-1.0,RO-.55,.05,.20,0,.36,leather,.04,seg=3); rod((RO-.86,.12,.38),(RO-.69,.12,.38),.012,leather)
with part('hi0'): q=V3(HS.joint('RightHandThumb1')); q2=V3(HS.joint('RightHandThumb2')); rod(q,q+Vector((0,-.01,.085)),.0125,PP.material('skin','skin',f"skins/young_caucasian_male2_2k.webp",tint='#ffffff',rough=.48),O['hi0'],n=10)
# home, telephone, office, ending
man('wi0',WI,P_(dict(Left=(.24,1.02,.06),Right=(-.24,1.02,.06)),0,-26,0,(.4,.4)),dict(browDownLeft=.9,browOuterUpRight=1,mouthPress=.7,mouthFrown=.4),(KI+.36,.05,0),-.25); man('hm0',HS,P_(dict(Left=(.40,1.20,.34),Right=(-.40,1.20,.34)),0,24,0,(.1,.1)),dict(grin,browInnerUpLeft=.8,browInnerUpRight=.8,jawOpen=.3),(KI-.34,.0,0),.2)
def phone(n,Hu):
    with part(n):
        i=PP.BI['Head']; f=lambda v:V3(Hu.Rw[i]@(np.array(v,float)-Hu.J[i])+Hu.T[i]); P=Hu.P[Hu.wb[:,i]>.5]; top=P[:,1].max(); a,b=f((-.095,top-.115,.03)),f((-.075,top-.215,.115)); rod(a,b,.013,dark,O[n],n=12); [cyl(q,q+(f((0,top-.15,.05))-q).normalized()*.03,.028,dark,O[n],18) for q in(a,b)]; return top
top=FR.P[:,1].max()
man('ph0',FR,P_(dict(Right=(-.13,top-.23,.09)),0,6,0,(.4,.85)),dict(fear,jawOpen=.3),(LO,0,0)); phone('ph0',FR); man('ph1',FR,P_(dict(Right=(-.13,top-.23,.09),Left=(.36,1.35,.30)),0,-4,0,(.2,.85)),dict(shock,jawOpen=.65),(LO,0,0)); phone('ph1',FR)
man('bo0',BO,P_(dict(Right=(-.22,1.42,.40),Left=(.34,.84,.42)),6,0,0,(.95,.7)),dict(browDownLeft=1,browDownRight=1,jawOpen=.6,mouthStretch=.6),(OF,0,0)); man('bo1',BO,P_(dict(Right=(-.22,1.30,.44),Left=(.34,.84,.42)),8,0,4,(.95,.7)),dict(browDownLeft=1,browDownRight=1,jawOpen=.25,mouthFrown=.8,noseSneerLeft=.8,noseSneerRight=.8),(OF,0,0))
man('th0',HS,P_(dict(Right=(-.07,1.40,.21)),0,6,0,(.4,.6)),dict(browOuterUpLeft=1,browDownRight=.6,mouthPress=.6),(0,0,0))
EN=sit(dict(Left=(.55,.62,.26),Right=(-.55,.62,.26)),curl=(.05,.05)); EN['root']=(0,-.85,0); EN['foot']=dict(Left=((.14,-.36,.52),(.15,.8,1)),Right=((-.14,-.38,.50),(-.15,.8,1)))
man('en0',HS,EN,dict(grin,mouthSmile=1,jawOpen=.3,browOuterUpLeft=.8,browOuterUpRight=.8),(0,-.12,0))
O['sun']=sun((math.radians(50),0,math.radians(35)),3.8,'#fff1d6',.02); O['fill']=area(0,0,0,.9,.9,0,'#fff2e2'); O['fill2']=area(0,.6,1.98,1.6,1.2,0,'#e8f0ff'); O['key']=area(0,0,0,.6,.6,0,'#ffe9c8'); O['alarm']=area(0,-.2,2.0,.5,.5,0,'#ff2015')
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); LK=nt.links.new; LK(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); LK(tc.outputs['Generated'],sp.inputs[0]); LK(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#a9c6d8'); e[1].position=.5; e[1].color=(.06,.18,.42,1)
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.2); LK(tc.outputs['Generated'],mp.inputs[0]); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.4; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.56; LK(mp.outputs[0],nz.inputs['Vector'])
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.42; cr.color_ramp.elements[1].position=.62; LK(nz.outputs[0],cr.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; LK(cr.outputs[0],mx.inputs[0]); LK(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.85,.86,.9,1); LK(mx.outputs[2],bg.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.1; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=4000; cam.clip_start=.03
def at(o,p,t,roll=0):
    o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
SK=dict(day=('#a9c6d8',(.06,.18,.42,1),.85,3.6,'#fff1d6',50,35),night=('#2a3550',(.008,.014,.04,1),.45,.35,'#9db8ff',45,-40),dusk=('#e8a070',(.10,.13,.34,1),.75,1.6,'#ffb070',70,-50),hot=('#f6d8a0',(.16,.34,.60,1),1.05,5.0,'#ffe2a8',24,20))
nz.inputs['Scale'].default_value=2.0
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=(),pos={},sky='in',fill=None,key=None,f2=None,roll=0,f=0,lid=None,cloud=0):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); vis=set(); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length
    for n in list(parts)+list(who): vis|=set(SETS[n])
    for o in ALL: o.hide_render=o not in vis
    O['crl'].location=lid[:3] if lid else (0,0,.97); O['crl'].rotation_euler=(0,lid[3] if lid and len(lid)>3 else 0,0)
    for n,q in pos.items(): O[n].location=q[:3]; O[n].rotation_euler=(q[4] if len(q)>4 else 0,q[5] if len(q)>5 else 0,q[3] if len(q)>3 else 0)
    mp.inputs['Location'].default_value=(.3+cloud,0,.0)
    for n,v in(('fill',fill),('key',key)):
        if v: at(O[n],*v[:2]); O[n].data.energy=v[2]
        else: O[n].data.energy=0
    if f2: O['fill2'].location=f2[:3]; O['fill2'].data.energy=f2[3]
    else: O['fill2'].data.energy=0
    if sky in SK:
        h,z,b,sp_,sc,sx_,sz=SK[sky]; e[0].color=hx(h); e[1].color=z; bg.inputs[1].default_value=b; O['sun'].data.energy=sp_; O['sun'].data.color=hx(sc)[:3]; O['sun'].rotation_euler=(math.radians(sx_),0,math.radians(sz)); q=.30 if sky=='night' else 1; mx.inputs[7].default_value=(.85*q*(.35 if q<1 else 1),.86*q*(.4 if q<1 else 1),.9*q*(.6 if q<1 else 1),1)
    else: e[0].color=hx('#a9c6d8'); bg.inputs[1].default_value=float(sky) if sky!='in' else .1; O['sun'].data.energy=0
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=3; c.diffuse_bounces=2; c.transmission_bounces=2
