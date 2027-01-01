"""shot(name,u) -> arguments for scene.state"""
import math, numpy as np, scene as S
from mathutils import Vector
pi=math.pi; M=S.MX; E=S.EX; X=S.CX; LAKE=['water','land','trees']; SKY='#cfc9bb'
def cu(n,pos,d,yaw=0,ang=30,up=0,dz=-.02,dx=0):
    e=Vector(pos[:3])+S.Matrix.Rotation(pos[3],3,'Z')@S.EY[n]; a=pos[3]+math.radians(yaw); v=Vector((math.sin(a),-math.cos(a),0)); w=Vector((math.cos(a),math.sin(a),0)); t=e+Vector((0,0,dz))+w*dx; return (tuple(t+v*d+Vector((0,0,up))),tuple(t),ang)
def by(n,pos,d,yaw,e,c,up=.2,size=.5): q=cu(n,pos,d,yaw,up=up); return (q[0],q[1],e,c,size)
def ride(a,r,D,hd=0.,dz=0.):      # a barge on the slope of the funnel: place, turned along the stream, leaning inwards
    z=float(S.funnel(np.array(r),D)); e=.5; sl=math.atan(float(S.funnel(np.array(r+e),D)-S.funnel(np.array(r-e),D))/(2*e)); R=S.Matrix.Rotation(a,3,'Z')@S.Matrix.Rotation(-sl,3,'Y')@S.Matrix.Rotation(pi/2+hd,3,'Z'); q=R.to_euler(); return (r*math.cos(a),r*math.sin(a),z+.1+dz,q.x,q.y,q.z)
def mist(n,R,z,r,al,c='#e4dfd2',seed=1,zs=3): g=np.random.default_rng(seed); return [(R*math.cos(a),R*math.sin(a),z+g.uniform(-zs,zs),r*g.uniform(.7,1.3),al,c) for a in np.linspace(0,2*pi,n,endpoint=False)+g.uniform(0,1,n)]
def whirl(u,D,cam,nb=6,ph0=0,r0=62,rig=None,**k):
    pl={}; P=list(LAKE)
    for i in range(nb): r=(r0-6*i)*(1-.28*u); a=i*2.25+.5+1.1*u*(60/r)**.8; P.append(f'b{i}'); pl[f'b{i}']=ride(a,max(r,17),D,.25*math.sin(i*5))
    if rig: P.append('rig'); pl['rig']=rig
    return dict(dict(parts=P,cam_=cam,place=pl,wat_=dict(D=D,ph=ph0+.55*u),sky=(.85,SKY),sunp=(3.6,(-90,40,48),'#ffe2b8'),puffs=mist(5,5,-D*.8,8,.20)),**k)
DK=4.06
def deck(ppl,cam,lean=0,**k): return dict(dict(parts=['rig']+LAKE,cam_=cam,ppl=ppl,wat_=dict(D=0),sky=(.9,SKY),sunp=(4.2,(-40,-70,38),'#ffdcae'),f=2.8,roll=lean),**k)
def shoreY(x): return -float(S.shore(math.atan2(-172,x)))
def stand(n,x,y,turn): return (n,x,y,S.gz(x,y),turn)
SY=shoreY(0)-6.5; WY_=shoreY(0)
def onshore(ppl,cam,**k): return dict(dict(parts=LAKE+['grass'],cam_=cam,ppl=ppl,wat_=dict(D=0,amp=.6),sky=(.9,SKY),sunp=(4.,(-60,80,40),'#ffdfb4'),f=2.8),**k)
def mine(cam,ppl=(),parts=(),e=330.,**k): return dict(dict(parts=['mine']+list(parts),cam_=cam,ppl=ppl,mine=e,sunp=(0,(0,0,1),'#ffffff'),sky=(.05,'#6f7f92'),f=2.8),**k)
def flood(y,n=6,u=0.,seed=1,x0=0.,sp=6.):
    g=np.random.default_rng(seed); pl={'flood':(M,-16+1.2*u,0)}; P=['flood','drums']
    for i in range(7): pl[f'd{i}']=(M+x0+g.uniform(-sp,sp),y+1.5+1.15*i+g.uniform(-.4,.4),(.60+.0*i)+.12*math.sin(i*2+u*5),pi/2+g.uniform(-.4,.4)+u*1.3*(-1)**i,g.uniform(-.5,.5)+u*.8,g.uniform(0,3))
    return P,pl
def shot(n,u=0.):
    # ---- the lake
    if n=='hook': D=25+4*u; return whirl(u,D,((-12+6*u,-74+6*u,38-3*u),(0,2,-9),50),6)
    if n=='hookb': return whirl(u,30,((-30,-31,9-1.5*u),(-2,1,-15),52),5,ph0=.6,r0=44)
    if n=='deep': return whirl(u,31,((3,-26,15),(0,2,-20),56),3,ph0=1.2,r0=34)
    if n=='calm': return dict(parts=LAKE+['rig'],cam_=((26,-62,9),(0,0,17),50),place=dict(rig=(0,0,0)),wat_=dict(D=0),sky=(.9,SKY),sunp=(4.,(-90,-50,40),'#ffdcae'),exp=.05)
    if n in('pull','pullz'): i=int(round(u)); a=[((0,-.16),pi*0)]; p1=('dr_pull%d'%i,1.15,.47-.03*i,DK,0); p2=('rn_pull%d'%i,1.72,-.49,DK,pi); return deck([p1,(*('rn_pull%d'%i,1.72,.52-.03*i),DK,0)],((.9,-1.75,DK+1.72),(1.3,.3,DK+1.33),48),place=dict(tong=(0,0,DK+1.19)),parts=['rig','tong']+LAKE)
    if n=='strain': p=('dr_pull1',1.15,.44,DK,0); return deck([p,('rn_pull1',1.72,.49,DK,0)],cu('dr_pull1',p[1:],1.0,-14,34,dx=-.01),place=dict(tong=(0,0,DK+1.19)),parts=['rig','tong']+LAKE)
    if n=='stuck': return deck([('dr_look',.15,.95,DK,0)],((.55,-2.1,DK+1.1),(.05,.3,DK+1.05),44),foc=2.6)
    if n=='tiltf': p=(1.2,.4,DK,0); return deck([('dr_bal',*p),('rn_bal',2.3,1.6,DK,.3)],cu('dr_bal',p,1.5,-16,40,dz=-.12),lean=-4-13*u)
    if n=='tilt': return dict(parts=LAKE+['rig'],cam_=((26,-52,6),(0,0,19),54),place=dict(rig=(0,0,-1.5*u,math.radians(-3*u),math.radians(-15*u),0)),wat_=dict(D=.01,ph=.3*u,foam=1,splash=((-7,0,9,.5+.4*u),)),sky=(.9,SKY),sunp=(4.,(-90,-50,40),'#ffdcae'),puffs=[(-8,-4,1,6,.35*u,'#eee9dc'),(-6,4,1,6,.3*u,'#eee9dc')])
    if n=='boat': y=-62-9*u; b=.06*math.sin(u*14); return dict(parts=LAKE+['rig','boat','wake'],cam_=((1.5,y-3.5,1.35),(-.55,y+2,1.55),56),ppl=[('dr_sit',-.05,y+1.35,.02+b,0),('rn_sit',.05,y-.35,.02+b,0)],place=dict(boat=(0,y,.10+b,-.03,b*.5,0),wake=(0,y,.05),rig=(-3,0,-4-3*u,math.radians(-5),math.radians(-20-6*u),0)),wat_=dict(D=2,ph=.2*u),sky=(.9,SKY),sunp=(4.2,(70,-80,45),'#ffdcae'),f=5.6,foc=4.2,area_=dict(fill=((3,y-5,3),(0,y,1),160,'#fff0dc',2)))
    if n=='sink': z=-6-38*u; return dict(parts=LAKE+['rig'],cam_=((-24,-44,5),(1,0,11-6*u),52),place=dict(rig=(0,0,z,math.radians(-6-4*u),math.radians(20+12*u),0)),wat_=dict(D=3+5*u,ph=.9*u,splash=((3,0,10,.9),)),sky=(.85,SKY),sunp=(4.,(-90,-50,40),'#ffdcae'),puffs=mist(6,8,2,8,.45,zs=1))
    if n in('watch','watchz'): a,b=stand('dr_head',-.32,SY,pi),stand('rn_head',.45,SY-.25,pi-.1); return onshore([a,b],((.05,SY+2.9,a[3]+1.50),(.04,SY,a[3]+1.40),43),area_=dict(key=((3,SY+4,a[3]+3),(0,SY,a[3]+1.4),60,'#fff0dc',1.5)))
    if n=='ten': p=stand('dr_puz',0,SY,pi)[1:]; return onshore([('dr_puz',*p)],cu('dr_puz',p,.86,16,30,dz=-.01),f=2.2,area_=dict(key=((1.8,SY+2.5,p[2]+2.4),(0,SY,p[2]+1.6),26,'#fff0dc',1.)))
    # ---- cross-section
    if n=='cut': z=4.5-27*u; return dict(parts=['cut'],cam_=((X+2.5-1.5*u,-26+7*u,z+2.5*(1-u)),(X,4,z-1.2*(1-u)),50),sky=(.75,'#cfd6dc'),sunp=(3.,(-40,-80,60),'#ffe9cc'),area_=dict(key=((X-9,-14,z+5),(X,3,z-2),900,'#ffe9cc',5)),exp=-.1)
    if n=='cutin': return dict(parts=['cut','cutflow'],cam_=((X+1.6,-9.5,-17.2),(X,4,-18.3),44),sky=(.6,'#cfd6dc'),sunp=(2.2,(-40,-80,60),'#ffe9cc'),area_=dict(key=((X-5,-7,-13),(X,3,-19),240,'#ffe9cc',3)))
    if n=='jet': return mine(((M-4.+1*u,16,1.4),(M+.2,31,5.2-.5*u),58),parts=['jet'],e=1500,place=dict(jet=(M,30,0,0,0,.25*u)),f=0,puffs=[(M+a,29-b,z,r,.22,'#a8977c') for a,b,z,r in((-3,1,.6,3),(3,2,.6,3),(0,3,.4,3))],exp=.3)
    # ---- mine
    if n=='listen': p=(M+.1,0,0,pi); return mine(cu('el_listen',p,1.0,20,32),[('el_listen',*p)],e=700,f=2.0,area_=dict(key=by('el_listen',p,1.9,-48,26,'#ffcf94',.5,.35)),exp=.25)
    if n=='dark': return mine(((M-.5,-9,1.5),(M,40,2.4),52),[('el_listen',M+.55,-4.6,0,pi)],e=300,f=0,mlamps=(1,1,.7,.0,0),exp=.15)
    if n=='river': y=6-7.6*u; P,pl=flood(y,u=u,sp=1.9); return mine(((M+.5,-3.3,1.5),(M-.1,3,.62),48),parts=P,place=pl,e=680,f=0,exp=.25,puffs=[(M-3,y+3,.6,2.6,.3,'#8d7c62'),(M+3,y+4,.6,2.6,.3,'#8d7c62')])
    if n=='riverel': y=4.2-2.5*u; P,pl=flood(y,u=u,sp=1.9,seed=3); return mine(((M+1.5,-3.9,1.75),(M-.3,12,1.2),48),[('el_back',M+.35,-.9,0,pi)],P,place=pl,e=680,f=0,exp=.25)
    if n in('elshock','elshockz'): p=(M+.1,0,0,pi); return mine(cu('el_shock',p,.80,10,30),[('el_shock',*p)],e=700,f=2.0,area_=dict(key=by('el_shock',p,1.7,-42,24,'#ffcf94',-.05,.35)),exp=.3)
    if n=='shout': on=u>.5; p=(M+.1,0,0,pi); return mine(cu('el_shout',p,1.15,-20,36,dz=-.06),[('el_shout',*p),('mi_run0',M-2.3,-7,0,pi-.1)],e=520 if on else 30,f=2.4,area_=dict(key=by('el_shout',p,1.8,40,30 if on else 5,'#ffcf94',.5,.35)),exp=.25)
    if n=='flee': i=int(round(u*20))%2; k=u; P,pl=flood(6.2-3.4*k,u=u,sp=4.,seed=5); return mine(((M-.3,-4.9,1.25),(M+.1,4,1.35),54),[(f'mi_run{i}',M-1.3,.8-3.4*k,0,.05),(f'mb_run{i}',M+1.0,2.4-3.4*k,0,0),(f'el_run{i}',M+.05,5.0-3.4*k,0,-.05),(f'bo_run{i}',M-2.0,4.2-3.2*k,0,.1)],P,place=pl,e=680,f=0,exp=.3,area_=dict(key=((M+2.5,-7,3.4),(M,2,1.2),170,'#ffcf94',.8)))
    if n in('lift','liftz'):
        W=[('bo_wait',-.62,1.62),('el_wait',.02,1.58),('mi_wait',.62,1.66),('mb_wait',-.95,2.15),('mi_run0',9,9),('mi_ride',9,9)]; W=[('bo_wait',E-.66,1.66,.06,.05),('el_wait',E+.0,1.60,.06,0),('mi_wait',E+.66,1.68,.06,-.05),('mb_wait',E-.34,2.2,.06,.1)]
        return dict(parts=['lift','liftw'],cam_=((E+.25,-2.5,1.55),(E,1.7,1.30),46),ppl=W+[('dr_look',E+.36,2.25,.06,0),('rn_puz',E-1.0,2.5,.06,.1),('rn_head',E+1.0,2.5,.06,0)],place=dict(gate=(E+1.3*(1-u)*0,1.0,0,0,0,0,(1,1,1))),sky=(.04,'#6f7f92'),sunp=(0,(0,0,1),'#ffffff'),area_=dict(key=((E-.1,1.9,2.34),(E,1.9,0),34,'#ffcf94',.5),fill=((E-1.6,-2.2,2.9),(E,1.7,1.4),55,'#ffcf94',.6)),f=4,foc=4.1,exp=.25)
    if n=='four': return mine(((M+.9,64.0,1.6),(M-.95,69,1.3),52),[('mi_work',M-1.7,67.6,0,.5),('mb_work',M-.3,68.8,0,-.4),('bo_wait',M-2.9,70.5,0,.9),('el_wait',M+.9,71.2,0,-.7)],e=800,f=3.2,foc=4.9,exp=.25,area_=dict(key=((M+3,62,3.8),(M-1,68.5,1),120,'#ffcf94',.6)))
    if n=='jeep': y=9-7.5*u; b=.035*math.sin(u*23); return mine(((M+1.3,-5.6,1.45),(M-.02,y-.4,1.08),44),[('bo_drive',M+.38+.0,y+.35,.18+b,0),('mi_ride',M-.42,y+.40,.18+b,0)],['jeep','flood'],place=dict(jeep=(M,y,.02+b,b*.3,b*.4,0),flood=(M,-16,-.06)),e=800,f=0,exp=.25,roll=1.5*math.sin(u*9),area_=dict(key=((M+2.5,y-5,2.8),(M,y,1.2),420,'#ffcf94',.6)),puffs=[(M-1.5,y-.6,.5,1.2,.25,'#8d7c62'),(M+1.5,y-.6,.5,1.2,.25,'#8d7c62')])
    if n=='jeepc': y=2; p=(M+.38,y+.35,.18,0); return mine(cu('bo_drive',p,1.25,24,40,dz=-.10,dx=-.10),[('bo_drive',*p),('mi_ride',M-.42,y+.40,.18,0)],['jeep','flood'],place=dict(jeep=(M,y,.02),flood=(M,-16,-.06)),e=800,f=2.4,exp=.25,area_=dict(key=by('bo_drive',p,1.8,50,40,'#ffe6c4',.3,.35)))
    if n=='dazz': p=(M-.38,67.6,0,0); return mine(((M+.05,64.7,1.55),(M+.0,67.6,1.42),46),[('mi_dazz',*p),('mb_dazz',M+.36,67.9,0,-.05),('bo_wait',M-1.35,69,0,.1),('el_wait',M+1.3,69.3,0,-.1)],e=300,f=2.8,exp=.3,area_=dict(key=((M+.9,61,1.0),(M,68,1.5),420,'#fff0d0',.25),fill=((M-.9,61,1.0),(M,68,1.5),300,'#fff0d0',.25)))
    if n=='lamp': return mine(((M+.25,-1.05,.62),(M,.05,.10),40),parts=['flood','helm'],place=dict(flood=(M,-14,-.50),lost=(-S.LOSTC.x+M,-S.LOSTC.y+.04,-S.LOSTC.z+.16+.01*u)),e=40,f=2.4,foc=1.2,exp=.6,area_=dict(key=((M-1.2,1.2,1.2),(M,0,.1),14,'#8fb0d8',.4)))
    # ---- the monster
    if n=='truck': t=u; x=.6; y=WY_-.6+2.9*t; return dict(parts=LAKE+['truck','grass'],cam_=((-4.6,WY_+9.5,2.3),(1.6,WY_-.5,1.7),50),place=dict(truck=(x,y-.6,1.15-2.1*t,math.radians(14+30*t),math.radians(8*t),pi+.25)),wat_=dict(D=7,ph=.5*u+.3,splash=((x,y+1.5,3.5,.8),(-3,WY_+3.5,5,.7),(8,WY_+3.5,5,.7))),sky=(.85,SKY),sunp=(4.,(-80,40,45),'#ffdfb4'),f=0,call=[],puffs=[(x-1,WY_+3.5,.8,2.2,.3*t+.05,'#e4dfd2'),(6,WY_+4,.6,3,.4,'#e4dfd2'),(-4,WY_+3,.5,3,.35,'#e4dfd2')],xtree=(6.5,WY_-3.2,.3,.66,.3,-(.15+.8*t)))
    if n=='throat': D=33; a=2.7+1.4*u; r=27-11*u; q=ride(a,r,D,.15,-.2); q2=ride(a+2.4,38-6*u,D,.1); q3=ride(a-1.5,47-5*u,D,-.2); return dict(parts=LAKE+['b0','b1','b4'],cam_=((-16,-46,13),(0,-3,-11),50),place=dict(b0=q,b1=q2,b4=q3),wat_=dict(D=D,ph=1.+.7*u),sky=(.85,SKY),sunp=(3.6,(-90,40,48),'#ffe2b8'),puffs=mist(4,4,-27,8,.2,seed=int(2)))
    if n=='fall': g=np.random.default_rng(4); return dict(parts=['bed','trees'],cam_=((-17+4*u,-30+3*u,-15),(1,46,-19),58),sky=(1.,SKY),sunp=(4.5,(-70,-50,70),'#ffe2b8'),puffs=[(g.uniform(-14,14),31+g.uniform(-4,3),-51+g.uniform(-3,12),g.uniform(8,13),.55,'#e9e3d5') for _ in range(13)],exp=.15,call=[('flowshift',u)])
    if n=='canal': return dict(parts=['bed','trees'],cam_=((7.5,92,3.2),(-1,46,-4.5),50),sky=(1.,SKY),sunp=(4.2,(-70,80,55),'#ffe2b8'),call=[('flowshift',u)],puffs=[(a,42,-4,9,.45,'#e9e3d5') for a in(-8,0,8)])
    if n=='gone': return dict(parts=['bed','trees','b2','b5','boat'],cam_=((-34+6*u,-112+6*u,52),(-2,8,-16),54),place=dict(b2=(-46,-64,-2.6,.05,.10,.9),b5=(40,-74,-2.7,-.08,.06,2.2),boat=(-22,-106,-3.0,.05,.5,.4)),sky=(.95,SKY),sunp=(4.2,(-90,30,40),'#ffdcae'),puffs=mist(5,24,-14,15,.22))
    # ---- the end
    if n=='joy': P=[('el_up',-.10,SY,0),('mi_up',-.78,SY+.35,.15),('mb_up',.80,SY+.45,-.15),('bo_joy',1.30,SY+1.0,-.2),('rn_laugh',-1.7,SY+1.1,.25)]; z=S.gz(0,SY); return onshore([(a,x,y,S.gz(x,y)+.10*abs(math.sin(u*pi+i)),r) for i,(a,x,y,r) in enumerate(P)],((.15,SY-4.5,z+1.1),(.05,SY,z+1.42),48),sunp=(4.5,(-40,-90,34),'#ffdfb4'),wat_=dict(D=5,ph=u*.2),f=4,foc=4.4)
    if n=='joyc': p=(0,SY,S.gz(0,SY),0); return onshore([('el_laugh',*p),('mi_up',-.85,SY+.9,S.gz(0,SY),.1),('mb_up',.8,SY+1.0,S.gz(0,SY),-.1)],cu('el_laugh',p,1.05,-10,34,dz=-.01),sunp=(4.5,(-50,-90,30),'#ffdfb4'),f=2.4)
    if n in('trick',): p=(0,SY,S.gz(0,SY),pi); return onshore([('rn_puz',*p)],cu('rn_puz',p,.90,-16,30,dz=-.01),f=2.2,sunp=(3.6,(70,60,20),'#ffc98a'),area_=dict(key=((-1.8,SY+2.5,p[2]+2.),(0,SY,p[2]+1.6),22,'#ffd9a8',1.)))
    DU=dict(sky=(.95,'#f4e2cd'),sunp=(4.6,(-110,-70,34),'#ffce96'))
    if n=='quiet': z=S.gz(0,SY); return onshore([stand('dr_shock',-.5,SY-.4,pi),stand('rn_puz',.42,SY-.5,pi)],((.1,SY-5.4,z+1.75),(0,-100,1.2),44),wat_=dict(D=0,amp=.25),f=0,**DU)
    if n=='quietw': return dict(parts=LAKE,cam_=((0,-120,4.5),(0,0,3.2),46),wat_=dict(D=0,amp=.2),**DU)
    if n=='pop':      # u 0..1: first barge shoots up out of the smooth water
        P=[(0,-62,0.,.5,24),(-21,-28,.30,2.3,23),(19,-22,.50,-.7,23)]; pl={}; sp=[]; pu=[]; w=LAKE+['spl']
        for i,(x,y,t0,rz,hm) in enumerate(P):
            v=(u-t0)/.55
            w.append(f'b{i}'); k=min(max(v,0),1.25); z=-14+20*math.sin(min(k,1.)*pi/2)-5*max(0,k-.8); pit=-62*(1-.55*max(0,k-.45)); pl[f'b{i}']=(x,y,z if v>0 else -40,0,math.radians(pit),rz)
            h=max(.01,math.sin(min(1,max(0,v*.9))*pi*.72)) if v>0 else .01; pl[f'spl{i}']=(x,y,-.3,0,0,i,(8+5*min(1,max(0,v)),8+5*min(1,max(0,v)),11*h) if v>0 else (.01,.01,.01))
            if v>0: sp.append((x,y,13,1.)); pu+=[(x+a,y-3,1.5+4*h,7,.5*h,'#f0e4d4') for a in(-7,0,7)]
        return dict(parts=w,cam_=((3,-112,5.5),(0,-50,7.),50),place=pl,wat_=dict(D=0,amp=.4,splash=tuple(sp),ph=u*.3),puffs=pu,**DU)
    if n=='jaw': p=(0,SY,S.gz(0,SY),pi); return onshore([('dr_jaw',*p)],cu('dr_jaw',p,.80,10,31,dz=-.05),f=2.2,sunp=(3.6,(70,60,20),'#ffc98a'),area_=dict(key=((-1.8,SY+2.5,p[2]+2.),(0,SY,p[2]+1.6),24,'#ffd9a8',1.)))
    if n=='nine':
        g=np.random.default_rng(6); pl={f'b{i}':((-24+24*(i%3)+g.uniform(-4,4)),-64+30*(i//3)+g.uniform(-4,4),-.2+.3*math.sin(u*6+i),.03*math.sin(u*5+i),.05*math.sin(u*6+2*i),g.uniform(-.5,.5)+(i%2)*.6) for i in range(9)}
        return dict(parts=LAKE+[f'b{i}' for i in range(9)],cam_=((0,-126,17),(0,-36,1),50),place=pl,wat_=dict(D=0,amp=.5,ph=u*.3,splash=tuple((q[0],q[1],15,.8) for q in pl.values())),**DU)
    raise KeyError(n)
