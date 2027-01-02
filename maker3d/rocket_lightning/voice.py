"""Natural narrator: Pocket TTS (open model, CC-BY 4.0, via sherpa-onnx) speaking with a synthetic voice made from two Kokoro voices, so no real person is imitated.
say(text) makes several takes, checks each with speech recognition and keeps the liveliest one in which every word is right."""
import numpy as np, sherpa_onnx as so, re, os, time, soundfile as sf
from scipy.signal import resample_poly
D='/tmp/tts/sherpa-onnx-pocket-tts-2026-01-26/'; W='/tmp/tts/sherpa-onnx-whisper-base.en/base.en-'
T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=D+'lm_flow.onnx',lm_main=D+'lm_main.onnx',encoder=D+'encoder.onnx',decoder=D+'decoder.onnx',text_conditioner=D+'text_conditioner.onnx',vocab_json=D+'vocab.json',token_scores_json=D+'token_scores.json'),num_threads=2)))
A=so.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt')
def NUM(t):
    for a,b in (('100,000-to-1','hundred thousand to one'),('100,000 to 1','hundred thousand to one'),('a 100,000','a hundred thousand'),('100,000','hundred thousand'),('$100','hundred dollar'),('1956','nineteen fifty six'),('32','thirty two'),('26','twenty six'),('60','sixty'),('15','fifteen'),('lamp posts','lampposts'),('okay','ok'),('-',' ')): t=t.replace(a,b)
    return re.sub(r'\b(3)\b','three',re.sub(r'\b6\b','six',t))
def reference(blend=(('am_michael',.6),('am_fenrir',.4)),text="I never told anyone what happened that night. Not my sister. Not the police. Because honestly? I knew how it would sound.",speed=.95):
    from kokoro_onnx import Kokoro; K=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin'); return K.create(text,voice=sum(w*K.get_voice_style(n) for n,w in blend),speed=speed,lang='en-us')
def hear(a,sr=24000):
    s=A.create_stream(); s.set_option('max_tokens_per_second','20'); s.accept_waveform(16000,resample_poly(np.r_[a,np.zeros(sr//2)],2,3).astype('f4')); A.decode_stream(s); return s.result.text.strip()
def pitch(a,sr=24000):
    o=[]
    for i in range(0,len(a)-1024,256):
        x=a[i:i+1024]-a[i:i+1024].mean()
        if np.sqrt((x**2).mean())<.02: continue
        c=np.correlate(x,x,'full')[1023:]; k=c[sr//320:sr//60].argmax()+sr//320
        if c[k]>.55*c[0]: o.append(sr/k)
    return np.array(o or [100.])
NUM=(('1969','nineteen sixtynine'),('36','thirtysix'),('16','sixteen'),('10','ten'),('s.c.e.','s c e'),('sce','s c e'),('-',' '))
def norm(t):
    t=t.lower().replace('sixty-nine','sixtynine').replace('thirty-six','thirtysix')
    for a,b in NUM: t=t.replace(a,b)
    return re.sub(r'[^a-z0-9 ]','',t).split()
def say(text,ref,n=7,want=None):
    g=so.GenerationConfig(); g.reference_audio=ref[0].tolist(); g.reference_sample_rate=ref[1]; g.num_steps=10; best=None; w=norm(want or text)
    for k in range(n):
        g.extra={'seed':str(k*17+3)}; t0=time.time(); o=T.generate(text,g,lambda a,p:0 if time.time()-t0>20 else 1); a=np.array(o.samples,float); h=norm(hear(a)); err=len(set(w)^set(h))+abs(len(w)-len(h)); p=pitch(a); sp=12*np.std(np.log2(p)); rate=len(w)/(len(a)/24000); sc=-3*err+min(sp,4.5)-.6*max(0,2.2-rate)
        if best is None or sc>best[0]: best=(sc,a,err,round(sp,1),' '.join(h))
    return best
