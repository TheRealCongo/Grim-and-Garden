"""Sergeant: a barrel-chested toadstool with a waxed moustache and a pace stick."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world3 import *
setup(16); bank_w3(); extra3()
mat("scap","#b8453d","#742c38",var=.6,ns=3,hatch=.4); mat("sspot","#eadcb6","#bda488",var=.45); mat("gil","#d3b78e","#94735f",stripe=(44,.35,"#7d5c4e")); mat("stm","#ecdcb8","#bda482",var=.5,ns=4,hatch=.25); mat("bootm","#43394a","#2c2534",var=.4,gloss=.4); mat("trs","#d8caa6","#a99674",var=.5,ns=5,spots=("#8f8a5c",6,.64)); mat("glv","#efe4c6","#c3af8c",var=.4); mat("sash","#c08a35","#875a30",var=.5,ns=5); mat("stache","#6d3b33","#47272a",var=.5,ns=9,stripe=(9,.22,"#3b2024"),gloss=.3); mat("brow","#5a3230","#3d2226",var=.4)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); mat("lid","#c9a07c","#9a745a"); mat("mouth","#5a2433",hatch=0,edge=0); mat("blushm","#d98a78",hatch=0,edge=0); mat("teeth","#efe2b8","#c9b283",hatch=0,flatlit=.5); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3)
TP=[(0,-.03),(.235,-.03),(.262,.05),(.285,.16),(.345,.32),(.385,.46),(.365,.58),(.265,.67),(.16,.70),(0,.70)]
tr=lambda z: np.interp(z,[p[1] for p in TP[1:9]],[p[0] for p in TP[1:9]])
def on(a,z,l=0.): r=tr(z)+l; bx=1+.10*math.exp(-((z-.42)/.17)**2)*max(math.cos(a),0); return arr([r*.90*bx*math.cos(a),r*math.sin(a),z])
def surf(a0,a1,z0,z1,m,l,th=.018,nu=9,nv=13):
    def fn(U,V): q=np.array([[on(a,z,l) for a,z in zip(r1,r2)] for r1,r2 in zip(lerp(a0,a1,V)+0*U,lerp(z0,z1,U)+0*V)]); return q[...,0],q[...,1],q[...,2]
    return sheet(fn,m,nu,nv,th,.9)
def torso():
    def puff(v): a=np.arctan2(v[:,1],v[:,0]); k=1+.10*np.exp(-((v[:,2]-.42)/.17)**2)*np.maximum(np.cos(a),0); v[:,0]*=k; return v
    g=[lathe(TP,"navy",30,.02,5,3,ell=(.90,1)).d(puff),sheet(lambda U,V:((tr(.02)+.012+.07*U)*.92*np.cos(lerp(.95,5.33,V)),(tr(.02)+.012+.07*U)*np.sin(lerp(.95,5.33,V)),.03-U*(.17+.03*np.sin(V*31))),"navy",7,37,.020,1.)]
    g+=[surf(-.50,.50,.17,.60,"coat",.008)]+[ball(.024,"brs",9,7,0,ink=.7).x(on(s*.40,z,.026)) for s in (1,-1) for z in (.23,.34,.45,.56)]+[tube([on(-.40,z,.022),on(0,z-.016,.024),on(.40,z,.022)],.009,"belt",6,4,.6) for z in (.23,.34,.45,.56)]
    g+=[tube([on(a,.105+.008*math.sin(a*3),.016) for a in np.linspace(0,6.283,29)[:-1]],.040,"belt",8,1,.9,closed=True,flat=1.),box((.026,.10,.085),"brs",.012,ink=.9).x(on(0,.105,.040)),ball((.012,.026,.022),"coat",8,6,0,ink=.5).x(on(0,.105,.058))]
    g+=[tube([on(lerp(1.05,-.90,t),lerp(.60,.16,t),.018) for t in np.linspace(0,1,9)]+[on(lerp(-.90,-3.2,t),lerp(.16,.40,t),.018) for t in np.linspace(.15,1,8)]+[on(lerp(3.08,1.25,t),lerp(.40,.62,t),.018) for t in np.linspace(.1,.9,7)],.034,"sash",8,2,.85,flat=1.,closed=False)]
    g+=[lathe([(.165,.665),(.205,.675),(.200,.745),(.150,.755)],"coat",22,.02,2),tube([(.195*math.cos(a),.205*math.sin(a),.752) for a in np.linspace(0,6.283,21)[:-1]],.012,"brs",7,1,.8,closed=True)]
    for s in (1,-1): g+=[tube([on(s*1.0,.12,.03),on(s*1.12,.03,.05),on(s*1.05,-.05,.06)],[.034,.030,.016],"sash",7,3,.8)] if s>0 else [stroke([on(-1.6,.30,.006),on(-1.5,.24,.006),on(-1.62,.20,.006)],.007)]
    g+=[leaf(.09,.085,"strawm",0,.05,.010,[1,1,1,1],4,4,ink=.8).x(on(2.4,.30,.014),(90,0,math.degrees(2.4)+90))]
    return gsum(g)
TOR=torso()
def epaul(): return gsum([ball((.120,.130,.042),"brs",16,9,.03,3)]+[tube([(.105*math.cos(a),.115*math.sin(a),-.010),(.128*math.cos(a),.138*math.sin(a),-.070)],[.017,.013],"brs",6,1,.8) for a in np.linspace(0,6.283,15)[:-1]])
EP=epaul()
HR=.205
def fp(y,z,l=0.): return arr([math.sqrt(max(HR*HR-y*y-(z*.80)**2,.0006))+l,y,z])
def curl_(s,up,L=1.):
    return tube([fp(s*.012,-.075,.020),fp(s*.075,-.092,.045),arr((.185,s*.170*L,-.070+up*.3)),arr((.165,s*.245*L,-.020+up)),arr((.165,s*.262*L,.045+up)),arr((.172,s*.222*L,.062+up)),arr((.176,s*.212*L,.032+up))],[.030,.042,.036,.024,.016,.012,.006],"stache",9,5,1.)
def face(k):
    g=[ball((.012,.040,.028),"blushm",8,6,0,ink=0).x(fp(s*.140,-.030,-.003),(0,0,s*40)) for s in (1,-1)]
    for s,R in ((1,.062),(-1,.056)):
        c=fp(s*.085,.030,-.018); d=(1,s*.24,.22); g.append(eyeball(c,d,R,.0001 if k=="dazed" else {"roar":.22,"blow":.20,"hurt":.16}.get(k,.30)))
        if k=="dazed": F=frame_z(c,d); g.append(tube([xf(F,[(.043*t*math.cos(t*12),.043*t*math.sin(t*12),.057)])[0] for t in np.linspace(.08,1,15)],.007,"pupil",5,2,0.))
        else: g.append(lidcap(c,d,R,s*{"blow":-8,"hurt":-8,"half":14,"shut":4}.get(k,24),{"roar":.26,"blow":.26,"hurt":.26,"half":.66,"shut":.95}.get(k,.42),"lid"))
        u={"roar":-.006,"blow":.035,"hurt":.045,"dazed":.03}.get(k,0); t=.035 if k in ("blow","hurt","dazed") else 0; g.append(tube([fp(s*.022,.070+u-(0 if t else .012),.055),fp(s*.085,.112+u,.055),fp(s*.158,.100+u-t,.028)],[.020,.030,.008],"brow",8,3,.9))
    up={"roar":.035,"blow":.028,"hurt":-.05,"dazed":-.075,"tw1":.010,"tw2":.022}.get(k,0)
    for s in (1,-1): g.append(curl_(s,up,1.06 if k=="roar" else 1.))
    if k=="roar": g.append(maw(fp,.090,lambda t:-.095+.0*t,lambda t:-.205+.06*t*t,nt=3,nb=2,L=.034,tw=.018))
    elif k in("hurt","dazed"): g.append(maw(fp,.052,lambda t:-.115+.0*t,lambda t:-.175+.04*t*t,nt=1,nb=0,L=.026,tw=.016))
    elif k=="blow": g+=[ball((.045,.052,.046),"stm",11,8,.02,ink=.8).x(fp(s*.112,-.120,-.020)) for s in (1,-1)]+[tube([fp(0,-.130,.00),fp(0,-.135,.075)],[.017,.019],"brs",8,1,.9),lathe([(0,-.026),(.036,-.026),(.036,.026),(0,.026)],"brs",16,.01).x(fp(0,-.150,.112),(90,0,0))]
    else: g.append(stroke([fp(y,-.150-.8*y*y,.004) for y in np.linspace(-.05,.05,6)],.009))
    return gsum(g)
FACE={k:face(k) for k in ("calm","roar","blow","hurt","dazed","half","shut","tw1","tw2")}
CP=[(0,.115),(.16,.105),(.34,.045),(.460,-.005),(.485,.025),(.465,.110),(.375,.230),(.230,.320),(.10,.360),(0,.368)]
def cap():
    q=lathe(CP,"scap",36,.035,5,3); z=q.v[:,2]; rr=np.hypot(q.v[:,0],q.v[:,1]); lo=np.interp(rr,[p[0] for p in CP[:4]],[p[1] for p in CP[:4]])+.018; q.m=["gil" if u else "scap" for u in ((z-lo)[q.f].mean(1)<0)&(rr[q.f].mean(1)<.462)]; g=[q]; r=np.random.RandomState(4); pp=CP[4:]
    for k in range(17): a=k*2.4+r.uniform(-.25,.25); t=r.uniform(.06,.95); rad=lerp(.455,.05,t); zz=np.interp(-rad,[-p[0] for p in pp],[p[1] for p in pp]); s=r.uniform(.034,.070); g.append(ball((s,s*.88,s*.5),"sspot",10,7,.11,k,.75).x(m=frame_z((rad*math.cos(a),rad*math.sin(a),zz-.005),(math.cos(a)*rad/.46,math.sin(a)*rad/.46,.6))))
    g+=[stroke([(-.30,.24,.215),(-.36,.20,.165),(-.34,.26,.150),(-.40,.22,.105)],.008),leaf(.10,.09,"wspot",0,.1,.012,[1,1,1,1],4,4,ink=.8).x((.10,-.33,.232),(38,10,20))]
    return gsum(g)
CAP=cap(); HEADG=gsum([ball((HR,HR,HR*1.22),"stm",22,15,.03,3)]+[stroke([fp(s*.165,.0,.004),fp(s*.170,-.06,.004),fp(s*.155,-.10,.004)],.006) for s in (1,-1)])
def stick(L=1.16):
    """pace stick: two legs from one brass hinge, feet at z=0"""
    g=[tube([(0,s*.040,.05),(0,s*.034,L*.5),(0,s*.016,L*.95)],[.024,.026,.026],"wd",9,4,1.) for s in (1,-1)]+[tube([(0,s*.041,.0),(0,s*.040,.09)],[.019,.029],"brs",9,1,.9) for s in (1,-1)]
    return gsum(g+[ball((.046,.054,.060),"brs",13,9,.02).x((0,0,L)),tube([(0,-.045,L*.50),(0,.045,L*.50)],.018,"brs",8,1,.9),lathe([(0,0),(.034,.0),(.040,.03),(.020,.055),(0,.06)],"brs",12,.02).x((0,0,L+.045))])
STK=stick(); FIST=gsum([ball((.078,.070,.072),"glv",13,9,.05,2),stroke([(.070,-.03,.03),(.078,-.03,-.02)],.006,1),stroke([(.070,.01,.034),(.080,.01,-.02)],.006,1)])
BOOTG=gsum([lathe([(0,.04),(.090,.04),(.086,.16),(.100,.245),(.075,.25),(0,.24)],"bootm",17,.02,2,2),ball((.140,.092,.066),"bootm",16,10,.03).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.044)],-1)).x((.050,0,.044))])
STAR=gsum([ball(.040,"star",10,7,0,ink=.9)]+[tube([arr(d)*.02,arr(d)*.095],[.027,.002],"star",6,1,.8) for d in [(math.sqrt(1-z*z)*math.cos(k*2.4),math.sqrt(1-z*z)*math.sin(k*2.4),z) for k,z in [(k,1-2*(k+.5)/12) for k in range(12)]]])
DUST=[ball(1.,"clod",10,8,.18,k,.9) for k in range(3)]; NOTE=gsum([tube([(0,-.05,0),(0,0,.035),(0,.05,0)],[.004,.014,.004],"lampg",7,4,.9)])
FT0=((.02,.145,0.,0.),(.02,-.145,0.,0.))
def build(z=.36,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),face="calm",cz=0.,cr=(0,0,0),feet=FT0,st=((.20,-.50,.0),(-.06,.02,1.),(0.,1.,0.)),gR=.92,gL=1.,gl=0.,hL=(-.10,.46,.10),stars=-1.,dust=-1.,blow=-1.):
    """st: foot of the stick on the ground (world), direction, side; gR/gL: hand places along it; gl: 1 = left hand on the stick, 0 = at hL"""
    w=1/math.sqrt(sq); B=M((x,0,z),rot); T=B@M(sc=(w,w,sq)); I=np.eye(4); H=B@M((.045,0,.86*sq),arr(hd)+arr((0,-3,0))); C=H@M((-.035,0,.175+cz),arr(cr)+arr((0,-9,0))); out=[(TOR,T),(HEADG,H),(FACE[face],H),(CAP,C)]
    p,d,r=st; d=arr(d)/np.linalg.norm(d); S0=frame_z(p,d,r); out.append((STK,S0)); inv=np.linalg.inv(B); at=lambda g:xf(S0,[(0,0,g)])[0]
    for s in (1,-1):
        h=at(gR) if s<0 else lerp(xf(B,[hL])[0],at(gL),gl); sh=xf(T,[(-.01,s*.345,.555)])[0]; e=ik(sh,h,.285,.285,(-.5,s*1.,-.45)); u=(h-e)/max(np.linalg.norm(h-e),1e-6)
        out+=[(tube([sh-(e-sh)*.10,lerp(sh,e,.5),e,lerp(e,h,.5),h-u*.06],[.125,.128,.108,.100,.098],"navy",13,4,1.1),I),(tube([h-u*.125,h-u*.045],[.112,.116],"coat",13,1,1.),I),(EP,T@M((-.01,s*.330,.650),(s*-16,0,0)))]
        F=frame_z(h+u*.012,u); out.append((FIST,F@M(rot=(0,-90,0))))
        ax=e-sh; ax/=np.linalg.norm(ax); lat=arr([.35,s*1.,.0]); lat-=ax*(lat@ax); lat/=np.linalg.norm(lat); fw=np.cross(ax,lat); m0=lerp(sh,e,.62)        # chevrons
        for q in (0,1,2): b=m0+ax*(q*.050-.03); out.append((tube([b+lat*.094+fw*.085-ax*.030,b+lat*.138+ax*.022,b+lat*.094-fw*.085-ax*.030],.012,"brs",6,2,.8),I))
        fx,fy,fz,fr=feet[0 if s>0 else 1]; R=M((fx+x*.6,fy,fz),(0,fr,s*12)); an=xf(R,[(0,0,.22)])[0]; hp=xf(T,[(0,s*.140,.02)])[0]; k=ik(hp,an,.13,.13,(1,s*.2,.2)); out+=[(tube([hp,k,an],[.140,.125,.100],"trs",12,3,1.),I),(BOOTG,R)]
    if stars>=0:
        for k in range(5): a=stars+k*1.257; out.append((STAR,B@M((.05+.50*math.cos(a),.50*math.sin(a),1.06+.05*math.sin(a*2)))))
    if dust>=0:
        r=np.random.RandomState(6); c=at(.0); c[2]=0
        for k in range(16): a=k*2.4; q=lerp(.12,.42,dust)*r.uniform(.6,1.2); s=r.uniform(.022,.055)*max(.02,1-max(0,dust-.5)*r.uniform(1.4,1.9)); out.append((DUST[k%3],M(c+arr([q*math.cos(a),q*math.sin(a),.02+lerp(.12,.34,dust)*r.uniform(.1,1.)]),(k*20,0,k*50),s)))
    if blow>=0:
        for dy,dz in ((.95,.30),(1.0,-.10),(-.95,.30),(-1.0,-.10)):          # short strokes to both sides, clear of the moustache
            d_=arr((.25,dy,dz)); p=arr((.24,0,-.10))+d_*(.31+.08*blow); out.append((tube([p,p+d_*.055,p+d_*.12],[.005,.016,.005],"lampg",7,2,.9),H))
    return out
REST = dict(z=.36, x=0., rot=(0.,0.,0.), sq=1., hd=(0.,0.,0.), face="calm", cz=0., cr=(0.,0.,0.), feet=FT0, st=((.20,-.50,.0),(-.06,.02,1.),(0.,1.,0.)), gR=.92, gL=1., gl=0., hL=(-.10,.46,.10), stars=-1., dust=-1., blow=-1.)
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def cl(v,a): return float(np.clip(v,-a,a))
def body(d):                      # the stick given in body space -> world
    B = M((d["x"],0,d["z"]),d["rot"]); p,q,r = d["st"]; return {**d,"st":(tuple(xf(B,[p])[0]),tuple(B[:3,:3]@arr(q)),tuple(B[:3,:3]@arr(r)))}
def spring(D, dt, loop):          # the big cap wobbles on his head like a plate
    a = lag(D,lambda d:d["rot"][1]+.6*d["hd"][1]+90*d["x"],dt,2.4,.20,loop); b = lag(D,lambda d:d["rot"][0]+.6*d["hd"][0],dt,2.4,.22,loop); c = lag(D,lambda d:d["z"]+.8*d["sq"],dt,3.0,.20,loop)
    for d,x,y,z in zip(D,a,b,c): d["cr"] = (d["cr"][0]-.6*cl(y,14),d["cr"][1]-.5*cl(x,24)+40*cl(z,.10),0.); d["cz"] = max(-.02,d["cz"]-.55*cl(z,.14))
    if not loop: ease_out(D,"cr",(0.,0.,0.),3); ease_out(D,"cz",0.,3)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle":            # chest out, chest in; the moustache twitches
        D = []
        for i,w in enumerate(T): b = breath(w); D.append(K(z=.36+.004*b, sq=1+.035*b, hd=(2*math.sin(w-.6),b,5*math.sin(w-.9)), cr=(2*math.sin(w-1.),2*math.sin(w-1.3),0), hL=(-.10,.46,.10+.010*b), face=lids(i) or {3:"tw1",4:"tw2",5:"tw1",6:"tw2",7:"tw1"}.get(i,"calm")))
        return D
    if an=="walk":            # struts, stick swinging
        D = []
        for w in T:
            ft = []; c = math.cos(w)
            for s_ in (1,-1): p = w+(0 if s_>0 else math.pi); u = max(0,math.sin(p)); ft.append((.02+.17*math.cos(p),s_*.145,.14*u,-26*u+8*max(0,-math.cos(p))))
            b = abs(math.sin(w)); D.append(body(K(z=.355+.045*b**.9, rot=(4*c,-5+1.5*math.cos(2*w),-7*c), sq=.96+.07*b, hd=(-3*c,3,7*c), feet=tuple(ft), st=((.10+.26*c,-.60,-.30+.07*c*c),(-.55*c,-.02,1),(0,1,0)), gR=.70, hL=(-.14*c,.50,.06+.05*c*c))))
        return D
    WE = body(K(z=.37, x=-.05, rot=(0,-12,0), sq=1.05, hd=(0,8,0), face="roar", feet=((.13,.16,0,0),(-.12,-.16,0,0)), st=((-.64,-.44,1.36),(.92,.14,-.58),(0,1,0)), gR=.66, gL=.90, gl=1.))
    if an=="windup":          # knees, then the stick goes over the shoulder with both hands
        MID = body(K(z=.37,x=-.02,rot=(0,-6,0),sq=1.02,feet=((.07,.15,0,0),(-.06,-.15,0,0)),st=((.10,-.52,.86),(.25,.32,.92),(0,1,0)),gR=.74,gL=.95,gl=.85))
        OV = body(K(z=.385,x=-.07,rot=(0,-16,0),sq=1.09,hd=(0,9,0),feet=((.13,.16,0,0),(-.12,-.16,0,0)),st=((-.68,-.44,1.33),(.93,.14,-.52),(0,1,0)),gR=.66,gL=.90,gl=1.))
        D = shots([(0.,K()),(.13,K(z=.325,sq=.93,rot=(0,5,0),hd=(0,4,0),gR=.86,hL=(.16,.34,.20))),(.30,MID),(.46,OV),(.64,WE),(1.,WE)],n)
        for i,d in enumerate(D): j = shiver(i,n,.6,.009); d["rot"] = (110*j,d["rot"][1],160*j); p,q,r = d["st"]; d["st"] = ((p[0],p[1]+2*j,p[2]+2*j),q,r); d["face"] = "roar" if i>2 else "calm"
        return D
    if an=="attack":          # down in two frames, the stick bounces, he stands it up again
        F1 = ((.16,.16,.05,-10),(-.16,-.16,.04,22)); F2 = ((.20,.17,0,0),(-.18,-.16,.03,26))
        D = shots([(0.,WE),(.11,body(K(z=.41,x=.06,rot=(0,7,0),sq=1.08,hd=(0,-6,0),cz=.03,feet=F1,st=((.66,.10,1.20),(-.82,-.18,-.42),(0,1,0)),gR=.76,gL=1.04,gl=1.))),(.21,K(z=.295,x=.10,rot=(0,21,0),sq=.85,hd=(0,-14,0),cr=(0,6,0),feet=F2,st=((1.02,.16,.03),(-.80,-.17,.50),(0,1,0)),gR=.76,gL=1.02,gl=1.)),(.34,K(z=.335,x=.09,rot=(0,15,0),sq=.98,hd=(0,-10,0),feet=F2,st=((1.02,.16,.13),(-.80,-.17,.54),(0,1,0)),gR=.76,gL=1.02,gl=1.)),(.48,K(z=.315,x=.08,rot=(0,15,0),sq=.93,hd=(0,-9,0),feet=((.18,.165,0,0),(-.15,-.16,.01,10)),st=((1.00,.15,.03),(-.80,-.17,.54),(0,1,0)),gR=.76,gL=1.02,gl=1.)),(.72,K(z=.365,x=.02,rot=(0,2,0),sq=1.04,hd=(0,-2,0),feet=((.07,.15,.02,0),(-.05,-.15,0,0)),st=((.52,-.28,.05),(-.40,-.12,.90),(0,1,0)),gR=.86,gL=1.02,gl=.35)),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "roar" if i<6 else "calm"; d["dust"] = (-1.,.1,.35,.55,.7,.82,.95,-1.,-1.,-1.)[i]
        return D
    if an=="whistle":         # a great breath, the whistle, one long blast that shakes the cap
        BL = body(K(z=.365,rot=(0,-7,0),sq=1.08,hd=(0,-4,0),cz=.01,st=((.10,-.62,.34),(-.05,-.16,1),(0,1,0)),gR=.30,hL=(.32,.16,.62)))
        D = shots([(0.,K()),(.18,body(K(z=.35,rot=(0,3,0),sq=.96,hd=(0,3,0),st=((.14,-.58,.0),(-.05,-.08,1),(0,1,0)),gR=.62,hL=(.26,.26,.44)))),(.34,{**BL,"sq":1.11}),(.75,{**BL,"sq":1.02,"rot":(0,-2,0)}),(1.,K())],n)
        for i,d in enumerate(D):
            on_ = 2<=i<=7; j = .010*(-1)**i if on_ else 0; d["face"] = "blow" if on_ else "calm"; d["blow"] = (i-2)/3. if on_ else -1.; d["cr"] = (300*j,d["cr"][1],0); d["cz"] += abs(j)*1.5*on_
        return D
    if an=="dazed": return [K(z=.31+.008*math.sin(2*w), rot=(6*math.sin(w),7+2*math.cos(w),0), sq=.93+.02*math.sin(2*w), hd=(11*math.sin(w-.7),-13+3*math.cos(w-.5),8*math.cos(w-.7)), face="dazed", cz=.03, cr=(9*math.sin(w-1.4),-10+4*math.cos(w-1.),0), feet=((.08,.17,0,0),(-.05,-.17,0,0)), st=((.42,-.52,.0),(-.30+.05*math.cos(w),.10+.08*math.sin(w),1),(0,1,0)), gR=.90, hL=(.16,.50,.06+.03*math.sin(w)), stars=1.2566*i/n) for i,w in enumerate(T)]
    return [body(K(z=.36+.012*math.cos(w), x=-.06-.02*math.cos(w), rot=(7+4*math.sin(w),-15-3*math.cos(w),6), sq=.91+.03*math.sin(w), hd=(8+4*math.sin(w),-8-3*math.cos(w),-8), face="hurt", cz=.08+.02*math.cos(w), cr=(12+5*math.sin(w),-14-5*math.cos(w),0), feet=((.12,.16,.06+.02*math.sin(w),-20),(-.05,-.16,0,0)), st=((.26,-.72,.02),(.05,-.35,1),(0,1,0)), gR=.55, hL=(.20,.56,.62+.03*math.sin(w)))) for w in T]
_p = animator(build,frames,spring=spring,dts={"walk":1/18,"windup":.08,"attack":.04,"whistle":.04}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,20),("windup",10,15),("attack",10,25),("whistle",10,25),("dazed",16,15),("hurt",4,20)]; a = args()
    render_char("sergeant", pose, A, 640,660,480,.52, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
