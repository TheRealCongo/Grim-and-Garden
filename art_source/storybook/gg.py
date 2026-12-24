"""Grim & Garden shared art kit: geometry, watercolour/ink materials, dimetric camera, render, sheet packing.
Axes: models face +X, +Y is their left, +Z up. Everything is original procedural geometry."""
import bpy, math, os, sys, json, zlib, struct, time
import numpy as np
from mathutils import Matrix

SRC = os.path.dirname(os.path.abspath(__file__))
ART = os.environ.get("GG_ART", os.path.join(__import__("tempfile").gettempdir(), "grim_garden_art", "story_art"))   # the storybook look is written to a test folder unless GG_ART names the game folder
TMP = os.path.join(__import__("tempfile").gettempdir(), "grim_garden_art", "story")
PPU = 192 / math.sqrt(2)          # pixels per Blender unit
INK = 0.0195                       # base outline thickness in units
VUP = math.cos(math.radians(30))   # screen height of one vertical unit

# ---------------------------------------------------------------- numpy helpers
def arr(x): return np.asarray(x, dtype=np.float64)

def wob(p, seed=0, freq=4.0, n=5):
    """cheap smooth noise in about -1..1 for points p (N,3)"""
    r = np.random.RandomState(seed + 17)
    k = r.normal(size=(n, 3)); k /= np.linalg.norm(k, axis=1)[:, None]
    k *= freq * r.uniform(.6, 1.7, (n, 1)); ph = r.uniform(0, 6.28, n)
    return np.sin(p @ k.T + ph).sum(1) / (n * .62)

def rotm(rx=0, ry=0, rz=0):
    """degrees, applied X then Y then Z"""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = arr([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    Y = arr([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    Z = arr([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Z @ Y @ X

def M(loc=(0,0,0), rot=(0,0,0), sc=1.0):
    m = np.eye(4); s = arr([sc]*3 if np.isscalar(sc) else sc)
    m[:3,:3] = rotm(*rot) * s[None,:]; m[:3,3] = loc
    return m

def frame_z(p, d, roll=(1,0,0)):
    """matrix at p whose local +Z points along d; local +X stays near `roll`"""
    z = arr(d); z = z/np.linalg.norm(z); x = arr(roll); x = x - z*(x@z)
    if np.linalg.norm(x) < 1e-4: x = arr([0,1,0]) - z*z[1]
    x /= np.linalg.norm(x); y = np.cross(z, x)
    m = np.eye(4); m[:3,0]=x; m[:3,1]=y; m[:3,2]=z; m[:3,3]=p
    return m

def xf(m, p):
    p = arr(p); return (m[:3,:3] @ p.T).T + m[:3,3]

def spline(pts, n):
    """Catmull-Rom through pts, n samples per span"""
    p = arr(pts)
    if len(p) < 3 or n <= 1: return p
    q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a,b,c,d = q[i-1],q[i],q[i+1],q[i+2]
            out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-1]); return arr(out)

# ---------------------------------------------------------------- geometry
class Geo:
    """triangles with per-face material, texture coords (tc), surface coords (st), ink weight"""
    def __init__(s, v, f, mat, st=None, ink=1.0, tc=None):
        s.v = arr(v); s.f = np.asarray(f, dtype=np.int64).reshape(-1,3)
        s.m = [mat]*len(s.f) if isinstance(mat, str) else list(mat)
        s.tc = s.v.copy() if tc is None else arr(tc)
        s.st = np.zeros((len(s.v),2)) if st is None else arr(st)
        s.ink = np.full(len(s.v), float(ink)) if np.isscalar(ink) else arr(ink)
        s._fin = None
    def __add__(a, b): return gsum([a,b])
    def x(s, loc=(0,0,0), rot=(0,0,0), sc=1.0, m=None):
        m = M(loc, rot, sc) if m is None else m
        f = s.f if np.linalg.det(m[:3,:3]) > 0 else s.f[:, ::-1]
        return Geo(xf(m, s.v), f, s.m, s.st, s.ink, s.tc)
    def mir(s): return s.x(sc=(1,-1,1))
    def d(s, fn):
        """deform: fn(v)->v"""
        return Geo(fn(s.v.copy()), s.f, s.m, s.st, s.ink, s.tc)
    def rough(s, amp, freq=6, seed=0):
        return Geo(s.v + s.normals()*(wob(s.v, seed, freq)*amp)[:,None], s.f, s.m, s.st, s.ink, s.tc)
    def normals(s):
        a,b,c = (s.v[s.f[:,i]] for i in range(3)); fn = np.cross(b-a, c-a)
        _, inv = np.unique(np.round(s.v, 5), axis=0, return_inverse=True); inv = inv.reshape(-1)
        n = np.zeros((inv.max()+1, 3))
        for i in range(3): np.add.at(n, inv[s.f[:,i]], fn)
        l = np.linalg.norm(n, axis=1); l[l<1e-12] = 1
        return (n/l[:,None])[inv]
    def fin(s):
        """cached ink hull"""
        if s._fin is None:
            keep = (s.ink > 0)[s.f].all(1)
            gap = np.clip((wob(s.v,21,4.5)+1.02)/.35,.12,1)                       # the pen lifts here and there
            t = INK*1.12 * s.ink * np.clip(.90 + .55*wob(s.v,3,8) + .22*wob(s.v,8,24), .22, 1.75) * gap
            s._fin = (s.v + s.normals()*t[:,None], s.f[keep][:, ::-1])
        return s._fin

def gsum(gs):
    gs = [g for g in gs if g is not None]
    n = np.cumsum([0]+[len(g.v) for g in gs])
    return Geo(np.vstack([g.v for g in gs]), np.vstack([g.f+n[i] for i,g in enumerate(gs)]), sum((g.m for g in gs), []),
               np.vstack([g.st for g in gs]), np.concatenate([g.ink for g in gs]), np.vstack([g.tc for g in gs]))

def grid_faces(nu, nv, wrap=False):
    f = []
    for i in range(nu-1):
        for j in range(nv if wrap else nv-1):
            a=i*nv+j; b=i*nv+(j+1)%nv; c=(i+1)*nv+(j+1)%nv; d=(i+1)*nv+j
            f += [(a,b,c),(a,c,d)]
    return np.array(f)

def clean(v, f):
    a,b,c = (v[f[:,i]] for i in range(3)); return f[np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-10]

def ball(r=1., mat="ink", seg=20, rings=12, wobble=.03, seed=0, ink=1.0, p=1.0, fn=None):
    """wobbly ellipsoid; p<1 boxier; fn deforms the unit sphere before scaling"""
    r = arr([r]*3 if np.isscalar(r) else r)
    T, H = np.meshgrid(np.linspace(0, math.pi, rings+1), np.linspace(0, 2*math.pi, seg, endpoint=False), indexing="ij")
    c = np.stack([np.sin(T)*np.cos(H), np.sin(T)*np.sin(H), -np.cos(T)], -1).reshape(-1,3); c[np.abs(c)<1e-12] = 0
    if p != 1: c = np.sign(c)*np.abs(c)**p
    if fn: c = fn(c)
    v = c*(1 + wobble*wob(c, seed, 2.6))[:,None]*r
    st = np.stack([H/(2*math.pi), T/math.pi], -1).reshape(-1,2)
    return Geo(v, clean(v, grid_faces(rings+1, seg, True)), mat, st, ink)

def lathe(prof, mat, seg=24, wobble=.02, seed=0, sm=1, ink=1.0, ell=(1,1)):
    """revolve [(r,z)...] listed bottom to top on the outside"""
    p = spline([(a,b,0) for a,b in prof], sm)[:, :2] if sm > 1 else arr(prof)
    H = np.linspace(0, 2*math.pi, seg, endpoint=False); n = len(p); R = np.maximum(p[:,0],0)
    v = np.stack([np.outer(R, np.cos(H))*ell[0], np.outer(R, np.sin(H))*ell[1], np.repeat(p[:,1:2], seg, 1)], -1).reshape(-1,3)
    w = wob(v, seed, 7)*wobble; v[:,0] *= 1+w; v[:,1] *= 1+w
    st = np.stack([np.tile(H/(2*math.pi), n), np.repeat(np.linspace(0,1,n), seg)], -1)
    return Geo(v, clean(v, grid_faces(n, seg, True)), mat, st, ink)

def tube(pts, rad, mat, seg=9, sm=4, ink=1.0, flat=1.0, closed=False, wobble=0, seed=0):
    """swept tube, rounded ends; rad scalar or per-point list"""
    P = arr(pts); R = arr([rad]*len(P) if np.isscalar(rad) else rad)
    if closed: P = np.vstack([P, P[:1]]); R = np.append(R, R[0])
    q = spline(np.hstack([P, R[:,None]]), sm); P, R = q[:,:3], np.maximum(q[:,3], .0008)
    if closed: P, R = P[:-1], R[:-1]
    n = len(P)
    T = np.roll(P,-1,0)-np.roll(P,1,0) if closed else np.gradient(P, axis=0)
    T = T/np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:,None]
    if not closed:   # rounded caps
        P = np.vstack([P[0]-T[0]*R[0]*.7, P[0]-T[0]*R[0]*.42, P, P[-1]+T[-1]*R[-1]*.42, P[-1]+T[-1]*R[-1]*.7])
        T = np.vstack([T[0],T[0],T,T[-1],T[-1]]); R = np.concatenate([[R[0]*.03,R[0]*.7],R,[R[-1]*.7,R[-1]*.03]]); n += 4
    up = arr([0,0,1.]) if abs(T[0][2]) < .9 else arr([1.,0,0]); N = np.cross(T[0], up); N /= np.linalg.norm(N)
    v=[]; H = np.linspace(0, 2*math.pi, seg, endpoint=False); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    for i in range(n):
        N = N - T[i]*(N@T[i]); N = N/max(np.linalg.norm(N),1e-9); B = np.cross(T[i], N)
        v.append(P[i] + R[i]*(np.outer(np.cos(H),N) + np.outer(np.sin(H),B)*flat))
    v = np.vstack(v)
    if wobble: v = v + (v-np.repeat(P,seg,0))*(wob(v,seed,14)*wobble)[:,None]
    f = grid_faces(n, seg, True)
    if closed:
        b = (n-1)*seg; f = np.vstack([f, [t for j in range(seg) for t in ((b+j, b+(j+1)%seg, (j+1)%seg), (b+j, (j+1)%seg, j))]])
    hh = np.tile(H,n); rr = np.repeat(R,seg); ll = np.repeat(L,seg)
    return Geo(v, f, mat, np.stack([hh/(2*math.pi), ll], -1), np.clip(rr/.013,.4,1)*ink, np.stack([rr*np.cos(hh), rr*np.sin(hh), ll], -1)+seed*.37)

def sheet(fn, mat, nu=12, nv=8, th=.02, ink=1.0, back=None):
    """thick surface from fn(U,V)->x,y,z arrays with u,v in 0..1"""
    U, V = np.meshgrid(np.linspace(0,1,nu), np.linspace(0,1,nv), indexing="ij")
    p = np.stack(np.broadcast_arrays(*fn(U,V)), -1).astype(float)
    n = np.cross(np.gradient(p,axis=0), np.gradient(p,axis=1)); n /= np.maximum(np.linalg.norm(n,axis=2),1e-9)[...,None]
    a = (p+n*th/2).reshape(-1,3); b = (p-n*th/2).reshape(-1,3); k = nu*nv
    fb = grid_faces(nu,nv); fa = fb[:, ::-1]                       # normal of the front = dU x dV
    rim = [i*nv for i in range(nu)] + [(nu-1)*nv+j for j in range(1,nv)] + [i*nv+nv-1 for i in range(nu-2,-1,-1)] + [j for j in range(nv-2,0,-1)]
    fr = []; m = len(rim)
    for i in range(m):
        x,y = rim[i], rim[(i+1)%m]; fr += [(x,x+k,y+k),(x,y+k,y)]
    st = np.stack([U.ravel(),V.ravel()],-1)
    return Geo(np.vstack([a,b]), np.vstack([fa,fb+k,np.array(fr)]), [mat]*len(fa)+[back or mat]*len(fb)+[mat]*len(fr), np.vstack([st,st]), ink)

def leaf(L, W, mat, curl=0., cup=0., th=.012, prof=None, nu=14, nv=7, jag=0., seed=0, twist=0, ink=1.0):
    """leaf/blade along +X, flat in XY, W half width; prof = width multipliers along the length"""
    prof = prof or [.15,.7,1,.95,.7,.35,.03]; j = np.random.RandomState(seed).uniform(-jag,jag,(nu,2))
    def fn(U,V):
        s = V*2-1; w = np.interp(U, np.linspace(0,1,len(prof)), prof)*W
        w = w*(1 + np.where(s<0, j[:,0][:,None], j[:,1][:,None])*np.abs(s)); y = s*w
        return U*L, y*np.cos(twist*U), curl*U**2*L + cup*(s**2)*w + y*np.sin(twist*U)
    return sheet(fn, mat, nu, nv, th, ink)

def box(size, mat, b=.02, wobble=.0, seed=0, ink=1.0, taper=1.0, n=5):
    """rounded box centred at origin"""
    h = arr(size)/2; b = min(b, h.min()*.98)
    def ax1(i):
        e = np.linspace(-1,1,n)*(h[i]-b); k = b*(1-math.cos(math.pi/4)); return np.concatenate([[-h[i]],[-h[i]+k*.9],e,[h[i]-k*.9],[h[i]]])
    V=[]; F=[]; o=0; E=[ax1(i) for i in range(3)]; N=len(E[0])
    for ax in range(3):
        for sg in (-1,1):
            i,j = (ax+1)%3,(ax+2)%3; A,B = np.meshgrid(E[i],E[j],indexing="ij"); c = np.zeros(A.shape+(3,)); c[...,ax]=sg*h[ax]; c[...,i]=A; c[...,j]=B
            F.append(grid_faces(N,N)+o); V.append(c.reshape(-1,3)); o += N*N
    p = np.vstack(V); q = np.clip(p, -(h-b), h-b); d = p-q; l = np.linalg.norm(d,axis=1); l[l<1e-9]=1; v = q+d/l[:,None]*b
    f = clean(v, np.vstack(F)); a,bb,cc = (v[f[:,i]] for i in range(3)); flip = (np.cross(bb-a,cc-a)*(a+bb+cc)).sum(1)<0; f[flip] = f[flip][:, ::-1]
    if taper != 1: k = 1+(taper-1)*(v[:,2]/size[2]+.5); v[:,0]*=k; v[:,1]*=k
    if wobble: v = v + np.stack([wob(v,seed+i,5) for i in range(3)],-1)*wobble
    return Geo(v, f, mat, None, ink)

def stroke(pts, w=.006, sm=4, mat="inkline"):
    """drawn ink line lying on a surface"""
    p = arr(pts); r = w*(1-.6*np.abs(np.linspace(-1,1,len(p)))**2)
    g = tube(p, list(r), mat, seg=6, sm=sm); g.ink[:] = 0; return g

def ik(s, h, l1, l2, pole):
    """elbow/knee position"""
    s,h,pole = arr(s),arr(h),arr(pole); d = h-s; D = max(np.linalg.norm(d),1e-6); u = d/D
    if D >= l1+l2: return s+d*l1/(l1+l2)
    a = (l1*l1-l2*l2+D*D)/(2*D); hgt = math.sqrt(max(l1*l1-a*a,0)); p = pole-u*(pole@u); p = p/max(np.linalg.norm(p),1e-9)
    return s+u*a+p*hgt

def eyeball(c, d, r, pup=.35, white="eye", pupil="pupil", ink=.8, flat=.9):
    """eye at c looking along d"""
    d = arr(d)/np.linalg.norm(d); m = frame_z(c, d); return ball((r,r,r*flat), white, 16, 10, 0, ink=ink).x(m=m) + ball((r*pup,r*pup,r*.22), pupil, 12, 8, 0, ink=0).x(m=m@M((0,0,r*flat*.90)))
def lidcap(c, d, r, tilt=0, drop=.5, m="skin", ink=.9, flat=.9):
    """angry/tired eyelid over an eyeball: a dome covering the upper part; tilt in degrees"""
    d = arr(d)/np.linalg.norm(d); up = arr([0,0,1])-d*d[2]; f = frame_z(c, d, -up); a1 = lerp(.7, 2.5, drop)
    def fn(U,V):
        th = .02+U*a1; ph = (V-.5)*math.pi; q = r*1.10
        return -q*np.cos(th)+0*V, q*np.sin(th)*np.sin(ph), q*flat*np.sin(th)*np.cos(ph)
    return sheet(fn, m, 9, 13, r*.14, ink).x(m=f@M(rot=(0,0,tilt)))
def maw(fp, w, top, bot, mouth="mouth", teeth="teeth", nt=5, nb=4, L=.05, tw=.022, lift=.006, seed=0):
    """open mouth painted on a surface: fp(y,z,lift) -> point, top/bot(t) heights for t -1..1"""
    def fn(U,V):
        t = V*2-1; z = top(t)+(bot(t)-top(t))*U; q = np.array([[fp(a,b,lift) for a,b in zip(r1,r2)] for r1,r2 in zip(t*w+0*U, z)]); return q[...,0], q[...,1], q[...,2]
    G = [sheet(fn, mouth, 7, 15, .010, .9)]; r = np.random.RandomState(seed)
    for n,f,s in ((nt,top,-1),(nb,bot,1)):
        for t in (np.linspace(-.78,.78,n) if n else []):
            l = min(L*r.uniform(.75,1.25), abs(top(t)-bot(t))*.62); p = [fp(t*w,f(t),lift+.010), fp(t*w+r.uniform(-.004,.004),f(t)+s*l*.55,lift+.020), fp(t*w,f(t)+s*l,lift+.014)]; G.append(tube(p,[tw,tw*.72,.002],teeth,6,3,.55,flat=.6))
    return gsum(G)

def lerp(a, b, t): return a+(b-a)*t
def ease(t): t = min(max(t,0),1); return t*t*(3-2*t)

# ---------------------------------------------------------------- materials
def lin(h):
    if not isinstance(h, str): return tuple(h)[:3]
    h = h.lstrip("#"); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)

class NT:
    def __init__(s, m): s.t = m.node_tree; s.t.nodes.clear()
    def n(s, typ, ins=None, **kw):
        n = s.t.nodes.new(typ)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in (ins or {}).items(): s.set(n.inputs[k], v)
        return n
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, tuple) and len(v)==3 and sock.type=="RGBA": sock.default_value = (*v,1)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False): return s.n("ShaderNodeMath", {0:a,1:b,2:c}, operation=op, use_clamp=clamp).outputs[0]
    def mix(s, f, a, b, blend="MIX"): return s.n("ShaderNodeMix", {0:f,6:a,7:b}, data_type="RGBA", blend_type=blend).outputs[2]
    def ss(s, x, a, b): return s.n("ShaderNodeMapRange", {0:x,1:a,2:b,3:0.,4:1.}, interpolation_type="SMOOTHSTEP").outputs[0]
    def noise(s, vec, scale, det=2., rough=.55): return s.n("ShaderNodeTexNoise", {"Vector":vec,"Scale":scale,"Detail":det,"Roughness":rough}).outputs[0]
    def light(s, node): return s.n("ShaderNodeRGBToBW", {0:s.n("ShaderNodeShaderToRGB", {0:node.outputs[0]}).outputs[0]}).outputs[0]

_m = {}
def tone(h, k):
    """storybook palette: drain the colour towards bone and grey-violet"""
    if not isinstance(h,str) or k<=0: return h
    c = arr([int(h.lstrip("#")[i:i+2],16)/255 for i in (0,2,4)]); g = c@arr([.3,.55,.15]); c = g+(c-g)*(1-.32*k); c = c*(1-.02*k); c = c+(arr([.33,.29,.38])-c)*.10*k
    return "#%02x%02x%02x" % tuple(int(round(v*255)) for v in np.clip(c,0,1))
def mat(name, c, c2=None, var=.5, hatch=.35, gloss=0., emit=0., edge=.45, ns=5., grad=None, stripe=None, rings=None, spots=None, hf=15., flatlit=0., tex=None, tn=1.):
    """Watercolour banding, purple shade, edge pigment and Gorey hatching. c main colour, c2 second pigment; grad=(hex,z0,z1) on tc z;
    stripe=(count,width,hex) round u; rings=(freq,width,hex) along v; spots=(hex,scale,threshold); flatlit=ignore light.
    Every material has the SAME node graph (only values differ) so the shader compiles once."""
    c, c2 = tone(c,tn), tone(c2,tn); grad = grad and (tone(grad[0],tn),*grad[1:]); spots = spots and (tone(spots[0],tn),*spots[1:]); stripe = stripe and (*stripe[:2],tone(stripe[2],tn)); rings = rings and (*rings[:2],tone(rings[2],tn)); hatch = min(hatch*1.9,.78); hf *= 1.35
    m = bpy.data.materials.new(name); m.use_nodes = True; T = NT(m); K = (0.,0.,0.)
    c = lin(c); c2 = lin(c2) if c2 else (c[0]*.62, c[1]*.52, c[2]*.62)
    tc = T.n("ShaderNodeAttribute", attribute_name="tc").outputs["Vector"]; st = T.n("ShaderNodeAttribute", attribute_name="st").outputs["Vector"]
    xyz = T.n("ShaderNodeSeparateXYZ", {0:tc}).outputs; S = T.n("ShaderNodeSeparateXYZ", {0:st}).outputs
    n1 = T.noise(tc, float(ns), 3.); n2 = T.noise(tc, ns*4.6, 2.); a1 = T.m("SUBTRACT",n1,.5); a2 = T.m("SUBTRACT",n2,.5)
    f = T.ss(n1, .36, .68); base = T.mix(T.m("MULTIPLY", f, var*1.5, clamp=True), c, c2)
    g = grad or (K,0.,1.); gc = lin(g[0]); z = T.m("ADD", xyz[2], T.m("MULTIPLY", a2, abs(g[2]-g[1])*.8))
    base = T.mix(T.m("MULTIPLY", T.ss(z,float(g[1]),float(g[2])), 1. if grad else 0.), base, T.mix(T.m("MULTIPLY",f,.5), gc, tuple(x*.65 for x in gc)))
    s = spots or (K,1.,2.); base = T.mix(T.ss(T.noise(tc,float(s[1]),1.), float(s[2]), s[2]+.04), base, lin(s[0]))
    if tex: base = T.n('ShaderNodeTexImage', {0:st}, image=tex).outputs[0]
    for prm, ax in ((stripe,0),(rings,1)):
        q = prm or (1.,0.,K); fr = T.m("ABSOLUTE", T.m("SUBTRACT", T.m("FRACT", T.m("MULTIPLY", S[ax], float(q[0]))), .5))
        base = T.mix(T.m("MULTIPLY", T.m("SUBTRACT", 1., T.ss(fr, q[1]*.35, q[1]*.65+1e-4)), 1. if prm else 0.), base, lin(q[2]))
    base = T.mix(T.m("MULTIPLY", T.ss(T.noise(tc, 46., 1.), .5, .72), .22), base, T.mix(1., base, (1.6,1.55,1.45), "MULTIPLY"))   # paper grain
    L = T.light(T.n("ShaderNodeBsdfDiffuse", {"Color":(1.,1.,1.)}))
    L = T.m("ADD", T.m("ADD", L, T.m("MULTIPLY", a2, .30)), T.m("MULTIPLY", a1, .16))
    tint = T.mix(T.ss(L,.03,.17), (.53,.47,.64), (.90,.84,.97)); tint = T.mix(T.ss(L,.44,.60), tint, (1.21,1.18,1.13)); tint = T.mix(T.ss(L,.84,.96), tint, (1.46,1.41,1.28))
    col = T.mix(1., base, T.mix(flatlit, tint, (1.12,1.12,1.12)), "MULTIPLY")
    w = T.m("ADD", T.m("ADD", T.m("MULTIPLY",xyz[0],.75), T.m("MULTIPLY",xyz[1],.6)), T.m("ADD", T.m("MULTIPLY",xyz[2],.8), T.m("MULTIPLY",n1,.10)))
    brk = T.ss(T.noise(tc, 11., 2.), .34, .47); w = T.m("ADD", w, T.m("MULTIPLY", a2, .035))
    w2 = T.m("ADD", T.m("ADD", T.m("MULTIPLY",xyz[0],-.72), T.m("MULTIPLY",xyz[1],.62)), T.m("ADD", T.m("MULTIPLY",xyz[2],.62), T.m("MULTIPLY",n2,.07)))
    def pen(q, f, lo, hi):          # one direction of scratchy pen lines, thicker where it is darker
        fr = T.m("ABSOLUTE", T.m("SUBTRACT", T.m("FRACT", T.m("MULTIPLY", q, f)), .5)); wd = T.m("MULTIPLY", T.m("SUBTRACT", hi+.10, L), .22)
        return T.m("MULTIPLY", T.m("SUBTRACT", 1., T.ss(T.m("SUBTRACT", fr, wd), .0, .09)), T.m("SUBTRACT", 1., T.ss(L, lo, hi)))
    k = T.m("MAXIMUM", T.m("MULTIPLY", pen(w, hf, .34, .56), brk), pen(w2, hf*1.12, .14, .30))
    col = T.mix(T.m("MULTIPLY", k, float(hatch)), col, (.010,.006,.012))
    fac = T.n("ShaderNodeLayerWeight", {"Blend":.5}).outputs[1]; col = T.mix(T.m("MULTIPLY", T.ss(fac,.5,.97), float(edge)), col, T.mix(1., col, (.35,.26,.36), "MULTIPLY"))
    G = T.light(T.n("ShaderNodeBsdfAnisotropic", {"Color":(1.,1.,1.),"Roughness":.32}))
    col = T.mix(T.m("MULTIPLY", T.ss(T.m("ADD",G,T.m("MULTIPLY",a2,.5)), .5, .9), float(gloss)), col, (1.,.93,.75))
    col = T.mix(float(emit), col, T.mix(1., base, (1.5,1.5,1.5), "MULTIPLY"))
    T.n("ShaderNodeOutputMaterial", {0:T.n("ShaderNodeEmission", {"Color":col, "Strength":1.}).outputs[0]}); _m[name] = m; return m

def flat(name, c, cull=False, k=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = NT(m); m.use_backface_culling = cull; m.use_backface_culling_shadow = cull
    T.n("ShaderNodeOutputMaterial", {0:T.n("ShaderNodeEmission", {"Color":lin(c),"Strength":k}).outputs[0]}); _m[name] = m; return m

# ---------------------------------------------------------------- scene
RIGHT = arr([1,1,0])/math.sqrt(2); TOWARD = arr([1,-1,0])/math.sqrt(2)
CDIR = TOWARD*math.cos(math.radians(30)) + arr([0,0,1])*.5; CUP = arr([0,0,1])*VUP - TOWARD*.5

def setup(samples=16):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = samples
    sc.eevee.use_raytracing = False; sc.render.film_transparent = True; sc.render.filter_size = 1.1
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    r = sc.render; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 15
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0,0,0,1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.data.type = "ORTHO"; sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 100
    m = np.eye(4); m[:3,0]=RIGHT; m[:3,1]=CUP; m[:3,2]=CDIR; setup.cm = m
    L = -RIGHT*.80 + TOWARD*.42 + arr([0,0,1])*1.05; L /= np.linalg.norm(L)
    li = bpy.data.lights.new("sun","SUN"); li.energy = math.pi; li.angle = .03; o = bpy.data.objects.new("sun",li); sc.collection.objects.link(o)
    o.matrix_world = Matrix(frame_z((0,0,0), L).tolist())
    flat("ink", "#1f1519", cull=True); flat("inkline", "#241820"); setup.obs = []; setup.me = None

def camera(w, h, ay, n=1):
    """n frames of w*h side by side; origin of frame i lands at pixel (w*i+w/2, ay)"""
    sc = bpy.context.scene; sc.render.resolution_x = w*n; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    m = setup.cm.copy(); m[:3,3] = CUP*(ay-h/2)/PPU + CDIR*30; sc.camera.matrix_world = Matrix(m.tolist()); sc.camera.data.ortho_scale = max(w*n,h)/PPU

def bake(parts):
    """[(Geo, 4x4)] -> one mesh with ink hulls"""
    names = list(_m); idx = {k:i for i,k in enumerate(names)}
    V=[];F=[];MI=[];TC=[];ST=[]; o=0
    for g, m in parts:
        if g is None: continue
        hv, hf = g.fin(); neg = np.linalg.det(m[:3,:3]) < 0
        for v, f, mi in ((g.v, g.f, [idx[x] for x in g.m]), (hv, hf, [idx["ink"]]*len(hf))):
            if not len(f): continue
            V.append(xf(m,v)); F.append((f[:, ::-1] if neg else f)+o); MI += mi; TC.append(g.tc); ST.append(g.st); o += len(v)
    V=np.vstack(V); F=np.vstack(F); TC=np.vstack(TC); ST=np.hstack([np.vstack(ST), np.zeros((len(V),1))])
    me = bpy.data.meshes.new("m"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0,F.size,3,dtype=np.int32)); me.polygons.foreach_set("material_index", np.array(MI,dtype=np.int32))
    for k in names: me.materials.append(_m[k])
    for nm, d in (("tc",TC),("st",ST)): me.attributes.new(nm,"FLOAT_VECTOR","POINT").data.foreach_set("vector", d.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(F),dtype=bool)); me.update(calc_edges=True); return me

def place(parts, dirs, w):
    """show the baked frame once per direction, side by side on screen"""
    for o in setup.obs: bpy.data.objects.remove(o)
    if setup.me: bpy.data.meshes.remove(setup.me)
    setup.me = bake(parts); setup.obs = []; n = len(dirs)
    for i, d in enumerate(dirs):
        ob = bpy.data.objects.new("o", setup.me); bpy.context.scene.collection.objects.link(ob); setup.obs.append(ob)
        m = np.eye(4); m[:3,:3] = rotm(0,0,-45.*d); m[:3,3] = RIGHT*((i-(n-1)/2)*w/PPU); ob.matrix_world = Matrix(m.tolist())

_dn = {}
def scratch(path):
    """hand-drawn wobble: nudge every pixel by smooth noise so no line stays perfectly clean"""
    a = readpng(path).astype(np.float64); h,w = a.shape[:2]; a[...,:3] *= a[...,3:]
    if not _dn:
        K = np.hypot(*np.meshgrid(np.fft.fftfreq(512)*512,np.fft.fftfreq(512)*512))
        for i in (0,1): r = np.random.RandomState(40+i); f = lambda k0,kw: (lambda n: n/n.std())(np.fft.ifft2(np.fft.fft2(r.normal(size=(512,512)))*np.exp(-((K-k0)/kw)**2)).real); _dn[i] = f(18,9)*.62+f(60,20)*.13
    Y,X = np.mgrid[0:h,0:w]; x = np.clip(X+_dn[0][Y%512,X%512],0,w-1.001); y = np.clip(Y+_dn[1][Y%512,X%512],0,h-1.001); xi,yi = x.astype(int),y.astype(int); fx,fy = (x-xi)[...,None],(y-yi)[...,None]
    b = (a[yi,xi]*(1-fx)+a[yi,xi+1]*fx)*(1-fy)+(a[yi+1,xi]*(1-fx)+a[yi+1,xi+1]*fx)*fy; b[...,:3] /= np.maximum(b[...,3:],1e-6); writepng(path,b)
def shoot(path):
    t = time.time(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); scratch(path); print("shot %.1f" % (time.time()-t), end=" ", flush=True)

# ---------------------------------------------------------------- images
def image(name, rgb):
    """numpy (H,W,3) sRGB, row 0 = v 0 -> Blender image"""
    g_ = (rgb@arr([.3,.55,.15]))[...,None]; rgb = g_+(rgb-g_)*.66
    h,w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h); a = np.ones((h,w,4),np.float32); a[...,:3] = np.clip(rgb,0,1); im.pixels.foreach_set(a.ravel()); im.pack(); return im
def readpng(p):
    im = bpy.data.images.load(p, check_existing=False); w,h = im.size; a = np.empty(w*h*4,dtype=np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1].copy()

def writepng(p, a):
    b = (np.clip(a,0,1)*255+.5).astype(np.uint8); h,w = b.shape[:2]
    raw = np.zeros((h, w*4+1), np.uint8); raw[:,1:] = b.reshape(h,-1)
    ch = lambda t,d: struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    with open(p+".tmp","wb") as f: f.write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+ch(b"IDAT",zlib.compress(raw.tobytes(),6))+ch(b"IEND",b""))
    os.replace(p+".tmp", p)

def over(top, bot):
    """straight-alpha composite"""
    a = top[...,3:]; b = bot[...,3:]; o = a+b*(1-a); return np.concatenate([(top[...,:3]*a + bot[...,:3]*b*(1-a))/np.maximum(o,1e-6), o],-1)

def blob(h, w, ax, ay, rx, alpha=.34):
    """soft contact shadow, rx in units"""
    Y,X = np.mgrid[0:h,0:w]; d = np.hypot((X+.5-ax)/(rx*PPU), (Y+.5-ay)/(rx*PPU*.5)); k = np.clip(1.25-d,0,1); k = k*k*(3-2*k)
    o = np.zeros((h,w,4)); o[...,:3] = (.09,.055,.07); o[...,3] = k*alpha; return o

def bg(a, col="#6b4a35"):
    o = np.ones_like(a); o[...,:3] = [int(col[i:i+2],16)/255 for i in (1,3,5)]; return over(a, o)

def manifest(kind, name, entry):
    p = os.path.join(ART,"sprites.json"); d = {"characters":{},"props":{}}
    if os.path.exists(p): d = json.load(open(p))
    d[kind][name] = entry
    for k in ("characters","props"): d[k] = {n:e for n,e in d[k].items() if os.path.exists(os.path.join(ART,e["file"]))}
    with open(p+".tmp","w") as f: json.dump(d,f,indent=1)
    os.replace(p+".tmp", p)

def args(): return sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []

def rimlight(a):
    """pale line just inside the ink along every upper edge, so dark figures stand off dark soil"""
    A = a[...,3]; h,w = A.shape
    def sh(dx,dy): b = np.zeros_like(A); b[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)] = A[max(-dy,0):h+min(-dy,0),max(-dx,0):w+min(-dx,0)]; return b
    near = np.minimum(sh(1,3),sh(0,3)); far = np.minimum(np.minimum(sh(2,7),sh(-1,7)),sh(4,5)); k = np.clip(near-far,0,1)
    k = (k+np.roll(k,1,1)+np.roll(k,-1,1)+np.roll(k,1,0)+np.roll(k,-1,0))/5*A; o = a.copy(); o[...,:3] += (arr([.93,.90,.84])-o[...,:3])*(k*.72)[...,None]; return o
def render_char(name, pose, anims, w, h, ay, blob_r, only=None, test=None):
    """anims: [(name,count,fps)]; pose(anim,i,n)->parts. Writes the sheet and manifest entry.
    only: anims to re-render (others come from cached frames). test: [(anim,i,dirs)] quick look, one row each."""
    d = os.path.join(TMP,name); os.makedirs(d, exist_ok=True); t0=time.time()
    if test:
        rows=[]
        for an,i,dirs in test:
            n = dict((a,c) for a,c,_ in anims)[an]; camera(w,h,ay,len(dirs)); place(pose(an,i,n), dirs, w); q = os.path.join(d,"t.png"); shoot(q); rows.append(rimlight(readpng(q))); writepng(os.path.join(TMP,"%s_row%d.png"%(name,len(rows)-1)), rows[-1])
        W = max(r.shape[1] for r in rows); rows = [np.pad(r,((0,0),(0,W-r.shape[1]),(0,0))) for r in rows]
        writepng(os.path.join(TMP,name+"_test.png"), bg(np.vstack(rows)))
        z = rows[0][:, :w*2]; writepng(os.path.join(TMP,name+"_zoom.png"), bg(np.repeat(np.repeat(z,2,0),2,1))); print("TEST", time.time()-t0); return
    camera(w,h,ay,8)
    for an,n,_ in anims:
        if only and an not in only: continue
        for i in range(n): place(pose(an,i,n), range(8), w); shoot(os.path.join(d,"%s%d.png"%(an,i)))
    strips = [rimlight(readpng(os.path.join(d,"%s%d.png"%(an,i)))) for an,n,_ in anims for i in range(n)]
    occ = np.zeros((h,w),bool)
    for s in strips:
        for k in range(8): occ |= s[:,k*w:(k+1)*w,3] > .01
    ys = np.where(occ.any(1))[0].tolist(); xs = np.where(occ.any(0))[0].tolist()
    if ys[0]==0 or ys[-1]==h-1 or xs[0]==0 or xs[-1]==w-1: print("WARNING clipped by render frame", xs[0],xs[-1],ys[0],ys[-1])
    hw = int(max(w/2-xs[0], xs[-1]+1-w/2, blob_r*PPU*1.25))+2; mx = 8192//len(strips)//2
    if hw > mx: print("WARNING sheet width: need half width",hw,"cut to",mx); hw = mx
    names = [q+str(i) for q,n,_ in anims for i in range(n)]
    if hw == mx:
        for nm,s in zip(names,strips):
            e = [max((abs(int(x)-w//2) for x in np.where((s[:,k*w:(k+1)*w,3]>.01).any(0))[0]), default=0) for k in range(8)]
            if max(e) > mx: print("  too wide:", nm, e)
    hw = min(hw, w//2); y0 = max(0,ys[0]-2); y1 = min(h, max(ys[-1]+3, int(ay+blob_r*PPU*.63)+2)); fw,fh = hw*2, y1-y0
    sh = np.zeros((fh*8, fw*len(strips), 4), np.float32); bl = blob(fh,fw,hw,ay-y0,blob_r)
    for c,s in enumerate(strips):
        for k in range(8):
            sh[k*fh:(k+1)*fh, c*fw:(c+1)*fw] = over(s[y0:y1, k*w+w//2-hw:k*w+w//2+hw], bl)
    writepng(os.path.join(ART,name+".png"), sh); an = {}; c = 0
    for a,n,fps in anims: an[a] = {"start":c,"count":n,"fps":fps}; c += n
    manifest("characters", name, {"file":name+".png","frame":[fw,fh],"anchor":[hw,ay-y0],"anims":an})
    H2,W2 = sh.shape[0]//2, sh.shape[1]//2; sm = sh[:H2*2,:W2*2].reshape(H2,2,W2,2,4); al = sm[...,3:]      # contact sheet at game size
    aa = al.mean((1,3)); sm = np.concatenate([(sm[...,:3]*al).mean((1,3))/np.maximum(aa,1e-6), aa],-1)
    half = min(W2, max(1, 1900//(fw//2))*(fw//2)); i = 0
    for x in range(0, W2, half):
        i += 1; writepng(os.path.join(TMP,"%s_c%d.png"%(name,i)), bg(sm[:,x:x+half]))
    print("DONE",name,"frame",fw,fh,"sheet",sh.shape[1],sh.shape[0],"contacts",i,"sec",round(time.time()-t0,1))

def render_prop(name, parts, w=320, h=360, ay=250, blob_r=0, pad=2):
    """single sprite, trimmed"""
    camera(w,h,ay); place(parts,[0],w); q = os.path.join(TMP,"p_%s.png"%name); shoot(q); a = readpng(q)
    if blob_r: a = over(a, blob(h,w,w/2,ay,blob_r,.3))
    ys = np.where((a[...,3]>.01).any(1))[0]; xs = np.where((a[...,3]>.01).any(0))[0]
    if ys[0]==0 or ys[-1]==h-1 or xs[0]==0 or xs[-1]==w-1: print("WARNING clipped",name)
    y0,y1,x0,x1 = (int(v) for v in (max(0,ys[0]-pad),min(h,ys[-1]+1+pad),max(0,xs[0]-pad),min(w,xs[-1]+1+pad))); a = a[y0:y1,x0:x1]
    writepng(os.path.join(ART,name+".png"), a); manifest("props", name, {"file":name+".png","size":[x1-x0,y1-y0],"anchor":[w//2-x0,ay-y0]}); return a

def contact(items, path, cols=6, cell=(220,240), col="#6b4a35"):
    rows=[]
    for i in range(0,len(items),cols):
        r = np.zeros((cell[1],cell[0]*cols,4),np.float32)
        for j,a in enumerate(items[i:i+cols]):
            a = a[-cell[1]:,:cell[0]]; y = cell[1]-a.shape[0]; x = j*cell[0]+(cell[0]-a.shape[1])//2; r[y:,x:x+a.shape[1]] = a
        rows.append(r)
    writepng(path, bg(np.vstack(rows), col))
