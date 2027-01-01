"""python3 film.py audio | plan | frames [seconds]; then video.py sheet | render   (true story: Lake Peigneur, Louisiana, 20 November 1980)"""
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
    S=[p for p,_,_ in sub]; E=[q for _,q,_ in sub]; pop=S[23]-.45; END=E[23]+1.1; N=int((END+.3)*SR); x=np.arange(N)/SR; m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); at=lambda i,f:S[i]+(E[i]-S[i])*f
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
    add(fx,0,boom(38),1.2); add(fx,0,water(E[2]+.1,120,3200),.55); add(fx,0,rumble(E[2]),.5); add(fx,.1,groan(1.2,80),.10); add(fx,S[1]-.05,boom(46,1.5),.7); add(fx,S[2]-.05,whoosh(.4),.3)
    add(fx,S[3]-.1,water(E[4]-S[3]+.2,300,1500),.10); [add(fx,S[3]+z,bird(),.10) for z in(.2,.45,1.2,2.2)]; add(fx,S[3],motor(at(3,.72)-S[3],58),.13); add(fx,at(3,.74),clang(300,4),.30); add(fx,at(3,.74),boom(50,1.),.8); [add(fx,at(4,z),groan(.6,120),.10) for z in(0,.45)]; add(fx,at(4,.6),clang(520,9),.16)
    add(fx,S[5]-.08,groan(1.9,70),.22); add(fx,S[5]-.08,rumble(2.2),.7); add(fx,at(5,.4),clang(350,5),.2); add(fx,at(5,.75),clang(610,7),.15); add(fx,S[6]-.05,motor(at(6,.34)-S[6],96),.30); add(fx,S[6]-.05,splash(1.5),.3); add(fx,at(6,.36),groan(2.2,62),.20); add(fx,at(6,.72),splash(2.2),.75); add(fx,at(6,.78),boom(36,2),1.1); add(fx,S[6],water(E[6]-S[6]+.3),.18)
    add(fx,E[7]-.05,suck(.55),.0); add(fx,S[8]-.05,whoosh(.4),.3); add(fx,S[9]-.08,boom(34,2.2),1.2); add(fx,S[9],whoosh(1.2),.35); add(fx,S[9],rumble(E[9]-S[9]),.35); add(fx,at(10,.1),clang(250,4),.3); add(fx,at(10,.1),splash(2.0),.8); add(fx,S[10]-.05,water(E[10]-S[10]+.2,120,4200),.5); add(fx,S[10]-.05,boom(40,2.),1.1)
    [add(fx,S[11]+z,drip(),.16) for z in(.1,.9,1.6)]; [add(fx,at(11,.55)+z*.34,drumhit(),.35+.16*z) for z in range(5)]; add(fx,S[12]-.05,boom(44,1.6),1.1); [add(fx,S[12]+z,drumhit(),.8) for z in(.05,.3,.62,1.,1.35)]; add(fx,S[12]-.1,water(S[14]-S[12],90,2600),.42); add(fx,S[13]+.05,alarm(1.5),.045); add(fx,at(13,.35),clang(330,5),.25); [add(fx,S[13]+.15+z*.2,step(),.35) for z in range(8)]; add(fx,at(13,.55),clang(480,7),.25); add(fx,at(13,.9),boom(48,1.),.6)
    add(fx,S[14]-.05,boom(36,1.8),.7); [add(fx,S[14]+.3+z*.55,clang(900,14,.4),.10) for z in range(3)]; add(fx,S[15]-.1,motor(E[15]-S[15]+.25,84),.34); add(fx,S[15]-.05,water(E[15]-S[15]+.2,200,5000),.30); add(fx,S[15],splash(1.2),.3)
    add(fx,S[16]-.06,boom(40,2.),1.2); add(fx,S[16]-.06,water(S[18]-S[16],90,3400),.62); add(fx,S[16],rumble(S[18]-S[16]),.6); add(fx,at(16,.35),groan(1.,140),.14); add(fx,at(16,.55),splash(1.4),.5); add(fx,at(16,.75),clang(190,3.5),.35); add(fx,at(16,.8),groan(1.3,60),.2); add(fx,at(17,.55),boom(34,2.4),1.2); add(fx,at(17,.5),water(E[17]-at(17,.5)+.3,60,5000),.6)
    add(fx,S[18]-.05,suck(1.5),.42); [add(fx,S[18]+z,drip(),.14) for z in(1.7,2.3)]; add(fx,S[19]-.25,boom(33,2.),.8); [add(fx,S[19]+z,drip(),.2) for z in(-.2,.5,1.0,1.3)]
    add(fx,S[20]-.05,chord((261.6,329.6,392,523.3),2.6,1.1),.30); add(fx,S[20]-.05,boom(52,1.2),.8); t=tt(1.8); ch=flt(noise(t),[500,2600],'band')*(.6+.4*np.sin(2*np.pi*5*t)*np.sin(2*np.pi*3.1*t))*env(t,1.8,.15,.6); add(fx,S[20],ch,.16)
    add(fx,S[21]-.1,whoosh(.5),.25); add(fx,S[22]-.1,water(E[22]-S[22]+.05,300,1400),.07); [add(fx,S[22]+z,bird(),.08) for z in(.3,.6,1.5)]
    for z,g in((0,1.5),(.62,1.0),(1.0,1.0)): add(fx,pop+z,splash(2.2),g*.9); add(fx,pop+z,boom(44-3*z,2.2),g*1.2); add(fx,pop+z+.02,clang(150,3.,1.6),.25*g)
    t=tt(.25); add(fx,pop-.02,np.sin(2*np.pi*(180*t+1900*t*t))*np.exp(-t*12),.8); add(fx,pop+.05,chord((130.8,196,261.6,329.6,392),3.2,.7),.34); add(fx,pop+1.2,water(END-pop-1.2,200,2500),.2)
    # music: low pulse with ticking that gets faster; halts for the questions and the silence before the last surprise
    sil=E[22]+.12; HOLD=[(E[7]+.05,S[9]-.1),(E[18]+.1,S[20]-.06),(sil,pop)]; q=0.; n=0; prog=(55,55,65.4,49,58.3,58.3,69.3,61.7)
    while q<sil-.03:
        u=min(1,q/S[18]) if q<S[18] else .35; soft=.55 if S[3]<=q<S[5] or S[11]<=q<S[12] or S[21]<=q else 1.; f=prog[(n//8)%8]*(1+.12*u)
        if not any(a<=q<b for a,b in HOLD):
            z=tt(.24); add(mus,q,np.tanh(2.2*np.sin(2*np.pi*2*f*z))*np.exp(-z*13),.55*soft)
            if n%2==0: add(mus,q,np.sin(2*np.pi*(52*z+1.6*np.exp(-z*30)))*np.exp(-z*14),1.9*soft)
            if n%4==2: add(mus,q,flt(noise(tt(.15)),[900,6000],'band')*np.exp(-tt(.15)*30),.55*soft)
            z=tt(.12); add(mus,q,np.sin(2*np.pi*f*(8,12,16,12,19,16,12,9.5)[n%8]*z)*np.exp(-z*26),(.22+.36*u)*soft); z=tt(.03); add(mus,q,flt(noise(z),7000,'high')*np.exp(-z*120),.5)
        q+=.235-.075*u; n+=1
    for a,b in HOLD[:2]:
        h=a+.05
        while h<b-.2: z=tt(.3); add(mus,h,np.sin(2*np.pi*(50*z+1.5*np.exp(-z*30)))*np.exp(-z*13),2.6); add(mus,h+.19,np.sin(2*np.pi*(46*z+1.5*np.exp(-z*30)))*np.exp(-z*13),1.8); h+=.62
    q=pop+.25; n=0
    while q<END-.35: c=((261.6,329.6,392),(196,246.9,293.7),(220,261.6,329.6),(174.6,220,261.6))[(n//4)%4]; z=tt(.35); add(mus,q,sum(np.sin(4*np.pi*g*z) for g in c)*np.exp(-z*9)*.4 if n%2 else 1.4*np.sin(np.pi*c[0]*z)*np.exp(-z*7),.8); q+=.19; n+=1
    gate=np.ones(N); gate[(x>sil)&(x<pop-.03)]=0; gate=np.convolve(gate,np.ones(900)/900,'same'); duck=np.zeros(N)
    for p,q,_ in sub: duck[int(max(0,p-.04)*SR):int(q*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.58*(c[w:]-c[:-w])/w; ir=noise(tt(.7))*np.exp(-tt(.7)*8); ir/=np.sqrt((ir**2).sum())
    fx=(fx+.10*fftconvolve(fx,ir)[:N])*duck*gate; mus=mus*duck*gate; v_=np.tanh(m*1.2)/1.05; wet=fftconvolve(v_,ir)[:N]; cave=np.convolve(((x>S[9])&(x<E[15])).astype(float),np.ones(4000)/4000,'same'); mix=v_+(.02+.035*cave)*wet+.24*np.tanh(fx)+.095*mus; mix*=.9/abs(mix).max(); mix[-9000:]*=np.linspace(1,0,9000); wavw(TMP+'/r.wav',mix,SR)
    subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/r.wav -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -ac 2 {TMP}/s.wav',shell=True,check=True,timeout=60); pickle.dump(dict(sub=sub,pop=pop,sil=sil,END=END),open(TMP+'/t.pkl','wb')); print('length',round(END,1),sum(len(l[1].split()) for l in L),'words'); [print(i,round(p,2),round(q,2),c) for i,(p,q,c) in enumerate(sub)]
def plan():
    """(start, shot, pictures per second (0 = still), u from, u to, zoom variant)"""
    k=pickle.load(open(TMP+'/t.pkl','rb')); S=[a for a,_,_ in k['sub']]; E=[b for _,b,_ in k['sub']]; at=lambda i,f:S[i]+(E[i]-S[i])*f; c=lambda i:S[i]-.07
    C=[(0,'hook',3.5,0,.44),(at(0,.72),'hookb',5,0,.36),(c(1),'cut',0,.72,0),(at(1,.55),'flee',4,.4,.9),(c(2),'deep',2,0,.5),
     (c(3),'calm',0,0,0),(at(3,.42),'stuck',0,0,0),(at(3,.72),'strain',0,0,0),(c(4),'pull',2.5,0,1),(at(4,.55),'strain',0,0,0,'z'),(c(5),'tiltf',3,0,1),(at(5,.55),'tilt',4,0,1),
     (c(6),'boat',4,0,1),(at(6,.36),'sink',5.5,0,.45),(at(6,.60),'watch',0,0,0),(at(6,.76),'sink',5.5,.5,1),(c(7),'ten',0,0,0),(at(7,.55),'watch',0,0,0,'z'),(c(8),'ten',0,0,0,'z'),
     (c(9),'cut',3.5,0,.95),(at(9,.97),'cutin',0,0,0),(c(10)+.1,'jet',3.5,0,1),
     (c(11),'dark',0,0,0),(at(11,.45),'listen',0,0,0),(c(12),'elshock',0,0,0),(at(12,.22),'river',4,0,1),(at(12,.70),'riverel',0,.6,0),
     (c(13),'shout',6,0,1),(at(13,.20),'flee',6,0,1),(at(13,.50),'lift',0,0,0),(at(13,.78),'lift',0,0,0,'z'),
     (c(14),'four',0,0,0),(at(14,.5),'four',0,0,0,'z'),(c(15),'jeep',4,0,1),(at(15,.45),'jeepc',0,0,0),(at(15,.72),'dazz',0,0,0),
     (c(16),'throat',3.5,0,.34),(at(16,.38),'truck',5.5,0,1),(at(16,.68),'throat',3.5,.62,.95),(c(17),'canal',2.2,0,1),(at(17,.52),'fall',3,0,1),
     (c(18),'gone',0,0,0),(at(18,.6),'gone',0,0,0,'z'),(c(19)-.1,'lamp',0,0,0),(E[19]+.02,'lamp',0,0,0,'z'),(c(20),'joy',2.5,0,1),(at(20,.5),'joyc',0,0,0),
     (c(21),'trick',0,0,0),(c(22),'quiet',0,0,0),(at(22,.55),'quietw',0,0,0),(k['sil'],'quietw',0,0,0,'z'),(k['pop'],'pop',8,.06,.95),(at(23,.30),'jaw',0,0,0),(at(23,.58),'nine',2,0,1),(k['END'],'',0,0,0)]
    return k,[x if len(x)>5 else (*x,'') for x in C]
def pic(C,j,u):      # shot and time inside it -> picture name and u
    c=C[j]; n,fps,a,b=c[1:5]
    if fps==0: return n,a
    cnt=max(1,int(round((C[j+1][0]-c[0])*fps))); i=min(cnt-1,int(u*fps+1e-6))
    if n=='pull': return n,float(i%2)
    if n=='shout': return n,float(i%2==0)
    return n,round(a+(b-a)*(i/(cnt-1) if cnt>1 else .5),3)
name=lambda p:f'{p[0]}_{p[1]:.3f}'
def pics():
    k,C=plan(); o=[]
    for j in range(len(C)-1): o+=[pic(C,j,i/60) for i in range(int((C[j+1][0]-C[j][0])*60)+1)]
    return list(dict.fromkeys(o))
BIG={'strain','ten','watch','listen','elshock','jeepc','joyc','trick','jaw','tiltf','dazz','lift','shout'}
def frames(limit):
    P=pics(); todo=[p for p in P if not os.path.exists(f'{FD}/{name(p)}.jpg')]; print(len(P),'pictures,',len(todo),'to do',flush=True); t0=time.time(); import scene as S; from shots import shot
    todo.sort(key=lambda p:P.index(p)%3 if P.index(p)>12 else -1)
    for n,p in enumerate(todo):
        if time.time()-t0>limit: break
        S.go(**shot(*p)); b=p[0] in BIG; S.render(TMP+'/part.jpg',*((684,10) if b else (560,7))); os.rename(TMP+'/part.jpg',f'{FD}/{name(p)}.jpg')
        if n%5==0: print(n,p,round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{name(p)}.jpg') for p in P),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio()
    if sys.argv[1] in('audio','plan'): print(len(pics()),'pictures',len(plan()[1])-1,'cuts')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
