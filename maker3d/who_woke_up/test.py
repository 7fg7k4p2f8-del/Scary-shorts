import sys,time,cv2,numpy as np,os
t=time.time(); import scene as S; from shots import shot; print('built',round(time.time()-t),flush=True)
W=int(sys.argv[1]); I=[]; blank='/tmp/r4/scr.png'
if not os.path.exists(blank): cv2.imwrite(blank,np.full((68,100,3),40).astype(np.uint8))
S.screen_img(blank)
for a in sys.argv[2:]:
    n,*q=a.split(':'); t=time.time(); S.state(**shot(n,float(q[0]) if q else 0)); f=f'/tmp/r4/t_{a.replace(":","_")}.jpg'; S.render(f,W,10); I.append(cv2.imread(f)); print(a,round(time.time()-t,1),flush=True)
c=min(6,len(I)); I+=[I[0]*0]*(-len(I)%c); cv2.imwrite('/tmp/r4/sh.jpg',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
