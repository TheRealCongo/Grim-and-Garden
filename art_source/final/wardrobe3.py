"""Four coats out of the missing pictures: gardener_smock, groom_tails, cook_apron, old_livery. Used by wardrobe.py: more(names) hangs them into COATS."""
from gg import *
def more(W):
    COATS = W["COATS"]; onT,EL,TP,patchT = W["onT"],W["EL"],W["TP"],W["patchT"]; tor,arms,cuffs,skirt,cells,strapped = (W[k] for k in ("tor","arms","cuffs","skirt","cells","strapped")); lap,collar = W["lapel"],W["collar"]
    own_c = lambda m,s=0,k=1.: lathe([(.040*k,0),(.058*k,.002),(.064*k,.02),(.058*k,.052),(.046*k,.056)],m,14,.03,s,ink=.9)
    def re(g,a,b): return Geo(g.v,g.f,[b if m==a else m for m in g.m],g.st,g.ink,g.tc)
    def pt(g,u,v): return arr([float(q) for q in g.fn(np.array(float(u)),np.array(float(v)))])
    def on(g,u,v,s,l=.012):
        """matrix on a skirt: X out of the cloth, Z up along it"""
        P = [pt(g,u+a,v+b) for a,b in ((0,0),(.05,0),(0,.05))]; e1,e2 = P[1]-P[0],P[2]-P[0]; n = np.cross(e1,e2)*s; n /= np.linalg.norm(n); z = -e1/np.linalg.norm(e1); m = np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3] = n,np.cross(z,n),z,P[0]+n*l; return m
    def edge(g,us,vs,r,mt,out=1.05): return tube([pt(g,u,v)*arr((out,out,1.)) for u,v in zip(us,vs)],r,mt,6,2,.7)
    mat("stit3","#f0e6c8",hatch=0,edge=0,flatlit=.4)
    def cross(p,w=.022): return [tube([arr(p)+arr((.004,-w,-w)),arr(p)+arr((.004,w,w))],.006,"stit3",5,1,0.),tube([arr(p)+arr((.004,-w,w)),arr(p)+arr((.004,w,-w))],.006,"stit3",5,1,0.)]
    # ------------------------------------------------------------ the first gardener's smock: unbleached linen to the knees, honeycomb stitching, a green neckerchief, a hem that has seen the beds
    mat("smo","#d3c39a","#ab9870",var=.5,ns=5,hatch=.25); mat("smod","#7a6246","#57442f",var=.6,ns=6); mat("smoin","#766a50"); mat("smop","#a98a5a","#806640",var=.5); mat("neck","#5f7f45","#425c33",var=.5,ns=6); mat("rope","#8f6c40","#664a2c",rings=(70,.4,"#523a24")); mat("sprt","#7f9a48","#56703a",var=.4); mat("clayp","#a85f42","#7c4432",var=.4)
    B = [(r*1.09+.004,z) for r,z in TP]
    def honey(l=.030):
        g = []
        for z0,sg in ((.345,1),(.300,-1),(.255,1),(.210,-1)): g.append(tube([onT(a,z0+sg*(.022 if k%2 else -.022),l) for k,a in enumerate(np.linspace(-.72,.72,13))],.0062,"stit3",5,1,.35))
        return g
    def wing(s):
        def fn(U,V): a = lerp(.16,1.75,V); r = .085+.095*U*(1-.25*V); return r*EL[0]*np.cos(a)*1.1,s*r*EL[1]*np.sin(a)*1.08,.432-.075*U-.035*U*U
        return sheet(fn,"smo",7,11,.016,.9)
    SM = gsum([lathe(B,"smo",30,.02,8,sm=2,ell=EL)]+honey()+[wing(1),wing(-1)]+strapped(.034)+[tube([onT(a,.040+.006*math.sin(a*3),.022) for a in np.linspace(0,2*math.pi,18,endpoint=False)],.0125,"rope",7,2,.8,closed=True),
        tube([onT(.10,.040,.034),onT(.20,-.02,.050),onT(.16,-.10,.060)],[.010,.010,.012],"rope",6,3,.8),tube([onT(.06,.040,.034),onT(-.06,-.01,.050),onT(-.02,-.06,.056)],[.010,.010,.012],"rope",6,3,.8),ball(.018,"rope",8,6,.05,ink=.8).x(onT(.08,.040,.034))]
        +[tube([(.100*math.cos(a)*(1.06 if abs(a)<.8 else 1.),.112*math.sin(a),.448-.030*math.cos(a)) for a in np.linspace(0,2*math.pi,16,endpoint=False)],.024,"neck",8,2,.9,closed=True),ball((.026,.030,.026),"neck",10,8,.05,ink=.9).x((.130,.01,.410)),
        leaf(.115,.034,"neck",.1,.3,.012,[.4,.8,1.,.9,.05],8,5,.1,1).x((.138,.02,.40),(0,74,28)),leaf(.095,.030,"neck",.1,.3,.012,[.4,.8,1.,.9,.05],8,5,.1,2).x((.138,.0,.40),(0,78,-34))])
    SMC = own_c("smo",1,1.10); POT = gsum([lathe([(0,-.03),(.026,-.03),(.034,.020),(.040,.022),(.040,.036),(0,.036)],"clayp",12,.02,ink=.8)]+[leaf(.075,.018,"sprt",-.5,.3,.008,None,7,4,.1,k).x((0,0,.03),(0,-68,az)) for k,az in enumerate((20,150,265))]); PO3 = gsum([box((.018,.105,.085),"smop",.008,ink=.9)]+[stroke([(.012,-.044,-.034),(.012,0,-.037),(.012,.044,-.034)],.004)])
    def c_smock(D):
        out = tor(D,SM)+arms(D,1.26,"smo",wobble=.10)+[(SMC,m) for m in D["cuff"]]
        for s in (1,-1):
            g = skirt(D,s,.05,3.13,lambda V: .325+.035*np.minimum(1,V*3),lambda V: .012*np.sin(V*25+s),"smo","smoin",fl=.090,nu=13,nv=25,wave=.014,r00=.136); f = g.fn
            cells(g,"smo",lambda u,v,s=s: "smod" if u>.80+.07*math.sin(v*17+s)+.04*math.sin(v*41) else "smo"); out.append((g,D["T"]))
            if s>0: m = on(g,.42,.20,s,.016); out += [(PO3,D["T"]@m),(POT,D["T"]@m@M((-.002,.010,.058),(8,0,0)))]
            else: m = on(g,.60,.30,s,.010); out.append((gsum([box((.010,.095,.090),"smop",.004,ink=.7).x(rot=(9,0,0))]+sum((cross((.006,y,z),.013) for y,z in ((-.045,.04),(.045,.045),(-.04,-.045),(.05,-.04))),[])),D["T"]@m))
        return out
    COATS["gardener_smock"] = c_smock
    # ------------------------------------------------------------ the groom's tails: powder blue, frills down the front, a white rose that did not last, tins on strings
    mat("pow","#83949f","#62737f",var=.45,ns=5,hatch=.3); mat("powin","#d9ccaa","#b3a37f",var=.4); mat("satn","#45566f","#303d52",var=.4,gloss=.35); mat("fril","#ece3ca","#c9bc9a",var=.3,hatch=.15); mat("rosw","#e6dcc0","#b59f74",var=.6,ns=9); mat("lea3","#6f7d48","#515d36",var=.5); mat("tin3","#a3a9b0","#767d88",var=.5,ns=6,gloss=.5,spots=("#8a5a40",8,.62)); mat("strg","#cdbb90","#a08c62"); mat("lab3","#945148","#6b3a36",var=.3)
    def frill(s,w=.046):
        def fn(U,V): z = .375-U*.335; a = s*(.05+V*w*7.5*(1-.35*U)); r = np.interp(z,[p[1] for p in TP[1:]],[p[0] for p in TP[1:]])+.018+.014*np.sin(U*52)*V+.010*V; return r*EL[0]*np.cos(a),r*EL[1]*np.sin(a),z+.006*np.cos(U*52)*V
        return sheet(fn,"fril",44,4,.008,.55)
    def rose3(R):
        g = [ball((R*.6,R*.6,R*.5),"rosw",12,8,.08,1)]
        for k in range(7):
            a = k*2.4; q = .55+.45*k/7.
            def fn(U_,V,a=a,q=q): b = a+(V-.5)*2.1; r = R*q*(.55+.6*U_**.7); return r*np.cos(b),r*np.sin(b),R*(.52*(1-q)+.45*U_*(1.1-q))-R*.12-R*.25*U_*q
            g.append(sheet(fn,"rosw",5,7,.009,.7))
        return gsum(g)
    BOW = gsum([ball((.024,.024,.026),"satn",10,8,.04)]+[sheet(lambda U,V,s=s:(.012*np.cos((V-.5)*3)+.012*np.sin(U*3),s*(.012+.098*U),(V-.5)*(.040+.080*np.sin(U*1.9))-.012*U),"satn",7,7,.022,.9) for s in (1,-1)]).x((.145,.0,.402),(17,0,0))
    GT = gsum([lathe(TP,"pow",28,.02,8,sm=2,ell=EL),patchT(-.46,.46,-.02,.34,"fril"),re(lap(1),"band","satn"),re(lap(-1),"band","satn"),re(sheet(collar,"band",6,18,.018,.9),"band","satn"),frill(1),frill(-1)]+[ball(.010,"satn",8,6,0,ink=.5).x(onT(0,z,.026)) for z in (.06,.14,.22,.30)]+strapped(.028)+[BOW,
        rose3(.050).x(m=frame_z(onT(.80,.295,.030),(.75,.62,.25))),leaf(.085,.020,"lea3",-.6,.3,.009,None,8,4,.1,1).x(tuple(onT(.80,.275,.026)),(0,70,40)),tube([onT(.80,.27,.028),onT(.76,.22,.034),onT(.86,.18,.040)],[.007,.006,.004],"lea3",6,3,.7)])
    GC = gsum([own_c("satn")]); TIN = gsum([lathe([(.0,-.055),(.044,-.055),(.046,-.050),(.043,-.044),(.043,.044),(.046,.050),(.042,.055),(.036,.050),(.036,.02),(0,.02)],"tin3",16,.02),lathe([(.0445,-.030),(.0465,-.028),(.0465,.024),(.0445,.026)],"lab3",16,.01,ink=0)])
    def c_groom(D):
        sw,fl,li = D["tail"]; out = tor(D,GT)+arms(D,1.0,"pow")+[(GC,m) for m in D["cuff"]]
        for s in (1,-1):
            g = skirt(D,s,.98,3.10,lambda V: .10+.40*np.clip((V-.02)/.55,0,1)**.65,lambda V: .010*np.sin(V*21+s)-.05*np.clip((V-.75)/.25,0,1),"pow","powin",fl=.040,nu=14,nv=19); out.append((g,D["T"])); out.append((gsum([edge(g,[1.]*9,np.linspace(.04,.96,9),.007,"satn",1.0)]),D["T"]))
        for k,(y,L,dx) in enumerate(((.105,.43,.02),(-.02,.36,-.03),(-.125,.40,.035))):          # tied on behind, as is the custom
            a = arr((-.150,y*.6,.0)); e = arr((-.235-sw*.26-fl*.05+dx*.5,y*1.25,-L*(1-li*.3)+abs(sw)*.12+li*.12)); mi = (a+e)/2+arr((-.045-sw*.03,0,.02)); d = e-mi
            out += [(tube([a,mi,e],.0055,"strg",5,4,.6),D["T"]),(TIN,D["T"]@frame_z(e-arr((0,0,.045)),-d+arr((dx*2,(k-1)*.10,0)))@M(rot=(0,0,k*110)))]
        return out
    COATS["groom_tails"] = c_groom
    # ------------------------------------------------------------ the cook's apron: a striped shirt with the sleeves rolled up, and more stains than apron
    mat("ckst","#a8574a","#803d38",var=.35,ns=5,stripe=(13,.40,"#ddcfae"),hatch=.2); mat("cksl","#a8574a","#803d38",var=.35,ns=5,stripe=(6,.42,"#ddcfae"),hatch=.2); mat("undr","#d8caa6","#ab9c7a",var=.4); mat("aprn","#ebe0c4","#c4b795",var=.35,ns=4,hatch=.2); mat("gravy","#93734a","#6f5638",var=.5,hatch=.1,edge=.2); mat("soup","#8b9340","#69702f",var=.5,hatch=.1,edge=.2); mat("ladl","#9ea3ab","#6f757f",var=.4,gloss=.6)
    def splat(R,m,seed):
        r = np.random.RandomState(seed); q = r.uniform(.62,1.25,9)
        def fn(U,V): a = V*2*math.pi; k = np.interp(np.mod(V*9,9),np.arange(10),np.append(q,q[0])); return 0*U+.004*(1-U*U),R*U*k*np.cos(a),R*U*k*np.sin(a)
        return gsum([sheet(fn,m,4,28,.004,0.)]+[ball((.004,R*.16,R*.16),m,7,5,0,ink=0).x((0,R*1.45*math.cos(a),R*1.45*math.sin(a))) for a in r.uniform(0,6.28,3)])
    stT = lambda a,z,R,m,sd,l=.036: splat(R,m,sd).x(m=M(tuple(onT(a,z,l)),(0,0,math.degrees(a))))
    CK = gsum([lathe([(r*1.02,z) for r,z in TP],"ckst",28,.02,8,sm=2,ell=EL),lathe([(.082,.0),(.100,.012),(.094,.050),(.078,.056)],"undr",18,.03,ink=.8).x((.0,0,.392)),patchT(-.80,.80,.0,.335,"aprn",.022,.016,.9,10,13,tap=lambda u: 1-.22*u**2)]
        +[tube([onT(s*.60,.330,.030),onT(s*.62,.385,.030),onT(s*1.2,.425,.026),onT(s*2.6,.425,.02)],.013,"aprn",7,3,.7,flat=.5) for s in (1,-1)]+strapped(.040)
        +[tube([onT(a,.045+.004*math.sin(5*a),.030) for a in np.linspace(0,2*math.pi,18,endpoint=False)],.012,"aprn",6,2,.8,closed=True),stT(-.18,.235,.042,"gravy",3),stT(.40,.13,.030,"soup",5),stT(-.48,.10,.020,"gravy",8)])
    LAD = gsum([tube([(0,0,.0),(.006,0,-.12),(0,0,-.235)],[.009,.008,.010],"ladl",7,3,.8),tube([(0,0,.0),(-.02,0,.028),(-.034,0,.010)],[.009,.007,.004],"ladl",6,3,.7),ball((.044,.050,.036),"ladl",14,9,.02).x((.018,0,-.258)),ball((.034,.040,.010),"gravy",12,6,0,ink=.4).x((.020,0,-.228))])
    ROLL = lathe([(.050,-.030),(.072,-.026),(.078,.0),(.072,.026),(.050,.030)],"undr",16,.05,ink=.95,sm=2); CKC = lathe([(.040,0),(.050,.002),(.054,.018),(.050,.040),(.044,.044)],"undr",14,.03,ink=.8)
    def c_cook(D):
        out = tor(D,CK)+[(CKC,m) for m in D["cuff"]]
        for j,(g,m) in enumerate(arms(D,1.04,"cksl")):
            P = D["sleeve"][j][0].pts; a,b,c = arr(P[0]),arr(P[len(P)//2]),arr(P[-1]); L = np.linalg.norm(b-a)+np.linalg.norm(c-b); k = (np.linalg.norm(b-a)+.16*np.linalg.norm(c-b))/L; out.append((cells(g,"cksl",lambda u,v,L=L,k=k: "cksl" if v<L*k else "undr"),m)); out.append((ROLL,m@frame_z(lerp(b,c,.16),c-b)))
        for s in (1,-1):
            t = skirt(D,s,.98,3.12,lambda V: .150+0*V,lambda V: .012*np.sin(V*15),"ckst","undr",fl=.030,nu=6,nv=15); out.append((t,D["T"]))
            g = skirt(D,s,.0,1.28,lambda V: .400-.03*V,lambda V: .014*np.sin(V*11+s),"aprn","aprn",fl=.075,nu=12,nv=13,r00=.150,wave=.006); out.append((g,D["T"]))
            for u,v,R,mt,sd in (((.30,.60,.032,"gravy",11),(.74,.62,.044,"soup",12)) if s>0 else ((.62,.34,.034,"soup",13),(.86,.70,.028,"gravy",14))): out.append((splat(R,mt,sd),D["T"]@on(g,u,v,s,.012)))
            if s<0: out.append((LAD,D["T"]@M(tuple(pt(g,.02,.72)+arr((.030,-.012,.03))),(0,-6,-58))))
        sw = D["tail"][0]          # the bow behind, under the pack
        for s in (1,-1): out.append((gsum([leaf(.120,.034,"aprn",-.35,.3,.012,[.3,.9,1.,.95,.7],7,5,.05,1).x((-.128,s*.01,.045),(0,28,180-s*48)),leaf(.215,.022,"aprn",.1-.2*sw,.2,.010,[.7,.8,.9,1.,1.],8,4,.05,2).x((-.132,s*.01,.04),(0,72,180-s*22))]),D["T"]))
        return out
    COATS["cook_apron"] = c_cook
    # ------------------------------------------------------------ the old livery: mustard to the shins, claret cuffs as big as saucers, a wasp's waistcoat, a shoulder knot nobody has tied since
    mat("liv","#a98443","#7f6130",var=.5,ns=5,hatch=.3); mat("livin","#5b2e38","#43202a",var=.4); mat("clar","#7a3a48","#562833",var=.45,ns=5); mat("wasp3","#3b303c","#2a222e",var=.3,hatch=.1,rings=(18,.42,"#c0a052")); mat("brd3","#cfc7b4","#9b9280",var=.4,gloss=.35); mat("jab3","#e8dfc8","#bdb093",var=.35,hatch=.15); mat("dustc","#aaa08e","#8b8172",var=.6,ns=8); mat("btn3","#b9b3a6","#86806f",gloss=.6)
    def jabot():
        g = []
        for k,(z,w,L) in enumerate(((.300,.052,.110),(.345,.046,.090),(.385,.038,.070))):
            def fn(U,V,z=z,w=w,L=L): y = (V*2-1)*w*(.55+.6*U); r = .152+.018*np.sin(V*22)*U+.020*U; return r*EL[0]+0*V,y,z-L*U+.010*np.cos(V*22)*U
            g.append(sheet(fn,"jab3",6,21,.008,.6))
        return g
    WZ = patchT(-.55,.55,-.05,.34,"wasp3",.012,.012,.8,12,11); WZ.st = np.stack([WZ.st[:,1],WZ.st[:,0]*.40],-1)
    KNOT = gsum([tube([(0,0,0),(.045,.02*q,-.03-.01*k),(.055,.028*q,-.13-.035*k),(.012,.012*q,-.05)],.0085,"brd3",6,4,.8) for k,q in enumerate((-1,1,0))]+[tube([(.02,.012*q,-.02),(.040,.018*q,-.20)],[.007,.006],"brd3",6,2,.8) for q in (-1,1)]+[lathe([(.0,0),(.014,.002),(.017,-.05),(.0,-.05)][::-1],"clar",8,.03,ink=.7).x((.042,.020*q,-.20)) for q in (-1,1)]+[ball((.026,.030,.022),"brd3",10,7,.05)])
    LT = gsum([lathe([(r*1.03,z) for r,z in TP],"liv",28,.02,8,sm=2,ell=EL),WZ,re(lap(1),"band","clar"),re(lap(-1),"band","clar"),re(sheet(collar,"liv",6,18,.020,1.),"liv","clar")]+jabot()+[lathe([(.078,.0),(.096,.012),(.088,.052),(.074,.056)],"jab3",16,.02,ink=.7).x((.002,0,.392))]+strapped(.030)
        +[ball(.017,"btn3",9,7,0,ink=.7).x(onT(s*.86,z,.024)) for s in (1,-1) for z in (.04,.11,.18)]+[tube([onT(s*.60,z,.024) for z in np.linspace(-.01,.22,5)],.0075,"brd3",6,2,.6) for s in (1,-1)])
    LC = gsum([lathe([(.050,-.004),(.092,.0),(.098,.020),(.088,.085),(.066,.090),(.050,.086)],"clar",18,.02,2,2),tube([(.0955*math.cos(a),.0955*math.sin(a),.012) for a in np.linspace(0,2*math.pi,16,endpoint=False)],.0085,"brd3",6,1,.6,closed=True)]+[ball(.013,"btn3",8,6,0,ink=.6).x((.093*math.cos(a),.093*math.sin(a),.052)) for a in (.4,1.3,2.2,3.6)])
    EPA = gsum([tube([(-.03,0,.0),(.0,0,.012),(.03,0,.0)],[.02,.024,.02],"brd3",8,2,.8)])
    def c_livery(D):
        out = tor(D,LT)+arms(D,1.06,"liv")+[(LC,m@M((0,0,-.004))) for m in D["cuff"]]+[(KNOT,D["T"]@M(tuple(onT(1.02,.372,.030)),(0,0,40)))]
        for s in (1,-1):
            def L(V,s=s): return .405+0*V
            g = skirt(D,s,.52,3.12,L,lambda V,s=s: .010*np.sin(V*19+s)-(.0 if s>0 else .10*np.exp(-((V-.80)/.10)**2)),"liv","livin",fl=.080,nu=14,nv=23,wave=.012); out.append((g,D["T"]))
            us = np.linspace(.02,.985,9); out.append((gsum([edge(g,us,[.035]*9,.0095,"brd3",1.03),edge(g,[.955]*12,np.linspace(.03,.70 if s<0 else .97,12),.0095,"brd3",1.03)]),D["T"]))
            for v in (.24,): out.append((gsum([box((.014,.105,.040),"clar",.006,ink=.8)]+[ball(.011,"btn3",7,5,0,ink=.6).x((.010,y,-.032)) for y in (-.036,0,.036)]),D["T"]@on(g,.22,v,s,.012)))
        return out
    COATS["old_livery"] = c_livery
