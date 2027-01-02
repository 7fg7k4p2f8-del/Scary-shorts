"""3D building kit for cutaway diorama Shorts (Blender bpy, Cycles CPU). x = left/right, z = up, camera looks along +y."""
import bpy,math,numpy as np
from mathutils import Vector,Matrix
R=np.random.default_rng(5)
def hx(c,g=2.2): return tuple((int(c[i:i+2],16)/255)**g for i in(1,3,5))+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True
    try: c.denoiser='OPENIMAGEDENOISE'
    except Exception as e: print(e)
    c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
    s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; return s
_m={}
def mat(name,col,rough=.6,col2=None,scale=6,bump=0,bscale=None,emit=0,sss=0,sheen=0,coat=0,trans=0,stretch=(1,1,1),metal=0,detail=6):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); I=b.inputs
    I['Base Color'].default_value=hx(col); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    if emit: I['Emission Color'].default_value=hx(col); I['Emission Strength'].default_value=emit
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.12,.05,.03)
    if sheen: I['Sheen Weight'].default_value=sheen
    if coat: I['Coat Weight'].default_value=coat
    if trans: I['Transmission Weight'].default_value=trans
    if col2 or bump:
        t=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=.62
        nt.links.new(t.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
        if col2:
            r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=hx(col); r.color_ramp.elements[1].color=hx(col2); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.66
            nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],I['Base Color'])
        if bump:
            n2=n
            if bscale: n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bscale; n2.inputs['Detail'].default_value=8; nt.links.new(mp.outputs[0],n2.inputs['Vector'])
            u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.08; nt.links.new(n2.outputs[0],u.inputs['Height']); nt.links.new(u.outputs[0],I['Normal'])
    _m[name]=m; return m
def new(name,v,f,m,smooth=False,par=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if par: o.parent=par
    return o
def group(name,loc=(0,0,0)): o=bpy.data.objects.new(name,None); o.location=loc; bpy.context.scene.collection.objects.link(o); return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.03,par=None,seg=2,rot=None):
    """box given by its limits; origin in its centre"""
    c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); a,b,d=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2
    v=[(i*a,j*b,k*d) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=new('box',v,f,m,par=par); o.location=c
    if rot: o.rotation_euler=rot
    if bev:
        q=o.modifiers.new('b','BEVEL'); q.width=min(bev,a*.95,b*.95,d*.95); q.segments=seg; q.limit_method='NONE'
        if seg>2: o.data.polygons.foreach_set('use_smooth',[True]*6)
    return o
def ball(x,y,z,r,m,s=(1,1,1),par=None,rot=None,n=32):
    v=[];f=[];k=n//2
    for i in range(k+1):
        for j in range(n): a=math.pi*i/k; b=2*math.pi*j/n; v.append((r*s[0]*math.sin(a)*math.cos(b),r*s[1]*math.sin(a)*math.sin(b),r*s[2]*math.cos(a)))
    for i in range(k):
        for j in range(n): f.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    o=new('ball',v,f,m,True,par); o.location=(x,y,z)
    if rot: o.rotation_euler=rot
    return o
def rod(a,b,r,m,par=None,r2=None,n=16):
    """rounded limb from a to b"""
    a,b=Vector(a),Vector(b); d=b-a; L=d.length; r2=r2 or r; v=[];f=[]; P=[]
    for i in range(6): t=math.pi/2*(i/5); P.append((-r*math.cos(t),r*math.sin(t)))
    for i in range(6): t=math.pi/2*(i/5); P.append((L+r2*math.sin(t),r2*math.cos(t)))
    for z,q in P:
        for j in range(n): w=2*math.pi*j/n; v.append((max(q,.0005)*math.cos(w),max(q,.0005)*math.sin(w),z))
    for i in range(len(P)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    o=new('rod',v,f,m,True,par); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def strands(pts,nrm,L,w,m,par=None,droop=.3,jit=.5,name='fur'):
    """many thin blades (grass or fur) as one mesh"""
    n=len(pts); d=nrm+R.normal(size=(n,3))*jit*.5; d/=np.linalg.norm(d,axis=1)[:,None]; s=np.cross(d,R.normal(size=(n,3))); s/=np.linalg.norm(s,axis=1)[:,None]; l=L*R.uniform(.6,1.25,(n,1)); g=np.array([0,0,-1.])*droop*l
    v=np.stack([pts-s*w,pts+s*w,pts+d*l*.55+s*w*.7+g*.3,pts+d*l*.55-s*w*.7+g*.3,pts+d*l+g],1).reshape(-1,3); i=np.arange(n)*5
    f=[(a,a+1,a+2,a+3) for a in i]+[(a+3,a+2,a+4) for a in i]; return new(name,v,f,m,True,par)
def furball(x,y,z,r,m,s=(1,1,1),par=None,n=2600,L=.09,w=.006,rot=None):
    o=ball(x,y,z,r,m,s,par,rot); p=R.normal(size=(n,3)); p/=np.linalg.norm(p,axis=1)[:,None]; q=p/np.array(s); q/=np.linalg.norm(q,axis=1)[:,None]
    q=q+np.array([0,0,-.7]); q/=np.linalg.norm(q,axis=1)[:,None]; strands(p*r*np.array(s)*.985,q,L,w,m,o,.25,.35); return o
def area(x,y,z,sx,sy,power,col,rot=(0,0,0)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=power; l.color=hx(col)[:3]; o=bpy.data.objects.new('a',l); o.location=(x,y,z); o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def sun(rot,power,col,ang=.03): l=bpy.data.lights.new('s','SUN'); l.energy=power; l.color=hx(col)[:3]; l.angle=ang; o=bpy.data.objects.new('s',l); o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def show(o,v):
    o.hide_render=not v
    for c in o.children: show(c,v)
def picture(name,arr,strength=3):
    """glowing picture material from an RGB uint8 array; use on a plane from screen()"""
    H,W=arr.shape[:2]; im=bpy.data.images.new(name,W,H); a=np.ones((H,W,4),np.float32); a[...,:3]=arr[::-1]/255.; im.pixels.foreach_set(a.ravel()); im.pack()
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; e=nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=strength; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); return m
def screen(x0,x1,y,z0,z1,m,par=None):
    o=new('scr',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],m,par=par); u=o.data.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    return o
