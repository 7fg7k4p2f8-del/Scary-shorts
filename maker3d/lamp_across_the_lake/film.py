"""python3 film.py audio | frames [seconds]   (the lamp across the lake)"""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='the-lamp-across-the-lake'; HOOK='WHO IS SENDING THIS?!'
A,O_=('af_heart',1.13),('bm_lewis',.92)
# text, voice, pause after
L=[("Every single night, for eleven years, a stranger sent me a secret signal!",A,.25),("Three blinks! From across the lake!",A,1.0),("And I always blinked back!",A,.9),
("I lived alone. Those three blinks meant everything to me.",A,.35),("But last night? Darkness.",A,.55),("So I rowed over, terrified!",A,1.2),
("And there he was! Still clicking his lamp! But the bulb was dead!",A,.45),("He hadn't noticed. Because he was blind.",A,.75),("Eleven years,",O_,.35),("Did anyone ever answer?",O_,3.9)]
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(cabin0=a(0,.62),b1=a(1,-.0),fc=a(2,-.1),fb=a(2,.95),sd=a(3,-.05),cab=a(4,-.08),wo=a(4,.52),row=a(5,-.1),door=a(6,-.35),hand=a(6,.34),dead=a(6,.72),her=a(7,-.05),bl=a(7,.44),sp1=a(8),sp1e=a(8,1),sp2=a(9),sp2e=a(9,1),end=a(9,1)+.3,p0=a(9,1)+.85,fin=a(9,1)+2.05,T=tl[-1][1])
BL=[0,.34,.68]          # rhythm of the three blinks
def audio():
    from kokoro_onnx import Kokoro
    from scipy.signal import butter,sosfilt,fftconvolve
    SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); T=.08; tl=[]; ev=[]
    for s,(vo,sp),p in L:
        a,sr=K.create(s,voice=vo,speed=sp,lang='en-gb' if vo[0]=='b' else 'en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a); a=flt(a,75,'high'); a=a+.3*flt(a,3200,'high'); a/=np.sqrt((a**2).mean())/.15
        ev.append((T,a)); tl.append((T,T+len(a)/SR,s)); T+=len(a)/SR+p
    N=int(T*SR); m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N)
    def add(b,t,a,g=1):
        i=int(t*SR)
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    for t,a in ev: add(m,t,a)
    m=np.tanh(m*1.3)*.8; k=times(tl)
    def bell(f,g=1): t=tt(1.3); return g*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*16))*np.exp(-t*3.4)*np.minimum(1,t/.004)
    def click(d=0): t=tt(.06); return flt(rng.normal(size=len(t)),[900,5200],'band')*np.exp(-t*110)+.7*np.sin(2*np.pi*(190-40*d)*t)*np.exp(-t*70)
    def splash(): t=tt(.75); return flt(rng.normal(size=len(t)),[350,2600],'band')*np.sin(np.pi*np.minimum(1,t/.75)**.55)**2
    def creak(): t=tt(.4); f=210+50*np.sin(2*np.pi*2*t); return flt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),[300,1600],'band')*np.sin(np.pi*t/.4)**2
    NT=(659.3,784,987.8)
    for base,oc,g in((k['cabin0'],1,.10),(k['b1'],1,.17),(k['fb'],2,.12),(k['sd']+1.1,1,.08)): [add(fx,base+b,bell(f*oc),g) for b,f in zip(BL,NT)]
    q=k['row']-.1
    while q<k['door']-.3: add(fx,q+.1,splash(),.42); add(fx,q+.0,creak(),.07); q+=1.0
    t=tt(.6); 
    q=k['door']+.25
    while q<k['bl']-1.6: add(fx,q,click(),.5); add(fx,q+.16,click(1),.3); q+=.62
    [ (add(fx,k['p0']+b*1.35,click(),.35),add(fx,k['p0']+b*1.35,bell(f),.26)) for b,f in zip(BL,NT)]
    t=tt(1.8); add(fx,k['cab']+.05,np.sin(2*np.pi*(44*t+3*np.exp(-t*5)))*np.exp(-t*2.2),.55)
    # night: water lapping, soft wind; soft piano and strings, tense pulse from the darkness to the room
    x=np.arange(N)/SR; amb=flt(rng.normal(size=N),420,'low')*(.55+.45*np.sin(2*np.pi*.31*x))+.25*flt(rng.normal(size=N),[600,1500],'band')*np.maximum(0,np.sin(2*np.pi*.43*x))**3
    def chord(t0,d,f3,g,pi=1):
        y=tt(d+.8); e=np.minimum(1,y/.35)*np.minimum(1,np.maximum(0,(d+.8-y)/.8)); add(mus,t0,sum(np.sin(2*np.pi*f*y)+.5*np.sin(2*np.pi*f*1.003*y)+.25*np.sin(4*np.pi*f*y) for f in f3)*e,.5*g)
        if pi:
            n=0; q=0
            while q<d-.05: f=f3[(0,2,1,2)[n%4]]*2; z=tt(1.1); add(mus,t0+q,(np.sin(2*np.pi*f*z)+.4*np.sin(4*np.pi*f*z)*np.exp(-z*3))*np.exp(-z*4),1.0*g); q+=.3; n+=1
    ch=((164.8,196,246.9),(130.8,164.8,196),(196,246.9,293.7),(146.8,185,220)); q=0; i=0
    while q<k['cab']-.1: d=min(2.4,k['cab']-.1-q); chord(q,d,ch[i%4],1); q+=2.4; i+=1
    chord(k['cab'],k['door']-k['cab'],(82.4,123.5,130.8),1.1,0); q=k['row']-.3
    while q<k['door']: z=tt(.2); add(mus,q,np.sin(2*np.pi*58*z)*np.exp(-z*20),2.2); q+=.33
    chord(k['door'],k['bl']-1.3-k['door'],(110,164.8,174.6),.9,0)
    chord(k['sp1']-.15,k['sp2e']-k['sp1']+.2,(130.8,164.8,246.9),.55,0); chord(k['end'],T-k['end']-.5,(98,146.8,196,246.9,293.7),1.05)
    dry=m+fx; ir=rng.normal(size=int(1.4*SR))*np.exp(-tt(1.4)*4.5); ir/=np.sqrt((ir**2).sum()); m=m+fx+.16*fftconvolve(fx+.35*m,ir)[:N]+.075*mus+.035*amb/np.sqrt((amb**2).mean())*.5
    m*=.89/abs(m).max(); m[-9000:]*=np.linspace(1,0,9000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),{a:round(b,2) for a,b in k.items()})
c1=lambda x:max(0.,min(1.,x)); ez=lambda x:c1(x)**2*(3-2*c1(x)); Q=lambda x,n:round(c1(x)*n)/n
def blink(t,t0,w=.2,s=1.): 
    for b in BL:
        u=t-t0-b*s
        if 0<=u<w: return 1 if u>=.033 and u<w-.034 else .5
    return 0
def st(t,k):
    wv=round(int(t*2)*.03,3)
    if t<k['fc']:
        on=max(blink(t,k['cabin0']),blink(t,k['b1'],.24),blink(t,.12,.2)); return dict(sh='over',who=['evaB'],on=on,wave=round(int(t*2)*.03,3))
    if t<k['sd']: return dict(sh='face',who=['evaT'],fl=blink(t,k['fb'],.24))
    if t<k['cab']: return dict(sh='side',who=['evaS'],on=blink(t,k['sd']+1.1,.24),wave=round(int(t*2)*.03,3))
    if t<k['wo']: return dict(sh='cab',who=[],wave=round(int(t*2)*.03,3))
    if t<k['row']: return dict(sh='face',who=['evaW'],cam_=.12)
    if t<k['door']: return dict(sh='row',who=[],row=int((t-k['row'])*10)%10,wave=round(int((t-k['row'])*10)%10*.02,3))
    c=lambda t0:int(((t-t0)%.62)<.16 and t>=t0)
    if t<k['hand']: d=c(k['door']+.25); return dict(sh='door',who=['samD' if d else 'samU'],dn=d,cam_=round(.16*Q((t-k['door'])/(k['hand']-k['door']),14),4))
    if t<k['her']: d=c(k['door']+.25); return dict(sh='hand',who=['samD' if d else 'samU'],dn=d)
    if t<k['bl']: return dict(sh='her',who=['evaI'])
    if t<k['end']:
        w='samA'
        for a,b in(('sp1','sp1e'),('sp2','sp2e')):
            if k[a]<=t<k[b]: w=('samB','samC','samB','samA','samC','samB','samA')[int((t-k[a])*9)%7]
        return dict(sh='blind',who=[w])
    d=int(any(0<=t-k['p0']-b*1.35<.2 for b in BL)); return dict(sh='end',who=['sendD','eendD'],dn=1) if t>=k['fin'] else dict(sh='press',who=['sendD','eendD'] if d else ['sendU','eendU'],dn=d)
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
        S.state(**d); S.render('/tmp/r3/part.jpg',756,8); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%8==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); T,tl,k,fr=plan(); print(len({key(d) for d in fr}),'pictures'); from collections import Counter; print(Counter(json.loads(x)['sh'] for x in {json.dumps(d,sort_keys=True) for d in fr}))
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
