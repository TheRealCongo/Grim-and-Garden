import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("head","#dba53e","#a86a34",var=.55); mat("fuzz","#5e4054","#3d2a3b",var=.6,ns=9); mat("yel","#e0ae45","#b07a36",var=.5); mat("berry","#84498a","#532c62",var=.6,ns=5,gloss=.55); mat("berry2","#a2496f","#662a50",var=.6,ns=5,gloss=.55)
mat("wing","#e4dfc8","#b9c0ac",var=.55,ns=5,hatch=.12,edge=.15); mat("leg","#6b4436","#432c2c"); mat("eye","#e9c9c9","#cf8f9c",var=.6,hatch=0,edge=.35,flatlit=.5); mat("lid","#a06a86","#7c4a6c"); flat("pupil","#1a1115"); mat("mouth","#4a1a2a",hatch=0,edge=0); mat("sting","#3f2d30","#2b2024",gloss=.5); mat("leaf","#8aa050","#5f7c3b",spots=("#8a6538",7.,.60)); mat("drip","#b8406a",emit=.2,hatch=0,gloss=.5)
r=np.random.RandomState(2)
head=[ball((.155,.165,.145),"head",20,14,.04,2), ball((.07,.085,.05),"head",12,8,.04,3,.8).x((.115,0,-.075))]
def eyes(k):
    g=[]
    for s in (1,-1):
        c=arr([.085,s*.088,.040]); d=(1,s*.45,.18); g.append(eyeball(c,d,.088,.24 if k!="ouch" else .14)); 
        if k!="ouch": g.append(lidcap(c,d,.088,s*(-12 if k=="drunk" else 22),(.55 if s>0 else .42) if k=="drunk" else .34,"lid"))
    if k=="mad": g.append(maw(lambda y,z,l:arr([.182+l-abs(y)*.35,y,z]),.055,lambda t:-.062-.01*t*t,lambda t:-.105+.03*t*t,nt=3,nb=0,L=.03,tw=.012,teeth="eye"))
    else: g.append(stroke([(.186-abs(y)*.4,y,-.080+.012*math.sin(y*70)) for y in np.linspace(-.055,.055,8)],.007))
    return gsum(g)
EY={k:eyes(k) for k in ("drunk","mad","ouch")}
for s in (1,-1): head.append(tube([(.05,s*.05,.12),(.10,s*.10,.25),(.19,s*.15,.27),(.24,s*.17,.21)],[.014,.013,.012,.016],"leg",7,4,.9)); head.append(tube([(.17,s*.03,-.10),(.21,s*.045,-.13),(.20,s*.01,-.155)],[.016,.013,.003],"leg",7,3,.7))
head=gsum(head)
thor=[ball((.145,.150,.145),"fuzz",20,14,.05,4)]
for k in range(46): a=k*2.4; z=1-2*(k+.5)/46; q=math.sqrt(1-z*z); d=arr([q*math.cos(a),q*math.sin(a),z]); b=d*.135; thor.append(tube([b,b+d*.045+arr([-.018,0,.004])],[.018,.002],"fuzz" if d[0]<.35 else "yel",5,1,.45))
thor=gsum(thor)
def abd():
    g=[]; n=0      # a bunch of over-ripe berries tapering to the sting, along -X
    for x,R,k in ((-.03,.085,6),(-.12,.135,9),(-.22,.135,9),(-.31,.095,7),(-.385,.045,4)):
        for j in range(k): a=j*2*math.pi/k+n*.5; s=r.uniform(.058,.076)*(.8 if R<.05 else 1); g.append(ball(s,("berry","berry","berry2")[(n+j)%3],12,9,.05,n*9+j,.8).x((x+r.uniform(-.012,.012),R*math.cos(a),R*math.sin(a))))
        n+=1
    g+=[ball((.17,.11,.11),"berry",12,8,0,ink=0).x((-.2,0,0)), tube([(-.40,0,.0),(-.48,0,-.01),(-.575,0,-.03)],[.032,.020,.002],"sting",8,3,.9), tube([(-.16,-.12,-.14),(-.16,-.12,-.20)],[.012,.018],"drip",7,1,.7), leaf(.11,.04,"leaf",.3,.4,.010,nu=8,nv=5).x((-.03,.03,.10),(0,-20,120)), leaf(.10,.036,"leaf",.3,.4,.010,nu=8,nv=5).x((-.03,-.03,.10),(0,-20,-130)), tube([(.02,0,0),(-.04,0,0)],[.05,.06],"yel",10,1,.9)]
    return gsum(g)
ABD=abd()
def wing(L,W):
    g=[leaf(L,W,"wing",-.10,.10,.008,[.12,.42,.72,.95,1.05,.98,.70,.12],15,7)]
    for e in (-.55,-.1,.45): g.append(stroke([(L*u,W*e*np.interp(u,[0,.4,.8,1],[.1,.7,1,.6]),-.10*u*u*L+.008) for u in np.linspace(.03,.88,6)],.0045))
    g.append(stroke([(L*.55,-W*.5,.004),(L*.62,0,.002),(L*.55,W*.45,.004)],.0035)); return gsum(g)
W1,W2=wing(.52,.125),wing(.36,.095)
def build(p=(0,0,.62),rot=(0,0,0),flap=0.,ab=(0,0),hd=(0,0,0),eye="drunk",sq=1.,legs=0.,sway=0.):
    B=M(p,rot,(sq,1/math.sqrt(sq),1/math.sqrt(sq))); out=[(thor,B),(head,B@M((.20,0,.035),hd)),(EY[eye],B@M((.20,0,.035),hd)),(ABD,B@M((-.12,0,-.01),(0,-38+ab[0],ab[1])))]
    for s in (1,-1):
        for g,x,z,a in ((W1,-.01,.115,0),(W2,-.07,.10,-14)): m=B@M((x,s*.07,z))@M(rot=(0,0,s*(118+(14 if g is W2 else 0))))@M(rot=(s*0,-(flap+a),0))@M(rot=(s*-18,0,0)); out.append((g,m))
        for k,x in enumerate((.07,.0,-.06)):
            b=xf(B,[(x,s*.10,-.08)])[0]; j=.04*math.sin(sway+k*1.7+s); out.append((tube([b,b+arr([.05-.03*k,s*.09,-.05]),b+arr([.03-.05*k+j,s*.10,-.16]),b+arr([.05-.06*k+j*1.6+.10*legs,s*.07,-.23+.06*legs])],[.020,.016,.012,.004],"leg",7,4,.85),np.eye(4)))
    return out
REST = dict(p=(.0,.05,.62), rot=(10.,0.,0.), flap=62., ab=(9.,0.), hd=(-9.,0.,6.), eye="drunk", sq=1., legs=0., sway=0.)
def K(**kw): return {**REST, **kw}
BEAT = lambda t: 17+45*math.cos(t)          # wings
def spring(D, dt, loop):          # the heavy berry sack swings under the body
    a = lag(D,lambda d:d["rot"][1]+150*d["p"][0],dt,2.6,.22,loop); b = lag(D,lambda d:d["p"][2],dt,3.4,.25,loop); c = lag(D,lambda d:d["rot"][0]+120*d["p"][1],dt,2.6,.25,loop)
    for d,x,z,y in zip(D,a,b,c): d["ab"] = (d["ab"][0]+float(np.clip(-.55*x-110*z,-22,24)),d["ab"][1]+float(np.clip(.45*y,-16,16)))
    if not loop: ease_out(D,"ab",REST["ab"],3)
def frames(an, n):
    if an=="fly":            # a drunken figure of eight, five wing beats per round
        return [K(p=(.03*s,.05*c,.62+.05*math.sin(2*w)+.02*s), rot=(10*c,8*s,5*s), flap=BEAT(5*w), hd=(-9*math.cos(w-.5),6*math.sin(w-.5),6*math.cos(w-.8)), ab=(4*c,6*s), sq=1+.03*math.sin(2*w), sway=w) for w,s,c in ((2*math.pi*i/n,math.sin(2*math.pi*i/n),math.cos(2*math.pi*i/n)) for i in range(n))]
    W = K(p=(-.17,0.,.80), rot=(0.,-39.,0.), ab=(-55.,0.), hd=(0.,37.,0.), eye="mad", sq=.88, legs=.8, sway=1.)
    if an=="windup":
        D = shots([(0.,K()),(.14,K(p=(.04,.03,.57),rot=(4,10,0),ab=(6,0),eye="mad")),(.45,{**W,"p":(-.21,0.,.85),"rot":(0.,-45.,0.),"ab":(-62.,0.),"sq":.85}),(.62,W),(1.,W)],n)
        for i,d in enumerate(D): j = shiver(i,n,.5,.010); d["p"] = (d["p"][0],d["p"][1]+j,d["p"][2]); d["flap"] = BEAT(2*math.pi*(i+1)/2.6)*.8
        return D
    if an=="attack":          # sting first
        D = shots([(0.,W),(.16,K(p=(.02,0.,.70),rot=(0,2,0),ab=(-70,0),hd=(0,0,0),eye="mad",sq=1.10,legs=1.)),(.34,K(p=(.15,0.,.57),rot=(0,26,0),ab=(-82,0),hd=(0,-14,0),eye="mad",sq=1.24,legs=1.3,sway=2.)),(.52,K(p=(.22,0.,.48),rot=(0,21,0),ab=(-93,0),hd=(0,-14,0),eye="mad",sq=1.02,legs=1.2,sway=2.)),(.70,K(p=(.13,.01,.53),rot=(2,8,0),ab=(-50,0),hd=(-2,-4,0),eye="mad",sq=.95,legs=.6,sway=1.)),(1.,K())],n)
        for i,d in enumerate(D): d["flap"] = lerp(BEAT(2*math.pi*(i+1)/2.6+1.),62.,max(0,(i-6)/3)); d["eye"] = "mad" if i<8 else "drunk"
        return D
    return [K(p=(-.10-.02*c,.03+.02*s,.66+.02*c),rot=(26+8*s,-30-6*c,12),flap=lerp(70,-10,.5-.5*math.cos(w)),ab=(26+6*c,16*c),hd=(18-6*s,-20,-14),eye="ouch",sq=.88+.05*s,legs=1.,sway=4+w) for w,s,c in ((2*math.pi*i/n,math.sin(2*math.pi*i/n),math.cos(2*math.pi*i/n)) for i in range(n))]
_p = animator(build,frames,spring=spring,dts={"fly":1/24,"windup":.035,"attack":.02}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an=="hurt" else _p)(an,i,n)
A = [("fly",16,24),("windup",10,29),("attack",10,50),("hurt",4,20)]; a = args()
render_char("wasp", pose, A, 460,400,300,.20, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
