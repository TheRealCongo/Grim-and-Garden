import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import *
FACE = M(rot=(0,0,-45))        # model front (+X) turned to the camera
def bank():
    setup(16); props()
    mat("bark","#7d6354","#54434a",ns=5,var=.6,stripe=(9,.22,"#4a3a3c"),hatch=.4); mat("bark2","#94785e","#64504c",ns=5,var=.6,stripe=(8,.2,"#584440"),hatch=.4); mat("lf","#cf7f35","#a3522f",var=.6); mat("lf2","#b84f38","#7f3638",var=.6); mat("lf3","#d6a545","#a87436",var=.6)
    mat("red","#a94f3c","#77343c",var=.6,ns=3.5); mat("wart","#eadcb6","#c4ae8c",var=.4); mat("gill","#d8c39c","#a98a78",stripe=(42,.35,"#8f7168")); mat("stalk","#ddceaa","#b3a184",var=.55,ns=4,hatch=.3); mat("pur","#84597f","#573d63",var=.6,ns=3.5); mat("glow","#cfe6a0","#9fc27a",emit=.35,hatch=0)
    mat("pump","#cf7d36","#9a5030",var=.6,ns=3,hatch=.3); mat("vine","#7f9348","#536b39",var=.6); mat("vlf","#7d9450","#54703f",var=.6,spots=("#8a6538",7.,.60)); mat("petal","#c99a3e","#8f5f35",var=.7); mat("disc","#5d4036","#3c2930",ns=22,var=.9); mat("dstem","#94864f","#66603f",var=.6,stripe=(7,.2,"#5a5338"))
    mat("rootb","#a4825c","#6f5243",ns=5,var=.6,stripe=(7,.22,"#5f463b"),hatch=.4); mat("grave","#a09b90","#74747a",var=.55,ns=3.5,hatch=.4); mat("carve","#4a464e",hatch=0,edge=0,flatlit=.6); mat("moss","#77814c","#55643c",var=.6); mat("lichen","#94985c","#7d8a52",var=.6)
    mat("shell","#c9a06c","#8e6448",var=.55,rings=(7,.25,"#7a5442")); mat("tuber","#c2a071","#927050",var=.6,ns=7); mat("mound","#80604a","#5d4439",var=.6); mat("rot","#8c9a4e","#5d6c3b",var=.6); mat("rotc","#7a5a3c","#54403a",var=.5); mat("flower","#9a62a4","#64417a",var=.55); mat("fcore","#e2bf57",hatch=0,flatlit=.4)
def family():
    """rotten = sickly green, bloom = magenta-purple, burrow = bone-ochre: players read these, so they keep more colour than the rest"""
    mat("rot","#9cbb45","#6a8434",var=.6,tn=.08); mat("rotc","#747a3c","#4c502e",var=.5); mat("mgreen","#789239","#4b5f2e",var=.7,tn=.08); mat("mgreen2","#a6c44d","#6f8b37",var=.6,tn=.08)
    mat("flower","#bb5299","#7a3474",var=.55,tn=.08); mat("mpur","#944a86","#5e2f5c",var=.7,tn=.08); mat("mpur2","#c868a8","#87407f",var=.6,tn=.08)
    mat("tuber","#d9b066","#a07c42",var=.6,ns=7,tn=.08); mat("shell","#d1a35d","#8e6538",var=.55,rings=(7,.25,"#6d4a2b"),tn=.08); mat("mtan","#b98f52","#7e5c36",var=.7,tn=.08); mat("mtan2","#dfbb77","#aa834b",var=.6,tn=.08)
def moss(p, R, seed=0, m="moss", n=11, up=(0,0,1)):
    """tufted moss clump hugging the surface at p"""
    r = np.random.RandomState(seed); F = frame_z(p, up); G=[]
    for k in range(n):
        q = R*math.sqrt((k+.5)/n); a = k*2.4+r.uniform(-.4,.4); s = R*r.uniform(.24,.42); G.append(ball((s,s,s*.62),m if k%4 else "lichen",9,6,.16,k,.55).x(m=F@M((q*math.cos(a),q*math.sin(a),-.25*q*q/R))))
    return gsum(G)
def facet(seed, n=16, lo=.72, hi=.95):
    """chisel a unit ball with random planes"""
    r = np.random.RandomState(seed); N = r.normal(size=(n,3)); N/=np.linalg.norm(N,axis=1)[:,None]; D = r.uniform(lo,hi,n)
    def f(c):
        for a,d in zip(N,D): e = np.maximum(c@a-d,0); c = c-np.outer(e*.92,a)
        return c
    return f
def curl(p, d, side, R, r0, m, seed, turns=1.35):
    """branch tip that rolls up into a whimsical spiral"""
    d = arr(d)/np.linalg.norm(d); s = arr(side)/np.linalg.norm(side); q=[]; n=11; c = arr(p)+s*R
    for i in range(n):
        u = i/(n-1); a = u*turns*2*math.pi; rr = R*(1-.72*u); q.append(c - s*rr*math.cos(a) + d*rr*math.sin(a))
    return tube(q, list(np.linspace(r0,r0*.32,n)), m, 8, 4, .9, seed=seed)
def roots(n, R, r0, m, seed, h=.22):
    r = np.random.RandomState(seed); G=[]
    for k in range(n):
        a = 2*math.pi*k/n+r.uniform(-.25,.25); L = R*r.uniform(.8,1.1); c,s = math.cos(a),math.sin(a); b = a+r.uniform(-.4,.4); G.append(tube([(c*.05,s*.05,h*1.3),(c*L*.32,s*L*.32,h*.55),(c*L*.62,s*L*.62,h*.16),(math.cos(b)*L,math.sin(b)*L,-.03)],[r0*1.25,r0,r0*.6,r0*.18],m,9,5,1.,wobble=.12,seed=k))
    return G
def tree(kind):
    r = np.random.RandomState((3,11)[kind]); m = ("bark","bark2")[kind]; G = roots(6,.50,.105,m,kind+4); tips=[]
    TR = [[(0,0,-.02),(.02,-.05,.45),(-.10,.06,.95),(.05,.10,1.35)],[(0,0,-.02),(-.06,.05,.40),(.10,-.02,.80),(.02,-.12,1.25)]][kind]
    G.append(tube(TR,[.20,.150,.125,.10],m,14,8,1.1,wobble=.12,seed=kind)); top = arr(TR[-1])
    def br(p, d, L, w, depth):
        d = d/np.linalg.norm(d); s = np.cross(d, arr([1,-1,0.])/1.41); s /= max(np.linalg.norm(s),1e-6); sg = r.choice([-1,1]); s = s*sg
        q = [p-d*w*.6, p+d*L*.35+s*L*.13, p+d*L*.7-s*L*.10, p+d*L]; G.append(tube(q,[w,w*.80,w*.62,w*.5],m,9,5,1.,wobble=.12,seed=int(L*999))); e = q[-1]; dd = e-q[2]; dd /= np.linalg.norm(dd)
        if depth==0:
            G.append(curl(e-dd*.02,dd,np.cross(dd,arr([.7,-.7,.1]))*r.choice([-1,1]),r.uniform(.065,.11),w*.5,m,3)); tips.append((e,dd)); return
        for a in ((.55,-.65) if depth>1 or r.rand()<.6 else (.55,)):
            a *= r.uniform(.8,1.3); nd = dd*math.cos(a)+s*math.sin(a)*sg+arr([r.uniform(-.25,.25),r.uniform(-.25,.25),.18]); br(e-dd*w*.3, nd, L*r.uniform(.62,.80), w*.52, depth-1)
        tips.append((e,dd))
    R = arr(RIGHT)
    for sx,up,L,w in ((-.95,.75,.42,.080),(.90,.62,.44,.078),(.12,1.,.46,.085)): br(top-arr([0,0,.05]), R*sx+arr([0,0,up]), L, w, 2 if sx==.12 or kind else 1+(sx<0))
    br(arr(TR[2])+arr([0,0,-.05]), R*(.9 if kind else -1.)+arr([0,0,.35]), .32, .055, 0)
    G.append(ball((.03,.060,.085),"hole",12,8,.12,2,.9).x(m=M(rot=(0,0,-45))@M((.140,-.02+.05*kind,.72)))); G.append(tube([(.115+.0,.07*math.cos(a)-.02+.05*kind,.72+.098*math.sin(a)) for a in np.linspace(0,5.9,12)],.022,m,8,2,.8,closed=False).x(rot=(0,0,-45)))
    cols = (["lf","lf","lf2","lf3"],["lf2","lf3","lf"])[kind]
    for k,(e,d) in enumerate(tips):
        for j in range(2 if k%3 else 1):
            L = r.uniform(.17,.26); G.append(leaf(L,L*.42,cols[r.randint(len(cols))],r.uniform(-.6,.3),.4,.012,[.08,.6,.95,1,.8,.45,.05],11,7,.2,k*3+j).x(e+arr([0,0,-.02]),(r.uniform(-40,40),r.uniform(10,80),r.uniform(0,360))))
    for k in range(4): a = r.uniform(0,6.28); q = r.uniform(.25,.48); G.append(leaf(.17,.07,cols[k%len(cols)],.3,.5,.010,[.08,.6,.95,1,.8,.45,.05],10,7,.2,k+50).x((q*math.cos(a),q*math.sin(a),.02),(6,-4,r.uniform(0,360))))
    return G
def bend(ax, ay, p=1.6, H=1.):
    def f(v): z = np.clip(v[:,2]/H,0,1.5)**p; v[:,0] += ax*z; v[:,1] += ay*z; return v
    return f
def toadstool(h, rc, rs, cap, spots, seed, hc=.55, warts=9, cone=False, skirt=True):
    """stem on the origin, cap centre at height h"""
    r = np.random.RandomState(seed); G=[lathe([(0,-.02),(rs*1.45,-.02),(rs*1.55,.06*h),(rs*1.05,.22*h),(rs*.82,.6*h),(rs*.92,h+.02)],"stalk",20,.06,seed,3)]
    if skirt: G.append(sheet(lambda U,V:((rs*.85+rs*.85*U)*np.cos(V*6.2832),(rs*.85+rs*.85*U)*np.sin(V*6.2832),h*.70-U*rs*(.8+.35*np.sin(V*6.2832*7))),"wart",6,43,.016))
    pr = [(0,.02),(rs*.8,.02),(rc*.72,-.015),(rc*.97,-.07*rc),(rc*1.02,-.02*rc),(rc*.97,.12*rc)]
    pr += [(rc*.62,hc*rc*.75),(rc*.30,hc*rc*1.25),(rc*.10,hc*rc*1.75),(0,hc*rc*1.85)] if cone else [(rc*.80,hc*rc*.55),(rc*.50,hc*rc*.88),(rc*.20,hc*rc*1.0),(0,hc*rc*1.02)]
    c = lathe(pr,cap,34,.05,seed+1,3); z = c.v[:,2]; rr = np.hypot(c.v[:,0],c.v[:,1]); under = (z[c.f].mean(1) < -.0*rc) | ((z[c.f].mean(1)<.03)&(rr[c.f].mean(1)<rc*.7)); c.m = ["gill" if u else cap for u in under]
    c = c.x((0,0,h)); G.append(c); pr2 = [(a,b) for a,b in pr[5:]]
    for k in range(warts):
        a = k*2.4+r.uniform(-.3,.3); t = r.uniform(.1,.95); rad = lerp(rc*.93,rc*.12,t); zz = np.interp(-rad,[-p[0] for p in pr2],[p[1] for p in pr2]); s = rc*r.uniform(.07,.14); G.append(ball((s,s*.9,s*.45),spots,10,7,.1,k,.7).x(m=frame_z((rad*math.cos(a),rad*math.sin(a),h+zz-.005),(math.cos(a)*rad/rc,math.sin(a)*rad/rc,.55))))
    return gsum(G)
def T0(): return [toadstool(1.45,.80,.17,"red","wart",1,.62,17).d(bend(.12,.10,1.5,1.5)), toadstool(.62,.30,.075,"red","wart",5,.65,7).d(bend(.1,-.10,1.5,.6)).x((.30,-.34,0)), toadstool(.38,.19,.05,"red","wart",9,.7,5,skirt=False).x((-.05,-.45,0)), toadstool(.30,.15,.045,"red","wart",12,.7,4,skirt=False).x((.46,.05,0))]+[moss((.24*math.cos(k*1.3),.24*math.sin(k*1.3),.02),.09,k,n=7) for k in range(5)]
def T1(): return [toadstool(1.62,.50,.13,"pur","glow",21,.95,13,True).d(bend(.02,.24,1.8,1.6)), toadstool(1.02,.38,.10,"pur","glow",25,.95,9,True).d(bend(.10,-.22,1.6,1.)).x((.16,-.22,0)), toadstool(.50,.22,.06,"pur","glow",29,.9,6,True,False).x((.36,.16,0)), toadstool(.30,.14,.045,"pur","glow",33,.9,4,True,False).x((.02,-.46,0))]+[moss((.22*math.cos(k*1.3),.22*math.sin(k*1.3),.02),.09,k,n=7) for k in range(5)]
def broad(L, seed, m="vlf", cu=-.35): return leaf(L,L*.52,m,cu,.35,.014,[.30,.85,1,.92,1.0,.72,.60,.28,.03],15,9,.16,seed)+gsum([stroke([(L*u,0,cu*u*u*L+.012) for u in np.linspace(.03,.9,6)],.007)]+[stroke([(L*.35,0,cu*.12*L+.012),(L*.6,s*L*.28,cu*.36*L+.045*L+.014)],.005) for s in (1,-1)])
def G0():
    def rib(v): a = np.arctan2(v[:,1],v[:,0]); k = 1-.13*np.abs(np.cos(a*5.5))**6; v[:,0]*=k; v[:,1]*=k; r = np.hypot(v[:,0],v[:,1]); v[:,2] -= .20*np.exp(-(r/.16)**2)*(v[:,2]>.5); return v
    G = [ball((.60,.60,.46),"pump",66,20,.025,2,p=.88).x((0,0,.43)).d(rib)]; st = [(0,0,.70),(.02,.03,.95),(-.06,.10,1.18),(-.02,.24,1.34)]; G.append(tube(st,[.115,.075,.060,.070],"dstem",10,5,1.,wobble=.2))
    v = [(0,.05,.86),(.20,-.05,1.12),(.10,-.30,1.42),(-.15,-.35,1.72),(-.20,-.10,1.98)]; G.append(tube(v,[.036,.032,.028,.024,.020],"vine",8,6,.95)); G.append(curl(v[-1],(0,.4,1),(.7,.7,.2),.13,.020,"vine",2,1.7))
    G.append(tube([(0,.05,.86),(.38,.10,.92),(.62,-.05,.60),(.60,-.28,.22),(.50,-.52,.03)],[.034,.030,.026,.022,.012],"vine",8,6,.95)); G.append(curl((.66,-.02,.72),(.3,.3,1),(.5,.6,.3),.075,.014,"vine",3,1.6))
    for k,(p,ro) in enumerate((((.10,-.30,1.42),(0,10,-80)),((-.05,.05,.92),(0,25,70)),((.08,.02,.90),(0,30,10)),((-.05,-.05,.90),(0,25,200)),((.60,-.28,.24),(0,-15,-30)),((-.15,-.35,1.70),(0,-10,150)))): G.append(broad((.30,.44,.40,.42,.30,.24)[k],k).x(p,ro))
    f = [stroke([(.612*math.cos(a)*1.0,.612*math.sin(a),z) for z in np.linspace(.36,.46,3)],.004) for a in (-.4,-1.1,-1.4)]; return G+f
def G1():
    G = roots(5,.30,.05,"dstem",3,.12); st = [(0,0,-.02),(-.05,.06,.6),(.06,-.03,1.25),(.0,.02,1.85),(.06,-.05,2.28),(.24,-.20,2.32)]; G.append(tube(st,[.085,.068,.060,.055,.052,.060],"dstem",11,7,1.,wobble=.10))
    H = frame_z((.30,-.26,2.20),(.72,-.72,-.30)); g=[ball((.31,.31,.12),"disc",24,12,.03,1), lathe([(0,.0),(.20,.05),(.12,.12),(0,.13)],"rotc",18,.05)]; r = np.random.RandomState(4)
    for k in range(17): a = k*360/17; L = r.uniform(.22,.36); g.append(leaf(L,.075,("petal","petal","lf")[k%3],r.uniform(-.2,.7),.35,.012,[.5,.9,1,.8,.45,.05],9,5,.15,k).x(m=M(rot=(0,0,a))@M((.25,0,-.02),(0,r.uniform(-25,35),0))))
    for k in range(16): a = k*2.4; q = .062*math.sqrt(k); g.append(ball(.016,"petal",7,5,0,ink=.3).x((q*math.cos(a),q*math.sin(a),.125-.25*q*q)))
    for k in range(9): a = k*40+10; g.append(leaf(.20,.06,"vlf",.5,.3,.012,nu=8,nv=5).x(m=M(rot=(0,0,a))@M((.15,0,-.08),(0,-15,0))))
    G.append(gsum(g).x(m=H)); 
    for p,ro,L,cu in (((-.02,.03,.80),(0,20,60),.52,-.9),((.05,-.02,1.15),(0,15,-110),.50,-1.0),((.02,.0,1.60),(0,20,20),.36,-1.1),((.0,.02,.45),(0,10,-60),.42,-.6)): G.append(broad(L,int(L*99),"dry" if L<.45 else "vlf",cu).x(p,ro))
    G.append(leaf(.24,.07,"petal",.3,.4,.012,seed=9).x((.36,-.14,.02),(0,-5,30))); return G
def R0_():
    G=[]; R = RIGHT; r = np.random.RandomState(6)
    for k in range(5):
        o = r.uniform(-.09,.09,(6,3)); q = [R*-.50,R*-.50+arr([0,0,.70]),R*-.26+arr([0,0,1.55]),R*.10+arr([0,0,1.92]),R*.44+arr([0,0,1.35]),R*.50+arr([0,0,.55]),R*.44+arr([0,0,-.03])]
        o = np.vstack([o,r.uniform(-.06,.06,(1,3))]); o[:,2]*=.6; tw = np.array([[.085*math.cos(i*1.5+k*1.257)*R[0]*0+.085*math.cos(i*1.5+k*1.257)*TOWARD[0],.085*math.cos(i*1.5+k*1.257)*TOWARD[1],.085*math.sin(i*1.5+k*1.257)] for i in range(7)]); G.append(tube(arr(q)+o*.5+tw,[.12,.10,.085,.080,.085,.095,.10],"rootb",10,7,1.,wobble=.12,seed=k))
    for sx in (-.46,.44):
        for k in range(5): a = k*1.257+.3; c,s = math.cos(a),math.sin(a); b = R*sx; G.append(tube([b+arr([c*.03,s*.03,.24]),b+arr([c*.12,s*.12,.09]),b+arr([c*.25,s*.25,-.03])],[.085,.055,.012],"rootb",8,5,.95,seed=k))
    for p,d,s,Rr in ((R*-.26+arr([0,0,1.66]),(-.3,-.3,1),(-.7,-.7,0),.14),(R*.36+arr([0,0,1.62]),(.4,.4,.8),(.6,.6,-.4),.12),(R*.05+arr([0,0,2.0]),(.1,.1,1),(.7,.7,.0),.10)): G.append(curl(p-arr(d)*.05,d,s,Rr,.045,"rootb",4,1.5))
    for k,x in enumerate((-.18,-.02,.13,.27)): z = 1.70-abs(x-.05)*.6; G.append(tube([R*x+arr([0,0,z+.1]),R*(x+.02)+TOWARD*.05+arr([0,0,z-.2]),R*(x-.01)+TOWARD*.04+arr([0,0,z-.38-.12*(k%2)])],[.022,.016,.004],"rootd",7,4,.8))
    for k in range(6): x = r.uniform(-.4,.35); G.append(moss(R*x+arr([0,0,np.interp(x,[-.5,-.26,.1,.44],[.95,1.62,2.02,1.44])]),.10,k,n=8))
    return G+[pebble(.25,-.1,.05,3),pebble(-.18,-.26,.035,4,"stone2")]
def R1_():
    G=[]; R=RIGHT; F=TOWARD; Z=arr([0,0,1.])
    G.append(lathe([(0,0),(.30,0),(.24,.12),(.17,.35),(.17,.62),(.24,.86),(.22,1.02),(0,1.05)],"rootb",18,.10,3,3))
    for k in range(7): a=k*.9; c,s=math.cos(a),math.sin(a); G.append(tube([(c*.14,s*.14,1.0),(math.cos(a+.5)*.17,math.sin(a+.5)*.17,.6),(math.cos(a+.9)*.22,math.sin(a+.9)*.22,.25),(math.cos(a+1.1)*.50,math.sin(a+1.1)*.50,-.03)],[.07,.06,.06,.012],"rootb",9,6,1.,wobble=.12,seed=k))
    for x,y,h,lean,w in ((-.20,.02,1.80,-.34,.075),(-.07,-.03,2.12,-.12,.080),(.08,-.03,2.18,.10,.080),(.21,.02,1.92,.32,.070)):       # fingers
        b = R*x*.9+Z*.92; q = [b, b+R*lean*.45+Z*(h-.92)*.45-F*.06, b+R*lean*.95+Z*(h-.92)*.82+F*.02, b+R*lean*1.0+Z*(h-.92)*1.0+F*.20, b+R*lean*.85+Z*(h-.92)*.90+F*.36]; G.append(tube(q,[w,w*.95,w*.82,w*.55,.006],"rootb",10,6,1.05,wobble=.16,seed=int(h*99)))
        for i in (1,2): G.append(ball((w*1.15,w*1.15,w*.8),"rootb",12,8,.12,i,.8).x(q[i]))
    b = R*.24+Z*.72; G.append(tube([b,b+R*.22+Z*.12+F*.04,b+R*.36+Z*.36+F*.10,b+R*.28+Z*.56+F*.22],[.085,.070,.055,.006],"rootb",10,6,1.05,wobble=.14))      # thumb
    return G+[moss((.30*math.cos(k*1.4),.30*math.sin(k*1.4),.04),.10,k,n=8) for k in range(4)]+[pebble(.3,-.3,.05,3)]
def slab(prof, H, th, m="grave"):
    """upright slab, front +X; prof = half widths from bottom to top"""
    n = len(prof); g = sheet(lambda U,V:(0*U,(V*2-1)*np.interp(U,np.linspace(0,1,n),prof),U*H),m,46,11,th); return g
def fp_(x): return lambda y,z: (x,y,z)
def GR0():
    pr = [.27]*3+[.265]*7+[.33,.335,.33,.30,.27,.25,.24,.235,.22,.19,.14,.06]; G=[slab(pr,1.08,.17).rough(.008,8,2).x((0,0,.20)), box((.40,.80,.13),"grave",.03,.010,3).x((0,0,.06)), box((.30,.68,.12),"grave",.03,.010,4).x((0,0,.17))]; f=fp_(.098)
    G += [tube([f(.27*math.cos(a),1.02+.17*math.sin(a)) for a in np.linspace(.05,3.09,10)],.020,"grave",7,3,.8)]
    G += [ball((.045,.085,.080),"bone",16,10,.04,2,.8).x((.095,0,.98)), ball((.04,.050,.040),"bone",12,8,.04,2,.7).x((.105,0,.905))]+[ball((.012,.024,.026),"carve",9,7,0,ink=0).x((.140,s*.034,.98)) for s in (1,-1)]+[ball((.010,.008,.012),"carve",7,5,0,ink=0).x((.146,0,.940))]+[stroke([(.147,y,.918),(.147,y,.892)],.003,1) for y in (-.022,-.008,.008,.022)]
    for s in (1,-1):
        for k in range(3): G.append(leaf(.19-.035*k,.036,"grave",.25,.3,.018,[.4,.9,1,.8,.3],8,5,ink=.8).x(m=M((.094,s*.07,.965-.035*k))@M(rot=(0,0,90*s))@M(rot=(90*s,0,0))@M(rot=(0,0,(18-22*k)*s))))
    for z,w in ((.80,.17),(.73,.12),(.66,.18),(.59,.15),(.45,.10)): G.append(stroke([f(y,z+.006*math.sin(y*40)) for y in np.linspace(-w,w,7)],.0085,2,"carve"))
    G += [tube([(.09,.20,1.27),(.10,.13,1.14),(.10,.19,1.0),(.10,.12,.86)],[.007,.010,.009,.003],"hole",6,3,0.)]
    G += [moss((.0,-.20,1.20),.10,5,up=(0,-.5,1)), moss((.15,.24,.23),.09,6), moss((.17,-.27,.13),.10,7), moss((.02,.33,.79),.06,8)]; return [g.x(rot=(4,-6,0)) for g in G]
def GR1():
    G=[box((.46,.72,.14),"grave",.03,.012,1).x((0,0,.06)), box((.36,.56,.13),"grave",.03,.012,2).x((0,0,.185)), slab([.17,.145,.13,.115,.11,.105,.105,.12,.145],1.06,.16).rough(.006,8,2).x((0,0,.24))]
    G += [slab([.145,.115,.105,.115,.145],.74,.16).rough(.006,8,3).x(m=M((0,-.37,1.0))@M(rot=(-90,0,0)))]; f=lambda y,z:(.095,y,z)
    G += [tube([(0,.265*math.cos(a),1.0+.265*math.sin(a)) for a in np.linspace(0,2*math.pi,17)[:-1]],.050,"grave",9,3,1.,closed=True), ball((.05,.075,.075),"grave",12,8,.03,2,.9).x((.075,0,1.0))]
    G += [tube([f(s*.040*math.sin(z*24),z) for z in np.linspace(.34,.88,16)],.012,"carve",6,2,0.) for s in (1,-1)]+[tube([f(y,1.0+s*.028*math.sin(abs(y)*40)) for y in np.linspace(q*.10,q*.33,8)],.010,"carve",6,2,0.) for q in (1,-1) for s in (1,-1)]
    iv = [(.18,-.26,.05),(.19,-.14,.26),(.11,-.10,.46),(.11,.08,.62),(.10,.06,.80),(.10,-.12,.92),(.08,-.26,1.08),(.02,-.33,1.14)]; G.append(tube(iv,[.022,.020,.018,.016,.014,.012,.010,.005],"vine",7,5,.9)); q = spline(iv,4)
    G += [leaf(.135,.056,"vlf",.2,.4,.010,[.5,1,.85,.9,.5,.05],8,5,.15,k,ink=.7).x(q[k],(0,-40+20*(k%3),(-1)**k*70)) for k in range(2,len(q),3)]+[moss((.18,.26,.13),.10,3), moss((.0,.0,1.29),.07,4)]; return [g.x(rot=(-7,-4,0)) for g in G]
def ROCK():
    G=[ball((.60,.52,.72),"stone",40,26,.02,4,1.1,fn=facet(12,13,.50,.80)).x((-.02,.02,.42),(6,10,20)), ball((.32,.27,.34),"stone2",28,18,.02,7,1.,fn=facet(8,11,.5,.8)).x((-.22,-.36,.14),(10,0,40)), ball((.17,.14,.15),"stone",20,12,.02,9,.9,fn=facet(3,9,.5,.8)).x((.40,.30,.06))]
    G += [moss((-.04,.05,.90),.26,3,n=24), moss((-.24,-.38,.36),.12,5,n=10), moss((.16,-.38,.02),.12,8,n=9), moss((.40,.02,.60),.08,9,n=7,up=(1,0,.7))]
    G += [stroke([(.24,-.32,.74),(.31,-.30,.62),(.29,-.33,.52),(.35,-.30,.40)],.008)]+[shroom(-.02,-.10,.20).x((0,0,.86)),shroom(-.12,-.16,.13).x((0,0,.82)),shroom(.10,-.10,.10).x((0,0,.84))]; return G
def ROCK1():          # two that lean on each other, split by frost
    G=[ball((.44,.40,.56),"stone",34,22,.02,11,1.1,fn=facet(21,13,.50,.80)).x((-.10,.18,.32),(14,-6,-30)), ball((.36,.34,.42),"stone2",30,20,.02,12,1.05,fn=facet(34,12,.5,.8)).x((.10,-.30,.22),(-16,8,55)), ball((.16,.14,.12),"stone",18,12,.02,13,.9,fn=facet(5,9,.5,.8)).x((.46,.10,.05)), ball((.10,.09,.08),"stone2",14,10,.02,14,.8,fn=facet(6,9,.5,.8)).x((.42,-.52,.03))]
    G += [moss((-.12,.20,.76),.17,3,n=14), moss((.10,-.32,.56),.13,5,n=10), moss((.16,.02,.10),.14,8,n=10), moss((-.10,-.10,.44),.10,9,n=8)]
    return G+[tube([(.42,.02,.01),(.34,-.03,.22),(.22,.05,.40),(.24,-.06,.58)],[.020,.017,.013,.004],"vine",7,5,.85)]+[leaf(.13,.055,"vlf",.2,.4,.010,[.5,1,.85,.9,.5,.05],8,5,.15,k,ink=.7).x(p,(0,-30,a)) for k,(p,a) in enumerate((((.36,-.02,.18),-40),((.24,.04,.38),40),((.25,-.05,.56),-70)))]
def ROCK2():          # low and broad, with a puddle's worth of moss in its lap
    G=[ball((.74,.60,.40),"stone",42,22,.02,15,1.1,fn=facet(47,14,.48,.78)).x((0,.02,.18),(4,-5,-20)), ball((.30,.26,.40),"stone2",26,18,.02,16,1.,fn=facet(52,11,.5,.8)).x((-.34,.30,.32),(-8,10,15)), ball((.19,.16,.14),"stone2",20,12,.02,17,.9,fn=facet(7,9,.5,.8)).x((.34,-.48,.05),(0,0,30))]
    G += [moss((.06,-.02,.50),.24,4,n=20), moss((-.34,.32,.69),.10,6,n=8), moss((.52,.16,.12),.13,7,n=9), stroke([(.44,-.24,.40),(.52,-.18,.30),(.49,-.22,.20)],.008)]
    return G+[tube([(.04,.08,.50),(.05,.10,.62)],[.022,.018],"stalk",8,2,.8),lathe([(.012,.0),(.085,.0),(.090,.02),(.06,.06),(0,.075)],"rotc",14,.03,3,2).x((.05,.10,.60)),tube([(.12,-.06,.50),(.13,-.07,.57)],[.016,.013],"stalk",8,2,.8),lathe([(.010,.0),(.058,.0),(.062,.014),(.04,.042),(0,.052)],"rotc",14,.03,4,2).x((.13,-.07,.555)),dryl_((.62,-.12,.03))]
def ROCK3():          # a broad slab cracked right through, one half slipped forward
    G=[ball((.34,.62,.54),"stone",38,24,.02,18,1.1,fn=facet(63,12,.50,.78)).x((-.20,.14,.30),(-10,-14,18)), ball((.30,.42,.34),"stone2",30,20,.02,19,1.05,fn=facet(71,12,.5,.8)).x((.26,-.26,.16),(16,12,-24)), ball((.15,.19,.10),"stone",18,12,.02,20,.9,fn=facet(75,9,.5,.8)).x((.40,.44,.04),(0,0,20))]
    G += [moss((-.16,.40,.66),.17,3,n=15), moss((.20,-.40,.42),.12,5,n=10), moss((.10,.14,.10),.15,8,n=12)]
    return G+[tube([(.02,-.02,.44),(.06,.02,.60),(.02,.09,.70)],[.014,.011,.004],"vine",7,4,.8),leaf(.13,.055,"vlf",.2,.4,.010,nu=8,nv=5,ink=.7).x((.06,.03,.61),(0,-20,60)),leaf(.10,.045,"vlf",.2,.4,.010,nu=8,nv=5,ink=.7).x((.05,.0,.55),(0,-20,-70))]
def dryl_(p): return leaf(.17,.07,"lf",.3,.5,.010,[.08,.6,.95,1,.8,.45,.05],10,7,.2,3).x(p,(6,-4,40))
def STONE():
    G=[slab([.30,.31,.30,.285,.27,.26,.25,.235,.20,.13],1.66,.30,"stone").rough(.030,4,3).x((0,0,-.02),(0,-3,2))]; f = lambda y,z:(.185-.012*z,y,z)
    lidp = lambda s,z0,h,w=.17: [f(y,z0+s*h*(1-(y/w)**2)) for y in np.linspace(-w,w,11)]
    G += [tube(lidp(1,1.10,.085),[.008]+[.021]*9+[.008],"carve",8,2,0.), tube(lidp(-1,1.10,.055),[.008]+[.027]*9+[.008],"carve",8,2,0.), tube(lidp(1,1.17,.095,.20),[.004]+[.011]*9+[.004],"carve",7,2,0.)]
    G += [tube([f(y,1.10-.055*(1-(y/.17)**2)),f(y*1.18,1.0-.055*(1-(y/.17)**2)-.02)],[.013,.004],"carve",6,1,0.) for y in (-.13,-.08,-.028,.028,.08,.13)]
    G += [tube([f(.03,.95),f(.035,.80),f(.02,.68)],[.010,.012,.007],"carve",6,3,0.), tube([f(.02,.655),f(.0,.60),f(.02,.565),f(.04,.60),f(.02,.655)],.009,"carve",6,3,0.)]
    G += [tube([f(.05*(1-t)*math.cos(t*13)-.0,.36+.10*(1-t*.8)*math.sin(t*13)) for t in np.linspace(0,1,18)],.010,"carve",6,2,0.)]+[stroke([f(-.16,z),f(-.10,z+.03)],.008,1,"carve") for z in (.50,.44,.30)]+[stroke([f(.13,z),f(.19,z+.02)],.008,1,"carve") for z in (.52,.42,.26)]
    G += [moss((-.06,.0,1.64),.17,3,n=16), moss((.10,-.23,1.30),.08,4,n=8,up=(.5,-1,.6)), moss((.16,.24,.02),.15,5,n=12), moss((.10,-.30,.30),.08,6,n=7,up=(.6,-1,.4)), pebble(.30,-.16,.06,4,"stone2"), pebble(.24,-.28,.035,5)]; return G
# ------------------------------------------------------------------ fences
def rail(ax):
    P = (lambda a,o,z:(a,o,z)) if ax=="x" else (lambda a,o,z:(o,a,z)); G=[]; r = np.random.RandomState(4 if ax=="x" else 9)
    for z in (.16,.50): G.append(tube([P(-.515,0,z),P(-.2,.008,z-.008),P(.15,-.006,z+.008),P(.515,0,z)],.019,"iron",8,4,.8,flat=.8))
    for k in range(5):
        a = -.4+.2*k; b = r.uniform(-.03,.03); h = .66+r.uniform(-.03,.03); G.append(tube([P(a,0,-.02),P(a+b*.3,.005,.3),P(a+b,0,h)],.0165,"iron",8,3,.85)); G.append(lathe([(0,0),(.020,.004),(.022,.012),(.014,.02),(.036,.05),(.027,.078),(0,.14)],"iron",10,.03,ink=.8).x(P(a+b,0,h-.01)))
        if k<4: G.append(tube([P(a+.1+.045*math.cos(t),.0,.50+.065+.045*math.sin(t)) for t in np.linspace(-1.2,4.4,9)],.009,"iron",6,2,.6))
    G.append(tube([P(-.3,.03,0),P(-.24,-.03,.16),P(-.17,.03,.30),P(-.21,-.03,.44),P(-.12,.03,.52)],[.014,.013,.011,.009,.004],"vine",7,4,.8)); G += [leaf(.09,.036,"lf2" if k%2 else "vlf",.2,.4,.010,nu=8,nv=5,ink=.7).x(P(-.24+.05*k,-.03,.14+.12*k),(0,-20,k*110)) for k in range(4)]; return G
def post():
    G=[box((.20,.20,.62),"stone",.03,.012,3).x((0,0,.32)), box((.27,.27,.09),"stone2",.025,.010,4).x((0,0,.05)), box((.27,.27,.07),"stone2",.025,.008,5).x((0,0,.66)), box((.19,.19,.06),"stone",.02,.006,6).x((0,0,.72)), ball((.095,.095,.10),"stone",16,10,.05,7).x((0,0,.84))]
    return G+[moss((-.03,-.02,.93),.06,3,n=6), moss((.12,-.08,.08),.07,4,n=6), stroke([(.104,-.03,.52),(.108,.02,.42),(.106,-.02,.34)],.005)]
# ------------------------------------------------------------------ harvestable plants
def PR():
    r = np.random.RandomState(3); G=[]
    for x,y,h,rc in ((.0,.05,.42,.21),(.20,-.12,.28,.155),(-.17,-.15,.24,.135),(.05,-.28,.15,.095),(.24,.16,.18,.10),(-.22,.14,.17,.10)): G.append(toadstool(h,rc,rc*.27,"rot","rotc",int(h*99),.75,6,skirt=False).d(bend(x*.25,y*.25,1.5,h)).x((x,y,0)))
    return G+[ball((.36,.36,.05),"mound",22,8,.14,3,.8).x((0,0,.0))]+[ball((.03,.03,.022),"rotc",8,6,.1,k,.6).x((.33*math.cos(k*1.1),.33*math.sin(k*1.1),.015)) for k in range(5)]
def PB():
    r = np.random.RandomState(5); G=[ball((.30,.30,.05),"mound",22,8,.14,3,.8)]
    for k in range(8):
        a = k*.785+r.uniform(-.2,.2); L = r.uniform(.24,.36); h = r.uniform(.26,.50); c,s = math.cos(a),math.sin(a); q=[(c*.04,s*.04,0),(c*L*.5,s*L*.5,h*.75),(c*L,s*L,h)]; G.append(tube(q,[.026,.021,.012],"briar",8,5,.95,wobble=.12,seed=k)); qq = spline(q,6)
        for j in (3,6,9): d = arr([r.uniform(-1,1),r.uniform(-1,1),.4]); d/=np.linalg.norm(d); G.append(tube([qq[j],qq[j]+d*.055],[.012,.0015],"thorn",6,1,.6))
        G += [leaf(.13,.05,"vlf",-.3,.4,.010,jag=.15,seed=k+j,nu=9,nv=5,ink=.7).x(qq[j],(0,r.uniform(-20,30),r.uniform(0,360))) for j in (4,8)]
        if k%2==0 or k==3: G += [leaf(.115,.050,"flower",.55,.4,.010,[.45,.9,1,.85,.4,.05],8,5,ink=.75,seed=j).x(q[2],(0,-18,j*60+k*20)) for j in range(6)]+[leaf(.07,.035,"flower",.8,.4,.010,[.45,.9,1,.7,.1],7,5,ink=.7).x(arr(q[2])+arr([0,0,.012]),(0,-45,j*72)) for j in range(5)]+[ball(.024,"fcore",8,6,.1,ink=.5).x(arr(q[2])+arr([0,0,.03]))]
    return G+[leaf(.13,.056,"flower",.6,.4,.010,[.45,.9,1,.85,.4,.05],8,5,ink=.75).x((0,0,.52),(0,-20,j*60)) for j in range(6)]+[ball(.03,"fcore",8,6,.1,ink=.5).x((0,0,.545)), tube([(0,0,0),(0,0,.5)],.022,"briar",8,1,.9)]
def snail(R, seed=0):
    """snail shell on its edge, spiral facing +X"""
    q = [(R*.50*(1-.55*abs(u-.0)/1.1)+.0,R*.92*(1-u)*math.cos(u*15.5+2.2),R*.95+R*.92*(1-u)*math.sin(u*15.5+2.2)) for u in np.linspace(.0,.96,34)]
    return ball((R*.50,R,R),"shell",24,16,.03,seed,1.).x((0,0,R*.95))+tube([(a+R*.10,b,c) for a,b,c in q],[R*.05]*34,"inkline",6,1,0.)+ball((R*.34,R*.40,R*.30),"tuber",12,8,.06,seed,.9).x((R*.06,R*.85,R*.22))
def PW():
    r = np.random.RandomState(8); G=[ball((.36,.34,.17),"mound",24,10,.16,3,.9).x((0,0,.02))]
    for x,y,z,L,a,t in ((.05,-.02,.17,.20,20,-35),(-.14,.08,.16,.18,150,-25),(.16,.16,.10,.16,60,-10),(.24,-.14,.05,.17,-40,0),(-.08,-.22,.08,.17,-100,-10),(-.26,-.08,.05,.14,190,0)): G.append(ball((L*.72,L*.40,L*.40),"tuber",16,10,.14,int(L*999),.95).x((x,y,z+.05),(0,t,a))); G += [stroke([(x+.05*math.cos(b),y+.05*math.sin(b),z+.05+L*.38),(x+.07*math.cos(b),y+.07*math.sin(b),z+.05+L*.36)],.004,1) for b in (0,2)]
    G += [snail(.17).x((.22,-.26,.0),(0,-10,-38)), snail(.12).x((-.14,-.36,.0),(0,-10,-75)), snail(.115).x((.06,.02,.26),(0,-12,-30))]
    return G+[tube([(.04,.0,.24),(.02,.03,.42),(-.05,.07,.54)],[.020,.015,.012],"vine",7,4,.85)]+[leaf(.18,.065,"vlf",-.4,.4,.010,jag=.12,seed=k,nu=10,nv=5).x((-.02+.02*k,.05-.02*k,.52-.05*k),(0,-20,k*120+40)) for k in range(3)]
LIST = {"tree_litter0":(lambda:tree(0),0,.45),"tree_litter1":(lambda:tree(1),0,.45),"tree_fungal0":(T0,1,.42),"tree_fungal1":(T1,1,.42),"tree_garden0":(G0,0,.62),"tree_garden1":(G1,0,.32),"tree_roots0":(R0_,0,.55),"tree_roots1":(R1_,0,.42),
 "tree_grave0":(GR0,2,.42),"tree_grave1":(GR1,3,.42),"rock":(ROCK,0,.50),"rock1":(ROCK1,0,.52),"rock2":(ROCK2,0,.60),"rock3":(ROCK3,0,.56),"stone":(STONE,1,.40),"fence_x":(lambda:rail("x"),0,0),"fence_y":(lambda:rail("y"),0,0),"fence_post":(post,0,.18),"plant_rotten":(PR,0,.38),"plant_bloom":(PB,0,.36),"plant_burrow":(PW,0,.40)}
ROT = {0:np.eye(4),1:FACE,2:M(rot=(0,0,-78)),3:M(rot=(0,0,-62))}
if __name__ == "__main__":
    want = args() or list(LIST); bank(); family(); out=[]
    for n in want:
        fn,rot,bl = LIST[n]; G = fn(); a = render_prop(n,[(gsum(G),ROT[rot])],460,480,410,bl); out.append(a)
        if n.startswith("tree_grave"): J = json.load(open(os.path.join(ART,"sprites.json")))["props"][n]; manifest("props","headstone"+n[-1],J)
    contact(out, os.path.join(TMP,"scenery.png"), 6, (310,400) if any(a.shape[0]>250 for a in out) else (220,220))
