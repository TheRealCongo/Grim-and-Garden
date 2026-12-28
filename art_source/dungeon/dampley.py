"""Lord Dampley: a dressing gown, a nightcap and two slippers. Between them there is nothing.
    python dampley.py <sheet.png>     one picture for every move in research/dungeons/BIG_ONES.md
    python dampley.py portrait        his portrait, for the wall over the bed
He is made of stiff parts, each on a place of its own, so a pose is only a list of places: gown (skirt), chest, two sleeves of two halves, cap, two slippers. He looks along -y."""
import kit
kit.W, kit.H, kit.SC, kit.SS = 620, 600, 2, 2
from kit import *
from shapes import *
from PIL import ImageDraw, ImageFont
import hall
from hall import slipper, warming_pan, cup, tray, pot, framed, bed, mat
kit.W, kit.H = 620, 600; rad = math.radians; BIG = 1.15      # he is somebody
LOOK = dict(gown="#4b5b4a", dark="#333f39", gold="#b8954c", lining="#59303c", lace="#cfc6ae", cap="#b9b3a6", stripe="#6d5f7c", nothing="#120b12")
def quilted(w=600, h=720):
    im = Image.new("RGB", (w, h), LOOK["gown"]); d = ImageDraw.Draw(im); n = 10; a = w / n; b = 96
    for j in range(-1, h // b + 2):
        for i in range(n + 1):
            for o in (0, .5): x, y = (i + o) * a, (j + o) * b; d.polygon([(x, y - b / 2), (x + a / 2, y), (x, y + b / 2), (x - a / 2, y)], outline=LOOK["dark"], width=4)
            if (i + j) % 1 == 0: x, y = i * a, j * b; d.polygon([(x, y - b * .22), (x + a * .22, y), (x, y + b * .22), (x - a * .22, y)], outline=LOOK["gold"], width=5)
    return np.asarray(im, np.float32) / 255
mat("gown", "#ffffff", tex=quilted(), hatch=.35, edge=.45, crack=0, tn=.12); mat("gownd", LOOK["dark"], "#232c2a", ns=5, hatch=.35); mat("trim", LOOK["gold"], "#8a6a35", ns=7, hatch=.3); mat("lining", LOOK["lining"], "#3c2029", ns=5, hatch=.4); mat("lace", LOOK["lace"], "#9c9486", ns=9, hatch=.3); mat("capm", LOOK["cap"], "#8e8890", ns=4, stripe=(7, .34, LOOK["stripe"]), hatch=.35); mat("none", LOOK["nothing"], "#0a070c", var=.4, hatch=0, edge=0, crack=0)
def skirt(sit=0., sway=0.):
    """from the belt down; open in front, hollow. sit: 0 stands, 1 his knees are bent over the edge of something"""
    def f(u, v):
        a = (u - .5) * 6.10 - math.pi / 2 + math.pi; z = 1.02 - .76 * v; r = .27 + .22 * v ** .8 + .026 * np.sin(a * 7 + .6) * v ** 1.2; x, y = r * 1.08 * np.cos(a) + sway * v ** 1.5, r * .92 * np.sin(a)
        if sit: k = ss(v, .05, .40); y = y - sit * .52 * k; z = z + sit * (.30 * k - .10 * v)
        return x, y, z
    # its opening lies in front: u runs from one edge round the back to the other
    g = [sheet(lambda u, v: f(1 - u, v), "gown", 72, 24, .030, 1., back="lining")]; T = np.linspace(.0, 1, 60); g.append(tube([tuple(float(q) for q in f(np.float64(t), np.float64(1.))) for t in T], .026, "trim", 7, 1, .7))
    for u in (.0, 1.): g.append(tube([tuple(float(q) for q in f(np.float64(u), np.float64(v))) for v in np.linspace(0, 1, 12)], .026, "trim", 7, 1, .7))
    return gsum(g)
def chest():
    """from the belt up, zero at the belt. The collar stands open and one sees down into it"""
    prof = [(0, .265), (.10, .275), (.30, .315), (.48, .325), (.60, .285), (.68, .205), (.72, .165)]; z_, r_ = arr(prof).T
    def f(u, v): a = (u - .5) * 6.2832 + math.pi / 2; z = v * .72; r = np.interp(z, z_, r_); return r * 1.16 * np.cos(a), r * .84 * np.sin(a), z
    g = [sheet(f, "gown", 60, 22, .026, 1., back="lining"), lathe([(0, .60), (.20, .60)], "none", 24, 0, 0, 0, 0).x((0, 0, 0), (0, 0, 0), (1.1, .8, 1))]
    # what is tucked in below the belt: without it the gown gapes at the back when he bends
    def tail(u, v): b = (.5 - u) * 6.2832 + math.pi / 2; return (.292 + .045 * v) * np.cos(b), (.232 + .055 * v) * np.sin(b), .03 - .28 * v
    g.append(sheet(tail, "gown", 48, 6, .020, 1., back="lining"))
    # a shawl collar: broad, turned down, from the neck to the belt
    for s in (-1, 1):
        def lap(u, v, s=s): t = u; x = s * (.02 + .185 * np.sin(t * 1.9) ** .8 + (v - .35) * (.05 + .13 * t)); z = .02 + .72 * t + .02 * v; r = np.interp(z, z_, r_); y = -np.sqrt(np.clip(1 - (x / (r * 1.16 + .03)) ** 2, .0, 1)) * (r * .84) - .035 - .03 * np.sin(v * math.pi); return x, y, z
        g.append(sheet(lap, "lining", 20, 8, .024, 1., back="lining"))
    g.append(tube([(.215 * 1.05 * math.cos(a), .175 * math.sin(a) + .01, .735 + .035 * math.sin(a)) for a in np.linspace(0, 6.2832, 37)[:-1]], .052, "lining", 10, 1, .9, closed=True))
    # the cord round his middle, with two tassels
    g.append(tube([(.30 * math.cos(a) * 1.05, .245 * math.sin(a), .0 + .012 * math.sin(a * 3)) for a in np.linspace(0, 6.2832, 41)[:-1]], .036, "trim", 9, 1, .8, closed=True)); g.append(ball((.06, .05, .05), "trim", 12, 8, .05).x((.05, -.27, 0)))
    for k, (x, l) in enumerate(((.02, .34), (.11, .44))): g += [tube([(.05, -.28, -.01), (x + .02, -.33, -l * .5), (x, -.36, -l)], .022, "trim", 7, 3, .7), lathe([(.048, -.13), (.036, -.05), (.018, 0), (0, .005)], "trim", 12, .05, k, 2).x((x, -.36, -l))]
    return gsum(g)
def sleeve(a, b, c):
    """shoulder, elbow, wrist. It ends in lace, and inside there is nobody"""
    a, b, c = arr(a), arr(b), arr(c); d = (c - b) / np.linalg.norm(c - b); g = [tube([tuple(a), tuple(a * .45 + b * .55 + (0, 0, -.01)), tuple(b), tuple(b * .4 + c * .6), tuple(c - d * .10)], [.115, .120, .118, .128, .150], "gown", 18, 6, 1.), ball((.125, .12, .12), "gown", 16, 11, .02, 1).x(tuple(a))]
    F = frame_z(c, d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); g += [lathe([(.150, -.055), (.172, -.05), (.172, .02), (.150, .025)], "lining", 24, .01, 1, 1).x(m=F), sheet(lambda u, v: ((.135 + .055 * v + .014 * np.sin(u * 82) * v) * np.cos(u * 6.2832), (.135 + .055 * v + .014 * np.sin(u * 82) * v) * np.sin(u * 6.2832), .01 + .085 * v), "lace", 78, 5, .012, .8).x(m=F), ball((.152, .152, .055), "none", 20, 9, 0, 0, 0).x(m=F).x(tuple(d * -.015))]; return gsum(g)
def cap(droop=1.):
    """sits where a head would be. Its tip hangs over to one side, with a tassel"""
    g = [lathe([(.185, .0), (.205, .02), (.205, .085), (.185, .10)], "lace", 30, .018, 1, 1), lathe([(0, .055), (.186, .05)], "none", 24, 0, 0, 0, 0), tube([(0, 0, .06), (.02, .01, .15), (.09, .05, .23), (.21, .11, .25), (.32, .17, .17), (.38, .20, .02 * droop)], [.186, .176, .140, .098, .060, .026], "capm", 24, 5, 1.), lathe([(.050, -.13), (.042, -.05), (.02, 0), (0, .01)], "trim", 14, .05, 2, 2).x((.38, .20, .02 * droop - .01)), ball((.034,) * 3, "trim", 10, 7, 0).x((.38, .20, .02 * droop))]; return gsum(g)
def side(s, x, y, z): return (s * x, y, z)
REST = dict(sit=0., sway=0., z=0., bow=0., chest=(0, 0, 0), L=((.36, -.02, -.32), (.30, -.24, -.52)), R=((.36, .0, -.32), (.37, -.16, -.56)), cap=(0, -.01, 1.07), tilt=(0, 6, 0), feet=((-.16, -.22, 0, 6), (.17, -.14, 0, -8)), up=(0, 0, 0))
def lord(**k): return gsum(list(lord_parts(**k).values()))
def lord_parts(**k):
    """L, R: elbow and wrist, measured from the shoulder; cap: its place over the belt; feet: x, y, z, how far turned; bow: how far he bends at the belt"""
    q = {**REST, **k}; B = M((0, -.08 * q["sit"], 1.02 - .10 * q["sit"] + q["z"])) @ M((0, 0, 0), (q["bow"], *q["chest"][:2])); g = dict(skirt=skirt(q["sit"], q["sway"]).x((0, 0, q["z"] - .10 * q["sit"])), chest=chest().x(m=B))
    for s, n in ((-1, "L"), (1, "R")): e, w = q[n]; sh = arr((s * .33, .0, .56)); g["sleeve" + n] = sleeve(sh, sh + side(s, *e), sh + side(s, *w)).x(m=B) if k.get("free_" + n) is None else sleeve(xf(B, arr([sh]))[0], *k["free_" + n])
    g["cap"] = cap(k.get("droop", 1.)).x(m=B @ M(q["cap"], q["tilt"]))
    for j, f in enumerate(q["feet"]):
        if f is not None: g["slipper%d" % j] = (slipper().x((0, 0, 0), (0, 0, -90), 1.12).x((f[0], f[1], f[2]), (f[4] if len(f) > 4 else 0, 0, f[3])))
    return g
def hung_on(n, top, frm):
    """one of his four cords, coming down from the bedpost"""
    m = "cord_" + n; return gsum([tube([tuple(top), ((top[0] + frm[0]) / 2 + .03, (top[1] + frm[1]) / 2, (top[2] + frm[2]) / 2), tuple(frm), (frm[0], frm[1], frm[2] - .22)], .030, m, 8, 4, .7), lathe([(.085, -.24), (.07, -.10), (.036, 0), (0, .01)], m, 14, .04, 1, 2).x((frm[0], frm[1], frm[2] - .22))])
def view(facing, parts, up=150, him=False, ground=(.30, .27, .31), at=(0, 0), glow=()):
    """facing as everywhere: 45 looks at us, 0 to the lower right"""
    s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + up * kit.SS)
    for g in parts: s.geo(g, at, 90 - facing, BIG, shadow=0, fig=1)
    if him: s.figure("undertaker", (1.05, -.95), 60, "idle", 2, shadow=False)
    w, h = kit.W * kit.SS, kit.H * kit.SS; b = -((np.arange(h) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .03)[:, None], w, 1).astype(np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.ones((h, w, 3), np.float32) * np.array(ground, np.float32); s.gx = s.gy = s.land_z; s.paint(cast_on_floor=.35); return cv2.resize(np.clip(s.col, 0, 1), (kit.W, kit.H), interpolation=cv2.INTER_AREA)
def moves():
    L, R = REST["L"], REST["R"]; akimbo = ((.30, .10, -.26), (.10, -.10, -.50))
    yield "at rest: offended", view(45, [lord(R=akimbo)]); yield "half", view(0, [lord(R=akimbo)]); yield "side", view(315, [lord(R=akimbo)]); yield "back", view(225, [lord(R=akimbo)]); yield "beside him", view(45, [lord(R=akimbo)], him=True)
    w = lambda k: lord(sway=.05 * k, feet=((-.16, -.40 * k, .02, 4), (.16, .22 * k, .02, -4)), L=((.34, .06 * k, -.32), (.28, -.10 + .14 * k, -.56)), R=((.34, -.06 * k, -.32), (.28, -.10 - .14 * k, -.56)), cap=(.02 * k, -.01, 1.06)); yield "walks, a little too slowly", view(20, [w(1)])
    yield "tea, at once: sleeve at the cord", view(20, [lord(R=((.24, -.10, .22), (.30, -.22, .60)), cap=(0, -.01, 1.08), tilt=(-6, 10, 0)), hung_on("red", (.72, -.24, 2.75), (.64, -.26, 2.22))])
    cp = cup(1.25); yield "waits, his sleeve held out", view(20, [lord(R=((.22, -.20, -.26), (.10, -.52, -.24)), L=akimbo)])
    seat = box((1.7, .9, .34), "wood2", .03, .02, 1, n=9).x((0, .42, .34)) + box((1.7, .9, .20), "quilt", .07, .02, 2, n=9).x((0, .40, .58)); yield "on the edge of the bed, with his cup", view(20, [lord(sit=1., R=((.20, -.18, -.24), (.02, -.44, -.20)), L=((.32, -.02, -.30), (.16, -.32, -.42)), feet=((-.16, -.72, 0, 6), (.16, -.74, 0, -6))), seat, cp.x((.31, -.56, 1.30))])
    # the tea itself is the game's boiling line, not a part of him: modelled, it was a horn, then a hand, then almonds
    yield "it was a servant: he throws it", view(34, [lord(bow=8, sway=-.04, R=((.24, -.24, -.04), (.26, -.66, .04)), L=((.38, .10, -.16), (.58, .16, -.02)), cap=(0, -.04, 1.08), tilt=(10, 8, 0)), cp.x((0, 0, 0), (62, 0, 10)).x((.60, -.86, 1.60))])
    sl = slipper().x((0, 0, 0), (0, 0, -90), 1.12); yield "the slipper: drawn back", view(-28, [lord(z=.02, sway=-.04, feet=((-.13, -.14, 0, 2), (.18, .66, .30, -4, -42)), L=((.42, -.10, -.06), (.62, -.20, .10)), R=((.42, .06, -.08), (.66, .06, .02)), tilt=(-4, -10, 0))])
    yield "and off it goes", view(20, [lord(feet=((-.13, -.05, 0, 2), None), sway=.03, L=((.40, .10, -.10), (.60, .20, .02)), R=((.40, .06, -.12), (.60, .10, .02)), tilt=(8, 8, 0)), sl.x((.3, -1.35, .75), (0, 40, 30))])
    yield "batted back: he hops on one leg", view(20, [lord(z=.16, sway=.06, feet=((-.02, -.12, .20, 0), None), L=((.38, -.02, .10), (.62, -.05, .34)), R=((.38, -.02, .06), (.60, -.04, .30)), cap=(.03, -.01, 1.26), tilt=(0, 18, 0), droop=1.6)])
    hold = lambda e, m_: warming_pan().__class__ and [p.x(m=m_) for p in warming_pan(e)]; over_ = M((0, .10, 2.46), (0, 0, 90)) @ M((0, 0, 0), (0, 12, 0)) @ M((.42, 0, 0))
    yield "the warming pan: over his cap", view(20, [lord(free_R=((.38, -.16, 1.98), (.10, .30, 2.36)), free_L=((-.40, -.10, 1.94), (-.06, .02, 2.38)), cap=(0, -.03, .98), tilt=(-8, 4, 0))] + hold(0, M((0, -.62, 2.62), (0, 0, -90)) @ M((0, 0, 0), (0, -14, 0))), up=190)
    lid = lathe([(.262, 0), (.265, .02), (.20, .055), (0, .07)], "copper", 34, .008, 2, 1); q = np.random.RandomState(4); em = [ball((r_, r_ * .85, r_ * .8), "ember", 8, 6, .2, k, .8, p=.75).x((d * math.sin(a), -1.15 - d * math.cos(a), r_ * .6)) for k, (a, d, r_) in enumerate((rad(t) + q.uniform(-.06, .06), d, q.uniform(.035, .06)) for t in (-42, 0, 42) for d in np.linspace(.35, 1.0, 5))]
    yield "down it comes, and where is the lid", view(20, [lord(bow=30, free_R=((.30, -.52, 1.24), (.10, -.42, .72)), free_L=((-.42, -.50, 1.16), (-.10, -.56, .66)), cap=(0, -.05, 1.05), tilt=(16, 4, 0))] + [p.x(m=M((0, -1.25, .05), (0, 0, -90)) @ M((0, 0, 0), (0, 14, 0))) for p in warming_pan(1)] + [lid.x((.95, -.60, .02), (6, 0, 0))] + em, up=110)
    a = np.linspace(-1.5, 0, 7); rug = sheet(lambda u, v: ((u - .5) * 1.5, -.50 - 1.6 * v, .03 + .42 * (1 - v) ** 6 + .16 * np.exp(-((v - .50) / .09) ** 2)), "curt", 12, 44, .03, 1., back="lining") + sheet(lambda u, v: ((u - .5) * 1.5, -.50 - .10 * v, .455 - .02 * v), "trim", 12, 3, .036, .7)
    yield "the carpet: he takes hold of its end", view(20, [lord(bow=52, free_R=((.46, -.62, 1.02), (.42, -.52, .54)), free_L=((-.46, -.62, 1.02), (-.42, -.52, .54)), cap=(0, -.06, 1.05), tilt=(20, 0, 0), feet=((-.17, -.02, 0, 4), (.17, .06, 0, -4))), rug], up=110)
    yield "nobody in it: he looks down his own collar", view(45, [lord(bow=6, L=((.20, -.16, -.16), (-.12, -.31, .10)), R=((.20, -.16, -.16), (-.12, -.31, .10)), cap=(0, -.22, 1.12), tilt=(58, 0, 0), droop=1.2)])
    fold = gsum([box((1.05, .70, .13), "gown", .05, .02, 3, n=11).x((0, .42, .76)), box((.98, .40, .10), "lining", .05, .02, 4, n=9).x((0, .30, .87)), tube([(-.3, .02, .80), (-.05, -.06, .62), (.02, -.08, .38)], .026, "trim", 7, 3, .7), lathe([(.048, -.13), (.036, -.05), (.018, 0), (0, .005)], "trim", 12, .05, 1, 2).x((.02, -.08, .38)), cap().x((-.10, .34, .90))]); yield "the end: folded, the slippers side by side", view(20, [seat, fold, sl.x((-.13, -.42, 0)), sl.x((.13, -.42, 0))], up=80)
def portrait():
    """the same gown, just as empty"""
    kit.W, kit.H = 620, 600; a = view(45, [lord(R=((.30, .10, -.26), (.10, -.10, -.50)))], up=150, ground=(1., 0., 1.)); bg = ((a[..., 0] > .15) & (a[..., 1] < .35 * a[..., 0]) & (np.abs(a[..., 0] - a[..., 2]) < .12)).astype(np.uint8); bg = cv2.dilate(bg, np.ones((3, 3), np.uint8)); ys, xs = np.nonzero(bg == 0); h = 330; w = int(h / 1.28); y0 = ys.min() - 26; x0 = kit.W // 2 - w // 2 + 6; cut = np.s_[y0:y0 + h, x0:x0 + w]; a, bg = a[cut], bg[cut]
    Y, X = np.mgrid[0:h, 0:w]; v = 1.1 - .85 * np.hypot((X - w / 2) / w, (Y - h * .4) / h); col = np.array([.50, .36, .27]) * (v * (.85 + .3 * noise2(X / 30, Y / 30)))[..., None]; k = cv2.GaussianBlur(bg.astype(np.float32), (0, 0), .8)[..., None]; a = np.clip(a * 1.12, 0, 1) * (1 - k) + col * k; framed("portrait_dampley", np.dstack([np.clip(a * [1.03, .98, .88], 0, 1), np.ones((h, w))]), .82, 1.28, -4)
if __name__ == "__main__":
    if sys.argv[1] == "portrait": portrait(); sys.exit()
    cells = []
    for t, a in moves(): cells.append((t, a)); print(t, flush=True)
    n = 4; rows = (len(cells) + n - 1) // n; full = Image.new("RGB", (n * kit.W, rows * kit.H + 110), (77, 69, 79)); d = ImageDraw.Draw(full); f = lambda z: ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_hand.ttf"), z)
    for i, (t, a) in enumerate(cells): x, y = i % n * kit.W, i // n * kit.H; full.paste(Image.fromarray((a * 255).astype(np.uint8)), (x, y)); d.text((x + 22, y + 14), t, font=f(32), fill=(232, 216, 176))
    d.rectangle([0, rows * kit.H, n * kit.W, rows * kit.H + 110], fill=(30, 23, 30))
    for k, (t, c) in enumerate(LOOK.items()): x = 24 + k * 305; y = rows * kit.H + 18; d.rectangle([x, y, x + 100, y + 70], fill=c, outline=(120, 104, 110), width=3); d.text((x + 112, y + 6), t, font=f(26), fill=(232, 216, 176)); d.text((x + 112, y + 38), c, font=f(24), fill=(232, 216, 176))
    full.save(sys.argv[1], optimize=True)
