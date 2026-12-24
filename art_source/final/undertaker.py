import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
SP[0] = 0.; setup(16)          # the first model and surface, unchanged; only nose, eyes, lids and brows are new
mat("coat", "#94647a", "#6d4b66", var=.5); mat("coatin", "#4d3246"); mat("vest", "#9a9180", "#6d675c", stripe=(34,.25,"#6f6858"))
mat("trous", "#7c7a7c", "#57545c", stripe=(9,.30,"#403a44")); mat("shirt", "#e6ddc4", "#b9ad95", var=.3, hatch=.15); mat("tie", "#4a2d42")
mat("skin", "#ead9b8", "#cbb096", var=.3, hatch=.12, ns=7, flatlit=.45); mat("bag", "#8f6076", "#7a4a66", hatch=0, edge=0); mat("eye", "#f4edd2", var=.1, hatch=0, edge=.3, flatlit=.6)
mat("hair", "#54423b", "#382a2c", hatch=.2, var=.6); mat("hat", "#6b615b", "#4d454a", var=.6, gloss=.16); mat("band", "#8d4c60", "#663a50")
mat("copper", "#b87a52", "#8a5540", var=.5, gloss=.4, spots=("#6f8f70",9,.68)); mat("brass", "#c9a052", "#94713f", var=.5, gloss=.6, spots=("#7d8a55",8,.68))
mat("glass", "#a3cf6e", "#6fa858", emit=.3, hatch=0, edge=.2, gloss=.6); mat("hose", "#8aa56a", "#5c7a50", rings=(26,.35,"#4f6547")); mat("strap", "#a4683f", "#744530")
mat("wood", "#8d6243", "#5f3f30", ns=9); mat("boot", "#5b3d33", "#3a2828", gloss=.3); mat("spat", "#d9cdb2", "#a2947c", var=.45); mat("leafm", "#8fa550", "#63803f"); mat("twig", "#7d5a3d")
mat("mouth", "#4a1f30", hatch=0, edge=0); mat("teeth", "#f3ecd0", hatch=0, edge=0, flatlit=.7); mat("dial", "#efe6c8", hatch=0, edge=.2); flat("pupil", "#1a1115")

# ------------------------------------------------------------------ head (origin = neck base)
def skull(c):
    z = c[:,2]; k = 1-.40*np.clip(-z,0,1)**1.3; k *= 1-.05*np.clip(z,0,1)
    c = c.copy(); c[:,0] *= k; c[:,1] *= k; c[:,0] += .13*np.clip(-z,0,1)**2; return c
HC = arr([.02,0,.225])
def on(y, z, lift=0.):
    """point on the face at lateral y and height z (head coords)"""
    s = (z-HC[2])/.215; k = (1-.40*max(-s,0)**1.3)*(1-.05*max(s,0)); q = max(1-(y/(.185*k))**2-s*s, .02)
    return arr([HC[0]+.19*(k*math.sqrt(q)+.13*max(-s,0)**2)+lift, y, z])
EY = .080           # half the distance between the eyes
def lid(y, drop, z=.232, m="skin", tilt=0.):
    """heavy upper eyelid, a cap down to `drop` (0 open .. 1 shut); tilt > 0 lowers the outer corner (tired), < 0 the inner one (cross)"""
    s = 1 if y>0 else -1; y = s*EY; c = on(y, z, -.022); r = .058; a1 = lerp(.35, 1.75, drop)
    def fn(U,V):
        ph = (V-.5)*2.9; th = U*a1
        x,q,h = r*np.sin(th)*np.cos(ph)*1.02+0*V, r*np.sin(th)*np.sin(ph), r*np.cos(th)*1.02; t = -s*tilt; return c[0]+x+.002, c[1]+q*math.cos(t)-h*math.sin(t), c[2]+q*math.sin(t)+h*math.cos(t)
    return sheet(fn, m, 7, 11, .008, .6)
def under(y, up=.38, z=.232):
    """lower lid: cuts the bottom of the eye flat, so it never reads as a ball"""
    s = 1 if y>0 else -1; c = on(s*EY, z, -.022); r = .0565
    def fn(U,V): ph = (V-.5)*2.7; th = math.pi-U*lerp(.5,1.5,up); return c[0]+r*np.sin(th)*np.cos(ph)*1.02+0*V, c[1]+r*np.sin(th)*np.sin(ph), c[2]+r*np.cos(th)*1.0
    g = sheet(fn, "bag", 6, 11, .006, .5); g.f = g.f[:, ::-1]; return g
def eye(y, r=.052, pup=.018, look=(0,0), z=.232):
    y = EY if y>0 else -EY; c = on(y, z, -.022); d = arr([1, look[0]+(-.10 if y>0 else .10), look[1]]); d /= np.linalg.norm(d)
    return [ball((r*.9,r*1.04,r*.96), "eye", 16, 10, 0, ink=.7).x(c), ball((.012,pup,pup), "pupil", 12, 8, 0, ink=0).x(m=frame_z(c+d*r*.93, d) @ M(rot=(0,90,0)))]
def brow(y, tilt, h, w=.013):
    s = 1 if y>0 else -1; return tube([on(s*.026,.286+h-tilt,.012), on(s*.074,.299+h,.014), on(s*.126,.288+h+tilt*.6,.004)], [w*.8,w*1.15,w*.4], "hair", 7, 4, ink=.5)
def bags(): return [ball((.018,.066,.060), "bag", 16, 10, .06, 3+s, ink=0).x(on(s*EY,.214,-.006), (0,0,s*22)) for s in (1,-1)]
def mouth_line(curve, w=.052, z=.092, tilt=0): return stroke([on(t*w, z+curve*(t*t-.4)+tilt*t, .003) for t in np.linspace(-1,1,7)], .0075)
FACES = {
 "tired": bags()+eye(.070,look=(0,-.12))+eye(-.070,look=(0,-.12))+[lid(1,.66,tilt=.30),lid(-1,.60,tilt=.24),under(1),under(-1)]+[brow(1,-.004,0),brow(-1,-.004,.004),mouth_line(-.014)],
 "grim": bags()+eye(.070)+eye(-.070)+[lid(1,.60,tilt=-.34),lid(-1,.60,tilt=-.34),under(1),under(-1)]+[brow(1,.018,-.016,.016),brow(-1,.018,-.016,.016),mouth_line(-.012,.05)],
 "grin": bags()+eye(1,.054,.014)+eye(-1,.054,.013)+[lid(1,.40,tilt=-.30),lid(-1,.52,tilt=-.38),under(1,.7),under(-1,.7)]+[brow(1,-.004,.022,.014),brow(-1,.014,.014,.014)],
 "panic": bags()+eye(1,.055,.012)+eye(-1,.055,.012)+[lid(1,.34,tilt=.42),lid(-1,.34,tilt=.42),under(1,.15),under(-1,.15)]+[brow(1,-.02,.022),brow(-1,-.02,.022), ball((.012,.034,.044),"mouth",14,10,.05,ink=.5).x(on(0,.082,.0))],
 "shut": bags()+[lid(1,1),lid(-1,1),brow(1,-.01,.01),brow(-1,-.01,.01),mouth_line(-.004,.045)],
}
def grin():
    def fn(U,V):
        t = V*2-1; y = t*.072; top = .100+.030*t*t; bot = .062+.066*t*t; z = top+(bot-top)*U
        X = np.array([[on(a,b)[0] for a,b in zip(r1,r2)] for r1,r2 in zip(y+0*U,z)]); return X+.003, y+0*U, z
    g = [sheet(fn, "teeth", 5, 13, .008, .8)]
    for t in np.linspace(-.72,.72,6): g.append(stroke([on(t*.072,.099+.03*t*t,.009),on(t*.072,.064+.066*t*t,.009)],.0035,1))
    g.append(stroke([on(t*.072,.081+.048*t*t,.009) for t in np.linspace(-.9,.9,7)],.0035)); return g
FACES["grin"] += grin()
for k_,q_ in (("blink1",.5),("blink2",1.)):      # the tired face with the lids coming down
    FACES[k_] = bags()+(eye(.070,look=(0,-.12))+eye(-.070,look=(0,-.12))+[under(1),under(-1)] if q_<1 else [])+[lid(1,lerp(.66,1,q_),tilt=.30*(1-q_)),lid(-1,lerp(.60,1,q_),tilt=.24*(1-q_))]+[brow(1,-.004,-.004*q_),brow(-1,-.004,.004-.004*q_),mouth_line(-.014)]
FACES = {k:gsum(v) for k,v in FACES.items()}

head = [ball((.19,.185,.215), "skin", 26, 18, .018, 2, fn=skull).x(HC), tube([(0,0,-.06),(0,0,.08)], .055, "skin", 10, 1),
        tube([on(0,.226,-.004), on(0,.202,.012), on(0,.182,.036), on(0,.170,.008)], [.007,.0115,.0075,.007], "skin", 8, 4, .6)]
for s in (1,-1):
    head.append(ball((.026,.022,.044), "skin", 12, 8, .05, ink=.8).x((.0,s*.185,.20)))
    head.append(stroke([on(s*.112,.150,.002), on(s*.095,.118,.002), on(s*.088,.095,.002)], .005))   # hollow cheeks
head = gsum(head)
def hair_clumps(sway=0.):
    r = np.random.RandomState(5); g = [ball((.203,.203,.205), "hair", 22, 12, .06, 9).x((-.030,0,.268))]
    for i,a in enumerate(np.linspace(62, 298, 23)):
        a = math.radians(a+r.uniform(-5,5)); front = abs(math.cos(a/1.0)); d = arr([math.cos(a), math.sin(a), 0]); t = arr([-d[1],d[0],0])*r.uniform(-.06,.06)
        L = r.uniform(.8,1.25)*(.17 if math.cos(a) > .1 else .25); p0 = arr([-.02,0,.32])+d*arr([.165,.165,0]); z = arr([0,0,1])
        g.append(tube([p0, p0+d*.045-z*L*.35+t*.4, p0+d*(.052+sway*.03)-z*L*.75+t, p0+d*(.105+r.uniform(-.02,.05)+sway*.06)-z*L*r.uniform(.80,1.08)+t*1.8], [.036,.040,.027,.003], "hair", 7, 4, .9, flat=.6, seed=i))
    for y,L,k in ((-.10,.045,-.02),(-.055,.030,.012),(-.01,.060,-.022),(.035,.034,.015),(.085,.05,.02)):   # ragged fringe
        g.append(tube([(.135,y*.9,.395), (.192-abs(y)*.35,y,.352), (.203-abs(y)*.45,y+k,.338-L)], [.030,.027,.003], "hair", 7, 4, .6))
    for s in (1,-1):   # forelocks at the temples
        g.append(tube([(.12,s*.12,.36), (.178,s*.130,.30), (.190,s*.142,.245), (.200,s*.165,.215)], [.022,.022,.013,.003], "hair", 7, 4, .8))
    return gsum(g)
_ha = {}
def HAIR(k):
    k = round(min(max(k,-.5),1.6)*8)/8
    if k not in _ha: _ha[k] = hair_clumps(k)
    return _ha[k]

# ------------------------------------------------------------------ hat (origin = brim centre)
def crook(v):
    z = np.clip(v[:,2],0,1); v[:,0] -= .10*z**1.6+.05*np.sin(z*9)*z; v[:,1] += .16*z**1.8; return v
hat = [lathe([(0,.0),(.17,-.004),(.262,.012),(.300,.034),(.304,.044),(.262,.032),(.19,.026),(.0,.03)], "hat", 30, .03, 4).d(lambda v: np.stack([v[:,0],v[:,1],v[:,2]+.35*v[:,1]**2-.10*v[:,0]**2],-1)),
       lathe([(.176,.0),(.180,.03),(.176,.12),(.184,.24),(.212,.385),(.222,.425),(.214,.440),(.18,.436),(.10,.424),(0,.420)], "hat", 28, .035, 6).d(crook),
       lathe([(.183,.022),(.192,.028),(.190,.095),(.181,.100)], "band", 28, .03, 6, ink=.8).d(crook)]
hat.append(sheet(lambda U,V: ((.206+.006*V)*np.cos(.5+U*.42), (.206+.006*V)*np.sin(.5+U*.42), .20+V*.085), "coat", 6, 5, .012, .7).d(crook))   # patch
for a in (.45,.62,.80,.97): hat.append(stroke([(.222*math.cos(a),.222*math.sin(a)+.03,.186),(.222*math.cos(a),.222*math.sin(a)+.03,.212)],.004,1))
tw = [(.04,.185,.07),(.05,.255,.13),(.02,.315,.20),(.03,.345,.285)]
hat += [tube(tw, [.011,.010,.008,.004], "twig", 7, 4, .8), tube([tw[1],(.09,.31,.15),(.12,.35,.19)], [.008,.006,.003], "twig", 6, 3, .8)]
for p,rz,ry,L in ((tw[3],70,-40,.10),(tw[2],150,-10,.09),((.12,.35,.19),40,-25,.10),(tw[1],120,20,.075),(tw[2],20,-35,.08)): hat.append(leaf(L,.026,"leafm",.25,.5,.008,nu=8,nv=5,ink=.6).x(p,(0,ry,rz)))
hat += [stroke([(-.02+.18*math.cos(a),.02+.184*math.sin(a),z) for a in np.linspace(a0,a0+.5,5)],.004) for a0,z in ((-.6,.15),(-.9,.30),(2.4,.2))]
hat = gsum(hat)

# ------------------------------------------------------------------ torso (origin = hips)
TP = [(.0,-.03),(.118,-.02),(.128,.03),(.122,.10),(.138,.20),(.158,.30),(.150,.365),(.105,.405),(.055,.425),(0,.43)]
def tr(z): return np.interp(z, [p[1] for p in TP[1:]], [p[0] for p in TP[1:]])
EL = (.86,1.12)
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
torso += [lathe([(.075,.0),(.090,.015),(.080,.055),(.066,.060)],"shirt",16,.02,ink=.7).x((.005,0,.395))]
def collar(U,V):
    a = .55+V*(2*math.pi-1.1); return (.092+.045*U)*np.cos(a), (.105+.060*U)*np.sin(a), .425+.045*np.sin(U*3.0)+.012*U
torso.append(sheet(collar,"band",6,18,.016,.8)); torso = gsum(torso)

# compost backpack (torso space, sits on the back = -X)
bp = [box((.17,.30,.20),"copper",.035,.004,1).x((-.235,0,.15)), box((.05,.31,.035),"brass",.012).x((-.305,0,.085)), box((.05,.31,.03),"brass",.012).x((-.300,0,.225))]
bp += [lathe([(0,0),(.062,.004),(.070,.03),(.068,.17),(.050,.215),(.022,.235),(.024,.262),(0,.268)],"copper",18,.02,sm=2).x((-.235,-.075,.24)), lathe([(.072,0),(.077,.004),(.077,.026),(.072,.03)],"brass",18,0,ink=.6).x((-.235,-.075,.30)),
       lathe([(0,0),(.054,.002),(.056,.03),(.050,.034)],"brass",16,0,ink=.8).x((-.235,.085,.245)), lathe([(.043,0),(.045,.02),(.045,.19),(.030,.225),(0,.235)],"glass",16,.02,sm=2).x((-.235,.085,.275)), lathe([(.048,0),(.05,.006),(.05,.028),(0,.040)],"brass",16,0,ink=.8).x((-.235,.085,.475))]
for y,z,r in ((-.06,.155,.042),(.065,.15,.036)):
    bp += [lathe([(0,0),(r,.0),(r*1.05,.014),(r*.85,.022),(0,.022)],"brass",16,0,ink=.8).x(m=M((-.318,y,z),(0,-90,0))), lathe([(0,0),(r*.78,.0),(0,.004)],"dial",14,0,ink=0).x(m=M((-.342,y,z),(0,-90,0))), stroke([(-.349,y,z),(-.349,y+.017,z+.017)],.005,1)]
bp += [tube([(-.235,.085,.51),(-.24,.10,.60),(-.17,.20,.60),(-.10,.26,.46),(-.13,.25,.26),(-.20,.17,.14)], .020, "hose", 9, 5, .8)]
pack = gsum(bp)
nozzle = gsum([lathe([(0,0),(.022,0),(.026,.02),(.026,.13),(.015,.15),(.012,.22),(.022,.235),(.024,.262),(0,.264)],"brass",12,.02,ink=.8), box((.016,.02,.075),"copper",.007,ink=.7).x((-.032,0,.055),(0,25,0))])

# ------------------------------------------------------------------ hands, boots, shovel
def fist(open_=0.):
    """gripping hand; grip axis = local Z, palm towards +X from the wrist (wrist at -X)"""
    g = [ball((.050,.044,.052),"skin",14,10,.03,ink=.9).x((-.018,0,0))]
    for i,z in enumerate((-.036,-.012,.012,.036)):
        g.append(tube([(-.005,.036,z*1.1),(.034+open_*.02,.034,z*1.15),(.046+open_*.05,.0-open_*.0,z*1.2),(.022+open_*.09,-.026+open_*.02,z*1.25)],[.015,.0155,.0145,.011],"skin",7,3,.65))
    g.append(tube([(-.012,-.034,.028),(.020,-.044,.030),(.044,-.030,.034)],[.016,.0155,.011],"skin",7,3,.65)); return gsum(g)
FIST = fist(); HAND = fist(1.)
CUFF = gsum([lathe([(.040,0),(.058,.002),(.064,.02),(.058,.052),(.046,.056)],"band",14,.03,ink=.9), lathe([(.036,.05),(.046,.052),(.044,.07),(.034,.072)],"shirt",12,.03,ink=.6)])
def shoe(v): v[:,2] = np.where(v[:,2]<.0, v[:,2]*.55, v[:,2]*(1-.35*np.clip(v[:,0]/.12,0,1))); v[:,1] *= 1+.18*np.clip(v[:,0]/.12,0,1); return v
BOOT = gsum([ball((.128,.060,.066),"boot",18,10,.03,4,p=.85).d(shoe).x((.045,0,.036)), lathe([(.066,.0),(.072,.012),(.062,.06),(.058,.10),(.050,.105)],"spat",16,.04,5,ell=(1.05,.92)).x((-.012,0,.050)),
             box((.05,.10,.028),"boot",.008).x((-.052,0,.014))] + [ball(.009,"boot",6,5,0,ink=0).x((.02,s*.056,z)) for s in (1,-1) for z in (.085,.115)])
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
        r = np.random.RandomState(11+s); hem = np.interp(np.linspace(0,1,13), np.linspace(0,1,7), r.uniform(-.045,.045,7)); hem[1::2] += .035
        def fn(U,V,s=s):
            a = s*lerp(.78, 3.08, V); L = (.31+.10*V)*(1-lift*.3)+np.interp(V,np.linspace(0,1,13),hem)*U; r0 = .128+.050*U+flare*.10*U**1.5
            x = r0*EL[0]*np.cos(a)*(1-.15*U) - sw*U**1.6*(.35+.65*V)*.24; y = r0*EL[1]*np.sin(a)+.010*np.sin(V*13+U*2)*U
            return x, y, .035-U*L+abs(sw)*.22*U**2*V+lift*.12*U*V
        g = sheet(fn,"coat",12,17,.014,1.,back="coatin")
        if s<0: g.f = g.f[:, ::-1]
        out.append(g)
    return out

CROWN_ = [False]; SCALP = gsum([ball((.196,.198,.150),"hair",22,12,.05,9).x((-.026,0,.335))]+[tube([(-.03,0,.475),(-.03+.13*math.cos(a),.13*math.sin(a),.445),(-.03+.20*math.cos(a+.3),.20*math.sin(a+.3),.345)],[.020,.026,.004],"hair",7,3,.7) for a in np.linspace(0,5.7,11)]+[tube([(-.05,.02,.47),(-.09,.05,.54),(-.15,.05,.56)],[.018,.012,.002],"hair",6,3,.7)])
def build(root=None, hipz=.50, hip=(0,0), torso_r=(0,0,0), head_r=(0,0,0), hat_r=(0,-6,0), hat_m=None, hat_dz=0., squash=1., footL=(.0,.085,0,0), footR=(.0,-.085,0,0), footyaw=(10,-10),
          handL=None, handR=None, dirL=None, dirR=None, shovel=None, grips=(None,None), face="tired", hair=0., tail=(0,0,0), poleL=(-.6,.7,-.4), poleR=(-.6,-.7,-.4), openL=False, openR=False, noz=None, armw=1.):
    """shovel = (point, blade direction, roll) in body space; grips = shaft heights held by (left, right) hand; hands in body space"""
    R = (np.eye(4) if root is None else root) @ M(sc=(1/math.sqrt(squash),1/math.sqrt(squash),squash)); out = []
    add = lambda g,m: out.append((g, R@m)); I = np.eye(4)
    T = M((hip[0],hip[1],hipz), torso_r); add(torso,T); add(pack,T)
    for t in tails(*tail): add(t,T)
    H = T @ M((.012,0,.415), arr(head_r)+arr((0,-5,0)), 1.24); add(head,H); add(FACES[face],H); add(HAIR(hair),H)
    if CROWN_[0]: add(SCALP,H)
    if hat_m is None: add(hat, H@M((-.030,0,.350+hat_dz),arr(hat_r)+arr((0,-9,0)),(.92,.92,.72)))
    else: add(hat, hat_m)
    for s,(x,y,z,p) in ((1,footL),(-1,footR)):     # legs
        F = M((x,y,z),(0,p,footyaw[0] if s>0 else footyaw[1])); add(BOOT if s>0 else BOOT, F); a = xf(F,[(-.012,0,.105)])[0]; h = xf(T,[(0,s*.062,.0)])[0]
        k = ik(h,a,.235,.215,(1,s*.25,.1)); add(tube([h,lerp(h,k,.55),k,lerp(k,a,.55),a+arr([0,0,-.015])],[.074,.066,.056,.054,.058],"trous",12,4),I)
    S = None
    if shovel: S = frame_z(shovel[0],shovel[1],shovel[2] if len(shovel)>2 else (1,0,0)); add(SHOVEL,S)
    for s,hp,dr,gr,pole,op in ((1,handL,dirL,grips[0],poleL,openL),(-1,handR,dirR,grips[1],poleR,openR)):
        sh = xf(T,[(.0,s*.150,.345)])[0]
        if gr is not None:
            c = xf(S,[(0,0,gr)])[0]; ax = S[:3,2]; back = sh-c; back = back-ax*(back@ax); back /= max(np.linalg.norm(back),1e-6); hm = frame_z(c, ax*(1 if s<0 else -1), -back); w = c+back*.052
        else:
            c = arr(hp); d = arr(dr) if dr is not None else c-sh; d = d/np.linalg.norm(d); hm = frame_z(c, np.cross(d,(0,s*1.,.2)), d); w = c-d*.052
        if gr is None and dr is None: pass
        l = .19; e = ik(sh,w,l,l,pole); add(HAND if op else FIST, hm if s<0 or gr is not None else hm@M(sc=(1,-1,1)))
        add(tube([sh+arr([0,0,-.0]),lerp(sh,e,.6),e,lerp(e,w,.55),lerp(e,w,.86)],[.066*armw,.060,.052,.048,.047],"coat",12,4),I)
        dd = w-e; dd /= np.linalg.norm(dd); add(CUFF, frame_z(w-dd*.062, dd))
        if noz is not None and s<0:
            nd = arr(noz); add(nozzle, frame_z(c-nd*.05, nd, (0,0,1))); q = c-nd*.055; bpk = xf(T,[(-.20,-.15,.12)])[0]
            add(tube([bpk, bpk+arr([.0,-.09,-.10]), lerp(bpk,q,.6)+arr([0,-.08,-.17]), q],[.019]*4,"hose",8,6,.8),I)
    return out

def V(*a): return arr(a)
REST = dict(root=(0.,0.,0.,0.,0.,0.), hipz=.50, hip=(0.,0.), squash=1., torso_r=(0.,2.,0.), head_r=(0.,1.,3.), hat_r=(0.,-6.,0.), hat_dz=0., footL=(0.,.085,0.,0.), footR=(0.,-.085,0.,0.), footyaw=(10.,-10.),
            handR=(.03,-.235,.42), dirR=(.2,-.12,-1.), shovel=((.10,.29,.10),(-.06,.06,1.),(1.,0.,0.)), gripL=.50, hair=0., tail=(0.,.05,0.), face="tired")
def K(**kw): return {**REST, **kw}
def make(d):
    d = dict(d); x = d.pop("root"); gl = d.pop("gripL"); gr = d.pop("gripR",None)
    return build(root=M(x[:3])@M(rot=x[3:]), grips=(gl,gr), **d)
def loose(D, dt, loop=False, rest=None):
    """hat, hair and coat tails hang on springs: they lag behind the body, swing past it and settle"""
    A_ = lambda f: arr([f(d) for d in D]); sig = [(lambda d:d["torso_r"][1]+d["head_r"][1]*.7+110*d["hip"][0],3.0,.24),(lambda d:d["torso_r"][0]+.5*d["torso_r"][2],2.6,.24),(lambda d:d["hipz"]+.6*(d["squash"]-1)+d["root"][2],4.4,.30)]
    (l,la),(q,qa),(h,ha) = [(A_(f),follow(A_(f),dt,fr,dm,loop,None if rest is None else arr(f(rest)))) for f,fr,dm in sig]
    for i,d in enumerate(D):
        a = float(np.clip(l[i]-la[i],-34,34)); b = float(np.clip(q[i]-qa[i],-34,34)); c = float(np.clip(h[i]-ha[i],-.12,.12)); tl = d["tail"]; hr = d["hat_r"]
        d["hat_r"] = (hr[0]-.30*b,hr[1]-.45*a,hr[2]); d["hat_dz"] += max(0.,-c)*.75; d["hair"] = float(np.clip(d["hair"]+.022*a+abs(b)*.008,-.3,1.5)); d["tail"] = (float(np.clip(tl[0]+.022*a,-.6,1.7)),float(np.clip(tl[1]+abs(b)*.010+max(0,-c)*2.,0,.8)),float(np.clip(tl[2]-c*3.2,-.2,.9)))
    return D
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle":           # breath, a slow shift of weight, a blink
        D = []
        for i,w in enumerate(T):
            b = math.sin(w-.35*math.sin(w)); bl = BLINK.get(i,0.)
            D.append(K(squash=1+.030*b, hip=(0.,.008*math.sin(w-.3)), torso_r=(.9*math.sin(w-.3),2+1.0*b,0), head_r=(2.4*math.sin(w-1.1),1-1.6*math.sin(w-.7),3+2*math.sin(w-1.6)), hat_r=(-3*math.sin(w-1.4),-6-2.5*math.sin(w-1.2),0), handR=(.03+.006*math.sin(w-1),-.235,.42+.013*math.sin(w-.5)), shovel=((.10,.29,.10),(-.06,.06+.016*math.sin(w-.8),1),(1,0,0)), tail=(.06*math.sin(w-1.3),.05+.03*b,.02*b), hair=.10+.10*math.sin(w-1.5), face="blink2" if bl>.8 else "blink1" if bl else "tired"))
        return D
    if an=="walk":
        D = []
        for i,w in enumerate(T):
            s,c = math.sin(w),math.cos(w); up = lambda q: max(0.,q); q = (2*i/n)%1; bob = abs(s); st = .235
            sq = track([(0.,.915),(.16,1.0),(.32,1.055),(.55,1.02),(.82,1.03),(1.,.915)],q,True)
            fL = (st*c,.080,.15*up(-s)**.9,34*up(-s)-16*up(c)); fR = (-st*c,-.080,.15*up(s)**.9,34*up(s)-16*up(-c))
            D.append(K(root=(0,0,.045*bob,0,0,0), hipz=.455+.055*bob, squash=sq, torso_r=(6*s,9+2*math.cos(2*w),10*c), head_r=(-7*s,-6+5*math.cos(2*w+.6),-8*c), hat_r=(3*s,-6,0), footL=fL, footR=fR, handR=(.03+.24*c,-.235,.47+.07*c*c), dirR=(.35+1.4*c,-.05,-1), shovel=((.10-.08*c,.27,.17+.05*bob),(-.24+.10*c,.12+.06*s,1),(1,0,0)), gripL=.42, hair=.45, tail=(.42+.16*math.cos(2*w+2),.28,.08), face="grim"))
        return loose(D,1/24,True)
    if an=="shovel":         # .3 s: wind up on the right, one big flat sweep to the left, swing past, back to the shoulder
        KS = [(0.,(-118,.36,-10,1.02,0.,0.,-.02)),(.14,(-142,.62,-24,.93,-.1,-.05,-.05)),(.26,(-128,.58,-20,.95,0.,-.04,-.04)),(.40,(-50,.40,12,1.03,.7,.03,0.)),(.52,(28,.29,22,1.06,1.05,.08,.01)),(.64,(98,.36,15,.96,.8,.05,.03)),(.76,(128,.45,6,.97,.35,.02,.03)),(.88,(116,.45,3,1.01,.2,.01,.02)),(1.,(104,.42,2,1.,.1,0.,.01))]; D = []
        for i in range(n):
            t = (i+1)/n if i else .06; a,z,lean,q,tl,hx_,hy = track(KS,t); g = 1-ease((t-.82)/.26); g0 = ease(t/.10) if t<.10 else 1.; g = min(g,g0); a_ = math.radians(a); zz = lerp((z-.36)*1.4,-.10,ease((t-.28)/.12)); d = V(math.cos(a_),math.sin(a_),zz); d /= np.linalg.norm(d)
            tw = max(-50,min(50,a*.42)); c0 = V(hx_+.02+.19*math.cos(a_*.55),.20*math.sin(a_*.62),z+.12); p0 = c0-d*.49; cd,cp = arr(REST["shovel"][1]),arr(REST["shovel"][0]); cd = cd/np.linalg.norm(cd)
            dd = lerp(cd,d,g); dd /= np.linalg.norm(dd); pp = lerp(cp,p0,g); rl = lerp(arr([1,0,0]),arr([0,0,1]),g); full = g>.55
            e = dict(hipz=lerp(.50,.455,g), hip=(hx_*g,hy*g), squash=lerp(1,q,g), torso_r=(0,lerp(2,lean*.6,g),tw*g), head_r=(0,lerp(1,-lean*.8,g),lerp(3,-tw*.75+a*.10,g)), hat_r=(tw*.06*g,-6-lean*.15*g,0), footL=(.12*g,lerp(.085,.12,g),0,0), footR=(-.13*g,lerp(-.085,-.11,g),0,12*ease((t-.4)/.2)*g), footyaw=(lerp(10,20,g),lerp(-10,-25,g)),
                     shovel=(pp,dd,rl), gripL=lerp(.50,.60,g), hair=.4*g, tail=(tl*.45,.35*g,.12*max(tl,0)), face="grim" if t<.30 else "grin" if g>.5 else "grim")
            if full: e["gripR"] = .30
            else: q_ = (g/.55); e["handR"] = tuple(lerp(arr(REST["handR"]),pp+dd*.30,q_)); e["dirR"] = (.2+.6*q_,-.12,-1+.8*q_)
            D.append(K(**e))
        D = loose(D,.03,False,REST); D[-1]["hat_dz"] *= .5; return D
    if an=="dash":           # loops: the game shows it for as long as the dash lasts
        D = []
        for i,w in enumerate(T):
            s,c = math.sin(w),math.cos(w); D.append(K(hipz=.40+.010*s, hip=(.05,0.), squash=.96+.05*c, torso_r=(2*s,38+2*c,0), head_r=(-2*s,-26,0), hat_r=(4*math.sin(w-1),-17-4*math.cos(w-1),0), hat_dz=.02+.015*s, footL=(.21+.05*c,.08,.05+.03*s,-14+6*s), footR=(-.28-.05*c,-.08,.10-.02*s,55+6*c), handR=(-.12-.02*c,-.24,.50+.02*s), dirR=(-1,-.1,.3), openR=True, shovel=((.27,.24,.40+.012*s),(-1,.02+.03*c,.28),(1,0,0)), gripL=.18, hair=1.05+.22*s, tail=(1.42+.16*math.sin(w-.8),.35+.08*c,.75+.10*math.sin(w-1.6)), face="grin"))
        return D
    if an=="scoop":          # dig in, heave, toss it over the shoulder into the pack, shake
        S_ = lambda lean,hz,d,p,q,tl,hd=0.: K(hipz=hz, squash=q, torso_r=(0,lean,0), head_r=(0,-lean*.45+hd,0), hat_r=(0,-6-lean*.12,0), footL=(.10,.10,0,0), footR=(-.11,-.10,0,6), shovel=(p,tuple(arr(d)/np.linalg.norm(d)),(0,0,1)), gripL=.40, gripR=.08, hair=.45, tail=(tl,.2,.15), face="grim")
        KS = [(0.,S_(20,.50,(.30,0,-.62),(.20,.02,.68),1.02,.2)),(.10,S_(16,.51,(.26,0,-.60),(.16,.02,.75),1.05,.2)),(.26,S_(43,.41,(.52,0,-.85),(.14,.02,.59),.88,.35)),(.36,S_(38,.42,(.62,0,-.74),(.06,.02,.60),.92,.3)),(.52,S_(22,.45,(.92,0,-.12),(-.24,.02,.52),1.02,.2)),(.66,S_(-9,.51,(.45,0,.78),(.08,.02,.38),1.08,.1,-6)),(.76,S_(-5,.49,(.56,0,.66),(.09,.02,.40),.97,.2)),(.86,S_(4,.49,(.80,0,.22),(.12,.02,.50),1.,.2)),(1.,S_(20,.50,(.30,0,-.62),(.20,.02,.68),1.02,.2))]; D = []
        for i in range(n):
            d = track(KS,i/n,True); v = arr(d["shovel"][1]); d["shovel"] = (d["shovel"][0],tuple(v/np.linalg.norm(v)),(0,0,1)); d["face"] = "grin" if .55<=i/n<.85 else "grim"; D.append(d)
        return loose(D,1/18,True)
    if an=="spray":          # leans back against the pump, which thumps twice a round
        D = []
        for i,w in enumerate(T):
            k = .80+.20*math.sin(2*w); j = math.sin(2*w-.9); D.append(K(hipz=.485-.02*k, hip=(-.03*k,0.), squash=1-.035*k, torso_r=(1.2*math.sin(w),4-9*k,-14+3*math.sin(w)), head_r=(0,3*k,10-2*math.sin(w)), hat_r=(2*math.sin(w-1),-6-7*k-2*j,0), hat_dz=.010+.010*j, footL=(.12,.10,0,0), footR=(-.12,-.10,0,0), handR=(.33-.05*k,-.10+.012*math.sin(w),.76+.03*k), dirR=(1,.05,.1), noz=(1,.05*math.sin(w),.06+.12*k), shovel=((.02,.32,.10),(-.10,.12+.015*j,1),(1,0,0)), gripL=.46, hair=.65+.25*j, tail=(.45+.16*j,.2+.05*k,.05*j), face="grin"))
        return D
    # lie: startled hop, stiff fall backwards, bounce, hat and shovel come to rest. The hurt frames follow below
    if an=="hurt":
        H = lambda k,j: K(hipz=.45, hip=(-.05-.012*k,0.), squash=.93+.04*j, torso_r=(6+3*j,-15-3*k,10+4*j), head_r=(8-5*j,-8-4*k,-3*j), hat_r=(8+5*k,-14-5*j,0), hat_dz=.03+.02*k, footL=(.12,.10,.05+.015*j,-25-4*j), footR=(-.10,-.09,0,0), handR=(.14,-.24-.01*j,.86+.02*k), dirR=(.3,-.2,1), openR=True, shovel=((.10,.26,.16),(-.30-.03*k,.08+.03*j,1),(1,0,0)), gripL=.42, hair=1.+.15*k, tail=(-.35-.12*j,.4+.05*k,.2+.1*k), face="panic")
        return [H(1.,0.),H(0.,1.),H(-1.,0.),H(0.,-1.)]
def lie(t):
    up = lambda *k: track(list(k),t)
    ang = up((0.,2.),(.13,7.),(.26,-10.),(.42,-46.),(.56,-86.),(.63,-94.),(.71,-83.),(.80,-91.),(.88,-88.),(1.,-90.)); sh = up((0.,0.),(.13,.02),(.42,.38),(.58,.63),(1.,.62)); z = up((0.,0.),(.13,-.01),(.24,.09),(.42,.08),(.56,.17),(.62,.18),(.71,.245),(.80,.19),(.88,.21),(1.,.20)); sq = up((0.,1.),(.12,.90),(.24,1.08),(.45,1.03),(.60,.95),(.72,1.02),(1.,1.))
    g = ease(t/.30); st = ease((t-.34)/.24); hl = lerp(arr((.09,.29,.60)),lerp(arr((.16,.34,.74)),arr((.25,.255,.665)),st),g); hr = lerp(arr((.03,-.235,.42)),lerp(arr((.16,-.34,.74)),arr((.25,-.255,.635)),st),g)
    hat_ = None if t<.26 else up((.26,((-.02,0.,1.42),(0.,-10.,0.))),(.40,((.16,.02,1.52),(0.,26.,4.))),(.56,((.52,.03,1.06),(0.,72.,10.))),(.68,((.32,.01,.64),(0.,76.,9.))),(.78,((.30,0.,.70),(0.,52.,6.))),(.88,((.275,0.,.65),(0.,63.,9.))),(1.,((.28,0.,.66),(0.,60.,8.))))          # caught and held to his chest by the brim, crown towards the chin: NEVER upright on his hips
    P = build(root=M((sh,0,z))@M(rot=(0,ang,0)), hipz=.50, squash=sq, torso_r=(0,lerp(2,0,g),0), head_r=(0,1-6*math.sin(math.pi*min(t/.6,1)),3*(1-g)), footL=(.10*math.sin(math.pi*min(t/.5,1)),lerp(.085,.07,st),.05*math.sin(math.pi*min(t/.5,1)),-20*st), footR=(0,-lerp(.085,.07,st),0,-20*st), footyaw=(lerp(10,18,g),lerp(-10,-18,g)), hair=up((0.,0.),(.3,.9),(.5,1.3),(.64,.2),(.78,.8),(1.,.5)), tail=(up((0.,0.),(.3,-.35),(.5,-.5),(.66,.25),(.8,-.1),(1.,0.)),.3*g,0.),
              face="tired" if t<.10 else "panic" if t<.56 else "shut", hat_m=None if hat_ is None else M(hat_[0],hat_[1],(.92,.92,.74)), hat_r=(0,-6-18*ease((t-.10)/.16),0), hat_dz=.05*ease((t-.12)/.14), poleL=(-.2,1,0), poleR=(-.2,-1,0), handL=hl, dirL=tuple(lerp(arr((.2,.2,-.6)),lerp(arr((.3,.6,.5)),arr((.55,-1,.25)),st),g)), handR=hr, dirR=tuple(lerp(arr((.2,-.12,-1)),lerp(arr((.3,-.6,.5)),arr((.55,1,.25)),st),g)), openL=t>.12, openR=t>.12)
    a = up((0.,-3.),(.14,4.),(.40,46.),(.56,88.),(.64,91.),(.72,83.),(.82,91.),(1.,90.)); r = math.radians(a); q = ease((t-.10)/.46); P.append((SHOVEL, frame_z(lerp(arr((.10,.29,.10)),arr((-.38,.36,.055)),q),(math.sin(r),.06,math.cos(r)),tuple(lerp(arr((1.,0,0)),arr((0,0,1.)),q))))); return P
_fr = {}
def pose(an, i, n):
    if an=="lie": return lie((i+1)/n)
    if an not in _fr: _fr[an] = frames(an,n)
    return make(_fr[an][i])

ANIMS = [("idle",18,15),("walk",16,24),("shovel",10,33),("dash",6,33),("scoop",12,18),("spray",12,18),("lie",12,34),("hurt",4,20)]
def grabbed(g):          # pulled under by the ankle: claws at the floor, hangs on to the edge, and the hat goes last. Same clock as grabs.py
    import cleft; R = cleft.root(g); inv = np.linalg.inv(R); up = lambda *k: track([(a,b) for a,b in k],g); C = cleft.RIMX
    ang = cleft.path(g)[1]; lay = ease((g-6)/3.)*(1-ease((g-15.5)/3)); sh = lambda s: xf(R,[(.02,s*.17,.85)])[0]
    hands = []
    for s in (1,-1):          # in the world: up in alarm, out to break the fall, clawing by turns, over the edge
        cl = .5+.5*math.sin(g*1.9+(0 if s>0 else math.pi)); a = arr((.16,s*.36,1.02+.05*cl)) if g>1 else arr((.10,s*.25,.46)); b = arr((R[0,3]+1.16+.17*cl,s*(.22+.05*(1-cl)),.045+.10*(1-cl)*(g>9))); c = arr((C+.17+.05*cl,s*.25,.035))
        p = lerp(lerp(xf(R,[a])[0],b,ease((g-6)/2.5)),c,ease((g-15)/2.)); S_ = sh(s); d = p-S_; L = np.linalg.norm(d); p = S_+d*min(1,.375/max(L,1e-6)); w = lerp(arr((.2,s*.3,1.)),arr((1.,-s*.12,-.35)),ease((g-6)/3)); hands.append((tuple(xf(inv,[p])[0]),tuple(inv[:3,:3]@w)))
    fl = up((0,(.0,.085,0.,0.)),(4,(.0,.085,0.,0.)),(5,(.02,.085,.0,0.)),(6.4,(-.20,.085,.16,50.)),(8,(-.06,.08,.02,60.)),(10,(0.,.075,.0,70.)),(24,(0.,.065,.0,70.))); fr = up((0,(.0,-.085,0.,0.)),(4,(.04,-.095,0.,0.)),(6.5,(.10,-.09,.02,-10.)),(8.5,(-.10,-.09,.13,60.)),(12,(0.,-.09,.02,70.)),(24,(0.,-.065,0.,70.)))
    hd = up((0,(0.,2.,3.)),(1.2,(0.,30.,14.)),(3,(0.,24.,10.)),(4.6,(0.,-6.,0.)),(6.5,(4.,-18.,0.)),(9,(0.,-46.,0.)),(12,(5.,-60.,-6.)),(15,(-5.,-58.,6.)),(18,(0.,-14.,0.)),(20,(0.,-26.,0.)),(24,(0.,-30.,0.)))
    if g < 17: hat_ = None
    else: hat_ = M(*up((17,((C+.02,0.,.78),(0.,-14.,0.))),(18.4,((C+.12,.02,1.12),(10.,-30.,20.))),(20,((C+.30,.05,.46),(-6.,12.,40.))),(21,((C+.32,.06,.03),(0.,-3.,44.))),(21.6,((C+.32,.06,.10),(4.,-12.,46.))),(22.,((C+.14,.05,.03),(0.,4.,50.))),(22.5,((C-.08,.03,.0),(0.,-26.,56.))),(23,((C-.26,.0,-.30),(0.,-54.,60.))),(24,((C-.34,.0,-.80),(0.,-70.,60.)))),(1.1,1.1,.88))
    P = build(root=R, hipz=.50, squash=up((0,1.),(4.,1.02),(5.,.90),(6.4,1.10),(8.6,1.04),(9.3,.92),(10.5,1.),(24,1.)), torso_r=(6*lay*math.sin(g*1.9),up((0,2.),(4.5,-8.),(6.5,6.),(9,-10.),(15,-14.),(18,0.),(24,0.)),7*lay*math.sin(g*1.9)), head_r=hd, footL=fl, footR=fr,
              handL=hands[0][0], dirL=hands[0][1], handR=hands[1][0], dirR=hands[1][1], openL=g>1, openR=g>1, poleL=(-.4,1,.2), poleR=(-.4,-1,.2), hat_dz=up((0,0.),(4.4,.01),(5.4,.06),(7,.05),(8.2,.12),(9.2,.20),(10.4,-.0),(12,.03),(13,0.),(15,.03),(16,0.),(17,0.)), hat_r=(0,up((0,-6.),(5,-12.),(8,12.),(10,-8.),(17,-10.)),0), hat_m=None if hat_ is None else inv@hat_,
              hair=up((0,.1),(5,.2),(7,1.4),(9.5,.3),(12,1.),(16,.8),(18,.2),(24,1.2)), tail=(up((0,0.),(6,-.3),(8,.9),(10,.1),(16,.3),(24,.2)),.2+.2*lay,up((0,0.),(8,.5),(11,.1),(24,.6))), face="tired" if g<2 else "panic")
    a = up((0,0.),(3,0.),(6,40.),(8,84.),(9,90.),(24,90.)); q = ease((g-3)/5); r = math.radians(a); sl = up((0,0.),(16.,0.),(18.4,.70),(20.2,1.60),(21.6,2.5),(24,3.2)); tip = up((0,0.),(18.,0.),(20.2,40.),(21.6,72.),(24,80.)); dr = arr((math.sin(r),.35*q,math.cos(r))); p0 = lerp(arr((.10,.29,.10)),arr((-.10,.55,.055)),q)          # the shovel falls beside him and slides in after him
    if sl > 0: p0 = p0-arr((sl,.18*sl,0)); t_ = math.radians(tip); dr = arr((math.cos(t_),.35,math.sin(t_))); p0 = p0-arr((0,0,.9*math.sin(t_)+1.6*ease((g-19.8)/2.2)))
    P.append((SHOVEL,frame_z(p0,dr,tuple(lerp(arr((1.,0,0)),arr((0,0,1.)),q)))))
    for s in (1,-1):          # claw marks
        if g > 9.5:
            x1 = cleft.path(9.5)[0]+1.30; x0 = max(C+.05,cleft.path(min(g,17.))[0]+1.12)
            for j in (-1,0,1): P.append((stroke([(lerp(x0,x1,t),s*(.25+.005*math.sin(t*5+j))+j*(.028-.006*t),.004) for t in np.linspace(0,1,9)],.0085,1,"claw"),np.eye(4)))
    P.append((cleft.ground(-cleft.FAR),np.eye(4))); return P
if __name__=="__main__":
    a = args()
    if a and a[0]=="grabbed":
        import cleft; CROWN_[0] = True; flat("claw","#3a2724"); cleft.holdout(); G = [("grabbed",24,15)]; B = {"grabbed":[]}
        for i in range(24): R = cleft.root(i); p = R[0,3]+.45*max(0,math.sin(math.radians(cleft.path(i)[1]))); B["grabbed"].append((0.,(p)*.5*PPU,(.30+.14*ease((i-6)/3))*max(0.,1-max(0.,(i-15)/4.))))
        render_char("undertaker_grabbed", lambda an,i,n: grabbed(float(i)), G, 520, 560, 340, B, test=eval(a[1]) if len(a)>1 else None, views=(1,))
    else: _p = pose; pose = lambda an,i,n: (CROWN_.__setitem__(0,an=="lie"),_p(an,i,n))[1]; render_char("undertaker", pose, ANIMS, 380, 440, 300, .30, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
