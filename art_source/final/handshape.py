"""Her hands: bones per gesture, one skin over all of them -> hands.npz. px; a LEFT hand: origin the wrist, fingers +x, back of the hand +z, thumb towards -y (the right one is its mirror). No Blender needed."""
import numpy as np,os
arr=lambda v: np.asarray(v,float); D2=np.radians; HERE=os.path.dirname(os.path.abspath(__file__))
MC=arr([(35,-10.5,1.5),(37.5,-3.4,3.),(35.5,3.6,2.2),(31.5,10.2,.2)]); MR=[4.9,5.1,4.8,4.3]          # knuckles, index to little finger
LN=arr([(22,15.5,12.5),(23.5,17,13),(21.5,15.5,12.5),(16.5,12,10.5)]); FR=arr([(4.7,4.0,3.2,1.25),(4.8,4.1,3.3,1.3),(4.5,3.9,3.1,1.25),(4.0,3.4,2.7,1.1)])*1.08
POSE=dict(          # per finger: sideways, then the bend of each joint; thumb as points; dev: the hand bent at the wrist towards the little finger
 hold=dict(f=[(-16,26,64,14),(0,34,66,30),(6,44,70,34),(11,54,74,36)],th=[(7,-7,-6),(17,-16.,-14),(31,-23.5,-18),(46.5,-23.5,-13.5)],dev=30.,pinch=(52.5,-21.7,-13.),sc=.90),
 hip=dict(f=[(-13,6,50,14),(-3,28,28,14),(6,34,24,14),(16,38,22,12)],th=[(7,-7,-6),(17,-13,-17),(26,-14,-27),(35,-11,-34)],dev=0.,sc=.80),
 open=dict(ln=(1.,.95,1.,1.22),f=[(-23,8,24,16),(-7,12,26,18),(9,12,26,18),(26,8,24,16)],th=[(7,-7.5,-4),(19,-18,-7),(29,-26,-8),(39.5,-30.5,-6.5)],dev=0.,sc=.86),
 swoon=dict(ln=(1.,.95,1.,1.18),f=[(-18,12,26,14),(-5,16,28,16),(8,16,28,16),(22,12,26,14)],th=[(7,-7.5,-4),(19,-16,-11),(30,-20,-16),(41,-20,-20)],dev=0.,sc=.86))
def bones(kind):
    """per finger: 4 points, the direction to the back of the finger at each"""
    P=POSE[kind]; o=[]
    for i,(sp,*fl) in enumerate(P["f"]):
        a=D2(sp); side=arr([-np.sin(a),np.cos(a),0]); d=arr([np.cos(a),np.sin(a),0]); up=arr([0,0,1.]); p=[MC[i]]; n=[up]
        for l,b in zip(LN[i],fl): t=D2(b); d,up=d*np.cos(t)-up*np.sin(t),up*np.cos(t)+d*np.sin(t); p.append(p[-1]+d*l*P.get("ln",(1,)*4)[i]); n.append(up)
        o.append((arr(p),arr(n),side))
    return o
def cone(Q,a,b,ra,rb):          # rounded cone between two points
    ba=b-a; l2=ba@ba; pa=Q-a; h=np.clip(pa@ba/l2,0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def field(Q,kind):
    P=POSE[kind]; w=[arr([-1,-3.6,0]),arr([-1,-1.2,.6]),arr([-1,1.4,.6]),arr([-1,3.6,0])]; palm=None
    for i in range(4): c=cone(Q,w[i],MC[i],5.0,MR[i]); palm=c if palm is None else smin(palm,c,5.)
    palm=smin(palm,cone(Q,arr([8,5,-4]),arr([25,8,-4.5]),4.5,4.2),6.)          # the heel of the hand
    B=bones(kind); F=[]
    for i,(p,n,s) in enumerate(B):
        f=None
        for k in range(3): c=cone(Q,p[k],p[k+1],FR[i,k],FR[i,k+1]); f=c if f is None else smin(f,c,1.2)
        F.append(f)
    t=arr(P["th"]); T=smin(smin(cone(Q,t[0],t[1],6.2,5.2),cone(Q,t[1],t[2],5.0,4.1),2.),cone(Q,t[2],t[3],4.1,1.2),1.5); o=smin(palm,T,5.5)
    fs=F[0]
    for f in F[1:]: fs=smin(fs,f,.5)
    return smin(o,fs,3.4)
def nets(D,o,h):          # surface nets: one point per cell the skin runs through
    s=D<0; c=np.zeros(tuple(np.array(D.shape)-1)); n=np.zeros_like(c); acc=np.zeros(c.shape+(3,)); cut=lambda a,ax,k: a.take(range(k,a.shape[ax]-1+k),ax)
    import itertools
    for ax in range(3):
        A=np.moveaxis(D,ax,0); a,b=A[:-1],A[1:]; x=(a<0)!=(b<0); t=np.where(x,a/np.where(x,a-b,1),0); u=[(ax+1)%3,(ax+2)%3]
        t=np.moveaxis(t,0,ax); x=np.moveaxis(x,0,ax)
        for i,j in itertools.product((0,1),(0,1)):
            sl=[slice(None)]*3; sl[u[0]]=slice(i,D.shape[u[0]]-1+i); sl[u[1]]=slice(j,D.shape[u[1]]-1+j); X=x[tuple(sl)]; Tt=t[tuple(sl)]; n+=X; acc[...,ax]+=X*Tt; acc[...,u[0]]+=X*i; acc[...,u[1]]+=X*j
    ok=n>0; idx=-np.ones(c.shape,int); idx[ok]=np.arange(ok.sum()); g=np.stack(np.nonzero(ok),-1); V=(g+acc[ok]/n[ok][:,None])*h+o; F=[]
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3; A=np.moveaxis(s,ax,0); x=np.moveaxis(A[:-1]!=A[1:],0,ax); f=np.stack(np.nonzero(x),-1); f=f[(f[:,u]>0)&(f[:,v]>0)&(f[:,u]<c.shape[u])&(f[:,v]<c.shape[v])]
        e=np.eye(3,dtype=int); q=[idx[tuple((f-a*e[u]-b*e[v]).T)] for a,b in ((1,1),(0,1),(0,0),(1,0))]; q=np.stack(q,-1); fl=~s[tuple(f.T)]; q[fl]=q[fl][:,::-1]; F+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    return V,np.vstack(F)
def make(kind,h=.95):
    ax=[np.arange(a,b,h) for a,b in ((-9,96),(-46,34),(-64,20))]; Q=np.stack(np.meshgrid(*ax,indexing="ij"),-1); D=np.concatenate([field(q,kind) for q in Q[:,None]],0); V,F=nets(D,arr([a[0] for a in ax]),h)
    for _ in range(2):          # back onto the skin
        e=.3; G=np.stack([field(V+arr(d)*e,kind)-field(V-arr(d)*e,kind) for d in np.eye(3)],-1); G/=np.linalg.norm(G,axis=1,keepdims=True)+1e-9; V=V-G*field(V,kind)[:,None]
    B=bones(kind); L=[]          # the pink edge of each finger: on the thumb's side of its back, from the knuckle nearly to the tip
    for i,(p,n,s) in enumerate(B):
        q=[]; nn=[]
        for k in range(3):
            for t in np.linspace(0,1,5)[(k>0):]: q.append(p[k]+(p[k+1]-p[k])*t); u=n[k+1]*(1-abs(t-.5)*0)+0; r=FR[i,k]+(FR[i,k+1]-FR[i,k])*t; d=u*.95-s*.30 if kind=="hold" and i else u*.80-s*.62; nn.append(d/np.linalg.norm(d)*r)
        q=arr(q)+arr(nn); a=MC[i]*.72+arr([0,0,MR[i]*.9]); L.append(np.vstack([a,q[:7] if kind=="hold" and i else q[:-3]]))
    if kind in ("open","swoon"):          # and on the palm's side, where her hand is seen from below
        for i,(p,n,s) in enumerate(B):
            q=[]
            for k in range(3):
                for t in np.linspace(0,1,5)[(k>0):]: d=-n[k+1]*.86-s*.52; q.append(p[k]+(p[k+1]-p[k])*t+d/np.linalg.norm(d)*(FR[i,k]+(FR[i,k+1]-FR[i,k])*t))
            L.append(arr(q)[2:-2])
    t=arr(POSE[kind]["th"]); d=arr([.25,-.75,.6]); d/=np.linalg.norm(d); L.append(np.stack([t[k]*(1-f)+t[k+1]*f+d*(R*(1-f)+R2*f) for k,R,R2 in ((0,6.2,5.1),(1,5.,4.1),(2,4.1,1.2)) for f in ((.3,.65) if k==0 else (0.,.35,.7))]))
    pin=arr(POSE[kind].get("pinch",(0,0,0))); c,s_=np.cos(D2(POSE[kind]["dev"])),np.sin(D2(POSE[kind]["dev"])); R=arr([[c,-s_,0],[s_,c,0],[0,0,1]])*POSE[kind]["sc"]          # bent at the wrist
    tips=arr([p[-1] for p,_,_ in B]+[t[-1]]); return dict(v=V@R.T,f=F,pin=R@pin,tips=tips@R.T,**{"l%d"%k:l@R.T for k,l in enumerate(L)})
if __name__=="__main__":
    o={}
    for k in POSE:
        m=make(k); print(k,len(m["v"]),"points; length",round(np.linalg.norm(m["tips"][1]),1)); o.update({k+"_"+a:b for a,b in m.items()})
    np.savez(os.path.join(HERE,"hands.npz"),**o)
