import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
def bank3():
    bank2(); mat("steel","#8b8891","#5f5a68",var=.55,gloss=.45,spots=("#a5673f",8,.60)); mat("brass","#d3a64c","#97713c",var=.5,gloss=.55); mat("spat","#e3d8bc","#a99b84",var=.45); mat("boot","#6a463a","#432e2c",gloss=.35); mat("wool","#7a4a62","#553449",var=.6,ns=7); mat("lin","#a8506a","#6d3350",stripe=(12,.25,"#c98a8a"))
    mat("tin","#8fa7a0","#657d7c",var=.5,gloss=.4); mat("powder","#f3ecd9","#d8cbb8",var=.4,hatch=.15); mat("leather","#a4713f","#6c4631",var=.6,ns=6); mat("salt","#8a5a9c","#5c3a70",var=.5,gloss=.6); mat("cork","#c39a68","#90694a",ns=14); mat("heart","#b0414e","#702440",var=.6,ns=6,gloss=.4); mat("brine","#b9cf9a","#92b07c",emit=.12,hatch=0,gloss=.6,edge=.6)
    mat("horn","#7c5a86","#523a5e",var=.5,gloss=.4); mat("wax","#ece0bd","#cbb691",var=.4,hatch=.2); mat("flame","#f7c04a","#ee8a35",emit=.6,hatch=0,edge=.3); mat("flame2","#fdf0b0",emit=.7,hatch=0,edge=0); mat("rtooth","#b23a42","#74243a",var=.55,gloss=.5); mat("sand","#d8b470","#a9814e"); mat("silver","#b9b6bd","#827d8c",var=.5,gloss=.6); mat("black","#4b4350","#302a37",var=.55,gloss=.25); mat("veil","#5a5062","#3b3344",var=.5,hatch=.45); mat("portrait","#d9c3a0",hatch=0)
S=lambda G,s: [gsum(G).x(sc=s)]
def ring(R,w,m,z=0.,n=24): return tube([(0,R*math.cos(a),z+R*math.sin(a)) for a in np.linspace(0,2*math.pi,n+1)[:-1]],w,m,8,1,.9,closed=True)
def nail(): return [tube([(0,0,.0),(.0,.004,.10),(.0,-.012,.30),(0,.01,.46)],[.004,.026,.036,.042],"steel",6,4,1.1,wobble=.12).x(rot=(12,0,0)), lathe([(0,0),(.10,.0),(.118,.02),(.10,.05),(.05,.075),(0,.08)],"steel",10,.06,2).x((0,-.085,.445),(12,0,0)), ball((.10,.09,.03),"soilp",12,6,.2,3,.8)]
def spats():
    def shoe(v): v[:,2]=np.where(v[:,2]<0,v[:,2]*.55,v[:,2]*(1-.35*np.clip(v[:,0]/.12,0,1))); v[:,1]*=1+.18*np.clip(v[:,0]/.12,0,1); return v
    b=gsum([ball((.20,.09,.10),"boot",18,10,.03,4,p=.85).d(shoe).x((.07,0,.055)),box((.08,.15,.05),"boot",.012).x((-.08,0,.022)),lathe([(.105,0),(.115,.02),(.098,.10),(.092,.20),(.108,.27),(.10,.28),(.07,.27)],"spat",18,.04,5,ell=(1.1,.9)).x((-.02,0,.07)),lathe([(.085,.0),(.04,-.02),(0,-.02)],"boot",12,0,ink=0).x((-.02,0,.335))]+[ball(.017,"brass",8,6,0,ink=.6).x((.0,s*.096,z)) for s in (1,-1) for z in (.14,.20,.26,.32)]+[tube([(.05,s*.07,.06),(-.03,s*.09,.03),(-.10,s*.06,.06)],.010,"strap" if False else "leather",6,2,.6) for s in (1,-1)])
    return [b.x((.0,.12,0),(0,0,-28)),b.x((.05,-.13,0),(0,0,-6))]
def pack():
    g=[box((.10,.44,.42),"wool",.05,.010,2).x((0,0,.22)), box((.05,.36,.27),"wool",.04,.008,3).x((.06,0,.16)), sheet(lambda U,V:(.095+.015*np.sin(U*3)+.0*V,(V-.5)*.40*(1-.10*U),.345-U*(.115+.05*(1-np.abs(V*2-1)))),"band2",8,15,.028,1.), ball(.028,"brass",10,7,0,ink=.8).x((.13,0,.215))]
    g+=[stroke([(.098,s*.15,.28),(.10,s*.155,.16),(.098,s*.14,.06)],.005) for s in (1,-1)]+[stroke([(.098,y,.045+.004*math.sin(y*60)) for y in np.linspace(-.14,.14,7)],.005)]
    return g+[bone(.24).x((-.0,.10,.46),(0,-65,90)),tube([(0,-.10,.40),(.01,-.12,.52),(.0,-.08,.58)],[.022,.018,.016],"brass",8,3,.9),leaf(.16,.05,"dry",.2,.4,.010,jag=.1).x((.02,-.02,.42),(0,-65,70))]
def locket(): return [lathe([(0,-.035),(.155,-.035),(.175,-.01),(.175,.01),(.155,.035),(0,.035)],"silver",26,.01,ell=(1.12,1.)).x(m=M((0,.0,.20),(0,90,0))), lathe([(0,0),(.115,0),(.115,.012),(0,.014)],"black",22,0,ink=.5,ell=(1.12,1.)).x(m=M((.032,0,.20),(0,90,0))), ball((.018,.048,.056),"portrait",12,8,0,ink=0).x((.045,0,.215)), ball((.020,.056,.040),"black",12,8,0,ink=0).x((.040,0,.262)), ball((.015,.068,.036),"black",12,8,0,ink=0).x((.045,0,.135)),
    ring(.034,.012,"silver",.405,12)]+[ring(.028,.010,"silver",0,10).x((0,y,z),(0,0,(k%2)*80+10)) for k,(y,z) in enumerate(((.03,.45),(.075,.485),(.125,.50),(.175,.485),(.21,.445),(.235,.395),(.245,.34),(.25,.285),(.26,.23),(.27,.175),(.275,.12),(.28,.065),(-.03,.45),(-.08,.48),(-.13,.485),(-.175,.46),(-.205,.415)))]+[stroke([(.044,s*.14*math.cos(a),.20+.155*math.sin(a)) for a in np.linspace(-1.2,1.2,7)],.006) for s in (1,-1)]
def pallor(): return [lathe([(0,0),(.19,0),(.20,.015),(.20,.17),(.19,.18),(0,.18)],"tin",28,.01), lathe([(.200,.045),(.207,.05),(.207,.13),(.200,.135)],"lin",28,0,ink=.6), lathe([(0,0),(.17,.0),(.15,.05),(.08,.075),(0,.08)],"powder",22,.06,3,ink=.5).x((0,0,.175)), lathe([(0,-.02),(.205,-.02),(.215,.0),(.215,.035),(.19,.05),(0,.06)],"tin",28,.01).x((-.13,.19,.20),(-68,0,30)), ball((.13,.13,.085),"powder",18,11,.10,5).x((.04,-.04,.30)), sheet(lambda U,V:((.02+.05*U)*np.cos(V*6.283)*(1+.15*np.sin(V*31)),(.02+.05*U)*np.sin(V*6.283)*(1+.15*np.sin(V*31)),.0+.07*U),"lin",4,31,.012,.8).x((.04,-.04,.375)), ball(.025,"brass",9,7,0,ink=.8).x((.04,-.04,.45)), ball((.013,.032,.034),"inkline",10,8,0,ink=0).x((.205,0,.098)),ball((.013,.02,.016),"inkline",8,6,0,ink=0).x((.205,0,.062))]+[ball((.03,.03,.02),"powder",8,6,.1,k,.7).x((.20*math.cos(a),.20*math.sin(a)-.04,.0)) for k,a in enumerate((.3,-.5,-1.1))]
def gloves():
    g=[ball((.075,.115,.13),"leather",16,11,.04,2).x((0,0,.24)), lathe([(.075,0),(.095,.01),(.105,.03),(.125,.13),(.130,.14),(.10,.13)],"leather",18,.04,3,ell=(.75,1.)), tube([(0,.112*math.cos(a)*.9,.075) if False else (.085*math.cos(a),.112*math.sin(a),.135) for a in np.linspace(0,6.283,17)[:-1]],.014,"brass",7,2,.7,closed=True)]
    for k,(y,l,t) in enumerate(((-.085,.13,-.05),(-.030,.17,-.01),(.030,.165,.02),(.085,.12,.05))): g.append(tube([(0,y,.31),(.012,y+t*.5,.31+l*.55),(.03,y+t,.31+l)],[.036,.034,.028],"leather",9,3,.9))
    g+=[tube([(.0,.10,.20),(.02,.17,.26),(.035,.19,.32)],[.036,.034,.028],"leather",9,3,.9), box((.02,.07,.06),"wool",.008,ink=.7).x((.075,-.03,.24),(14,0,0)), ball((.05,.09,.02),"soilp",10,6,.2,3,.5).x((.02,.02,.0))]+[stroke([(.076,y,.28),(.078,y,.21)],.005,1) for y in (.03,.065)]
    G=gsum(g).x(sc=.86); return [G.x((-.03,.13,0),(10,0,0)),G.mir().x((.05,-.12,0),(-10,0,0))]
def salts(): return [lathe([(0,0),(.12,0),(.14,.02),(.145,.15),(.13,.22),(.06,.27),(.045,.29),(.045,.35),(.062,.36),(.062,.38),(0,.38)],"salt",10,.0,sm=1), lathe([(0,0),(.043,0),(.052,.05),(.05,.075),(0,.08)],"cork",12,.05).x((0,0,.375)), sheet(lambda U,V:(.148+0*U,(V-.5)*.17,lerp(.05,.17,U)),"paper",5,7,.008,.8), stroke([(.156,-.05,.135),(.156,.05,.135)],.005,1),stroke([(.156,-.04,.11),(.156,.045,.11)],.005,1),stroke([(.156,-.05,.085),(.156,.02,.085)],.005,1), tube([(.05*math.cos(a),.05*math.sin(a),.315) for a in np.linspace(0,6.283,13)[:-1]],.011,"rope",6,2,.7,closed=True)]+[curl((.0,-.02,.49),(0,-.2,1),(.0,1,.2),.045,.018,"glowc",3,1.2), ball((.022,.02,.024),"powder",7,5,.15,1,.7).x((.15,-.17,.01)), ball((.03,.025,.022),"powder",7,5,.15,2,.7).x((.17,-.10,.01))]
def jarlid():
    h=lambda c: np.stack([c[:,0],c[:,1]*(1-.35*np.clip(-c[:,2],0,1)),c[:,2]-.18*np.exp(-(c[:,1]/.28)**2)*(c[:,2]>0)],-1)
    return [lathe([(0,0),(.15,0),(.175,.02),(.178,.10)],"glassw",26,.01), lathe([(.178,.06),(.180,.10),(.180,.13)],"brine",26,.01,ink=.5), ball((.10,.125,.13),"heart",22,15,.06,3,1.1,fn=h).x((.03,0,.24),(12,0,0)), tube([(.02,.03,.33),(.03,.07,.41),(.0,.12,.42)],[.030,.027,.025],"heart",9,4,.9), tube([(.02,-.02,.33),(.02,-.03,.40)],[.026,.024],"heart",9,1,.9), tube([(.0,-.05,.31),(.0,-.10,.37)],[.018,.016],"salt",8,1,.8), stroke([(.128,.03,.30),(.140,.0,.24),(.125,.02,.18)],.005), stroke([(.140,.0,.24),(.130,-.04,.20)],.004),
      lathe([(0,.0),(.186,.0),(.192,.01),(.192,.05),(.18,.062),(0,.07)],"brass",26,.01).x((-.02,.02,.475),(-10,8,0)), tube([(.172,.09,.10),(.175,.09,.30),(.165,.09,.44)],[.007,.010,.006],"flame2",6,3,0.), tube([(-.0,.178,.10),(-.0,.18,.30),(-.0,.175,.45)],.010,"glassw",7,3,.8), tube([(-.0,-.178,.10),(-.0,-.18,.30),(-.0,-.175,.45)],.010,"glassw",7,3,.8)]
def button(): return [gsum([lathe([(0,-.03),(.20,-.03),(.225,-.01),(.225,.02),(.20,.04),(.165,.022),(0,.018)],"horn",30,.012)]+[lathe([(0,0),(.028,0),(0,.004)],"hole",10,0,ink=0).x((x,y,.020)) for x in (-.05,.05) for y in (-.05,.05)]+[tube([(-.05,-.05,.02),(0,0,.05),(.05,.05,.02)],.013,"rtooth",7,3,.7),tube([(-.05,.05,.02),(0,0,.055),(.05,-.05,.02)],.013,"rtooth",7,3,.7),tube([(.05,.05,.02),(.12,.10,.05),(.20,.06,.05),(.26,.12,.02)],[.012,.011,.010,.004],"rtooth",7,4,.7)]).x((0,0,.23),(0,74,0))]
def flame(p,s): return [ball((.05*s,.05*s,.10*s),"flame",14,11,.03,2,.9,fn=lambda c: np.stack([c[:,0]*(1-.55*np.clip(c[:,2],0,1)),c[:,1]*(1-.55*np.clip(c[:,2],0,1)),c[:,2]],-1)).x(p), ball((.028*s,.028*s,.055*s),"flame2",10,8,0,ink=0).x(arr(p)+arr([.035*s,0,-.022*s]))]
def wick(): return [tube([(.0,-.02,.0),(.0,.03,.10),(0,-.03,.20),(.0,.02,.30),(.0,.0,.40)],[.032,.030,.030,.028,.020],"wax",10,5,.95,wobble=.22), tube([(.0,-.02,.02),(.0,.0,.0),(.03,-.12,-.0),(.06,-.20,.01)],[.030,.030,.026,.010],"wax",9,4,.9,wobble=.22), ball((.028,.028,.035),"black",9,7,.1).x((0,0,.41)), *flame((.0,0,.50),.8), tube([(.05,.20,.05),(.07,.10,.10),(.08,.02,.16)],[.014,.015,.006],"steel",7,3,.9), tube([(.05,.20,.10),(.07,.10,.10),(.08,.02,.07)],[.014,.015,.006],"steel",7,3,.9), ring(.035,.012,"steel",0,10).x((.05,.24,.04)), ring(.035,.012,"steel",0,10).x((.05,.24,.125))]
def tooth():
    def f(c): z=c[:,2]; k=1-.12*np.clip(-z,0,1); return np.stack([c[:,0]*k,c[:,1]*k,z-.22*np.exp(-(c[:,1]/.35)**2)*(z>0)],-1)
    return [ball((.13,.16,.14),"rtooth",24,16,.05,3,1.1,p=.85,fn=f).x((0,0,.34)), tube([(.0,.085,.30),(.0,.12,.16),(.0,.075,.01)],[.075,.058,.006],"rtooth",10,4,1.05), tube([(.0,-.085,.30),(.0,-.125,.17),(.0,-.095,.03)],[.075,.056,.006],"rtooth",10,4,1.05), stroke([(.13,.04,.42),(.135,.02,.34),(.128,.05,.28)],.006), ball((.05,.06,.012),"heart",12,6,.1,3,.7).x((.05,-.10,.005))]
def hourglass():
    g=[lathe([(0,0),(.17,0),(.185,.015),(.185,.035),(.16,.05),(0,.05)],"wood2",22,.02), lathe([(0,0),(.16,0),(.185,.015),(.185,.035),(.17,.05),(0,.05)],"wood2",22,.02).x((0,0,.46)), lathe([(.10,.05),(.135,.10),(.125,.17),(.06,.235),(.022,.255),(.06,.275),(.125,.34),(.135,.41),(.10,.46)],"glassw",22,.0,sm=3)]
    g+=[tube([(.155*math.cos(a),.155*math.sin(a),.045),(.150*math.cos(a),.150*math.sin(a),.255),(.155*math.cos(a),.155*math.sin(a),.465)],[.018,.013,.018],"wood2",8,3,.9) for a in (.9,-.9,2.4,-2.4)]
    return g+[stroke([(.128,-.02,.14),(.115,.03,.18),(.105,.0,.20)],.006),stroke([(.115,.03,.18),(.10,.06,.17)],.004),stroke([(.128,.05,.10),(.133,.02,.12)],.005,1,"flame2"),stroke([(.128,.06,.41),(.133,.05,.36),(.12,.05,.33)],.006,3,"flame2")]
def glutton(): 
    b=sheet(lambda U,V:(.0-.045*np.sin(np.clip(U,0,1)*3.1416)*(1-(V*2-1)**2),(V*2-1)*.115*np.sqrt(np.clip(1-(U*2-1)**2,.002,1))*(1.05-.15*U),(U-.5)*.30),"silver",13,13,.022,1.1)
    return [b.x((.02,0,.42)), tube([(.02,0,.275),(.035,0,.22),(.015,0,.12),(.0,0,.0)],[.020,.017,.019,.030],"silver",9,4,1.), ball((.030,.055,.035),"silver",12,8,.03).x((.0,0,.0)), stroke([(.03,-.03,.02),(.035,0,.05),(.03,.03,.02)],.005), ball((.04,.07,.06),"rtooth",12,8,.15,3,.8).x((.03,.0,.40)), tube([(.035,.04,.36),(.03,.055,.27),(.03,.05,.23)],[.018,.014,.016],"rtooth",8,3,.8), stroke([(.03,-.085,.37),(.03,-.10,.42),(.02,-.095,.47)],.006,3,"flame2")]
def candle(): return [lathe([(0,0),(.17,0),(.19,.02),(.18,.04),(.12,.03),(.08,.04),(0,.05)],"brass",24,.02), ring(.045,.014,"brass",0,12).x((-.02,.215,.045)), lathe([(0,.04),(.085,.04),(.082,.15),(.078,.33),(.070,.35),(.03,.335),(0,.33)],"black",18,.04,2), tube([(0,0,.33),(.004,0,.385)],[.009,.007],"inkline",6,1,.6), *flame((.004,0,.46),1.)]+[tube([(.080*math.cos(a),.080*math.sin(a),.345),(.088*math.cos(a),.088*math.sin(a),.345-l*.5),(.088*math.cos(a),.088*math.sin(a),.345-l)],[.016,.014,.022],"black",8,3,.8) for a,l in ((.2,.16),(-.7,.24),(1.2,.10),(-1.6,.14),(2.6,.2))]+[ball((.045,.04,.015),"black",10,6,.15,3,.8).x((.10,-.05,.045))]
def rtruf(): return [trufball(.20,5).x((0,.03,.19)), gsum([ball((.075,.17,.15),"truf",22,14,.05,2,1.), lathe([(0,0),(.142,0),(0,.004)],"trufin",22,.05,ink=0,ell=(.92,1.1)).x(m=M((.068,0,0),(0,90,0)))]+[tube([(.074,.10*math.cos(k*1.3),.09*math.sin(k*1.3)),(.076,.03*math.cos(k*2.1),.03*math.sin(k*2.1)),(.074,.10*math.cos(k*1.3+2.4),.09*math.sin(k*1.3+2.4))],[.003,.007,.003],"powder",6,4,0.) for k in range(5)]).x((.20,-.13,.13),(0,-24,-8))]
def weeds():
    def v(U,V): t=V*2-1; a=t*1.9; r=.12+.10*U+.022*np.sin(V*38)*U; return r*np.cos(a)*1.0-.03, r*np.sin(a)*1.25, .50-.10*np.abs(t)**2-.46*U**1.15*(.75+.25*np.abs(t))
    g=[sheet(v,"veil",13,61,.014,1.), ball((.135,.165,.09),"veil",20,11,.03,2,1.).x((-.03,0,.47))]+[tube([((.145)*math.cos(a)-.03,.145*1.22*math.sin(a),.455+.0*a) for a in np.linspace(-2.6,2.6,15)],.024,"black",8,2,.9)]
    g+=[leaf(.105-.006*k,.055,"rosed",.5+.07*k,.6,.010,[.4,.9,1,.8,.2],8,5,ink=.8,seed=k).x((.10,-.10,.47),(0,-28-7*k,k*137)) for k in range(9)]+[leaf(.10,.036,"dry",-.3,.4,.010,nu=8,nv=5,ink=.7).x((.10,-.07,.44),(0,20,60)),leaf(.09,.034,"dry",-.3,.4,.010,nu=8,nv=5,ink=.7).x((.10,-.14,.44),(0,25,-90))]
    for z in (.30,.20,.11): g.append(stroke([(float(v(np.array(1-(z+.0)/.46),np.array(q))[0])+.012,float(v(np.array(1-(z)/.46),np.array(q))[1]),z+.02*math.sin(q*40)) for q in np.linspace(.2,.8,17)],.004))
    return g
def rdand():
    r=np.random.RandomState(4); g=[tube([(0,.02,0),(.01,-.02,.14),(0,.0,.30)],[.016,.014,.015],"vine",8,4,.9), ball(.045,"gold",12,8,.05).x((0,0,.33)), leaf(.17,.045,"vlf",-.35,.3,.010,[.3,.9,.6,1,.6,.9,.4,.05],11,5,.1,ink=.75).x((0,.02,.015),(0,-20,-40)), leaf(.16,.045,"vlf",-.35,.3,.010,[.3,.9,.6,1,.6,.9,.4,.05],11,5,.1,2,ink=.75).x((0,.02,.015),(0,-20,80))]
    for k in range(46):
        a=k*2.4; z=1-2*(k+.5)/52; q=math.sqrt(1-z*z); d=arr([q*math.cos(a),q*math.sin(a),z]); e=arr([0,0,.33])+d*.165; g.append(tube([arr([0,0,.33])+d*.04,e],[.004,.004],"gold",5,1,.4)); g.append(ball(.019,"goldw",7,5,.1,ink=.75).x(e))
    return g+[ball(.014,"goldw",7,5,0,ink=.7).x(p) for p in ((.0,.22,.48),(.0,.27,.41))]+[tube([(0,.22,.48),(0,.20,.44)],.003,"gold",5,1,.4)]
# ------------------------------------------------------------------ the eye
def eyep(o):
    G=[lathe([(0,-.02),(.74,-.02),(.76,.03),(.72,.14),(.62,.20),(.50,.215),(.46,.20)],"grave",40,.04,3,2)]+[stroke([(.735*math.cos(a),.735*math.sin(a),.09),(.60*math.cos(a+.05),.60*math.sin(a+.05),.205),(.50*math.cos(a+.02),.50*math.sin(a+.02),.222)],.009) for a in np.linspace(0,5.9,9)]
    C=(0,0,.07); G.append(ball((.47,.47,.30),"eyew",34,20,.0,ink=.8).x(C)); d=arr(TOWARD)*.42+arr([0,0,1.]); F=frame_z(C,d); F2=F@M(sc=(1,1,.64))
    # iris painted as nested caps on the ball
    def cap(r0,R,m,k): return sheet(lambda U,V:(R*np.sin(U*r0)*np.cos(V*6.2832),R*np.sin(U*r0)*np.sin(V*6.2832),R*np.cos(U*r0)),m,7,37,.004,k)
    def on(g): v=g.v.copy(); D=v/np.linalg.norm(v,axis=1)[:,None]; w=(F[:3,:3]@v.T).T; L=np.linalg.norm(w,axis=1); u=w/L[:,None]; q=1/np.sqrt((u[:,0]/.47)**2+(u[:,1]/.47)**2+(u[:,2]/.30)**2); return Geo(arr(C)+u*(q*(L/.47))[:,None],g.f,g.m,g.st,g.ink,g.tc)
    if o>0:
        G+=[on(cap(.62,.476,"iris",.5)),on(cap(.62,.4755,"iris",0)),on(cap(.30 if o==1 else .22,.484,"pupil",0)),on(cap(.09,.492,"flame2",0).x(m=M(rot=(0,-20,40))))]
        r=np.random.RandomState(3)
        for k in range(12): a=k*.5236; p=[M(rot=(0,0,math.degrees(a)+8*math.sin(j*2+k)))[:3,:3]@arr([.480*math.sin(t),0,.480*math.cos(t)]) for j,t in enumerate(np.linspace(.72,1.25,5))]; G.append(on(tube(p,[.003,.006,.007,.008,.010],"vein",6,3,0.)))
    # two stone-skin lids meeting along the screen-horizontal line
    op={0:0.,1:.62,2:1.18}[o]
    for s in (1,-1):
        def lidf(U,V,s=s):
            ph=(V-.5)*math.pi*1.0; th=lerp(math.pi/2+.10,op*(1 if s>0 else .75)*np.cos(ph)**.8 if False else op,U)
            t=np.clip(th,0,2); k=np.cos(ph); a=np.arctan2(np.sin(ph),np.maximum(k,1e-6)); u=np.sin(t)*np.ones_like(ph) ; T=arr(TOWARD); R=arr(RIGHT)
            # sweep great-circle arcs between the two eye corners (on the RIGHT axis)
            lon=lerp(-math.pi/2,math.pi/2,V); el=lerp(math.pi/2+.06,op,U); X=np.sin(lon); Y=np.cos(lon)*np.sin(el)*(-s); Z=np.cos(lon)*np.cos(el); return R[0]*X*.52+T[0]*Y*.52,R[1]*X*.52+T[1]*Y*.52,.07+.345*np.maximum(Z,-.1)+.012*np.sin(U*16)*(1-U)
        g=sheet(lidf,"lidm",15,33,.045,1.1)
        if s<0: g.f=g.f[:, ::-1]
        G.append(g)
        for u in (.45,.62,.80): 
            pts=[lidf(np.array(u),np.array(v)) for v in np.linspace(.14,.86,11)]; G.append(stroke([(float(a),float(b),float(c)+.026) for a,b,c in pts],.008))
        if o or s>0:
            for v in np.linspace(.14,.86,9): a,b,c=(float(q) for q in lidf(np.array(1.),np.array(v))); dr=arr(TOWARD)*(s*.10 if o else .12)+arr(RIGHT)*(v-.5)*.12+arr([0,0,.07 if o else .015]); G.append(tube([(a,b,c+.01),arr([a,b,c+.02])+dr*.6,arr([a,b,c+.02])+dr],[.018,.013,.002],"rootd",7,3,.8))
    # roots gripping the lid stone
    for k in range(8):
        a=k*.785+.35; c,s=math.cos(a),math.sin(a); G.append(rootline([(c*.92,s*.92,-.02),(math.cos(a+.10)*.80,math.sin(a+.10)*.80,.09),(math.cos(a+.02)*.68,math.sin(a+.02)*.68,.22),(math.cos(a+.22)*.56,math.sin(a+.22)*.56,.27),(math.cos(a+.45)*.50,math.sin(a+.45)*.50,.24)],.060,k,"rootb",.012)); G.append(rootline([(math.cos(a+.10)*.80,math.sin(a+.10)*.80,.09),(math.cos(a-.12)*.72,math.sin(a-.12)*.72,.17),(math.cos(a-.28)*.62,math.sin(a-.28)*.62,.225)],.028,k+9,"rootb"))
    return G+[moss((.66*math.cos(a),.66*math.sin(a),.17),.10,k,n=9,up=(math.cos(a)*.6,math.sin(a)*.6,1)) for k,a in enumerate((-.1,-1.25,2.0,3.9))]
RL={"nail":nail,"spats":spats,"pack":pack,"locket":locket,"pallor":pallor,"gloves":gloves,"salts":salts,"jar_lid":jarlid,"button":button,"wick":wick,"tooth":tooth,"hourglass":hourglass,"glutton":glutton,"candle":candle,"truffle":rtruf,"weeds":weeds,"dandelion":rdand}
if __name__=="__main__":
    want=args() or list(RL)+["eye"]; bank3(); mat("band2","#8d4c60","#663a50"); mat("wood2","#8d5f42","#5d3c30",ns=8,var=.6); mat("rosed","#7a3350","#4a2238",var=.6)
    mat("eyew","#efe3c4","#d3bfa0",var=.4,hatch=.12,ns=4,edge=.5); mat("iris","#d59a35","#9a5a2a",var=.8,ns=7,hatch=0,edge=0,emit=.2); mat("vein","#a8484a",hatch=0,edge=0); mat("lidm","#8d7f86","#655c69",var=.55,ns=4,hatch=.4); flat("pupil","#1a1115"); out=[]
    for n in want:
        if n=="eye":
            for k,m in enumerate(("eye_shut","eye_warn","eye_open")): out.append(render_prop(m,[(gsum(eyep(k)),np.eye(4))],360,300,190,.85))
        else: out.append(render_prop("relic_"+n,[(gsum(RL[n]()),FACE)],220,220,150,.17))
    contact(out,os.path.join(TMP,"relics.png"),8,(130,130) if "eye" not in want else (235,170))
