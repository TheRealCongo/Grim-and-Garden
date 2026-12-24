"""The way down, between two worlds: python ui/source/shaft.py [names]. He hangs by the sock at 480, 92 on a 1280 x 720 screen; every arm has a
back (arm_*) and the fingers that go over him (grip_*), both 640 x 720 with the corner at 0, 0."""
import math
import sys
from pathlib import Path
import numpy as np
from PIL import ImageChops, ImageFilter
from nib import INK, Sheet, along, limb, place, spline
from night import bone, leaf, root
from undertaker import boot, oval

LIGHT, DAY = (-0.35, -0.94), "f0dc9c"
ROSE, ROSE2, GOLD, GOLD2, BONE, BONE2 = "a83f4e", "642738", "cf9f45", "8a6230", "e6dbc0", "a594a0"


def skull(s, x, y, k, turn=0, color="cfc3b0", dark="85798a"):
    at = place(x, y, k, turn)
    s.form([at([(-20, 4), (-24, -14), (-12, -32), (10, -33), (24, -16), (21, 4)]), at([(21, 4), (13, 9), (12, 21)]), at([(12, 21), (0, 24), (-11, 21)]), at([(-11, 21), (-12, 9), (-20, 4)])], color, dark, 6 * k, 1.6, (1, 3.4))
    for ex, r in ((-9, 7), (10, 6)):
        s.form(oval(*at([(ex, -8)])[0], r * k, r * 1.15 * k), INK, None, 0, 0, (0.5, 1))
    s.line(at([(1, 0), (-2, 6)]), 2.6 * k, 0.6)
    for tx in (-5, 1, 6):
        s.line(at([(tx, 13), (tx, 21)]), 1.7 * k, 0.8)


def shaft_back():
    """Looking up the way he came: ring over ring of earth, crooked, and one last bit of daylight."""
    s = Sheet(1280, 720, LIGHT, DAY, 71)
    s.lay(s.mask([(0, 0), (1280, 0), (1280, 720), (0, 720)]), "1d1621")
    rings = ((640, 330, 780, 520, "271d2c"), (600, 236, 585, 420, "31253a"), (530, 176, 440, 318, "3e2f46"), (548, 120, 316, 218, "4d3b52"), (512, 82, 214, 146, "614b5c"), (526, 50, 134, 88, "7d6465"), (516, 26, 74, 48, "eddc9f"))
    for i, (cx, cy, rx, ry, c) in enumerate(rings):
        n = 46 - i * 4
        pts = []
        for k in range(n):
            a = math.tau * k / n
            bump = 1 + 0.035 * math.sin(a * 3 + i * 2) + 0.03 * math.sin(a * 7 + i) + float(s.rng.uniform(-0.028, 0.028))
            pts.append((cx + math.cos(a) * rx * bump, cy + math.sin(a) * ry * bump))
        q = spline(pts + [pts[0]])
        m = s.mask(q)
        s.lay(m, c)
        lit = ImageChops.subtract(m, s.moved(m, 0, -5.5 + i * 0.5))  # the light falls on the near edge of every ring
        s.lay(lit, ("4a3a50", "5a4660", "6d566c", "866d76", "a88c80", "d3b685", "fff2c4")[i])
        s.ribbon(q, np.full(len(q), 4.6 - i * 0.4))
        if i < 6:
            nx, ny, nrx, nry = rings[i + 1][:4]
            for k in range(64 - i * 6):  # scratches that all point at the way out
                a = float(s.rng.uniform(0, math.tau))
                u, v = float(s.rng.uniform(0.02, 0.25)), float(s.rng.uniform(0.3, 0.75))
                at = lambda t: ((cx + math.cos(a) * rx) * (1 - t) + (nx + math.cos(a + 0.12) * nrx) * t, (cy + math.sin(a) * ry) * (1 - t) + (ny + math.sin(a + 0.12) * nry) * t)
                s.line([at(u), at((u + v) / 2), at(v)], 2.6 - i * 0.25, 1.4, 0.3, clip=m)
    # what sticks out of the walls
    for x, y, w, h, t, c in ((108, 470, 46, 30, 24, "453648"), (52, 250, 34, 24, -16, "3e3143"), (250, 610, 40, 24, 12, "3a2d3f"), (1180, 610, 44, 28, -18, "3a2d3f"), (806, 520, 34, 22, -24, "4a3a50"), (214, 330, 26, 18, 30, "564459"), (760, 292, 20, 14, -30, "6b566a"), (356, 210, 16, 11, 24, "75606f")):
        s.form(oval(x, y, w, h, t, 7), c, "281d2d", 8, 2, (1.2, 3.6))
    for pts, w in (([(-10, 560), (70, 540), (130, 566), (170, 548), (206, 574)], 15), ([(74, 541), (110, 510), (150, 516)], 7), ([(-10, 150), (60, 168), (110, 150), (150, 176)], 12), ([(880, 700), (850, 650), (800, 644), (770, 612)], 13), ([(846, 648), (838, 606), (816, 590)], 7),
                   ([(262, 236), (306, 246), (330, 276)], 7), ([(842, 206), (800, 214), (780, 244), (752, 240)], 8), ([(660, 30), (676, 60), (664, 84), (680, 108)], 5), ([(420, 40), (404, 66), (414, 84)], 4)):
        root(s, pts, w, "5d4a5a")
    bone(s, 172, 420, 38, 1.2)
    bone(s, 836, 450, -52, 1.0)
    skull(s, 74, 372, 0.95, -18, "a79a96", "63566a")
    skull(s, 700, 206, 0.5, 14, "b3a498", "75657a")
    # somebody's coffin, end first
    s.shift = (-54, 156)
    s.form([[(806, 330), (842, 300)], [(842, 300), (888, 318)], [(888, 318), (896, 372)], [(896, 372), (850, 398)], [(850, 398), (812, 380)], [(812, 380), (806, 330)]], "6b4a3e", "3b2830", 9, 2, (1.4, 4.6))
    s.form([[(822, 340), (844, 318)], [(844, 318), (876, 332)], [(876, 332), (881, 364)], [(881, 364), (850, 382)], [(850, 382), (826, 370)], [(826, 370), (822, 340)]], "7d5a48", "4b3336", 6, 0, (0.8, 2.6))
    s.line([(851, 332), (853, 368)], 3.4, 3.4, ink="3b2830")
    s.line([(838, 345), (866, 343)], 3.4, 3.4, ink="3b2830")
    s.shift = (0, 0)
    # the light comes down in two steps
    for w0, w1, a in ((52, 250, 0.10), (30, 140, 0.10)):
        m = s.mask([(516 - w0, 40), (516 + w0, 40), (500 + w1, 720), (500 - w1, 720)])
        s.lay(m.filter(ImageFilter.GaussianBlur(10)), DAY, a, False)
    return s


def shaft_glow():
    """What waits below shines up: white, the game gives it the colour of the next world. 1280 x 330"""
    s = Sheet(1280, 330, seed=72)
    s.img.paste((255, 255, 255), (0, 0) + s.size)
    for h, a in ((300, 70), (210, 120), (120, 200), (56, 255)):
        line = [(-20 + i * 66, 330 - h * (0.55 + 0.45 * math.sin(math.pi * (i + 1) / 22)) + float(s.rng.uniform(-9, 9))) for i in range(21)]
        s.seen = ImageChops.lighter(s.seen, s.mask(spline(line) + [(1320, 350), (-20, 350)]).point(lambda v: v * a // 255))
    return s


def deep(shapes, seed):
    """The first thing you would see of the next world: 1280 x 170, black against its own light."""
    s = Sheet(1280, 170, LIGHT, DAY, seed)
    shapes(s)
    return s


def ground(s, pts):
    q = spline(pts)
    s.lay(s.mask(q + [(1300, 190), (-20, 190)]), "2a1b2b")
    s.line(pts, 2, 3.4, 2, 3.4)


def deep_widow():
    def chapel(s):
        for x, h, w in ((330, 92, 20), (388, 130, 26), (446, 84, 18), (706, 104, 22), (764, 70, 16), (930, 86, 20)):  # spires
            s.form([[(x - w, 180), (x - w * 0.8, 170 - h * 0.5)], [(x - w * 0.8, 170 - h * 0.5), (x - 3, 150 - h * 0.8), (x + 2, 160 - h)], [(x + 2, 160 - h), (x + 5, 150 - h * 0.8), (x + w * 0.8, 170 - h * 0.5)], [(x + w * 0.8, 170 - h * 0.5), (x + w, 180)], [(x + w, 180), (x - w, 180)]], "2a1b2b", None, 0, 1.4, (1, 2.4))
            s.lay(s.mask(spline(oval(x + 1, 170 - h * 0.42, w * 0.2, w * 0.42)[0])), "e2a0b4")
        for pts in ([(150, 190), (210, 90), (300, 70), (360, 130), (420, 190)], [(470, 190), (540, 80), (620, 60), (690, 110), (730, 190)], [(780, 190), (860, 96), (940, 84), (1010, 190)]):
            a = spline(pts)
            s.ribbon(a, along((11, 7, 10), len(a)), "2a1b2b")
            for i in range(10, len(a) - 8, 15):
                (x, y), k = a[i], 1 if (i // 15) % 2 else -1
                s.line([(x, y), (x + 5 * k, y - 11)], 5, 0.4, ink="2a1b2b")
        ground(s, [(-20, 150), (200, 136), (420, 152), (640, 140), (860, 154), (1100, 140), (1300, 150)])
    return deep(chapel, 91)


def deep_morell():
    def camp(s):
        for x, w, h in ((300, 74, 84), (440, 60, 66), (690, 80, 92), (860, 62, 70)):
            s.form([[(x - w, 180), (x - w * 0.4, 170 - h * 0.6), (x, 160 - h)], [(x, 160 - h), (x + w * 0.4, 170 - h * 0.6), (x + w, 180)], [(x + w, 180), (x - w, 180)]], "2b2a26", None, 0, 1.4, (1, 2.4))
            s.lay(s.mask([(x - 9, 180), (x + 1, 176 - h * 0.62), (x + 13, 180)]), "cfd68c")
        s.line([(774, 180), (776, 90), (773, 14)], 6, 5, 4, ink="2b2a26")
        s.form([[(775, 18), (806, 10), (830, 22), (862, 14)], [(862, 14), (854, 34), (864, 54)], [(864, 54), (832, 62), (808, 50), (775, 58)], [(775, 58), (775, 18)]], "2b2a26", None, 0, 1.4, (1, 2.4))
        for x in (150, 186, 222, 760, 790, 950, 984, 1018):  # on parade
            s.lay(s.mask(spline([(x - 15, 122), (x - 9, 108), (x, 103), (x + 9, 108), (x + 15, 122), (x - 15, 122)]), [(x - 4, 118), (x + 4, 118), (x + 5, 160), (x - 5, 160)]), "2b2a26")
            s.line([(x + 11, 160), (x + 12, 92)], 2.6, 1.6, ink="2b2a26")
        ground(s, [(-20, 146), (200, 150), (420, 140), (640, 152), (860, 142), (1100, 152), (1300, 144)])
    return deep(camp, 92)


def deep_count():
    def heap(s):
        q = spline([(-20, 170), (120, 140), (230, 96), (330, 110), (430, 66), (560, 44), (690, 72), (790, 112), (900, 92), (1040, 136), (1300, 160)])
        s.lay(s.mask(q + [(1300, 190), (-20, 190)]), "2c2024")
        s.line(q[::30], 2, 3.4, 2, 3.4)
        for x, y, t in ((690, 72, 6),):  # a chandelier, still lit
            p = place(x, y, 1, t)
            s.line(p([(0, 6), (0, -34)]), 7, 5, ink="2c2024")
            for a in (-34, -17, 0, 17, 34):
                s.line(p([(0, -8), (a * 0.7, -4), (a, -20)]), 4, 4, 4, ink="2c2024")
                s.line(p([(a, -18), (a, -28)]), 6, 6, ink="2c2024")
                s.lay(s.mask(spline(p([(a, -42), (a - 4, -32), (a, -28), (a + 4, -32), (a, -42)]))), "ffe9a8")
        for pts, w in (([(250, 100), (262, 60), (290, 50)], 8), ([(430, 70), (410, 30)], 6), ([(560, 48), (572, 20), (562, 8)], 7), ([(880, 96), (902, 62)], 9), ([(792, 112), (780, 80), (800, 66)], 6)):
            s.line(pts, w, w * 0.8, w * 0.6, ink="2c2024")
        for x, y in ((396, 24), (424, 26), (410, 18)):
            s.line([(410, 34), (x, y - 12)], 3.4, 2.4, ink="2c2024")
        s.form([[(296, 104), (292, 62)], [(292, 62), (336, 58)], [(336, 58), (338, 106)], [(338, 106), (296, 104)]], "2c2024", None, 0, 1.4, (1, 2))
        s.lay(s.mask(spline(oval(315, 80, 12, 12)[0])), "e9b45c")
        s.line([(315, 80), (315, 71)], 2.4, 1.4)
        s.line([(315, 80), (321, 83)], 2.4, 1.4)
    return deep(heap, 93)


# ------------------------------------------------ who has him

def cane(s, pts, w, color, dark, thorns=0, seed=0):
    """A bramble cane: thick, ridged, with thorns on both sides."""
    a = spline(pts)
    for i in range(16, len(a) - 14, thorns or 10 ** 6):
        (x, y), (x1, y1) = a[i], a[i + 1]
        side = 1 if (i // thorns) % 2 else -1
        h = np.interp(i, np.linspace(0, len(a), len(w)), w) / 2
        at = place(x, y, 1, math.degrees(math.atan2(y1 - y, x1 - x)) + 90 * side)
        s.form([at([(h - 3, -9), (h + 8, -5), (h + 19, -9)]), at([(h + 19, -9), (h + 9, 5), (h - 3, 8)])], "d9bfa6", "967880", 3, 1, (0.8, 2.8))
    s.rod(pts, w, color, dark, w[0] * 0.28, 2.2, (1.4, 5))
    for off, long in ((-0.16, 1.0), (0.14, 1.0)):
        q = [(x, y) for x, y in a]
        n = len(q)
        for i in range(8, n - 40, 52):
            seg = q[i:i + 36]
            hh = np.interp(i, np.linspace(0, n, len(w)), w)
            dx, dy = seg[-1][1] - seg[0][1], seg[0][0] - seg[-1][0]
            d = math.hypot(dx, dy) or 1
            s.line([(x + dx / d * hh * off, y + dy / d * hh * off) for x, y in seg[::12]], 0.4, 2, 0.4)


def rose(s, x, y, r, t=0):
    at = place(x, y, r / 24, t)
    for k in range(5):
        p = place(*at([(0, 0)])[0], r / 24, t + k * 72)
        s.form([p([(2, -14), (14, -20), (27, -12), (28, 6), (14, 14)]), p([(14, 14), (4, 6), (2, -14)])], ROSE, ROSE2, r * 0.2, 1.6, (1, 3.4), skip=(1,))
    s.form(oval(x, y, r * 0.66, r * 0.62), ROSE, ROSE2, r * 0.18, 1, (1, 3.2))
    s.line(at([(3, 2), (-4, 4), (-7, -4), (1, -10), (9, -4), (7, 7), (-4, 11), (-13, 2)]), 0.8, 2.6, 2.6, 0.6)


def fist(s, at, k, wide, color, dark, nails=None, bend=1.0):
    """The four fingers that go over the ankle, from the left and round. The leg stands at x 16."""
    for i in (3, 2, 1, 0):
        y = -13 + i * 8.6
        long = (0, 3, 2, -3)[i]
        s.rod(at([(-2, y), (14, y - 3.4), (28 + long, y - 1), (31 + long, y + 4.4), (24 + long, y + 7.6 * bend)]), (wide * k, wide * 0.96 * k, wide * 0.88 * k, wide * 0.8 * k, wide * 0.6 * k), color, dark, 2.6 * k, 0.8 * k, (1.1, 3.8))
        s.line(at([(13, y - 6.5), (15, y - 3)]), 0.5, 1.6, 0.4)
        s.line(at([(17, y - 6.5), (18.6, y - 3)]), 0.5, 1.4, 0.4)
        if nails:
            q = place(*at([(24 + long, y + 7.6 * bend)])[0], k, 160)
            s.form([q([(-3, -3), (6, -3), (15, 1)]), q([(15, 1), (6, 4), (-3, 3)])], nails, INK, 1.4 * k, 0.6 * k, (0.8, 2.6))


HOLD = (449, 108)  # `place` here, twice the size, and the ankle runs through x 16; his boot looks out above


def arm_widow(front=False):
    s = Sheet(640, 720, LIGHT, DAY, 73 + front)
    skin, skin2 = "9c84a4", "5f4c70"
    at = place(*HOLD, 2.0)
    if front:
        fist(s, at, 2.0, 6.2, skin, skin2, "4a2c3e")
        s.rod(at([(13, -12), (20, -13), (20.6, -10)]), (2, 2), GOLD, GOLD2, 1, 0.6, (0.6, 1.8))
        return s
    c, d = "75566f", "46324b"
    cane(s, [(150, 760), (196, 620), (140, 500), (190, 380), (140, 262), (206, 160), (300, 110)], (15, 13, 12, 10), "5c475c", "35273a", 34)
    cane(s, [(70, 760), (56, 620), (118, 500), (92, 370), (150, 240), (244, 136), (334, 100), (406, 106)], (48, 44, 40, 32, 23), c, d, 40)
    cane(s, [(36, 700), (120, 610), (66, 500), (140, 400), (90, 290), (176, 210), (170, 140)], (12, 11, 9, 5), "6a5a50", "3b3038", 44)
    for x, y, r, t in ((62, 610, 25, 0), (112, 372, 28, 30), (214, 150, 24, 50)):
        for t2 in (t + 150, t + 20):
            leaf(s, place(x, y, 0.62, t2), 84, 22, "7c8a58", "45543f")
        rose(s, x, y, r, t)
    # a thumb behind, the back of the hand, the cuff
    s.rod(at([(2, 10), (12, 22), (24, 21)]), (13, 12, 8), skin, skin2, 5, 1.6, (1.2, 4))
    s.form([at([(-24, -7), (-10, -15), (4, -19), (13, -16)]), at([(13, -16), (16, 0), (13, 17)]), at([(13, 17), (-6, 14), (-24, 7)]), at([(-24, 7), (-24, -7)])], skin, skin2, 13, 2.2, (1.3, 4.6), skip=(1, 3))
    for i in range(4):
        s.line(at([(-14, -5 + i * 3.4), (-2, -10 + i * 6.6)]), 0.4, 2.2, 0.4)
    m = place(388, 105, 0.86, 4)
    edge = [(34, -46), (28, -34), (40, -26), (31, -13), (42, -4), (32, 9), (40, 20), (28, 30), (33, 44)]
    for dx, col, col2 in ((0, "cbbfd4", "8f7fa6"), (-20, "e4dbe6", "a899ba")):
        s.form([m([(-22, -18), (0, -34), (34 + dx, -46)])] + [m([(a[0] + dx, a[1]), ((a[0] + b[0]) / 2 + dx + 5, (a[1] + b[1]) / 2), (b[0] + dx, b[1])]) for a, b in zip(edge, edge[1:])] + [m([(33 + dx, 44), (0, 32), (-22, 18)]), m([(-22, 18), (-26, 0), (-22, -18)])], col, col2, 10, 2, (1.1, 4))
        for y in (-30, -14, 2, 18, 32):
            s.line(m([(-14, y * 0.45), (8, y * 0.8), (24 + dx, y)]), 0.5, 1.8, 0.4)
    s.rod(m([(-24, -20), (-20, 0), (-24, 20)]), (9, 9, 9), "4e3a52", "2a1d30", 3, 1, (1, 3.2))
    return s


def glove(s, x, y, k, turn, back=True, color="ece4d0", dark="a99fae"):
    """A white glove that has got hold of something running across its fingers."""
    at = place(x, y, k, turn)
    if back:
        s.form([at([(-14, -9), (0, -13), (14, -14)]), at([(14, -14), (17, 0), (14, 15)]), at([(14, 15), (0, 12), (-14, 9)]), at([(-14, 9), (-14, -9)])], color, dark, 4 * k, 1, (1.1, 3.8), skip=(3,))
        for i in (-4, 0, 4):
            s.line(at([(-5, i), (4, i * 1.3)]), 0.5, 1.8, 0.5)
    fist(s, at, k, 8.2, color, dark)
    s.rod(at([(-2, -10), (8, -20), (22, -19)]), (8.4 * k, 7.6 * k, 6 * k), color, dark, 2 * k, 0.8 * k, (1.1, 3.6))


def arm_morell(front=False):
    s = Sheet(640, 720, LIGHT, DAY, 75 + front)
    white, white2, coat, coat2, red, red2 = "ece4d0", "a99fae", "5f7f5f", "384d40", "a5423c", "652834"
    at = place(*HOLD, 2.0)
    if front:
        fist(s, at, 2.0, 8.4, white, white2)
        return s
    # the General's own arm, and a row of others who were told to help
    whole = [(110, 770), (72, 620), (118, 470), (92, 330), (156, 200), (266, 122), (392, 107)]
    for x0, y0, x1, y1, x2, y2 in ((-40, 640, 10, 540, 62, 566), (-40, 420, 0, 330, 62, 372)):
        s.form(limb((x0, y0), (x1, y1), (x2, y2), 24, 20, 17, 0.05, 0.6), red, red2, 9, 2, (1.3, 4.6))
    s.rod(whole, (74, 68, 62, 54, 44, 40), coat, coat2, 19, 2.6, (1.6, 5.4))
    a = spline(whole)
    for i in range(20, len(a) - 60, 46):  # creases
        (x, y), (x1, y1) = a[i], a[i + 2]
        m = place(x, y, 1, math.degrees(math.atan2(y1 - y, x1 - x)))
        s.line(m([(0, 27), (8, 12), (4, 0)]), 3, 1.8, 0.4)
        s.line(m([(20, -25), (15, -12), (19, -4)]), 1.8, 1.2, 0.3)
    s.form([[(84, 486), (112, 478), (138, 484)], [(138, 484), (140, 514)], [(140, 514), (108, 520), (86, 512)], [(86, 512), (84, 486)]], "8b9a62", "55643f", 5, 1.2, (0.9, 2.8))  # mended in the field
    for x, y in ((92, 480), (110, 473), (130, 479), (143, 498), (126, 521), (96, 520)):
        s.line([(x - 3, y - 4), (x + 3, y + 5)], 2, 2, ink="d9cfa8")
    # corporal's stripes, twice
    for k in (0, 1):
        m = place(*a[int(len(a) * (0.58 + 0.045 * k))], 1, 30 + k * 6)
        q = spline(m([(-24, -16), (0, 6), (24, -16)]))
        s.ribbon(q, along((13, 13), len(q)))
        s.ribbon(q, along((8, 8), len(q)), GOLD)
    for x0, y0, x1, y1, x2, y2 in ((230, 800, 250, 700, 168, 640), (330, 800, 272, 510, 164, 446)):
        s.form(limb((x0, y0), (x1, y1), (x2, y2), 24, 20, 17, 0.05, 0.6), red, red2, 9, 2, (1.3, 4.6))
        m = place(x2, y2, 1, math.degrees(math.atan2(y2 - y1, x2 - x1)))
        s.form([m([(-20, -21), (-4, -23)]), m([(-4, -23), (2, 0), (-4, 23)]), m([(-4, 23), (-20, 21)]), m([(-20, 21), (-16, 0), (-20, -21)])], GOLD, GOLD2, 5, 1.6, (1.1, 3.8))
    for x, y in ((62, 566), (62, 372)):
        s.form([[(x - 26, y - 21), (x - 8, y - 21)], [(x - 8, y - 21), (x - 2, y), (x - 8, y + 21)], [(x - 8, y + 21), (x - 26, y + 21)], [(x - 26, y + 21), (x - 22, y), (x - 26, y - 21)]], GOLD, GOLD2, 5, 1.6, (1.1, 3.8))
    glove(s, 70, 566, 1.75, 6)
    glove(s, 66, 374, 1.75, 8)
    glove(s, 152, 634, 1.75, 194)
    glove(s, 150, 440, 1.75, 196)
    # his cuff: gold, red, and rather more gold
    s.rod(at([(0, 12), (12, 25), (25, 24)]), (18, 16, 12), white, white2, 6, 1.8, (1.3, 4.4))
    s.form([at([(-22, -9), (-8, -17), (4, -20), (13, -18)]), at([(13, -18), (17, 0), (13, 19)]), at([(13, 19), (-6, 16), (-22, 9)]), at([(-22, 9), (-22, -9)])], white, white2, 13, 2.2, (1.4, 4.8), skip=(1, 3))
    for i in (-6, 0, 6):
        s.line(at([(-9, i * 0.8), (4, i * 1.3)]), 0.6, 2.6, 0.6)
    m = place(384, 107, 0.86, 1)
    s.form([m([(-46, -31), (10, -36), (24, -38)]), m([(24, -38), (34, 0), (24, 38)]), m([(24, 38), (10, 36), (-46, 31)]), m([(-46, 31), (-38, 0), (-46, -31)])], red, red2, 13, 2.4, (1.5, 5))
    for x in (-36, 14):
        q = spline(m([(x, -33), (x + 9, 0), (x, 33)]))
        s.ribbon(q, along((13, 13), len(q)))
        s.ribbon(q, along((8, 8), len(q)), GOLD)
    for y in (-15, 1, 17):
        s.form(oval(*m([(-8, y)])[0], 6, 6), GOLD, GOLD2, 2.4, 1, (0.9, 3))
    return s


def arm_count(front=False):
    s = Sheet(640, 720, LIGHT, DAY, 77 + front)
    silk, silk2, refuse, refuse2 = "a99bb4", "695b80", "6f5a45", "413233"
    at = place(443, 112, 2.35)
    if front:
        fist(s, at, 2.35, 8.8, silk, silk2)
        q = at([(16, -16)])[0]
        s.rod(at([(10.6, -16.4), (12, -20.4), (17, -20.6)]), (3, 3), GOLD, GOLD2, 1, 0.6, (0.8, 2.2))
        s.form([[(q[0] - 14, q[1] - 13), (q[0] - 7, q[1] - 24), (q[0] + 8, q[1] - 24), (q[0] + 15, q[1] - 13)], [(q[0] + 15, q[1] - 13), (q[0] + 1, q[1] - 1), (q[0] - 14, q[1] - 13)]], "a8433a", "642630", 6, 2, (1.1, 3.6))
        s.line([(q[0] - 12, q[1] - 14), (q[0] + 12, q[1] - 14)], 1, 1.4, 1)
        return s
    whole = [(140, 790), (92, 640), (120, 480), (108, 340), (176, 214)]
    # odds and ends that stick out from behind
    s.rod([(180, 560), (236, 520), (262, 498)], (8, 7, 7), "9a6b42", "5c3b2a", 3, 1.2, (1, 3.4))
    for d in (-12, 0, 12):
        s.line([(258, 500), (272 + d * 0.5, 482 + d * 0.4), (288 + d, 466 + d)], 4.6, 4, 2)
    s.rod([(60, 420), (20, 392), (4, 350)], (13, 11, 9), "7fa06a", "4a6a4a", 4, 1.6, (1.1, 3.8))
    s.rod(whole, (170, 156, 138, 118, 100), refuse, refuse2, 34, 3, (1.8, 6))
    a = spline(whole)
    m = s.mask([])
    lumps = [(28, 700, 40), (150, 720, 48), (214, 660, 34), (24, 590, 34), (130, 640, 40), (206, 590, 30), (60, 640, 34), (46, 500, 34), (186, 510, 34), (110, 560, 40), (40, 430, 30), (176, 420, 34), (100, 470, 38), (52, 350, 30), (178, 350, 32), (110, 390, 38), (90, 310, 32), (160, 290, 34)]
    for i, (x, y, r) in enumerate(lumps):  # rags, peel and worse, one over the other
        turn = float(s.rng.uniform(0, 360))
        at2 = place(x, y, r / 30, turn)
        c, c2 = (("7a6a48", "4a3f36"), ("5f6a48", "3b4338"), ("80654a", "4c3a36"), ("6d5b6a", "433848"), ("85704c", "4d3f36"), ("66574c", "3d3236"))[i % 6]
        s.form([at2([(-36, 6), (-30, -18), (-8, -32)]), at2([(-8, -32), (18, -26), (34, -10)]), at2([(34, -10), (32, 14), (12, 30)]), at2([(12, 30), (-14, 28), (-36, 6)])], c, c2, 10, 1.8, (1.2, 4.2))
        s.line(at2([(-18, -10), (0, -4), (16, -12)]), 0.5, 2.2, 0.4)
        s.line(at2([(-14, 10), (4, 12), (18, 4)]), 0.5, 1.8, 0.4)
    # the inventory
    skull(s, 168, 590, 0.85, 20)
    c = s.form(oval(82, 610, 25, 25), "d9ccaa", "9a8a86", 6, 1.6, (1.3, 4.6))  # a clock, stopped
    s.form(oval(82, 610, 19, 19), "efe6cf", None, 0, 0, (0.8, 2))
    s.line([(82, 611), (82, 598)], 3, 1.4)
    s.line([(82, 611), (92, 616)], 3, 1.4)
    f = place(150, 440, 1, -28)  # a fish, a while ago
    s.line(f([(-34, 0), (0, -2), (32, 0)]), 3, 5, 3)
    s.line(f([(-34, 0), (0, -2), (32, 0)]), 1.4, 3, 1.4, ink=BONE)
    for x in (-18, -8, 2, 12):
        for w, ink in ((4.4, INK), (2.2, BONE)):
            s.line(f([(x - 5, -13), (x, -1), (x - 5, 12)]), w * 0.4, w, w * 0.4, ink=ink)
    s.form([f([(26, -11), (42, -7), (50, 2)]), f([(50, 2), (40, 9), (26, 10)]), f([(26, 10), (31, 0), (26, -11)])], BONE, BONE2, 4, 1.2, (0.9, 3))
    s.form(oval(*f([(37, -1)])[0], 2.4, 2.4), INK, None, 0, 0, (0.4, 0.8))
    s.form([f([(-32, 0), (-48, -13)]), f([(-48, -13), (-43, 0), (-49, 12)]), f([(-49, 12), (-32, 0)])], BONE, BONE2, 3, 1, (0.9, 3))
    t = place(78, 516, 1, -20)  # a tin
    s.form([t([(-20, -24), (20, -24)]), t([(20, -24), (19, 22)]), t([(19, 22), (0, 27), (-19, 22)]), t([(-19, 22), (-20, -24)])], "a5a9b0", "686c7e", 9, 2, (1.2, 4.2))
    s.form(oval(*t([(0, -24)])[0], 20, 6, -20), "4f4652", None, 0, 0, (1, 3))
    s.form([t([(-19, -10), (0, -6), (19.6, -10)]), t([(19.6, -10), (19.4, 11)]), t([(19.4, 11), (0, 16), (-19, 11)]), t([(-19, 11), (-19, -10)])], "a8433a", "642630", 8, 0, (0.8, 2))
    s.form([t([(-20, -26), (-34, -44), (-10, -56), (12, -46)]), t([(12, -46), (8, -34), (-20, -26)])], "a5a9b0", "686c7e", 5, 1.4, (1, 3.4))
    boot(s, place(96, 392, 0.82, -152))
    s.form([[(170, 330), (196, 316), (214, 334), (204, 356)], [(204, 356), (194, 340), (178, 344)], [(178, 344), (170, 330)]], "d09048", "95602c", 5, 1.4, (1, 3.2))  # peel
    bone(s, 118, 700, 32, 1.4)
    e = place(30, 470, 1, 24)  # breakfast
    s.form([e([(-20, 0), (-16, 18), (0, 26), (16, 18), (20, 0)]), e([(20, 0), (12, 7), (6, -2)]), e([(6, -2), (-2, 6), (-9, -3)]), e([(-9, -3), (-14, 5), (-20, 0)])], "ece2cc", "a99bb0", 6, 1.6, (1, 3.6))
    c = place(200, 440, 1, -30)  # and an apple, mostly
    s.form([c([(-14, -20), (0, -14), (14, -20)]), c([(14, -20), (5, 0), (15, 19)]), c([(15, 19), (0, 25), (-14, 19)]), c([(-14, 19), (-5, 0), (-14, -20)])], "d8c48c", "97805c", 5, 1.4, (1, 3.6))
    s.form([c([(-16, -20), (0, -14), (16, -20)]), c([(16, -20), (8, -8), (-8, -8), (-16, -20)])], "a8433a", "642630", 3, 1, (0.9, 3))
    s.line(c([(0, -15), (3, -27)]), 3, 1.6)
    bone(s, 186, 660, -60, 1.1)
    for x, y, t2 in ((52, 560, 200), (204, 520, -30), (60, 350, 210), (212, 300, -10), (40, 720, 190)):
        leaf(s, place(x, y, 0.6, t2), 74, 20, "8a9a50", "4f6140")
    # an evening glove, up past the elbow, as is proper
    g = [(120, 306), (200, 190), (300, 122), (398, 111)]
    s.rod(g, (124, 108, 80, 56), silk, silk2, 24, 3, (1.7, 6))
    for q in ([(222, 262), (232, 226), (216, 196)], [(172, 180), (200, 196), (214, 224)], [(300, 158), (296, 130), (278, 104)], [(330, 80), (344, 104), (336, 138)], [(262, 206), (268, 178), (254, 154)]):
        s.line(q, 0.6, 3, 0.6)
    top = [(74, 250), (92, 262), (98, 282), (116, 286), (124, 306), (144, 304), (156, 322), (174, 316), (188, 330)]
    s.form([[a, b] for a, b in zip(top, top[1:])] + [[(188, 330), (200, 300), (196, 276)], [(196, 276), (150, 256), (112, 214)], [(112, 214), (88, 226), (74, 250)]], "c0b3c8", silk2, 12, 2.4, (1.4, 4.8), skip=(9,))
    for x, y in ((236, 144), (262, 130), (290, 120)):
        s.form(oval(x, y, 7, 7), "f0e6d4", "b4a5b4", 3, 1.2, (0.9, 3))
        s.line([(x + 6, y + 6), (x + 16, y + 14)], 2, 0.5)
    s.form([[(196, 200), (208, 188), (226, 196)], [(226, 196), (230, 214), (216, 224)], [(216, 224), (200, 216), (196, 200)]], refuse2, INK, 4, 0, (1, 3))  # a hole, and what is in it
    s.form(oval(212, 206, 6, 6), "f0e6c8", None, 0, 0, (0.8, 2))
    s.form(oval(214, 207, 2.4, 2.8), INK, None, 0, 0, (0.2, 0.5))
    s.rod(at([(-2, 12), (10, 27), (24, 26)]), (22, 20, 14), silk, silk2, 7, 2, (1.4, 4.6))
    s.form([at([(-22, -11), (-8, -18), (4, -21), (12, -19)]), at([(12, -19), (16, 0), (12, 20)]), at([(12, 20), (-6, 17), (-22, 11)]), at([(-22, 11), (-22, -11)])], silk, silk2, 15, 2.6, (1.5, 5.2), skip=(1, 3))
    for i in (-6, 0, 6):
        s.line(at([(-9, i * 0.8), (4, i * 1.4)]), 0.6, 2.8, 0.6)
    return s


# ------------------------------------------------ what hangs and drifts about

def key(bow):
    """120 x 260, hanging from a ribbon at 60, 4."""
    s = Sheet(120, 260, LIGHT, "fff0c0", 80)
    for pts in ([(60, 4), (52, 22), (60, 44)], [(60, 4), (68, 24), (60, 44)]):
        s.line(pts, 4.4, 4.4, 4.4)
        s.line(pts, 1.8, 1.8, 1.8, ink="a8433a")
    s.rod([(60, 118), (60, 180), (60, 236)], (12, 11, 11), GOLD, GOLD2, 4, 1.8, (1.3, 4.4))
    for y, w in ((190, 27), (208, 20), (224, 30)):
        s.form([[(64, y), (64 + w, y - 1)], [(64 + w, y - 1), (65 + w, y + 11)], [(65 + w, y + 11), (64, y + 10)], [(64, y + 10), (64, y)]], GOLD, GOLD2, 3, 1.4, (1, 3.6), skip=(3,))
    for y, w in ((122, 15), (134, 12)):
        s.form(oval(60, y, w, 5.5), GOLD, GOLD2, 3, 1.4, (1, 3.4))
    bow(s)
    return s


def key_duke():
    def bow(s):
        for t, long in ((-150, 34), (-30, 34), (-116, 36), (-64, 36), (-90, 38)):
            leaf(s, place(60, 66, 0.9, t), long, 8, GOLD, GOLD2)
        s.form([[(60, 58), (30, 62), (18, 84), (32, 106), (60, 122)], [(60, 122), (90, 106), (102, 84), (90, 62), (60, 58)]], GOLD, GOLD2, 9, 2.4, (1.4, 4.8))
        for x in (44, 76):
            s.form(oval(x, 84, 8.5, 9.5), INK, None, 0, 0, (0.8, 1.6))
        s.form([[(42, 101), (60, 105), (78, 101)], [(78, 101), (60, 112), (42, 101)]], INK, None, 0, 0, (0.8, 1.6))
        s.line([(34, 72), (44, 70), (54, 76)], 1, 3.6, 1)
        s.line([(66, 76), (76, 70), (86, 72)], 1, 3.6, 1)
    return key(bow)


def key_widow():
    def bow(s):
        for k in range(6):
            p = place(60, 82, 1, k * 60 + 30)
            s.form([p([(4, -17), (20, -24), (38, -13), (38, 9), (20, 18)]), p([(20, 18), (6, 8), (4, -17)])], GOLD, GOLD2, 6, 2, (1.2, 4), skip=(1,))
        s.form(oval(60, 82, 24, 23), GOLD, GOLD2, 6, 1.8, (1.2, 4))
        s.line([(64, 85), (54, 87), (50, 78), (60, 69), (72, 75), (72, 90), (58, 98), (42, 88)], 1, 3.6, 3.6, 0.8)
        s.form([[(60, 104), (53, 116), (60, 124)], [(60, 124), (67, 116), (60, 104)]], "9fb6c4", "5f7488", 3, 1.6, (1, 3))  # a tear
    return key(bow)


def key_morell():
    def bow(s):
        s.form([[(46, 86), (44, 104), (50, 118)], [(50, 118), (70, 118)], [(70, 118), (76, 104), (74, 86)], [(74, 86), (46, 86)]], GOLD, GOLD2, 6, 1.8, (1.2, 4))
        s.form([[(14, 88), (20, 62), (44, 46), (78, 46), (100, 64), (106, 88)], [(106, 88), (76, 96), (60, 93), (42, 96), (14, 88)]], GOLD, GOLD2, 9, 2.4, (1.4, 4.8))
        for x, y, r in ((42, 66, 7), (66, 60, 8), (86, 74, 6), (58, 80, 5), (30, 80, 4.5)):
            s.form(oval(x, y, r, r * 0.85), INK, None, 0, 0, (0.8, 1.6))
    return key(bow)


def small(seed):
    return Sheet(110, 110, LIGHT, DAY, seed)


def drift_skull():
    s = small(81)
    skull(s, 54, 58, 1.35, 24, BONE, BONE2)
    s.line([(66, 22), (62, 36), (68, 44), (63, 52)], 2.6, 2, 0.4)
    return s


def drift_boot():
    s = small(82)
    boot(s, place(34, 74, 0.86, 18))
    s.form([[(34, 44), (42, 28), (54, 20)], [(54, 20), (56, 32), (48, 50)], [(48, 50), (34, 44)]], "c9b48e", "8c7468", 4, 1.2, (0.9, 3))
    return s


def drift_watch():
    s = small(83)
    s.line([(60, 34), (76, 20), (68, 8), (86, 4)], 4, 4, 4, 1)
    s.line([(60, 34), (76, 20), (68, 8), (86, 4)], 1.6, 1.6, 1.6, 0.4, ink=GOLD)
    s.form(oval(50, 62, 33, 33, 0, 14), GOLD, GOLD2, 8, 2, (1.4, 4.6))
    f = s.form(oval(50, 62, 25, 25, 0, 14), "efe6cf", "bdae9e", 5, 0, (0.9, 2.6))
    for k in range(12):
        a = k * math.tau / 12
        s.line([(50 + math.cos(a) * 18, 62 + math.sin(a) * 18), (50 + math.cos(a) * 22, 62 + math.sin(a) * 22)], 2, 1.4)
    s.line([(50, 63), (43, 47)], 3.4, 1)
    s.line([(50, 63), (62, 56)], 3.4, 1)
    s.line([(66, 44), (56, 56), (60, 66), (46, 78)], 0.4, 1.4, 1.2, 0.3, clip=f)
    return s


def drift_letter():
    s = small(84)
    at = place(54, 56, 1, -14)
    s.form([at([(-42, -28), (42, -28)]), at([(42, -28), (42, 28)]), at([(42, 28), (-42, 28)]), at([(-42, 28), (-42, -28)])], "ddceaa", "a8967e", 7, 2, (1.2, 4.2))
    s.line(at([(-42, -28), (0, 6), (42, -28)]), 1.4, 2.4, 1.4)
    s.line(at([(-42, 28), (-12, -2)]), 1, 1.8, 0.8)
    s.line(at([(42, 28), (12, -2)]), 1, 1.8, 0.8)
    s.form(oval(*at([(0, 6)])[0], 11, 10.5), "a8433a", "642630", 4, 1.6, (1, 3.4))
    s.line(at([(-3, 3), (3, 9)]), 1.8, 1.4)
    s.line(at([(3, 3), (-3, 9)]), 1.8, 1.4)
    return s


def drift_candle():
    s = small(85)
    at = place(52, 66, 1, -20)
    s.form([at([(-12, 30), (-11, 0), (-13, -20)]), at([(-13, -20), (0, -25), (12, -20)]), at([(12, -20), (11, 0), (13, 30)]), at([(13, 30), (0, 34), (-12, 30)])], "e3d6b8", "a5949c", 6, 1.6, (1.1, 4))
    s.form([at([(5, -20), (13, -21), (14, 4), (9, 10)]), at([(9, 10), (6, 2), (5, -20)])], "f0e6cc", "a5949c", 2, 0, (0.8, 2.4))
    s.line(at([(0, -23), (1, -31)]), 3, 2)
    s.form([at([(0, -56), (-9, -40), (-6, -30), (1, -27)]), at([(1, -27), (9, -32), (8, -42), (0, -56)])], "e8b04a", "b9692e", 3, 0, (0.9, 2.8))
    return s


def drift_wreath():
    s = small(86)
    for k in range(13):
        a = k * 360 / 13
        x, y = 54 + math.cos(math.radians(a)) * 32, 56 + math.sin(math.radians(a)) * 32
        leaf(s, place(x, y, 0.34, a + 70 + (k % 2) * 40), 76, 24, "73845a" if k % 3 else "8f8a52", "42523f")
    for a in (200, 230, 175):
        x, y = 54 + math.cos(math.radians(a)) * 32, 56 + math.sin(math.radians(a)) * 32
        s.form(oval(x, y, 7, 7), ROSE, ROSE2, 3, 1, (0.9, 3))
    s.form([[(76, 80), (92, 86), (100, 104)], [(100, 104), (90, 98), (84, 106)], [(84, 106), (78, 92), (76, 80)]], "8a6a9c", "57406a", 4, 1.2, (0.9, 3))
    return s


def gerald():
    """He was going this way anyway. 180 x 220"""
    s = Sheet(180, 220, LIGHT, DAY, 87)
    violet, violet2 = "a0527f", "643456"
    arm = lambda pts, w: s.rod(pts, w, violet, violet2, 3, 1.4, (1, 3.4), 0.9)
    for a, b in (((60, 164), (112, 214)), ((116, 164), (64, 214))):  # a folding stool
        s.rod([a, b], (7, 7), "9a6b42", "5c3b2a", 2.4, 1.2, (1, 3.2))
    s.form([[(46, 158), (88, 164), (132, 158)], [(132, 158), (130, 170), (88, 175), (48, 170)], [(48, 170), (46, 158)]], "a8433a", "642630", 5, 1.6, (1.1, 3.8))
    arm([(76, 154), (58, 178), (66, 196), (52, 206)], (12, 9, 7, 4))
    arm([(100, 154), (128, 164), (140, 182), (156, 178)], (12, 10, 8, 4))
    left, right = [(86, 60), (46, 66), (22, 96), (30, 134), (60, 156), (88, 166)], [(88, 166), (120, 154), (146, 132), (152, 96), (126, 66), (86, 60)]
    m = s.form([left, right], "dccfae", "97838e", 13, 2.6, (1.4, 4.8))
    cap = ImageChops.multiply(s.mask(spline([(10, 40), (20, 98), (40, 106), (62, 98), (84, 108), (108, 100), (130, 108), (160, 98), (160, 40), (10, 40)])), m)
    s.lay(cap, violet)
    s.lay(ImageChops.multiply(ImageChops.subtract(m, s.moved(m, LIGHT[0] * 13, LIGHT[1] * 13)), cap), violet2)
    s.lay(ImageChops.multiply(ImageChops.subtract(m, s.moved(m, 1, 2.4)), cap), DAY, 0.7)
    s.contour(spline(left), (1.4, 4.8), -1.0)
    s.contour(spline(right), (1.4, 4.8), -1.0)
    for x, r in ((64, 14), (102, 12.5)):  # perfectly calm
        ball = s.form(oval(x, 96, r, r * 0.92), "f6efd9", None, 0, 0, (0.8, 2.4))
        s.lay(ImageChops.multiply(s.mask(spline(oval(x + 5, 101, 3, 3.6)[0])), ball), INK)
        s.lay(ImageChops.multiply(s.mask([(x - 20, 70), (x + 20, 70), (x + 20, 96), (x - 20, 97)]), s.mask(spline(oval(x, 96, r * 1.05, r)[0]))), violet2)
        s.line([(x - r - 2, 98), (x, 96), (x + r + 2, 97)], 1.2, 4.2, 1.2)
    s.line([(70, 128), (84, 132), (98, 127)], 0.8, 3, 0.8)
    # the bowler, held by nothing but good manners
    s.form([[(56, 48), (58, 22), (84, 8), (112, 20), (118, 46)], [(118, 46), (88, 54), (56, 48)]], "4a3a48", "2c212e", 10, 2.4, (1.3, 4.6))
    s.form([[(56, 38), (88, 45), (118, 36)], [(118, 36), (119, 48)], [(119, 48), (88, 56), (56, 50)], [(56, 50), (56, 38)]], "6b5a4c", "3f332f", 5, 0, (0.9, 2.6))
    s.form([[(34, 48), (44, 44), (62, 50), (88, 54), (116, 48), (134, 38), (144, 42)], [(144, 42), (130, 56), (90, 66), (50, 62), (34, 48)]], "4a3a48", "2c212e", 5, 2, (1.2, 4.2))
    # tea; it stays in the cup, because he asked it to
    arm([(40, 122), (12, 132), (14, 152), (40, 146)], (11, 9, 8, 6))
    s.form([[(28, 140), (50, 144), (72, 140)], [(72, 140), (62, 150), (38, 150), (28, 140)]], BONE, BONE2, 3, 1.2, (1, 3))
    arm([(138, 122), (170, 128), (166, 104), (146, 112)], (11, 9, 8, 6))
    s.form([[(116, 98), (120, 114), (130, 118)], [(130, 118), (142, 114), (146, 97)], [(146, 97), (116, 98)]], BONE, BONE2, 5, 1.4, (1, 3.4))
    s.form(oval(131, 98, 15, 4), "8a5a3c", None, 0, 0, (0.9, 2.6))
    s.line([(146, 102), (154, 104), (150, 111), (143, 111)], 3.4, 3.4, 3)
    arm([(148, 112), (160, 104), (168, 92)], (5, 4, 3))
    for x in (126, 136):
        s.line([(x, 88), (x + 3, 80), (x - 2, 74), (x + 2, 66)], 0.4, 2, 1.6, 0.3, ink="b9aeb8")
    return s


PICTURES = {f.__name__: f for f in (shaft_back, shaft_glow, deep_widow, deep_morell, deep_count, arm_widow, arm_morell, arm_count, key_duke, key_widow, key_morell, drift_skull, drift_boot, drift_watch, drift_letter, drift_candle, drift_wreath, gerald)}
for who in (arm_widow, arm_morell, arm_count):
    PICTURES[who.__name__.replace("arm", "grip")] = lambda who=who: who(True)

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "pictures"
    for name in sys.argv[1:] or PICTURES:
        PICTURES[name]().save(out / f"{name}.png")
