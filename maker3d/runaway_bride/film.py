"""python3 film.py audio | frames [seconds]   (runaway bride). Order: film.py audio, film.py frames, video.py render; test.py for small test pictures."""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
from shots import shot
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='runaway-bride-laundry-cart'; HOOK='10 MINUTES TO "I DO"'
N_,BR,GR=('am_puck',1.22,1),('af_nova',1.2,1.04),('af_sarah',1.02,.88)      # voice, speed, pitch
L=[("My bride just ran away with my best man! Ten minutes before our wedding!",N_,.08),
("So I grabbed a little kid's bike, and chased their van!",N_,.12),
("They stopped behind an old building. And then, the alarm went off!",N_,.12),
("They burst out with a laundry cart! And something inside it, moved!",N_,.12),
("Don't look! Just drive!",BR,.1),
("Guards were coming! So I ripped off the sheet!",N_,.75),
("Grandma?!",('am_puck',1.0,1.05),.22),
("They grounded me, for racing wheelchairs!",GR,.1),("Now move it, boy!",GR,.12),("I'm your flower girl!",GR,1.25)]
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(a=a,T=tl[-1][1],alarm=a(2,.55),cut=a(5,1)+.12)
def audio():
    from kokoro_onnx import Kokoro
    from scipy.signal import butter,sosfilt,fftconvolve
    SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); T=.05; tl=[]; ev=[]
    for s,(vo,sp,pi),p in L:
        a,sr=K.create(s,voice=vo,speed=sp/pi,lang='en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr/pi)),np.arange(len(a)),a); a=flt(a,75,'high'); a=a+.3*flt(a,3200,'high'); a/=np.sqrt((a**2).mean())/.15
        ev.append((T,a)); tl.append((T,T+len(a)/SR,s)); T+=len(a)/SR+p
    N=int(T*SR); m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); x=np.arange(N)/SR
    def add(b,t,a,g=1):
        i=int(t*SR)
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    for t,a in ev: add(m,t,a)
    m=np.tanh(m*1.3)*.8; k=times(tl); a=k['a']; cut=k['cut']; noise=lambda t:rng.normal(size=len(t))
    def boom(f=45,d=1.6): t=tt(d); return np.sin(2*np.pi*(f*t+4*np.exp(-t*6)))*np.exp(-t*3)
    def step(): t=tt(.1); return flt(noise(t),[180,1400],'band')*np.exp(-t*50)
    def bell(f,d=1.6,q=3): t=tt(d); return sum(np.sin(2*np.pi*f*r*t)*w for r,w in((1,1),(2.0,.6),(2.4,.45),(3.0,.25),(5.2,.12)))*np.exp(-t*q)
    def whoosh(d=.5): t=tt(d); return flt(noise(t),[300,3000],'band')*np.sin(np.pi*t/d)**2
    def engine(d): t=tt(d); f=70+45*t/d; ph=2*np.pi*np.cumsum(f)/SR; return (np.tanh(2*(np.sin(ph)+.6*np.sin(2.01*ph)))*.5+.6*flt(noise(t),[250,1700],'band'))*np.sin(np.pi*np.minimum(1,t/d))**.6
    def screech(d=.5): t=tt(d); f=1500-350*t/d+40*np.sin(2*np.pi*31*t); return flt(np.sin(2*np.pi*np.cumsum(f)/SR)+.7*noise(t),[900,3200],'band')*np.sin(np.pi*t/d)**.6
    def slam(): t=tt(.4); return flt(noise(t),[120,2500],'band')*np.exp(-t*22)+1.2*np.sin(2*np.pi*70*t)*np.exp(-t*14)
    def rise(d): t=tt(d); f=180*2**(2*t/d); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(ph*1.5)+.6*flt(noise(t),[800,5000],'band'))*(t/d)**2.4
    def tring(): t=tt(.5); return (np.sin(2*np.pi*2350*t)+.6*np.sin(2*np.pi*3710*t))*np.exp(-t*7)*(.5+.5*np.sign(np.sin(2*np.pi*26*t))*(t<.28))
    # wedding bells crash into the run
    add(fx,0,bell(392,2),.22); add(fx,.02,boom(),.6); [add(fx,.1+i*.17,step(),.55) for i in range(12)]; add(fx,a(0,.47)-.05,whoosh(),.4); add(fx,a(0,.72)-.1,slam(),.6); add(fx,a(0,.72),engine(1.8),.33); add(fx,a(0,.74),screech(.4),.12)
    [add(fx,a(0,.8)+i*.13,bell(1300+170*(i%3),.15,30),.05) for i in range(9)]
    add(fx,a(1,.30),tring(),.16); add(fx,a(1,.62),tring(),.12); add(fx,a(1,.6),engine(1.9),.22); add(fx,a(1)-.15,whoosh(.4),.3)
    add(fx,a(2)-.02,screech(.6),.13); add(fx,a(2,.0)+.45,slam(),.3)
    t=tt(cut-k['alarm']); f=np.where((t*2.6)%1<.5,784,622); al=np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR)); add(fx,k['alarm'],flt(al,[400,3000],'band')*np.minimum(1,t/.02),.12)
    add(fx,a(3)-.06,slam(),1.); t=tt(1.5); add(fx,a(3),flt(noise(t),[80,900],'band')*(.6+.4*np.sin(2*np.pi*13*t))*np.exp(-t*.8),.32); [add(fx,a(3)+i*.16,step(),.5) for i in range(9)]
    for f_ in(.74,.86): add(fx,a(3,f_),whoosh(.25),.45); add(fx,a(3,f_),boom(60,.4),.5)
    add(fx,a(5)-.05,slam(),.8); [add(fx,a(5)+i*.15,step(),.6) for i in range(8)]; add(fx,a(4),rise(a(5,.8)-a(4)),.16); add(fx,a(5,.62),whoosh(.75),.9)
    r=a(6)-.05; add(fx,r,boom(48,1.4),1.); [add(fx,r+i*.0,bell(f,1.2,4),.07) for i,f in enumerate((523,659,784))]
    e=a(9); [add(fx,e-.02+i*.23,bell(f,2,2.4),.13) for i,f in enumerate((784,659,523,784,1046,784,659,1046))]; add(fx,e+.05,whoosh(.6),.45)
    t=tt(T-e); cheer=flt(noise(t),[500,2600],'band')*(.7+.3*np.sin(2*np.pi*5.3*t))*np.minimum(1,t/.3)*np.minimum(1,(T-e-t)/.4); add(fx,e,cheer,.13)
    # music: a running pulse that climbs and speeds up until the cut, then a happy bounce
    q=0; n=0; prog=(110,110,130.8,98,116.5,116.5,138.6,146.8)
    while q<cut-.05:
        u=q/cut; f=prog[(n//8)%8]*(1+.12*u); z=tt(.2); add(mus,q,np.tanh(2*np.sin(2*np.pi*f*z))*np.exp(-z*16),.8); 
        if n%2==0: z=tt(.22); add(mus,q,np.sin(2*np.pi*(54*z+1.6*np.exp(-z*30)))*np.exp(-z*16),2.6)
        if n%4==2: z=tt(.15); add(mus,q,flt(noise(z),[900,6000],'band')*np.exp(-z*30),.9)
        z=tt(.12); add(mus,q,np.sin(2*np.pi*f*(4,6,8,6,9.5,8,6,4.75)[n%8]*z)*np.exp(-z*26),.75+.5*u); z=tt(.03); add(mus,q,flt(noise(z),7000,'high')*np.exp(-z*120),.6); q+=.215-.055*u; n+=1
    q=a(7); n=0; pr=((261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7))
    while q<T-.5:
        c=pr[(n//4)%4]; z=tt(.35); y=sum(np.sin(2*np.pi*g*2*z) for g in c)*np.exp(-z*9) if n%2 else 2*np.sin(np.pi*c[0]*z)*np.exp(-z*7); add(mus,q,y,1.0+.5*(q>e)); 
        if n%2: z=tt(.08); add(mus,q,flt(noise(z),[1500,7000],'band')*np.exp(-z*45),.8)
        q+=.19; n+=1
    gate=np.where((x>cut)&(x<r-.01),0,1.); gate=np.convolve(gate,np.ones(300)/300,'same'); fx*=gate; mus*=gate
    duck=np.zeros(N)
    for p,q,_ in tl: duck[int(max(0,p-.05)*SR):int((q+.02)*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.58*(c[w:]-c[:-w])/w; fx*=duck; mus*=duck
    ir=noise(tt(.7))*np.exp(-tt(.7)*8); ir/=np.sqrt((ir**2).sum()); m=m+fx*.75+.08*fftconvolve(fx+.3*m,ir)[:N]*np.maximum(gate,.3)+.085*mus
    m*=.89/abs(m).max(); m[-9000:]*=np.linspace(1,0,9000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),sum(len(l[0].split()) for l in L),'words'); [print(i,round(p,2),round(q,2),s) for i,(p,q,s) in enumerate(tl)]
def cutlist(k):
    """(start, shot, pictures per second (0 = one still), pictures in the walk cycle, mouth: None or (t0,t1))"""
    a=k['a']; c=k['cut']; p=a(6)-.08
    return [(0,'run',8),(a(0,.47),'gface',0),(a(0,.72),'van',8),(a(1,-.04),'bike',8),(a(1,.62),'chase',8),(a(2,-.04),'park',7),(a(2,.40),'hide',3),(k['alarm']-.03,'alarm',5),(a(3,-.04),'burst',8),(a(3,.66),'lump',6),(a(4,-.05),'bride','m'),(a(5,-.05),'guard',8),(a(5,.42),'grab',0),(a(5,.66),'pull',8),(p,'gx','m'),(a(6,1)+.02,'reveal',0),(a(7,-.02),'oma','m'),(a(7,.55),'omat','m'),(a(8,-.05),'oma','m'),(a(9,-.05),'aisle',8),(k['T'],'',0)]
def st(t,k):
    C=cutlist(k); j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j][:3]; t1=C[j+1][0]; d=t1-t0; u=t-t0; talk=lambda:'c' if not any(p<=t<q for p,q in [(k['a'](i),k['a'](i,1)) for i in((6,) if n=='gx' else (4,) if n=='bride' else (7,8,9))]) else 'abacb'[int(t*8)%5]
    if fps==0: return dict(sh=n,u=0,m='c',i=0)
    if fps=='m': return dict(sh=n,u=0,m='a' if n=='gx' and t<k['a'](6) else talk(),i=0)
    i=int(u*fps); cnt=max(1,int(d*fps)); v=round(min(1,i/cnt),4)
    if n=='hide': return dict(sh=n,u=0,m='1' if t>k['alarm']-.5 and 0 else '0',i=0)
    if n=='alarm': return dict(sh=n,u=0,m=str(1-i%2),i=0)
    if n=='lump': return dict(sh=n,u=0,m='c',i=(0,1,2,1,3,1,2,3)[i%8])
    if n=='pull': return dict(sh=n,u=0,m='c',i=min(3,i)) if i<4 else dict(sh='reveal',u=0,m='c',i=0) if 0 else dict(sh=n,u=0,m='c',i=3)
    if n=='park': return dict(sh=n,u=round(min(1,i/6),3),m='c',i=0)
    if n=='aisle': return dict(sh=n,u=round(min(1,i/11),3),m=talk() if talk()!='c' else 'a',i=0)
    return dict(sh=n,u=v,m='c',i=i%4)
MOV=('van','bike','chase','burst','lump','guard','pull','park','aisle','run')      # moving shots: smaller pictures
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl); k['T']=T; return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(d['sh'],d['u'],d['m'],d['i'])); S.render('/tmp/r3/part.jpg',*((612,7) if d['sh'] in MOV else (756,9))); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%8==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); print(len({key(d) for d in plan()[3]}),'pictures')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
