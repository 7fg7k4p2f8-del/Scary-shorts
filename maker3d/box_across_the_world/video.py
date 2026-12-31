"""python3 video.py still t.. | render   -> frames, colour, captions and sound together"""
import sys,re,subprocess,shutil,cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; T,tl,k,fr=f.plan(); K=[f.key(d) for d in fr]; _c={}; at=k['at']
def pic(h):
    if h not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        p=f'{f.FD}/{h}.jpg'
        if not os.path.exists(p): return np.zeros((H,W,3),np.uint8)
        a=cv2.resize(cv2.imread(p)[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0).astype(np.float32)/255
        g=a.mean(2,keepdims=True); a=g+(a-g)*1.22; a=np.clip(a,0,1); a=a+.16*(a*a*(3-2*a)-a)*2; a*=np.float32([1.03,1.0,.965]); _c[h]=(np.clip(a,0,1)*255).astype(np.uint8)
    return _c[h]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True); FO=lambda s:ImageFont.truetype(AF,s)
def word(t,sz,col,mw=940):
    g=FO(sz)
    while g.getlength(t)>mw: sz-=4; g=FO(sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,g,'mm',stroke_width=11,stroke_fill='#000'); a=np.array(im).astype(np.float32); return a[...,:3],a[...,3:]/255
def put(o,w,y): c,a=w; y=max(0,y); r=o[y:y+len(c)]; c,a=c[:len(r)],a[:len(r)]; r[:]=(r*(1-a)+c*a).astype(np.uint8)
cp=[]; cw={}
for a,b,s,n_ in k['sub']:
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(3 if q[-1] in '.,!' else 1) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper(),{11:'#ffd23c'}.get(n_,'#ffffff'))); x+=d
C=[c[0] for c in f.cutlist(k)[:-1]]; cuts=[max(0,int(np.ceil(c*30-1e-6))) for c in C]+[len(fr)]
hook=word(f.HOOK,150,'#ffd23c',1000)
# shot: centre of the slow zoom x,y, zoom speed, caption height, start zoom
AIM=dict(hook=(300,1050,.10,1700),face=(420,820,.10,1620),load=(560,1000,.05,1600),london=(500,900,.05,1600),broke=(540,850,.08,1600),brokez=(540,850,.09,1640),cal=(540,1200,.05,1770),fare=(540,1200,.06,1690),idea=(540,800,.08,1640),label=(500,950,.07,1740),labelz=(500,800,.10,1760,1.3),labelq=(420,1300,.06,700,1.0),
 seal=(540,950,.04,1690),fog=(500,1300,.06,700),fogz=(420,1400,.08,760,1.35),wait=(400,900,.05,1600),waitz=(500,850,.08,1640),fly=(540,950,.04,1500),dropx=(540,950,.05,1600),peek=(540,800,.05,1150),pee=(540,850,.06,1640),drop=(540,700,.05,1620),hush=(420,850,.10,1640),can=(560,1000,.12,1600),
 paris=(500,900,.06,1700),canz=(560,1000,.18,1600,1.35),parisz=(500,900,.06,1660),blame=(460,850,.06,1640),heat=(540,1250,.10,700),heat0=(540,1150,.10,700),dump=(540,1000,.03,1600),flip=(760,1250,.10,700),flipz=(900,1150,.06,560),flipzz=(900,1150,.07,560),leave=(540,1000,.04,1660),load2=(540,1000,.05,1600),listen=(420,850,.08,1660),
 aussie=(540,850,.05,1700),aussiez=(480,800,.08,1660),win=(540,700,.05,1180),winz=(540,640,.10,1180,1.5),stuck=(540,850,.08,1640),beer=(540,850,.07,1640),hole=(540,900,.06,1600),holez=(600,950,.10,1600,1.5),road=(540,900,.04,1660),home=(540,900,.05,1690),homez=(480,820,.07,1660),homey=(480,900,.10,1660,1.35),
 phone=(540,800,.08,1640),news=(540,900,.04,1720),boss=(560,850,.07,1660),bill=(540,1100,.08,1770),think=(540,850,.06,1640),thinkz=(540,850,.10,1640,1.3),end=(540,800,.10,1680),nil=(540,1100,.08,1770),endz=(540,750,.09,1660))
SHK=dict(hook=4,face=3,load=2,fly=4,drop=12,dropx=9,dump=5,flip=3,load2=3,wait=1.5,aussie=5,aussiez=6,boss=6,phone=3,beer=1,peek=3,pee=3,can=3)
tag=word('TRUE STORY',64,'#ffffff'); src=word('LONDON, 1964',72,'#ffd23c'); hits=[(at(3,0,.95),14),(at(4,3,.35),14),(at(6,1,.25),8),(at(6,1,.5),8),(at(6,1,.86),20),(at(8,0)-.04,14),(at(2,2,.62),8),(k['him'],16),(k['him']+.42,14),(at(9,3)-.04,10)]
_r=np.random.default_rng(4); FOG=[cv2.GaussianBlur(cv2.resize(_r.random((7,9)).astype(np.float32),(2*W,H),interpolation=cv2.INTER_CUBIC),(0,0),60) for _ in range(2)]
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=fr[i].get('z') or fr[i]['sh']; a=pic(K[i]); x,y,v,cy,*z0=AIM[sh]; z=(z0[0] if z0 else 1.015)+v*u+(.07*np.exp(-u*11) if j else 0); q=SHK.get(sh,0)
    for h0,h in hits:
        if h0<=t<h0+.45: q=max(q,h*(1-(t-h0)/.45)+q)
    if k['sil1']<=t<k['out'] or k['sil2']<=t<k['him']: q=0
    dx,dy=q*np.sin(t*41),q*np.cos(t*53); z+=q*.0022
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if fr[i]['sh']=='fog' and sh!='labelq':   # drifting fog
        m=sum(np.roll(F,int(t*s_),1)[:,:W] for F,s_ in zip(FOG,(60,-38)))/2; m=np.clip((m-.30)*1.5+.18,0,.80)[...,None]; o=(o*(1-m)+np.float32([176,186,204])*m).astype(np.uint8)
    if sh in('heat','heat0','leave','flip'):   # hot shimmer and warm glow
        X_,Y_=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); o=cv2.remap(o,X_+2.6*np.sin(Y_/17+t*9),Y_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); o=np.clip(o*np.float32([1.07,1.0,.86]),0,255).astype(np.uint8)
    for t0 in(k['out'],k['him']):
        if 0<=t-t0<.14: o=cv2.convertScaleAbs(o,alpha=1,beta=190*(1-(t-t0)/.14))
    if t<1.9: put(o,hook,235)
    put(o,tag,95)
    if at(1,0)<=t<at(1,2)-.05: put(o,src,190)
    for a0,b0,w,c in cp:
        if a0<=t<b0:
            if w not in cw: cw[w]=word(w,124,c)
            put(o,cw[w],int(cy-124+16*(1-min(1,(t-a0)/.07))))
    return o
if sys.argv[1]=='still': im=[cv2.resize(frame(min(len(fr)-1,int(float(t)*30))),(300,533),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]; n=6; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite('/tmp/r3/st.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])[...,::-1])
else:
    miss={h for h in K if not os.path.exists(f'{f.FD}/{h}.jpg')}; assert not miss,len(miss)
    q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/r3/s.wav -c:v libx264 -preset medium -crf 18 -maxrate 12M -bufsize 24M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/r3/o.mp4',shell=True,stdin=subprocess.PIPE)
    for i in range(len(fr)): q.stdin.write(frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; shutil.move('/tmp/r3/o.mp4',f'../../videos/{f.SLUG}.mp4'); print('ok')
