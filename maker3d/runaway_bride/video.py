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
for n_,(a,b,s) in enumerate(tl):
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(3 if q[-1] in '.,!' else 1) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper(),{4:'#ffc2dc',7:'#ff9ad0',8:'#ff9ad0',9:'#ff9ad0'}.get(n_,'#ffffff'))); x+=d
C=[c[0] for c in f.cutlist(k)[:-1]]; cuts=[max(0,int(np.ceil(c*30-1e-6))) for c in C]+[len(fr)]
hook=word(f.HOOK,150,'#ffd23c',1000)
# zoom centre, zoom per second, caption height
AIM=dict(run=(540,850,.02,1520),gface=(560,560,.14,1560),van=(540,900,.03,430),bike=(540,560,.04,1560),chase=(560,900,.03,430),park=(560,900,.03,1560),hide=(660,900,.12,1560),alarm=(540,900,.12,430),burst=(500,900,.03,430),lump=(480,950,.10,1560),bride=(560,1020,.10,1600),guard=(540,900,.05,1600),grab=(540,950,.16,430),pull=(540,900,.05,1600),gx=(560,900,.10,1600),reveal=(540,900,.10,430),oma=(540,1300,.05,470),omat=(620,1100,.05,430),aisle=(540,1000,.03,1440))
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=fr[i]['sh']; a=pic(K[i]); x,y,v,cy=AIM[sh]; z=1.015+v*u+(.07*np.exp(-u*11) if j else 0); q=dict(run=5,bike=6,chase=5,burst=6,guard=7,van=4,alarm=6,grab=4).get(sh,0)
    if k['cut']<=t<a_(6)-.08: q=0
    if sh=='gx' and u<.25: q=9
    dx,dy=q*np.sin(t*41),q*np.cos(t*53); z+=q*.0018
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if k['alarm']<=t<k['cut'] and sh not in('alarm',): r=.16*max(0,np.sin((t-k['alarm'])*2*np.pi*2.6)); o=np.clip(o*np.float32([1+r,1-r*.7,1-r*.7]),0,255).astype(np.uint8)
    if j and sh in('gx','aisle','burst') and u<.12: o=cv2.convertScaleAbs(o,alpha=1,beta=90*(1-u/.12))
    if t<1.55: put(o,hook,170)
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
