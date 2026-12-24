"""old look beside new look, same scene -> art_source/storybook_test.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
OLD=os.path.join(os.path.dirname(SRC),"first_look"); BASE=os.path.dirname(TMP); W,H=952,1130      # OLD = saved copy of the first art
def scene(A,char):
    J=json.load(open(os.path.join(A,"sprites.json"))); im=np.ones((H,W,4)); l=readpng(os.path.join(A,"ground_litter.png")); g=readpng(os.path.join(A,"ground_garden.png")); l=np.tile(l,(3,2,1))[:H,:W]; g=np.tile(g,(3,2,1))[:H,:W]
    Y,X=np.mgrid[0:H,0:W]; k=np.clip((Y-(620+38*np.sin(X/95.)+18*np.sin(X/31.+1)))/16+.5,0,1)[...,None]; im[...,:3]=l[...,:3]*(1-k)+g[...,:3]*k
    def put(a,ax,ay,x,y): h,w=a.shape[:2]; x0,y0=int(x-ax),int(y-ay); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h); q=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; t=im[Y0:Y1,X0:X1]; t[...,:3]+=(q[...,:3]-t[...,:3])*q[...,3:]
    for n,x,y in (("tree_litter0",150,360),("tree_fungal0",415,372),("tree_roots0",690,385),("tree_grave0",850,560),("lamp",90,620)): p=J["props"][n]; put(readpng(os.path.join(A,p["file"])),*p["anchor"],x,y)
    for f,x,y in (("duke",650,1000),("under_idle",130,935),("under_walk",330,935),("turnip",450,680)): a,ax,ay=char(f); put(a,ax,ay,x,y)
    return im
def old(f):
    n,an,i,d={"duke":("duke","idle",0,1),"under_idle":("undertaker","idle",0,1),"under_walk":("undertaker","walk",2,0),"turnip":("turnip","idle",0,1)}[f]; c=json.load(open(os.path.join(OLD,"sprites.json")))["characters"][n]; a=readpng(os.path.join(OLD,c["file"])); w,h=c["frame"]; k=c["anims"][an]["start"]+i; return a[d*h:(d+1)*h,k*w:(k+1)*w],*c["anchor"]
def new(f):
    global ROWS
    n,w,h,ay,b,col={"duke":("duke",480,DK[0],DK[1],.88,0),"under_idle":("undertaker",340,440,330,.27,0),"under_walk":("undertaker",340,440,330,.27,1),"turnip":("turnip",380,330,235,.38,0)}[f]; a=readpng(os.path.join(ROWS,n+"_row%d.png"%col))[:,(w*1 if f=="under_walk" else 0):][:,:w]; return over(a,blob(h,w,w/2,ay,b)),w/2,ay
FNT={"M":"10001 11011 10101 10101 10001 10001 10001","I":"11111 00100 00100 00100 00100 00100 11111","O":"01110 10001 10001 10001 10001 10001 01110","L":"10000 10000 10000 10000 10000 10000 11111","D":"11110 10001 10001 10001 10001 10001 11110","N":"10001 11001 10101 10101 10011 10001 10001","E":"11111 10000 10000 11110 10000 10000 11111","W":"10001 10001 10001 10101 10101 11011 10001"}
def label(im,s):
    for i,ch in enumerate(s):
        b=np.array([[int(q) for q in r] for r in FNT[ch].split()]); b=np.repeat(np.repeat(b,6,0),6,1); y,x=22,24+i*38
        for dy,dx,c in ((3,3,(.06,.04,.06)),(0,0,(.95,.91,.82))): t=im[y+dy:y+dy+b.shape[0],x+dx:x+dx+b.shape[1]]; t[b>0,:3]=c
    return im
sep=np.ones((H,16,4))*arr([.08,.06,.08,1]); a=label(scene(OLD,old),"OLD"); ROWS,DK=TMP,(600,460); b=label(scene(ART,new),"MIDDLE"); ROWS,DK=os.path.join(BASE,"story"),(640,500); c=label(scene(os.path.join(BASE,"story_art"),new),"NEW")
out=np.concatenate([a,sep,b,sep,c],1); writepng(os.path.join(os.path.dirname(SRC),"storybook_test2.png"),out); writepng(os.path.join(TMP,"middle.png"),b); print("TESTPIC",out.shape)
