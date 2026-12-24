import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("grub", "#efe3bd", "#c9c08a", var=.5, ns=4, spots=("#d3a58c",7,.66)); mat("head", "#e9c3a4", "#c98f86", var=.5, ns=6); mat("jaw", "#8a4f45", "#5d3238", gloss=.4); mat("leg", "#b98a68", "#85594c")
mat("bon", "#b795a8", "#8a6688", var=.55, stripe=(10,.18,"#8f6a86")); mat("lace", "#f1e6cf", "#cdb9a8", var=.35, hatch=.25); mat("rib", "#8c3f5c", "#5e2a4a", var=.5); mat("blush", "#d98a80", hatch=0, edge=0); mat("mouth", "#4a1a2a", hatch=0, edge=0)
SEG = [ball((.165,.255,.25), "grub", 22, 14, .035, k) + gsum([ball((.012,.020,.024),"blush",8,6,0,ink=0).x((.02,s*.236,-.02+.03*(k%2))) for s in (1,-1)]) for k in range(7)]
HEAD = gsum([ball((.215,.215,.205),"head",22,14,.04,5), ball((.075,.085,.060),"head",14,10,.05,2,.8).x((.185,0,-.050))]
   + [ball((.020,.050,.034),"blush",10,8,0,ink=0).x((.170,s*.115,-.035),(0,0,s*38)) for s in (1,-1)]
   + [stroke([(.196,s*.045,.060),(.186,s*.080,.050),(.160,s*.125,.066)],.007) for s in (1,-1)] + [stroke([(.203,s*.05,.085),(.192,s*.085,.078)],.004) for s in (1,-1)]      # sealed, eyeless creases
   + [stroke([(.21,-.05,.12),(.205,0,.13),(.20,.05,.12)],.004)])
def jaws(o): return gsum([tube([(.17,s*.060,-.10),(.255,s*(.075+.05*o),-.125),(.285,s*(.018+.045*o),-.150)],[.030,.026,.005],"jaw",8,4,.9) for s in (1,-1)]+[ball((.030,.045,.018+.030*o),"mouth",12,8,0,ink=.6).x((.235,0,-.090-.01*o))])
_jw = {}
def JAW(o):
    o = round(min(max(o,0),1.1)*5)/5
    if o not in _jw: _jw[o] = jaws(o)
    return _jw[o]
def cap(U,V):       # bonnet crown around the X axis, open at the face
    th = .12+U*1.75; ph = V*2*math.pi; r = .268*(1+.02*np.sin(ph*10)); return -r*np.cos(th)*1.08-.03, r*np.sin(th)*np.sin(ph), r*np.sin(th)*np.cos(ph)*1.04+.012
def frill(r0,r1,x0,x1,n,amp,ph0=0.):
    def fn(U,V):
        ph = lerp(-2.50,2.50,V); r = lerp(r0,r1,U); w = amp*U*np.sin(ph*n+ph0); return lerp(x0,x1,U)+w, (r+w*.4)*np.sin(ph), (r+w*.4)*np.cos(ph)*1.04+.012
    return fn
BON = [sheet(cap,"bon",9,41,.016,1.), sheet(frill(.262,.385,.02,.105,13,.026),"bon",6,97,.014,1.), sheet(frill(.255,.325,.045,.145,15,.022,1.),"lace",5,97,.012,.8), tube([(.03,.272*math.sin(p),.272*math.cos(p)*1.04+.012) for p in np.linspace(-2.45,2.45,15)],.022,"rib",8,2,.8)]
BON += [tube([(.04,s*.165,-.21),(.09,s*.10,-.255),(.125,0,-.262)],.016,"rib",7,3,.7) for s in (1,-1)]
def bow(s): return leaf(.15,.062,"rib",.1,.4,.020,[.25,.75,1,.95,.5],9,5).x((.135,0,-.262),(90,-14*s,90*s)) + leaf(.17,.030,"rib",.2,.3,.014,[.6,.8,1,1.1,.9],8,5).x((.135,0,-.27),(90,55,70*s))
BON += [ball((.034,.084,.086),"rib",16,10,.03,ink=.8).x((-.316,0,.012)),bow(1),bow(-1),ball((.024,.030,.028),"rib",10,8,.05,ink=.9).x((.145,0,-.262))]
BON += [ball(.028,"rib",10,8,.1).x((-.02,.13,.262))]+[leaf(.06,.028,"rib",.6,.6,.008,[.4,.9,1,.7,.2],7,5,ink=.6).x((-.02,.13,.262),(0,-15,72*k)) for k in range(5)]; BON = gsum(BON)
R0 = [.98,1.06,1.10,1.06,.96,.80,.56]
def build(x=0., arch=(0,)*7, sc=(1.,)*7, dx=.165, head=(0,0,0), hz=0., hx=0., jaw=0, legs=0., bon=0., wide=1.):
    """arch = extra height of each segment (0 = behind the head), sc = height squash of each"""
    out = []; px = .20+x
    for k in range(7):
        r = R0[k]*sc[k]; wd = R0[k]/math.sqrt(sc[k])*wide; z = .25*r+arch[k]; nxt = arch[min(k+1,6)]-arch[max(k-1,0)]
        out.append((SEG[k], M((px,0,z),(0,math.degrees(math.atan2(nxt,dx*2)),0),(1.,wd,r))))
        if k<3:
            for s in (1,-1):
                a = legs+k*2.1+(0 if s>0 else math.pi); b = arr([px+.02,s*.17*wd,z-.13*r]); f = arr([px+.07+.06*math.cos(a),s*.285*wd,arch[k]*.8+.012+.05*max(0,math.sin(a))]); out.append((tube([b,(b+f)/2+arr([0,s*.055,.045]),f],[.036,.028,.008],"leg",8,3,.9),np.eye(4)))
        px -= dx*(1.0 if k<5 else .82)
    H = M((.40+x+hx,0,.345+hz+arch[0]),head); out += [(HEAD,H),(JAW(jaw),H),(BON,H@M((-.012,0,.012),(0,bon,0)))]; return out
REST = dict(x=0., arch=(0.,)*7, sc=(1.,)*7, dx=.165, head=(0.,4.,0.), hz=0., hx=0., jaw=0., legs=0., bon=0., wide=1.)
def K(**kw): return {**REST, **kw}
def spring(D, dt, loop):          # the bonnet is loose on its ribbon
    for d,v,u in zip(D,lag(D,lambda d:d["head"][1]-60*d["hz"]-55*(d["arch"][0]+d["x"]*.6),dt,3.0,.22,loop,4. if not loop else None),lag(D,lambda d:d["head"][0],dt,3.2,.25,loop)): d["bon"] += float(np.clip(-.36*v,-14,15)); d["head"] = (d["head"][0]-.25*float(u),d["head"][1],d["head"][2])
    if not loop: ease_out(D,"bon",0.,3)
def frames(an, n):
    if an=="idle":            # a breath that runs down the body, a sniff to either side, a little chewing
        return [K(sc=tuple(1+.055*math.sin(w-k*.75) for k in range(7)), hz=.018*math.sin(w), head=(4*math.sin(w-.6),4-3*math.sin(w-.3),6*math.sin(w-1.)), jaw=.7*max(0,math.sin(4*w))*(math.sin(w)<0), legs=.25*math.sin(w)) for w in (2*math.pi*i/n for i in range(n))]
    if an=="walk":
        D = []
        for i in range(n): w = 2*math.pi*i/n; s,c = math.sin(w),math.cos(w); D.append(K(x=.05*c, arch=tuple(.135*max(0,math.sin(w-k*.95))**1.15 for k in range(7)), sc=tuple(1+.13*math.sin(w-k*.95) for k in range(7)), dx=.155+.022*s, hz=.03*math.sin(w+.6), head=(6*c,-5+9*math.sin(w+1),6*c), legs=w, jaw=.25+.25*math.sin(2*w)))
        return D
    W = lambda k,p=1.: K(x=-.16*k, arch=tuple(k*v for v in (.42,.27,.13,.03,0.,0.,0.)), sc=(1+.10*k,)*3+(1-.08*k,)*4, dx=lerp(.165,.135,k), head=(0.,4-38*k,0.), hz=.06*k, hx=-.10*k, jaw=p)
    if an=="windup":
        D = shots([(0.,K()),(.13,K(x=.05,sc=(.92,.94,.97,1,1,1,1),head=(0,12,0),hz=-.02,jaw=.4)),(.42,W(1.10)),(.60,W(1.)),(1.,W(1.03))],n)
        for i,d in enumerate(D): j = shiver(i,n,.5,.012); d["x"] += j; d["head"] = (d["head"][0]+240*j,d["head"][1],160*j)
        return D
    if an=="attack":          # the blow lands in the second frame: the game deals its damage at the start of the move
        return shots([(0.,W(1.)),(.10,K(x=.10,arch=(.22,.20,.15,.08,.02,0.,0.),sc=(1.14,1.14,1.1,1.,1.,1.,1.),dx=.175,head=(0,14,0),hz=.05,hx=.05,jaw=1.)),(.20,K(x=.13,sc=(.58,.63,.72,.85,.95,1,1),dx=.176,head=(0,17,0),hz=-.11,hx=.06,jaw=1.,wide=1.08)),(.34,K(x=.11,arch=(.05,.04,.02,0.,0.,0.,0.),sc=(.86,.88,.90,.96,1,1,1),dx=.172,head=(0,2,0),hz=-.02,hx=.04,jaw=.8,wide=1.02)),(.50,K(x=.09,sc=(.78,.80,.86,.94,1,1,1),dx=.168,head=(0,10,0),hz=-.05,hx=.02,jaw=.4)),(.76,K(x=.02,sc=(1.06,1.05,1.03,1.01,1,1,1),head=(0,0,0),hz=.02,jaw=.1)),(1.,K())],n)
    H = lambda k,j: K(x=-.10-.02*k, arch=(.10+.02*k,.08,.02,0.,0.,.05,.12+.03*j), sc=(.9,.86,.86+.04*j,.9,.95,1,1), dx=.135, head=(16+3*j,-24-5*k,14-5*j), hz=.05+.01*k, hx=-.06, jaw=1., bon=-16+6*j)
    return [H(1.,0.),H(0.,1.),H(-1.,0.),H(0.,-1.)]
_p = animator(build,frames,spring=spring,dts={"walk":1/20,"windup":.06,"attack":.04})
_h = animator(build,frames)
def pose(an, i, n): return (_h if an=="hurt" else _p)(an,i,n)
A = [("idle",18,15),("walk",16,20),("windup",10,17),("attack",10,25),("hurt",4,20)]; a = args()
render_char("grub", pose, A, 420,400,270,.50, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
