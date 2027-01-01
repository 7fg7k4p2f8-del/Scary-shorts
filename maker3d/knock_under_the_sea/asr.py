import sys,numpy as np,subprocess,pickle,soundfile as sf,voice as v
subprocess.run(f'ffmpeg -nostdin -v error -y -i {sys.argv[1]} -ac 1 -ar 24000 /tmp/r6/c.wav',shell=True); a,sr=sf.read('/tmp/r6/c.wav'); k=pickle.load(open('/tmp/r6/t.pkl','rb')); n=int(sys.argv[2]) if len(sys.argv)>2 else 99
for p,q,c,w in k['sub'][:n]: print(w,c,'|',v.hear(a[int((p-.05)*sr):int((q+.1)*sr)]))
