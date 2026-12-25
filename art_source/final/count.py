"""Count Compost, Lord of the Heap: a swirling jelly of kitchen waste, black soil and good manners, under far too much hat. He has kept his cape."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grabs
from grabs import *
mat("jelly","#8fae5c","#5f8043",var=.6,ns=3,hatch=.25,gloss=.55,edge=.7); mat("csoil","#6b4f59","#46323f",var=.6,ns=5,hatch=.4); mat("mush","#a27a4e","#6b4c39",var=.7,ns=6,hatch=.35,spots=("#c79a4e",7,.64)); mat("cface","#adb07c","#7d8456",var=.5,ns=4,hatch=.25,gloss=.2); mat("ftan","#b9925e","#80603f",var=.6,ns=5,hatch=.25); mat("moss","#5f8a48","#3f6236",var=.7,ns=9,hatch=.3); mat("potato","#c9a66e","#96744a",var=.5,ns=7,hatch=.2,spots=("#8a6a45",13,.66)); mat("eyed","#6d5038",hatch=0,edge=0); gauze("gasv","#a9c06a","#7f9a4c",.40,1.,.0)
mat("capeo","#6b5a8c","#453a62",var=.5,ns=4,hatch=.35,spots=("#8a8f5a",5,.70)); mat("capei","#b0454e","#772c3e",var=.5,ns=4,hatch=.3); mat("dick","#eee2c4","#c2ad88",var=.5,ns=5,hatch=.2,spots=("#b08f58",6,.64)); mat("tieb","#3c3148","#2a2134",var=.4,gloss=.3)
mat("silkh","#5a4e70","#392f4c",var=.45,ns=4,hatch=.3,gloss=.5); mat("silks","#54496a","#352b49",var=.6,ns=5,hatch=.4); mat("silkb","#b24a66","#73304a",var=.4); mat("cgold","#dcae4a","#a0742f",var=.45,gloss=.6,hatch=.1)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); mat("rimb","#7f97b0","#5d7390",hatch=0,gloss=.4); mat("pupil","#241820",hatch=0,edge=0); mat("lid","#7d6a86","#574761",var=.4); mat("mouthc","#4a2233","#331827",hatch=0,edge=0,flatlit=.5); mat("deepc","#241521",hatch=0,edge=0,flatlit=.9); mat("glw","#8fae58",hatch=0,edge=0,emit=.35,flatlit=1.); mat("china","#f0e8d6","#c9bda6",hatch=0,flatlit=.5,gloss=.4); mat("carpet","#c04a4e","#8a3240",var=.4,ns=6); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("green","#a9c06a","#7f9a4c",hatch=0,edge=.6); mat("sprout","#8fae4f","#5f8038",var=.5); mat("tdc","#d07a4c","#93492f",var=.5); mat("tds","#efe2be","#bfa982",var=.4)
mat("emb","#e8863a","#b3482c",hatch=0,edge=0,emit=.45,flatlit=1.); mat("embh","#f4c860","#e89a3c",hatch=0,edge=0,emit=.5,flatlit=1.); mat("embr","#c4683a","#8a3a2b",hatch=0,edge=0,emit=.32,flatlit=1.); mat("singe","#7d5b41","#56402f",var=.6,ns=6,hatch=.2,edge=0); mat("char_","#463840","#2b2229",var=.6,ns=7,hatch=.3)
I=np.eye(4); FZ=1.66
# ------------------------------------------------------------------ the heap itself, unbent; `ph` turns the swirl
PR=[(1.02,-.03),(1.06,.05),(1.00,.20),(.88,.42),(.78,.70),(.735,.98),(.745,1.22),(.700,1.46),(.640,1.70),(.585,1.92),(.50,2.10),(.34,2.22),(0,2.27)]
_q=spline([(a,b,0) for a,b in PR],5)[:, :2]; _zz=_q[:,1]; _rr=np.maximum(_q[:,0],0)
def R0_(z): return np.interp(z,_zz,_rr)
def onface(a,z):          # <1 inside the face, an oval slab in the jelly
    a=np.abs((np.asarray(a)+math.pi)%(2*math.pi)-math.pi); return np.sqrt((a/.80)**2+((np.asarray(z)-1.66)/.50)**2)
def calm(a,z):          # 1 on the face and shirt front, where the swirl lies still
    q=np.abs((np.asarray(a)+math.pi)%(2*math.pi)-math.pi); return np.maximum(np.clip((1.25-onface(a,z))/.25,0,1),np.clip((.62-q)/.16,0,1)*np.clip((z-.40)/.12,0,1)*np.clip((1.5-z)/.2,0,1))
def swirl(a,z,ph): return np.sin(3*a+5.2*z-ph+.35*np.sin(2*a+z*3)+.25*np.sin(7*z+a))
def rad(a,z,ph,p=None):
    s=swirl(a,z,ph); r=R0_(z)*(1+(.060*s+.022*np.sin(6*a+9*z+ph*2))*(1-.85*calm(a,z)))
    if p and p["gulp"]>-1: r=r*(1+.17*np.exp(-((z-p["gulp"])/.17)**2))
    if p and p["puff"]: r=r*(1+p["puff"]*np.exp(-((z-1.42)/.34)**2)*(.55+.45*np.cos(a)))
    return r
def on(a,z,p,l=0.): r=float(rad(a,z,p["ph"],p))+l; return arr([r*math.cos(a),r*math.sin(a),z])
def body(p):
    na,nz=120,64; Z=np.interp(np.linspace(0,1,nz),np.linspace(0,1,len(_zz)),_zz); A=np.linspace(0,2*math.pi,na,endpoint=False); AA,ZZ=np.meshgrid(A,Z); R=rad(AA,ZZ,p["ph"],p); v=np.stack([R*np.cos(AA),R*np.sin(AA),ZZ],-1).reshape(-1,3); f=clean(v,grid_faces(nz,na,True))
    s=swirl(AA,ZZ,p["ph"]).reshape(-1)[f].mean(1); c=onface(AA,ZZ).reshape(-1)[f].mean(1); lump=wob(v,31,3.4)[f].mean(1)+.5*wob(v,12,8.)[f].mean(1); FC=np.where(lump>.62,"moss",np.where(lump<-.40,"ftan","cface")); m=np.where(c<1.,FC,np.where(s>.30,"jelly",np.where(s<-.42,"csoil","mush"))); g=[Geo(v,f,list(m),np.stack([AA/(2*math.pi),ZZ],-1).reshape(-1,2),1.15)]
    for k in range(3):          # the folds between the bands, drawn
        for s0,w in ((-.42,.011),(.30,.008)):
            P=[]
            for z in np.linspace(.03,2.12,40):
                a0=(p["ph"]-5.2*z+math.asin(s0)+2*math.pi*k)/3.; a=a0
                for _ in range(6): a=(p["ph"]-5.2*z-.35*math.sin(2*a+z*3)-.25*math.sin(7*z+a)+math.asin(s0)+2*math.pi*k)/3.
                if calm(a,z)>.35 and z>.36:
                    if len(P)>3: g.append(stroke(P,w,1))
                    P=[]; continue
                P.append(on(a,z,p,.004))
            if len(P)>3: g.append(stroke(P,w,1))
    r=np.random.RandomState(21)          # his head is a pile: clods, leaves and peel stick out all round the face, never a smooth edge
    for k_ in range(26):
        b=k_*2*math.pi/26+r.uniform(-.08,.08); q=r.uniform(.96,1.16); a_,z_=.80*q*math.cos(b),1.66+.50*q*math.sin(b); c_=on(a_,z_,p,-.01); o_=arr([math.cos(a_),math.sin(a_),.25*math.sin(b)]); R=r.uniform(.045,.085); kd=k_%4
        if kd==0: g.append(ball((R,R*1.15,R*.85),("ftan","moss","cface")[k_%3],9,7,.22,k_,.9).x(c_,(r.uniform(-30,30),0,r.uniform(0,90))))
        elif kd==1: g.append(leaf(r.uniform(.17,.24),.060,"sprout" if k_%8==1 else "tdc",r.uniform(-.9,-.3),.3,.013,None,9,5,.25,k_).x((0,0,0),(r.uniform(-30,30),0,0)).x(m=frame_z(c_,np.cross(o_,(math.sin(b),math.cos(b),.3)),o_)))
        elif kd==2: g.append(ball((R*.9,R,R*.8),"mush" if k_%8==2 else "ftan",9,7,.25,k_,.9).x(c_,(0,r.uniform(-30,30),0)))
        else: e_=arr([0,math.cos(b)*(1 if math.cos(a_)>-1 else 1),math.sin(b)]); g.append(tube([c_-o_*.02,c_+o_*.07+e_*.05,c_+o_*.10+e_*.12,c_+o_*.05+e_*.16,c_+o_*.03+e_*.12],[.026,.036,.034,.026,.006],"peel",7,4,.9,flat=.35))
    r=np.random.RandomState(8)
    for k in range(34):          # crumbs and slops round his foot
        a=r.uniform(0,6.283); q=r.uniform(.98,1.20); s=r.uniform(.05,.12); g.append(ball((s*1.3,s*1.1,s*.75),("csoil","mush","csoil","jelly")[k%4],9,6,.18,k,.8).x((q*math.cos(a)*1.0,q*math.sin(a),s*.30),(0,0,math.degrees(a))))
    return g
def stool(h,R,col="tdc"): return gsum([tube([(0,0,0),(.01,0,h*.6),(0,0,h)],[R*.34,R*.27,R*.30],"tds",8,3,.8),lathe([(R*.3,h*.86),(R*.96,h*.82),(R,h*.90),(R*.72,h*1.12),(0,h*1.24)],col,14,.03,2,2)])
def teacup(): return gsum([lathe([(.05,0),(.085,.01),(.13,.09),(.142,.15),(.128,.15),(.10,.06),(0,.03)],"china",18,.02,2,2),lathe([(.133,.105),(.141,.108),(.144,.128),(.138,.130)],"rimb",18,.01,ink=0),tube([(.12,0,.11),(.19,0,.12),(.19,0,.05),(.105,0,.04)],.014,"china",7,4,.8)])
def frame_(): return gsum([box((.05,.36,.44),"cgold",.014,.01,2),box((.03,.27,.35),"csoil",.004,ink=.6).x((.018,0,0)),ball((.014,.075,.095),"cface",12,8,.03,ink=.7).x((.036,0,.03)),ball((.012,.055,.03),"tieb",10,6,0,ink=0).x((.040,0,-.09))])
def boot(): return gsum([lathe([(0,0),(.085,0),(.080,.12),(.095,.26),(.07,.265),(0,.25)],"peel",14,.05,2,2),ball((.150,.085,.062),"peel",13,8,.05).x((.075,0,.02)),stroke([(.07,-.03,.20),(.09,.03,.17),(.085,-.03,.13),(.10,.03,.10)],.007)])
def fishb(L=.34): return gsum([tube([(0,-L*.5,0),(0,0,.012),(0,L*.36,0)],[.012,.015,.012],"bone",7,3,.8)]+[tube([(0,q,.075*(1-abs(q+.02)/L*1.4)),(0,q+.012,0),(0,q,-.070*(1-abs(q+.02)/L*1.4))],[.004,.010,.004],"bone",5,2,.7) for q in np.linspace(-L*.32,L*.22,6)]+[ball((.03,.065,.052),"bone",11,8,.04).x((0,L*.44,0)),ball((.012,.014,.014),"pupil",7,5,0,ink=0).x((.028,L*.46,.012)),leaf(.10,.055,"bone",0,0,.010,[.2,.5,.8,1.,.5],7,5,ink=.7).x((0,-L*.46,0),(0,90,-90))])
GEAR=gsum([lathe([(.05,-.016),(.12,-.016),(.12,.016),(.05,.016)],"cgold",20,0)]+[box((.045,.035,.030),"cgold",.006,ink=.8).x((.130*math.cos(a),.130*math.sin(a),0),(0,0,math.degrees(a))) for a in np.linspace(0,6.283,10)[:-1]]).x(rot=(0,90,0))
TREAS=[(teacup().x(rot=(0,60,0)),.98,.98,(0,0,20)),(frame_().x(sc=.86),-.96,.82,(0,-12,14)),(boot().x(rot=(0,70,0)),-.56,.28,(0,0,50)),(GEAR,.80,1.24,(0,0,0)),(fishb().x((.03,0,0)),.52,.30,(24,0,0)),(stool(.26,.13).x(rot=(0,62,0)),.86,.20,(0,0,0)),(stool(.20,.10).x(rot=(0,55,0)),1.04,.26,(0,0,0)),(stool(.18,.09).x(rot=(0,50,0)),.74,.14,(0,0,0)),(stool(.22,.12).x(rot=(0,65,0)),-1.06,1.22,(0,0,0)),(stool(.17,.09).x(rot=(0,55,0)),-.90,1.26,(0,0,0)),(JG[3].x(rot=(0,65,0)),-1.02,.40,(0,0,20)),(JG[0].x(rot=(0,60,0),sc=1.35),.86,.58,(0,0,30)),(JG[2].x(rot=(0,65,0),sc=1.3),-.78,.52,(0,0,-20)),(JG[1].x(rot=(0,65,0),sc=1.3),.18,.24,(0,0,-30)),(JG[4],-.16,.30,(0,0,0)),(JG[6].x(sc=1.2),-.88,.16,(0,60,0)),(teacup().x(rot=(0,75,0),sc=.8),-.30,.14,(20,0,0)),(GEAR.x(sc=.7),1.10,1.12,(0,0,0))]
def treasures(p):
    out=[]
    for k,(g,a,z,ro) in enumerate(TREAS):
        w=p["ph"]*(1 if k%2 else -1)+k*1.9; aa=a+.05*math.sin(w); zz=z+.030*math.cos(w); q=on(aa,zz,p,-.02+.015*math.sin(w+1)); F=M(tuple(q),(0,0,math.degrees(aa)))@M(rot=(ro[0]+7*math.sin(w),ro[1]+6*math.cos(w),ro[2])); out.append(g.x(m=F))
    return out
# ------------------------------------------------------------------ evening dress: shirt front, bow tie, cape with a high collar
def dress(p):
    def patch(a0,a1,z0,z1,m,l,wf=lambda u:1.,nu=11,nv=11,th=.018):
        def fn(U,V): Q=np.array([[on(a*wf(u),z,p,l) for a,z,u in zip(r1,r2,r3)] for r1,r2,r3 in zip(lerp(a0,a1,V)+0*U,lerp(z0,z1,U)+0*V,U)]); return Q[...,0],Q[...,1],Q[...,2]
        return sheet(fn,m,nu,nv,th,.9)
    zt=1.16; g=[patch(-.44,.44,.50,zt,"dick",.022,lambda u:.62+.38*u)]
    g+=[stroke([on(s*t*(.62+.38*u),lerp(.50,zt,u),p,.036) for u in np.linspace(.06,.94,6)],.006) for s in (1,-1) for t in (.16,.29)]+[ball(.030,"cgold",9,7,0,ink=.7).x(on(0,z,p,.040)) for z in (.66,.86)]+[ball((.012,.05,.04),"jelly",10,7,.1,ink=.6).x(on(.17,.70,p,.036))]
    c=on(0,zt+.015,p,.050)
    for s in (1,-1): g+=[sheet(lambda U,V,s=s:(c[0]+.012*np.sin(V*9)-.035*U,c[1]+s*(.02+U*.20),c[2]+(V-.5)*(.055+.15*U)-.02*U),"tieb",6,7,.030,1.)]
    g.append(ball((.045,.045,.045),"tieb",10,8,.03,ink=.9).x(c))
    f=p["flare"]; W_=p["wave"]
    def cape(U,V):          # from the shoulders down behind him; the front edges stay at his sides
        a=lerp(1.12,2*math.pi-1.12,V); z=lerp(1.34,.10+.07*np.sin(V*31)+.05*np.sin(V*17+1),U); R=np.array([[float(rad(x,max(y,.0),p["ph"],p)) for x,y in zip(r1,r2)] for r1,r2 in zip(a+0*U,z+0*V)]); e=np.minimum(V,1-V)*2; k=.045+U**1.4*(.10+f*(.55+.45*e))+.030*np.sin(V*26+W_*2)*U+.045*np.sin(W_+U*4+V*5)*U; r=R+k; back=.16*U*f; return r*np.cos(a)-back,r*np.sin(a),z+.10*f*U*U
    g.append(sheet(cape,"capei",15,53,.022,1.1,back="capeo") if False else flip(sheet(cape,"capeo",15,53,.022,1.1,back="capei"),cape))
    bc=ease((p["burn"]-.04)/.26) if p["burn"]>=0 else 0.
    def coll(U,V):          # the collar: two tall points beside the face, lower at the back
        a=lerp(.80,2*math.pi-.80,V); e=np.abs(V-.5)*2; h=.30+.40*e**2.2-.16*np.clip((e-.93)/.07,0,1); h=h*(1-bc*np.clip((.235-V)/.05,0,1)*(.60+.13*np.sin(V*95)+.08*np.sin(V*47+1))); z=1.30+U*h; R=np.array([[float(rad(x,min(y,1.62),p["ph"],p)) for x,y in zip(r1,r2)] for r1,r2 in zip(a+0*U,z+0*V)]); r=np.maximum(R,.60)+.05+.20*U**1.3+.02*np.sin(V*19)*U; return r*np.cos(a),r*np.sin(a),z
    c_=flip(sheet(coll,"capeo",9,41 if bc==0 else 73,.028,1.1,back="capei"),coll)
    if bc>0:          # blackened down from the bite, glowing along it
        e_=[arr(coll(arr([[1.]]),arr([[v]]))).reshape(3) for v in np.linspace(.0,.235,26)]; q_=c_.v[c_.f[:,:3]].mean(1) if not isinstance(c_.f,list) else np.array([c_.v[list(t)].mean(0) for t in c_.f]); d_=np.min(np.linalg.norm(q_[:,None]-arr(e_)[None],axis=2),1); c_.m=["char_" if x<.02+.12*bc else y for x,y in zip(d_,c_.m)]
        g.append(tube(e_,.006+.020*bc,"embr",6,1,.8))
    g.append(c_); g+=[tube([on(s*1.10,1.335,p,.075),on(s*.75,1.27,p,.055),on(s*.42,1.235,p,.05)],.016,"cgold",7,4,.8) for s in (1,-1)]+[ball((.055,.055,.055),"cgold",11,8,0,ink=.9).x(on(s*1.10,1.335,p,.085)) for s in (1,-1)]
    return g
def flip(g,fn):
    """make sure the first material faces outwards"""
    u=fn(arr([[.50,.50],[.52,.52]]),arr([[.50,.52],[.50,.52]])); q=np.stack(np.broadcast_arrays(*u),-1).astype(float); n=np.cross(q[1,0]-q[0,0],q[0,1]-q[0,0]); out=arr([q[0,0,0],q[0,0,1],0])
    if n@out<0: ms=sorted(set(g.m)); sw={ms[0]:ms[-1],ms[-1]:ms[0]}; g.m=[sw[x] for x in g.m]
    return g
# ------------------------------------------------------------------ face
def face(p):
    k=p["face"]; mo=p["mouth"]; g=[]; fp=lambda y,z,l=0.: on(math.asin(max(-.95,min(.95,y/float(R0_(z))))),z,p,l); up=.10*max(0,mo-.6)
    for s,R in ((1,.158),(-1,.122)):          # two saucers that do not match
        c=fp(s*.215,FZ+.105+up,-.035); d=(1,s*.26+p["look"][0],.18+p["look"][1]); F=frame_z(c,d); R_=R*(1.12 if k in ("choke","roar","shock") else 1.)
        g+=[lathe([(R_*.6,-.02),(R_*1.10,-.004),(R_*1.24,.032),(R_*1.20,.044),(R_*1.0,.030)],"china",24,.015,2,ink=.9).x(m=F),lathe([(R_*1.10,.038),(R_*1.155,.044),(R_*1.17,.042)],"rimb",24,0,ink=0).x(m=F),ball((R_,R_,R_*.52),"eye",18,11,0,ink=.7).x(m=F)]
        pu={"shock":.24,"choke":.20,"roar":.24,"suck":.42}.get(k,.33)*R_; E=F@M((0,0,R_*.47))
        if k=="choke": g.append(tube([xf(F,[(R_*.70*t*math.cos(t*13+p["ph"]),R_*.70*t*math.sin(t*13+p["ph"]),R_*(.55-.22*t*t))])[0] for t in np.linspace(.08,1,17)],.012,"pupil",5,2,0.))
        else: g+=[ball((pu,pu,R_*.12),"pupil",14,8,0,ink=0).x(m=E),ball((pu*.3,pu*.3,R_*.08),"eye",8,6,0,ink=0).x(m=E@M((-pu*.35,-pu*.3,R_*.09)))]
        if k!="choke": dr={"calm":.52,"shock":.08,"smug":.66,"shut":.97,"roar":.24,"suck":.36,"hurt":.80,"belch":.86}.get(k,.5); g.append(lidcap(c,d,R_*1.03,s*{"calm":8,"smug":2,"roar":26,"suck":20,"hurt":-14,"belch":-8,"shut":0}.get(k,8),dr,"lid",1.,.56))
        bh={"shock":.07,"roar":-.05,"suck":-.02,"choke":.07,"smug":.04}.get(k,0.); bt={"roar":.10,"suck":.07,"choke":-.10,"hurt":-.09,"belch":-.07}.get(k,.02)
        for j in range(3): q=j/2.; b=fp(s*lerp(.07,.36,q),FZ+.27+up+bh+bt*(q-.4)+.03*math.sin(q*3),.03); g.append(tube([b,b+arr([.05,s*.05,.045]),b+arr([.04,s*.12,.10])],[.036,.028,.003],"csoil",7,3,.9,flat=.7))          # brows of loose earth
    # a potato for a nose, wider than high, sprouting; under it a moustache of moss with a fish bone lost in it
    nz=FZ-.035+up; N=fp(.03,nz,.055); g+=[ball((.105,.150,.098),"potato",18,12,.10,5,fn=lambda c:np.stack([c[:,0],c[:,1],c[:,2]*(1+.22*c[:,1])],-1)).x(N,(9,0,0))]+[ball((.010,.017,.011),"eyed",7,5,0,ink=0).x(N+arr(q_)) for q_ in ((.098,.045,.030),(.100,-.050,.012),(.090,.085,-.030),(.092,-.02,-.046))]+[tube([N+arr((.05,-.10,.055)),N+arr((.075,-.135,.10)),N+arr((.07,-.13,.15))],[.013,.013,.004],"sprout",6,3,.8),tube([N+arr((.06,-.085,.065)),N+arr((.09,-.095,.105))],[.010,.004],"sprout",6,2,.8)]
    mz=FZ-.150+up; bw=.016*math.sin(p["ph"]*2); r=np.random.RandomState(17); op=min(1,mo*1.3)
    for s in (1,-1):
        cu=[fp(s*y,mz+z+bw*s*y*3+(.06+.05*op)*op*(y>.05),.050+.02*math.sin(y*9)) for y,z in ((.02,.0),(.13,-.012),(.25,-.065),(.35,-.075),(.42,-.005))]; g.append(tube(cu,[.066,.076,.062,.040,.012],"moss",10,4,1.1,wobble=.35,seed=3+s)); q_=spline(cu,4)
        for j_ in range(15):
            i_=int(r.uniform(0,len(q_)-2)); d_=q_[i_+1]-q_[i_]; d_/=max(np.linalg.norm(d_),1e-6); o_=arr([r.uniform(.3,1.),0,r.uniform(-1.,.5)]); g.append(tube([q_[i_]+o_*.035,q_[i_]+o_*.075+d_*.03,q_[i_]+o_*.085+d_*.075+arr((0,0,-.02))],[.020,.018,.004],"moss" if j_%3 else "sprout",6,3,.7))
    fb=fp(-.20,mz-.02+.07*op,.125); g.append(gsum([tube([(0,-.09,0),(0,.07,.01)],.011,"bone",6,1,.8)]+[tube([(0,y_,.045),(0,y_+.012,0),(0,y_,-.045)],[.003,.009,.003],"bone",5,2,.7) for y_ in (-.05,-.01,.03)]+[ball((.022,.036,.030),"bone",10,7,.04,ink=.8).x((0,.10,.012)),ball((.006,.009,.009),"pupil",6,4,0,ink=0).x((.020,.108,.018))]).x(fb,(-28,0,-14)))
    # monocle on his better eye, on a chain
    c=fp(.215,FZ+.105+up,.055); F=frame_z(c,(1,.26,.12)); g.append(tube([xf(F,[(.182*math.cos(a_),.182*math.sin(a_),.012)])[0] for a_ in np.linspace(0,2*math.pi,20,endpoint=False)],.019,"cgold",7,1,.9,closed=True))
    ch=[xf(F,[(-.13,.13,.0)])[0]]+[fp(y_,z_,.05) for y_,z_ in ((.44,FZ-.10),(.47,FZ-.32),(.40,FZ-.52),(.30,FZ-.62))]; g.append(tube(ch,.0085,"cgold",5,4,.7))
    if mo<.05: g+=[stroke([fp(y,FZ-.245+(.55 if k in ("calm","smug") else -.5)*y*y,.008) for y in np.linspace(-.17,.17,9)],.013),stroke([fp(s*.18,FZ-.215,.008),fp(s*.205,FZ-.235,.008)],.010) if (s:=1) else None]
    else:
        w=lerp(.15,.345,mo); zt=FZ-.165+up*.6; H=lerp(.06,.62,mo); top=lambda t: zt-.03*t*t*(1-mo)-.10*mo*t*t; bot=lambda t: zt-H*np.sqrt(np.maximum(0,1-np.abs(t)**(2.2+2.5*mo)))-.012
        def fn(U,V): t=V*2-1; z=top(t)+(bot(t)-top(t))*U; q=np.array([[fp(a,b,.030) for a,b in zip(r1,r2)] for r1,r2 in zip(t*w+0*U,z)]); return q[...,0],q[...,1],q[...,2]
        def fi(q,m,l): return sheet(lambda U,V:(lambda t,z:tuple(np.moveaxis(np.array([[fp(a,b,l) for a,b in zip(r1,r2)] for r1,r2 in zip(t*w*q+0*U,z)]),-1,0)))(V*2-1,lerp((top(V*2-1)+bot(V*2-1))/2,top(V*2-1)+(bot(V*2-1)-top(V*2-1))*U,q)),m,9,19,.004,0.)
        g+=[sheet(fn,"mouthc",9,23,.016,1.2),fi(.74,"deepc",.042),stroke([fp(t*w,top(t),.045) for t in np.linspace(-1,1,13)],.014,2),stroke([fp(t*w,bot(t),.045) for t in np.linspace(-.99,.99,15)],.014,2)]
        if k=="suck": g.append(fi(.34,"glw",.050))
        r=np.random.RandomState(3)
        for nn,fz,s in ((6,top,-1),(5,bot,1)):          # teeth: broken plates
            for t in np.linspace(-.80,.80,nn): t+=r.uniform(-.05,.05); L=r.uniform(.06,.105)*(.55+.6*mo); b=.036+.012*r.rand(); z=float(fz(t)); y=t*w; g.append(sheet(lambda U,V,y=y,z=z,L=L,b=b,s=s,k0=r.uniform(-.4,.4):tuple(np.moveaxis(np.array([[fp(y+(v-.5)*2*b*(1-.55*u),z+s*(u*L*(1+k0*(v-.5))),.060) for u,v in zip(r1,r2)] for r1,r2 in zip(U,V)]),-1,0)),"china",3,4,.022,.8))
        if k=="belch":          # his tongue is a stair carpet
            g.append(sheet(lambda U,V:tuple(np.moveaxis(np.array([[fp((v-.5)*w*1.0,lerp(zt-H*.55,zt-H*1.18,u),.075+.16*math.sin(u*2.4)) for u,v in zip(r1,r2)] for r1,r2 in zip(U,V)]),-1,0)),"carpet",8,9,.03,1.)); g+=[tube([fp((v-.5)*w*1.0,lerp(zt-H*.55,zt-H*1.18,u),.095+.16*math.sin(u*2.4)) for u in np.linspace(0,1,7)],.010,"cgold",6,2,.5) for v in (.14,.86)]
    return [x for x in g if x is not None]
# ------------------------------------------------------------------ hat, origin at the middle of the brim
def hatg(b=0.):
    q=[(.455,.0),(.425,.14),(.405,.42),(.430,.74),(.500,1.02),(.530,1.12),(.518,1.145),(.25,1.135),(0,1.14)]
    def dent(v): z=v[:,2]; v[:,0]*=1-.13*np.exp(-((z-.62)/.10)**2)*(v[:,0]>0); v[:,1]*=1-.10*np.exp(-((z-.34)/.09)**2)*(v[:,1]<0); v[:,1]+=.10*np.clip(z,0,2)**1.7; v[:,0]-=.08*np.clip(z,0,2)**1.5; return v
    g=[lathe(q,"silkh",44,.012,3,3),lathe([(.448,.03),(.468,.045),(.452,.22),(.430,.228)],"silkb",40,.01),lathe([(0,.0),(.45,.0)],"csoil",24,0,ink=0)]
    g+=[stroke([(.430*math.cos(a),.430*math.sin(a),.50+.05*j) for j,a in enumerate((-.5,-.42,-.5,-.38,-.44))],.010),stroke([(.50*math.cos(a),.50*math.sin(a),.98) for a in np.linspace(.4,1.1,5)],.009)]
    g+=[fishb(.40).x((.455,.02,.13),(18,0,0)),JG[0].x((.10,-.46,.14),(-18,-8,90),1.7)]          # fish bone and fork in the band
    for a,h,R in ((2.2,.30,.13),(2.65,.22,.10),(1.85,.20,.09),(-2.3,.24,.11)): g.append(stool(h,R).x((.40*math.cos(a),.40*math.sin(a),.02),(-14*math.sin(a),14*math.cos(a),0)))
    g=[x.d(dent) for x in g]
    def brim(U,V): a=V*6.2832; r=lerp(.42,.80,U)*(1+.02*np.sin(a*5)); return r*np.cos(a)*.97,r*np.sin(a),.004+.21*U*U*np.abs(np.sin(a))**1.7-.07*U*np.abs(np.cos(a))
    if b>0:          # singed: the brim is bitten off and curls up over his right eye
        w=lambda a: np.clip((.95-np.abs((a+.62+math.pi)%(2*math.pi)-math.pi))/.45,0,1); b0=brim
        def brim(U,V):
            a=V*6.2832; k=b*w(a); x,y,z=b0(U*(1-k*(.26+.12*np.sin(a*17)+.08*np.sin(a*31+1))),V); q=k*U**1.6; return x*(1-.24*q),y*(1-.24*q),z+q*(.34+.05*np.sin(a*13))
        B=sheet(brim,"silkh",10,121,.032,1.1); q=np.array([B.v[list(t)].mean(0) for t in B.f]); a=np.arctan2(q[:,1]/.8,q[:,0]/.8); r=np.hypot(q[:,0],q[:,1]); B.m=["char_" if x>.50+.03*math.sin(y*23) and z>.12 else o for x,y,z,o in zip(r,a,b*w(a),B.m)]
        g+=[B,tube([arr(brim(arr([[1.]]),arr([[t/6.2832]]))).reshape(3)+arr((0,0,.012)) for t in np.linspace(-1.42+6.2832,.18+6.2832,40)],[.006+.026*b*min(1.,4*t*(1-t)*2) for t in np.linspace(0,1,40)],"embr",6,1,.8)]
    else: g+=[sheet(brim,"silkh",8,73,.032,1.1)]
    g+=[ball((.075,.06,.028),"csoil",10,7,.15,k,.8).x((.62*math.cos(a),.62*math.sin(a),.12*abs(math.sin(a))),(0,0,k*40)) for k,a in enumerate((.6,2.9,4.2))]+[leaf(.24,.075,"sprout",-.5,.3,.012,nu=9,nv=5).x((.55*math.cos(a),.55*math.sin(a),.08),(0,-35,math.degrees(a)+q)) for a,q in ((2.75,30),(3.0,-40),(.75,20))]
    return gsum(g)
HATG=hatg(); HATB=[hatg(b) for b in (.35,.7,1.)]
for h_ in HATB: h_.m=["silks" if x=="silkh" else x for x in h_.m]
STAR=gsum([ball(.050,"star",10,7,0,ink=.9)]+[tube([arr(d)*.03,arr(d)*.12],[.034,.002],"star",6,1,.8) for d in [(math.sqrt(1-z*z)*math.cos(k*2.4),math.sqrt(1-z*z)*math.sin(k*2.4),z) for k,z in [(k,1-2*(k+.5)/12) for k in range(12)]]])
GAS=[ball(1.,"gasv",16,10,.14,k,0.) for k in range(3)]; CLOD=[ball(1.,"csoil",10,7,.2,k,.9) for k in range(3)]
THROWN=[teacup(),JG[1].x((0,0,-.1),sc=1.3),JG[3].x((0,0,-.08)),boot(),JG[0].x((0,0,-.1),sc=1.4),JG[4]]
mat("wine","#b03a4e","#7a2438",hatch=0,gloss=.6,edge=.3,emit=.12); mat("vitr","#d6e4da","#a4bcb4",hatch=.05,gloss=.8,var=.3)
CUP_=gsum([lathe([(0,0),(.17,0),(.175,.015),(.05,.045),(.032,.10),(.030,.30),(.055,.33)],"vitr",22,.01,2,2),lathe([(.03,.32),(.13,.36),(.205,.46),(.232,.58)],"wine",26,.01,3,2),lathe([(.232,.575),(.243,.68),(.250,.76),(.236,.765),(.225,.66),(.215,.60),(0,.595)],"vitr",26,.01,2,2),ball((.205,.205,.012),"wine",20,6,0,ink=0).x((0,0,.602))])
REST=dict(ph=0.,sq=1.,bend=(0.,0.),z=0.,x=0.,face="calm",mouth=0.,look=(0.,0.),gulp=-2.,puff=0.,flare=.12,wave=0.,hat=(0.,0.,0.),hatr=(0.,0.,0.),hL=(.42,1.02,.92),hR=(.42,-1.02,.92),fL=(.55,.10,-.85),fR=(.55,-.10,-.85),nL=(.1,-1.,-.1),nR=(.1,1.,-.1),cL=26.,cR=26.,sp=10.,stars=-1.,gas=-1.,rub=-1.,dust=-1.,pull=-1.,hatfree=None,cup=None,burn=-1.)
def flame(k):
    r=np.random.RandomState(k); g=[tube([(0,0,-.02),(.01*r.uniform(-1,1),.02*r.uniform(-1,1),.09),(.03*r.uniform(-1,1),.05*r.uniform(-1,1),.20),(.02,.06*r.uniform(-1,1),.31)],[.060,.066,.034,.003],"emb",9,4,.75),tube([(.030,0,-.02),(.036,.0,.07),(.034,.02*r.uniform(-1,1),.16)],[.034,.036,.003],"embh",8,3,0.)]
    return gsum(g)
FLAME=[flame(k) for k in range(4)]
SCORCH=[lathe([(0,.012),(.55,.012),(.80,.006),(1.,-.010)][::-1],"char_",12,.22,k,ink=0) for k in range(3)]
def smoulder(p,t,pt):
    """t 0..1: where it meets him he goes black, glows at the edges. The smoke is the game's own. Nothing comes off him that a cook would mind."""
    out=[]; r=np.random.RandomState(31); grow=ease(t/.35)
    def burnt(l,sc,m,j):          # one large hole-that-was, right across the shirt front
        def fn(U,V): b=V*6.2832; e=1+.10*np.sin(b*5+1)+.07*np.sin(b*9+j)+.05*np.sin(b*14); q=np.array([[on(.06+.60*sc*u*c_,.80+.40*sc*u*s_,p,l) for u,c_,s_ in zip(r1,r2,r3)] for r1,r2,r3 in zip(U*e,np.cos(b),np.sin(b))]); return q[...,0],q[...,1],q[...,2]
        return (flip(sheet(fn,m,9,49,.010,0.),fn),I)
    G=max(.05,grow); gl=.05+.03*math.sin(t*22)
    for (g,_),w_ in ((burnt(.048,G*1.24,"singe",2.),0),(burnt(.060,G*(1.06+gl*.6),"embr",0.),0),(burnt(.074,G*.97,"char_",0.),1)): out.append((Geo(np.array([pt(v) for v in g.v]),g.f,g.m,g.st,g.ink,g.tc),I))
    for k,(a,z,L) in enumerate(((-.22,.86,.20),(.20,.98,.16),(.05,.66,.24),(.34,.72,.13))): out.append((tube([pt(tuple(on(a+.045*math.sin(i_*1.1+k*2),z+(i_/4.-.5)*L*G,p,.088))) for i_ in range(5)],[.004,.011*G,.013*G,.010*G,.003],"embr",5,3,0.),I))
    for k in (0,1,2,3,5,6):          # and burnt spots with a glowing rim, on the front mostly
        a=(-1.25,1.2,-.62,.70,-.25,.95,-1.0,.15,.45)[k]; z=(.62,.75,1.62,1.45,.42,1.86,1.20,.86,.28)[k]; b=max(0.,min(1.,grow*1.5-.06*k)); R=(.19,.17,.12,.15,.16,.10,.17,.13,.15)[k]*b
        if R<.01: continue
        c=pt(tuple(on(a,z,p,.006))); o=pt(tuple(on(a,z,p,.10)))-c; F=frame_z(c,o); glow=.5+.5*math.sin(t*22+k*2.1); out+=[(EMBR[k%3],F@M(sc=(R*(1.12+.10*glow),R*(1.12+.10*glow),1.))),(SCORCH[k%3],F@M((0,0,.004),sc=(R,R,1.2)))]
        if k in (1,2,4,5,7) and .10<t<.80: f=(.75+.35*math.sin(t*38+k*1.9))*min(1.,(t-.10)*8)*min(1.,(.80-t)*6); out.append((FLAME[k%4],M(tuple(c+o*.25+arr((0,0,.02))),(0,0,k*40),max(.02,f*(.95 if k!=5 else .7)))))
    return out
EMBR=[lathe([(0,.010),(.55,.010),(.86,.004),(1.,-.012)][::-1],"embr",12,.24,k,ink=0) for k in range(3)]
def build(**d):
    p={**REST,**d}; sq=p["sq"]; w=1/math.sqrt(sq); bx,by=p["bend"]
    def D(v):          # he is jelly: squash, then lean, more the higher up
        v=v.copy(); h=np.clip(v[:,2],0,9)/2.2; v[:,0]*=lerp(1,w,1.); v[:,1]*=w; v[:,2]*=sq; q=h**1.5; dz=.22*(bx*v[:,0]+by*v[:,1])*np.minimum(h,1.3)*1.4; v[:,0]+=bx*q; v[:,1]+=by*q; v[:,2]-=dz; v[:,0]+=p["x"]; v[:,2]+=p["z"]; return v
    pt=lambda q: D(arr([q],))[0]
    G=body(p)+treasures(p)+dress(p)+face(p); out=[(gsum(G).d(D),I)]
    if p["hatfree"] is None:
        c=pt((-.05,0,2.10)); u=pt((-.05,0,2.20))-c; e=pt((.05,0,2.10))-c; H=frame_z(c+arr(p["hat"]),u,e); hb=p["burn"]; out.append((HATG if hb<.03 else HATB[0 if hb<.12 else 1 if hb<.22 else 2],H@M(rot=(p["hatr"][0]+5,p["hatr"][1]-9,p["hatr"][2]))))
    else: out.append((HATG,M(*p["hatfree"])))
    for s,h,f,n,cu in ((1,p["hL"],p["fL"],p["nL"],p["cL"]),(-1,p["hR"],p["fR"],p["nR"],p["cR"])):          # arms of refuse in evening gloves
        sh=pt((-.02,s*.60,1.16)); W=arr(h)+arr((p["x"],0,p["z"])); f=arr(f)/np.linalg.norm(f); k=.70; wr=W-f*.20*k; E=ik(sh,wr,.56,.56,(-.55,s*.9,-.35)); P=np.asarray(spline([tuple(sh),tuple(lerp(sh,E,.55)),tuple(E),tuple(lerp(E,wr,.55)),tuple(wr)],6)); T_=np.linspace(0,1,len(P)); R_=np.interp(T_,[0,.5,1],[.235,.185,.150])*(1+.09*np.sin(T_*19+s)+.05*np.sin(T_*41)); out.append((tube([tuple(q) for q in P],list(R_),"mush",16,1,1.1),I))
        for an,t,ty in ((.4,.30,1),(2.6,.42,0),(4.4,.60,4),(1.6,.72,5),(5.6,.52,2)):
            i=int(t*(len(P)-1)); d_=P[i+1]-P[i]; d_/=max(np.linalg.norm(d_),1e-6); F=frame_z(P[i],d_); o=F[:3,0]*math.cos(an*s)+F[:3,1]*math.sin(an*s); out.append((JG[ty],frame_z(P[i]+o*R_[i]*.85,o+d_*.4,d_)))
        hm=grabs.HAND("count",cu,p["sp"]); m=frame(W,f,n); out.append((hm,m@M(sc=(k,k*s,k))) )
    if p["cup"] is not None:          # a raised glass, and what goes over the rim
        W=arr(p["hL"])+arr((p["x"],0,p["z"])); C=M(tuple(W+arr((.10,-.17,-.16))),(p["cup"][0],p["cup"][1],0)); out.append((CUP_,C)); t=p["cup"][2]
        if t>0:
            for k in range(4): a=k*1.7+.4; q=xf(C,[(0,0,.74)])[0]; out.append((ball((.034,.034,.042),"wine",8,6,.05,k,.8),M((q[0]+.34*t*math.cos(a),q[1]+.34*t*math.sin(a),q[2]+.05+.62*t-.85*t*t+.05*(k%2)),(0,0,0),max(.05,1.2-t))))
    if p["burn"]>=0: out+=smoulder(p,p["burn"],pt)
    if p["stars"]>=0:
        for k in range(6): a=p["stars"]+k*1.0472; c=pt((0,0,2.35)); out.append((STAR,M((c[0]+.92*math.cos(a),c[1]+.92*math.sin(a),c[2]+.08*math.sin(a*2)),(0,0,k*30),1.15)))
    if p["gas"]>=0:          # breath one could lean on
        c=pt(tuple(on(0,FZ-.30,p,.10)))
        for k in range(8): t=(p["gas"]+k/8.)%1; a=k*2.4; s=(.09+.26*t)*(1 if t<.8 else max(.02,(1-t)/.2)); out.append((GAS[k%3],M(tuple(c+arr([.10+1.0*t,.30*t*math.sin(a),-.12*t+.20*t*math.cos(a)+.26*t*t])),(0,0,k*40),(s*1.1,s,s*.80))))
        for k in range(3): t=(p["gas"]+k/3.)%1; s=.10+.16*t; b=c+arr([.16+1.05*t,.22*math.sin(k*2.4)*t,-.05*t+.30*t*t]); out.append((stroke([b+arr([0,s*(1-.12*q)*math.cos(q*1.1+k),s*(1-.12*q)*math.sin(q*1.1+k)]) for q in range(6)],.010*min(1,(1-t)*4),3,"green"),I))
    if p["rub"]>=0:          # a handful of kitchen waste, just let go
        for k,g in enumerate(THROWN): t=p["rub"]*(.75+.07*k); a=(k-2.5)*.24; c=arr(p["hR"])*(k%2==0)+arr(p["hL"])*(k%2); out.append((g,M(tuple(c+arr([.10+1.05*t*math.cos(a),1.0*t*math.sin(a),.12+.62*t-.85*t*t])),(k*70+t*260,k*50+t*200,k*30),max(.02,1.15-max(0,t-.8)*3))))
    if p["dust"]>=0:
        r=np.random.RandomState(6); t=p["dust"]
        for k in range(30): a=k*2.4; q=lerp(1.0,1.62,t)*r.uniform(.85,1.1); s=r.uniform(.05,.12)*max(.02,1-max(0,t-.45)*r.uniform(1.4,1.9)); out.append((CLOD[k%3],M((q*math.cos(a)+.15,q*math.sin(a),.03+lerp(.10,.62,t)*r.uniform(.1,1.)*(1-.55*t)),(k*20,0,k*50),s)))
    if p["pull"]>=0:          # everything loose flies towards the cellar door
        r=np.random.RandomState(12); c=pt(tuple(on(0,FZ-.40,p,.05)))
        for k in range(14):
            t=(p["pull"]+r.rand())%1; a=r.uniform(-1.15,1.15); R=1.15*(1-t)**1.2; q=c+arr([math.cos(a)*R+.08,math.sin(a)*R,(-.95+r.uniform(-.1,.55))*(1-t)**1.6]); q[2]=max(q[2],.05); s=min(1,t*6)*min(1,(1-t)*5); out.append(((CLOD+[JG[4],JG[1],JG[6]])[k%6],M(tuple(q),(k*50+t*300,t*200,k*31),max(.01,s*((.05+.03*r.rand()) if k%6<3 else .8)))))
    return out
def K(**kw): return {**REST,**kw}
def br(w): return math.sin(w-.35*math.sin(w))
def spring(D,dt,loop):
    a=lag(D,lambda d:26*d["bend"][0]+60*d["x"],dt,2.2,.20,loop); b=lag(D,lambda d:26*d["bend"][1],dt,2.2,.20,loop); c=lag(D,lambda d:d["sq"]*2.2+d["z"],dt,2.8,.18,loop); cl=lambda v,q: float(np.clip(v,-q,q))
    for d,x,y,z in zip(D,a,b,c): d["hatr"]=(d["hatr"][0]+.7*cl(y,14),d["hatr"][1]-.7*cl(x,16)+22*cl(z,.25),d["hatr"][2]); d["hat"]=(d["hat"][0],d["hat"][1],max(-.02,d["hat"][2]-.55*cl(z,.30))); d["flare"]+=min(.5,abs(cl(x,14))*.02+max(0,-cl(z,.3))*.6)
    if not loop: ease_out(D,"hatr",(0.,0.,0.),3); ease_out(D,"hat",(0.,0.,0.),3)
UP=dict(hL=(.10,1.02,2.62),hR=(.10,-1.02,2.62),fL=(.25,-.22,1.),fR=(.25,.22,1.),nL=(1.,-.2,-.2),nR=(1.,.2,-.2),cL=34.,cR=34.,sp=20.)
DN=dict(hL=(1.30,.62,.36),hR=(1.30,-.62,.36),fL=(1.,-.1,-.25),fR=(1.,.1,-.25),nL=(0.,0.,-1.),nR=(0.,0.,-1.),cL=6.,cR=6.,sp=22.)
OUT=dict(hL=(1.06,.80,1.22),hR=(1.06,-.80,1.22),fL=(.8,.45,.45),fR=(.8,-.45,.45),nL=(-.35,-.25,1.),nR=(-.35,.25,1.),cL=26.,cR=26.,sp=26.)          # palms up, clawed: never arms out with flat hands
def frames(an,n):
    T=[2*math.pi*i/n for i in range(n)]
    if an=="idle":
        D=[]
        for i,w in enumerate(T): b=br(w); D.append(K(ph=w,sq=1+.022*b,bend=(.03*math.sin(w-.6),.05*math.sin(w-.3)),face="shut" if i in (12,13) else "calm",look=(.10*math.sin(w),0.),wave=w,hL=(.42,1.02+.02*b,.92+.03*math.sin(w-.7)),hR=(.42,-1.02-.02*b,.92+.03*math.sin(w-1.)),cL=26+8*math.sin(w-1.),cR=26+8*math.sin(w-1.6)))
        return D
    if an=="walk":          # heaves himself along: gather, roll forward, sway
        D=[]
        for w in T: s,c=math.sin(w),math.cos(2*w); D.append(K(ph=w,sq=1+.055*c,z=.0,bend=(.14+.06*math.cos(2*w+.9),.16*s),face="calm",wave=w*2,flare=.24,hL=(.42+.30*math.sin(w),1.00,.92+.10*c),hR=(.42-.30*math.sin(w),-1.00,.92+.10*c),cL=22.,cR=22.))
        return D
    W1=K(ph=1.1,sq=1.075,bend=(-.24,0.),face="roar",mouth=.42,flare=.42,wave=1.2,**UP)
    if an=="windup":
        MID=K(ph=.45,sq=.90,bend=(.12,0.),face="roar",mouth=.10,flare=.2,wave=.5,**{**UP,"hL":(.62,1.16,1.10),"hR":(.62,-1.16,1.10),"fL":(.6,.5,.2),"fR":(.6,-.5,.2),"nL":(.2,-.3,-1.),"nR":(.2,.3,-1.)}); OV=K(ph=.9,sq=1.12,bend=(-.30,0.),face="roar",mouth=.50,flare=.55,wave=1.,**{**UP,"hL":(.02,1.10,2.72),"hR":(.02,-1.10,2.72)})
        D=shots([(0.,K()),(.22,MID),(.50,OV),(.70,W1),(1.,W1)],n)
        for i,d in enumerate(D): j=shiver(i,n,.6,.014); d["bend"]=(d["bend"][0],j*1.6); d["hL"]=(d["hL"][0],d["hL"][1]+j,d["hL"][2]); d["hR"]=(d["hR"][0],d["hR"][1]+j,d["hR"][2]); d["face"]="calm" if i==0 else "roar"
        return D
    if an=="slam":
        D=shots([(0.,W1),(.12,K(ph=1.3,sq=1.10,bend=(.12,0.),face="roar",mouth=.6,flare=.6,wave=1.5,**{**UP,"hL":(.85,.90,2.10),"hR":(.85,-.90,2.10),"fL":(1.,-.1,.2),"fR":(1.,.1,.2),"nL":(0.,0.,-1.),"nR":(0.,0.,-1.)})),(.24,K(ph=1.6,sq=.78,bend=(.52,0.),face="roar",mouth=.62,flare=.75,wave=2.,**DN)),(.40,K(ph=2.0,sq=.93,bend=(.40,0.),face="roar",mouth=.45,flare=.45,wave=3.,**DN)),(.55,K(ph=2.4,sq=.88,bend=(.36,0.),face="roar",mouth=.35,flare=.35,wave=4.,**DN)),(.78,K(ph=4.4,sq=1.04,bend=(.06,0.),face="calm",mouth=.05,flare=.22,wave=5.2,hL=(.80,.92,.80),hR=(.80,-.92,.80))),(1.,K(ph=2*math.pi,wave=2*math.pi))],n)
        for i,d in enumerate(D): d["dust"]=(-1.,.06,.26,.42,.55,.68,.80,.92,-1.,-1.)[i]; d["face"]="roar" if i<7 else "calm"
        return D
    if an=="throw":          # both hands full of kitchen waste, flung out; the same gesture calls the roots
        D=shots([(0.,W1),(.14,K(ph=1.3,sq=1.05,bend=(.10,0.),face="roar",mouth=.7,flare=.6,wave=1.5,**{**UP,"hL":(.80,.95,2.25),"hR":(.80,-.95,2.25)})),(.26,K(ph=1.6,sq=.95,bend=(.38,0.),face="roar",mouth=.8,flare=.8,wave=2.,**OUT)),(.52,K(ph=2.3,sq=1.0,bend=(.28,0.),face="roar",mouth=.62,flare=.5,wave=3.4,**{**OUT,"hL":(1.10,.86,1.30),"hR":(1.10,-.86,1.30)})),(.78,K(ph=4.4,sq=1.03,bend=(.05,0.),face="calm",mouth=.05,flare=.2,wave=5.2,hL=(.75,1.0,1.0),hR=(.75,-1.0,1.0))),(1.,K(ph=2*math.pi,wave=2*math.pi))],n)
        for i,d in enumerate(D): d["rub"]=(-1.,-1.,.10,.30,.50,.70,.88,1.05,-1.,-1.)[i]; d["face"]="roar" if i<7 else "calm"
        return D
    if an=="belch": return [K(ph=w,sq=.97+.02*math.sin(4*w),bend=(.30+.03*math.sin(4*w),.04*math.sin(w)),face="belch",mouth=.86+.06*math.sin(4*w),puff=.10+.03*math.sin(4*w+1),wave=2*w,flare=.34,gas=i/n,hatr=(3*math.sin(4*w),-6-3*math.sin(4*w),0.),hL=(.52,.50,.72),hR=(.34,-1.14,1.10+.03*math.sin(4*w)),fL=(.2,-1.,.1),fR=(.4,-.5,.7),nL=(-1.,-.1,.1),nR=(1.,.3,0.),cL=22.,cR=8.) for i,w in enumerate(T)]
    if an=="toast":          # "To the dear departed!" one glass high, hat off, eyes closed for a moment
        D=[]
        for i,w in enumerate(T):
            l=max(0.,math.sin(w)); u=.10*math.sin(w); t=((i/n-.20)%1)*2.2; D.append(K(ph=w,sq=1.02+.03*math.sin(w-.3),bend=(-.05+.03*math.sin(w),.13+.03*math.sin(w)),face="smug" if i not in (11,12,13,14) else "shut",mouth=.26 if 1<=i<=8 else 0.,look=(.14,.20),wave=w,flare=.22,hL=(.42,1.02,2.62+u),fL=(.35,-1.,.10),nL=(.6,.2,-.35),cL=52.,sp=6.,cup=(9*math.sin(w-.7)+6,5*math.cos(w),t if t<1 else 0.),hR=(.66,-1.36,1.02+.03*math.sin(w-.8)),fR=(-.35,-.75,.25),nR=(-.55,.25,-.6),cR=34.,hatfree=((-.02,-1.62,1.10+.03*math.sin(w-.8)),(62+4*math.sin(w-1.1),-6,-14))))
        return D
    if an=="inhale": return [K(ph=w,sq=1.03+.015*math.sin(3*w),bend=(.12+.03*math.sin(3*w),.02*math.sin(w)),face="suck",mouth=1.0,puff=.06,look=(0.,-.18),wave=3*w,flare=-.05,pull=i/n,hatr=(4*math.sin(3*w),16+3*math.sin(3*w+1),0.),hat=(.06,0.,.02),hL=(.92,.98+.03*math.sin(3*w),1.42),hR=(.92,-.98-.03*math.sin(3*w),1.42),fL=(.75,-.8,.25),fR=(.75,.8,.25),nL=(-.6,-1.,-.1),nR=(-.6,1.,-.1),cL=14+6*math.sin(3*w),cR=14-6*math.sin(3*w),sp=22.) for i,w in enumerate(T)]
    if an=="dazed":          # something has gone down the wrong way: a lump, both hands at the throat, the hat jumps
        D=[]
        for i,w in enumerate(T): j=max(0.,math.sin(2*w)); g=(2*i/n)%1; D.append(K(ph=w,sq=.93+.05*math.cos(2*w),bend=(-.08+.10*math.cos(2*w),.13*math.sin(w)),face="choke",mouth=.50+.10*math.sin(2*w),gulp=lerp(.95,1.32,.5-.5*math.cos(2*math.pi*g)),wave=2*w,flare=.3,hat=(0.,0.,.42*j**1.0),hatr=(14*math.sin(w),-8*math.cos(2*w),0.),hL=(.94,.36,.98+.03*math.cos(2*w)),hR=(.94,-.36,.98+.03*math.cos(2*w)),fL=(.20,-1.,.30),fR=(.20,1.,.30),nL=(-1.,-.2,0.),nR=(-1.,.2,0.),cL=32.,cR=32.,sp=16.,stars=2*math.pi/6*i/n))
        return D
    if an=="burn":          # recoils, beats at himself, steams like a wet dog, ends up as a sorry heap under a crooked hat
        SH=dict(hL=(.70,.40,1.34),hR=(.62,-.26,1.70),fL=(-.05,-.90,.35),fR=(-.10,.95,.02),nL=(1.,.1,.2),nR=(.62,-.05,.78),cL=26.,cR=14.,sp=24.)          # both hands before his face, against the light
        PAT=dict(hL=(1.02,.40,.92),hR=(.90,-.62,1.36),fL=(.15,-1.,-.15),fR=(.15,.95,-.2),nL=(-1.,-.1,0.),nR=(-1.,.1,0.),cL=14.,cR=14.,sp=10.); PAT2={**PAT,"hL":(.90,.62,1.40),"hR":(1.02,-.40,.88)}
        END=dict(hL=(.92,.62,.52),hR=(.92,-.62,.52),fL=(.75,.05,-.55),fR=(.75,-.05,-.55),nL=(-.2,-.6,-.6),nR=(-.2,.6,-.6),cL=30.,cR=30.,sp=12.)
        D=shots([(0.,K()),(.09,K(ph=.5,sq=1.10,x=-.16,bend=(-.62,.06),face="hurt",mouth=.75,flare=.7,wave=.6,hat=(0.,0.,.50),hatr=(12.,-14.,0.),**SH)),(.18,K(ph=1.,sq=.88,x=-.26,bend=(-.70,-.05),face="hurt",mouth=.6,flare=.6,wave=1.2,hat=(0.,0.,.10),hatr=(-6.,8.,0.),**SH)),(.30,K(ph=1.7,sq=1.0,x=-.22,bend=(-.55,.12),face="hurt",mouth=.5,flare=.5,wave=2.,**SH)),(.42,K(ph=2.4,sq=.94,bend=(-.10,.20),face="hurt",mouth=.65,flare=.5,wave=2.8,hatr=(9.,0.,0.),**PAT)),(.52,K(ph=3.,sq=1.0,bend=(-.10,-.20),face="hurt",mouth=.45,flare=.5,wave=3.5,hatr=(-9.,0.,0.),**PAT2)),(.62,K(ph=3.6,sq=.94,bend=(-.06,.18),face="hurt",mouth=.65,flare=.45,wave=4.1,hatr=(9.,0.,0.),**PAT)),(.76,K(ph=4.6,sq=.92,bend=(.06,-.06),face="choke",mouth=.30,flare=.30,wave=5.,hatr=(-10.,4.,0.),**PAT2)),(.90,K(ph=5.7,sq=.80,bend=(.30,.05),face="choke",mouth=.18,flare=.22,wave=5.8,hatr=(16.,14.,0.),hat=(.04,.03,-.02),**END)),(1.,K(ph=2*math.pi,sq=.83,bend=(.26,.06),face="choke",mouth=.20,flare=.20,wave=2*math.pi,hatr=(18.,13.,0.),hat=(.04,.03,-.02),**END))],n)
        for i,d in enumerate(D): q=(i+1)/n; d["burn"]=q; d["face"]="shock" if q<.36 else "hurt" if q<.68 else "choke"; j=shiver(i,n,.12,.020) if q<.70 else 0.; d["bend"]=(d["bend"][0],d["bend"][1]+j); d["dust"]=-1.
        return D
    if an=="rise":          # up through the floor like a cork
        D=shots([(0.,K(z=-3.1,sq=1.2,**UP)),(.22,K(ph=1.,z=-1.0,sq=1.24,face="roar",mouth=.5,flare=.0,**UP)),(.42,K(ph=2.,z=.34,sq=1.22,face="roar",mouth=.8,flare=.3,wave=2.,**UP)),(.60,K(ph=3.,z=.0,sq=.80,face="roar",mouth=.6,flare=.8,wave=3.5,hL=(.55,1.32,1.25),hR=(.55,-1.32,1.25),fL=(.5,.7,.1),fR=(.5,-.7,.1),nL=(0,0,-1.),nR=(0,0,-1.),sp=22.)),(.80,K(ph=4.6,sq=1.06,flare=.3,wave=5.,hL=(.50,1.12,.98),hR=(.50,-1.12,.98))),(1.,K(ph=2*math.pi,wave=2*math.pi))],n)
        for i,d in enumerate(D): d["dust"]=(.05,.16,.28,.42,.55,.68,.80,.92,-1.,-1.)[i]; d["face"]="roar" if i<8 else "calm"
        return D
    if an=="bow":          # comes up out of the heap, lifts the hat, bows, puts it back, waits to be admired
        up=lambda *k: list(k); HB=(.62,-.98,2.30); z0=-3.1
        def G(**k): return K(**k)
        gripR=dict(fR=(-.55,.62,.35),nR=(-.35,.85,-.2),cR=30.,sp=8.)
        KS=[(0.,G(z=z0,sq=1.12,face="shut")),(.10,G(ph=.8,z=-2.2,sq=1.12,face="shut",hL=(.42,.92,1.4),hR=(.42,-.92,1.4))),(.22,G(ph=1.8,z=-.35,sq=1.10,face="shut",hL=(.50,1.05,1.05),hR=(.50,-1.05,1.05))),(.29,G(ph=2.3,z=.06,sq=1.05,face="smug")),(.36,G(ph=2.8,sq=.95,face="smug",hR=(.50,-1.05,1.2))),(.46,G(ph=3.6,sq=1.02,face="smug",bend=(0.,-.05),**{**gripR,"hR":HB})),(.50,G(ph=3.9,sq=1.03,face="smug",bend=(0.,-.05),**{**gripR,"hR":HB})),(.60,G(ph=4.7,sq=.97,face="smug",bend=(.35,-.05),**{**gripR,"hR":(.95,-1.25,2.05)},hL=(.62,.34,.92),fL=(.15,-1.,.15),nL=(-1.,-.1,.1))),(.68,G(ph=5.3,sq=.90,face="shut",bend=(.78,0.),**{**gripR,"hR":(1.05,-1.42,1.15)},hL=(.98,.34,.72),fL=(.15,-1.,.1),nL=(-1.,-.1,.1))),(.75,G(ph=5.9,sq=.90,face="shut",bend=(.80,0.),**{**gripR,"hR":(1.05,-1.42,1.12)},hL=(.98,.34,.72),fL=(.15,-1.,.1),nL=(-1.,-.1,.1))),(.86,G(ph=6.8,sq=1.05,face="smug",bend=(-.04,-.04),**{**gripR,"hR":HB})),(.90,G(ph=7.2,sq=1.02,face="smug",bend=(0.,-.03),**{**gripR,"hR":HB})),(.96,G(ph=8.,sq=.97,face="smug")),(1.,G(ph=4*math.pi*.0+2*math.pi,face="calm"))]
        KS=[(t,{**d,"ph":d["ph"]*(2*math.pi/8.4) if t<1 else 2*math.pi}) for t,d in KS]; D=shots(KS,n)
        for i,d in enumerate(D):
            t=(i+1)/n; d["face"]="shut" if t<.27 or .64<t<.80 else "smug" if t<.97 else "calm"; d["dust"]=(t-.05)/.26 if .05<t<.31 else -1.
            if .47<t<.89:          # the hat goes with the hand
                h=arr(d["hR"]); lift=ease((t-.47)/.05)*ease((.89-t)/.05); own=arr((-.05+d["bend"][0]*.95,d["bend"][1]*.95,2.08*d["sq"]-.2*d["bend"][0]**2)); held=h+arr((-.42,.62,-.02+.10)); tilt=30*ease((t-.52)/.12)*ease((.86-t)/.10); c=lerp(own,held,lift); d["hatfree"]=(tuple(c),(5*(1-lift)-tilt*1.2,-9+tilt*.6,0.)) 
        return D
    return [K(ph=.6*i,sq=.90+.05*math.cos(w),bend=(-.24-.06*math.cos(w),.07*math.sin(w)),face="hurt",mouth=.34,flare=.5,wave=w,hat=(0.,0.,.05+.04*math.cos(w)),hatr=(5*math.sin(w),-6,0.),hL=(.80,.40,.86+.03*math.cos(w)),fL=(.25,-1.,.2),nL=(-1.,-.2,.1),cL=24.,hR=(.34,-1.04,2.16+.04*math.cos(w)),fR=(-.45,.62,.45),nR=(-.35,.85,-.2),cR=30.,sp=16.) for i,w in enumerate(T)]
_p=animator(build,frames,chain=("windup","slam"),spring=spring,dts={"walk":1/18,"windup":.08,"slam":.04,"throw":.04}); _h=animator(build,frames)
def pose(an,i,n):
    P=(_h if an in ("hurt","burn","dazed","inhale","belch","bow","rise","toast") else _p)(an,i,n)
    return P+[(FLOOR,I)] if an in ("bow","rise") else P
def floor_():          # below the ground nothing shows: an invisible floor with the hole he comes through
    V_=[];F=[]; m=48
    for k in range(m): a=2*math.pi*k/m; V_+=[(1.04*math.cos(a),1.04*math.sin(a),0),(9*math.cos(a),9*math.sin(a),0)]
    for k in range(m): a,b=2*k,2*((k+1)%m); F+=[(a,a+1,b+1),(a,b+1,b)]
    for k in range(m): a=2*math.pi*k/m; V_.append((1.04*math.cos(a),1.04*math.sin(a),-5))
    for k in range(m//2+1): pass
    return Geo(arr(V_)+arr((0,0,-.03)),F,"holdout",ink=0)
FLOOR=floor_()
ANIMS=[("idle",18,15),("walk",16,20),("bow",36,15),("windup",10,15),("slam",10,25),("throw",10,25),("belch",16,15),("inhale",16,15),("dazed",16,15),("toast",16,15),("rise",10,25),("hurt",4,20),("burn",22,15)]
if __name__=="__main__":
    a=args(); B={an:[(0.,0.,1.10)]*n for an,n,_ in ANIMS}; zq=lambda z: max(0.,min(1.,1+z/2.2))
    for an in ("rise","bow"): B[an]=[(0.,0.,1.10*zq(d["z"])) for d in frames(an,dict((x,y) for x,y,_ in ANIMS)[an])]
    render_char("count",pose,ANIMS,820,800,610,B,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a and a[0]!="test" else None,mono=("bow",))
