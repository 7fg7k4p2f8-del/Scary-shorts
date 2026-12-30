"""python3 film.py audio | frames [seconds]   (true story: the captain outside the window). Then video.py still .. | render"""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
from shots import shot
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='captain-out-the-window'; HOOK='SUCKED OUT AT 17,000 FEET'
VO=('bm_lewis',.55,'am_fenrir',.45)      # deep, dramatic blend of two voices
# every line = sentences: (text, speed, loudness, pause after). Slow and low for dread, fast and loud for danger
L=[[("This captain just got sucked out of his own plane!",1.14,1.12,.16),("And yes. This is a true story!",1.02,1.,.18)],
[("June, 1990.",.98,.9,.16),("Eighty-one passengers, on their way to Spain.",1.1,.92,.16)],
[("Thirteen minutes in...",.95,.85,.42),("Bang!",1.05,1.3,.12),("The captain's window blows out!",1.16,1.18,.12)],
[("He's ripped out, head first!",1.16,1.18,.1),("Only his legs are still inside!",1.12,1.08,.12),("Seventeen thousand feet in the air!",1.08,1.1,.14)],
[("A flight attendant jumps in, and grabs his belt!",1.2,1.15,.12)],
[("The plane is dropping!",1.12,1.2,.1),("And the copilot has to fly it, all alone!",1.14,1.08,.14)],
[("The wind is ice cold.",1.04,.95,.08),("His arms are giving out!",1.12,1.12,.1),("So two more crew members grab on!",1.2,1.15,.24)],
[("They look at the captain...",.94,.84,.26),("and everyone thinks he's dead.",.92,.86,.45)],
[("So, let him go?",1.0,.95,.22),("No!",1.0,1.3,.1),("Says the copilot.",1.12,1.,.06),("He could hit the wing, or an engine!",1.16,1.15,.14)],
[("So they hold on.",1.0,.98,.12),("For twenty minutes!",1.02,1.12,.24)],
[("Finally...",.98,.9,.14),("Wheels down!",1.08,1.2,.1),("Every passenger is safe!",1.12,1.08,.2)],
[("And the cause?",1.0,.92,.16),("Eighty-four of the ninety window bolts, were too thin!",1.12,1.1,.12),("Put in just twenty-seven hours before the flight!",1.12,1.02,.24)],
[("But the captain?",.92,.88,.85)],
[("He was alive!",1.0,1.25,.26)],[("And less than five months later, he was back at work!",1.1,1.08,1.35)]]
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(a=a,T=tl[-1][1],bang=a(2,.40),sil=a(12,1),alive=a(13)-.04)
def audio():
    from kokoro_onnx import Kokoro
    from scipy.signal import butter,sosfilt,fftconvolve
    SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); ST=VO[1]*K.get_voice_style(VO[0])+VO[3]*K.get_voice_style(VO[2]); T=.05; tl=[]; ev=[]; sub=[]
    for n,ln in enumerate(L):
        t0=T
        for s,sp,g,p in ln:
            a,sr=K.create(s,voice=ST,speed=sp,lang='en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a)
            a=flt(a,70,'high'); a=a+.35*flt(a,[90,230],'band')+.35*flt(a,3000,'high'); a/=np.sqrt((a**2).mean())/.14; a=np.tanh(a*1.7)/1.7*1.15*g
            ev.append((T,a)); sub.append((T,T+len(a)/SR,s,n)); T+=len(a)/SR+p
        tl.append((t0,sub[-1][1],' '.join(x[0] for x in ln)))
    N=int(T*SR); m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); x=np.arange(N)/SR
    def add(b,t,a,g=1):
        i=int(t*SR)
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    for t,a in ev: add(m,t,a)
    m=np.tanh(m*1.3)*.8
    bang=next(p for p,q,s,n in sub if s=='Bang!'); k=times(tl); k['bang']=bang; a=k['a']; noise=lambda t:rng.normal(size=len(t))
    def boom(f=45,d=1.6): t=tt(d); return np.sin(2*np.pi*(f*t+4*np.exp(-t*6)))*np.exp(-t*3)
    def whoosh(d=.5): t=tt(d); return flt(noise(t),[300,3000],'band')*np.sin(np.pi*t/d)**2
    def crash(): t=tt(1.4); return flt(noise(t),2200,'high')*np.exp(-t*7)+1.4*flt(noise(t),[100,900],'band')*np.exp(-t*4)
    def thud(): t=tt(.3); return np.sin(2*np.pi*70*t)*np.exp(-t*15)+.6*flt(noise(t),700,'low')*np.exp(-t*20)
    def wind(d,g=1): t=tt(d); return flt(noise(t),[220,1500],'band')*(.65+.35*np.sin(2*np.pi*1.3*t+np.sin(3*t)))*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.15)*g
    def hum(d): t=tt(d); return (np.sin(2*np.pi*98*t)+.6*np.sin(2*np.pi*147.5*t)+.5*flt(noise(t),500,'low'))*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.1)
    def clink(f): t=tt(.7); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.76*t)+.3*np.sin(2*np.pi*f*5.4*t))*np.exp(-t*9)
    add(fx,0,crash(),.6); add(fx,0,boom(),1.); add(fx,0,wind(a(1)-.02),.5)
    add(fx,a(1)-.05,hum(bang-a(1)),.10); t=tt(.9); add(fx,a(1,.72),(np.sin(2*np.pi*587*t)+np.sin(2*np.pi*466*np.maximum(0,t-.35))*(t>.35))*np.exp(-t*3),.10)
    add(fx,bang-.03,crash(),1.1); add(fx,bang-.03,boom(40,2),1.4); add(fx,bang,wind(a(10)-bang),.55)
    al0=a(3); 
    while al0<a(9,1): t=tt(.16); add(fx,al0,flt(np.sign(np.sin(2*np.pi*620*t)),2200,'low'),.055); al0+=.42
    for q,f in((a(4,.62),1),(a(6,.62),1),(a(6,.8),1.1),(a(8,.22),1.2)): add(fx,q,thud(),.8*f)
    for i in(3,4,5,8,9): add(fx,a(i)-.18,whoosh(.4),.5)
    t=tt(2.2); f=150+260*(t/2.2); add(fx,a(5)-.1,np.sin(2*np.pi*np.cumsum(420-f*.5)/SR)*np.sin(np.pi*t/2.2),.10)
    td=a(10,.32); t=tt(.6); add(fx,td,flt(noise(t),[900,3400],'band')*np.sin(np.pi*t/.6)**.5,.30); add(fx,td,thud(),1.); add(fx,td+.1,hum(a(11)-td-.1),.12)
    add(fx,a(11,.14),clink(2100),.16); add(fx,a(11,.52),clink(2900),.16); add(fx,k['alive'],boom(50,1.6),1.1); t=tt(3.2); add(fx,k['alive'],sum(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)*np.exp(-2*t) for f in(130.8,196,261.6,329.6,392))*np.minimum(1,t/.02)*np.exp(-t*1.1),.10)
    add(fx,a(14,1)+.12,boom(48,1.4),.9); t=tt(1.6); add(fx,a(14,1)+.12,sum(np.sin(2*np.pi*f*t) for f in(261.6,329.6,392,523.3,784))*np.exp(-t*2),.10)
    # music: calm at first, then a ticking pulse that climbs and gets faster until the silence
    q=0; n=0; prog=(110,110,130.8,98,116.5,116.5,138.6,146.8)
    while q<k['sil']-.05:
        u=q/k['sil']; soft=.35 if a(1)<=q<bang else .55 if a(7)<=q<a(8) else 1; f=prog[(n//8)%8]*(1+.15*u); z=tt(.2); add(mus,q,np.tanh(2*np.sin(2*np.pi*f*z))*np.exp(-z*16),.8*soft)
        if a(7)-.1<=q<a(8)-.1: q+=.05; continue
        if n%2==0: z=tt(.22); add(mus,q,np.sin(2*np.pi*(54*z+1.6*np.exp(-z*30)))*np.exp(-z*16),2.6*soft)
        if n%4==2: z=tt(.15); add(mus,q,flt(noise(z),[900,6000],'band')*np.exp(-z*30),.8*soft)
        z=tt(.12); add(mus,q,np.sin(2*np.pi*f*(4,6,8,6,9.5,8,6,4.75)[n%8]*z)*np.exp(-z*26),(.6+.6*u)*soft); z=tt(.03); add(mus,q,flt(noise(z),7000,'high')*np.exp(-z*120),.7); q+=.225-.07*u; n+=1
    hb=a(7)-.05
    while hb<a(8)-.2:
        for d_ in(0,.2): z=tt(.3); add(mus,hb+d_,np.sin(2*np.pi*(50*z+1.5*np.exp(-z*30)))*np.exp(-z*13),7.-2*(d_>0))
        hb+=.72
    q=a(14); n=0; pr=((261.6,329.6,392),(196,246.9,293.7),(220,261.6,329.6),(174.6,220,261.6))
    while q<T-.9: c=pr[(n//4)%4]; z=tt(.35); add(mus,q,sum(np.sin(4*np.pi*g*z) for g in c)*np.exp(-z*9) if n%2 else 2*np.sin(np.pi*c[0]*z)*np.exp(-z*7),1.); q+=.2; n+=1
    gate=np.where((x>k['sil']+.08)&(x<k['alive']-.01),0,1.); gate=np.convolve(gate,np.ones(300)/300,'same'); fx*=gate; mus*=gate
    duck=np.zeros(N)
    for p,q,*_ in sub: duck[int(max(0,p-.05)*SR):int((q+.02)*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.60*(c[w:]-c[:-w])/w; duck=np.maximum(duck,np.where((x>bang-.03)&(x<bang+.25),.75,0)); fx*=duck; mus*=duck
    ir=noise(tt(.7))*np.exp(-tt(.7)*8); ir/=np.sqrt((ir**2).sum()); m=m+fx*.62+.06*fftconvolve(fx+.3*m,ir)[:N]*np.maximum(gate,.3)+.075*mus
    m*=.89/abs(m).max(); m[-9000:]*=np.linspace(1,0,9000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af volume=12.1dB,alimiter=limit=.84:level=false:attack=3:release=60 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl,bang,sub),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),sum(len(x[0].split()) for l in L for x in l),'words, bang',round(bang,2)); [print(i,round(p,2),round(q,2),s) for i,(p,q,s) in enumerate(tl)]
def cutlist(k):
    """(start, shot, mode): 'v' = three wind poses, 0 = still, number = moving pictures per second"""
    a=k['a']
    return [(0,'hook','v'),(a(0,.30),'blast','v'),(a(0,.60),'face','v'),(a(1,-.03),'wide',8),(a(1,.46),'cabin',0),(a(2,-.03),'calm',0),(k['bang']-.04,'pop',12),(k['bang']+.75,'cabinx','v'),(a(3,-.03),'hook2','v'),(a(3,.36),'blast','v'),(a(3,.66),'dive2',8),(a(4,-.03),'legs',8),(a(4,.55),'grab','v'),(a(5,-.03),'dive',8),(a(5,.42),'cop','v'),(a(6,-.03),'sface','v'),(a(6,.56),'three','v'),(a(7,-.03),'face','v'),(a(8,-.03),'copy','v'),(a(8,.50),'wing','v'),(a(9,-.03),'grab','v'),(a(9,.5),'dive2',8),(a(10,-.03),'land',10),(a(11,-.03),'bolts',0),(a(11,.56),'boltz',0),(a(12,-.05),'hook',0),(k['alive'],'end',0),(k['T'],'',0)]
def st(t,k):
    C=cutlist(k); j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j]; d=C[j+1][0]-t0; u=t-t0
    if fps==0: return dict(sh=n,u=0,i=0)
    if fps=='v': return dict(sh=n,u=0,i=(0,1,0,2,1,2)[int(u*7)%6])
    cnt=max(1,int(d*fps)); i=int(u*fps); return dict(sh=n,u=round(min(1,i/cnt),4),i=i%3)
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl,b,sub=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl); k['T']=T; k['sub']=sub; k['bang']=b; return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(d['sh'],d['u'],d['i'])); S.render('/tmp/r3/part.jpg',810,10); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%8==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); print(len({key(d) for d in plan()[3]}),'pictures')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
