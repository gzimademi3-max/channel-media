import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from kit import *; import steine as S
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'marke.py')).read().split("s=szene(800,800")[0]; exec(src)
I='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def zahl(s,x,y,rgb,t):
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e); e.location=(x,y,0); ob(s,S.wuerfel(mat('c',rgb)),e,(0,0,.4875)); we=mat('we',(252,252,255),.15,1); sw=mat('sw',(24,22,44),.12,1)
    for sx in (-1,1): ob(s,S.kugel(.135,we,32),e,(.155*sx,.245,.965),(1,1,.55)); ob(s,S.kugel(.077,sw,32),e,(.155*sx,.25,1.02),(1,1,.6)); ob(s,S.kugel(.026,mat('g',(255,255,255))),e,(.155*sx+.026,.28,1.058))
    c=bpy.data.curves.new('z','FONT'); c.body=t; c.font=bpy.data.fonts.load(I,check_existing=True); c.size=.7; c.align_x=c.align_y='CENTER'; c.extrude=.02; c.resolution_u=10; c.materials.append(mat('z',(255,255,255),.35,.2)); q=bpy.data.objects.new('z',c); s.collection.objects.link(q); q.parent=e; q.location=(0,-.17,.98)

from PIL import Image,ImageDraw,ImageFont
B='/usr/share/fonts/opentype/inter/Inter-Black.otf'; F=[(255,107,107),(90,160,255),(255,201,60),(155,110,255),(255,120,180),(78,205,196),(255,150,70)]; C=S.FARB
def reihen(s,setz):
    for i in range(13):
        for r,y in ((0,2.05),(1,-1.95)): setz((i-6)*1.06,y,i,r)
    for j,x in enumerate((-4.45,-3.35,3.35,4.45)): setz(x,.08,j*3+1,2)
for nr,(t,gr,u,z,bo) in enumerate((('Never Full Cubes',104,'The hole that never fills up','never-full-cubes',(38,36,96)),("One Won't Fit",112,'Everything fits. Almost.','one-wont-fit',(112,92,214)),('It Knows Your Number',86,'Pick one. Watch what happens.','it-knows-your-number',(40,44,110)))):
    s=szene(2048,1152,(.01,.01,.03),16); boden(s,bo)
    if nr==0: reihen(s,lambda x,y,i,r: cube(s,x,y,C[(i*2+r)%5],(i==4 if r==2 else (i+r*3)%6==4)))
    if nr==1: reihen(s,lambda x,y,i,r: form(s,M.ORD[(i+r*3)%6],x*(1.2 if r<2 else 1),y))
    if nr==2: reihen(s,lambda x,y,i,r: zahl(s,x,y,F[(i*2+r)%7],str((i*4+r*5)%9+1)))
    kamera(s,(0,-4.2,10.5),(0,0,.3),42); aus(s,'marke/b.png'); im=Image.open('marke/b.png').convert('RGB'); d=ImageDraw.Draw(im)
    d.text((1024,545),t,font=ImageFont.truetype(B,gr),fill='white',anchor='mm',stroke_width=9,stroke_fill=(16,16,52)); d.text((1024,635),u,font=ImageFont.truetype(B,42),fill=(255,214,64),anchor='mm',stroke_width=6,stroke_fill=(16,16,52)); im.save(f'marke/{z}-banner.jpg',quality=93); im.save(f'marke/{z}-banner.png')
s=Image.new('RGB',(1200,1000)); [s.paste(Image.open(f'marke/{z}-banner.png').crop((0,364,2048,788)).resize((1200,248)),(0,i*260)) for i,z in enumerate(('never-full-cubes','one-wont-fit','it-knows-your-number'))]; s.save('marke/check.png')
