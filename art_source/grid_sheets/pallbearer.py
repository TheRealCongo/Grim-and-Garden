"""Pallbearer: a hunched hermit crab that lost its shell and hides behind an upright coffin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
setup(16); bank_w2()
mat("crab","#c1705a","#8a4648",var=.6,ns=4,hatch=.4,spots=("#dba07a",9,.63)); mat("crabd","#96504c","#66373e",var=.6,ns=5); mat("soft","#f0cdb8","#cf9f98",var=.45,ns=3,rings=(7,.16,"#b98082"),hatch=.12); mat("softp","#e3a39c","#c57d80",var=.4,hatch=0); mat("crepe","#4b3d4c","#2e2633",var=.5,ns=6); mat("tipc","#4a343c","#33242c")
mat("coffb","#8d6149","#5f3f3a",var=.6,ns=5,hatch=.4); mat("coffs","#6d4941","#452e31",var=.6,ns=5); mat("plush","#8a3d50","#5f2a3e",var=.5,ns=5)
mat("eye","#f2e9c4","#dcc48c",hatch=0,edge=.35,flatlit=.6); mat("lid","#a85a50","#79403f"); flat("pupil","#1a1115")
CW,CH,CD=.400,1.30,.26
def rib(p,w,m="crepe"): return tube(p,w,m,8,3,.8,flat=1.)
CO=gsum([coffin(CW,CH,CD,"coffb","coffs")]+[tube([(CD*.80,y,z) for y,z in ((-CW*.86,CH*.42),(-.1,CH*.33),(.0,CH*.30),(.12,CH*.33),(CW*.86,CH*.40))],[.020,.028,.030,.028,.020],"crepe",8,3,.8)]
  +[leaf(.17,.065,"crepe",.25,.5,.014,[.35,.9,1.,.75,.3],9,6,ink=.9).x(m=M((CD*.86,0,CH*.30))@M(rot=(0,0,90*s))@M(rot=(90*s,0,0))@M(rot=(0,0,s*a))) for s in (1,-1) for a in (18,)]
  +[tube([(CD*.86,0,CH*.30),(CD*.90,s*.05,CH*.20),(CD*.84,s*.085,CH*.11)],[.022,.028,.030],"crepe",7,3,.8) for s in (1,-1)]+[ball((.025,.035,.035),"crepe",9,7,0,ink=.9).x((CD*.90,0,CH*.30))])
def thorax():
    g=[ball((.30,.34,.27),"crab",26,18,.05,3)]; r=np.random.RandomState(5)
    for k in range(20):
        a=r.uniform(1.0,5.28); b=r.uniform(.15,1.2); d=arr([.30*math.cos(a)*math.cos(b),.34*math.sin(a)*math.cos(b),.27*math.sin(b)]); s=r.uniform(.016,.032); g.append(ball((s,s,s*.8),"crabd",8,6,.1,k,.7).x(d))
    g+=[sheet(lambda U,V:(-.05+(.30+.06*U)*np.cos(lerp(1.25,5.03,V)),(.34+.07*U)*np.sin(lerp(1.25,5.03,V)),.13-.20*U-.03*np.sin(V*21)*U),"crepe",7,41,.02,.9)]          # short mourning collar
    g+=[tube([(.24,s*.06,-.05),(.33,s*.08,-.12),(.30,s*.02,-.19)],[.035,.028,.006],"crabd",8,3,.8) for s in (1,-1)]+[tube([(.22,s*.05,.12),(.34,s*.16,.30),(.30,s*.30,.52),(.16,s*.40,.62)],[.013,.011,.008,.002],"crabd",6,5,.7) for s in (1,-1)]
    return gsum(g)
THX=thorax()
def tail(sw,sq):
    """wide soft coil that curls round to one side, like a snail without its house"""
    p=[(-.08,-.02,.0),(-.27,-.08+sw*.3,.07),(-.46,-.05+sw*.6,.05),(-.60,.16+sw,.0),(-.52,.42+sw,-.05),(-.30,.47+sw,-.06),(-.22,.33+sw,.04),(-.31,.27+sw,.12)]
    g=[tube(p,[.25,.315*sq,.325*sq,.270*sq,.205,.150,.105,.060],"soft",22,7,1.1,wobble=.04,seed=3)]; q=spline(arr(p),7)
    for i,d,s in ((10,(-.5,-.75,.45),.055),(17,(-.9,-.1,.35),.065),(14,(-.3,-.1,1.),.05),(24,(-.5,.7,.5),.045)):
        d=arr(d); d/=np.linalg.norm(d); rr_=np.interp(i,np.arange(8)*7,[.25,.315*sq,.325*sq,.27*sq,.205,.15,.105,.06]); g.append(ball((s,s*1.1,.02),"softp",10,6,.1,i,0).x(m=frame_z(q[i]+d*(rr_-.008),d)))
    t0=q[15]; k=.302*sq; f=lambda a,b: t0+arr([-math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)])*k          # a sticking plaster cross on the sorest spot
    g+=[tube([f(-.35+u*.42,.50+v*u*.30) for u in (-1,-.5,0,.5,1)],.030,"silkw",7,2,.8,flat=1.) for v in (1,-1)]
    return gsum(g)
_t={}
def T(sw,sq):
    k=(round(sw,2),round(sq,2))
    if k not in _t: _t[k]=tail(*k)
    return _t[k]
CLAW=gsum([ball((.135,.105,.165),"crab",16,12,.05,3)]+[tube([(.02,.02,.10),(.13,-.02,.19),(.215,-.11,.17),(.235,-.19,.10)],[.075,.072,.052,.010],"crab",10,4,1.),tube([(.03,.03,-.08),(.13,.0,-.15),(.205,-.09,-.13),(.225,-.17,-.06)],[.060,.056,.040,.008],"crab",10,4,1.)]+[tube([(.19,-.09,z),(.205,-.13,z*.72)],[.020,.004],"tipc",6,1,.7) for z in (.12,-.085)]+[ball(.024,"crabd",8,6,.1,k,.7).x(p) for k,p in enumerate(((.0,.10,.05),(-.05,.09,-.05),(.06,.09,.0)))])
CLAWR=CLAW.mir()
def eyes(k):
    g=[]
    for s in (1,-1):
        R=.108 if s>0 else .096; d=(1,s*.16,.05); g+=[eyeball((0,0,0),d,R,.0001 if k=="dazed" else (.27,.18,.13)[("glum","mad","ouch").index(k)])]; F=frame_z((0,0,0),d)
        g.append(ball((R*1.06,R*1.08,R*1.08),"lid",16,11,.02,3,.9,fn=lambda c:np.stack([np.minimum(c[:,0],-.10),c[:,1],c[:,2]],-1)).x(m=M((0,0,0),(0,0,s*9))))
        if k=="dazed": g.append(tube([xf(F,[(R*.68*t*math.cos(t*12),R*.68*t*math.sin(t*12),R*.93)])[0] for t in np.linspace(.08,1,16)],.009,"pupil",6,2,0.))
        if k!="ouch": g.append(lidcap((0,0,0),d,R,s*{"glum":-16,"mad":26,"dazed":-22}[k],{"glum":.42,"mad":.34,"dazed":.40}[k],"lid",1.12))
        yield gsum(g); g=[]
EYES={k:list(eyes(k)) for k in ("glum","mad","ouch","dazed")}; LEGS=((58,.60),(98,.62),(138,.58))
def build(z=.50,x=-.06,rot=(0,0,0),sq=1.,c=(.52,0,.03),crot=(0,-3,0),face="glum",eh=(1.60,1.52),ex=.20,elag=(0,0),sw=.06,tq=1.,feet=None,grip=1,hands=None):
    w=1/math.sqrt(sq); B=M((x,0,z),arr(rot)+arr((0,-6,0)),(w,w,sq)); C=M(c,crot); I=np.eye(4); out=[(THX,B),(T(sw,tq),B),(CO,C)]
    for j,s in enumerate((1,-1)):
        b=xf(B,[(.16,s*.12,.20)])[0]; e=arr([x+ex+elag[0],s*.150+elag[1],eh[j]]); m1=lerp(b,e,.5)+arr([-.07,s*.05,0]); out+=[(tube([b,m1,e],[.050,.036,.034],"crab",9,5,.95),I),(EYES[face][j],M(tuple(e),(0,0,0)))]
        if j==0: q=lerp(m1,e,.62); out.append((tube([q+arr([.045*math.cos(a),.045*math.sin(a),0]) for a in np.linspace(0,6.283,9)[:-1]],.020,"crepe",7,2,.8,closed=True),I))
        if hands is None: h=xf(C,[(-.02,s*(CW*.96+.09),CH*.52)])[0]; F=C.copy(); F[:3,3]=h
        else: h=arr(hands[j][0]); F=M(tuple(h),hands[j][1])
        sh=xf(B,[(.10,s*.29,.05)])[0]; e2=ik(sh,h,.32,.32,(-.3,s*1.,-.35)); out+=[(tube([sh,lerp(sh,e2,.6),e2],[.085,.080,.070],"crab",11,4),I),(ball(.082,"crabd",11,8,.05).x(e2),I),(tube([e2,lerp(e2,h,.55),h],[.070,.088,.080],"crab",11,4),I),(CLAW if s>0 else CLAWR,F)]
        for k,(az,L) in enumerate(LEGS):
            a=math.radians(az)*s; o=arr([math.cos(a),math.sin(a),0]); f=arr((feet or {}).get((k,s),(0,0,0))); hp=xf(B,[(.02+.20*math.cos(a),.27*math.sin(a),-.12)])[0]; g=arr([x*.4-.02,0,0])+o*L+f; kn=hp*.42+g*.58+Z(.27)+o*.04; an_=kn*.38+g*.62+o*.07+Z(.02)
            out+=[(tube([hp,lerp(hp,kn,.5)+Z(.03),kn],[.062,.066,.050],"crab",10,4),I),(tube([kn,lerp(kn,an_,.5)+o*.015,an_],[.052,.050,.036],"crab",10,3),I),(tube([an_,lerp(an_,g,.5)+o*.012,g],[.038,.026,.004],"tipc",8,3),I)]
    return out
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w)
    if an=="idle": return build(z=.50+.016*s,sq=1+.035*s,c=(.52,0,.03+.012*max(0,s)),crot=(1.2*c,-3+s,0),eh=(1.60+.025*c,1.52-.02*c),sw=.06+.03*c,tq=1+.05*s)
    if an=="walk":
        ft={(k,q):(.12*math.cos(w+(math.pi if (k+(q>0))%2 else 0)),0,.11*max(0,math.sin(w+(math.pi if (k+(q>0))%2 else 0)))) for k in range(3) for q in (1,-1)}
        b=abs(s); return build(z=.48+.05*b,sq=.96+.08*b,rot=(5*c,3,0),c=(.52,.02*c,.05+.07*b),crot=(5*c,-4+3*math.cos(2*w),0),eh=(1.60+.05*math.cos(2*w+1),1.54+.05*math.cos(2*w+2)),elag=(-.03*math.cos(2*w),-.04*c),sw=.10*math.cos(w+.8),tq=.97+.07*math.cos(2*w+1),feet=ft)
    if an=="windup": k=(.45,.9,1.)[i]; return build(z=.50+.12*k,x=-.06-.10*k,rot=(0,-14*k,0),sq=1+.08*k,c=(.46-.08*k,(0,0,.012)[i],.03+.42*k),crot=(0,-3-15*k,0),face="mad",eh=(1.62+.30*k,1.56+.30*k),ex=.16-.06*k,sw=.05,tq=1-.10*k)
    if an=="attack": return [build(z=.54,x=.04,rot=(0,8,0),c=(.62,0,.22),crot=(0,12,0),face="mad",eh=(1.58,1.52),ex=.10,sw=.0,tq=1.06),build(z=.42,x=.08,rot=(0,16,0),sq=.88,c=(.68,0,.0),crot=(0,17,0),face="mad",eh=(1.42,1.36),ex=.16,sw=-.05,tq=1.12),build(z=.46,x=.02,rot=(0,6,0),sq=.96,c=(.60,0,.02),crot=(0,6,0),eh=(1.52,1.46),ex=.18)][i]
    if an=="dazed": q=1 if i else -1; return build(z=.37,x=-.10,rot=(4*q,6,0),sq=.86,c=(.50,.30,.0),crot=(-31+1.5*q,-3,8),face="dazed",eh=(1.02+.04*q,.96-.04*q),ex=.20,elag=(.02,-.20+.05*q),sw=.05*q,tq=.92,hands=(((.30,.62,.16),(0,35,20)),((.42,-.46,.14),(0,35,-20))))
    return build(z=.52,x=-.16,rot=(8,-14,0),sq=.90,c=(.44,.02,.06),crot=(8,-13,0),face="ouch",eh=(1.72,1.52),ex=.08,elag=(-.06,.03),sw=.14,tq=1.12,feet={(0,1):(.05,.04,.16)})
if __name__=="__main__":
    A=[("idle",4,5),("walk",6,8),("windup",3,7),("attack",3,13),("dazed",2,4),("hurt",1,8)]; a=args()
    render_char("pallbearer",pose,A,440,470,350,.56,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
