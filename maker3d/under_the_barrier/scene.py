"""Under the barrier (true story, Berlin 1963). Sets: border street x=0 (barrier at y=0, east = +y, west = -y), dance hall 100, office 140, garage 180, yard 220, inserts 360.
Metres. People face -y, their left is +x."""
from base import *
DA,OF,GA,YA,IN=100.,140.,180.,220.,360.
asph=mat('asph','#1d2126',.30,'#2b2f34',1.1,.10,30); asphd=mat('asphd','#6d6c68',.85,'#5f5e5a',.8,.12,30); conc=mat('conc','#8f8d86',.9,'#77756f',1.2,.22,14); brass_=mat('brass','#c79a45',.3,metal=1); concw=mat('concw','#b9b6ac',.9,'#a19e94',1.4,.2,16); facA=mat('facA','#6b6256',.95,'#574f45',.6,.25,9); facB=mat('facB','#7a6f63',.95,'#645a50',.7,.25,9); facC=mat('facC','#5d5f60',.95,'#4c4e50',.7,.25,9); win_=mat('win','#141a22',.15,coat=.5); winl=mat('winl','#ffc878',.5,emit=2.2); brick=mat('brick','#7d4b3a',.9,'#643828',5,.3,20); strw=mat('strw','#f2efe6',.4); strr=mat('strr','#d0181c',.4); wire=mat('wire','#6e6a66',.5,metal=.7); wallg=mat('wallg','#8fa08c',.85,'#84957f',2,.05); floorw=mat('floorw','#7a5230',.35,'#5f3d22',3,.05,None,stretch=(1,8,1)); cream=mat('cream','#e8dcc0',.8); curt=mat('curt','#7c1f28',.9,'#65161f',5,.3,24); steelb_=mat('steelb','#c9d0d4',.3,metal=.8); skid=mat('skid','#050505',.9)
# ---------------- border street
with part('road'): B(-60,60,-120,160,-.2,0,asph,0)
with part('roadd'): B(-60,60,-120,160,-.2,0,asphd,0)
with part('st'):
    for sd in(-1,1): B(sd*4.2 if sd>0 else -12,12 if sd>0 else -4.2,-60,90,0,.13,conc,.03); 
    [B(-.07,.07,-52+i*4,-50+i*4,0,.004,strw,0) for i in range(36) if abs(-51+i*4)>2]
    B(-4,4,-.95,-.72,0,.005,strw,0)
    r1=np.random.default_rng(3)
    for sd in(-1,1):
        y=5.5
        for k in range(6):
            w=11+r1.random()*3; h=12+r1.random()*5; m=[facA,facB,facC][int(r1.integers(3))]; x0=10.2; a,b=(x0,x0+9) if sd>0 else(-x0-9,-x0); B(a,b,y,y+w,0,h,m,.05); xf_=sd*x0
            for fl in range(int(h//3.1)):
                for q in np.arange(y+1.2,y+w-1,2.1): B(xf_-.04 if sd<0 else xf_-.05,xf_+.05 if sd<0 else xf_+.04,q,q+1.05,1.2+fl*3.1,2.9+fl*3.1,winl if r1.random()<.16 else win_,0); B(xf_-.09,xf_+.09,q-.08,q+1.13,1.08+fl*3.1,1.2+fl*3.1,concw,.01)
            y+=w+.1
    B(-30,30,96,100,0,17,facC,.05); [B(-24+i*2.6,-22.9+i*2.6,95.9,96.05,2+j*3.2,4+j*3.2,winl if r1.random()<.2 else win_,0) for i in range(19) for j in range(4)]
with part('west'):   # behind the camera when looking west
    B(-34,34,-74,-70,0,15,facB,.05); [B(-30+i*2.6,-28.9+i*2.6,-70.05,-69.9,2+j*3.2,4+j*3.2,winl if r1.random()<.6 else win_,0) for i in range(24) for j in range(4)]
    for sd in(-1,1):
        for y in(-14,-28,-42): cyl((sd*4.8,y,0),(sd*4.8,y,5.4),.06,greyd); rod((sd*4.8,y,5.4),(sd*3.6,y,5.7),.05,greyd); ball(sd*3.6,y,5.6,.16,lampm,(1.4,1.4,.7))
def stripes(x0,x1,y0,y1,z0,z1,par=None,w=.34):
    n=int((x1-x0)/w)+1; k=(z1-z0)*.9
    for i in range(-1,n+1):
        a,b=x0+i*w,x0+(i+1)*w; cl=lambda v:min(x1,max(x0,v)); P=[(cl(a),z0),(cl(b),z0),(cl(b+k),z1),(cl(a+k),z1)]
        if P[1][0]-P[0][0]<1e-6 and P[2][0]-P[3][0]<1e-6: continue
        new('sp',[(x,y,z) for y in(y0,y1) for x,z in P],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],strr if i%2 else strw,False,par)
BR=O['bar']=group('bar')
with part('bar'):
    stripes(-4.0,3.9,-.05,.05,.953,1.075,BR,.42); [B(sd*4.05-.11,sd*4.05+.11,-.14,.14,0,1.25,strw,.02,BR) for sd in(-1,1)]; [B(sd*4.05-.115,sd*4.05+.115,-.145,.145,.45,.75,strr,.02,BR) for sd in(-1,1)]; B(4.2,4.7,-.12,.12,.88,1.16,greyd,.03,BR); cyl((4.05,-.2,1.01),(4.05,.2,1.01),.07,metal,BR)
    ball(-2.0,-.07,1.012,.055,taill,(1,.5,1),BR,n=16); B(-3.0,-2.4,-.072,-.054,1.09,1.42,strw,.01,BR); cyl((-2.7,-.075,1.255),(-2.7,-.078,1.255),.145,strr,BR,36); B(-2.8,-2.6,-.083,-.079,1.232,1.278,strw,0,BR)
with part('bars'):
    for x in np.arange(-3.6,3.7,.30): cyl((x,0,.953),(x,0,.28),.020,steelb_)
    cyl((-3.75,0,.30),(3.75,0,.30),.022,steelb_); cyl((-3.75,0,.62),(3.75,0,.62),.018,steelb_)
with part('wall'):
    for sd in(-1,1):
        for i in range(12):
            a=4.9+i*1.25; x0,x1=sorted((sd*a,sd*(a+1.22))); [B(x0,x1,.25,.6,z,z+.58,concw if (i+j)%3 else conc,.02) for j,z in enumerate((0,.6,1.2,1.8))]
            x=sd*(a+.6); rod((x,.42,2.35),(x,.05,2.95),.022,greyd); rod((x,.42,2.35),(x,.80,2.95),.022,greyd)
        for y,z in((.05,2.92),(.17,2.74),(.80,2.92),(.68,2.74),(.42,2.5)):
            xs=np.linspace(4.9,19.9,130); tube([(sd*x,y+.03*math.sin(x*21),z+.03*math.cos(x*17)) for x in xs],.006,wire,None,5)
            for x in xs[::3]: rod((sd*x-.04,y,z-.04),(sd*x+.04,y,z+.04),.004,wire,n=4)
SL=((6,1),(11,-1),(16,1))
with part('slalom'):
    for y,sd in SL:
        a,b=(-4.1,.3) if sd>0 else(-.3,4.1); B(a,b,y-.22,y+.22,0,.95,concw,.04); stripes(a+.02,b-.02,y-.235,y-.225,.62,.90,None,.42)
with part('hut'):   # guard hut beside the barrier (right) and customs shed (left, further back)
    B(5.0,7.0,2.6,4.6,.13,2.5,strw,.03); B(4.95,7.05,2.5,4.7,2.5,2.62,greyd,.02); B(5.2,6.8,2.56,2.6,1.1,2.1,winl,0); B(4.96,5.0,2.9,4.3,1.1,2.1,winl,0); [B(4.93,5.02,y,y+.05,1.05,2.15,greyd,0) for y in(2.88,3.57,4.27)]; [B(x,x+.05,2.52,2.6,1.05,2.15,greyd,0) for x in(5.18,5.97,6.77)]
    B(-9.6,-5.0,12,16.5,.13,2.8,cream,.03); B(-9.8,-4.6,11.8,16.7,2.8,2.95,greyd,.02); [B(-5.03,-4.96,y,y+1.1,1.1,2.2,winl,0) for y in(12.5,14.9)]; B(-5.03,-4.95,13.75,14.65,.13,2.2,greyd,.01); [B(x,x+1.1,11.95,12.02,1.1,2.2,winl,0) for x in(-9.0,-7.4,-6.2)]
    im=Image.new('RGB',(800,220),'#1d3a5c'); ImageDraw.Draw(im).text((400,108),'CUSTOMS',fill='#f4efe0',font=fnt('Anton',170),anchor='mm'); screen(-7.6,-5.2,11.90,2.25,2.78,imgmat('cus',im,.6,.5))
with part('flood'):
    for x,y in((-5.4,1.6),(5.4,8),(-5.4,20),(5.4,26)): cyl((x,y,0),(x,y,6.2),.07,greyd); B(x-.45,x+.45,y-.12,y+.12,6.1,6.5,greyd,.03); B(x-.40,x+.40,y-.14,y-.12,6.14,6.46,lampc,0)
with part('marks'): [B(x-.055,x+.055,-13.5,-3.0,.004,.007,skid,0) for x in(-.57,.57)]
# ---------------- scooter (nose at -y)
SC=O['sco']=group('sco'); mint=mat('mint','#7fc2ae',.25,coat=1)
with part('sco'):
    for y in(-.62,.60): cyl((-.05,y,.21),(.05,y,.21),.21,rubber,SC,32); cyl((-.055,y,.21),(.055,y,.21),.12,metal,SC,24)
    B(-.20,.20,-.40,-.34,.25,.92,mint,.10,SC,seg=4,rot=(-.18,0,0)); B(-.17,.17,-.42,.20,.20,.26,mint,.04,SC,seg=3); ball(0,.52,.44,.30,mint,(.72,1.35,.80),SC); B(-.13,.13,.10,.80,.66,.76,leather,.05,SC,seg=4); ball(0,-.62,.40,.16,mint,(.5,1.25,.55),SC); rod((0,-.60,.40),(0,-.36,1.02),.030,mint,SC); rod((-.30,-.36,1.02),(.30,-.36,1.02),.020,chrome,SC); [rod((sd*.22,-.355,1.02),(sd*.32,-.345,1.02),.024,rubber,SC) for sd in(-1,1)]; ball(0,-.44,.98,.085,mint,par=SC); cyl((0,-.51,.98),(0,-.53,.98),.065,cream,SC,24); rod((.10,.12,.25),(.22,.14,.02),.012,metal,SC)
# ---------------- rooms
def room(cx,w,y0,y1,h,wl,lo,fl,ce):
    B(cx-w,cx+w,y0,y1,-.1,0,fl,0); B(cx-w,cx+w,y1,y1+.1,0,h,wl,0); B(cx-w-.1,cx-w,y0,y1,0,h,wl,0); B(cx+w,cx+w+.1,y0,y1,0,h,wl,0); B(cx-w,cx+w,y0,y1,h,h+.1,ce,0); B(cx-w-.1,cx+w+.1,y0-.1,y0,0,h,wl,0)
    if lo: B(cx-w,cx+w,y1-.02,y1,0,1.05,lo,0); B(cx-w,cx+w,y1-.03,y1,1.05,1.09,wood,0)
with part('da'):
    room(DA,3.4,-3.6,4.0,3.2,mat('daw','#3c2a44',.9,'#33233b',2,.05),wood,floorw,dark); [B(DA+x,DA+x+.34,3.72,3.95,0,3.2,curt,.10,seg=3) for x in np.arange(-3.3,-1.2,.36)]; [B(DA+x,DA+x+.34,3.72,3.95,0,3.2,curt,.10,seg=3) for x in np.arange(1.2,3.2,.36)]
    cols=[lampm,mat('b1','#ff9a4a',.4,emit=9),mat('b2','#ff5a6a',.4,emit=7),mat('b3','#7ac8ff',.4,emit=6)]
    for k,y in enumerate((-.2,1.4,2.8)):
        P=[(DA-3.3+i*.33,y,2.95-.42*math.sin(math.pi*((i%10)/10))) for i in range(21)]; tube(P,.006,dark,None,5); [ball(x,yy,z-.05,.042,cols[(i+k)%4],n=12) for i,(x,yy,z) in enumerate(P) if i%2]
    B(DA-.9,DA+.9,3.2,3.7,0,.9,wood,.03); B(DA-.55,DA+.55,3.25,3.6,.9,1.35,tan_,.06,seg=3); [cyl((DA+q,3.24,1.12),(DA+q,3.22,1.12),.15,dark,n=28) for q in(-.27,.27)]
with part('of'):
    room(OF,2.1,-3.2,1.5,2.7,wallg,mat('oflo','#5d6f5c',.7),wood,cream); B(OF-1.0,OF+1.0,-.95,-.35,.72,.78,wood,.02); B(OF-.95,OF+.95,-.90,-.86,.05,.72,wood,.01); [B(OF+.9+i*.02,OF+1.7+i*.02,1.0,1.45,.02+i*.48,.48+i*.48,greyd,.02) for i in range(4)]; [B(OF+1.2,OF+1.4,.97,1.0,.24+i*.48,.28+i*.48,metal,.01) for i in range(4)]
    cyl((OF-.72,-.6,.78),(OF-.72,-.6,.80),.09,greyd); rod((OF-.72,-.6,.8),(OF-.72,-.6,1.12),.012,mat('brass','#c79a45',.3,metal=1)); cyl((OF-.72,-.6,1.08),(OF-.72,-.6,1.24),.14,mat('lsh','#2f6b4a',.3,coat=1),r2=.05); [B(OF+.40+i*.01,OF+.75+i*.01,-.82,-.55,.78+i*.025,.80+i*.025,paper,.003) for i in range(6)]
    B(OF-1.4,OF-.5,1.44,1.5,1.3,2.2,mat('ofmap','#c9c39a',.8,'#8fae8a',3),.01)
with part('ga'):
    room(GA,3.6,-4.6,3.4,3.4,brick,None,mat('gafl','#85827a',.7,'#75726b',1,.12,18),mat('gace','#4d4a45',.9)); B(GA-3.4,GA-1.6,2.6,3.3,0,.9,wood,.02); [B(GA-3.3+i*.4,GA-3.05+i*.4,2.75,3.1,.9,1.05+.1*(i%3),[redm,steel,tan_][i%3],.02) for i in range(4)]
    im=Image.new('RGB',(1200,300),'#f0dfb0'); d=ImageDraw.Draw(im); d.rectangle((14,14,1186,286),outline='#1f5a4a',width=12); d.text((600,146),'CARS FOR RENT',fill='#1f5a4a',font=fnt('Anton',190),anchor='mm'); screen(GA-1.5,GA+1.5,3.38,2.25,3.0,imgmat('rent',im,.7,.25))
    [cyl((GA+2.7,2.8,.12+i*.2),(GA+2.7,2.8,.30+i*.2),.32,rubber,n=32) for i in range(3)]; B(GA+1.6,GA+1.9,3.25,3.36,1.2,1.9,wood,.01); [cyl((GA-2+i*2,-.2,3.4),(GA-2+i*2,-.2,3.2),.22,greyd,r2=.10) for i in range(3)]; [ball(GA-2+i*2,-.2,3.17,.09,lampm) for i in range(3)]
with part('ya'):
    B(YA-8,YA+8,-8,3.0,-.1,0,mat('cob','#4e4c49',.6,'#3b3a38',7,.6,9),0); B(YA-8,YA+8,3.0,3.2,0,9,facB,0); B(YA-1.9,YA-.9,2.93,3.0,0,2.1,mat('grd','#2f4a3a',.5),.02); B(YA-1.75,YA-1.05,2.90,2.94,1.35,1.9,winl,0); B(YA+.7,YA+1.9,2.92,3.0,1.1,2.4,winl,0); [B(YA+q,YA+q+.06,2.9,3.0,1.05,2.45,strw,.01) for q in(.67,1.27,1.87)]; B(YA+.6,YA+2.0,2.85,3.0,1.0,1.1,concw,.02); [B(YA-3.5+k*2.6,YA-2.4+k*2.6,2.95,3.0,3.6,5.2,win_,0) for k in range(4)]; B(YA-2.2,YA-.6,2.2,3.0,2.25,2.32,greyd,.02); cyl((YA-.55,2.9,2.0),(YA-.55,2.75,2.0),.03,greyd); ball(YA-.55,2.72,2.0,.09,lampm); [cyl((YA+3.0+i*.75,2.4,0),(YA+3.0+i*.75,2.4,1.0),.30,steel) for i in range(2)]
with part('barG'): [new('x',[(GA-3,-.05,.95),(GA+1.2,-.05,.95),(GA+1.2,-.05,1.05),(GA-3,-.05,1.05)],[(0,1,2,3)],strr) for _ in(0,)]
with part('bricks'):   # wall of 30 bricks at the back of the boot, inside the car (rear = +y)
    [B(-.47+i*.158,-.47+i*.158+.150,1.545,1.612,.285+j*.062,.342+j*.062,brickr,.006,CA) for j in range(5) for i in range(6)]
def sheet_(m,w,h,name):
    g=O[name]=group(name); o=new('n',[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,par=g); u=o.data.uv_layers.new()
    for k,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[k].uv=c
def form():
    im=Image.new('RGB',(900,1200),'#e9dfc4'); d=ImageDraw.Draw(im); d.rectangle((40,40,860,1160),outline='#3b3a30',width=6); d.text((450,150),'REQUEST TO',fill='#26241c',font=fnt('Anton',130),anchor='mm'); d.text((450,300),'LEAVE',fill='#26241c',font=fnt('Anton',170),anchor='mm'); r_=np.random.default_rng(1)
    for i in range(9): y=460+i*72; d.line((90,y,810-int(r_.integers(0,300)),y),fill='#8a836c',width=7)
    i2=Image.new('RGBA',(840,360),(0,0,0,0)); dd=ImageDraw.Draw(i2); dd.rectangle((14,14,826,346),outline='#c21a14',width=22,fill=(233,223,196,225)); dd.text((420,178),'STAY HERE',fill='#c21a14',font=fnt('Anton',215),anchor='mm'); i2=i2.rotate(12,expand=True); im.paste(i2,(5,590),i2); return imgmat('form',im)
with part('ins'): B(IN-3,IN+3,.15,.25,-1,3,wood,0)
with part('form'): sheet_(form(),.75,1.0,'form'); O['form'].location=(IN,0,1.)
# ---------------- people
L=PP.LEGS; H=PP.Human; UN='toigo_male_double-breasted_suit'; EL='male_elegantsuit01'; DK='dress_knee01'
_pl={}
def plain(cid,col,rough=.85):
    k=(cid,col)
    if k in _pl: return _pl[k]
    m=next(p for p in PP.M['proxies'] if p['id']==cid); q=PP.material('clothes','plain_'+cid+col,m['texture'],m.get('normalTexture'),col,rough); nt=q.node_tree; i=nt.nodes['Principled BSDF'].inputs['Base Color']; [nt.links.remove(l) for l in list(i.links)]; i.default_value=hx(col); _pl[k]=q; return q
HE=H(gender=1,age=.06,muscle=.5,weight=.4,skin='young_caucasian_male',hair='short02',hairColor='#5a3a1e',eyebrowColor='#3c2614',eyes='green',clothes=[EL,'shoes04'])
SHE=H(gender=0,age=.05,weight=.42,skin='young_caucasian_female',hair='culturalibre_hair_01',hairColor='#4a2412',eyebrowColor='#3a1c10',eyes='brown',clothes=[DK,'shoes01'])
MUM=H(gender=0,age=.52,weight=.72,height=.4,skin='middleage_caucasian_female',hair='rehmanpolanski_hair_bun_brown',hairColor='#a39a92',eyebrowColor='#6c5c50',eyes='blue',clothes=[DK,'shoes01'])
GU=[H(gender=1,age=.28,muscle=.55,weight=.55,skin='middleage_caucasian_male',hair='short01',hairColor='#2a211b',eyebrows='eyebrow002',eyes='grey',clothes=[UN,'shoes04']),H(gender=1,age=.08,muscle=.45,weight=.35,skin='young_caucasian_male2',hair='short01',hairColor='#6a4a2c',eyebrowColor='#5a3c20',eyes='blue',clothes=[UN,'shoes04'])]
OFF=H(gender=1,age=.45,weight=.7,skin='middleage_caucasian_male',hair='short04',hairColor='#5a544c',eyebrows='eyebrow002',eyebrowColor='#3c3630',eyes='brown',clothes=[UN,'shoes04'])
TWO=H(gender=1,age=.12,muscle=.55,weight=.5,skin='young_caucasian_male',skinTint='#f4dccb',hair='short04',hairColor='#14100d',eyebrows='eyebrow002',eyebrowColor='#14100d',eyes='brown',clothes=['male_casualsuit05','shoes04'])
HEL=H(gender=0,age=.06,weight=.45,skin='young_caucasian_female2',hair='toigo_blunt_bob',hairColor='#e8c270',eyebrowColor='#9a7438',eyes='blue',clothes=['toigo_camisole_dress_with_full_skirt','shoes01'])
PLC={id(SHE):{DK:'#e2ab35'},id(MUM):{DK:'#2f7f86'},id(OFF):{UN:'#4f5a4a'},**{id(g):{UN:'#5b6350'} for g in GU}}
def V3(q): return Vector((q[0],-q[2],q[1]))
def xf(Hu,v): i=PP.BI['Head']; return V3(Hu.Rw[i]@(np.array(v,float)-Hu.J[i])+Hu.T[i])
capw=mat('capw','#59614e',.85); capb=mat('capb','#2c3a2c',.8); capv=mat('capv','#08080a',.15,coat=1)
def cap(Hu,g):
    P=Hu.P[Hu.wb[:,PP.BI['Head']]>.5]; top=P[:,1].max(); q=P[:,2][P[:,1]>top-.09]; z0=(q.max()+q.min())/2; a,b=.094,.116; yb=top-.062; n=40; A=np.linspace(0,2*math.pi,n+1)[:-1]
    rings=[(yb,1,1),(yb+.034,1.01,1.01)]; crown=[(yb+.032,1.02,1.02),(yb+.062,1.42,1.32),(yb+.074,1.38,1.28),(yb+.082,1.05,1.0),(yb+.086,.02,.02)]; tilt=lambda x,y,z:(x,y-.10*(z-z0)+.10*max(0,z-z0)+.02*max(0,(z-z0)/.12),z)
    def ringm(R,m): V=[xf(Hu,tilt(a*r1*math.cos(t),y,z0+b*r2*math.sin(t))) for y,r1,r2 in R for t in A]; new('cap',V,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(R)-1) for k in range(n)],m,True,g)
    ringm(rings,capb); ringm(crown,capw); k=20; T=np.linspace(.18*math.pi,.82*math.pi,k); V=[xf(Hu,(a*r*math.cos(t),yb+.004-dy*math.sin((t-.18*math.pi)/.64),z0+b*r*math.sin(t)+e*math.sin((t-.18*math.pi)/.64))) for r,dy,e in((1.0,0,0),(1.05,.014,.022),(1.05,.034,.042)) for t in T]; new('vis',V,[(i*k+q,i*k+q+1,(i+1)*k+q+1,(i+1)*k+q) for i in range(2) for q in range(k-1)],capv,True,g)
fear=dict(browInnerUpLeft=1,browInnerUpRight=1,eyeWideLeft=.8,eyeWideRight=.8,mouthFrown=.3); shock=dict(fear,browOuterUpLeft=.8,browOuterUpRight=.8,eyeWideLeft=1,eyeWideRight=1,mouthFrown=0,jawOpen=.4)
calm=dict(mouthSmile=.3); grin=dict(mouthSmile=.9,browOuterUpLeft=.3,browOuterUpRight=.3,eyeSquintLeft=.3,eyeSquintRight=.3); effort=dict(browDownLeft=.8,browDownRight=.8,eyeSquintLeft=.4,eyeSquintRight=.4); smirk=dict(mouthSmileLeft=.9,browOuterUpLeft=.7,mouthSmile=.35,eyeSquintRight=.4); sad=dict(browInnerUpLeft=1,browInnerUpRight=1,mouthFrown=.8); stern=dict(browDownLeft=.8,browDownRight=.8,mouthFrown=.6,eyeSquintLeft=.3,eyeSquintRight=.3); joy=dict(mouthSmile=1,jawOpen=.4,browOuterUpLeft=.6,browOuterUpRight=.6,eyeSquintLeft=.4,eyeSquintRight=.4); shut=dict(browDownLeft=.8,browDownRight=.8,eyeBlinkLeft=1,eyeBlinkRight=1,mouthStretch=.7,jawOpen=.15)
def P_(hand=None,lean=0,neck=0,nod=0,curl=(.4,.4),**k):
    A=dict(PP.STAND['aim']) if hand is None else dict(L)
    if hand and len(hand)==1: sd='Left' if 'Left' in hand else 'Right'; ot='Right' if sd=='Left' else 'Left'; A.update({ot+'Arm':PP.STAND['aim'][ot+'Arm'],ot+'ForeArm':PP.STAND['aim'][ot+'ForeArm']})
    d=dict(aim=A,turn={'Spine':((1,0,0),lean),'Neck':((0,1,0),neck),'Head':((1,0,0),nod)},curl=dict(Left=curl[0],Right=curl[1]))
    if hand: d['hand']={k_:(v,((.8,-.6,-.3) if k_=='Left' else (-.8,-.6,-.3))) for k_,v in hand.items()}
    d.update(k); return d
def man(n,Hu,pose,face,loc=(0,0,0),rz=0,par=None,hat=False):
    with part(n):
        g=Hu.build(n,pose,face); g.location=loc; g.rotation_euler=(0,0,rz); O[n]=g
        for ob in list(g.children):
            for cid,col in PLC.get(id(Hu),{}).items():
                if ob.data.materials and ob.data.materials[0].name.split('.')[0]==cid and len(ob.data.polygons)>0: ob.data.materials[0]=plain(cid,col)
        if hat: cap(Hu,g)
        if par: g.parent=par
    return g
def held(Hu,side='Right'): return (V3(Hu.joint(side+'HandIndex3'))+V3(Hu.joint(side+'HandThumb3')))/2
# --- driver: hips at y=.27 (car), hands on the wheel. body coords: y up, z forward
def drv(lean=-14,nod=10,neck=0,hy=-.62,dn=0,side=0,hands=True,**k):
    d=dict(aim=dict(PP.STAND['aim']),turn={'Spine':((1,0,0),lean),'Spine1':((0,0,1),side),'Neck':((0,1,0),neck),'Head':((1,0,0),nod)},curl=dict(Left=.9,Right=.9),root=(0,hy,0),foot=dict(Left=((.09,.38,.78),(.15,1,.4)),Right=((-.09,.38,.78),(-.15,1,.4))),hand=dict(Left=((.175,.78,.26),(.8,-.7,-.1)),Right=((-.175,.78,.26),(-.8,-.7,-.1)))); d.update(k); return d
SEAT=(.27,.32,.0)
for pre,Hu in(('dr',HE),('t2',TWO)):
    man(pre+'0',Hu,drv(),dict(effort,mouthPress=.6),SEAT,0,CA); man(pre+'1',Hu,drv(nod=6,neck=10),dict(fear,mouthPress=.5) if Hu is HE else smirk,SEAT,0,CA)
    man(pre+'D',Hu,drv(lean=44,nod=20,side=0,hy=-.62),shut,(.27,.40,-.0),0,CA)    # ducked down behind the wheel
man('dr2',HE,drv(lean=-8,nod=6),dict(effort,jawOpen=.35,mouthStretch=.6,eyeWideLeft=.3,eyeWideRight=.3),SEAT,0,CA); man('drJ',HE,drv(lean=-6,nod=-6,hand=dict(Left=((.55,1.36,.10),(.8,-.6,-.3)),Right=((-.42,1.40,.12),(-.8,-.6,-.3)))),joy,SEAT,0,CA)
# --- lying curled on the side across the car. g(x along the car's width) : head towards +x or -x
def curled(n,Hu,f,loc,rz,par,neck=0,nod=0,hands=((.11,.44,.22),(-.11,.42,.24)),tuck=1.,tilt=0):
    d=dict(aim=dict(LeftUpLeg=(.05,.55*tuck,1),LeftLeg=(.0,-1,-.35),RightUpLeg=(-.05,.5*tuck,1),RightLeg=(.0,-1,-.30)),turn={'Spine':((1,0,0),16),'Spine1':((1,0,0),12),'Neck':((0,1,0),neck),'Head':((1,0,0),nod)},curl=dict(Left=.7,Right=.7),hand=dict(Left=(hands[0],(.6,-.8,-.1)),Right=(hands[1],(-.6,-.8,-.1))),root=(0,-.95,0))
    g=man(n,Hu,d,f,loc,0,par); q=Matrix.Rotation(rz,3,'Z')@Matrix.Rotation(math.radians(90+tilt),3,'Y'); g.rotation_euler=q.to_euler(); return g
def roll_(g,deg): g.rotation_euler=(Matrix.Rotation(math.radians(deg),3,'X')@g.rotation_euler.to_matrix()).to_euler()
HU=((.10,.47,.21),(-.11,.44,.22))
def trunk(n,Hu,f,neck=0): roll_(curled(n,Hu,f,(.30,1.20,.50),math.pi,CA,neck=neck,nod=-2,hands=HU),50)
for i,f in enumerate((dict(shock,jawOpen=.25),dict(shut,mouthStretch=.8),dict(fear,eyeWideLeft=1,eyeWideRight=1,mouthPress=.7),dict(stern,browOuterUpLeft=.9,mouthPress=.8,mouthFrown=.8))): trunk(f'mt{i}',MUM,f,(-8,10,-22,-4)[i])
curled('mtC',MUM,dict(stern,browOuterUpLeft=.9,mouthPress=.8,mouthFrown=.8),(.30,1.20,.47),math.pi,CA,neck=-4,nod=-2,hands=((.12,.12,.22),(-.12,.10,.24))); roll_(O['mtC'],50)
trunk('ht',HEL,dict(grin,browOuterUpLeft=.8))
for i,f in enumerate((fear,dict(shock,jawOpen=.15))): roll_(curled(f'sb{i}',SHE,f,(-.36,.78,.50),0,CA,neck=(10,-10)[i],nod=-4),-58)
# dance hall
man('daH',HE,P_(dict(Left=(.02,1.26,.38),Right=(-.10,1.10,.40)),2,10,8,(.2,.2)),dict(grin,mouthSmile=.7),(DA-.20,.02,0),math.radians(74)); man('daS',SHE,P_(dict(Left=(.10,1.42,.34),Right=(-.06,1.44,.34)),0,10,-6,(.2,.2)),dict(grin,mouthSmile=.85),(DA+.20,.0,.0),math.radians(-74))
# police office
man('ofA',OFF,P_(dict(Right=(-.20,1.30,.46),Left=(.34,.84,.42)),4,0,0,(.5,.9)),dict(stern,jawOpen=.25),(OF,0,0)); man('ofB',OFF,P_(dict(Right=(-.22,1.44,.44),Left=(.34,.84,.42)),6,6,0,(.5,.9)),dict(stern,jawOpen=.5),(OF,0,0))
man('shO',SHE,P_(dict(Left=(.09,1.12,.27),Right=(-.09,1.12,.27)),0,-10,4,(.7,.7)),dict(sad,eyeWideLeft=.3,eyeWideRight=.3),(OF,0,0)); man('shW',SHE,P_(dict(Left=(.09,1.12,.27),Right=(-.09,1.12,.27)),0,8,0,(.7,.7)),sad,(-.2,1.6,0)); man('heW',HE,P_(None,0,0,4),sad,(.5,-1.5,0),math.pi)
# scooter at the barrier: he kneels beside it
KN=dict(aim=dict(PP.STAND['aim']),turn={'Spine':((1,0,0),14),'Neck':((0,1,0),0),'Head':((1,0,0),0)},curl=dict(Left=.7,Right=.8),root=(0,-.50,0),foot=dict(Left=((.16,.08,.22),(.2,.4,1)),Right=((-.14,.06,-.38),(-.1,-.3,1))))
def kneel(neck,nod,**h): d={k:(dict(v) if isinstance(v,dict) else v) for k,v in KN.items()}; d['turn']['Neck']=((0,1,0),neck); d['turn']['Head']=((1,0,0),nod); d['hand']={k:(v,((.8,-.6,-.3) if k=='Left' else (-.8,-.6,-.3))) for k,v in h.items()}; return d
man('kn0',HE,kneel(-30,6,Left=(.30,.62,.42),Right=(-.05,.62,.50)),dict(stern,mouthPress=.5),(.55,.72,0)); man('kn1',HE,kneel(20,-16,Left=(.30,.62,.42),Right=(-.05,.62,.50)),dict(smirk,mouthPress=.4,eyeWideLeft=.3),(.55,.72,0))
with part('tape'): tpm=mat('tpm','#f2c21c',.5); B(.462,.492,.10,.106,0,.953,tpm,0); [B(.462,.475 if i%5 else .485,.097,.10,i*.0254-.0015,i*.0254+.0015,dark,0) for i in range(1,38)]; cyl((.45,.13,.03),(.505,.13,.03),.032,metal,None,24)
man('hmT',HE,kneel(0,30,Right=(-.055,.90,.50),Left=(.05,.12,.52)),effort,(.42,.62,0))
man('guS',GU[0],P_(None,0,14,0,(.5,.5)),dict(stern,browOuterUpLeft=.8),(2.2,3.6,0),.45,hat=True)
# garage
man('gaH',HE,P_(dict(Left=(.40,1.50,.34),Right=(-.40,1.45,.34)),0,-16,0,(.1,.1)),dict(joy,jawOpen=.3),(GA-.55,1.75,0),.2); man('gaT',HE,P_(dict(Left=(.52,1.35,.40),Right=(-.52,1.35,.40)),0,0,4,(.7,.7)),dict(grin,browOuterUpLeft=.7),(GA,0,0))
man('t2G',TWO,P_(dict(Right=(-.20,1.46,.42)),0,6,0,(.4,.8)),dict(smirk,mouthSmile=.8),(GA,0,0))
with part('t2G'): q=held(TWO); r_=.028; tube([q+Vector((r_*math.cos(a),0,-.03+r_*math.sin(a))) for a in np.linspace(0,2*math.pi,15)],.004,chrome,O['t2G'],6); [B(q.x+a-.006,q.x+a+.006,q.y-.004-b,q.y+.004-b,q.z-.13,q.z-.055,m,.002,O['t2G']) for a,b,m in((-.012,.0,brass_),(.012,.012,chrome))]
# yard: mother looks at the boot
man('muY',MUM,P_(dict(Left=(.10,1.38,.22),Right=(-.10,1.38,.22)),4,14,6,(.2,.2)),dict(shock,jawOpen=.45),(YA+.80,.05,0),.75); man('heY',HE,P_(dict(Left=(.36,1.05,.42)),4,-16,4,(.05,.4)),dict(grin,browInnerUpLeft=.8,browInnerUpRight=.8),(YA-.86,.25,0),-.6)
# border guards
def torch(n,Hu,d=(0,-1,.05)):
    with part(n): q=held(Hu); d=Vector(d).normalized(); cyl(q-d*.10,q+d*.06,.018,strap,O[n],16); cyl(q+d*.06,q+d*.10,.02,strap,O[n],20,.034); cyl(q+d*.10,q+d*.104,.031,lampm,O[n],20)
man('gpA',GU[0],P_(dict(Left=(.10,1.26,.38),Right=(-.30,1.12,.30)),2,0,10,(.6,.8)),stern,(0,0,0),0,hat=True); man('gpB',GU[0],P_(dict(Left=(.10,1.26,.38),Right=(-.30,1.12,.30)),2,10,2,(.6,.8)),dict(stern,browOuterUpLeft=1,browDownLeft=0),(0,0,0),0,hat=True)
for n in('gpA','gpB'):
    with part(n): q=held(GU[0],'Left'); [B(q.x-.10+a,q.x+a,q.y-.02,q.y-.012,q.z-.03,q.z+.12,mat('pass','#8c1f24',.6),.004,O[n],rot=(-.25,0,.12*(1 if a else -1))) for a in(0,)]; B(q.x-.095,q.x-.005,q.y-.010,q.y-.006,q.z-.025,q.z+.115,paper,.002,O[n],rot=(-.25,0,-.12))
    torch(n,GU[0],(.1,-.9,-.1))
man('gcA',GU[1],P_(dict(Right=(-.42,1.50,.30),Left=(.30,1.05,.30)),0,0,0,(.3,.85)),stern,(0,0,0),0,hat=True); torch('gcA',GU[1],(0,-1,0)); man('gcB',GU[1],P_(dict(Right=(-.25,1.35,.45),Left=(.30,1.05,.30)),0,0,0,(.3,.85)),stern,(0,0,0),0,hat=True); torch('gcB',GU[1],(.2,-1,-.1))
man('gsA',GU[0],P_(dict(Left=(.45,1.40,.30),Right=(-.45,1.35,.30)),-6,-14,0,(.1,.1)),dict(shock,jawOpen=.7),(0,0,0),0,hat=True); man('gsB',GU[1],P_(dict(Right=(-.30,1.50,.50),Left=(.40,1.1,.25)),8,14,0,(.3,.25)),dict(shock,jawOpen=.75,browDownLeft=.6),(0,0,0),0,hat=True)
man('ghA',GU[0],P_(dict(Left=(.20,1.62,.02),Right=(-.20,1.62,.02)),0,0,0,(.2,.2)),dict(shock,jawOpen=.6),(0,0,0),0,hat=True); man('ghB',GU[1],P_(dict(Left=(.12,1.32,.24),Right=(-.12,1.32,.24)),0,-24,10,(.2,.2)),dict(sad,eyeBlinkLeft=.7,eyeBlinkRight=.7),(0,0,0),0,hat=True)
# free: embrace, mother pops out of the boot
man('fr0',HE,P_(dict(Left=(.02,1.28,.40),Right=(-.10,1.12,.42)),4,10,6,(.2,.2)),dict(grin,eyeBlinkLeft=1,eyeBlinkRight=1),(0,0,0),math.radians(78)); man('fr1',SHE,P_(dict(Left=(.10,1.42,.36),Right=(-.05,1.46,.36)),4,10,0,(.2,.2)),dict(joy,eyeBlinkLeft=.9,eyeBlinkRight=.9,browInnerUpLeft=.9,browInnerUpRight=.9),(0,0,0),math.radians(-78))
MJ=P_(dict(Left=(.42,1.72,.12),Right=(-.42,1.76,.12)),0,0,-6,(.3,.3)); man('muJ',MUM,MJ,dict(joy,jawOpen=.6),(0,1.28,-.42),math.pi,CA)
# ---------------- lights, sky, camera
O['sun']=sun((math.radians(50),0,math.radians(35)),3.8,'#fff1d6',.02); O['fill']=area(0,0,0,.9,.9,0,'#fff2e2'); O['fill2']=area(0,.6,1.98,1.6,1.2,0,'#e8f0ff'); O['key']=area(0,0,0,.35,.35,0,'#ffe9c8')
FL=[area(x,y-.2*0,6.3,1.0,1.0,0,'#dfe9ff') for x,y in((-5.2,1.4),(5.2,7.8),(-5.2,19.8),(5.2,25.8),(-4.4,-14),(4.4,-9))]
for o,(x,y) in zip(FL,((-1,-1),(0,6),(0,16),(0,22),(0,-13),(0,-6))): o.rotation_euler=(Vector((x,y,.4))-o.location).to_track_quat('-Z','Y').to_euler()
hs=[]
for sd in(-1,1): l=bpy.data.lights.new('hl','SPOT'); l.spot_size=math.radians(62); l.spot_blend=.6; l.color=hx('#ffeac0')[:3]; l.shadow_soft_size=.06; o=bpy.data.objects.new('hl',l); o.parent=CA; o.location=(sd*.47,-1.80,.545); o.rotation_euler=(math.radians(84),0,math.pi); bpy.context.scene.collection.objects.link(o); hs.append(o)
nt=s.world.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); LK=nt.links.new; LK(bg.outputs[0],out.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); LK(tc.outputs['Generated'],sp.inputs[0]); LK(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[1].position=.5; LK(rp.outputs[0],bg.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.view_settings.exposure=.1; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=400; cam.clip_start=.03
def at(o,p,t,roll=0):
    o.location=p; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
SK=dict(day=('#c9d2d8','#7f97ad',.95,2.2,'#fff1d6',50,35),night=('#26324e','#060a18',.42,.10,'#9db8ff',45,-40),yard=('#26324e','#060a18',.5,.12,'#9db8ff',45,-40))
ALL=[o for v in SETS.values() for o in v]
def state(parts,cam_,who=(),pos={},sky='in',fill=None,key=None,f2=None,roll=0,f=0,lid=0,hl=0,fl=0,ex=.1):
    p,t,a=cam_; at(co,p,t,math.radians(roll)); cam.angle=math.radians(a); vis=set(); cam.dof.use_dof=f>0; cam.dof.aperture_fstop=f or 8; cam.dof.focus_distance=(Vector(p)-Vector(t)).length; s.view_settings.exposure=ex+(.50 if sky in('night','yard') else .15)
    for n in list(parts)+list(who): vis|=set(SETS[n])
    for o in ALL: o.hide_render=o not in vis
    LID.rotation_euler=(math.radians(lid),0,0)
    for n in('car','sco','windg'): O[n].location=(0,0,0); O[n].rotation_euler=(0,0,0)
    for n,q in pos.items(): O[n].location=q[:3]; O[n].rotation_euler=(q[4] if len(q)>4 else 0,q[5] if len(q)>5 else 0,q[3] if len(q)>3 else 0)
    if 'windg' in pos: bpy.context.view_layer.update(); q=pos['windg']; O['windg'].matrix_basis=CA.matrix_basis.inverted()@Matrix.Translation(q[:3])
    for n,v in(('fill',fill),('key',key)):
        if v: at(O[n],*v[:2]); O[n].data.energy=v[2]
        else: O[n].data.energy=0
        O[n].hide_render=not v
    O['fill2'].hide_render=not f2
    if f2: O['fill2'].location=f2[:3]; O['fill2'].data.energy=f2[3]
    for o in FL: o.data.energy=fl; o.hide_render=not fl
    for o in hs: o.data.energy=hl; o.hide_render=not hl
    headl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=14 if hl else .3
    for m,v in((lampc,14),(winl,2.2)): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.15 if sky=='day' else v
    if sky in SK:
        h,z,b,sp_,sc,sx_,sz=SK[sky]; e[0].color=hx(h); e[1].color=hx(z); bg.inputs[1].default_value=b; O['sun'].data.energy=sp_; O['sun'].data.color=hx(sc)[:3]; O['sun'].rotation_euler=(math.radians(sx_),0,math.radians(sz))
    else: e[0].color=hx('#a9c6d8'); e[1].color=hx('#a9c6d8'); bg.inputs[1].default_value=.12; O['sun'].data.energy=0
def render(path,w=720,spp=24,h=None): s.render.resolution_x=w; s.render.resolution_y=h or w*16//9; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def fast(): c=s.cycles; c.use_adaptive_sampling=False; c.max_bounces=3; c.diffuse_bounces=2; c.transmission_bounces=2
