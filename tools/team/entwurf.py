import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
M='/home/claude/channel-media/media/';F=lambda s:ImageFont.truetype('/home/claude/skulptur/fonts/l.ttf',s)
C=[('pixelcut_viel_0023',.55,'n_guess','A MUSHROOM?!','o_cut','NOPE.','Pixel Cut'),('kugel_folgen_0004',.55,'n_shock','NUMBER 2!','o_smug','SURE?','Track The Ball'),('country_doppel_0008',.55,'n_shock','COME ON,\nNETHERLANDS!','o_smug','PERU.\nEASY.','Pick A Country'),('kingdom_karte_0006',.25,'n_guess','VENEZUELA!','o_cut','PARAGUAY.','Pick A Kingdom')]
O=[]
for f,q,n,nt,o,ot,name in C:
    p=M+f+'.mp4';D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(D*q),'-i',p,'-frames:v','1','x.png']);g=cv2.imread('x.png');s=.88;w,h=int(1080*s),int(1920*s);k=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA)
    l=(1080-w)//2;k=cv2.copyMakeBorder(k,0,0,l,1080-w-l,cv2.BORDER_REPLICATE);bg=cv2.copyMakeBorder(k,0,1920-k.shape[0],0,0,cv2.BORDER_REPLICATE)

    im=Image.fromarray(bg[...,::-1]).convert('RGBA')
    for fn,x,y,sc in((n,40,1290,.47),(o,560,1290,.42)):
        z=Image.open(f'f_{fn}.png');z=z.resize((int(1080*sc),int(1920*sc)),Image.LANCZOS);im.alpha_composite(z,(max(x,0),y),(max(-x,0),0,z.width,min(z.height,1920-y)))
    d=ImageDraw.Draw(im)
    for t,cx,cy,col,ax in((nt,290,1450,(255,191,26),290),(ot,770,1310,(80,61,145),770)):
        ft=F(54 if len(t)<14 and '\n' not in t else 42);bb=d.multiline_textbbox((cx,cy),t,font=ft,anchor='mm',align='center',spacing=4);r=(bb[0]-30,bb[1]-20,bb[2]+30,bb[3]+20)
        d.polygon([(ax-22,r[3]-4),(ax+22,r[3]-4),(ax,r[3]+34)],fill='white');d.rounded_rectangle(r,30,fill='white',outline=col,width=7);d.multiline_text((cx,cy),t,font=ft,fill=(27,27,47),anchor='mm',align='center',spacing=4)
    O.append(np.array(im.convert('RGB').resize((540,960),Image.LANCZOS)))
g=np.full((960,20,3),255,np.uint8);Image.fromarray(np.vstack([np.hstack([O[0],g,O[1]]),np.full((20,1100,3),255,np.uint8),np.hstack([O[2],g,O[3]])])).save('Entwurf_Nico_Otto_in_unseren_Shorts.png')
