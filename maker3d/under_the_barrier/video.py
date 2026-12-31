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
AIM=dict(hook=(650,1050,.07,1700),hookm=(620,850,.10,1640),hookmz=(640,850,.14,1640,1.28),hookd=(540,1100,.11,560),wallw=(500,900,.06,1660),wall2=(560,850,.07,1660),wall2z=(700,800,.09,1660,1.3),dance=(540,750,.06,1660),danceS=(560,850,.07,1660),apart=(500,800,.06,1700),apartz=(480,800,.10,1700,1.45),
 sheO=(330,1000,.07,1690),sheOz=(330,1050,.10,1690,1.3),office=(540,750,.07,1660),form=(540,1250,.10,1760),sco=(560,900,.05,1660),scoz=(740,600,.09,1660,1.5),sly=(560,1100,.08,560),tape=(560,900,.06,1690),tapez=(570,900,.08,1690,1.2),
 car=(640,900,.06,1690),carz=(900,1150,.08,1690,1.25),high=(500,850,.06,1660),noglass=(500,900,.06,1690),two=(500,850,.06,1660),twoz=(750,800,.09,1660,1.35),mumY=(540,850,.07,1690),behind=(450,900,.07,1660),mumT=(1080,830,.05,1660,1.36),mumz=(620,850,.08,1640),lidc=(1080,830,.02,1660,1.36),
 arrive=(320,1100,.05,1660),sweat=(540,1100,.08,560),sweatz=(540,1100,.10,560,1.25),custom=(420,850,.07,1660),roll=(560,1050,.05,1700),face=(540,1150,.10,560),facez=(540,1150,.12,1720,1.3),slal=(540,900,.05,1660),slal2=(540,950,.05,1660),gshock=(560,500,.10,1660),gpoint=(500,550,.09,1660),gpointz=(500,550,.12,1660,1.35),pov=(540,850,.06,1500),low=(620,800,.10,1660),still=(1080,930,.10,1660,1.28),
 out=(560,900,.04,1660),skid=(560,900,.06,1690),hug=(540,850,.08,1690),mumJ=(500,850,.08,1690),two2=(560,700,.06,1660),two2z=(560,600,.09,1660,1.25),two2q=(560,600,.05,1660,1.42),helt=(600,850,.07,1660),run2=(540,1100,.08,560),under=(1080,930,.05,1660,1.15),ghead=(400,750,.07,1690),gheadz=(420,700,.06,1690,1.08),bars=(560,900,.07,1690),pass_=(0,0,0,0),same=(540,1080,.07,1690),samez=(540,1080,.05,1690,1.10))
AIM['pass']=(480,800,.07,1690)
SHK=dict(hook=4,hookm=3,hookmz=4,hookd=3,mumT=1,mumz=2,face=2,facez=3,slal=5,slal2=6,gshock=5,gpoint=4,gpointz=6,pov=7,low=5,out=9,skid=2,run2=3,under=6,lidc=1,sweat=1,sweatz=1.5)
tag=word('TRUE STORY',64,'#ffffff'); src=word('BERLIN, MAY 1963',72,'#ffd23c'); inch=word('37.5 INCHES',150,'#ffd23c'); cnt3=[word(x,330,'#ff3b30') for x in '321']
hits=[(at(0,1)-.03,12),(at(2,1,.38),12),(at(5,3,.93),14),(at(6,1),6),(at(7,1),14),(at(7,3,.42),8),(at(7,3,.42)+.33,8),(at(7,3,.42)+.66,8),(at(7,5),10),(k['out'],22),(at(9,3)-.03,14),(k['him'],16),(at(4,1,.62),8)]
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=(fr[i].get('z') or fr[i]['sh']); a=pic(K[i]); x,y,v,cy,*z0=AIM[sh]; z=(z0[0] if z0 else 1.015)+v*u+(.07*np.exp(-u*11) if j else 0); q=SHK.get(sh,0)
    for h0,h in hits:
        if h0<=t<h0+.45: q=max(q,h*(1-(t-h0)/.45)+q)
    if k['sil1']<=t<k['out'] or k['sil2']<=t<k['him']: q=0
    dx,dy=q*np.sin(t*41),q*np.cos(t*53); z+=q*.0022
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if fr[i]['sh'] in('hookm','mumz'): o=cv2.convertScaleAbs(o,alpha=1.35,beta=4)
    for t0 in(k['out'],k['him']):
        if 0<=t-t0<.14: o=cv2.convertScaleAbs(o,alpha=1,beta=190*(1-(t-t0)/.14))
    if t<1.9: put(o,hook,235)
    put(o,tag,95)
    if at(1,0)<=t<at(1,2)-.05: put(o,src,190)
    if at(3,2)<=t<at(4,0)-.05: put(o,inch,330)
    for j_ in range(3):
        q_=t-at(7,3,.42)-.33*j_
        if 0<=q_<.33: put(o,cnt3[j_],260)
    for a0,b0,w,c in cp:
        if a0<=t<b0:
            if w not in cw: cw[w]=word(w,124,c)
            put(o,cw[w],int(cy-124+16*(1-min(1,(t-a0)/.07))))
    return o
if sys.argv[1]=='still': im=[cv2.resize(frame(min(len(fr)-1,int(float(t)*30))),(300,533),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]; n=6; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite('/tmp/r4/st.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])[...,::-1])
else:
    miss={h for h in K if not os.path.exists(f'{f.FD}/{h}.jpg')}; assert not miss,len(miss)
    q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/r4/s.wav -c:v libx264 -preset medium -crf 18 -maxrate 12M -bufsize 24M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/r4/o.mp4',shell=True,stdin=subprocess.PIPE)
    for i in range(len(fr)): q.stdin.write(frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; shutil.move('/tmp/r4/o.mp4',f'../../videos/{f.SLUG}.mp4'); print('ok')
