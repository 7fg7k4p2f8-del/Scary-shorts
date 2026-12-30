"""python3 video.py still t.. | sheet | render   -> frames, glow, falling snow, captions and sound together"""
import sys,re,subprocess,shutil,cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; T,tl,k,fr=f.plan(); K=[f.key(d) for d in fr]; _c={}
S=lambda w,n=0:f.spk(k,w,n)
GAIN=dict(trail=1.6,fp1=1.35,fp2=1.45,open=1.2,crawl=1.25,look=1.05,watch=1.2,dark=1.25,final2=1.15)
def pic(h,gn=1.):
    if h not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        p=f'{f.FD}/{h}.jpg'
        if not os.path.exists(p): return np.zeros((H,W,3),np.uint8)
        a=cv2.resize(cv2.imread(p)[...,::-1],(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0).astype(np.float32)/255; a=1-(1-np.clip(a,0,1))**gn
        g=a.mean(2,keepdims=True); a=g+(a-g)*1.0; a=np.clip(a,0,1); a=a+.10*(a*a*(3-2*a)-a)*2
        hot=np.clip(a[...,:1]-a[...,2:3]-.38,0,1)*np.clip(a.max(2,keepdims=True)-.5,0,1)*3.2; q=cv2.resize((a*hot).astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA); gl=cv2.GaussianBlur(q,(0,0),5)+.8*cv2.GaussianBlur(q,(0,0),18); a=1-(1-np.clip(a,0,1))*(1-np.clip(cv2.resize(gl,(W,H))*.8,0,1))      # embers glow
        _c[h]=(np.clip(a,0,1)*255).astype(np.uint8)
    return _c[h]
AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True); FO=lambda s:ImageFont.truetype(AF,s)
def word(t,sz,col,mw=940):
    g=FO(sz)
    while g.getlength(t)>mw: sz-=4; g=FO(sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,col,g,'mm',stroke_width=11,stroke_fill='#000'); a=np.array(im).astype(np.float32); return a[...,:3],a[...,3:]/255
def put(o,w,y): c,a=w; y=max(0,y); r=o[y:y+len(c)]; c,a=c[:len(r)],a[:len(r)]; r[:]=(r*(1-a)+c*a).astype(np.uint8)
CV={'N':'#ffffff','O':'#ffd23c','T':'#ff5a32'}; cp=[]; cw={}
for a,b,s,v in k['sub']:
    g=[]
    for w in s.split():
        if g and not re.search(r'[.,!?]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
        else: g.append(w)
    n=[len(q)+(3 if q[-1] in '.,!?' else 1) for q in g]; x=a
    for q,l in zip(g,n): d=(b-a)*l/sum(n); cp.append((x,x+d,q.rstrip('.,').upper(),CV[v])); x+=d
C=[c[0] for c in k['C'][:-1]]; NM=[c[1] for c in k['C'][:-1]]; cuts=[max(0,int(np.ceil(c*30-1e-6))) for c in C]+[len(fr)]
hook=word(f.HOOK,120,'#ffd23c',1000)
# zoom centre x,y, zoom speed per second, caption height
D=(540,860,.045,1560)
AIM=dict(hook=(540,760,.05,1560),cl1=(540,800,.10,1560),cl2=(540,800,.12,1560),cl3=(540,900,.14,1610),day1=(560,1000,.05,1700),cute=(560,1050,.05,1640),nofoot=(700,1000,.05,1640),nofoot2=(560,820,.04,1500),note=(540,900,.05,1500),watchf=(560,900,.05,1640),angryc=(540,1100,.07,1660),angry=(540,800,.05,1600),seven7=(540,900,.07,1600),old=(540,900,.06,1620),dont=(540,900,.06,1660),nbo=(620,900,.05,1640),jump=(540,1050,.06,1660),look=(480,820,.06,1600),real=(540,1080,.09,1690),final=(540,1100,.05,1700),final2=(640,900,.30,1690),crawl=(560,640,.10,1560),hug=(540,1000,.06,1690),hugz=(540,960,.08,1700),hugo=(540,900,.04,1640),fp1=(540,1000,.07,420),fp2=(540,900,.07,1600),trail=(600,800,.02,1640),open=(600,900,.09,1640),big=(700,1000,.05,1650),bigf=(600,800,.05,1640),field=(560,900,.05,1500),fieldc=(560,900,.06,1660),notef=(560,900,.05,1690),ring=(540,900,.02,1560),run=(480,900,.02,1640),seven=(540,900,.12,1640),sevenc=(540,800,.14,1660),bang=(560,860,.06,1600))
BASE=dict(crawl=1.22,sevenc=1.02)
OUT_={'hook':1,'cl1':1,'cl2':1,'cl3':.6,'day1':.8,'day1z':1,'nofoot':1,'nofoot2':.8,'day2':.8,'day2c':1,'arms':1,'night3':.8,'ring':1,'run':1.2,'seven7':1,'angry':1,'angryc':1,'carry':1,'sm1':1,'sm2':1,'sm3':1,'sm4':1,'field':1,'fieldc':.8,'notef':1,'hugo':1.1,'guard':1.1,'ruin':1.1,'nbo':.8,'slam':.8}
SHK=dict(bang=14,sm1=5,sm2=5,sm3=5,sm4=6,run=6,seven=3,sevenc=4,dont=2,angryc=2,final2=7,crawl=2)
rs=np.random.default_rng(1); FL=np.c_[rs.uniform(0,W,170),rs.uniform(0,H,170),rs.uniform(.35,1.6,170),rs.uniform(0,6.28,170)]
def snowfall(o,t,g):       # soft flakes, near ones bigger, faster and blurred
    for far in(1,0):
        l=np.zeros((H//2,W//2),np.float32)
        for x,y,z,p in FL:
            if (z<1.1)!=bool(far): continue
            X=(x+40*z*np.sin(t*.9+p)+t*45*z)%W; Y=(y+t*230*z)%H; cv2.circle(l,(int(X/2*8),int(Y/2*8)),int((.9+1.6*z*z)*8),.45+.35*far,-1,cv2.LINE_AA,3)
        l=cv2.GaussianBlur(l,(0,0),1.0 if far else 2.6); l=cv2.resize(l,(W,H))[...,None]*.75*g; o[:]=(o*(1-l)+np.float32([235,242,255])*l).astype(np.uint8)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=1-.42*np.clip(np.hypot((xx-W/2)/(W*.75),(yy-H/2)/(H*.62))-.45,0,1)[...,None]
BANG=S('Bang!'); FLS=[(S('There were'),.10,110),(BANG,.10,120)]; IMP=[(q,16) for q in k['sm']]+[(BANG,30),(S('And he slammed')+.45,18),(S('There were'),12),(k['sub'][-1][0]-.05,16)]
END=k['sub'][-1][1]+.10
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=NM[j]; x,y,v,cy=AIM.get(sh,D); a=pic(K[i],1.14*GAIN.get(sh,1.))
    if t>=END: return np.zeros((H,W,3),np.uint8)
    z=BASE.get(sh,1.)*(1.015+v*u+(.06*np.exp(-u*11) if j else 0)); q=SHK.get(sh,0)
    for t0,g in IMP:
        if t0-.03<=t<t0+.35: q=max(q,g*(1-(t-t0)/.38))
    dx,dy=q*np.sin(t*47),q*np.cos(t*59); z+=q*.0018
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if sh in OUT_: snowfall(o,t,OUT_[sh])
    o=(o*VG).astype(np.uint8)
    for t0,d,b in FLS:
        if 0<=t-t0<d: o=cv2.convertScaleAbs(o,alpha=1,beta=b*(1-(t-t0)/d))
    if t<1.36: put(o,hook,250)
    for a0,b0,w,c in cp:
        if a0<=t<b0:
            if (w,c) not in cw: cw[w,c]=word(w,124,c)
            put(o,cw[w,c],int(cy-124+16*(1-min(1,(t-a0)/.07))))
    return o
def grid(ts,out,n=8): im=[cv2.resize(frame(min(len(fr)-1,int(t*30))),(240,427),interpolation=cv2.INTER_AREA) for t in ts]; im+=[im[0]*0]*(-len(im)%n); cv2.imwrite(out,np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])[...,::-1])
if __name__=='__main__':
    if sys.argv[1]=='still': grid([float(t) for t in sys.argv[2:]],'/tmp/r3/st.jpg')
    elif sys.argv[1]=='sheet':
        c=[(cuts[j]+cuts[j+1])/60 for j in range(len(C))]; grid(c[:32],'/tmp/r3/st1.jpg'); grid(c[32:],'/tmp/r3/st2.jpg')
    else:
        miss={h for h in K if not os.path.exists(f'{f.FD}/{h}.jpg')}; assert not miss,len(miss)
        q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/r3/s.wav -c:v libx264 -preset medium -crf 20 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -af afade=t=out:st={END+.6:.2f}:d=0.3 -shortest /tmp/r3/o.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(min(len(fr),int((END+.9)*30))): q.stdin.write(frame(i).tobytes())
        q.stdin.close(); assert q.wait()==0; shutil.move('/tmp/r3/o.mp4',f'../../videos/{f.SLUG}.mp4'); print('ok')
