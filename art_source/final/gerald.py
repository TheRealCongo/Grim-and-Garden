"""Gerald, a turnip who wants no part in this: bowler hat, folding stool, cup of tea. The turnip's own parts, paler and rounder."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turnip as tn
from turnip import *
mat("body","#f3e9cb","#d6cda4",var=.35,grad=("#bd7ba6",.40,.485),ns=4.5,hf=12,hatch=.22); mat("lid","#85517e","#694066",var=.4); mat("limb","#bd7ba6","#955c86",var=.45); mat("eye","#fbf4d8","#e2cf98",hatch=0,edge=.35,flatlit=.6)
mat("felt","#5d4763","#3d2f4a",var=.45,ns=5,hatch=.3,gloss=.15); mat("bandh","#b07c4a","#815538",var=.4); mat("china","#f4efe0","#cfc8b6",hatch=.12,gloss=.5); mat("blue","#6f93b5","#4d6d90",hatch=0); mat("tea","#d99a4c","#b87436",hatch=0,gloss=.6,edge=.35); mat("canvas","#b9573f","#873a34",var=.5,ns=5); mat("woodg","#b98555","#83593a",ns=9); mat("plast","#e8c49a","#c49a72",hatch=0); mat("steam","#f3ecdc","#d8cdbf",hatch=0,edge=.2)
def rnd(v): k=1+.13*np.exp(-((v[:,2]-.33)/.22)**2); v[:,0]*=k; v[:,1]*=k; return v
BODY=body.d(rnd) if hasattr(body,"d") else body
fq=lambda y,z,l=0.: (lambda p: arr([p[0]*(1+.13*math.exp(-((z-.33)/.22)**2)),p[1],p[2]]))(fp(y,z,l))
_g={}
def face(k):
    if k in _g: return _g[k]
    g=[]; cl_={"calm":.37,"half":.66,"shut":1.,"stare":.30,"oh":.10,"side":.37,"dead":1.}
    for s in (1,-1):
        c=fq(s*.135,.440,-.022); d=(1,s*.20,.20); q=cl_[k]
        if k=="dead" and s<0: q=.22          # the eye that gives him away
        look={"side":(1,-.75,.10),"calm":(1,-.22,.02),"half":(1,-.22,.02),"dead":(1,.25,.35)}.get(k,d)
        if q>=1:          # a closed lid lies flat on the turnip; a ball there would stare
            g+=[ball((.100,.112,.030),"lid",18,8,0,ink=0).x(m=frame_z(c+arr((.046,0,.0)),(1,s*.34,.10))),stroke([fq(s*.135+y,.418+3.2*y*y,.030) for y in np.linspace(-.095,.095,9)],.011)]+[stroke([fq(s*.135+y,.418+3.2*y*y,.030),fq(s*.135+y*1.25,.395+3.2*y*y,.026)],.007) for y in (-.06,0,.06)]
        else: g.append(eyeball(c,look,.112,.27 if k!="oh" else .18)); g.append(lidcap(c,d,.114,0,q,"lid",1.1))
        b=.028 if (k=="stare" and s>0) else .05 if k=="oh" else 0.; g.append(tube([fq(s*.055,.575+b,.012),fq(s*.135,.592+b*1.2,.014),fq(s*.215,.572+b*.6,.006)],[.010,.017,.006],"lid",7,3,.8))
    if k=="oh": g.append(ball((.012,.032,.030),"mouth",12,8,0,ink=.7).x(fq(0,.285,.0)))
    else: g+=[stroke([fq(y,(.272-1.2*y*y) if k=="stare" else (.262+3.6*y*y+.10*y),.006) for y in np.linspace(-.085,.085,9)],.0095)]+([stroke([fq(.098,.286,.005),fq(.104,.312,.005)],.007)] if k!="stare" else [])
    _g[k]=gsum(g); return _g[k]
def hatg():
    g=[lathe([(.212,.0),(.216,.08),(.206,.17),(.160,.240),(.08,.272),(0,.278)],"felt",28,.012,3,3),lathe([(.222,.012),(.228,.016),(.229,.074),(.220,.078)],"bandh",28,.008),lathe([(0,.012),(.21,.012)],"felt",20,0,ink=0)]
    def brim(U,V): a=V*6.2832; r=lerp(.200,.350,U); return r*np.cos(a)*.94,r*np.sin(a),.004+.115*U*U*np.abs(np.sin(a))**2.-.022*U*(1-np.abs(np.sin(a)))
    g+=[sheet(brim,"felt",7,49,.024,1.),tube([(.225,-.02,.05),(.235,.02,.085),(.232,.0,.03)],[.018,.022,.010],"bandh",7,2,.7)]
    f=lambda a,z:(lambda r:arr((r*math.cos(a),r*math.sin(a),z)))(np.interp(z,[.08,.17,.24],[.218,.208,.164])+.004)          # on the crown
    for u,v in ((1,1),(1,-1)): g.append(tube([f(.62+u*q*.26,.165+v*q*.052) for q in np.linspace(-1,1,7)],.030,"plast",8,3,.7,flat=.35))
    return gsum(g)
HAT=hatg()
def lv(sw,wl):          # what little crop he has left hangs out under the brim
    k=(round(sw,2),round(wl,2))
    if k in tn._lv.setdefault("g",{}): return tn._lv["g"][k]
    g=[]
    for j,(az,L,W,m) in enumerate(((128,.30,.095,"leaf"),(178,.36,.10,"leafd"),(232,.31,.095,"leaf"))):
        a=math.radians(az); d=arr([math.cos(a)*.95-.5*sw,math.sin(a),.10-wl]); d/=np.linalg.norm(d); y=np.cross((0,0,1),d); y/=np.linalg.norm(y); m4=np.eye(4); m4[:3,0]=d; m4[:3,1]=y; m4[:3,2]=np.cross(d,y); m4[:3,3]=(.13*math.cos(a),.13*math.sin(a),.655)
        g.append((leaf(L,W,m,-1.5-wl,.3,.014,[.12,.35,.6,.95,.85,1.05,.8,.5,.05],15,7,.2,j)+stroke([(L*u,0,(-1.5-wl)*u*u*L+.012) for u in np.linspace(.02,.85,6)],.008,3,"stem")).x(m=m4))
    tn._lv["g"][k]=gsum(g); return tn._lv["g"][k]
CUP=gsum([lathe([(0,.0),(.040,.0),(.044,.012),(.036,.020),(.066,.055),(.080,.100),(.082,.118),(.072,.116),(.066,.085),(0,.08)],"china",20,.006,2,3),lathe([(.0745,.074),(.0815,.078),(.0845,.094),(.0815,.098)],"blue",20,.004,ink=0),tube([(0,.076,.100),(0,.122,.098),(0,.126,.060),(0,.066,.045)],.012,"china",7,4,.8)])
TEA=ball((.071,.071,.008),"tea",16,6,0,ink=0).x((0,0,.104)); SAUC=lathe([(0,.0),(.05,.0),(.115,.020),(.118,.028),(.05,.012),(0,.012)],"china",20,.006,2,2)
CLAWR=CLAW
mat("cxg","#cfa24a","#93692f",var=.45,ns=6,gloss=.65,hatch=.25,spots=("#7d8a55",9,.70)); mat("cxr","#a03a44","#6c2530",hatch=0,gloss=.8); mat("cxi","#5c4552","#3f2f3b",var=.4)
def crucifix():
    """At the origin, upright along Z, front towards +X; .66 wide, 1.10 high. Much too ornate for somebody who wants no part in this."""
    g=[box((.050,.105,.90),"cxg",.018,.004,1).x((0,0,-.02)),box((.050,.50,.105),"cxg",.018,.004,2).x((0,0,.150)),box((.030,.052,.80),"cxi",.008,ink=.5).x((.018,0,-.02)),box((.030,.42,.052),"cxi",.008,ink=.5).x((.018,0,.150))]
    ends=[((0,0,.430),(0,0,1)),((0,.255,.150),(0,1,0)),((0,-.255,.150),(0,-1,0))]
    for p_,d in ends:          # each arm ends in three buds
        d=arr(d); o=np.cross((1,0,0),d); p_=arr(p_); g+=[ball((.036,.046,.046),"cxg",12,9,.02).x(p_+d*.048)]+[ball((.032,.040,.040),"cxg",12,9,.02).x(p_+o*q*.066-d*.002) for q in (1,-1)]+[ball((.012,.016,.016),"cxr",8,6,0,ink=.5).x(p_+d*.048+arr((.034,0,0)))]
    a=np.linspace(0,2*math.pi,20,endpoint=False); g.append(tube([(.0,.125*math.cos(q),.150+.125*math.sin(q)) for q in a],.017,"cxg",8,1,.9,closed=True))
    g+=[tube([(.0,.110*math.cos(q),.150+.110*math.sin(q)),(.0,.180*math.cos(q),.150+.180*math.sin(q))],[.016,.004],"cxg",6,1,.8) for q in (math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4)]
    g+=[lathe([(0,0),(.050,0),(.052,.012),(.036,.026),(0,.028)],"cxg",16,.02).x((.026,0,.150),(0,90,0)),ball((.022,.034,.034),"cxr",12,9,0,ink=.8).x((.056,0,.150))]
    # bones and a skull at the foot, as there should be
    g+=[tube([(.034,s*.062,-.325),(.040,-s*.062,-.245)],[.015,.013],"cxg",7,2,.8) for s in (1,-1)]+[ball((.034,.046,.042),"cxg",13,10,.03,ink=.9).x((.044,0,-.262)),box((.036,.046,.030),"cxg",.010,ink=.8).x((.040,0,-.302))]+[ball((.010,.013,.014),"inkline",8,6,0,ink=0).x((.072,s*.018,-.264)) for s in (1,-1)]
    g+=[ball((.040,.070,.040),"cxg",12,9,.02).x((0,0,-.475)),ball((.030,.036,.030),"cxg",10,8,.02).x((0,0,-.522))]
    return gsum(g)
CROSS=crucifix()
def stool(f):
    """f 0 open, 1 folded flat; seat along Y, folds along X"""
    k=round(f*12)/12; key=("st",k)
    if key in _g: return _g[key]
    hw=lerp(.215,.030,k); H=lerp(.250,.330,k); g=[]
    for y in (.15,-.15): g+=[tube([(-hw*1.12,y,0),(0,y*(1.0),H*.5),(hw,y,H)],.019,"woodg",8,3,1.),tube([(hw*1.12,y*.86,0),(0,y*.86,H*.5),(-hw,y*.86,H)],.019,"woodg",8,3,1.)]+[ball(.016,"iron",7,5,0,ink=.7).x((0,y*1.10,H*.5))]
    g+=[tube([(s*hw,-.19,H),(s*hw,.19,H)],.021,"woodg",8,1,1.) for s in (1,-1)]
    def seat(U,V): x=lerp(-hw,hw,U)*1.05; return x,lerp(-.165,.165,V),H+.012-(.045+.05*k)*(1-(2*U-1)**2)
    g.append(sheet(seat,"canvas",13,9,.022,1.)); _g[key]=gsum(g).x(rot=(0,0,90)); return _g[key]
STEAM=[tube([(0,.0,0),(0,.030*s,.06),(0,-.026*s,.13),(0,.024*s,.20),(0,-.006*s,.26)],[.004,.017,.017,.013,.002],"steam",7,4,0.) for s in (1,-1)]
SIT=((.40,.21,.02,1.),(.43,-.19,.02,1.))          # two legs, two arms: anything with more looks like it wants something from you
STAND=((.07,.15,0.,1.),(.07,-.15,0.,1.))
CG=(.30,-.50,.0)
REST=dict(z=.255,sq=1.,lean=(0.,0.,0.),xy=(-.02,0.),feet=SIT,face="calm",hat=(0.,0.,0.),hr=(0.,-6.,4.),R=(.40,-.36,.54),L=(.38,.32,.40),cup=1.,ct=(0.,0.),stl=(0.,0.,0.,0.,0.,0.),fold=0.,sway=0.,wilt=0.,steam=-1.,blobs=-1.,bare=0.,hatfree=None,cx=None)
def build(z,sq,lean,xy,feet,face,hat,hr,R,L,cup,ct,stl,fold,sway,wilt,steam,blobs,bare,hatfree,cx):
    """hat: offset on the head; R holds the cup, L the saucer; cup 1 in the hand, 0 on the ground; stl: stool x y z and turns"""
    w=1/math.sqrt(sq); B=M((xy[0]+.03,xy[1],z),arr(lean)+arr((0,-6,0)),(w,w,sq)); I=np.eye(4); out=[(BODY,B),(globals()["face"](face),B),(lv(cl(sway,.5),cl(wilt,.35)),B),(HAT,B@M((-.015+hat[0],hat[1],.628+hat[2]),hr) if hatfree is None else M(hatfree[0],hatfree[1]))]+([] if bare else [(stool(fold),M(stl[:3],stl[3:]))])
    if cx is not None: out.append((CROSS,M(cx[0],cx[1],cx[2])))
    for k,s in enumerate((1,-1)):
        f=feet[k]; h=xf(B,[(.13,s*.13,.10)])[0]; g=arr(f[:3]); o=arr([.94,s*.34,0]); kn=h*.45+g*.55+arr([.05,s*.05,.09])*f[3]; tip=g+o*.13+arr([0,0,.035])
        out.append((tube([h,h*.5+kn*.5+arr([0,0,.02]),kn,g*.65+kn*.35,g+arr([0,0,.022]),g+o*.07+arr([0,0,.012]),tip],[.046,.044,.041,.034,.032,.026,.004],"limb",9,3,1.,wobble=.12,seed=k),I))
    for s,H_ in ((1,L),(-1,R)):
        sh=xf(B,[(.05,s*.35,.38)])[0]; h=xf(B,[H_])[0] if False else arr(H_)+arr((xy[0],xy[1],0)); d=h-sh; dd=arr([d[0],d[1],d[2]*.3]); hm=frame_z(h,dd)@M(rot=(0,-90,0)); out.append((CLAWR,hm)); e=(sh+h)/2+arr([-.03,s*.08,-.07]); out.append((tube([sh,e,h],[.044,.037,.032],"limb",9,5,1.,wobble=.12,seed=9+s),I))
    if bare: return out          # neither stool nor tea: this is serious
    if cup>.5: C=M(arr(R)+arr((xy[0]+.075,xy[1]+.02,-.035)),(ct[0],ct[1],0))
    else: C=M(CG)
    C=C@M(sc=1.32); out.append((CUP,C)); 
    if blobs<0: out.append((TEA,C))
    if fold<.3 and cup>.5 and blobs<0: out.append((SAUC,M(arr(L)+arr((xy[0]+.04,xy[1]-.01,.045)),(0,0,0),1.2 if False else (1.2,1.2,1.2))))
    if steam>=0:
        for k,(s,ph) in enumerate(((0,0.),(1,.5))): q=(steam+ph)%1; z_=max(.05,math.sin(q*math.pi)); out.append((STEAM[s],C@M((.0,.030-.060*k,.125+.07*q),(0,0,0),(z_,z_,z_))))
    if blobs>=0:          # the tea keeps him company above the cup
        W=blobs*2*math.pi
        out.append((lathe([(0,-.030),(.045,-.026),(.070,-.004),(.072,.010),(.050,.014),(0,.012)],"tea",18,.03,2,2,ink=.7),C@M((.004*math.sin(W),0,.205+.012*math.sin(W-.5)),(7*math.sin(W),6*math.cos(W),0))))          # it has kept the shape of the cup
        for k,(x,y,h,r) in enumerate(((.075,.045,.285,.017),(-.070,-.030,.315,.014),(.020,-.075,.365,.011),(-.030,.070,.400,.009))): out.append((ball((r,r,r*(1.1+.2*math.sin(W+k*1.7))),"tea",10,8,.03,k,.7),C@M((x+.010*math.sin(W+k),y,h+.022*math.sin(W+k*1.3)))))
    return out
def cl(v,a): return float(np.clip(v,-a,a))
def K(**kw): return {**REST,**kw}
def spring(D,dt,loop):
    a=lag(D,lambda d:d["lean"][1]+90*d["xy"][0],dt,3.2,.22,loop); b=lag(D,lambda d:d["z"]+.6*d["sq"],dt,3.6,.22,loop)
    for d,x,z in zip(D,a,b): d["sway"]+=cl(x*.02,.5); d["wilt"]+=cl(z*2.6,.35); d["hr"]=(d["hr"][0],d["hr"][1]-.25*cl(x,20),d["hr"][2]); d["hat"]=(d["hat"][0],d["hat"][1],d["hat"][2]+max(0,-.35*cl(z,.15)))
def breath(w): return math.sin(w-.35*math.sin(w))
def frames(an,n):
    T=[2*math.pi*i/n for i in range(n)]
    if an=="idle":
        return [K(sq=1+.035*breath(w),lean=(.8*math.sin(w),1.*breath(w),0),R=(.40,-.36,.54+.014*math.sin(w-.6)),L=(.38,.32,.40+.012*math.sin(w-.8)),steam=i/n,face="half" if BLINK.get(i,0) else "calm") for i,w in enumerate(T)]
    if an=="sip":
        UP=dict(R=(.40,-.10,.655),lean=(0.,-7.,0.),ct=(0.,-38.),sq=1.03)
        D=shots([(0.,K()),(.12,K(R=(.41,-.28,.46),lean=(0.,2.,0.),sq=.985)),(.36,K(**UP)),(.66,K(**{**UP,"ct":(0.,-50.),"lean":(0.,-10.,0.)})),(.86,K(R=(.41,-.27,.49),lean=(0.,2.,0.),sq=.97)),(1.,K())],n)
        for i,d in enumerate(D): q=i/n; d["face"]="shut" if .22<q<.74 else "calm"
        return D
    BACK=((.10,.38,.80,.4),(.16,-.33,.70,.4)); LIE=dict(z=.235,xy=(-.24,0.),lean=(0.,-62.,0.),feet=BACK,R=(-.20,-.62,.05),L=(-.20,.62,.05),cup=0.,hat=(.265,.055,-.135),hr=(12.,68.,0.),sq=1.)
    if an=="lie":             # sees what you are doing, thinks about it, puts the cup down first, then dies of nothing
        D=shots([(0.,K()),(.10,K(lean=(0.,1.,-10.))),(.24,K(lean=(8.,14.,-14.),R=(.24,-.50,.10),L=(.30,.34,.40))),(.34,K(lean=(2.,2.,0.),R=(.34,-.42,.40),cup=0.,L=(.30,.40,.46))),(.44,K(sq=1.10,lean=(0.,-10.,0.),z=.28,cup=0.,R=(.20,-.46,.98),L=(.20,.46,.98))),(.66,{**K(**LIE),"z":.20,"sq":.88,"hat":(.265,.055,.06),"hr":(12.,50.,0.),"R":(-.30,-.60,.22),"L":(-.30,.60,.22)}),(.78,{**K(**LIE),"z":.27,"sq":1.05}),(1.,K(**LIE))],n)
        for i,d in enumerate(D):
            q=(i+1)/n; d["face"]="side" if q<.16 else "calm" if q<.40 else "oh" if q<.50 else "dead"; d["cup"]=1. if q<.24 else 0.
        return D
    if an=="offended":        # hat off, hat back on, a long look
        D=shots([(0.,K()),(.10,K(sq=.86,lean=(0.,-6.,0.),hat=(-.02,.0,.20),hr=(0.,-30.,20.))),(.24,K(sq=1.08,lean=(0.,-3.,0.),hat=(-.03,.03,.42),hr=(20.,-70.,60.),L=(.10,.46,.86))),(.38,K(sq=1.02,hat=(-.02,.06,.26),hr=(14.,-20.,30.),L=(.10,.30,1.02))),(.52,K(sq=.95,lean=(0.,3.,0.),hat=(.02,0.,-.03),hr=(0.,4.,4.),L=(.12,.25,.97))),(.66,K(sq=1.01,lean=(0.,7.,-4.),hat=(.0,0.,.0),hr=(0.,-3.,4.),L=(.30,.36,.60))),(.88,K(sq=1.01,lean=(0.,7.,-4.))),(1.,K())],n)
        for i,d in enumerate(D): q=(i+1)/n; d["face"]="oh" if q<.36 else "shut" if q<.52 else "stare"
        return D
    WK=K(z=.165,feet=STAND,face="stare",fold=1.,stl=(-.02,.56,.29,0.,62.,0.),L=(.08,.50,.49),R=(.42,-.34,.52),xy=(.04,0.),lean=(0.,4.,0.))
    if an=="leave":           # gets up, folds the stool, tucks it under his arm
        D=shots([(0.,K()),(.12,K(z=.235,sq=.93,lean=(0.,9.,0.),face="stare")),(.34,K(z=.18,xy=(.32,0.),feet=tuple((x+.30,y,zz,k) for x,y,zz,k in STAND),sq=1.06,lean=(0.,2.,0.),L=(.20,.50,.40))),(.52,K(z=.165,xy=(.28,0.),feet=tuple((x+.26,y,zz,k) for x,y,zz,k in STAND),lean=(14.,-6.,20.),L=(-.22,.36,.34),fold=.2,stl=(.0,.04,.04,0.,0.,0.))),(.72,K(z=.165,xy=(.18,0.),feet=tuple((x+.16,y,zz,k) for x,y,zz,k in STAND),lean=(8.,0.,8.),L=(-.10,.52,.42),fold=1.,stl=(.0,.46,.18,0.,30.,0.))),(1.,WK)],n)
        for i,d in enumerate(D): d["face"]="stare"
        return D
    if an=="lift":            # stands there, takes off the bowler, and there it was all the time
        S=dict(bare=1.,z=.165,feet=STAND,xy=(.02,0.),stl=(0.,0.,0.,0.,0.,0.)); TOP=.165+.628          # where the hat sits while he stands
        ST=K(**S,face="stare",R=(.22,-.44,.30),L=(.22,.44,.30),lean=(0.,3.,0.))
        D=shots([(0.,ST),(.16,{**ST,"L":(.12,.38,.90),"R":(.24,-.42,.34),"sq":.96,"lean":(0.,5.,0.)}),(.30,{**ST,"L":(.10,.37,.93),"R":(.20,-.40,.40),"sq":.95,"lean":(0.,4.,0.)}),(.48,{**ST,"L":(.06,.50,1.18),"R":(.20,-.22,.86),"sq":1.05,"lean":(0.,-3.,0.)}),(.62,{**ST,"L":(.02,.56,1.22),"R":(.24,-.20,.96),"sq":1.02,"lean":(0.,0.,0.)}),(.80,{**ST,"L":(.02,.58,1.20),"R":(.44,-.50,.70),"sq":.99,"lean":(0.,7.,0.)}),(.90,{**ST,"L":(.02,.58,1.21),"R":(.50,-.55,.74),"sq":1.02,"lean":(0.,5.,0.)}),(1.,{**ST,"L":(.02,.58,1.20),"R":(.49,-.54,.72),"sq":1.,"lean":(0.,5.,0.)})],n)
        for i,d in enumerate(D):
            q=(i+1)/n; d["face"]="stare" if q<.34 else "shut" if q<.50 else "half" if q<.72 else "stare"; k=ease((q-.28)/.20)
            hx,hy,hz=d["L"]; own=arr((.005+.012*d["lean"][1],0.,TOP*d["sq"]+.012)); held=arr((hx+.02,hy-.27,hz+.0)); c=lerp(own,held,k); d["hatfree"]=(tuple(c),(16*k,-6+4*k,4.))
            if q>.40:          # it stood on his head; the right hand fetches it down
                g=ease((q-.60)/.22); on=arr((.0,0.,TOP+.26)); rx,ry,rz=d["R"]; hand=arr((rx+.055,ry+.0,rz+.115)); d["cx"]=(tuple(lerp(on,hand,g)),(0.,4.*g,0.),.60*min(1.,.55+(q-.40)*3))
        return D
    if an=="walk":            # small dignified steps, the cup does not spill
        D=[]
        for w in T: ft=tuple((.07+.17*math.cos(w+math.pi*k),(.15,-.15)[k],.10*max(0,-math.sin(w+math.pi*k)),1.) for k in range(2)); D.append({**WK,"feet":ft,"z":.165+.030*abs(math.sin(w)),"sq":.98+.04*abs(math.sin(w-.2)),"lean":(4*math.cos(w),4+1.5*math.cos(2*w),3*math.sin(w)),"stl":(-.02+.03*math.cos(w),.56,.29+.02*abs(math.sin(w-.3)),0.,62.+5*math.sin(2*w-.6),0.),"steam":-1.})
        return D
    if an=="fall":            # still sitting. still tea
        AIR=((.36,.23,.10,1.),(.39,-.21,.13,1.))
        return [K(z=.255+.012*math.sin(w),lean=(3.*math.sin(w),-2+2*math.cos(w),4.*math.sin(w-.7)),feet=tuple((x+.03*math.sin(w+k),y,zz+.04*math.sin(w*1+k*1.1),kk) for k,(x,y,zz,kk) in enumerate(AIR)),stl=(0.,0.,.012*math.sin(w-.3),3.*math.sin(w-.4),2*math.cos(w-.4),0.),hat=(-.01,0.,.075+.022*math.sin(w-.8)),hr=(4*math.sin(w-1.),-6.,4.),sway=-.05,wilt=-.95+.12*math.sin(2*w),R=(.40,-.36,.54+.014*math.sin(w-.6)),L=(.38,.32,.40),blobs=i/n,face="half" if i in (9,12) else "shut" if i in (10,11) else "calm") for i,w in enumerate(T)]
_p=animator(build,frames,spring=spring,chain=(),dts={"walk":1/20,"lie":1/15,"offended":1/15,"leave":1/15,"fall":1/15}); _q=animator(build,frames)
pose=lambda an,i,n:(_q if an in ("fall","lift") else _p)(an,i,n)
if __name__=="__main__":
    a=args(); fall=a and a[0]=="gerald_fall"; a=a[1:] if a and a[0].startswith("gerald") else a
    A=[("fall",16,15)] if fall else [("idle",18,15),("sip",16,15),("lie",16,15),("offended",16,15),("leave",12,15),("walk",16,20),("lift",16,15)]
    render_char("gerald_fall" if fall else "gerald",pose,A,480,440,330,.0001 if fall else .36,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a and a[0]!="test" else None,views=(1,) if fall else tuple(range(8)))
