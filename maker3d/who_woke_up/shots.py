"""shot(name,u) -> arguments for scene.state. Names starting with 'c' are the hidden camera."""
import math, scene as S
from mathutils import Vector
pi=math.pi; HALL=['hall','door','out']; CP=(.50,-.62,1.80); CT=(.02,3.2,1.02); CC=(CP,CT,62)
IR=dict(ir=170); K=S.KX
def cu(n,pos,d,yaw=0,ang=30,up=0,dz=-.02,dx=0):
    e=S.eye(n,pos); a=pos[3]+math.radians(yaw); v=Vector((math.sin(a),-math.cos(a),0)); w=Vector((math.cos(a),math.sin(a),0)); t=e+Vector((0,0,dz))+w*dx; return (tuple(t+v*d+Vector((0,0,up))),tuple(t),ang)
def by(n,pos,d,yaw,e,c,up=.2,size=.5): q=cu(n,pos,d,yaw,up=up); return (q[0],q[1],e,c,size)
P0=(-.05,3.2,0,pi)
WALK=[(1.75+.255*i) for i in range(13)]
def shot(n,u=0.):
    C=lambda **k:dict(dict(parts=HALL,cam_=CC,lights=IR,amb=('#ffffff',.012)),**k)
    if n=='cempty': return C()
    if n=='cday': return C(lights=dict(ceil=26,lamp=9),amb=('#33415a',.10))
    if n=='cplace': p=(.32,.03,0,.20); return C(who='place',pos=(.30,.02,0,.12),lights=dict(ceil=26,lamp=9),amb=('#33415a',.10),area_=dict(fill=((-.35,-.6,2.2),(.3,0,1.6),5,'#ffd7a4',.5)))
    if n=='cwalk': i=int(round(u)); y=WALK[i]; x=-.62+.62*min(1,i/2) if i<2 else -.02; return C(who=f'w{i%6}',pos=(x,y,0,pi-(.9 if i==0 else .45 if i==1 else 0)))
    if n=='cstop': return C(who='slump',pos=(-.02,4.0,0,pi))
    if n=='cstare': return C(who='stare',pos=(-.02,3.2,0,.13))
    if n=='cstareZ': p=(-.02,3.2,0,.13); e=S.eye('stare',p); return C(who='stare',pos=p,cam_=(CP,tuple(e+Vector((0,0,-.03))),9.5),lights=dict(ir=170))
    if n=='cgrab': return C(who='grab',pos=(.02,5.38,0,pi))
    if n=='copen': return C(who='grab',pos=(.10,5.10,0,pi),door=-u)
    if n=='cout': i=int(round(u)); return C(who=f'w{i%6}',pos=(.12,5.55+.42*i,-.0,pi),door=-96)
    if n=='cgone': return C(door=-96)
    if n=='cdawn': return C(door=-96,lights=dict(ir=170*(1-u),day=130*u),amb=('#8fa6c4',.012+.05*u))
    if n=='hookz': return C(who='w0',pos=(-.02,4.3,0,pi),cam_=(CP,(-.02,4.3,1.15),34))
    if n=='morn': return dict(parts=HALL,cam_=((.12,.75,1.42),(.02,4.,1.16),50),who='stand',pos=(-.10,2.55,0,pi),door=-24,lights=dict(day=420,sun=5),amb=('#7f93b0',.10),f=2.8,foc=1.8,exp=.35,area_=dict(fill=((.6,.6,2.3),(-.1,2.5,1.2),14,'#c9d6ea',.9)))
    if n=='lock': return dict(parts=HALL,cam_=((.02,5.28,1.26),(.50,6.22,1.09),26),door=-14,lights=dict(day=420,sun=5),amb=('#7f93b0',.16),f=2.0,foc=1.05,exp=.3,area_=dict(key=((-.5,4.6,1.9),(.5,6.2,1.1),9,'#c9d6ea',.6)))
    if n=='worry': p=(-.05,3.0,0,pi); return dict(parts=HALL,cam_=cu('worry',p,.95,-26,28,dz=-.03),who='worry',pos=p,door=-24,lights=dict(day=160),area_=dict(key=by('worry',p,1.3,34,16,'#dfe8f5',.15,.7)),amb=('#7f93b0',.06),f=2.0)
    if n=='shelf': return dict(parts=['shelf'],cam_=((S.SX+.13,-.46,1.475),(S.SX,.05,1.442),30),area_=dict(key=((S.SX-.7,-.7,2.1),(S.SX,.1,1.45),34,'#ffc98a',.35),rim=((S.SX+.8,-.5,1.5),(S.SX,.1,1.45),9,'#7f9fd8',.4)),amb=('#33415a',.10),f=2.2,foc=.50,exp=.2)
    p=(K,.02,0,0); ki=dict(parts=['kit'],lights=dict(scr=5,win=16),amb=('#4a5f80',.07),pos=p)
    if n=='lap': return dict(ki,who='s0',cam_=((K-.62,-1.75,1.32),(K-.02,-.1,1.04),38),f=2.4,foc=1.72,exp=.45)
    if n=='lapS': return dict(ki,who='s0',cam_=((K+.23,.40,1.36),(K,-.72,.885),30),f=2.8,foc=1.24,exp=.3)
    if n=='scr': return dict(ki,who=None,cam_=((K+.05,-.18,.93),(K,-.76,.872),24),f=2.8,foc=.60,exp=.2)
    if n=='shock': return dict(ki,who='s1',cam_=cu('s1',p,.80,-24,28,dz=-.03),f=2.0,exp=.5)
    if n=='eyes': return dict(ki,who='s1',cam_=cu('s1',p,.56,10,21,dz=-.01),f=2.0,exp=.5)
    if n[0] in 'fg' and n[1:].isdigit(): e=S.eye('f16',p); return dict(ki,who=n,cam_=((K+.02,e[1]-.80,e[2]-.13),(K,e[1],e[2]-.035),29),f=1.8,foc=.74,exp=.45,lights=dict(scr=5,win=7),amb=('#4a5f80',.035))
    raise KeyError(n)
