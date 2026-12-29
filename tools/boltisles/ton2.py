import json,numpy as np
from scipy.signal import lfilter
from scipy.io import wavfile
import sys;F=sys.argv[1];D=json.load(open(f'v_{F}/daten.json'));SR=48000;N=int(D['bilder']/30*SR);o=np.zeros(N+SR*2);rng=np.random.default_rng(3)
def add(t,y):
    i=int(max(0,t)*SR);y=y[:max(0,len(o)-i)];o[i:i+len(y)]+=y
def p(t,f,f2,d,ty='triangle',v=.12,w=0):
    n=int(d*SR);x=np.arange(n)/SR;fr=f*(f2/f)**(x/d);ph=np.cumsum(fr)/SR;q=ph%1
    y={'sine':np.sin(2*np.pi*ph),'triangle':4*np.abs(q-.5)-1,'square':np.where(q<.5,1.,-1.),'sawtooth':2*q-1}[ty]
    add(t+w,y*v*(.001/v)**(x/d)*np.minimum(1,x*900))
def r(t,d,v=.1,f=900,w=0):
    n=int(d*SR);x=np.arange(n)/SR;w0=2*np.pi*f/SR;a=np.sin(w0)/1.8;y=lfilter([a/(1+a),0,-a/(1+a)],[1,-2*np.cos(w0)/(1+a),(1-a)/(1+a)],rng.uniform(-1,1,n));add(t+w,y*v*(.001/v)**(x/d))
c={}
for e in D['ton']:
    c[e[0]]=c.get(e[0],0)+1
    if e[0]=='p':p(*e[1:])
    elif e[0]=='r':r(*e[1:])
    else:p(e[1],420,120,.16,'square',.16);p(e[1],900,300,.09,'triangle',.2);r(e[1],.12,.3,500)
L=D['log'];p(L['fail'],300,110,.3,'sawtooth',.09)          # falsch
for i,f in enumerate((523,784)):p(L['swap'],f,f*1.3,.14,'triangle',.16,i*.07)  # Teil getauscht
o=o[:N];print(c,'Spitze',abs(o).max());o=np.tanh(o*(.95/max(.2,np.percentile(abs(o),99.9)))*.9);o[-1200:]*=np.linspace(1,0,1200)
wavfile.write(f'ton_{F}.wav',SR,(np.stack([o,o],1)*.85*32767).astype('int16'))
