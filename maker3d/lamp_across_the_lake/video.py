"""python3 video.py still t.. | render   -> frames, light glow, captions and sound together"""
import sys,re,subprocess,shutil,cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; T,tl,k,fr=f.plan(); K=[f.key(d) for d in fr]; _c={}
def pic(h):
    if h not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        p=f'{f.FD}/{h}.jpg'
        if not os.path.exists(p): return np.zeros((H,W,3),np.uint8)
        a=cv2.resize(cv2.imread(p)[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.3,cv2.GaussianBlur(a,(0,0),1.6),-.3,0).astype(np.float32)
        s=cv2.resize(np.clip(a-205,0,50)*5,(270,480),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(s,(0,0),4)*.5+cv2.GaussianBlur(s,(0,0),16)*.9; g*=np.float32([1,.82,.55]); a=a*1.07+cv2.resize(g,(W,H)); _c[h]=np.clip(a,0,255).astype(np.uint8)
    return _c[h]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True); FO=lambda s:ImageFont.truetype(AF,s)
def word(t,sz,col,mw=940):
    g=FO(sz)
    while g.getlength(t)>mw: sz-=4; g=FO(sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,g,'mm',stroke_width=11,stroke_fill='#000'); a=np.array(im).astype(np.float32); return a[...,:3],a[...,3:]/255
def put(o,w,y): c,a=w; r=o[y:y+len(c)]; r[:]=(r*(1-a)+c*a).astype(np.uint8)
cp=[]; cw={}
for n_,(a,b,s) in enumerate(tl):
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(3 if q[-1] in '.,!' else 1) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper(),'#ffd89a' if n_>=8 else '#ffffff')); x+=d
cuts=[0]+[i for i in range(1,len(fr)) if (fr[i]['sh'],fr[i].get('cam_') if fr[i]['sh']=='face' else 0)!=(fr[i-1]['sh'],fr[i-1].get('cam_') if fr[i-1]['sh']=='face' else 0)]+[len(fr)]
hook=word(f.HOOK,140,'#ffd23c',1000)
# zoom centre, zoom per second, caption height
AIM=dict(over=(700,800,.012,1500),face=(520,640,.03,1420),side=(560,700,.014,400),cab=(520,900,.09,1420),row=(540,1150,.02,560),door=(420,980,0,1430),hand=(620,560,.035,1390),her=(540,700,.05,1430),blind=(520,800,.018,1500),press=(740,850,.03,1500),end=(620,850,.045,1560))
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts) if c<=i); u=(i-cuts[j])/30; sh=fr[i]['sh']; a=pic(K[i]); x,y,v,cy=AIM[sh]; z=1.01+v*u
    if sh=='hand' and t>k['dead']: z+=.22*f.ez((t-k['dead'])/.5)
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z],[0,z,y-y*z]]),(W,H),flags=cv2.INTER_LINEAR)
    if t<1.8: put(o,hook,200)
    for a0,b0,w,c in cp:
        if a0<=t<b0:
            if w not in cw: cw[w]=word(w,118,c)
            put(o,cw[w],int(cy-118+16*(1-min(1,(t-a0)/.07))))
    e=(T-t)/.35
    return o if e>1 else (o*max(0,e)).astype(np.uint8)
if sys.argv[1]=='still': im=[cv2.resize(frame(min(len(fr)-1,int(float(t)*30))),(324,576),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]; n=6; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite('/tmp/r3/st.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])[...,::-1])
else:
    miss={h for h in K if not os.path.exists(f'{f.FD}/{h}.jpg')}; assert not miss,len(miss)
    q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/r3/s.wav -c:v libx264 -preset medium -crf 18 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/r3/o.mp4',shell=True,stdin=subprocess.PIPE)
    for i in range(len(fr)): q.stdin.write(frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; shutil.move('/tmp/r3/o.mp4',f'../../videos/{f.SLUG}.mp4'); print('ok')
