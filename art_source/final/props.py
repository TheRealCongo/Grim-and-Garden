import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenery import *
def bank2():
    bank(); mat("terra","#bf7048","#8d4b38",var=.55,ns=4,hatch=.4); mat("terrain","#8a4c38","#5f3430"); mat("soilp","#634638","#46312c",var=.6,ns=9); mat("jam","#a8323f","#6a1f38",var=.6,ns=5,gloss=.6); mat("glassw","#c9d6c0","#a4b8a8",hatch=.1,gloss=.7); mat("cloth","#b55a55","#8a3f4a",stripe=(16,.5,"#e6d8bd"),rings=(5,.45,"#d9b9a0")); mat("paper","#ead9b0","#c7b088"); mat("rope","#b8935c","#86643f")
    mat("glowc","#e3deb0","#b5cf9a",emit=.34,hatch=0,edge=.5,var=.5,ns=4); mat("glows","#c9cba4","#97a681",hatch=.25,var=.6); mat("spore","#cfe09a","#9fbf74",emit=.35,hatch=0,edge=.5,var=.6,ns=3); mat("goo","#a7c767","#6f9a4c",emit=.35,hatch=0,gloss=.5)
    mat("mgreen","#75803f","#4e5a33",var=.7); mat("mgreen2","#a0a653","#6f7a3f",var=.6); mat("mpur","#7b4a77","#523357",var=.7); mat("mpur2","#a9709c","#7a4a78",var=.6); mat("mtan","#a88560","#7a5a44",var=.7); mat("mtan2","#cfb185","#a08160",var=.6)
    mat("claw","#d8bd8c","#a5815b",var=.5,ns=8,rings=(22,.22,"#a78560")); mat("gold","#f0c355","#cf9238",emit=.45,hatch=0,edge=.4,var=.5); mat("goldw","#fbeab0","#f0c964",emit=.6,hatch=0,edge=.2); mat("truf","#5e4a47","#3c2f35",var=.6,ns=9,gloss=.12); mat("trufin","#c9ab8d","#8d6d62",var=.8,ns=11)
def heap(m, m2, seed, R=.36, H=.26):
    r = np.random.RandomState(seed); G=[ball((R,R,H),m,26,12,.14,seed,1.).d(lambda v: np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.02)],-1))]
    for k in range(34):
        a = r.uniform(0,6.28); q = R*math.sqrt(r.rand())*1.02; z = H*math.sqrt(max(1-(q/R)**2,0)); s = r.uniform(.035,.075); G.append(ball((s*1.2,s*.9,s*.7),(m,m2,m,"soilp")[k%4],10,7,.18,k,.7).x((q*math.cos(a),q*math.sin(a),z*.95+.005),(r.uniform(-30,30),r.uniform(-30,30),r.uniform(0,180))))
    for k in range(3): a = r.uniform(0,6.28); G.append(rootline([(math.cos(a)*R*.6,math.sin(a)*R*.6,H*.75),(math.cos(a)*R*.9,math.sin(a)*R*.9,H*.62),(math.cos(a+.3)*R*1.12,math.sin(a+.3)*R*1.12,.03)],.013,k,"rootd"))
    return G
def bone(L): return tube([(-L/2,0,0),(0,0,.004),(L/2,0,0)],[.016,.012,.016],"bone",8,3,.8)+gsum([ball(.021,"bone",9,7,.05,ink=.8).x((s*L/2,t*.014,0)) for s in (1,-1) for t in (1,-1)])
def pot(): return [lathe([(0,0),(.165,.0),(.175,.02),(.225,.30),(.232,.31)],"terra",28,.02,1), lathe([(.225,.30),(.268,.305),(.276,.33),(.274,.405),(.262,.42),(.232,.42),(.225,.38)],"terra",28,.02,2), lathe([(.236,.375),(.12,.40),(0,.405)],"soilp",20,.05,3,ink=0), stroke([(.225,.02,.29),(.215,-.03,.22),(.205,.01,.16),(.19,-.03,.09)],.008), stroke([(.215,-.03,.22),(.195,-.09,.19)],.005),
    tube([(0,0,.38),(.02,.02,.50),(-.03,.05,.62)],[.016,.013,.010],"dstem",7,4,.85), leaf(.18,.07,"dry",-.5,.4,.010,jag=.12,nu=10,nv=5).x((-.03,.05,.61),(0,-10,-60)), leaf(.15,.06,"dry2",-.5,.4,.010,jag=.12,nu=10,nv=5,seed=2).x((-.03,.05,.60),(0,-15,120)), leaf(.11,.045,"dry",-.4,.4,.010,nu=8,nv=5).x((.02,.02,.50),(0,10,20))]
def potb():
    r = np.random.RandomState(4); z1 = lambda V: .15+.10*np.interp(V,np.linspace(0,1,15),r2)
    r2 = r.uniform(-1,1,15); r2[-1]=r2[0]; r2[1::2]=np.abs(r2[1::2])
    G=[lathe([(0,0),(.165,0),(.172,.02)],"terra",24,.02,1), sheet(lambda U,V:((.168+.055*U*.6)*np.cos(V*6.2832),(.168+.055*U*.6)*np.sin(V*6.2832),z1(V)*U),"terra",7,57,.030,1.,back="terrain")]
    if G[1].normals()[:7*57].dot(arr([0,0,0])).sum()==0: pass
    G += [ball((.155,.155,.08),"soilp",16,8,.15,3,0.).x((0,0,.07)), ball((.24,.17,.06),"soilp",16,8,.2,5,.8).x((.18,-.16,.0)), ball((.10,.08,.05),"soilp",10,7,.2,6,.7).x((-.22,-.18,.0))]
    def shard(R,a0,a1,h,seed):
        q = np.random.RandomState(seed).uniform(-.35,.35,12); return sheet(lambda U,V:(R*np.cos(lerp(a0,a1,V))-R,R*np.sin(lerp(a0,a1,V)),h*(U-.5)*(1+np.interp(V,np.linspace(0,1,12),q)*np.abs(U*2-1))),"terra",7,9,.030,1.,back="terrain")
    G += [shard(.24,-.6,.6,.20,1).x((.36,-.02,.075),(0,72,20)), shard(.24,-.5,.4,.17,2).x((.02,-.37,.06),(0,75,-75)), shard(.24,-.35,.35,.13,3).x((-.30,.02,.05),(0,100,160)), shard(.26,-.7,.2,.10,4).x((.28,-.36,.06),(20,60,-35))]
    return G+[pebble(.10,-.44,.022,3,"terra"),pebble(.42,-.20,.018,4,"terra"),leaf(.16,.06,"dry",.2,.4,.010,jag=.15).x((.12,-.22,.07),(0,-10,-20))]
def jar(): 
    f = lambda y,z:(math.sqrt(.188**2-y*y)+.004,y,z)
    return [lathe([(0,0),(.150,0),(.178,.02),(.186,.06),(.186,.24),(.180,.27)],"jam",26,.015,1), lathe([(.180,.27),(.172,.30),(.130,.345),(.126,.36),(0,.36)],"glassw",26,.01,2), sheet(lambda U,V:((.15*np.minimum(U*1.4,1)+.055*np.maximum(U-.62,0)/.38)*np.cos(V*6.2832)*1.0,(.15*np.minimum(U*1.4,1)+.055*np.maximum(U-.62,0)/.38)*np.sin(V*6.2832),.415-.12*np.maximum(U-.55,0)/.45*(1+.22*np.sin(V*6.2832*9))+.0*U),"cloth",11,64,.014,1.), tube([(.157*math.cos(a),.157*math.sin(a),.352) for a in np.linspace(0,6.283,17)[:-1]],.013,"rope",7,2,.7,closed=True),
     sheet(lambda U,V:(np.sqrt(.190**2-((V-.5)*.21)**2)+.006,(V-.5)*.21,lerp(.09,.23,U)),"paper",7,9,.008,.8), ball((.012,.030,.030),"inkline",10,8,0,ink=0).x((.196,0,.170)), ball((.012,.018,.016),"inkline",8,6,0,ink=0).x((.196,0,.140))]+[ball((.008,.008,.009),"paper",7,5,0,ink=0).x((.207,s*.012,.170)) for s in (1,-1)]+[stroke([(.160,-.10,.30),(.180,-.06,.25),(.187,-.075,.20)],.006,3,"glowc")]+[leaf(.09,.022,"rope",.1,.3,.010,nu=6,nv=3).x((.165,.02*s,.345),(90,40,60*s)) for s in (1,-1)]
def pedestal(): return [box((.62,.62,.10),"grave",.025,.008,1).x((0,0,.05)), box((.50,.50,.08),"grave",.025,.008,2).x((0,0,.13)), lathe([(.19,.16),(.17,.20),(.165,.32),(.20,.37)],"grave",20,.03,3), box((.54,.54,.09),"grave",.03,.008,4).x((0,0,.41)), sheet(lambda U,V:((V-.5)*.36,(U-.5)*.36,.464+0*U),"cloth" if False else "mpur",5,5,.012,.7), moss((.22,-.24,.11),.08,3,n=8), moss((-.20,-.20,.455),.05,4,n=6), stroke([(.272,-.10,.44),(.275,-.05,.40),(.272,-.08,.37)],.006), stroke([(.05,-.314,.09),(.08,-.316,.04)],.006)]
def m0(): return heap("mgreen","mgreen2",1)+[toadstool(.17,.09,.026,"rot","rotc",3,.8,4,skirt=False).x((.05,-.10,.21)),toadstool(.11,.06,.02,"rot","rotc",4,.8,3,skirt=False).x((.16,-.02,.18)),toadstool(.12,.065,.02,"rot","rotc",5,.8,3,skirt=False).x((-.14,-.12,.18)),bone(.20).x((.20,-.22,.13),(0,20,30)),ball(.035,"goo",10,7,.1).x((-.02,-.27,.15)),ball(.025,"goo",10,7,.1).x((.27,-.06,.13))]
def m1(): return heap("mpur","mpur2",2)+[leaf(.13,.055,"flower",.4,.4,.010,[.45,.9,1,.85,.4,.05],8,5,ink=.75,seed=k).x((.02,-.03,.27),(0,-22,k*60)) for k in range(6)]+[ball(.03,"fcore",8,6,.1,ink=.5).x((.02,-.03,.29))]+[leaf(.10,.05,"mpur2",.3,.4,.010,[.45,.9,1,.85,.4,.05],8,5,ink=.75,seed=k).x((.28*math.cos(k*1.1-1.5),.28*math.sin(k*1.1-1.5),.17),(0,10,k*70)) for k in range(5)]+[tube([(.1,-.2,.18),(.18,-.26,.30),(.12,-.24,.38)],[.016,.012,.003],"briar",7,4,.85),leaf(.10,.04,"vlf",.2,.4,.010,nu=7,nv=5).x((.16,-.25,.28),(0,-20,-20))]
def m2(): return heap("mtan","mtan2",3)+[snail(.095).x((.14,-.22,.12),(0,-14,-35)),bone(.18).x((-.16,-.24,.13),(0,-15,60)),tube([(-.02,-.04,.22),(.00,-.06,.36),(.07,-.10,.45)],[.040,.028,.003],"claw",9,5,.9),tube([(-.12,.0,.20),(-.15,-.02,.32),(-.11,-.06,.40)],[.034,.024,.003],"claw",9,5,.9)]
def lamp():
    G=[ball((.26,.24,.06),"soilp",20,8,.18,3,.8)]
    for k,(x,y,h,R) in enumerate(((.0,.04,.78,.19),(.17,-.08,.54,.145),(-.17,-.06,.46,.13),(.05,-.20,.28,.095),(-.08,.19,.60,.12),(.24,.10,.24,.08))):
        g = [lathe([(0,0),(R*.36,0),(R*.30,h*.2),(R*.20,h*.6),(R*.22,h)],"glows",14,.05,k,3), lathe([(0,.0),(R*.7,-.02),(R*.98,-.06),(R*1.02,-.03),(R*.93,R*.35),(R*.62,R*.85),(R*.25,R*1.12),(0,R*1.16)],"glowc",24,.04,k+3,3).x((0,0,h))]; G.append(gsum(g).d(bend(x*.35+.03,y*.35,1.6,h)).x((x,y,0)))
    return G+[moss((.05,-.02,.05),.18,3,n=12)]
def geyser_base():
    r = np.random.RandomState(2); G=[lathe([(.45,-.02),(.42,.03),(.33,.12),(.24,.17),(.19,.15),(.165,.06),(.16,.0)],"soilp",30,.07,2,3), lathe([(.18,.055),(.10,.045),(0,.045)],"hole",20,0,ink=0), lathe([(.13,.050),(.08,.060),(0,.064)],"goo",18,.12,4,ink=.5)]
    for k in range(16): a = k*.393+r.uniform(-.1,.1); q = r.uniform(.22,.38); s = r.uniform(.03,.06); G.append(ball((s*1.2,s,s*.8),("soilp","stone2","mound")[k%3],10,7,.16,k,.75).x((q*math.cos(a),q*math.sin(a),np.interp(q,[.2,.4],[.17,.04]))))
    return G+[ball((.03,.04,.05),"goo",8,6,.1,k,.6).x((.20*math.cos(a),.20*math.sin(a),.155)) for k,a in enumerate((-.4,-1.3,-2.2,1.0))]
def geyser_on():
    G=geyser_base(); r = np.random.RandomState(7); G.append(tube([(0,0,.05),(.01,.0,.4),(-.02,.01,.8),(.0,.0,1.12)],[.10,.075,.10,.16],"spore",12,5,.9,wobble=.25))
    for k,(x,y,z,s) in enumerate(((0,0,1.32,.22),(.20,.02,1.24,.15),(-.20,.02,1.26,.16),(.06,-.14,1.20,.14),(-.10,.1,1.46,.14),(.12,.08,1.48,.12),(.0,.0,1.62,.10))): x2 = RIGHT*x-TOWARD*y; G.append(ball((s,s,s*.92),"spore",16,11,.14,k,.95).x((x2[0],x2[1],z)))
    for k in range(12): a = r.uniform(0,6.28); q = r.uniform(.12,.42); z = r.uniform(.4,1.55); s = r.uniform(.018,.040); G.append(ball(s,("goo","spore")[k%2],8,6,.1,k,.7).x((q*math.cos(a),q*math.sin(a),z)))
    return G
def fence_bent():
    g = gsum(rail("x")).x(sc=(.86,1,1)); g.v[:,1] += .14*np.clip(g.v[:,2],0,1)**1.3+.10*np.sin(g.v[:,0]*3.4); g.v[:,2] -= .07*np.clip(g.v[:,0]+.1,0,1)*g.v[:,2]*3; return [g, moss((-.25,.05,.02),.09,3,n=8), pebble(.2,-.1,.04,3)]
def gr(): return [toadstool(.24,.11,.032,"rot","rotc",3,.75,5,skirt=False).d(bend(.03,.03,1.5,.24)), toadstool(.15,.075,.024,"rot","rotc",5,.75,4,skirt=False).x((.09,-.05,0)), toadstool(.12,.06,.02,"rotc","wart",6,.75,3,skirt=False).x((-.08,-.05,0))]
def gb(): return [tube([(0,0,0),(.03,.01,.10),(-.01,.02,.21)],[.022,.018,.012],"briar",8,4,.9), tube([(.02,0,.08),(.075,-.03,.13)],[.014,.0015],"thorn",6,1,.7), tube([(.0,.02,.14),(-.055,.03,.17)],[.013,.0015],"thorn",6,1,.7), leaf(.10,.04,"vlf",-.3,.4,.010,nu=8,nv=5).x((.02,0,.06),(0,-15,-100))]+[leaf(.10,.046,"flower",.5,.4,.010,[.45,.9,1,.85,.4,.05],8,5,ink=.75).x((-.01,.02,.21),(0,-25,j*60)) for j in range(6)]+[leaf(.065,.03,"mpur2",.8,.4,.010,[.45,.9,1,.7,.1],7,5,ink=.7).x((-.01,.02,.22),(0,-50,j*72)) for j in range(5)]+[ball(.022,"fcore",8,6,.1,ink=.5).x((-.01,.02,.245))]
def gw(): return [ball((.075,.075,.035),"mtan",12,7,.12), tube([(0,-.02,.0),(.0,-.05,.14),(.0,.02,.27),(.02,.14,.31)],[.050,.042,.027,.003],"claw",10,5,1.), tube([(.03,.06,0),(.04,.09,.08),(.05,.16,.13)],[.030,.023,.003],"claw",9,4,.9), tube([(.03,-.08,0),(.04,-.12,.07),(.05,-.11,.14)],[.026,.019,.003],"claw",9,4,.9)]
def flatten(G): return G
def d_leaf(k):
    if k==0: return [dryleaf(.02,-.02,25,.34,"lf",1),dryleaf(-.20,.02,150,.22,"lf3",2),dryleaf(.05,.20,75,.17,"dry2",3)]
    return [dryleaf(-.06,.04,205,.32,"lf2",5),dryleaf(.20,-.08,330,.24,"lf",6),dryleaf(.08,.22,110,.20,"lf3",7),dryleaf(-.22,-.18,60,.15,"dry",8)]
def d_twig(): return [rootline([(-.30,.06,.02),(-.10,-.02,.028),(.12,.03,.024),(.32,-.06,.02)],.024,3,"bark",.007), rootline([(-.10,-.02,.024),(.0,-.14,.02),(.10,-.20,.018)],.014,4,"bark"), rootline([(.12,.03,.022),(.16,.14,.02),(.26,.19,.018)],.012,5,"bark"), dryleaf(.28,.20,40,.12,"lf",3)]
def d_peb(): r = np.random.RandomState(5); return [pebble(x,y,s,k,("stone","stone2")[k%2]) for k,(x,y,s) in enumerate(((.0,.0,.075),(.14,.06,.050),(-.13,.05,.042),(.06,-.14,.045),(-.08,-.13,.030),(.22,-.05,.026),(-.22,-.04,.022),(.10,.18,.024),(-.05,.17,.018)))]
def d_root(): return [rootline([(-.38,.02,-.02),(-.24,.06,.025),(-.04,-.03,.035),(.16,.05,.025),(.36,-.02,-.02)],.046,3), rootline([(-.04,-.03,.02),(.08,-.16,.02),(.22,-.22,-.01)],.026,4), rootline([(-.24,.06,.02),(-.14,.18,.018),(-.02,.24,-.01)],.022,5), rootline([(.16,.05,.02),(.22,.16,.015),(.32,.22,-.01)],.018,6)]
def seed():
    r = np.random.RandomState(3); G=[ball((.050,.050,.105),"gold",14,12,.06,2,1.,fn=lambda c: np.stack([c[:,0]*(1-.45*np.clip(-c[:,2],0,1)),c[:,1]*(1-.45*np.clip(-c[:,2],0,1)),c[:,2]],-1)).x((0,0,.10)), tube([(0,0,.19),(.015,.0,.33),(-.01,.01,.48)],[.016,.011,.012],"gold",8,5,.8), ball(.028,"goldw",10,7,0,ink=.8).x((-.01,.01,.485))]
    G += [stroke([(.045*math.cos(a),.045*math.sin(a),.05+.0*a),(.052*math.cos(a),.052*math.sin(a),.12),(.03*math.cos(a),.03*math.sin(a),.18)],.004) for a in (-.2,-.8,-1.4)]
    for k in range(30):
        a = k*2.4; t = math.sqrt((k+.5)/30); el = 1.45-t*1.25; L = .33*r.uniform(.9,1.08); d = arr([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); b = arr([-.01,.01,.485]); e = b+d*L; G.append(tube([b,b+d*L*.55+arr([0,0,.012]),e],[.0085,.0065,.006],"goldw",6,3,.55)); G.append(ball(.017,"goldw",8,6,0,ink=.6).x(e))
        for j in range(3): dd = d+r.normal(size=3)*.55; dd/=np.linalg.norm(dd); G.append(tube([e-d*.05,e-d*.02+dd*.055],[.005,.003],"goldw",5,1,.4))
    return G
def trufball(R, seed=2):
    r = np.random.RandomState(seed); G=[ball((R*1.05,R,R*.9),"truf",24,16,.13,seed,1.).rough(R*.09,26,seed)]
    for k in range(26): a=k*2.4; z = 1-2*(k+.5)/26; q = math.sqrt(1-z*z); s = R*r.uniform(.16,.30); G.append(ball((s,s,s*.7),"truf",9,6,.15,k,.6).x(m=frame_z((q*math.cos(a)*R*.98,q*math.sin(a)*R*.94,z*R*.84),(q*math.cos(a),q*math.sin(a),z))))
    return gsum(G)
def truffle(): return [trufball(.24).x((0,0,.10)), lathe([(.42,-.02),(.38,.03),(.29,.07),(.22,.06),(.2,.0)],"soilp",26,.10,2,3)]+[ball((.045,.04,.03),("soilp","mound")[k%2],9,6,.16,k,.7).x((.32*math.cos(k*.8),.32*math.sin(k*.8),.05)) for k in range(8)]+[ball(.02,"goo",7,5,0,ink=.6).x((.15,-.13,.24)),ball(.014,"goo",7,5,0,ink=.6).x((.20,-.05,.20))]
L2 = {"decal_leaf0":(lambda:d_leaf(0),0,0),"decal_leaf1":(lambda:d_leaf(1),0,0),"decal_twig":(d_twig,0,0),"decal_pebbles":(d_peb,0,0),"decal_root":(d_root,0,0),
 "pot":(pot,1,.24),"pot_broken":(potb,0,.40),"jar":(jar,1,.21),"pedestal":(pedestal,0,.42),"mulch_rotten":(m0,0,.38),"mulch_bloom":(m1,0,.38),"mulch_burrow":(m2,0,.38),"lamp":(lamp,1,.28),"geyser":(geyser_base,0,.44),"geyser_on":(geyser_on,0,.44),"fence":(fence_bent,0,0),
 "growth_rotten":(gr,1,0),"growth_bloom":(gb,1,0),"growth_burrow":(gw,1,0),"seed":(seed,1,0),"truffle":(truffle,0,.40)}
if __name__ == "__main__":
    want = args() or list(L2); bank2(); family(); out=[]
    for n in want:
        fn,rot,bl = L2[n]; out.append(render_prop(n,[(gsum(fn()),ROT[rot])],320,360,280,bl))
    contact(out, os.path.join(TMP,"props.png"), 7, (190,235))
