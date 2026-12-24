import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("body", "#ddd0aa", "#afa77c", var=.5, grad=("#925080",.36,.58), rings=(9,.10,"#784068"), ns=4.5, hf=12); mat("lid", "#80456e", "#603457", var=.5); mat("ring","#5a3450","#472a42",hatch=0,edge=0)
mat("limb", "#955a7a", "#6c405e", var=.55); mat("leaf", "#849556", "#586e40", var=.65); mat("leafd", "#9a7d48", "#6e5538", var=.6); mat("stem", "#a5627a", "#7f8f4c", var=.6)
mat("eye", "#f2e27a", "#e0b84e", hatch=0, edge=.35, flatlit=.6); mat("mouth", "#41182a", hatch=0, edge=0); mat("teeth", "#f0e4bd", "#cdb989", hatch=0, flatlit=.5); flat("pupil", "#1a1115")
mat("iron", "#97939a", "#6f6870", gloss=.45, spots=("#a5673f",9,.62)); mat("wood", "#93653f", "#64422f", ns=9)

BP = [(0,-.02),(.035,.0),(.10,.055),(.23,.15),(.335,.28),(.372,.42),(.350,.55),(.26,.655),(.13,.705),(.05,.695),(0,.69)]
rz = lambda z: np.interp(z, [p[1] for p in BP[:9]], [p[0] for p in BP[:9]])
def fp(y, z, l=0.):
    r = float(rz(z)); return arr([math.sqrt(max(r*r-y*y, .0004))+l, y, z])
def crooked(v): z = np.clip(v[:,2]/.7,-.2,1.6); v[:,1] += .085*np.maximum(z,0)**1.7; v[:,0] -= .02*z**2; return v      # a slight sag to one side
def seam(pts, w=.030, n=9, th=.0045):
    """a line of rough stitches along pts"""
    q = spline(pts,5); g = [stroke(pts,th)]; r = np.random.RandomState(len(pts))
    for i in np.linspace(1,len(q)-2,n).astype(int):
        t = q[i+1]-q[i-1]; t /= np.linalg.norm(t); o = arr([q[i][0],q[i][1],0]); o /= max(np.linalg.norm(o),1e-6); s = np.cross(t,o); s /= max(np.linalg.norm(s),1e-6); s = s*w*r.uniform(.7,1.2)+t*r.uniform(-.008,.008); g.append(stroke([q[i]-s+o*.004,q[i]+s+o*.004],th*.9,1))
    return gsum(g)
body = [lathe(BP, "body", 30, .035, 3, sm=3)]
def face(open_, brow):
    g = []
    for s in (1,-1):
        R = .122 if s>0 else .088; c = fp(s*.138,.476 if s>0 else .462,-.030); d = (1,s*.20,.22); g += [ball((.02,R*1.17,R*1.12),"ring",16,10,.08,3+s,ink=0).x(fp(s*.142,.466,-.014),(0,0,s*20)), eyeball(c,d,R,.17 if s>0 else .27), lidcap(c,d,R,s*(24+brow),.30 if s>0 else .24,"lid",1.1)]
        g.append(tube([fp(s*.02,.500-brow*.0012,.062), fp(s*.13,.575,.066), fp(s*.250,.610,.020)], [.022,.034,.008], "lid", 8, 3, .9))
        g += [stroke([fp(s*.225,.40,.004),fp(s*.24,.34,.004),fp(s*.22,.28,.004)],.005), stroke([fp(s*.11,.340,.006),fp(s*.16,.335,.006),fp(s*.20,.350,.006)],.004)]
    g.append(maw(fp, .165+.02*open_, lambda t: .325-.055*t*t+.02*np.cos(t*7), lambda t: .245-.12*open_+(.06+.075*open_)*t*t+.01*np.cos(t*9+1), nt=10, nb=9, L=.072, tw=.0165)); g += [seam([fp(s*.180,.300,.006),fp(s*.222,.325,.006),fp(s*.252,.362,.006)],.022,3) for s in (1,-1)]; return gsum(g).d(crooked)
FACE = {k: face(*k) for k in ((.35,0),(.9,8),(.0,-10))}
for a in (.9,1.7,2.6,3.5,4.4,5.3): body.append(stroke([(rz(z)*math.cos(a+.05*math.sin(z*30))*1.012, rz(z)*math.sin(a+.05*math.sin(z*30))*1.012, z) for z in np.linspace(.50,.64,5)], .0045))
for z,a,L in ((.10,2.4,.14),(.14,4.1,.12),(.07,.9,.10),(.20,3.3,.10)): body.append(tube([(rz(z)*.9*math.cos(a),rz(z)*.9*math.sin(a),z),((rz(z)+L*.6)*math.cos(a+.2),(rz(z)+L*.6)*math.sin(a+.2),z-.02),((rz(z)+L)*math.cos(a+.1),(rz(z)+L)*math.sin(a+.1),z-.07)],[.012,.007,.002],"limb",6,3,.6))
body.append(seam([(rz(z)*1.012*math.cos(-.95+.2*math.sin(z*9)),rz(z)*1.012*math.sin(-.95+.2*math.sin(z*9)),z) for z in (.64,.58,.50,.42,.34,.26)],.030,6)); body.append(seam([(rz(z)*1.012*math.cos(2.5+.3*math.sin(z*7)),rz(z)*1.012*math.sin(2.5+.3*math.sin(z*7)),z) for z in (.60,.50,.40,.30)],.030,5))
body = gsum(body).d(crooked)

def leaves(sway, wilt):
    """floppy leafy hair; sway leans the whole crop backwards, tips lag more"""
    g = []
    for k,(az,tilt,L,W,m) in enumerate(((15,44,.45,.090,"leaf"),(85,46,.46,.088,"leaf"),(155,48,.48,.095,"leaf"),(220,50,.40,.080,"leafd"),(290,42,.47,.090,"leaf"),(335,14,.48,.090,"leaf"))):
        a = math.radians(az); el = math.radians(90-tilt); d = arr([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); b = arr([.05*math.cos(a),.05*math.sin(a),.68]); back = arr([-1,0,0])*sway
        p1 = b+d*.10+back*.05; p2 = b+d*.17+back*.12; g.append(tube([b-d*.02,p1,p2],[.030,.022,.018],"stem",8,3,.9)); cu = -.82-wilt-abs(sway)*.3
        x = d*.8+back*.8+arr([0,0,-.05]); x /= np.linalg.norm(x); y = np.cross((0,0,1),x); y /= max(np.linalg.norm(y),1e-6); m4 = np.eye(4); m4[:3,0]=x; m4[:3,1]=y; m4[:3,2]=np.cross(x,y); m4[:3,3]=p2-x*.04
        g.append((leaf(L,W,m,cu,.35,.014,[.12,.35,.55,.95,.80,1.05,.85,.60,.05],17,7,.22,k)+stroke([(L*u,0,cu*u*u*L+.012) for u in np.linspace(.02,.85,6)],.008,3,"stem")).x(m=m4))
    return gsum(g).x((-.02,.085,0),(-4,0,0))
_lv = {}
def LV(s,w):
    k = (round(s,2),round(w,2))
    if k not in _lv: _lv[k] = leaves(*k)
    return _lv[k]
FORK = gsum([tube([(0,0,0),(.004,.003,.25),(0,0,.52)],[.022,.019,.021],"wood",9,4,.95,wobble=.12), tube([(0,0,.50),(0,0,.60)],[.026,.022],"iron",9,1,.9), tube([(0,-.10,.70),(0,-.085,.635),(0,0,.61),(0,.085,.635),(0,.10,.70)],.019,"iron",8,4,.95)]
       + [tube([(0,y,.62 if abs(y)<.05 else .67),(.012,y*1.05,.80),(-.012,y*1.02,.95)],[.018,.0165,.003],"iron",8,3,.95) for y in (-.10,-.034,.034,.10)])
CLAW = gsum([ball((.045,.040,.045),"limb",12,8,.08)]+[tube([(.0,.03*c,.03*s),(.045,.045*c,.045*s),(.080,.012*c,.012*s)],[.020,.017,.007],"limb",7,3,.8) for c,s in ((1,.3),(-.9,.6),(-.2,-1),(.3,1.))])

def build(z=.10, sq=1., lean=(0,0,0), xy=(0,0), feet=None, face=(.35,0), fork=((.10,.44,.12),(.06,.05,1),.36), handR=(.16,-.50,.40), sway=.1, wilt=0.):
    w = 1/math.sqrt(sq); B = M((xy[0]+.03,xy[1],z),arr(lean)+arr((0,-15,0)),(w,w,sq)); I = np.eye(4); out = [(body,B),(FACE[face],B),(LV(sway,wilt),B)]
    for k in range(6):
        a = math.radians(30+60*k); f = feet[k] if feet else (0,0); h = xf(B,[(.20*math.cos(a),.20*math.sin(a),.16)])[0]; g = arr((.36*math.cos(a)+f[0],.36*math.sin(a),f[1]))
        o = arr([math.cos(a),math.sin(a),0]); kn = h*.42+g*.58+o*.10+arr([0,0,.17+.02*(k%2)]); tip = g+o*.075+arr([0,0,-.012])
        out.append((tube([h,h*.5+kn*.5+arr([0,0,.02]),kn,g*.65+kn*.35,g+arr([0,0,.018]),tip],[.038,.033,.032,.023,.019,.003],"limb",9,3,1.,wobble=.12,seed=k),I))
        out.append((tube([kn,kn+o*.05+arr([-o[1]*.05,o[0]*.05,.01])],[.014,.002],"limb",6,1,.6),I))
    F = frame_z(fork[0],fork[1]); out.append((FORK,F))
    for s in (1,-1):
        sh = xf(B,[(.05,s*.33,.40)])[0]
        if s>0: h = xf(F,[(0,0,fork[2])])[0]; ax = F[:3,2]; bk = h-sh; bk = bk-ax*(bk@ax); bk /= max(np.linalg.norm(bk),1e-6); hm = np.eye(4); hm[:3,0]=bk; hm[:3,2]=ax; hm[:3,1]=np.cross(ax,bk); hm[:3,3]=h-bk*.045
        else: h = arr(handR); d = h-sh; d[2]*=.4; hm = frame_z(h,d)@M(rot=(0,-90,0))
        out.append((CLAW,hm)); e = (sh+h)/2+arr([-.03,s*.07,-.06]); out.append((tube([sh,e,hm[:3,3]],[.034,.027,.025],"limb",9,5,1.,wobble=.12,seed=9+s),I))
    return out
def pose(an, i, n):
    w = 2*math.pi*i/n; s,c = math.sin(w),math.cos(w)
    if an=="idle": return build(z=.10, sq=1+.055*s, sway=.12+.10*c, wilt=.06*s, fork=((.10,.46,.10+.02*s),(.06,.05+.03*c,1),.36), handR=(.18,-.50,.38+.03*s))
    if an=="walk":
        ft = []
        for k in range(6): p = w+(math.pi if k%2 else 0); ft.append((.13*math.cos(p), .13*max(0,math.sin(p))))
        b = abs(s); return build(z=.09+.09*b, sq=.92+.16*b, lean=(7*c,9,0), feet=ft, sway=.38+.22*math.cos(2*w+1.8), wilt=.12*c, fork=((.16+.05*c,.44,.18+.08*b),(.20,.02+.10*s,1),.36), handR=(.18-.12*c,-.48,.42+.05*b))
    if an=="windup":
        k = (.45,.85,1.)[i]; j = (0,0,.012)[i]; return build(z=.10-.03*k, sq=1-.13*k, lean=(0,-20*k,14*k), xy=(-.12*k,j), sway=-.15*k, wilt=.1, fork=((lerp(.10,-.62,k),.42+j,lerp(.12,.46,k)),(lerp(.06,1,k),-.05*k,lerp(1,.06,k)),lerp(.36,.30,k)), handR=(.34*k+.1,-.42,.52), face=(.0,-10))
    if an=="attack":
        k = (.75,1.,.45)[i]; return build(z=.10, sq=(1.12,.90,.96)[i], lean=(0,(14,16,8)[i],-12*k), xy=(.17*k,0), sway=(.75,.5,.0)[i], feet=[(.14*k if q in (0,5) else 0,.06*(i==0)) for q in range(6)], fork=((lerp(-.45,-.02,k),.26,lerp(.46,.34,k)),(1,-.10*k,-.05*k),.12), handR=(-.12,-.52,.50), face=(.9,8))
    return build(z=.13, sq=.86, lean=(8,-22,0), xy=(-.10,0), sway=-.35, wilt=.25, feet=[(0,.10 if q in (0,5) else 0) for q in range(6)], fork=((.0,.50,.26),(-.35,.35,1),.36), handR=(.20,-.46,.72), face=(.9,8))
A = [("idle",4,6),("walk",6,12),("windup",3,8),("attack",3,14),("hurt",1,8)]; a = args()
render_char("turnip", pose, A, 380, 330, 235, .38, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
