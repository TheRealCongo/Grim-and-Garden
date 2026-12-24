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
def mask(op):
    g=[ball((.200,.245,.170),"maskb",26,18,.05,5).x((0,0,.06)),ball((.10,.265,.055),"maskb",18,10,.05,6,.9).x((.09,0,-.015))]             # broad low skull with flaring cheekbones
    g.append(lathe([(0,0),(.150,.0),(.135,.07),(.105,.14),(.085,.185),(0,.195)],"maskb",18,.05,2,2,.95,(.70,1.)).x((.115,0,-.030),(0,102,0)))
    for s in (1,-1):
        F=frame_z((.150,s*.128,.070),(1,s*.55,.34)); q=[(-.045,-.080*s),(.035,-.062*s),(.066,.045*s),(.030,.082*s),(-.040,.050*s)]     # slanted, cornered sockets
        c=[xf(F,[(a,b,-.02 if j else -.02)])[0] for j,(a,b) in enumerate(q)]; g.append(sheet(lambda U,V:tuple((sum(c)/5)[i]+(np.interp(V*5,range(6),[p[i] for p in c+[c[0]]])-(sum(c)/5)[i])*U+arr([1,s*.55,.34])[i]*.045*(1-.35*U) for i in range(3)),"sock",3,26,.03,.6))
        g+=[tube([(.150,s*.030,.150),(.165,s*.120,.168),(.105,s*.215,.120)],[.016,.026,.010],"maskb",8,4,.8),ball((.012,.017,.026),"sock",7,5,0,ink=0).x((.305,s*.024,-.052),(0,0,s*18))]
        for k in range(4): x=.300-.040*k; y=s*(.030+.026*k); g.append(tube([(x-.012,y,-.105),(x-.004,y*1.06,-.105-(.052 if k==1 else .034))],[.017,.003],"maskb",6,1,.8))
        g.append(tube([(.02,s*.235,.03),(-.12,s*.27,.05),(-.26,s*.16,.04),(-.30,0,.04)],.017,"strap",7,4,.8))
    if op: g+=[box((.17,.15,.035),"maskb",.012,.01,3).x((.17,0,-.185),(0,24,0)),ball((.09,.075,.05),"sock",10,7,0,ink=0).x((.17,0,-.125))]+[tube([(.235,y,-.195),(.245,y,-.150)],[.015,.003],"maskb",6,1,.7) for y in (-.05,-.017,.017,.05)]
    g+=[stroke([(.055,.10,.215),(.095,.075,.195),(.085,.045,.200),(.125,.03,.170)],.007,2),stroke([(-.04,-.15,.180),(.0,-.17,.165),(.01,-.145,.180)],.006,2)]
    return gsum(g)
MASK={k:mask(k) for k in (0,1)}
HEAD=gsum([ball((.19,.215,.18),"furm",18,12,.05,2).x((-.05,0,.03))]+[ball((.045,.040,.060),"furl",9,7,.06,ink=.9).x((-.06,s*.20,.16),(s*-20,0,0)) for s in (1,-1)])
PAW=gsum([ball((.105,.120,.070),"paw",16,11,.05,3)]+[tube([(.05,y,.02),(.16,y*1.35,.045),(.27,y*1.5,.015),(.345,y*1.42,-.070)],[.036,.036,.025,.003],"clawb",9,5,1.,flat=1.) for y in (-.082,-.028,.028,.082)]+[tube([(-.02,.10,.0),(.07,.155,.0),(.12,.165,-.04)],[.030,.024,.003],"clawb",8,3,.9)])
def dirt(R=.40,h=.10,burst=0.,seed=0):
    r=np.random.RandomState(seed); g=[lathe([(R*1.36,-.01),(R*1.25,h*.45),(R*1.06,h),(R*.90,h*.7),(R*.84,.0)],"soilm",32,.09,seed,3),lathe([(R*.92,.02),(0,.022)],"hole",24,0,ink=0)]
    for k in range(20): a=k*.314+r.uniform(-.1,.1); q=R*r.uniform(.95,1.36); s=r.uniform(.030,.066); g.append(ball((s*1.2,s,s*.85),"soilm",9,7,.16,k,.8).x((q*math.cos(a),q*math.sin(a),h*.8*(1.5-q/R)+.015),(0,0,k*30)))
    for x,y,a in ((-.38,.30,30),(.36,-.38,-70)): g.append(lbone(.13,.014).x((x,y,.05),(0,78,a)))
    if burst:
        for k in range(18): a=k*2.4; q=R*r.uniform(.8,1.45); s=r.uniform(.022,.058); g.append(ball((s*1.2,s,s*.9),"soilm",8,6,.16,k,.8).x((q*math.cos(a),q*math.sin(a),burst*r.uniform(.2,1.)),(k*20,0,k*30)))
        for k in range(3): a=k*2.1+.5; g.append(lbone(.12,.013).x((R*1.2*math.cos(a),R*1.2*math.sin(a),burst*.7),(k*50+30,k*70,0)))
    return gsum(g)
_d={}
def clip(parts,z0=.0):
    out=[]
    for g,m in parts:
        hv,hf=g.fin(); neg=np.linalg.det(m[:3,:3])<0; q=Geo(xf(m,g.v),g.f[:, ::-1] if neg else g.f,g.m,g.st,g.ink,g.tc); h=xf(m,hv); q.v[:,2]=np.maximum(q.v[:,2],z0); h[:,2]=np.maximum(h[:,2],z0); q._fin=(h,hf[:, ::-1] if neg else hf); out.append((q,np.eye(4)))
    return out
def build(z=.0,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),op=0,hands=((.44,.33,.20),(.44,-.33,.20)),aim=((1,.1,-.25),(1,-.1,-.25)),burst=0.,h=.10):
    w=1/math.sqrt(sq); B=M((x,0,z),arr(rot)+arr((0,6,0)),(w,w,sq)); H=B@M((.10,0,.56),arr(hd)+arr((0,-4,0))); up=[(BODY,B),(HEAD,H),(MASK[op],H@M((.03,0,0)))]
    for s,p,d in ((1,hands[0],aim[0]),(-1,hands[1],aim[1])):
        sh=xf(B,[(.07,s*.27,.36)])[0]; p=arr(p); d=arr(d)/np.linalg.norm(d); e=ik(sh,p,.24,.24,(-.2,s*1.,.1)); up.append((tube([sh-(e-sh)*.2,lerp(sh,e,.5),e,lerp(e,p,.6),p],[.125,.120,.105,.092,.080],"furm",13,4,1.1),np.eye(4)))
        up2=arr([0,0,1.]) if abs(d[2])<.8 else arr([-1.,0,0])*(1 if d[2]<0 else -1)*-1; yv=np.cross(up2,d); yv/=np.linalg.norm(yv); F=np.eye(4); F[:3,0]=d; F[:3,1]=yv*1.; F[:3,2]=np.cross(d,yv); F[:3,3]=p+d*.02; up.append((PAW if s<0 else PAWL,F))
    k=(burst,h)
    if k not in _d: _d[k]=dirt(.40,h,burst,3)
    return clip(up)+[(_d[k],np.eye(4))]
PAWL=PAW.mir()
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w)
    if an=="idle": return build(z=.02+.012*s,sq=1+.045*s,hd=(5*c,3*s,9*c),hands=((.46,.33,.17+.015*s),(.46,-.33,.17-.015*s)))
    if an=="windup": k=(.35,.85,1.)[i]; return build(z=lerp(-.26,.10,k),x=-.05*k,rot=(0,-14*k,(0,0,3)[i]),sq=(.94,1.10,1.06)[i],hd=(0,-8*k,0),op=int(i>0),hands=((lerp(.34,.10,k),.44,lerp(.30,1.02,k)),(lerp(.34,.10,k),-.44,lerp(.30,1.02,k))),aim=((lerp(.3,-.15,k),.35,1),(lerp(.3,-.15,k),-.35,1)),burst=(.55,.8,0.)[i],h=.12)
    if an=="attack": return [build(z=.12,x=.10,rot=(0,16,0),sq=1.08,op=1,hands=((.52,.26,.66),(.52,-.26,.66)),aim=((1,0,.05),(1,0,.05))),build(z=-.02,x=.14,rot=(0,26,0),sq=.88,hd=(0,-10,0),op=1,hands=((.60,.26,.13),(.60,-.26,.13)),aim=((1,-.05,-.18),(1,.05,-.18)),burst=.6),build(z=.0,x=.06,rot=(0,12,0),sq=.95,op=0,hands=((.54,.30,.14),(.54,-.30,.14)),aim=((1,0,-.2),(1,0,-.2)))][i]
    return build(z=-.04,x=-.08,rot=(9,-20,0),sq=.90,hd=(12,-14,14),op=1,hands=((.24,.50,.62),(.20,-.52,.44)),aim=((.4,.8,.6),(.4,-.9,.2)))
if __name__=="__main__":
    A=[("idle",4,5),("windup",3,8),("attack",3,14),("hurt",1,8)]; a=args()
    render_char("mole",pose,A,380,360,270,.46,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
