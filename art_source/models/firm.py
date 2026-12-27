"""Count Compost with a firm body. His script models him anew for every frame, because he flows. Here he stands still and flows only on the
surface: a chain of bones up his middle does what D() and rad() in count.py do to him (squash, lean, a lump going down, a full belly), and
body.gdshader lets the bands creep over him with the formula of swirl(), as far for every frame as he turned them himself: flows."""
import numpy as np
RINGS = np.linspace(0, 2.4, 13)          # how high the bones of the chain sit

class Parts(list):
    def __add__(self, more): return Parts(list(self)+list(more))
class Held(np.ndarray): pass          # a matrix that brings the matrices of a whole chain along: .bones
class Whole:
    """everything that count.py joins to one shape and bends: kept apart until settle()"""
    def __init__(self, parts): self.parts, self.bend = parts, None
    def d(self, bend): self.bend = bend; return self

def weights(z):
    at = np.clip(np.interp(z, RINGS, np.arange(len(RINGS))), 0, len(RINGS)-1-1e-6); low = at.astype(int); return np.stack([low, low+1], 1), np.stack([1-(at-low), at-low], 1)

def hemmed(g, v, n):
    """the cape flares, so its normals point up at the hem and the ink there hides behind the cloth: at the edges they turn outwards, away from the cloth"""
    if "capeo" not in g.m or v[:, 2].min() > .4: return n
    n = n.copy(); u, w = g.st[:, 0], g.st[:, 1]; a = np.arctan2(v[:, 1], v[:, 0]); aside = np.stack([np.sin(a), -np.cos(a), 0*a], 1)
    n[u > .999] += (0, 0, -1.1); n[w < .001] += .9*aside[w < .001]; n[w > .999] -= .9*aside[w > .999]; return n/np.linalg.norm(n, axis=1)[:, None]

def firm(ns):
    """changes the functions of count.py, whose names are in ns, and returns what makes parts for the exporter out of a frame of his"""
    gsum, body, dress, face, R0 = ns["gsum"], ns["body"], ns["dress"], ns["face"], ns["R0_"]; now = {}; kept = {}
    still = lambda p: {**p, "ph": 0., "gulp": -2., "puff": 0.}
    waves = {k: ns[k] for k in ("swirl", "rad")}; flat = dict(swirl=lambda a, z, ph: 0*np.asarray(a, float), rad=lambda a, z, ph, p=None: R0(z)*np.ones(np.shape(a))); ns.update(flat)
    ns["gsum"] = lambda g: Whole(g) if isinstance(g, Parts) else gsum(g)
    def near(g):          # a clod at his foot: he does not swell as far as he used to, and none may lie there by itself
        v = g.v[:, :2]; at = v.mean(0)/np.hypot(*v.mean(0)); gap = float((v @ at).min()-(R0(.03)*.93-.04)); return g if gap <= 0 else g.x((-gap*at[0], -gap*at[1], 0))
    def body_(p):
        now["p"] = p
        if "body" not in kept:
            g = body(still(p)); g[0].m = ["oozy" if m == "mush" else m for m in g[0].m]; g[0].skin = True; kept["body"] = [g[0]]+g[-60:-34]+[near(x) for x in g[-34:]]          # without the drawn folds: they creep, too
        return Parts()
    ns["body"] = body_
    hangs = lambda g: bool({"capeo", "capei", "embr", "char_"} & set(g.m))
    def dress_(p):          # shirt, tie and chain sit still on him; the cape waves, and the collar burns
        if "dress" not in kept: kept["dress"] = [x for x in dress(still(p)) if x is not None and not hangs(x)]
        ns.update(waves)          # it has its folds from the bands under it
        try: return [x for x in dress(still(p)) if x is not None and hangs(x)]
        finally: ns.update(flat)
    ns["dress"] = dress_
    ns["face"] = lambda p: face({**still(p), "ph": p["ph"]})
    def settle(out):
        parts = []
        for g, m in out:
            if not isinstance(g, Whole): parts.append((g, m)); continue
            p, D = now["p"], g.bend
            def bent(v):          # first the lump and the belly, as rad() had them, then the rest
                v = np.array(v, float); a = np.arctan2(v[:, 1], v[:, 0]); k = np.ones(len(v))
                if p["gulp"] > -1: k += .17*np.exp(-((v[:, 2]-p["gulp"])/.17)**2)
                if p["puff"]: k += p["puff"]*np.exp(-((v[:, 2]-1.42)/.34)**2)*(.55+.45*np.cos(a))
                v[:, :2] *= k[:, None]; return D(v)
            bones = []
            for z in RINGS:
                r, e = .6, .08; q = bent([(r, 0, z), (-r, 0, z), (0, r, z), (0, -r, z), (0, 0, z+e), (0, 0, z-e)]); B = np.eye(4); B[:3, 0] = (q[0]-q[1])/(2*r); B[:3, 1] = (q[2]-q[3])/(2*r); B[:3, 2] = (q[4]-q[5])/(2*e); B[:3, 3] = q[:4].mean(0)-B[:3, 2]*z; bones.append(B)
            if "whole" not in kept:
                skin = kept["body"][0]; rest = gsum(kept["body"][1:]+kept["dress"]); kept["whole"] = [skin, rest]
            for x in kept["whole"]: h = np.eye(4).view(Held); h.bones = np.array(bones); parts.append((x, h))
            parts += [(x.d(bent), np.eye(4)) for x in g.parts if x is not None]
        return parts
    settle.flow = lambda: float(now["p"]["ph"]); return settle
