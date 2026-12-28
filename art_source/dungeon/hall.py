"""The pieces of Dampley Hall, after research/dungeons/pictures/3_dampley_hall.png.
    python hall.py [name ...]     standing ones into pieces.json, flat ones into flats.json
_0 to _7: the front looks to the lower left, at us, to the lower right, and on by an eighth."""
import pieces
from pieces import *
P = {}
def piece(f): P[f.__name__.rstrip("_")] = f; return f
fnt = lambda n, s: ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_%s.ttf" % n), s)
PEN = (30, 18, 26, 255); CORD = dict(red=("#c92a22", "#881a18"), blue=("#43a4fd", "#2d68b6"), gold=("#f2bb24", "#a47719"), green=("#66cc52", "#45823b"), plum=("#7620a5", "#501476"), ivory=("#f4eede", "#a5989f"), turquoise=("#2cc8be", "#1d8088"), pink=("#f972ac", "#a9487b"))  # brighter than they shall look: the paper look takes a quarter of the colour out of everything cold
DOORMAT = dict(red=("#a83c3c", "#6f2830"), blue=("#4f7296", "#33506e"), gold=("#c09a48", "#8a6a30"), green=("#62885a", "#426040"))
for n_, (a_, b_) in CORD.items(): mat("cord_" + n_, a_, b_, ns=6, hatch=.25); mat("bell_" + n_, a_, b_, ns=6, hatch=.15, gloss=.4)
for n_, (a_, b_) in DOORMAT.items(): mat("mat_" + n_, a_, b_, ns=9, hatch=.3, crack=0)
mat("nightc", "#2f2b3c", "#1c1926", ns=6); mat("moonm", "#d9d2b4", "#a59a78", ns=5, gloss=.3); mat("linen", "#cbc4b4", "#9d96a0", ns=4, var=.6, hatch=.3); mat("ticking", "#8f9aa8", "#6a7486", ns=6); mat("quilt", "#5d3344", "#42222f", ns=5, var=.6, hatch=.35); mat("curt", "#6e2c36", "#4a1f2c", ns=5, var=.7, hatch=.4); mat("copper", "#b96f42", "#7d452f", ns=5, gloss=.6); mat("coprd", "#8d5236", "#5c3228", ns=5); mat("silver", "#aeb0b8", "#74747f", ns=5, gloss=.8); mat("china", "#d8d3c6", "#a7a3a2", ns=4, gloss=.6, hatch=.2, crack=.5); mat("team", "#7a4a2c", "#5a3422", ns=4, gloss=.5, hatch=0); mat("stovem", "#4a464e", "#322e37", ns=5, gloss=.2); mat("ember", "#ffb457", "#d8542c", ns=6, emit=.9, hatch=0, edge=.2); mat("glowm", "#ffd58c", "#f0a550", emit=1., hatch=0, edge=0)
def walled(name, parts, w, h, up): keep_flat(name, plane([(g, (0, 0), 0) for g in parts], "wall", w, h), "wall", up)
def laid(name, parts, w, h): keep_flat(name, plane([(g, (0, 0), 0) for g in parts], "floor", w, h), "floor")
# --- on the wall
def through(name, parts, w, h, x, top):
    """an open door is a hole: one sees the passage behind it, darker under the lintel. x: half its width, top: its height"""
    a = plane([(g, (0, 0), 0) for g in parts], "wall", w, h); X, Z = np.abs(XX_() - kit.W / 2) / U, (kit.H - YY_()) / U; al = np.where((X < x) & (Z < top), .10 + .62 * ss(Z, top * .35, top) + .25 * ss(X, x * .6, x), 0).clip(0, .85); d = np.dstack([np.ones(al.shape + (3,)) * np.array([.05, .032, .045]) * al[..., None], al]).astype(np.float32); keep_flat(name, over(d, a), "wall", 0)
def wayout(w=1.16, h=1.86, turn=97):
    """shapes.door() without the picture in its opening"""
    wall_tex("inside", np.zeros((4, 4, 4), np.float32)); g = door(turn, w, h); keep_ = np.array(g.m, dtype=object) != "inside"; return Geo(g.v, g.f[keep_], list(np.array(g.m, dtype=object)[keep_]), g.st, g.ink, g.tc)
DW, DH = 1.50, 1.70                              # a passage in the house is two tiles wide
def lamplight(w):
    """light out of the crack under a shut door"""
    return [box((w * .94, .02, .045), "glowm", .004, 0, 1, 0).x((0, -.12, .055))]
@piece
def hall_door(): walled("hall_door", [door(0, DW, DH)], 2.2, 2.0, 0)
@piece
def hall_door_lit(): walled("hall_door_lit", [door(0, DW, DH)] + lamplight(DW), 2.2, 2.0, 0)
@piece
def hall_door_open(): through("hall_door_open", [wayout(DW, DH)], 2.2, 2.0, DW / 2, DH)
def great(state, lit=False):
    """the Bedroom: two leaves, a crown over them and his D on it"""
    w, h = 2.46, 1.78; g = []
    for s in (-1, 1): g += [box((.22, .24, h + .06), "frame", .02, .01, s + 3).x((s * (w / 2 + .09), 0, h / 2)), box((.27, .29, .14), "doorl", .015, .005, s + 5).x((s * (w / 2 + .09), 0, .07)), ball((.075, .06, .10), "brassd", 14, 9, 0).x((s * (w / 2 + .09), -.10, h + .33))]
    g += [box((w + .56, .28, .18), "frame", .025, .01, 3, n=9).x((0, -.01, h + .09)), box((w + .70, .34, .05), "doorl", .015, .005, 4).x((0, -.02, h + .205))]; c = lathe([(0, 0), (.17, 0), (.18, .02), (.15, .05), (0, .05)], "brass", 32, .01, 1, 1).x((0, -.16, h + .13), (90, 0, 0)); im = Image.new("RGBA", (120, 120), (190, 146, 66, 255)); ImageDraw.Draw(im).text((60, 58), "D", font=fnt("headline", 92), fill=PEN, anchor="mm"); wall_tex("dee", np.asarray(im, np.float32)[::-1] / 255); g += [c, flat_on_wall(.20, .20, "dee", .005).x((0, -.225, h + .13))]
    for s in (-1, 1):
        lw = w / 2; q = [box((lw - .01, .07, h), "door", .012, .008, 6 + s, n=9).x((lw / 2, 0, h / 2))]
        for z, k in ((h * .26, h * .34), (h * .70, h * .40)): q += [box((lw * .72, .03, k), "doorl", .012, .004, 7, .8).x((lw / 2, -.038, z)), box((lw * .54, .02, k - .16), "door", .01, .004, 8, .6).x((lw / 2, -.056, z))]
        q += [box((lw * .84, .02, .13), "brassd", .008, .004, 9, .6).x((lw / 2, -.042, .13)), lathe([(.055, 0), (.055, .02), (.03, .03), (.028, .07), (0, .07)], "brass", 16, 0, 1, 1).x((lw - .11, -.04, h * .47), (90, 0, 0))]; L = gsum(q); g.append((L if s < 0 else L.x(m=np.diag([-1., 1, 1, 1]))).x((s * w / 2, -.02 - .05 * (state > 0), 0), (0, 0, s * state)))
    return g + (lamplight(w) if lit else [])
@piece
def hall_gate(): walled("hall_gate", great(0), 3.3, 2.25, 0)
@piece
def hall_gate_open(): through("hall_gate_open", great(96), 3.3, 2.25, 1.23, 1.78)
def hall_bell(n): walled("hall_bell_" + n, [bell_on_spring(m="bell_" + n).x((0, 0, .36))], .44, .56, 1.90)
def hall_bell_rings(n):
    """swings: use it turned over as well"""
    g = [tube([(0, .10, .42), (0, .02, .49), (0, -.08, .46), (0, -.13, .36), (.01, -.12, .30)], .014, "iron", 6, 4, .6), bell(.115, "bell_" + n).x((0, -.12, .30), (0, 26, 0)).x((0, 0, 0)), ball((.05, .03, .05), "brassd", 10, 6, 0).x((0, .06, .42))]; a = plane([(gsum([g[0], g[2], bell(.115, "bell_" + n).x((-.10, -.12, .09), (0, 26, 0))]), (0, 0), 0)], "wall", .86, .56); im = Image.new("RGBA", (kit.W * 4, kit.H * 4)); d = ImageDraw.Draw(im); cx, cy = kit.W * 2, kit.H * 4 * .60
    for r in (150, 196):
        for a0, a1 in ((158, 206), (-26, 22)):
            for wd, c in ((24, PEN), (11, (246, 214, 130, 255))): d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=c, width=wd)
    b = np.asarray(im.resize((kit.W, kit.H), Image.LANCZOS), np.float32) / 255; b = b.copy(); b[..., :3] *= b[..., 3:]; keep_flat("hall_bell_%s_rings" % n, over(a, b), "wall", 1.90)
for n_ in CORD: P["hall_bell_" + n_] = lambda n=n_: hall_bell(n); P["hall_bell_%s_rings" % n_] = lambda n=n_: hall_bell_rings(n)
def sign_of(n, k=1.):
    """every colour has a shape as well, for whoever cannot tell them apart; about .2 wide, it looks forward (-y)"""
    if n == "red": return lathe([(0, 0), (.095, 0), (.095, .03), (0, .035)], "cord_red", 26, 0, 1, 1).x((0, 0, 0), (90, 0, 0), k)
    if n == "blue": return box((.16, .035, .16), "cord_blue", .012, 0, 1).x(sc=k)
    if n == "gold": return (box((.21, .035, .07), "cord_gold", .012, 0, 1) + box((.07, .04, .21), "cord_gold", .012, 0, 2)).x(sc=k)
    if n == "plum": return box((.15, .035, .15), "cord_plum", .012, 0, 1).x((0, 0, 0), (0, 45, 0), k)
    if n == "ivory": return tube([(.085 * math.cos(t), 0, .085 * math.sin(t)) for t in np.linspace(0, 6.28, 17)[:-1]], .024, "cord_ivory", 8, 2, closed=True).x(sc=k)
    if n == "turquoise": return gsum([box((.19, .035, .06), "cord_turquoise", .012, 0, 1).x((0, 0, z)) for z in (-.055, .055)]).x(sc=k)
    if n == "pink": return gsum([ball((.055, .03, .055), "cord_pink", 12, 8, 0).x((x, 0, z)) for x, z in ((-.05, .045), (.05, .045), (0, -.045))]).x(sc=k)
    return gsum([tube([(-.13 + .26 * j / 16, 0, z + .030 * math.sin(j / 16 * 9.42)) for j in range(17)], .023, "cord_green", 8, 2) for z in (-.055, .055)]).x(sc=k)
def pull(n):
    m = "cord_" + n; h = .92; mat("tassel_", CORD[n][0], CORD[n][1], ns=8, hatch=.4)
    return [ball((.045,) * 3, "brass", 10, 7, 0).x((0, .02, 1.33)), tube([(0, 0, 1.32), (.015, -.01, 1.05), (-.012, 0, .75), (0, 0, .42)], .026, m, 8, 6, .7), ball((.05,) * 3, m, 10, 8, 0).x((0, 0, .40)), lathe([(0, .092), (.085, .10), (.070, .25), (.038, .34), (0, .35)], m, 14, .04, 1, 2), sign_of(n, 1.05).x((0, -.05, .66))]
for n_ in CORD: P["rope_" + n_] = lambda n=n_: walled("rope_" + n, pull(n), .36, 1.42, .74)
def framed(name, inner, w=.60, ratio=1.25, tilt=0):
    """inner: a picture as numbers 0 to 1, top row first"""
    wall_tex("pic", inner[::-1].astype(np.float32)); h = w * ratio; g = [box((w + .07, .05, h + .07), "frame", .012, .008, 3, n=9), flat_on_wall(w, h, "pic", .01).x((0, -.045, 0))] + [tube([(-.14, .01, h / 2 + .06), (0, .02, h / 2 + .20), (.14, .01, h / 2 + .06)], .010, "rope", 6, 1, .6)]
    walled(name, [gsum(g).x((0, 0, (h + .5) / 2 - .04), (0, tilt, 0))], w + .34, h + .5, 1.02)
def ancestor(n):
    p = tex(os.path.join(GAME, "art", n + ".png")).copy(); a = p[..., 3:]; p[..., :3] = p[..., :3] * a + np.array([.13, .08, .09]) * (1 - a); p[..., 3] = 1; ys, xs = np.nonzero(a[..., 0] > .5); return p[ys.min():ys.max(), xs.min():xs.max()]
for k_, n_ in enumerate(("portrait_duke", "portrait_count", "portrait_widow", "portrait_morell")): P["portrait%d" % k_] = lambda k=k_, n=n_: (lambda p: framed("portrait%d" % k, p, .70, p.shape[0] / p.shape[1], (3, -2, 3, -3)[k]))(ancestor(n))
def coat(m, m2, seed, h=.95):
    """a coat on its hook, empty"""
    r = np.random.RandomState(seed); q = lambda u, v: .10 + .15 * v ** .8 + .018 * np.sin(u * 40 + seed) * v; body = sheet(lambda u, v: ((u - .5) * 2 * q(u, v), -.05 - .07 * np.sin(u * math.pi) * (1 - .3 * v), -h * v), m, 26, 14, .02, .9, back=m2); arm = [tube([(s * .10, -.05, -.07), (s * .20, -.06, -.30), (s * .19, -.09, -.60)], [.065, .060, .055], m, 10, 5, .9, flat=.6) for s in (-1, 1)]; return gsum([body] + arm + [tube([(-.09, -.09, -.02), (0, -.13, -.09), (.09, -.09, -.02)], .028, m2, 8, 3, .8)] + [ball((.017, .012, .017), "brassd", 8, 5, 0).x((.02, -.128, -.2 - .13 * k)) for k in range(4)])
for n_, a_, b_ in (("coat0", "#4b4a5c", "#33313f"), ("coat1", "#6c4040", "#472c33"), ("coat2", "#55624e", "#3a4438"), ("coat3", "#6f5b45", "#4c3d34")): mat(n_, a_, b_, ns=5, var=.6, hatch=.4)
def hooks(n=5, w=2.0): return [box((w, .05, .17), "wood", .012, .012, 2, n=9).x((0, 0, 1.02))] + [tube([(x, -.03, 1.02), (x, -.12, .99), (x, -.14, 1.06)], .015, "brass", 7, 2, .7) for x in np.linspace(-w / 2 + .2, w / 2 - .2, n)]
@piece
def hall_hooks(): walled("hall_hooks", hooks(), 2.2, 1.2, .72)
@piece
def hall_hooks_coats():
    """staff, resting. One place is free: somebody has been rung for"""
    walled("hall_hooks_coats", hooks() + [coat("coat%d" % k, "coat%d" % ((k + 1) % 4), k, .92 - .05 * (k % 2)).x((x, -.05, 1.04)) for k, x in ((0, -.8), (1, -.4), (2, .4), (3, .8))], 2.2, 1.2, .72)
@piece
def hall_pots():
    g = [box((2.0, .05, .10), "iron", .01, .01, 2).x((0, 0, 1.0))]
    for k, (x, r) in enumerate(((-.78, .19), (-.32, .16), (.08, .13), (.42, .11), (.78, .17))): g += [tube([(x, -.05, 1.0), (x, -.07, .93), (x, -.05, .64)], [.014, .022, .024], "iron" if k % 2 else "coprd", 8, 2, .8), lathe([(0, 0), (r, 0), (r * 1.04, .02), (r * .99, .07), (r * .8, .10), (0, .11)], "copper", 26, .015, k, 1).x((x, -.03, .66 - r), (90, 0, 0))]
    walled("hall_pots", g, 2.2, 1.15, .85)
@piece
def hall_bellboard():
    """in the kitchen: who has rung. His lordship has the one on top"""
    im = Image.new("RGBA", (400, 40), (0, 0, 0, 0)); g = [box((1.5, .06, .95), "wood2", .02, .012, 3, n=9).x((0, 0, .55)), box((1.62, .10, .07), "wood", .02, .01, 4).x((0, -.01, 1.04))]
    for x, z, n in ((0, 1.00, ""), (-.48, .66, "red"), (-.16, .60, "blue"), (.16, .60, "gold"), (.48, .66, "green")):
        g += [tube([(x, -.04, z), (x, -.12, z + .04), (x, -.15, z - .02)], .012, "iron", 6, 2, .6), bell(.10 if not n else .070).x((x, -.15, z - (.24 if not n else .18)))] + ([sign_of(n, .75).x((x, -.05, z - .36))] if n else [tube([(-.085 + .085 * math.cos(t) * .8 + .28, -.05, .86 + .085 * math.sin(t)) for t in np.linspace(-1.9, 1.9, 15)], [max(.004, .030 * math.cos(t / 1.9 * 1.45)) for t in np.linspace(-1.9, 1.9, 15)], "moonm", 8, 1, .8, flat=.5)])
    walled("hall_bellboard", g, 1.7, 1.15, .95)
def cupboard(name, w, h, rows, fill, up=0, back="dark"):
    g = [box((w, .05, h), back, .005, 0, 0, 0).x((0, .14, h / 2)), box((w + .14, .30, .10), "wood2", .02, .012, 6, n=9).x((0, -.02, h - .03))] + [box((.08, .26, h), "wood2", .012, .012, s + 3).x((s * (w / 2 - .02), 0, h / 2)) for s in (-1, 1)]; dz = (h - .16) / rows
    for k in range(rows): z = .06 + dz * k; g += [box((w - .06, .27, .05), "wood", .01, .01, k).x((0, -.01, z))] + fill(k, z + .03, dz - .06)
    walled(name, g, w + .2, h + .1, up)
@piece
def hall_pantry():
    r = np.random.RandomState(5); mat("jam", "#7c3338", "#55242e", ns=4, gloss=.5); mat("pickle", "#77803f", "#565d33", ns=4, gloss=.5)
    def fill(k, z, h):
        g = []; x = -.76
        while x < .76:
            q = r.randint(5); a = r.uniform(.07, .10); b = min(r.uniform(.17, .27), h - .05)
            if q < 3: g += [lathe([(0, 0), (a * .95, 0), (a, .02), (a, b * .75), (a * .75, b * .88), (0, b * .88)], ("jam", "pickle", "bone")[q], 16, .01, k, 1).x((x, -.02, z)), lathe([(0, 0), (a * .85, 0), (a * .85, .035), (0, .045)], "linen" if q else "coat1", 14, .02, k, 1).x((x, -.02, z + b * .84))]
            elif q == 3: g.append(lathe([(0, 0), (a, 0), (a * 1.25, .10), (a, .19), (a * .5, .22), (0, .22)], ("coprd", "ticking", "linen")[r.randint(3)], 18, .02, k, 1).x((x, -.02, z)))
            x += a * 2.3 + r.uniform(0, .05)
        return g
    cupboard("hall_pantry", 1.8, 1.55, 4, fill)
@piece
def hall_bookcase():
    r = np.random.RandomState(8); ms = ("leather", "slate", "coat2", "coat3", "quilt")
    def fill(k, z, h):
        g = []; x = -.80
        while x < .74:
            w = r.uniform(.05, .10); b = min(r.uniform(.20, .32), h - .02)
            if r.uniform() < .10: x += .16; continue
            lean = 12 if r.uniform() < .10 else 0; g += [box((w, .17, b), ms[r.randint(5)], .008, .004, k).x((x + w / 2, -.02, z + b / 2), (0, lean, 0))] + ([box((w * .8, .01, .018), "gold", .002, 0, k, .4).x((x + w / 2, -.112, z + b * .75), (0, lean, 0))] if r.uniform() < .6 else []); x += w + .008 + lean * .004
        return g
    cupboard("hall_bookcase", 1.8, 1.62, 4, fill)
# --- on the floor
LZ = lambda x, y: np.abs((x % 1) - .5) + np.abs(y)
def runner(w, h, end=False):
    """the carpet of the drawing; along the map's x, .95 to either side. Goes on into the next tile"""
    canvas(round(w * U), round(h * U)); x, y = XX_() / U, (YY_() - kit.H / 2) / U; R, D, G = dull3("#6c3239") * .92, dull3("#4b2430"), dull3("#a88a52"); per = lambda f, q: noise2(x / w * q * 32 / 32. * 1. + f, y * 3 + f); n = noise2(np.cos(x / w * 6.2832) * .6 + 5, np.sin(x / w * 6.2832) * .6 + y * 2.2); n5 = noise2(np.cos(x / w * 6.2832) * 5 + 9, np.sin(x / w * 6.2832) * 5 + y * 9); half = .95; d = np.abs(y) + .02 * (n - .5); lz = LZ(x * 2, y * 1.18); c = np.where((lz < .42)[..., None], R * .80, R); th = lambda v, t: (1 - ss(np.abs(v), t * .6, t))[..., None]
    c = mix(c, G * .88, th(lz - .42, .045)); c = mix(c, G * .74, th(lz - .20, .04)); c = np.where((d > half - .24)[..., None], D, c); c = mix(c, G, ((d > half - .19) & (d < half - .10)).astype(np.float32)[..., None]); g = np.minimum(np.abs(d - half + .24), np.minimum(np.abs(d - half + .19), np.abs(d - half + .10))); c = c * (1 - .7 * th(g, .016)); c = c * (.84 + .34 * n - .26 * ss(n5, .58, .8))[..., None] * (1 - .07 * (((x * 34) % 1) < .35))[..., None]; a = 1 - ss(d, half, half + .012); ed = ss(d, half - .02, half - .008)[..., None]; c = c * (1 - .85 * ed)
    if end:
        e = x - .34 - .02 * (n5 - .5); fr = (x > .06 + .06 * noise2(y * 20, y * 0)) & (e < 0) & (((y * 17) % 1) < .62); c = np.where((e < .10)[..., None], G * (.8 + .3 * n)[..., None], c); c = np.where(fr[..., None], G * (.62 + .5 * noise2(y * 60, x * 6))[..., None], c); a = a * np.where(e < 0, fr, 1.); c = c * (1 - .8 * th(e - .10, .016)) * (1 - .8 * th(e, .02))
    c = np.clip(c, 0, 1) * a[..., None]; return np.dstack([c, a]).astype(np.float32)
XX_ = lambda: pieces.XX
YY_ = lambda: pieces.YY
@piece
def hall_runner(): keep_flat("hall_runner", runner(1, 2), "floor")
@piece
def hall_runner_end():
    """its fringe, on the map's left"""
    keep_flat("hall_runner_end", runner(1, 2, True), "floor")
@piece
def hall_runner_fold():
    """runs along the carpet when he pulls: lay it over it"""
    a = runner(1, 2); x = XX_() / U - .5; b = .30 + .02 * np.sin(YY_() / U * 9); q = np.clip(x / b, -1, 1); l = np.where(np.abs(x) < b, 1.0 + .75 * np.sin(-q * math.pi) * (1 - q * q) ** .3, 1.); sh = ss(x, b * .9, b) * (1 - ss(x, b, .49)) * .55; al = a[..., 3] * (1 - ss(np.abs(x), .46, .5)) * np.where(x < -b, 0, 1); c = a[..., :3] / np.maximum(a[..., 3:], 1e-4) * l[..., None]; ln = np.maximum(1 - ss(np.abs(x + b), .0, .022), 1 - ss(np.abs(x - b), .0, .022)); c = c * (1 - .85 * ln)[..., None]; over_ = (np.abs(x) <= b + .012); al = np.where(over_, a[..., 3], a[..., 3] * sh); c = np.where(over_[..., None], c, .02); keep_flat("hall_runner_fold", np.dstack([np.clip(c, 0, 1) * al[..., None], al]).astype(np.float32), "floor")
def doormat(n):
    """in the colour and with the shape of its cord"""
    w, h = 1.7, 1.0; m = "mat_" + n; X, Y = w / 2 - .17, h / 2 - .17; g = [box((w - .12, h - .12, .05), "coir", .02, .02, 3, n=11)] + [box((2 * X + .075, .075, .03), m, .01, .008, 4, .6).x((0, s_ * Y, .07)) for s_ in (-1, 1)] + [box((.075, 2 * Y, .03), m, .01, .008, 5, .6).x((s_ * X, 0, .07)) for s_ in (-1, 1)]; sg = sign_of(n, 2.1).x((0, 0, .16), (-90, 0, 0))
    q = np.random.RandomState(3); g += [tube([(s_ * (w / 2 - .06), y, .01), (s_ * (w / 2 - .005 - q.uniform(0, .03)), y + q.uniform(-.01, .01), .0)], .010, "coir", 5, 1, .5) for s_ in (-1, 1) for y in np.linspace(-h / 2 + .10, h / 2 - .10, 17)]; laid("hall_mat_" + n, g + [sg], w, h)
mat("coir", "#8d7350", "#685238", ns=11, var=.8, hatch=.5, crack=0)
for n_ in DOORMAT: P["hall_mat_" + n_] = lambda n=n_: doormat(n)
def wet(name, seed, col, edge, w=1.8, shine=.5):
    canvas(round(w * U), round(w * U)); x, y = (XX_() - kit.W / 2) / U, (YY_() - kit.H / 2) / U; d = np.hypot(x, y) / (w * .36) + .62 * (noise2(x * 1.7 + seed, y * 1.7) - .5) + .22 * (noise2(x * 6, y * 6 + seed) - .5); a = ss(1 - d, 0, .035) * .60; c = np.ones(x.shape + (3,)) * hexc(col); e = ss(.05 - np.abs(d - .985), 0, .03); c = mix(c, hexc(edge), e[..., None]); a = np.maximum(a, e * .75); gl = ss(.05 - np.abs(noise2(x * 1.5 + seed, y * 4.2) - .5), 0, .03) * (d < .80) * shine; c = mix(c, np.array([.80, .86, .88]), gl[..., None]); a = np.maximum(a, gl * .8); keep_flat(name, np.dstack([c * a[..., None], a]).astype(np.float32), "floor")
@piece
def hall_puddle0(): wet("hall_puddle0", 3, "#1c2028", "#120e14")
@piece
def hall_puddle1(): wet("hall_puddle1", 11, "#1c2028", "#120e14", 1.4)
@piece
def hall_tea():
    """where it has landed"""
    wet("hall_tea", 7, "#4a2a1c", "#2a1512", 1.5, .30)
# --- standing
@piece
def side_table(): canvas(420, 620); keep("side_table", over(foot(.34), shot([(lamp_table(), (0, 0), 20)])))
def veiled(name, g, turn, ft, size=(520, 620)):
    canvas(*size); a = np.zeros((kit.H, kit.W, 4), np.float32)
    for x, y, r in ft: a = over(a, foot(r, .40, at=(x, y)))
    keep(name, over(a, shot([(g, (0, 0), turn)])))
CHAIR = lambda x, y: .62 * ss(y, .02, .22) + .20 * ss(np.abs(x), .22, .34) * (1 - ss(y, .02, .22))
@piece
def dust_sheet0():
    """an armchair, probably"""
    veiled("dust_sheet0", draped(.40, .38, .50, CHAIR, 5, .10, 7), 20, ((0, 0, .54),))
@piece
def dust_sheet1():
    """a tall clock. One hears it"""
    veiled("dust_sheet1", draped(.34, .22, 1.62, lambda x, y: .22 * (1 - (x / .34) ** 2), 11, .12, 6), 20, ((0, 0, .46),))
@piece
def dust_sheet2():
    """a birdcage on its stand: round on top. Nothing pointed under a white sheet, ever"""
    veiled("dust_sheet2", draped(.25, .25, .86, lambda x, y: .24 * np.sqrt(np.clip(1 - (x * x + y * y) / .085, 0, 1)), 17, .13, 7), 10, ((0, 0, .46),))
@piece
def hall_sofa(): turns("hall_sofa", draped(1.15, .46, .56, lambda x, y: .36 * ss(y, .08, .26) + .20 * ss(np.abs(x), .86, .98) * (1 - ss(y, .08, .26)), 3, .13, 13), (560, 620), 150, ((-.7, 0, .62), (0, 0, .62), (.7, 0, .62)))
def bed(shut=False):
    """four posts, a roof, a bed three tiles by four for one lord and nobody in it. The foot looks forward"""
    w, l, h = 2.6, 3.5, 2.10; g = [box((w, l, .30), "wood2", .03, .02, 1, n=9).x((0, 0, .34)), box((w - .12, l - .16, .22), "ticking", .07, .02, 2, n=9).x((0, 0, .58)), box((w + .10, .12, .52), "wood", .03, .02, 3, n=9).x((0, -l / 2, .44)), box((w + .04, .12, 1.35), "wood", .03, .02, 4, n=9).x((0, l / 2, .85)), box((w - .5, .06, .62), "wood2", .02, .01, 5).x((0, l / 2 - .07, 1.05))]
    g.append(sheet(lambda a, b: ((a - .5) * (w + .22), -l / 2 + .10 + b * l * .66, .74 + .045 * np.sin(a * 9 + b * 5) * np.sin(b * 11 + 1) - .34 * (2 * np.abs(a - .5)) ** 14), "quilt", 40, 26, .05, .9, back="linen")); g += [sheet(lambda a, b: ((a - .5) * (w + .18), l * .16 + b * .30, .785 + .02 * np.sin(a * 13) - .30 * (2 * np.abs(a - .5)) ** 14), "linen", 30, 6, .04, .8)] + [ball((.46, .27, .15), "linen", 22, 14, .06, k).x((s * .60, l / 2 - .45, .82), (14, 0, s * 4)) for k, s in enumerate((-1, 1))]
    for sx in (-1, 1):
        for sy in (-1, 1): g += [lathe([(.10, 0), (.10, .55), (.07, .62), (.085, .75), (.06, .90), (.052, 1.7), (.075, 1.85), (.055, 1.95), (.06, h)], "wood", 16, .01, 3, 1).x((sx * (w / 2 - .04), sy * (l / 2 - .02), 0)), ball((.09, .09, .12), "brassd", 12, 9, 0).x((sx * (w / 2 - .04), sy * (l / 2 - .02), h + .20))]
    g += [box((w + .16, .14, .15), "wood2", .03, .02, 7 + s, n=9).x((0, s * l / 2, h + .04)) for s in (-1, 1)] + [box((.14, l + .10, .15), "wood2", .03, .02, 9 + s, n=9).x((s * w / 2, 0, h + .04)) for s in (-1, 1)]     # its roof went to the moths: so one sees who is in it
    g += [sheet(lambda a, b: (-w / 2 + a * (.95 - .35 * b + .06 * np.sin(b * 23)), l / 2 - b * .85, h + .09 - .16 * np.sin(a * 2.6) * np.sin(b * 2.8)), "curt", 20, 20, .02, .9), sheet(lambda a, b: (w / 2 - a * (.60 - .40 * b + .05 * np.sin(b * 19)), -l / 2 + b * .9, h + .09 - .10 * np.sin(a * 2.6)), "curt", 16, 18, .02, .9)]
    for s in (-1, 1):                              # a frill round the roof, and the curtains gathered at the posts
        g += [sheet(lambda a, b, s=s: ((a - .5) * (w + .20), s * (l / 2 + .09) + .02 * np.sin(a * 60) * b, h - .02 - b * (.22 + .045 * np.cos(a * 50))), "curt", 60, 4, .02, .8), sheet(lambda a, b, s=s: (s * (w / 2 + .10) + .02 * np.sin(a * 80) * b, (a - .5) * (l + .18), h - .02 - b * (.22 + .045 * np.cos(a * 66))), "curt", 76, 4, .02, .8)]
        for sy in (-1, 1):
            if not shut: x0, y0 = s * (w / 2 - .02), sy * (l / 2 - .26); g += [lathe([(.17, .50), (.13, .80), (.075, 1.12), (.13, 1.36), (.18, 1.75), (.20, h - .06)], "curt", 22, .10, 5 + s + 2 * sy, 3).x((x0, y0, 0)), lathe([(.085, 1.08), (.10, 1.10), (.10, 1.15), (.085, 1.17)], "gold", 16, .02, 1, 1).x((x0, y0, 0))]
    for (sx, sy), n in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), CORD):
        x0, y0 = sx * (w / 2 + .10), sy * (l / 2 + .10); mat("tassel_", CORD[n][0], CORD[n][1], ns=8, hatch=.4); m = "cord_" + n; g += [tube([(x0, y0, h - .1), (x0 + .02, y0, 1.6), (x0, y0, 1.12)], .030, m, 8, 5, .7), ball((.06,) * 3, m, 10, 8, 0).x((x0, y0, 1.10)), lathe([(.095, .82), (.075, .98), (.04, 1.07), (0, 1.08)], m, 14, .04, 1, 2).x((x0, y0, 0))]
    return gsum(g)
@piece
def bed_():
    """its own four sides: 0, 2, 4, 6 with the walls, 1, 3, 5, 7 when the view stands at an angle"""
    f = [(x, y, .62) for x in (-.8, 0, .8) for y in (-1.3, -.45, .45, 1.3)]; turns("bed", bed(), (900, 1000), 200, f)
@piece
def hall_linen():
    """washing on a line; one looks through under it"""
    g = [shapes.post(1.55, .06, 3 + s, "wood").x((s * 1.25, 0, 0)) for s in (-1, 1)] + [tube([(-1.25, 0, 1.46), (0, 0, 1.36), (1.25, 0, 1.46)], .015, "rope", 6, 6)]
    for k, (x, w, h, m) in enumerate(((-.68, .92, .92, "linen"), (.22, .62, .70, "ticking"), (.86, .46, .84, "linen"))): g += [sheet(lambda a, b, x=x, w=w, h=h, k=k: (x + (a - .5) * w * (1 - .03 * b), .05 * np.sin(a * 11 + k) * b + .06 * np.sin(b * 2.5 + k), 1.375 + .05 * (2 * (x + (a - .5) * w) / 2.5) ** 2 - h * b - .02 * np.sin(a * 9 + k) * b), m, 24, 12, .02, .9)] + [box((.03, .05, .09), "wood", .006, 0, 1, .6).x((x + s * w * .42, 0, 1.40)) for s in (-1, 1)]
    turns("hall_linen", gsum(g), (560, 620), 150, ((-.7, 0, .5), (.1, 0, .5), (.8, 0, .4)))
@piece
def hall_pail(): keep("hall_pail", over(foot(.25), shot([(pail(), (0, 0), 30)])))
@piece
def hall_candle(): keep("hall_candle", over(foot(.14, .35), shot([(candle(.18), (0, 0), 0)])))
@piece
def hall_bin():
    """for the rubbish, and for undertakers"""
    g = [lathe([(.27, 0), (.33, .72), (.35, .73), (.35, .77), (.30, .77), (.27, .60), (0, .56)], "iron", 26, .015, 3, 2)] + [lathe([(.285 + .02 * k, .18 + .22 * k), (.31 + .02 * k, .19 + .22 * k), (.31 + .02 * k, .23 + .22 * k), (.29 + .02 * k, .24 + .22 * k)], "rust", 26, .01, k, 1, .6) for k in range(3)] + [ball((.13, .11, .09), "paper", 7, 5, .25, 3, .9, p=.7).x((-.08, .03, .74)), ball((.11, .12, .10), "linen", 9, 6, .2, 4).x((.12, -.06, .72)), tube([(.02, .12, .66), (.06, .16, .98)], [.022, .018], "bone", 8, 1), ball((.035, .03, .03), "bone", 9, 6, .05).x((.045, .165, 1.0)), ball((.035, .03, .03), "bone", 9, 6, .05).x((.085, .155, .99)), lathe([(0, 0), (.36, 0), (.37, .02), (.30, .07), (.07, .10), (.07, .13), (0, .13)], "iron", 26, .015, 5, 1).x((.46, -.10, .32), (0, 74, -14))]; keep("hall_bin", over(foot(.42), shot([(gsum(g), (0, 0), 30)])))
def tray(lid=True): return [lathe([(0, 0), (.30, 0), (.36, .03), (.37, .05), (.31, .035), (0, .025)], "silver", 34, .008, 1, 1)] + ([lathe([(.25, .03), (.25, .07), (.23, .17), (.15, .25), (.04, .285), (.03, .31), (0, .31)], "silver", 30, .006, 2, 1), ball((.04,) * 3, "brassd", 10, 7, 0).x((0, 0, .335))] if lid else [])
def cup(k=1.): return gsum([lathe([(0, 0), (.13, .0), (.17, .02), (.10, .02), (0, .015)], "china", 26, .005, 1, 1), lathe([(.05, .02), (.09, .05), (.115, .13), (.105, .13), (.085, .10), (0, .10)], "china", 24, .005, 2, 1), lathe([(0, .108), (.098, .108)], "teamm" if False else "teamx", 20, 0, 1, 0), tube([(.10, 0, .11), (.16, 0, .10), (.15, 0, .05), (.09, 0, .045)], .014, "china", 7, 3, .7)]).x(sc=k)
mat("teamx", "#7a4a2c", "#5a3422", ns=4, gloss=.5, hatch=0)
def pot(): return gsum([lathe([(.10, 0), (.17, .04), (.20, .12), (.17, .21), (.09, .25), (0, .27)], "china", 26, .01, 3, 2), ball((.03,) * 3, "china", 9, 6, 0).x((0, 0, .29)), tube([(.17, 0, .09), (.27, 0, .12), (.31, 0, .23)], [.045, .032, .024], "china", 9, 3), tube([(-.17, 0, .19), (-.28, 0, .18), (-.27, 0, .07), (-.17, 0, .07)], .020, "china", 8, 4), tube([(.20 * math.cos(a), .20 * math.sin(a), .125) for a in np.linspace(0, 6.2832, 25)[:-1]], .010, "cord_red", 5, 1, .5, closed=True)])
@piece
def hall_tray():
    """his supper. It has been going round the house for forty years"""
    canvas(300, 300); keep("hall_tray", over(foot(.38, .36, 30), shot([(gsum(tray()), (0, 0), 30)], 30)), 30)
@piece
def hall_tea_tray(): canvas(320, 340); keep("hall_tea_tray", over(foot(.40, .36, 30), shot([(gsum(tray(False) + [pot().x((-.08, .05, .03), (0, 0, 20), .88), cup(.85).x((.17, -.14, .03))]), (0, 0), 30)], 30)), 30)
@piece
def hall_cup(): aloft("hall_cup", cup(1.15), 30, (240, 520))
@piece
def hall_stove():
    """the kitchen range. Somebody has kept it in"""
    g = [box((1.5, .72, .82), "stovem", .025, .012, 1, n=9).x((0, 0, .43)), box((1.62, .82, .07), "iron", .02, .012, 2, n=9).x((0, 0, .87)), box((1.62, .10, .40), "stovem", .02, .012, 3).x((0, .34, 1.08)), lathe([(.13, 0), (.13, .85), (.16, .86), (.16, .92), (0, .92)], "stovem", 18, .015, 4, 3).x((.50, .22, .88))]
    for x, w, m in ((-.42, .50, "iron"), (.20, .46, "iron")): g += [box((w, .04, .42), m, .015, .01, 5).x((x, -.37, .46)), box((w * .5, .03, .03), "brassd", .008, 0, 6, .7).x((x, -.41, .62))]
    g += [box((.30, .02, .10), "ember", .004, 0, 7, .5).x((.20, -.392, .40)), box((.22, .03, .30), "iron", .012, .01, 8).x((.60, -.37, .50))] + [box((.02, .03, .11), "iron", .003, 0, 9, .5).x((.09 + .055 * k, -.40, .40)) for k in range(5)]; g += [lathe([(0, 0), (.21, 0), (.23, .03), (.22, .26), (.24, .27), (.20, .27), (.19, .22), (0, .20)], "copper", 26, .012, 3, 2).x((-.42, -.05, .91)), lathe([(0, 0), (.15, .0), (.17, .08), (.10, .17), (.05, .19), (.04, .22), (0, .22)], "stovem", 22, .012, 3, 2).x((.16, -.06, .91)), tube([(.31, -.06, .98), (.41, -.06, 1.02), (.44, -.06, 1.10)], [.034, .024, .018], "stovem", 8, 3), tube([(.04, -.06, 1.06), (.16, -.06, 1.24), (.28, -.06, 1.06)], .014, "coprd", 7, 4)]
    turns("hall_stove", gsum(g), (560, 700), 170, ((-.45, 0, .52), (.45, 0, .52)))
def table(w, d, h=.78): return [box((w, d, .07), "wood", .02, .02, 2, n=11).x((0, 0, h)), box((w - .16, d - .14, .10), "wood2", .01, .01, 3, n=9).x((0, 0, h - .08))] + [lathe([(.05, 0), (.045, .08), (.065, .30), (.04, .42), (.06, .62), (.06, h - .04)], "wood2", 12, .015, 4, 1).x((sx * (w / 2 - .13), sy * (d / 2 - .12), 0)) for sx in (-1, 1) for sy in (-1, 1)]
@piece
def hall_table(): g = table(1.7, .85) + [box((.52, .32, .05), "plank", .01, .01, 5).x((-.40, .05, .84), (0, 0, 12)), ball((.13, .11, .10), "bread", 14, 10, .06, 2).x((-.36, .08, .92)), box((.30, .015, .06), "silver", .004, 0, 6, .7).x((-.12, -.16, .83), (90, 0, 30)), lathe([(0, 0), (.12, 0), (.20, .11), (.21, .12), (.19, .12), (.11, .03), (0, .03)], "china", 24, .01, 2, 1).x((.34, .06, .82)), ball((.07, .06, .06), "turnip", 12, 8, .05, 2).x((.31, .06, .92)), ball((.06, .06, .055), "turnip", 12, 8, .05, 3).x((.40, .02, .92))]; turns("hall_table", gsum(g), (560, 560), 130, ((-.5, 0, .55), (.5, 0, .55)))
mat("plate", "#8f98a6", "#5d6a80", ns=8, gloss=.5, hatch=.2); mat("bread", "#a8763f", "#7c522e", ns=6); mat("turnip", "#b08aa0", "#d5cbb0", ns=3, var=.9)
@piece
def hall_table_eleven():
    """laid for eleven. The twelfth has always been late"""
    w, d = 4.2, 1.15; g = table(w, d, .74) + [sheet(lambda a, b: ((a - .5) * (w + .20), (b - .5) * (d + .30), .862 - .30 * (2 * np.abs(b - .5)) ** 12 - .22 * (2 * np.abs(a - .5)) ** 40 + .006 * np.sin(a * 40)), "linen", 60, 24, .015, .9)]
    seats = [(x, s) for s in (-1, 1) for x in (-1.6, -.8, 0, .8, 1.6)] + [(None, 1)]
    for k, (x, s) in enumerate(seats): px, py = (x, s * .36) if x is not None else (w / 2 - .22, 0); g += [lathe([(0, 0), (.09, 0), (.14, .015), (.145, .022), (.09, .012), (0, .012)], "plate", 22, .004, k, 1).x((px, py, .880), (0, 0, 0), 1.12), lathe([(.035, 0), (.012, .01), (.012, .07), (.04, .10), (.036, .15), (0, .10)], "silver", 12, .005, k, 1).x((px + .19, py - .02 * s, .875))]
    for x in (-1.0, 1.0): g += [candle(.16).x((x, 0, .875))]
    g += [gsum(tray()).x((0, 0, .875), (0, 0, 0), .85)]; turns("hall_table_eleven", gsum(g), (800, 760), 170, tuple((x, 0, .75) for x in (-1.6, -.8, 0, .8, 1.6)))
@piece
def hall_chair():
    g = [box((.44, .42, .05), "wood", .015, .012, 1).x((0, 0, .46)), box((.38, .36, .05), "quilt", .02, .01, 2, .8).x((0, 0, .50))] + [tube([(sx * .19, sy * .18, .46), (sx * .20, sy * .20, 0)], [.030, .022], "wood2", 8, 2) for sx in (-1, 1) for sy in (-1, 1)] + [tube([(sx * .19, .19, .46), (sx * .18, .24, 1.08)], [.030, .024], "wood2", 8, 3) for sx in (-1, 1)] + [box((.42, .04, .10), "wood", .015, .012, 5).x((0, .235, 1.04), (-5, 0, 0)), box((.12, .025, .44), "wood", .01, .01, 6).x((0, .215, .78), (-5, 0, 0))]; turns("hall_chair", gsum(g), (300, 480), 110, ((0, 0, .32),))
@piece
def hall_trunk():
    g = [box((1.0, .56, .42), "leather", .025, .015, 1, n=9).x((0, 0, .23)), lathe([(0, -.50), (.28, -.50), (.28, .50), (0, .50)], "leather", 20, .01, 2, 6).x(m=M((0, 0, .44)) @ M((0, 0, 0), (0, 90, 0), (.72, 1, 1)))] + [box((.09, .60, .46), "wood", .012, .01, k + 3).x((x, 0, .23)) for k, x in enumerate((-.33, .33))] + [box((.14, .03, .16), "brassd", .01, .005, 6).x((0, -.29, .42)), tube([(-.5, -.10, .30), (-.56, 0, .26), (-.5, .10, .30)], .02, "wood2", 7, 3)]; veiled("hall_trunk", gsum(g), 15, ((-.3, .1, .42), (.25, -.05, .42)))
@piece
def hall_horse():
    """from the nursery. It rocks when nobody is looking"""
    y = .10; g = [tube([(-.62, s * .17, .20), (-.35, s * .17, .06), (0, s * .17, .02), (.35, s * .17, .06), (.62, s * .17, .20)], .035, "coat1", 9, 5, flat=.7) for s in (-1, 1)] + [box((.05, .38, .04), "wood2", .01, .01, 2).x((x, 0, .10)) for x in (-.40, .40)] + [tube([(sx * .22, s * .10, .52), (sx * .38, s * .15, .10)], [.055, .036], "horsem", 9, 3) for sx in (-1, 1) for s in (-1, 1)] + [ball((.36, .17, .17), "horsem", 24, 16, .02, 3).x((0, 0, .60)), tube([(.24, 0, .66), (.38, 0, .86), (.44, 0, .98)], [.14, .10, .08], "horsem", 14, 5), ball((.19, .085, .09), "horsem", 18, 12, .02, 4).x((.53, 0, .97), (0, 24, 0)), box((.26, .36, .035), "quilt", .02, .02, 4).x((-.02, 0, .78)), tube([(-.34, 0, .64), (-.47, 0, .56), (-.46, 0, .36)], [.035, .06, .02], "manem", 8, 5)] + [tube([(.28 + .035 * k, 0, .80 + .055 * k), (.21 + .035 * k, .03 * (-1) ** k, .80 + .055 * k)], [.035, .015], "manem", 7, 2) for k in range(6)] + [lathe([(0, 0), (.028, 0), (.028, .012), (0, .015)], "dark", 12, 0, 0, 1).x((.50, s * -.083, 1.00), (90 * s, 0, 0)) for s in (1, -1)] + [tube([(.42, s * .05, 1.05), (.40, s * .06, 1.13)], [.028, .008], "horsem", 7, 2) for s in (-1, 1)]; veiled("hall_horse", gsum(g), 20, ((-.2, .1, .40), (.2, -.05, .40)))
mat("horsem", "#b3a78e", "#857a72", ns=4, var=.6); mat("manem", "#5a4038", "#3c2a2c", ns=8, hatch=.5)
@piece
def coat_stand():
    """in the hall, with what the guests left"""
    g = [lathe([(0, 0), (.30, 0), (.31, .04), (.12, .09), (.06, .16), (.045, .4), (.05, .9), (.042, 1.75), (.07, 1.80), (.05, 1.88), (0, 1.92)], "wood", 22, .01, 4, 1)]
    for k in range(3): t = math.radians(40 + 120 * k); c, s = math.cos(t), math.sin(t); g.append(tube([(.05 * c, .05 * s, 1.62), (.20 * c, .20 * s, 1.62), (.25 * c, .25 * s, 1.74)], .022, "wood", 7, 4, .7))
    g += [coat("coat2", "coat3", 3, 1.02).x((-.17, -.10, 1.66), (0, 0, -28), 1.05), coat("coat0", "coat1", 5, .92).x((.20, -.02, 1.64), (0, 0, 52), 1.05)]
    g += [lathe([(.17, 0), (.16, .015), (.10, .02), (.095, .10), (.07, .16), (0, .17)], "nightc", 22, .01, 2, 1).x((-.03, .02, 1.86), (0, 12, 0)), tube([(.27, -.26, .03), (.23, -.20, .55), (.20, -.14, .98)], [.012, .055, .018], "nightc", 9, 5, .9), tube([(.20, -.14, .98), (.19, -.13, 1.08), (.24, -.16, 1.13), (.28, -.18, 1.07)], .018, "wood2", 7, 5, .7)]
    veiled("coat_stand", gsum(g), 45, ((0, 0, .32),))
def cord(pulled):
    """for the night: dark, with a moon. Pulled, it hangs lower and has swung aside"""
    z, x = (-.26, .10) if pulled else (0, 0); a = np.linspace(-2.2, 2.2, 19)
    return [ball((.045,) * 3, "brass", 10, 7, 0).x((0, .02, 1.33)), tube([(0, 0, 1.32), (.015 + x * .3, -.01, 1.05 + z * .4), (-.012 + x * .7, 0, .75 + z * .8), (x, 0, .42 + z)], .028, "nightc", 8, 6, .7), ball((.055,) * 3, "nightc", 10, 8, 0).x((x, 0, .40 + z)), lathe([(.095, .10), (.078, .25), (.042, .34), (0, .35)], "nightc", 14, .04, 1, 2).x((x, 0, z)), tube([(x * .6 - .01 + .10 * math.cos(t), -.06, .74 + z * .8 + .10 * math.sin(t)) for t in a], [max(.004, .040 * math.cos(t / 2.2 * 1.45)) for t in a], "moonm", 9, 1, .8, flat=.5)]
@piece
def night_cord(): walled("night_cord", cord(False), .46, 1.42, .74)
@piece
def night_cord_pulled(): walled("night_cord_pulled", [g.x((0, 0, .20)) for g in cord(True)], .46, 1.60, .56)
# --- up and down
@piece
def hall_stairs():
    """the great stairs with their carpet, straight from above: up is where it is light (the upper edge of the picture)"""
    n, w, h = 12, 3., 4.; g = [(box((w, h, .04), "dark", .01, 0, 1).x((0, 0, -.06)), (0, 0), 0)]
    for k in range(n):
        z = .10 * k; y = -h / 2 + h / n * (k + .5); g += [(aged(box((w - .16, h / n * 1.04, .06), "wood", .015, .012, k, n=9), k).x((0, y, z)), (0, 0), 0), (aged(box((1.56, h / n * 1.02, .03), "curt", .012, .004, k + 20, n=9), k + 40).x((0, y, z + .045)), (0, 0), 0)] + [(box((.07, h / n * 1.02, .034), "cord_gold", .006, .003, k, n=5).x((s * .69, y, z + .066)), (0, 0), 0) for s in (-1, 1)] + [(tube([(-.86, y + h / n * .46, z + .07), (.86, y + h / n * .46, z + .07)], .016, "brass", 7, 1, .6), (0, 0), 0)]
    for s in (-1, 1): g += [(box((.17, h, .12), "wood2", .02, .015, 3 + s, n=9).x((s * (w / 2 - .09), 0, .10 * n)), (0, 0), 0)] + [(ball((.13,) * 3, "brass", 14, 10, .01).x((s * (w / 2 - .14), y_, .10 * n + .15)), (0, 0), 0) for y_ in (-h / 2 + .14, h / 2 - .14)]
    a = plane(g, "floor", 3, 4); H_ = a.shape[0]; y = np.arange(H_) / H_; st = (y * n) % 1; a[..., :3] *= ((1.10 - .52 * y) * (1 - .50 * ss(.26 - st, 0, .24)))[:, None, None]; keep_flat("hall_stairs", a, "floor")
def rail(m, m2, turned):
    """one tile of it, straight from the front; goes on into the next. One looks through"""
    g = [box((1.2, .12, .09), m, .02, .008, 1, n=9).x((0, 0, .86)), box((1.2, .10, .07), m2, .015, .008, 2, n=9).x((0, 0, .07))]
    for k in range(4 if turned else 2):
        x = (k + .5) / 4 - .5 if turned else k * .5 - .25
        g.append(lathe([(.030, .10), (.034, .20), (.060, .30), (.062, .38), (.030, .50), (.026, .58), (.044, .66), (.028, .72), (.030, .84)], m, 14, .004, k, 1).x((x, 0, 0)) if turned else box((.10, .09, .76), m, .012, .02, k, n=7).x((x, 0, .45), (0, 2 - 4 * (k % 2), 0)))
    return g if turned else g + [box((1.2, .05, .10), m2, .012, .015, 7, n=9).x((0, -.03, .48))]
@piece
def hall_rail(): walled("hall_rail", rail("wood", "wood2", True), 1, .96, 0)
@piece
def hall_rail_post(): walled("hall_rail_post", [box((.17, .17, 1.0), "wood", .02, .008, 3, n=9).x((0, 0, .50)), box((.23, .22, .07), "wood2", .015, .006, 4, n=7).x((0, 0, 1.02)), ball((.10,) * 3, "brass", 14, 10, .01).x((0, 0, 1.15))], .30, 1.30, 0)
@piece
def weigh_rail(): walled("weigh_rail", rail("plank", "wood", False), 1, .96, 0)
@piece
def hall_night_cord():
    """black, with a moon on it: two of them open the Bedroom"""
    g = [lathe([(0, 0), (.22, 0), (.24, .03), (.18, .07), (.05, .10), (.035, .2), (.03, 1.45), (.05, 1.47), (.04, 1.52), (0, 1.55)], "brass", 22, .01, 3, 1), tube([(0, 0, 1.46), (.14, 0, 1.54), (.26, 0, 1.45)], .022, "brass", 8, 4), tube([(.26, 0, 1.44), (.27, 0, 1.1), (.25, 0, .82)], .032, "nightc", 9, 6), ball((.06,) * 3, "nightc", 12, 8, 0).x((.25, 0, .80)), lathe([(.10, .50), (.08, .66), (.045, .77), (0, .78)], "nightc", 16, .04, 1, 2).x((.25, 0, 0))]
    a = np.linspace(-2.2, 2.2, 19); g.append(tube([(.25 - .01 + .085 * math.cos(t), -.06, 1.12 + .085 * math.sin(t)) for t in a], [max(.004, .034 * math.cos(t / 2.2 * 1.45)) for t in a], "moonm", 9, 1, .8, flat=.5)); veiled("hall_night_cord", gsum(g), 45, ((0, 0, .28),))
@piece
def relic_perkins():
    """the last servant: an empty coat, folded over one arm it does not have, and a brush for the mulch"""
    q = coat("coat0", "coat1", 3, .60).x((0, 0, 1.06), (0, 0, 0), 1.0); g = [q, tube([(-.18, -.10, .46), (-.24, -.24, .40)], [.055, .05], "coat0", 10, 3), ball((.055, .05, .045), "china", 12, 8, .03).x((-.25, -.27, .39)), tube([(-.25, -.30, .62), (-.25, -.29, .22)], .018, "wood", 7, 1), lathe([(.05, .0), (.10, .02), (.12, .16), (.05, .20), (0, .20)], "broom", 14, .06, 2, 2).x((-.25, -.29, .03)), tube([(-.10, -.07, 1.04), (0, -.10, 1.10), (.10, -.07, 1.04)], .03, "linen", 9, 4), ball((.05, .03, .035), "dark", 10, 7, .03).x((0, -.14, .99))]; canvas(420, 420); keep("relic_perkins", over(foot(.27, .40, 90), shot([(gsum(g).x((0, 0, -.10)), (0, 0), 45)], 90)), 90)
mat("broom", "#b39454", "#80683c", ns=12, hatch=.6)
def pile(seed, n, front=False):
    """a mountain of old furniture, the way out of the crypt"""
    r = np.random.RandomState(seed); g = [box((.95, .55, 1.65), "wood2", .03, .02, 1, n=9).x((-1.28, .05, .78), (0, -4, 8)), box((.80, .04, 1.30), "wood", .02, .01, 2).x((-1.32, -.25, .80), (0, -4, 8)), box((1.0, .6, .50), "leather", .03, .02, 3).x((1.38, -.12, .25), (0, 0, -9)), box((.75, .50, .36), "wood", .02, .02, 4).x((1.34, -.08, .68), (0, 3, 14)), box((1.5, .5, .12), "wood", .02, .02, 5, n=9).x((.1, .35, 1.95), (0, 7, 4))]
    g += [tube([(1.55 + .2 * s, -.05, .86), (1.50 + .25 * s, -.02, 1.32)], .030, "wood2", 7, 2) for s in (-1, 1)] + [box((.55, .06, .42), "wood", .02, .02, 6).x((1.52, .02, 1.38), (0, 6, 0))]
    # a chair with its legs in the air, a clock, a lampshade, a birdcage, a mattress over the top
    g += [box((.46, .44, .05), "quilt", .02, .01, 7).x((-1.18, .1, 1.72), (8, 0, 20))] + [tube([(-1.18 + sx * .18, .1 + sy * .17, 1.74), (-1.18 + sx * .22, .1 + sy * .20, 2.20)], [.03, .02], "wood2", 7, 2) for sx in (-1, 1) for sy in (-1, 1)] + [box((2.0, .9, .20), "ticking", .08, .03, 8, n=13).x((-.1, .75, 2.12), (0, -5, 3)), lathe([(.26, 0), (.27, .02), (.14, .30), (.13, .30)], "shade", 24, .01, 3, 1).x((.92, .10, 2.02), (0, 14, 0)), box((.42, .30, 1.0), "wood", .025, .015, 9, n=9).x((.95, .35, 1.55), (0, 9, -6)), lathe([(0, 0), (.15, 0), (.15, .02), (0, .025)], "bone", 24, .01, 1, 1).x((1.00, .185, 1.82), (90, 0, -6))] + [lathe([(.075, 0), (.075, .9), (.10, .91), (.10, .96), (.05, .96)], "stovem", 14, .02, 4, 3).x((-.62, .85, 2.15), (0, -6, 0))]
    # what one sees from behind: a wardrobe that carries the mattress, sheets over an armchair and a chest, a rolled carpet
    g += [box((1.75, .74, 1.98), "wood", .03, .02, 11, n=9).x((-.10, .72, .99), (0, 0, 3)), box((1.95, .90, .10), "wood2", .02, .02, 12, n=9).x((-.10, .72, 1.95), (0, 0, 3))] + [box((.10, .05, 1.80), "wood2", .012, .01, 13 + k).x((-.10 + x, 1.10 + x * .05, .95), (0, 0, 3)) for k, x in enumerate((-.80, -.01, .78))] + [box((1.70, .05, .11), "wood2", .012, .01, 16 + k, n=9).x((-.10, 1.11, z), (0, 0, 3)) for k, z in enumerate((.10, 1.0))]
    g += [draped(.46, .44, .56, lambda x, y: .42 * ss(y, .06, .26) + .16 * ss(np.abs(x), .28, .40) * (1 - ss(y, .06, .26)), 5, .10, 9).x((1.28, .82, 0), (0, 0, 152)), draped(.48, .38, .72, None, 9, .10, 9).x((-1.36, .86, 0), (0, 0, 12))]
    g += [lathe([(0, 0), (.150, 0), (.156, .02), (.160, 1.0), (.156, 1.94), (.150, 1.96), (0, 1.96)], "mat_red", 24, .012, 6, 1).x((-.98, 1.55, .152), (0, 90, 0))] + [tube([(s * .99, 1.55 + r_ * math.cos(a), .15 + r_ * math.sin(a)) for a, r_ in zip(np.linspace(0, 14, 40), np.linspace(.125, .02, 40))], .013, "cord_gold", 5, 1, .3) for s in (-1, 1)] + [lathe([(.158, -.03), (.170, -.025), (.170, .025), (.158, .03)], "rope", 18, .01, 3, 1).x((x, 1.55, .152), (0, 90, 0)) for x in (-.55, .58)]
    return g
def board_with(text, w, h, size, name):
    """a small painted board; it looks to -y"""
    im = Image.new("RGBA", (int(420 * w / .72), int(90 * h / .155)), (200, 176, 126, 255)); W_, H_ = im.size; d = ImageDraw.Draw(im); d.rectangle([5, 5, W_ - 6, H_ - 6], outline=PEN, width=6); d.text((W_ / 2, H_ / 2 + 1), text, font=fnt("headline", size), fill=PEN, anchor="mm"); wall_tex(name, np.asarray(im, np.float32)[::-1] / 255); return flat_on_wall(w, h, name, .02)
@piece
def door_hall():
    """outside: the front door of the house, in its mountain of furniture. Beside it a lamp, before it the mat"""
    g = pile(4, 0); dr = door(0, 1.16, 1.70); g += [dr.x((0, -.62, 0)), box((1.7, .5, 1.95), "wood2", .02, .02, 12, n=9).x((0, -.30, .97)), box((1.9, .75, .10), "wood", .02, .02, 13, n=9).x((0, -.75, .05)), box((.95, .50, .04), "coir", .015, .015, 14, n=9).x((0, -1.20, .02)), bell_on_spring().x((.0, -.70, 2.08))]; g += [board_with("TRADESMEN", .72, .155, 50, "trade").x((.0, -.76, 1.40), (0, -3, 0)), board_with("ROUND THE FRONT", 1.34, .25, 74, "tradeb").x((-.12, 1.20, 1.36), (0, 4, 183)), lamp_table().x((-1.05, -.95, 0), (0, 0, 20), .92)]
    turns("door_hall", gsum(g), (900, 900), 200, [(x, y, 1.0) for x, y in ((-1.2, 0), (-.5, -.2), (.4, -.1), (1.2, .1), (0, .6), (.8, .7), (-.8, .8), (0, -.7))], .30, plain=1); padlock("door_hall", 0, -.70, .85, 1)
    for t in ("", *("_%d" % k for k in range(8))): also("door_dampley_hall" + t, "door_hall" + t)      # the name view.gd asks for: "door_" and where it leads
# --- his lordship's things
mat("slip", "#5a6b52", "#3e4c3d", ns=6, hatch=.4); mat("slipf", "#cdbf9d", "#9b8d74", ns=9, hatch=.4)
def slipper(): return gsum([sheet(lambda a, b: (-.20 + .42 * a, (b - .5) * (.15 + .05 * np.sin(a * 3.1)), .015 + 0 * a), "leather", 14, 6, .03, 1.), ball((.13, .095, .085), "slip", 18, 12, .02, 1).x((.12, 0, .06)), tube([(.02, -.09, .07), (.0, -.05, .135), (.0, .05, .135), (.02, .09, .07)], .030, "slipf", 8, 4, .8), sheet(lambda a, b: (-.17 + .16 * a, (b - .5) * .12, .035 + 0 * a), "slipf", 5, 4, .01, .6), ball((.035,) * 3, "gold", 9, 7, .08).x((.17, 0, .145))])
@piece
def hall_slipper():
    """in the air: turn it as it flies"""
    aloft("hall_slipper", slipper().x(sc=1.15), 0, (260, 520))
@piece
def hall_slippers(): canvas(300, 300); keep("hall_slippers", over(foot(.26, .35, 30), shot([(slipper().x((0, .13, 0), (0, 0, 4)), (0, 0), -45), (slipper().x((.03, -.13, 0), (0, 0, -7)), (0, 0), -45)], 30)), 30)
def warming_pan(open_=0): 
    g = [lathe([(0, 0), (.21, .0), (.25, .04), (.255, .09), (.24, .09), (0, .08)], "copper", 34, .008, 1, 1), tube([(-.24, 0, .08), (-.9, 0, .11), (-1.45, 0, .13)], [.030, .026, .034], "wood", 9, 1)]; lid = gsum([lathe([(.262, 0), (.265, .02), (.20, .055), (0, .07)], "copper", 34, .008, 2, 1)] + [ball((.022, .022, .012), "ember", 8, 5, 0, ink=.5).x((r_ * math.cos(a), r_ * math.sin(a), .062 - r_ * .06)) for r_, n in ((.17, 10), (.09, 5)) for a in np.linspace(0, 6.28, n + 1)[:-1]]); return g + ([lid.x((0, 0, .09))] if not open_ else [lathe([(0, 0), (.21, 0), (.2, .03), (0, .06)], "ember", 24, .08, 3, 1).x((0, 0, .07))])
@piece
def hall_pan_lid(): canvas(260, 260); g = lathe([(.262, 0), (.265, .02), (.20, .055), (0, .07)], "copper", 34, .008, 2, 1); keep("hall_pan_lid", over(foot(.27, .35, 20), shot([(g, (0, 0), 0)], 20)), 20)
def embers(name, seed):
    canvas(260, 220); r = np.random.RandomState(seed); g = [(ball((r_, r_ * .85, r_ * .8), "ember" if k % 3 else "charm", 8, 6, .2, k, .8, p=.75).x((q * math.cos(a), q * math.sin(a), r_ * .6)), (0, 0), 0) for k, (a, q, r_) in enumerate(zip(r.uniform(0, 6.28, 11), r.uniform(.02, .27, 11), r.uniform(.035, .075, 11)))]; keep(name, over(flat(.40, "#e8763a", seed, .38, .8, up=20), shot(g, 20)), 20)
mat("charm", "#3a2c30", "#221a20", ns=6)
@piece
def hall_embers0(): embers("hall_embers0", 2)
@piece
def hall_embers1(): embers("hall_embers1", 5)
if __name__ == "__main__":
    for n in sys.argv[1:] or P:
        if n == "portrait_dampley": continue
        canvas(520, 620); P[n]()
