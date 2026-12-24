import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("coat", "#98849f", "#6a5975", var=.6); mat("coatin", "#2c232f"); mat("vest", "#9a917f", "#686054", stripe=(26,.30,"#4a434a"))
mat("trous", "#ddd4bf", "#a89f98", var=.3, rings=(10.5,.52,"#2b242e")); mat("shirt", "#e6dfcf", "#a9a19c", var=.3, hatch=.25); mat("tie", "#a13a33", "#6a262b", tn=0)
mat("skin", "#f1ebdf", "#c9c0c4", var=.35, hatch=.22, ns=7, flatlit=.30, tn=.3); mat("bag", "#7d6787", "#5b4767", hatch=0, edge=0, tn=.2); mat("eye", "#f6f1dc", "#ddd3bd", var=.2, hatch=0, edge=.45, flatlit=.65, tn=0)
mat("hair", "#453a42", "#2b232a", hatch=.2, var=.6); mat("hat", "#6d6370", "#473f4b", var=.6, gloss=.12); mat("band", "#9c3a34", "#66262b", tn=0)
mat("copper", "#7d6458", "#54433f", var=.5, gloss=.3, spots=("#5f7566",9,.62)); mat("brass", "#c2b9a2", "#8d8578", var=.55, gloss=.4, spots=("#6b5148",8,.64))
mat("glass", "#a9c47a", "#6f9158", emit=.3, hatch=0, edge=.2, gloss=.6, tn=.3); mat("hose", "#73806a", "#4c574c", rings=(26,.35,"#39423b")); mat("strap", "#6a4d42", "#463430")
mat("wood", "#74604f", "#4a3c36", ns=9); mat("boot", "#3b3034", "#241c22", gloss=.3); mat("spat", "#cfc6b4", "#8f867e", var=.45); mat("leafm", "#7f8758", "#575f42"); mat("twig", "#4f4038")
mat("mouth", "#33182a", hatch=0, edge=0); mat("teeth", "#efe6cc", hatch=0, edge=.2, flatlit=.6, tn=0); mat("dial", "#e6dec6", hatch=0, edge=.2); flat("pupil", "#120c10")

# ------------------------------------------------------------------ head (origin = neck base)
def skull(c):
    z = c[:,2]; k = 1-.50*np.clip(-z,0,1)**1.2; k *= 1-.05*np.clip(z,0,1)
    c = c.copy(); c[:,0] *= k; c[:,1] *= k; h = np.exp(-((np.abs(c[:,1])-.46)/.20)**2-((z+.42)/.24)**2)*(c[:,0]>0); c[:,0] -= .15*h; c[:,1] *= 1-.12*h; c[:,0] += .13*np.clip(-z,0,1)**2; return c
HC = arr([.02,0,.225])
def on(y, z, lift=0.):
    """point on the face at lateral y and height z (head coords)"""
    s = (z-HC[2])/.240; k = (1-.50*max(-s,0)**1.2)*(1-.05*max(s,0)); q = max(1-(y/(.185*k))**2-s*s, .02)
    return arr([HC[0]+.19*(k*math.sqrt(q)+.13*max(-s,0)**2)+lift, y, z])
def lid(y, drop, z=.232, m="skin"):
    """eyelid: spherical cap that covers the top of the eye down to `drop` (0 open .. 1 shut)"""
    c = on(y, z, -.030); r = .092 if y>0 else .080; a1 = lerp(.35, 1.75, drop)
    def fn(U,V):
        ph = (V-.5)*2.9; th = U*a1
        return c[0]+r*np.sin(th)*np.cos(ph)*1.02+0*V, c[1]+r*np.sin(th)*np.sin(ph), c[2]+r*np.cos(th)*1.1
    return sheet(fn, m, 7, 11, .008, .6)
def eye(y, r=None, pup=.0135, look=(0,0), z=.232):
    r = r or (.084 if y>0 else .072); c = on(y, z, -.030); d = arr([1, look[0]+(-.10 if y>0 else .10), look[1]]); d /= np.linalg.norm(d)
    return [ball((r*.9,r,r*1.05), "eye", 16, 10, 0, ink=.7).x(c), ball((.012,pup,pup), "pupil", 12, 8, 0, ink=0).x(m=frame_z(c+d*r*.93, d) @ M(rot=(0,90,0)))]
def brow(y, tilt, h, w=.010):
    h += .040
    s = 1 if y>0 else -1; return tube([on(s*.022,.292+h-tilt,.012), on(s*.065,.305+h,.016), on(s*.118,.294+h+tilt*.6,.004)], [w*.8,w*1.15,w*.4], "hair", 7, 4, ink=.5)
def bags(): return [ball((.024,.094 if s>0 else .083,.094), "bag", 20, 12, .10, 3+s, ink=0).x(on(s*.086,.214,-.016), (0,0,s*26)) for s in (1,-1)]
def mouth_line(curve, w=.070, z=.088, tilt=.010):       # a crooked mouth, sewn shut
    f = lambda t: z+curve*(t*t-.4)+tilt*t; return gsum([stroke([on(t*w, f(t), .003) for t in np.linspace(-1,1,9)], .0065)]+[stroke([on(t*w-.003,f(t)+.015,.005),on(t*w+.004,f(t)-.015,.005)],.0040,1) for t in (-.95,-.55,-.15,.3,.68,1.05)])
FACES = {
 "tired": bags()+eye(.086,look=(0,-.12))+eye(-.086,look=(0,-.12))+[lid(.086,.20),lid(-.086,.34)]+[brow(1,-.004,0),brow(-1,-.004,.004),mouth_line(-.014)],
 "grim": bags()+eye(.086)+eye(-.086)+[lid(.086,.32),lid(-.086,.42)]+[brow(1,.018,-.016,.016),brow(-1,.018,-.016,.016),mouth_line(-.012,.05)],
 "grin": bags()+eye(.086,.092,.011)+eye(-.086,.080,.010)+[brow(1,-.004,.022,.014),brow(-1,.014,.014,.014)],
 "panic": bags()+eye(.086,.100,.010)+eye(-.086,.088,.010)+[brow(1,-.02,.022),brow(-1,-.02,.022), ball((.012,.034,.044),"mouth",14,10,.05,ink=.5).x(on(0,.082,.0))],
 "shut": bags()+[lid(.086,1),lid(-.086,1),brow(1,-.01,.01),brow(-1,-.01,.01),mouth_line(-.004,.045)],
}
def grin():
    def fn(U,V):
        t = V*2-1; y = t*.072; top = .100+.030*t*t; bot = .062+.066*t*t; z = top+(bot-top)*U
        X = np.array([[on(a,b)[0] for a,b in zip(r1,r2)] for r1,r2 in zip(y+0*U,z)]); return X+.003, y+0*U, z
    g = [sheet(fn, "teeth", 5, 13, .008, .8)]
    for t in np.linspace(-.72,.72,6): g.append(stroke([on(t*.072,.099+.03*t*t,.009),on(t*.072,.064+.066*t*t,.009)],.0035,1))
    g.append(stroke([on(t*.072,.081+.048*t*t,.009) for t in np.linspace(-.9,.9,7)],.0035)); return g
FACES["grin"] += grin()
FACES = {k:gsum(v) for k,v in FACES.items()}

head = [ball((.19,.185,.240), "skin", 34, 24, .018, 2, fn=skull).x(HC), tube([(-.015,0,-.11),(0,0,.08)], .036, "skin", 10, 1),
        tube([on(0,.255,-.01), on(0,.21,.030), on(0,.172,.086), on(.004,.150,.094), on(0,.158,.030)], [.009,.013,.016,.007,.008], "skin", 9, 4, .7)]
for s in (1,-1):
    head.append(ball((.026,.022,.044), "skin", 12, 8, .05, ink=.8).x((.0,s*.185,.20)))
    head += [stroke([on(s*(.118-.013*k),.140-.017*k,-.004), on(s*(.090-.012*k),.112-.018*k,-.006), on(s*(.080-.012*k),.080-.014*k,.0)], .0042) for k in range(3)]   # hollow cheeks
head += [stroke([on(t*.012-.050,.345+t*.055,.004) for t in (-1,0,1)],.0045)]+[stroke([on(-.066+t*.010,.345+t*.042+.006,.006),on(-.036+t*.010,.345+t*.042-.006,.006)],.0038,1) for t in (-.9,-.3,.3,.9)]   # a stitched scar
for s in ():
    pass
head = gsum(head)
def hair_clumps(sway=0.):
    r = np.random.RandomState(5); g = [ball((.203,.203,.205), "hair", 22, 12, .06, 9).x((-.036,0,.285))]
    for i,a in enumerate(np.linspace(70, 290, 27)):
        a = math.radians(a+r.uniform(-5,5)); front = abs(math.cos(a/1.0)); d = arr([math.cos(a), math.sin(a), 0]); t = arr([-d[1],d[0],0])*r.uniform(-.06,.06)
        L = r.uniform(.8,1.5)*(.20 if math.cos(a) > .1 else .34); p0 = arr([-.02,0,.32])+d*arr([.165,.165,0]); z = arr([0,0,1])
        g.append(tube([p0, p0+d*.045-z*L*.35+t*.4, p0+d*(.052+sway*.03)-z*L*.75+t, p0+d*(.105+r.uniform(-.02,.05)+sway*.06)-z*L*r.uniform(.80,1.08)+t*1.8], [.026,.028,.017,.002], "hair", 7, 4, .9, flat=.6, seed=i))
    for y,L,k in ((-.10,.045,-.02),(-.055,.030,.012),(-.01,.060,-.022),(.035,.034,.015),(.085,.05,.02)):   # ragged fringe
        g.append(tube([(.135,y*.9,.395), (.192-abs(y)*.35,y,.352), (.203-abs(y)*.45,y+k,.338-L)], [.030,.027,.003], "hair", 7, 4, .6))
    for s in (1,-1):   # forelocks at the temples
        g.append(tube([(.12,s*.12,.36), (.150,s*.168,.30), (.140,s*.188,.20), (.165,s*.200,.08)], [.016,.016,.010,.002], "hair", 7, 4, .8))
    return gsum(g)
HAIR = {k: hair_clumps(k) for k in (0.,.5,1.)}

# ------------------------------------------------------------------ hat (origin = brim centre)
def crook(v):
    s = np.clip(v[:,2]/.74,0,1); v[:,0] -= .10*s**1.6+.030*np.sin(s*9)*s; c = 1/(1+np.exp(-(s-.52)*16)); v[:,1] += -.13*np.sin(np.clip(s/.62,0,1)*3.1416)+.20*c*s+.10*c*(s-.5); v[:,2] += -.055*c-.42*c*(v[:,1]-.10)*np.clip(s-.35,0,1); return v
hat = [lathe([(0,.0),(.17,-.004),(.262,.012),(.300,.034),(.304,.044),(.262,.032),(.19,.026),(.0,.03)], "hat", 30, .03, 4).d(lambda v: np.stack([v[:,0],v[:,1],v[:,2]+.35*v[:,1]**2-.10*v[:,0]**2],-1)),
       lathe([(.170,.0),(.172,.03),(.160,.14),(.156,.28),(.162,.36),(.150,.40),(.166,.45),(.176,.58),(.204,.70),(.216,.735),(.206,.752),(.16,.744),(.08,.730),(0,.726)], "hat", 28, .04, 6).d(crook),
       lathe([(.176,.022),(.185,.028),(.174,.110),(.163,.116)], "band", 28, .03, 6, ink=.8).d(crook)]
hat.append(sheet(lambda U,V: ((.166)*np.cos(-.2+U*.62), (.166)*np.sin(-.2+U*.62), .30+V*.11), "coat", 6, 5, .012, .7).d(crook))   # patch
for a in (-.18,.0,.18,.36):
    for z in (.30,.41): hat.append(stroke([(.176*math.cos(a),.176*math.sin(a),z-.018),(.176*math.cos(a),.176*math.sin(a),z+.018)],.0045,1).d(crook))
tw = [(.04,.185,.07),(.05,.255,.13),(.02,.315,.20),(.03,.345,.285)]
hat += [tube(tw, [.011,.010,.008,.004], "twig", 7, 4, .8), tube([tw[1],(.09,.31,.15),(.12,.35,.19)], [.008,.006,.003], "twig", 6, 3, .8)]
for p,rz,ry,L in ((tw[3],70,-40,.10),(tw[2],150,-10,.09),((.12,.35,.19),40,-25,.10),(tw[1],120,20,.075),(tw[2],20,-35,.08)): hat.append(leaf(L,.026,"leafm",.25,.5,.008,nu=8,nv=5,ink=.6).x(p,(0,ry,rz)))
hat += [] and [stroke([(-.02+.18*math.cos(a),.02+.184*math.sin(a),z) for a in np.linspace(a0,a0+.5,5)],.004) for a0,z in ((-.6,.15),(-.9,.30),(2.4,.2))]
hat = gsum(hat)

# ------------------------------------------------------------------ torso (origin = hips)
TP = [(.0,-.03),(.078,-.02),(.082,.03),(.066,.10),(.072,.18),(.104,.29),(.118,.355),(.082,.405),(.042,.425),(0,.43)]
def tr(z): return np.interp(z, [p[1] for p in TP[1:]], [p[0] for p in TP[1:]])
EL = (.86,1.20)
def onT(a, z, l=0.): r = tr(z)+l; return arr([r*EL[0]*math.cos(a), r*EL[1]*math.sin(a), z])
def patchT(a0, a1, z0, z1, mt, l=.006, th=.014, ink=.8, nu=9, nv=9, tap=lambda z: 1.):
    def fn(U,V):
        z = lerp(z0,z1,U); a = lerp(a0,a1,V)*tap(U); r = tr(z)+l; return r*EL[0]*np.cos(a), r*EL[1]*np.sin(a), z
    return sheet(fn, mt, nu, nv, th, ink)
def lapel(s):
    def fn(U,V):
        z = lerp(.385,.13,U); w = np.interp(U,[0,.25,.42,.44,1],[.10,.34,.52,.40,.06]); a = np.interp(U,[0,1],[.40,.30])+w*V; r = tr(z)+.018-.006*V
        return r*EL[0]*np.cos(a), s*r*EL[1]*np.sin(a), z
    return sheet(fn, "band", 16, 6, .014, .8)
torso = [lathe(TP, "coat", 26, .02, 8, sm=2, ell=EL), patchT(-.46,.46,-.015,.33,"vest"), patchT(-.40,.40,.30,.415,"shirt",.010, tap=lambda u: 1-.35*u), lapel(1), lapel(-1)]
torso += [tube([onT(0,.385,.018),onT(0,.35,.028),onT(0,.30,.024),onT(0,.262,.016)], [.020,.016,.026,.008], "tie", 8, 3, .7, flat=.8), ball((.022,.028,.022),"tie",10,8,0,ink=.7).x(onT(0,.388,.024))]
torso += [ball(.0125,"brass",8,6,0,ink=.5).x(onT(0,z,.016)) for z in (.03,.10,.17,.235)] + [stroke([onT(-.02,z,.017) for z in np.linspace(-.01,.25,5)],.003)]
torso += [ball(.016,"brass",8,6,0,ink=.6).x(onT(s*.62,z,.012)) for s in (1,-1) for z in (.05,.11)]
torso += [tube([onT(s*.95,.40,.02),onT(s*.80,.33,.018),onT(s*.95,.20,.018),onT(s*1.5,.10,.016),onT(s*2.3,.08,.012)], .016, "strap", 6, 3, .7, flat=.5) for s in (1,-1)]
torso += [lathe([(.056,.0),(.068,.015),(.060,.060),(.048,.066)],"shirt",16,.02,ink=.7).x((.005,0,.395))]
def collar(U,V):
    a = .55+V*(2*math.pi-1.1); return (.070+.075*U)*np.cos(a)-.02*U, (.084+.095*U)*np.sin(a), .395+.125*U*(.55+.45*np.abs(np.sin(V*9.4)))
torso.append(sheet(collar,"coat",6,18,.016,.8)); torso = gsum(torso)

# compost backpack (torso space, sits on the back = -X)
bp = [box((.17,.30,.20),"copper",.035,.004,1).x((-.235,0,.15)), box((.05,.31,.035),"brass",.012).x((-.305,0,.085)), box((.05,.31,.03),"brass",.012).x((-.300,0,.225))]
bp += [lathe([(0,0),(.062,.004),(.070,.03),(.068,.17),(.050,.215),(.022,.235),(.024,.262),(0,.268)],"copper",18,.02,sm=2).x((-.235,-.075,.24)), lathe([(.072,0),(.077,.004),(.077,.026),(.072,.03)],"brass",18,0,ink=.6).x((-.235,-.075,.30)),
       lathe([(0,0),(.054,.002),(.056,.03),(.050,.034)],"brass",16,0,ink=.8).x((-.235,.085,.245)), lathe([(.043,0),(.045,.02),(.045,.19),(.030,.225),(0,.235)],"glass",16,.02,sm=2).x((-.235,.085,.275)), lathe([(.048,0),(.05,.006),(.05,.028),(0,.040)],"brass",16,0,ink=.8).x((-.235,.085,.475))]
for y,z,r in ((-.06,.155,.042),(.065,.15,.036)):
    bp += [lathe([(0,0),(r,.0),(r*1.05,.014),(r*.85,.022),(0,.022)],"brass",16,0,ink=.8).x(m=M((-.318,y,z),(0,-90,0))), lathe([(0,0),(r*.78,.0),(0,.004)],"dial",14,0,ink=0).x(m=M((-.342,y,z),(0,-90,0))), stroke([(-.349,y,z),(-.349,y+.017,z+.017)],.005,1)]
bp += [tube([(-.235,.085,.51),(-.24,.10,.60),(-.17,.20,.60),(-.10,.26,.46),(-.13,.25,.26),(-.20,.17,.14)], .020, "hose", 9, 5, .8)]
pack = gsum(bp).x((.045,0,.0),(4,0,0),(.86,.74,.96))
nozzle = gsum([lathe([(0,0),(.022,0),(.026,.02),(.026,.13),(.015,.15),(.012,.22),(.022,.235),(.024,.262),(0,.264)],"brass",12,.02,ink=.8), box((.016,.02,.075),"copper",.007,ink=.7).x((-.032,0,.055),(0,25,0))])

# ------------------------------------------------------------------ hands, boots, shovel
def fist(open_=0.):
    """gripping hand; grip axis = local Z, palm towards +X from the wrist (wrist at -X)"""
    g = [ball((.040,.034,.044),"skin",14,10,.03,ink=.9).x((-.018,0,0))]
    for i,z in enumerate((-.036,-.012,.012,.036)):
        g.append(tube([(-.005,.036,z*1.1),(.034+open_*.02,.034,z*1.15),(.050+open_*.07,.0,z*(1.2+.5*open_)),(.022+open_*.17,-.030+open_*.02,z*(1.25+1.1*open_))],[.0115,.0118,.0112,.0070],"skin",7,3,.65))
    g.append(tube([(-.012,-.034,.028),(.020,-.044,.030),(.044,-.030,.034)],[.012,.0115,.007],"skin",7,3,.65)); return gsum(g)
FIST = fist(); HAND = fist(1.)
CUFF = gsum([lathe([(.040,0),(.058,.002),(.064,.02),(.058,.052),(.046,.056)],"band",14,.03,ink=.9), lathe([(.036,.05),(.046,.052),(.044,.07),(.034,.072)],"shirt",12,.03,ink=.6)])
def shoe(v): v[:,2] = np.where(v[:,2]<.0, v[:,2]*.55, v[:,2]*(1-.35*np.clip(v[:,0]/.12,0,1))); v[:,1] *= 1+.18*np.clip(v[:,0]/.12,0,1); return v
BOOT = gsum([tube([(.15,0,.020),(.215,0,.022),(.250,0,.050),(.238,0,.082),(.212,0,.078)],[.030,.021,.014,.009,.004],"boot",9,4,.9), ball((.140,.046,.062),"boot",18,10,.03,4,p=.85).d(shoe).x((.045,0,.036)), lathe([(.050,.0),(.054,.012),(.042,.06),(.038,.11),(.030,.115)],"spat",16,.04,5,ell=(1.05,.92)).x((-.012,0,.050)),
             box((.05,.10,.028),"boot",.008).x((-.052,0,.014))] + [ball(.009,"boot",6,5,0,ink=0).x((.0,s*.044,z)) for s in (1,-1) for z in (.085,.120)])
def blade(U,V):
    s = V*2-1; w = np.interp(U,[0,.05,.12,.4,.62,.8,.92,1],[.06,.130,.145,.140,.118,.078,.036,.004]); return .035*s*s+.03*np.sin(U*3.1)-.035, s*w, U*.40
SH_G = [tube([(0,0,.0),(.006,.006,.2),(-.007,-.004,.42),(0,0,.66)],[.019,.017,.017,.020],"wood",9,5,.9,wobble=.12,seed=3), sheet(blade,"brass",18,11,.018).x((0,0,.72)),
        tube([(0,0,.62),(-.004,0,.72),(-.008,0,.86),(-.01,0,.96)],[.026,.025,.017,.004],"brass",9,4,.9), tube([(0,-.050,-.085),(0,.050,-.085)],.017,"wood",8,1,.9),
        tube([(0,.0,.02),(0,.045,-.02),(0,.058,-.085)],[.014,.013,.014],"brass",8,3,.8), tube([(0,0,.02),(0,-.045,-.02),(0,-.058,-.085)],[.014,.013,.014],"brass",8,3,.8)]
SHOVEL = gsum(SH_G)     # handle at -0.09, blade tip at 1.12

# ------------------------------------------------------------------ rig
def tails(sw=0., flare=0., lift=0.):
    """ragged coat tails, torso space; sw = swing towards the back, flare = outward"""
    out = []
    for s in (1,-1):
        r = np.random.RandomState(11+s); hem = np.interp(np.linspace(0,1,13), np.linspace(0,1,7), r.uniform(-.07,.09,7)); hem[1::2] += .13
        def fn(U,V,s=s):
            a = s*lerp(.78, 3.08, V); L = (.42+.13*V)*(1-lift*.3)+np.interp(V,np.linspace(0,1,13),hem)*U; r0 = .086+.100*U+flare*.10*U**1.5
            x = r0*EL[0]*np.cos(a)*(1-.15*U) - sw*U**1.6*(.35+.65*V)*.24; y = r0*EL[1]*np.sin(a)+.010*np.sin(V*13+U*2)*U
            return x, y, .035-U*L+abs(sw)*.22*U**2*V+lift*.12*U*V
        g = sheet(fn,"coat",14,37,.012,1.,back="coatin")
        if s<0: g.f = g.f[:, ::-1]
        out.append(g)
    return out

def build(root=None, hipz=.50, hip=(0,0), torso_r=(0,0,0), head_r=(0,0,0), hat_r=(0,-6,0), hat_m=None, hat_dz=0., squash=1., footL=(.0,.085,0,0), footR=(.0,-.085,0,0), footyaw=(10,-10),
          handL=None, handR=None, dirL=None, dirR=None, shovel=None, grips=(None,None), face="tired", hair=0., tail=(0,0,0), poleL=(-.6,.7,-.4), poleR=(-.6,-.7,-.4), openL=False, openR=False, noz=None, armw=1.):
    """shovel = (point, blade direction, roll) in body space; grips = shaft heights held by (left, right) hand; hands in body space"""
    up = lambda p: arr(p)+arr([0,0,.13*min(1,max(0,p[2]/.5))])
    hipz += .13; torso_r = arr(torso_r)+arr((4,7,0)); head_r = arr(head_r)+arr((-9,-13,0)); hat_r = arr(hat_r)+arr((5,0,0)); handL = None if handL is None else up(handL); handR = None if handR is None else up(handR)
    if shovel: shovel = (up(shovel[0]),)+tuple(shovel[1:])
    R = (np.eye(4) if root is None else root) @ M(sc=(1/math.sqrt(squash),1/math.sqrt(squash),squash)); out = []
    add = lambda g,m: out.append((g, R@m)); I = np.eye(4)
    T = M((hip[0],hip[1],hipz), torso_r); add(torso,T); add(pack,T)
    for t in tails(*tail): add(t,T)
    H = T @ M((.030,0,.470), arr(head_r)+arr((0,-5,0)), 1.30); add(head,H); add(FACES[face],H); add(HAIR[hair],H)
    if hat_m is None: add(hat, H@M((-.030,0,.385+hat_dz),arr(hat_r)+arr((0,-9,0)),(.98,.98,.70)))
    else: add(hat, hat_m)
    for s,(x,y,z,p) in ((1,footL),(-1,footR)):     # legs
        F = M((x,y,z),(0,p,footyaw[0] if s>0 else footyaw[1])); add(BOOT if s>0 else BOOT, F); a = xf(F,[(-.012,0,.105)])[0]; h = xf(T,[(0,s*.044,.0)])[0]
        k = ik(h,a,.300,.285,(1,s*.45,.1)); add(tube([h,lerp(h,k,.55),k,lerp(k,a,.55),a+arr([0,0,-.015])],[.046,.038,.033,.028,.030],"trous",12,6),I)
    S = None
    if shovel: S = frame_z(shovel[0],shovel[1],shovel[2] if len(shovel)>2 else (1,0,0)); add(SHOVEL,S)
    for s,hp,dr,gr,pole,op in ((1,handL,dirL,grips[0],poleL,openL),(-1,handR,dirR,grips[1],poleR,openR)):
        sh = xf(T,[(.0,s*.122,.345)])[0]
        if gr is not None:
            c = xf(S,[(0,0,gr)])[0]; ax = S[:3,2]; back = sh-c; back = back-ax*(back@ax); back /= max(np.linalg.norm(back),1e-6); hm = frame_z(c, ax*(1 if s<0 else -1), -back); w = c+back*.052
        else:
            c = arr(hp); d = arr(dr) if dr is not None else c-sh; d = d/np.linalg.norm(d); hm = frame_z(c, np.cross(d,(0,s*1.,.2)), d); w = c-d*.052
        if gr is None and dr is None: pass
        l = .235; e = ik(sh,w,l,l,pole); add(HAND if op else FIST, hm if s<0 or gr is not None else hm@M(sc=(1,-1,1)))
        add(tube([sh+arr([0,0,-.0]),lerp(sh,e,.6),e,lerp(e,w,.55),lerp(e,w,.86)],[.046*armw,.039,.035,.031,.036],"coat",12,4),I)
        dd = w-e; dd /= np.linalg.norm(dd); add(CUFF, frame_z(w-dd*.050, dd)@M(sc=(.72,.72,1.)))
        if noz is not None and s<0:
            nd = arr(noz); add(nozzle, frame_z(c-nd*.05, nd, (0,0,1))); q = c-nd*.055; bpk = xf(T,[(-.20,-.15,.12)])[0]
            add(tube([bpk, bpk+arr([.0,-.09,-.10]), lerp(bpk,q,.6)+arr([0,-.08,-.17]), q],[.019]*4,"hose",8,6,.8),I)
    return out

def V(*a): return arr(a)
CARRY = dict(shovel=((.06,.30,.20),(-.05,.10,1)), grips=(.36,None))
def pose(an, i, n):
    t = i/n; w = 2*math.pi*t; s,c = math.sin(w), math.cos(w)
    if an == "idle":
        b = s; k = c
        return build(squash=1+.03*b, torso_r=(0,2,0), head_r=(2.5*k,1,3), hat_r=(-4*b,-6-3*k,0), handR=(.03,-.235,.42+.012*b), dirR=(.2,-.12,-1), shovel=((.10,.29,.10),(-.06,.06+.015*b,1)), grips=(.50,None), hair=.0, tail=(.05*b,.05,0))
    if an == "walk":
        st = .235; up = lambda q: max(0, q); bob = abs(s); lag = abs(math.sin(w-.75)); q = 1+.15*(bob-.55)      # hops up on each stride, squashes on contact
        fL = (st*c, .080, .15*up(-s), 34*up(-s)-16*up(c)); fR = (-st*c, -.080, .15*up(s), 34*up(s)-16*up(-c))
        return build(root=M((0,0,.045*bob)), hipz=.455+.055*bob, squash=q, torso_r=(6*s,9,10*c), head_r=(-8*s,-6+7*math.cos(2*w+.6),-8*c), hat_r=(9*s,-6-9*math.cos(2*w+1.2),0), hat_dz=.075*(1-lag)*bob+.02*(1-bob), footL=fL, footR=fR,
                     handR=(.03+.24*c,-.235,.47+.07*abs(c)), dirR=(.35+1.4*c,-.05,-1), shovel=((.10-.08*c,.27,.17+.05*bob),(-.24+.10*c,.12+.06*s,1)), grips=(.42,None), hair=(0.,.5,1.,.5)[i%4], tail=(.45+.42*math.cos(2*w+2),.3,.25*lag), face="grim")
    if an == "shovel":      # wind up on the right, big flat sweep to the left
        K = [(-128,.42,-16,1.03,.0,(-.02,-.03)), (-140,.62,-24,.95,-.1,(-.05,-.05)), (-55,.40,12,.98,.6,(.03,0)), (15,.30,22,1.04,1.,(.07,0)), (95,.38,14,1.,.8,(.05,.03)), (120,.46,4,1.,.3,(.02,.02))]
        a,z,lean,q,tl,hp = K[i]; r = math.radians(a); d = V(math.cos(r),math.sin(r),(z-.36)*1.4 if i<2 else -.10); d /= np.linalg.norm(d)
        tw = max(-50,min(50,a*.42)); c0 = V(hp[0]+.02+.19*math.cos(r*.55), .20*math.sin(r*.62), z+.12)
        return build(hipz=.455, hip=hp, squash=q, torso_r=(0,lean*.6,tw), head_r=(0,-lean*.8,-tw*.75+a*.10), hat_r=(tw*.12,-6-lean*.3,0), footL=(.12,.12,0,0), footR=(-.13,-.11,0,0 if i<3 else 12), footyaw=(20,-25),
                     shovel=(c0-d*.49, d, (0,0,1)), grips=(.60,.30), hair=1. if i in(2,3,4) else .5, tail=(tl*.6,.35,.2*max(tl,0)), face="grim" if i<2 else "grin")
    if an == "dash":
        q = (.90,1.02)[i]
        return build(hipz=.40, hip=(.05,0), squash=q, torso_r=(0,38,0), head_r=(0,-26,0), hat_r=(0,-16,0), footL=(.24-.05*i,.08,.03+.05*i,-14), footR=(-.30+.03*i,-.08,.10,55), handR=(-.12,-.24,.50), dirR=(-1,-.1,.3), openR=True,
                     shovel=((.27,.24,.40),(-1,.02,.28)), grips=(.18,None), hair=1., tail=(1.35+.15*i,.35,.75), face="grin")
    if an == "scoop":
        K = [(24,.50,V(.30,0,-.62),V(.20,.02,.66),.96),(40,.42,V(.52,0,-.85),V(.13,.02,.62),.90),(26,.44,V(.90,0,-.22),V(-.24,.02,.52),1.),(-4,.50,V(.55,.0,.70),V(.08,.02,.36),1.05)]
        lean,hz,d,p,q = K[i]; d = d/np.linalg.norm(d)
        return build(hipz=hz, squash=q, torso_r=(0,lean,0), head_r=(0,-lean*.45,0), hat_r=(0,-6-lean*.25,0), footL=(.10,.10,0,0), footR=(-.11,-.10,0,10 if i<3 else 0), shovel=(p,d,(0,0,1) if abs(d[2])<.95 else (1,0,0)), grips=(.40,.08), hair=.5, tail=(.25,.2,.2), face="grin" if i==3 else "grim")
    if an == "spray":
        k = (0,1,.6)[i]
        return build(hipz=.485-.02*k, hip=(-.03*k,0), squash=1-.03*k, torso_r=(0,4-9*k,-14), head_r=(0,3*k,10), hat_r=(0,-6-8*k,0), footL=(.12,.10,0,0), footR=(-.12,-.10,0,0), handR=(.33-.05*k,-.10,.76+.03*k), dirR=(1,.05,.1), noz=(1,0,.06+.12*k), openR=False,
                     shovel=((.02,.32,.10),(-.10,.12,1)), grips=(.46,None), hair=.5+.5*(i==1), tail=(.2+.4*k,.2,0), face="grin")
    if an == "lie":        # stiff backward fall, body ends centred on the anchor
        ang = (-12,-46,-84,-90,-90)[i]; bounce = (0,0,.05,.0,0)[i]; sh = (0,.40,.64,.62,.62)[i]
        root = M((sh,0,(.0,.06,.20,.21,.20)[i]+bounce)) @ M(rot=(0,ang,0)); stiff = dict(handL=(.17,.05,.70), dirL=(.4,-1,.3), handR=(.17,-.05,.66), dirR=(.4,1,.3), openL=True, openR=True) if i>1 else dict(handL=(.10,.24,.62), dirL=(.3,.6,.2), handR=(.10,-.24,.62), dirR=(.3,-.6,.2), openL=True, openR=True)
        hm = [None, M((.10,0,1.40),(0,20,0),(.92,.92,.75)), M((.52,0,1.0),(0,70,0),(.92,.92,.75)), M((.25,0,.50),(0,100,8),(.92,.92,.75)), M((.215,0,.50),(0,94,8),(.92,.92,.75))][i]
        P = build(root=root, hipz=.50, footL=(0,.07,0,-20 if i>1 else 0), footR=(0,-.07,0,-20 if i>1 else 0), footyaw=(18,-18), hair=1. if i in(1,2) else .5, tail=(-.0,.3,.0), face="panic" if i==1 else "shut", hat_m=hm, hat_r=(0,-4,0),
                  poleL=(-.2,1,0), poleR=(-.2,-1,0), **stiff)
        a = (30,62,86,90,90)[i]; r = math.radians(a); P.append((SHOVEL, frame_z((-.38,.36,.10-.012*i),(math.sin(r),.06,math.cos(r)),(0,0,1)))); return P
    if an == "hurt":
        return build(hipz=.45, hip=(-.05,0), squash=.93, torso_r=(6,-15,10), head_r=(8,-8,0), hat_r=(8,-14,0), footL=(.12,.10,.05,-25), footR=(-.10,-.09,0,0), handR=(.14,-.24,.86), dirR=(.3,-.2,1), openR=True, shovel=((.10,.26,.16),(-.30,.08,1)), grips=(.42,None), hair=1., tail=(-.35,.4,.2), face="panic")

ANIMS = [("idle",4,5),("walk",8,12),("shovel",6,18),("dash",2,12),("scoop",4,12),("spray",3,10),("lie",5,12),("hurt",1,8)]
a = args()
if a and a[0]=="test": render_char("undertaker", pose, ANIMS, 340, 440, 330, .27, test=eval(a[1]))
else: render_char("undertaker", pose, ANIMS, 340, 440, 330, .27, only=a[0].split(",") if a else None)
