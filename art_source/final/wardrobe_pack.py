"""Packs a wardrobe layer (python wardrobe_pack.py <entry>, e.g. wear_halo) without Blender. The entry keeps the undertaker's frame and anchor;
rects may reach outside that frame. "order" (python wardrobe_pack.py order, stored with undertaker_bare): 8 rows of one digit per column, the order that covers the least wrongly:
0 bare, coat, hat, shovel | 1 bare, coat, shovel, hat | 2 bare, hat, shovel, coat | 3 bare, shovel, coat, hat."""
import sys, os, json, types
from unittest.mock import MagicMock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FRAME, ANCHOR = [340,365], [170,269]          # as in the undertaker's own entry
def small(f):
    """the same picture in a smaller file: clear pixels all alike (Godot itself puts the edge colour under them on import, fix_alpha_border), rows filtered"""
    import numpy as np; from PIL import Image
    a = np.array(Image.open(f)); a[a[...,3]==0] = 0; Image.fromarray(a).save(f+".tmp","PNG",compress_level=9); os.replace(f+".tmp",f)
def order():
    class _NS: pass
    b = MagicMock(); b.types.NodeSocket = _NS; sys.modules["bpy"] = b; m = types.ModuleType("mathutils"); m.Matrix = MagicMock(); sys.modules["mathutils"] = m
    import gg, numpy as np
    def mk(n,*a,**k): gg._m[n] = MagicMock(); return gg._m[n]
    gg.mat = gg.gauze = gg.flat = mk
    import wardrobe as W
    Q = 5.; N = 150          # cells of 5 px
    def cloud(parts):
        P = []
        for g,m in parts: v = gg.xf(m,g.v); a,b,c = (v[g.f[:,i]] for i in range(3)); P += [v,(a+b)/2,(b+c)/2,(a+c)/2,(a+b+c)/3]
        return np.vstack(P)
    def depth(P,d):
        p = P@gg.rotm(0,0,-45.*d).T; x = ((p@gg.RIGHT)*gg.PPU/Q+N/2).astype(int); y = (-(p@gg.CUP)*gg.PPU/Q+N*.65).astype(int); z = p@gg.CDIR; k = (x>=0)&(x<N)&(y>=0)&(y<N)
        o = np.full(N*N,-1e9); np.maximum.at(o,y[k]*N+x[k],z[k]); return o
    out = {}
    for an,n,_ in W.MOVES:
        out[an] = []
        for i in range(n):
            D = W.split(an,i,n); H = cloud([(W.U.hat,D["hat"])]); S = cloud([(W.U.SHOVEL,D["shovel"])]); C = cloud(W.c_coat(D)); B = cloud(W.bare(D)+W.slimcoat(D)); r = []
            for d in range(8):
                h,s,c,b = (depth(p,d) for p in (H,S,C,B)); s,h,c = (np.where(o<b-.01,-1e9,o) for o in (s,h,c)); w = lambda up,lo: int(((up>-1e8)&(lo>up+.02)).sum())          # cells in which the lower layer should have been in front
                r.append(int(np.argmin([w(h,c)+w(s,c)+w(s,h), w(s,c)+w(h,c)+w(h,s), w(s,h)+w(c,h)+w(c,s), w(c,s)+w(h,s)+w(h,c)])))
            out[an].append([r[1]]*8 if an=='grabbed' else r)
    return out
if __name__=="__main__":
    T = os.environ.get("TMP_FINAL")
    if sys.argv[1]=="order":
        o = order(); import gg; json.dump(o,open(os.path.join(gg.TMP,"w_order.json"),"w")); from collections import Counter; print({a:dict(Counter(x for r in v for x in r)) for a,v in o.items()})
    else:
        import runpy
        sys.argv = ["packer.py",sys.argv[1]]; import builtins
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"packer.py"),encoding="utf-8").read().replace("gg.manifest = man;","gg.manifest = lambda k,n,e: man(k,n,fit(n,e));")
        def fit(n, e):
            ax,ay = e["anchor"]; e["rects"] = [[p,x,y,w,h,ox-ax+ANCHOR[0],oy-ay+ANCHOR[1]] for p,x,y,w,h,ox,oy in e["rects"]]; e["frame"],e["anchor"] = FRAME,ANCHOR
            if n=="undertaker_bare": import gg; o = json.load(open(os.path.join(gg.TMP,"w_order.json"))); e["order"] = ["".join(str(f[d]) for a in e["anims"] for f in o[a]) for d in range(8)]
            import gg; q = os.path.join(gg.TMP,"w_order_%s.json"%{"wear_wheezer":"shovel"}.get(n,n[5:])); o = json.load(open(q)) if os.path.exists(q) else {}          # tools of the shed, see wardrobe_order.py
            if n=="wear_wheezer": o.pop("order")
            e.update(o); return e
        exec(compile(src,"packer.py","exec"),{"__name__":"__main__","__file__":os.path.join(os.path.dirname(os.path.abspath(__file__)),"packer.py"),"fit":fit})
        if sys.argv[1].startswith("grow_"):
            import gg; [small(os.path.join(gg.ART,f)) for f in json.load(open(os.path.join(gg.ART,"sprites.json")))["characters"][sys.argv[1]]["pages"]]
