import hell; M=hell.kopie("marble_glow")
import glowkit as K, cv2, numpy as np
P=[((218,230,242),(146,172,204),[(20,110,240),(120,60,230),(230,30,120),(240,120,0)]),((240,230,212),(200,176,138),[(0,150,120),(20,110,230),(120,70,220),(220,50,110)])]
class Video(M.Video):
    def __init__(s,n):
        M.PAL[:]=[P[i%2] for i in range(8)]; super().__init__(n,True); s.glow=(s.glow*0.0).astype(np.uint8); e=s.o[:,:30]; e[:]=np.maximum(e,(126,88,54)); e=s.o[:,-30:]; e[:]=np.maximum(e,(126,88,54))
        for g in s.r.G:
            y=int(g-s.Y0)
            for h,c in ((13,(150,16,26)),(9,(236,38,50))): s.o[y-h:y+h,M.X0:M.X1]=c
            s.o[y-7:y-4,M.X0:M.X1]=(255,150,150); s.im[y-13:y+13,M.X0:M.X1]=0
    def frame(s,t):
        p0=K.put
        def p(f,x,size,col,cy,*a,**k): return p0(f,x,size,col,{650:690,790:824}.get(cy,cy),*a,**k)
        K.put=p
        try: return super().frame(t)
        finally: K.put=p0
def make(ep, out, preview=None):
    m = M.make(ep, out, preview=[])
    if preview is None: K.render(Video(ep["n"]), out)
    return m
