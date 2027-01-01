"""python3 film.py audio | plan | frames [seconds]; then video.py sheet | render   (true story: New York, 30 September 1956 and 4 October 1958)"""
import sys,os,wave,subprocess,pickle,time
import numpy as np
from lines import *
FD=TMP+'/fr'; os.makedirs(FD,exist_ok=True); SR=44100
def wavw(f,a,sr):
    with wave.open(f,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def rd(f):
    with wave.open(f) as w: return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def audio():
    from scipy.signal import butter,sosfilt,fftconvolve
    D=pickle.load(open(TMP+'/takes.pkl','rb')); T=.06; sub=[]; ev=[]; rng=np.random.default_rng(4); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x); noise=lambda t:rng.normal(size=len(t))
    for cap,say,sp,g,p in L:
        a=D[say][1]; ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-500):ix[-1]+2000]; wavw(TMP+'/x.wav',a,24000); subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/x.wav -af atempo={sp*TEMPO},aresample={SR} {TMP}/y.wav',shell=True,check=True,timeout=60); a=rd(TMP+'/y.wav')
        a=flt(a,65,'high'); a=a+.15*flt(a,[110,240],'band')+.28*flt(a,3800,'high'); a/=np.sqrt((a**2).mean())/.13; a=np.tanh(a*1.3)/1.3*g; a[-900:]*=np.linspace(1,0,900); q=np.where(abs(a)>.03)[0]; ev.append((T,a)); sub.append((T,T+q[-1]/SR,cap)); T+=q[-1]/SR+p
    S=[p for p,_,_ in sub]; E=[q for _,q,_ in sub]; pop=S[25]+(E[25]-S[25])*.97; sil=E[24]+.10; END=E[25]+1.9; N=int((END+.3)*SR); x=np.arange(N)/SR; m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); at=lambda i,f:S[i]+(E[i]-S[i])*f
    def add(b,t,a,g=1.):
        i=int(t*SR); a=a[max(0,-i):]; i=max(0,i); a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    [add(m,t,a) for t,a in ev]
    env=lambda t,d,a=.3,b=.4:np.minimum(1,t/a)*np.minimum(1,np.maximum(0,d-t)/b)
    def boom(f=42,d=2.2): t=tt(d); return np.sin(2*np.pi*(f*t+3*np.exp(-t*7)))*np.exp(-t*2.4)
    def water(d,lo=180,hi=2600,w=.35): t=tt(d); return flt(noise(t),[lo,hi],'band')*(1-w+w*np.sin(2*np.pi*.9*t+np.sin(2.1*t)))*env(t,d)
    def rumble(d): t=tt(d); return (flt(noise(t),[28,120],'band')*2.5)*env(t,d)
    def groan(d=1.4,f=95): t=tt(d); p=2*np.pi*np.cumsum(f*(1+.25*np.sin(2*np.pi*.7*t)+.02*noise(t)))/SR; return flt(np.sign(np.sin(p))+.6*np.sign(np.sin(2.71*p)),[150,1400],'band')*env(t,d,.1,.5)
    def clang(f=420,g=6.,d=1.): t=tt(d); return sum(np.sin(2*np.pi*f*r*t)*w*np.exp(-t*g*(1+.4*i)) for i,(r,w) in enumerate(((1,1),(2.32,.7),(3.85,.5),(5.1,.3),(.51,.8))))
    def drumhit(): t=tt(.5); return (np.sin(2*np.pi*88*t)+.7*np.sin(2*np.pi*143*t)+.5*np.sin(2*np.pi*231*t))*np.exp(-t*11)+.4*flt(noise(t),[300,1800],'band')*np.exp(-t*35)
    def whoosh(d=.5): t=tt(d); return flt(noise(t),[300,3200],'band')*np.sin(np.pi*t/d)**2
    def splash(d=1.6): t=tt(d); return flt(noise(t),[250,7000],'band')*np.minimum(1,t/.03)*np.exp(-t*2.6)+.5*flt(noise(t),[60,400],'band')*np.exp(-t*4)
    def motor(d,f=72,g=1.): t=tt(d); p=2*np.pi*np.cumsum(f*(1+.03*np.sin(2*np.pi*3*t)))/SR; return np.tanh(flt(sum(np.sin(p*k)*a for k,a in((1,1),(2,.8),(3,.5),(5,.35)))+.3*noise(t),[50,1800],'band')*1.6)*env(t,d,.1,.2)*g
    def alarm(d): t=tt(d); return np.tanh(3*np.sin(2*np.pi*(640+180*np.sign(np.sin(2*np.pi*2.4*t)))*t))*env(t,d,.02,.1)
    def step(): t=tt(.16); return flt(noise(t),[150,2400],'band')*np.exp(-t*30)
    def rise(d): t=tt(d); return flt(noise(t),[300,4200],'band')*(t/d)**3
    def drip(): t=tt(.3); return np.sin(2*np.pi*(900*t+900*t*t))*np.exp(-t*24)
    def chord(fs,d=3.,g=1.): t=tt(d); return sum((np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)*np.exp(-2*t)) for f in fs)/len(fs)*np.minimum(1,t/.03)*np.exp(-t*g)
    def bird(): t=tt(.16); return np.sin(2*np.pi*(2900*t+2600*np.sin(2*np.pi*9*t)*.02))*np.sin(np.pi*t/.16)**2
    def suck(d=1.3): t=tt(d); p=2*np.pi*np.cumsum(150-90*t/d+22*np.sign(np.sin(2*np.pi*(6+5*t)*t)))/SR; return flt(np.sin(p)+.4*noise(t)*np.abs(np.sin(2*np.pi*(6+5*t)*t)),[70,900],'band')*env(t,d,.05,.3)
    def plane_(d,f0=92,f1=92,near=(1,1)): t=tt(d); u=t/d; f=f0+(f1-f0)*u; p=2*np.pi*np.cumsum(f)/SR; a=sum(np.sin(p*k+k)*w for k,w in((.5,.7),(1,1),(2,.8),(3,.55),(4,.4),(6,.25)))*(1+.35*np.sin(2*np.pi*11.5*t)); return np.tanh(flt(a+.35*noise(t),[55,2600],'band')*1.2)*(near[0]+(near[1]-near[0])*u)*env(t,d,.12,.2)
    def sputter(d): t=tt(d); return plane_(d,70,64)*(np.sin(2*np.pi*3.1*t)>-.55)
    def screech(d=.5,f=1750): t=tt(d); return flt(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.03*noise(t))-400*t/d)/SR))+.5*noise(t),[900,5000],'band')*env(t,d,.02,.2)
    def chirp(): return screech(.22,2100)
    def clink(): t=tt(.6); return (np.sin(2*np.pi*3150*t)+.6*np.sin(2*np.pi*4720*t))*np.exp(-t*12)
    def chatter(d): t=tt(d); return flt(noise(t),[260,1500],'band')*(.55+.45*np.sin(2*np.pi*3.7*t)*np.sin(2*np.pi*1.9*t+1))*env(t,d)
    def horn(d=.55,f=330): t=tt(d); return np.tanh(2*(np.sin(2*np.pi*f*t)+np.sin(2*np.pi*f*1.26*t)))*env(t,d,.02,.08)
    def gavel(): t=tt(.3); return np.sin(2*np.pi*310*t)*np.exp(-t*26)+.6*flt(noise(t),[500,3500],'band')*np.exp(-t*60)
    def scrape(d=.5): t=tt(d); return flt(noise(t),[1200,6500],'band')*(1+.6*np.sin(2*np.pi*37*t))*env(t,d,.02,.2)
    def siren(d): t=tt(d); return np.sin(2*np.pi*np.cumsum(620+260*np.sin(2*np.pi*.45*t-1.2))/SR)*env(t,d,.3,.5)
    def tick(f=2600): t=tt(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*120)
    def laugh(d=1.0):      # short cheerful murmur, no real voice
        t=tt(d); return chatter(d)*(np.sin(2*np.pi*5.2*t)>0)
    def crick(): t=tt(.35); return np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*28*t)>0)*np.sin(np.pi*t/.35)
    add(fx,0,boom(38),1.2); add(fx,0,plane_(E[2]+.15,104,88,(.8,1)),.62); add(fx,at(0,.55),whoosh(.9),.9); add(fx,S[1]-.05,boom(46,1.5),.9); add(fx,S[2]-.05,whoosh(.5),.5); add(fx,at(2,.55),whoosh(.7),.7)
    add(fx,S[3],siren(1.9),.03); [add(fx,S[3]+z,tick(),.3) for z in np.arange(.1,1.5,.5)]; add(fx,S[4]-.1,chatter(E[5]-S[4]+.3),.16); add(fx,at(4,.10),clink(),.25); add(fx,at(4,.62),clink(),.12); add(fx,at(5,.02),boom(50,1.),.7); [add(fx,at(5,.55)+z*.17,tick(3000),.35) for z in range(6)]
    [add(fx,S[6]+.1+z*.45,crick(),.05) for z in range(6)]; [add(fx,S[6]+.05+z*.26,step(),.45) for z in range(7)]; add(fx,at(6,.60),sputter(.7),.35); add(fx,at(6,.82),plane_(E[7]-at(6,.82)+.1,80,112,(.5,1)),.5); add(fx,S[7]-.02,whoosh(.6),.5)
    add(fx,S[8]-.1,plane_(E[9]-S[8]+.2,98,94,(.55,.4)),.42); add(fx,at(8,.52),boom(36,2.),1.1); add(fx,S[9],water(E[9]-S[9],120,700),.12)
    add(fx,S[10]-.05,plane_(S[13]-S[10],96,118,(.6,1.)),.55); add(fx,S[10]-.05,whoosh(.6),.5); add(fx,S[11]-.05,boom(44,1.6),1.); [add(fx,S[12]+z,whoosh(.45),.9) for z in(.0,.55,1.05,1.5)]; add(fx,S[12]-.03,boom(40,1.4),1.); add(fx,S[13]-.03,plane_(E[13]-S[13]+.12,112,76,(1,.5)),.5); add(fx,S[13],rise(E[13]-S[13]+.1),.5)
    add(fx,S[14]-.10,chirp(),.45); add(fx,S[14]+.06,chirp(),.35); add(fx,S[14]-.08,boom(54,1.),1.); add(fx,S[14],plane_(1.5,70,38,(.8,.3)),.4); add(fx,at(14,.25),chord((261.6,329.6,392,523.3),2.4,1.2),.30)
    add(fx,S[15]-.3,siren(2.2),.05); add(fx,S[15]-.03,boom(50,1.),.7); add(fx,at(15,.55),whoosh(.4),.4); add(fx,at(16,.72),clink(),.16); add(fx,at(16,.72),tick(1800),.4); t=tt(.3); add(fx,at(16,.78),np.sin(2*np.pi*2093*t)*np.exp(-t*12)+np.sin(2*np.pi*2637*np.maximum(0,t-.07))*np.exp(-t*9),.18)
    add(fx,S[18]-.08,boom(36,2.2),1.3); add(fx,S[18]-.05,plane_(S[21]-S[18],112,90,(.8,1.)),.65); add(fx,at(18,.55),whoosh(.8),.9); add(fx,S[19]-.05,horn(.5),.13); add(fx,at(19,.10),scrape(.6),.75); add(fx,at(19,.12),screech(.7),.22); add(fx,at(19,.2),boom(48,1.2),1.1); add(fx,S[20]-.05,whoosh(.5),.7); add(fx,at(20,.5),step(),.9); add(fx,at(20,.35),horn(.4,262),.10); add(fx,at(20,.55),chirp(),.3); add(fx,at(20,.75),chirp(),.4)
    [add(fx,S[21]+z*.17,step(),.75) for z in range(9)]; add(fx,at(21,.60),boom(44,1.6),1.); add(fx,S[21]+.2,siren(2.4),.045); add(fx,S[22]+.02,gavel(),1.1); add(fx,at(22,.25),gavel(),.9); add(fx,at(22,.55),clang(210,4.,1.4),.45); add(fx,at(22,.55),boom(42,1.4),.9)
    add(fx,S[23]-.1,chatter(E[24]-S[23]+.15),.13); add(fx,at(24,.35),clink(),.10); add(fx,at(25,.60),laugh(.9),.30); add(fx,S[25]-.06,boom(40,1.8),1.0); add(fx,pop,boom(34,2.6),1.7); add(fx,pop,chirp(),.35); add(fx,pop,chord((130.8,196,261.6,329.6,392),2.4,.9),.36); add(fx,pop-.4,plane_(1.7,80,40,(.5,.3)),.40)
    # music: walking jazzy bass with brushes; faster towards the landing; stops for the big moments
    HOLD=[(E[13]-.15,S[14]+.05),(E[17]+.02,S[18]-.06),(sil,S[25]-.06)]; q=0.; n=0; prog=(55,65.4,73.4,82.4,87.3,82.4,73.4,65.4, 55,61.7,65.4,69.3,73.4,69.3,65.4,58.3)
    while q<END-.45:
        land=S[13]; u=min(1,q/land) if q<land else (.35 if q<S[18] else .95 if q<S[22] else .2); tense=S[9]<=q<S[14] or S[18]<=q<S[22]; f=prog[n%16]
        if not any(a<=q<b for a,b in HOLD) and not pop-.05<q<pop+.3:
            z=tt(.30); add(mus,q,(np.sin(2*np.pi*2*f*z)+.45*np.sin(4*np.pi*2*f*z)+.2*np.sin(6*np.pi*2*f*z))*np.exp(-z*8)*np.minimum(1,z/.004),.85)
            if n%2: add(mus,q,flt(noise(tt(.12)),[2500,9000],'band')*np.exp(-tt(.12)*32),.5); add(mus,q+(.30-.08*u)*.66,flt(noise(tt(.08)),[4000,11000],'band')*np.exp(-tt(.08)*50),.30)
            if tense or u>.8: add(mus,q,np.sin(2*np.pi*(52*z+1.6*np.exp(-z*30)))*np.exp(-z*14),1.9); z=tt(.10); add(mus,q,np.sin(2*np.pi*f*(8,9.5,12,9.5)[n%4]*z)*np.exp(-z*28),.35+.3*u)
            elif n%8 in(3,6): z=tt(.28); add(mus,q,sum(np.sign(np.sin(2*np.pi*f*r_*z))*.25+np.sin(2*np.pi*f*r_*z) for r_ in(4,4.76,7.13))*np.exp(-z*11),.20)
        q+=.30-.10*u; n+=1
    gate=np.ones(N); gate[((x>sil)&(x<S[25]-.07))|((x>E[13]+.12)&(x<S[14]-.12))]=0; gate=np.convolve(gate,np.ones(900)/900,'same'); duck=np.zeros(N)
    for p,q,_ in sub: duck[int(max(0,p-.04)*SR):int(q*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.58*(c[w:]-c[:-w])/w; ir=noise(tt(.7))*np.exp(-tt(.7)*8); ir/=np.sqrt((ir**2).sum())
    fx=(fx+.10*fftconvolve(fx,ir)[:N])*duck*gate; mus=mus*duck*gate; v_=np.tanh(m*1.2)/1.05; wet=fftconvolve(v_,ir)[:N]; cave=np.convolve(((x>S[10])&(x<E[14])).astype(float),np.ones(4000)/4000,'same'); mix=v_+(.02+.035*cave)*wet+.24*np.tanh(fx)+.095*mus; mix*=.9/abs(mix).max(); mix[-9000:]*=np.linspace(1,0,9000); wavw(TMP+'/r.wav',mix,SR)
    subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/r.wav -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -ac 2 {TMP}/s.wav',shell=True,check=True,timeout=60); pickle.dump(dict(sub=sub,pop=pop,sil=sil,END=END),open(TMP+'/t.pkl','wb')); print('length',round(END,1),sum(len(l[1].split()) for l in L),'words'); [print(i,round(p,2),round(q,2),c) for i,(p,q,c) in enumerate(sub)]
def plan():
    """(start, shot, pictures per second (0 = still), u from, u to, zoom variant)"""
    k=pickle.load(open(TMP+'/t.pkl','rb')); S=[a for a,_,_ in k['sub']]; E=[b for _,b,_ in k['sub']]; at=lambda i,f:S[i]+(E[i]-S[i])*f; c=lambda i:S[i]-.07
    C=[(0,'hook',5,0,1),(at(0,.52),'hookb',5,0,1),(c(1),'drunk',0,0,0),(c(2),'truth',4,0,1),
     (c(3),'bar',0,0,0),(at(3,.50),'clock',0,0,0),(c(4),'toast',0,0,0),(at(4,.48),'bet',0,0,0),(c(5),'betc',0,0,0),(at(5,.55),'clock',0,0,0,'z'),
     (c(6),'sneak',4,0,1),(at(6,.44),'shh',0,0,0),(at(6,.74),'takeoff',3.5,0,1),(c(7),'takeoff',0,1,0),(at(7,.45),'city2',1.8,0,1),
     (c(8),'city',1.8,0,1),(at(8,.48),'field',1.8,0,1),(at(8,.80),'puz',0,0,0),(c(9),'city2',1.8,.3,1),(at(9,.42),'puzz',0,0,0,'z'),(at(9,.72),'city',0,1,0,'z'),
     (c(10),'neon',0,0,0),(at(10,.5),'pov',3.2,0,1),(c(11),'wide',2.6,0,1),(at(11,.55),'grit',0,0,0),(c(12),'post',4.5,0,1),(at(12,.50),'roofs',4.5,0,1),(c(13),'pov2',3.2,0,1),(at(13,.62),'grit',0,0,0,'z'),(E[13]+.06,'wheel',0,0,0),
     (c(14),'land',4,0,1),(at(14,.72),'proud',0,0,0),(c(15),'cop',0,0,0),(at(15,.50),'cop2',0,0,0),(c(16),'owner',0,0,0),(at(16,.45),'pay',0,0,0),(c(17),'inno',0,0,0),(E[17]-.02,'inno',0,0,0,'z'),
     (c(18),'again',4,0,1),(c(19),'skid',5,0,1),(at(19,.60),'motor',0,0,0),(c(20),'jump',5,0,1),(at(20,.55),'jumpf',0,0,0),(c(21),'run',6,0,1),(at(21,.60),'itshim',0,0,0),
     (c(22),'judge',3.2,0,1),(at(22,.50),'cell',0,0,0),(c(23),'cellz',0,0,0,'z'),(c(24),'tell',2.2,0,1),(at(24,.38),'doubt',0,0,0),(at(24,.68),'tellc',0,0,0),(k['sil']-.02,'doubt',0,0,0,'z'),
     (c(25),'dlaugh',0,0,0),(at(25,.55),'hurt',0,0,0),(k['pop'],'tada',0,0,0),(k['pop']+1.0,'tada',0,0,0,'z'),(k['END'],'',0,0,0)]
    return k,[x if len(x)>5 else (*x,'') for x in C]
def pic(C,j,u):      # shot and time inside it -> picture name and u
    c=C[j]; n,fps,a,b=c[1:5]
    if fps==0: return {'puzz':'puz','cellz':'cell'}.get(n,n),a
    cnt=max(1,int(round((C[j+1][0]-c[0])*fps))); dbl=n in DBL and cnt>1; fps=(2*cnt-1)/(C[j+1][0]-c[0]) if dbl else fps; cnt=2*cnt-1 if dbl else cnt; i=min(cnt-1,int(u*fps+1e-6))
    if n in('puzz','cellz'): return n[:-1],a
    if n in('judge','tell'): return n,float(i%2)
    return n,round(a+(b-a)*(i/(cnt-1) if cnt>1 else .5),3)
DBL={'hook','hookb','takeoff','post','roofs','land','skid'}      # fast planes: twice as many pictures
name=lambda p:f'{p[0]}_{p[1]:.3f}'
def pics():
    k,C=plan(); o=[]
    for j in range(len(C)-1): o+=[pic(C,j,i/60) for i in range(int((C[j+1][0]-C[j][0])*60)+1)]
    return list(dict.fromkeys(o))
BIG={'drunk','toast','bet','betc','clock','shh','puz','grit','cop','cop2','owner','pay','inno','motor','jumpf','itshim','judge','cell','tell','tellc','doubt','dlaugh','hurt','tada','proud','bar','wheel','neon'}
def frames(limit):
    P=pics(); todo=[p for p in P if not os.path.exists(f'{FD}/{name(p)}.jpg')]; print(len(P),'pictures,',len(todo),'to do',flush=True); t0=time.time(); import scene as S; from shots import shot
    todo.sort(key=lambda p:P.index(p)%3 if P.index(p)>12 else -1)
    for n,p in enumerate(todo):
        if time.time()-t0>limit: break
        S.go(**shot(*p)); b=p[0] in BIG; S.render(TMP+'/part.jpg',*((684,10) if b else (576,7))); os.rename(TMP+'/part.jpg',f'{FD}/{name(p)}.jpg')
        if n%5==0: print(n,p,round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{name(p)}.jpg') for p in P),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio()
    if sys.argv[1] in('audio','plan'): print(len(pics()),'pictures',len(plan()[1])-1,'cuts')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
