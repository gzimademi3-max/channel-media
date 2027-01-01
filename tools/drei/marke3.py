import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from kit import *; import steine as S
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'marke.py')).read().split("s=szene(800,800")[0]; exec(src)
I='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def zahl(s,x,y,rgb,t):
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e); e.location=(x,y,0); ob(s,S.wuerfel(mat('c',rgb)),e,(0,0,.4875)); we=mat('we',(252,252,255),.15,1); sw=mat('sw',(24,22,44),.12,1)
    for sx in (-1,1): ob(s,S.kugel(.135,we,32),e,(.155*sx,.245,.965),(1,1,.55)); ob(s,S.kugel(.077,sw,32),e,(.155*sx,.25,1.02),(1,1,.6)); ob(s,S.kugel(.026,mat('g',(255,255,255))),e,(.155*sx+.026,.28,1.058))
    c=bpy.data.curves.new('z','FONT'); c.body=t; c.font=bpy.data.fonts.load(I,check_existing=True); c.size=.7; c.align_x=c.align_y='CENTER'; c.extrude=.02; c.resolution_u=10; c.materials.append(mat('z',(255,255,255),.35,.2)); q=bpy.data.objects.new('z',c); s.collection.objects.link(q); q.parent=e; q.location=(0,-.17,.98)
s=szene(800,800,(.01,.01,.03)); boden(s,(255,201,60)); zahl(s,0,0,(255,105,170),'?'); kamera(s,(0,-2.1,4.4),(0,-.03,.5),86); aus(s,'marke/it-knows-your-number-bild.png')
s=szene(2048,1152,(.01,.01,.03),16); boden(s,(40,44,110)); F=[(255,107,107),(90,160,255),(255,201,60),(155,110,255),(255,120,180),(78,205,196),(255,150,70)]
for i in range(13):
    for r,y in ((0,1.75),(1,-1.55)): zahl(s,(i-6)*1.06,y,F[(i*2+r)%7],str((i*4+r*5)%9+1))
kamera(s,(0,-4.2,10.5),(0,0,.3),42); aus(s,'marke/b3.png')
from PIL import Image,ImageDraw,ImageFont
im=Image.open('marke/b3.png').convert('RGB'); d=ImageDraw.Draw(im); B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
d.text((1024,545),'It Knows Your Number',font=ImageFont.truetype(B,104),fill='white',anchor='mm',stroke_width=10,stroke_fill=(16,16,52)); d.text((1024,645),'Pick one. Watch what happens.',font=ImageFont.truetype(B,46),fill=(255,214,64),anchor='mm',stroke_width=6,stroke_fill=(16,16,52)); im.save('marke/it-knows-your-number-banner.png')
s=Image.new('RGB',(1500,590)); s.paste(Image.open('marke/it-knows-your-number-bild.png').convert('RGB').resize((420,420)),(0,0)); s.paste(im.resize((1040,585)),(440,0)); s.save('marke/check.png')
