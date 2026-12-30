"""python3 film.py audio | frames [seconds]   (the snowmen that guard the house). Then video.py still .. | render"""
import sys,os,wave,subprocess,pickle,json,hashlib,time
import numpy as np
from shots import shot
FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='the-snowmen'; HOOK='I LIVE HERE ALONE'
V=dict(N=(('af_bella',.62),('af_nicole',.38),1.0),O=(('bm_george',.6),('am_onyx',.4),.93),T=(('am_onyx',.7),('af_nicole',.3),.74))      # blends, pitch
# every line = sentences: (text, speed, loudness, pause after[, voice])
L=[[("I didn't build these snowmen!",1.14,1.12,.12),("And every morning, they're closer!",1.12,1.1,.32)],
[("Day one. Just one, way back by the trees, staring at my window.",1.16,.95,.14),("Cute, right?",1.1,1.,.3)],
[("Except, there were no footprints around it.",1.06,.92,.16),("Not one.",.95,.9,.36)],
[("Day two. Three of them!",1.12,1.08,.12),("Halfway to my door!",1.14,1.1,.2),("And now, they had arms.",.98,.9,.36)],
[("So that night, I stayed up and watched them.",1.12,.94,.14),("For hours, nothing moved.",1.04,.86,.22),("I turned around once, to put a log on the fire.",1.14,.92,.34)],
[("And when I looked back...",1.0,.88,.5),("There were seven!",1.08,1.25,.1),("In a circle, all around my house!",1.14,1.14,.34)],
[("I ran to my only neighbor.",1.2,1.08,.12),("He wasn't surprised. He was terrified!",1.1,1.04,.22)],
[("How many?",1.08,1.0,.16,'O'),("Seven!",1.12,1.08,.2),("Don't you touch them! Not one!",1.16,1.18,.12,'O'),("And he slammed the door in my face!",1.18,1.08,.34)],
[("Oh! So it was him! A sick joke on the new girl!",1.18,1.1,.16),("So I grabbed my shovel...",1.08,.98,.24),("And I smashed them! One! Two! All seven!",1.16,1.24,.36)],
[("Inside the last one, there was a note.",1.06,.92,.22),("Keep it cold.",.88,.86,.45)],
[("Whatever! I locked the door, and I made the biggest fire of my life!",1.2,1.08,.5)],
[("Midnight.",.95,.86,.42),("Bang!",1.05,1.3,.14),("Something hit my front door!",1.18,1.16,.34)],
[("It was a snowman. Pressed against the glass. Arms spread wide.",1.04,.94,.16),("Like it was holding my door shut.",.98,.88,.5)],
[("And then I saw the footprints.",1.02,.9,.24),("Not outside.",.95,.9,.22),("In here! Burned into my floor!",1.1,1.18,.32)],
[("And they came from my cellar.",.96,.92,.3),("I always keep that door locked.",1.08,.9,.24),("It was wide open!",1.04,1.14,.5)],
[("The snowmen were never trying to get in.",.98,.9,.34),("They were keeping something in!",1.02,1.08,.4)],
[("And I had smashed them all.",.9,.84,1.25)],
[("Thank you.",.82,1.12,1.5,'T')]]
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(a=a,T=tl[-1][1])
def spk(k,w,n=0): return [p for p,q,s,_ in k['sub'] if w in s][n]
def audio():
    from kokoro_onnx import Kokoro
    from scipy.signal import butter,sosfilt,fftconvolve
    SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR; flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); T=.05; tl=[]; ev=[]; sub=[]
    ST={v:sum(w*K.get_voice_style(n) for n,w in q[:2]) for v,q in V.items()}
    for n,ln in enumerate(L):
        t0=T
        for s,sp,g,p,*v in ln:
            v=v[0] if v else 'N'; pi=V[v][2]; a,sr=K.create(s,voice=ST[v],speed=sp/pi,lang='en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr/pi)),np.arange(len(a)),a)
            a=flt(a,70,'high'); a=a+.3*flt(a,[110,260],'band')+.35*flt(a,3000,'high')
            if v=='T': a=a+.7*np.interp(np.arange(len(a))/1.0,np.arange(len(a))*1.0,flt(a,220,'low'))*1.5+.35*np.r_[np.zeros(900),a[:-900]]
            a/=np.sqrt((a**2).mean())/.14; a=np.tanh(a*1.7)/1.7*1.15*g
            ev.append((T,a)); sub.append((T,T+len(a)/SR,s,v)); T+=len(a)/SR+p
        tl.append((t0,sub[-1][1],' '.join(x[0] for x in ln)))
    N=int(T*SR); m=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); x=np.arange(N)/SR
    def add(b,t,a,g=1):
        i=int(t*SR)
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,N-i)]; b[i:i+len(a)]+=a*g
    for t,a in ev: add(m,t,a)
    m=np.tanh(m*1.3)*.8; k=times(tl); k['sub']=sub; a=k['a']; S=lambda w,n=0:spk(k,w,n); noise=lambda t:rng.normal(size=len(t))
    def boom(f=42,d=2.): t=tt(d); return np.sin(2*np.pi*(f*t+4*np.exp(-t*6)))*np.exp(-t*2.4)
    def thud(f=70): t=tt(.4); return np.sin(2*np.pi*f*t)*np.exp(-t*12)+.7*flt(noise(t),700,'low')*np.exp(-t*18)
    def sting(d=1.6): t=tt(d); return sum(np.sin(2*np.pi*f*t*(1+.002*np.sin(2*np.pi*6*t))) for f in(311,330,466,494,740))/5*np.exp(-t*2.6)*np.minimum(1,t/.008)
    def crunch(d=.16): t=tt(d); return flt(noise(t)*(rng.random(len(t))>.55),[900,5500],'band')*np.exp(-t*16)
    def smash(): t=tt(.6); return flt(noise(t),[250,4000],'band')*np.exp(-t*11)+1.1*np.sin(2*np.pi*60*t)*np.exp(-t*12)
    def whoosh(d=.35): t=tt(d); return flt(noise(t),[400,3500],'band')*np.sin(np.pi*t/d)**2
    def wind(d): t=tt(d); return flt(noise(t),[250,1000],'band')*(.55+.45*np.sin(2*np.pi*.21*t+1))*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.3)
    def fire(d): t=tt(d); c=(rng.random(len(t))<14/SR)*rng.uniform(.3,1,len(t)); q=tt(.02); return (.25*flt(noise(t),300,'low')+5*fftconvolve(c,flt(noise(q),[1200,6000],'band')*np.exp(-q*250))[:len(t)])*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.2)
    def rise(d): t=tt(d); f=150*2**(2*t/d); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(ph*1.5)+.7*flt(noise(t),[800,5000],'band'))*(t/d)**2.4
    def creak(d=1.1): t=tt(d); f=170+60*np.sin(2*np.pi*.9*t)+25*np.sin(2*np.pi*3.7*t); return flt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(.6+.4*noise(t)),[500,2600],'band')*np.sin(np.pi*t/d)**.7
    def hiss(d=.8): t=tt(d); return flt(noise(t),3500,'high')*np.exp(-t*4)*np.minimum(1,t/.02)
    ins=[(a(4),a(6)-.1),(a(10),T)]
    add(fx,0,wind(a(4)),.10); add(fx,a(6)-.1,wind(a(10)-a(6)),.10)
    add(fx,0,boom(),.8); add(fx,0,sting(),.35); q=S('every morning'); z=(sub[1][1]-q)/3
    for i in range(3): add(fx,q+z*i,crunch(),.7); add(fx,q+z*i,boom(62-8*i,.7),.8)
    add(fx,S('Not one.'),boom(48,1),.5); add(fx,S('Three of them'),boom(44),.8); add(fx,S('Three of them'),crunch(.3),.6)
    for q,e in ins: add(fx,q,fire(e-q),.5)
    q=a(4)+.2
    while q<S('I turned')-.1: z=tt(.05); add(fx,q,flt(noise(z),[1800,5000],'band')*np.exp(-z*140)+.4*np.sin(2*np.pi*900*z)*np.exp(-z*100),.35); q+=.5
    add(fx,S('I turned')+1.2,thud(120),.5); add(fx,S('I turned')+1.2,crunch(.3),.35)
    add(fx,S('And when I looked'),rise(S('There were')-S('And when I looked')-.12),.22); add(fx,S('There were'),boom(36,2.6),1.3); add(fx,S('There were'),sting(),.75); add(fx,S('There were'),crunch(.4),.8)
    q=a(6)-.05
    while q<S('He wasn')-.1: add(fx,q,crunch(),.7); q+=.26
    add(fx,S('He wasn')-.12,creak(.4),.16); add(fx,S('And he slammed')+.45,thud(85),1.5); add(fx,S('And he slammed')+.45,smash(),.35)
    add(fx,S('So I grabbed')+.3,whoosh(),.4); k['sm']=sm=[S('And I smashed')+f*(a(8,1)-S('And I smashed')) for f in(.24,.42,.60,.86)]
    for q in sm: add(fx,q-.2,whoosh(.3),.6); add(fx,q,smash(),1.3)
    add(fx,S('Keep it'),boom(40,2.4),.7); z=tt(.3); add(fx,S('Inside the last'),flt(noise(z),[2500,8000],'band')*np.sin(np.pi*z/.3)**2,.12)
    add(fx,a(10,.18),thud(130),.7); add(fx,a(10,.52),whoosh(.9),.7); add(fx,a(10,.55),boom(46,1.4),.5)
    bg=S('Bang!'); add(fx,bg-.03,thud(60),2.6); add(fx,bg-.03,smash(),1.1); add(fx,bg-.03,boom(38,2.4),1.4)
    add(fx,a(12)-.1,sting(),.6); add(fx,a(12)-.1,boom(44),.7); add(fx,S('And then I saw'),hiss(),.12)
    for i in range(3): add(fx,S('In here')+i*.42,hiss(),.35); add(fx,S('In here')+i*.42,boom(52-4*i,.8),.9)
    add(fx,a(14)-.15,creak(1.5),.30); add(fx,a(14,1),boom(38,2.4),.8); add(fx,S('They were keeping'),boom(36,2.4),1.1); add(fx,S('They were keeping'),sting(),.4); add(fx,a(15,1)-.1,creak(1.2),.26)
    sil=a(16,1)+.1; end=a(17)-.03
    add(fx,end-.05,boom(31,3),2.2); add(fx,end-.05,sting(2.2),1.); add(fx,a(17,1)+.12,thud(55),2.2); add(fx,a(17,1)+.12,boom(30,1.6),1.4)
    # heartbeat that gets faster, low cluster that climbs; calm start after the smash (false safety)
    q=.0; rel=(S('Inside the last')-.2,S('Midnight')-.1)
    while q<sil-.1:
        u=q/sil; z=tt(.24); g=.6+.7*u; per=.95-.48*u
        if a(8)<q<rel[0]: per=.36; g=1.2
        if rel[0]<=q<bg: per=.9; g=.35
        add(mus,q,np.sin(2*np.pi*(55*z+1.5*np.exp(-z*30)))*np.exp(-z*16),3.2*g); add(mus,q+per*.32,np.sin(2*np.pi*50*z)*np.exp(-z*19),2*g); w=tt(.03); add(mus,q+per*.66,flt(noise(w),[4000,9000],'band')*np.exp(-w*150),1.*g); q+=per
    mel=(98,103.8,116.5,92.5); q=0; i=0
    while q<sil:
        u=q/sil; d=2.2; y=tt(d+.6); e=np.minimum(1,y/.5)*np.minimum(1,np.maximum(0,(d+.6-y)/.6)); f=mel[i%4]*2**(int(u*7)/12); add(mus,q,sum(np.sin(2*np.pi*f*r*y)*w for r,w in((.5,1),(.503,1),(1,.55),(1.414,.12+.4*u),(2,.22),(2.12,.15*u)))*e,.5+.4*u); q+=d; i+=1
    for i,n in enumerate((0,3,7,6,3,0,-1,0)):      # small music box at the start of each day
        for t0 in(a(1),a(3)-.1): z=tt(1.2); f=880*2**(n/12); add(mus,t0+i*.3,(np.sin(2*np.pi*f*z)+.4*np.sin(2*np.pi*f*3.01*z)*np.exp(-z*8))*np.exp(-z*4),.45)
    gate=np.where((x>sil)&(x<end-.05),0,1.); gate=np.convolve(gate,np.ones(900)/900,'same'); fx*=gate; mus*=gate
    duck=np.zeros(N)
    for p,q,*_ in sub: duck[int(max(0,p-.05)*SR):int((q+.02)*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.62*(c[w:]-c[:-w])/w; fx*=duck; mus*=duck
    ir=noise(tt(1.2))*np.exp(-tt(1.2)*5); ir/=np.sqrt((ir**2).sum()); m=m+fx*.62+.09*fftconvolve(fx+.3*m,ir)[:N]*np.maximum(gate,.25)+.07*mus
    m*=.89/abs(m).max(); m[-6000:]*=np.linspace(1,0,6000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af volume=13dB,alimiter=limit=.84:level=false:attack=3:release=60 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl,sm,sub),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),sum(len(x[0].split()) for l in L for x in l),'words'); [print(round(p,2),round(q,2),s) for p,q,s,_ in sub]
def cutlist(k):
    """(start, shot, mode): 0 = still, 'v' = three small variations (fire, shaking), number = moving pictures per second, ('hit',t) = shovel swing that lands at t, 'shut' = door closes"""
    S=lambda w,f=0:next(p+(q-p)*f for p,q,s,_ in k['sub'] if w in s)-.03; m=k['sm']; e=S('every morning'); d=(S('Day one')-e)/3.2
    return [(0,'hook',0),(e,'cl1',0),(e+d,'cl2',0),(e+2*d,'cl3',0),(S('Day one'),'day1',0),(S('Day one',.56),'day1z',0),(S('Cute'),'cute',0),(S('Except'),'nofoot',0),(S('Not one.'),'nofoot2',0),(S('Day two'),'day2',0),(S('Halfway'),'day2c',0),(S('And now, they'),'arms',0),
    (S('So that'),'watch','v'),(S('For hours'),'watchf',0),(S('For hours',.55),'night3',0),(S('I turned'),'logf','v'),(S('And when I looked'),'turn',0),(S('There were'),'seven',0),(S('There were',.62),'sevenc',0),(S('In a circle'),'ring',9),
    (S('I ran to'),'run',11),(S('He wasn'),'nbo',0),(S('He wasn',.52),'old',0),(S('How many'),'dont','v'),(S('Seven!'),'seven7',0),(S("Don't you"),'dont','v'),(S('And he slammed'),'slam','shut'),(S('Oh! So'),'angry',0),(S('Oh! So',.45),'angryc',0),(S('So I grabbed'),'carry',0),
    (m[0]-.34,'sm1',('hit',m[0])),(m[1]-.22,'sm2',('hit',m[1])),(m[2]-.22,'sm3',('hit',m[2])),(m[3]-.36,'sm4',('hit',m[3])),(S('Inside the last'),'field',0),(S('Inside the last',.45),'notef',0),(S('Keep it'),'note',0),
    (S('Whatever'),'fieldc',0),(S('Whatever',.20),'lock','v'),(S('Whatever',.50),'big','v'),(S('Whatever',.80),'bigf','v'),(S('Midnight'),'dark','v'),(S('Bang!'),'bang','v'),(S('Something hit'),'jump',0),(S('It was a snowman'),'hug',0),(S('It was a snowman',.60),'hugo',0),(S('Like it was'),'hugz',0),
    (S('And then I saw'),'look',0),(S('Not outside'),'ruin',0),(S('In here'),'fp1','v'),(S('In here',.5),'fp2','v'),(S('And they came'),'trail',9),(S('I always'),'real',0),(S('It was wide'),'open',0),(S('were never'),'guard',0),(S('were never',.55),'hook',0),(S('They were keeping'),'crawl','v'),(S('And I had'),'ruin',0),(S('And I had',1)+.1,'final',0),(S('Thank you'),'final2',0),(k['T'],'',0)]
def st(t,k):
    C=k['C']; j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j]; d=C[j+1][0]-t0; u=t-t0
    if fps==0: return dict(sh=n,u=0,i=0)
    if fps=='v': return dict(sh=n,u=0,i=(0,1,2,1,0,2)[int(u*8)%6])
    if fps=='shut': return dict(sh=n,u=round(min(6,int(u*13))/6,3),i=0)
    if type(fps) is tuple: return dict(sh=n,u=round(max(0,min(1,.3+round((t-fps[1])*13)/13/.8)),3),i=0)
    cnt=max(1,int(d*fps)); i=int(u*fps); return dict(sh=n,u=round(min(1,i/cnt),4),i=i%3)
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl,sm,sub=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl); k.update(T=T,sub=sub,sm=sm); k['C']=cutlist(k); return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(d['sh'],d['u'],d['i'])); S.render('/tmp/r3/part.jpg',810,12); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%8==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); print(len({key(d) for d in plan()[3]}),'pictures')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
