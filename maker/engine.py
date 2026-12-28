"""python3 engine.py <slug> check   -> audio + picture sheet (sheet.png) + frames (frames.png)
python3 engine.py <slug> render  -> ../videos/<slug>.mp4
Story file: stories/<slug>.py with STORY (dict) and PL (picture name -> function returning P.out())."""
import sys,wave,subprocess,re,os,math,pickle,importlib; sys.path.insert(0,'.')
import draw,numpy as np,cv2; draw.W,draw.H=1188,2112; W,H=1188,2112
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt,fftconvolve
cv2.setNumThreads(1)
K=sys.argv[1]; _m=importlib.import_module('stories.'+K); ST={K:_m.STORY}; PL=_m.PL
os.makedirs('/tmp/short',exist_ok=True)
# ---------- sound
SR=44100; rng=np.random.default_rng(4)
flt=lambda x,f,t:sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
def FX(n):
    if n=='static': t=tt(.55); return .3*flt(rng.normal(size=len(t)),[900,5000],'band')*(.5+.5*(np.sin(2*np.pi*23*t)>0))*np.exp(-t*3)
    if n=='buzz': t=tt(.5); return .3*np.sign(np.sin(2*np.pi*150*t))*.5*(np.sin(2*np.pi*2.0*t)>0)
    if n=='shutter': t=tt(.22); a=rng.normal(size=len(t)); return .5*flt(a,1500,'high')*(np.exp(-t*90)+.8*np.where(t>.09,np.exp(-(t-.09)*90),0))
    if n=='ding': t=tt(1.0); return .28*(np.sin(2*np.pi*880*t)+.4*np.sin(2*np.pi*1764*t))*np.exp(-t*5)
    if n=='warm': t=tt(1.9); return .13*sum(np.sin(2*np.pi*f*t) for f in(261.6,329.6,392,523.3))*np.minimum(1,t/.05)*np.exp(-t*1.8)
    if n=='slam': t=tt(.35); return .6*flt(rng.normal(size=len(t)),700,'low')*np.exp(-t*16)+.5*np.sin(2*np.pi*70*t)*np.exp(-t*15)
    if n=='hit': t=tt(1.7); return .9*np.sin(2*np.pi*(38*t+18*(1-np.exp(-t*7))/7*2))*np.exp(-t*2.2)+.22*flt(rng.normal(size=len(t)),900,'low')*np.exp(-t*4)+.10*sum(np.sin(2*np.pi*f*t) for f in(466,494,523,740))*np.exp(-t*2.6)
def audio(k):
    from kokoro_onnx import Kokoro
    global KK
    try: KK
    except NameError: KK=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin')
    s=ST[k]; T=.12; ev=[];tl=[]; ref=None
    for pl,tx,pa,fx in s['L']:
        a,sr=KK.create(tx,voice=s['voice'],speed=s['speed'],lang='en-gb' if s['voice'][0]=='b' else 'en-us'); a=a.astype(float); ix=np.where(abs(a)>.012)[0]; a=a[max(0,ix[0]-300):ix[-1]+900]
        a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a); a/=np.sqrt((a**2).mean())/.13
        ev.append((T,a)); e=T+len(a)/SR; tl.append(dict(p=pl.split('|'),t=tx,a=T,b=e,fx=fx,f=e+.06)); T=e+pa
        if fx: ev.append((e+.06,FX(fx)))
    T=max(T,tl[-1]['f']+1.5); N=int(T*SR); m=np.zeros(N)
    for t,a in ev: q=int(t*SR); a=a[:N-q]; m[q:q+len(a)]+=a
    ir=rng.normal(size=int(.9*SR))*np.exp(-tt(.9)*7); ir/=np.sqrt((ir**2).sum()); m=np.tanh(m*1.2)*.8+.06*fftconvolve(m,ir)[:N]
    t=np.arange(N)/SR; u=t/T; bed=(.5*np.sin(2*np.pi*52*t)+.5*np.sin(2*np.pi*52.6*t)+u*.35*(np.sin(2*np.pi*233*t)+np.sin(2*np.pi*247*t)))*(.35+.65*u)
    b=np.zeros(N); step=1.05; q=.1
    while q<T-1.6: i=int(q*SR); x=tt(.16); r=np.sin(2*np.pi*48*x)*np.exp(-x*26); r=r[:N-i]; b[i:i+len(r)]+=r; j=i+int(.24*SR); r2=r[:max(0,N-j)]*.7; b[j:j+len(r2)]+=r2; q+=step; step=max(.62,step*.985)   # accelerating heartbeat
    if s.get('mood')=='drama':   # soft chords instead of drone and heartbeat; the last chord turns hopeful
        b=np.zeros(N); bed=np.zeros(N); ch=[(220,261.6,329.6),(174.6,220,261.6),(130.8,196,329.6),(196,246.9,293.7)]; q=0; c=0
        while q<T-.3:
            i=int(q*SR); x=tt(3.4); last=q+2.8>=T-.3; f3=(130.8,196,261.6,329.6) if last else ch[c%4]
            r=sum(np.sin(2*np.pi*f*x+k2)+.3*np.sin(4*np.pi*f*x)*np.exp(-x*2) for k2,f in enumerate(f3))*np.minimum(1,x/.25)*np.exp(-x*.7)
            for n2,f in enumerate(f3):   # piano-like notes
                j=int((.35*n2)*SR); y=x[:len(x)-j]; r[j:]+=1.6*(np.sin(4*np.pi*f*y)+.35*np.sin(8*np.pi*f*y))*np.exp(-y*3)
            r=r[:N-i]; bed[i:i+len(r)]+=r; q+=2.8; c+=1
        bed*=.9
    x=m+.05*bed+.22*b; x*=.89/abs(x).max(); x[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))
    with wave.open('/tmp/short/'+k+'_r.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
    subprocess.run(f'ffmpeg -v error -y -i /tmp/short/{k}_r.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -ac 2 /tmp/short/{k}.wav',shell=True,check=True); return T,tl
# ---------- film
OW,OH=1080,1920; AF=subprocess.check_output(['fc-match','-f','%{file}','Anton'],text=True); FO=lambda s:ImageFont.truetype(AF,s)
def word(t,sz,col,mw=900):
    f=FO(sz)
    while f.getlength(t)>mw: sz-=4; f=FO(sz)
    im=Image.new('RGBA',(OW,sz*2),(0,0,0,0)); ImageDraw.Draw(im).text((OW/2,sz),t,col,f,'mm',stroke_width=max(6,sz//11),stroke_fill='#000'); a=np.array(im); a=a.astype(np.float32); return a[...,:3],a[...,3:]/255
def put(f,w,y):
    c,a=w; r=f[y:y+len(c)]; r[:]=(r*(1-a)+c*a).astype(np.uint8)
def build(k,tl,T):
    sh=[];cp=[]
    for x in tl:
        n=len(x['p'])
        for i,q in enumerate(x['p']): sh.append([q,(x['a'] if i==0 else x['a']+(x['b']-x['a'])*i/n) - (.05 if i==0 else 0),x])
        ws=x['t'].split(); g=[]
        for w in ws:
            if g and not re.search(r'[.,:?!]$',g[-1]) and len(g[-1])+len(w)<15 and len(g[-1].split())<3: g[-1]+=' '+w
            else: g.append(w)
        L=[len(q)+(3 if q[-1] in '.,:?' else 1) for q in g]; t=x['a']
        for q,l in zip(g,L): d=(x['b']-x['a'])*l/sum(L); cp.append((t,t+d,q.rstrip('.,:').upper())); t+=d
    sh[0][1]=0; cache={}; ends=[s[1] for s in sh[1:]]+[T]
    hit=tl[-1]['f']; hook=word(ST[k]['hook'],150,'#ffd23c',1000); cw={}
    def fr(t):
        i=max(j for j,s in enumerate(sh) if s[1]<=t); q,a,x=sh[i]
        if q not in cache: cache[q]=PL[q]()
        b,g=cache[q]; u=t-a; z=OW/W*(1.02+.05*np.exp(-u*9)+.03*min(u,5)); sx=5*np.sin(t*1.7)+3*np.sin(t*4.1); sy=5*np.cos(t*1.3)
        if t>=hit and tl[-1]['fx']=='hit': e=np.exp(-(t-hit)*4); z*=1+.16*(1-np.exp(-(t-hit)*5)); sx+=34*e*np.sin(t*71); sy+=34*e*np.cos(t*57)
        M=np.float32([[z,0,OW/2-W/2*z+sx],[0,z,OH/2-H*.45*z-H*.05*OW/W+sy]])
        A,G=[cv2.warpAffine(v,M,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for v in(b,g)]
        fl=.9+.12*np.sin(t*9)*np.sin(t*5.3); f=cv2.addWeighted(A,1,G,float(fl),0)
        if x['fx']=='shutter' and 0<=t-x['f']<.16: f=cv2.convertScaleAbs(f,alpha=1,beta=150*(1-(t-x['f'])/.16))
        if q in ST[k].get('glitch',()) and int(t*30)%47<3: f=np.roll(f,14,1)
        if t<1.5: put(f,hook,250)
        for c0,c1,w in cp:
            if c0<=t<c1:
                if w not in cw: cw[w]=word(w,118,'#ffffff')
                put(f,cw[w],ST[k].get('caption_y',{}).get(q,1300))
        return f
    return fr
if __name__=='__main__':
    c=sys.argv[2]; k=K; pk='/tmp/short/'+k+'.pkl'
    if c=='check':
        r=audio(k); pickle.dump(r,open(pk,'wb')); T,tl=r; print('length',round(T,1),'s'); assert 20<T<58,'length must be 20-58 s'
        im=[Image.fromarray(cv2.add(*f())).resize((297,528)) for f in PL.values()]; s=Image.new('RGB',(297*min(8,len(im)),528*(-(-len(im)//8))))
        for i,m in enumerate(im): s.paste(m,(i%8*297,i//8*528))
        s.save('/tmp/short/sheet.png'); fr=build(k,tl,T)
        cv2.imwrite('/tmp/short/frames.png',np.hstack([cv2.resize(fr(t),(324,576),interpolation=cv2.INTER_AREA) for t in [.6]+[(x['a']+x['b'])/2 for x in tl[1:-1:2]]+[tl[-1]['f']+.3]])[...,::-1])
    else:
        T,tl=pickle.load(open(pk,'rb')); fr=build(k,tl,T); o='../videos/'+k+'.mp4'; t0='/tmp/short/'+k+'.mp4'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-i','/tmp/short/'+k+'.wav','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',t0],stdin=subprocess.PIPE)
        for i in range(int(T*30)): p.stdin.write(fr(i/30).tobytes())
        p.stdin.close(); assert p.wait()==0; import shutil; shutil.move(t0,o); print(o)
