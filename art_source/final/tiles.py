import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
N = 384
hx = lambda s: arr([int(s[i:i+2],16)/255 for i in (1,3,5)])
S, T_ = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N)       # s = column, t = row, both 0..1
def pn(cells, seed, s=S, t=T_):
    """periodic smooth value noise 0..1"""
    g = np.random.RandomState(seed).rand(cells,cells); a=s*cells; b=t*cells; i=np.floor(a).astype(int); j=np.floor(b).astype(int); u=a-i; v=b-j; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10)
    q = lambda y,x: g[y%cells,x%cells]
    return (q(j,i)*(1-u)+q(j,i+1)*u)*(1-v)+(q(j+1,i)*(1-u)+q(j+1,i+1)*u)*v
def fbm(cells, seed, o=4, **k): return sum(pn(cells*2**i, seed+i*7, **k)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def cells(n, seed, warp=.02):
    """periodic Voronoi: (edge distance, cell id value)"""
    r = np.random.RandomState(seed); p = r.rand(n,2); idv = r.rand(n); s = S+warp*(fbm(6,seed+3,2)-.5)*2; t = T_+warp*(fbm(6,seed+4,2)-.5)*2
    d1 = np.full(S.shape,9.); d2 = d1.copy(); c = np.zeros(S.shape)
    for k,(a,b) in enumerate(p):
        dx = (s-a+.5)%1-.5; dy = (t-b+.5)%1-.5; d = np.hypot(dx,dy); n1 = d<d1; d2 = np.where(n1,d1,np.minimum(d2,d)); c = np.where(n1,idv[k],c); d1 = np.where(n1,d,d1)
    return d2-d1, c
sm = lambda x,a,b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
win = lambda x: sm(np.minimum(x,1-x),.03,.20)
def vary(f, seed, w):
    """same field at the borders, different inside"""
    return f(100)*(1-w)+f(seed)*w
def soil(cols, seed, sides=False, amount=1., calm=1.):
    """painted soil: pigment pools, clods outlined with broken ink, grit; periodic and identical on every tile border"""
    w = win(S) if sides else win(S)*win(T_); V = lambda f: vary(f, seed, w)
    a,b,c,d = (hx(q) for q in cols); n1 = V(lambda s: fbm(3,s,4)); n2 = V(lambda s: fbm(9,s+50,3)); n3 = V(lambda s: fbm(40,s+90,2))
    col = a+(b-a)*(sm(n1,.38,.64)*calm)[...,None]; col = col+(c-col)*(sm(n2,.56,.72)*.55*calm)[...,None]; col = col*(1+(n3-.5)*.22)[...,None]
    e1,i1 = cells(26,100); e2,i2 = cells(26,seed); e = np.where(w>.5,e2,e1); idv = np.where(w>.5,i2,i1); e = np.where(np.abs(w-.5)<.06, .2, e)
    col = col*(1+(idv-.5)*.13*sm(e,0,.02))[...,None]
    mask = V(lambda s: fbm(4,s+31,2)); ln = (1-sm(e,.004,.013))*sm(mask,.46,.60); col = col+(d-col)*(ln*.72*amount*calm)[...,None]
    hi = (sm(e,.012,.02)-sm(e,.022,.04))*sm(mask,.46,.6); col = col*(1+hi*.10)[...,None]
    r = np.random.RandomState(seed+5)          # grit, straw and short pen ticks, kept off the borders
    for k in range(int(70*amount)):
        x,y = r.uniform(.05,.95,2); q = r.uniform(.003,.0075); an = r.uniform(0,3.14); dx=S-x; dy=T_-y; u = dx*math.cos(an)+dy*math.sin(an); v = -dx*math.sin(an)+dy*math.cos(an)
        L = q*r.choice([1.2,1.2,5]); m = 1-sm(np.hypot(u/L*q, v),q*.55,q); cc = d if r.rand()<.55 else hx("#b79a74"); col = col+(cc-col)*(m*r.uniform(.35,.8))[...,None]
    return col
def hgt(seed, amp, sides=False):
    def f(s, t):
        w = win(s)*(sm(np.minimum(t,1-t),.0,.12) if sides else win(t)); return amp*2*(fbm(4,seed,3,s=s,t=t)-.5)*w
    return f

# ------------------------------------------------------------------ props that live on tiles
def props():
    mat("stone","#a39686","#7c7270",var=.5); mat("stone2","#8d8378","#6a5f60",var=.5); mat("root","#a07a55","#6f5040",ns=8,var=.6); mat("rootd","#84624a","#5a4038",ns=8); mat("dry","#c08a45","#8f5a35",var=.6); mat("dry2","#a8553d","#743a38",var=.6)
    mat("moss","#8b9a55","#5f7242",var=.6); mat("bone","#e6dabb","#b8a68c"); mat("cap","#dfcfa6","#b99b78"); mat("iron","#6a6670","#4a4650",var=.6,gloss=.25,spots=("#9a5f45",8,.62)); mat("briar","#75604f","#4c3d3f",ns=8,var=.6); mat("thorn","#c4a585","#8d6a5b"); mat("rose","#8d4a68","#5b2f4e",var=.6); mat("hole","#2c1e22",hatch=0,edge=0,flatlit=1.)
    mat("clod","#6d5040","#533b34",var=.6)
def pebble(x,y,r,seed,m="stone"): return ball((r*1.15,r*.9,r*.7),m,12,8,.12,seed,ink=.7).x((x,y,r*.25),(0,0,seed*47))
def rootline(p, r0, seed, m="root", r1=.004): return tube(p, list(np.linspace(r0,r1,len(p))), m, 9, 5, .85, wobble=.16, seed=seed)
def dryleaf(x,y,rz,L,m,seed): return leaf(L,L*.34,m,.18,.55,.006,[.08,.6,.95,1,.8,.45,.05],nu=11,nv=7,jag=.22,seed=seed,ink=.75).x((x,y,.012),(8,-6,rz)) + tube([(x,y,.02),(x-math.cos(math.radians(rz))*L*.3,y-math.sin(math.radians(rz))*L*.3,.008)],[.005,.003],m,5,1,.6)
def shroom(x,y,h,m="cap"): return tube([(x,y,0),(x+h*.12,y,h*.5),(x,y,h)],[h*.16,h*.12,h*.11],"bone",7,3,.7) + ball((h*.42,h*.42,h*.34),m,14,8,.06,int(h*999),ink=.75).d(lambda v: np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-h*.05)],-1)).x((x,y,h*.98))

# ------------------------------------------------------------------ floor
def grid(fn, m, n=64):
    g = sheet(fn, m, n, n, .001, 0.); k = n*n; g.v = g.v[:k]; g.tc = g.tc[:k]; g.st = g.st[:k]; g.ink = g.ink[:k]; q = (g.f<k).all(1); g.f = g.f[q]; g.m = [m]*len(g.f); return g
def floor(i):
    setup(16); props(); im = image("f", soil(("#8a664b","#755340","#9a7857","#3d2a28"), 200+i*13, calm=.26, amount=(.55,.7,.6,.75)[i])); mat("soil","#888888",tex=im,hatch=.10,edge=0.); h = hgt(300+i,.022)
    e = .06; P = [(grid(lambda U,V: (lerp(-.5-e,.5+e,U), lerp(-.5-e,.5+e,V), h(lerp(-e,1+e,U)%1,lerp(-e,1+e,V)%1)),"soil",80), np.eye(4))]; P[0][0].st = P[0][0].v[:,:2]+.5
    r = np.random.RandomState(70+i); ex = [pebble(r.uniform(-.38,.38),r.uniform(-.38,.38),r.uniform(.008,.014),k+i*9,("clod","stone2")[k%3==0]) for k in range((3,5,4,6)[i])]
    for g in ex: g.ink *= .4      # litter lives in the decals
    P += [(g,np.eye(4)) for g in ex]; w,hh,ay = 240,180,100
    camera(w,hh,ay); place(P,[0],w); q = os.path.join(TMP,"fl.png"); shoot(q); a = readpng(q)
    Y,X = np.mgrid[0:hh,0:w]; m = np.abs(X+.5-w/2)/96+np.abs(Y+.5-ay)/48 <= 1+1.5/48
    a[...,3] = m; a = a[ay-51:ay+51, w//2-100:w//2+100]; writepng(os.path.join(ART,"floor%d.png"%i), a); manifest("props","floor%d"%i,{"file":"floor%d.png"%i,"size":[200,102],"anchor":[100,51]}); return a

# ------------------------------------------------------------------ walls
def block(i, H, cracked=False, low=False):
    setup(16); props(); ts = 400+i*13
    side = soil(("#7d5b47","#664838","#8d6c50","#33232a"), ts, sides=True); t = T_[...,None]; side = side*(1-.38*(1-sm(t,.0,.30)))        # dark foot
    strat = sm(np.abs(T_-(.60+.035*np.sin(S*2*math.pi)+.02*np.sin(S*4*math.pi+1))),.0,.035)[...,None]; side = side*(1-.20*(1-strat)); side = side*(1+.10*sm(t,.72,.95))
    top = soil(("#4f3a35","#42302f","#5d463b","#241a1f") if low else ("#5f4739","#4f3a33","#705641","#2b1e22"), ts+5, amount=1.1)
    mat("side","#888888",tex=image("side",side),hatch=.28,edge=0.); mat("topm","#888888",tex=image("top",top),hatch=.10,edge=0.)
    e = .5+.007; hs = hgt(500+i,.075,True); ht = hgt(600+i,.05)
    def gx(U,V): z=V*H; return e+hs(U,z), lerp(-e,e,U), z                          # +X face (screen right)
    def gy(U,V): z=V*H; return lerp(-e,e,U), -e-hs(1-U,z), z                       # -Y face (screen left)
    P = [grid(gx,"side",72), grid(gy,"side",72), grid(lambda U,V:(lerp(-e,e,U),lerp(-e,e,V),H+ht(U,V)*(.4 if low else 1)),"topm",72)]
    for k in (0,1): P[k].st = np.stack([P[k].v[:,1-k]+.5, P[k].v[:,2]],-1)
    P[2].st = P[2].v[:,:2]+.5; f = .5
    X = lambda y,z,o=.0: (f+o,y,z); Yy = lambda x,z,o=.0: (x,-f-o,z)     # relief: roots and stones, kept inside the tile sideways
    R = [[rootline([(.1,-.05,1.0),(.18,-.22,1.02),(.20,-.40,1.02),Yy(.19,.96,.015),Yy(.10,.74,.02),Yy(.14,.50,.015),Yy(.02,.28,.01),Yy(-.04,.10,-.02)],.048,1), rootline([Yy(.12,.56,.01),Yy(.24,.40,.012),Yy(.27,.22,-.01)],.020,2),
          rootline([X(-.12,.86,-.02),X(-.05,.66,.015),X(-.12,.46,.015),X(-.02,.26,-.02)],.026,3,"rootd"), ball((.03,.09,.065),"stone2",14,9,.1,3,.9).x(X(.24,.34)), ball((.03,.06,.045),"stone",12,8,.1,4,.9).x(Yy(-.27,.62),(0,0,90)), ball((.02,.035,.03),"stone",10,7,.1,5,.8).x(X(.17,.24))],
         [rootline([(-.30,.15,1.0),(-.05,.05,1.03),(.20,.10,1.03),(.42,.16,1.02),X(.18,.94,.02),X(.10,.72,.03),X(.20,.48,.02),X(.12,.22,.02),X(.16,.02,.0)],.064,6), rootline([X(.12,.66,.015),X(-.06,.52,.02),X(-.14,.32,.01),X(-.26,.20,-.02)],.030,7), rootline([(-.05,.05,1.02),(-.12,-.20,1.02),(-.16,-.42,1.01),Yy(-.18,.93,.012),Yy(-.28,.70,.015),Yy(-.24,.46,.01),Yy(-.32,.28,-.02)],.038,8,"rootd"),
          rootline([Yy(-.26,.62,.01),Yy(-.10,.50,.012),Yy(-.04,.34,-.01)],.018,9,"rootd"), ball((.03,.07,.05),"stone",12,8,.1,8,.9).x(Yy(.24,.42),(0,0,90)), pebble(.2,-.2,.04,3).x((0,0,1.0))],
         [ball((.035,.12,.085),"stone",16,10,.09,11,1.).x(X(-.14,.30)), ball((.03,.08,.07),"stone2",14,9,.1,12,1.).x(X(.08,.24)), ball((.03,.06,.05),"stone",12,8,.1,13,.9).x(X(.02,.44)), ball((.035,.10,.075),"stone2",16,10,.09,14,1.).x(Yy(.14,.26),(0,0,90)), ball((.03,.07,.05),"stone",12,8,.1,15,.9).x(Yy(-.02,.36),(0,0,90)),
          rootline([Yy(-.34,.98,.01),Yy(-.26,.80,.015),Yy(-.30,.60,.01),Yy(-.22,.44,-.02)],.028,16), rootline([X(.30,.97,.01),X(.24,.80,.015),X(.30,.66,-.01)],.020,17), shroom(-.15,.12,.16).x((0,0,1.0)), shroom(-.07,.18,.10).x((0,0,1.0)), rootline([(-.40,-.20,.99),(-.15,-.22,1.02),(.10,-.15,1.02),(.35,-.25,.99)],.030,18,"rootd")]][i]
    if low:      # keep only what is below the cut, add sawn root ends and stones in the cut face
        R = [g for g in R if g.v[:,2].max()<H]; r = np.random.RandomState(i+3)
        for _ in range(3): x,y = r.uniform(-.34,.34,2); R.append(ball((.035+.03*r.rand(),.03+.02*r.rand(),.012),["stone","stone2"][r.randint(2)],12,8,.12,r.randint(99),.7).x((x,y,H+.004)))
        x,y = r.uniform(-.25,.25,2); R += [lathe([(0,-.01),(.040,-.01),(.043,.012),(.036,.018),(0,.018)],"rootd",14,.06,2,ink=.8).x((x,y,H)), lathe([(0,.0),(.030,.0),(0,.004)],"bone",12,.05,ink=0).x((x,y,H+.017)), stroke([(x+.016*math.cos(a),y+.016*math.sin(a),H+.022) for a in np.linspace(0,5.8,8)],.003)]
    else:        # clods and rootlets that break the straight rim
        r = np.random.RandomState(i*5+1)
        for k in range(9):
            a = r.uniform(-.36,.36); o = r.uniform(-.01,.01); p = (.485+o,a,1.) if k%2 else (a,-.485-o,1.); s = r.uniform(.022,.05); R.append(ball((s*1.2,s,s*.6),"clod",12,8,.14,k,.7).x(p,(0,0,r.uniform(0,180))))
        for k in range(5):
            a = r.uniform(-.38,.38); L = r.uniform(.07,.16); p = [X(a,1.,.005),X(a+.01,1.-L*.5,.022),X(a-.01,1.-L,.012)] if k%2 else [Yy(a,1.,.005),Yy(a+.01,1.-L*.5,.022),Yy(a-.01,1.-L,.012)]; R.append(rootline(p,.008,k,"rootd",.002))
    if cracked:
        R = R[2:]; cr = lambda pts,w: tube(pts,[w*.35]+[w]*(len(pts)-2)+[w*.2],"hole",6,1,0.)
        z = lambda F,L,o=.012: [F(a,b,hs(a+.5 if F is X else .5-a,b)+o) for a,b in L]
        for F,L,w in ((Yy,[(.06,1.0),(-.02,.84),(.07,.72),(-.05,.56),(.03,.42),(-.06,.26),(-.02,.10)],.016),(Yy,[(.07,.72),(.18,.63),(.20,.50),(.30,.42)],.010),(Yy,[(-.05,.56),(-.16,.50),(-.20,.36)],.009),
                      (X,[(-.02,1.0),(.05,.85),(-.03,.70),(.06,.55),(.0,.38),(.08,.22)],.016),(X,[(-.03,.70),(-.14,.62),(-.17,.48),(-.27,.42)],.010),(X,[(.06,.55),(.17,.50),(.22,.38)],.009)): R.append(cr(z(F,L),w))
        R += [cr([(.06,-.5,1.012),(.0,-.32,1.02),(.08,-.16,1.02),(.02,.02,1.02)],.014), cr([(.5,-.02,1.012),(.33,.03,1.02),(.22,-.03,1.02),(.08,-.16,1.02)],.014)]
        R += [pebble(-.02,-.545,.03,21,"stone2"),pebble(.09,-.56,.018,22),pebble(.55,.08,.028,23,"stone2"),pebble(.545,-.02,.016,24)]
    return [(g,np.eye(4)) for g in P+R]

def tangle():
    setup(16); props(); r = np.random.RandomState(8); G = []
    def cane(p, r0, seed, nt):
        q = spline(p,7); G.append(tube(p,[r0]*(len(p)-2)+[r0*.7,r0*.12],"briar",9,5,.95,wobble=.16,seed=seed))
        for k in np.linspace(2,len(q)-3,nt).astype(int):
            t = q[k+1]-q[k]; t/=np.linalg.norm(t); d = np.cross(t,r.normal(size=3)); d/=np.linalg.norm(d); b = q[k]+d*r0*.6; G.append(tube([b,b+d*.032+t*.008,b+d*.075+t*.034],[.017,.010,.0015],"thorn",6,2,.65))
    for k in range(9):          # looping canes: up from the soil, over, coil inside the tile, curl out at the tip
        a = k*.70+r.uniform(-.2,.2); R0 = r.uniform(.33,.42); sgn = 1 if k%2 else -1; h = r.uniform(.60,.92); p = []
        for m in range(10):
            u = m/9; an = a+sgn*u*r.uniform(5.2,6.4); rad = R0*(1-.45*math.sin(u*3.1)*(k%3)/2); z = [-.03,.22,.52,.80,.95,.86,.62,.40,.30,.46][m]*h/.95+r.uniform(-.05,.05)*(m>0)
            p.append((max(-.43,min(.43,rad*1.1*math.cos(an))), max(-.43,min(.43,rad*1.1*math.sin(an))), z))
        cane(p, r.uniform(.026,.038), k, 15)
    for k in range(5): a = k*1.26+.5; G.append(rootline([(.12*math.cos(a),.12*math.sin(a),.05),(.27*math.cos(a+.2),.27*math.sin(a+.2),.045),(.43*math.cos(a),.43*math.sin(a),-.01)],.036,k,"briar",.012))
    for p in ((.05,-.32,.60),(.36,.02,.58),(-.12,.05,.94)):       # withered roses
        for k in range(9): G.append(leaf(.095-.004*k,.050,"rose",.5+.05*k,.6,.008,[.4,.9,1,.8,.2],nu=7,nv=5,ink=.6).x(p,(0,-20-7*k,k*137)))
    for k in range(9):
        a = r.uniform(0,360); q = (r.uniform(-.34,.34),r.uniform(-.34,.34),r.uniform(.25,.75)); G.append(leaf(.12,.040,"moss",.3,.5,.008,jag=.15,seed=k,nu=9,nv=5,ink=.6).x(q,(0,r.uniform(-40,20),a)))
    return [(gsum(G),np.eye(4))]

def bars():
    setup(16); props(); G = []; b = .43
    def spear(x,y,h,r=.017): G.append(tube([(x,y,0),(x+.003,y,h*.5),(x,y,h)],r,"iron",8,2,.85)); G.append(lathe([(0,0),(.022,.004),(.024,.014),(.016,.022),(.040,.055),(.030,.085),(0,.155)],"iron",10,.03,ink=.8).x((x,y,h-.01)))
    for s in (-1,1):
        for o in np.linspace(-b,b,6)[1:-1]: spear(o,s*b,.82+.03*math.sin(o*9)); spear(s*b,o,.82+.03*math.cos(o*9))
        for z in (.17,.68):
            G.append(box((2*b,.034,.030),"iron",.008).x((0,s*b,z))); G.append(box((.034,2*b,.030),"iron",.008).x((s*b,0,z)))
        for t in (-1,1):
            G.append(box((.10,.10,.92),"iron",.018,.006,3).x((s*b,t*b,.46))); G.append(box((.135,.135,.045),"iron",.014).x((s*b,t*b,.92))); G.append(ball(.066,"iron",12,8,.03).x((s*b,t*b,.99))); G.append(box((.13,.13,.07),"iron",.014).x((s*b,t*b,.035)))
    for ax in (0,1):         # lock and scrolls on the two visible faces
        q = lambda a,z,o=0: (a,-b-o,z) if ax==0 else (b+o,a,z)
        G.append(box((.15,.05,.17) if ax==0 else (.05,.15,.17),"iron",.02).x(q(0,.44,.01))); G.append(ball((.022,.012,.026) if ax==0 else (.012,.022,.026),"hole",10,7,0,ink=0).x(q(0,.45,.037)))
        for s in (-1,1): G.append(tube([q(s*(.20+.055*math.cos(a)*(1-a/9)),.50+.075*math.sin(a)*(1-a/9),.004) for a in np.linspace(0,7,12)],.010,"iron",7,2,.7))
    G.append(rootline([(b,-b-.05,.0),(b+.06,-b,.20),(b,-b-.06,.42),(b-.07,-b-.03,.60),(b-.02,-b-.06,.72)],.014,4,"briar")); return [(gsum(G),np.eye(4))]

if __name__ == "__main__":
    want = args() or ["floors","walls","gates"]
    if "floors" in want:
        F = [floor(i) for i in range(4)]; big = np.zeros((420,820,4),np.float32); r = np.random.RandomState(1)
        for a in range(9):
            for b in range(9):
                X0,Y0 = 410+(a-b)*96-100, -190+(a+b)*48+9; f = F[r.choice([0,0,1,2,3])]
                if X0<0 or Y0<0 or X0+200>820 or Y0+102>420: continue
                big[Y0:Y0+102,X0:X0+200] = over(f, big[Y0:Y0+102,X0:X0+200])
        writepng(os.path.join(TMP,"floors.png"), bg(big,"#ff00ff"))
    if "walls" in want:
        for i in range(3): render_prop("wall%d"%i, block(i,1.0), 260, 320, 240, pad=0); render_prop("wall_low%d"%i, block(i,.3,low=True), 260, 320, 240, pad=0)
        render_prop("wall_cracked", block(0,1.0,True), 260, 320, 240, pad=0)
    if "gates" in want: render_prop("thorns", tangle(), 280, 340, 250); render_prop("gate", bars(), 280, 340, 250)
