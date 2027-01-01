# people: Tommy 1956 (brown jacket) and 1958 (grey suit), friend, doubter with hat, policeman, owner, judge, bus driver, motorist, barman
C3=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); H_=PP.Human; ST=PP.STAND; EY={}
def attach(h,g,bone):
    b=PP.BI[bone]; R3=C3@h.Rw[b]@C3.T; t=V3(h.T[b])-Matrix(R3.tolist())@V3(h.J[b]); q=group('att'); q.parent=g; q.matrix_local=Matrix.Translation(t)@Matrix(R3.tolist()).to_4x4(); return q
def retex(h,cid,name,tint,keep_blue=False,lim=75,gain=1.,blue=1.35):      # same cut, other cloth: dark parts get a new colour
    for i,(k,m,t,d) in enumerate(h.px):
        if k=='clothes' and m['id']==cid:
            im=cv2.imread(f"{PP.D}/{m['texture']}",cv2.IMREAD_UNCHANGED).astype(np.float32); a=im[...,3:] if im.shape[2]==4 else None; c=im[...,:3]; l=c.mean(2); ok=l>3; bl=(c[...,0]>c[...,2]+14) if keep_blue else np.zeros(l.shape,bool); w=np.clip((lim-l)/18,0,1)*(~bl) if lim<255 else 1.*(~bl); md=np.median(l[ok&(w>.5)]) if (ok&(w>.5)).any() else 30
            n=np.clip((.45+.55*l/max(md,1)),.35,1.7)[...,None]*np.float32(tint[::-1]); o=c*(1-w[...,None])+n*w[...,None]; o[bl]*=blue; o=np.clip(o*gain,0,255); f=f'{TMP}/tx_{name}.png'; cv2.imwrite(f,o if a is None else np.dstack([o,a])); h.px[i]=(k,dict(m,texture=f),t,d)
def cap(h,g,col):      # policeman's or driver's cap: flat crown, band, shiny peak, badge
    m=mat('cap'+col,col,.85,bump=.2,scale=80); q=attach(h,g,'Head'); k=h.R0; y0=k['L'][1]+.050; P=h.P[h.P[:,1]>y0]; zc=(P[:,2].max()+P[:,2].min())/2; rz=(P[:,2].max()-P[:,2].min())/2+.016; rx=abs(P[:,0]).max()+.014; n=40; th=np.linspace(0,2*pi,n,endpoint=False); top=k['top']-y0+.012
    rings=[(1.,0),(1.0,.042),(1.24,.075),(1.28,.088),(1.16,top*.74),(.7,top*.97),(.02,top+.002)]; V=[V3((rx*e*math.cos(b),y0+h_+.022*math.sin(b)*(h_>.05),zc+rz*e*math.sin(b))) for e,h_ in rings for b in th]; new('cap',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rings)-1) for j in range(n)],m,True,q)
    t2=np.linspace(.18*pi,.82*pi,20); V=[V3((rx*e*math.cos(b),y0+d,zc+rz*e*math.sin(b)+x*math.sin(b)**2)) for e,d,x in((.99,.010,0),(1.10,-.012,.050),(1.10,-.018,.050),(.99,.002,0)) for b in t2]; new('peak',V,[(i*20+j,i*20+j+1,((i+1)%4)*20+j+1,((i+1)%4)*20+j) for i in range(4) for j in range(19)],mat('peakm','#08090b',.15,coat=1),True,q)
    ball(*V3((0,y0+.062,zc+rz*1.17)),.021,brass,(1,.35,1.15),q,n=14)
def mk(key,**k):
    h=H_(**k); h.R0=marks(h); real_face(h,key,TMP); h.capc=None; return h
ESU='male_elegantsuit01'; T_=dict(gender=1,age=.12,muscle=.72,weight=.60,height=.62,skin='young_caucasian_male',hair='short04',hairColor='#d9b56c',eyebrows='eyebrow010',eyebrowColor='#8a6a3c',eyes='grey')
PPL=dict(
 t5=mk('t5',clothes=['male_casualsuit05','shoes02'],**T_), t8=mk('t8',clothes=[ESU,'shoes02'],**T_),
 fr=mk('fr',gender=1,age=.16,muscle=.5,weight=.45,african=1,caucasian=0,skin='young_african_male',hair='short03',hairColor='#15110f',eyebrowColor='#15110f',clothes=['male_casualsuit01','shoes02']),
 db=mk('db',gender=1,age=.38,muscle=.4,weight=.78,skin='middleage_caucasian_male',hair='short01',hairColor='#3a2a20',eyebrowColor='#2a1c14',eyes='brown',clothes=['toigo_male_suit_3','shoes02','fedora01'],colors={}),
 co=mk('co',gender=1,age=.40,muscle=.6,weight=.66,skin='middleage_caucasian_male',hair='short01',hairColor='#5a4a3c',eyebrowColor='#4a3a2c',eyes='brown',clothes=[ESU,'shoes02']),
 ow=mk('ow',gender=1,age=.56,muscle=.45,weight=.6,skin='old_caucasian_male',hair='short01',hairColor='#b5b0a6',eyebrowColor='#8a857c',eyes='grey',clothes=['male_worksuit01','shoes02'],colors={'male_worksuit01':'#c9b48a'}),
 ju=mk('ju',gender=1,age=.62,muscle=.4,weight=.62,skin='old_caucasian_male',hair='short02',hairColor='#c9c6be',eyebrowColor='#a5a098',eyes='brown',clothes=['jalabiya01','shoes02'],colors={'jalabiya01':'#2a2a2e'}),
 bd=mk('bd',gender=1,age=.20,muscle=.5,weight=.5,african=1,caucasian=0,skin='middleage_african_male',hair='short03',hairColor='#15110f',eyebrowColor='#15110f',eyes='brown',clothes=[ESU,'shoes02']),
 mo=mk('mo',gender=1,age=.22,muscle=.6,weight=.55,skin='young_caucasian_male2',hair='short01',hairColor='#2c1e16',eyebrowColor='#20150f',eyes='brown',clothes=['male_casualsuit03','shoes02']),
 ba=mk('ba',gender=1,age=.44,muscle=.5,weight=.7,asian=.0,skin='old_caucasian_male',hair='short01',hairColor='#4a3a30',eyebrowColor='#3a2a20',eyes='brown',clothes=['male_casualsuit01','shoes02']))
retex(PPL['t5'],'male_casualsuit05','t5',(112,70,40),True); retex(PPL['t8'],ESU,'t8',(112,114,118)); retex(PPL['co'],ESU,'co',(26,34,58)); retex(PPL['bd'],ESU,'bd',(96,88,70)); retex(PPL['fr'],'male_casualsuit01','fr',(64,92,84),lim=256); retex(PPL['ba'],'male_casualsuit01','ba',(188,184,174),lim=256); retex(PPL['db'],'toigo_male_suit_3','db',(92,70,50))
for k_,c in(('co','#1a2238'),('bd','#5a5344')): PPL[k_].capc=c; PPL[k_].cut=PPL[k_].R0['L'][1]+.054
PPL['db'].cut=PPL['db'].R0['L'][1]+.062
def man(n,who,pose,face={},par=None,loc=None):
    h=PPL[who]; k=h.R0
    with part(n):
        g=O[n]=h.build(n,pose,face)
        if h.capc: cap(h,g,h.capc)
    if par: g.parent=O[par]; g.location=loc
    EY[n]=V3(h.Rw[PP.BI['Head']]@((k['L']+k['R'])/2-h.J[PP.BI['Head']])+h.T[PP.BI['Head']])+(Vector(loc) if loc else Vector((0,0,0)))
BR=dict(browInnerUpLeft=.8,browInnerUpRight=.8); WI=lambda w:dict(eyeWideLeft=w,eyeWideRight=w); SHOCK=dict(BR,**WI(.9),jawOpen=.34); FEAR=dict(BR,**WI(.55),mouthFrown=.3,jawOpen=.06); STRAIN=dict(browDownLeft=.8,browDownRight=.8,mouthPress=.5,eyeSquintLeft=.5,eyeSquintRight=.5,mouthFrown=.2); SHOUT=dict(browInnerUpLeft=.5,browInnerUpRight=.5,**WI(.5),jawOpen=.62); JOY=dict(mouthSmile=.9,jawOpen=.28,browOuterUpLeft=.4,browOuterUpRight=.4); DRUNK=dict(mouthSmile=.75,jawOpen=.12,eyeBlinkLeft=.42,eyeBlinkRight=.34,browOuterUpLeft=.7,browInnerUpRight=.3); SMUG=dict(mouthSmile=.7,browOuterUpLeft=.6,browDownRight=.4,eyeBlinkLeft=.2,eyeBlinkRight=.25); STERN=dict(browDownLeft=.8,browDownRight=.8,mouthFrown=.5,mouthPress=.3); INNO=dict(BR,mouthSmile=.5,eyeWideLeft=.3,eyeWideRight=.3)
SIT=dict(LeftUpLeg=(.14,-.05,1),LeftLeg=(.04,-.6,1),RightUpLeg=(-.14,-.05,1),RightLeg=(-.04,-.6,1))
# --- in the plane: hands on the control wheel
PL=(.0,.30,.70)
def fly(n,who,face,par,lean=6,hd=(0,0),gz=(0,0),k=0): man(n,who,dict(aim=SIT,root=(0,-.70,0),hand=dict(Left=((.13,.60,.50),(.8,-.5,-.3)),Right=((-.13,.60,.50),(-.8,-.5,-.3))),curl=dict(Left=.9,Right=.9),turn={'Spine':((1,0,0),lean),'Neck':((1,0,0),hd[1]),'Head':((0,1,0),hd[0])},gaze=gz),face,par,PL)
fly('p_drunk','t5',DRUNK,'plane',5,(8,2),(4,0)); fly('p_laugh','t5',JOY,'plane',8,(-6,-4),(0,0)); fly('p_shock','t5',SHOCK,'plane',10,(0,0),(0,-6)); fly('p_puz','t5',dict(browDownLeft=.6,browInnerUpRight=.7,browOuterUpRight=.7,mouthPress=.3),'plane',12,(26,10),(14,-14)); fly('p_strain','t5',dict(STRAIN,jawOpen=.08),'plane',12,(0,0),(0,-4)); fly('p8','t8',DRUNK,'plane2',6,(0,0),(0,0))
for p in('plane','plane2'):
    with part(p): tube([(.17*math.cos(a),-.20,1.30+.11*math.sin(a)) for a in np.linspace(-pi*1.15,pi*.15,16)],.012,dark,O[p],8); rod((0,-.72,1.30),(0,-.20,1.22),.014,steel,O[p],n=8)
SETS['wheelc']=[]
# --- bar: people sit at the bar (bar top 1.08, stool .76) facing the viewer behind the bar, or stand
BS=dict(LeftUpLeg=(.16,-.25,1),LeftLeg=(.04,-1,-.1),RightUpLeg=(-.16,-.25,1),RightLeg=(-.04,-1,-.1))
def bar(n,who,face,L,R_,hd=(0,0),gz=(0,0),lean=6,cl=(.5,.5)): man(n,who,dict(aim=BS,root=(0,-.12,0),hand=dict(Left=(L,(.9,-.4,-.3)),Right=(R_,(-.9,-.4,-.3))),curl=dict(Left=cl[0],Right=cl[1]),turn={'Spine':((1,0,0),lean),'Neck':((0,1,0),-hd[0]*.5),'Head':((0,1,0),-hd[0]*.5),'Spine1':((1,0,0),hd[1])},gaze=(-gz[0],gz[1])),face)
bar('b_toast','t5',JOY,(.22,1.17,.36),(-.20,1.52,.44),(-22,0),(-8,0),cl=(.5,.75)); bar('b_bet','t5',SMUG,(.24,1.17,.36),(-.38,1.30,.34),(-38,0),(-14,0),cl=(.5,.6)); bar('b_bet2','t5',DRUNK,(.24,1.17,.36),(-.38,1.30,.34),(-30,0),(0,0),cl=(.5,.6))
bar('f_bet','fr',JOY,(.34,1.30,.30),(-.24,1.17,.36),(38,0),(14,0),cl=(.6,.5)); bar('f_laugh','fr',dict(JOY,jawOpen=.5),(.20,1.17,.36),(-.24,1.17,.36),(34,0),(10,0))
bar('t_tell','t8',dict(JOY,jawOpen=.35,**WI(.4)),(.30,1.50,.42),(-.30,1.62,.38),(-26,0),(-8,0),cl=(.05,.05)); bar('t_tell2','t8',dict(SMUG,jawOpen=.15),(.26,1.34,.44),(-.38,1.48,.36),(-26,0),(-8,0),cl=(.05,.05)); bar('t_hurt','t8',dict(browDownLeft=.7,browDownRight=.7,mouthPress=.4,mouthFrown=.25),(.22,1.17,.36),(-.22,1.17,.36),(-22,0),(-10,0)); bar('t_idea','t8',SMUG,(.22,1.17,.36),(-.22,1.17,.36),(0,0),(0,0))
bar('d_doubt','db',dict(browOuterUpLeft=.9,browDownRight=.7,mouthPress=.5,mouthFrown=.3,eyeBlinkLeft=.15,eyeBlinkRight=.3),(.22,1.17,.36),(-.22,1.17,.36),(28,0),(10,0)); bar('d_doubt2','db',dict(browOuterUpLeft=.9,browDownRight=.7,mouthPress=.5,eyeBlinkRight=.2),(.22,1.17,.36),(-.22,1.17,.36),(12,0),(4,0)); bar('d_laugh','db',dict(JOY,jawOpen=.55,eyeSquintLeft=.6,eyeSquintRight=.6,eyeBlinkLeft=.4,eyeBlinkRight=.4),(.30,1.42,.42),(-.22,1.17,.36),(16,0),(0,0),lean=-3,cl=(.15,.5))
def glassin(n,pts,side='RightHand'):      # a beer glass standing upright in the closed hand
    h=PPL['t5']; h.solve(dict(aim=BS,root=(0,-.12,0),hand=dict(Left=(pts[0],(.9,-.4,-.3)),Right=(pts[1],(-.9,-.4,-.3))),turn={'Spine':((1,0,0),6),'Neck':((0,1,0),-11),'Head':((0,1,0),-11),'Spine1':((1,0,0),0)}))
    a=V3(h.T[PP.BI[side+'Middle1']]); b=V3(h.T[PP.BI[side]]); p=a+(a-b)*.25+Vector((.035,0,-.07))
    with part(n): cyl(p,p+Vector((0,0,.13)),.033,beer,O[n],24,.040); cyl(p+Vector((0,0,.13)),p+Vector((0,0,.155)),.040,foam,O[n],24,.041)
glassin('b_toast',((.22,1.17,.36),(-.20,1.52,.44)))
man('ba_wipe','ba',dict(aim=ST['aim'],hand=dict(Left=((.10,1.20,.30),(.9,-.3,0)),Right=((-.10,1.24,.30),(-.9,-.3,0))),curl=dict(Left=.7,Right=.7),turn={'Neck':((1,0,0),10)}),{}); 
# --- airfield
def walk_(a,lean=12,arms=.6):
    f=lambda k,b:((0,-1,.5*k),(0,-1,.35*k-.2-b)); l,l2=f(a,0 if a>0 else .6); r,r2=f(-a,0 if a<0 else .6)
    return dict(aim=dict(LeftUpLeg=(.05,*l[1:]),LeftLeg=(.02,*l2[1:]),RightUpLeg=(-.05,*r[1:]),RightLeg=(-.02,*r2[1:]),LeftArm=(.2,-1,-.4*a*arms),LeftForeArm=(0,-.5,1),RightArm=(-.2,-1,.4*a*arms),RightForeArm=(0,-.5,1)),root=(0,-.05,0),curl=dict(Left=.5,Right=.5),turn={'Spine':((1,0,0),lean),'Neck':((1,0,0),-lean*.5),'Head':((0,1,0),30*a)})
for i,a in enumerate((1,.2,-1,-.2)): man(f't_sn{i}','t5',walk_(a),DRUNK)
man('t_shh','t5',dict(ST,turn={'Spine':((1,0,0),8),'Spine1':((0,1,0),-10),'Head':((0,1,0),-14)},gaze=(16,0)),dict(SMUG,eyeWideLeft=.2))
# --- street: after the landing
man('t_proud','t5',dict(aim=dict(ST['aim'],LeftArm=(.75,.45,.1),LeftForeArm=(.5,1,.1),RightArm=(-.75,.45,.1),RightForeArm=(-.5,1,.1)),curl=dict(Left=.1,Right=.1)),JOY); man('t_shrug','t5',dict(aim=dict(ST['aim'],LeftArm=(.45,-1,.25),LeftForeArm=(.8,.15,.7),RightArm=(-.45,-1,.25),RightForeArm=(-.8,.15,.7)),curl=dict(Left=.05,Right=.05),turn={'Head':((0,0,1),8)}),INNO); man('t_pay','t5',dict(aim=ST['aim'],hand=dict(Right=((-.18,1.28,.48),(-.8,-.6,0))),curl=dict(Left=.35,Right=.55),turn={'Head':((0,0,1),-6)}),SMUG); man('t_inno','t5',dict(ST,turn={'Head':((0,0,1),9)},gaze=(0,3)),INNO)
with part('t_pay'):
    h=PPL['t5']; h.solve(dict(aim=ST['aim'],hand=dict(Right=((-.18,1.28,.48),(-.8,-.6,0))))); a=V3(h.T[PP.BI['RightHandMiddle1']]); d=(a-V3(h.T[PP.BI['RightHand']])).normalized(); q=group('nt',a+d*.045+Vector((.01,0,.035))); q.parent=O['t_pay']
    for i in range(4): B(-.07,.07,-.001+.004*i,.0005+.004*i,-.0,.062,mat('note','#9db08a',.8,'#6f8566',40,.1),0,q,rot=(0,.16*i-.25,0))
man('c_jaw','co',dict(ST,gaze=(0,4)),dict(SHOCK,jawOpen=.6)); man('c_head','co',dict(aim=ST['aim'],hand=dict(Left=((.14,1.78,.06),(.9,-.2,.1)),Right=((-.14,1.78,.06),(-.9,-.2,.1))),curl=dict(Left=.2,Right=.2)),SHOCK); man('c_stern','co',dict(aim=ST['aim'],hand=dict(Left=((.16,1.05,.14),(.9,-.2,-.3)),Right=((-.16,1.05,.14),(-.9,-.2,-.3))),curl=dict(Left=.6,Right=.6)),STERN)
man('o_wave','ow',dict(aim=dict(ST['aim'],LeftArm=(.35,-1,.3),LeftForeArm=(.55,.35,.9),RightArm=(-.35,-1,.3),RightForeArm=(-.55,.35,.9)),curl=dict(Left=.05,Right=.05),turn={'Head':((0,0,1),-5)}),dict(mouthSmile=.5,browOuterUpLeft=.6,browOuterUpRight=.6,eyeBlinkLeft=.2,eyeBlinkRight=.2))
SITC=dict(LeftUpLeg=(.14,0,1),LeftLeg=(.03,-.12,1),RightUpLeg=(-.14,0,1),RightLeg=(-.03,-.12,1)); man('m_drive','mo',dict(aim=SITC,root=(0,-.40,0),hand=dict(Left=((.16,1.00,.46),(.8,-.5,-.3)),Right=((-.16,1.00,.46),(-.8,-.5,-.3))),curl=dict(Left=.9,Right=.9),turn={'Neck':((1,0,0),-8)},gaze=(0,16)),dict(SHOCK,jawOpen=.6),'mcar',(.32,.42,-.06)); man('m_duck','mo',dict(aim=SITC,root=(0,-.50,0),hand=dict(Left=((.16,.82,.46),(.8,-.5,-.3)),Right=((-.16,.82,.46),(-.8,-.5,-.3))),curl=dict(Left=.9,Right=.9),turn={'Spine':((1,0,0),24)}),SHOCK,'mcar',(.32,.42,-.06))
with part('mcar'): tube([(.32+.19*math.cos(a),-.06+.09*math.sin(a),.93+.15*math.sin(a)) for a in np.linspace(0,2*pi,19)],.014,dark,O['mcar'],8)
JP=lambda l:dict(aim=dict(LeftUpLeg=(.25,-.7,.8),LeftLeg=(.05,-1,-.3),RightUpLeg=(-.2,-1,-.35),RightLeg=(-.05,-.8,-.8),LeftArm=(.9,.35,.3),LeftForeArm=(.5,.8,.4),RightArm=(-.9,.2,.3),RightForeArm=(-.5,.8,.4)),curl=dict(Left=.1,Right=.1),turn={'Spine':((1,0,0),l),'Neck':((1,0,0),-l*.6)}); man('b_jump','bd',JP(14),SHOUT); man('b_run','bd',dict(walk_(1,16,1.2)),SHOUT); man('b_crouch','bd',dict(aim=dict(ST['aim'],LeftUpLeg=(.2,-.6,.8),LeftLeg=(.05,-1,-.5),RightUpLeg=(-.2,-.9,.3),RightLeg=(-.05,-.7,-.8)),root=(0,-.22,0),hand=dict(Left=((.16,1.50,.10),(.9,-.2,.2)),Right=((-.16,1.50,.10),(-.9,-.2,.2))),curl=dict(Left=.1,Right=.1),turn={'Spine':((1,0,0),10)}),SHOCK)
def run(a,lean=14):
    f=lambda k,bend:((.0,-1,.75*k+.15),(.0,-1,.55*k-.25-bend)); l,l2=f(a,0 if a>0 else .9); r,r2=f(-a,0 if a<0 else .9)
    return dict(aim=dict(LeftUpLeg=(.03,*l[1:]),LeftLeg=(.01,*l2[1:]),RightUpLeg=(-.03,*r[1:]),RightLeg=(-.01,*r2[1:]),LeftArm=(.25,-1,-.8*a),LeftForeArm=(-.1,-.15,1),RightArm=(-.25,-1,.8*a),RightForeArm=(.1,-.15,1)),curl=dict(Left=.7,Right=.7),turn={'Spine':((1,0,0),lean),'Neck':((1,0,0),-lean*.5)})
for i,a in enumerate((1,.3,-1,-.3)): man(f't_run{i}','t8',run(a),DRUNK)
man('t_look','t8',dict(run(1),turn={'Spine':((1,0,0),6),'Spine1':((0,1,0),14),'Head':((0,1,0),16)}),dict(DRUNK,eyeBlinkLeft=.1,eyeBlinkRight=.1,jawOpen=.2))
# --- court and cell
GA=lambda z:dict(aim=ST['aim'],hand=dict(Right=((-.26,z,.44),(-.9,-.3,0)),Left=((.25,1.34,.42),(.8,-.5,0))),curl=dict(Left=.5,Right=.9),turn={'Spine':((1,0,0),8),'Neck':((1,0,0),4)}); man('j_up','ju',GA(1.78),dict(STERN,jawOpen=.25)); man('j_dn','ju',GA(1.46),dict(STERN,jawOpen=.12))
for n in('j_up','j_dn'):
    with part(n): h=PPL['ju']; h.solve(GA(1.78 if n=='j_up' else 1.46)); p=V3(h.T[PP.BI['RightHandMiddle1']])+Vector((.01,-.03,0)); d=Vector((.10,-.30,.14 if n=='j_up' else -.02)); rod(p-d*.3,p+d*.55,.011,oakh,O[n],n=10); e=p+d*.55; cyl(e-Vector((0,0,.055)),e+Vector((0,0,.055)),.032,oakh,O[n],20)
man('t_cell','t8',dict(aim=ST['aim'],hand=dict(Left=((.20,1.42,.40),(.9,-.5,-.1)),Right=((-.20,1.42,.40),(-.9,-.5,-.1))),curl=dict(Left=.95,Right=.95),turn={'Head':((0,0,1),5)},gaze=(0,2)),dict(BR,mouthFrown=.45,mouthPress=.2)); man('t_court','t8',dict(ST,turn={'Neck':((1,0,0),10)},gaze=(0,10)),dict(BR,mouthFrown=.3))
# --- 1958, doorway of the bar
man('d_shock','db',dict(aim=ST['aim'],hand=dict(Left=((.17,1.72,.06),(.9,-.2,.1)),Right=((-.17,1.72,.06),(-.9,-.2,.1))),curl=dict(Left=.15,Right=.15),gaze=(0,3)),dict(SHOCK,jawOpen=.75)); man('t_tada','t8',dict(aim=dict(ST['aim'],LeftArm=(.8,-.3,.2),LeftForeArm=(.8,.4,.2),RightArm=(-.8,-.3,.2),RightForeArm=(-.8,.4,.2)),curl=dict(Left=.05,Right=.05)),JOY)
# the hundred dollars: a few plain green notes
with part('notes'): O['notes']=group('notes'); [B(-.078,.078,-.001+.002*i,.0005+.002*i,-.033,.033,mat('note','#9db08a',.8,'#6f8566',40,.1),0,O['notes'],rot=(0,.14*i-.2,0)) for i in range(4)]
for m in bpy.data.materials:
    if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
    I=m.node_tree.nodes['Principled BSDF'].inputs
    if m.name.startswith('short'): I['Roughness'].default_value=.75; I['Specular IOR Level'].default_value=.2
    if m.name.startswith('skin'): I['Roughness'].default_value=.50; I['Specular IOR Level'].default_value=.45; I['Subsurface Weight'].default_value=.20; I['Subsurface Radius'].default_value=(.012,.005,.003)
    if 'suit' in m.name: I['Sheen Weight'].default_value=.15; I['Roughness'].default_value=.92
