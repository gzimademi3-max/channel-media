import hell; M=hell.kopie("bounce_rings")
import glowkit as K, cv2, numpy as np, math
from common import clamp
M.BR=20; M.TRAP=50   # 22.12.: Ball groesser; TRAP mitgezogen, damit frei:gefangen bei rund 50:50 bleibt (BR 23 kam immer frei)
class Video(M.Video):
    def __init__(s,n,k=None):
        super().__init__(n,k)
        import colorsys; s.col=[tuple(255*v for v in colorsys.hsv_to_rgb((n*.13+i/42)%1,.78,1)) for i in range(s.k)]
        b=hell.grund([(232,240,248),(246,238,226),(230,244,238),(240,234,248)][n%4],[(168,188,212),(206,186,160),(160,196,182),(186,172,212)][n%4],.48).astype(np.float32)
        yy,xx=np.mgrid[0:M.H,0:M.W].astype(np.float32); R=522
        d=np.hypot(xx-M.CX,yy-M.CY); sh=np.clip(1-(np.hypot(xx-M.CX-14,yy-M.CY-26)-R)/70,0,1)[...,None]*.42; b*=1-sh
        rim=np.clip(R+14-d,0,1)[...,None]; l=(-(xx-M.CX)-(yy-M.CY))/np.maximum(d,1)/1.414; b=b*(1-rim)+(np.float32((92,104,128))*(1+.45*l[...,None]))*rim
        inn=np.clip(R-d,0,1)[...,None]; ch=np.float32((14,18,38))*(1-.35*(d/R)[...,None]**2)+np.float32((10,14,30))*np.exp(-((d-R)/40)**2)[...,None]*-0.6; b=b*(1-inn)+ch*inn
        s.bg=np.clip(b,0,255).astype(np.uint8); s.inn=(np.clip(R-d,0,1)*255).astype(np.uint8)
    def frame(s,t):                                     # Leuchten nur in der Kammer, grosse Zahl in der Mitte hinter dem Ball
        bg=s.bg; fi=min(len(s.s["path"])-1,int(t*M.FPS)); left=s.k-s.s["path"][fi][2]; hs=[h for h in s.s["hits"] if h[0]<=t]; fl=math.exp(-(t-hs[-1][0])*14) if hs else 0
        c=bg.copy()
        if t<s.end: inn=s.s['inner'][min(fi,len(s.s['inner'])-1)]; K.put(c,str(left),200,(255,255,255),M.CY,0,.62+.3*fl,min(1.25,max(.3,inn/215))*(1+.08*fl),M.CX)
        s.bg=c
        try: f=super().frame(t)
        finally: s.bg=bg
        return f
    def put(s,f,x,size,col,y,st=6,a=1,sc=1):
        if y==1500: return M.B.Video.put(s,f,x,size,col,372,st+3,a,sc)
        if x=="RINGS LEFT" or (y==1580): return
        M.B.Video.put(s,f,x,size,(255,214,70) if y==330 else col,y-28 if y<400 else y+40,st+3,a,sc)
def make(ep, out, preview=None):
    m = M.make(ep, out, preview=[])
    if preview is None: K.render(Video(ep["n"]), out, 23)
    return m
