"""shot(name,u,i) -> arguments for scene.state; u runs 0..1 inside the shot, i = small pose variation"""
import math
DA,OF,GA,YA,IN=100.,140.,180.,220.,360.
ST=['road','st','bar','wall','slalom','hut','flood']; CAR=['car','seats','wheel','lid']; WE=['road','st','west','bar','wall']
N=dict(sky='night',fl=420)
def path(q):
    """slalom, q = distance left to the barrier along y (nose of the car); returns x, y, rz"""
    P=[(26,0),(16,2.35),(11,-2.35),(6,2.15),(1.5,.15),(-30,0)]
    def X(y):
        for (a,xa),(b,xb) in zip(P,P[1:]):
            if a>=y>=b: t=(a-y)/(a-b); t=t*t*(3-2*t); return xa+(xb-xa)*t
        return 0.
    y=q; x=X(y); d=(X(y-.6)-X(y+.6))/1.2; return x,y,math.atan(d)*.9
def shot(n,u=0.,i=0):
    i=int(i); r=lambda v:round(v,4); y=lambda a,b:r(a+(b-a)*u)
    def ca(q,**k): x,yy,a=path(q); return (r(x),r(yy),0,r(a))
    def front(who,q,cam,tgt,fov,pw=16,**k):   # driver's face, camera in front of the car
        x,yy,z,a=ca(q); return dict(N,parts=ST+CAR,who=who,cam_=((x+cam[0],yy+cam[1],cam[2]),(x+tgt[0],yy+tgt[1],tgt[2]),fov),pos=dict(car=(x,yy,0,0)),fill=((x-.7,yy-1.1,1.5),(x+.27,yy+.2,1.1),pw),key=(((x+1.5,yy+1.4,1.9),(x+.27,yy+.2,1.1),18)),hl=60,**k)
    def boot(who,cam,tgt,fov,pw=10,**k):       # the car stands with its tail to the camera
        return dict(sky='yard',parts=CAR+['bricks','ya'],who=who,lid=68,pos=dict(car=(YA,0,0,math.pi)),cam_=((YA+cam[0],cam[1],cam[2]),(YA+tgt[0],tgt[1],tgt[2]),fov),fill=((YA-.7,-2.1,1.9),(YA+.2,-1.2,.5),pw),f2=(YA,.4,3.4,60),**k)
    # --- opening
    if n=='hook': q=y(5.4,2.3); return dict(N,parts=ST+CAR,who=['drD' if u>.55 else 'dr2'],cam_=((-.85,-2.6,.66),(.45,2.0,.90),46),pos=dict(car=ca(q)),hl=90)
    if n=='hookm': return dict(boot([('mt0','mt2')[i%2]],(.10,-2.02,1.46),(.17,-1.20,.52),38,9))
    if n=='hookd': return front(['dr2'],5,(.30,-1.5,1.10),(.27,.1,1.04),32)
    # --- Berlin
    if n=='wallw': return dict(parts=['road','st','wall','bar','flood','slalom','hut'],sky='night',fl=420,cam_=((6.3,-5.2,1.5),(1.5,3,2.3),52))
    if n=='wall2': return dict(parts=['road','st','wall','bar','flood','hut'],sky='night',fl=420,cam_=((4.7,-3.6,1.25),(8.6,.4,2.0),56),fill=((5.5,-3,3.4),(9,.4,1.5),160))
    if n=='dance': return dict(parts=['da'],who=['daH','daS'],cam_=((DA+.05,-2.35,1.50),(DA,0,1.40),38),fill=((DA-1.2,-1.6,2.3),(DA,0,1.4),30),f2=(DA+.5,1.3,2.8,40),f=2.4)
    if n=='danceS': return dict(parts=['da'],who=['daH','daS'],cam_=((DA-.1,-1.5,1.56),(DA+.02,.0,1.50),34),fill=((DA-.9,-1.3,2.0),(DA+.2,0,1.5),16),f2=(DA+.5,1.3,2.8,34),f=2.4)
    if n=='apart': return dict(parts=['roadd','st','bar','wall','hut','slalom'],who=['shW'],cam_=((.15,-2.1,1.42),(-.16,1.6,1.26),36),sky='day',fill=((-1,-1.5,2.2),(-.2,1.6,1.4),30))
    OL=dict(fill=((OF-1.0,-1.9,2.2),(OF,0,1.4),36),f2=(OF,-.5,2.6,40))
    if n=='office': return dict(parts=['of'],who=[('ofA','ofB')[i%2]],cam_=((OF+.15,-2.1,1.52),(OF-.02,0,1.36),40),**OL)
    if n=='form': return dict(parts=['ins','form'],cam_=((IN+.05,-2.12,1.0),(IN,0,1.0),36),pos=dict(form=(IN,0,1.,.05)),fill=((IN-.8,-1.4,1.8),(IN,0,1),26))
    if n=='sheO': return dict(parts=['of'],who=['shO'],cam_=((OF+.12,-1.25,1.52),(OF,0,1.44),36),fill=((OF-.8,-1.4,2.1),(OF,0,1.5),20),f2=(OF,-.3,2.6,26))
    # --- scooter
    DY=dict(sky='day',parts=['roadd','st','bar','wall','hut','slalom'])
    if n=='sco': return dict(DY,parts=DY['parts']+['sco'],who=['kn0','guS'],cam_=((-.9,-3.2,2.15),(.62,.9,.80),42),pos=dict(sco=(1.45,1.0,0,.35)),fill=((-1.5,-2.5,2.4),(.5,.7,.9),60))
    if n=='tape': return dict(DY,parts=DY['parts']+['tape'],who=['hmT'],cam_=((.05,-1.55,.62),(.42,.1,.58),46),fill=((-.8,-1.5,1.4),(.45,.1,.6),16))
    if n=='sly': return dict(DY,parts=DY['parts']+['sco'],who=['kn1','guS'],cam_=((.20,-1.15,1.75),(.60,.75,1.12),40),pos=dict(sco=(1.45,1.0,0,.35)),fill=((-.5,-1.5,1.7),(.55,.7,1.1),16))
    # --- the car
    GL=dict(f2=(GA,-.4,3.2,130),fill=((GA-2.0,-3.6,2.4),(GA,0,.7),90))
    if n=='car': return dict(parts=['ga','wind']+CAR,who=['gaH'],cam_=((GA-1.6,-4.4,1.45),(GA-.22,.1,.98),46),pos=dict(car=(GA+.30,-.2,0,-.42)),**GL)
    if n=='noglass': return dict(parts=['ga','wind']+CAR,who=['gaT'],cam_=((GA+.35,-3.3,1.45),(GA,.2,1.12),42),pos=dict(car=(GA+.55,1.9,0,-1.1),windg=(GA,-.33,.405)),**GL)
    if n in('two','high'): return dict(N,parts=ST+CAR+(['wind'] if n=='high' else []),cam_=((2.0,-2.1,.90),(.15,.15,.84),40),pos=dict(car=(0,.20,0,0)),fill=((2.4,-1.6,1.8),(0,0,.8),50))
    # --- midnight
    if n=='behind': return dict(sky='yard',parts=CAR+['ya'],who=[('sb0','sb1')[i%2]],pos=dict(car=(YA,0,0,0)),cam_=((YA-.05,-.85,1.98),(YA+.10,.72,.62),36),fill=((YA-.9,-.4,2.2),(YA+.1,.75,.6),18),f2=(YA,.4,3.4,60))
    if n=='mumY': return dict(sky='yard',parts=CAR+['ya'],who=['muY','heY'],lid=68,pos=dict(car=(YA,.55,0,math.pi)),cam_=((YA-.03,-4.2,1.6),(YA-.02,.4,1.05),56),fill=((YA-1.4,-2.6,2.5),(YA+.3,.8,1.2),70),f2=(YA,1.0,3.6,90))
    if n=='mumT': return boot([('mt3','mt0')[i%2]],(.05,-2.7,2.05),(.04,-1.2,.50),40,24)
    if n=='mumz': return boot([('mt3','mt1','mt2')[i%3]],(.10,-2.02,1.46),(.17,-1.20,.52),38,9)
    if n=='lidc': k=boot(['mtC'],(.05,-3.0,1.6),(.02,-1.2,.62),40,24); k['lid']=r(68*(1-u)); return k
    # --- border
    if n=='arrive': return dict(N,parts=ST+CAR,who=['dr0'],cam_=((-1.7,17.0,1.35),(-.05,22,.95),46),pos=dict(car=(0,y(25.5,22),0,0)),hl=90)
    def gd(w,x,yy,cam,tgt,fov,pw=20,**k): return dict(N,parts=ST,who=[w],cam_=((x+cam[0],yy+cam[1],cam[2]),(x+tgt[0],yy+tgt[1],tgt[2]),fov),pos={w:(x,yy,0,0)},fill=((x-.8,yy-1.4,2.0),(x,yy,1.5),pw),key=((x+1.4,yy+1.2,2.3),(x,yy,1.5),40),**k)
    if n=='pass': return gd(('gpA','gpB')[i%2],1.5,23,(.12,-1.5,1.55),(0,0,1.48),36)
    if n=='sweat': return front([('dr1','dr0')[i%2]],21,(.22,-1.55,1.10),(.27,.1,1.02),30)
    if n=='custom': return gd(('gcA','gcB')[i%2],-3.6,13.4,(.9,-3.4,1.5),(.0,0,1.35),40,40)
    # --- the run
    if n=='roll': return dict(N,parts=ST+CAR,who=['dr0'],cam_=((1.35,14.9,1.2),(.05,20,.80),44),pos=dict(car=(0,y(21.5,19.5),0,0)),hl=90)
    if n=='face': return front(['dr2'],14,(.30,-1.35,1.08),(.27,.1,1.05),30)
    if n=='slal': q=y(17,3.6); return dict(N,parts=ST+CAR,who=['dr2'],cam_=((-1.2,-3.4,8.2),(-.1,9.2,0),52),pos=dict(car=ca(q)),hl=90)
    if n=='slal2': q=y(13.5,7.5); return dict(N,parts=ST+CAR,who=['dr2'],cam_=((3.2,3.6,.75),(-.4,10,.7),46),pos=dict(car=ca(q)),hl=90)
    if n=='gshock': return gd('gsA',3.0,8.6,(-.25,-1.75,1.5),(0,0,1.42),38)
    if n=='gpoint': return gd('gsB',-3.0,8.0,(.25,-1.9,1.5),(0,0,1.38),40)
    if n=='pov': q=y(8.5,3.2); return dict(sky='night',fl=420,parts=WE+CAR,who=[],cam_=((.27,q+.35,1.13),(.05,q-6,.93),56),pos=dict(car=(0,q,0,0)),hl=140)
    if n=='low': return dict(N,parts=ST+CAR,who=['drD'],cam_=((-.35,-1.55,.98),(.2,2.6,.86),44),pos=dict(car=(0,2.6,0,0)),hl=90)
    if n=='under': q=y(1.6,.3); return dict(N,parts=ST+CAR,who=['drD'],cam_=((2.7,-1.35,1.02),(.05,.35,.80),44),pos=dict(car=(0,q,0,0)),hl=90,fill=((2.0,-1.6,1.9),(0,0,.8),40))
    if n=='bars': return dict(N,parts=ST+['bars'],who=['ghB'],cam_=((-.9,-2.7,.95),(.15,.6,.86),46),pos=dict(ghB=(.55,1.4,0,-.1)),fill=((-1.4,-2.2,2.2),(0,0,.7),60))
    # --- free
    if n=='out': q=y(-1.2,-6.0); return dict(N,parts=ST+CAR,who=['drD' if u<.4 else 'dr2'],cam_=((-1.6,-9.6,.70),(.1,-2,.85),46),pos=dict(car=(0,q,0,0)),hl=90)
    if n=='skid': return dict(N,parts=ST+CAR+['marks'],who=['drJ'],cam_=((-2.3,-18.6,1.75),(.35,-12.4,.85),48),pos=dict(car=(0,-13.6,0,.30)),hl=90,fill=((-2,-17,2.4),(.2,-13.4,1),60))
    if n=='hug': return dict(N,parts=ST+CAR+['marks'],who=['fr0','fr1'],cam_=((.05,-16.9,1.52),(.0,-15,1.42),36),pos=dict(car=(.2,-11.8,0,.35),fr0=(-.17,-15,0,math.radians(78)),fr1=(.17,-15,.06,math.radians(-78))),hl=60,fill=((-1,-16.6,2.2),(0,-15,1.5),24),key=((1.4,-13.6,2.4),(0,-15,1.5),40),f=2.8)
    if n=='mumJ': return dict(N,parts=ST+CAR+['marks','bricks'],who=['muJ'],lid=68,cam_=((.3,-14.6,1.55),(0,-11.7,1.05),42),pos=dict(car=(0,-12.9,0,math.pi)),fill=((-1.1,-14,2.4),(0,-11.7,1.1),40),key=((1.6,-10.2,2.4),(0,-11.7,1.2),40)) if 0 else dict(sky='night',fl=420,parts=ST+CAR+['bricks'],who=['muJ'],lid=68,cam_=((.35,-15.3,1.55),(0,-12.6,1.02),44),pos=dict(car=(0,-11.4,0,math.pi)),fill=((-1.1,-14.6,2.4),(0,-12.6,1.1),40),key=((1.6,-11.2,2.6),(0,-12.6,1.2),40))
    # --- the second time
    if n=='two2': return dict(parts=['ga']+CAR,who=['t2G'],cam_=((GA+.10,-1.75,1.52),(GA-.02,0,1.42),38),pos=dict(car=(GA+.5,1.7,0,-.9)),f2=(GA,-.4,3.2,130),fill=((GA-1.0,-1.6,2.2),(GA,0,1.4),30))
    if n=='helt': return boot(['ht'],(.05,-2.3,1.4),(.10,-1.18,.52),36,14)
    if n=='run2': return front(['t21'],5,(.30,-1.5,1.10),(.27,.1,1.04),31)
    if n=='ghead': return dict(N,parts=ST,who=['ghA','ghB'],cam_=((.1,-1.6,1.5),(0,1.6,1.42),42),pos=dict(ghA=(-.40,1.6,0,.1),ghB=(.42,1.75,0,-.1)),fill=((-1,-.4,2.3),(0,1.6,1.5),34),key=((1.6,3,2.4),(0,1.6,1.5),40))
    if n=='same': return dict(parts=['ga']+CAR,cam_=((GA-2.1,-4.6,1.15),(GA+.02,0,.85),44),pos=dict(car=(GA+.1,0,0,-.42)),hl=25,**GL)
    if n=='samez': return dict(parts=['ga']+CAR,cam_=((GA-1.0,-3.0,.72),(GA-.30,-1.2,.56),36),pos=dict(car=(GA+.1,0,0,-.42)),hl=25,**GL)
