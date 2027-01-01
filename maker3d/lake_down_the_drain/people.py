"""Realistic people from CC0 MakeHuman data (humans/): shape, skin, hair, clothes, pose, face. Pure numpy + bpy.
h=Human(gender=1,age=.1,skin='young_caucasian_male',hair='short02',clothes=['male_casualsuit04','shoes01'])
h.build('name', pose=..., face={'mouthSmile':.6}, scale=1.3) -> empty with meshes, feet at z=0, facing the camera (-y)"""
import gzip,json,struct,os,math,numpy as np,bpy
from kit import hx,R as RNG
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"humans"); M=json.load(open(D+'/manifest.json')); N=M['vertexCount']
def glb(f):
    b=gzip.open(f'{D}/{f}').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=28+n; T={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}; Z=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
    def rd(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype('<'+T[a['componentType']]); k=Z[a['type']]; st=v.get('byteStride') or k*t.itemsize; s=o+v.get('byteOffset',0)+a.get('byteOffset',0)
        x=np.lib.stride_tricks.as_strided(np.frombuffer(b,'u1',offset=s,count=st*(a['count']-1)+k*t.itemsize),(a['count'],k*t.itemsize),(st,1)).copy().view(t)
        return x.astype(float)/np.iinfo(t).max if a.get('normalized') else x
    p=j['meshes'][0]['primitives'][0]; r={k:rd(v) for k,v in p['attributes'].items()}; r['tri']=rd(p['indices']).reshape(-1,3).astype(int); return r
_b=np.frombuffer(gzip.open(D+'/shapes.bin.gz').read(),'u1').astype(np.int64); S=M['shapes']
def u16(at,n,sg):
    v=np.cumsum(_b[at:at+n]|(_b[at+n:at+2*n]<<8))&0xffff; return np.where(v>32767,v-65536,v) if sg else v
def u8(at,n): v=np.cumsum(_b[at:at+n])&0xff; return np.where(v>127,v-256,v)
BASE=np.stack([S['baseMin'][k]+u16(S['baseOffset']+k*N*2,N,False)*S['baseScale'][k] for k in range(3)],1); MO={m['name']:m for m in S['morphs']}
def morph(P,name,w):
    m=MO.get(name)
    if m is None or abs(w)<1e-4: return
    n=m['count']; i=u16(m['offset'],n,False); a=m['offset']+2*n; q=1 if m['bits']==8 else 2
    P[i]+=np.stack([(u8(a+k*n,n) if q==1 else u16(a+k*2*n,n,True)) for k in range(3)],1)*m['scale']*w
BODY=glb('body.glb.gz'); BN=[b['name'].replace('mixamorig:','') for b in M['bones']]; BI={n:i for i,n in enumerate(BN)}; PAR=[b['parent'] for b in M['bones']]
EX={v:k for k,v in M['expressions'].items()}
def rot(ax,a):
    x,y,z=np.array(ax,float)/np.linalg.norm(ax); c,s=math.cos(a),math.sin(a); C=1-c; return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); s=np.linalg.norm(v); return np.eye(3) if s<1e-7 else rot(v,math.atan2(s,a@b))
_mt={}
def material(kind,name,tex,nrm=None,tint='#ffffff',rough=.6,alpha=False):
    k=(kind,tex,tint)
    if k in _mt: return _mt[k]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; L=nt.links.new; I['Roughness'].default_value=rough
    def img(f,data=False): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f if f.startswith('/') else f'{D}/{f}',check_existing=True); t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; return t
    t=img(tex); c=t.outputs[0]
    if tint!='#ffffff': x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(c,x.inputs[6]); x.inputs[7].default_value=hx(tint); c=x.outputs[2]
    L(c,I['Base Color'])
    if alpha: L(t.outputs[1],I['Alpha'])
    if nrm: n=img(nrm,True); q=nt.nodes.new('ShaderNodeNormalMap'); L(n.outputs[0],q.inputs['Color']); L(q.outputs[0],I['Normal'])
    if kind=='skin':
        I['Subsurface Weight'].default_value=.12; I['Subsurface Radius'].default_value=(.02,.008,.004); I['Specular IOR Level'].default_value=.4
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420; n.inputs['Detail'].default_value=3; u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.12; u.inputs['Distance'].default_value=.002; g=nt.nodes.new('ShaderNodeTexCoord'); L(g.outputs['Object'],n.inputs['Vector']); L(n.outputs[0],u.inputs['Height']); L(u.outputs[0],I['Normal'])
    if kind=='eyes': I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03
    _mt[k]=m; return m
class Human:
    def __init__(s,gender=1,age=.1,muscle=.55,weight=.5,height=.5,proportions=.6,cupSize=.5,firmness=.6,african=0,asian=0,caucasian=1,detail={},skin='young_caucasian_male',skinTint='#ffffff',eyes='brown',eyebrows='eyebrow001',eyebrowColor='#2c1a10',eyelashes='eyelashes01',hair='short02',hairColor='#3a2417',clothes=('male_casualsuit04','shoes01'),colors={}):
        s.o=dict(skin=skin,skinTint=skinTint,eyes=eyes); g=gender; W={'macro/sexF':max(0,1-2*g),'macro/sexM':max(0,2*g-1)}
        def sp(v,k): u,a=('Up',2*v-1) if v>=.5 else ('Down',1-2*v); W[f'macro/{k}{u}F']=a*(1-g); W[f'macro/{k}{u}M']=a*g
        for v,k in((muscle,'muscle'),(weight,'weight'),(.5+(height-.5)*.36,'height'),(proportions,'proportions'),(cupSize,'cup'),(firmness,'firm')): sp(v,k)
        y=18+72*age; k,t=('ageYoung',(25-y)/7) if y<25 else ('ageOld',(y-25)/65); W[f'macro/{k}F']=t*(1-g); W[f'macro/{k}M']=t*g; rs=african+asian+caucasian
        for r,v in(('african',african),('asian',asian),('caucasian',caucasian)): W[f'macro/{r}F']=v/rs*(1-g); W[f'macro/{r}M']=v/rs*g
        P=BASE.copy(); [morph(P,k,v) for k,v in W.items()]; [morph(P,k,v) for k,v in detail.items()]; P[:,1]-=P[M['groundVerts'],1].mean(); s.P=P
        s.J=np.array([P[b['head']].mean(0) for b in M['bones']]); s.E=np.array([P[b['tail']].mean(0) for b in M['bones']]); s.px=[]
        want=[('eyes','high-poly',None),('teeth','teeth_base',None),('tongue','tongue01',None)]+([('eyebrows',eyebrows,eyebrowColor)] if eyebrows else [])+([('eyelashes',eyelashes,None)] if eyelashes else [])+([('hair',hair,hairColor)] if hair else [])+[('clothes',c,colors.get(c)) for c in clothes]
        hid=np.zeros(N,bool)
        for kind,i,tint in want:
            m=next(p for p in M['proxies'] if p['kind']==kind and p['id']==i); s.px.append((kind,m,tint,glb(m['file'])))
            for a,b in m.get('deleteVerts') or []: hid[a:b+1]=True
        mh=BODY['_MH'].astype(int).ravel(); T=BODY['tri']; s.bt=T[~hid[mh[T]].any(1)]; s.mh=mh
        wj=np.zeros((N,len(BN))); np.put_along_axis; 
        for q in range(4): wj[mh,BODY['JOINTS_0'].astype(int)[:,q]]=np.maximum(wj[mh,BODY['JOINTS_0'].astype(int)[:,q]],BODY['WEIGHTS_0'][:,q])
        s.wb=wj/np.maximum(wj.sum(1,keepdims=True),1e-6)
    # pose: dict of  bone:(axis,degrees)  turns (x = to the person's left, y = up, z = forward) applied in body space,
    # 'aim': {bone: direction}, 'hand': {'Left'|'Right': (target xyz in metres, elbow direction)}, 'foot': same for feet (knee direction), 'curl': {'Left':0..1,'Right':0..1}, 'root': (x,y,z) shift
    def solve(s,pose):
        n=len(BN); Rw=[None]*n; T=[None]*n; A=pose.get('aim',{}); turn=pose.get('turn',{}); rt=np.array(pose.get('root',(0,0,0)),float); fix={}
        def place(i):
            p=PAR[i]; T[i]=(s.J[i]+rt) if p<0 else T[p]+Rw[p]@(s.J[i]-s.J[p])
        def tw(i): return rot(turn[BN[i]][0],math.radians(turn[BN[i]][1])) if BN[i] in turn else np.eye(3)
        curl=pose.get('curl',{})
        for i in range(n):
            pass
        order=[]; ch={i:[j for j in range(n) if PAR[j]==i] for i in range(-1,n)}; st=list(ch[-1])
        while st: i=st.pop(0); order.append(i); st=ch[i]+st
        for i in order:
            nm=BN[i]; place(i); pr=np.eye(3) if PAR[i]<0 else Rw[PAR[i]]
            for sd in('Left','Right'):
                for key,a,b,c in(('hand','Arm','ForeArm','Hand'),('foot','UpLeg','Leg','Foot')):
                    if nm==sd+a and sd in pose.get(key,{}):
                        tg,pole=pose[key][sd]; tg=np.array(tg,float); pole=np.array(pole,float); u=np.linalg.norm(s.J[BI[sd+b]]-s.J[i]); v=np.linalg.norm(s.J[BI[sd+c]]-s.J[BI[sd+b]]); d=tg-T[i]; l=min(np.linalg.norm(d),(u+v)*.999); d=d/np.linalg.norm(d); l=max(l,abs(u-v)*1.05); ca=(u*u+l*l-v*v)/(2*u*l); pp=pole-d*(pole@d); pp/=np.linalg.norm(pp); e=T[i]+d*u*ca+pp*u*math.sqrt(max(0,1-ca*ca)); fix[sd+a]=e-T[i]; fix[sd+b]=T[i]+d*l-e
            if nm in fix or nm in A: r=s.E[i]-s.J[i]; q=next((j for j in ch[i] if BN[j].endswith(('ForeArm','Hand','Leg','Foot'))),None); r=s.J[q]-s.J[i] if q is not None else r; Rw[i]=tw(i)@between(pr@r,np.array(fix.get(nm,A.get(nm)),float))@pr
            else: Rw[i]=tw(i)@pr
            for sd in('Left','Right'):
                if nm.startswith(sd+'Hand') and nm!=sd+'Hand' and sd in curl:
                    sg=-1 if sd=='Left' else 1; w=s.J[BI[sd+'HandIndex1']]-s.J[BI[sd+'HandPinky1']]; hd=s.J[BI[sd+'HandMiddle1']]-s.J[BI[sd+'Hand']]
                    if 'Thumb' in nm: Rw[i]=Rw[i]@(rot(hd,-sg*curl[sd]*math.radians(50)) if nm.endswith('1') else rot(w+.0*hd,sg*curl[sd]*math.radians(22)))
                    else: Rw[i]=Rw[i]@rot(w,sg*curl[sd]*math.radians(72))
        s.Rw=np.array(Rw); s.T=np.array(T); return s.Rw,s.T
    def joint(s,n): return s.T[BI[n]]
    def skin(s,V,W): 
        o=np.zeros_like(V)
        for i in np.nonzero(W.max(0)>1e-4)[0]: o+=W[:,i:i+1]*((V-s.J[i])@s.Rw[i].T+s.T[i])
        return o
    def build(s,name,pose={},face={},scale=1.):
        g=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(g); s.solve(pose); P0=s.P; P=P0.copy()
        for k,v in face.items():
            hit=[u for u,a in M['expressions'].items() if a==k or u==k]
            for u in hit: morph(P,'expr/'+u,v)
        def add(nm,V,tri,uv,vi,mt):
            V=np.stack([V[:,0],-V[:,2],V[:,1]],1); F=vi[tri]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]; tr=tri[ok]; used,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3); me=bpy.data.meshes.new(nm); me.vertices.add(len(used)); me.vertices.foreach_set('co',V[used].astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4')); 
            try: me.polygons.foreach_set('loop_total',np.full(len(F),3,'i4'))
            except Exception: pass
            l=me.uv_layers.new(name='uv'); q=uv[tr.ravel()].copy(); q[:,1]=1-q[:,1]; l.data.foreach_set('uv',q.astype('f4').ravel()); me.update(); me.validate(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mt); ob=bpy.data.objects.new(nm,me); ob.parent=g; bpy.context.scene.collection.objects.link(ob); return ob
        add(name+'_body',s.skin(P,s.wb),s.bt,BODY['TEXCOORD_0'],s.mh,material('skin','skin',s.o['skin'] if s.o['skin'].startswith('/') else f"skins/{s.o['skin']}_2k.webp",tint=s.o['skinTint'],rough=.48))
        for kind,m,tint,d in s.px:
            r=d['_REFS'].astype(int); w=d['_REFW']; sc=[abs(P0[a,k]-P0[b,k])/z for k,(a,b,z) in enumerate(m['scale'])]; V=(P[r]*w[...,None]).sum(1)+d['_OFFS']*sc
            if kind=='eyes' and 'gaze' in pose:
                for q in(V[:,0]>0,V[:,0]<=0): c=(V[q].max(0)+V[q].min(0))/2; V[q]=(V[q]-c)@(rot((0,1,0),math.radians(pose['gaze'][0]))@rot((1,0,0),-math.radians(pose['gaze'][1]))).T+c
            if kind=='hair' and getattr(s,'cut',None): d=dict(d,tri=d['tri'][(V[d['tri']][:,:,1]<s.cut).all(1)])      # hair under a hat
            Wt=np.zeros((len(V),len(BN))); np.add.at(Wt,(np.arange(len(V))[:,None],d['_JOINTS'].astype(int)),d['_WEIGHTS']); Wt/=Wt.sum(1,keepdims=True)
            key=np.round(np.concatenate([r,w*1e4,d['_OFFS']*1e5],1)); _,first,vi=np.unique(key,axis=0,return_index=True,return_inverse=True); vi=first[vi.ravel()]
            tx=f"eyes/{s.o['eyes']}.webp" if kind=='eyes' else m['texture']; al=kind in('hair','eyebrows','eyelashes','eyes'); ro={'eyes':.12,'hair':.45,'teeth':.25}.get(kind,.8)
            tn=tint or (m.get('color') if m.get('tintable') else None) or '#ffffff'
            add(f'{name}_{kind}',s.skin(V,Wt),d['tri'],d['TEXCOORD_0'],vi,material(kind,m['id'],tx,m.get('normalTexture'),tn,ro,al))
        g.scale=(scale,)*3; return g
SMILE=dict(mouthSmile=.7,browOuterUpLeft=.2,browOuterUpRight=.2,eyeSquintLeft=.25,eyeSquintRight=.25)
STAND=dict(aim=dict(LeftArm=(.16,-1,.02),LeftForeArm=(.08,-1,.18),RightArm=(-.16,-1,.02),RightForeArm=(-.08,-1,.18)),curl=dict(Left=.35,Right=.35))
LEGS=dict(LeftUpLeg=(.05,-1,.0),LeftLeg=(.02,-1,-.03),RightUpLeg=(-.05,-1,.0),RightLeg=(-.02,-1,-.03))
STAND['aim'].update(LEGS)
def grip(a,b): return dict(Left=(b,(.7,-.7,-.2)),Right=(a,(-.7,-.6,-.4)))
