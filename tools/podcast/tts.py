import json, numpy as np, soundfile as sf, time
from kokoro_onnx import Kokoro
k=Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines=json.load(open("src/script.json"))
V={"A":"af_heart","S":"am_michael"}
sr=24000; parts=[]; tl=[]; t=0.6
parts.append(np.zeros(int(0.6*sr),np.float32))
prev=None
for i,(spk,txt,scene) in enumerate(lines):
    t0=time.time()
    s,sr2=k.create(txt,voice=V[spk],speed=1.0,lang="en-us"); assert sr2==sr
    gap=0.18 if spk==prev else 0.32
    if i>0: parts.append(np.zeros(int(gap*sr),np.float32)); t+=gap
    tl.append({"i":i,"spk":spk,"text":txt,"scene":scene,"start":round(t,3),"end":round(t+len(s)/sr,3)})
    parts.append(s.astype(np.float32)); t+=len(s)/sr; prev=spk
    print(i, round(len(s)/sr,1),"s in",round(time.time()-t0,1),flush=True)
parts.append(np.zeros(int(1.5*sr),np.float32))
a=np.concatenate(parts); a=a/max(1e-6,np.abs(a).max())*0.89
sf.write("voice.wav",a,sr)
json.dump(tl,open("src/timeline.json","w"),indent=1)
print("TOTAL",round(len(a)/sr,1))
