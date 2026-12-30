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
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper(),{15:'#ffd23c'}.get(n_,'#ffffff'))); x+=d
C=[c[0] for c in f.cutlist(k)[:-1]]; cuts=[max(0,int(np.ceil(c*30-1e-6))) for c in C]+[len(fr)]
hook=word(f.HOOK,150,'#ffd23c',1000)
AIM=dict(hook=(560,700,.09,1480),eyes=(540,900,.10,1560),pat=(520,900,.08,1560),op=(560,900,.08,1560),knife=(620,900,.09,1640),opz=(560,800,.10,1640),ship=(640,1000,.03,1560),ship2=(500,1000,.04,1560),greet=(440,1050,.05,1560),wink=(540,800,.08,1620),wink2=(640,800,.07,1640),
 cert=(540,900,.05,1690),cert2=(540,900,.04,1690),tooth=(640,900,.06,1600),toothz=(560,800,.10,1640),read=(520,1050,.06,1600),flip=(560,1000,.07,1640),pull=(520,900,.05,1600),pullz=(460,700,.07,1640),carry=(540,900,.03,1600),wound=(500,900,.07,1600),look=(540,800,.10,1600),panic=(540,800,.12,1640),cram=(540,900,.10,1600),
 bull=(480,850,.09,1600),bullz=(500,800,.07,1600),wake=(560,900,.06,1640),cheer=(540,900,.05,1600),news=(540,900,.04,1690),newsz=(540,700,.05,1600),mum=(540,900,.07,1640),mumz=(540,900,.12,1640),real=(500,900,.07,1640),realz=(540,800,.10,1640),radio=(540,850,.07,1600),msg=(540,900,.05,1800),capm=(540,800,.06,1640),
 caught=(540,850,.06,1600),caughtz=(540,800,.10,1640),free=(560,800,.03,1640),party=(540,900,.05,1600),partyz=(540,800,.06,1640),door=(540,900,.09,1600),priest=(540,800,.06,1600),jaw=(540,850,.10,1600),priestz=(540,960,.09,1660))
SHK=dict(hook=6,eyes=4,op=4,opz=5,carry=8,wound=5,look=5,panic=5,flip=5,cram=5,capm=4,caught=4,ship=4,ship2=5)
tag=word('TRUE STORY',64,'#ffffff'); src=word('KOREAN WAR, 1951',62,'#ffd23c'); hits=[(at(2,0,.42),16),(k['out'],20),(k['him'],16),(at(5,1)-.05,14),(at(12,1,.5),12)]
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=fr[i]['sh']; a=pic(K[i]); x,y,v,cy=AIM[sh]; z=1.015+v*u+(.07*np.exp(-u*11) if j else 0); q=SHK.get(sh,0)
    for h0,h in hits:
        if h0<=t<h0+.45: q=max(q,h*(1-(t-h0)/.45)+q)
    if k['sil1']<=t<k['out'] or k['sil2']<=t<k['him']: q=0
    dx,dy=q*np.sin(t*41),q*np.cos(t*53); z+=q*.0018
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if t>=at(10,2)-.04 and t<at(11,0)-.1 and sh=='newsz': g=o.mean(2,keepdims=True); o=((g*.8+o*.2)*np.float32([1.,.82,.8])).astype(np.uint8)
    for t0 in(k['out'],k['him']):
        if 0<=t-t0<.14: o=cv2.convertScaleAbs(o,alpha=1,beta=190*(1-(t-t0)/.14))
    if t<2.2: put(o,hook,235)
    put(o,tag,95)
    if at(1,0)<=t<at(2,0)-.05: put(o,src,190)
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
