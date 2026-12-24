import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("shell","#a8995c","#7a6646",var=.55,ns=3.6,hatch=.4,gloss=.15,spots=("#a3b062",6,.66)); mat("plate","#96764f","#6b4f3f",var=.6,ns=4.5,gloss=.12); mat("horn","#7a5a49","#523c3a",var=.5,ns=7,rings=(16,.2,"#3a2b2c"),gloss=.25); mat("thorn","#d9bd8c","#a57d5f",var=.5); mat("leg","#7d5f4a","#573f39",var=.5,gloss=.15); mat("belly","#8f6a55","#604640")
mat("eye","#f0c545","#d98f35",hatch=0,edge=.3,flatlit=.6); flat("pupil","#1a1115"); mat("moss","#7b864c","#566540",var=.6); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("mouth","#3d1826",hatch=0,edge=0)
r=np.random.RandomState(6)
def spike(p,d,L,w): d=arr(d)/np.linalg.norm(d); return tube([arr(p)-d*.02,arr(p)+d*L*.5+arr([-.02,0,.0])*L*4,arr(p)+d*L+arr([-.05,0,.02])*L*3],[w,w*.62,.002],"thorn",7,3,.85)
RX,RY,RZ=.52,.44,.40
def el(a,e): return arr([RX*math.cos(a)*math.cos(e),RY*math.sin(a)*math.cos(e),RZ*math.sin(e)])
def shell():
    f=lambda c: np.stack([c[:,0]*(1-.10*c[:,0]),c[:,1],np.where(c[:,2]<0,c[:,2]*.25,c[:,2])],-1)
    g=[ball((RX,RY,RZ),"shell",36,22,.025,3,1.15,fn=f)]; g+=[stroke([(x*.98,0,RZ*math.sqrt(max(1-(x/RX)**2,0))*1.0+.008) for x in np.linspace(-.50,.42,14)],.013)]
    for s in (1,-1):
        for q in (.42,.78): g.append(stroke([(x,s*RY*q*math.sqrt(1-(x/RX)**2),RZ*math.sqrt(max(1-(x/RX)**2,0))*math.sqrt(1-q*q)+.008) for x in np.linspace(-.42,.36,10)],.0065))
        for j,q in enumerate((.20,.58,.93)):
            for x in np.linspace(-.36+.05*(j%2),.30-.05*(j%2),4 if j<2 else 3):
                k=math.sqrt(1-(x/RX)**2); p=arr([x,s*RY*q*k,RZ*k*math.sqrt(max(1-q*q,.02))]); n=p/arr([RX**2,RY**2,RZ**2]); g.append(spike(p,n/np.linalg.norm(n)+arr([-.25,0,.1]),r.uniform(.13,.21),r.uniform(.030,.042)))
    for k in range(9): a,e=r.uniform(0,6.28),r.uniform(.6,1.4); g.append(ball((.05,.045,.028),"moss",8,6,.16,k,.5).x(el(a,e)*1.0))
    return gsum(g)
SHELL=shell(); PRO=gsum([ball((.22,.36,.29),"plate",26,16,.035,5,1.1,fn=lambda c: np.stack([c[:,0],c[:,1],np.where(c[:,2]<0,c[:,2]*.45,c[:,2])],-1)), spike((.05,.0,.27),(.45,0,1),.24,.050), spike((.02,.20,.21),(.2,.6,1),.17,.036), spike((.02,-.20,.21),(.2,-.6,1),.17,.036), spike((.05,.32,.08),(.3,1,.3),.15,.034), spike((.05,-.32,.08),(.3,-1,.3),.15,.034)]+[stroke([(.0+.02*k,.30*math.cos(a),.245*math.sin(a)+.008) for a in np.linspace(.7,2.44,7)],.006) for k in (0,)])
def headg(k):
    g=[ball((.18,.20,.15),"plate",20,13,.04,7), tube([(.10,0,.04),(.26,0,.10),(.37,0,.24),(.38,0,.36)],[.076,.062,.048,.040],"horn",12,6,1.1), *[tube([(.38,0,.34),(.385,s*.085,.44),(.36,s*.165,.55),(.30,s*.150,.68)],[.040,.034,.024,.003],"horn",9,5,1.) for s in (1,-1)], tube([(.335,0,.20),(.43,0,.24),(.50,0,.35)],[.036,.026,.003],"horn",8,4,.9)]
    for s in (1,-1):
        g+=[tube([(.13,s*.07,-.06),(.24,s*.105,-.075),(.27,s*.03,-.09)],[.034,.028,.004],"horn",8,4,.9), tube([(.10,s*.15,.02),(.20,s*.25,.06),(.27,s*.29,.01)],[.012,.010,.016],"leg",6,3,.8)]; c=(.085,s*.135,.060); d=(1,s*.70,.45)
        if k=="dazed": g+=[eyeball(c,d,.080,.0001)]+[ (lambda F: tube([xf(F,[(.055*t*math.cos(t*11),.055*t*math.sin(t*11),.073)])[0] for t in np.linspace(.12,1,14)],.007,"inkline",6,2,0.))(frame_z(c,d))]
        else: g+=[eyeball(c,d,.080,.30), lidcap(c,d,.080,s*26*(k in ("calm","mad","half")),{"calm":.46,"mad":.34,"half":.70,"shut":.96}[k],"plate")]
    return gsum(g)
HEAD={k:headg(k) for k in ("calm","mad","dazed","half","shut")}
def star():
    g=[ball(.034,"star",10,7,0,ink=.9)]
    for k in range(12): a=k*2.4; z=1-2*(k+.5)/12; q=math.sqrt(1-z*z); d=arr([q*math.cos(a),q*math.sin(a),z]); g.append(tube([d*.02,d*.075],[.022,.002],"star",6,1,.8))
    return gsum(g)
STAR=star()
def build(p=(0,0,.30),rot=(0,0,0),hd=(0,0,0),feet=None,face="calm",sq=1.,flare=0.,hx=0.,stars=-1.):
    w=1/math.sqrt(sq); B=M(p,rot,(w,w,sq)); I=np.eye(4); H=B@M((.44+hx,0,.045),hd); out=[(SHELL,B@M((-.13,0,0))),(PRO,B@M((.27+hx*.5,0,-.01),arr(hd)*.35)),(HEAD[face],H)]
    out.append((ball((.44,.36,.12),"belly",20,8,0,ink=.6),B@M((-.06,0,-.06))))
    for s in (1,-1):
        for k,(x,a) in enumerate(((.25,35),(-.02,88),(-.28,140))):
            f=feet[k+(0 if s>0 else 3)] if feet else (0,0); h=xf(B,[(x,s*.26,-.05)])[0]; ar=math.radians(a); g=arr([x*.9+math.cos(ar)*.30*(1+flare)+f[0],s*(.30+math.sin(ar)*.32*(1+flare*.5)),f[1]]); o=arr([math.cos(ar),s*math.sin(ar),0]); kn=(h+g)/2+o*.05+arr([0,0,.17])
            out.append((tube([h,lerp(h,kn,.6)+arr([0,0,.03]),kn],[.055,.058,.040],"leg",9,3,1.),I)); out.append((tube([kn,lerp(kn,g,.55)+o*.03,g+arr([0,0,.02]),g+o*.07+arr([0,0,-.005])],[.040,.032,.022,.005],"leg",8,3,1.),I))
            q=lerp(kn,g,.45)+o*.03; out.append((tube([q,q+o*.055+arr([0,0,.02])],[.016,.002],"thorn",6,1,.6),I)); out.append((tube([kn,kn+arr([0,0,.07])+o*.02],[.020,.002],"thorn",6,1,.6),I))
    if stars >= 0:
        for k in range(4): a=stars+k*math.pi/2; out.append((STAR,M((.34+.30*math.cos(a),.30*math.sin(a),.98+.04*math.sin(a*2)))@FC))
    return out
FC=frame_z((0,0,0),(.6,-.6,.55))
F0 = ((0.,0.),)*6
REST = dict(p=(0.,0.,.30), rot=(0.,0.,0.), hd=(0.,0.,0.), feet=F0, face="calm", sq=1., flare=0., hx=0., stars=-1.)
def K(**kw): return {**REST, **kw}
def spring(D, dt, loop):          # a heavy horn: the head nods after the body
    a = lag(D,lambda d:d["rot"][1]-60*d["p"][2]+70*d["p"][0],dt,2.4,.28,loop); b = lag(D,lambda d:d["rot"][0],dt,2.4,.3,loop)
    for d,x,y in zip(D,a,b): d["hd"] = (d["hd"][0]-.5*float(np.clip(y,-14,14)),d["hd"][1]-.8*float(np.clip(x,-16,16)),d["hd"][2])
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]; tri = lambda w,A_,L: tuple((A_*math.cos(w+(math.pi if (k+(k>2))%2 else 0)),L*max(0,math.sin(w+(math.pi if (k+(k>2))%2 else 0)))) for k in range(6))
    if an=="idle":
        D = []
        for i,w in enumerate(T): b = math.sin(w-.35*math.sin(w)); bl = BLINK.get(i,0.); D.append(K(p=(0.,0.,.30+.012*b), rot=(.8*math.sin(w-.5),1.3*b,0), hd=(2*math.sin(w-1.2),4*math.sin(w-.8),4*math.sin(w-1.4)), sq=1+.035*b, face="shut" if bl>.8 else "half" if bl else "calm"))
        return D
    if an=="walk": return [K(p=(0.,0.,.295+.05*abs(math.sin(w))**.9), rot=(5*math.cos(w),2.5*math.sin(2*w),1.5*math.sin(w)), hd=(-2*math.cos(w),2*math.cos(2*w),5*math.cos(w)), feet=tri(w,.13,.12), sq=track([(0.,.93),(.2,1.0),(.45,1.06),(.75,1.03),(1.,.93)],(w/math.pi)%1,True)) for w in T]
    WE = K(p=(-.14,0.,.25), rot=(0,-9,0), hd=(0,30,0), face="mad", sq=.90, flare=.15, feet=((.0,.0),)+((-.05,0.),)*5)
    if an=="windup":          # drops its horn at once, then one foreleg scrapes the ground, twice
        D = shots([(0.,K()),(.12,K(p=(.03,0.,.33),rot=(0,3,0),hd=(0,-14,0),sq=1.05,face="mad")),(.40,{**WE,"p":(-.17,0.,.235),"rot":(0,-11,0),"hd":(0,35,0),"sq":.86}),(.56,WE),(1.,WE)],n)
        for i,d in enumerate(D):
            u = (i+1)/n; j = shiver(i,n,.5,.008); d["p"] = (d["p"][0]-.5*abs(j),j,d["p"][2])
            if u>.35: q = 2*math.pi*(u-.35)/.325; d["feet"] = ((.02+.13*math.cos(q),.11*max(0,math.sin(q))),)+tuple(d["feet"][1:]); d["rot"] = (2.2*math.sin(q),d["rot"][1],0)
        return D
    if an=="attack":          # a loop: the game shows it for as long as the charge lasts
        return [K(p=(.08,0.,.315+.045*math.sin(2*w)), rot=(3*math.cos(w),5+4*math.sin(2*w+.8),0), hd=(-2*math.cos(w),25-4*math.sin(2*w+.2),2*math.sin(w)), face="mad", sq=1+.05*math.sin(2*w+.3), hx=.04, feet=tri(w,.24,.17)) for w in T]
    if an=="dazed": return [K(p=(.012*math.sin(w),.02*math.cos(w),.225+.010*math.sin(2*w)), rot=(7*math.cos(w),-3+2*math.sin(w),0), hd=(12*math.cos(w-.6),10+4*math.sin(2*w),14*math.sin(w-.2)), face="dazed", sq=.90+.02*math.sin(2*w), flare=.45, stars=1.5708*i/n) for i,w in enumerate(T)]
    return [K(p=(-.10-.02*math.cos(w),.012*math.sin(w),.36+.015*math.cos(w)), rot=(6+4*math.sin(w),-16-3*math.cos(w),0), hd=(-3*math.sin(w),-20-5*math.cos(w),8), face="mad", sq=.90+.03*math.sin(w), feet=((.0,.14+.02*math.cos(w)),(0.,0.),(0.,0.),(.0,.10-.02*math.cos(w)),(0.,0.),(0.,0.))) for w in T]
_p = animator(build,frames,("windup",),spring,{"walk":1/22,"windup":.08,"attack":1/24}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
A = [("idle",18,15),("walk",16,22),("windup",10,15),("attack",10,24),("dazed",16,15),("hurt",4,20)]; a = args()
render_char("beetle", pose, A, 500,430,280,.60, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
