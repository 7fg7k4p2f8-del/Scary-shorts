"""python3 film.py audio | frames [seconds]   (true story: the car that drove under the Berlin barrier, 1963). Then video.py still .. | render"""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
from shots import shot
FD='/tmp/r4/fr'; os.makedirs(FD,exist_ok=True); SLUG='under-the-barrier'; HOOK='MOM IS IN THE TRUNK'
VO=('bm_fable',.4,'am_fenrir',.6)      # warm, urgent storyteller
L=[[("He's driving straight at a steel barrier!",1.17,1.15,.08),("With his girlfriend's mom in the trunk!",1.16,1.12,.12),("And this is a true story!",1.1,1.,.16)],
[("Berlin, 1963. A wall cuts the city in two.",1.08,.92,.12),("A young Austrian falls in love, on the wrong side.",1.12,1.,.12),("He can leave. She can't.",1.0,.92,.2)],
[("She asks for permission to go.",1.12,.98,.1),("The answer? Marry him. But stay here!",1.12,1.08,.18)],
[("So he rides his scooter to the border, and pretends it broke down.",1.17,1.02,.1),("Secretly, he measures the barrier.",1.08,.9,.1),("Thirty seven and a half inches!",1.14,1.08,.16)],
[("Now he needs a very low car.",1.14,1.02,.08),("He rents this one! But it's too high.",1.13,1.05,.12),("So, off comes the windshield!",1.17,1.1,.1),("Now it fits. By two inches!",1.1,1.05,.18)],
[("Midnight.",.98,.88,.14),("She squeezes in behind the seat.",1.12,.98,.08),("Mom gets the trunk!",1.14,1.1,.08),("With thirty bricks, in case they shoot.",1.06,.98,.2)],
[("The first guard checks his passport...",1.06,.9,.14),("and sends him to customs. To be searched!",1.12,1.08,.12),("If they open that trunk, it's over.",1.02,.94,.2)],
[("He rolls closer. Slowly.",.98,.86,.22),("Then, he floors it!",1.2,1.2,.08),("Left! Right! Around the concrete walls!",1.22,1.18,.06),("He figures they need three seconds to draw their guns.",1.2,1.08,.08),("But the barrier looks too low!",1.18,1.15,.08),("He ducks.",1.0,.9,.75)],
[("They're through!",1.14,1.2,.12),("Ninety six feet of skid marks later, all three are free!",1.18,1.12,.22)],
[("But here's the crazy part.",1.06,.94,.1),("About three months later, another man hides his girlfriend in a car.",1.15,1.,.08),("Same border. Same trick!",1.14,1.08,.1),("And it works again!",1.16,1.12,.14)],
[("Only then do the guards add steel bars underneath.",1.13,1.,.16),("Because the second guy...",1.04,.92,.55)],
[("had rented the very same car!",1.1,1.18,.75)]]
def times(tl,sub):
    q={}; cnt={}
    for p,e,s,n in sub: i=cnt.get(n,0); cnt[n]=i+1; q[n,i]=(p,e)
    at=lambda n,i,f=0:q[n,i][0]+(q[n,i][1]-q[n,i][0])*f
    return dict(at=at,T=tl[-1][1],sil1=at(7,5,1)+.02,out=at(8,0)-.04,sil2=at(10,1,1)+.03,him=at(11,0)-.04)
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
    def pop(): t=tt(.18); return np.sin(2*np.pi*(260*t+2200*t*t))*np.exp(-t*22)+.5*flt(noise(t),2500,'high')*np.exp(-t*40)
    def knock(f=190): t=tt(.22); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.7*t))*np.exp(-t*30)+.5*flt(noise(t),1200,'low')*np.exp(-t*45)
    def roar(d,g=1,f=(60,420)): t=tt(d); return (flt(noise(t),f,'band')+.10*np.sin(2*np.pi*(1150+60*t)*t))*np.minimum(1,t/.35)*np.minimum(1,np.maximum(0,d-t)/.35)*g
    def hum(d): t=tt(d); return (np.sin(2*np.pi*58*t)+.5*np.sin(2*np.pi*116.5*t)+.6*flt(noise(t),180,'low'))*np.minimum(1,t/.3)*np.minimum(1,np.maximum(0,d-t)/.3)
    def grumble(d,f=110): t=tt(d); p=2*np.pi*np.cumsum(f*(1+.18*np.sin(2*np.pi*2.7*t)+.1*np.sin(2*np.pi*6.1*t)))/SR; return flt(np.sign(np.sin(p))*.5+.2*noise(t),[300,1300],'band')*(.5+.5*np.sin(2*np.pi*4.3*t+np.sin(3*t)))**2*np.minimum(1,t/.1)*np.minimum(1,np.maximum(0,d-t)/.1)
    def saw(): t=tt(.26); return flt(noise(t),[1800,6500],'band')*np.sin(np.pi*t/.26)*(.6+.4*np.sign(np.sin(2*np.pi*70*t)))
    def eng(d,f0,f1,g=1.):
        t=tt(d); f=f0+(f1-f0)*(t/d)**.8; p=2*np.pi*np.cumsum(f)/SR; w=sum(np.sin(p*k_+k_)*a_ for k_,a_ in((1,1),(2,.8),(3,.5),(4,.45),(6,.25),(8,.15))); return np.tanh(flt(w*(1+.25*np.sin(p/2))+.25*noise(t),[60,2200],'band')*1.6)*np.minimum(1,t/.06)*np.minimum(1,np.maximum(0,d-t)/.12)*g
    def screech(d): t=tt(d); p=2*np.pi*np.cumsum(1050+120*np.sin(2*np.pi*7*t)-180*t/d)/SR; return (np.sin(p)+.5*np.sin(2.02*p)+.5*flt(noise(t),[900,4200],'band'))*np.minimum(1,t/.04)*np.minimum(1,np.maximum(0,d-t)/.2)
    def tick(f=2300): t=tt(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*90)
    E=lambda n,i,m,j,f0,f1,g: add(fx,at(n,i),eng(at(m,j)-at(n,i)+.05,f0,f1),g)
    add(fx,0,boom(),1.1); E(0,0,0,1,120,215,.34); add(fx,at(0,1)-.03,thud(),1.3); add(fx,at(0,1)-.03,knock(130),.8); E(0,2,1,0,170,230,.26); add(fx,at(0,2)-.05,whoosh(.4),.5)
    add(fx,at(1,0)-.02,boom(40,1.8),1.); add(fx,at(1,0)-.1,wind(1.8),.25); add(fx,at(1,1),chord((220,277.2,329.6,440),2.0,1.2),.10); add(fx,at(1,2,.5),thud(),1.); add(fx,at(1,2,.5),clink(900,5),.12)
    add(fx,at(2,0,.6),page(),.5); add(fx,at(2,1,.38),thud(),1.4); add(fx,at(2,1,.38),knock(110),1.); add(fx,at(2,1,.8),boom(42,1.),.8)
    d=at(3,0,.55)-at(3,0); add(fx,at(3,0),eng(d,95,60),.28); [add(fx,at(3,0,.58)+z,pop(),.35) for z in(0,.2,.45)]; [add(fx,at(3,1)+z*.16,tick(1700),.35) for z in range(8)]; add(fx,at(3,2),clink(2300,8),.22); add(fx,at(3,2,.0),thud(),.6)
    add(fx,at(4,0)-.1,whoosh(.4),.4); add(fx,at(4,1),clink(1900,5),.2); add(fx,at(4,1,.62),boom(46,.8),.8); add(fx,at(4,2,.35),pop(),.8); add(fx,at(4,2,.8),clink(1500,5),.3); add(fx,at(4,3),clink(2637,4),.2)
    [add(fx,at(5,0)+z,clink(330,2.4),.32) for z in(0,.55)]; add(fx,at(5,1,.3),whoosh(.35),.35); add(fx,at(5,2,.5),knock(150),.6); [add(fx,at(5,3)+z*.17,knock(240+20*(z%3)),.55) for z in range(5)]; add(fx,at(5,3,.93),thud(),1.7); add(fx,at(5,3,.93),knock(110),1.2)
    E(6,0,6,2,55,50,.16); add(fx,at(6,0,.5),page(),.5); add(fx,at(6,1),boom(44,1.2),.8); E(7,0,7,1,55,72,.22)
    E(7,1,7,2,80,190,.62); add(fx,at(7,1),boom(50,1.2),1.1); add(fx,at(7,1,.1),screech(.55),.16); E(7,2,7,3,150,205,.5); [add(fx,at(7,2,z),screech(.45),.17) for z in(.05,.35,.7)]; E(7,3,7,4,170,215,.36); [add(fx,at(7,3,.42)+z*.33,thud(),1.1) for z in range(3)]; [add(fx,at(7,3,.42)+z*.33,tick(1500),.6) for z in range(3)]; E(7,4,7,5,190,260,.42); add(fx,at(7,4)-.05,whoosh(.6),.6); add(fx,at(7,5)-.02,boom(36,1.6),1.2)
    add(fx,k['out'],boom(52,1.8),1.5); add(fx,k['out']-.02,whoosh(.7),1.4); add(fx,k['out'],eng(at(8,0,1)-k['out'],250,200),.5); add(fx,at(8,1)-.12,screech(1.3),.30); add(fx,at(8,1,.62),chord((261.6,329.6,392,523.3),2.0,1.5),.13); add(fx,at(8,1,.8),pop(),.5)
    add(fx,at(9,0)-.1,whoosh(.4),.4); add(fx,at(9,1,.25),clink(2500,9),.25); add(fx,at(9,1,.32),clink(2900,9),.2); add(fx,at(9,1,.75),thud(),.7); E(9,2,9,3,120,220,.4); add(fx,at(9,3)-.03,whoosh(.7),1.2); add(fx,at(9,3),boom(50,1.4),1.1); E(9,3,10,0,240,190,.3)
    [add(fx,at(10,0,z),clink(700,6),.35) for z in(.35,.55,.75)]; add(fx,at(10,1)-.05,whoosh(.4),.4)
    add(fx,k['him'],boom(50,1.8),1.4); add(fx,k['him'],chord((130.8,196,261.6,329.6,392),3.2),.12); add(fx,at(11,0,.55),clink(2093,4),.3); add(fx,at(11,0,.72),clink(2637,4),.3); add(fx,at(11,0,1),eng(.7,110,170),.3)
    SILS=((k['sil1'],k['out']),(k['sil2'],k['him']))
    # music: ticking pulse that climbs and gets faster; heartbeat alone during the operation; playful bounce at the end
    q=0; n=0; prog=(110,110,130.8,98,116.5,116.5,138.6,146.8); op0,op1=at(6,2)-.05,at(7,1)-.03
    while q<k['sil2']-.05:
        u=min(1,q/k['out']) if q<k['out'] else .55; soft=.6 if at(1,1)<=q<at(2,0) else .7 if at(5,0)<=q<at(5,2) else 1.25 if at(7,1)<=q<k['out'] else .8; f=prog[(n//8)%8]*(1+.15*u)
        if op0<=q<op1: q+=.05; continue
        z=tt(.2); add(mus,q,np.tanh(2*np.sin(2*np.pi*f*z))*np.exp(-z*16),.8*soft)
        if n%2==0: z=tt(.22); add(mus,q,np.sin(2*np.pi*(54*z+1.6*np.exp(-z*30)))*np.exp(-z*16),2.6*soft)
        if n%4==2: z=tt(.15); add(mus,q,flt(noise(z),[900,6000],'band')*np.exp(-z*30),.8*soft)
        z=tt(.12); add(mus,q,np.sin(2*np.pi*f*(4,6,8,6,9.5,8,6,4.75)[n%8]*z)*np.exp(-z*26),(.6+.6*u)*soft); z=tt(.03); add(mus,q,flt(noise(z),7000,'high')*np.exp(-z*120),.7); q+=.225-.085*u; n+=1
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
    with wave.open('/tmp/r4/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r4/r.wav -af volume=12.1dB,alimiter=limit=.84:level=false:attack=3:release=60 -ar 48000 -ac 2 /tmp/r4/s.wav',shell=True,check=True); pickle.dump((T,tl,0,sub),open('/tmp/r4/t.pkl','wb')); print('length',round(T,1),sum(len(x[0].split()) for l in L for x in l),'words'); [print(i,round(p,2),round(q,2),s) for i,(p,q,s) in enumerate(tl)]
def cutlist(k):
    """(start, shot, mode): 'v' three poses, 'a' two poses in turn, 0 = still, number = moving pictures per second"""
    a=lambda n,i=0,f=0:k['at'](n,i,f)-(.04 if f==0 else 0)
    return [(0,'hook',8),(a(0,1),'hookm','a'),(a(0,1,.62),'hookmz','a'),(a(0,2),'hookd',0),
      (a(1),'wallw',0),(a(1,0,.27),'wall2',0),(a(1,1),'dance',0),(a(1,1,.5),'danceS',0),(a(1,2),'apart',0),(a(1,2,.55),'apartz',0),
      (a(2),'sheO',0),(a(2,1),'office','a'),(a(2,1,.36),'form',0),(a(2,1,.78),'sheOz',0),
      (a(3),'sco',0),(a(3,0,.6),'scoz',0),(a(3,1),'sly',0),(a(3,1,.6),'tape',0),(a(3,2),'tapez',0),
      (a(4),'carz',0),(a(4,1),'car',0),(a(4,1,.6),'high',0),(a(4,2),'noglass',0),(a(4,3),'two',0),(a(4,3,.55),'twoz',0),
      (a(5),'mumY',0),(a(5,1),'behind','a'),(a(5,2),'mumT','a'),(a(5,3),'mumz','v'),(a(5,3,.6),'lidc',7),
      (a(6),'arrive',5),(a(6,0,.45),'pass','a'),(a(6,1),'sweat','a'),(a(6,1,.45),'custom','a'),(a(6,2),'mumz','v'),(a(6,2,.6),'sweatz','a'),
      (a(7),'roll',5),(a(7,0,.65),'face',0),(a(7,1),'slal',9),(a(7,1,.62),'gshock',0),(a(7,2),'slal2',9),(a(7,2,.55),'slal',9),(a(7,3),'gpoint',0),(a(7,3,.40),'facez',0),(a(7,4),'pov',9),(a(7,5),'low',0),(k['sil1'],'still',0),
      (k['out'],'out',9),(a(8,1),'skid',0),(a(8,1,.45),'hug',0),(a(8,1,.72),'mumJ',0),
      (a(9),'wall2z',0),(a(9,1),'two2',0),(a(9,1,.5),'helt',0),(a(9,2),'run2',0),(a(9,2,.55),'gpoint',0),(a(9,3),'under',8),(a(9,3,.75),'ghead',0),
      (a(10),'gheadz',0),(a(10,0,.4),'bars',0),(a(10,1),'two2z',0),(k['sil2'],'two2q',0),(k['him'],'same',0),(k['at'](11,0,.55),'samez',0),(k['T'],'',0)]
ZM=dict(hookmz='hookm',wall2z='wall2',apartz='apart',sheOz='sheO',scoz='sco',tapez='tape',carz='car',twoz='two',sweatz='sweat',facez='face',gpointz='gpoint',gheadz='ghead',two2z='two2',two2q='two2')   # same picture, closer crop (video.py)
def st(t,k):
    C=cutlist(k); j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j]; d=C[j+1][0]-t0; u=t-t0
    if n=='still': return dict(sh='under',u=.5,i=0,z='still')
    if n in ZM: n0,z=ZM[n],dict(z=n)
    else: n0,z=n,{}
    if n=='slal': u_=.5*(j==[c[1] for c in C].index('slal')+3); n0='slal'
    if fps==0: return dict(z,sh=n0,u=0,i=0)
    if fps=='a': return dict(z,sh=n0,u=0,i=int(u*5)%2)
    if fps=='v': return dict(z,sh=n0,u=0,i=(0,1,0,2,1,2)[int(u*4.5)%6])
    cnt=max(1,int(d*fps)); i=min(cnt,int(u*fps)); v=i/cnt
    if n=='slal': v=.5*v+u_
    return dict(sh=n,u=round(min(1,v),4),i=0)
key=lambda d:hashlib.md5(json.dumps({q:v for q,v in d.items() if q!='z'},sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl,b,sub=pickle.load(open('/tmp/r4/t.pkl','rb')); k=times(tl,sub); k['T']=T; k['sub']=sub; return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(d['sh'],d['u'],d['i'])); S.render('/tmp/r4/part.jpg',720,6); os.rename('/tmp/r4/part.jpg',f'{FD}/{h}.jpg')
        if n%4==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); print(len({key(d) for d in plan()[3]}),'pictures')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
