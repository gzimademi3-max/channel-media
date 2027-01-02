"""Alles passt, einer nicht: 5 Formen mit Augen fallen in ihre Loecher, die 6. ist zu gross, drueckt und klemmt, dann geht der Boden auf und alles faellt durch -> wieder leeres Brett.
Neue Folge = neuer Eintrag in FOLGEN (6 Formen in Reihenfolge, die letzte ist zu gross; Farben; Brett; Tisch). Auswahl mit FOLGE=2 python3 formen.py ..."""
import sys,math,os,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy,bmesh; from kit import *; from steine import kugel,lid
FPS=30; D=8.0; F=int(D*FPS)
def poly(n,r,rot=0,innen=None):
    k=n*2 if innen else n; return [((r if not innen or i%2==0 else innen)*math.sin(math.tau*i/k+rot),(r if not innen or i%2==0 else innen)*math.cos(math.tau*i/k+rot)) for i in range(k)]
def rund(p,rad,seg=6):
    """Ecken abrunden"""
    o=[];n=len(p)
    for i in range(n):
        a,b,c=p[i-1],p[i],p[(i+1)%n]; la=math.dist(a,b); lc=math.dist(c,b); q=min(rad,la*.45,lc*.45); s=(b[0]+(a[0]-b[0])*q/la,b[1]+(a[1]-b[1])*q/la); e=(b[0]+(c[0]-b[0])*q/lc,b[1]+(c[1]-b[1])*q/lc)
        for k in range(seg+1): t=k/seg; o.append(tuple((1-t)**2*s[j]+2*t*(1-t)*b[j]+t*t*e[j] for j in (0,1)))
    return o
def herz(r):
    from shapely.geometry import Polygon
    q=Polygon(herz0(r)).buffer(0).buffer(-.07,quad_segs=8).buffer(.14,quad_segs=8).buffer(-.07,quad_segs=8).simplify(.002); return list(q.exterior.coords)[:-1]
def innen(p,d):
    from shapely.geometry import Polygon
    return list(Polygon(p).buffer(d,quad_segs=8).simplify(.002).exterior.coords)[:-1]
def herz0(r): return [(r*.062*16*math.sin(a)**3,r*.062*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))+.03) for a in [math.tau*i/48 for i in range(48)]]
def knopf(k,r,m,d):
    """k Kreise um die Mitte verschmolzen: Blume, Klee"""
    from shapely.geometry import Point; from shapely.ops import unary_union
    q=unary_union([Point(0,0).buffer(m,quad_segs=12)]+[Point(d*math.sin(math.tau*i/k),d*math.cos(math.tau*i/k)).buffer(r,quad_segs=12) for i in range(k)]).buffer(-.03,quad_segs=8).buffer(.06,quad_segs=8).buffer(-.03,quad_segs=8).simplify(.002); return list(q.exterior.coords)[:-1]
def kreuz(a,b): return [(b,a),(b,b),(a,b),(a,-b),(b,-b),(b,-a),(-b,-a),(-b,-b),(-a,-b),(-a,b),(-b,b),(-b,a)]
def tropfen(r): return [(r*math.sin(a),-.07+r*math.cos(a)) for a in [math.radians(50+260*i/40) for i in range(41)]]+[(0,-.07+r*1.62)]
def mehr():
    """Themen-Figuren (02.01.2027), eigene einfache Umrisse: Himmel, Tiere, Essen, Maerchen"""
    from shapely.geometry import Point,Polygon,box; from shapely.ops import unary_union as U; from shapely import affinity as A
    K=lambda x,y,r: Point(x,y).buffer(r,quad_segs=14); E_=lambda x,y,a,b,w=0: A.rotate(A.scale(K(x,y,1),a,b),w,origin=(x,y)); V=lambda *q: Polygon(q)
    def g(q,r=.05): q=q.buffer(-r,quad_segs=8).buffer(2*r,quad_segs=8).buffer(-r,quad_segs=8).simplify(.002); return list(q.exterior.coords)[:-1]
    sp=lambda q: U([q,A.scale(q,-1,1,origin=(0,0))])                  # links und rechts gleich
    return dict(
     mond=g(K(0,0,.47).difference(K(.40,.20,.32)),.04), wolke=g(U([K(-.27,-.08,.19),K(-.05,.07,.28),K(.25,-.05,.22),box(-.27,-.27,.25,.0)]),.03), sonne=g(Polygon(poly(10,.51,0,.39)),.025), regen=g(U([K(0,-.10,.34),V((-.27,.10),(.27,.10),(0,.50))]),.04),
     katze=g(U([E_(0,-.06,.44,.36),sp(V((.09,.22),(.40,.50),(.42,.0)))]),.035), fisch=g(U([E_(-.09,0,.38,.29),V((.14,0),(.50,.30),(.43,0),(.50,-.30))]),.035), falter=g(U([sp(U([K(.25,.17,.24),K(.20,-.21,.19)])),box(-.14,-.2,.14,.2)]),.03), frosch=g(U([E_(0,-.08,.46,.33),sp(K(.24,.20,.17))]),.03),
     hase=g(U([K(0,-.15,.34),sp(E_(.16,.26,.105,.27,-8))]),.03), baer=g(U([K(0,-.05,.40),sp(K(.31,.29,.16))]),.03),
     zitrone=g(U([E_(0,0,.42,.32),sp(K(.43,0,.09))]),.03), eis=g(U([K(0,.14,.34),V((-.31,.08),(.31,.08),(0,-.54))]),.04), karotte=g(U([V((-.33,.04),(.33,.04),(.06,-.54),(-.06,-.54)),E_(0,.05,.34,.17),E_(0,.36,.085,.17),sp(E_(.16,.31,.085,.17,-38))]),.02), keks=g(U([K(0,0,.38)]+[K(.37*math.sin(math.tau*i/9),.37*math.cos(math.tau*i/9),.10) for i in range(9)]),.02),
     birne=g(U([K(0,-.16,.35),K(0,.20,.21),V((-.33,-.05),(.33,-.05),(.20,.25),(-.20,.25)),box(-.08,.3,.08,.52)]),.022), apfel=g(U([sp(U([K(.17,-.02,.30),K(.13,-.17,.28)])),box(-.075,.15,.075,.44),E_(.16,.41,.17,.095,28)]),.02),
     haus=g(U([box(-.33,-.44,.33,.08),V((-.47,.05),(.47,.05),(0,.50)),box(.19,.15,.31,.42)]),.02), baum=g(U([V((-.45,-.26),(.45,-.26),(0,.24)),V((-.35,.02),(.35,.02),(0,.53)),box(-.10,-.48,.10,-.2)]),.03), rakete=g(U([E_(0,.04,.25,.48),sp(V((.15,-.05),(.42,-.44),(.10,-.34))),box(-.13,-.47,.13,-.2)]),.025), diamant=g(V((-.27,.36),(.27,.36),(.48,.10),(0,-.48),(-.48,.10)),.035),
     krone=g(U([V((-.38,-.38),(.38,-.38),(.46,.22),(.38,.26),(.20,.10),(.06,.40),(-.06,.40),(-.20,.10),(-.38,.26),(-.46,.22)),K(0,.38,.10),sp(K(.42,.24,.095))]),.02))
def formen():
    return {**mehr(),**formen0()}
def formen0():
    return dict(blume=knopf(6,.17,.30,.28),klee=knopf(4,.235,.2,.235),kreuz=rund(kreuz(.43,.20),.09),raute=rund([(0,.52),(.42,0),(0,-.52),(-.42,0)],.12),fuenf=rund(poly(5,.47),.11),acht=rund(poly(8,.45,math.pi/8),.07),tropfen=rund(tropfen(.35),.05),oval=[(.45*math.sin(math.tau*i/48),.33*math.cos(math.tau*i/48)) for i in range(48)],kreis=poly(48,.40),quadrat=rund(poly(4,.54,math.pi/4),.12),dreieck=rund([(x,y-.06) for x,y in poly(3,.56)],.16),stern=rund(poly(5,.52,0,.27),.07),herz=herz(.47),sechs=rund(poly(6,.45,math.pi/6),.10))
def kurve(n,ss,tiefe,bev,m):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=tiefe; c.bevel_depth=bev; c.bevel_resolution=4
    for p in ss:
        s=c.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u=True
        for i,(x,y) in enumerate(p): s.points[i].co=(x,y,0,1)
    c.materials.append(m); return bpy.data.objects.new(n,c)
R_,Y_,B_,P_,T_,V_,O_,G_=(255,107,107),(255,201,60),(90,160,255),(255,120,180),(78,205,196),(155,110,255),(255,145,50),(85,205,110)
FOLGEN={1:dict(formen=[('kreis',R_),('stern',Y_),('quadrat',B_),('herz',P_),('dreieck',T_),('sechs',V_)],brett=(250,240,222),tisch=(112,92,214)),
 2:dict(formen=[('blume',P_),('raute',B_),('kreis',G_),('kreuz',V_),('fuenf',R_),('stern',Y_)],brett=(246,250,255),tisch=(20,150,150)),
 3:dict(formen=[('acht',B_),('klee',G_),('dreieck',O_),('tropfen',T_),('quadrat',V_),('herz',(255,70,110))],brett=(255,246,214),tisch=(250,150,60)),
 4:dict(formen=[('stern',O_),('oval',P_),('sechs',T_),('blume',R_),('raute',V_),('klee',G_)],brett=(255,238,244),tisch=(50,110,225)),
 # ab 5 mit Thema. platz = Loch je Form (0 oben links, 1 oben rechts ... 5 unten rechts), damit die grosse nicht immer am gleichen Ort sitzt
 5:dict(formen=[('sonne',(255,178,40)),('wolke',(150,205,255)),('regen',B_),('stern',O_),('kreis',T_),('mond',(255,232,130))],brett=(232,238,255),tisch=(44,48,128),platz=(0,1,3,4,5,2)),
 6:dict(formen=[('katze',O_),('fisch',B_),('falter',V_),('frosch',G_),('hase',(255,160,200)),('baer',(188,122,78))],brett=(255,247,226),tisch=(60,165,100),platz=(4,5,2,3,0,1)),
 7:dict(formen=[('zitrone',Y_),('eis',P_),('karotte',O_),('keks',(205,150,95)),('birne',(165,210,70)),('apfel',(240,62,70))],brett=(240,255,246),tisch=(238,92,120),platz=(1,0,2,5,4,3)),
 8:dict(formen=[('haus',O_),('baum',G_),('herz',P_),('rakete',R_),('diamant',(80,200,240)),('krone',(255,196,40))],brett=(250,240,255),tisch=(120,64,190),platz=(5,2,3,0,1,4))}
FOLGE=FOLGEN[int(os.environ.get('FOLGE','1'))]; ORD=[n for n,_ in FOLGE['formen']]; FA=dict(FOLGE['formen']); GROSS=ORD[5]
OG=[(-.62,1.22),(.62,1.22),(-.62,0),(.62,0),(-.62,-1.22),(.62,-1.22)]; OG=[OG[i] for i in FOLGE.get('platz',range(6))]
LAND=[.35,.95,1.55,2.15,2.75,3.45]; AUF=6.35
def bauen(smp=8,w=540,h=960):
    s=neu(w,h,smp); s.render.fps=FPS; FO=formen(); W={}
    brett=mat('brett',FOLGE['brett'],.45,.2); weiss=mat('we',(252,252,255),.15,1); sw=mat('sw',(24,22,44),.12,1); auge=kugel(.155,weiss); pup=kugel(.088,sw); gl=kugel(.03,mat('g',(255,255,255),.1,1),10)
    aus=rund([(-1.36,-1.98),(1.36,-1.98),(1.36,1.98),(-1.36,1.98)],.3,10); lo=[[(x+ox,y+oy) for x,y in innen(FO[n],.065)] for n,(ox,oy) in zip(ORD,OG)]
    b=kurve('brett',[aus]+lo,.20,.035,brett); s.collection.objects.link(b)
    to=kurve('tisch',[[(-14,-14),(14,-14),(14,14),(-14,14)],[(-1.26,-1.88),(1.26,-1.88),(1.26,1.88),(-1.26,1.88)]],0,0,mat('tisch',FOLGE['tisch'],.95,0)); s.collection.objects.link(to); to.location=(0,0,-.24)
    # dunkler Boden unter den Loechern, zwei Klappen
    KL=[]
    dk=mat('dk',(30,24,62),.7,0)
    for sx in (-1,1):
        me=bpy.data.meshes.new('k'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(me); me.materials.append(dk); o=bpy.data.objects.new('k',me); s.collection.objects.link(o); o.scale=(1.2,3.62,.03); o.location=(sx*.6,0,-.262); KL.append(o)
    for n,(ox,oy) in zip(ORD,OG):
        g=1.24 if n==GROSS else 1.0; e=bpy.data.objects.new(n,None); s.collection.objects.link(e); k=kurve(n,[innen(FO[n],-.045)],.20,.045,mat(n,FA[n])); s.collection.objects.link(k); k.parent=e; au=[]
        klein=n in('dreieck','stern','kreuz','tropfen','raute','mond','regen','hase','karotte','birne','baum','rakete','haus','falter'); ey={'dreieck':-.04,'tropfen':-.06,'wolke':.0,'regen':-.09,'katze':-.05,'frosch':.02,'hase':-.12,'baer':-.02,'eis':.10,'karotte':.0,'birne':-.10,'apfel':-.02,'haus':-.10,'baum':-.10,'diamant':.10,'krone':-.14,'rakete':.08}.get(n,.02); ex={'mond':-.13,'fisch':-.12,'wolke':-.02}.get(n,0); ab=.125 if klein else .15; gr=.78 if klein else .95
        for sx in (-1,1):
            q=bpy.data.objects.new('a',auge); s.collection.objects.link(q); q.parent=e; q.location=(sx*ab+ex,ey,.235); q.scale=(gr,gr,.5*gr); u=bpy.data.objects.new('u',pup); s.collection.objects.link(u); u.parent=e; z=bpy.data.objects.new('g',gl); s.collection.objects.link(z); z.parent=e; u.scale=(gr,gr,.55*gr); au.append((q,u,z,sx*ab+ex,ey,gr))
        W[n]=(e,au,ox,oy,g)
    welt(s,(.82,.86,1),.55,(.006,.004,.02)); licht(s,(-3.4,2.8,6),(0,0,0),3.2,460,(1,.95,.88)); licht(s,(3.6,-3.2,4.5),(0,0,0),4,150,(.78,.84,1))
    cam=kamera(s,(0,-4.3,7.6),(0,.12,.12),86)
    def blick(au,gx,gy,lidz=1):
        for q,u,z,x,y,gr in au:
            u.location=(x+gx*gr,y+gy*gr,.235+.046*gr); z.location=(x+gx*gr+.03*gr,y+gy*gr+.035*gr,.235+.088*gr); q.scale=(gr,gr*lidz,.5*gr); u.scale=(gr,gr*lidz,.55*gr); z.scale=(lidz,)*3
    def bild(f):
        t=f/FPS; auf=max(0,t-AUF); schuett=0
        if t>=AUF: a=min(1,auf/.16); zu=max(0,min(1,(t-7.35)/.35)); w=a*(1-zu)*math.radians(82)
        else: w=0
        for o,sx in zip(KL,(-1,1)): o.rotation_euler=(0,sx*w,0); o.location=(sx*(1.2-.6*math.cos(w)),0,-.262-.6*math.sin(w))
        to.hide_render=False
        for i,n in enumerate(ORD):
            e,au,ox,oy,g=W[n]; L=LAND[i]; dx=dy=0; rot=0; sq=1; z=0; gx=gy=0; li=1; FALL=.42
            if n!=GROSS:
                if t<L: u=(L-t)/FALL; z=5.2*(1-(1-min(1,u))**2)+max(0,u-1)*9; rot=.5*min(1,u)*(-1)**i
                else:
                    u=t-L; sq=1-.30*math.exp(-u*11)*math.cos(u*27); z=.10*math.exp(-u*9)*abs(math.sin(u*16))
                # alle schauen zum Grossen
                if t>3.1: x6,y6=OG[5]; d=math.atan2(y6-oy,x6-ox); k=min(1,(t-3.1)/.2); gx,gy=.06*k*math.cos(d),.06*k*math.sin(d)
                else: gy=-.03
                fall=auf-.07-.02*i
            else:
                sitz=.50
                if t<L: u=(L-t)/FALL; z=sitz+5.2*(1-(1-min(1,u))**2)+max(0,u-1)*9
                else:
                    u=t-L; z=sitz; sq=1-.34*math.exp(-u*8)*math.cos(u*24)
                    if u<1.0: gx,gy=(.0,-.055) if u<.5 else (-.055*math.cos(0),.03)
                    for st in (4.55,5.05,5.5):                     # drei Versuche: hochspringen und draufdruecken
                        v=t-st
                        if 0<=v<.30: z=sitz+.55*math.sin(math.pi*v/.30)
                        elif .30<=v<.9: sq=min(sq,1-.36*math.exp(-(v-.3)*8)*math.cos((v-.3)*25)); z=sitz-.03
                    if 4.5<t<6.3: gy=-.05; gx=0
                    if 5.95<t<AUF+.1: gx,gy=0,.05; li=1 if not 6.05<t<6.15 else .12
                fall=auf-.20
                g=1.24
            if fall>0: z-=7.5*fall*fall+.4*fall; rot+=(.9*fall)*(-1)**i
            if n==GROSS and fall>0: g=1.24-.34*min(1,fall/.10)             # schluepft doch durch
            e.location=(ox+dx,oy+dy,z+(0 if n!=GROSS or fall<=0 else 0)); e.rotation_euler=(0,0,rot); q=(2-sq)**.5; e.scale=(g*q,g*q,(1 if n!=GROSS else 1)*sq); blick(au,gx,gy,li)
            hid=z<-7 or z>9 or (t<L and (L-t)>FALL*1.5)
            e.hide_render=hid
            for c in e.children: c.hide_render=hid
    return s,bild
def klang(pfad):
    import numpy as np, wave
    sr=44100; n=int(D*sr); o=np.zeros(n+sr); rg=np.random.default_rng(5); T=lambda d: np.arange(int(d*sr))/sr
    def rein(t0,x,g=1): i=int(t0*sr); o[i:i+len(x)]+=x*g
    def plopp(f): t=T(.28); k=np.sin(math.tau*f*t)*np.exp(-t*20)+.4*np.sin(math.tau*f*2.76*t)*np.exp(-t*45); k[:500]+=rg.normal(0,.3,500)*np.linspace(1,0,500); return k+np.sin(math.tau*(130*t-120*t*t))*np.exp(-t*26)
    for i,n_ in enumerate(ORD[:5]): rein(LAND[i],plopp(392*2**([0,2,4,7,9][i]/12)),.42)
    def dumpf(): t=T(.4); return np.sin(math.tau*(95*t-60*t*t))*np.exp(-t*13)+.35*np.sin(math.tau*210*t)*np.exp(-t*30)+.3*np.convolve(rg.normal(0,1,len(t)),np.ones(30)/30,'same')*np.exp(-t*30)
    rein(LAND[5],dumpf(),.8)
    for st,g in ((4.55,.6),(5.05,.7),(5.5,.85)):
        t=T(.28); rein(st,np.sin(math.tau*(260*t+700*t*t))*np.sin(math.pi*t/.28)**2,.16); rein(st+.3,dumpf(),g)
    t=T(.10)
    for k in (0,.05): rein(AUF+k,rg.normal(0,1,len(t))*np.exp(-t*90)+np.sin(math.tau*900*t)*np.exp(-t*70),.3)
    t=T(.75); rein(AUF+.1,np.sin(math.tau*(900*t-480*t*t))*np.sin(math.pi*t/.75)**1.2,.20)
    t=T(.10); rein(7.68,rg.normal(0,1,len(t))*np.exp(-t*90)+np.sin(math.tau*600*t)*np.exp(-t*60),.25)
    o[:sr]+=o[n:]; o=np.tanh(o[:n]*1.1); o*=.8/np.abs(o).max(); wv=wave.open(pfad,'wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((o*32767).astype('<i2').tobytes()); wv.close()
if __name__=='__main__':
    s,bild=bauen(int(sys.argv[5]),*map(int,sys.argv[6].split('x')))
    for f in ([int(x) for x in sys.argv[1].split(',')] if ',' in sys.argv[1] else range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))):
        p=f'{sys.argv[4]}/{f:04d}.jpg'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); bild(f); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('BILD',f,round(time.time()-t,1),flush=True)
