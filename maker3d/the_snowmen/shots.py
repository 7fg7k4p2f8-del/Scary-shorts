"""shot(name,u,i) -> arguments for scene.state; u runs 0..1 inside the shot, i = small variation (0..2)"""
import math
CIR=[(-2.15,-2.9),(-.72,-3.5),(.95,-3.3),(2.6,-2.6),(-5.0,-.4),(5.0,-.2),(0.,8.2)]; NX=80.
def fc(p,t=(0,1.5)): return math.atan2(-(t[0]-p[0]),t[1]-p[1])
OUT=['land','trees','house','frame','fdoor']; IN=['room','frame','fdoor','cdoor','land','trees','fire']
ring={f'n{i}':(p[0],p[1],0,fc(p)) for i,p in enumerate(CIR)}; RN=list(ring)
def sw(n,x,y,z=0,t=(-1.2,0)): return {n:(x,y,z,fc((x,y),t))}
D2={**sw('n0',-3.0,-7.2),**sw('n1',-1.35,-8.0),**sw('n2',.5,-7.0)}
WARM='#ffb570'; COLD='#9fc0ff'
def shot(n,u=0.,i=0):
    i=int(i)%3; r=lambda v:round(v,3); fs=[f'fs{i}']; fb=[f'fb{i}']; pi=math.pi
    # exterior point of view from her window
    if n=='hook': return dict(parts=['land','trees'],cam_=((-1.2,.75,1.95),(-1.15,-5,1.05),54),who=RN[:4]+['n4','n5','n6'],pos={**sw('n0',-2.25,-3.9),**sw('n1',-1.15,-3.0),**sw('n2',-.05,-4.0),**sw('n3',-3.1,-6.3),**sw('n4',-.55,-6.6),**sw('n5',.95,-6.2),**sw('n6',-1.85,-6.9)},fill=((-1.2,.6,2.6),(-1,-4,.8),110,COLD),exp=.75)
    if n in('cl1','cl2','cl3'): y={'cl1':-6.5,'cl2':-3.0,'cl3':-.95}[n]; return dict(parts=['land','trees'],cam_=((-1.2,.30,1.62),(-1.2,-6,1.42),46),who=['n1'],pos=sw('n1',-1.2,y,-.1 if n=='cl3' else 0),fill=((-1.6,.7,2.3),(-1.2,y,1.4),{'cl1':150,'cl2':50,'cl3':12}[n],COLD),exp=.75)
    if n=='day1': return dict(parts=['land','trees','frame'],cam_=((-1.62,.80,1.68),(-1.55,-9,1.35),42),who=['s0'],pos=sw('s0',-1.72,-10.5,.05),time_='day',exp=.15)
    if n=='day1z': return dict(parts=['land','trees'],cam_=((-1.5,-7.6,1.35),(-1.6,-11,1.12),36),who=['s0'],pos=sw('s0',-1.6,-11.0,.05),time_='day',exp=.15)
    if n=='cute': return dict(parts=['house','land','trees','room'],cam_=((-1.30,-.70,1.62),(-1.03,.5,1.57),42),who=['zSmile'],pos=dict(zSmile=(-1.02,.55,0)),time_='day',fill=((-1.75,-.7,1.95),(-1,.5,1.55),34),lamp=60,fire=30,exp=.5)
    if n=='nofoot': return dict(parts=['land','trees'],cam_=((-3.0,-6.6,.75),(-1.55,-11.0,.80),44),who=['s0'],pos=sw('s0',-1.6,-11.0,.05,(-1.2,-4)),time_='day',exp=.1)
    if n=='nofoot2': return dict(parts=['land','trees'],cam_=((-1.6,-7.6,5.6),(-1.6,-10.9,.2),46),who=['s0'],pos=sw('s0',-1.6,-11.0,.05),time_='day',exp=.1)
    if n=='day2': return dict(parts=['land','trees','frame'],cam_=((-1.55,.95,1.70),(-1.5,-7,1.15),46),who=['n0','n1','n2'],pos={**sw('n0',-2.35,-5.9),**sw('n1',-1.45,-6.6),**sw('n2',-.15,-5.6)},time_='day',exp=.1)
    if n=='day2c': return dict(parts=['land','trees'],cam_=((-1.05,-5.9,1.55),(-1.35,-8,1.50),40),who=['n0','n1','n2'],pos=D2,time_='day',exp=.1)
    if n=='arms': return dict(parts=['land','trees'],cam_=((-3.3,-4.6,.85),(-2.75,-7.3,1.15),46),who=['n0','n1'],pos=D2,time_='day',exp=.1)
    if n=='watch': return dict(parts=IN,cam_=((.35,2.55,1.62),(-1.35,-1.4,1.30),50),who=['zStand','n0','n1','n2']+fs,pos=dict(zStand=(-.95,.72,0,-.1),**sw('n0',-2.6,-4.6),**sw('n1',-1.75,-5.4),**sw('n2',-3.3,-5.6)),fire=(26,34,30)[i],fill=((1.,1.9,2.2),(-1,.6,1.3),26,WARM),exp=.9)
    if n=='watchf': return dict(parts=['land','trees','room'],cam_=((-1.45,-.55,1.55),(-1.04,.5,1.56),40),who=['zWorry'],pos=dict(zWorry=(-1.02,.50,0,-.35)),fill=((-1.9,-.6,1.9),(-1,.5,1.55),34,COLD),key=((-.1,.1,1.7),(-1,.5,1.55),16,WARM),fire=40,exp=.8)
    if n=='logf': return dict(parts=IN,cam_=((-1.0,3.55,1.15),(-2.3,2.62,.62),50),who=['zLog','lg']+fs,pos=dict(zLog=(-1.75,2.62,0,-pi/2)),fire=(60,75,66)[i],fill=((-.9,3.6,1.9),(-1.8,2.6,.9),22),exp=.4)
    if n=='night3': return dict(parts=['land','trees','frame'],cam_=((-1.55,.95,1.70),(-1.5,-7,1.15),46),who=['n0','n1','n2'],pos={**sw('n0',-2.35,-5.9),**sw('n1',-1.45,-6.6),**sw('n2',-.15,-5.6)},fill=((-1.5,.8,2.6),(-1.3,-6,1),200,COLD),exp=.7)
    if n=='fieldc': d=shot('field'); d['cam_']=((.0,-3.6,1.62),(.32,-2.0,1.52),34); d['fill']=((-.6,-3.6,2.2),(.3,-2,1.5),45); return d
    if n=='lock': return dict(parts=IN+fs,cam_=((-.1,2.9,1.55),(1.12,0,1.18),50),who=['zStand'],pos=dict(zStand=(1.1,.62,0,-.1)),fire=60,lamp=40,fill=((-.3,2.5,2.2),(1.1,.4,1.2),26,WARM),exp=.7)
    if n=='angryc': d=shot('angry',0,1); d['cam_']=((NX+.05,-2.55,1.58),(NX-.05,-3.4,1.57),30); return d
    if n=='turn': return dict(parts=IN,cam_=((-1.35,1.35,1.55),(-1.05,2.6,1.55),38),who=['zTurn'],pos=dict(zTurn=(-1.05,2.6,0,-.9)),fire=50,fill=((-1.75,1.3,1.8),(-1.05,2.6,1.55),30,WARM),key=((-.3,1.4,1.8),(-1.05,2.6,1.55),12,COLD),exp=.8)
    if n=='seven': return dict(parts=IN,cam_=((-1.2,1.45,1.52),(-1.2,-3,1.22),62),who=['n0','n1','n2','n3'],pos={**sw('n1',-1.2,-1.0),**sw('n0',-2.05,-1.7),**sw('n2',-.35,-1.8),**sw('n3',1.13,-1.1,0,(1.1,0))},fill=((-1.2,.4,2.3),(-1.2,-1.5,1.3),16,COLD),exp=.8,fire=20)
    if n=='sevenc': return dict(parts=['land','trees'],cam_=((-1.2,.42,1.60),(-1.2,-1.0,1.56),40),who=['n0','n1','n2'],pos={**sw('n1',-1.2,-1.0),**sw('n0',-2.05,-1.7),**sw('n2',-.35,-1.8)},fill=((-1.6,.5,2.2),(-1.2,-1.,1.5),12,COLD),exp=.8)
    if n=='ring': a=-.25+.5*u; return dict(parts=OUT+['room'],cam_=((r(12*math.sin(a)),r(1-12*math.cos(a)),18),(0,.6,.6),46),who=RN,pos=ring,porch=30,lamp=60,fire=40,exp=.9)
    if n=='run': y=r(-9+3.2*u); return dict(parts=['land','trees'],cam_=((1.0,r(-10.6-2.6*u),1.15),(.2,-6,1.15),44),who=[f'zRun{i%2}','n0','n1','n2','n3'],pos={f'zRun{i%2}':(r(.2),r(-6.4-3.4*u),r(.04*(i%2)),0),**{k:v for k,v in ring.items() if k in('n0','n1','n2','n3')}},fill=((1.5,r(-9-3.4*u),2.4),(.2,r(-6.4-3.4*u),1.3),110),exp=.8)
    if n=='nbo': return dict(parts=['nb','nbd'],cam_=((NX+.75,-2.7,1.72),(NX-.05,.2,1.45),44),who=['oDoor','zSeven'],pos=dict(oDoor=(NX+.02,.35,.05,.12),zSeven=(NX-.04,-1.2,.0,pi-.2)),nd=80,porch=0,fill=((NX+1,-1.6,2.3),(NX,.3,1.5),24),key=((NX+.85,-.6,1.75),(NX,-.0,1.6),14,WARM),exp=.6)
    if n=='old': return dict(parts=['nb','nbd'],cam_=((NX-.42,-.98,1.62),(NX+.04,.38,1.58),36),who=['oDoor'],pos=dict(oDoor=(NX+.02,.35,.05,-.25)),nd=80,fill=((NX+.6,-1.0,2.0),(NX,.35,1.6),9),key=((NX+.85,-.5,1.75),(NX,.3,1.6),9,WARM),exp=.6)
    if n=='seven7': return dict(parts=['nb','pines2'],cam_=((NX+.35,-.35,1.62),(NX-.05,-1.45,1.57),38),who=['zSeven'],pos=dict(zSeven=(NX-.05,-1.4,0,pi-.25)),fill=((NX+.7,-.3,1.9),(NX,-1.4,1.6),28,WARM),rim=((NX-1.2,-2.2,2.2),(NX,-1.4,1.6),40,COLD),exp=.8)
    if n=='dont': return dict(parts=['nb','nbd'],cam_=((NX-.20,-.86,1.60),(NX+.02,.35,1.57),40),who=[f'oTalk{i%2}'],pos={f'oTalk{i%2}':(NX+.02,.35,.05,-.1)},nd=80,fill=((NX+.6,-1.0,2.0),(NX,.35,1.6),9),key=((NX+.85,-.5,1.75),(NX,.3,1.6),9,WARM),exp=.6)
    if n=='slam': return dict(parts=['nb','nbd'],cam_=((NX+.75,-2.7,1.72),(NX-.05,.2,1.45),44),who=['zSeven']+(['oDoor'] if u<.7 else []),pos=dict(oDoor=(NX+.02,.75,.05,.12),zSeven=(NX-.04,-1.2,.0,pi-.2)),nd=r(80*(1-min(1,u*1.25))),fill=((NX+1,-1.6,2.3),(NX,.3,1.5),24),key=((NX+.85,-.6,1.75),(NX,-.0,1.6),14,WARM),exp=.6)
    if n=='angry': return dict(parts=['nb','pines2'],cam_=((NX+.28,-2.35,1.55),(NX-.05,-3.4,1.56),38),who=['zAngry' if i%2==0 else 'zYell'],pos=dict(zAngry=(NX-.05,-3.4,0,pi-.25),zYell=(NX-.05,-3.4,0,pi-.25)),time_='day',fill=((NX+.9,-2.0,2.1),(NX,-3.4,1.6),60),exp=.2)
    if n=='carry': return dict(parts=OUT,cam_=((-.35,-4.7,.80),(.30,-1.9,1.22),42),who=['zCarry','n0','n3'],pos={**ring,'zCarry':(.35,-1.9,0,-.2),'n0':(-.95,-2.0,0,-.2),'n3':(1.55,-1.7,0,.3)},time_='day',fill=((-.6,-4.6,2.4),(.4,-2,1.3),90),exp=.1)
    P={'sm1':(-.72,-3.5),'sm2':(.95,-3.3),'sm3':(2.6,-2.6),'sm4':(-2.15,-2.9)}
    if n in P:
        x,y=P[n]; k=0 if u<.25 else 1 if u<.5 else 2; w=max(0,(u-.3)/.7); sd={'sm1':1,'sm2':-1,'sm3':1,'sm4':-1}[n]
        c={'sm1':((x+.1,y+3.3,1.35),(x+.42,y,1.12),46),'sm2':((x+.5,y+2.7,.42),(x-.38,y,1.18),50),'sm3':((x-.5,y+2.2,1.75),(x+.35,y,1.30),50),'sm4':((x+.1,y+2.7,1.0),(x-.45,y,1.25),50)}[n]; z=f'zSw{k}'
        d=dict(parts=['land','trees','body'],cam_=c,who=[z,'head'],pos={z:(x+sd*1.02,y-.12,0,-sd*pi/2+sd*.25),'body':(x,y,0,fc((x,y))),'head':(r(x-sd*1.0*w),r(y+.9*w),r(1.55+.9*w-1.7*w*w),fc((x,y))+sd*2.5*w,r(-3*w),r(2*w))},time_='day',fill=((x+sd*1.2,y+2.6,2.6),(x+sd*.6,y,1.3),90),exp=.15)
        if w>0: d['fly']=(x,y,1.5,r(.12+w*.75)); d['parts']=d['parts']+['fly']
        rest=[j for j in range(4) if CIR[j]!=(x,y)]; q={'sm1':0,'sm2':1,'sm3':2,'sm4':0}[n]; done={'sm1':[],'sm2':[1],'sm3':[1,2],'sm4':[1,2,3]}[n]
        for j in rest: d['who'].append(f'h{j}' if j in done else f'n{j}'); d['pos'].update({k_:v for k_,v in ring.items() if k_==f'n{j}'})
        return d
    if n=='field': return dict(parts=OUT,cam_=((-.1,-7.0,2.15),(.25,-1.6,.95),46),who=['zGloat']+[f'h{j}' for j in range(6)],pos=dict(zGloat=(.35,-2.0,0,.05)),time_='dusk',fill=((-.6,-5,2.6),(.3,-2,1.3),130),porch=20,exp=.3)
    if n=='note': return dict(parts=['land','note'],cam_=((.0,-7.36,.92),(0,-7.02,.50),50),pos=dict(note=(0,-7.02,.52,.06,.55)),time_='dusk',fill=((-.6,-7.6,1.4),(0,-7,.5),3.5),exp=.3)
    if n=='notef': return dict(parts=['land','trees'],cam_=((.18,-3.15,1.62),(.02,-2.0,1.50),40),who=['zNote','noteh'],pos=dict(zNote=(0,-2.0,0,0)),time_='dusk',fill=((.8,-3.2,2.2),(0,-2,1.5),45),exp=.3) 
    if n=='big': return dict(parts=IN,cam_=((-.55,3.75,1.35),(-2.15,2.6,.85),54),who=['zWarm']+fb,pos=dict(zWarm=(-1.55,2.62,0,-pi/2)),fire=(150,185,165)[i],fill=((-.4,3.4,1.9),(-1.6,2.6,.9),10),exp=.4)
    if n=='bigf': return dict(parts=IN,cam_=((-2.35,2.95,1.02),(-1.45,2.62,1.05),40),who=['zWarm'],pos=dict(zWarm=(-1.55,2.62,0,-pi/2)),fire=(70,95,80)[i],lamp=14,exp=.5)
    if n=='dark': return dict(parts=IN,cam_=((.1,4.3,1.6),(.75,0,1.2),56),who=[],fire=(24,34,29)[i],fill=((1.1,-1.6,2.6),(1.1,1.4,.6),220,COLD),key=((0,4.4,2.3),(1,0,1.2),16,COLD),exp=.9)
    if n=='bang': return dict(parts=IN,cam_=((1.0,1.75,1.35),(1.12,0,1.30),50),who=['hug'],fd=(1.6,-1.2,.6)[i],fire=24,fill=((1.1,.7,2.0),(1.1,-.6,1.4),7,COLD),roll=(5,-6,3)[i],exp=.8)
    if n=='jump': return dict(parts=IN,cam_=((.95,1.05,1.62),(.35,2.4,1.55),38),who=['zShock'],pos=dict(zShock=(.35,2.4,0,.35)),fire=70,fill=((1.3,1.2,1.9),(.3,2.4,1.5),40,COLD),key=((-.6,1.4,1.4),(.3,2.4,1.5),20,WARM),exp=.8)
    if n=='hug': return dict(parts=IN,cam_=((1.02,1.35,1.50),(1.13,-.3,1.46),36),who=['hug'],fire=24,fill=((.6,.75,2.0),(1.1,-.6,1.5),8,COLD),exp=.8)
    if n=='hugo': return dict(parts=OUT+['room'],cam_=((.35,-3.7,1.9),(1.08,-.4,1.22),42),who=['hug']+['h2','h3'],porch=26,lamp=50,fire=60,fill=((-1.,-3.5,3),(1,-.5,1.2),26,COLD),exp=.8)
    if n=='hugz': return dict(parts=IN,cam_=((1.10,.62,1.50),(1.13,-.3,1.50),32),who=['hug'],fire=24,fill=((.6,.55,2.0),(1.1,-.6,1.5),6,COLD),exp=.8)
    if n=='look': return dict(parts=IN,cam_=((.75,1.15,1.05),(.30,2.3,1.52),40),who=['zDread'],pos=dict(zDread=(.30,2.3,0,.3)),fire=70,fill=((1.2,1.1,1.7),(.3,2.3,1.5),34,COLD),key=((-.5,1.4,1.2),(.3,2.3,1.5),20,WARM),exp=.8)
    if n=='fp1': return dict(parts=IN+['prints'],cam_=((-.55,.62,.62),(.12,1.75,0),46),fire=50,fill=((.4,.4,1.8),(.1,1.6,0),9),exp=.7)
    if n=='fp2': return dict(parts=IN+['prints'],cam_=((-.7,.75,1.15),(.85,4.0,.10),50),fire=50,cd=0,cel=0,fill=((.2,1.2,2.2),(.5,3,0),16),exp=.7)
    if n=='trail': return dict(parts=IN+['prints','cellar'],cam_=((r(-.35+.9*u),r(.95+1.5*u),r(1.0+.15*u)),(r(.85+.35*u),4.8,r(.55+.25*u)),50),fire=40,cd=r(18+14*u),cel=40,fill=((.2,1.2,2.2),(.8,3.4,0),12),exp=.7)
    if n=='open': return dict(parts=IN+['prints','cellar'],cam_=((.95,2.4,1.35),(1.2,4.9,.95),50),fire=30,cd=100,cel=70,fill=((.2,2.2,2.2),(1.,4,.5),7),exp=.7)
    if n=='real': return dict(parts=IN,cam_=((.62,1.45,1.60),(.30,2.4,1.57),30),who=['zDread'],pos=dict(zDread=(.30,2.4,0,.2)),fire=70,fill=((1.1,1.3,1.75),(.3,2.4,1.55),26,COLD),key=((-.4,1.6,1.3),(.3,2.4,1.55),16,WARM),exp=.8)
    if n=='guard': return dict(parts=OUT+['room'],cam_=((0,-7.6,1.25),(0,-1,1.35),46),who=RN[:4],pos=ring,porch=20,lamp=60,fire=80,fill=((-2,-7,4),(0,-3,1),60,COLD),exp=.8)
    if n=='crawl': return dict(parts=IN+['cellar','prints'],cam_=((.95,3.3,1.50),(1.20,5.6,1.50),40),who=['it0'],cd=100,fire=24,cel=(34,26,30)[i],fill=((.1,3.0,2.0),(1.2,4.9,1.4),5),exp=.7)
    if n=='ruin': return dict(parts=OUT+['room'],cam_=((-1.6,-7.2,1.5),(.2,-1.,1.1),48),who=[f'h{j}' for j in range(6)],porch=0,lamp=0,fire=160,fill=((-2,-7,4),(0,-3,1),60,COLD),exp=.8)
    if n=='final': return dict(parts=IN,cam_=((.05,1.10,1.60),(.0,2.2,1.58),32),who=['zEnd'],pos=dict(zEnd=(0,2.2,0,0)),fire=50,fill=((.8,1.1,1.7),(0,2.2,1.55),22,COLD),key=((-.7,1.3,1.3),(0,2.2,1.55),13,WARM),exp=.7)
    if n=='final2': return dict(parts=IN,cam_=((-.02,.98,1.60),(.04,2.2,1.66),40),who=['zEnd','it1'],pos=dict(zEnd=(-.08,2.2,0,0),it1=(.20,2.78,-.02,.12)),fire=50,fill=((-.8,1.1,1.6),(-.08,2.2,1.5),18,COLD),key=((.75,2.1,2.0),(.2,2.8,1.7),7,'#ff7a30'),exp=.7)
    raise KeyError(n)
