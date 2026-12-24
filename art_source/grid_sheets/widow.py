"""The Weeping Bramble Widow. Her veil is closed in every pose except dazed, where it hangs in shreds and the rose heart is bare."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
setup(16); bank_w2()
mat("wb","#75566f","#4a364d",var=.6,ns=6,stripe=(7,.2,"#36283b"),hatch=.35); mat("wbd","#503b52","#35273a",var=.6,ns=6,stripe=(7,.2,"#281d2e"),hatch=.3); mat("wth","#d9bfa6","#a07f7c",var=.4,hatch=.1); mat("core","#2f2234",hatch=0,edge=0)
mat("skin","#f2e8e0","#d3c0c9",var=.35,ns=3,hatch=.10); mat("lidw","#c3a3ba","#93738f",var=.4); mat("eye","#fbf3e2","#e2d2c4",hatch=0,edge=.3,flatlit=.6); flat("pupil","#1a1115"); mat("kohl","#4a2f48",hatch=0,edge=0); mat("lipw","#8f3a52","#64253d",hatch=0); mat("mouth","#41182a",hatch=0,edge=0)
gauze("vup","#e4dcea","#b7a8c6",.15,9.,.26); gauze("vmid","#ddd4e6","#ac9cbd",.17,11.,.40); gauze("vlow","#d8cee2","#a293b6",.46,13.,.88); mat("hemw","#f0e9f2","#c4b7d0",var=.4,hatch=.15); mat("bandw","#5b4460","#3c2c44",var=.5)
mat("hrt","#cf3f58","#8f2844",var=.5,ns=4,emit=.62); mat("hrt2","#e05a6c","#ab344e",var=.5,ns=4,emit=.70); mat("hot","#f0405a","#c41f42",var=.5,ns=4,emit=.62,hatch=.12,tn=.06); mat("hot2","#ff7a80","#e6405c",var=.5,ns=4,emit=.75,hatch=.05,tn=.04); mat("hotc","#ffe0a0","#ffb060",emit=.95,hatch=0,edge=.1,tn=0)
mat("ring","#e0b04e","#a87434",gloss=.55,hatch=0); mat("bk1","#7d4660","#4a2a42",var=.6,ns=4,hatch=.3); mat("bk2","#a05c74","#633a54",var=.6,ns=4)
Z0=.95; W=lambda p:[arr(q)-Z(Z0) for q in p]; TW=dict(tm="wth")
def cn(p,r,seed,nt,m="wb",tl=2.4,r1=.3,sm_=5): return gsum(cane(p,r,seed,nt,m,tl,r1,"wth",sm_))
# ---- head
HC=arr([.12,0,1.81-Z0]); HS=1.26; HR=arr([.200,.190,.235])
def on(y,z,l=0.): j=1-.26*max(0.,-z/HR[2]); k=max(1-(y/(HR[1]*j))**2-(z/HR[2])**2,.0009); return arr([math.sqrt(k)*HR[0]*j+l,y,z])
def shape(c): j=1-.26*np.clip(-c[:,2],0,1); return np.stack([c[:,0]*j,c[:,1]*j,c[:,2]],-1)
def headm(k):
    g=[ball(tuple(HR),"skin",26,20,.02,2,fn=shape)]
    for s in (1,-1):
        c=on(s*.086,.030,-.034); d=(1,s*.34,.10); g+=[ball((.02,.086,.082),"lidw",12,9,.05,3,ink=0).x(on(s*.088,.026,-.012),(0,0,s*20)),eyeball(c,d,.070,(.40,.24,.14)[("sad","wrath","wail").index(k)])]
        if k!="wail": g.append(lidcap(c,d,.070,s*(-24 if k=="sad" else 24),.35 if k=="sad" else .30,"lidw",1.12))
        g+=[tube([on(s*.020,.118+(.030 if k!="wrath" else -.018),.004),on(s*.085,.132,.012),on(s*.150,.098+(.0 if k!="wrath" else .045),.004)],[.006,.0115,.003],"kohl",7,4,.5)]
        g+=[stroke([on(s*(.128+.02*j),.046+.012*j,.012),on(s*(.150+.02*j),.066+.022*j,.022)],.007,1,"kohl") for j in (0,1)]
        g+=[tube([on(s*.084,-.040,.003),on(s*(.090),-.085,.004),on(s*.080,-.135,.004),on(s*.082,-.165,.004)],[.0035,.007,.0085,.012],"kohl",7,4,0.)]          # tears of ink
        g+=[ball(.017,"eye",8,6,0,ink=.8).x(on(s*.050,.150,-.002)),ball(.008,"pupil",6,5,0,ink=0).x(on(s*.050,.152,.012)),ball(.012,"eye",8,6,0,ink=.8).x(on(s*.105,.170,-.002))]
    if k=="wail": g.append(maw(on,.052,lambda t:-.088-.050*t*t,lambda t:-.150-.022*t*t,nt=0,nb=0,L=.02,tw=.01))
    else: g+=[tube([on(y,-.128-3.2*y*y,.004) for y in np.linspace(-.046,.046,7)],[.003,.008,.0115,.010,.0115,.008,.003],"lipw",7,3,.6)]
    # briar hair: a dark swept bun with two loose curls
    g+=[ball((.195,.205,.215),"wbd",18,13,.05,4).x((-.055,0,.045)),ball((.10,.13,.10),"wbd",14,10,.08,5).x((-.150,0,-.05))]
    for s in (1,-1):
        g+=[tube([(.05,s*.035,.232),(.115,s*.110,.195),(.075,s*.185,.09),(.03,s*.205,-.05)],[.030,.040,.036,.018],"wbd",9,5,.9),curl((.03,s*.205,-.05),(0,s*.1,-1),(0.2,s*1.,0),.050,.020,"wbd",3,1.2)]
    return gsum(g).x(HC,(0,0,0),(HS,HS,HS))
HEAD={k:headm(k) for k in ("sad","wrath","wail")}
# ---- body: a cage of briar with the rose inside, a waist, a knotted abdomen
def cage(op):
    g=[ball((.15,.16,.13),"wbd",16,11,.06,2).x((0,0,-.03)),cn(W([(-.02,0,1.00),(-.13,0,1.16),(-.12,0,1.34),(-.01,0,1.50)]),.040,3,4,"wbd",1.4,.8)]
    for k in range(9):
        a=(k+.5)*2*math.pi/9; c,s=math.cos(a),math.sin(a)
        if abs(c+1)<.1: continue
        P=[(.02+.05*c,.06*s,.98),(.03+.17*c,.18*s,1.09),(.04+.205*c,.215*s,1.24),(.05+.13*c,.14*s,1.40),(.06+.04*c,.05*s,1.49)]
        if op and abs(s)<.93: P=[P[0],(.03+.22*c,.24*s,1.06),(.04+.38*c,.38*s,1.13),(.04+.50*c,.48*s,1.27),(.04+.47*c,.45*s,1.40)]
        g.append(cn(W(P),.0235,k+5,5,"wb",2.2,.45,4))
    g+=[tube(W([(.0,0,1.46),(.055,0,1.54),(.10,0,1.63)]),[.055,.042,.048],"skin",11,4,.9),tube([(.065+.054*math.cos(a),.052*math.sin(a),1.548-Z0) for a in np.linspace(0,6.283,13)[:-1]],.016,"bandw",7,2,.8,closed=True)]
    return gsum(g)
CAGE={0:cage(0),1:cage(1)}
def heart(op):
    a,b=("hot","hot2") if op else ("hrt","hrt2"); s=.255 if op else .205; g=[rose(s,a,b,17,3,1.1 if op else .55).x(m=frame_z((.05,0,.26),(1,0,.45),(0,1,0))),rose(s*.92,a,b,15,5,1.1 if op else .55).x(m=frame_z((.02,0,.27),(-1,0,.75),(0,1,0)))]
    if op: g+=[rose(s*.88,a,b,15,7+q,1.1).x(m=frame_z((.03,q*.03,.265),(.12,q,.42),(1,0,0))) for q in (1,-1)]
    return gsum(g)
HEART={0:heart(0),1:heart(1)}
def abdomen():
    A=arr([.40,.365,.350]); g=[ball(tuple(A*.90),"core",22,16,.04,2)]; rr=np.random.RandomState(9)
    for k in range(13):
        n=rr.normal(size=3)*arr([1,1,.8]); n/=np.linalg.norm(n); u=np.cross(n,(.3,.2,1)); u/=np.linalg.norm(u); v=np.cross(n,u); off=rr.uniform(-.55,.55); q=math.sqrt(1-off*off); ph=rr.uniform(0,6.28); L=rr.uniform(3.6,5.8)
        P=[(n*off+q*(u*math.cos(t+ph)+v*math.sin(t+ph)))*A*(1.0+.05*math.sin(t*3+k)) for t in np.linspace(0,L,10)]; g.append(cn(P,rr.uniform(.036,.058),k,9,("wb","wbd","wb")[k%3],1.7,.55,3))
    for k,(d,s) in enumerate((((-.50,.20,.82),.175),((-.80,-.52,.30),.120),((-.30,-.62,.72),.095),((-.1,.80,.50),.115),((-.90,.42,.02),.095),((.05,-.80,.45),.110),((-.55,.75,.35),.075))): d=arr(d); d/=np.linalg.norm(d); g.append(rose(s,"bk1","bk2",12,k).x(m=frame_z(d*A*.98,d)))
    g+=[tube([arr([-.36,0,-.10]),arr([-.47,0,-.18]),arr([-.50,0,-.27])],[.07,.045,.012],"wbd",9,3,.9)]
    return gsum(g)
ABD=abdomen()
CR=lambda a,q,h: (.070+q*math.cos(a),q*math.sin(a),2.085-Z0+.040*math.cos(a)+h)
CROWN=gsum([rose((.098,.118,.092,.112,.100,.108,.094,.115,.098,.110,.096)[k],"bk1","bk2",11,k+2).x(m=frame_z(CR(a,.265,.0),(math.cos(a)*.8,math.sin(a)*.8,1.))) for k,a in enumerate(np.linspace(.29,6.283+.29,12)[:-1])]
    +[tube([CR(a,.21,.0),CR(a,.245,h*.55),CR(a,.20,h)],[.026,.018,.002],"wb",8,4,.9) for a,h in ((.38,.34),(-.38,.34),(.0,.44),(.95,.27),(-.95,.27),(1.7,.21),(-1.7,.21),(2.6,.17),(-2.6,.17))]
    +[tube([CR(a,.245,-.02+.012*math.sin(a*6)) for a in np.linspace(0,6.283,25)[:-1]],.022,"wbd",7,2,.9,closed=True)])
# ---- veil
GU=arr([0,.05,.14,.26,.38,.52,.68,.84,1.])
FR,FZ=arr([.02,.18,.31,.340,.345,.345,.370,.425,.485]),arr([2.170,2.160,2.08,1.86,1.67,1.53,1.34,1.17,1.03])
BR,BZ=arr([.02,.19,.32,.355,.360,.385,.600,.900,1.100]),arr([2.170,2.155,2.06,1.83,1.63,1.47,1.31,1.06,.66])
HEM=np.random.RandomState(12).uniform(.90,1.07,41); HEM[1::2]*=.93; HEM[-1]=HEM[0]
def vf(U,a,sw=(0,0),lift=0.,ph=0.,out=0.,hem=True):
    b=((1-np.cos(a))/2)**1.25; h=np.interp((a%6.28318)/6.28318,np.linspace(0,1,41),HEM) if hem else 1.; u=np.clip(U*(1+(h-1)*U),0,1.1)
    r=(1-b)*np.interp(u,GU,FR)+b*np.interp(u,GU,BR)+out*u*u; z=(1-b)*np.interp(u,GU,FZ)+b*np.interp(u,GU,BZ)-(u>1)*(u-1)*.9
    r=r*(1+(.060*np.sin(a*13+ph*.6)+.035*np.sin(a*5+1+ph*.5))*np.clip((u-.10)*2.,0,1)*(.75+.5*u)); u2=u*u
    return .075+.045*np.exp(-((u-.3)/.25)**2)+r*np.cos(a)+sw[0]*u2, r*np.sin(a)+sw[1]*u2, z-Z0+lift*u2+.030*np.sin(a*3+ph)*u2
def lace(p,m="hemw",r=.013): return tube(p,r,m,6,1,.6)
def veil(sw=(0,0),lift=0.,ph=0.,out=0.):
    f=lambda U,A: np.stack(np.broadcast_arrays(*vf(U,A,sw,lift,ph,out)),-1); A=lambda V: V*2*math.pi+math.pi; C=((0.,.36,"vup",12),(.36,.60,"vmid",9),(.60,1.,"vlow",15))
    g=[sheet(lambda U,V,u0=u0,u1=u1:vf(u0+U*(u1-u0),A(V),sw,lift,ph,out),m,nu,145,.004,0.) for u0,u1,m,nu in C]
    V=np.linspace(0,1,97)[:-1]; g+=[tube(f(np.full(96,.94),A(V)),.006,"hemw",5,1,.3,closed=True),tube(f(np.ones(96),A(V)),.0125,"hemw",6,1,.8,closed=True)]
    for k in range(16): a=k*2*math.pi/16+.12; g.append(tube(f(np.linspace(1.,1.055,3),np.full(3,a)),[.008,.010,.013],"hemw",5,1,.6))          # little drops on the hem
    for a,u,s in ((.62,.90,.080),(1.75,.72,.070),(2.45,.93,.090),(-1.30,.93,.080),(-2.85,.66,.075)):
        p=f(arr([u]),arr([a]))[0]; g.append(rose(s,"bk1","bk2",9,int(s*99)).x(m=frame_z(p,(math.cos(a),math.sin(a),.55))))
    return gsum(g)
def shreds(ph):
    """torn open: narrow rags hang from the crown, everything between them is bare"""
    g=[]; rr=np.random.RandomState(3)
    for k,(a,w,L,out) in enumerate(((1.18,.17,.92,.44),(-1.18,.19,1.0,.48),(2.74,.17,1.0,.24),(-2.74,.16,.84,.28))):
        e=rr.uniform(.55,1.25,(2,9)); e[:,1::2]*=.7; sg=1 if a>0 else -1
        def fn(U,V):
            u=.17+U*(L-.17); hw=w*np.where(V<.5,np.interp(U,np.linspace(0,1,9),e[0]),np.interp(U,np.linspace(0,1,9),e[1]))*(1-.72*U**2.2); aa=a+(V-.5)*2*hw+sg*.10*np.sin(U*6+ph+k); return vf(u,aa,(0,0),.05*math.sin(ph+k),ph,out,False)
        g.append(sheet(fn,"vlow",22,9,.004,0.))
        for v in (0,1): g.append(tube(np.stack(np.broadcast_arrays(*fn(np.linspace(0,1,23),np.full(23,float(v)))),-1),[.009]*22+[.003],"hemw",5,1,.7))
    for k in range(5):          # scraps in the air
        a=k*1.257+ph*.35; r=.62+.12*(k%2); g.append(leaf(.17,.075,"hemw",.5,.6,.010,[.6,.9,.7,1,.6,.2],8,6,.25,k,ink=.8).x((.05+r*math.cos(a),r*math.sin(a),.42+.16*(k%3)),(k*50,k*35+20*math.sin(ph),k*80)))
    for k in range(6): a=k*1.047+.5+ph*.3; g.append(leaf(.11,.062,"hot",.4,.5,.010,[.45,.9,1,.9,.5,.1],7,5,.05,k,ink=.8).x((.05+.40*math.cos(a),.40*math.sin(a),.16+.09*(k%4)),(k*40,-20,k*70)))
    return gsum(g)
CAP=sheet(lambda U,V:vf(U*.20,V*2*math.pi,(0,0),0,0.,0,False),"vup",7,61,.004,0.)
# ---- limbs
FING=gsum([ball((.040,.045,.030),"wb",10,7,.06)]+[tube([(.02,y*.6,0),(.09,y*1.25,.018),(.165,y*1.3,-.012)],[.014,.011,.0015],"wth",6,3,.85) for y in (-.050,-.017,.017,.050)]+[tube([(.0,.03,0),(.05,.085,.0),(.09,.090,-.02)],[.013,.010,.002],"wth",6,3,.85)])
RING_=tube([(.075,.0205+.019*math.cos(a),.019*math.sin(a)+.014) for a in np.linspace(0,6.283,11)[:-1]],.0075,"ring",6,1,.6,closed=True)
NEED=gsum([tube([(.02,0,0),(.20,y*1.2,.0),(.42,y*2.6,.0)],[.018,.015,.0015],"wth",7,2,.95).x((0,0,.03)) for y in (-.055,0,.055)])
HIP=((24,1.17),(66,1.12),(112,1.10),(154,1.20))
def build(z=0.,x=0.,y=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),face="sad",vl=dict(),torn=None,ab=(0,0,0),hands=None,aim=None,need=0,feet=None,kn=1.,reach=1.):
    I=np.eye(4); w=1/math.sqrt(sq); B=M((x,y,Z0+z),rot,(w,w,sq)); H=B@M(tuple(HC-Z(.16)),hd)@M(tuple(-(HC-Z(.16)))); op=torn is not None; hs=1.+.05*math.sin((torn or 0)*3)
    out=[(CAGE[int(op)],B),(HEART[int(op)],B),(HEAD[face],H),(CROWN,H if op else B),(ABD,B@M((-.12,0,-.10),ab)@M((-.33,0,.03))),(veil(**vl) if not op else shreds(torn),B)]+([(CAP,H)] if op else [])
    for j in range(8):
        s=1 if j<4 else -1; k=j%4; az,L=HIP[k]; a=math.radians(az)*s; o=arr([math.cos(a),math.sin(a),0]); f=arr((feet or {}).get((k,s),(0,0,0))); h=xf(B,[(.13*math.cos(a)-.02,.14*math.sin(a),-.05)])[0]; g=arr([x*.25,y*.25,0])+o*L*reach+f
        top=(1.20,1.50,1.52,1.34)[k]*kn+f[2]*.6+z*.5; K=h*.50+g*.50; K[2]=top; K=K+o*.03; an_=K*.30+g*.70+o*.10; an_[2]=K[2]*.34+g[2]*.66; P=[h,h*.55+K*.45+Z(.13),K,K*.62+an_*.38+o*.035+Z(.02),an_,g]
        out.append((cn(P,.045,j+30,13,"wb",2.3,.18),I)); out.append((ball(.048,"wbd",9,7,.08,j).x(K),I))
        if j%4==1: out.append((rose(.075,"bk1","bk2",8,j).x(m=frame_z(K+Z(.02),(o[0]*.4,o[1]*.4,1))),I))
    hands=hands or ((.52,.045,.06),(.52,-.045,.06)); aim=aim or ((.55,-.5,.55),(.55,.5,.55))
    for s,hp,d in ((1,hands[0],aim[0]),(-1,hands[1],aim[1])):
        sh=xf(B,[(.05,s*.115,.47)])[0]; hp=xf(B,[hp])[0]; d=arr(d)/np.linalg.norm(d); e=ik(sh,hp,.30,.30,(-.3,s*1.,-.6)); out.append((cn([sh-(e-sh)*.1,lerp(sh,e,.55),e,lerp(e,hp,.5),hp],.033,int(50+s),6,"wb",1.9,.7),I))
        F=np.eye(4); yv=np.cross((0,0,1.),d) if abs(d[2])<.93 else arr([0,1.,0]); yv/=np.linalg.norm(yv); F[:3,0]=d; F[:3,1]=yv; F[:3,2]=np.cross(d,yv); F[:3,3]=hp; out.append((FING if s>0 else FING.mir(),F))
        if s>0: out.append((RING_,F))
        if need: out.append((NEED,F))
    return out
def gait(w,st,up):
    ft={}
    for k in range(4):
        for q in (1,-1): p=w+(math.pi if (k+(q>0))%2 else 0); ft[(k,q)]=(st*math.cos(p),0,up*max(0,math.sin(p)))
    return ft
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w)
    if an=="idle": return build(z=.030*s,rot=(1.5*c,2+s,0),sq=1+.02*s,hd=(-3*c,-5,2*c),vl=dict(sw=(.02*c,.03*s),ph=w,lift=.01*s),ab=(0,3*s,0))
    if an=="walk": return build(z=.045*abs(math.sin(w)),rot=(3*c,7,0),hd=(-3*c,-8,0),vl=dict(sw=(-.10+.02*c,.05*c),ph=w,lift=.04+.03*abs(s)),ab=(3*c,4*math.cos(2*w),3*c),feet=gait(w,.17,.24))
    if an=="windup":
        k=(.45,.9,1.)[i]; j=(0,0,.014)[i]; return build(z=.16*k,x=-.12*k,y=j,rot=(0,-11*k,0),sq=1+.05*k,hd=(0,12*k,0),face="wrath",vl=dict(sw=(.03*k,0),lift=.09*k,ph=.7*i,out=.10*k),ab=(0,14*k,0),
            hands=((lerp(.33,.10,k),lerp(.05,.50,k),lerp(.13,.86,k)),(lerp(.33,.10,k),-lerp(.05,.50,k),lerp(.13,.86,k))),aim=((.75,.45*k,.8),(.75,-.45*k,.8)),need=1 if i else 0,feet={(0,1):(-.05,.05,.30*k),(0,-1):(-.05,-.05,.30*k)},kn=1+.10*k)
    if an=="throw":
        P=[dict(z=.10,x=.02,rot=(0,4,0),hands=((.40,.34,.74),(.40,-.34,.74)),aim=((1,-.1,.35),(1,.1,.35)),need=1,vl=dict(sw=(-.10,0),lift=.08,ph=1.,out=.06)),dict(z=-.02,x=.14,rot=(0,17,0),sq=.96,hands=((.60,.24,.36),(.60,-.24,.36)),aim=((1,.12,-.15),(1,-.12,-.15)),vl=dict(sw=(-.22,0),lift=.14,ph=2.2,out=.05),feet={(0,1):(.10,0,0),(0,-1):(.10,0,0)}),dict(z=.0,x=.07,rot=(0,9,0),hands=((.48,.18,.22),(.48,-.18,.22)),aim=((1,0,-.3),(1,0,-.3)),vl=dict(sw=(-.08,0),lift=.05,ph=3.2))][i]; return build(hd=(0,-15,0),face="wrath",ab=(0,(6,-12,-4)[i],0),**P)
    if an=="attack":          # in the air: legs folded under her, veil streaming
        return build(z=.20+.03*i,x=.02,rot=(0,(13,16)[i],0),hd=(0,-20,0),face="wrath",vl=dict(sw=(-.16,(.03,-.03)[i]),lift=(.26,.32)[i],ph=1.6*i,out=.08),ab=(0,-10,0),hands=((.44,.36,.62),(.44,-.36,.62)),aim=((.8,.3,-.4),(.8,-.3,-.4)),reach=(.70,.64)[i],kn=1.10,feet={(k,q):(0,0,.20+.05*((k+i)%2)) for k in range(4) for q in (1,-1)})
    if an=="slam": return [build(z=-.26,x=.05,rot=(0,17,0),sq=.90,hd=(0,-20,0),face="wrath",vl=dict(sw=(0,0),lift=.30,ph=.5,out=.16),ab=(0,-8,0),hands=((.46,.40,.10),(.46,-.40,.10)),aim=((.7,.4,-.7),(.7,-.4,-.7)),reach=1.04,kn=1.06),build(z=-.12,x=.03,rot=(0,9,0),sq=.96,hd=(0,-4,0),face="wrath",vl=dict(lift=.08,ph=1.4,out=.05),hands=((.42,.26,.12),(.42,-.26,.12)),aim=((.8,.1,-.5),(.8,-.1,-.5)))][i]
    if an=="dazed": q=1 if i else -1; return build(z=-.20,x=-.06,rot=(3.5*q,-13,0),sq=.97,hd=(6*q,-17,5*q),face="wail",torn=.9*i,ab=(0,10,0),hands=((.08,.62,.38+.04*q),(.08,-.62,.38-.04*q)),aim=((.35,1,.35),(.35,-1,.35)),reach=1.0,kn=.86)
    return build(z=-.03,x=-.12,rot=(8,-13,0),sq=.95,hd=(8,-8,8),face="wail",vl=dict(sw=(.12,-.08),lift=.09,ph=2.,out=.04),ab=(0,8,0),hands=((.20,.42,.70),(.26,-.30,.64)),aim=((.4,.4,1),(.5,-.2,1)),feet={(0,1):(-.06,.05,.24),(1,-1):(0,-.04,.14)})
A=[("idle",4,5),("walk",6,8),("windup",3,6),("attack",2,8),("slam",2,8),("throw",3,9),("dazed",2,4),("hurt",1,8)]
if __name__=="__main__":
    a=args(); render_char("widow",pose,A,440,500,380,.92,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
