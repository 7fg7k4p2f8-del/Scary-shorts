import pickle,os; from lines import *; import voice as v
ref=v.reference((('am_eric',.5),('am_fenrir',.35),('bm_lewis',.15)),"Wait, wait, wait, it gets so much better! He actually did it! Right there, in the middle of the street! Can you believe this guy?",1.06)
f=TMP+'/takes.pkl'; D=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
for cap,say,*_ in L:
    if say in D: continue
    b=v.say(say,ref,10); D[say]=b; print(round(b[0],1),'err',b[2],'mel',b[3],'|',b[4],flush=True); pickle.dump(D,open(f,'wb'))
