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
        if k!="ouch": g.append(lidcap(c,d,.076,s*{"mad":28,"half":14,"shut":6}.get(k,20),{"half":.60,"shut":.95}.get(k,.34),"lid"))
        g+=[ball(.024,"eye",9,7,0,ink=.8).x(on(s*.142,.082,-.004)),ball(.011,"pupil",7,5,0,ink=0).x(on(s*.146,.085,.012))]
        g.append(tube([on(s*.050,-.082,.0),on(s*.060,-.118,.030),on(s*.036,-.150,.050)],[.026,.022,.003],"fang",8,3,.8))
    if k in ("mad","ouch"): g.append(maw(lambda y,z,l:on(y,z,l),.055,lambda t:-.062-.01*t*t,lambda t:-.110+.03*t*t,nt=0,nb=0,L=.02,tw=.01))
    else: g.append(stroke([on(y,-.076-.25*abs(y)+.004*math.sin(y*90),.004) for y in np.linspace(-.05,.05,7)],.007))
    return gsum(g)
FACE_={k:face(k) for k in ("calm","mad","ouch","half","shut")}
def bloom(o):
    g=[rose(.285,"petA","petB",19,4,o).x((0,0,.02)),ball((.15,.15,.11),"sep",14,8,.05,3).x((0,0,.02))]+[leaf(.20,.055,"sep",-.35,.3,.012,[.7,1,.8,.5,.05],8,5,seed=k).x((0,0,.05),(0,12,k*72+20)) for k in range(5)]+[leaf(.13,.07,"petA",-.7,.5,.012,[.45,.9,1,.8,.5,.1],8,6,.12,k).x((.02,s*.10,.05),(0,30,s*80)) for k,s in enumerate((1,-1))]
    return gsum(g)
_bl={}
def BL(o):
    o=round(o*8)/8
    if o not in _bl: _bl[o]=bloom(o)
    return _bl[o]
AZ=(27,68,108,146)
def build(z=.24,xy=(0,0),rot=(0,0,0),sq=1.,hd=(0,0,0),face="calm",bl=1.15,brot=(0,0,0),feet=None,knee=.20):
    w=1/math.sqrt(sq); B=M((xy[0],xy[1],z),rot,(w,w,sq)); H=B@M((.13,0,.05),arr(hd)+arr((0,-13,0))); out=[(head_,H),(FACE_[face],H),(BL(bl),B@M((-.12,0,.075),arr(brot)+arr((0,-9,0)))),(WAIST,B)]
    for j in range(8):
        s=1 if j<4 else -1; k=j%4; a=math.radians(AZ[k])*s; o=arr([math.cos(a),math.sin(a),0]); f=(feet or {}).get((k,s),(0,0,0)); h=xf(B,[(.03+.09*math.cos(a),.10*math.sin(a),-.02)])[0]; g=o*(.42+.03*(k in (0,3)))+arr([xy[0]*.2,0,0])+arr(f); kn=h*.52+g*.48+arr([0,0,knee])+o*.03
        out.append((gsum(cane([h,h*.45+kn*.55+Z(.035),kn,kn*.45+g*.55+o*.035,g],.030,j+3,5,"bcane",2.2,.16,sm_=4)),np.eye(4)))
    G=M(sc=(1.13,1.13,1.13)); return [(g,G@m) for g,m in out]
head_=gsum(head); WAIST=ball((.11,.09,.08),"bcane",12,8,.08)
def FT(**kw):                     # feet: a0..a3 = left legs front to back, b0..b3 = right
    return {(k,s): kw.get(("a" if s>0 else "b")+str(k),(0.,0.,0.)) for k in range(4) for s in (1,-1)}
def fr(x,y,z,m=(0.,0.,0.)): return FT(a0=(x,y,z),b0=(x,-y,z),a1=m,b1=m)
REST = dict(z=.24, xy=(0.,0.), rot=(0.,0.,0.), sq=1., hd=(0.,0.,0.), face="calm", bl=1.15, brot=(0.,0.,0.), feet=FT(), knee=.20)
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def spring(D, dt, loop):          # the rose nods on her back and breathes open when she lands
    a = lag(D,lambda d:d["rot"][1]-260*d["z"]+110*d["xy"][0],dt,3.4,.20,loop); b = lag(D,lambda d:d["rot"][0],dt,3.2,.25,loop); c = lag(D,lambda d:d["z"],dt,3.6,.25,loop)
    for d,x,y,z in zip(D,a,b,c): d["brot"] = (d["brot"][0]-.6*float(np.clip(y,-14,14)),d["brot"][1]-.5*float(np.clip(x,-34,34)),d["brot"][2]); d["bl"] = min(1.75,max(.6,d["bl"]-1.8*float(z)))
    if not loop: ease_out(D,"brot",(0.,0.,0.),3); ease_out(D,"bl",1.15,3)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle":            # breathes, looks about, taps one foreleg
        D = []
        for i,w in enumerate(T): b = breath(w); tap = max(0,math.sin(3*w))*(math.sin(w)<0); D.append(K(z=.24+.014*b, sq=1+.05*b, hd=(4*math.sin(w-.6),2*b,7*math.sin(w-.9)), brot=(3*math.sin(w-.8),3*math.sin(w-1.1),0), bl=1.15+.12*b, feet=FT(a0=(.0,.0,.07*tap)), face=lids(i) or "calm"))
        return D
    if an=="walk":
        D = []
        for w in T: b = abs(math.sin(w)); D.append(K(z=.215+.065*b**.9, sq=.94+.12*b, rot=(5*math.cos(w),4+2*math.cos(2*w),1.5*math.sin(w)), hd=(-4*math.cos(w),-4-3*math.cos(2*w),4*math.cos(w-.4)), brot=(0,-4,0), feet={(k,q):(.10*math.cos(w+(math.pi if (k+(q>0))%2 else 0)),0,.11*max(0,math.sin(w+(math.pi if (k+(q>0))%2 else 0)))) for k in range(4) for q in (1,-1)}))
        return D
    WE = K(z=.19, xy=(-.13,0.), rot=(0,-26,0), sq=.92, hd=(0,8,0), face="mad", bl=.75, feet=fr(-.05,.14,.50), knee=.22)
    if an=="windup":          # one dip, then she rears up and shows the thorns
        D = shots([(0.,K()),(.13,K(z=.20,sq=.90,rot=(0,7,0),hd=(0,6,0),xy=(.02,0.))),(.42,{**WE,"z":.215,"rot":(0,-32,0),"sq":1.05,"feet":fr(-.07,.17,.57)}),(.62,WE),(1.,WE)],n)
        for i,d in enumerate(D):
            j = shiver(i,n,.5,.010); d["xy"] = (d["xy"][0],j); d["face"] = "mad" if i>0 else "calm"
            if i>=5: d["feet"] = {**d["feet"],(0,1):(-.05,.14+2*j,.50+3*j),(0,-1):(-.05,-.14+2*j,.50-3*j)}
        return D
    if an=="attack":
        D = shots([(0.,WE),(.12,K(z=.30,xy=(.03,0.),rot=(0,-4,0),sq=1.16,bl=.9,feet=fr(.14,.02,.48,(.02,0,.05)))),(.30,K(z=.365,xy=(.17,0.),rot=(0,12,0),sq=1.12,feet=fr(.26,-.12,.32,(.06,0,.10)))),(.50,K(z=.205,xy=(.26,0.),rot=(0,20,0),sq=.84,bl=1.6,feet=fr(.30,-.14,.02))),(.66,K(z=.245,xy=(.19,0.),rot=(0,9,0),sq=1.05,bl=1.3,feet=fr(.20,-.08,.03))),(.84,K(z=.23,xy=(.05,0.),rot=(0,2,0),sq=.96,feet=fr(.05,-.01,0.))),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "mad" if i<8 else "calm"
        return D
    return [K(z=.27+.012*math.cos(w), xy=(-.09-.02*math.cos(w),0.), rot=(12+5*math.sin(w),-24-4*math.cos(w),8), sq=.88+.03*math.sin(w), hd=(-10-5*math.sin(w),-10,-8), face="ouch", bl=1.6, brot=(6*math.cos(w),-18-7*math.sin(w),0), feet=FT(a0=(.02,.06,.26+.04*math.sin(w)),b0=(.05,-.04,.16-.04*math.sin(w)),a1=(0,.04,.10+.03*math.cos(w))), knee=.24) for w in T]
_p = animator(build,frames,spring=spring,dts={"walk":1/24,"windup":.04,"attack":.022}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,24),("windup",10,25),("attack",10,45),("hurt",4,20)]; a = args()
    render_char("briarling", pose, A, 380,330,220,.36, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
