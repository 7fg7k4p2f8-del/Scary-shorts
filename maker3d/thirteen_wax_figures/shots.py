"""shot(name,u,i) -> arguments for scene.state; u runs 0..1 inside the shot, i = small variation (0..2)"""
import math, scene as S
from mathutils import Vector
pi=math.pi; WARM='#ffb878'; COLD='#8fb0ff'; RED='#ff1a0c'
PLN=['pl_'+n for n in S.NAMES]; HALL=['hall','exit','ddoor','clock','pl_hat']+PLN; A=list(S.NAMES); T_=[n+'T' for n in A]; HX,HY,PH,HR=S.POS['hat']
def cu(n,d=.95,yaw=0,ang=34,up=0,dz=-.03,pos=None,dx=0):
    """camera in front of somebody's face: yaw in degrees around the figure (+ = towards its left)"""
    e=S.eye(n,pos); a=(pos or S.HOME[n])[3]+math.radians(yaw); v=Vector((math.sin(a),-math.cos(a),0)); w=Vector((math.cos(a),math.sin(a),0)); t=e+Vector((0,0,dz))+w*dx; return (tuple(t+v*d+Vector((0,0,up))),tuple(t),ang)
def lit(n,d=.9,yaw=35,e=9,up=.35,c='#ffd9b0',pos=None): q=cu(n,d,yaw,up=up,pos=pos); return (q[0],q[1],e,c)
def shot(n,u=0.,i=0):
    i=int(i)%3; r=lambda v:round(v,3); G=(-.15,3.2,.014,pi)      # the girl in the middle, looking to the entrance; most shots give her own place
    H=lambda who,cam_,**k:dict(dict(parts=HALL,cam_=cam_,who=who),**k)
    if n=='hook': return H(A+['hat0'],cu('clown',.62,6,38,dz=-.02),sp=70,house=8,fill=lit('clown',.8,40,6),key=lit('clown',.8,-50,4,.1,COLD))
    if n=='hall': return H(A+['hat0'],((0,-2.6,1.75),(0,5,1.22),58),sp=135,house=16,clock=(2,0))
    if n=='faces': return H(A+['hat0'],((-.55,.0,1.75),(1.55,4.2,1.62),46),sp=95,house=8,clock=(2,0))
    if n in('count1','count2'): m={'count1':'king','count2':'judge'}[n]; return H(A+['hat0'],cu(m,.85,-14 if m=='king' else 20,34),sp=90,house=8,fill=lit(m,1.,40,6))
    if n=='gasp': p=(0,2.2,.014,0); return H(A+['hat0','gGasp'],cu('gGasp',1.0,-8,40,dz=-.08,pos=p),pos=dict(gGasp=p),sp=80,house=8,fill=lit('gGasp',1.1,35,16,pos=p),key=lit('gGasp',.9,-50,6,.1,COLD,p))
    if n=='arrive': p=(0,-1.9,.014,pi); return H(A+['hat0','gHappy'],((.75,-3.9,1.75),(.02,-1.2,1.32),50),pos=dict(gHappy=p),sp=80,house=22,clock=(11,50),fill=((.8,-3.2,2.5),(0,-1.9,1.2),30))
    if n=='two': p,b=(-.35,-.9,.014,.75),(.42,-.75,.014,-.9); return H(A+['gHappy','bStern'],((.0,-3.4,1.62),(.04,-.8,1.42),42),pos=dict(gHappy=p,bStern=b),sp=70,house=24,clock=(11,50),fill=((-.7,-2.8,2.4),(0,-.8,1.4),42))
    if n in('boss','bossc','bosscc'):
        b=(.2,-.6,.014,0); w='bStern' if n=='boss' else 'bTalk1' if n=='bossc' else f'bTalk{i}'; d,a={'boss':(1.25,38),'bossc':(.92,34),'bosscc':(.72,32)}[n]; return H(A+[w],cu(w,d,-10,a,pos=b,dz=-.06),pos={w:b},sp=60,house=10,fill=lit(w,1.1,50,17,.5,pos=b),key=lit(w,1.,-60,6,.2,COLD,b))
    if n=='rowL': return H(A,((.35,.35,1.62),(-1.5,4.6,1.55),44),sp=95,house=10)
    if n in('c12','c1','c2'): return H([],((0,9.3,2.2),(0,11.9,3.0),32),sp=0,house=26,clock={'c12':(0,0),'c1':(1,0),'c2':(2,0)}[n],fill=((.8,9.8,2.7),(0,12,3.1),40))
    if n in('cnt0','cnt1'):
        k=1.9 if n=='cnt0' else 4.6; p=(-.05,k,.014,2.25 if n=='cnt0' else -2.2); p=(p[0],p[1],p[2],(.55 if n=='cnt0' else -.55)); return H(A+['hat0' if 0 else 'gCount'],((.10,k-1.7,1.6),(.0,k+.6,1.48),46),pos=dict(gCount=p),sp=85,house=12,clock=(0,0) if n=='cnt0' else (1,0),fill=((-.5,k-1.5,2.3),(0,k,1.4),20))
    if n=='cntf': p=(0,1.6,.014,0); return H(A+['hat0','gCount'],cu('gCount',.85,10,36,pos=p),pos=dict(gCount=p),sp=70,house=8,fill=lit('gCount',1.,40,12,pos=p),key=lit('gCount',.9,-50,6,.1,COLD,p))
    if n=='t13': return H(A+['hat0'],((-.4,2.7,1.9),(HX,HY+.2,1.40),46),sp=190,only=['hat'],house=6)
    if n=='alive': p=(0,3.4,.014,0); return H(A+['hat0','gGasp'],((0,.1,2.95),(0,4.1,.75),58),pos=dict(gGasp=p),sp=110,house=7,fill=((0,2.0,2.7),(0,3.4,1.3),45))
    if n=='walk': y=r(5.6-2.2*u); k=int(u*6.99)%2; p=(0,y,.014,0); return H(A+['hat0',f'gW{k}'],((.12,r(y-2.35),1.35),(0,y,1.30),50),pos={f'gW{k}':p},sp=85,house=9,fill=((.5,r(y-2),2.3),(0,y,1.4),24))
    if n=='whistle': p=(0,2.6,.014,0); return H(A+['hat0','gFake'],cu('gFake',.72,0,36,pos=p),pos=dict(gFake=p),sp=80,house=8,fill=lit('gFake',.9,35,11,pos=p),key=lit('gFake',.8,-50,5,.1,COLD,p))
    if n=='queen': return H(A,cu('queen',.72,14,36),sp=70,house=8,fill=lit('queen',.8,45,6))
    if n=='pirate': return H(A,cu('pirate',.72,-14,36),sp=70,house=8,fill=lit('pirate',.8,-45,6))
    if n=='clown0': return H(A,cu('clown',.95,-48,36),sp=70,house=8,fill=lit('clown',1.,-10,8))
    if n=='clown1': return H([m for m in A if m!='clown']+['clown1'],cu('clown1',.95,-48,36),sp=70,house=8,fill=lit('clown1',1.,-10,8))
    if n=='clown2': return H([m for m in A if m!='clown']+['clown1'],cu('clown1',.55,-48,34,dz=-.02),sp=60,house=6,fill=lit('clown1',.8,-20,6))
    if n=='see': p=(-.25,4.4,.014,.95); return H(A+['gSee'],cu('gSee',.85,12,36,pos=p),pos=dict(gSee=p),sp=80,house=8,fill=lit('gSee',1.,45,13,pos=p),key=lit('gSee',.9,-50,5,.1,COLD,p))
    if n=='plate': return H(A,((.05,.30,.62),(.90,.80,.14),36),sp=80,house=12,fill=((.3,.0,.9),(1.0,.8,.15),10))
    if n=='noplate': return H(A+['hat0'],((-.05,HY-.70,.72),(.91,HY-.18,.20),42),sp=80,house=12,fill=((.2,HY-1.1,1.0),(1.0,HY-.2,.15),12))
    if n=='hat': return H(A+['hat0'],((-.25,HY-1.35,1.05),(HX-.05,HY,1.32),50),sp=95,house=8,fill=((-.2,HY-1.6,2.2),(HX,HY,1.4),12))
    if n=='hatc': w=f'hat{i%2}'; return H([m for m in A if m!='magic']+['magic',w],cu(w,.62,8,38,dz=-.05),sp=60,house=8,fill=lit(w,.8,45,7,.2),key=lit(w,.8,-50,4,.1,COLD))
    if n in('hide','phone','phonec','we'):
        p=(1.10,-2.15,0,.35); w='gPhone2' if n=='we' else 'gPhone'; c={'hide':((-.35,-4.0,1.7),(.98,-1.9,1.22),50),'phone':cu(w,1.05,18,38,pos=p,dz=-.05),'phonec':cu(w,.70,24,36,pos=p),'we':cu(w,.55,4,36,pos=p)}[n]
        return H(A+['hat0',w],c,sp=80,house=7,fill=lit(w,1.,55,10 if n!='hide' else 26,.4,pos=p),key=lit(w,.8,-60,7,.1,COLD,p),pos={w:p},) | dict(parts=HALL+['pillar'])
    if n in('office','officec','officecc'):
        w='bPhone' if n!='officecc' else 'bGrin'; p=(S.OX,.55,0,.12); c={'office':((S.OX-.35,-2.1,1.5),(S.OX+.05,.55,1.25),46),'officec':cu(w,.95,-10,36,pos=p),'officecc':cu(w,.60,0,34,pos=p)}[n]
        return dict(parts=['office'],cam_=c,who=[w],pos={w:p},sp=0,house=0,desk=22,fill=((S.OX-1.2,-1.2,2.3),(S.OX,.55,1.4),16,COLD),rim=((S.OX-1.2,1.2,2.4),(S.OX,.5,1.5),14,WARM),exp=.7)
    if n=='back': p=(.35,HY-1.55,.014,2.45); return H(A+['hatG','gBack'],((-.45,HY-2.5,1.62),(HX-.25,HY,1.55),46),pos=dict(gBack=p),sp=85,house=7,fill=((-.5,HY-2.2,2.3),(1.0,HY-.6,1.5),14))
    if n=='tear': return H(A+['hatTear'],cu('hatTear',.50,-6,38,dz=-.035),sp=50,house=8,fill=lit('hatTear',.7,45,6,.15),key=lit('hatTear',.7,-50,5,.05,COLD))
    if n in('talk','talkc'): w=f'hatTk{i%2}'; return H(A+[w],cu(w,.62 if n=='talk' else .48,-20 if n=='talk' else -10,38,dz=-.04),sp=50,house=8,fill=lit(w,.7,35,7,.15),key=lit(w,.7,-60,5,.05,COLD))
    if n=='talk2': w=f'hatTk{i%2}'; p=(HX-.98,HY-.62,.014,pi/2+.55); return H(A+[w,'gUp'],((-.35,HY-1.9,1.65),(HX-.35,HY-.15,1.62),44),pos=dict(gUp=p),sp=70,house=8,fill=((-.6,HY-1.9,2.2),(1.0,HY-.3,1.6),13),key=((HX+.2,HY-1.5,1.9),(HX-.8,HY-.5,1.6),6,COLD))
    if n=='behind': p=(.45,4.55,.014,pi-.35); return H(A+['hatTear','gBack'],((-.25,1.7,1.72),(.30,5.6,1.42),56),pos=dict(gBack=p),sp=105,house=10,fill=((-.2,2.2,2.5),(.4,4.6,1.4),16))
    if n=='turnA': return H(T_,((.35,.35,1.62),(-1.4,4.0,1.55),46),sp=110,house=10)
    if n=='turnB': return H(T_+['hatTear'],((-.55,.0,1.75),(1.52,4.2,1.60),46),sp=110,house=10)
    if n=='turned': return H(T_,((0,-2.6,1.75),(0,5,1.30),50),sp=135,house=12)
    if n=='turnc': return H(T_,cu('clownT',.62,-54,38,dz=-.03),sp=60,house=5,fill=lit('clownT',.8,-25,6))
    RD=dict(sp=0,house=0,red=34,exp=.7,amb=('#3a0c0c',.10))
    if n=='red1': return H(['divaT','brideT','jazzT','granT','starT'],((0,-2.6,1.75),(0,5,1.30),50),**(RD|dict(red=70)),fill=((0,-1,3.2),(0,3,1.2),60,RED))
    CH=['clown','king','judge','pirate','magic','queen','prof','star']; k=int(u*7.99)%2
    if n=='rush':
        y=r(4.6*(1-u)); P=[(-.05,0),(.72,.9),(-.75,1.0),(.25,2.1),(-.35,2.6),(.85,3.0),(-.95,3.4),(.1,4.2)]; w=[f'{m}R{(k+j)%2}' for j,m in enumerate(CH)]; return H(w,((.05,-.75,1.15),(0,3,1.35),58),pos={m:(p[0],r(p[1]+y+.45),.014,0) for m,p in zip(w,P)},**RD,torch=((.3,-.8,1.3),(0,3,1.35),700),fill=((0,-.5,2.4),(0,2,1.3),25,RED),roll=(4,-4)[k])
    if n=='rush2':
        x=r(-.75+2.0*u); w=[f'{m}R{(k+j)%2}' for j,m in enumerate(CH[:5])]; P=[(.0,0),(-.75,.5),(-1.3,-.35),(-2.0,.25),(-2.7,-.1)]; return H(w,((-.5,1.2,1.30),(.25,5.2,1.32),44),pos={m:(r(x+p[0]+.3),4.4+p[1],.014,pi/2+.15) for m,p in zip(w,P)},**RD,torch=((-.4,1.1,1.5),(.1,4.6,1.35),900),fill=((0,2,2.6),(0,4.4,1.3),30,RED),roll=(-3,3)[k])
    if n in('giveh','giveh2'):
        g=(.35,4.35,.014,1.75); m=(.95,4.45,.014,-1.45); m=(1.00,4.47,.014,-1.45); d=n=='giveh2'; return H(['manGive','gHgive'],((.62,2.35,1.55),(.68,4.4,1.45),42) if not d else ((.60,3.25,1.60),(.50,4.42,1.50),36),pos=dict(manGive=m,gHgive=g),**RD,fill=((.2,2.9,2.2),(.65,4.4,1.6),22,WARM),key=((1.3,3.3,1.6),(.6,4.4,1.5),16,RED))
    if n=='plead': w=f'manPl{i%2}'; p=(.3,4.4,.014,0); return H([w],cu(w,.72,6,38,pos=p,dz=-.05),pos={w:p},**RD,fill=lit(w,.9,40,9,.2,WARM,p),key=lit(w,.8,-55,12,.1,RED,p))
    if n=='flee': y=r(5.8+2.6*u); w=f'manRun{int(u*8.99)%2}'; return H([w,'gHfz'],((-.35,3.0,1.5),(.25,8,1.15),52),pos={w:(-.05,y,.014,pi),'gHfz':(HX,HY,PH,HR)},**RD,torch=((-.2,2.9,1.7),(0,8.5,1.3),420),fill=((0,3.6,2.5),(0,6,1.2),24,RED))
    if n=='chase':
        y=r(4.4+3.4*u); P=[(.15,0),(-.55,.4),(.7,-.5),(-.35,-1.0),(.35,-1.6),(-.8,-1.7)]; w=[f'{m}R{(k+j)%2}' for j,m in enumerate(CH[:6])]; mr=f'manRun{k}'; return H(w+[mr],((-.25,1.0,1.75),(.1,8,1.05),54),pos={**{m:(p[0],r(y+p[1]),.014,pi) for m,p in zip(w,P)},mr:(0,r(min(10.6,y+2.9)),.014,pi)},**RD,torch=((-.2,.9,2.0),(0,7,1.2),800),fill=((0,2.4,2.6),(0,5,1.2),26,RED),roll=(3,-3)[k])
    if n=='frozen': p=(HX,HY,PH,HR); w=['clownR0','kingR1']; return H(['gHfz']+w,cu('gHfz',.78,-6,42,dz=-.05,pos=p),pos={'gHfz':p,'clownR0':(HX-.62,HY+.35,.014,pi-.35),'kingR1':(.0,HY+1.4,.014,pi)},**RD,fill=lit('gHfz',.8,35,9,.2,WARM,p),key=lit('gHfz',.8,-50,14,.1,RED,p))
    if n=='slam': return H([],((0,8.4,1.35),(0,12,1.45),48),**RD,fill=((.6,9,2.6),(0,12,1.2),45,RED),torch=((0,8.3,1.4),(0,12,1.3),700))
    if n=='dark': return H([],((0,-1.8,1.5),(0,6,1.2),58),**(RD|dict(red=15)))
    if n=='lit': return H(A,((0,-2.6,1.75),(0,5,1.22),58),sp=135,house=20,clock=(3,10))
    if n=='litf': return H(A,((-.5,HY-2.2,1.55),(HX+.05,HY+.2,1.15),52),sp=95,house=12,clock=(3,10))
    if n=='smile': return H([m+'S' for m in A],cu('clownS',.85,-34,38),sp=70,house=8,fill=lit('clownS',.9,0,7))
    if n=='doors': j=i%2; p=(0,11.38,0,pi); return H([f'gPull{j}'],((.95,9.4,1.65),(-.05,11.8,1.25),44),pos={f'gPull{j}':p},sp=60,house=20,dd=0,clock=(3,15),fill=((.9,9.8,2.4),(0,11.5,1.3),26))
    if n=='empty': return H(A,((-.05,HY-1.6,1.55),(HX-.02,HY,.42),46),sp=170,only=['hat'],house=6,clock=(3,20),fill=((0,HY-1.6,2),(HX,HY,.4),30))
    if n=='climb': return H(A+['gClimb'],((-.70,HY-2.0,1.35),(HX-.45,HY-.12,1.0),52),pos=dict(gClimb=(HX-.62,HY-.32,.014,pi-HR-.35)),sp=95,house=9,fill=((-.4,HY-1.6,2.2),(HX-.4,HY,1.2),13))
    if n=='place': return H(A+['gH0'],((-.30,HY-1.35,1.10),(HX-.05,HY,1.28),50),sp=95,house=8,fill=((-.2,HY-1.6,2.2),(HX,HY,1.4),12))
    if n=='her1': return H(A+['gH0'],cu('gH0',.75,-10,38,dz=-.06),sp=60,house=14,clock=(9,0),fill=lit('gH0',.9,45,8,.2),key=lit('gH0',.8,-50,4,.1,COLD))
    if n=='newg': y=r(.9+2.0*u); k=int(u*7.99)%2; w=f'nW{k}'; return H(A+['gH0',w],((.55,HY+1.75,1.85),(.05,-.2,1.22),50),pos={w:(0,y,.014,pi)},sp=90,house=9,fill=((.6,y+2.2,2.3),(0,y,1.3),22))
    if n=='newc': p=(0,1.3,.014,pi); return H(A+['nCount'],cu('nCount',.95,-10,40,pos=p,dz=-.08),pos=dict(nCount=p),sp=80,house=9,fill=lit('nCount',1.,40,17,pos=p),key=lit('nCount',.9,-50,7,.1,COLD,p))
    if n=='point': p=(-.35,3.4,.014,pi-.75); return H(A+['gH0','nCount'],((-.75,2.0,1.72),(HX-.1,HY+.1,1.45),48),pos=dict(nCount=p),sp=95,house=9,fill=((-.8,2.2,2.4),(.4,4.2,1.4),18))
    if n=='her2': return H(A+['gH1'],cu('gH1',.52,-8,38,dz=-.04),sp=50,house=8,fill=lit('gH1',.7,45,7,.15),key=lit('gH1',.7,-50,5,.05,COLD))
    if n=='call': w=f'nPh{i%2}'; p=(0,1.6,.014,.91); return H([m for m in A if m!='clown']+['clownS','gH1',w],cu(w,.90,0,42,pos=p,dz=-.05,dx=-.08),pos={w:p,'clownS':(-1.40,2.28,PH,S.HOME['clownS'][3]-.1)},sp=80,house=8,fill=lit(w,1.,40,15,pos=p),key=lit(w,.9,-50,7,.1,COLD,p))
    if n=='her3': return H(A+['gH1'],cu('gH1',.40,-6,36,dz=-.025),sp=45,house=7,fill=lit('gH1',.6,45,6,.12),key=lit('gH1',.6,-50,5,.05,COLD))
    if n=='final':
        return H(['clownS','kingS','gH2'],cu('gH2',.90,-4,47,dz=.03,dx=.0),pos=dict(clownS=(HX+.24,HY+.40,PH,HR+.28),kingS=(HX+.50,HY-.02,PH,HR+.10)),sp=0,house=0,red=16,exp=.7,amb=('#141a2a',.10),fill=lit('gH2',.8,35,10,.2),key=lit('gH2',.9,-50,14,.1,RED))
    raise KeyError(n)
