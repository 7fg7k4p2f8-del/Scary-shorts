"""The plane on the avenue (true story, New York 1956 and 1958). Metres.
Street along y at x=0 (kerbs x=+-9.15, houses x=+-13.2); city from above at x=3000; airfield at x=5000; bar room at x=6000; court at x=7000; cell at x=7100.
Plane: nose at -y, wheels at z=0, span 9.8 m."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP,cv2
from contextlib import contextmanager
from faces import *
pi=math.pi; TMP='/tmp/r6'; s=reset(); s.cycles.transparent_max_bounces=14; B=box; O={}; SETS={}; g_=np.random.default_rng(8)
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
def haze(m,D=260.,c='#1d2230',k_=.55):
    nt=m.node_tree; L=nt.links.new; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; cd=nt.nodes.new('ShaderNodeCameraData')
    def M(op,a,b): q=nt.nodes.new('ShaderNodeMath'); q.operation=op; [L(x,q.inputs[i]) if not isinstance(x,(int,float)) else setattr(q.inputs[i],'default_value',x) for i,x in enumerate((a,b))]; return q.outputs[0]
    f=M('SUBTRACT',1.,M('POWER',2.718,M('DIVIDE',cd.outputs[2],-D))); f=M('MULTIPLY',f,nt.nodes.new('ShaderNodeLightPath').outputs[0]); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=hx(c); em.inputs[1].default_value=k_; mx=nt.nodes.new('ShaderNodeMixShader'); L(f,mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); return m
def cyl(p,q,r,m,par=None,n=28,r2=None):
    p,q=Vector(p),Vector(q); d=(q-p); e=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2
    v=[p+k*d+e@Vector((w*math.cos(a),w*math.sin(a),0)) for k,w in((0,r),(1,r2)) for a in np.linspace(0,2*pi,n+1)[:-1]]
    return new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],m,False,par)
def tube(P,r,m,par=None,n=10): P=[Vector(p) for p in P]; [rod(a,b,r,m,par,n=n) for a,b in zip(P,P[1:])]
class Bx:      # many boxes in one mesh
    def __init__(s): s.v=[]; s.f=[]
    def __call__(s,x0,x1,y0,y1,z0,z1):
        n=len(s.v); s.v+=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; s.f+=[tuple(n+i for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    def out(s,m,par=None): return new('bx',s.v,s.f,m,par=par) if s.v else None
def bar3(b,p,q,w):      # thin beam in the y-z plane as a short row of boxes
    n=14; [b(p[0]-w,p[0]+w,min(a,c)-w,max(a,c)+w,min(d,e)-w,max(d,e)+w) for i in range(n) for a,c,d,e in((p[1]+(q[1]-p[1])*i/n,p[1]+(q[1]-p[1])*(i+1)/n,p[2]+(q[2]-p[2])*i/n,p[2]+(q[2]-p[2])*(i+1)/n),)]
def brickmat(name,c1,c2,mortar):
    m=mat(name,c1,.92); nt=m.node_tree; L=nt.links.new; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); a=nt.nodes.new('ShaderNodeMath'); L(sp.outputs[0],a.inputs[0]); L(sp.outputs[1],a.inputs[1]); cb=nt.nodes.new('ShaderNodeCombineXYZ'); L(a.outputs[0],cb.inputs[0]); L(sp.outputs[2],cb.inputs[1])
    t=nt.nodes.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value=1; t.inputs['Brick Width'].default_value=.24; t.inputs['Row Height'].default_value=.085; t.inputs['Mortar Size'].default_value=.010; t.inputs['Color1'].default_value=hx(c1); t.inputs['Color2'].default_value=hx(c2); t.inputs['Mortar'].default_value=hx(mortar); L(cb.outputs[0],t.inputs['Vector'])
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.5; n.inputs['Detail'].default_value=7; L(tc.outputs['Object'],n.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.55,.55,.55,1); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; L(n.outputs[0],r.inputs[0]); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(t.outputs[0],x.inputs[6]); L(r.outputs[0],x.inputs[7]); L(x.outputs[2],b.inputs['Base Color'])
    u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.4; u.inputs['Distance'].default_value=.02; u.invert=True; L(t.outputs[1],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal']); return m
def text(t,x,y,z,size,m,rot,par=None,ext=.03,vert=False):
    c=bpy.data.curves.new('t','FONT'); c.body='\n'.join(t) if vert else t; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.85; c.materials.append(m); o=bpy.data.objects.new('t',c); o.location=(x,y,z); o.rotation_euler=rot; o.parent=par; s.collection.objects.link(o); return o
BR_=[brickmat('br0','#7a3d2c','#683124','#55483f'),brickmat('br1','#a5835c','#957350','#6b5f50'),brickmat('br2','#5c3a30','#4c2f28','#4a4039'),brickmat('br3','#8f5038','#7d432f','#5d5046')]
stone=mat('stone','#a89e8c',.85,'#8d8474',2,.15,30); iron=mat('iron','#1c1d1f',.6,'#2b2320',3,.1); asph=mat('asph','#2a2a2c',.46,'#1d1d1f',.5,.35,60); walk=mat('walk','#6f6b64',.85,'#57534d',.8,.2,25); frame=mat('frame','#b9b2a2',.6); wdark=mat('wdark','#0c0f14',.08,coat=1); wlit=mat('wlit','#ffbf6e',.5,emit=1.7); wlit2=mat('wlit2','#ffd9a2',.5,emit=1.0); lane=mat('lane','#b9b39f',.7,'#7d7868',3); shopd=mat('shopd','#171b20',.12,coat=1); lampg=mat('lampg','#ffd9a0',.4,emit=26)
for m in BR_+[stone,iron,asph,walk,frame,wlit,wlit2,lane,wdark]: haze(m)
steel=mat('steel','#9a9c9e',.3,metal=1); chrome=mat('chrome','#e4e7ea',.12,metal=1); dark=mat('dark','#0e0f12',.55); rubber=mat('rubber','#17181a',.8); cream=mat('cream','#d8cfb8',.5,'#cbc1a8',2,.03); oak=mat('oak','#6d4526',.42,'#54331b',2.5,.12,20,stretch=(1,1,8)); oakh=mat('oakh','#7a4a26',.28,'#5f381c',2.5,.08,20,stretch=(8,1,1),coat=.6); brass=mat('brass','#c8a050',.25,metal=1)
# ---------- the avenue
SW=9.15; HX=13.2; YS,YE=-70.,190.
AW=[mat(f'aw{i}',c,.9) for i,c in enumerate(('#6b2420','#274736','#2b3a55','#7a5a28'))]
with part('street'):
    new('road',[(-SW,YS,0),(SW,YS,0),(SW,YE,0),(-SW,YE,0)],[(0,1,2,3)],asph); w=Bx(); [w(a,b,YS,YE,-.1,.15) for a,b in((-HX-.2,-SW),(SW,HX+.2))]; w.out(walk); w=Bx(); [w(a-.09,a+.09,YS,YE,-.1,.16) for a in(-SW,SW)]; w.out(stone); w=Bx(); [w(-.07,.07,y,y+3,.001,.006) for y in np.arange(YS,YE,7.5)]; w.out(lane)
    w=Bx(); [w(sg*11.2-.02,sg*11.2+.02,YS,YE,.15,.152) for sg in(-1,1)]; [w(a,b,y,y+.02,.15,.152) for a,b in((-HX,-SW),(SW,HX)) for y in np.arange(YS,YE,1.6)]; w.out(dark)
    sill,fr,gl,l1,l2,ir,sh=[Bx() for _ in range(7)]
    for sg in(-1,1):
        y=YS; k=0
        while y<YE:
            W_=g_.uniform(13,19); fl=6; H_=4.2+fl*3.15-3.15+3.1; f=sg*HX; X=lambda a,b:(min(f-sg*a,f-sg*b),max(f-sg*a,f-sg*b)); H_+=g_.uniform(-.3,.6)
            B(*X(0,-9),y,y+W_-.03,0,H_,BR_[(k*3+(sg>0))%4],0); sill(*X(.45,-.2),y,y+W_-.03,H_-.55,H_-.25); sill(*X(.6,-.2),y,y+W_-.03,H_-.25,H_+.05); sill(*X(.16,-.2),y,y+W_-.03,3.75,4.05); n=int(W_//2.5); st=W_/n; fe=set(g_.choice(n-1,1+(n>6),replace=False)) if sg<0 or k%2==0 else {1}
            for j in range(n):
                c=y+st*(j+.5)
                for q in range(fl-1):
                    z=5.0+q*3.15; sill(*X(.14,0),c-.68,c+.68,z-.14,z); sill(*X(.07,0),c-.66,c+.66,z+1.7,z+1.95); r=g_.random(); (l1 if r<.045 else l2 if r<.08 else gl)(*X(.012,0),c-.52,c+.52,z,z+1.7); [fr(*X(.05,0),a-.035,a+.035,z,z+1.7) for a in(c-.52,c+.52)]; [fr(*X(.05,0),c-.52,c+.52,h-.035,h+.035) for h in(z+.03,z+.85,z+1.67)]
            for j in fe:      # fire escapes
                a=y+st*(j+.5)-.7; b=a+st+1.4; xo=f-sg*1.15
                for q in range(fl-1):
                    z=4.85+q*3.15; [ir(min(f,xo),max(f,xo),c-.02,c+.02,z-.03,z) for c in np.arange(a,b,.16)]; ir(xo-.025,xo+.025,a,b,z-.06,z+.02); [ir(xo-.018,xo+.018,a,b,z+h-.018,z+h+.018) for h in(.5,.95)]; [ir(xo-.012,xo+.012,c-.01,c+.01,z,z+.95) for c in np.arange(a,b,.28)]; [ir(min(f,xo),max(f,xo),c-.018,c+.018,z+.93,z+.97) for c in(a,b)]
                    if q<fl-2: [bar3(ir,(f-sg*(.55+d),a+.5,z),(f-sg*(.55+d),b-.6,z+3.15),.02) for d in(-.22,.22)]; [ir(f-sg*.55-.22,f-sg*.55+.22,a+.5+(b-a-1.1)*t-.07,a+.5+(b-a-1.1)*t+.07,z+3.15*t-.012,z+3.15*t+.012) for t in np.linspace(.06,.94,11)]
            if not(sg>0 and y<16 and y+W_>2):
                m_=int(W_//5.5); 
                for j in range(m_): a=y+W_*j/m_; b=y+W_*(j+1)/m_; sh(*X(.03,0),a+.5,b-1.7,.75,3.0); sh(*X(.03,0),b-1.4,b-.5,.15,2.9); fr(*X(.07,0),a+.4,b-.4,3.0,3.10); fr(*X(.08,0),a+.4,b-1.6,.6,.75); [fr(*X(.07,0),c-.04,c+.04,.6,3.0) for c in(a+.45,b-1.65,b-1.45,b-.45)]; aw=AW[g_.integers(4)]; (g_.random()<.6) and new('awn',[(f-sg*.05,a+.4,3.6),(f-sg*.05,b-1.5,3.6),(f-sg*1.5,b-1.5,2.75),(f-sg*1.5,a+.4,2.75),(f-sg*1.5,b-1.5,2.5),(f-sg*1.5,a+.4,2.5)],[(0,1,2,3),(3,2,4,5)],aw)
            y+=W_; k+=1
    sill.out(stone); fr.out(frame); gl.out(wdark); l1.out(wlit); l2.out(wlit2); ir.out(iron); sh.out(shopd)
    # fire hydrant, dustbins, mailbox
    for x,y in((10.2,-3.),(-10.2,24),(10.1,38)): cyl((x,y,.15),(x,y,.75),.11,mat('hyd','#7a2a1e',.6),n=16); ball(x,y,.76,.12,mat('hyd','#7a2a1e',.6),n=14); rod((x-.2,y,.55),(x+.2,y,.55),.06,mat('hyd','#7a2a1e',.6),n=10)
    for x,y in((12.4,1.2),(12.5,2.),(-12.4,6),(-12.5,31),(12.4,24)): cyl((x,y,.15),(x,y,.95),.26,steel,n=20,r2=.30); cyl((x,y,.95),(x,y,1.0),.32,steel,n=20)
LAMPS=[]
def lamp_post(x,y):
    sg=-1 if x>0 else 1; cyl((x,y,.15),(x,y,1.0),.17,iron,n=12,r2=.10); rod((x,y,.9),(x,y,7.0),.075,iron,None,.05,10); P=[(x+sg*(1.1-1.1*math.cos(a)),y,7.0+.75*math.sin(a)) for a in np.linspace(0,pi*.78,9)]; tube(P,.04,iron,None,8); e=P[-1]; cyl((e[0],y,e[2]-.25),(e[0],y,e[2]-.02),.27,iron,n=18,r2=.08); ball(e[0],y,e[2]-.30,.17,lampg,(1,1,1.1),n=16); return (e[0],y,e[2]-.55)
with part('lamps'):
    for i,y in enumerate(np.arange(-44,180,22.)):
        for x in(-9.9,9.9):
            p=lamp_post(x,y+(7 if x>0 else 0)); l=bpy.data.lights.new('sl','POINT'); l.color=hx('#ffc88c')[:3]; l.shadow_soft_size=.18; l.energy=620; o=bpy.data.objects.new('sl',l); o.location=p; s.collection.objects.link(o); LAMPS.append(o)
# the bar on the right, y 4..14
neon=mat('neon','#ff2a18',.4,emit=9); neong=mat('neong','#35ff9a',.4,emit=5); barw=mat('barw','#ffb25a',.5,'#c8722a',1.3,emit=0); 
with part('barf'):
    f=HX; B(f-.10,f,3.6,14.6,.15,3.9,oak,.02); B(f-.16,f-.05,4.2,8.2,1.0,3.0,mat('bwin','#ff9d48',.4,emit=2.6),.01); B(f-.16,f-.05,10.8,14.,1.0,3.0,mat('bwin','#ff9d48',.4,emit=2.6),.01); [B(f-.20,f-.04,y-.05,y+.05,1,3,oak,.01) for y in(4.2,6.2,8.2,10.8,12.4,14.)]; [B(f-.20,f-.04,a,b,z-.05,z+.05,oak,.01) for a,b in((4.2,8.2),(10.8,14)) for z in(1,2.45,3)]
    B(f-.15,f-.05,8.9,10.1,.15,2.7,mat('bdoor','#5c1f18',.4,coat=.5),.02); B(f-.17,f-.06,9.1,9.9,1.3,2.4,mat('bwin','#ff9d48',.4,emit=2.6),.01); B(f-.3,f,3.6,14.6,3.15,3.9,mat('bsign','#1c3a2c',.5),.03); text('TAVERN',f-.33,9.2,3.5,.62,mat('bsl','#ffe0a0',.5,emit=2.2),(pi/2,0,-pi/2),ext=.01)
    for y_ in(3.2,): B(f-1.55,f-.25,y_-.12,y_+.12,3.3,6.9,mat('sgb','#12151a',.5),.05); text('BAR',f-.9,y_-.15,5.1,1.25,neon,(pi/2,0,0),vert=True); text('BAR',f-.9,y_+.15,5.1,1.25,neon,(pi/2,0,pi),vert=True); tube([(f-1.47,y_-.15,3.38),(f-.33,y_-.15,3.38),(f-.33,y_-.15,6.82),(f-1.47,y_-.15,6.82),(f-1.47,y_-.15,3.38)],.025,neong,None,8)
    for p,e,c in(((f-1.6,9.,2.0),160,'#ff9d48'),((f-1.6,2.6,5.0),70,'#ff3a24')): l=bpy.data.lights.new('bl','POINT'); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=.5; o=bpy.data.objects.new('bl',l); o.location=p; s.collection.objects.link(o)
# ---------- cars of the fifties
def loftm(St,prof,m,par,sub=2,name='lo'):
    V=[];F=[]; n=len(prof(St[0]))
    for q in St: V+=prof(q)
    for i in range(len(St)-1):
        for j in range(n): F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    F+=[tuple(range(n)),tuple(range((len(St)-1)*n,len(St)*n))[::-1]]; o=new(name,V,F,m,True,par); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub; return o
def sedan(par,pm,glassed=True,lights=False):
    def prof(q):
        y,w,lo,sh_,top=q; h=[(0,lo),(.85*w,lo),(w,lo+.12),(w,sh_-.10),(.93*w,sh_),(.5*w,top),(0,top)]; return [(x,y,z) for x,z in h]+[(-x,y,z) for x,z in h[1:-1]][::-1]
    loftm([(-2.62,.72,.42,.76,.80),(-2.55,.86,.36,.84,.92),(-2.2,.92,.30,.88,1.02),(-1.2,.93,.28,.90,1.06),(-.4,.94,.28,.92,1.03),(.9,.94,.28,.92,1.0),(1.7,.93,.30,.90,.98),(2.4,.88,.34,.84,.90),(2.62,.74,.42,.76,.80)],prof,pm,par)
    cab=[(-.95,.74,1.0),(-.35,.62,1.52),(.75,.62,1.53),(1.45,.72,1.0)]
    if glassed: new('cab',[(sg*(w+.0),y,z) for y,w,z in cab for sg in(-1,1)],[(0,1,3,2),(2,3,5,4),(4,5,7,6),(0,2,4,6),(1,7,5,3)],shopd,False,par)
    else: B(-.66,.66,-.95,-.72,.95,1.06,dark,.03,par); B(-.68,.68,.15,.75,.4,.72,mat('seat','#4b3528',.7),.08,par,4); B(-.68,.68,.66,.86,.5,1.18,mat('seat','#4b3528',.7),.07,par,4)
    for sg in(-1,1): tube([(sg*w,y,z) for y,w,z in cab],.035,pm if glassed else dark,par,8); rod((sg*.64,.25,1.52),(sg*.76,.28,1.0),.03,pm,par,n=8)
    loftm([(-.48,.50,1.50,1.515,1.52),(-.30,.63,1.45,1.55,1.58),(.3,.67,1.45,1.58,1.63),(.75,.63,1.45,1.55,1.59),(.92,.50,1.47,1.49,1.50)],lambda q:[(x,q[0],z) for x,z in((0,q[2]),(.8*q[1],q[2]),(q[1],q[2]+.01),(.6*q[1],q[3]),(0,q[4]),(-.6*q[1],q[3]),(-q[1],q[2]+.01),(-.8*q[1],q[2]))],pm,par)
    for sg in(-1,1):
        for y in(-1.62,1.62): cyl((sg*.70,y,.35),(sg*.945,y,.35),.35,rubber,par,28); cyl((sg*.94,y,.35),(sg*.955,y,.35),.24,cream,par,28); cyl((sg*.95,y,.35),(sg*.975,y,.35),.16,chrome,par,24,.09)
        cyl((sg*.70,-2.52,.74),(sg*.70,-2.66,.74),.125,chrome,par,24); cyl((sg*.70,-2.655,.74),(sg*.70,-2.668,.74),.105,mat('hl_on','#fff0cc',.3,emit=18) if lights else mat('hl_off','#cfd2cf',.15,coat=1),par,24); B(sg*.76-.06,sg*.76+.06,2.5,2.66,.60,.84,mat('tl','#7a120c',.3,emit=.6),.03,par); rod((sg*.945,-2.1,.62),(sg*.945,2.2,.62),.014,chrome,par,n=8)
    for y in(-2.72,2.70): tube([(-.90,y*.94,.45),(-.80,y,.45),(.80,y,.45),(.90,y*.94,.45)],.075,chrome,par,12)
    B(-.50,.50,-2.66,-2.55,.52,.68,dark,.02,par); [rod((-.48,-2.665,z),(.48,-2.665,z),.013,chrome,par,n=8) for z in(.54,.60,.66)]
PC=[mat(f'pc{i}',c,.25,coat=1) for i,c in enumerate(('#27414f','#7a1f1c','#b9b196','#1d1f22','#4a6b58','#8a8f8e'))]
def clone(o,par):
    c=bpy.data.objects.new(o.name,o.data); c.matrix_local=o.matrix_local.copy(); c.parent=par; s.collection.objects.link(c)
    for m_ in o.modifiers:
        q=c.modifiers.new('b',m_.type)
        if m_.type=='BEVEL': q.width=m_.width; q.segments=m_.segments; q.limit_method='NONE'
        else: q.levels=q.render_levels=m_.levels
    return c
TC=[]
for i,p in enumerate(PC):
    with part('_tm'): t=group('tc'); sedan(t,p); TC.append(t)
bpy.context.view_layer.update()
def parked(x,y,i,rz): t=group('pk',(x,y,0)); t.rotation_euler=(0,0,rz); [clone(c,t) for c in TC[i].children]
with part('cars'):
    i=0
    for sg in(-1,1):
        y=-38.
        while y<175:
            if not(sg<0 and -6<y<9): parked(sg*(SW-1.15)+g_.uniform(-.08,.08),y,(i*5+2)%6,0 if sg<0 else pi)
            y+=g_.uniform(5.9,7.6)+(6 if g_.random()<.2 else 0); i+=1
with part('mcar'): O['mcar']=group('mcar'); sedan(O['mcar'],PC[4],False,True)
with part('mcarl'):
    for sg in(-.7,.7): l=bpy.data.lights.new('jl','SPOT'); l.energy=900; l.spot_size=.9; l.spot_blend=.7; l.color=(1,.9,.72); o=bpy.data.objects.new('jl',l); s.collection.objects.link(o); o.parent=O['mcar']; o.location=(sg,-2.75,.74); o.rotation_euler=(pi/2-.06,0,pi)
with part('bus'):
    g=O['bus']=group('bus'); bg_=mat('busg','#2f5a45',.3,coat=.8); B(-1.25,1.25,-5,5,.45,1.55,bg_,.22,g,5); B(-1.25,1.25,-5,5,2.45,3.0,cream,.26,g,5); B(-1.18,1.18,-4.9,4.9,1.2,2.7,dark,.05,g); gi=mat('bgi','#ffdca0',.5,emit=.75)
    for sg in(-1,1):
        [B(sg*1.20-.03,sg*1.20+.03,y-.55,y+.55,1.62,2.38,gi,.02,g) for y in np.arange(-2.7,4.6,1.3)]; [cyl((sg*.9,y,.48),(sg*1.27,y,.48),.48,rubber,g,28) for y in(-3.3,3.2)]; [cyl((sg*1.26,y,.48),(sg*1.28,y,.48),.28,steel,g,24) for y in(-3.3,3.2)]; cyl((sg*.85,-5.0,.85),(sg*.85,-5.06,.85),.14,mat('hl_on','#fff0cc',.3,emit=18),g,20); B(sg*.6-.5,sg*.6+.5,-5.02,-4.9,1.6,2.45,gi,.03,g)
    B(-1.29,-1.20,-4.65,-3.9,.45,2.42,gi,.02,g); B(-1.35,-1.2,-4.72,-4.65,.4,2.5,bg_,.02,g); B(-1.35,-1.2,-3.9,-3.83,.4,2.5,bg_,.02,g); B(-.6,.6,-5.03,-4.9,2.55,2.85,dark,.03,g); text('3',0,-5.05,2.7,.3,gi,(pi/2,0,0),g,.005); rod((-1.2,-5.03,.5),(1.2,-5.03,.5),.07,chrome,g)
# ---------- small high-wing plane, about 9.8 m span
glassp=mat('glassp','#aebfc9',.03,coat=1)
def plane(name,c1,c2):
    with part(name):
        g=O[name]=group(name)
        def prof(q):
            y,w,lo,hi,r=q; m=(lo+hi)/2; h=(hi-lo)/2; return [(w*np.sign(math.cos(a))*abs(math.cos(a))**r,y,m+h*np.sign(math.sin(a))*abs(math.sin(a))**r) for a in np.linspace(0,2*pi,17)[:-1]]
        loftm([(-1.98,.16,1.02,1.34,1.),(-1.92,.34,.86,1.47,.9),(-1.6,.46,.74,1.56,.75),(-1.0,.50,.70,1.60,.6)],prof,c2,g)                      # cowling
        loftm([(-1.0,.50,.70,1.18,.45),(-.9,.50,.70,1.20,.45),(.9,.50,.72,1.22,.5),(1.0,.49,.73,1.24,.5)],prof,c1,g)                                  # cabin lower part
        loftm([(.88,.49,.73,2.02,.6),(1.05,.46,.76,1.97,.6),(1.9,.32,.92,1.72,.8),(3.1,.17,1.12,1.52,.9),(4.3,.06,1.28,1.44,1.)],prof,c1,g)             # tail cone
        B(-.47,.47,-1.02,-.72,1.5,1.60,dark,.03,g); B(-.46,.46,-.80,-.72,1.25,1.56,dark,.02,g); [cyl((x,-.72,1.44),(x,-.71,1.44),.055,cream,g,18) for x in(-.3,-.15,0,.15,.3)]
        for sg in(-1,1): tube([(sg*.47,-1.0,1.58),(sg*.45,-.62,2.02)],.022,c1,g,8); rod((sg*.49,-.02,1.2),(sg*.46,.0,2.02),.02,c1,g,n=8); rod((sg*.49,.85,1.2),(sg*.46,.88,2.0),.025,c1,g,n=8); rod((sg*.49,-.75,1.20),(sg*.49,.85,1.22),.025,c1,g,n=8)
        B(-.42,.42,.42,.56,.80,1.52,mat('pseat','#3d2a20',.7),.06,g,4); B(-.44,.44,.0,.5,.78,.98,mat('pseat','#3d2a20',.7),.06,g,4); B(-.45,.45,.86,.90,1.2,2.0,mat('pback','#4a4038',.9),0,g)
        # wing: airfoil from tip to tip
        pr=[(-.75,2.10),(-.70,2.17),(-.45,2.25),(0,2.25),(.45,2.18),(.78,2.11),(.45,2.07),(0,2.03),(-.5,2.03),(-.70,2.06)]; xs=[-4.9,-4.82,-4.5,-2.6,0,2.6,4.5,4.82,4.9]; k=[.55,.8,.97,1,1,1,.97,.8,.55]; V=[(x,y*q,2.13+(z-2.13)*q+.035*abs(x)*.6) for x,q in zip(xs,k) for y,z in pr]; n=len(pr); new('wing',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(xs)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(xs)-1)*n,len(xs)*n))],c1,True,g)
        for sg in(-1,1): B(sg*4.35-.48,sg*4.35+.48,-.72,.74,2.155,2.275,c2,.05,g,4); tube([(sg*.48,-.1,.86),(sg*2.5,-.15,2.08)],.028,c1,g,10); tube([(sg*.48,.1,.86),(sg*2.5,.35,2.06)],.022,c1,g,10)
        for sg in(-1,1): tube([(sg*.40,-.55,.80),(sg*.75,-.52,.50),(sg*1.0,-.5,.22)],.035,c1,g,10); cyl((sg*.96,-.5,.20),(sg*1.10,-.5,.20),.20,rubber,g,28); cyl((sg*1.095,-.5,.2),(sg*1.11,-.5,.2),.09,steel,g,18)
        new('fin',[(x,y,z) for x in(-.03,.03) for y,z in((3.3,1.52),(3.9,2.18),(4.35,2.30),(4.62,2.1),(4.66,1.3),(4.2,1.25))],[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],c2,False,g)
        new('stab',[(x,y,z) for z in(1.40,1.45) for x,y in((-1.5,4.05),(-1.35,3.75),(0,3.45),(1.35,3.75),(1.5,4.05),(1.4,4.45),(0,4.5),(-1.4,4.45))],[tuple(range(8))[::-1],tuple(range(8,16))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)],c1,False,g)
        tube([(0,4.05,1.25),(0,4.3,1.05)],.03,steel,g); cyl((-.03,4.34,1.02),(.03,4.34,1.02),.075,rubber,g,18)
        # propeller: blades and a faint turning disc
        q=O[name+'_pr']=group('pr',(0,-2.02,1.18)); q.parent=g; ball(0,-.02,0,.11,c2,(1,1.5,1),q,n=18)
        with part(name+'_bl'): B(-.05,.05,-.015,.015,-.92,.92,mat('prop','#26221e',.4),.014,q)
        with part(name+'_sp'): n=48; new('disc',[(.92*math.cos(a),0,.92*math.sin(a)) for a in np.linspace(0,2*pi,n+1)[:-1]],[tuple(range(n))],DISC,False,q)
def discmat():
    m=bpy.data.materials.new('disc'); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; nt.nodes.clear(); tc=nt.nodes.new('ShaderNodeTexCoord'); g=nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type='RADIAL'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(pi/2,0,0); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],g.inputs[0]); w=nt.nodes.new('ShaderNodeMath'); w.operation='SINE'; k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=4*pi; L(g.outputs[1],k.inputs[0]); L(k.outputs[0],w.inputs[0]); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=-1; r.inputs[3].default_value=.05; r.inputs[4].default_value=.28; L(w.outputs[0],r.inputs[0]); t=nt.nodes.new('ShaderNodeBsdfTransparent'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=hx('#c9b9a4'); mx=nt.nodes.new('ShaderNodeMixShader'); L(r.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(d.outputs[0],mx.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0]); return m
DISC=discmat(); pw=mat('pw','#d9d5ca',.32,'#cdc8bc',1,.02,coat=.7); pr_=mat('pr','#b3201a',.28,'#a31b16',1,.02,coat=.8); pg=mat('pg','#234a63',.28,coat=.8); pc_=mat('pcr','#c9bf9c',.35,coat=.6)
plane('plane',pw,pr_); plane('plane2',pc_,pg)
# ---------- the sleeping city from above
CX=3000.
def citymat():
    m=mat('city','#3a3230',.9); nt=m.node_tree; L=nt.links.new; b=nt.nodes['Principled BSDF']; n=512; im=np.zeros((n,n,3),np.uint8); q=np.random.default_rng(3); im[:]=(13,11,10)
    for i in range(64):
        for j in range(64): r=q.random(); c=(255,178,92) if r<.05 else (255,214,150) if r<.08 else (24,26,32); cv2.rectangle(im,(j*8+2,i*8+1),(j*8+5,i*8+6),c,-1)
    a=np.ones((n,n,4),np.float32); a[...,:3]=im/255.; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.new('cityw',n,n); t.image.pixels.foreach_set(a.ravel()); t.image.pack(); t.interpolation='Closest'; L(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.6; return haze(m,1500.,'#1d2230',.5)
with part('city'):
    V=[];F=[];U=[]; q=np.random.default_rng(5); RF=Bx(); pts=[]; cm=citymat()
    def bld(x0,x1,y0,y1,h):
        n=len(V); u0=q.integers(0,64)/64; w0=q.integers(0,64)/64
        for (a,b),(c,d) in zip(((x0,y0),(x1,y0),(x1,y1),(x0,y1)),((x1,y0),(x1,y1),(x0,y1),(x0,y0))):
            n=len(V); L_=math.hypot(c-a,d-b); V.extend([(a,b,0),(c,d,0),(c,d,h),(a,b,h)]); F.append((n,n+1,n+2,n+3)); ul=round(L_/2.6)/64; vh=round(h/3.1)/64; U.extend([(u0,w0),(u0+ul,w0),(u0+ul,w0+vh),(u0,w0+vh)]); u0+=ul
        RF(x0,x1,y0,y1,h-.1,h+.4)
        if q.random()<.35: RF(x0+3,x0+6,y0+3,y0+7,h,h+3)
    for i in range(-11,12):      # blocks: avenues along y every 62 m, streets every 46 m
        for j in range(-22,23):
            x=CX+i*62; y=j*46; 
            if x<CX-560: continue
            for a in np.arange(x-20,x+21,40): [pts.append((a+(-5 if a<x else 5)+0,y+o,7)) for o in(-20,0)]
            if i==0 and j in(0,1): continue
            X=x-21; 
            while X<x+20: w=min(q.uniform(10,15),x+21-X); [bld(X+.15,X+w-.15,c,d,q.choice([15.5,18.6,18.6,21.7,12.4])) for c,d in((y-17,y-2.5),(y+2.5,y+17))]; X+=w
    o=new('bl',V,F,cm); u=o.data.uv_layers.new(); u.data.foreach_set('uv',np.array(U,'f4').ravel()); RF.out(haze(mat('roof','#23242a',.9,'#17181c',.05),1500.)); B(CX-560,CX+800,-1200,1200,-.5,0,haze(mat('cstr','#1b1a1a',.6,'#26211c',.02),1500.),0)
    V=[];F=[]
    for x,y,z in pts: n=len(V); r=.75; V+=[(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)]; F+=[(n+a,n+b,n+c) for a in(0,1) for b in(2,3) for c in(4,5)]
    new('lights',V,F,haze(mat('cl','#ffb766',.5,emit=9),2500.))
    V=[];F=[]
    for x,y,z in pts:
        for r_,z_ in((6.5,.03),(4.2,.05),(2.2,.07)): n=len(V); V+=[(x+r_*math.cos(a),y+r_*math.sin(a),z_) for a in np.linspace(0,2*pi,15)[:-1]]; F.append(tuple(range(n,n+14)))
    P_=new('pools',V,F,mat('pool','#4a331f',.9,emit=.10)); P_.data.materials.append(mat('poolb','#6a4626',.9,emit=.18)); P_.data.materials.append(mat('poolc','#8a5a2e',.9,emit=.30)); P_.data.polygons.foreach_set('material_index',[i%3 for i in range(len(F))])
    B(CX-1600,CX-565,-2600,2600,-.6,-.1,mat('river','#0a1018',.16,'#0c141d',.02,.25,.12),0); B(CX-30,CX+30,-18,64,0,.05,mat('field','#0d110c',.95,'#0a0d0a',.1),0); [rod((CX+a,b,0),(CX+a,b,5),.12,cream) for a in(-5,5) for b in(-10,56)]; [rod((CX-5,b,3),(CX+5,b,3),.12,cream) for b in(-10,56)]
# ---------- airfield
AX_=5000.
with part('field'):
    gr=mat('gr','#2f3a24',.95,'#232c1c',.3,.4,8); B(AX_-400,AX_+400,-300,500,-.3,-.02,gr,0); B(AX_-9,AX_+9,-300,300,-.1,0,mat('run','#37373a',.8,'#2b2b2e',.3,.3,40),0); [B(AX_-.2,AX_+.2,y,y+6,0,.006,lane,0) for y in range(-200,300,14)]
    bl=mat('blue','#3f7dff',.4,emit=20); [ball(AX_+x,y,.25,.10,bl,n=8) for x in(-10,10) for y in range(-60,300,16)]
    hg=mat('hg','#5d6a66',.55,'#4b5652',1,.1,metal=.3); HXX=AX_+22; n=26; a=np.linspace(0,pi,n); V=[(HXX+9*math.cos(t),y,2.2+5.2*math.sin(t)) for y in(8,26) for t in a]; new('arch',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],hg,True); new('frontw',[(HXX+9*math.cos(t),8,2.2+5.2*math.sin(t)) for t in a]+[(HXX-9,8,4.2),(HXX+9,8,4.2)][::-1],[tuple(range(n))+(n,n+1)],hg); [B(HXX+x0,HXX+x1,7.9,8.1,0,4.2,hg,0) for x0,x1 in((-9,-6.5),(6.5,9))]; [B(HXX+x,HXX+x+.15,8,26,0,2.3,hg,0) for x in(-9,8.85)]; B(HXX-9,HXX+9,25.9,26,0,8,hg,0); [B(HXX-6.5+i*.8,HXX-6.46+i*.8,7.95,8.0,4.2,7.2-.02*(i-8)**2,dark,0) for i in range(1,17)]
    B(AX_+9,AX_+36,-12,8,-.1,.005,mat('apr','#55534e',.85,'#45433f',.4,.2,20),0); text('FLYING SCHOOL',HXX,7.9,5.0,1.1,cream,(pi/2,0,0),ext=.02); cyl((HXX,7.4,4.55),(HXX,7.4,4.75),.3,iron,r2=.1); ball(HXX,7.4,4.5,.14,lampg,n=14); [B(AX_+x,AX_+x+9,34,37,0,g_.uniform(4,8),mat('tre','#0d120d',1.),1.5) for x in range(-60,80,7)]
    for p,e in(((HXX,7.1,4.3),900),((HXX,15,5),260)): l=bpy.data.lights.new('fl','POINT'); l.energy=e; l.color=hx('#ffc88c')[:3]; l.shadow_soft_size=.15; o=bpy.data.objects.new('fl',l); o.location=p; s.collection.objects.link(o)
# ---------- bar room
RX=6000.
with part('room'):
    wp=mat('wallp','#5b2f27',.85,'#4c2720',5,.1,40); B(RX-5,RX+5,2.2,2.3,0,3.2,wp,0); B(RX-5,RX+5,2.14,2.2,0,1.2,oak,.01); [B(RX-5+i*.6,RX-4.97+i*.6,2.12,2.15,0,1.2,dark,0) for i in range(17)]; B(RX-5,RX+5,-4,2.3,-.1,0,oakh,0); B(RX-5,RX+5,-4,2.3,3.2,3.3,wp,0); [B(RX+x,RX+x+.1,-4,2.3,0,3.2,wp,0) for x in(-5.1,5)]
    B(RX-4.5,RX+4.5,.45,1.05,1.02,1.08,oakh,.02,seg=3); B(RX-4.4,RX+4.4,.55,1.0,0,1.02,oak,.01); [B(RX-4.3+i*1.1,RX-3.4+i*1.1,.53,.56,.2,.85,oakh,.015) for i in range(8)]; rod((RX-4.4,.40,.22),(RX+4.4,.40,.22),.025,brass)
    B(RX-3.4,RX+3.4,1.98,2.18,1.35,1.39,oak,.01); B(RX-3.4,RX+3.4,1.98,2.18,1.85,1.89,oak,.01); B(RX-3.0,RX+3.0,2.13,2.16,1.2,2.5,mat('mirr','#8a8c8c',.06,metal=1),.0); [B(RX+a,RX+a+.1,2.05,2.2,1.0,2.7,oak,.02) for a in(-3.5,3.4)]; B(RX-3.6,RX+3.6,2.02,2.2,2.55,2.75,oak,.03)
    bm=[mat(f'bo{i}',c,.08,coat=1) for i,c in enumerate(('#5a2c10','#20401f','#8a4a12','#2b1a12','#a07a3a'))]; lb=[cream,mat('lb1','#9a2a20',.8),mat('lb2','#c9a545',.8)]
    for z in(1.39,1.89):
        x=RX-3.25
        while x<RX+3.25: r=g_.uniform(.034,.045); h=g_.uniform(.17,.22); m=bm[g_.integers(5)]; cyl((x,2.07,z),(x,2.07,z+h),r,m,n=16); cyl((x,2.07,z+h),(x,2.07,z+h+.05),r,m,n=16,r2=.013); cyl((x,2.07,z+h+.05),(x,2.07,z+h+.11),.013,m,n=10); cyl((x,2.07,z+.04),(x,2.07,z+.12),r+.001,lb[g_.integers(3)],n=16); x+=g_.uniform(.10,.19)
    for x in(-2.2,0,2.2): rod((RX+x,.6,2.45),(RX+x,.6,3.2),.008,dark,n=6); cyl((RX+x,.6,2.28),(RX+x,.6,2.46),.20,mat('shg','#1f5a3c',.3,coat=1),r2=.06); ball(RX+x,.6,2.27,.055,lampg,n=12); l=bpy.data.lights.new('rl','POINT'); l.energy=42; l.color=hx('#ffbf80')[:3]; l.shadow_soft_size=.08; o=bpy.data.objects.new('rl',l); o.location=(RX+x,.6,2.16); s.collection.objects.link(o)
    for x in(-2.9,-1.9,-.55,.55,1.9,2.9): cyl((RX+x,-.05,.70),(RX+x,-.05,.76),.17,mat('sto','#7a1f1c',.4,coat=.5),n=24); rod((RX+x,-.05,0),(RX+x,-.05,.70),.03,chrome,n=12); cyl((RX+x,-.05,0),(RX+x,-.05,.03),.2,chrome,n=24)
    # clock at five to three, pictures, beer glasses
    cx,cz=RX+1.35,2.86; cyl((cx,2.2,cz),(cx,2.10,cz),.22,oak,n=36); cyl((cx,2.11,cz),(cx,2.085,cz),.19,cream,n=36); [B(cx+.16*math.sin(a)-.006,cx+.16*math.sin(a)+.006,2.078,2.086,cz+.16*math.cos(a)-.014,cz+.16*math.cos(a)+.014,dark,0) for a in np.linspace(0,2*pi,13)[:-1]]; [rod((cx,2.075,cz),(cx+l*math.sin(a),2.075,cz+l*math.cos(a)),.006,dark,n=6) for l,a in((.10,math.radians(88)),(.15,math.radians(-28)))]
beer=mat('beer','#d98a1c',.05,coat=1,emit=.15); foam=mat('foam','#f4ead2',.9,bump=.3,scale=40)
def beerg(n,loc):
    with part(n): g=O[n]=group(n,loc); cyl((0,0,0),(0,0,.115),.032,beer,g,20,.037); cyl((0,0,.115),(0,0,.14),.037,foam,g,20,.038); return g
beerg('beer1',(RX-.20,.60,1.08)); beerg('beer2',(RX+.75,.60,1.08)); beerg('beer3',(RX-1.9,.62,1.08))
with part('room'):
    B(RX-5,RX+5,-3.3,-3.2,0,3.2,wp,0); B(RX-5,RX+5,-3.2,-3.14,0,1.2,oak,.01); [B(RX+x,RX+x+1.5,-3.2,-3.12,1.35,2.5,mat('nwin','#16233c',.1,coat=1,emit=.25),.01) for x in(-3.6,.2)]; [B(RX+x+d,RX+x+d+.07,-3.2,-3.08,1.3,2.55,oak,.01) for x in(-3.6,.2) for d in(-.07,.72,1.5)]; [B(RX+x-.07,RX+x+1.57,-3.2,-3.08,z,z+.07,oak,.01) for x in(-3.6,.2) for z in(1.3,2.48)]
    for x in(-1.2,2.6): ball(RX+x,-3.02,1.95,.10,mat('wl','#ffc07a',.5,emit=7),(1,.7,1.3),n=16); l=bpy.data.lights.new('wl','POINT'); l.energy=26; l.color=hx('#ffb673')[:3]; l.shadow_soft_size=.1; o=bpy.data.objects.new('wl',l); o.location=(RX+x,-2.8,1.95); s.collection.objects.link(o)
    for x in(-1.9,1.4): cyl((RX+x,-2.1,.74),(RX+x,-2.1,.78),.42,oakh,n=30); rod((RX+x,-2.1,0),(RX+x,-2.1,.74),.04,dark); cyl((RX+x+.1,-2.1,.78),(RX+x+.1,-2.1,.92),.035,cream,n=16)
# ---------- court and cell
JX=7000.
with part('court'):
    B(JX-4,JX+4,1.6,1.7,0,4,oak,0); [B(JX-4+i*.9,JX-3.25+i*.9,1.55,1.61,.3,3.4,oakh,.03) for i in range(9)]; B(JX-1.7,JX+1.7,-.75,-.15,0,1.25,oak,.03); B(JX-1.8,JX+1.8,-.85,0,1.25,1.31,oakh,.02); [B(JX-1.6+i*.82,JX-.9+i*.82,-.78,-.74,.2,1.1,oakh,.03) for i in range(4)]; B(JX-.45,JX+.45,.55,.7,.6,2.1,mat('jch','#4a1c16',.5),.08,seg=4); B(JX-4,JX+4,-5,1.7,-.1,0,oak,0); cyl((JX+.55,-.5,1.31),(JX+.55,-.5,1.34),.07,oak,n=24); [B(JX-.9+.02*i,JX-.55+.02*i,-.6,-.35,1.31+.03*i,1.338+.03*i,(cream,PC[1],PC[0])[i],.004) for i in range(3)]
with part('cell'):
    K=JX+100; B(K-2,K+2,1.9,2,0,3,mat('conc','#6f726c',.9,'#5b5e58',1.5,.2,30),0); B(K-2,K+2,-4,2,-.1,0,mat('conc','#6f726c',.9,'#5b5e58',1.5,.2,30),0); [B(K+x,K+x+.1,-1,2,0,3,mat('conc','#6f726c',.9,'#5b5e58',1.5,.2,30),0) for x in(-2.1,2)]; [rod((K-1.9+.15*i,-.42,0),(K-1.9+.15*i,-.42,3),.014,iron,n=12) for i in range(26)]; [B(K-2,K+2,-.45,-.39,z,z+.05,iron,0) for z in(.5,2.1)]; B(K-1.9,K-.6,1.2,1.85,.45,.55,mat('bunk','#4c5a50',.9),.03); B(K+.3,K+.9,1.88,1.95,1.9,2.4,mat('cw','#5a6f92',.5,emit=1.2),0); [rod((K+.3+.12*i,1.87,1.9),(K+.3+.12*i,1.87,2.4),.012,iron) for i in range(6)]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'folk.py')).read())
# ---------- light and camera
for k_ in('fill','key','rim'): O[k_]=area(0,0,0,.6,.6,0,'#ffffff')
SUN=sun((0,0,0),.1,'#8fa9d8',.02)
nt=s.world.node_tree; nt.nodes.clear(); L_=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L_(tc.outputs['Generated'],sp.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); L_(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=hx('#5a4a48'); e[1].position=.6; e[1].color=hx('#141d33'); q=e.new(.16); q.color=hx('#2c3349'); bg=nt.nodes.new('ShaderNodeBackground'); L_(rp.outputs[0],bg.inputs[0]); ow=nt.nodes.new('ShaderNodeOutputWorld'); L_(bg.outputs[0],ow.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.05; cam.clip_end=5000
def at(o,p,t,roll=0): o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
for n in('bl','sp'):
    for p in('plane','plane2'): SETS[p]=[o for o in SETS[p] if o not in SETS[f'{p}_{n}']]
ALL=[o for v in SETS.values() for o in v]
def go(parts,cam_,ppl=(),place={},sky=1.,moon=(.35,(-60,-80,70)),area_={},exp=0,f=0,foc=None,roll=0,spin=True,lamps=1.):
    """place: object -> (x,y,z[,rx,ry,rz]) ; ppl: (name,x,y,z,turn); people in a plane are only named in parts"""
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=foc or (Vector(p)-Vector(t)).length; s.view_settings.exposure=exp
    parts=list(parts); parts+=[f'{q}_{"sp" if spin else "bl"}' for q in('plane','plane2') if q in parts]
    vis=set(o for n in parts+[q[0] for q in ppl] for o in SETS[n])
    for o in ALL: o.hide_render=o not in vis
    for n,x,y,z,r in ppl: O[n].location=(x,y,z); O[n].rotation_euler=(0,0,r)
    for n,q in place.items(): O[n].location=q[:3]; O[n].rotation_euler=q[3:6] if len(q)>3 else (0,0,0)
    for l in LAMPS: l.data.energy=1500*lamps
    SUN.data.energy=moon[0]; at(SUN,moon[1],(0,0,0))
    for k in('fill','key','rim'):
        q=area_.get(k); O[k].data.energy=q[2] if q else 0; O[k].hide_render=not q
        if q: at(O[k],*q[:2]); O[k].data.color=hx(q[3])[:3]; O[k].data.size=O[k].data.size_y=q[4] if len(q)>4 else .5
    bg.inputs[1].default_value=sky
def render(path,w=810,spp=16): s.render.resolution_x=w; s.render.resolution_y=w*16//9; s.render.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.denoising_quality='HIGH' if spp>12 else 'FAST'; c.denoising_prefilter='FAST'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
