"""python3 video.py still t.. | render   -> puts frames, captions and sound together"""
import sys,re,subprocess,shutil,cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; T,tl,k,fr=f.plan(); K=[f.key(d) for d in fr]; _c={}
def pic(h):
    if h not in _c:
        if len(_c)>4: _c.pop(next(iter(_c)))
        p=f'{f.FD}/{h}.jpg'
        if not os.path.exists(p): return np.zeros((H,W,3),np.uint8)
        a=cv2.resize(cv2.imread(p)[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0); _c[h]=a
    return _c[h]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True); FO=lambda s:ImageFont.truetype(AF,s)
def word(t,sz,col,mw=940):
    g=FO(sz)
    while g.getlength(t)>mw: sz-=4; g=FO(sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,g,'mm',stroke_width=11,stroke_fill='#000'); a=np.array(im).astype(np.float32); return a[...,:3],a[...,3:]/255
def put(o,w,y): c,a=w; r=o[y:y+len(c)]; r[:]=(r*(1-a)+c*a).astype(np.uint8)
cp=[]; cw={}
for a,b,s in tl:
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(3 if q[-1] in '.,!' else 1) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper())); x+=d
cuts=[0]+[i for i in range(1,len(fr)) if (fr[i]['cam'],fr[i].get('nite'))!=(fr[i-1]['cam'],fr[i-1].get('nite'))]+[len(fr)]
hook=word(f.HOOK,150,'#ffd23c',1000)
AIM={'wide':(540,1080),'room':(540,900),'top':(540,900),'seat':(560,960)}
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts) if c<=i); u=(i-cuts[j])/30; d=fr[i]; a=pic(K[i]); z=1+.05*np.exp(-u*8)*(j>0)+(.07*u/3 if d['cam']!='room' else .008*u)
    if d['cam']=='seat' and t>k['end']: z+=.10*f.ez((t-k['end'])/.35)
    x,y=AIM[d['cam']]; o=cv2.warpAffine(a,np.float32([[z,0,x-x*z],[0,z,y-y*z]]),(W,H),flags=cv2.INTER_LINEAR)
    if j and u<.13: o=cv2.convertScaleAbs(o,alpha=1,beta=70*(1-u/.13))
    if t<1.7: put(o,hook,230)
    if 'digger' in d: 
        n=str(int(200*d['digger'][0]))+' BUCKETS'; put(o,word(n,84,'#ffd23c'),250)
    for a0,b0,w in cp:
        if a0<=t<b0:
            if w not in cw: cw[w]=word(w,120,'#ffffff')
            e=min(1,(t-a0)/.07); put(o,cw[w],int({'wide':820,'top':1440,'room':1440,'seat':1500}[d['cam']]+18*(1-e)))
    return o
if sys.argv[1]=='still': im=[cv2.resize(frame(int(float(t)*30)),(290,516),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]; n=7; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite('/tmp/r3/st.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])[...,::-1])
else:
    miss={h for h in K if not os.path.exists(f'{f.FD}/{h}.jpg')}; assert not miss,len(miss)
    q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/r3/s.wav -c:v libx264 -preset fast -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest /tmp/r3/o.mp4',shell=True,stdin=subprocess.PIPE)
    for i in range(len(fr)): q.stdin.write(frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; shutil.move('/tmp/r3/o.mp4',f'../videos/{f.SLUG}.mp4'); print('ok')
