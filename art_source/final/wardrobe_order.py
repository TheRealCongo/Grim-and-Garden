"""Who is drawn over whom, for a tool of the shed (no Blender): python wardrobe_order.py rake,scythe,trowel,shovel -> TMP/w_order_<tool>.json
    python wardrobe_order.py over lullaby,...    -> TMP/w_order_<growth>.json, "over": the layer straight over which a growth is laid, 0 bare, 1 coat, 2 hat, 3 tool; a growth on his back never goes under Old Wheezer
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
def clouds(gg, W):
    import numpy as np
    Q = 4.; NX,NY = 170,190
    def cloud(parts):
        P = []
        for g,m in parts: v = gg.xf(m,g.v); a,b,c = (v[g.f[:,i]] for i in range(3)); P += [v,(a+b)/2,(b+c)/2,(a+c)/2,(a+b+c)/3]
        return np.vstack(P)
    def depth(P,d):
        p = P@gg.rotm(0,0,-45.*d).T; x = ((p@gg.RIGHT)*gg.PPU/Q+NX/2).astype(int); y = (-(p@gg.CUP)*gg.PPU/Q+NY*.7).astype(int); z = p@gg.CDIR; k = (x>=0)&(x<NX)&(y>=0)&(y<NY)
        o = np.full(NX*NY,-1e9); np.maximum.at(o,y[k]*NX+x[k],z[k]); return o
    return cloud, depth
def measure(gg, W, tool, frames):
    import numpy as np
    cloud,depth = clouds(gg,W); out = {}
    for an,i,n,dirs in frames:
        D = W.split(an,i,n); P = dict(hat=cloud([(W.U.hat,D["hat"])]), coat=cloud(W.c_coat(D)), tool=cloud([(W.U.SHOVEL,D["shovel"])] if tool=="shovel" else W.TOOLS[tool][0](D)), back=cloud(W.TOOLS["wheezer"][0](D))); B = cloud(W.TOOLS["wheezer"][1](D)); r = []
        for d in dirs:
            b = depth(B,d); L = {k:(lambda o: np.where(o<b-.01,-1e9,o))(depth(v,d)) for k,v in P.items()}; w = lambda lo,up: int(((L[lo]>-1e8)&(L[up]>-1e8)&(L[lo]>L[up]+.02)).sum())          # cells in which the lower one should have been in front
            cost = lambda seq: sum(w(seq[a],seq[c]) for a in range(len(seq)) for c in range(a+1,len(seq))); o = int(np.argmin([cost(s) for s in ORDERS])); s = list(ORDERS[o])
            k = int(np.argmin([cost(s[:q]+["back"]+s[q:]) for q in range(4)])); r.append((o,k+1))
        out[(an,i)] = dict(zip(dirs,r))
    return out
def over(gg, W, grown, frames):
    """{growth: {(move,frame): {direction: digit}}}, "hedgehog" also gives his long quills: "quills": eight times [root x, y, tip x, y (from the anchor), 1 = over everything, 0 = under him]; those with steam give "puffs" in the same way, one for each column of it: start and end"""
    import numpy as np
    cloud,depth = clouds(gg,W); out = {g:{} for g in grown}; base = measure(gg,W,"shovel",frames); far = lambda a,b: (a>-1e8)&(b>-1e8)
    for an,i,n,dirs in frames:
        D = W.split(an,i,n); P = dict(hat=cloud([(W.U.hat,D["hat"])]),coat=cloud(W.c_coat(D)),tool=cloud([(W.U.SHOVEL,D["shovel"])])); G = {g:cloud(W.TOOLS[g][0](D)) for g in grown}; B = cloud(W.TOOLS["wheezer"][1](D)); Q = W.quills(D) if "hedgehog" in grown else []; H = cloud(W.bare(D)+W.c_coat(D)+[(W.U.hat,D["hat"])]) if Q else None
        for d in dirs:
            b = depth(B,d); L = {k:(lambda o: np.where(o<b-.01,-1e9,o))(depth(v,d)) for k,v in P.items()}; s = ORDERS[base[(an,i)][d][0]]
            for g in grown:
                o = depth(G[g],d); o = np.where(o<b-.01,-1e9,o); c = [sum(int((far(o,L[x])&((o>L[x]+.02) if j>=k else (L[x]>o+.02))).sum()) for j,x in enumerate(s)) for k in range(4)]; k = int(np.argmin(c))
                if g=="good_arm":          # his shovel is already cut out of the arm: over the tool and the coat, and over or under the hat as it falls
                    q = max(s.index("coat"),s.index("tool"))+1; k = q if q==3 or c[q]<=c[3] else 3
                out[g].setdefault((an,i),{})[d] = 0 if k==0 else ("coat","hat","tool").index(s[k-1])+1
            if Q:
                h = depth(H,d); R = gg.rotm(0,0,-45.*d).T; row = []; back = float(-D["T"][:3,0]@R@gg.CDIR)/float(np.linalg.norm(D["T"][:3,0]))          # how much we see of his back
                for r,t in Q:
                    l = np.linspace(.25,1.,40)[:,None]; o = depth(r+(t-r)*l,d); f = far(o,h); e = arr2(gg,r,R)+arr2(gg,t,R); row.append(e+[int(back>0) if abs(back)>.3 else int((o[f]>h[f]).mean()>=.5) if f.any() else int(((r+t)/2-D["T"][:3,3])@R@gg.CDIR>0)])
                out.setdefault("quills",{}).setdefault((an,i),{})[d] = row
            for g in grown:
                if g in W.PUFFS: R = gg.rotm(0,0,-45.*d).T; out.setdefault(g+" puffs",{}).setdefault((an,i),{})[d] = [arr2(gg,a,R)+arr2(gg,e,R)+[int(n@R@gg.CDIR>0)] for a,e,n in W.PUFFS[g](D)]
    return out
def arr2(gg, p, R): q = p@R*gg.PPU; return [int(round(float(q@gg.RIGHT))),int(round(-float(q@gg.CUP)))]
if __name__=="__main__":
    gg,W = world()
    if sys.argv[1]=="over":
        F = [(an,i,n,(1,) if an=="grabbed" else tuple(range(8))) for an,n,_ in W.MOVES for i in range(n)]; o = over(gg,W,sys.argv[2].split(","),F); at = lambda q,an,i,d: q[(an,i)][1 if an=="grabbed" else d]
        for g in sys.argv[2].split(","):
            e = {"over":["".join(str(at(o[g],an,i,d)) for an,i,_,_ in F) for d in range(8)]}
            for k,s in (("quills","quills" if g=="hedgehog" else ""),("puffs",g+" puffs")):
                if s in o: e[k] = [",".join(str(v) for an,i,_,_ in F for q in at(o[s],an,i,d) for v in q) for d in range(8)]
            json.dump(e,open(os.path.join(gg.TMP,"w_order_%s.json"%g),"w")); print(g,"done",flush=True)
        sys.exit()
    for tool in sys.argv[1].split(","):
        F = [(an,i,n,(1,) if an=="grabbed" else tuple(range(8))) for an,n,_ in W.MOVES for i in range(n)]; o = measure(gg,W,tool,F); at = lambda an,i,d,k: str(o[(an,i)][1 if an=="grabbed" else d][k])
        json.dump({n:["".join(at(an,i,d,k) for an,i,_,_ in F) for d in range(8)] for k,n in enumerate(("order","back"))},open(os.path.join(gg.TMP,"w_order_%s.json"%tool),"w")); print(tool,"done",flush=True)
