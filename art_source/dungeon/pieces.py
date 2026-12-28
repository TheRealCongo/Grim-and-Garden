"""Standing and flat pieces of the mole cave: single pictures, twice the size on the screen, light from the upper left.
    python pieces.py [name ...]     writes art/dungeon/<name>.png and its line in pieces.json
"anchor" is the pixel that stands on the middle of the tile. No Godot, no Blender."""
import kit
kit.W, kit.H, kit.SC, kit.SS = 520, 620, 2, 3
from kit import *
from shapes import *
import earth, shapes
U = WIDE * 2                                        # picture pixels of one tile's side, across
def paint_of(n): return np.asarray(Image.open(os.path.join(OUT, n + ".png")).convert("RGB"), np.float32) / 255
def canvas(w, h):
    """how much room the next piece has"""
    global XX, YY
    kit.W, kit.H = w, h; XX, YY = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
def shot(parts, up=150, who=()):
    """draws [(shape, place, turn)], and who = [(name, place, facing, pose, frame, size, z)], and gives colour and cover, small, with the middle of the tile at (W/2, H/2 + up)"""
    s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + up * kit.SS); w, h = kit.W * kit.SS, kit.H * kit.SS
    for n, at, face, pose, k, size, z in who: s.figure(n, at, face, pose, k, size=size, z=z, shadow=False)
    for g, at, turn in parts: s.geo(g, at, turn, shadow=0)
    b = -((np.arange(h) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .055)[:, None], w, 1).astype(np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.zeros((h, w, 3), np.float32); s.gx = s.gy = s.land_z
    on = ((s.r.t.reshape(h, w) >= 0) & (s.r.z.reshape(h, w) > s.land_z)).astype(np.float32); s.paint(cast_on_floor=0); a = cv2.resize(on, (kit.W, kit.H), interpolation=cv2.INTER_AREA); c = cv2.resize(np.clip(s.col, 0, 1) * on[..., None], (kit.W, kit.H), interpolation=cv2.INTER_AREA); return np.dstack([c, a])
_iso = (kit.R_, kit.U_, kit.C_, kit.KEYW)
def plane(parts, on, w, h, who=()):
    """draws something that lies: on = "floor" straight from above (map x to the right, map y down), "wall" straight from the front (its foot is the lower edge). w, h in tiles"""
    e = np.eye(3); kit.R_, kit.U_, kit.C_ = (e[0], e[1], e[2]) if on == "floor" else (e[0], e[2], -e[1])
    if on == "wall": kit.KEYW = kit.R_ * KEY[0] + kit.U_ * KEY[1] + kit.C_ * KEY[2]
    try:
        canvas(round(w * U), round(h * U)); s = Scene((0, 0)); W2, H2 = kit.W * kit.SS, kit.H * kit.SS; s.r.o = (W2 / 2, H2 / 2 if on == "floor" else H2)
        for g, at, turn in parts: s.geo(g, at, turn, shadow=0)
        s.land_z = np.full((H2, W2), -40., np.float32); s.typ = np.zeros((H2, W2), np.uint8); s.col = np.zeros((H2, W2, 3), np.float32); s.gx = s.gy = s.land_z; on_ = (s.r.t.reshape(H2, W2) >= 0).astype(np.float32); s.paint(cast_on_floor=0)
        a = cv2.resize(on_, (kit.W, kit.H), interpolation=cv2.INTER_AREA); c = cv2.resize(np.clip(s.col, 0, 1) * on_[..., None], (kit.W, kit.H), interpolation=cv2.INTER_AREA); return np.dstack([c, a])
    finally: kit.R_, kit.U_, kit.C_, kit.KEYW = _iso
WALLED = 1 / (math.sqrt(2) * .5 / math.cos(math.radians(30)))      # the game draws a wall as high as wide; the view is steeper
def keep_flat(name, a, on, up=None):
    """whole tiles and nothing trimmed: its middle is the middle of the place. A wall's height is given as view.gd counts it (a tile up = 48 pixels). up: how high its lower edge hangs, counted the same way"""
    h, w = a.shape[:2]; o = a.copy(); o[..., :3] /= np.maximum(a[..., 3:], 1e-4); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"), optimize=True)
    p = os.path.join(OUT, "flats.json"); d = json.load(open(p)) if os.path.exists(p) else {}; d[name] = dict(file="dungeon/%s.png" % name, on=on, tiles=[round(w / U, 3), round(h / U * (WALLED if on == "wall" else 1), 3)]); d[name].update(dict(up=round(up * WALLED, 3)) if up is not None else {}); json.dump(dict(sorted(d.items())), open(p, "w", newline="\n"), indent=1); print(name, on, d[name]["tiles"])
def also(name, of):
    """a second name for a picture"""
    p = os.path.join(OUT, "pieces.json"); d = json.load(open(p)); d[name] = d[of]; json.dump(dict(sorted(d.items())), open(p, "w", newline="\n"), indent=1)
def aged(g, seed):
    """its stains and cracks are its own"""
    g.tc = g.tc + np.random.RandomState(seed).uniform(-9, 9, 3); return g
def padlock(name, x, y, z, plain=0):
    """in pixels of each picture: "lock", where the padlock hangs, the middle of the way in, (x, y, z) in the shape, only in the views that show it; "sill", the ground below it, in all eight"""
    p = os.path.join(OUT, "pieces.json"); d = json.load(open(p))
    for k in range(8):
        q = d["%s_%d" % (name, k)]; t = math.radians(45 * k); X_, Y_ = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t); q.pop("lock", None)
        q["sill"] = [round(q["anchor"][0] + U * (X_ + Y_) * .7071), round(q["anchor"][1] + U * .5 * (X_ - Y_) * .7071)]
        if k < 3: q["lock"] = [q["sill"][0], round(q["sill"][1] - U * math.cos(math.radians(30)) * z)]
    d[name] = d["%s_%d" % (name, plain)]; json.dump(dict(sorted(d.items())), open(p, "w", newline="\n"), indent=1); print(name, "lock", [d["%s_%d" % (name, k)]["lock"] for k in range(3)])
def turns(name, g, size, up=150, ft=(), much=.34, more=(), plain=0):
    """one picture for every eighth; the plain name is the one with the number `plain`. more: [(shape, how much further it is turned)], ft: the dark under it"""
    for k in range(8):
        canvas(*size); t = math.radians(45 * k); a = np.zeros((kit.H, kit.W, 4), np.float32)
        for x, y, r in ft: X_, Y_ = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t); a = over(a, foot(r, much, up, ((X_ + Y_) * .7071, (X_ - Y_) * .7071)))
        keep("%s_%d" % (name, k), over(a, shot([(g, (0, 0), 45 * k)] + [(q, (0, 0), 45 * k + t_) for q, t_ in more], up)), up)
    also(name, "%s_%d" % (name, plain))
def aloft(name, g, turn, size, lift=1.7):
    """what hangs or turns: its anchor is its own zero, not the floor, so nothing below that is cut off"""
    canvas(*size); up = 40; keep(name, shot([(g.x((0, 0, lift)), (0, 0), turn)], up + round(lift * U * math.cos(math.radians(30)))), up)
def over(a, b):
    """b on top of a; colours are multiplied by their cover"""
    return b + a * (1 - b[..., 3:])
XX, YY = np.meshgrid(np.arange(kit.W) + .5, np.arange(kit.H) + .5)
def flat(r, col_, seed, much=1., edge=.30, dark=None, up=150, at=(0, 0), squash=.5):
    """a patch lying on the ground, r in tiles; its edge is ragged and see-through"""
    x, y = (XX - kit.W / 2) / U - at[0], (YY - kit.H / 2 - up) / U / squash - at[1]; d = np.hypot(x, y) / r + .42 * (noise2(x * 3 + seed, y * 3) - .5) + .20 * (noise2(x * 9 + seed, y * 9) - .5); a = (1 - ss(d, 1 - edge, 1.)) * much
    c = np.ones((kit.H, kit.W, 3), np.float32) * hexc(gg.tone(col_)) * (.80 + .4 * noise2(x * 7, y * 7 + seed))[..., None]
    if dark: c = mix(c, np.ones_like(c) * hexc(dark), (1 - ss(d, 0, .8))[..., None])
    return np.dstack([c * a[..., None], a]).astype(np.float32)
def foot(r, much=.42, up=150, at=(0, 0)):
    """the soft dark under whatever stands there"""
    d = np.hypot((XX - kit.W / 2) / U - at[0], ((YY - kit.H / 2 - up) / U / .5 - at[1])) / r; a = (1 - ss(d, .72, 1.12)) * much; return np.dstack([np.ones((kit.H, kit.W, 3)) * [.05, .03, .045] * a[..., None], a]).astype(np.float32)
def keep(name, a, up=150, trim=2):
    ys, xs = np.nonzero(a[..., 3] > .02); x0, x1, y0, y1 = xs.min() - trim, xs.max() + trim + 1, ys.min() - trim, ys.max() + trim + 1; assert x0 >= 0 and y0 >= 0 and x1 <= kit.W and y1 <= kit.H, (name, "is cut off", x0, y0, x1, y1)
    a = a[y0:y1, x0:x1]; o = a.copy(); o[..., :3] /= np.maximum(a[..., 3:], 1e-4); os.makedirs(OUT, exist_ok=True); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"), optimize=True)
    p = os.path.join(OUT, "pieces.json"); d = json.load(open(p)) if os.path.exists(p) else {}; d[name] = dict(file="dungeon/%s.png" % name, size=[int(x1 - x0), int(y1 - y0)], anchor=[int(round(kit.W / 2 - x0)), int(round(kit.H / 2 + up - y0))]); json.dump(dict(sorted(d.items())), open(p, "w", newline="\n"), indent=1); print(name, d[name]["size"], d[name]["anchor"])
# hard earth as a thing: the same pale beds and cracks as the paint
mat("hard", "#ffffff", tex=paint_of("hard_side"), hatch=.0, edge=.3, crack=0, tn=0); mat("hardtop", "#ffffff", tex=paint_of("hard_top"), hatch=0, edge=.2, crack=0, tn=0); mat("tornm", "#ffffff", tex=paint_of("hard_torn"), hatch=0, edge=.3, crack=0, tn=0)
mat("chip", "#e4d6b0", "#b8a37c", var=.6, ns=4, hatch=.4); mat("chip2", "#cdb98f", "#98825f", var=.6, ns=5, hatch=.4); mat("clodl", "#b2946c", "#86694f", var=.7, ns=6, hatch=.35); mat("clod", "#94765a", "#604a40", var=.7, ns=6, hatch=.4)
mat("postm", "#ffffff", tex=earth.round_post(), hatch=0, edge=.35, crack=0, tn=0)
def pillar(prof, seed=0, jag=.0, high=2.16, nu=60, nz=40):
    """[(z, r), ...] from the floor up: a post of hard earth. jag: how ragged its broken head is; its head is part of it"""
    pz, pr = arr(prof).T; t = np.linspace(0, 1, len(pz)); z = np.linspace(0, 1, nz); Z = np.interp(z, t, pz); R = ndimage.gaussian_filter1d(np.interp(z, t, pr), 1.2, mode="nearest"); q = np.random.RandomState(seed); ph = q.uniform(0, 6.28, 6); A = np.linspace(0, 2 * math.pi, nu + 1); A[-1] = 0
    tooth = lambda a: jag * (np.clip(1.6 * (np.abs(((a / 6.2832 * 3 + ph[4]) % 1) * 2 - 1) - .5), -.5, .5) + .45 * np.clip(1.5 * (np.abs(((a / 6.2832 * 7 + ph[5]) % 1) * 2 - 1) - .5), -.5, .5))   # broken, not bitten: flat tops
    v, st, m = [], [], []
    for i in range(nz):
        for a, u in zip(A, np.linspace(0, 1, nu + 1)):
            r = R[i] * (1 + .08 * math.sin(3 * a + ph[0]) + .05 * math.sin(5 * a + ph[1] + Z[i] * 1.3) + .025 * math.sin(11 * a + ph[2] + Z[i] * 4)) * (1 + .035 * math.sin(Z[i] * 13 + ph[3])); zz = Z[i] + tooth(a) * (Z[i] / Z[-1]) ** 4; v.append((r * math.cos(a), r * math.sin(a), zz)); st.append((u + .22, .985 - .97 * zz / high))
    f = [x for i in range(nz - 1) for j in range(nu) for x in ((i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1), (i * (nu + 1) + j, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j))]; side_ = Geo(v, f, "postm", st)
    rim = arr(v[-(nu + 1):]); v2, st2 = [], []; rings = 7; mid = rim.mean(0) - (0, 0, .10 + jag * .45)
    for k in range(rings + 1):
        w = k / rings; p = mid + (rim - mid) * w; p[:, 2] = mix(mid[2], rim[:, 2], w ** 2.2) + (.06 + jag * .2) * (noise2(p[:, 0] * 5 + seed, p[:, 1] * 5) - .5) * (w < 1); v2 += list(p); st2 += [(.3 + x / 5., .3 + y / 2.5) for x, y, _ in p]
    f2 = [x for k in range(rings) for j in range(nu) for x in ((k * (nu + 1) + j, (k + 1) * (nu + 1) + j, (k + 1) * (nu + 1) + j + 1), (k * (nu + 1) + j, (k + 1) * (nu + 1) + j + 1, k * (nu + 1) + j + 1))]; return gsum([side_, Geo(v2, f2, "hardtop", st2)])
def shard(m, r, seed, sq=.7):
    """a broken bit: corners, not a pebble"""
    g = ball((r * 1.12, r * .95, r * sq), m, 7, 5, .34, seed, .9, p=.72); return g
def spread(n, r0, r1, s0, s1, seed, ms=("chip", "chip2", "clod"), sq=.75, z=.45, far=1.5, lift=0.):
    """lumps lying about without piling up: big ones first, each keeps its distance"""
    q = np.random.RandomState(seed); o, at = [], []
    for k in range(n):
        s = s1 * (s0 / s1) ** (k / max(n - 1, 1))
        for _ in range(60):
            a, d = q.uniform(0, 6.28), math.sqrt(q.uniform(r0 ** 2, r1 ** 2)); x, y = d * math.cos(a), d * math.sin(a)
            if all(math.hypot(x - u, y - w) > (s + t) * far for u, w, t in at): break
        else: continue
        at.append((x, y, s)); o.append((shard(ms[k % len(ms)], s, k + seed, sq).x((x, y, s * z + lift), (q.uniform(-25, 25), 0, q.uniform(0, 180))), (0, 0), 0))
    return o
def crater(r0=.34, r1=.76, h=.17, seed=0, nu=64, nv=14):
    """earth thrown up round a hole"""
    v = []
    for i in range(nv):
        t = i / (nv - 1)
        for j in range(nu): a = j / nu * 6.2832; x, y = math.cos(a), math.sin(a); w = float(noise2(arr([x * 1.6 + seed]), arr([y * 1.6]))[0]); r = mix(r0, r1 * (.90 + .24 * w), t) * (1 + .03 * math.sin(7 * a + seed)); v.append((r * x, r * y, (h * (.7 + .7 * w) + .035 * (float(noise2(arr([r * x * 9 + seed]), arr([r * y * 9]))[0]) - .5)) * math.sin(min(t * 1.25 + .10, 1.) ** .8 * math.pi) - .02 - .10 * (t == 0)))
    return Geo(v, [x for i in range(nv - 1) for j in range(nu) for x in ((i * nu + j, (i + 1) * nu + j, (i + 1) * nu + (j + 1) % nu), (i * nu + j, (i + 1) * nu + (j + 1) % nu, i * nu + (j + 1) % nu))], "clod")
P = {}
def piece(f): P[f.__name__] = f; return f
@piece
def mole_hole(): keep("mole_hole", over(over(foot(.80, .35), flat(.52, "#1a1014", 9, 1., .10, "#060305")), shot([(crater(r0=.45, seed=2), (0, 0), 0)] + spread(30, .53, .66, .040, .095, 21, ("clod", "clod", "soil2"), far=.8, lift=.07) + spread(16, .56, .78, .022, .050, 8, ("chip", "chip2"), far=1.6, lift=.05) + spread(9, .74, .86, .018, .034, 4, ("chip", "chip2")))))
def loose(name, seed):
    a = over(flat(.80, "#b0916a", seed, .94, .34), flat(.36, "#7b604a", seed + 5, .45, .8, at=(.05, .02))); keep(name, over(a, shot(spread(7, .0, .58, .06, .125, seed + 9, ("clodl", "chip2", "clod"), .42, .2, 1.2) + spread(38, .0, .78, .013, .062, seed, ("chip", "chip", "chip2", "clod", "chip"), .75))))
@piece
def loose_earth0(): loose("loose_earth0", 11)
@piece
def loose_earth1(): loose("loose_earth1", 27)
@piece
def earth_heap(): keep("earth_heap", over(foot(.46), shot([(mound(.40, .34, 4, "clod", "soil2", 30), (0, 0), 0)] + spread(9, .40, .50, .022, .05, 3, ("chip", "clod", "chip2")))))
@piece
def post():
    keep("post", over(foot(.52), shot([(pillar([(0, .47), (.10, .43), (.5, .33), (1.1, .285), (1.7, .33), (2.0, .41), (2.16, .46)], 4, .06), (0, 0), 0)] + spread(10, .47, .56, .022, .06, 5, ("chip", "chip2")))))
@piece
def post_broken(): keep("post_broken", over(foot(.54), shot([(pillar([(0, .47), (.10, .43), (.36, .36), (.56, .34)], 7, .16), (0, 0), 0)] + spread(20, .46, .62, .025, .12, 6, ("chip", "chip2", "chip"), far=1.1))))
def board(pts, thick=.05, m="plank", bevel=.0):
    """a flat piece of wood: a convex outline in x and z, looking to -y"""
    n = len(pts); v = [(x, -thick / 2, z) for x, z in pts] + [(x, thick / 2, z) for x, z in pts]; f = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)]
    g = [Geo(v, f, m)]
    for i in range(n): j = (i + 1) % n; g.append(Geo([v[i], v[i + n], v[j + n], v[j]], [(0, 1, 2), (0, 2, 3)], "wood2"))
    return gsum(g)
def nails(at, y=-.04, r=.016): return gsum([ball((r, r * .6, r), "iron", 8, 6, 0, ink=.5).x((x, y, z)) for x, z in at])
@piece
def door_night():
    """the way out: looks into its room. The game reckons its size from the plain picture, the one that looks at us"""
    turns("door_night", staff_rock().x(sc=.66), (620, 620), 90, ((-.42, 0, .78), (.42, 0, .78)), .42, [(shard(("chip", "clod")[k % 2], .03 + .012 * (k % 3), k).x((x, y, .02)), -45) for k, (x, y) in enumerate(((.25, -.95), (.55, -.82), (-.15, -1.02), (.80, -.42)))], 1); padlock("door_night", 0, -.98 * .66, .66 * .66, 1)
def heap_of_roof(name, seed):
    q = np.random.RandomState(seed); g = [(mound(.70, .36, seed, "clod", "soil2", 30), (0, 0), 0)]
    for k, (x, y, z, r) in enumerate(((-.30, .10, .26, .30), (.26, -.02, .30, .27), (.02, .30, .40, .24), (.05, -.38, .16, .26), (-.52, -.28, .10, .20), (.56, -.30, .10, .18), (.50, .32, .12, .20))): g.append((ball((r * 1.15, r * .95, r * .62), "chip" if k % 3 else "chip2", 9, 7, .22, seed + k, 1.1, p=.62).x((x, y, z), (q.uniform(-28, 28), q.uniform(-24, 24), q.uniform(0, 180))), (0, 0), 0))
    s1 = 1 if seed % 2 else -1; g.append((box((1.15, .13, .12), "wood", .012, .03, seed).x((-.12 * s1, -.10, .42), (6, -28 * s1, 24 * s1)), (0, 0), 0)); g.append((box((.16, .30, .05), "plank", .01, .02, seed + 2).x((.36 * s1, .12, .70), (0, -28 * s1, 24 * s1)), (0, 0), 0)); g.append((box((.62, .20, .045), "plank", .01, .03, seed + 1).x((.34 * s1, -.44, .17), (18, 16 * s1, -38 * s1)), (0, 0), 0))      # what was meant to hold it
    for k in range(3): a = q.uniform(0, 6.28); g.append((tube([(.3 * math.cos(a), .3 * math.sin(a), .40), (.45 * math.cos(a), .45 * math.sin(a), .56), (.62 * math.cos(a + .3), .62 * math.sin(a + .3), .46)], [.022, .017, .006], "wood2", 6, 4, .7), (0, 0), 0))
    keep(name, over(foot(.88), shot(g + spread(16, .66, .84, .022, .065, seed + 3, ("chip", "chip2", "clod")))))
@piece
def roof_rubble0(): heap_of_roof("roof_rubble0", 5)
@piece
def roof_rubble1(): heap_of_roof("roof_rubble1", 12)
mat("signw", "#c79a63", "#8f6845", ns=4, var=.6, hatch=.3); mat("tin", "#7f97a0", "#546871", ns=4, gloss=.6, var=.5, hatch=.35, spots=("#8b5a42", 3.2, .62)); mat("tind", "#5f747d", "#3f4f59", ns=5, gloss=.4); mat("blanket", "#8a4a44", "#5b2f38", ns=5, var=.6, hatch=.35, stripe=(5, .22, "#c2a06a"), rings=(4, .16, "#3f3a52")); mat("pillow", "#c8b88f", "#94815f", ns=6, var=.6); mat("slip", "#74476a", "#492c4a", ns=5, var=.6); mat("claw", "#eadfc0", "#bfae8c", ns=6)
@piece
def tin():
    """a mole's lunch: enamel, dented, and there is a turnip in it"""
    g = [ball((.215, .15, .125), "tin", 28, 14, .03, 2, p=.45).x((0, 0, .125)), ball((.225, .16, .05), "tind", 28, 8, .02, 3, p=.5).x((.01, 0, .245), (0, -9, 0)), tube([(-.12, 0, .27), (-.10, 0, .37), (0, 0, .41), (.11, 0, .355), (.12, 0, .245)], .016, "rust", 7, 5, .8), box((.07, .03, .09), "brass", .01).x((0, -.155, .20))]
    g.append(turnip(.085, 5).x((.17, -.05, .17), (30, 62, 0))); keep("tin", over(foot(.27), shot([(gsum(g), (0, 0), 28)])))
@piece
def shelf_turnips():
    """the larder: everything in its row, and by size"""
    g = [(shelf(1.75, 1.30, .42, 2, (.12, .52, .94)), (0, 0), 0)]; put = lambda t, x, z, a=0: g.append((t.x((x, -.02, z), (0, 0, a)), (0, 0), 0))
    for k in range(5): put(turnip(.155 - .013 * k, k + 9), -.68 + .335 * k, .145, 70 * k)
    for k in range(6): put(turnip(.072 + .012 * k, k), -.74 + .255 * k + .012 * k * k, .545, 50 * k)
    for k, r in enumerate((.12, .12, .12)): put(sack(r, .24, k + 3), -.66 + .30 * k, .965, 40 * k)
    put(turnip(.15, 33), .46, .965, 20); keep("shelf_turnips", over(over(foot(.55, .36, at=(-.42, -.2)), foot(.55, .36, at=(.42, .2))), shot(g)))
@piece
def bed_earth():
    """a small bed made of earth: a hollow heap, a sack to lie on, half a blanket"""
    g = [(ball((.90, .47, .20), "clod", 40, 14, .08, 4, p=.62).d(lambda v: np.stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], -.02)], -1)), (0, 0), 0), (ball((.27, .34, .11), "pillow", 20, 12, .06, 6, p=.6).x((-.55, 0, .235), (0, -8, 0)), (0, 0), 0)]
    wave = lambda U_, V_: (-.22 + 1.02 * U_ + .02 * np.sin(V_ * 9), (V_ - .5) * (1.02 + .04 * np.sin(U_ * 11)), .245 + .035 * np.sin(U_ * 5 + V_ * 4) - 1.05 * np.maximum(np.abs(V_ - .5) - .37, 0) - .62 * np.maximum(U_ - .86, 0) + .05 * (1 - ss(U_, 0, .10)))
    g.append((sheet(wave, "blanket", 26, 22, .03, 1.), (0, 0), 0)); hd = [board([(-.17, 0), (.17, 0), (.16, .50 + d), (-.15, .54 + d)], .05, m) for d, m in ((0, "plank"), (.07, "wood"), (-.05, "plank"))]
    for k, b in enumerate(hd): g.append((b.x((-.88, (k - 1) * .31, 0), (0, 0, 90)), (0, 0), 0))
    g.append((box((.05, .98, .07), "wood2", .01, .02, 3).x((-.845, 0, .34)), (0, 0), 0)); keep("bed_earth", over(over(foot(.55, .36, at=(-.42, 0)), foot(.55, .36, at=(.42, 0))), shot(g + [(shard(("clod", "soil2")[k % 2], .05 + .015 * (k % 3), k).x((x, y, .03)), (0, 0), 0) for k, (x, y) in enumerate(((.92, -.2), (.86, .30), (.2, -.52), (-.3, -.50), (.6, -.48), (-.7, -.47)))])))
@piece
def slippers():
    """two, felt, and the claws have come through"""
    def one(seed): return gsum([box((.17, .36, .035), "leather", .02, .01, seed).x((0, 0, .018)), ball((.095, .185, .085), "slip", 22, 12, .03, seed, p=.8).x((0, -.01, .085)), ball((.062, .085, .05), "dark", 16, 8, 0, ink=.4).x((0, .095, .135)), tube([(.072 * math.cos(a), .095 + .098 * math.sin(a), .142 + .010 * math.sin(a)) for a in np.linspace(0, 6.28, 17)[:-1]], .020, "pillow", 7, 1, .7, closed=True)] + [tube([(x, -.165, .06), (x * 1.2, -.235, .055), (x * 1.3, -.265, .03)], [.017, .013, .003], "claw", 6, 3, .7) for x in (-.052, 0, .052)])
    keep("slippers", over(foot(.27, .36), shot([(one(1).x((-.12, 0, 0), (0, 0, 8)), (0, 0), 30), (one(2).x((.13, .05, 0), (0, 0, -14)), (0, 0), 30)])))
@piece
def hat_tuesday():
    n = label("Tuesday", .44, .165, 66); keep("hat_tuesday", over(foot(.31, .40), shot([(hat(.17, .30).x((0, 0, 0), (0, -4, 0)), (0, 0), 0), (tube([(.02, -.18, .10), (-.04, -.30, .115)], .008, "rope", 5, 2, .4), (0, 0), 45), (n.x((-.03, -.32, .085), (-18, 0, 0)), (0, 0), 45)])))
@piece
def shovel_snapped():
    """whoever had it has gone home"""
    st = tube([(-.58, 0, .035), (-.2, .02, .04), (.26, 0, .035)], [.034, .032, .034], "plank", 8, 3) + tube([(-.58, -.12, .04), (-.61, 0, .04), (-.58, .12, .04)], .035, "plank", 8, 3); bl = gsum([ball((.20, .29, .045), "tind", 28, 14, 0, ink=1.2, p=.75, fn=lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], .10 * np.maximum(-v[:, 1] - .06, 0) / .23 + .9 * v[:, 0] ** 2], -1)), tube([(0, .20, .04), (0, .42, .05)], [.05, .042], "tind", 10, 3), tube([(0, .40, .05), (.01, .56, .06)], .034, "plank", 8, 3)])
    keep("shovel_snapped", shot([(st.x((-.30, .24, 0)), (0, 0), 24), (bl.x((.42, -.20, .03)), (0, 0), 0)] + spread(6, .2, .6, .016, .035, 2, ("chip", "chip2"))))
@piece
def relic_short_cut():
    """a sign in a molehill, and it points down"""
    ar = gsum([board([(-.085, .30), (.085, .30), (.085, .62), (-.085, .62)], .06, "signw"), board([(-.21, .33), (0, .08), (.21, .33)], .06, "signw")]); g = [(mound(.27, .17, 6, "clod", "soil2", 16), (0, 0), 0), (ar.x((0, -.06, .10), (0, 7, 0)), (0, 0), 45), (nails([(0.03, .66), (.0, .50)], -.105, .02), (0, 0), 45), (tube([(0, .02, .05), (.02, .02, .74)], .036, "wood2", 8, 4, wobble=.1, seed=3), (0, 0), 45)]
    keep("relic_short_cut", over(foot(.25), shot([(p_.x(sc=.76), at_, tn_) for p_, at_, tn_ in g + spread(5, .28, .36, .022, .042, 3, ("chip", "clod"))])))
# --- what 1_the_night_shift.png and 4_staff_only.png show besides
def lay_over(a, path, at, size=1., up=150, light=(1., 1., 1.)):
    """a finished picture on top; at = (tile x, tile y, height), its lower middle stands there"""
    q = np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255; q[..., :3] *= q[..., 3:] * arr(light); h, w = q.shape[:2]; q = cv2.resize(q, (max(1, round(w * size)), max(1, round(h * size))), interpolation=cv2.INTER_AREA); h, w = q.shape[:2]
    x = int(kit.W / 2 + (at[0] - at[1]) * 96 - w / 2); y = int(kit.H / 2 + up + (at[0] + at[1]) * 48 - at[2] * U * math.cos(math.radians(30)) - h); o = np.zeros((kit.H, kit.W, 4), np.float32); o[y:y + h, x:x + w] = q; return over(a, o)
def frame(name, turn, seed): canvas(620, 700); t = math.radians(turn); keep(name, over(over(foot(.20, .40, at=(-.71 * math.cos(t - .785) * .98, .71 * math.sin(t - .785))), foot(.20, .40, at=(.71 * math.cos(t - .785), -.71 * math.sin(t - .785)))), shot([(prop_frame(1.42, 1.5, seed), (0, 0), turn)])))
@piece
def pit_frame0(): frame("pit_frame0", 62, 3)
@piece
def pit_frame1(): frame("pit_frame1", 24, 8)
@piece
def pit_beam():
    """one that has given up, and what it held"""
    keep("pit_beam", over(foot(.62, .30), shot([(shapes.post(1.5, .085, 12).x((-.72, .10, .09), (0, 87, 0)), (0, 0), 24), (box((1.0, .2, .05), "plank", .012, .02, 4).x((.05, -.34, .05), (0, 3, 14)), (0, 0), 24)])))
@piece
def candle_cave(): keep("candle_cave", over(foot(.15, .36), shot([(candle(.2), (0, 0), 0)])))
@piece
def sacks(): keep("sacks", over(over(foot(.34, .40, at=(-.26, -.04)), foot(.32, .40, at=(.27, .08))), shot([(sack(.27, .48, 1), (-.21, .155), 30), (sack(.24, .40, 2), (.25, -.14), 80)])))
@piece
def shelf_larder():
    """the long shelf of the drawing: turnips by size, sacks, jam, his hat, and somebody who flew in"""
    canvas(760, 760); g = [(shelf(3.0, 1.46, .46, 2), (0, 0), 0)]; put = lambda t, x, z, y=0., a=0: g.append((t.x((x, y, z), (0, 0, a)), (0, 0), 0))
    for k in range(6): put(turnip(.075 + .017 * k, k), -1.28 + .40 * k + .018 * k * k, .585, 0, k * 50)
    for k in range(5): put(turnip(.17 - .012 * k, k + 9), -1.25 + .36 * k, .145, 0, k * 70)
    put(sack(.17, .28, 3), .88, .145); put(sack(.15, .25, 5), 1.26, .145, 0, 40); put(hat(.135, .25), -.95, 1.025); put(label("Tuesday", .46, .17), -.95, .985, -.275)
    glass_jar(os.path.join(os.environ.get("TEMP", HERE), "glass_jar.png")); a = over(over(over(foot(.55, .34, at=(-1., 0)), foot(.55, .34, at=(0, 0))), foot(.55, .34, at=(1., 0))), shot(g, who=[("wasp", (-.12, 0), 62, "fly", 3, .5, 1.06)]))
    for x in (.62, .93, 1.24): a = lay_over(a, os.path.join(GAME, "art", "jar.png"), (x, .02, 1.01), .62 * 2 * SMALL_JAR)
    keep("shelf_larder", lay_over(a, os.path.join(os.environ.get("TEMP", HERE), "glass_jar.png"), (-.10, .06, 1.00), .70))
SMALL_JAR = .5
def clods(name, seed):
    """where a mole has been: dark earth thrown up. Laid one after the other along his way"""
    q = np.random.RandomState(seed); g = [(mound(.34 + .04 * (k % 2), .16 + .02 * (k % 2), seed + k, n=22), (x, y), k * 40) for k, (x, y) in enumerate(((-.20, .10), (.20, -.10), (.02, .02)))]
    keep(name, over(over(foot(.66, .42), flat(.62, "#4b3532", seed, .8, .4)), shot(g + spread(12, .5, .72, .03, .07, seed, ("soil", "soil2", "soil")))))
@piece
def mole_clods0(): clods("mole_clods0", 3)
@piece
def mole_clods1(): clods("mole_clods1", 17)
def boulders(name, seed, L):
    q = np.random.RandomState(seed); a = np.zeros((kit.H, kit.W, 4), np.float32)
    for x, y, r in L: a = over(a, foot(r * 1.15, .40, at=((x - y) * .7071, (x + y) * .7071)))
    keep(name, over(a, shot([(lump(("pale", "pale2")[k % 2], r, seed + k).x((0, 0, r * .45), (0, 0, q.uniform(0, 360))), (x, y), 0) for k, (x, y, r) in enumerate(L)])))
@piece
def boulders0(): boulders("boulders0", 4, ((-.16, -.05, .19), (.16, .10, .14), (.02, .28, .08), (.34, -.16, .06)))
@piece
def boulders1(): boulders("boulders1", 21, ((0, 0, .15), (.24, .16, .09), (-.22, .14, .07), (.06, -.24, .06), (-.10, .32, .045)))
@piece
def boulder(): boulders("boulder", 31, ((0, 0, .17),))
@piece
def door_outside():
    """the rock of picture 4 at its full size: this one stands in the world, door_night in the cave"""
    turns("door_outside", staff_rock(True).x((0, .35, 0)), (1000, 860), 150, ((-.75, .22, 1.15), (.45, .25, 1.2), (1.45, .22, .6)), .42, plain=1); padlock("door_outside", 0, .35 - .98, .66, 1)
if __name__ == "__main__":
    for n in sys.argv[1:] or P: canvas(520, 620); P[n]()
