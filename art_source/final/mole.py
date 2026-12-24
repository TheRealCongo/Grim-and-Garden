"""Bone mole: blind digger in a skull mask, always waist-deep in its own hole."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
setup(16); bank_w2()
mat("furm","#8d6a80","#5f465e",var=.6,ns=8,hatch=.45); mat("furl","#a8859a","#7a5a74",var=.6,ns=8,hatch=.35); mat("paw","#cf9288","#9a5f60",var=.5,ns=6); mat("clawb","#eadfbc","#b3a07b",var=.5,ns=4,hatch=.3); mat("maskb","#eee2bf","#c0ab82",var=.55,ns=3.5,hatch=.35); mat("strap","#6a4636","#48302a"); mat("soilm","#7a5b46","#523c33",var=.65,ns=7)
BP=[(0,-.10),(.30,-.10),(.345,.06),(.350,.22),(.310,.40),(.225,.54),(.10,.61),(0,.62)]
rz=lambda z: np.interp(z,[p[1] for p in BP[1:7]],[p[0] for p in BP[1:7]])
def body():
    g=[lathe(BP,"furm",30,.04,3,3)]; r=np.random.RandomState(4)
    g.append(sheet(lambda U,V:((rz(lerp(.0,.36,U))+.010)*np.cos(lerp(-.6,.6,V)),(rz(lerp(.0,.36,U))+.010)*np.sin(lerp(-.6,.6,V)),lerp(.0,.36,U)),"furl",9,11,.012,0.))
    for k in range(34): a=k*2.4; z=r.uniform(.04,.50); q=rz(z); d=arr([math.cos(a),math.sin(a),0]); g.append(tube([d*(q-.01)+Z(z),d*(q+.030)+Z(z-.02),d*(q+.045)+Z(z-.07)],[.022,.015,.002],"furm" if abs(a%6.283-3.14)<2.4 else "furl",6,2,.5))
    for z in (.40,.27,.14):         # ribs worn outside, open at the chest
        for s in (1,-1): g.append(tube([((rz(z+.05*math.cos(a))+.028)*math.cos(a),s*(rz(z+.05*math.cos(a))+.028)*math.sin(a),z-.045*math.cos(a)) for a in np.linspace(math.pi,1.05,9)],[.030]*3+[.028]*3+[.025,.020,.010],"boneb",8,2,.9))
    for k in range(6): z=.05+k*.092; q=rz(z); g+=[ball((.045,.060,.040),"boneb",11,8,.08,k,.9).x((-(q+.022),0,z)),tube([(-(q+.04),0,z),(-(q+.135),0,z+.045)],[.028,.003],"boneb",7,1,.9)]
    return gsum(g)
BODY=body()
def mask(op):          # op: how far the jaw hangs open, 0..1
    g=[ball((.200,.245,.170),"maskb",26,18,.05,5).x((0,0,.06)),ball((.10,.265,.055),"maskb",18,10,.05,6,.9).x((.09,0,-.015))]             # broad low skull with flaring cheekbones
    g.append(lathe([(0,0),(.150,.0),(.135,.07),(.105,.14),(.085,.185),(0,.195)],"maskb",18,.05,2,2,.95,(.70,1.)).x((.115,0,-.030),(0,102,0)))
    for s in (1,-1):
        F=frame_z((.150,s*.128,.070),(1,s*.55,.34)); q=[(-.045,-.080*s),(.035,-.062*s),(.066,.045*s),(.030,.082*s),(-.040,.050*s)]     # slanted, cornered sockets
        c=[xf(F,[(a,b,-.02 if j else -.02)])[0] for j,(a,b) in enumerate(q)]; g.append(sheet(lambda U,V:tuple((sum(c)/5)[i]+(np.interp(V*5,range(6),[p[i] for p in c+[c[0]]])-(sum(c)/5)[i])*U+arr([1,s*.55,.34])[i]*.045*(1-.35*U) for i in range(3)),"sock",3,26,.03,.6))
        g+=[tube([(.150,s*.030,.150),(.165,s*.120,.168),(.105,s*.215,.120)],[.016,.026,.010],"maskb",8,4,.8),ball((.012,.017,.026),"sock",7,5,0,ink=0).x((.305,s*.024,-.052),(0,0,s*18))]
        for k in range(4): x=.300-.040*k; y=s*(.030+.026*k); g.append(tube([(x-.012,y,-.105),(x-.004,y*1.06,-.105-(.052 if k==1 else .034))],[.017,.003],"maskb",6,1,.8))
        g.append(tube([(.02,s*.235,.03),(-.12,s*.27,.05),(-.26,s*.16,.04),(-.30,0,.04)],.017,"strap",7,4,.8))
    if op: g+=[box((.17,.15,.035),"maskb",.012,.01,3).x((.17,0,-.105-.08*op),(0,24*op,0)),ball((.09,.075,.05*op),"sock",10,7,0,ink=0).x((.17,0,-.075-.05*op))]+[tube([(.235,y,-.115-.08*op),(.245,y,-.070-.08*op)],[.015,.003],"maskb",6,1,.7) for y in (-.05,-.017,.017,.05)]
    g+=[stroke([(.055,.10,.215),(.095,.075,.195),(.085,.045,.200),(.125,.03,.170)],.007,2),stroke([(-.04,-.15,.180),(.0,-.17,.165),(.01,-.145,.180)],.006,2)]
    return gsum(g)
_mk={}
def MASK(o):
    o=round(min(max(o,0),1.25)*6)/6
    if o not in _mk: _mk[o]=mask(o)
    return _mk[o]
HEAD=gsum([ball((.19,.215,.18),"furm",18,12,.05,2).x((-.05,0,.03))]+[ball((.045,.040,.060),"furl",9,7,.06,ink=.9).x((-.06,s*.20,.16),(s*-20,0,0)) for s in (1,-1)])
PAW=gsum([ball((.105,.120,.070),"paw",16,11,.05,3)]+[tube([(.05,y,.02),(.16,y*1.35,.045),(.27,y*1.5,.015),(.345,y*1.42,-.070)],[.036,.036,.025,.003],"clawb",9,5,1.,flat=1.) for y in (-.082,-.028,.028,.082)]+[tube([(-.02,.10,.0),(.07,.155,.0),(.12,.165,-.04)],[.030,.024,.003],"clawb",8,3,.9)])
def dirt(R=.40,h=.10,burst=0.,seed=0):
    r=np.random.RandomState(seed); g=[lathe([(R*1.36,-.01),(R*1.25,h*.45),(R*1.06,h),(R*.90,h*.7),(R*.84,.0)],"soilm",32,.09,seed,3),lathe([(R*.92,.02),(0,.022)],"hole",24,0,ink=0)]
    for k in range(20): a=k*.314+r.uniform(-.1,.1); q=R*r.uniform(.95,1.36); s=r.uniform(.030,.066); g.append(ball((s*1.2,s,s*.85),"soilm",9,7,.16,k,.8).x((q*math.cos(a),q*math.sin(a),h*.8*(1.5-q/R)+.015),(0,0,k*30)))
    for x,y,a in ((-.38,.30,30),(.36,-.38,-70)): g.append(lbone(.13,.014).x((x,y,.05),(0,78,a)))
    if burst:
        for k in range(18): a=k*2.4; q=R*r.uniform(.8,1.45); s=r.uniform(.022,.058)*min(1,burst/.3); g.append(ball((s*1.2,s,s*.9),"soilm",8,6,.16,k,.8).x((q*math.cos(a),q*math.sin(a),burst*r.uniform(.2,1.)),(k*20,0,k*30)))
        for k in range(3 if burst>.25 else 0): a=k*2.1+.5; g.append(lbone(.12,.013).x((R*1.2*math.cos(a),R*1.2*math.sin(a),burst*.7),(k*50+30,k*70,0)))
    return gsum(g)
_d={}
def sink(v, z0, R=.36):          # what is under ground stays inside the hole, so nothing peeps out in front of the mound
    b=v[:,2]<z0; r=np.hypot(v[b,0],v[b,1]); k=np.minimum(1,R/np.maximum(r,1e-6)); v[b,0]*=k; v[b,1]*=k; v[b,2]=z0
def clip(parts,z0=.0):
    out=[]
    for g,m in parts:
        hv,hf=g.fin(); wv=xf(m,g.v)
        if wv[:,2].max()<=z0: continue          # wholly under ground
        neg=np.linalg.det(m[:3,:3])<0; q=Geo(xf(m,g.v),g.f[:, ::-1] if neg else g.f,g.m,g.st,g.ink,g.tc); h=xf(m,hv); [sink(e,z0) for e in (q.v,h)]; q._fin=(h,hf[:, ::-1] if neg else hf); out.append((q,np.eye(4)))
    return out
def build(z=.0,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),op=0,hands=((.44,.33,.20),(.44,-.33,.20)),aim=((1,.1,-.25),(1,-.1,-.25)),burst=0.,h=.10):
    burst,h=round(max(burst,0)*20)/20,round(h,2)
    w=1/math.sqrt(sq); B=M((x,0,z),arr(rot)+arr((0,6,0)),(w,w,sq)); H=B@M((.10,0,.56),arr(hd)+arr((0,-4,0))); up=[(BODY,B),(HEAD,H),(MASK(op),H@M((.03,0,0)))]
    for s,p,d in ((1,hands[0],aim[0]),(-1,hands[1],aim[1])):
        sh=xf(B,[(.07,s*.27,.36)])[0]; p=arr(p); d=arr(d)/np.linalg.norm(d); e=ik(sh,p,.24,.24,(-.2,s*1.,.1)); up.append((tube([sh-(e-sh)*.2,lerp(sh,e,.5),e,lerp(e,p,.6),p],[.125,.120,.105,.092,.080],"furm",13,4,1.1),np.eye(4)))
        q2=min(max((abs(d[2])-.45)/.45,0),1); q2=q2*q2*(3-2*q2); up2=arr([0,0,1.])*(1-q2)+arr([-1.,0,0])*(1 if d[2]>0 else -1)*q2; yv=np.cross(up2,d); yv/=np.linalg.norm(yv); F=np.eye(4); F[:3,0]=d; F[:3,1]=yv*1.; F[:3,2]=np.cross(d,yv); F[:3,3]=p+d*.02; up.append((PAW if s<0 else PAWL,F))
    k=(burst,h)
    if k not in _d: _d[k]=dirt(.40,h,burst,3)
    return clip(up)+[(_d[k],np.eye(4))]
PAWL=PAW.mir()
REST = dict(z=.02, x=0., rot=(0.,0.,0.), sq=1., hd=(0.,0.,0.), op=0., hands=((.46,.33,.17),(.46,-.33,.17)), aim=((1.,.1,-.25),(1.,-.1,-.25)), burst=0., h=.10)
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def spring(D, dt, loop):          # the bone mask is heavy and only strapped on; the jaw claps
    a = lag(D,lambda d:d["rot"][1]-70*d["z"],dt,3.0,.24,loop); b = lag(D,lambda d:d["rot"][0],dt,3.0,.25,loop); c = lag(D,lambda d:d["z"]+.5*d["sq"],dt,4.,.25,loop)
    for d,x,y,z in zip(D,a,b,c): d["hd"] = (d["hd"][0]-.6*float(np.clip(y,-14,14)),d["hd"][1]-.55*float(np.clip(x,-20,20)),d["hd"][2]); d["op"] = max(0.,d["op"]+float(np.clip(2.4*z,-.3,.5))*(d["op"]>.02))
    if not loop: ease_out(D,"hd",(0.,0.,0.),3); ease_out(D,"op",0.,2)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]; HU = lambda x,y,z: ((x,y,z),(x,-y,z)); AU = lambda x,y,z: ((x,y,z),(x,-y,z))
    if an=="idle":            # sniffs to the left and to the right, the claws drum on the rim
        D = []
        for w in T: b = breath(w); d = lambda ph: .035*max(0,math.sin(4*w+ph))*(math.sin(w)<0); D.append(K(z=.02+.012*b, sq=1+.045*b, hd=(4*math.sin(w-.6),3*math.sin(w-.5)-2*max(0,math.sin(5*w))*(math.sin(w)>0),11*math.sin(w-.8)), hands=((.46,.33,.17+d(0.)),(.46,-.33,.17+d(1.6)))))
        return D
    WE = K(z=.10, x=-.05, rot=(0,-14,0), sq=1.06, hd=(0,-8,0), op=1., hands=HU(.10,.44,1.02), aim=AU(-.15,.35,1.), h=.12)
    if an=="windup":          # bursts out of the soil (he arrives under ground), claws high
        D = shots([(0.,K(z=-.66,sq=.95,op=.1,hands=HU(.36,.34,.10),aim=AU(.6,.25,.6),burst=.25,h=.12)),(.16,K(z=-.34,sq=1.02,op=.4,hands=HU(.34,.38,.42),aim=AU(.3,.3,.9),burst=.65,h=.13)),(.40,{**WE,"z":.19,"sq":1.17,"rot":(0,-17,0),"hands":HU(.08,.46,1.12),"burst":.95}),(.60,{**WE,"burst":.35}),(.75,WE),(1.,WE)],n)
        for i,d in enumerate(D): j = shiver(i,n,.5,.010); d["rot"] = (130*j,d["rot"][1],220*j); d["hands"] = ((d["hands"][0][0],.44+j,d["hands"][0][2]+2*j),(d["hands"][1][0],-.44+j,d["hands"][1][2]-2*j)) if i>4 else d["hands"]
        return D
    if an=="attack": return shots([(0.,WE),(.10,K(z=.12,x=.10,rot=(0,16,0),sq=1.08,op=1.,hands=HU(.52,.26,.66),aim=AU(1.,0.,.05),h=.12)),(.20,K(z=-.03,x=.14,rot=(0,27,0),sq=.85,hd=(0,-10,0),op=1.,hands=HU(.60,.26,.13),aim=AU(1.,-.05,-.18),burst=.55)),(.34,K(z=.03,x=.12,rot=(0,20,0),sq=1.,hd=(0,-6,0),op=.7,hands=HU(.60,.27,.16),aim=AU(1.,-.04,-.10),burst=.75)),(.50,K(z=-.01,x=.10,rot=(0,17,0),sq=.94,hd=(0,-3,0),op=.4,hands=HU(.58,.28,.13),aim=AU(1.,0.,-.20),burst=.20)),(.80,K(z=.04,x=.02,rot=(0,-2,0),sq=1.04,hands=HU(.48,.32,.21)),),(1.,K())],n)
    return [K(z=-.04+.015*math.cos(w), x=-.08-.02*math.cos(w), rot=(9+5*math.sin(w),-20-4*math.cos(w),0), sq=.90+.03*math.sin(w), hd=(12+5*math.sin(w),-14-4*math.cos(w),14), op=1., hands=((.24,.50,.62+.04*math.sin(w)),(.20,-.52,.44-.04*math.sin(w))), aim=((.4,.8,.6),(.4,-.9,.2))) for w in T]
_p = animator(build,frames,spring=spring,dts={"windup":.065,"attack":.04}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("windup",10,16),("attack",10,25),("hurt",4,20)]; a = args()
    render_char("mole", pose, A, 460,440,320,.46, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
