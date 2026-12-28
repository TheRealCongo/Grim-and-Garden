"""Lord Dampley as a model of the game: models/dampley.mdl.
    python dampley_model.py                 writes it
    python dampley_model.py <picture.png> [moves...]   shows what is in the file
The game draws him 1.15 times as large. The places of his parts are dampley.py's; pan, lid and cup are his, whatever lies on the floor is the game's."""
from dampley import *
import rig
from rig import Part, keys
ANIMS = [("idle", 18, 12), ("walk", 16, 12), ("reach", 14, 14), ("waits", 12, 9), ("pan", 14, 15), ("lid", 18, 10), ("fold", 13, 14), ("pull", 6, 15), ("sit", 24, 8), ("nobody", 20, 13)]
sin = lambda t: math.sin(6.2832 * t); cos = lambda t: math.cos(6.2832 * t); FRONT = M((0, 0, 0), (0, 0, 90))          # in the file everybody looks along x
A = lambda *v: arr(v)
AKIMBO, HANG = A((.30, .10, -.26), (.10, -.10, -.50)), A(*REST["L"]); FEET = A((-.16, -.22, 0, 6, 0), (.17, -.14, 0, -8, 0))
STAND = dict(sit=0, sway=0, z=0, bow=0, L=HANG, R=AKIMBO, cap=A(0, -.01, 1.07), tilt=A(0, 6, 0), F0=FEET[0], F1=FEET[1], droop=1.)
at = lambda **k: {**STAND, **k}
def grip(pan_, x, s, l):
    """a sleeve at the handle of the pan, x along it: elbow and wrist"""
    w = xf(pan_, A((x, 0, .20)))[0]; B = M((0, 0, 1.02 + l["z"])) @ M((0, 0, 0), (l["bow"], 0, 0)); sh = xf(B, A((s * .33, 0, .56)))[0]; return A((sh + w) / 2 + (s * .16, .04, -.10), w + (s * .05, 0, 0))
def pan_at(x, y, z, up): return M((x, y, z), (0, 0, -90)) @ M((0, 0, 0), (0, up, 0))
OVER, DOWN = A(0, -.62, 2.62, -14), A(0, -1.40, .05, 24)
def frame(name, i, n):
    """-> how he stands, the pan's place, whether it is open, the lid's place, the cup's, and how far he has sunk to the floor"""
    t = i / n; e = (i + 1) / n; pan_ = lid = cup_ = None; open_ = False; flat = 0.
    if name == "idle": l = at(z=.012 * sin(t), sway=.018 * sin(t + .2), tilt=A(1.5 * sin(t), 6 + 3 * sin(t + .1), 0), droop=1 + .5 * sin(t - .15), L=HANG + A((0, .02, 0), (.02, .04, .01)) * sin(t + .1), chest=A(0, 1.2 * sin(t), 0))
    elif name == "walk": s, c = sin(t), cos(t); l = at(z=.014 * abs(s), sway=.05 * s, F0=A(-.16, -.09 - .30 * s, .10 * max(0, c), 4, 0), F1=A(.16, -.09 + .30 * s, .10 * max(0, -c), -4, 0), L=A((.34, .07 * s, -.32), (.28, -.10 + .16 * s, -.56)), R=A((.34, -.07 * s, -.32), (.28, -.10 - .16 * s, -.56)), cap=A(.02 * s, -.01, 1.065), tilt=A(0, 6 + 4 * sin(t - .1), 0), droop=1 + .5 * sin(2 * t), chest=A(0, 2 * s, 3 * s))
    elif name == "reach":          # up, the sleeve closes on the rope, and down with it: the bell rings at the end
        UP = at(R=A((.24, -.10, .24), (.30, -.22, .66)), cap=A(0, -.01, 1.09), tilt=A(-9, 10, 0)); l = keys(e, (0, STAND), (.36, UP), (.60, at(R=A((.24, -.10, .25), (.30, -.22, .69)), cap=A(0, -.01, 1.10), tilt=A(-10, 10, 0), z=.02)), (.88, at(R=A((.32, -.12, -.04), (.31, -.30, .24)), cap=A(0, -.03, 1.04), tilt=A(5, 8, 0), bow=7, z=-.03)), (1, at(R=A((.31, -.12, .00), (.31, -.29, .28)), cap=A(0, -.02, 1.05), tilt=A(3, 8, 0), bow=5)))
    elif name == "waits": l = at(L=AKIMBO, R=A((.22, -.20, -.26), (.10, -.52, -.24 + .015 * sin(t))), z=.010 * sin(t), F1=A(.17, -.18, .05 * max(0, sin(2 * t)), -8, -14 * max(0, sin(2 * t))), tilt=A(0, 6 + 3 * sin(t), 0), droop=1 + .4 * sin(t - .2))          # one foot taps
    elif name in ("pan", "lid"):
        if name == "pan": q = keys(e, (0, dict(at(bow=6), p=A(.10, -.80, 1.00, -20))), (.45, dict(at(cap=A(0, -.03, 1.00), tilt=A(-8, 4, 0), bow=-4), p=OVER)), (.80, dict(at(cap=A(0, -.02, 1.00), tilt=A(-10, 2, 0), bow=-8, z=.05), p=OVER + (0, .12, .06, -8))), (.93, dict(at(bow=26, cap=A(0, -.05, 1.07), tilt=A(12, 4, 0)), p=DOWN + (0, 0, .30, -8))), (1, dict(at(bow=32, cap=A(0, -.05, 1.04), tilt=A(16, 4, 0)), p=DOWN))); open_ = e > .95
        else: q = dict(at(bow=33 + 3 * sin(2 * t), cap=A(.03 * sin(t), -.06, 1.06), tilt=A(18, 10 * sin(t), 0), droop=1 + .5 * sin(t - .2), chest=A(0, 4 * sin(t), 9 * sin(t))), p=DOWN); open_ = True
        pan_ = pan_at(*q.pop("p")); l = q; l["R"] = A((0, 0, 0), (0, 0, 0)); l["free_R"] = grip(pan_, -.88, 1, l); l["free_L"] = grip(pan_, -1.14, -1, l)
        if open_: k = min(1, e * 1) if name == "pan" else 1.; lid = M((.95, -.60, .02), (6, 0, 0)) if name == "lid" else M((.62, -.95, .50), (50, 20, 0))
        if name == "lid": w = A(-.56 + .16 * sin(2 * t), -.92 + .16 * cos(t), .34 + .05 * sin(2 * t)); g = grip(pan_, -1.14, -1, l); l["free_L"] = A(g[0] + (-.16, -.06, -.06), w)          # and the other sleeve feels about for it
    elif name in ("fold", "pull"):
        BENT = at(bow=60, z=-.16, L=0 * HANG, R=0 * HANG, cap=A(0, -.06, 1.05), tilt=A(20, 0, 0), F0=A(-.17, -.02, 0, 4, 0), F1=A(.17, .06, 0, -4, 0), w=A(.34, -.80, .17), o=.0)
        if name == "fold": tug = (-1) ** i * (.6 < e); q = keys(e, (0, dict(STAND, w=A(.34, -.40, .80), o=.0)), (.55, BENT), (1, dict(BENT, bow=57, z=-.13, w=A(.34, -.76, .22)))); q["w"] = q["w"] + (0, .012 * tug, .015 * tug); q["tilt"] = q["tilt"] + (0, 3 * tug, 0)
        else: q = keys(e, (0, BENT), (.45, dict(BENT, bow=-16, z=.02, w=A(.22, -.52, 1.16), cap=A(0, .02, 1.10), tilt=A(-16, 4, 0), F0=A(-.17, -.30, .06, 4, 16), F1=A(.17, .16, 0, -4, 0))), (1, dict(BENT, bow=-8, z=0, w=A(.24, -.48, 1.05), cap=A(0, 0, 1.08), tilt=A(-8, 6, 0), F0=A(-.17, -.24, 0, 4, 0), F1=A(.17, .06, 0, -4, 0))))
        w = q.pop("w"); q.pop("o"); l = q; B = M((0, 0, 1.02 + l["z"])) @ M((0, 0, 0), (l["bow"], 0, 0))
        for s, k in ((-1, "L"), (1, "R")): sh = xf(B, A((s * .33, 0, .56)))[0]; v = w * (s, 1, 1); l["free_" + k] = A((sh + v) / 2 + (s * .13, .05, 0), v)
    elif name == "sit":
        sip = float(keys(t, (0, {}), (.30, {}), (.48, dict(x=1)), (.66, dict(x=1)), (.84, {}), (1, {}))["x"]); R_ = (1 - sip) * A((.20, -.18, -.24), (.02, -.44, -.20)) + sip * A((.30, -.24, -.10), (-.18, -.36, .24)); swing = .06 * sin(2 * t)
        l = at(sit=1., R=R_, L=A((.32, -.02, -.30), (.16, -.32, -.42)), F0=A(-.16, -.72 - swing, .03 + abs(swing) * .3, 6, -swing * 120), F1=A(.16, -.74 + swing, .03 + abs(swing) * .3, -6, swing * 120), tilt=A(-9 * sip, 6, 0), cap=A(0, -.01 + .03 * sip, 1.07), droop=1 + .4 * sin(t)); w = A(.33, -.08, 1.48) + R_[1]; cup_ = M(tuple(w + (-.03, -.05, .02)), (-34 * max(0, sip - .5) * 2, 0, 0))
    elif name == "nobody":
        LOOKS = at(bow=6, L=A((.20, -.16, -.16), (-.12, -.31, .10)), R=A((.20, -.16, -.16), (-.12, -.31, .10)), cap=A(0, -.22, 1.12), tilt=A(58, 0, 0), droop=1.2); l = keys(e, (0, STAND), (.18, LOOKS), (.40, dict(LOOKS, tilt=A(64, 0, 0), cap=A(0, -.24, 1.10))), (.58, at(L=HANG, R=HANG, tilt=A(10, 12, 0), cap=A(0, 0, 1.0))), (.74, at(L=HANG, R=HANG)), (1, STAND)); flat = float(keys(e, (0, {}), (.40, {}), (.56, dict(x=1)), (.72, dict(x=.97)), (.93, dict(x=-.05)), (1, {}))["x"])
    return l, pan_, open_, lid, cup_, flat
def heap(v, s):
    """the gown without him in it: it goes down where it stands, cap last and on top"""
    if abs(s) < 1e-3: return v
    h = v[:, 2] / 1.9; x, y, z = v.T; k = .5 + .5 * np.sin(6 * x + 4 * h * 6) * np.cos(7 * y - 3 * h * 5); low = .035 + .21 * h + .05 * k * np.clip(h * 3, 0, 1); wide = 1 + s * (.28 * (1 - h) + .10); return np.stack([x * wide + s * .07 * np.sin(5 * h + 1), y * wide + s * .06 * np.sin(4 * h), (1 - s) * z + s * low], 1)
def turned(a, b, a1, b1):
    """what lies along a-b goes to a1-b1: turned the shortest way and as long as it has to be"""
    d, d1 = b - a, b1 - a1; L, L1 = np.linalg.norm(d), max(np.linalg.norm(d1), .05); d, d1 = d / L, d1 / L1; v = np.cross(d, d1); c = d @ d1; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / max(1 + c, 1e-3); m = np.eye(4); m[:3, :3] = R @ (np.eye(3) + (L1 / L - 1) * np.outer(d, d)); m[:3, 3] = a1 - m[:3, :3] @ a; return m
def joints(l, n):
    """shoulder, elbow, wrist"""
    s = -1 if n == "L" else 1; q = {**REST, **l}; B = M((0, -.08 * q["sit"], 1.02 - .10 * q["sit"] + q["z"])) @ M((0, 0, 0), (q["bow"], *q["chest"][:2])); sh = arr((s * .33, 0, .56))
    if l.get("free_" + n) is not None: return np.vstack([xf(B, arr([sh])), l["free_" + n]])
    return xf(B, arr([sh, sh + side(s, *q[n][0]), sh + side(s, *q[n][1])]))
def cuff(name, i, n):
    """where the right sleeve ends in a frame, and which way it opens"""
    l = frame(name, i, n)[0]; _, e, w = joints(dict(l), "R"); d = (w - e) / np.linalg.norm(w - e); return FRONT[:3, :3] @ (w + d * .05), FRONT[:3, :3] @ d
def build():
    plan = [(a, i, n) for a, n, _ in ANIMS for i in range(n)]; soft = {}; stiff = dict(pan=[], coals=[], lid=[], shut=[], cup=[]); first = None; arms = dict(L=[[], []], R=[[], []]); own = {n: joints(at(L=A(*REST["L"]), R=A(*REST["R"])), n) for n in "LR"}
    for a, i, n in plan:
        l, pan_, open_, lid, cup_, flat = frame(a, i, n); l = dict(l); l["feet"] = (tuple(l.pop("F0")), tuple(l.pop("F1"))); l.setdefault("chest", A(0, 0, 0)); g = lord_parts(**l); first = first or g
        for n_ in "LR":
            q = joints(l, n_); p = heap(q, flat); flatter = lambda c: M(tuple(c)) @ np.diag([1, 1, 1 - .6 * max(flat, 0), 1.]) @ M(tuple(-c))
            for j in (0, 1): arms[n_][j].append(FRONT @ flatter(p[j]) @ turned(own[n_][j], own[n_][j + 1], p[j], p[j + 1]) @ np.linalg.inv(FRONT))
        for k, x in g.items(): v = x.v if k.startswith(("slipper", "sleeve")) else heap(x.v, flat); soft.setdefault(k, []).append(xf(FRONT, v))
        for k, m in (("pan", pan_), ("coals", pan_ if open_ else None), ("shut", None if open_ or pan_ is None else pan_ @ M((0, 0, .09))), ("lid", lid), ("cup", cup_)): stiff[k].append(None if m is None else FRONT @ m)
    parts = []
    for n_ in "LR":
        o, e, w = own[n_]; g = sleeve(o, e, w); d = (e - o) / np.linalg.norm(e - o) + (w - e) / np.linalg.norm(w - e); u = (g.v - e) @ (d / np.linalg.norm(d)); parts.append(Part("sleeve" + n_, g.x(m=FRONT), bones=(arms[n_], 1 - ss(u, -.13, .13))))
    for k, x in first.items():
        if k.startswith("sleeve"): continue
        parts.append(Part(k, x.x(m=FRONT), soft=soft[k], tol=.010, most=1 if k.startswith("slipper") else 16))
    shape = lathe([(.262, 0), (.265, .02), (.20, .055), (0, .07)], "copper", 34, .008, 2, 1); one = Part("lid", shape, at=stiff["lid"])
    parts += [Part("pan", gsum(warming_pan(1)[:2]), at=stiff["pan"]), Part("coals", warming_pan(1)[2], at=stiff["coals"]), one, Part("shut", shape, at=stiff["shut"], like=one), Part("cup", cup(1.25), at=stiff["cup"])]; rig.write("dampley", parts, ANIMS, .36, fine=170, hands={a: [cuff(a, i, n) for i in range(n)] for a, n, _ in ANIMS if a == "reach"})
if __name__ == "__main__":
    if len(sys.argv) > 1:
        cells = []
        for a, n, _ in ANIMS:
            if sys.argv[2:] and a not in sys.argv[2:]: continue
            cells += [(a, int(k), 20) for k in np.unique(np.linspace(0, n - 1, 6).round())]
        rig.look("dampley", cells, BIG, sys.argv[1], up=150, h=480)
    else: build()
