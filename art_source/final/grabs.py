"""The descent: what comes up through the arena floor. crack (8 frames of opening) and the three hands: python ... -- crack | grab_widow | grab_morell | grab_count
Moves rise 12, grab 10, pull 16 run straight on; grab frame 0 = frame 0 of the undertaker's 'grabbed'."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world2 import *
import cleft
setup(16); bank_w2(); cleft.holdout()
mat("wb","#75566f","#4a364d",var=.6,ns=6,stripe=(7,.2,"#36283b"),hatch=.35); mat("wbd","#503b52","#35273a",var=.6,ns=6,stripe=(7,.2,"#281d2e"),hatch=.3); mat("wth","#d9bfa6","#a07f7c",var=.4,hatch=.1); mat("lacew","#f0e9f2","#c4b7d0",var=.4,hatch=.2); mat("ringg","#e0b04e","#a87434",gloss=.55,hatch=0)
mat("glv","#f1e8d0","#c8b797",var=.45,hatch=.25); mat("gcoat","#5b7f62","#38523f",var=.5,ns=4,hatch=.35); mat("brs","#d3a64c","#96703a",var=.5,gloss=.6); mat("sashr","#b8433f","#7c2c38",var=.5,ns=5)
mat("evg","#a99bb4","#74668a",var=.55,ns=4,hatch=.3,spots=("#8a8a5c",5,.66)); mat("evs","#8c7e9a","#5f5272",hatch=.2); mat("refuse","#6f5a45","#473a36",var=.7,ns=6,hatch=.4,spots=("#7d8a4e",5,.60)); mat("silvr","#c9ccd2","#868a98",var=.4,gloss=.7,hatch=.1); mat("bone","#e6d9b6","#b5a07a",var=.5,ns=4,hatch=.3); mat("bottle","#7fa56e","#4f7550",gloss=.7,hatch=0); mat("peel","#d99a4a","#a4642e",var=.5)
mat("soilr","#8a6a52","#5f4639",var=.7,ns=6,hatch=.4); mat("soild","#5d4338","#3d2c2b",var=.6,ns=6,hatch=.45); mat("deep","#33232e","#261a26",hatch=0,edge=0,flatlit=.8); mat("abyss","#1d141f",hatch=0,edge=0,flatlit=1.); [mat(n_,c_,c_,hatch=0,edge=0,emit=.3,flatlit=1.,var=.2,tn=0) for n_,c_ in (("glow0","#2b2527"),("glow1","#413a30"),("glow2","#5f5a3c"),("glow3","#7f7c49"))]
FARV=arr((cleft.FAR,0,0))
# ------------------------------------------------------------------ the split
def chip(seed):
    """a flat broken shard out of a ball"""
    r=np.random.RandomState(seed); A=[r.uniform(0,6.28)+k*1.3 for k in range(5)]
    def f(c):
        for a in A: d=arr((math.cos(a),math.sin(a),.12)); e=np.maximum(c@d-.62,0); c=c-np.outer(e*.95,d)
        return c
    return f
def crack(i,n):
    o=(.12,.27,.46,.72,.94,1.05,.98,1.)[i]; b,f=cleft.edges(o); Y=cleft.YS; g=[]; Lm=min(1.5,1.5*ease(o*1.5)); YY=np.linspace(-Lm,Lm,121); B_,F_=np.interp(YY,Y,b),np.interp(YY,Y,f)
    def band(k0,k1,m,z,sh=.02):          # between two depths under the back edge; deeper things show nearer to the front edge
        s=sh*(np.sin(YY*7+k0*9)+.7*np.sin(YY*17+k0*5)); lo=np.minimum(B_+k0*(F_-B_)+s*(k0>0),F_-.004); hi=np.minimum(B_+k1*(F_-B_)+s*(k1<1),F_-.002); fn=lambda U,V:(np.interp(V,np.linspace(0,1,121),lo)*(1-U)+np.interp(V,np.linspace(0,1,121),hi)*U,lerp(-Lm,Lm,V),0*U+z); return sheet(fn,m,3,121,.0,0.)
    g+=[band(0,1.,"abyss",.000),band(0,.24,"soilr",.004),band(.18,.40,"soild",.005,.03),band(.36,.56,"deep",.006,.03)]
    if o>.5:
        k=min(1,(o-.5)/.45)          # a tired glow from far below, brightest where the split is deepest
        for q,m in ((.30,"glow0"),(.20,"glow1"),(.12,"glow2"),(.055,"glow3")): g.append(band(1-q*k,1.,m,.0075-.002*q,.012))
    for q,s in ((B_,-1),(F_,1)): g.append(tube([(x,y,.012) for x,y in zip(q[::2],YY[::2])],[.004]+[.017]*(len(YY[::2])-2)+[.004],"inkline",5,1,0.))
    r=np.random.RandomState(5)
    for k in range(30):          # broken floor: slabs tipped up along the edge, crumbs between them, a few still in the air while it opens
        u=(k//2+.5)/15*2-1; y=(u+r.uniform(-.05,.05))*Lm*.96; s=1 if k%2 else -1; x=float(np.interp(y,YY,F_ if s>0 else B_)); big=(k//2)%3!=1 if s<0 else k//2 in (2,6,12);          # in front only three, all different: a row of them looks like teeth
        R=(r.uniform(.085,.135) if big else r.uniform(.035,.055))*(1-.45*abs(u))*min(1,o*1.4); fly=max(0,math.sin(math.pi*min(1,max(0,(i-.5*r.rand()*3)/5.))))*r.uniform(.1,.5)*(not big)*(s<0)
        if big and s>0: q=(1.5,.95,1.25)[(2,6,12).index(k//2)]; g.append(ball((R*q*1.15,R*q*1.5,R*.62),"soild",12,8,.04,k,1.,fn=chip(k)).x((x+R*q*(.95,.55,1.1)[(2,6,12).index(k//2)],y,R*.16),(r.uniform(-6,6),r.uniform(6,16),(32,-24,50)[(2,6,12).index(k//2)])))
        elif big: g.append(box((R*1.5,R*2.0,R*.62),"soilr" if k%4 else "soild",.018,.03,k,.95).x((x+s*R*.62,y,R*.40),(r.uniform(-10,10),s*r.uniform(16,34),r.uniform(-28,28))))
        else: g.append(ball((R*1.2,R,R*.8),"soilr" if k%3 else "soild",7,5,.16,k,.8).x((x+s*(R*1.1+.10*fly),y,R*.5+fly),(r.uniform(-20,20),fly*300,r.uniform(0,90))))
    if o>.4:
        for k,(y,s,L) in enumerate(((-.66,1,.42),(.34,-1,.40),(.92,1,.30),(-1.02,-1,.34),(-.18,-1,.26),(.52,1,.30))):          # branches running off
            x=float(np.interp(y,Y,f if s>0 else b)); L*=min(1,o); g.append(tube([(x,y,.005),(x+s*L*.35,y+.10,.005),(x+s*L*.6,y+.03,.005),(x+s*L,y+.17,.005)],[.030,.020,.013,.002],"abyss",5,1,0.,flat=.3))
    return [(gsum(g),np.eye(4))]
# ------------------------------------------------------------------ hands
def frame(p,f,n):
    """palm frame: fingers along f, palm looking along n"""
    f=arr(f)/np.linalg.norm(f); z=-arr(n); z=z-f*(z@f); z/=max(np.linalg.norm(z),1e-6); m=np.eye(4); m[:3,0]=f; m[:3,2]=z; m[:3,1]=np.cross(z,f); m[:3,3]=p; return m
def finger(b,yaw,curl,L,r,m,tip=None,k=0,th=0.):
    """one finger from its knuckle b; curl in degrees per joint, towards the palm (-z)"""
    P=[arr(b)]; a=math.radians(yaw); d0=arr((math.cos(a),math.sin(a),0)); e=th
    for j,s in enumerate((.46,.32,.26)): e+=curl*(.75,1.,.9)[j]; q=math.radians(e); P.append(P[-1]+L*s*(d0*math.cos(q)+arr((0,0,-math.sin(q)))))
    return P,d0*math.cos(q)+arr((0,0,-math.sin(q)))
def G_(curl,spread,kind,wig=0.):
    g=[]
    for j in range(4):
        y=(j-1.5)/1.5; c=curl+wig*math.sin(j*1.3+wig*3)*14
        if kind=="widow":
            P,d=finger((.10,y*.055,0),y*spread,c,.44-.05*abs(y),0,0); g+=[tube([P[0]-arr((.06,0,0))]+P,[.030,.029,.024,.020,.005],"wb",8,4,1.)]+[ball(.028,"wb",9,7,.05,ink=.8).x(P[1]),ball(.022,"wb",8,6,.05,ink=.8).x(P[2])]+[tube([P[2]+arr((0,0,.005)),P[2]+arr((-.02,0,.075))],[.010,.001],"wth",5,1,.7)]
        elif kind in ("morell","thumbs"): P,d=finger((.085,y*.076,0),y*spread,c,.235 if spread>8 else .215,0,0,th=-.72*max(0,spread-6) if kind=="morell" else 0); g.append(tube([P[0]-arr((.05,0,0))]+P,[.048,.047,.046,.044,.034],"glv",10,4,1.))
        else:
            P,d=finger((.25,y*.215,0),y*spread,c,.52-.04*abs(y),0,0); g.append(tube([P[0]-arr((.12,0,0))]+P,[.115,.110,.100,.090,.070],"evg",12,4,1.1))
            if j==2: g+=[stroke([P[1]+arr((0,(q-1)*.05,.098)),P[1]+arr((.03,(q-1)*.05+.02,.10))],.010,1,"evs") for q in range(3)]          # mended with three stitches
    if kind=="widow":
        for s in (1,): P,d=finger((.02,-.075,0),-62+max(0,curl)*.6,curl*.9,.30,0,0); g.append(tube([(0,0,0)]+P,[.03,.028,.022,.018,.004],"wb",8,4,1.))
        g+=[ball((.105,.080,.040),"wb",14,10,.06,2).x((.04,0,0)),lathe([(.026,-.008),(.034,0),(.026,.008)],"ringg",12,.0,ink=.7).x((.155,-.018,0),(0,90,0))]
    elif kind in ("morell","thumbs"):
        P,d=finger((.0,-.075,0),-58-.5*max(0,spread-6)+max(0,curl)*.7,curl*.9,.18,0,0,th=-.4*max(0,spread-6)) if kind=="morell" else finger((.03,-.080,.0),-86,-4,.205,0,0); g+=[tube([(0,-.02,0)]+P,[.05,.049,.046,.044,.034],"glv",10,4,1.),ball((.115,.105,.062),"glv",16,11,.03,3).x((.025,0,0))]+[stroke([(-.03,y,.062-.25*y*y),(.075,y*1.15,.060-.25*y*y)],.006,1) for y in (-.045,0,.045)]
        g+=[lathe([(.070,.0),(.098,.015),(.122,.075),(.108,.082),(.060,.05)],"glv",16,.02,2).x((-.060,0,0),(0,-90,0))]
    else:
        P,d=finger((.02,-.20,0),-55+max(0,curl)*.75,curl*.95,.42,0,0); g+=[tube([(-.05,-.05,0)]+P,[.13,.125,.115,.100,.080],"evg",12,4,1.1),ball((.31,.275,.150),"evg",20,13,.04,3)]+[stroke([(-.10,y,.152-.6*y*y),(.17,y*1.12,.145-.6*y*y)],.011,1,"evs") for y in (-.10,.0,.10)]
        g+=[ball((.075,.060,.02),"refuse",12,8,.2,4,.9).x((.05,.12,.125),(18,0,20)),tube([(.02,.10,.14),(.09,.14,.185)],[.016,.012],"bone",6,1,.8)]+[seam([(-.16+.05*k,-.14+.02*k,.128) for k in range(4)])]
        g+=[lathe([(.20,.0),(.262,.02),(.268,.12),(.235,.16)],"evs",20,.04,3).x((-.20,0,0),(0,-90,0)),ball(.040,"silvr",10,8,0).x((-.30,.0,.262)),ball(.024,"ringg",8,6,0,ink=.7).x((-.30,.0,.298))]
    return gsum(g)
_h={}
def HAND(kind,curl,spread,wig=0.):
    k=(kind,round(curl/4)*4,round(spread/4)*4,round(wig,1))
    if k not in _h: _h[k]=G_(k[1],k[2],kind,k[3])
    return _h[k]
def hold(W,f,n,back):          # palm frame placed so that the WRIST is at W
    m=frame(W,f,n); return m@M((back,0,0))
lay=lambda k: track([(0.,0.),(38.,1.)],k)
def keys(K_,k): return track([(a,tuple(b)) for a,b in K_],min(max(k,0.),K_[-1][0]))
AN=lambda k: cleft.ankle(k-12.)          # k runs over all three moves
def ctrl(k): return ease((k-14.)/3.)     # 0 free, 1 fastened to the ankle
# the Rose Queen's things: glove, black lace, roses (as in widow_rose.py)
_t=dict(tn=.08); mat("glove","#5d1932","#371223",var=.5,ns=5,hatch=.30,**_t); mat("trimw","#7b4a62","#573349",var=.4,hatch=.1,**_t); mat("rimg","#c9788f",hatch=0,edge=0,flatlit=.45,**_t); mat("leg","#57294f","#361a34",var=.55,ns=5,hatch=.30,**_t); mat("thornw","#f0cf9f","#c79a78",var=.4,hatch=.08,**_t)
mat("red","#d3233f","#9c1433",var=.45,ns=4,hatch=.16,**_t); mat("redl","#d9606f",hatch=0,edge=0,**_t); mat("redd","#6d0d25",hatch=0,edge=0,**_t); mat("rleaf","#6d7a50","#4a5539",var=.5,hatch=.2,**_t); mat("beadw","#3a2236",hatch=0,gloss=.4,**_t); gauze("lacek","#44304c","#312139",.55,1.,.97)
import grab_hand
HZ=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"grab_hands.npz")); _r={}
def rhand(k,sc=.0062):
    q=grab_hand.key(*wpose(k))
    if q not in _r:
        v,f=HZ[q+"|v"].astype(float),HZ[q+"|f"]; vol=np.einsum("ij,ij->i",v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum(); g=[Geo(v*sc,f if vol>0 else f[:,::-1],"glove",None,np.clip(.80-(v[:,0]-2)/60,.5,.8))]
        for l in [HZ[x].astype(float) for x in HZ.files if x.startswith(q+"|l")]: g.append(tube(l*sc,list(sc*1.05*np.sin(np.pi*np.linspace(.08,.96,len(l))**.8)**.7),"rimg",6,2,0.))
        _r[q]=gsum(g)
    return _r[q]
def frill(k):
    """black lace round the open end of the glove, +z up the arm"""
    def fn(U,V,z0=0.,L=.20,R=.13,o=0.): a=V*6.2832; w=np.sin(a*8+o); r=.080+R*U**.8*(1+.13*w)+.010*U*np.sin(a*2+k*.8); return r*np.cos(a),r*np.sin(a),z0+L*U*(1+.10*np.cos(a*8+o))-.03*U*U+.02*U*np.sin(a+k*.8)
    g=[]
    for z0,L,R,o in ((.0,.20,.13,0.),(-.025,.12,.105,1.6)):
        q=sheet(lambda U,V:fn(U,V,z0,L,R,o),"lacek",9,129,.004,.0); q.st=q.st*arr([4.,34.]); g.append(q)
        for u,w in ((1.,.0085),(.80,.0045)): g.append(tube([tuple(float(c) for c in fn(arr(u),arr(v),z0,L,R,o)) for v in np.linspace(0,1,97)[:-1]],w,"beadw",5,1,.35,closed=True))
        for v in np.linspace(0,1,17)[:-1]: g.append(tube([tuple(float(c) for c in fn(arr(u),arr(v),z0,L,R,o)) for u in np.linspace(.05,1.,6)],.0036,"beadw",4,1,0.))
    g.append(tube([(.091*math.cos(t),.091*math.sin(t),-.005) for t in np.linspace(0,2*math.pi,19)[:-1]],.017,"trimw",7,1,.8,closed=True)); return gsum(g+[ball(.021,"trimw",8,6,0,ink=.7).x((.094*math.cos(t),.094*math.sin(t),.012)) for t in np.linspace(0,2*math.pi,13)[:-1]])
def _bloom(r):
    """an open rose: a spiral heart in seven folded petals, +z out of the stem"""
    b=r*.80; f=.86; on=lambda q,t,o=1.02: (b*o*math.sin(q)*math.cos(t),b*o*math.sin(q)*math.sin(t),b*f*o*math.cos(q)); us=np.linspace(0,1,26)
    h=[ball((b,b,b*f),"red",22,13,0,ink=.8),tube([on(lerp(.10,1.02,u),u*4.1*math.pi+.6) for u in us],[b*lerp(.045,.075,math.sin(u*math.pi)) for u in us],"redd",5,2,0.),tube([on(1.13,t,1.) for t in np.linspace(1.9,3.9,8)],[b*x for x in (.02,.05,.065,.07,.07,.06,.05,.02)],"redl",5,2,0.)]
    g=[gsum(h).x((0,0,r*.30),(0,24,0)),ball(r*.8,"red",16,10,0,ink=0).x((0,0,-r*.12))]
    for k,(a,w,h_,q) in enumerate(((-10,150,.46,.98),(105,140,.52,.96),(215,150,.50,.97),(-75,120,.16,1.10),(45,130,.10,1.12),(165,140,.14,1.10),(275,110,.12,1.10))):
        def fn(U,V,a=a,w=w,h_=h_,q=q): t=np.radians(a+(V-.5)*w); e=1-np.abs(V*2-1)**3*.45; el=-1.35+U*(1.35+h_*1.15)*e; R=r*q*(1+.42*np.clip(U-.72,0,1)); return R*np.cos(el)*np.cos(t),R*np.cos(el)*np.sin(t),R*.92*np.sin(el)
        g.append(sheet(fn,"red",10,15,r*.093,.85)); g.append(tube([tuple(float(c) for c in fn(arr(1.),arr(v))) for v in np.linspace(.12,.88,7)],[r*x for x in (.014,.039,.054,.054,.05,.036,.014)],"redl" if k<3 else "redd",5,2,0.))
    return gsum(g)
def _rose(n):
    r=(.155,.120)[n]; g=[_bloom(r).x((0,0,r*.55),(0,0,(0,70)[n]))]
    for a,l in (((35,1.75),(160,1.5),(285,1.6)),((80,1.7),(230,1.6)))[n]: g.append((leaf(l*r,r*.52,"rleaf",-.25,.35,.014,[.15,.7,1,.95,.7,.35,.03],ink=.9)+stroke([(l*r*u,0,-.25*u*u*l*r+.012) for u in np.linspace(.05,.85,5)],.006)).x((r*.35*math.cos(math.radians(a)),r*.35*math.sin(math.radians(a)),r*.05),(0,-14,a)))
    return gsum(g)
_ro={}
def rose(n):
    if n not in _ro: _ro[n]=_rose(n)
    return _ro[n]
def wpose(k):
    """curl, spread, play of her fingers"""
    c=keys([(0,(60,)),(2,(38,)),(4,(22,)),(8,(26,)),(10,(32,)),(12,(22,)),(14.5,(12,)),(16.5,(46,)),(40,(46,))],k)[0]; s=keys([(0,(4,)),(4,(24,)),(12,(20,)),(16.5,(8,)),(40,(8,))],k)[0]; return c,s,1.*(3<k<13)*math.sin(k*1.5)
def widow(k):
    a=AN(k); W=keys([(0,(.02,.15,-.50)),(2,(.02,.18,.10)),(5,(.0,.45,1.30)),(8,(.05,.62,1.95)),(10,(.25,.66,1.80)),(12,(.45,.62,1.72)),(14,(1.05,.58,1.10)),(16.2,(1.36,.36,.22)),(40,(1.36,.36,.22))],k); g=ease((k-15.)/2.2); W=lerp(arr(W),a+arr((.06,.245,.05)),g)
    f=lerp(arr(keys([(0,(0,.1,1.)),(4,(.1,.1,1.)),(8,(.55,-.1,.75)),(10,(1.,-.1,-.35)),(12,(.9,-.2,-.45)),(14,(.7,-.4,-.8)),(40,(.7,-.4,-.8))],k)),arr((.10,-1.,-.12)),g); n=lerp(arr(keys([(0,(1,0,0)),(8,(1,0,-.3)),(11,(.2,0,-1)),(40,(0,0,-1))],k)),arr((-1.,-.1,-.1)),g)
    if 14.5<k<21: W[2]+=max(0.,.10-(W+.50*arr(f)/np.linalg.norm(f))[2])          # her fingertips stay above the floor
    dn=ease((k-20)/14.); S_=arr((-.06,.22,-.75-2.6*dn)); E=ik(S_,W,1.62,1.62,(-.55,.42,1.)); 
    if k<7: E=lerp(lerp(S_,W,.5)+arr((-.08,.12,0)),E,ease(k/7.))
    E[0]=max(E[0],-.26)          # never behind the back edge, the ground would cut the arm in two
    ff=arr(f)/np.linalg.norm(f); path=[S_,lerp(S_,E,.5)+arr((-.07,.05,0)),E,lerp(E,W,.5)+arr((.02,.05,.07)),W-ff*.02]; P=np.asarray(spline([tuple(p) for p in path],6)); ro=E+arr((.055,-.03,.03)),P[7]+arr((.06,-.02,.0)); g=cane(path,.066,3,17,"leg",2.5,.48,"thornw",7)
    g=g[:1]+[t for t in g[1:] if np.linalg.norm(P-t.v.mean(0),axis=1).argmin()<14 and min(np.linalg.norm(t.v.mean(0)-c) for c in ro)>.19]          # no thorn through the glove or a rose
    # her long glove over the end of the branch, a frill of black lace where it stops
    q=P[16:]; R=np.interp(np.linspace(0,1,len(q)),[0,.12,.45,.8,.93,1.],[.088,.090,.080,.056,.041,.039]); g+=[tube([tuple(p) for p in q]+[tuple(W+ff*.03)],list(R)+[.030],"glove",18,4,1.)]; F=frame_z(P[16],P[14]-P[16]); g.append(frill(k).x(m=F))
    g+=[rose(0).x(m=frame_z(ro[0],(.80,-.18,.62))),rose(1).x(m=frame_z(ro[1],(.86,-.42,.40)))]
    return [(gsum(g),np.eye(4)),(rhand(k),hold(W,f,n,.03))]
# Morell's five recruits. NEVER a straight arm with a flat hand, let alone a row of them (it reads as the Nazi salute): every elbow is bent, every hand
# claws, each has its own height, time and idea. W wrist, E elbow, f fingers, n palm, c curl; the middle of the crack is y 0
Z_=(0,0,1.); X_=(1.,0,0); D_=(.1,0,-1.)
REC=(dict(y=-1.02,late=.7,W=[(0,(0,-1.,-.55)),(4,(0,-1.,-.40)),(6,(.05,-1.02,.22)),(8,(.20,-1.24,.40)),(9.5,(.32,-1.34,.17)),(11,(.32,-1.10,.15)),(12.5,(.34,-1.26,.26)),(14.5,(.34,-1.08,.17))],E=[(0,(-.04,-1.,-.8)),(5,(-.04,-1.,-.1)),(8,(-.06,-.98,.50)),(11,(-.06,-.94,.44)),(12.5,(-.06,-1.,.54)),(14.5,(-.06,-.95,.48))],          # gropes about on the floor
          f=[(0,Z_),(6,(.3,-.3,1.)),(8,(.8,-.6,-.2)),(9.5,(.8,-.5,-.6)),(11,(.9,.3,-.6)),(12.5,(.8,-.5,-.4)),(14.5,(.9,.3,-.6))],n=[(0,X_),(6,X_),(8,D_)],c=[(0,40),(7,30),(8,18),(9.5,46),(11,24),(12.5,48),(14.5,26)]),
     dict(y=-.40,late=.0,W=[(0,(0,-.4,-.55)),(2,(.02,-.42,.08)),(4.5,(.06,-.34,.86)),(6.5,(.14,-.22,1.22)),(8,(.28,-.42,1.12)),(9.5,(.24,-.12,1.22)),(11,(.30,-.38,1.08)),(12.5,(.32,-.16,1.18)),(14.5,(.34,-.34,1.12))],E=[(0,(-.04,-.4,-.8)),(2,(-.05,-.44,-.30)),(4.5,(-.08,-.60,.44)),(6.5,(-.08,-.68,.78)),(8,(-.08,-.64,.70)),(9.5,(-.08,-.66,.80)),(14.5,(-.08,-.62,.74))],          # feels for the hat, a good deal too high
          f=[(0,Z_),(3,(.2,.4,1.)),(5,(.6,.9,.5)),(6.5,(.8,.7,-.3)),(8,(.8,-.5,-.7)),(9.5,(.7,.8,-.6)),(11,(.8,-.5,-.7)),(12.5,(.8,.5,-.7)),(14.5,(.8,-.4,-.7))],n=[(0,X_),(4,X_),(6.5,D_)],c=[(0,44),(5,34),(6.5,22),(8,50),(9.5,28),(11,54),(12.5,30),(14.5,48)]),
     dict(y=.12,late=-.4,W=[(0,(0,.12,-.5)),(1,(.02,.12,.02)),(3.5,(.08,.36,.50)),(5,(.16,.46,.68)),(7,(.24,.26,.50)),(9,(.22,.44,.74)),(10.5,(.26,.28,.56)),(12.5,(.34,.40,.66)),(14.5,(.4,.3,.6))],E=[(0,(-.04,.12,-.8)),(1,(-.05,.12,-.4)),(3.5,(-.06,.04,.16)),(5,(-.05,.02,.28)),(9,(-.05,.0,.32)),(14.5,(-.05,.02,.26))],          # claws at the air like something from a bad play
          f=[(0,Z_),(3.5,(.5,.5,.8)),(5,(.8,.4,.5)),(7,(1.,-.3,-.1)),(9,(.8,.4,.6)),(10.5,(1.,-.2,.0)),(12.5,(.9,.3,.3))],n=[(0,X_),(3,(1.,0,-.3)),(5,(.5,0,-1.))],c=[(0,46),(3,34),(5,48),(7,30),(9,52),(10.5,32),(12.5,50),(14.5,38)]),
     dict(y=.60,late=.9,thumb=1,W=[(0,(0,.7,-.6)),(3.5,(0,.72,-.20)),(5.5,(.06,.86,.46)),(6.8,(.10,.92,.66)),(8.3,(.10,.88,.54)),(10,(.12,.94,.64)),(12,(.12,.90,.56)),(14.5,(.14,.93,.62))],E=[(0,(-.04,.6,-.9)),(3.5,(-.04,.58,-.4)),(5.5,(-.02,.54,.10)),(6.8,(.0,.50,.24)),(14.5,(.0,.50,.24))],          # thinks it all goes splendidly
          f=[(0,(0,.4,1.)),(4,(0,.8,.7)),(6,(.1,1.,.18)),(14.5,(.1,1.,.12))],n=[(0,X_)],c=[(0,84)]),
     dict(y=1.14,late=1.3,W=[(0,(0,1.1,-.5)),(1.5,(0,1.14,.0)),(4,(-.02,1.40,.40)),(6,(.04,1.78,.62)),(8,(.0,1.92,.42)),(10,(.08,1.80,.58)),(11.5,(.10,1.96,.40)),(13,(.06,1.84,.60)),(14.5,(.10,1.94,.44))],E=[(0,(-.04,1.14,-.8)),(1.5,(-.05,1.12,-.4)),(4,(-.06,1.10,.34)),(6,(-.06,1.24,.62)),(14.5,(-.06,1.24,.64))],          # is after somebody else, over there
          f=[(0,Z_),(4,(.1,.8,.6)),(6,(.2,1.,-.3)),(8,(.3,1.,-.7)),(10,(.3,1.,.0)),(11.5,(.3,1.,-.7)),(14.5,(.3,1.,-.3))],n=[(0,X_),(4,X_),(6,D_)],c=[(0,40),(4,26),(6,44),(8,20),(10,50),(11.5,24),(13,46),(14.5,30)]))
def morell(k):
    out=[]; a=AN(k)
    for j,R in enumerate(REC):
        y=(j-2)*.50; g=ease((k-13.4-R["late"])/2.8); q=min(k,14.5)
        W=arr(keys(R["W"],q)); E=arr(keys(R["E"],q)); f=arr(keys(R["f"],q)); n=arr(keys(R["n"],q)); curl=keys([(x_,(c_,)) for x_,c_ in R["c"]],q)[0]; thumb=R.get("thumb") and g<.12
        tgt=a+arr({0:(-.02,-.62,.10),1:(.04,-.30,.02),2:(.05,.19,.03),3:(-.06,.40,.16),4:(-.04,.78,.10)}[j]); W=lerp(W,tgt,g)+arr((0,0,.42*math.sin(math.pi*g)))
        f=lerp(f/np.linalg.norm(f),arr({0:(1.,.25,-.25),1:(.15,1.,-.1),2:(.10,-1.,-.1),3:(.4,-.9,-.2),4:(1.,-.3,-.25)}[j]),g); f=f+arr((.35,0,-.25))*math.sin(math.pi*g); n=lerp(n/np.linalg.norm(n),arr({0:(.1,.2,-1.),1:(-1.,.1,-.1),2:(-1.,-.1,-.1),3:(-1.,-.4,-.3),4:(.1,-.2,-1.)}[j]),g); curl=lerp(curl,56,g) if not thumb else 84; sp=lerp(54,6,g)
        dn=ease((k-20)/13.); y0=lerp(R["y"],y*.96,g); S_=arr((-.04,y0,-.62-2.4*dn)); ff=f/np.linalg.norm(f); D=np.linalg.norm(W-S_); m_=lerp(E,lerp(S_,W,.55)+arr((-.05,0,.34*min(1,D/1.7)*max(0,(W[0]-.1)))),g); w=W-ff*.12
        dd=w-lerp(m_,w,.5); dd/=max(np.linalg.norm(dd),1e-6); out+=[(tube([S_,lerp(S_,m_,.55),lerp(S_,m_,.86),lerp(lerp(S_,w,.5),m_,.90),lerp(m_,w,.22),lerp(m_,w,.62),w],[.122,.116,.114,.116,.110,.100,.108],"gcoat",13,5,1.1),np.eye(4)),(tube([w-dd*.10,w+dd*.03],[.120,.096],"sashr",14,1,1.),np.eye(4)),(tube([w-dd*.115,w-dd*.09],[.127,.127],"brs",14,1,.8),np.eye(4)),(HAND("thumbs" if thumb else "morell",curl,6 if thumb else sp,0 if thumb else round(.9*(1-g)*(1 if j%2 else -1),1)),hold(W,f,n,.03))]
        u=np.cross(dd,(0,1,0)); u/=max(np.linalg.norm(u),1e-6); u=u if u[0]>0 or u[2]>0 else -u; out+=[(ball(.022,"brs",8,6,0,ink=.7),M(tuple(w-dd*.04+u*.121+arr((0,q_,0))))) for q_ in (-.045,.0,.045)]
    return out
_rj=np.random.RandomState(9)
JUNK=[(k*.61+_rj.uniform(-.2,.2),_rj.uniform(.03,.97),k%7,_rj.uniform(-30,30)) for k in range(30)]
def junk(t,s):
    if t==0: return gsum([tube([(0,0,-.05),(0,0,.20)],[.018,.018],"silvr",7,2,.9),tube([(0,-.05,.31),(0,-.045,.22),(0,.045,.22),(0,.05,.31)],.013,"silvr",6,3,.8),tube([(0,0,.2),(0,0,.31)],.012,"silvr",6,1,.8)])
    if t==1: return gsum([tube([(0,0,-.05),(0,0,.22)],[.022,.018],"bone",8,2,.9)]+[ball(.030,"bone",8,6,.05,ink=.8).x((0,q*.022,.225)) for q in (1,-1)])
    if t==2: return gsum([tube([(0,0,-.05),(0,0,.18)],[.016,.014],"silvr",7,2,.9),ball((.016,.050,.065),"silvr",12,9,0).x((0,0,.23))])
    if t==3: return gsum([lathe([(0,-.05),(.055,-.05),(.055,.10),(.022,.15),(.022,.20),(.030,.205),(0,.21)],"bottle",12,.01,2)])
    if t==4: return leaf(.24,.09,"leafo",-.6,.3,.012,nu=11,nv=6,jag=.2).x((0,0,0),(0,-65,0))
    if t==5: return gsum([tube([(0,0,-.03),(0,0,.20)],.011,"bone",6,1,.8)]+[tube([(0,-.055+.012*q,.03+.045*q),(0,0,.045+.045*q),(0,.055-.012*q,.03+.045*q)],.008,"bone",5,2,.7) for q in range(4)]+[ball((.02,.035,.045),"bone",9,7,.05).x((0,0,.23))])
    return tube([(0,0,-.02),(.05,.03,.06),(0,.06,.12),(-.05,.02,.17)],[.02,.034,.030,.004],"peel",7,4,.9,flat=.4)
JG=[junk(t,0) for t in range(7)]
def count(k):
    a=AN(k); g=ease((k-14.6)/2.4); W=arr(keys([(0,(.02,.10,-1.0)),(3,(.0,.12,.15)),(6,(-.05,.20,1.25)),(8.5,(-.05,.30,1.72)),(10,(.0,.32,1.62)),(12,(.10,.34,1.78)),(14.2,(.85,.40,1.35)),(16.4,(1.30,.52,.42)),(40,(1.30,.52,.42))],k)); W=lerp(W,a+arr((.12,.46,.18)),g)
    f=lerp(arr(keys([(0,(.2,-.1,1.)),(8,(.42,-.24,.92)),(12,(.62,-.28,.72)),(14.2,(1.,-.4,-.2)),(16,(.7,-.7,-.5)),(40,(.7,-.7,-.5))],k)),arr((.05,-1.,-.10)),g); n=lerp(arr(keys([(0,(1.,0,0)),(12,(1.,0,-.4)),(14.2,(.1,-.1,-1.)),(40,(0,0,-1.))],k)),arr((-1.,-.05,-.25)),g)
    curl=keys([(0,(40,)),(3,(34,)),(6,(20,)),(8.5,(16,)),(10.5,(26,)),(12,(16,)),(14.5,(14,)),(16.8,(50,)),(40,(50,))],k)[0]; sp=keys([(0,(6,)),(6,(34,)),(12,(36,)),(14.5,(24,)),(16.8,(4,)),(40,(4,))],k)[0]
    dn=ease((k-19.5)/12.5); S_=arr((-.06,.16,-1.1-2.8*dn)); ff=arr(f)/np.linalg.norm(f); w=W-ff*.34; m_=lerp(S_,w,.55)+arr((-.10,.10,.42*max(0,min(1,w[0])))); P=spline([tuple(S_),tuple(lerp(S_,m_,.55)),tuple(m_),tuple(lerp(m_,w,.6)+arr((0,0,.04))),tuple(w)],7); P=np.asarray(P); T_=np.linspace(0,1,len(P)); R_=np.interp(T_,[0,.4,.8,1],[.30,.275,.235,.205])
    lump=1+.10*np.sin(T_*31)+.06*np.sin(T_*67+1); out=[(tube([tuple(p) for p in P],list(R_*lump),"refuse",18,1,1.2),np.eye(4)),(HAND("count",curl,sp),hold(W,f,n,.0))]
    for an,t,ty,tl in JUNK:
        i=min(int(t*(len(P)-1)),len(P)-2); d=P[i+1]-P[i]; d/=max(np.linalg.norm(d),1e-6); F=frame_z(P[i],d); r=R_[i]*.92; o=F[:3,0]*math.cos(an*6)+F[:3,1]*math.sin(an*6); out.append((JG[ty],frame_z(P[i]+o*r,o+d*.55*(1 if tl>0 else -.3),d)@M(rot=(0,0,tl*3))))
    return out
KIND=dict(grab_widow=widow,grab_morell=morell,grab_count=count)
A=[("rise",12,15),("grab",10,15),("pull",16,15)]; OFF=dict(rise=0,grab=12,pull=22)
if __name__=="__main__":
    a=args(); nm=a[0]; ts=eval(a[2]) if len(a)>1 and a[1]=="test" else None
    if nm=="crack":
        render_char("crack",lambda an,i,n:crack(i,n),[("open",8,15)],520,300,150,.0001,test=ts,views=(1,))
        if not ts and UP==1:
            camera(520,300,150); place(crack(7,8),[1],520); q=os.path.join(TMP,"p_crack.png"); render_prop.__globals__["place"]=lambda parts,dirs,w: place(parts,[1],w); render_prop("crack",crack(7,8),520,300,150)
    else: gr=(cleft.ground(),np.eye(4)); render_char(nm,lambda an,i,n: KIND[nm](float(OFF[an]+i))+[gr],A,620,640,440,.0001,test=ts,views=(1,))
