"""Alderman Suet as a model of the game: models/suet.mdl with his collar, models/suet_thin.mdl without it and thinner.
    python suet_model.py                 writes both
    python suet_model.py <picture.png> [thin] [moves...]   shows what is in the files
He is as large as the grub in there: the game draws him 2.05 times as large. All his bends are suet.py's, frame by frame; rig.py finds the bones for them."""
from suet import *
import rig
from rig import Part, keys
GROUPS = dict(collar=(3,), head=(8,), jaws=JAWS, leg0=(1, 18), leg1=(2, 15), leg2=(13, 16), leg3=(14, 17), leg4=(19, 20), leg5=(21, 22), **{"back%d" % j: (j,) for j in BACK})
ANIMS = [("idle", 18, 12), ("walk", 12, 12), ("help", 8, 13), ("throw", 6, 15), ("lean", 11, 14), ("hang", 16, 11), ("stamp", 14, 14), ("chain", 13, 14), ("pull", 5, 15), ("fall", 7, 15), ("fallen", 18, 12), ("diet", 20, 14)]
sin = lambda t: math.sin(6.2832 * t)
HANG = dict(up=16, start=-.55, over=.35, nod=54, lift=.10); NORMAL = dict(start=-.40, over=.42); UP = dict(up=66, nod=52, **NORMAL)
def lasso(turn, out=1.):
    """the chain over his head, from his mouth outwards, the medal last"""
    a = np.linspace(.4, 5.4, 27); r = .51 * out * a / 5.4; return np.stack([.17 + r * np.cos(a + turn), r * np.sin(a + turn), 1.19 - .10 * (1 - a / 5.4) ** 2], 1)
def on_floor():
    q = np.linspace(-2.2, 2., 27); return np.stack([1.30 / BIG + (.42 * np.cos(q) - .18 * np.sin(2 * q)) / BIG, .62 * np.sin(q) / BIG, np.full(27, .024)], 1)
def frame(name, i, n, thin):
    """-> how he bends, where the hat is (or how far from its place), where the beads are (None: where they belong), which frame of the grub's idle"""
    t = i / n; e = (i + 1) / n; k = 5; on = 1.; hat = (0, 0, 0, 0); beads = None; l = dict(NORMAL)          # t for what goes round, e for what ends
    if name == "idle": k = i; l |= dict(tip=1.2 * sin(t)); hat = (0, 0, .008 * (1 + sin(t + .3)), 2.5 * sin(t + .25))
    elif name == "walk": l |= dict(step=t, tip=5 * sin(t), yaw=5 * sin(t + .25), lift=.05 * abs(sin(t))); hat = (0, -.012 * sin(t - .1), .02 * abs(sin(t - .08)), 4 * sin(t - .1))
    elif name == "help": q = keys(e, (0, {}), (.85, dict(cheeks=.46, up=13, nod=3, hat=.105)), (1, dict(cheeks=.52, up=15, nod=2, hat=.12))); hat = (0, 0, q.pop("hat"), 4 * sin(2 * t)); l |= q
    elif name == "throw": q = keys(t, (0, dict(cheeks=.30, up=17, hat=.13)), (.2, dict(cheeks=-.14, up=24, nod=-4, hat=.06)), (.5, dict(cheeks=-.08, up=6, nod=12, hat=.0)), (1, {})); hat = (0, 0, q.pop("hat"), 0); l |= q
    elif name == "lean": q = keys(e, (0, NORMAL), (.55, UP), (.72, dict(UP, up=70, nod=50)), (.90, dict(start=-.45, over=.40, up=36, nod=40, lift=.04)), (1, HANG)); l = q; hat = (0, 0, .05 if e > .8 else 0, 10 * max(0, e - .7))
    elif name == "hang": l = dict(HANG, nod=54 + 3 * sin(t), tip=2.5 * sin(t), yaw=3 * sin(t + .25)); hat = (.03 / BIG, 0, .006 * (1 + sin(t)), 8 + 3 * sin(t - .2))
    elif name == "stamp": q = keys(e, (0, {}), (.28, dict(lift=.36, hat=.03)), (.80, dict(lift=.40, hat=.05, up=5)), (.93, dict(lift=-.02, hat=.10)), (1, {})); up = q.pop("hat"); shake = float(.25 < e < .85); l |= q; l |= dict(tip=2.6 * shake * (-1) ** i, yaw=2 * shake * (-1) ** (i // 2)); hat = (0, 0, up + .012 * shake * (i % 2), 4 * shake * (-1) ** i)
    elif name == "chain":
        l |= {k_: v for k_, v in keys(e, (0, {}), (.25, dict(up=44, nod=34)), (.75, dict(up=48, nod=30)), (1, dict(up=52, nod=26))).items()}; go = float(keys(e, (0, {}), (.22, dict(x=1)), (1, dict(x=1)))["x"]); turn = 6.2832 * 2.4 * min(e, .68) ** 1.25 / .68 ** 1.25
        beads = lasso(turn); back_ = np.stack([np.linspace(.30, -.72, 27), np.zeros(27), 1.26 - .10 * np.linspace(0, 1, 27) ** 2], 1); aim = float(keys(e, (0, {}), (.68, {}), (.80, dict(x=1)), (1, dict(x=1)))["x"]); beads = go * ((1 - aim) * beads + aim * back_) + (1 - go) * body.bend(chain_on(not thin), l) + [[.38 * math.sin(math.pi * go), 0, 0]]; on = go
    elif name == "pull": q = keys(e, (0, dict(up=30, nod=20)), (.2, dict(up=4, nod=16)), (1, dict(up=12, nod=-2))); l |= q; far = float(keys(e, (0, dict(x=.7)), (.2, dict(x=1)), (.45, dict(x=1)), (1, dict(x=.12)))["x"]); own = body.bend(chain_on(not thin), l); u = np.linspace(0, 1, 27)[:, None]; line = arr([.62, 0, .24]) * (1 - u) + arr([.62 + .98 * far, 0, .10]) * u; m = max(0, (e - .7) / .3); beads = (1 - m) * line + m * own; on = 1 - m
    elif name in ("fall", "fallen"):
        if name == "fall": q = keys(e, (0, dict(NORMAL, up=8)), (.30, dict(NORMAL, up=20, hop=.55, roll=60)), (.62, dict(NORMAL, roll=172, nod=-10, kick=1)), (.8, dict(NORMAL, roll=176, nod=-14, kick=1.25, hop=.08)), (1, dict(NORMAL, roll=172, nod=-10, kick=1))); q["kick"] = max(0, q["kick"]); l = q; z = float(keys(e, (0, dict(z=.75)), (.45, dict(z=1.22)), (.62, dict(z=1.24)), (.93, dict(z=.84)), (1, dict(z=.85)))["z"]); s = min(1, e / .7); beads = (1 - s) * body.bend(chain_on(not thin), dict(NORMAL)) + s * on_floor() + [[.25 * math.sin(math.pi * s), 0, .5 * math.sin(math.pi * s)]]; on = s
        else: l |= dict(roll=172 + 5 * sin(t), nod=-10 + 5 * sin(t + .2), kick=1., paddle=t, yaw=4 * sin(t + .25)); z = .845 + .012 * sin(2 * t); beads = on_floor()
        tilt = 0 if name == "fall" else 5 * sin(t - .1); g = arr([.02 / BIG, .03 * sin(t) if name == "fallen" else 0, z]); hat = M(tuple(g), (12 + tilt, -10, 0), .4976)
        if name == "fall" and e < .5: hat = M((.28 * (1 - e / .5) + .01, 0, z), (12 * e / .5, -14 + 4 * e, 0), .4976)
    elif name == "diet":
        q = keys(e, (0, {}), (.36, dict(cheeks=.55, up=24, nod=4, swell=.15, hat=.05)), (.43, dict(cheeks=.62, up=26, nod=3, swell=.19, hat=.07)), (.50, dict(cheeks=.05, up=16, nod=8, hat=.34)), (.66, dict(up=-2, nod=14, thin=1, hat=.22)), (.80, dict(up=4, nod=2, thin=1, hat=.0)), (1, dict(thin=1))); hat = (0, 0, max(0, q.pop("hat")), 20 * sin(max(0, e - .45)) if e < .8 else 0); l |= q; l["tip"] = 3 * (-1) ** i if .25 < e < .45 else 0; l["burst"] = e >= .45
    if thin: l["thin"] = 1.
    low = 1. if thin else float(keys(e, (0, {}), (.62, {}), (.82, dict(x=1)), (1, dict(x=1)))["x"]) if name == "diet" else 0.          # without the collar the hat sits on his head, and that is lower and further in front
    if isinstance(hat, np.ndarray): hat[2, 3] -= .06 * low
    else: hat = (hat[0] + .08 * low, hat[1], hat[2] - .115 * low, hat[3])
    l["collar"] = not (thin or l.pop("burst", False)); l["loose"] = on; return l, hat, beads, k          # loose: the medal hangs in the middle of the chain at 0 and at its end at 1
def flying(e):
    """buttons and rags of the collar -> [4x4] for every one, or None as long as it holds. e: time in the diet"""
    if e < .45: return [None] * 10
    s = (e - .45) * 1.4; out = []
    for j in range(10):
        a = (j * 2.4 + .5); far = (.62, .85, .48)[j % 3]; v = 1.15 + .35 * math.sin(j * 1.9); button = j < 6; g = 3.2 if button else 1.6; z = .36 + .18 * math.sin(j * 2.2) + v * s * (1 if button else .7) - g * s * s; down = z < .03; p = (.20 + far * math.cos(a) * min(s * 1.9, .9), far * math.sin(a) * min(s * 1.9, .9) + .22 * math.sin(a), max(z, .02))
        out.append(M(p, (0, 0, a * 57) if down else (s * 700 + j * 50, s * 420, a * 57), 1 / BIG * (1.15 if button else 1.)))
    return out
def build(thin):
    name = "suet_thin" if thin else "suet"; anims = [a for a in ANIMS if not (thin and a[0] == "diet")]; plan = [(a, i, n) for a, n, _ in anims for i in range(n)]; P, N, hats, beads, medals, loose_ = [], [], [], [], [], []; mean = body.rest[body.bone == HEAD].mean(0)
    line = chain_on(not thin); drop = body.bone == HEAD
    for a, i, n in plan:
        l, hat, b, k = frame(a, i, n, thin); keep = l["collar"]; body.look_ = dict(l, collar=True); p, nn, _ = body.posed("idle", k); P.append((zup(p).astype(np.float64), keep)); N.append(zup(nn).astype(np.float64))
        body.look_ = {}; sway = zup(Mdl.posed(body, "idle", k)[0])[drop].mean(0) - mean if a == "idle" else np.zeros(3)          # he breathes, and what he wears goes along
        H = hat if isinstance(hat, np.ndarray) else hat_at(l, tuple(arr(hat) + (*sway, 0))); hats.append(H)
        if b is None: c = line if keep or thin or a != "diet" else chain_on(False); b = body.bend(c + sway, l)
        beads.append(b); d = b[14] - b[12]; free = a in ("chain", "pull", "fall", "fallen")
        o = l["loose"]; at_end = (1 - o) * (b[13] + arr([.03, 0, -.07])) + o * b[-1]
        if a in ("fall", "fallen"): medals.append(M(tuple(at_end + arr([0, -.03, .01]) * o), (0, 90 * o, 0)))
        elif free: medals.append(M(tuple(at_end), (0, 0 if a == "chain" else 40 * o, 0)))
        else: q = body.bend(np.stack([line[13] + arr([.03, 0, -.07]) + sway, line[13] + arr([.03, 0, -.05]) + sway]), l); z = q[1] - q[0]; medals.append(frame_z(q[0], z / np.linalg.norm(z), (1, 0, 0)))
        loose_.append(flying((i + 1) / n) if a == "diet" else [None] * 10)
    body.look_ = {}; rest = body.posed("idle", 5); p0, n0 = zup(rest[0]).astype(np.float64), zup(rest[1]).astype(np.float64); parts = []; done = 0
    for g, b in GROUPS.items():
        if thin and g == "collar": continue
        on = np.isin(body.bone, b); f = body.faces[on[body.faces].all(1)]; f = f[(np.abs(p0[f]).max((1, 2)) > 1e-5)]; assert not (on[body.faces].any(1) & ~on[body.faces].all(1)).any(), g; used = np.unique(f); new = np.full(len(on), -1); new[used] = np.arange(len(used))
        ink = np.zeros(len(used)); lined = np.unique(body.ink); lined = new[lined]; ink[lined[lined >= 0]] = 1; ink *= body.n[used, 3] * .06
        geo = dict(v=p0[used], n=n0[used], f=new[f][:, ::-1], uv=body.uv[used], pen=body.pen[used], look=body.look[used], ink=ink); done += len(used)
        parts.append(Part(g, geo, soft=[None if g == "collar" and not keep else (p[used], n_[used]) for (p, keep), n_ in zip(P, N)], tol=.007 if g in ("collar", "head") else .009, most=12))
    parts.append(Part("hat", top_hat(), at=hats, ink=.7)); one = ball((.026,) * 3, "goldm", 9, 6, 0, ink=.45); first = Part("bead", one, at=[M(tuple(b[0])) for b in beads]); parts.append(first)
    for j in range(1, 27): parts.append(Part("bead", one, at=[M(tuple(b[j])) for b in beads], ink=1., like=first))
    parts.append(Part("medal", medal(), at=medals, ink=.5))
    if not thin:
        button = lathe([(0, .02), (.07, .02), (.10, .05), (.13, .04), (.13, 0), (0, 0)], "bone", 18, .01, 1, 1); b0 = Part("button", button, at=[q[0] for q in loose_], ink=.7); parts.append(b0); parts += [Part("button", button, at=[q[j] for q in loose_], ink=.7, like=b0) for j in range(1, 6)]
        parts += [Part("rag", sheet(lambda a, c, k=k: ((a - .5) * .50, (c - .5) * .34, .05 * np.sin(a * 6 + k) * c), "collar", 10, 6, .02, .9, back="collarb"), at=[q[6 + k] for q in loose_], ink=.7) for k in range(4)]
    paint = np.asarray(Image.open(body.paint).convert("RGBA"), np.float32) / 255; rig.write(name, parts, anims, .5, paint=paint, fine=230)
if __name__ == "__main__":
    if len(sys.argv) > 1:
        thin = "thin" in sys.argv; want = [a for a in sys.argv[2:] if a != "thin"]; cells = []
        for a, n, _ in ANIMS:
            if (want and a not in want) or (thin and a == "diet"): continue
            cells += [(a, int(round(k)), (20, 45, 315)[j % 3] if not want else 20) for j, k in enumerate(np.linspace(0, n - 1, 6 if not want else 12))]
        rig.look("suet_thin" if thin else "suet", cells, BIG, sys.argv[1], up=100, n=6)
    else: build(False); build(True)
