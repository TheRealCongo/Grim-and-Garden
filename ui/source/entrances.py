"""The four ways down, as seen from the potting bench: python ui/source/entrances.py [names]. 270 x 250 each."""
import math
import sys
from pathlib import Path
from PIL import ImageChops
from nib import INK, K, Sheet, place, spline
from killers import compost_face
from night import leaf
from shaft import BONE, BONE2, GOLD, GOLD2, cane, rose
from undertaker import oval

LIGHT, RIM = (-0.35, -0.94), "e8d6ac"
HOLE = [[(50, 262), (44, 190), (50, 128), (78, 72), (134, 36)], [(134, 36), (190, 70), (218, 126), (224, 190), (220, 262)], [(220, 262), (50, 262)]]


def entrance(scene, back, seed, stones=("7d6e80", "4b3f54"), top=None):
    s = Sheet(270, 270, LIGHT, RIM, seed)  # the lowest 20 are cut off
    g = s.form(HOLE, back, None, 0, 0, (0, 0), skip=(0, 1, 2))
    scene(s, g)
    s.lay(ImageChops.subtract(g, ImageChops.offset(g, 45, 60)), INK, 0.5)  # the wall throws a shadow
    around = spline(HOLE[0]) + spline(HOLE[1])
    n = 13
    for i in range(n):  # laid by somebody in a hurry
        a, b = around[int(i * (len(around) - 1) / n)], around[int((i + 1) * (len(around) - 1) / n)]
        out = lambda q, r: (q[0] + (q[0] - 134) / max(math.hypot(q[0] - 134, (q[1] - 150)), 1) * r, q[1] + (q[1] - 150) / max(math.hypot(q[0] - 134, q[1] - 150), 1) * r * (0.9 if q[1] < 150 else 0.12))
        r1, r2 = (float(s.rng.uniform(21, 30)) for _ in "ab")
        big = 5 if i == n // 2 else 0
        s.form([[out(a, -5), out(a, r1 + big)], [out(a, r1 + big), out(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), max(r1, r2) + 3 + big), out(b, r2 + big)], [out(b, r2 + big), out(b, -5)], [out(b, -5), out(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), -3), out(a, -5)]], *stones, 7, 1.8, (1.2, 4))
        m = out(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 14)
        if i % 3 != 1:
            p = place(*m, 1, float(s.rng.uniform(0, 360)))
            s.line(p([(-6, -5), (0, 0), (float(s.rng.uniform(3, 9)), 2)]), 0.4, 1.6, 0.4)
    if top:
        top(s)
    return s


def light(s, g, x, y, rings):
    for r, c in rings:
        s.lay(ImageChops.multiply(s.mask(spline(oval(x, y, r * 1.1, r, 0, 14)[0])), g), c)


def land(s, g, pts, color, lit, ink=True):
    m = ImageChops.multiply(s.mask(spline(pts) + [(290, 270), (-20, 270)]), g)
    s.lay(m, color)
    s.lay(ImageChops.subtract(m, s.moved(m, 0, 3)), lit, 0.8)
    if ink:
        s.line(pts, 1.6, 2.8, 1.6, clip=g)
    return m


def shaft_duke():
    def scene(s, g):
        light(s, g, 160, 92, ((120, "d3a052"), (80, "dfb45f"), (46, "ecca78")))
        s.form(oval(160, 92, 24, 23), "f8e9b6", None, 0, 0, (0.8, 2.4))
        land(s, g, [(20, 172), (90, 152), (150, 170), (240, 146)], "8c8a4e", "d9cf86")
        for x in (60, 92, 126, 160, 196, 226):
            s.line([(120 + (x - 130) * 0.45, 166), (x, 200), (x + (x - 130) * 0.5, 260)], 1, 4, 5, ink="5d5f3c", clip=g)
        s.form([[(166, 214), (166, 176), (180, 162), (196, 174), (200, 212)], [(200, 212), (166, 214)]], "9b96a6", "6a6278", 7, 2, (1.1, 4))
        s.line([(174, 184), (184, 182), (191, 184)], 1.6, 1.6)
        s.line([(174, 193), (184, 191), (190, 193)], 1.6, 1.4)
        for t, k in ((-122, 0.9), (-60, 0.85), (-92, 1.1)):
            leaf(s, place(104, 164, k, t), 50, 16, "8f9a50", "56623e")
        m = s.form([[(104, 160), (76, 164), (68, 188), (84, 212), (106, 232)], [(106, 232), (126, 212), (140, 188), (132, 164), (104, 160)]], "dccfae", "97838e", 8, 2, (1.2, 4.4))
        cap = ImageChops.multiply(s.mask(spline([(60, 150), (66, 188), (84, 194), (104, 188), (124, 195), (146, 186), (146, 150), (60, 150)])), m)
        s.lay(cap, "a0527f")
        s.lay(ImageChops.subtract(cap, s.moved(m, LIGHT[0] * 8, LIGHT[1] * 8)), "643456")
        for x in (94, 116):
            b = s.form(oval(x, 190, 8.4, 8), "f6efd9", None, 0, 0, (0.7, 2))
            s.lay(ImageChops.multiply(s.mask(spline(oval(x + 3, 192, 2.2, 2.6)[0])), b), INK)
            s.line([(x - 10, 187), (x, 186), (x + 10, 189)], 1, 3.4, 1)
    return entrance(scene, "c1814a", 201)


def shaft_widow():
    def scene(s, g):
        light(s, g, 134, 112, ((110, "6d5078"), (76, "8a5f84"), (46, "a87590")))
        land(s, g, [(20, 200), (100, 190), (180, 196), (250, 188)], "54405f", "8f7594")
        s.form([[(92, 262), (94, 128)], [(94, 128), (116, 96), (134, 62)], [(134, 62), (154, 96), (176, 128)], [(176, 128), (178, 262)]], "5b4866", "3a2c47", 12, 2.2, (1.3, 4.6), clip=g)
        s.line([(134, 64), (134, 44)], 5, 4, clip=g)
        s.line([(126, 52), (142, 52)], 4.4, 4, clip=g)
        s.form(oval(135, 128, 19, 19), "f0c674", None, 0, 0, (1.2, 3.8))  # somebody is in
        for k in range(6):
            a = math.radians(k * 60 + 30)
            s.line([(135, 128), (135 + math.cos(a) * 18, 128 + math.sin(a) * 18)], 2.6, 2.6)
        s.form(oval(135, 128, 5.4, 5.4), "a83f4e", None, 0, 0, (0.8, 2.4))
        s.form([[(118, 262), (118, 196), (135, 172)], [(135, 172), (152, 196), (152, 262)]], "2a1e33", None, 0, 0, (1.1, 3.8), clip=g)
        for x in (129, 142):
            s.lay(s.mask(spline(oval(x, 208, 2.6, 3.4)[0])), "f6e7b8")
        cane(s, [(40, 214), (76, 176), (104, 186), (96, 214), (66, 252)], (9, 11, 11, 12), "6d7a55", "414b3c", 24)
        cane(s, [(234, 150), (204, 168), (182, 156), (192, 134), (212, 132)], (11, 10, 8, 5), "6d7a55", "414b3c", 22)
        rose(s, 88, 182, 15)
        rose(s, 208, 133, 12, 20)
    return entrance(scene, "503c62", 202, ("75698a", "443a5a"))


def shaft_morell():
    def scene(s, g):
        light(s, g, 150, 118, ((120, "8b9b74"), (78, "a3ae7c"), (44, "c2c48c")))
        for x, y, w, h in ((60, 194, 30, 56), (208, 192, 34, 64)):
            s.form([[(x - w, y + 10), (x - w * 0.3, y - h * 0.5), (x, y - h)], [(x, y - h), (x + w * 0.4, y - h * 0.5), (x + w, y + 10)], [(x + w, y + 10), (x - w, y + 10)]], "d2bd8a", "93795f", 12, 2.2, (1.2, 4.2), clip=g)
            s.form([[(x - 9, y + 10), (x, y - h * 0.6)], [(x, y - h * 0.6), (x + 10, y + 10)]], "33293a", None, 0, 0, (0.8, 2.4), clip=g)
        s.line([(136, 210), (134, 130), (136, 62)], 7, 6, 5, clip=g)
        s.line([(136, 210), (134, 130), (136, 62)], 3.4, 3, 2.4, ink="a5794c", clip=g)
        s.form([[(138, 66), (158, 58), (174, 72), (196, 66)], [(196, 66), (188, 84), (198, 100)], [(198, 100), (174, 108), (158, 94), (138, 102)], [(138, 102), (138, 66)]], "a8433a", "642630", 7, 1.8, (1.2, 4.2))
        s.form(oval(162, 82, 8, 6), "eadfc4", None, 0, 0, (0.7, 1.8))
        land(s, g, [(20, 206), (110, 198), (190, 206), (250, 200)], "7d6549", "c1a675")
        for x, y, k in ((84, 232, 1.0), (134, 238, 1.15), (186, 233, 1.0)):  # on parade
            p = place(x, y, k)
            s.form([p([(-7, 0), (-6, -20)]), p([(-6, -20), (7, -20)]), p([(7, -20), (8, 0)]), p([(8, 0), (-7, 0)])], BONE, BONE2, 4, 1, (0.9, 3))
            s.form([p([(-19, -16), (-14, -34), (0, -41), (15, -34), (19, -16)]), p([(19, -16), (0, -11), (-19, -16)])], "68845c", "3d5240", 6, 1.8, (1.1, 3.8))
            for e in (-3, 4):
                s.lay(s.mask(spline(p(oval(e, -8, 1.6, 2)[0]))), INK)
            s.line(p([(16, 2), (17, -44)]), 4, 2.6)
    return entrance(scene, "6d7f66", 203, ("7f7a72", "4a4650"))


def shaft_count():
    def scene(s, g):
        light(s, g, 134, 96, ((130, "a8704c"), (86, "c38b52"), (50, "dcab62")))
        s.line([(134, 30), (136, 74)], 3.6, 3.6, clip=g)
        s.form([[(92, 82), (134, 92), (178, 80)], [(178, 80), (170, 98), (134, 106), (100, 99), (92, 82)]], GOLD, GOLD2, 6, 1.8, (1.2, 4))  # the good chandelier
        for x, y in ((104, 85), (125, 90), (147, 89), (167, 84)):
            s.form([[(x - 3.4, y), (x - 3, y - 14)], [(x - 3, y - 14), (x + 3, y - 14)], [(x + 3, y - 14), (x + 3.4, y)]], BONE, BONE2, 2, 0, (0.7, 2.2))
            s.form([[(x, y - 15), (x - 5, y - 22), (x + 1, y - 34)], [(x + 1, y - 34), (x + 5, y - 22), (x, y - 15)]], "ffe08c", None, 0, 0, (0.6, 1.8))
        bank = (("8a7148", "50413c"), ("71803f", "444f38"), ("966b4c", "553b3b"), ("7b6275", "4a3a50"))
        k = 0
        for y, xs in ((178, (112, 146)), (198, (84, 122, 158, 184)), (222, (62, 98, 134, 172, 206)), (246, (54, 86, 118, 152, 186, 218))):
            for x in xs:
                p = place(x, y, 0.68, k * 71)
                s.form([p([(-36, 6), (-30, -18), (-8, -32)]), p([(-8, -32), (18, -26), (34, -10)]), p([(34, -10), (32, 14), (12, 30)]), p([(12, 30), (-14, 28), (-36, 6)])], *bank[k % 4], 7, 1.6, (1, 3.6), clip=g)
                k += 1
        compost_face(s, 133, 181, 0.52, False)
        at = place(131, 164, 0.62, -8)  # home is where the hat is
        s.form([at([(-46, -4), (-54, -48), (-48, -84)]), at([(-48, -84), (0, -92), (56, -82)]), at([(56, -82), (50, -46), (50, -4)]), at([(50, -4), (0, 6), (-46, -4)])], "5e5276", "362e48", 11, 2, (1.2, 4.2))
        s.form([at([(-47, -10), (0, -1), (50, -10)]), at([(50, -10), (50, -30)]), at([(50, -30), (0, -20), (-50, -30)]), at([(-50, -30), (-47, -10)])], "a8485c", "6a2a3e", 5, 0, (0.9, 2.8))
        s.form([at([(-86, 2), (-60, -8), (0, 0), (64, -10), (90, -2)]), at([(90, -2), (64, 12), (0, 19), (-60, 14), (-86, 2)])], "5e5276", "362e48", 4, 2, (1.1, 4))
    return entrance(scene, "7d5048", 204, ("86705f", "4f3f42"))


PICTURES = {f.__name__: f for f in (shaft_duke, shaft_widow, shaft_morell, shaft_count)}

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "pictures"
    for name in sys.argv[1:] or PICTURES:
        s = PICTURES[name]()
        s.img, s.seen, s.h = s.img.crop((0, 0, 270 * K, 250 * K)), s.seen.crop((0, 0, 270 * K, 250 * K)), 250
        s.save(out / f"{name}.png")
