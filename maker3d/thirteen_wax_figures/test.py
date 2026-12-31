import sys,time,scene as S; from shots import shot; S.fast(); print('built',flush=True)
for a in sys.argv[1:]:
    n,*q=a.split(':'); u=float(q[0]) if q else 0; i=int(q[1]) if len(q)>1 else 0; t=time.time(); S.state(**shot(n,u,i)); S.render(f'/tmp/r3/t_{n}.jpg',270,6); print(n,round(time.time()-t,1),flush=True)
