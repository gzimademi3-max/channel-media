import numpy as np,soundfile as sf,json
from kokoro_onnx import Kokoro
k=Kokoro("/home/claude/block/kokoro-v1.0.onnx","/home/claude/block/voices-v1.0.bin");sr=48000;D=19.5;N=int(sr*D);rg=np.random.default_rng(5)
v=np.zeros(N);x=np.zeros(N);m=np.zeros(N)
L=[(.06,"This eye is made of thread.",1.12),(2.0,"It starts as a plain white block.",1.08),(4.35,"Cut by cut, something appears.",1.08),(7.55,"Then come thousands of tiny pins.",1.08),(9.95,"And one hundred thousand threads.",1.05),(12.45,"Until the block gets a face.",1.05),(15.75,"And then, it looks at you.",1.0),(17.75,"What should wake up next?",1.08)]
cap=[]
for a,t,sp in L:
    s,_=k.create(t,voice="am_michael",speed=sp,lang="en-us");i=np.where(abs(s)>.012)[0];s=s[max(0,i[0]-300):i[-1]+900];n=int(len(s)*2);s=np.interp(np.arange(n)/2,np.arange(len(s)),s);s=s/abs(s).max()*.85;j=int(a*sr);v[j:j+n]+=s[:N-j];cap.append([a,a+n/sr,t]);print(a,round(a+n/sr,2),t)
json.dump(cap,open('cap.json','w'))
def add(b,t,s,g):
    i=int(t*sr)
    if i<N:s=s[:N-i];b[i:i+len(s)]+=s*g
T=lambda d:np.arange(int(d*sr))/sr
def ns(d,k):w=rg.normal(size=int(d*sr)+k);return np.convolve(w,np.ones(k)/k,'valid')[:int(d*sr)]*k**.5
def cut(d,g,k):t=T(d);return ns(d,k)*np.minimum(1,t*90)*np.exp(-t*9/d*.5)*(.6+.4*np.sin(2*np.pi*(55+rg.random()*40)*t))*g   # Schaum schneiden
for a,z,n,kk,d in((2.0,3.35,22,14,.16),(3.7,4.9,34,8,.11),(5.2,6.45,46,4,.07)):
    for t in np.sort(rg.uniform(a,z,n)):add(x,t,cut(d,1,kk),.10);add(x,t+.02,ns(.03,20)*np.exp(-T(.03)*120),.12)
t=T(1.0);add(x,6.7,ns(1.0,10)*np.sin(np.pi*t)**2*(.5+.5*np.sin(2*np.pi*3*t)**2),.11)                                              # glatt streichen
for t in np.sort(rg.uniform(7.7,8.45,60)):add(x,t,np.sin(2*np.pi*rg.uniform(2600,4200)*T(.02))*np.exp(-T(.02)*260),.12)             # Naegel
for t in np.arange(8.3,13.5,.052):f=520+900*(t-8.3)/5.2;add(x,t,np.sin(2*np.pi*f*rg.uniform(.94,1.06)*T(.05))*np.exp(-T(.05)*95),.055+.03*rg.random());add(x,t,ns(.04,3)*np.exp(-T(.04)*90),.018)
t=T(.35);w=ns(.35,18)*np.sin(np.pi*t/.35)**2;add(x,1.55,w,.35)
F=lambda n:440*2**((n-69)/12)
def pad(ns_,d):t=T(d);return sum(np.sin(2*np.pi*F(n)*t+.6*np.sin(2*np.pi*.7*t))+.3*np.sin(4*np.pi*F(n)*t) for n in ns_)*np.minimum(1,t*1.6)*np.minimum(1,(d-t)*2)
for a,d,c in((0,1.8,(45,52,57)),(1.7,2.6,(45,57,60,64)),(4.1,2.6,(41,57,60,65)),(6.5,2.6,(48,55,60,64)),(8.9,2.6,(43,55,59,62)),(11.3,2.9,(45,57,60,64)),(17.0,2.5,(45,57,61,64))):add(m,a,pad(c,d),.045)
def pl(f,d=.5):t=T(d);return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*10))*np.exp(-t*7)
A=[57,60,64,69,64,60];i=0
for t in np.arange(1.9,13.6,.3):add(m,t,pl(F(A[i%6]+(0,-4,-5,-2)[(i//8)%4])),.07+.05*(t>8));i+=1
t=T(1.35);add(x,13.75,np.sin(2*np.pi*np.cumsum(70+60*t)/sr)*t**2,.35);t=T(1.3);add(x,15.1,np.sin(2*np.pi*np.cumsum(38+90*np.exp(-t*14))/sr)*np.exp(-t*3.2),.95);add(x,15.1,ns(.25,6)*np.exp(-T(.25)*20),.15)
for a in(16.15,18.1):add(x,a,ns(.05,12)*np.exp(-T(.05)*80),.12)
t=T(.3);add(x,15.62,ns(.3,24)*np.sin(np.pi*t/.3)**2,.22)
def hoo(d,f):t=T(d);return (np.sin(2*np.pi*f*t+.25*np.sin(2*np.pi*5*t))+.12*np.sin(4*np.pi*f*t))*np.sin(np.pi*np.clip(t/d,0,1))**.7
for a,d,f in((17.05,.16,330),(17.28,.38,315)):add(x,a,hoo(d,f),.26)
e=np.convolve(abs(v),np.ones(4800)/4800,'same');dk=1-.5*np.clip(e/.05,0,1)
o=v*.95+m*dk*1.1+x*(.55+.45*dk);o[-3000:]*=np.linspace(1,0,3000);o=np.tanh(o*1.15);o*=.89/abs(o).max();sf.write('mix.wav',np.stack([o,o],1),sr)
# Untertitel
fmt=lambda t:f"0:00:{t:05.2f}"
h="""[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: A,Lilita One,82,&H00FFFFFF,&H00141414,&H80000000,0,1,8,3,8,90,90,250
[Events]
Format: Layer,Start,End,Style,Text
"""
hi={"eye","thread.","block.","something","pins.","hundred","thousand","face.","looks","wake"}
for a,b,t in cap:
    w=t.split();c=sum(map(len,w));tt=a;gr=[w[i:i+3] for i in range(0,len(w),3)]
    if len(gr)>1 and len(gr[-1])==1:q_=gr.pop();gr[-1]+=q_
    for g in gr:
        d=(b-a)*sum(map(len,g))/c;h+=f"Dialogue: 0,{fmt(tt)},{fmt(tt+d+(.12 if g is gr[-1] else 0))},A,{{\\fscx92\\fscy92\\t(0,70,\\fscx100\\fscy100)}}"+" ".join((r"{\c&H28B8FF&}"+q+r"{\c&HFFFFFF&}") if q in hi else q for q in g)+"\n";tt+=d
open('cap.ass','w').write(h)
