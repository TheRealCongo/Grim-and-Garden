"""General "Iron-Spore" Morell: a bloated morel in a mouldy dress uniform. Iron cap with a red crest over a soft honeycomb head, a brass trumpet for a right arm."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world3 import *
setup(16); bank_w3(); extra3()
mat("gcoat","#647d64","#404f41",var=.5,ns=4,hatch=.35,spots=("#93a266",5,.655)); mat("gvest","#e6d8b2","#b7a27c",var=.45,ns=4,hatch=.25,spots=("#a3a566",7,.66)); mat("comb","#dcb56e","#a87a48",var=.55,ns=4,hatch=0); mat("pit","#7a5039","#523530",var=.4,ns=5,hatch=0); mat("stm","#ecdfbd","#bda484",var=.5,ns=4,hatch=.25); mat("bootm","#43394a","#2c2534",var=.4,gloss=.4); mat("trs","#ddd0ac","#ac9876",var=.5,ns=5,spots=("#8f8a5c",6,.64)); mat("glv","#efe4c6","#c3af8c",var=.4)
mat("mould","#b9b7c6","#848299",var=.55,ns=8,hatch=.35); mat("crest","#c24a45","#7f2f3b",var=.5,ns=7,stripe=(13,.25,"#6d2735")); mat("sashr","#b8433f","#7c2c38",var=.5,ns=5); mat("ribA","#4f6fa0","#354a72",var=.4); mat("ribB","#c98a3a","#8f5e2c",var=.4)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); mat("lid","#c9ac86","#957a60"); mat("mouth","#5a2433",hatch=0,edge=0); mat("teeth","#efe2b8","#c9b283",hatch=0,flatlit=.5); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("smoke","#b9adb4","#857a88",var=.55,ns=3,hatch=.2,edge=.8); mat("spore","#d5da7c","#a3b355",emit=.2,hatch=0,edge=.6,var=.6,ns=3); mat("tear","#9fd0d8","#6fa3b8",hatch=0,gloss=.6); mat("bruise","#a56a78",hatch=0,edge=0,var=.5)
TP=[(0,-.05),(.30,-.05),(.42,.03),(.500,.19),(.505,.36),(.450,.54),(.400,.70),(.330,.82),(.20,.90),(0,.90)]
tr=lambda z: np.interp(z,[p[1] for p in TP[1:9]],[p[0] for p in TP[1:9]])
bel=lambda z,ca: 1+.13*np.exp(-((z-.26)/.21)**2)*np.maximum(ca,0)
def on(a,z,l=0.): r=tr(z)+l; return arr([r*.92*float(bel(z,math.cos(a)))*math.cos(a),r*math.sin(a),z])
def surf(a0,a1,z0,z1,m,l,th=.018,nu=9,nv=13):
    def fn(U,V): q=np.array([[on(a,z,l) for a,z in zip(r1,r2)] for r1,r2 in zip(lerp(a0,a1,V)+0*U,lerp(z0,z1,U)+0*V)]); return q[...,0],q[...,1],q[...,2]
    return sheet(fn,m,nu,nv,th,.9)
def medal(k,p,a):
    F=frame_z(p,(math.cos(a),math.sin(a),.12)); m=("ribA","sashr","ribB","ribA","sashr")[k%5]; g=[box((.075,.052,.012),m,.004,ink=.7).x((-.030,0,.012),(0,0,0))]
    if k%2: g+=[ball((.036,.036,.012),"brs",12,8,0,ink=.8).x((.032,0,.018))]
    else: g+=[ball((.024,.024,.014),"brs",10,8,0,ink=.7).x((.032,0,.018))]+[tube([(.032,0,.016),(.032+.050*math.cos(b),.050*math.sin(b),.016)],[.018,.003],"brs",6,1,.8) for b in np.linspace(0,6.283,6)[:-1]]
    return gsum(g).x(m=F)
def torso():
    def puff(v): a=np.arctan2(v[:,1],v[:,0]); v[:,0]*=bel(v[:,2],np.cos(a)); return v
    g=[lathe(TP,"gcoat",34,.02,5,3,ell=(.92,1)).d(puff),surf(-.62,.62,-.02,.60,"gvest",.010,nu=11,nv=15)]
    for s in (1,-1): g+=[tube([on(s*lerp(.66,.60,t),lerp(-.02,.60,t),.020) for t in np.linspace(0,1,8)]+[on(s*lerp(.60,.20,t),lerp(.60,.80,t),.016) for t in (.4,.8,1.)],.026,"brs",8,3,.85,flat=1.)]
    zs=(.06,.17,.28,.40,.52); g+=[ball(.026,"brs",9,7,0,ink=.7).x(on(s*.17,z,.030)) for s in (1,-1) for k,z in enumerate(zs) if not (k==2 and s>0)]+[stroke([on(.17,.28,.016),on(.19,.26,.018),on(.17,.235,.018),on(.20,.215,.018)],.006)]          # one button could not take it any more
    g+=[stroke([on(-.13,z,.016),on(0,z-.014,.018),on(.13,z,.016)],.006) for z in zs]+[stroke([on(s*.30,.31+.04*s,.016),on(s*.42,.33,.016),on(s*.52,.31,.016)],.006) for s in (1,-1)]
    # tails: two long coat tails behind, short skirt at the sides
    for s in (1,-1): g.append(sheet(lambda U,V,s=s:((tr(.02)+.016+.16*U*(1-.3*U))*.94*np.cos(s*lerp(1.25,3.02,V)),(tr(.02)+.016+.10*U)*np.sin(s*lerp(1.25,3.02,V)),.05-U*lerp(.13,.40,V**1.3)-.02*U*np.sin(V*21)),"gcoat",10,17,.022,1.))
    for s in (1,-1): g+=[tube([((tr(.02)+.018+.16*u*(1-.3*u))*.94*math.cos(s*3.02),(tr(.02)+.018+.10*u)*math.sin(s*3.02),.05-u*.40) for u in np.linspace(0,1,6)],.012,"brs",6,2,.7),ball(.026,"brs",9,7,0,ink=.7).x(on(s*2.85,.10,.022))]
    g+=[tube([on(lerp(-1.05,.95,t),lerp(.70,.05,t),.026) for t in np.linspace(0,1,11)]+[on(lerp(.95,3.0,t),lerp(.05,.32,t),.024) for t in np.linspace(.12,1,9)]+[on(lerp(-3.28,-1.15,t),lerp(.32,.70,t),.024) for t in np.linspace(.1,.9,8)],.046,"sashr",8,2,.9,flat=1.)]
    g+=[ball((.050,.052,.030),"sashr",11,8,.06,ink=.9).x(m=frame_z(on(.98,.045,.046),(math.cos(.98),math.sin(.98),0)))]+[tube([on(.98,.03,.05),on(.98+d,-.06,.085),on(.98+d*1.6,-.16,.085)],[.034,.038,.030],"sashr",7,3,.85,flat=1.) for d in (.05,-.08)]
    g+=[medal(k,on(a,z,.026),a) for k,(a,z) in enumerate(((.78,.60),(1.02,.585),(1.26,.58),(.90,.475),(1.16,.465)))]          # far too many medals
    g+=[tube([on(a,z,.022) for a,z in ((-1.45,.64),(-1.0,.50),(-.72,.56),(-.55,.68))],.014,"brs",6,4,.8),tube([on(a,z,.022) for a,z in ((-1.45,.62),(-1.05,.43),(-.72,.50),(-.55,.66))],.012,"brs",6,4,.8)]          # aiguillette
    g+=[lathe([(.215,.845),(.262,.855),(.262,.955),(.205,.970)],"sashr",24,.02,2),tube([(.258*math.cos(a),.262*math.sin(a),.960) for a in np.linspace(0,6.283,25)[:-1]],.016,"brs",7,1,.8,closed=True)]
    g+=[ball((.05,.045,.016),"mould",11,7,.14,3,.6).x(m=frame_z(on(a,z,.004),(math.cos(a),math.sin(a),0))) for a,z in ((2.3,.52),(-2.2,.30),(-1.7,.12),(2.75,.66))]
    return gsum(g)
TOR=torso()
EP=gsum([ball((.165,.180,.055),"brs",18,10,.03,3),tube([(.120*math.cos(a),.130*math.sin(a),.032) for a in np.linspace(0,6.283,19)[:-1]],.014,"brs",6,1,.6,closed=True)]+[tube([(.145*math.cos(a),.160*math.sin(a),-.012),(.180*math.cos(a),.195*math.sin(a),-.105)],[.021,.016],"brs",6,1,.8) for a in np.linspace(0,6.283,19)[:-1]])
# ---- head
HR=.235
def fp(y,z,l=0.): return arr([math.sqrt(max(HR*HR-y*y-(z*.55)**2,.0008))+l,y,z])
def face(k):
    g=[]; shut=k in ("solemn","shut")
    for s,R in ((1,.076),(-1,.068)):
        c=fp(s*.100,.062,-.022); d=(1,s*.24,.20); g.append(eyeball(c,d,R,.0001 if k=="dazed" else {"roar":.20,"blow":.22,"hurt":.15}.get(k,.29)))
        if k=="dazed": F=frame_z(c,d); g.append(tube([xf(F,[(R*.68*t*math.cos(t*12),R*.68*t*math.sin(t*12),R*.93)])[0] for t in np.linspace(.08,1,16)],.0085,"pupil",5,2,0.))
        else: g.append(lidcap(c,d,R,s*(0 if shut else {"half":12,"hurt":-10,"blow":-6}.get(k,24)),.95 if shut else {"calm":.42,"half":.68}.get(k,.27),"lid"))
        u={"blow":.030,"hurt":.040,"dazed":.030,"solemn":.026}.get(k,0.); t=.035 if k in ("blow","hurt","dazed","solemn") else 0.
        for j in range(4): q=j/3.; p=fp(s*lerp(.030,.185,q),.150+u+.018*math.sin(q*3)-(0 if t else .030*(1-q))-t*q,.022); g.append(tube([p,p+arr([.030,s*.020,.030]),p+arr([.045,s*.050,.040])],[.026,.020,.002],"mould",7,3,.7))          # brows of mould
    F=frame_z(fp(.100,.062,.030),(1,.24,.20)); g+=[tube([xf(F,[(.080*math.cos(a),.080*math.sin(a),.012)])[0] for a in np.linspace(0,6.283,21)[:-1]],.010,"brs",6,1,.8,closed=True),tube([xf(F,[(.080,.030,.012)])[0],fp(.200,-.06,.03),fp(.205,-.17,.02)],.005,"brs",5,4,.5)]          # monocle on a chain
    r=np.random.RandomState(4)
    for s in (1,-1):          # whiskers of mould: pointed tufts sweeping out from the cheeks, the chin is bare
        for j in range(13):
            q=j/12.; p=fp(s*lerp(.205,.128,q)*r.uniform(.92,1.03),lerp(.05,-.205,q),-.006); L=lerp(.09,.15,math.sin(q*3.0))*r.uniform(.85,1.15); d=arr([.18+.35*q,s*(1.05-.55*q),-.35-.75*q]); d/=np.linalg.norm(d); g.append(tube([p,p+d*L*.55,p+d*L+arr([0,s*.012,.030])],[.036,.030,.003],"mould",7,3,.75))
    if k=="roar": g.append(maw(fp,.092,lambda t:-.055-.010*t*t,lambda t:-.195+.07*t*t,nt=4,nb=3,L=.036,tw=.018))
    elif k in ("hurt","dazed"): g.append(maw(fp,.060,lambda t:-.075,lambda t:-.150+.04*t*t,nt=2,nb=0,L=.028,tw=.016))
    elif k=="blow": g+=[tube([fp(0,-.095,.0),fp(0,-.098,.085)],[.018,.020],"brs",8,1,.9),lathe([(0,-.028),(.040,-.028),(.040,.028),(0,.028)],"brs",16,.01).x(fp(0,-.112,.125),(90,0,0))]+[ball((.040,.046,.040),"stm",11,8,.02,ink=.7).x(fp(s*.098,-.085,-.012)) for s in (1,-1)]
    else: g+=[stroke([fp(y,-.095-2.2*y*y,.005) for y in np.linspace(-.075,.075,8)],.010),stroke([fp(-.03,-.150,.005),fp(0,-.156,.005),fp(.03,-.150,.005)],.007)]
    if k=="solemn": g.append(ball((.013,.015,.024),"tear",9,7,0,ink=.6).x(fp(-.115,-.010,.012)))
    return gsum(g)
_fc={}
def FACE(k):
    if k not in _fc: _fc[k]=face(k)
    return _fc[k]
STEM=gsum([ball((HR,HR,.40),"stm",24,17,.03,3)]+[stroke([fp(s*.215,.02,.004),fp(s*.222,-.06,.004),fp(s*.205,-.14,.004)],.006) for s in (1,-1)]+[(lambda a,q:tube([(HR*.98*math.cos(a),HR*.98*math.sin(a),q),((HR+.05)*math.cos(a),(HR+.05)*math.sin(a),q-.07),((HR+.075)*math.cos(a+.1),(HR+.075)*math.sin(a+.1),q-.17)],[.034,.030,.003],"mould",7,3,.75))(math.pi+(j-5)*.27,.13-.05*(j%2)) for j in range(11)])
CP=[(.18,.02),(.240,-.005),(.290,.015),(.318,.09),(.315,.21),(.276,.36),(.205,.50),(.110,.605),(0,.635)]
def combg(bx,by):
    """the bare head: deep soft honeycomb, bends like a jelly"""
    g=lathe(CP,"comb",150,.012,3,13); z=g.v[:,2].copy(); a=np.arctan2(g.v[:,1],g.v[:,0]); r=np.hypot(g.v[:,0],g.v[:,1]); rows=3.7; n=9; q=np.clip((z+.01)/.60,0,1)*rows; row=np.floor(q); u=(q-row)*2-1; b=(a/(2*math.pi)*n+.5*(row%2)+.06*np.sin(row*3+a*2))%1*2-1
    d=(np.abs(u)**2.6+np.abs(b)**2.6)**(1/2.6); w=np.clip((.84-d)/.16,0,1); w=w*w*(3-2*w)*np.clip((z-.012)/.03,0,1)*np.clip((.565-z)/.05,0,1); k=1-.24*w*np.clip(r/.2,0,1); g.v[:,0]*=k; g.v[:,1]*=k
    g.m=["pit" if v>.55 else "comb" for v in w[g.f].mean(1)]; g=gsum([g,ball((.012,.060,.045),"bruise",12,8,.1,ink=0).x((.300,.05,.30),(0,-10,8))])
    def bend(v): h=np.clip(v[:,2]/.6,0,1.1)**1.7; v[:,0]+=bx*h; v[:,1]+=by*h; v[:,2]-=.35*(bx*bx+by*by)*h; return v
    return g.d(bend)
_cb={}
def COMB(bx=0.,by=0.):
    k=(round(bx/.02)*.02,round(by/.02)*.02)
    if k not in _cb: _cb[k]=combg(*k)
    return _cb[k]
IP=[(.345,.015),(.400,-.030),(.478,-.045),(.500,-.020),(.480,.020),(.400,.060),(.385,.12),(.388,.24),(.345,.39),(.225,.505),(.08,.555),(0,.560)]
def ironcap():
    dome=lambda z:float(np.interp(z,[p[1] for p in IP[5:]],[p[0] for p in IP[5:]])); q=spline([(a,b,0) for a,b in IP[4:]],6)[:, :2]; ang=np.arctan2(q[:,1]-.12,q[:,0]); R=lambda t:(float(np.interp(t,ang,q[:,0])),float(np.interp(t,ang,q[:,1])))
    g=[lathe(IP,"irn",40,.012,3,3),lathe([(.37,.02),(.30,.20),(0,.30)],"irnd",24,0,ink=0),lathe([(.392,.070),(.412,.076),(.414,.128),(.394,.134)],"brs",40,.01)]
    g+=[ball(.020,"brs",7,5,0,ink=.6).x((.492*math.cos(a),.492*math.sin(a),.012)) for a in np.linspace(0,6.283,17)[:-1]]
    for a in (math.pi/2,-math.pi/2): g+=[tube([(R(t)[0]*1.012*math.cos(a),R(t)[0]*1.012*math.sin(a),R(t)[1]+.004) for t in np.linspace(.03,1.45,9)],.024,"irnd",7,2,.8,flat=1.)]+[ball(.013,"irn",6,5,0,ink=.6).x((R(t)[0]*1.04*math.cos(a),R(t)[0]*1.04*math.sin(a),R(t)[1]+.012)) for t in (.12,.5,.9)]
    def cr(U,V):          # the crest: a stiff red brush from brow to neck
        t=lerp(.20,math.pi-.02,V); tt=np.minimum(t,math.pi-t); x=np.interp(tt,ang,q[:,0])*np.where(t>math.pi/2,-1,1); z=np.interp(tt,ang,q[:,1]); h=(.045+U*(.150+.045*np.sin(V*math.pi))*(1+.10*np.sin(V*75)*U)); return x+h*np.cos(t)-.05*U*U*V,0*x+.010*np.sin(V*40)*U,z+h*np.sin(t)
    g+=[sheet(cr,"crest",7,61,.075,1.),tube([(R(min(t,math.pi-t))[0]*(1 if t<math.pi/2 else -1)*1.01+.012*math.cos(t),0,R(min(t,math.pi-t))[1]+.014*math.sin(t)) for t in np.linspace(.20,math.pi-.05,17)],.050,"brs",8,1,.9)]
    g+=[ball((.020,.075,.078),"brs",14,10,.03,2,.9).x((.392,0,.175),(0,4,0)),ball((.012,.040,.030),"sashr",10,8,0,ink=.6).x((.411,0,.190)),ball((.010,.018,.030),"belt",8,7,0,ink=.5).x((.412,0,.150))]          # badge: a toadstool
    g+=[stroke([(.372*math.cos(a),.372*math.sin(a),.30+.03*j) for j,a in enumerate((-.75,-.68,-.74,-.66))],.008),ball((.050,.012,.040),"rubber",11,8,.12,ink=0).x((.265,.262,.24),(0,0,45))]
    return gsum(g)
IRON=ironcap()
# ---- trumpet arm, elbow at the origin, bell along +Z
def trumpet():
    prof=[(.066,.02),(.064,.20),(.068,.36),(.086,.50),(.125,.62),(.195,.71),(.290,.765),(.345,.780)]; q=spline([(a,b,0) for a,b in prof],4)[:, :2]; T_=np.linspace(0,1,len(q))
    def bell(U,V): a=V*6.2832; r=np.interp(U,T_,q[:,0]); z=np.interp(U,T_,q[:,1]); w=np.clip((r-.11)/.23,0,1); r=r*(1+.055*w*np.cos(a*9)); return r*np.cos(a),r*np.sin(a),z+.014*w*np.cos(a*9)
    g=[sheet(bell,"brs",24,73,.014,1.,back="brsd"),tube([(.345*(1+.055*math.cos(a*9))*math.cos(a),.345*(1+.055*math.cos(a*9))*math.sin(a),.780+.014*math.cos(a*9)) for a in np.linspace(0,6.283,73)[:-1]],.015,"brs",7,1,.9,closed=True),ball((.075,.075,.03),"hole",12,8,0,ink=0).x((0,0,.50))]
    g+=[tube([(-.030,.0,.10),(-.13,0,.08),(-.185,0,.16),(-.185,0,.42),(-.13,0,.50),(-.05,0,.48)],.034,"brs",9,5,1.),tube([(-.05,.0,.17),(-.10,.03,.20),(-.10,.03,.38),(-.05,0,.42)],.024,"brs",8,4,.9)]          # the wound tube
    for k in range(3): z=.18+k*.105; g+=[lathe([(0,-.085),(.038,-.085),(.038,.10),(0,.10)],"brs",14,.01).x((.0,.095,z),(90,0,0)),tube([(0,.17,z),(0,.225,z)],.012,"irn",7,1,.8),ball((.030,.014,.030),"belt",11,7,0,ink=.8).x((0,.235,z))]          # valves
    g+=[lathe([(r-.004,z-.020),(r+.016,z-.016),(r+.016,z+.016),(r-.004,z+.020)],"band",22,.01) for r,z in ((.068,.06),(.074,.42),(.128,.615))]
    return gsum(g+[tube([(.06*math.cos(a),.06*math.sin(a),.52),(.13*math.cos(a+.2),.13*math.sin(a+.2),.62),(.19*math.cos(a+.3),.19*math.sin(a+.3),.72)],[.012,.010,.022],"spore",7,3,.7) for a in (.6,2.1,3.7,5.2)])
TRU=trumpet()
FIST=gsum([ball((.092,.082,.085),"glv",14,10,.05,2),stroke([(.082,-.035,.035),(.092,-.035,-.02)],.006,1),stroke([(.082,.012,.040),(.094,.012,-.02)],.006,1)])
BOOTG=gsum([lathe([(0,.04),(.104,.04),(.098,.18),(.118,.285),(.090,.29),(0,.28)],"bootm",18,.02,2,2),tube([(.116*math.cos(a),.116*math.sin(a),.283) for a in np.linspace(0,6.283,17)[:-1]],.012,"brs",6,1,.7,closed=True),ball((.160,.106,.074),"bootm",17,11,.03).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.050)],-1)).x((.055,0,.050))])
STAR=gsum([ball(.045,"star",10,7,0,ink=.9)]+[tube([arr(d)*.03,arr(d)*.105],[.030,.002],"star",6,1,.8) for d in [(math.sqrt(1-z*z)*math.cos(k*2.4),math.sqrt(1-z*z)*math.sin(k*2.4),z) for k,z in [(k,1-2*(k+.5)/12) for k in range(12)]]])
DUST=[ball(1.,"clod",10,8,.18,k,.9) for k in range(3)]; PUFFB=[ball(1.,"smoke",15,10,.17,k,1.) for k in range(3)]; SPB=[ball(1.,"spore",12,9,.10,k,.9) for k in range(2)]; NOTE=gsum([tube([(0,-.06,0),(0,0,.042),(0,.06,0)],[.005,.017,.005],"lampg",7,4,.9)])
FT0=((.03,.195,0.,0.),(.03,-.195,0.,0.))
REST=dict(z=.40,x=0.,rot=(0.,0.,0.),sq=1.,hd=(0.,0.,0.),face="calm",cz=0.,cr=(0.,0.,0.),feet=FT0,tp=(-.04,-.66,.40),td=(.30,-.24,1.),hL=(.02,.66,.20),stars=-1.,dust=-1.,blow=-1.,fx=-1.,bend=(0.,0.),cap="on",capm=((.0,.0,.0),(0.,0.,0.)),bell=1.)
def build(z,x,rot,sq,hd,face,cz,cr,feet,tp,td,hL,stars,dust,blow,fx,bend,cap,capm,bell):
    """tp, td: elbow of the trumpet arm and where the bell points (body space); cap: on | hand (body space capm) | floor (world capm)"""
    w=1/math.sqrt(sq); B=M((x,0,z),rot); T=B@M(sc=(w,w,sq)); I=np.eye(4); H=B@M((.03,0,1.10*sq),arr(hd)+arr((0,-3,0))); hb=H@M((-.030,0,.150),(0,-7,0)); out=[(TOR,T),(STEM,H),(FACE(face),H)]
    out.append((COMB(*bend),hb if cap=="on" else hb@M((0,0,-.020))))
    if cap=="on": out.append((IRON,hb@M((-.005,0,.050+cz),arr(cr)+arr((0,-2,0)))))
    else: out.append((IRON,(B if cap=="hand" else I)@M(*capm)))
    # left arm
    sh=xf(T,[(-.02,.420,.730)])[0]; h=xf(B,[hL])[0]; e=ik(sh,h,.36,.35,(-.5,1.,-.45)); u=(h-e)/max(np.linalg.norm(h-e),1e-6)
    out+=[(tube([sh-(e-sh)*.10,lerp(sh,e,.5),e,lerp(e,h,.5),h-u*.07],[.155,.150,.126,.116,.112],"gcoat",14,4,1.1),I),(tube([h-u*.155,h-u*.050],[.130,.136],"sashr",14,1,1.),I),(tube([h-u*.158,h-u*.140],[.138,.138],"brs",14,1,.8),I),(FIST,frame_z(h+u*.015,u)@M(rot=(0,-90,0)))]
    # right arm: sleeve to the elbow, brass from there on
    sh=xf(T,[(-.02,-.420,.730)])[0]; q=xf(B,[tp])[0]; d=B[:3,:3]@arr(td); d/=np.linalg.norm(d); o=(q-sh); o/=max(np.linalg.norm(o),1e-6); m_=lerp(sh,q,.55)+arr([-.03,-.02,0]); out+=[(tube([sh-o*.05,m_,q-d*.03,q+d*.07],[.155,.152,.135,.118],"gcoat",14,4,1.1),I),(tube([q+d*.045,q+d*.135],[.128,.112],"sashr",14,1,1.),I),(tube([q+d*.040,q+d*.058],[.137,.137],"brs",14,1,.8),I)]
    G=frame_z(q+d*.05,d,B[:3,:3]@arr((0,1.,0)))@M(rot=(0,0,-90))@M(sc=(bell,bell,1.)); out.append((TRU,G))
    for s in (1,-1):
        out.append((EP,T@M((-.02,s*.405,.835),(s*-17,0,0)))); fx_,fy,fz,fr=feet[0 if s>0 else 1]; R=M((fx_+x*.6,fy,fz),(0,fr,s*13)); an=xf(R,[(0,0,.25)])[0]; hp=xf(T,[(0,s*.19,.03)])[0]; k=ik(hp,an,.15,.15,(1,s*.2,.2)); out+=[(tube([hp,k,an],[.175,.150,.116],"trs",13,3,1.),I),(BOOTG,R)]
    if stars>=0:
        for k in range(5): a=stars+k*1.2566; out.append((STAR,H@M((.0+.52*math.cos(a),.52*math.sin(a),.62+.05*math.sin(a*2)))))
    if dust>=0:
        r=np.random.RandomState(6)
        for k in range(22): a=k*2.4; q_=lerp(.30,.80,dust)*r.uniform(.7,1.15); s=r.uniform(.03,.07)*max(.02,1-max(0,dust-.45)*r.uniform(1.3,1.8)); out.append((DUST[k%3],M((.20+q_*math.cos(a),-.05+q_*math.sin(a),.03+lerp(.10,.34,dust)*r.uniform(.1,1.)),(k*20,0,k*50),s)))
    if blow>=0:
        for k,(dy,dz) in enumerate(((-1.,.25),(-.95,-.30),(1.,.25),(.95,-.30))):          # short dashes to both sides: loud
            d_=arr((.25,dy,dz)); p=arr((.30,0,-.11))+d_*(.30+.09*blow); out.append((tube([p,p+d_*.055,p+d_*.12],[.005,.017,.005],"lampg",7,2,.9),H))
    if fx>=0:          # the blast: smoke and spores out of the bell
        m=xf(G,[(0,0,.80)])[0]; dd=G[:3,2]/np.linalg.norm(G[:3,2]); r=np.random.RandomState(7); s1=arr([-dd[1],dd[0],0.])+arr([1e-3,0,0]); s1/=np.linalg.norm(s1); s2=np.cross(dd,s1)
        f_=min(fx,1.3); fade=max(.02,1-max(0,fx-.62)/.62)
        for k in range(11): a=k*2.4+.5; u=((k*.37)%1); q_=lerp(.03,.21,f_)*(.35+.65*math.sqrt(u)); h=-.10+f_*(.16+.42*((k*.618)%1)); s=lerp(.10,.205,min(1,f_*1.2))*(.75+.45*((k*.77)%1))*fade**.6; out.append((PUFFB[k%3],M(m+dd*h+s1*q_*math.cos(a)+s2*q_*math.sin(a),(0,0,k*40),s)))
        for k in range(9): a=k*2.4; q_=(.10+.34*f_)*(.6+.5*((k*.41)%1)); h=.02+f_*(.45+.50*((k*.53)%1)); out.append((SPB[k%2],M(m+dd*h+s1*q_*math.cos(a)+s2*q_*math.sin(a),(0,0,k*40),.040*fade)))
    return out
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def cl(v,a): return float(np.clip(v,-a,a))
def spring(D, dt, loop):          # the cap rattles on the soft head, the bell drags behind the arm
    a = lag(D,lambda d:d["rot"][1]+.6*d["hd"][1]+90*d["x"],dt,2.5,.22,loop); b = lag(D,lambda d:d["rot"][0]+.6*d["hd"][0],dt,2.5,.22,loop); c = lag(D,lambda d:d["z"]+1.1*d["sq"],dt,3.2,.20,loop)
    for d,x,y,z in zip(D,a,b,c):
        if d["cap"]=="on": d["cr"] = (d["cr"][0]-.40*cl(y,14),d["cr"][1]-.35*cl(x,24)+25*cl(z,.12),0.); d["cz"] = min(.05,max(-.01,d["cz"]-.45*cl(z,.16)))
        else: d["bend"] = (d["bend"][0]-.012*cl(x,16),d["bend"][1]+.012*cl(y,14))
        d["td"] = (d["td"][0]-.012*cl(x,18),d["td"][1]+.010*cl(y,12),d["td"][2])
    if not loop:
        for k in ("cr","cz","td"): ease_out(D,k,REST[k],3)
def step(w, st=.17, up=.14):
    ft = []
    for s_ in (1,-1): p = w+(0 if s_>0 else math.pi); u = max(0,math.sin(p)); ft.append((.03+st*math.cos(p),s_*.195,up*u,-26*u+9*max(0,-math.cos(p))))
    return tuple(ft)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle":            # breathes himself bigger and lets it out again; the fingers count the minutes
        return [K(z=.40+.006*breath(w), sq=1+.032*breath(w), rot=(1.*math.sin(w-.5),-1-1.2*breath(w),0), hd=(2*math.sin(w-.8),1.5*breath(w),6*math.sin(w-1.)), cr=(1.5*math.sin(w-1.2),1.5*math.sin(w-1.5),0), td=(.30+.03*math.sin(w-.8),-.24,1.), hL=(.02,.66,.20+.015*breath(w)+.012*max(0,math.sin(5*w))*(math.sin(w)>0)), face=lids(i) or "calm") for i,w in enumerate(T)]
    if an=="walk":            # struts behind his own belly
        return [K(z=.395+.050*abs(math.sin(w))**.9, rot=(4.5*math.cos(w),-6+1.5*math.cos(2*w),-6*math.cos(w)), sq=.955+.075*abs(math.sin(w-.12)), hd=(-3.5*math.cos(w),4,6*math.cos(w)), feet=step(w), tp=(-.04+.07*math.cos(w),-.66,.40), td=(.30+.10*math.cos(w-.5),-.24,1.), hL=(.02-.20*math.cos(w),.66,.22+.07*math.cos(w)**2)) for w in T]
    WE = K(z=.41, x=-.05, rot=(0,-11,0), sq=1.07, hd=(0,3,0), face="roar", feet=((.11,.21,0,0),(-.10,-.21,0,0)), tp=(-.12,-.68,.86), td=(-.10,-.16,1.), hL=(.30,.40,.46))
    if an=="windup":          # sinks, then up on his toes, trumpet to the sky
        D = shots([(0.,K()),(.14,K(z=.345,sq=.92,rot=(0,5,0),hd=(0,5,0),tp=(-.02,-.67,.34),td=(.55,-.24,1.),hL=(.14,.62,.12))),(.42,{**WE,"z":.44,"sq":1.13,"rot":(0,-14,0),"tp":(-.15,-.68,.92),"td":(-.22,-.14,1.)}),(.62,WE),(1.,WE)],n)
        for i,d in enumerate(D): j = shiver(i,n,.55,.009); d["rot"] = (110*j,d["rot"][1],160*j); d["td"] = (d["td"][0],d["td"][1]+4*j,d["td"][2]); d["face"] = "roar" if i>1 else "calm"
        return D
    if an=="attack":          # a loop: the trumpet blares forward for as long as the game wants
        return [K(z=.385+.008*math.sin(2*w), x=-.02-.025*math.cos(w), rot=(1.5*math.sin(w),4-2.5*math.cos(w),14), sq=1.+.035*math.cos(w), hd=(0,-4+2*math.cos(w),-12), face="roar", cr=(3*math.sin(2*w),0,0), feet=((.17,.21,0,0),(-.14,-.21,0,0)), tp=(.10-.05*math.cos(w),-.60,.74), td=(1.,-.12,.42+.05*math.sin(w)), hL=(.36,.46,.50+.03*math.cos(w)), bell=1.+.09*math.cos(w-.6), fx=((i+.5)/n*1.35)) for i,w in enumerate(T)]
    if an=="throw":           # bell to the sky, one enormous blast; frames 2-6 are the blast itself
        UP = dict(td=(.30,.06,1.),face="roar",feet=((.13,.21,0,0),(-.12,-.21,0,0)))
        D = shots([(0.,K()),(.13,K(z=.35,sq=.92,rot=(0,7,0),tp=(.02,-.66,.40),td=(.70,-.12,.75),hL=(.30,.40,.24),face="roar")),(.27,K(z=.45,sq=1.13,rot=(0,-9,0),hd=(0,-8,0),tp=(-.02,-.64,.88),hL=(.28,.50,.62),bell=1.12,**UP)),(.42,K(z=.375,sq=.93,rot=(0,-5,0),hd=(0,-10,0),tp=(-.02,-.64,.74),hL=(.24,.56,.44),bell=.97,**UP)),(.62,K(z=.40,sq=1.02,rot=(0,-6,0),hd=(0,-9,0),tp=(-.02,-.64,.80),hL=(.24,.56,.48),bell=1.03,**UP)),(.84,K(z=.405,sq=1.02,rot=(0,1,0),tp=(-.02,-.66,.46),td=(.38,-.20,1.))),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "roar" if 1<=i<8 else "calm"; d["fx"] = (-1.,.05,.25,.45,.62,.8,.98,1.18,-1.,-1.)[i]
        return D
    if an=="slam":            # the stamp: knee to the chin, then all his weight
        D = shots([(0.,K()),(.14,K(z=.43,sq=1.04,rot=(-6,-7,0),feet=((.03,.195,0,0),(.12,-.21,.20,-18)))),(.32,K(z=.47,sq=1.10,rot=(-9,-12,0),hd=(0,5,0),face="roar",feet=((.03,.195,0,0),(.24,-.22,.42,-26)),tp=(-.08,-.70,.62),td=(.05,-.45,1.),hL=(.10,.74,.42))),(.46,K(z=.335,x=.04,sq=.84,rot=(5,9,0),hd=(0,-6,0),face="roar",feet=((.0,.195,.0,0),(.24,-.22,.0,0)),tp=(.0,-.68,.36),td=(.45,-.30,1.),hL=(.10,.70,.12))),(.60,K(z=.41,x=.03,sq=1.03,rot=(2,3,0),face="roar",feet=((.01,.195,0,0),(.22,-.22,0,0)))),(.76,K(z=.385,x=.02,sq=.97,rot=(0,1,0),feet=((.02,.195,0,0),(.16,-.21,.02,-4)))),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "roar" if 1<i<7 else "calm"; d["dust"] = (-1.,-1.,-1.,-1.,.10,.38,.60,.80,.98,-1.)[i]
        return D
    if an=="whistle":         # goes straight on from the windup: trumpet still up, the free hand takes the whistle
        BL = K(z=.405,rot=(0,-9,0),sq=1.10,hd=(0,-3,0),cz=.01,feet=((.11,.21,0,0),(-.10,-.21,0,0)),tp=(-.10,-.68,.80),td=(-.02,-.18,1.),hL=(.42,.17,1.02))
        D = shots([(0.,WE),(.16,{**BL,"sq":1.13}),(.72,{**BL,"sq":1.0,"rot":(0,-3,0)}),(1.,K())],n)
        for i,d in enumerate(D):
            on_ = 1<=i<=6; j = .010*(-1)**i if on_ else 0; d["face"] = "blow" if on_ else "roar" if i==0 else "calm"; d["blow"] = (i-1)/3. if on_ else -1.; d["cr"] = (260*j,d["cr"][1],0); d["cz"] += abs(j)*1.6*on_
        return D
    if an=="salute":          # a loop: head bared, cap to the heart, trumpet reversed; one long sorry breath
        return [K(z=.40+.005*breath(w), sq=1+.025*breath(w), rot=(1.2*math.sin(w-.4),2+1.*breath(w),0), hd=(2*math.sin(w-.7),11+2*breath(w),3*math.sin(w-.9)), face="solemn", bend=(.05+.02*math.sin(w-1.),.02*math.sin(w-1.4)), tp=(.02,-.66,.52), td=(.16,-.24,-1.), hL=(.60,.06,.47+.012*breath(w)), cap="hand", capm=((.50,.20,.33+.012*breath(w)),(0,34,-14)), feet=((.03,.13,0,0),(.03,-.13,0,0))) for w in T]
    if an=="dazed":           # the cap is off and rocks on the floor; the soft head wobbles for everyone to see
        return [K(z=.35+.010*math.sin(2*w), rot=(5*math.sin(w),5+2*math.cos(w),0), sq=.94+.02*math.sin(2*w), hd=(10*math.sin(w-.7),5+4*math.cos(w-.5),9*math.cos(w-.7)), face="dazed", bend=(.02-.08*math.cos(w-1.3),-.13*math.sin(w-1.4)), feet=((.12,.23,0,0),(-.06,-.23,0,0)), tp=(.06,-.70,.46), td=(.62,-.55,-.30+.10*math.sin(w-.6)), hL=(.26,.66,.22+.05*math.sin(w-.4)), stars=1.2566*i/n, cap="floor", capm=((.42,.98,.055+.012*math.sin(w)),(7*math.sin(w),6*math.cos(w),-35))) for i,w in enumerate(T)]
    return [K(z=.40+.015*math.cos(w), x=-.06-.02*math.cos(w), rot=(6+4*math.sin(w),-13-3*math.cos(w),5), sq=.92+.03*math.sin(w), hd=(7+4*math.sin(w),-6-3*math.cos(w),-7), face="hurt", cz=.055+.02*math.cos(w), cr=(9+5*math.sin(w),-9-4*math.cos(w),0), feet=((.14,.21,.07+.02*math.sin(w),-20),(-.05,-.20,0,0)), tp=(-.06,-.74,.50), td=(-.05,-.62,1.), hL=(.24,.68,.66+.03*math.sin(w))) for w in T]
_p = animator(build,frames,spring=spring,chain=("windup","whistle"),dts={"walk":1/18,"windup":.07,"whistle":.08,"attack":1/20,"throw":.04,"slam":.04}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed","salute") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,20),("windup",10,15),("attack",10,20),("throw",10,25),("slam",10,25),("whistle",10,15),("salute",16,15),("dazed",16,15),("hurt",4,20)]; a = args()
    render_char("morell", pose, A, 660,620,465,.80, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
