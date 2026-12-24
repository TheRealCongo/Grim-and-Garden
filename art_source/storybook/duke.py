"""Duke Rutabaga. args: duke|duke_foot [test '[...]' | anim,anim]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("head","#dcd3ba","#a09883",var=.6,grad=("#655070",.55,.86),rings=(8,.08,"#4f3c58"),ns=2.8,hf=11); mat("lid","#56435f","#3b2d44",var=.5); mat("flesh","#d6ccb1","#978f7c",var=.55,ns=5); mat("bagm","#2a1d2c","#1d141f",hatch=0,edge=0)
mat("coat","#6d5a7b","#423450",var=.6,ns=4); mat("vest","#7f7b63","#565546",var=.5,stripe=(26,.24,"#3f3b3b")); mat("fur","#d9d0bf","#9b9290",var=.5,hatch=.35,ns=8); mat("ermine","#2c222b",hatch=0,edge=0); mat("lace","#e2dac8","#a39a93",var=.45,hatch=.4); mat("gold","#8f8670","#5f594f",var=.5,gloss=.4)
mat("leaf","#7d875d","#4c5743",var=.65); mat("leafd","#76644f","#4e4239",var=.6); mat("stem","#695668","#565c45",var=.6); mat("crown","#6d6670","#47414b",var=.55,gloss=.35,spots=("#9a5f45",9,.62)); mat("thorn","#c4a585","#8d6a5b")
mat("rust","#775a51","#493a3d",var=.75,ns=3.2,hatch=.4,spots=("#6f8379",4.5,.60)); mat("rustd","#6b4238","#48302f",var=.6); mat("wood","#6a574b","#41363a",var=.6,ns=7,rings=(9,.14,"#59402f")); mat("iron","#5f5560","#443c46",var=.6,spots=("#9a5f45",7,.60)); mat("soil","#6d4d3b","#4c352f",var=.65,ns=7); mat("root","#c9b887","#94845b",var=.55,ns=6)
mat("eye","#f7cf55","#ea9c34",hatch=0,edge=.25,emit=.75,tn=0); flat("pupil","#1a1115"); mat("mouth","#41182a",hatch=0,edge=0); mat("teeth","#efe2b8","#c9b283",hatch=0,flatlit=.5); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("hole","#2a1c20",hatch=0,edge=0,flatlit=1.); mat("bomb","#ddd09c","#b3ad76",var=.45,grad=("#94507f",-.02,.06),ns=6)
HP=[(0,-.03),(.18,0.),(.37,.04),(.505,.15),(.535,.29),(.475,.46),(.50,.64),(.545,.80),(.44,.98),(.10,1.08),(0,1.07)]
def crooked(v):
    """long face sagging to one side"""
    z=np.clip(v[:,2],0,2.2); v[:,1]+=.20*z**1.8-.06*np.sin(z*3.2); v[:,0]-=.05*z**2; return v
def seam(pts,w=.04,n=9,th=.006):
    q=spline(pts,5); g=[stroke(pts,th)]; r=np.random.RandomState(len(pts))
    for i in np.linspace(1,len(q)-2,n).astype(int): t=q[i+1]-q[i-1]; t/=np.linalg.norm(t); o=arr([q[i][0],q[i][1],0]); o/=max(np.linalg.norm(o),1e-6); s=np.cross(t,o); s/=max(np.linalg.norm(s),1e-6); s=s*w*r.uniform(.7,1.2)+t*r.uniform(-.01,.01); g.append(stroke([q[i]-s+o*.005,q[i]+s+o*.005],th*.9,1))
    return gsum(g)
rz=lambda z: np.interp(z,[p[1] for p in HP[:9]],[p[0] for p in HP[:9]])
def fp(y,z,l=0.): r=float(rz(z)); return arr([math.sqrt(max(r*r-y*y,.0009))+l,y,z])
def head():
    g=[lathe(HP,"head",36,.035,4,3), tube([fp(0,.62,-.02),fp(0,.53,.07),fp(0,.43,.125),fp(.012,.355,.13),fp(0,.38,.03)],[.026,.034,.042,.018,.020],"flesh",10,4,.8)]
    for a in np.linspace(1.0,5.3,8): g.append(stroke([(rz(z)*math.cos(a+.05*math.sin(z*22))*1.012,rz(z)*math.sin(a+.05*math.sin(z*22))*1.012,z) for z in np.linspace(.68,.92,6)],.0065))
    # thorn crown: three twisted canes and iron spires
    for k in range(3): g.append(tube([((.485+.030*math.cos(a*5+k*2.09))*math.cos(a),(.485+.030*math.cos(a*5+k*2.09))*math.sin(a),.895+.035*math.sin(a*5+k*2.09)+.012*math.sin(a*2)) for a in np.linspace(0,2*math.pi,31)[:-1]],.021,"crown",7,2,.9,closed=True))
    for k in range(9): a=k*.698; h=(.46,.24,.38,.20,.52,.26,.36,.22,.42)[k]; c,s=math.cos(a),math.sin(a); g.append(tube([(c*.485,s*.485,.88),(c*.54,s*.54,.88+h*.5),(c*.50+.04*math.sin(k*5),s*.50+.05*math.cos(k*3),.88+h)],[.026,.017,.002],"crown",8,3,.95)); 0
    for k in range(16): a=k*.393+.2; c,s=math.cos(a),math.sin(a); g.append(tube([(c*.50,s*.50,.895),(c*.62,s*.62,.895+.06*(-1)**k)],[.018,.002],"thorn",6,1,.6))
    g+=[seam([(rz(z)*1.012*math.cos(q+.25*math.sin(z*6)),rz(z)*1.012*math.sin(q+.25*math.sin(z*6)),z) for z in (.84,.74,.62,.50,.38,.26,.15)],.042,9) for q in (-1.15,2.7)]
    return gsum(g).d(crooked)
HEAD=head()
def face(k):
    g=[]
    for s in (1,-1):
        c=fp(s*.190,.600,-.045); d=(1,s*.24,.14); R=.118 if s>0 else .098; g.append(ball((.05,.172,.165 if s>0 else .150),"bagm",20,12,.12,3+s,ink=.8).x(fp(s*.195,.585,-.030),(0,0,s*22))); g+=[stroke([fp(s*(.07+.02*j),.445-.032*j,.008),fp(s*.19,.405-.036*j,.010),fp(s*(.32-.02*j),.450-.030*j,.008)],.007) for j in range(3)]
        if k=="dazed": g.append(eyeball(c,d,R,.0001)); F=frame_z(c,d); g.append(tube([xf(F,[(.095*t*math.cos(t*13),.095*t*math.sin(t*13),.127)])[0] for t in np.linspace(.08,1,18)],.010,"pupil",6,2,0.))
        else: g+=[eyeball(c,d,R,(.15,.11,.10)[("scowl","roar","hurt").index(k)]), lidcap(c,d,R,s*(26 if k!="hurt" else -10),(.30,.18,.05)[("scowl","roar","hurt").index(k)],"lid",1.1)]
        up=.03 if k in("hurt","dazed") else 0; g.append(tube([fp(s*.045,.650-.03*(up==0)+up,.060),fp(s*.19,.775+up,.060),fp(s*.340,.790-up,.015)],[.016,.032,.005],"lid",9,3,.95))
        g+=[seam([fp(s*.335,.235+.02*s,.006),fp(s*.385,.285+.02*s,.006),fp(s*.415,.350+.02*s,.006)],.030,4)]
    if k=="scowl": g.append(maw(fp,.31,lambda t:.235+.055*t*t+.018*t+.012*np.cos(t*9),lambda t:.115+.155*t*t+.018*t+.010*np.cos(t*8+1),nt=14,nb=13,L=.085,tw=.0165))
    elif k=="?": g+=[stroke([fp(y,.285-.075*(abs(y)/.20)**1.8+.006*math.sin(y*50),.006) for y in np.linspace(-.20,.20,11)],.014), stroke([fp(y,.195-.02*(abs(y)/.1)**2,.006) for y in np.linspace(-.09,.09,5)],.008)]+[tube([fp(s*.11,.262,.006),fp(s*.115,.305,.024),fp(s*.118,.330,.014)],[.022,.015,.002],"teeth",7,3,.7) for s in (1,-1)]
    elif k=="roar": g.append(maw(fp,.31,lambda t:.300+.03*t*t+.018*t+.012*np.cos(t*9),lambda t:.055+.19*t*t+.018*t+.010*np.cos(t*8),nt=14,nb=12,L=.105,tw=.018))
    else: g+=[maw(fp,.16,lambda t:.300-.02*t*t,lambda t:.185+.08*t*t,nt=3,nb=2,L=.05,tw=.026), ball((.022,.06,.075),"lid",10,8,.04,ink=.8).x(fp(.04,.165,.030))]
    return gsum(g).d(crooked)
FACE={k:face(k) for k in ("scowl","roar","hurt","dazed")}
_lv={}
def leaves(sway,wilt):
    key=(round(sway,2),round(wilt,2))
    if key in _lv: return _lv[key]
    g=[]
    for k,(az,tilt,L,W,m) in enumerate(((20,50,.60,.080,"leafd"),(85,34,.78,.085,"leaf"),(150,52,.62,.088,"leaf"),(215,46,.58,.075,"leafd"),(285,36,.70,.082,"leaf"),(330,12,.62,.075,"leaf"))):
        L*=1-.42*max(wilt,0)
        a=math.radians(az); el=math.radians(90-tilt); d=arr([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); b=arr([.07*math.cos(a),.07*math.sin(a),.90]); back=arr([-1,0,0])*sway; p1=b+d*.12+back*.05; p2=b+d*.21+back*.13; g.append(tube([b-d*.03,p1,p2],[.030,.020,.015],"stem",9,3,1.)); cu=-1.05-wilt-abs(sway)*.3
        x=d*.8+back*.8+arr([0,0,-.05]); x/=np.linalg.norm(x); y=np.cross((0,0,1),x); y/=max(np.linalg.norm(y),1e-6); m4=np.eye(4); m4[:3,0]=x; m4[:3,1]=y; m4[:3,2]=np.cross(x,y); m4[:3,3]=p2-x*.05
        g.append((leaf(L,W,m,cu,.35,.018,[.12,.35,.55,.95,.78,1.05,.85,.98,.55,.05],19,7,.22,k)+stroke([(L*u,0,cu*u*u*L+.015) for u in np.linspace(.02,.85,6)],.011,3,"stem")).x(m=m4))
    _lv[key]=gsum(g).x((-.06,.17,.13),(-13,0,0)); return _lv[key]
TP=[(0,-.12),(.36,-.12),(.44,.0),(.50,.16),(.50,.32),(.42,.44),(.30,.50),(0,.50)]
tr=lambda z: np.interp(z,[p[1] for p in TP[1:7]],[p[0] for p in TP[1:7]])
def onT(a,z,l=0.): r=tr(z)+l; return arr([r*.94*math.cos(a),r*math.sin(a),z])
def torso():
    def patch(a0,a1,z0,z1,m,l,th=.02):
        return sheet(lambda U,V:((tr(lerp(z0,z1,U))+l)*.94*np.cos(lerp(a0,a1,V)),(tr(lerp(z0,z1,U))+l)*np.sin(lerp(a0,a1,V)),lerp(z0,z1,U)),m,9,11,th,.9)
    g=[lathe(TP,"coat",30,.02,5,3,ell=(.94,1)),patch(-.55,.55,-.10,.40,"vest",.008)]+[ball(.020,"gold",9,7,0,ink=.7).x(onT(0,z,.024)) for z in (.0,.10,.20)]+[tube([onT(s*.58,z,.02) for z in np.linspace(-.10,.38,5)],[.030,.036,.036,.034,.03],"fur",8,3,.8) for s in (1,-1)]
    r=np.random.RandomState(3)
    for k in range(40): a=k*2*math.pi/40; q=.46+.05*(k%2); s=r.uniform(.085,.112); c_,s_=math.cos(a),math.sin(a)*1.05; dn=r.uniform(.16,.30); tw=r.uniform(-.06,.06); g.append(tube([(.36*c_,.36*s_,.50),(q*c_,q*s_,.50+.03*(k%2)),((q+.10)*c_-tw*s_,(q+.10)*s_+tw*c_,.50-dn*.55),((q+.09)*c_-2*tw*s_,(q+.09)*s_+2*tw*c_,.47-dn)],[.05,.062,.046,.003],"fur",9,4,.85,flat=.7,seed=k))
    for k in range(13): a=k*.483+.12; g.append(tube([(.575*math.cos(a),.60*math.sin(a),.46),(.595*math.cos(a),.62*math.sin(a),.39)],[.016,.005],"ermine",6,1,0.))
    for j,(z,w) in enumerate(((.40,.15),(.30,.13),(.20,.105),(.11,.075))): g.append(sheet(lambda U,V:(.50+.050*(4-j)*.35+.030*np.sin(V*22+j)+U*.05-.02*j,(V-.5)*2*w*(.65+.35*U),z-U*.13),"lace",5,31,.014,.85))
    g+=[ball(.034,"gold",10,7,0,ink=.9).x((.60,0,.385)),tube([onT(-.85,.22,.02),onT(-.85,.12,.03)],[.022,.018],"lid",6,1,.8),ball((.018,.045,.045),"gold",10,7,0,ink=.9).x(onT(-.85,.07,.03))]
    return gsum(g)
TOR=torso()
HAND=gsum([ball((.070,.062,.062),"flesh",13,9,.07)]+[tube([(.02,.045*c,.045*s),(.13,.100*c,.100*s),(.23,.085*c,.085*s),(.32,.035*c,.035*s)],[.023,.018,.018,.003],"flesh",8,3,.85) for c,s in ((1,.25),(-.95,.45),(-.1,-1),(.2,1.),(.75,-.75))])
CUFF=gsum([tube([(.05*math.cos(k*.63),.05*math.sin(k*.63),-.05),(.085*math.cos(k*.63),.085*math.sin(k*.63),.0),(.105*math.cos(k*.63),.105*math.sin(k*.63),.06+.03*(k%3))],[.024,.030,.003],"fur",7,3,.8) for k in range(10)])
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
def upper(B,sq,hd,face,sway,wilt,hR,hL,bomb=None,stars=None,hz=.45):
    w=1/math.sqrt(sq); S=M(rot=(4,4,0),sc=(w*.92,w*.92,sq*1.08)); T=B@S; H=B@M((.05,-.03,hz*sq),arr(hd)+arr((-7,-10,0)),(w*.96,w*.96,sq*1.10)); out=[(TOR,T),(HEAD,H),(FACE[face],H),(leaves(sway,wilt),H)]
    for s,h in ((1,hL),(-1,hR)):
        sh=xf(T,[(.02,s*.44,.27)])[0]; h=xf(B,[h])[0]; d=h-sh; e=ik(sh,h,.36,.34,(-.4,s*1.,.5)); u=h-e; u/=max(np.linalg.norm(u),1e-6); k=h-u*.10
        out.append((tube([sh-(e-sh)*.15,lerp(sh,e,.5),e,lerp(e,k,.55),k],[.095,.082,.066,.060,.075],"coat",13,4),np.eye(4))); F=frame_z(h,u); out.append((HAND,F@M(rot=(0,-90,0)))); out.append((CUFF,frame_z(k+u*.0,u)))
    if bomb is not None: out.append((BOMB,B@M(bomb[0],bomb[1])))
    if stars is not None:
        for k in range(5): a=stars+k*1.257; out.append((STAR,B@M((.05+.50*math.cos(a),.50*math.sin(a),1.62+.06*math.sin(a*2)))))
    return out
def barrowed(z=0.,rot=(0,0,0),roll=0.,body=(0,0,0),bz=0.,sq=1.,hd=(0,0,0),face="scowl",sway=.1,wilt=0.,hR=(.30,-.60,.16),hL=(.30,.60,.16),bomb=None,stars=None,x=0.):
    R=M((x+.05,0,z),(0,0,0))@M((-.05,0,.34))@M(rot=rot)@M((.05,0,-.34)); out=[(BAR,R)]
    for s in (1,-1): out.append((W1,M((x,s*.70,.345+max(z,0)*.4),(0,roll,0))))
    out.append((W2,M((x+.05+.80,0,.19+max(z,0)*.4+max(0,-math.sin(math.radians(rot[1])))*.75),(0,roll*2,0))))
    return out+upper(R@M((-.02,0,.60+bz),body),sq,hd,face,sway,wilt,hR,hL,bomb,stars)
def pose_barrow(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w); q=1 if i else -1; GR,GL=(.34,-.62,.24),(.34,.62,.24)
    if an=="idle": return barrowed(rot=(0,.8*s,0),sq=1+.035*s,hd=(3*c,2*s,4*c),sway=.10+.08*c,wilt=.05*s,hR=(.34,-.62,.24-.02*s),hL=(.34,.62,.24-.02*s))
    if an=="walk": b=abs(s); return barrowed(z=.06*b,rot=(4*c,-3+4*math.sin(2*w),0),roll=15*i+7.5*0,bz=.05*abs(math.sin(w-.5)),sq=.95+.10*abs(math.sin(w-.5)),hd=(-5*c,5*math.cos(2*w),5*c),sway=.34+.18*math.cos(2*w+1.5),wilt=.10*c,hR=GR,hL=GL)
    if an=="windup": k=(.4,.85,1.)[i]; return barrowed(z=.0,rot=(0,-10*k,0),x=.13,roll=-22*k,body=(0,-4*k,(0,0,3)[i]),sq=1-.09*k,hd=(0,-6*k,0),face=("scowl","roar","roar")[i],sway=.02*k,wilt=.30,hR=(.46,-.60,.34*k+.2),hL=(.46,.60,.34*k+.2))
    if an=="attack": return barrowed(z=(.05,.11,.03)[i],rot=((0,3,-3)[i],(5,8,3)[i],0),x=.08,roll=30*i,body=(0,8,0),bz=(.02,.07,0)[i],sq=(1.05,1.10,.94)[i],hd=(0,-8,0),face="roar",sway=(.70,.80,.55)[i],wilt=(0,.1,.15)[i],hR=(.52,-.52,.26),hL=(.52,.52,.26))
    if an=="throw": return [barrowed(rot=(3,-4,0),body=(0,-8,-22),sq=.97,hd=(0,-4,14),sway=.0,hR=(-.34,-.62,.78),hL=GL,bomb=((-.38,-.64,1.02),(0,-30,0))), barrowed(rot=(-2,2,0),body=(0,2,6),sq=1.07,hd=(0,-2,0),face="roar",sway=-.25,hR=(.10,-.66,1.02),hL=GL,bomb=((.14,-.66,1.26),(0,20,0))), barrowed(rot=(-4,6,0),body=(0,12,26),sq=.95,hd=(0,-10,-16),face="roar",sway=.45,hR=(.66,-.30,.42),hL=(.26,.64,.24))][i]
    if an=="dazed": return barrowed(rot=(2*q,0,0),x=.06,body=(3*q,-2,0),sq=.93,hd=(7*q,2,9*q),face="dazed",sway=.05*q,wilt=.62,hR=(.34,-.60,.10),hL=(.34,.60,.10),stars=i*.63)
    return barrowed(z=.03,rot=(4,-6,0),x=.12,body=(4,-6,0),sq=.90,hd=(7,-6,8),face="hurt",sway=.0,wilt=.45,hR=(.20,-.70,.62),hL=(.20,.70,.56))
# --------------------------------------------------------------- on foot, half out of the soil
def clip(parts,z0=-.06):
    out=[]
    for g,m in parts:
        hv,hf=g.fin(); neg=np.linalg.det(m[:3,:3])<0; q=Geo(xf(m,g.v),g.f[:, ::-1] if neg else g.f,g.m,g.st,g.ink,g.tc); h=xf(m,hv); q.v[:,2]=np.maximum(q.v[:,2],z0); h[:,2]=np.maximum(h[:,2],z0); q._fin=(h,hf[:, ::-1] if neg else hf); out.append((q,np.eye(4)))
    return out
def hole(R,h,seed=0,burst=0.):
    r=np.random.RandomState(seed); g=[lathe([(R*1.45,-.02),(R*1.32,h*.35),(R*1.10,h),(R*.92,h*.8),(R*.86,.02)],"soil",34,.07,seed,3),lathe([(R*.95,.0),(0,.004)],"hole",24,0,ink=0)]
    for k in range(22): a=k*.2856+r.uniform(-.08,.08); q=R*r.uniform(.95,1.42); s=r.uniform(.045,.095); g.append(ball((s*1.2,s,s*.85),"soil",10,7,.16,k,.8).x((q*math.cos(a),q*math.sin(a),h*.75*(1.5-q/R)+.02),(0,0,k*30)))
    if burst:
        for k in range(16): a=k*2.4; q=R*r.uniform(.9,1.45); s=r.uniform(.03,.075); g.append(ball((s*1.2,s,s*.9),"soil",9,6,.16,k,.8).x((q*math.cos(a),q*math.sin(a),burst*r.uniform(.25,1.)),(k*20,0,k*30)))
    return gsum(g)
HOLES={}
def footed(z=.42,x=0.,rot=(0,0,0),sq=1.,hd=(0,0,0),face="scowl",sway=.1,wilt=0.,hR=(.42,-.62,-.02),hL=(.42,.62,-.02),stars=None,R=.60,h=.16,burst=0.,roots=1.):
    key=(R,h,burst)
    if key not in HOLES: HOLES[key]=hole(R,h,3,burst)
    B=M((x,0,z),rot); up=upper(B,sq,hd,face,sway,wilt,hR,hL,None,stars)
    up.append((lathe([(0,-.75),(.05,-.60),(.16,-.42),(.33,-.22),(.42,-.05),(.44,.05)],"root",22,.07,6,3),B))
    for k in range(7):
        if roots<=0: break
        a=k*.8976+.35; c,s=math.cos(a),math.sin(a); p=xf(B,[(.30*c,.30*s,-.14)])[0]; L=(.92+.10*(k%2))*roots; up.append((tube([p,(p[0]*.3+c*L*.55,p[1]*.3+s*L*.55,.30*roots+.03),(c*L*.88,s*L*.88,.13),(math.cos(a+.15)*L*1.12,math.sin(a+.15)*L*1.12,-.02)],[.110,.085,.055,.008],"root",9,5,1.,wobble=.14,seed=k),np.eye(4)))
    return clip(up)+[(HOLES[key],np.eye(4))]
def pose_foot(an,i,n):
    q=1 if i else -1
    if an=="idle": return footed(z=.44+.015*q,sq=1+.04*q,hd=(3*q,2*q,3*q),sway=.1+.08*q,wilt=.06*q,hR=(.46,-.66,-.02),hL=(.46,.66,-.02))
    if an=="rise": return [footed(z=-1.38,sq=1.,sway=.0,wilt=.1,hR=(.3,-.3,.6),hL=(.3,.3,.6),R=.44,h=.20,burst=.35,roots=0), footed(z=-.80,sq=1.10,hd=(0,-6,0),face="roar",sway=.0,wilt=-.1,hR=(.30,-.60,.98),hL=(.30,.60,.98),R=.60,h=.20,burst=.9,roots=0), footed(z=.02,sq=1.14,hd=(0,-10,0),face="roar",sway=-.05,wilt=-.15,hR=(.36,-.78,.62),hL=(.36,.78,.62),R=.60,h=.18,burst=1.3,roots=.75), footed(z=.42,sq=.93,face="roar",sway=.15,wilt=.25,hR=(.50,-.66,.02),hL=(.50,.66,.02),R=.60,h=.16,burst=.5)][i]
    if an=="slam": return [footed(z=.56,sq=1.13,rot=(0,-10,0),hd=(0,-8,0),face="roar",sway=-.10,wilt=-.1,hR=(.16,-.52,1.16),hL=(.16,.52,1.16)), footed(z=.34,x=.10,sq=.80,rot=(0,17,0),hd=(0,-10,0),face="roar",sway=.55,wilt=.2,hR=(.74,-.36,-.10),hL=(.74,.36,-.10),burst=1.1), footed(z=.42,x=.05,sq=.95,rot=(0,7,0),hd=(0,-4,0),sway=.05,wilt=.1,hR=(.62,-.48,-.04),hL=(.62,.48,-.04),burst=.4)][i]
    if an=="dazed": return footed(z=.36,rot=(8*q,-3,0),sq=.91,hd=(13*q,2,10*q),face="dazed",sway=.05*q,wilt=.55,hR=(.36,-.72,.0),hL=(.36,.72,.0),stars=i*.63)
    return footed(z=.40,x=-.06,rot=(6,-13,0),sq=.89,hd=(8,-8,8),face="hurt",sway=-.35,wilt=.25,hR=(.22,-.76,.62),hL=(.22,.76,.56))
a=args(); who=a[0]; t=eval(a[2]) if len(a)>2 and a[1]=="test" else None; o=a[1].split(",") if len(a)==2 else None
if who=="duke": render_char("duke",pose_barrow,[("idle",4,5),("walk",6,10),("windup",3,6),("attack",3,12),("throw",3,8),("dazed",2,4),("hurt",1,8)],480,640,500,.88,test=t,only=o)
else: render_char("duke_foot",pose_foot,[("idle",2,3),("rise",4,8),("slam",3,8),("dazed",2,4),("hurt",1,8)],480,520,390,.85,test=t,only=o)
