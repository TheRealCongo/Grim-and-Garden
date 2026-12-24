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
        c=fp(s*.066,.012,-.012); d=(1,s*.22,.20); g.append(eyeball(c,d,R,{"calm":.30,"mad":.30,"ouch":.0001 if s>0 else .16}[k]))
        if k=="ouch" and s>0: F=frame_z(c,d); g.append(tube([xf(F,[(.045*t*math.cos(t*11),.045*t*math.sin(t*11),.060)])[0] for t in np.linspace(.1,1,14)],.0065,"pupil",5,2,0.))
        if k!="ouch": g.append(lidcap(c,d,R,s*(26 if k=="mad" else -10),.36 if k=="mad" else .22,"lid"))
    if k=="calm": g.append(stroke([fp(y,-.072+.010*math.sin(y*70),.004) for y in np.linspace(-.036,.036,6)],.007))
    else: g.append(maw(fp,.050 if k=="mad" else .036,lambda t:-.050-.010*t*t,lambda t:-.108+.035*t*t,nt=2 if k=="mad" else 0,nb=0,L=.022,tw=.012,teeth="eye"))
    return gsum(g)
mat("blushm","#dda184",hatch=0,edge=0)
FACE={k:face(k) for k in ("calm","mad","ouch")}
def headgeo():
    g=[ball((HR,HR,HR*1.02),"stm",18,12,.03,3)]; pr=[(0,.080),(.14,.075),(.235,.045),(.285,.060),(.298,.105),(.262,.180),(.16,.240),(0,.258)]
    c=lathe(pr,"but",28,.035,5,3); z=c.v[:,2]; r=np.hypot(c.v[:,0],c.v[:,1]); c.m=["gil" if u else "but" for u in (z[c.f].mean(1)<.075)&(r[c.f].mean(1)<.245)]; g.append(c.x((-.030,0,-.002),(0,-12,0)))
    return gsum(g+[stroke([(.10,.10,.225),(.13,.12,.195),(.12,.15,.175)],.005),stroke([(-.17,-.10,.19),(-.20,-.08,.15)],.005)])
HEAD=headgeo(); HAT=shako(1.52); RIF=rifle(.86); FIST=ball((.048,.044,.046),"glv",11,8,.05,2)
def BOOT(): return gsum([lathe([(0,.03),(.052,.03),(.050,.10),(.056,.125),(.042,.130),(0,.125)],"bootm",14,.03),ball((.082,.054,.040),"bootm",13,8,.03).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.026)],-1)).x((.028,0,.026))])
BOOTG=BOOT()
def build(z=.24,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),hat=(0,-7,0),hatz=0.,face="calm",feet=((0,.075,0,0),(0,-.075,0,0)),gun=((.10,-.17,.0),(0,0,1),(1,0,0)),grip=(.17,None),lh=None,rh=None):
    """gun: butt position in body space, direction, side towards; grip: hand places along the gun"""
    w=1/math.sqrt(sq); B=M((x,0,z),rot); S_=B@M(sc=(w,w,sq)); I=np.eye(4); H=B@M((.015,0,.445*sq),arr(hd)+arr((0,-6,0))); out=[(BODY,S_),(HEAD,H),(FACE[face],H),(HAT,H@M((-.050,0,.222+hatz),hat))]
    p,d,r=gun; d=arr(d)/np.linalg.norm(d); G=B@frame_z(p,d,r); out.append((RIF,G))
    hands={-1:arr(p)+d*grip[0]+arr([0,0,0]) if grip[0] is not None else arr(rh),1:arr(p)+d*grip[1] if grip[1] is not None else (arr(lh) if lh is not None else arr([.03,.225,.03]))}
    for s in (1,-1):
        sh=xf(S_,[(.0,s*.135,.235)])[0]; h=xf(B,[hands[s]])[0]; e=ik(sh,h,.145,.145,(-.4,s*.9,-.5)); u=(h-e)/max(np.linalg.norm(h-e),1e-6); out+=[(tube([sh,lerp(sh,e,.55),e,lerp(e,h,.5),h-u*.035],[.062,.058,.054,.052,.056],"coat",10,3,1.),I),(tube([h-u*.058,h-u*.022],[.062,.064],"belt",10,1,.9),I),(FIST,M(h+u*.012))]
        fx,fy,fz,fr=feet[0 if s>0 else 1]; ft=arr([x*0+fx,fy,fz]); hp=xf(S_,[(.0,s*.075,.02)])[0]; R=M(ft,(0,fr,s*8)); an=xf(R,[(0,0,.11)])[0]; k=ik(hp,an,.12,.12,(1,0,.2)); out+=[(tube([hp,k,an],[.066,.058,.050],"trs",9,3,1.),I),(BOOTG,R)]
    G2=M(sc=(1.08,1.08,1.08)); return [(g,G2@m) for g,m in out]
SH=((.075,-.165,.02),(.08,-.12,1),(1,-.2,0))           # shouldered
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w)
    if an=="idle": return build(z=.235+.006*s,sq=1+.05*s,hd=(4*c,0,3*c),hat=(5*s,-7+3*c,0),gun=SH)
    if an=="walk":           # stiff high-kneed drill step
        ft=[]
        for s_ in (1,-1): p=w+(0 if s_>0 else math.pi); u=max(0,math.sin(p)); ft.append((.13*math.cos(p),s_*.075,.13*u,-28*u+10*max(0,-math.cos(p))))
        b=abs(s); return build(z=.235+.035*b,rot=(3*c,-4,-5*c),sq=.96+.09*b,hd=(-3*c,3,5*c),hat=(-7*c,-9+7*math.cos(2*w+1),0),hatz=.02*b,feet=ft,gun=SH,lh=(.16*-c,.20,.05+.06*max(0,-c)))
    if an=="windup": k=(.4,.85,1.)[i]; return build(z=.235-.035*k,x=-.05*k,rot=(0,-9*k,(0,0,4)[i]),sq=1-.08*k,hd=(0,6*k,10*k),hat=(0,-7-8*k,0),face="mad",feet=((.07*k,.09,0,0),(-.10*k,-.09,0,0)),gun=(lerp(arr((.02,-.20,.02)),arr((-.17,-.17,.17)),k),lerp(arr((.3,.0,.9)),arr((1,.42,.36)),k),(0,-.3,1)),grip=(.13,.40 if i else .34))
    if an=="attack":
        q=(1,-1,1)[i]; f=(((.15,.08,.05,-14),(-.17,-.08,.07,34)),((-.17,.08,.09,38),(.13,-.08,.03,-10)),((.10,.08,.0,0),(-.13,-.08,.02,16)))[i]
        return build(z=(.265,.285,.235)[i],x=(.06,.09,.08)[i],rot=(3*q,(20,24,15)[i],0),sq=(1.06,1.08,.95)[i],hd=(0,-15,-3*q),hat=(4*q,(-20,-25,-8)[i],0),hatz=(.02,.04,0)[i],face="mad",feet=f,gun=((.03,-.15,.17),(1,.36,.27),(0,-.3,1)),grip=(.10,.37))
    return build(z=.245,x=-.05,rot=(8,-20,6),sq=.88,hd=(8,-10,-8),hat=(16,-24,10),hatz=.09,face="ouch",feet=((.07,.09,.05,-24),(-.04,-.09,0,0)),gun=((.06,-.24,.05),(.25,-.55,1),(1,0,0)),lh=(.16,.24,.26))
if __name__=="__main__":
    A=[("idle",4,6),("walk",6,11),("windup",3,8),("attack",3,14),("hurt",1,8)]; a=args()
    render_char("private",pose,A,380,330,230,.27,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
