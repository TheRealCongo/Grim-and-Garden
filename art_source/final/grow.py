"""The mutations: twelve things that break out of the undertaker, each drawn alone, with his body and clothes standing in front as a hole.
    grow.py <id,id,...|all> [move,move | test [(move,frame,(directions)),...] [coat hat shovel]]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import undertaker as U
_tb = U.tube
def _leg(pts, rad, mt, *a, **k):          # remember the points of his legs, the wardrobe does the same for his sleeves
    g = _tb(pts, rad, mt, *a, **k)
    if mt=="trous": g.leg = [U.arr(p) for p in pts]
    return g
U.tube = _leg
import wardrobe as W
from wardrobe import *
from undertaker import skull, HC, on, TP, EL, tr
tube, tails = _tb, W._tails
RS = np.random.RandomState
def nrm(v): v = arr(v); return v/max(np.linalg.norm(v),1e-9)
# ------------------------------------------------------------------ colours: rotten green, bloom purple/pink, burrow bone yellow
mat("hole_","#2c1a26",hatch=0,edge=0); mat("rag","#6d4a63","#4d3246",var=.5)          # what shows in every tear: the dark, and torn lining
mat("puff","#dcd9ab","#a9b374",var=.7,ns=7,spots=("#7c8a4e",11,.63)); mat("puffd","#8a9552","#66713c",var=.6); mat("spore","#b4c252","#7f9038",emit=.25,hatch=0)
mat("goo","#8fae3e","#5c7c30",var=.7,ns=6,gloss=.55,spots=("#c3cf62",10,.64)); mat("good","#5f6f33","#43502c",var=.6); mat("boil","#cfd36a","#a3ab48",gloss=.5,hatch=0)
mat("rotskin","#a9bb78","#7f9a5c",var=.7,ns=6,gloss=.15,hatch=.12,spots=("#7a8a50",8,.62)); mat("shelf","#d9a35c","#a86a3c",var=.5,rings=(5,.30,"#7f4e34")); mat("shelfd","#ecdcb0","#cdb88a",hatch=0); mat("thread","#d8cba6",hatch=0)
mat("fur1","#a3b36c","#73894e",var=.7,ns=8,hatch=.05,flatlit=.35); mat("fur2","#dfe0b2","#b3bd82",var=.6,ns=8,hatch=.05,flatlit=.35); mat("pin","#46553f",hatch=0)
mat("briar","#7f8a52","#5a5f3c",var=.6,ns=9); mat("thorn","#f2c9bd","#d98a98",var=.5,hatch=.05,gloss=.3); mat("bud","#d988a4","#a85a80",var=.5,hatch=.1); mat("lf","#7f9a55","#566f3f",var=.5)
mat("pump","#dd8f45","#bd6a3c",var=.6,ns=5,gloss=.25); mat("pumpd","#7d3f2c",hatch=0,edge=0); mat("glow","#ffb84e","#f08a3a",emit=.75,hatch=0,edge=0,flatlit=1.); mat("vine","#6f8a4a","#4d6539",var=.5)
mat("root","#b58d62","#80593f",var=.7,ns=9,spots=("#8a9a58",7,.66)); mat("root2","#96704e","#684736",var=.6,ns=9)
mat("stem","#8fa65c","#7d5a80",var=.8,ns=5,rings=(16,.16,"#5f7443"),gloss=.2); mat("petal","#c274a8","#8d4a90",var=.7,ns=5,hatch=.15); mat("petin","#eab4c8","#c67aa8",var=.6,hatch=.05); mat("vein","#7a3a78",hatch=0,edge=0); mat("sapd","#e8b85a","#c98f3c",gloss=.8,hatch=0,emit=.15)
mat("pawp","#dc9c94","#b8706f",var=.5,ns=6,hatch=.15); mat("clw","#ecdfb8","#bda679",var=.4,hatch=.1,gloss=.3); mat("mfur","#6f5a56","#4a3b40",var=.6,ns=9,hatch=.1)
mat("bg1","#f1e9d2","#d2c8ae",var=.4,hatch=.1); mat("bg2","#3d353b","#292329",var=.5,hatch=.1); mat("bg3","#a3927f","#7d6d60",var=.5,hatch=.1)
mat("bonec","#e6cd86","#b8954f",var=.5,ns=8); mat("boner","#8a6440","#63452f",var=.4); mat("sinew","#a4685c","#744545",var=.4)
mat("wrm","#b87f7c","#86525a",var=.5,ns=6,gloss=.3,hatch=.1); mat("wrmr","#7d4a42",hatch=0,edge=0); mat("wrmp","#cf9874","#a36b52",var=.4,ns=6,gloss=.25,hatch=.05); mat("wrms","#dfae92","#bd8570",var=.3,gloss=.3,hatch=.05)
# ------------------------------------------------------------------ helpers
def tear(r, n=7, L=.05, ry=1., sd=0, mt="rag", up=38, hole=True, w=.6):
    """cloth broken open from inside: a dark ragged hole and the torn corners standing up round it. Local +Z = outward"""
    q = RS(100+sd); g = []
    if hole: g.append(sheet(lambda U_,V: (r*U_*np.cos(V*6.2832)*(1+.10*np.sin(V*6.2832*3)*U_), r*ry*U_*np.sin(V*6.2832), .004-.010*U_), "hole_", 5, 19, .008, 0))
    for k in range(n):
        a = 2*math.pi*(k+q.uniform(-.18,.18))/n; l = L*q.uniform(.75,1.35); c = (r*.93*math.cos(a), r*ry*.93*math.sin(a), -.004)
        g.append(leaf(l, r*w*math.pi/n*1.35, mt, .55, .2, .010, [1.,.95,.8,.5,.05], 6, 5, .15, k+sd, ink=.75).x(c,(0,-up+q.uniform(-14,10),math.degrees(a))))
    return gsum(g)
def spike(p, d, L, r, mt, bend=(0,0,0), seg=6, ink=.7, sm=3): p,d = arr(p),nrm(d); return tube([p-d*r*.6,p+d*L*.5+arr(bend)*.35,p+d*L+arr(bend)],[r,r*.72,.0015],mt,seg,sm,ink)
def nT(a, z):          # outward normal of his chest
    e = .01; p = onT(a,z); u = onT(a+e,z)-p; v = onT(a,z+e)-p; return nrm(np.cross(u,v))
def FT(a, z, l=0., roll=(0,0,1)): return frame_z(onT(a,z,l), nT(a,z), roll)
def HP(az, el, l=0.):          # his face and skull by angle, head units; az 0 = nose, 90 = his left ear
    a,e = math.radians(az),math.radians(el); c = arr([[math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)]]); return HC+(skull(c)*arr([.19,.185,.215]))[0]*(1+l/.19)
def cached(f):
    box_ = {}
    def g(*a):
        if a not in box_: box_[a] = f(*a)
        return box_[a]
    return g
def near(D, geo): return [(g,m) for g,m in D["body"] if g is geo]
def sleeve(D, k): g,m = D["sleeve"][k]; return [xf(m,p[None])[0] if p.ndim==1 else p for p in g.pts], g.rad          # world points shoulder .. wrist
def along(P, t):          # point and direction at t 0..1 on a line of points
    q = spline(P,6); i = t*(len(q)-1); j = min(int(i),len(q)-2); return lerp(q[j],q[j+1],i-j), nrm(q[j+1]-q[j])
def hands(D):          # matrices of (left, right) hand and whether they are open
    H = [(m,g is U.HAND) for g,m in D["body"] if g is U.FIST or g is U.HAND]; return H
def ph(D, k=1., o=0.): return math.sin(2*math.pi*D["t"]*k+o)
# ================================================================== the twelve: fn(D) -> parts
# ---- rotten
@cached
def puff(sd, r, burst=False):
    """a puffball: pear shaped, warty; or one that has gone off, a torn cup full of dust"""
    q = RS(sd); g = []
    if not burst:
        def f(c): c = c.copy(); k = 1-.34*np.clip(-c[:,2],0,1)**1.5; c[:,0]*=k; c[:,1]*=k; return c
        g.append(ball((r,r,r*.95),"puff",18,12,.05,sd,1.,fn=f).x((0,0,r*.80)))
        for k in range(11):
            a = q.uniform(0,6.28); e = q.uniform(.25,1.35); d = arr([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)]); g.append(spike(arr([0,0,r*.80])+d*r*.96,d,r*.26,r*.15,"puffd",seg=5,ink=.45,sm=1))
    else:
        g.append(lathe([(0,0),(r*.55,.0),(r*.92,r*.35),(r*1.0,r*.75),(r*.93,r*1.05),(r*.80,r*1.0),(r*.0,r*.80)],"puff",18,.04,sd,2)); g.append(ball((r*.80,r*.80,r*.30),"spore",14,8,.12,sd,.4).x((0,0,r*.92)))
        for k in range(7):
            a = 2*math.pi*k/7+.2; g.append(leaf(r*q.uniform(.55,.85),r*.44,"puff",.5,.2,.010,[1,.9,.7,.4,.04],6,5,.1,k,ink=.7).x((r*.92*math.cos(a),r*.92*math.sin(a),r*.98),(0,-48+q.uniform(-14,14),math.degrees(a))))
        for k in range(5): a = q.uniform(0,6.28); g.append(ball(r*.13,"spore",7,5,.1,k,.4).x((r*.5*math.cos(a),r*.5*math.sin(a),r*1.16)))
    return gsum(g)
SPO = [(-2.02,.335,.128,1,0),(-2.45,.215,.112,2,1),(-1.90,.165,.100,3,0),(-2.30,.050,.125,4,0),(-1.78,.015,.080,5,0),(2.42,.000,.104,7,0),(2.02,.040,.074,8,1),(2.32,.140,.066,9,0)]
TOP = [((-.040,-.222,.375),(-.02,-.60,1.),.112,11,0),((-.120,-.150,.405),(-.45,-.15,1.),.090,12,1),((.030,-.232,.350),(.45,-1.,.62),.062,13,0)]          # over the right shoulder
SPT = gsum([tear(.140,9,.085,1.15,1).x(m=FT(-2.12,.30,.012)),tear(.135,8,.080,1.,2).x(m=FT(-2.10,.11,.012)),tear(.112,8,.075,1.,3).x(m=FT(2.28,.03,.012)),tear(.125,10,.075,1.,4).x(m=frame_z((-.045,-.190,.378),(-.05,-.6,1.)))])
def g_spore(D):
    out = [(SPT,D["T"])]
    for k,(p,n,r,sd,b) in enumerate(TOP): s = 1+.09*ph(D,1,-k*1.1+2.); out.append((puff(sd,r,bool(b)),D["T"]@frame_z(p,n)@M(sc=(s,s,1+.05*ph(D,1,-k*1.1+2.6)))))
    for k,(a,z,r,sd,b) in enumerate(SPO):
        s = 1+.10*ph(D,1,-k*.8); m = FT(a,z,-.012); m[:3,2] = nrm(m[:3,2]+arr([0,0,.30])); m = frame_z(m[:3,3],m[:3,2]); out.append((puff(sd,r,bool(b)),D["T"]@m@M(sc=(s,s,1+.05*ph(D,1,-k*.8+.6)))))
    return out
def goo_sheet(U_,V):          # a coat over the blade, eaten ragged at the lower end
    s = V*2-1; w = np.interp(U_,[0,.05,.12,.4,.62,.8,.92,1],[.06,.130,.145,.140,.118,.078,.036,.004])*1.10; z0 = .06+.07*np.sin(V*9.)+.05*np.sin(V*23.+1); u = z0+U_*(1.02-z0); return .035*s*s+.03*np.sin(u*3.1)-.035, s*w*1., u*.40
@cached
def rotblade():
    q = RS(4); g = [sheet(goo_sheet,"goo",16,17,.052,1.).rough(.006,16,3).x((0,0,.72))]
    for y,z,r in ((.050,.86,.034),(-.070,.98,.028),(-.045,.83,.024),(.035,1.03,.022),(.085,.95,.020)):
        for s in (1,-1): g.append(ball((r*.62,r,r),"boil" if (y>0)==(s>0) else "good",12,8,.08,int(z*99),.7).x((s*.024+.035*(y/.13)**2-.012,y,z)))
    for y,z,L in ((.128,.90,.040),(-.135,.94,.046),(.095,1.03,.034),(-.10,.80,.030)): g.append(ball((.030,L*.62,L*.72),"goo",10,8,.14,int(L*999),.8).x((.0,y,z)))
    g.append(tube([(0,.0,.76),(.004,.004,.70),(-.004,-.003,.64),(.003,.003,.585)],[.034,.031,.026,.022],"goo",9,4,.9,wobble=.22,seed=5)); return gsum(g)
@cached
def rothand():          # over the back of the gripping hand; the fingers stay skin
    g = [sheet(lambda U_,V: ((-.018-.055*np.cos((U_-.5)*2.3)*np.cos((V-.5)*2.2)), .054*np.sin((V-.5)*2.4), .066*np.sin((U_-.5)*2.6)*(1+.12*np.sin(V*14))),"goo",9,11,.014,.8)]
    g += [ball((.012,.016,.016),"boil",8,6,.05,2,.6).x((-.072,.012,.012)),ball((.010,.012,.012),"good",8,6,.05,3,.6).x((-.066,-.022,-.014))]
    g += [tube([(-.045,.040,z),(-.004,.047,z*1.1),(.026,.046,z*1.2)],[.014,.011,.004],"goo",6,3,.6) for z in (-.030,.004,.034)]; return gsum(g)
def g_fester(D):
    S = D["shovel"]; out = [(rotblade(),S)]; ax = S[:3,2]; dn = arr([0,0,-1.]); g = []
    for k,(y,z,L,r) in enumerate(((.125,.885,.13,.019),(-.130,.91,.10,.017),(.055,.745,.12,.020),(-.070,.735,.16,.018),(.020,1.09,.06,.014))):          # drips hang straight down, whatever the shovel does
        p = xf(S,[(0,y,z)])[0]; l = L*(1+.22*ph(D,1,k*1.9)); g.append(tube([p,p+dn*l*.45,p+dn*l*.8,p+dn*l],[r*1.05,r*.55,r*.62,r*.95],"goo",8,4,.8))
    m = D["body"][[id(q) for _,q in D["body"]].index(id(hands(D)[0][0]))][1]; rel = np.linalg.inv(S)@m; gz = rel[2,3] if abs(rel[0,3])+abs(rel[1,3])<.02 else None
    if gz is not None and gz<.58:          # streaks down the shaft to his fist
        e = gz+.055; r = [xf(S,[(.016*math.cos(a),.016*math.sin(a),z)])[0] for a,z in ((0,.60),(.8,lerp(.60,e,.4)),(1.9,lerp(.60,e,.75)),(2.4,e))]; g.append(tube(r,[.020,.013,.011,.015],"goo",7,4,.7,wobble=.2))
    P,_ = sleeve(D,0); a,b = along(P,.99)[0],along(P,.60)[0]          # and up his sleeve
    if g: out.append((gsum(g),np.eye(4)))
    out.append((rothand(),m)); w,d = along(P,.93); f = frame_z(w,d); q = []
    for k in range(6):
        t = 2*math.pi*k/6+.3; L = (.17,.09,.14,.07,.15,.10)[k]; pt = []
        for u in (0,.35,.7,1.): c,dd = along(P,1.02-u*L/.42); n = f[:3,0]*math.cos(t+.35*u*(-1)**k)+f[:3,1]*math.sin(t+.35*u*(-1)**k); pt.append(c+n*lerp(.062,.053,u))
        q.append(tube(pt,[.017,.013,.009,.003],"goo" if k%2 else "good",6,4,.6))
    out.append((gsum(q),np.eye(4))); return out
def bz(a, h, R=(.150,.165,.150)):          # the swollen belly: angle and height -1..1
    c = math.cos(h*1.45); return arr([.062+R[0]*c*math.cos(a), R[1]*c*math.sin(a), .105+R[2]*math.sin(h*1.45)])
@cached
def belly(fold=0.):
    def shell(k, a0, a1, h0, h1, wv, mt, nu=13, nv=21, th=.012, ink=.9):
        def fn(U_,V):
            a = lerp(a0,a1,V); h = lerp(h0(V),h1(V),U_); c = np.cos(h*1.45); return .062+.150*k*c*np.cos(a), .165*k*c*np.sin(a), .105+.150*k*np.sin(h*1.45)
        return sheet(fn,mt,nu,nv,th,ink)
    g = [ball((.150,.165,.150),"rotskin",28,18,.02,3).x((.062,0,.105))]
    for s in (1,-1):          # the waistcoat, burst: two sides pulled apart, wider at the bottom
        def fn(U_,V,s=s):
            h = lerp(.93,-.80,U_); e = np.interp(U_,[0,.25,.6,1.],[.10,.50,.80,1.02])+.035*np.sin(U_*31+s); a = s*lerp(e,1.75,V); c = np.cos(h*1.45); k = 1.07-.02*V; return .062+.150*k*c*np.cos(a), .165*k*c*np.sin(a), .105+.150*k*np.sin(h*1.45)
        g.append(sheet(fn,"vest",17,10,.016,1.) if s>0 else (lambda q: Geo(q.v,q.f[:, ::-1],q.m,q.st,q.ink,q.tc))(sheet(fn,"vest",17,10,.016,1.)))
    for h,w in ((.50,.44),(.14,.62)): g += [tube([bz(s*w,h,(.163,.178,.163)),bz(s*w*.5,h-.02,(.158,.173,.158)),bz(0,h+.01,(.158,.173,.158))],.0045,"thread",5,3,.5) for s in (1,-1)]
    for h,w,s in ((.50,.46,-1),(.14,.68,-1),(-.22,.86,-1),(-.52,.95,1)): p = bz(s*w,h,(.170,.185,.170)); g.append(ball((.010,.017,.017),"brass",9,7,0,ink=.7).x(p,(0,0,s*50)))
    p = bz(.95,-.22,(.166,.181,.166)); q = p+arr([.035,.015,-.055]); g += [tube([p,p+arr([.022,.008,-.020]),q],.004,"thread",5,3,.5),ball((.009,.017,.017),"brass",9,7,0,ink=.7).x(q)]          # one hangs by its thread
    for a,h,r,k in ((lerp(.36,1.10,fold),lerp(.18,-.05,fold),lerp(.062,.050,fold),0),(lerp(.16,-1.05,fold),lerp(-.13,-.25,fold),lerp(.076,.056,fold),1),(lerp(.44,.95,fold),lerp(-.36,-.42,fold),.058,2)):          # shelf fungus, one above the other
        p = bz(a,h); n = nrm(p-arr([.062,0,.105])); n = nrm(arr([n[0],n[1],.10])); F = frame_z(p-n*.012,arr([0,0,1.]),n)
        def fn(U_,V,r=r,k=k): t = (V-.5)*3.0; R = r*U_*(1+.07*np.sin(V*11+k)); return R*np.cos(t), R*1.15*np.sin(t), .016*np.sin(U_*2.6)-.012*U_
        g.append(sheet(fn,"shelf",8,13,.022,.9,back="shelfd").x(m=F))
    g += [stroke([bz(a+.02*math.sin(h*9),h,(.152,.167,.152)) for h in np.linspace(h0,h1,5)],.0045,2,"good") for a,h0,h1 in ((-.18,.42,.12),(-.42,-.02,-.34),(-.10,-.40,-.62))]
    return gsum(g)
def g_belly(D):
    s = 1+.022*ph(D,1); f = round(ease((D["i"]+1)/5)*4)/4 if D["an"]=="lie" else 0.
    return [(belly(f),D["T"]@M((0,0,0),(0,0,0),(1+.03*ph(D,1),s,1.)))]
def fuzz(P_, N_, r, sd, n=9, dn=(0,0,-.5)):
    """a cushion of mold: a soft lump and a short thin pile on it"""
    q = RS(sd); d = nrm(N_); g = [ball((r,r,r*.62),"fur2" if sd%3==0 else "fur1",11,8,.10,sd,.75).x(m=frame_z(arr(P_),d))]; F = frame_z(arr(P_),d)
    for k in range(n): a = q.uniform(0,6.28); e = q.uniform(.15,1.3); u = arr([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)]); w = F[:3,:3]@u; g.append(spike(xf(F,[u*arr([r,r,r*.62])*.95])[0],nrm(w+arr(dn)*.5),r*q.uniform(.45,.80),r*.15,"fur2" if k%2 else "fur1",(0,0,0),4,.30,1))
    return g
@cached
def moldhead():
    q = RS(7); g = []
    for k in range(44): az = q.uniform(44,122); el = q.uniform(-66,np.interp(az,[44,60,76,100,122],[-40,-22,-10,2,18])); p = HP(az,el,-.006); g += fuzz(p,p-HC,q.uniform(.022,.040),k)
    return gsum(g)
@cached
def moldbody():
    q = RS(8); g = []
    for k in range(50): a = q.uniform(.62,2.40); z = q.uniform(.27,.425) if k%3 else q.uniform(.12,.27); g += fuzz(onT(a,z,.010),nT(a,z),q.uniform(.030,.052),k)
    return gsum(g)
def g_mold(D):
    P,_ = sleeve(D,0); q = RS(9); g = []
    for k in range(34):          # over the ball of the shoulder and down the outside of the arm, thinning out
        t = (k/33)**1.5*.62; c,d = along(P,t); f = frame_z(c,d,D["T"][:3,0]); a = q.uniform(-.62,.62)*math.pi*(1-.5*t)-math.pi/2; n = f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a); g += fuzz(c+n*lerp(.056,.044,t*1.5),n,q.uniform(.030,.048)*(1-.75*t),k,8,d)
    return [(moldhead(),D["H"]),(moldbody(),D["T"]),(gsum(g),np.eye(4))]
# ---- bloom
def g_thorns(D):
    g = []
    for j in (0,1):
        P,_ = sleeve(D,j); s = 1 if j==0 else -1; X = D["T"][:3,0]; pts = []; q = RS(20+j)
        def at(t,a,l): c,d = along(P,t); f = frame_z(c,d,X); n = f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a); return c+n*(np.interp(t,[0,.3,.5,1],[.066,.060,.052,.047])+l), n, d
        N = 15; T_ = [k/(N-1) for k in range(N)]
        for u in T_: pts.append(at(.02+.66*u, -s*(-.6+6.6*u), .020-.036*(math.sin(u*15.5)>.80))[0])          # a briar that winds down the sleeve and dives through the cloth
        g.append(tube(pts,[lerp(.021,.014,u) for u in T_],"briar",7,3,.8,wobble=.15,seed=j))
        for k,(t,a,L) in enumerate(((.02,1.5,.175),(.09,.35,.130),(.11,2.6,.140),(.24,1.75,.150),(.36,.6,.110),(.39,2.6,.110),(.50,1.6,.120))):
            p,n,d = at(t,-s*a,-.012); g.append(spike(p,nrm(n+d*.35),L,.027,"thorn",-d*L*.42,7,.85)); g.append(tear(.033,4,.022,1.,40+k,up=16).x(m=frame_z(p+n*.016,n)))
        for t,a in ((.15,1.0),(.42,1.5)): p,n,d = at(t,-s*a,.012); g.append(leaf(.072,.026,"lf",.3,.4,.008,nu=8,nv=5,ink=.6).x(m=frame_z(p,nrm(np.cross(n,d)),n)@M(rot=(0,-60,0))))
    T = D["T"]
    for a,z,L,k in ((1.12,.375,.130,0),(-1.12,.375,.130,1),(2.25,.375,.130,2),(-2.25,.375,.130,3)): p = xf(T,[onT(a,z,.0)])[0]; n = T[:3,:3]@nrm(nT(a,z)+arr([0,0,.7])); g += [spike(p,n,L,.026,"thorn",(0,0,.035),7,.85),tear(.032,4,.022,1.,60+k,up=16).x(m=frame_z(p+n*.014,n))]
    return [(gsum(g),np.eye(4))]
@cached
def pumpkin():
    def rib(v): a = np.arctan2(v[:,1],v[:,0]); k = 1-.16*np.exp(-((np.abs(np.sin(a*3.5)))/.30)**2); v[:,0]*=k; v[:,1]*=k; r = np.hypot(v[:,0],v[:,1]); v[:,2] -= np.sign(v[:,2])*.030*np.exp(-(r/.045)**2); return v
    g = [ball((.118,.118,.094),"pump",42,16,.02,5).d(rib)]; R = lambda a,h: arr([.118*math.cos(h)*math.cos(a)*1.01,.118*math.cos(h)*math.sin(a)*1.01,.094*math.sin(h)*1.02])
    for a0,h0,h1,k in ((-.50,.95,-.35,0),(-2.0,.85,-.15,1),(2.6,.9,-.35,3)):          # jagged cracks with the glow in them, all upright and of different length: no face
        n = 7; r_ = RS(30+k); c = [R(a0+(.09 if i%2 else -.07)+r_.uniform(-.03,.03),lerp(h0,h1,i/(n-1))) for i in range(n)]; w = [.002]+[.0135+.004*(i%2) for i in range(n-2)]+[.002]
        g.append(tube(c,[x*1.75 for x in w],"pumpd",6,1,0)); g.append(tube([p*1.09 for p in c],[x*1.15 for x in w],"glow",6,1,0))
    g.append(tube([(0,0,.060),(.004,.004,.098),(.022,-.004,.130),(.050,-.006,.142)],[.024,.017,.015,.017],"vine",8,3,.9)); return gsum(g)
def curl(p, d, u, L, n=16, turns=2.1):          # a tendril that ends in a spiral
    p,d,u = arr(p),nrm(d),nrm(u); o = []
    for i in range(n): t = i/(n-1); a = turns*6.28*max(0,t-.35)/.65; r = .034*(1-.55*t); o.append(p+d*(L*min(t/.45,1)+r*math.sin(a))+u*(.45*L*t+r*(1-math.cos(a))))
    return tube(o,[lerp(.010,.0035,i/(n-1)) for i in range(n)],"vine",6,2,.6)
@cached
def pumpvine():
    g = [tear(.105,9,.075,1.05,6).x(m=frame_z((.010,-.165,.385),(.1,-.7,1))),
         tube([onT(-1.45,.40,.012),onT(-1.0,.375,.018),onT(-.72,.31,.020),onT(-.62,.23,.018),onT(-.80,.15,.018)],[.017,.015,.013,.011,.006],"vine",7,4,.8), curl(onT(-.70,.28,.022),(.3,-.5,-1),(.3,1,0),.05),
         tube([onT(-1.7,.40,.012),onT(-2.2,.39,.02),onT(-2.75,.405,.03),onT(-3.2,.43,.02)],[.016,.014,.012,.006],"vine",7,4,.8)]
    for a,z,rz,L in ((-1.0,.385,-40,.10),(-.66,.245,-100,.075),(-2.3,.40,-140,.095)): g.append(leaf(L,L*.52,"lf",-.35,.35,.010,[.3,1.,.75,.95,.5,.04],9,5,.18,int(L*999),ink=.8).x(onT(a,z,.03),(0,-28,rz)))
    return gsum(g)
def g_pumpkin(D):
    k = .04*ph(D,1,.5); return [(pumpvine(),D["T"]),(pumpkin(),D["T"]@M((.030,-.222,.452),(30,8+1.5*ph(D,1),35),(1.10+k*.5,1.10+k*.5,1.10-k*.5)))]
def g_roots(D):
    B = near(D,U.BOOT); L = [(g.leg,m) for g,m in D["body"] if hasattr(g,"leg")]; g = []
    for j,((_,F),(leg,m)) in enumerate(zip(B,L)):
        q = RS(50+j); K = xf(m,leg[2][None])[0]; A = xf(F,[(-.012,0,.105)])[0]; ax = nrm(A-K); X = F[:3,0]
        def shin(t,a,l): c = lerp(K,A,t); f = frame_z(c,ax,X); return c+(f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a))*(.056+l)
        def foot(x,y,z): return xf(F,[(x,y,z)])[0]
        # strands: angle at the shin, the way over the boot, where the tip ends
        for k,(a,t0,over,r) in enumerate(((.15,.30,[(.045,.010,.100),(.120,.012,.072),(.205,.020,.022),(.262,.034,.008)],.026),(.85,.12,[(.040,.058,.075),(.095,.082,.036),(.150,.128,.012),(.175,.182,.008)],.024),(-.75,.20,[(.045,-.052,.078),(.105,-.074,.040),(.172,-.108,.012),(.215,-.150,.008)],.025),
                                          (1.9,.34,[(-.020,.078,.060),(-.022,.110,.018),(-.050,.165,.008)],.021),(-1.8,.05,[(-.010,-.078,.062),(-.005,-.112,.020),(-.030,-.172,.008)],.022),(3.0,.24,[(-.085,-.010,.070),(-.120,-.020,.022),(-.185,-.045,.008)],.023))):
            P = [shin(t0,a-.25,-.012),shin(lerp(t0,1,.35),a+.18,.012),shin(lerp(t0,1,.75),a-.12,.016)]+[foot(*c) for c in over]; n = len(P); g.append(tube(P,[r*.55]+[r*lerp(1.12,.80,i/(n-2)) for i in range(1,n-1)]+[.004],"root" if k%2==0 else "root2",8,4,.9,wobble=.20,seed=k+j))
            p,e = arr(P[-3]),arr(P[-1]); s_ = nrm(np.cross(e-p,F[:3,2]))*(1 if k%2 else -1); g.append(tube([p,lerp(p,e,.6)+s_*.030,lerp(p,e,.9)+s_*.062],[r*.55,r*.38,.003],"root2",6,3,.7))          # a side root
        for k in range(8):          # torn trouser leg round the place where they come out
            a = 2*math.pi*k/8+.2; p = shin(.04+.05*q.uniform(),a,.004); n = nrm(p-lerp(K,A,.05)); g.append(leaf(.062*q.uniform(.8,1.3),.030,"trous",.5,.2,.010,[1,.9,.7,.4,.05],6,5,.1,k,ink=.75).x(m=frame_z(p,np.cross(n,ax),nrm(n*.75+ax*.62))))
        for x,y,rz in ((.085,.035,30),(.090,-.030,-35),(.045,.062,80),(.040,-.060,-80)): g.append(leaf(.058,.028,"boot",.7,.2,.012,[1,.95,.75,.4,.05],6,5,.1,int(x*999),ink=.8).x(m=F@M((x,y,.060),(0,-52,rz))))          # the leather stands open
        s = -1 if j==0 else 1; p = shin(.36,s*1.5,.018); n = nrm(p-lerp(K,A,.42)); e = p+n*.066+arr([0,0,.034]); g += [tube([p,lerp(p,e,.6)+arr([0,0,-.008]),e],[.008,.006,.005],"vine",6,3,.6)]+[leaf(.052,.022,"bud",.5,.5,.007,nu=6,nv=5,ink=.6).x(m=frame_z(e,nrm(n+arr([0,0,.8])))@M(rot=(0,-52,r_))) for r_ in range(0,360,72)]
    return [(gsum(g),np.eye(4))]
def g_sap(D):
    P,_ = sleeve(D,1); m = D["cuff"][1]; q = RS(70); g = []; N = 9; T_ = np.linspace(.22,1.,N); pts = [along(P,t)[0] for t in T_]          # from the elbow the arm is stem
    sw = [.056,.074,.078,.084,.080,.084,.074,.066,.056]; g.append(tube(pts,[r*(1+.035*ph(D,1,-k*.7)) for k,r in enumerate(sw)],"stem",13,3,1.,wobble=.05))
    c,d = along(P,.21); F = frame_z(c,d,D["T"][:3,0])
    for k in range(9):          # what is left of the sleeve
        a = 2*math.pi*k/9; n = F[:3,0]*math.cos(a)+F[:3,1]*math.sin(a); g.append(leaf(.058*q.uniform(.8,1.3),.030,"rag",.35,.2,.010,[1,.95,.75,.45,.05],6,5,.1,k,ink=.8).x(m=frame_z(c+n*.062,np.cross(n,d),nrm(d*.7+n))))
    for t,a in ((.55,.9),(.66,-2.1)): c,d = along(P,t); f = frame_z(c,d); n = f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a); g.append(leaf(.095,.034,"lf",.35,.4,.010,nu=9,nv=5,ink=.7).x(m=frame_z(c+n*.070,np.cross(n,d),nrm(n+d*.45))))
    return [(gsum(g),np.eye(4)),(trumpet(),m@M((0,0,.004),(0,0,0),(1+.04*ph(D,1),1+.04*ph(D,1),1.)))]
@cached
def trumpet():          # local +Z = towards the hand; the hand comes out of it like the tongue of a lily
    def fn(U_,V,k=1.,l=0.):
        a = V*6.2832; pe = .5+.5*np.cos(a*5); r = np.interp(U_,[0,.25,.55,.8,1.],[.058,.064,.084,.120,.158])*(1-.30*(1-pe)*U_**3); z = np.interp(U_,[0,.25,.55,.8,1.],[-.060,-.02,.035,.068,.060])+.035*pe*U_**2-.055*U_**5*pe; return (r-l)*np.cos(a), (r-l)*np.sin(a), z+l
    g = [sheet(lambda U_,V: fn(U_,1-V),"petal",13,51,.012,1.,back="petin")]
    n = g[0].normals(); i = 6*51+5; g[0] = g[0] if n[i][:2]@g[0].v[i][:2]>0 else sheet(fn,"petal",13,51,.012,1.,back="petin")
    for k in range(5):
        a = 6.2832*k/5
        for l in (.012,-.012): g.append(stroke([arr(fn(arr(u),arr(a/6.2832),1.,l)).ravel() for u in np.linspace(.15,.93,7)],.0055,2,"vein"))
    for k in range(5): a = 6.2832*(k+.5)/5; g.append(leaf(.060,.024,"lf",-.45,.3,.009,nu=8,nv=5,ink=.7).x((.056*math.cos(a),.054*math.sin(a),-.035),(0,-68,math.degrees(a))))          # sepals
    return gsum(g)
# ---- burrow
@cached
def paw(op):
    """a mole's digging hand over his own: broad pink palm, five thick fingers, claws like garden forks; same frame as fist()"""
    q = RS(80); g = [ball((.068,.060,.080),"pawp",16,12,.04,3).x((-.012,.004,0))]
    for i,z in enumerate((-.054,-.018,.018,.054)):
        k = 1.+.10*(i in (1,2)); g.append(tube([(-.010,.044,z*1.05),(.036,.050,z*1.2),(.064+op*.020,.030,z*1.32)],[.0240,.0255,.0215],"pawp",9,3,.85)); z2 = z*1.36
        g.append(tube([(.056+op*.02,.036,z2),(.086*k+op*.030,.016,z2*1.04),(.090*k+op*.070,-.026+op*.012,z2*1.10),(.062*k+op*.092,-.070+op*.030,z2*1.12)],[.0190,.0195,.0140,.002],"clw",7,3,.85))
    a = [(-.018,-.040,.040),(.020,-.056,.050),(.050,-.044,.056)]; g += [tube(a,[.024,.0225,.017],"pawp",9,3,.85),tube([(.046,-.047,.056),(.086,-.044,.062),(.122,-.018,.066)],[.0180,.0150,.002],"clw",7,3,.75)]
    for y,z in ((-.050,-.030),(-.056,.004)): g.append(ball((.026,.012,.017),"bud",9,6,.05,1,.5).x((.004,y,z)))
    for k in range(34):          # dark mole fur where the paw comes out of the cuff
        t = q.uniform(0,6.28); y,z = .060*math.cos(t),.072*math.sin(t); g.append(spike((-.052+q.uniform(-.012,.016),y*.92,z*.92),(q.uniform(.4,1.),math.cos(t)*.8,math.sin(t)*.8),q.uniform(.040,.062),.017,"mfur",(0,0,0),5,.5,2))
    return gsum(g)
def g_paws(D): return [(paw(1. if o else 0.),m@M(sc=1.22)) for m,o in hands(D)]
@cached
def ruff():
    q = RS(90); g = []
    for row,(l,L0,up) in enumerate(((.0,.190,.20),(.014,.180,-.12),(.024,.150,-.42))):
        for k in range(31):          # a badger's mane from shoulder to shoulder, white stripe in the middle
            u = (k-15)/15; a = math.pi+u*1.50+q.uniform(-.04,.04); s = abs(u); mt = "bg1" if s<.14 else "bg2" if s<.46 else "bg1" if s<.64 else "bg3" if (k+row)%3 else "bg2"
            p = arr([.088*math.cos(a)-.004-l,.118*math.sin(a),.425-.024*row]); d = arr([math.cos(a),math.sin(a)*1.10,up+.15*q.uniform(-1,1)]); g.append(spike(p,d,L0*q.uniform(.85,1.2)*np.interp(s,[0,.35,.6,1],[.45,.55,1.,1.05]),.0215,mt,(0,0,-.040),5,.6))
    return gsum(g)
@cached
def badgerhead(sway):
    """white stripes in the locks left and right of his face, a dark one behind each, and small round ears under the brim; head units"""
    g = []; q = RS(92)
    for s in (1,-1):
        def lock(a, L, w, mt, k, dz=0.):          # along the hair clump at that angle, a little fatter than the hair under it
            a = math.radians(a)*s; d = arr([math.cos(a),math.sin(a),0]); p0 = arr([-.02,0,.32+dz])+d*arr([.172,.172,0]); z = arr([0,0,1]); g.append(tube([p0,p0+d*.052-z*L*.35,p0+d*(.062+sway*.03)-z*L*.75,p0+d*(.105+sway*.06)-z*L*1.08],[w*.85,w,w*.72,.003],mt,8,4,.9,flat=.62,seed=k))
        lock(55,.195,.032,"bg1",1); lock(64,.235,.035,"bg1",5,.012); lock(76,.255,.036,"bg2",2); lock(88,.225,.030,"bg1",3); lock(97,.270,.034,"bg1",6,.010); lock(110,.255,.034,"bg2",4)
        E = M((-.020,s*.246,.268),(s*-24,0,s*18))          # small, dark, only the upper edge white, the root in the hair
        ear = [ball((.026,.046,.050),"bg2",14,10,.05,1,.9),ball((.014,.027,.030),"mfur",12,8,.10,2,.35,.8).x((.016,s*.003,-.008)),tube([(.004,.045*math.sin(a),.050*math.cos(a)) for a in np.linspace(-1.25,1.25,7)],[.006,.013,.016,.017,.016,.013,.006],"bg1",7,3,.7)]
        g.append(gsum(ear).x(m=E))
    return gsum(g)
def g_badger(D):
    hk = next((k for k,v in U._ha.items() if any(v is g for g,_ in D["body"])),0.)
    sw,fl,li = D["tail"]; w = ph(D,1,.4); out = [(ruff(),D["T"]),(badgerhead(hk),D["H"])]; b = arr([-.125,0,-.030]); up = np.clip(sw,-.4,1.5)          # and the tail, out through the split of the coat
    c = [b,b+arr([-.10,.008*w,-.065+.05*up]),b+arr([-.20,.026*w,-.075+.10*up]),b+arr([-.275,.050*w,-.020+.15*up]),b+arr([-.315,.070*w,.075+.16*up])]; g = [tube(c,[.030,.046,.054,.046,.012],"bg3",10,3,.6)]; q = RS(91); s_ = spline(c,8)
    for k in range(92):
        t = q.uniform(.02,1.)**.9; i = min(int(t*(len(s_)-1)),len(s_)-2); d = nrm(s_[i+1]-s_[i]); f = frame_z(s_[i],d,(0,0,1)); a = q.uniform(0,6.28); n = f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a); r = np.interp(t,[0,.25,.55,.8,1.],[.028,.044,.052,.042,.012])
        g.append(spike(s_[i]+n*r*.8,nrm(d*1.05+n*.8),lerp(.070,.110,t),.024,"bg1" if t>.72 else "bg2" if .44<t else "bg1" if t>.26 else "bg3",(0,0,0),5,.6,2))
    return out+[(gsum(g+[tear(.050,7,.050,1.,9,up=25).x(m=frame_z((-.128,0,-.028),(-1,0,-.25)))]),D["T"])]
def knob(p, r, sd=0): return ball((r,r*.9,r),"bonec",10,8,.10,sd,.8).x(p)
def bone(a, b, r, sd=0):
    a,b = arr(a),arr(b); d = nrm(b-a); s = nrm(np.cross(d,(.3,.2,1.))); return [tube([a,lerp(a,b,.18),lerp(a,b,.5)+s*.006,lerp(a,b,.82),b],[r*1.25,r*.92,r*.78,r*.92,r*1.25],"bonec",9,3,.9),knob(a+s*r*.7,r*1.05,sd),knob(a-s*r*.7,r*1.0,sd+1),knob(b+s*r*.7,r*1.0,sd+2),knob(b-s*r*.7,r*1.05,sd+3)]
@cached
def clawroot(): return gsum([tear(.062,8,.050,1.1,12).x(m=FT(1.28,.165,.016))]+[tube([onT(1.28+a,.165+z,.016),onT(1.28+a*.45,.165+z*.45,.034),onT(1.28,.165,.052)],[.011,.010,.014],"sinew",6,3,.6) for a,z in ((.36,.03),(-.38,.02),(.05,.058),(-.02,-.058))])
def g_claw(D):
    T = D["T"]; S = D["shovel"]; o = xf(T,[onT(1.28,.165,.020)])[0]; ax = S[:3,2]; L = .335; g = []
    hz = (np.linalg.inv(S)@hands(D)[0][0])[2,3]; z = float(np.clip(hz-.19+.38*ease((.36-hz)/.10),.05,.52)); gp = S[:3,3]+ax*z; dist = np.linalg.norm(gp-o); k = ease((dist-.38)/.08)          # it helps to hold the shovel; when the shovel is gone it curls up in front of his ribs
    if D["an"]=="grabbed": k = max(k,ease((D["i"]-2)/3))
    if D["an"]=="lie": k = max(k,ease((D["i"]-1)/3))
    rest = xf(T,[(.235,.235+.01*ph(D,1),.235+.012*ph(D,1,1.))])[0]; w = lerp(gp,rest,k); pole = T[:3,:3]@arr([.05,1.,.30]); d = w-o; dl = np.linalg.norm(d); w = o+d*min(1,L*1.92/max(dl,1e-6))
    app = nrm(gp-o-ax*((gp-o)@ax)) if k<1 else T[:3,0]; app = nrm(lerp(app,T[:3,:3]@nrm((.55,-.35,.75)),k)); wr = w-app*.058; e = ik(o,wr,L,L*.86,pole); g += bone(o,e,.0285,1)+bone(e,wr,.0250,5)+[ball((.027,.031,.027),"boner",10,8,.10,9,.8).x(wr)]
    side = nrm(np.cross(ax if k<.5 else T[:3,1],app)); axh = nrm(lerp(ax,T[:3,:3]@nrm((.4,.3,.85)),k)); side = nrm(np.cross(axh,app))
    q = 1.28          # the hand
    for j,(h,L_) in enumerate(((.040,1.),(.004,1.12),(-.034,1.))):          # three hooks from one side, a thumb from the other
        h *= q; p0 = wr; p1 = w+axh*h*1.1+side*.044-app*.004; p2 = w+axh*h*1.15+side*.032+app*.042*L_; p3 = w+axh*h*1.1-side*.034*L_+app*.044; g += [tube([p0,lerp(p0,p1,.6)+side*.010,p1,p2],[.0155,.0135,.0155,.013],"bonec",7,3,.8),tube([lerp(p1,p2,.8),p2+app*.008-side*.010,p3],[.016,.0135,.0015],"boner",7,3,.8)]
    p1 = w-side*.040+axh*.015; g += [tube([wr,p1,w-side*.034+app*.036+axh*.020],[.0155,.0148,.0115],"bonec",7,3,.8),tube([w-side*.035+app*.030+axh*.020,w-side*.016+app*.056+axh*.022,w+side*.016+app*.056+axh*.022],[.0148,.0122,.0015],"boner",7,3,.8)]
    return [(clawroot(),T),(gsum(g),np.eye(4))]
HA,HZ = -.62,.245          # where the worm looks out of the hat
def HT(a, z, l=0.): r = np.interp(z,[.0,.03,.12,.24,.385,.425],[.176,.18,.176,.184,.212,.222])+l; return U.crook(arr([[r*math.cos(a),r*math.sin(a),z]]))[0]
def worm(D, p, n, u, s, sc, k=1., pts=None):
    """from p outwards along n, up u: neck, saddle, head that looks about"""
    q = ph(D,1); q2 = ph(D,1,-1.1); turn = .95+.40*q if pts else .75*q; hd = nrm(n*math.cos(turn)+s*math.sin(turn)+u*((-.02 if pts else -.10)+.12*q2)); hl,ht = (.128,.010) if pts else (.125,.015); K = lambda x,y,z: p+(n*x+s*y+u*z)*sc*k
    c = [K(-.02,0,-.01),K(.060,0,.0),K(.125,-.030,.045),K(.128,-.050-.01*q,.125),K(.100,-.012+.012*q,.185)]
    if pts: c = [K(*x) for x in pts(q)]
    h0 = c[-1]; c += [h0+(hd*.052+u*.026)*sc*k,h0+(hd*hl+u*.000)*sc*k]; r = [v*k for v in ((.028,.034,.041,.043,.042,.035,ht) if pts else (.048,.050,.049,.046,.043,.037,ht))]
    t = tube(c,r,"wrmp" if pts else "wrm",14,5,.95); sp = spline(np.hstack([arr(c),arr(r)[:,None]]),5); g = [t]
    for i in range(3,len(sp)-4,2):          # rings
        d = nrm(sp[i+1][:3]-sp[i-1][:3]); f = frame_z(sp[i][:3],d); g.append(tube([sp[i][:3]+(f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a))*sp[i][3]*1.00 for a in np.linspace(0,6.283,15)[:-1]],.0042,"wrmr",5,1,0,closed=True))
    i = 9 if pts else 13; g.append(tube([sp[j][:3] for j in range(i-2,i+4)],[sp[j][3]*1.13 for j in range(i-2,i+4)],"wrms",14,2,.7))          # the saddle
    f = frame_z(h0,hd,u); up,sd = f[:3,0],f[:3,1]
    if pts:          # bent over the edge and looking across his chest: always the profile of a worm, never a straight thing
        e0 = h0+(hd*.030+up*.036)*k
        for v in (1,-1): g += [eyeball(e0+(sd*v*.024+up*.006)*k,nrm(hd*.8+sd*v*.75+up*.35),.0240*k,.50),lidcap(e0+(sd*v*.024+up*.006)*k,nrm(hd*.8+sd*v*.75+up*.2),.0250*k,0,.22,"wrmp",.6)]
        g += [stroke([h0+(hd*(.030+.062*t)+sd*v*(.032-.018*t)+up*(-.012+.004*t))*k for t in np.linspace(0,1,5)],.0055*k,2) for v in (1,-1)]; return g
    e0 = h0+(hd*.044+u*.044)*k
    for v in (1,-1): g += [eyeball(e0+(sd*v*.026+up*.0242)*k,nrm(hd+sd*v*.35+up*.25),.0245*k,.46),lidcap(e0+(sd*v*.026+up*.024)*k,nrm(hd+sd*v*.35+up*.1),.0255*k,0,.30,"wrms",.6)]
    g.append(stroke([h0+(hd*(.104-.030*abs(x)**2)+sd*x*.028+u*(-.012+.012*x*x))*k for x in np.linspace(-1,1,7)],.0055*k,2)); return g          # a small content mouth
def g_worm(D):
    q = ph(D,1); n = nrm(HT(HA,HZ,.1)-HT(HA,HZ)); u = arr([0,0,1.]); g = worm(D,HT(HA,HZ,-.03),n,u,nrm(np.cross(u,n)),arr([1,1,1.28]))          # the hat is pressed flat in height; the worm is not
    tl = [HT(HA+1.0,.30,-.03),HT(HA+1.0,.30,.050),HT(HA+1.14,.255,.105),HT(HA+1.24,.175,.110+.012*q)]; g.append(tube(tl,[.032,.031,.020,.002],"wrm",11,4,.9))          # the other end hangs out of a second hole
    for tt,rr,k in ((.55,.030,0),(1.1,.029,1),(1.6,.025,2),(2.1,.018,3)): sq = spline(tl,8); j = int(tt*8); d = nrm(sq[j+1]-sq[j]); f = frame_z(sq[j],d); g.append(tube([sq[j]+(f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a))*rr*1.10 for a in np.linspace(0,6.283,13)[:-1]],.004,"wrmr",5,1,0,closed=True))
    for a,z,r_,k in ((HA,HZ,.060,14),(HA+1.0,.30,.042,15)): nn = nrm(HT(a,z,.1)-HT(a,z)); g.append(tear(r_,8,.045,1.,k,"hat",30).x(m=frame_z(HT(a,z,.006),nn)))
    return [(gsum(g),D["hat"])]
PA,PZ = -.60,.225
@cached
def pocket():
    """a sewn-on breast pocket, lifted off the chest so it lies over every coat"""
    def fn(U_,V): z = lerp(PZ+.022,PZ-.100,U_); a = PA+(V-.5)*(1.02-.18*U_**3); r = tr(z)+.034+.066*np.sin(V*math.pi)**.7*(1-.70*U_); return r*EL[0]*np.cos(a), r*EL[1]*np.sin(a), z-.012*np.sin(V*math.pi)*U_**4
    g = [sheet(fn,"pock",10,13,.016,1.,back="hole_")]; f = lambda u,v,l=.010: arr(fn(arr(u),arr(v)))+arr([math.cos(PA),math.sin(PA),0])*l
    for c in ([f(u,.09) for u in np.linspace(.12,.90,8)],[f(.90,v) for v in np.linspace(.09,.91,8)],[f(u,.91) for u in np.linspace(.90,.12,8)]): g += [stroke([c[i],lerp(c[i],c[i+1],.62)],.0065,1,"thread") for i in range(len(c)-1)]
    g.append(tube([f(.02,v,.004) for v in np.linspace(0,1,9)],.0095,"pockd",6,2,.7)); return gsum(g)
def g_pocket(D):
    T = D["T"]; n = nrm([math.cos(PA),math.sin(PA)*1.15,0]); u = arr([0,0,1.]); p = onT(PA,PZ,.030)+n*.004
    w = worm(D,p,n,u,arr([-n[1],n[0],0]),arr([1,1,1.]),1.05,lambda q: [(-.010,-.028,-.050),(-.004,-.036,.010),(.004,-.044,.068),(.020,-.026+.004*q,.108),(.030,.010+.006*q,.118)])
    s_ = arr([-n[1],n[0],0]); tl = [p+n*a+s_*b+u*c for a,b,c in ((0,.050,-.050),(.012,.050,.004),(.036,.052,.020),(.062,.055,-.006),(.066,.060+.004*ph(D,1),-.050),(.056,.070+.008*ph(D,1),-.078))]; w.append(tube(tl,[.030,.030,.028,.024,.015,.002],"wrmp",11,4,.9))          # the other end hangs over the edge
    for q_ in range(6,21,3): sq = spline(tl,4); f = frame_z(sq[q_],nrm(sq[min(q_+1,len(sq)-1)]-sq[q_-1])); w.append(tube([sq[q_]+(f[:3,0]*math.cos(a)+f[:3,1]*math.sin(a))*np.interp(q_/4,[0,1,2,3,4,5],[.030,.030,.028,.024,.015,.002])*1.08 for a in np.linspace(0,6.283,13)[:-1]],.004,"wrmr",5,1,0,closed=True))
    return [(pocket(),T),(gsum(w),T)]
mat("pock","#c09a66","#94704c",var=.6,ns=7); mat("pockd","#6f5140",hatch=0)
GROW = dict(roots=g_roots,comfy_rot=g_belly,mold=g_mold,spore_burst=g_spore,tunnel=g_badger,claw=g_claw,thorns=g_thorns,sap=g_sap,pumpkin=g_pumpkin,festering=g_fester,paws=g_paws,worm=g_worm,worm_pocket=g_pocket)          # in the order the game should lay them
def look(D, coat="coat", hat="hat", shovel="shovel"):
    """everything he wears, for the hole"""
    H = [p for p in piece(hat,D) if p[0].m[0]!="holdout"]; S = [p for p in piece(shovel,D) if p[0].m[0]!="holdout"]; cov = hat=="hat" or HATS[hat][1]; return bare(D,not cov)+COATS[coat](D)+H+S
def frame(an, i, n): D = split(an,i,n); D["an"],D["i"],D["n"],D["t"] = an,i,n,i/n; return D
def grow(nm, D, *a): return GROW[nm](D)+holes(look(D,*a))
def gkey(nm): return "grow_"+nm
if __name__=="__main__":
    a = args(); names = list(GROW) if a[0]=="all" else a[0].split(","); every = tuple(range(8)); t0 = time.time(); N = {m:c for m,c,_ in MOVES}
    test = eval(a[2]) if len(a)>2 and a[1]=="test" else None; only = a[1].split(",") if len(a)>1 and not test else None
    if test:
        wear = a[3:6] or ["coat","hat","shovel"]; tag = os.environ.get("GG_TAG","g")
        for j,(an,i,dirs) in enumerate(test):
            D = frame(an,i,N[an])
            for nm in names+["body"]: camera(W_*gg.UP,H_*gg.UP,AY*gg.UP,len(dirs)); place(look(D,*wear) if nm=="body" else grow(nm,D,*wear),dirs,W_*gg.UP); shoot(os.path.join(gg.TMP,"%s_%s_%d.png"%(tag,nm,j)))
        print("TEST",time.time()-t0)
    else:
        done = 0; left = int(os.environ.get("GG_BATCH","0")) or 10**9; flag = os.path.join(os.path.dirname(gg.TMP),"busy")
        for nm in names: d = os.path.join(gg.TMP,gkey(nm)+"_s"); os.makedirs(d,exist_ok=True); json.dump([gkey(nm),MOVES,W_,H_,AY,.0001,0.,list(every),["grabbed"]],open(os.path.join(d,"meta.json"),"w"))
        def go():
            global done, left
            for an,n,_ in MOVES:
                if only and an not in only: continue
                for i in range(n):
                    D = None
                    for nm in names:
                        q = os.path.join(gg.TMP,gkey(nm)+"_s","%s%d.png"%(an,i))
                        if os.path.exists(q): continue
                        if left<=0 or os.path.exists(flag): return
                        dirs = (1,) if an=="grabbed" else every; D = D or frame(an,i,n); camera(W_,H_,AY,len(dirs)); place(grow(nm,D),dirs,W_); shoot(q+".part.png"); os.replace(q+".part.png",q); done += 1; left -= 1
        go(); print("RENDERED %d in %.0f s"%(done,time.time()-t0))
