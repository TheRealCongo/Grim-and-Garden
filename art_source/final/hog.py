"""Hog: a blind truffle hog drafted into the regiment. Bandaged eyes, broad snout, tusks of root."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world3 import *
setup(16); bank_w3(); extra3()
mat("hide","#b98474","#7f5353",var=.6,ns=4,hatch=.4,spots=("#8d5f58",5,.62)); mat("hidel","#d6a08c","#a06c66",var=.5,ns=4,hatch=.25); mat("snt","#d98f88","#a85f66",var=.45,ns=4,hatch=.15); mat("nost","#4e2430",hatch=0,edge=0); mat("brist","#5f434a","#41303a",var=.5); mat("hoof","#55444c","#392e38",var=.4); mat("tusk","#dccb9b","#a08a62",var=.5,ns=6,hatch=.35); mat("truf","#5d4650","#3d3038",var=.6,ns=9,hatch=.3)
mat("cloth3","#50607f","#333d59",var=.5,ns=4,hatch=.35,spots=("#7f9268",6,.655)); mat("trim3","#d9b04e","#a37c37",var=.45); mat("mouth","#5a2433",hatch=0,edge=0); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3)
BX,BY,BZ=.405,.300,.285
def body():
    f=lambda c:np.stack([c[:,0],c[:,1]*(1-.10*np.clip(-c[:,0],0,1)),c[:,2]*(1+.10*np.clip(c[:,0],0,1))],-1)
    g=[ball((BX,BY,BZ),"hide",28,18,.04,3,fn=f)]; r=np.random.RandomState(5)
    P_=lambda x,a,l=0.:arr([x,(BY+l)*math.sqrt(max(1-(x/BX)**2,0))*math.sin(a),(BZ+l)*math.sqrt(max(1-(x/BX)**2,0))*math.cos(a)*(1+.10*max(x/BX,0))])
    g.append(sheet(lambda U,V:(lerp(-.19,.17,U)+.012*np.sin(V*15),(BY+.020)*np.sqrt(1-(lerp(-.19,.17,U)/BX)**2)*np.sin(lerp(-1.45,1.45,V)),(BZ+.020)*np.sqrt(1-(lerp(-.19,.17,U)/BX)**2)*np.cos(lerp(-1.45,1.45,V))*(1+.05*(U-.3))),"cloth3",11,25,.020,1.))          # regimental blanket
    for x in (-.19,.17): g.append(tube([P_(x,a,.030) for a in np.linspace(-1.45,1.45,15)],.016,"trim3",7,2,.8))
    for s in (1,-1): g+=[tube([P_(x,s*1.45,.026) for x in np.linspace(-.19,.17,5)],.016,"trim3",7,2,.8),ball((.050,.014,.050),"belt",12,8,0,ink=.7).x(P_(-.01,s*.98,.030),(s*34,0,0)),ball((.032,.012,.022),"coat",10,7,0,ink=.4).x(P_(-.01,s*.96,.044),(s*34,0,0))]
    g+=[tube([P_(.02,a,.012) for a in np.linspace(1.4,4.9,11)],.018,"brsd",7,2,.8,flat=1.)]
    for x,a,s_ in ((.24,.35,.052),(.28,-.30,.040),(.25,.80,.036),(.22,-.75,.044)): g.append(ball((s_,s_*.95,s_*.8),"truf",10,8,.16,int(x*99)+60,.9).x(P_(x,a,.004)))       # truffles grow on it
    for k in range(9): x=lerp(.34,.20,k/4.) if k<5 else lerp(-.22,-.36,(k-5)/3.); p=P_(x,r.uniform(-.15,.15)); g.append(tube([p-Z(.01),p+arr([-.03,0,.05]),p+arr([-.075,0,.075])],[.020,.014,.002],"brist",6,2,.8))
    return gsum(g)
BODY=body()
def head(op,ear):
    g=[ball((.215,.215,.200),"hide",22,15,.04,5),lathe([(0,0),(.150,.0),(.140,.07),(.122,.14),(.118,.175),(0,.18)],"hidel",22,.03,2,2,ell=(.82,1.1)).x((.125,0,-.050),(0,98,0))]
    F=M((.308,0,-.076),(0,8,0)); g+=[ball((.036,.138,.104),"snt",20,12,.03,3).x(m=F)]+[ball((.014,.026,.036),"nost",9,7,0,ink=0).x(m=F@M((.032,s*.058,.004),(s*14,0,0))) for s in (1,-1)]+[tube([xf(F,[(.012,.120*math.cos(a),.088*math.sin(a)-.002)])[0]+arr([-.020,0,.012]) for a in (.7,1.2,1.6,2.0,2.5)],.012,"hidel",6,3,.7)]
    # the bandage, wound twice, one end loose
    for k,(z0,t_) in enumerate(((.088,.26),(.092,-.24))): g.append(sheet(lambda U,V:(.224*np.cos(V*6.2832)*np.sqrt(np.clip(1-((z0+(U-.5)*.074)/.26)**2,0,1))+.004*k,.224*np.sin(V*6.2832)*np.sqrt(np.clip(1-((z0+(U-.5)*.074)/.26)**2,0,1)),z0+(U-.5)*.074+t_*.224*np.sin(V*6.2832)*.8+.10*.224*np.cos(V*6.2832)),"lin",6,41,.016,1.))
    for s,R_,ph,zz in ((1,.046,.0,.128),(-1,.038,.8,.122)):          # somebody has painted eyes on it, so that he looks where he is going
        E=frame_z((.222*math.cos(s*.42),.222*math.sin(s*.42),zz),(math.cos(s*.42),math.sin(s*.42),.12),(0,0,1)); q=lambda x,y,E=E: xf(E,[(x,y,.004)])[0]
        g+=[tube([q(R_*math.cos(a+ph),R_*1.05*math.sin(a+ph)) for a in np.linspace(0,5.9,13)],.0062,"paint3",5,2,0.),ball((.013,.013,.006),"paint3",9,6,0,ink=0).x(q(-.004,-s*.006)),tube([q(R_*1.05,-s*R_*1.1),q(R_*1.35,0),q(R_*1.95,s*R_*1.2)],[.007,.008,.004],"paint3",5,3,0.)]
    g+=[tube([(-.10,.20,.07),(-.16,.27,.10),(-.21,.32,.04),(-.27,.33,.05)],[.026,.024,.022,.020],"lin",7,4,.8,flat=1.),ball((.030,.034,.030),"lin",9,7,.06).x((-.08,.205,.075))]
    for s in (1,-1):
        g.append(leaf(.20,.095,"hide",-.9+.5*ear,.5,.022,[.55,1.,.95,.6,.08],9,7,.03,2+s).x((-.02,s*.145,.150),(0,-34+30*ear,s*62)))
        g.append(tube([(.215,s*.118,-.115),(.250,s*.205,-.130),(.270,s*.248,-.070),(.262,s*.250,.015),(.290,s*.236,.070)],[.036,.034,.028,.020,.004],"tusk",9,4,1.,wobble=.12,seed=3)); g+=[tube([(.262,s*.246,-.080),(.295,s*.290,-.085),(.300,s*.312,-.058)],[.013,.009,.002],"tusk",6,2,.8),tube([(.266,s*.25,-.02),(.235,s*.290,.0),(.230,s*.300,.025)],[.010,.007,.002],"tusk",6,2,.7)]
    if op>.1: g+=[ball((.105,.100,.040),"hidel",14,9,.03,3).x((.185,0,-.150-.035*op),(0,20*op,0)),ball((.085,.080,.045*op),"mouth",12,8,0,ink=0).x((.205,0,-.150))]
    else: g.append(stroke([(.215,-.105,-.150),(.255,-.05,-.168),(.262,.0,-.170),(.255,.05,-.168),(.215,.105,-.150)],.007))
    return gsum(g+[stroke([(.06,s*.16,-.10),(.10,s*.165,-.12),(.12,s*.15,-.15)],.006) for s in (1,-1)])
mat("paint3","#7a2430",hatch=0,edge=0,var=.3); mat("lin","#cdb78f","#97806a",var=.6,ns=5,hatch=.35,spots=("#a8885c",6,.62))
_hd={}
def HEAD(o,e):
    k=(round(min(max(o,0),1)*4)/4,round(min(max(e,-.5),1.5)*8)/8)
    if k not in _hd: _hd[k]=head(*k)
    return _hd[k]
HOOF=gsum([lathe([(0,0),(.062,.0),(.066,.02),(.054,.062),(0,.066)],"hoof",13,.03,2),stroke([(.064,0,.004),(.058,0,.05)],.007,1)])
TAIL=gsum([tube([(.03,0,-.02),(-.035,.02,.035),(-.070,.06,.085),(-.075,.115,.10)],[.024,.018,.015,.013],"hidel",8,5,.9)]+[tube([(-.075,.112,.10),(-.095,.150+k*.012,.10+.035*(k-1)),(-.10+.02*k,.185+.015*k,.085+.065*(k-1))],[.018,.016,.002],"brist",6,3,.8) for k in range(3)])
STAR=gsum([ball(.034,"star",10,7,0,ink=.9)]+[tube([arr(d)*.02,arr(d)*.082],[.024,.002],"star",6,1,.8) for d in [(math.sqrt(1-z*z)*math.cos(k*2.4),math.sqrt(1-z*z)*math.sin(k*2.4),z) for k,z in [(k,1-2*(k+.5)/12) for k in range(12)]]])
DUST=[ball(1.,"clod",10,8,.18,k,.9) for k in range(3)]
FT0={(f,s):(0.,0.,0.) for f in (0,1) for s in (1,-1)}
def build(z=.405,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),hx_=(0,0,0),op=0,ear=0,feet=FT0,dust=-1.,stars=-1.,tl=(0.,0.,0.)):
    """feet: (0 front | 1 hind, side): forward, up, foot pitch"""
    w=1/math.sqrt(sq); B=M((x,0,z),rot); T=B@M(sc=(w,w,sq)); I=np.eye(4); H=B@M((.335+hx_[0],hx_[1],.045+hx_[2]),hd); out=[(BODY,T),(HEAD(op,ear),H),(TAIL,T@M((-.355,.0,.150),tl))]
    out.append((tube([xf(B,[(.18,0,.02)])[0],xf(H,[(-.04,0,-.01)])[0]],[.225,.205],"hide",18,2,1.),I))
    for f in (0,1):
        for s in (1,-1):
            a,u,p=feet.get((f,s),(0,0,0)); hp=xf(T,[((.225 if f==0 else -.235),s*.165,-.10)])[0]; ft=arr([(.235 if f==0 else -.245)+a,s*.175,u]); R=M(ft,(0,p,0)); an=xf(R,[(0,0,.055)])[0]; k=ik(hp,an,.13,.13,((-1 if f==0 else 1),0,.2)); out+=[(tube([hp,k,an],[.110 if f else .098,.078,.056],"hide",11,4,1.),I),(HOOF,R)]
    if dust>=0:
        r=np.random.RandomState(4)
        for k in range(9): q=r.uniform(.4,1.); s=r.uniform(.018,.040)*max(.02,1.1-dust*r.uniform(.9,1.1)); out.append((DUST[k%3],M((.24-lerp(.12,.52,dust)*q,(-1)**k*r.uniform(.08,.30),.03+lerp(.08,.26,dust)*r.uniform(.2,1.)),(k*30,k*20,k*50),s)))
    if stars>=0:
        for k in range(4): a=stars+k*1.571; out.append((STAR,M((x+.33+.26*math.cos(a),.26*math.sin(a),.80+.035*math.sin(a*2)))))
    G=M(sc=(1.06,1.06,1.06)); return [(g,G@m) for g,m in out]
REST = dict(z=.405, x=0., rot=(0.,0.,0.), sq=1., hd=(0.,8.,0.), hx_=(0.,0.,0.), op=0., ear=0., feet=FT0, dust=-1., stars=-1., tl=(0.,0.,0.))
def breath(w): return math.sin(w-.35*math.sin(w))
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else None
def K(**kw): return {**REST, **kw}
def cl(v,a): return float(np.clip(v,-a,a))
def F_(**kw): return {(f,s): kw.get("fh"[f]+("l" if s>0 else "r"),(0.,0.,0.)) for f in (0,1) for s in (1,-1)}
def spring(D, dt, loop):          # ears flap, tail whips, the heavy head nods late
    a = lag(D,lambda d:d["rot"][1]+90*d["x"],dt,2.8,.22,loop); c = lag(D,lambda d:d["z"]-.004*d["hd"][1]+d["hx_"][2],dt,3.4,.18,loop); e = lag(D,lambda d:d["hd"][2]+d["rot"][2],dt,2.6,.25,loop)
    for d,x,z,y in zip(D,a,c,e): d["ear"] = d["ear"]-9*cl(z,.09); d["hd"] = (d["hd"][0]-.25*cl(y,12),d["hd"][1]-.5*cl(x,14),d["hd"][2]); d["tl"] = (0.,-1.2*cl(x,16)+220*cl(z,.12),-1.*cl(y,22))
    if not loop: ease_out(D,"tl",(0.,0.,0.),3)
def gallop(w, L=.17, up=.13):
    ft = {}
    for f in (0,1):
        for q in (1,-1): p = w+(0 if f==0 else math.pi*.86)+(0 if q>0 else .55); u = max(0,math.sin(p)); ft[(f,q)] = (L*math.cos(p),up*u,-34*u*(1 if f==0 else -.6)+22*max(0,-math.cos(p))*min(1,u*4))
    return ft
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="idle": return [K(z=.405+.006*breath(w), sq=1+.04*breath(w), hd=(2*math.sin(w-.8),8+3*breath(w)-3*max(0,math.sin(6*w))*(math.sin(w)>0),14*math.sin(w-.3)), hx_=(.012*max(0,math.sin(6*w))*(math.sin(w)>0),0,.010*breath(w)), ear=.25+.25*math.sin(w-1.), tl=(0,0,14*math.sin(2*w))) for w in T]          # sniffs from side to side
    if an=="walk": return [K(z=.400+.050*(.5-.5*math.cos(w+1.)), rot=(0,7*math.sin(w+.5),2*math.sin(w)), sq=.955+.09*(.5-.5*math.cos(w+.8)), hd=(0,10-8*math.sin(w+.6),4*math.cos(w)), ear=.3, feet=gallop(w)) for w in T]
    WE = K(z=.365, x=-.07, rot=(0,10,0), sq=.92, hd=(0,26,0), hx_=(0,0,-.05), op=1., ear=1.)
    if an=="windup":          # head down at once, then one hoof scrapes the ground twice
        D = shots([(0.,K()),(.12,K(z=.425,sq=1.05,rot=(0,-5,0),hd=(0,-10,0),ear=-.2)),(.38,{**WE,"z":.35,"x":-.09,"sq":.87,"rot":(0,13,0),"hd":(0,32,0)}),(.56,WE),(1.,WE)],n)
        for i,d in enumerate(D):
            u = (i+1)/n; j = shiver(i,n,.5,.006); d["x"] += j
            if u>.3: q = 2*math.pi*(u-.3)/.35; d["feet"] = F_(fr=(-.03+.12*math.cos(q),.11*max(0,math.sin(q)),-28*max(0,math.sin(q))+16*max(0,-math.cos(q)))); d["rot"] = (2*math.sin(q),d["rot"][1],0); d["dust"] = ((u-.45)/.35)%1. if u>.45 else -1.
        return D
    if an=="attack":          # a loop: flat gallop, snout to the ground, the tusks hook upwards at every leap
        return [K(z=.395+.055*(.5-.5*math.cos(w+1.)), x=.05, rot=(0,5+8*math.sin(w+.5),1.5*math.sin(w)), sq=.95+.11*(.5-.5*math.cos(w+.8)), hd=(0,17-13*math.sin(w+.2),4*math.sin(w)), hx_=(.05,0,-.035+.045*math.sin(w+.2)), op=1., ear=.6, feet=gallop(w,.22,.15)) for w in T]
    if an=="dazed": return [K(z=.345+.008*math.sin(2*w), rot=(5*math.sin(w),4+1.5*math.cos(w),0), sq=.92+.02*math.sin(2*w), hd=(10*math.sin(w-.7),14+3*math.cos(w-.5),12*math.cos(w-.7)), hx_=(0,0,-.05), op=1., ear=1.+.3*math.sin(2*w-1.), feet=F_(fl=(.09,0,0),fr=(.07,0,0),hl=(-.07,0,0),hr=(-.09,0,0)), stars=1.571*i/n, tl=(0,0,8*math.sin(w-1.))) for i,w in enumerate(T)]
    return [K(z=.42+.012*math.cos(w), x=-.06-.02*math.cos(w), rot=(8+4*math.sin(w),-12-3*math.cos(w),0), sq=.90+.03*math.sin(w), hd=(-12-5*math.sin(w),-16-3*math.cos(w),-14), hx_=(-.03,0,.03), op=1., ear=-.2+.4*math.sin(w), feet=F_(fl=(.06,.13+.02*math.sin(w),-30),fr=(.03,.05,-10)), tl=(0,20*math.sin(w),0)) for w in T]
_p = animator(build,frames,("windup",),spring,{"walk":1/22,"windup":.065,"attack":1/24}); _h = animator(build,frames)
def pose(an, i, n): return (_h if an in ("hurt","dazed") else _p)(an,i,n)
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,22),("windup",10,15),("attack",10,24),("dazed",16,15),("hurt",4,20)]; a = args()
    render_char("hog", pose, A, 430,390,265,.46, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
