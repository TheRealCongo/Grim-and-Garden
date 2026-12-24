"""Seamless screen-space land textures (painted procedurally) and the cliff face (rendered from 3D)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
Q=1024                                    # the ground is painted as a flat 1024x1024 square, then squashed 2:1 like the camera does
U,Vv=np.meshgrid((np.arange(Q)+.5)/Q,(np.arange(Q)+.5)/Q)
_K=np.hypot(*np.meshgrid(np.fft.fftfreq(Q)*Q,np.fft.fftfreq(Q)*Q)); _K[0,0]=1e9; _sd={}
def F(c,s,o=4):
    """periodic noise with no grid direction (filtered in the frequency domain), so no patch ever has square edges; same spread as fbm"""
    if (c,o) not in _sd: _sd[c,o]=fbm(c,1,o,s=U[::4,::4],t=Vv[::4,::4]).std()
    k=_K/(c*.62); A=k**-1.9*np.exp(-np.maximum(1-k,0)**2*9)*np.exp(-(k/2.**(o+.5))**2); n=np.fft.ifft2(np.fft.fft2(np.random.RandomState(s*7+11).normal(size=(Q,Q)))*A).real
    return .5+(n-n.mean())/n.std()*_sd[c,o]
def vor(n,seed,warp=.030):
    """periodic jittered Voronoi: edge distance (in cells) and id"""
    r=np.random.RandomState(seed); J=r.rand(n,n,2)*.86+.07; I=r.rand(n,n); x=(U+warp*(F(9,seed+1,2)-.5)+.022*(F(40,seed+5,3)-.5))*n; y=(Vv+warp*(F(9,seed+2,2)-.5)+.022*(F(40,seed+6,3)-.5))*n; i=np.floor(x).astype(int); j=np.floor(y).astype(int); d1=np.full(U.shape,9.); d2=d1.copy(); c=np.zeros(U.shape)
    for a in (-1,0,1):
        for b in (-1,0,1):
            p=J[(j+b)%n,(i+a)%n]; d=np.hypot(i+a+p[...,0]-x,j+b+p[...,1]-y); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); c=np.where(m,I[(j+b)%n,(i+a)%n],c); d1=np.where(m,d,d1)
    return d2-d1,c
def stamp(col,x,y,R,fn):
    """fn(dx,dy)->(mask,colour); pixels wrap round every edge"""
    h,w=col.shape[:2]; X0,Y0=int(x),int(y); xs=np.arange(X0-R,X0+R+1); ys=np.arange(Y0-R,Y0+R+1); dx,dy=np.meshgrid(xs+.5-x,ys+.5-y); m,c=fn(dx,dy); ix=np.ix_(ys%h,xs%w); col[ix]=col[ix]+(c-col[ix])*m[...,None]
def spread(n,seed,w=Q,h=Q):
    """even but irregular scatter (jittered grid)"""
    r=np.random.RandomState(seed); k=int(math.sqrt(n)); p=[((i+r.rand())*w/k,(j+r.rand())*h/k) for i in range(k) for j in range(k)]; r.shuffle(p); return p,r
def leafs(col,n,seed,cols,size,al,ink=.5,mask=None):
    P,r=spread(n,seed)
    for x,y in P:
        if mask is not None and mask[int(y)%Q,int(x)%Q]<r.rand(): continue
        an=r.uniform(0,6.28); q=r.uniform(*size); cc=hx(cols[r.randint(len(cols))])*r.uniform(.9,1.1); a=r.uniform(*al); b=r.uniform(-.25,.25)
        def fn(dx,dy):
            u=(dx*math.cos(an)+dy*math.sin(an))/q; v=(-dx*math.sin(an)+dy*math.cos(an))/q-b*u*u; w=.46*np.sqrt(np.clip(1-u*u,0,1))*(1-.35*u); d=np.where(np.abs(u)<1,np.abs(v)-w,1.)*q; m=1-sm(d,-.6,.6); rim=m*sm(d,-2.0,-.5); rib=m*(1-sm(np.abs(v)*q,.4,1.3)); c=cc*(1-ink*np.maximum(rim,rib*.7))[...,None]*(1+.12*np.sign(v))[...,None]; return m*a,c
        stamp(col,x,y,int(q)+2,fn)
def dots(col,n,seed,cols,size,al,ink=.0,lit=.0,mask=None):
    h,w=col.shape[:2]; P,r=spread(n,seed,w,h); sq=.5 if h<w else 1.
    for x,y in P:
        if mask is not None and mask[int(y*Q/h)%Q,int(x)%Q]<r.rand(): continue
        q=r.uniform(*size); cc=hx(cols[r.randint(len(cols))]); a=r.uniform(*al); e=r.uniform(.7,1.); t=r.uniform(0,3.1)
        def fn(dx,dy):
            dy=dy/ (sq*1.25 if sq<1 else 1); u=dx*math.cos(t)+dy*math.sin(t); v=(-dx*math.sin(t)+dy*math.cos(t))/e; d=np.hypot(u,v)-q; m=1-sm(d,-.7,.7); rim=m*sm(d,-1.9,-.4); g=1+lit*np.clip((-dx*.7-dy*.7)/max(q,1),-1,1); return m*a,cc*(g*(1-ink*rim))[...,None]
        stamp(col,x,y,int(q)+3,fn)
def blades(col,n,seed,cols,L,al,mask=None):
    """upright pen strokes, drawn after the squash (screen space)"""
    h,w=col.shape[:2]; P,r=spread(n,seed,w,h); P.sort(key=lambda p:p[1])
    for x,y in P:
        if mask is not None and mask[int(y*Q/h)%Q,int(x)%Q]<r.rand(): continue
        for b in range(r.randint(1,4)):
            l=r.uniform(*L); lean=r.uniform(-.5,.5); cc=hx(cols[r.randint(len(cols))]); a=r.uniform(*al); wd=r.uniform(.7,1.3)
            def fn(dx,dy): t=np.clip(-dy/l,0,1); d=np.abs(dx-b*2.2-lean*l*t*t)-wd*(1-t*.8); return (1-sm(d,-.4,.6))*((-dy>=0)&(-dy<=l))*a,cc*(1-.30*(1-t))[...,None]
            stamp(col,x,y,int(l)+3,fn)
def ticks(col,n,seed,c,al):
    P,r=spread(n,seed)
    for x,y in P:
        an=r.uniform(-.5,.5)+(1.57 if r.rand()<.3 else 0); l=r.uniform(4,13); k=r.uniform(-.02,.02)
        def fn(dx,dy): u=dx*math.cos(an)+dy*math.sin(an); v=-dx*math.sin(an)+dy*math.cos(an)-k*u*u; return (1-sm(np.abs(v),.5,1.3))*(1-sm(np.abs(u)-l,-3,0))*r_al,hx(c)*np.ones(dx.shape+(1,))
        r_al=r.uniform(*al); stamp(col,x,y,int(l)+3,fn)
def wash(cols,seed,amp=1.,clod=.6,n=40,bank=.5):
    """pigment pools with darker drying edges, clods outlined in broken ink, granulation, soft relief light"""
    a,b,c,d=(hx(q) for q in cols); n1=F(8,seed); n2=F(17,seed+50,3); n3=F(96,seed+90,2); n0=F(2,seed+20,3)
    col=a+(b-a)*(sm(n1,.36,.66)*.62*amp)[...,None]; col=col+(c-col)*(sm(n2,.54,.70)*.5*amp)[...,None]; col=col*(1+(n0-.5)*.07*amp)[...,None]
    for q,l in ((n1,.50),(n2,.60),(n1,.58)): e=np.abs(q-l); col=col*(1-.13*amp*(1-sm(e,.002,.014))*sm(n2 if q is n1 else n1,.42,.55))[...,None]      # drying edges
    e,i=vor(n,seed+3); k=sm(F(6,seed+31,3),.47,.60)*clod; col=col*(1+(i-.5)*.13*clod)[...,None]; col=col+(d-col)*((1-sm(e,.02,.075))*k*.62)[...,None]; col=col*(1+.10*(sm(e,.08,.12)-sm(e,.14,.26))*k)[...,None]
    col=col*(1+(n3-.5)*.20)[...,None]; return col
def relief(col,h,k=1.):
    gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); L=np.clip((gx*.8+gy*.6)*k,-1,1); s=sm(-L,.0,.55); return col*(1+.16*np.clip(L*2,0,1))[...,None]*(1-s[...,None]*(1-arr([.70,.64,.76])))
def squash(c): return (c[0::2]+c[1::2])/2
def texture(name,c):
    c=np.clip(c,0,1); a=np.ones(c.shape[:2]+(4,)); a[...,:3]=c; writepng(os.path.join(ART,name+".png"),a); p=os.path.join(ART,"sprites.json"); d=json.load(open(p)); d.setdefault("textures",{})[name]={"file":name+".png"}
    with open(p+".tmp","w") as f: json.dump(d,f,indent=1)
    os.replace(p+".tmp",p); print("TEX",name,flush=True)
def grounds():
    c=wash(("#96693f","#80533a","#a57a4c","#43261f"),10,clod=.35); k=F(7,15,3); m=sm(k,.36,.62)*.75+.25; leafs(c,3300,1,("#9c6236","#8a5236","#a87341","#7a4633","#8f6a3c"),(8,15),(.30,.55),.45,m); leafs(c,1300,2,("#b9783c","#a85a36","#8c4438","#c0924c","#7d5a34"),(8,16),(.55,.85),.55,m); ticks(c,500,3,"#3b221d",(.2,.5)); c=squash(relief(c,F(20,11,3),3.8)); dots(c,240,4,("#4e3328","#c49a62"),(1.2,2.4),(.4,.8)); texture("ground_litter",c)
    c=wash(("#5d7a6b","#4a6562","#728f70","#233336"),20,clod=.45,n=34); k=sm(F(8,25,3),.42,.62); dots(c,5200,5,("#7d9a72","#8cab86","#486864","#6c8c66"),(1.6,4.6),(.25,.6),.25,.12,k*.8+.2); ticks(c,320,6,"#1f2f32",(.2,.5)); c=squash(relief(c,F(26,21,3),3.2)); dots(c,300,7,("#c9d3a6","#d9cfa8","#a3bd8d"),(1.6,3.2),(.5,.9),.45,.15,k); blades(c,380,8,("#7f9c74","#4b6c60","#93ad7f"),(5,10),(.4,.75),k); texture("ground_fungal",c)
    c=wash(("#7c5a5a","#674651","#8f6d63","#33202b"),30,clod=.6,n=46); w=F(4,35,3)-.5; w2=F(11,37,3)-.5; ph=(U+Vv)*9+w*1.5+w2*.42; f=np.sin(ph*2*math.pi); br=.35+.65*sm(F(6,38,3),.36,.56); c=c*(1+.13*f*br)[...,None]; c=c+(hx("#3a2431")-c)*((1-sm(f,-1.0,-.80))*br*.38)[...,None]; dots(c,1100,9,("#a08070","#543842","#8d6c5e"),(1.8,4.6),(.35,.7),.35,.2); ticks(c,420,10,"#33202b",(.25,.55)); c=squash(relief(c,F(24,31,3)*.6+f*br*.05,5)); dots(c,170,11,("#cdb490","#7f8a55"),(1.2,2.4),(.5,.9)); blades(c,110,12,("#7f8f55","#9aa368"),(5,9),(.5,.8)); texture("ground_garden",c)
    c=wash(("#ae946e","#9c8160","#bda47d","#5f4535"),40,clod=.85,n=27); q=F(5,47,4); ln=(1-sm(np.abs(q-.5),.001,.0055))*sm(F(7,48,3),.44,.58); c=c*(1-.24*ln)[...,None]; q=F(7,57,3); ln=(1-sm(np.abs(q-.47),.001,.004))*sm(F(6,58,3),.48,.6); c=c*(1-.18*ln)[...,None]; ticks(c,480,13,"#5a4032",(.2,.5)); c=squash(relief(c,F(18,41,3)+.02*(q>.5),3.4)); dots(c,260,14,("#d2be98","#7f6750","#8f8478"),(1.4,3.4),(.45,.85),.4,.2); texture("ground_roots",c)
    c=wash(("#7b8262","#677058","#8b9069","#30372f"),50,clod=.35,n=36); k=sm(F(8,55,3),.36,.6)*.8+.2; c=squash(relief(c,F(20,51,3),2.8)); blades(c,4600,15,("#8d9569","#5b6750","#9ca176","#6e7a58","#a9a67c"),(6,13),(.35,.75),k); dots(c,150,16,("#c9c3a8","#8a5a78","#59604c"),(1.2,2.5),(.5,.85)); texture("ground_grave",c)
    c=wash(("#a98a67","#987658","#b79a75","#5f4334"),60,amp=.8,clod=.55,n=34); ticks(c,380,17,"#5f4334",(.2,.45)); dots(c,900,18,("#bda27d","#8a6c52","#9b8b78"),(1.8,5.),(.3,.65),.35,.2); c=squash(relief(c,F(15,61,3),4)); dots(c,170,19,("#a39888","#857a70","#c5b59a"),(2.4,5.2),(.7,.95),.55,.3); texture("ground_path",c)
    n1=F(8,70,4); n2=F(12,71,3); a,b,g=hx("#34443a"),hx("#24312f"),hx("#7c9650"); c=a+(b-a)*sm(n1,.30,.72)[...,None]*.5
    for l in (.47,.56): e=np.abs(n1*.7+n2*.3-l); c=c+(g-c)*((1-sm(e,.002,.011))*sm(F(11,int(l*100),3),.52,.66)*.38)[...,None]
    c=c+(hx("#5f7a48")-c)*(sm(F(16,77,4),.50,.78)*.34)[...,None]; dots(c,420,20,("#8fa85e","#63794a","#4b6050"),(2.,6.5),(.35,.8),.5,.35); c=squash(c); dots(c,120,21,("#b7c98a","#d3dcae"),(1.,2.),(.5,.9)); texture("ground_pool",c)
    c=wash(("#54413a","#453330","#64503f","#20161a"),80,clod=.8,n=36); k=sm(F(13,85,4),.44,.66); c=c+(hx("#5b6340")-c)*(k*.50)[...,None]; dots(c,4600,22,("#74804a","#56633c","#8a9256","#48533a"),(1.8,5.),(.35,.7),.3,.15,k); ticks(c,420,23,"#1c1216",(.3,.6)); c=squash(relief(c,F(20,81,3)+k*.05,6)); dots(c,240,24,("#8a7a68","#6d5d52","#a59a86"),(1.6,3.6),(.5,.9),.5,.25); blades(c,650,25,("#7f8a50","#5a6840"),(5,10),(.45,.8),k); texture("cliff_top",c)
def cliff():
    """a real 3D bank, 1024 px wide and repeating, seen square from the front"""
    bank(); W=1024/PPU; H=256/PPU; r=np.random.RandomState(12); N2=768; s=(np.arange(N2)+.5)/N2; su,tv=np.meshgrid(s,(np.arange(256)+.5)/256)
    f=lambda c,sd,o=4: fbm(c,sd,o,s=su,t=tv/4.); wv=lambda k,p,a: a*np.sin(su*2*math.pi*k+p)
    z=tv+wv(3,0,.018)+wv(5,1.3,.013)+(f(24,5,3)-.5)*.05; lay=[(0,"#54393a"),(.17,"#6a4a40"),(.36,"#85604a"),(.55,"#74513f"),(.69,"#94704f"),(.80,"#6a4a3b"),(.90,"#4d3930")]; col=np.zeros(su.shape+(3,))+hx(lay[0][1])
    for i,(z0,h) in enumerate(lay): col=col+(hx(h)-col)*sm(z,z0-.006,z0+.012)[...,None]; 
    for z0,_ in lay[1:]: col=col*(1-.34*(1-sm(np.abs(z-z0),.002,.011))*sm(f(20,int(z0*90),3),.40,.56))[...,None]
    n1=f(16,7); n3=f(160,9,2); col=col*(1+(sm(n1,.4,.62)-.5)*.20)[...,None]*(1+(n3-.5)*.24)[...,None]; col=col*(.60+.40*sm(tv,.0,.34))[...,None]
    for l in (.44,.52,.60): col=col*(1-.20*(1-sm(np.abs(n1-l),.002,.012)))[...,None]
    mat("cliff","#888888",tex=image("cliff",col),hatch=.30,edge=0.); mat("turf","#6f7a45","#4a5636",var=.65,ns=5); mat("turfd","#4f3b34","#3a2b2a",var=.6)
    dsp=lambda a,b:(fbm(24,31,3,s=a,t=b/4.)-.5)*.16+(fbm(64,33,2,s=a,t=b/4.)-.5)*.05
    ob=[]
    def put(g,x,z,o=0.):          # wall coordinates: x right, z up, front = +X of the model
        for k in (-1,0,1):
            if -1.<x+k*W<W+1.: ob.append(g.x(loc=(o,-(x+k*W),z)))
    g=grid(lambda a,b:(dsp(a%1.,b),-(a*(W+.4)-.2),b*(H+.4)-.25),"cliff",400 if False else 220); g.st=np.stack([-g.v[:,1]/W,g.v[:,2]/H],-1); g.v[:,0]=dsp((-g.v[:,1]/W)%1.,np.clip(g.v[:,2]/H,0,1)); ob.append(g)
    if g.normals().mean(0)[0]<0: g.f=g.f[:, ::-1]
    for k in range(20): s0=r.uniform(.05,.17)*(1 if k%3 else .8); put(ball((s0*.55,s0*1.1,s0*.8),("stone","stone2")[k%2],18,12,.03,k,.9,fn=facet(k,9,.6,.9)),(k+r.uniform(.1,.9))*W/20,r.uniform(.22,1.12),.0)
    for k in range(26): s0=r.uniform(.018,.040); put(ball((s0*.6,s0*1.1,s0*.8),("stone","stone2")[k%2],9,6,.1,k,.7),r.uniform(0,W),r.uniform(.12,1.35),.01)
    for k in range(5): put(bone(r.uniform(.24,.34)).x(rot=(0,0,90)).x(rot=(r.uniform(-50,50),0,0),sc=1.25),(k+r.uniform(.2,.8))*W/5,r.uniform(.35,1.0),.04)
    for k in range(23):           # roots hanging out of the turf
        x=(k+r.uniform(.1,.9))*W/17; L=r.uniform(.35,1.05); r0=r.uniform(.016,.042); a=r.uniform(-.16,.16,3); sg=r.choice([-1,1]); L*=.85; Rc=r.uniform(.045,.105); e=(.055,a[0]+a[1]*.7,-L*.80); tip=[(.06,e[1]+sg*Rc*(1-math.cos(q*5.6)*(1-.55*q)),e[2]-Rc*1.5*math.sin(q*5.6)*(1-.45*q)-.02*q) for q in np.linspace(.08,1,9)]
        put(tube([(-.03,0,.0),(.05,a[0]*.5,-L*.3),(.05,a[0]+a[1]*.5,-L*.58),e]+tip,[r0,r0*.85,r0*.66,r0*.56]+list(np.linspace(r0*.52,.004,9)),("root","rootd")[k%2],8,4,.95,wobble=.18,seed=k),x,1.66,.03)
        for q in (.35,.62): put(ball((r0*.95,r0*.95,r0*.7),("root","rootd")[k%2],8,6,.1,k,.7),x+0,1.66-L*q,.07) if r0>.024 and False else None
        if r0>.028: put(tube([(.05,a[0]*.5,-L*.3),(.055,a[0]*.5+.14*np.sign(a[1]),-L*.48),(.04,a[0]*.5+.20*np.sign(a[1]),-L*.70)],[r0*.55,r0*.4,.003],"rootd",7,4,.8),x,1.66,.03)
    for k in range(74):           # overhanging turf: clods, then grass tufts
        x=(k+r.uniform(0,1))*W/74; s0=r.uniform(.07,.13); put(ball((.10,s0,s0*.72),("turf","turfd","turf")[k%3],12,8,.16,k,.9),x,1.735+.045*math.sin(x/W*2*math.pi*4)+.03*math.sin(x/W*2*math.pi*9)+r.uniform(-.03,.02),.10)
    for k in range(150):
        x=(k+r.uniform(0,1))*W/150; L=r.uniform(.07,.17); b=r.uniform(-.05,.05); put(tube([(0,0,0),(.05,b*.4,-L*.35+.03),(.055,b,-L)],[.013,.010,.002],("turf","moss","lichen","turfd")[k%4],6,3,.65),x,1.70+.045*math.sin(x/W*2*math.pi*4)+.03*math.sin(x/W*2*math.pi*9),.18)
    g=gsum(ob); sc=bpy.context.scene; sc.render.resolution_x=1024; sc.render.resolution_y=256; cam=np.eye(4); cam[:3,0]=(0,-1,0); cam[:3,1]=(0,0,1); cam[:3,2]=(1,0,0)
    # camera +X looking at the wall: screen right must be +(-Y) of the model => right-handed: right x up = back
    cam[:3,2]=np.cross(cam[:3,0],cam[:3,1]); g=g if cam[0,2]>0 else Geo(g.v*arr([-1,1,1]),g.f[:, ::-1],g.m,g.st,g.ink,g.tc); cam[:3,3]=(20*np.sign(cam[0,2]),-W/2,H/2); sc.camera.matrix_world=Matrix(cam.tolist()); sc.camera.data.ortho_scale=W
    back=cam[:3,2]; L=-cam[:3,0]*.62+back*.80+arr([0,0,.85]); L/=np.linalg.norm(L); bpy.data.objects["sun"].matrix_world=Matrix(frame_z((0,0,0),L).tolist())
    for o in setup.obs: bpy.data.objects.remove(o)
    setup.obs=[]; setup.me=bake([(g,np.eye(4))]); o=bpy.data.objects.new("o",setup.me); sc.collection.objects.link(o); setup.obs.append(o); q=os.path.join(TMP,"cliff.png"); shoot(q); a=readpng(q); print("cliff alpha min",a[...,3].min()); texture("cliff_side",a[...,:3])
def rubble():
    G=[ball((.50,.46,.60),"stone",44,28,.02,4,1.15,fn=facet(21,14,.50,.80)).x((-.06,.10,.36),(8,6,30)),ball((.40,.36,.46),"stone2",36,24,.02,7,1.1,fn=facet(33,12,.5,.8)).x(tuple(RIGHT*.36+TOWARD*.10+arr([0,0,.26])),(-10,8,70)),ball((.32,.30,.32),"stone",30,20,.02,8,1.,fn=facet(8,11,.5,.8)).x(tuple(-RIGHT*.42+TOWARD*.14+arr([0,0,.16])),(12,0,10))]
    r=np.random.RandomState(3)
    for k in range(13): a=r.uniform(-1,1); s0=r.uniform(.045,.12); p=RIGHT*a*.62+TOWARD*(.40-.18*abs(a)+r.uniform(-.06,.06)); G.append(ball((s0*1.1,s0,s0*.85),("stone","stone2","soilr")[k%3],14,9,.02,k,.85,fn=facet(k+40,9,.55,.85)).x((p[0],p[1],s0*.35),(0,0,k*50)))
    # cracks drawn on the camera side of the big stone, found by projecting onto its surface
    big=G[0]; n=big.normals(); fr=(n@CDIR)>.15; PV=big.v[fr]
    def crack(pts,w):
        out=[]
        for a,b in pts: d=((PV@RIGHT)-a)**2+((PV@CUP)-b)**2; j=np.argmin(d); base=PV[j]; out.append(base+RIGHT*(a-base@RIGHT)+CUP*(b-base@CUP)+CDIR*.03)
        q=spline(out,1); return tube(q,[w*.4]+[w]*(len(q)-2)+[w*.25],"hole",6,1,0.)
    G+=[crack([(-.04,.78),(.03,.66),(-.05,.55),(.04,.43),(-.03,.31),(.02,.19)],.020),crack([(.03,.66),(.15,.60),(.19,.50)],.013),crack([(-.05,.55),(-.17,.52),(-.23,.42)],.013),crack([(.04,.43),(.13,.36),(.15,.27)],.012),crack([(-.03,.31),(-.13,.27)],.010)]
    return G+[moss((-.12,.14,.88),.15,3,n=14),moss(tuple(-RIGHT*.44+TOWARD*.05+arr([0,0,.45])),.10,4,n=9),moss(tuple(RIGHT*.52+TOWARD*.30+arr([0,0,.05])),.11,5,n=9),rootline([tuple(-RIGHT*.62+arr([0,0,-.02])),tuple(-RIGHT*.50+TOWARD*.30+arr([0,0,.10])),tuple(-RIGHT*.22+TOWARD*.46+arr([0,0,.10])),tuple(-RIGHT*.02+TOWARD*.52+arr([0,0,-.02]))],.035,3,"root")]
def bramble():
    r=np.random.RandomState(14); G=[]
    def cane(p,r0,seed,nt):
        q=spline(p,7); G.append(tube(p,[r0]*(len(p)-2)+[r0*.7,r0*.12],"briar",9,5,1.,wobble=.16,seed=seed))
        for k in np.linspace(2,len(q)-3,nt).astype(int): t=q[k+1]-q[k]; t/=np.linalg.norm(t); d=np.cross(t,r.normal(size=3)); d/=np.linalg.norm(d); b=q[k]+d*r0*.6; G.append(tube([b,b+d*.034+t*.008,b+d*.080+t*.036],[.018,.011,.0015],"thorn",6,2,.65))
    for k in range(15):           # canes springing from a ragged clump and arching over in every direction
        a=k*2.4+r.uniform(-.3,.3); b0=r.uniform(.02,.30); d=RIGHT*math.cos(a)*1.25+TOWARD*math.sin(a)*.75; s=np.cross(d,(0,0,1)); h=r.uniform(.62,1.0)*(1-.2*abs(math.cos(a))); R=r.uniform(.42,.60); sg=r.choice([-1,1])
        z=lambda v:arr([0,0,v]); cane([d*b0*.7+z(-.03),d*b0+s*.06*sg+z(h*.5),d*(b0+R*.35)+s*.10*sg+z(h),d*(b0+R*.75)-s*.04*sg+z(h*.80),d*R*1.08-s*.12*sg+z(h*.36),d*(R*.95)-s*.26*sg+z(h*.20),d*(R*.70)-s*.30*sg+z(h*.46)],r.uniform(.026,.040),k,13)
    for k in range(6): a=k*1.05+.3; d=RIGHT*math.cos(a)*1.2+TOWARD*math.sin(a)*.8; G.append(rootline([tuple(d*.15+arr([0,0,.07])),tuple(d*.34+arr([0,0,.06])),tuple(d*.52+arr([0,0,-.01]))],.042,k,"briar",.012))
    for x,y,zz in ((-.24,.24,.66),(.20,.30,.62),(.02,.36,.36),(.44,.16,.40),(-.46,.12,.34),(-.02,.02,1.0)): p=RIGHT*x+TOWARD*y+arr([0,0,zz]); G+=[leaf(.105-.005*k,.056,"rose",.5+.05*k,.6,.010,[.4,.9,1,.8,.2],7,5,ink=.7).x(tuple(p),(0,-20-7*k,k*137)) for k in range(9)]
    for k in range(20): p=RIGHT*r.uniform(-.55,.55)+TOWARD*r.uniform(-.1,.36)+arr([0,0,r.uniform(.15,.80)]); G.append(leaf(.14,.048,("vlf","moss","lf2")[k%3],.3,.5,.010,jag=.15,seed=k,nu=9,nv=5,ink=.7).x(tuple(p),(0,r.uniform(-40,20),r.uniform(0,360))))
    return G
def spikes():
    r=np.random.RandomState(9); G=[]
    for k,(x,y,h,t) in enumerate(((-.42,.02,.72,-10),(-.27,.10,.98,-3),(-.11,-.04,1.14,5),(.05,.08,.88,-7),(.19,-.05,1.18,4),(.34,.06,.92,10),(.46,-.03,.62,18),(-.35,-.16,.60,-16),(.10,.24,.52,9),(-.17,.26,.44,-9),(.32,.25,.40,14))):
        p=RIGHT*x+TOWARD*y; d=RIGHT*math.sin(math.radians(t))+arr([0,0,math.cos(math.radians(t))])+TOWARD*r.uniform(-.10,.12); m=frame_z(p,d,tuple(RIGHT)); s=1.15 if h>.7 else .9; w=.026*s
        G.append(gsum([tube([(0,0,-.08),(.006,0,h*.45),(-.004,.004,h-.16)],[w,w*.95,w*.9],"iron",9,3,1.,wobble=.10,seed=k),lathe([(0,0),(.034*s,.004),(.038*s,.018),(.024*s,.030),(.066*s,.085),(.046*s,.135),(0,.27*s)],"iron",12,.05,k).x((0,0,h-.17)),ball((.042*s,.042*s,.026),"iron",10,7,.03,ink=.8).x((0,0,h-.27))]).x(m=m))
        for j in range(4): a=j*1.57+k; s0=r.uniform(.05,.095); G.append(ball((s0*1.15,s0,s0*.7),("soilr","clod","stone2")[(j+k)%3],10,7,.16,j+k*5,.85).x((p[0]+.075*math.cos(a),p[1]+.075*math.sin(a),.015),(0,0,j*60)))
    f=lambda x,y,z: tuple(RIGHT*x+TOWARD*y+arr([0,0,z])); G+=[tube([f(-.36,.05,.44),f(-.12,.06,.50),f(.06,.10,.44),f(.21,.06,.52)],.019,"iron",8,4,.95),tube([f(.17,.10,.30),f(.30,.12,.36),f(.44,.06,.30)],.017,"iron",8,3,.95),tube([f(-.45,.12,.02),f(-.33,.14,.22),f(-.20,.06,.36),f(-.27,.15,.52),f(-.16,.08,.66)],[.018,.017,.015,.012,.004],"briar",7,5,.85)]
    return G
def tendrils(col,n,seed,cols,L,w,al,lit=.35):
    """thin roots that wander and finish in a curl, slightly raised from the soil"""
    P,r=spread(n,seed)
    for x,y in P:
        N=int(r.uniform(*L)/1.6); a=r.uniform(0,6.28); sg=r.choice([-1,1]); w0=r.uniform(*w); cc=hx(cols[r.randint(len(cols))]); A=r.uniform(*al); ph=r.uniform(0,6.28); end=r.uniform(9,16); pts=[]
        for i in range(N): u=i/N; a+=sg*1.6*(.012*math.sin(ph+u*7)+(1/end)*max(0,(u-.38)/.62)**1.25*2.5); x+=1.6*math.cos(a); y+=1.6*math.sin(a); pts.append((x,y,w0*(1-.72*u)))
        for off,c2,k in ((-1.4,np.clip(cc*1.9+.06,0,1),lit),(1.5,cc*.45,.45),(0,cc,1.)):
            for px,py,q in pts: stamp(col,px+off,py+off,4,lambda dx,dy:((1-sm(np.hypot(dx,dy)-q,-.6,.7))*A*k,c2*np.ones(dx.shape+(1,))))
def scratches(col,n,seed,c,al):
    """little bundles of parallel pen strokes"""
    P,r=spread(n,seed)
    for x,y in P:
        an=r.choice([.55,-.6,.5])+r.uniform(-.15,.15); ca,sa=math.cos(an),math.sin(an); A=r.uniform(*al)
        for j in range(r.randint(3,7)):
            l=r.uniform(5,15); px=x-sa*j*4.6+r.uniform(-2,2); py=y+ca*j*4.6+r.uniform(-1,1)
            stamp(col,px,py,int(l)+2,lambda dx,dy:((1-sm(np.abs(-dx*sa+dy*ca),.35,1.15))*(1-sm(np.abs(dx*ca+dy*sa)-l,-4,0))*A,hx(c)*np.ones(dx.shape+(1,))))
def story():
    """the storybook grounds: dim soil under scratchy ink, one muted hue per region"""
    want=[a for a in args() if a.startswith(("ground","cliff_top"))]; go=lambda n: not want or n in want
    if go("ground_litter"):
        c=wash(("#73624f","#5d4d44","#837055","#2a2124"),10,clod=.40); k=F(7,15,3); m=sm(k,.36,.62)*.75+.25; leafs(c,1500,1,("#776450","#645248","#836c50","#594944"),(8,14),(.35,.6),.5,m); tendrils(c,16,5,("#33282a","#3d3130"),(90,190),(1.4,2.4),(.7,.9)); leafs(c,300,2,("#7d5c42","#8d6a48","#6e543f"),(8,14),(.6,.85),.6,m); leafs(c,46,22,("#c0642c","#b04f2a"),(9,15),(.85,1.),.6); scratches(c,170,3,"#231a1c",(.3,.6)); ticks(c,600,4,"#231a1c",(.3,.6)); texture("ground_litter",squash(relief(c,F(20,11,3),3.8)))
    if go("ground_fungal"):
        c=wash(("#4f6d70","#3e585f","#607f80","#18262b"),20,clod=.45,n=34); k=sm(F(8,25,3),.42,.62); dots(c,2600,5,("#648482","#456064","#74938c"),(1.6,4.2),(.25,.55),.3,.12,k*.8+.2); tendrils(c,9,6,("#1f3034","#2a3c40"),(80,170),(1.3,2.2),(.65,.85)); scratches(c,170,6,"#142024",(.3,.6)); ticks(c,420,7,"#142024",(.3,.55)); c=squash(relief(c,F(26,21,3),3.4)); dots(c,170,7,("#b9cdb4","#9fc0a4"),(1.4,2.8),(.5,.85),.5,.15,k); texture("ground_fungal",c)
    if go("ground_garden"):
        c=wash(("#6b4c63","#573a53","#7b5a6e","#261826"),30,clod=.55,n=46); w=F(4,35,3)-.5; w2=F(11,37,3)-.5; f=np.sin(((U+Vv)*9+w*1.7+w2*.5)*2*math.pi); br=.35+.65*sm(F(6,38,3),.36,.56); c=c*(1+.12*f*br)[...,None]; c=c+(hx("#271926")-c)*((1-sm(f,-1.0,-.76))*br*.50)[...,None]
        dots(c,800,9,("#876a7a","#4a3348","#987c86"),(1.8,4.2),(.35,.7),.4,.2); tendrils(c,13,15,("#2c1e2c","#3a2933"),(90,180),(1.3,2.2),(.7,.9)); scratches(c,190,10,"#201522",(.3,.6)); ticks(c,520,11,"#201522",(.3,.6)); c=squash(relief(c,F(24,31,3)*.6+f*br*.05,5)); blades(c,80,12,("#6d7657","#80866a"),(6,11),(.5,.85)); texture("ground_garden",c)
    if go("ground_roots"):
        c=wash(("#8b7752","#735f42","#9d885e","#352a1e"),40,clod=.80,n=27); q=F(5,47,4); ln=(1-sm(np.abs(q-.5),.001,.0050))*sm(F(7,48,3),.46,.60); c=c*(1-.40*ln)[...,None]; tendrils(c,20,16,("#4a3a29","#5a4833","#b09a70"),(100,210),(1.6,3.0),(.75,.95)); scratches(c,170,13,"#2f2419",(.3,.55)); ticks(c,480,14,"#2f2419",(.25,.5)); c=squash(relief(c,F(18,41,3),3.6)); dots(c,200,14,("#b8a478","#5f4e37","#7a7064"),(1.4,3.2),(.45,.8),.45,.2); texture("ground_roots",c)
    if go("ground_grave"):
        c=wash(("#626d4a","#4f593d","#737e56","#22271a"),50,clod=.38,n=36); k=sm(F(8,55,3),.36,.6)*.8+.2; tendrils(c,8,17,("#2b3021","#383c2a"),(80,160),(1.3,2.1),(.65,.85)); scratches(c,190,18,"#1c2016",(.3,.6)); c=squash(relief(c,F(20,51,3),3.0)); blades(c,3000,15,("#717b55","#4a5439","#838b66","#5b6547"),(6,14),(.35,.75),k); dots(c,110,16,("#bdb79c","#454b38"),(1.2,2.4),(.5,.85)); texture("ground_grave",c)
    if go("ground_path"):
        c=wash(("#a09482","#8a7e6e","#b2a692","#41372f"),60,amp=.8,clod=.60,n=34); scratches(c,170,19,"#3a302a",(.25,.5)); ticks(c,480,17,"#3a302a",(.25,.5)); dots(c,900,18,("#b3a791","#7c6f60","#928a80"),(1.8,5.),(.3,.65),.45,.2); c=squash(relief(c,F(15,61,3),4)); dots(c,170,19,("#a8a096","#7a7168","#c4baa4"),(2.4,5.0),(.7,.95),.6,.3); texture("ground_path",c)
    if go("ground_pool"):
        n1=F(8,70,4); n2=F(12,71,3); a,b,g=hx("#22302a"),hx("#121b1a"),hx("#8fb04a"); c=a+(b-a)*sm(n1,.30,.72)[...,None]*.7
        for l in (.45,.53,.60): e=np.abs(n1*.7+n2*.3-l); c=c+(g-c)*((1-sm(e,.001,.010))*sm(F(9,int(l*100),3),.50,.66)*.55)[...,None]
        c=c+(hx("#4b6430")-c)*(sm(F(14,77,4),.52,.76)*.36)[...,None]; dots(c,300,20,("#6f8c3c","#46592f"),(1.6,5.),(.4,.8),.5,.35); c=squash(c); dots(c,90,21,("#c4dc84","#a4c25c"),(1.,1.9),(.6,.95)); texture("ground_pool",c)
    if go("cliff_top"):
        c=wash(("#54474a","#40353a","#645654","#191216"),80,clod=.8,n=36); k=sm(F(13,85,4),.46,.70); c=c+(hx("#525a3e")-c)*(k*.42)[...,None]; dots(c,2400,22,("#666e4a","#4b523a","#7a8058"),(1.8,4.6),(.3,.6),.35,.15,k); tendrils(c,14,23,("#2a2024","#6d5d54"),(90,180),(1.6,2.8),(.7,.9)); scratches(c,220,24,"#161014",(.35,.65)); ticks(c,480,23,"#161014",(.3,.6)); c=squash(relief(c,F(20,81,3)+k*.05,5)); dots(c,200,24,("#8b7f78","#655a58","#a59b8e"),(1.6,3.4),(.5,.9),.55,.25); blades(c,320,25,("#727a54","#525a40"),(5,10),(.45,.8),k); texture("cliff_top",c)
if __name__=="__main__":
    want=args() or ["grounds","cliff","props"]; setup(16)
    if "cliff" in want: cliff()
    if "props" in want:
        bank(); mat("soilr","#72513f","#51392f",var=.6,ns=7); out=[render_prop(n,[(gsum(f()),np.eye(4))],360,400,300,b) for n,f,b in (("rubble",rubble,.62),("bramble",bramble,.60),("gate_spikes",spikes,.50))]; contact(out,os.path.join(TMP,"barriers.png"),3,(300,270))
    if "grounds" in want: grounds()
    if "story" in want: story()
