"""Checks sprites.json against the PNGs and draws overview.png."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
D=json.load(open(os.path.join(ART,"sprites.json"))); HERE=os.path.dirname(os.path.abspath(__file__)); W=1920; bad=0
def shrink(a,k):
    h,w=a.shape[0]//k*k,a.shape[1]//k*k; a=a[:h,:w].copy(); a[...,:3]*=a[...,3:]; a=a.reshape(h//k,k,w//k,k,4).mean((1,3)); a[...,:3]/=np.maximum(a[...,3:],1e-6); return a
def edge(a): return max(a[0,:,3].max(),a[-1,:,3].max(),a[:,0,3].max(),a[:,-1,3].max())
rows=[]                                   # shelves of pictures
def shelf(pics,gap=14):
    row=[]; x=gap
    for p in pics:
        if x+p.shape[1]+gap>W: rows.append(row); row=[]; x=gap
        row.append((x,p)); x+=p.shape[1]+gap
    if row: rows.append(row)
pics=[]
for n,c in D["characters"].items():
    a=readpng(os.path.join(ART,c["file"])); fw,fh=c["frame"]; tot=max(v["start"]+v["count"] for v in c["anims"].values()); ok=a.shape[0]==fh*8 and a.shape[1]>=fw*tot and max(a.shape[:2])<=8192
    empty=[(d,k) for d in range(8) for k in range(tot) if a[d*fh:(d+1)*fh,k*fw:(k+1)*fw,3].max()<.5]; cut=sum(edge(a[d*fh:(d+1)*fh,k*fw:(k+1)*fw])>.5 for d in range(8) for k in range(tot))
    print("CHAR",n,c["frame"],a.shape[1],a.shape[0],"frames",tot,"ok" if ok else "BAD SIZE","empty",len(empty),"touching edge",cut,{k:v["count"] for k,v in c["anims"].items()}); bad+=(not ok)+len(empty)
    an=[k for k in c["anims"] if k not in("idle","walk","hurt","dazed","lie")]
    rest="idle" if "idle" in c["anims"] else "fly"
    for d,k in [(1,rest),(0,"walk" if "walk" in c["anims"] else rest),(1,an[-1] if an else rest)]: v=c["anims"][k]; i=v["start"]+v["count"]//2; f=a[d*fh:(d+1)*fh,i*fw:(i+1)*fw]; pics.append(shrink(f,2))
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
writepng(os.path.join(HERE,"overview.png"),im); files={c["file"] for g in D.values() for c in g.values()}; print("entries",{k:len(v) for k,v in D.items()},"problems",bad,"png without entry",sorted(f for f in os.listdir(ART) if f.endswith(".png") and f not in files),"overview",W,H)
