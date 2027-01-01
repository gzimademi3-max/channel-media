"""Frage ueber den ersten Sekunden: python3 schrift.py "WILL IT|FILL?" AUS.png"""
import sys,glob; from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im); y=int(sys.argv[3]) if len(sys.argv)>3 else 250
PF=(glob.glob('/usr/share/fonts/**/Inter-Black.[ot]tf',recursive=True)+glob.glob('/usr/share/fonts/**/Inter.ttc',recursive=True))[0]   # anderer Ort auf GitHub
for z in sys.argv[1].split('|'):
    f=ImageFont.truetype(PF,138); w=d.textlength(z,font=f); x=(1080-w)/2
    d.text((x,y+10),z,font=f,fill=(12,10,30,255),stroke_width=20,stroke_fill=(12,10,30,255)); d.text((x,y),z,font=f,fill=(255,255,255,255),stroke_width=14,stroke_fill=(12,10,30,255)); y+=185
im.save(sys.argv[2])
