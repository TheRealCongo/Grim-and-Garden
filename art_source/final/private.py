"""Private: a button mushroom in a mouldy red coat, under a shako made for somebody bigger."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world3 import *
setup(16); bank_w3(); extra3()
mat("but","#ecdcb4","#bfa582",var=.55,ns=3.5,hatch=.3,spots=("#a98a62",5,.64)); mat("gil","#b98f74","#84604f",stripe=(36,.35,"#6f4c40")); mat("stm","#efe3c2","#c6b08c",var=.45,ns=4,hatch=.2); mat("bootm","#4b4152","#322a3b",var=.4,gloss=.35); mat("trs","#e0d3b0","#b5a27e",var=.5,ns=5,spots=("#8f8a5c",6,.64)); mat("glv","#efe4c6","#c3af8c",var=.4)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); mat("lid","#c9a681","#a07e62"); mat("mouth","#5a2433",hatch=0,edge=0)
BP=[(0,-.02),(.150,-.02),(.178,.03),(.168,.12),(.158,.20),(.135,.27),(.09,.31),(0,.31)]
rz=lambda z: np.interp(z,[p[1] for p in BP[1:7]],[p[0] for p in BP[1:7]])
def on(a,z,l=0.): r=rz(z)+l; return arr([r*math.cos(a),r*math.sin(a),z])
def body():
    g=[lathe(BP,"coat",26,.03,4,3),sheet(lambda U,V:((rz(.02)+.012+.05*U)*np.cos(lerp(1.0,5.28,V)),(rz(.02)+.012+.05*U)*np.sin(lerp(1.0,5.28,V)),.03-U*(.11+.02*np.sin(V*30))),"coat",7,31,.016,.9),lathe([(.092,.285),(.122,.290),(.118,.335),(.088,.340)],"belt",20,.03,2)]
    for s in (1,-1): g.append(tube([on(s*lerp(.62,-.62,t),lerp(.285,.03,t),.012) for t in np.linspace(0,1,7)]+[on(-s*lerp(.62,2.52,t),lerp(.03,.285,t),.012) for t in np.linspace(.12,1,8)],.017,"belt",7,3,.75,flat=1.))
    return gsum(g+[ball((.012,.028,.030),"brs",9,7,0,ink=.8).x(on(0,.155,.022)),stroke([on(-.42,.08,.006),on(-.34,.04,.006)],.005),leaf(.055,.055,"strawm",0,.1,.008,[1,1,1,1],4,4,ink=.8).x(on(.62,.06,.012),(90,0,120))]+[ball(.013,"brs",7,6,0,ink=.6).x(on(s*.16,z,.008)) for s in (1,-1) for z in (.05,.24)])
BODY=body()
HR=.150
def fp(y,z,l=0.): return arr([math.sqrt(max(HR*HR-y*y-(z*.95)**2,.0004))+l,y,z])
def face(k):
    g=[ball((.010,.028,.018),"blushm",8,6,0,ink=0).x(fp(s*.105,-.045,.0),(0,0,s*45)) for s in (1,-1)]
    for s,R in ((1,.066),(-1,.054)):
        c=fp(s*.066,.012,-.012); d=(1,s*.22,.20); g.append(eyeball(c,d,R,(.0001 if s>0 else .16) if k=="ouch" else .30))
        if k=="ouch" and s>0: F=frame_z(c,d); g.append(tube([xf(F,[(.045*t*math.cos(t*11),.045*t*math.sin(t*11),.060)])[0] for t in np.linspace(.1,1,14)],.0065,"pupil",5,2,0.))
        if k!="ouch": g.append(lidcap(c,d,R,s*{"mad":26,"shut":0}.get(k,-10),{"mad":.36,"half":.58,"shut":.95}.get(k,.22),"lid"))
    if k in ("calm","half","shut"): g.append(stroke([fp(y,-.072+.010*math.sin(y*70),.004) for y in np.linspace(-.036,.036,6)],.007))
    else: g.append(maw(fp,.050 if k=="mad" else .036,lambda t:-.050-.010*t*t,lambda t:-.108+.035*t*t,nt=2 if k=="mad" else 0,nb=0,L=.022,tw=.012,teeth="eye"))
    return gsum(g)
mat("blushm","#dda184",hatch=0,edge=0)
FACE={k:face(k) for k in ("calm","mad","ouch","half","shut")}
def headgeo():
    g=[ball((HR,HR,HR*1.02),"stm",18,12,.03,3)]; pr=[(0,.080),(.14,.075),(.235,.045),(.285,.060),(.298,.105),(.262,.180),(.16,.240),(0,.258)]
    c=lathe(pr,"but",28,.035,5,3); z=c.v[:,2]; r=np.hypot(c.v[:,0],c.v[:,1]); c.m=["gil" if u else "but" for u in (z[c.f].mean(1)<.075)&(r[c.f].mean(1)<.245)]; g.append(c.x((-.030,0,-.002),(0,-12,0)))
    return gsum(g+[stroke([(.10,.10,.225),(.13,.12,.195),(.12,.15,.175)],.005),stroke([(-.17,-.10,.19),(-.20,-.08,.15)],.005)])
HEAD=headgeo(); HAT=shako(1.52); RIF=rifle(.86); FIST=ball((.048,.044,.046),"glv",11,8,.05,2)
def BOOT(): return gsum([lathe([(0,.03),(.052,.03),(.050,.10),(.056,.125),(.042,.130),(0,.125)],"bootm",14,.03),ball((.082,.054,.040),"bootm",13,8,.03).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.026)],-1)).x((.028,0,.026))])
BOOTG=BOOT()
def build(z=.24,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),hat=(0,-7,0),hatz=0.,face="calm",feet=((0,.075,0,0),(0,-.075,0,0)),gun=((.10,-.17,.0),(0,0,1),(1,0,0)),grip=(.17,.38),lh=(.03,.225,.03),gl=0.):
    """gun: butt position in body space, direction, side towards; grip: hand places along the gun; gl: 1 = left hand holds it too, 0 = it hangs at lh"""
    w=1/math.sqrt(sq); B=M((x,0,z),rot); S_=B@M(sc=(w,w,sq)); I=np.eye(4); H=B@M((.015,0,.445*sq),arr(hd)+arr((0,-6,0))); out=[(BODY,S_),(HEAD,H),(FACE[face],H),(HAT,H@M((-.050,0,.222+hatz),hat))]
    p,d,r=gun; d=arr(d)/np.linalg.norm(d); G=B@frame_z(p,d,r); out.append((RIF,G))
    hands={-1:arr(p)+d*grip[0],1:lerp(arr(lh),arr(p)+d*grip[1],gl)}
    for s in (1,-1):
        sh=xf(S_,[(.0,s*.135,.235)])[0]; h=xf(B,[hands[s]])[0]; e=ik(sh,h,.145,.145,(-.4,s*.9,-.5)); u=(h-e)/max(np.linalg.norm(h-e),1e-6); out+=[(tube([sh,lerp(sh,e,.55),e,lerp(e,h,.5),h-u*.035],[.062,.058,.054,.052,.056],"coat",10,3,1.),I),(tube([h-u*.058,h-u*.022],[.062,.064],"belt",10,1,.9),I),(FIST,M(h+u*.012))]
        fx,fy,fz,fr=feet[0 if s>0 else 1]; ft=arr([x*0+fx,fy,fz]); hp=xf(S_,[(.0,s*.075,.02)])[0]; R=M(ft,(0,fr,s*8)); an=xf(R,[(0,0,.11)])[0]; k=ik(hp,an,.12,.12,(1,0,.2)); out+=[(tube([hp,k,an],[.066,.058,.050],"trs",9,3,1.),I),(BOOTG,R)]
    G2=M(sc=(1.08,1.08,1.08)); return [(g,G2@m) for g,m in out]
SH=((.075,-.165,.02),(.08,-.12,1),(1,-.2,0))           # shouldered
REST = dict(z=.235, x=0., rot=(0.,0.,0.), sq=1., hd=(0.,0.,0.), hat=(0.,-7.,0.), hatz=0., face="calm", feet=((0.,.075,0.,0.),(0.,-.075,0.,0.)), gun=SH, grip=(.17,.38), lh=(.03,.225,.03), gl=0.)
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def cl(v,a): return float(np.clip(v,-a,a))
def spring(D, dt, loop):          # the shako is far too big: it stays behind, tips over his eyes, hops
    a = lag(D,lambda d:d["rot"][1]+130*d["x"],dt,2.8,.20,loop); b = lag(D,lambda d:d["rot"][0]+.5*d["hd"][0],dt,2.8,.22,loop); c = lag(D,lambda d:d["z"]+.35*d["sq"],dt,3.6,.20,loop)
    for d,x,y,z in zip(D,a,b,c): d["hat"] = (d["hat"][0]-.8*cl(y,14),d["hat"][1]-.7*cl(x,26)+55*cl(z,.12),d["hat"][2]); d["hatz"] = max(0.,d["hatz"]-.9*cl(z,.10))
    if not loop: ease_out(D,"hat",REST["hat"],3); ease_out(D,"hatz",0.,3)
def stride(p, L=.13, up=.13, fold=28., heel=10.):
    ft = []
    for s_ in (1,-1): q = p+(0 if s_>0 else math.pi); u = max(0,math.sin(q)); ft.append((L*math.cos(q),s_*.075,up*u,-fold*u+heel*max(0,-math.cos(q))))
    return tuple(ft)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle":            # stands to attention, more or less; the hat slowly slides and he nods it back
        return [K(z=.235+.006*breath(w), sq=1+.05*breath(w), hd=(4*math.sin(w-.5),1.5*breath(w),6*math.sin(w-.9)), hat=(5*math.sin(w-1.2),-7+3*math.sin(w-1.5),0), face=lids(i) or "calm", lh=(.03,.225,.03+.008*breath(w))) for i,w in enumerate(T)]
    if an=="walk":            # stiff high-kneed drill step
        return [K(z=.235+.038*abs(math.sin(w))**.85, rot=(3*math.cos(w),-4+1.5*math.cos(2*w),-5*math.cos(w)), sq=.955+.095*abs(math.sin(w-.12)), hd=(-3*math.cos(w),3,5*math.cos(w)), hat=(0,-7,0), feet=stride(w), lh=(-.16*math.cos(w),.20,.05+.06*max(0,-math.cos(w)))) for w in T]
    LEV = lambda x,y,z,a=.36,b=.27: ((x,y,z),(1.,a,b),(0.,-.3,1.))
    WE = K(z=.20, x=-.05, rot=(0,-9,0), sq=.92, hd=(0,6,10), hat=(0,-13,0), face="mad", feet=((.07,.09,0,0),(-.10,-.09,0,0)), gun=LEV(-.17,-.17,.17,.42,.36), grip=(.13,.40), gl=1.)
    if an=="windup":          # stamps, swings the musket down and draws it back
        D = shots([(0.,K()),(.12,K(z=.205,sq=.90,rot=(0,5,0),hd=(0,5,0),lh=(.09,.18,.10))),(.42,{**WE,"z":.215,"x":-.07,"sq":1.05,"rot":(0,-14,0),"gun":LEV(-.21,-.17,.19,.44,.40)}),(.62,WE),(1.,WE)],n)
        for i,d in enumerate(D): j = shiver(i,n,.5,.008); d["x"] += j; d["gun"] = ((d["gun"][0][0]+j,d["gun"][0][1],d["gun"][0][2]+j),)+tuple(d["gun"][1:]); d["face"] = "mad" if i>0 else "calm"; d["hd"] = (150*j,)+tuple(d["hd"][1:])
        return D
    if an=="attack":          # bayonet first, legs whirling, thrust at the end
        D = shots([(0.,WE),(.14,K(z=.26,x=.03,rot=(0,16,0),sq=1.10,hd=(0,-13,0),hat=(0,-14,0),gun=LEV(-.02,-.15,.17),grip=(.10,.37),gl=1.)),(.45,K(z=.27,x=.08,rot=(0,24,0),sq=1.06,hd=(0,-16,0),hat=(0,-14,0),gun=LEV(.04,-.15,.17),grip=(.10,.37),gl=1.)),(.62,K(z=.215,x=.11,rot=(0,27,0),sq=.88,hd=(0,-16,0),gun=LEV(.17,-.14,.17,.34,.22),grip=(.08,.33),gl=1.)),(.80,K(z=.25,x=.05,rot=(0,5,0),sq=1.05,hd=(0,-2,0),gun=((.08,-.17,.08),(.55,.12,.75),(.6,-.3,.45)),grip=(.14,.38),gl=.6)),(1.,K())],n)
        for i,d in enumerate(D):
            t_ = (i+1)/n; d["face"] = "mad" if i<8 else "calm"
            if t_<.65: f = stride(2*math.pi*1.6*t_+.6,.17,.10,30.,16.); d["feet"] = f
            elif t_<.95: d["feet"] = mixp(((.16,.085,0.,0.),(-.16,-.08,.02,22.)),REST["feet"],(t_-.65)/.35)
        return D
    return [K(z=.245+.012*math.cos(w), x=-.05-.015*math.cos(w), rot=(8+4*math.sin(w),-20-3*math.cos(w),6), sq=.88+.03*math.sin(w), hd=(8+5*math.sin(w),-10,-8), hat=(16+7*math.sin(w),-24-6*math.cos(w),10), hatz=.09+.02*math.cos(w), face="ouch", feet=((.07,.09,.05+.02*math.sin(w),-24),(-.04,-.09,0,0)), gun=((.06,-.24,.05),(.25,-.55,1),(1,0,0)), lh=(.16,.24,.26+.03*math.sin(w))) for w in T]
_p = animator(build,frames,spring=spring,dts={"walk":1/22,"windup":.045,"attack":.025}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,22),("windup",10,22),("attack",10,40),("hurt",4,20)]; a = args()
    render_char("private", pose, A, 440,390,270,.27, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
