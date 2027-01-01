"""python3 video.py sheet | render : pictures -> smooth motion (optical flow between pictures), film look (grain, soft glow, hand-held drift), captions, sound"""
import sys,re,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); nx,ny=(xx-W/2)/(H/2),(yy-H/2)/(H/2); VF=np.clip(1.07-.36*(nx*nx+ny*ny),.3,1)[...,None]; g_=np.random.default_rng(1); _c={}; _f={}
GR=[cv2.GaussianBlur(g_.normal(size=(H,W)).astype(np.float32),(0,0),.8)*2.3 for _ in range(6)]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True)
MINE={'flee','jet','dark','listen','elshock','river','riverel','shout','lift','four','jeep','jeepc','dazz','lamp'}; STEP={'flee','pull','shout','sink','truck'}
def base(p):
    n=f.name(p)
    if n not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        a=cv2.imread(f'{f.FD}/{n}.jpg'); a=np.full((H,W,3),60,np.uint8) if a is None else cv2.resize(a[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.45,cv2.GaussianBlur(a,(0,0),1.8),-.45,0).astype(np.float32)/255
        m=a.mean(2,keepdims=True); a=m+(a-m)*(.92 if p[0] in MINE else 1.22); a=a*np.float32([.97,1.,1.10] if p[0] in MINE else [1.02,1.,.97]); a=np.clip(a,0,1); a=1-(1-a)**1.18; a=a+.14*(a*a*(3-2*a)-a)*2; b=cv2.GaussianBlur(np.clip(a-.6,0,1),(0,0),28); _c[n]=np.clip(1-(1-a)*(1-.40*b),0,1).astype(np.float32)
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
K,C=f.plan(); CP=[]; CW={}; S=[a for a,_,_ in K['sub']]; E=[b for _,b,_ in K['sub']]
for n_,(a,b,s) in enumerate(K['sub']):
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(4 if q[-1] in '.,!?' else 1)+(9 if '150' in q else 0) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); CP.append((x,x+d,q.rstrip('.,').upper(),'#ffd23c' if n_ in(0,2,20,23) else '#ffffff')); x+=d
# centre of the slow zoom x,y and speed
AIM=dict(hook=(620,1000,.05),hookb=(700,1000,.06),deep=(560,960,.07),cut=(540,960,.0),cutin=(560,900,.08),calm=(540,1000,.05),stuck=(620,1100,.10),strain=(560,620,.06),pull=(540,750,.05),tiltf=(560,650,.05),tilt=(560,1000,.03),boat=(560,1000,.03),sink=(600,1100,.05),watch=(930,640,.06),ten=(540,820,.06),jet=(520,1000,.04),dark=(560,800,.06),listen=(620,700,.06),elshock=(560,800,.10),river=(600,850,.03),riverel=(620,900,.05),shout=(620,700,.05),flee=(600,800,.03),lift=(540,850,.05),four=(560,900,.05),jeep=(560,950,.03),jeepc=(700,800,.06),dazz=(540,800,.07),throat=(560,1000,.04),truck=(600,950,.03),canal=(540,900,.05),fall=(540,900,.03),gone=(560,950,.05),lamp=(560,1000,.07),joy=(540,900,.04),joyc=(560,780,.06),trick=(540,800,.06),quiet=(540,900,.06),quietw=(540,960,.05),pop=(540,950,.03),jaw=(560,820,.10),nine=(540,950,.05))
Z0={'strain':1.30,'watch':1.55,'ten':1.28,'lift':1.55,'four':1.5,'gone':1.35,'lamp':1.35,'quietw':1.15}
SHK=dict(hook=3,hookb=5,deep=5,tiltf=7,tilt=4,boat=6,sink=4,jet=7,river=5,riverel=3,shout=5,flee=7,jeep=7,jeepc=6,throat=5,truck=7,canal=3,fall=6,pop=7,nine=2,elshock=3)
at=lambda i,u:S[i]+(E[i]-S[i])*u; HIT=[(0,10),(S[2]-.05,8),(at(4,.6),8),(S[5],14),(at(6,.78),14),(S[10]-.05,18),(S[12]-.05,14),(at(13,.55),9),(S[16]-.06,12),(at(17,.55),14),(K['pop'],26),(K['pop']+.62,12)]
ST=[c[0] for c in C]; TRUE=word('TRUE STORY',62); DATE=word('LOUISIANA, NOVEMBER 20, 1980',66,'#ffd23c'); SEQ={}
for j in range(len(C)-1): SEQ[j]=list(dict.fromkeys(f.pic(C,j,i/60) for i in range(int((C[j+1][0]-C[j][0])*60)+1)))
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(C[:-1]) if c[0]<=t+1e-6)
    if t>=K['END']: return np.zeros((H,W,3),np.uint8)
    c=C[j]; n=c[1]; u=t-c[0]; d=C[j+1][0]-c[0]; q=SEQ[j]
    if c[2]==0 or len(q)==1 or n in STEP: a=base(f.pic(C,j,u))
    else: v=min(.9999,u/d)*(len(q)-1); k=int(v); a=between(q[k],q[k+1],v-k)
    x,y,v=AIM[n]; z=(Z0.get(n,1.3) if c[5]=='z' else 1.03)+v*u+.04*np.exp(-u*10)*(j>0); s_=SHK.get(n,1.5)
    for h0,h in HIT:
        if h0<=t<h0+.45: s_+=h*(1-(t-h0)/.45)
    if K['sil']<=t<K['pop']: s_=0
    dx=s_*(.7*np.sin(t*9.1)+.5*np.sin(t*23+1)); dy=s_*(.6*np.sin(t*10.7+2)+.5*np.sin(t*27)); z+=s_*.0016
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*VF; o+=(GR[i%6]*.018)[...,None]*(.35+1.1*np.sqrt(np.clip(o,0,1))*(1-np.clip(o,0,1)))
    if 0<=t-K['pop']<.12: o=o+.55*(1-(t-K['pop'])/.12)
    o=np.clip(o,0,1); put(o,TRUE,110)
    if S[3]-.05<=t<E[3]: put(o,DATE,205)
    for a0,b0,w,col in CP:
        if a0<=t<b0:
            if w not in CW: CW[w]=word(w,col=col)
            put(o,CW[w],int(1345+12*(1-min(1,(t-a0)/.06))))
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
        cv2.setNumThreads(1); q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -threads 1 -preset veryfast -crf 20 -maxrate 5600k -bufsize 11M -pix_fmt yuv420p {f.TMP}/h{h}.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(*((0,N//2),(N//2,N))[h]): q.stdin.write(frame(i).tobytes())
        q.stdin.close(); assert q.wait()==0
