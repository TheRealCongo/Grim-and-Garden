"""Duke Rutabaga. args: duke|duke_foot [test '[...]' | anim,anim]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("head","#e4d8a6","#b6b377",var=.5,grad=("#94507f",.42,.66),rings=(7,.08,"#854470"),ns=2.8,hf=11); mat("lid","#8a4773","#66355a",var=.5); mat("flesh","#ddd19c","#aaa86e",var=.55,ns=5); mat("bagm","#7c4a70","#643a60",hatch=0,edge=0)
mat("coat","#8c4153","#5f2b45",var=.55,ns=4); mat("vest","#8d8a55","#686844",var=.5,stripe=(26,.22,"#6d6b44")); mat("fur","#efe5cb","#cdbda4",var=.4,hatch=.25,ns=8); mat("ermine","#43303a",hatch=0,edge=0); mat("lace","#f3ead2","#d1c3a8",var=.35,hatch=.3); mat("gold","#d2a244","#96703a",var=.5,gloss=.5)
mat("leaf","#87a24a","#567a38",var=.65,spots=("#8a6538",7.,.60)); mat("leafd","#b0873f","#7f5a36",var=.6); mat("stem","#a5627a","#7f8f4c",var=.6); mat("crown","#6d6670","#47414b",var=.55,gloss=.35,spots=("#9a5f45",9,.62)); mat("thorn","#c4a585","#8d6a5b")
mat("rust","#a8613f","#6d3f36",var=.75,ns=3.2,hatch=.4,spots=("#6f8379",4.5,.60)); mat("rustd","#6b4238","#48302f",var=.6); mat("wood","#8f6644","#5f4233",var=.6,ns=7,rings=(9,.14,"#59402f")); mat("iron","#5f5560","#443c46",var=.6,spots=("#9a5f45",7,.60)); mat("soil","#6d4d3b","#4c352f",var=.65,ns=7); mat("root","#c9b887","#94845b",var=.55,ns=6)
mat("eye","#f3df86","#dfb653",hatch=0,edge=.35,flatlit=.6); flat("pupil","#1a1115"); mat("mouth","#41182a",hatch=0,edge=0); mat("teeth","#efe2b8","#c9b283",hatch=0,flatlit=.5); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("hole","#2a1c20",hatch=0,edge=0,flatlit=1.); mat("bomb","#ddd09c","#b3ad76",var=.45,grad=("#94507f",-.02,.06),ns=6)
HP=[(0,0),(.16,.01),(.36,.09),(.53,.26),(.595,.46),(.56,.66),(.42,.82),(.22,.92),(.08,.94),(0,.93)]
rz=lambda z: np.interp(z,[p[1] for p in HP[:9]],[p[0] for p in HP[:9]])
def fp(y,z,l=0.): r=float(rz(z)); return arr([math.sqrt(max(r*r-y*y,.0009))+l,y,z])
def head():
    g=[lathe(HP,"head",36,.035,4,3), tube([fp(0,.505,-.02),fp(0,.460,.030),fp(0,.425,.060),fp(0,.405,.012)],[.020,.030,.022,.018],"flesh",10,4,.8)]
    for a in np.linspace(1.0,5.3,8): g.append(stroke([(rz(z)*math.cos(a+.05*math.sin(z*22))*1.012,rz(z)*math.sin(a+.05*math.sin(z*22))*1.012,z) for z in np.linspace(.58,.80,6)],.0065))
    # thorn crown: three twisted canes and iron spires
    for k in range(3): g.append(tube([((.485+.030*math.cos(a*5+k*2.09))*math.cos(a),(.485+.030*math.cos(a*5+k*2.09))*math.sin(a),.775+.035*math.sin(a*5+k*2.09)+.012*math.sin(a*2)) for a in np.linspace(0,2*math.pi,31)[:-1]],.021,"crown",7,2,.9,closed=True))
    for k in range(9): a=k*.698; h=(.30 if k%2==0 else .19); c,s=math.cos(a),math.sin(a); g.append(tube([(c*.485,s*.485,.76),(c*.52,s*.52,.76+h*.5),(c*.515,s*.515,.76+h)],[.030,.021,.003],"crown",8,3,.95)); g.append(tube([(c*.47,s*.47,.76+h*.42),(c*.56,s*.56,.76+h*.42)],.010,"crown",6,1,.7))
    for k in range(16): a=k*.393+.2; c,s=math.cos(a),math.sin(a); g.append(tube([(c*.50,s*.50,.775),(c*.60,s*.60,.775+.05*(-1)**k)],[.018,.002],"thorn",6,1,.6))
    g+=[seam([(rz(z)*1.012*math.cos(a0+.2*math.sin(z*6)),rz(z)*1.012*math.sin(a0+.2*math.sin(z*6)),z) for z in (.70,.60,.50,.40,.30)],.042,7,.006) for a0 in (-1.15,2.4)]
    return gsum(g)
HEAD=head()
def face(k):
    g=[]
    for s in (1,-1):
        c=fp(s*.195,.560,-.055); d=(1,s*.24,.20); R=.140; g.append(ball((.03,.150,.120),"bagm",14,9,.05,3,ink=0).x(fp(s*.20,.500,-.012),(0,0,s*22)))
        if k=="dazed": g.append(eyeball(c,d,R,.0001)); F=frame_z(c,d); g.append(tube([xf(F,[(.095*t*math.cos(t*13),.095*t*math.sin(t*13),.127)])[0] for t in np.linspace(.08,1,18)],.010,"pupil",6,2,0.))
        else: g+=[eyeball(c,d,R,{"roar":.15,"hurt":.13}.get(k,.24)), lidcap(c,d,R,s*{"hurt":-10,"half":18,"shut":8}.get(k,26),{"scowl":.46,"half":.68,"shut":.95,"roar":.30,"hurt":.12}[k],"lid",1.1)]
        up=.03 if k in("hurt","dazed") else 0; g.append(tube([fp(s*.035,.600-.03*(up==0)+up,.075),fp(s*.19,.690+up,.070),fp(s*.350,.715-up,.015)],[.030,.046,.010],"lid",9,3,.95))
        g+=[stroke([fp(s*.36,.50,.005),fp(s*.385,.40,.005),fp(s*.35,.29,.005)],.0085),stroke([fp(s*.13,.385,.006),fp(s*.20,.36,.006),fp(s*.255,.30,.006)],.007),stroke([fp(s*.12,.420,.006),fp(s*.20,.405,.006),fp(s*.27,.42,.006)],.006)]
    if k in ("scowl","half","shut"): g+=[stroke([fp(y,.285-.075*(abs(y)/.20)**1.8+.006*math.sin(y*50),.006) for y in np.linspace(-.20,.20,11)],.014), stroke([fp(y,.195-.02*(abs(y)/.1)**2,.006) for y in np.linspace(-.09,.09,5)],.008)]+[tube([fp(s*.11,.262,.006),fp(s*.115,.305,.024),fp(s*.118,.330,.014)],[.022,.015,.002],"teeth",7,3,.7) for s in (1,-1)]
    elif k=="roar": g.append(maw(fp,.235,lambda t:.335-.05*t*t,lambda t:.130+.10*t*t+.01*np.cos(t*8),nt=6,nb=5,L=.075,tw=.030))
    else: g+=[maw(fp,.16,lambda t:.300-.02*t*t,lambda t:.185+.08*t*t,nt=3,nb=2,L=.05,tw=.026), ball((.022,.06,.075),"lid",10,8,.04,ink=.8).x(fp(.04,.165,.030))]
    return gsum(g)
FACE={k:face(k) for k in ("scowl","roar","hurt","dazed","half","shut")}
_lv={}
def leaves(sway,wilt):
    key=(round(sway,2),round(wilt,2))
    if key in _lv: return _lv[key]
    g=[]
    for k,(az,tilt,L,W,m) in enumerate(((10,30,.66,.17,"leaf"),(75,42,.62,.155,"leaf"),(140,38,.70,.17,"leaf"),(205,44,.58,.15,"leafd"),(275,40,.66,.165,"leaf"),(330,8,.74,.17,"leaf"))):
        L*=1-.42*max(wilt,0)
        a=math.radians(az); el=math.radians(90-tilt); d=arr([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); b=arr([.07*math.cos(a),.07*math.sin(a),.90]); back=arr([-1,0,0])*sway; p1=b+d*.12+back*.05; p2=b+d*.21+back*.13; g.append(tube([b-d*.03,p1,p2],[.045,.034,.026],"stem",9,3,1.)); cu=-.55-wilt-abs(sway)*.3
        x=d*.8+back*.8+arr([0,0,-.05]); x/=np.linalg.norm(x); y=np.cross((0,0,1),x); y/=max(np.linalg.norm(y),1e-6); m4=np.eye(4); m4[:3,0]=x; m4[:3,1]=y; m4[:3,2]=np.cross(x,y); m4[:3,3]=p2-x*.05
        g.append((leaf(L,W,m,cu,.35,.018,[.12,.35,.55,.95,.78,1.05,.85,.98,.55,.05],19,7,.22,k)+stroke([(L*u,0,cu*u*u*L+.015) for u in np.linspace(.02,.85,6)],.011,3,"stem")).x(m=m4))
    _lv[key]=gsum(g); return _lv[key]
TP=[(0,-.12),(.36,-.12),(.44,.0),(.50,.16),(.50,.32),(.42,.44),(.30,.50),(0,.50)]
tr=lambda z: np.interp(z,[p[1] for p in TP[1:7]],[p[0] for p in TP[1:7]])
def onT(a,z,l=0.): r=tr(z)+l; return arr([r*.94*math.cos(a),r*math.sin(a),z])
def torso():
    def patch(a0,a1,z0,z1,m,l,th=.02):
        return sheet(lambda U,V:((tr(lerp(z0,z1,U))+l)*.94*np.cos(lerp(a0,a1,V)),(tr(lerp(z0,z1,U))+l)*np.sin(lerp(a0,a1,V)),lerp(z0,z1,U)),m,9,11,th,.9)
    g=[lathe(TP,"coat",30,.02,5,3,ell=(.94,1)),patch(-.55,.55,-.10,.40,"vest",.008)]+[ball(.020,"gold",9,7,0,ink=.7).x(onT(0,z,.024)) for z in (.0,.10,.20)]+[tube([onT(s*.58,z,.02) for z in np.linspace(-.10,.38,5)],[.030,.036,.036,.034,.03],"fur",8,3,.8) for s in (1,-1)]
    r=np.random.RandomState(3)
    for k in range(40): a=k*2*math.pi/40; q=.46+.05*(k%2); s=r.uniform(.085,.112); g.append(ball((s,s*.95,s*.92),"fur",11,8,.10,k,.85).x((q*math.cos(a),q*1.05*math.sin(a),.44+.055*(k%2)-.03)))
    for k in range(13): a=k*.483+.12; g.append(tube([(.575*math.cos(a),.60*math.sin(a),.46),(.595*math.cos(a),.62*math.sin(a),.39)],[.016,.005],"ermine",6,1,0.))
    for j,(z,w) in enumerate(((.40,.15),(.30,.13),(.20,.105),(.11,.075))): g.append(sheet(lambda U,V:(.50+.050*(4-j)*.35+.030*np.sin(V*22+j)+U*.05-.02*j,(V-.5)*2*w*(.65+.35*U),z-U*.13),"lace",5,31,.014,.85))
    g+=[ball(.034,"gold",10,7,0,ink=.9).x((.60,0,.385)),tube([onT(-.85,.22,.02),onT(-.85,.12,.03)],[.022,.018],"lid",6,1,.8),ball((.018,.045,.045),"gold",10,7,0,ink=.9).x(onT(-.85,.07,.03))]
    return gsum(g)
TOR=torso()
HAND=gsum([ball((.095,.085,.085),"flesh",13,9,.07)]+[tube([(.02,.055*c,.055*s),(.10,.080*c,.080*s),(.165,.030*c,.030*s)],[.036,.031,.008],"flesh",8,3,.85) for c,s in ((1,.25),(-.95,.45),(-.1,-1),(.2,1.),(.75,-.75))])
CUFF=gsum([ball((.055,.055,.05),"fur",9,7,.1,k,.8).x((.115*math.cos(k*.785),.115*math.sin(k*.785),0)) for k in range(8)])
BOMB=gsum([ball((.17,.17,.16),"bomb",18,12,.05,2,fn=lambda c: np.stack([c[:,0]*(1-.35*np.clip(-c[:,2],0,1)),c[:,1]*(1-.35*np.clip(-c[:,2],0,1)),c[:,2]*np.where(c[:,2]<0,1.25,1)],-1))]+[leaf(.22,.055,"leaf",-.4,.3,.012,[.2,.5,.9,1,.6,.05],9,5,.15,k).x((0,0,.14),(0,-50,k*120)) for k in range(3)]+[eyeball((.115,s*.062,.02),(1,s*.4,.1),.042,.4) for s in (1,-1)])
# --------------------------------------------------------------- wheelbarrow
def per(V,a,b,p=.42): t=V*2*math.pi; c,s=np.cos(t),np.sin(t); return a*np.sign(c)*np.abs(c)**p, b*np.sign(s)*np.abs(s)**p
def barrow():
    def side(U,V): x,y=per(V,lerp(.52,.78,U),lerp(.36,.57,U)); return x+.05*U,y,lerp(.40,.84,U)+.02*np.sin(V*9)*U
    g=[sheet(side,"rust",9,65,.045,1.1,back="rustd"), box((1.0,.68,.05),"rustd",.02).x((.0,0,.42))]; rim=[(float(per(v,.80,.585)[0])+.05,float(per(v,.80,.585)[1]),.845+.02*math.sin(v*9)) for v in np.linspace(0,1,33)[:-1]]; g.append(tube(rim,.030,"rust",8,1,1.,closed=True))
    for v in np.linspace(.03,.97,16): x,y=per(v,.66,.475); g.append(ball(.018,"iron",7,5,0,ink=.5).x((float(x)*1.05+.03,float(y)*1.06,.66)))
    for s in (1,-1):
        g+=[tube([(.55,s*.22,.34),(-.2,s*.30,.38),(-.72,s*.40,.66),(-1.00,s*.42,.77)],[.036,.040,.040,.034],"wood",9,5,1.,wobble=.08), tube([(-.94,s*.415,.75),(-1.08,s*.425,.795)],[.047,.044],"rustd",9,1,1.), tube([(-.30,s*.30,.38),(-.36,s*.34,.16),(-.38,s*.34,.02)],[.028,.026,.030],"iron",8,2,.9), tube([(.55,s*.22,.34),(.80,s*.10,.24)],[.030,.026],"iron",8,1,.9)]
    g.append(tube([(-.05,-.70,.36),(-.05,.70,.36)],.030,"iron",8,1,.9))
    return gsum(g)
def wheel(R,n,w=.034):
    g=[tube([(R*math.cos(a),0,R*math.sin(a)) for a in np.linspace(0,2*math.pi,25)[:-1]],w,"wood",9,1,1.,closed=True),tube([(R*1.09*math.cos(a),0,R*1.09*math.sin(a)) for a in np.linspace(0,2*math.pi,25)[:-1]],w*.5,"iron",7,1,.9,closed=True,flat=1.9),ball((.060,.055,.060),"iron",12,8,0)]
    return gsum(g+[tube([(0,0,0),(R*math.cos(a),0,R*math.sin(a))],[.024,.019],"wood",7,1,.8) for a in np.linspace(0,2*math.pi,n+1)[:-1]])
BAR,W1,W2=barrow(),wheel(.33,8),wheel(.17,6,.028)
STAR=gsum([ball(.045,"star",10,7,0,ink=.9)]+[tube([d*.03,d*.105],[.030,.002],"star",6,1,.8) for d in (lambda K:[arr([math.sqrt(1-z*z)*math.cos(k*2.4),math.sqrt(1-z*z)*math.sin(k*2.4),z]) for k,z in K])([(k,1-2*(k+.5)/12) for k in range(12)])])
def upper(B,sq,hd,face,sway,wilt,hR,hL,bomb=None,stars=None,hz=.40):
    w=1/math.sqrt(sq); S=M(sc=(w,w,sq)); T=B@S; H=B@M((.03,0,hz*sq),arr(hd)+arr((0,-9,0)),(w,w,sq)); out=[(TOR,T),(HEAD,H),(FACE[face],H),(leaves(sway,wilt),H)]
    for s,h in ((1,hL),(-1,hR)):
        sh=xf(T,[(.02,s*.44,.27)])[0]; h=xf(B,[h])[0]; d=h-sh; e=ik(sh,h,.30,.30,(-.4,s*1.,-.5)); u=h-e; u/=max(np.linalg.norm(u),1e-6); k=h-u*.10
        out.append((tube([sh-(e-sh)*.15,lerp(sh,e,.5),e,lerp(e,k,.55),k],[.150,.140,.118,.115,.125],"coat",13,4),np.eye(4))); F=frame_z(h,u); out.append((HAND,F@M(rot=(0,-90,0)))); out.append((CUFF,frame_z(k+u*.0,u)))
    if bomb is not None: out.append((BOMB,B@M(bomb[0],bomb[1],(bomb[2],)*3)))
    if stars is not None:
        for k in range(5): a=stars+k*1.257; out.append((STAR,B@M((.05+.50*math.cos(a),.50*math.sin(a),1.62+.06*math.sin(a*2)))))
    return out
def barrowed(z=0.,rot=(0,0,0),roll=0.,body=(0,0,0),bz=0.,sq=1.,hd=(0,0,0),face="scowl",sway=.1,wilt=0.,hR=(.30,-.60,.16),hL=(.30,.60,.16),bomb=((0.,0.,0.),(0.,0.,0.)),bs=0.,stars=-1.,x=0.,roll2=0.):
    R=M((x+.05,0,z),(0,0,0))@M((-.05,0,.34))@M(rot=rot)@M((.05,0,-.34)); out=[(BAR,R)]
    for s in (1,-1): out.append((W1,M((x,s*.70,.345+max(z,0)*.4),(0,roll,0))))
    out.append((W2,M((x+.05+.80,0,.19+max(z,0)*.4+max(0,-math.sin(math.radians(rot[1])))*.75),(0,roll2,0))))
    return out+upper(R@M((-.02,0,.60+bz),body),sq,hd,face,sway,wilt,hR,hL,(bomb[0],bomb[1],bs) if bs>.05 else None,stars if stars>=0 else None)
RB = dict(z=0., rot=(0.,0.,0.), roll=0., roll2=0., body=(0.,0.,0.), bz=0., sq=1., hd=(0.,0.,0.), face="scowl", sway=.10, wilt=0., hR=(.34,-.62,.24), hL=(.34,.62,.24), bomb=((-.30,-.40,.10),(0.,-60.,0.)), bs=0., stars=-1., x=0.)
def spring(D, dt, loop):
    """his big leaves whip after him, the heavy head nods a little late"""
    a = lag(D,lambda d:d["x"]*1.6+.016*(d["rot"][1]+d.get("body",(0,0,0))[1])+.010*d["hd"][1],dt,2.3,.20,loop); b = lag(D,lambda d:d["z"]+d.get("bz",0.)+.9*d["sq"],dt,2.7,.22,loop); c = lag(D,lambda d:d["rot"][0]+d.get("body",(0,0,0))[0],dt,2.2,.28,loop); e = lag(D,lambda d:d["rot"][1]+d.get("body",(0,0,0))[1],dt,2.4,.3,loop)
    for d,p,q,u,v in zip(D,a,b,c,e): d["sway"] += float(np.clip(1.3*p,-.45,.45)); d["wilt"] += float(np.clip(1.5*q,-.35,.45)); d["hd"] = (d["hd"][0]-.45*float(np.clip(u,-14,14)),d["hd"][1]-.45*float(np.clip(v,-16,16)),d["hd"][2])
    if not loop:
        for k,v in (("sway",.10),("wilt",0.),("hd",(0.,0.,0.))): ease_out(D,k,v,3)
def breath(w): return math.sin(w-.35*math.sin(w))
def frames_barrow(an, n):
    T = [2*math.pi*i/n for i in range(n)]; K = lambda **kw: {**RB,**kw}
    if an=="idle":            # deep grumpy breaths; his fingers drum on the rim
        D = []
        for i,w in enumerate(T): b = breath(w); bl = BLINK.get(i,0.); f = .05*max(0,math.sin(4*w))*(math.sin(w)<0); D.append(K(rot=(.4*math.cos(w),.7*b,0), sq=1+.038*b, hd=(3*math.sin(w-.5),2*math.sin(w-.7),5*math.sin(w-1.)), sway=.10+.05*math.sin(w-1.2), hR=(.34,-.62,.24-.02*b+f), hL=(.34,.62,.24-.02*b), face="shut" if bl>.8 else "half" if bl else "scowl"))
        return D
    if an=="walk":            # the barrow clatters from one wheel to the other
        return [K(z=.055*abs(math.sin(w))**.8, rot=(4*math.cos(w),-3+4*math.sin(2*w),0), roll=180*i/n, roll2=360*i/n, bz=.05*abs(math.sin(w-.5)), sq=.95+.10*abs(math.sin(w-.5)), body=(-1.5*math.cos(w-.4),1.5*math.cos(2*w),0), hd=(-4*math.cos(w),4*math.cos(2*w),5*math.cos(w-.3)), sway=.32, wilt=.04) for i,w in enumerate(T)]
    WE = K(rot=(0,-10,0), x=.13, roll=-45, roll2=-60, body=(0,-4,0), sq=.91, hd=(0,-6,0), face="roar", sway=.02, wilt=.22, hR=(.46,-.60,.54), hL=(.46,.60,.54))
    if an=="windup":          # leans on the bars once, then the front rears up and hangs there, shaking
        D = shots([(0.,K()),(.13,K(rot=(0,3,0),x=-.03,roll=8,roll2=12,sq=.96,body=(0,4,0),hd=(0,5,0))),(.42,{**WE,"rot":(0,-13.5,0),"x":.15,"sq":1.05,"body":(0,-8,0),"hd":(0,-10,0),"roll":-38,"roll2":-50}),(.62,WE),(1.,WE)],n)
        for i,d in enumerate(D): j = shiver(i,n,.55,.010); d["x"] += .6*j; d["body"] = (130*j,d["body"][1],180*j); d["hd"] = (d["hd"][0]-160*j,)+tuple(d["hd"][1:]); d["face"] = "scowl" if i<2 else "roar"
        return D
    if an=="attack":          # a loop: runs for as long as the charge lasts
        return [K(z=.055+.045*math.sin(2*w), rot=(3*math.cos(w),5+3*math.sin(2*w+1.),0), x=.08, roll=180*i/n, roll2=240*i/n, body=(-1.5*math.cos(w),8+2*math.sin(2*w),0), bz=.035+.035*math.sin(2*w-.6), sq=1.03+.07*math.sin(2*w-.5), hd=(2*math.cos(w),-8-2*math.sin(2*w),2*math.sin(w)), face="roar", sway=.66, wilt=.06, hR=(.52,-.52,.26), hL=(.52,.52,.26)) for i,w in enumerate(T)]
    if an=="throw":           # fishes a turnip out of the barrow, big swing, whole body behind it
        H = dict(bs=1.)
        D = shots([(0.,K(bs=.6)),(.14,K(rot=(2,-2,0),body=(0,4,-14),sq=.95,hd=(0,4,8),hR=(-.18,-.60,.50),bomb=((-.22,-.62,.74),(0,-50,0)),**H)),(.30,K(rot=(3,-5,0),body=(0,-10,-25),sq=.98,hd=(0,-4,15),sway=.0,hR=(-.38,-.62,.84),bomb=((-.42,-.64,1.08),(0,-30,0)),**H)),(.42,K(rot=(-2,1,0),body=(0,1,4),sq=1.09,hd=(0,-3,0),sway=-.05,hR=(.08,-.66,1.04),bomb=((.13,-.66,1.28),(0,20,0)),**H)),(.52,K(rot=(-4,6,0),body=(0,13,26),sq=.98,hd=(0,-10,-16),sway=.25,hR=(.64,-.34,.58),hL=(.26,.64,.24),bomb=((1.05,-.42,1.05),(0,70,0)),**H)),(.66,K(rot=(-3,5,0),body=(0,12,22),sq=.93,hd=(0,-9,-12),sway=.20,hR=(.62,-.30,.36),hL=(.28,.64,.24),bomb=((2.2,-.3,.9),(0,120,0)),**H)),(.84,K(rot=(1,-1,0),body=(0,-3,2),sq=1.03,hd=(0,1,-2),hR=(.40,-.58,.30))),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "roar" if 2<i<8 else "scowl"; d["bs"] = min(d["bs"],1.) if i<5 else 0.
        return D
    if an=="dazed": return [K(rot=(1.8*math.sin(w),0,0), x=.06, body=(3*math.sin(w-.2),-2+1.5*math.cos(w),0), sq=.93+.02*math.sin(2*w), hd=(8*math.sin(w-.8),2+4*math.cos(w-.6),9*math.cos(w-.8)), face="dazed", sway=.08*math.sin(w-1.4), wilt=.60+.06*math.sin(2*w-1.), hR=(.34,-.60,.10), hL=(.34,.60,.10), stars=1.2566*i/n) for i,w in enumerate(T)]
    return [K(z=.03+.012*math.cos(w), rot=(4+2.5*math.sin(w),-6-2*math.cos(w),0), x=.12, body=(4-2*math.sin(w),-6-3*math.cos(w),0), sq=.90+.03*math.sin(w), hd=(7+4*math.sin(w),-6-4*math.cos(w),8), face="hurt", sway=-.05-.14*math.cos(w), wilt=.42+.08*math.sin(w), hR=(.20,-.70,.62+.03*math.cos(w)), hL=(.20,.70,.56-.03*math.cos(w))) for w in T]
_b = animator(barrowed,frames_barrow,("windup",),spring,{"walk":1/20,"windup":.08,"attack":1/24,"throw":.04}); _bh = animator(barrowed,frames_barrow)
def pose_barrow(an, i, n): return (_bh if an in ("hurt","dazed") else _b)(an,i,n)
# --------------------------------------------------------------- on foot, half out of the soil
def sink(v, z0, R=.36):          # what is under ground stays inside the hole, so nothing peeps out in front of the mound
    b=v[:,2]<z0; r=np.hypot(v[b,0],v[b,1]); k=np.minimum(1,R/np.maximum(r,1e-6)); v[b,0]*=k; v[b,1]*=k; v[b,2]=z0
def clip(parts,z0=-.06):
    out=[]
    for g,m in parts:
        hv,hf=g.fin(); wv=xf(m,g.v)
        if wv[:,2].max()<=z0: continue          # wholly under ground
        neg=np.linalg.det(m[:3,:3])<0; q=Geo(xf(m,g.v),g.f[:, ::-1] if neg else g.f,g.m,g.st,g.ink,g.tc); h=xf(m,hv); [sink(e,z0) for e in (q.v,h)]; q._fin=(h,hf[:, ::-1] if neg else hf); out.append((q,np.eye(4)))
    return out
def hole(R,h,seed=0,burst=0.):          # burst: how high the clods fly
    r=np.random.RandomState(seed); g=[lathe([(R*1.45,-.02),(R*1.32,h*.35),(R*1.10,h),(R*.92,h*.8),(R*.86,.02)],"soil",34,.07,seed,3),lathe([(R*.95,.0),(0,.004)],"hole",24,0,ink=0)]
    for k in range(22): a=k*.2856+r.uniform(-.08,.08); q=R*r.uniform(.95,1.42); s=r.uniform(.045,.095); g.append(ball((s*1.2,s,s*.85),"soil",10,7,.16,k,.8).x((q*math.cos(a),q*math.sin(a),h*.75*(1.5-q/R)+.02),(0,0,k*30)))
    if burst:
        for k in range(16): a=k*2.4; q=R*r.uniform(.9,1.45); s=r.uniform(.03,.075)*min(1,burst/.4); g.append(ball((s*1.2,s,s*.9),"soil",9,6,.16,k,.8).x((q*math.cos(a),q*math.sin(a),burst*r.uniform(.25,1.)),(k*20,0,k*30)))
    return gsum(g)
HOLES={}
def footed(z=.42,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),face="scowl",sway=.1,wilt=0.,hR=(.42,-.62,-.02),hL=(.42,.62,-.02),stars=-1.,R=.60,h=.16,burst=0.,roots=1.):
    R,h,burst=round(R,2),round(h,2),round(burst*20)/20; key=(R,h,burst)
    if key not in HOLES: HOLES[key]=hole(R,h,3,burst)
    B=M((x,0,z),rot); up=upper(B,sq,hd,face,sway,wilt,hR,hL,None,stars if stars>=0 else None)
    up.append((lathe([(0,-.75),(.05,-.60),(.16,-.42),(.33,-.22),(.42,-.05),(.44,.05)],"root",22,.07,6,3),B))
    for k in range(7):
        if roots<=0: break
        a=k*.8976+.35; c,s=math.cos(a),math.sin(a); p=xf(B,[(.30*c,.30*s,-.14)])[0]; L=(.92+.10*(k%2))*roots; up.append((tube([p,(p[0]*.3+c*L*.55,p[1]*.3+s*L*.55,.30*roots+.03),(c*L*.88,s*L*.88,.13),(math.cos(a+.15)*L*1.12,math.sin(a+.15)*L*1.12,-.02)],[.110,.085,.055,.008],"root",9,5,1.,wobble=.14,seed=k),np.eye(4)))
    return clip(up)+[(HOLES[key],np.eye(4))]
RF = dict(z=.44, x=0., rot=(0.,0.,0.), sq=1., hd=(0.,0.,0.), face="scowl", sway=.10, wilt=0., hR=(.46,-.66,-.02), hL=(.46,.66,-.02), stars=-1., R=.60, h=.16, burst=0., roots=1.)
def frames_foot(an, n):
    T = [2*math.pi*i/n for i in range(n)]; K = lambda **kw: {**RF,**kw}
    if an=="idle":
        D = []
        for i,w in enumerate(T): b = breath(w); bl = BLINK.get(i,0.); D.append(K(z=.44+.016*b, sq=1+.042*b, rot=(1.2*math.sin(w-.4),.8*b,0), hd=(3*math.sin(w-.7),2*math.sin(w-.6),4*math.sin(w-1.)), sway=.10+.06*math.sin(w-1.2), wilt=.04*math.sin(w-.6), hR=(.46,-.66,-.02), hL=(.46,.66,-.02), face="shut" if bl>.8 else "half" if bl else "scowl"))
        return D
    UP = lambda **kw: K(hd=(0,-9,0),face="roar",sway=-.05,wilt=-.12,**kw)
    if an=="rise":            # the ground swells, two fists, then all of him at once, a hop too high, and he sits down in his hole
        D = shots([(0.,K(z=-1.50,wilt=.1,hR=(.30,-.30,.50),hL=(.30,.30,.50),R=.34,h=.05,burst=.1,roots=0.)),(.18,K(z=-1.36,wilt=.1,hR=(.30,-.34,.62),hL=(.30,.34,.62),R=.44,h=.20,burst=.40,roots=0.)),(.32,UP(z=-1.02,sq=.96,hR=(.30,-.52,1.20),hL=(.30,.52,1.20),R=.54,h=.22,burst=.70,roots=0.)),(.46,UP(z=-.66,sq=1.10,hR=(.32,-.64,.92),hL=(.32,.64,.92),h=.20,burst=1.0,roots=0.)),(.62,UP(z=.60,sq=1.17,rot=(0,-5,0),hR=(.30,-.76,.72),hL=(.30,.76,.72),h=.18,burst=1.35,roots=.80)),(.76,K(z=.37,sq=.86,rot=(0,3,0),face="roar",sway=.12,wilt=.15,hR=(.52,-.68,.05),hL=(.52,.68,.05),burst=.60)),(.90,K(z=.46,sq=1.04,burst=.15)),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "roar" if i<8 else "scowl"
        return D
    if an=="slam":            # shoots up out of the hole (he is under ground when the game starts this), then both fists down
        D = shots([(0.,UP(z=-.75,sq=1.12,hR=(.24,-.50,1.10),hL=(.24,.50,1.10),burst=.5,roots=0.)),(.10,UP(z=.05,sq=1.18,rot=(0,-5,0),hR=(.20,-.54,1.12),hL=(.20,.54,1.12),burst=1.1,roots=.45)),(.26,UP(z=.68,sq=1.13,rot=(0,-12,0),hR=(.12,-.52,1.18),hL=(.12,.52,1.18),burst=1.0,roots=.95)),(.42,K(z=.33,x=.11,sq=.76,rot=(0,19,0),hd=(0,-11,0),face="roar",sway=.35,wilt=.15,hR=(.76,-.36,-.12),hL=(.76,.36,-.12),burst=1.2)),(.56,K(z=.38,x=.10,sq=.90,rot=(0,14,0),hd=(0,-8,0),face="roar",sway=.2,wilt=.1,hR=(.74,-.38,-.06),hL=(.74,.38,-.06),burst=.75)),(.80,K(z=.47,x=.02,sq=1.05,rot=(0,-2,0),hR=(.52,-.60,.02),hL=(.52,.60,.02),burst=.2)),(1.,K())],n)
        for i,d in enumerate(D): d["face"] = "roar" if i<7 else "scowl"
        return D
    if an=="dazed": return [K(z=.36+.012*math.sin(2*w), rot=(8*math.sin(w),-3+2.5*math.cos(w),0), sq=.91+.02*math.sin(2*w+.5), hd=(13*math.sin(w-.7),2+5*math.cos(w-.5),10*math.cos(w-.7)), face="dazed", sway=.10*math.sin(w-1.3), wilt=.52+.06*math.sin(2*w-1.), hR=(.36,-.72,.0), hL=(.36,.72,.0), stars=1.2566*i/n) for i,w in enumerate(T)]
    return [K(z=.40+.015*math.cos(w), x=-.06-.02*math.cos(w), rot=(6+4*math.sin(w),-13-3*math.cos(w),0), sq=.89+.03*math.sin(w), hd=(8+4*math.sin(w),-8-4*math.cos(w),8), face="hurt", sway=-.32-.10*math.cos(w), wilt=.25+.08*math.sin(w), hR=(.22,-.76,.62+.03*math.cos(w)), hL=(.22,.76,.56-.03*math.cos(w))) for w in T]
_f = animator(footed,frames_foot,("rise",),spring,{"rise":.065,"slam":.04}); _fh = animator(footed,frames_foot)
def pose_foot(an, i, n): return (_fh if an in ("hurt","dazed") else _f)(an,i,n)
if __name__=="__main__":
    a=args(); who=a[0]; t=eval(a[2]) if len(a)>2 and a[1]=="test" else None; o=a[1].split(",") if len(a)==2 else None
    if who=="duke": render_char("duke",pose_barrow,[("idle",18,15),("walk",16,20),("windup",10,15),("attack",10,24),("throw",10,25),("dazed",16,15),("hurt",4,20)],560,650,490,.88,test=t,only=o)
    else: render_char("duke_foot",pose_foot,[("idle",18,15),("rise",10,20),("slam",10,25),("dazed",16,15),("hurt",4,20)],560,620,440,.85,test=t,only=o)
