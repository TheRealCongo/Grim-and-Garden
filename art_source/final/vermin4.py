"""The small staff of The Heap: python ... -- heapling | teapot | tailcoat | butler [anims | test [...]]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16); I=np.eye(4)
mat("mul1","#8d9456","#616b40",var=.7,ns=6,hatch=.3,spots=("#b08a50",6.,.58)); mat("mul2","#b0905a","#7d6242",var=.7,ns=6,hatch=.3); mat("mul3","#6b7a4a","#48563a",var=.6,ns=6,hatch=.4); mat("lfa","#93a854","#5f7639",var=.6,spots=("#8a6538",7.,.62)); mat("lfb","#c08c42","#865a32",var=.6); mat("peel","#d98f46","#a05c2e",var=.5); mat("twig","#7d5a43","#54392f",ns=8,var=.5); mat("bone","#e8dcba","#b7a27c",var=.5,ns=4,hatch=.3)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); mat("eyy","#f0d268","#d6a840",hatch=0,edge=.4,emit=.2); mat("pupil","#241820",hatch=0,edge=0); mat("mouth","#43202e",hatch=0,edge=0,flatlit=.5); mat("teeth","#efe4c4",hatch=0,flatlit=.5); mat("slv","#c9ccd4","#868a9c",var=.4,gloss=.75,hatch=.1); mat("slvd","#8f93a4","#5f6276",var=.4,gloss=.5,hatch=.2)
mat("china","#efe8d8","#c4b9a6",var=.35,hatch=.15,gloss=.45); mat("blue","#6d8bb0","#4c658e",var=.4,hatch=0,gloss=.3); mat("tea","#c4793a","#8f4f2a",hatch=0,gloss=.6,edge=.3); mat("teal_","#e0a45c","#c27c3c",hatch=0,emit=.15); mat("crab","#c8694c","#8a3e38",var=.5,ns=6,hatch=.3); mat("rust","#a8764a","#74492f",var=.6,ns=6); gauze("steam","#f2ebdd","#d9cec2",.34,1.,.0); gauze("dustg","#c9b79c","#a08c78",.40,1.,.0)
mat("coat","#5a547a","#3b3655",var=.5,ns=4,hatch=.35,spots=("#7d7a8c",5,.70)); mat("cotb","#5d5478","#3d3653",var=.5,ns=4,hatch=.35); mat("lin","#a84a55","#702f3f",var=.45,hatch=.3); mat("void","#1f1622",hatch=0,edge=0,flatlit=.9); mat("lapel","#6f6790","#4b4568",var=.4,gloss=.35); mat("dick","#efe5cb","#c4b18e",var=.5,ns=5,hatch=.2,spots=("#b89a62",6,.66)); mat("glv","#f1e9d4","#c8b99b",var=.4,hatch=.2); mat("brs","#dcae4a","#a0742f",var=.45,gloss=.6,hatch=.1); mat("rose","#c0485a","#7e2f42",var=.5); mat("tieb","#3a3047","#292034",var=.4,gloss=.3)
mat("skin","#dde2b6","#aab88c",var=.45,ns=4,hatch=.12); mat("lid","#9a87a0","#6f6079",var=.4); mat("hair","#b7b3c2","#7c778e",var=.4,gloss=.4); mat("trs","#8d8796","#645f70",stripe=(12,.26,"#4b4656"),var=.4); mat("shoe","#3f3542","#2a222e",var=.4,gloss=.6); mat("jel","#8fb35c","#5c8240",var=.5,hatch=.1,gloss=.7); mat("raw","#c85a5a","#8c3444",var=.5,emit=.12); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("clod","#7a5a48","#523b36",var=.6)
STAR=gsum([ball(.040,"star",10,7,0,ink=.9)]+[tube([arr(d)*.026,arr(d)*.095],[.027,.002],"star",6,1,.8) for d in [(math.sqrt(1-z*z)*math.cos(k*2.4),math.sqrt(1-z*z)*math.sin(k*2.4),z) for k,z in [(k,1-2*(k+.5)/12) for k in range(12)]]])
DUST=[ball(1.,"dustg",14,9,.16,k,0.) for k in range(3)]; CL=[ball(1.,"clod",9,6,.2,k,.9) for k in range(2)]
def cl(v,a): return float(np.clip(v,-a,a))
def br(w): return math.sin(w-.35*math.sin(w))
def puff(c,t,R,n=9,seed=0,z=.4):
    r=np.random.RandomState(seed); return [((DUST[k%3] if k%3 else CL[k%2]),M(tuple(arr(c)+arr((R*(.35+.75*t)*math.cos(k*2.4),R*(.35+.75*t)*math.sin(k*2.4),.02+z*t*r.uniform(.2,1.)))),(0,0,k*50),(.10*max(.02,1-max(0,t-.4)*1.5) if k%3 else .035)*R*2.2*r.uniform(.7,1.2)+.001)) for k in range(n)]
# =================================================================== heapling: a handful of kitchen waste that has had enough
def h_body():
    r=np.random.RandomState(4); g=[ball((.215,.225,.185),"mul1",22,14,.12,3).x((0,0,.19))]
    for k in range(20): a=k*2.4; z=.05+.30*((k*.37)%1); q=.205*math.sqrt(max(.05,1-((z-.19)/.21)**2)); g.append(ball((.055,.042,.032),("mul2","mul3","mul1")[k%3],8,6,.2,k,.75).x((q*math.cos(a),q*math.sin(a),z),(r.uniform(-30,30),r.uniform(-30,30),math.degrees(a))))
    for k,(a,z,L,m) in enumerate(((2.4,.30,.22,"lfa"),(-2.2,.26,.20,"lfb"),(1.5,.20,.19,"lfb"),(-1.45,.24,.20,"lfa"),(3.1,.14,.20,"lfa"),(.95,.36,.15,"lfb"),(-.9,.37,.16,"lfa"))): g.append(leaf(L,.062,m,-.8,.3,.010,jag=.15,nu=9,nv=5,seed=k).x((.15*math.cos(a),.16*math.sin(a),z),(0,-20,math.degrees(a))))
    g+=[tube([(-.10,.16,.24),(-.17,.21,.30),(-.13,.25,.37),(-.06,.22,.42)],[.018,.030,.026,.003],"peel",7,4,.9,flat=.4),tube([(-.12,-.12,.30),(-.18,-.16,.42)],[.016,.012],"bone",7,2,.9)]+[ball(.022,"bone",8,6,.05,ink=.8).x((-.18+.012*q,-.16+.018*q,.43)) for q in (1,-1)]
    # a thimble for a helmet, with a sprout growing out of it
    g+=[lathe([(.112,.0),(.120,.008),(.108,.022),(.094,.09),(.070,.135),(0,.145)],"slv",20,.02,2,2).x((-.02,0,.345),(4,-10,0)),stroke([(-.02+.103*math.cos(a),.103*math.sin(a),.395+.018*math.cos(a)) for a in np.linspace(-1.6,1.6,9)],.006)]
    g+=[tube([(-.03,0,.48),(-.02,.01,.56),(-.03,.0,.62)],[.012,.010,.008],"lfa",7,3,.8),leaf(.13,.045,"lfa",.4,.3,.009,nu=8,nv=5).x((-.03,0,.61),(0,-25,65)),leaf(.12,.042,"lfa",.4,.3,.009,nu=8,nv=5).x((-.03,0,.61),(0,-25,-80))]
    return gsum(g)
HB=h_body()
def h_face(k):
    f=lambda y,z,l=0.: arr([.215*math.sqrt(max(.05,1-(y/.23)**2-((z-.19)/.22)**2))+l,y,z]); g=[]
    for s,R in ((1,.062),(-1,.052)):
        c=f(s*.085,.235,.0); d=(1,s*.25,.22)
        if k=="shut": g.append(stroke([f(s*.085+q*.045,.235-6*(q*.045)**2,.034) for q in (-1,-.4,.4,1)],.009)); continue
        g+=[eyeball(c,d,R,.30 if k!="oh" else .18,"eyy"),lidcap(c,d,R,s*(26 if k!="oh" else -10),.36 if k!="oh" else .12,"mul3")]
    if k=="yell": g.append(maw(f,.085,lambda t:.165-.01*t*t,lambda t:.075+.05*t*t,nt=3,nb=2,L=.035,tw=.013,lift=.03))
    else: g.append(stroke([f(y,.130+(1.6 if k=="oh" else 2.4)*y*y*(-1 if k=="oh" else 1),.034) for y in np.linspace(-.07,.07,7)],.009))
    return gsum(g)
HF={k:h_face(k) for k in ("grim","yell","oh","shut")}
def heapling(z=.10,x=0.,sq=1.,rot=(0.,0.,0.),face="grim",feet=((.10,.12,0.),(.10,-.12,0.),(-.12,.12,0.),(-.12,-.12,0.)),hL=(.14,.32,.26),hR=(.14,-.32,.26),grow=1.,dust=-1.):
    w=1/math.sqrt(sq)*lerp(1.30,1.,grow); B=M((x,0,z),rot,(w,w,sq*lerp(.42,1.,grow))); P=[(HB,B)]
    if grow>.55: P.append((HF[face],B))
    if grow>.35:
        k=ease((grow-.35)/.5)
        for (fx,fy,fz),h0 in zip(feet,((.10,.10),(.10,-.10),(-.10,.10),(-.10,-.10))): h=xf(B,[(h0[0],h0[1],.10)])[0]; f=arr((fx+x,fy,fz+.012)); f=lerp(h,f,k); P.append((tube([h,lerp(h,f,.5)+arr((fx*.25,fy*.35,.02)),f,f+arr((.045,0,-.004))*k],[.026,.022,.019,.012],"twig",7,3,1.,wobble=.12),I))
        for s,h_ in ((1,hL),(-1,hR)):
            sh=xf(B,[(.03,s*.19,.20)])[0]; h=lerp(sh,arr(h_)+arr((x,0,z-.10)),max(.05,k)); P.append((tube([sh,lerp(sh,h,.5)+arr((-.02,s*.03,-.04)),h],[.021,.017,.015],"twig",7,3,1.,wobble=.12),I)); u=h-lerp(sh,h,.5); u/=max(np.linalg.norm(u),1e-6)
            for q in (-1,0,1): P.append((tube([h,h+u*.045+arr((0,q*.022,.01)),h+u*.085+arr((.01,q*.045,.012))],[.012,.010,.002],"twig",5,2,.8),I))
    if grow<.999:
        for k in range(12): a=k*2.4; t=1-grow; m=M(((.20+.26*t)*math.cos(a),(.20+.26*t)*math.sin(a),.02+.10*math.sin(math.pi*t)*(k%4)/3.),(0,-20,math.degrees(a)+90*t)); P.append((LFS[k%2],m) if k%3 else (CL[k%2],m@M(sc=.05)))
    if dust>=0: P+=puff((x,0,0),dust,.30,9,3,.4)
    return P
LFS=[leaf(.14,.045,m,-.3,.3,.009,nu=7,nv=5) for m in ("lfa","lfb")]
# =================================================================== teapot: cracked china on crab legs, spout to the left, face in front
TP=[(0,.0),(.10,.0),(.115,.012),(.100,.030),(.200,.090),(.262,.190),(.262,.270),(.215,.355),(.140,.405),(.128,.418),(.140,.432)]
rrT=lambda z: float(np.interp(z,[p[1] for p in TP[3:]],[p[0] for p in TP[3:]]))
def t_pot():
    on=lambda a,z,l=0.: arr([(rrT(z)+l)*math.cos(a),(rrT(z)+l)*math.sin(a),z])
    g=[lathe(TP,"china",36,.014,2,3),lathe([(.258,.165),(.2685,.175),(.2685,.186),(.262,.196)],"blue",36,.012,ink=0),lathe([(.137,.408),(.150,.418),(.146,.436)],"blue",30,0,ink=.4)]
    for k in range(7):          # painted flowers, not all of them finished
        a=1.0+k*.72; c=on(a,.265+.02*math.sin(k*3),.003); F=frame_z(c,(math.cos(a),math.sin(a),.12)); g+=[ball((.017,.017,.005),"blue",7,5,0,ink=0).x(m=F@M((.022*math.cos(b),.022*math.sin(b),0))) for b in np.linspace(0,6.283,6)[:5]]
    g+=[stroke([on(-.62,.36,.004),on(-.70,.30,.004),on(-.58,.25,.004),on(-.72,.19,.004),on(-.60,.13,.004)],.009),stroke([on(-.70,.30,.004),on(-.86,.28,.004)],.007),stroke([on(-.58,.25,.004),on(-.44,.22,.004)],.007),stroke([on(2.4,.36,.004),on(2.55,.28,.004),on(2.4,.22,.004)],.008)]
    g+=[tube([(0,-.23,.32),(0,-.36,.36),(0,-.42,.27),(0,-.36,.17),(0,-.25,.14)],[.030,.027,.026,.026,.028],"china",10,5,1.),tube([(0,-.415,.30),(0,-.415,.23)],[.030,.030],"rust",9,2,.8)]          # the handle has been mended with wire
    g+=[tube([(0,.20,.15),(0,.31,.17),(0,.36,.27),(0,.42,.375),(0,.47,.40)],[.070,.056,.042,.034,.040],"china",13,5,1.),ball((.030,.012,.030),"void",10,6,0,ink=0).x((0,.500,.413),(38,0,0))]
    return gsum(g)
POT=t_pot(); LIDG=gsum([lathe([(.145,.0),(.150,.010),(.115,.045),(.050,.070),(.030,.078)],"china",30,.014,2,2),lathe([(.146,.002),(.1535,.008),(.148,.018)],"blue",30,0,ink=0),ball((.036,.036,.034),"blue",12,9,.03,ink=.9).x((0,0,.108))])
def t_face(k):
    f=lambda y,z,l=0.: arr([math.sqrt(max(.002,rrT(z)**2-y*y))+l,y,z]); g=[]
    for s,R in ((1,.066),(-1,.054)):
        c=f(s*.100,.265,-.022); d=(1,s*.36,.16); g+=[eyeball(c,d,R,{"oh":.20,"mad":.28}.get(k,.34),"eyy")]
        if k!="oh": g.append(lidcap(c,d,R,s*(24 if k=="mad" else 4),.34 if k=="mad" else .50,"blue"))
    if k=="mad": g.append(maw(f,.085,lambda t:.170-.01*t*t,lambda t:.095+.04*t*t,"mouth","china",4,3,.030,.014,.008))
    elif k=="oh": g.append(ball((.012,.030,.036),"mouth",11,8,.05,ink=.7).x(f(0,.140,.0)))
    else: g.append(stroke([f(y,.150-.012*(1 if j%2 else -1),.006) for j,y in enumerate(np.linspace(-.09,.09,8))],.009))
    return gsum(g)
TF={k:t_face(k) for k in ("calm","mad","oh")}
TFT=((.18,.34,0.),(0.,.40,0.),(-.18,.34,0.),(-.18,-.34,0.),(0.,-.40,0.),(.18,-.34,0.))
def wisp(t,k):
    """a curl of steam: thin, tapered at both ends, never a ball"""
    s=1 if k%2 else -1; q=math.sin(math.pi*min(max(t,.02),.98)); return tube([(0,0,0),(.045*s*q,0,.05),(-.030*s*q,0,.105),(.040*s*q,0,.16),(.075*s*q,0,.20)],[.003,.020*q+.003,.026*q+.003,.016*q+.002,.002],"steam",8,4,0.)
def teapot(z=.17,x=0.,y=0.,sq=1.,rot=(0.,0.,0.),face="calm",lid=(0.,0.,0.,0.,0.),feet=TFT,steam=-1.,pour=-1.):
    w=1/math.sqrt(sq); B=M((x,y,z),rot,(w,w,sq)); P=[(POT,B),(TF[face],B),(LIDG,B@M((lid[0],lid[1],.425+lid[2]),(lid[3],lid[4],0)))]
    P.append((ball((.15,.15,.05),"crab",18,10,.05,2),B@M((0,0,.02))))
    for k,(fx,fy,fz) in enumerate(feet):          # crab legs: up, out and down again
        s=1 if fy>0 else -1; h=arr((x+fx*.55,y+s*.11,z+.03)); f=arr((fx*1.15+x,fy+y,fz)); kn=lerp(h,f,.55)+arr((fx*.25,s*.07,.15)); P.append((tube([h,lerp(h,kn,.6)+arr((0,0,.02)),kn,lerp(kn,f,.6)+arr((0,s*.012,.0)),f],[.030,.032,.030,.023,.004],"crab",9,3,1.,wobble=.08,seed=k),I)); P.append((ball(.034,"crab",9,7,.08,k,.9),M(tuple(kn))))
    tip=xf(B,[(0,.500,.415)])[0]; td=B[:3,:3]@arr((0,.62,.78)); td/=np.linalg.norm(td)
    if steam>=0:
        for k in range(2): t=(steam+k/2.)%1; P.append((wisp(t,k),M(tuple(tip+td*.03+arr((0,0,.03+.20*t))),(0,0,k*110+40))))
    if pour>=0:          # scalding tea in an arc, and the splash
        fw=arr((td[0],td[1],0)); fw/=max(np.linalg.norm(fw),1e-6); L=min(1.,pour*1.7); T_=np.linspace(max(0,(pour-.62)*2.4),L,9); arc=lambda t: tip+fw*(.02+.56*t)+arr((0,0,.16*t-(tip[2]+.14)*t*t)); q=min(1,max(0,(pour-.45)*2.5))
        if T_[-1]>T_[0]+.02: P.append((tube([arc(t) for t in T_],[.010+(.004+.022*u)*(1+.35*math.sin(u*15+pour*9)) if (0<j<8 or pour>.6 and j==8) else .004 for j,u in enumerate(np.linspace(0,1,9))],"tea",9,2,1.,flat=.55),I))
        if pour>.45:          # a flat puddle, a crown of small drops thrown wide, a breath of steam
            e=arc(1.)*arr((1,1,0)); k_=min(1,(pour-.45)/.5); P.append((ball((.07+.20*q,.06+.17*q,.012),"teal_",20,6,.12,1,.8),M(tuple(e+arr((0,0,.012))))))
            P+=[(ball((.016,.016,.024),"tea",7,5,.05,k,.8),M(tuple(e+arr(((.06+.30*k_)*math.cos(k*.698+.2),(.06+.30*k_)*math.sin(k*.698+.2),.03+.26*math.sin(math.pi*min(1,k_*.95))*(.6+.4*(k%2))))))) for k in range(9)]+[(wisp(min(1,(k_-.35)/.65+.12*k),k),M(tuple(e+arr((.15*math.cos(k*2.5+.6),.15*math.sin(k*2.5+.6),.05+.20*k_))),(0,0,k*90))) for k in range(2) if k_>.4]
    return P
# =================================================================== tailcoat: evening dress, nobody at home
def coatshell(sw,sp,dr):
    """torso open at the neck, dark inside; sw swings the tails back, sp spreads them, dr = flutter phase"""
    prof=[(.150,.0),(.158,.08),(.190,.22),(.222,.36),(.215,.45),(.150,.515),(.105,.535)]; q=spline([(a,b,0) for a,b in prof],3)[:, :2]; T_=np.linspace(0,1,len(q)); el=(.70,1.12); rr=lambda z: float(np.interp(z,q[:,1],q[:,0])); on=lambda a,z,l=0.: arr([(rr(z)+l)*el[0]*math.cos(a),(rr(z)+l)*el[1]*math.sin(a),z])
    def sh(U,V): a=V*6.2832; r=np.interp(U,T_,q[:,0]); z=np.interp(U,T_,q[:,1]); return r*el[0]*np.cos(a),r*el[1]*np.sin(a),z
    G2=lambda U,V,fn: tuple(np.moveaxis(np.array([[fn(u,v) for u,v in zip(r1,r2)] for r1,r2 in zip(U,V)]),-1,0))
    s0=sheet(sh,"coat",15,41,.022,1.1,back="lin"); g=[outw(s0),ball((.080,.125,.02),"void",16,6,0,ink=0).x((0,0,.47)),ball((.10,.16,.02),"void",16,6,0,ink=0).x((0,0,.02))]
    g+=[sheet(lambda U,V:G2(U,V,lambda u,v:on(lerp(-.62,.62,v)*(.35+.65*u),lerp(.06,.50,u),.012)),"dick",9,9,.016,.8)]+[ball(.013,"brs",7,5,0,ink=.6).x(on(0,z,.024)) for z in (.16,.26,.36)]
    for s in (1,-1):
        g.append(sheet(lambda U,V,s=s:G2(U,V,lambda u,v:on(s*(lerp(.20,.62,u)+v*(.42*math.sin(min(1,u*1.25)*math.pi)**.7+.03 if u*1.25<1 else .03)),lerp(.07,.515,u),.026)),"lapel",13,6,.014,.8)); g+=[ball(.015,"brs",7,5,0,ink=.7).x(on(s*.95,z,.014)) for z in (.10,.18)]
        def tail(U,V,s=s): a=s*lerp(1.55,3.05,V); L=.66-.10*V; w=lerp(1.,.42,U); r0=.150+.05*U; x=r0*el[0]*np.cos(a)-sw*.55*U**1.5-.03*U; y=s*(.03+(r0*el[1]*np.abs(np.sin(a))-.02)*w+sp*.30*U**1.3)+.030*np.sin(dr+U*5+V*2)*U; return x,y,.05-U*L*(1-.35*abs(sw)*U)+.04*np.sin(dr+U*6+s)*U*abs(sw)
        t=sheet(tail,"coat",13,9,.018,1.,back="lin")
        g.append(outw(t))
    def col(U,V): a=lerp(.55,2*math.pi-.55,V); r=.108+.035*U; return r*np.cos(a)*.95,r*1.18*np.sin(a),.520+.085*U*(1.05-.25*np.abs(V-.5))-.03*np.maximum(0,U-.6)
    g+=[outw(sheet(col,"lapel",6,25,.018,1.,back="lin"))]+[sheet(lambda U,V,s=s:(.155+.02*np.sin(V*3),s*(.006+U*.10),.515+(V-.5)*(.030+.080*U)),"tieb",5,5,.022,1.) for s in (1,-1)]+[ball((.024,.024,.024),"tieb",9,7,0,ink=.8).x((.162,0,.515))]
    g+=[ball((.032,.034,.030),"rose",11,8,.12,2,.9).x(on(.86,.40,.045)),leaf(.07,.026,"lfa",0,.2,.008,nu=6,nv=4).x(on(.92,.385,.03),(0,40,60))]+[ball((.030,.034,.010),"void",10,6,.2,k,.5).x(m=frame_z(on(a,z,.012),(math.cos(a),math.sin(a),0))) for k,(a,z) in enumerate(((2.5,.34),(3.7,.24),(-1.35,.13)))]          # moths have been here
    return gsum(g)
def outw(g):
    """the first material of a two-coloured sheet faces away from the vertical axis"""
    ms=list(dict.fromkeys(g.m));
    if len(ms)<2: return g
    f=g.f[[i for i,m in enumerate(g.m) if m==ms[0]]]; a,b,c=(g.v[f[:,i]] for i in range(3)); n=np.cross(b-a,c-a); p=(a+b+c)/3; p[:,2]=0
    if (n*p).sum()<0: g.m=[ms[1] if m==ms[0] else ms[0] for m in g.m]
    return g
_ts={}
def tailcoat(z=.62,x=0.,rot=(0.,0.,0.),sw=.15,sp=.10,dr=0.,hL=(.10,.42,.30),hR=(.10,-.42,.30),op=0.):
    B=M((x,0,z),rot); k=(round(sw,2),round(sp,2),round(dr,2)); g=_ts.get(k) or _ts.setdefault(k,coatshell(*k)); P=[(g,B)]
    for s,h in ((1,hL),(-1,hR)):          # sleeves with nothing in them, and a pair of gloves that have not noticed
        sh=arr((0,s*.205,.440)); h=arr(h); e=ik(sh,h,.235,.225,(-.2,s*.8,-.5)); d=h-e; d/=np.linalg.norm(d); g=[tube([sh+arr((0,-s*.05,.015)),lerp(sh,e,.5),e,lerp(e,h,.55),h],[.090,.082,.072,.070,.084],"coat",13,4,1.1),lathe([(.076,-.012),(.094,-.006),(.098,.020),(.088,.030)],"dick",16,.03,ink=.8).x(m=frame_z(h,d)),ball((.078,.078,.012),"void",12,6,0,ink=0).x(m=frame_z(h+d*.030,d)),ball(.014,"brs",7,5,0,ink=.7).x(m=frame_z(h,d)@M((.0,.098,.005)))]
        F=frame_z(h+d*.135,d,(0,0,1)); g.append(ball((.052,.040,.058),"glv",12,9,.05,2,1.).x(m=F))
        for j in range(4): q=(j-1.5)/1.5; b=xf(F,[(q*.036,0,.040)])[0]; g.append(tube([b,b+d*.055+F[:3,0]*q*.030*(1+op),b+d*(.100-.02*abs(q))+F[:3,0]*q*.060*(1+op)-arr((0,0,.02))],[.0165,.0155,.011],"glv",7,3,.8))
        g.append(tube([xf(F,[(s*.040,0,-.01)])[0],xf(F,[(s*.085,0,.030)])[0]],[.016,.011],"glv",7,2,.8)); P.append((gsum(g),B))
    return P
# =================================================================== butler: two metres of discretion
def b_head(k):
    HR=(.112,.105,.190); f=lambda y,z,l=0.: arr([HR[0]*math.sqrt(max(.03,1-(y/HR[1])**2-(z/HR[2])**2))*(1-.10*(z<-.05))+l,y,z]); g=[ball(HR,"skin",22,16,.025,3).d(lambda v:np.stack([v[:,0]*(1-.18*np.clip(-v[:,2]/.19,0,1)),v[:,1]*(1-.22*np.clip(-v[:,2]/.19,0,1)),v[:,2]],-1))]
    g+=[ball((.118,.111,.120),"hair",20,12,.03,5).x((-.018,0,.090))]+[tube([(.085,s*.045,.165),(.04,s*.088,.150),(-.03,s*.110,.09),(-.05,s*.106,.02)],[.010,.024,.026,.010],"hair",8,4,.8) for s in (1,-1)]          # parted in the middle, held by gravy
    for s in (1,-1):
        g.append(ball((.022,.018,.042),"skin",10,8,.05,ink=.9).x((-.01,s*.108,.02))); c=f(s*.046,.035,-.016); d=(1,s*.28,.10); g+=[eyeball(c,d,.042,.16 if k=="oh" else .30)]
        if k!="oh": g.append(lidcap(c,d,.042,s*(-6 if k=="calm" else 18),{"calm":.50,"mad":.40,"shut":.97}[k],"lid"))
        g+=[ball((.012,.034,.020),"lid",9,6,.08,ink=0).x(f(s*.050,-.018,-.004)),tube([f(s*.020,.090+(.02 if k!="mad" else -.015),.012),f(s*.050,.112+(.012 if k!="mad" else 0),.014),f(s*.084,.094,.008)],[.007,.010,.003],"hair",6,3,.6),stroke([f(s*.070,-.045,.003),f(s*.058,-.085,.003),f(s*.062,-.120,.003)],.005)]
        g+=[ball((.004,.006,.008),"pupil",6,4,0,ink=0).x(f(s*.012,-.030,.004)),tube([f(s*.004,-.062,.008),f(s*.030,-.058,.010),f(s*.058,-.040,.004)],[.008,.008,.002],"hair",6,3,.6)]          # a very thin moustache
    if k=="mad": g.append(ball((.010,.034,.022),"mouth",11,7,.05,ink=.6).x(f(0,-.105,.0)))
    elif k=="oh": g.append(ball((.010,.022,.032),"mouth",11,7,.05,ink=.6).x(f(0,-.110,.0)))
    else: g.append(stroke([f(-.030,-.108,.004),f(0,-.102,.005),f(.030,-.110,.004)],.006))
    return gsum(g)
BH={k:b_head(k) for k in ("calm","mad","oh","shut")}
def b_torso(op):
    """a narrow tailcoat, hips at the origin; op 1 = the seam down the back has burst: ribs, a spine and something raw"""
    P_=[(0,-.02),(.095,-.02),(.100,.06),(.112,.22),(.140,.42),(.150,.54),(.118,.62),(.050,.66),(0,.66)]; rr=lambda z: float(np.interp(z,[p[1] for p in P_[1:8]],[p[0] for p in P_[1:8]])); el=(.82,1.14); on=lambda a,z,l=0.: arr([(rr(z)+l)*el[0]*math.cos(a),(rr(z)+l)*el[1]*math.sin(a),z]); g=[lathe(P_,"coat",26,.02,8,2,ell=el)]
    G2=lambda fn: (lambda U,V: tuple(np.moveaxis(np.array([[fn(u,v) for u,v in zip(r1,r2)] for r1,r2 in zip(U,V)]),-1,0)))
    g+=[sheet(G2(lambda u,v:on(lerp(-.55,.55,v)*(.45+.55*u),lerp(.10,.62,u),.010)),"dick",9,9,.014,.8)]+[ball(.011,"brs",7,5,0,ink=.6).x(on(0,z,.020)) for z in (.20,.31,.42)]+[sheet(lambda U,V,s=s:(.118+.014*np.sin(V*3),s*(.004+U*.075),.622+(V-.5)*(.022+.060*U)),"tieb",5,5,.018,1.) for s in (1,-1)]
    for s in (1,-1): g.append(sheet(G2(lambda u,v,s=s:on(s*(lerp(.25,.56,u)+v*(.38*max(0.,math.sin(min(1,u*1.2)*math.pi))**.7+.03)),lerp(.10,.625,u),.020)),"lapel",11,5,.012,.8))
    if op>.02:
        w=.30+.55*op; tp=lambda u: .25+.75*max(0.,math.sin(math.pi*min(1,max(0,.08+.86*u))))**.7; g.append(sheet(G2(lambda u,v:on(math.pi+lerp(-w,w,v)*tp(u),lerp(.10,.58,u),.008)),"raw",13,9,.014,.8))
        for j in range(5): z=.18+.085*j; a=w*tp((z-.10)/.48)*.92; g.append(tube([on(math.pi+t*a,z+.012*abs(t),.022) for t in np.linspace(-1,1,7)],[.004]+[.013]*5+[.004],"bone",7,2,.8))
        for j in range(8): g.append(ball((.022,.020,.022),"bone",8,6,.06,j,.8).x(on(math.pi,.13+.060*j,.026)))
        for s in (1,-1): g.append(tube([on(math.pi+s*w*tp(u),lerp(.10,.58,u),.016) for u in np.linspace(0,1,9)],[.010]+[.020]*7+[.010],"cotb",7,2,.9)); g+=[stroke([on(math.pi+s*w*tp(u),lerp(.10,.58,u),.03),on(math.pi+s*(w*tp(u)+.16),lerp(.10,.58,u)+.012,.016)],.006) for u in (.25,.5,.75)]
    else: g+=[stroke([on(math.pi,z,.004) for z in np.linspace(.02,.60,8)],.007)]+[stroke([on(math.pi-.10,z-.012,.006),on(math.pi+.10,z+.012,.006)],.006) for z in (.14,.24,.34,.44)]          # the seam has been mended often
    return gsum(g)
BT={0:b_torso(0.),1:b_torso(1.),2:b_torso(.5)}
CLO=gsum([lathe([(.205,.0),(.212,.008),(.200,.022),(.190,.085),(.140,.160),(.060,.195),(0,.200)],"slv",30,.01,3,2),ball(.024,"brs",9,7,0,ink=.8).x((0,0,.222))]); TRAY=gsum([lathe([(0,-.012),(.225,-.012),(.262,.008),(.268,.018),(.255,.018),(.222,.0),(0,.0)],"slv",36,.006,2),lathe([(.240,.010),(.247,.014),(.252,.018)],"slvd",36,0,ink=0)])
def jelly():          # the main course
    p=[(0,0),(.165,0),(.172,.03),(.150,.13),(.120,.21),(.090,.225),(0,.215)]; k=lambda v:1+.10*np.cos(8*np.arctan2(v[:,1],v[:,0])); return lathe(p,"jel",48,.0,2,3).d(lambda v:np.stack([v[:,0]*k(v),v[:,1]*k(v),v[:,2]],-1))+ball((.030,.030,.028),"rose",9,7,.05,ink=.8).x((0,0,.235))
JELLY=jelly(); PLATE=lathe([(0,.0),(.06,.0),(.105,.018),(.108,.026),(.06,.012),(0,.012)],"china",24,.008,2,2)+lathe([(.090,.0175),(.099,.0225),(.102,.0245)],"blue",24,0,ink=0)
SHOE=ball((.115,.046,.042),"shoe",15,9,.03).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.030)],-1)).x((.055,0,.030))
def ghand(op): return gsum([ball((.046,.040,.050),"glv",12,9,.05,2).x((0,0,.012))]+[tube([(q*.026,.0,.045),(q*.034*(1+op),.0,.085),(q*.040*(1+op),.018*(1-op),.120-.015*abs(q))],[.0145,.0135,.010],"glv",7,3,.8) for q in (-1.4,-.45,.45,1.4)]+[tube([(.036,0,.0),(.070,.0,.030),(.080,.010,.055)],[.014,.013,.009],"glv",7,2,.8)])
GH={0:ghand(0.),1:ghand(1.)}
BREST=dict(hz=1.10,x=0.,lean=0.,side=0.,yaw=0.,neck=(0.,0.,0.),face="calm",fL=(.02,.085,0.,0.),fR=(-.02,-.085,0.,0.),tray=((.36,.03,1.40),(0.,-6.,0.)),hold=("L","B"),cloche=((0.,0.,0.),(0.,0.,0.)),clo=1,meal=1,plates=-1.,op=0,stars=-1.,dust=-1.,tail=(0.,0.),hR=None,hL=None)
def butler(hz,x,lean,side,yaw,neck,face,fL,fR,tray,hold,cloche,clo,meal,plates,op,stars,dust,tail,hR,hL):
    P=[]; B=M((x,0,hz),(side,lean,yaw)); P.append((BT[op],B)); N=B@M((.0,0,.66)); u=N[:3,2]
    Hb=xf(N,[(.0,0,0)])[0]; up=lerp(u,arr((0,0,1.)),.35); up/=np.linalg.norm(up); Hc=Hb+up*.235+arr((.035,0,0)); P.append((tube([Hb-u*.05,Hb+up*.07,Hc-up*.10],[.050,.040,.042],"skin",10,3,1.),I)); P.append((lathe([(.056,.0),(.074,.006),(.082,.060),(.068,.066)],"dick",16,.02,ink=.8),N@M((0,0,-.02)))); P.append((BH[face],M(tuple(Hc),(side*.4+neck[0],lean*.65+neck[1],yaw+neck[2]))))
    for s in (1,-1):          # swallow tails to the back of the knee
        sw,fl=tail; g=sheet(lambda U,V,s=s:(-(.05+.055*np.sin(lerp(.25,1.,V)*1.6))-U**1.4*(.05+.32*sw),s*(.012+.125*(1-V)*lerp(1.,.55,U)+fl*.10*U)+.015*np.sin(U*7+s)*U,.06-U*(.66-.10*(1-V))+.10*abs(sw)*U*U),"coat",12,6,.016,1.,back="lin")
        P.append((outw(g),B)); f=fL if s>0 else fR; F=M((f[0],f[1],f[2]),(0,f[3],s*8)); an=xf(F,[(0,0,.07)])[0]; hp=xf(B,[(0,s*.055,.0)])[0]; k=ik(hp,an,.54,.53,(1,s*.15,.1)); P+=[(tube([hp,lerp(hp,k,.55),k,lerp(k,an,.6),an-arr((0,0,.02))],[.074,.060,.052,.046,.052],"trs",12,4,1.1),I),(SHOE,F)]
    TM=M(*tray); P.append((TRAY,TM)); CM=TM@M((cloche[0][0],cloche[0][1],cloche[0][2]+.004),cloche[1])
    if meal: P.append((JELLY,TM@M(sc=(.88,.88,.72))))
    if clo: P.append((CLO,CM))
    if plates==-2.: P+=[(PLATE,TM@M((-.02+.05*k,(k-1)*.09,.02+.026*k))) for k in range(3)]
    if plates>=0:          # three of the good plates
        for k in range(3): t=max(0,plates*1.2-.08*k); a=(k-1)*.34; P.append((PLATE,M((x+.42+1.15*t*math.cos(a),1.15*t*math.sin(a),1.24+.10*t-.55*t*t),(20*math.sin(t*9+k),25*math.cos(t*8+k),t*400),1.15)))
    sh={s:xf(B,[(0,s*.150,.555)])[0] for s in (1,-1)}
    for s,m_,hh in ((1,hold[0],hL),(-1,hold[1],hR)):
        opn=0
        if hh is not None: w=arr(hh); d=None
        elif m_=="L": w=xf(TM,[(-.03,s*.10,-.055)])[0]; d=TM[:3,:3]@arr((1.,0,.05)); opn=1
        elif m_=="E": w=xf(TM,[(-.02,s*.262,-.005)])[0]; d=TM[:3,:3]@arr((1.,s*.05,0))
        elif m_=="K": w=xf(CM,[(0,0,.265)])[0]; d=-CM[:3,2]
        else: w=xf(B,[(-.165,s*.02,.16)])[0]; d=B[:3,:3]@arr((0,-s*1.,.15))          # behind the back, as it should be
        e=ik(sh[s],w,.36,.35,(-.35,s*.9,-.45)); d=arr(d)/np.linalg.norm(d) if d is not None else (w-e)/max(np.linalg.norm(w-e),1e-6); P+=[(tube([sh[s]+(sh[-s]-sh[s])*.12,lerp(sh[s],e,.5),e,lerp(e,w,.6),w-(w-e)*.05],[.070,.062,.050,.046,.050],"coat",12,4,1.1),I),(tube([w-(w-e)*.10,w-(w-e)*.01],[.054,.054],"dick",12,1,.8),I),(GH[opn],frame_z(w,d,(0,0,1) if abs(d[2])<.9 else (1,0,0))@M(sc=(-s,1,1)))]
    if stars>=0: P+=[(STAR,M((Hc[0]+.30*math.cos(stars+k*1.2566),Hc[1]+.30*math.sin(stars+k*1.2566),Hc[2]+.12+.03*math.sin(2*(stars+k))),(0,0,k*30))) for k in range(5)]
    if dust>=0: c=(x+.86,0.,.0); P+=puff(c,dust,.40,10,5,.5); P+=[(ball((.045,.045,.040),"jel",9,7,.08,k,.9),M((c[0]+.55*dust*math.cos(k*.9),.55*dust*math.sin(k*.9),.03+.55*math.sin(math.pi*min(1,dust*1.05))*(.4+.6*(k%3)/2)),(0,0,k*40),max(.05,1.15-dust*.7))) for k in range(7)]
    return P
# =================================================================== moves
def mk(rest): return lambda **k: {**rest,**k}
def F_heapling(an,n):
    R=dict(z=.10,x=0.,sq=1.,rot=(0.,0.,0.),face="grim",feet=((.10,.12,0.),(.10,-.12,0.),(-.12,.12,0.),(-.12,-.12,0.)),hL=(.14,.32,.26),hR=(.14,-.32,.26),grow=1.,dust=-1.); K=mk(R); T=[2*math.pi*i/n for i in range(n)]
    if an=="idle": return [K(z=.10+.012*br(w),sq=1+.06*br(w),rot=(2*math.sin(w),0,4*math.sin(w-.5)),face="shut" if i==8 else "grim",hL=(.14,.32,.26+.03*math.sin(w-1)),hR=(.14,-.32,.26+.03*math.sin(w-1.6))) for i,w in enumerate(T)]
    if an=="walk": return [K(z=.10+.055*abs(math.sin(w)),sq=.93+.14*abs(math.sin(w-.2)),rot=(9*math.sin(w),6,8*math.cos(w)),feet=tuple((fx+.10*math.cos(w+p),fy,.08*max(0,math.sin(w+p))) for (fx,fy,_),p in zip(R["feet"],(0,math.pi,math.pi,0))),hL=(.16+.08*math.sin(w),.32,.30+.06*abs(math.cos(w))),hR=(.16-.08*math.sin(w),-.32,.30+.06*abs(math.cos(w)))) for w in T]
    if an=="rise":
        D=shots([(0.,K(grow=0.,z=.0)),(.25,K(grow=.08,z=.0,sq=1.05)),(.45,K(grow=.45,z=.02,sq=.9)),(.65,K(grow=.95,z=.17,sq=1.22,hL=(.10,.34,.52),hR=(.10,-.34,.52))),(.82,K(grow=1.,z=.08,sq=.88,hL=(.16,.36,.22),hR=(.16,-.36,.22))),(1.,K())],n)
        for i,d in enumerate(D): d["face"]="yell" if 5<=i<=7 else "grim"
        return D
    W=K(z=.055,sq=.74,rot=(0,-12,0),hL=(-.02,.36,.40),hR=(-.02,-.36,.40),face="yell")
    if an=="windup":
        D=shots([(0.,K()),(.45,K(z=.05,sq=.66,rot=(0,-14,0),hL=(-.04,.38,.38),hR=(-.04,-.38,.38))),(.65,W),(1.,W)],n)
        for i,d in enumerate(D): d["rot"]=(120*shiver(i,n,.5,.03),d["rot"][1],0); d["face"]="yell" if i>2 else "grim"
        return D
    if an=="attack":
        up=dict(feet=((.16,.13,.14),(.16,-.13,.14),(-.18,.10,.12),(-.18,-.10,.12))); D=shots([(0.,W),(.18,K(z=.22,x=.05,sq=1.28,rot=(0,10,0),hL=(.26,.24,.46),hR=(.26,-.24,.46),**up)),(.45,K(z=.30,x=.12,sq=1.08,rot=(0,24,0),hL=(.38,.20,.36),hR=(.38,-.20,.36),**up)),(.68,K(z=.07,x=.14,sq=.70,rot=(0,14,0),hL=(.40,.24,.12),hR=(.40,-.24,.12))),(.85,K(z=.12,x=.06,sq=1.08)),(1.,K())],n)
        for i,d in enumerate(D): d["face"]="yell" if i<8 else "grim"; d["dust"]=(i-5)/4. if 6<=i<9 else -1.
        return D
    return [K(z=.12+.02*math.cos(w),x=-.05-.02*math.cos(w),sq=.88+.06*math.sin(w),rot=(9*math.sin(w),-22,0),face="oh",hL=(.10,.36,.46),hR=(.10,-.36,.46)) for w in T]
def F_teapot(an,n):
    R=dict(z=.17,x=0.,y=0.,sq=1.,rot=(0.,0.,0.),face="calm",lid=(0.,0.,0.,0.,0.),feet=TFT,steam=-1.,pour=-1.); K=mk(R); T=[2*math.pi*i/n for i in range(n)]
    if an=="idle": return [K(z=.17+.014*br(w),sq=1+.03*br(w),rot=(2*math.sin(w-.4),0,0),lid=(0,0,max(0,.018*math.sin(w*2-1)),4*math.sin(w*2-1),0),steam=i/n) for i,w in enumerate(T)]
    if an=="walk":          # sideways, spout first
        return [K(z=.185+.020*abs(math.sin(w)),rot=(5*math.sin(w),0,3*math.cos(w)),lid=(0,.006*math.cos(w),.020*abs(math.sin(w-.5)),6*math.sin(w-.5),0),feet=tuple((fx,fy+.075*math.cos(w+p),.085*max(0,math.sin(w+p))) for (fx,fy,_),p in zip(TFT,(0,math.pi,0,math.pi,0,math.pi))),steam=i/n) for i,w in enumerate(T)]
    W=K(z=.21,rot=(24.,0.,-90.),face="mad",sq=1.04)          # the pot swings round until the spout points at you
    if an=="windup":
        D=shots([(0.,K()),(.18,K(z=.135,sq=.90,rot=(-8.,0.,14.))),(.48,{**W,"z":.24,"rot":(32.,0.,-96.),"sq":1.09}),(.66,W),(1.,W)],n)
        for i,d in enumerate(D): j=shiver(i,n,.4,.03); d["lid"]=(0,0,abs(j)*1.4+(.02 if i>3 else 0),j*400,j*200); d["face"]="mad" if i>1 else "calm"; d["steam"]=(i/5.)%1
        return D
    if an=="attack":
        D=shots([(0.,W),(.14,{**W,"z":.24,"rot":(34.,0.,-90.),"sq":1.10}),(.30,{**W,"z":.20,"x":.04,"rot":(-30.,0.,-90.),"sq":.94,"lid":(0,.02,.10,-18.,0.)}),(.60,{**W,"z":.21,"x":.03,"rot":(-24.,0.,-90.),"lid":(0,.01,.03,-8.,0.)}),(.80,K(z=.18,rot=(4.,0.,-38.),face="mad")),(1.,K())],n)
        for i,d in enumerate(D): d["pour"]=(-1.,-1.,.20,.36,.52,.70,.88,1.05,-1.,-1.)[i]; d["face"]="mad" if i<8 else "calm"
        return D
    return [K(z=.19+.012*math.cos(w),x=-.05,rot=(6*math.sin(w),-16-3*math.cos(w),0),face="oh",lid=(-.02,0,.11+.03*math.cos(w),10*math.sin(w),-22),sq=.94,feet=tuple((fx,fy*1.12,.05*(k in (0,5))*(1+math.sin(w))) for k,(fx,fy,_) in enumerate(TFT))) for w in T]
def F_tailcoat(an,n):
    R=dict(z=.62,x=0.,rot=(0.,0.,0.),sw=.15,sp=.10,dr=0.,hL=(.10,.42,.30),hR=(.10,-.42,.30),op=0.); K=mk(R); T=[2*math.pi*i/n for i in range(n)]
    if an=="fly": return [K(z=.64+.045*math.sin(w),rot=(4*math.sin(w-.5),12+3*math.cos(w),4*math.sin(w)),sw=.42+.10*math.sin(w-1.2),sp=.12+.06*math.cos(w),dr=w,hL=(.13+.03*math.sin(w-1),.40+.02*math.cos(w),.15+.05*math.sin(w-1)),hR=(.13+.03*math.sin(w-1.6),-.40-.02*math.cos(w),.15+.05*math.sin(w-1.6))) for w in T]
    W=K(z=.80,x=-.10,rot=(0.,-20.,0.),sw=-.25,sp=.75,dr=2.,hL=(.02,.60,.66),hR=(.02,-.60,.66),op=1.); F0=K(z=.64,rot=(0.,12.,0.),sw=.42,hL=(.13,.40,.15),hR=(.13,-.40,.15))
    if an=="windup":
        D=shots([(0.,F0),(.20,K(z=.55,rot=(0.,18.,0.),sw=.6,dr=.6,hL=(.20,.26,.12),hR=(.20,-.26,.12))),(.50,{**W,"z":.86,"rot":(0.,-26.,0.),"hL":(-.02,.63,.72),"hR":(-.02,-.63,.72)}),(.68,W),(1.,{**W,"dr":3.4})],n)
        for i,d in enumerate(D): j=shiver(i,n,.6,.012); d["hL"]=(d["hL"][0],d["hL"][1],d["hL"][2]+j); d["hR"]=(d["hR"][0],d["hR"][1],d["hR"][2]-j)
        return D
    if an=="attack": return shots([(0.,{**W,"dr":3.4}),(.14,K(z=.74,x=.0,rot=(0.,30.,0.),sw=.9,sp=.4,dr=4.2,hL=(.10,.50,.80),hR=(.10,-.50,.80),op=1.)),(.34,K(z=.40,x=.12,rot=(0.,74.,0.),sw=1.05,sp=.2,dr=5.4,hL=(.06,.24,.86),hR=(.06,-.24,.86),op=1.)),(.62,K(z=.40,x=.12,rot=(0.,70.,0.),sw=1.0,sp=.25,dr=8.,hL=(.10,.22,.84),hR=(.10,-.22,.84),op=1.)),(.84,K(z=.62,x=.04,rot=(0.,18.,0.),sw=.7,sp=.15,dr=11.,hL=(.16,.36,.30),hR=(.16,-.36,.30))),(1.,{**F0,"dr":4*math.pi})],n)
    return [K(z=.66+.03*math.cos(w),x=-.08,rot=(10*math.sin(w),-30-5*math.cos(w),8*math.cos(w)),sw=-.55+.1*math.sin(w),sp=.45,dr=w,hL=(.26,.44+.03*math.sin(w),.50),hR=(.26,-.44+.03*math.sin(w),.50),op=1.) for w in T]
def F_butler(an,n):
    K=mk(BREST); T=[2*math.pi*i/n for i in range(n)]
    if an=="idle": return [K(hz=1.10+.004*br(w),lean=-2+1.*br(w),neck=(2*math.sin(w-.6),-4+2*math.sin(w),5*math.sin(w-.3)),tray=((.36,.03,1.40+.012*math.sin(w-.5)),(2.5*math.sin(w-.9),-6.,0.)),face="shut" if i in (11,12,13) else "calm",tail=(.04*math.sin(w-1),0.)) for i,w in enumerate(T)]
    if an=="walk":          # long stiff steps; the tray does not move at all
        D=[]
        for w in T:
            c=math.cos(w); f=lambda p: (.24*math.cos(p),0,.10*max(0,math.sin(p)),-24*max(0,math.sin(p))); a,b=f(w),f(w+math.pi); D.append(K(hz=1.075+.022*abs(math.sin(w)),lean=3.,yaw=7*c,neck=(0.,-9.,-7*c),fL=(a[0],.075,a[2],a[3]),fR=(b[0],-.075,b[2],b[3]),tray=((.40,.03,1.40+.006*math.sin(2*w)),(0.,-6.,0.)),tail=(.16+.10*math.sin(2*w-1),.12)))
        return D
    W=K(hz=1.12,x=-.04,lean=-13.,neck=(0.,22.,0.),face="mad",tray=((-.06,.04,2.36),(0.,-8.,0.)),hold=("L","L"),cloche=((.0,-.03,.10),(-12.,0.,0.)),fL=(.14,.09,0.,0.),fR=(-.14,-.09,0.,10.),tail=(-.1,.15))
    if an=="windup":
        D=shots([(0.,K()),(.20,K(hz=1.03,lean=8.,neck=(0.,-10.,0.),tray=((.40,.03,1.22),(0.,-4.,0.)),hold=("L","L"))),(.52,{**W,"hz":1.14,"lean":-17.,"tray":((-.10,.04,2.42),(0.,-12.,0.)),"cloche":((.0,-.04,.15),(-18.,0.,0.))}),(.68,W),(1.,W)],n)
        for i,d in enumerate(D): j=shiver(i,n,.6,.010); d["tray"]=((d["tray"][0][0],d["tray"][0][1]+j,d["tray"][0][2]),(d["tray"][1][0]+j*300,d["tray"][1][1],0.)); d["face"]="mad" if i>1 else "calm"; d["hold"]=("L","B") if i==0 else ("L","L"); d["cloche"]=(d["cloche"][0],(d["cloche"][1][0]+j*500,j*300,0.))
        return D
    if an=="attack":          # dinner is served
        DN=dict(hz=.98,x=.08,lean=44.,neck=(0.,-22.,0.),face="mad",fL=(.26,.10,0.,0.),fR=(-.20,-.10,0.,24.),hold=("L","K"),tail=(.5,.2))
        D=shots([(0.,W),(.12,K(hz=1.12,x=.02,lean=6.,neck=(0.,-4.,0.),face="mad",tray=((.52,.04,1.86),(0.,30.,0.)),hold=("L","K"),cloche=((-.10,-.22,.34),(-30.,-20.,0.)),fL=(.22,.10,.04,-8.),fR=(-.16,-.10,0.,14.),tail=(.3,.2))),(.24,K(**DN,tray=((.74,.03,.60),(0.,118.,0.)),cloche=((-.30,-.40,.10),(-50.,-30.,0.)))),(.45,K(**{**DN,"lean":38.},tray=((.72,.03,.72),(0.,108.,0.)),cloche=((-.30,-.40,.10),(-50.,-30.,0.)))),(.78,K(hz=1.07,lean=8.,neck=(0.,-6.,0.),tray=((.42,.03,1.26),(0.,8.,0.)),cloche=((0.,-.04,.10),(-8.,0.,0.)),tail=(.1,0.))),(1.,K())],n)
        for i,d in enumerate(D):
            d["face"]="mad" if i<8 else "calm"; d["hold"]=("L","L") if i<1 else ("E","E") if i<8 else ("L","B"); d["meal"]=0 if 2<=i<=6 else 1; d["dust"]=(i-1.6)/4.6 if 2<=i<=6 else -1.
        return D
    if an=="throw":          # plates, from the wrist
        A_=K(hz=1.08,lean=2.,yaw=-46.,neck=(0.,-4.,38.),face="mad",tray=((.10,-.44,1.46),(0.,-4.,-40.)),hold=("E","E"),fL=(.14,.10,0.,0.),fR=(-.12,-.10,0.,0.),tail=(.1,.1)); B_=K(hz=1.05,x=.03,lean=14.,yaw=42.,neck=(0.,-8.,-34.),face="mad",tray=((.52,.30,1.36),(-14.,14.,40.)),hold=("E","E"),fL=(.20,.10,0.,0.),fR=(-.16,-.10,0.,16.),tail=(.3,.25))
        D=shots([(0.,A_),(.10,{**A_,"yaw":-54.}),(.30,B_),(.55,{**B_,"yaw":36.}),(.82,K(lean=2.,yaw=8.,tray=((.40,.05,1.36),(0.,-4.,6.)))),(1.,K())],n)
        for i,d in enumerate(D): d["plates"]=(-2.,-2.,.05,.22,.40,.58,.76,.94,-1.,-1.)[i]; d["clo"]=d["meal"]=int(i>=8); d["hold"]=("E","E") if i<7 else ("L","B"); d["face"]="mad" if i<8 else "calm"
        return D
    if an=="dazed":          # the bow. He would rather die than not
        D=[]
        for i,w in enumerate(T):
            s=math.sin(w); t=((.60+.03*s,.26,.34+.012*math.cos(w)),(0.,84+7*math.sin(w-1.2),16.)); D.append(K(hz=1.03+.008*math.cos(2*w),x=-.10,lean=104+3*s,side=2*math.sin(w-.6),neck=(3*s,20+4*math.sin(w-1),0.),face="shut",fL=(.05,.10,0.,0.),fR=(-.04,-.10,0.,0.),tray=t,hL=tuple(xf(M(*t),[(-.262,0,-.01)])[0]+arr((0,0,.03))),hR=(.52+.05*math.sin(w-.9),-.20,.60),clo=0,meal=0,op=1,stars=1.2566*i/n,tail=(.55,.35)))
        return D
    return [K(hz=1.09,x=-.07,lean=-19-3*math.cos(w),side=4*math.sin(w),neck=(6*math.sin(w),-6,0.),face="oh",tray=((.42,.05,1.50+.03*math.cos(w)),(9*math.sin(w),-16,0.)),cloche=((0.,0.,.07+.03*math.cos(w)),(9*math.sin(w),-10,0.)),hR=(.20,-.44,1.72+.03*math.sin(w)),op=2,fL=(.12,.09,.05,-14.),fR=(-.10,-.09,0.,0.),tail=(-.35,.2)) for w in T]
def sprung(D,dt,loop,nm):
    if nm=="butler":
        for d,x in zip(D,lag(D,lambda d:d["lean"]+60*d["x"],dt,2.6,.22,loop)): d["tail"]=(cl(d["tail"][0]+.018*x,1.),d["tail"][1])
    if nm=="tailcoat":
        a=lag(D,lambda d:d["rot"][1]+110*d["x"],dt,2.4,.24,loop); b=lag(D,lambda d:d["z"],dt,2.6,.24,loop)
        for d,x,z in zip(D,a,b): d["sw"]=cl(d["sw"]+.010*x,1.2); d["sp"]=cl(d["sp"]+max(0,-z)*1.5,1.)
C4=dict(
 heapling=(heapling,F_heapling,[("idle",18,15),("walk",16,24),("rise",10,25),("windup",10,25),("attack",10,48),("hurt",4,20)],(260,240,170),.24),
 teapot=(teapot,F_teapot,[("idle",18,15),("walk",16,22),("windup",10,15),("attack",10,25),("hurt",4,20)],(400,340,230),.38),
 tailcoat=(tailcoat,F_tailcoat,[("fly",16,20),("windup",10,20),("attack",10,20),("hurt",4,20)],(460,420,310),.24),
 butler=(butler,F_butler,[("idle",18,15),("walk",16,20),("windup",10,15),("attack",10,25),("throw",10,25),("dazed",16,15),("hurt",4,20)],(660,660,520),.30))
if __name__=="__main__":
    a=args(); nm=a[0]; bd,fr,A,(w,h,ay),bl=C4[nm]; _c={}
    def pose(an,i,n):
        if an not in _c: D=fr(an,n); sprung(D,1/20,an in ("idle","walk","fly","dazed","hurt"),nm); _c[an]=D
        return bd(**_c[an][i])
    V5=(0,1,2,5,7); TS=dict(heapling=(("idle",0),("walk",3),("rise",3),("windup",7),("attack",4)),teapot=(("idle",0),("walk",3),("windup",7),("attack",4),("hurt",0)),tailcoat=(("fly",3),("windup",7),("attack",3),("hurt",0)),butler=(("idle",0),("walk",3),("windup",7),("attack",3),("throw",4),("dazed",3)))
    ts=None
    if len(a)>1 and a[1]=="test": ts=eval(a[2]) if len(a)>2 else [(x,i,V5) for x,i in TS[nm]]
    render_char(nm,pose,A,w,h,ay,bl,test=ts,only=a[1].split(",") if len(a)>1 and not ts else None)
