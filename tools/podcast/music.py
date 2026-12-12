import numpy as np, soundfile as sf, sys
sr=24000; dur=float(sys.argv[1])
t=np.arange(int(sr*dur))/sr
# chord loop (Am, F, C, G) 4 s each, soft pads
chords=[[220.0,261.63,329.63],[174.61,220.0,261.63],[130.81,196.0,261.63],[196.0,246.94,293.66]]
out=np.zeros_like(t)
seg=4.0
for k in range(int(dur/seg)+1):
    s=int(k*seg*sr); e=min(len(t),int((k+1)*seg*sr)+int(0.6*sr))
    if s>=len(t): break
    tt=t[s:e]-k*seg
    env=np.minimum(1,tt/1.2)*np.exp(-np.maximum(0,tt-seg)/0.4)
    c=chords[k%4]
    sig=sum(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5) for f in c)/len(c)
    bass=0.6*np.sin(2*np.pi*c[0]/2*tt)*np.exp(-tt/2.5)
    out[s:e]+=(sig*0.5+bass)*env
# soft "lofi" tick every half beat (very quiet)
beat=0.5
for k in range(int(dur/beat)):
    s=int(k*beat*sr); n=int(0.03*sr)
    out[s:s+n]+=np.random.randn(n)*np.exp(-np.arange(n)/(0.006*sr))*0.08
# gentle lowpass
from scipy.signal import lfilter; y=lfilter([0.08],[1,-0.92],out)
y=y/np.abs(y).max()*0.12
fade=int(3*sr); y[:fade]*=np.linspace(0,1,fade); y[-fade:]*=np.linspace(1,0,fade)
sf.write("music.wav",y.astype(np.float32),sr)
print("ok")
