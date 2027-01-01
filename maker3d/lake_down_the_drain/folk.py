# people: driller (red hat), young roughneck (yellow), electrician (white hat with lamp), two bosses, miners
C3=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); H_=PP.Human; ST=PP.STAND; EY={}; HATS={}
def attach(h,g,bone):
    b=PP.BI[bone]; R3=C3@h.Rw[b]@C3.T; t=V3(h.T[b])-Matrix(R3.tolist())@V3(h.J[b]); q=group('att'); q.parent=g; q.matrix_local=Matrix.Translation(t)@Matrix(R3.tolist()).to_4x4(); return q
def hat(h,g,col,lamp):      # hard hat: shell, rim, peak, ridge; with a miner's lamp
    m=mat('hat'+col,col,.38,coat=.4); q=attach(h,g,'Head'); k=h.R0; y0=k['L'][1]+.052; P=h.P[h.P[:,1]>y0]; zc=(P[:,2].max()+P[:,2].min())/2; rz=(P[:,2].max()-P[:,2].min())/2+.022; rx=abs(P[:,0]).max()+.020; ry=k['top']-y0+.030; n=40; V=[];F=[]
    for i in range(13):
        a=pi/2*i/12
        for j in range(n): b=2*pi*j/n; V.append(V3((rx*math.cos(a)*math.cos(b),y0+ry*math.sin(a),zc+rz*math.cos(a)*math.sin(b))))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(12) for j in range(n)]; new('hat',V,F,m,True,q)
    V=[V3((rx*e*math.cos(b),y0+d,zc+(rz*e+(pk*max(0,math.sin(b))**3))*math.sin(b))) for e,d,pk in((.97,.006,0),(1.09,-.004,.045),(1.09,-.012,.045),(.97,-.006,0)) for b in np.linspace(0,2*pi,n,endpoint=False)]; new('rim',V,[(i*n+j,i*n+(j+1)%n,((i+1)%4)*n+(j+1)%n,((i+1)%4)*n+j) for i in range(4) for j in range(n)],m,True,q)
    pts=[V3((0,y0+ry*1.02*math.sin(a),zc+rz*1.02*math.cos(a))) for a in np.linspace(.15,pi-.15,14)]; [rod(a,b,.010,m,q,n=8) for a,b in zip(pts,pts[1:])]
    if lamp:
        a=V3((0,y0+ry*.42,zc+rz*.90)); b=V3((0,y0+ry*.44,zc+rz*.90+.035)); rod(a,b,.026,dark,q,n=20); b2=V3((0,y0+ry*.44,zc+rz*.90+.044)); rod(b,b2,.021,mat('hlamp','#fff3dc',.3,emit=18),q,n=20)
        l=bpy.data.lights.new('hl','SPOT'); l.energy=60; l.spot_size=1.0; l.spot_blend=.7; l.color=(1,.93,.8); l.shadow_soft_size=.03; o=bpy.data.objects.new('hl',l); s.collection.objects.link(o); o.parent=q; o.location=V3((0,y0+ry*.44,zc+rz*.90+.06)); o.rotation_euler=(pi/2-.12,0,pi)
def mk(key,hatc,lamp,**k):
    h=H_(**k); h.R0=marks(h); h.cut=h.R0['L'][1]+.056 if hatc else None; 
    real_face(h,key,TMP); h.hatc,h.lamp=hatc,lamp; return h
WK=lambda c,sh='shoes02':dict(clothes=['male_worksuit01',sh],colors={'male_worksuit01':c})
PPL=dict(
 dr=mk('dr','#b3261c',0,gender=1,age=.33,muscle=.68,weight=.62,skin='middleage_caucasian_male',hair='short01',hairColor='#4a3626',eyebrowColor='#33241a',eyes='brown',**WK('#d8c7b0')),
 rn=mk('rn','#d9a21c',0,gender=1,age=.07,muscle=.6,weight=.46,asian=.45,caucasian=.55,skin='young_asian_male',hair='short02',hairColor='#1c1512',eyebrowColor='#1c1512',eyes='brown',**WK('#b9c4d0')),
 el=mk('el','#d9d6cb',1,gender=1,age=.26,muscle=.6,weight=.55,african=1,caucasian=0,skin='middleage_african_male',hair='short03',hairColor='#15110f',eyebrowColor='#15110f',eyes='brown',**WK('#8fa3bd')),
 bo=mk('bo','#d9d6cb',1,gender=1,age=.52,muscle=.5,weight=.68,skin='old_caucasian_male',hair='short01',hairColor='#a9a49b',eyebrowColor='#8a857c',eyes='grey',**WK('#c9b48a')),
 mi=mk('mi','#c8741c',1,gender=1,age=.14,muscle=.66,weight=.5,skin='young_caucasian_male2',hair='short04',hairColor='#5a3f26',eyebrowColor='#4a3420',eyes='brown',**WK('#a9a294')),
 mb=mk('mb','#b3261c',1,gender=1,age=.12,muscle=.6,weight=.6,african=1,caucasian=0,skin='young_african_male',hair='short03',hairColor='#15110f',eyebrowColor='#15110f',eyes='brown',**WK('#8d8f86')))
def man(n,who,pose,face={}):
    h=PPL[who]; k=h.R0
    with part(n): g=O[n]=h.build(n,pose,face); hat(h,g,h.hatc,h.lamp)
    EY[n]=V3(h.Rw[PP.BI['Head']]@((k['L']+k['R'])/2-h.J[PP.BI['Head']])+h.T[PP.BI['Head']])
BR=dict(browInnerUpLeft=.8,browInnerUpRight=.8); WI=lambda w:dict(eyeWideLeft=w,eyeWideRight=w); SHOCK=dict(BR,**WI(.9),jawOpen=.30); FEAR=dict(BR,**WI(.55),mouthFrown=.3,jawOpen=.06); STRAIN=dict(browDownLeft=.8,browDownRight=.8,mouthPress=.5,eyeSquintLeft=.5,eyeSquintRight=.5,mouthFrown=.3); SHOUT=dict(browInnerUpLeft=.5,browInnerUpRight=.5,**WI(.5),jawOpen=.62); JOY=dict(mouthSmile=.9,jawOpen=.30,browOuterUpLeft=.4,browOuterUpRight=.4); PUZ=dict(browDownLeft=.5,browInnerUpRight=.7,browOuterUpRight=.7,mouthPress=.3)
def run(a,lean=14,arms=1.):
    f=lambda k,bend:((.0,-1,.75*k+.15),(.0,-1,.55*k-.25-bend)); l,l2=f(a,0 if a>0 else .9); r,r2=f(-a,0 if a<0 else .9)
    return dict(aim=dict(LeftUpLeg=(.03,*l[1:]),LeftLeg=(.01,*l2[1:]),RightUpLeg=(-.03,*r[1:]),RightLeg=(-.01,*r2[1:]),LeftArm=(.25,-1,-.8*a*arms),LeftForeArm=(-.1,-.15,1),RightArm=(-.25,-1,.8*a*arms),RightForeArm=(.1,-.15,1)),curl=dict(Left=.7,Right=.7),turn={'Spine':((1,0,0),lean),'Neck':((1,0,0),-lean*.5)})
LB=dict(LeftUpLeg=(.22,-1,.35),LeftLeg=(.08,-1,-.25),RightUpLeg=(-.20,-1,-.15),RightLeg=(-.1,-1,-.35))
def pull(l,z,**k): return dict(aim=LB,root=(0,-.07,0),hand=dict(Left=((.10,1.17,z),(.8,-.5,-.3)),Right=((-.16,1.17,z),(-.8,-.5,-.3))),curl=dict(Left=.95,Right=.95),turn={'Spine':((1,0,0),-l),'Neck':((1,0,0),l*.7)},**k)
man('dr_pull0','dr',pull(6,.46),STRAIN); man('dr_pull1','dr',pull(16,.40),dict(STRAIN,jawOpen=.12)); man('rn_pull0','rn',pull(6,.46),STRAIN); man('rn_pull1','rn',pull(16,.40),dict(STRAIN,jawOpen=.15))
man('dr_look','dr',dict(ST,gaze=(0,-12),turn={'Neck':((1,0,0),10),'Head':((1,0,0),8)}),PUZ); man('dr_shock','dr',dict(ST,gaze=(6,6),turn={'Head':((0,1,0),8)}),SHOCK)
OUT=dict(aim=dict(ST['aim'],LeftArm=(.9,-.35,.25),LeftForeArm=(.6,.35,.5),RightArm=(-.9,-.25,.3),RightForeArm=(-.6,.45,.5)),curl=dict(Left=.1,Right=.1)); man('dr_bal','dr',dict(OUT,turn={'Spine':((0,0,1),8)}),SHOCK); man('rn_bal','rn',dict(OUT,turn={'Spine':((0,0,1),-10)}),SHOUT)
SIT=dict(LeftUpLeg=(.18,-.12,1),LeftLeg=(.04,-1,.15),RightUpLeg=(-.18,-.12,1),RightLeg=(-.04,-1,.15))
man('dr_sit','dr',dict(aim=SIT,root=(0,-.62,0),hand=dict(Left=((.45,.50,.25),(.9,-.3,-.3)),Right=((-.30,.48,-.38),(-.8,-.3,-.6))),curl=dict(Left=.7,Right=.8),turn={'Spine':((1,0,0),14),'Neck':((1,0,0),-8)}),dict(FEAR,browDownLeft=.3,browDownRight=.3))
man('rn_sit','rn',dict(aim=SIT,root=(0,-.62,0),hand=dict(Left=((.55,.42,.15),(.9,-.3,-.3)),Right=((-.55,.42,.15),(-.9,-.3,-.3))),curl=dict(Left=.8,Right=.8),turn={'Spine':((1,0,0),16),'Spine1':((0,1,0),30),'Neck':((0,1,0),35),'Head':((0,1,0),30)}),SHOCK)
HEADH=dict(aim=dict(ST['aim']),hand=dict(Left=((.15,1.74,.02),(.9,-.2,.1)),Right=((-.15,1.74,.02),(-.9,-.2,.1))),curl=dict(Left=.25,Right=.25)); man('dr_head','dr',dict(HEADH,gaze=(0,2)),SHOCK); man('rn_head','rn',dict(ST,gaze=(0,2)),dict(SHOCK,jawOpen=.2)); man('rn_point','rn',dict(aim=dict(ST['aim'],RightArm=(-.2,.05,1),RightForeArm=(-.1,.1,1)),curl=dict(Left=.3,Right=.6)),SHOUT); man('dr_puz','dr',dict(ST,gaze=(-8,0),turn={'Head':((0,0,1),7)}),PUZ); man('rn_puz','rn',dict(ST,gaze=(0,2)),FEAR)
man('dr_jaw','dr',dict(ST,gaze=(0,10)),dict(SHOCK,jawOpen=.75)); man('dr_laugh','dr',dict(HEADH,gaze=(0,4)),dict(JOY,**WI(.5))); man('rn_laugh','rn',dict(aim=dict(ST['aim'],RightArm=(-.2,.15,1),RightForeArm=(-.1,.2,1)),curl=dict(Left=.3,Right=.5)),JOY)
WKT=dict(aim=dict(ST['aim']),hand=dict(Right=((-.30,1.30,.42),(-.8,-.6,0)),Left=((.12,1.12,.38),(.8,-.6,0))),curl=dict(Left=.6,Right=.7)); man('el_listen','el',dict(ST,gaze=(-22,0),turn={'Head':((0,1,0),-12)}),dict(browDownLeft=.35,browInnerUpRight=.5)); man('el_shock','el',dict(ST,gaze=(0,-3)),SHOCK); man('el_back','el',dict(ST,turn={'Spine':((1,0,0),-5)},aim=dict(ST['aim'],LeftArm=(.55,-1,.15),RightArm=(-.5,-1,.2))),SHOCK)
man('el_shout','el',dict(aim=dict(ST['aim']),hand=dict(Right=((-.34,1.86,.22),(-.9,-.3,0))),curl=dict(Left=.3,Right=.15),turn={'Spine':((1,0,0),6),'Neck':((1,0,0),-8)}),SHOUT)
for i,a in enumerate((1,-1)): man(f'mi_run{i}','mi',run(a),FEAR); man(f'mb_run{i}','mb',run(-a),SHOUT); man(f'el_run{i}','el',run(a,18),SHOUT); man(f'bo_run{i}','bo',run(-a),FEAR)
for w,f in(('mi',FEAR),('mb',FEAR),('bo',dict(FEAR,jawOpen=.15)),('el',FEAR)): man(w+'_wait',w,dict(aim=dict(ST['aim'],LeftArm=(.02,-1,.1),RightArm=(-.02,-1,.1)),curl=ST['curl'],gaze=(0,-8 if w!='bo' else 10)),f)
man('mi_work','mi',dict(WKT,turn={'Neck':((1,0,0),8)}),{}); man('mb_work','mb',dict(WKT),dict(mouthSmile=.4)); man('mi_dazz','mi',dict(ST,gaze=(0,3)),SHOCK); man('mb_dazz','mb',dict(aim=dict(ST['aim']),hand=dict(Left=((.16,1.66,.28),(.9,-.3,0))),curl=dict(Left=.1,Right=.3)),FEAR)
DRV=dict(aim=SIT,root=(0,-.50,0),hand=dict(Left=((.15,.66,.44),(.8,-.5,-.3)),Right=((-.15,.66,.44),(-.8,-.5,-.3))),curl=dict(Left=.9,Right=.9)); man('bo_drive','bo',dict(DRV,turn={'Spine':((1,0,0),8)}),dict(STRAIN,jawOpen=.1)); man('mi_ride','mi',dict(aim=SIT,root=(0,-.50,0),hand=dict(Left=((.25,.95,.45),(.8,-.5,-.3)),Right=((-.2,.95,.45),(-.8,-.5,-.3))),curl=dict(Left=.9,Right=.9)),SHOUT)
UP=dict(aim=dict(ST['aim'],LeftArm=(.45,1,.1),LeftForeArm=(.05,1,.1),RightArm=(-.45,1,.1),RightForeArm=(-.05,1,.1)),curl=dict(Left=.9,Right=.9),turn={'Neck':((1,0,0),-6)}); man('el_up','el',UP,JOY); man('mi_up','mi',dict(UP,aim=dict(UP['aim'],LeftArm=(.5,-1,.1),LeftForeArm=(.3,-.6,.6))),JOY); man('mb_up','mb',dict(UP,turn={'Spine':((0,0,1),6)}),JOY); man('bo_joy','bo',HEADH,JOY); man('el_laugh','el',dict(ST,gaze=(4,2)),JOY)
# a lost hard hat with the lamp still burning
_h=PPL['mi']; _h.solve(ST); _g=group('hh')
with part('helm'): _g2=group('lost'); _n0=set(bpy.data.objects); hat(_h,_g2,'#c8741c',1)
O['lost']=_g2; LOSTC=V3((0,_h.R0['L'][1]+.07,_h.R0['L'][2]-.08))
for m in bpy.data.materials:
    if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
    I=m.node_tree.nodes['Principled BSDF'].inputs
    if m.name.startswith('short'): I['Roughness'].default_value=.75; I['Specular IOR Level'].default_value=.2
    if m.name.startswith('skin'): I['Roughness'].default_value=.50; I['Specular IOR Level'].default_value=.45; I['Subsurface Weight'].default_value=.20; I['Subsurface Radius'].default_value=(.012,.005,.003)
    if 'worksuit' in m.name: I['Sheen Weight'].default_value=.15; I['Roughness'].default_value=.92
