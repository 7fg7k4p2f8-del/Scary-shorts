"""Shared helpers, materials and the small open sports car (generic, 1960s). Car: nose at -y, wheels on z=0, x = its left/right."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
import people as PP, subprocess
from contextlib import contextmanager
from PIL import Image,ImageDraw,ImageFont
s=reset(); s.cycles.transparent_max_bounces=10; O={}; SETS={}; B=box; rg=np.random.default_rng(4)
@contextmanager
def part(n):
    a=set(bpy.data.objects); yield; SETS.setdefault(n,[]).extend(o for o in bpy.data.objects if o not in a)
def cyl(p,q,r,m,par=None,n=28,r2=None):
    p,q=Vector(p),Vector(q); d=(q-p); e=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2
    v=[p+k*d+e@Vector((w*math.cos(a),w*math.sin(a),0)) for k,w in((0,r),(1,r2)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]
    return new('cyl',v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],m,False,par)
def tube(P,r,m,par=None,n=10):
    P=[Vector(p) for p in P]; [rod(a,b,r,m,par,n=n) for a,b in zip(P,P[1:])]
def fnt(n,sz): return ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}',n],text=True),sz)
def imgmat(name,im,rough=.8,emit=0):
    im=im.convert('RGB'); a=np.ones((im.height,im.width,4),np.float32); a[...,:3]=np.array(im)[::-1]/255.; b=bpy.data.images.new(name,im.width,im.height); b.pixels.foreach_set(a.ravel()); b.pack()
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=b; p=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough
    if emit: nt.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    return m
dark=mat('dark','#0c0d10',.6); rubber=mat('rubber','#17181a',.75); chrome=mat('chrome','#e4e7ea',.12,metal=1); metal=mat('metal','#b9bec2',.3,metal=1); white=mat('white','#f0efe9',.6); redm=mat('redm','#c01f22',.45); paint=mat('paint','#c4161c',.22,coat=1); leather=mat('leather','#1b1614',.45); tan_=mat('tan','#8a5a34',.55); wood=mat('wood','#7a4d2c',.5,'#5f3a20',4,.12,None,stretch=(1,1,9)); headl=mat('headl','#fff2cf',.3,emit=14); taill=mat('taill','#ff2010',.3,emit=4); amber=mat('amber','#ffae3a',.3,emit=1); glass=mat('glass','#ffffff',.02,trans=1); paper=mat('paper','#ece4cd',.8); brickr=mat('brickr','#a8482c',.9,'#8b3a24',14,.3); strap=mat('strap','#23262b',.7); lampm=mat('lampm','#fff4d8',.4,emit=12); lampc=mat('lampc','#dfeaff',.4,emit=14); steel=mat('steel','#7d8a90',.5,'#6f7c82',3,.05); greyd=mat('greyd','#3f464c',.7,'#363c42',2,.1)
def loft(k=1.,name='body',m=paint,par=None,sub=2):
    St=[(-1.74,.40,.50,.53,.34),(-1.70,.54,.545,.585,.27),(-1.58,.615,.59,.645,.22),(-1.3,.655,.635,.70,.18),(-.95,.665,.66,.74,.17),(-.5,.665,.685,.775,.17),(0,.665,.70,.785,.17),(.5,.665,.71,.785,.17),(1.0,.665,.70,.775,.17),(1.35,.645,.675,.74,.19),(1.6,.60,.63,.68,.24),(1.70,.53,.57,.61,.31),(1.735,.42,.53,.555,.36)]
    V=[];F=[]
    for y,w,b,c,l in St:
        h=[(0,l),(.80*w,l),(.95*w,l+.05),(1.0*w,(l+b)/2),(.985*w,b-.07),(.90*w,b+.0),(.60*w,b+(c-b)*.72),(0,c)]
        for x,z in h+[(-x,z) for x,z in h[1:-1]][::-1]: V.append((x*k,y,z))
    n=14
    for i in range(len(St)-1):
        for j in range(n): F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    F+=[tuple(range(n)),tuple(range((len(St)-1)*n,len(St)*n))[::-1]]
    o=new(name,V,F,m,True,par); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub; return o
def boolean(o,cs,op):
    for c in cs: q=o.modifiers.new('b','BOOLEAN'); q.object=c; q.operation=op; q.solver='EXACT'
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me
    for p in me.polygons: p.use_smooth=True
    try: me.set_sharp_from_angle(angle=math.radians(35))
    except Exception as x: print(x)
def kill(*o): [bpy.data.objects.remove(x,do_unlink=True) for x in o]
CA=O['car']=group('car'); LID=O['lid']=group('lid',(0,1.02,.775)); LID.parent=CA
AX=(-1.08,1.02)     # wheel centres
with part('car'):
    b=loft(1,'body',paint,CA); cut=[box(-.545,.545,-.20,.93,.27,1.2,dark,.10,seg=4),box(-.50,.50,.985,1.62,.27,1.2,dark,.06,seg=3)]+[cyl((sd*.42,y,.285),(sd*.9,y,.285),.345,dark,n=40) for sd in(-1,1) for y in AX]
    boolean(b,cut,'DIFFERENCE'); kill(*cut)
    for sd in(-1,1):
        for y in AX:
            cyl((sd*.40,y,.285),(sd*.43,y,.285),.345,dark,CA,40); w=cyl((sd*.50,y,.285),(sd*.635,y,.285),.283,rubber,CA,40); cyl((sd*.63,y,.285),(sd*.642,y,.285),.19,metal,CA,36); cyl((sd*.635,y,.285),(sd*.662,y,.285),.105,chrome,CA,30,.05)
            [ball(sd*.643,y+.15*math.cos(a),.285+.15*math.sin(a),.016,dark,(.4,1,1),CA,n=10) for a in np.linspace(0,2*math.pi,11)[:-1]]
        cyl((sd*.47,-1.655,.545),(sd*.47,-1.715,.545),.092,chrome,CA,32); O.setdefault('hl',[]).append(cyl((sd*.47,-1.712,.545),(sd*.47,-1.722,.545),.080,headl,CA,32)); cyl((sd*.49,-1.70,.40),(sd*.49,-1.725,.40),.034,amber,CA,20); cyl((sd*.47,1.69,.50),(sd*.47,1.745,.50),.042,taill,CA,22)
        rod((sd*.668,-.75,.50),(sd*.668,.70,.50),.007,chrome,CA,n=8); [B(sd*.660-.004,sd*.660+.004,y-.004,y+.004,.24,.66,dark,0,CA) for y in(-.16,.62)]; rod((sd*.672,.42,.60),(sd*.672,.53,.60),.010,chrome,CA,n=8)
    # grille, bumpers, plate
    new('gr',[(-.30,-1.752,.36),(.30,-1.752,.36),(.33,-1.755,.42),(.27,-1.752,.495),(-.27,-1.752,.495),(-.33,-1.755,.42)],[(0,1,2,3,4,5)],dark,False,CA); [rod((x,-1.757,.365),(x,-1.757,.49),.005,chrome,CA,n=6) for x in np.linspace(-.27,.27,15)]
    tube([(-.31,-1.757,.36),(.31,-1.757,.36),(.34,-1.76,.42),(.28,-1.757,.50),(-.28,-1.757,.50),(-.34,-1.76,.42),(-.31,-1.757,.36)],.010,chrome,CA)
    for y,sg,z in((-1.80,1,.31),(1.80,-1,.40)): tube([(-.64,y+sg*.22,z),(-.60,y+sg*.09,z),(-.45,y+sg*.01,z),(.45,y+sg*.01,z),(.60,y+sg*.09,z),(.64,y+sg*.22,z)],.030,chrome,CA,12)
    # inside
    B(-.545,.545,-.20,.93,.25,.275,greyd,0,CA); B(-.50,.50,.985,1.62,.25,.275,greyd,0,CA); B(-.53,.53,-.19,-.12,.50,.74,leather,.03,CA,seg=3); [cyl((x,-.12,.63),(x,-.112,.63),.042,white,CA,24) for x in(.16,.27,.38)]; [cyl((x,-.12,.63),(x,-.108,.63),.046,chrome,CA,24) for x in(-.1,)]
    tube([(.55*math.cos(a)*1.0,.365+.585*math.sin(a) if 0 else 0,0) for a in()],.01,leather)
    R_=[(-.55,-.16),(-.55,.86),(-.47,.935),(.47,.935),(.55,.86),(.55,-.16)]; tube([(x,y,.755 if abs(x)<.5 else .728) for x,y in R_],.020,leather,CA)
    [B(x-.035,x+.035,-.1,.5,.27,.38,greyd,.03,CA) for x in(0,)]; rod((0,.05,.38),(0,.02,.55),.010,chrome,CA); ball(0,.02,.56,.022,dark,par=CA,n=16)
with part('seats'):
    for x in(-.27,.27): B(x-.22,x+.22,.02,.48,.27,.40,leather,.05,CA,seg=4); B(x-.22,x+.22,.46,.56,.34,.86,leather,.05,CA,seg=4,rot=(-.16,0,0)); [rod((x+q,.455,.44),(x+q,.535,.82),.004,redm,CA,n=6) for q in(-.1,0,.1)]
with part('wheel'):
    WH=group('wh',(.27,.10,.70)); WH.parent=CA; WH.rotation_euler=(math.radians(68),0,0); n=36; tube([(.185*math.cos(a),.185*math.sin(a),0) for a in np.linspace(0,2*math.pi,n+1)],.011,dark,WH,8); [rod((0,0,-.02),(.18*math.cos(a),.18*math.sin(a),0),.008,chrome,WH,n=8) for a in(.1,math.pi-.1,-math.pi/2)]; cyl((0,0,-.03),(0,0,.012),.035,dark,WH,20); rod((0,0,-.02),(0,0,-.30),.016,dark,WH,n=8)
with part('lid'):
    b=loft(1.0,'lid',paint,None); c=box(-.495,.495,.99,1.615,.60,1.2,dark,.06,seg=3); boolean(b,[c],'INTERSECT'); kill(c); b.parent=LID; b.location=(0,-1.02,-.775+.001); rod((-.05,.56,-.10),(.05,.56,-.10),.010,chrome,LID,n=8)
with part('wind'):
    WI=O['windg']=group('windg'); WI.parent=CA; P=[(-.60,-.20,.76),(-.53,-.02,1.13),(.53,-.02,1.13),(.60,-.20,.76)]; tube(P+[P[0]],.014,chrome,WI); new('gl',[(a,b+.001,c) for a,b,c in P],[(0,1,2,3)],glass,False,WI)
