"""Mortar: a fat puffball gunner with a stubby wooden garden mortar strapped to its back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world3 import *
setup(16); bank_w3(); extra3()
mat("puff","#e6d6b2","#b89f82",var=.55,ns=3.5,hatch=.3,spots=("#a98a62",7,.63)); mat("wart3","#cdb48a","#96795f",var=.5); mat("coatg","#7f8a4c","#565f3c",var=.55,ns=4,hatch=.35,spots=("#b9b276",7,.66)); mat("cuffm","#d9a94e","#a3763a",var=.45); mat("bootm","#4b4152","#322a3b",var=.4,gloss=.35); mat("spore","#d5da7c","#a3b355",emit=.2,hatch=0,edge=.6,var=.6,ns=3); mat("smoke","#b9adb4","#857a88",var=.55,ns=3,hatch=.2,edge=.8)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); mat("lid","#d2b78f","#a88c6c"); mat("mouth","#5a2433",hatch=0,edge=0); mat("blushm","#d99c84",hatch=0,edge=0); mat("fire","#ffd06a","#ef8a3c",emit=.7,hatch=0,edge=.2)
RX,RZ=.300,.275
def fp(y,z,l=0.): return arr([math.sqrt(max(1-(y/RX)**2-(z/RZ)**2,.02))*RX+l,y,z])
def body():
    g=[ball((RX,RX,RZ),"puff",30,20,.03,2),lathe([(0,.235),(.075,.250),(.092,.285),(.070,.300),(.055,.262),(0,.25)],"wart3",18,.10,3)]; r=np.random.RandomState(4)
    for k in range(46):          # little puffball warts, none on the face
        a=k*2.4; b=r.uniform(.12,1.25); d=arr([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)])
        if d[0]>.62 and d[2]<.80: continue
        s=r.uniform(.012,.026); g.append(tube([d*arr([RX,RX,RZ])*.98,d*(arr([RX,RX,RZ])+s*1.5)],[s,s*.25],"wart3",7,1,.7))
    g+=[sheet(lambda U,V:((1.03+.03*U)*RX*np.cos(-.10-U*1.05)*np.cos(V*6.2832),(1.03+.03*U)*RX*np.cos(-.10-U*1.05)*np.sin(V*6.2832),1.03*RZ*np.sin(-.10-U*1.05)),"coatg",9,41,.018,1.)]        # a waistcoat which no longer closes round the top
    g+=[tube([(1.05*RX*math.cos(a),1.05*RX*math.sin(a),-.030+.006*math.sin(a*5)) for a in np.linspace(0,6.283,33)[:-1]],.021,"cuffm",7,2,.8,closed=True)]
    f=lambda a,b,l=0.:arr([(RX+l)*math.cos(a)*math.cos(b),(RX+l)*math.sin(a)*math.cos(b),(RZ+l)*math.sin(b)])
    g+=[ball(.021,"brs",8,6,0,ink=.7).x(f(s*.24,b,.028)) for s in (1,-1) for b in (-.32,-.58)]
    for s in (1,-1): g.append(tube([f(s*a,b,l) for a,b,l in ((.62,-.55,.028),(.74,-.12,.026),(.86,.25,.012),(1.15,.62,.014),(1.9,.85,.02),(2.7,.62,.02))],.024,"belt",7,4,.8,flat=1.))
    return gsum(g)
BODY=body()
def face(k):
    g=[ball((.012,.040,.026),"blushm",8,6,0,ink=0).x(fp(s*.185,.045,-.002),(0,0,s*40)) for s in (1,-1)]
    for s,R in ((1,.066),(-1,.076)):
        c=fp(s*.090,.115,-.018)
        if k=="boom": g.append(tube([fp(s*.135,.160,.008),fp(s*.050,.112,.012),fp(s*.140,.078,.008)],[.011,.014,.009],"pupil",7,1,0.)); continue        # eyes screwed shut
        d=(1,s*.25,.35+(.5 if k=="aim" else 0)); g.append(eyeball(c,d,R,{"aim":.26,"ouch":.14}.get(k,.30)))
        if k!="ouch": g.append(lidcap(c,d,R,s*(14 if k=="aim" else -12),{"half":.62,"shut":.95}.get(k,.34),"lid"))
    if k in ("calm","half","shut"): g.append(stroke([fp(y,.012+.35*abs(y)**1.2*.4+.004*math.sin(y*60),.004) for y in np.linspace(-.075,.075,9)],.008))
    if k=="aim": g+=[stroke([fp(y,.010+.006*math.sin(y*80),.004) for y in np.linspace(-.05,.06,7)],.008),ball((.020,.032,.018),"blushm",9,7,0,ink=.7).x(fp(.070,.002,.004),(0,30,20))]
    if k=="boom": g.append(stroke([fp(y,.004+.020*math.sin(y*110),.004) for y in np.linspace(-.080,.080,13)],.009))
    if k=="ouch": g.append(maw(fp,.055,lambda t:.040-.01*t*t,lambda t:-.030+.04*t*t,nt=0,nb=0,L=.02,tw=.01))
    return gsum(g)
FACE={k:face(k) for k in ("calm","aim","boom","ouch","half","shut")}
def tubegun():
    """wooden mortar, breech at the origin, mouth along +Z"""
    g=[lathe([(0,-.05),(.13,-.04),(.185,.02),(.205,.12),(.212,.20),(.238,.265),(.248,.30),(.230,.318),(.190,.312),(.178,.28),(.172,.21)],"wd",28,.015,3,2),lathe([(.180,.20),(0,.192)],"hole",20,0,ink=0)]
    g+=[lathe([(r-.004,z-.022),(r+.014,z-.018),(r+.014,z+.018),(r-.004,z+.022)],"band",28,.01) for r,z in ((.188,.040),(.212,.165),(.244,.286))]
    return gsum(g+[tube([(-.15,0,.10),(-.20,.02,.13),(-.21,.05,.19),(-.24,.04,.23)],[.014,.013,.012,.010],"fuse",7,4,.8),leaf(.09,.04,"vlf",.2,.4,.010,nu=8,nv=5,ink=.7).x((-.03,.225,.22),(0,-40,70))])
GUN=tubegun(); PUMP=pumpkin(.150,4,True); CRADLE=gsum([box((.10,.34,.05),"wdd",.012,.01,2).x((-.02,0,-.075)),box((.05,.05,.28),"wdd",.01,.01,3).x((.05,.13,.02)),box((.05,.05,.28),"wdd",.01,.01,4).x((.05,-.13,.02))])
FIST=ball((.062,.056,.056),"puff",12,9,.05,2); BOOTG=gsum([lathe([(0,.03),(.074,.03),(.070,.10),(.078,.13),(.058,.135),(0,.13)],"bootm",15,.03),ball((.108,.074,.050),"bootm",14,9,.03).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.034)],-1)).x((.034,0,.034))])
CAPG=shako(1.0).d(lambda v:np.stack([v[:,0],v[:,1],v[:,2]*.62],-1)); PUFFB=[ball(1.,"smoke",15,10,.17,k,1.) for k in range(3)]
def build(z=.40,x=0.,rot=(0,0,0),sq=1.,face="calm",hat=(0,-8,0),hatz=0.,feet=((0,.13,0,0),(0,-.13,0,0)),kneel=0.,gun=(-.26,.18,-26),rec=0.,load=1.,hL=(.20,.30,-.03),hR=(.20,-.30,-.03),fx=-1.):          # load: how far the pumpkin has come up the barrel; fx: age of the shot, 0..1.5
    w=1/math.sqrt(sq); B=M((x,0,z),rot); T=B@M(sc=(w,w,sq)); I=np.eye(4); out=[(BODY,T),(FACE[face],T),(CAPG,T@M((.06,.02,.255+hatz),hat))]
    G=B@M((gun[0],0,gun[1]-rec),(0,gun[2],0)); out+=[(GUN,G),(CRADLE,G)]
    if load>.05: out.append((PUMP,G@M((0,0,.285-.17*(1-min(load,1.2))),(0,8,40))))
    for s,h in ((1,hL),(-1,hR)):
        sh=xf(T,[(.03,s*.255,.03)])[0]; h=xf(B,[h])[0]; e=ik(sh,h,.17,.17,(-.3,s,-.4)); u=(h-e)/max(np.linalg.norm(h-e),1e-6); out+=[(tube([sh,lerp(sh,e,.55),e,lerp(e,h,.5),h-u*.04],[.085,.080,.074,.070,.074],"coatg",11,3,1.),I),(tube([h-u*.072,h-u*.030],[.080,.083],"cuffm",11,1,.9),I),(FIST,M(h+u*.012))]
        fx_,fy,fz,fr=feet[0 if s>0 else 1]; R=M((fx_,fy,fz),(0,fr,s*12)); an=xf(R,[(0,0,.12)])[0]; hp=xf(T,[(0,s*.12,-.21)])[0]; k=ik(hp,an,.11,.11,(1,s*.3,.2)); out+=[(tube([hp,k,an],[.092,.082,.070],"puff",10,3,1.),I),(BOOTG,R)]
    if fx>=0:           # muzzle flash and smoke
        m=xf(G,[(0,0,.33)])[0]; r=np.random.RandomState(7); d=(G[:3,2])
        if fx<.3: out+=[(tube([m,m+d*.12+arr([.05*math.cos(a),.05*math.sin(a),0]),m+d*.20+arr([.20*math.cos(a),.20*math.sin(a),.05*(k%2)])],[.060,.050,.003],"fire",7,2,.8),I) for k,a in enumerate(np.linspace(0,6.283,8)[:-1])]
        for k in range(9): a=k*2.4; q=lerp(.08,.24,fx)*r.uniform(.6,1.2); s=lerp(.075,.105,min(fx,1))*r.uniform(.6,1.25)*max(.02,1-max(0,fx-.6)/.9*r.uniform(.85,1.1)); out.append((PUFFB[k%3],M(m+d*(.05+fx*.24*r.uniform(.4,1.2))+arr([q*math.cos(a),q*math.sin(a),0]),(0,0,k*40),s)))
    return out
REST = dict(z=.40, x=0., rot=(0.,0.,0.), sq=1., face="calm", hat=(0.,-8.,0.), hatz=0., feet=((0.,.13,0.,0.),(0.,-.13,0.,0.)), gun=(-.26,.18,-26.), rec=0., load=1., hL=(.20,.30,-.03), hR=(.20,-.30,-.03), fx=-1.)
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def cl(v,a): return float(np.clip(v,-a,a))
def spring(D, dt, loop):          # everything on this one jiggles: cap, gun, belly
    a = lag(D,lambda d:d["rot"][1]+100*d["x"],dt,2.6,.22,loop); b = lag(D,lambda d:d["rot"][0],dt,2.6,.22,loop); c = lag(D,lambda d:d["z"]+.4*d["sq"],dt,3.2,.18,loop)
    for d,x,y,z in zip(D,a,b,c): d["hat"] = (d["hat"][0]-.8*cl(y,16),d["hat"][1]-.6*cl(x,24)+40*cl(z,.14),0.); d["hatz"] = max(0.,d["hatz"]-.8*cl(z,.12)); d["gun"] = (d["gun"][0],d["gun"][1]-.30*cl(z,.14),d["gun"][2]-.45*cl(x,20)); d["sq"] = d["sq"]*(1+.35*cl(z,.12))
    if not loop:
        for k in ("hat","hatz","gun","sq"): ease_out(D,k,REST[k],3)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle": return [K(z=.40+.008*breath(w), sq=1+.055*breath(w), rot=(1.5*math.sin(w-.6),0,0), hat=(3*math.sin(w-1.),-8+3*math.sin(w-1.2),0), gun=(-.26,.18+.012*math.sin(w-.7),-26+1.5*math.sin(w-1.)), hL=(.20,.30,-.03+.015*math.sin(w-.4)), hR=(.20,-.30,-.03+.015*math.sin(w-.4)), face=lids(i) or "calm") for i,w in enumerate(T)]
    if an=="walk":            # a heavy waddle
        D = []
        for w in T:
            ft = []
            for s_ in (1,-1): p = w+(0 if s_>0 else math.pi); u = max(0,math.sin(p)); ft.append((.13*math.cos(p),s_*.13,.09*u,-20*u))
            b = abs(math.sin(w)); D.append(K(z=.385+.035*b, rot=(9*math.cos(w),5+2*math.cos(2*w),-6*math.cos(w)), sq=.94+.11*b, hat=(0,-8,0), feet=tuple(ft), hL=(.10-.14*math.cos(w),.33,-.04), hR=(.10+.14*math.cos(w),-.33,-.04)))
        return D
    KN = lambda k: ((.19*k,.15,0.,0.),(-.16*k,-.14,.03*k,48*k))
    WE = K(z=.265, x=-.01, rot=(0,22,0), sq=.93, face="aim", hat=(0,8,0), feet=KN(1.), gun=(-.20,.23,-12), hL=(.0,.31,.30), hR=(.20,-.28,-.14))
    if an=="windup":          # plumps down on one knee, one hand steadies the barrel, one eye measures the wind
        D = shots([(0.,K()),(.14,K(z=.43,sq=1.08,rot=(0,-5,0),feet=((.09,.14,.07,-10),(0,-.13,0,0)))),(.38,{**WE,"z":.235,"sq":.82,"rot":(0,25,0)}),(.56,{**WE,"z":.275,"sq":.98}),(.72,WE),(1.,WE)],n)
        for i,d in enumerate(D): j = shiver(i,n,.6,.007); d["rot"] = (0,d["rot"][1]+80*j,130*j); d["face"] = "aim" if i>1 else "calm"
        return D
    if an=="attack":          # the recoil squashes him flat, then he pops up; a fresh pumpkin climbs into the barrel
        SM = dict(feet=KN(1.),load=0.)
        D = shots([(0.,{**WE,"load":0.}),(.10,K(z=.195,rot=(0,25,0),sq=.76,hat=(4,14,0),hatz=.04,gun=(-.20,.21,-14),rec=.10,hL=(.10,.30,.17),hR=(.12,-.30,.17),**SM)),(.30,K(z=.32,x=.02,rot=(0,12,0),sq=1.14,hat=(-6,-12,0),hatz=.12,gun=(-.20,.24,-9),hL=(.06,.31,.24),hR=(.06,-.31,.24),**SM)),(.48,K(z=.25,rot=(0,18,0),sq=.92,hat=(3,2,0),gun=(-.20,.225,-13),hL=(.16,.31,.0),hR=(.18,-.30,-.08),**SM)),(.66,K(z=.29,rot=(0,13,0),sq=1.02,feet=KN(.85),gun=(-.21,.22,-16),load=.35,hL=(.18,.30,-.02),hR=(.19,-.30,-.05))),(.86,K(z=.405,sq=1.05,rot=(0,-2,0),feet=KN(.10),load=1.12)),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "boom" if i<5 else "calm"; d["fx"] = (0.,.2,.4,.6,.8,1.,1.2,1.4,-1.,-1.)[i]
        return D
    return [K(z=.40+.012*math.cos(w), x=-.05-.02*math.cos(w), rot=(10+5*math.sin(w),-20-3*math.cos(w),8), sq=.88+.05*math.sin(w), face="ouch", hat=(14+6*math.sin(w),-22-6*math.cos(w),0), hatz=.08+.02*math.cos(w), feet=((.10,.14,.07+.02*math.sin(w),-26),(-.03,-.14,0,0)), gun=(-.27,.20,-34-3*math.cos(w)), hL=(.14,.38,.20+.03*math.sin(w)), hR=(.10,-.40,.12-.03*math.sin(w))) for w in T]
_p = animator(build,frames,spring=spring,dts={"walk":1/18,"windup":.06,"attack":.04}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,20),("windup",10,17),("attack",10,25),("hurt",4,20)]; a = args()
    render_char("mortar", pose, A, 470,520,380,.36, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
