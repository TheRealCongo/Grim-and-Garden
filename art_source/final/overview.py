"""Checks sprites.json against the PNGs and draws overview.png."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image; import types; from unittest.mock import MagicMock          # runs without Blender: python overview.py
if "bpy" not in sys.modules: sys.modules["bpy"]=MagicMock(); _m_=types.ModuleType("mathutils"); _m_.Matrix=MagicMock(); sys.modules["mathutils"]=_m_
from gg import *
D=json.load(open(os.path.join(ART,"sprites.json"))); HERE=os.path.dirname(os.path.abspath(__file__)); W=1920; bad=0
readpng=lambda p: np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)/255
def shrink(a,k):
    h,w=a.shape[0]//k*k,a.shape[1]//k*k; a=a[:h,:w].copy(); a[...,:3]*=a[...,3:]; a=a.reshape(h//k,k,w//k,k,4).mean((1,3)); a[...,:3]/=np.maximum(a[...,3:],1e-6); return a
def edge(a): return max(a[0,:,3].max(),a[-1,:,3].max(),a[:,0,3].max(),a[:,-1,3].max())
rows=[]                                   # shelves of pictures
def page(f): return np.asarray(Image.open(os.path.join(ART,f)).convert("RGBA"))          # bytes: the Count's 18 pages as numbers with decimals would take 4.5 GB
def dressed(coat,hat,shovel,col=4,d=1):          # the undertaker put together the way the game does it
    C=D["characters"]; b=C["undertaker_bare"]; o=Image.new("RGBA",tuple(b["frame"])); N=dict(b="undertaker_bare",c="wear_"+coat,h="wear_"+hat,s="wear_"+shovel)
    for q in {"0":"bchs","1":"bcsh","2":"bhsc","3":"bsch"}[b["order"][d][col]]:
        e=C[N[q]]; p,x,y,w,h,ox,oy=e["rects"][d*e["columns"]+col]; i=Image.new("RGBA",o.size); i.paste(Image.open(os.path.join(ART,e["pages"][p])).convert("RGBA").crop((x,y,x+w,y+h)),(ox,oy)); o.alpha_composite(i)
    return np.asarray(o.crop(o.getbbox())).astype(np.float32)/255
def shelf(pics,gap=14):
    row=[]; x=gap
    for p in pics:
        if x+p.shape[1]+gap>W: rows.append(row); row=[]; x=gap
        row.append((x,p)); x+=p.shape[1]+gap
    if row: rows.append(row)
pics=[]
for n,c in D["characters"].items():
    N=c["columns"]; fw,fh=c["frame"]; pg=[page(f) for f in c["pages"]]; tot=max(v["start"]+v["count"] for v in c["anims"].values()); ok=tot==N and len(c["rects"])==8*N and all(a.shape[0]%4==a.shape[1]%4==0 and max(a.shape[:2])<=4096 for a in pg)
    def piece(d,k): p,x,y,w,h,ox,oy=c["rects"][d*N+k]; return pg[p][y:y+h,x:x+w].astype(np.float32)/255
    empty=[(d,k) for d in range(8) for k in range(tot) if piece(d,k)[...,3].max()<.5]
    print("CHAR",n,"frame",c["frame"],"pages",[a.shape[1::-1] for a in pg],"frames",tot,"ok" if ok else "BAD","empty",len(empty),{k:"%d@%d"%(v["count"],v["fps"]) for k,v in c["anims"].items()}); bad+=(not ok)+(0 if n.startswith("wear_") else len(empty))
    if n.startswith(("wear_","undertaker_bare")): continue          # shown on him, below
    an=[k for k in c["anims"] if k not in("idle","walk","hurt","dazed","lie")]; rest="idle" if "idle" in c["anims"] else "fly" if "fly" in c["anims"] else list(c["anims"])[0]
    for d,k in dict.fromkeys([(1,rest),(0,"walk" if "walk" in c["anims"] else rest),(1,an[-1] if an else rest)]): v=c["anims"][k]; pics.append(shrink(piece(d,v["start"]+v["count"]//2),2*c.get("sharp",1)))
OUTFITS=[("coat","hat","shovel"),("coat","gerald_bowler","shovel"),("coat","turnip_top","soup_ladle"),("shroud","halo","shovel"),("patchwork","nightcap","plain_truth"),("coat","duke_crown","gilded_spade"),("coat","widow_veil","parasol"),("dress_uniform","iron_cap","dinner_fork"),("pumpkin_husk","count_topper","rib_shovel"),("merchant","nest","shovel"),("coat","bee_bonnet","shovel"),("skeleton_suit","hat","rib_shovel")]
if all("wear_"+w in D["characters"] for o in OUTFITS for w in o): pics+=[shrink(dressed(*o),2) for o in OUTFITS]
else: print("wardrobe not complete")
shelf(pics); pics=[]
for n,c in D["props"].items():
    a=readpng(os.path.join(ART,c["file"]))
    if [a.shape[1],a.shape[0]]!=list(c["size"]): print("PROP BAD SIZE",n,c["size"],a.shape); bad+=1
    if edge(a)>.5 and not n.startswith(("floor","pool","wall")): print("prop touches edge",n,round(float(edge(a)),2))
    pics.append((c["size"][1],n,shrink(a,2)))
pics.sort(key=lambda q:-q[0]); seen=set(); shelf([p for _,n,p in pics if not n.startswith("headstone")]); pics=[]
for n,c in D["textures"].items():
    a=readpng(os.path.join(ART,c["file"])); print("TEX",n,a.shape[1],a.shape[0]); s=np.abs(a[:,0,:3]-a[:,-1,:3]).mean(),np.abs(a[0,:,:3]-a[-1,:,:3]).mean(),np.abs(a[:,1:,:3]-a[:,:-1,:3]).mean(); print("   left/right seam %.3f  top/bottom %.3f  usual step %.3f"%s); pics.append(shrink(a,3))
shelf(pics); H=sum(max(p.shape[0] for _,p in r)+12 for r in rows)+12; im=np.ones((H,W,4)); im[...,:3]=hx("#6b4a34") if "hx" in globals() else (.42,.29,.20); y=12
for r in rows:
    h=max(p.shape[0] for _,p in r)
    for x,p in r: Y=y+h-p.shape[0]; t=im[Y:Y+p.shape[0],x:x+p.shape[1]]; t[...,:3]+=(p[...,:3]-t[...,:3])*p[...,3:]
    y+=h+12
writepng(os.path.join(os.path.dirname(HERE),"overview.png"),im); files={f for g in D.values() for c in g.values() for f in c.get("pages",[c.get("file")])}; print("entries",{k:len(v) for k,v in D.items()},"problems",bad,"png without entry",sorted(f for f in os.listdir(ART) if f.endswith(".png") and f not in files),"overview",W,H)
