"""Text und Ton auf die Bilder aus zahlen.py"""
import sys,math,os,subprocess,wave; import numpy as np
from PIL import Image,ImageDraw,ImageFont
FPS=30;D=17.0;F=510;T1,T2,T3,T4=2.9,9.4,11.3,13.7; import glob; B=glob.glob('/usr/share/fonts/**/Inter-Black.[ot]tf',recursive=True)[0]
G=(255,214,64);W=(255,255,255)
TX=[(0,T1,[[('Pick a ',W),('number',G)]],0),(T1,T2,[[('Move that many ',W),('steps',G)]],1),(T2,T3,[[("You're not on ",W),('these',G)]],0),(T3,T4,[[('Now move ',W),('1 step',G)]],1),(T4,D-.05,[[("You're on ",W),('5!',G)]],2)]
def ease(u): u=min(1,max(0,u)); return 1-(1-u)**3*math.cos(u*6)
def text(d,cx,y,tl,gr):
    f=ImageFont.truetype(B,gr); w=sum(f.getlength(a) for a,_ in tl)
    while w>980: gr-=2; f=ImageFont.truetype(B,gr); w=sum(f.getlength(a) for a,_ in tl)
    x=cx-w/2
    for a,c in tl: d.text((x,y),a,font=f,fill=c,anchor='lm',stroke_width=9,stroke_fill=(16,16,52)); x+=f.getlength(a)
def pfeil(d,cx,cy,r,w,an):
    d.rounded_rectangle((cx-r,cy-r,cx+r,cy+r),r*.34,fill=G if an else (255,255,255),outline=(16,16,52),width=7); c,s=math.cos(w),math.sin(w); P=[(-.55,-.16),(.02,-.16),(.02,-.48),(.6,0),(.02,.48),(.02,.16),(-.55,.16)]
    d.polygon([(cx+r*(x*c-y*s),cy+r*(x*s+y*c)) for x,y in P],fill=(16,16,52))
def bild(f,ordner):
    t=f/FPS; im=Image.open(f'{ordner}/{f:04d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS); d=ImageDraw.Draw(im)
    for a,b,z,art in TX:
        if a<=t<b:
            k=1 if a==0 else .6+.4*ease((t-a)/.25); text(d,540,330,z[0],int((118 if art!=2 else 150)*k))
            if art==1:
                i=int((t-T1)/.72)%4 if a==T1 else -1
                for j,w in enumerate((0,math.pi/2,math.pi,-math.pi/2)): pfeil(d,540+(j-1.5)*150,475,56,w,i==j)
            if art==2 and t>T4+.9: text(d,540,1660,[('Try another number',W)],int(76*(.6+.4*ease((t-T4-.9)/.25))))
    return im
def klang(p):
    sr=44100;n=int(D*sr);o=np.zeros(n+sr*2);rg=np.random.default_rng(4);T=lambda d:np.arange(int(d*sr))/sr
    def rein(a,x,g): i=int(a*sr);o[i:i+len(x)]+=x*g
    def ton(fr,l=.25,k=18): t=T(l);return np.sin(math.tau*fr*t)*np.exp(-t*k)+.3*np.sin(math.tau*fr*2.76*t)*np.exp(-t*k*2.3)
    def pl(a,b): t=T(.14);return np.sin(math.tau*(a*t+(b-a)*t*t/.28))*np.exp(-t*16)
    for i in range(1,10): rein(.05*i+.36,ton(392*2**([0,2,4,7,9,12,14,16,19][i-1]/12)),.22)
    for i in range(9): rein(T1+.72*i,ton(620 if i%4 else 820,.12,45),.34)
    for i in range(4): rein(T2+.25+.16*i,pl(420+90*i,900+120*i),.5)
    rein(T3,ton(820,.12,45),.4)
    l=T4-T3-.5; t=T(l); rein(T3+.45,rg.normal(0,1,len(t))*(.5+.5*np.sign(np.sin(math.tau*18*t)))*np.linspace(.15,1,len(t))*.10,1)   # Trommelwirbel
    for i,fr in enumerate((523,659,784,1047)): rein(T4+.05+.07*i,ton(fr,.9,5),.30)
    for h in (.57,1.42,2.27): t=T(.25);rein(T4+h,np.sin(math.tau*(120*t-110*t*t))*np.exp(-t*20),.5)
    o=np.tanh(o[:n]*1.1);o*=.8/np.abs(o).max();w=wave.open(p,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    o,aus=sys.argv[1:3]; klang('c.wav')
    if len(sys.argv)>3:
        L=[bild(int(x),o).resize((360,640)) for x in sys.argv[3].split(',')]; s=Image.new('RGB',(360*len(L),640)); [s.paste(a,(360*i,0)) for i,a in enumerate(L)]; s.save(aus); sys.exit()
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i c.wav -pix_fmt yuv420p -c:v libx264 -crf 16 -preset veryfast -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest {aus}'.split(),stdin=subprocess.PIPE)
    for f in range(F): p.stdin.write(bild(f,o).tobytes())
    p.stdin.close(); p.wait()
