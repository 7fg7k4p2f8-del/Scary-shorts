"""python3 film.py audio | frames [seconds]   (true story: the man who mailed himself home). Then video.py still .. | render"""
import sys,os,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
from shots import shot
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='the-man-in-the-box'; HOOK='THERE IS A MAN IN HERE'
VO=('am_puck',.5,'am_liam',.5)      # bright, cheeky and fast
L=[[("There is a man inside this box!",1.14,1.15,.10),("And it's about to fly across the world!",1.17,1.1,.12),("Yes, this is a true story!",1.1,1.,.16)],
[("London, 1964.",1.06,.92,.1),("A young Australian athlete is broke. His wallet was stolen!",1.17,1.,.1),("And his daughter's birthday is coming!",1.15,1.05,.16)],
[("A plane ticket? No chance!",1.16,1.05,.1),("But freight... can be paid on arrival.",1.06,.92,.14),("So he mails himself home. As a box of paint!",1.16,1.12,.18)],
[("A friend helps him in. The lid goes down.",1.1,.92,.14),("Then, fog. The flight is delayed!",1.14,1.05,.1),("He waits in the dark, for almost a whole day!",1.12,.98,.2)],
[("Finally, they take off!",1.14,1.1,.1),("He climbs out, to pee in a can.",1.12,.95,.14),("Suddenly, the plane starts to drop!",1.18,1.15,.08),("He dives back into the box... and leaves the can on top!",1.18,1.1,.2)],
[("Paris. Workers open the door.",1.08,.92,.12),("They see the can...",1.0,.9,.35),("and blame the workers in London!",1.14,1.1,.2)],
[("Next stop, India. Burning sun!",1.1,1.,.1),("They leave his box on the runway. Upside down!",1.14,1.15,.12),("For four hours!",1.06,1.1,.18),("If he screams, he's caught. If he doesn't... he could die.",1.04,.98,.7)],
[("He doesn't make a sound.",.98,.86,.4),("Then, the box moves.",1.04,.92,.14),("More hours. More darkness.",1.06,.92,.16),("And then, he hears men. Swearing... in Australian!",1.12,1.1,.14)],
[("He made it!",1.1,1.25,.12),("Well, almost. He's stuck in a warehouse!",1.15,1.05,.12),("So he drinks a beer, cuts a hole in the wall, puts on a suit,",1.17,1.05,.06),("and hitchhikes home! Just in time for the birthday!",1.17,1.15,.18)],
[("His wife doesn't believe a word.",1.1,.95,.12),("But he forgot to call his worried friend!",1.16,1.08,.08),("So the friend tells the newspapers!",1.16,1.1,.1),("And now the airline wants its money!",1.14,1.12,.2)],
[("So what did he pay, to fly across the world?",1.02,.95,1.0)],
[("Nothing!",1.0,1.3,1.5)]]
def times(tl,sub):
    q={}; cnt={}
    for p,e,s,n in sub: i=cnt.get(n,0); cnt[n]=i+1; q[n,i]=(p,e)
    at=lambda n,i,f=0:q[n,i][0]+(q[n,i][1]-q[n,i][0])*f
    return dict(at=at,T=tl[-1][1],sil1=at(6,3,1)+.02,out=at(7,0)-.02,sil2=at(10,0,1)+.05,him=at(11,0)-.04)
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
    add(fx,0,boom(),1.1); add(fx,.02,knock(),1.0); add(fx,.22,knock(170),1.0); add(fx,at(0,1)-.1,roar(at(0,2)-at(0,1)+.3),.9); add(fx,at(0,2)-.05,thud(),.8)
    add(fx,at(1,0)-.1,wind(1.6),.2); add(fx,at(1,1,.62),page(),.5); add(fx,at(1,1,.72),thud(),.6); add(fx,at(1,2)-.1,whoosh(.4),.4); add(fx,at(1,2,.6),clink(1900,6),.12)
    add(fx,at(2,0)-.05,thud(),.7); add(fx,at(2,1,.1),clink(2400,6),.14); add(fx,at(2,1,.7),clink(2900,6),.12); add(fx,at(2,2)-.1,whoosh(.4),.4); add(fx,at(2,2,.62),thud(),1.3); add(fx,at(2,2,.62),knock(150),.9)
    for z in(.15,.45): add(fx,at(3,0,z),knock(210),.7)
    add(fx,at(3,0,.95),thud(),1.3); add(fx,at(3,0,.95),knock(130),1.2); add(fx,at(3,1)-.05,wind(at(3,2)-at(3,1)+.2),.4); q=at(3,2)
    while q<at(3,2,1): t=tt(.05); add(fx,q,np.sin(2*np.pi*2300*t)*np.exp(-t*90),.35); q+=.33
    add(fx,at(4,0)-.15,roar(at(5,0)-at(4,0)+.05),.85); add(fx,at(4,1,.25),knock(230),.6); add(fx,at(4,1,.85),clink(1700,8),.18)
    d=at(4,3)-at(4,2); t=tt(d); add(fx,at(4,2),np.sin(2*np.pi*(900*t-190*t*t))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1),.12); add(fx,at(4,2)-.03,boom(42,1.4),1.2)
    for i in range(6): add(fx,at(4,2,.4)+i*.17,knock(120+30*(i%3)),.5)
    add(fx,at(4,3,.35),thud(),1.2); add(fx,at(4,3,.35),knock(140),1.); add(fx,at(4,3,.90),clink(1500,5),.32)
    t=tt(.7); add(fx,at(5,0,.35),np.sin(2*np.pi*np.cumsum(300+160*t+30*np.sin(60*t))/SR)*np.sin(np.pi*t/.7)*(.5+.5*np.sin(2*np.pi*38*t)),.10); add(fx,at(5,0,.95),thud(),.8); add(fx,at(5,1,.8),clink(1500,5),.28); add(fx,at(5,1,1)+.03,boom(48,.8),.7); add(fx,at(5,2),grumble(at(6,0)-at(5,2)-.15,120),.25)
    d=k['sil1']-at(6,0); t=tt(d); add(fx,at(6,0)-.05,flt(noise(t),[3800,6800],'band')*(.5+.5*np.sin(2*np.pi*17*t))*(.7+.3*np.sin(2*np.pi*.7*t))*np.minimum(1,t/.3),.16)
    for z,g_ in((.25,.8),(.5,.9),(.86,1.5)): add(fx,at(6,1,z),thud(),g_); add(fx,at(6,1,z),knock(140),g_*.8)
    add(fx,at(6,1,.86),boom(40,1.8),1.2); add(fx,at(6,2)-.05,boom(38,1.2),.8)
    t=tt(.8); add(fx,at(7,1,.3),flt(noise(t),[200,900],'band')*np.sin(np.pi*t/.8)*(.5+.5*np.sin(2*np.pi*11*t)),.7); add(fx,at(7,1,.75),knock(),.9); add(fx,at(7,2)-.1,hum(at(7,3)-at(7,2)+.1),.35); add(fx,at(7,3,.35),grumble(at(8,0)-at(7,3,.35)-.05,115),.42); add(fx,at(7,3,.55),grumble(.9,165),.3)
    add(fx,at(8,0)-.04,boom(50,1.6),1.1); add(fx,at(8,0),chord((261.6,329.6,392,523.3),1.8,1.8),.10); add(fx,at(8,1,.4),thud(),1.1); [add(fx,at(8,1,.55)+z,clink(1300,16),.18) for z in(0,.13,.26)]
    add(fx,at(8,2,.10),pop(),.6); [add(fx,at(8,2,.30)+i*.2,saw(),.5) for i in range(4)]; add(fx,at(8,2,.68),thud(),.8); add(fx,at(8,3)-.1,whoosh(.4),.5); t=tt(1.5); add(fx,at(8,3),flt(np.sign(np.sin(2*np.pi*(46*t+7*t*t))),320,'low')*np.sin(np.pi*t/1.5),.35)
    [add(fx,at(8,3,.18)+z,sum(np.sin(2*np.pi*f_*tt(.18)) for f_ in(392,494))*np.minimum(1,tt(.18)/.01)*np.minimum(1,(.18-tt(.18))/.02),.07) for z in(0,.24)]; add(fx,at(8,3,.75),chord((392,493.9,587.3,784),1.4,2.4),.09)
    add(fx,at(9,0,.5),knock(160),.6); t=tt(.75); [add(fx,at(9,1)-.03+z,(np.sin(2*np.pi*1180*t)+np.sin(2*np.pi*1420*t))*(.5+.5*np.sign(np.sin(2*np.pi*22*t)))*np.minimum(1,(.75-t)/.05),.06) for z in(0,1.0)]
    add(fx,at(9,2)-.02,whoosh(.6),.7); add(fx,at(9,2)+.62,thud(),1.); add(fx,at(9,3)-.04,boom(44,1.4),1.); add(fx,at(9,3,.6),thud(),1.2); add(fx,at(9,3,.95),thud(),1.)
    add(fx,k['him'],boom(50,1.8),1.3); add(fx,k['him'],chord((130.8,196,261.6,329.6,392),3.2),.11); add(fx,k['him']+.42,clink(2093,4),.3); add(fx,k['him']+.50,clink(2637,4),.3); add(fx,k['him']+.40,thud(),.8)
    SILS=((k['sil1'],k['out']),(k['sil2'],k['him']))
    # music: ticking pulse that climbs and gets faster; heartbeat alone during the operation; playful bounce at the end
    q=0; n=0; prog=(110,110,130.8,98,116.5,116.5,138.6,146.8); op0,op1=at(6,2)-.05,at(7,1)
    while q<k['sil2']-.05:
        u=q/k['sil2']; soft=.7 if at(1,0)<=q<at(2,0) else .55 if at(3,2)<=q<at(4,0) or at(5,0)<=q<at(5,2) else .5 if at(7,1)<=q<at(8,0) else .6 if at(10,0)-.1<=q else 1; f=prog[(n//8)%8]*(1+.15*u)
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
    return [(0,'hook',0),(a(0,0,.5),'face','v'),(a(0,1),'load',6),(a(0,2),'waitz','a'),
      (a(1),'london',0),(a(1,1),'broke',0),(a(1,1,.52),'brokez',0),(a(1,2),'cal',0),(a(2),'fare',0),(a(2,0,.6),'brokez',0),(a(2,1),'idea',0),(a(2,2),'label',0),(a(2,2,.45),'labelz',0),
      (a(3),'seal',5),(a(3,1),'fog',0),(a(3,1,.6),'fogz',0),(a(3,2),'wait','a'),(a(3,2,.5),'waitz','a'),
      (a(4),'fly',7),(a(4,1),'peek','a'),(a(4,1,.5),'pee',0),(a(4,2),'drop','a'),(a(4,2,.5),'dropx',8),(a(4,3),'drop','a'),(a(4,3,.32),'hush',0),(a(4,3,.62),'can',0),
      (a(5),'paris',0),(a(5,1),'canz',0),(a(5,1,.8),'parisz',0),(a(5,2),'blame',0),(a(5,2,.55),'hush',0),
      (a(6),'heat0',0),(a(6,1),'dump',8),(a(6,1,1)+.04,'flip',0),(a(6,2),'leave',5),(a(6,3),'flipz','v'),(a(6,3,.52),'heat',0),(k['sil1'],'flipzz',0),
      (a(7,1),'load2',6),(a(7,2),'wait','a'),(a(7,3),'listen',0),(a(7,3,.38),'aussie','a'),(a(7,3,.70),'aussiez','a'),
      (a(8),'win',0),(a(8,1),'winz',0),(a(8,1,.38),'stuck',0),(a(8,2),'beer0',0),(a(8,2,.17),'beer1',0),(a(8,2,.30),'hole',0),(a(8,2,.72),'holez',0),(a(8,3),'road',6),(a(8,3,.52),'home',0),
      (a(9),'homez',0),(a(9,0,.6),'homey',0),(a(9,1),'phone','a'),(a(9,2),'news',9),(a(9,2)+.75,'news1',0),(a(9,3),'boss','a'),(a(9,3,.62),'bill',0),(a(10),'think',0),(a(10,0,.55),'labelq',0),(k['sil2'],'thinkz',0),
      (k['him'],'end',0),(k['him']+.42,'nil',0),(k['him']+1.05,'endz',0),(k['T'],'',0)]
ZM=dict(labelz='label',labelq='fog',fogz='fog',canz='can',winz='win',holez='hole',homey='home',thinkz='think')   # same picture, closer crop (video.py)
def st(t,k):
    C=cutlist(k); j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j]; d=C[j+1][0]-t0; u=t-t0
    if n=='news1': return dict(sh='news',u=1.,i=0)
    if n in('beer0','beer1'): return dict(sh='beer',u=0,i=int(n[-1]))
    if n in ZM: return dict(sh=ZM[n],u=0,i=0,z=n)
    if fps==0: return dict(sh=n,u=0,i=0)
    if fps=='a': return dict(sh=n,u=0,i=int(u*5)%2)
    if fps=='v': return dict(sh=n,u=0,i=(0,1,0,2,1,2)[int(u*4.5)%6])
    if n=='news': d=.7
    if n=='dump': d=k['at'](6,1,.9)-t0
    cnt=max(1,int(d*fps)); i=min(cnt,int(u*fps)); return dict(sh=n,u=round(min(1,i/cnt),4),i=i%4)
key=lambda d:hashlib.md5(json.dumps({q:v for q,v in d.items() if q!='z'},sort_keys=True).encode()).hexdigest()[:12]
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
