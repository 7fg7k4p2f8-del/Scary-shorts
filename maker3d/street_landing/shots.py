"""shot(name,u) -> arguments for scene.go"""
import math, scene as S
from mathutils import Vector,Matrix,Euler
pi=math.pi; rad=math.radians; E=S.EY; R=S.RX; J=S.JX; A=S.AX_; C=S.CX; AV=['street','lamps','cars','barf']; Q=rad(-11.5)
def cu(n,pos,d,yaw=0,ang=30,up=0,dz=-.02,dx=0):
    e=Vector(pos[:3])+Matrix.Rotation(pos[3],3,'Z')@E[n]; a=pos[3]+rad(yaw); v=Vector((math.sin(a),-math.cos(a),0)); w=Vector((math.cos(a),math.sin(a),0)); t=e+Vector((0,0,dz))+w*dx; return (tuple(t+v*d+Vector((0,0,up))),tuple(t),ang)
def by(n,pos,d,yaw,e,c,up=.2,size=.5): q=cu(n,pos,d,yaw,up=up); return (q[0],q[1],e,c,size)
def lp(pl,p): return tuple(Vector(pl[:3])+Euler(pl[3:6]).to_matrix()@Vector(p))      # point on the plane -> world
def inpl(n,pl,cam,ang,dz=-.03,pw=7,c='#ffb878',k='plane',dark=False,**kw):      # the pilot's face through the windscreen; light from the instruments and the street
    t=Vector(E[n])+Vector((0,0,dz)); p=lp(pl,cam); return dict(dict(parts=AV+[k,n,'wheelc'],cam_=(p,lp(pl,t),ang),place={k:pl},area_=dict(key=(lp(pl,(-.75,-1.5,2.0)),lp(pl,t),pw*3.2,c,.35),fill=(lp(pl,(0,-.62,1.36)),lp(pl,t),pw*.5,'#8fd0b0',.35),rim=(lp(pl,(.5,.8,1.9)),lp(pl,t),pw*1.1,'#8fb0ff',.3)),f=2.4),**kw)
def AIR(y,z,a=-3,x=0.,b=0.): return (x,y,z,rad(a),rad(b),0)
GND=lambda x,y,rz=0.: (x,y,0,Q,0,rz)
def shot(n,u=0.):
    y=lambda a,b:a+(b-a)*u
    # ---- opening
    if n=='hook': return dict(parts=AV+['plane','p_drunk','wheelc'],cam_=((-1.5,-7.5,1.35),(.2,10,4.3-.9*u),y(50,56)),place=dict(plane=AIR(y(11.5,.2),y(4.7,2.7),-3,.1,y(7,-4))),exp=.35)
    if n=='hookb': return dict(parts=AV+['plane','p_drunk','wheelc'],cam_=((-7.4,-3.0,1.5),(1.2,4.5+y(4,-2),2.4),58),place=dict(plane=AIR(y(9,3),y(2.6,1.9),-4,.6,y(-4,2))),exp=.35)
    if n in('drunk','drunkz'): return inpl('p_drunk',AIR(60,11,0),(.34,-1.22,1.80),25,pw=8)
    if n=='laugh': return inpl('p_laugh',AIR(60,11,0),(-.40,-1.22,1.80),26,pw=8)
    if n=='truth': return dict(parts=AV+['plane','p_drunk','wheelc'],cam_=((6.4,4.0,1.4),(.3,y(27,15.5),5.9-1.2*u),46),place=dict(plane=AIR(y(30,18),y(6.6,5.),-3,0,y(-8,6))),exp=.35)
    # ---- 1956, the bar
    if n=='bar': return dict(parts=AV,cam_=((3.2,-7.5,1.5),(11.6,9.0,3.4),50),exp=.35)
    RM=dict(sky=.25,lamps=0,moon=(0,(0,0,1)),spin=False)
    tb=(R+.0,-.02,.02,0); fb=(R-.86,-.02,.02,0); tm=(R,.02,.02,0)
    def room(ppl,cam,key=None,**k): return dict(dict(parts=['room']+k.pop('pp',[]),ppl=ppl,cam_=cam,f=2.6,area_=dict(fill=((R-.6,2.0,1.9),(R,0,1.5),9,'#ffb070',.6)),exp=.3),**RM,**k)
    TP=(R+.27,0,.02,pi); FP=(R-.33,0,.02,pi)
    if n=='toast': p=TP; c=cu('b_toast',p,1.1,20,42,dz=-.10,dx=-.05); return room([('b_toast',*p),('f_laugh',*FP)],c,pp=['beer1'])
    if n=='bet': return room([('b_bet',*TP),('f_bet',*FP)],((R-.03,1.95,1.62),(R-.03,0,1.40),52),foc=1.95)
    if n=='betc': return room([('b_bet2',*TP),('f_bet',*FP)],cu('b_bet2',TP,.78,-10,32))
    if n=='clock': return room([('ba_wipe',R+.55,1.45,0,0)],((R+.2,-.9,1.55),(R+1.22,2.1,2.45),32),foc=3.2,pp=[])
    # ---- airfield
    FL=dict(lamps=0,sky=.9,moon=(.6,(-60,-60,60)))
    if n=='sneak': i=int(round(u*3)); x=A+16.8-1.5*u; return dict(parts=['field','plane'],ppl=[(f't_sn{i%4}',x,1.3-1.2*u,0,-.55)],cam_=((A+14.2,-5.6,1.25),(A+17.2,2.,1.6),52),place=dict(plane=(A+21.,1.6,0,Q,0,-.25)),spin=False,exp=.55,area_=dict(key=((A+13,-4,3.5),(x,1.3-1.2*u,1.2),150,'#ffc88c',.6)),**FL)
    if n=='shh': p=(A+17.2,-1.,0,-.15); return dict(parts=['field','plane'],ppl=[('t_shh',*p)],cam_=cu('t_shh',p,.95,12,34,dz=-.05),place=dict(plane=(A+19.6,2.8,0,Q,0,-.3)),spin=False,area_=dict(key=by('t_shh',p,1.6,-48,26,'#ffc88c',.5,.4),rim=by('t_shh',p,1.4,150,22,'#9fbcff',.5,.4)),f=2.4,exp=.45,**FL)
    if n=='takeoff': return dict(parts=['field','plane','p_laugh','wheelc'],cam_=((A-5,-19,.8),(A+.3,4,2.4+1.*u),44),place=dict(plane=(A,y(20,-6),y(.0,3.4),rad(y(-2,-9)),rad(4*u),0)),exp=.8,area_=dict(fill=((A-5,-20,5),(A,y(20,-6),1.5),3800,'#ffdcb4',2.5)),**FL)
    # ---- above the city
    def over(pl,cam,tgt,ang,**k): return dict(dict(parts=['city','plane','p_puz','wheelc'],place=dict(plane=pl),cam_=(cam,tgt,ang),lamps=0,sky=.9,moon=(1.5,(70,90,70)),exp=.55,area_=dict(rim=((pl[0]+9,pl[1]+8,pl[2]+9),pl[:3],2600,'#a9c0ff',4))),**k)
    if n=='city': q=y(160,140); return over((C+4,q,130,rad(-2),rad(y(-6,4)),.12),(C+7,q+13,137),(C+1.5,q-14,121),56)
    if n=='city2': q=y(300,270); return over((C+30,q,150,0,rad(8),.2),(C+42,q+22,166),(C+22,q-20,138),54)
    if n=='field': q=y(132,112); return over((C+3,q,104,rad(2),rad(y(4,12)),.0),(C+8,q+13,116),(C+1,q-30,76),62)
    if n in('puz','puzz'): return dict(inpl('p_puz',(C,160,130,0,0,0),(.40,-1.25,1.84),36,pw=8),parts=['city','plane','p_puz','wheelc'],lamps=0,sky=.9,exp=.5)
    # ---- down to the avenue
    def pov(yy,z,a=5,**k): pl=AIR(yy,z,a,.1); return dict(parts=AV+['plane','wheelc'],place=dict(plane=pl),cam_=(lp(pl,(.02,.62,1.83)),lp(pl,(.0,-4,1.95)),62),exp=.45,**k)
    if n=='pov': return pov(y(118,62),y(26,13),6)
    if n=='pov2': return pov(y(52,26),y(7,2.6),2)
    if n=='neon': return dict(parts=AV,cam_=((4.6,27,13),(12.6,4.2,4.6),30),exp=.35)
    if n=='wide': return dict(parts=AV+['plane','p_strain','wheelc'],cam_=((0,-44,3.2),(0,30,7.6-1.7*u),y(12.5,13)),place=dict(plane=AIR(y(56,36),y(13,7.5),0,0,y(7,-5))),exp=.4)
    if n=='post': return dict(parts=AV+['plane','p_strain','wheelc'],cam_=((-9.3,4.5,5.1),(-4.2,17,4.6),58),place=dict(plane=AIR(y(25,14.5),y(5.6,4.4),-2,-2.3,y(-7,-3))),exp=.35)
    if n=='roofs': return dict(parts=AV+['plane','p_strain','wheelc'],cam_=((6.3,-.5,1.9),(4.2,13.5,2.9),52),place=dict(plane=AIR(y(20,10.5),y(3.2,2.3),-3,2.2,y(5,-3))),exp=.35)
    if n in('grit','gritz'): return inpl('p_strain',AIR(40,4,0),(.05,-1.25,1.80),24,pw=9)
    if n in('wheel','wheelz'): return dict(parts=AV+['plane','p_strain','wheelc'],cam_=((-3.0,1.7,.42),(.15,6.8,.95),46),place=dict(plane=AIR(7,.42,-6,.1,3)),f=4,foc=5.6,exp=.4)
    if n=='land': yy=y(13,4.5); return dict(parts=AV+['plane','p_laugh','wheelc'],cam_=((-5.6,-5.2,1.35),(.6,yy-1,1.5),54),place=dict(plane=(.3,yy,0,rad(y(-4,-11.5)),0,0)),exp=.35)
    PK=GND(7.0-1.2,7.,-.0)
    if n=='proud': p=(4.2,2.8,0,-.05); return dict(parts=AV+['plane','wheelc'],ppl=[('t_proud',*p)],cam_=((3.0,-2.5,1.25),(4.9,4.5,1.75),52),place=dict(plane=(4.6,7.6,0,Q,0,-.15)),spin=False,area_=dict(key=by('t_proud',p,2.6,-38,60,'#ffc88c',1.2,.6)),exp=.4)
    def cops(w,p,d,yaw,ang,**k): return dict(dict(parts=AV+['plane','wheelc'],ppl=[(w,*p)],cam_=cu(w,p,d,yaw,ang,dz=-.07),place=dict(plane=(p[0]+1.6,p[1]+5.2,0,Q,0,-.35)),spin=False,area_=dict(key=by(w,p,1.5,-46,26,'#ffc88c',.5,.4),rim=by(w,p,1.5,140,24,'#ff5a3a',.4,.4),fill=by(w,p,1.4,40,5,'#9fb6e0',.1,.8)),f=2.6,exp=.35),**k)
    if n=='cop': return cops('c_jaw',(3.4,1.5,0,0),1.05,12,38)
    if n=='cop2': return cops('c_head',(3.4,1.5,0,0),1.55,-8,42)
    if n=='owner': return cops('o_wave',(3.2,2.,0,0),1.6,10,42)
    if n=='pay': p=(3.6,1.6,0,0); k=cops('t_pay',p,1.35,-14,40); k['cam_']=(k['cam_'][0],(k['cam_'][1][0]-.05,k['cam_'][1][1],k['cam_'][1][2]-.10),40); return k
    if n in('inno','innoz'): return cops('t_inno',(3.4,1.5,0,0),.92,8,32)
    # ---- 1958
    if n=='again': return dict(parts=AV+['plane2','p8','wheelc','bus'],cam_=((2.0,-7.5,1.2),(-.4,10,4.6-1.1*u),y(50,56)),place=dict(plane2=AIR(y(15,2),y(5.6,2.9),-3,-.4,y(-9,6)),bus=(-7.6,2,0)),exp=.35)
    if n=='skid': yc=y(3.2,1.2); return dict(parts=AV+['plane2','p8','wheelc','mcar','mcarl','m_duck','bus'],cam_=((6.4,-5.2,1.15),(-.2,2.6,1.75),54),place=dict(mcar=(-.1,yc,0),plane2=AIR(y(8.5,-.8),y(1.95,1.66),-5,-.1,y(4,-3)),bus=(-7.6,16,0)),exp=.35)
    if n=='motor': t=Vector((.32,.25,1.02)); return dict(parts=AV+['mcar','m_drive','plane2','p8'],cam_=((.14,-1.45,1.42),(.31,.30,1.17),32),place=dict(mcar=(0,0,0),plane2=AIR(7.5,2.5,-3,.2,4)),area_=dict(key=((-.7,-1.5,1.7),(.32,.3,1.15),34,'#ffd9a8',.3),rim=((1.1,.9,1.5),(.32,.3,1.12),9,'#9fbcff',.3)),f=2.8,foc=1.95,exp=.35)
    if n=='jump': h=.42+.55*math.sin(pi*(.15+.8*u))-.1; return dict(parts=AV+['bus','plane2','p8'],ppl=[('b_jump',-9.5-.45*u,-2.5-1.5*u,h,-.35)],cam_=((-10.7,-8.0,1.1),(-9.2,-1.8,1.5),44),place=dict(bus=(-7.6,2,0),plane2=AIR(y(16,10),y(5.0,3.6),-3,1.5,y(-6,4))),area_=dict(key=((-11.5,-6.4,2.6),(-9.5,-3,1.2),80,'#ffc88c',.8)),exp=.35)
    if n=='jumpf': p=(-9.9,-6.,.15,-.1); return dict(parts=AV+['bus'],ppl=[('b_crouch',*p)],cam_=cu('b_crouch',p,1.05,-10,38,dz=-.05),place=dict(bus=(-7.6,.5,0)),area_=dict(key=by('b_crouch',p,1.5,-40,26,'#ffc88c',.5,.4),rim=by('b_crouch',p,1.5,140,16,'#9fbcff',.4,.4)),f=2.6,exp=.35)
    if n=='run': i=int(round(u*6)); return dict(parts=AV+['plane2','wheelc'],ppl=[(f't_run{i%4}',y(2.6,1.4),y(5.5,.2),0,-.1)],cam_=((.5,-4.2,1.1),(2.0,3.4,1.25),42),place=dict(plane2=(3.6,10.5,0,Q,0,.5)),spin=False,area_=dict(key=((-1.5,-3.5,2.8),(1.9,2,1.2),230,'#ffc88c',.8)),exp=.4)
    if n=='itshim': p=(2.0,1.5,0,-.15); return dict(parts=AV+['plane2'],ppl=[('t_look',*p)],cam_=cu('t_look',p,.95,24,34,dz=-.04),place=dict(plane2=(4.2,9.5,0,Q,0,.5)),spin=False,area_=dict(key=by('t_look',p,1.5,-36,28,'#ffc88c',.5,.4),rim=by('t_look',p,1.5,140,22,'#9fbcff',.4,.4)),f=2.4,exp=.4)
    IN=dict(lamps=0,sky=.3,moon=(0,(0,0,1)))
    if n=='judge': i=u>.5; return dict(parts=['court'],ppl=[('j_dn' if i else 'j_up',J,.28,.22,0)],cam_=((J-.45,-2.5,1.45),(J-.02,0,1.66),34),area_=dict(key=((J-2,-2.6,3.4),(J,0,1.7),210,'#ffe2b8',.7),rim=((J+2.4,1.2,3),(J,.3,1.7),40,'#a9c0ff',.6)),f=4,exp=.2,**IN)
    if n in('cell','cellz'): p=(J+100,-.02,0,0); return dict(parts=['cell'],ppl=[('t_cell',*p)],cam_=cu('t_cell',p,1.25,-12,34,dz=-.05),area_=dict(key=by('t_cell',p,1.9,-50,40,'#ffe2b8',1.0,.4),rim=((J+100.6,1.5,2.3),(J+100,0,1.6),26,'#8fb0ff',.5)),f=2.8,exp=.25,**IN)
    # ---- why?
    T8=(R+.27,0,.02,pi); D8=(R-.34,0,.02,pi)
    if n=='tell': return room([('t_tell' if u<.5 else 't_tell2',*T8),('d_doubt',*D8)],((R-.03,1.95,1.62),(R-.03,0,1.40),50),foc=1.95)
    if n in('tellc','tellcz'): return room([('t_tell2',*T8),('d_doubt',*D8)],cu('t_tell2',T8,.80,-14,34,dz=-.05))
    if n in('doubt','doubtz'): return room([('d_doubt2',*D8),('t_tell2',*T8)],cu('d_doubt2',D8,.74,10,32,dz=-.01))
    if n=='dlaugh': return room([('d_laugh',*D8),('t_hurt',*T8)],cu('d_laugh',D8,.95,6,38,dz=-.06))
    if n=='hurt': return room([('t_hurt',*T8),('d_laugh',*D8)],cu('t_hurt',T8,.74,-10,30))
    if n in('tada','tadaz'): return dict(parts=AV+['plane2','wheelc'],ppl=[('t_tada',4.9,2.0,0,-.02),('d_shock',3.7,1.2,0,.05)],cam_=((3.9,-2.6,1.45),(4.33,3.5,1.55),40),place=dict(plane2=(4.8,6.8,0,Q,0,-.1)),spin=False,area_=dict(key=((1.8,-2.2,2.9),(4.2,1.6,1.4),170,'#ffc88c',.7),rim=((7.5,3.5,2.6),(4.3,1.6,1.5),45,'#ff6a4a',.6)),f=4,foc=5.0,exp=.4)
    raise KeyError(n)
