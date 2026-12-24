"""The other pieces of the wardrobe. Used by wardrobe.py: more(names) hangs them into HATS, COATS and SHOVELS."""
from gg import *
def more(W):
    HATS,COATS,SHOVELS = W["HATS"],W["COATS"],W["SHOVELS"]; onT,tr,EL,TP,patchT = W["onT"],W["tr"],W["EL"],W["TP"],W["patchT"]; tor,arms,cuffs,skirt,cells,strapped,ring = (W[k] for k in ("tor","arms","cuffs","skirt","cells","strapped","ring"))
    up = lambda g,az,el,p,roll=0.: g.x(rot=(roll,0,0)).x(p,(0,-el,az))          # something built along +X, pointed az round and el up, at p
    # ------------------------------------------------------------ hats (head units; the head is .20 wide, his hair reaches z .13)
    mat("tplum","#8a5a86","#6b4168",var=.45,ns=5,hatch=.3); mat("tcream","#e9dfc0","#c9b48f",var=.4); mat("wilt","#8c9a52","#66723c",var=.6); mat("wilt2","#a08e4a","#77663a",var=.6)
    def turnip_top():
        def jag(v): a = np.arctan2(v[:,1],v[:,0]); k = np.clip((.02-v[:,2])/.08,0,1); v[:,2] += k*.026*np.sin(a*7)+k*.012*np.sin(a*3+1); return v
        g = [lathe([(.236,-.035),(.246,.02),(.240,.09),(.205,.165),(.140,.222),(.07,.246),(0,.252)],"tplum",34,.022,3,3), lathe([(.236,-.085),(.247,-.080),(.252,-.03),(.249,.012),(.240,.016)],"tcream",42,.018,3,2).d(jag)]
        g += [stroke([(.243*math.cos(a+t)*k,.243*math.sin(a+t)*k,z+.01*math.sin(t*9)) for t in np.linspace(0,L,5)],.005) for a,z,L,k in ((-.7,.07,.5,1.02),(.3,.105,.4,.98),(1.9,.06,.6,1.02),(3.4,.09,.5,1.0),(4.6,.05,.4,1.02))]
        for k,(az,el,L,cv,m) in enumerate(((20,74,.27,-.55,"wilt"),(140,66,.25,-.75,"wilt2"),(255,60,.26,-.9,"wilt"))): g.append(up(leaf(L,.062,m,cv,.3,.012,[.25,.5,.95,1.,.75,.35,.03],13,7,.18,k)+stroke([(L*u,0,cv*u*u*L+.009) for u in np.linspace(.02,.85,6)],.006,3),az,el,(.02*math.cos(math.radians(az)),.02*math.sin(math.radians(az)),.238)))
        return gsum(g+[tube([(0,0,.23),(0,0,.262)],[.036,.024],"tcream",9,1,.8)])
    HATS["turnip_top"] = (turnip_top,True)
    mat("halob","#d2a64c","#9a7235",var=.5,gloss=.6,spots=("#7d8a55",8,.70)); mat("wire","#7e7a86","#57525f",gloss=.3)
    def halo():
        P = [(.185*math.cos(a)*(1-.10*math.exp(-((a-2.2)/.35)**2)),.185*math.sin(a)*(1-.10*math.exp(-((a-2.2)/.35)**2)),.300+.012*math.sin(a*2)-.030*math.exp(-((a-2.2)/.3)**2)) for a in np.linspace(0,2*math.pi,24,endpoint=False)]
        g = tube(P,.026,"halob",9,1,1.,flat=.75,closed=True).x((.0,0,.0),(4,7,0))
        return gsum([g,tube([(-.205,.015,-.42),(-.235,.02,-.20),(-.262,.035,.0),(-.240,.0,.16),(-.185,.0,.292)],.0085,"wire",7,5,.8)]+[tube([(-.262+.014*math.cos(q),.035+.014*math.sin(q),.0+.004*q) for q in np.linspace(-6,6,13)],.0045,"wire",5,2,.5)])
    HATS["halo"] = (halo,False)
    mat("ncap","#e2d6bb","#bfae90",var=.35); mat("ncplum","#86597f","#643e60",var=.45); mat("bobble","#86597f","#5c3a58",var=.6,ns=12)
    def nightcap():
        g = tube([(0,0,-.03),(0,.0,.06),(-.012,.02,.14),(-.022,.085,.205),(-.020,.175,.195),(-.012,.245,.115),(-.005,.268,.030)],[.236,.238,.214,.165,.118,.072,.040],"ncap",30,5,1.,wobble=.05)
        q = g.st[:,1]; g = cells(g,"ncap",lambda u,v: "ncplum" if int((v+.02)/.062)%2 else "ncap")
        b = lathe([(.232,-.075),(.252,-.070),(.262,-.035),(.254,.0),(.236,.006)],"ncap",32,.03,4,2)
        r = np.random.RandomState(4); f = [tube([(0,.282,-.022),tuple(arr((0,.282,-.022))+d*.066)],[.013,.004],"bobble",5,1,.5) for d in (lambda n:n/np.linalg.norm(n,axis=1)[:,None])(r.normal(size=(22,3)))]
        return gsum([g,b,ball((.050,.050,.048),"bobble",14,10,.12,3).x((0,.282,-.022))]+f+[patch_(.243,.95,.035,.11,"ncplum",.075)]+[stroke([(-.005,.235,.215),(.02,.215,.170),(.018,.190,.125)],.006),stroke([(-.03,.20,.235),(-.01,.165,.20)],.005)])
    def patch_(r,a,z0,z1,m,w):
        return sheet(lambda U,V:(r*np.cos(a+(V-.5)*w*2/.24),r*np.sin(a+(V-.5)*w*2/.24),lerp(z1,z0,U)),m,5,5,.010,.7)
    HATS["nightcap"] = (nightcap,True)
    mat("iron","#6f7180","#4a4b5a",var=.5,ns=6,hatch=.4,gloss=.35,spots=("#8a5a40",7,.68)); mat("ironin","#3d3d4a"); mat("rivet","#8f909c","#62636f",gloss=.5)
    def duke_crown():
        g = [lathe([(.222,-.060),(.232,-.058),(.240,-.045),(.243,.020),(.238,.034),(.224,.036)],"iron",36,.020,5)]
        for k,(az,w,h,c) in enumerate(((0,.56,.215,.0),(72,.50,.170,.10),(144,.58,.235,.02),(216,.52,.180,-.02),(288,.55,.200,.0))):          # five prongs, one of them bent over
            a0 = math.radians(az+6)
            def fn(U_,V,a0=a0,w=w,h=h,k=k):
                b = a0+(V-.5)*2*w*np.interp(U_,[0,.35,.7,1],[1.,.62,.28,.03]); r = .236+.020*U_+(.13*U_**3 if k==3 else 0); z = .015+h*np.sin(U_*(2.5 if k==3 else 1.57))/(1. if k!=3 else .95); return r*np.cos(b),r*np.sin(b),z
            p = sheet(fn,"ironin",9,7,.022,1.,back="iron"); g.append(p)
        g += [ball(.013,"rivet",8,6,0,ink=.7).x((.246*math.cos(a),.246*math.sin(a),-.018)) for a in np.linspace(0,2*math.pi,12,endpoint=False)]
        for k,(az,el,L,m) in enumerate(((34,50,.15,"wilt"),(-38,36,.14,"wilt2"),(110,62,.17,"wilt"),(185,48,.15,"wilt"),(255,58,.16,"wilt2"))): a = math.radians(az); g.append(up(leaf(L,.040,m,-.5,.3,.011,[.3,.8,1,.7,.3,.03],9,5,.2,k),az,el,(.225*math.cos(a),.225*math.sin(a),.02)))
        return gsum(g+[stroke([(.246*math.cos(a),.246*math.sin(a),z) for a,z in ((.42,.03),(.50,-.0),(.47,-.03),(.55,-.055))],.005)])
    HATS["duke_crown"] = (duke_crown,False)
    mat("pill","#40354a","#2b2334",var=.5,ns=5,hatch=.3,gloss=.12); mat("ribl","#7b6a96","#594a72"); mat("rosed","#7d3d48","#552733",var=.6,ns=9); mat("rosep","#a47468","#7a4f4c",var=.6,ns=9); mat("veil_","#a89abe","#83749d",var=.5,ns=4,hatch=.15,stripe=(26,.30,"#8a7ca6")); mat("dot_","#d9cfe2",hatch=0,edge=0)
    def rose(R,m):
        g = [ball((R*.62,R*.62,R*.55),m,12,8,.08,1)]
        for k in range(8):
            a = k*2.4; q = .55+.45*k/8.
            def fn(U_,V,a=a,q=q): b = a+(V-.5)*2.1; r = R*q*(.55+.55*U_**.7); return r*np.cos(b),r*np.sin(b),R*(.52*(1-q)+.55*U_*(1.15-q))-R*.12
            g.append(sheet(fn,m,5,7,.010,.7))
        return gsum(g+[stroke([(R*.40*t*math.cos(t*9),R*.40*t*math.sin(t*9),R*.62) for t in np.linspace(.15,1,12)],.0045,2)])
    def widow_veil():
        T = M((-.01,0,.085),(6,-4,0)); g = [lathe([(.150,-.01),(.178,-.006),(.190,.02),(.186,.085),(.190,.125),(.176,.138),(.09,.140),(0,.138)],"pill",30,.020,4,2).x(m=T),lathe([(.191,.008),(.196,.012),(.195,.036),(.188,.040)],"ribl",30,.01,4,ink=.7).x(m=T)]
        g += [rose(.072,"rosed").x((.150,.105,.140),(10,62,30)),rose(.052,"rosep").x((.185,.018,.120),(0,68,8))]+[up(leaf(L,.032,"wilt",-.4,.3,.010,None,8,5,.2,k),az,el,p) for k,(az,el,L,p) in enumerate(((78,18,.10,(.13,.15,.135)),(-25,30,.085,(.185,-.02,.115)),(48,60,.085,(.15,.09,.17))))]
        def v(U_,V):          # hangs from the back of the hat to the shoulders, two torn ends, the face stays free
            a = math.pi+(V-.5)*3.5; r = .176+.105*np.sin(np.minimum(1,U_*1.6)*1.57)+.018*np.sin(V*31)*U_; L = .56+.05*np.sin(V*19)+.05*np.sin(V*43)-.13*np.exp(-((V-.5)/.06)**2); return r*np.cos(a)-.04*U_,r*np.sin(a)*1.02,.165-L*U_**1.25-.05*U_*(1-np.abs(np.cos(a)))
        g.append(sheet(v,"veil_",14,49,.010,.85)); r = np.random.RandomState(6)
        for _ in range(13): x,y,z = (float(q) for q in v(np.array(r.uniform(.35,.88)),np.array(r.uniform(.06,.94)))); o = arr((x+.04,y,0)); o /= np.linalg.norm(o); g.append(ball((.005,.013,.013),"dot_",7,5,0,ink=0).x(m=M((x+o[0]*.008,y+o[1]*.008,z),(0,0,math.degrees(math.atan2(o[1],o[0]))))))
        return gsum(g)
    HATS["widow_veil"] = (widow_veil,True)
    mat("tin","#9aa3b2","#6d7687",var=.45,ns=6,gloss=.5,hatch=.3); mat("hole","#2b2530",hatch=0,edge=0); mat("brush","#a3423a","#74292c",var=.5,ns=12); mat("chin","#7c5a42","#573c30")
    def iron_cap():
        R = lambda z: .246*math.sqrt(max(0,1-(max(0,z)/.235)**2)); dent = lambda v: (lambda k: np.stack([v[:,0]*(1-k),v[:,1]*(1-k),v[:,2]-k*.03],-1))(.16*np.exp(-(((v[:,0]-.15)/.07)**2+((v[:,1]+.12)/.07)**2+((v[:,2]-.14)/.06)**2)))
        g = [lathe([(R(z),z) for z in np.linspace(0,.234,12)]+[(0,.235)],"tin",34,.012,3,1),lathe([(.240,-.045),(.268,-.040),(.276,-.020),(.262,.0),(.244,.006)],"tin",36,.02,3,2)]
        for j,(z,n) in enumerate(((.035,16),(.085,14),(.135,11),(.180,7))): g += [ball((.004,.0125,.0125),"hole",9,6,0,ink=0).x(m=frame_z((R(z)*math.cos(a)*1.004,R(z)*math.sin(a)*1.004,z),(math.cos(a),math.sin(a),z/.235*1.1))@M(rot=(0,90,0))) for a in np.linspace(0,2*math.pi,n,endpoint=False)+j*.2]
        g = [gsum(g).d(dent)]+[tube([(.045,s*.262,-.02),(.05,s*.315,.000),(.0,s*.330,.004),(-.05,s*.315,.0),(-.045,s*.262,-.02)],.014,"tin",8,4,.9) for s in (1,-1)]
        g += [tube([(.02,s*.240,-.04),(.070,s*.222,-.17),(.115,s*.150,-.31),(.125,s*.06,-.365),(.125,0,-.372)],.011,"chin",7,5,.8,flat=.6) for s in (1,-1)]
        g += [box((.20,.055,.035),"tin",.012,.004,2).x((0,0,.240)),lathe([(0,-.01),(.05,-.01),(.045,.02),(0,.025)],"chin",12,.02).x((0,0,.232))]; r = np.random.RandomState(3)
        for k,t in enumerate(np.linspace(-1,1,17)): g.append(tube([(t*.075,(k%2-.5)*.026,.250),(t*.115,(k%2-.5)*.036,.315),(t*.155+r.uniform(-.01,.01),(k%2-.5)*.050,.372-.045*t*t+r.uniform(-.012,.012))],[.016,.018,.005],"brush",6,3,.75))
        return gsum(g)
    HATS["iron_cap"] = (iron_cap,True)
    mat("silk","#46606a","#2f4450",var=.5,ns=5,hatch=.3,gloss=.35); mat("sash","#a0493f","#74302f",var=.5); mat("fishb","#e9dfc2","#c2b291",var=.3); mat("forkm","#a9aebb","#777d8e",gloss=.6)
    def count_topper():
        Z = [(.176,0),(.180,.03),(.196,.09),(.168,.17),(.205,.245),(.176,.325),(.222,.415),(.236,.470),(.226,.488),(.18,.484),(.09,.470),(0,.466)]
        def cr(v):
            z = np.clip(v[:,2],0,1); v[:,0] -= .035*np.sin(z*11)+.10*z**2; v[:,1] += .055*np.sin(z*9.5+.6)*np.minimum(1,z*6)-.03*z; a = np.arctan2(v[:,1],v[:,0])
            for z0,a0,k in ((.17,-.8,.16),(.325,1.1,.18),(.40,-2.2,.14)): q = 1-k*np.exp(-((z-z0)/.035)**2)*np.exp(-((np.angle(np.exp(1j*(a-a0))))/.9)**2); v[:,0] *= q; v[:,1] *= q
            return v
        g = [lathe([(0,.0),(.17,-.004),(.262,.010),(.318,.034),(.324,.046),(.262,.034),(.19,.028),(.0,.03)],"silk",34,.03,4).d(lambda v: np.stack([v[:,0],v[:,1],v[:,2]+.42*v[:,1]**2-.16*v[:,0]**2],-1)),lathe(Z,"silk",32,.030,6,2).d(cr),lathe([(.187,.022),(.198,.028),(.206,.085),(.197,.092)],"sash",32,.02,6,ink=.8).d(cr)]
        fish = [tube([(0,0,-.02),(0,.004,.10)],.007,"fishb",6,2,.8)]+[tube([(0,-w,z+.020),(0,0,z),(0,w,z+.020)],[.003,.007,.003],"fishb",5,2,.7) for z,w in ((.010,.020),(.036,.032),(.062,.036))]+[ball((.016,.030,.036),"fishb",11,8,.05,ink=.9).x((0,.004,.125)),ball((.004,.009,.009),"hole",7,5,0,ink=0).x((.016,.004,.132))]
        fork = [tube([(0,0,-.03),(0,0,.095)],[.009,.008],"forkm",6,1,.8),box((.014,.056,.020),"forkm",.006,ink=.8).x((0,0,.102))]+[tube([(0,y,.105),(0,y*1.1,.165)],[.0065,.004],"forkm",5,1,.7) for y in (-.022,0,.022)]
        g += [gsum(fish).x((.0,0,0),(-16,0,0)).x((.205,-.055,.060),(0,-3,-12)),gsum(fork).x((0,0,0),(14,0,0)).x((.180,.115,.065),(0,-3,32))]
        g += [stroke([(.21*math.cos(a+t),.21*math.sin(a+t),z+.012*math.sin(t*6)) for t in np.linspace(0,.7,6)],.006) for a,z in ()]
        return gsum(g)
    HATS["count_topper"] = (count_topper,True)
    mat("straw","#c9a860","#9b7c44",var=.5,ns=8,rings=(34,.28,"#8f7240")); mat("strawb","#6f4f73","#503656"); gauze("net_","#8a8290","#625b6a",.30,14.,.92); mat("waspy","#d8a83e","#a87a2c",hatch=.1); mat("waspk","#33262e",hatch=0); mat("wingw","#e6e2ea","#c4bfd0",hatch=0)
    def bee_bonnet():
        g = [lathe([(.196,.0),(.204,.05),(.196,.115),(.150,.160),(.07,.176),(0,.178)],"straw",30,.02,3,2),lathe([(.203,.008),(.210,.012),(.211,.050),(.204,.054)],"strawb",30,.01,3,ink=.8)]
        def brim(U_,V): a = V*6.2832; r = lerp(.18,.375,U_)*(1+.012*np.sin(a*11)*U_); return r*np.cos(a),r*np.sin(a),.006-.035*U_*U_+.030*np.sin(a*2+.6)*U_*U_
        g.append(sheet(brim,"straw",9,61,.020,1.)); r = np.random.RandomState(8)
        for _ in range(9): a = r.uniform(0,6.28); g.append(tube([(.35*math.cos(a),.35*math.sin(a),-.02),(.41*math.cos(a+.06),.41*math.sin(a+.06),-.02+r.uniform(-.02,.03))],[.007,.003],"straw",5,1,.6))
        def net(U_,V): a = V*6.2832; q = .335-.02*np.sin(U_*3.1)+.012*np.sin(a*9)*U_; return q*np.cos(a)-.01,q*np.sin(a),-.02-(.40+.03*np.sin(a*5))*U_
        n = sheet(net,"net_",9,49,.004,0); n.st = n.st*arr((2.,6.)); g.append(n); a = np.linspace(0,2*math.pi,40,endpoint=False); g.append(tube([(.335*math.cos(t)-.01+.012*math.sin(9*t)*math.cos(t),.335*math.sin(t)+.012*math.sin(9*t)*math.sin(t),-.42-.03*math.sin(5*t)) for t in a],.007,"strawb",5,1,.6,closed=True))
        w = [ball((.040,.027,.027),"waspy",12,8,0,ink=.8)]+[lathe([(.0235,-.006),(.0285,-.004),(.0285,.004),(.0235,.006)],"waspk",12,0,ink=0).x((x,0,0),(0,90,0)) for x in (-.014,.008)]+[ball((.020,.022,.021),"waspk",10,7,0,ink=.6).x((.044,0,.004)),tube([(-.036,0,0),(-.058,0,-.003)],[.007,.001],"waspk",5,1,.5)]+[ball((.017,.030,.004),"wingw",9,6,0,ink=.7).x((-.002,s*.026,.036),(s*38,-14,0)) for s in (1,-1)]
        return gsum(g+[gsum(w).x((.03,.03,.208),(0,-6,35))])
    HATS["bee_bonnet"] = (bee_bonnet,True)
    mat("twg","#8a6b45","#5f4730",var=.6,ns=7); mat("twg2","#a5875a","#775c3b",var=.6,ns=7); mat("crow","#4a4657","#302c3c",var=.5,ns=6,gloss=.3,hatch=.3); mat("beak","#8b8d9b","#62636f",gloss=.3); mat("egg","#a9bdb4","#84988f",var=.3,hatch=.1,spots=("#6d6156",16,.60)); mat("eyec","#eadf9a",hatch=0,edge=.2)
    def nest():
        r = np.random.RandomState(12); g = [lathe([(.0,-.02),(.17,-.02),(.215,.02),(.232,.075),(.20,.085),(.15,.045),(0,.035)],"twg",26,.08,3)]
        for k in range(64):
            a = r.uniform(0,6.28); R = r.uniform(.20,.25); z = r.uniform(-.015,.10); L = r.uniform(.5,1.1); o = r.uniform(.0,.07); g.append(tube([(R*math.cos(a),R*math.sin(a),z),((R+.012)*math.cos(a+L/2),(R+.012)*math.sin(a+L/2),z+r.uniform(-.02,.02)),((R+o)*math.cos(a+L),(R+o)*math.sin(a+L),z+r.uniform(-.03,.035))],[.0085,.0095,.004],"twg" if k%3 else "twg2",5,3,.75))
        c = [ball((.115,.082,.080),"crow",18,12,.04,3).x((0,0,.0),(0,-14,0)),ball((.062,.058,.060),"crow",16,11,.03,4).x((.085,0,.105)),tube([(.05,0,.03),(.08,0,.09)],[.066,.050],"crow",12,2,.0),leaf(.15,.045,"crow",-.1,.3,.018,[.8,1,1,.9,.6],7,5,.1,1).x((-.085,0,.0),(0,172,0))]
        c += [tube([(.135,0,.108),(.175,0,.100),(.212,0,.082)],[.021,.015,.003],"beak",8,2,.9)]+[leaf(.15,.046,"crow",-.25,.4,.016,[.6,1,.9,.6,.1],9,5,.12,s+2).x(rot=(s*70,0,0)).x((.045,s*.074,.018),(0,8,180-s*8)) for s in (1,-1)]
        for s in (1,-1): c += [ball((.012,.018,.018),"eyec",11,8,0,ink=.7).x(m=frame_z((.108,s*.047,.120),(.35,s*1.,.15))@M(rot=(0,90,0))),ball(.008,"hole",7,5,0,ink=0).x((.114,s*.059,.122))]
        return gsum(g+[gsum(c).x((-.03,.03,.115),(0,0,152)),ball((.040,.034,.046),"egg",14,10,.0,ink=.9).x((.105,-.085,.085),(14,20,0))]).x((0,0,.108),(3,6,0))
    HATS["nest"] = (nest,False)
    # ------------------------------------------------------------ coats
    lap = W["lapel"]; collar = W["collar"]; own_c = lambda m,s: lathe([(.040,0),(.058,.002),(.064,.02),(.058,.052),(.046,.056)],m,14,.03,ink=.9)
    def re(g,a,b): return Geo(g.v,g.f,[b if m==a else m for m in g.m],g.st,g.ink,g.tc)
    H0 = lambda V: 0*V
    def front(m,l,a=.62,z0=-.02,z1=.40): return patchT(-a,a,z0,z1,m,l,.016,1.,11,11,tap=lambda u: 1-.30*u**3)
    # seed merchant: straight to the shins, pockets, seed packets, keys
    mat("olive","#8a8752","#646239",var=.5,ns=5); mat("oliven","#4f4c30"); mat("olived","#6d6b41","#4c4b2e",var=.5); mat("paper","#e6dbb8","#c4b48c",var=.3,hatch=.1); mat("carrot","#c4713c",hatch=0,edge=0); mat("beet","#8a4a68",hatch=0,edge=0); mat("leafp","#6f8a4a",hatch=0,edge=0); mat("belt","#6b4632","#4a2f25",var=.5); mat("bras2","#c9a052","#94713f",var=.4,gloss=.6)
    def packet(k):          # at the origin, facing +X
        g = [box((.010,.052,.070),"paper",.004,ink=.8)]; m = ("carrot","beet","carrot")[k%3]
        return gsum(g+[tube([(.007,0,.012),(.007,0,-.020)],[.012,.002] if k%3!=1 else [.013,.011],m,7,2,0.,flat=.4)]+[tube([(.007,0,.012),(.007,s*.009,.026)],.003,"leafp",5,1,0.) for s in (1,-1)])
    MT = gsum([lathe([(r*1.03,z) for r,z in TP],"olive",26,.02,8,sm=2,ell=EL),re(lap(1),"band","olived"),re(lap(-1),"band","olived"),re(sheet(collar,"olive",6,18,.018,.9),"olive","olived")]+strapped(.026)+[lathe([(.139,.018),(.146,.022),(.148,.062),(.141,.066)],"belt",28,.015,3,ink=.8,ell=(EL[0]*1.04,EL[1]*1.02)),box((.012,.055,.052),"bras2",.006,ink=.8).x((.131,.0,.042))])
    MT = MT+gsum([gsum([patchT(s*(.95 if s>0 else .95)-.22,s*.95+.22,.225,.300,"olived",.018,.014,.8,5,6),packet(k+1).x((.0,0,.0),(0,0,math.degrees(s*.95))).x(onT(s*.95,.318,.020),(s*-8,0,0))]) for k,s in enumerate((1,-1))])
    KEYS = gsum([tube([(.022*math.cos(a),0,.022*math.sin(a)-.02) for a in np.linspace(0,2*math.pi,12,endpoint=False)],.0045,"bras2",5,1,.7,closed=True)]+[gsum([tube([(0,0,-.03),(q*.028,.004*q,-.10)],.006,"bras2",5,1,.7),box((.006,.018,.012),"bras2",.002,ink=.6).x((q*.026,.008,-.095))]) for q in (-1,0,1)])
    def c_merchant(D):
        out = tor(D,MT)+arms(D,1.06,"olive")+cuffs(D,OLC)+[(KEYS,D["T"]@M(tuple(onT(-.55,.030,.030)),(0,0,-32)))]
        for s in (1,-1):
            g = skirt(D,s,.22,3.12,lambda V: .385+0*V,lambda V: .012*np.sin(V*23+s),"olive","oliven",fl=.055,nu=12,nv=21); out.append((g,D["T"]))
            for k,(v,u) in enumerate(((.24,.30),(.27,.70))):          # pockets on the skirt, a packet in each
                P = [arr([float(q) for q in g.fn(np.array(u+du),np.array(v+dv))]) for du,dv in ((0,0),(.05,0),(0,.05))]; e1,e2 = P[1]-P[0],P[2]-P[0]; n = np.cross(e1,e2)*s; n /= np.linalg.norm(n); z = -e1/np.linalg.norm(e1); y = np.cross(z,n); m = np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3] = n,y,z,P[0]+n*.010
                out += [(POCK,D["T"]@m)]+([(PK[(k+(s<0)*2)%3],D["T"]@m@M((-.004,0,.052),(s*9-6*k,0,0)))])
        return out
    OLC = own_c("olived",0); POCK = gsum([box((.020,.080,.072),"olived",.008,ink=.9),box((.026,.086,.020),"olive",.006,ink=.7).x((0,0,.034))]); PK = [packet(k) for k in range(3)]; COATS["merchant"] = c_merchant
    # patchwork of the fallen: seven big pieces, each one plain colour, thick light stitches between them; one tail short, the other long
    for n,a,b in (("pwo","#b3905a","#957646"),("pwt","#6f8c90","#5a7478"),("pwp","#7e6a8c","#685674"),("pwr","#9a5a55","#804845"),("pwg","#7c8f6c","#667858"),("pwc","#c4b896","#a69a7a"),("pwd","#4f4659","#403849")): mat(n,a,b,var=.22,ns=3,hatch=0)          # hatch 0: no stains, no cracks. Mottled, at game size it looked like camouflage
    mat("stit","#f6ecca",hatch=0,edge=0,flatlit=.5)
    def stitch(P,w=.026):
        P = arr(P); g = [stroke(P,.006,2)]; L = len(P); r = np.random.RandomState(L)
        for i in range(L): t = P[min(i+1,L-1)]-P[max(i-1,0)]; o = arr((P[i][0],P[i][1],0.)); o /= max(np.linalg.norm(o),1e-6); s = np.cross(t,o); s /= max(np.linalg.norm(s),1e-6); q = r.uniform(.8,1.15)*w; g.append(tube([P[i]-s*q+o*.008,P[i]+s*q+o*.008+t*.08],.0088,"stit",5,1,.4))
        return gsum(g)
    HALF = math.pi/2
    PT = gsum([cells(lathe(TP,"coat",32,.02,8,sm=2,ell=EL),"coat",lambda u,v: "pwo" if u<.25 else "pwt" if u>.75 else "pwp"),re(lap(1),"band","pwd"),re(lap(-1),"band","pwd"),re(sheet(collar,"band",6,18,.016,.8),"band","pwd")]+strapped(.022)+[stitch([onT(a,z,.012) for z in np.linspace(.03,.33,5)]) for a in (HALF,-HALF)])
    PC = [own_c("pwd",0),own_c("pwd",0)]
    def c_patch(D):
        out = tor(D,PT)+[(g,m) for g,m in zip(PC,D["cuff"])]
        for j,(g,m) in enumerate(arms(D,1.03,"coat")):
            P = D["sleeve"][j][0].pts; d = P[2]-P[0]; l = np.linalg.norm(d); d = d/l; k = .80; top,low = (("pwr","pwr"),("pwg","pwc"))[j]; out.append((cells(g,"coat",lambda u,v: top if v<l*k else low),m))
            if top!=low: F = frame_z(lerp(P[0],P[2],k),d); out.append((stitch([xf(F,[(.062*math.cos(a),.062*math.sin(a),0)])[0] for a in np.linspace(0,5.5,7)],.022),m))
        for s in (1,-1):          # his left tail stops at the hip, the right one drags
            L0 = .200 if s>0 else .425; hem = (lambda V: .018*np.sin(V*9)) if s>0 else (lambda V: .022*np.sin(V*9)+.05*V); g = skirt(D,s,.55 if s<0 else .78,3.08,lambda V: L0+0*V,hem,"coat","pwd",fl=.05,nu=14,nv=19); cells(g,"coat",(lambda u,v: "pwg") if s>0 else (lambda u,v: "pwo" if u<.5 else "pwr")); out.append((g,D["T"]))
            f = lambda u,v: arr([float(q) for q in g.fn(np.array(u),np.array(v))])*arr((1.06,1.06,1))
            for u in ((.5,) if s<0 else (.80,)): out.append((stitch([f(u,v) for v in np.linspace(.05,.95,8)],.024),D["T"]))
        return out
    COATS["patchwork"] = c_patch
    # the shroud: grave linen wound round body and arms, loose ends to the shins; nothing at all on the head
    mat("linen","#b3a8b8","#8d8098",var=.5,ns=5,hatch=.25); mat("linen2","#c6bcc6","#9f94a8",var=.4,ns=5,hatch=.2); mat("linin","#6d6178")
    def band_(z0,z1,l,seed):          # a strip round the chest, overlapping, a little askew
        r = np.random.RandomState(seed); t = r.uniform(-.035,.035); p = r.uniform(0,6.28)
        def fn(U_,V): a = V*6.2832; z = lerp(z1,z0,U_)+t*np.cos(a+p); q = np.interp(np.clip(z,-.02,.40),[c[1] for c in TP[1:]],[c[0] for c in TP[1:]])+l+.006*np.sin(a*3+seed); return q*EL[0]*np.cos(a),q*EL[1]*np.sin(a),z
        g = sheet(fn,"linen2" if seed%2 else "linen",4,37,.012,.8); return g
    LT = gsum([lathe([(r*1.02,z) for r,z in TP],"linen",26,.015,8,sm=2,ell=EL)]+[band_(z,z+.075,.016+.008*(k%2),k) for k,z in enumerate((-.02,.045,.110,.170,.235,.295,.345))]+[lathe([(.080,.385),(.112,.392),(.118,.420),(.100,.440),(.084,.436)],"linen2",22,.05,4,2)]+strapped(.045))
    LC = lathe([(.044,-.012),(.058,-.010),(.062,.02),(.057,.062),(.046,.066)],"linen2",14,.06,ink=.9)
    def c_shroud(D):
        out = tor(D,LT)+arms(D,1.03,"linen")+cuffs(D,LC); T = D["T"]; sw,fl,li = D["tail"]
        for j,(g,m) in enumerate(D["sleeve"]):
            q = spline(g.pts,5); n = len(q)
            for k,i in enumerate(np.linspace(1,n-3,7).astype(int)): d = q[i+1]-q[i-1]; d /= np.linalg.norm(d); R = np.interp(i/(n-1),[0,.3,.5,1],[.066,.060,.054,.050])*1.10; F = frame_z(q[i],d+arr((.15*math.sin(k*2),.15*math.cos(k*3),0))); out.append((lathe([(R*.96,-.021),(R*1.06,-.016),(R*1.08,.014),(R*.98,.020)],"linen2" if k%2 else "linen",14,.04,k,ink=.75).x(m=F),m))
            e = q[int(n*.62)]; h = .03*math.sin(j*2+sw*3); out.append((ribbon([e+arr((0,0,-.045)),e+arr((-.03-.10*sw,h,-.12)),e+arr((-.05-.20*sw,-h,-.20-.02*j))],.026,"linen2"),m))
        for s in (1,-1):
            for k,(a,w,L) in enumerate(((.40,.24,.33),(.86,.26,.40),(1.36,.26,.31),(1.88,.28,.42),(2.42,.28,.35),(2.92,.24,.43))):
                L = L*(1. if s>0 else (1.12,.86,1.2,.92,1.1,.95)[k])
                def fn(U_,V,a=a,w=w,L=L,s=s,k=k): b = s*(a+(V-.5)*2*w*np.interp(U_,[0,.5,.85,1],[1.1,.95,.60,.10])+.05*np.sin(U_*5+k)); r = .134+.045*U_+fl*.10*U_**1.5+.010*(k%2)+.012*np.sin(U_*7+k); return r*EL[0]*np.cos(b)*(1-.12*U_)-sw*U_**1.6*(.35+.65*(a/3))*.24,r*EL[1]*np.sin(b),.040-L*(1-li*.3)*U_+abs(sw)*.20*U_**2*(a/3)+li*.12*U_
                q = "linen" if k%2 else "linen2"; out.append((sheet(fn,*((q,11,5,.012,.95,"linin") if s>0 else ("linin",11,5,.012,.95,q))),T))
        return out
    def ribbon(P,w,m): q = spline(P,5); return sheet(lambda U_,V: (lambda i: (np.interp(U_,i,q[:,0]),np.interp(U_,i,q[:,1])+(V-.5)*w*(1-.5*U_)+0*U_,np.interp(U_,i,q[:,2])))(np.linspace(0,1,len(q))),m,9,3,.010,.8)
    COATS["shroud"] = c_shroud
    # dress uniform: bottle green, short in front, two swallow tails, toadstools on the shoulders
    mat("bott","#4f7a5c","#355643",var=.45,ns=5,hatch=.3); mat("bottin","#2f3f38"); mat("frog","#c9a052","#94713f",var=.4,gloss=.5); mat("tstool","#a3483f","#7a302e",var=.4,spots=("#eadfc2",9,.60)); mat("waist","#e3d9c0","#bfb196",var=.3)
    UT = gsum([lathe([(r*1.03,z) for r,z in TP],"bott",26,.012,8,sm=2,ell=EL),front("bott",.040),lathe([(.088,.0),(.106,.004),(.112,.045),(.104,.088),(.090,.090)],"frog",24,.012,3,2).x((.004,0,.372)),lathe([(.134,-.028),(.144,-.024),(.145,.018),(.136,.022)],"waist",28,.01,3,ink=.8,ell=(EL[0]*1.10,EL[1]*1.03))]+strapped(.050)
        +[tube([onT(q*s,z+.012*abs(q)-.004,.064) for q in np.linspace(0,.50,6)],.0095,"frog",6,2,.7) for s in (1,-1) for z in (.075,.135,.195,.255,.315)]+[ball((.012,.015,.015),"frog",9,7,0,ink=.8).x(onT(q,z+(.010 if q else 0),.066)) for q in (-.52,0,.52) for z in (.075,.135,.195,.255,.315)]+[stroke([onT(.02,z,.060) for z in np.linspace(.03,.36,6)],.004)])
    EP = gsum([ball((.098,.090,.058),"tstool",20,12,.03,3,fn=lambda c: np.stack([c[:,0],c[:,1],np.where(c[:,2]<-.1,-.1+(c[:,2]+.1)*.25,c[:,2])],-1))]+[tube([(.084*math.cos(a),.078*math.sin(a),-.008),(.092*math.cos(a),.086*math.sin(a),-.05)],[.007,.004],"frog",5,1,.6) for a in np.linspace(0,2*math.pi,18,endpoint=False)])
    UC = lathe([(.042,0),(.062,.002),(.068,.02),(.063,.070),(.048,.074)],"frog",14,.02,ink=.9)
    def c_uniform(D):
        out = tor(D,UT)+arms(D,1.05,"bott")+cuffs(D,UC)
        for s in (1,-1):
            out.append((EP,D["T"]@M((0,s*.176,.372),(-s*24,0,0)))); g = skirt(D,s,1.55,3.06,lambda V: .10+.36*np.clip((V-.12)/.6,0,1)**1.2,lambda V: .05*np.sin(V*3.1),"bott","bottin",fl=.055,nu=13,nv=15); q = g.v; out.append((g,D["T"]))
        return out
    COATS["dress_uniform"] = c_uniform
    # skeleton suit: black tailcoat, bones painted on by hand, slightly wrong
    mat("sooty","#4a4560","#322e44",var=.5,ns=5,hatch=.3); mat("sootin","#2a2536"); mat("paint","#e8dfc6","#cbbd9c",var=.4,hatch=.05,edge=.1)
    pb = lambda P,w: tube(P,w,"paint",7,3,.35,flat=1.)
    def hip(s):          # hip bones: two flat wings joined in the middle. As two round balls under the breastbone they looked like something else
        def fn(U_,V):
            half = np.interp(U_,[0,.14,.26,.55,.85,1],[.007,.008,.026,.040,.036,.020]); z = .056-.004*U_+(V*2-1)*half; a = s*(-.02+.84*U_); o = np.interp(U_,[0,.5,1],[.054,.052,.042])
            q = np.array([[[float(c) for c in onT(a[i,j],z[i,j],o[i,j])] for j in range(a.shape[1])] for i in range(a.shape[0])]); return q[...,0],q[...,1],q[...,2]
        return fn
    KT = gsum([lathe([(r*1.02,z) for r,z in TP],"sooty",26,.015,8,sm=2,ell=EL),front("sooty",.038),re(sheet(collar,"band",6,18,.016,.8),"band","sooty")]+strapped(.046)
        +[pb([onT(.02,z,.052) for z in (.125,.19,.27,.35)],[.010,.014,.013,.011])]+[pb([onT(s*q,z+.030*math.sin(q*3.4)-(.03 if s<0 and k==2 else 0),.052 if q<.55 else .034) for q in (.10,.35,.62,.92,1.12)],[.008,.012,.012,.010,.004]) for s in (1,-1) for k,z in enumerate((.135,.190,.245,.300))]
        +[pb([onT(math.pi+q,z,.022) for q in (-.05,.05)],[.016,.016]) for z in (.04,.09,.14,.19,.24,.29,.34)]+[pb([onT(math.pi+s*q,z-.02*q,.016) for q in (.18,.5,.85,1.2)],[.007,.010,.009,.004]) for s in (1,-1) for z in (.10,.17,.24,.31)]+[sheet(hip(s),"paint",12,9,.006,.35) for s in (1,-1)])
    KC = own_c("sooty",0)
    def c_skeleton(D):
        out = tor(D,KT)+arms(D,1.05,"sooty")+cuffs(D,KC); T = D["T"]
        for j,(g,m) in enumerate(D["sleeve"]):          # one long bone per half of the arm, front and outside
            s = 1 if j==0 else -1; P = g.pts
            for a,b in ((lerp(P[0],P[2],.30),lerp(P[0],P[2],.92)),(lerp(P[2],P[4],.14),lerp(P[2],P[4],.88))):
                d = b-a; d /= np.linalg.norm(d); q = arr((.75,s*.65,.25)) ; q = q-d*(q@d); q /= np.linalg.norm(q); o = q*.060; w = np.cross(d,q)
                out.append((gsum([pb([a+o,lerp(a,b,.5)+o*1.02,b+o*.98],[.013,.009,.013])]+[ball(.0145,"paint",8,6,.1,ink=.35).x(e+o+w*k*.012) for e in (a,b) for k in (1,-1)]),m))
        for s in (1,-1):
            g = skirt(D,s,.78,3.08,lambda V: .33+.09*V,lambda V: .03*np.sin(V*19),"sooty","sootin",nu=12,nv=17); out.append((g,T)); f = lambda u,v: arr([float(x) for x in g.fn(np.array(u),np.array(v))])*arr((1.07,1.07,1.))
            out.append((gsum([pb([f(.16,.30),f(.45,.33),f(.78,.31)],[.014,.010,.014])]+[ball(.016,"paint",8,6,.1,ink=.35).x(f(u,v)) for u in (.14,.80) for v in (.285,.335)]),T))
        return out
    COATS["skeleton_suit"] = c_skeleton
    # ------------------------------------------------------------ shovels
    mat("pewter","#8d95a5","#646b7c",var=.55,ns=6,gloss=.5,hatch=.3); mat("pewin","#5a5f70","#444858",var=.4); mat("soup","#8a8a52","#67683c",hatch=0,gloss=.5)
    def soup_ladle():          # bowl sideways like a real ladle, so it scoops; the hook at the other end bends flat
        bowl = lathe([(0,-.098),(.060,-.090),(.105,-.058),(.128,-.010),(.134,.030),(.126,.032),(.116,-.006),(.092,-.046),(.05,-.074),(0,-.080)],"pewter",26,.035,4,2)
        return gsum([tube([(0,0,-.055),(.005,0,.10),(-.004,0,.40),(0,0,.70),(-.022,0,.83),(-.026,0,.93)],[.016,.015,.015,.017,.021,.024],"pewter",9,5,.9,flat=1.),tube([(0,0,-.045),(0,-.004,-.105),(0,-.042,-.128),(0,-.074,-.100),(0,-.072,-.070)],[.016,.015,.014,.013,.009],"pewter",8,5,.9),bowl.x((.075,0,.985),(0,62,0)),ball((.103,.103,.010),"soup",18,6,.05,ink=0).x((.066,0,.980),(0,62,0)),stroke([(.120,.06,.90),(.150,.045,.925),(.135,.015,.915)],.006),stroke([(.02,-.10,1.05),(.045,-.085,1.075)],.006)])
    SHOVELS["soup_ladle"] = soup_ladle
    mat("silv","#a9aebb","#777d8e",var=.45,gloss=.65,hatch=.25)
    def dinner_fork():
        def hd(U_,V): s = V*2-1; w = np.interp(U_,[0,.12,.35,.6,.85,1],[.018,.050,.095,.110,.112,.108]); return .030*np.sin(U_*2.6)-.014+.014*s*s,s*w,.70+U_*.20
        def end(U_,V): s = V*2-1; w = np.interp(U_,[0,.15,.45,.75,1],[.006,.026,.036,.028,.014]); return 0*U_+.004*s*s,s*w,-.10+U_*.20
        g = [sheet(end,"silv",9,7,.020,1.),tube([(0,0,.09),(.004,0,.30),(-.003,0,.52),(-.012,0,.72)],[.014,.015,.017,.020],"silv",9,4,.9,flat=.8),sheet(hd,"silv",10,11,.022,1.),stroke([(.014,0,-.07),(.014,.012,-.02),(.014,0,.05),(.014,-.012,-.02),(.014,0,-.07)],.0045,3)]
        for k,y in enumerate((-.088,-.030,.030,.088)): b = k==3; g.append(tube([(-.004,y,.885),(-.004,y*1.02,.98),(.004+.02*b,y*1.02+.028*b,1.06),(.018+.03*b,y*(1.02)+(.050 if b else 0),1.125-.03*b)],[.018,.0165,.013,.004],"silv",8,4,.9,flat=.8))
        return gsum(g)
    SHOVELS["dinner_fork"] = dinner_fork
    mat("gild","#f0cb58","#d3a340",var=.18,gloss=.9,hatch=0,edge=.25); mat("shine","#fffbe6",hatch=0,edge=0,flatlit=1.); mat("tealw","#3f9a98","#2f7678",var=.3,hatch=0,rings=(28,.20,"#24585c"))
    def gilded_spade():          # polished, a little larger than his own, shoulders in four scallops, teal wrapping where he holds it
        import undertaker as U; k_ = 1.16
        bx = lambda U_,s: .035*s*s+.03*np.sin(U_*3.1)-.035
        def bl(U_,V):
            s = V*2-1; w = np.interp(U_,[0,.10,.4,.62,.8,.92,1],[.142,.148,.142,.120,.080,.038,.004])*k_; return bx(U_,s),s*w,U_*.43-.036*np.abs(np.sin(V*math.pi*4))*np.clip(1-U_*5,0,1)
        face = lambda u,y,o: (float(bx(u,y/.155))+o,y,.71+u*.43); g = [re(x,"brass","gild") for i,x in enumerate(U.SH_G) if i!=1]+[sheet(bl,"gild",20,41,.018).x((0,0,.71))]
        for o in (.017,-.017):          # one hard highlight on each face. No round chips: two of them looked like eyes
            y = -.085 if o>0 else .085; g += [tube([face(.14,y,o),face(.30,y*1.02,o),face(.50,y*.86,o)],[.013,.017,.006],"shine",7,3,0.,flat=.5)]
        return gsum(g+[tube([(.001,.001,.05),(.006,.006,.2),(-.007,-.004,.42),(-.004,-.002,.52)],[.026,.025,.025,.025],"tealw",10,6,.9)])
    SHOVELS["gilded_spade"] = gilded_spade
    mat("plank","#9b7950","#6e5236",var=.6,ns=6,hatch=.35,stripe=None,rings=None); mat("knot","#5f452f",hatch=0,edge=0); mat("nail","#8d8f9b","#62636f",gloss=.5)
    def plain_truth():
        def f(U_,V):
            s = V*2-1; w = np.interp(U_,[0,.3,1],[.040,.047,.066]); e = np.where(U_>.985,.055*(np.abs(((V*4.6)%1)-.5)*2-.45),0.); return .010*np.sin(U_*4),s*w,-.10+U_*1.17+e
        p = sheet(f,"plank",30,15,.040,1.1); g = [p]+[stroke([(.032,y+.006*math.sin(k+z*9),z) for z in np.linspace(z0,z1,7)],.0042,2) for k,(y,z0,z1) in enumerate(((-.018,.02,.42),(.016,.28,.80),(-.034,.62,1.0),(.034,.86,1.04)))]+[stroke([(-.012,y+.006*math.sin(k+z*9),z) for z in np.linspace(z0,z1,7)],.0042,2) for k,(y,z0,z1) in enumerate(((.02,.05,.5),(-.02,.4,.95)))]
        g += [ball((.005,.013,.021),"knot",9,6,.1,ink=0).x((.030,.012,.50)),ball((.005,.011,.016),"knot",9,6,.1,ink=0).x((.030,-.022,.84)),tube([(-.05,.026,.905),(.07,.028,.910),(.095,.045,.914),(.105,.066,.918)],[.007,.007,.006,.003],"nail",6,3,.8),ball((.006,.014,.014),"nail",8,6,0,ink=.8).x((-.052,.026,.905))]
        return gsum(g)
    SHOVELS["plain_truth"] = plain_truth
    mat("mourn","#544a62","#393146",var=.5,ns=5,hatch=.3); mat("mournl","#7a6c8c","#584c68",var=.4); mat("mlace","#cbbfcb","#988a9f",var=.4,ns=7,hatch=.2); mat("cane","#8a5a3e","#5f3b2b",var=.5,ns=8,gloss=.3)
    def parasol():          # caught half open: a scalloped cone with a pale lace hem. Closed it was a dark taper between his legs when he digs
        N_ = 8; sag = lambda a: np.abs(np.sin(a*N_/2))          # 0 on a rib, 1 between two
        def cl_(U_,V): a = V*6.2832; q = np.interp(U_,[0,.12,.35,.62,.85,1],[.185,.176,.128,.078,.038,.014]); r = q*(1-.17*sag(a)*(1-.5*U_)); return r*np.cos(a),r*np.sin(a),.575+.040*sag(a)*(1-U_)**2+U_*.445
        def lace(U_,V): a = V*6.2832; r = (.186+.022*U_)*(1-.17*sag(a)+.035*np.sin(a*24)*U_); return r*np.cos(a),r*np.sin(a),.578+.040*sag(a)-U_*(.052+.016*np.abs(np.sin(a*12)))
        s = sheet(cl_,"mourn",14,65,.010,1.); l = sheet(lace,"mlace",4,97,.008,.8); g = [s,l]
        for k in range(N_):
            a = 2*math.pi*k/N_; c_,s_ = math.cos(a),math.sin(a); q = lambda u: np.interp(u,[0,.12,.35,.62,.85,1],[.185,.176,.128,.078,.038,.014]); g += [stroke([(q(u)*c_*1.02,q(u)*s_*1.02,.575+u*.445) for u in np.linspace(.02,.96,7)],.0045,1,"mournl"),ball(.012,"silv",7,5,0,ink=.6).x((.188*c_,.188*s_,.570)),tube([(.012*c_,.012*s_,.66),(.150*c_,.150*s_,.655)],[.004,.004],"silv",5,1,.5)]
        def band(U_,V): a = V*6.2832; r = np.interp(.46+.07*U_,[.35,.62],[.128,.078])*(1.05-.14*sag(a)); return r*np.cos(a),r*np.sin(a),.575+.010*sag(a)+(.46+.07*U_)*.445
        return gsum(g+[sheet(band,"mlace",3,65,.006,.6),tube([(0,0,.0),(0,0,.3),(0,0,.66)],[.015,.015,.014],"cane",9,2,.9),tube([(0,0,.02),(0,0,-.055),(0,-.018,-.108),(0,-.060,-.122),(0,-.092,-.090),(0,-.094,-.058)],[.016,.017,.017,.017,.016,.013],"cane",9,4,.9),lathe([(.018,-.012),(.024,-.008),(.024,.008),(.018,.012)],"frog",12,0,ink=.8).x((0,0,.03)),tube([(0,0,1.0),(0,0,1.10)],[.012,.004],"silv",7,1,.9)])
    SHOVELS["parasol"] = parasol
