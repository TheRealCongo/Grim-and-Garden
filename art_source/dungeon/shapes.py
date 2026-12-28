"""Shapes for the mole cave, built from the shape kit of the game (gg.py) and painted by its recipe. Front looks to -y."""
from kit import *
from PIL import ImageDraw, ImageFont
mat("wood", "#86603f", "#54382d", ns=4, hatch=.4, var=.6); mat("wood2", "#6b4a38", "#432d2a", ns=5, hatch=.4); mat("endgrain", "#b08a5e", "#7e5b41", ns=9, rings=(6, .3, "#6b4a35")); mat("plank", "#9a734c", "#63463a", ns=5, var=.7)
mat("soil", "#5b4038", "#3a2830", var=.7, ns=7, hatch=.4); mat("soil2", "#75543f", "#4b3532", var=.7, ns=9, hatch=.4); mat("pale", "#dccfae", "#ab9778", var=.6, ns=4, hatch=.4); mat("pale2", "#c7b592", "#968265", var=.6, ns=5)
mat("turnip", "#8c5082", "#6a3a66", var=.5, ns=4, gloss=.35, hatch=.3); mat("turnipw", "#e4d9bf", "#c2ad98", var=.5, ns=5); mat("green", "#6f8a3f", "#48602f", ns=6); mat("root", "#cbb699", "#a58a70")
mat("felt", "#4b4358", "#312a3c", ns=6, hatch=.35); mat("band", "#8a2f3a", "#5b1f2c"); mat("tag", "#ead9b0", "#c7b088", var=.3); mat("rope", "#b8935c", "#86643f", rings=(30, .4, "#6d4f34"))
mat("brass", "#d2a243", "#8f6428", ns=4, gloss=.9, hatch=.3, var=.6); mat("brassd", "#a87d35", "#6f4c27", ns=5, gloss=.5); mat("iron", "#6a6672", "#45404e", ns=5, gloss=.35, var=.7); mat("rust", "#8b5a42", "#5c4247", ns=6, var=.9, gloss=.15)
mat("bone", "#e6dcc0", "#b8a688", ns=6); mat("cloth", "#d9d3c4", "#a7a3a6", ns=3, var=.5, hatch=.4); mat("wax", "#efe2bd", "#d3bd8c", ns=6, gloss=.4); mat("fire", "#ffd98a", "#ffb04a", emit=1., hatch=0, edge=0); mat("sack", "#a98d62", "#7a6148", ns=7, var=.6); mat("chain", "#8a8794", "#565263", gloss=.6)
mat("glow", "#ffe9b0", "#ffd68a", emit=.9, hatch=0, edge=.1)
def lump(m, r, seed, sq=.8, wob_=.16): return ball((r, r * .92, r * sq), m, 14, 9, wob_, seed, .9, p=.86)
def post(h=1.6, r=.085, seed=0, m="wood"): return tube([(0, 0, 0), (.02, .01, h * .5), (0, 0, h)], [r * 1.12, r * .94, r], m, 11, 5, wobble=.10, seed=seed)
def turnip(r=.13, seed=0):
    b = ball((r, r, r * .92), "turnip", 18, 12, .05, seed).x((0, 0, r * .9)); z = b.v[:, 2] / r; b.m = ["turnip" if z[f].mean() > .80 else "turnipw" for f in b.f]
    g = [b, tube([(0, 0, r * .12), (r * .15, -r * .3, r * .02), (r * .55, -r * .75, r * .04)], [r * .22, r * .1, .004], "turnipw", 7, 4, .6)]
    rr = np.random.RandomState(seed)
    for k in range(3): a = rr.uniform(0, 6.28); g.append(tube([(0, 0, r * 1.7), (.2 * r * math.cos(a), .2 * r * math.sin(a), r * 2.1), (.6 * r * math.cos(a), .6 * r * math.sin(a), r * 2.45)], [r * .11, r * .10, r * .05], "green", 6, 3, .6))
    return gsum(g)
def hat(r=.17, h=.30, band="band"): return lathe([(0, .0), (r * 1.62, .012), (r * 1.66, .035), (r * 1.02, .05)], "felt", 26, .02, 1, 1) + lathe([(r * 1.0, .04), (r * .94, h * .5), (r * 1.06, h), (r * .98, h + .02), (0, h + .012)], "felt", 26, .03, 2, 2) + lathe([(r * 1.03, .05), (r * 1.02, .05), (r * 1.0, .10), (r * .99, .10)], band, 26, .02, 3, 1, .5)
def label(text, w=.42, h=.17, size=70, ink=(83, 24, 12), bg="#ead9b0"):
    n = "label_" + text; W_, H_ = 480, int(480 * h / w); im = Image.new("RGBA", (W_, H_), tuple(int(v * 255) for v in hexc(bg)) + (255,)); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_hand.ttf"), size * 2); d.text((W_ / 2, H_ / 2 + 4), text, font=f, fill=ink + (255,), anchor="mm"); mat(n, "#ead9b0", tex=np.asarray(im, np.float32)[::-1] / 255, hatch=.1, edge=.1); mat("labelback", "#c7b088")
    return sheet(lambda U, V: ((U - .5) * w, 0 * U - .004 - .012 * np.sin(U * 5), (V - .5) * h), n, 8, 4, .012, .6, back="labelback")
def shelf(long=2.6, h=1.42, deep=.46, seed=0, boards=(.12, .56, 1.0)):
    g = []
    for s in (-1, 1):
        for y in (-deep / 2, deep / 2): g.append(box((.07, .07, h), "wood2", .015, .02, seed + s).x((s * long / 2, y, h / 2)))
    for k, z in enumerate(boards): g.append(box((long + .12, deep + .06, .05), "wood", .012, .018, seed + k).x((0, 0, z)))
    g += [box((long + .16, .05, .10), "wood2", .015, .02, seed + 9).x((0, deep / 2, h - .04)), tube([(-long / 2, deep / 2, .15), (long / 2, deep / 2, h - .1)], .03, "wood2", 6, 1)]; return gsum(g)
def mound(r=.4, h=.22, seed=0, a="soil", b="soil2", n=26):
    q = np.random.RandomState(seed); g = [ball((r, r, h), a, 24, 10, .12, seed).d(lambda v: np.stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], -.02)], -1))]
    for k in range(n): t = q.uniform(0, 6.28); d = r * math.sqrt(q.rand()) * 1.08; z = h * math.sqrt(max(1 - (d / r) ** 2, 0)); s = q.uniform(.04, .085) * (r / .4) ** .5; g.append(lump((a, b, a)[k % 3], s, k + seed).x((d * math.cos(t), d * math.sin(t), z * .95 + .01), (q.uniform(-30, 30), 0, q.uniform(0, 180))))
    return gsum(g)
def candle(h=.22, r=.045): return lathe([(0, 0), (r * 2.6, .0), (r * 2.4, .03), (r * 1.1, .035)], "brassd", 16, .02) + lathe([(r, .02), (r * .95, h * .7), (r * 1.05, h), (0, h - .01)], "wax", 12, .08, 3) + tube([(r * .9, 0, h), (r * 1.25, 0, h * .8), (r * 1.2, 0, h * .55)], [.016, .02, .012], "wax", 6, 3, .5) + ball((.026, .026, .06), "fire", 10, 8, 0, ink=.5).x((0, 0, h + .065))
def sack(r=.28, h=.5, seed=0):
    b = lathe([(r * .8, 0), (r * 1.05, h * .15), (r * 1.08, h * .45), (r * .78, h * .78), (r * .24, h * .92), (r * .36, h * 1.08), (r * .30, h * 1.10), (0, h * 1.02)], "sack", 20, .10, seed, 3); return b + tube([(r * .27 * math.cos(a), r * .27 * math.sin(a), h * .93) for a in np.linspace(0, 6.28, 14)], .022, "rope", 6, 1, .6)
mat("stave", "#8d6242", "#5e3f33", ns=4, stripe=(14, .10, "#33222a")); mat("slate", "#4d5158", "#343640", ns=5); mat("gold", "#eebd4e", "#b27a2e", ns=4, gloss=1., hatch=.2); mat("paper", "#e6d6ae", "#c2ab80", ns=6); mat("leather", "#7a3b38", "#4b252c", ns=6)
mat("dust", "#c2bdb4", "#938f97", ns=3.2, var=.8, hatch=.46, hf=13., crack=0); mat("door", "#6a3f34", "#472a2a", ns=4, hatch=.4); mat("doorl", "#83523f", "#5b382f", ns=5); mat("frame", "#7d5540", "#553731", ns=5)
mat("shade", "#f3d490", "#e2a95a", emit=.75, hatch=0, edge=.5, stripe=(12, .12, "#a8642f")); mat("tassel", "#c9a24a", "#8f6c2f", ns=9, stripe=(18, .3, "#7b5a28"))
mat("rock", "#918d8f", "#686469", var=.8, ns=2.6, hatch=.42, spots=("#74804a", 2.4, .60)); mat("rock2", "#a5a0a2", "#7a7579", var=.7, ns=4, hatch=.4); mat("dark", "#140d12", "#140d12", var=0, hatch=0, edge=0, flatlit=1., crack=0)
def brass_plate(text, w, h, size=84, m=None):
    """an engraved plate with four screws; it looks to -y"""
    n = m or "plate_" + text; W_ = 640; H_ = int(W_ * h / w); im = Image.new("RGBA", (W_, H_), (201, 156, 70, 255)); d = ImageDraw.Draw(im); d.rectangle([14, 14, W_ - 14, H_ - 14], outline=(92, 58, 34, 255), width=9); d.text((W_ / 2, H_ / 2 + 4), text, font=ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_headline.ttf"), size), fill=(50, 28, 26, 255), anchor="mm")
    for x in (36, W_ - 36):
        for y in (36, H_ - 36): d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(236, 204, 122, 255), outline=(70, 42, 30, 255), width=4)
    mat(n, "#c99c46", tex=np.asarray(im, np.float32)[::-1] / 255, hatch=.15, edge=.1, gloss=.5, crack=0); return sheet(lambda U, V: ((U - .5) * w, 0 * U, (V - .5) * h), n, 6, 4, .05, 1.1, back="brassd")
def staff_rock(wide=False):
    """a rock with a round hole in it that moles have made, and a brass plate over it. It looks to -y; whoever stands behind it is told so"""
    chop = lambda v: v * (1 - .16 * np.clip(np.sin(v[:, 0:1] * 5.1 + v[:, 2:3] * 3.7) * np.cos(v[:, 1:2] * 4.3), -.5, 1))
    g = [ball((1.28, 1.10, 1.50), "rock", 60, 40, .11, 5, 1.2, p=.80, fn=chop).x((.05, .35, .62)), ball((.72, .76, .92), "rock", 40, 28, .14, 9, 1.1, p=.8, fn=chop).x((1.12, .26, .34), (0, 8, 20)), ball((.70, .62, .66), "rock2", 36, 24, .14, 12, 1.1, p=.8, fn=chop).x((-1.06, .06, .28), (0, 0, 30)), ball((.36, .32, .30), "rock2", 24, 16, .15, 14, 1., p=.82).x((1.12, -.74, .16)), ball((.26, .24, .2), "rock2", 20, 14, .15, 15, 1., p=.82).x((-1.06, -.80, .10))]
    if wide: g = [ball((1.62, 1.12, 1.42), "rock", 60, 40, .11, 5, 1.2, p=.80, fn=chop).x((.05, .35, .62)), ball((.86, .80, .95), "rock", 40, 28, .14, 9, 1.1, p=.8, fn=chop).x((1.55, .30, .36), (0, 8, 20)), ball((.70, .62, .66), "rock2", 36, 24, .14, 12, 1.1, p=.8, fn=chop).x((-1.52, .10, .28), (0, 0, 30)), ball((.36, .32, .30), "rock2", 24, 16, .15, 14, 1., p=.82).x((1.30, -.76, .16)), ball((.26, .24, .2), "rock2", 20, 14, .15, 15, 1., p=.82).x((-1.12, -.80, .10))]
    f = -.98; R = .66; zc = .66                                     # the hole, a ring of stones round it, and a sill worn by feet
    g.append(lathe([(0, 0), (R, 0), (R, .02), (0, .02)], "dark", 40, 0, 0, 1, 0).x((0, f + .06, zc), (90, 0, 0)))
    for k in range(15): a = k / 15 * 6.283 + .1; g.append(box((.27 + .03 * (k % 3), .34, .21), ("rock2", "rock")[k % 3 == 0], .06, .03, k, .9).x((( R + .07) * math.cos(a), f - .02, zc + (R + .07) * math.sin(a)), (0, -math.degrees(a) + 90, 0)))
    g.append(tube([(.34 * math.cos(a) + .02, f - .02, zc - .10 + .30 * math.sin(a)) for a in (-.4, .3)], .001, "dark", 4, 1, 0))
    n = "staffplate"; im = Image.new("RGBA", (640, 200), (201, 156, 70, 255)); d = ImageDraw.Draw(im); d.rectangle([14, 14, 626, 186], outline=(92, 58, 34, 255), width=9); d.text((320, 104), "STAFF ONLY", font=ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_headline.ttf"), 84), fill=(50, 28, 26, 255), anchor="mm")
    for x in (36, 604):
        for y in (36, 164): d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(236, 204, 122, 255), outline=(70, 42, 30, 255), width=4)
    mat(n, "#c99c46", tex=np.asarray(im, np.float32)[::-1] / 255, hatch=.15, edge=.1, gloss=.5, crack=0); g.append(sheet(lambda U, V: ((U - .5) * 1.18, 0 * U, (V - .5) * .37), n, 6, 4, .05, 1.1, back="brassd").x((0, f - .22, zc + R + .36), (-6, -3, 0)))
    # seen from the side and from behind: the ring is the end of a short passage, the plate stands on two irons, and the back has a stone of its own for the second plate
    g.append(lathe([(R + .03, -1.05), (R + .15, -.80), (R + .16, -.40), (R + .13, -.02), (R + .02, 0)], "rock2", 30, .035, 6, 2).x((0, f + .05, zc), (90, 0, 0)))
    g += [tube([(s * .40, f + .02, zc + R - .06), (s * .41, f - .12, zc + R + .16), (s * .42, f - .16, zc + R + .48)], .034, "iron", 8, 3) for s in (-1, 1)]
    v = g[0].v; q = lambda z: v[(np.abs(v[:, 0]) < .40) & (np.abs(v[:, 2] - z) < .12), 1].max(); z = .84; tilt = math.degrees(math.atan2(q(z - .2) - q(z + .2), .4)); y = q(z)
    g += [box((1.36, .40, .54), "rock2", .07, .035, 21, .9, n=9).x((.03, y - .15, z), (-tilt, 4, 180)), brass_plate("OTHER SIDE", 1.18, .37).x((.03, y + .10, z + .01), (-tilt, 4, 180))]
    return gsum(g)
# --- from the pictures of The Weigh House and Dampley Hall (research/dungeons/pictures/source/things.py)
def prop_frame(wide=1.7, h=1.55, seed=0):
    """two posts, a beam on them, wedges and a rope"""
    b = tube([(-wide / 2 - .28, 0, h + .07), (0, .02, h + .10), (wide / 2 + .24, 0, h + .06)], [.10, .092, .10], "wood2", 11, 6, wobble=.1, seed=seed + 4)
    g = [post(h, .085, seed).x((-wide / 2, 0, 0)), post(h, .082, seed + 1).x((wide / 2, 0, 0)), b]
    for s in (-1, 1): g += [tube([(s * wide / 2, 0, h - .42), (s * (wide / 2 - .34), 0, h - .02)], .045, "wood", 8, 2, wobble=.08, seed=seed + 2), tube([(s * wide / 2 + .10 * math.cos(a), .10 * math.sin(a), h - .02 + .012 * a) for a in np.linspace(0, 12, 26)], .017, "rope", 6, 2, ink=.5), box((.26, .22, .07), "wood2", .02, .02, seed).x((s * wide / 2, 0, .03), (0, 0, 14 * s))]
    return gsum(g)
def bell(r=.13, m="brass"):  return lathe([(r * 1.1, 0), (r * 1.15, .015), (r * .8, r * .55), (r * .62, r * 1.3), (r * .3, r * 1.75), (0, r * 1.8)], m, 22, .01, 1, 2) + ball((r * .24,) * 3, "brassd", 10, 8, 0).x((0, 0, -.01)) + ball((r * .16, r * .16, r * .2), "brassd", 8, 6, 0).x((0, 0, r * 1.95))
def chain(a, b, sag=0., n=9, r=.045, m="chain"):
    a, b = arr(a), arr(b); g = []; q = [a + (b - a) * t - arr([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)]
    for i in range(n): c = (q[i] + q[i + 1]) / 2; d = q[i + 1] - q[i]; L = np.linalg.norm(d); f = frame_z(c, d, (1, 0, 0) if i % 2 else (.01, 1, .01)); g.append(tube([(r * math.cos(t), 0, (L * .62) * math.sin(t)) for t in np.linspace(0, 6.28, 9)[:-1]], r * .34, m, 6, 2, .6, closed=True).x(m=f))
    return gsum(g)
def weight(r=.22, h=.36, m="brass"): return lathe([(0, 0), (r * .98, 0), (r, .03), (r, h * .72), (r * .8, h * .82), (r * .3, h * .88), (r * .26, h), (r * .48, h * 1.12), (r * .42, h * 1.24), (0, h * 1.27)], m, 24, .012, 2, 2)
def glass_jar(path):
    """a jam jar one can see into, for something alive: a flat drawing that is laid over it"""
    S = 4; w, h = 150, 190; im = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(im); I = (26, 18, 26, 255); q = lambda *a: [v * S for v in a]
    d.rounded_rectangle(q(16, 40, 134, 182), 26 * S, fill=(196, 214, 190, 62), outline=I, width=6 * S); d.ellipse(q(24, 158, 126, 180), fill=(214, 226, 200, 70)); d.rounded_rectangle(q(26, 52, 38, 160), 6 * S, fill=(246, 246, 224, 150)); d.rounded_rectangle(q(43, 56, 48, 120), 2 * S, fill=(246, 246, 224, 110)); d.arc(q(24, 60, 126, 176), 20, 70, fill=(246, 246, 224, 150), width=4 * S)
    d.polygon(q(16, 34, 30, 12, 60, 5, 96, 6, 122, 13, 136, 36, 128, 50, 112, 42, 96, 52, 76, 44, 58, 53, 40, 43, 24, 51), fill=(166, 82, 78, 255), outline=I); d.line(q(16, 34, 30, 12, 60, 5, 96, 6, 122, 13, 136, 36, 128, 50, 112, 42, 96, 52, 76, 44, 58, 53, 40, 43, 24, 51, 16, 34), fill=I, width=5 * S, joint="curve"); d.line(q(24, 34, 128, 35), fill=(214, 190, 140, 255), width=6 * S)
    for x in range(36, 120, 20): d.line(q(x, 14, x - 4, 30), fill=(226, 200, 168, 255), width=4 * S)
    for x in (62, 78, 94): d.ellipse(q(x - 3, 20, x + 3, 26), fill=I)
    im.resize((w, h), Image.LANCZOS).save(path); return dict(path=path, anchor=(75, 178))
def barrel(r=.30, h=.72, seed=0): return lathe([(r * .84, 0), (r * .99, h * .3), (r * 1.02, h * .5), (r * .99, h * .7), (r * .84, h), (r * .76, h), (r * .74, h - .04), (0, h - .04)], "stave", 28, .015, seed, 2) + gsum([lathe([(r * k, z), (r * k + .012, z + .01), (r * k + .012, z + .05), (r * k, z + .06)], "rust", 28, .01, seed, 1, .6) for k, z in ((.90, .06), (1.01, h * .33), (1.01, h * .60), (.90, h - .12))])
def plate(w=1.7, sunk=0., ring=True):
    """a floor plate of iron in its frame, with rivets and a cross cast in it"""
    g = [box((w, w, .05), "iron", .012, .01, 3, n=9).x((0, 0, .035 - sunk))]
    for a in range(4): g.append(box((w + .34, .16, .09), "rust", .015, .015, a).x(m=M((0, 0, .035), (0, 0, 90 * a)) @ M((0, w / 2 + .09, 0))))
    for x in np.linspace(-w * .39, w * .39, 5):
        for y in np.linspace(-w * .39, w * .39, 5):
            if abs(abs(x) - abs(y)) < .01 or max(abs(x), abs(y)) > w * .3: g.append(ball((.045, .045, .024), "iron", 10, 6, 0, ink=.6).x((x, y, .062 - sunk)))
    for a in (45, -45): g.append(box((w * .9, .07, .03), "iron", .01, .01, 1, .7).x((0, 0, .06 - sunk), (0, 0, a)))
    if ring: g.append(lathe([(.21, 0), (.21, .03), (.15, .03), (.15, 0)], "brassd", 22, .01, 1, 1, .6).x((0, 0, .055 - sunk)))
    return gsum(g)
def grate(w=1.2):
    g = [box((w + .1, .10, .08), "rust", .012, .01, a).x(m=M((0, 0, .03), (0, 0, 90 * a)) @ M((0, w / 2, 0))) for a in range(4)]
    return gsum(g + [box((.05, w, .05), "iron", .01, .01, k, .7).x((x, 0, .03)) for k, x in enumerate(np.linspace(-w / 2, w / 2, 8)[1:-1])] + [box((w, .05, .04), "iron", .01, .01, 2, .7).x((0, 0, .02))])
def pan(r=1.35): return lathe([(0, .0), (r * .5, .01), (r * .86, .06), (r, .17), (r * 1.04, .175), (r * .97, .19), (r * .84, .10), (r * .5, .06), (0, .055)], "brass", 48, .008, 3, 1)
def great_scale(arm=2.2, h=3.0, tip=.42, r=1.32):
    """the beam lies along x. Gives the shape and where the two pans hang: (x, z)"""
    a = math.atan2(tip, arm); g = [box((1.15, 1.15, .16), "wood2", .03, .02, 1).x((0, 0, .08)), box((.84, .84, .16), "wood", .03, .02, 2).x((0, 0, .24)), lathe([(.30, .30), (.20, .42), (.13, .62), (.11, h * .5), (.17, h * .53), (.17, h * .56), (.11, h * .6), (.10, h - .2), (.20, h - .1), (.20, h), (.12, h + .05)], "iron", 20, .012, 4, 1)]
    P0 = arr([0, 0, h + .02]); L = arr([-arm * math.cos(a), 0, h + arm * math.sin(a)]); R = arr([arm * math.cos(a), 0, h - arm * math.sin(a)]); up = lambda p, k: p + arr([0, 0, k])
    g += [tube([L, up((L + P0) / 2, .13), P0, up((R + P0) / 2, .13), R], [.055, .10, .15, .10, .055], "brass", 12, 7, 1., .7), lathe([(0, -.05), (.24, -.05), (.24, .05), (0, .05)], "brassd", 24, 0, 1, 1).x((0, 0, h + .04), (90, 0, 0)), ball((.12, .12, .16), "brass", 14, 9, .02).x((0, 0, h + .36)), tube([(0, 0, h + .1), (0, 0, h + .3)], .035, "brass", 8, 1)]
    out = []
    for e, z in ((L, .95), (R, .22)):
        g.append(ball((.09,) * 3, "brassd", 12, 8, 0).x(tuple(e))); g.append(pan(r).x((e[0], 0, z)))
        for t in (30, 150, 270): g.append(chain((e[0], 0, e[2] - .04), (e[0] + r * .98 * math.cos(math.radians(t)), r * .98 * math.sin(math.radians(t)), z + .18), 0, max(7, int((e[2] - z) * 6)), .055, "brassd"))
        out.append((e[0], z + .06))
    return gsum(g), out
def counter(w=2.2, h=.86, d=.62):
    g = [box((w, d, h - .06), "wood2", .02, .015, 1).x((0, 0, (h - .06) / 2)), box((w + .16, d + .16, .07), "wood", .02, .02, 2).x((0, 0, h - .03))]
    for x in np.linspace(-w / 2 + .3, w / 2 - .3, 4): g.append(box((w / 4 - .14, .03, h - .34), "wood", .012, .01, 3, .7).x((x, -d / 2 - .005, h * .46)))
    return gsum(g)
def book(w=.36, d=.27, h=.08, m="leather"): return box((w, d, h), m, .012, .01, 1) + box((w - .03, d - .02, h - .035), "paper", .008, 0, 2, .5).x((.022, -.004, 0))
def small_scale(k=.42):
    g, o = great_scale(1., 1.45, .16, .42); g = g.x(sc=k); return g
def ring_round(model, pose, frame, x0, size, tilt=0., lift=.03):
    """a line round somebody's body, x0 before his middle: for a chain"""
    p = zup(model.posed(pose, frame)[0]); q = p[np.abs(p[:, 0] - x0) < .035][:, 1:]; c = q.mean(0); a = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]); d = np.hypot(*(q - c).T); o = []
    for t in np.linspace(-math.pi, math.pi, 41)[:-1]:
        w = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi) < .16; r = np.percentile(d[w], 92) if w.any() else np.nan; o.append((x0 + tilt * math.sin(t), c[0] + (r + lift) * math.cos(t), c[1] + (r + lift) * math.sin(t)))
    o = arr(o); ok = ~np.isnan(o[:, 1]); return o[ok] * size
def steam(path, seed=0):
    w, h = 260, 420; X, Y = np.meshgrid(np.arange(w), np.arange(h)); t = 1 - Y / h; off = 34 * np.sin(t * 7 + seed) * t; q = 1 - np.abs(X - w / 2 - off) / (28 + 74 * t); n = noise2(X / 42 + seed * 3, Y / 60 + seed); a = np.clip(ss(q, 0, .55) * (.35 + .9 * n) - .10, 0, 1) * ss(t, .03, .62) * (1 - ss(t, .62, 1.)) * .62
    im = np.dstack([np.full((h, w), v) for v in (214, 220, 208)] + [a * 255]).astype(np.uint8); Image.fromarray(im, "RGBA").save(path); return dict(path=path, anchor=(w / 2, h - 6))
def pit(x0, y0, x1, y1, wall):
    """a hole down into the cellar, for land(under=...): one sees its far walls, and then nothing"""
    def fn(x, y, c):
        w_ = .10 * (noise2(x * 1.7, y * 1.7) - .5) + .10 * (noise2(x * 5, y * 5 + 3) - .5); ins = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)) + w_; q = ins > 0
        dx, dy = x - x0, y - y0; back = np.minimum(dx, dy); down = back * 2 / 1.732 * 1.0                                          # straight up on the screen until the rim
        u = np.where(dx < dy, y, x); pt = sample(wall, (u / 6.03).astype(np.float32), np.clip(.10 + down / 1.9, 0, .99).astype(np.float32)); dark = 1 - ss(down, .12, 1.25); o = c.copy(); p = pt * (dark * .85)[:, None] * np.array([.9, .86, .95], np.float32); fl = np.exp(-((x - (x0 + x1) / 2 - .5) ** 2 + (y - (y0 + y1) / 2 - .5) ** 2) / 1.1) * .07; p = p + fl[:, None] * np.array([1., .8, .55], np.float32)
        o[q] = p[q]; e = ss(.075 - np.abs(ins), 0, .035)[:, None]; o = o * (1 - e * .9) + np.array([.07, .04, .05], np.float32) * e * .9; r = (ss(.42 + ins, 0, .4) * (ins < 0))[:, None]; return o * (1 - .40 * r)
    return fn
for n_, a_, b_ in (("wire_r", "#b8433a", "#7c2b2c"), ("wire_b", "#4b7ba6", "#345470"), ("wire_g", "#b99a3c", "#7e672c")): mat(n_, a_, b_, ns=6, hatch=.25)
def wall_tex(name, im): mat(name, "#888888", tex=im, hatch=.0, edge=0, flatlit=.55, tn=0, crack=0)
def flat_on_wall(w, h, m, th=.02): return sheet(lambda U, V: ((U - .5) * w, 0 * U, (V - .5) * h), m, 3, 3, th, .8)
def door(state=0., w=1.16, h=1.86, inside="inside"):
    """a staff door without a handle, in its frame; state: how far it stands open, in degrees"""
    g = [box((.15, .20, h + .06), "frame", .02, .01, 1).x((-w / 2 - .06, 0, h / 2)), box((.15, .20, h + .06), "frame", .02, .01, 2).x((w / 2 + .06, 0, h / 2)), box((w + .46, .24, .17), "frame", .025, .01, 3).x((0, -.01, h + .08)), box((w + .60, .30, .05), "doorl", .015, .005, 4).x((0, -.02, h + .185)), box((w, .16, .05), "wood2", .01, .005, 5).x((0, -.02, .02))]
    leaf_ = [box((w, .07, h), "door", .012, .008, 6, n=9).x((w / 2, 0, h / 2))]
    for z, k in ((h * .26, h * .34), (h * .70, h * .40)):
        for x in (w * .28, w * .72):
            for sd in (-1, 1): leaf_ += [box((w * .34, .03, k), "doorl", .012, .004, 7, .8).x((x, sd * .038, z)), box((w * .24, .02, k - .14), "door", .01, .004, 8, .6).x((x, sd * .056, z))]
    leaf_ += [box((w * .8, .02, .13), "brassd", .008, .004, 9, .6).x((w / 2, sd * .042, .13)) for sd in (-1, 1)]
    if state: g.append(flat_on_wall(w, h, inside).x((0, .035, h / 2)))
    return gsum(g + [gsum(leaf_).x((-w / 2, -.02 - .05 * (state > 0), 0), (0, 0, -state))])
def bell_on_spring(turn=0, m="brass"): return tube([(0, .10, .06), (0, .02, .13), (0, -.08, .10), (0, -.13, 0), (0, -.12, -.06)], .014, "iron", 6, 4, .6) + bell(.115, m).x((0, -.12, -.30), (0, turn, 0)) + ball((.05, .03, .05), "brassd", 10, 6, 0).x((0, .06, .06))
def rope(m, h=1.25): return tube([(0, 0, 0), (.015, -.01, -h * .3), (-.012, 0, -h * .65), (0, 0, -h)], .026, m, 8, 6, .7) + ball((.05, .05, .05), m, 10, 8, 0).x((0, 0, -h - .02)) + lathe([(.075, -h - .26), (.062, -h - .12), (.035, -h - .05), (0, -h - .04)], "tassel", 14, .04, 1, 2)
def wire(pts, m): return tube(pts, .013, m, 6, 1, .55)
def draped(a, b, h, top=None, seed=0, flare=.16, folds=11, nt=110, nr=26):
    """a dust sheet over something: a, b half its length and width; top(x, y) lifts what is above the edge"""
    r_ = np.random.RandomState(seed); ph = r_.uniform(0, 6.28, 3); T = np.linspace(0, 2 * math.pi, nt, endpoint=False); V = []
    sup = lambda t: 1 / (np.abs(np.cos(t)) ** 5 + np.abs(np.sin(t)) ** 5) ** .2; f = np.sin(folds * T + ph[0]) + .55 * np.sin((folds * 2 - 3) * T + ph[1]) + .4 * np.sin(4 * T + ph[2]); up = top or (lambda x, y: 0 * x)
    for u in np.linspace(0, 1, nr // 2): k = u * sup(T); x, y = a * k * np.cos(T), b * k * np.sin(T); V.append(np.stack([x, y, h + up(x, y) + .008 * f * u - .02 * u ** 6], -1))
    ex, ey = a * sup(T) * np.cos(T), b * sup(T) * np.sin(T); z0 = h + up(ex, ey) - .02; hem = .05 + .035 * np.sin(5 * T + ph[2])
    for u in np.linspace(0, 1, nr // 2 + 1)[1:]: o = .035 * math.sin(min(u * 4, 1.57)) + flare * u ** 1.3 + .078 * f * u ** .7; V.append(np.stack([ex + np.cos(T) * o, ey + np.sin(T) * o, z0 * (1 - u) + hem * u], -1))
    v = np.vstack(V); n = len(V); return Geo(v, gg.clean(v, gg.grid_faces(n, nt, True)), "dust", None, 1.)
def lamp_table():
    g = [lathe([(.30, .60), (.32, .62), (.32, .66), (0, .66)], "wood", 24, .01, 1, 1)] + [tube([(.20 * math.cos(a), .20 * math.sin(a), .62), (.15 * math.cos(a), .15 * math.sin(a), .3), (.25 * math.cos(a), .25 * math.sin(a), .02)], [.035, .024, .03], "wood2", 8, 4) for a in (.5, 2.6, 4.7)]
    return gsum(g + [lathe([(.11, .66), (.10, .69), (.035, .72), (.05, .80), (.03, .92), (.03, 1.0)], "brass", 16, .01, 2, 2), lathe([(.24, .96), (.25, .97), (.13, 1.24), (.12, 1.24)], "shade", 26, .01, 3, 1), ball((.03, .03, .05), "glow", 8, 6, 0).x((0, 0, 1.25))])
def hall_floor(yc, half, F_, hall, tile=.5):
    """chequered stone, a runner on it; hall(x, y) says where that is"""
    A, B = dull3("#b9ab93"), dull3("#4a4650"); C1, C2, C3 = dull3("#6c3239") * .92, dull3("#4b2430"), dull3("#a88a52")
    def fn(x, y, c):
        q = hall(x, y); i, j = np.floor(x / tile), np.floor(y / tile); fx, fy = (x / tile) % 1, (y / tile) % 1; h = np.modf(np.abs(np.sin(i * 127.1 + j * 311.7) * 43758.5))[0]; n = noise2(x * 6, y * 6); n1 = noise2(x * .8, y * .8 + 4)
        t = np.where((((i + j) % 2) == 0)[:, None], A, B) * (.80 + .22 * h + .24 * (n - .5) - .26 * ss(n1, .55, .8))[:, None]; e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * tile; k = np.abs((x * (h - .5) * 2 + y) * 1.7 % 1 - .5) + .5 * (n - .5); cr = ss(.030 - np.abs(k), 0, .02) * (h > .80)
        t = t * (1 - np.maximum(ss(.022 - e, 0, .014), cr) * .82)[:, None]; lost = (h < .045) | ((h < .16) & (n1 > .66)); t = np.where(lost[:, None], np.array([.24, .17, .15], np.float32) * (.6 + .9 * n[:, None]), t); t = t * (1 - .55 * (lost * ss(.075 - e, 0, .06)))[:, None]
        t = t * (1 - .34 * ss(noise2(x * 2.1 + 9, y * 2.1), .52, .72))[:, None]; o = np.where(q[:, None], t.astype(np.float32), c)
        d = np.abs(y - yc) + .03 * (noise2(x * 3, y * 0 + 2) - .5); w = np.where(np.abs(((x * 1.6) % 1) - .5) + np.abs((y - yc) / half * 1.1) < .42, 1., 0); lz = np.abs(((x * 1.6) % 1) - .5) + np.abs((y - yc) / half * 1.1); r = np.where(w[:, None] > 0, C1 * .80, C1); r = np.where((np.abs(lz - .42) < .035)[:, None], C3 * .86, r); r = np.where((np.abs(lz - .20) < .03)[:, None], C3 * .70, r); r = np.where(((d > half - .24) & (d < half - .10))[:, None], C3, r); r = np.where((d >= half - .10)[:, None], C2, r); r = r * (.76 + .46 * n - .30 * ss(noise2(x * 1.1 + 5, y * 1.1), .55, .75) + .10 * np.sin(x * 90))[:, None]
        g = np.minimum(np.abs(d - half + .24), np.abs(d - half + .10)); r = r * (1 - .7 * ss(.016 - g, 0, .010))[:, None]; m = q & (d < half); o = np.where(m[:, None], r.astype(np.float32), o); b = q & (np.abs(d - half) < .022); o[b] = np.array([.08, .05, .07], np.float32); sh = q & (d >= half) & (d < half + .10); o[sh] *= .72; return o
    return fn
def dull3(h): return hexc(gg.tone(h, .15))
def pail(r=.19): return lathe([(r * .72, 0), (r, .30), (r * 1.06, .31), (r * 1.06, .335), (r * .97, .335), (r * .9, .24), (0, .235)], "iron", 24, .01, 1, 1) + tube([(r * math.cos(a), .02, .31 + r * .95 * math.sin(a) * .5) for a in np.linspace(0, math.pi, 9)], .012, "rust", 6, 2, .6)
def puddles(spots, seed=0):
    """what comes through the roof"""
    def fn(x, y, c):
        for px_, py_, r_ in spots:
            d = np.hypot(x - px_, y - py_) / r_ + .5 * (noise2(x * 2.2 + seed, y * 2.2) - .5) + .25 * (noise2(x * 7, y * 7) - .5); q = ss(1. - d, 0, .06)[:, None]; c = c * (1 - q) + (c * .42 + np.array([.05, .065, .085], np.float32)) * q
            e = ss(.035 - np.abs(d - .98), 0, .03)[:, None]; c = c * (1 - .55 * e); gl = (ss(.05 - np.abs(noise2(x * 1.6 + 4, y * 4.) - .5), 0, .035) * (d < .82) * .5)[:, None]; c = c + gl * np.array([.36, .38, .38], np.float32)
        return c
    return fn
def key(k=1.): return (tube([(.13 * math.cos(a), 0, .13 * math.sin(a)) for a in np.linspace(0, 6.28, 13)[:-1]], .034, "gold", 9, 2, .9, closed=True) + tube([(0, 0, -.13), (0, 0, -.52)], .036, "gold", 9, 2, .9) + box((.16, .05, .06), "gold", .012, .0, 1).x((.08, 0, -.48)) + box((.12, .05, .06), "gold", .012, .0, 1).x((.07, 0, -.37)) + ball((.055, .045, .055), "gold", 10, 7, 0).x((0, 0, -.14))).x(sc=k)
