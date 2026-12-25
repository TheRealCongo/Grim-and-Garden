"""The Widow as in Congo's picture (rose queen): half bride, half spider. Models face +X, +Y is her left, +Z up, like all the others.
All measures are pixels of the picture (896 x 1119); S turns them into units. The camera of the picture stands PH degrees to her left, EL high."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); FINAL = os.environ.get("GG_FINAL", HERE); sys.path.insert(0, FINAL)
from gg import *
import json, head2
S = .0036; PH = 40.; EL = math.radians(12); X0,Y0 = 285.,1045.; sE,cE = math.sin(EL),math.cos(EL); D2 = np.radians
AT,AH = 4.,17.          # how far torso and head look past the painter, to her right
def tp(x, y, xf=0., al=AT):
    """a point of the picture, xf in front of the axis of the torso -> torso frame (px)"""
    c,s = math.cos(D2(al)),math.sin(D2(al)); r = x-X0; Y = (r+xf*s)/c; d = Y*s+xf*c; return arr([xf,Y,((Y0-y)+d*sE)/cE])
NK = tp(281,250,-6)
def hp(x, y, xf=0.):          # the same for the head, whose axis is the neck
    c,s = math.cos(D2(AH)),math.sin(D2(AH)); ct,st = math.cos(D2(AT)),math.sin(D2(AT)); r = x-X0-(NK[1]*ct-NK[0]*st); Y = (r+xf*s)/c; d = Y*s+xf*c+NK[1]*st+NK[0]*ct; return arr([xf,Y,((Y0-y)+d*sE)/cE-NK[2]])
def wp(x, y, d=0.):          # ... and in the frame of the spider, d towards the painter
    c,s = math.cos(D2(PH)),math.sin(D2(PH)); r = x-X0; return arr([-s*r+c*d, c*r+s*d, ((Y0-y)+d*sE)/cE])
def pic(p):          # spider frame (px) -> picture
    c,s = math.cos(D2(PH)),math.sin(D2(PH)); p = arr(p); r = -s*p[...,0]+c*p[...,1]; d = c*p[...,0]+s*p[...,1]; return np.stack([X0+r, Y0-(p[...,2]*cE-d*sE), d],-1)
rz = lambda a: M(rot=(0,0,a))
TWP = PH-AT; HM = M(tuple(NK*S),(0,0,AT-AH))          # the picture's pose: torso turned to the painter, head a little less
# ---- shorthand in pixels
def B_(r, m, p=(0,0,0), rot=(0,0,0), seg=16, rings=10, w=.0, ink=1., m4=None, fn=None):
    g = ball(tuple(arr([r]*3 if np.isscalar(r) else r)*S), m, seg, rings, w, 3, ink, fn=fn); return g.x(m=m4) if m4 is not None else g.x(tuple(arr(p)*S),rot)
def T_(P, R, m, seg=9, sm=4, ink=1., flat=1., closed=False): return tube(arr(P)*S, [r*S for r in R] if not np.isscalar(R) else R*S, m, seg, sm, ink, flat, closed)
def L_(P, w, m="inkline", sm=4): return stroke(arr(P)*S, w*S, sm, m)
def surf(fn, m, nu, nv, th=2., ink=1., back=None): return sheet(lambda U,V: [q*S for q in fn(U,V)], m, nu, nv, th*S, ink, back)
class Rows:
    """horizontal cuts: y, left and right outline in the picture, depth in front of and behind the axis, place of the axis"""
    def __init__(s, rows, to=tp, al=AT):
        c,q = math.cos(D2(al)),math.sin(D2(al)); o = []
        for y,xl,xr,f,b,x0,*e in rows:
            w = (xr-xl)/2; a = math.sqrt(max(w*w-((f+b)/2*q)**2,1.))/c; m = to((xl+xr)/2,y,x0); row = [m[2],m[1],a,f,b,x0]
            for xe in e:          # angle whose point lies at xe in the picture
                t = np.radians(np.linspace(-88,88,353)); X = x0+f*np.cos(t); Y = m[1]+a*np.sin(t); r = Y*c-X*q; tgt = to(xe,y,0)[1]*c; row.append(math.degrees(t[np.argmin(np.abs(r-tgt))]))
            o.append(row)
        s.k = arr(o); s.q = spline(s.k,10)
    def at(s, z):
        q = s.q[np.argsort(s.q[:,0])]; return [np.interp(z,q[:,0],q[:,i]) for i in range(1,q.shape[1])]
    def pt(s, z, a, off=0.):
        cy,w,f,b,x0 = s.at(z)[:5]; c,n = np.cos(a),np.sin(a); return x0+(np.where(c>0,f,b)+off)*c, cy+(w+off)*n, z+0*a
    def z(s, y, to=tp): return np.interp(arr(y), arr(s.ys), s.k[:,0])
def rows(R, to=tp, al=AT): r = Rows(R,to,al); r.ys = [q[0] for q in R]; return r
# ---- materials
def plain(g):          # bare skin in clean flat tones: no paper grain (it lies on tc)
    k = np.zeros(len(g.v),bool); m = np.array([x in ("skin","arm","shade") or x.startswith("face") for x in g.m]); k[g.f[m].ravel()] = True; g.tc = np.where(k[:,None],0.,g.tc); return g
def net(name, c, c2, alpha, fold, line):          # gauze() without its stains and cracks, and with folds one can see through
    m = mat(name,c,c2,var=.15,ns=4.,hatch=0,edge=0,flatlit=.25); T = NT.__new__(NT); T.t = m.node_tree; out = next(n for n in T.t.nodes if n.type=="OUTPUT_MATERIAL"); em = out.inputs[0].links[0].from_socket
    st = T.n("ShaderNodeAttribute", attribute_name="st").outputs["Vector"]; v = T.n("ShaderNodeTexVoronoi", {"Vector":st,"Scale":1.}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    f = T.m("SUBTRACT",1.,T.ss(v,.02,.07)); fr = T.n("ShaderNodeLayerWeight", {"Blend":.4}).outputs[1]; al = T.m("MAXIMUM",T.m("MULTIPLY",f,line),T.m("ADD",alpha,T.m("MULTIPLY",T.ss(fr,.35,.95),fold)),clamp=True)
    T.t.links.new(T.n("ShaderNodeMixShader", {0:al,1:T.n("ShaderNodeBsdfTransparent").outputs[0],2:em}).outputs[0],out.inputs[0]); m.surface_render_method = "BLENDED"; m.use_transparency_overlap = True; return m
def bank():
    t = dict(tn=.08); FT = {"face"+l:readpng(os.path.join(HERE,"face2_%s.png"%l))[::-1,:,:3] for l in ("calm","half","shut")}; FT["eye"] = readpng(os.path.join(HERE,"eye2.png"))[::-1,:,:3]
    mat("skin","#f1c1df","#e2b4dc",var=.08,ns=3,hatch=0,edge=.35,flatlit=.92,**t); mat("arm","#f1c1df","#e2b4dc",var=.08,ns=3,hatch=0,edge=.35,flatlit=.72,**t); [mat(k,"#efc9e0",hatch=0,edge=.0,flatlit=1.,tex=image(k,v)) for k,v in FT.items()]; mat("shade","#c795cb",hatch=0,edge=0,flatlit=1.,**t); mat("lash","#1d1020",hatch=0,edge=0,flatlit=1.,tn=0.)
    mat("corset","#6a102e","#460a22",var=.5,ns=4,hatch=.34,**t); mat("skirt","#7c1437","#510d2a",var=.5,ns=4,hatch=.34,**t); mat("trim","#7b4a62","#573349",var=.4,hatch=.1,**t); mat("glove","#54162d","#32101f",var=.5,ns=5,hatch=.30,**t)
    mat("hair","#432349","#29142f",var=.5,ns=4,hatch=.30,**t); mat("hairin","#1f1228",hatch=0,edge=0,**t); mat("hairhi","#7d5089",hatch=0,edge=0,**t)
    mat("body","#632c5a","#3e1a38",var=.55,ns=3.5,hatch=.36,**t); mat("abd","#662f5f","#411f40",var=.55,ns=3.,hatch=.36,**t); mat("web","#a873b0",hatch=0,edge=0,flatlit=.4,**t)
    mat("leg","#57294f","#361a34",var=.55,ns=5,hatch=.30,**t); mat("rim","#e79bb0",hatch=0,edge=0,flatlit=.35,**t); mat("rimg","#c9788f",hatch=0,edge=0,flatlit=.45,**t); mat("thorn","#f0cf9f","#c79a78",var=.4,hatch=.08,**t)
    mat("red","#d3233f","#9c1433",var=.45,ns=4,hatch=.16,**t); mat("redl","#d9606f",hatch=0,edge=0,**t); mat("redd","#6d0d25",hatch=0,edge=0,**t); mat("hour","#de2440","#b81534",var=.3,hatch=.05,flatlit=.35,**t); mat("spur","#c58799","#8a5269",var=.4,hatch=.12,**t); mat("spike","#4a2b44","#2c1a2b",var=.5,hatch=.2,**t)
    mat("pearl","#eab4c0","#c98a9c",var=.3,hatch=0,**t); mat("lacep","#c9909c","#9c6878",var=.3,hatch=0,**t); mat("bead","#3a2236",hatch=0,gloss=.4,**t); mat("gem","#e0273a",hatch=0,gloss=.7,**t); mat("stem","#7c8a5c","#566041",var=.5,hatch=.15,**t)
    for n,k in (("skirt",.25),("corset",.25),("glove",.4),("skin",0.),("abd",.6),("body",.6),("hair",.4),("red",.3),("leg",.6)):          # her dress is kept: hardly any stains and cracks
        for q in bpy.data.materials[n].node_tree.nodes:
            if q.type=="MATH" and q.operation=="MULTIPLY" and any(abs(q.inputs[1].default_value-v)<1e-4 for v in (.34,.62)): q.inputs[1].default_value *= k
    net("veil","#a097ac","#7b7089",.20,.14,0.); net("lace","#4d3654","#3a2740",.30,.2,.9)
# ---- the woman
BODY = rows([(196,270.0,297.0,9,12,-17),(222,268.0,298.0,11,14,-13),(238,267.5,298.0,13,15,-9),(250,266.9,298.1,15,15,-6),(259,263.7,300.3,16,17,-5),(267,254.1,309.9,18,20,-7),(275,240.3,323.7,20,23,-8),(284,226.6,336.4,22,25,-8),(296,219.9,342.1,25,27,-7),(310,223.3,339.7,29,28,-5),(325,225.8,336.2,34,29,-3),(350,225.0,339.0,40,29,0),(372,230.0,331.0,38,28,0),(392,238.0,315.1,32,26,0),(415,243.5,299.6,27,24,0),(440,246.0,290.0,24,22,0),(462,244.0,290.1,24,23,0),(480,235.0,298.0,28,28,0),(500,217.0,319.5,40,42,0),(525,197.0,337.0,56,58,0),(560,176.0,355.0,75,78,0),(590,163.0,368.0,88,91,0),(612,159.0,372.0,93,96,0),(645,163.0,369.0,92,95,0)])
Zy = lambda y: BODY.z(y)
TN = sE/cE
def bust(P, a, k=1.):
    X,Y,Z = P; c = BODY.at(Zy(350))[0]; g = sum(np.exp(-((Y-c-s*27)/20)**2) for s in (1,-1)); return X+k*11*g*np.exp(-((Z-Zy(352))/18)**2)*(np.cos(a)>0), Y, Z
def torso():
    z0,z1 = Zy(384),Zy(196)
    def fn(U,V): z = z1+(z0-z1)*U; a = V*2*math.pi+math.pi; return bust(BODY.pt(z,a,-5*np.clip((Zy(338)-z)/(Zy(338)-Zy(356)),0,1)),a)
    g = [surf(fn,"skin",46,49,2.)]
    def fs(U,V): a = V*2*math.pi+math.pi; zz = Zy(196)+(Zy(250+7*np.cos(a-.5))-Zy(196))*U; return bust(BODY.pt(zz,a,2.4),a)          # the shadow of her jaw on the neck, one clean edge
    g.append(surf(fs,"shade",8,49,.4,0.))
    on = lambda y,a,o=1.: arr(bust(BODY.pt(Zy(y)+BODY.at(Zy(y))[2]*math.cos(a)*TN,arr(a),o),arr(a)))
    for s in (1,-1): g.append(L_([on(279,s*.55),on(282,s*.30),on(284,s*.13)],1.2,"shade"))
    g.append(L_([on(329,.02,1.5),on(338,-.01,1.5),on(346,.0,1.5)],1.5,"shade"))
    A = np.linspace(0,2*math.pi,44,endpoint=False)          # beads
    for t in A: f = max(0.,1-abs((t+math.pi)%(2*math.pi)-math.pi)/1.15); y = 263+20*f**1.2; g.append(B_(3.1,"bead",on(y,t,3.),seg=7,rings=5,ink=0))
    p = on(293,0.,3.5); g += [B_((3.,7.5,9.5),"bead",p,seg=12,rings=8,ink=.3),B_((3.,5.2,7.),"gem",p+[2.6,0,0],seg=12,rings=8,ink=0)]
    return gsum(g)
def corset():
    def top(a):          # sweetheart: two arcs and a dip between them
        b = np.abs((a+math.pi)%(2*math.pi)-math.pi); return np.interp(b,[0,.10,.30,.62,.95,1.35,2.2,3.15],[347,341,327,318,321,331,340,342])
    def bot(a): b = np.abs((a+math.pi)%(2*math.pi)-math.pi); return np.interp(b,[0,.35,.9,1.6,2.4,3.15],[519,503,486,482,488,500])
    def fn(U,V):
        a = V*2*math.pi+math.pi; y = top(a)+(bot(a)-top(a))*U; z = Zy(y); z = z+BODY.at(z)[2]*np.cos(a)*TN; return bust(BODY.pt(z,a,3.),a,1.)
    g = [surf(fn,"corset",40,61,4.)]; at = lambda y,a,o=5.: arr(bust(BODY.pt(Zy(y)+BODY.at(Zy(y))[2]*math.cos(float(a))*TN,arr(float(a)),o),arr(float(a)))); A = np.linspace(0,2*math.pi,49)[:-1]
    g.append(T_([at(top(arr(a)),a,3.5) for a in A],2.6,"trim",6,1,.7,closed=True)); g.append(T_([at(bot(arr(a))-1,a,4.5) for a in A],2.0,"trim",6,1,.7,closed=True))
    for s in (1,-1):
        for a0,a1 in ((.60,.42),(1.45,1.45),(2.45,2.55)): g.append(T_([at(lerp(float(top(arr(s*a0)))+2,float(bot(arr(s*a1)))-4,u),s*lerp(a0,a1,u),5.5) for u in np.linspace(0,1,9)],1.4,"trim",5,2,0.))
        g.append(L_([at(y,s*a,5.5) for y,a in ((376,.08),(383,.30),(381,.62),(370,.95))],1.3,"redd"))
    for y in (391,410,428,446,464,481,498): g.append(B_((2.6,4.0,4.0),"pearl",at(y,0.,6.),seg=9,rings=6,ink=.55))
    return gsum(g)
NP = 12
def skirt():
    fr = lambda a: np.abs((a*NP/(2*math.pi)+.5)%1-.5)*2          # 0 on the point of a panel, 1 between two
    hem = lambda a: 606+30*(1-fr(a)**1.25)-15*(1-np.cos(a))
    def P(u, a, o=0.): y = 474+(hem(a)-474)*u; X,Y,Z = BODY.pt(Zy(y),a,o); k = 1+u*(.055*(1-fr(a)**2)-.045); return X*k,Y*k,Z
    g = [surf(lambda U,V: P(U,V*2*math.pi+math.pi),"skirt",24,12*NP+1,4.)]
    for i in range(NP):
        a = (i+.5)*2*math.pi/NP; g.append(L_([arr(P(arr(u),arr(a),2.2)) for u in np.linspace(.12,.97,8)],1.9,"redd",3)); t = i*2*math.pi/NP; g.append(B_((3.2,4.8,4.8),"pearl",m4=M(tuple(arr(P(arr(.905),arr(t),4.))*S),(0,0,math.degrees(t))),seg=9,rings=6,ink=.6))
        g.append(T_([arr(P(arr(u),arr(t-.05),2.6)) for u in np.linspace(.15,.72,6)],[.4,1.0,1.2,1.0,.7,.3],"redl",5,2,0.) if i%2 else None)
        for q in np.linspace(-.95,.95,13): b = t+q*math.pi/NP; g.append(B_((1.4,2.5,2.7),"lacep",arr(P(arr(1.012),arr(b),.3)),seg=6,rings=5,ink=.28))
    return gsum(g)
# ---- head, built after Congo's specification (head2.py): skin with an open slit for each eye, eyeballs, lid edges, brows, mark; one for every state of the lids
HFIT = json.load(open(os.path.join(HERE,"headfit2.json"))); TF = dict(np.load(os.path.join(HERE,"head2.npz")))
def head(lid, prof=False, jaw=False):          # prof: for the two side views, with ink on the lips and without the bulge of the far eye
    v,f_,sa = [TF[lid+n] for n in ("_v","_f","_st")]; v = jawv(v,jaw) if jaw else v; k = head2.H*S; q = np.abs(sa[:,0]); st = np.stack([np.clip((sa[:,0]/D2(110)+1)/2,.004,.996),sa[:,1]],-1); fl = lambda v: np.concatenate([v[:,:2],v[:,2:]-.42*np.clip(v[:,2:]-.745,0,None)],-1)*[1,1,1]; fl0 = fl; fl = lambda v: (lambda w: np.concatenate([np.where(w[:,:1]<0,w[:,:1]*(1-.46*np.clip((w[:,2:]-.42)/.25,0,1)),w[:,:1]),w[:,1:]],-1))(fl0(v))          # the skull stays under her hair
    ink = .30+.70*np.clip((np.degrees(q)-50)/25,0,1); ink = np.maximum(ink,1.-.7*np.clip(sa[:,1]/.05-.6,0,1)); ink = np.where(((q<D2(38))&(sa[:,1]>.11)&(sa[:,1]<.255))|(sa[:,1]<.36),.0,ink); sd = 1 if prof=="R" else -1; ink = np.where((q<D2(50))&(sa[:,1]>.26),np.where(sa[:,0]*sd<-.10,0.,.85),ink) if prof else ink; g = [Geo(fl(v)*k,f_,"face"+lid,st,ink)]
    def band(R): n,m = R.shape[:2]; i = (np.arange(n-1)[:,None]*m+np.arange(m-1)).ravel(); f = np.vstack([np.stack([i,i+1,i+m+1],1),np.stack([i,i+m+1,i+m],1)]); return Geo(R.reshape(-1,3)*k,np.vstack([f,f[:,::-1]]),"lash",ink=0.)
    g += [band(TF["%s_rim%d"%(lid,i)]) for i in range(4)]+[band(TF["brow%d"%i]) for i in (0,1)]+[ball(.0135*k,"lash",10,8,0.,ink=0.).x(tuple(TF["mark"]*k))]
    r,p,y,ty,tz,sc = HFIT; g = gsum(g)
    if prof:          # lips in profile: one line along their outline as this side sees it
        n_,m_ = TF["shape"].astype(int); W_ = v[:n_*m_].reshape(n_,m_,3); d = 7 if prof=="R" else 3; q_ = (rotm(0,0,-45-45.*(d-1))@(rz(REST["tw"])@M((0,0,0),tuple(arr(REST["hd"])+TURN[d]))@M((0,0,0),HFIT[:3]))[:3,:3]).T; f = q_@RIGHT*(1 if d==7 else -1); A_ = W_.reshape(-1,3); W_ = W_[(W_[:,m_//2,2]>.100)&(W_[:,m_//2,2]<.285)]; W_ = W_[:,m_//4:-m_//4]; P = W_[np.arange(len(W_)),np.argmax(W_@f,1)]
        if jaw:          # below the seam of the lips the line follows the outline as the camera sees it, down to where the ink of the jaw begins
            h = A_@(q_@CUP); y0,y1 = [h[(np.abs(A_[:,2]-z)<.004)&(A_@f>(A_@f)[np.abs(A_[:,2]-z)<.004].max()-.004)].mean() for z in (.078,.158)]; Y = np.linspace(y0,y1,12); m = (A_[:,2]>.04)&(A_[:,2]<.24); B = A_[m]; hb = h[m]; Q = []
            for y_ in Y: j = np.nonzero(np.abs(hb-y_)<.004)[0]; Q.append(B[j[np.argmax(B[j]@f)]])
            P = np.vstack([Q,P[P@(q_@CUP)>y1+.004]])
        ker = np.ones(5)/5; P = np.stack([np.convolve(np.pad(P[:,i],2,"edge"),ker,"valid") for i in range(3)],-1)[::2]; g = gsum([g,tube(P*k,[1.5*S*min(1,.35+min(j,len(P)-1-j)/5) for j in range(len(P))],"lash",7,2,0.,1.,False)])
        v = g.v/k; w = np.clip((sd*v[:,1]-.03)/.05,0,1)*np.clip((v[:,2]-.36)/.05,0,1)*np.clip((.74-v[:,2])/.05,0,1); g.v = g.v-np.outer(w*.075*k,[1.,0,0])
    g.v = g.v*sc; return g.x(m=M((-4*S,ty*S,tz*S),(r,p,y)))
def flatter(g):          # rows 3 to 7: the top of the skull stays under the lowered crown; nothing changes below the roses
    def fn(v): z = v[:,2]/S; v[:,2] = np.where(z>SKULL,SKULL+(z-SKULL)*.25,z)*S; return v
    return g.d(fn)
SKULL = 122.
JAW = float(os.environ.get("JAW",".07"))          # rows 3 to 7: how far the tip of her chin goes back, in head heights; nothing above the upper lip moves
def jawv(v, share=1.):          # the lower jaw alone: all of it at the chin, less and less up to the mouth and back to the ear, so the line from chin to ear is only pressed together and keeps its curve
    q = v.copy(); w = np.clip((.195-q[:,2])/.165,0,1); w = w*w*(3-2*w)*1.07; t = np.clip((q[:,0]-JX[0])/(JX[1]-JX[0]),0,1.1); t = np.where(t<.3,t*t/.6,t-.15)/.85; q[:,0] -= JAW*share*w*t; q[:,2] += .22*JAW*share*w*t; return q
def jawback(g, share=1.):          # the same for a finished head
    r,p,y,ty,tz,sc = HFIT; m = M((-4*S,ty*S,tz*S),(r,p,y)); i = np.linalg.inv(m); k = head2.H*S*sc; return g.d(lambda v: xf(m,jawv(xf(i,v)/k,share)*k))
EASE = .5          # share of it where her head is tipped so far (hurt, row 7) that the chin would run into the neck
JX = (-.05,.245)          # depth of the ear and of the chin
def heads(): return {l+p:plain(head(l,p) if not p else flatter(head(l,"" if p=="B" else p[0],EASE if p=="Re" else 1.))) for l in ("calm","half","shut") for p in ("","L","R","B","Re")}
JD = {1:0,2:7,3:1,4:2,5:3}
def jawline(m, d, share=1.):          # the ink under her face: one curve along its outline as this side sees it, from cheek to cheek, strongest under the chin
    n_,m_ = TF["shape"].astype(int); g = jawback(HEAD["calm"],share) if d in (3,7) else HEAD["calm"]; V = g.v[:n_*m_]; z = TF["calm_st"][:n_*m_,1]; a = np.abs(TF["calm_st"][:n_*m_,0]); az,e = (PH,D2(12)) if d is None else (45.*(d-1),D2(30)); r = rotm(0,0,-45-az); up = arr([0,0,1])*math.cos(e)-TOWARD*math.sin(e); w = xf(m,V)@r.T; x,y = w@RIGHT/S,w@up/S
    k = (z>.20)&(z<.36); cx,cy = (x[k].max()+x[k].min())/2,y[k].mean(); t = np.degrees(np.arctan2(y-cy,x-cx)); q = np.hypot(x-cx,y-cy); I = []
    for b in np.arange(-216,37,2.5):
        j = np.nonzero(np.abs((t-b+180)%360-180)<1.6)[0]
        if len(j): j = j[np.argmax(q[j])]; I.append(j if z[j]<.44 and not (d in (3,7) and a[j]<.8 and z[j]>.112) else -1)
    I = np.array(I); ok = np.nonzero(I>=0)[0]; ok = max(np.split(ok,np.nonzero(np.diff(ok)>1)[0]+1),key=len); P = V[I[ok]]; ker = np.exp(-.5*(np.arange(-4,5)/1.8)**2); ker /= ker.sum(); Q = np.stack([np.convolve(np.pad(P[:,i],4,"reflect",reflect_type="odd"),ker,"valid") for i in range(3)],-1); n = len(Q); low = np.clip(1-z[I[ok]]/.30,0,1)
    R = [(2.0+1.3*low[j])*min(1.,.25+min(j,n-1-j)/6.)*S for j in range(n)]; return tube(Q,R,"lash",7,1,0.,1.,False)
GAZE = 0.
def eyes(gaze=0., only=(1,-1)):          # the balls, turned to where she looks (degrees to her left)
    C,R = TF["ball"][:3],TF["ball"][3]; I = TF["iris"]; r,p,y,ty,tz,sc = HFIT; g = []; n,m = 26,48; t,f_ = np.meshgrid(np.linspace(0,math.pi*.62,n),np.linspace(0,2*math.pi,m+1),indexing="ij"); ix = (np.arange(n-1)[:,None]*(m+1)+np.arange(m)).ravel(); F_ = np.vstack([np.stack([ix,ix+m+1,ix+m+2],1),np.stack([ix,ix+m+2,ix+1],1)])
    for s_ in only:
        c = C*[1,s_,1]; ph = math.asin(np.clip((IRIS_Y-C[1])/R,-1,1))*s_+D2(gaze); el = math.asin(np.clip((I[1]-C[2])/R,-1,1)); ax = arr([math.cos(el)*math.cos(ph),math.cos(el)*math.sin(ph),math.sin(el)]); ri = np.cross([0,0,1.],ax); ri /= np.linalg.norm(ri); up = np.cross(ax,ri)
        P = c+R*(np.cos(t)[...,None]*ax+(np.sin(t)*np.cos(f_))[...,None]*ri+(np.sin(t)*np.sin(f_))[...,None]*up); u = np.minimum(t/(math.pi/2),.98); st = np.stack([.5+.5*u*np.cos(f_),.5+.5*u*np.sin(f_)],-1); g.append(Geo(P.reshape(-1,3)*head2.H*S*sc,F_,"eye",st.reshape(-1,2),0.))
    return gsum(g).x(m=M((-4*S,ty*S,tz*S),(r,p,y)))
IRIS_Y = .152
# ---- roses, crown
def swirl(r, two=False, ink=1., flat_=.72):
    """a rose as she wears them: a round bud with one spiral"""
    g = [B_((r,r,r*flat_),"red",seg=20,rings=12,ink=ink)]
    for sg in ((1,-1) if two else (1,)):
        def on(q,t,o=1.02): return arr([r*o*math.sin(q)*math.cos(t),r*o*math.sin(q)*math.sin(t),sg*r*flat_*o*math.cos(q)])
        g.append(T_([on(lerp(.10,1.02,u),u*4.1*math.pi+.6) for u in np.linspace(0,1,26)],[r*lerp(.045,.075,math.sin(u*math.pi)) for u in np.linspace(0,1,26)],"redd",5,2,0.))
        g.append(T_([on(1.13,t,1.0) for t in np.linspace(1.9,3.9,8)],[r*.02,r*.05,r*.065,r*.07,r*.07,r*.06,r*.05,r*.02],"redl",5,2,0.))
    return gsum(g)
def wreath():
    c0 = hp(258,100,0.); g = []; ax,ay = 52.,52.; zf = lambda X,Y: hp(262,94.5,0.)[2]+.17*(Y-c0[1])+.12*(X+6)
    for a,r in ((-68,12.5),(-42,15),(-13,19.5),(17,18),(43,15),(70,13),(98,12),(126,13),(154,14),(182,14.5),(210,13.5),(238,12.5),(264,12)):
        t = D2(a); X,Y = -6+ax*math.cos(t),c0[1]+ay*math.sin(t); g.append(swirl(r,ink=.62).x(m=frame_z(arr([X,Y,zf(X,Y)])*S,(math.cos(t),math.sin(t),.42),(-math.sin(t),math.cos(t),0))))
    for a,h,q in ((-52,30,5.),(-17,56,6.5),(16,52,6.),(47,42,5.5),(82,24,4.5),(125,22,4.5),(180,26,5),(-125,20,4.5)):
        t = D2(a); X,Y = -8+47*math.cos(t),c0[1]+50*math.sin(t); b = arr([X,Y,zf(X,Y)+8]); o = arr([math.cos(t)*.16,math.sin(t)*.16,1]); g.append(T_([b,b+o*h*.5,b+o*h],[q,q*.62,.5],"spike",8,3,.9)); g.append(T_([b+o*h*.15+[q*.7,q*.5,0],b+o*h*.5+[q*.45,q*.3,0],b+o*h*.86],[1.2,1.1,.3],"rim",4,2,0.))
    m = 40; T = np.arange(m)*2*math.pi/m; V = [arr([-6+50*k*math.cos(t),c0[1]+50*k*math.sin(t),0]) for k in (1.,.6) for t in T]+[arr([-6,c0[1],0])]; V = [v+[0,0,zf(v[0],v[1])-(6 if i<m else 14)] for i,v in enumerate(V)]; F = [q for i in range(m) for j in ((i+1)%m,) for q in ((i,j,m+j),(i,m+j,m+i),(m+i,m+j,2*m))]; g.append(Geo(arr(V)*S,np.array(F),"hair",ink=0.))          # hair inside the ring: nothing shows through when her head tips back
    return gsum(g)
# ---- hair, one mass that opens round the face and falls behind the shoulders to one side
HAIR = rows([(y,xl+4,xr-4,*q) for y,xl,xr,*q in [(84,236,298,26,30,-6,266,288),(96,214,307,46,48,-6,270,292),(110,204,315,54,56,-6,272,299),(122,197,322,56,60,-6,263,312),(140,189,333,53,62,-6,255,320),(162,180,342,52,62,-6,250,325),(185,180,353,51,60,-6,246,327),(207,187,358,49,58,-7,242,329),(226,195,361,45,52,-10,240,326),(243,190,360,33,44,-17,244,320),(257,177,357,18,34,-30,240,314),(270,161,354,12,26,-43,238,306),(287,150,350,15,25,-51,238,302),(303,148,343,17,25,-54,238,302),(320,156,337,18,24,-54,238,300),(331,164,333,18,23,-54,238,300),(342,148,328,20,24,-54,238,300),(355,145,324,20,24,-54,238,300),(370,154,320,20,24,-53,238,298),(388,167,314,20,24,-52,238,294),(406,173,308,20,24,-52,238,290),(426,182,298,20,23,-52,236,284),(446,187,284,19,22,-52,232,270),(462,188,264,17,20,-52,226,248),(474,192,240,13,14,-52,214,222)]],hp,AH)
def fuller(H):          # room for the broad temples
    o = Rows.__new__(Rows); o.k,o.ys,o.q = H.k,H.ys,H.q.copy(); y = np.interp(-o.q[:,0],-o.k[:,0],o.ys); b = np.interp(y,[84,96,112,135,160,200],[.03,.07,.12,.12,.05,0]); o.q[:,2] *= 1+b; o.q[:,3] *= 1+b*.4; return o
def hair(off=False, side=None):
    """off: drawn off the face on both sides, as in the round picture with both eyes"""
    H = fuller(HAIR); n = len(H.q); E1 = H.q[:,7]; E0 = H.q[:,6]
    yy = np.interp(-H.q[:,0],-H.k[:,0],H.ys)          # off: 1 from the front, close to the cheeks; 2 from the side, clear of the eye
    if off==1: T = [84,91,99,107,115,122,132,144,157,171,185,198,211,222,233,243,252,262,275]; E0,E1 = -np.interp(yy,T,[2,16,36,52,57,55,47,41,31,21.5,15.5,12.5,13,15,18,24,33,45,60]),np.interp(yy,T,[4,32,58,78,85,82,68,54,41.5,33,26.5,24,23,23,25,31,41,53,62])          # her locks lie against the cheeks (edges.py)
    elif off==2: E1 = np.interp(yy,[84,91,99,110,126,142,158,230],[3,16,32,48,61,69,77,82]); E0 = -E1*.97
    elif off==3:          # the parting as painted: one slanted curve from the wreath to the temple
        c_,q_ = math.cos(D2(AH)),math.sin(D2(AH)); ta = np.radians(np.linspace(-88,88,353))
        def edge(k, xe): R = H.q[k]; r = (R[1]+R[2]*np.sin(ta))*c_-(R[5]+np.where(np.cos(ta)>0,R[3],R[4])*np.cos(ta))*q_; return math.degrees(ta[np.argmin(np.abs(r-hp(xe,yy[k],0.)[1]*c_))])
        w_,v_ = np.clip((150-yy)/14,0,1),np.clip((192-yy)/22,0,1); X1,X0_ = np.interp(yy,[84,96,104,112,120,130,140,150,160,172,192],[278,286,295,304,313,321,325,325.5,323,317,308]),np.interp(yy,[84,100,112,124,138,150],[266,264,261,258,255,252]); E0,E1 = E0.copy(),E1*np.interp(yy,[118,150,215,240],[1.,.94,.94,1.])
        for k in np.nonzero(yy<192)[0]: E1[k] = lerp(E1[k],edge(k,X1[k]),v_[k]); E0[k] = lerp(E0[k],edge(k,X0_[k]),w_[k])
    if side=="old": return E0,E1
    if side is None: ey,ea,eb = yy,E0,E1
    else: N_ = np.load(os.path.join(HERE,"hairlines.npz")); k_ = yy>203; ey,ea,eb = np.r_[N_["T"],yy[k_]],np.r_[N_["a%d"%side],E0[k_]],np.r_[N_["b%d"%side],E1[k_]]          # the line of her hair round the face, drawn for this side (hairlines.py)
    def fn(U, V, o=0.):
        q = [np.interp(U*(n-1),np.arange(n),H.q[:,i]) for i in range(6)]; z,cy,w,f,b,x0 = q; y_ = np.interp(U*(n-1),np.arange(n),yy); e0,e1 = np.interp(y_,ey,ea),np.interp(y_,ey,eb); a = np.radians(e1+(360+e0-e1)*V); c,s = np.cos(a),np.sin(a)
        k = 1+.022*np.sin(a*8+z*.018)+.014*np.sin(a*17-z*.03); return x0+(np.where(c>0,f,b)+o)*c*k, cy+(w+o)*s*k, z
    fine = (lambda U: np.interp(U,[0,.5,1],[0,.21,1])) if side is not None else (lambda U: U); g = [surf(lambda U,V: fn(fine(U),V),"hair",80 if side is None else 124,72,5.,.8,"hairin")]
    ln = lambda V,u0,u1,w,m,o=3.4: T_([arr(fn(arr(u),arr(V+.012*math.sin(u*9+V*20)),o)) for u in np.linspace(u0,u1,14)],[w*math.sin(math.pi*min(1.,.06+k/13*.94))+.15 for k in range(14)],m,5,2,0.)
    for V,u0,u1,w in ((.93,.12,.40,1.7),(.86,.16,.62,2.2),(.085,.12,.38,1.8),(.24,.14,.52,1.7),(.40,.16,.72,2.),(.55,.12,.84,2.),(.70,.2,.86,1.9)): g.append(ln(V,u0,u1,w,"hairhi"))
    for V in (.045,.17,.32,.48,.63,.77,.895): g.append(ln(V,.12,.80,1.5,"inkline",2.9))
    P = [hp(x,y,-52+q) for x,y,q in ((232,440,0),(214,468,-1),(192,484,-4),(167,491,-9),(147,484,-14),(138,468,-18),(143,453,-19),(156,450,-15),(163,459,-10))]; g.append(T_(P,[17,16.5,13.5,10.5,8.5,7,5.2,3.4,1.],"hair",11,5,.8)); g.append(T_([p+[7,0,4] for p in P[1:7]],[.4,1.4,1.6,1.4,1.2,.4],"hairhi",5,3,0.))
    c0 = hp(259,108,-7)+arr([0,0,15 if off==3 or side is not None else 0]); cap = B_((50,52,40),"hair",seg=36,rings=20,ink=.6); cap0 = cap; cut = (lambda v: v[:,2]<(36*S*np.clip((v[:,0]/S-4+.42*np.maximum(v[:,1]/S*(1 if off==3 else np.sign(v[:,1])),0))/30,0,1)))(cap.v) if off else np.zeros(len(cap.v),bool); kf = ~cut[cap.f].any(1); cap = Geo(cap.v,cap.f[kf],[m for m,o in zip(cap.m,kf) if o],cap.st,cap.ink,cap.tc); g.append(cap.d(lambda v: np.where(v[:,2:]<(36*S*np.clip((v[:,:1]/S-4+.42*np.maximum(v[:,1:2]/S*(1 if off==3 else np.sign(v[:,1:2])),0))/30,0,1) if off else 0),v*([.05,.05,.0] if off else [.72,.80,.25])-([0,0,29*S] if off else [0,0,0]),v)).x(tuple(c0*S))); pa = lambda t: arr([lerp(38,-30,t),9-3*t,0])          # the parting runs from the brow to the crown
    def top(q, o=1.015): q = arr(q); z = math.sqrt(max(0.,1-(q[0]/50)**2-(q[1]/52)**2)); return c0+arr([q[0]*o,q[1]*o,40*z*o])
    g.append(T_([top(pa(t)) for t in np.linspace(.42 if off else 0,1,12)],[.5]+[1.5]*10+[.4],"inkline",5,2,0.))
    for sd in (1,-1):
        for k,t0 in enumerate((.06,.24,.42,.60,.78,.95)):
            if off and k==0: continue
            a0 = pa(max(t0,.36) if off else t0); a1 = arr([50*math.cos(D2(sd*(38+25*k))),52*math.sin(D2(sd*(38+25*k))),0])*.985; P = [top(lerp(a0,a1,u)+arr([-7*math.sin(math.pi*u)*(k<5),0,0])) for u in np.linspace(.03,.55 if off and k<3 else 1,12)]; g.append(T_(P,[(2.1 if k%2==0 else 1.3)*math.sin(math.pi*min(1,.1+.9*v/11))+.2 for v in range(12)],"hairhi" if k%2==0 else "inkline",5,2,0.))
    P = [hp(x,y,q) for x,y,q in ((246,436,-54),(242,460,-56),(238,482,-62),(236,500,-73),(237,512,-88),(239,512,-100),(240,505,-106),(240,498,-103))]; g.append(T_(P,[13,13,11.5,9.5,7.5,5.5,3.2,.8],"hair",11,5,.8)); g.append(T_([p+[-7,-5,2] for p in P[:6]],[.4,1.5,1.7,1.5,1.1,.4],"hairhi",5,3,0.))
    return gsum(g).x(m=HM)          # kept in the frame of the torso, in the pose of the picture
# ---- veil
def veil(sw=(0,0), lift=0., ph=0., out=0., droop=0., raw=False):
    A0,A1 = -112.,-250.; c = hp(262,96,-8.); kA = [-250,-243,-225,-205,-180,-160,-145,-128,-118,-112]; kY = [418,452,470,498,536,580,628,642,596,515]; kR = [212,208,198,180,168,182,200,216,224,226]
    def fn(U, V, o=0.):
        ad = A0+(A1-A0)*V; a = np.radians(ad); u = np.clip(U,0,1.2); hy = np.interp(ad,kA,kY); R = np.interp(ad,kA,kR); dr = droop*(np.exp(-((ad+112)/34)**2)+.35*np.exp(-((ad+250)/25)**2)); f = np.sin(a*9.+.7*np.sin(a*3)+ph*0)*np.clip(u-.12,0,1)
        r0 = 64+17*np.clip((-ad-205)/45,0,1); r = r0+(R-r0)*(1-np.clip(1-u,0,1)**1.22+np.clip(u-1,0,1)*.8)+o+out*u*u-dr*u**4+f*(17+9*u); z0 = hp(262,88,-8)[2]; z1 = hp(262,0,0)[2]-hy/cE+0*u; z = z0+(z1-z0)*(u*1.0)+7*np.exp(-(u/.10)**2)-7+14*np.cos(a*9.+.7*np.sin(a*3))*u**3*1.6+lift*u*u-15*np.clip((-ad-222)/28,0,1)**2*np.clip(1-u*4,0,1)
        return c[0]+r*np.cos(a)*(1-.24*u)+sw[0]*u*u, c[1]+r*np.sin(a)+sw[1]*u*u+(9*np.sin(ph-2.4*u)*np.sin(D2(ad)*2)*u*u if ph else 0.), z
    if raw: return fn,None
    g = [surf(fn,"veil",30,150,1.,0.)]; V = np.linspace(0,1,150); at = lambda u,v,o=0.: np.stack(np.broadcast_arrays(*fn(arr(u),arr(v),o)),-1)
    sc = lambda V: 1.045+.022*np.abs(np.sin(V*math.pi*34)); q = surf(lambda U,V: fn(.955+(sc(V)-.955)*U,V,1.2),"lace",5,341,1.,0.); q.st = q.st*arr([4.,170.]); g.append(q)
    for e,d in ((0.,.032),(1.,-.032)): q = surf(lambda U,V: fn(U,e+d*V*(1+.16*np.abs(np.sin(U*math.pi*20))),1.2),"lace",161,5,1.,0.); q.st = q.st*arr([120.,3.4]); g.append(q)
    g += [T_(at(sc(V),V),1.5,"bead",5,1,0.),T_(at(np.full(150,.955),V,1.),.8,"bead",4,1,0.)]+[T_(at(np.linspace(.02,1.04,20),np.full(20,v)),1.3,"bead",5,1,0.) for v in (0.,1.)]
    for v in (.2,.4,.6,.8): g.append(T_(at(np.linspace(.18,.93,14),np.full(14,v),1.),.75,"bead",4,1,0.))
    return gsum(g).x(m=HM)
def shreds(ph):          # her veil in tatters, each strip in its own time
    fn,_ = veil(raw=True); g = []; L = [.62,.98,.46,.86,.70,1.02,.52,.80]; n = len(L)
    for i,l in enumerate(L):
        v0,v1 = i/n,(i+1)/n; fl = lambda U,i=i,l=l: (9+5*(i%3))*np.sin(ph+i*1.9-2.2*U)*U**2
        def st(U,V,o=0.,i=i,l=l): w = 1-.10*np.clip((U-.16)/.1,0,1)-.50*np.clip((U-.45)/.55,0,1)**2.2; e = .06*np.sin(U*23+i*2)*np.clip(U-.25,0,1); x,y,z = fn(U*l,(v0+v1)/2+(V-.5+e)*(v1-v0)*w,o+fl(U)); return x,y,z+6*np.sin(ph+i)*U**2
        g.append(surf(st,"veil",26,13,1.,0.)); q = surf(lambda U,V: st(.94+.06*U,V,1.),"lace",5,13,1.,0.); q.st = q.st*arr([5.,9.]); g.append(q)
        for e in (0.,1.): g.append(T_([arr(st(arr(u),arr(e))) for u in np.linspace(.18,1.,14)],[1.3]*13+[.5],"bead",4,1,0.))
        g.append(T_([arr(st(arr(1.),arr(v))) for v in np.linspace(0,1,5)],1.2,"bead",4,1,0.))
    return gsum(g).x(m=HM)
# ---- spider
FC = wp(272,668,0.); ACL = 275.; AY = -5.; ASE = arr([205.,147.,147.]); ACZ = 344.
def front():
    f = lambda c: c*np.stack([1+0*c[:,0],1+0*c[:,0],1-.06*(c[:,2]>0)*c[:,2]],-1); g = [B_((93,92,95),"body",(0,FC[1]*0,FC[2]),seg=36,rings=22,fn=f)]
    g += [B_((74,58,62),"body",(-88,5,FC[2]-38),seg=26,rings=14)]
    return gsum(g)
AJ = arr([-84.,4.,FC[2]-22.])          # the joint the abdomen swings on
def egg(d): d = arr(d); d = d/np.linalg.norm(d,axis=-1,keepdims=True); k = 1+.15*np.clip(d[...,:1],-1,1)-.03; return d*ASE*np.concatenate([np.ones_like(k),k,k],-1)
AM = M(tuple(arr([-ACL*math.cos(D2(AY)),-ACL*math.sin(D2(AY)),ACZ])*S),(0,-2,AY))          # frame of the abdomen: +x to the front body, +y her left
def hit(x, y):          # the direction on the egg that lies under a place of the picture
    t,p = np.meshgrid(np.linspace(.02,math.pi-.02,180),np.linspace(-math.pi,math.pi,361)); d = np.stack([np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)],-1).reshape(-1,3); w = xf(AM,egg(d)*S)/S; q = pic(w); ok = q[:,2] > pic(xf(AM,[[0,0,0]])/S)[0,2]; return d[np.argmin(np.hypot(q[:,0]-x,q[:,1]-y)+1e4*~ok)]
def abdomen():
    n = 40; g = [ball(tuple(ASE*S),"abd",40,24,.0,2,fn=lambda c: egg(c)/ASE)]; C = hit(497,583); W_ = hit(584,681)
    for s in (1,-1):
        m = arr([1,s,1]); c = C*m; u = np.cross(c,(0,0,1.)); u /= np.linalg.norm(u); v = np.cross(c,u); rr = np.random.RandomState(4); N = 11; ps = [k*2*math.pi/N+rr.uniform(-.08,.08) for k in range(N)]
        P = lambda ro,ps_: egg(c*math.cos(ro)+(u*math.cos(ps_)+v*math.sin(ps_))*math.sin(ro))*1.006
        far = [1.25 if (c*math.cos(1.25)+(u*math.cos(p)+v*math.sin(p))*math.sin(1.25))[1]*s>0 else .62 for p in ps]
        for p,f in zip(ps,far): g.append(T_([P(q,p) for q in np.linspace(.0,f,9)],1.35,"web",5,2,0.))
        for j,ro in enumerate((.24,.46,.70,.96,1.20)):
            for k in range(N):
                a,b = ps[k],ps[(k+1)%N]+(2*math.pi if k==N-1 else 0); f0,f1 = far[k],far[(k+1)%N]
                if ro>min(f0,f1): continue
                g.append(T_([P(ro*(1-.16*math.sin(math.pi*t)),lerp(a,b,t)) for t in np.linspace(0,1,6)],1.15,"web",5,2,0.))
        c = W_*m; u = (hit(552,681)-hit(616,681))*m; u /= np.linalg.norm(u); v = (hit(583,650)-hit(583,712))*m; v -= c*(v@c); v /= np.linalg.norm(v); u = np.cross(v,c)*s; u /= np.linalg.norm(u)
        def hg(U,V): b = U*2-1; w = 11+24*np.abs(b)**1.5; a_ = (V*2-1)*w; b_ = 45*b*(1-.10*(V*2-1)**2*-1); d = c+(u*a_[...,None]+v*b_[...,None])/150; q = egg(d)*1.004; return q[...,0],q[...,1],q[...,2]
        g.append(surf(hg if s<0 else (lambda U,V: hg(U,1-V)),"hour",31,21,1.2,.45))
    for a,r in ((106,17),(57,22),(-10,28),(-64,20.5),(-96,13.5)):          # roses along the ridge, a spiral on either side
        z = ASE[2]*math.sqrt(1-(a/ASE[0])**2)*(.97+.15*a/ASE[0]); o = arr([a,0,z+r*.62])*S; g += [swirl(r,False,flat_=.97,ink=float(j==0)).x(m=frame_z(o,d,(1,0,0))) for j,d in enumerate(((0,1,.35),(0,-1,.35),(-1,0,.45)))]
    for th,h in ((30,30),(8,30),(-16,28)):          # three spikes behind
        d = arr([-math.cos(D2(th)),0,math.sin(D2(th))]); p = egg(d); o = arr([-math.cos(D2(th)),0,math.sin(D2(th))+.45]); g.append(T_([p-o*4,p+o*h*.5,p+o*h],[11,6,.6],"spur",9,3,.9))
    return gsum(g).x(m=AM)
# hips, knees and feet as in the picture: her left 1, her right -1; 0 front ... 3 behind
def lp(h, k, f, bul=.11): return dict(h=arr(h),k=arr(k),f=arr(f),b=bul)
DK = lambda x,y,d: wp(x,y,d)
LEGS = {(0,1):lp(DK(300,716,84),DK(349,758,135),DK(273,1088,207),.03),(1,1):lp(DK(332,706,70),DK(443,783,95),DK(473,1066,104)),(2,1):lp(DK(372,694,30),DK(543,760,52),DK(640,1050,24)),(3,1):lp(DK(628,706,-215),DK(677,731,-190),DK(757,1012,-158)),
        (0,-1):lp(DK(196,684,10),DK(99,690,-8),DK(78,1038,-24)),(1,-1):lp(DK(212,704,-28),DK(119,761,-108),DK(122,1010,-158)),(2,-1):lp(DK(235,728,-50),DK(190,769,-150),DK(235,1000,-216)),(3,-1):lp(DK(520,775,-262),DK(560,820,-310),DK(530,985,-330))}
def sym():          # standing evenly, for the game
    o = {}
    for k in range(4):
        a,b = LEGS[(k,1)],LEGS[(k,-1)]; m = arr([1,-1,1]); w = .5 if k<3 else 0.
        for s in (1,-1): o[(k,s)] = {q:(lerp(a[q],b[q]*m,w)*([1,s,1])) for q in "hkf"}; o[(k,s)]["f"][2] = 0; o[(k,s)]["b"] = .11
    for s in (1,-1): q = xf(AM,egg([-.62,s*.62,-.42])*.93*S)/S; f = o[(3,s)]["f"]; o[(3,s)]["h"] = q; o[(3,s)]["k"] = arr([lerp(q[0],f[0],.42),lerp(q[1],f[1],.55),q[2]+22])
    return o
REST_LEGS = sym()
def legshape(L):
    h,k,f = L["h"],L["k"],L["f"]; o = (k-h)*[1,1,0]+(f-h)*[.5,.5,0]; o /= max(np.linalg.norm(o),1e-6); ln = np.linalg.norm(f-k); t = lambda u: k+(f-k)*u+o*L["b"]*ln*4*u*(1-u)*(1-.25*u)
    th = [h-(k-h)*.10,lerp(h,k,.45)+[0,0,11],k]; g = [T_(th,[13,9.0,8.0],"leg",10,6,.8)]; U = np.linspace(0,1,9); R = np.interp(U,[0,.12,.5,.8,1],[8.6,7.8,6.0,3.6,.8]); g.append(T_([t(u) for u in U],list(R),"leg",10,3,.8))
    up = arr([0,0,1.]); g.append(B_((10.,8.8,9.6),"leg",k+o*1.,seg=12,rings=8,ink=.8)); g.append(T_([k+up*5+o*4,k+up*13+o*9],[6,.8],"leg",7,2,.8))
    off = lambda q,r,d: q+d*r*.90; n1 = up*.86+o*.35; n1 /= np.linalg.norm(n1); g.append(T_([off(lerp(h,k,u)+up*11*4*u*(1-u),8.6,n1) for u in (.12,.35,.6,.85,1.)],[.8,2.2,2.5,2.4,2.0],"rim",5,3,0.)); n2 = o*.95+up*.28
    g.append(T_([off(t(u),float(np.interp(u,[0,.12,.5,.8,1],[8.6,7.8,6.0,3.6,.8])),n2) for u in np.linspace(.02,.93,9)],[1.4,2.2,2.2,2.1,1.9,1.6,1.3,.9,.4],"rim",5,3,0.))
    for u,s in ((.33,1.),(.60,.85)): p = t(u); r = float(np.interp(u,[0,.12,.5,.8,1],[8.6,7.8,6.0,3.6,.8])); d = o*.95+up*.22; g.append(T_([p+o*r*.45,p+d*(r+10*s),p+d*(r+22*s)],[8.*s,4.6*s,.5],"thorn",7,3,.85))
    return gsum(g)
# ---- arms
HZ = np.load(os.path.join(HERE,"hands.npz"))          # handshape.py: one skin over the bones of each gesture
def hand(kind, side):
    """fingers along +x, back of the hand +z; origin is the wrist"""
    v,f = HZ[kind+"_v"],HZ[kind+"_f"]; vol = np.einsum("ij,ij->i",v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum(); g = [Geo(v*S,f if vol>0 else f[:,::-1],"glove",None,np.clip(.62-(v[:,0]-2)/40,.42,.62))]
    for l in [HZ[q] for q in HZ.files if q.startswith(kind+"_l")]: n = len(l); w = 1.15*np.sin(np.pi*np.linspace(.08,.96,n)**.8)**.7; g.append(T_(l,list(w),"rimg",6,2,0.))
    g = gsum(g); return g if side>0 else g.mir()
HANDS = {(k,s):None for k in ("hip","hold","open","swoon") for s in (1,-1)}
SH = {1:tp(331,296,-5),-1:tp(223,293,-5)}; LU,LF = 148.,128.
def arm(sh, el, wr, s):
    d = (el-sh)/np.linalg.norm(el-sh); f = (wr-el)/np.linalg.norm(wr-el); inn = arr([0,-s,0.]); a = T_([sh+inn*17+[0,0,-3],sh+inn*3+d*2,lerp(sh,el,.22),lerp(sh,el,.48),lerp(sh,el,.74)],[13,15.4,14.,12.3,11.6],"arm",16,6); L = a.st[:,1]/S; a.ink = a.ink*np.clip((L-24)/16,0,1)
    o = d-f; o /= max(np.linalg.norm(o),1e-6); gl = T_([lerp(sh,el,.655),lerp(sh,el,.70),lerp(sh,el,.86),el+o*1.5-d*4,el+f*9+o*1.,lerp(el,wr,.22),lerp(el,wr,.50),lerp(el,wr,.82),wr-f*1,wr+f*6],[13.0,13.2,12.6,13.,13.4,13.6,11.2,7.8,6.0,2.6],"glove",16,6); L = gl.st[:,1]/S; L = L if L.max()>50 else gl.st[:,1]*(LU*.345+LF); gl.ink = gl.ink*np.clip(1-(L-(L.max()-70))/70*.42,.55,1); g = [a,gl,B_(9.6,"glove",el+o*5.5,seg=12,rings=8)]
    m = frame_z(lerp(sh,el,.655)*S,-d,(1,0,0)); q = [T_([(13.1*math.cos(t),13.1*math.sin(t),1.) for t in np.linspace(0,2*math.pi,19)[:-1]],2.2,"trim",6,1,.7,closed=True)]
    for t in np.linspace(0,2*math.pi,15)[:-1]: q.append(B_((4.2,4.2,4.6),"lacep" if 0 else "trim",(12.7*math.cos(t),12.7*math.sin(t),5.),seg=7,rings=5,ink=.6))
    return gsum(g+[gsum(q).x(m=m)])
def bloom(r):
    """an open rose from the side: a spiral heart in five folded petals; +z is up out of the stem"""
    g = [swirl(r*.80,False,.8,.86).x(tuple(arr([0,0,r*.30])*S),(0,24,0)),B_((r*.8,r*.8,r*.8),"red",(0,0,-r*.12),seg=16,rings=10,ink=0)]
    for k,(a,w,h,q) in enumerate(((-10,150,.46,.98),(105,140,.52,.96),(215,150,.50,.97),(-75,120,.16,1.10),(45,130,.10,1.12),(165,140,.14,1.10),(285-10,110,.12,1.10))):
        def fn(U,V,a=a,w=w,h=h,q=q):
            t = np.radians(a+(V-.5)*w); e = 1-np.abs(V*2-1)**3*.45; el = -1.35+U*(1.35+h*1.15)*e; R = r*q*(1+.14*np.clip(U-.72,0,1)*3.); return R*np.cos(el)*np.cos(t),R*np.cos(el)*np.sin(t),R*.92*np.sin(el)
        g.append(surf(lambda U,V,fn=fn: fn(U,V),"red",10,15,2.6,.85)); g.append(T_([arr(fn(arr(1.),arr(v))) for v in np.linspace(.12,.88,7)],[.4,1.1,1.5,1.5,1.4,1.,.4],"redl" if k<3 else "redd",5,2,0.))
    return gsum(g)
def heldrose():
    """stem along +z from the fingers, the bloom on top"""
    g = [T_([(0,-1,-44),(2,-2,-26),(0,0,0),(0,3,34),(0,3,58)],[2.0,2.4,2.6,2.7,3.],"stem",7,4,.8),bloom(28.).x(tuple(arr([0,1,83])*S),(4,10,0))]
    lf = lambda L,W: leaf(L*S,W*S,"stem",-.12,.35,.012,[.15,.7,1,.95,.7,.35,.03],ink=.8)+stroke([(L*S*u,0,-.12*u*u*L*S+.009) for u in np.linspace(.05,.85,5)],.0045)
    g += [lf(40,13).x(tuple(arr([0,1,27])*S),(0,-30,-80)),lf(27,9).x(tuple(arr([0,3,50])*S),(0,22,75)),lf(29,8).x(tuple(arr([0,-1,-39])*S),(0,80,-70))]
    return gsum(g)
ROSE_ = heldrose()
# ---- putting her together
HIPH = dict(p=tp(333,494,24),x=tp(286,474,40)-tp(333,494,24),z=(.62,.22,.75),kind="hip")
ROSH = dict(p=tp(88,293,46),x=tp(95,245,50)-tp(88,293,46),z=(.35,-.90,.05),kind="hold")
Z0 = FC[2]*S
TORSO,CORSET,SKIRT,HEAD,WREATH,HAIRG,HAIRO,FRONT,ABD = [None]*9
def models():
    global TORSO,CORSET,SKIRT,HEAD,WREATH,HAIRG,HAIRO,FRONT,ABD
    TORSO,CORSET,SKIRT,HEAD,WREATH,HAIRG,HAIRO,FRONT,ABD = plain(torso()),corset(),skirt(),heads(),wreath(),hair(),(hair(3),hair(1,0),deeper(hair(2,7)),hair(3,1),hair(3,2),deeper(hair(2,3)),deeper(hair(3))),front(),abdomen()
    for k in list(HANDS): HANDS[k] = hand(*k)
def models_head():          # only what belongs to her head and bust (for pv.py)
    global TORSO,HEAD,WREATH,HAIRO
    TORSO,HEAD,WREATH,HAIRO = torso(),heads(),wreath(),(hair(3),hair(1,0),deeper(hair(2,7)),hair(3,1),hair(3,2),deeper(hair(2,3)),deeper(hair(3)))
# seen from the side and from behind (rows 3 to 7) the crown stood far in front of her face. Half of it the face comes forward, half of it crown, hair and veil go back.
# Rows 0 to 2 look into her face: there the same move, corrected for the camera, runs along the line of sight and changes nothing one could see, so they stay as approved.
FORTH,BACK = 24.,25.; DEEP = (2,5,6)          # px of the picture; DEEP: the kinds of hair of rows 7, 3 and 4-6
# we look down on her by 30 degrees: what moves back by 1 has to come down by .58 to sit where it sat. DROP is that way for crown, hair and veil together, TIP how far the front end leans down on her brow
DROP,TIP,CBACK,LIFT = 29.,9.,15.,9.          # LIFT: the face came forward, so by the same rule the whole head goes up a little
def crownm(e=0.):          # e: degrees her head falls back; the crown is pressed down on her brow against it
    c = hp(258,100,0.); c = arr([-6.,c[1],hp(262,94.5,0.)[2]]); return M(tuple((arr(CROWN)-arr([CBACK-.35*e,0,DROP-LIFT+.45*e])+c)*S))@M(rot=(0,TIP+1.3*e,0))@M(tuple(-c*S))
def wisp(sd):          # a strand that comes out from under the roses and lies along her temple; sd 1 her left
    k = head2.H*S*HFIT[5]; o = []
    for A_ in (((24,.80),(38,.775),(52,.735),(63,.675),(69,.60),(71,.51)),):
        P = []
        for a,z in A_: x,y = head2.base(np.radians(sd*a),z); n = math.hypot(x,y); P.append((x*(1+.012/n)*k,y*(1+.012/n)*k,z*k))
        o.append(tube(P,[2.5*S,4.6*S,5.2*S,4.4*S,2.8*S,.4*S],"hair",9,5,.7,.55)); o.append(tube([arr(p)*[1.03,1.03,1.] for p in P[1:5]],[.3*S,1.1*S,1.*S,.2*S],"hairhi",5,3,0.))
    r_,p_,y_,ty,tz,sc = HFIT; return gsum(o).x(m=M((-4*S,ty*S,tz*S),(r_,p_,y_)))
def sink(q):          # the same for what lies under the crown: from the temples up it goes along more and more
    c = hp(262,94.5,0.)[2]+CROWN[2]-10; w = np.clip((q[:,2]-62.)/(c-62.),0,1.)**1.3; q[:,2] -= w*(DROP+math.tan(D2(TIP))*(q[:,0]+30.)); q[:,2] += LIFT*low(q[:,2]+DROP*w); return q
def low(z): t = np.clip((z+105.)/125.,0,1); return t*t*(3-2*t)          # all of it down to the chin, nothing between her shoulder blades
HX_ = [None]
def setsplit(f, b): global FORTH,BACK; FORTH,BACK = f,b; HX_[0] = ([-140.,-75.,-45.,-10.,20.,60.],[-138.-b,-74.-b,-46.-.5*b,-10+.35*f,20.,55.-b])          # depth of her hair: the back of the head grows, the edge at the cheek follows the face, nothing hangs in front
setsplit(FORTH,BACK)
def deeper(g):
    i = np.linalg.inv(HM)
    def fn(v): q = xf(i,v)/S; q[:,0] = lerp(q[:,0],np.interp(q[:,0],*HX_[0]),low(q[:,2])); return xf(HM,sink(q)*S)
    return g.d(fn)
def veilback(g):
    i = np.linalg.inv(HM)
    def fn(v): q = xf(i,v)/S; q[:,0] -= BACK*1.15*low(q[:,2]); return xf(HM,sink(q)*S)
    return g.d(fn)
WPIV = hp(258,100,0.); WROLL = (8.,0.,0.)          # in the picture her wreath hangs a little to one side
def hang(g, rel, z1, z0):          # hair and veil go with the head at the top and with the body further down
    def fn(v): w = np.clip((v[:,2]-z0)/(z1-z0),0,1); w = (w*w*(3-2*w))[:,None]; return v*(1-w)+xf(rel,v)*w
    return g if np.allclose(rel,np.eye(4)) else g.d(fn)
def handm(h, s):
    x = arr(h["x"])/np.linalg.norm(h["x"]); z = arr(h["z"],); z = z-x*(z@x); z /= np.linalg.norm(z); m = np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3] = x,np.cross(z,x),z,arr(h["p"])*S; return m
ROSEB = (-9.,0.,0.); LB = ((24,58,567),(16,-50,20),(.62,.22,.75)); RB = ((56,-219,765),(4,7,50),(.35,-.9,.05))
def stand(W, J, feet, reach, spread, go):
    """the legs under a moved body: hips go along, feet stay unless `feet` lifts them (units); go = how much of the body's way the feet share (1 in the air)"""
    o = []; bx,by = W[0,3],W[1,3]
    for (k,s),L in REST_LEGS.items():
        h = xf(W@J if k==3 else W,[L["h"]*S])[0]/S; f = arr(L["f"]).copy(); c = L["h"]*[1,1,0]; f = c+(f-c)*[reach,reach*spread,1]; d = arr((feet or {}).get((k,s),(0,0,0))); f = f+d/S*[1,1,1]+arr([bx,by,0])/S*go
        l1,l2 = np.linalg.norm(L["k"]-L["h"]),np.linalg.norm(L["f"]-L["k"]); up_ = min(1,max(0,f[2]/250)) if k==0 else 0.; pole = (L["k"]-(L["h"]+L["f"])/2)*(1-up_)+arr([50.,s*200.,-40.])*up_; D = np.linalg.norm(f-h)
        if D>(l1+l2)*.985: f = h+(f-h)*(l1+l2)*.985/D if f[2]>8 else f
        o.append(dict(h=h,k=ik(h,f,l1,l2,pole),f=f,b=L["b"]*(1 if f[2]<250 else .6)))
    return o
def build(z=0., x=0., y=0., rot=(0,0,0), sq=1., hd=(0,0,0), face="calm", vl=dict(), torn=-1., ab=(0,0,0), hl=LB, hr=RB, kl="hip", kr="hold", rose=1., rr=ROSEB, feet=None, reach=1., spread=1., go=0., tw=10., hs=(0,0,0), legs=None, off=(), free=0, only=None, dh=(0,0,0), gz=0., tipped=False):
    """as in widow.py; tw: how far her waist turns to her left, hl/hr: wrist (px, in the frame of the torso), fingers, back of the hand; hs: how far the ends of her hair have swung (px); rose: 0 gone, 1 there; rr: how it leans"""
    w = 1/math.sqrt(sq); W = M((x,y,Z0+z),rot,(w,w,sq))@M((0,0,-Z0)); B = W@rz(tw); H = B@M(tuple((NK+[0,0,0 if legs else SIT])*S),tuple(arr(hd)+dh)); rel = np.linalg.inv(B)@H@np.linalg.inv(HM); J = M(tuple(AJ*S),ab)@M(tuple(-AJ*S))
    dp = free in DEEP and not legs; HF = H@M((FORTH*S,0,LIFT*S)) if dp else H
    P = {}; want = lambda k: k not in off and (only is None or k in only)
    if want("hair"):
        g = hang(HAIRO[0 if legs else free],rel,Zy(225)*S,Zy(300)*S); za,zb = Zy(215)*S,Zy(500)*S; h_ = arr(hs)*S; P["hair"] = (g.d(lambda v: v+h_*(np.clip((za-v[:,2])/(za-zb),0,1.1)**1.6)[:,None]) if np.any(h_) else g,B)
    if want("hair") and free==1 and kl=="swoon": P["strand"] = (hang(T_([arr([-24,34,905]),arr([-26,40,872]),arr([-26,41,840]),arr([-26,40,810]),arr([-26,38,786])],[8,19,23,22,12],"hairin",12,3,0.),rel,Zy(225)*S,Zy(300)*S),B)          # the raised arm would shine through between cheek and lock
    if want("head"): P["head"] = (HEAD[face+{2:"Re" if tipped else "R",5:"L",6:"B"}.get(free,"")],HF); jd = None if legs else JD.get(free,-1); P["jaw"] = (jawline(HF,jd,EASE if tipped and free==2 else 1.),HF) if jd!=-1 else (None,HF); P["eyes"] = (eyes(gz,{2:(-1,),5:(1,)}.get(free,(1,-1))),HF)
    if want("head") and dp and free!=6: P["wisp"] = (wisp(1 if free==5 else -1),HF)
    if want("veil"): v_ = shreds(torn) if torn>=0 else veil(**vl); P["veil"] = (hang(veilback(v_) if dp else v_,rel,Zy(130)*S,Zy(420)*S),B)
    for k,g,m in (("front",FRONT,W),("abd",ABD,W@J),("skirt",SKIRT,B),("torso",TORSO,B),("corset",CORSET,B),("wreath",WREATH,H@(M(tuple(WPIV*S+arr([0,0,6.5*S])),WROLL)@M(tuple(-WPIV*S)) if legs else crownm(max(0.,-1.5-rot[1]-hd[1])*(.55 if free==2 else 1.)) if dp else M(tuple(arr(CROWN)*S))))):
        if want(k): P[k] = (g,m)
    out = list(P.values())
    if want("legs"): out += [(legshape(L),np.eye(4)) for L in (legs.values() if legs else stand(W,J,feet,reach,spread,go))]
    if want("arms") or want("rose"):
        for s,(p,xd,zd),kind in ((1,hl,kl),(-1,hr,kr)):
            h = dict(p=arr(p),x=arr(xd),z=arr(zd)); kind = "open" if kind=="hip" and (s<0 or np.linalg.norm(h["p"]-LB[0])>45) and not legs else kind; m = handm(h,s); pole = (-.55,.8,1.1) if s>0 and p[2]>890 else (-.50,.9,-.35) if s>0 else (.55,-.35,-1.) if p[2]>640 else (-.3,-.8,-.4); el = ik(SH[s],h["p"],LU,LF,pole); out += [] if not want("arms") else [(plain(arm(SH[s],el,h["p"],s)),B),(HANDS[(kind,s)],B@m)]
            if s<0 and rose>.05 and want("rose"): q_ = HZ["hold_pin"]*S; a = (B@m@arr([q_[0],-q_[1],q_[2],1]))[:3]; q = np.eye(4); q[:3,:3] = B[:3,:3]@rotm(*rr)*min(rose,1.); q[:3,3] = a; out.append((ROSE_,q))
    return out
PICTURE = dict(tw=TWP,hd=(0,0,AT-AH),hl=(HIPH["p"],HIPH["x"],HIPH["z"]),hr=(ROSH["p"],ROSH["x"],ROSH["z"]),legs=LEGS)          # exactly as she is drawn
REST = dict(z=0.,x=0.,y=0.,rot=(0.,0.,0.),sq=1.,hd=(0.,0.,-20.),face="calm",vl=dict(sw=(0.,0.),lift=0.,ph=6.2832,out=0.,droop=58.),torn=-1.,ab=(0.,0.,0.),hl=LB,hr=RB,kl="hip",kr="hold",rose=1.,rr=ROSEB,feet={(k,q):(0.,0.,0.) for k in range(4) for q in (1,-1)},reach=1.,spread=1.,go=0.,tw=10.,hs=(0.,0.,0.))          # the same woman facing where she goes, on even legs
FREE = {0:1,7:2,1:3,2:4,3:5,4:6,5:6,6:6}          # seen from her right the hair would hide the whole face: there she wears it as in the round picture
HG = ("hair","head","wreath","veil","arms","rose"); CROWN = (-11.,1.,23.); SIT = -2.5          # in the game we look down on her: there the crown sits a little higher, clear of her brows
# every direction is a drawing of its own: how her head turns towards the viewer there (roll, nod, turn), and where she looks
TURN = {0:(-7.,0.,-33.),1:(-7.,5.,-9.),2:(-7.,5.,22.),3:(-8.,11.,20.),4:(-8.,12.,8.),5:(-8.,12.,0.),6:(-8.,12.,0.),7:(-9.,11.,-5.)}
def off_face(kw, a, x, l=(0.,0.,0.)): p,f,b = kw["hr"]; q,g,c = kw["hl"]; return {**kw,"hl":(tuple(arr(q)+l),g,c),"rr":(kw["rr"][0],kw["rr"][1]+a,kw["rr"][2]),"hr":((p[0]+x,p[1],p[2]-.25*x),f,b)}
LEAN7 = dict(windup=lambda i: {3:(0.,(0.,0.,25.,58.)[i] if i<4 else 65.),7:(-40.,0.) if i==2 else (0.,0.)}, throw=lambda i: {7:(0.,0.,(20.,0.,-60.)) if i==0 else (0.,0.)})          # the raised arm in front of her profile, the rose below her chin, the other hand below her mouth
LEAN = dict(walk=lambda i: tuple(v*math.exp(-((i-12.)/2.2)**2) for v in (4.,11.)), slam=lambda i: tuple(v*(1.,1.,1.,1.,1.,.8,.5,.2,0.,0.)[i] for v in (12.,11.)), hurt=lambda i: (24.,(44.,44.,46.,54.)[i],(30.,0.,-30.)))          # row 3 only; the third: px the other hand moves
def put(kw, dirs, w):
    """place() with the right head and hair for every direction; turn: what a move adds to TURN in single directions"""
    full = kw; kw = {k:v for k,v in kw.items() if k not in ("turn","lean","tipped")}
    place(build(**kw,off=HG),dirs,w); obs = list(setup.obs); [bpy.data.meshes.remove(m) for m in [m for m in bpy.data.meshes if m.name.startswith("hair_")]]; C = {}
    for d,b in zip(dirs,obs): d %= 8; C.setdefault((FREE.get(d,0),(0.,0.,0.) if kw.get("legs") else tuple(arr(TURN[d])+arr(full.get("turn",{}).get(d,(0,0,0)))),full.get("lean",{}).get(d,(0.,0.))),[]).append(b)
    for k,((free,dh,ln),L) in enumerate(C.items()):          # lean: how far (degrees) the rose and (px) the hand that holds it are kept off her face in single directions
        me = bake(build(**(off_face(kw,*ln) if any(ln) else kw),free=free,only=HG,dh=dh,tipped=full.get("tipped",False),gz=9. if kw.get("legs") else 0.)); me.name = "hair_%d"%k
        for b in L: ob = bpy.data.objects.new("h",me); bpy.context.scene.collection.objects.link(ob); ob.matrix_world = b.matrix_world.copy(); setup.obs.append(ob)
A = [("idle",18,15),("walk",16,20),("windup",10,17),("attack",10,20),("slam",10,25),("throw",10,25),("dazed",16,15),("hurt",4,20)]          # as today
F0 = REST["feet"]; VR = REST["vl"]
def K(**kw): return {**REST, **kw}
def VL(sw=(0.,0.), lift=0., ph=0., out=0., droop=58.): return dict(sw=sw,lift=lift,ph=ph,out=out,droop=droop)
def lids(i): b = BLINK.get(i,0.); return "shut" if b>.8 else "half" if b else "calm"
def gait(w, st, up): return {(k,q):(-st*math.cos(p),0.,up*max(0,math.sin(p))) for k in range(4) for q in (1,-1) for p in (w+(math.pi if (k+(q>0))%2 else 0)+.35*k,)}
def spring(D, dt, loop):          # veil, hair, abdomen: each follows in its own time
    X = lambda d: d["x"]+.016*d["rot"][1]; Y = lambda d: d["y"]+.014*d["rot"][0]+.004*d["tw"]; c = lambda v,m: float(np.clip(v,-m,m)); L = lambda f,q,z: lag(D,f,dt,q,z,loop)
    a,b,e = L(X,1.7,.30),L(lambda d:d["z"],1.9,.30),L(Y,1.7,.30); hx,hy,hz = L(X,2.5,.22),L(Y,2.5,.22),L(lambda d:d["z"],2.7,.22); p,r_,t = L(lambda d:d["rot"][1]-60*d["z"],2.2,.22),L(lambda d:d["rot"][0],2.2,.25),L(lambda d:d["tw"],2.0,.25)
    for i,d in enumerate(D):
        v = d["vl"]; d["vl"] = VL((v["sw"][0]-c(a[i],.35)*200,v["sw"][1]-c(e[i],.3)*170),max(-10.,v["lift"]-c(b[i],.4)*190),v["ph"],max(0.,v["out"]+90*max(0.,-c(b[i],.4))),v["droop"])
        h = d["hs"]; d["hs"] = (h[0]-c(hx[i],.3)*130,h[1]-c(hy[i],.3)*120,h[2]-c(hz[i],.3)*110); d["ab"] = (d["ab"][0]-.6*c(r_[i],14),d["ab"][1]-.40*c(p[i],26),d["ab"][2]-.25*c(t[i],20))
    if not loop: ease_out(D,"vl",VL(ph=D[-1]["vl"]["ph"]),3); ease_out(D,"ab",(0.,0.,0.),3); ease_out(D,"hs",(0.,0.,0.),3)
def frames(an, n):
    T = [2*math.pi*i/n for i in range(n)]
    if an=="picture": return [PICTURE]*n
    if an=="idle":          # poised: a slow breath, the weight on one hip, one foreleg drums, the rose turns
        D = []
        for i,w in enumerate(T):
            b = math.sin(w-.35*math.sin(w)); tap = lambda o: max(0.,math.sin(2*w+o))**2*(math.sin(w+o/2)>0)
            D.append(K(z=.016*b, rot=(1.2*math.sin(w-.4),.8*b,0.), tw=10+2.2*math.sin(w-.6), hd=(2.0*math.sin(w-1.),-1.6*b,-20-3*math.sin(w-.9)), vl=VL((7*math.sin(w-1.2),6*math.sin(w-.8)),0.,w+6.2832,0.), hs=(4*math.sin(w-1.),6*math.sin(w-1.1),0.), ab=(0.,2.2*math.sin(w-1.),1.5*math.sin(w-.8)), face=lids(i), feet={**F0,(0,-1):(.03*tap(0.),0.,.13*tap(0.)),(0,1):(.03*tap(2.4),0.,.10*tap(2.4))},
                hr=((56+3*math.sin(w-.7),-219+4*math.sin(w-.5),765+7*math.sin(w-.6)),(4,7+5*math.sin(w-.6),50),RB[2]), rr=(-9+5*math.sin(w-.9),4*math.sin(w-1.3),14*math.sin(w))))
        return D
    if an=="walk":          # the woman glides, the legs do the work
        return [K(z=.022*math.cos(2*w), rot=(1.8*math.cos(w),3.5+.8*math.cos(2*w),0.), tw=10+3*math.sin(w), hd=(-1.5*math.cos(w-.3),-3.,-20-3*math.sin(w)), vl=VL((-26+3*math.cos(2*w),7*math.cos(w-.5)),14.,w+6.2832,4.), hs=(-14+3*math.cos(2*w-.8),6*math.cos(w-.7),0.), ab=(1.5*math.cos(w-.6),2.5*math.cos(2*w-.7),3*math.sin(w-.7)), feet=gait(w,.17,.24), hr=((52+4*math.cos(2*w),-216,762+6*math.cos(2*w-.6)),RB[1],RB[2]), rr=(-9+3*math.cos(w-.6),-6+3*math.cos(2*w-.9),0.)) for w in T]
    LA = lambda a,b,c: {**F0,(0,1):(a,b,c),(0,-1):(a,-b,c)}          # both forelegs
    WL,WR = ((70,196,872),(.35,.25,1.),(-.84,.32,.3)),((-6,-236,836),(-.05,-.25,1.),(.35,-.9,.05))
    WE = K(z=.17, x=-.11, rot=(0.,-9.,0.), sq=1.02, tw=2., hd=(0.,7.,-14.), vl=VL((6.,0.),10.,7.4,12.), ab=(0.,7.,0.), hl=WL, hr=WR, rr=(-14.,-24.,0.), feet=LA(.12,.32,2.62))
    if an=="windup":          # gathers herself, then the forelegs go up as two lances
        D = shots([(0.,K()),(.15,K(z=-.09,x=.03,rot=(0.,8.,0.),sq=.98,tw=16.,hd=(0.,4.,-20.),hl=((60,96,640),(.6,-.5,.5),(.6,.6,.3)),hr=((74,-170,730),(4,7,50),RB[2]),vl=VL((0.,0.),0.,6.6,0.),feet=LA(.05,.03,.10))),(.44,{**WE,"z":.22,"rot":(0.,-12.,0.),"vl":VL((6.,0.),14.,7.,18.),"feet":LA(.04,.38,2.74)}),(.64,WE),(1.,{**WE,"vl":VL((6.,0.),10.,8.6,12.)})],n)
        for i,d in enumerate(D):
            j = shiver(i,n,.5,.009); d["y"] = j; d["hd"] = (-60*j,d["hd"][1],d["hd"][2])
            if i>=5: d["feet"] = {**d["feet"],(0,1):(.12,.32,2.62+4*j),(0,-1):(.12,-.32,2.62-4*j)}
        return D
    if an=="attack":          # in the air (a loop): forelegs reach ahead, the others fold under her
        return [K(z=.21+.012*math.sin(w), x=.02, y=.010*math.cos(w), rot=(1.6*math.cos(w),13+1.2*math.sin(w),0.), tw=6., hd=(-1.6*math.cos(w),-13.,-16.), vl=VL((-46+5*math.sin(w),8*math.cos(w)),74+8*math.sin(2*w),w+6.2832,24.,20.), hs=(-34+4*math.sin(w-.5),5*math.cos(w),30+5*math.sin(w)), ab=(2.5*math.cos(w-.6),-8+2.5*math.sin(w-.8),0.), hl=((128,128,752+4*math.sin(w)),(.9,.25,.3),(-.2,.3,.9)), hr=((-66,-196,742+4*math.sin(w)),(-.3,-.35,.9),RB[2]), rr=(-16.,-38.,0.), turn={2:(0.,0.,7.)}, go=1., reach=.72+.02*math.sin(2*w), feet={**{(k,q):(0.,0.,.30+.03*math.sin(w+k*1.57+(math.pi if q>0 else 0))) for k in range(4) for q in (1,-1)},(0,1):(.40,.20,1.75+.05*math.sin(w)),(0,-1):(.40,-.20,1.75-.05*math.sin(w))}) for w in T]
    if an=="slam":          # the lances come down, she sinks deep and rises
        D = shots([(0.,K(z=.17,x=.02,rot=(0.,13.,0.),tw=6.,hd=(0.,-13.,-16.),vl=VL((-30.,0.),80.,.2+6.28,24.,20.),ab=(0.,-8.,0.),hl=((120,130,740),(.9,.25,.1),(-.2,.3,.9)),hr=((-40,-200,720),(-.2,-.35,.9),RB[2]),rr=(-16.,-30.,0.),reach=.88,feet=LA(.30,.02,.42))),
            (.11,K(z=-.34,x=.07,rot=(0.,15.,0.),sq=.96,tw=8.,hd=(0.,-15.,-16.),vl=VL((0.,0.),84.,6.9,44.,10.),hs=(0.,0.,36.),ab=(0.,-5.,0.),hl=((128,150,640),(.8,.4,-.45),(.1,.3,.9)),hr=((40,-218,660),(.1,-.5,.8),RB[2]),rr=(-26.,8.,0.),spread=1.16,feet=LA(.24,.10,0.))),
            (.28,K(z=-.24,x=.06,rot=(0.,12.,0.),sq=.98,tw=8.,hd=(0.,-9.,-17.),vl=VL((0.,0.),46.,7.5,28.,25.),hl=((120,140,650),(.8,.35,-.4),(.1,.3,.9)),hr=((44,-214,680),(.1,-.4,.85),RB[2]),rr=(-20.,4.,0.),spread=1.13,feet=LA(.22,.09,0.))),
            (.46,K(z=-.26,x=.05,rot=(0.,11.,0.),sq=.98,tw=9.,hd=(0.,-6.,-18.),vl=VL((0.,0.),16.,8.3,12.,45.),hl=((112,130,646),(.8,.2,-.35),(.2,.4,.9)),hr=((48,-212,690),(.1,-.3,.9),RB[2]),spread=1.10,feet=LA(.20,.07,0.))),
            (.80,K(z=.03,rot=(0.,0.,0.),hl=((50,86,590),(.55,-.7,.2),(.75,.5,.3)),hr=((56,-218,758),RB[1],RB[2]),vl=VL((0.,0.),0.,10.8,0.),feet=LA(.05,.02,.06))),(1.,K(vl=VL((0.,0.),0.,12.566,0.)))],n)
        return D
    if an=="throw":          # the whole body whips round; the rose leaves her hand in the second frame, a new one opens in it
        D = shots([(0.,WE),(.10,K(z=.12,x=.02,rot=(0.,2.,0.),tw=14.,hd=(0.,-4.,-16.),vl=VL((-10.,0.),10.,7.8,10.),hl=((70,150,740),(.6,.5,.4),(.1,.6,.7)),hr=((96,-132,900),(.75,.15,.6),(.2,-.95,.1)),rr=(0.,30.,0.),feet=LA(.50,.22,1.5))),
            (.22,K(z=-.05,x=.13,rot=(0.,12.,0.),sq=.98,tw=40.,hd=(0.,-9.,-34.),vl=VL((-24.,0.),18.,8.4,12.),hl=((-40,150,650),(-.4,.6,-.5),(.3,.8,.3)),hr=((112,-262,792),(.62,-.66,-.30),(.1,-.2,.97)),kr="hip",rr=(0.,60.,0.),feet=LA(.16,.03,0.))),
            (.42,K(z=-.03,x=.11,rot=(0.,10.,0.),sq=.99,tw=38.,hd=(0.,-8.,-34.),vl=VL((-14.,0.),10.,9.2,6.),hl=((-20,140,640),(-.2,.5,-.6),(.4,.8,.3)),hr=((116,-254,772),(.62,-.62,-.32),(.4,-.2,.9)),kr="hip",feet=LA(.14,.03,0.))),
            (.70,K(z=.02,rot=(0.,1.,0.),tw=16.,hd=(0.,-2.,-22.),vl=VL((0.,0.),4.,10.6,0.),hl=((30,90,590),(.4,-.6,.1),(.8,.5,.3)),hr=((80,-214,752),(.35,-.15,.9),RB[2]),kr="hold",feet=LA(.03,0.,.05))),(1.,K(vl=VL((0.,0.),0.,12.566,0.)))],n)
        for d in D: d["hd"] = (d["hd"][0],d["hd"][1],min(d["hd"][2],-7.-d["tw"]))          # her body whips round, her eyes stay on the target
        for i,d in enumerate(D): d["rose"] = (1.,0.,0.,0.,0.,0.,.35,.7,.95,1.)[i]; d["kr"] = "hip" if 1<=i<=5 else "hold"
        return D
    if an=="dazed":          # a swoon: back of the hand to her brow, the rose hangs, the veil is in rags
        return [K(z=-.17+.010*math.sin(2*w), x=-.05, rot=(3.2*math.sin(w),-7+1.2*math.cos(w),0.), tw=10+4*math.sin(w-.4), hd=(6*math.sin(w-.7)-4,7+2.5*math.cos(w-.5),-16+5*math.cos(w-.7)), face="shut" if math.cos(w)>.35 else "half", torn=float(w), kl="swoon", hs=(-8+5*math.cos(w-.9),10*math.sin(w-.9),0.), ab=(3*math.sin(w-1.),6+2*math.sin(w-.6),0.), spread=1.10, hl=((62,70+3*math.sin(w-.7),986+4*math.cos(w-.5)),(-.12,-.80,-.62),(-.85,-.25,.48)), hr=((44+6*math.sin(w-1.),-128+7*math.sin(w-.8),574),(.25,-.2,-1.),(.2,-.95,.1)), rr=(118+7*math.sin(w-1.1),20.,0.)) for w in T]
    return [K(z=-.03+.012*math.cos(w), x=-.11-.02*math.cos(w), rot=(6+3*math.sin(w),-10-2.5*math.cos(w),0.), tw=-4+3*math.sin(w), hd=(6+3*math.sin(w),5+3*math.cos(w),-10.), face="shut", vl=VL((34+10*math.cos(w),-18+10*math.sin(w)),18+6*math.sin(w),8.3+.8*math.sin(w),10.), hs=(16+6*math.cos(w),-10+5*math.sin(w),8.), ab=(3*math.sin(w),7+2.5*math.cos(w),0.), hl=((104,150+5*math.sin(w),800),(.25,-.15,.95),(.85,.45,.1)), hr=((34,-232,742-5*math.sin(w)),(.15,-.35,.9),RB[2]), rr=(-26.,-8.,0.), turn={2:(0.,0.,14.)}, feet={**F0,(0,1):(-.02,.04,.24+.03*math.cos(w)),(1,-1):(0.,-.04,.14-.03*math.cos(w))}) for w in T]
DTS = {"walk":1/20,"windup":.06,"attack":1/20,"throw":.04,"slam":.04}
_p = animator(dict,frames,("windup",),spring,DTS); _h = animator(dict,frames)
def pose(an, i, n):
    """what put() needs: the settings; render_char hands them to place()"""
    d = (_h if an in ("hurt","dazed","picture") else _p)(an,i,n); return {**d,"lean":LEAN7[an](i) if an in LEAN7 else {3:LEAN[an](i)},"tipped":an=="hurt"} if an in LEAN or an in LEAN7 else d
