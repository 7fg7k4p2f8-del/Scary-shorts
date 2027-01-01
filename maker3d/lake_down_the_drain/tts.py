import pickle,os; from lines import *; import voice as v
ref=v.reference((('am_puck',.5),('am_michael',.3),('bm_fable',.2)),"You are not going to believe this! The whole thing just vanished, right in front of their eyes! And then? It got even crazier!",1.06)
f=TMP+'/takes.pkl'; D=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
for cap,say,*_ in L:
    if say in D: continue
    b=v.say(say,ref,10); D[say]=b; print(round(b[0],1),'err',b[2],'mel',b[3],'|',b[4],flush=True); pickle.dump(D,open(f,'wb'))
