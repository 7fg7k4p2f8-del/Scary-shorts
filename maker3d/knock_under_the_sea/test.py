import sys,time,cv2,numpy as np
t=time.time(); import scene as S; from shots import shot; print('built',round(time.time()-t),flush=True)
W=int(sys.argv[1]); I=[]
for a in sys.argv[2:]:
    n,*q=a.split(':'); t=time.time(); S.state(**shot(n,float(q[0]) if q else 0)); f=f'/tmp/r6/t_{a.replace(":","_")}.jpg'; S.render(f,W,10); i=cv2.imread(f); cv2.putText(i,a,(4,16),0,.5,(0,255,255),1); I.append(i); print(a,round(time.time()-t,1),flush=True)
c=min(8,len(I)); I+=[I[0]*0]*(-len(I)%c); cv2.imwrite('/tmp/r6/sh.jpg',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
