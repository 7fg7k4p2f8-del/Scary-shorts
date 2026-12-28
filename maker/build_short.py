"""Animated 'secret build' Short (cutaway view, things pop in step by step). python3 build_short.py check|still t..|render"""
import sys,math,wave,subprocess,pickle,re,os; sys.path.insert(0,'.'); os.makedirs('/tmp/short',exist_ok=True)
import draw,numpy as np,cv2; draw.W,draw.H=1080,1920; W,H=1080,1920
from draw import P,h
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt
SLUG='cinema-under-the-doghouse'; HOOK='UNDER MY DOGHOUSE'; VOICE='am_puck'; SPEED=1.16
L=[("There's a movie theater hidden under my dog's house.",.45),("Here's how I built it.",.2),("First, I moved the doghouse, and started digging.",.25),
("Three weeks. Two hundred buckets of dirt.",.3),("Then concrete walls, so nothing caves in. And a ladder.",.25),("Wood floor. Warm lights. And a very big screen.",.25),
("Two comfy chairs. And a popcorn machine, obviously.",.3),("I put the doghouse back on top. You'd never know.",.35),("Friday night, I climbed down for my very first movie.",.35),("And somebody was already in my seat.",1.9)]
SR=44100; rng=np.random.default_rng(3); tt=lambda d:np.arange(int(d*SR))/SR
flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
def times(tl):
    a=lambda i,f=0:tl[i][0]+(tl[i][1]-tl[i][0])*f
    return dict(rew=a(1,-.1),dh1=a(2,.12),dig=a(2,.62),room=a(3,0),room2=a(3,1),wall=a(4,.05),lad=a(4,.82),floor=a(5,.02),lights=a(5,.3),scr=a(5,.72),ch1=a(6,.08),ch2=a(6,.25),pop=a(6,.62),dh2=a(7,.1),hide=a(7,.6),climb=a(8,.15),dog=a(9,.25),end=tl[-1][1])
def audio():
    from kokoro_onnx import Kokoro
    K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); T=.1; tl=[]; ev=[]
    for s,p in L:
        a,sr=K.create(s,voice=VOICE,speed=SPEED,lang='en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]; a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a); a/=np.sqrt((a**2).mean())/.14
        ev.append((T,a)); tl.append((T,T+len(a)/SR,s)); T+=len(a)/SR+p
    N=int(T*SR); m=np.zeros(N)
    def add(t,a,g=1):
        i=int(t*SR); a=a[:max(0,N-i)]; m[i:i+len(a)]+=a*g
    for t,a in ev: add(t,a)
    m=np.tanh(m*1.2)*.8; k=times(tl)
    def pop(f=520): t=tt(.16); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*26)
    def scoop(): t=tt(.22); return flt(rng.normal(size=len(t)),[500,3500],'band')*np.sin(np.pi*t/.22)**2
    t=tt(.7); add(k['rew']-.1,np.sin(2*np.pi*(900*t-500*t*t))*.5*(np.sin(2*np.pi*24*t)>0)*np.exp(-t*2),.16)
    q=k['dig']
    while q<k['room2']: add(q,scoop(),.38); q+=.3
    for n,f in (('dh1',300),('wall',330),('lad',440),('floor',392),('lights',523),('scr',330),('ch1',440),('ch2',494),('pop',587),('dh2',300),('dog',660)): add(k[n],pop(f),.34)
    for i in range(5): add(k['climb']+i*.28,pop(210),.16)
    t=tt(1.8); add(k['end']+.05,sum(np.sin(2*np.pi*f*t) for f in(261.6,329.6,392,523.3))*np.exp(-t*2),.13)
    mus=np.zeros(N); beat=60/112; prog=((261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)); q=0; n=0
    while q<k['end']:
        i=int(q*SR); c=prog[(n//8)%4]; f=c[(0,2,1,2)[n%4]]*(2 if n%8==6 else 1); x=tt(.4); y=(np.sin(4*np.pi*f*x)+.4*np.sin(8*np.pi*f*x))*np.exp(-x*9)
        if n%2==0: y=y+1.1*np.sin(2*np.pi*(c[0]/2)*x)*np.exp(-x*5)
        if n%4==0: y=y+1.5*np.sin(2*np.pi*(52*x+30*(1-np.exp(-x*30))/30))*np.exp(-x*12)
        if n%4==2: z=rng.normal(size=len(x))*np.exp(-x*35); y=y+.5*flt(z,1800,'high')
        y=y[:N-i]; mus[i:i+len(y)]+=y; q+=beat/2; n+=1
    m+=.055*mus; m*=.89/abs(m).max(); m[-6000:]*=np.linspace(1,0,6000)
    with wave.open('/tmp/short/b_r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
    subprocess.run('ffmpeg -v error -y -i /tmp/short/b_r.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -ac 2 /tmp/short/b.wav',shell=True,check=True); pickle.dump((T,tl),open('/tmp/short/b.pkl','wb')); print('length',round(T,1))
# ---------- animation helpers
cl=lambda x:max(0.,min(1.,x)); ez=lambda x:(lambda u:u*u*(3-2*u))(cl(x))
def back(x): x=cl(x); return 1+2.7*(x-1)**3+1.7*(x-1)**2
G=600; RX,RY,RW,RH=110,900,860,470; FL=RY+RH; SX=250
rs=np.random.default_rng(8); ST=[(rs.uniform(0,W),rs.uniform(G+60,H),rs.uniform(8,26),rs.uniform(6,16),i%3) for i in range(110)]; TU=[(x,rs.uniform(8,20)) for x in range(6,W,17)]
def pop(p,x,y,s,f):
    if s<=0: return
    for c in(p.c,p.gc): c.save(); c.translate(x,y); c.scale(max(.01,s),max(.01,s)); c.translate(-x,-y)
    f(); p.c.restore(); p.gc.restore()
def doghouse(p,x,b):
    p.r(x-125,b-150,250,150,'#c8453c'); [p.r(x-125,b-150+i*30,250,3,'#a83830') for i in range(1,5)]; p.poly([(x-160,b-142),(x,b-270),(x+160,b-142)],'#3f4a63'); p.line([(x-160,b-142),(x,b-270),(x+160,b-142)],'#5b6a8c',12)
    p.r(x-48,b-112,96,112,'#2a1512'); p.el(x,b-112,48,44,'#2a1512'); p.r(x-46,b-196,92,32,'#f2e6c8',6); p.tx('BUDDY',x,b-171,27,'#5a3a24','Fira Sans')
def man(p,x,b,a=0,shovel=False,climb=False,sit=False):
    s='#f0b48c'; sh='#3d7be0'; tr='#33405c'
    if not sit: p.line([(x-14,b-78),(x-16,b-8)],tr,24); p.line([(x+14,b-78),(x+16,b-8)],tr,24); p.r(x-34,b-14,32,14,'#fff4e0',6); p.r(x+2,b-14,32,14,'#fff4e0',6)
    p.r(x-34,b-168,68,98,sh,20); p.el(x,b-206,34,37,s); p.el(x,b-228,36,21,'#5a3220'); p.el(x+13,b-206,4,5,'#1c1a1a'); p.el(x-8,b-206,4,5,'#1c1a1a')
    if climb: p.line([(x-26,b-150),(x-38,b-205+18*math.sin(a)),(x-22,b-248+18*math.sin(a))],sh,18); p.line([(x+26,b-150),(x+38,b-205-18*math.sin(a)),(x+22,b-248-18*math.sin(a))],sh,18)
    elif shovel:
        d=22*math.sin(a); p.line([(x+26,b-150),(x+58,b-118+d)],sh,18); p.line([(x+20,b-170+d*.4),(x+92,b-52+d)],'#b98a54',9); p.poly([(x+80,b-66+d),(x+106,b-80+d),(x+128,b-26+d),(x+98,b-14+d)],'#c8d2e0')
    else: p.line([(x-28,b-150),(x-46,b-100)],sh,18); p.line([(x+28,b-150),(x+46,b-100)],sh,18)
def dog(p,x,b,t):
    f='#d99a52'; d='#a86a34'; p.el(x,b-58,50,60,f); p.el(x,b-44,28,40,'#f6e2c4'); p.el(x,b-136,46,42,f); p.el(x-42,b-134,15,34,d); p.el(x+42,b-134,15,34,d); p.el(x,b-120,23,18,'#f6e2c4'); p.el(x,b-128,9,7,'#1c1a1a')
    bl=.15 if t%2.3<.12 else 1
    for q in(-17,17): p.el(x+q,b-146,6,7*bl,'#1c1a1a'); 
    p.el(x+5,b-104+2*math.sin(t*9),8,11,'#e8607a'); p.el(x-26,b-14,20,13,f); p.el(x+26,b-14,20,13,f)
def bucket(p,x,b):   # popcorn
    [p.el(x+q,b-70-(abs(q)<14)*9,12,11,'#fff3c8') for q in(-24,-10,4,18,27)]; p.poly([(x-36,b-66),(x+36,b-66),(x+26,b),(x-26,b)],'#ffffff'); [p.poly([(x+q,b-66),(x+q+12,b-66),(x+q*.75+9,b),(x+q*.75,b)],'#e0403a') for q in(-34,-10,14)]
def chair(p,x,b): p.r(x-78,b-190,156,150,'#b03048',34); p.r(x-62,b-176,124,110,'#c83c56',26); p.r(x-96,b-108,36,100,'#8e2438',16); p.r(x+60,b-108,36,100,'#8e2438',16); p.r(x-70,b-78,140,60,'#d84c66',18)
def scene(t,k,done=False):
    g=lambda n,d=.35:1. if done else back((t-k[n])/d) if t>k[n] else 0.
    e=lambda a,b:1. if done else ez((t-a)/(b-a))
    p=P(); nt=1. if done else ez((t-k['climb']+1.2)/1.0)   # evening
    mix=lambda a,b:'#%02x%02x%02x'%tuple(int((u*(1-nt)+v*nt)*255) for u,v in zip(h(a),h(b)))
    p.grad(0,0,W,G,W,G,mix('#5fb4ec','#131a3c'),mix('#cdeefc','#4a4a86')); p.el(880,150,62,62,mix('#ffd95a','#f4f0dc'),.25)
    if nt>.5: [p.el(60+(i*173)%1000,40+(i*97)%330,3,3,'#fdfbe8') for i in range(22)]
    else: [(p.el(x+q+t*6,y+abs(q)*.2,46,30,'#ffffff')) for x,y in((180,150),(560,90)) for q in(-46,0,46)]
    p.r(640,250,380,350,mix('#f4e2c0','#6a6488')); p.poly([(600,262),(830,110),(1060,262)],mix('#b4553f','#4a3048')); [p.r(x,330,84,96,mix('#8ecbe8','#ffd98a'),6,.5*nt) for x in(690,880)]; p.r(785,440,88,160,mix('#7a4a30','#3c2a34'))
    for x in range(0,640,58): p.r(x,470,44,130,mix('#ffffff','#8a88b4'),8)
    p.r(0,500,640,12,mix('#e6eef4','#7a78a4')); p.grad(0,G,W,H,W,H-G,'#8a5a38','#4a2c1c')
    for x,y,a,b,c in ST: p.el(x,y,a,b,('#a87650','#6e4429','#c49a72')[c])
    D='#2c1a12'; dg=e(k['dig'],k['room']+.1); rm=e(k['room'],k['room2'])
    if dg>0: p.r(SX-62,G,124,8+(RY-G+40)*dg,D,14)
    if rm>0: ww=124+(RW-124)*rm; x0=SX-62-(SX-62-RX)*rm; hh=60+(RH-60)*ez(rm*1.3); p.r(x0,RY,ww,hh,D,26)
    w=g('wall',.5)
    if w>0:
        a=cl(w); p.r(RX,RY,RW,RH*a,'#6d7690'); p.r(SX-62,G,124,(RY-G)*a+4,'#59617a'); [p.r(RX,RY+j*94,RW,3,'#5d6580') for j in range(1,5) if j*94<RH*a]; p.r(SX-74,G,14,(RY-G)*a,'#aab2c4'); p.r(SX+60,G,14,(RY-G)*a,'#aab2c4'); p.r(RX-14,RY,14,RH*a,'#aab2c4'); p.r(RX+RW,RY,14,RH*a,'#aab2c4'); p.r(SX+60,RY-14,RX+RW+14-SX-60,14,'#aab2c4'); p.r(RX-14,RY-14,SX-62-RX+14,14,'#aab2c4')
    f=g('floor',.45)
    if f>0: wd=RW*min(1,f); p.r(RX,FL-26,wd,40,'#b9783f'); [p.r(RX+i*86,FL-26,3,40,'#8a5528') for i in range(1,10) if i*86<wd]
    l=g('lights',.3)
    if l>0: p.pool(560,RY+60,560,'#ffb964',.42*min(1,l)); [p.el(SX+110+i*62,RY+24+12*math.sin(i*1.57)**2,9,11,('#ffe08a','#ff9a7a','#ffe08a')[i%3],1.0) for i in range(11)]; p.line([(SX+80+i*31,RY+10+12*abs(math.sin(i*.785))) for i in range(22)],'#3a3040',3)
    def scr():
        p.r(560,RY+66,370,218,'#14151c',10); on=.5+.5*nt; c=('#7fd4ff','#ffd27a','#b4a0ff')[int(t*1.3)%3] if nt>.5 else '#cfe6f4'; p.r(574,RY+80,342,190,c,4,.8*on)
        if nt>.5: p.el(745,RY+150,34,34,'#fff8e0'); p.poly([(574,RY+270),(660,RY+190),(740,RY+262),(820,RY+178),(916,RY+270)],'#33406e')
        else: p.poly([(722,RY+140),(722,RY+212),(784,RY+176)],'#5a7890')
    pop(p,745,RY+175,g('scr'),scr)
    if g('lad')>0: a=min(1,g('lad')); b=G-24+(FL-G)*a; p.r(SX-36,G-24,9,b-G+24,'#e8c23c'); p.r(SX+27,G-24,9,b-G+24,'#e8c23c'); [p.r(SX-36,y,72,8,'#f4d65a') for y in range(G,int(b)-10,46)]
    pop(p,560,FL-26,g('ch1'),lambda:chair(p,560,FL-26)); pop(p,780,FL-26,g('ch2'),lambda:chair(p,780,FL-26))
    def pm(): x=395; p.r(x-52,FL-226,104,200,'#d83a34',10); p.r(x-42,FL-204,84,96,'#fff6d8',6,.35); [p.el(x-30+i*12,FL-124-(i%2)*10,10,9,'#ffe9a0') for i in range(6)]; p.poly([(x-62,FL-222),(x,FL-262),(x+62,FL-222)],'#f0b83a'); p.tx('POP',x,FL-66,34,'#fff4d0','Fira Sans')
    pop(p,395,FL-26,g('pop'),pm)
    # grass, doghouse, builder
    p.r(0,G-14,W,30,mix('#58b04a','#2c5a4a')); [p.poly([(x-7,G-8),(x,G-14-q),(x+7,G-8)],mix('#6cc85a','#366a54')) for x,q in TU]
    if dg>0 and not done: p.r(SX-62,G-24,124,44,D if w<=0 else '#59617a')
    if g('lad')>0 and not done: p.r(SX-36,G-40,9,80,'#e8c23c'); p.r(SX+27,G-40,9,80,'#e8c23c')
    if dg>0 and not done:
        s=(dg*.4+rm*.6)*(1-ez((t-k['wall'])/.5)); 
        if s>0: p.poly([(560,G-6),(660,G-6-165*s),(720,G-6-190*s),(790,G-6-150*s),(900,G-6)],'#9a6a44')
    dx=SX if done else SX+(210)*ez((t-k['dh1'])/.5)*(1-ez((t-k['dh2'])/.6)); doghouse(p,dx,G-4)
    if not done:
        if t<k['dh1']+.5 and t>k['rew']: man(p,90+max(0,dx-SX),G-4)
        elif k['dig']-.4<t<k['wall']:
            if rm<=0: man(p,SX,G-4+(RY-G+30)*dg,t*13,True)
            else: man(p,SX+20+(RX+RW-150-SX)*rm,min(RY+60+(RH-60)*ez(rm*1.3),FL)-6,t*13,True)
        elif k['wall']<=t<k['dh2']-.1: man(p,250 if t<k['ch1']-.1 else 250,FL-26)
        elif k['hide']<t<k['climb']: man(p,470,G-4)
        elif t>=k['climb']:
            y=ez((t-k['climb'])/1.7)
            if y<1: man(p,SX,G+150+(FL-26-G-150)*y,t*12,climb=True)
            else: man(p,SX+20,FL-26)
        if rm>0 and t<k['wall']: p.r(70,190,420,104,'#1a120e',24); p.tx(f'{int(200*rm)} BUCKETS',280,260,58,'#ffd23c','Anton' if 0 else 'Fira Sans')
        if t>k['dog']-.0: pop(p,560,FL-60,g('dog'),lambda:(dog(p,560,FL-72,t),bucket(p,640,FL-84)))
    if nt>0: c=p.c; c.set_source_rgba(.03,.03,.12,.30*nt); c.rectangle(0,G+16,W,H); c.fill()
    if t>k['climb'] or done: pass
    return p.out()
CAM=lambda t,k:[(0,1.0,540,960),(k['rew'],1.0,540,960),(k['dig'],1.22,400,700),(k['room'],1.06,520,960),(k['floor'],1.12,540,1080),(k['dh2'],1.25,440,620),(k['climb'],1.06,520,900),(k['dog'],1.5,600,1200)]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True); FO=lambda s:ImageFont.truetype(AF,s)
def word(t,sz,col,mw=920):
    f=FO(sz)
    while f.getlength(t)>mw: sz-=4; f=FO(sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,f,'mm',stroke_width=11,stroke_fill='#000'); a=np.array(im).astype(np.float32); return a[...,:3],a[...,3:]/255
def put(f,w,y): c,a=w; r=f[y:y+len(c)]; r[:]=(r*(1-a)+c*a).astype(np.uint8)
def film():
    T,tl=pickle.load(open('/tmp/short/b.pkl','rb')); k=times(tl); cp=[]; cw={}
    for a,b,s in tl:
        g=[]
        for w in s.split():
            if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
            else: g.append(w)
        n=[len(q)+(3 if q[-1] in '.,' else 1) for q in g]; x=a
        for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper())); x+=d
    hook=word(HOOK,150,'#ffd23c',1000)
    def fr(t):
        done=t<k['rew']; b,g=scene(t,k,done); f=cv2.add(b,g); c=CAM(t,k); i=max(j for j,q in enumerate(c) if q[0]<=t); q=c[i]; o=c[max(0,i-1)]; u=ez((t-q[0])/.6); z,x,y=[o[j]*(1-u)+q[j]*u for j in(1,2,3)]
        if done: z=1.0+.05*t/k['rew']; x,y=540,1000
        M=np.float32([[z,0,min(0,max(W-W*z,W/2-x*z))],[0,z,min(0,max(H-H*z,H/2-y*z))]]); f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR)
        r=t-k['rew']
        if 0<=r<.35: f=cv2.addWeighted(f,.45,np.roll(f,int(200*(1-r/.35)),0),.55,40*(1-r/.35))
        if t<1.6: put(f,hook,60)
        for a,b2,w in cp:
            if a<=t<b2:
                if w not in cw: cw[w]=word(w,112,'#ffffff')
                put(f,cw[w],1530)
        return f
    return T,fr
if __name__=='__main__':
    c=sys.argv[1]
    if c=='check': audio()
    T,fr=film() 
    if c in('check','still'):
        ts=[float(x) for x in sys.argv[2:]] or list(np.linspace(.8,T-.3,14)); im=[cv2.resize(fr(t),(290,516),interpolation=cv2.INTER_AREA) for t in ts]
        while len(im)%7: im.append(im[0]*0)
        cv2.imwrite('/tmp/short/frames.png',np.vstack([np.hstack(im[i:i+7]) for i in range(0,len(im),7)])[...,::-1])
    else:
        o='../videos/'+SLUG+'.mp4'; q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/short/b.wav -c:v libx264 -preset veryfast -crf 20 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/short/b.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(int(T*30)): q.stdin.write(fr(i/30).tobytes())
        q.stdin.close(); assert q.wait()==0; import shutil; shutil.move('/tmp/short/b.mp4',o); print(o)
