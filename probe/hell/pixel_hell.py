import hell, pixelcut_glow as M, glowkit as K, cv2, numpy as np, math
# Erkennen soll spaeter kommen: grobe Stufen laufen langsamer, feine schneller. Start bei Schnitt 2.
M.DT[:]=[.34,.40,.75,1.0,1.35,1.55,1.65,1.6,1.2,.62,.50,.50,.50,.50]; M.CUT=.34
M.TS[:]=[M.T0+sum(M.DT[:i])-.36 for i in range(M.NC+1)]; M.TR=M.TS[-1]+.12; M.DUR=M.TR+1.35
def brett():
    b=hell.grund((250,241,226),(212,186,150),.48).astype(np.float32); yy,xx=np.mgrid[0:M.H,0:M.W].astype(np.float32); x0,y0,x1,y1=22,M.Y0-40,M.W-22,M.Y0+M.S+40
    def rr(px,ox=0,oy=0): qx=np.abs(xx-ox-(x0+x1)/2)-(x1-x0)/2+64-px; qy=np.abs(yy-oy-(y0+y1)/2)-(y1-y0)/2+64-px; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-64
    b*=1-.45*np.clip(1-rr(0,8,30)/60,0,1)[...,None]; m=np.clip(.5-rr(0),0,1)[...,None]
    g=np.sin(yy/7+3.2*np.sin(xx/210)+1.7*np.sin(xx/77+yy/160))*.5+.5; w=np.float32((186,122,66))*(.86+.2*g[...,None])+np.random.default_rng(3).normal(0,3,(M.H,M.W,1)); e=rr(0); w=w*(1+.30*np.exp(-((e+5)/5)**2)[...,None]*np.clip(-(yy-(y0+y1)/2)/500,-1,1)[...,None]); b=b*(1-m)+w*m
    i=np.clip(1-np.abs(rr(-34)+4)/12,0,1)[...,None]; b*=1-.5*i; return np.clip(b,0,255).astype(np.uint8)
class Video(M.Video):
    def __init__(s,n): super().__init__(n); s.br=brett()
    def amb(s,k): return s.br
    def frame(s,t):
        b=s.br
        if t>=M.TR: s.br=cv2.convertScaleAbs(b,alpha=.97/(1+.5*min(1,(t-M.TR)/.75)))
        p0=K.put
        def p(f,x,size,col,cy,st=6,a=1.0,sc=1.0,*r,**k):
            if cy==250: e=min(1,(t-M.TR)/.12); a,sc,st=1,.85+.15*e,10
            if cy==1472: cy,size,st,a=1530,76,8,max(0,min(1,(t-M.TR-.35)*6))
            return p0(f,x,size,col,cy,st,a,sc,*r,**k)
        K.put=p
        try: return super().frame(t)
        finally: s.br=b; K.put=p0
def make(n,out): K.render(Video(n),out)
