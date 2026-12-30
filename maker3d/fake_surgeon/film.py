"""python3 film.py audio | frames [seconds]   (true story: the fake surgeon at sea). Then video.py still .. | render"""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
from shots import shot
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='the-fake-surgeon'; HOOK='HE IS NOT A DOCTOR'
VO=('am_michael',.5,'am_fenrir',.5)      # lively, warm but urgent blend of two voices
# every line = sentences: (text, speed, loudness, pause after). Slow and low for dread, fast and loud for danger
L=[[("This surgeon is a total fake!",1.12,1.15,.12),("And a man's life is in his hands!",1.14,1.1,.14),("Yes, this is a true story!",1.08,1.,.16)],
[("1951. The Korean War.",1.06,.92,.12),("A Canadian warship welcomes its new doctor.",1.14,.95,.12)],
[("But he stole that name, from a real doctor back home!",1.16,1.05,.12),("He has no medical degree at all!",1.14,1.08,.18)],
[("First patient? The captain himself!",1.14,1.05,.08),("With a rotten tooth!",1.12,1.1,.12)],
[("So the fake slips into his cabin, and reads a book.",1.12,.92,.16),("Then he pulls the tooth. Perfectly!",1.12,1.1,.2)],
[("But then...",.95,.85,.25),("badly wounded fighters are carried on board!",1.2,1.18,.1),("One has a bullet in his chest!",1.14,1.12,.16)],
[("And he's the only doctor on the ship!",1.12,1.12,.2)],
[("He grabs a textbook on surgery,",1.18,1.08,.05),("and disappears into his cabin!",1.18,1.08,.22)],
[("Then... he picks up the knife.",.98,.86,.34),("He cuts...",.94,.82,.5),("And...",.92,.82,.5)],
[("the bullet is out!",1.08,1.25,.14),("All his patients survive!",1.14,1.15,.12)],
[("The crew wants to give him a medal!",1.18,1.1,.08),("Newspapers print his story!",1.16,1.05,.14),("And that ruins everything.",.98,.9,.28)],
[("Because in Canada, a mother opens her newspaper.",1.12,.94,.1),("The hero has her son's name!",1.12,1.05,.12),("But her son isn't at sea. He's right here!",1.14,1.1,.18)],
[("A secret message reaches the ship.",1.06,.9,.1),("Your doctor... is an impostor!",1.04,1.15,.12),("The captain can't believe it!",1.16,1.05,.18)],
[("So, prison?",1.0,.95,.2),("No!",1.0,1.25,.08),("The navy is so embarrassed, it lets him go!",1.18,1.08,.22)],
[("And the best part?",1.05,.95,.1),("Decades later, the crew holds a reunion.",1.14,.95,.14),("The door opens...",.94,.86,.8)],
[("It's him!",1.02,1.25,.22),("Wearing a priest's collar!",1.04,1.15,1.5)]]
def times(tl,sub):
    q={}; cnt={}
    for p,e,s,n in sub: i=cnt.get(n,0); cnt[n]=i+1; q[n,i]=(p,e)
    at=lambda n,i,f=0:q[n,i][0]+(q[n,i][1]-q[n,i][0])*f
    return dict(at=at,T=tl[-1][1],sil1=at(8,2,1)+.02,out=at(9,0)-.04,sil2=at(14,2,1)+.05,him=at(15,0)-.04)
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
    k=times(tl,sub); at=k['at']; noise=lambda t:rng.normal(size=len(t))
    def boom(f=45,d=1.6): t=tt(d); return np.sin(2*np.pi*(f*t+4*np.exp(-t*6)))*np.exp(-t*3)
    def whoosh(d=.5): t=tt(d); return flt(noise(t),[300,3000],'band')*np.sin(np.pi*t/d)**2
    def thud(): t=tt(.3); return np.sin(2*np.pi*70*t)*np.exp(-t*15)+.6*flt(noise(t),700,'low')*np.exp(-t*20)
    def wind(d,g=1): t=tt(d); return flt(noise(t),[180,1200],'band')*(.6+.4*np.sin(2*np.pi*.5*t+np.sin(1.3*t)))*np.minimum(1,t/.15)*np.minimum(1,np.maximum(0,d-t)/.2)*g
    def clink(f,g=9): t=tt(.8); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.76*t)+.3*np.sin(2*np.pi*f*5.4*t))*np.exp(-t*g)
    def page(): t=tt(.22); return flt(noise(t),[1500,7000],'band')*np.sin(np.pi*t/.22)**2
    def chord(fs,d=3,g=1.1): t=tt(d); return sum(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)*np.exp(-2*t) for f in fs)*np.minimum(1,t/.02)*np.exp(-t*g)
    def step(): t=tt(.12); return flt(noise(t),500,'low')*np.exp(-t*40)
    add(fx,0,boom(),1.1); add(fx,0,clink(2600,5),.14); add(fx,at(0,1)-.05,thud(),.8); add(fx,at(0,2)-.1,whoosh(.4),.4)
    add(fx,at(1,0)-.1,wind(at(2,0)-at(1,0)),.30); t=tt(1.5); add(fx,at(1,0)+.1,sum(np.sin(2*np.pi*q*t) for q in(110,165,220))*np.minimum(1,t/.1)*np.minimum(1,(1.5-t)/.2),.07)
    add(fx,at(2,0,.42),thud(),1.3); add(fx,at(2,0,.42),boom(60,.8),.7); add(fx,at(2,1)-.12,whoosh(.4),.4); add(fx,at(3,0)-.12,whoosh(.4),.4); add(fx,at(3,1),thud(),.5)
    for z in(.1,.55,.7,.85): add(fx,at(4,0,z),page(),.35)
    t=tt(.12); add(fx,at(4,1,.42),np.sin(2*np.pi*(300*t+2600*t*t))*np.exp(-t*18),.5); add(fx,at(4,1,.62),clink(2300),.15)
    add(fx,at(5,0)-.1,wind(at(7,0)-at(5,0)),.35); add(fx,at(5,1)-.06,boom(42,1.6),1.2)
    q=at(5,1)
    while q<at(7,0)-.2: z=tt(.42); add(fx,q,(np.sin(2*np.pi*(430*z+210*z*z))+.4*np.sin(2*np.pi*(860*z+420*z*z)))*np.minimum(1,z/.03)*np.minimum(1,(.42-z)/.05),.075); q+=.62
    for i in range(9): add(fx,at(5,1)+i*.24,step(),.9)
    add(fx,at(5,2,.55),thud(),.8); add(fx,at(6,0)-.05,boom(48,1),.7)
    q=at(7,0)
    while q<at(7,1,1): add(fx,q,page(),.45); q+=.21
    add(fx,at(8,0,.55),clink(3100,5),.20); add(fx,at(8,1,.2),clink(3600,12),.10)
    add(fx,k['out'],boom(50,1.6),1.2); add(fx,k['out'],chord((196,246.9,293.7,392),2.2),.09); add(fx,at(9,0,.75),clink(1900,7),.24)
    d=at(10,1)-at(9,1); t=tt(d+.3); add(fx,at(9,1),(flt(noise(t),[700,2600],'band')*(.5+.5*rng.random(len(t)))+.8*flt(noise(t),[350,900],'band'))*np.minimum(1,t/.25)*np.minimum(1,np.maximum(0,d+.3-t)/.4),.33)
    add(fx,at(10,1)-.05,whoosh(.7),.7); add(fx,at(10,1)+.72,thud(),1.); add(fx,at(10,2)-.05,boom(36,2.2),1.2)
    add(fx,at(11,0,.55),page(),.5); add(fx,at(11,1)-.04,boom(55,1),.7); add(fx,at(11,2,.55),thud(),.8)
    q=at(12,0)-.05
    for c in '... --- .. -- .--. .':
        l={'.':.05,'-':.14,' ':.0}[c]
        if l: z=tt(l); add(fx,q,np.sin(2*np.pi*760*z)*np.minimum(1,z/.004)*np.minimum(1,(l-z)/.004),.12)
        q+=l+.05
    add(fx,at(12,1,.5),boom(40,1.8),1.2); add(fx,at(12,2)-.1,whoosh(.4),.4); add(fx,at(13,0)-.05,thud(),1.); add(fx,at(13,1),boom(60,.7),.7)
    add(fx,at(13,2)-.1,wind(at(14,0)-at(13,2)),.25)
    for i in range(9): add(fx,at(13,2)+i*.26,step(),1.)
    d=at(14,2)-at(14,0); t=tt(d); add(fx,at(14,0),flt(noise(t),[250,1100],'band')*(.55+.45*np.sin(2*np.pi*3.1*t+2*np.sin(1.7*t)))*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.2),.22); [add(fx,at(14,1)+z,clink(q,8),.10) for z,q in((.1,2500),(.55,2900),(1.0,2300))]
    t=tt(1.1); add(fx,at(14,2,.1),np.sin(2*np.pi*np.cumsum(190+90*np.sin(5*t)+70*t)/SR)*(rng.random(len(t))>.4)*np.sin(np.pi*t/1.1),.10)
    add(fx,k['him'],boom(50,1.8),1.3); add(fx,k['him'],chord((130.8,196,261.6,329.6,392),3.2),.11)
    add(fx,at(15,1,1)+.10,boom(48,1.4),.9); add(fx,at(15,1,1)+.10,chord((261.6,329.6,392,523.3,784),1.6,2),.08)
    SILS=((k['sil1'],k['out']),(k['sil2'],k['him']))
    # music: ticking pulse that climbs and gets faster; heartbeat alone during the operation; playful bounce at the end
    q=0; n=0; prog=(110,110,130.8,98,116.5,116.5,138.6,146.8); op0,op1=at(8,0)-.1,k['sil1']
    while q<k['sil2']-.05:
        u=q/k['sil2']; soft=.5 if at(1,0)<=q<at(2,0) else .6 if at(4,0)<=q<at(4,1) else .55 if at(14,0)-.1<=q else 1; f=prog[(n//8)%8]*(1+.15*u)
        if op0<=q<op1: q+=.05; continue
        z=tt(.2); add(mus,q,np.tanh(2*np.sin(2*np.pi*f*z))*np.exp(-z*16),.8*soft)
        if n%2==0: z=tt(.22); add(mus,q,np.sin(2*np.pi*(54*z+1.6*np.exp(-z*30)))*np.exp(-z*16),2.6*soft)
        if n%4==2: z=tt(.15); add(mus,q,flt(noise(z),[900,6000],'band')*np.exp(-z*30),.8*soft)
        z=tt(.12); add(mus,q,np.sin(2*np.pi*f*(4,6,8,6,9.5,8,6,4.75)[n%8]*z)*np.exp(-z*26),(.6+.6*u)*soft); z=tt(.03); add(mus,q,flt(noise(z),7000,'high')*np.exp(-z*120),.7); q+=.225-.07*u; n+=1
    hb=op0; gap=.74
    while hb<op1:
        for d_ in(0,.18): z=tt(.3); add(mus,hb+d_,np.sin(2*np.pi*(50*z+1.5*np.exp(-z*30)))*np.exp(-z*13),7.-2*(d_>0))
        hb+=gap; gap*=.90
    q=k['him']+.25; n=0; pr=((261.6,329.6,392),(196,246.9,293.7),(220,261.6,329.6),(174.6,220,261.6))
    while q<T-.9: c=pr[(n//4)%4]; z=tt(.35); add(mus,q,sum(np.sin(4*np.pi*g*z) for g in c)*np.exp(-z*9) if n%2 else 2*np.sin(np.pi*c[0]*z)*np.exp(-z*7),1.); q+=.2; n+=1
    gate=np.ones(N)
    for p,e in SILS: gate[int((p+.03)*SR):int((e-.01)*SR)]=0
    gate=np.convolve(gate,np.ones(300)/300,'same'); fx*=gate; mus*=gate
    duck=np.zeros(N)
    for p,q,*_ in sub: duck[int(max(0,p-.05)*SR):int((q+.02)*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.60*(c[w:]-c[:-w])/w; fx*=duck; mus*=duck
    ir=noise(tt(.7))*np.exp(-tt(.7)*8); ir/=np.sqrt((ir**2).sum()); m=m+fx*.62+.06*fftconvolve(fx+.3*m,ir)[:N]*np.maximum(gate,.3)+.075*mus
    m*=.89/abs(m).max(); m[-9000:]*=np.linspace(1,0,9000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af volume=12.1dB,alimiter=limit=.84:level=false:attack=3:release=60 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl,0,sub),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),sum(len(x[0].split()) for l in L for x in l),'words'); [print(i,round(p,2),round(q,2),s) for i,(p,q,s) in enumerate(tl)]
def cutlist(k):
    """(start, shot, mode, variant): 'v' three poses, 'a' two poses in turn, 0 = still, number = moving pictures per second"""
    a=lambda n,i=0,f=0:k['at'](n,i,f)-(.04 if f==0 else 0)
    return [(0,'hook','v'),(a(0,0,.62),'eyes','v'),(a(0,1),'pat',0),(a(0,1,.55),'op','v'),(a(0,2),'knife',0),
      (a(1),'ship',5),(a(1,1),'greet',0),(a(1,1,.62),'wink',0),(a(2),'cert',0),(a(2,0,.42),'cert2',0),(a(2,1),'wink2',0),
      (a(3),'tooth',0),(a(3,1),'toothz',0),(a(4),'read',0),(a(4,0,.55),'flip','a'),(a(4,1),'pull',0),(a(4,1,.50),'pullz',0),
      (a(5),'ship2',5),(a(5,1),'carry',7),(a(5,2),'wound',0),(a(6),'look',0),(a(6,0,.52),'panic',0),(a(7),'flip','a'),(a(7,1),'cram','v'),
      (a(8),'knife',0),(a(8,1),'opz','v'),(a(8,2),'eyes','v'),(k['out'],'bull',0),(a(9,1),'wake',0),(a(9,1,.6),'bullz',0),
      (a(10),'cheer','a'),(a(10,1),'news',11),(a(10,1)+.75,'news1',0),(a(10,2),'newsz',0),(a(11),'mum',0),(a(11,0,.62),'mumz',0),(a(11,1),'newsz',0),(a(11,1,.5),'mumz1',0),(a(11,2),'real',0),(a(11,2,.55),'realz',0),
      (a(12),'radio','a'),(a(12,1),'msg',0),(a(12,2),'capm',0),(a(12,2,.35),'capm1',0),(a(13),'caught',0),(a(13,1),'caughtz',0),(a(13,2),'free',7),
      (a(14),'party',0),(a(14,1,.45),'partyz',0),(a(14,2),'door',11),(k['him'],'priest',0),(a(15,0,1)+.12,'jaw',0),(a(15,1,.38),'priestz',0),(k['T'],'',0)]
def st(t,k):
    C=cutlist(k); j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j]; d=C[j+1][0]-t0; u=t-t0
    if n=='news1': return dict(sh='news',u=1.,i=0)
    if n[-1]=='1': return dict(sh=n[:-1],u=0,i=1)
    if n=='newsz': return dict(sh=n,u=1.,i=0)
    if fps==0: return dict(sh=n,u=0,i=0)
    if fps=='a': return dict(sh=n,u=0,i=int(u*5)%2)
    if fps=='v': return dict(sh=n,u=0,i=(0,1,0,2,1,2)[int(u*4.5)%6])
    if n=='door': d=1.35
    cnt=max(1,int(d*fps)); i=min(cnt,int(u*fps)); return dict(sh=n,u=round(min(1,i/cnt),4),i=i%4)
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl,b,sub=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl,sub); k['T']=T; k['sub']=sub; return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(d['sh'],d['u'],d['i'])); S.render('/tmp/r3/part.jpg',648,7); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%4==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); print(len({key(d) for d in plan()[3]}),'pictures')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
