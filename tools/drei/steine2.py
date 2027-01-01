"""Endlos-Wuerfel mit Augen: das Loch wird dauernd mit kleineren Wuerfeln gefuellt, die Kamera faehrt ohne Pause hinein. Einer schlaeft. Schlaufe = 3 Ringe.
Fassung 2 (01.01.2027, Gzim «Start anpassen»): grosses Loch ab Bild 1, Kamera bleibt rund 1,4 s stehen und taucht erst dann ein; am Schluss beschleunigt sie ins Loch, damit die Schlaufe nahtlos bleibt"""
import sys,os,math,random; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy,bmesh; from kit import *
P=2.2; N=3; FPS=30; F=int(round(P*N*FPS)); FALL=.36; NAH=2.5; REIN=1.5; RAUS=.9
# Neue Folge = neuer Eintrag: 5 Farben, wer schlaeft (Ring, Feld), Frage am Anfang
FOLGEN={2:dict(farben=[(255,140,45),(60,205,120),(255,90,155),(255,222,80),(60,140,255)],schlaf=(1,8),schrift="WILL IT FILL?")}
FOLGE=FOLGEN[int(os.environ.get('FOLGE','2'))]; FARB=FOLGE['farben']; SCHLAF=FOLGE['schlaf']; SCHRIFT=FOLGE['schrift']
MU=[[0,1,0,1],[2,3,2,3],[4,0,4,0]]           # Farben je Ring
def nah(t):
    w=lambda x:.5-.5*math.cos(math.pi*max(0,min(1,x)))
    return NAH**max(1-w(t/REIN),w((t-(P*N-RAUS))/RAUS))
def wuerfel(m):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=.975); bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=.15,segments=5,profile=.5,affect='EDGES'); me=bpy.data.meshes.new('w'); bm.to_mesh(me); smooth(me); me.materials.append(m); return me
def kugel(r,m,seg=20):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r); me=bpy.data.meshes.new('k'); bm.to_mesh(me); smooth(me); me.materials.append(m); return me
def lid(m):
    bm=bmesh.new(); n=12; ring=[]
    for i in range(n+1):
        a=math.pi+math.pi*i/n; c=(.115*math.cos(a),.085*math.sin(a),0); vs=[bm.verts.new((c[0]+.024*math.cos(b)*math.cos(a),c[1]+.024*math.cos(b)*math.sin(a),.024*math.sin(b))) for b in [math.tau*k/8 for k in range(8)]]; ring.append(vs)
    for i in range(n):
        for k in range(8): bm.faces.new((ring[i][k],ring[i][(k+1)%8],ring[i+1][(k+1)%8],ring[i+1][k]))
    bm.faces.new(ring[0]); bm.faces.new(ring[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('l'); bm.to_mesh(me); smooth(me); me.materials.append(m); return me
def bauen(smp=10,w=720,h=1280):
    s=neu(w,h,smp); s.frame_start=0; s.frame_end=F-1; s.render.fps=FPS
    ws=[wuerfel(mat(f'f{i}',c)) for i,c in enumerate(FARB)]; weiss=mat('weiss',(252,252,255),.15,1); sw=mat('sw',(24,22,44),.12,1); auge=kugel(.155,weiss); pup=kugel(.088,sw); li=lid(sw); glanz=kugel(.03,mat('g',(255,255,255),.1,1),10)
    root=bpy.data.objects.new('root',None); s.collection.objects.link(root); T=[]
    dreh=math.radians(20)
    # 12 Felder im Uhrzeigersinn um das innere Loch
    zellen=[(x,0) for x in range(4)]+[(3,y) for y in range(1,4)]+[(x,3) for x in (2,1,0)]+[(0,y) for y in (2,1)]
    for L in range(-4,N+1):
        H=2.0**-L; a=H/4
        for i,(cx,cy) in enumerate(zellen):
            x,y=(cx-1.5)*a,(1.5-cy)*a; e=bpy.data.objects.new('p',None); s.collection.objects.link(e); e.parent=root; k=MU[L%N]
            o=bpy.data.objects.new('w',ws[k[(cx+cy)%2]]); s.collection.objects.link(o); o.parent=e; o.location=(0,0,-.4875)
            schl=(L%N,i)==SCHLAF; d=math.atan2(-y,-x)+dreh
            for sx in (-1,1):
                if schl:
                    q=bpy.data.objects.new('l',li); s.collection.objects.link(q); q.parent=e; q.rotation_euler=(0,0,-dreh); q.location=(.19*sx*math.cos(dreh),-.19*sx*math.sin(dreh),.005); continue
                px,py=.18*sx*math.cos(dreh),-.18*sx*math.sin(dreh)
                q=bpy.data.objects.new('a',auge); s.collection.objects.link(q); q.parent=e; q.location=(px,py,-.01); q.scale=(1,1,.55)
                gx,gy=.055*math.cos(d-dreh),.055*math.sin(d-dreh); u=bpy.data.objects.new('u',pup); s.collection.objects.link(u); u.parent=e; u.location=(px+gx,py+gy,.045); u.scale=(1,1,.6)
                g=bpy.data.objects.new('g',glanz); s.collection.objects.link(g); g.parent=e; g.location=(px+gx+.03,py+gy+.035,.088)
            T.append((e,x,y,a,H,(L+(i+1)/12)*P,schl))
    root.rotation_euler=(0,0,dreh)
    welt(s,(.80,.86,1),.55,(.004,.003,.012)); licht(s,(-3.2,2.6,5.5),(0,0,0),3.2,420,(1,.95,.88)); licht(s,(3.5,-3,4),(0,0,0),4,130,(.75,.82,1))
    kamera(s,(0,-3.05,4.35),(0,.03,0),56)
    def bild(f):
        t=f/FPS; z=2**(t/P); root.scale=(z*nah(t),)*3
        for e,x,y,a,H,tl,schl in T:
            u=tl-t; v=e
            if u>FALL: hz=99; weg=True
            else: weg=False; hz=0 if u<=0 else (1-(1-u/FALL)**2)*H*1.15
            sq=1
            if u<=0 and u>-.30: sq=1-.26*math.exp(u*13)*math.cos(u*30)
            atm=1+.02*math.sin(t*math.tau/P*1)*schl; e.hide_render=weg
            for c in e.children: c.hide_render=weg
            e.location=(x,y,hz); e.scale=(a*(2-sq)**.5,a*(2-sq)**.5,a*sq*atm) 
    return s,bild,T
def klang(pfad):
    import numpy as np, wave
    sr=44100; n=int(F/FPS*sr); o=np.zeros(n); pen=[0,2,4,7,9,12,14,16,19,21,24,26]; rg=np.random.default_rng(3)
    for L in range(N):
        for i in range(12):
            t0=int((L+(i+1)/12)*P*sr)%n; d=int(.22*sr); t=np.arange(d)/sr; fr=392*2**(pen[i]/12); k=np.sin(math.tau*fr*t)*np.exp(-t*26)*.34+np.sin(math.tau*fr*2.76*t)*np.exp(-t*60)*.16; nn=int(.012*sr); k[:nn]+=rg.normal(0,.20,nn)*np.linspace(1,0,nn); th=np.sin(math.tau*(120*t-130*t*t))*np.exp(-t*34)*.34
            idx=(t0+np.arange(d))%n; np.add.at(o,idx,k+th)
    o=np.tanh(o*1.1); o*=.8/np.abs(o).max(); wv=wave.open(pfad,'wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((o*32767).astype('<i2').tobytes()); wv.close()
if __name__=='__main__':
    import time
    von,bis,st,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; s,bild,T=bauen(int(sys.argv[5]) if len(sys.argv)>5 else 10,*(map(int,sys.argv[6].split("x")) if len(sys.argv)>6 else (720,1280)))
    import os
    for f in range(von,bis,st):
        p=f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); bild(f); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('BILD',f,round(time.time()-t,1),flush=True)
