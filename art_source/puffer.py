import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("cap","#bd6238","#8a3b34",var=.6,ns=3.5); mat("spot","#efe0b8","#cbb18c",var=.4,hatch=.15); mat("gill","#d9c49b","#a98a72",stripe=(40,.35,"#93735f")); mat("stem","#e8dcb6","#bfb086",var=.5,ns=4.5,hatch=.25); mat("root","#cdbb90","#988261",var=.55)
mat("eye","#f7f0d4",hatch=0,edge=.3,flatlit=.6); flat("pupil","#1a1115"); mat("mouth","#5a2433",hatch=0,edge=0); mat("tongue","#c9727a",hatch=0,edge=0); mat("lid","#c7b48a","#a58f6c"); mat("blush","#dda184",hatch=0,edge=0); mat("spore","#d5da7c","#a3b355",emit=.2,hatch=0,edge=.6,var=.6,ns=3)
BP=[(0,-.02),(.10,-.01),(.19,.06),(.225,.17),(.215,.30),(.175,.44),(.16,.56)]; rz=lambda z: np.interp(z,[p[1] for p in BP],[p[0] for p in BP])
def fp(y,z,l=0.): r=float(rz(z)); return arr([math.sqrt(max(r*r-y*y,.0004))+l,y,z])
body=gsum([lathe(BP,"stem",24,.05,2,3)]+[stroke([(rz(z)*1.02*math.cos(a+.1*math.sin(z*14)),rz(z)*1.02*math.sin(a+.1*math.sin(z*14)),z) for z in np.linspace(.06,.40,6)],.004) for a in (1.1,1.9,2.7,3.6,4.4,5.2)])
def face(k):
    g=[ball((.012,.035,.024),"blush",8,6,0,ink=0).x(fp(s*.145,.235,.002),(0,0,s*40)) for s in (1,-1)]
    if k=="puff": g+=[tube([fp(s*.035,.345,.05),fp(s*.085,.335,.045),fp(s*.135,.365,.02)],[.010,.014,.008],"lid",7,3,.8) for s in (1,-1)]+[ball((.05,.045,.055),"mouth",12,9,.03,ink=1.2).x(fp(0,.215,.0)),ball((.025,.026,.030),"tongue",10,7,0,ink=0).x(fp(0,.20,.035))]; return gsum(g)
    p,o={"happy":(.30,.6),"hold":(.18,.0),"ouch":(.16,.9)}[k]
    for s in (1,-1): g.append(eyeball(fp(s*.082,.355,-.012),(1,s*.10+(-.12*s if k=="happy" else 0),.18+(.25*s if k=="happy" else 0)),.076 if s>0 else .086,p))
    if k=="hold": g+=[stroke([fp(y,.215+.012*math.sin(y*60),.004) for y in np.linspace(-.07,.07,8)],.008)]+[ball((.045,.055,.045),"stem",12,8,.02,ink=.7).x(fp(s*.12,.235,-.01)) for s in (1,-1)]
    else:
        f=lambda y,z,l:fp(y,z,l); g.append(maw(f,.095,lambda t:.258+.028*t*t-.02,lambda t:.238-.115*o+.02+(.115*o+.012)*t*t-.02,nt=2 if k=="happy" else 0,nb=0,L=.035,tw=.017,teeth="eye")); g.append(ball((.012,.035,.018),"tongue",9,6,0,ink=0).x(fp(0,.175 if o<.8 else .155,.012)))
    return gsum(g)
FACE={k:face(k) for k in ("happy","hold","puff","ouch")}
RC=.415
def capgeo():
    pr=[(0,.03),(.15,.02),(RC*.74,-.005),(RC*.97,-.045),(RC*1.03,-.02),(RC*.98,.055),(RC*.80,.17),(RC*.48,.265),(RC*.18,.305),(0,.31)]
    c=lathe(pr,"cap",34,.04,5,3); z=c.v[:,2]; r=np.hypot(c.v[:,0],c.v[:,1]); c.m=["gill" if u else "cap" for u in ((z[c.f].mean(1)<.0)|((z[c.f].mean(1)<.035)&(r[c.f].mean(1)<RC*.75)))]
    g=[c]; q=np.random.RandomState(3); pp=pr[5:]
    for k in range(15): a=k*2.4+q.uniform(-.3,.3); t=q.uniform(.08,.95); rad=lerp(RC*.95,RC*.12,t); zz=np.interp(-rad,[-p[0] for p in pp],[p[1] for p in pp]); s=q.uniform(.032,.068); g.append(ball((s,s*.9,s*.5),"spot",10,7,.1,k,.7).x(m=frame_z((rad*math.cos(a),rad*math.sin(a),zz-.004),(math.cos(a)*rad/RC,math.sin(a)*rad/RC,.6))))
    return gsum(g)
CAP=capgeo(); PUFF=[ball(1.,"spore",16,11,.16,k,1.) for k in range(4)]
def build(z=.09,sq=1.,lean=(0,0,0),cap=(1.,1.),capr=(0,0,0),capz=0.,face="happy",feet=None,fat=1.,puff=None,arms=0.):
    w=fat/math.sqrt(sq); B=M((.02,0,z),arr(lean)+arr((0,-8,0)),(w,w,sq)); I=np.eye(4); out=[(body,B),(FACE[face],B)]; T=M((.02,0,z),arr(lean)+arr((0,-8,0)))
    out.append((CAP,T@M((-.015,0,.515*sq+capz),arr(capr)+arr((0,-9,0)),(cap[0],cap[0],cap[1]))))
    for k in range(7):
        a=math.radians(25+51.4*k); f=feet[k] if feet else (0,0); c,s=math.cos(a),math.sin(a); h=xf(B,[(.13*c,.13*s,.05)])[0]; g=arr((.31*c+f[0],.31*s,f[1])); o=arr([c,s,0]); kn=(h+g)/2+o*.02+arr([0,0,.055+.3*f[1]])
        out.append((tube([h,kn,g+arr([0,0,.022]),g+o*.07+arr([-s*.04,c*.04,-.008])],[.045,.032,.020,.003],"root",8,4,.95,wobble=.14,seed=k),I)); out.append((tube([kn,kn+arr([-s*.06,c*.06,-.03]),kn+arr([-s*.09,c*.09,-.055])],[.014,.010,.002],"root",6,2,.6),I))
    for s in (1,-1): b=xf(B,[(.03,s*.20,.27)])[0]; out.append((tube([b,b+arr([.03,s*.09,-.02+.05*arms]),b+arr([.05,s*.15,.02+.13*arms]),b+arr([.03,s*.19,.0+.20*arms])],[.028,.022,.016,.003],"root",8,4,.85,wobble=.1),I))
    if puff is not None:
        r=np.random.RandomState(5)
        for k in range(14): a=k*2.4; d=lerp(.34,.60,puff)*r.uniform(.8,1.08); s=lerp(.10,.075,puff)*r.uniform(.6,1.3); out.append((PUFF[k%4],M((d*math.cos(a),d*math.sin(a),r.uniform(.12,.62)+.12*puff),(0,0,k*40),s)))
    return out
def pose(an,i,n):
    w=2*math.pi*i/n; s,c=math.sin(w),math.cos(w)
    if an=="idle": return build(z=.09,sq=1+.07*s,cap=(1-.04*s,1+.10*c),capr=(4*c,3*s,0),capz=.015*c,arms=.3+.3*s)
    if an=="walk":
        b=abs(s); ft=[(.09*math.cos(w+(math.pi if k%2 else 0)),.10*max(0,math.sin(w+(math.pi if k%2 else 0)))) for k in range(7)]
        return build(z=.08+.13*b,sq=.86+.26*b,lean=(9*c,6,0),cap=(1.06-.10*b,.88+.22*b),capr=(-8*c,-5+8*math.cos(2*w+1),0),capz=.05*(1-b)*(i%3==2)+.02*b,feet=ft,arms=.2+.9*b)
    if an=="windup": k=(.35,.7,1.)[i]; return build(z=.09,sq=1-.10*k,cap=(1+.18*k,1+.55*k),capr=(0,-3*k,0),capz=.02,face="hold",fat=1+.18*k,arms=.8*k)
    if an=="attack": return [build(z=.06,sq=.74,cap=(1.14,.60),face="puff",fat=1.05,puff=.0,arms=1.),build(z=.12,sq=1.12,cap=(.90,1.05),capz=.05,face="puff",fat=.94,puff=.6,arms=1.2),build(z=.09,sq=.96,cap=(.98,.95),face="puff",puff=1.,arms=.5)][i]
    return build(z=.10,sq=.84,lean=(10,-20,0),cap=(1.05,.85),capr=(14,-14,0),capz=.05,face="ouch",arms=1.3,feet=[(0,.08 if k in (0,6) else 0) for k in range(7)])
A=[("idle",4,6),("walk",6,12),("windup",3,6),("attack",3,10),("hurt",1,8)]; a=args()
render_char("puffer",pose,A,380,340,240,.40,test=eval(a[1]) if a and a[0]=="test" else None,only=a[0].split(",") if a else None)
