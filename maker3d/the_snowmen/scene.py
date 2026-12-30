"""The snowmen: log cabin in a snowy clearing, inside and outside, seven snowmen, the neighbour's door, the thing from the cellar. Metres.
Front wall at y=0 (outside is -y), room y 0..4.8. Cellar door in the back wall. Neighbour's door at x=NX."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; NX=80.; H2=math.pi/2
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
snow=mat('snow','#eef3fb',.75,'#dfe8f5',1.2,.35,22); snow2=mat('snow2','#f2f5fb',.7,'#dde6f2',5,.45,26); log=mat('log','#5a3a22',.75,'#8a5c36',3,.45,12,stretch=(.5,5,5)); logv=mat('logv','#5a3a22',.75,'#86592f',3,.45,12,stretch=(5,5,.5)); plank=mat('plank','#6e4a2c',.5,'#93663e',2.4,.22,14,stretch=(7,.7,7),coat=.12); wallm=mat('wallm','#6b4526',.65,'#94683e',2.2,.3,12,stretch=(.6,6,6)); wallS=mat('wallS','#63401f',.65,'#8d6238',2.2,.3,12,stretch=(6,.6,6))
door=mat('door','#2f5a52',.45,'#3a6b60',4,.15,20,stretch=(6,6,.6)); celm=mat('celm','#3a2416',.7,'#5a3a22',4,.4,14,stretch=(7,7,.6)); iron=mat('iron','#17181a',.45,metal=.7); stone=mat('stone','#6c675f',.9,'#928b80',3,.5,8); pine=mat('pine','#0f221b',.95,'#1d3a2c',3,.5); trunk=mat('trunk','#2a1d13',.9); coal=mat('coal','#050506',.35); carrot=mat('carrot','#e0621a',.6,'#c04c10',8,.2); twig=mat('twig','#2b1c10',.9,'#43301e',9,.4); warmw=mat('warmw','#ffb45c',.5,emit=5); burnt=mat('burnt','#040303',.95); paper=mat('paper','#d9c294',.85,'#b99a66',4,.1); ink=mat('ink','#160d07',.7); brass=mat('brass','#d8ab55',.3,metal=1); rug=mat('rug','#7a231c',.95,'#9a3a26',9,.4,40); woodh=mat('woodh','#8a6238',.6,'#a87a48',5,.1,stretch=(6,6,.6)); blade=mat('blade','#a9b0b6',.3,metal=.9); redd=mat('redd','#5a1f1a',.55,'#742a22',4,.2,18,stretch=(6,6,.6)); curt=mat('curt','#a8803c',.9,'#8a6428',7,.2,sheen=.4); scarfR=mat('scarfR','#a8201c',.9,'#c7372c',14,.4,60); hatm=mat('hatm','#17181c',.85); bucket=mat('bucket','#77808a',.4,'#4f4640',4,.1,metal=.6); void=mat('void','#010101',1)
def emitmix(n,dark,hot,st,scale=6,lo=.52,hi=.66):       # charcoal with glowing cracks
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; b.inputs['Base Color'].default_value=hx(dark); b.inputs['Roughness'].default_value=.85
    t=nt.nodes.new('ShaderNodeTexCoord'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; z=nt.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=scale*.8; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.inputs[0].default_value=.22; L(t.outputs['Object'],z.inputs['Vector']); L(t.outputs['Object'],mx.inputs[4]); L(z.outputs[1],mx.inputs[5]); L(mx.outputs[1],v.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.0; r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].position=lo; r.color_ramp.elements[1].color=(0,0,0,1); L(v.outputs['Distance'],r.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=st; L(r.outputs[0],mu.inputs[0]); b.inputs['Emission Color'].default_value=hx(hot); L(mu.outputs[0],b.inputs['Emission Strength']); return m
ember=emitmix('ember','#060403','#ff3204',2.6,22,.05); charm=emitmix('charm','#0d0807','#ff3004',1.5,11,.016); logf=emitmix('logf','#120a06','#ff3404',1.2,14,.08)
def light(kind,p,e,c,r=.05,ang=60,rot=(0,0,0)):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.6
    o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=rot; s.collection.objects.link(o); return o
# ---------- landscape
def hgt(x,y):
    r=math.hypot(x,(y-1)); base=.10*math.sin(x*.5+1)*math.cos(y*.4)+.05*math.sin(x*1.3+y*.9)
    return base*min(1,max(0,(r-3.5)/3))+max(0,(r-14)*.10)-.02
with part('land'):
    xs=np.concatenate([np.arange(-40,-12,1.2),np.arange(-12,12,.3),np.arange(12,41,1.2)]); ys=np.concatenate([np.arange(-34,-15,1.),np.arange(-15,8,.3),np.arange(8,40,1.2)]); k=len(xs)
    f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(ys)-1) for j in range(k-1) if not(-2.9<xs[j] and xs[j+1]<2.9 and .1<ys[i] and ys[i+1]<4.7)]; new('ground',[(x,y,hgt(x,y)) for y in ys for x in xs],f,snow,True)
def tree(x,y,z,h):
    v=[];f=[];sv=[];sf=[];n=18
    for i in range(9):
        u=i/9; r=h*.21*(1-u)**.85+.1; z0=z+h*(.08+u*.85); k=len(v); v.append((x,y,z0+h*.2)); q2=len(sv); sv.append((x,y,z0+h*.2+.03))
        for j in range(n):
            a=2*math.pi*j/n+i; q=r*(1.15 if j%2 else .7)*R.uniform(.85,1.15); zz=z0-R.uniform(0,.05)*h; v.append((x+q*math.cos(a),y+q*math.sin(a),zz)); w=R.uniform(.45,.85); sv.append((x+q*w*math.cos(a),y+q*w*math.sin(a),z0+h*.2+(zz-z0-h*.2)*w+.05))
        f+=[(k,k+1+j,k+1+(j+1)%n) for j in range(n)]; sf+=[(q2,q2+1+j,q2+1+(j+1)%n) for j in range(n)]
    new('tree',v,f,pine); new('ts',sv,sf,snow2); rod((x,y,z-.3),(x,y,z+h*.5),h*.018,trunk,n=8)
with part('trees'):
    rr=np.random.default_rng(8)
    for i in range(120):
        a=rr.uniform(0,6.283); d=rr.uniform(14.5,27); x,y=d*math.cos(a),1+d*math.sin(a); tree(x,y,hgt(x,y),rr.uniform(5,9.5))
# ---------- cabin
WX0,WX1,WZ0,WZ1=-2.05,-.45,.85,2.0; DX0,DX1,DZ=.65,1.60,2.08; CX0,CX1=.75,1.65; YB=4.8; ZC=2.55
def logs(x0,x1,z0,z1,y=0):
    z=z0+.11
    while z<z1-.02: rod((x0,y,z),(x1,y,z),.115,log,n=14); z+=.21
with part('house'):       # outside only
    logs(-3.1,WX0-.02,0,ZC,-.02); logs(WX1+.02,DX0-.02,0,ZC,-.02); logs(DX1+.02,3.1,0,ZC,-.02); logs(WX0-.02,WX1+.02,0,WZ0-.02,-.02); logs(WX0-.02,WX1+.02,WZ1+.04,ZC,-.02); logs(DX0-.02,DX1+.02,DZ+.05,ZC,-.02)
    for sd in(-1,1):
        z=.11
        while z<ZC: rod((sd*3.02,-.25,z+.1),(sd*3.02,5.05,z+.1),.115,mat('logy','#5a3a22',.75,'#8a5c36',3,.45,12,stretch=(5,.5,5)),n=12); z+=.21
    for yy in(-.02,): new('gab',[(-3.05,yy,ZC),(3.05,yy,ZC),(0,yy,ZC+1.9)],[(0,1,2)],wallm)
    for sd in(-1,1):
        a=math.atan2(1.9,3.05); 
        for t,m,h0,h1,yo in((.08,celm,0,0,0),(.34,snow2,.08,0,.03)): 
            P=[]
            for y in np.linspace(-.75-yo,5.4,10):
                for u in np.linspace(-.02,1.17,9): x=sd*3.05*u; z=ZC+1.9*(1-u); P.append((x,y,z+h0)); 
            q=len(P); wob=np.random.default_rng(2+sd).uniform(-.05,.05,q) if m is snow2 else np.zeros(q); P+=[(x,y,z-h0+h0+t+w) for (x,y,z),w in zip(P,wob)]
            F=[]; 
            for i in range(9):
                for j in range(8): c=i*9+j; F+=[(q+c,q+c+1,q+c+10,q+c+9),(c,c+9,c+10,c+1)]
            F+=[(j,j+1,q+j+1,q+j) for j in range(8)]+[(81+j,81+j+1,q+81+j+1,q+81+j) for j in range(8)]+[(i*9+8,(i+1)*9+8,q+(i+1)*9+8,q+i*9+8) for i in range(9)]; new('roof',P,F,m,m is snow2)
    B(-2.75,-2.15,2.6,3.3,3.0,5.2,stone,.04); B(-2.8,-2.1,2.55,3.35,5.2,5.38,snow2,.08)
    B(DX0-.4,DX1+.4,-1.0,-.1,-.05,.06,plank,.02); rod((2.05,-.16,1.85),(2.05,-.34,1.85),.015,iron); B(1.98,2.12,-.42,-.28,1.60,1.80,warmw,.02); B(1.96,2.14,-.44,-.26,1.80,1.84,iron,.02)
O['porch']=light('POINT',(2.05,-.5,1.65),0,'#ffb060',.08)
gl=bpy.data.materials.new('gl'); gl.use_nodes=True; _b=gl.node_tree.nodes['Principled BSDF'].inputs; _b['Base Color'].default_value=(.7,.85,1,1); _b['Alpha'].default_value=.06; _b['Roughness'].default_value=.03
with part('frame'):       # window and door, seen from both sides
    for x in(WX0,(WX0+WX1)/2,WX1): B(x-.035,x+.035,-.10,.14,WZ0,WZ1,redd,.01)
    for z in(WZ0,WZ1): B(WX0-.07,WX1+.07,-.14,.18,z-.04,z+.04,redd,.01)
    B(WX0,WX1,-.015,.015,(WZ0+WZ1)/2-.02,(WZ0+WZ1)/2+.02,redd,.005); B(WX0-.05,WX1+.05,-.2,-.1,WZ0+.02,WZ0+.09,snow2,.03)
    for x in(DX0,DX1): B(x-.05,x+.05,-.12,.16,0,DZ,redd,.01)
    B(DX0-.05,DX1+.05,-.12,.16,DZ-.04,DZ+.05,redd,.01)
with part('fdoor'):
    g=O['fdoor']=group('fdoor',(DX0+.05,0,0)); w=DX1-DX0-.1; a0,a1,b0,b1=.12,w-.12,1.02,1.90
    for x0,x1,z0,z1 in((0,w,.02,b0),(0,w,b1,DZ-.05),(0,a0,b0,b1),(a1,w,b0,b1)): B(x0,x1,-.03,.03,z0,z1,door,.006,g)
    B(w/2-.012,w/2+.012,-.02,.02,b0,b1,door,.003,g); B(a0,a1,-.02,.02,(b0+b1)/2-.012,(b0+b1)/2+.012,door,.003,g); [B(w/2+q-.13,w/2+q+.13,.03,.04,.2,.85,door,.01,g) for q in(-.19,.19)]; new('dg',[(a0,0,b0),(a1,0,b0),(a1,0,b1),(a0,0,b1)],[(0,1,2,3)],gl,par=g); ball(w-.06,.07,.98,.032,brass,par=g,n=16); ball(w-.06,-.07,.98,.032,brass,par=g,n=16); B(w-.16,w+.02,.03,.055,1.22,1.27,iron,.006,g); 
with part('room'):
    B(-3,3,0.1,YB,-.1,0,plank,0); [B(x-.004,x+.004,.1,YB,-.002,.0015,void,0) for x in np.arange(-2.8,3,.24)]
    B(-3,3,.06,YB,ZC,ZC+.1,wallS,0); [B(-3,3,y-.09,y+.09,ZC-.2,ZC,logv,.02) for y in(1.2,2.6,4.)]
    B(-3,WX0,.06,.12,0,ZC,wallm,0); B(WX1,DX0,.06,.12,0,ZC,wallm,0); B(DX1,3,.06,.12,0,ZC,wallm,0); B(WX0,WX1,.06,.12,0,WZ0,wallm,0); B(WX0,WX1,.06,.12,WZ1,ZC,wallm,0); B(DX0,DX1,.06,.12,DZ,ZC,wallm,0)
    B(-3,CX0,YB,YB+.1,0,ZC,wallm,0); B(CX1,3,YB,YB+.1,0,ZC,wallm,0); B(CX0,CX1,YB,YB+.1,2.02,ZC,wallm,0); B(-3.05,-2.98,0,YB,0,ZC,wallS,0); B(2.98,3.05,0,YB,0,ZC,wallS,0)
    [B(x0,x1,YB-.003,YB+.001,z-.005,z+.005,void,0) for z in np.arange(.2,ZC,.2) for x0,x1 in((-3,CX0-.06),(CX1+.06,3))]
    for x in(CX0,CX1): B(x-.06,x+.06,YB-.05,YB+.12,0,2.02,logv,.01)
    B(CX0-.06,CX1+.06,YB-.05,YB+.12,2.0,2.12,logv,.01)
    # curtains
    for x in(WX0-.10,WX1+.10):
        v=[(x+q,.2+.03*math.sin(q*60),z) for z in(.75,2.15) for q in np.linspace(-.13,.13,30)]; new('cur',v,[(j,j+1,31+j,30+j) for j in range(29)],curt,True)
    rod((WX0-.35,.2,2.17),(WX1+.35,.2,2.17),.015,iron)
    # fireplace on the left wall
    B(-3,-2.55,1.95,2.25,0,1.15,stone,.03); B(-3,-2.55,3.05,3.35,0,1.15,stone,.03); B(-3,-2.5,1.9,3.4,1.12,1.28,logv,.02); B(-3,-2.65,2.0,3.3,1.28,ZC,stone,.03); B(-3,-2.98+.02,2.2,3.1,0,1.15,burnt,0); B(-3,-2.3,1.9,3.4,0,.06,stone,.02); B(-2.55,-2.5,2.2,3.1,.95,1.15,stone,.01)
    B(1.9,2.9,2.0,3.9,.0,.42,celm,.05); B(1.95,2.9,2.05,3.85,.40,.60,rug,.06); B(-1.7,.3,1.5,3.1,.001,.012,rug,.005)
    B(2.3,2.9,.5,1.1,.72,.78,logv,.01); [B(x-.03,x+.03,y-.03,y+.03,0,.72,logv,.005) for x in(2.36,2.84) for y in(.56,1.04)]; ball(2.6,.8,.98,.12,warmw,(1,1,1.2),n=20); rod((2.6,.8,.78),(2.6,.8,.9),.03,brass)
with part('fire'):
    [rod((-2.85+.12*i,2.35,.14+.07*(i%2)),(-2.85+.1*i,2.98,.16+.06*((i+1)%2)),.055,logf,n=12) for i in range(4)]
def flamemat(n,c0,c1,st,z1):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.12; mr.inputs[2].default_value=z1; L(sp.outputs[2],mr.inputs[0]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=c0; r.color_ramp.elements[1].color=c1; L(mr.outputs[0],r.inputs[0]); e=N('ShaderNodeEmission'); e.inputs[1].default_value=st; L(r.outputs[0],e.inputs[0]); t=N('ShaderNodeBsdfTransparent'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; mu=N('ShaderNodeMath'); mu.operation='MAXIMUM'; q=N('ShaderNodeMath'); q.operation='POWER'; q.inputs[1].default_value=1.6; L(mr.outputs[0],q.inputs[0]); L(lw.outputs['Facing'],mu.inputs[0]); L(q.outputs[0],mu.inputs[1]); mx=N('ShaderNodeMixShader'); L(mu.outputs[0],mx.inputs[0]); L(e.outputs[0],mx.inputs[1]); L(t.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0]); return m
FM={h:[flamemat(f'flm{h}{i}',(1,.26*k,.004,1),(1,.03,.0,1),st,.14+h*1.05) for i,(k,st) in enumerate(((.4,.7),(1.,.9),(1.9,1.2)))] for h in(.42,.95)}
def flames(n,h,k,seed):
    fm=FM[h]
    with part(n):
        r=np.random.default_rng(seed)
        for i in range(k):
            y=r.uniform(2.36,2.96); x=r.uniform(-2.84,-2.58); H=h*r.uniform(.45,1)*(1-1.6*abs(y-2.66)); v=[];f=[]; w=r.uniform(.035,.07); ph=r.uniform(0,6)
            for a in range(9):
                u=a/8; q=w*math.sin(math.pi*min(1,.18+u*.82))**.8*(1-u*.55); cx,cy=x+.04*u*math.sin(ph+u*5),y+.06*u*math.sin(ph*2+u*6)
                for j in range(8): b=j*math.pi/4; v.append((cx+q*math.cos(b),cy+q*math.sin(b),.14+u*H))
            for a in range(8):
                for j in range(8): f.append((a*8+j,a*8+(j+1)%8,a*8+8+(j+1)%8,a*8+8+j))
            new('flm',v,f,fm[i%3],True)
for i in range(3): flames(f'fs{i}',.42,9,i); flames(f'fb{i}',.95,22,i+9)
O['firel']=light('POINT',(-2.42,2.65,.55),0,'#ff7a28',.18); O['lamp']=light('POINT',(2.6,.8,1.15),0,'#ffbe74',.12)
with part('cdoor'):
    g=O['cdoor']=group('cdoor',(CX0+.05,YB+.0,0)); w=CX1-CX0-.1
    for i in range(5): B(i*w/5+.003,(i+1)*w/5-.003,-.025,.025,.02,1.99,celm,.006,g)
    for z in(.35,1.65): B(0.02,w-.08,-.045,-.025,z-.05,z+.05,iron,.006,g)
    ball(w-.08,-.06,1.0,.035,iron,par=g,n=14)
with part('cellar'):
    B(CX0-.1,CX1+.1,YB+.12,YB+2.4,ZC-.2,ZC,burnt,0); B(CX0-.12,CX0-.02,YB+.1,YB+2.4,-2,ZC,stone,0); B(CX1+.02,CX1+.12,YB+.1,YB+2.4,-2,ZC,stone,0); B(CX0-.1,CX1+.1,YB+2.4,YB+2.5,-2,ZC,burnt,0); [B(CX0-.05,CX1+.05,YB+.1+i*.26,YB+.4+i*.26,-.25-i*.2,-.02-i*.2,celm,.01) for i in range(9)]
O['cel']=area((CX0+CX1)/2,YB+1.6,.1,.7,.9,0,'#ff3a0a',(math.radians(155),0,0))
# ---------- burnt footprints, from the cellar door across the room to the middle
def footprint(x,y,a,left,z=.004,sc=1.):
    g=group('fp',(x,y,z)); g.rotation_euler=(0,0,a); sg=-1 if left else 1
    def blob(px,py,rx,ry,m,dz):
        v=[(px+rx*math.cos(t)*(1+.10*math.sin(5*t+px*90)),py+ry*math.sin(t)*(1+.08*math.sin(4*t+1)),dz) for t in np.linspace(0,2*math.pi,29)[:-1]]; new('fpb',v,[tuple(range(28))],m,par=g)
    for gm,ex,dz in((ember,.016,0),(burnt,0,.0015)):
        blob(0,-.13,.045+ex,.06+ex,gm,dz); blob(sg*.012,-.02,.036+ex,.10+ex,gm,dz); blob(-sg*.004,.085,.062+ex,.062+ex,gm,dz)
        for i in range(5): u=(i-2)*.029*sg; blob(u,.20-.012*abs(i-1)*(1.2 if i>1 else 1),.0125+ex*.8,.058-.005*i+ex,gm,dz)   # toes far too long
    g.scale=(sc,)*3; return g
FP=[]
with part('prints'):
    for i in range(11):
        u=i/10; x=1.2-1.35*u-.25*math.sin(u*3); y=4.55-3.5*u; a=math.pi-.30+(-.2*u); l=i%2; g=footprint(x+(.13 if l else -.13),y,a,l,.004+.012*(-1.75<x<.45 and 1.4<y<3.2),1.18); FP.append(g)
def pc(g): return [g]+list(g.children)
# ---------- snowmen: they face the house
def lump(x,y,z,r,par,sq=.9,seed=0):
    o=ball(x,y,z,r,snow2,(1,1,sq),par,n=44); q=np.random.default_rng(seed); a=q.uniform(2,5,(4,3)); p=q.uniform(0,6,4)
    for v in o.data.vertices:
        c=v.co/r; d=sum(math.sin(a[i][0]*c.x+a[i][1]*c.y+a[i][2]*c.z+p[i]) for i in range(4)); v.co*=1+.018*d
    return o
def bough(a,b,g,seed,r=.017):
    q=np.random.default_rng(seed+50); a,b=Vector(a),Vector(b); P=[a]+[a.lerp(b,u)+Vector(q.uniform(-.03,.03,3)) for u in(.3,.6)]+[b]; [rod(p,w,r*(1-.15*i),twig,g,n=8) for i,(p,w) in enumerate(zip(P,P[1:]))]; d=(b-a).normalized(); s0=d.cross(Vector((0,1,0))).normalized()
    for i,k in enumerate((-1.1,-.4,.35,1.0)): e=(d+s0*k*.75+Vector((0,q.uniform(-.2,.2),0))).normalized(); rod(b-d*.02,b+e*(.15 if i in(1,2) else .11),.0075,twig,g,n=6)
def snowman(n,k,arms=0,sc=1.):       # local: looks towards +y (the house)
    with part(n):
        g=O[n]=group(n); q=np.random.default_rng(k+20); lump(0,0,.36,.46,g,.88,k); lump(q.uniform(-.03,.03),0,.92,.34,g,.92,k+30); hx_=q.uniform(-.03,.03); lump(hx_,.02,1.38,.245,g,.97,k+60)
        for sx in(-1,1): ball(hx_+sx*.088,.232,1.43,.036,coal,(1,.7,1.1),g,n=14)
        rod((hx_,.22,1.365),(hx_+q.uniform(-.03,.03),.46,1.33),.030,carrot,g,.006,n=12)
        for i in range(7): u=(i-3)/3; ball(hx_+u*.115,.225-.035*u*u,1.262-.030*(u*u)+.006*(i%2),.0155,coal,(1,.7,1),g,n=10)
        for i in range(3): ball(0,.335-.01*i+(.08 if i==2 else 0),1.06-.14*i,.024,coal,(1,.6,1),g,n=10)
        if arms: h=[(-.02,.25),(.12,.1),(.25,-.1),(.05,.3)][k%4]; [bough((sx*.28,.02,1.02),(sx*.72,.10,1.02+h[sx>0]),g,k*7+sx) for sx in(-1,1)]
        if k%4==1: B(hx_-.26,hx_+.26,-.24,.28,1.575,1.60,hatm,.012,g); cylm(hx_,.02,1.59,1.86,.17,.18,hatm,g)
        if k%4==2: cylm(hx_,.02,1.545,1.84,.23,.155,bucket,g)
        if k%4 in(0,3) and arms: scarf(g,hx_,scarfR if k%4==0 else curt)
        g.scale=(sc,)*3
def cylm(x,y,z0,z1,r0,r1,m,par): n=32; v=[(x+r*math.cos(2*math.pi*j/n),y+r*math.sin(2*math.pi*j/n),z) for z,r in((z0,r0),(z1,r1)) for j in range(n)]; o=new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n,2*n)),tuple(range(n))[::-1]],m,False,par); return o
def scarf(g,x,m):
    for z,r in((1.175,.215),(1.215,.205)):
        P=[(x+r*math.cos(t),.015+r*math.sin(t),z+.012*math.sin(3*t)) for t in np.linspace(0,2*math.pi,25)]; [rod(a,b,.038,m,g,n=10) for a,b in zip(P,P[1:])]
    B(x+.05,x+.14,.215,.25,.80,1.20,m,.015,g)
snowman('s0',0,0,1.12)
for i in range(7): snowman(f'n{i}',i,1,(1.12,1.2,1.08,1.16,1.1,1.05,1.14)[i])
CIR=[(-2.15,-2.9),(-.72,-3.5),(.95,-3.3),(2.6,-2.6),(-5.0,-.4),(5.0,-.2),(0.,8.2)]       # the circle
def face(p,t=(0,1.5)): return math.atan2(-(t[0]-p[0]),t[1]-p[1])
with part('hug'):      # pressed against the door, arms wide
    g=O['hug']=group('hug',(1.125,-.62,.05)); lump(0,0,.36,.46,g,.88,3); lump(0,.02,.94,.34,g,.92,4); lump(0,.12,1.42,.255,g,.97,5)
    for sx in(-1,1): ball(sx*.095,.345,1.47,.039,coal,(1,.7,1.1),g,n=14)
    rod((0,.34,1.40),(.05,.52,1.36),.030,carrot,g,.012,n=12)
    for i in range(7): u=(i-3)/3; ball(u*.12,.348-.035*u*u,1.300-.034*u*u,.0165,coal,(1,.7,1),g,n=10)
    for sx in(-1,1): bough((sx*.26,.08,1.08),(sx*.62,.50,1.62),g,5+sx,.02)
# smashed heaps and flying pieces
def heap(n,k,p):
    with part(n):
        g=O[n]=group(n,(p[0],p[1],hgt(*p))); q=np.random.default_rng(k); lump(0,0,.20,.46,g,.62,k)
        for i in range(16): a=q.uniform(0,6.28); d=q.uniform(.35,.95); r=q.uniform(.05,.15); ball(d*math.cos(a),d*math.sin(a),r*.55,r,snow2,(1,q.uniform(.7,1),.75),g,tuple(q.uniform(0,3,3)),n=12)
        for i in range(2): a=q.uniform(0,6.28); bough((.3*math.cos(a),.3*math.sin(a),.32),(.85*math.cos(a+.4),.85*math.sin(a+.4),.10),g,k+i)
        a=q.uniform(3.6,5.6); hx_,hy=.62*math.cos(a),.62*math.sin(a); lump(hx_,hy,.17,.19,g,.85,k+9); [ball(hx_+sx*.07,hy-.165,.20,.03,coal,(1,.7,1),g,n=10) for sx in(-1,1)]; rod((hx_,hy-.16,.16),(hx_+.05,hy-.34,.13),.024,carrot,g,.006,n=10)
for i,p in enumerate(CIR): heap(f'h{i}',i+3,p)
with part('fly'):
    q=np.random.default_rng(6)
    for i in range(46): r=q.uniform(.02,.10)*(1 if i>8 else 1.4); o=ball(0,0,0,r,snow2,(1,q.uniform(.6,1),q.uniform(.6,1)),n=10); o['d']=[float(v) for v in(q.uniform(-.7,.7),q.uniform(-1,.6),q.uniform(-.2,1.2))]; O.setdefault('fly',[]).append(o)
with part('body'):     # headless snowman for the smash
    g=O['body']=group('body'); lump(0,0,.36,.46,g,.88,3); lump(0,0,.92,.34,g,.92,33); [bough((sx*.28,.02,1.02),(sx*.72,.10,1.05),g,sx+4) for sx in(-1,1)]; g.scale=(1.12,)*3
with part('head'):
    g=O['head']=group('head'); lump(0,0,0,.27,g,.97,63); [ball(sx*.097,.233,.05,.038,coal,(1,.7,1.1),g,n=14) for sx in(-1,1)]; rod((0,.23,-.02),(.03,.50,-.05),.032,carrot,g,.006,n=12); [ball((i-3)/3*.12,.225-.035*((i-3)/3)**2,-.13-.03*((i-3)/3)**2,.017,coal,par=g,n=10) for i in range(7)]
AF=bpy.data.fonts.load(subprocess.check_output(['fc-match','-f','%{file}','Crimson Text:italic'],text=True))
def text(t,size,loc,rot,m,par=None,ext=.0004):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=AF; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.offset=.0009; o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); s.collection.objects.link(o); o.parent=par; return o
def shovel(n,par=None):
    with part(n):
        g=O[n]=group(n); g.parent=par; rod((0,0,0),(0,0,1.02),.017,woodh,g,n=12); rod((-.07,0,1.05),(.07,0,1.05),.016,iron,g,n=10); v=[]
        for i in range(7):
            for j in range(9): u,w=i/6,(j-4)/4; ww=.13*(1 if u<.75 else math.sqrt(max(0.05,1-((u-.75)/.25)**2))); v.append((w*ww,.035*w*w+.02*u,.02-u*.32))
        o=new('bl',v,[(i*9+j,i*9+j+1,i*9+j+10,i*9+j+9) for i in range(6) for j in range(8)],blade,True,g); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.006
# ---------- neighbour's door
with part('nb'):
    new('ng',[(NX-9,-9,0),(NX+9,-9,0),(NX+9,.1,0),(NX-9,.1,0)],[(0,1,2,3)],snow)
    z=.11
    while z<3.: 
        rod((NX-4,0,z),(NX-.52,0,z),.115,log,n=12); rod((NX+.52,0,z),(NX+4,0,z),.115,log,n=12)
        if z>2.1: rod((NX-.6,0,z),(NX+.6,0,z),.115,log,n=12)
        z+=.21
    for x in(-.52,.52): B(NX+x-.05,NX+x+.05,-.14,.12,0,2.1,logv,.01)
    B(NX-.57,NX+.57,-.14,.12,2.06,2.17,logv,.01); B(NX-1.2,NX+1.2,-1.1,-.1,0,.07,plank,.02); B(NX-2,NX+2,.1,2.4,-.05,.05,plank,0); B(NX-2,NX+2,2.4,2.5,0,2.6,wallm,0); B(NX-2,NX+2,.1,2.5,2.5,2.6,wallS,0)
    rod((NX+.85,-.16,1.95),(NX+.85,-.34,1.95),.015,iron); B(NX+.78,NX+.92,-.42,-.28,1.70,1.90,warmw,.02); B(NX+.76,NX+.94,-.44,-.26,1.90,1.94,iron,.02)
with part('nbd'):
    g=O['nbd']=group('nbd',(NX-.47,.02,0)); w=.94
    for i in range(5): B(i*w/5+.003,(i+1)*w/5-.003,-.03,.03,.07,2.05,celm,.006,g)
    [B(.02,w-.1,-.05,-.03,z-.05,z+.05,iron,.006,g) for z in(.4,1.7)]; ball(w-.08,-.07,1.02,.035,iron,par=g,n=14)
with part('pines2'): [tree(NX+x,-13-abs(x)*.1,0,7+.5*(i%3)) for i,x in enumerate(np.arange(-8,9,1.9))]
# ---------- people
L=PP.LEGS; H=PP.Human; WC='male_casualsuit03'
ZOE=H(gender=0,age=.09,african=1,caucasian=0,muscle=.35,weight=.42,skin='young_african_female',skinTint='#fff2ea',hair='toigo_curled_under_bob',hairColor='#3a241a',eyebrowColor='#120a08',eyes='brown',clothes=[WC,'shoes02'])
OLD=H(gender=1,age=.85,muscle=.4,weight=.5,skin='old_caucasian_male',hair='short04',hairColor='#e6e2dc',eyebrowColor='#c9c4bc',eyes='ice',clothes=['male_casualsuit01','shoes02'],colors={'male_casualsuit01':'#ffd9a0'})
IT=H(gender=1,age=.6,muscle=.25,weight=.05,height=1.,proportions=.2,skin='old_caucasian_male',hair=None,eyebrows=None,eyelashes=None,clothes=[],detail={'head/head-scale-horiz-decr':.8,'head/head-scale-vert-incr':.9})
def V3(q): return Vector((q[0],-q[2],q[1]))
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,sc=1.):
    with part(n): g=Hu.build(n,pose,face,sc); g.location=loc; g.rotation_euler=(0,0,rz); O[n]=g
    return g
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.8,eyeWideRight=.8,mouthFrown=.35); shock=dict(fear,browOuterUpLeft=.8,browOuterUpRight=.8,eyeWideLeft=1,eyeWideRight=1,mouthFrown=0)
angry=dict(browDownLeft=1,browDownRight=1,noseSneerLeft=.5,noseSneerRight=.5,mouthPress=.4,eyeSquintLeft=.3,eyeSquintRight=.3); effort=dict(browDownLeft=.9,browDownRight=.9,mouthStretch=.5,jawOpen=.35,mouthUpperUp=.5,eyeSquintLeft=.3,eyeSquintRight=.3); smile=dict(mouthSmile=.7,browOuterUpLeft=.3,browOuterUpRight=.3)
ST=PP.STAND
def st_(turn=0,lean=0,nod=0,**k): return dict(dict(aim=ST['aim'],curl=ST['curl'],turn={'Spine':((1,0,0),lean),'Neck':((0,1,0),turn*.6),'Head':((nod and 1 or 0,.0 if nod else 1,0),nod or turn*.4)}),**k)
UPH=dict(Left=((.16,1.12,.30),(.7,-.7,-.2)),Right=((-.16,1.12,.30),(-.7,-.7,-.2)))
man('zStand',ZOE,st_(),fear); man('zSmile',ZOE,st_(-12),smile); man('zWorry',ZOE,st_(0,5),dict(fear,jawOpen=.08)); man('zShock',ZOE,st_(0,-3,hand=dict(Left=((.09,1.30,.20),(.8,-.6,0)),Right=((-.09,1.28,.20),(-.8,-.6,0))),curl=dict(Left=.4,Right=.4)),dict(shock,jawOpen=.4))
man('zTurn',ZOE,st_(55,0),dict(shock,jawOpen=.22)); man('zDread',ZOE,st_(0,3),dict(fear,eyeWideLeft=1,eyeWideRight=1,jawOpen=.16)); man('zEnd',ZOE,st_(0,0),dict(shock,jawOpen=.10,mouthFrown=.4)); man('zEnd2',ZOE,st_(26,0),dict(shock,jawOpen=.30,mouthFrown=.3)); man('zGloat',ZOE,st_(0,0,hand=dict(Left=((.20,.93,.12),(.9,-.2,-.6)),Right=((-.20,.93,.12),(-.9,-.2,-.6)))),dict(smile,browDownLeft=.4,browDownRight=.4))
man('zAngry',ZOE,st_(0,6),angry); man('zYell',ZOE,st_(0,6),dict(angry,mouthPress=0,jawOpen=.35,mouthStretch=.3)); man('zSeven',ZOE,st_(0,3),dict(fear,jawOpen=.25))
KN=dict(LeftUpLeg=(.12,-.35,1),LeftLeg=(.02,-1,-.1),RightUpLeg=(-.08,-1,.15),RightLeg=(-.02,-.12,-1))
man('zLog',ZOE,dict(aim=KN,root=(0,-.46,0),hand=dict(Left=((.12,.55,.62),(.8,-.6,-.2)),Right=((-.10,.55,.60),(-.8,-.6,-.2))),turn={'Spine':((1,0,0),18)},curl=dict(Left=.7,Right=.7)),dict(mouthPress=.2))
man('zWarm',ZOE,dict(aim=KN,root=(0,-.46,0),hand=dict(Left=((.20,.80,.52),(.8,-.6,-.2)),Right=((-.20,.80,.52),(-.8,-.6,-.2))),turn={'Spine':((1,0,0),6)},curl=dict(Left=.05,Right=.05)),dict(smile,mouthSmile=.8))
for i,(a,b) in enumerate(((1,-1),(-1,1))):
    man(f'zRun{i}',ZOE,dict(aim=dict(LeftUpLeg=(.05,-.8,.6*a),LeftLeg=(.02,-.95,-.25 if a>0 else -.9),RightUpLeg=(-.05,-.8,.6*b),RightLeg=(-.02,-.95,-.25 if b>0 else -.9),LeftArm=(.25,-.9,-.5*a),LeftForeArm=(-.1,-.1,1),RightArm=(-.25,-.9,-.5*b),RightForeArm=(.1,-.1,1)),turn={'Spine':((1,0,0),14)},curl=dict(Left=.8,Right=.8)),dict(shock,jawOpen=.4))
# shovel swing: hands on one handle, three moments
SW=[((.05,1.62,-.02),(-.13,1.80,.12),12,-14),((.02,1.30,.42),(-.06,1.36,.60),-14,6),((-.02,.92,.42),(.16,.86,.56),-34,18)]
for i,(l,r,tw,ln) in enumerate(SW):
    man(f'zSw{i}',ZOE,dict(aim=dict(L,LeftUpLeg=(.16,-1,.15),RightUpLeg=(-.12,-1,-.25)),hand=dict(Left=(l,(.8,-.6,-.1)),Right=(r,(-.8,-.6,-.1))),turn={'Spine':((1,0,0),ln),'Spine1':((0,1,0),tw)},curl=dict(Left=.95,Right=.95)),dict(effort,jawOpen=(.15,.4,.45)[i]))
    a,b=[V3(ZOE.joint(q)) for q in('LeftHandMiddle1','RightHandMiddle1')]; d=(b-a).normalized(); shovel(f'sh{i}',O[f'zSw{i}']); o=O[f'sh{i}']; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-d).to_track_quat('Z','Y'); o.location=b+d*.62; SETS[f'zSw{i}']+=SETS[f'sh{i}']
man('zCarry',ZOE,dict(aim=dict(ST['aim'],LeftUpLeg=(.05,-1,.3),RightUpLeg=(-.05,-1,-.3)),hand=dict(Right=((-.18,1.12,.30),(-.8,-.6,-.2)),Left=((.10,.92,.28),(.8,-.6,-.2))),turn={'Spine':((1,0,0),6)},curl=dict(Left=.95,Right=.95)),angry)
a,b=V3(ZOE.joint('LeftHandMiddle1')),V3(ZOE.joint('RightHandMiddle1')); d=(b-a).normalized(); shovel('shc',O['zCarry']); o=O['shc']; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-d).to_track_quat('Z','Y'); o.location=b+d*.62; SETS['zCarry']+=SETS['shc']
# note in her hand
man('zNote',ZOE,dict(aim=dict(ST['aim'],RightHand=(.15,.55,.8)),hand=dict(Right=((-.02,1.28,.40),(-.8,-.6,-.2))),turn={'Neck':((1,0,0),12)},curl=dict(Left=.3,Right=.55)),dict(browDownLeft=.4,browInnerUpRight=.6,eyeWideLeft=.2))
with part('note'):
    g=O['note']=group('note'); v=[((i/10-.5)*.30,(j/10-.5)*.20,.006*math.sin(i*.9)+.005*math.sin(j*1.3+i*.4)+R.uniform(-.0012,.0012)) for j in range(11) for i in range(11)]; new('np',v,[(j*11+i,j*11+i+1,j*11+i+12,j*11+i+11) for j in range(10) for i in range(10)],paper,True,g); text('Keep it cold.',.058,(0,.0,.0125),(0,0,.03),ink,g)
a=V3(ZOE.joint('RightHandMiddle1')); g2=group('noteh',a+Vector((.03,-.05,.07))); g2.parent=O['zNote']; g2.rotation_euler=(1.25,0,math.pi)
with part('noteh'): new('nh',[(-.075,-.05,0),(.075,-.05,0),(.075,.05,0),(-.075,.05,0)],[(0,1,2,3)],paper,par=g2)
ZOE.solve(dict(aim=KN,root=(0,-.46,0),hand=dict(Left=((.12,.55,.62),(.8,-.6,-.2)),Right=((-.10,.55,.60),(-.8,-.6,-.2))),turn={'Spine':((1,0,0),18)}))
with part('lg'): rod((-.24,-.70,.55),(.26,-.70,.57),.05,log,O['zLog'],n=14)
# old neighbour
man('oDoor',OLD,st_(0,4,hand=dict(Left=((.22,1.02,.22),(.8,-.5,-.2)),Right=((-.33,1.15,.12),(-.8,-.5,-.2)))),dict(fear,jawOpen=.12))
for i,j in enumerate((.10,.38)): man(f'oTalk{i}',OLD,st_(0,8,aim=dict(ST['aim'],RightHand=(.1,.35,1)),hand=dict(Right=((-.12,1.36,.46),(-.8,-.6,-.2))),curl=dict(Left=.4,Right=.75)),dict(shock,jawOpen=j,browDownLeft=.3,browDownRight=.3))
with part('oIdx'): pass
# the thing from the cellar: charcoal skin, eyes like embers
def thing(n,pose,loc,rz,sc=1.12,sk=None):
    man(n,IT,pose,{},loc,rz,sc); g=O[n]
    for o in g.children:
        for i in range(len(o.data.materials)): o.data.materials[i]=sk or charm
        if o.name.endswith(('_eyes','_teeth','_tongue')): o.data.materials[0]=burnt
        if o.name.endswith('_eyes'):
            c=np.array([v.co for v in o.data.vertices]); mx=np.median(c[:,0])
            for q in(c[c[:,0]<mx],c[c[:,0]>=mx]): m_=q.mean(0); e_=ball(m_[0],m_[1]+.004,m_[2],.0150,mat('eyeh','#ff7010',.4,emit=5),par=g,n=14); SETS[n].append(e_)
thing('it0',dict(aim=dict(L,LeftHand=(-.5,-.4,.8)),turn={'Spine':((1,0,0),10),'Neck':((1,0,0),6),'Head':((0,0,1),16)},hand=dict(Right=((-.40,1.50,.34),(-.8,-.4,0)),Left=((.18,1.0,.25),(.8,-.5,-.2))),curl=dict(Left=.2,Right=.35)),(1.22,YB+1.0,-.30),0,1.12,burnt)
thing('it1',dict(aim=dict(L),turn={'Spine':((1,0,0),8),'Spine2':((1,0,0),10),'Neck':((1,0,0),-4),'Head':((0,0,1),14)},hand=dict(Right=((-.17,1.40,.60),(-.8,.2,-.4)),Left=((.24,.9,.2),(.8,-.2,-.6))),curl=dict(Left=.3,Right=.35)),(0,0,0),0,1.0)
# ---------- light, sky, camera
O['sun']=sun((0,0,0),0,'#ffffff',.05); O['fill']=area(0,0,0,.8,.8,0,'#ffffff'); O['key']=area(0,0,0,.5,.5,0,'#ffffff'); O['rim']=area(0,0,0,.6,.6,0,'#ffffff')
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=300; cam.clip_start=.03
def at(o,p,t,roll=0):
    o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
WD=dict(day=('#b4c6dc',.75,(55,0,-40),1.6,'#ffe2c0'),night=('#31507f',.30,(50,0,-32),1.0,'#9fc0ff'),dusk=('#5a6a96',.5,(70,0,60),.9,'#ffb890'),dark=('#1c3054',.16,(50,0,-32),.45,'#8fb4ff'))
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=(),pos={},time_='night',fill=None,key=None,rim=None,fire=0,lamp=0,porch=0,cel=0,cd=0,fd=0,nd=0,roll=0,f=0,fly=None,fp=11,exp=.6,head=None):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); vis=set(); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length; s.view_settings.exposure=exp
    for n in list(parts)+list(who): vis|=set(SETS[n])
    if 'prints' in parts:
        for i,g in enumerate(FP):
            if i>=fp: vis-=set(pc(g))
    for o in ALL: o.hide_render=o not in vis
    for n,q in pos.items(): O[n].location=q[:3]; O[n].rotation_euler=(q[4] if len(q)>4 else 0,q[5] if len(q)>5 else 0,q[3] if len(q)>3 else 0)
    if fly:
        c,u=Vector(fly[:3]),fly[3]
        for o in O['fly']: d=Vector(o['d']); o.location=c+d*1.7*u+Vector((0,0,-1.3*u*u)); o.rotation_euler=(u*5,u*7,u)
    for k,q in(('fill',fill),('key',key),('rim',rim)):
        O[k].data.energy=q[2] if q else 0
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3] if len(q)>3 else '#ffe2c0')[:3]
    c,st_w,r,e,sc=WD[time_]; bg.inputs[0].default_value=hx(c); bg.inputs[1].default_value=st_w; O['sun'].rotation_euler=[math.radians(v) for v in r]; O['sun'].data.energy=e; O['sun'].data.color=hx(sc)[:3]
    O['firel'].data.energy=fire; O['lamp'].data.energy=lamp; O['porch'].data.energy=porch; O['cel'].data.energy=cel; O['cdoor'].rotation_euler=(0,0,math.radians(cd)); O['fdoor'].rotation_euler=(0,0,math.radians(fd)); O['nbd'].rotation_euler=(0,0,math.radians(nd))
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2
