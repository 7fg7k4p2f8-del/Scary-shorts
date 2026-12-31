"""python3 video.py sheet | render : hidden-camera look (infrared, lens bend, noise, clock) or film look (grain, soft glow), captions, sound"""
import sys,re,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import film as f
W,H=1080,1920; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); nx,ny=(xx-W/2)/(H/2),(yy-H/2)/(H/2); r2=nx*nx+ny*ny; g_=np.random.default_rng(1); _c={}
k_=1-.085*(1.32-r2); MX,MY=(W/2+nx*k_*H/2/1.0).astype(np.float32),(H/2+ny*k_*H/2/1.0).astype(np.float32); VC=np.clip(1.08-.62*r2,.12,1)[...,None]; VF=np.clip(1.06-.34*r2,.3,1)[...,None]
GR=[cv2.GaussianBlur(g_.normal(size=(H,W)).astype(np.float32),(0,0),.8)*2.3 for _ in range(6)]; GC=[cv2.resize(g_.normal(size=(H//3,W//3)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)*1.5 for _ in range(6)]
fnt=lambda q:subprocess.check_output(['fc-match','-f','%{file}',q],text=True); MONO=ImageFont.truetype(fnt('DejaVu Sans Mono:bold'),38); AF=fnt('Anton')
def base(n):
    if n not in _c:
        if len(_c)>8: _c.pop(next(iter(_c)))
        a=cv2.imread(f'{f.FD}/{n}.jpg'); a=np.zeros((H,W,3),np.uint8) if a is None else cv2.resize(a[...,::-1],(W,H),interpolation=cv2.INTER_CUBIC); a=a.astype(np.float32)/255; cam=n[0]=='c'; night=cam and n not in('cplace','cday')
        if night: l=a@np.float32([.45,.40,.15]); l=1-(1-np.clip(l,0,1))**1.75; l=np.clip(l,0,1)**.92; l=l+.28*cv2.GaussianBlur(np.clip(l-.45,0,1),(0,0),26); a=np.stack([l*.965,l*1.0,l*.975],2)
        elif cam: a=(1-(1-a)**1.5); g=a.mean(2,keepdims=True); a=g+(a-g)*.72
        else: a=1-(1-a)**1.12; b=cv2.GaussianBlur(np.clip(a-.55,0,1),(0,0),30); a=1-(1-a)*(1-.45*b); a=a*np.float32([1.02,1.,.98])
        if cam: a=cv2.remap(cv2.GaussianBlur(a,(0,0),1.1),MX,MY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        _c[n]=np.clip(a,0,1).astype(np.float32)
    return _c[n]
def clock(t0,s): h,m,q=map(int,t0.split(':')); x=h*3600+m*60+q+int(s); return f'{x//3600%24:02d}:{x//60%60:02d}:{x%60:02d}'
def laptop():      # what the laptop shows
    a=base('cempty')[260:1500]; w=880; o=np.zeros((590,w,3),np.float32)+.04; q=cv2.resize(a,(330,379)); o[90:469,275:605]=q; im=Image.fromarray((o*255).astype(np.uint8)); d=ImageDraw.Draw(im); d.rectangle((60,520,820,526),fill='#555'); d.rectangle((60,520,330,526),fill='#d8d8d8'); d.ellipse((322,514,340,532),fill='#fff'); d.polygon([(425,485),(425,509),(447,497)],fill='#ddd'); d.text((283,98),'CAM 1  02:00:00',fill='#ddd',font=ImageFont.truetype(fnt('DejaVu Sans Mono'),14)); return np.array(im)
def word(t,sz=112,mw=930):
    g=ImageFont.truetype(AF,sz)
    while g.getlength(t)>mw: sz-=4; g=ImageFont.truetype(AF,sz)
    im=Image.new('RGBA',(W,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((W/2,sz),t,'#ffffff',g,'mm',stroke_width=9,stroke_fill='#000'); a=np.array(im).astype(np.float32)/255; return a[...,:3],a[...,3:]
def put(o,w,y): c,a=w; r=o[y:y+len(c)]; r[:]=r*(1-a)+c*a
def setup():
    global K,C,CP,CW; K,C=f.plan(); CP=[]; CW={}
    for a,b,s in K['sub']:
        g=[]
        for w in s.split():
            if g and not(re.search(r'[.,!?]$',g[-1]) and g[-1] not in('One a.m.','Two a.m.x') and not g[-1].endswith('a.m.')) and len(g[-1])+len(w)<16 and len(g[-1].split())<3: g[-1]+=' '+w
            else: g.append(w)
        n=[len(q)+(4 if q[-1] in '.,!?' else 1) for q in g]; x=a
        for q,l in zip(g,n): d=(b-a)*l/sum(n); CP.append((x,x+d,q.rstrip('.,').upper().replace('A.M','A.M.').replace('..','.'))); x+=d
AIM=dict(cstare=(540,640,.05),morn=(560,820,.045),lock=(620,1000,.06),worry=(600,840,.05),cplace=(400,900,0),shelf=(560,960,.07),lap=(560,780,.045),lapS=(560,1000,.05),scr=(540,960,.05),cempty=(560,720,0),cstareZ=(540,900,0),shock=(600,860,.09),eyes=(540,900,.12),f=(540,900,.05),g=(540,900,.06),cgone=(560,720,0))
def frame(i):
    t=i/30; j=max(n for n,c in enumerate(C[:-1]) if c[0]<=t+1e-6)
    if t>=K['END']: return np.zeros((H,W,3),np.uint8)
    c=C[j]; u=t-c[0]; n=c[1]; p=f.pic(c,u); a=base(p); cam=n[0]=='c'; x,y,v=AIM.get(n,(540,900,0))
    if cam:
        z=1.; 
        if j==0: z=(1.,1.45,2.05)[min(2,int(t/ .95))] if t<9 else 1.; z=z*(1+.01*t)
        if n=='cstareZ': z=1.+.05*u
        if j>0 and n=='cstare': z=1. if u<.35 else 1.35
        M=np.float32([[z,0,x-x*z],[0,z,y-y*z]]); o=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if z!=1 else a.copy(); q=int(i//2); night=p not in('cplace','cday')
        o=o*VC*(1+.015*np.sin(t*37)); o+=(GC[q%6]*(.027 if night else .016)+GR[q%6]*.010)[...,None]*(.45+o); o*=(1-.035*((yy.astype(int)//3)%2))[...,None]
        gl=1-u/.13 if u<.13 and (j==0 or C[j-1][1]!=n or c[4][:5]!=C[j-1][4][:5]) and j not in(7,) else 0      # short picture tear at a cut
        if gl>0:
            for b in range(7): y0=int(g_.integers(0,H-160)); h_=int(g_.integers(12,150)); o[y0:y0+h_]=np.roll(o[y0:y0+h_],int(g_.integers(-150,150)*gl),1)*(1+.5*gl)
        o=np.clip(o,0,1); im=Image.fromarray((o*255).astype(np.uint8)); d=ImageDraw.Draw(im); 
        if i%30<18: d.ellipse((66,248,92,274),fill='#e02a20')
        d.text((108,238),'REC  CAM 1',fill='#e8ebe8',font=MONO,stroke_width=2,stroke_fill='#000'); d.text((66,290),clock(c[4],u),fill='#e8ebe8',font=MONO,stroke_width=2,stroke_fill='#000'); o=np.array(im).astype(np.float32)/255
    else:
        z=1.03+v*u+(.025*np.exp(-u*9)); dx=3.2*np.sin(t*1.9)+1.7*np.sin(t*4.3+1); dy=2.8*np.sin(t*2.3+2)+1.5*np.sin(t*5.1)      # hand-held
        if n=='g': dx+=9*np.exp(-u*7)*np.sin(t*70); dy+=9*np.exp(-u*7)*np.cos(t*61)
        o=cv2.warpAffine(a,np.float32([[z,0,x-x*z+dx],[0,z,y-y*z+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*VF; o+=(GR[i%6]*.020)[...,None]*(.35+1.1*np.sqrt(np.clip(o,0,1))*(1-o)); o=np.clip(o,0,1)
    if t<2.9: 
        if 'fic' not in CW: CW['fic']=word('FICTIONAL STORY',54)
        put(o,CW['fic'],1712)
    for a0,b0,w in CP:
        if a0<=t<b0:
            if w not in CW: CW[w]=word(w)
            put(o,CW[w],int(1340+10*(1-min(1,(t-a0)/.06))))
    return (np.clip(o,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    setup()
    if sys.argv[1]=='sheet':
        T=[(a[0]+b[0])/2 for a,b in zip(C,C[1:])]+[K['END']-.1,C[-3][0]+.1]; I=[cv2.resize(frame(int(t*30)),(270,480),interpolation=cv2.INTER_AREA) for t in T]; I+=[I[0]*0]*(-len(I)%8); cv2.imwrite(f.TMP+'/st.jpg',np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)])[...,::-1])
    else:
        q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i {f.TMP}/s.wav -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest {f.TMP}/o.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(int((K['END']+.25)*30)): q.stdin.write(frame(i).tobytes())
        q.stdin.close(); assert q.wait()==0; os.replace(f.TMP+'/o.mp4',f'/home/claude/{f.SLUG}.mp4'); print('ok')
