"""The Rose Queen's gloved hand for grab_widow, one skin per pose (handshape.py) -> grab_hands.npz. No Blender: python grab_hand.py"""
import os, sys, math, numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import handshape as H
arr=lambda v: np.asarray(v,float)
def key(c,s,w): return "%d_%d_%d"%(round(c/4)*4,round(s/4)*4,round(w*5))
def pose(k):
    c,s,w=[float(v) for v in k.split("_")]; w/=5; f=[]
    for j in range(4): b=8+.92*c+w*math.sin(j*1.3+w*3)*5; f.append(((j-1.5)/1.5*s,b*.72,b,b*.9))
    g=min(1.,max(0.,(c-26)/24.)); t=arr([(7,-7.5,-4),(19,-18,-7),(28,-29,-8),(36,-39,-7)])*(1-g)+arr([(7,-7,-6),(18,-13,-16),(29,-15,-28),(39,-12,-38)])*g
    return dict(ln=(1.20,1.17,1.20,1.34),f=f,th=t.tolist(),dev=0.,sc=1.)
def make(k):
    H.POSE["x"]=pose(k); m=H.make("x",1.15); B=H.bones("x"); n=len([q for q in m if q.startswith("l")])
    for i,(p,nn,s) in enumerate(B):          # the pink line on the palm's side of each finger as well
        q=[]
        for a in range(3):
            for t in np.linspace(0,1,5)[(a>0):]: d=-nn[a+1]*.86-s*.52; q.append(p[a]+(p[a+1]-p[a])*t+d/np.linalg.norm(d)*(H.FR[i,a]+(H.FR[i,a+1]-H.FR[i,a])*t))
        m["l%d"%(n+i)]=arr(q)[2:-2]
    return m
if __name__=="__main__":
    from multiprocessing import Pool
    import types; from unittest.mock import MagicMock; mm=types.ModuleType("mathutils"); mm.Matrix=MagicMock(); sys.modules["bpy"]=MagicMock(); sys.modules["mathutils"]=mm; import gg          # her pose of each frame is in grabs.py
    t=open(os.path.join(HERE,"grabs.py"),encoding="utf-8").read(); n=dict(track=gg.track,math=math); i=t.index("def keys("); exec(t[i:t.index("\n",i)],n); i=t.index("def wpose("); exec(t[i:t.index("def widow(",i)],n); ks=list(dict.fromkeys(key(*n["wpose"](float(k))) for k in range(38))); o={}
    for k in ks:
        m=make(k); o.update({k+"|"+a:np.float32(b) if a!="f" else np.int32(b) for a,b in m.items()}); print(k,len(m["v"]),flush=True)
    np.savez_compressed(os.path.join(HERE,"grab_hands.npz"),**o)
