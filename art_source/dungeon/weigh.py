"""The pieces of The Weigh House, after research/dungeons/pictures/2_the_weigh_house.png.
    python weigh.py [name ...]     standing ones into pieces.json, flat ones into flats.json
Pieces called _0 to _7 have a front: _0 looks to the lower left, _1 at us, _2 to the lower right, and on by an eighth."""
import pieces
from pieces import *
from pieces import P as _
P = {}
def piece(f): P[f.__name__.rstrip('_')] = f; return f
def dark(w, h, z=-.12): return box((w, h, .02), "dark", .002, 0, 0, 0).x((0, 0, z))
def drawn(name, w, h, draw, m="paper", **k):
    """a small flat thing with writing on it; draw(g, W, H) in a picture of w x h"""
    im = Image.new("RGBA", (w, h), (230, 214, 174, 255)); draw(ImageDraw.Draw(im), w, h); mat(name, "#e6d6ae", tex=np.asarray(im, np.float32)[::-1] / 255, hatch=.1, edge=.15, crack=0, **k); return name
fnt = lambda n, s: ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_%s.ttf" % n), s)
PENC = (40, 24, 28, 255)
# --- on the floor
@piece
def weigh_plate(): keep_flat("weigh_plate", plane([(dark(1.6, 1.6), (0, 0), 0), (plate(1.45), (0, 0), 0)], "floor", 2, 2), "floor")
def sunk(a, r, much=.62, wide=.16):
    """what has gone down lies in the shadow of its frame"""
    h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; x, y = (X + .5 - w / 2) / U, (Y + .5 - h / 2) / U; q = np.maximum(np.abs(x), np.abs(y)) < r; d = np.minimum(x + r, y + r); a = a.copy(); a[..., :3] *= np.where(q, much * (.45 + .55 * ss(d, .02, wide * 1.6)), 1.)[..., None]; return a
@piece
def weigh_plate_down(): keep_flat("weigh_plate_down", sunk(plane([(dark(1.6, 1.6), (0, 0), 0), (plate(1.40, .06), (0, 0), 0)] + [(box((1.80, .17, .09), "rust", .015, .015, a).x(m=M((0, 0, .035), (0, 0, 90 * a)) @ M((0, 1.45 / 2 + .09, 0))), (0, 0), 0) for a in range(4)], "floor", 2, 2), .735), "floor")
@piece
def weigh_grate(): keep_flat("weigh_grate", plane([(dark(1.5, 1.5), (0, 0), 0), (grate(1.5), (0, 0), 0)], "floor", 1.75, 1.75), "floor")
@piece
def weigh_grate_down(): keep_flat("weigh_grate_down", sunk(plane([(dark(1.5, 1.5), (0, 0), 0), (grate(1.5), (0, 0), 0)], "floor", 1.75, 1.75), .705, .55, .24), "floor")
def planks(w, y0, y1, seed, gone=(), short=(), hang=(), step=1 / 3, x0=0.):
    """boards along x; gone: missing ones, short: {number: (from, to)} what is left of it"""
    r = np.random.RandomState(seed); g = []; n = int(round((y1 - y0) / step)); short = dict(short)
    for k in range(n):
        y = y0 + step * (k + .5); tw = r.uniform(-1.6, 1.6)
        if k in gone: continue
        for a, b in short.get(k, ((-w / 2, w / 2),)):
            m = ("plank", "wood")[r.randint(4) == 0]; torn = [abs(e) < w / 2 - .05 for e in (a, b)]; A, B = a + .12 * torn[0], b - .12 * torn[1]; tilt = lambda q: aged(q, seed * 31 + k).x((x0, y, .05 + .01 * (k % 3)), (0, 0, tw)); wd = step * .80
            g.append((tilt(box((B - A, wd, .055), m, .012, .02, seed + k, n=9).x(((A + B) / 2, 0, 0))), (0, 0), 0))
            for e, s, t in ((A, -1, torn[0]), (B, 1, torn[1])):      # where it broke: three strips of unlike length, and a splinter or two
                if not t: continue
                cut = np.sort(r.uniform(-.28, .28, 2)) * wd; ed = [-wd / 2, *cut, wd / 2]
                for q in range(3): c = (ed[q] + ed[q + 1]) / 2; h = (ed[q + 1] - ed[q]) / 2; l = r.uniform(.02, .26); g.append((tilt(tube([(e - s * .05, c, 0), (e + s * l * .6, c + h * .2, 0), (e + s * (l + .05), c + r.uniform(-.5, .5) * h, 0)], [h * 1.1, h * .95, h * .25], m, 6, 1, .8, flat=.026 / h)), (0, 0), 0))
    return g
def cellar(w, h, seed, rag=.10):
    """nothing under it: black, with a worn edge and a breath of light from below"""
    canvas(round(w * U), round(h * U)); x, y = (XX_() - kit.W / 2) / U, (YY_() - kit.H / 2) / U; d = np.minimum(w / 2 - np.abs(x), h / 2 - np.abs(y)) - .16 + rag * 2 * (noise2(x * 2 + seed, y * 2) - .5) + rag * (noise2(x * 7 + seed, y * 7) - .5); a = ss(d, 0, .02); gl = np.exp(-(x ** 2 + y ** 2) / (.10 * w * h)) * .10
    c = np.ones((kit.H, kit.W, 3)) * np.array([.045, .03, .04]) + gl[..., None] * np.array([1., .8, .55]); rim = ss(.10 - np.abs(d - .05), 0, .08) * .30; c = c + rim[..., None] * hexc("#5e4334"); return np.dstack([c * a[..., None], a]).astype(np.float32)
XX_ = lambda: pieces.XX
YY_ = lambda: pieces.YY
@piece
def weigh_hole():
    """the rotten floor of the drawing, over the cellar"""
    keep_flat("weigh_hole", over(cellar(4.5, 4.2, 3), plane(planks(4.4, -2.0, 2.0, 7, (3, 8), {2: ((-2.2, -.7),), 6: ((-2.2, -1.0), (.2, 2.2)), 7: ((-2.2, .5),), 10: ((-.6, 2.2),)}), "floor", 4.5, 4.2)), "floor")
def board_tile(name, seed, **k):
    """one tile; the boards go on into the next one"""
    canvas(round(U), round(U)); b = np.dstack([np.ones((kit.H, kit.W, 3)) * np.array([.045, .03, .04]), np.ones((kit.H, kit.W))]).astype(np.float32); a = over(b, plane(planks(1.3, -.5, .5, seed, **k), "floor", 1, 1)); a[..., :3] *= .92; keep_flat(name, a, "floor")
@piece
def weigh_boards0(): board_tile("weigh_boards0", 3)
@piece
def weigh_boards1(): board_tile("weigh_boards1", 11, short={1: ((-.65, .02), (.30, .65))})
@piece
def weigh_boards2(): board_tile("weigh_boards2", 17)
@piece
def weigh_boards3(): board_tile("weigh_boards3", 29)
@piece
def weigh_boards_gone0(): board_tile("weigh_boards_gone0", 5, gone=(1,), short={0: ((-.65, -.22),), 2: ((.24, .65),)})
@piece
def weigh_boards_gone1(): board_tile("weigh_boards_gone1", 8, gone=(0,), short={1: ((.30, .65),), 2: ((-.65, -.30), (.34, .65))})
@piece
def weigh_lift():
    """goods only. Planks in an iron frame, a rope at each corner"""
    g = [(dark(1.96, 1.96), (0, 0), 0)] + [(a.x((0, 0, .02)), p_, t) for a, p_, t in planks(1.70, -.84, .84, 21, step=.28)]
    for a in range(4): g.append((box((1.92, .15, .11), "iron", .02, .012, a).x(m=M((0, 0, .08), (0, 0, 90 * a)) @ M((0, .885, 0))), (0, 0), 0))
    for sx in (-1, 1):
        for sy in (-1, 1): g += [(lathe([(.13, 0), (.13, .03), (.07, .03), (.07, 0)], "brassd", 18, .01, 1, 1).x((sx * .80, sy * .80, .13)), (0, 0), 0), (ball((.055, .055, .05), "rope", 10, 7, .05).x((sx * .80, sy * .80, .17)), (0, 0), 0)]
    g += [(box((1.6, .09, .05), "rust", .01, .01, 2).x((0, 0, .10), (0, 0, t)), (0, 0), 0) for t in (45, -45)]; g.append((lathe([(0, 0), (.16, 0), (.16, .05), (0, .06)], "iron", 20, .01, 1, 1).x((0, 0, .11)), (0, 0), 0)); keep_flat("weigh_lift", plane(g, "floor", 2, 2), "floor")
@piece
def weigh_stairs():
    """from one floor to the next, which lies beside it: up is where it is light (the upper edge of the picture)"""
    n = 9; h = 3.; g = [(dark(1.9, h), (0, 0), 0)]
    for k in range(n): z = .16 * k; y = -h / 2 + h / n * (k + .5); g += [(aged(box((1.72, h / n * 1.06, .06), "plank" if k % 4 else "wood", .015, .02, k, n=9), k).x((0, y, z)), (0, 0), 0)]
    for s in (-1, 1): g.append((box((.12, h, .10), "wood2", .02, .02, 3 + s, n=9).x((s * .90, 0, .16 * n)), (0, 0), 0))
    a = plane(g, "floor", 2, 3); H_ = a.shape[0]; y = np.arange(H_) / H_; st = (y * n) % 1; a[..., :3] *= ((1.12 - .72 * y) * (1 - .55 * ss(.30 - st, 0, .28)))[:, None, None]; keep_flat("weigh_stairs", a, "floor")
def balance(z, m="brassd"):
    """the sign of the house, let into the iron"""
    b = lambda pts, r: tube([(x, y, z) for x, y in pts], r, m, 7, 2, .7)
    return gsum([b([(0, -.34), (0, .30)], .030), b([(-.20, -.36), (.20, -.36)], .034), b([(-.40, .20), (0, .30), (.40, .12)], .030)] + [b([(x, y), (x - .15, y - .30)], .012) + b([(x, y), (x + .15, y - .30)], .012) + b([(x - .19, y - .30), (x - .10, y - .40), (x + .10, y - .40), (x + .19, y - .30)], .028) for x, y in ((-.40, .20), (.40, .12))])
def way_in(name, down):
    g = [(box((1.94, 1.94, .02), "glow" if down else "dark", .002, 0, 0, 0).x((0, 0, -.2)), (0, 0), 0), (box((1.62 if down else 1.72,) * 2 + (.05,), "iron", .012, .01, 3, n=9).x((0, 0, .03)), (0, 0), 0), (balance(.075), (0, 0), 0)]
    for a in range(4): g.append((box((2.10, .16, .10), "rust", .015, .015, a).x(m=M((0, 0, .04), (0, 0, 90 * a)) @ M((0, .97, 0))), (0, 0), 0))
    for x in np.linspace(-.72, .72, 7):
        for y in (-.72, .72): g += [(ball((.045, .045, .024), "iron", 10, 6, 0, ink=.6).x((p_[0], p_[1], .062)), (0, 0), 0) for p_ in ((x, y), (y, x))]
    a = plane(g, "floor", 2.2, 2.2); keep_flat(name, sunk(a, .81, .80, .10) if down else a, "floor")
@piece
def weigh_door(): way_in("weigh_door", False)
@piece
def weigh_door_down(): way_in("weigh_door_down", True)
mat("panbrass", "#a8853f", "#6a4f2a", ns=9, gloss=.35, hatch=.3, var=.45)       # so much brass under one lantern must be duller than a weight on a shelf
@piece
def weigh_pan_floor():
    """one of the two pans of the Great Scale, as one stands on it: seven tiles across, with six places for the vents"""
    R = 3.42; g = [lathe([(0, 0), (R * .5, .0), (R * .90, .02), (R * .955, .12), (R, .14), (R * 1.01, .06), (R * 1.01, 0)], "panbrass", 96, .003, 3, 1)] + [tube([(q * math.cos(t), q * math.sin(t), .03) for t in np.linspace(0, 6.2832, 97)[:-1]], .022, "brassd", 6, 1, .5, closed=True) for q in (R * .34, R * .86)]
    for k in range(3): t = math.radians(30 + 120 * k); g.append(lathe([(.20, 0), (.20, .10), (.10, .12), (.10, .02)], "brassd", 24, .01, 1, 1).x((R * .955 * math.cos(t), R * .955 * math.sin(t), .10)))
    g.append(balance(.03).x((0, 0, 0), (0, 0, 0), 1.35)); keep_flat("weigh_pan_floor", plane([(x, (0, 0), 0) for x in g], "floor", 7, 7), "floor")
def vent(name, hot):
    g = [lathe([(0, 0), (.44, 0)], "coal" if hot else "dark", 32, 0, 0, 0).x((0, 0, -.06)), lathe([(.42, 0), (.44, .05), (.54, .05), (.56, 0)], "rust", 40, .01, 2, 1)] + [box((.050, 2 * math.sqrt(.44 ** 2 - x * x), .05), "iron", .01, .01, k, .7).x((x, 0, .02)) for k, x in enumerate(np.linspace(-.33, .33, 6))] + [box((.88, .05, .04), "iron", .01, .01, 9, .7).x((0, 0, .01))]
    keep_flat(name, plane([(x, (0, 0), 0) for x in g], "floor", 1.25, 1.25), "floor")
mat("coal", "#ffd98a", "#e88a3c", ns=4, emit=1., hatch=0, edge=0)
@piece
def weigh_vent(): vent("weigh_vent", False)
@piece
def weigh_vent_hot(): vent("weigh_vent_hot", True)
@piece
def weigh_rim():
    """between the pans, one tile of it: it goes on into the next one along the map's x"""
    g = [box((1.2, .46, .10), "rust", .02, .0, 3, n=9), tube([(-.6, 0, .10), (.6, 0, .10)], .13, "brass", 14, 2), box((1.2, .05, .06), "iron", .01, 0, 4).x((0, .20, .05)), box((1.2, .05, .06), "iron", .01, 0, 5).x((0, -.20, .05))] + [ball((.05, .05, .03), "brassd", 10, 6, 0, ink=.6).x((0, s * .15, .06)) for s in (-1, 1)]
    keep_flat("weigh_rim", plane([(x, (0, 0), 0) for x in g], "floor", 1, .6), "floor")
# --- on the wall
def portcullis(z0, h=2.0, w=3.):
    g = []
    for k, x in enumerate(np.linspace(-w / 2 + .20, w / 2 - .20, 8)): g += [box((.075, .06, h), "iron", .012, .01, k).x((x, 0, h / 2 + z0 + .14)), lathe([(0, 0), (.055, .13), (.05, .16), (0, .16)], "iron", 4, 0, 0, 1).x((x, 0, z0))]
    for k, z in enumerate((.32, .92, 1.52)): g += [box((w - .16, .05, .085), "rust", .012, .015, k).x((0, -.04, z + z0))] + [ball((.032,) * 3, "iron", 8, 6, 0, ink=.5).x((x, -.08, z + z0)) for x in np.linspace(-w / 2 + .20, w / 2 - .20, 8)]
    b = lathe([(0, 0), (.36, 0), (.36, .05), (.31, .07), (0, .07)], "iron", 36, .01, 2, 1).x((0, -.06, 1.22 + z0), (90, 0, 0)); sg = balance(0).x((0, -.17, 1.23 + z0), (90, 0, 0), .60); return g + [b, sg]
def lintel(w=3.): return [box((w + .10, .22, .20), "wood2", .02, .02, 6, n=9).x((0, 0, 1.88))] + [box((.16, .20, 1.86), "wood2", .02, .015, 7 + s).x((s * (w / 2 - .02), .02, .93)) for s in (-1, 1)]
@piece
def weigh_gate():
    """falls into its slot when the plate is let go"""
    keep_flat("weigh_gate", plane([(x, (0, 0), 0) for x in portcullis(.0, 1.75) + lintel()], "wall", 3.2, 2.0), "wall", 0)
@piece
def weigh_gate_up():
    """and there it hangs: only its teeth look out under the beam"""
    a = plane([(x, (0, 0), 0) for x in portcullis(1.52, .3) [:16] + lintel()], "wall", 3.2, 2.0); keep_flat("weigh_gate_up", a, "wall", 0)
@piece
def weigh_pigeonholes():
    """where the slips are kept; one of the tenants has stayed"""
    nx, ny, w, h = 7, 4, 2.2, 1.3; g = [(box((w, .05, h), "dark", .005, 0, 0, 0).x((0, .22, h / 2)), (0, 0), 0)]; r = np.random.RandomState(4)
    for k in range(nx + 1): g.append((box((.05, .34, h), "wood", .008, .012, k).x((-w / 2 + .03 + (w - .06) / nx * k, 0, h / 2)), (0, 0), 0))
    for k in range(ny + 1): g.append((box((w + (.12 if k == ny else 0), .36, .05), "wood2" if k in (0, ny) else "wood", .008, .012, k).x((0, -.01, .03 + (h - .06) / ny * k)), (0, 0), 0))
    for i in range(nx):
        for j in range(ny):
            x, z, q = -w / 2 + .03 + (w - .06) / nx * (i + .5), .055 + (h - .06) / ny * j, r.randint(6)
            if (i, j) == (4, 2): g += [(ball((.085, .10, .085), "pillow2", 16, 10, .04, 3).x((x, 0, z + .085)), (0, 0), 0), (ball((.05, .06, .05), "pillow2", 12, 9, .03, 4).x((x - .02, -.10, z + .175)), (0, 0), 0), (tube([(x - .02, -.15, z + .175), (x - .03, -.20, z + .160)], [.014, .003], "brass", 6, 1, .6), (0, 0), 0)] + [(ball((.011,) * 3, "dark", 7, 5, 0, ink=0).x((x - .02 + s_ * .028, -.153, z + .188)), (0, 0), 0) for s_ in (-1, 1)]
            elif q < 3: g += [(box((r.uniform(.10, .19), .20, .016), "paper", .002, .004, i + j + k_, .6).x((x + r.uniform(-.02, .02), -.02, z + .012 + .019 * k_), (0, r.uniform(-3, 3), r.uniform(-8, 8))), (0, 0), 0) for k_ in range(q * 2 + 1)]
            elif q == 3: g.append((weight(.06, .12, "brassd"), (x, 0), 0)); g[-1] = (g[-1][0].x((x, 0, z)), (0, 0), 0)
            elif q == 4: g += [(tube([(x + s_ * .05, .12, z + .035), (x + s_ * .05, -.12, z + .035)], .032, "paper", 9, 1, .7), (0, 0), 0) for s_ in (-1, 1)]
    keep_flat("weigh_pigeonholes", plane(g, "wall", 2.4, 1.4), "wall", .35)
mat("pillow2", "#8d8792", "#5f5a68", ns=5, var=.6)
@piece
def weigh_bars():
    """the desk behind bars, where the money is"""
    t = drawn("closed", 360, 130, lambda g, w, h: (g.rectangle([8, 8, w - 8, h - 8], outline=(120, 40, 40, 255), width=6), g.text((w / 2, h / 2 + 2), "BACK IN 1852", font=fnt("hand", 62), fill=PENC, anchor="mm"))); g = [(box((1.4, .05, .95), "dark", .005, 0, 0, 0).x((0, .10, .95)), (0, 0), 0), (ball((.30, .05, .22), "shadeg", 20, 12, 0, ink=0).x((.2, .06, 1.0)), (0, 0), 0)]
    for s in (-1, 1): g.append((box((.12, .22, 1.12), "wood2", .02, .015, 3 + s).x((s * .74, 0, .98)), (0, 0), 0))
    g += [(box((1.72, .26, .12), "wood2", .02, .015, 6).x((0, 0, 1.52)), (0, 0), 0), (box((1.76, .44, .09), "wood", .02, .015, 7).x((0, -.08, .44)), (0, 0), 0), (box((1.5, .16, .40), "wood", .02, .02, 8).x((0, 0, .20)), (0, 0), 0)]
    for k in range(9): x = -.60 + .15 * k; g.append((tube([(x, -.02, .48), (x, -.02, 1.46)], .020, "iron", 7, 1, .7), (0, 0), 0))
    g += [(tube([(-.70, -.04, z), (.70, -.04, z)], .018, "iron", 7, 1, .7), (0, 0), 0) for z in (.80, 1.22)]; g.append((sheet(lambda a, b: ((a - .5) * .52, 0 * a, (b - .5) * .19), t, 4, 3, .012, .8, back="labelback").x((-.16, -.09, 1.02), (0, -5, 0)), (0, 0), 0)); g.append((weight(.075, .13).x((.52, -.16, .49)), (0, 0), 0)); keep_flat("weigh_bars", plane(g, "wall", 1.9, 1.65), "wall", 0)
mat("shadeg", "#6b4a34", "#2a1a1e", emit=.35, hatch=0, edge=.9, var=.4)
# --- standing
def scale_post(h=3.): return gsum([box((1.15, 1.15, .16), "wood2", .03, .02, 1).x((0, 0, .08)), box((.84, .84, .16), "wood", .03, .02, 2).x((0, 0, .24)), lathe([(.30, .30), (.20, .42), (.13, .62), (.11, h * .5), (.17, h * .53), (.17, h * .56), (.11, h * .6), (.10, h - .2), (.20, h - .1), (.20, h), (.12, h + .05)], "iron", 20, .012, 4, 1)])
def scale_beam(arm=2.2): u = lambda x: .13 if abs(abs(x) - arm / 2) < .01 else 0.; return gsum([tube([(x, 0, u(x)) for x in (-arm, -arm / 2, 0, arm / 2, arm)], [.055, .10, .15, .10, .055], "brass", 12, 7, 1., .7), lathe([(0, -.05), (.24, -.05), (.24, .05), (0, .05)], "brassd", 24, 0, 1, 1).x((0, 0, .02), (90, 0, 0)), ball((.12, .12, .16), "brass", 14, 9, .02).x((0, 0, .34)), tube([(0, 0, .08), (0, 0, .28)], .035, "brass", 8, 1), ball((.09,) * 3, "brassd", 12, 8, 0).x((-arm, 0, 0)), ball((.09,) * 3, "brassd", 12, 8, 0).x((arm, 0, 0))])
@piece
def weigh_scale():
    """all of it as in the drawing, tipped to the right"""
    canvas(1100, 900); keep("weigh_scale", over(over(over(foot(.80, .45, 200), foot(1.15, .22, 200, (-2.15, 0))), foot(1.2, .42, 200, (2.15, 0))), shot([(great_scale()[0], (0, 0), 45)], 200)), 200)
@piece
def weigh_scale_post(): canvas(500, 800); keep("weigh_scale_post", over(foot(.80, .45, 200), shot([(scale_post(), (0, 0), 45)], 200)), 200)
@piece
def weigh_scale_beam():
    """its anchor is where it turns; the pans hang 299 pixels to either side"""
    aloft("weigh_scale_beam", scale_beam(), 45, (760, 560))
@piece
def weigh_pan(): canvas(520, 420); keep("weigh_pan", shot([(pan(1.32), (0, 0), 0)], 20), 20)
@piece
def weigh_chain():
    """hangs from its anchor, one tile and a half long; put one under the other for more"""
    aloft("weigh_chain", chain((0, 0, 0), (0, 0, -1.5), 0, 9, .055, "brassd"), 20, (200, 640))
def hung(w, h_, seed): return gsum([w, lathe([(.15, h_), (.15, h_ + .05), (.09, h_ + .05), (.09, h_)], "iron", 16, .01, 1, 1), chain((0, 0, h_ + .02), (0, 0, h_ + 1.2), 0, 7, .07, "iron")])
@piece
def weigh_counterweight():
    """as big as a coffin. It hangs from its chain; the shadow is where it will land"""
    canvas(520, 900); keep("weigh_counterweight", over(foot(.55, .30, 300), shot([(hung(weight(.50, 1.05), 1.30, 3).x((0, 0, .55)), (0, 0), 20)], 300)), 300)
@piece
def weigh_counterweight_down():
    """and there it has landed"""
    canvas(620, 700); q = np.random.RandomState(3); g = [(weight(.50, 1.05).x((0, 0, -.12), (4, -7, 0)), (0, 0), 20), (chain((.10, 0, 1.24), (.62, .1, .06), .10, 6, .06, "iron"), (0, 0), 20), (chain((.62, .1, .06), (.98, -.35, .05), .0, 4, .06, "iron"), (0, 0), 20)]
    for k in range(11): a = k / 11 * 6.28 + q.uniform(-.2, .2); l = q.uniform(.22, .42); g.append((box((l, .13, .045), ("plank", "wood")[k % 3 == 0], .01, .02, k).x(((.52 + l * .32) * math.cos(a), (.52 + l * .32) * math.sin(a), .07 + q.uniform(0, .08)), (0, -q.uniform(12, 34), math.degrees(a))), (0, 0), 0))
    keep("weigh_counterweight_down", over(over(foot(.80, .45), flat(.72, "#2a1a1c", 5, .9, .35)), shot(g)))
@piece
def brass_weight():
    """what somebody has put down; one of each"""
    L = ((.24, -.30, .0), (.19, .22, .20), (.15, .30, -.18), (.12, -.02, -.32)); a = np.zeros((kit.H, kit.W, 4), np.float32)
    for q, x, y in L: a = over(a, foot(q * 1.2, .40, at=((x - y) * .7071, (x + y) * .7071)))
    keep("brass_weight", over(a, shot([(weight(q, q * 1.5), (x, y), 30 * k) for k, (q, x, y) in enumerate(L)])))
@piece
def weigh_weight_iron(): keep("weigh_weight_iron", over(foot(.25), shot([(weight(.2, .3, "iron"), (0, 0), 20)])))
@piece
def shelf_scales():
    g = [shelf(2.5, 1.40, .44, 4)]; n = 7
    for i in range(n): q = .155 - .013 * i; g += [weight(q, q * 1.45).x((-1.02 + .345 * i, 0, .585)), weight(q * .7, q * 1.1, "brassd" if i % 3 else "iron").x((-1.04 + .33 * i, 0, 1.025))]
    for i in range(3): g.append(weight(.19 - .02 * i, .30, "iron").x((-.8 + .72 * i, 0, .145)))
    turns("shelf_scales", gsum(g), (640, 640), 150, ((-.85, 0, .45), (0, 0, .45), (.85, 0, .45)))
@piece
def counter_():
    b = gsum([counter(2.3), small_scale(.40).x((.45, 0, .86)), book().x((-.35, 0, .90), (0, 0, 10)), book(.32, .25, .07, "slate").x((-.34, .01, .975), (0, 0, 24)), candle(.17).x((-.85, .02, .86))]); turns("counter", b, (640, 640), 150, ((-.7, 0, .55), (0, 0, .55), (.7, 0, .55)))
@piece
def barrel_(): keep("barrel", over(foot(.34), shot([(barrel(), (0, 0), 20)])))
@piece
def weigh_barrel_candle(): keep("weigh_barrel_candle", over(foot(.31), shot([(barrel(.27, .62, 5), (0, 0), 20), (candle(.2).x((0, 0, .60)), (0, 0), 0)])))
@piece
def weigh_barrels(): keep("weigh_barrels", over(over(over(foot(.36, .42, at=(-.33, .06)), foot(.36, .42, at=(.35, .0))), foot(.36, .42, at=(0, -.30))), shot([(barrel(seed=0), (-.28, .20), 0), (barrel(seed=1), (.25, -.24), 50), (barrel(seed=2), (-.21, -.21), 100)])))
def rolling(name, phase): lie = barrel(.30, .72, 7).x((0, 0, -.36)).x((0, 0, 0), (0, 0, phase)).x((0, 0, .31), (90, 0, 0)); keep(name, over(foot(.40, .40), shot([(lie, (0, 0), 45)])))
@piece
def weigh_barrel_rolls0():
    """end on, coming at us: turn the picture to roll it"""
    rolling("weigh_barrel_rolls0", 0)
@piece
def weigh_barrel_side():
    keep("weigh_barrel_side", over(foot(.42, .40), shot([(barrel(.30, .72, 7).x((0, 0, -.36)).x((0, 0, .31), (0, 90, 0)), (0, 0), 45)])))
@piece
def weigh_sack(): keep("weigh_sack", over(foot(.31), shot([(sack(.27, .48, 1), (0, 0), 30)])))
@piece
def weigh_sack_hangs(): canvas(400, 760); keep("weigh_sack_hangs", over(foot(.30, .28, 250), shot([(sack(.27, .48, 1).x((0, 0, .75)), (0, 0), 30), (tube([(0, 0, 1.22), (.02, 0, 1.7), (0, 0, 2.3)], .026, "rope", 8, 3), (0, 0), 30)], 250)), 250)
@piece
def weigh_seesaw():
    """a plank over a log. The end that is up is the one away from where its number looks"""
    lg = tube([(-.36, 0, .19), (.36, 0, .19)], .19, "wood2", 16, 2, wobble=.05, seed=3) + gsum([lathe([(0, 0), (.18, 0), (.18, .01), (0, .012)], "endgrain", 18, .02, 1, 1).x((s * .365, 0, .19), (0, 90 * s, 0)) for s in (-1, 1)]); pl = box((.42, 2.9, .07), "plank", .015, .02, 5, n=11).x((0, 0, .42), (-12, 0, 0)); turns("weigh_seesaw", gsum([lg, pl]), (640, 520), 90, ((0, 0, .42), (0, -1.15, .32)))
def dial_face(g, w, h):
    c = w / 2; g.rectangle([0, 0, w, h], fill=(200, 176, 126, 255)); g.ellipse([14, 14, w - 14, w - 14], fill=(236, 222, 182, 255), outline=PENC, width=8); g.pieslice([44, 44, w - 44, w - 44], 250, 290, fill=(122, 146, 70, 255), outline=PENC, width=5); g.ellipse([96, 96, w - 96, w - 96], fill=(236, 222, 182, 255), outline=PENC, width=5)
    for k in range(21): a = math.radians(150 + 12 * k); l = 40 if k % 5 == 0 else 24; g.line([(c + (c - 30) * math.cos(a), c + (c - 30) * math.sin(a)), (c + (c - 30 - l) * math.cos(a), c + (c - 30 - l) * math.sin(a))], fill=PENC, width=7 if k % 5 == 0 else 4)
    g.text((c - 92, c + 92), "0", font=fnt("hand", 60), fill=PENC, anchor="mm"); g.text((c + 88, c + 92), "100", font=fnt("hand", 54), fill=PENC, anchor="mm")
@piece
def weigh_dial():
    """the green field is neither light nor heavy. The hand is a picture of its own"""
    t = drawn("dialface", 400, 400, dial_face, crack=0) if False else drawn("dialface", 400, 400, dial_face); r = .42; z = 1.62; T = np.linspace(0, 2 * math.pi, 41); v = [(0, -.13, z)] + [(r * math.cos(a), -.13, z + r * math.sin(a)) for a in T]; st = [(.5, .5)] + [(.5 + .48 * math.cos(a), .5 + .48 * math.sin(a)) for a in T]; disc = Geo(v, [(0, k, k + 1) for k in range(1, 41)], t, st)
    g = [disc, lathe([(r * .98, 0), (r * 1.14, .02), (r * 1.14, .16), (0, .20)], "brass", 34, .01, 2, 1).x((0, -.14, z), (-90, 0, 0)), lathe([(.30, 0), (.30, .08), (.14, .14), (.09, .3), (.075, .7), (.12, .74), (.12, .80), (.075, .84), (.08, 1.2)], "iron", 20, .01, 3, 1), ball((.09, .09, .13), "brass", 14, 9, .02).x((0, -.05, z + r + .16))]
    canvas(420, 720); keep("weigh_dial", over(foot(.34), shot([(gsum(g), (0, 0), 45)])))
@piece
def weigh_hand():
    """its anchor is its pivot: 191 pixels above that of the dial"""
    aloft("weigh_hand", gsum([tube([(0, 0, -.10), (0, 0, .30)], [.026, .008], "band", 8, 3, .8), ball((.045, .03, .045), "brassd", 12, 8, 0)]), 45, (200, 560))
@piece
def weigh_hoist():
    """over every lift: a beam, a wheel, a rope"""
    canvas(620, 760); w = lathe([(.17, -.05), (.20, -.05), (.16, 0), (.20, .05), (.17, .05)], "iron", 24, .01, 1, 1).x((0, 0, 1.62), (90, 0, 0)) + tube([(0, -.10, 1.62), (0, .10, 1.62)], .03, "brassd", 8, 1); rp = tube([(.18, 0, 1.62), (.18, .01, 1.0), (.17, 0, .30)], .024, "rope", 8, 3) + tube([(.17, 0, .30), (.24, 0, .20), (.17, 0, .12), (.10, 0, .20)], .024, "rope", 8, 4); keep("weigh_hoist", over(over(foot(.20, .40, at=(-.95, 0)), foot(.20, .40, at=(.95, 0))), shot([(gsum([prop_frame(1.9, 1.78, 5), w, rp, tube([(0, 0, 1.62), (0, 0, 1.86)], .03, "iron", 7, 1)]), (0, 0), 45)])))
@piece
def weigh_sign():
    """no full jars beyond this point"""
    def draw(g, w, h):
        g.rounded_rectangle([90, 74, 230, 250], 26, fill=(118, 86, 62, 255), outline=PENC, width=9); g.rounded_rectangle([98, 82, 222, 104], 8, fill=(206, 200, 176, 255)); g.rounded_rectangle([82, 44, 238, 84], 10, fill=(160, 62, 48, 255), outline=PENC, width=8)
        for x, y in ((118, 130), (160, 118), (196, 140), (136, 172), (180, 178), (120, 210), (160, 222), (200, 208)): g.ellipse([x - 11, y - 8, x + 11, y + 8], fill=(86, 60, 48, 255), outline=PENC, width=3)
        g.line([(44, 262), (276, 34)], fill=PENC, width=34); g.line([(50, 256), (270, 40)], fill=(178, 58, 46, 255), width=20)
    t = drawn("fulljar", 320, 290, draw); g = [shapes.post(1.25, .055, 4, "wood"), box((.70, .05, .62), "wood2", .015, .02, 2).x((0, -.05, 1.02), (0, 3, 0)), sheet(lambda a, b: ((a - .5) * .60, 0 * a, (b - .5) * .54), t, 5, 4, .015, .8, back="labelback").x((0, -.09, 1.02), (0, 3, 0)), nails([(-.24, 1.24), (.25, 1.22), (-.26, .80), (.23, .78)], -.115, .02)]; turns("weigh_sign", gsum(g), (520, 620), ft=((0, 0, .20),), much=.40, plain=1)
def steams(k): n = "weigh_steam%d" % k; path = os.path.join(os.environ.get("TEMP", HERE), n + ".png"); steam(path, k); a = np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255; os.remove(path); h, w = a.shape[:2]; canvas(w + 20, h + 20); o = np.zeros((h + 20, w + 20, 4), np.float32); a[..., :3] *= a[..., 3:]; o[10:-10, 10:-10] = a; keep(n, o, h // 2 - 6)
for k in range(3): P["weigh_steam%d" % k] = lambda k=k: steams(k)
@piece
def weigh_slip():
    """what the scale prints on the way out"""
    def draw(g, w, h):
        for y, s, z in ((44, "THE WEIGH HOUSE", 40), (112, "Undertaker, one.", 46), (164, "Of which hat: a third.", 40)): g.text((w / 2, y), s, font=fnt("headline" if z == 40 and y < 50 else "hand", z if y > 50 else 34), fill=PENC, anchor="mm")
        g.line([(30, 74), (w - 30, 74)], fill=PENC, width=3)
        for x in range(0, w, 22): g.polygon([(x, h), (x + 11, h - 14), (x + 22, h)], fill=(120, 96, 70, 255))
    t = drawn("slip", 420, 210, draw); canvas(420, 300); keep("weigh_slip", over(foot(.30, .25, 40), shot([(sheet(lambda a, b: ((a - .5) * .95, (b - .5) * .48, .03 + .04 * np.sin(a * 5)), t, 12, 6, .008, .8, back="labelback"), (0, 0), 45)], 40)), 40)
@piece
def relic_brass_weight():
    """heavy, light, and proud of both: a weight on one small wing"""
    w = gsum([ball((.115 - .018 * k, .022, .036), "claw", 14, 8, .03, k).x((.27 + .055 * k * .8, -.02 - .01 * k, .23 - .05 * k + .035), (0, -34 + 14 * k, 0)) for k in range(4)]); keep("relic_brass_weight", over(foot(.27), shot([(gsum([weight(.22, .33), w, w.x((0, 0, 0), (0, 0, 180)).x((0, -.04, 0)), lathe([(.224, .10), (.232, .11), (.232, .16), (.224, .17)], "band", 26, .01, 1, 1)]), (0, 0), 45)])))
# --- what Alderman Suet throws, wears and leaves
mat("fat", "#e6cfa6", "#c9a07c", ns=4, var=.7, gloss=.5, hatch=.3); mat("fatp", "#dba38c", "#b97a6c", ns=5, gloss=.4, hatch=.3); mat("goldm", "#e0b24a", "#a9752c", ns=6, gloss=.6)
def lump(seed, k=1.):
    """suet as the butcher cuts it: corners, a rind, pink veins. No round heap, and nothing sits on top of it"""
    r = np.random.RandomState(seed); g = ball((.31, .25, .19), "fat", 9, 6, .20, seed, .9, p=.62).x((0, 0, .17), (6, -9, 20)); h = ball((.20, .17, .13), "fat", 8, 5, .22, seed + 5, .9, p=.62).x((.20, -.13, .11), (0, 14, 50)); c = [tube([(-.24 + .02 * j, -.19 + .06 * j, .10 + .09 * j), (-.05 + .02 * j, -.23 + .06 * j, .15 + .08 * j), (.10, -.21 + .07 * j, .19 + .07 * j)], [.010, .020, .008], "fatp", 6, 2, .5) for j in range(2)]
    return gsum([g, h] + c).x(sc=k)
@piece
def weigh_lump():
    """in the air: turn the picture as it flies"""
    aloft("weigh_lump", lump(3).x((0, 0, -.2)), 40, (240, 520))
def heaped(name, seed):
    canvas(400, 400); q = np.random.RandomState(seed); g = [(lump(seed, 1.12), (0, 0), 30)] + [(ball((r_, r_ * .9, r_ * .5), "fat" if k % 3 else "fatp", 12, 8, .12, k).x((.46 * math.cos(a), .40 * math.sin(a), r_ * .3)), (0, 0), 0) for k, (a, r_) in enumerate(zip(np.linspace(0, 5.6, 7) + q.uniform(-.2, .2, 7), q.uniform(.05, .12, 7)))]; keep(name, over(over(foot(.40, .42, 40), flat(.55, "#c79f78", seed, .75, .25, up=40)), shot(g, 40)), 40)
@piece
def weigh_lump_lies0(): canvas(400, 400); XF(heaped, "weigh_lump_lies0", 4)
@piece
def weigh_lump_lies1(): canvas(400, 400); XF(heaped, "weigh_lump_lies1", 9)
def XF(f, *a): f(*a)
@piece
def weigh_medal():
    """on the end of his chain; it flies flat, this side up"""
    b = gsum([lathe([(0, 0), (.21, 0), (.23, .03), (.20, .06), (.17, .045), (0, .045)], "goldm", 32, .01, 1, 1), balance(.055).x((0, 0, 0), (0, 0, 45), .36), lathe([(.06, -.015), (.06, .015), (.03, .015), (.03, -.015)], "goldm", 16, 0, 0, 1).x((.17, .17, .03))]); canvas(240, 240); keep("weigh_medal", shot([(b, (0, 0), 0)], 0), 0)
@piece
def weigh_gold_link(): canvas(160, 160); keep("weigh_gold_link", shot([(ball((.055, .055, .055), "goldm", 14, 10, 0).x((0, 0, .06)), (0, 0), 0)], 0), 0)
@piece
def weigh_button():
    """one of six"""
    canvas(200, 200); b = lathe([(0, .02), (.07, .02), (.10, .05), (.13, .04), (.13, 0), (0, 0)], "bone", 26, .01, 1, 1); h = gsum([ball((.018, .018, .01), "dark", 8, 5, 0, ink=0).x((x, y, .03)) for x in (-.03, .03) for y in (-.03, .03)]); keep("weigh_button", shot([(gsum([b, h]).x((0, 0, .05), (24, 10, 0)), (0, 0), 0)], 0), 0)
def top_hat(): return gsum([lathe([(0, 0), (.30, .0), (.33, .02), (.31, .035), (.20, .03), (.185, .20), (.20, .40), (.215, .43), (0, .44)], "hatm", 32, .015, 2, 2), lathe([(.193, .035), (.200, .04), (.195, .11), (.188, .115)], "goldm", 32, .0, 1, 1)])
mat("hatm", "#3a3440", "#26202c", ns=6, gloss=.3); mat("collar", "#9c8494", "#6c5668", ns=5, hatch=.35); mat("collarb", "#7c6678", "#55435a", ns=5)
def fallen_collar(r=.42): return sheet(lambda a, b: ((r + .24 * b + .02 * np.sin(a * 50)) * np.cos(a * 6.2), (r + .24 * b + .02 * np.sin(a * 50)) * np.sin(a * 6.2), .05 + .10 * (1 - b) + .035 * np.sin(a * 63) * b), "collar", 90, 6, .02, .9, back="collarb")
@piece
def weigh_hat(): canvas(300, 400); keep("weigh_hat", over(foot(.30, .40, 40), shot([(top_hat(), (0, 0), 30)], 40)), 40)
@piece
def weigh_remains():
    """what is left of him: collar, chain and, on top, the hat"""
    canvas(520, 460); t = np.linspace(-.5, 3.6, 22); g = [(fallen_collar(), (0, 0), 0), (top_hat().x((.02, 0, .10), (0, 9, 0)), (0, 0), 30)] + [(ball((.052,) * 3, "goldm", 12, 8, 0).x((.62 * math.cos(-a), .56 * math.sin(-a), .06)), (0, 0), 0) for a in t] + [(lathe([(0, 0), (.13, 0), (.14, .02), (0, .035)], "goldm", 26, .01, 1, 1).x((.62 * math.cos(-3.85), .56 * math.sin(-3.85), .03)), (0, 0), 0)]; keep("weigh_remains", over(foot(.68, .40, 40), shot(g, 40)), 40)
if __name__ == "__main__":
    for n in sys.argv[1:] or P: canvas(520, 620); P[n]()
