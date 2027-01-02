"""python3 film.py audio | plan | frames [seconds]; then video.py sheet | render   (true story: Apollo 12, November 1969)"""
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
    S=[p for p,_,_ in sub]; E=[q for _,q,_ in sub]; pop=S[21]+(E[21]-S[21])*.46; sil=E[20]+.05; END=E[22]+1.3; N=int((END+.3)*SR); x=np.arange(N)/SR; m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); at=lambda i,f:S[i]+(E[i]-S[i])*f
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
    def thunder(d=2.8): t=tt(d); return 1.5*flt(noise(t),[900,9000],'band')*np.exp(-t*16)+1.3*flt(noise(t),[200,2500],'band')*np.exp(-t*6)*(1+.6*np.sin(2*np.pi*21*t))+4.*flt(noise(t),[28,160],'band')*np.exp(-t*1.5)*np.minimum(1,t/.03)
    def roar(d,a=.15,b=.3): t=tt(d); return (3.2*flt(noise(t),[25,170],'band')+.9*flt(noise(t),[170,900],'band')*(1+.5*np.sign(np.sin(2*np.pi*27*t+3*noise(t)))))*env(t,d,a,b)
    def zap(d=.35): t=tt(d); return flt(noise(t),[1500,9000],'band')*(np.sin(2*np.pi*50*t+4*np.sin(2*np.pi*13*t))>.2)*np.exp(-t*7)
    def beeps(d,f=880,r=5): t=tt(d); return np.tanh(2*np.sin(2*np.pi*f*t))*(np.sin(2*np.pi*r*t)>0)*env(t,d,.01,.05)
    def static(d): t=tt(d); return flt(noise(t),[900,5000],'band')*(.5+.5*(flt(noise(t),14,'low')*30>0))*env(t,d,.02,.1)
    def quindar(f=2525): t=tt(.25); return np.sin(2*np.pi*f*t)*env(t,.25,.01,.01)
    def click(): t=tt(.12); return np.sin(2*np.pi*1400*t)*np.exp(-t*90)+.9*flt(noise(t),[1500,8000],'band')*np.exp(-t*70)+.8*np.sin(2*np.pi*190*t)*np.exp(-t*45)
    def cheer(d): t=tt(d); return sum(flt(noise(t),[c*.85,c*1.15],'band')*(.6+.4*np.sin(2*np.pi*r_*t+p_)) for c,r_,p_ in((480,3.1,0),(760,4.3,1),(1150,5.2,2),(1700,2.7,3)))*env(t,d,.12,.5)+.5*sum(np.r_[np.zeros(int(z*SR)),step()][:len(t)] if len(np.r_[np.zeros(int(z*SR)),step()])>=len(t) else np.r_[np.zeros(int(z*SR)),step(),np.zeros(len(t)-int(z*SR)-len(step()))] for z in rng.uniform(0,max(.1,d-.3),16))
    def wind(d): t=tt(d); return flt(noise(t),[250,1500],'band')*(.6+.4*np.sin(2*np.pi*.8*t))*env(t,d,.2,.3)
    def heart(): t=tt(.5); return np.sin(2*np.pi*(50*t+1.2*np.exp(-t*30)))*np.exp(-t*12)+.7*np.r_[np.zeros(int(.19*SR)),(np.sin(2*np.pi*46*t)*np.exp(-t*14))[:-int(.19*SR)]]
    def type_(d): o=np.zeros(int(d*SR)); [o.__setitem__(slice(int(z*SR),int(z*SR)+len(tick(1900))),tick(1900)*rng.uniform(.4,1)) for z in np.arange(.02,d-.1,.085)]; return o
    def whump(): t=tt(1.); return np.sin(2*np.pi*(64*t+2.4*np.exp(-t*12)))*np.exp(-t*5)+.8*flt(noise(t),[120,1400],'band')*np.exp(-t*9)
    add(fx,0,thunder(),1.5); add(fx,0,boom(36),1.); add(fx,0,roar(S[1]+.1,.02,.2),.5); add(fx,S[1]-.07,thunder(1.6),.8); add(fx,S[1]-.05,zap(.5),.5); add(fx,at(1,.45),beeps(E[1]-at(1,.45)+.1,930,6),.07); add(fx,S[2]-.1,roar(E[2]-S[2]+.2),.45)
    add(fx,S[3]-.12,roar(E[3]-S[3]+.3,.1,.5),.62); add(fx,S[3]-.1,boom(40,1.8),.9); add(fx,at(3,.55),quindar(),.05); add(fx,S[4]-.08,roar(at(4,.68)-S[4]+.1),.35); add(fx,at(4,.40),rise(at(4,.58)-at(4,.40)),.2); add(fx,at(4,.64),thunder(),1.1); add(fx,at(4,.64),boom(34),1.); add(fx,at(4,.72),zap(.5),.6); t=tt(.9); add(fx,at(4,.74),np.sin(2*np.pi*(420*t-210*t*t))*np.exp(-t*2.5),.22)
    add(fx,at(5,.42),rise(at(5,.52)-at(5,.42)),.4); add(fx,at(5,.52),thunder(),1.5); add(fx,at(5,.52),boom(33),1.2); add(fx,at(5,.8),zap(),.5)
    add(fx,S[6]-.05,beeps(E[7]-S[6]-.2 if False else E[6]-S[6]+.1,930,6),.10); add(fx,S[6],alarm(1.3),.05); add(fx,at(6,.45),beeps(E[6]-at(6,.45),1240,3.4),.07); add(fx,S[6],rumble(E[6]-S[6]+.2),.3)
    add(fx,S[7]-.06,quindar(),.06); add(fx,S[7]-.03,type_(E[7]-S[7]),.10); add(fx,at(7,.5),static(E[7]-at(7,.5)+.1),.32); add(fx,at(7,.5),zap(.3),.4); add(fx,S[8]-.05,chatter(E[8]-S[8]+.1),.15); add(fx,S[8]-.05,boom(44,1.4),.8); [add(fx,S[8]+z,tick(2400),.35) for z in np.arange(0,E[8]-S[8],.25)]
    add(fx,S[9]-.05,whoosh(.5),.5); [add(fx,S[9]+z,heart(),1.1) for z in(.0,.75,1.5)]; add(fx,at(10,.44),whoosh(.6),.5); add(fx,at(10,.5),static(.5),.15); add(fx,at(10,.5),type_(1.),.08); add(fx,S[11]-.25,quindar(),.07); add(fx,S[11]-.04,boom(46,1.2),.8); add(fx,at(11,.9),quindar(2475),.07)
    add(fx,at(12,.50),boom(50,.8),.7); add(fx,at(12,.72),boom(44,1.),.9); add(fx,at(12,.72),beeps(.9,930,6),.05); add(fx,S[13]-.05,beeps(E[13]-S[13]+.05,930,6),.05); add(fx,S[13],rumble(E[13]-S[13]+.3),.25); add(fx,at(13,.45),whoosh(.5),.4); ck_=E[13]+.17; add(fx,ck_,click(),2.0)
    add(fx,S[14]-.06,boom(52,1.2),.9); add(fx,S[14]-.05,chord((261.6,329.6,392,523.3),2.6,1.1),.34); add(fx,at(14,.10),cheer(E[14]-at(14,.10)+.1),.50); add(fx,at(14,.52),roar(E[14]-at(14,.52)+.15),.5); [add(fx,at(15,.05)+z*.42,step(),.35) for z in range(4)]; add(fx,at(15,.5),chord((392,493.9,587.3),1.8,1.4),.16)
    add(fx,S[16]-.07,boom(33,2.6),1.3); add(fx,at(16,.45),whoosh(.7),.4); [add(fx,S[17]+z,zap(.3),.55) for z in(0,.38,.8,1.25)]; add(fx,S[17]-.05,boom(40,1.6),1.); add(fx,S[18],rumble(E[18]-S[18]),.2); [add(fx,S[18]+z,heart(),.8) for z in np.arange(0,E[18]-S[18],.95)]; add(fx,at(18,.62),boom(38,1.8),.9)
    add(fx,S[19]-.1,roar(E[19]-S[19]+.35,.15,.5),.62); add(fx,at(19,.5),wind(E[19]-at(19,.5)+.5),.7); [add(fx,S[20]+z,heart(),1.1+.2*z) for z in np.arange(0,E[20]-S[20]-.1,.62)]; add(fx,S[21]-.28,quindar(),.07)
    add(fx,pop,whump(),1.6); add(fx,pop+.13,whump(),.8); add(fx,pop+.26,whump(),.6); add(fx,pop,chord((130.8,196,261.6,329.6,392),3.2,.8),.42); add(fx,pop+.2,wind(E[21]-pop+.4),.12); add(fx,E[21]-.05,cheer(1.1),.30)
    add(fx,at(22,.05),chord((220,261.6,329.6),2.6,.9),.20); add(fx,at(22,.97),chord((174.6,261.6,329.6,440,523.3),2.6,.9),.34); add(fx,at(22,.97),boom(41,1.8),.9)
    # music: low pulse with a fast clock on top, tighter towards each danger; warm in the happy part; stops for the silence
    HOLD=[(at(4,.55),at(4,.60)),(E[13]-.02,S[14]-.05),(E[15]+.02,S[16]-.02),(sil,pop)]; q=0.; n=0; A=(55,55,65.4,55,82.4,55,73.4,61.7); H=(65.4,98,82.4,98,87.3,130.8,98,82.4)
    while q<END-.4:
        happy=S[14]-.1<=q<E[15] or q>=pop; fast=q<E[2] or S[4]<=q<S[14]-.1 or S[19]<=q<sil; u=1. if fast else .35; f=(H if happy else A)[n%8]; stepd=.215 if fast else .27
        if not any(a<=q<b for a,b in HOLD):
            z=tt(.34); add(mus,q,np.tanh(1.4*(np.sin(2*np.pi*f*z)+.6*np.sign(np.sin(2*np.pi*f*z))*np.exp(-z*16)+.35*np.sin(4*np.pi*f*z)))*np.exp(-z*8)*np.minimum(1,z/.004),.75)
            add(mus,q,flt(noise(tt(.06)),[5000,12000],'band')*np.exp(-tt(.06)*70),.30+.25*(n%2)*u)
            if n%4==0: add(mus,q,np.sin(2*np.pi*(50*z+1.8*np.exp(-z*28)))*np.exp(-z*12),1.8*(.6+.4*u))
            if fast and n%2: z=tt(.12); add(mus,q,np.sin(2*np.pi*f*(8,9.5,12,8.5)[(n//2)%4]*z)*np.exp(-z*26),.38)
            if happy and n%8==0: z=tt(2.2); add(mus,q,sum(np.sin(2*np.pi*w*z)+.3*np.sin(4*np.pi*w*z) for w in(261.6,329.6,392,523.3))*.25*env(z,2.2,.25,.8),.55)
            if not happy and n%16==0: z=tt(3.4); add(mus,q,sum(np.sin(2*np.pi*w*z+.6*np.sin(2*np.pi*4*z)) for w in(110,130.8,164.8))*.3*env(z,3.4,.5,1.),.5)
        q+=stepd; n+=1
    gate=np.ones(N); gate[((x>sil+.25)&(x<S[21]-.30))|((x>E[13]+.05)&(x<ck_-.01))]=0; gate=np.convolve(gate,np.ones(900)/900,'same'); duck=np.zeros(N)
    for p,q,_ in sub: duck[int(max(0,p-.04)*SR):int(q*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.66*(c[w:]-c[:-w])/w; ir=noise(tt(.7))*np.exp(-tt(.7)*8); ir/=np.sqrt((ir**2).sum())
    fx=(fx+.10*fftconvolve(fx,ir)[:N])*duck*gate; mus=mus*duck*gate; v_=np.tanh(m*1.2)/1.05; wet=fftconvolve(v_,ir)[:N]; mix=v_+.02*wet+.19*np.tanh(fx)+.085*mus; mix*=.9/abs(mix).max(); mix[-9000:]*=np.linspace(1,0,9000); wavw(TMP+'/r.wav',mix,SR)
    subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/r.wav -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -ac 2 {TMP}/s.wav',shell=True,check=True,timeout=60); pickle.dump(dict(sub=sub,pop=pop,sil=sil,END=END,ck=ck_),open(TMP+'/t.pkl','wb')); print('length',round(END,1),sum(len(l[1].split()) for l in L),'words'); [print(i,round(p,2),round(q,2),c) for i,(p,q,c) in enumerate(sub)]
def plan():
    """(start, shot, pictures per second (0 = still), u from, u to, zoom variant)"""
    k=pickle.load(open(TMP+'/t.pkl','rb')); S=[a for a,_,_ in k['sub']]; E=[b for _,b,_ in k['sub']]; at=lambda i,f:S[i]+(E[i]-S[i])*f; c=lambda i:S[i]-.07
    ck=k['ck']; C=[(0,'hook',6,0,1),(at(0,.62),'hookb',6,0,1),(c(1),'inside',4,0,1),(at(1,.48),'cosh',4,0,1),(c(2),'climb',3.5,0,1),
     (c(3),'pad',3.5,0,1),(at(3,.52),'calm',0,0,0),(c(4),'climb',3.5,.1,.9),(at(4,.58),'strike',5,0,1),(at(4,.72),'die',5,0,1),
     (c(5),'hookb',0,.9,.9),(at(5,.50),'strike2',6,0,1),(c(6),'warn',5,0,1),(at(6,.28),'ball',5,0,1),(at(6,.54),'coal',0,0,0),(at(6,.78),'goal',0,0,0),
     (c(7),'mcw',4,0,1),(at(7,.52),'scr',4,0,1),(c(8),'mcf',0,0,0),(at(8,.45),'boal',0,0,0),(c(9),'enfz',0,0,0),(at(9,.60),'enfz',0,0,0,'z'),
     (c(10),'enrem',0,0,0),(at(10,.22),'scr',0,1,1,'z'),(at(10,.42),'old',0,0,0),(at(10,.74),'old',0,0,0,'z'),(c(11),'ensay',0,0,0),
     (c(12),'twop',0,0,0,'z'),(at(12,.50),'bopz',0,0,0),(at(12,.70),'copz',0,0,0),(c(13),'beid',0,0,0),(at(13,.50),'berc',0,0,0),(at(13,.80),'swi',0,0,0),(ck-.12,'swi',8,.3,1),
     (c(14),'joy',0,0,0),(at(14,.27),'enjo',0,0,0),(at(14,.52),'away',3.5,0,1),(c(15),'moon',4,0,1),(at(15,.56),'bejo',0,0,0),
     (c(16),'two',0,0,0,'z'),(at(16,.30),'hide',0,0,0),(at(16,.68),'bogu',0,0,0),(c(17),'top',5,0,1),(c(18),'space',2,0,1),(at(18,.30),'hide',0,0,0,'z'),(at(18,.60),'bogu',0,0,0,'z'),(at(18,.84),'space',0,1,1,'z'),
     (c(19),'burn',5,0,1),(at(19,.52),'fall',4,0,1),(c(20),'mctn',0,0,0),(at(20,.36),'entn',0,0,0),(at(20,.72),'botn',0,0,0),(k['sil']+.12,'coup',0,0,0),
     (c(21),'coup',0,0,0,'z'),(k['pop'],'chute',3,0,1),(at(21,.78),'chute2',3,0,1),(c(22),'coch',0,0,0),(at(22,.52),'joy',0,0,0,'z'),(at(22,.78),'coch',0,0,0,'z'),(k['END'],'',0,0,0)]
    return k,[x if len(x)>5 else (*x,'') for x in C]
def pic(C,j,u):      # shot and time inside it -> picture name and u
    c=C[j]; n,fps,a,b=c[1:5]
    if fps==0: return n,a
    cnt=max(1,int(round((C[j+1][0]-c[0])*fps))); i=min(cnt-1,int(u*fps+1e-6)); v=a+(b-a)*(i/(cnt-1) if cnt>1 else 1.)
    if n in('die','inside','cosh','mcw','scr'): return n,float(v>(.3 if n in('mcw','scr') else .49))      # only two different pictures
    if n=='warn': return n,float(i%2)
    return n,round(v,3)
name=lambda p:f'{p[0]}_{p[1]:.3f}'
def pics():
    k,C=plan(); o=[]
    for j in range(len(C)-1): o+=[pic(C,j,i/60) for i in range(int((C[j+1][0]-C[j][0])*60)+1)]
    return list(dict.fromkeys(o))
BIG=set('inside cosh calm die warn coal goal beal scr mcf mcw boal enfz enrem old ensay bopz copz beid berc swi joy enjo bejo hide bogu two twop entn botn mctn coup coch'.split())
def frames(limit):
    P=pics(); todo=[p for p in P if not os.path.exists(f'{FD}/{name(p)}.jpg')]; print(len(P),'pictures,',len(todo),'to do',flush=True); t0=time.time(); import scene as S; from shots import shot
    todo.sort(key=lambda p:P.index(p)%2 if P.index(p)>12 else -1)
    for n,p in enumerate(todo):
        if time.time()-t0>limit: break
        S.go(**shot(*p)); b=p[0] in BIG; S.render(TMP+'/part.jpg',*((756,12) if b else (756,10))); os.rename(TMP+'/part.jpg',f'{FD}/{name(p)}.jpg')
        if n%5==0: print(n,p,round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{name(p)}.jpg') for p in P),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio()
    if sys.argv[1] in('audio','plan'): print(len(pics()),'pictures',len(plan()[1])-1,'cuts')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
