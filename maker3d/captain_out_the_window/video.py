"""python3 video.py still t.. | render   -> frames, colour, captions and sound together"""
import sys,re,subprocess,shutil,cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; T,tl,k,fr=f.plan(); K=[f.key(d) for d in fr]; _c={}; a_=k['a']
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
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper(),{13:'#ffd23c'}.get(n_,'#ffffff'))); x+=d
C=[c[0] for c in f.cutlist(k)[:-1]]; cuts=[max(0,int(np.ceil(c*30-1e-6))) for c in C]+[len(fr)]
hook=word(f.HOOK,120,'#ffd23c',1000)
AIM=dict(hook=(480,800,.05,1450),hook2=(480,760,.06,1450),face=(600,760,.10,1500),wide=(500,900,.03,1450),dive=(450,900,.04,1500),dive2=(700,1000,.04,1560),pop=(560,900,.03,1560),wing=(300,1200,.05,1450),cabin=(560,820,.05,1600),cabinx=(540,820,.06,1600),calm=(400,1000,.05,1650),legs=(640,900,.05,1600),grab=(560,1000,.05,1600),sface=(560,900,.07,1600),cop=(520,900,.07,1600),copy=(520,900,.06,1600),three=(560,900,.05,1650),blast=(640,900,.06,1650),land=(560,1100,.03,1560),bolts=(660,1200,.05,1640),boltz=(700,1100,.05,1700),end=(600,900,.035,1640))
SHK=dict(hook=7,hook2=7,face=5,blast=9,legs=7,grab=7,sface=6,cop=5,copy=5,three=6,dive=6,dive2=6,wing=7,cabinx=8,pop=5)
tag=word('TRUE STORY',64,'#ffffff'); src=word('REAL FLIGHT, 10 JUNE 1990',54,'#ffd23c'); L84=word('84 OF 90 BOLTS',110,'#ff5a4a'); OKL=word('RIGHT SIZE',62,'#ffffff'); BAD=word('TOO THIN',62,'#ff5a4a')
def shift(w,dx): return np.roll(w[0],dx,1),np.roll(w[1],dx,1)
OKL,BAD=shift(OKL,-270),shift(BAD,270)
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=fr[i]['sh']; a=pic(K[i]); x,y,v,cy=AIM[sh]; z=1.015+v*u+(.07*np.exp(-u*11) if j else 0); q=SHK.get(sh,0)
    if k['bang']<=t<k['bang']+.5: q=22*(1-(t-k['bang'])*2)+6
    if t>=k['sil']-.9 and sh=='hook' and t>5: q=0
    if a_(10,.32)<=t<a_(10,.32)+.4: q=14
    dx,dy=q*np.sin(t*41),q*np.cos(t*53); z+=q*.0018
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if t>5 and sh=='hook': g=o.mean(2,keepdims=True); o=(g*.75+o*.25).astype(np.uint8)
    for t0 in(k['bang'],k['alive']):
        if 0<=t-t0<.14: o=cv2.convertScaleAbs(o,alpha=1,beta=190*(1-(t-t0)/.14))
    if t<2.2: put(o,hook,235)
    put(o,tag,95)
    if a_(1)<=t<a_(2): put(o,src,190)
    if sh=='bolts': put(o,L84,175); put(o,OKL,345); put(o,BAD,345)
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
