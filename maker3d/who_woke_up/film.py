"""python3 film.py audio | frames [seconds]; then video.py sheet | render   (Who woke up in his bed, fiction)"""
import sys,os,wave,subprocess,pickle,time
import numpy as np
SLUG='who-woke-up-in-his-bed'; TMP='/tmp/r4'; FD=TMP+'/fr'; os.makedirs(FD,exist_ok=True); SR=44100
# caption text, spoken text, tempo, loudness, pause after
L=[("At 3:12 a.m., his camera caught something impossible.","At exactly three twelve a.m., his camera caught something impossible.",1.04,1.05,.45),
("Every morning, Daniel found his front door unlocked.","Every morning, Daniel found his front door unlocked.",1.05,1.,.28),
("And he lived alone.","And he lived alone.",1.,.95,.5),
("So one night, he set up a hidden camera in the hallway, and went to bed.","So one night, he set up a hidden camera in the hallway, and went to bed.",1.06,1.,.5),
("The next morning, he pressed play.","The next morning, he pressed play.",1.04,1.,.35),
("One a.m. Nothing.","One a.m. Nothing.",.93,.92,.5),("Two a.m. Nothing.","Two a.m. Nothing.",.92,.9,.65),
("Then, at 3:12, a man walked down the hall.","Then, at three twelve, a man walked down the hall.",1.03,1.04,.55),
("It was Daniel.","It was Daniel.",.96,1.02,1.0),
("He opened the door, walked out into the dark, and he never came back.","He opened the door, walked out into the dark... and he never came back.",1.02,1.,1.0),
("So, who woke up in his bed?","So... who woke up in his bed?",.94,.98,0)]
def audio():
    import voice as v; from scipy.signal import butter,sosfilt,fftconvolve
    ref=v.reference(); T=.12; sub=[]; ev=[]; rng=np.random.default_rng(4); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x); noise=lambda t:rng.normal(size=len(t))
    for cap,say,sp,g,p in L:
        b=v.say(say,ref,10); print(round(b[0],1),'errors',b[2],'melody',b[3],'|',b[4],flush=True); a=b[1]; ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-600):ix[-1]+2400]; n=len(a)
        wavw(TMP+'/x.wav',a,24000); subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/x.wav -af atempo={sp},aresample={SR} {TMP}/y.wav || ffmpeg -nostdin -v error -y -i {TMP}/x.wav -af atempo={sp},aresample={SR} {TMP}/y.wav',shell=True,check=True,timeout=60); a=rd(TMP+'/y.wav')
        a=flt(a,65,'high'); a=a+.18*flt(a,[110,240],'band')+.22*flt(a,4000,'high'); a/=np.sqrt((a**2).mean())/.13; a*=g; e=abs(a); a[-900:]*=np.linspace(1,0,900)
        q=np.where(abs(a)>.03)[0]; ev.append((T,a)); sub.append((T,T+q[-1]/SR,cap)); T+=q[-1]/SR+p
    S=[p for p,_,_ in sub]; E=[q for _,q,_ in sub]; smile=E[10]+.55; END=smile+1.15; N=int((END+.3)*SR); x=np.arange(N)/SR; m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N)
    def add(b,t,a,g=1.):
        i=int(t*SR); a=a[max(0,-i):]; i=max(0,i); a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    [add(m,t,a) for t,a in ev]
    def boom(f=42,d=2.4): t=tt(d); return np.sin(2*np.pi*(f*t+3*np.exp(-t*7)))*np.exp(-t*2.2)
    def step(): t=tt(.22); return .5*flt(noise(t),[120,900],'band')*np.exp(-t*38)+.7*np.sin(2*np.pi*82*t)*np.exp(-t*26)
    def creakfloor(d=.5): t=tt(d); f=240+90*np.sin(2*np.pi*1.3*t+rng.uniform(0,6)); return flt((np.sin(2*np.pi*np.cumsum(f)/SR)>.93).astype(float)*noise(t),[400,2600],'band')*np.sin(np.pi*t/d)
    def creak(d=1.5):      # hinge: stick-slip clicks that speed up and slow down
        t=tt(d); r=38+46*np.sin(np.pi*t/d)**2+6*np.sin(2*np.pi*3*t); ph=np.cumsum(r)/SR; c=np.diff(np.floor(ph),prepend=0)*rng.uniform(.6,1.,len(t)); z=tt(.03); k=sum(np.sin(2*np.pi*f*z)*w for f,w in((620,1),(1130,.7),(1890,.45),(2750,.2)))*np.exp(-z*170); return fftconvolve(c,k)[:len(t)]*np.sin(np.pi*t/d)**.5
    def click(): t=tt(.05); return flt(noise(t),[1200,6500],'band')*np.exp(-t*140)
    def latch(): a=np.zeros(int(.3*SR)); [a.__setitem__(slice(int(o*SR),int(o*SR)+len(click())),a[int(o*SR):int(o*SR)+len(click())]+click()*w) for o,w in((0,1),(.07,.6),(.13,1.1))]; t=tt(.3); return a+.6*np.sin(2*np.pi*140*t)*np.exp(-t*40)
    def static(d=.25): t=tt(d); return flt(noise(t),[900,7000],'band')*(rng.random(len(t))>.3)*np.minimum(1,(d-t)/.05)
    def wind(d): t=tt(d); return flt(noise(t),[180,760],'band')*(.5+.5*np.sin(2*np.pi*.23*t+1))*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.5)
    def drone(d,f=49): t=tt(d); return sum(np.sin(2*np.pi*f*r*t+rng.uniform(0,6))*w for r,w in((1,1),(1.006,1),(1.5,.4),(2.12,.22),(2.83,.10)))*np.minimum(1,t/1.2)*np.minimum(1,(d-t)/.3)
    def rise(d): t=tt(d); return flt(noise(t),[300,3800],'band')*(t/d)**3
    def bowed(d=1.6): t=tt(d); return sum(np.sin(2*np.pi*f*t*(1+.0015*np.sin(2*np.pi*5.3*t+i))+i)*1 for i,f in enumerate((311,329,466,493,698)))/5*np.minimum(1,t/.02)*np.exp(-t*2.)
    room=flt(noise(x),[90,420],'band'); fx+=.035*room/room.std()
    add(fx,0,static(.2),.35); add(fx,0,boom(40),1.1); add(fx,0,bowed(),.35)
    add(fx,S[1]-.05,wind(E[2]-S[1]+.5),.16); add(fx,(S[1]+E[1])/2,creak(1.0),.22); add(fx,E[1]-.35,latch(),.35); add(fx,S[2],boom(44,1.8),.5)
    add(fx,S[3]+.9,click(),.5); add(fx,S[3]+1.05,flt(noise(tt(.12)),[200,2000],'band')*np.exp(-tt(.12)*40),.35); sw=E[3]-.05; add(fx,sw,latch(),.5); add(fx,sw,boom(38,1.8),.6)
    add(fx,E[4]-.15,click(),.8)
    for i in(5,6): add(fx,S[i]-.12,static(.14),.28)
    add(fx,S[7]-.12,static(.3),.4); w0=S[7]+.55; [add(fx,w0+i*.5,step(),1.0+.08*i) for i in range(6)]; add(fx,w0+.8,creakfloor(),.6); add(fx,w0+1.8,creakfloor(.6),.7)
    add(fx,S[8]-.5,rise(.5),.30); add(fx,S[8]-.03,boom(35,2.8),1.3); add(fx,S[8]-.03,bowed(2.2),.55)
    add(fx,S[9]+.15,latch(),.7); add(fx,S[9]+.3,creak(1.4),.55); out=S[9]+(E[9]-S[9])*.30; [add(fx,out+i*.5,step(),.8*.75**i) for i in range(4)]; add(fx,out,wind(E[9]-out+1.0),.42); t3=S[9]+(E[9]-S[9])*.62; [add(fx,t3+i*.42,static(.09),.2) for i in range(4)]
    add(fx,smile-.02,boom(31,3),1.9); add(fx,smile-.02,bowed(1.4),.75); add(fx,smile+1.0,static(.18),.6)
    add(mus,.3,drone(S[8]-.3),.06); add(mus,S[8]+.1,drone(E[9]-S[8]+.4,46.2),.085); add(mus,S[10]-.3,drone(smile-S[10]+.05,43.7),.07)
    q=S[4]
    while q<E[9]:      # heartbeat that gets faster
        u=(q-S[4])/(E[9]-S[4]); z=tt(.25); k=np.sin(2*np.pi*(52*z+1.2*np.exp(-z*30)))*np.exp(-z*17); add(mus,q,k,.42+.3*u); add(mus,q+.24,k,.28+.2*u); q+=1.15-.45*u
    gate=np.ones(N); gate[(x>E[10]+.12)&(x<smile-.03)]=.0; gate=np.convolve(gate,np.ones(1200)/1200,'same'); duck=np.zeros(N)
    for p,q,_ in sub: duck[int(max(0,p-.04)*SR):int(q*SR)]=1
    w=int(.14*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.5*(c[w:]-c[:-w])/w; ir=noise(tt(.7))*np.exp(-tt(.7)*9); ir/=np.sqrt((ir**2).sum())
    fx=(fx*.5+.12*fftconvolve(fx,ir)[:N])*duck*gate; mus=mus*duck*gate; v_=np.tanh(m*1.15)/1.05; mix=v_+.035*fftconvolve(v_,ir)[:N]+.62*fx+.8*mus; mix*=.9/abs(mix).max(); mix[-4000:]*=np.linspace(1,0,4000); wavw(TMP+'/r.wav',mix,SR)
    subprocess.run(f'ffmpeg -nostdin -v error -y -i {TMP}/r.wav -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -ac 2 {TMP}/s.wav',shell=True,check=True,timeout=60); pickle.dump(dict(sub=sub,smile=smile,END=END,sw=sw,w0=w0,out=out),open(TMP+'/t.pkl','wb')); print('length',round(END,1)); [print(round(p,2),round(q,2),c) for p,q,c in sub]
def wavw(f,a,sr):
    with wave.open(f,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def rd(f):
    with wave.open(f) as w: return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def plan():
    k=pickle.load(open(TMP+'/t.pkl','rb')); S=[a for a,_,_ in k['sub']]; E=[b for _,b,_ in k['sub']]; at=lambda i,f:S[i]+(E[i]-S[i])*f
    # start, shot, pictures per second (0 = still), number of pictures, clock at the start (hidden camera), seconds of clock per second
    C=[(0,'cstare',0,1,'03:12:41',1),(at(1,-.10),'morn',0,1),(at(1,.62),'lock',0,1),(S[2]-.10,'worry',0,1),(S[3]-.12,'cplace',0,1,'22:47:03',1),(at(3,.50),'shelf',0,1),(at(3,.80),'cday',0,1,'22:58:30',1),(k['sw'],'cempty',0,1,'22:58:31',1),
    (S[4]-.10,'lap',0,1),(at(4,.60),'lapS',0,1),(S[5]-.12,'cempty',0,1,'01:00:00',1),(S[6]-.12,'scr',0,1),(at(6,.55),'cempty',0,1,'02:00:07',1),(S[7]-.12,'cempty',0,1,'03:12:04',1),(k['w0']-.05,'cwalk',6,13,'03:12:05',1)]
    w=k['w0']-.05+13/6; C+=[(max(w,S[8]-.12) if w<S[8] else S[8]-.12,'cstare',0,1,'03:12:09',1),(at(8,.55),'cstareZ',0,1,'03:12:10',1),(E[8]+.38,'shock',0,1),(S[9]-.15,'cgrab',0,1,'03:12:44',1),(S[9]+.30,'copen',5,3,'03:12:45',1),(k['out']-.05,'cout',4,5,'03:12:47',1)]
    w=k['out']+1.2; e=E[9]+.35; d=(e-w)/5; C+=[(w,'cgone',0,1,'03:12:50',1),(w+d,'cgone',0,1,'04:30:00',1),(w+2*d,'cdawn0.35',0,1,'05:45:00',1),(w+3*d,'cdawn0.7',0,1,'06:30:00',1),(w+4*d,'cdawn1',0,1,'07:15:00',1),(e,'eyes',0,1),(S[10]-.22,'f',11,17),(k['smile'],'g',12,7),(k['END'],'',0,1)]
    return k,C
def pic(c,u):      # shot and time inside it -> name of the picture
    n,fps,cnt=c[1:4]; i=min(cnt-1,int(u*fps+1e-6))
    return {'cwalk':f'cwalk:{i}','copen':f'copen:{(30,62,96)[min(i,2)]}','cout':f'cout:{i}','f':f'f{i}','g':f'g{i+1}'}.get(n,n)
def pics():
    k,C=plan(); o=[]
    for c,d in zip(C,C[1:]): o+=[pic(c,i/30) for i in range(int((d[0]-c[0])*30)+1)]
    return list(dict.fromkeys(o))
def frames(limit):
    import cv2; P=pics(); P.sort(key=lambda n:n!='cempty'); todo=[p for p in P if not os.path.exists(f'{FD}/{p}.jpg')]; print(len(P),'pictures,',len(todo),'to do',flush=True); t0=time.time(); import scene as S; from shots import shot
    for n,p in enumerate(todo):
        if time.time()-t0>limit: break
        if not p.startswith('c') and not getattr(S,'scr_ok',0): import video as v; f=TMP+'/scr.png'; cv2.imwrite(f,v.laptop()[...,::-1]); S.screen_img(f); S.scr_ok=1
        a,_,u=p.partition(':')
        if a.startswith('cdawn'): a,u='cdawn',a[5:]
        S.state(**shot(a,float(u or 0))); f=p[0] in 'fg' and p[1:].isdigit(); S.render(TMP+'/part.jpg',*((540,12) if a[0]=='c' else (720,12) if f else (810,24))); os.rename(TMP+'/part.jpg',f'{FD}/{p}.jpg')
        if n%6==0: print(n,p,round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{p}.jpg') for p in P),flush=True)
if __name__=='__main__': audio() if sys.argv[1]=='audio' else frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
