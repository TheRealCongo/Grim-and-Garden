"""The wardrobe: the undertaker without hat, coat and shovel, and every piece that can take their place, each drawn alone.
The body (and a slim coat) stand in front of a piece as a hole, so the game lays bare, coat, hat and shovel over one another with the same frame.
    wardrobe.py <piece,piece,...> [move,move | test [(move,frame,(directions)),...]]     pieces: bare hat coat shovel and the ids in ui/source/wardrobe.md"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import undertaker as U, cleft
from undertaker import *
import gg
W_,H_,AY = 460,600,420          # render frame; the sheet keeps the undertaker's own frame and anchor
cleft.holdout(); _hi = flat("holdink","#000000",cull=True); T_ = _hi.node_tree; T_.nodes.clear(); T_.links.new(T_.nodes.new("ShaderNodeHoldout").outputs[0], T_.nodes.new("ShaderNodeOutputMaterial").inputs[0]); _hi.use_backface_culling = True
# ------------------------------------------------------------------ his own things taken apart
_tube, _tails = U.tube, U.tails
def _t(pts, rad, mt, *a, **k):
    g = _tube(pts, rad, mt, *a, **k)
    if mt=="coat": g.slot = "sleeve"; g.pts = [arr(p) for p in pts]; g.rad = list(rad)
    if mt=="hose": g.pts = [arr(p) for p in pts]
    return g
def _tl(*a):
    out = _tails(*a)
    for g in out: g.slot = "tail"; g.arg = a
    return out
U.tube, U.tails = _t, _tl; U.CROWN_[0] = False
FRONT = [patchT(-.46,.46,-.015,.33,"vest"), patchT(-.40,.40,.30,.415,"shirt",.010, tap=lambda u: 1-.35*u), tube([onT(0,.385,.018),onT(0,.35,.028),onT(0,.30,.024),onT(0,.262,.016)],[.020,.016,.026,.008],"tie",8,3,.7,flat=.8), ball((.022,.028,.022),"tie",10,8,0,ink=.7).x(onT(0,.388,.024))]
FRONT += [ball(.0125,"brass",8,6,0,ink=.5).x(onT(0,z,.016)) for z in (.03,.10,.17,.235)]+[stroke([onT(-.02,z,.017) for z in np.linspace(-.01,.25,5)],.003), lathe([(.075,.0),(.090,.015),(.080,.055),(.066,.060)],"shirt",16,.02,ink=.7).x((.005,0,.395))]
STRAPS = [tube([onT(s*.95,.40,.02),onT(s*.80,.33,.018),onT(s*.95,.20,.018),onT(s*1.5,.10,.016),onT(s*2.3,.08,.012)],.016,"strap",6,3,.7,flat=.5) for s in (1,-1)]
def slim(k): return [(r*k,z) for r,z in TP]
def strapped(l): return [tube([onT(s*.95,.40,l+.004),onT(s*.80,.33,l+.002),onT(s*.95,.20,l+.002),onT(s*1.5,.10,l),onT(s*2.3,.08,l-.004)],.016,"strap",6,3,.7,flat=.5) for s in (1,-1)]
SHIRT = gsum([lathe(slim(.92),"shirt",26,.012,8,sm=2,ell=EL), patchT(.40,2*math.pi-.40,-.015,.30,"vest",-.012,.010,.8,8,30)]+FRONT+strapped(.004))          # shirt sleeves and waistcoat
SCUFF = lathe([(.036,.05),(.046,.052),(.044,.07),(.034,.072)],"shirt",12,.03,ink=.6)
def split(an,i,n):
    """the parts of one frame by what they belong to"""
    P = U.grabbed(float(i)) if an=='grabbed' else U.pose(an,i,n); D = dict(body=[],sleeve=[],cuff=[],tail=(0,0,0),an=an,i=i,n=n)
    for g,m in P:
        s = getattr(g,"slot",None)
        if g is U.hat: D["hat"] = m
        elif g is U.SHOVEL: D["shovel"] = m
        elif g is U.torso: D["T"] = m
        elif g is U.CUFF: D["cuff"].append(m)
        elif s=="sleeve": D["sleeve"].append((g,m))
        elif s=="tail": D["tail"] = g.arg
        else: D["body"].append((g,m))
        if g is U.head: D["H"] = m
    return D
def arms(D,k,mt,**kw): return [(_tube(g.pts,[r*k for r in g.rad],mt,12,4,**kw),m) for g,m in D["sleeve"]]
def hold(g, k=.5):
    q = getattr(g,"_h",None)
    if q is None: q = Geo(g.v,g.f,"holdout",g.st,g.ink*k,g.tc); g._h = q
    return q
def holes(parts): return [(hold(g),m) for g,m in parts if g is not None]
def bare(D, scalp=True): return D["body"]+[(SHIRT,D["T"])]+arms(D,.84,"shirt")+[(SCUFF,m) for m in D["cuff"]]+([(SCALP,D["H"])] if scalp else [])
SLIM = lathe(slim(.99),"shirt",26,.0,8,sm=2,ell=EL)
def slimcoat(D): return [(SLIM,D["T"])]+arms(D,.95,"shirt")
# ------------------------------------------------------------------ coats: fn(D) -> parts
def skirt(D, s, a0, a1, L, hem, mt, back, fl=.05, nu=12, nv=17, th=.014, top=.035, curl=0., wave=.010, r00=.128, ink=1.):
    """one tail on side s from angle a0 (front) to a1 (back), length L(V), hem(V) added; swings like his own"""
    sw,flare,lift = D["tail"]
    def fn(U_,V):
        a = s*lerp(a0,a1,V); q = L(V)*(1-lift*.3)+hem(V)*U_; r0 = r00+fl*U_+flare*.10*U_**1.5+curl*U_**4
        x = r0*EL[0]*np.cos(a)*(1-.15*U_)-sw*U_**1.6*(.35+.65*V)*.24; y = r0*EL[1]*np.sin(a)+wave*np.sin(V*13+U_*2)*U_
        return x, y, top-U_*q+abs(sw)*.22*U_**2*V+lift*.12*U_*V+curl*1.1*U_**6
    g = sheet(fn,mt if s>0 else back,nu,nv,th,ink,back=back if s>0 else mt); g.fn = fn; return g          # outside is the front on his left, the back on his right
def cells(g, k, pick):
    """paint a sheet, lathe or tube in fields: pick(st) -> material for the outer faces"""
    c = g.st[g.f].mean(1); g.m = [pick(*c[i]) if m==k else m for i,m in enumerate(g.m)]; return g
cuffs = lambda D,g: [(g,m) for m in D["cuff"]]
tor = lambda D,*gs: [(gsum(list(gs)),D["T"])]
OWNT = gsum([lathe(TP,"coat",26,.02,8,sm=2,ell=EL),lapel(1),lapel(-1)]+[ball(.016,"brass",8,6,0,ink=.6).x(onT(s*.62,z,.012)) for s in (1,-1) for z in (.05,.11)]+STRAPS+[sheet(collar,"band",6,18,.016,.8)])
OWNC = lathe([(.040,0),(.058,.002),(.064,.02),(.058,.052),(.046,.056)],"band",14,.03,ink=.9)
def c_coat(D): return tor(D,OWNT)+[(t,D["T"]) for t in _tails(*D["tail"])]+arms(D,1.,"coat")+cuffs(D,OWNC)
# the pumpkin husk: ribbed rind, a collar of dry leaves, tails like peel
mat("rind","#c0693a","#8f4530",var=.6,ns=5,gloss=.18,spots=("#8a8a4a",7,.70)); mat("rindin","#dcb886","#b98f5e",var=.4); mat("rib_","#7d3c2a",hatch=0,edge=0); mat("husk","#7f8a4c","#57633a",var=.6); mat("seedp","#ead9ae","#c4a878",hatch=.1)
def ribbed(v):
    a = np.arctan2(v[:,1],v[:,0]); k = 1+.075*np.abs(np.sin(a*4.5))**.7-.03; v[:,0]*=k; v[:,1]*=k; return v
RIND = gsum([lathe(TP,"rind",54,.010,8,sm=2,ell=EL).d(ribbed)]+[stroke([onT(k*math.pi/4.5+0*z,z,.0) for z in np.linspace(.0,.37,7)],.006,2,"rib_") for k in range(1,9)]+strapped(.026)
    +[leaf(.150+.03*(k%2),.050,"husk",-.6-.3*(k%3),.25,.012,[.8,1.,.9,.55,.04],9,5,.25,k).x((.075*math.cos(a),.090*math.sin(a),.405),(0,-46+7*(k%3),math.degrees(a))) for k,a in enumerate(np.linspace(.62,2*math.pi-.62,9))]
    +[ball((.012,.017,.024),"seedp",9,7,.05,k,.7).x(onT(s*.60,z,.022),(s*14,0,0)) for s in (1,-1) for k,z in enumerate((.05,.12,.19))])
def ring(prof, mt, teeth, dp, seg=28, sd=0):
    """cuff with a cut edge"""
    def z(v): a = np.arctan2(v[:,1],v[:,0]); top = np.clip(v[:,2]/max(p[1] for p in prof),0,1); v[:,2] -= dp*np.abs(np.sin(a*teeth/2+sd))*(1-top); return v
    return lathe(prof,mt,seg,.02,ink=.9).d(z)
RINDC = ring([(.044,-.010),(.066,-.006),(.066,.02),(.056,.058),(.046,.062)],"husk",6,.030)
def c_pumpkin(D):
    out = tor(D,RIND)+arms(D,1.07,"rind",wobble=.05)+cuffs(D,RINDC)
    for s in (1,-1):
        for k,(a,w,L,c) in enumerate(((.98,.36,.30,.13),(1.62,.36,.38,.10),(2.24,.36,.33,.15),(2.82,.34,.41,.08))):
            L = L*(1. if s>0 else (.92,1.06,1.08,.94)[k]); sw,fl,li = D["tail"]
            def fn(U_,V,a=a,w=w,L=L,c=c,s=s,k=k):          # a strip of peel: narrows to a point that curls up and out
                b = s*(a+(V-.5)*2*w*np.interp(U_,[0,.3,.6,.85,1],[1.,1.05,.85,.45,.04])+.10*U_*U_*(1 if k%2 else -1)); r = .131+.045*U_+fl*.10*U_**1.5+c*U_**3.2+.010*np.cos((V-.5)*math.pi)
                return r*EL[0]*np.cos(b)*(1-.12*U_)-sw*U_**1.6*(.35+.65*(a/3))*.24, r*EL[1]*np.sin(b), .035-L*(1-li*.3)*np.sin(U_*1.9)/math.sin(1.9)*(1-.12*U_**5)+abs(sw)*.18*U_**2+li*.12*U_+.05*U_**6
            out.append((sheet(fn,*(("rind",13,7,.015,1.,"rindin") if s>0 else ("rindin",13,7,.015,1.,"rind"))),D["T"]))
    return out
# ------------------------------------------------------------------ hats: Geo in head units, origin = the middle of his own brim; (maker, covers his crown?)
mat("felt","#5d4763","#3d2f4a",var=.45,ns=5,hatch=.3,gloss=.15); mat("bandh","#b07c4a","#815538",var=.4); mat("plast","#e8c49a","#c49a72",hatch=0,var=.3); mat("plastd","#c99f78",hatch=0)
def bowler():
    g = [lathe([(.215,.0),(.222,.06),(.205,.14),(.150,.205),(.07,.232),(0,.236)],"felt",28,.012,3,3),lathe([(.226,.012),(.232,.016),(.233,.060),(.224,.064)],"bandh",28,.008),lathe([(0,.012),(.21,.012)],"felt",20,0,ink=0)]
    def brim(U_,V): a=V*6.2832; r=lerp(.205,.325,U_); return r*np.cos(a),r*np.sin(a),.004+.050*U_*U_*np.abs(np.sin(a))**1.5-.018*U_*(1-np.abs(np.sin(a)))
    g.append(sheet(brim,"felt",6,49,.022,1.))
    for q in (1,-1):          # the plaster, crossed
        def st(U_,V,q=q): t=(U_-.5)*.20; w=(V-.5)*.052; y=.045+t*.72-w*.70*q; z=.150+q*t*.70+w*.72; x=np.sqrt(np.maximum(.004,1-np.maximum(0,(z-.08)/.17)**2))*.222; return np.sqrt(np.maximum(.0004,x*x-y*y))+.008,y,z
        g.append(sheet(st,"plast",9,4,.008,.75))
    return gsum(g+[ball(.008,"plastd",6,5,0,ink=0).x((.205,.045+a,.150+b)) for a,b in ((.014,.0),(-.014,.0),(0,.014),(0,-.014))]).x((.012,-.012,.108),(5,6,0),.60)
HATS = dict(gerald_bowler=(bowler,False))
# ------------------------------------------------------------------ shovels: along z, grip at -.09, tip at 1.12, held at .08 .. .60
mat("bone","#e9dfc2","#c2b291",var=.4,ns=8); mat("boned","#b5a380","#8d7a5e",var=.4); mat("twine","#a07a4a","#76553a",var=.5,rings=(60,.4,"#5d4130")); mat("gristle","#8a6a62","#5f4649",hatch=.2)
def rib_shovel():
    g = [tube([(0,0,-.07),(.004,.004,.2),(-.004,-.004,.45),(0,0,.70)],.0125,"gristle",8,4,.8)]
    for k in range(13):          # vertebrae: a drum with a waist, a spine behind, two short wings
        z = .005+k*.0525; s = .92+.10*math.sin(k*1.7); g.append(lathe([(0,-.018),(.024,-.018),(.027,-.013),(.020,.0),(.027,.013),(.024,.018),(0,.018)],"bone",12,.03,k,2,.8).x((0,0,z),(4*math.sin(k*2.1),4*math.cos(k*1.3),k*7),s))
        g += [tube([(0,0,z),(-.030*s,0,z-.004),(-.046*s,0,z-.018)],[.012,.010,.004],"bone",6,2,.7)]+[tube([(0,0,z),(.004,q*.032*s,z+.003),(-.004,q*.045*s,z-.006)],[.011,.009,.005],"bone",6,2,.7) for q in (1,-1)]
    g += [tube([(0,-.062,-.090),(0,-.030,-.085),(0,.030,-.085),(0,.062,-.090)],[.019,.014,.014,.019],"bone",9,3,.9)]+[ball((.021,.020,.021),"bone",9,7,.05,ink=.85).x((0,s*.072,-.090+q*.017)) for s in (1,-1) for q in (1,-1)]
    g += [ball((.036,.052,.042),"bone",12,9,.06,2).x((0,0,.705))]
    for k,y in enumerate((-2,-1,0,1,2)):          # five ribs, spread like a hand of cards, curved like a spoon
        L = 1.10-.035*abs(y); sp = y*.068; g.append(tube([(0,y*.014,.70),(-.012,sp*.75,.79),(-.022,sp*1.10,.90),(-.010,sp*1.08,1.02),(.018,sp*.86,L)],[.015,.0165,.0165,.014,.004],"bone",8,5,.9,flat=.75,seed=k))
    for z,w in ((.835,.128),(.965,.158)): g.append(tube([(-.030+.012*math.cos(v*2.),v*w,z+.010*math.sin(v*6)) for v in np.linspace(-1,1,11)],.0095,"twine",6,2,.7)); g.append(tube([(.002+.004*math.cos(v*2.),v*w,z-.006+.008*math.sin(v*5+1)) for v in np.linspace(-1,1,11)],.0085,"twine",6,2,.7))
    return gsum(g+[tube([(-.03,.0,.835),(-.045,.02,.80),(-.035,.035,.765)],[.008,.006,.003],"twine",5,3,.6)])
SHOVELS = dict(rib_shovel=rib_shovel)
COATS = dict(pumpkin_husk=c_pumpkin, coat=c_coat)
TOOLS = {}          # the shed: id -> (parts, what hides them), see wardrobe4.py
import importlib.util as _iu
if _iu.find_spec("wardrobe2"): from wardrobe2 import more; more(globals())
if _iu.find_spec("wardrobe3"): from wardrobe3 import more; more(globals())
if _iu.find_spec("wardrobe4"): from wardrobe4 import more; more(globals())
GROWTHS = []          # what grows on him, see wardrobe5.py
if _iu.find_spec("wardrobe5"): from wardrobe5 import more; more(globals())
CLOSED = dict(gardener_smock=(.085,-.36),cook_apron=(.095,-.40),groom_tails=(9.,-9.),old_livery=(9.,-9.))          # how far forward his legs may cut the cloth, and down to where; none of the four shows his own tie
PLAIN = lathe(slim(.92),"shirt",26,.012,8,sm=2,ell=EL)
def holes_in(D, lim):
    out = []; T = D["T"]; Ti = np.linalg.inv(T)
    for g,m in bare(D):
        if g is SHIRT: g = PLAIN
        if "trous" in g.m and lim[0]<1:
            v = xf(Ti@m,g.v); k = np.clip((v[:,2]-lim[1])/.05,0,1); v[:,0] += (np.minimum(v[:,0],lim[0])-v[:,0])*k; out.append((Geo(v,g.f,"holdout",g.st,g.ink*.5,g.tc),T))
        else: out.append((hold(g),m))
    return out
_made = {}
def piece(nm, D):
    """parts of one layer in one frame"""
    if nm=="bare": return bare(D)
    if nm in TOOLS: fn,hides = TOOLS[nm]; return fn(D)+hides(D)
    if nm in CLOSED: return COATS[nm](D)+holes_in(D,CLOSED[nm])
    if nm in COATS: return COATS[nm](D)+holes(bare(D))
    if nm=="hat" or nm in HATS:
        fn,cov = HATS.get(nm,(None,True)); m = D["hat"]
        if fn and nm not in _made: _made[nm] = fn()
        return [(U.hat,m) if nm=="hat" else (_made[nm],m@M(sc=(1/.92,1/.92,1/.72)))]+holes(bare(D,not cov)+slimcoat(D))
    if nm!="shovel" and nm not in _made: _made[nm] = SHOVELS[nm]()
    return [(U.SHOVEL if nm=="shovel" else _made[nm],D["shovel"])]+holes(bare(D)+slimcoat(D))
MOVES = ANIMS+[('grabbed',24,15)]; flat('claw','#3a2724')          # pulled under: one direction only, shared by all eight
def blobs(): return {**{a:[(0.,0.,.30)]*n for a,n,_ in ANIMS}, 'grabbed':[(0.,(R[0,3]+.45*max(0,math.sin(math.radians(cleft.path(i)[1]))))*.5*PPU,(.30+.14*ease((i-6)/3))*max(0.,1-max(0.,(i-15)/4.))) for i in range(24) for R in (cleft.root(i),)]}
def key(nm): return "undertaker_bare" if nm=="bare" else ("grow_" if nm in GROWTHS else "wear_")+nm
if __name__=="__main__":
    a = args(); names = a[0].split(","); every = tuple(range(8)); t0 = time.time()
    test = eval(a[2]) if len(a)>2 and a[1]=="test" else None; only = a[1].split(",") if len(a)>1 and not test else None; N = {m:c for m,c,_ in MOVES}
    if test:          # each layer alone: w_<piece>_<row>.png
        for j,(an,i,dirs) in enumerate(test):
            D = split(an,i,N[an])
            for nm in names: camera(W_,H_,AY,len(dirs)); place(piece(nm,D),dirs,W_); shoot(os.path.join(TMP,"w_%s_%d.png"%(nm,j)))
        json.dump([names,[(x,i,list(d)) for x,i,d in test]],open(os.path.join(TMP,"w_test.json"),"w")); print("TEST",time.time()-t0)
    else:
        done = 0
        for nm in names:
            d = os.path.join(TMP,key(nm)+"_s"); os.makedirs(d,exist_ok=True); json.dump([key(nm),MOVES,W_,H_,AY,blobs() if nm=="bare" else .0001,0.,list(every),["grabbed"]],open(os.path.join(d,"meta.json"),"w"))
        for an,n,_ in MOVES:
            if only and an not in only: continue
            for i in range(n):
                D = None
                for nm in names:
                    q = os.path.join(TMP,key(nm)+"_s","%s%d.png"%(an,i))
                    if os.environ.get("GG_RESUME") and os.path.exists(q): continue
                    dirs = (1,) if an=='grabbed' else every; D = D or split(an,i,n); camera(W_,H_,AY,len(dirs)); place(piece(nm,D),dirs,W_); shoot(q); done += 1
        print("RENDERED %d in %.0f s"%(done,time.time()-t0))
