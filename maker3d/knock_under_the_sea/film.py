"""python3 film.py audio | plan | frames [seconds]; then video.py sheet | render   (Knock under the sea, fiction)"""
import sys,os,wave,subprocess,pickle,time
import numpy as np
from lines import *
FD=TMP+'/fr'; os.makedirs(FD,exist_ok=True); SR=44100; TEMPO=.965
def wavw(f,a,sr):
    with wave.open(f,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def rd(f):
    with wave.open(f) as w: return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def audio():
    from scipy.signal import butter,sosfilt,fftconvolve
    D=pickle.load(open(TMP+'/takes.pkl','rb')); T=.66; sub=[]; ev=[]; rng=np.random.default_rng(4); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x); noise=lambda t:rng.normal(size=len(t))
    for w_,cap,say,sp,g,p in L:
        a=D[say][1]; ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-500):ix[-1]+2000]; wavw(TMP+'/x.wav',a,24000); subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/x.wav -af atempo={sp*TEMPO},aresample={SR} {TMP}/y.wav',shell=True,check=True,timeout=60); a=rd(TMP+'/y.wav')
        a=flt(a,65,'high'); a=a+.18*flt(a,[110,240],'band')+.25*flt(a,3800,'high'); a/=np.sqrt((a**2).mean())/.13; a=np.tanh(a*1.3)/1.3*g; a[-900:]*=np.linspace(1,0,900); q=np.where(abs(a)>.03)[0]; ev.append((T,a)); sub.append((T,T+q[-1]/SR,cap,w_)); T+=q[-1]/SR+p
    S=[p[0] for p in sub]; E=[q[1] for q in sub]; at=lambda i,f:S[i]+(E[i]-S[i])*f; smile=E[37]+.55; END=smile+1.25; N=int((END+.3)*SR); x=np.arange(N)/SR; m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N)
    def add(b,t,a,g=1.):
        i=int(t*SR); a=a[max(0,-i):]; i=max(0,i); a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    [add(m,t,a) for t,a in ev]
    env=lambda t,d,a=.3,b=.4:np.minimum(1,t/a)*np.minimum(1,np.maximum(0,d-t)/b)
    def boom(f=42,d=2.4): t=tt(d); return np.sin(2*np.pi*(f*t+3*np.exp(-t*7)))*np.exp(-t*2.2)
    def knock(): t=tt(.9); return 1.3*np.sin(2*np.pi*(92*t+1.2*np.exp(-t*60)))*np.exp(-t*16)+.35*sum(np.sin(2*np.pi*f*t)*w*np.exp(-t*g) for f,w,g in((231,1,13),(397,.7,17),(655,.45,22),(1210,.25,34)))+.6*flt(noise(t),[200,2600],'band')*np.exp(-t*70)
    def clang(f=300,g=4.,d=1.4): t=tt(d); return sum(np.sin(2*np.pi*f*r*t)*w*np.exp(-t*g*(1+.4*i)) for i,(r,w) in enumerate(((1,1),(2.32,.7),(3.85,.5),(5.1,.3),(.51,.8))))
    def click(): t=tt(.06); return flt(noise(t),[900,6500],'band')*np.exp(-t*110)+.7*np.sin(2*np.pi*150*t)*np.exp(-t*60)
    def bubbles(d):
        o=np.zeros(int(d*SR)+9000)
        for k in range(int(26*d)): q=rng.uniform(0,d); z=tt(rng.uniform(.03,.10)); f=rng.uniform(260,950); i=int(q*SR); o[i:i+len(z)]+=np.sin(2*np.pi*(f*z+f*2.2*z*z))*np.exp(-z*38)*rng.uniform(.2,1)
        return o[:int(d*SR)]
    def breathe(d=1.1,lo=500): t=tt(d); return flt(noise(t),[lo,2600],'band')*np.sin(np.pi*t/d)**2
    def groan(d=1.6,f=70): t=tt(d); p=2*np.pi*np.cumsum(f*(1+.18*np.sin(2*np.pi*.9*t)+.05*np.sin(2*np.pi*5*t)))/SR; return flt(sum(np.sin(p*k)/k for k in(1,2,3,5,7)),[60,900],'band')*env(t,d,.3,.6)
    def rush(d,a=120,b=3800): t=tt(d); return flt(noise(t),[a,b],'band')*(.75+.25*np.sin(2*np.pi*2.3*t+1))*env(t,d,.08,.3)
    def splash(d=1.5): t=tt(d); return flt(noise(t),[250,7000],'band')*np.minimum(1,t/.02)*np.exp(-t*2.8)+.6*flt(noise(t),[60,400],'band')*np.exp(-t*4)
    def drone(d,f=49): t=tt(d); return sum(np.sin(2*np.pi*f*r*t+rng.uniform(0,6))*w for r,w in((1,1),(1.006,1),(1.5,.4),(2.12,.22),(2.83,.10)))*env(t,d,1.2,.3)
    def bowed(d=1.6,k=1.): t=tt(d); return sum(np.sin(2*np.pi*f*k*t*(1+.0015*np.sin(2*np.pi*5.3*t+i))+i) for i,f in enumerate((311,329,466,493,698)))/5*np.minimum(1,t/.02)*np.exp(-t*2.)
    def rise(d): t=tt(d); return flt(noise(t),[300,3800],'band')*(t/d)**3
    def step(): t=tt(.2); return .6*flt(noise(t),[200,1900],'band')*np.exp(-t*34)+.35*np.sin(2*np.pi*240*t)*np.exp(-t*20)
    def siren(d): t=tt(d); return np.tanh(2*np.sin(2*np.pi*np.cumsum(430+90*(np.sin(2*np.pi*1.1*t)>0))/SR))*env(t,d,.05,.2)
    def wet(d): t=tt(d); return flt(noise(t),[3000,9000],'band')*env(t,d,.05,.05)
    K1=[0.,.24,.48]; K2=[E[3]+.28+.27*i for i in range(3)]; K3=[E[30]+.42+.30*i for i in range(3)]; KN=K1+K2+K3
    for i,k in enumerate(KN): add(fx,k,knock(),1.5 if i<3 else 1.6 if i<6 else 1.9); add(fx,k,boom(44,1.),.5)
    sealow=flt(noise(x),[40,180],'band'); fx+=.10*sealow/sealow.std()*(1-.6*(x>S[36]))
    click_=at(4,.72); add(fx,click_,click(),1.1); add(fx,click_,clang(210,9,.5),.25); add(fx,click_+.02,boom(50,1.4),.7); t=tt(E[7]-click_); add(fx,click_,np.sin(2*np.pi*100*t)*.6*env(t,len(t)/SR,.02,.5)+.3*np.sin(2*np.pi*200*t)*env(t,len(t)/SR,.02,.5),.05)
    add(fx,S[1]-.05,boom(36,2.6),.7); add(fx,S[1],bubbles(E[1]-S[1]),.10); add(fx,S[1]+.1,groan(2.,58),.05)
    for i,g in((5,.25),(6,.3),(7,.3),(12,.35),(15,.3)): add(fx,S[i]-.05,bubbles(E[i]-S[i]+.2),g)
    for i in(6,12,13): add(fx,S[i]+.15,breathe(1.0,350),.22)
    add(fx,S[5]-.06,boom(38,2.),.6); add(fx,at(6,.55),boom(35,2.4),1.2); add(fx,at(6,.55),bowed(1.8),.55); add(fx,at(7,.45),click(),.3); add(fx,S[8]-.05,groan(1.4,64),.16); add(fx,at(8,.5),boom(42,1.6),.8)
    lo=at(10,.66); add(fx,at(10,.28),bubbles(lo-at(10,.28)),.3); add(fx,lo,click(),.8); t=tt(.5); add(fx,lo,np.sin(2*np.pi*(160*t-130*t*t))*np.exp(-t*5),.5); add(fx,lo+.05,boom(34,1.8),.9); add(fx,S[11]-.05,bowed(1.4,.5),.3)
    for z in np.arange(S[12]+.2,E[13],.5): t=tt(.07); add(fx,z,np.sin(2*np.pi*1180*t)*env(t,.07,.004,.02),.13)
    add(fx,S[15],wet(.0001),.0); [add(fx,at(15,.3)+.13*i,flt(noise(tt(.09)),[1500,5200],'band')*env(tt(.09),.09,.02,.03),.14) for i in range(6)]; add(fx,S[17]-.03,boom(40,2.),.9); add(fx,S[17]-.03,bowed(1.6,.5),.5); add(fx,S[18]-.05,boom(44,1.4),.8)
    for z in np.arange(S[19]+.05,E[19],.34): t=tt(.07); add(fx,z,np.sin(2*np.pi*1320*t)*env(t,.07,.004,.02),.15)
    add(fx,S[20]-.1,groan(1.6,60),.16); add(fx,at(22,.30),breathe(.9,700),.30); add(fx,at(23,.5),boom(33,2.6),1.3); add(fx,at(23,.5),bowed(2.),.7)
    add(fx,S[24]-.3,rise(.3),.35); add(fx,S[24]-.05,boom(46,1.2),1.1); [add(fx,S[24]+.17*i,step(),.9) for i in range(6)]; add(fx,S[24],siren(E[25]-S[24]),.05)
    sl=at(25,.30); add(fx,sl,clang(120,3.2,2.),.8); add(fx,sl,boom(40,1.8),1.5); add(fx,sl,flt(noise(tt(.2)),[80,3000],'band')*np.exp(-tt(.2)*25),.9); add(fx,at(25,.62),groan(.9,120),.25); add(fx,at(25,.9),clang(260,5,1.),.4)
    add(fx,S[26]-.06,splash(1.8),1.0); add(fx,S[26]-.06,boom(42,1.6),.9); add(fx,at(26,.28),breathe(.5,600),.9); add(fx,at(26,.60),breathe(.55,500),.9); add(fx,S[27]+.1,breathe(.7,500),.3)
    add(fx,S[28]-.05,clang(180,6,.8),.3); add(fx,S[28],rush(E[29]-S[28]+.1),.34); add(fx,S[28]+.3,bubbles(E[29]-S[28]),.3); add(fx,at(29,.55),boom(34,2.4),1.1); add(fx,at(29,.55),bowed(2.,.5),.6)
    add(fx,S[30],breathe(.8,400),.3); add(fx,S[31]-.05,boom(37,2.2),1.0); add(fx,S[32],bubbles(E[32]-S[32]+.5),.28); add(fx,S[33]-.06,boom(32,3.),1.7); add(fx,S[33]-.06,bowed(2.2),.9); add(fx,S[34]+.2,step(),.7); add(fx,S[34]+.75,step(),.6); add(fx,S[34]+1.3,step(),.5); add(fx,S[35]-.15,breathe(.5,500),.25)
    br=E[36]+.12; add(fx,br,breathe(.95,600),.55)
    add(fx,smile-.02,boom(30,3),2.4); add(fx,smile-.02,bowed(1.5),1.0); add(fx,smile-.02,clang(66,2.,1.4),.7)
    add(mus,.5,drone(S[5]-.5,46),.5); add(mus,S[5],drone(S[12]-S[5],49),.55); add(mus,S[12],drone(S[17]-S[12],52),.6); add(mus,S[17],drone(at(23,.5)-S[17],46.2),.7); add(mus,S[24]-.1,drone(E[26]-S[24],58),.7); add(mus,S[28],drone(E[29]-S[28]+.3,49),.6); add(mus,S[31],drone(E[35]-S[31]+.1,43.7),.8)
    t=tt(2.6); add(mus,S[27]-.05,sum(np.sin(2*np.pi*f*t) for f in(196,246.9,293.7,392))/4*np.minimum(1,t/.25)*np.exp(-t*.9),.7); add(mus,S[30]-.1,sum(np.sin(2*np.pi*f*tt(1.3)) for f in(196,246.9,293.7))/3*env(tt(1.3),1.3,.3,.7),.5)
    def heart(a,b,p0,p1,g0,g1):      # heartbeat that gets faster
        q=a
        while q<b: u=(q-a)/(b-a); z=tt(.25); k=np.sin(2*np.pi*(52*z+1.2*np.exp(-z*30)))*np.exp(-z*17); g=g0+(g1-g0)*u; add(mus,q,k,g*1.5); add(mus,q+.21,k,g); q+=p0+(p1-p0)*u
    heart(S[2],S[12]-.2,1.05,.78,.9,1.3); heart(S[12],S[24]-.2,.76,.50,1.2,2.); heart(S[31],E[35]-.1,.8,.5,1.3,2.2)
    q=S[24]-.05; n=0
    while q<E[26]:      # driving pulse for the escape
        z=tt(.2); add(mus,q,np.tanh(2.4*np.sin(2*np.pi*(65.4,65.4,77.8,61.7)[(n//4)%4]*z))*np.exp(-z*13),.9); 
        if n%2==0: add(mus,q,np.sin(2*np.pi*(52*z+1.6*np.exp(-z*30)))*np.exp(-z*14),2.2)
        z=tt(.04); add(mus,q,flt(noise(z),6000,'high')*np.exp(-z*90),.6); q+=.155; n+=1
    for a,b in((S[12],E[16]),(S[19],S[24]-.1)):      # ticking while the air runs out
        for z_ in np.arange(a,b,.25): z=tt(.05); add(mus,z_,np.sin(2*np.pi*2100*z)*np.exp(-z*130),.45)
    gate=np.ones(N); gate[(x>E[37]+.06)&(x<smile-.03)]=0; gate[(x>E[35]+.15)&(x<br-.05)]*=.25; gate[(x>br+1.0)&(x<S[37]-.02)]=0; gate=np.convolve(gate,np.ones(900)/900,'same'); duck=np.zeros(N)
    for p,q,*_ in sub: duck[int(max(0,p-.04)*SR):int(q*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.55*(c[w:]-c[:-w])/w; ir=noise(tt(.9))*np.exp(-tt(.9)*6.5); ir/=np.sqrt((ir**2).sum())
    fx=(fx+.16*fftconvolve(fx,ir)[:N])*duck*gate; mus=mus*duck*gate; v_=np.tanh(m*1.2)/1.05; mix=v_+.045*fftconvolve(v_,ir)[:N]+.21*np.tanh(fx*.9)+.085*mus; mix*=.9/abs(mix).max(); mix[-9000:]*=np.linspace(1,0,9000); wavw(TMP+'/r.wav',mix,SR)
    subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/r.wav -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -ac 2 {TMP}/s.wav',shell=True,check=True,timeout=60); k=SR//30; lv=np.array([np.sqrt((m[i:i+k*2]**2).mean()) for i in range(0,N-2*k,k)])
    pickle.dump(dict(sub=sub,KN=KN,click=click_,lo=lo,sl=sl,br=br,smile=smile,END=END,lv=lv),open(TMP+'/t.pkl','wb')); print('length',round(END,1),sum(len(l[1].split()) for l in L),'words'); [print(i,round(p[0],2),round(p[1],2),p[3],p[2]) for i,p in enumerate(sub)]
def plan():
    """(start, shot, steps, pictures per second (0 = spread over the shot), zoom variant). steps 'K' = knocking fist, 'V' = mouth follows the voice"""
    k=pickle.load(open(TMP+'/t.pkl','rb')); S=[a[0] for a in k['sub']]; E=[a[1] for a in k['sub']]; at=lambda i,f:S[i]+(E[i]-S[i])*f; c=lambda i:S[i]-.08; R=lambda *a:list(range(*a))
    C=[(0,'hook','K',0,0),(at(0,.50),'hface',[0],0,0),(c(1),'ext',[0],0,0),(at(1,.58),'ext',[0],0,1),(c(2),'me',[0],0,0),(at(2,.66),'tom',[0],0,0),(c(3),'rack',[0],0,0),(at(3,.52),'rack',[1],0,0),(E[3]+.16,'ots','K',0,0),
     (c(4),'lever',[0],0,0),(k['click']-.10,'lever',[1],0,0),(k['click']+.16,'lit',[0],0,0),(at(5,.52),'dcu',[0],0,0),(at(6,.12),'dcu',R(5),0,0),(at(6,.62),'dcu',[4],0,1),(c(7),'board',[0],0,0),(at(7,.55),'board',[0],0,1),(E[7]+.02,'shock',[0],0,0),
     (c(8),'turn',[0],0,0),(at(8,.46),'still',[0],0,0),(c(9),'talk','V',0,0),(at(10,.28),'morn',[0],0,0),(k['lo'],'morn',[2],0,0),(c(11),'talkz','V',0,0),(c(12),'air',[0],0,0),(at(12,.50),'airc',[0],0,0),
     (c(13),'plead',[0],0,0),(at(13,.30),'dcu',[4],0,1),(at(13,.54),'rev',[0],0,0),(at(13,.80),'eyes',[0],0,0),(c(14),'ask',[0],0,0),(at(14,.58),'plead',[0],0,1),(c(15),'dark',[0],0,0),(c(16),'wh','V',0,0),(at(16,.62),'wh','V',0,1),(c(18),'eyes',[0],0,1),
     (c(19),'airc',[1],0,0),(at(19,.36),'lean',[0],0,0),(c(20),'lean','V',0,1),(c(21),'see',[0],0,0),(c(22),'fogd',[0],0,0),(at(22,.34),'fogd',[0,1,2],3,0),(at(22,.72),'fogd',[2],0,1),(c(23),'clear',[0],0,0),(at(23,.56),'clear',[0],0,1),
     (S[24]-.16,'run',R(4),5.5,0),(c(25),'slam',R(3),7,0),(at(25,.50),'hatch',[0,1],4,0),(c(26),'climb',[0],0,0),(at(26,.26),'climb',[1,2,3],3,0),(at(26,.58),'gasp',[0,1],2,0),(c(27),'joy',[0],0,0),(at(27,.42),'over',[0],0,0),
     (c(28),'flood',R(4),0,0),(at(28,.66),'mwin',[0],0,0),(c(29),'flood',[3,4],0,0),(at(29,.52),'flood',[4],0,1),(c(30),'over',[0],0,1),(E[30]+.34,'rknock','K',0,0),(c(31),'rwin',[0],0,0),(at(31,.60),'tfear',[0],0,0),(c(32),'xcu',[0],0,0),(at(32,.15),'xcu',R(5),5,0),(c(33),'xcu',[4],0,1),(at(33,1.)+.12,'xbd',[0],0,0),
     (c(34),'back',R(3),0,0),(at(34,.62),'tfear',[0],0,1),(c(35),'rtk','V',0,0),(c(36),'breath',[0],0,0),(k['br']+.35,'breath',[0],0,1),(c(37),'end',[0],0,0),(k['smile'],'end',R(1,7),9,0),(k['END'],'',[0],0,0)]
    return k,C
def pic(k,C,j,t):      # time -> picture (shot, step) and, for smooth movement, the next picture and the part between
    c=C[j]; n,st,fps=c[1:4]; u=t-c[0]
    if st=='K': return (n,int(any(-.03<=t-q<.10 for q in k['KN']))),None,0
    if st=='V': l=k['lv'][min(len(k['lv'])-1,int(t*30))]; m={'talk':3,'talkz':3}.get(n,2); return (n,0 if l<.05 else 1 if l<.13 or m==2 else 2),None,0
    if len(st)==1: return (n,st[0]),None,0
    v=min(len(st)-1.001,u*fps if fps else u/(C[j+1][0]-c[0])*(len(st)-1)); i=int(v); return (n,st[i]),(n,st[i+1]),v-i
name=lambda p:f'{p[0]}_{p[1]}'
def pics():
    k,C=plan(); o=[]
    for j,(c,d) in enumerate(zip(C,C[1:])):
        if c[2]=='K': o+=[(c[1],0),(c[1],1)]
        elif c[2]=='V': o+=[(c[1],i) for i in range(3 if c[1] in('talk','talkz') else 2)]
        else: o+=[(c[1],i) for i in c[2]]
    return list(dict.fromkeys(o))
def frames(limit):
    P=pics(); todo=[p for p in P if not os.path.exists(f'{FD}/{name(p)}.jpg')]; print(len(P),'pictures,',len(todo),'to do',flush=True); t0=time.time(); import scene as S; from shots import shot
    for n,p in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(*p)); S.render(TMP+'/part.jpg',*((720,12) if p[0] in('run','slam','hatch','climb','ots','morn','lever') else (756,12))); os.rename(TMP+'/part.jpg',f'{FD}/{name(p)}.jpg'); print(n,p,round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{name(p)}.jpg') for p in P),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio()
    if sys.argv[1] in('audio','plan'): print(len(pics()),'pictures',len(plan()[1])-1,'cuts')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
