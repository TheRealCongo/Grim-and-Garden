"""Storybook scenery: crooked trees, toadstools, headstone, lamp. args = asset names"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
Z=arr([0,0,1.]); R=RIGHT; T=TOWARD
def bank4():
    bank2(); mat("knot","#4f3c38","#3c2d2d",hatch=0,edge=0); mat("bark","#8b715f","#5e4a45",ns=5,var=.6,stripe=(9,.22,"#4d3b38"),hatch=.42); mat("rootb","#98795f","#66503f" if 0 else "#665046",ns=5,var=.65,stripe=(7,.22,"#523f38"),hatch=.42); mat("hollow","#171016",hatch=0,edge=0,flatlit=1.)
    mat("lfa","#cf7a38","#a24f32",var=.6); mat("lfb","#c49a48","#946a38",var=.6); mat("lfd","#6b5a4c","#463b38",var=.6); mat("rag","#a04038","#6e2d30",var=.6); mat("capr","#a94a3c","#702f38",var=.62,ns=3.5,hatch=.40); mat("wart","#ddd4c0","#a79d92",var=.5); mat("stalk","#d8cbb0","#a09080",var=.65,ns=4,hatch=.36); mat("gill","#b39c86","#80695f",stripe=(42,.35,"#66524f"))
    mat("grave","#9a958f","#69666f",var=.65,ns=3.5,hatch=.44); mat("carve","#2f2933",hatch=0,edge=0,flatlit=.7); mat("moss","#6b7350","#454d3c",var=.6); mat("lichen","#7f8658","#5d6447",var=.6); mat("waxb","#e9dfc6","#b7ab98",var=.4,hatch=.25)
    mat("flame","#f9bf45","#ee7f2c",emit=.8,hatch=0,edge=.2,tn=0); mat("glowc","#ecd98a","#cdb45c",emit=.36,hatch=.15,edge=.5,var=.55,ns=4); mat("glows","#b9b492","#82805f" if 0 else "#83806c",hatch=.4,var=.65)
def spiral(p,d,side,Rr,r0,m,seed,turns=2.0):
    """long tapering tip that rolls into a tight curl"""
    d=arr(d)/np.linalg.norm(d); s=arr(side); s=s-d*(s@d); s/=np.linalg.norm(s); c=arr(p)+s*Rr; q=[]
    for u in np.linspace(0,1,16): a=u*turns*2*math.pi; rr=Rr*(1-.86*u); q.append(c-s*rr*math.cos(a)+d*rr*math.sin(a))
    return tube(q,list(np.linspace(r0,r0*.22,16)),m,8,4,.9,seed=seed)
def limb(p,d,L,w,sg,m,r,G,tips,curlR,depth=1):
    """thin branch: sags, lifts, then curls; small twigs on the way"""
    d=arr(d)/np.linalg.norm(d); s=np.cross(CDIR,d); s/=np.linalg.norm(s); s=s*sg; q=[p-d*w,p+d*L*.30-s*L*.10,p+d*L*.62+s*L*.07,p+d*L+s*L*.02]; G.append(tube(q,[w,w*.70,w*.52,w*.36],m,9,6,1.,wobble=.18,seed=int(L*997))); dd=q[3]-q[2]; dd/=np.linalg.norm(dd)
    G.append(spiral(q[3]-dd*.02,dd,s,curlR,w*.36,m,int(L*31),r.uniform(1.7,2.3))); tips.append((q[3]+s*curlR*2,dd))
    if depth:
        for u,sd in ((.40,1),(.72,-1)):
            b=q[0]+(q[3]-q[0])*u; limb(b,d*.6-s*sd*.8+T*r.uniform(-.2,.2),L*r.uniform(.30,.48),w*.45,-sg*sd,m,r,G,tips,curlR*r.uniform(.35,.55),0)
def tree_s(seed=3,m="bark"):
    r=np.random.RandomState(seed); G=[]; tips=[]
    for k in range(8):       # roots like fingers
        a=k*.785+r.uniform(-.2,.2); c,s=math.cos(a),math.sin(a); L=r.uniform(.46,.68); G.append(tube([(c*.06,s*.06,.30),(c*L*.35,s*L*.35,.15),(c*L*.62,s*L*.62,.10),(math.cos(a+.3)*L*.86,math.sin(a+.3)*L*.86,.03),(math.cos(a+.7)*L,math.sin(a+.7)*L,-.02)],[.10,.062,.045,.028,.005],m,9,5,1.,wobble=.16,seed=k))
    TR=[Z*-.02,Z*.34-R*.05,Z*.74+R*.09,Z*1.10+R*.02,Z*1.42-R*.16,Z*1.70-R*.12]; G.append(tube(TR,[.19,.135,.172,.110,.085,.058],m,16,8,1.1,wobble=.16,seed=seed))
    f=lambda x,z,l=0.: R*(.075+x)+Z*z+T*(math.sqrt(max(.170**2-x*x,.0005))+l)      # faint face in the swollen knot
    for x,z,a,b,t in ((-.070,.80,.026,.042,24),(.066,.825,.032,.048,-20)): G.append(ball((b,a,.022),"knot",14,10,.14,int(z*99),.4).x(m=frame_z(f(x,z,-.008),T,Z)@M(rot=(0,0,t)))); G.append(tube([f(x-.055,z+.05-.0008*t,.004),f(x,z+.085,.010),f(x+.055,z+.05+.0008*t,.004)],[.006,.017,.006],m,7,3,.8))
    G.append(tube([f(x,.665-.5*x*x+.010*math.sin(x*60),.0) for x in np.linspace(-.07,.08,7)],[.002,.008,.010,.011,.010,.007,.002],"knot",7,2,0.))
    for p,d,L,w,sg,cr in ((TR[5],-R*.75+Z*.8,.50,.058,-1,.13),(TR[5],R*.8+Z*.75,.56,.058,1,.15),(TR[4],-R*1.+Z*.18,.56,.054,1,.11),(TR[3],R*1.+Z*.42,.55,.058,-1,.12),(TR[4]+Z*.12,T*.5-R*.1+Z*.7,.40,.034,1,.09)): limb(arr(p),d,L,w,sg,m,r,G,tips,cr)
    for k in range(13): p,d=tips[k%len(tips)]; p=p+arr([r.uniform(-.05,.05),r.uniform(-.05,.05),r.uniform(-.06,.04)]) if k>8 else p; G.append(leaf(r.uniform(.17,.23),.078,("lfa","lfb","lfa","lf2")[k%4],-.5,.4,.011,[.08,.6,.95,1,.8,.45,.05],11,7,.25,k).x(p+arr([0,0,-.03]),(20,62,-50+k*17)))
    for k in range(4): a=r.uniform(-2.2,.6); G.append(leaf(.16,.065,("lfa","lfb","lf2")[k%3],.4,.5,.010,[.08,.6,.95,1,.8,.45,.05],10,7,.25,k+50).x((.55*math.cos(a),.55*math.sin(a),.02),(6,-4,r.uniform(0,360))))
    return G
def roots_s():
    """a leaning arch of gripping roots"""
    r=np.random.RandomState(6); G=[]; P=[-R*.52,-R*.60+Z*.55,-R*.44+Z*1.20,-R*.02+Z*1.86,R*.40+Z*1.62,R*.52+Z*.95,R*.40+Z*.42,R*.50-Z*.02]
    for k in range(5):
        q=[arr(p)+(R*.4+T)*.090*math.cos(i*1.35+k*1.257)+Z*.085*math.sin(i*1.35+k*1.257)+r.uniform(-.03,.03,3) for i,p in enumerate(P)]; q[0][2]=q[-1][2]=-.03; G.append(tube(q,[.082,.066,.058,.050,.052,.056,.062,.070],"rootb",10,7,1.,wobble=.18,seed=k))
    for sx in (-.52,.50):
        for k in range(7): a=k*.9+.2; c,s=math.cos(a),math.sin(a); L=r.uniform(.24,.38); b=R*sx; G.append(tube([b+arr([c*.03,s*.03,.22]),b+arr([c*L*.45,s*L*.45,.13]),b+arr([c*L*.8,s*L*.8,.07]),b+arr([c*L*1.05,s*L*1.05,-.03])],[.058,.036,.026,.004],"rootb",8,5,.95,seed=k))
    for p,d,s,Rr,w in ((-R*.42+Z*1.30,-R*.5+Z*1.,-R,.20,.046),(-R*.02+Z*1.92,-R*.2+Z,R,.17,.042),(R*.44+Z*1.62,R*.8+Z*.7,R*.3-Z,.18,.044),(R*.54+Z*.95,R+Z*.3,Z,.10,.030),(-R*.58+Z*.62,-R+Z*.3,-Z,.09,.028)): G+= [tube([arr(p),arr(p)+arr(d)*.10,arr(p)+arr(d)*.22],[w*1.3,w*1.1,w],"rootb",8,4,.95),spiral(arr(p)+arr(d)*.20,d,s,Rr,w,"rootb",4,2.1)]
    for k,x in enumerate((-.30,-.16,-.03,.10,.22,.32)):      # hanging fingers
        z=np.interp(x,[-.45,0,.4],[1.22,1.80,1.58]); L=(.42,.66,.50,.74,.46,.34)[k]; b=R*x+Z*z+T*.03; G.append(tube([b,b+R*.03-Z*L*.35+T*.03,b-R*.02-Z*L*.68+T*.05,b+R*.035-Z*L+T*.10],[.026,.019,.017,.002],"rootb",7,5,.85,wobble=.2,seed=k)); G.append(ball(.024,"rootb",8,6,.1,ink=.7).x(b-R*.01-Z*L*.62+T*.045))
    b=R*.10+Z*1.70+T*.06; G+=[tube([b+R*.03*math.cos(a)+Z*(.0+.012*math.sin(a))-Z*.28 for a in np.linspace(0,5.6,8)],.016,"rag",7,2,.8)]+[sheet(lambda U,V,s=s,L=L:(b[0]+R[0]*((V-.5)*.07*(1+.4*U)+s*U*.07)+T[0]*.03,b[1]+R[1]*((V-.5)*.07*(1+.4*U)+s*U*.07)+T[1]*.03,b[2]-.29-U*L-.05*np.abs(V-.5)*2*U),"rag",8,5,.012,.8) for s,L in ((-1,.24),(1,.17))]
    return G+[moss(R*x+Z*z,.08,k,n=7) for k,(x,z) in enumerate(((-.50,1.1),(.10,1.90),(.47,1.45)))]
def toad_s(h,rc,rs,cap,seed,lean,droop=.55,warts=7,tilt=12,hc=.75):
    """long bent stem, sagging cap with a dripping hem"""
    r=np.random.RandomState(seed); a0=math.atan2(lean[1],lean[0]); L=arr([lean[0],lean[1],0]); S=np.cross(Z,L); S/=max(np.linalg.norm(S),1e-6)
    P=[arr([0,0,-.02]),Z*h*.28-L*.60+S*.03,Z*h*.62+L*.10-S*.03,Z*h+L]; G=[tube(P,[rs*1.5,rs*.80,rs*.62,rs*.85],"stalk",13,7,1.,wobble=.14,seed=seed)]
    pr=[(0,.03),(rs*.9,.03),(rc*.70,.0),(rc*.97,-.05*rc),(rc*1.0,.02*rc),(rc*.93,.22*rc),(rc*.70,hc*rc*.72),(rc*.38,hc*rc*1.10),(rc*.12,hc*rc*1.34),(0,hc*rc*1.38)]; c=lathe(pr,cap,44,.06,seed+1,3); z=c.v[:,2]; rr=np.hypot(c.v[:,0],c.v[:,1]); un=((z[c.f].mean(1)<.03)&(rr[c.f].mean(1)<rc*.93)); c.m=["gill" if u else cap for u in un]
    W=[]; pr2=pr[5:]
    for k in range(warts): a=k*2.4+r.uniform(-.3,.3); t=r.uniform(.08,.9); rad=lerp(rc*.90,rc*.15,t); zz=np.interp(-rad,[-p[0] for p in pr2],[p[1] for p in pr2]); s=rc*r.uniform(.06,.14); W.append(ball((s,s*.8,s*.4),"wart",9,7,.14,k,.7).x(m=frame_z((rad*math.cos(a),rad*math.sin(a),zz-.004),(math.cos(a)*rad/rc,math.sin(a)*rad/rc,.6))))
    def sag(v): q=np.hypot(v[:,0],v[:,1])/rc; a=np.arctan2(v[:,1],v[:,0]); v[:,2]-=droop*rc*q**3*(1+.35*np.sin(a*3+seed)+.38*np.maximum(np.sin(a*9+seed),0)**2); return v
    c=gsum([c]+W).d(sag); d=P[3]-P[2]; d/=np.linalg.norm(d); return gsum(G+[c.x(m=frame_z(P[3],lerp(Z,d,.55),arr([1,0,0])))]+[tube([P[3]-Z*.02+arr([math.cos(b),math.sin(b),0])*rc*.45,P[3]-Z*(.12+.05*k)+arr([math.cos(b),math.sin(b),0])*rc*.47],[.010,.002],"gill",6,1,.6) for k,b in enumerate((-.8,-.2,-1.5))])
def fung_s(): return [toad_s(1.58,.60,.118,"capr",1,R*-.17,.24,15,hc=.56), toad_s(.92,.31,.070,"capr",5,R*.28+T*.05,.30,9,hc=.6).x(R*.18+T*.20), toad_s(.56,.20,.048,"capr",9,-R*.14,.34,6,hc=.65).x(-R*.26+T*.30), toad_s(.36,.13,.034,"capr",12,R*.12,.6,3).x(R*.05+T*.42)]+[moss((.24*math.cos(k*1.3),.24*math.sin(k*1.3),.02),.08,k,n=7) for k in range(5)]+[tube([R*x+T*y+Z*.05,R*(x*1.5)+T*(y+.10)+Z*.05,R*(x*1.9)+T*(y+.05)-Z*.02],[.030,.020,.003],"stalk",7,4,.85) for x,y in ((.16,.1),(-.17,.12))]
def grave_s():
    g=gsum(GR0()).x(rot=(-4,6,0)); g=g.d(lambda v: np.stack([v[:,0],v[:,1]*(.90+.06*np.clip(v[:,2],0,1.4))+.05*np.clip(v[:,2]-.2,0,2)**1.7,v[:,2]*1.06],-1)).x(rot=(6,-6,0)); f=lambda y,z,x=.10:(x-.115*z,y+.17*z*.35,z)
    G=[g,tube([f(-.30,1.12,.24),f(-.20,.98,.235),f(-.24,.86,.23),f(-.12,.76,.225)],[.004,.009,.010,.003],"hollow",6,3,0.)]
    for a,h,k in ((.36,.62,1),(-.40,.44,-1),(.10,.20,-1)): b=arr([.26,a,-.02]); G+=[tube([b,b+arr([.02,.02*k,h*.35]),b+arr([-.05,-.05*k,h*.75]),b+arr([-.07,-.02*k,h])],[.040,.030,.022,.017],"rootb",9,5,.95,wobble=.18,seed=int(h*99)),spiral(b+arr([-.07,-.02*k,h-.02]),(-.05,.05*k,1),(0,k,.1),.075,.017,"rootb",3,1.9)]
    G+=[tube([(.20,.42,.0),(.30,.10,.05),(.28,-.20,.03),(.36,-.44,-.02)],[.030,.034,.028,.005],"rootb",8,5,.95,wobble=.18)]
    for x,y,h in ((.40,-.16,.17),(.44,-.03,.10)): G+=[lathe([(0,0),(.055,0),(.047,.02),(.042,h*.7),(.044,h),(.02,h-.012),(0,h-.014)],"waxb",12,.10,3).x((x,y,0)),tube([(x,y,h-.01),(x+.004,y,h+.025)],[.006,.004],"inkline",6,1,.5),ball((.022,.022,.052),"flame",10,8,0,ink=.7,fn=lambda c:np.stack([c[:,0]*(1-.5*np.clip(c[:,2],0,1)),c[:,1]*(1-.5*np.clip(c[:,2],0,1)),c[:,2]],-1)).x((x,y,h+.065))]
    return G
def lamp_s():
    G=[ball((.24,.22,.05),"soilp",20,8,.18,3,.8)]
    for k,(x,y,h,Rc,l) in enumerate(((0,-.05,.90,.195,-.12),(.13,.02,.62,.150,.17),(-.14,.05,.46,.125,-.13),(.04,.17,.29,.092,.08))):
        P=[R*x+T*y,R*(x-l*.35)+T*y+Z*h*.35,R*(x+l*.10)+T*y+Z*h*.75,R*(x+l*.75)+T*(y+.02)+Z*h,R*(x+l*1.25)+T*(y+.04)+Z*(h-.05)]; G.append(tube(P,[.052,.036,.028,.026,.030],"glows",10,7,.95,wobble=.14,seed=k))
        def sag(v,Rc=Rc,k=k): q=np.hypot(v[:,0],v[:,1])/Rc; a=np.arctan2(v[:,1],v[:,0]); v[:,2]-=.28*Rc*q**3*(1+.5*np.maximum(np.sin(a*7+k),0)); return v
        G.append(lathe([(0,.0),(Rc*.7,-.01),(Rc*.98,-.03),(Rc*1.0,.02),(Rc*.90,Rc*.48),(Rc*.62,Rc*.92),(Rc*.24,Rc*1.22),(0,Rc*1.28)],"glowc",30,.05,k+3,3).d(sag).x(P[4]-Z*.02,(0,0,0)).x(rot=(0,0,0)))
    return G+[moss((.05,-.02,.04),.16,3,n=10)]
# ------------------------------------------------------------------ helpers
def onsurf(g,a,b,l=.0):
    """point on the camera side of geometry g at screen position (a right, b up), in units"""
    n=g.normals(); fr=(n@CDIR)>.10; V=g.v[fr]; j=np.argmin(((V@RIGHT)-a)**2+((V@CUP)-b)**2*1.0-(V@CDIR)*.0008); q=V[j]; return q+RIGHT*(a-q@RIGHT)+CUP*((b-q@CUP)/(CUP@CUP))+CDIR*l
def socket(g,a,b,w,h,t=0,ember=None):
    """hollow eye pressed into g; optional tiny glow"""
    o=[ball((w,h,.022),"hollow",16,10,.13,int(abs(a)*999+b*99),.9).x(m=frame_z(onsurf(g,a,b,.004),CDIR,RIGHT)@M(rot=(0,0,t)))]
    if ember: o.append(ball(.014,ember,8,6,0,ink=0).x(onsurf(g,a+.004,b-.004,.034)))
    return o
def grin(g,a,b,w,dip,n=11,th=.013,stitch=False):
    """jagged slit mouth; stitch = sewn shut"""
    X=np.linspace(-w,w,n); f=lambda x:b-dip*(1-(x/w)**2)+.10*x
    if stitch: return [tube([onsurf(g,a+x,f(x),.006) for x in X],[th*.3]+[th*.7]*(n-2)+[th*.3],"hollow",6,2,0.)]+[stroke([onsurf(g,a+x-.004,f(x)+.030,.010),onsurf(g,a+x+.006,f(x)-.030,.010)],.0055,1) for x in X[1:-1:2]]
    return [tube([onsurf(g,a+x,f(x)+.020*(-1)**i,.004) for i,x in enumerate(X)],[th*.3]+[th*(1.25 if i%2 else .85) for i in range(n-2)]+[th*.3],"hollow",7,1,.6)]
def lean(G,ax,ay,twist=0.,p=1.5):
    """whole prop goes crooked: ax to the right on screen, ay towards the viewer, per unit height"""
    g=gsum(G) if isinstance(G,list) else G
    def f(v): z=np.maximum(v[:,2],0); d=np.outer(ax*z**p+.03*np.sin(z*7),RIGHT)+np.outer(ay*z**p,TOWARD); a=twist*z; x=v[:,0]*np.cos(a)-v[:,1]*np.sin(a); y=v[:,0]*np.sin(a)+v[:,1]*np.cos(a); return np.stack([x,y,v[:,2]],-1)+d
    return g.d(f)
def tendril(b,d,h,w,seed,m="rootb",Rr=.06):
    """a root finger that rises from b and curls"""
    b=arr(b); d=arr(d); r=np.random.RandomState(seed); s=np.cross(d/np.linalg.norm(d),CDIR); e=b+d*h; q=[b,b+d*h*.35+s*h*.10,b+d*h*.72-s*h*.06,e]; return [tube(q,[w,w*.8,w*.62,w*.5],m,8,5,.95,wobble=.18,seed=seed),spiral(e-d*.01,d,s*r.choice([-1,1]),Rr,w*.5,m,seed,1.9)]
def bank5():
    bank4()
    # the three families keep their colour (the page shader halves it)
    mat("rot","#9dbf3f","#647f2c",var=.6,tn=0); mat("rotc","#6d7434","#454a28",var=.5,tn=0); mat("mgreen","#76913a","#475c28",var=.7,tn=0); mat("mgreen2","#a9c94a","#6f8c34",var=.6,tn=0)
    mat("flower","#c04f9f","#7a2f76",var=.55,tn=0); mat("mpur","#96498a","#5c2a5e",var=.7,tn=0); mat("mpur2","#cf68ae","#8a3f86",var=.6,tn=0); mat("fcore","#e6bf52",hatch=0,flatlit=.4,tn=0)
    mat("tuber","#dcb163","#a27a3e",var=.6,ns=7,tn=0); mat("mtan","#bb9150","#7f5c33",var=.7,tn=0); mat("mtan2","#e3bf78","#ad854a",var=.6,tn=0); mat("claw","#ecd29a","#b48d55",var=.5,ns=8,rings=(22,.22,"#a37d4d"),tn=0); mat("shell","#d3a45a","#8d6233",var=.55,rings=(7,.25,"#6d4a2b"),tn=0)
    mat("pump","#c9702e","#853c24",var=.7,ns=3,hatch=.36,tn=.1); mat("petal","#b98a3c","#6d4a2c",var=.7,tn=.2); mat("pur","#6f5480","#43324f",var=.7,ns=3.5,hatch=.4); mat("glow","#b9d977","#83a54c",emit=.4,hatch=0,tn=0)
    mat("gold","#f0c355","#cf9238",emit=.45,hatch=0,edge=.4,var=.5,tn=0); mat("goldw","#fbeab0","#f0c964",emit=.6,hatch=0,edge=.2,tn=0); mat("jam","#a8323f","#6a1f38",var=.6,ns=5,gloss=.6,tn=0); mat("spore","#cfe68a","#93b95c",emit=.35,hatch=0,edge=.5,var=.6,ns=3,tn=0); mat("goo","#a7cf57","#6f9f3c",emit=.35,hatch=0,gloss=.5,tn=0)
# ------------------------------------------------------------------ more trees and stones
def fung1_s(): return [toad_s(1.70,.32,.075,"pur",21,R*.36,.30,9,hc=1.25), toad_s(1.12,.25,.055,"pur",25,-R*.42,.35,7,hc=1.2).x(-R*.10+T*.18), toad_s(.62,.16,.038,"pur",29,R*.20,.4,5,hc=1.2).x(R*.26+T*.22), toad_s(.36,.11,.030,"pur",33,-R*.10,.4,3,hc=1.1).x(R*.02+T*.42)]+[moss((.22*math.cos(k*1.3),.22*math.sin(k*1.3),.02),.08,k,n=7) for k in range(5)]
def pumpkin_s():
    def rib(v): a=np.arctan2(v[:,1],v[:,0]); k=1-.17*np.abs(np.cos(a*4.5))**5; v[:,0]*=k; v[:,1]*=k; q=np.hypot(v[:,0],v[:,1]); v[:,2]-=.24*np.exp(-(q/.17)**2)*(v[:,2]>.5); s=v@RIGHT; v[:,2]*=1+.20*s; v[:,2]-=.10*np.exp(-((s+.25)/.18)**2)*(v[:,2]>.4); return v
    body=ball((.60,.58,.56),"pump",72,26,.05,2,p=.90).x((0,0,.50)).d(rib); G=[body]+socket(body,-.23,.50,.085,.125,24)+socket(body,.17,.55,.105,.085,-20,"flame")+grin(body,-.02,.27,.33,.07,15,.022)+[stroke([onsurf(body,-.02,.44,.006),onsurf(body,-.05,.37,.006),onsurf(body,.01,.36,.006)],.008)]
    st=[(0,0,.78),(.03,.05,1.02),(-.08,.12,1.24),(-.02,.30,1.46)]; G.append(tube(st,[.105,.062,.050,.052],"dstem",10,5,1.,wobble=.26)); G.append(spiral(arr(st[-1])-arr([0,.02,.0]),(.1,.5,1),R,.13,.045,"dstem",2,1.8))
    v=[Z*.92,-R*.24+Z*1.18,-R*.42+Z*1.05+T*.1,-R*.60+Z*.62+T*.22,-R*.66+Z*.10+T*.35]; G.append(tube(v,[.030,.026,.022,.018,.010],"vine",8,6,.95)); G.append(spiral(v[1],-R*.3+Z,R,.10,.016,"vine",4,2.)); G+=tendril(R*.40+T*.38,R*.35+Z*.9,.34,.022,5,"vine",.075)
    for q,ro,L in ((v[2],(0,30,-150),.30),(v[4]+Z*.05,(0,10,-100),.26),(Z*.90,(0,35,40),.32)): G.append(leaf(L,L*.36,"vlf",-.7,.35,.014,[.30,.7,1,.6,.9,.5,.4,.03],15,9,.30,int(L*99)).x(q,ro))
    return G
def sunflower_s():
    st=[Z*-.02,-R*.10+Z*.55,R*.05+Z*1.15,-R*.10+Z*1.75,R*.08+Z*2.22,R*.36+Z*2.18+T*.05]; G=[tube(st,[.075,.052,.045,.042,.040,.046],"dstem",11,7,1.,wobble=.16)]+roots(6,.34,.045,"dstem",3,.12); H=frame_z(R*.44+Z*2.02+T*.10,T*.86-Z*.30+R*.18,R)
    disc=ball((.27,.30,.10),"disc",30,16,.05,1); g=[disc]; r=np.random.RandomState(4)
    for k in range(15):
        a=k*24+r.uniform(-6,6); L=r.uniform(.16,.34); g.append(leaf(L,.050,("petal","petal","lfd")[k%3],r.uniform(-.3,.9),.4,.012,[.5,.9,.8,.6,.4,.05],9,5,.3,k).x(m=M(rot=(0,0,a))@M((.23,0,-.02),(0,r.uniform(-15,55),0))))
    for x,y,w,h,e in ((-.10,.07,.062,.085,0),(.11,.055,.075,.062,1)): g.append(ball((w,h,.02),"hollow",14,9,.12,int(w*999),.7).x((x,y,.075))); g+= [ball(.015,"flame",8,6,0,ink=0).x((x,y-.01,.102))] if e else []
    g.append(tube([(x,-.115+.020*(-1)**i+.4*x*x,.082-.5*x*x) for i,x in enumerate(np.linspace(-.15,.15,11))],[.004]+[.013]*9+[.004],"hollow",7,1,.6)); G.append(gsum(g).x(m=H))
    for q,ro,L,cu in ((R*-.06+Z*.80,(0,25,150),.42,-1.2),(R*.03+Z*1.10,(0,20,-60),.46,-1.3),(R*-.05+Z*1.60,(0,25,170),.30,-1.2)): G.append(leaf(L,L*.30,"lfd" if L<.4 else "vlf",cu,.35,.014,[.3,.8,1,.7,.9,.5,.4,.03],14,7,.3,int(L*99)).x(q,ro))
    return G+[leaf(.20,.05,"petal",.3,.4,.012,seed=9).x(R*.42+T*.2+Z*.02,(0,-5,30))]
def hand_s(): return [lean(R1_(),.10,.0,.12)]+tendril(R*.42+T*.20,R*.3+Z,.30,.030,3)+tendril(-R*.44+T*.12,-R*.35+Z,.24,.026,8)+[tube([R*.30*math.cos(a)*.62-R*.02+T*.26*math.sin(a)+Z*(.62+.03*math.sin(a*2)) for a in np.linspace(-2.9,.1,9)],.017,"rag",7,2,.8),tube([R*-.17+T*.10+Z*.62,R*-.20+T*.20+Z*.48,R*-.15+T*.18+Z*.34],[.016,.026,.006],"rag",7,3,.8,flat=.4)]
def cross_s(): 
    g=gsum(GR1()).x(rot=(0,0,-62)); g=lean(g,-.17,.02,.0,1.3); return [g.d(lambda v:np.stack([v[:,0],v[:,1],v[:,2]*1.10],-1))]+tendril(R*.34+T*.10,R*.05+Z,.52,.036,2,Rr=.09)+tendril(-R*.32+T*.22,-R*.2+Z,.30,.028,6)+candles(((.16,.36,.15),(.27,.33,.09)))
def candles(L):
    G=[]
    for x,y,h in L: q=R*x+T*y; G+=[lathe([(0,0),(.055,0),(.047,.02),(.042,h*.7),(.044,h),(.02,h-.012),(0,h-.014)],"waxb",12,.10,3).x(q),tube([q+Z*(h-.01),q+Z*(h+.025)],[.006,.004],"inkline",6,1,.5),ball((.022,.022,.052),"flame",10,8,0,ink=.7,fn=lambda c:np.stack([c[:,0]*(1-.5*np.clip(c[:,2],0,1)),c[:,1]*(1-.5*np.clip(c[:,2],0,1)),c[:,2]],-1)).x(q+Z*(h+.065))]
    return G
def rock_s(): g=gsum(ROCK()); b=ball((.60,.52,.72),"stone",40,26,.02,4,1.1,fn=facet(12,13,.50,.80)).x((-.02,.02,.42),(6,10,20)); return [lean(g,.10,0)]+[lean(gsum(socket(b,-.10,.52,.062,.040,-16)+socket(b,.13,.55,.050,.036,14)),.10,0)]+tendril(R*.52+T*.15,R*.2+Z,.34,.032,4)+tendril(-R*.55+T*.22,-R*.2+Z,.22,.026,9)
def stone_s(): return [lean([g.x(rot=(0,0,-45)) for g in STONE()],.13,.0,.0,1.4)]+tendril(R*.30+T*.12,-R*.05+Z,.56,.034,5,Rr=.08)+tendril(-R*.30+T*.18,-R*.25+Z,.26,.026,7)
def rail_s(ax):
    P=(lambda a,o,z:(a,o,z)) if ax=="x" else (lambda a,o,z:(o,a,z)); G=[]; r=np.random.RandomState(4 if ax=="x" else 9)
    for z in (.16,.50): G.append(tube([P(-.515,0,z),P(-.25,.012,z-.035),P(.10,-.012,z+.030),P(.515,0,z)],.017,"iron",8,5,.9,flat=.8,wobble=.15))
    for k in range(5):
        a=-.4+.2*k; b=r.uniform(-.075,.075); h=.68+r.uniform(-.12,.10); G.append(tube([P(a,0,-.02),P(a-b*.35,.012,.3),P(a+b,0,h)],.0145,"iron",8,4,.95,wobble=.16,seed=k))
        G.append(lathe([(0,0),(.018,.004),(.020,.012),(.012,.02),(.034,.05),(.024,.078),(0,.17)],"iron",10,.06,ink=.9).x(P(a+b,0,h-.01),(0,b*150,0) if ax=="x" else (-b*150,0,0))) if k!=(3 if ax=="x" else 1) else G.append(spiral(P(a+b,0,h-.02),(0,0,1),(P(1,0,0)),.055,.013,"iron",k,1.6))
    return G+[tube([P(-.3,.03,0),P(-.24,-.03,.16),P(-.17,.03,.30),P(-.21,-.03,.44),P(-.12,.03,.52)],[.014,.012,.010,.008,.004],"briar",7,5,.8)]+[leaf(.08,.028,"lfd",.2,.4,.010,nu=8,nv=5,ink=.7).x(P(-.24+.05*k,-.03,.14+.12*k),(0,-20,k*110)) for k in range(2)]
def post_s(): return [lean(post(),.07,0)]+tendril(R*.15+T*.12,Z-R*.1,.34,.020,3,Rr=.045)
def fence_s(): g=gsum(rail_s("x")).x(sc=(.86,1,1)); g.v[:,1]+=.16*np.clip(g.v[:,2],0,1)**1.3+.10*np.sin(g.v[:,0]*3.4); g.v[:,2]-=.10*np.clip(g.v[:,0]+.1,0,1)*g.v[:,2]*3; return [g,moss((-.25,.05,.02),.09,3,n=8),pebble(.2,-.1,.04,3)]
def thorns_s(): return None
def tilt_s(fn,rot,ax=.12,sx=1.): return lambda:[lean(gsum(fn()).x(m=ROT[rot]),ax,0,0,1.2)]
from relics import RL, eyep, bank3
def relic_mats():
    mat("band2","#8d4c60","#663a50"); mat("wood2","#7d5a48","#4b3835",ns=8,var=.6); mat("rosed","#a23a4a","#5c2030",var=.6,tn=0); mat("eyew","#eee2c8","#cbb8a0",var=.45,hatch=.18,ns=4,edge=.5,tn=0); mat("iris","#e0a232","#a4582a",var=.8,ns=7,hatch=0,edge=0,emit=.35,tn=0); mat("vein","#a8383c",hatch=0,edge=0,tn=0); mat("lidm","#85788a","#574d62",var=.6,ns=4,hatch=.42); flat("pupil","#120c10")
def relicbank():
    k={n:globals()[n] for n in ()}; import relics; relics.bank2=lambda:bank5(); relics.bank3(); relic_mats()
    for n,c,c2,kw in (("lin","#b8405c","#6d2744",dict(stripe=(12,.25,"#d49a96"))),("salt","#8f5cab","#56356f",dict(var=.5,gloss=.6)),("heart","#c03a48","#701d38",dict(var=.6,ns=6,gloss=.4)),("rtooth","#c2343c","#701f34",dict(var=.55,gloss=.5)),("flame","#f7c04a","#ee7f2c",dict(emit=.8,hatch=0,edge=.2)),("flame2","#fdf0b0",None,dict(emit=.7,hatch=0,edge=0)),("brass","#cda04a","#7f5f34",dict(var=.5,gloss=.55)),("tin","#8aa79c","#57706a",dict(var=.5,gloss=.4)),("horn","#80588f","#4b3358",dict(var=.5,gloss=.4))): mat(n,c,c2,tn=0,**kw)
OLDP={k:v for k,v in L2.items()}
NEW={"tree_litter0":(tree_s,.45),"tree_litter1":(lambda:[gsum(tree_s(11)).d(lambda v:v-2*np.outer(v@RIGHT,RIGHT)).x(sc=(1,1,.94))],.45),"tree_roots0":(roots_s,.55),"tree_roots1":(hand_s,.42),"tree_fungal0":(fung_s,.40),"tree_fungal1":(fung1_s,.40),"tree_garden0":(pumpkin_s,.62),"tree_garden1":(sunflower_s,.32),
 "tree_grave0":(lambda:[gsum(grave_s()).x(rot=(0,0,-78))],.44),"tree_grave1":(cross_s,.42),"rock":(rock_s,.50),"stone":(stone_s,.40),"fence_x":(lambda:rail_s("x"),0),"fence_y":(lambda:rail_s("y"),0),"fence_post":(post_s,.18),"plant_rotten":(tilt_s(PR,0,.25),.38),"plant_bloom":(tilt_s(PB,0,.22),.36),"plant_burrow":(tilt_s(PW,0,.10),.40),"lamp":(lamp_s,.26),"fence":(fence_s,0)}
for n_,(f_,r_,b_) in OLDP.items():
    if n_ not in NEW: NEW[n_]=((tilt_s(f_,r_,{"pot":.30,"jar":.28,"pedestal":.12,"seed":.15}.get(n_,.10)) if n_ in("pot","jar","pedestal","seed","growth_rotten","growth_bloom","growth_burrow") else (lambda f_=f_,r_=r_:[gsum(f_()).x(m=ROT[r_])])),b_)
if __name__=="__main__":
    want=args() or list(NEW)+["relics","eye"]; bank5(); out=[]; mode=[w for w in want if w in NEW]
    for n in mode:
        out.append(render_prop(n,[(gsum(NEW[n][0]()),np.eye(4))],600,560,460,NEW[n][1]))
        if n.startswith("tree_grave"): J=json.load(open(os.path.join(ART,"sprites.json")))["props"][n]; manifest("props","headstone"+n[-1],J)
    if "relics" in want or "eye" in want: relicbank()
    if "relics" in want: out+=[render_prop("relic_"+n,[(gsum(f()),FACE)],240,240,165,.17) for n,f in RL.items()]
    if "eye" in want: out+=[render_prop(m,[(gsum(eyep(k)),np.eye(4))],380,320,200,.85) for k,m in enumerate(("eye_shut","eye_warn","eye_open"))]
    big=max(a.shape[0] for a in out)>240; contact(out,os.path.join(TMP,(want[0] if len(want)<9 else "all")+"_sheet.png"),6 if big else 10,(310,400) if big else (190,200))
