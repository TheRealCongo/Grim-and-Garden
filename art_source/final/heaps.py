"""What a beaten boss leaves: a steaming compost heap, already in flower, with their things sticking out. python ... -- duke | widow | morell | count"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
W_=args()[0] if args() else "count"
if W_=="duke": import duke as B
elif W_=="widow": import widow as B
elif W_=="morell": import morell as B
else:
    B=None; setup(16)
import scenery
from scenery import toadstool
mat("cmp1","#7d5f4a","#533b35",var=.7,ns=5,hatch=.4,spots=("#8a8a4a",5.,.62)); mat("cmp2","#94714f","#64483a",var=.7,ns=6,hatch=.35); mat("cmp3","#5e4540","#3c2c30",var=.6,ns=6,hatch=.4); mat("lfa","#87994c","#586b36",var=.6,spots=("#8a6538",7.,.60)); mat("lfb","#b08a48","#7c5a36",var=.6); gauze("stm_","#f2ebdd","#d9cec2",.30,1.,.0); mat("ylw","#e8c34e","#c08f34",var=.4,hatch=.1); mat("wht","#efe6cf","#c9b99c",var=.4,hatch=.15); mat("pnk","#cf7f8c","#96505f",var=.5,hatch=.15); mat("rb","#a94a48","#702f3a",var=.5); mat("bn","#e6d9b6","#b5a07a",var=.5,ns=4,hatch=.3); mat("slv","#c9ccd2","#868a98",var=.4,gloss=.7,hatch=.1); mat("silkh","#4f4560","#322a42",var=.45,ns=4,hatch=.3,gloss=.45); mat("silkb","#a24a62","#6e2f48",var=.4); mat("tdc","#c9784e","#8f4b3a",var=.5); mat("tds","#e7dcbd","#b9a684",var=.4); mat("wrt","#efe4c2",hatch=0)
def at(x,y,z): return RIGHT*x+TOWARD*y+arr([0,0,z])          # x right on screen, y towards the viewer
def pose_(x,y,z,up,roll=0.): return frame_z(at(x,y,z),RIGHT*up[0]+TOWARD*up[1]+arr([0,0,up[2]]),TOWARD)@M(rot=(0,0,roll))
R0,H0=.74,.50
top=lambda x,y: H0*math.sqrt(max(0.,1-(x*x+y*y)/(R0*R0)))
def heap(seed):
    r=np.random.RandomState(seed); G=[ball((R0,R0,H0),"cmp1",34,16,.13,seed,1.).d(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],-.02)],-1))]
    for k in range(80):
        a=r.uniform(0,6.283); q=R0*math.sqrt(r.rand())*1.04; x,y=q*math.cos(a),q*math.sin(a); s=r.uniform(.05,.105); G.append(ball((s*1.25,s*.9,s*.7),("cmp1","cmp2","cmp1","cmp3")[k%4],10,7,.18,k,.75).x(tuple(at(x,y,top(x,y)*.96+.01)),(r.uniform(-30,30),r.uniform(-30,30),r.uniform(0,180))))
    for k in range(22): a=r.uniform(0,6.283); q=R0*r.uniform(.35,1.0); x,y=q*math.cos(a),q*math.sin(a); G.append(leaf(r.uniform(.13,.20),.06,("lfa","lfb")[k%2],r.uniform(-.6,.4),.35,.010,jag=.12,nu=9,nv=5,seed=k).x(tuple(at(x,y,top(x,y)+.04)),(r.uniform(-20,20),r.uniform(-25,25),r.uniform(0,360))))
    for k in range(3): a=r.uniform(-.4,.4)+k*2.1; G.append(tube([tuple(at(.55*math.cos(a),.55*math.sin(a),.30)),tuple(at(.72*math.cos(a+.1),.72*math.sin(a+.1),.10)),tuple(at(.95*math.cos(a+.3),.95*math.sin(a+.3),.0))],[.030,.022,.004],"cmp3",7,4,.8))
    return G
def wisp(x,y,z,s,k):          # steam: two ribbons winding about each other, wide and thin like breath
    g=[]
    for q in (0,1):
        f=lambda t,q=q: at(x+s*(.10+.05*t)*math.sin(t*6.6+k+q*2.6)*(.35+.65*t),y,z+(.66+.10*q)*s*t)
        g.append(tube([tuple(f(t)) for t in np.linspace(0,1,14)],[.004]+[.050*s*math.sin(math.pi*min(1,(t+.06)/1.06))**.8+.004 for t in np.linspace(0,1,14)[1:-1]]+[.003],"stm_",9,3,0.))
    return gsum(g)
def flower(x,y,m="ylw",c="wht",s=.10,h=.20,n=5,k=0):
    z=top(x,y); b=at(x,y,z-.02); t=at(x*1.12+.02*math.sin(k),y*1.10,z+h); g=[tube([b,lerp(b,t,.5)+arr([.012,.01,0]),t],[.014,.011,.010],"lfa",7,3,.8),leaf(s*1.3,s*.45,"lfa",-.5,.3,.010,nu=8,nv=5).x(tuple(lerp(b,t,.35)),(0,-15,k*77))]
    F=frame_z(t,TOWARD*.55+RIGHT*(.35*x)+arr([0,0,1.])); return gsum(g+[leaf(s,s*.42,m,.45,.35,.010,[.45,.9,1,.9,.5,.08],8,5,ink=.75,seed=j).x(m=F@M(rot=(0,-14,j*360/n+k*20))) for j in range(n)]+[ball(s*.24,c,8,6,.08,ink=.6).x(m=F@M((0,0,s*.10)))])
def shroom(x,y,h,k,c="tdc"): return toadstool(h,h*.52,h*.15,c,"wrt",k,.7,5,skirt=False).x(tuple(at(x,y,top(x,y)-.02)),(6*math.sin(k*3),6*math.cos(k*3),0))
I=np.eye(4)
def duke():
    P=[(gsum(heap(3)),I)]; g=[]
    for k in range(3): g.append(tube([((.485+.030*math.cos(a*5+k*2.09))*math.cos(a),(.485+.030*math.cos(a*5+k*2.09))*math.sin(a),.035*math.sin(a*5+k*2.09)) for a in np.linspace(0,2*math.pi,31)[:-1]],.026,"crown",7,2,.9,closed=True))
    for k in range(9): a=k*.698; h=(.32 if k%2==0 else .20); c,s=math.cos(a),math.sin(a); g+=[tube([(c*.485,s*.485,-.02),(c*.52,s*.52,h*.5),(c*.515,s*.515,h)],[.032,.023,.003],"crown",8,3,.95),tube([(c*.47,s*.47,h*.42),(c*.56,s*.56,h*.42)],.011,"crown",6,1,.7)]
    P.append((gsum(g),pose_(-.14,.10,.60,(-.38,.62,1.),20)@M(sc=.90))); P.append((B.W1,at_m(.50,-.05,.42)))
    P.append((B.leaves(.10,.05).x((0,0,-.86)) if False else gsum([leaf(L,.10,m,-.5,.35,.014,[.12,.35,.55,.95,.80,1.05,.85,.60,.05],15,7,.2,j).x(tuple(at(-.16,-.06,.52)),(0,-el,az)) for j,(az,el,L,m) in enumerate(((150,40,.34,"lfa"),(200,60,.36,"lfb"),(95,55,.34,"lfa")))]),I))
    return P+[(flower(x,y,"ylw","wht",s,h,4,k),I) for k,(x,y,s,h) in enumerate(((.10,.52,.10,.14),(.30,.42,.085,.20),(-.48,.38,.095,.16),(-.60,.02,.08,.18),(.60,.28,.08,.10),(-.20,.62,.075,.10)))]+[(wisp(.20,-.10,.56,.95,0.),I),(wisp(-.50,-.24,.44,.75,2.),I)]
def at_m(x,y,z): return pose_(x,y,z,(.35,.92,.22))@M(rot=(90,0,0)) if W_=="duke" else pose_(x,y,z,(0,0,1))
def widow():
    P=[(gsum(heap(5)),I)]
    def fall(U,V):          # the veil has come down over the heap
        a=V*6.2832; hem=1+.07*np.sin(a*7)+.05*np.sin(a*3+1); r=U*.80*hem; x=r*np.cos(a)-.06; y=r*np.sin(a)*.95-.06; q=np.clip(1-(x*x+y*y)/.70,0,1); z=.055+.56*np.sqrt(q)+.030*np.sin(a*11+U*3)*U; p=np.stack([RIGHT[i]*x+TOWARD[i]*y+(z if i==2 else 0) for i in range(3)]); return p[0],p[1],p[2]
    A=np.linspace(0,1,97)[:-1]; hem=np.stack(fall(np.ones(96),A),-1); P+=[(sheet(fall,"vmid",18,97,.004,0.)+tube(hem,.0125,"hemw",6,1,.8,closed=True)+tube(np.stack(fall(np.full(96,.93),A),-1),.006,"hemw",5,1,.3,closed=True),I)]
    P.append((B.CROWN.x((-.07,0,-(2.085-B.Z0))),pose_(-.10,.02,.62,(-.30,.38,1.),10)@M(sc=1.12)))
    for k,(x,y,ux,uy,L) in enumerate(((.42,-.15,.55,-.1,.95),(.58,.12,.85,.25,.62),(-.55,-.12,-.75,-.1,.80),(.16,-.34,.10,-.3,.92))): b=at(x*.8,y,top(x*.8,y)-.10); d=RIGHT*ux+TOWARD*uy+arr([0,0,1.]); d/=np.linalg.norm(d); P.append((B.cn([b,b+d*L*.45+RIGHT*.05,b+d*L*.8+RIGHT*(.16 if ux>0 else -.16),b+d*L*.85+RIGHT*(.34 if ux>0 else -.34)-arr([0,0,.06])],.038,k+3,9,"wb",2.2,.10),I))
    P+=[(B.rose(s,"bk1","bk2",13,k+2).x(m=pose_(x,y,top(x,y)+.06,(x*.8,.7,1.))),I) for k,(x,y,s) in enumerate(((.30,.50,.115),(-.36,.52,.10),(.02,.66,.085),(.58,.32,.085)))]
    return P+[(wisp(.14,-.10,.86,.85,0.),I),(wisp(-.44,-.20,.58,.8,2.),I)]
def morell():
    P=[(gsum(heap(7)),I),(B.IRON,pose_(-.24,.06,.42,(-.50,.42,1.),-90)@M(sc=.98)),(B.TRU,pose_(.34,-.02,.36,(.62,.18,1.),10)@M(sc=1.02))]
    P+=[(B.medal(k,at(x,y,top(x,y)+.05),0.).x((0,0,0)) if False else medal_(k,x,y),I) for k,(x,y) in enumerate(((.10,.56),(.34,.52)))]
    P+=[(shroom(x,y,h,k),I) for k,(x,y,h) in enumerate(((-.56,.30,.20),(-.44,.50,.15),(.62,.24,.17),(-.10,.64,.13),(.50,.42,.12),(.02,-.10,.30),(.12,-.02,.20)))]+[(flower(x,y,"wht","ylw",s,h,6,k),I) for k,(x,y,s,h) in enumerate(((.24,.38,.075,.13),(-.66,.06,.075,.14),(.66,.02,.07,.13)))]
    return P+[(wisp(.02,-.16,.66,.95,0.),I),(wisp(-.52,-.24,.52,.8,2.),I)]
def medal_(k,x,y): g=B.medal(k,(0,0,0),0.); return g.x(m=pose_(x,y,top(x,y)+.075,(0,.8,.8))@M(rot=(0,-90,0),sc=1.7))
def topper():
    q=[(.245,.0),(.232,.10),(.228,.30),(.250,.50),(.285,.62),(.278,.635),(.12,.628),(0,.63)]; g=[lathe(q,"silkh",32,.014,3,3),lathe([(.243,.02),(.252,.03),(.246,.125),(.236,.13)],"silkb",32,.01),lathe([(0,.02),(.24,.02)],"cmp3",20,0,ink=0)]
    def brim(U,V): a=V*6.2832; r=lerp(.225,.43,U); return r*np.cos(a),r*np.sin(a),.004+.11*U*U*np.abs(np.sin(a))**1.6-.03*U*np.abs(np.cos(a))
    dent=lambda v:np.stack([v[:,0]*(1-.10*np.exp(-((v[:,2]-.34)/.09)**2)*(v[:,0]>0)),v[:,1],v[:,2]],-1); return gsum(g).d(dent)+sheet(brim,"silkh",7,57,.024,1.)+gsum([ball((.02,.06,.05),"cmp2",10,7,.12,ink=.8).x((.232,.03,.40)),leaf(.22,.06,"lfa",-.4,.3,.010,nu=9,nv=5).x((.22,-.08,.09),(0,-60,-25))])
def count():
    P=[(gsum(heap(9)),I),(topper(),pose_(-.12,.04,.44,(-.30,.24,1.),-80)@M(sc=1.12))]
    def cut(t):
        if t==0: return gsum([tube([(0,0,-.1),(0,0,.24)],[.022,.018],"slv",7,2,.9),tube([(0,-.06,.40),(0,-.055,.28),(0,.055,.28),(0,.06,.40)],.015,"slv",6,3,.8),tube([(0,0,.24),(0,0,.40)],.014,"slv",6,1,.8)])
        if t==1: return gsum([tube([(0,0,-.1),(0,0,.22)],[.018,.016],"slv",7,2,.9),ball((.018,.06,.08),"slv",12,9,0).x((0,0,.29))])
        return gsum([tube([(0,0,-.1),(0,0,.28)],[.028,.022],"bn",8,2,.9)]+[ball(.038,"bn",8,6,.05,ink=.8).x((0,q*.028,.285)) for q in (1,-1)])
    P+=[(cut(t),pose_(x,y,top(x,y)-.02,(ux,uy,1.),r)@M(sc=1.4)) for t,x,y,ux,uy,r in ((0,.38,-.04,.45,.1,75),(1,.54,.14,.7,.25,80),(2,-.58,.06,-.7,.1,90),(0,-.42,.42,-.35,.5,100),(2,.30,.44,.35,.55,70))]
    P+=[(flower(x,y,"pnk","ylw",s,h,7,k),I) for k,(x,y,s,h) in enumerate(((.10,.56,.095,.13),(-.22,.60,.08,.10),(.56,.36,.085,.13),(-.62,.26,.08,.13)))]
    return P+[(wisp(.24,-.14,.62,.95,0.),I),(wisp(-.50,-.20,.52,.85,2.),I)]
def split_count():
    """heap_count in layers for the Count's end: _bare (no hat), _hat (what is seen of it as it lies there), _hat_whole (for the flight). All in the frame of heap_count, GG_SCALE times as large."""
    import cleft; cleft.holdout(); h=flat("holdink","#000000",cull=True); T=h.node_tree; T.nodes.clear(); T.links.new(T.nodes.new("ShaderNodeHoldout").outputs[0],T.nodes.new("ShaderNodeOutputMaterial").inputs[0]); h.use_backface_culling=True
    P=count(); hat=[P[1]]; rest=[P[0]]+P[2:]; solid=[(Geo(g.v,g.f,"holdout",g.st,g.ink,g.tc),m) for g,m in rest[:-2]]          # the last two are steam, behind the hat
    e=json.load(open(os.path.join(ART,"sprites.json")))["props"]["heap_count"]; w,h_,ax,ay=(v*UP for v in e["size"]+e["anchor"]); camera(420*UP,460*UP,330*UP)
    for n,q,b in (("_bare",rest,.86),("_hat",hat+solid,0),("_hat_whole",hat,0),("_again",P,.86)):
        place(q,[0],420*UP); f=os.path.join(TMP,"p_heap_count%s.png"%n); shoot(f); a=readpng(f); a=over(a,blob(460*UP,420*UP,210*UP,330*UP,b,.3)) if b else a; x,y=210*UP-ax,330*UP-ay; c=a[y:y+h_,x:x+w]
        print(n,"cut off at the frame:",round(float(a[...,3].sum()-c[...,3].sum()),1))
        writepng(os.path.join(TMP if n=="_again" else ART,"heap_count%s.png"%n),c)
        if n!="_again": manifest("props","heap_count"+n,{"file":"heap_count%s.png"%n,"size":[w,h_],"anchor":[ax,ay],**({"sharp":UP} if UP>1 else {})})
if __name__=="__main__":
    if len(args())>1 and args()[1]=="split": split_count()
    else: render_prop("heap_"+W_,globals()[W_](),420,460,330,.86)
