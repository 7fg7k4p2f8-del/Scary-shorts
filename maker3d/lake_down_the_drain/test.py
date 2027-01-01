import sys,time,cv2,numpy as np,os
t=time.time(); import scene as S; from shots import shot; print('built',round(time.time()-t),flush=True)
W=int(sys.argv[1]); I=[]; T=S.TMP
for a in sys.argv[2:]:
    n,*q=a.split(':'); t=time.time()
    try: S.go(**shot(n,float(q[0]) if q else 0)); f=f'{T}/t_{a.replace(":","_")}.jpg'; S.render(f,W,8); I.append(cv2.imread(f)); print(a,round(time.time()-t,1),flush=True)
    except Exception as e: import traceback; traceback.print_exc()
c=min(7,len(I)); I+=[I[0]*0]*(-len(I)%c); cv2.imwrite(T+'/sh.jpg',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
