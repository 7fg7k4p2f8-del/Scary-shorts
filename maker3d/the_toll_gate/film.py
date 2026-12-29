"""python3 film.py audio | frames [seconds]   (the toll gate, 1:07)"""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='the-toll-gate'; HOOK='SHE KEEPS COMING BACK'
N_,W1,W2,W4=('am_liam',1.16,1),('af_bella',1.2,1.03),('af_bella',1.14,.94),('bf_emma',.92,.90)      # voice, speed, pitch
L=[("The same woman drove through my toll gate four times tonight!",N_,.1),("And every time, she was twenty years older!",N_,.4),
("First time? Maybe twenty-five. Flying out of the tunnel, screaming!",N_,.15),("Open the gate! It's right behind me!",W1,.2),
("Two white lights were chasing her! I slammed the button. She shot through!",N_,.35),("And the lights? Gone.",N_,.5),
("I hadn't even sat down when she came back! Same car. Same red coat. But now, she was forty-five!",N_,.25),("White flowers on the seat. And she screamed at me!",N_,.1),("Get out of there! Please! They're coming!",W2,.2),
("The lights came back. Closer! I hit the button. Gone again.",N_,.4),
("Third time, she was sixty-five. Shaking. Too tired to scream.",N_,.35),("And then I got it. The tunnel was eating her life! Twenty years, every single trip!",N_,.3),
("One more, and she'd be dead! So I broke the only rule I had. I locked the gate, and I ran out onto the road!",N_,.25),
("And here she came! Eighty-five! With those lights right behind her, huge, horn screaming!",N_,.25),("Get out! I can save you!",N_,1.0),
("Oh, sweetheart. You already did.",W4,.75),
("She pointed at my clock. One oh seven. It had been one oh seven all night.",('am_liam',1.02,1),.5),("Then she laid her flowers against my booth. Under a little brass sign.",('am_liam',1.0,1),.6),
("In loving memory,",('am_liam',.9,1),.95),("of me.",('am_liam',.85,1),1.9)]
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(a=a,T=tl[-1][1],gate1=a(4,.62),gate2=a(9,.62),press1=a(4,.5),press2=a(9,.5),lock=a(12,.62),cut=a(14,1)+.12,rev=a(17,.0),mem=a(18),me=a(19))
def audio():
    from kokoro_onnx import Kokoro
    from scipy.signal import butter,sosfilt,fftconvolve
    SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); T=.08; tl=[]; ev=[]
    for s,(vo,sp,pi),p in L:
        a,sr=K.create(s,voice=vo,speed=sp/pi,lang='en-gb' if vo[0]=='b' else 'en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr/pi)),np.arange(len(a)),a); a=flt(a,75,'high'); a=a+.3*flt(a,3200,'high'); a/=np.sqrt((a**2).mean())/.15
        ev.append((T,a)); tl.append((T,T+len(a)/SR,s)); T+=len(a)/SR+p
    tl[-1]=(tl[-1][0],tl[-1][1],tl[-1][2]); N=int(T*SR); m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); x=np.arange(N)/SR
    def add(b,t,a,g=1):
        i=int(t*SR)
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    for t,a in ev: add(m,t,a)
    m=np.tanh(m*1.3)*.8; k=times(tl); a=k['a']; k['end']=T
    noise=lambda t:rng.normal(size=len(t))
    def boom(f=42,d=2.2): t=tt(d); return np.sin(2*np.pi*(f*t+4*np.exp(-t*6)))*np.exp(-t*2.2)
    def roar(d,pk=.6,f0=62,f1=105):                       # car engine passing by
        t=tt(d); u=t/d; e=np.where(u<pk,(u/pk)**2,np.maximum(0,(1-u)/(1-pk))**1.6); f=f0+(f1-f0)*u; ph=2*np.pi*np.cumsum(f)/SR; return (np.tanh(2.2*(np.sin(ph)+.6*np.sin(ph*2.01)+.35*np.sin(ph*3.02)))*.5+.8*flt(noise(t),[250,1700],'band'))*e
    def clunk(): t=tt(.35); return flt(noise(t),[500,3500],'band')*np.exp(-t*38)+np.sin(2*np.pi*95*t)*np.exp(-t*18)
    def btn(): t=tt(.12); return flt(noise(t),[1200,6000],'band')*np.exp(-t*90)+np.sin(2*np.pi*170*t)*np.exp(-t*45)
    def buzz(d): t=tt(d); return flt(np.sign(np.sin(2*np.pi*118*t)),[200,1800],'band')*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.03)
    def screech(d=.7): t=tt(d); f=1500-350*t/d+40*np.sin(2*np.pi*31*t); return flt(np.sin(2*np.pi*np.cumsum(f)/SR)+.7*noise(t),[900,3200],'band')*np.sin(np.pi*t/d)**.6
    def horn(d): t=tt(d); return sum(np.tanh(3*np.sin(2*np.pi*f*t)) for f in(185,233,277))/3*np.minimum(1,t/.06)*np.minimum(1,(d-t)/.05)
    def rise(d): t=tt(d); f=160*2**(2.2*t/d); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(ph*1.5)+.6*flt(noise(t),[800,5000],'band'))*(t/d)**2.4
    def sting(): t=tt(1.6); return sum(np.sin(2*np.pi*f*t*(1+.002*np.sin(2*np.pi*6*t))) for f in(311,330,466,494,740))/5*np.exp(-t*2.6)*np.minimum(1,t/.008)
    def step(): t=tt(.12); return flt(noise(t),[180,1400],'band')*np.exp(-t*45)
    # story sounds
    add(fx,0,roar(2.2,.45),.34); add(fx,0,boom(),.5); add(fx,a(1,.05),sting(),.4)
    for i in range(4): add(fx,a(1)+(a(1,1)-a(1)+.3)*i/4,boom(60-6*i,.5),.45)
    add(fx,a(2,.35),roar(2.4,.8),.32); add(fx,a(3)-.5,screech(),.17); add(fx,a(4,.0),rise(a(4,.5)-a(4)),.2); add(fx,k['press1'],btn(),.8); add(fx,k['press1']+.08,buzz(.35),.10); add(fx,k['gate1']-.1,clunk(),.6); add(fx,k['gate1'],roar(2.,.3,80,150),.4); add(fx,a(5,.55),boom(38),.7)
    add(fx,a(6,.0),roar(2.6,.7),.32); add(fx,a(6,.4)-.4,screech(.6),.14); add(fx,a(6,.78),sting(),.45); add(fx,a(8)-.1,boom(50,.8),.6)
    add(fx,a(9),rise(k['press2']-a(9)),.24); add(fx,k['press2'],btn(),.8); add(fx,k['press2']+.08,buzz(.3),.10); add(fx,k['gate2']-.1,clunk(),.6); add(fx,k['gate2'],roar(1.9,.3,80,150),.4)
    add(fx,a(10)-.25,roar(2.2,.35,58,50),.22); add(fx,a(10,.12),sting(),.35); add(fx,a(11,.35),boom(36,2.6),.8)
    add(fx,k['lock'],clunk(),1.); add(fx,k['lock']+.1,buzz(.25),.1); [add(fx,a(12,.78)+i*.2,step(),.5) for i in range(5)]
    add(fx,a(13),rise(k['cut']-a(13)),.34); add(fx,a(13,.05),roar(k['cut']-a(13,.05),.97,50,95),.3); add(fx,a(13,.72),horn(k['cut']-a(13,.72)),.17)
    t=tt(T-k['cut']); wind=flt(noise(t),[250,900],'band')*(.5+.5*np.sin(2*np.pi*.23*t))
    add(fx,k['cut'],wind*np.minimum(1,t/1.5),.05); [add(fx,a(16,.38)+i*.98,btn(),.35) for i in range(4)]; add(fx,a(17,-.05),boom(40,2.5),.5); add(fx,k['me']-.04,boom(33,3),1.2); add(fx,k['me']-.02,sting(),.6)
    # pulse that gets faster until the cut, then only a slow low tone
    q=.0
    while q<k['cut']-.1:
        u=q/k['cut']; z=tt(.22); g=.6+.7*u; add(mus,q,np.sin(2*np.pi*(56*z+1.5*np.exp(-z*30)))*np.exp(-z*17),3*g); add(mus,q+.16,np.sin(2*np.pi*50*z)*np.exp(-z*20),1.9*g); w=tt(.03); add(mus,q+.3,flt(noise(w),[4000,9000],'band')*np.exp(-w*150),.9*g); q+=.92-.52*u
    mel=(110,116.5,130.8,123.5); q=0; i=0
    while q<k['cut']:
        u=q/k['cut']; d=2.4; y=tt(d+.6); e=np.minimum(1,y/.5)*np.minimum(1,np.maximum(0,(d+.6-y)/.6)); f=mel[i%4]*2**(int(u*6)/12); add(mus,q,sum(np.sin(2*np.pi*f*r*y)*w for r,w in((.5,1),(.503,1),(1,.5),(1.414,.12+.35*u),(2,.2)))*e,.5+.35*u); q+=d; i+=1
    y=tt(T-k['cut']-.9); e=np.minimum(1,y/2)*np.where(y+k['cut']+.9>k['me']-.95,np.maximum(0,1-(y+k['cut']+.9-k['me']+.95)*4),1); add(mus,k['cut']+.9,sum(np.sin(2*np.pi*f*y) for f in(65.4,98,155.6,196))*e*.4,.9)
    y=tt(T-k['me']); add(mus,k['me'],sum(np.sin(2*np.pi*f*y) for f in(46.2,69.3,92.5,97.9))*np.minimum(1,y/.05)*np.exp(-y*.8),1)
    gate=np.where((x>k['cut'])&(x<k['cut']+.75),0,1); gate=np.convolve(gate,np.ones(400)/400,'same'); fx*=np.maximum(gate,.0); mus*=gate
    duck=np.zeros(N)                                   # everything steps back while someone speaks
    for p,q,_ in tl: duck[int(max(0,p-.05)*SR):int((q+.02)*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.62*(c[w:]-c[:-w])/w; fx*=duck; mus*=duck
    ir=noise(tt(1.4))*np.exp(-tt(1.4)*4.5); ir/=np.sqrt((ir**2).sum()); m=m+fx*.8+.14*fftconvolve(fx+.35*m,ir)[:N]+.06*mus
    m*=.89/abs(m).max(); m[-9000:]*=np.linspace(1,0,9000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1)); [print(i,round(p,2),round(q,2),s) for i,(p,q,s) in enumerate(tl)]
c1=lambda x:max(0.,min(1.,x)); Q=lambda x,n:round(int(c1(x)*n*.9999)/max(1,n-1),4)
def st(t,k):
    a=k['a']; P=lambda t0,t1,n:Q((t-t0)/(t1-t0),n); mv=lambda x0,x1,u,p=1:round(x0+(x1-x0)*u**p,3); say=lambda n,t0,t1:n+('ab'[int((t-t0)*8)%2] if t0<=t<t1 else 't')
    win=lambda w,**q:dict(sh='win',who=[w],**q)
    if t<a(0,.52): u=P(0,a(0,.52),11); return dict(sh='tun',who=['w25d'],car=mv(15,1.5,u),ch=mv(34,20,u))
    if t<a(1,-.02): return dict(sh='keep',who=['kS'])
    if t<a(2,-.06): d=(a(2,-.06)-a(1,-.02))/4; return win(('w25t','w45t','w65t','w85n')[min(3,int((t-a(1,-.02))/d))])
    if t<a(2,.26): return dict(sh='face',who=['kL'])
    if t<a(2,.80): u=P(a(2,.26),a(2,.80),9); return dict(sh='high',who=['w25d'],car=mv(12.5,1.2,u,.8))
    if t<a(3,-.08): return dict(sh='front',who=['w25d'],car=0,ch=24)
    if t<a(4,-.05): return win(say('w25',a(3),a(3,1)))
    if t<k['press1']-.12: u=P(a(4,-.05),k['press1']-.12,9); return dict(sh='back',who=['w25d'],ch=mv(36,9,u,.8))
    if t<k['gate1']-.05: return dict(sh='btn',who=['pD' if t>=k['press1'] else 'pU'])
    if t<a(5,-.10): u=P(k['gate1']-.05,a(5,-.25),10); return dict(sh='gate',who=['w25d'],car=mv(0,-7,c1((u-.3)/.7),1.6),g=round(c1(u*2.2),2))
    if t<a(5,.45): return dict(sh='dark',ch=13)
    if t<a(6,-.04): return dict(sh='dark',tl=0)
    if t<a(6,.10): return dict(sh='face',who=['kD'])
    if t<a(6,.24): return dict(sh='face',who=['kL'])
    if t<a(6,.50): u=P(a(6,.24),a(6,.50),8); return dict(sh='low',who=['w45d'],car=mv(27,10.3,u,.8))
    if t<a(6,.70): return dict(sh='front',who=['w45d'],car=0)
    if t<a(7,-.04): return win('w45t')
    if t<a(7,.52): return dict(sh='flow',who=['w45t'])
    if t<a(8,-.02): return dict(sh='keep',who=['kS'])
    if t<a(9,-.06): return win(say('w45',a(8),a(8,1)))
    if t<k['press2']-.12: u=P(a(9,-.06),k['press2']-.12,7); return dict(sh='back',who=['w45d'],ch=mv(24,5.5,u,.8))
    if t<k['gate2']-.05: return dict(sh='btn',who=['pD' if t>=k['press2'] else 'pU'])
    if t<a(9,.86): u=P(k['gate2']-.05,a(9,.86),6); return dict(sh='tun',who=['w45d'],car=mv(1.5,-3.6,u,1.3),g=round(c1(.4+u*1.2),2))
    if t<a(10,-.08): return dict(sh='dark',tl=0)
    if t<a(10,.40): return dict(sh='front',who=['w65d'],car=0)
    if t<a(11,-.05): return win('w65t')
    if t<a(11,.24): return dict(sh='face',who=['kL'])
    if t<a(11,.60): u=P(a(11,.24),a(11,.60),7); return dict(sh='eat',who=['w65d'],car=mv(10,30,u),g=1,tl=0)
    if t<a(12,-.04): d=(a(12,-.04)-a(11,.60))/3; return win(('w25t','w45t','w65t')[min(2,int((t-a(11,.60))/d))])
    if t<a(12,.24): return dict(sh='face',who=['kS'])
    if t<a(12,.52): return dict(sh='btn',who=['pU'])
    if t<a(12,.74): u=P(a(12,.52),a(12,.66),6); return dict(sh='gate',car=60,g=round(.95*(1-u),2))
    if t<a(13,-.04): return dict(sh='road',who=['kR'])
    if t<a(13,.34): u=P(a(13,-.04),a(13,.34),10); return dict(sh='rev',who=['kR','w85d'],car=mv(20,3,u,.85),ch=mv(40,14,u,.85),box_=1)
    if t<a(13,.56): return dict(sh='front',who=['w85d'],car=0,ch=9)
    if t<a(14,-.03): u=P(a(13,.56),a(14,-.03),9); return dict(sh='huge',who=['w85d'],ch=mv(15,3.6,u,.8),box_=1)
    if t<k['cut']: return dict(sh='plead',who=['kP'+'ab'[int((t-a(14))*8)%2],'w85t'],ch=2.9,box_=0)
    if t<a(15): return win('w85t')
    if t<a(15,1): return win(('w85a','w85t','w85b','w85a','w85b','w85t')[int((t-a(15))*7)%6])
    if t<a(16,-.03): return dict(sh='face',who=['kS'])
    if t<a(16,.36): return dict(sh='point',who=['w85p'])
    if t<a(16,.66): return dict(sh='clock')
    if t<a(17,-.05): return (dict(sh='face',who=['kD']),dict(sh='face',who=['kL']),dict(sh='keep',who=['kS']))[min(2,int((t-a(16,.66))/(a(17,-.05)-a(16,.66))*3))]
    if t<a(17,.30): return dict(sh='lay',who=['w85s'],car=6.1,tl=0)
    if t<a(17,.66): return dict(sh='lay',who=['w85l'],car=6.1,tl=0)
    if t<a(18,-.03): return dict(sh='grief',who=['kG'],tl=0)
    if t<k['me']+.95: return dict(sh='plqc',tl=0)
    return dict(sh='plq',tl=0)
MOV=('tun','high','back','gate','low','eat','rev','huge')      # moving shots: smaller pictures
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl); return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**d); S.render('/tmp/r3/part.jpg',*((594,7) if d['sh'] in MOV else (756,9))); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%8==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio()
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
