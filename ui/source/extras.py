"""The ledger, the wardrobe, the four graves and the credits: python ui/source/extras.py [names].
Everything lands in ui/pictures/ as x_<name>.png, twice as large as it is shown. The clothes are in doll.py."""
import math
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageFilter
import paint
from nib import INK, Sheet, along, limb, place, spline
from paint import MOSS, OCHRE, PAPER, PLUM, RUST, SCRATCH, SOIL, TEAL, WALL, WOOD, grave, hairs, rag, soil_scratches, tower, tree
from pen import Page, curve, ellipse, move
from undertaker import SKIN, SKIN2, hand, oval, topper
from doll import BONE, BONE2, BRASS, BRASS2, blob, dot, leaf, poly, rose, stitches

PICTURES = {}
DUSK = (-0.5, -0.86)


def picture(f):
    PICTURES[f.__name__] = f
    return f


def moths(p, shape, color, gap=84, size=26):
    """Wallpaper. In a wardrobe it had to be moths."""
    xs, ys = [q[0] for q in shape], [q[1] for q in shape]
    with p.inside(shape):
        everything = []
        for row in range(int((max(ys) - min(ys)) / gap / 0.62) + 2):
            for col in range(int((max(xs) - min(xs)) / gap) + 2):
                x, y, t = min(xs) + col * gap + (gap / 2 if row % 2 else 0), min(ys) + row * gap * 0.62, p.rng.uniform(-9, 9)
                everything.append(move(curve([(0, -0.5), (0.1, -0.1), (0.07, 0.6), (-0.07, 0.6), (-0.1, -0.1)], True, 5), x, y, size, t))
                for s in (-1, 1):
                    everything.append(move(curve([(s * 0.1, -0.25), (s * 0.7, -0.62), (s * 0.98, -0.3), (s * 0.62, 0.06), (s * 0.12, 0.05)], True, 5), x, y, size, t))
                    everything.append(move(curve([(s * 0.12, 0.1), (s * 0.55, 0.14), (s * 0.5, 0.5), (s * 0.2, 0.42)], True, 5), x, y, size, t))
                    everything.append(move([(s * 0.03, -0.45), (s * 0.3, -0.85), (s * 0.25, -0.86), (0, -0.5)], x, y, size, t))
        p._strokes(everything, color)


@picture
def wardrobe_back():
    """Left the little stage he stands on, his heels at 215, 562; right three rows: hats on 200, coats from a rail at 218, tools on hooks at 396."""
    p = Page(1280, 720, PAPER, 301)
    wall = rag(p, curve([(-20, 86), (240, 74), (520, 92), (900, 76), (1300, 90)]) + [(1300, 640), (-20, 640)], 4)
    p.fill(wall, "9c8a5e")
    moths(p, wall, "8d7b53")
    # one hard wedge of light from somewhere above
    p.fill(rag(p, [(150, 74), (268, 74), (372, 566), (60, 566)], 2), "cdb67e", 0.6)
    for zone, a in (([(-10, 80), (120, 80), (40, 210), (-10, 330)], 48), ([(-10, 80), (80, 80), (-10, 220)], -42), ([(330, 90), (440, 90), (440, 300)], 130)):
        p.hatch(zone, a, 6, 1.2, keep=0.8)
    # the stage: two crates and good intentions
    top = curve([(28, 556), (120, 545), (310, 545), (404, 556), (392, 574), (216, 582), (40, 574)], True)
    side = [(40, 566), (392, 566), (380, 640), (52, 640)]
    p.fill(side, "5b3c33")
    with p.inside(side):
        p.hatch(side, 88, 7, 1.4, keep=0.8)
        for x in range(60, 392, 30):  # a tasselled cloth over it
            p.fill(curve([(x - 17, 566), (x + 17, 566), (x + 9, 600), (x, 607), (x - 9, 600)], True), PLUM if x // 30 % 2 else "6a4663")
            p.pen(curve([(x - 16, 566), (x - 9, 600), (x, 607), (x + 9, 600), (x + 16, 566)]), 2)
    p.fill(top, "8a5f43")
    with p.inside(top):
        p.hatch(top, 2, 6, 1.2, keep=0.7)
    p.outline(top, 3, again=2.4)
    # the wardrobe
    frame = rag(p, curve([(446, 108), (470, 92), (640, 84), (850, 60), (1060, 82), (1240, 92), (1262, 110)]) + [(1256, 640), (452, 640)], 1.6)
    p.fill(frame, "5b3a36")
    with p.inside(frame):
        p.hatch(frame, 88, 6, 1.3, keep=0.7)
    p.outline(frame, 4, again=3)
    for s in (-1, 1):  # curls, because a cabinet maker was paid by the hour
        p.pen(curve([(853 + s * 190, 84), (853 + s * 120, 58), (853 + s * 60, 54), (853 + s * 42, 72), (853 + s * 62, 80), (853 + s * 70, 68)]), 5)
    p.fill(ellipse(853, 58, 17, 15), OCHRE)
    p.outline(ellipse(853, 58, 17, 15), 2.6)
    inner = rag(p, [(468, 112), (1238, 108), (1236, 640), (470, 640)], 1.2)
    p.fill(inner, "3a2836")
    with p.inside(inner):
        paint.turnips(p, [(468, 108), (1238, 108), (1238, 640), (468, 640)], "433040", 64, 23)
        p.hatch([(468, 108), (560, 108), (500, 260), (468, 640)], 60, 7, 1.4, keep=0.7)
        p.hatch([(1160, 108), (1240, 108), (1240, 640), (1200, 640)], 118, 7, 1.4, keep=0.8)
    p.outline(inner, 3, again=2)
    for y, lip in ((201, 2), (380, -3)):
        board = [(466, y - lip), (1240, y + lip), (1240, y + 12 + lip), (466, y + 13 - lip)]
        p.fill(board, "8a5b3c")
        with p.inside(board):
            p.hatch(board, 2, 4, 1.1, keep=0.6)
        p.outline(board, 2.6, again=2)
    p.pen(curve([(468, 225), (850, 229), (1238, 224)]), 6.5, taper=(0, 0))
    p.pen(curve([(470, 223.5), (850, 227), (1236, 222.5)]), 2, BRASS, taper=(0, 0))
    bar = rag(p, curve([(-20, 604), (200, 594), (480, 606), (800, 592), (1060, 604), (1300, 594)]) + [(1300, 740), (-20, 740)], 3)
    p.fill(bar, paint.INK)
    hairs(p, curve([(-20, 604), (200, 594), (480, 606), (800, 592), (1060, 604), (1300, 594)]), 90)
    return p


@picture
def ledger_back():
    """A desk with the open book on it. Pages: 96..628 and 652..1184, from 40 to 660."""
    p = Page(1280, 720, "3d2b33", 302)
    for x in (-10, 236, 470, 742, 1010, 1300):  # boards
        p.pen([(x, -10), (x + 14, 360), (x - 6, 730)], 3.4)
    for zone, a in (([(-20, -20), (300, -20), (120, 300), (-20, 420)], 82), ([(980, 420), (1300, 260), (1300, 740), (900, 740)], 96), ([(-20, 560), (400, 600), (300, 740), (-20, 740)], 88), ([(900, -20), (1300, -20), (1300, 160)], 84)):
        p.hatch(zone, a, 6, 1.2, "2a1d26", keep=0.7)
    ring = ellipse(1232, 86, 40, 37)
    p.pen(ring, 5, "57324a", again=2)  # somebody put a glass down
    # an ink pot that has had an evening
    blot = rag(p, curve([(-20, 566), (30, 552), (62, 590), (70, 640), (40, 690), (-20, 700)], True), 2)
    p.fill(blot, paint.INK)
    for x, y, r in ((82, 560, 5), (92, 612, 3), (66, 704, 6)):
        p.fill(ellipse(x, y, r, r * 0.9), paint.INK)
    cover = rag(p, curve([(74, 30), (350, 24), (640, 40), (930, 24), (1206, 30)]) + curve([(1212, 360), (1206, 690)]) + curve([(930, 684), (640, 700), (350, 684), (74, 690)]) + curve([(68, 360), (74, 30)]), 1.4)
    p.fill(move(cover, 10, 13), paint.INK)
    p.fill(cover, "6b3a3a")
    with p.inside(cover):
        p.hatch(cover, 45, 6, 1.2, keep=0.7)
    p.outline(cover, 4, again=3)
    for k in range(4, 0, -1):  # the pages below
        left = curve([(94 - k * 2.4, 46), (360, 36 + k), (636, 56)]) + curve([(638, 670), (360, 652 + k * 3), (94 - k * 2.4, 664 + k * 3)])
        right = [(1280 - x, y) for x, y in left]
        for side in (left, right):
            p.fill(side, "bfae86" if k % 2 else "cdbd95")
            p.outline(side, 1.6, again=0.8)
    for flip in (False, True):
        half = curve([(94, 44), (240, 34), (420, 34), (560, 42), (640, 58)]) + curve([(640, 668), (560, 652), (420, 646), (240, 648), (94, 660)])
        half = [(1280 - x, y) for x, y in half] if flip else half
        p.fill(half, PAPER)
        with p.inside(half):
            fold = [(640, 40), (604, 40), (618, 350), (600, 670), (640, 670)] if not flip else [(640, 40), (690, 40), (664, 350), (694, 670), (640, 670)]
            p.hatch(fold, 90, 5, 1.1, SCRATCH, keep=0.8)
            corner = [(94, 560), (150, 660), (94, 664)] if not flip else [(1186, 540), (1186, 664), (1090, 660)]
            p.hatch(corner, 46, 6, 1.1, SCRATCH, keep=0.7)
        p.outline(half, 2.6, again=1.8)
    ribbon = [(664, 640), (682, 640), (690, 712), (676, 702), (664, 716)]
    p.fill(ribbon, RUST)
    p.outline(ribbon, 2.4)
    return p


@picture
def ledger_leaf():
    """One page on its way over: 544 x 630, fastened at its left edge."""
    p = Page(548, 632, seed=303)
    half = curve([(2, 24), (80, 8), (220, 2), (400, 4), (540, 14)]) + curve([(540, 622), (400, 612), (220, 610), (80, 618), (2, 630)])
    p.fill(half, PAPER)
    with p.inside(half):
        p.hatch([(0, 0), (50, 0), (24, 320), (54, 640), (0, 640)], 90, 5, 1.1, SCRATCH, keep=0.8)
    p.outline(half, 2.6, again=1.6)
    return p


@picture
def ledger_blot():
    """Has not been met yet: 100 x 100."""
    p = Page(100, 100, seed=304)
    q = rag(p, curve([(18, 56), (22, 28), (46, 14), (72, 22), (84, 48), (76, 76), (52, 88), (28, 78)], True), 2.4)
    p.fill(q, "8d7b6c")
    for x, y, r in ((10, 40, 3), (90, 72, 4), (60, 95, 3)):
        p.fill(ellipse(x, y, r, r), "8d7b6c")
    return p


# ---------------------------------------------------------------- four ways to be buried

@picture
def graves_back():
    p = Page(1280, 720, "c9b07c", 311)
    r = p.rng
    p.fill(rag(p, curve([(-20, -20), (300, 60), (520, 30), (760, 120), (1000, 90), (1300, 190)]) + [(1300, -20)], 4), PLUM, 0.8)
    p.fill(rag(p, curve([(520, -20), (760, 40), (980, 10), (1300, 80)]) + [(1300, -20)], 4), WALL, 0.75)
    moon = ellipse(1108, 104, 50, 48, wob=0.02, rng=r)
    p.fill(moon, BONE)
    p.outline(moon, 2, again=2.5)
    p.hatch(ellipse(1126, 112, 36, 40), 64, 5, 1, keep=0.6)
    for pts, c in (([(-20, 330), (160, 262), (330, 300), (520, 240), (760, 306), (980, 252), (1300, 320)], "8a8255"), ([(-20, 398), (220, 352), (430, 390), (700, 342), (930, 388), (1130, 350), (1300, 386)], "5f6440")):
        hill = curve(pts) + [(1300, 560), (-20, 560)]
        p.fill(hill, c)
        with p.inside(hill):
            p.hatch(hill, 76, 8, 1.1, keep=0.5)
        p.pen(curve(pts), 2.4, again=2)
    tree(p, 38, 442, 104, -80, 22)
    tree(p, 1256, 440, 96, -102, 20)
    line = [(-20, 446), (180, 434), (420, 450), (680, 436), (900, 450), (1100, 438), (1300, 446)]
    top = curve(line)
    soil = top + [(1300, 740), (-20, 740)]
    p.fill(soil, SOIL)
    soil_scratches(p, soil, ((-20, 470, 12, 15), (380, 480, -8, 17), (800, 474, 14, 15), (0, 610, -14, 19), (480, 630, 9, 19), (860, 620, -10, 17)))
    p.pen(top, 5, again=3)
    for i in range(170):
        x, y = top[r.randrange(6, len(top) - 6)]
        p.pen([(x, y + 2), (x + r.uniform(-7, 7), y - r.uniform(5, 15))], 1.7, taper=(0, 0.8))
    return p


def headstone(s, at, w, h, color="a5a6a2", dark="77788a", side=20, top="round"):
    """Its foot at 0, 0. Returns the front."""
    s.form([at([(w - 6, 0), (w - 4, -h * 0.55), (w - 8, -h * 0.72)]), at([(w - 8, -h * 0.72), (w + side * 0.4, -h * 0.74), (w + side - 4, -h * 0.62)]), at([(w + side - 4, -h * 0.62), (w + side, -h * 0.4), (w + side - 4, -4)]), at([(w + side - 4, -4), (w - 6, 0)])] if top == "broken" else [at([(w - 6, 0), (w - 4, -h * 0.6), (w - 8, -h * 0.78)]), at([(w - 8, -h * 0.78), (w * 0.4, -h + 2), (w + side - 10, -h * 0.82)]), at([(w + side - 10, -h * 0.82), (w + side, -h * 0.5), (w + side - 4, -4)]), at([(w + side - 4, -4), (w - 6, 0)])], "5a5768", "3c3949", 7, 0, (1.3, 4.4), skip=(3,))
    if top == "round":
        head = [at([(-w, -h * 0.7), (-w * 0.82, -h * 0.9), (-w * 0.3, -h), (w * 0.34, -h * 0.99), (w * 0.84, -h * 0.88), (w, -h * 0.68)])]
    else:
        head = [at([(-w, -h * 0.72), (-w * 1.08, -h * 0.8), (-w * 0.8, -h * 0.85)]), at([(-w * 0.8, -h * 0.85), (-w * 0.5, -h * 0.87), (0, -h * 1.02)]), at([(0, -h * 1.02), (w * 0.24, -h * 0.9), (w * 0.3, -h * 0.93)]), at([(w * 0.3, -h * 0.93), (w * 0.72, -h * 0.84), (w * 1.06, -h * 0.77)]), at([(w * 1.06, -h * 0.77), (w, -h * 0.68)])]
    f = s.form([at([(-w * 0.97, 0), (-w * 1.03, -h * 0.4), (-w, -h * (0.7 if top == "round" else 0.72))])] + head + [at([(w, -h * 0.68), (w * 1.03, -h * 0.36), (w * 0.96, 0)]), at([(w * 0.96, 0), (0, 5), (-w * 0.97, 0)])], color, dark, 8, 2.8, (1.4, 5))
    s.across(at([(w, -h * 0.7), (w * 1.02, -h * 0.4), (w * 0.96, -4)]), at([(w * 0.76, -h * 0.68), (w * 0.8, -h * 0.4), (w * 0.72, -4)]), 22, 1.4, (0, 0.9), f)
    return f


def turf(s, at, w, seed=0):
    m = s.form([at([(-w, 8), (-w * 0.9, -12), (-w * 0.6, -8), (-w * 0.4, -22), (-w * 0.1, -8), (w * 0.3, -16), (w * 0.6, -6), (w, 6)]), at([(w, 6), (0, 16), (-w, 8)])], "6d7d52", "414f3f", 6, 1.4, (1, 3), skip=(1,))
    for k in range(18):
        x = -w + 2 * w * (k + 0.5) / 18
        h = float(s.rng.uniform(9, 22))
        s.line(at([(x, 6), (x + 1, -h * 0.5), (x + h * 0.35, -h)]), 2.4, 1.6, 0.3)


def daisy(s, at, x, y, r, petals="e9dcb8", heart="c99b48", stalk=26):
    s.line(at([(x, y), (x - 3, y + stalk * 0.5), (x + 1, y + stalk)]), 3.2, 2.6, 2.6, ink="414f3f")
    for a in range(7):
        q = place(*at([(x, y)])[0], 1, a * 51.4 + 9)
        s.form([q([(0, -r * 0.2), (-r * 0.34, -r * 0.8), (0, -r * 1.12)]), q([(0, -r * 1.12), (r * 0.34, -r * 0.8), (0, -r * 0.2)])], petals, None, 0, 0, (0.8, 1.6))
    blob(s, *at([(x, y)])[0], r * 0.34, r * 0.32, heart, "8a6a32", 1.5, 0, (0.8, 1.6), 0)


@picture
def grave_easy():
    """260 x 330, all four stand at 130, 312; the name goes round 122, 170."""
    s = Sheet(260, 330, DUSK, seed=321)
    at = place(124, 306, 1, -2)
    headstone(s, at, 88, 206, "b3b09e", "858395")
    # somebody plumped up a pillow
    s.form([at([(-96, -4), (-100, -26), (-86, -44)]), at([(-86, -44), (-40, -36), (20, -46), (72, -40), (92, -48)]), at([(92, -48), (102, -28), (96, -2)]), at([(96, -2), (40, 6), (-20, -2), (-60, 6), (-96, -4)])], "c9b9c4", "8f7a94", 9, 2.2, (1.2, 4.4))
    for pts in ([(-86, -44), (-74, -32), (-60, -30)], [(92, -48), (78, -34), (64, -32)], [(-96, -4), (-80, -14), (-66, -14)], [(96, -2), (82, -12), (70, -12)], [(-20, -30), (0, -20), (24, -26)]):
        s.line(at(pts), 2.4, 1.4, 0.3)
    for x in (-60, -30, 0, 30, 58):
        s.line(at([(x, -10), (x + 5, -34)]), 5, 5, ink="a07a9a")
    turf(s, at, 118)
    daisy(s, at, -104, -46, 13, stalk=48)
    daisy(s, at, -82, -66, 10, "dcb9a4", stalk=66)
    daisy(s, at, 110, -52, 14, stalk=54)
    daisy(s, at, 92, -78, 9, "c9a9c4", stalk=76)
    return s


@picture
def grave_medium():
    s = Sheet(260, 330, DUSK, seed=322)
    at = place(122, 306, 1, 3)
    f = headstone(s, at, 90, 250)
    s.line(at([(-92, -190), (-74, -182), (-78, -168), (-62, -158)]), 3.6, 2.4, 1.6, 0.3, clip=f)
    # the usual skull, the usual wings
    k = place(*at([(0, -204)])[0], 0.62, 3)
    for side in (1, -1):
        w = lambda q: k([(side * a, b) for a, b in q])
        for n, (x, y) in enumerate(((78, -20), (80, -2), (66, 13))):
            s.form([w([(18, -4 + n * 4), (50, y - 12 + n * 2), (x, y)]), w([(x, y), (48, y + 7 - n), (16, 4 + n * 4)]), w([(16, 4 + n * 4), (18, -4 + n * 4)])], "b9bab4", "77788a", 3, 0.8, (0.8, 2.2), skip=(2,))
    s.form([k([(-20, 2), (-23, -16), (-12, -32), (10, -33), (23, -17), (20, 2)]), k([(20, 2), (12, 8), (11, 20)]), k([(11, 20), (0, 23), (-11, 20)]), k([(-11, 20), (-12, 8), (-20, 2)])], "c9c9c0", "8a8a98", 4, 1, (1, 2.8))
    for x in (-9, 9):
        dot(s, *k([(x, -9)])[0], 4, INK)
    # a trowel left behind
    s.rod(at([(78, -62), (88, -44)]), (9, 11), "9a6b42", "5c3b2a", 3, 1, (1, 3))
    s.line(at([(88, -44), (93, -34)]), 6, 6)
    s.form([at([(84, -32), (92, -38), (103, -38)]), at([(103, -38), (106, -16), (102, 4)]), at([(102, 4), (90, -10), (84, -32)])], "8f9aa6", "5b6372", 4, 1.2, (1, 3.2))
    turf(s, at, 112)
    return s


@picture
def grave_hard():
    s = Sheet(260, 330, DUSK, seed=323)
    at = place(126, 306, 1, -4)
    f = headstone(s, at, 86, 280, "8b8b92", "5c5b70", top="broken")
    for pts, w in (([(-30, -250), (-20, -226), (-36, -212), (-22, -196)], 5), ([(88, -126), (66, -116), (72, -98), (50, -92)], 4.4), ([(-88, -84), (-62, -76), (-68, -58), (-44, -46), (-50, -28)], 4.6)):
        s.line(at(pts), w, w * 0.7, w * 0.5, 0.3, clip=f)
    # brambles, and they are not decorative
    for pts, w in (([(-108, 6), (-84, -40), (-30, -52), (30, -36), (84, -60), (112, -112), (92, -146)], 10), ([(112, 8), (96, -26), (40, -20), (-30, -28), (-88, -78), (-112, -150), (-88, -196), (-100, -226)], 9)):
        q = spline(at(pts))
        s.ribbon(q, along((w + 4, w + 2, w * 0.6, 2.4), len(q)))
        s.ribbon(q, along((w, w - 2, w * 0.35, 0.6), len(q)), "5e5a3c")
        for i in range(10, len(q) - 8, 17):
            (x0, y0), (x1, y1) = q[i], q[i + 1]
            d = math.hypot(x1 - x0, y1 - y0) or 1
            side = 1 if i // 17 % 2 else -1
            nx, ny = -(y1 - y0) / d * side, (x1 - x0) / d * side
            s.form([[(x0 - (x1 - x0) / d * 4, y0 - (y1 - y0) / d * 4), (x0 + nx * 15, y0 + ny * 15)], [(x0 + nx * 15, y0 + ny * 15), (x0 + (x1 - x0) / d * 5, y0 + (y1 - y0) / d * 5)]], "b3a184", None, 0, 0, (1, 2.2))
    turf(s, at, 112)
    for x, y, t in ((-96, -14, -12), (100, -8, 9)):  # spikes
        q = place(*at([(x, y)])[0], 1, t)
        s.form([q([(-6, 14), (-5, -44), (0, -70)]), q([(0, -70), (6, -44), (7, 14)])], "3d3850", INK, 4, 1.4, (1, 3))
    rose(s, *at([(52, -40)])[0], 13)
    return s


@picture
def grave_hardcore():
    """No stone. A coffin, already open a crack; somebody is keeping it warm."""
    s = Sheet(260, 330, DUSK, seed=324)
    at = place(126, 306, 1, 1.5)
    s.form([at([(-58, 4), (-74, -110), (-88, -214)]), at([(-88, -214), (-52, -282)]), at([(-52, -282), (0, -288), (58, -283)]), at([(58, -283), (98, -214)]), at([(98, -214), (88, -110), (74, 4)]), at([(74, 4), (0, 10), (-58, 4)])], "120c14", None, 0, 0, (1.4, 5))
    lid = [at([(-66, 6), (-82, -110), (-96, -212)]), at([(-96, -212), (-60, -280)]), at([(-60, -280), (-6, -286), (44, -278)]), at([(44, -278), (80, -210)]), at([(80, -210), (70, -108), (56, 6)]), at([(56, 6), (0, 12), (-66, 6)])]
    m = s.form(lid, "6e4634", "432a28", 10, 2.6, (1.5, 5.2))
    for x in (-52, -18, 16, 46):
        s.line(at([(x * 1.05, -276), (x * 1.3, -200), (x, 4)]), 1.4, 2.4, 1.4, ink="432a28", clip=m)
    for x, y in ((-84, -204), (68, -204), (-54, -266), (38, -266), (-60, -12), (48, -12)):
        dot(s, *at([(x, y)])[0], 5, INK)
        dot(s, *at([(x - 0.8, y - 0.8)])[0], 3, "a9a1ae")
    for y in (-236, -58):  # iron bands: nobody is getting out again
        s.form([at([(-90, y + 6), (0, y + 10), (76, y + 4)]), at([(76, y + 4), (75, y + 19)]), at([(75, y + 19), (0, y + 25), (-89, y + 21)]), at([(-89, y + 21), (-90, y + 6)])], "5d5866", "393545", 5, 1.4, (1, 3.2))
        for x in (-70, -26, 18, 60):
            dot(s, *at([(x, y + 16)])[0], 3.4, INK)
    for k in range(4):  # fingers round the edge of the lid
        s.rod(at([(92, -96 + k * 11), (76, -99 + k * 11), (66, -92 + k * 11)]), (9, 8.4, 7), SKIN, SKIN2, 2.4, 0.8, (0.9, 2.8))
    # a candle nearly through
    s.form([at([(-116, 4), (-118, -22), (-114, -30)]), at([(-114, -30), (-104, -26), (-94, -31)]), at([(-94, -31), (-92, -18), (-95, 4)]), at([(-95, 4), (-106, 8), (-116, 4)])], BONE, BONE2, 5, 1.2, (1, 3.2))
    s.line(at([(-104, -28), (-104, -37)]), 2, 1.4)
    s.form([at([(-104, -34), (-111, -44), (-103, -62)]), at([(-103, -62), (-96, -46), (-104, -34)])], "e0a94a", "b36a30", 3, 0, (0.8, 2))
    turf(s, at, 120)
    return s


# ---------------------------------------------------------------- the credits

def edge(y, side, k):
    """The wall of the shaft; comes out the same 720 lower."""
    a = y / 720 * math.tau
    return (218 + 13 * math.sin(a * 2 + k) + 8 * math.sin(a * 5 + k * 2) + 4 * math.sin(a * 11 + k)) if side < 0 else (1062 - 14 * math.sin(a * 3 + k) - 7 * math.sin(a * 4 + k * 3) - 4 * math.sin(a * 9))


@picture
def credits_soil():
    """A piece of shaft, 1280 x 720, that goes on below itself. Pale, so that the game can tint it for every strata.
    The picture in the game has rough earth over this drawing: do not write it again without that."""
    p = Page(1280, 720, "8f7c80", 331)
    for x, y, a, g in ((-40, 60, 12, 15), (60, 230, -9, 17), (-60, 410, 14, 15), (40, 540, -12, 17), (930, 60, -12, 15), (860, 250, 9, 17), (960, 390, -14, 15), (900, 540, 11, 17)):
        zone = curve([(x, y), (x + 200, y - 26), (x + 440, y + 16), (x + 420, y + 110), (x + 160, y + 140), (x - 30, y + 80)], True)
        p.hatch(zone, a, g / 2.2, 1.2, "5f4f5a", keep=0.5, bend=5)
        p.hatch(zone, a + 70, g / 2, 1.0, "5f4f5a", keep=0.3, bend=4)
    for x, y, r in ((62, 180, 15), (238, 380, 10), (96, 660, 12), (1190, 130, 13), (1010, 330, 9), (1130, 640, 17), (300, 70, 8), (980, 690, 7)):
        q = ellipse(x, y, r, r * 0.72, p.rng.uniform(-30, 30), wob=0.07, rng=p.rng)
        p.fill(q, "b3a19c")
        with p.inside(q):
            p.hatch(move(q, r * 0.4, r * 0.3), 50, 4, 1.1, keep=0.8)
        p.outline(q, 2.2)
    left = [(edge(y, -1, 1), y) for y in range(-12, 740, 6)]
    right = [(edge(y, 1, 1), y) for y in range(-12, 740, 6)]
    p.fill(left + right[::-1], "201722")
    for side, line in ((-1, left), (1, right)):
        p.pen(line, 4.4, taper=(0, 0), shake=0)
        for i in range(8, len(line) - 8):  # loose strokes along the wall
            x, y = line[i]
            if 24 < y < 696:
                p.pen([(x - side * 3, y), (x + side * p.rng.uniform(10, 30), y + p.rng.uniform(-9, 9))], 1.7, taper=(0, 0.7))
    return p


@picture
def credits_top():
    """The surface, 1280 x 720; the soil begins at 560 and the hole is right in the middle.
    The picture in the game has stains and rough earth over this drawing: do not write it again without them."""
    p = Page(1280, 720, "8f7c80", 332)
    r = p.rng
    sky = curve([(-20, 560), (100, 546), (218, 556)]) + curve([(1062, 552), (1180, 544), (1300, 560)]) + [(1300, -20), (-20, -20)]
    p.fill(sky, OCHRE)
    with p.inside(sky):
        p.fill(rag(p, curve([(-20, -20), (240, 130), (520, 90), (800, 170), (1060, 120), (1300, 200)]) + [(1300, -20)], 4), "b98a7a")
        p.fill(rag(p, curve([(300, -20), (600, 60), (900, 20), (1300, 90)]) + [(1300, -20)], 4), PLUM)
        sun = ellipse(248, 330, 74, 72, wob=0.02, rng=r)
        p.fill(sun, "e9c77e")
        p.outline(sun, 2.2, again=2.5)
        for pts, c in (([(-20, 420), (180, 350), (420, 410), (700, 340), (960, 404), (1300, 330)], "8a8255"), ([(-20, 480), (240, 440), (520, 492), (800, 436), (1060, 486), (1300, 446)], "5f6440")):
            hill = curve(pts) + [(1300, 620), (-20, 620)]
            p.fill(hill, c)
            with p.inside(hill):
                p.hatch(hill, 76, 8, 1.1, keep=0.5)
            p.pen(curve(pts), 2.4, again=2)
        tower(p, 1086, 470)
    tree(p, 118, 556, 112, -84, 24)
    for x, y, s, t, k, c in ((186, 552, 28, -7, 0, TEAL), (1128, 552, 30, 9, 1, PLUM), (1222, 552, 42, -5, 2, TEAL)):
        grave(p, x, y, s, t, k, c)
    p.fill(curve([(192, 552), (640, 546), (1088, 550)]) + [(1074, 740), (212, 740)], "201722")
    left = [(edge(y, -1, 1) - max(0, 604 - y) * 0.4, y) for y in range(556, 740, 6)]
    right = [(edge(y, 1, 1) + max(0, 604 - y) * 0.4, y) for y in range(556, 740, 6)]
    ground = [curve([(-20, 560), (100, 546), (left[0][0], 556)]) + left + [(-20, 740)], curve([(right[0][0], 552), (1190, 544), (1300, 560)]) + [(1300, 740)] + right[::-1]]
    for g in ground:
        p.fill(g, "8f7c80")
        with p.inside(g):
            p.hatch(g, 12, 9, 1.2, "5f4f5a", keep=0.4, bend=5)
    for line in (left, right):
        p.pen(line, 4.4, taper=(0, 0), shake=0)
    for line in (curve([(-20, 560), (100, 546), (left[0][0], 556)]), curve([(right[0][0], 552), (1190, 544), (1300, 560)])):
        p.pen(line, 5, again=3)
        for i in range(70):
            x, y = line[r.randrange(1, len(line) - 1)]
            p.pen([(x, y + 2), (x + r.uniform(-7, 7), y - r.uniform(6, 18))], 1.8, taper=(0, 0.8))
    return p


@picture
def dug_soil():
    """Earth with things in it, 1280 x 720, for the timelapse: pale, and tinted a little darker with every layer. The middle stays calm."""
    p = Page(1280, 720, "84727a", 341)
    r = p.rng
    for x, y, a, g in ((-40, 90, 10, 16), (300, 60, -8, 19), (700, 110, 9, 18), (1000, 70, -12, 16), (-60, 330, -11, 17), (360, 300, 7, 21), (760, 340, -8, 20), (1020, 300, 12, 17), (-30, 540, 12, 15), (320, 560, -9, 18), (700, 540, 10, 18), (1010, 560, -10, 15)):
        zone = curve([(x, y), (x + 200, y - 26), (x + 420, y + 16), (x + 400, y + 120), (x + 160, y + 150), (x - 30, y + 80)], True)
        p.hatch(zone, a, g / 2, 1.1, "6a5963", keep=0.5, bend=6)
    for x, y, s in ((22, 96, 15), (1260, 128, 12), (18, 402, 11), (1262, 470, 17), (236, 618, 13), (900, 612, 11), (1010, 624, 9), (640, 606, 8), (520, 62, 8), (860, 48, 10)):
        q = ellipse(x, y, s, s * 0.72, r.uniform(-30, 30), wob=0.07, rng=r)
        p.fill(q, "a9979a")
        with p.inside(q):
            p.hatch(move(q, s * 0.4, s * 0.3), 50, 4, 1.1, keep=0.8)
        p.outline(q, 2.2)
    for x, y, turn, long in ((1190, 612, 14, 46), (76, 606, -24, 54), (1050, 44, 8, 40)):  # somebody's
        shaft = move([(-long / 2, -4), (long / 2, -4), (long / 2, 4), (-long / 2, 4)], x, y, 1, turn)
        knobs = [move(ellipse(side * long / 2, up * 5, 7, 6), x, y, 1, turn) for side in (-1, 1) for up in (-1, 1)]
        for part in knobs + [shaft]:
            p.outline(part, 5)
        for part in knobs + [shaft]:
            p.fill(part, BONE)
    for x, y, down in ((250, -6, 74), (1130, -6, 92), (420, -6, 40), (980, -6, 52)):  # roots from above
        p.pen(curve([(x, y), (x + 14, y + down * 0.4), (x - 5, y + down * 0.7), (x + 8, y + down)]), 5, "4a3a44", taper=(0, 0.9))
        p.pen(curve([(x + 10, y + down * 0.4), (x + 30, y + down * 0.6), (x + 34, y + down * 0.85)]), 3, "4a3a44", taper=(0, 0.9))
    return p


def gag(w, h, light=DUSK):
    def keep(f):
        def make():
            s = Sheet(w, h, light, "f0e0b8", 340 + len(f.__name__) * 3 + w % 7)
            f(s)
            return s
        PICTURES["gag_" + f.__name__] = make
        return f
    return keep


@gag(230, 240)
def congo(s):
    """A wind-up robot, holding up its payslip as proof."""
    tin, tin2 = "9aa3a0", "5f6c70"
    for x in (84, 124):
        poly(s, [(x - 10, 182), (x + 10, 182), (x + 12, 216), (x - 12, 216)], tin, tin2, 4, 1)
        s.form([[(x - 20, 226), (x - 16, 212), (x, 208), (x + 17, 213), (x + 22, 226)], [(x + 22, 226), (x, 229), (x - 20, 226)]], "7a4a3c", "4a2a28", 5, 1.4, (1, 3.6))
    s.line([(52, 150), (30, 150)], 8, 8)
    s.line([(52, 150), (32, 150)], 3.4, 3.4, ink=BRASS)
    for y in (136, 164):
        blob(s, 24, y, 10, 13, BRASS, BRASS2, 4, 0, (1, 3.2))
        dot(s, 24, y, 4, INK)
    s.rod([(56, 128), (40, 158), (52, 182)], (13, 11, 10), tin, tin2, 4, 1.2, (1, 3.4))
    poly(s, [(52, 108), (156, 104), (152, 186), (58, 188)], tin, tin2, 12, 2.4, (1.3, 4.6))
    poly(s, [(74, 124), (112, 122), (112, 150), (76, 152)], "d9c9a0", "a89668", 4, 0, (1, 2.4))  # a gauge
    s.line([(80, 146), (92, 132), (106, 144)], 1.4, 2, 1.4)
    s.line([(93, 148), (104, 130)], 3.4, 1.4, ink=RUST)
    for x, y in ((62, 116), (145, 113), (143, 177), (67, 179)):
        dot(s, x, y, 3.2, INK)
    s.rod([(104, 104), (104, 92)], (20, 18), tin2, INK, 4, 0, (1, 3))
    head = s.form([[(62, 92), (58, 60), (66, 40)], [(66, 40), (102, 30), (142, 38)], [(142, 38), (150, 62), (146, 90)], [(146, 90), (104, 97), (62, 92)]], tin, tin2, 11, 2.4, (1.3, 4.6))
    for x, r in ((84, 13), (124, 11)):
        blob(s, x, 60, r, r, "f0e2b8", "c9a052", 3, 0, (1.2, 3.4))
        dot(s, x + 3, 61, 3.4, INK)
    s.line([(70, 44), (92, 47)], 5, 4)
    s.line([(114, 48), (138, 41)], 4, 5)
    for x in range(84, 128, 8):
        s.line([(x, 77), (x, 87)], 2, 2)
    s.line([(80, 76), (130, 75)], 2.4, 2.4)
    s.line([(80, 88), (130, 87)], 2.4, 2.4)
    s.line([(103, 32), (105, 14)], 5, 4)
    blob(s, 105, 12, 7, 7, RUST, "5a2730", 3, 0, (1, 3))
    # the payslip
    poly(s, [(160, 26), (216, 20), (222, 92), (164, 98)], "e3d6b2", "b9a684", 5, 1, (1, 3))
    s.line([(168, 38), (208, 34)], 4.4, 4.4)
    for y in (50, 60, 70):
        s.line([(168, y), (212, y - 4)], 1.6, 1.6)
    s.line([(172, 84), (186, 78), (190, 88), (208, 78)], 1.8, 2.4, 1.4, ink=RUST)
    s.rod([(152, 124), (182, 128), (188, 98)], (13, 12, 10), tin, tin2, 4, 1.2, (1, 3.4))
    for a in (((186, 100), (178, 88), (182, 80)), ((190, 100), (198, 90), (194, 80))):
        s.rod(list(a), (7, 6, 4), tin, tin2, 2, 0.6, (0.9, 2.6))


@gag(240, 230)
def dirt(s):
    """The target, untouched; and everything next to it."""
    for a, b in (((74, 128), (48, 220)), ((132, 128), (160, 220))):
        s.rod([a, b], (9, 9), "9a6b42", "5c3b2a", 3, 1, (1, 3.4))
    for r, c, d in ((78, "e0d2ab", "a9957e"), (58, "a04526", "6a2c26"), (39, "e0d2ab", "a9957e"), (20, "a04526", "6a2c26")):
        blob(s, 102, 86, r, r * 0.98, c, d, r * 0.13, 0, (1.3, 4.2), 1.4 if r == 78 else 0)
    # one arrow in the leg, one in the ground, one in a hat that did not deserve it
    def arrow(x, y, t, long=74):
        at = place(x, y, 1, t)
        s.line(at([(0, 0), (0, -long)]), 5.4, 5.4)
        s.line(at([(0, 0), (0, -long)]), 2.4, 2.4, ink="b98d5c")
        for k in range(3):
            for sd in (-1, 1):
                s.form([at([(0, -long + 24 - k * 9), (sd * 12, -long + 12 - k * 9)]), at([(sd * 12, -long + 12 - k * 9), (sd * 11, -long + 3 - k * 9), (0, -long + 14 - k * 9)])], "8b5a80" if k % 2 else BONE, None, 0, 0, (0.9, 2))
    arrow(144, 172, 58, 72)
    arrow(192, 222, 9, 58)
    arrow(32, 222, -11, 64)
    s.line([(6, 224), (60, 221), (130, 226), (230, 221)], 1, 3.4, 3, 1)
    for x in (14, 60, 118, 176, 210):
        s.line([(x, 222), (x + 3, 214), (x + 8, 208)], 2.4, 1.6, 0.4)


@gag(250, 200)
def monkey(s):
    """Three graves, one tenant, one banana."""
    for i, (x, h, t) in enumerate(((52, 104, -7), (122, 122, 3), (194, 96, 9))):
        at = place(x, 180, 1, t)
        headstone(s, at, 27, h, "a5a6a2", "77788a", 9)
        for k in range(i + 1):
            s.line(at([(-9 + k * 9, -h * 0.72), (-10 + k * 9, -h * 0.46)]), 4.4, 3)
    s.line([(6, 184), (90, 180), (170, 185), (244, 181)], 1, 4, 3.4, 1)
    at = place(121, 54, 1, 3)
    peel, peel2, pith = "cfa84c", "94702f", "eadfb8"
    s.form([at([(2, -6), (24, -2), (40, 14), (44, 34)]), at([(44, 34), (34, 30), (22, 14), (4, 8)]), at([(4, 8), (2, -6)])], pith, "b8a27c", 4, 1, (1, 3.2))
    s.form([at([(-4, -6), (-28, -4), (-46, 16), (-50, 42)]), at([(-50, 42), (-38, 34), (-24, 14), (-2, 8)]), at([(-2, 8), (-4, -6)])], peel, peel2, 6, 1.4, (1.1, 3.8))
    s.form([at([(-9, -8), (-16, 14), (-12, 38), (0, 56)]), at([(0, 56), (13, 36), (14, 12), (8, -8)]), at([(8, -8), (0, -11), (-9, -8)])], peel, peel2, 7, 1.4, (1.1, 3.8))
    s.line(at([(-2, 0), (-4, 22), (0, 44)]), 1.4, 2.4, 0.6, ink=peel2)
    s.form([at([(-7, -6), (-5, -16), (-9, -22)]), at([(-9, -22), (3, -23)]), at([(3, -23), (4, -14), (7, -6)]), at([(7, -6), (0, -3), (-7, -6)])], "8a6a32", "5a4526", 3, 0.8, (1, 3.2))


@gag(240, 210)
def inky(s):
    """A pot of ink, a pencil, and a ruler with a very small measurement on it."""
    s.form([[(20, 190), (60, 172), (120, 178), (176, 170), (224, 186)], [(224, 186), (190, 204), (90, 206), (20, 190)]], INK, None, 0, 0, (1, 2))
    r = poly(s, [(20, 164), (214, 150), (216, 176), (22, 190)], "c9a566", "8f7040", 5, 1.4)
    for i in range(20):
        x = 28 + i * 9.4
        s.line([(x, 164 - i * 0.68), (x + 0.5, (175 if i % 5 == 0 else 170) - i * 0.68)], 1.6, 1.4, clip=r)
    s.line([(66, 146), (66, 158)], 2.6, 1.6, ink=RUST)
    s.line([(76, 145), (76, 157)], 2.6, 1.6, ink=RUST)
    s.line([(50, 152), (64, 151)], 2, 2.6, ink=RUST)
    s.line([(92, 149), (78, 150)], 2, 2.6, ink=RUST)
    pot = s.form([[(112, 154), (106, 110), (126, 92)], [(126, 92), (124, 74)], [(124, 74), (174, 72)], [(174, 72), (174, 90)], [(174, 90), (196, 108), (192, 152)], [(192, 152), (152, 161), (112, 154)]], "5d7f86", "3a525c", 11, 2.4, (1.3, 4.8))
    poly(s, [(118, 112), (182, 109), (181, 140), (120, 143)], "e3d6b2", "b9a684", 4, 0, (1, 2.6))
    s.line([(128, 126), (140, 118), (146, 132), (158, 116), (170, 128)], 1.6, 3.4, 3, 1.4)
    blob(s, 149, 73, 27, 7, "3a525c", None, 0, 0, (1.2, 3))
    dot(s, 149, 73, 19, INK, flat=0.24)
    s.line([(184, 92), (190, 112), (187, 132)], 6, 6, 3)
    dot(s, 187, 139, 4, INK)
    pen = place(150, 72, 1, 24)  # a dip pen
    s.form([pen([(-4, 0), (-7, -52), (0, -70)]), pen([(0, -70), (8, -50), (4, 0)])], "8b5a80", "553558", 4, 1.4, (1, 3.6))


@gag(240, 210)
def buttons(s):
    """Version one to version eleven."""
    paper, paper2 = "e0d3ae", "a99a86"
    def ball(x, y, r, k):
        pts = [(x + math.cos(a * math.tau / 9 + k) * r * (0.86 + 0.2 * ((a * 7 + int(k * 10)) % 3) / 2), y + math.sin(a * math.tau / 9 + k) * r * (0.86 + 0.2 * ((a * 5 + int(k * 10)) % 3) / 2)) for a in range(9)]
        poly(s, pts, paper, paper2, r * 0.3, 1.2, (1, 3.2))
        for a in range(3):
            q = pts[a * 3]
            s.line([q, ((q[0] + x) / 2 + 3, (q[1] + y) / 2 - 2), (x + a * 3 - 3, y + a * 2 - 2)], 2, 1.2, 0.4)
    for x, y, r, k in ((110, 62, 17, 0.4), (142, 56, 19, 1.3), (126, 40, 17, 2.1), (90, 76, 14, 0.9), (162, 76, 15, 2.6), (126, 72, 21, 0.7)):
        ball(x, y, r, k)
    b = s.form([[(80, 80), (90, 140), (96, 192)], [(96, 192), (128, 199), (162, 191)], [(162, 191), (168, 140), (178, 78)], [(178, 78), (128, 90), (80, 80)]], "7a5a5a", "4a3440", 14, 2.4, (1.3, 4.8))
    for i in range(6):
        s.line([(88 + i * 16, 84), (100 + i * 11.6, 194)], 1.8, 1.4, clip=b)
        s.line([(80, 100 + i * 17), (128, 108 + i * 17), (178, 98 + i * 17)], 1.4, 1.8, 1.4, clip=b)
    for x, y, r, k in ((38, 178, 20, 0.2), (66, 188, 14, 1.8), (200, 182, 19, 2.9), (222, 192, 11, 0.8), (188, 156, 13, 1.1)):
        ball(x, y, r, k)


@gag(250, 230)
def bones(s):
    """A gramophone, and an ear trumpet pointed the wrong way."""
    poly(s, [(54, 176), (176, 172), (182, 214), (50, 217)], "7a4f38", "4a2e28", 9, 2, (1.3, 4.6))
    for x in (74, 104, 134, 160):
        s.line([(x, 184), (x + 1, 206)], 1.8, 1.2)
    blob(s, 114, 172, 58, 10, INK, None, 0, 0, (1, 2))
    blob(s, 114, 169, 56, 9, "3d3646", "241f2c", 3, 0, (1, 2.6))
    blob(s, 114, 169, 15, 3.4, RUST, None, 0, 0, (0.8, 1.6), 0)
    s.line([(170, 168), (190, 150), (176, 122), (150, 112)], 14, 13, 12, 12)
    s.line([(170, 168), (190, 150), (176, 122), (150, 112)], 8, 7.4, 7, 7, ink=BRASS)
    horn = s.form([[(156, 104), (124, 88), (92, 40), (84, 8)], [(84, 8), (40, 30), (10, 66)], [(10, 66), (52, 82), (104, 116), (150, 120)], [(150, 120), (156, 104)]], "b98d48", "7a5a32", 12, 2.4, (1.4, 5), skip=(3,))
    for pts in ([(152, 110), (104, 88), (62, 18)], [(150, 114), (90, 96), (36, 38)], [(152, 107), (116, 82), (80, 14)]):
        s.line(pts, 1, 2.4, 1.8, clip=horn)
    s.form([[(84, 8), (58, 22), (10, 66)], [(10, 66), (34, 58), (70, 26), (84, 8)]], "3a2a2e", None, 0, 0, (1.4, 3.4))
    for x, y in ((210, 56), (230, 88), (206, 26)):  # not a note arrives
        s.line([(x - 6, y - 6), (x + 6, y + 6)], 4, 2.4)
        s.line([(x + 6, y - 6), (x - 6, y + 6)], 4, 2.4)


@gag(230, 240)
def dizzy(s):
    """A camera that has been round a few times."""
    for a, b in (((110, 140), (60, 230)), ((116, 140), (118, 234)), ((122, 140), (176, 228))):
        s.rod([a, b], (9, 7), "9a6b42", "5c3b2a", 3, 1, (1, 3.4))
    at = place(114, 100, 1, -14)
    poly(s, at([(-50, -34), (44, -34), (46, 34), (-50, 36)]), "5a4450", "352733", 10, 2.4, (1.3, 4.8))
    for k in range(5):  # bellows
        x = 46 + k * 9
        poly(s, at([(x, -26 + k * 2.4), (x + 9, -21 + k * 2.4), (x + 9, 22 - k * 2.4), (x, 27 - k * 2.4)]), "8b5a80" if k % 2 else "6a4663", None, 0, 0, (1, 2.8))
    poly(s, at([(91, -21), (104, -23), (104, 23), (91, 21)]), BRASS, BRASS2, 4, 1.2, (1.1, 3.4))
    s.form([at([(-50, -34), (-30, -50), (20, -48), (44, -34)]), at([(44, -34), (0, -30), (-50, -34)])], "2c2130", INK, 6, 1.2, (1.1, 3.6))
    s.form([at([(-50, -34), (-66, 0), (-74, 54), (-60, 60), (-50, 44), (-40, 58), (-36, -10), (-30, -32)]), at([(-30, -32), (-40, -36), (-50, -34)])], "2c2130", INK, 6, 1.2, (1.1, 3.6))
    # which way was left
    for turn, rx in ((0, 72), (30, 60)):
        q = [(110 + math.cos(a * 0.32 + turn) * rx * (1 - a * 0.02), 34 + math.sin(a * 0.32 + turn) * 17 * (1 - a * 0.02)) for a in range(15)]
        s.line(q, 0.8, 3.6, 2.6, ink=OCHRE)
        x, y = q[-1]
    s.form([[(176, 22), (194, 34)], [(194, 34), (172, 44)], [(172, 44), (176, 22)]], OCHRE, None, 0, 0, (1, 2.4))


@gag(260, 180)
def danny(s):
    """The donuts. One time."""
    lid = poly(s, [(40, 92), (62, 18), (226, 10), (220, 88)], "cbb58c", "927c60", 10, 2, (1.3, 4.6))
    s.line([(88, 44), (122, 36), (156, 46), (192, 34)], 2, 5, 5, 2, ink=RUST, clip=lid)
    s.line([(96, 62), (140, 58), (186, 60)], 2, 3, 2, ink=RUST, clip=lid)
    poly(s, [(40, 92), (220, 86), (226, 108), (34, 114)], "4a3530", None, 0, 0, (1.2, 3))
    def donut(x, y, r, icing, dark, bitten=False):
        m = blob(s, x, y, r, r * 0.62, "b98a52", "7a5638", r * 0.25, 0, (1.2, 4))
        top = blob(s, x, y - r * 0.12, r * 0.86, r * 0.46, icing, dark, r * 0.16, 0, (0.9, 2.4), 1)
        blob(s, x, y - r * 0.1, r * 0.3, r * 0.14, "4a3530", None, 0, 0, (1, 2.6), 0)
        for a in range(8):
            c, q = math.cos(a * 0.8 + x), math.sin(a * 0.8 + x)
            s.line([(x + c * r * 0.6 - 2, y - r * 0.12 + q * r * 0.32), (x + c * r * 0.6 + 2, y - r * 0.12 + q * r * 0.32 + 1.6)], 2.6, 2.6, ink=("e9dcb8", "a04526", "5f8283")[a % 3], clip=top)
    donut(92, 92, 34, "8b5a80", "5c3a5c")
    donut(168, 90, 34, "a86a5c", "6e3f3e")
    f = poly(s, [(32, 108), (228, 102), (222, 160), (42, 166)], "cbb58c", "927c60", 10, 2, (1.3, 4.6))
    s.line([(58, 124), (58, 150)], 1.6, 1.0, clip=f)
    s.line([(206, 120), (204, 148)], 1.6, 1.0, clip=f)
    for x, y in ((238, 166), (248, 158), (14, 168), (24, 172)):
        dot(s, x, y, 2.6, "b98a52")


@gag(230, 380)
def terrys(s):
    """Big Terry, and Small Terry, who is the ladder."""
    # Big Terry: mostly coat
    s.form([[(196, 370), (192, 250), (176, 150)], [(176, 150), (190, 110), (222, 98)], [(222, 98), (232, 240), (232, 372)], [(232, 372), (212, 374), (196, 370)]], "5f7472", "3a4c50", 12, 2, (1.4, 5))
    s.form([[(188, 92), (184, 60), (196, 40)], [(196, 40), (214, 34), (232, 40)], [(232, 40), (232, 98)], [(232, 98), (206, 104), (188, 92)]], SKIN, SKIN2, 7, 1.6, (1.2, 4))
    dot(s, 204, 66, 3.2, INK)
    s.line([(194, 56), (212, 58)], 5, 3)
    s.line([(196, 86), (212, 84)], 3, 1.6)
    s.form([[(180, 46), (190, 28), (212, 20), (232, 22)], [(232, 22), (232, 46)], [(232, 46), (200, 44), (180, 46)]], "6b3a3a", "432329", 6, 1.6, (1.2, 4))
    # Small Terry: rails, rungs, shoes, a cap
    for x0, x1 in ((60, 40), (112, 132)):
        s.rod([(x0, 66), ((x0 + x1) / 2, 200), (x1, 346)], (10, 11, 11), "a5784a", "6a4630", 4, 1.4, (1.1, 3.8))
    for i in range(7):
        y = 104 + i * 36
        k = (y - 66) / 280
        s.rod([(60 - 20 * k - 4, y), (112 + 20 * k + 4, y - 3)], (9, 9), "a5784a", "6a4630", 3, 1, (1, 3.4))
    for x, f in ((38, True), (134, False)):
        at = place(x, 356, 0.7, 0, f)
        s.form([at([(-12, -20), (-14, -4)]), at([(-14, -4), (12, 2), (46, 0), (60, -6)]), at([(60, -6), (34, -16), (12, -26)]), at([(12, -26), (0, -28), (-12, -20)])], "4e3428", "2e1d1a", 5, 1.4, (1.2, 4))
    s.form([[(56, 62), (54, 38), (68, 22)], [(68, 22), (88, 16), (108, 24), (118, 40), (116, 62)], [(116, 62), (86, 72), (56, 62)]], SKIN, SKIN2, 7, 1.6, (1.2, 4))
    for x in (76, 100):
        blob(s, x, 42, 7, 7.6, "f7f0d8", None, 0, 0, (0.9, 2.4), 0)
        dot(s, x + 1, 44, 2.4, INK)
    s.line([(76, 58), (88, 55), (100, 58)], 1.4, 2.8, 1.2)
    s.form([[(50, 30), (60, 12), (88, 4), (112, 12), (122, 28)], [(122, 28), (90, 24), (50, 30)]], "8b5a80", "553558", 6, 1.6, (1.2, 4))
    s.form([[(44, 34), (70, 24), (100, 26)], [(100, 26), (70, 34), (44, 34)]], "553558", None, 0, 0, (1, 3))
    # and the hand that holds him
    for k in range(4):
        s.rod([(168, 170 + k * 12), (140, 162 + k * 12), (112, 166 + k * 12)], (13, 12, 10), SKIN, SKIN2, 3, 1, (1, 3.4))
    s.form([[(160, 158), (186, 156), (200, 168)], [(200, 168), (200, 214), (176, 220)], [(176, 220), (160, 214), (160, 158)]], "5f7472", "3a4c50", 7, 1.6, (1.2, 4.2))


@gag(220, 230)
def doug(s):
    """Stunt digging. Went well until it stopped going well."""
    from undertaker import boot, trousers
    trousers(s, (88, 206), (80, 130), (60, 72), (17, 12, 10), 0.6)
    trousers(s, (124, 206), (134, 132), (158, 84), (17, 12, 10), 0.6)
    boot(s, place(58, 44, 0.95, 192, True))
    boot(s, place(164, 56, 0.95, 158))
    s.form([[(8, 218), (40, 196), (80, 188), (110, 198), (150, 186), (188, 198), (214, 218)], [(214, 218), (110, 228), (8, 218)]], "5d4452", "39293a", 9, 2, (1.3, 4.6))
    for x, y, r in ((30, 178, 5), (192, 172, 6), (204, 188, 3.6), (18, 192, 3.4)):
        blob(s, x, y, r, r * 0.8, "5d4452", "39293a", 2, 0, (1, 2.4), 0)


@gag(230, 220)
def barry(s):
    """The helmet did its job. It is fine."""
    at = place(106, 204, 1, -5)
    headstone(s, at, 52, 130, side=14)
    s.line(at([(-26, -66), (28, -68)]), 3.4, 3)
    s.line(at([(-20, -50), (18, -51)]), 2.6, 2)
    hat = place(*at([(2, -132)])[0], 1, -12)
    s.form([hat([(-46, 4), (-44, -22), (-22, -42), (4, -46)]), hat([(4, -46), (32, -40), (46, -18), (48, 4)]), hat([(48, 4), (0, 12), (-46, 4)])], "d0a23e", "8f6a2c", 11, 2.4, (1.3, 4.8))
    s.form([hat([(-8, -45), (-10, -20), (-6, 6)]), hat([(-6, 6), (8, 6)]), hat([(8, 6), (12, -20), (8, -47)]), hat([(8, -47), (0, -51), (-8, -45)])], "e0b95a", "a57c34", 4, 1.2, (1, 3))
    s.form([hat([(-56, 6), (-20, 4), (30, 2), (62, -2)]), hat([(62, -2), (40, 14), (-20, 18), (-56, 6)])], "d0a23e", "8f6a2c", 5, 1.6, (1.2, 4.2))
    q = place(166, 206, 0.8, 34)  # mind the
    s.rod(q([(0, 0), (0, -30)]), (6, 6), "9a6b42", "5c3b2a", 2, 0.8, (1, 3))
    s.form([q([(-32, -36), (0, -92)]), q([(0, -92), (32, -36)]), q([(32, -36), (-32, -36)])], "e0d2ab", "a9957e", 6, 1.6, (1.4, 4.8))
    s.line(q([(0, -74), (0, -54)]), 6, 3.4, ink=RUST)
    dot(s, *q([(0, -46)])[0], 3.4, RUST)
    s.line([(8, 208), (90, 204), (160, 210), (226, 205)], 1, 3.6, 3, 1)


@gag(190, 300)
def carol(s):
    """What the shovel cost, with every line in order."""
    paper, paper2 = "e3d6b2", "b9a684"
    slip = s.form([[(140, 10), (144, 78), (130, 138), (142, 198), (126, 250)], [(126, 250), (96, 264), (62, 262), (44, 248)], [(44, 248), (52, 200), (38, 140), (52, 80), (48, 12)], [(48, 12)] + [(48 + i * 9.2, 12 + (5 if i % 2 else -4)) for i in range(1, 10)] + [(140, 10)]], paper, paper2, 7, 1.8, (1.2, 4.4))
    s.form([[(44, 248), (62, 262), (96, 264), (126, 250)], [(126, 250), (140, 262), (134, 282)], [(134, 282), (92, 294), (52, 284), (38, 264), (44, 248)]], paper2, "8d7a66", 6, 1.2, (1.2, 4.2))
    s.line([(66, 34), (92, 32), (120, 33)], 5, 6, 5)
    for i in range(10):
        y = 54 + i * 17
        x = 62 + 7 * math.sin(y / 19)
        s.line([(x, y), (x + 30 + (i * 13) % 12, y - 1)], 2, 1.6)
        s.line([(x + 46, y - 1), (x + 57, y - 1.6)], 2.4, 2, clip=slip)
    s.line([(66, 228), (128, 226)], 3, 3)
    s.line([(98, 240), (128, 238)], 4.4, 4.4, ink=RUST)
    for a in range(16):
        r = a * 0.42
        s.line([(110 + math.cos(r) * 27, 220 + math.sin(r) * 13), (110 + math.cos(r + 0.42) * 28, 220 + math.sin(r + 0.42) * 14)], 2.6, 2.6, ink=RUST)


@gag(250, 210)
def mildred(s):
    """The can has a knitted cosy. The skull is coming along nicely."""
    pot = s.form([[(158, 198), (150, 164), (146, 142)], [(146, 142), (190, 146), (234, 140)], [(234, 140), (230, 166), (222, 198)], [(222, 198), (190, 203), (158, 198)]], "a8623c", "6e3a2c", 9, 2, (1.3, 4.6))
    s.form([[(140, 128), (190, 134), (240, 127)], [(240, 127), (238, 146)], [(238, 146), (190, 152), (143, 146)], [(143, 146), (140, 128)]], "a8623c", "6e3a2c", 6, 1.6, (1.2, 4))
    s.line([(190, 130), (188, 108), (191, 92)], 6, 5, 5, ink="5f6e38")
    for t in (-64, 60):
        leaf(s, lambda p, t=t: place(190, 116, 0.62, t)(p), 44, 12)
    s.form([[(170, 84), (166, 60), (180, 44), (200, 43), (214, 60), (211, 84)], [(211, 84), (203, 90), (202, 102)], [(202, 102), (190, 105), (179, 102)], [(179, 102), (178, 90), (170, 84)]], BONE, BONE2, 6, 1.6, (1.2, 3.8))
    for x in (181, 200):
        blob(s, x, 68, 6, 7.4, INK, None, 0, 0, (0.6, 1), 0)
    s.line([(190, 78), (189, 84)], 3, 1)
    for x in (184, 190, 196):
        s.line([(x, 93), (x, 101)], 1.6, 1.2)
    # the can
    s.line([(52, 84), (30, 96), (24, 128), (44, 152)], 10, 11, 11, 10)
    s.line([(52, 84), (30, 96), (24, 128), (44, 152)], 5, 5.6, 5.6, 5, ink="6f9490")
    s.form([[(108, 132), (128, 100), (144, 66)], [(144, 66), (152, 70)], [(152, 70), (140, 112), (110, 156)], [(110, 156), (108, 132)]], "6f9490", "41605f", 5, 1.6, (1.2, 4), skip=(3,))
    poly(s, [(134, 62), (160, 72), (166, 58), (142, 46)], "6f9490", "41605f", 4, 1.4, (1.2, 3.8))
    c = s.form([[(42, 92), (40, 140), (44, 178)], [(44, 178), (78, 186), (112, 177)], [(112, 177), (114, 136), (110, 90)], [(110, 90), (76, 98), (42, 92)]], "9c5a64", "643444", 11, 2, (1.3, 4.6))
    for y in range(104, 182, 11):
        s.line([(38, y - 3), (76, y + 5), (116, y - 4)], 1.6, 2, 1.6, clip=c)
        for x in range(46, 112, 8):
            s.line([(x, y + 1), (x + 3, y + 7), (x + 7, y + 1)], 1, 1.2, 1, ink="d3a08a", clip=c)
    blob(s, 76, 90, 34, 7, "41605f", INK, 3, 0, (1.2, 3))
    for x, y in ((174, 24), (166, 38), (186, 30), (160, 26)):
        s.form([[(x, y - 7), (x - 3.6, y + 2), (x, y + 6)], [(x, y + 6), (x + 3.6, y + 2), (x, y - 7)]], "9cc4c2", None, 0, 0, (0.8, 1.8))


@gag(200, 170)
def kevin(s):
    """Kevin."""
    s.form([[(20, 150), (60, 138), (118, 136), (150, 120), (150, 92)], [(150, 92), (164, 78), (182, 90)], [(182, 90), (186, 126), (170, 150)], [(170, 150), (100, 158), (20, 150)]], "a59a72", "6c6450", 7, 2, (1.2, 4.4))
    shell = s.form([[(48, 138), (36, 98), (58, 58), (100, 46), (138, 68), (146, 110), (124, 138)], [(124, 138), (86, 146), (48, 138)]], "8b5a80", "553558", 13, 2.4, (1.4, 5))
    s.line([(92 + math.cos(a * 0.5) * (6 + a * 1.75), 98 + math.sin(a * 0.5) * (5 + a * 1.6)) for a in range(25)], 1.4, 5, 5.4, 4, clip=shell)
    for x, y in ((156, 50), (182, 54)):
        s.rod([(x + (8 if x < 170 else -4), 88), (x + 2, 70), (x, y)], (6, 5, 5), "a59a72", "6c6450", 2, 0.8, (1, 2.8))
        blob(s, x, y - 4, 8, 8.4, "f7f0d8", None, 0, 0, (1, 3))
        dot(s, x + 1, y - 3, 2.8, INK)
    s.line([(162, 110), (170, 113), (178, 110)], 1.2, 2.6, 1.2)
    s.form([[(146, 128), (160, 134)], [(160, 134), (150, 142)], [(150, 142), (146, 128)]], RUST, None, 0, 0, (1, 2.6))
    s.form([[(176, 128), (162, 134)], [(162, 134), (174, 142)], [(174, 142), (176, 128)]], RUST, None, 0, 0, (1, 2.6))
    dot(s, 161, 134, 3.4, INK)


def dull(color, much=0.2):
    """Half cartoon, half grim: every colour has been in the ground for a while."""
    return "".join(f"{round(int(color[i:i + 2], 16) * (1 - much) + m * much):02x}" for i, m in ((0, 0x7a), (2, 0x68), (4, 0x62)))


def soft(s, sides, color, dark, deep=14, line=2.0, more=(), clip=None, skip=(), glow=0.35):
    """A part with a round shadow and an even line, as the others look by now."""
    sides = [spline(q) for q in sides]
    whole = s.mask([q for side in sides for q in side])
    if clip:
        whole = ImageChops.multiply(whole, clip)
    color, dark = dull(color), dull(dark)
    s.lay(whole, color)
    lx, ly = s.light
    for tone, way, alpha in ((dark, 1, 0.9), ("f3e3bd", -0.45, glow)):
        shade = ImageChops.subtract(whole, s.moved(whole, lx * deep * way, ly * deep * way)).filter(ImageFilter.GaussianBlur(deep * 1.3))
        s.lay(ImageChops.multiply(shade, whole), tone, alpha)
    for q in more:
        s.lay(ImageChops.multiply(s.mask(spline(q + [q[0]])).filter(ImageFilter.GaussianBlur(6)), whole), dark, 0.8)
    for i, side in enumerate(sides):
        if line and i not in skip:
            s.line(side[::6] + side[-1:], line * 0.8, line, line * 1.15, line, line * 0.8, ink="2a1c27", clip=clip)
    return whole


def flat(s, pts, color, dark, deep=8, line=2.0, **more):
    """The same with straight sides and sharp corners."""
    return soft(s, [[a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b] for a, b in zip(pts, pts[1:] + pts[:1])], color, dark, deep, line, **more)


def stained(s):
    """Coarser paper than the pen drawings have."""
    r = np.random.default_rng(s.w)
    cloud = lambda q: np.asarray(Image.fromarray(r.normal(0, 1, (int(s.h / q) + 3, int(s.w / q) + 3)).astype(np.float32)).resize(s.size, Image.BICUBIC))
    s.grain = 1.0 + cloud(1.1) * 0.035 + cloud(5) * 0.03 + cloud(18) * 0.035


@gag(230, 280)
def phil(s):
    """The bottom, finished, with a sign. Nobody has been."""
    stained(s)
    earth = soft(s, [[(14, 24), (62, 14), (104, 18)], [(104, 18), (126, 18)], [(126, 18), (172, 13), (216, 26)], [(216, 26), (223, 90), (216, 160), (222, 226), (208, 268)], [(208, 268), (112, 275), (20, 266)], [(20, 266), (8, 200), (15, 120), (14, 24)]], "8b6353", "543846", 16)
    for pts, w in (([(14, 78), (60, 70), (104, 80)], 1.8), ([(126, 82), (170, 90), (218, 78)], 1.8), ([(14, 146), (50, 154), (88, 144)], 1.8), ([(146, 150), (184, 142), (217, 150)], 1.8), ([(12, 206), (34, 200), (50, 208)], 1.6), ([(186, 212), (202, 206), (219, 212)], 1.6)):
        s.line(pts, w * 0.5, w, w * 0.4, clip=earth)
    for x, y, a, b, t in ((44, 48, 11, 7, 10), (188, 56, 13, 8, -14), (36, 112, 12, 8, -8), (194, 120, 9, 7, 20), (30, 178, 9, 6, 14), (203, 184, 10, 7, -10), (152, 46, 6, 4, 0), (72, 104, 6, 4.4, 20)):
        soft(s, oval(x, y, a, b, t), "a5a09c", "6b6470", 5, 2)
    q = place(164, 116, 0.62, -34)  # somebody else's leg
    flat(s, q([(-22, -4), (22, -4), (22, 4), (-22, 4)]), BONE, BONE2, 3, 2.6)
    for side in (-1, 1):
        for up in (-1, 1):
            soft(s, oval(*q([(side * 24, up * 5)])[0], 4, 4), BONE, BONE2, 3, 1.6)
    turf = "6f7c4a"
    s.lay(ImageChops.multiply(s.mask(spline([(8, 8), (8, 36), (30, 29), (54, 33), (80, 27), (110, 32), (140, 27), (170, 34), (196, 28), (224, 37), (224, 8), (8, 8)])), earth), dull(turf))
    for i in range(34):  # grass, a long way up
        x = 17 + i * 6
        if not 102 < x < 129:
            s.lock([(x, 26 + (i * 7 % 5)), (x + (i * 5 % 7 - 3) * 0.6, 15), (x + (i * 5 % 7 - 3) * 1.5, 5 + i * 3 % 7)], 6.4, dull("7d8a50" if i % 3 else turf), dull("56623c"), (0.9, 1.5))
    # narrow all the way, and wider only where it comes nearer
    hole = soft(s, [[(108, 16), (106, 60), (102, 100), (97, 140), (88, 180), (74, 220), (62, 254)], [(62, 254), (90, 261), (116, 257), (144, 262), (170, 253)], [(170, 253), (158, 218), (145, 180), (136, 140), (130, 100), (126, 60), (123, 16)], [(123, 16), (108, 16)]], "33253a", "211927", 8, 2.2, skip=(3,), glow=0.0)
    fade = Image.linear_gradient("L").resize(s.size).point(lambda v: max(0, 255 - int(v * 1.75)))  # the daylight gives up half-way
    for wide in (4, 8):
        beam = s.mask([(111, 16), (120, 16), (116 + wide, 200), (114 - wide, 200)]).filter(ImageFilter.GaussianBlur(8))
        s.lay(ImageChops.multiply(ImageChops.multiply(beam, fade), hole), "f6e3a4", 0.42)
    for y, a, b in ((56, 106, 126), (84, 104, 129), (114, 101, 133), (146, 96, 138), (180, 88, 145), (214, 76, 157)):  # each spade's depth
        s.line([(a, y - 5), (a + 3, y + 1), (a + (b - a) * 0.3, y + 4)], 0.8, 2.0, 0.4, ink="755663", clip=hole)
        s.line([(b, y - 5), (b - 3, y + 1), (b - (b - a) * 0.3, y + 4)], 0.8, 2.0, 0.4, ink="755663", clip=hole)
    s.lay(s.mask(spline(oval(115.5, 17, 11, 5)[0])).filter(ImageFilter.GaussianBlur(7)), "fff2c0", 0.8)
    s.lay(s.mask(spline(oval(115.5, 17, 7.6, 3.2)[0])), "fff6d2")
    # floor and sign
    soft(s, [[(62, 254), (86, 244), (116, 248), (146, 243), (170, 253)], [(170, 253), (144, 262), (116, 257), (90, 261), (62, 254)]], "7a5548", "4a323e", 5, 2.2)
    post = place(113, 253, 0.9, 8)
    flat(s, post([(-5, 0), (5, 1), (4, -88), (-4, -90)]), "a5764c", "6b4636", 5)
    soft(s, [[(92, 255), (100, 244), (114, 241), (128, 246), (134, 255)], [(134, 255), (112, 259), (92, 255)]], "8b6353", "543846", 5, 2.2)
    b = place(*post([(0, -66)])[0], 0.86, -12)
    flat(s, b([(-52, -17), (38, -18), (57, 0), (39, 18), (-50, 16), (-46, 4)]), "c79a63", "86583f", 9)
    s.line(b([(-44, -9), (-10, -11), (34, -11)]), 0.6, 1.2, 0.4)
    s.line(b([(-40, 11), (0, 12), (32, 12)]), 0.4, 1.2, 0.6)
    x = -40
    for wide, strokes in ((11, [[(0, -7), (0, 7)], [(0, -7), (7, -5), (1, 0)], [(1, 0), (9, 3), (0, 7)]]), (13, [[(5, -7), (0, 0), (5, 7), (10, 0), (5, -7)]]), (12, [[(0, -7), (10, -7)], [(5, -7), (5, 7)]]), (12, [[(0, -7), (10, -7)], [(5, -7), (5, 7)]]), (13, [[(5, -7), (0, 0), (5, 7), (10, 0), (5, -7)]]), (13, [[(0, 7), (1, -7)], [(1, -7), (6, 2)], [(6, 2), (11, -7)], [(11, -7), (12, 7)]])):
        for line in strokes:
            s.line(b([(x + u, v) for u, v in line]), 2.7, 2.9, 2.7)
        x += wide + 1.6
    web, thread = b([(-50, 16)])[0], "cfc6c4"  # cobwebs: it has been open for a while
    ends = [(web[0] + 2, web[1] + 27), (web[0] + 14, web[1] + 22), (web[0] + 25, web[1] + 12), (web[0] + 33, web[1] - 4)]
    for e in ends:
        s.line([web, e], 1.1, 1.1, ink=thread)
    for k in (0.4, 0.68, 0.95):
        on = [(web[0] + (e[0] - web[0]) * k, web[1] + (e[1] - web[1]) * k) for e in ends]
        for u, v in zip(on, on[1:]):
            s.line([u, ((u[0] + v[0]) / 2 - 2, (u[1] + v[1]) / 2 - 2), v], 1, 1, 1, ink=thread)


@gag(250, 230)
def artie(s):
    """The report was thorough. So is the draught."""
    stained(s)
    s.lay(s.mask(spline(oval(136, 213, 108, 9)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    # the big report, page after page
    pages = flat(s, [(26, 184), (142, 178), (143, 207), (28, 214)], "e6d8b2", "a48f78", 6)
    for i in range(8):
        s.line([(28, 187 + i * 3.4), (86, 184 + i * 3.4), (143, 181 + i * 3.4)], 0.5, 1.1, 0.6, clip=pages, ink="6a5150")
    for x, y, t, c in ((112, 182, 4, RUST), (128, 181, -6, OCHRE)):  # what he still wants to look up
        flat(s, place(x, y, 1, t)([(-4, 0), (4, 0), (4, 19), (0, 14), (-4, 19)]), c, "5a2730", 2, 1.5)
    flat(s, [(22, 212), (146, 205), (147, 211), (23, 219)], "8b5a80", "553558", 4, 1.9)
    flat(s, [(22, 180), (145, 173), (146, 179), (23, 187)], "8b5a80", "553558", 4, 1.9)
    # a door, held open; it stands on the report
    flat(s, [(88, 6), (100, 12), (100, 178), (88, 173)], "6d4038", "43283a", 5)
    flat(s, [(8, 14), (88, 6), (88, 173), (8, 181)], "9a6350", "5c3a42", 14)
    for y0, y1 in ((24, 86), (100, 162)):
        for x0, x1 in ((18, 43), (53, 78)):
            up = lambda x, y: y - (x - 8) * 0.1 + 6
            flat(s, [(x0, up(x0, y0)), (x1, up(x1, y0)), (x1, up(x1, y1)), (x0, up(x0, y1))], "84503f", "9a6350", 4, 1.5, glow=0)
    soft(s, oval(81, 99, 5.8, 5.8), BRASS, BRASS2, 5)
    for x, y, long in ((106, 60, 12), (108, 76, 17), (106, 92, 10)):  # the draught
        s.line([(x, y), (x + long * 0.6, y - 3), (x + long, y + 1)], 0.6, 1.5, 0.5, ink="a5908f")
    # Artie: scale over scale, the lowest in front
    green, green2 = "93a263", "51643f"
    def scale(x, y, w, h, t, c=green, c2=green2):
        at = place(x, y, 1, t)
        m = soft(s, [at([(0, 0), (-w * 0.52, -h * 0.28), (-w * 0.42, -h * 0.68), (0, -h)]), at([(0, -h), (w * 0.42, -h * 0.68), (w * 0.52, -h * 0.28), (0, 0)])], c, c2, w * 0.34, 2.1)
        tip = s.mask(spline(at(oval(0, -h, w * 0.4, h * 0.26)[0]))).filter(ImageFilter.GaussianBlur(8))
        s.lay(ImageChops.multiply(tip, m), "8b5a80", 0.7)
        s.line([at([(-w * 0.42, -h * 0.68)])[0], at([(0, -h)])[0], at([(w * 0.42, -h * 0.68)])[0]], 1.5, 2.2, 1.5)
    cx = 173
    soft(s, [[(cx - 8, 196), (cx - 10, 214)], [(cx - 10, 214), (cx, 218), (cx + 10, 214)], [(cx + 10, 214), (cx + 8, 196)], [(cx + 8, 196), (cx - 8, 196)]], "a9ab78", "656c4c", 4)
    for t in (-26, 26, -9, 9):
        scale(cx + t * 0.5, 132, 28, 62, t)
    for t in (-44, 44, -22, 22, 0):
        scale(cx + t * 0.62, 158, 34, 60, t * 0.9)
    for t in (-52, 52, -27, 27, 0):
        scale(cx + t * 0.66, 186, 38, 56, t * 0.9)
    for t in (-56, 56, -30, 30, 0):
        scale(cx + t * 0.62, 208, 38, 44 if t else 36, t)
    for x, r in ((cx - 17, 15.5), (cx + 17, 15.5)):  # glasses for the small print
        eye = soft(s, oval(x, 140, r, r), "f2e8c8", "b9a684", 6, 0)
        dot(s, x - 5, 144, 4.6, INK)
        dot(s, x - 6.4, 142.4, 1.4, "f7f0d8")
        s.form([[(x - r, 140), (x - r, 124), (x + r, 124), (x + r, 138)], [(x + r, 138), (x, 140), (x - r, 140)]], "7f9056", None, 0, 0, (0, 0), clip=eye)
        s.line([(x - r, 139.6), (x, 138.6), (x + r, 137.6)], 2.4, 2.6, 2.4)
        ring = [(x + math.cos(a / 24 * math.tau) * r, 140 + math.sin(a / 24 * math.tau) * r) for a in range(25)]
        s.line(ring, 6.4, 6.4)
        s.line(ring, 3.0, 3.0, ink=BRASS)
    s.line([(cx - 2.6, 138), (cx, 135.6), (cx + 2.6, 138)], 3, 3, 3)
    s.line([(cx - 10, 165), (cx - 2, 162), (cx + 8, 164)], 1.6, 2.8, 1.4)
    # and a leaf with a pencil
    at = place(221, 120, 1, 10)
    flat(s, at([(-4.6, 26), (4.6, 26), (4.6, -34), (-4.6, -34)]), "d0a23e", "8f6a2c", 4)
    s.line(at([(0.6, 26), (0.6, -34)]), 1, 1)
    flat(s, at([(-4.6, -34), (4.6, -34), (0, -50)]), "ead5a6", "b9966a", 3)
    s.form([at([(-1.8, -43.6), (1.8, -43.6)]), at([(1.8, -43.6), (0, -50)]), at([(0, -50), (-1.8, -43.6)])], INK, None, 0, 0, (0.6, 1))
    flat(s, at([(-4.6, 26), (4.6, 26), (4.6, 34), (-4.6, 34)]), "b06a72", "643444", 3, 2)
    move_ = lambda pts: [(x - 20, y) for x, y in pts]
    soft(s, [move_([(212, 172), (226, 164), (234, 150), (232, 134)]), move_([(232, 134), (241, 128), (249, 134), (246, 142)]), move_([(246, 142), (249, 162), (236, 180), (216, 188)]), move_([(216, 188), (212, 172)])], green, green2, 8, 2.0, skip=(3,))
    s.line(move_([(222, 176), (236, 164), (242, 148)]), 0.6, 1.6, 0.6)


@gag(250, 230)
def paige(s):
    """Did the credits. Is somewhere in the paperwork."""
    stained(s)
    s.lay(s.mask(spline(oval(125, 213, 116, 10)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    sheet, sheet2 = "e8dab4", "ab967e"
    def page(x, y, t, w=54, h=66, lines=5):
        at = place(x, y, 1, t)
        m = soft(s, [at([(-w / 2, -h / 2), (0, -h / 2 + 3), (w / 2, -h / 2)]), at([(w / 2, -h / 2), (w / 2 + 2, 0), (w / 2, h / 2)]), at([(w / 2, h / 2), (0, h / 2 - 3), (-w / 2, h / 2)]), at([(-w / 2, h / 2), (-w / 2 + 2, 0), (-w / 2, -h / 2)])], sheet, sheet2, 7, 2.1)
        for i in range(lines):
            y1 = -h / 2 + 13 + i * 9
            s.line(at([(-w / 2 + 8, y1), (-w / 6, y1 - 2), (w / 6, y1 + 1.6), (w / 2 - 10 - i % 3 * 6, y1)]), 1.5, 1.7, 1.5, clip=m)
    def book(x, y, t, w, h, c, c2):
        at = place(x, y, 1, t)
        m = flat(s, at([(-w / 2 + 6, -h / 2 + 3), (w / 2, -h / 2 + 3), (w / 2 - 3, h / 2 - 3), (-w / 2 + 6, h / 2 - 3)]), sheet, sheet2, 5, 1.8)
        for i in range(1, int(h / 4)):
            s.line(at([(-w / 2 + 6, -h / 2 + 2 + i * 4), (w / 2, -h / 2 + 2 + i * 4)]), 0.8, 0.9, clip=m, ink="6a5150")
        soft(s, [at([(w / 2 + 4, -h / 2), (w / 2 + 4, -h / 2 + 5)]), at([(w / 2 + 4, -h / 2 + 5), (-w / 2 + 12, -h / 2 + 5)]), at([(-w / 2 + 12, -h / 2 + 5), (-w / 2 + 8, 0), (-w / 2 + 12, h / 2 - 5)]), at([(-w / 2 + 12, h / 2 - 5), (w / 2 + 4, h / 2 - 5)]), at([(w / 2 + 4, h / 2 - 5), (w / 2 + 4, h / 2)]), at([(w / 2 + 4, h / 2), (-w / 2 + 8, h / 2)]), at([(-w / 2 + 8, h / 2), (-w / 2, 0), (-w / 2 + 8, -h / 2)]), at([(-w / 2 + 8, -h / 2), (w / 2 + 4, -h / 2)])], c, c2, 7, 2.2)
    page(50, 118, -24)
    page(196, 128, 16)
    page(88, 104, 12, 50, 60)
    # the arm that is still free
    skin, skin2 = "c9a586", "8d645e"
    out = place(190, 136, 0.92, 13)
    o = lambda pts: out([(x - 196, y - 136) for x, y in pts])
    soft(s, [o([(180, 134), (186, 104), (184, 84)]), o([(184, 84), (195, 80), (206, 83)]), o([(206, 83), (210, 108), (210, 136)]), o([(210, 136), (180, 134)])], "5d7f86", "38505c", 8)
    pen = place(*o([(197, 60)])[0], 0.92, 38)
    flat(s, pen([(-4, 30), (4, 30), (4.6, -30), (-4.6, -30)]), "8b5a80", "553558", 4)
    flat(s, pen([(-5, -30), (5, -30), (4, -37), (-4, -37)]), BRASS, BRASS2, 3, 2)
    soft(s, [pen([(-4, -37), (-6, -46), (0, -60)]), pen([(0, -60), (6, -46), (4, -37)]), pen([(4, -37), (-4, -37)])], "b9bcc2", "6f7280", 3, 2)
    s.line(pen([(0, -57), (0, -46)]), 1, 1.8)
    soft(s, [o([(182, 84), (178, 68), (182, 52), (196, 46)]), o([(196, 46), (210, 50), (214, 66), (208, 84)]), o([(208, 84), (195, 88), (182, 84)])], skin, skin2, 9)
    for y in range(4):  # a fist round the pen, all four fingers in a row
        a = [(211 - y * 0.6, 53 + y * 8.4), (198, 52 + y * 8.6), (189 + y * 0.6, 55 + y * 8.4)]
        s.rod(o(a), (9.6, 9.6, 8.6), skin, skin2, 3, 0.8, (1.4, 1.9))
    s.rod(o([(180, 74), (180, 60), (189, 50), (199, 47)]), (10, 10, 9, 8), skin, skin2, 3, 0.8, (1.4, 1.9))
    flat(s, o([(180, 82), (209, 80), (211, 92), (181, 94)]), sheet, sheet2, 5, 2.2)
    # herself, as far as she can be found
    hair, hair2 = "96543f", "592e35"
    for pts, w in (([(112, 104), (100, 76), (84, 54), (66, 50)], 30), ([(130, 104), (142, 76), (156, 52), (176, 50)], 28), ([(116, 100), (108, 70), (100, 40), (108, 20)], 30), ([(124, 100), (128, 68), (130, 36), (146, 22)], 28)):
        s.lock(pts, w, hair, hair2, (2, 2.4))
    head = soft(s, [[(72, 134), (72, 98), (92, 70), (122, 64), (152, 72), (168, 100), (168, 134)], [(168, 134), (120, 142), (72, 134)]], hair, hair2, 16)
    for pts in ([(86, 116), (92, 90), (112, 72)], [(118, 100), (118, 84), (124, 70)], [(154, 116), (152, 92), (138, 76)]):
        s.line(pts, 0.6, 1.7, 0.6, clip=head)
    for x, r, t in ((103, 19, 1), (140, 18, -1)):
        eye = soft(s, oval(x, 116, r, r), "f4ead0", "b9a684", 8, 2.3)
        dot(s, x + 3, 120, 5, INK)
        dot(s, x + 1.4, 118, 1.5, "f7f0d8")
        lid = [(x - r - 2, 114 - t * 5), (x + r + 2, 114 + t * 5)]
        s.form([[lid[0], (x - r, 92), (x + r, 92), lid[1]], [lid[1], (x, 114), lid[0]]], "a9795f", None, 0, 0, (0, 0), clip=eye)
        s.line([(lid[0]), (x, 114), (lid[1])], 2.6, 2.8, 2.6, clip=eye)
        s.line([(x + math.cos(a / 24 * math.tau) * r, 116 + math.sin(a / 24 * math.tau) * r) for a in range(25)], 2.4, 2.4)
        s.line([(x - 17, 92 - t * 6), (x, 91), (x + 17, 92 + t * 6)], 4.4, 6.4, 4.4, ink=hair2)
    # up to here in it
    page(66, 158, -14, 60, 54, 3)
    page(182, 160, 11, 60, 54, 3)
    page(124, 160, 4, 62, 50, 3)
    book(60, 184, -4, 92, 22, "6f8a8c", "3c5460")
    book(182, 186, 4, 98, 24, "a55a5c", "5f2e40")
    book(118, 200, -1, 104, 24, "8b5a80", "553558")
    book(212, 208, 0, 58, 17, "c39a55", "80603a")
    page(36, 206, 72, 26, 52, 0)


@gag(200, 240)
def lolly(s):
    """Planted, as the third of three. It has taken, but somebody could not wait."""
    stained(s)
    s.lay(s.mask(spline(oval(100, 219, 82, 9)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    at = place(98, 214, 1, 5)
    flat(s, at([(-4.5, 0), (4.5, 0), (4, -128), (-4, -128)]), "e3d6b4", "a08c78", 3)
    for x, y, t, k in ((-4, -52, -58, 1.0), (4, -36, 52, 1.12), (4, -70, 60, 0.7)):  # it thinks it is a tree
        q = place(*at([(x, y)])[0], k, t)
        leaf_ = soft(s, [q([(0, 0), (-9, -10), (-7, -24), (0, -34)]), q([(0, -34), (9, -22), (8, -9), (0, 0)])], "93a263", "51643f", 6, 2.2)
        s.line(q([(0, -2), (-0.6, -16), (0, -29)]), 1.8, 1.3, 0.4, clip=leaf_)
    cx, cy = at([(0, -142)])[0]
    red, red2, cream = "b04f45", "6d2f3b", "ecdcb4"
    r = 55
    # the lick: a tongue's width taken out of the top right
    def edge(a):
        d = (a - math.radians(-42) + math.pi) % math.tau - math.pi
        return r * (1 - 0.17 * math.exp(-(d / 0.33) ** 4))
    ring = [(cx + math.cos(a) * edge(a), cy + math.sin(a) * edge(a)) for a in [k / 48 * math.tau for k in range(49)]]
    ball = soft(s, [ring], cream, "b89f86", 13, 2.6)
    for arm in range(5):  # the swirl
        a0 = arm * math.tau / 5
        one = [(cx + math.cos(a0 + u * 2.3) * (3 + u * 54), cy + math.sin(a0 + u * 2.3) * (3 + u * 54)) for u in [k / 14 for k in range(15)]]
        two = [(cx + math.cos(a0 + 0.62 + u * 2.3) * (3 + u * 54), cy + math.sin(a0 + 0.62 + u * 2.3) * (3 + u * 54)) for u in [k / 14 for k in range(15)]]
        m = ImageChops.multiply(s.mask(one + two[::-1]), ball)
        s.lay(m, dull(red))
        s.lay(ImageChops.multiply(ImageChops.subtract(ball, s.moved(ball, DUSK[0] * 13, DUSK[1] * 13)), m), dull(red2))
        s.line(one, 0.6, 1.5, 1.7, clip=ball)
        s.line(two, 0.6, 1.5, 1.7, clip=ball)
    # where the tongue went it is smooth, and wet
    t = place(cx + math.cos(math.radians(-42)) * 34, cy + math.sin(math.radians(-42)) * 34, 1, 48)
    wet = ImageChops.multiply(s.mask(spline(t([(-15, -22), (-17, 0), (-14, 17), (0, 25), (14, 17), (17, 0), (15, -22), (0, -26), (-15, -22)]))), ball)
    s.lay(wet, dull("dba795"))
    s.line(t([(-15, -16), (-17, 0), (-14, 17), (0, 25), (14, 17), (17, 0), (15, -16)]), 0.6, 1.8, 2.2, 1.8, 0.6, clip=ball)
    s.line(t([(-7, -10), (-8, 4), (-5, 13)]), 0.6, 3.4, 0.6, ink="fbeed2", clip=wet)
    s.line(ring, 2.4, 2.4)
    s.line([(cx - 38, cy - 12), (cx - 33, cy - 28), (cx - 20, cy - 38)], 0.8, 5, 0.8, ink="fbeed2", clip=ball)
    soft(s, [[(34, 217), (52, 202), (78, 196), (100, 193), (124, 197), (150, 204), (168, 217)], [(168, 217), (130, 223), (70, 223), (34, 217)]], "8b6353", "543846", 9, 2.4)
    for x, y, a, b in ((66, 211, 5, 3.4), (134, 212, 6, 4), (112, 206, 3.6, 2.6)):
        soft(s, oval(x, y, a, b), "a5a09c", "6b6470", 3, 1.7)


@gag(250, 180)
def drew(s):
    """A pencil, sharpened for the occasion."""
    stained(s)
    s.lay(s.mask(spline(oval(126, 158, 112, 10)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    wood, wood2 = "8a5b45", "50323a"
    # the lid leans behind, with a plate on it
    lid = flat(s, [(30, 96), (20, 54), (64, 22), (214, 12), (232, 40), (226, 92)], wood, wood2, 8, 2.4)
    s.line([(38, 88), (30, 57), (68, 31), (209, 21), (223, 43), (218, 84)], 1.2, 1.6, 1.2, clip=lid)
    plate = flat(s, [(112, 34), (156, 31), (157, 46), (113, 49)], BRASS, BRASS2, 3, 1.8)
    s.line([(118, 40), (134, 37), (151, 38)], 0.8, 1.6, 0.6, clip=plate)
    # the box, seen from a little above: rim, lining, side
    flat(s, [(12, 108), (58, 82), (226, 90), (240, 112), (238, 142), (222, 160), (58, 164), (14, 138)], wood, wood2, 9, 2.6)
    inside = flat(s, [(23, 109), (62, 90), (221, 97), (230, 112), (218, 127), (62, 131)], "7d5478", "4a2f4e", 7, 2.0)
    for x in range(36, 226, 15):  # quilted
        s.line([(x, 90), (x + 3, 100), (x + 1, 108)], 0.4, 1.4, 0.3, clip=inside)
    s.line([(14, 112), (60, 136), (220, 131), (238, 114)], 1.8, 2.4, 1.8)
    for x0, y0, x1, y1 in ((76, 146, 104, 147), (128, 151, 170, 149), (190, 145, 212, 144)):
        s.line([(x0, y0), ((x0 + x1) / 2, y0 + 2), (x1, y1)], 0.5, 1.6, 0.4)
    for x in (92, 188):  # handles
        s.line([(x - 9, 143), (x - 7, 151), (x + 7, 151), (x + 9, 142)], 5.4, 5.4, 5.4, 5.4)
        s.line([(x - 9, 143), (x - 7, 151), (x + 7, 151), (x + 9, 142)], 2.6, 2.6, 2.6, 2.6, ink=BRASS)
    # a pillow, and he
    soft(s, [[(34, 109), (40, 98), (62, 95), (74, 102)], [(74, 102), (77, 114), (70, 123)], [(70, 123), (48, 124), (36, 118), (34, 109)]], "e8dab4", "ab967e", 6, 2.2)
    at = place(130, 110, 1, 1.5)
    soft(s, [at([(-80, -8), (-86, 0), (-80, 8)]), at([(-80, 8), (-68, 8)]), at([(-68, 8), (-68, -8)]), at([(-68, -8), (-80, -8)])], "b06a72", "643444", 5, 2.2)
    band = flat(s, at([(-70, -8.6), (-56, -8.6), (-56, 8.6), (-70, 8.6)]), "b9bcc2", "6f7280", 5, 2.0)
    for x in (-66, -61):
        s.line(at([(x, -8), (x, 8)]), 1.2, 1.2, clip=band)
    shaft = flat(s, at([(-56, -8.4), (48, -8.4), (48, 8.4), (-56, 8.4)]), "d0a23e", "8f6a2c", 5, 2.4)
    for y in (-3, 3):
        s.line(at([(-56, y), (0, y + 0.4), (48, y)]), 1.0, 1.3, 1.0, clip=shaft)
    tip = flat(s, at([(48, -8.4), (76, 0), (48, 8.4)]), "ead5a6", "b9966a", 4, 2.2)
    for y in (-5.4, 0, 5.4):  # where the paint ends
        s.lay(ImageChops.multiply(s.mask(spline(oval(*at([(48, y)])[0], 4, 2.9)[0])), ImageChops.lighter(tip, shaft)), dull("d0a23e"))
    s.form([at([(67, -2.7), (76, 0)]), at([(76, 0), (67, 2.7)]), at([(67, 2.7), (67, -2.7)])], INK, None, 0, 0, (0.8, 1.2))
    # his eyes are shut
    for x in (-38, -22):
        s.line(at([(x - 5, -2.6), (x, 1.4), (x + 5, -2.6)]), 1.4, 2.4, 1.4)
    s.line(at([(-33, 5.2), (-29, 4.4), (-26, 5.4)]), 1.0, 1.7, 1.0)
    # his own shavings, for a wreath
    for a in range(9):
        q = place(*at([(14 + math.cos(a * 0.7) * 8.6, math.sin(a * 0.7) * 8.6)])[0], 1, a * 40 + 90)
        soft(s, [q([(-6, 3), (-5, -4), (0, -6), (5, -4), (6, 3)]), q([(6, 3), (0, 1), (-6, 3)])], "ead5a6" if a % 2 else "dcc28e", "a5774c", 2, 1.6)


@gag(230, 300)
def bill(s):
    """Page one. The answer is further down."""
    stained(s)
    sheet, sheet2 = "e8dab4", "ab967e"
    earth = soft(s, [[(12, 122), (60, 116), (120, 121), (180, 115), (219, 122)], [(219, 122), (224, 190), (215, 250), (206, 291)], [(206, 291), (114, 296), (24, 289)], [(24, 289), (9, 220), (12, 122)]], "8b6353", "543846", 14, 2.4)
    for pts in ([(14, 172), (28, 168), (44, 172)], [(172, 184), (196, 178), (221, 184)], [(14, 236), (32, 232), (46, 237)]):
        s.line(pts, 0.8, 1.8, 0.6, clip=earth)
    for x, y, a, b, t in ((32, 148, 9, 6, 10), (196, 152, 11, 7, -14), (30, 206, 8, 6, -8), (200, 214, 8, 6, 20)):
        soft(s, oval(x, y, a, b, t), "a5a09c", "6b6470", 5, 2)
    trench = soft(s, [[(46, 118), (44, 180), (48, 240), (46, 280)], [(46, 280), (100, 288), (176, 282)], [(176, 282), (170, 262), (162, 240)], [(162, 240), (156, 200), (160, 150), (158, 116)], [(158, 116), (46, 118)]], "33253a", "211927", 8, 2.2, skip=(4,), glow=0.0)
    # the paper: down, down, and up again at the end
    left = [(62, 14), (57, 60), (63, 118), (56, 178), (61, 232), (72, 262)]
    right = [(146, 10), (142, 58), (148, 116), (141, 176), (143, 222), (146, 238)]
    m = soft(s, [left, [(72, 262), (100, 274), (128, 272)], [(128, 272), (150, 262), (146, 238)], right[::-1], [(146, 10), (122, 16), (104, 11), (82, 17), (62, 14)]], sheet, sheet2, 9, 2.4)
    soft(s, [[(72, 262), (98, 272), (130, 268)], [(130, 268), (156, 256), (160, 238), (146, 228), (130, 234)], [(130, 234), (127, 243), (134, 248)], [(134, 248), (122, 256), (98, 252), (72, 262)]], "d5c49b", "96816f", 6, 2.2)
    s.line([(134, 248), (142, 246), (142, 239), (136, 238)], 1.6, 1.8, 1.4, 0.5)
    x = 71  # INVOICE
    glyphs = {"I": (5, [[(2, 0), (2, 14)]]), "N": (12, [[(0, 14), (1, 0)], [(1, 0), (8, 14)], [(8, 14), (9, 0)]]), "V": (11, [[(0, 0), (4, 14)], [(4, 14), (9, 0)]]), "O": (12, [[(5, 0), (0, 7), (5, 14), (10, 7), (5, 0)]]), "C": (10, [[(8, 2), (3, 0), (0, 7), (3, 14), (8, 12)]]), "E": (9, [[(1, 0), (0, 14)], [(1, 0), (7, 0)], [(0, 7), (6, 7)], [(0, 14), (7, 14)]])}
    for letter in "INVOICE":
        wide, strokes = glyphs[letter]
        for line in strokes:
            s.line([(x + u * 0.86, 26 + v * 0.9) for u, v in line], 1.9, 2.1, 1.9)
        x += wide * 0.8 + 1.6
    def across(y, a, b, w=1.6):
        shift = np.interp(y, [q[1] for q in left], [q[0] for q in left]) - 62
        s.line([(a + shift, y), ((a + b) / 2 + shift, y - 1.4), (b + shift, y)], w * 0.8, w, w * 0.7, clip=m)
    for i in range(20):  # advice, by the hour
        y = 54 + i * 9.4
        across(y, 72, 102 + (i * 37 % 17))
        across(y, 124, 138 + (i % 3))
    for y in (120, 176):  # carried forward
        s.line([(50, y + 6), (102, y + 4), (150, y + 6)], 0.9, 1.2, 0.9, clip=m, ink="8a7262")
    turf = "6f7c4a"
    for i in range(35):
        x = 12 + i * 6.1
        if not 54 < x < 150:
            s.lock([(x, 126 + (i * 7 % 5)), (x + (i * 5 % 7 - 3) * 0.6, 115), (x + (i * 5 % 7 - 3) * 1.5, 104 + i * 3 % 7)], 6.6, dull("7d8a50" if i % 3 else turf), dull("56623c"), (0.9, 1.5))


@gag(250, 200)
def noah(s):
    """Any moment now."""
    stained(s)
    s.lay(s.mask(spline(oval(126, 182, 108, 9)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    cord = [(92, 166), (80, 182), (108, 187), (142, 178), (150, 160), (170, 152), (186, 166), (192, 172)]
    s.line(cord, *[7.4] * 8)
    s.line(cord, *[4.0] * 8, ink=dull("6b4a5e"))
    # the plug, two prongs in the air
    at = place(206, 172, 1, 78)
    for x in (-6, 6):
        flat(s, at([(x - 2.2, -14), (x + 2.2, -14), (x + 2.2, -30), (x - 2.2, -30)]), "b9bcc2", "6f7280", 2, 1.9)
    soft(s, [at([(-12, -14), (12, -14)]), at([(12, -14), (13, 0), (5, 11)]), at([(5, 11), (-5, 11)]), at([(-5, 11), (-13, 0), (-12, -14)])], "8b5a80", "553558", 6, 2.4)
    s.line(at([(-5, -6), (0, -5), (5, -6)]), 0.8, 1.6, 0.8)
    # the bulb: base below, and pleased with himself
    glass = soft(s, [[(78, 142), (74, 122), (52, 102), (46, 70), (60, 36), (92, 20), (126, 34), (142, 68), (136, 102), (114, 122), (110, 142)], [(110, 142), (94, 146), (78, 142)]], "cfc5a6", "8c7c82", 15, 2.8)
    s.line([(60, 72), (64, 50), (80, 36)], 0.8, 6, 0.8, ink="f6ecd0", clip=glass)
    s.line([(86, 142), (84, 120), (76, 104)], 1.2, 1.4, 1.2, clip=glass, ink="6f5a5a")
    s.line([(102, 142), (105, 120), (114, 104)], 1.2, 1.4, 1.2, clip=glass, ink="6f5a5a")
    s.line([(76, 104), (82, 98), (87, 105), (93, 98), (99, 105), (105, 98), (114, 104)], 1.2, 1.6, 1.2, clip=glass, ink="6f5a5a")
    for x, r in ((80, 12.5), (111, 11.5)):
        eye = soft(s, oval(x, 70, r, r), "f7f0d8", "c3b293", 4, 2.2)
        dot(s, x + 3, 74, 3.8, INK)
        s.form([[(x - r - 2, 70), (x - r, 54), (x + r, 54), (x + r + 2, 70)], [(x + r + 2, 70), (x, 71), (x - r - 2, 70)]], dull("b3a78e"), None, 0, 0, (0, 0), clip=eye)
        s.line([(x - r - 1, 70), (x, 71), (x + r + 1, 70)], 2.6, 2.8, 2.6)
    s.line([(66, 50), (78, 45), (91, 50)], 1.6, 4.0, 2.0)
    s.line([(103, 46), (113, 40), (124, 47)], 1.6, 4.0, 1.6)
    s.line([(84, 88), (98, 92), (112, 85), (115, 80)], 1.0, 2.8, 2.4, 0.8)
    base = soft(s, [[(76, 142), (94, 147), (112, 142)], [(112, 142), (111, 164)], [(111, 164), (94, 170), (77, 164)], [(77, 164), (76, 142)]], BRASS, BRASS2, 9, 2.4)
    for y in (149, 156, 163):
        s.line([(74, y), (94, y + 5), (114, y)], 1.4, 2.4, 1.4, clip=base)
    soft(s, [[(84, 167), (94, 170), (104, 167)], [(104, 167), (101, 176), (87, 176), (84, 167)]], "4a3a48", "2c212e", 4, 2.2)


@gag(230, 230)
def mark(s):
    """The turnip approved it. The bell is for whoever did not look."""
    stained(s)
    s.lay(s.mask(spline(oval(116, 212, 104, 9)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    # the placard, on a stick in its own little heap
    at = place(92, 208, 1, -7)
    flat(s, at([(-5, 0), (5, 0), (4.6, -120), (-4.6, -120)]), "a5764c", "6b4636", 4, 2.4)
    s.line(at([(0.4, -4), (-0.6, -40), (0.6, -78)]), 0.6, 1.3, 0.6)
    b = lambda pts: at([(x, y - 134) for x, y in pts])
    board = flat(s, b([(-66, -52), (2, -56), (64, -51), (67, 46), (0, 50), (-64, 47)]), "e8dab4", "ab967e", 11, 2.6)
    for x, y in ((-57, -43), (55, -43), (57, 37), (-55, 38)):
        dot(s, *b([(x, y)])[0], 2.6, INK)
    s.line(b([(-65, 22), (-54, 25), (-47, 20)]), 0.6, 1.5, 0.5, clip=board)  # it has been rained on
    s.line(b([(40, -54), (36, -46), (43, -38)]), 0.6, 1.5, 0.5, clip=board)
    for x, y, k, t in ((-7, -20, 0.8, -30), (7, -20, 0.8, 28), (0, -21, 1.0, 0)):  # the turnip, looking important
        q = place(*b([(x, y)])[0], k, t - 7)
        leaf_ = soft(s, [q([(0, 2), (-9, -9), (-6, -20), (0, -28)]), q([(0, -28), (8, -18), (8, -8), (0, 2)])], "93a263", "51643f", 5, 2.1)
        s.line(q([(0, 0), (0, -12), (0, -22)]), 1.6, 1.2, 0.4, clip=leaf_)
    left, right = b([(0, -23), (-22, -22), (-33, -4), (-24, 15), (-8, 25), (0, 40)]), b([(0, 40), (7, 25), (24, 15), (33, -4), (22, -22), (0, -23)])
    body = soft(s, [left, right], "e6d8b8", "a08c84", 9, 2.5)
    s.lay(ImageChops.multiply(s.mask(spline(b([(-40, -30), (-38, -2), (-22, 4), (-6, -1), (8, 5), (24, 0), (40, -4), (40, -30), (-40, -30)]))), body), dull("a0527f"), 0.92)
    s.line(b([(-24, -12), (-19, -17), (-12, -19)]), 0.6, 3.0, 0.6, ink="d9a5bd", clip=body)
    for side in (left, right):
        s.line(side, *[2.4] * 6)
    for pts in ([(-20, 13), (-12, 15), (-7, 13)], [(20, 10), (13, 12), (8, 10)], [(-4, 24), (1, 25), (5, 23)]):
        s.line(b(pts), 0.5, 1.5, 0.5, clip=body)
    soft(s, [[(52, 210), (68, 199), (90, 195), (112, 200), (128, 210)], [(128, 210), (90, 215), (52, 210)]], "8b6353", "543846", 6, 2.4)
    # the hand bell, put down in mid-ring
    at = place(180, 168, 1, 17)
    soft(s, oval(*at([(-9, 38)])[0], 7.5, 7.5), "6b5a4c", "3f332f", 4, 2.2)
    bell = soft(s, [at([(-9, -26), (-19, -14), (-21, 10), (-34, 30)]), at([(-34, 30), (0, 39), (34, 30)]), at([(34, 30), (21, 10), (19, -14), (9, -26)]), at([(9, -26), (0, -29), (-9, -26)])], BRASS, BRASS2, 11, 2.6)
    s.line(at([(-31, 24), (0, 32), (31, 24)]), 1.4, 2.0, 1.4, clip=bell)
    s.line(at([(-20, 5), (0, 10), (20, 5)]), 1.0, 1.5, 1.0, clip=bell)
    s.line(at([(-13, -13), (-14, 0), (-16, 13)]), 0.8, 4.4, 0.8, ink="f6e3a4", clip=bell)
    soft(s, [at([(-6, -28), (-5, -44), (-7, -60), (-5, -72)]), at([(-5, -72), (0, -76), (5, -72)]), at([(5, -72), (7, -60), (5, -44), (6, -28)]), at([(6, -28), (-6, -28)])], "8a5b45", "50323a", 5, 2.4)
    flat(s, at([(-8, -33), (8, -33), (9, -26), (-9, -26)]), BRASS, BRASS2, 3, 2.0)
    for pts in ([(-42, 8), (-47, 18), (-47, 29)], [(42, 6), (47, 17), (47, 28)]):  # still ringing
        s.line(at(pts), 0.7, 2.2, 0.7, ink="a5908f")


@gag(250, 190)
def percy(s):
    """Thirty of a hundred. The knife is for show."""
    stained(s)
    s.lay(s.mask(spline(oval(125, 172, 114, 9)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    soft(s, [[(112 + math.cos(a / 36 * math.tau) * 103, 134 + math.sin(a / 36 * math.tau) * 34) for a in range(37)]], "b9bcc2", "6f7280", 8, 2.6)  # the plate
    s.line([(18, 140), (52, 160), (112, 167), (172, 160), (206, 140)], 0.8, 1.6, 0.8)
    cx, cy, rx, ry, high = 112, 92, 84, 33, 34
    on = lambda a, k=1.0, down=0.0: (cx + math.cos(math.radians(a)) * rx * k, cy + math.sin(math.radians(a)) * ry * k + down)
    a0, a1 = 96, 342  # 0 is right, 90 nearest to us; from a1 round to a0 it is gone: a small cut
    crust, crust2, fill, fill2 = "c39a55", "80603a", "8f3f4d", "55283c"
    front = [on(a) for a in range(a0, 181, 7)] + [on(180)]
    # inside, where the piece was: the far cut first
    for a in (a1, a0):
        cut = flat(s, [(cx, cy), on(a), on(a, 0.97, high), (cx, cy + high)], fill, fill2, 6, 2.2)
        s.line([(cx, cy + high - 5), ((cx + on(a)[0]) / 2, (cy + on(a)[1]) / 2 + high - 5), on(a, 0.97, high - 5)], 5, 5, 5, ink=dull(crust), clip=cut)
        for k in (0.25, 0.5, 0.75):
            x, y = on(a, k, 13 + 3 * math.sin(k * 20))
            soft(s, oval(x, y, 5, 4.4), "b05a5f", fill2, 2, 1.4, clip=cut)
    side = soft(s, [front, [on(180), on(180, 0.95, high)], [on(a, 0.95, high) for a in range(180, a0 - 1, -7)] + [on(a0, 0.95, high)], [on(a0, 0.95, high), on(a0)]], crust, crust2, 9, 2.5)
    for a in range(a0 + 8, 180, 11):
        s.line([on(a, 1, 8), on(a, 0.97, high - 3)], 0.8, 1.5, 0.8, clip=side)
    round_ = [on(a) for a in range(a0, a1 + 1, 6)]
    top = soft(s, [round_, [on(a1), ((cx + on(a1)[0]) / 2, (cy + on(a1)[1]) / 2), (cx, cy)], [(cx, cy), ((cx + on(a0)[0]) / 2, (cy + on(a0)[1]) / 2), on(a0)]], "d0a868", "8f6a3c", 11, 2.4)
    for a in range(a0 + 5, a1, 11):  # pinched all the way round
        soft(s, oval(*on(a, 0.985), 9.4, 6.4, a * 0.4), "d9b577", crust2, 4, 2.0)
    for a in (140, 185, 230, 275):  # let the steam out
        s.line([on(a, 0.34), on(a + 7, 0.5), on(a, 0.66)], 1.4, 3.6, 1.2, clip=top, ink="5a2730")
    for x, y, r in ((150, 137, 2.8), (164, 131, 2.0), (142, 146, 1.8), (172, 141, 2.4)):  # crumbs
        soft(s, oval(x, y, r, r * 0.8), crust, crust2, 1, 1.4)
    # and what it is supposed to have been done with
    at = place(212, 160, 1, -16)
    soft(s, [at([(-6, -3.6), (-22, -4), (-36, 1)]), at([(-36, 1), (-22, 3.4), (-6, 3)]), at([(-6, 3), (-6, -3.6)])], "b9bcc2", "6f7280", 3, 2.1)
    flat(s, at([(-6, -4.4), (17, -5), (19, 0), (17, 4.6), (-6, 4)]), "8b5a80", "553558", 3, 2.2)
    for x in (0, 10):
        dot(s, *at([(x, -0.2)])[0], 1.4, INK)


@gag(268, 190)
def anna(s):
    """One swing in three drawings, hung up to dry. The turnip had it coming."""
    stained(s)
    s.line([(4, 26), (64, 36), (128, 39), (192, 36), (264, 22)], *[3.4] * 5)
    s.line([(4, 26), (64, 36), (128, 39), (192, 36), (264, 22)], *[1.5] * 5, ink="a5908f")
    for i, (x, y, lean, turn, dx, dy) in enumerate(((46, 38, 4, 150, -8, -6), (128, 42, -2, 72, -10, 4), (210, 38, -5, 12, -13, 10))):
        at = place(x, y, 1, lean)
        page = flat(s, at([(-36, -4), (36, -5), (37, 116), (0, 118), (-37, 115)]), "e8dab4", "ab967e", 8, 2.4)
        # what is about to happen to him, and what has
        flatter = (1.0, 1.0, 0.52)[i]
        root = lambda q: at([(14 + u * (1.0 if i < 2 else 1.35), 101 - v * flatter) for u, v in q])
        soft(s, [root([(0, 26), (-7, 31), (-6, 38), (0, 42)]), root([(0, 42), (7, 37), (6, 31), (0, 26)])], "93a263", "51643f", 3, 1.8, clip=page)
        body = soft(s, [root([(0, 27), (-13, 25), (-16, 12), (-6, 2), (0, 0)]), root([(0, 0), (7, 2), (16, 12), (13, 25), (0, 27)])], "a0527f", "643456", 5, 2.2, clip=page)
        if i < 2:
            for u in (-6, 4):
                s.line(root([(u, 17), (u, 13)]), 3, 3, clip=body)
        else:
            for u in (-7, 5):
                s.line(root([(u - 3, 20), (u + 3, 10)]), 1.6, 1.6, clip=body)
                s.line(root([(u + 3, 20), (u - 3, 10)]), 1.6, 1.6, clip=body)
        # the shovel: from over the shoulder to flat down
        q = place(*at([((-14, -18, -26)[i], (62, 58, 72)[i])])[0], 1, lean - (18, -52, -86)[i])
        s.line(q([(0, 26), (0, -12)]), 5.6, 5.6)
        s.line(q([(0, 26), (0, -12)]), 2.6, 2.6, ink=dull("a5764c"))
        s.line(q([(-7, 27), (7, 27)]), 4.4, 4.4)
        soft(s, [q([(-9, -10), (9, -10)]), q([(9, -10), (10, -22), (0, -35)]), q([(0, -35), (-10, -22), (-9, -10)])], "b9bcc2", "6f7280", 3, 2.0)
        if i:
            for k in (0, 1):
                s.line(at([(-22 + k * 9 + i * 4, 16 + k * 3), (-4 + k * 6 + i * 4, 19 + k * 5), (8 + k * 4 + i * 5, 31 + k * 6)]), 0.6, 2.0, 0.6, ink="8a7262", clip=page)
        # the peg
        flat(s, at([(-4.6, -16), (4.6, -16), (3.8, 10), (-3.8, 10)]), "a5764c", "6b4636", 2, 2.0)
        s.line(at([(0, -14), (0, -2)]), 1.2, 1.2)


@gag(230, 250)
def vandal(s):
    """The suggestion box. A saint above, somebody with a brush in front, and all the post there is."""
    stained(s)
    s.lay(s.mask(spline(oval(116, 230, 100, 9)[0])).filter(ImageFilter.GaussianBlur(9)), "2b1f2d", 0.75)
    # the halo
    ring = [(112 + math.cos(a / 28 * math.tau) * 48, 26 + math.sin(a / 28 * math.tau) * 11) for a in range(32)]
    s.line(ring, *[11.0] * 32)
    s.line(ring, *[6.4] * 32, ink=BRASS)
    s.line(ring[15:22], *[0.8, 1.6, 2.2, 2.4, 2.2, 1.6, 0.8], ink="f6e3a4")
    # the box: lid, front, side
    flat(s, [(32, 114), (56, 92), (204, 90), (188, 112)], "a5764c", "6b4636", 5, 2.6)
    flat(s, [(70, 105), (80, 99), (160, 98), (153, 104)], "2c212e", "211927", 2, 1.8)
    at = place(114, 104, 1, -9)
    half = s.mask([(60, 40), (170, 40), (170, 101), (60, 103)])
    m = flat(s, at([(-32, 8), (-34, -46), (30, -48), (33, 8)]), "e8dab4", "ab967e", 6, 2.4, clip=half)
    for i, w in enumerate((44, 50, 36)):
        s.line(at([(-24, -34 + i * 10), (-24 + w / 2, -35.4 + i * 10), (-24 + w, -34 + i * 10)]), 1.2, 1.7, 1.0, clip=m)
    s.line([(70, 105), (112, 104.6), (153, 104)], 2.4, 2.4, 2.4)
    flat(s, [(188, 112), (204, 90), (202, 204), (186, 226)], "7d5640", "4a3430", 6, 2.6)
    front = flat(s, [(32, 114), (188, 112), (186, 226), (36, 224)], "9a6b42", "5c3b2a", 10, 2.8)
    for y in (150, 188):
        s.line([(33, y), (110, y + 2), (188, y - 1)], 1.0, 1.9, 1.0, clip=front)
    for x, y in ((42, 124), (178, 122), (176, 216), (45, 215)):
        dot(s, x, y, 2.8, INK)
    # what somebody painted on it
    red = "b4473c"
    crown = [(76, 162), (80, 134), (94, 152), (111, 130), (126, 152), (143, 133), (146, 161)]
    s.line(crown, *[7.0] * 7, ink=red, clip=front)
    s.line([(74, 168), (110, 171), (149, 167)], 7, 7.6, 6.4, ink=red, clip=front)
    s.line([(88, 184), (90, 194)], 7, 7, ink=red, clip=front)
    s.line([(133, 183), (134, 193)], 7, 7, ink=red, clip=front)
    s.line([(82, 203), (98, 214), (122, 214), (143, 200)], 4, 7.4, 7.4, 4, ink=red, clip=front)
    for x, y, long in ((92, 170, 13), (141, 168, 20), (112, 214, 9)):  # it runs
        s.line([(x, y), (x + 0.6, y + long)], 3.4, 2.6, ink=red, clip=front)
        dot(s, x + 0.6, y + long, 2.4, red)


@gag(300, 300)
def hooks(s):
    """Two hooks, and the outline of what is missing."""
    b = poly(s, [(20, 14), (282, 20), (276, 284), (26, 288)], "7a5a44", "4a3430", 12, 2, (1.4, 5))
    for y in (82, 150, 220):
        s.line([(22, y), (150, y + 4), (280, y - 1)], 1.6, 2.6, 1.6, clip=b)
    at = place(150, 40, 0.5, 6)
    ghost = "a98a6c"
    s.line(at([(0, 0), (0, 370)]), 11, 11, ink=ghost)
    s.line(at([(-22, 0), (22, 0)]), 11, 11, ink=ghost)
    s.lay(s.mask(spline(at([(-30, 356), (-30, 396), (-16, 434), (0, 452), (16, 434), (30, 396), (30, 356), (0, 364), (-30, 356)]))), ghost)
    for x, y in ((126, 60), (170, 62)):
        s.line([(x, y - 14), (x, y + 4), (x + 8, y + 12), (x + 14, y + 4)], 7, 6.4, 6, 4)
        s.line([(x, y - 13), (x, y + 4), (x + 8, y + 11), (x + 13, y + 4)], 3, 2.6, 2.4, 1.4, ink="a9adb6")
        dot(s, x, y - 14, 4, INK)
    for x, y in ((34, 28), (268, 32), (40, 274), (262, 272)):
        dot(s, x, y, 4.4, INK)
        dot(s, x - 0.6, y - 0.8, 2.4, "a9adb6")


def gerald(step):
    """Gerald on his way somewhere else, from left to right, stool under his arm: 210 x 270, his feet at 262."""
    s = Sheet(210, 270, DUSK, "f0e0b8", 390)
    violet, violet2 = "a0527f", "643456"
    a = step / 8 * math.tau
    bob = -abs(math.sin(a)) * 5
    limb_ = lambda pts, w: s.rod(pts, w, violet, violet2, 4, 1.4, (1, 3.6), 0.9)
    def leg(phase, x):
        c, q = math.cos(a + phase), math.sin(a + phase)
        foot = (x + c * 25, 256 - max(q, 0) * 17)
        knee = (x + c * 11 + 9, 230 + bob * 0.5 - max(q, 0) * 7)
        limb_([(x, 202 + bob), knee, (foot[0] - 2, foot[1] - 4), (foot[0] + 14, foot[1])], (17, 13, 10, 6))
    y0 = bob
    # the far arm with the folded stool
    for dx in (0, 9):
        s.rod([(28 + dx, 128 + y0), (22 + dx * 2, 196 + y0)], (7, 7), "9a6b42", "5c3b2a", 2.4, 1, (1, 3.2))
    s.form([[(14, 134 + y0), (34, 126 + y0), (52, 130 + y0)], [(52, 130 + y0), (50, 142 + y0), (16, 146 + y0)], [(16, 146 + y0), (14, 134 + y0)]], "a8433a", "642630", 4, 1.4, (1.1, 3.4))
    leg(math.pi, 96)
    up = lambda pts: [(x, y + y0) for x, y in pts]
    left, right = up([(102, 80), (58, 88), (32, 122), (42, 166), (76, 192), (108, 206)]), up([(108, 206), (142, 190), (174, 164), (180, 120), (150, 88), (102, 80)])
    m = s.form([left, right], "dccfae", "97838e", 15, 2.8, (1.4, 5))
    cap = ImageChops.multiply(s.mask(spline(up([(20, 60), (28, 128), (52, 138), (76, 128), (102, 140), (130, 130), (156, 140), (190, 126), (190, 60), (20, 60)]))), m)
    s.lay(cap, violet)
    s.lay(ImageChops.multiply(ImageChops.subtract(m, s.moved(m, DUSK[0] * 15, DUSK[1] * 15)), cap), violet2)
    s.contour(spline(left), (1.4, 5), -1.0)
    s.contour(spline(right), (1.4, 5), -1.0)
    for x, r in ((112, 15), (152, 13)):
        ball = s.form(oval(x, 128 + y0, r, r * 0.92), "f6efd9", None, 0, 0, (0.8, 2.4))
        s.lay(ImageChops.multiply(s.mask(spline(oval(x + 6, 132 + y0, 3, 3.8)[0])), ball), INK)
        s.lay(ImageChops.multiply(s.mask([(x - 20, 100 + y0), (x + 20, 100 + y0), (x + 20, 128 + y0), (x - 20, 129 + y0)]), s.mask(spline(oval(x, 128 + y0, r * 1.05, r)[0]))), violet2)
        s.line(up([(x - r - 2, 130), (x, 128), (x + r + 2, 129)]), 1.2, 4.2, 1.2)
    s.line(up([(120, 162), (134, 166), (148, 160)]), 0.8, 3, 0.8)
    leg(0, 108)
    # the bowler
    s.form([up([(66, 66), (68, 36), (98, 20), (130, 32), (138, 62)]), up([(138, 62), (102, 72), (66, 66)])], "4a3a48", "2c212e", 10, 2.4, (1.3, 4.6))
    s.form([up([(66, 54), (102, 62), (136, 52)]), up([(136, 52), (138, 66)]), up([(138, 66), (102, 74), (66, 67)]), up([(66, 67), (66, 54)])], "6b5a4c", "3f332f", 5, 0, (0.9, 2.6), skip=(1, 3))
    s.form([up([(42, 64), (54, 60), (72, 68), (102, 72), (134, 66), (154, 54), (164, 58)]), up([(164, 58), (148, 74), (104, 84), (60, 80), (42, 64)])], "4a3a48", "2c212e", 5, 2, (1.2, 4.2))
    # tea, level at all times
    limb_(up([(62, 172), (40, 176), (27, 160), (30, 146)]), (11, 9, 9, 8))
    c = lambda pts: [(x, y + y0 * 0.3) for x, y in pts]
    s.form([c([(170, 138), (174, 156), (184, 160)]), c([(184, 160), (196, 156), (200, 137)]), c([(200, 137), (170, 138)])], BONE, BONE2, 5, 1.4, (1, 3.4))
    s.line(c([(172, 138), (186, 140), (199, 137)]), 2, 4, 2, ink="7a4a2c")
    limb_([(160, 170 + y0), (182, 180 + y0 * 0.6), (190, 172 + y0 * 0.3), (184, 158 + y0 * 0.3)], (11, 9, 8, 6))
    return s


for n in range(8):
    PICTURES[f"gerald_{n}"] = lambda n=n: gerald(n)


@picture
def treat_new():
    """A paper tag that says what the game writes on it: 64 x 34."""
    p = Page(64, 34, seed=351)
    q = rag(p, [(3, 8), (12, 3), (60, 5), (58, 28), (12, 30), (3, 24)], 0.8)
    p.fill(q, RUST)
    p.outline(q, 2, again=1)
    p.fill(ellipse(11, 16, 2.6, 2.6), paint.INK)
    return p


@picture
def daily_leaf():
    """One day of a calendar that tears off, on a nail: 158 x 112. The game writes on it."""
    p = Page(158, 112, seed=373)
    under = rag(p, [(8, 14), (150, 12), (153, 106), (10, 109)], 1.2)
    p.fill(under, "a8986f")
    p.outline(under, 2, again=1)
    q = rag(p, [(5, 9), (152, 7), (150, 101), (118, 104), (7, 103)], 1.4)
    p.fill(q, "d9c69a")
    p.hatch([(120, 104), (150, 70), (150, 104)], 50, 6, 1.2, keep=0.7)
    p.fill(rag(p, [(5, 9), (152, 7), (152, 36), (5, 38)], 1.0), RUST)
    p.outline(q, 2.6, again=1)
    p.pen([(6, 38), (80, 36.5), (151, 36)], 2)
    p.fill(ellipse(79, 8, 4.4, 4.4), paint.INK)
    p.fill(ellipse(78, 7, 1.7, 1.7), "b98d48")
    used = Image.open(Path(__file__).resolve().parent.parent / "pictures" / "sheet.png").convert("RGB").crop((60, 700, 1000, 1140)).resize(p.img.size, Image.LANCZOS)
    p.img = ImageChops.multiply(p.img, used.point(lambda v: min(255, int(v * 1.22))))  # as worn as all paper here
    return p


def save(name):
    PICTURES[name]().save(Path(__file__).resolve().parent.parent / "pictures" / f"x_{name}.png")
    return name


if __name__ == "__main__":
    with Pool(4) as pool:
        print(pool.map(save, sys.argv[1:] or PICTURES, 1))
