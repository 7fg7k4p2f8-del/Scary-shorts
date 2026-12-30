"""The fake surgeon at sea (true story, 1951): sick bay x=0, cabin 40, deck 80, kitchen 160, radio room 200, reunion hall 240, doctor's office 280, papers 320, ship at y=400. Metres.
People face -y, their left is +x."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
from PIL import Image,ImageDraw,ImageFont
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; CB,DK,KI,RM,HA,OF,IN=40.,80.,160.,200.,240.,280.,320.; EY=400.; rg=np.random.default_rng(4)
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
def port(x,y,z,par=None,lit=True): cyl((x,y,z),(x,y-.05,z),.19,brass,par,36); cyl((x,y-.05,z),(x,y-.056,z),.145,sea_p if lit else dark,par,32); [cyl((x+.168*math.cos(a),y-.05,z+.168*math.sin(a)),(x+.168*math.cos(a),y-.065,z+.168*math.sin(a)),.014,brass,par,8) for a in np.linspace(0,5.5,8)]
def room(cx,w,y0,y1,h,wl,lo,fl,ce):
    B(cx-w,cx+w,y0,y1,-.1,0,fl,0); B(cx-w,cx+w,y1,y1+.1,0,h,wl,0); B(cx-w-.1,cx-w,y0,y1,0,h,wl,0); B(cx+w,cx+w+.1,y0,y1,0,h,wl,0); B(cx-w,cx+w,y0,y1,h,h+.1,ce,0); B(cx-w-.1,cx+w+.1,y0-.1,y0,0,h,wl,0)
    if lo: B(cx-w,cx+w,y1-.02,y1,0,1.05,lo,0); B(cx-w,cx-w+.02,y0,y1,0,1.05,lo,0); B(cx+w-.02,cx+w,y0,y1,0,1.05,lo,0); B(cx-w,cx+w,y1-.03,y1,1.05,1.09,trim,0)
# ---------- sick bay: table along x at y=0, surgeon behind it (y=.42)
with part('sb'):
    room(0,2.2,-3.2,1.7,2.3,steel,steelg,lino,steel); port(-1.25,1.7,1.62); port(1.25,1.7,1.62)
    for z,r_ in((2.18,.05),(2.05,.03),(1.97,.02)): cyl((-2.2,1.6,z),(2.2,1.6,z),r_,steel if r_>.03 else trim)
    [cyl((x,1.62,0),(x,1.62,2.3),.035,trim) for x in(-1.75,1.85)]
    B(-.62,.62,1.42,1.7,1.25,1.95,white,.02); B(-.58,-.01,1.40,1.42,1.29,1.91,glassm,.0); B(.01,.58,1.40,1.42,1.29,1.91,glassm,.0); B(-.012,.012,1.40,1.42,1.25,1.95,trim,.0)
    for z in(1.29,1.5,1.71):
        B(-.58,.58,1.41,1.415,z-.015,z,metal,0)
        for x in np.arange(-.5,.55,.11): cyl((x,1.40,z),(x,1.40,z+rg.uniform(.08,.15)),.032,[beer,white,drape,redm][int(rg.integers(4))],n=14)
    B(-2.2,-1.5,.6,1.5,.0,.9,white,.02); B(1.5,2.2,.5,1.5,0,.9,white,.02)
with part('tab'):
    B(-1.0,1.0,-.33,.33,.80,.88,metal,.03); cyl((0,0,0),(0,0,.8),.09,metal); B(-.4,.4,-.3,.3,0,.05,metal,.02); B(-1.0,1.0,-.32,.32,.88,.92,white,.03); B(-1.0,-.68,-.2,.2,.92,.97,white,.03,seg=4)
with part('lamp'):
    cyl((0,.1,2.3),(0,.1,2.02),.03,metal); cyl((0,.1,2.12),(0,.02,1.98),.10,metal,None,40,.34); cyl((0,.02,1.975),(0,.018,1.965),.31,lampm,None,40)
with part('drp'):   # green cloth over the patient
    gx,gy_=np.linspace(-.42,1.02,70),np.linspace(-.46,.46,60); V=[]
    for x in gx:
        for y in gy_:
            w=.31-.05*max(0,(x-.1)); h=.30-.10*max(0,min(1,(x-.25)/.4)); z=.925+h*math.sqrt(max(0,1-(y/w)**2))**.8; e=max(0,abs(y)-.33); z=z if e==0 else .925-e*3.0
            z=max(z,.925 if e==0 else 0)+.006*math.sin(23*x+5*y)*math.sin(17*y+3*x); V.append((x,y if e==0 else math.copysign(.33+e*.25+.012*math.sin(25*x),y),z+.012))
    q=len(gy_); new('dr',V,[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(len(gx)-1) for j in range(q-1)],drape,True)
with part('tray'):
    B(.55,1.05,-.62,-.36,.98,.995,metal,.006); [B(a,b,c,d,.99,1.015,metal,.004) for a,b,c,d in((.55,1.05,-.62,-.61),(.55,1.05,-.37,-.36),(.55,.56,-.62,-.36),(1.04,1.05,-.62,-.36))]; cyl((.8,-.49,0),(.8,-.49,.98),.02,metal)
    for i,x in enumerate(np.arange(.62,1.0,.075)): rod((x,-.58,1.003),(x+.01,-.41,1.003),.006,metal); (rod((x+.022,-.58,1.003),(x+.012,-.41,1.003),.006,metal) if i%2 else None)
with part('chair'):
    B(-.28,.28,-.3,.25,.42,.55,leather,.06,seg=3); B(-.27,.27,.2,.34,.5,1.15,leather,.06,seg=3); B(-.14,.14,.22,.33,1.17,1.38,leather,.05,seg=3); cyl((0,0,0),(0,0,.45),.07,metal); [B(x-.04,x+.04,-.3,.22,.66,.71,leather,.02) for x in(-.33,.33)]
# ---------- cabin with bunk and desk
with part('cb'):
    room(CB,1.5,-2.8,1.2,2.2,steel,steelg,lino,steel); port(CB+.55,1.2,1.62,lit=False); [cyl((CB-1.5,1.1,z),(CB+1.5,1.1,z),.04,trim) for z in(2.08,1.98)]
    B(CB-1.5,CB-.5,.35,1.2,.0,.45,greyd,.02); B(CB-1.5,CB-.5,.35,1.2,.45,.60,white,.05,seg=4); B(CB-1.45,CB-.75,.36,1.19,.58,.64,wool,.03,seg=4)
    B(CB-.42,CB-.36,.3,1.2,0,2.1,steelg,.01); B(CB-.1,CB+1.4,.95,1.2,1.12,1.15,wood,.01)
    x=CB-.05
    while x<CB+1.3: w=rg.uniform(.03,.06); h=rg.uniform(.18,.26); B(x,x+w-.004,.98,1.15,1.15,1.15+h,[redm,steelg,leather,wool,paper][int(rg.integers(5))],.006); x+=w+(.03 if rg.random()<.12 else 0)
with part('desk'):
    B(CB-.65,CB+.75,-.95,-.38,.70,.75,wood,.01); [B(CB+a,CB+a+.05,-.93,-.4,0,.7,wood,.01) for a in(-.63,.68)]
    cyl((CB+.55,-.6,.75),(CB+.55,-.6,.78),.09,brass); rod((CB+.55,-.6,.78),(CB+.55,-.6,1.12),.012,brass); cyl((CB+.55,-.6,1.24),(CB+.47,-.64,1.08),.05,steelg,None,30,.13); ball(CB+.49,-.63,1.10,.05,warm)
    [B(CB-.6+q*.01,CB-.33+q*.008,-.78,-.57,.75+q*.045,.793+q*.045,[redm,wool,leather,steelg][q],.006) for q in range(4)]
def pages(name,side):
    im=Image.new('RGB',(420,560),'#efe7d0'); d=ImageDraw.Draw(im); r_=np.random.default_rng(side)
    d.text((210,36),'SURGERY' if side else 'CHAPTER 9',fill='#2a2420',font=fnt('Crimson Text',34),anchor='mm')
    for y in range(70,530,17):
        if side and 150<y<360: continue
        d.line((36,y,384-int(r_.integers(0,70))*(r_.random()<.2),y),fill='#5a5148',width=4)
    if side: d.ellipse((130,160,290,350),outline='#7a2a22',width=5); [d.arc((140,170+k*26,280,230+k*26),180,360,fill='#7a2a22',width=4) for k in range(6)]; d.line((210,160,210,350),fill='#7a2a22',width=5); d.line((230,270,350,220),fill='#2a2420',width=3)
    return imgmat(name,im)
PG=[pages('pgl',0),pages('pgr',1)]
def book(name,loc,rx):
    g=O[name]=group(name,loc); g.rotation_euler=(rx,0,0)
    for sd in(-1,1):
        n=10; X=np.linspace(0,.17,n); Z=lambda x:.028*math.sin(math.pi*min(1,x/.17)**.6)+.004
        o=new('pg',[(sd*x,y,Z(x)) for x in X for y in(-.12,.12)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)],PG[sd>0],True,g); u=o.data.uv_layers.new(); uvs=[]
        for i in range(n-1):
            for a,b in((i,0),(i+1,0),(i+1,1),(i,1)): uvs.append((a/(n-1) if sd>0 else 1-a/(n-1),b))
        for l,c in zip(u.data,uvs): l.uv=c
        B(min(0,sd*.18),max(0,sd*.18),-.13,.13,-.012,.0,redm,.003,g); B(min(0,sd*.168),max(0,sd*.168),-.118,.118,0,.012,paper,.0,g)
    return g
with part('bookd'): book('bookd',(CB+.02,-.68,.80),.45)
O['fl']=group('fl',(CB+.02,-.68,.80))
with part('flip'):
    for k,a in enumerate((35,80,125)): c,z=math.cos(math.radians(a)),math.sin(math.radians(a)); o=new('fp',[(0,-.12,0),(.1*c+.02,-.12,.1*z),(.165*c,-.12,.165*z),(0,.12,0),(.1*c+.02,.12,.1*z),(.165*c,.12,.165*z)],[(0,1,4,3),(1,2,5,4)],paper,True,O['fl'])
O['fl'].rotation_euler=(.45,0,0)
# ---------- deck: wall behind at y=1.6, open sea to the right and in front
def rails(x0,x1,y,par=None):
    for z in(.45,.78,1.1): cyl((x0,y,z),(x1,y,z),.013,bra)
    [cyl((x,y,0),(x,y,1.1),.02,bra) for x in np.arange(x0,x1+.01,1.3)]
with part('dk'):
    B(DK-6,DK+9,-6,2.6,-.12,0,greyd,0); B(DK-6,DK+1.5,1.6,4,0,2.6,grey,.01); B(DK-6,DK+1.7,1.3,4,2.55,2.7,grey,.01); rails(DK+1.5,DK+9,2.45)
    B(DK-1.0,DK-.1,1.52,1.62,.18,2.05,trim,.08,seg=4); B(DK-.92,DK-.18,1.49,1.56,.26,1.97,grey,.08,seg=4); [rod((DK-.86+q,1.47,z),(DK-.74+q,1.47,z+.06),.014,metal) for q in(0,.5) for z in(.6,1.6)]
    port(DK-2.2,1.6,1.55); port(DK-3.4,1.6,1.55); [cyl((DK-6,1.55,z),(DK+1.5,1.55,z),.03,grey) for z in(2.35,2.25)]
    a=np.linspace(0,2*math.pi,33)
    for i in range(32): rod((DK+.75+.27*math.cos(a[i]),1.55,1.35+.27*math.sin(a[i])),(DK+.75+.27*math.cos(a[i+1]),1.55,1.35+.27*math.sin(a[i+1])),.055,redm if (i//4)%2 else white,n=10)
    [rod((DK-6+i*.42,-2+.0*i,.004),(DK-5.8+i*.42,-2,.004),.003,dark,n=5) for i in range(30)]
def seamesh(cx,cy,L_,n,amp,z0,name):
    x=np.linspace(-L_,L_,n); X,Y=np.meshgrid(x,x,indexing='ij'); Z=np.zeros_like(X); r_=np.random.default_rng(8); sp=2*L_/n
    for k in range(46): lam=r_.uniform(3.2*sp,38); a=r_.normal(.6,.7); Z+=amp*lam**.8*.012*np.sin(2*np.pi/lam*(X*math.cos(a)+Y*math.sin(a))+r_.uniform(0,6))
    Z*=np.clip((L_-np.maximum(abs(X),abs(Y)))/(L_*.3),0,1); m=mat('sea','#0f3d52',.14,'#15536b',.5,.45,1.3); V=np.stack([X+cx,Y+cy,Z+z0],-1).reshape(-1,3); B(cx-3000,cx+3000,cy-3000,cy+3000,z0-3,z0-.05,m,0)
    return new(name,V,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],m,True)
with part('dsea'): seamesh(DK+4,60,150,260,1,-4.2,'dsea')
# ---------- the ship from outside: bow towards -y, generic grey destroyer
SH=O['ship']=group('ship',(0,EY,0))
with part('ship'):
    LY=np.array([-56,-54,-48,-38,-25,-10,10,35,50,56]); HW=np.array([.05,.6,1.9,3.6,5.0,5.6,5.6,5.2,4.4,3.9]); DZ=np.array([8.2,8.0,7.4,6.7,6.1,5.8,4.6,4.4,4.4,4.4]); BW=np.array([.02,.15,.7,1.8,3.4,4.6,4.9,4.4,3.2,2.6]); V=[]; st=np.linspace(0,1,9)
    ys=np.linspace(-56,56,90); hw,dz,bw=[np.interp(ys,LY,q) for q in(HW,DZ,BW)]
    for y,a,b,c in zip(ys,hw,dz,bw):
        for sd in(1,-1):
            for t in (st if sd==1 else st[::-1]): V.append((sd*(a*t**.8+c*(1-t)*.9),y-3.0*t*max(0,(-y-40)/16),-1+(b+1)*t))
    q=18; new('hull',V,[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(89) for j in range(17)]+[tuple(range(q)),tuple(89*q+j for j in range(q))],grey,False,SH)
    P_=lambda *a,m=grey,b=.15:B(*a,m,b,SH)
    P_(-3.6,3.6,-26,-6,5.6,8.8); P_(-3.0,3.0,-23,-10,8.8,11.4); P_(-3.4,3.4,-22,-12,11.4,12.6); P_(-2.6,2.6,-20.6,-13,12.6,14.0); P_(-3.41,3.41,-22.05,-21.9,11.75,12.3,m=dark,b=.0); P_(-3.42,3.42,-21.9,-14,11.8,12.25,m=dark,b=0)
    P_(-2.8,2.8,-4,20,4.4,7.4); P_(-3,3,24,34,4.4,7.8)
    for y,l in((2,1),(13,.8)): o=cyl((0,y,7),(0,y+1.2,13.5*l),1.7,grey,SH,30,1.4); o.scale=(.75,1,1); o=cyl((0,y+1.2,13.5*l),(0,y+1.26,13.6*l),1.45,dark,SH,30); o.scale=(.75,1,1)
    def turret(y,z,d): P_(-1.6,1.6,y-1.6,y+1.8,z,z+2.0,b=.5); cyl((0,y,z-.6),(0,y,z),1.7,greyd,SH); [cyl((x,y+d*1.4,z+1.2),(x,y+d*6.4,z+2.0),.14,greyd,SH,14) for x in(-.55,.55)]
    turret(-39,7.4,-1); turret(-31,8.6,-1); P_(-2.2,2.2,-34,-26,6,8.0); turret(40,5.0,1)
    for x in(-1.4,1.4): rod((x,-8.6,8.8),(0,-8.6,22),.13,greyd,SH)
    rod((0,-6.8,8.8),(0,-8.6,27),.14,greyd,SH); [rod((-3,-8.6,z),(3,-8.6,z),.07,greyd,SH) for z in(17,20,23)]; ball(0,-17,15.0,.9,greyd,(1,1,.8),SH); B(-.9,.9,-9,-8.2,21.9,22.4,greyd,.1,SH)
    for z in(17.3,): B(.6,2.6,-8.62,-8.58,z,z+1.2,redm,.0,SH)
    for sd in(-1,1):
        for y0,y1,ax in((-52,-36,'h'),(-6,54,'h')):
            for y in np.arange(y0,y1,2.2): h=float(np.interp(y,LY,HW))*.96; d=float(np.interp(y,LY,DZ)); rod((sd*h,y,d),(sd*h,y,d+1.1),.03,bra,SH,n=6)
            Yq=np.arange(y0,y1+1,4.4); [rod((sd*float(np.interp(a,LY,HW))*.96,a,float(np.interp(a,LY,DZ))+k),(sd*float(np.interp(b,LY,HW))*.96,b,float(np.interp(b,LY,DZ))+k),.02,bra,SH,n=5) for a,b in zip(Yq,Yq[1:]) for k in(.55,1.1)]
        [cyl((sd*(float(np.interp(y,LY,HW))*.88),y,3.6),(sd*(float(np.interp(y,LY,HW))*.99+.05),y,3.6),.22,dark,SH,14) for y in np.arange(-30,48,5)]
        P_(min(sd*3.1,sd*4.6),max(sd*3.1,sd*4.6),3,9,7.2,8.4,m=white,b=.4)
    foam=mat('foam','#f4fafc',.9); r8=np.random.default_rng(3)
    for sd in(-1,1):
        for i in range(1500): y=-57+r8.random()**1.5*112; w=float(np.interp(y,LY,BW)); q=(y+57)/112; k=r8.uniform(.06,.30)*(1.4-q*.5); ball(sd*(w+.1+r8.random()**2*(.8+9*q)),y,.5+r8.random()**2*2.2*max(0,1-q*4),k,foam,(1,1.8,.5),SH,n=6)
with part('esea'): seamesh(10,EY-30,190,420,1.7,0,'esea')
# ---------- kitchen 1951
def news(name,big,sub,crop=0):
    im=Image.new('RGB',(900,1200),'#e4dcc3'); d=ImageDraw.Draw(im); C='Crimson Text'; d.text((450,70),'THE DAILY NEWS',fill='#1c1916',font=fnt(C+':bold',92),anchor='mm'); d.line((30,125,870,125),fill='#1c1916',width=5); d.line((30,135,870,135),fill='#1c1916',width=2)
    for i,t in enumerate(big): d.text((450,205+i*125),t,fill='#14110f',font=fnt('Anton',118),anchor='mm')
    y0=205+len(big)*125-30; d.text((450,y0),sub,fill='#1c1916',font=fnt(C+':bold',44),anchor='mm'); y0+=45
    d.rectangle((250,y0,650,y0+330),fill='#8f8877'); d.polygon([(270,y0+250),(300,y0+205),(360,y0+205),(380,y0+165),(450,y0+165),(455,y0+100),(470,y0+100),(475,y0+165),(520,y0+205),(620,y0+200),(600,y0+250)],fill='#38342d'); d.rectangle((250,y0+250,650,y0+330),fill='#5f5a4d'); d.line((460,y0+60,460,y0+110),fill='#38342d',width=5)
    r_=np.random.default_rng(1)
    for x in(34,680):
        for y in range(y0,1170,17): d.line((x,y,x+186-int(r_.integers(0,60))*(r_.random()<.2),y),fill='#6a6456',width=5)
    for x in(250,460):
        for y in range(y0+350,1170,17): d.line((x,y,x+190,y),fill='#6a6456',width=5)
    return imgmat(name,im.crop((0,0,900,crop)) if crop else im)
NW=news('nw',['HERO SURGEON','SAVES LIVES AT SEA'],'Navy doctor removes bullet on board warship')
def sheet_(m,w,h,name,back=paper):
    """folded paper, readable side to -y"""
    g=O[name]=group(name)
    for i in(0,1):
        a,b=(-w/2,0) if i==0 else (0,w/2); za,zb=(.03,0) if i==0 else (0,.03); o=new('n',[(a,za,-h/2),(b,zb,-h/2),(b,zb,h/2),(a,za,h/2)],[(0,1,2,3)],m,par=g); u=o.data.uv_layers.new()
        for k,c in enumerate(((i*.5,0),(i*.5+.5,0),(i*.5+.5,1),(i*.5,1))): u.data[k].uv=c
        new('n',[(a,za+.003,-h/2),(b,zb+.003,-h/2),(b,zb+.003,h/2),(a,za+.003,h/2)],[(0,1,2,3)],back,par=g)
    return g
_f=news('nwl',['HERO SURGEON','SAVES LIVES AT SEA'],'Navy doctor removes bullet on board warship',crop=640)
with part('newsK'): sheet_(_f,.58,.41,'newsK')
with part('newsI'): sheet_(NW,.75,1.0,'newsI'); O['newsI'].location=(IN,0,1.)
with part('ki'):
    room(KI,2.4,-3.4,1.6,2.6,wallk,None,mat('kfl','#b9a68a',.5,'#a8957a',2,.03),white); B(KI-2.4,KI+.9,1.0,1.6,0,.88,tile,.01); B(KI-2.4,KI+.95,.96,1.6,.88,.93,white,.01); [B(KI-2.3+i*.6,KI-1.78+i*.6,.98,1.0,.1,.82,mat('cupb','#74ab9d',.5),.02) for i in range(5)]
    B(KI+1.1,KI+1.85,.9,1.6,0,1.62,fridge,.10,seg=5); B(KI+1.16,KI+1.2,.84,.9,.9,1.25,metal,.01); B(KI-1.5,KI-.1,1.56,1.6,1.15,2.1,sky_,0); [B(KI-1.55+q,KI-1.48+q,1.52,1.6,1.1,2.15,white,.01) for q in(0,.72,1.44)]; [B(KI-1.55,KI-.04,1.52,1.6,z,z+.06,white,.01) for z in(1.1,1.6,2.1)]
    for sd in(0,1): o=B(KI-1.75+sd*1.45,KI-1.35+sd*1.45,1.46,1.52,1.05,2.2,red2,.02)
    cyl((KI+.4,1.3,.93),(KI+.4,1.3,1.12),.10,redm,None,30,.075); rod((KI+.5,1.3,1.0),(KI+.58,1.3,1.1),.015,redm); [cyl((KI+x,1.35,.93),(KI+x,1.35,1.1),.055,[white,redm,tile][i]) for i,x in enumerate((-.0,.14,-.14))]
    B(KI+.15,KI+.75,1.3,1.6,1.4,2.1,tile,.01)
with part('kt'): B(KI-.8,KI+.8,-.95,-.32,.70,.74,redm,.02); [cyl((KI+a,b,0),(KI+a,b,.7),.02,metal) for a in(-.7,.7) for b in(-.85,-.42)]; cyl((KI+.45,-.6,.74),(KI+.45,-.6,.82),.045,white); cyl((KI+.45,-.6,.735),(KI+.45,-.6,.745),.075,white); B(KI-.24,KI+.24,.12,.2,.4,1.0,wood,.03); B(KI-.24,KI+.24,-.28,.2,.42,.46,wood,.02)
# ---------- radio room
with part('rm'):
    room(RM,1.7,-3.0,1.2,2.2,steel,steelg,lino,steel); B(RM-1.6,RM+1.6,.55,1.2,.74,.79,greyd,.01); port(RM+1.2,1.2,1.68,lit=False)
    for i in range(3):
        x=RM-1.5+i*.75; B(x,x+.7,.75,1.2,.79,1.85-.3*(i==2),mat('radio','#39443f',.5),.02); [cyl((x+.15+.2*a,.75,z),(x+.15+.2*a,.72,z),.055,dark,n=24) for a in range(3) for z in(1.05,1.3)]; [cyl((x+.15+.2*a,.72,z),(x+.15+.2*a,.715,z),.043,[lampm,warm,green][(a+i)%3] if (a+i+int(z*3))%4==0 else white,n=24) for a in range(3) for z in(1.05,1.3)]; [ball(x+.08+.09*k,.74,1.52,.014,[red,green,warm][(k+i)%3],n=10) for k in range(6)]
    B(RM-.22,RM+.22,-.1,.25,.42,.46,wood,.02)
SI=Image.new('RGB',(900,1200),'#e9dfc4'); d_=ImageDraw.Draw(SI); ty=lambda z:fnt('DejaVu Sans Mono:bold',z)
d_.rectangle((40,40,860,1160),outline='#8a2b22',width=5); d_.text((450,110),'NAVAL MESSAGE',fill='#8a2b22',font=fnt('Anton',84),anchor='mm'); d_.line((40,175,860,175),fill='#8a2b22',width=5)
for i,t in enumerate(("CAPTAIN'S",'EYES ONLY','','YOUR MEDICAL','OFFICER IS','AN IMPOSTOR')): d_.text((90,235+i*125),t,fill='#211c18' if i<5 else '#b01c14',font=ty(92))
d_.text((640,1080),'SECRET',fill='#b01c14',font=fnt('Anton',90),anchor='mm')
MSG=imgmat('msg',SI)
with part('msgI'): sheet_(MSG,.75,1.0,'msgI'); O['msgI'].location=(IN,0,1.)
with part('msgH'): sheet_(paper,.16,.21,'msgH')
CI=Image.new('RGB',(900,1200),'#efe6cd'); d_=ImageDraw.Draw(CI); d_.rectangle((40,40,860,1160),outline='#6a5a34',width=14); d_.rectangle((64,64,836,1136),outline='#6a5a34',width=3); d_.text((450,190),'DOCTOR',fill='#2b2519',font=fnt('Crimson Text:bold',170),anchor='mm'); d_.text((450,310),'OF MEDICINE',fill='#2b2519',font=fnt('Crimson Text:bold',96),anchor='mm')
for y in(400,440,480,520): d_.line((170,y,730,y),fill='#8a7f66',width=5)
d_.ellipse((360,860,540,1040),fill='#b8322a'); d_.ellipse((385,885,515,1015),outline='#e8b0a0',width=5)
im2=Image.new('RGBA',(900,300),(0,0,0,0)); dd=ImageDraw.Draw(im2); dd.rectangle((60,30,840,270),outline='#c81f18',width=18); dd.text((450,145),'STOLEN',fill='#c81f18',font=fnt('Anton',210),anchor='mm'); im2=im2.rotate(12,expand=True); CI2=CI.copy(); CI2.paste(im2,(0,480),im2)
with part('cert'): sheet_(imgmat('cert',CI),.75,1.0,'cert'); O['cert'].location=(IN,0,1.)
with part('cert2'): sheet_(imgmat('cert2',CI2),.75,1.0,'cert2'); O['cert2'].location=(IN,0,1.)
with part('ins'): B(IN-3,IN+3,.15,.25,-1,3,wood,0)
# ---------- reunion hall
def shipphoto():
    im=Image.new('RGB',(600,400),'#b9b4a4'); d=ImageDraw.Draw(im); d.rectangle((0,270,600,400),fill='#77746a'); d.polygon([(60,275),(30,225),(180,232),(200,190),(300,190),(310,120),(325,120),(330,190),(420,205),(560,230),(545,275)],fill='#38372f'); return imgmat('shp',im,.4)
with part('ha'):
    room(HA,3.2,-4.5,2.4,2.8,panel,None,mat('carp','#6b2a2a',.95,'#752f2f',20,.3),mat('ceil','#e8dcc4',.8)); B(HA-3.2,HA-1.1,2.3,2.4,.9,.95,wood,.01); B(HA-2.4,HA-1.2,2.34,2.4,1.25,2.05,wood,.02); screen(HA-2.33,HA-1.27,2.335,1.31,1.99,shipphoto()); [cyl((HA+x,0+y,2.8),(HA+x,y,2.62),.14,warm,n=30) for x in(-1.6,1.4) for y in(-1.5,1)]
    B(HA+1.75,HA+2.65,2.34,2.4,1.3,1.9,wood,.02); screen(HA+1.82,HA+2.58,2.335,1.36,1.84,shipphoto())
    for i,c in enumerate((redm,white,gold,redm,white,gold,redm,white,gold,redm,white,gold)): x=HA-3+i*.55; new('fl',[(x,2.25,2.6),(x+.4,2.25,2.6),(x+.2,2.25,2.25)],[(0,1,2)],c)
with part('door'):   # double door in the back wall, bright light behind
    B(HA-.75,HA+.75,2.28,2.41,0,2.25,wood,.02); B(HA-.62,HA+.62,2.26,2.42,0,2.12,mat('beyond','#ffe6b8',.5,emit=1.5),0)
O['dl']=group('dl',(HA-.62,2.24,0)); O['dr']=group('dr',(HA+.62,2.24,0))
with part('door'):
    for g,sd in(('dl',1),('dr',-1)): a,b=sorted((0,sd*.61)); B(a,b,-.05,0,0,2.1,wood,.015,O[g]); [B(min(sd*.1,sd*.5),max(sd*.1,sd*.5),-.065,-.04,z,z+.75,woodh,.02,O[g]) for z in(.2,1.15)]; ball(sd*.54,-.09,1.05,.035,gold,par=O[g])
with part('ht'): B(HA-1.6,HA+1.6,-1.7,-1.0,.72,.76,woodh,.02); [cyl((HA+x,-1.35,0),(HA+x,-1.35,.72),.05,wood) for x in(-1.2,1.2)]; [(cyl((HA+x,y,.76),(HA+x,y,.86),.035,beer,n=20),cyl((HA+x,y,.86),(HA+x,y,.885),.037,white,n=20)) for x,y in((-.9,-1.25),(-.2,-1.35),(.55,-1.2),(1.1,-1.4))]
# ---------- the real doctor's practice
with part('of'):
    room(OF,2.2,-3.2,1.4,2.6,mat('ofw','#cfdcd8',.8,'#c6d4d0',3,.04),None,woodh,white); B(OF-1.9,OF-.8,1.0,1.4,0,1.9,wood,.01)
    for z in(.5,.95,1.4):
        x=OF-1.85
        while x<OF-.9: w=rg.uniform(.04,.07); B(x,x+w-.004,.97,1.05,z,z+rg.uniform(.22,.32),[redm,steelg,leather,wool,paper][int(rg.integers(5))],.004); x+=w
    B(OF+.55,OF+1.35,1.36,1.4,1.0,2.0,sky_,0); [B(OF+.5+q,OF+.57+q,1.32,1.4,.95,2.05,white,.01) for q in(0,.4,.8)]; [B(OF+.5,OF+1.4,1.32,1.4,z,z+.06,white,.01) for z in(.95,1.5,2.0)]
    B(OF-.35,OF+.25,1.36,1.4,1.35,2.0,wood,.01); new('e',[(OF-.3,1.355,1.4),(OF+.2,1.355,1.4),(OF+.2,1.355,1.95),(OF-.3,1.355,1.95)],[(0,1,2,3)],paper)
# ---------- people
L=PP.LEGS; H=PP.Human; UN='toigo_male_double-breasted_suit'; EL='male_elegantsuit01'; SU3='toigo_male_suit_3'
_pl={}
def plain(cid,col,rough=.85):
    k=(cid,col)
    if k in _pl: return _pl[k]
    m=next(p for p in PP.M['proxies'] if p['id']==cid); q=PP.material('clothes','plain_'+cid+col,m['texture'],m.get('normalTexture'),col,rough); nt=q.node_tree; i=nt.nodes['Principled BSDF'].inputs['Base Color']; [nt.links.remove(l) for l in list(i.links)]; i.default_value=hx(col); _pl[k]=q; return q
NAVY='#141b33'
CAP=H(gender=1,age=.42,muscle=.5,weight=.5,skin='middleage_caucasian_male',hair='short04',hairColor='#6b6158',eyebrowColor='#4a4038',eyes='blue',clothes=[UN,'shoes04'])
DK_=dict(gender=1,age=.17,muscle=.55,weight=.72,skin='young_caucasian_male',eyebrows='eyebrow002',eyebrowColor='#1d120b',eyes='brown')
DOC=H(hair='short02',hairColor='#24160d',clothes=[UN,'shoes04'],**DK_); SUR=H(hair=None,clothes=['male_casualsuit02','shoes04'],**DK_)
ATT=H(gender=1,age=.06,muscle=.4,weight=.4,skin='young_caucasian_male2',hair=None,eyes='green',eyebrowColor='#7a5230',clothes=['male_casualsuit02','shoes04'])
SA=[H(gender=1,age=.05,muscle=.6,weight=.45,skin='young_caucasian_male2',hair='short01',hairColor='#7a5230',eyebrowColor='#6a4424',eyes='green',clothes=['male_casualsuit02','shoes04']),H(gender=1,age=.12,muscle=.65,weight=.5,skin='young_caucasian_male',hair='short04',hairColor='#2c1d14',eyes='brown',clothes=['male_casualsuit02','shoes04']),H(gender=1,age=.2,muscle=.6,weight=.62,skin='middleage_caucasian_male',hair='short01',hairColor='#8a5a30',eyebrowColor='#7a4a24',eyes='blue',clothes=['male_casualsuit02','shoes04'])]
KO=H(gender=1,age=.10,asian=1,caucasian=0,skin='young_asian_male',hair='short02',hairColor='#120d0a',clothes=['male_casualsuit05','shoes04'])
KO2=H(gender=1,age=.10,asian=1,caucasian=0,skin='young_asian_male',hair='short02',hairColor='#120d0a',clothes=['male_casualsuit06','shoes04'])
MUM=H(gender=0,age=.55,weight=.6,skin='middleage_caucasian_female',hair='toigo_curled_under_bob',hairColor='#8a7a6c',eyebrowColor='#5c4a3c',eyes='blue',clothes=['dress_knee01','shoes01'])
REA=H(gender=1,age=.16,muscle=.4,weight=.35,skin='young_caucasian_male2',hair='short04',hairColor='#8a5a2c',eyebrowColor='#6a4424',eyes='blue',clothes=['toigo_male_suit_3','shoes04'])
PRI=H(hair='short02',hairColor='#6e675f',clothes=[EL,'shoes04'],**dict(DK_,age=.55,weight=.85,skin='middleage_caucasian_male',eyebrowColor='#4c443c'))
OL=[H(gender=1,age=.62,skin='old_caucasian_male',hair='short04',hairColor='#cfcac2',eyebrowColor='#a8a29c',eyes='blue',clothes=[SU3,'shoes04']),H(gender=1,age=.5,weight=.7,skin='middleage_caucasian_male',hair='short01',hairColor='#8c857c',eyebrowColor='#6c665e',eyes='green',clothes=['male_casualsuit01','shoes04']),H(gender=1,age=.55,weight=.45,skin='middleage_caucasian_male',hair='short02',hairColor='#a9a39a',eyebrowColor='#7c766c',eyes='brown',clothes=[UN,'shoes04'])]
def V3(q): return Vector((q[0],-q[2],q[1]))
def xf(Hu,v): i=PP.BI['Head']; return V3(Hu.Rw[i]@(np.array(v,float)-Hu.J[i])+Hu.T[i])
def headpts(Hu): w=Hu.wb[:,PP.BI['Head']]>.5; return Hu.P[w]
capw=mat('capw','#f4f4f0',.7); capb=mat('capb','#10121a',.8); capv=mat('capv','#08080a',.15,coat=1); surgm=mat('surgm','#86b9a9',.9,'#7db0a0',9,.2,40)
def cap(Hu,g,visor):
    P=headpts(Hu); j=Hu.J[PP.BI['Head']]; top=P[:,1].max(); z0=(P[:,2][P[:,1]>top-.09].max()+P[:,2][P[:,1]>top-.09].min())/2; a,b=.094,.116; yb=top-.062; n=40; A=np.linspace(0,2*math.pi,n+1)[:-1]
    rings=[(yb,1,1),(yb+.034,1.01,1.01)]; crown=[(yb+.032,1.02,1.02),(yb+.062,1.42 if visor else 1.14,1.32 if visor else 1.12),(yb+.074,1.38 if visor else 1.12,1.28 if visor else 1.10),(yb+.082,1.05,1.0),(yb+.086,.02,.02)]
    tilt=lambda x,y,z:(x,y-.10*(z-z0)+(.10*max(0,z-z0) if visor else 0)+(.02*max(0,(z-z0)/.12) if visor else 0),z)
    def ringm(R,m): V=[xf(Hu,tilt(a*r1*math.cos(t),y,z0+b*r2*math.sin(t))) for y,r1,r2 in R for t in A]; new('cap',V,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(R)-1) for k in range(n)],m,True,g)
    ringm(rings,capb); ringm(crown,capw)
    if visor:
        k=20; T=np.linspace(.18*math.pi,.82*math.pi,k); V=[xf(Hu,(a*r*math.cos(t),yb+.004-dy*math.sin((t-.18*math.pi)/.64),z0+b*r*math.sin(t)+e*math.sin((t-.18*math.pi)/.64))) for r,dy,e in((1.0,0,0),(1.05,.014,.022),(1.05,.034,.042)) for t in T]; new('vis',V,[(i*k+q,i*k+q+1,(i+1)*k+q+1,(i+1)*k+q) for i in range(2) for q in range(k-1)],capv,True,g)
        o=ball(0,0,0,.014,gold,(1,.5,1.2),g,n=14); o.location=xf(Hu,(0,yb+.03,z0+b*1.03))
def surg(Hu,g,mask=True):
    from scipy.ndimage import gaussian_filter
    P=headpts(Hu); P=P[abs(P[:,0])<.079]; top=P[:,1].max(); c=np.array([0,top-.105,.055]); D=P-c; R_=np.linalg.norm(D,axis=1); U=D/R_[:,None]; n,k=48,14; V=np.zeros((k,n)); TH=np.linspace(0,2*math.pi,n+1)[:-1]; PH=np.linspace(.02,1,k)
    dirs=np.zeros((k,n,3))
    for i,p in enumerate(PH):
        for q,t in enumerate(TH): lim=math.radians(92-20*math.sin(t)); f=p*lim; d=np.array([math.sin(f)*math.cos(t),math.cos(f),math.sin(f)*math.sin(t)]); dirs[i,q]=d; V[i,q]=R_[(U@d)>.99].max() if ((U@d)>.99).any() else .1
    V=gaussian_filter(V,1.2,mode=('nearest','wrap'))+.005; VV=[xf(Hu,c+dirs[i,q]*V[i,q]) for i in range(k) for q in range(n)]; new('scap',VV,[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for i in range(k-1) for q in range(n)],surgm,True,g)
    if mask:
        yn=P[P[:,2].argmax()][1]; yh=np.linspace(yn+.020,yn-.088,16); T=np.radians(np.linspace(-98,98,45)); zc=.05; ang=np.arctan2(P[:,0],P[:,2]-zc); rad=np.hypot(P[:,0],P[:,2]-zc); W=np.zeros((16,45))
        for i,y in enumerate(yh):
            for q,t in enumerate(T): m=(abs(P[:,1]-max(y,yn-.075))<.012)&(abs(ang-t)<.16); W[i,q]=rad[m].max() if m.any() else .07
        W=gaussian_filter(W,1.6,mode='nearest')+.007; VV=[]
        for i,y in enumerate(yh):
            for q,t in enumerate(T): y2=y+(.0 if abs(t)<.9 else (yn-.02-y)*min(1,(abs(t)-.9)/.8)*.55); VV.append(xf(Hu,(W[i,q]*math.sin(t),y2+.0025*math.sin(i*1.3)*0,zc+W[i,q]*math.cos(t)+.002*math.sin(i*1.9))))
        new('mask',VV,[(i*45+q,i*45+q+1,(i+1)*45+q+1,(i+1)*45+q) for i in range(15) for q in range(44)],surgm,True,g)
PLC={id(CAP):{UN:NAVY},id(DOC):{UN:NAVY},id(SUR):{'male_casualsuit02':'#6fae9c'},id(ATT):{'male_casualsuit02':'#6fae9c'},id(KO):{'male_casualsuit05':'#5c5a38'},id(PRI):{EL:'#0c0c0e'},id(OL[1]):{},id(MUM):{},**{id(q):{'male_casualsuit02':'#1b2747'} for q in SA}}
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,hat=None,mask=True):
    with part(n):
        g=Hu.build(n,pose,face); g.location=loc; g.rotation_euler=(0,0,rz); O[n]=g
        for ob in g.children:
            for cid,col in PLC.get(id(Hu),{}).items():
                if ob.data.materials and ob.data.materials[0].name.split('.')[0]==cid: ob.data.materials[0]=plain(cid,col)
        if Hu in(CAP,DOC):
            for sd in('Left','Right'):
                a,b=V3(Hu.joint(sd+'ForeArm')),V3(Hu.joint(sd+'Hand')); d=(b-a).normalized(); q=d.to_track_quat('Z','Y').to_matrix(); l=(b-a).length
                for k in((.60,.66,.72,.78) if Hu is CAP else (.68,.74)): c=a+d*l*k; pts=[c+q@Vector((.047*math.cos(t),.047*math.sin(t),0)) for t in np.linspace(0,2*math.pi,22)]; [rod(x,y,.0045,gold,g,n=6) for x,y in zip(pts,pts[1:])]
        if hat=='peak': cap(Hu,g,True)
        if hat=='sail': cap(Hu,g,False)
        if Hu in(SUR,ATT): surg(Hu,g,mask)
        if Hu is PRI:
            i=PP.BI['Neck']; c0=Hu.J[i]; nk=[V3(Hu.Rw[i]@(np.array([.061*math.sin(t),.022,.016+.063*math.cos(t)]))+Hu.T[i]) for t in np.linspace(0,2*math.pi,33)]; up=(V3(Hu.Rw[i]@np.array([0,1,.15]))).normalized()
            new('col',[p+up*k*.03 for k in(-.5,.5) for p in nk],[(q,q+1,33+q+1,33+q) for q in range(32)],mat('clericalw','#ffffff',.4,emit=.15),True,g)
    return g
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
def scalpel(n,Hu,d=(0,-.4,-1),l=.15,tip=True):
    g=O[n]
    with part(n):
        p=held(Hu,g); d=Vector(d).normalized(); rod(p-d*.07,p+d*.05,.0055,metal,g); new('bl',[p+d*.05+Vector((0,0,.008)),p+d*.05-Vector((0,0,.008)),p+d*.10],[(0,1,2)],metal,False,g)
def pliers(n,Hu,d,obj):
    g=O[n]
    with part(n):
        p=held(Hu,g); d=Vector(d).normalized(); sx=Vector((.012,0,0)); [rod(p-d*.05+sx*k*1.5,p+d*.05-sx*k*.4,.006,metal,g) for k in(-1,1)]; [rod(p+d*.05-sx*k*.4,p+d*.12+sx*k*.5,.005,metal,g) for k in(-1,1)]; q=p+d*.135
        if obj=='tooth': ball(*q,.016,tooth,(1,.9,1),g,n=16); [rod(q+Vector((k*.008,0,-.008)),q+Vector((k*.010,0,-.034)),.0055,tooth,g,r2=.002,n=8) for k in(-1,1)]
        else: cyl(q-Vector((0,0,.012)),q+Vector((0,0,.006)),.010,brass,g,18); ball(q.x,q.y,q.z+.006,.010,brass,(1,1,1.5),g,n=14)
# surgeon behind the table (y=.45), facing the camera
OPH=dict(Left=(.17,1.20,.36),Right=(-.10,1.24,.36)); UPH=dict(Left=(.20,1.16,.34),Right=(-.17,1.36,.36))
for i in range(3): man(f'suH{i}',SUR,P_(UPH,8,(0,6,-7)[i],(6,2,8)[i],(.5,.75)),(dict(fear),dict(effort,eyeWideLeft=.3),dict(shock,jawOpen=.1))[i],(0,.50,0)); scalpel(f'suH{i}',SUR,(.45,-.25,1))
for i in range(3): man(f'suO{i}',SUR,P_(dict(Left=(.17,1.19-.01*i,.38),Right=(-.08+.03*i,1.23,.38)),17,(0,3,-3)[i],14,(.5,.75)),(effort,dict(effort,eyeWideLeft=.3),fear)[i],(0,.50,0)); scalpel(f'suO{i}',SUR,(.35,-.3,-1))
man('suB',SUR,P_(dict(Left=(.20,1.16,.34),Right=(-.27,1.50,.34)),2,4,-2,(.5,.75)),dict(shock,jawOpen=.2),(0,.50,0)); pliers('suB',SUR,(.25,-.1,1),'bullet')
man('suJ',SUR,P_(dict(Left=(.20,1.16,.34),Right=(-.27,1.50,.34)),2,4,-2,(.5,.75)),yell,(0,.50,0),mask=False); pliers('suJ',SUR,(.25,-.1,1),'bullet')
man('at0',ATT,P_(dict(Left=(.12,1.08,.30),Right=(-.12,1.08,.30)),6,32,6),fear,(-.72,.62,0),0); man('at1',ATT,P_(dict(Left=(.12,1.08,.30),Right=(-.12,1.08,.30)),6,36,2),shock,(-.72,.62,0),0,mask=False)
LIE=Matrix(((0,0,-1),(1,0,0),(0,-1,0)))   # on the back, head to -x, face up
def lie(n,Hu,p,f,loc): g=man(n,Hu,p,f); g.rotation_euler=LIE.to_euler(); g.location=loc; return g
Z_=dict(PP.STAND)
for n,f in(('paS',dict(eyeBlinkLeft=1,eyeBlinkRight=1)),('paW',dict(grin,jawOpen=.2))): lie(n,KO2,dict(aim=dict(L,LeftArm=(.09,-1,-.06),LeftForeArm=(-.05,-1,.02),RightArm=(-.09,-1,-.06),RightForeArm=(.05,-1,.02)),turn={'Head':((0,1,0),-32 if n=='paW' else -8)},curl=dict(Left=.3,Right=.3)),f,(.88,0,1.03))
# captain in the chair, doctor beside
ARM=dict(Left=(.30,.74,.22),Right=(-.30,.74,.22))
man('caT',CAP,sit(ARM,neck=10,nod=-10,curl=(.9,.9)),dict(shock,jawOpen=.95,mouthStretch=.3),(0,.02,.05)); man('caG',CAP,sit(dict(Left=(.30,.74,.22),Right=(-.24,1.20,.34)),neck=14,curl=(.8,.95)),dict(grin,jawOpen=.25),(0,.02,.05))
man('doT',DOC,P_(dict(Left=(.30,1.12,.30),Right=(-.12,1.30,.36)),14,-34,14,(.4,.75)),fear,(-.62,.05,0),.5); pliers('doT',DOC,(.7,-.5,-.2),'none') if 0 else None
man('doP',DOC,P_(dict(Right=(-.20,1.56,.36)),0,10,0,(.4,.75)),dict(grin,jawOpen=.3),(-.55,-.1,0),.15); pliers('doP',DOC,(.1,0,1),'tooth')
# cabin: reading
RD=dict(Left=(.18,.86,.56),Right=(-.18,.86,.56))
for i,(f,n_) in enumerate(((dict(effort),0),(dict(fear),6),(dict(shock,jawOpen=.15),-5))): man(f'doR{i}',DOC,sit(RD,lean=12,neck=n_,nod=20-4*i,curl=(.35,.35)),f,(CB+.02,-.14,0))
# deck
man('doS',DOC,P_(dict(Right=(-.10,1.12,.42)),0,20,0,(.3,.35)),dict(grin),(DK+.36,-.05,0),-math.pi/2+.35,'peak'); man('caS',CAP,P_(dict(Right=(-.10,1.12,.42)),0,-14,0,(.3,.35)),dict(calm,mouthSmile=.6),(DK-.48,-.05,0),math.pi/2-.35,'peak')
man('doW',DOC,P_(None,0,8,0),smirk,(DK,0,0),.15,'peak'); man('doX',DOC,P_(dict(Left=(.12,1.18,.30),Right=(-.12,1.10,.32)),0,0,0,(.2,.2)),shock,(DK,0,0),0,'peak')
for i,x in enumerate((-1.3,-1.9,1.25)): man(f'saB{i}',SA[i],P_(None,0,(-10,-14,12)[i]),dict(calm),(DK+x,.75,0),(.25,.25,-.3)[i],'sail')
for i,x in enumerate((-.62,.62,0)): man(f'saL{i}',SA[i],P_(None,(8,8,0)[i],(-12,12,0)[i],4),(fear,dict(fear,jawOpen=.2),shock)[i],(DK+x,(.0,.0,.75)[i],0),(.15,-.15,0)[i],'sail')
man('caL',CAP,P_(dict(Right=(-.20,1.25,.42)),6,0,0,(.3,.15)),dict(fear,jawOpen=.35),(DK,-.05,0),0,'peak')
for i,x in enumerate((-.95,.95,-1.6,1.6)): man(f'saC{i}',SA[i%3],P_(dict(Left=(.28,2.02,.10),Right=(-.28,2.0,.12)),0,0,-6,(.9,.9)),yell,(DK+x,(.1,.05,.8,.8)[i],0),(-.1 if x>0 else .1),'sail' if i>1 else 'sail')
man('doC',DOC,P_(None,0,0,0),dict(grin,browInnerUpLeft=.8,browInnerUpRight=.8),(DK,-.2,0),0,'peak'); man('caC',CAP,P_(dict(Right=(-.42,1.42,.12)),0,14,0,(.4,.3)),dict(grin,jawOpen=.3),(DK+.50,.12,0),-.2,'peak')
# stretcher carried towards the camera
O['str']=group('str',(DK,0,0))
with part('str'):
    G_=O['str']; [rod((x,-1.25,.86),(x,1.25,.86),.02,wood,G_) for x in(-.27,.27)]; B(-.27,.27,-.95,.95,.845,.865,mat('canvas','#a59b78',.9,'#9a906e',20,.2),.005,G_)
SCAR=dict(Left=(.27,.84,.06),Right=(-.27,.84,.06))
for i in range(4):
    a=math.radians(24)*(1,0,-1,0)[i]; b=(0,.55,0,.55)[i]
    lg=dict(LeftUpLeg=(.05,-1,math.tan(a)),LeftLeg=(.02,-1,math.tan(a)-.35-b*(i==1)),RightUpLeg=(-.05,-1,-math.tan(a)),RightLeg=(-.02,-1,-math.tan(a)-.35-b*(i==3)))
    for w,(Hu,y) in enumerate(((SA[0],-1.32),(SA[1],1.32))): p=P_(SCAR if w==0 else dict(Left=(.27,.86,.10),Right=(-.27,.86,.10)),6,0,2,(.95,.95)); p['aim'].update(lg); g=man(f'sc{w}{i}',Hu,p,(dict(effort,jawOpen=.3),dict(fear,jawOpen=.3))[w],(0,y,0),0,'sail'); g.parent=G_
with part('wou'):
    pass
man('wou',KO,P_(dict(Right=(-.02,1.28,.14),Left=(.10,1.18,.15)),0,8,-6,(.5,.5)),pain); O['wou'].parent=G_
O['wou'].rotation_euler=Matrix(((1,0,0),(0,0,-1),(0,1,0)))@Matrix.Identity(3) and Matrix(((-1,0,0),(0,0,-1),(0,-1,0))).to_euler(); O['wou'].location=(0,.88,.99)
with part('wou'): 
    n=26; V=[(x,y,.99+.13*math.sqrt(max(0,1-(x/.30)**2))-.02+.006*math.sin(19*y+7*x)) for y in np.linspace(-.35,.98,n) for x in np.linspace(-.29,.29,n)]; new('bl',V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)],wool,True,G_)
# kitchen: mother, office: real doctor, radio room, reunion
NH=dict(Left=(.27,.98,.42),Right=(-.27,.98,.42))
for i,f in enumerate((dict(calm,mouthSmile=.5),shock,dict(fear,jawOpen=.2))): man(f'mu{i}',MUM,sit(NH,nod=(14,4,8)[i],neck=(0,0,14)[i],lean=4,curl=(.7,.7)),f,(KI,0,.02))
man('re0',REA,P_(dict(Left=(.24,1.20,.36),Right=(-.24,1.20,.36)),0,0,14,(.7,.7)),dict(browDownLeft=.7,browOuterUpRight=.9,jawOpen=.12),(OF,0,0)); man('re1',REA,P_(dict(Left=(.24,1.12,.36),Right=(-.24,1.12,.36)),0,0,-2,(.7,.7)),dict(shock,jawOpen=.35),(OF,0,0))
stet=mat('stet','#16181c',.4,coat=.5)
for n in('re0','re1'):
    with part(n): pts=[Vector((.085*math.cos(t)*(1+.15*math.sin(t)),-.045-.075*abs(math.sin(t))-(.03 if math.sin(t)<0 else 0),1.46+.0*t+.17*math.sin(t) if math.sin(t)<0 else 1.46+.02*math.sin(t))) for t in np.linspace(math.pi,2*math.pi,17)]; [rod(a,b,.007,stet,O[n],n=8) for a,b in zip(pts,pts[1:])]; rod(pts[8],pts[8]+Vector((0,-.012,-.10)),.007,stet,O[n],n=8); q=pts[8]+Vector((0,-.014,-.12)); cyl(q,q+Vector((0,-.012,0)),.022,metal,O[n],20)
man('sig',SA[0],P_(dict(Left=(.10,1.18,.34),Right=(-.10,1.18,.34)),0,0,10,(.7,.7)),shock,(RM-.0,.2,0),0)
man('caM0',CAP,P_(dict(Left=(.11,1.20,.36),Right=(-.11,1.20,.36)),0,0,16,(.75,.75)),dict(effort),(RM,-.1,0),0,'peak'); man('caM1',CAP,P_(dict(Left=(.11,1.14,.36),Right=(-.11,1.14,.36)),0,-6,-3,(.75,.75)),dict(shock,jawOpen=.55),(RM,-.1,0),0,'peak')
man('doA',DOC,P_(dict(Left=(.33,1.56,.20),Right=(-.33,1.56,.20)),0,0,2,(.1,.1)),dict(fear,mouthStretch=.8,jawOpen=.1),(RM,-.1,0),0,'peak')
man('saG0',SA[1],P_(None,0,-24,0),dict(effort),(RM-.72,.25,0),.2,'sail'); man('saG1',SA[2],P_(None,0,24,0),dict(effort),(RM+.72,.25,0),-.2,'sail')
for i in range(4):
    a=math.radians(22)*(1,0,-1,0)[i]; b=(0,.5,0,.5)[i]; p=P_(dict(Right=(-.40,1.62,.18)),0,4,0,(.95,.12)); p['aim'].update(LeftUpLeg=(.05,-1,math.tan(a)),LeftLeg=(.02,-1,math.tan(a)-.3-b*(i==1)),RightUpLeg=(-.05,-1,-math.tan(a)),RightLeg=(-.02,-1,-math.tan(a)-.3-b*(i==3)))
    man(f'doF{i}',DOC,p,grin,(DK,0,0),0,'peak')
    with part(f'doF{i}'): q=V3(DOC.joint('LeftHand')); q=q+Vector((.0,0,-.10)); B(q.x-.07,q.x+.07,q.y-.24,q.y+.24,q.z-.36,q.z-.03,leather,.03,O[f'doF{i}']); rod((q.x,q.y-.06,q.z-.02),(q.x,q.y+.06,q.z-.02),.012,leather,O[f'doF{i}'])
GL=dict(Right=(-.20,1.30,.36)); 
for i in range(3):
    man(f'olA{i}',OL[i],P_(GL,0,(22,4,-24)[i],0,(.4,.85)),dict(grin,jawOpen=.35),(HA+(-.50,.02,.52)[i],(-.55,-.1,-.45)[i],0),(.25,0,-.25)[i]); 
    with part(f'olA{i}'): q=held(OL[i],None); cyl(q-Vector((0,0,.06)),q+Vector((0,0,.05)),.034,beer,O[f'olA{i}'],20); cyl(q+Vector((0,0,.05)),q+Vector((0,0,.075)),.036,white,O[f'olA{i}'],20)
    man(f'olS{i}',OL[i],P_(None,4,(-6,0,8)[i],-2),dict(shock,jawOpen=(.7,.55,.85)[i]),(HA+(-.37,.0,.38)[i],(-.35,.15,-.35)[i],0),(.1,0,-.1)[i])
man('pr0',PRI,P_(None,0,0,0),dict(grin),(HA,2.0,0)); man('pr1',PRI,P_(dict(Left=(.50,1.30,.22),Right=(-.50,1.30,.22)),0,0,0,(.08,.08)),dict(grin,jawOpen=.3),(HA,1.2,0)); man('pr2',PRI,P_(dict(Left=(.05,1.24,.26),Right=(-.05,1.24,.26)),0,-4,2,(.35,.35)),dict(smirk,mouthSmile=.75),(HA,1.2,0))
# ---------- light, sky with clouds, camera
O['sun']=sun((math.radians(50),0,math.radians(35)),3.8,'#fff1d6',.02); O['fill']=area(0,0,0,.9,.9,0,'#fff2e2'); O['fill2']=area(0,.6,1.98,1.6,1.2,0,'#e8f0ff'); O['key']=area(0,0,0,.6,.6,0,'#ffe9c8'); O['alarm']=area(0,-.2,2.0,.5,.5,0,'#ff2015')
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); LK=nt.links.new; LK(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); LK(tc.outputs['Generated'],sp.inputs[0]); LK(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#a9c6d8'); e[1].position=.5; e[1].color=(.06,.18,.42,1)
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.2); LK(tc.outputs['Generated'],mp.inputs[0]); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.4; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.56; LK(mp.outputs[0],nz.inputs['Vector'])
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.42; cr.color_ramp.elements[1].position=.62; LK(nz.outputs[0],cr.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; LK(cr.outputs[0],mx.inputs[0]); LK(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.85,.86,.9,1); LK(mx.outputs[2],bg.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.1; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=4000; cam.clip_start=.03
def at(o,p,t,roll=0):
    o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=(),pos={},out=False,fill=None,key=None,f2=None,alarm=None,roll=0,f=0,sky=0,door=0,sunz=35):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); vis=set(); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length
    for n in list(parts)+list(who): vis|=set(SETS[n])
    for o in ALL: o.hide_render=o not in vis
    for n,q in pos.items(): O[n].location=q[:3]; O[n].rotation_euler=(q[4] if len(q)>4 else 0,q[5] if len(q)>5 else 0,q[3] if len(q)>3 else 0)
    mp.inputs['Location'].default_value=(.3,sky,.0); O['dl'].rotation_euler=(0,0,-door); O['dr'].rotation_euler=(0,0,door)
    for n,v in(('fill',fill),('key',key)):
        if v: at(O[n],*v[:2]); O[n].data.energy=v[2]
        else: O[n].data.energy=0
    if f2: O['fill2'].location=f2[:3]; O['fill2'].data.energy=f2[3]
    else: O['fill2'].data.energy=0
    if alarm: O['alarm'].location=alarm[:3]; O['alarm'].data.energy=alarm[3]
    else: O['alarm'].data.energy=0
    O['sun'].data.energy=3.6 if out else 0; bg.inputs[1].default_value=.85 if out else .1; O['sun'].rotation_euler=(math.radians(50),0,math.radians(sunz))
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=3; c.diffuse_bounces=2; c.transmission_bounces=2
