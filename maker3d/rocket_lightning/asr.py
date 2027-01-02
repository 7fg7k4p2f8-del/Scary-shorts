"""speech recognition on the finished sound, sentence by sentence: python3 asr.py [video]"""
import sys,pickle,subprocess,numpy as np,voice as v; from lines import *
f=sys.argv[1] if len(sys.argv)>1 else TMP+'/s.wav'; subprocess.run(f'ffmpeg -nostdin -v error -y -i {f} -ac 1 -ar 24000 -f s16le {TMP}/a.raw',shell=True,check=True); a=np.fromfile(TMP+'/a.raw','<i2')/32768; k=pickle.load(open(TMP+'/t.pkl','rb'))
for (p,q,c),l in zip(k['sub'],L): h=v.hear(a[int(max(0,p-.05)*24000):int((q+.15)*24000)]); w,g=v.norm(l[1]),v.norm(h); print('ok ' if w==g else 'DIFF',h if w!=g else c)
