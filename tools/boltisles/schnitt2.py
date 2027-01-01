import json,cv2,numpy as np,subprocess,sys,os
F=sys.argv[1];A,B=dict(kisten=('werfer','faust'),wasser=('faust','propeller'),turm=('rollen','saug'),kaefer=('faust','hammer'),magnet=('antenne','magnet'),haken=('werfer','haken'),duesen=('rollen','duesen'),lampe=('federn','duesen'),ventil=('werfer','faust'),kristall=('faust','werfer'),hammer=('propeller','hammer'))[F];AUS=dict(kisten='hit0',wasser='flug',turm='klett',kaefer='hit',magnet='lauf',haken='zug',duesen='zug',lampe='licht',ventil='zug',kristall='treffer',hammer='hit0')[F]
D=json.load(open((f'v_{F}' if os.path.exists(f'v_{F}/daten.json') else f'p_{F}')+'/daten.json'));L=D['log'];N=D['bilder'];I=lambda n:cv2.imread(f'e_{n}.png',-1)
q,x,g,l,u,nw,kom=map(I,('q_'+F,'x','g','l','u','n','k'));XA,XB=(230,850) if F=='turm' else (380,700);C={k:I(k) for k in(A+'an',A+'off',B,B+'an')}
def leg(im,b,cx,cy,s=1.,a=1.):
    if a<=.01 or s<=.02:return
    if abs(s-1)>.003:b=cv2.resize(b,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    h,w=b.shape[:2];X=int(cx-w/2);Y=int(cy-h/2);x0,y0=max(0,X),max(0,Y);x1,y1=min(1080,X+w),min(1920,Y+h)
    if x1<=x0 or y1<=y0:return
    z=b[y0-Y:y1-Y,x0-X:x1-X];al=z[:,:,3:4].astype('float32')*(a/255);R=im[y0:y1,x0:x1];im[y0:y1,x0:x1]=(R*(1-al)+z[:,:,:3]*al).astype('uint8')
pop=lambda t,d=.22:0 if t<0 else 1+.28*np.sin(min(1,t/d)*np.pi) if t>.07 else t/.07
def bild(i):
    im=cv2.imread(f'v_{F}/{i:04d}.jpg');t=(i+1)/30;aus=1-np.clip((t-L[AUS])/.25,0,1);tf=L['fail'];ts=L['swap'];te=L['ende']+.12
    leg(im,q,540,225,1,aus);leg(im,C[A+('an' if t<tf else 'off')],XA,470,1,aus);leg(im,C[B if t<ts else B+'an'],XB,470,1+.18*np.sin(np.clip((t-ts)/.3,0,1)*np.pi),aus)
    if t>=tf:leg(im,x,XA,455,.8*pop(t-tf),aus)
    if t<te:leg(im,u,540,225,1,1-aus)
    leg(im,g,540,330,pop(t-te));leg(im,l,540,470,pop(t-te-.1))
    if F in('turm','kaefer','duesen','ventil','kristall'):leg(im,nw,540,585,pop(t-te-.2))
    leg(im,kom,540,670 if F in('turm','kaefer','duesen','ventil','kristall') else 595,pop(t-te-.35))        # Community (Ja von Gzim 29.12. 22:54): ab 31.12. in jeder Folge
    return im
if len(sys.argv)>2:
    for i in map(int,sys.argv[2:]):cv2.imwrite(f'k_{F}_{i}.jpg',cv2.resize(bild(i),(405,720)))
else:
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -i ton_{F}.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart Bolt_Isles_{F}.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(N):p.stdin.write(bild(i).tobytes())
    p.stdin.close();p.wait()
