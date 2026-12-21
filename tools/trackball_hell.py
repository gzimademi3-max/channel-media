import hell; M=hell.kopie("trackball_glow")
import glowkit as K, cv2, numpy as np, math, random
# Ein Becher ist golden. Welcher, wird blind ausgelost (auch der mit dem Ball ist moeglich) -> kein sicherer Hinweis.
class Video(M.Video):
    def __init__(s,n):
        M.PAL[:]=[((250,240,222),(206,176,138),c,(255,238,205),(200,70,20)) for c in ((36,104,232),(214,48,60),(20,160,120),(130,70,214))]*2
        super().__init__(n); rg=random.Random(5100+n)
        b=hell.grund((252,244,230),(222,200,168),.3).astype(np.float32); yy,xx=np.mgrid[0:M.H,0:M.W].astype(np.float32); hz=M.BY-235
        dz=np.maximum(yy-hz,0); g=(np.sin(dz/(2.2+dz/170)+1.6*np.sin(xx/310)+.9*np.sin(xx/97+dz/60))*.5+.5)*.6+.4*cv2.GaussianBlur(np.random.default_rng(4).random((M.H,M.W)).astype(np.float32),(0,0),sigmaX=60,sigmaY=1.3); wd=np.float32((206,146,88))*(.90+.14*g[...,None])*(1.12-.42*np.clip(np.hypot((xx-540)/760,(yy-M.BY)/520),0,1.3))[...,None]; plank=(np.abs((dz/(1+dz/900))%150-2)<2.2)[...,None]; wd=np.where(plank&(dz[...,None]>30),wd*.72,wd)
        m=np.clip(yy-hz,0,1)[...,None]; b=b*(1-m)+wd*m; b*=1-.30*np.exp(-((yy-hz+2)/9)**2)[...,None]; s.bgi=np.clip(b,0,255).astype(np.uint8)
        for L in s.levels:
            L["gold"]=rg.randrange(L["nc"]); w=L["w"]; L["gim"],_=M.cup(w,(255,190,20),(255,246,200)); rf=L["gim"][:L["foot"]+8][::-1].copy(); rf[...,3]=L["rf"][...,3]; L["grf"]=rf; L["rf"]=L["rf"].copy(); L["rf"][...,3]//=2; L["grf"][...,3]//=2
    def frame(s,t):
        L=next((l for l in s.levels if t<l["end"]),s.levels[-1]); c0=K.blit; im,rf=L["im"],L["rf"]; P=s.pos3(L,t); g=L["gold"]; order=sorted(P,key=lambda c:P[c][1]); z={'i':0,'r':0}
        def b(f,sp,*a):
            if sp is im: c=order[z['i']]; z['i']+=1; sp=L["gim"] if c==g else im
            elif sp is rf: c=order[z['r']]; z['r']+=1; sp=L["grf"] if c==g else rf
            return c0(f,sp,*a)
        p0=K.put
        def p(f,x,size,col,cy,*a): return p0(f,{"WATCH THE BALL":"GOLD CAN LIE!","FOLLOW IT!":"FOLLOW THE BALL!"}.get(x,x),size,(255,214,60) if col==s.ac else col,cy,*((max(a[0],11),)+a[1:] if a else (11,)))
        K.blit,K.put=b,p
        try: return super().frame(t)
        finally: K.blit,K.put=c0,p0
def make(ep, out, preview=None):
    m = M.make(ep, out, preview=[])
    if preview is None: K.render(Video(ep["n"]), out)
    return m
