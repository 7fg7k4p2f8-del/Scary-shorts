"""python3 video.py sheet | render : pictures -> smooth motion (optical flow between pictures), film look (grain, soft glow, hand-held drift), captions, sound"""
import sys,re,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); nx,ny=(xx-W/2)/(H/2),(yy-H/2)/(H/2); VF=np.clip(1.07-.36*(nx*nx+ny*ny),.3,1)[...,None]; g_=np.random.default_rng(1); _c={}; _f={}
GR=[cv2.GaussianBlur(g_.normal(size=(H,W)).astype(np.float32),(0,0),.8)*2.3 for _ in range(6)]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True)
WARM={'old','coup','coch'}; FLOWN=set(); STEP={'inside','cosh','die','warn','mcw','scr','ball','strike','strike2','hook','hookb','top','swi'}
def base(p):
    n=f.name(p)
    if n not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        a=cv2.imread(f'{f.FD}/{n}.jpg'); a=np.full((H,W,3),60,np.uint8) if a is None else cv2.resize(a[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.45,cv2.GaussianBlur(a,(0,0),1.8),-.45,0).astype(np.float32)/255
        m=a.mean(2,keepdims=True); a=m+(a-m)*(.86 if p[0] in WARM else 1.12); a=a*np.float32([.93,1.,1.14] if p[0] in WARM else [1.0,1.,1.02]); a=np.clip(a,0,1); a=1-(1-a)**1.34; a=a+.14*(a*a*(3-2*a)-a)*2; b=cv2.GaussianBlur(np.clip(a-.6,0,1),(0,0),28); _c[n]=np.clip(1-(1-a)*(1-.40*b),0,1).astype(np.float32)
    return _c[n]
def flow(p,q):      # coarse to fine with big patches, so that a fast plane is followed; where the two directions disagree nothing is mixed
    k=(p,q)
    if k not in _f:
        if len(_f)>2: _f.pop(next(iter(_f)))
        sc=lambda x,w:cv2.cvtColor((np.clip(cv2.resize(x,(w,w*16//9),interpolation=cv2.INTER_AREA),0,1)**.6*255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
        def one(a,b):
            F=None
            for w in(135,270,540):
                D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1 if w==540 else 0); D.setPatchSize(8 if w>135 else 12); D.setPatchStride(3); D.setGradientDescentIterations(40); u=sc(a,w),sc(b,w)
                if F is not None: F=(cv2.resize(F,(w,w*16//9))*2).astype(np.float32)
                F=D.calc(u[0],u[1],F); F=cv2.medianBlur(F,5)
            return cv2.resize(cv2.GaussianBlur(F,(0,0),2),(W,H))*2
        A,B_=one(base(p),base(q)),one(base(q),base(p)); _f[k]=(A,B_)
    return _f[k]
def between(p,q,t):
    if t<.03: return base(p)
    if t>.97: return base(q)
    F,B=flow(p,q); R=lambda a,v:cv2.remap(a,(xx+v[...,0]).astype(np.float32),(yy+v[...,1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a,b=R(base(p),-F*t),R(base(q),-B*(1-t)); e=cv2.GaussianBlur(abs(a-b).max(2),(0,0),6); h=np.clip((e-.05)/.07,0,1)[...,None]; w=t*(1-h)+h*(1. if t>.5 else 0.); return a*(1-w)+b*w
def word(t,sz=118,col='#ffffff',mw=950):
    g=ImageFont.truetype(AF,sz)
    while g.getlength(t)>mw: sz-=4; g=ImageFont.truetype(AF,sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,g,'mm',stroke_width=10,stroke_fill='#000'); a=np.array(im).astype(np.float32)/255; return a[...,:3],a[...,3:]
def put(o,w,y): c,a=w; r=o[y:y+len(c)]; r[:]=r*(1-a)+c*a
K,C=f.plan(); CP=[]; CW={}; S=[a for a,_,_ in K['sub']]; E=[b for _,b,_ in K['sub']]
for n_,(a,b,s) in enumerate(K['sub']):
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?:]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(4 if q[-1] in '.,!?:' else 1)+(9 if '1969' in q else 5 if '36' in q or '16' in q else 3 if 'S-C-E' in q else 0) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); CP.append((x,x+d,q.rstrip('.,:').upper(),'#ffd23c' if n_ in(0,2,11,21) else '#ffffff')); x+=d
# centre of the slow zoom x,y and speed
AIM=dict(hook=(540,560,.05),hookb=(560,700,.08),inside=(700,900,.05),cosh=(560,800,.06),climb=(540,800,.03),pad=(500,800,.03),calm=(700,900,.06),strike=(540,700,.06),strike2=(540,800,.05),die=(560,800,.05),warn=(540,800,.06),ball=(560,900,.06),coal=(560,780,.09),goal=(540,780,.09),mcw=(540,900,.05),scr=(560,860,.07),mcf=(640,900,.06),boal=(560,760,.07),enfz=(560,820,.06),enrem=(560,820,.07),old=(560,800,.07),ensay=(540,760,.07),twop=(330,820,.10),bopz=(560,780,.08),copz=(560,780,.09),beid=(560,780,.06),berc=(540,760,.07),swi=(540,950,.05),joy=(600,900,.07),enjo=(560,800,.07),away=(540,800,.03),moon=(540,900,.03),bejo=(560,800,.06),two=(330,820,.09),hide=(560,820,.06),bogu=(560,800,.06),top=(540,800,.05),space=(540,900,.05),burn=(540,900,.03),fall=(540,860,.04),mctn=(620,900,.06),entn=(560,860,.07),botn=(560,800,.07),coup=(540,900,.05),chute=(540,840,.03),chute2=(540,900,.03),coch=(540,900,.05))
Z0={'enfz':1.26,'old':1.45,'two':1.42,'twop':1.42,'hide':1.28,'bogu':1.25,'coup':1.30,'coch':1.30,'joy':1.25,'scr':1.35,'space':1.35}
SHK=dict(hook=6,hookb=9,inside=10,cosh=9,climb=5,pad=6,calm=3,strike=7,strike2=9,die=7,warn=6,ball=6,coal=6,goal=6,copz=4,beid=3,berc=3,away=4,burn=10,fall=6,chute=3,chute2=4,top=3)
at=lambda i,u:S[i]+(E[i]-S[i])*u; HIT=[(0,26),(at(0,.62),12),(S[1]-.07,22),(S[3]-.1,10),(at(4,.64),30),(at(5,.52),30),(S[6]-.05,10),(at(7,.5),8),(S[9]-.05,6),(at(12,.72),8),(K['ck'],12),(S[14]-.05,10),(S[16]-.07,10),(S[17]-.05,12),(at(18,.62),8),(S[19]-.1,12),(K['pop'],26)]; WHT=[(0,.55),(S[1]-.07,.6),(at(4,.64),.9),(at(5,.52),.9),(K['pop'],.5)]
ST=[c[0] for c in C]; TRUE=word('TRUE STORY',62); DATE=word('NOVEMBER 14, 1969',64,'#ffd23c'); DATE2=word('NOVEMBER 24, 1969',64,'#ffd23c'); SEQ={}
for j in range(len(C)-1): SEQ[j]=list(dict.fromkeys(f.pic(C,j,i/60) for i in range(int((C[j+1][0]-C[j][0])*60)+1)))
def rain(seed):
    g=np.random.default_rng(seed); a=np.zeros((H,W),np.float32)
    for _ in range(420): x,y,l=int(g.integers(0,W)),int(g.integers(0,H)),int(g.integers(40,130)); cv2.line(a,(x,y),(x-l//9,y+l),float(g.uniform(.25,.9)),1+int(g.random()<.25),cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),.9)
RN=[rain(q) for q in range(4)]; RAIN=dict(hook=.20,hookb=.20,climb=.20,pad=.26,strike=.22,strike2=.22)
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(C[:-1]) if c[0]<=t+1e-6)
    if t>=K['END']: return np.zeros((H,W,3),np.uint8)
    c=C[j]; n=c[1]; u=t-c[0]; d=C[j+1][0]-c[0]; q=SEQ[j]
    if c[2]==0 or len(q)==1 or n in STEP and n not in FLOWN: a=base(f.pic(C,j,u))
    else: v=min(.9999,u/d)*(len(q)-1); k=int(v); a=between(q[k],q[k+1],v-k)
    x,y,v=AIM[n]; z=(Z0.get(n,1.3) if c[5]=='z' else 1.03)+v*u+.04*np.exp(-u*10)*(j>0); s_=SHK.get(n,1.5)
    for h0,h in HIT:
        if h0<=t<h0+.45: s_+=h*(1-(t-h0)/.45)
    if K['sil']+.3<=t<S[21]-.07: s_=0
    dx=s_*(.7*np.sin(t*9.1)+.5*np.sin(t*23+1)); dy=s_*(.6*np.sin(t*10.7+2)+.5*np.sin(t*27)); z+=s_*.0016
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*VF; o+=(GR[i%6]*.018)[...,None]*(.35+1.1*np.sqrt(np.clip(o,0,1))*(1-np.clip(o,0,1)))
    if n in RAIN:
        R_=RN[i%4]; k_=(i*97)%H; o+=np.roll(R_,k_,0)[...,None]*RAIN[n]
    for h0,h in WHT:
        if 0<=t-h0<.20: o=o+h*(1-(t-h0)/.20)**1.5
    o=np.clip(o,0,1); put(o,TRUE,110)
    if S[3]-.05<=t<E[3]+.1: put(o,DATE,205)
    if S[19]-.05<=t<E[19]+.05: put(o,DATE2,205)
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
        cv2.setNumThreads(1); q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -threads 1 -preset veryfast -crf 21 -maxrate 4700k -bufsize 9M -pix_fmt yuv420p {f.TMP}/h{h}.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(*((0,N//2),(N//2,N))[h]): q.stdin.write(frame(i).tobytes())
        q.stdin.close(); assert q.wait()==0
