"""python3 film.py audio | frames | video   (cinema under the doghouse, 3D)"""
import sys,os,re,math,wave,subprocess,pickle,json,hashlib,time
import numpy as np
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='cinema-under-the-doghouse'
HOOK='UNDER MY DOGHOUSE?!'; VOICE='am_fenrir'; SPEED=1.14
L=[("There's a secret movie theater under my dog's house!",.4),("And I built the whole thing myself!",.2),("First, I moved the doghouse, and started digging!",.2),
("Three weeks! Two hundred buckets of dirt!",.3),("Then, concrete walls! So nothing caves in. And a ladder!",.25),("Wood floor! Warm lights! And a giant screen!",.25),
("Two super comfy chairs! And a popcorn machine, obviously!",.3),("Doghouse back on top, and nobody would ever know!",.35),("Friday night! I climbed down for my very first movie!",.3),("And guess who was already in my seat!",2.3)]
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(rew=a(1,-.05),dh1=a(2,.1),dig=a(2,.6),digend=a(3,1)+.1,wall=a(4,.08),lad=a(4,.8),floor=a(5,.0),lights=a(5,.32),scr=a(5,.75),ch1=a(6,.1),ch2=a(6,.3),pop=a(6,.62),dh2=a(7,.02),nite=a(8,-.15),climb=a(8,.2),dog=a(9,.3),end=tl[-1][1])
def audio():
    from kokoro_onnx import Kokoro
    from scipy.signal import butter,sosfilt
    SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); T=.08; tl=[]; ev=[]
    for s,p in L:
        a,sr=K.create(s,voice=VOICE,speed=SPEED,lang='en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a); a=flt(a,85,'high'); a=a+.35*flt(a,3200,'high'); a/=np.sqrt((a**2).mean())/.15
        ev.append((T,a)); tl.append((T,T+len(a)/SR,s)); T+=len(a)/SR+p
    N=int(T*SR); m=np.zeros(N)
    def add(t,a,g=1): i=int(t*SR); a=a[:max(0,N-i)]; m[i:i+len(a)]+=a*g
    for t,a in ev: add(t,a)
    m=np.tanh(m*1.3)*.8; k=times(tl)
    def pop(f): t=tt(.18); return np.sin(2*np.pi*(f*t+800*t*t))*np.exp(-t*24)
    def thud(): t=tt(.35); return np.sin(2*np.pi*62*t)*np.exp(-t*13)+.4*flt(rng.normal(size=len(t)),900,'low')*np.exp(-t*20)
    def scoop(): t=tt(.24); return flt(rng.normal(size=len(t)),[400,3200],'band')*np.sin(np.pi*t/.24)**2
    def knock(): t=tt(.09); return (np.sin(2*np.pi*310*t)+.5*np.sin(2*np.pi*740*t))*np.exp(-t*60)
    t=tt(.5); wh=flt(rng.normal(size=len(t)),[300,2500],'band')*np.sin(np.pi*t/.5)**2
    for n in('rew','dh2','nite'): add(k[n]-.2,wh,.3)
    q=k['dig']
    while q<k['digend']: add(q,scoop(),.4); q+=.25
    add(k['wall']+.45,thud(),.6); add(k['lad']+.3,thud(),.35); [add(k['floor']+i*.055,knock(),.25) for i in range(14)]
    for n,f in(('lights',660),('scr',330),('ch1',392),('ch2',440),('pop',523)): add(k[n],pop(f),.32); 
    for n in('scr','ch1','ch2','pop'): add(k[n]+.08,thud(),.3)
    add(k['dh1']+.5,thud(),.3); add(k['dh2']+.65,thud(),.45); [add(k['climb']+i*.25,knock(),.2) for i in range(6)]
    def bark(): t=tt(.17); f=430+260*np.sin(np.pi*t/.17); ph=2*np.pi*np.cumsum(f)/SR; return np.tanh(3*(np.sin(ph)+.6*np.sin(2*ph)+.3*np.sin(3*ph)))*np.sin(np.pi*t/.17)**.6
    add(k['end']+.3,bark(),.22); add(k['end']+.58,bark(),.24)
    t=tt(1.6); add(k['end']+.9,sum(np.sin(2*np.pi*f*t) for f in(261.6,329.6,392,523.3))*np.exp(-t*2),.12)
    mus=np.zeros(N); beat=60/118; prog=((261.6,329.6,392),(196,246.9,293.7),(220,261.6,329.6),(174.6,220,261.6)); q=0; n=0
    while q<k['end']+.1:
        i=int(q*SR); c=prog[(n//8)%4]; f=c[(0,2,1,2)[n%4]]*(2 if n%8==6 else 1); x=tt(.4); y=(np.sin(4*np.pi*f*x)+.4*np.sin(8*np.pi*f*x))*np.exp(-x*9)
        if n%2==0: y=y+1.1*np.sin(np.pi*c[0]*x)*np.exp(-x*5)
        if n%4==0: y=y+1.6*np.sin(2*np.pi*(52*x+1-np.exp(-x*30)))*np.exp(-x*12)
        if n%4==2: y=y+.6*flt(rng.normal(size=len(x))*np.exp(-x*30),1500,'high')
        if n%2==1: y=y+.18*flt(rng.normal(size=len(x))*np.exp(-x*70),6000,'high')
        y=y[:N-i]; mus[i:i+len(y)]+=y; q+=beat/2; n+=1
    m+=.06*mus; m*=.89/abs(m).max(); m[-6000:]*=np.linspace(1,0,6000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),k)
F=-7.48; SX=-2.9
c1=lambda x:max(0.,min(1.,x)); q=lambda x,n:round(c1(x)*n)/n; ez=lambda x:c1(x)**2*(3-2*c1(x))
def popv(t,t0): u=t-t0; return 0. if u<0 else .55 if u<.09 else 1.12 if u<.2 else 1.
def st(t,k):
    ti=int(t/.7)%3; full=dict()
    if t<k['rew']: return dict(cam='wide',nite=1,movie=ti)
    b=dict(cam='wide',dug=0.,wall=0.,ladder=0.,floor=0,lights=0,screen=0.,ch1=0.,ch2=0.,pop=0.,dh=0.,pile=0.)
    if t<k['dig']:
        d=round(2.4*ez(q((t-k['dh1'])/.7,8)),3); return {**b,'cam':'top','dh':d,'man':('push' if d>0 else 'stand',round(SX-1.92+d,3),-.1,.02,1.45 if d>0 else .5)}
    if t<k['wall']:
        g=max(1/32,q((t-k['dig'])/(k['digend']-k['dig']),32)); return {**b,'cam':'top' if g<.1 else 'wide','dh':2.4,'dug':g,'pile':g,'digger':(g,int(t*5)%2)}
    b.update(dug=1.,dh=2.4,pile=1.,cam='room',man=('stand',SX+.25,.1,F-.1 if t<k['floor'] else F,.35))
    b['wall']=max(.12,q((t-k['wall'])/.55,6)); b['ladder']=q((t-k['lad'])/.35,4) if t>k['lad'] else 0.
    if t>=k['wall']+.8: b['pile']=0.
    b['floor']=int(c1((t-k['floor'])/.77)*14) if t>k['floor'] else 0; b['lights']=int(t>=k['lights'])
    for n,a in(('screen','scr'),('ch1','ch1'),('ch2','ch2'),('pop','pop')): b[n]=popv(t,k[a])
    if k['scr']+.2<t<k['dh2']: b['man']=('cheer',)+b['man'][1:]
    if t<k['dh2']: return b
    b.update(cam='top',dh=round(2.4*(1-ez(q((t-k['dh2'])/.7,8))),3),man=None)
    if t<k['nite']: b['man']=('push',round(SX+1.92+b['dh'],3),-.1,.02,-1.45) if b['dh']>0 else ('cheer',SX+1.95,-.1,.02,-.25); return b
    if t<k['dog']:
        u=q((t-k['climb'])/1.5,12); z=round(-2.6+(F+2.6)*u,3); return dict(cam='wide',nite=1,movie=ti,man=None if t<k['climb'] else ((('climb','climb2')[int(round(u*12))%2],SX,.16,z,3.1416) if u<1 else ('stand',SX+.3,.1,z,.6)))
    u=t-k['dog']; hd=round(.22*math.sin(2*math.pi*round(u*5)/5/1.6),2); return dict(cam='seat',nite=1,movie=ti,dog=1.,head=hd,man=('shock',SX+1.05,.5,F,.95))
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl); fr=[st(i/30,k) for i in range(int(T*30))]; return T,tl,k,fr
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; c=S.s.cycles; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.transmission_bounces=2; t0=time.time(); C=S.O['chunks']
    S.CAMS['seat']=((.0,-17,-4.4),(-.35,1,-5.35),7.4)
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        d=dict(d); g=d.pop('digger',None)
        if g:
            i=min(len(C)-1,int(g[0]*len(C))); w=C[i:i+14]; x=sum(o.location.x for o in w)/len(w); z=sum(o.location.z for o in w)/len(w)
            if z>-3.0 or abs(x-SX)<.4 and z>-3.4: x,z=SX,z+.25
            else: x,z=max(SX,x-1.0),max(-7.65,min(-5.45,z-1.0))
            d['man']=('dig1' if g[1] else 'dig2',x,-.25,z,.75)
        S.state(**d); S.render(f'/tmp/r3/part.jpg',810,7); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%5==0: print(n,round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); T,tl,k,fr=plan(); print(len({key(d) for d in fr}),'pictures')
    elif sys.argv[1]=='frames': frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
