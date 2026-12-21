"""Helle Fassungen (22.12.2026, Ideen aus der Zusammenarbeit mit Antigravity): gemeinsame Helfer."""
import importlib.util, os
import cv2, numpy as np, math
W,H=1080,1920
def grund(c0,c1,cy=.45):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.clip(np.hypot(xx-W/2,yy-H*cy)/1150,0,1)[...,None]
    return np.clip(np.array(c0,np.float32)*(1-d)+np.array(c1,np.float32)*d+np.random.default_rng(1).uniform(-1.2,1.2,(H,W,1)),0,255).astype(np.uint8)
def kopie(name):
    """eigene Kopie eines Generators, damit Farben und Masse der normalen Fassung unveraendert bleiben"""
    s=importlib.util.spec_from_file_location(name+"_hellkopie",os.path.join(os.path.dirname(os.path.abspath(__file__)),name+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
