"""The descent: the split in the arena floor and the path along which the undertaker is dragged into it. Shared by crack, hands and undertaker.
Everything here faces the viewer: +X towards the viewer, +Y right on screen, z up. The middle of the crack lies FAR tiles behind his feet."""
from gg import *
FAR = 1.30; RIM = .44; RIMX = RIM-FAR          # RIMX: front edge of the crack seen from his feet
_z = np.random.RandomState(12)
YS = np.linspace(-1.5,1.5,25); ZB = _z.uniform(-.07,.07,25); ZF = _z.uniform(-.06,.06,25); ZB += np.interp(YS,np.linspace(-1.5,1.5,11),[0,.16,-.12,.14,-.10,.05,-.13,.12,-.14,.12,0]); ZF += np.interp(YS,np.linspace(-1.5,1.5,11),[0,-.14,.12,-.10,.06,.0,.04,-.10,.13,-.13,0]); ZF[10:15] *= .3
def edges(o=1.):
    """back and front edge of the split at openness o (0 shut .. 1 open)"""
    L = 1.5*ease(o*1.5); w = np.clip(1-np.abs(YS/max(L,1e-3))**2.2,0,1)*max(0.,min(1.,o))**1.1; return -.66*w+ZB*np.minimum(w*3,1), RIM*w+ZF*np.minimum(w*3,1)
def ground(dx=0.):
    """invisible floor with the open split in it: whatever is under the floor shows only through the split"""
    b,f = edges(1.); f = np.maximum(f,b+.002); V=[];F=[]
    for k,y in enumerate(YS): V += [(-7,y,0),(b[k],y,0),(f[k],y,0),(7,y,0)]
    for k in range(len(YS)-1): a=4*k; F += [(a,a+1,a+5),(a,a+5,a+4),(a+2,a+3,a+7),(a+2,a+7,a+6)]
    n=len(V)
    for y0,y1 in ((-7,-1.5),(1.5,7)): n=len(V); V += [(-7,y0,0),(7,y0,0),(7,y1,0),(-7,y1,0)]; F += [(n,n+1,n+2),(n,n+2,n+3)]
    return Geo(arr(V)+arr((dx,0,-.035)),F,"holdout",ink=0)
def holdout():
    m = flat("holdout","#000000"); T = m.node_tree; T.nodes.clear(); o = T.nodes.new("ShaderNodeOutputMaterial"); h = T.nodes.new("ShaderNodeHoldout"); T.links.new(h.outputs[0],o.inputs[0]); return m
def path(g):
    """frame g of 'grabbed' (15 a second) -> (x of his feet, lean forward in degrees, how far along his body the edge is)"""
    x = track([(0,0.),(5,0.),(6.4,-.10),(8.8,-.30),(10,-.32),(11,-.52),(12,-.55),(13,-.78),(14,-.81),(15,-1.05),(16,-1.12)],min(g,16.)); a = track([(0,0.),(3,-3.),(5,-5.),(6.4,16.),(7.6,52.),(9,89.),(16,88.),(17.4,46.),(18.6,8.),(20,3.),(24,3.)],min(g,24.))
    p = track([(15.,.22),(16,.38),(17.4,.66),(18.6,.90),(19.6,.96),(20.4,1.22),(21.2,1.85),(24,3.)],min(max(g,15.),24.)); return x,a,p
def root(g):
    x,a,p = path(g); r = math.radians(a); bx = arr((math.cos(r),0,-math.sin(r))); bz = arr((math.sin(r),0,math.cos(r))); hop = track([(0,0.),(5,0.),(6.4,.10),(8,.06),(9,0.),(9.6,.045),(10.4,0.),(24,0.)],min(g,24.))
    lie = arr((x,0,.15*max(0.,math.sin(r))+hop)); rim = arr((RIMX,0,0))-bx*.17-bz*p; k = ease((g-15)/1.6); P = lerp(lie,rim,k); return M(tuple(P),(0,a,0))
def ankle(g):
    """his left ankle, seen from the middle of the split"""
    p = xf(root(max(g,0.)),[(0.,.085,.10)])[0]
    if g>4: q = ease((g-4)/2.4)*(1-ease((g-6.4)/2.5)); p = p+root(g)[:3,:3]@arr((-.20*q,0,.10*q))
    return p+arr((FAR,0,0))
