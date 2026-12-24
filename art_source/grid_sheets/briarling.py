"""Briarling: a small spider grown from rose briar, with a wilting rose on its back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
setup(16); bank_w2()
mat("bcane","#a8736a","#7a4e52",var=.6,ns=6,stripe=(7,.2,"#5f3d44"),hatch=.35); mat("bhead","#c08472","#8d5a55",var=.6,ns=5,stripe=(9,.16,"#74474a")); mat("petA","#c4627a","#86384f",var=.6,ns=4); mat("petB","#d98a92","#a04c62",var=.6,ns=4); mat("sep","#83954f","#566a38",var=.6)
mat("eye","#f2e27a","#e0b84e",hatch=0,edge=.35,flatlit=.6); mat("lid","#94525c","#6d3c48"); flat("pupil","#1a1115"); mat("mouth","#41182a",hatch=0,edge=0); mat("fang","#f0e4bd","#cdb989",hatch=0,flatlit=.4)
R=.170
def on(y,z,l=0.): return arr([math.sqrt(max(R*R-y*y-(z*1.06)**2,.0004))+l,y,z])
head=[ball((R,R*1.06,R*.95),"bhead",20,14,.05,2)]+[tube([(R*.98*math.cos(a)*math.cos(b0+.5*math.sin(a+b0)),R*1.05*math.sin(a),R*.97*math.cos(a)*math.sin(b0+.5*math.sin(a+b0))) for a in np.linspace(-1.35,1.35,9)],.022,"bcane",7,3,.8) for b0 in (1.7,2.5,3.4)]
for y,z,x in ((.08,.13,.02),(-.09,.12,.02),(.0,.16,-.05),(.14,.05,-.06),(-.14,.05,-.06)): d=arr([x,y,z]); d/=np.linalg.norm(d); head.append(tube([d*R*.9,d*R*1.45],[.026,.002],"thorn",6,1,.8))
def face(k):
    g=[]
    for s in (1,-1):
        c=on(s*.080,.030,-.030); d=(1,s*.35,.22); g+=[eyeball(c,d,.076,.26 if k!="ouch" else .13)]
        if k!="ouch": g.append(lidcap(c,d,.076,s*(28 if k=="mad" else 20),.34,"lid"))
        g+=[ball(.024,"eye",9,7,0,ink=.8).x(on(s*.142,.082,-.004)),ball(.011,"pupil",7,5,0,ink=0).x(on(s*.146,.085,.012))]
        g.append(tube([on(s*.050,-.082,.0),on(s*.060,-.118,.030),on(s*.036,-.150,.050)],[.026,.022,.003],"fang",8,3,.8))
    if k!="calm": g.append(maw(lambda y,z,l:on(y,z,l),.055,lambda t:-.062-.01*t*t,lambda t:-.110+.03*t*t,nt=0,nb=0,L=.02,tw=.01))
    else: g.append(stroke([on(y,-.076-.25*abs(y)+.004*math.sin(y*90),.004) for y in np.linspace(-.05,.05,7)],.007))
    return gsum(g)
FACE_={k:face(k) for k in ("calm","mad","ouch")}
def bloom(o):
    g=[rose(.285,"petA","petB",19,4,o).x((0,0,.02)),ball((.15,.15,.11),"sep",14,8,.05,3).x((0,0,.02))]+[leaf(.20,.055,"sep",-.35,.3,.012,[.7,1,.8,.5,.05],8,5,seed=k).x((0,0,.05),(0,12,k*72+20)) for k in range(5)]+[leaf(.13,.07,"petA",-.7,.5,.012,[.45,.9,1,.8,.5,.1],8,6,.12,k).x((.02,s*.10,.05),(0,30,s*80)) for k,s in enumerate((1,-1))]
    return gsum(g)
BL={o:bloom(o) for o in (.7,1.15,1.6)}
AZ=(27,68,108,146)
def build(z=.24,xy=(0,0),rot=(0,0,0),sq=1.,hd=(0,0,0),face="calm",bl=1.15,brot=(0,0,0),feet=None,knee=.20):
    w=1/math.sqrt(sq); B=M((xy[0],xy[1],z),rot,(w,w,sq)); H=B@M((.13,0,.05),arr(hd)+arr((0,-13,0))); out=[(head_,H),(FACE_[face],H),(BL[bl],B@M((-.12,0,.075),arr(brot)+arr((0,-9,0)))),(WAIST,B)]
    for j in range(8):
        s=1 if j<4 else -1; k=j%4; a=math.radians(AZ[k])*s; o=arr([math.cos(a),math.sin(a),0]); f=(feet or {}).get((k,s),(0,0,0)); h=xf(B,[(.03+.09*math.cos(a),.10*math.sin(a),-.02)])[0]; g=o*(.42+.03*(k in (0,3)))+arr([xy[0]*.2,0,0])+arr(f); kn=h*.52+g*.48+arr([0,0,knee])+o*.03
        out.append((gsum(cane([h,h*.45+kn*.55+Z(.035),kn,kn*.45+g*.55+o*.035,g],.030,j+3,5,"bcane",2.2,.16,sm_=4)),np.eye(4)))
    G=M(sc=(1.13,1.13,1.13)); return [(g,G@m) for g,m in out]
head_=gsum(head); WAIST=ball((.11,.09,.08),"bcane",12,8,.08)
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w)
    if an=="idle": return build(z=.24+.014*s,sq=1+.05*s,hd=(4*c,2*s,5*c),brot=(3*c,5*s,0))
    if an=="walk":
        ft={}
        for k in range(4):
            for q in (1,-1): p=w+(math.pi if (k+(q>0))%2 else 0); ft[(k,q)]=(.10*math.cos(p),0,.11*max(0,math.sin(p)))
        b=abs(s); return build(z=.22+.06*b,sq=.94+.12*b,rot=(5*c,4,0),hd=(-4*c,-4,4*c),brot=(6*c,-8+12*math.cos(2*w+1),0),feet=ft)
    fr=lambda x,y,z:{(0,1):(x,y,z),(0,-1):(x,-y,z)}
    if an=="windup": k=(.5,.9,1.)[i]; return build(z=.22-.03*k,xy=(-.13*k,(0,0,.012)[i]),rot=(0,-26*k,0),sq=1-.08*k,hd=(0,8*k,0),face="mad",bl=.7 if i else 1.15,feet=fr(-.05,.14*k,.50*k),knee=.22)
    if an=="attack": return [build(z=.36,xy=(.16,0),rot=(0,12,0),sq=1.12,face="mad",bl=1.15,brot=(0,-14,0),feet={**fr(.26,-.12,.34),(1,1):(.06,0,.10),(1,-1):(.06,0,.10)}),build(z=.22,xy=(.26,0),rot=(0,20,0),sq=.88,face="mad",bl=1.6,brot=(0,16,0),feet=fr(.30,-.14,.02)),build(z=.22,xy=(.12,0),rot=(0,8,0),sq=.95,face="mad",bl=1.15,feet=fr(.14,-.05,0))][i]
    return build(z=.27,xy=(-.09,0),rot=(12,-24,8),sq=.88,hd=(-10,-10,-8),face="ouch",bl=1.6,brot=(0,-18,0),feet={(0,1):(.02,.06,.26),(0,-1):(.05,-.04,.16),(1,1):(0,.04,.10)},knee=.24)
if __name__=="__main__":
    A=[("idle",4,6),("walk",6,13),("windup",3,8),("attack",3,14),("hurt",1,8)]; a=args()
    render_char("briarling",pose,A,300,250,170,.36,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
