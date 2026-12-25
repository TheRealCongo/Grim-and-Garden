"""Who is drawn over whom, for a tool of the shed (no Blender): python wardrobe_order.py rake,scythe,trowel,shovel -> TMP/w_order_<tool>.json
"order": as in undertaker_bare (see wardrobe_pack.py), but measured with this tool. "back": where Old Wheezer goes into that list, 1 = straight over the body .. 4 = over everything."""
import sys, os, json, types
from unittest.mock import MagicMock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ORDERS = [("coat","hat","tool"),("coat","tool","hat"),("hat","tool","coat"),("tool","coat","hat")]
def world():
    class _NS: pass
    b = MagicMock(); b.types.NodeSocket = _NS; sys.modules["bpy"] = b; m = types.ModuleType("mathutils"); m.Matrix = MagicMock(); sys.modules["mathutils"] = m
    import gg
    def mk(n,*a,**k): gg._m[n] = MagicMock(); return gg._m[n]
    gg.mat = gg.gauze = gg.flat = mk
    import wardrobe as W; return gg, W
def measure(gg, W, tool, frames):
    import numpy as np
    Q = 4.; NX,NY = 170,190
    def cloud(parts):
        P = []
        for g,m in parts: v = gg.xf(m,g.v); a,b,c = (v[g.f[:,i]] for i in range(3)); P += [v,(a+b)/2,(b+c)/2,(a+c)/2,(a+b+c)/3]
        return np.vstack(P)
    def depth(P,d):
        p = P@gg.rotm(0,0,-45.*d).T; x = ((p@gg.RIGHT)*gg.PPU/Q+NX/2).astype(int); y = (-(p@gg.CUP)*gg.PPU/Q+NY*.7).astype(int); z = p@gg.CDIR; k = (x>=0)&(x<NX)&(y>=0)&(y<NY)
        o = np.full(NX*NY,-1e9); np.maximum.at(o,y[k]*NX+x[k],z[k]); return o
    out = {}
    for an,i,n,dirs in frames:
        D = W.split(an,i,n); P = dict(hat=cloud([(W.U.hat,D["hat"])]), coat=cloud(W.c_coat(D)), tool=cloud([(W.U.SHOVEL,D["shovel"])] if tool=="shovel" else W.TOOLS[tool][0](D)), back=cloud(W.TOOLS["wheezer"][0](D))); B = cloud(W.TOOLS["wheezer"][1](D)); r = []
        for d in dirs:
            b = depth(B,d); L = {k:(lambda o: np.where(o<b-.01,-1e9,o))(depth(v,d)) for k,v in P.items()}; w = lambda lo,up: int(((L[lo]>-1e8)&(L[up]>-1e8)&(L[lo]>L[up]+.02)).sum())          # cells in which the lower one should have been in front
            cost = lambda seq: sum(w(seq[a],seq[c]) for a in range(len(seq)) for c in range(a+1,len(seq))); o = int(np.argmin([cost(s) for s in ORDERS])); s = list(ORDERS[o])
            k = int(np.argmin([cost(s[:q]+["back"]+s[q:]) for q in range(4)])); r.append((o,k+1))
        out[(an,i)] = dict(zip(dirs,r))
    return out
if __name__=="__main__":
    gg,W = world()
    for tool in sys.argv[1].split(","):
        F = [(an,i,n,(1,) if an=="grabbed" else tuple(range(8))) for an,n,_ in W.MOVES for i in range(n)]; o = measure(gg,W,tool,F); at = lambda an,i,d,k: str(o[(an,i)][1 if an=="grabbed" else d][k])
        json.dump({n:["".join(at(an,i,d,k) for an,i,_,_ in F) for d in range(8)] for k,n in enumerate(("order","back"))},open(os.path.join(gg.TMP,"w_order_%s.json"%tool),"w")); print(tool,"done",flush=True)
