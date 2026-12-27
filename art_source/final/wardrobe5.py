"""The second dozen of mutations: what grows on him, one layer each. Used by wardrobe.py: more(names) hangs them into TOOLS (piece by piece, fn(D) -> parts, holes).
Every growth has its root inside him, so there is no edge where it was "stuck on"; the body and a slim coat stand in front of it as a hole, his real hat, coat and tool are laid over it by the game
(wardrobe_order.py over). Space: T torso (x front, y his left, z up), H head (1.24 times as large), F foot."""
from gg import *
def more(W):
    U,TOOLS,holes,bare,slimcoat = W["U"],W["TOOLS"],W["holes"],W["bare"],W["slimcoat"]; GROWTHS = W["GROWTHS"] = []
    def grow(nm, fn, hide=None): TOOLS[nm] = (fn, hide or (lambda D: holes(bare(D)+slimcoat(D)))); GROWTHS.append(nm)
    def turn(D, k=1, ph=0.):
        """-1..1, once (k times) round in every move that loops; a single sway in the others"""
        return math.sin(2*math.pi*D["i"]/D["n"]*k+ph) if D["an"] in ("idle","walk","scoop","spray","dash") else math.sin(D["i"]*.55+ph)
    def above(T, P, z=.012):
        """points in T that would end up under the floor lie on it"""
        w = xf(T,P); w[:,2] = np.maximum(w[:,2],z); return xf(np.linalg.inv(T),w)
    mat("steam5","#e0dfc6","#b0b79c",var=.5,ns=3.5,hatch=.12,edge=.35,flatlit=.45)
    def cloud(k, R):
        """one of three puffs, clouds of five balls"""
        s = k%2; return gsum([ball((r*R,r*R*1.04,r*R*.95),"steam5",14,10,.06,7*k+j,.9).x((x*R,y*R*(1-2*s),z*R*(-1 if k==2 and j>2 else 1))) for j,(r,x,y,z) in enumerate(((.62,0,0,0),(.46,.10,.52,.10),(.42,-.05,-.50,.16),(.44,.02,.10,.50),(.33,.08,-.30,-.34)))])
    W["cloud"] = cloud; PUFFS = W["PUFFS"] = {}          # growth -> fn(D): [(where a puff starts, where it is gone, which way that side looks)] in the world. The puffs are one picture that the game lays
    # ------------------------------------------------------------------ Hedgehog's Grudge (back). The hide is the layer, the long quills are one picture that the game lays between two points
    mat("hide5","#8a6a50","#5f4639",var=.7,ns=12,hatch=.3); mat("spine5","#7a5b48","#4f3a33",var=.4,grad=("#ecdcb0",.045,.085),edge=.2); mat("quill5","#efe0b8","#cdb288",var=.4,ns=6,hatch=.2,rings=(4.6,.50,"#5b4038"))
    HQ = .48
    QUILLS = [(s*(.125+.035*j),y_,z_) for j,(y_,z_) in enumerate(((1.0,.02),(.93,.42),(.70,.76),(.98,-.36))) for s in (-1,1)]          # root y, direction; the order in which they come
    def quills(D):
        """[(root, tip)] of the eight in the world"""
        T = D["T"]; o = []
        for k,(y,dy,dz) in enumerate(QUILLS):
            s = -1 if y<0 else 1; b = (-.10-.02*(k//2%2),y,(.330,.385,.415,.235)[k//2]); w = .05*turn(D,1,k*1.9); d = arr((-.62-.25*max(0.,D["tail"][0])*0,s*dy,dz+w)); d /= np.linalg.norm(d); o.append(xf(T,above(T,arr([b,arr(b)+d*HQ*(1.+.06*math.sin(k*2.3))]))))
        return o
    QUILL = gsum([tube([(0,0,0),(0,0,.12),(0,0,.30),(0,0,HQ)],[.026,.037,.027,.002],"quill5",9,4,1.),lathe([(.0,-.02),(.044,-.012),(.040,.02),(.0,.05)],"hide5",9,.25,3,ink=.8)]); W["QUILL"] = QUILL; W["quills"] = quills; W["HQ"] = HQ
    def hide():
        r = np.random.RandomState(4); g = [ball((.078,.080,.062),"hide5",14,9,.12,3+s).x((-.050,s*.150,.372),(s*-18,0,0)) for s in (1,-1)]+[ball((.050,.050,.125),"hide5",12,9,.10,7+s).x((-.140,s*.150,.265)) for s in (1,-1)]
        for s in (1,-1):
            for k in range(30):
                u,v = (k%6)/5.,(k//6)/4.; z = lerp(.415,.150,v)+r.uniform(-.012,.012); x = lerp(.015,-.20-.10*(v>.45),u)+r.uniform(-.01,.01); y = s*(lerp(.150,.185,min(1,v*2))-.03*(u-.4)**2+r.uniform(-.008,.008)); d = arr((-.55-.25*u,s*(.55+.45*v),.95-1.15*v)); d /= np.linalg.norm(d); L = r.uniform(.105,.150)
                g.append(tube([(x,y,z),tuple(arr((x,y,z))+d*L*.5),tuple(arr((x,y,z))+d*L+arr((-.012,0,-.008)))],[.021,.016,.0015],"spine5",6,2,.7))
        return gsum(g)
    _h = {}
    def hedgehog(D):
        g = _h.setdefault(0,hide()); return [(g,D["T"])]
    grow("hedgehog",hedgehog); TOOLS["quills"] = (lambda D: [(QUILL,frame_z(b,t-b)) for b,t in quills(D)], lambda D: holes(bare(D)+slimcoat(D)))          # all eight modelled, only to compare
    for k in range(8): grow("quill_%d"%(k+1),lambda D,k=k: [(QUILL,frame_z(b,t-b)) for b,t in quills(D)[k:k+1]])          # as models: one layer for every quill he has
    # ------------------------------------------------------------------ Lullaby Caps (head)
    mat("stalk5","#e6d6b0","#b59a78",var=.6,ns=6,hatch=.3,spots=("#a98a62",9,.66)); mat("ncap5","#6d8f83","#455f63",var=.65,ns=5,hatch=.3,rings=(8.2,.34,"#d9c9a6"),spots=("#8a7a9a",7,.66)); mat("roll5","#e3d2ab","#b9a07c",var=.6,ns=9,hatch=.3); mat("gill5","#b08a72","#755a50",stripe=(22,.42,"#4d3838"),hatch=.2)
    def ncap(R, side):
        """a mushroom that goes to bed; origin at the top of its stalk, z up, the tip falls towards +x"""
        P = [(-.02*R,0,.0),(0,0,.40*R),(.22*R,side*.10*R,.92*R),(.80*R,side*.22*R,1.25*R),(1.38*R,side*.26*R,.95*R),(1.62*R,side*.26*R,.42*R)]
        return gsum([tube(P,[R*1.0,R*.98,R*.68,R*.36,R*.20,R*.10],"ncap5",18,5,1.), lathe([(R*.90,.10*R),(R*1.16,-.02*R),(R*1.24,-.16*R),(R*1.10,-.20*R),(R*.98,-.10*R)],"roll5",20,.05,3,2,.9),
            lathe([(0,-.05*R),(R*.35,-.10*R),(R*1.06,-.16*R),(R*1.06,-.08*R)],"gill5",20,.02,ink=.4), ball(R*.27,"roll5",10,8,.16,3).x(P[-1])])
    CAPS = [(-92,.112,.360,.48,-10.),(-148,.086,.360,.345,-26.),(-58,.074,.365,.315,14.)]          # where round his head, size, how far out, how high, which way its tip falls. All on one side: so the whole layer is either before or behind any hat
    def lullaby(D):
        H = D["H"]; out = []; j = float(np.clip(D["tail"][0],-.5,1.4))
        for k,(a,R,rr,z,tw) in enumerate(CAPS):
            r = math.radians(a); c,s = math.cos(r),math.sin(r); w = turn(D,1,-k*.9); at = lambda q,h: (-.03+q*c,q*s,h); top = at(rr+.010*w,z+.010*turn(D,1,k))
            out.append((tube([at(.13,.20),at(.20,.205),at(rr*.90,.215+.2*(z-.33)),at(rr*1.03,z-.075),tuple(top)],[.030,.027,.024,.022,.028],"stalk5",10,5,1.),H))
            out.append((_n.setdefault(k,ncap(R,(-1)**k)),H@M(tuple(top),(0,0,a+tw))@M(rot=(0,14+7*w+12*max(0,-j)-8*max(0,j),0))))
        return out
    _n = {}
    grow("lullaby",lullaby)
    # ------------------------------------------------------------------ Snapdragons (coat)
    mat("snap5","#b0596b","#7c3a55",var=.8,ns=6,hatch=.32); mat("snapp5","#dfae98","#b97a7c",var=.5,ns=7,hatch=.15); mat("palat5","#dfae4a","#b9813a",var=.6,ns=12); mat("snapin5","#4a1f33",hatch=0,edge=0); mat("fang5","#f3ead0",hatch=0,edge=.3); mat("stem5","#71854a","#4c6138",var=.5); mat("sepal5","#869a56","#5d7140",var=.6)
    def snap(o):
        """a snapdragon's head, looking along +x; o = how far it gapes, 0..1"""
        up = M((-.02,0,.004),(0,-8-32*o,0)); lo = M((-.02,0,-.004),(0,8+32*o,0))
        def lip(R0, R1, a1, curl, lobes, dep, z0):
            """a petal like a frilled collar: from the throat outwards over the angle -a1..a1"""
            def fn(U,V):
                a = (V*2-1)*a1; n = np.abs(np.sin((V*lobes)*math.pi))**.6; r = lerp(R0,R1*(1-dep*(1-n)),U); return .040+r*np.cos(a)*.90, r*np.sin(a), z0+curl*U**2.2+.010*np.sin(V*lobes*2*math.pi)*U
            return sheet(fn,"snap5",9,33,.016,1.,back="snapp5")
        def petal(s):
            """one of the two broad ones that stand up behind his eyes"""
            def fn(U,V): z = V*2-1; w = np.interp(U,[0,.2,.5,.8,1],[.030,.052,.068,.060,.020])*(1+.10*np.sin(z*9+U*5)); y = z*w; return -.030*U**1.5*1.6-.35*z*z*w, y, U*.118
            return sheet(fn,"snapp5",10,9,.014,1.,back="snap5").x((.022,s*.020,.045),(s*-40,0,s*10))
        U_ = [ball((.092,.056,.040),"snap5",16,10,.05,2).x((.040,0,.028)),*[petal(s) for s in (1,-1)],stroke([(.070,0,.067),(.095,0,.061),(.120,0,.050)],.004)]
        U_ += [tube([(.128-y*y*9,y,.016),(.136-y*y*9,y,-.010),(.128-y*y*9,y*.94,-.038)],[.0125,.009,.0012],"fang5",6,2,.7) for y in (-.040,-.0135,.0135,.040)]
        U_ += [ball(.0255,"eye",12,9,0,ink=.9).x((.066,s*.033,.066)) for s in (1,-1)]+[ball(.0125,"pupil",9,7,0,ink=0).x((.086,s*.035,.070)) for s in (1,-1)]
        L_ = [ball((.086,.054,.030),"snap5",16,10,.05,6).x((.038,0,-.026)),lip(.030,.118,1.55,-.070,3,.34,-.030),ball((.034,.034,.017),"palat5",10,7,.08,3,ink=.6).x((.078,0,-.004))]
        L_ += [tube([(.112-y*y*9,y,-.018),(.120-y*y*9,y,.006),(.114-y*y*9,y,.024)],[.011,.008,.0012],"fang5",6,2,.7) for y in (-.030,.030)]
        g = [gsum(U_).x(m=up),gsum(L_).x(m=lo),ball((.050,.044,.038),"snapin5",10,8,0,ink=0).x((.030,0,0)),lathe([(0,-.075),(.030,-.070),(.046,-.030),(.040,.0),(0,.01)],"sepal5",12,.08,2,2).x((-.010,0,0),(0,90,0))]
        return gsum(g+[leaf(.075,.020,"sepal5",.5,.3,.008,nu=7,nv=5,ink=.7).x((-.035,.030*math.cos(a),.030*math.sin(a)),(0,-20*math.sin(a),20*math.cos(a))) for a in (.6,2.5,4.7)])
    _s = {}
    def snapdragons(D, which=(0,1)):          # which of the two heads: the second one comes with the second step
        T = D["T"]; out = []; sw,fl,li = D["tail"]; an,q = D["an"],D["i"]/D["n"]
        for k,s in enumerate((-1,1)):
            if k not in which: continue
            w = turn(D,1,k*2.2); v = turn(D,1,k*2.2+1.2); b = arr((-.17*min(sw,1.2),s*.05*fl,.06*max(sw,0)+.05*li))
            P = arr([(-.05,s*.09,.03),(-.12,s*.17,-.13),(-.11,s*.31,-.20),(-.02,s*.400,-.10),(.030,s*.405,.015)] if s<0 else [(-.06,s*.09,.03),(-.14,s*.17,-.12),(-.15,s*.32,-.15),(-.10,s*.425,-.01),(-.045,s*.43,.13)])
            P = above(T,P+b*np.linspace(0,1,5)[:,None]**1.2+arr((.016*w,s*.012*v,.012*v))*np.linspace(0,1,5)[:,None]**2,.03)
            out.append((tube(P,[.024,.022,.019,.017,.020],"stem5",9,5,.9),T))
            for j,(u,L) in enumerate(((1,.12),(2,.13),(3,.09))): out.append((leaf(L,.030,"sepal5",-.25,.35,.009,nu=9,nv=5).x(tuple(P[u]),(0,-15+25*(j%2),(s*(60+70*j)))),T))
            o = dict(lie=lerp(.15,.95,ease((q-.6)/.3)),hurt=1.,shovel=.7,dash=.55).get(an,.28+.22*max(0,turn(D,1,k*2.6+.5))); o = round(o*8)/8
            out.append((_s.setdefault(o,snap(o)),T@M(tuple(P[-1]))@M(rot=(0,0,s*(28-14*w)))@M(rot=(0,-6-8*v,0),sc=1.42 if s<0 else 1.26)))
        return out
    grow("snapdragons",snapdragons); grow("snapdragons_1",lambda D: snapdragons(D,(0,))); grow("snapdragons_2",lambda D: snapdragons(D,(1,)))          # as models each head is a layer of its own
    # ------------------------------------------------------------------ Boiling Over (back)
    mat("slop5","#a3a552","#6f7f3e",var=.6,ns=6,gloss=.35,hatch=.25); mat("froth5","#d6d492","#a9ab66",var=.5,ns=8,hatch=.12); mat("lid5","#c39a55","#8c6838",var=.55,gloss=.6,spots=("#7d8a55",8,.68))
    LID = gsum([lathe([(0,-.006),(.098,-.006),(.108,.004),(.106,.018),(.086,.030),(.050,.048),(0,.054)],"lid5",24,.02,2),lathe([(0,.05),(.014,.052),(.012,.068),(.024,.078),(.022,.092),(0,.098)],"lid5",12,.02,3,ink=.8),stroke([(.09*math.cos(a),.09*math.sin(a),.026) for a in np.linspace(3.6,4.6,5)],.005)])
    r_ = np.random.RandomState(9)
    SLOP = gsum([ball((.130,.200,.062),"slop5",24,12,.12,3).x((-.275,.0,.490))]+[tube([(-.330,y,.49),(-.388,y*1.04,.45),(-.398,y*1.06,.45-L*.55),(-.394,y*1.05,.45-L)],[.056,.054,.032,.047],"slop5",11,5,.95) for y,L in ((-.125,.19),(.010,.31),(.130,.13))]
        +[tube([(-.26,s*.16,.49),(-.26,s*.232,.46),(-.255,s*.250,.39),(-.255,s*.246,.39-L)],[.050,.048,.030,.042],"slop5",11,5,.95) for s,L in ((1,.07),(-1,.15))])
    _f = {}
    def boiling(D):
        T = D["T"]; q = D["i"]/D["n"]; loops = D["an"] in ("idle","walk","scoop","spray","dash"); an = D["an"]; q = q if loops else D["i"]/18.; out = [(SLOP,T)]
        hop = abs(math.sin(2*math.pi*q*3)); tl = math.sin(2*math.pi*q*3)*11+9; out.append((LID,T@M((-.350,.005,.560+.055*hop),(tl,-24+6*math.cos(2*math.pi*q*3),0),1.42)))
        for k,(x,y,z,R) in enumerate(((-.375,-.115,.510,.055),(-.385,.10,.515,.060),(-.29,-.180,.515,.058),(-.30,.180,.505,.052),(-.200,-.13,.535,.048),(-.400,-.02,.490,.044))):          # bubbles swell and burst
            b = (q*2+k*.37)%1; out.append((_f.setdefault(k,ball(R,"froth5",11,8,.04,k,.8)),T@M((x,y,z+.02*b),sc=.55+.6*b**.6)))
        return out
    grow("boiling",boiling)
    def boil_puffs(D):          # two columns, the larger on his right, where no shovel is in the way
        T = D["T"]; y = T[:3,1]/np.linalg.norm(T[:3,1]); x = T[:3,0]*arr((1,1,0)); x = x/max(np.linalg.norm(x),1e-6)*(T[2,2]>.3); sw = min(max(D["tail"][0],0),1.3); o = []
        for s,w,h in ((-1,.36,.62),(1,.31,.40)): p = xf(T,above(T,arr([(-.30,s*.16,.55)]),.05))[0]; o.append((p,p+y*s*w+arr((0,0,h))-x*.24*sw,y*s*.5-T[:3,0]))
        return o
    PUFFS["boiling"] = boil_puffs
    # ------------------------------------------------------------------ Slow Puncture (belly)
    mat("vest5","#8a8178","#5f5a62",var=.55,ns=9,hatch=.3,stripe=(18,.10,"#5b5059")); mat("sack5","#c79a5c","#94703f",var=.6,ns=14,hatch=.2); mat("thread5","#f0e4c2",hatch=0,edge=0,flatlit=.5)
    BR = arr((.215,.285,.190)); BC = arr((.050,0,.120))
    def bel(a, h, l=0.):
        """a point of the belly: a round it (0 = front, + his left), h up -1..1"""
        c = math.sqrt(max(0,1-h*h)); return BC+arr([(BR[0]+l)*c*math.cos(a),(BR[1]+l)*c*math.sin(a),(BR[2]+l)*h])
    def belly():
        g = [ball(tuple(BR),"vest5",36,18,.012,5).x(tuple(BC)),tube([tuple(bel(.0,h,.004)) for h in np.linspace(-.86,.86,11)],[.011]*11,"vest5",7,2,.7)]
        for h in (-.58,-.20,.20,.56):          # the buttons hold, only just
            p = bel(0,h,.016); g += [ball((.015,.021,.021),"brass",10,8,0,ink=.8).x(tuple(p))]+[stroke([tuple(bel(s*.09,h+.02*q,.003)),tuple(bel(s*.24,h+.09*q,.003)),tuple(bel(s*.40,h+.13*q,.003))],.0045) for s in (1,-1) for q in (1,-1)]
        def pt(U,V): a = -.92+(V-.5)*.62+.05*(U-.5); h = -.02+(U-.5)*.66; c = np.sqrt(1-h*h); return BC[0]+(BR[0]+.008)*c*np.cos(a),BC[1]+(BR[1]+.008)*c*np.sin(a),BC[2]+(BR[2]+.008)*h
        g += [sheet(pt,"sack5",11,11,.012,1.)]; at = lambda u,v: tuple(float(x) for x in pt(np.array(float(u)),np.array(float(v)))); out = lambda p,l: tuple(BC+(arr(p)-BC)*(1+l))
        for u,v,du,dv in [(x,0.,0,1) for x in (.08,.36,.62,.90)]+[(x,1.,0,1) for x in (.14,.42,.88)]+[(0.,x,1,0) for x in (.22,.55,.84)]+[(1.,x,1,0) for x in (.12,.44,.78)]:          # badly sewn
            j = r_.uniform(-.05,.05); g.append(tube([out(at(u-du*.10+dv*j,v-dv*.11+du*j),.045),out(at(u,v),.075),out(at(u+du*.10-dv*j,v+dv*.11-du*j),.045)],.0075,"thread5",6,2,.5))
        return gsum(g+[tube([tuple(bel(a,-.90+.10*(a/1.25)**2,.004)) for a in np.linspace(-1.25,1.25,11)],[.004,.018,.024,.027,.028,.028,.028,.027,.024,.018,.004],"shirt",8,3,.8)])          # his shirt shows below
    _g5 = {}
    def puncture(D):
        T = D["T"]; an = D["an"]; loops = an in ("idle","walk","scoop","spray","dash"); q = D["i"]/(D["n"] if loops else 18.); b = 1+.035*math.sin(2*math.pi*q*(2 if an in ("walk","spray") else 1)); g = _g5.setdefault("b",belly()); out = [(g,T@M(tuple(BC),sc=(b,b,2-b))@M(tuple(-BC)))]
        return out
    grow("puncture",puncture)
    def leak_puffs(D):
        T = D["T"]; y = T[:3,1]/np.linalg.norm(T[:3,1]); p = xf(T,above(T,bel(-1.22,-.02,.0)[None],.05))[0]; return [(p,p-y*.36+arr((0,0,.12)),T[:3,0]*.45-y)]
    PUFFS["puncture"] = leak_puffs
    # ------------------------------------------------------------------ Volunteers (back)
    mat("turn5","#ddd0a8","#b9a37f",var=.5,ns=5,hatch=.25,grad=("#8a5478",.012,.050)); mat("tleaf5","#7f9850","#566b3c",var=.6); mat("soil5","#6f4d3c","#4a3430",var=.7,ns=9,hatch=.25,spots=("#a98a62",13,.70)); mat("troot5","#cdbb92","#9a8463",var=.5)
    def turnip5(R, mood, seed, arms):
        """a small turnip out of the pack, looking along +x, its root down"""
        g = [ball((R,R*1.04,R*.92),"turn5",20,13,.05,seed),tube([(0,0,-R*.75),(-.1*R,0,-R*1.4),(-.5*R,.1*R,-R*2.1)],[R*.46,R*.24,R*.10],"troot5",9,4,.9)]
        for k,(a,e,L) in enumerate(((0.,72,1.55),(125,48,1.35),(235,42,1.45),(60,30,1.0))): g.append(leaf(R*L*1.25,R*.36,"tleaf5",.35,.35,.010,[.25,.45,.9,1.,.75,.35,.04],11,5,.14,seed+k).x((0,0,R*.78),(0,-e,a+seed*40)))
        for s in (1,-1):
            c = arr((R*.90,s*R*.36,R*.10)); g.append(eyeball(c,(1,s*.35,.18),R*.27,.45 if mood else .40)); g.append(lidcap(c,(1,s*.35,.18),R*.27,s*6,.62 if mood=="sleepy" else .16,"turn5"))
        g.append(stroke([(R*math.sqrt(max(0,1-(y/R)**2-.12)),y,-R*.36-(.10*R if mood!="sleepy" else .02*R)*(1-(y/(R*.4))**2)) for y in np.linspace(-R*.40,R*.40,6)],R*.075))
        return gsum(g+[tube([(0,s*R*.85,-R*.1),(.1*R,s*R*1.35,-R*.35),(.25*R,s*R*1.45,-R*.85)],[R*.16,R*.13,R*.10],"troot5",7,3,.8) for s in arms])
    TURN = [turnip5(.115,"glad",1,(1,)),turnip5(.090,"sleepy",2,(1,-1)),turnip5(.082,"",3,(1,-1))]
    EARTH = gsum([ball((.075,.075,.045),"soil5",12,8,.16,k).x(p) for k,p in enumerate(((-.23,-.20,.300),(-.24,.21,.300),(-.33,.03,.300),(-.22,-.13,.42)))]+[tube([(-.20,-.10,.34),(-.23,-.22,.30),(-.25,-.33,.36)],[.040,.036,.030],"troot5",8,4,.9),tube([(-.20,.10,.34),(-.24,.23,.30),(-.27,.33,.35)],[.036,.030,.024],"troot5",8,4,.9)])
    def volunteers(D):
        T = D["T"]; w = turn(D,1); v = turn(D,1,1.4); two = math.sin(2*math.pi*D["i"]/D["n"]*(3 if D["an"]=="idle" else 2)); j = float(np.clip(D["tail"][0],-.4,1.3))
        l = 1-ease((T[2,2]-.15)/.75)*1. if D["an"] in ("lie","grabbed") else 0.          # lying: they lie as well, leaves outwards
        A = T@M((-.245-.03*j+.10*l,-.400,.500+.012*v),(-14-62*l+5*w,-4+6*j,-22+6*v)); B = T@M((-.270-.03*j+.12*l,.385,.475+.010*w),(16+58*l+4*v,6*j,24)); C = T@M((-.365,.015,.470+.010*v),(3*w,-10,176+8*w))
        a = arr((.0,-.115,.0)); up = [a,a+arr((0,-.070,.030)),a+arr((.0,-.105-.022*two,.115)),a+arr((.0,-.115-.062*two,.205))]; hand = up[-1]
        g = tube(up,[.022,.019,.017,.022],"troot5",8,4,.9)+gsum([tube([hand,hand+arr((0,-.030*two+f*.030,.030)),hand+arr((0,-.036*two+f*.062,.062))],[.013,.011,.004],"troot5",6,3,.8) for f in (-1,0,1)])
        return [(EARTH,T),(TURN[0],A),(g,A),(TURN[1],B),(TURN[2],C)]
    grow("volunteers",volunteers)
    # ------------------------------------------------------------------ Nightshade (head)
    mat("shade5","#574469","#342846",var=.6,ns=6,hatch=.25,edge=.2); mat("shadel5","#a591b5","#786790",var=.4,hatch=.1); mat("cone5","#e0b548","#b9842f",var=.4,hatch=.1); mat("sstem5","#5f6f45","#41503a",var=.55,spots=("#6d4a68",8,.60)); mat("berry5","#453a5e","#2a2440",var=.3,gloss=.9,edge=.1)
    def shade():
        """the flower, hanging: origin where it leaves its stalk, opens towards -z"""
        g = [lathe([(0,.012),(.024,.010),(.034,-.012),(.030,-.030)],"sepal5",12,.05,2,2,.9),lathe([(.026,-.010),(.044,-.030),(.066,-.070),(.082,-.110)],"shade5",20,.03,3,2)]
        for k in range(5):
            a = k*72+18; g += [leaf(.118,.052,"shade5",.55,.28,.012,[.75,1.,.92,.70,.42,.05],11,7,.06,k,ink=1.).x((.066*math.cos(math.radians(a)),.066*math.sin(math.radians(a)),-.098),(0,24,a)),stroke([tuple(arr((.070+u*.095,0,-.098-.030*u+.045*u*u+.012))@rotm(0,0,a).T) for u in np.linspace(.05,1,6)],.0055,2,"shadel5")]
        return gsum(g+[lathe([(0,-.06),(.020,-.075),(.030,-.120),(.022,-.170),(.006,-.200),(0,-.203)],"cone5",12,.04,4,2,.9)])
    SHADE = shade()
    def nightshade(D):
        H = D["H"]; w = turn(D,1,-.4); v = turn(D,1,.9); j = float(np.clip(D["tail"][0],-.5,1.4)); b = arr((-.05*j+.014*w,.020*v,-.012*w))
        l = 1-ease((D["T"][2,2]-.15)/.75) if D["an"] in ("lie","grabbed") else 0.          # it sinks down beside his head
        P = lerp(arr([(-.06,-.13,.22),(-.09,-.24,.225),(-.09,-.345,.31),(-.05,-.385,.44),(.06,-.360,.565),(.21,-.275,.605),(.330,-.190,.540),(.365,-.165,.435)]),arr([(-.06,-.13,.22),(-.09,-.25,.23),(-.07,-.35,.27),(-.01,-.41,.33),(.07,-.44,.35),(.15,-.445,.31),(.20,-.43,.24),(.21,-.415,.18)]),l); k = np.linspace(0,1,8)[:,None]; P = above(H,P+b*k**1.5*(2.2-1.4*l),.05); tip = P[-1]
        out = [(tube(P,[.028,.027,.025,.022,.020,.018,.016,.015],"sstem5",10,5,1.),H)]
        for u,L,rz,ry in ((2,.135,-150,-5),(3,.12,-60,-30),(4,.13,-120,-25),(5,.095,20,-50)): out.append((leaf(L,.042,"sepal5" if u%2 else "tleaf5",-.35,.30,.010,[.12,.6,1.,.85,.5,.04],11,7,.10,u).x(tuple(P[u]),(0,ry+6*w,rz)),H))
        for u,q in ((2.45,0),(2.75,1)):          # its berries
            p = P[2]+(P[3]-P[2])*(u-2); e = p+arr((-.035+.05*q,-.062,-.040)); out += [(tube([p,(p+e)/2+arr((0,-.01,.02)),e],.009,"sstem5",6,3,.7),H),(ball(.030,"berry5",13,10,.02,q).x(tuple(e+arr((0,0,-.028)))),H)]
        return out+[(SHADE,H@M(tuple(tip+arr((0,0,-.004))),(5*v,-78+8*w+12*j,-8),.98))]
    grow("nightshade",nightshade)
    # ------------------------------------------------------------------ Unmade Bed (feet)
    mat("petal5","#f0ead2","#cfc4a6",var=.35,ns=8,hatch=.1,edge=.3); mat("yolk5","#dda63c","#b0782e",var=.5,ns=12); mat("earth5","#86604a","#553b34",var=.75,ns=8,hatch=.3,spots=("#c2a075",12,.69)); mat("grass5","#8aa055","#5d7240",var=.55)
    def daisy(R, seed):
        g = [leaf(R,R*.27,"petal5",-.10,.2,.010,[.35,.8,1.,.95,.45],7,5,.05,seed*7+k,ink=.8).x((0,0,.0),(0,-9+5*(k%3),k*360/9+seed*13)) for k in range(9)]; return gsum(g+[ball((R*.36,R*.36,R*.24),"yolk5",12,8,.08,seed,.8).x((0,0,.012))])
    DAISY = [daisy(R,k) for k,R in enumerate((.074,.062,.068,.056))]; W["DAISY"] = DAISY
    def mound(s):
        r = np.random.RandomState(20+s); g = [ball((.158,.128,.070),"earth5",24,12,.13,30+s).x((.020,s*.012,.032)),ball((.085,.092,.055),"earth5",16,9,.14,40+s).x((-.020,s*.02,.090))]
        for k in range(9): a = r.uniform(0,6.28); R = r.uniform(.022,.040); g.append(ball((R,R*1.1,R*.8),"earth5",9,7,.18,50+k,.9).x((.02+.165*math.cos(a),s*.012+.138*math.sin(a),.022+r.uniform(0,.03))))
        for k in range(11): a = k*.571+s; g.append(leaf(r.uniform(.07,.12),.013,"grass5",-.25,.2,.007,[.8,1.,.8,.5,.05],7,3,ink=.6).x((.02+.115*math.cos(a),s*.012+.10*math.sin(a),.065),(0,-55-r.uniform(-15,20),math.degrees(a)+r.uniform(-30,30))))
        return gsum(g)
    MOUND = {s:mound(s) for s in (1,-1)}
    STALK = [(1.62,.215,.215,0),(-2.2,.130,.180,1),(.55,.110,.165,2),(2.35,.30,.215,3)]          # round the ankle, how high, how far out
    def bed(D):
        out = []; w = turn(D,1); feet = [m for g,m in D["body"] if g is U.BOOT]
        for s,F in zip((1,-1),feet):
            out.append((MOUND[s],F))
            for a,h,rr,k in STALK:
                a = s*a; c,n = math.cos(a),math.sin(a); d = .030*turn(D,1,k*1.7+s); b = arr((.02+.085*c,s*.012+.080*n,.06)); e = arr((.02+rr*c+d,s*.012+rr*n,.06+h)); out += [(tube([b,b+arr((.15*(e[0]-b[0]),.15*(e[1]-b[1]),h*.55)),e],[.011,.010,.009],"grass5",7,4,.8),F),(DAISY[(k+(s<0))%4],F@M(tuple(e))@M(rot=(-n*30,c*30+8*w,0)))]
            if D["an"]=="lie" and D["T"][2,2]<.6:          # lying he shows us his soles: things grow there as well, or two bare lumps would look like something else
                for k,(x,y,q) in enumerate(((.07,.02,1.30),(-.07,-.03,1.05)) if s>0 else ((-.01,.03,1.45),)): out.append((DAISY[k+(s<0)*2],F@M((x,s*y,-.052),(180,0,40*k),q)))
                for k in range(5): out.append((BLADE,F@M((.02+.13*math.cos(k*1.3+s),s*.012+.10*math.sin(k*1.3+s),-.02),(180,50,math.degrees(k*1.3+s)))))
        return out
    BLADE = leaf(.10,.016,"grass5",-.25,.2,.007,[.8,1.,.8,.5,.05],7,3,ink=.6)
    grow("unmade_bed",bed)
    # ------------------------------------------------------------------ Good Arm (shovel hand)
    mat("badg5","#6b5750","#3d3136",var=.6,ns=10,hatch=.35); mat("badgm5","#836e62","#54454a",var=.5,ns=12,hatch=.25); mat("badgl5","#d2c5a8","#94866f",var=.5,ns=12,hatch=.35); mat("nail5","#efe3bd","#b79f76",var=.35,ns=8,hatch=.1); mat("torn5","#5c3f58","#3a2a40",var=.5,ns=7,hatch=.3)
    def paw(o):
        """badger's paw round a handle (grip axis local Z, back of the paw +y): four short claws come round the front and all bend the same way"""
        g = [ball((.076,.066,.088),"badg5",16,11,.08,3).x((-.022,.010,0)),tube([(-.012,-.044,-.040),(.024,-.062,-.046),(.050,-.052,-.052)],[.026,.025,.018],"badg5",8,4,.8)]
        for z in (-.066,-.022,.022,.066):
            g += [tube([(-.010,.050,z),(.040+.020*o,.056,z),(.074+.034*o,.030+.014*o,z*1.02)],[.027,.0265,.0235],"badg5",9,4,.9),tube([(.070+.030*o,.032+.014*o,z),(.088+.060*o,-.004+.010*o,z+.003),(.080+.085*o,-.042+.016*o,z+.014),(.052+.095*o,-.066+.016*o,z+.032)],[.0165,.0165,.012,.002],"nail5",9,4,1.)]
        return gsum(g+[tube([(-.085,.036,-.030),(-.035,.074,-.030),(.030,.084,-.022)],[.024,.022,.005],"badgl5",9,4,.6,flat=.7)])
    PAW = [paw(0.),paw(1.)]; GRIP = .34; nrm_ = lambda v: v/max(float(np.linalg.norm(v)),1e-9)
    def good_arm(D):
        g0,m = D["sleeve"][0]; P = [arr(p) for p in g0.pts]; P = [lerp(P[0],P[1],.45)]+P[1:]; q = spline(arr(P),6); n = len(q); w = np.linspace(0,1,n); rad = np.interp(w,[0,.25,.5,.75,1],[.080,.096,.122,.132,.108]); out = [(tube(P,[.080,.096,.122,.132,.108],"badg5",18,5,1.,wobble=.06,seed=4),m)]
        h,hm = next((g,hm) for g,hm in D["body"] if g is U.FIST or g is U.HAND); hm = hm@M(sc=(1.5,-1.5 if np.linalg.det(hm[:3,:3])>0 else 1.5,1.5))@M(rot=(0,0,-32)); 
        if D["an"]=="lie":          # his hat lies on his face, and he holds it from outside: the paw is larger than his hand and would be inside it
            c = D["hat"][:3,3]; ax = nrm_(D["hat"][:3,2]); v = hm[:3,3]-c; v = v-ax*(v@ax); hm = hm.copy(); hm[:3,3] += nrm_(v)*max(0.,GRIP-float(np.linalg.norm(v)))*ease((.75-D["T"][2,2])/.6)
        mi = np.linalg.inv(m[:3,:3]); bk = mi@hm[:3,1]-.9*(mi@hm[:3,2])          # a left hand: its back is on the outside, the claws point to him
        t = np.gradient(q,axis=0); t /= np.linalg.norm(t,axis=1)[:,None]; r = np.random.RandomState(3); g = []
        def tuft(i, o, L, R, mt): b = q[i]+o*(rad[i]-.45*R); g.append(tube([b-t[i]*.03,b+t[i]*L*.5+o*.010,b+t[i]*L+o*.020],[R,R*.85,.003],mt,7,3,.8))
        for k in range(70):          # shaggy: every tuft lies towards his hand
            i = 6+int(k/70*(n-8)); x = np.cross(t[i],bk); x /= np.linalg.norm(x); y = np.cross(x,t[i]); a = k*2.399; c = math.cos(a)
            if c<.85: tuft(i,x*math.sin(a)+y*c,r.uniform(.06,.09),.017,"badgm5" if k%3==0 else "badg5")
        for k in range(12):          # the pale stripe, from the sleeve to the back of the paw
            i = 6+int(k/12*(n-7)); x = np.cross(t[i],bk); x /= np.linalg.norm(x); o = np.cross(x,t[i]); tuft(i,o+x*.16*(k%2-.5),.12,.027,"badgl5")
        z_ = arr((.10,.75,.15,1.,.05,.60,.0,.90,.20,.55,.10)); vz = np.linspace(0,1,11)          # his sleeve ends above the elbow in five torn points
        def fn(U,V):
            s = U*(.20+.20*np.interp(V%1.,vz,z_)); c = np.stack([np.interp(s,w,q[:,k]) for k in range(3)],-1); tt = np.stack([np.interp(s,w,t[:,k]) for k in range(3)],-1); x = np.cross(tt,(1.,0,0)); x /= np.linalg.norm(x,axis=-1,keepdims=True); y = np.cross(tt,x); a = -2*np.pi*V; p = c+(x*np.cos(a)[...,None]+y*np.sin(a)[...,None])*(np.interp(s,w,rad)+.012+.030*U**3)[...,None]; return tuple(p[...,k] for k in range(3))
        out += [(gsum(g),m),(sheet(fn,"torn5",10,41,.016,1.),m)]; return out+[(PAW[h is U.HAND],hm)]
    grow("good_arm",good_arm,lambda D: holes(bare(D)+slimcoat(D)+[(U.SHOVEL,D["shovel"])]))          # the shovel is cut out too: the paw is laid over the tool and still holds it
    # ------------------------------------------------------------------ Undertow (coat)
    mat("tow5","#6b6f8c","#454664",var=.6,ns=6,hatch=.35,gloss=.12); mat("towin5","#8d6a80","#5f455c",var=.5); mat("wclaw5","#e9dcb8","#b59d78",var=.45,ns=8,hatch=.15)
    def undertow(D):
        T = D["T"]; out = []; sw,fl,li = D["tail"]; an = D["an"]; pull = float(np.clip(sw,0,1.4))
        for k,s in enumerate((1,-1)):
            w = turn(D,1,k*2.6); v = turn(D,1,k*2.6+1.3)
            P = arr([(-.055,s*.085,.035),(-.130,s*.135,-.120),(-.195,s*.215,-.300),(-.235,s*.340,-.430),(-.225,s*.470,-.455)]); u = np.linspace(0,1,5)[:,None]; P = P+arr((-.28*pull,-s*.10*pull,.05*li))*u**1.5+arr((.022*w,s*.016*v,0))*u**2
            z = .035+(.12*ease((.75-T[2,2])/.6) if s>0 and an=="lie" else 0.)          # lying: the left one lies on his shovel, not in it
            q = spline(above(T,P,z),5); t = np.gradient(q,axis=0); t /= np.linalg.norm(t,axis=1)[:,None]; Wm = T[:3,:3]; upl = np.linalg.inv(Wm)@arr((0,0,1.)); upl /= np.linalg.norm(upl); n = len(q); side_ = np.stack([np.cross(t[i],lerp(arr((-1.,s*.25,.0)),upl,ease(i/(n-1)*1.5))) for i in range(n)]); side_ /= np.maximum(np.linalg.norm(side_,axis=1),1e-6)[:,None]; nn = np.cross(side_,t); r = np.random.RandomState(60+k); rag = r.uniform(-.018,.018,(2,n)); idx = np.linspace(0,1,n)
            def fn(U,V,q=q,side_=side_,nn=nn,rag=rag):
                wd = np.interp(U,[0,.25,.6,.85,1],[.085,.095,.078,.052,.046]); z = V*2-1; ra = np.where(z<0,np.interp(U,idx,rag[0]),np.interp(U,idx,rag[1]))*np.abs(z); return tuple(np.interp(U,idx,q[:,c])+np.interp(U,idx,side_[:,c])*z*(wd+ra)+np.interp(U,idx,nn[:,c])*(.018*np.cos(z*1.5)+.006*np.sin(U*22+z*2)) for c in range(3))
            out.append((sheet(fn,"tow5",24,9,.022,1.,back="towin5"),T))
            e,d,sd = q[-1],t[-1],side_[-1]; up_ = upl; h = [ball((.062,.066,.040),"tow5",13,9,.08,5+k).x(m=np.vstack([np.column_stack([d,sd,np.cross(d,sd),e+d*.015]),[0,0,0,1]]))]
            for j,(a,L) in enumerate(((-.75,.15),(-.25,.19),(.25,.19),(.75,.15))):          # they feel their way over the floor
                f = .5+.5*turn(D,1 if an!="idle" else 2,j*1.1+k); dj = d*math.cos(a)+sd*math.sin(a); b = e+dj*.045; h += [tube([b,b+dj*L*.35+up_*(.045+.020*f),b+dj*L*.62+up_*(.040+.020*f)],[.026,.023,.021],"tow5",8,4,.9),tube([b+dj*L*.52+up_*(.044+.020*f),b+dj*L*.85+up_*(.022+.014*f),b+dj*L*1.02-up_*.026],[.0215,.017,.002],"wclaw5",8,4,.95)]
            out.append((gsum(h),T))
        return out
    grow("undertow",undertow)
