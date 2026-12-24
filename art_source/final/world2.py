"""The Bramble Catacombs: five grounds, ten trees, cocoon and gourds."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
Z=lambda v: arr([0,0,v])
def S(x,y=0.,z=0.): return RIGHT*x+TOWARD*y+Z(z)           # x right on screen, y towards the viewer, z up
def bank_w2():
    bank2(); family()
    mat("cane","#75694a","#4a4038",var=.6,ns=6,stripe=(7,.2,"#3f372f"),hatch=.4); mat("caned","#574754","#362b38",var=.6,ns=6,stripe=(7,.2,"#2b222d"),hatch=.35); mat("leafo","#84894a","#585f36",var=.6,spots=("#7d5434",7.,.60)); mat("hip","#b04a34","#74283a",var=.5,gloss=.5)
    mat("silk","#dcd6e0","#ada4bd",var=.5,ns=5,hatch=.25); mat("strand","#d8d2de",hatch=0,edge=.2); mat("lbark","#9689a2","#655a74",ns=5,var=.6,stripe=(9,.22,"#574c66"),hatch=.4); gauze("veilg","#cfc6da","#a497b6",.46,16.)
    mat("boneb","#e3d5b0","#b39d77",var=.6,ns=4,hatch=.4); mat("boned","#b9a57e","#877253",var=.6,ns=5); mat("sock","#33252a",hatch=0,edge=0,flatlit=.6)
    mat("bstone","#73899a","#48596b",var=.6,ns=3.5,hatch=.4); mat("bstone2","#5b7082","#3b4a5a",var=.6,ns=4); mat("water","#4f8090","#2e5362",var=.5,ns=3,hatch=0,gloss=.9); mat("coff","#7d5442","#523636",var=.6,ns=5,hatch=.4); mat("coffd","#583b38","#3a272c",var=.6,ns=5); mat("brassd","#bd9a55","#80633a",var=.5,gloss=.5); mat("algae","#6f8f5a","#4a6a4a",var=.6)
    mat("rosek","#6a3044","#3d1c2e",var=.6,ns=4,hatch=.35); mat("rosek2","#96384a","#5c2335",var=.6,ns=4); mat("rosest","#66714a","#454c36",var=.6,ns=6,hatch=.35); mat("roselv","#64794f","#414f3a",var=.6,spots=("#7d5434",6.,.60))
    mat("gour","#dc8236","#a85228",var=.6,ns=4,tn=.10); mat("gourst","#7c7a44","#545432",var=.5); mat("fuse","#b59a6e","#7e6748",rings=(40,.3,"#5d4a38")); mat("spark","#ffd870","#f59a3a",emit=.7,hatch=0,edge=.1,tn=0); mat("inglow","#dff0a4","#aecb6c",emit=.55,hatch=0,edge=.25,tn=0); mat("silkw","#e4dfcf","#b9b09d",var=.55,ns=4.5,hatch=.28)
# ------------------------------------------------------------------ grounds
def runner(col,n,seed,cols,L,w,al):
    """bits of thorny vine lying on the soil, no curls"""
    P,r=spread(n,seed)
    for x,y in P:
        N=int(r.uniform(*L)/2.); a=r.uniform(0,6.28); cc=hx(cols[r.randint(len(cols))]); A=r.uniform(*al); ph=r.uniform(0,6.28); w0=r.uniform(*w)
        for i in range(N):
            u=i/N; a+=.012*math.sin(ph+u*5)+(r.uniform(-.55,.55) if i%22==21 else 0); x+=2*math.cos(a); y+=2*math.sin(a); q=w0*(1-.6*u)
            stamp(col,x+1.6,y+1.6,4,lambda dx,dy:((1-sm(np.hypot(dx,dy)-q,-.6,.8))*A*.5,cc*.45*np.ones(dx.shape+(1,)))); stamp(col,x,y,4,lambda dx,dy:((1-sm(np.hypot(dx,dy)-q,-.6,.6))*A,cc*(1-.10*(dx+dy))[...,None]))
            if i%9==4:
                b=a+(1.2 if (i//9)%2 else -1.2); l=q*2.6+7; cb,sb=math.cos(b),math.sin(b)
                stamp(col,x,y,int(l)+2,lambda dx,dy:((1-sm(np.abs(-dx*sb+dy*cb)-3.1*(1-np.clip((dx*cb+dy*sb)/l,0,1)),-.4,.6))*((dx*cb+dy*sb)>0)*((dx*cb+dy*sb)<l)*A,np.clip(cc*1.75,0,1)*np.ones(dx.shape+(1,))))
def cobweb(col,n,seed,c,size,al):
    P,r=spread(n,seed)
    for x,y in P:
        R=r.uniform(*size); m=r.randint(7,11); ph=r.uniform(0,6.28); A=r.uniform(*al); cut=r.uniform(0,6.28); jr=r.uniform(-.12,.12,m)
        def fn(dx,dy):
            d=np.hypot(dx,dy); th=(np.arctan2(dy,dx)-ph)%6.2832; s=th/6.2832*m; k=np.abs(s-np.round(s)); spoke=1-sm(k*6.2832/m*d,.4,1.2); sag=1-.16*np.sin((s%1)*math.pi); e=d/(R*sag); ring=1-sm(np.abs((e*6)%1-.5)*R/6,R/12-1.5,R/12-.4); ring=sm(np.abs((e*6)%1-.5)*R/6,R/12-1.3,R/12-.5)
            return np.clip(np.maximum(spoke,ring),0,1)*(d<R*sag)*sm(np.cos(np.arctan2(dy,dx)-cut),-.75,-.35)*(1-.5*d/R)*A,hx(c)*np.ones(dx.shape+(1,))
        stamp(col,x,y,int(R)+2,fn)
def tinybones(col,n,seed,cols,size,al,mask=None):
    P,r=spread(n,seed)
    for x,y in P:
        if mask is not None and mask[int(y)%Q,int(x)%Q]<r.rand(): continue
        an=r.uniform(0,6.28); L=r.uniform(*size); cc=hx(cols[r.randint(len(cols))]); A=r.uniform(*al); w=L*.13+.7; bd=r.uniform(-.12,.12); ca,sa=math.cos(an),math.sin(an); rib=r.rand()<.3
        def dist(dx,dy):
            u=dx*ca+dy*sa; v=-dx*sa+dy*ca
            if rib: v=v-(.5-(u/L)**2*.5)*L*.55
            else: v=v-bd*u*u/L
            d=np.hypot(np.maximum(np.abs(u)-L,0),v)-w*(1-.25*(1-np.abs(u)/L))
            if not rib:
                for su in (1,-1):
                    for sv in (1,-1): d=np.minimum(d,np.hypot(u-su*L,v-sv*w*.75)-w*.95)
            return d
        stamp(col,x+1.8,y+2.2,int(L*1.3)+6,lambda dx,dy:((1-sm(dist(dx,dy),-1,1.2))*A*.55,hx("#3a2e2a")*np.ones(dx.shape+(1,))))
        def fn(dx,dy): d=dist(dx,dy); m=1-sm(d,-.6,.6); return m*A,cc*(1-.55*m*sm(d,-1.8,-.4)+.10*np.clip(-(dx+dy)/6,-1,1))[...,None]
        stamp(col,x,y,int(L*1.3)+6,fn)
def grounds2():
    want=[a for a in args() if a.startswith("ground_")]; go=lambda n: not want or n in want
    if go("ground_briar"):
        c=wash(("#77704a","#5f593a","#8a8156","#2f2b20"),110,clod=.5,n=38); k=sm(F(8,115,3),.38,.62); leafs(c,700,111,("#7c7a48","#6a6340","#8c7c4a"),(6,12),(.35,.65),.5,k*.8+.2); runner(c,34,112,("#5b4636","#4c3b34","#6b513a"),(130,320),(2.6,4.4),(.85,1.)); leafs(c,150,113,("#8a8c4c","#90553c","#6f7440"),(7,12),(.7,.9),.6); ticks(c,480,114,"#2a261c",(.25,.5)); scratches(c,70,115,"#2a261c",(.25,.5)); texture("ground_briar",squash(relief(c,F(20,116,3),3.6)))
    if go("ground_veil"):
        c=wash(("#87809a","#6d6781","#9b94ab","#343044"),120,clod=.4,n=34); e,_=vor(90,121); dr=sm(F(5,122,2),.50,.60); c=c+(hx("#b9b2c6")-c)*(dr*.34)[...,None]; net=(1-sm(e,.02,.15))*dr; c=c+(hx("#ddd8e4")-c)*(net*.60)[...,None]; edge=(1-sm(np.abs(F(5,122,2)-.515),.002,.009)); c=c+(hx("#ddd8e4")-c)*(edge*.55)[...,None]; sh=(1-sm(np.abs(F(5,122,2)-.495),.004,.018)); c=c*(1-.14*sh)[...,None]
        cobweb(c,26,123,"#e4e0ea",(34,74),(.55,.85)); ticks(c,420,124,"#2c283a",(.25,.5)); scratches(c,70,125,"#2c283a",(.25,.5)); texture("ground_veil",squash(relief(c,F(18,126,3)*.8+dr*.10,3.6)))
    if go("ground_bones"):
        c=wash(("#94886c","#7b7058","#a89b7c","#3a3127"),130,clod=.45,n=30); h=F(4,131,2); st=np.zeros(h.shape); 
        for l in (.44,.57): st+=sm(h,l-.004,l+.004); c=c*(1-.30*(1-sm(np.abs(h-l+.010),.002,.018)))[...,None]
        c=c*(.90+.09*st)[...,None]; tinybones(c,2300,132,("#c9bc98","#b8aa86","#d3c8a8"),(4,10),(.6,.9)); tinybones(c,330,133,("#e0d5b6","#d3c5a0"),(10,17),(.85,1.)); ticks(c,360,134,"#3a3127",(.25,.5)); texture("ground_bones",squash(relief(c,F(20,135,3)*.6+st*.035,4)))
    if go("ground_crypt"):
        e,i=vor(11,141,.045); c=wash(("#48606f","#38505f","#577381","#141d28"),140,clod=.0,n=24); c=c*(.86+.26*i)[...,None]; c=c*(1-.55*(1-sm(e,.015,.075)))[...,None]; w=sm(F(5,142,4),.50,.60); c=c+(hx("#24384a")-c)*(w*.55)[...,None]
        n2=F(13,143,3); gl=sm(n2,.60,.66)*w; c=c+(hx("#7fa6b4")-c)*(gl*.13)[...,None]; dots(c,500,144,("#5f8a72","#4d7462"),(1.8,5.),(.35,.7),.4,.2,1-w); ticks(c,420,145,"#101822",(.3,.6)); scratches(c,90,146,"#101822",(.25,.5)); c=squash(relief(c,F(18,147,3)*.5+sm(e,.02,.14)*.045,4)); dots(c,110,148,("#c4dfe2",),(1.,2.2),(.5,.9)); texture("ground_crypt",c)
    if go("ground_rose"):
        c=wash(("#7c4443","#643436","#8f5550","#2c171b"),150,clod=.55,n=38); k=sm(F(6,151,3),.40,.62)*.8+.2; leafs(c,1100,152,("#7d3a40","#6a3036","#8d4a48"),(7,12),(.35,.65),.45,k); leafs(c,420,153,("#a8404c","#8f2f42","#b85a5c","#6b2438"),(8,14),(.75,.95),.6,k); leafs(c,60,154,("#7a7a4c",),(8,13),(.7,.9),.6); ticks(c,460,155,"#2a1418",(.25,.5)); scratches(c,70,156,"#2a1418",(.25,.5)); texture("ground_rose",squash(relief(c,F(20,157,3),3.6)))
# ------------------------------------------------------------------ helpers
def cane(p,r0,seed,nt,m="cane",tl=2.6,r1=.12,tm="thorn",sm_=6):
    """thorny cane through p, thorns tl times as long as the cane is thick"""
    rr=np.random.RandomState(seed); n=len(p); rad=[r0*lerp(1,r1,(i/(n-1))**1.6) for i in range(n)]; q=spline(arr(p),6); G=[tube(p,rad,m,9,sm_,1.,wobble=.14,seed=seed)]
    for k in np.linspace(3,len(q)-4,nt).astype(int):
        t=q[k+1]-q[k-1]; t/=np.linalg.norm(t); d=np.cross(t,rr.normal(size=3)); d/=np.linalg.norm(d); w=r0*lerp(1,r1,(k/len(q))**1.6); l=max(w*tl,.05); b=q[k]+d*w*.6; G.append(tube([b,b+d*l*.45+t*l*.06,b+d*l+t*l*.35],[w*.55+.006,w*.32+.004,.0015],tm,6,2,.75))
    return G
def rose(s,m1="rosek",m2="rosek2",n=17,seed=0,open_=1.):
    """layered rose opening along +Z, radius about s"""
    rr=np.random.RandomState(seed); G=[ball((s*.24,s*.24,s*.30),m2,12,9,.06,1,.8).x((0,0,s*.30))]
    for k in range(n):
        u=k/(n-1); L=s*lerp(.95,.40,u); el=lerp(12*open_+4,80,u**.8); a=k*137.5+rr.uniform(-10,10); rad=s*lerp(.12,.05,u)
        G.append(leaf(L,L*lerp(.50,.62,u),m1 if k%5 else m2,lerp(-.10,.35,u),.55,.012+s*.012,[.45,.85,1,1.03,.92,.62,.16],10,8,.06,k+seed,ink=.9).x((rad*math.cos(math.radians(a)),rad*math.sin(math.radians(a)),s*.10+s*.12*u),(0,-el,a)))
    return gsum(G)
def rleaf(L,seed,m="roselv",cu=-.45): return leaf(L,L*.40,m,cu,.35,.014,[.12,.62,.95,1.02,.85,.55,.05],13,7,.14,seed)+stroke([(L*u,0,cu*u*u*L+.013) for u in np.linspace(.03,.9,6)],.007)
def web(p,R,n=9,rings=4,seed=1,a0=0.,a1=6.283):
    rr=np.random.RandomState(seed); A=np.linspace(a0,a1,n+(a1-a0<6.2),endpoint=a1-a0<6.2); Rk=[R*rr.uniform(.85,1.1) for _ in A]; pt=lambda k,u: p+S(math.cos(A[k])*Rk[k]*u,0,math.sin(A[k])*Rk[k]*u); G=[tube([p,pt(k,1)],.0065,"strand",5,1,0.) for k in range(len(A))]
    for j in range(1,rings+1):
        u=j/(rings+.4)
        for k in range(len(A) if a1-a0>6.2 else len(A)-1): a,b=pt(k,u),pt((k+1)%len(A),u); G.append(tube([a,(a+b)/2*.93+p*.07,b],.0055,"strand",5,2,0.))
    return gsum(G)
def drape(a,b,L,sag,seed,m="veilg",folds=5,nu=16,nv=33):
    """ragged veil hung between a and b"""
    rr=np.random.RandomState(seed); hem=rr.uniform(.72,1.08,13); hem[1::2]*=rr.uniform(.72,.95,6); a,b=arr(a),arr(b)
    def fn(U,V):
        h=np.interp(V,np.linspace(0,1,13),hem); d=.045*np.sin(V*folds*6.283+seed)*(.3+.7*U)+.03*np.sin(U*5+V*4); z=-sag*4*V*(1-V)-U*L*h
        return tuple(a[i]+(b[i]-a[i])*V*(1)+TOWARD[i]*d+(z if i==2 else 0)-(b[i]-a[i])*(V-.5)*.22*U for i in range(3))
    g=sheet(fn,m,nu,nv,.004,0.); U=np.ones(41); V=np.linspace(0,1,41); q=np.stack(np.broadcast_arrays(*fn(U,V)),-1); return g+tube(q,.0065,"strand",5,1,.5)+tube(np.stack(np.broadcast_arrays(*fn(U*0,V)),-1),.013,"silk",6,1,.7)
def skull(R,horn=False,seed=0,m="boneb"):
    """cartoon skull, face along +X, origin at its middle"""
    g=[ball((R,R*.92,R*.86),m,22,15,.05,seed).x((0,0,R*.12)),ball((R*.52,R*.60,R*.42),m,16,11,.06,seed+1,p=.85).x((R*.44,0,-R*.52))]
    for s in (1,-1): g+=[ball((R*.16,R*(.29 if s>0 else .24),R*(.27 if s>0 else .31)),"sock",14,9,.10,seed+2,ink=0).x((R*.86,s*R*.38,R*.02),(0,0,s*24)),stroke([(R*.92,s*R*.14,-R*.62),(R*.90,s*R*.15,-R*.84)],R*.025,1)]
    g+=[ball((R*.07,R*.07,R*.10),"sock",8,6,0,ink=0).x((R*.97,0,-R*.30)),stroke([(R*.97,0,-R*.62),(R*.95,0,-R*.86)],R*.025,1),stroke([(R*.55,R*.5,R*.62),(R*.62,R*.34,R*.52),(R*.74,R*.40,R*.36)],R*.025)]
    if horn: g+=[tube([(0,s*R*.62,R*.55),(-.05*R,s*R*1.15,R*.95),(-.05*R,s*R*1.35,R*1.6),(.05*R,s*R*1.05,R*2.15)],[R*.21,R*.17,R*.11,R*.02],"boned",9,6,1.,wobble=.10,seed=3) for s in (1,-1)]
    return gsum(g)
def lbone(L,w,m="boneb"): return tube([(0,0,0),(w*.2,0,L*.5),(0,0,L)],[w,w*.72,w],m,9,4,1.)+gsum([ball(w*1.15,m,10,7,.05,ink=.9).x((0,s*w*.75,z)) for s in (1,-1) for z in (0,L)])
def coffin(W,H,D,m="coff",m2="coffd"):
    """upright coffin standing on z=0, lid towards +X"""
    pr=np.interp(np.linspace(0,1,22),[0,.04,.68,.96,1],[.56,.60,1.,.60,.56])*W; g=[slab(list(pr),H,D,m2).x((0,0,0)),slab(list(pr*1.07),H*1.02,D*.22,m).x((D*.56,0,-.01*H)),slab(list(pr*.76),H*.80,D*.10,m).x((D*.72,0,H*.09))]
    f=lambda y,z:(D*.80,y,z); g+=[stroke([f(y*W,H*z0),f(y*W+.004,H*.5),f(y*W,H*z1)],.0055) for y,z0,z1 in ((-.36,.16,.80),(.34,.16,.80),(.02,.12,.40))]
    g+=[ball((.012,.020,.020),"brassd",8,6,0,ink=.7).x((D*.70,s*W*k,H*z)) for s in (1,-1) for k,z in ((.52,.06),(.92,.68),(.55,.955))]; F=lambda y,z:(D*.82,y,z)
    g+=[ball((.02,W*.15,W*.17),"brassd",12,8,0,ink=.8).x(F(0,H*.66))]+[leaf(W*.40,W*.13,"brassd",.1,.2,.012,[.5,1,.9,.6,.1],7,5,ink=.7).x(m=M(F(s*W*.08,H*(.67-.07*j)))@M(rot=(0,0,90*s))@M(rot=(90*s,0,0))@M(rot=(0,0,(24-50*j)*s))) for s in (1,-1) for j in (0,1)]       # a brass moth
    return gsum(g)
# ------------------------------------------------------------------ trees
def t_briar0():
    G=roots(6,.52,.095,"cane",3); a=[S(0,0,-.03),S(-.12,.02,.45),S(.10,0,.95),S(-.02,.03,1.42)]; b=[S(.10,.05,0),S(.13,.02,.42),S(-.10,.05,.92),S(.10,.0,1.40)]; G+=cane(a,.150,1,9,r1=.62,tl=1.4)+cane(b,.085,2,8,r1=.6,tl=2.); t=S(.02,.02,1.38); rr=np.random.RandomState(3)
    for k,(x,h,y,w) in enumerate(((-.95,.62,.15,.062),(.92,.66,.10,.062),(-.55,.98,-.12,.055),(.50,1.02,-.05,.055),(-.05,1.10,.20,.050),(.72,.35,.30,.045),(-.70,.30,.32,.045))):
        p=[t-Z(.10),t+S(x*.22,y*.3,h*.62),t+S(x*.58,y*.8,h*.92),t+S(x*.95,y,h*.62),t+S(x*1.06,y*1.1,h*.10)]; G+=cane(p,w,k+9,11,tl=2.3); q=spline(arr(p),5)
        for j in (9,13,17,19): G.append(rleaf(rr.uniform(.15,.22),k*7+j,"leafo").x(q[min(j,len(q)-1)],(rr.uniform(-20,20),rr.uniform(-10,50),rr.uniform(0,360))))
        e=arr(p[-1]); G+=[tube([e,e-Z(.07)],.009,"cane",6,1,.6),ball((.046,.046,.058),"hip",11,8,.04,k,.9).x(e-Z(.12))]
    return G
def t_briar1():
    G=[]; ring=[S(-.50,0,-.03),S(-.46,.04,.45),S(-.66,0,1.0),S(-.40,-.04,1.62),S(.06,0,1.92),S(.54,.04,1.62),S(.66,.02,1.10),S(.42,0,.60),S(.52,.05,-.03)]; ring2=[S(-.40,.10,-.02),S(-.60,.06,.55),S(-.52,.08,1.15),S(-.22,.04,1.70),S(.30,.08,1.84),S(.64,.06,1.35),S(.50,.08,.78),S(.40,.12,.30),S(.62,.14,-.02)]
    G+=cane(ring,.105,3,17,r1=.75,tl=1.7)+cane(ring2,.058,4,18,r1=.7,tl=2.2); G+=[g.x(tuple(S(-.50))) for g in roots(4,.26,.06,"cane",6,.12)]+[g.x(tuple(S(.55,.06))) for g in roots(4,.26,.06,"cane",7,.12)]
    G+=cane([S(.0,0,1.88),S(-.10,.05,2.12),S(-.34,.06,2.18),S(-.48,.08,2.02)],.05,5,6)+cane([S(.5,0,1.62),S(.74,.05,1.86),S(.92,.05,1.76)],.045,6,5); G.append(web(S(.0,.0,1.16),.56,10,5,4)); rr=np.random.RandomState(8); q=spline(arr(ring2),5)
    G+=[rleaf(rr.uniform(.16,.23),j,"leafo").x(q[j],(rr.uniform(-20,20),rr.uniform(-20,40),rr.uniform(0,360))) for j in range(6,38,3)]+[rose(.13,"flower","mpur2",10,k).x(m=frame_z(p,CDIR+Z(.4))) for k,p in enumerate((S(-.50,.10,1.98),S(.92,.10,1.78),S(.10,.10,1.95)))]; return G
def snag(m,seed):
    rr=np.random.RandomState(seed); G=roots(6,.48,.10,m,seed); TR=[S(0,0,-.02),S(-.08,0,.45),S(.10,0,.95),S(.0,.0,1.42)]; G.append(tube(TR,[.19,.14,.115,.09],m,14,8,1.1,wobble=.13,seed=seed)); E={}
    for n,b,p,w in (("L",1.05,[S(-.30,.05,.22),S(-.62,.05,.52),S(-.88,.0,.60)],.075),("R",1.20,[S(.30,.02,.26),S(.60,.06,.44),S(.92,.02,.70)],.078),("T",1.38,[S(.02,0,.32),S(-.12,0,.62),S(.02,0,.90)],.080),("U",1.30,[S(-.18,-.05,.36),S(-.44,-.05,.72)],.055),("V",1.34,[S(.20,-.05,.40),S(.42,-.05,.80)],.055)):
        o=S(0,0,b); q=[o]+[o+v for v in p]; G.append(tube(q,list(np.linspace(w,w*.5,len(q))),m,9,6,1.,wobble=.12,seed=int(w*999))); d=q[-1]-q[-2]; d/=np.linalg.norm(d); G.append(curl(q[-1]-d*.02,d,np.cross(d,TOWARD)*rr.choice([-1,1]),.085,w*.46,m,2)); E[n]=q
    return G,E
def t_veil0():
    G,E=snag("lbark",4); G+=[drape(E["L"][3]+S(.02,.06,.02),E["L"][1]+S(.05,.10,.05),.95,.10,3),drape(E["R"][1]+S(0,.10,.04),E["R"][3]+S(-.02,.08,.0),1.12,.10,5),drape(E["U"][2]+S(0,.10),E["V"][2]+S(0,.10),.62,.26,8)]; G+=[web(S(-.34,.04,1.62),.26,7,3,2),web(S(.33,.04,1.78),.24,7,3,5)]
    return G+[ball((.03,.060,.085),"hole",12,8,.12,2,.9).x(m=M(rot=(0,0,-45))@M((.130,-.02,.70)))]+[ball((.032,.032,.045),"silkw",9,7,.08,k,.8).x(E[n][-1]+S(0,.08,-.20)) for k,n in enumerate(("L","R"))]+[tube([E[n][-1]+S(0,.08,0),E[n][-1]+S(0,.08,-.18)],.005,"strand",5,1,0.) for n in ("L","R")]
def t_veil1():
    G=roots(6,.46,.09,"lbark",7); G.append(tube([S(0,0,0),S(.07,0,.5),S(-.06,0,1.1),S(.02,0,1.75)],[.16,.115,.10,.07],"lbark",13,8,1.1,wobble=.13,seed=5)); rr=np.random.RandomState(5); hem=rr.uniform(-.16,.12,25); hem[-1]=hem[0]
    for k in range(6): a=k*1.05; d=arr([math.cos(a),math.sin(a),0]); G.append(tube([S(0,0,1.55),S(0,0,1.85)+d*.22,S(0,0,1.80)+d*.46,S(0,0,1.52)+d*.60],[.055,.045,.032,.018],"lbark",8,5,.95,wobble=.12,seed=k))
    def dome(U,V,off=0.,top=1.96,low=.42,R=.74):
        a=V*6.2832; h=np.interp(V,np.linspace(0,1,25),hem); z=top-(top-low)*U-h*U; rad=R*np.interp(U,[0,.10,.22,.40,.7,1.],[.06,.42,.74,.96,1.0,1.08])*(1+.075*np.sin(a*9+U*2)*U+.03*np.sin(a*4+1)); return rad*np.cos(a)+off,rad*np.sin(a),z
    G.append(sheet(dome,"veilg",22,73,.004,0.)); V=np.linspace(0,1,73)[:-1]; G.append(tube(np.stack(dome(np.ones(72),V),-1),.008,"strand",5,1,.6,closed=True)); 
    for b in np.linspace(0,1,13)[:-1]: G.append(tube(np.stack(dome(np.linspace(.03,.97,11),np.full(11,b)),-1),[.012]+[.007]*9+[.004],"silk",5,2,.5))
    G+=[tube([(.36*math.cos(a),.36*math.sin(a),1.90+.02*math.sin(a*5)) for a in np.linspace(0,6.283,17)[:-1]],.030,"caned",7,2,.9,closed=True)]+[rose(.12,"rosek","rosek2",9,k).x(m=frame_z(S(.36*math.cos(a),.30*math.sin(a)+.05,1.92),S(math.cos(a),.8,1.))) for k,a in enumerate((.3,1.1,1.9,2.8))]; return G
def t_bones0():
    G=[]; n=17; pts=[S(-.72*math.cos(t)*(1-.0*t),.0,1.86*math.sin(t)**.80-.03) for t in np.linspace(.0,math.pi,n)]; G.append(tube(pts,.055,"boned",9,4,1.)); C=S(0,0,.55)
    for k,p in enumerate(pts[1:-1]):
        d=p-C; d/=np.linalg.norm(d); t=arr(pts[k+2])-arr(pts[k]); t/=np.linalg.norm(t); w=.088+.035*math.sin(math.pi*k/(n-3)); G+=[ball((w*1.15,w*1.05,w*.66),"boneb",14,9,.07,k,1.).x(m=frame_z(p,t,tuple(d))),tube([p+d*w*.6,p+d*w*1.7+t*.02],[w*.36,.008],"boneb",7,2,.9)]
        if 2<=k<=12 and k!=7: L=.62-.035*abs(k-7); sd=-1 if k<7 else 1; G+=[tube([p+TOWARD*o*.05,p-d*L*.30+TOWARD*o*.26-t*sd*.03,p-d*L*.72+TOWARD*o*.30,p-d*L*1.05+TOWARD*o*.14],[.040,.034,.028,.010],"boneb",8,5,.95,wobble=.08,seed=k) for o in (1,-1)]
    for x in (-.72,.72): G+=[ball((.17,.17,.10),"boned",14,8,.14,3).x(S(x,.0,.02)),lbone(.30,.035).x(tuple(S(x+.10,.18,.05)),(0,86,20+x*50)),pebble(*S(x-.12,.20)[:2],.05,4)]
    return G+[skull(.13,seed=2).x(tuple(S(-.40,.26,.12)),(0,8,-20)),moss(tuple(S(.70,.02,.42)),.07,3,n=7)]
def t_bones1():
    G=[]; rr=np.random.RandomState(6)
    for k in range(9): a=k*.698+.2; G.append(lbone(rr.uniform(.42,.62),.045,("boneb","boned")[k%3==0]).x((.40*math.cos(a),.40*math.sin(a),.05+.03*(k%3)),(0,-72-rr.uniform(0,14),math.degrees(a))))
    f=-45; G+=[ball((.36,.36,.20),"boned",20,10,.12,3).x((0,0,.10)),skull(.30,seed=1).x((0,0,.46),(4,4,f+16)),skull(.25,seed=4).x(tuple(S(.05,0,.90)),(-7,-4,f-20)),skull(.215,seed=7).x(tuple(S(-.05,0,1.27)),(9,3,f+10)),skull(.26,True,seed=9).x(tuple(S(.02,0,1.66)),(-5,2,f))]
    G+=[lbone(.78,.036).x(m=frame_z(S(-.40,.0,1.02),RIGHT+Z(.10))),skull(.15,seed=12).x(tuple(S(.42,.24,.15)),(0,0,f-25)),skull(.12,seed=14).x(tuple(S(-.44,.20,.12)),(10,0,f+30)),moss(tuple(S(-.10,.10,1.12)),.07,3,n=6)]
    return G+[tube([S(-.36,.06,1.06),S(-.40,.08,.86),S(-.37,.09,.70)],[.012,.012,.004],"rope",6,3,.7),tube([S(.36,.06,1.10),S(.40,.08,.92),S(.38,.09,.80)],[.012,.012,.004],"rope",6,3,.7)]
def flute(R,h,seed,m="bstone",broken=False):
    def f(v): a=np.arctan2(v[:,1],v[:,0]); k=1-.10*np.abs(np.cos(a*6))**4*((v[:,2]>.03*h)&(v[:,2]<.985*h)); v[:,0]*=k; v[:,1]*=k; 
    def f2(v):
        a=np.arctan2(v[:,1],v[:,0]); k=1-.11*np.abs(np.cos(a*6))**4; v[:,0]*=k; v[:,1]*=k
        if broken: top=v[:,2]>h*.86; v[:,2]+=top*(.17*np.sin(a*2+seed)+.09*np.sin(a*5+seed)-.05); 
        return v
    return lathe([(0,0),(R*1.0,0),(R*.99,h*.3),(R*.95,h*.6),(R*.92,h*.86),(R*.91,h*.93),(R*.90,h),(R*.5,h-.02),(0,h-.03)],m,72,.012,seed).d(f2)
def t_crypt0():
    G=[box((.78,.78,.14),"bstone2",.03,.012,1).x((0,0,.05)),box((.62,.62,.12),"bstone",.03,.012,2).x((0,0,.17)),lathe([(0,0),(.32,0),(.34,.04),(.32,.09),(.27,.11),(0,.12)],"bstone",28,.02).x((0,0,.22)),flute(.25,1.36,3,broken=True).x((0,0,.32),(3,-3,0))]
    G+=[flute(.23,.46,5).x(m=M(tuple(S(.52,.24,.21)),(0,0,20))@M(rot=(0,90,0))),box((.30,.26,.20),"bstone",.03,.02,5).x(tuple(S(-.54,.18,.09)),(12,8,20)),pebble(*S(-.30,.44)[:2],.06,3,"bstone2"),pebble(*S(.20,.50)[:2],.045,5,"bstone")]
    cr=[S(-.05,.27,1.28),S(.03,.27,1.10),S(-.06,.27,.94),S(.02,.27,.76),S(-.03,.27,.62)]; G.append(tube(cr,[.006,.014,.012,.012,.004],"hole",6,2,0.)); iv=[S(-.20,.24,.10),S(-.24,.20,.45),S(-.06,.30,.72),S(.16,.26,1.0),S(.24,.10,1.28),S(.12,.12,1.66)]; q=spline(arr(iv),4); G.append(tube(iv,[.024,.022,.020,.017,.014,.008],"vine",7,5,.9)); G+=[leaf(.14,.058,"vlf",.2,.4,.010,[.5,1,.85,.9,.5,.05],8,5,.15,k,ink=.7).x(q[k]+TOWARD*.02,(0,-40+20*(k%3),(-1)**k*70)) for k in range(2,len(q),2)]
    return G+[moss(tuple(S(.12,.10,1.60)),.13,3,n=11),moss(tuple(S(.30,.28,.24)),.10,4,n=8),moss(tuple(S(-.36,.32,.13)),.11,5,n=9),lathe([(0,0),(.66,0),(.70,.008),(0,.012)],"water",30,.10,3,ink=.7,ell=(1.,.8)).x(tuple(S(.08,.16,-.008)))]
def t_crypt1():
    G=[lathe([(0,0),(.70,0),(.74,.010),(0,.014)],"water",34,.12,4,ink=.8).x((0,0,-.01))]; f=M(tuple(S(.0,-.06,-.22)),(0,0,0))@M(rot=(0,0,-45))@M(rot=(9,-13,0)); body=coffin(.36,1.62,.30); G.append(body.x(m=f))
    op=slab(list(np.interp(np.linspace(0,1,22),[0,.04,.68,.96,1],[.56,.60,1.,.60,.56])*.385),1.62,.06,"coff"); lid_=op+gsum([box((.02,.50,.05),"coffd",.008).x((.045,0,z)) for z in (.45,1.12)])
    G.append(lid_.x(m=M(tuple(S(.46,.10,-.16)),(0,0,0))@M(rot=(0,0,-45))@M(rot=(-26,-20,0))))
    G=[g for g in G]; G+=[box((.42,.34,.20),"bstone",.03,.02,3).x(tuple(S(-.50,.20,.05)),(8,10,15)),box((.34,.30,.16),"bstone2",.03,.02,5).x(tuple(S(-.18,.44,.02)),(-6,4,50)),box((.36,.28,.18),"bstone",.03,.02,7).x(tuple(S(.56,.30,.03)),(5,-8,70))]
    G+=[moss(tuple(S(-.46,.22,.18)),.11,3,n=9),moss(tuple(S(.16,-.02,1.34)),.09,5,n=8)]+[tube([S(x,.42+.1*math.sin(x*9),-.01),S(x+.02,.44,h*.6),S(x+.05*(1 if x>0 else -1),.45,h)],[.012,.010,.003],"algae",6,3,.8) for x,h in ((-.62,.34),(-.56,.46),(.30,.30),(.36,.42),(.70,.36))]
    return G+[tube([S(x-r,.50,.004),S(x,.56,.004),S(x+r,.50,.004)],.006,"strand",5,4,0.) for x,r in ((.05,.14),(-.30,.08))]
def t_rose0():
    st=[S(0,0,-.03),S(-.12,.02,.45),S(.10,0,.95),S(.02,.02,1.42),S(.10,.06,1.66)]; G=cane(st,.105,4,12,"rosest",1.6,.72)+roots(6,.40,.075,"rosest",4,.14); H=frame_z(S(.10,.08,1.66),CDIR*.75+Z(.75)+RIGHT*.12,(1,0,0)); G.append(rose(.66,n=21,seed=3).x(m=H))
    G+=[leaf(.40,.085,"roselv",.55,.35,.014,[.7,1,.8,.5,.05],9,5,seed=k).x(m=H@M(rot=(0,-4,k*72+20))) for k in range(5)]
    for p,ro,L in ((S(-.10,.04,.55),(0,16,170),.50),(S(.08,.04,.95),(0,10,-20),.52),(S(-.06,.02,.30),(0,-2,-75),.40),(S(.04,.02,1.22),(0,20,190),.34)): G.append(rleaf(L,int(L*99)).x(p,ro))
    return G+[leaf(.20,.095,"rosek2",.35,.5,.012,[.45,.9,1,.9,.5,.1],8,6,.05,k).x(tuple(S(x,y,.02)),(4,-6,k*90)) for k,(x,y) in enumerate(((.42,.22),(-.40,.26),(.10,.46)))]
def t_rose1():
    G=roots(5,.34,.065,"rosest",9,.12); L=(([S(-.02,0,0),S(-.22,.02,.42),S(-.20,0,.85),S(-.42,.05,1.22)],.075,S(-.35,.5,1.),.47,1.),([S(.03,0,0),S(.24,.02,.38),S(.20,.02,.78),S(.46,.10,1.02),S(.62,.16,.86)],.062,S(.55,.75,-.10),.36,1.),([S(0,0,.05),S(.05,-.05,.70),S(.10,-.05,1.30),S(.05,-.02,1.72)],.055,S(.05,.25,1.),.27,.25))
    for k,(p,w,d,s,o) in enumerate(L):
        G+=cane(p,w,k+20,10,"rosest",2.,.68); H=frame_z(p[-1],d,(1,0,0)); G.append(rose(s,n=17,seed=k+5,open_=o).x(m=H)); G+=[leaf(s*.70,s*.16,"roselv",.5,.35,.012,[.7,1,.8,.5,.05],8,5,seed=j).x(m=H@M(rot=(0,-8,j*72))) for j in range(5)]
    for p,ro,l in ((S(-.20,.04,.55),(0,14,175),.42),(S(.22,.04,.55),(0,14,-10),.42),(S(.05,.0,.95),(0,10,150),.32),(S(-.05,.05,.25),(0,0,-70),.36)): G.append(rleaf(l,int(l*99)).x(p,ro))
    return G+[leaf(.18,.085,"rosek2",.35,.5,.012,[.45,.9,1,.9,.5,.1],8,6,.05,k).x(tuple(S(x,y,.02)),(4,-6,k*80)) for k,(x,y) in enumerate(((.60,.40),(.42,.48),(-.38,.34)))]
# ------------------------------------------------------------------ props
def cocoon():
    e=lambda c: np.stack([c[:,0]*(1-.16*c[:,2]),c[:,1]*(1-.16*c[:,2]),c[:,2]],-1); R=(.36,.34,.42); G=[ball(R,"silkw",34,24,.045,3,1.1,fn=e).x((0,0,.43))]; on=lambda a,b,l=.0:(lambda q: arr([q[0]*(R[0]+l),q[1]*(R[1]+l),.43+q[2]*(R[2]+l)]))(e(arr([[math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]]))[0]); rr=np.random.RandomState(2)
    for k in range(9): b0=-.75+k*.14; t=rr.uniform(.18,.55)*(-1)**k; ph=rr.uniform(0,6.28); G.append(tube([on(a,b0+t*math.sin(a+ph),.006) for a in np.linspace(0,6.283,25)[:-1]],rr.uniform(.010,.019),("silk","silkw")[k%2],6,1,.75,closed=True))
    c=-math.pi/4; G+=[lathe([(0,0),(.13,0),(.085,.07),(.050,.12),(.062,.16),(.04,.19),(0,.20)],"silkw",14,.12,3).x((0,0,.80)),tube([(.062*math.cos(a),.062*math.sin(a),.915) for a in np.linspace(0,6.283,13)[:-1]],.016,"silk",6,1,.8,closed=True)]+[tube([(0,0,.97),(.07*math.cos(a),.07*math.sin(a),1.06),(.13*math.cos(a),.13*math.sin(a),1.05)],[.020,.012,.003],"silkw",6,3,.8) for a in (.4,1.9,3.3,4.9)]
    for a,b,s in ((-.42,.30,.050),(.36,.12,.062),(.05,-.28,.044),(-.60,-.22,.036),(.62,.50,.034),(.05,.62,.036),(2.4,.2,.05),(3.4,-.1,.045)): p=on(c+a,b,-.010); n=p-arr([0,0,.43]); G.append(ball((s,s*1.15,.022),"inglow",12,8,.12,int(s*999),.75).x(m=frame_z(p,n)))
    sm_=[on(c+a,-.02+.18*math.sin(a*2.2)+.34*a,.020) for a in np.linspace(-.85,.85,11)]; G+=[stroke(sm_,.009)]+[stroke([p+n*.004-u,p+n*.004+u],.0075,1) for p,n,u in ((sm_[i],(sm_[i]-arr([0,0,.43]))/np.linalg.norm(sm_[i]-arr([0,0,.43])),Z(.036)+RIGHT*(.012*(-1)**i)) for i in range(1,10))]
    for k in range(7): a=k*.9+.2; d=arr([math.cos(a),math.sin(a),0]); G.append(tube([d*.20+Z(.12+.05*(k%2)),d*.36+Z(.10),d*.47+Z(-.01)],[.018,.013,.006],"silk",6,3,.8))
    return G+cane([S(-.42,.05,0),S(-.30,.24,.12),S(.02,.36,.12),S(.32,.22,.14),S(.46,.04,.02)],.030,5,9,"caned")+cane([S(-.46,-.10,0),S(-.36,.12,.22),S(-.40,.10,.42)],.024,6,5,"caned")+cane([S(.44,-.05,0),S(.38,.14,.26),S(.44,.10,.46)],.024,7,5,"caned")
def gourd():
    def rib(v): a=np.arctan2(v[:,1],v[:,0]); k=1-.12*np.abs(np.cos(a*4))**5; v[:,0]*=k; v[:,1]*=k; return v
    b=ball((.215,.215,.170),"gour",48,18,.03,2).d(rib).x((0,0,.165)); G=[b,ball((.125,.125,.105),"gour",48,12,.03,3).d(rib).x(tuple(S(.02,0,.325)),(0,0,20))]
    fz=[S(.02,0,.40),S(.05,.01,.48),S(.0,.02,.54),S(.08,.03,.60)]; G+=[lathe([(0,0),(.055,0),(.035,.03),(.022,.05),(0,.05)],"gourst",10,.10).x(tuple(S(.02,0,.405))),tube(fz,[.020,.015,.014,.013],"fuse",8,5,.9),ball((.036,.036,.040),"spark",10,8,.10,1,.7).x(fz[-1]+Z(.01))]+[tube([fz[-1],fz[-1]+S(.075*math.cos(a),.02,.012+.075*math.sin(a))],[.011,.0015],"spark",5,1,.4) for a in (.2,1.2,2.2,3.0)]
    return G+[leaf(.13,.05,"leafo",-.3,.4,.010,[.4,1,.85,.9,.5,.05],8,5,.15,3).x(tuple(S(.03,.03,.41)),(0,18,-10)),stroke([S(-.10,.20,.23),S(-.06,.215,.16),S(-.10,.205,.10)],.005)]
T2={"tree_briar0":(t_briar0,.45),"tree_briar1":(t_briar1,.55),"tree_veil0":(t_veil0,.45),"tree_veil1":(t_veil1,.55),"tree_bones0":(t_bones0,.62),"tree_bones1":(t_bones1,.48),"tree_crypt0":(t_crypt0,.50),"tree_crypt1":(t_crypt1,.55),"tree_rose0":(t_rose0,.40),"tree_rose1":(t_rose1,.42)}
if __name__=="__main__":
    a=args(); setup(16)
    if not a or "grounds" in a or any(x.startswith("ground_") for x in a): grounds2()
    want=[x for x in (a or list(T2)+["props"]) if x in T2 or x=="props"] if "trees" not in a else list(T2)
    if want:
        bank_w2(); out=[]
        for n in want:
            if n=="props":
                out+=[render_prop("cocoon",[(gsum(cocoon()),np.eye(4))],300,300,230,.42),render_prop("relic_gourd",[(gsum(gourd()),np.eye(4))],220,220,150,.17)]
                b=render_prop("gourd",[(gsum(gourd()),np.eye(4))],220,220,150); J=json.load(open(os.path.join(ART,"sprites.json")))["props"]["gourd"]; J["anchor"][1]-=26; manifest("props","gourd",J); out.append(b)      # thrown: anchor in the middle of the fruit
            else: out.append(render_prop(n,[(gsum(T2[n][0]()),np.eye(4))],460,480,410,T2[n][1]))
        contact(out,os.path.join(TMP,"world2_%s.png"%(want[0] if len(want)<10 else "trees")),5,(330,410))
