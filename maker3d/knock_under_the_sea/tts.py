import pickle,os; from lines import *; import voice as v
RF=dict(N=v.reference((('af_sarah',.5),('bf_isabella',.25),('af_aoede',.25)),"Please, you have to listen to me! There is something outside, in the dark! And it knows my name!",1.02),
 T=v.reference((('am_eric',.5),('am_onyx',.3),('bm_daniel',.2)),"Listen to me very carefully. Do not open that door. Whatever it says to you, it is lying.",.95))
on=v.norm; v.norm=lambda t:on(t.lower().replace('600','six hundred').replace('mea','mia').replace('mya','mia').replace('4 minutes','four minutes').replace('2 minutes','two minutes').replace("there's","there is").replace("it's","it is").replace("that's","that is"))
f=TMP+'/takes.pkl'; D=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
for w,cap,say,*_ in L:
    if say in D: continue
    b=v.say(say,RF[w],10); D[say]=b; print(w,round(b[0],1),'err',b[2],'mel',b[3],round(len(b[1])/24000,1),'|',b[4],flush=True); pickle.dump(D,open(f,'wb'))
