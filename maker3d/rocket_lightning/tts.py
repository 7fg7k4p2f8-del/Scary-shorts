import pickle,os; from lines import *; import voice as v
ref=v.reference((('am_michael',.45),('am_puck',.3),('bm_george',.25)),"Come on, come on, hold on! We've got ten seconds to fix this, or it's all over! Wait, look at that! It's working! I can't believe it!",1.04)
f=TMP+'/takes.pkl'; D=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
for cap,say,*_ in L:
    if say in D: continue
    b=v.say(say,ref,10); D[say]=b; print(round(b[0],1),'err',b[2],'mel',b[3],'|',b[4],flush=True); pickle.dump(D,open(f,'wb'))
