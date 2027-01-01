import sys,math; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy; from kit import *; import steine as S, formen as M
def ob(s,me,p,loc,sc=(1,1,1),rot=(0,0,0)):
    o=bpy.data.objects.new('o',me); s.collection.objects.link(o); o.parent=p; o.location=loc; o.scale=sc; o.rotation_euler=rot; return o
def szene(w,h,bg,smp=24):
    s=neu(w,h,smp); welt(s,(.82,.86,1),.6,bg); licht(s,(-3.4,2.8,6.4),(0,0,0),3.2,480,(1,.95,.88)); licht(s,(3.6,-3.2,4.8),(0,0,0),4,170,(.78,.84,1)); return s
def boden(s,rgb):
    o=M.kurve('b',[[(-40,-40),(40,-40),(40,40),(-40,40)]],0,0,mat('bo',rgb,.95,0)); s.collection.objects.link(o)
def cube(s,x,y,rgb,schl,sc=1):
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e); e.location=(x,y,0); e.scale=(sc,)*3; ob(s,S.wuerfel(mat('c',rgb)),e,(0,0,.4875)); sw=mat('sw',(24,22,44),.12,1); we=mat('we',(252,252,255),.15,1)
    for sx in (-1,1):
        if schl: ob(s,S.lid(sw),e,(.19*sx,.02,.98),(1.15,)*3)
        else: ob(s,S.kugel(.155,we,32),e,(.18*sx,.02,.965),(1,1,.55)); ob(s,S.kugel(.088,sw,32),e,(.18*sx,.05,1.02),(1,1,.6)); ob(s,S.kugel(.03,mat('g',(255,255,255))),e,(.18*sx+.03,.085,1.063))
def form(s,n,x,y,sc=1):
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e); e.location=(x,y,.25*sc); e.scale=(sc,)*3; k=M.kurve(n,[M.innen(M.formen()[n],-.045)],.20,.045,mat(n,M.FA[n])); s.collection.objects.link(k); k.parent=e; g=.78 if n in('dreieck','stern') else .95; ab=.125 if n in('dreieck','stern') else .15; ey=-.04 if n=='dreieck' else .02; sw=mat('sw',(24,22,44),.12,1); we=mat('we',(252,252,255),.15,1)
    for sx in (-1,1): ob(s,S.kugel(.155,we,32),e,(sx*ab,ey,.235),(g,g,.5*g)); ob(s,S.kugel(.088,sw,32),e,(sx*ab,ey+.02,.235+.046*g),(g,g,.55*g)); ob(s,S.kugel(.03,mat('g',(255,255,255))),e,(sx*ab+.03*g,ey+.055,.235+.088*g))
def aus(s,p): s.render.filepath=p; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
s=szene(800,800,(.01,.01,.03)); boden(s,(255,201,60)); cube(s,0,0,(155,110,255),True); kamera(s,(0,-2.1,4.4),(0,-.03,.5),86); aus(s,'marke/never-full-cubes-bild.png')
s=szene(800,800,(.01,.01,.03)); boden(s,(255,201,60)); form(s,'sechs',0,0); kamera(s,(0,-2.1,4.4),(0,-.02,.25),100); aus(s,'marke/one-wont-fit-bild.png')
s=szene(2048,1152,(.01,.01,.03),16); boden(s,(38,36,96)); C=S.FARB
for i in range(13):
    for r,y in ((0,1.75),(1,-1.55)): cube(s,(i-6)*1.06,y,C[(i*2+r)%5],(i+r*3)%6==4)
kamera(s,(0,-4.2,10.5),(0,0,.3),42); aus(s,'marke/b1.png')
s=szene(2048,1152,(.01,.01,.03),16); boden(s,(112,92,214))
for i in range(11):
    for r,y in ((0,1.75),(1,-1.55)): form(s,M.ORD[(i+r*3)%6],(i-5)*1.28,y,1.0)
kamera(s,(0,-4.2,10.5),(0,0,.3),42); aus(s,'marke/b2.png')
from PIL import Image,ImageDraw,ImageFont
for a,t,u,z in (('b1','Never Full Cubes','The hole that never fills up','never-full-cubes-banner'),('b2',"One Won't Fit",'Everything fits. Almost.','one-wont-fit-banner')):
    im=Image.open(f'marke/{a}.png').convert('RGB'); d=ImageDraw.Draw(im); B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
    d.text((1024,545),t,font=ImageFont.truetype(B,118),fill='white',anchor='mm',stroke_width=10,stroke_fill=(16,16,52)); d.text((1024,645),u,font=ImageFont.truetype(B,46),fill=(255,214,64),anchor='mm',stroke_width=6,stroke_fill=(16,16,52)); im.save(f'marke/{z}.png')
