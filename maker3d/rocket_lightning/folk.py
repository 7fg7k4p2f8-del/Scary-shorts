# people: three astronauts (commander, command pilot, the one who remembers) and Mission Control (young engineer, boss, colleagues)
C3=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); ST=PP.STAND; EY={}; HAND_={}
def attach(h,g,bone):
    b=PP.BI[bone]; R3=C3@h.Rw[b]@C3.T; t=V3(h.T[b])-Matrix(R3.tolist())@V3(h.J[b]); q=group('att'); q.parent=g; q.matrix_local=Matrix.Translation(t)@Matrix(R3.tolist()).to_4x4(); return q
def suit_tex(n,top):
    a=cv2.imread(f'{PP.D}/textures/clothes-male_casualsuit01.webp')[...,:3].astype('f4'); H_,W_=a.shape[:2]; g=np.random.default_rng(3); l=a.mean(2); y,x=np.mgrid[0:H_,0:W_]/H_; je=(x>.34)&(x<.715); l=np.where(je,l/np.median(l[je]),l/np.median(l[~je])); z=cv2.GaussianBlur(g.normal(size=(H_,W_)).astype('f4'),(0,0),.7); z/=z.std(); q=cv2.GaussianBlur(g.normal(size=(H_,W_)).astype('f4'),(0,0),22); q/=q.std()
    o=np.float32(top[::-1])*np.clip(.62+.38*l,.5,1.25)[...,None]*(1+.03*z+.05*q)[...,None]; f=f'{TMP}/{n}.png'; cv2.imwrite(f,np.clip(o,0,255)); return f
def shirt_tex(n,top):      # plain shirt in the cut of male_casualsuit03
    a=cv2.imread(f"{PP.D}/textures/clothes-male_casualsuit03.webp",cv2.IMREAD_UNCHANGED).astype('f4'); c=a[...,:3]; bl=c[...,0]>c[...,2]+14; bl=cv2.morphologyEx(bl.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)))>0; g=np.random.default_rng(3); l=cv2.GaussianBlur(c.mean(2),(0,0),14); H_,W_=l.shape; z=cv2.GaussianBlur(g.normal(size=(H_,W_)).astype('f4'),(0,0),.7); z/=z.std(); o=np.where(bl[...,None],c*.35,np.float32(top[::-1])*(1+.025*z)[...,None]); f=f'{TMP}/{n}.png'; cv2.imwrite(f,np.dstack([np.clip(o,0,255),a[...,3:]]) if a.shape[2]==4 else np.clip(o,0,255)); return f
def mk(key,cl,tex,**k):
    h=PP.Human(clothes=[cl,'shoes02'],gender=1,**k); h.px=[(a,dict(b),c,d) for a,b,c,d in h.px]; [b.__setitem__('texture',tex) for a,b,c,d in h.px if a=='clothes' and b['id']==cl]; h.R0=marks(h); real_face(h,key,TMP,dict(en=.15,bo=.5,c1=.5,c2=.3).get(key,.55)); h.key=key; return h
SU=suit_tex('su',(226,223,214)); S3,S1='male_casualsuit03','male_casualsuit01'
CO_=dict(age=.24,muscle=.6,weight=.46,skin='young_caucasian_male2',hair='short01',hairColor='#a98a5c',eyebrows='eyebrow001',eyebrowColor='#5e472c',eyes='brownlight')
BE_=dict(age=.26,muscle=.6,weight=.5,skin='middleage_caucasian_male',hair='short02',hairColor='#2a1d14',eyebrows='eyebrow004',eyebrowColor='#2a1c12',eyes='brown')
GO_=dict(age=.28,muscle=.68,weight=.58,skin='young_caucasian_male',hair='short02',hairColor='#3a2a1c',eyebrows='eyebrow001',eyebrowColor='#2f2116',eyes='brown')
PPL=dict(co=mk('co',S1,SU,**CO_),be=mk('be',S1,SU,**BE_),go=mk('go',S1,SU,**GO_),
 en=mk('en',S3,shirt_tex('sh1',(222,222,216)),age=.07,muscle=.42,weight=.40,skin='young_caucasian_male',hair='short02',hairColor='#35210f',eyebrows='eyebrow001',eyebrowColor='#4a2f1c',eyes='brown'),
 bo=mk('bo',S3,shirt_tex('sh2',(196,208,216)),age=.36,muscle=.66,weight=.70,skin='middleage_caucasian_male',hair='short04',hairColor='#7d6242',eyebrows='eyebrow001',eyebrowColor='#5a452c',eyes='brownlight'),
 c1=mk('c1',S3,shirt_tex('sh3',(216,208,186)),age=.44,muscle=.4,weight=.74,skin='old_caucasian_male',hair='short01',hairColor='#8d8880',eyebrowColor='#6a655c',eyes='brown'),
 c2=mk('c2',S3,shirt_tex('sh1',(222,222,216)),age=.18,muscle=.5,weight=.5,african=1,caucasian=0,skin='young_african_male',hair='short03',hairColor='#14100e',eyebrowColor='#14100e',eyes='brown'))
glove=mat('glove','#c9c6bb',.75,'#a9a69c',18,.2); cuff=mat('cuff','#2c3f8f',.35,metal=.4); cuffr=mat('cuffr','#a8281e',.35,metal=.4); capw=mat('capw','#e2ded3',.9); capb=mat('capb','#3a2a20',.9); goldv=mat('goldv','#b87a1e',.06,metal=1)
def capmat():
    m=mat('capm','#e2ded3',.9); nt=m.node_tree; L=nt.links.new; t=nt.nodes.new('ShaderNodeTexCoord'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); L(t.outputs['Object'],x.inputs[0]); a=nt.nodes.new('ShaderNodeMath'); a.operation='ABSOLUTE'; L(x.outputs[0],a.inputs[0]); c=nt.nodes.new('ShaderNodeMath'); c.operation='GREATER_THAN'; c.inputs[1].default_value=.044; L(a.outputs[0],c.inputs[0]); k=nt.nodes.new('ShaderNodeMix'); k.data_type='RGBA'; k.inputs[6].default_value=hx('#e2ded3'); k.inputs[7].default_value=hx('#3a2a20'); L(c.outputs[0],k.inputs[0]); L(k.outputs[2],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
CAPM=capmat()
def snoopy(h,g):      # soft headset cap with two microphones
    q=attach(h,g,'Head'); k=h.R0; P=h.P[h.P[:,1]>k['L'][1]-.05]; zc=(P[:,2].max()+P[:,2].min())/2-.004; c=(0,k['L'][1]+.006,zc); rx=abs(P[:,0]).max()+.006; rz=(P[:,2].max()-P[:,2].min())/2+.006; ry=k['top']-c[1]+.014; n=56; m_=30; V=[]
    for i in range(m_+1):
        for j in range(n): b=2*pi*j/n; cut=math.radians(63-29*max(0,math.sin(b))**1.5+8*max(0,-math.sin(b))); a=cut+(pi-cut)*i/m_; V.append(V3((rx*math.sin(a)*math.cos(b),c[1]+ry*math.sin(a)*math.sin(b)*(1 if math.sin(b)>0 else 1.04),c[2]+rz*math.cos(a))))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m_) for j in range(n)]; o=new('snp',V,F,CAPM,True,q); md=o.modifiers.new('t','SOLIDIFY'); md.thickness=.006
    for sd in(-1,1): tube([V3((sd*(rx+.004),k['M'][1]+.03,zc+.01)),V3((sd*(rx-.002),k['M'][1]-.01,zc+.06)),V3((sd*.030,k['M'][1]-.022,k['M'][2]+.022))],.0042,dark,q,n=8); ball(*V3((sd*.026,k['M'][1]-.021,k['M'][2]+.022)),.0085,dark,par=q,n=10)
def bubble(h,g,moon=False,glass=True):
    q=attach(h,g,'Head') ; k=h.R0; P=h.P[h.P[:,1]>k['L'][1]-.02]; zc=(P[:,2].max()+P[:,2].min())/2; c=V3((0,k['L'][1]-.008,zc+.012)); glass and ball(c.x,c.y,c.z,.168,goldv if moon else visor,(1,1.05,1.1),q,n=48)
    if moon: o=ball(c.x,c.y+.02,c.z+.008,.176,white,(1.02,1.05,1.12),q,n=40); me=o.data; import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.y<-.06 and abs(v.co.z)<.12],context='VERTS'); b.to_mesh(me); b.free()
    q2=attach(h,g,'Spine2'); j=h.J[PP.BI['Neck']]; cc=V3((0,j[1]-.035,j[2]+.018)); lathez([(.15,-.05),(.158,-.02),(.150,.0)],[capw],q2,40).location=cc; lathez([(.151,0),(.163,.004),(.163,.022),(.150,.028)],[cuffr],q2,48).location=cc
    y1=h.J[PP.BI['Spine2']][1]-.02
    for i,sd in enumerate((-1,1,-1,1)):
        x=sd*.075; yy=y1-.075*(i//2); zf=h.P[(abs(h.P[:,0]-x)<.025)&(abs(h.P[:,1]-yy)<.02)][:,2].max()+.032; p=V3((x,yy,zf)); rod(p,p+Vector((0,-.014,0)),.022,(cuff,cuffr)[sd>0],q2,n=20); rod(p+Vector((0,-.018,0)),p+Vector((0,-.026,0)),.013,steel,q2,n=18)
    if moon: b=V3((0,y1,h.P[(abs(h.P[:,1]-y1)<.05)&(abs(h.P[:,0])<.12)][:,2].min()-.16)); B(b.x-.25,b.x+.25,b.y-.12,b.y+.13,b.z-.42,b.z+.28,white,.05,q2,4)
def gloves(n,h,g):
    hand=[i for i,b in enumerate(PP.BN) if 'Hand' in b]; J=h.T; JB=np.stack([J[:,0],-J[:,2],J[:,1]],1)
    for o in list(g.children):
        if o.name.startswith(n+'_body'):
            o.data.materials.append(glove); me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); hh=np.isin(np.argmin(np.linalg.norm(co[:,None]-JB[None],axis=2),1),hand); me.polygons.foreach_set('material_index',[int(hh[p.vertices[0]]) for p in me.polygons]); nv=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',nv); co[hh]+=nv.reshape(-1,3)[hh]*.004; me.vertices.foreach_set('co',co.ravel()); me.update()
        if o.name.startswith(n+'_clothes'): q=o.modifiers.new('d','DISPLACE'); q.strength=.016; q.mid_level=0
    for sd in('Left','Right'): a=V3(h.joint(sd+'Hand')); b=V3(h.joint(sd+'ForeArm')); d=(b-a).normalized(); rod(a-d*.005,a+d*.05,.038,glove,g,n=24); rod(a+d*.03,a+d*.10,.052,glove,g,r2=.058,n=28); rod(a+d*.065,a+d*.085,.061,cuff if h.key!='co' else cuffr,g,n=32)
tiem=[mat('tie0','#1c2230',.7,'#161b27',30,.1),mat('tie1','#6b1f1c',.7,'#571815',30,.1),mat('tie2','#3c4a34',.7),mat('tie3','#4a3626',.7)]; frm=mat('frm','#0d0d0f',.25,coat=.6); lens=glassmat('lens',.04)
def office(h,g):      # tie, headset, glasses, badge
    q2=attach(h,g,'Spine2'); y0=h.J[PP.BI['Neck']][1]-.010; ys=np.linspace(y0+.012,y0-.40,14); P=h.P; zf=[P[(abs(P[:,0])<.022)&(abs(P[:,1]-y)<.016)][:,2].max()+.017 for y in ys]; zf=np.maximum.accumulate(np.convolve(np.r_[zf[0],zf,zf[-1]],np.ones(3)/3,'valid')); w=np.r_[.020,.014,np.linspace(.018,.036,12)]; V=[V3((sx*a,y,z+.006*(sx==0))) for y,z,a in zip(ys,zf,w) for sx in(-1,0,1)]; o=new('tie',V,[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(13) for j in range(2)],tiem[dict(en=0,bo=1,c1=2,c2=3)[h.key]],True,q2); o.modifiers.new('t','SOLIDIFY').thickness=.005
    q=attach(h,g,'Head'); k=h.R0; Hd=P[P[:,1]>k['L'][1]-.03]; rx=abs(Hd[abs(Hd[:,1]-k['L'][1])<.02][:,0]).max()+.006; zc=(Hd[:,2].max()+Hd[:,2].min())/2+.0; yc=k['L'][1]; top=k['top']+.012
    tube([V3((rx*math.cos(a),yc+(top-yc)*math.sin(a),zc)) for a in np.linspace(0,pi,17)],.0042,frm,q,n=8)
    for sd in(-1,1): p=V3((sd*(rx+.002),yc-.008,zc+.0)); rod(p,p+Vector((sd*.008,0,0)),.018,frm,q,n=20)
    tube([V3((rx+.012,yc-.02,zc+.01)),V3((rx+.0,k['M'][1]-.0,zc+.07)),V3((.030,k['M'][1]-.016,k['M'][2]+.022))],.0028,frm,q,n=8); ball(*V3((.026,k['M'][1]-.016,k['M'][2]+.022)),.0075,frm,par=q,n=10)
    if h.key in('en','c1'):
        for e,sd in((k['L'],1),(k['R'],-1)):
            z=e[2]+.022; R_=[(.0275*np.sign(math.cos(a))*abs(math.cos(a))**.7,.0195*np.sign(math.sin(a))*abs(math.sin(a))**.7) for a in np.linspace(0,2*pi,29)]; tube([V3((e[0]+x,e[1]-.001+y,z-.10*abs(e[0]+x-0)**1.5)) for x,y in R_],.0026,frm,q,n=8); tube([V3((e[0]+sd*.028,e[1]+.008,z-.004)),V3((sd*(rx+.001),e[1]+.006,zc+.01))],.0025,frm,q,n=8)
        tube([V3((k['R'][0]+.026,k['L'][1]+.004,k['L'][2]+.022)),V3((0,k['L'][1]+.009,k['L'][2]+.027)),V3((k['L'][0]-.026,k['L'][1]+.004,k['L'][2]+.022))],.0026,frm,q,n=8)
def man(n,who,pose,face={},kind='mc'):
    h=PPL[who]; k=h.R0; keep=h.px
    if kind in('suit','bare','moon'): h.px=[p for p in h.px if p[0]!='hair']
    with part(n):
        g=O[n]=h.build(n,pose,face)
        if kind=='mc': office(h,g)
        else: gloves(n,h,g); snoopy(h,g)
        if kind!='mc': bubble(h,g,kind=='moon',kind!='bare')
    h.px=keep; EY[n]=V3(h.Rw[PP.BI['Head']]@((k['L']+k['R'])/2-h.J[PP.BI['Head']])+h.T[PP.BI['Head']]); HAND_[n]={sd:V3(h.T[PP.BI[sd+'HandIndex3']]) for sd in('Left','Right')}
BR=lambda w:dict(browInnerUpLeft=w,browInnerUpRight=w); BD=lambda w:dict(browDownLeft=w,browDownRight=w); WI=lambda w:dict(eyeWideLeft=w,eyeWideRight=w)
SHOCK=dict(BR(.8),**WI(.9),jawOpen=.30); FEAR=dict(BR(.8),**WI(.5),mouthFrown=.3,jawOpen=.05); STRAIN=dict(BD(.8),mouthPress=.5,mouthFrown=.2); SHOUT=dict(BD(.45),**WI(.5),jawOpen=.55); JOY=dict(mouthSmile=.9,jawOpen=.26,browOuterUpLeft=.4,browOuterUpRight=.4); PUZ=dict(browDownLeft=.45,browOuterUpRight=1.,browInnerUpRight=.7,mouthFrown=.15,jawOpen=.16,eyeWideRight=.5); GUILT=dict(BR(.7),mouthPress=.55,mouthFrown=.35); IDEA=dict(browOuterUpLeft=.8,browOuterUpRight=.8,**WI(.7),jawOpen=.10)
LG=dict(LeftUpLeg=(.14,-.12,1),LeftLeg=(.03,-1,.15),RightUpLeg=(-.14,-.12,1),RightLeg=(-.03,-1,.15))
def sit(n,who,face,L=(.22,1.0,.34),R_=(-.22,1.0,.34),hd=(0,0),gz=(0,0),lean=4,cl=(.45,.45),kind='mc',root=-.22,roll=0): man(n,who,dict(aim=LG,root=(0,root,0),hand=dict(Left=(L,(.8,-.6,-.3)),Right=(R_,(-.8,-.6,-.3))),curl=dict(Left=cl[0],Right=cl[1]),turn={'Spine':((1,0,0),lean),'Spine1':((0,0,1),roll),'Neck':((0,1,0),hd[0]*.5),'Head':((0,1,0),hd[0]*.5),'Spine2':((1,0,0),hd[1])},gaze=gz),face,kind)
A_=dict(kind='suit',root=-.16,L=(.24,1.02,.30),R_=(-.24,1.02,.30),cl=(.6,.6))
def ast(n,who,face,**k): sit(n,who,face,**dict(A_,**k))
# astronauts in the cockpit
ast('co_sh','co',SHOCK,hd=(4,-3),lean=0); ast('go_sh','go',SHOCK,hd=(-10,-2),gz=(6,0),lean=0); ast('be_sh','be',FEAR,hd=(-12,0),gz=(-6,4),lean=0)
ast('co_al','co',SHOUT,hd=(0,4),gz=(4,-6),lean=6,R_=(-.22,1.12,.42),cl=(.5,.3)); ast('go_al','go',STRAIN,hd=(8,4),gz=(0,-4),lean=8,L=(.20,1.28,.48),cl=(.2,.5)); ast('be_al','be',FEAR,hd=(-8,4),gz=(-8,-2),lean=4)
ast('co_pz','co',PUZ,hd=(-8,0),gz=(-4,6),lean=2); ast('be_id','be',IDEA,hd=(4,0),gz=(6,2),lean=2); ast('be_rc','be',dict(STRAIN,jawOpen=.05),hd=(0,4),gz=(0,-4),lean=8,R_=(-.04,1.36,.55),cl=(.5,.25)); ast('be_jo','be',JOY,hd=(-4,0),lean=0); ast('co_jo','co',JOY,hd=(6,-2),lean=0); ast('go_jo','go',JOY,hd=(-4,-2),lean=0)
ast('co_up','co',dict(BR(.5),**WI(.5),mouthSmile=.25,jawOpen=.12),hd=(-10,-14),gz=(-6,14),lean=-4,kind='bare'); ast('co_ch','co',dict(JOY,jawOpen=.42,**WI(.25)),hd=(-6,-10),gz=(-4,10),lean=-4,kind='bare')
# Mission Control
sit('en_typ','en',{},lean=8,hd=(0,4),gz=(0,-10)); sit('en_fz','en',dict(IDEA,jawOpen=.06),lean=6,hd=(0,0),gz=(0,-8)); sit('en_rem','en',dict(BR(.3),**WI(.6),jawOpen=.16,browOuterUpLeft=.5,browOuterUpRight=.5),lean=2,hd=(14,-2),gz=(10,8)); sit('en_say','en',dict(SHOUT,jawOpen=.42),lean=10,hd=(26,0),gz=(12,2),L=(.34,1.34,.42),cl=(.1,.5)); sit('en_gu','en',GUILT,lean=6,hd=(8,6),gz=(6,-8)); sit('en_tn','en',dict(GUILT,jawOpen=.03,**WI(.3)),lean=4,hd=(0,-2),gz=(0,8),L=(.04,1.20,.22),R_=(-.04,1.20,.22),cl=(.8,.8)); sit('en_old','en',dict(PUZ,jawOpen=.05),lean=10,hd=(-10,2),gz=(-6,-6),R_=(-.07,1.29,.16),cl=(.5,.6)); sit('en_jo','en',JOY,lean=0,hd=(6,-2),L=(.42,1.78,.16),R_=(-.42,1.78,.16),cl=(1,1))
sit('bo_pz','bo',PUZ,lean=6,hd=(-24,0),gz=(-10,0)); sit('bo_al','bo',dict(SHOUT,jawOpen=.4),lean=10,hd=(10,2),R_=(-.30,1.36,.42),cl=(.5,.1)); sit('bo_gu','bo',dict(GUILT,**BD(.4)),lean=4,hd=(-6,4),gz=(0,-4)); sit('bo_tn','bo',dict(GUILT,**WI(.3)),lean=2,hd=(4,-3),gz=(2,8)); sit('bo_jo','bo',JOY,lean=0,hd=(-8,-2),L=(.40,1.76,.18),R_=(-.24,.98,.34),cl=(1,.5))
sit('c1_al','c1',SHOCK,lean=4,hd=(-8,0),R_=(-.11,1.48,.10),cl=(.5,.2)); sit('c2_al','c2',FEAR,lean=8,hd=(8,2),gz=(0,-8)); sit('c1_tn','c1',GUILT,lean=4,hd=(4,-3),gz=(0,8)); sit('c2_tn','c2',FEAR,lean=4,hd=(-4,-3),gz=(0,8)); sit('c1_jo','c1',JOY,lean=0,L=(.32,1.7,.22),cl=(1,.5)); sit('c2_jo','c2',JOY,lean=-2,L=(.42,1.78,.16),R_=(-.42,1.78,.16),cl=(.1,.1))
# on the Moon
for i,(a,b) in enumerate(((.35,-.25),(.0,.10),(-.25,.35))):
    man(f'mo{i}','be',dict(aim=dict(LeftUpLeg=(.10,-1,a),LeftLeg=(.04,-1,a-.45),RightUpLeg=(-.10,-1,b),RightLeg=(-.04,-1,b-.45),LeftArm=(.55,-.8,.25-.3*a),LeftForeArm=(.15,-.5,.8),RightArm=(-.55,-.8,.25-.3*b),RightForeArm=(-.15,-.5,.8)),curl=dict(Left=.5,Right=.5),turn={'Spine':((1,0,0),8)}),{},'moon')
for m in bpy.data.materials:
    if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
    I=m.node_tree.nodes['Principled BSDF'].inputs
    if m.name.startswith('short'): I['Roughness'].default_value=.75; I['Specular IOR Level'].default_value=.25
    if m.name.startswith('skin'): I['Roughness'].default_value=.50; I['Subsurface Weight'].default_value=.22; I['Subsurface Radius'].default_value=(.012,.005,.003)
    if 'casualsuit' in m.name: I['Roughness'].default_value=.92; I['Sheen Weight'].default_value=.1
