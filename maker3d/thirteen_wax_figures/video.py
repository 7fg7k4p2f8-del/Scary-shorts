"""python3 video.py still t.. | sheet | render   -> frames, glow, falling snow, captions and sound together"""
import sys,re,subprocess,shutil,cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; T,tl,k,fr=f.plan(); K=[f.key(d) for d in fr]; _c={}
S=lambda w,n=0:f.spk(k,w,n)
GAIN=dict(hall=1.12,faces=1.15,alive=1.15,t13=1.25,turnA=1.15,turnB=1.2,behind=1.25,red1=1.5,rush=1.25,rush2=1.35,giveh=1.35,giveh2=1.45,flee=1.3,chase=1.15,dark=1.6,empty=1.3,hide=1.35,office=1.6,officec=1.2,officecc=1.15,plate=1.35,noplate=1.35,see=1.15,back=1.25,talk2=1.2,climb=1.25,place=1.15,newg=1.35,newc=1.15,call=1.2,point=1.2,doors=1.3,lit=1.12,litf=1.2,cnt0=1.2,cnt1=1.2)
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
CV={'N':'#ffffff','B':'#ffc23c','M':'#8fd3ff','G':'#7dff9a'}; cp=[]; cw={}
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
D=(540,860,.045,1600)
AIM=dict(hook=(540,800,.16,1620),hall=(540,640,.10,1600),faces=(640,820,.07,1600),count1=(540,760,.08,1640),gasp=(540,820,.10,1600),arrive=(560,900,.05,1640),two=(540,760,.05,1600),boss=(540,820,.05,1620),bossc=(540,820,.06,1640),bosscc=(540,820,.07,1660),c12=(540,820,.08,1600),c1=(540,820,.08,1600),c2=(540,820,.10,1600),t13=(560,560,.14,1560),alive=(540,800,.10,1600),whistle=(540,860,.08,1660),queen=(540,800,.08,1660),pirate=(560,820,.08,1660),clown0=(520,820,.06,1600),clown1=(540,820,.05,1600),clown2=(540,820,.11,1660),see=(540,820,.08,1600),plate=(560,980,.06,1500),noplate=(560,1080,.09,1560),hat=(540,700,.08,1600),hatc=(540,860,.05,1640),hide=(640,900,.05,1600),phone=(540,860,.05,1660),phonec=(540,860,.06,1660),office=(540,860,.07,1560),officec=(540,860,.07,1640),officecc=(540,860,.10,1660),we=(540,860,.10,1660),back=(640,760,.07,1600),tear=(540,860,.08,1660),talk=(540,860,.05,1660),talk2=(560,760,.06,1600),talkc=(540,860,.08,1680),behind=(620,760,.06,1600),turnA=(400,760,.08,1600),turnB=(600,760,.08,1600),turnc=(540,840,.16,1660),red1=(540,800,.10,1560),giveh=(480,800,.07,1600),giveh2=(480,820,.09,1560),plead=(540,860,.07,1660),frozen=(540,860,.06,1640),slam=(540,900,.08,1500),dark=(540,900,.05,1560),lit=(540,700,.06,1600),litf=(620,1100,.07,1560),smile=(540,820,.14,1660),doors=(540,900,.06,1600),empty=(560,1100,.08,1500),climb=(540,900,.05,1600),place=(540,640,.08,1600),her1=(540,860,.07,1640),newc=(540,860,.07,1640),point=(600,800,.07,1600),her2=(540,860,.08,1660),call=(560,820,.05,1660),her3=(540,860,.08,1680),final=(520,860,.05,1620))
BASE=dict()
SHK=dict(gasp=3,rush=7,rush2=8,giveh=4,giveh2=4,plead=3,flee=6,chase=8,doors=5,alive=2,talkc=2,red1=4,turnc=2)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=1-.42*np.clip(np.hypot((xx-W/2)/(W*.75),(yy-H/2)/(H*.62))-.45,0,1)[...,None]
LO=S('The lights went'); LI=S('When the lights'); FN=k['sm'][0]; FLS=[(S('Thirteen!'),.10,70),(LO-.03,.09,90),(LI-.02,.12,90)]; IMP=[(.0,8),(S('So why',0)+1.2,9),(S('Thirteen!'),14),(S('Wait. Was'),9),(S('And he was breathing'),9),(LO,20),(S('A door')+.12,28),(S('Smiling.'),8),(FN-.03,22)]+[(S('But every')+.25+i*.26,8) for i in range(4)]
END=FN+1.2
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(cuts[:-1]) if c<=i); u=(i-cuts[j])/30; sh=NM[j]; x,y,v,cy=AIM.get(sh,D); a=pic(K[i],1.14*GAIN.get(sh,1.))
    if t>=END: return np.zeros((H,W,3),np.uint8)
    z=BASE.get(sh,1.)*(1.015+v*u+(.06*np.exp(-u*11) if j else 0)); q=SHK.get(sh,0)
    for t0,g in IMP:
        if t0-.03<=t<t0+.35: q=max(q,g*(1-(t-t0)/.38))
    dx,dy=q*np.sin(t*47),q*np.cos(t*59); z+=q*.0018
    o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if LO-.25<=t<LO: o=(o*(.25 if int(t*30)%4<2 else 1.)).astype(np.uint8)
    if LI-.35<=t<LI: o=(o*.12).astype(np.uint8)
    if LI<=t<LI+.5: o=(o*(1. if int((t-LI)*30)%5<3 or t>LI+.4 else .3)).astype(np.uint8)
    if LO<=t<LI-.35: o=(o*(.86+.14*np.sin(t*21))).astype(np.uint8)
    if FN-.09<=t<FN-.03: o=o*0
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
        q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i /tmp/r3/s.wav -c:v libx264 -preset medium -crf 20 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -af afade=t=out:st={END:.2f}:d=0.35 -shortest /tmp/r3/o.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(min(len(fr),int((END+.35)*30))): q.stdin.write(frame(i).tobytes())
        q.stdin.close(); assert q.wait()==0; shutil.move('/tmp/r3/o.mp4',f'../../videos/{f.SLUG}.mp4'); print('ok')
