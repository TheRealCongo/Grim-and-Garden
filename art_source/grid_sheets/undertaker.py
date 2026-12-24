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
HAIR = {k: hair_clumps(k) for k in (0.,.5,1.)}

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

def build(root=None, hipz=.50, hip=(0,0), torso_r=(0,0,0), head_r=(0,0,0), hat_r=(0,-6,0), hat_m=None, hat_dz=0., squash=1., footL=(.0,.085,0,0), footR=(.0,-.085,0,0), footyaw=(10,-10),
          handL=None, handR=None, dirL=None, dirR=None, shovel=None, grips=(None,None), face="tired", hair=0., tail=(0,0,0), poleL=(-.6,.7,-.4), poleR=(-.6,-.7,-.4), openL=False, openR=False, noz=None, armw=1.):
    """shovel = (point, blade direction, roll) in body space; grips = shaft heights held by (left, right) hand; hands in body space"""
    R = (np.eye(4) if root is None else root) @ M(sc=(1/math.sqrt(squash),1/math.sqrt(squash),squash)); out = []
    add = lambda g,m: out.append((g, R@m)); I = np.eye(4)
    T = M((hip[0],hip[1],hipz), torso_r); add(torso,T); add(pack,T)
    for t in tails(*tail): add(t,T)
    H = T @ M((.012,0,.415), arr(head_r)+arr((0,-5,0)), 1.24); add(head,H); add(FACES[face],H); add(HAIR[hair],H)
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
if a and a[0]=="test": render_char("undertaker", pose, ANIMS, 330, 380, 262, .30, test=eval(a[1]))
else: render_char("undertaker", pose, ANIMS, 330, 380, 262, .30, only=a[0].split(",") if a else None)
