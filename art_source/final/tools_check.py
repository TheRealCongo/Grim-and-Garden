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
def figure(coat, hat, tool, back, row, k, od, grown=()):
    an,i,dirs = T[row]; d = dirs[k]; L = {"coat":"wear_"+coat,"hat":"wear_"+hat,"tool":"wear_"+tool}; o,b = od[(an,i)][d]; seq = list(O.ORDERS[o]); seq.insert(b-1,"back") if back else None
    im = sheet("undertaker_bare",an,i,d)
    for s in seq: q = (fresh(back,row,k) if back in names else sheet("wear_"+back,an,i,d)) if s=="back" else fresh(tool,row,k) if s=="tool" and tool in names else sheet(L[s],an,i,d); im.alpha_composite(q)
    for g in grown: im.alpha_composite(sheet("grow_"+g,an,i,d))
    return im
if __name__=="__main__":
    fits = [f.split(":") for f in sys.argv[2].split(",")]; z = float(sys.argv[3]) if len(sys.argv)>3 else 1.; rows = []; X0,X1,Y0,Y1 = 50,WD-50,120,HT-70; od = {}
    for coat,hat,tool,back,*grown in fits:
        if tool not in od: od[tool] = O.measure(gg,W,tool,[(an,i,N[an],dirs) for an,i,dirs in T])
        for r,(an,i,dirs) in enumerate(T):
            R = Image.new("RGB",((X1-X0)*len(dirs),Y1-Y0),"#6b4a35")
            for k in range(len(dirs)): f = figure(coat,hat,tool,back,r,k,od[tool],grown); c = f.crop((X0,Y0,X1,Y1)); R.paste(c,((X1-X0)*k,0),c)
            rows.append(R.resize((int(R.width*z),int(R.height*z)),Image.LANCZOS))
    S = Image.new("RGB",(max(r.width for r in rows),sum(r.height for r in rows))); y = 0
    for r in rows: S.paste(r,(0,y)); y += r.height
    S.save(sys.argv[1])
    if "tank_alone" in names and "wheezer" in names:
        for r,(an,i,dirs) in enumerate(T):
            for k,d in enumerate(dirs):
                a = np.asarray(fresh("tank_alone",r,k))[...,3]>60; b = np.asarray(fresh("wheezer",r,k))[...,3]>200; n = int((a&~b).sum())
                if n: ys,xs = np.where(a&~b); print("tank shows: %s %d dir %d: %d px round %d,%d"%(an,i,d,n,xs.mean()-WD/2,ys.mean()-AY))
