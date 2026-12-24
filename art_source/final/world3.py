"""The Spore Barracks: five grounds, ten trees and the props."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
def bank_w3():
    bank_w2()
    mat("wd","#a87c50","#73503c",var=.6,ns=7,stripe=(9,.16,"#5f4234"),hatch=.35); mat("wdd","#7f5b45","#553c34",var=.6,ns=7,stripe=(9,.16,"#46302b"),hatch=.35); mat("twg","#8a6a4c","#5d4639",var=.6,ns=9,stripe=(8,.2,"#4c392f"))
    mat("irn","#7d7a88","#555262",var=.55,gloss=.3,ns=4,spots=("#a5603f",7,.60)); mat("irnd","#565363","#3a3745",var=.5,gloss=.25,ns=4,spots=("#94583f",7,.62)); mat("brs","#d6a94e","#946b34",var=.5,gloss=.5,ns=4,spots=("#6f9c84",8,.63)); mat("brsd","#6a4a30","#3f2c26",var=.4,hatch=.2)
    mat("coat","#bd4f45","#7f3040",var=.5,ns=4,hatch=.35,spots=("#8c9458",6,.655)); mat("coatd","#8e3a40","#5e2838",var=.5,ns=4); mat("navy","#50607f","#333d59",var=.5,ns=4,hatch=.35,spots=("#7f9268",6,.665)); mat("belt","#ecdfbd","#bfab88",var=.45,ns=5,hatch=.25,spots=("#9aa06a",9,.66)); mat("strawm","#d9b765","#a5803f",var=.5); mat("plume","#e8dcc0","#bba890",var=.5,ns=8)
    mat("sack","#c9aa78","#93744f",var=.6,ns=5,hatch=.4,rings=(26,.12,"#8f7350")); mat("quilt","#6f9a94","#486b70",var=.55,ns=4,stripe=(7,.22,"#cdbf9a"),rings=(6,.20,"#a85a58")); mat("matt","#e2d8bb","#b3a688",var=.55,ns=4,stripe=(14,.18,"#8f9a94"),spots=("#a8763f",4,.62)); mat("pillow","#efe7d2","#c3b8a4",var=.4,ns=4)
    mat("pshell","#d9853f","#a3562c",var=.6,ns=4,tn=.10,spots=("#7a8a4c",5,.66)); mat("pshelld","#a3724a","#74503c",var=.6,ns=4,tn=.06,hatch=.35,spots=("#6d7650",4,.58)); mat("band","#5d5866","#3e3a48",var=.5,gloss=.35,spots=("#a5603f",8,.60)); mat("lampg","#ffd77e","#f3a645",emit=.75,hatch=0,edge=.15,tn=0,var=.4,ns=3); mat("iris","#c9572f","#8f2f2a",emit=.35,hatch=0,edge=.2); flat("pupil","#1a1115"); mat("wcap","#6d4a68","#46304c",var=.6,ns=3.5,hatch=.4); mat("wspot","#e3d2b0","#b59f88",var=.4); mat("wstem","#e2d4b0","#b3a07f",var=.55,ns=4.5,hatch=.3)
    mat("bandg","#ebe2ca","#bfb196",var=.5,rings=(16,.16,"#a3937a"),spots=("#a5533f",5,.68)); mat("drip3","#a9cf7e","#75a04f",emit=.3,hatch=0,gloss=.6); mat("glass3","#cfdccb","#a3b8ac",hatch=.08,gloss=.7); mat("rubber","#a8604a","#74403a"); mat("shr","#7fa07a","#547358",var=.6,spots=("#8a6538",6,.62)); mat("paint","#e9ddc0","#c2b393",hatch=.2); mat("paintr","#b5483e","#843440",hatch=.25)
F3=M(rot=(0,0,-45)); P=lambda r,t,z:(t,r,z)           # r = right on screen, t = towards the viewer, z = up
def T(G,loc=(0,0,0),rot=(0,0,0)): return gsum(G).x(loc,rot)
# ------------------------------------------------------------------ grounds
def boots(col,seed,al):
    r=np.random.RandomState(seed); cc=hx("#4f3a24")
    def sole(x,y,a,A):
        ca,sa=math.cos(a),math.sin(a)
        def fn(dx,dy): u=dx*ca+dy*sa; v=-dx*sa+dy*ca; d=np.minimum(np.hypot((u-6)/10.5,v/(5.2+.12*u))-1,np.maximum(np.abs(u+11)/4.6,np.abs(v)/4.4)-1); m=(1-sm(d,-.18,.10)); return m*A*(.75+.25*(np.sin(u*1.7)>0)),cc*np.ones(dx.shape+(1,))
        stamp(col,x+1.5,y+2,26,lambda dx,dy:(fn(dx,dy)[0]*.0,cc*np.ones(dx.shape+(1,)))); stamp(col,x,y,26,fn)
    for f in range(7):
        x,y=r.uniform(0,Q,2); a=r.choice([.785,-.785,2.36,-2.36])+r.uniform(-.15,.15)
        for q in range(3):      # men side by side, in step
            for k in range(r.randint(5,9)): sg=1 if k%2 else -1; ox=k*36; oy=q*46+sg*8+r.uniform(-3,3); sole(x+ox*math.cos(a)-oy*math.sin(a),y+ox*math.sin(a)+oy*math.cos(a),a+sg*.10+r.uniform(-.06,.06),r.uniform(*al))
def grounds3():
    want=[a for a in args() if a.startswith("ground_")]; go=lambda n: not want or n in want; yy,xx=np.mgrid[0:Q,0:Q].astype(float)
    if go("ground_parade"):
        c=wash(("#a98d49","#8a703a","#bfa35c","#4a3a22"),210,clod=.45,n=40); w=sm(F(5,211,3),.45,.62); c=c*(1-.10*w)[...,None]; boots(c,212,(.22,.42)); n=F(26,213,3); br=sm(F(9,214,3),.42,.55)
        for off,wd in ((0.,5.),(.0375,3.)):
            d=np.abs(((xx-yy+14*np.sin(2*math.pi*(xx+yy)/Q*2))/Q-off+.5)%1-.5)*Q; m=(1-sm(d,wd*.5,wd))*br*sm(n,.36,.52); c=c+(hx("#efe6cc")-c)*(m*.62)[...,None]
        def ringc(dx,dy): d=np.abs(np.hypot(dx,dy)-88); return (1-sm(d,1.6,3.6))*sm(np.sin(np.arctan2(dy,dx)*3+1)+np.sin(np.arctan2(dy,dx)*11),-.9,.1)*.55,hx("#efe6cc")*np.ones(dx.shape+(1,))
        stamp(c,250,640,96,ringc); ticks(c,420,215,"#3a2c1a",(.25,.5)); scratches(c,60,216,"#3a2c1a",(.2,.4)); dots(c,160,217,("#c9b27a","#7a6238"),(1.8,4.),(.6,.9)); texture("ground_parade",squash(relief(c,F(20,218,3),3.2)))
    if go("ground_powder"):
        c=wash(("#625a72","#4d4660","#726a82","#231e2e"),220,clod=.35,n=30); e,i=vor(9,221,.05); c=c*(.95+.10*i)[...,None]; c=c*(1-.32*(1-sm(e,.010,.045)))[...,None]; h=F(4,222,3); s=sm(h,.56,.68); gr=F(150,223,1); c=c+(hx("#2f2838")-c)*(s*(.52+.34*sm(gr,.45,.6)))[...,None]; rim=(1-sm(np.abs(h-.565),.004,.02)); c=c+(hx("#b9a06a")-c)*(rim*.28*sm(gr,.4,.6))[...,None]
        P_,r=spread(16,224)
        for x,y in P_:           # trails of spilled powder
            a=r.uniform(0,6.28); ph=r.uniform(0,6)
            for k in range(r.randint(60,150)): a+=.03*math.sin(ph+k*.05); x+=2.2*math.cos(a); y+=2.2*math.sin(a); q=r.uniform(.8,2.4); jx,jy=r.normal(0,2.6,2); stamp(c,x+jx,y+jy,4,lambda dx,dy:((1-sm(np.hypot(dx,dy)-q,-.5,.6))*.8,hx("#251f2c")*np.ones(dx.shape+(1,))))
        ticks(c,360,225,"#1c1724",(.3,.6)); scratches(c,80,226,"#1c1724",(.25,.5)); dots(c,240,227,("#c98a4a","#d9bf7a"),(1.,2.2),(.5,.9)); texture("ground_powder",squash(relief(c,F(20,228,3)+s*.06,3.2)))
    if go("ground_bunks"):
        wv=F(6,230,2); K=11; q=((xx-yy)/Q+(wv-.5)*.022)*K; b=np.floor(q)%K; fr=q-np.floor(q); u=((xx+yy)/Q)%2.; r=np.random.RandomState(231); sh=r.rand(K); jo=r.rand(K); bi=b.astype(int)
        c=wash(("#a8673f","#8a5136","#b97a4c","#4a2a22"),232,clod=.2,n=26); seg=((u*2+jo[bi])%1.); sid=np.floor(u*2+jo[bi]).astype(int)%2; tone_=.90+.20*((sh[bi]*7+sid*.37)%1); c=c*tone_[...,None]
        g=np.fft.irfft2(np.fft.rfft2(np.random.RandomState(233).rand(Q,Q)-.5)*np.exp(-((np.abs(np.fft.fftfreq(Q)[:,None]*Q+np.fft.rfftfreq(Q)[None]*Q)/6.)**2+(np.abs(np.fft.fftfreq(Q)[:,None]*Q-np.fft.rfftfreq(Q)[None]*Q)/150.)**2)),s=(Q,Q)); g=(g-g.mean())/g.std(); c=c*(1+.055*np.clip(g,-2,2))[...,None]
        ed=np.minimum(fr,1-fr); c=c*(1-.62*(1-sm(ed,.018,.060)))[...,None]; je=np.minimum(seg,1-seg)*Q*.35; c=c*(1-.55*(1-sm(je,1.5,5.)))[...,None]
        P_,r=spread(520,234); k=sm(F(5,235,3),.44,.60)
        for x,y in P_:
            if k[int(y)%Q,int(x)%Q]<r.rand()*.9: continue
            a=r.uniform(0,3.14); L=r.uniform(9,24); cc=hx(("#dcbc6c","#c49c50","#e8cf8c")[r.randint(3)]); bn=r.uniform(-.01,.01); ca,sa=math.cos(a),math.sin(a)
            for o,kk,A in ((2.,.35,.45),(0.,1.,.92)): stamp(c,x+o*.6,y+o,int(L)+3,lambda dx,dy:((1-sm(np.abs(-dx*sa+dy*ca-bn*(dx*ca+dy*sa)**2),.7,1.9))*(np.abs(dx*ca+dy*sa)<L)*A,cc*kk*np.ones(dx.shape+(1,))))
        ticks(c,220,236,"#3a201a",(.3,.5)); texture("ground_bunks",squash(relief(c,F(20,237,3)*.6+sm(ed,.0,.10)*.04,3.2)))
    if go("ground_trench"):
        c=wash(("#66492f","#4d3726","#785a3c","#1f1611"),240,clod=.65,n=42); w=sm(F(5,241,3),.53,.63); c=c+(hx("#33261f")-c)*(w*.62)[...,None]; n2=F(14,242,2); gl=sm(n2,.60,.68)*w; c=c+(hx("#a59a86")-c)*(gl*.24)[...,None]; P_,r=spread(16,243)
        for x,y in P_:          # broken lengths of duckboard, half sunk
            a=r.choice([.785,-.785])+r.uniform(-.14,.14); m=r.randint(4,8); ca,sa=math.cos(a),math.sin(a); miss=r.randint(m)
            for s_ in (-1,1):    # bearers
                for k in range(int(m*22/4)): u=k*4-10; X=x+u*ca-s_*22*sa; Y=y+u*sa+s_*22*ca; stamp(c,X,Y,5,lambda dx,dy:((1-sm(np.hypot(dx,dy)-3.2,-.8,.8))*.8,hx("#3a291f")*np.ones(dx.shape+(1,))))
            for k in range(m):
                if k==miss: continue
                X=x+k*22*ca; Y=y+k*22*sa; aa=a+1.571+r.uniform(-.13,.13); L=r.uniform(27,35); cb,sb=math.cos(aa),math.sin(aa); cc=hx(("#a58457","#8f6f49","#b4966a")[r.randint(3)]); A=r.uniform(.72,.95)
                for o,kk,AA in ((4.,.28,.6),(0.,1.,A)):
                    def fn(dx,dy): u=dx*cb+dy*sb; v=-dx*sb+dy*cb; d=np.maximum(np.abs(u)-L,np.abs(v)-6.); mm=1-sm(d,-.8,.6); return mm*AA,cc*kk*(1-.5*sm(d,-2.2,-.4)*mm+.08*np.sin(v*2.1+u*.05))[...,None]
                    stamp(c,X+o*.4,Y+o,42,fn)
        ticks(c,420,244,"#17100c",(.3,.6)); dots(c,220,245,("#8a7250","#4a382a"),(2.,4.6),(.6,.9)); texture("ground_trench",squash(relief(c,F(22,246,3)*(1-w*.6),4.2)))
    if go("ground_ward"):
        e,i=vor(17,251,.012); c=wash(("#a9bcab","#93a897","#bccbb8","#46574e"),250,clod=.12,n=24); c=c*(.93+.13*i)[...,None]; st=sm(F(4,252,3),.56,.72); st2=sm(F(7,253,3),.60,.70); c=c+(hx("#a58a5c")-c)*(st*.42)[...,None]; c=c+(hx("#8a5a4a")-c)*(st2*.30)[...,None]; ln=1-sm(e,.012,.040); c=c+(hx("#5f7268")-c)*(ln*.62)[...,None]
        lost=(i>.955)*sm(e,.03,.05); c=c+(hx("#6b6a58")-c)*(lost*.75)[...,None]; P_,r=spread(9,254)
        for x,y in P_: R=r.uniform(20,40); stamp(c,x,y,int(R)+6,lambda dx,dy:((1-sm(np.abs(np.hypot(dx,dy)-R*(1+.05*np.sin(np.arctan2(dy,dx)*5))),1.,5.))*.34,hx("#84553f")*np.ones(dx.shape+(1,))))
        dots(c,120,255,("#8f5a48","#7a6a48"),(1.5,4.),(.35,.7)); scratches(c,70,256,"#3c4a42",(.25,.5)); ticks(c,260,257,"#3c4a42",(.25,.45)); texture("ground_ward",squash(relief(c,F(18,258,3)*.4+sm(e,.015,.07)*.04,3.2)))
# ------------------------------------------------------------------ shared things
def shako(s=1.,plume=True):
    """tall mouldy drill hat, base on z=0, front +X"""
    g=[lathe([(0,.0),(.118,-.005),(.122,.02),(.112,.06),(.122,.17),(.140,.235),(.143,.255),(.128,.262),(0,.256)],"navy",26,.03,3,2),lathe([(.120,.0),(.127,.008),(.124,.040),(.117,.044)],"belt",26,.02,1),lathe([(.137,.222),(.147,.236),(.148,.258),(.138,.262)],"belt",26,.02,2),
       sheet(lambda U,V:((.108+.085*U*np.cos(lerp(-1.1,1.1,V)*.9))*np.cos(lerp(-1.1,1.1,V)),(.108+.050*U)*np.sin(lerp(-1.1,1.1,V)),.012-.030*U),"irnd",6,15,.014,.9)]
    g+=[ball((.016,.048,.052),"brs",12,9,.04,2,.8).x((.122,0,.125),(0,8,0)),ball((.012,.030,.019),"coat",10,7,0,ink=.6).x((.137,0,.136)),ball((.010,.012,.018),"belt",8,6,0,ink=.4).x((.138,0,.112))]        # brass plate with a tiny toadstool
    if plume: g+=[lathe([(0,0),(.022,.0),(.045,.03),(.042,.075),(.018,.105),(0,.108)],"plume",12,.10,4).x((.118,0,.245),(0,10,0))]
    return gsum(g).x(sc=(s,s,s))
def barrel(r=.22,h=.54,seed=0,lid="wdd"):
    g=[lathe([(0,0),(r*.86,0),(r*.88,.02),(r,h*.5),(r*.88,h-.02),(r*.84,h),(r*.80,h-.025),(0,h-.03)],"wd",30,.012,seed,2)]
    return gsum(g+[lathe([(r*k+.002,z-.026),(r*k+.016,z-.022),(r*k+.016,z+.022),(r*k+.002,z+.026)],"band",30,.01,seed) for z,k in ((h*.14,.915),(h*.86,.915),(h*.36,.985),(h*.64,.985))])
def pumpkin(R,seed=0,fuse=True,bandm="band",skin="pshell"):
    """pumpkin shell, middle at the origin"""
    def rib(v): a=np.arctan2(v[:,1],v[:,0]); k=1-.13*np.abs(np.cos(a*4.5+seed))**5; v[:,0]*=k; v[:,1]*=k; q=np.hypot(v[:,0],v[:,1])/R; v[:,2]-=np.sign(v[:,2])*.16*R*np.exp(-(q/.35)**2); return v
    g=[ball((R,R,R*.84),skin,54,18,.03,seed+1).d(rib),lathe([(R*.955,-R*.13),(R*1.05,-R*.11),(R*1.05,R*.11),(R*.955,R*.13)],bandm,34,.012,seed)]+[ball(R*.055,"brs",8,6,0,ink=.7).x((R*1.055*math.cos(a),R*1.055*math.sin(a),0)) for a in np.linspace(0,6.283,9)[:-1]]
    if fuse: g+=[lathe([(0,0),(R*.24,0),(R*.20,R*.08),(R*.13,R*.16),(0,R*.17)],"gourst",12,.12).x((0,0,R*.64)),tube([(0,0,R*.78),(R*.06,R*.05,R*1.04),(-R*.04,R*.16,R*1.24),(R*.10,R*.26,R*1.36)],[R*.075,R*.065,R*.06,R*.055],"fuse",8,5,.9)]
    return gsum(g)
def rifle(L=1.2):
    """twig rifle along +Z, butt at the origin, flat side to +X"""
    st=slab([.055,.060,.055,.040,.030,.028,.026,.024],L*.42,.05,"wd"); g=[st.d(lambda v:np.stack([v[:,0],v[:,1]+.06*np.clip(1-v[:,2]/(L*.22),0,1),v[:,2]],-1)),tube([(0,0,L*.30),(.006,.012,L*.55),(-.006,-.008,L*.78),(0,0,L*.95)],[.026,.022,.019,.017],"twg",8,4,.95,wobble=.14),tube([(0,.016,L*.90),(0,.022,L*1.02),(0,.010,L*1.20)],[.014,.013,.002],"wth3" if False else "thorn",6,2,.9),ball((.018,.03,.04),"irn",8,6,0,ink=.8).x((.02,-.03,L*.36))]
    g+=[tube([(0,0,L*k),(0,s*.045,L*k+.06)],[.012,.004],"twg",6,1,.7) for k,s in ((.62,1),(.74,-1))]+[leaf(.10,.04,"vlf",.2,.4,.010,nu=8,nv=5,ink=.7).x((0,.045,L*.62+.06),(0,-40,60)),tube([(0,-.02,L*.72),(.03,-.075,L*.52),(.02,-.05,L*.30)],.009,"belt",6,4,.7,flat=1.6)]
    return gsum(g)
def sandbag(L=.17,seed=0):
    """plump square-ended bag with a tied ear"""
    f=lambda c:np.stack([np.sign(c[:,0])*np.abs(c[:,0])**.65,np.sign(c[:,1])*np.abs(c[:,1])**.50,np.sign(c[:,2])*np.abs(c[:,2])**.62*(1-.16*np.abs(c[:,1])**3)],-1); s=-1 if seed%2 else 1
    return ball((L*.72,L*.86,L*.50),"sack",24,16,.025,seed,1.15,fn=f)+gsum([stroke([(L*.70,y,L*.30),(L*.74,y+.012,.0),(L*.70,y,-L*.28)],.0055,3) for y in (-L*.45,L*.40)]+[stroke([(L*.42,s*L*.70,L*.44),(L*.60,s*L*.76,L*.30),(L*.70,s*L*.72,.0),(L*.66,s*L*.74,-L*.26)],.008,3,"rope" if False else "inkline")])
# ------------------------------------------------------------------ trees, built facing the viewer (+X) and turned by F3
def parade0():
    G=[]
    for y in (-.60,.60): G+=[tube([(0,y,-.03),(.02,y*1.02,.40),(-.02,y*.98,.86),(0,y,1.10)],[.060,.052,.050,.040],"twg",10,5,1.1,wobble=.16,seed=3),tube([(.02,y,.52),(.18,y*1.05,.22),(.32,y*1.08,-.02)],[.034,.030,.028],"twg",8,4,1.,wobble=.12,seed=4),tube([(-.02,y,.52),(-.18,y*1.03,.22),(-.30,y*1.05,-.02)],[.034,.030,.028],"twg",8,4,1.,wobble=.12,seed=5),tube([(0,y,1.02),(0,y*1.22,1.17),(0,y*1.28,1.30)],[.032,.024,.008],"twg",7,3,.9)]
    G+=[tube([(.04,-.74,.80),(.05,-.2,.775),(.045,.3,.80),(.04,.76,.785)],[.042,.040,.040,.036],"twg",10,6,1.,wobble=.14,seed=7),tube([(.02,-.70,.20),(.03,0,.18),(.02,.70,.20)],.034,"twg",9,5,1.,wobble=.14,seed=8)]
    for k,(y,l,rz_) in enumerate(((-.44,1.26,3),(-.22,1.32,-3),(.01,1.24,2),(.23,1.34,-4),(.46,1.22,6))): G.append(rifle(l).x((.20,y,.0),(-rz_,-9,0)))
    G+=[shako(.95).x((.0,-.61,1.08),(8,-6,30)),toadstool(.17,.09,.026,"red","wart",3,.8,4,skirt=False).x((.26,.72,0)),toadstool(.11,.06,.02,"red","wart",4,.8,3,skirt=False).x((.34,.60,0)),moss((.05,-.62,.05),.10,3,n=9)]
    for y,z in ((-.60,.80),(.60,.785)): G.append(tube([(.06*math.cos(a)+.02,y+.065*math.sin(a),z+.02*math.sin(a*2)) for a in np.linspace(0,6.283,9)[:-1]],.016,"rope",7,2,.8,closed=True))
    return G
def parade1():
    G=roots(5,.34,.07,"wdd",5,.12)+[tube([(0,0,-.03),(.0,.06,.45),(.02,-.06,.95),(-.01,.04,1.42),(0,.0,1.72)],[.085,.070,.064,.058,.050],"wd",10,8,1.1,wobble=.12,seed=5)]
    def board(L,H,m="wd"):       # arrow board pointing to +Y
        o=[(-L*.45,0),(L*.55,0),(L*.72,H*.5),(L*.55,H),(-L*.45,H),(-L*.38,H*.5)]; e=np.linspace(0,1,2); g=sheet(lambda U,V:(0*U,np.interp(U,[0,.5,1],[0,0,0])+(-L*.45+.05*L*np.sin(U*9))*(1-V)+(L*np.interp(U,[0,.5,1],[.55,.74,.55]))*V,U*H),m,9,17,.05); return g+gsum([stroke([(.030,-L*.30+j*L*.13,H*.5+.03*math.sin(j*2.3)),(.030,-L*.24+j*L*.13,H*.5-.03*math.cos(j*1.7))],.0065,1) for j in range(5)]+[stroke([(.030,-L*.3,H*.24),(.030,L*.4,H*.27)],.005,2)]+[ball(.014,"irnd",7,5,0,ink=.6).x((.03,0,H*q)) for q in (.25,.75)])
    for z,rz_,rx,L,mm in ((1.34,14,-7,.62,"wd"),(1.06,168,6,.66,"wdd"),(.80,-22,10,.54,"wd"),(.60,196,-9,.46,"wd")): G.append(board(L,.20,mm).x((.075,0,z),(rx if rz_<90 else rx,0,rz_ if abs(rz_)<90 else 0),(1,1 if abs(rz_)<90 else -1,1)))
    G+=[shako(1.05).x((0,0,1.70),(10,-8,-14)),toadstool(.20,.10,.03,"red","wart",3,.8,5,skirt=False).x((.26,-.20,0)),toadstool(.13,.07,.022,"red","wart",6,.8,3,skirt=False).x((.32,-.06,0)),moss((.08,.0,.30),.07,4,n=7,up=(1,0,.4)),moss((.0,.1,.04),.12,3,n=9)]
    return G+[tube([(.05,.06,.0),(.09,-.07,.30),(-.04,-.10,.55),(.09,.02,.72)],[.018,.016,.013,.005],"vine",7,5,.85)]+[leaf(.12,.05,"vlf",.2,.4,.010,[.5,1,.85,.9,.5,.05],8,5,.15,k,ink=.7).x(p,(0,-25,a)) for k,(p,a) in enumerate((((.10,-.06,.28),-60),((.03,-.10,.55),-100),((.10,.02,.70),30)))]
def powder0():
    G=[barrel(.27,.62,1).x((-.10,-.34,0),(0,0,20)),barrel(.27,.62,2).x((-.12,.28,0),(0,0,50)),barrel(.25,.58,3).x((-.10,-.04,.61),(0,3,10))]
    L=barrel(.24,.56,4).x(m=M((.52,.38,.235),(0,0,-28))@M(rot=(0,-90,0))@M((0,0,-.30))); G+=[L]; e=M((.52,.38,.235),(0,0,-28)); G+=[]
    s=barrel(.17,.38,5).x((.36,-.46,0),(0,0,10)); G.append(s)
    G+=[ball((.012,.085,.085),"paint",14,10,.05,2,.7).x((.150,-.05,.92)),ball((.012,.055,.036),"paintr",12,8,.05,1,.5).x((.162,-.05,.935)),ball((.012,.018,.032),"paintr",8,6,0,ink=.4).x((.160,-.05,.895))]                      # a painted spore mark
    G+=[ball((.24,.34,.07),"core3",22,9,.16,3,.8).x((.62,.02,.0)),ball((.12,.14,.05),"core3",14,8,.16,4,.7).x((.66,-.30,.0))]+[ball(.014,"core3",7,5,.1,k,.5).x((.70+.2*math.cos(k*2.4),.05+.36*math.sin(k*2.4),.01)) for k in range(12)]
    return G+[tube([(-.10,-.04,1.18),(-.06,.04,1.30),(-.12,.10,1.36),(-.04,.18,1.44)],[.020,.018,.017,.015],"fuse",8,5,.9),lathe([(0,0),(.05,0),(.04,.03),(0,.035)],"wdd",12,.05).x((-.10,-.04,1.17)),toadstool(.15,.08,.024,"rot","rotc",3,.8,4,skirt=False).x((.18,-.62,0)),toadstool(.10,.055,.02,"rot","rotc",4,.8,3,skirt=False).x((.10,-.70,0)),web(arr((.12,.12,.62)),.17,7,3,3) if False else stroke([(.16,.20,.50),(.17,.26,.40),(.16,.24,.30)],.006)]
def powder1():
    G=[]; R=.27; r=np.random.RandomState(4); L1=[(x,y) for x,y in ((.36,-.02),(.10,-.47),(.10,.46),(-.20,-.24),(-.20,.24),(.36,-.50),(.34,.48))]
    G+=[pumpkin(R*(.95+.1*r.rand()),k,False,skin="pshelld").x((x,y,R*.80),(r.uniform(-16,16),r.uniform(-16,16),k*37)) for k,(x,y) in enumerate(L1)]
    G+=[pumpkin(R*.95,k+9,k==1,skin="pshelld").x((x,y,R*2.22),(r.uniform(-14,14),r.uniform(-14,14),k*51)) for k,(x,y) in enumerate(((.18,-.24),(.17,.24),(-.10,.0)))]+[pumpkin(R,20,True,skin="pshelld").x((.09,.0,R*3.62),(4,8,20))]
    G+=[box((.10,1.36,.09),"wdd",.012,.02,3).x((.72,.0,.03),(0,0,2)),box((.10,1.30,.09),"wdd",.012,.02,4).x((-.45,.0,.03))]+[tube([(.70,s*.62,-.02),(.71,s*.62,.20)],[.032,.026],"twg",8,1,.9) for s in (1,-1)]
    return G+[tube([(.60,-.34,.02),(.68,-.44,.06),(.74,-.56,.02),(.78,-.70,.015)],[.012,.011,.011,.010],"fuse",7,5,.8),dryleaf(.80,.30,30,.18,"lf",4),moss((-.10,-.30,.62),.05,3,n=5)]
def bunks0():
    G=[]
    for y in (-.62,.62): G+=[lathe([(0,-.02),(.085,-.02),(.090,.05),(.055,.20),(.048,.9),(.055,1.42),(.050,1.50)],"wstem",16,.07,int(y*9)+9,3).x((-.18,y,0)),lathe([(0,0),(.055,.0),(.052,.4),(.045,.80)],"wstem",14,.07,int(y*9)+5,2).x((.30,y,0)),ball((.15,.15,.095),"cap3",18,11,.05,3).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.03)],-1)).x((-.18,y,1.50)),ball((.10,.10,.07),"cap3",16,10,.05,4).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.02)],-1)).x((.30,y,.80))]+[ball((.026,.026,.014),"wspot",8,6,.1,k,.6).x((-.18+.09*math.cos(k*1.9),y+.09*math.sin(k*1.9),1.568)) for k in range(4)]
    def bunk(z,seed,q):
        g=[ball((.40,.74,.085),"cap3",30,12,.04,seed).x((.05,0,z-.05)),ball((.36,.69,.075),"matt",26,12,.03,seed,1.,.85).x((.05,0,z+.045)),ball((.17,.17,.075),"pillow",16,11,.06,seed+1,1.,.8).x((.02,-.47,z+.135),(0,-6,10))]
        g.append(sheet(lambda U,V:(.05+(.40+.03*np.sin(V*17)*np.abs(U*2-1)**4)*np.sin((U-.5)*2.9),lerp(-.18,.68,V)+.02*np.sin(U*9),z+.05+.105*np.cos((U-.5)*2.5)+.018*np.sin(V*11+U*3)-.10*np.clip(np.abs(U-.5)*2-.8,0,1)),q,21,17,.022,1.)); return g
    G+=bunk(.40,2,"quilt")+bunk(1.10,5,"quilt")
    G+=[tube([(.46,.30+y,-.02),(.42,.30+y,.6),(.40,.30+y,1.26)],[.024,.022,.020],"twg",8,4,.9,wobble=.12,seed=3) for y in (-.13,.13)]+[tube([(.45-.03*z,.15,z),(.45-.03*z,.45,z+.015)],.018,"twg",7,1,.85) for z in (.16,.40,.64,.88,1.10)]
    G+=[ball((.075,.085,.060),"stalk",12,9,.05,3).x((.02,-.45,.575)),lathe([(.085,0),(.095,.01),(.080,.05),(.045,.13),(.02,.20),(0,.21)],"coat",16,.05,3,3).d(bend(.02,-.13,1.6,.2)).x((.02,-.45,.60),(0,-10,0)),ball(.026,"plume",9,7,.1,2,.8).x((.05,-.58,.78))]           # somebody is asleep
    return G+[lathe([(0,0),(.06,0),(.075,.10),(.070,.15),(.055,.10),(0,.09)],"coatd",12,.05).x((.46,-.32,.0),(0,8,0)),lathe([(0,0),(.06,0),(.075,.10),(.070,.15),(.055,.10),(0,.09)],"coatd",12,.05).x((.50,-.16,.0),(0,-6,0)),stroke([(.35,.05,.36),(.40,.08,.30)],.005)]
def jacket(m="coat"):
    """hanging coat, shoulders at z=0, front +X"""
    w=lambda z: np.interp(z,[-.74,-.60,-.34,-.12,0],[.33,.30,.215,.245,.17]); d=lambda z: np.interp(z,[-.74,-.34,-.1,0],[.17,.125,.135,.075])
    g=[sheet(lambda U,V:(d(-U*.74)*np.cos(V*6.2832)*(1+.10*np.sin(V*6.2832*7)*U),w(-U*.74)*np.sin(V*6.2832)*(1+.05*np.sin(V*6.2832*9)*U),-U*(.74+.05*np.sin(V*6.2832*5)+.03*np.sin(V*6.2832*13))),m,17,65,.022,1.)]
    for s in (1,-1): g+=[tube([(0,s*.15,-.04),(.02,s*.29,-.16),(.03,s*.335,-.38),(.05,s*.33,-.60)],[.080,.088,.080,.078],m,12,6,1.,wobble=.08,seed=3),tube([(.045,s*.33,-.56),(.05,s*.33,-.64)],[.090,.092],"belt",12,1,1.),ball((.10,.105,.035),"brs",14,8,.03,2).x((0,s*.20,-.015),(s*-14,0,0))]+[tube([(.10*math.cos(a),s*.20+.105*math.sin(a),-.03),(.115*math.cos(a),s*.215+.125*math.sin(a),-.095)],[.014,.011],"brs",6,1,.8) for a in np.linspace(0,6.283,13)[:-1]]
    f=lambda y,z,l=0.:(d(z)*math.sqrt(max(1-(y/w(z))**2,.05))+.018+l,y,z)
    g+=[tube([f(s*.17,-.02),f(s*.08,-.18,.008),f(-s*.05,-.32,.012),f(-s*.17,-.44,.004)],.026,"belt",8,5,.8,flat=1.) for s in (1,-1)]+[ball((.016,.034,.036),"brs",10,8,0,ink=.8).x(f(0,-.255,.030))]+[ball(.017,"brs",8,6,0,ink=.7).x(f(s*.065,z,.01)) for s in (1,-1) for z in (-.08,-.17,-.36,-.46)]+[tube([f(0,z,.0) for z in np.linspace(-.02,-.70,7)],.006,"inkline",5,2,0.)]
    return gsum(g+[lathe([(.115,0),(.120,.02),(.10,.075),(.085,.08),(.080,.03)],"belt",18,.03,2,ell=(.8,1))])
def bunks1():
    G=roots(4,.30,.06,"wdd",7,.10)+[tube([(0,0,-.03),(.01,.04,.45),(-.01,-.02,.95),(0,.0,1.52)],[.075,.060,.055,.048],"wd",10,6,1.1,wobble=.12,seed=4),tube([(-.01,-.52,1.27),(.0,-.2,1.31),(.0,.2,1.30),(-.01,.54,1.35)],[.036,.040,.040,.032],"wd",9,5,1.,wobble=.12,seed=6)]
    G+=[jacket().x((.02,.0,1.33),(3,0,5)),shako(1.15).x((.0,.0,1.50),(-7,-4,8)),tube([(.0,.46,1.33),(.10,.50,1.30),(.12,.50,1.16),(.10,.52,.98)],.011,"belt",6,4,.7,flat=1.6)]
    for y,a in ((-.20,12),(.10,-10)): G+=[lathe([(0,0),(.070,0),(.072,.03),(.066,.20),(.078,.29),(.070,.30),(.058,.27),(0,.25)],"irnd",16,.04,3).x((.30,y,.02),(0,4,a)),ball((.125,.074,.055),"irnd",15,9,.04,2).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.03)],-1)).x((.365,y,.045),(0,0,a))]
    return G+[toadstool(.12,.07,.022,"red","wart",3,.8,4,skirt=False).x((.33,.36,0)),toadstool(.09,.05,.018,"red","wart",5,.8,3,skirt=False).x((.02,-.01,0)).x((.10,.10,1.50)) if False else moss((.0,.0,.04),.14,3,n=9),web(arr((.02,.36,1.18)),.0001,3,1,2) if False else stroke([(.06,.02,.40),(.065,.05,.30)],.006)]
def trench0():
    G=[]; r=np.random.RandomState(5)
    for row,(n,z,x0) in enumerate(((5,.08,.10),(4,.245,.05),(5,.41,.0),(4,.575,-.03),(2,.74,-.02))):
        for k in range(n):
            y=(k-(n-1)/2.)*.325+r.uniform(-.02,.02); G.append(sandbag(.183*r.uniform(.97,1.05),row*7+k).x((x0+r.uniform(-.02,.03),y,z),(r.uniform(-5,5),r.uniform(-4,4),r.uniform(-7,7))))
            if row<2: G.append(sandbag(.183,row*7+k+50).x((x0-.24,y,z),(0,0,r.uniform(-6,6))))
    for k,p in enumerate(([(.30,-.72,.0),(.27,-.52,.16),(.24,-.40,.36),(.20,-.20,.52),(.17,-.10,.74),(.08,-.02,.90)],[(.34,.70,.0),(.29,.46,.10),(.27,.30,.30),(.22,.30,.52),(.20,.12,.66)],[(.40,-.16,.0),(.30,.0,.17),(.25,.02,.40),(.21,-.14,.46)],[(-.05,-.52,.70),(.06,-.40,.88),(.04,-.22,1.02),(-.04,-.14,1.16)])): G.append(tube(p,list(np.linspace(.050,.012,len(p))),"root",9,6,1.,wobble=.16,seed=k))
    G+=[shako(1.0).x((.02,.17,.83),(4,-6,16)),rifle(1.05).x((.42,.50,.0),(12,-17,0)),toadstool(.16,.09,.026,"rot","rotc",3,.8,4,skirt=False).x((.40,-.44,0)),toadstool(.10,.06,.02,"rot","rotc",4,.8,3,skirt=False).x((.46,-.32,0))]
    return G+[ball((.10,.14,.05),"clod",14,8,.16,k,.8).x((.44+.05*(k%2),y,.0)) for k,y in enumerate((-.62,.02,.28,.66))]
def trench1():
    G=[ball((.42,.62,.11),"clod",26,10,.14,3,.9)]
    for k,(x,y,lx,ly,h,w) in enumerate(((.10,-.42,.20,-.42,1.25,.075),(.18,-.14,.34,-.12,1.42,.085),(-.10,.06,-.10,.06,1.62,.090),(.16,.24,.30,.22,1.30,.080),(.02,.48,.16,.48,1.18,.074),(-.16,-.28,-.16,-.30,1.36,.078))):
        a=arr((x,y,-.04)); b=arr((x+lx*.8,y+ly*.8,h*.86)); d=b-a; H=np.linalg.norm(d); F=frame_z(a,d); G.append(tube([(0,0,0),(.012,.006,H*.45),(0,0,H*.86)],[w,w*.95,w*.90],"wd",9,4,1.1,wobble=.10,seed=k).x(m=F)); 
        for j in range(4): an=j*1.57+k; G.append(tube([(w*.45*math.cos(an),w*.45*math.sin(an),H*.82),(w*.38*math.cos(an),w*.38*math.sin(an),H*(.98+.05*(j%2))),(w*.15*math.cos(an),w*.15*math.sin(an),H*(1.06+.10*((j*3+k)%4)/3))],[w*.55,w*.36,.003],"strawm" if j==0 else "wd",7,2,1.).x(m=F))
        G.append(stroke([(w*1.0,.0,H*.3),(w*.98,.012,H*.45),(w*.96,-.01,H*.6)],.006).x(m=F))
    for z,rr,sd in ((.46,.52,3),(.82,.66,4)):
        G+=cane([(rr*.62*math.cos(a)+.10,rr*math.sin(a)*1.02,z+.07*math.sin(a*2+sd)) for a in np.linspace(-1.9,1.9,9)],.020,sd,15,"twg",3.2,.9)
    G+=[tube([(.52,.30,.66),(.55,.33,.50),(.53,.36,.36)],[.030,.034,.012],"coatd",7,3,.8),toadstool(.13,.07,.022,"rot","rotc",3,.8,4,skirt=False).x((.46,-.40,0)),lbone(.20,.020).x((.50,.10,.04),(0,84,60)),pebble(.42,.46,.06,3),pebble(.54,-.14,.045,5)]
    return G
def ward0():
    G=[]; L=.66
    for y,h,n in ((-L,1.02,5),(L,.70,5)):
        G+=[tube([(-.30,y,-.02),(-.30,y,h*.72),(-.24,y,h*.92),(0,y,h),(.24,y,h*.92),(.30,y,h*.72),(.30,y,-.02)],.028,"irn",9,5,1.),tube([(-.30,y,.36),(.30,y,.36)],.020,"irn",8,1,.9)]+[tube([(x,y,.36),(x,y,h*(1-.3*(abs(x)/.3)**2.2)-.01)],.013,"irn",7,1,.8) for x in np.linspace(-.18,.18,n-1)]+[ball(.042,"brs",10,8,0).x((x,y,h*.76)) for x in (-.30,.30)]
    G+=[tube([(x,-L,.30),(x,L,.30)],.022,"irn",8,1,.9) for x in (-.30,.30)]+[ball((.31,.65,.085),"matt",26,12,.03,3,1.,.75).x((0,0,.40)),ball((.19,.15,.07),"pillow",16,11,.07,4,1.,.8).x((.0,-.47,.505),(0,0,6)),ball((.10,.07,.02),"core3" if False else "matt",12,8,.1,ink=.3).x((.0,-.46,.57))]
    G.append(sheet(lambda U,V:((.335+.02*np.sin(V*19)*np.abs(U*2-1)**3)*np.sin((U-.5)*2.9)+.0,lerp(-.14,.60,V)+.03*np.sin(U*7),.43+.085*np.cos((U-.5)*2.6)-.20*np.clip(np.abs(U-.5)*2-.75,0,1)*(U>.5)+.02*np.sin(V*9+U*4)),"blank3",21,17,.020,1.))
    x,y=.06,-.92; G+=[tube([(x,y,.02),(x,y+.01,.8),(x,y,1.50)],[.022,.018,.016],"irn",8,3,.95),tube([(x,y,1.48),(x,y+.10,1.55),(x,y+.20,1.50),(x,y+.20,1.42)],.013,"irn",7,4,.85)]+[tube([(x,y,.06),(x+.20*math.cos(a),y+.20*math.sin(a),.0)],[.020,.016],"irn",7,1,.9) for a in (.3,1.6,2.9,4.6)]
    G+=[lathe([(0,0),(.03,.005),(.085,.05),(.095,.09),(.095,.24),(.06,.28),(.045,.31),(0,.31)],"glass3",18,.01).x((x,y+.20,1.09)),lathe([(0,0),(.03,-.004),(.090,.045),(.100,.09),(.100,.17),(0,.172)],"drip3",18,.01,ink=0).x((x,y+.20,1.09)),tube([(x,y+.20,1.09),(x+.05,y+.22,.95),(x+.14,y+.10,.78),(x+.16,y+.22,.62),(x+.08,y+.40,.56)],[.012]*5,"rubber",7,6,.85),ball((.02,.02,.028),"drip3",8,6,0,ink=.6).x((x+.10,y+.42,.545))]
    return G+[toadstool(.13,.075,.022,"rot","rotc",3,.8,4,skirt=False).x((.02,-.36,.55)),toadstool(.09,.05,.018,"rot","rotc",5,.8,3,skirt=False).x((.10,-.28,.52)),lathe([(0,0),(.09,0),(.10,.02),(.115,.10),(.105,.11),(.09,.03),(0,.025)],"belt",18,.03).x((.42,.28,.0)),tube([(.31,.30,.42),(.36,.32,.28),(.35,.36,.16)],[.022,.022,.012],"bandg",7,3,.8,flat=1.8)]
def crutch(L):
    return gsum([tube([(0,0,0),(.006,.004,L*.30),(0,0,L*.42)],[.026,.024,.022],"wd",8,3,1.,wobble=.12)]+[tube([(0,0,L*.38),(0,s*.055,L*.58),(0,s*.078,L*.90),(0,s*.085,L)],[.018,.017,.016,.016],"wd",7,4,.95) for s in (1,-1)]+[tube([(0,-.075,L*.66),(0,.075,L*.66)],.017,"wd",7,1,.9),tube([(0,-.150,L*1.0),(0,-.07,L*1.025),(0,.07,L*1.025),(0,.150,L*1.0)],[.032,.042,.042,.032],"bandg",9,4,1.)])
def ward1():
    G=roots(6,.42,.085,"wdd",9,.16)+[tube([(0,0,-.03),(.02,-.05,.28),(-.02,.03,.55),(.0,.0,.72)],[.150,.115,.110,.090],"wdd",13,6,1.1,wobble=.13,seed=4),tube([(.125,-.10,.30),(.14,.0,.36),(.12,.10,.40)],[.030,.034,.030],"bandg",8,4,.8,flat=1.)]
    for k in range(3): G.append(tube([(.13*math.cos(a)*(1-.0*k),.125*math.sin(a),.30+.055*k+.03*math.sin(a+k)) for a in np.linspace(0,6.283,13)[:-1]],.026,"bandg",8,2,.8,closed=True,flat=1.))
    r=np.random.RandomState(6)
    for k,(y,x,h,L) in enumerate(((-.62,.10,.42,.72),(-.34,-.05,.78,.80),(.0,-.06,1.0,.86),(.36,.0,.76,.78),(.66,.12,.40,.70),(-.18,.36,.44,.62),(.26,.38,.40,.60))):
        d=arr((x,y,h)); d/=np.linalg.norm(d); b=arr((0,0,.60))+d*.10; e=b+d*.16; G+=[tube([b-d*.10,b+d*.05,e],[.050,.042,.030],"wdd",8,3,1.,wobble=.12,seed=k),crutch(L).x(m=frame_z(e-d*.03,d,(1,0,0)))]
        for j in range(3): p=e+d*L*r.uniform(.05,.6); G.append(leaf(.17,.085,"shr",-.3,.4,.012,[.5,1,.95,.8,.5,.08],9,6,.10,k*3+j,ink=.8).x(p,(r.uniform(-30,30),r.uniform(-20,50),r.uniform(0,360))))
    for k in range(20): a=k*2.4; q=.12+.30*math.sqrt((k+.5)/20); G.append(leaf(.19,.095,"shr",-.4,.4,.012,[.5,1,.95,.8,.5,.08],9,6,.10,k,ink=.8).x((q*math.cos(a)*.8,q*math.sin(a),.62+.22*(1-q/.42)+r.uniform(-.06,.06)),(r.uniform(-20,20),r.uniform(-30,30),math.degrees(a))))
    return G+[tube([(.10,.62,.93),(.13,.66,.76),(.10,.63,.60),(.13,.66,.50)],[.020,.022,.020,.008],"bandg",7,4,.8,flat=1.8)]
T3={"tree_parade0":(parade0,.58),"tree_parade1":(parade1,.42),"tree_powder0":(powder0,.62),"tree_powder1":(powder1,.70),"tree_bunks0":(bunks0,.66),"tree_bunks1":(bunks1,.42),"tree_trench0":(trench0,.70),"tree_trench1":(trench1,.58),"tree_ward0":(ward0,.72),"tree_ward1":(ward1,.50)}
# ------------------------------------------------------------------ props
def watcher():
    G=[lathe([(0,-.02),(.17,-.02),(.18,.05),(.115,.16),(.092,.42),(.112,.66)],"wstem",20,.05,3,3)]; r=np.random.RandomState(3)
    G+=[sheet(lambda U,V:((.115+.12*U)*np.cos(V*6.2832),(.115+.12*U)*np.sin(V*6.2832),.50-U*(.10+.035*np.sin(V*6.2832*7))),"wspot",6,43,.016)]
    G+=[ball((.205,.205,.215),"lampg",26,16,.02,2,.6,.85).x((0,0,.86))]+[tube([(.12*math.cos(a),.12*math.sin(a),.67),(.215*math.cos(a),.215*math.sin(a),.78),(.225*math.cos(a),.225*math.sin(a),.94),(.17*math.cos(a),.17*math.sin(a),1.16)],[.016,.017,.017,.016],"irnd",7,4,.9) for a in np.linspace(math.pi/6,6.283+math.pi/6,7)[:-1]]+[tube([(.135*math.cos(a),.135*math.sin(a),.665) for a in np.linspace(0,6.283,19)[:-1]],.022,"brs",8,1,.9,closed=True)]
    f=(1,0,.10); c=arr((.175,0,.85)); G+=[ball((.050,.140,.135),"lampg",18,12,0,ink=1.).x(c),ball((.032,.078,.084),"iris",14,10,0,ink=.7).x(c+arr((.035,0,-.004))),ball((.016,.022,.050),"pupil",10,8,0,ink=0).x(c+arr((.060,0,-.004))),ball((.008,.014,.016),"lampg",7,5,0,ink=0).x(c+arr((.071,-.022,.026)))]
    G+=[sheet(lambda U,V:(.180+.056*np.cos((U-.5)*1.4)*np.cos((V-.5)*2.2),.155*np.sin((V-.5)*2.6),.935+.070*U+.030*np.cos((V-.5)*3.0)),"wcap",7,15,.018,.9)]        # heavy lid
    cp=[(0,.05),(.12,.03),(.28,-.030),(.375,-.070),(.395,-.035),(.37,.07),(.29,.20),(.19,.30),(.08,.36),(0,.37)]; q=lathe(cp,"wcap",34,.05,5,3); z=q.v[:,2]; rr_=np.hypot(q.v[:,0],q.v[:,1]); q.m=["gillw" if u else "wcap" for u in (z[q.f].mean(1)<.03)&(rr_[q.f].mean(1)<.365)]; g=[q]
    for k in range(13): a=k*2.4+.3; t=r.uniform(.08,.92); rad=lerp(.35,.06,t); zz=np.interp(-rad,[-p[0] for p in cp[5:]],[p[1] for p in cp[5:]]); s=r.uniform(.026,.056); g.append(ball((s,s*.9,s*.5),"wspot",9,7,.1,k,.7).x(m=frame_z((rad*math.cos(a),rad*math.sin(a),zz-.004),(math.cos(a)*rad/.45,math.sin(a)*rad/.45,.6))))
    G.append(gsum(g).x((0,0,1.20),(3,4,0)))
    G+=[tube([(.10,.10,.40),(.125,.0,.32),(.11,-.09,.24)],[.024,.026,.024],"coat",8,4,.8,flat=1.),ball((.014,.034,.036),"brs",10,8,0,ink=.8).x((.14,-.005,.32))]
    return G+[toadstool(.12,.07,.022,"wcap","wspot",3,.8,3,skirt=False).x((.20,-.20,0)),toadstool(.08,.05,.018,"wcap","wspot",4,.8,3,skirt=False).x((.24,.12,0)),moss((.05,.05,.02),.17,3,n=10)]
def horn():
    G=[tube([(.0,0,.62),(.17*math.cos(a),.17*math.sin(a),.32),(.33*math.cos(a),.33*math.sin(a),-.01)],[.030,.030,.026],"wd",8,3,1.,wobble=.1,seed=int(a*9)) for a in (.35,2.45,4.55)]+[box((.30,.34,.17),"wd",.025,.008,3).x((-.03,0,.68)),box((.34,.38,.04),"wdd",.012,.006,4).x((-.03,0,.60)),tube([(-.02,.17,.68),(-.02,.27,.68),(-.02,.27,.58)],.014,"irn",7,1,.9),ball(.030,"wdd",9,7,0).x((-.02,.29,.565))]
    ax=frame_z((-.10,0,.80),(1,0,.52),(0,1,0)); prof=[(.032,.0),(.036,.10),(.052,.22),(.090,.33),(.160,.42),(.265,.485),(.345,.505)]
    def bell(off,m,ink,k0=0):
        q=spline([(a,b,0) for a,b in prof],4)[:, :2]
        def fn(U,V): a=V*6.2832; r=np.interp(U,np.linspace(0,1,len(q)),q[:,0]); z=np.interp(U,np.linspace(0,1,len(q)),q[:,1]); w=np.clip((r-.10)/.25,0,1); r=(r+off)*(1+.085*w*np.cos(a*8)); return r*np.cos(a),r*np.sin(a),z+.020*w*np.cos(a*8)
        return sheet(fn,m,22,73,.014,ink,back="brsd")
    G+=[bell(0,"brs",1.).x(m=ax)]+[tube([(((.345)*(1+.085*math.cos(a*8)))*math.cos(a),((.345)*(1+.085*math.cos(a*8)))*math.sin(a),.505+.020*math.cos(a*8)) for a in np.linspace(0,6.283,65)[:-1]],.013,"brs",7,1,.9,closed=True).x(m=ax)]+[tube([(.0,0,.76),(-.09,0,.74),(-.17,0,.77),(-.14,0,.82),(-.08,0,.815)],[.030,.034,.036,.036,.034],"brs",10,5,1.)]
    G+=[ball((.05,.05,.02),"brsd",12,8,0,ink=0).x(m=ax@M((0,0,.23)))]+[tube([(.03*math.cos(a),.03*math.sin(a),.24),(.075*math.cos(a),.075*math.sin(a),.30+.03*(k%2)),(.12*math.cos(a+.3),.12*math.sin(a+.3),.36)],[.012,.010,.018],"spore",7,3,.7).x(m=ax) for k,a in enumerate((.4,2.0,3.6,5.2))]
    return G+[ball((.012,.045,.05),"brs",10,8,0,ink=.8).x((.125,-.0,.68)),moss((.0,.0,.0),.10,3,n=6)]
def gun():
    G=[box((.98,.17,.13),"wdd",.03,.012,2).x((-.02,s*.27,.10),(0,-3,0)) for s in (1,-1)]+[box((.14,.70,.10),"wd",.02,.01,4).x((x,0,.14)) for x in (-.36,.34)]
    ax=frame_z((-.10,0,.20),(.42,0,1),(1,0,0)); G+=[lathe([(0,0),(.20,.0),(.25,.05),(.285,.20),(.30,.36),(.325,.44),(.345,.50),(.335,.545),(.285,.545),(.262,.50),(.25,.40)],"wd",32,.015,3,2).x(m=ax),lathe([(.262,.36),(0,.35)],"hole",22,0,ink=0).x(m=ax)]+[lathe([(r-.004,z-.030),(r+.018,z-.026),(r+.018,z+.026),(r-.004,z+.030)],"band",32,.01).x(m=ax) for r,z in ((.268,.115),(.300,.32),(.340,.505))]+[ball(.018,"brs",7,5,0,ink=.6).x(m=ax@M((.305*math.cos(a),.305*math.sin(a),.115))) for a in np.linspace(0,6.283,9)[:-1]]
    G+=[pumpkin(.20,3,True).x(m=ax@M((0,0,.50),(0,-10,30)))]
    for s in (1,-1): G+=[lathe([(0,-.03),(.17,-.03),(.185,0),(.17,.03),(0,.03)],"wd",24,.02).x((-.24,s*.42,.17),(90,0,0)),lathe([(.172,-.034),(.196,-.030),(.196,.030),(.172,.034)],"band",24,.01).x((-.24,s*.42,.17),(90,0,0)),ball((.04,.05,.04),"irn",9,7,0).x((-.24,s*.46,.17))]
    return G+[leaf(.15,.06,"vlf",-.3,.4,.010,jag=.12,nu=9,nv=5).x((.40,.30,.18),(0,-10,30)),moss((.36,-.28,.17),.08,3,n=7),tube([(.10,.34,.30),(.16,.46,.24),(.30,.50,.06),(.42,.56,.01)],[.013,.012,.011,.010],"rope",7,5,.8)]
def target():
    G=[lathe([(0,0),(.24,0),(.25,.03),(.23,.07),(.06,.10),(0,.10)],"irnd",24,.03,2),tube([(0,0,.08),(0,0,.42)],.045,"irn",9,1,1.),lathe([(0,.38),(.17,.38),(.235,.48),(.255,.66),(.235,.82),(.13,.90),(0,.90)],"irn",28,.03,3,2,ell=(.82,1.)),lathe([(.150,.88),(.158,.90),(.135,1.17),(.120,1.185),(0,1.18)],"irnd",22,.03,4,ell=(.92,1.)),tube([(-.02,.0,1.18),(-.02,-.06,1.27),(-.02,.06,1.27),(-.02,.0,1.18)],.011,"irn",6,3,.8)]
    G+=[tube([(0,-.23,.76),(0,-.42,.77),(0,-.54,.74)],[.052,.046,.044],"irn",9,3,1.),tube([(0,.23,.76),(0,.42,.74),(0,.52,.80)],[.052,.046,.044],"irn",9,3,1.)]+[ball((.06,.065,.065),"irnd",12,9,.06,k).x((0,y,z)) for k,(y,z) in enumerate(((-.57,.735),(.55,.815)))]
    f=lambda y,z,l=0.:(math.sqrt(max(.82**2*(np.interp(z,[.38,.48,.66,.82,.90],[.17,.235,.255,.235,.13])**2-y*y),.0001))+l,y,z)
    for R,m,l in ((.165,"paint",.004),(.118,"paintr",.012),(.072,"paint",.020),(.032,"paintr",.028)): G.append(sheet(lambda U,V:tuple(np.stack([f(float(a),float(b),l) for a,b in zip((U*R*np.sin(V*6.2832)).ravel(),(.655+U*R*np.cos(V*6.2832)).ravel())],-1).reshape((3,)+U.shape)),m,6,33,.010,.7))
    G+=[ball((.010,.036,.030),"hole",9,7,0,ink=0).x((.140,s*.058,1.055),(0,0,s*20)) for s in (1,-1)]+[box((.02,.13,.018),"hole",.003,ink=0).x((.140,0,.975))]+[stroke([(.137,.075,1.12),(.14,.05,1.10),(.138,.06,1.08)],.005),stroke([f(-.20,.52,.006),f(-.16,.48,.006),f(-.17,.44,.006)],.006)]+[ball((.02,.05,.045),"hole",9,7,.1,ink=.8).x(f(.175,.80,-.012))]
    for s,yy in ((-1,-.60),(1,.60)):          # chained to pegs
        a=arr((.02,s*.555,.72)); b=arr((.30,yy,.02))
        for k in range(8): t=(k+.5)/8; p=a+(b-a)*t; p[2]-=.10*math.sin(math.pi*t); d=b-a; G.append(tube([(0,.026*math.cos(q),.042*math.sin(q)) for q in np.linspace(0,6.283,9)[:-1]],.0105,"irn",6,1,.8,closed=True).x(m=frame_z(p,d,(1,0,0) if k%2 else (0,1,.3))))
        G.append(tube([(.32,yy,-.03),(.29,yy,.12)],[.022,.030],"twg",7,1,.9))
    return G+[moss((.0,.10,.90),.08,3,n=7),ball((.30,.32,.04),"clod",18,8,.16,3,.7)]
def flagpole():
    G=[box((.52,.52,.13),"stone2",.03,.012,1).x((0,0,.05)),box((.38,.38,.13),"stone",.03,.012,2).x((0,0,.17)),lathe([(0,.22),(.10,.22),(.105,.27),(.07,.30),(0,.30)],"irnd",18,.02),tube([(0,0,.25),(.006,.008,.9),(-.006,-.006,1.55),(0,0,2.06)],[.043,.038,.033,.028],"wd",10,6,1.,wobble=.05,seed=3),lathe([(0,2.04),(.045,2.04),(.05,2.06),(.03,2.08),(.025,2.09)],"brs",14,.01),ball(.058,"brs",14,10,0).x((0,0,2.135))]
    G+=[tube([(.02,.045,2.03),(.04,.075,1.3),(.04,.070,.72),(.02,.045,.62)],.0075,"rope",6,5,.7),tube([(.02,.045,2.03),(.05,.058,1.3),(.05,.055,.66)],.0075,"rope",6,5,.7),box((.03,.05,.16),"brs",.008).x((.045,.035,.64)),tube([(.06,.035,.70),(.075,.07,.63),(.06,.035,.57),(.075,.0,.63)],.010,"rope",6,3,.7,closed=True)]
    return G+[moss((.12,-.20,.12),.09,3,n=8),moss((.24,.14,.03),.10,4,n=8),stroke([(.195,-.08,.22),(.198,-.03,.16),(.195,-.06,.12)],.006),toadstool(.12,.065,.02,"red","wart",3,.8,3,skirt=False).x((.27,-.27,0))]
def extra3():
    mat("core3","#3d3444","#282231",var=.6,ns=9,hatch=.2); mat("cap3","#b9664a","#80403c",var=.6,ns=3.5,hatch=.35); mat("blank3","#8fa79a","#647d76",var=.5,ns=4,stripe=(6,.16,"#d9d2b8"),spots=("#8a5a4a",5,.66)); mat("gillw","#cdb18a","#93725f",stripe=(40,.35,"#7d5c4e"))
PR3={"watcher":(watcher,300,360,300,.24),"horn":(horn,320,340,280,.34),"gun":(gun,360,300,220,.52),"target":(target,320,320,270,.34),"flagpole":(flagpole,320,420,340,.30)}
if __name__=="__main__":
    a=args(); setup(16)
    if not a or "grounds" in a or any(x.startswith("ground_") for x in a): grounds3()
    names=list(T3)+list(PR3)+["shell"]; want=[x for x in a if x in names]
    if not a: want=names
    if "trees" in a: want+=list(T3)
    if "props" in a: want+=list(PR3)+["shell"]
    if want:
        bank_w3(); extra3(); out=[]
        for n in want:
            if n in T3: out.append(render_prop(n,[(gsum(T3[n][0]()),F3)],460,480,410,T3[n][1]))
            elif n in PR3: f,w,h,ay,bl=PR3[n]; out.append(render_prop(n,[(gsum(f()),F3@M(rot=(0,0,-32)) if n=="horn" else F3)],w,h,ay,bl))
            else: out.append(render_prop("shell",[(pumpkin(.215,2),F3@M(rot=(10,14,20)))],200,200,100))
        contact(out,os.path.join(TMP,"world3_%s.png"%("trees" if "trees" in a else "props" if "props" in a else want[0])),5,(330,410))
