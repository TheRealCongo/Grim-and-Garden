"""The Greenhouse of the title screen: a room built and lit with the props of the game.
blender --background --factory-startup --python room.py -- <folder> [samples] [passes]
Passes, 2560 x 1440: look (ink and colour), light (lamps and moon on white), both also with bare hooks (look0, light0), which (a grey
of its own for each thing). room_light.py puts them together into ui/pictures/x_room_*.png.
Here r = right on the screen, t = towards the viewer, z = up; the props face the viewer as they are."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("GG_SCALE", "2"); sys.dont_write_bytecode = True
import gerald as ge, gg
from relics import *
from world4 import *
for mod in list(sys.modules.values()):          # each colour bank wipes the scene first; here they share one
    if mod is not gg and getattr(mod,"setup",None) is gg.setup: mod.setup = lambda *a: None
setup = gg.setup; bank3(); bank_w2(); bank_w4()
OUT = args()[0]; SAMPLES = int(args()[1]) if len(args()) > 1 else 24; PASSES = args()[2].split(",") if len(args()) > 2 else ["look","light","which"]

# ---------------------------------------------------------------- colours of the house
mat("frame","#7f978c","#56695f",var=.6,ns=2.2,hatch=.3,spots=("#8a5a42",3.2,.66)); mat("framed","#667d76","#465650",var=.6,ns=2.5,hatch=.35,spots=("#7d523e",3.,.64))
mat("bri","#96655a","#6b454a",var=.6,ns=3,hatch=.35); mat("brj","#7f5660","#583c48",var=.6,ns=3,hatch=.35); mat("sill","#a39a8c","#746c72",var=.55,ns=2.5,hatch=.35)
mat("fla","#8f8487","#665d6b",var=.6,ns=1.8,hatch=.3); mat("flb","#9b8a7c","#6f6063",var=.6,ns=1.8,hatch=.3); mat("flc","#7b7a78","#58565f",var=.6,ns=1.8,hatch=.3); mat("dirt","#4a3a3c","#33272c",var=.6,ns=4,hatch=.3)
mat("ben","#a67a52","#6f4c3a",var=.6,ns=3,hatch=.35,stripe=(5,.10,"#5d3f33")); mat("bend","#7f5a42","#553b34",var=.6,ns=3,hatch=.4)
mat("war","#8a4f4e","#5a3340",var=.6,ns=2.6,hatch=.35,gloss=.12); mat("wart2","#6d3f46","#47293a",var=.6,ns=2.6,hatch=.35); mat("wari","#2c1e2b","#1f151f",hatch=0,edge=0)
mat("lea","#8c3f3f","#5c2a35",var=.55,ns=4,gloss=.2); mat("pag","#eadbb4","#c9b283",var=.5,ns=3,hatch=.12); mat("gol","#dcae4a","#9c7030",var=.45,gloss=.6,hatch=.1,ns=5)
mat("gla","#b9cdbf","#8fa89f",var=.5,ns=3,hatch=.08,gloss=.6); mat("glo","#ffd98a","#ffb84e",emit=1.,hatch=0,edge=.2,var=.5,tn=0); mat("vin","#6f8450","#4a5d3b",var=.6,ns=5); mat("rug","#8a4450","#5e2f42",var=.6,ns=3,hatch=.3); mat("rug2","#c39a55","#8f6c3c",var=.6,ns=3,hatch=.25)
mat("can","#7f9aa0","#566d78",var=.6,ns=3,gloss=.25,spots=("#8a5a42",4.,.62)); mat("sl0","#a04526","#74301f",var=.5,ns=4); mat("sl1","#80577a","#5a3c58",var=.5,ns=4); mat("slx","#c9b387","#a38c66",var=.5,ns=4)
mat("shd","#647f8c","#46586a",var=.65,ns=3,hatch=.35,stripe=(5,.10,"#3b4757"),spots=("#8d7458",3.5,.68)); mat("shd2","#587280","#3e4f61",var=.65,ns=3,hatch=.35,stripe=(5,.10,"#364250"),spots=("#8d7458",3.5,.66)); mat("shw","#8d7762","#604e49",var=.6,ns=3,hatch=.35,stripe=(5,.10,"#50403d")); mat("shw2","#7c6857","#544541",var=.6,ns=3,hatch=.35,stripe=(5,.10,"#463836")); mat("shr","#725a6c","#4e3c4e",var=.6,ns=3,hatch=.35); mat("rkr","#b0564a","#7c3a3a",var=.7,ns=5)
flat("hole2","#120c13"); mat("vinyl","#2b2430","#1f1922",gloss=.5,hatch=0,var=.4)

W, H, D, EYE, HOR = 1280, 720, 12., 3.8, 230          # 100 pixels a unit at t = 0; the horizon lies at HOR
TB, RW, SILL = -3.6, 7.0, .74
R_ = np.random.RandomState(7); G = {}
def put(name, geos, r=0., t=0., z=0., rot=(0,0,0), sc=1.):
    G.setdefault(name, []).append((gsum(geos if isinstance(geos,list) else [geos]), M((t,r,z),rot,sc)))
def plank(w,h,d,m,seed=0,b=.03,wb=.012): return box((d,w,h),m,b,wb,seed)
def pt(r,t,z): return (t,r,z)
top_ = lambda r: 3.55+2.75*math.sqrt(max(0,1-(r/RW)**2))+.42*math.exp(-(r/.75)**2)

# ---------------------------------------------------------------- the house itself
def shell():
    t = TB+.1; k = 0
    while t < 2.8:          # flagstones, none of them level
        d = R_.uniform(.62,.86); r = -RW-.6+R_.uniform(-.5,0)
        while r < RW+.8:
            w = R_.uniform(.75,1.35); put("floor",box((d-.045,w-.045,.14),("fla","flb","flc","fla")[R_.randint(4)],.045,.02,k),r+w/2,t+d/2,-.07+R_.uniform(-.012,.018),(R_.uniform(-1,1),R_.uniform(-1,1),R_.uniform(-.8,.8))); r += w; k += 1
        t += d
    put("floor",box((8,16,.05),"dirt",.01),0,-.4,-.15)
    for i in range(46):          # moss lives in the joints
        a = R_.uniform(-6.8,6.8); b = R_.uniform(TB+.1,1.9) if abs(a) > 5.6 else (R_.uniform(TB+.1,TB+.6) if R_.rand() < .6 else R_.uniform(-.4,1.9)); put("floor",moss((0,0,0),R_.uniform(.07,.16),i,n=8),a,b,0)
    for i in range(20): put("floor",dryleaf(0,0,R_.uniform(0,360),R_.uniform(.16,.28),("lf","lf2","lf3","dry")[i%4],i),R_.uniform(-6.2,6.2),R_.uniform(-1.8,1.7),.02)
    for row in range(4):          # the low wall
        r = -RW-(.22 if row%2 else 0)
        while r < RW: put("wall",box((.30,.41,.155),("bri","brj","bri")[R_.randint(3)],.03,.012,k),r+.21,TB,.085+row*.166,(R_.uniform(-1.5,1.5),0,R_.uniform(-1,1))); r += .43; k += 1
        for s in (1,-1):
            t = TB-(.2 if row%2 else 0)
            while t < 1.9: put("wall",box((.41,.30,.155),("bri","brj","bri")[R_.randint(3)],.03,.012,k),s*(RW+.05),t+.21,.085+row*.166,(0,R_.uniform(-1.5,1.5),R_.uniform(-1,1))); t += .43; k += 1
    put("wall",box((.46,2*RW+.3,.11),"sill",.03,.02,3),0,TB+.02,SILL)
    for s in (1,-1): put("wall",box((6.,.46,.11),"sill",.03,.02,4),s*RW,-.6,SILL)
    # the glass end: uprights below the rail, a fan above it
    RAIL = 3.55; bar = lambda p,w,m="frame": put("frame",tube(p,w,m,8,4,1.,wobble=.10,seed=len(p)))
    for i in range(-6,7): r = i*RW/6; bar([pt(r+R_.uniform(-.03,.03),TB,z) for z in (SILL,1.7,2.6,RAIL)],.075 if i%2==0 else .038,"frame" if i%2==0 else "framed")
    for z,w in ((2.15,.036),(RAIL,.075)): bar([pt(r,TB+.02,z+.03*math.sin(r*1.3)) for r in np.linspace(-RW,RW,9)],w,"framed" if w<.05 else "frame")
    for i in range(1,12):
        a = math.pi*i/12; e = None
        for q in np.linspace(.5,9,240):
            r,z = q*math.cos(a),RAIL+q*math.sin(a)
            if abs(r)>=RW or z>=top_(r): e=(r,z); break
        bar([pt(math.cos(a)*1.02,TB,RAIL+math.sin(a)*1.02),pt((e[0]+math.cos(a))/2+.03,TB,(e[1]+RAIL+math.sin(a))/2),pt(e[0],TB,e[1])],.062 if i%3==0 else .036,"frame" if i%3==0 else "framed")
    bar([pt(math.cos(a),TB+.02,RAIL+math.sin(a)) for a in np.linspace(0,math.pi,13)],.062)
    bar([pt(2.35*math.cos(a),TB+.02,RAIL+1.62*math.sin(a)) for a in np.linspace(0,math.pi,17)],.034,"framed")
    arch = lambda t,w: put("frame",tube([pt(r,t,top_(r)) for r in RW*np.sin(np.linspace(-math.pi/2,math.pi/2,31))],w,"frame",9,2,1.,wobble=.08,seed=int(t*9)+90))
    arch(TB,.11)
    for t in (-1.95,-.3): arch(t,.085)
    for a in np.linspace(-math.pi/2,math.pi/2,13): r = RW*math.sin(a); put("frame",tube([pt(r,TB,top_(r)),pt(r,-1.9,top_(r)+.02),pt(r,7.,top_(r))],.045,"framed",7,3,1.))
    for s in (1,-1):
        for t in (-1.95,-.3): put("frame",tube([pt(s*RW,t,SILL),pt(s*RW,t,2.),pt(s*RW,t,RAIL)],.075,"frame",8,3))
        put("frame",tube([pt(s*RW,TB,2.15),pt(s*RW,7.,2.15)],.036,"framed",7,3)); put("frame",tube([pt(s*RW,TB,RAIL),pt(s*RW,7.,RAIL)],.06,"frame",7,3))
        for t in (TB+.05,):          # iron curls in the corners
            put("frame",curl(pt(s*(RW-.1),t,RAIL-.55),(0,-s*.55,.8),(0,-s*.9,-.5),.34,.045,"frame",3)); put("frame",curl(pt(s*(RW-.1),t,RAIL-1.0),(0,-s*.6,.6),(0,s*.6,.6),.20,.035,"framed",4))
def growth():
    """what has come in on its own"""
    def vine(p,w,n,seed,size=.26):
        rr = np.random.RandomState(seed); q = spline(arr(p),6); g = [tube(p,list(np.linspace(w,w*.25,len(p))),"vin",7,5,.9,wobble=.12,seed=seed)]
        for i in np.linspace(2,len(q)-2,n).astype(int): L = size*rr.uniform(.7,1.2); g.append(rleaf(L,int(i),("roselv","vlf","leafo")[i%3]).x(tuple(q[i]),(rr.uniform(-20,20),rr.uniform(20,70),rr.uniform(-80,80))))
        put("green",g)
    vine([pt(-6.7,-3.3,.7),pt(-6.5,-3.3,2.),pt(-6.75,-3.3,3.2),pt(-6.0,-3.3,4.7),pt(-4.9,-3.3,5.35),pt(-3.6,-3.3,5.75),pt(-2.5,-3.3,5.9)],.055,34,1,.32)
    vine([pt(-6.0,-3.2,4.6),pt(-5.6,-3.1,4.2),pt(-5.3,-3.1,3.7),pt(-5.4,-3.1,3.2)],.03,11,2)
    vine([pt(6.8,-3.3,.7),pt(6.6,-3.3,1.9),pt(6.8,-3.3,3.4),pt(6.2,-3.3,4.6),pt(5.3,-3.3,5.2)],.05,24,3,.30)
    vine([pt(-3.4,-1.95,5.9),pt(-3.3,-1.9,5.3),pt(-3.5,-1.9,4.8)],.022,9,4,.22); vine([pt(4.6,-1.95,5.5),pt(4.7,-1.9,5.0),pt(4.5,-1.9,4.4),pt(4.65,-1.9,4.0)],.022,12,5,.22)
    for seed,p,w in ((1,[(-5.0,-5.6,1.5),(-5.35,-4.7,2.6),(-5.22,-3.85,2.92),(-4.95,-3.5,2.72),(-4.80,-3.25,2.25),(-5.10,-3.05,1.75),(-4.9,-2.6,1.2),(-4.8,-2.3,.4)],.11),(2,[(-4.92,-3.45,2.65),(-4.45,-3.3,2.50),(-4.10,-3.25,2.15),(-3.78,-3.2,2.02)],.055),
                      (5,[(3.0,-3.9,1.4),(2.75,-3.45,1.2),(2.95,-3.3,.8),(2.6,-3.1,.35),(2.8,-2.8,.05)],.07)):
        put("green",tube([pt(*q) for q in p],list(np.linspace(w,.012,len(p))),"rootb",10,6,1.,wobble=.18,seed=seed))
    for r,t,s,k in ((-6.35,-1.9,1.5,0),(6.5,-2.6,1.35,1),(3.35,-3.0,.9,2),(-3.2,-3.0,1.1,3)): put("green",[toadstool(.42,.22,.06,"glowc" if k%2 else "pur","wart",k+3,.75,6,skirt=False),toadstool(.26,.14,.045,"glowc" if k%2 else "pur","wart",k+5,.75,4,skirt=False).x((.10,.20,0))],r,t,0,sc=s)
    put("green",web(arr(pt(6.35,TB+.12,4.2)),.75,9,5,3).x(m=np.eye(4)))
def lantern(name,r,t,z,sc=1.,chain=0.):
    a = [lathe([(0,0),(.17,0),(.19,.03),(.17,.06),(.15,.07)],"irn4",16,.01),lathe([(.135,.07),(.155,.20),(.135,.36)],"glo",16,.01,ink=0),lathe([(.16,.35),(.20,.37),(.12,.47),(.05,.54),(0,.56)],"irn4",16,.01),tube([pt(-.05,0,.55),pt(-.06,0,.66),pt(.06,0,.66),pt(.05,0,.55)],.014,"irn4",6,4)]+[tube([(.15*math.cos(q),.15*math.sin(q),.06),(.175*math.cos(q),.175*math.sin(q),.21),(.15*math.cos(q),.15*math.sin(q),.37)],.014,"irn4",6,3) for q in np.arange(6)*math.pi/3+.3]
    if chain: a += [tube([(.028*math.cos(q)*(1 if i%2 else .2),.028*math.cos(q)*(.2 if i%2 else 1),.70+i*.075+.045*math.sin(q)) for q in np.linspace(0,6.283,9)[:-1]],.010,"irn4",5,2,.8,closed=True) for i in range(int(chain/.075/sc))]
    put(name,a,r,t,z,sc=sc); LAMPS.append((r,t,z+.22*sc,sc))
LAMPS = []

# ---------------------------------------------------------------- the things to press, from left to right
def bench():
    n = "bench"; r,t = -4.55,-1.25; w,d,h = 2.75,1.05,1.32
    for i in range(3): put(n,plank(w+R_.uniform(-.05,.06),.10,d/3-.02,"ben",i+1),r+R_.uniform(-.03,.03),t-d/3+i*d/3,h,(0,0,R_.uniform(-.7,.7)))
    for s in (1,-1):
        for u in (1,-1): put(n,plank(.15,h,.15,"bend",3+s+u),r+s*(w/2-.17),t+u*(d/2-.12),h/2,(0,0,0))
    put(n,plank(w-.2,.16,.06,"bend",9),r,t+d/2-.10,h-.15); put(n,plank(w-.25,.07,d-.15,"bend",10),r,t,.36)
    put(n,plank(w-.1,.72,.05,"bend",11,wb=.02),r,t-d/2+.02,h+.42); put(n,plank(w,.08,.16,"ben",12),r,t-d/2+.05,h+.82)
    # tools on the back board
    B = t-d/2+.09
    put(n,[tube([pt(0,0,.30),pt(0,0,.02)],.030,"woodg",8,2),leaf(.32,.10,"steel",.0,-.5,.02,[.35,.9,1,1,.85,.4,.05],10,7).x((0,0,.02),(0,90,0)).x(rot=(0,0,0))],r+.95,B,h+.38,(4,0,0),1.05)
    put(n,[tube([pt(-.02,0,.0),pt(.05,0,.18),pt(.10,0,.38)],[.035,.028,.006],"steel",7,3,flat=.5),tube([pt(.02,0,.0),pt(-.05,0,.18),pt(-.10,0,.38)],[.035,.028,.006],"steel",7,3,flat=.5),ring(.075,.018,"lea",0,12).x(pt(-.08,0,-.08)),ring(.075,.018,"lea",0,12).x(pt(.08,0,-.08))],r+.52,B+.02,h+.42,(6,0,0),1.05)
    # on top: pots, the jar with the seeds, the can
    T = h+.05
    put(n,pot()[:5]+[g.x((0,0,.34)) for g in gb()],r-1.05,t-.05,T,sc=1.22); put(n,pot()[:5]+[g.x((0,0,.33)) for g in gr()],r-.50,t-.18,T,sc=1.02)
    put(n,pot()[:3],r-.62,t+.30,T+.17,(0,86,200),.75); put(n,[ball((.20,.26,.07),"soilp",16,8,.2,3,.8)]+[ball(.03,"soilp",8,6,.2,k,.7).x((R_.uniform(-.2,.2),R_.uniform(-.35,.35),.02)) for k in range(9)],r-.28,t+.26,T)
    J = 1.18; R_.rand(64*3)          # the glass is a thing of its own: room_light.py puts the seeds in it
    put("jar",[lathe([(0,0),(.21,0),(.245,.03),(.25,.10),(.25,.52),(.235,.60),(.17,.68),(.165,.73)],"gla",28,.012,1)],r+.12,t+.12,T,sc=J)
    put(n,[lathe([(.0,.72),(.20,.72),(.205,.75),(.20,.85),(.19,.87),(0,.875)],"sl0",26,.012,2),sheet(lambda U,V:(np.sqrt(.285**2-((V-.5)*.32)**2)+.004,(V-.5)*.32,lerp(.25,.45,U)),"pag",7,9,.010,.8),stroke([(.17,-.17,.56),(.20,-.14,.60),(.16,-.12,.66)],.008,3,"glowc")],r+.12,t+.12,T,sc=J)
    put(n,[lathe([(0,0),(.20,0),(.215,.03),(.19,.34),(.17,.38),(.15,.37)],"can",24,.012,1),tube([(0,.17,.10),(0,.34,.20),(0,.46,.42)],[.045,.032,.026],"can",9,4),lathe([(0,0),(.025,0),(.075,.07),(0,.085)],"can",14,.01).x(m=frame_z((0,.455,.40),(0,.5,.8))),tube([(0,-.17,.34),(0,-.34,.34),(0,-.36,.16),(0,-.19,.08)],.020,"can",7,4),tube([(0,-.12,.36),(0,-.03,.50),(0,.10,.44),(0,.14,.36)],.016,"can",7,4)],r+.86,t+.05,T,(0,0,8),1.1)
    # and below it what is empty
    for k,(a,b,s) in enumerate(((-.95,.05,.95),(-.45,-.05,.85),(.85,.0,1.0))): put(n,[g for q in range(3 if k!=1 else 2) for g in [x.x((0,0,.12*q)) for x in pot()[:2]]],r+a,t+b,.40,(R_.uniform(-2,2),0,k*50),s)
    put(n,[ball((.26,.36,.30),"canvas" if "canvas" in gg._m else "ben",18,12,.08,4).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.22)],-1)),tube([(.0,.04,.26),(.0,.0,.36),(.0,.05,.46)],[.09,.05,.11],"canvas" if "canvas" in gg._m else "ben",10,3)],r+.22,t+.02,.62)
def keys():
    n = "keys"; r,t,z = -2.36,-.95,4.06; w = 1.84
    put(n,[plank(w,.30,.09,"ben",21,wb=.02)]+[tube([pt(s*(w/2-.10),0,.14),pt(s*(w/2-.12),0,.9),pt(s*(w/2-.10),0,2.4)],.017,"irn4",6,3) for s in (1,-1)]+[ball(.030,"irn4",9,7,0).x(pt(s*(w/2-.10),.05,.05)) for s in (1,-1)],r,t,z,(1.5,0,0))
    X = [-.66,-.22,.22,.66]
    for i,a in enumerate(X): put(n,[ball((.02,.05,.05),"br4",10,8,0),tube([pt(0,.03,.0),pt(0,.12,-.02),pt(0,.15,-.10),pt(0,.10,-.15),pt(0,.06,-.12)],.018,"br4",7,4)],r+a,t+.05,z-.06)
    def shaft(L=.62): return [tube([pt(0,0,0),pt(0,0,-L)],.036,"gol",9,2),lathe([(.036,0),(.062,.02),(.062,.045),(.036,.065)],"gol",14,0).x((0,0,-.10)),box((.05,.15,.055),"gol",.012).x(pt(.075,0,-L+.03)),box((.05,.11,.055),"gol",.012).x(pt(.06,0,-L+.13)),box((.05,.15,.05),"gol",.012).x(pt(.075,0,-L+.22))]
    loop = lambda: tube([pt(.07*math.sin(q),0,.29+.07*math.cos(q)) for q in np.linspace(0,6.283,11)[:-1]],.014,"rtooth",6,2,.8,closed=True)
    duke = [ball((.07,.16,.14),"gol",18,12,.02,1).x((0,0,.06))]+[tube([pt(a,0,.16),pt(a*1.35,0,.27-abs(a)*.25)],[.030,.004],"gol",7,2) for a in (-.09,-.045,0,.045,.09)]+[ball((.03,.030,.036),"inkline",10,8,0,ink=0).x((.062,s*.055,.07)) for s in (1,-1)]+[stroke([(.072,y,.005+3*y*y) for y in np.linspace(-.05,.05,5)],.010)]
    widow = [rose(.17,"gol","brs4",12,2,.8).x(m=frame_z((-.03,0,.07),(1,0,.15)))]
    morell = [lathe([(0,.20),(.07,.195),(.14,.16),(.185,.09),(.20,.02),(.19,-.005),(.06,.0),(0,.0)],"gol",26,.012,2),lathe([(.06,.02),(.055,-.05),(.075,-.10),(.05,-.12)],"gol",16,.01)]+[ball((.02,a,a*.8),"inkline",10,8,0,ink=0).x(m=frame_z((x,y,z_),(1,y*3,.6))@M(rot=(0,-60,0))) for y,z_,x,a in ((-.09,.075,.165,.028),(.0,.13,.125,.034),(.085,.10,.145,.026),(.04,.045,.186,.022),(-.03,.04,.19,.018))]
    count = [lathe([(0,.27),(.105,.265),(.115,.25),(.10,.05),(0,.05)],"gol",24,.012,2),lathe([(.10,.055),(.19,.075),(.20,.06),(.19,.04),(.10,.02),(0,.02)],"gol",26,.012),lathe([(.108,.06),(.112,.065),(.114,.115),(.108,.12)],"rtooth",24,.004)]+[tube([(.05,.075*math.sin(q),-.055+.075*math.cos(q)) for q in np.linspace(0,6.283,13)[:-1]],.018,"gol",7,2,.8,closed=True),tube([(.05,.07,-.08),(.05,.12,-.16),(.04,.10,-.25)],.007,"gol",5,3)]
    for i,(b,who,turn) in enumerate(((duke,"duke",-8),(widow,"widow",14),(morell,"morell",-6),(count,"count",9))): put("key_"+who,[g.x((0,0,-.36)) for g in b+[loop()]+[q.x((0,0,-.06)) for q in shaft()]],r+X[i],t+.16,z-.02,((-4,4,-2,3)[i],0,turn),1.12)
def dozing(k):          # a lid seen from straight ahead must be a line, or it is a socket
    g = []
    for s in (1,-1): g += [stroke([ge.fq(s*.135+y,.405+4.2*y*y,.012) for y in np.linspace(-.092,.092,9)],.013)]+[stroke([ge.fq(s*.135+y,.405+4.2*y*y,.012),ge.fq(s*.135+y*1.3,.372+4.*y*y,.010)],.008) for y in (-.06,0,.06)]+[tube([ge.fq(s*.055,.505,.012),ge.fq(s*.135,.525,.014),ge.fq(s*.215,.500,.006)],[.010,.017,.006],"lid",7,3,.8)]
    return gsum(g+[ball((.012,.030,.024),"mouth",12,8,0,ink=.7).x(ge.fq(.0,.262,.0))])
def gerald_():
    ge.face = dozing
    P = dict(face="shut",lean=(5.,6.,0.),z=.245,hat=(-.01,0.,.03),hr=(-10.,-8.,0.),R=(.40,-.33,.40),L=(.36,.28,.36),ct=(10.,-6.),wilt=0.)
    put("gerald",box((.02,.02,.02),"wari",.004,ink=0),5.95,-.7,.02)
    for g,m in ge.build(**ge.K(**P)): G["gerald"].append((g,M((-.6,5.86,.02),(0,0,-16),1.32)@m))
def wardrobe_():
    n = "wardrobe"; r,t = -.14,-1.95; w,d,h = 1.95,.85,3.15; F = t+d/2
    put(n,plank(w,h,.08,"wart2",1),r,t-d/2,.22+h/2)
    for s in (1,-1): put(n,plank(.12,h,d,"war",2+s),r+s*(w/2-.06),t,.22+h/2)
    put(n,plank(w+.16,.16,d+.14,"war",5),r,t,.26); put(n,plank(w-.1,h-.2,.05,"wari",6,ink=0) if False else box((.05,w-.2,h-.2),"wari",.01,ink=0),r,t-d/2+.08,.22+h/2)
    # a cornice that has settled, a carved moth on it
    def crown(U,V): y = (V-.5)*(w+.26); return .06+0*U, y, U*(.20+.26*np.cos((V-.5)*math.pi)**1.4+.03*np.sin(V*19))
    put(n,[sheet(crown,"war",7,25,.16,1.),box((d+.22,w+.30,.10),"war",.035,.01).x((-.40,0,.0)),box((d+.12,w+.18,.08),"wart2",.03,.01).x((-.40,0,-.08))],r,F+.02,h+.26,(-.8,0,0))
    mo = [ball((.04,.035,.12),"gol",10,8,.03).x((.0,0,.03))]+[leaf(.23,.10,"gol",.1,.2,.02,[.3,.8,1,.95,.6,.15],9,6).x(m=M(rot=(0,0,90*s))@M(rot=(90*s,0,0))@M(rot=(0,0,(28-62*j)*s))) for s in (1,-1) for j in (0,1)]
    put(n,mo,r,F+.17,h+.50,sc=1.15)
    for s in (1,-1): put(n,[lathe([(0,0),(.05,0),(.06,.05),(.09,.12),(.08,.2),(.03,.25),(.05,.30),(0,.37)],"war",14,.01)],r+s*(w/2+.02),F-.05,h+.28); put(n,[lathe([(0,-.22),(.05,-.2),(.09,-.12),(.08,0)],"wart2",14,.02)],r+s*(w/2-.02),F-.02,.20)
    def door(wd,hd,hinge):          # built from its hinge outwards
        g = [box((.07,wd,hd),"war",.02,.008,hinge+3).x((0,wd/2*hinge,0))]
        for z,hh in ((hd*.21,hd*.44),(-hd*.29,hd*.30)):
            g += [box((.03,wd*.66,hh),"wart2",.02,.006).x((.035,wd/2*hinge,z)),tube([(.055,(wd/2+a)*hinge,z+b) for a,b in ((-wd*.33,-hh/2),(wd*.33,-hh/2),(wd*.33,hh/2),(-wd*.33,hh/2))],.018,"war",6,1,.8,closed=True)]
            for q in (-.6,0,.6): g.append(stroke([(.056,(wd/2+wd*.22*q)*hinge,z-hh*.38),(.056,(wd/2+wd*.22*q+.02)*hinge,z+hh*.1),(.056,(wd/2+wd*.22*q)*hinge,z+hh*.38)],.007))
        return g+[ball((.05,.045,.05),"br4",12,9,0).x((.075,(wd-.09)*hinge,-.02)),box((.02,.09,.20),"br4",.01).x((.04,(wd-.09)*hinge,-.06))]
    wd = w/2-.05; hd = h-.30; z0 = .22+h/2+.02
    put(n,door(wd,hd,-1),r+w/2-.04,F,z0); put(n,door(wd,hd,1),r-w/2+.04,F,z0,(0,0,-52))
    # what wants out: a sleeve, a scarf, half a coat
    put(n,[sheet(lambda U,V:((.10+.05*U)*np.cos(V*6.2832)*(1+.2*np.sin(V*31)*U),(.17+.10*U)*np.sin(V*6.2832)*(1+.14*np.sin(V*44+2)*U),-U*(1.55+.07*np.sin(V*25))),"jk",14,49,.022,1.),tube([(0,-.34,.02),(.03,-.12,.12),(.03,.12,.12),(0,.34,.02)],.02,"woodg",7,3)],r-.34,F-.28,2.92)
    put(n,[tube([pt(-.10,-.25,.02),pt(.10,.12,.06),pt(.20,.20,-.36),pt(.17,.20,-.92)],[.10,.125,.12,.13],"coat" if "coat" in gg._m else "jk",13,6,wobble=.10,seed=4),lathe([(.10,0),(.135,.0),(.14,.14),(.105,.15)],"pag",16,.03).x(pt(.17,.20,-1.06)),lathe([(.120,0),(.150,.0),(.152,.10),(.12,.11)],"jk",16,.03).x(pt(.17,.20,-.96)),ball(.022,"br4",8,6,0).x(pt(.26,.31,-.91))],r+.02,F-.02,2.62)
    put(n,[sheet(lambda U,V:(.03*np.sin(U*6)+.02*np.cos(V*3),(V-.5)*.20+.05*np.sin(U*4),-1.15*U),"wst",15,5,.022,.9)]+[tube([(.03*math.sin(6),q*.022+.05*math.sin(4),-1.13),(.0,q*.026-.04,-1.25)],[.010,.004],"wst",5,1,.7) for q in (-4,-2,0,2,4)],r-.12,F+.05,1.55)
    put(n,[g.x((0,0,0),(0,0,s*14)) for s in (1,) for g in [tube([(0,0,.42),(0,0,.12),(.05,0,.06),(.24,0,.05)],[.10,.085,.10,.075],"lea",12,5),box((.36,.17,.045),"dk4",.02).x((.10,0,-.005))]],r-.30,F+.10,.40,sc=.95)
    # on the roof: a hat box, a hat
    put(n,[lathe([(0,0),(.38,0),(.38,.34),(.0,.34)],"sl1",26,.012),lathe([(0,.27),(.41,.27),(.41,.42),(0,.43)],"pag",26,.01),tube([(.41*math.cos(a),.41*math.sin(a),.30) for a in np.linspace(0,6.283,17)[:-1]],.012,"wst",6,1,.8,closed=True)],r-.50,t-.05,h+.60,(3,0,0)); put(n,ge.HAT,r+.54,t-.02,h+.56,(-8,6,20),1.3)
def ledger():
    n = "ledger"; r,t = 2.12,-.75; h = 1.52
    put(n,[lathe([(0,0),(.40,0),(.44,.05),(.40,.12),(.22,.18),(.13,.30),(.10,.50),(.15,.66),(.16,.76),(.10,.90),(.09,1.18),(.16,1.36),(.20,1.42)],"bend",22,.02,3,2),*[tube([(.30*math.cos(a),.30*math.sin(a),.14),(.44*math.cos(a),.44*math.sin(a),.10),(.52*math.cos(a),.52*math.sin(a),-.0)],[.05,.05,.06],"bend",8,3) for a in (.5,2.6,4.7,-.6,3.7)]],r,t,0)
    A = M((t+.02,r,h+.20),(0,38,0)); G[n].append((gsum([box((1.02,1.42,.09),"ben",.03,.012,4),box((.10,1.46,.17),"ben",.03,.01,5).x((.50,0,.05))]),A))
    pg = lambda s: (lambda U,V: ((U-.5)*.86,s*(.02+V*.66),.06+.13*np.sin(np.clip(V*1.15+.04,0,1)*math.pi)**.8*(1-.45*V)+.01*np.sin(U*7)))
    bk = [box((.94,1.42,.035),"lea",.012,.004).x((0,0,.065))]+[sheet(pg(s),"pag",9,17,.05,1.).x((0,0,.045+k*.022),sc=(1-.02*k,1-.02*k,1)) for s in (1,-1) for k in range(3)]
    f = lambda s,x,y: (x,s*(.02+y*.66),.045+.044+.034+.06+.13*math.sin(min(1,y*1.15+.04)*math.pi)**.8*(1-.45*y)+.01*math.sin((x/.86+.5)*7))
    for s in (1,-1):
        for i in range(8 if s<0 else 5): x = -.30+i*.078; e = R_.uniform(.62,.86) if s>0 else R_.uniform(.70,.90); bk.append(stroke([f(s,x+.004*math.sin(y*30+i),y) for y in (np.linspace(.13,e,9) if s>0 else np.linspace(e,.13,9))],.0085,2))
    bk += [tube([f(1,.14+.10*math.cos(q),.55+.14*math.sin(q)) for q in np.linspace(0,6.283,13)[:-1]],.009,"rtooth",5,2,.6,closed=True),sheet(lambda U,V:(-.40+.98*U,.02+(V-.5)*.075+.03*np.sin(U*5),.125+.05*np.sin(U*3)-.10*np.clip(U-.9,0,1)*4),"sl0",14,4,.012,.8)]
    G[n].append((gsum(bk),A@M((-.02,0,.0))))
    # a quill in its ink, and a candle that has seen a few entries
    put(n,[lathe([(0,0),(.09,0),(.10,.03),(.085,.11),(.045,.14),(.05,.18)],"vinyl",14,.02),tube([(0,0,.12),(.02,.05,.36),(-.02,.10,.66)],[.010,.011,.006],"pag",6,4),leaf(.52,.085,"boneb" if "boneb" in gg._m else "pag",.25,.2,.012,[.1,.6,.95,1,.9,.6,.1],14,7,.12,3).x(m=frame_z((0,.06,.28),(1,.1,-.1),(-.05,.12,.99)))],r+.60,t-.42,h+.62,(0,0,0),1.0)
    put(n,[box((.30,.30,.05),"bend",.02)],r+.60,t-.42,h+.60); put(n,[tube([pt(0,0,0),pt(-.16,0,-.22),pt(-.42,0,-.34)],.03,"irn4",7,3)],r+.58,t-.42,h+.58)
    for k,(m,w,a) in enumerate((("sl1",.62,6),("vel",.56,-9),("lea",.50,14))): put(n,[box((.44,w,.12),m,.03,.008,k),box((.42,w-.03,.085),"pag",.01,.0,k,ink=.5).x((.022,0,0))],r-.70,t+.28,.07+k*.125,(0,0,a))
    put(n,skull(.165).x((0,0,0)),r-.70,t+.28,.53,(0,-4,18))
def gramophone():
    n = "gramophone"; r,t = 4.22,-1.05; s = 1.98
    put(n,table(),r,t,0,(0,0,30),s); Z0 = TZ*s
    put(n,[box((.80,.92,.10),"war",.03,.008).x((0,0,.05)),box((.70,.82,.26),"war",.03,.01).x((0,0,.22)),box((.80,.92,.07),"war",.03,.008).x((0,0,.38))]+[box((.02,.28,.15),"wart2",.01).x((.355,y,.22)) for y in (-.2,.2)]+[ball((.02,.05,.05),"br4",9,7,0).x((.37,y,.22)) for y in (-.2,.2)]+[lathe([(0,0),(.36,0),(.37,.02),(.35,.035),(0,.035)],"br4",30,.004).x((.0,0,.42)),lathe([(0,0),(.335,0),(.34,.012),(.33,.022),(0,.022)],"vinyl",34,.003).x((0,0,.455),(0,7,0)),lathe([(0,0),(.115,0),(0,.006)],"sl1",20,0,ink=.5).x((0,0,.478),(0,7,0)),tube([(.0,.46,.22),(.0,.60,.22),(.0,.62,.36)],.02,"irn4",7,3),ball(.045,"gol",10,8,0).x((0,.62,.40))],r-.02,t+.02,Z0,(0,0,-14),1.0)
    # the horn: a flower as much as a horn
    axis = arr([.86,-.50,.34]); axis /= np.linalg.norm(axis); base = arr([-.30,.10,.95])
    def horn(U,V):
        a = V*6.2832; q = .045+.09*U+.50*U**3.2; q = q*(1+.075*U**3*np.cos(a*8)); return q*np.cos(a),q*np.sin(a),U*.98-.10*U**6*(1+.6*np.cos(a*8))
    h = sheet(horn,"gol",17,97,.028,1.,back="thv"); h = Geo(h.v,h.f[:, ::-1],h.m,h.st,h.ink,h.tc) if False else h
    G[n].append((h,M((t,r,Z0))@M(rot=(0,0,-6))@frame_z(base,axis)))
    G[n].append((gsum([tube([(-.28,.24,.40),(-.36,.24,.70),(-.38,.18,.90),tuple(base+axis*.04)],[.045,.045,.045,.050],"gol",11,6),tube([(-.36,.24,.62),(-.20,.20,.62),(.05,.06,.56),(.12,.02,.52)],[.030,.026,.024,.022],"br4",8,5),ball((.055,.055,.04),"br4",11,8,0).x((.12,.02,.50))]),M((t,r,Z0),(0,0,-6))))
    # the house record, and sleeves that do not tell whose they are: the card over the horn does
    put(n,[box((.42,1.62,.09),"bend",.02,.01).x((0,0,.05)),box((.05,1.64,.27),"bend",.02,.01).x((.20,0,.18))]+[box((.42,.05,.34),"bend",.02,.01).x((0,s_*.80,.20)) for s_ in (1,-1)],r+.02,t+1.22,0,(0,0,2))
    for k,(m,a) in enumerate((("sl0",-.56),("slx",-.18),("sl1",.18),("slx",.56))): put(n,[box((.035,.52,.58),m,.012,.006,k)]+([lathe([(0,0),(.20,0),(0,.006)],"vinyl",24,0,ink=.7).x(m=M((.020,0,.02),(0,90,0))),lathe([(0,0),(.075,0),(0,.006)],"gol",16,0,ink=.5).x(m=M((.040,0,.02),(0,90,0)))] if k<1 else []),r+a+.02,t+1.16+.012*k*(1 if k%2 else -1)+.03*k,.46+.03*(k%2),((-5,4,-3,6)[k],-9,0))
def shed():
    """a lean-to for the tools, narrow, between the bench and the wardrobe. It is ajar, and something with teeth looks out"""
    n = "shed"; r,t = -2.25,-1.95; w,h = 1.46,2.16; dw,dh = .96,1.90
    for s,m in ((1,"shw"),(-1,"shw2")): put(n,plank((w-dw)/2+.02,h,.09,m,40+s,wb=.02),r+s*(w+dw)/4,t,h/2,(0,0,0))
    put(n,plank(w,h-dh,.09,"shw",43,wb=.02),r,t,(h+dh)/2); put(n,box((.05,dw+.1,dh),"wari",.01,ink=0),r,t-.42,dh/2)
    for s in (1,-1): put(n,box((1.2,.06,h),"shw2",.02,.01,44).x((-.62,0,0)),r+s*(w/2-.03),t,h/2); put(n,plank(.11,dh+.02,.15,"ben",45+s,wb=.02),r+s*(dw/2+.03),t+.05,dh/2,(0,0,0))
    put(n,plank(dw+.34,.13,.17,"ben",47,wb=.02),r+.01,t+.06,dh+.06,(-1.6,0,0))
    for i in range(3):          # a roof of boards, each lying on the one before it
        z = 2.20+i*.115; put(n,plank(w+.26+.03*math.sin(i*4),.06,.46,"shr",50+i,wb=.02),r+.02*math.cos(i*3),t+.16-i*.40,z,((-1.2,.8,-.6)[i],0,(.8,-1.,.5)[i]))
        G[n][-1] = (G[n][-1][0],G[n][-1][1]@M(rot=(0,-15,0)))
    d = [box((.075,dw/4-.012,dh-.05+.03*math.sin(k*5)),("shd","shd2","shd","shd2")[k],.014,.012,60+k).x((0,dw/4*(k+.5),.02*math.cos(k*3))) for k in range(4)]
    for z in (-.62,.60): d += [box((.03,dw*.80,.085),"irn4",.014,.012,65).x((.05,dw*.42,z)),ball((.02,.055,.055),"irn4",10,8,.02).x((.05,dw*.84,z))]+[ball(.017,"br4",7,5,0,ink=.6).x((.072,dw*q,z)) for q in (.12,.38,.64)]
    # the handle is a trowel nobody has missed
    d += [leaf(.22,.085,"steel",.0,-.3,.02,[.55,.95,1,.9,.7,.4,.05],10,7).x(m=M((.085,dw-.13,-.02),(0,90,0))),tube([(.085,dw-.13,-.02),(.13,dw-.13,.03),(.10,dw-.13,.09)],[.013,.014,.013],"steel",7,3),lathe([(.0,-.0),(.026,.005),(.03,.05),(.022,.11),(.030,.17),(0,.185)],"sl0",12,.02).x((.10,dw-.13,.08))]
    put(n,d,r-dw/2+.02,t+.09,dh/2+.02,(0,0,-52))
    # it leans in the gap
    rk = [tube([(0,0,0),(.0,.01,.8),(0,0,1.50)],.024,"woodg",8,3),box((.06,.44,.07),"rkr",.012,.004,3).x((0,0,1.52))]+[tube([(.02,(k-3)*.066,1.52),(.09,(k-3)*.066,1.515),(.155,(k-3)*.066+.006,1.48)],[.014,.013,.004],"steel",7,3,.8) for k in range(7)]
    put(n,rk,r+.21,t-.14,.03,(-3,4,4))
def corner():          # nothing to press
    put("quiet",[x.x((0,0,.12*q)) for q in range(2) for x in pot()[:2]],5.05,-2.35,.0,(0,0,60),1.05)
def soft():
    def rg(U,V): a = V*6.2832; return 1.02*U*np.sin(a)*(1+.03*np.sin(a*5)),2.15*U*np.cos(a)*(1+.03*np.sin(a*7)),.045+.012*np.sin(U*9+a*2)
    put("floor",sheet(rg,"rug",9,49,.03,1.),-.35,.05,0)
    put("floor",lathe([(0,0),(.42,0),(.40,.02),(0,.022)],"rug2",28,.02),-.35,.05,.062,sc=1.); put("floor",lathe([(0,0),(.27,0),(.25,.02),(0,.022)],"rug",24,.02),-.35,.05,.084)
    for q in (.62,.86): put("floor",tube([(1.02*q*math.sin(a),2.15*q*math.cos(a),.075) for a in np.linspace(0,6.283,41)[:-1]],.024,"rug2",6,1,.0,closed=True,flat=.5),-.35,.05,0)

shell(); growth(); soft(); bench(); keys(); gerald_(); wardrobe_(); ledger(); gramophone(); corner(); shed()
lantern("lamp1",1.52,-.85,3.72,1.55,2.8); lantern("lamp2",-5.68,-1.32,2.28,1.05); lantern("lamp3",5.80,-1.95,2.45,1.05,1.9)

miss = {x for ps in G.values() for g,_ in ps for x in g.m}-set(gg._m); print("MISSING",miss, "leafo" in gg._m, len(gg._m), gg._m is ge._m if hasattr(ge,"_m") else "")
# ---------------------------------------------------------------- camera, passes
sc = bpy.context.scene; cam = sc.camera; cam.data.type = "PERSP"; cam.data.sensor_width = 36; cam.data.lens = 36*D/(W/100); cam.data.shift_y = -(H/2-HOR)/W
m = np.eye(4); m[:3,0] = (0,1,0); m[:3,1] = (0,0,1); m[:3,2] = (1,0,0); m[:3,3] = (D,0,EYE); cam.matrix_world = Matrix(m.tolist())
r_ = sc.render; r_.resolution_x = W*2; r_.resolution_y = H*2; r_.resolution_percentage = 100; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.objects["sun"]; Ld = arr([.75,-.70,1.0]); sun.matrix_world = Matrix(frame_z((0,0,0),Ld/np.linalg.norm(Ld)).tolist())
def show(quiet=("frame","lamp1","lamp2","lamp3","green","key_duke","key_widow","key_morell","key_count")):
    for o in setup.obs: bpy.data.objects.remove(o)
    setup.obs = []
    for name, parts in G.items():
        o = bpy.data.objects.new(name, bake(parts)); sc.collection.objects.link(o); setup.obs.append(o); o.visible_shadow = name not in quiet
def empty(name):          # once more with bare hooks
    for o in setup.obs: o.hide_render = o.name.startswith("key_")
    shot(name)
def shot(name): bpy.context.scene.render.image_settings.compression = 15; r_.filepath = os.path.join(OUT,name+".png"); bpy.ops.render.render(write_still=True); print("PASS",name,flush=True)
if "look" in PASSES: show(); shot("look"); scratch(os.path.join(OUT,"look.png")); empty("look0"); scratch(os.path.join(OUT,"look0.png"))
if "which" in PASSES:
    show(); names = ["bench","keys","gerald","wardrobe","ledger","gramophone","key_duke","key_widow","key_morell","key_count","jar","shed"]; sc.eevee.taa_render_samples = 1; r_.filter_size = .01
    for o in setup.obs:
        k = names.index(o.name)+1 if o.name in names else 0; mm = flat("id%s"%o.name, (k/16,k/16,k/16))
        for i in range(len(o.data.materials)): o.data.materials[i] = mm if o.data.materials[i].name.split(".")[0] != "ink" else o.data.materials[i]
    r_.image_settings.color_mode = "RGBA"; shot("which"); sc.eevee.taa_render_samples = SAMPLES; r_.filter_size = 1.5
if "light" in PASSES:
    gg.CLAY = True; w = bpy.data.materials.new("clay"); w.use_nodes = True; T = NT(w); T.n("ShaderNodeOutputMaterial",{0:T.n("ShaderNodeBsdfDiffuse",{"Color":(.8,.8,.8)}).outputs[0]}); gg._m["clay"] = w
    show(); sun.data.energy = .62; sun.data.color = (.62,.70,1.); sun.data.angle = .08; Ld = arr([-.55,.55,.95]); sun.matrix_world = Matrix(frame_z((0,0,0),Ld/np.linalg.norm(Ld)).tolist())
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.060,.058,.125,1)
    def lamp(r,t,z,e,c=(1.,.62,.27),size=.12): l = bpy.data.lights.new("l","POINT"); l.energy = e; l.color = c; l.shadow_soft_size = size; o = bpy.data.objects.new("l",l); sc.collection.objects.link(o); o.location = (t,r,z)
    for (r,t,z,s),e in zip(LAMPS,(330,60,75)): lamp(r,t+.12,z,e)
    lamp(-1.0,3.6,3.2,60,(1.,.72,.45),1.2)          # one more behind the viewer, or everything towards them is black
    shot("light"); empty("light0")
