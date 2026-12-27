import sys;sys.path.insert(0,'/tmp')
import pickle,hashlib,subprocess
from ali import *
import pyloudnorm as pl
C=pickle.load(open('/tmp/C.pkl','rb'));g=lambda p:teile(sf.read(p)[0],pause=.25);F={}
for (w,t),c in C.items():
    c=[x for x in c if x[0]]
    if c:
        if w=='otto':c.sort(key=lambda x:x[1]!='alle2')
        F[w,t]=c[0][2]
n5=g('/tmp/st3/nico_5.wav');n2=g('/tmp/st1/nico_2.wav');n4=g('/tmp/st2/nico_4.wav');o3=g('/tmp/st3/otto_3.wav')
for t,s in {"Easy!":n2[5],"Greece!":n5[2],"Ha ha!":n2[12],"I won!":n2[17],"Italy!":n2[21],"Peru!":n5[5],"Piece A!":n5[6],"Piece B!":n5[7],"What?!":n4[15],"Whoa!":n4[17],"Uhhh...":n4[9],"White!":n4[16]}.items():F['nico',t]=s
for i,t in enumerate(["Paraguay.","Peru.","A.","B.","Too easy.","Greece."]):F['otto',t]=o3[8+i]
F['otto','Chile.']=o3[7]
Z='assets/team/stimme_neu/';os.makedirs(Z,exist_ok=True);M=pl.Meter(24000,block_size=.2);aus=[]
P=dict(nico=1.0,otto=.92)
for w in AL:
    for t in AL[w]:
        if (w,t) not in F:print('FEHLT',w,t);continue
        s=F[w,t];p=P[w];s=np.interp(np.arange(0,len(s)-1,p),np.arange(len(s)),s);sf.write('/tmp/a.wav',s/np.abs(s).max()*.8,24000)
        lo=170 if w=='nico' else 75
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/a.wav','-af',f'highpass=f={lo},equalizer=f=350:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=.9:g=4,highshelf=f=7000:g=2,acompressor=threshold=-20dB:ratio=3:attack=4:release=80:makeup=2','/tmp/b.wav'],check=True)
        s,_=sf.read('/tmp/b.wav');i=np.nonzero(np.abs(s)>.02*np.abs(s).max())[0];s=s[max(0,i[0]-240):i[-1]+1400];n=min(1200,len(s));s[-n:]*=np.linspace(1,0,n)
        l=M.integrated_loudness(np.concatenate([s,np.zeros(max(0,5000-len(s)))]));s=s*10**((-15-l)/20);s=np.tanh(s*1.0) if np.abs(s).max()<.9 else np.tanh(s)/np.tanh(np.abs(s).max())*.92
        f=Z+w+'_'+hashlib.md5(t.encode()).hexdigest()[:12]+'.ogg';sf.write(f,s,24000);aus.append((w,t,*werte(s)))
for w in AL:
    q=[a for a in aus if a[0]==w];print(w,len(q),'Dauer %.2f Hoehe %.0f Umfang %.1f'%tuple(np.median([[a[2],a[3],a[4]] for a in q],0)),'kurz:',[(a[1],round(a[2],2)) for a in q if a[2]<.38],'lang:',[(a[1],round(a[2],2)) for a in q if a[2]>1.25])
