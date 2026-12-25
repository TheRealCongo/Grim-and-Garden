"""The tool shed: rake, scythe and trowel in his hand, Old Wheezer on his back. Used by wardrobe.py: more(names) hangs them into TOOLS (piece by piece, fn(D) -> parts, holes).
A tool is modelled along z like the shovel; its working side (tines, blade) looks along +y. side() turns that side to where the move needs it.
Wheezer hides the spray tank that is painted on the body: every part of it is larger than the part of the tank it stands on. tools_check.py looks for what still shows."""
from gg import *
def more(W):
    U,TOOLS,holes,bare,slimcoat = W["U"],W["TOOLS"],W["holes"],W["bare"],W["slimcoat"]
    mat("ash","#a98055","#74513a",ns=9,var=.6); mat("redp","#b0564a","#7c3a3a",var=.7,spots=("#8d6a4e",9,.63)); mat("iron4","#8f9aa0","#5d6672",var=.6,gloss=.35,spots=("#9a6a48",8,.66))
    mat("plumw","#6b4a68","#452f4c",ns=9,var=.6); mat("steel4","#cfd6cd","#93a0a2",var=.45,gloss=.6,spots=("#a07a58",9,.70)); mat("edge4","#f2efdc",hatch=0,edge=0,flatlit=.4)
    mat("rust4","#b8643a","#7d4030",var=.8,ns=8,spots=("#a3a49a",10,.66)); mat("rustedge","#f0cf98",hatch=0,edge=0,flatlit=.4); mat("tealh","#4f8c86","#345f62",var=.5); mat("cord4","#c9a878","#94744e",rings=(60,.4,"#6d5238"))
    mat("cofw","#7b5478","#513654",ns=9,var=.55); mat("cofd","#4e3450",hatch=.2); mat("leath","#c0713c","#874a30",var=.6,gloss=.15); mat("brass4","#d2a850","#967238",var=.5,gloss=.7,spots=("#7d8a55",8,.70)); mat("horn4","#cf8f55","#94573c",var=.55,gloss=.6,spots=("#6f8f70",8,.69)); mat("hornin","#6a3a5c","#452440",var=.4,hatch=.15); mat("patch4","#8d9a5f","#66724a")
    # ------------------------------------------------------------------ in the hand
    def rake():
        g = [tube([(0,0,-.10),(.006,.004,.25),(-.007,-.004,.62),(.004,0,.95),(0,0,1.24)],[.019,.017,.0165,.017,.019],"ash",9,5,.9,wobble=.12,seed=4), lathe([(.020,0),(.026,.004),(.026,.075),(.021,.082)],"iron4",12,.03,ink=.8).x((0,0,1.15)), lathe([(.020,0),(.024,.004),(.024,.09),(.020,.094)],"cord4",12,.03,ink=.8).x((0,0,.02))]
        g += [tube([(0,0,1.10),(s*.075,0,1.185),(s*.150,0,1.265)],[.0095,.0095,.0095],"iron4",7,4,.8) for s in (1,-1)]
        g += [box((.500,.046,.052),"redp",.012,.004,3).x((0,0,1.275),(0,2,0))]
        for k in range(9):          # one of them has been stepped on before
            x = (k-4)*.056; b = .022*math.sin(k*2.3); L = .150 if k!=6 else .105
            g.append(tube([(x,.012,1.277),(x+b*.2,.075,1.283),(x+b*.6+(.03 if k==6 else 0),L,1.262)],[.0125,.0115,.004],"iron4",7,3,.8))
        return gsum(g)
    def scythe():
        g = [tube([(0,0,-.12),(.0,.018,.10),(.0,-.012,.42),(.0,.012,.78),(0,0,1.13)],[.019,.018,.0175,.019,.021],"plumw",9,5,.9,wobble=.12,seed=6)]
        for z,s in ((.20,1),): g.append(tube([(0,0,z),(0,-.045,z+.012),(0,-.085,z+.045)],[.013,.013,.016],"plumw",8,3,.8))
        g += [lathe([(.022,0),(.029,.004),(.029,.05),(.022,.054)],"brass4",12,.03,ink=.8).x((0,0,z)) for z in (1.02,1.09)]
        def cut(U,V):          # a long curve that comes back towards him
            a = U*1.42; y = -.03+.66*np.sin(a)/math.sin(1.42); z = 1.135-.36*(1-np.cos(a))*1.05+.055*np.sin(a*2.); w = np.interp(U,[0,.06,.18,.45,.75,1],[.030,.052,.066,.058,.036,.002]); ty,tz = np.cos(a),-np.sin(a)*.62; l = np.hypot(ty,tz); q = V*2-1
            return .010*np.cos(q*1.5), y+q*w*(tz/l), z-q*w*(ty/l)
        s = sheet(cut,"steel4",22,7,.018,1.)
        line = lambda v,l,us: [tuple(float(k)+o for k,o in zip(cut(np.array(float(u)),np.array(v)),(l,0,0))) for u in us]
        g += [s]+[tube(line(.03,0,np.linspace(.03,.95,12)),[.013]*11+[.004],"iron4",7,2,.6)]+[stroke(line(.90,l,np.linspace(.08,.94,11)),.0075,2,"edge4") for l in (.012,-.012)]
        return gsum(g+[tube([(0,-.035,1.10),(0,.03,1.128),(0,.09,1.150)],[.012,.017,.012],"iron4",8,3,.8)])
    def trowel():          # origin = the middle of his fist
        def bl(U,V): s = V*2-1; w = np.interp(U,[0,.08,.25,.55,.8,1],[.036,.080,.092,.077,.045,.004]); return s*w, -.030*(1-s*s)*np.sin(U*2.6), .115+U*.225
        return gsum([lathe([(.016,-.085),(.026,-.080),(.028,-.055),(.020,-.02),(.024,.03),(.020,.062),(.012,.066)],"tealh",12,.03,1,2,.9), lathe([(.021,0),(.025,.003),(.025,.022),(.018,.026)],"brass4",12,0,ink=.7).x((0,0,.050)), tube([(0,0,.07),(0,.020,.098),(0,-.012,.128),(0,-.020,.18)],[.012,.012,.013,.006],"rust4",8,4,.9), sheet(bl,"rust4",13,9,.014,1.)]
            +[stroke([tuple(float(c)+o for c,o in zip(bl(np.array(float(u)),np.array(v)),(0,l,0))) for u in np.linspace(.12,.93,8)],.0075,2,"rustedge") for v in (.09,.91) for l in (.010,-.010)])
    FORWARD = dict(rake=.60,scythe=0.); UP = dict(rake=.36,scythe=0.); LEAN = dict(rake=.56,scythe=.15); W["RAKE"] = rake; LONG = dict(rake=.17,scythe=.06,trowel=0.)
    CARRY = dict(rake=(.10,1.,0.),scythe=(-.86,.52,-.02),trowel=(-1.,.15,0.))
    def grip(D):
        """where along the shaft his left hand is"""
        if D["an"] in ("lie","grabbed"): return .50
        c = next(m for g,m in D["body"] if g is U.FIST or g is U.HAND)[:3,3]; S = D["shovel"]; return float((c-S[:3,3])@S[:3,2])
    def side(nm, D):
        """the shovel's matrix, turned about its shaft (and slid along it) for this tool"""
        S = D["shovel"]; d = S[:3,2]/np.linalg.norm(S[:3,2]); down = D["an"] in ("lie","grabbed"); h = ease((math.hypot(d[0],d[1])-.35)/.40) if d[2]>-.1 else 1.
        flat_ = dict(rake=arr((0,0,1. if down else -1.)),scythe=np.cross((0,0,1.),d),trowel=arr((0,0,1.)))[nm]; b = lerp(arr((.80,.60,0.) if nm=="scythe" and D["an"]=="scoop" else CARRY[nm]),flat_,h); p = S[:3,3].copy()
        if nm=="trowel":
            c = p+d*grip(D); q = d+(1-h)*arr((.30,.52,0.)); d = q/np.linalg.norm(q); p = c
        elif h<1 and D["an"]!="lie":          # clear of the brim of any hat: leans out and forward, turned about his hand. When he is grabbed it falls from there
            k = (1-h)*(1-ease((D["i"]-2)/4) if down else 1.); f = 0. if D["an"]=="scoop" else FORWARD[nm]
            c = p+d*grip(D); d = d+k*arr((f-(.5*d[0] if f else 0.),LEAN[nm],0.)); d /= np.linalg.norm(d); p = c-d*(grip(D)-k*UP[nm])
        elif D["an"]=="scoop": p = p-d*LONG[nm]          # no deeper into the ground than the shovel
        return frame_z(p,d,np.cross(b,d))          # x = y x z
    _g = {}
    def hand(nm, fn):
        def f(D):
            if nm not in _g: _g[nm] = fn().x(sc=1.22) if nm=="trowel" else fn()
            return [(_g[nm],side(nm,D))]
        return f
    for nm,fn in (("rake",rake),("scythe",scythe),("trowel",trowel)): TOOLS[nm] = (hand(nm,fn), lambda D: holes(bare(D)+slimcoat(D)))
    # ------------------------------------------------------------------ on the back (torso space, his back is -x)
    HEX = [(.150,.0),(.200,.004),(.270,.365),(.175,.590),(.150,.600)]; HEX = [(y,z) for y,z in HEX]+[(-y,z) for y,z in HEX[::-1]]; MID = arr((0,.295))
    def outline(n=56):
        P = arr(HEX+HEX[:1]); L = np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); t = np.linspace(0,L[-1],n,endpoint=False); return np.stack([np.interp(t,L,P[:,i]) for i in (0,1)],-1)
    OUT = outline()
    def loft(rings, mt, wobble=.006, seed=0, ink=1., caps=True):
        """a coffin outline swept along x: rings of (x, size), from his back outwards"""
        n = len(OUT); v = np.vstack([np.column_stack([np.full(n,x),MID[0]+(OUT[:,0]-MID[0])*k,MID[1]+(OUT[:,1]-MID[1])*k]) for x,k in rings]); f = grid_faces(len(rings),n,True); j = len(v)
        if caps:
            v = np.vstack([v,[(rings[0][0],*MID),(rings[-1][0],*MID)]]); q = np.arange(n); f = np.vstack([f,np.column_stack([np.full(n,j),(q+1)%n,q]),np.column_stack([np.full(n,j+1),j-n+q,j-n+(q+1)%n])])
        g = Geo(v,f,mt,None,ink); a,b,c = (g.v[g.f[:,i]] for i in range(3))
        if (np.cross(b-a,c-a)*(a+b+c-3*arr((np.mean([r[0] for r in rings]),*MID)))).sum()<0: g.f = g.f[:, ::-1]
        g.v = g.v+np.stack([wob(g.v,seed+i,5) for i in range(3)],-1)*wobble; return g
    def hoop(x, k, r, mt): return tube([(x,MID[0]+(y-MID[0])*k,MID[1]+(z-MID[1])*k) for y,z in OUT[::2]],r,mt,7,1,.7,closed=True)
    CASE = gsum([loft([(-.150,.94),(-.158,1.),(-.232,1.),(-.240,.96)],"cofw",.004,1),hoop(-.236,1.005,.012,"brass4")])
    _b = {}
    def bellows(o):
        """o: 0 breathed out .. 1 full"""
        o = round(min(max(o,0.),1.)*8)/8
        if o in _b: return _b[o]
        x1 = -.385-.120*o; N = 2; x0 = -.238; r = []; g = []
        for k in range(2*N+1):
            x = lerp(x0,x1,k/(2*N)); r.append((x,(.90 if k%2==0 else 1.0)+.03*o))
            if k%2: g.append(hoop(x,1.004+.03*o,.0085,"brass4"))
        g += [loft(r,"leath",.004,2,.9)]; X = x1
        g += [loft([(X+.004,.97),(X-.004,1.03),(X-.030,1.03),(X-.040,.97)],"cofw",.004,3)]          # the lid
        xo = X-.046; at = lambda y,z: (xo,y,z)
        g += [stroke([at(y+.004*math.sin(z*30),z) for z in np.linspace(.045,.555,9)],.0045) for y in (-.075,.080)]          # planks
        g += [tube([at(.148,.030),at(.172,.030),at(.242,.365),at(.158,.565),at(-.158,.565),at(-.242,.365),at(-.172,.030)],.0065,"brass4",6,1,.5,closed=True)]
        g += [box((.012,.150,.078),"brass4",.005,ink=.8).x(at(0,.405),(3,0,0)), stroke([(xo-.010,y,.405+.012*math.sin(y*90)) for y in np.linspace(-.048,.048,7)],.0045)]+[ball(.0125,"brass4",8,6,0,ink=.6).x(at(y,z)) for y,z in ((.205,.32),(-.205,.32),(.140,.075),(-.140,.075))]
        g += [ball((.012,.016,.022),"cofd",10,7,0,ink=.7).x(at(.0,.235)), tube([(xo-.004,-.012,.222),(xo-.004,0,.175),(xo-.004,.012,.222)],.008,"cofd",6,1,.5)]          # a keyhole: somebody wanted to be sure
        _b[o] = gsum(g); return _b[o]
    def horn(big=1.):
        """along z; the neck takes the place of the nozzle"""
        lobe = lambda a: np.abs(np.cos(a*4))
        def bell(U,V): a = V*6.2832; r = np.interp(U,[0,.2,.45,.7,.88,1],[.034,.042,.066,.108,.150,.172])*(1+.075*U**3*(lobe(a)-.5)); return r*np.cos(a),r*np.sin(a),.13+.300*U**.85-.020*U**4*(1-lobe(a))
        def lip(U,V): a = V*6.2832; r = .172*(1+.075*(lobe(a)-.5)); return r*np.cos(a),r*np.sin(a),.430-.020*(1-lobe(a))+.0*U
        s = sheet(bell,"horn4",13,49,.012,1.,back="hornin"); q = arr([[float(c) for c in lip(np.array(0.),np.array(v))] for v in np.linspace(0,1,40,endpoint=False)])
        c = Geo(s.v,s.f[:, ::-1],s.m,s.st,s.ink,s.tc) if False else s
        g = [c,tube(list(map(tuple,q)),.0105,"brass4",7,1,.8,closed=True),lathe([(.0,-.035),(.040,-.030),(.044,.0),(.036,.02),(.036,.13),(.044,.140),(.044,.158),(.038,.165)],"brass4",14,.02,ink=.9)]
        g += [stroke([tuple(float(k)*1.03 if i<2 else float(k) for i,k in enumerate(bell(np.array(u),np.array((j+.25)/8)))) for u in np.linspace(.35,.97,6)],.0042) for j in range(8)]
        return gsum(g)
    HORN = horn(); GRIP = box((.036,.036,.108),"cofw",.010,ink=.8).x((-.036,0,.052),(0,25,0)); HAND_HORN = gsum([HORN,GRIP])
    LOOP = gsum([tube([(-.235,.085,.49),(-.24,.10,.60),(-.17,.20,.60),(-.10,.26,.46),(-.13,.25,.26),(-.20,.17,.14)],.034,"leath",10,5,.9)]+[lathe([(.034,-.012),(.043,-.009),(.043,.009),(.034,.012)],"brass4",14,0,ink=.8).x(m=frame_z(p,d)) for p,d in (((-.236,.088,.545),(-.02,.05,1)),((-.105,.255,.46),(.0,.1,-1)),((-.150,.232,.215),(-.4,-.45,-.8)))])
    REST_H = gsum([lathe([(.048,-.03),(.052,.0),(.044,.04),(.038,.05)],"brass4",14,0,ink=.8),HORN.x((0,0,.045),(0,0,10))])
    def breath(D):
        an,i,n = D["an"],D["i"],D["n"]; w = 2*math.pi*i/n
        return dict(idle=.45-.45*math.cos(w-.35*math.sin(w)-1.2),walk=.5+.35*math.sin(2*w),dash=.25+.25*math.sin(w),scoop=.5+.4*math.sin(w),spray=.5+.5*math.sin(2*w),shovel=lerp(.75,.1,ease(i/n/.6)) if i<n*.6 else lerp(.1,.45,(i/n-.6)/.4),hurt=(.0,.5,.1,.4)[i%4],lie=lerp(.45,.9,ease(i/n/.3)) if i<n*.4 else lerp(.9,.0,ease((i/n-.4)/.25)),grabbed=.4+.4*math.sin(i*1.1))[an]
    def wheezer(D):
        T = D["T"]; out = [(CASE,T),(bellows(breath(D)),T),(LOOP,T)]; noz = [m for g,m in D["body"] if g is U.nozzle]
        if noz:
            out += [(HAND_HORN,noz[0]@M(rot=(0,-20,0)))]+[(tube(g.pts,.031,"leath",10,6,.9),m) for g,m in D["body"] if getattr(g,"pts",None) is not None and "hose" in g.m]
        else: out.append((REST_H,T@frame_z((-.235,-.155,.50),(-.42,-.62,.66))))
        return out
    tank = lambda D: [(g,m) for g,m in bare(D) if g is not U.pack and g is not U.nozzle and "hose" not in g.m]
    TOOLS["wheezer"] = (wheezer, lambda D: holes(tank(D)+slimcoat(D)))
    TOOLS["tank_alone"] = (lambda D: [(g,m) for g,m in bare(D) if g is U.pack or g is U.nozzle or "hose" in g.m], lambda D: holes(tank(D)+slimcoat(D)))          # only for tools_check.py
