import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("shell","#a8995c","#7a6646",var=.55,ns=3.6,hatch=.4,gloss=.15,spots=("#a3b062",6,.66)); mat("plate","#96764f","#6b4f3f",var=.6,ns=4.5,gloss=.12); mat("horn","#7a5a49","#523c3a",var=.5,ns=7,rings=(16,.2,"#3a2b2c"),gloss=.25); mat("thorn","#d9bd8c","#a57d5f",var=.5); mat("leg","#7d5f4a","#573f39",var=.5,gloss=.15); mat("belly","#8f6a55","#604640")
mat("eye","#f0c545","#d98f35",hatch=0,edge=.3,flatlit=.6); flat("pupil","#1a1115"); mat("moss","#7b864c","#566540",var=.6); mat("star","#f2d469","#d9a13f",hatch=0,emit=.3); mat("mouth","#3d1826",hatch=0,edge=0)
r=np.random.RandomState(6)
def spike(p,d,L,w): d=arr(d)/np.linalg.norm(d); return tube([arr(p)-d*.02,arr(p)+d*L*.5+arr([-.02,0,.0])*L*4,arr(p)+d*L+arr([-.05,0,.02])*L*3],[w,w*.62,.002],"thorn",7,3,.85)
RX,RY,RZ=.52,.44,.40
def el(a,e): return arr([RX*math.cos(a)*math.cos(e),RY*math.sin(a)*math.cos(e),RZ*math.sin(e)])
def shell():
    f=lambda c: np.stack([c[:,0]*(1-.10*c[:,0]),c[:,1],np.where(c[:,2]<0,c[:,2]*.25,c[:,2])],-1)
    g=[ball((RX,RY,RZ),"shell",36,22,.025,3,1.15,fn=f)]; g+=[stroke([(x*.98,0,RZ*math.sqrt(max(1-(x/RX)**2,0))*1.0+.008) for x in np.linspace(-.50,.42,14)],.013)]
    for s in (1,-1):
        for q in (.42,.78): g.append(stroke([(x,s*RY*q*math.sqrt(1-(x/RX)**2),RZ*math.sqrt(max(1-(x/RX)**2,0))*math.sqrt(1-q*q)+.008) for x in np.linspace(-.42,.36,10)],.0065))
        for j,q in enumerate((.20,.58,.93)):
            for x in np.linspace(-.36+.05*(j%2),.30-.05*(j%2),4 if j<2 else 3):
                k=math.sqrt(1-(x/RX)**2); p=arr([x,s*RY*q*k,RZ*k*math.sqrt(max(1-q*q,.02))]); n=p/arr([RX**2,RY**2,RZ**2]); g.append(spike(p,n/np.linalg.norm(n)+arr([-.25,0,.1]),r.uniform(.13,.21),r.uniform(.030,.042)))
    for k in range(9): a,e=r.uniform(0,6.28),r.uniform(.6,1.4); g.append(ball((.05,.045,.028),"moss",8,6,.16,k,.5).x(el(a,e)*1.0))
    return gsum(g)
SHELL=shell(); PRO=gsum([ball((.22,.36,.29),"plate",26,16,.035,5,1.1,fn=lambda c: np.stack([c[:,0],c[:,1],np.where(c[:,2]<0,c[:,2]*.45,c[:,2])],-1)), spike((.05,.0,.27),(.45,0,1),.24,.050), spike((.02,.20,.21),(.2,.6,1),.17,.036), spike((.02,-.20,.21),(.2,-.6,1),.17,.036), spike((.05,.32,.08),(.3,1,.3),.15,.034), spike((.05,-.32,.08),(.3,-1,.3),.15,.034)]+[stroke([(.0+.02*k,.30*math.cos(a),.245*math.sin(a)+.008) for a in np.linspace(.7,2.44,7)],.006) for k in (0,)])
def headg(k):
    g=[ball((.18,.20,.15),"plate",20,13,.04,7), tube([(.10,0,.04),(.26,0,.10),(.37,0,.24),(.38,0,.36)],[.076,.062,.048,.040],"horn",12,6,1.1), *[tube([(.38,0,.34),(.385,s*.085,.44),(.36,s*.165,.55),(.30,s*.150,.68)],[.040,.034,.024,.003],"horn",9,5,1.) for s in (1,-1)], tube([(.335,0,.20),(.43,0,.24),(.50,0,.35)],[.036,.026,.003],"horn",8,4,.9)]
    for s in (1,-1):
        g+=[tube([(.13,s*.07,-.06),(.24,s*.105,-.075),(.27,s*.03,-.09)],[.034,.028,.004],"horn",8,4,.9), tube([(.10,s*.15,.02),(.20,s*.25,.06),(.27,s*.29,.01)],[.012,.010,.016],"leg",6,3,.8)]; c=(.085,s*.135,.060); d=(1,s*.70,.45)
        if k=="dazed": g+=[eyeball(c,d,.080,.0001)]+[ (lambda F: tube([xf(F,[(.055*t*math.cos(t*11),.055*t*math.sin(t*11),.073)])[0] for t in np.linspace(.12,1,14)],.007,"inkline",6,2,0.))(frame_z(c,d))]
        else: g+=[eyeball(c,d,.080,.30), lidcap(c,d,.080,s*26,.46 if k=="calm" else .34,"plate")]
    return gsum(g)
HEAD={k:headg(k) for k in ("calm","mad","dazed")}
def star():
    g=[ball(.034,"star",10,7,0,ink=.9)]
    for k in range(12): a=k*2.4; z=1-2*(k+.5)/12; q=math.sqrt(1-z*z); d=arr([q*math.cos(a),q*math.sin(a),z]); g.append(tube([d*.02,d*.075],[.022,.002],"star",6,1,.8))
    return gsum(g)
STAR=star()
def build(p=(0,0,.30),rot=(0,0,0),hd=(0,0,0),feet=None,face="calm",sq=1.,flare=0.,hx=0.,stars=None):
    w=1/math.sqrt(sq); B=M(p,rot,(w,w,sq)); I=np.eye(4); H=B@M((.44+hx,0,.045),hd); out=[(SHELL,B@M((-.13,0,0))),(PRO,B@M((.27+hx*.5,0,-.01),arr(hd)*.35)),(HEAD[face],H)]
    out.append((ball((.44,.36,.12),"belly",20,8,0,ink=.6),B@M((-.06,0,-.06))))
    for s in (1,-1):
        for k,(x,a) in enumerate(((.25,35),(-.02,88),(-.28,140))):
            f=feet[k+(0 if s>0 else 3)] if feet else (0,0); h=xf(B,[(x,s*.26,-.05)])[0]; ar=math.radians(a); g=arr([x*.9+math.cos(ar)*.30*(1+flare)+f[0],s*(.30+math.sin(ar)*.32*(1+flare*.5)),f[1]]); o=arr([math.cos(ar),s*math.sin(ar),0]); kn=(h+g)/2+o*.05+arr([0,0,.17])
            out.append((tube([h,lerp(h,kn,.6)+arr([0,0,.03]),kn],[.055,.058,.040],"leg",9,3,1.),I)); out.append((tube([kn,lerp(kn,g,.55)+o*.03,g+arr([0,0,.02]),g+o*.07+arr([0,0,-.005])],[.040,.032,.022,.005],"leg",8,3,1.),I))
            q=lerp(kn,g,.45)+o*.03; out.append((tube([q,q+o*.055+arr([0,0,.02])],[.016,.002],"thorn",6,1,.6),I)); out.append((tube([kn,kn+arr([0,0,.07])+o*.02],[.020,.002],"thorn",6,1,.6),I))
    if stars is not None:
        for k in range(4): a=stars+k*math.pi/2; out.append((STAR,M((.34+.30*math.cos(a),.30*math.sin(a),.98+.04*math.sin(a*2)))@FC))
    return out
FC=frame_z((0,0,0),(.6,-.6,.55))
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w); q=1 if i else -1
    tri=lambda A,L,ph=0.: [(A*math.cos(w+ph+(math.pi if (k+(k>2))%2 else 0)),L*max(0,math.sin(w+ph+(math.pi if (k+(k>2))%2 else 0)))) for k in range(6)]
    if an=="idle": return build((0,0,.30+.012*q),(0,1.5*q,0),(0,5*q,4*q),sq=1+.035*q)
    if an=="walk": return build((0,0,.30+.05*abs(s)),(5*c,3*math.sin(2*w),0),(-4*c,5*math.cos(2*w),5*c),feet=tri(.13,.12),sq=.95+.10*abs(s))
    if an=="windup": k=(.4,.8,1.)[i]; return build((-.14*k,(0,.0,.015)[i],.30-.05*k),(0,-9*k,0),(0,30*k,0),face="mad",sq=1-.10*k,flare=.15*k,feet=[(-.05*k,0)]*6 if i<2 else [(.10,.12)]+[(-.05,0)]*5)
    if an=="attack": return build((.08,0,.31+(.0,.07,.02)[i]),(0,(6,2,8)[i],0),(0,(26,20,28)[i],0),face="mad",sq=(.94,1.05,.97)[i],hx=.04,feet=tri(.24,.16,i*.9))
    if an=="dazed": return build((0,0,.22),(7*q,-3,0),(12*q,10,14*q),face="dazed",sq=.90+.02*q,flare=.45,stars=i*.785)
    return build((-.10,0,.36),(6,-16,0),(0,-20,8),face="mad",sq=.90,feet=[(.0,.14),(0,0),(0,0),(.0,.10),(0,0),(0,0)])
A=[("idle",2,3),("walk",6,12),("windup",3,7),("attack",3,14),("dazed",2,4),("hurt",1,8)]; a=args()
render_char("beetle",pose,A,460,380,250,.60,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
