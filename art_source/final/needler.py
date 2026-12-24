"""Needler: a sulking velvet pincushion on long pins that spits its thorns."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
setup(16); bank_w2()
mat("velv","#6fa39a","#43716f",var=.55,ns=4.5,hatch=.35); mat("velv2","#86b3a6","#578882",var=.5); mat("cord","#d9b56a","#9c7440",var=.5,rings=(30,.3,"#7f5a36")); mat("pin","#4c4350","#332c38",gloss=.4,hatch=0); mat("needle","#eddcb4","#b99f78",var=.4,hatch=.1); mat("needleT","#b0566a","#7a3448",hatch=0)
mat("bead","#c65a50","#8a3540",gloss=.55,hatch=0); mat("bead2","#e0b04e","#a87434",gloss=.55,hatch=0); mat("eye","#f2e9c4","#dcc48c",hatch=0,edge=.35,flatlit=.6); mat("lid","#4f8380","#365f60"); flat("pupil","#1a1115"); mat("mouth","#2f2030",hatch=0,edge=0)
A0,H0=.300,.215          # radius and half height of the cushion
def surf(a,b,l=0.):
    k=1-.075*abs(math.cos(a*4))**5*math.cos(b); r=math.cos(b)**.8 if math.cos(b)>0 else 0; return arr([(A0+l)*k*r*math.cos(a),(A0+l)*k*r*math.sin(a),(H0+l)*math.sin(b)*(1-.10*(math.sin(b)>.9))])
def body():
    def f(v): 
        a=np.arctan2(v[:,1],v[:,0]); b=np.arcsin(np.clip(v[:,2]/H0,-1,1)); r=np.clip(np.cos(b),0,1)**.8*(1-.075*np.abs(np.cos(a*4))**5*np.cos(b)); v[:,0]=A0*r*np.cos(a); v[:,1]=A0*r*np.sin(a); return v
    g=[ball((A0,A0,H0),"velv",56,20,.0,1).d(f)]
    for k in range(8): a=k*math.pi/4; g.append(tube([surf(a,b,.004) for b in np.linspace(-1.2,1.45,9)],.011,"cord",6,2,.6))
    g+=[ball((.050,.050,.028),"bead2",12,8,0).x((0,0,H0*1.0))]+[seam([surf(1.9+.1*math.sin(b*4),b,.006) for b in np.linspace(-.5,.7,5)],.036,6,.005),ball((.004,.07,.055),"velv2",4,3,0,ink=.7).x(surf(-2.0,.25,.004),(0,-10,-115)),seam([surf(-2.0+x,.25+y,.012) for x,y in ((-.22,.22),(.22,.22),(.24,-.2),(-.2,-.24),(-.22,.2))],.026,8,.004)]
    return gsum(g)
BODY=body(); PINS=[]
rr=np.random.RandomState(6)
for k in range(30):
    b=.10+1.22*((k+.5)/30)**.9; a=k*2.4+.3; d=((a+math.pi)%(2*math.pi))-math.pi
    if abs(d)<.80 and b<.95: continue
    PINS.append((a,b,rr.uniform(.8,1.2),k))
def pins(ln,fan,gone=0.,grow=0.):
    """ln = how far they stick out, fan>0 = laid back, gone = share already shot, grow = how far those have come back"""
    g=[]
    for a,b,q,k in PINS:
        q *= grow if (k*7%10)/10.<gone else 1.
        if q<.15: continue
        p=surf(a,b,-.02); n=p/np.linalg.norm(p)*arr([1,1,1.35]); n=n+arr([-1,0,.1])*fan; n/=np.linalg.norm(n); L=.235*q*ln; r=.016
        if k%4==1: g+=[tube([p,p+n*L*.95],.0075,"pin",6,1,.7),ball(.026,("bead","bead2")[k%8==1],10,7,0,ink=.85).x(p+n*L*.95)]
        else: g+=[tube([p,p+n*L*.55,p+n*L*1.05+arr([-.012,0,0])],[r,r*.72,.0015],"needle",7,2,.85)]
    return gsum(g)
def face(k):
    g=[]; on=lambda y,z,l=0.: surf(math.asin(max(-1,min(1,y/A0))),math.asin(z/H0),l)
    for s,r in ((1,.092),(-1,.078)):
        c=on(s*.108,.050,-.030); d=(1,s*.38,.16); g.append(eyeball(c,d,r,{"mad":.17,"ouch":.12}.get(k,.26)))
        if k!="ouch": g.append(lidcap(c,d,r,s*{"mad":26,"shut":0}.get(k,-10),{"mad":.32,"half":.66,"shut":.95}.get(k,.44),"lid",1.12))
        g.append(tube([on(s*.040,.095+.030*(k!="mad"),.050),on(s*.110,.140,.050),on(s*.195,.140-.03*(k!="mad"),.02)],[.010,.020,.005],"cord",7,3,.8))
    if k in ("sulk","half","shut"): g+=[stroke([on(y,-.080-1.8*y*y+.0,.006) for y in np.linspace(-.075,.075,9)],.0085)]+[stroke([on(y,-.080-1.8*y*y-.020,.008),on(y,-.080-1.8*y*y+.020,.008)],.0055,1) for y in (-.055,-.018,.02,.057)]
    else: g+=[maw(lambda y,z,l:on(y,z,l),.060,lambda t:-.058-.01*t*t,lambda t:-.130+.04*t*t,nt=3,nb=2,L=.03,tw=.014,teeth="needle")]
    return gsum(g)
FACE_={k:face(k) for k in ("sulk","mad","ouch","half","shut")}; _pn={}
def P(*k):
    k=(round(k[0]*16)/16,round(k[1]*16)/16,k[2],round(k[3]*8)/8)
    if k not in _pn: _pn[k]=pins(*k)
    return _pn[k]
AZ=(34,90,146,-34,-90,-146)
def build(z=.66,xy=(0,0),rot=(0,0,0),sq=1.,face="sulk",pn=(1.,.25,0.),feet=None):
    w=1/math.sqrt(sq); B=M((xy[0],xy[1],z),rot,(w,w,sq)); out=[(BODY,B),(FACE_[face],B),(P(*pn),B)]
    for k,az in enumerate(AZ):
        a=math.radians(az); o=arr([math.cos(a),math.sin(a),0]); f=arr((feet or {}).get(k,(0,0,0))); h=xf(B,[o*.17+Z(-.155)])[0]; g=o*.36+arr([xy[0]*.25,0,0])+f; kn=h*.45+g*.55+o*.15+Z(.13)
        out.append((tube([h,kn],[.019,.015],"pin",7,1,.9)+ball(.027,("bead","bead2")[k%2],10,7,0,ink=.9).x(kn)+tube([kn,g+Z(.0)],[.016,.003],"pin",7,1,.9),np.eye(4)))
    return out
def FT(**kw): return {k: kw.get("f%d"%k,(0.,0.,0.)) for k in range(6)}
REST = dict(z=.66, xy=(0.,0.), rot=(0.,0.,0.), sq=1., face="sulk", pn=(1.,.25,0.,1.), feet=FT())
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def spring(D, dt, loop):          # the needles are stuck in soft stuffing and sway after every move
    a = lag(D,lambda d:d["z"]+.35*d["sq"]+.8*d["xy"][0],dt,4.2,.18,loop)
    for d,x in zip(D,a): d["pn"] = (d["pn"][0],d["pn"][1]+float(np.clip(2.6*x,-.35,.35)),d["pn"][2],d["pn"][3])
    if not loop: ease_out(D,"pn",REST["pn"],3)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle": return [K(z=.66+.018*breath(w), sq=1+.05*breath(w), rot=(2.5*math.sin(w-.5),2*math.sin(w-.8),3*math.sin(w-1.2)), pn=(1.,.25+.05*math.sin(w-1.),0.,1.), face=lids(i) or "sulk") for i,w in enumerate(T)]
    if an=="walk":
        D = []
        for w in T: b = abs(math.sin(w)); D.append(K(z=.625+.075*b**.9, sq=.93+.13*b, rot=(7*math.cos(w),5+3*math.cos(2*w),2*math.sin(w)), pn=(1.,.30,0.,1.), feet={k:(.13*math.cos(w+(math.pi if k%2 else 0)),0,.15*max(0,math.sin(w+(math.pi if k%2 else 0)))) for k in range(6)}))
        return D
    WE = K(z=.60, xy=(-.09,0.), rot=(0,-12,0), sq=1.24, face="mad", pn=(1.35,-.15,0.,1.))
    if an=="windup":          # breathes out, then stands on tiptoe with every needle on end
        D = shots([(0.,K()),(.13,K(z=.60,xy=(.02,0.),rot=(0,6,0),sq=.88,pn=(.9,.45,0.,1.))),(.42,{**WE,"z":.63,"sq":1.33,"rot":(0,-15,0),"pn":(1.45,-.25,0.,1.)}),(.62,WE),(1.,{**WE,"pn":(1.45,-.18,0.,1.)})],n)
        for i,d in enumerate(D): j = shiver(i,n,.45,.011); d["xy"] = (d["xy"][0],j); d["rot"] = (150*j,d["rot"][1],0); d["face"] = "mad" if i>1 else "sulk"
        return D
    if an=="attack":          # fires in the first frame; the spent needles grow back while he shakes himself
        S = lambda ln,fan,grow: (ln,fan,.45,grow)
        D = shots([(0.,{**WE,"pn":S(1.35,-.15,0.)}),(.10,K(z=.57,xy=(.11,0.),rot=(0,21,0),sq=.76,pn=S(1.15,-.70,0.))),(.26,K(z=.62,xy=(-.08,0.),rot=(0,-10,0),sq=1.06,pn=S(.75,.20,0.))),(.42,K(z=.60,xy=(-.04,0.),rot=(0,3,0),sq=.90,pn=S(.80,.30,.1))),(.62,K(z=.67,xy=(.01,0.),sq=1.06,pn=S(.95,.18,.75))),(.80,K(z=.655,sq=.98,pn=S(1.,.27,1.15))),(1.,K(pn=S(1.,.25,1.)))],n)
        for i,d in enumerate(D): d["face"] = "mad" if i<6 else "sulk"; d["rot"] = (d["rot"][0]+(5*(-1)**i if 3<=i<=6 else 0),)+tuple(d["rot"][1:])
        return D
    return [K(z=.62+.012*math.cos(w), xy=(-.10-.02*math.cos(w),0.), rot=(14+5*math.sin(w),-24-4*math.cos(w),6), sq=.84+.04*math.sin(w), face="ouch", pn=(1.1,-.3+.12*math.sin(w),0.,1.), feet=FT(f0=(.04,.04,.20+.03*math.sin(w)),f3=(.02,-.02,.12-.03*math.sin(w)))) for w in T]
_p = animator(build,frames,spring=spring,dts={"walk":1/22,"windup":.075,"attack":.04}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,22),("windup",10,15),("attack",10,25),("hurt",4,20)]; a = args()
    render_char("needler", pose, A, 400,430,310,.36, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
