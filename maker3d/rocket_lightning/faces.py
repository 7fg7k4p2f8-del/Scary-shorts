"""Face landmarks and skin painting (from thirteen_wax_figures/scene.py), plus stubble and tired eyes."""
import numpy as np,cv2,people as PP; from mathutils import Vector
def V3(q): return Vector((q[0],-q[2],q[1]))
XP='expr/'+next(u for u,a in PP.M['expressions'].items() if a=='mouthPucker')
def marks(h):
    P=h.P; e=next(x for x in h.px if x[0]=='eyes'); r=e[3]['_REFS'].astype(int); w=e[3]['_REFW']; sc=[abs(P[a,k]-P[b,k])/z for k,(a,b,z) in enumerate(e[1]['scale'])]; V=(P[r]*w[...,None]).sum(1)+e[3]['_OFFS']*sc
    L_,R_=[(V[q].max(0)+V[q].min(0))/2 for q in(V[:,0]>0,V[:,0]<=0)]; m=PP.MO[XP]; n=m['count']; i=PP.u16(m['offset'],n,False); D=np.zeros_like(P); PP.morph(D,XP,1.); q=np.linalg.norm(D,axis=1); q=np.where(q>.6*q.max())[0]; M_=P[q].mean(0); M_[2]=P[q,2].max(); M_[0]=0
    c=P[(abs(P[:,0])<.012)&(P[:,1]>M_[1]+.012)&(P[:,1]<L_[1])]; N_=c[c[:,2].argmax()].copy(); N_[0]=0; top=P[:,1].max(); return dict(L=L_,R=R_,M=M_,N=N_,top=top)
def raster(h):       # texture-space map of body positions for the head
    f=f'{PP.D}/skins/{h.o["skin"]}_2k.webp'; im=cv2.imread(f); Hh,Ww=im.shape[:2]; T=PP.BODY['tri']; uv=PP.BODY['TEXCOORD_0']; P=h.P[h.mh]; y0=h.J[PP.BI['Head']][1]-.03; T=T[(P[T][:,:,1]>y0).all(1)&(P[T][:,:,2]>h.J[PP.BI['Head']][2]-.02).all(1)]; pos=np.full((Hh,Ww,3),np.nan,np.float32)
    for t in T:
        a=uv[t]*(Ww,Hh); x0,y0_=np.floor(a.min(0)).astype(int)-1; x1,y1=np.ceil(a.max(0)).astype(int)+2
        if x1-x0>400 or y1-y0_>400: continue
        X,Y=np.meshgrid(np.arange(max(0,x0),min(Ww,x1))+.5,np.arange(max(0,y0_),min(Hh,y1))+.5); d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9: continue
        u=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d; v=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d; w=1-u-v; k=(u>-.06)&(v>-.06)&(w>-.06); q=u[...,None]*P[t[0]]+v[...,None]*P[t[1]]+w[...,None]*P[t[2]]; r=pos[max(0,y0_):min(Hh,y1),max(0,x0):min(Ww,x1)]; r[k]=q[k]
    return im.astype(np.float32),pos
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def real_face(h,name,out='/tmp/r4',beard=1.):      # stubble made of single hairs, uneven skin tone, tired eyes
    im,pos=raster(h); m=marks(h); ok=np.isfinite(pos[...,0]); p=np.nan_to_num(pos,nan=9.); x,y,z=p[...,0],p[...,1],p[...,2]; g=np.random.default_rng(2); H,W=x.shape
    ey=(m['L'][1]+m['R'][1])/2; ex=abs(m['L'][0]); my=m['M'][1]
    lip=np.hypot(x/.027,(y-my)/.0095); jaw=sst(ey-.028,ey-.050,y)*sst(.018,.034,abs(x)+.5*np.clip(my+.02-y,0,1)+.02*(y<my-.012)); mus=(1-sst(.7,1.1,np.hypot(x/.034,(y-my-.015)/.011)))
    b=np.clip(np.maximum(jaw,mus),0,1)*sst(1.,1.35,lip)*sst(my-.085,my-.055,y)*ok*beard
    dots=cv2.GaussianBlur((g.random((H,W))>.72).astype(np.float32),(0,0),.8); dots=np.clip(dots*2.2-.2,0,1); a=(b*(.14+.40*dots))[...,None]; o=im*(1-a)+np.float32((30,36,46))*a
    n=cv2.GaussianBlur(g.normal(size=(H,W)).astype(np.float32),(0,0),14); n/=n.std(); o*=(1+.025*n*ok)[...,None]
    n=cv2.GaussianBlur(g.normal(size=(H,W)).astype(np.float32),(0,0),1.6); n/=n.std(); o*=(1+.030*n*ok)[...,None]
    def mix(a,c): q=(np.clip(a,0,1)*ok)[...,None]; o[:]=o*(1-q)+np.float32(c)*q
    for s in(-1,1): mix(.30*np.exp(-(((x-s*ex)/.017)**2+((y-(ey-.017))/.007)**2)),(70,56,98)); mix(.14*np.exp(-(((x-s*(ex+.010))/.018)**2+((y-(ey-.038))/.014)**2)),(78,74,190))
    mix(.20*np.exp(-((x/.014)**2+((y-m['N'][1])/.014)**2)),(80,76,190))
    f=f'{out}/skin_{name}.png'; cv2.imwrite(f,np.clip(o,0,255)); h.o['skin']=f
def sleepwear(out='/tmp/r4'):      # plain heather T-shirt and dark jogging trousers in the texture of male_casualsuit06
    g=np.random.default_rng(3); n=cv2.GaussianBlur(g.normal(size=(1024,1024)).astype(np.float32),(0,0),.55); n/=n.std(); a=np.zeros((1024,1024,3),np.float32); a[:440]=(150,146,140); a[440:]=(62,56,54); a*=(1+.035*n)[...,None]
    f=out+'/tee.png'; cv2.imwrite(f,np.clip(a,0,255)); return f
