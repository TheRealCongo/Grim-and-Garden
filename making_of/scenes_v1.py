"""The scenes after a run: who lies in the ground, who hangs in the shaft, who stands on the heap.
python scenes.py [picture ...]      like paint.py, into the same folder"""
import math, os, sys
from pen import Page, curve, ellipse, move, resample
from paint import (BONE, INK, LILAC, MOSS, OCHRE, PAPER, PLUM, RUST, SAND, SCRATCH, SOIL, TEAL, WOOD, body, bone, coffin, fence, grave, hairs, leaf,
    rag, soil_scratches, tree)

HAT, HAIR, SKIN, RING, CLOTH, DARK = "4a3f52", "35272b", "efe6d0", "8a5f86", "70748a", "694563"


def limb(p, line, width, color, stripes=False):
    """A sleeve or a trouser leg."""
    p.pen(line, width + 6, INK, taper=(0, 0), press=0.08)
    p.pen(line, width, color, taper=(0, 0), press=0.08)
    if stripes:
        line = resample(line, 4)
        for off in (-width * 0.22, width * 0.22):
            pts = []
            for a, b in zip(line, line[1:]):
                d = math.dist(a, b) or 1
                pts.append((a[0] - (b[1] - a[1]) / d * off, a[1] + (b[0] - a[0]) / d * off))
            p.pen(pts, 2.2, INK, taper=(0, 0))


def part(p, shape, color, wide=3.0, angle=62, shade=0.4):
    body(p, shape, color, angle, wide, shade)


def shoe(p, x, y, s=1.0, turn=0.0, flip=False):
    """The ankle at x, y, the toes to the right."""
    m = lambda pts: move(pts, x, y, s, turn, flip)
    part(p, m(curve([(-15, -12), (10, -14), (15, 0), (42, 4), (54, 16), (48, 22), (-15, 21)], True)), WOOD, 3 * s)
    p.pen(m([(-14, 16), (52, 17)]), 2.4 * s)
    p.pen(m([(2, -4), (14, -8)]), 2 * s, BONE)


def spade(p, x0, y0, x1, y1, s=1.0):
    """A long shovel from its grip to its tip."""
    turn = math.degrees(math.atan2(x0 - x1, y1 - y0))
    long = math.dist((x0, y0), (x1, y1))
    m = lambda pts: move(pts, x0, y0, 1, turn)
    limb(p, m([(0, 0), (1, long - 70 * s)]), 6 * s, WOOD)
    limb(p, m([(-17 * s, -2), (17 * s, 1)]), 6 * s, WOOD)
    blade = m([(a * s, long + b * s) for a, b in curve([(-24, -86), (0, -80), (24, -86), (27, -44), (0, 0), (-27, -44)], True)])
    part(p, blade, TEAL, 3.2 * s, 62 + turn)
    p.pen(m([(0, long - 72 * s), (1, long - 30 * s)]), 2.2 * s)


# ------------------------------------------------ where they are

NIGHT, DEEP, COLD = "3a3045", "241b28", "5d6b52"


def lost_back():
    """Night over a cut through the ground, with a hollow in it that fits him: the ground at 392, its floor at 668."""
    p = Page(1280, 720, NIGHT, 210)
    r = p.rng
    p.fill(rag(p, curve([(-20, -20), (560, -20), (500, 60), (640, 150), (560, 330), (-20, 380)]), 4), "4a3d58")
    p.fill(rag(p, curve([(-20, 200), (160, 150), (420, 190), (700, 140), (1000, 200), (1300, 150), (1300, 420), (-20, 420)]), 4), COLD, 0.75)
    moon = ellipse(640, 86, 44, 42, wob=0.03, rng=r)
    p.fill(moon, "b9b59a")
    p.outline(moon, 2.2, again=2.5)
    p.hatch(ellipse(656, 94, 32, 34), 64, 5, 1.1, keep=0.7)
    for y, x0, x1 in ((104, 560, 712), (74, 600, 760), (190, 40, 260), (214, 90, 330)):  # torn cloud
        p.pen(curve([(x0, y), ((x0 + x1) / 2, y - 6), (x1, y + 3)]), 5, NIGHT, again=4)
    far = curve([(-20, 330), (120, 290), (300, 326), (520, 280), (760, 320), (1000, 290), (1300, 310)]) + [(1300, 460), (-20, 460)]
    p.fill(far, "3f4a3c")
    with p.inside(far):
        p.hatch(far, 74, 6, 1.2, keep=0.7)
    p.pen(far[:-2], 2.6, again=2)
    tree(p, 716, 392, 92, -98, 20)
    fence(p, curve([(-10, 372), (40, 366), (90, 376)]), 18, 60)
    top = curve([(-20, 396), (120, 382), (340, 392), (560, 384), (760, 398), (1000, 386), (1300, 396)])
    soil = top + [(1300, 740), (-20, 740)]
    p.fill(soil, SOIL)
    soil_scratches(p, soil, ((-20, 420, 12, 15), (260, 440, -8, 17), (740, 430, 9, 19), (700, 580, -12, 17), (960, 440, 14, 19), (980, 600, -9, 17)))
    p.pen(top, 6, again=3)
    for i in range(150):
        x, y = top[r.randrange(4, len(top) - 4)]
        p.pen([(x, y + 2), (x + r.uniform(-9, 9), y - r.uniform(6, 18))], 1.8, r.choice([INK, INK, "56633f"]), taper=(0, 0.8))
    hollow = rag(p, curve([(12, 580), (26, 484), (150, 446), (380, 456), (610, 440), (744, 480), (764, 590), (738, 676), (400, 688), (44, 682)], True), 4)
    hairs(p, hollow, 70, 13, SCRATCH)
    p.fill(hollow, "211726")
    p.pen(hollow + [hollow[0]], 2.6, SCRATCH, again=2.4)
    for x, long in ((60, 60), (250, 34), (560, 40), (400, 30)):  # roots hang into it
        pts = [(x, 456)]
        for k in range(5):
            pts.append((pts[-1][0] + r.uniform(-9, 9), pts[-1][1] + long / 5))
        p.pen(curve(pts), 4, SCRATCH, taper=(0, 0.7))
    floor = curve([(38, 662), (260, 670), (480, 666), (748, 660)])
    p.fill(floor + [(736, 682), (400, 692), (44, 686)], SOIL)
    p.pen(floor, 3, SCRATCH, again=2)
    for x, y, t in ((796, 640, 24), (22, 700, -30), (1230, 500, 50)):
        bone(p, x, y, t)
    return p


def stone():
    """A gravestone of some size, 400 x 430; the writing goes between 70 and 330, from 110 down."""
    p = Page(400, 430, seed=211)
    s = [(40, 424), (30, 250), (44, 120), (84, 48), (168, 14), (256, 20), (326, 62), (356, 140), (362, 262), (350, 424)]
    s = rag(p, curve(s[1:-1]) + [s[-1], s[0]], 1.6)
    p.fill(move(s, 12, 6), INK)
    p.fill(s, "8f9a90")
    with p.inside(s):
        p.fill(move(s, 14, 22), "a9b0a0")
        p.hatch([(300, 0), (400, 0), (400, 430), (322, 430)], 64, 5, 1.4)
        p.hatch([(0, 300), (400, 330), (400, 430), (0, 430)], 20, 7, 1.2, keep=0.5)
        p.hatch([(20, 0), (130, 0), (30, 130)], 50, 7, 1.1, keep=0.6)
        p.fill(rag(p, curve([(20, 430), (30, 380), (90, 396), (150, 384), (230, 408), (320, 388), (380, 402), (380, 440), (20, 440)], True), 2), "6d7a4c")
    p.outline(s, 4.6, again=3)
    p.pen(curve([(352, 176), (332, 200), (340, 226), (320, 262)]), 3)  # cracked, like everybody
    skull = move(curve([(-19, 2), (-20, -16), (0, -28), (20, -16), (19, 2), (10, 8), (9, 18), (-9, 18), (-10, 8)], True), 196, 62)
    p.fill(skull, BONE)
    p.outline(skull, 2.6)
    for q in (-8, 8):
        p.fill(ellipse(196 + q, 58, 5, 6), INK)
    for side in (-1, 1):
        for k in range(3):
            w = move(curve([(20, 0), (54, -14 + k * 9), (70 - k * 8, 2 + k * 9), (44, 8 + k * 5)], True), 196, 58, 1, 0, side < 0)
            p.pen(w, 2)
    return p


def shaft_back():
    """Between two worlds: a hole through everything, the old light far above at 640, 40."""
    p = Page(1280, 720, INK, 212)
    r = p.rng
    for k, (color, w) in enumerate((("241b28", 1.0), (SOIL, 0.82), ("3b2d3e", 0.64), ("4c3b4c", 0.47))):
        steps = ((1.05, 740), (0.98, 560), (0.86, 400), (0.7, 250), (0.5, 120), (0.3, 46))
        left = [(640 - 640 * w * f + r.uniform(-16, 16), y) for f, y in steps]
        right = [(640 + 640 * w * f + r.uniform(-16, 16), y) for f, y in steps[::-1]]
        p.fill(rag(p, curve(left) + curve(right), 5), color)
        for q in (left, right):  # roots along the wall
            p.pen(curve(q), 3, SCRATCH, again=3)
            for x, y in resample(curve(q), 46):
                if r.random() < 0.45:
                    side = 1 if q is left else -1
                    pts = [(x, y)]
                    for _ in range(4):
                        pts.append((pts[-1][0] + side * r.uniform(4, 16), pts[-1][1] + r.uniform(-4, 14)))
                    p.pen(curve(pts), r.uniform(3, 7), INK, taper=(0, 0.8))
    hole = rag(p, curve([(540, 38), (570, 10), (650, 2), (730, 14), (748, 42), (700, 66), (620, 72), (560, 62)], True), 3)
    for a in range(20, 170, 13):  # what is left of the daylight
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        long = r.uniform(80, 170)
        p.pen([(644 + c * 90, 40 + s * 40), (644 + c * (90 + long), 40 + s * (40 + long))], 3, OCHRE, taper=(0, 0.9))
    p.fill(hole, OCHRE)
    p.fill(ellipse(656, 34, 34, 18, wob=0.05, rng=r), BONE)
    p.outline(hole, 4, again=3)
    for x, y in resample(hole, 12):
        if y > 44:
            p.pen([(x, y - 2), (x + r.uniform(-4, 4), y + r.uniform(8, 20))], 2, MOSS, taper=(0, 0.8))
    return p


def shaft_glow():
    """The next world from above, in greys; the game gives it its colour: 1280 x 330."""
    p = Page(1280, 330, seed=213)
    r = p.rng
    for color, high, w in (("6e6e6e", 0, 620), ("a6a6a6", 70, 500), ("e4e4e4", 150, 360)):
        line = [(640 - w, 340)] + [(640 - w + w * 2 * k / 12, 340 - (300 - high) * math.sin(math.pi * k / 12) ** 0.7 + r.uniform(-9, 9)) for k in range(1, 12)] + [(640 + w, 340)]
        shape = rag(p, curve(line), 4)
        p.fill(shape, color)
        with p.inside(shape):
            p.hatch(shape, 84, 13, 1.4, INK, keep=0.35)
    return p


def arm(p, line, width, color):
    p.pen(line, width + 8, INK, taper=(0, 0), press=0.1)
    p.pen(line, width, color, taper=(0, 0), press=0.1)


def rose(p, x, y, s):
    shape = ellipse(x, y, s, s * 0.92, wob=0.09, rng=p.rng)
    p.fill(shape, "8c3a45")
    p.outline(shape, 3, again=1.6)
    p.pen(curve([(x + math.cos(a * 0.7) * s * 0.075 * a, y + math.sin(a * 0.7) * s * 0.07 * a) for a in range(1, 12)]), 2.4)
    for t in (150, 30):
        leaf(p, x + math.cos(math.radians(t)) * s, y + math.sin(math.radians(t)) * s, s * 0.6, t, MOSS)


def arm_widow():
    """Bramble with elbows and a mourning cuff: 520 x 720. All three reach up from below and hold him at 420, 120."""
    p = Page(520, 720, seed=214)
    r = p.rng
    line = curve([(70, 740), (40, 560), (62, 430), (40, 300), (150, 190), (232, 84), (330, 70), (396, 86)])
    arm(p, line, 26, DARK)
    for i, (x, y) in enumerate(resample(line, 30)[1:-3]):
        a = r.uniform(-50, 50) + (180 if i % 2 else 0)
        p.fill(move([(-7, 0), (0, -5), (30, -3), (0, 7)], x, y, 1, a), INK)
        p.fill(move([(-2, 0), (4, -2), (20, -1), (4, 3)], x, y, 1, a), LILAC)
    for x, y, s in ((62, 430, 1.0), (44, 306, 1.25), (222, 98, 1.1)):  # a rose on every joint
        rose(p, x, y, 22 * s)
    cuff = [(286, 40), (344, 34), (352, 60), (344, 108), (292, 116), (300, 96), (284, 84), (296, 64)]
    part(p, cuff, "b9a9c4")
    for k in range(4):
        p.pen(curve([(300, 50 + k * 16), (320, 56 + k * 15), (342, 50 + k * 15)]), 1.6)
    for pts in ([(366, 72), (420, 60), (462, 92), (452, 132)], [(372, 86), (430, 84), (470, 116), (450, 152)], [(370, 98), (420, 104), (456, 134), (432, 168)], [(360, 104), (376, 136), (402, 150), (430, 142)]):
        q = curve(pts)
        p.pen(q, 19, INK, taper=(0, 0.25))
        p.pen(q, 12, DARK, taper=(0, 0.25))
        p.fill(move([(-3, -6), (22, 0), (-3, 6)], *q[-1], 1, math.degrees(math.atan2(q[-1][1] - q[-4][1], q[-1][0] - q[-4][0]))), BONE)
    return p


def glove(p, x, y, s=1.0, turn=0.0, color=BONE):
    """A cotton glove closed round something; the wrist at x, y, the fingers to the right and down."""
    m = lambda pts: move(pts, x, y, s, turn)
    for pts in ([(20, -20), (70, -30), (102, 0), (92, 40)], [(24, -8), (74, -8), (104, 24), (86, 60)], [(22, 6), (66, 12), (92, 42), (70, 74)]):
        arm(p, m(curve(pts)), 23 * s, color)
    palm = m(curve([(-6, -22), (30, -36), (56, -22), (54, 14), (24, 28), (-6, 20)], True))
    p.fill(palm, color)
    p.outline(palm, 3.4 * s)
    arm(p, m(curve([(14, 14), (22, 48), (52, 58)])), 21 * s, color)
    for k in range(3):
        p.pen(m([(14 + k * 9, -20), (18 + k * 9, 2)]), 2 * s)


def arm_morell():
    """Three of them, in a row, holding on by the numbers."""
    p = Page(520, 720, seed=215)
    for line, s, more in ((curve([(196, 740), (210, 660), (190, 560), (120, 500)]), 0.8, 10), (curve([(122, 740), (136, 560), (128, 420), (90, 330)]), 0.86, 30), (curve([(50, 740), (34, 520), (72, 300), (180, 134), (300, 78), (340, 80)]), 1.0, 0)):
        arm(p, line, 44, "a8432f")
        a = math.degrees(math.atan2(line[-1][1] - line[-5][1], line[-1][0] - line[-5][0]))
        part(p, move([(-34, -32), (2, -30), (4, 30), (-34, 33)], *line[-1], s, a), "50607f")
        for k in (-16, 0, 16):
            p.fill(move(ellipse(-16, k, 4, 4), *line[-1], s, a), OCHRE)
        glove(p, *line[-1], s, a + more)
    return p


def arm_count():
    """A hand of refuse in an evening glove; it holds him the way one holds a wet sock."""
    p = Page(520, 720, seed=216)
    r = p.rng
    line = curve([(86, 760), (70, 560), (96, 360), (196, 176), (300, 92)])
    arm(p, line, 104, "5d5a3c")
    for k, (x, y) in enumerate(resample(line, 26)[:13]):  # what it is made of
        a, x, y = r.uniform(0, 360), x + r.uniform(-46, 46), y + r.uniform(-8, 8)
        if k % 4 == 0:
            p.fill(ellipse(x, y, 17, 16), BONE)
            p.outline(ellipse(x, y, 17, 16), 2.4)
            p.pen([(x, y - 9), (x, y), (x + 7, y + 3)], 2)
        elif k % 4 == 1:
            bone(p, x, y, a)
        elif k % 4 == 2:
            fish = move([(-20, -4), (8, -5), (20, -14), (12, 0), (20, 13), (8, 5), (-20, 4)], x, y, 1, a)
            p.fill(fish, TEAL)
            p.outline(fish, 2)
        else:
            leaf(p, x, y, 24, a, RUST)
    sleeve = curve([(74, 366), (120, 250), (176, 150), (262, 70)]) + curve([(330, 122), (262, 196), (206, 282), (164, 404)]) + [(140, 388), (122, 412), (102, 384), (88, 398)]
    part(p, sleeve, BONE, 4)
    for x, y in ((214, 150), (184, 192), (160, 238)):
        p.fill(ellipse(x, y, 7, 7), OCHRE)
        p.outline(ellipse(x, y, 7, 7), 2)
    for pts, w in (([(330, 60), (390, 16), (450, 14), (478, 46)], 34), ([(336, 72), (404, 34), (456, 40), (470, 76)], 34), ([(334, 84), (400, 66), (440, 84), (432, 122)], 33)):
        arm(p, curve(pts), w, BONE)
    palm = curve([(254, 74), (300, 34), (352, 38), (372, 84), (340, 124), (290, 130)], True)
    p.fill(palm, BONE)
    p.outline(palm, 4)
    arm(p, curve([(306, 116), (352, 150), (404, 138)]), 32, BONE)
    p.fill(ellipse(420, 26, 12, 9), RUST)  # a ring, over the glove
    p.outline(ellipse(420, 26, 12, 9), 2.6)
    return p


def clipping():
    """The front page of the Daily Compost, torn out: 440 x 540."""
    from paint import lettering
    p = Page(440, 540, seed=217)
    s = rag(p, [(14, 14), (150, 8), (300, 18), (424, 10), (418, 180), (428, 330), (416, 470), (372, 500), (330, 486), (270, 520), (210, 498), (140, 526), (80, 500), (20, 516), (10, 350), (22, 180)], 3)
    p.fill(move(s, 8, 9), INK)
    p.fill(s, PAPER)
    with p.inside(s):
        p.hatch([(0, 0), (70, 0), (0, 90)], 46, 6, 1.1, SCRATCH, keep=0.7)
        p.hatch([(430, 380), (440, 540), (250, 540)], 46, 6, 1.1, SCRATCH, keep=0.7)
    p.outline(s, 3.2, again=2.4)
    lettering(p, "THE DAILY COMPOST", 44, 396, lambda u: 30 + 5 * math.sin(u * 5), lambda u: 66 + 4 * math.sin(u * 4 + 1), INK)
    for y in (76, 98):
        p.pen([(34, y), (220, y - 2), (404, y + 1)], 2.2, taper=(0, 0))
    return p


def small(draw, seed_, w=100, h=100):
    p = Page(w, h, seed=seed_)
    draw(p)
    return p


def _boot(p):
    limb(p, [(32, 38), (24, 14)], 26, WOOD)
    shoe(p, 36, 46, 1.2, 12)


def _spoon(p):
    p.pen([(24, 80), (62, 36)], 11, INK, taper=(0, 0))
    p.pen([(24, 80), (62, 36)], 5, SAND, taper=(0, 0))
    part(p, ellipse(68, 28, 17, 12, -50), SAND)


def _clock(p):
    part(p, ellipse(50, 50, 30, 29, wob=0.05, rng=p.rng), BONE, 3.6)
    p.pen([(50, 30), (50, 50), (64, 58)], 4)
    for a in range(0, 360, 45):
        p.fill(ellipse(50 + math.cos(math.radians(a)) * 23, 50 + math.sin(math.radians(a)) * 22, 2.4, 2.4), INK)


def _letter(p):
    part(p, [(16, 34), (82, 26), (86, 68), (20, 76)], PAPER)
    p.pen([(16, 34), (54, 54), (82, 26)], 2.6)
    p.fill(ellipse(54, 54, 8, 8), RUST)


def _skull(p):
    part(p, curve([(24, 44), (32, 20), (56, 14), (78, 30), (76, 54), (64, 62), (62, 80), (38, 78), (36, 62)], True), BONE, 3.4)
    for x in (42, 63):
        p.fill(ellipse(x, 44, 7.5, 8.5), INK)
    for x in (45, 51, 57):
        p.pen([(x, 68), (x, 79)], 2)


def _bones(p):
    bone(p, 46, 40, 30)
    bone(p, 56, 64, -24)


def big_key():
    """The key, large: 260 x 120, hanging from its ring."""
    p = Page(260, 120, seed=226)
    ring = curve([(14, 58), (30, 20), (72, 16), (96, 52), (74, 96), (32, 98)], True)
    p.fill(ring, OCHRE)
    p.outline(ring, 4, again=2)
    for hx, hy, w in ((36, 46, 11), (68, 44, 11), (52, 72, 12)):
        q = ellipse(hx, hy, w, w, wob=0.06, rng=p.rng)
        p.erase(q)
        p.outline(q, 3)
    part(p, [(94, 48), (228, 50), (232, 64), (94, 66)], OCHRE, 3.6)
    for x, long in ((180, 34), (204, 42), (222, 30)):
        part(p, [(x - 8, 62), (x + 6, 62), (x + 8, 62 + long), (x - 7, 60 + long)], OCHRE)
    p.fill(ellipse(104, 57, 9, 16), RUST)
    p.outline(ellipse(104, 57, 9, 16), 3)
    return p


# ------------------------------------------------ what grows from him: 90 x 112, rooted at 45, 104

def _toadstools(p):
    for x, h, s, c in ((62, 46, 0.7, OCHRE), (40, 78, 1.0, RUST)):
        stem = curve([(x - 6, 106), (x - 4, 106 - h * 0.6), (x - 5, 106 - h)]) + curve([(x + 5, 106 - h), (x + 6, 106 - h * 0.5), (x + 8, 106)])
        p.fill(stem, BONE)
        p.outline(stem, 2.6)
        part(p, move(curve([(-30, 6), (-24, -12), (0, -26), (24, -12), (31, 5), (0, 10)], True), x, 106 - h, s), c)
        for dx, dy in ((-12, -6), (4, -14), (14, -2)):
            p.fill(ellipse(x + dx * s, 106 - h + dy * s, 4 * s, 3.4 * s), BONE)


def _bloom(p):
    stem = curve([(45, 108), (38, 80), (50, 56), (44, 34)])
    p.pen(stem, 7, INK, taper=(0, 0))
    p.pen(stem, 3.4, MOSS, taper=(0, 0))
    for x, y, t in ((42, 84, 200), (48, 62, -20)):
        leaf(p, x, y, 21, t, "8a9448")
    for a in range(0, 360, 51):
        q = move(ellipse(16, 0, 13, 8), 44, 30, 1, a)
        p.fill(q, LILAC)
        p.outline(q, 2.2, again=0)
    p.fill(ellipse(44, 30, 9, 9), OCHRE)
    p.outline(ellipse(44, 30, 9, 9), 2.4)


def _worm(p):  # came up to see what is going on, in a sleeping cap
    q = curve([(34, 106), (24, 78), (46, 60), (44, 40)])
    arm(p, q, 17, "c08a78")
    for x, y in ((29, 90), (32, 72), (45, 58)):
        p.pen([(x - 8, y), (x + 8, y + 2)], 1.8)
    one = ellipse(46, 38, 12, 12)
    p.fill(one, BONE)
    p.outline(one, 2.6)
    p.fill(ellipse(49, 40, 4, 4.6), INK)
    p.fill([(33, 34), (60, 34), (59, 27), (34, 26)], "a06a78")
    p.pen([(33, 34), (60, 34)], 2.6)
    p.pen(curve([(10, 108), (30, 100), (56, 100), (80, 108)]), 5, SCRATCH)


# ------------------------------------------------ the end of it all

def flower(p, x, y, color, s=1.0):
    stem = curve([(x, y + 34 * s), (x - 5 * s, y + 18 * s), (x, y)])
    p.pen(stem, 5.5 * s, INK, taper=(0, 0))
    p.pen(stem, 2.6 * s, "8a9448", taper=(0, 0))
    for a in range(0, 360, 60):
        q = move(ellipse(11, 0, 9, 6), x, y, s, a + x)
        p.fill(q, color)
        p.outline(q, 1.8 * s, again=0)
    p.fill(ellipse(x, y, 6 * s, 6 * s), OCHRE if color != OCHRE else RUST)


def won_back():
    """Low sun, and what is left of the Count: the top of the heap is at 330, 474."""
    p = Page(1280, 720, "dcae5c", 240)
    r = p.rng
    p.fill(rag(p, curve([(-20, -20), (1300, -20), (1300, 130), (1000, 90), (700, 150), (300, 100), (-20, 170)]), 5), "c98f4c", 0.7)
    p.fill(rag(p, curve([(760, -20), (1300, -20), (1300, 420), (1060, 380), (900, 200)]), 5), PLUM, 0.45)
    sun = ellipse(330, 330, 250, 244, wob=0.012, rng=r)
    for a in range(-180, 1, 9):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        long = r.uniform(60, 330)
        p.pen([(330 + c * 268, 330 + s * 262), (330 + c * (268 + long), 330 + s * (262 + long))], r.uniform(3, 8), "f0d58c", taper=(0, 0.9))
    p.fill(sun, "f3e3ae")
    p.outline(sun, 3, again=4)
    with p.inside(sun):
        p.hatch(ellipse(420, 400, 190, 190), 64, 11, 1.3, "d8a850", keep=0.7)
    far = curve([(-20, 470), (200, 430), (420, 480), (640, 420), (900, 470), (1300, 420)]) + [(1300, 740), (-20, 740)]
    p.fill(far, MOSS)
    with p.inside(far):
        p.hatch(far, 74, 7, 1.3, keep=0.6)
    p.pen(far[:-2], 3, again=2)
    for x, y, s, t, k in ((640, 474, 34, -6, 0), (712, 468, 28, 8, 1), (30, 474, 36, 5, 2)):
        grave(p, x, y, s, t, k, [TEAL, OCHRE, PLUM][k])
    front = curve([(-20, 640), (300, 610), (760, 650), (1300, 600)]) + [(1300, 740), (-20, 740)]
    p.fill(front, SOIL)
    heap = curve([(40, 740), (60, 650), (120, 600), (150, 540), (222, 512), (262, 480), (330, 472), (404, 484), (440, 528), (520, 552), (560, 620), (640, 660), (670, 740)])
    p.fill(heap, "5d5a3c")
    with p.inside(heap):
        p.fill(move(heap, -26, 40), "6f6a45")
        p.hatch(heap, 58, 8, 1.5, keep=0.6)
        p.hatch([(420, 460), (700, 460), (700, 740), (380, 740)], -30, 7, 1.5, keep=0.7)
        for _ in range(26):
            leaf(p, r.uniform(60, 640), r.uniform(540, 720), r.uniform(10, 22), r.uniform(0, 360), r.choice([RUST, OCHRE, PLUM, "8a9448"]))
    p.pen(heap, 5.5, again=3)
    # his things
    at = lambda pts: move(pts, 560, 610, 1.0, 24)
    part(p, at(curve([(-56, 4), (-50, -70), (-66, -150), (0, -164), (64, -148), (50, -70), (56, 4)], True)), "33283a", 4.4)
    band = at([(-57, -26), (57, -26), (56, 2), (-56, 2)])
    p.fill(band, RUST)
    p.outline(band, 3)
    brim = at(curve([(-96, -2), (0, 12), (96, -4), (60, 18), (0, 24), (-62, 18)], True))
    p.fill(brim, "33283a")
    p.outline(brim, 4)
    glass = ellipse(150, 618, 27, 26, wob=0.04, rng=r)  # his monocle, still disapproving
    p.fill(glass, BONE)
    p.outline(glass, 5, OCHRE, again=1)
    p.outline(ellipse(150, 618, 31, 30), 2.4)
    p.fill(ellipse(156, 622, 8, 9), INK)
    p.pen([(128, 606), (174, 600)], 6)
    p.pen(curve([(120, 632), (96, 664), (116, 700)]), 2.6)
    for color, more in ((INK, 6), (TEAL, 0)):  # a fork
        p.pen([(224, 592), (200, 520)], 5 + more, color, taper=(0, 0))
        p.pen(move([(-10, 0), (10, 0)], 199, 520, 1, -18), 3 + more, color, taper=(0, 0))
        for k in (-9, 0, 9):
            p.pen(move([(k, 0), (k, -26)], 199, 520, 1, -18), 2.6 + more * 0.7, color, taper=(0, 0))
    part(p, curve([(404, 596), (410, 628), (430, 638), (452, 628), (462, 594)]), BONE, 3.4)
    p.fill(ellipse(433, 595, 29, 7), "6b4a32")
    p.outline(ellipse(433, 595, 29, 7), 3)
    p.pen(curve([(460, 602), (480, 604), (474, 622), (454, 622)]), 4)
    for x, y, c in ((92, 616, LILAC), (300, 560, RUST), (380, 540, BONE), (490, 560, LILAC), (250, 650, OCHRE), (340, 660, LILAC), (610, 668, RUST)):
        flower(p, x, y, c, 1.25)
    for i in range(110):
        x = r.uniform(680, 1290)
        p.pen([(x, 646), (x + r.uniform(-9, 9), 646 - r.uniform(8, 26))], 2, taper=(0, 0.8))
    return p


PICTURES = {f.__name__: f for f in (lost_back, stone, shaft_back, shaft_glow, arm_widow, arm_morell, arm_count, clipping, big_key, won_back)}
for i, (name, draw) in enumerate({"boot": _boot, "spoon": _spoon, "clock": _clock, "letter": _letter, "skull": _skull, "bones": _bones}.items()):
    PICTURES["drift_" + name] = lambda draw=draw, i=i: small(draw, 220 + i)
for i, (name, draw) in enumerate({"rotten": _toadstools, "bloom": _bloom, "burrow": _worm}.items()):
    PICTURES["sprout_" + name] = lambda draw=draw, i=i: small(draw, 230 + i, 90, 112)

if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures")
    for name in sys.argv[1:] or PICTURES:
        PICTURES[name]().save(os.path.join(folder, name + ".png"))
        print(name, flush=True)
