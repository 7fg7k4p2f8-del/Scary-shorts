"""python3 video.py sheet [seconds...] | render : pictures -> smooth motion where wanted, film look (grain, soft glow, hand-held drift), captions, sound"""
import sys,re,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); nx,ny=(xx-W/2)/(H/2),(yy-H/2)/(H/2); VF=np.clip(1.08-.38*(nx*nx+ny*ny),.3,1)[...,None]; g_=np.random.default_rng(1); _c={}; _f={}
GR=[cv2.GaussianBlur(g_.normal(size=(H,W)).astype(np.float32),(0,0),.8)*2.3 for _ in range(6)]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True)
SMOOTH={'dcu','xcu','fogd','flood','end','climb','gasp'}      # between these pictures the movement is interpolated
GAIN={'ots':1.25,'still':1.15,'morn':1.35,'rev':1.3,'hook':1.45,'rknock':1.45,'lever':1.1,'lean':1.15,'clear':1.12,'wh':1.1,'ask':1.1,'talk':1.12,'talkz':1.12,'flood':1.15,'breath':1.2}
def base(p):
    n=f.name(p)
    if n not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        a=cv2.imread(f'{f.FD}/{n}.jpg'); a=np.full((H,W,3),40,np.uint8) if a is None else cv2.resize(a[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.3,cv2.GaussianBlur(a,(0,0),1.8),-.3,0).astype(np.float32)/255
        a=1-(1-np.clip(a,0,1))**(1.22*(2.3 if p[0]=='flood' and p[1]>2 else GAIN.get(p[0],1.))); m=a.mean(2,keepdims=True); a=np.clip(m+(a-m)*(.60 if p[0]=='hook' else .93),0,1)*np.float32([1.01,1.,1.0]); b=cv2.GaussianBlur(np.clip(a-.55,0,1),(0,0),30); _c[n]=np.clip(1-(1-a)*(1-.42*b),0,1).astype(np.float32)
    return _c[n]
def flow(p,q):
    k=(p,q)
    if k not in _f:
        if len(_f)>2: _f.pop(next(iter(_f)))
        s=lambda x:cv2.cvtColor((cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA)*255).astype(np.uint8),cv2.COLOR_RGB2GRAY); a,b=s(base(p)),s(base(q)); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); up=lambda z:cv2.resize(cv2.GaussianBlur(z,(0,0),3),(W,H))*2; _f[k]=(up(D.calc(a,b,None)),up(D.calc(b,a,None)))
    return _f[k]
def between(p,q,t):
    if t<.03: return base(p)
    if t>.97: return base(q)
    F,B=flow(p,q); R=lambda a,v:cv2.remap(a,(xx+v[...,0]).astype(np.float32),(yy+v[...,1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return R(base(p),-F*t)*(1-t)+R(base(q),-B*(1-t))*t
def word(t,sz=118,col='#ffffff',mw=950):
    g=ImageFont.truetype(AF,sz)
    while g.getlength(t)>mw: sz-=4; g=ImageFont.truetype(AF,sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,g,'mm',stroke_width=10,stroke_fill='#000'); a=np.array(im).astype(np.float32)/255; return a[...,:3],a[...,3:]
def put(o,w,y): c,a=w; r=o[y:y+len(c)]; r[:]=r*(1-a)+c*a
K,C=f.plan(); CP=[]; CW={}; S=[a[0] for a in K['sub']]; E=[a[1] for a in K['sub']]; TEAL='#7fe3ff'
for n_,(a,b,s,who) in enumerate(K['sub']):
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,:!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(4 if q[-1] in '.,:!?' else 1)+(9 if '600' in q else 0) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); CP.append((x,x+d,q.rstrip('.,:').upper(),TEAL if who=='T' else '#ffd23c' if n_ in(0,33,37) else '#ffffff')); x+=d
TOP={'board','dark','xbd'}      # the board itself must stay readable: captions above the helmet
# centre of the slow zoom x,y, speed; start zoom of the close variant
AIM=dict(hook=(560,960,.05),hface=(560,800,.08),ext=(700,960,.05),me=(560,800,.05),tom=(560,760,.06),rack=(560,800,.05),ots=(560,900,.06),lever=(560,800,.06),lit=(640,800,.09),dcu=(540,760,.05),board=(540,1100,.04),shock=(560,800,.09),turn=(560,800,.05),still=(560,420,.10),talk=(560,800,.05),talkz=(540,760,.07),morn=(540,700,.05),air=(600,1000,.05),airc=(560,980,.06),plead=(540,800,.05),rev=(560,900,.08),eyes=(540,900,.10),ask=(540,820,.06),dark=(540,1000,.05),wh=(560,760,.06),lean=(560,760,.10),see=(540,780,.07),fogd=(560,860,.05),clear=(560,900,.06),run=(560,800,.03),slam=(440,900,.05),hatch=(560,900,.05),climb=(560,800,.05),gasp=(560,820,.06),joy=(540,820,.05),over=(560,700,.05),flood=(540,800,.05),mwin=(540,800,.07),rknock=(560,960,.06),rwin=(540,1000,.10),xcu=(540,800,.05),xbd=(540,900,.04),tfear=(540,800,.06),back=(560,700,.05),rtk=(540,800,.06),breath=(600,820,.07),end=(540,840,.045))
Z1={'ext':1.55,'dcu':1.32,'board':1.28,'ask':1.3,'plead':1.4,'eyes':1.12,'lean':1.75,'clear':1.45,'fogd':1.3,'flood':1.38,'over':1.3,'xcu':1.35,'tfear':1.25,'breath':1.75,'wh':1.25}; A1={'ext':(900,960),'board':(540,1240),'lean':(560,700),'clear':(640,1180),'breath':(660,700),'over':(430,650),'wh':(420,640),'flood':(540,900)}
SHK=dict(run=9,slam=7,hatch=5,climb=5,gasp=3,eyes=3,shock=3,hook=2,rknock=2)
at=lambda i,u:S[i]+(E[i]-S[i])*u; HIT=[(k,13) for k in K['KN']]+[(K['click'],6),(at(6,.55),9),(K['lo'],8),(at(23,.5),9),(S[24]-.05,12),(K['sl'],28),(S[26]-.06,12),(at(29,.55),8),(S[33]-.06,16),(K['smile'],20)]
ST=[c[0] for c in C]; FIC=word('FICTIONAL STORY',54)
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(C[:-1]) if c[0]<=t+1e-6)
    if t>=K['END']: return np.zeros((H,W,3),np.uint8)
    c=C[j]; n=c[1]; u=t-c[0]; p,q,v=f.pic(K,C,j,t); a=between(p,q,v) if q and n in SMOOTH else base(p)
    x,y,sp=AIM[n]; z0=1.03
    if c[4]: z0=Z1.get(n,1.3); x,y=A1.get(n,(x,y))
    calm=K['smile']-.55<=t<K['smile']; z=z0+sp*u+.035*np.exp(-u*10)*(j>0); s_=SHK.get(n,1.6)
    for h0,h in HIT:
        if h0<=t<h0+.40: s_+=h*(1-(t-h0)/.40)
    if calm: s_=.3
    dx=s_*(.7*np.sin(t*(9.1 if s_>3 else 2.1))+.5*np.sin(t*(23 if s_>3 else 4.7)+1)); dy=s_*(.6*np.sin(t*(10.7 if s_>3 else 2.6)+2)+.5*np.sin(t*(27 if s_>3 else 5.3))); z+=s_*.0016
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*VF
    if S[24]-.1<t<E[26] : o=o*np.float32([1+.07*np.sin(t*7),1,1])      # alarm light
    o+=(GR[i%6]*.020)[...,None]*(.35+1.1*np.sqrt(np.clip(o,0,1))*(1-np.clip(o,0,1)))
    if 0<=t-K['lo']<.14 or 0<=t-K['click']<.06: o*=.25
    o=np.clip(o,0,1)
    if t<3.05: put(o,FIC,1700)
    for a0,b0,w,col in CP:
        if a0<=t<b0:
            k=(w,col)
            if k not in CW: CW[k]=word(w,col=col)
            put(o,CW[k],int((100 if n in TOP else 1345)+12*(1-min(1,(t-a0)/.06))))
    return (np.clip(o,0,1)*255).astype(np.uint8)
def sheet(T,out): I=[cv2.resize(frame(int(t*30)),(216,384),interpolation=cv2.INTER_AREA) for t in T]; I+=[I[0]*0]*(-len(I)%9); cv2.imwrite(f.TMP+out,np.vstack([np.hstack(I[i:i+9]) for i in range(0,len(I),9)])[...,::-1])
if __name__=='__main__':
    if sys.argv[1]=='sheet': sheet([float(x) for x in sys.argv[2:]] or [(a+b)/2 for a,b in zip(ST,ST[1:])],'/st.jpg')
    else:
        miss=[p for p in f.pics() if not os.path.exists(f'{f.FD}/{f.name(p)}.jpg')]; assert not miss,miss
        N=int((K['END']+.1)*30); h=int(sys.argv[2]) if len(sys.argv)>2 else None      # two halves at the same time, then joined
        if h is None:
            P=[subprocess.Popen([sys.executable,'video.py','render',str(i)]) for i in(0,1)]; assert all(p.wait()==0 for p in P)
            open(f.TMP+'/l.txt','w').write("file 'h0.mp4'\nfile 'h1.mp4'\n"); subprocess.run(f'ffmpeg -nostdin -v error -y -f concat -safe 0 -i {f.TMP}/l.txt -i {f.TMP}/s.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest {f.TMP}/o.mp4',shell=True,check=True); os.replace(f.TMP+'/o.mp4',f'../../videos/{f.SLUG}.mp4'); print('ok'); sys.exit()
        cv2.setNumThreads(1); q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -threads 1 -preset veryfast -crf 20 -maxrate 4000k -bufsize 8M -pix_fmt yuv420p {f.TMP}/h{h}.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(*((0,N//2),(N//2,N))[h]): q.stdin.write(frame(i).tobytes())
        q.stdin.close(); assert q.wait()==0
