"""Looks at the shed's tools on him (no Blender). After  wardrobe.py rake,...,wheezer,tank_alone test [(move,frame,(directions)),...]:
    python tools_check.py <out.png> <coat:hat:tool:back[:growth...],...> [scale]     one block per outfit, one row per tested frame; prints where the old spray tank still shows.
    With a list of (move,frame,(directions)) as fourth argument it looks at the packed sheets instead."""
import sys, os, json
import numpy as np
from PIL import Image
import wardrobe_order as O
gg,W = O.world(); names,T = ([],eval(sys.argv[4])) if len(sys.argv)>4 else json.load(open(os.path.join(gg.TMP,"w_test.json"))); C = json.load(open(os.path.join(gg.ART,"sprites.json")))["characters"]; _p = {}
WD,HT,AY = W.W_,W.H_,W.AY; N = {a:n for a,n,_ in W.MOVES}
def sheet(e, an, i, d):
    c = C[e]; p,x,y,w,h,ox,oy = c["rects"][d*c["columns"]+c["anims"][an]["start"]+i]; f = c["pages"][p]
    if f not in _p: _p[f] = Image.open(os.path.join(gg.ART,f)).convert("RGBA")
    o = Image.new("RGBA",(WD,HT)); o.paste(_p[f].crop((x,y,x+w,y+h)),(WD//2-c["anchor"][0]+ox,AY-c["anchor"][1]+oy)); return o
def fresh(nm, row, k): return Image.open(os.path.join(gg.TMP,"w_%s_%d.png"%(nm,row))).convert("RGBA").crop((k*WD,0,(k+1)*WD,HT))
LINE = ["hedgehog","boiling","volunteers","undertow","unmade_bed","snapdragons","puncture","good_arm","lullaby","nightshade"]          # which lies over which on the same layer
BACK = LINE[:3]
def quill(im, e):
    """one long quill, laid from its root to its tip as the game is to do it: the picture stands upright, its anchor is the root"""
    r = json.load(open(os.path.join(gg.ART,"sprites.json")))["props"]["quill"]; q = _p.setdefault("quill",Image.open(os.path.join(gg.ART,r["file"])).convert("RGBA")); x0,y0,x1,y1 = e; L = max(6.,float(np.hypot(x1-x0,y1-y0)))
    c,n,s = (x1-x0)/L,(y1-y0)/L,L/(W.HQ*gg.PPU); I = np.linalg.inv(np.array([[-n,-s*c],[c,-s*n]])); o = np.array(r["anchor"])-I@np.array([WD/2+x0,AY+y0]); im.alpha_composite(q.transform(im.size,Image.AFFINE,(I[0,0],I[0,1],o[0],I[1,0],I[1,1],o[1]),Image.BICUBIC))
SIZE = dict(boiling=(1.,.78),puncture=(.68,)); PHASE = float(os.environ.get("PHASE",".55"))
def puffs(im, e, size, q=PHASE, n=3):
    """steam as the game is to lay it: n puffs one behind the other from the start to the end, q = 0..1 once round; small where they come out, large at the top, gone at the end"""
    r = json.load(open(os.path.join(gg.ART,"sprites.json")))["props"]["puffs"]; p = _p.setdefault("puffs",Image.open(os.path.join(gg.ART,r["file"])).convert("RGBA")); w = r["size"][0]//r["cells"]; h = r["size"][1]; x0,y0,x1,y1 = e
    for k in sorted(range(n),key=lambda k:-(((k+q)/n)%1)):
        u = ((k+q)/n)%1; s = size*float(np.interp(u,[0,.12,.55,.85,1.],[.15,.42,.95,1.,.10])); c = p.crop((k%3*w,0,k%3*w+w,h)).resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS); im.alpha_composite(c,(max(0,round(WD/2+lerp_(x0,x1,1-(1-u)**1.6)+4*np.sin(u*9)-c.width/2)),max(0,round(AY+lerp_(y0,y1,u**1.25)-c.height/2))))
lerp_ = lambda a,b,t: a+(b-a)*t
def figure(coat, hat, tool, back, row, k, od, grown=(), over=None, many=8):
    an,i,dirs = T[row]; d = dirs[k]; L = {"coat":"wear_"+coat,"hat":"wear_"+hat,"tool":"wear_"+tool}; o,b = od[(an,i)][d]; seq = ["bare"]+list(O.ORDERS[o]); seq.insert(b,"back") if back else None
    for g in sorted((g for g in grown if g in LINE),key=LINE.index,reverse=True):          # laid straight over "its" layer, and never under the thing on his back
        j = seq.index(("bare","coat","hat","tool")[over[g][(an,i)][d]]); seq.insert((max(j,seq.index("back")) if back and g in BACK else j)+1,g)
    im = Image.new("RGBA",(WD,HT)); Q = over["quills"][(an,i)][d][:many] if "hedgehog" in grown else []
    for e in Q: e[4] or quill(im,e[:4])
    V = [(e,z) for g in grown if g in SIZE for e,z in zip(over[g+" puffs"][(an,i)][d],SIZE[g])]
    for e,z in V: e[4] or puffs(im,e[:4],z)
    for s in seq: im.alpha_composite(sheet("undertaker_bare",an,i,d) if s=="bare" else fresh(back if s=="back" else tool if s=="tool" else s,row,k) if (back if s=="back" else tool if s=="tool" else s) in names else sheet("wear_"+back if s=="back" else "grow_"+s if s in LINE else L[s],an,i,d))
    for g in grown:
        if g not in LINE: im.alpha_composite(fresh(g,row,k) if g in names else sheet("grow_"+g,an,i,d))
    for e in Q: e[4] and quill(im,e[:4])
    for e,z in V: e[4] and puffs(im,e[:4],z)
    return im
if __name__=="__main__":
    fits = [f.split(":") for f in sys.argv[2].split(",")]; z = float(sys.argv[3]) if len(sys.argv)>3 else 1.; rows = []; X0,X1,Y0,Y1 = 50,WD-50,120,HT-70; od = {}; fr = [(an,i,N[an],dirs) for an,i,dirs in T]; new = sorted({g for f in fits for g in f[4:] if g in LINE}); over = O.over(gg,W,new,fr) if new else None
    for coat,hat,tool,back,*grown in fits:
        if tool not in od: od[tool] = O.measure(gg,W,tool,fr)
        for r,(an,i,dirs) in enumerate(T):
            R = Image.new("RGB",((X1-X0)*len(dirs),Y1-Y0),"#6b4a35")
            for k in range(len(dirs)): f = figure(coat,hat,tool,back,r,k,od[tool],grown,over); c = f.crop((X0,Y0,X1,Y1)); R.paste(c,((X1-X0)*k,0),c)
            rows.append(R.resize((int(R.width*z),int(R.height*z)),Image.LANCZOS))
    S = Image.new("RGB",(max(r.width for r in rows),sum(r.height for r in rows))); y = 0
    for r in rows: S.paste(r,(0,y)); y += r.height
    S.save(sys.argv[1])
    if "tank_alone" in names and "wheezer" in names:
        for r,(an,i,dirs) in enumerate(T):
            for k,d in enumerate(dirs):
                a = np.asarray(fresh("tank_alone",r,k))[...,3]>60; b = np.asarray(fresh("wheezer",r,k))[...,3]>200; n = int((a&~b).sum())
                if n: ys,xs = np.where(a&~b); print("tank shows: %s %d dir %d: %d px round %d,%d"%(an,i,d,n,xs.mean()-WD/2,ys.mean()-AY))
