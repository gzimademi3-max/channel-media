"""Neuer Schnitt: kein Fragetext, keine Karten. Kurze Woerter zur Aktion: FIST? -> X -> HAMMER! -> boltisles.com klein"""
import json,cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
F,A,B=sys.argv[1:4];D=json.load(open(f'v_{F}/daten.json'));L=D['log'];N=D['bilder'];FT='lilita.ttf'
def wort(t,gr,c,rand=20):
    f=ImageFont.truetype(FT,gr);w=int(f.getlength(t))+2*rand+40;im=Image.new('RGBA',(w,int(gr*1.5)),(0,0,0,0));ImageDraw.Draw(im).text((w/2,gr*.75),t,font=f,fill=c,anchor='mm',stroke_width=rand,stroke_fill=(27,50,60));return im
W={'a':wort(A,190,'white'),'b':wort(B,190,(255,201,60)),'u':wort('boltisles.com',84,'white',13)}
x=Image.new('RGBA',(300,300));d=ImageDraw.Draw(x)
for w,c in((70,(27,50,60)),(42,(232,64,47))):
    for p in((50,50,250,250),(250,50,50,250)):d.line(p,fill=c,width=w);[d.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=c) for q in(p[:2],p[2:])]
pop=lambda t,d=.2:0 if t<0 else t/.06 if t<.06 else 1+.22*np.sin(min(1,t/d)*np.pi)
def leg(im,e,cx,cy,s):
    if s>.03:q=e.resize((max(1,int(e.width*s)),max(1,int(e.height*s))),Image.LANCZOS);im.paste(q,(int(cx-q.width/2),int(cy-q.height/2)),q)
def bild(i):
    im=Image.open(f'v_{F}/{i:04d}.jpg').convert('RGB');t=(i+1)/30;sh=0
    for h in STOSS:
        u=t-h
        if 0<=u<.22:sh=max(sh,14*(1-u/.22))
    if t<9:im=im.transform(im.size,Image.AFFINE,(.97,0,16.2+sh*np.sin(i*2.6),0,.97,28.8+sh*np.cos(i*3.1)),Image.BICUBIC,fillcolor=(232,190,160))
    if t<L['swap']-.08:
        leg(im,W['a'],540,250,1)
        if t>=L['fail']-.25:leg(im,x,540,250,pop(t-L['fail']+.25))
    elif t<L['hit']+.75:leg(im,W['b'],540,250,pop(t-L['swap']))
    else:leg(im,W['u'],540,250,pop(t-L['hit']-.75))
    return im
STOSS=sorted({round(e[1],2) for e in D['ton'] if e[0]=='r' and e[3]>=.15 and e[2]>=.1}|{L['hit']})
if len(sys.argv)>4:
    z=[bild(int(i)).resize((324,576)) for i in sys.argv[4].split(',')];s=Image.new('RGB',(324*len(z),576));[s.paste(a,(324*k,0)) for k,a in enumerate(z)];s.save('k.png');print(STOSS,N)
else:
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i ton_{F}.wav -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart Bolt_Isles_{F}.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(N):p.stdin.write(bild(i).tobytes())
    p.stdin.close();p.wait()
