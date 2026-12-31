import sys,time,scene as S; from shots import shot; S.fast(); print('loaded',flush=True)
for a in sys.argv[1:]:
    n,*q=a.split(':'); u=float(q[0]) if q else 0; i=int(q[1]) if len(q)>1 else 0; t=time.time()
    try: S.state(**shot(n,u,i)); S.render(f'/tmp/r3/t_{a.replace(":","_")}.jpg',288,5); print(n,round(time.time()-t,1),flush=True)
    except Exception as e: print('ERR',n,repr(e),flush=True)
