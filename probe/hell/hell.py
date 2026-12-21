import sys; sys.path.insert(0,'/home/claude/channel-media/tools')
import cv2, numpy as np, math
W,H=1080,1920
def grund(c0,c1,cy=.45):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.clip(np.hypot(xx-W/2,yy-H*cy)/1150,0,1)[...,None]
    return np.clip(np.array(c0,np.float32)*(1-d)+np.array(c1,np.float32)*d+np.random.default_rng(1).uniform(-1.2,1.2,(H,W,1)),0,255).astype(np.uint8)
