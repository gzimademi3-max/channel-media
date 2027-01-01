"""Zahlenfeld: waehle 1-9, gehe so viele Schritte (hoch/runter/links/rechts) -> jeder steht auf 2,4,6,8. Ecken weg, 1 Schritt -> jeder steht auf 5.
Neue Folge = neuer Eintrag in FOLGEN (Farben der 9 Wuerfel, Boden). Der Ablauf bleibt gleich, pruefen() beweist den Trick."""
import sys,math,os,time,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from kit import *; from steine import wuerfel,kugel
FPS=30; D=17.0; F=int(D*FPS); T1,T2,T3,T4=2.9,9.4,11.3,13.7
FOLGEN={1:dict(farben=[(255,107,107),(90,160,255),(255,201,60),(155,110,255),(255,120,180),(78,205,196),(90,160,255),(255,150,70),(155,110,255)],boden=(40,44,110))}
FOLGE=FOLGEN[int(os.environ.get('FOLGE','1'))]; FA=dict(zip(range(1,10),FOLGE['farben']))
def pruefen():
    """Beweis: alle Wege von jeder Zahl"""
    def nb(c,er): x,y=c; return [(a,b) for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if (a,b) in er]
    Z={(x,y):y*3+x+1 for x in range(3) for y in range(3)}; e=set()
    for c,n in Z.items():
        s={c}
        for _ in range(n): s={q for p in s for q in nb(p,Z)}
        e|={Z[p] for p in s}
    assert e=={2,4,6,8},e; er={c for c,n in Z.items() if n not in (1,3,7,9)}
    assert {Z[q] for c in er if Z[c]!=5 for q in nb(c,er)}=={5}
def pop(u): return 1 if u<0 else max(0,(1+.25*math.sin(math.pi*min(1,u/.12))) if u<.12 else 1-((u-.12)/.16)) if u<.28 else 0
def pose(t):
    """Zustand je Wuerfel: z, scale, squash, gx, gy, lid  (gerundet -> gleiche Bilder nur einmal rendern)"""
    o={}
    for n in range(1,10):
        z=0;s=1;sq=1;gx=gy=0;li=1
        x,y=(n-1)%3-1,1-(n-1)//3
        u=t-.05*n                                                   # Start: Hopser der Reihe nach, sofort Bewegung
        if 0<=u<.36: z=.45*math.sin(math.pi*u/.36)
        elif .36<=u<.75: sq=1-.20*math.exp(-(u-.36)*10)*math.cos((u-.36)*25)
        if T1<=t<T2:                                                # Augen gehen Schritte mit
            k=(t-T1)/.72; R=[(1,0),(0,-1),(-1,0),(0,1)]; a,b=R[int(k)%4],R[(int(k)-1)%4]; m=min(1,(k%1)*.72/.13); gx,gy=.055*(b[0]+(a[0]-b[0])*m),.055*(b[1]+(a[1]-b[1])*m)
        for bl in (1.7,4.9,8.1,12.6,15.9):
            if 0<=t-bl<.14: li=.1
        if n in (1,3,7,9): s=pop(t-T2-.25-.16*(1,3,7,9).index(n))
        if n in (2,4,6,8):
            if t>=T3: m=min(1,(t-T3)/.15); gx,gy=-.055*x*m,-.055*y*m
            s=pop(t-T4-.05*(2,4,8,6).index(n))
        if n==5 and t>=T4:
            u=t-T4-.15
            if u>0: s=1+.75*(1-math.exp(-u*9)*math.cos(u*14))
            for h in (.15,1.0,1.85):
                v=t-T4-h
                if 0<=v<.42: z=.7*math.sin(math.pi*v/.42)
                elif .42<=v<.8: sq=1-.22*math.exp(-(v-.42)*10)*math.cos((v-.42)*25)
        if t>D-.30:                                                 # zurueck auf Anfang
            m=(t-(D-.30))/.30; m=m*m*(3-2*m)
            if n==5: s=s+(1-s)*m
            else: s=m
        o[n]=tuple(round(v,3) for v in (z,s,sq,gx,gy,li))
    return o
def bauen(smp,w,h):
    s=neu(w,h,smp); s.render.fps=FPS; weiss=mat('we',(252,252,255),.15,1); sw=mat('sw',(24,22,44),.12,1); auge=kugel(.135,weiss); pup=kugel(.077,sw); W={}
    ft=bpy.data.fonts.load(FONT)
    for n in range(1,10):
        x,y=((n-1)%3-1)*1.1,(1-(n-1)//3)*1.1; e=bpy.data.objects.new(str(n),None); s.collection.objects.link(e); o=bpy.data.objects.new('w',wuerfel(mat(f'f{n}',FA[n]))); s.collection.objects.link(o); o.parent=e; o.location=(0,0,.4875)
        c=bpy.data.curves.new('z','FONT'); c.body=str(n); c.font=ft; c.size=.7; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.02; c.resolution_u=8; c.materials.append(mat('zahl',(255,255,255),.35,.2)); q=bpy.data.objects.new('z',c); s.collection.objects.link(q); q.parent=e; q.location=(0,-.17,.98); au=[]
        for sx in (-1,1):
            a=bpy.data.objects.new('a',auge); u=bpy.data.objects.new('u',pup)
            for k in (a,u): s.collection.objects.link(k); k.parent=e
            a.location=(.155*sx,.245,.965); au.append((a,u,.155*sx))
        W[n]=(e,au,x,y)
    bo=bpy.data.meshes.new('b'); import bmesh; bm=bmesh.new(); bmesh.ops.create_grid(bm,size=16); bm.to_mesh(bo); bo.materials.append(mat('boden',FOLGE['boden'],.9,0)); b=bpy.data.objects.new('b',bo); s.collection.objects.link(b)
    welt(s,(.82,.86,1),.55,(.02,.02,.08)); licht(s,(-3.4,2.8,6.4),(0,0,0),3.2,480,(1,.95,.88)); licht(s,(3.6,-3.2,4.8),(0,0,0),4,160,(.78,.84,1)); kamera(s,(0,-3.9,8.6),(0,.42,.3),86)
    def bild(p):
        if isinstance(p,int): p=pose(p/FPS)
        for n,(e,au,x,y) in W.items():
            z,g,sq,gx,gy,li=p[n]; q=(2-sq)**.5; e.location=(x,y,z); e.scale=(max(g*q,.001),max(g*q,.001),max(g*sq,.001)); hid=g<.02
            for c in e.children: c.hide_render=hid
            for a,u,ax in au: a.scale=(1,li,.55); u.scale=(1,li,.6); u.location=(ax+gx,.245+gy*li,.965+.055)
    return s,bild
import glob
FONT=sys.argv[1] if __name__=='__main__' else (glob.glob('/usr/share/fonts/**/Inter-Black.[ot]tf',recursive=True)+[''])[0]
def gleiche():
    """Bild -> erstes Bild mit genau gleicher Stellung; nur die ersten muessen gerechnet werden"""
    e={}; return {f:e.setdefault(tuple(pose(f/FPS).items()),f) for f in range(F)}
GLEICH=gleiche(); LISTE=sorted(set(GLEICH.values()))
if __name__=='__main__':
    pruefen(); out=sys.argv[2]; w,h=map(int,sys.argv[3].split('x')); fr=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(F); P={f:tuple(pose(f/FPS).items()) for f in range(F)}; print('verschiedene Bilder',len(set(P.values())),'von',F,flush=True)
    s,bild=bauen(8,w,h); da={}
    for f in fr:
        p=f'{out}/{f:04d}.jpg'
        if os.path.exists(p): da[P[f]]=p; continue
        if P[f] in da: shutil.copy(da[P[f]],p); continue
        t=time.time(); bild(dict(P[f])); s.render.filepath=p; bpy.ops.render.render(write_still=True); da[P[f]]=p; print('BILD',f,round(time.time()-t,1),flush=True)
