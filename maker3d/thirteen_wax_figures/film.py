"""python3 film.py audio | frames [seconds]   (thirteen wax figures). Then video.py still .. | render"""
import sys,os,wave,subprocess,pickle,json,hashlib,time
import numpy as np
MOV=('walk','rush','rush2','flee','chase','newg','doors'); FD='/tmp/r3/fr'; os.makedirs(FD,exist_ok=True); SLUG='thirteen-wax-figures'; HOOK='ONE IS ALIVE'
V=dict(N=(('af_heart',.55),('bf_emma',.45),1.0),B=(('bm_lewis',.6),('bm_george',.4),.92),M=(('am_michael',.55),('af_nicole',.45),.94),G=(('am_puck',.7),('af_nicole',.3),1.0))      # blends, pitch: girl, boss, man in the hat, new guard
# every line = sentences: (text, speed, loudness, pause after[, voice])
L=[[("This museum has twelve wax figures!",1.15,1.12,.10),("So why did I just count thirteen?",1.1,1.12,.34)],
[("It was my first night shift. And my boss gave me one rule.",1.18,.98,.16)],
[("Count them every hour. If you ever get thirteen, call me.",1.08,1.0,.14,'B'),("And don't let it notice that you know.",.98,.96,.34,'B')],
[("Midnight. Twelve.",1.12,.94,.14),("One o'clock. Twelve.",1.12,.94,.14),("Two o'clock...",1.0,.92,.42),("Thirteen!",1.06,1.24,.32)],
[("One of them was alive!",1.12,1.14,.12),("And I had to walk past every single face, and act normal!",1.18,1.06,.3)],
[("The queen? Wax.",1.1,.94,.14),("The pirate? Wax.",1.1,.94,.14),("The clown?",1.04,.92,.36),("Wait. Was he always looking this way?",1.06,1.04,.4)],
[("Then I saw it!",1.1,1.06,.12),("Every figure had a name plate.",1.12,.98,.12),("The man in the grey hat had none.",1.02,.96,.3),("And he was breathing!",1.02,1.18,.42)],
[("I hid behind a pillar, and I called my boss.",1.2,1.0,.12),("It's the man in the hat!",1.14,.86,.3)],
[("Well done.",.94,.96,.22,'B'),("We've been looking for him all week.",.92,1.02,.6,'B')],
[("We?",1.0,1.0,.6)],
[("I looked back at the man in the hat.",1.08,.94,.16),("He was crying!",1.0,1.02,.5)],
[("I'm not one of them!",1.12,1.0,.12,'M'),("I'm the guard who worked here before you!",1.14,1.04,.16,'M'),("They are the ones that move!",1.06,1.12,.42,'M')],
[("And behind me, twelve heads turned.",.93,.96,.8)],
[("The lights went out!",1.14,1.24,.12),("Feet! Running! From every side!",1.2,1.24,.16)],
[("He pushed his hat onto my head.",1.16,1.06,.10),("Stand still! Don't even blink!",1.16,1.02,.14,'M'),("And then he ran! So they would chase him, and not me!",1.18,1.16,.4)],
[("A door slammed.",1.06,1.04,.3),("And then, nothing.",.94,.86,.45)],
[("When the lights came back, all twelve were in their places.",1.08,.94,.16),("Smiling.",.9,.9,.4)],
[("But every door was locked!",1.14,1.1,.16),("So I did the only thing I could. I climbed up, and took his place.",1.02,.98,.5)],
[("That was yesterday.",1.0,.9,.24),("Tonight, there's a new guard.",1.06,.98,.2),("And he just counted thirteen.",.96,.96,.55)],
[("Boss? It's the girl in the hat.",.98,1.04,1.6,'G')]]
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
            if v=='B' and n>5: a=flt(a,[380,3000],'band')*1.6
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
    def click(f=1400): t=tt(.06); return flt(noise(t),[1500,6000],'band')*np.exp(-t*120)+.5*np.sin(2*np.pi*f*t)*np.exp(-t*90)
    def step(): t=tt(.18); return flt(noise(t),[150,1400],'band')*np.exp(-t*40)+.7*np.sin(2*np.pi*95*t)*np.exp(-t*30)
    def buzz(d): t=tt(d); return (np.sign(np.sin(2*np.pi*100*t))*.3+.2*np.sin(2*np.pi*200*t))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)
    def crack(): t=tt(.22); return flt(noise(t)*(rng.random(len(t))>.75),[700,3800],'band')*np.exp(-t*22)*1.6
    def breath(d=.9): t=tt(d); return flt(noise(t),[500,2200],'band')*np.sin(np.pi*t/d)**1.6
    def bell(f=392,d=2.2): t=tt(d); return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*w for r,q,w in((1,1.6,1),(2.01,2.4,.5),(2.76,3.4,.35),(5.4,6,.15)))
    def tone(d): t=tt(d); return (np.sin(2*np.pi*425*t))*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.01)
    add(fx,0,boom(),.8); add(fx,0,sting(),.35); q=S('So why'); [add(fx,q+z*.36,click(1200+120*z),.7) for z in range(4)]; add(fx,sub[1][1]-.35,boom(40),1.1); add(fx,sub[1][1]-.35,sting(),.5)
    add(fx,S('And don'),boom(46,1.4),.5)
    for w in("Midnight","One o'clock","Two o'clock"): add(fx,S(w)-.08,bell(),.34); add(fx,S(w)+.2,click(),.5)
    add(fx,S('Two o')+.3,rise(S('Thirteen!')-S('Two o')-.4),.24); add(fx,S('Thirteen!'),boom(36,2.4),1.3); add(fx,S('Thirteen!'),sting(),.7)
    q=S('And I had to')
    while q<S('The clown?')-.1: add(fx,q,step(),.8); q+=.42
    for i,(f,d_) in enumerate(((784,.22),(880,.22),(988,.22),(784,.4),(659,.5))): z=tt(d_); add(fx,S('And I had to')+.15+i*.25,np.sin(2*np.pi*(f*z+.9*np.sin(2*np.pi*5.5*z)/5.5))*np.sin(np.pi*z/d_)**.5,.20)
    q=S('Wait. Was'); add(fx,q-.30,crack(),1.); add(fx,q-.12,crack(),.8); add(fx,q,sting(1.3),.5); add(fx,q,boom(44),.8)
    add(fx,S('Then I saw'),whoosh(),.4); add(fx,S('The man in the grey'),boom(46,1.6),.7); add(fx,S('And he was breathing')-.25,breath(),1.); add(fx,S('And he was breathing')+.9,breath(),1.); add(fx,S('And he was breathing'),boom(38),1.)
    [add(fx,S('I hid')+.0+i*.2,step(),1.) for i in range(5)]; add(fx,S("It's the man")-.12,tone(.1),.2)
    add(fx,S('Well done')-.12,click(),.5); add(fx,S("We've been"),boom(40,2.4),.9); add(fx,S('We?')-.2,rise(.5),.12); add(fx,S('We?'),sting(1.4),.3)
    add(fx,S('He was crying'),breath(.7),.7); add(fx,S('He was crying'),boom(50,1.2),.5); add(fx,S('They are the ones'),boom(40,1.8),.9)
    q=S('twelve heads')+.5; [add(fx,q+i*.085+rng.uniform(-.02,.02),crack(),.9+.05*i) for i in range(12)]; add(fx,q+.9,boom(34,2.6),1.2)
    q=S('The lights went'); add(fx,q-.04,thud(60),2.); add(fx,q-.04,click(),1.2); add(fx,q-.04,boom(36,2.6),1.2); add(fx,q+.1,flt(noise(tt(.5)),[200,3000],'band')*np.exp(-tt(.5)*7),.4)
    for r in range(5):
        q=S('Feet!')-.05+r*.03
        while q<S('He pushed')+.2: add(fx,q,step(),.75); q+=rng.uniform(.13,.2)
    add(fx,S('He pushed')+.35,whoosh(.3),.7); add(fx,S('He pushed')+.6,thud(110),.5)
    for r in range(6):
        q=S('And then he ran')+(0 if r==0 else .7+.04*r); e=S('A door')-.15
        while q<e: add(fx,q,step(),(1.1 if r==0 else .75)*(1-.55*(q-S('And then he ran'))/(e-S('And then he ran')))); q+=rng.uniform(.14,.2)
    add(fx,S('A door')+.12,thud(52),2.8); add(fx,S('A door')+.12,smash(),.7); add(fx,S('A door')+.12,boom(34,2.8),1.5)
    q=S('When the lights'); add(fx,q-.05,click(),1.); add(fx,q-.05,buzz(.9),.10); add(fx,S('Smiling.'),sting(1.8),.55); add(fx,S('Smiling.'),boom(42),.9)
    for i in range(4): add(fx,S('But every')+.25+i*.26,thud(95),.8); add(fx,S('But every')+.3+i*.26,crunch(.12),.5)
    add(fx,S('So I did')+1.9,step(),1.2); add(fx,S('So I did')+2.2,step(),1.2); add(fx,a(17,1)-.1,boom(40,2.4),.8)
    add(fx,S('Tonight, there')-.1,bell(),.3); [add(fx,S('Tonight, there')+i*.42,step(),.7) for i in range(4)]; add(fx,S('And he just'),rise(a(18,1)-S('And he just')),.2)
    sil=a(18,1)+.08; end=a(19,1)+.12; k['sm']=sm=[end]
    q=end-.03; add(fx,q,crack(),1.6); add(fx,q+.08,crack(),1.4); add(fx,q,boom(31,3),2.4); add(fx,q,sting(2.2),1.1)
    # clock ticking plus heartbeat that both get faster, low cluster that climbs
    q=0.; e0=S('A door')+.1; e1=S('When the lights')
    while q<sil-.1:
        u=q/sil; z=tt(.24); g=.6+.7*u; per=.92-.45*u
        if S('The lights went')<q<e0: per=.33; g=1.35
        if e0<=q<e1: per=1.1; g=.5
        add(mus,q,np.sin(2*np.pi*(55*z+1.5*np.exp(-z*30)))*np.exp(-z*16),3.2*g); add(mus,q+per*.32,np.sin(2*np.pi*50*z)*np.exp(-z*19),2*g); w=tt(.03); [add(mus,q+per*f,flt(noise(w),[2600,8000],'band')*np.exp(-w*150),1.1*g) for f in(.25,.75)]; q+=per
    mel=(92.5,98,87.3,103.8); q=0; i=0
    while q<sil:
        u=q/sil; d=2.2; y=tt(d+.6); e=np.minimum(1,y/.5)*np.minimum(1,np.maximum(0,(d+.6-y)/.6)); f=mel[i%4]*2**(int(u*7)/12); add(mus,q,sum(np.sin(2*np.pi*f*r*y)*w for r,w in((.5,1),(.503,1),(1,.55),(1.414,.12+.4*u),(2,.22),(2.12,.15*u)))*e,.5+.4*u); q+=d; i+=1
    def organ(t0,ns,sp=.24):      # crooked little fairground organ
        for i,n in enumerate(ns): z=tt(sp*1.3); f=523*2**(n/12); add(mus,t0+i*sp,sum(np.sin(2*np.pi*f*r*z*(1+.0025*np.sin(2*np.pi*5*z)))*w for r,w in((1,1),(2,.5),(3,.3),(4,.15)))*np.exp(-z*3.5)*np.minimum(1,z/.01),.42)
    organ(a(1)-.1,(0,4,7,4,0,4,8,4,-1,3,7,3)); organ(S('The queen?')-.1,(0,3,7,3,0,3,6,3,-1,2,6,2)); organ(S('That was yesterday')-.1,(0,3,7,3,-1,2,6,2),.27)
    end+=0
    gate=np.where((x>sil)&(x<end-.05),0,1.); gate=np.convolve(gate,np.ones(900)/900,'same'); fx*=gate; mus*=gate
    duck=np.zeros(N)
    for p,q,*_ in sub: duck[int(max(0,p-.05)*SR):int((q+.02)*SR)]=1
    w=int(.12*SR); c=np.cumsum(np.r_[np.zeros(w),duck]); duck=1-.62*(c[w:]-c[:-w])/w; fx*=duck; mus*=duck
    ir=noise(tt(1.2))*np.exp(-tt(1.2)*5); ir/=np.sqrt((ir**2).sum()); m=m+fx*.62+.09*fftconvolve(fx+.3*m,ir)[:N]*np.maximum(gate,.25)+.07*mus
    m*=.89/abs(m).max(); m[-6000:]*=np.linspace(1,0,6000)
    with wave.open('/tmp/r3/r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/r3/r.wav -af volume=13dB,alimiter=limit=.84:level=false:attack=3:release=60 -ar 48000 -ac 2 /tmp/r3/s.wav',shell=True,check=True); pickle.dump((T,tl,sm,sub),open('/tmp/r3/t.pkl','wb')); print('length',round(T,1),sum(len(x[0].split()) for l in L for x in l),'words'); [print(round(p,2),round(q,2),s) for p,q,s,_ in sub]
def cutlist(k):
    """(start, shot, mode): 0 = still, 'v' = small variations, number = moving pictures per second"""
    S=lambda w,f=0,n=0:[p+(q-p)*f for p,q,s,_ in k['sub'] if w in s][n]-.03
    return [(0,'hook',0),(S('This museum',.42),'hall',0),(S('So why'),'count1',0),(S('So why',.30),'faces',0),(S('So why',.62),'gasp',0),
    (S('It was my'),'arrive',0),(S('It was my',.55),'two',0),(S('Count them'),'boss',0),(S('Count them',.34),'rowL',0),(S('Count them',.68),'bossc',0),(S('And don'),'bosscc','v'),
    (S('Midnight'),'c12',0),(S('Midnight',.5),'cnt0',0),(S("One o'clock"),'c1',0),(S("One o'clock",.55),'cnt1',0),(S("Two o'clock"),'c2',0),(S("Two o'clock",1)+.05,'cntf',0),(S('Thirteen!'),'t13',0),
    (S('One of them'),'alive',0),(S('And I had to'),'walk',7),(S('And I had to',.52),'whistle',0),(S('The queen?'),'queen',0),(S('The pirate?'),'pirate',0),(S('The clown?'),'clown0',0),(S('Wait. Was'),'clown1',0),(S('Wait. Was',.45),'clown2',0),
    (S('Then I saw'),'see',0),(S('Every figure'),'plate',0),(S('The man in the grey'),'noplate',0),(S('The man in the grey',.5),'hat',0),(S('And he was breathing'),'hatc','b'),
    (S('I hid'),'hide',0),(S('I hid',.55),'phone',0),(S("It's the man"),'phonec',0),(S('Well done'),'office',0),(S("We've been"),'officec',0),(S("We've been",.55),'officecc',0),(S('We?'),'we',0),
    (S('I looked back'),'back',0),(S('He was crying'),'tear',0),(S("I'm not one"),'talk','t'),(S("I'm the guard"),'talk2','t'),(S('They are the ones'),'talkc','t'),(S('And behind me'),'behind',0),(S('And behind me',.45),'turnA',0),(S('And behind me',.8),'turnB',0),(S('And behind me',1)+.12,'turnc',0),
    (S('The lights went'),'red1',0),(S('Feet!'),'rush',8),(S('Feet!',.55),'rush2',8),(S('He pushed'),'giveh',0),(S('He pushed',.6),'giveh2',0),(S('Stand still'),'plead','t'),(S('And then he ran'),'flee',9),(S('And then he ran',.40),'chase',8),(S('And then he ran',.72),'frozen',0),
    (S('A door'),'slam',0),(S('And then, nothing'),'dark',0),(S('When the lights'),'lit',0),(S('When the lights',.55),'litf',0),(S('Smiling.'),'smile',0),(S('But every'),'doors','v'),(S('So I did'),'empty',0),(S('So I did',.5),'climb',0),(S('So I did',.8),'place',0),
    (S('That was yest'),'her1',0),(S('Tonight'),'newg',7),(S('And he just'),'newc',0),(S('And he just',.55),'point',0),(S('And he just',1)+.05,'her2',0),(S('Boss? It'),'call','t'),(S('Boss? It',.55),'her3',0),(k['sm'][0]-.05,'final',0),(k['T'],'',0)]
def st(t,k):
    C=k['C']; j=max(i for i,c in enumerate(C[:-1]) if c[0]<=t+1e-6); t0,n,fps=C[j]; d=C[j+1][0]-t0; u=t-t0
    if fps==0: return dict(sh=n,u=0,i=0)
    if fps=='v': return dict(sh=n,u=0,i=(0,1,2,1,0,2)[int(u*7)%6])
    if fps=='t': return dict(sh=n,u=0,i=(0,1,0,1,1,0)[int(u*7)%6])
    if fps=='b': return dict(sh=n,u=0,i=int(u/.55)%2)
    cnt=max(1,int(d*fps)); i=int(u*fps); return dict(sh=n,u=round(min(1,i/cnt),4),i=i%3)
key=lambda d:hashlib.md5(json.dumps(d,sort_keys=True).encode()).hexdigest()[:12]
def plan():
    T,tl,sm,sub=pickle.load(open('/tmp/r3/t.pkl','rb')); k=times(tl); k.update(T=T,sub=sub,sm=sm); k['C']=cutlist(k); return T,tl,k,[st(i/30,k) for i in range(int(T*30))]
def frames(limit):
    T,tl,k,fr=plan(); u={}
    for d in fr: u.setdefault(key(d),d)
    todo=[(h,d) for h,d in u.items() if not os.path.exists(f'{FD}/{h}.jpg')]; print(len(u),'pictures,',len(todo),'to do',flush=True)
    import scene as S; from shots import shot; S.fast(); t0=time.time()
    for n,(h,d) in enumerate(todo):
        if time.time()-t0>limit: break
        S.state(**shot(d['sh'],d['u'],d['i'])); S.render('/tmp/r3/part.jpg',648 if d['sh'] in MOV else 810,6); os.rename('/tmp/r3/part.jpg',f'{FD}/{h}.jpg')
        if n%8==0: print(n,d['sh'],round(time.time()-t0),flush=True)
    print('left',sum(not os.path.exists(f'{FD}/{h}.jpg') for h in u),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(); print(len({key(d) for d in plan()[3]}),'pictures')
    else: frames(float(sys.argv[2]) if len(sys.argv)>2 else 1e9)
