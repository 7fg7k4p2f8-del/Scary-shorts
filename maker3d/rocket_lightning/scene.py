"""The secret they kept from the crew (true story: Apollo 12, 14-24 November 1969). Metres, every set has its own x:
rocket in the clouds x=0 (base of the rocket z=0), launch pad x=2000, cockpit x=4000, Mission Control x=5000, Moon x=6000, sky over the ocean x=8000. Camera looks along +y."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP,cv2
from contextlib import contextmanager
from PIL import Image,ImageDraw,ImageFont
from faces import *
pi=math.pi; TMP='/tmp/r7'; s=reset(); s.cycles.transparent_max_bounces=24; B=box; O={}; SETS={}; g_=np.random.default_rng(8); PX,KX,MX,LX,SX=2000.,4000.,5000.,6000.,8000.
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
def tube(P,r,m,par=None,n=10): P=[Vector(p) for p in P]; [rod(a,b,r,m,par,n=n) for a,b in zip(P,P[1:])]
class Bx:
    def __init__(s): s.v=[]; s.f=[]
    def __call__(s,x0,x1,y0,y1,z0,z1):
        n=len(s.v); s.v+=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; s.f+=[tuple(n+i for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    def beam(s,p,q,w):
        p,q=Vector(p),Vector(q); d=(q-p).normalized(); a=d.orthogonal().normalized()*w; b=d.cross(a).normalized()*w; n=len(s.v); s.v+=[tuple(e+i*a+j*b) for e in(p,q) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; s.f+=[tuple(n+i for i in f) for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))]
    def out(s,m,par=None): return new('bx',s.v,s.f,m,par=par)
def quad(w,h,m,par=None):
    o=new('q',[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,par=par); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return o
def lathez(P,ms,par=None,n=64,sec=None):      # profile (radius,z) round the z axis; sec(i,j)->material index
    v=[(r*math.cos(2*pi*j/n),r*math.sin(2*pi*j/n),z) for r,z in P for j in range(n)]; o=new('lz',v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)],ms[0],True,par); [o.data.materials.append(m) for m in ms[1:]]
    if sec: o.data.polygons.foreach_set('material_index',[sec(i,j) for i in range(len(P)-1) for j in range(n)])
    q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.5; return o
def text(t,x,y,z,size,m,rot,par=None,ext=.01,vert=False):
    c=bpy.data.curves.new('t','FONT'); c.body='\n'.join(t) if vert else t; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.85; c.materials.append(m); o=bpy.data.objects.new('t',c); o.location=(x,y,z); o.rotation_euler=rot; o.parent=par; s.collection.objects.link(o); return o
def light(kind,p,e,c,r=.05,par=None): l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); o.location=p; s.collection.objects.link(o); o.parent=par; return o
def glassmat(n,gl=.05,tint='#ffffff'):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=hx(tint); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.18; k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY_ADD'; k.inputs[1].default_value=.55; k.inputs[2].default_value=gl; L(lw.outputs[1],k.inputs[0]); lp=nt.nodes.new('ShaderNodeLightPath'); q=nt.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; L(k.outputs[0],q.inputs[0]); L(lp.outputs[0],q.inputs[1]); x=nt.nodes.new('ShaderNodeMixShader'); L(q.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); return m
def picmat(n,arr,em=1.,rough=.35,dif=.5):      # printed or glowing picture from an RGB array
    f=f'{TMP}/{n}.png'; cv2.imwrite(f,arr[...,::-1]); m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; I=nt.nodes['Principled BSDF'].inputs; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(dif,dif,dif,1); nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(x.outputs[2],I['Base Color']); nt.links.new(t.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=em; I['Roughness'].default_value=rough; return m
# ---------- clouds, smoke and fire: glowing see-through pictures that face the camera
FL=[]      # strengths that follow the lightning
def blob(n=384,sx=.34,sy=.30,rough=.9,seed=1):
    g=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n]/n-.5; z=sum(cv2.resize(g.normal(size=(k,k)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)*w for k,w in((5,1),(11,.7),(23,.45),(60,.28),(120,.12))); r=np.sqrt((x/sx)**2+(y/sy)**2)+rough*.25*z; return np.clip(1.25-r,0,1)**.8*np.clip((.49-np.hypot(x,y))/.12,0,1),z
def puffmat(n,lo,hi,dens,seed,em=1.,flash=True,**k):
    a,z=blob(seed=seed,**k); N_=len(a); y=np.linspace(1,0,N_)[:,None]; t=np.clip(.25+.55*y+.22*z-.15*a,0,1)[...,None]; c=(np.float32(hx(lo,1)[:3])*(1-t)+np.float32(hx(hi,1)[:3])*t)*255; f=f'{TMP}/{n}.png'; cv2.imwrite(f,np.dstack([c[...,::-1],a*255*dens]).clip(0,255).astype('u1'))
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); e=nt.nodes.new('ShaderNodeEmission'); L(i.outputs[0],e.inputs[0]); e.inputs[1].default_value=em; T=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeMixShader'); L(i.outputs[1],x.inputs[0]); L(T.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); flash and FL.append((e,em)); return m
CL=[puffmat(f'cl{i}','#2a323c','#7c8996',.85,i+1,.8) for i in range(4)]; WH=[puffmat(f'wh{i}','#8a7f78','#efe6da',.9,i+11,.9) for i in range(3)]; FI=[puffmat(f'fi{i}','#ff6a10','#ffe9a8',.9,i+21,5.,False,rough=.7) for i in range(3)]; SUNC=[puffmat(f'sc{i}','#8fb0d0','#ffffff',.8,i+31,1.0,False) for i in range(3)]; PLA=[puffmat(f'pl{i}','#ff3c08','#ffc070',.55,i+41,4.,False,rough=.6) for i in range(2)]
PUFFS=[]
def puff(x,y,z,w,h,m,par=None): o=quad(w,h,m,par); o.location=(x,y,z); o.visible_shadow=False; o.visible_diffuse=False; PUFFS.append(o); return o
# ---------- materials
white=mat('white','#dedbd2',.42,'#cfccc4',.15,.0); black=mat('black','#101114',.5); steel=mat('steel','#9a9c9e',.3,'#7b7c7e',5,.05,metal=1); dark=mat('dark','#121417',.5); rub=mat('rub','#1b1c1f',.75,'#242528',30,.15); towr=mat('towr','#8c2f1e',.6,'#6b2418',.3,.05); conc=mat('conc','#6d6b66',.85,'#575550',.2,.2,2); redp=mat('redp','#a01c18',.4); bolt=mat('bolt','#dfe6ff',.5,emit=90); engb=mat('engb','#3a3532',.35,metal=1)
# ---------- the rocket, 110 m high
RP=[(4.9,0),(5.05,3),(5.05,11),(5.05,18),(5.05,24),(5.05,33),(5.05,42),(5.05,47),(5.05,49.5),(5.05,60),(5.05,64),(5.05,67),(3.32,75),(3.32,80),(3.32,85),(3.32,86.5),(1.96,95),(1.96,98.5),(1.96,102),(.42,105.3),(.3,105.6)]
BLK={1:(0,1,2,3),3:(0,2),5:(1,3),6:(0,1,2,3),7:(1,3),10:(0,2),12:(0,2),14:(1,3)}
def rocket(name):
    with part(name):
        g=O[name]=group(name); lathez(RP,[white,black,steel],g,64,lambda i,j:2 if i in(17,18) else 1 if i in BLK and (j//8)%4 in BLK[i] and (i in(3,5,7,10,12,14) or i==6 and (j//8)%2) else 0)
        b=Bx(); b.beam((.6,.6,105),(.2,.2,112),.07); b.beam((-.6,-.6,105),(-.2,-.2,112),.07); b.beam((.6,-.6,105),(.2,-.2,112),.07); b.beam((-.6,.6,105),(-.2,.2,112),.07); [b.beam((-.5,-.5,z),(.5,.5,z),.05) for z in(106,108,110)]; b.out(white,g); lathez([(.34,111.5),(.34,116),(.05,118)],[white],g,20)
        for a in range(4):
            c,t=math.cos(a*pi/2+pi/4),math.sin(a*pi/2+pi/4); lathez([(2.0,-1.),(2.0,1.),(.2,8.)],[white],g,24).location=(c*4.9,t*4.9,0); f=new('fin',[(c*6.3+t*.12,t*6.3-c*.12,0),(c*9.2+t*.12,t*9.2-c*.12,-1.5),(c*9.2+t*.12,t*9.2-c*.12,1.),(c*6.3+t*.12,t*6.3-c*.12,5),(c*6.3-t*.12,t*6.3+c*.12,0),(c*9.2-t*.12,t*9.2+c*.12,-1.5),(c*9.2-t*.12,t*9.2+c*.12,1.),(c*6.3-t*.12,t*6.3+c*.12,5)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)],white,par=g)
        for x,y in((0,0),(3.3,3.3),(-3.3,3.3),(3.3,-3.3),(-3.3,-3.3)): lathez([(.7,0),(1.,-1.5),(1.85,-5.)],[engb],g,28).location=(x,y,0)
        for a in(-pi/2-.35,-pi/2+.95): r=5.13; text('USA',r*math.cos(a),r*math.sin(a),36.5,3.6,redp,(pi/2,0,a+pi/2),g,.02,True)
rocket('rk')
with part('flame'):      # fire of five engines: hot core, orange plume, smoke far below
    g=O['rk']
    for i in range(16): t=i/15; puff(g_.uniform(-.6,.6),-6.2,-8-62*t,11+7*t+2*math.sin(i),16+6*t,FI[i%3],g)
    hot=mat('hot','#fff1c8',.5,emit=26); lathez([(4.3,-5),(4.6,-12),(3.2,-26),(.4,-46)],[hot],g,24)
with part('trail'):
    for i in range(26): t=i/25; puff(g_.uniform(-3,3)*(1+2*t),2+g_.uniform(-3,3),-75-190*t,22+34*t,26+26*t,WH[i%3],O['rk'])
with part('clouds'):
    for i in range(70): d=g_.uniform(70,420); puff(g_.uniform(-.75,.75)*(190+d),d,g_.uniform(-.9,1.1)*(190+d),g_.uniform(90,190),g_.uniform(70,130),CL[i%4])
with part('cfront'): [puff(x,y,z,w,w*.7,CL[i%4]) for i,(x,y,z,w) in enumerate(((-52,-48,-52,70),(48,-40,-70,80),(60,-50,96,70),(-60,-30,120,90)))]
def jag(p,q,n,amp,g):
    P=[Vector(p),Vector(q)]
    for _ in range(n):
        Q=[P[0]]
        for a,b in zip(P,P[1:]): d=(b-a).length; m=(a+b)/2+Vector(g.normal(size=3)*(1,.35,.55))*d*amp; Q+=[m,b]
        P=Q
    return P
def mkbolt(name,ps,seed,r=.5):
    g=np.random.default_rng(seed)
    with part(name):
        b=Bx()
        for p,q in ps:
            P=jag(p,q,6,.15,g); [b.beam(a,c,r) for a,c in zip(P,P[1:])]
            for k in g.choice(np.arange(6,len(P)-14),5,replace=False): e=P[k]+Vector((g.choice([-1,1])*g.uniform(18,46),g.uniform(-5,16),-g.uniform(18,50))); R_=jag(P[k],e,4,.17,g); [b.beam(a,c,r*.42) for a,c in zip(R_,R_[1:])]
        b.out(bolt); light('POINT',(ps[0][1][0]+8,-22,ps[0][1][2]+4),9e5,'#c9d6ff',3); light('POINT',(-30,-50,60),5e5,'#c9d6ff',5)
mkbolt('bolt1',[((-34,18,235),(.5,0,117)),((3.5,-4,-6),(26,-4,-190))],3,.75); mkbolt('bolt2',[((52,10,230),(.5,0,117)),((-4,-4,-6),(-36,0,-190))],9,.7); mkbolt('bolt3',[((-90,160,260),(-60,170,-160))],12,.6)
# ---------- launch pad
with part('pad'):
    P_=PX; B(P_-400,P_+400,-250,500,-9.,-8.,mat('gras','#3a4030',.95,'#2a2f24',.02,.1),0); B(P_-45,P_+45,-40,40,-9,-4,conc,1.); b=Bx(); x0,x1,y0,y1=P_+13,P_+23,-3,7; Z=list(range(-4,122,7))
    for a in(x0,x1):
        for c in(y0,y1): b.beam((a,c,-4),(a,c,122),.42)
    for z,w in zip(Z,Z[1:]):
        for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): b.beam((*p,z),(*q,z),.3); b.beam((*p,z),(*q,w),.2); b.beam((*q,z),(*p,w),.2)
    for z in(24,45,66,84,99): b.beam((x0,1,z),(x0-5.5,-1.5,z),.7); b.beam((x0,3,z+2),(x0-5.5,.5,z),.3)
    b.beam((x0+5,2,122),(x0+5,2,136),.3); b.beam((x0-8,2,128),(x1+5,2,128),.6); b.out(towr); B(P_-22,P_+26,-20,22,-4,-1.5,towr,.3)
    for i in range(46): a=g_.uniform(-1,1); puff(P_+a*85,g_.uniform(-34,30),-4+g_.uniform(0,15)*(1.25-abs(a)),g_.uniform(26,44),g_.uniform(20,32),WH[i%3])
    for i in range(12): puff(P_+g_.uniform(-14,14),-24,-3+g_.uniform(-3,5),18,14,FI[i%3])
    for i in range(40): d=g_.uniform(200,420); puff(P_+g_.uniform(-.8,.8)*(150+d),d,g_.uniform(20,340),150,100,CL[i%4])
# ---------- cockpit: crew sits at y=0 looking at the panel (y=-.78)
def pfont(z): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z)
mono=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',z)
def panelart(W=2400,H=1100):
    g=np.random.default_rng(2); im=Image.new('RGB',(W,H),'#68716d'); d=ImageDraw.Draw(im); x=14
    words='FUEL CELL|MAIN BUS|AC INV|GLY PUMP|H2 HTR|O2 FAN|VHF AM|S BAND|RCS IND|CMD PROP|SPS GAUGE|TLM IN|GIMBAL|BMAG|EMS|CABIN FAN|SUIT TEMP|BAT CHG|XLUNAR|CAUTION|PITCH|ROLL|YAW|LOGIC'.split('|')
    while x<W-60:
        w=int(g.integers(150,300)); y=14
        while y<H-60:
            h=int(g.integers(110,210)); k=g.integers(0,10); d.rounded_rectangle((x,y,x+w-10,y+h-10),8,outline='#aeb8b2',width=3); d.text((x+w/2,y+16),words[g.integers(len(words))],'#e4ebe4',pfont(17),'mm')
            if k<7:
                n=max(2,w//52)
                for i in range(n): cx=x+(i+.5)*(w-10)/n; cy=y+h*.56; d.ellipse((cx-16,cy-16,cx+16,cy+16),fill='#2d3230',outline='#9aa49e',width=2); u=-1 if g.random()<.7 else 1; d.line((cx,cy,cx,cy+u*26),'#1c1f1e',13); d.line((cx-2,cy,cx-2,cy+u*26),'#e6eae6',7); d.text((cx,y+h-24),'ON' if i%2 else 'AUTO','#d6ddd6',pfont(11),'mm')
            elif k<9:
                for i in range(max(1,w//90)): cx=x+(i+.5)*(w-10)/max(1,w//90); cy=y+h*.58; r=min(38,h*.3); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#0d0f0f',outline='#c4ccc6',width=3); a=g.uniform(-2.4,.4); [d.line((cx+r*.75*math.cos(b),cy+r*.75*math.sin(b),cx+r*.92*math.cos(b),cy+r*.92*math.sin(b)),'#dfe6df',2) for b in np.linspace(-3.6,.5,9)]; d.line((cx,cy,cx+r*.75*math.cos(a),cy+r*.75*math.sin(a)),'#ffb347',4)
            else: d.rectangle((x+16,y+34,x+w-26,y+h-24),fill='#0a0c0b',outline='#c4ccc6',width=3); [d.rectangle((x+28+i*26,y+h-34-g.integers(10,max(12,h-80)),x+40+i*26,y+h-34),fill='#d7dfd6') for i in range((w-60)//26)]
            y+=h
        x+=w
    a=np.array(im).astype('f4'); n=cv2.GaussianBlur(g.normal(size=(H,W)).astype('f4'),(0,0),6); a*=(1+.06*n/n.std())[...,None]; return a.clip(0,255).astype('u1')
WN=['BMAG 1 TEMP','PITCH GMBL 1','CO2 PP HI','FC BUS DISCONNECT','FUEL CELL 1','FUEL CELL 2','FUEL CELL 3','INV 1 TEMP HI','AC BUS 1','AC BUS 1 OVERLOAD','MN BUS A UNDERVOLT','MN BUS B UNDERVOLT','AC BUS 2','AC BUS 2 OVERLOAD','CMC','ISS','O2 FLOW HI','SUIT COMPRESSOR','GLYCOL TEMP LOW','C/W']
def warnart(on):
    im=Image.new('RGB',(1000,760),'#4b524f'); d=ImageDraw.Draw(im)
    for i,w in enumerate(WN):
        x,y=18+(i%4)*242,18+(i//4)*146; l=i in on; c=('#ff3a1c' if i in(14,15,19) else '#ffb02a') if l else '#2c2a24'; d.rounded_rectangle((x,y,x+232,y+136),8,fill=c,outline='#15181a',width=6); q=w.split(' ') ; q=[q[0]] if len(q)==1 else [' '.join(q[:-1]),q[-1]]; [d.text((x+116,y+68+(k-(len(q)-1)/2)*42),t,'#1a0f04' if l else '#5c5a50',pfont(34 if len(t)<10 else 27),'mm') for k,t in enumerate(q)]
    return np.array(im)
WON={3,4,5,6,8,9,10,11,12,13,15,19}; PAN=picmat('pan',panelart(),.16,.45,.55); W1=picmat('w1',warnart(WON),1.5,.35,.3); W0=picmat('w0',warnart(set()),.1,.35,.5)
def ballart():
    im=Image.new('RGB',(1024,512),'#d9dcd8'); d=ImageDraw.Draw(im); d.rectangle((0,256,1024,512),fill='#16181b')
    for i in range(0,1024,43): d.line((i,0,i,256),'#2a2d30',3); d.line((i,256,i,512),'#c9ccc8',3)
    for j in range(0,512,43): d.line((0,j,1024,j),'#2a2d30' if j<256 else '#c9ccc8',3)
    d.rectangle((0,0,1024,60),fill='#b3201a'); d.rectangle((0,452,1024,512),fill='#b3201a'); d.line((0,256,1024,256),'#ffcf3a',9); return np.array(im)
BA=picmat('ba',ballart(),.3,.3,.7); panm=mat('panm','#68716d',.5,'#5b6460',4,.03); knob=mat('knob','#c9ccca',.3,metal=.6); visor=glassmat('visor',.03)
with part('cock'):      # wall behind the crew, seats, side walls with lockers and a window
    c=KX; wal=mat('cwal','#5d6660',.7,'#4a524d',3,.1,20); B(c-1.7,c+1.7,.75,.85,-.2,2.6,wal,0); B(c-1.7,c+1.7,-1,.85,2.3,2.4,wal,0); [B(c+a,c+b,-1,.85,-.2,2.4,wal,0) for a,b in((-1.75,-1.65),(1.65,1.75))]
    for i in range(7):
        for j in range(4): B(c-1.55+i*.45,c-1.15+i*.45,.68,.77,.35+j*.5,.80+j*.5,panm,.02); B(c-1.40+i*.45,c-1.30+i*.45,.66,.69,.56+j*.5,.58+j*.5,dark,.004)
    for i in range(6): tube([(c-1.5+i*.55,.66,2.25),(c-1.5+i*.55+.1,.60,1.9),(c-1.3+i*.55,.64,1.5)],.018,rub)
    for x in(-.66,0,.66): B(c+x-.24,c+x+.24,.22,.32,.3,1.5,mat('seat','#8a8468',.85,'#77715a',20,.2),.04); B(c+x-.15,c+x+.15,.17,.28,1.28,1.62,mat('seat','#8a8468',.85),.04); [rod((c+x+d,.28,.2),(c+x+d,.28,1.75),.018,steel) for d in(-.27,.27)]
with part('panel'):
    g=O['panel']=group('panel',(KX,-.80,1.28)); o=quad(2.4,1.1,PAN,g); o.rotation_euler=(0,0,pi); o.location=(0,0,.0); B(-1.25,1.25,-.1,-.01,-.6,.62,panm,.02,g)
    for x in(-.72,.12): o=ball(x,.01,.10,.085,BA,par=g,n=48); uvs=o.data.uv_layers.new(); [setattr(uvs.data[l],'uv',(((math.atan2(o.data.vertices[o.data.loops[l].vertex_index].co.y,o.data.vertices[o.data.loops[l].vertex_index].co.x)/(2*pi))%1),o.data.vertices[o.data.loops[l].vertex_index].co.z/.17+.5)) for l in range(len(o.data.loops))]; O[f'adi{int(x>0)}']=o; tube([(x+.10*math.cos(a),.03,.10+.10*math.sin(a)) for a in np.linspace(0,2*pi,33)],.014,dark,g); tube([(x-.05,.099,.10),(x-.015,.102,.10),(x,.102,.085),(x+.015,.102,.10),(x+.05,.099,.10)],.003,mat('yel','#ffcc22',.4,emit=1.5),g,8)
    g2=np.random.default_rng(5)
    for i in range(90): x,z=g2.uniform(-1.15,1.15),g2.uniform(-.5,.5); (min(abs(x+.72),abs(x-.12))>.14 or abs(z-.1)>.14) and (abs(x+.28)>.24 or abs(z-.22)>.2) and (rod((x,0,z),(x,.03,z+g2.choice([-.012,.012])),.0045,knob,g,n=8),)
for n,m in(('w1',W1),('w0',W0)):
    with part(n): o=quad(.42,.32,m,O['panel']); o.location=(-.28,.012,.22); o.rotation_euler=(0,0,pi)
WL=[]
with part('w1'): WL.append(light('AREA',(-.28,.03,.22),0,'#ff8a2a',par=O['panel']))
# the switch, built big enough for a close-up (real size), at its own place on the right of the panel
def labelart(ls,W=400,H=560):
    im=Image.new('RGB',(W,H),'#66706b'); d=ImageDraw.Draw(im); d.rounded_rectangle((16,16,W-16,H-16),14,outline='#c9d2cb',width=5); [d.text((W/2,y),t,'#f1f5ee',pfont(z),'mm') for t,y,z in ls]; return np.array(im)
with part('swp'):
    g=O['swp']=group('swp',(KX-.70,-.79,1.33)); B(-.5,.5,-.06,0,-.5,.5,panm,.0,g); o=quad(.16,.224,picmat('scep',labelart([('SCE',60,74),('NORMAL',150,46),('AUX',470,74)]),.10,.5,.55),g); o.rotation_euler=(0,0,pi); o.location=(0,.002,0)
    for k,(x,a,b) in enumerate(((-.17,'CABIN FAN','ON'),(.17,'TLM IN','HIGH'),(-.34,'AC INV','OFF'),(.34,'H2 HTR','AUTO'))): o=quad(.16,.224,picmat(f'sp{k}',labelart([(a,60,46),('ON',150,40),(b,470,46)]),.06,.5,.5),g); o.rotation_euler=(0,0,pi); o.location=(x,.002,0)
    for x in(-.17,.17,-.34,.34): cyl_=lathez([(.0,0),(.017,0),(.017,.008),(.011,.012),(.0,.012)],[knob],g,24); cyl_.rotation_euler=(-pi/2,0,0); cyl_.location=(x,.002,.0); rod((x,.01,0),(x,.052,.018),.0055,knob,g,r2=.008)
    for x in(-.034,.034): tube([(x,.0,.042),(x,.040,.036),(x,.046,0),(x,.040,-.036),(x,.0,-.042)],.0045,steel,g)
    q=lathez([(.0,0),(.018,0),(.018,.008),(.012,.012),(.0,.012)],[knob],g,24); q.rotation_euler=(-pi/2,0,0); q.location=(0,.002,0); O['tog']=t=group('tog',(0,.008,0)); t.parent=g; rod((0,0,0),(0,.050,0),.0065,knob,t,r2=.010)
# ---------- Mission Control: people sit at y=0 and y=2.1 behind consoles, big screen at y=-6
CHS='0123456789ABCDEF?#%*/+-'
def scrart(bad,seed,W=520,H=400):
    g=np.random.default_rng(seed); im=Image.new('RGB',(W,H),'#06110c' if not bad else '#0a1210'); d=ImageDraw.Draw(im); c='#a9ffcf' if not bad else '#d8ffe8'
    if not bad:
        d.text((16,10),['CSM ELECTRICAL','GUIDANCE','BOOSTER','TRAJECTORY'][seed%4]+'  GET 00:00:3%d'%seed,c,mono(24)); [d.text((16+(j%2)*256,52+(j//2)*34),f'{["FC","BUS","AMP","VDC","TMP","O2"][j%6]}{j%3+1} {g.uniform(20,32):6.1f}',c,mono(22)) for j in range(20)]
    else:
        for j in range(11): d.text((10,8+j*35),''.join(CHS[k] if g.random()<.86 else ' ' for k in g.integers(0,len(CHS),33)),c if g.random()<.8 else '#ff8f6a',mono(25))
        a=np.array(im); 
        for y in g.integers(0,H-30,7): a[y:y+g.integers(6,26)]=np.roll(a[y:y+1].repeat(1,0),0,1) if g.random()<.3 else np.roll(a[y:y+26],int(g.integers(-90,90)),1)[:len(a[y:y+g.integers(6,26)])] if False else a[y:y+1]*.6
        im=Image.fromarray(a)
    a=np.array(im).astype('f4'); a[::3]*=.72; return cv2.GaussianBlur(a,(0,0),.8).clip(0,255).astype('u1')
def frontart(kind):
    im=Image.new('RGB',(1600,640),'#06121f'); d=ImageDraw.Draw(im)
    if kind=='ok':
        [d.line((x,0,x,640),'#123a4c',2) for x in range(0,1600,80)]; [d.line((0,y,1600,y),'#123a4c',2) for y in range(0,640,80)]; P=[(100+i*14,560-430*(1-math.exp(-i/34))) for i in range(100)]; d.line(P,'#ffd24a',7); d.text((1180,560),'00:00:36',(130,255,190),mono(70),'mm')
    else: g=np.random.default_rng(3); [d.text((20,10+j*62),''.join(CHS[k] for k in g.integers(0,len(CHS),48)),'#9fe8d0' if g.random()<.7 else '#ff7a50',mono(54)) for j in range(10)]
    return np.array(im)
cons=mat('cons','#7d8a7e',.5,'#6c796d',3,.05); des=mat('des','#a9a795',.5); carp=mat('carp','#3b3c3a',.95,'#31322f',20,.2); wl=mat('mwl','#55584f',.8,'#4b4e46',2,.05)
def console(x,y,k,par=None):
    B(x-.62,x+.62,y-.95,y-.42,0,.74,cons,.02); B(x-.64,x+.64,y-1.0,y-.30,.72,.77,des,.015); new('hood',[(x+a,y+b,c) for a in(-.62,.62) for b,c in((-1.0,.77),(-.58,.77),(-.68,1.10),(-1.0,1.10))],[(0,1,2,3),(7,6,5,4),(1,5,6,2),(3,2,6,7),(0,3,7,4)],cons)
    for i in range(14): B(x-.58+i*.085,x-.52+i*.085,y-.56,y-.50,.765,.782,mat(f'kb{i%4}',('#d9d4c0','#c24a34','#d9d4c0','#5f8a6a')[i%4],.4,emit=.25),.004)
SCR=[]
with part('mc'):
    c=MX; B(c-8,c+8,-7,6,-.1,0,carp,0); B(c-8,c+8,4.6,4.7,0,3.6,wl,0); [B(c+a,c+b,-7,5,0,3.6,wl,0) for a,b in((-6.1,-6),(6,6.1))]; B(c-8,c+8,-7,6,3.5,3.6,mat('ceil','#8a8b84',.9),0); B(c-6,c+6,-6.3,-6.2,0,3.6,mat('fw','#23282a',.8),0)
    for i,x in enumerate((-2.9,-1.45,0,1.45,2.9)): console(c+x,0,i); console(c+x+.3,2.2,i+5)
    for i in range(6):
        g=np.random.default_rng(i); im=Image.new('RGB',(520,520),('#d9d3bd','#27424e','#c9cdb8')[i%3]); d=ImageDraw.Draw(im); [d.line([(20+k*12,260+120*math.sin(k/9+q*1.3)*g.uniform(.9,1.1)) for k in range(41)],('#a83a22','#3a6a58','#e2c25a')[q],6) for q in range(3)]; [d.rectangle((20,30+q*24,20+g.integers(80,420),40+q*24),fill='#55584f') for q in range(3)]; o=quad(1.3,1.3,picmat(f'map{i}',np.array(im),.22,.8,.6)); o.location=(c-4.55+i*1.9,4.57,1.85)
    for x in(-3.4,-1.1,1.2,3.5):
        for y in(-2.5,0,2.4): B(c+x-.6,c+x+.6,y-.15,y+.15,3.46,3.5,mat('tubel','#f2ffe9',.5,emit=9),0)
    for x,y in((.42,-.44),(-.95,-.44),(1.9,-.44)): lathez([(.0,0),(.036,0),(.042,.09),(.036,.09),(.03,.01)],[mat('mug','#e0ddd2',.3)],None,24).location=(c+x,y,.77)
for bad in(0,1):
    with part('sb' if bad else 'sok'):
        for i,x in enumerate((-2.9,-1.45,0,1.45,2.9)):
            for yy,dx in((0,0),(2.2,.3)):
                for k,a in enumerate((-.30,.30)): m=picmat(f'sc{bad}{i}{k}',scrart(bad,i*2+k+1),1.5,.2,.2) if yy==0 else bpy.data.materials[f'sc{bad}{i}{k}']; o=new('sc',[(MX+x+dx+a+w,yy-.571-.10*v/.33,.77+v) for w,v in((.25,.03),(-.25,.03),(-.25,.305),(.25,.305))],[(0,1,2,3)],m); u=o.data.uv_layers.new(); [setattr(u.data[q],'uv',t) for q,t in enumerate(((0,0),(1,0),(1,1),(0,1)))]
        o=quad(8.4,3.0,picmat(f'fr{bad}',frontart('bad' if bad else 'ok'),1.3,.4,.1)); o.location=(MX,-6.15,2.0); o.rotation_euler=(0,0,pi)
# ---------- Moon
LGOLD=mat('gold','#c98a2c',.3,'#8f5d18',6,.5,14,metal=.9); LMG=mat('lmg','#8b8f90',.5,'#75797a',2,.05); regm=mat('reg','#8b8781',.95,'#6f6c67',.35,.7,3)
with part('moon'):
    n=150; x=np.linspace(-70,70,n); y=np.linspace(-16,160,n); X,Y=np.meshgrid(x,y); g=np.random.default_rng(4); Z=sum(cv2.resize(g.normal(size=(k,k)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)*w for k,w in((7,.9),(20,.25),(60,.06)))*np.clip((np.hypot(X,Y)-6)/30,.05,1)
    for _ in range(70): a,b,r=g.uniform(-60,60),g.uniform(6,140),g.uniform(.8,5); d=np.hypot(X-a,Y-b)/r; Z+=np.where(d<1,-.28*r*(1-d*d),.10*r*np.exp(-(d-1)*3))
    new('moon',np.stack([X+LX,Y,Z],2).reshape(-1,3),[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)],regm,True)
    for _ in range(60): r=g.uniform(.05,.28); ball(LX+g.uniform(-9,9),g.uniform(0,30),0,r,regm,(1,1,.7),n=10)
    c=(LX+3.6,13.); lathez([(.3,1.2),(2.1,1.2),(2.1,2.8),(.3,2.8)],[LGOLD],None,8).location=(*c,0); lathez([(.6,2.8),(1.5,3.1),(1.55,4.6),(.9,5.5),(.1,5.6)],[LMG],None,9).location=(*c,0); B(c[0]-.5,c[0]+.5,c[1]-1.9,c[1]-1.2,3.1,4.2,LMG,.1); [B(c[0]+x-.22,c[0]+x+.22,c[1]-1.62,c[1]-1.55,4.3,4.75,black,.02) for x in(-.65,.65)]; rod((*c,5.5),(c[0]+.6,c[1],6.4),.04,steel)
    for a in range(4): q=a*pi/2+pi/4; e=(c[0]+4*math.cos(q),c[1]+4*math.sin(q),.1); rod((c[0]+2*math.cos(q),c[1]+2*math.sin(q),2.6),e,.09,LGOLD); rod((c[0]+2*math.cos(q),c[1]+2*math.sin(q),1.3),e,.06,LGOLD); lathez([(.05,.2),(.45,.1),(.45,0)],[LGOLD],None,20).location=(e[0],e[1],-.05)
# ---------- capsule, parachutes, ocean
with part('cap'):
    g=O['cap']=group('cap'); cm=mat('cm','#a8a196',.35,'#7d7266',2.,.05,12,metal=.7); cb=mat('cmb','#3a2d24',.7,'#241b15',2,.2); lathez([(.5,3.2),(.62,3.1),(1.95,.35),(1.95,.15)],[cm],g,48); lathez([(1.95,.15),(1.8,-.10),(1.1,-.35),(.01,-.45)],[cb],g,48); [B(x-.16,x+.16,-1.35,-1.2,1.4,1.75,black,.03,g,rot=(-.45,0,0)) for x in(-.45,.45)]
with part('plasma'):
    for i in range(26): t=i/25; puff(g_.uniform(-.5,.5)*(1+t),-.6+1.5*t,-.9+10.5*t,5.2-1.4*t,4.6,PLA[i%2],O['cap'])
    lathez([(.1,-.75),(1.3,-.62),(2.15,-.15),(2.3,.4)],[mat('hotb','#ffc27a',.5,emit=14)],O['cap'],40)
org=mat('org','#e0501c',.75,emit=.38); cwh=mat('cwh','#e9e4d8',.75,emit=.30)
with part('sm'): lathez([(1.95,-.15),(1.95,-7.6),(.3,-7.6)],[mat('smm','#b9bcbe',.35,'#a5a8aa',1,.02,metal=.6)],O['cap'],48); lathez([(.5,-7.5),(.7,-8.4),(1.25,-10.6)],[engb],O['cap'],36); [B(-.5,.5,-2.02,-1.90,a,a+.06,black,.01,O['cap']) for a in(-2.,-5.)]; B(.55,1.15,-1.86,-1.6,-3.6,-3.0,steel,.05,O['cap'])
with part('packs'):      # the three packed parachutes under the nose cover
    for k in range(3): a=-pi/2+(k-1)*1.02; q=group('pk',(.60*math.cos(a),.60*math.sin(a),2.62)); q.parent=O['cap']; q.rotation_euler=(0,0,a+pi/2); B(-.30,.30,-.27,.10,-.36,.40,(org,cwh,org)[k],.11,q,5); [B(-.32,.32,-.285,-.265,z-.03,z+.03,dark,.005,q) for z in(-.16,.2)]; B(-.05,.05,-.29,-.26,-.3,.36,dark,.005,q)
with part('arcs'):
    b=Bx(); g=np.random.default_rng(6)
    for k in range(7):
        a=-pi/2+(k-3)*.42; P=jag((.66*math.cos(a),.66*math.sin(a)-.12,3.25),(1.55*math.cos(a+.2),1.55*math.sin(a+.2)-.12,1.1),4,.16,g); [b.beam(p_,q_,.011) for p_,q_ in zip(P,P[1:])]
    b.out(mat('arcm','#a9c0ff',.5,emit=30),O['cap'])
with part('earth'): ball(SX-420,2100,-1950,1900,mat('eart','#12406e',.5,'#e6edf2',.0011,0,emit=.0,detail=9),n=96)
def canopy(x,y,z,tx,ty):
    g=group('can',(x,y,z)); g.parent=O['cap']; g.rotation_euler=(tx,ty,0); n=48; P=[(12.2*math.cos(a)*(1+.0),8.6*math.sin(a)) for a in np.linspace(-.10,pi/2*.985,12)]; V=[(r*(1+.035*abs(math.sin(j*pi*16/n)))*math.cos(2*pi*j/n),r*(1+.035*abs(math.sin(j*pi*16/n)))*math.sin(2*pi*j/n),h) for r,h in P for j in range(n)]; o=new('cano',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(11) for j in range(n)],org,True,g); o.data.materials.append(cwh); o.data.polygons.foreach_set('material_index',[int((j//3)%2==(0 if i<7 else 1)) for i in range(11) for j in range(n)]); return g
with part('chutes'):
    bpy.context.view_layer.update(); L_=Bx()
    for x,y,z,tx,ty in((-11.5,3,40,.05,-.34),(11.5,2,41,.05,.34),(0,-9,43,.30,0)):
        g=canopy(x,y,z,tx,ty); M_=Matrix.Translation((x,y,z))@g.rotation_euler.to_matrix().to_4x4()
        for j in range(0,48,3): L_.beam((0,0,3.2),M_@Vector((12.2*math.cos(2*pi*j/48),12.2*math.sin(2*pi*j/48),-.9)),.028)
    L_.out(mat('line','#d9d4c8',.8),O['cap'])
with part('sea'):
    B(SX-4000,SX+4000,-800,6000,-400.5,-400,mat('sea','#16415c',.18,'#0f3048',.02,.5,.18),0); [puff(SX+g_.uniform(-1,1)*(300+d*.5),d,-400+g_.uniform(130,420)+d*.05,g_.uniform(180,420),g_.uniform(80,170),SUNC[i%3]) for i in range(26) for d in(g_.uniform(500,1700),)]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'folk.py')).read())
# ---------- light and camera
for k_ in('fill','key','rim'): O[k_]=area(0,0,0,.6,.6,0,'#ffffff'); O[k_].visible_glossy=False
SUN=sun((0,0,0),.1,'#ffffff',.02)
nt=s.world.node_tree; nt.nodes.clear(); L_=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L_(tc.outputs['Generated'],sp.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L_(sp.outputs[2],mr.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); L_(mr.outputs[0],rp.inputs[0]); RE=rp.color_ramp.elements; RE[0].position=.42; RE[1].position=.85; bg=nt.nodes.new('ShaderNodeBackground'); L_(rp.outputs[0],bg.inputs[0]); ow=nt.nodes.new('ShaderNodeOutputWorld'); L_(bg.outputs[0],ow.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.03; cam.clip_end=9000
def at(o,p,t,roll=0): o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
ALL=list(dict.fromkeys(o for v in SETS.values() for o in v))
def go(parts,cam_,ppl=(),place={},sky=('#39434e','#56626e',.8),sun_=(0,(0,0,1),'#ffffff'),area_={},exp=0,f=0,foc=None,roll=0,flash=1.,warn=0,tog=1,adi=(0,0,0)):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=foc or (Vector(p)-Vector(t)).length; s.view_settings.exposure=exp
    vis=set(o for n in list(parts)+[q[0] for q in ppl] for o in SETS[n])
    for o in ALL: o.hide_render=o not in vis
    for n,x,y,z,r in ppl: O[n].location=(x,y,z); O[n].rotation_euler=(0,0,r)
    for n,q in place.items(): O[n].location=q[:3]; O[n].rotation_euler=q[3:6] if len(q)>3 else (0,0,0)
    bpy.context.view_layer.update()
    for o in PUFFS:
        if o in vis:
            w=o.parent.matrix_world if o.parent else Matrix(); d=w.inverted().to_3x3()@(Vector(p)-w@o.location); o.rotation_euler=(d.to_track_quat('-Y','Z')).to_euler()
    for e,k in FL: e.inputs[1].default_value=k*flash
    for o in WL: o.data.energy=warn; o.data.size=.4
    O['tog'].rotation_euler=(math.radians(28*tog),0,0)
    for k in('adi0','adi1'): O[k].rotation_euler=tuple(math.radians(v) for v in adi)
    SUN.data.energy=sun_[0]; SUN.data.color=hx(sun_[2])[:3]; at(SUN,sun_[1],(0,0,0)); RE[0].color=hx(sky[0]); RE[1].color=hx(sky[1]); bg.inputs[1].default_value=sky[2]*(flash if flash>1 else 1)
    for k in('fill','key','rim'):
        q=area_.get(k); O[k].data.energy=q[2] if q else 0; O[k].hide_render=not q
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3])[:3]; O[k].data.size=O[k].data.size_y=q[4] if len(q)>4 else .5
def render(path,w=810,spp=16): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.denoising_quality='HIGH' if spp>12 else 'FAST'; c.denoising_prefilter='FAST'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
