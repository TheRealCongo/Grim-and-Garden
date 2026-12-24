"""Three mock-ups of the Widow as half woman, half spider: python ui/source/widow_mock.py a|b|c <out.png> [detail]"""
import math
import sys
import nib
if len(sys.argv) > 3:
    nib.K = int(sys.argv[3])
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from nib import INK, Sheet, along, place, spline
from undertaker import oval

W, H = 580, 640
SKIN, SKIN2 = "ddd0e0", "a08bb4"
SHELL, SHELL2 = "4b3650", "271a2d"
LOOKS = {
    "a": {"gown": "5a2f4a", "gown2": "301728", "lace": "8d5a78", "hair": "2f2436", "hair2": "18111d", "shine": "6d5a80", "lip": "b3263e", "lip2": "6d1428", "shade": "7c4a86", "rose": "b23a4c", "rose2": "621f33", "sky": "3b3159", "sky2": "5c4a78", "moon": "e6dcb4"},
    "b": {"gown": "34414f", "gown2": "1a212c", "lace": "7d93a3", "hair": "30283f", "hair2": "191322", "shine": "cfc6da", "lip": "8e2f5e", "lip2": "541a3a", "shade": "4f7285", "rose": "d8cfd2", "rose2": "8d7f94", "sky": "2c4150", "sky2": "49677a", "moon": "dfe6dc"},
    "c": {"gown": "3a2a46", "gown2": "1e1427", "lace": "a4895a", "hair": "8c3a34", "hair2": "4d1c22", "shine": "d07a52", "lip": "9c2436", "lip2": "5c1322", "shade": "8a5a3c", "rose": "c98a3c", "rose2": "7a4a20", "sky": "4a3040", "sky2": "7a4c50", "moon": "f0cf8c"},
}


def leg(s, a, b, c, w, near):
    up = spline([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 9), b])
    down = spline([b, ((b[0] + c[0]) / 2 + (b[0] - a[0]) * 0.10, (b[1] + c[1]) / 2 - 6), c])
    color = SHELL if near else "382840"
    for line, w0, w1 in ((up, w, w * 0.75), (down, w * 0.8, 1.2)):
        s.ribbon(line, along((w0 + 4.5, w1 + 3.4), len(line)))
        s.ribbon(line, along((w0, w1), len(line)), color)
        if near:
            s.ribbon([(x - w0 * 0.2, y - w0 * 0.22) for x, y in line], along((1.4, 1.4, 0.3), len(line)), "8f7c9c")
    for t in ((0.35, 0.7) if near else ()):
        x, y = down[int(len(down) * t)]
        side = 1 if b[0] > a[0] else -1
        s.form([[(x, y - 4), (x + side * 9, y - 5)], [(x + side * 9, y - 5), (x, y + 3)]], "cdbfae", None, 0, 0, (0.6, 1.6))


def rose(s, look, x, y, r, t=0):
    at = place(x, y, r / 12, t)
    s.form([at([(-12, 0), (-10, -9), (0, -13), (10, -9), (13, 1), (8, 10), (-2, 13), (-10, 8), (-12, 0)])], look["rose"], look["rose2"], r * 0.45, 1, (0.9, 2.6))
    s.line(at([(2, 1), (-3, 2), (-3, -4), (4, -5), (7, 1), (2, 7), (-7, 5), (-9, -2)]), 0.6, 1.7, 1.7, 0.5)


def spider(s, look):
    """Everything below the hips. She wears it like the skirt of a ball gown."""
    for a, b, c in (((300, 440), (386, 446), (408, 578)), ((300, 446), (352, 474), (362, 590)), ((240, 440), (158, 446), (138, 580)), ((240, 446), (190, 474), (182, 592))):
        leg(s, a, b, c, 5.5, False)
    back = s.form([[(292, 452), (300, 404), (338, 352), (400, 318), (462, 324), (506, 362)], [(506, 362), (512, 420), (478, 474), (410, 500), (338, 494), (292, 452)]], SHELL, SHELL2, 24, 2.6, (1.4, 5))
    hub = (424, 372)
    spokes = [(math.cos(math.radians(a)) * 190, math.sin(math.radians(a)) * 150) for a in range(0, 360, 30)]
    for x, y in spokes:
        s.line([hub, (hub[0] + x, hub[1] + y)], 0.8, 0.5, ink="8d7a9e", clip=back)
    for q in (0.17, 0.33, 0.5, 0.68, 0.88):
        ring = [(hub[0] + x * q, hub[1] + y * q) for x, y in spokes]
        for m, n in zip(ring, ring[1:] + ring[:1]):
            s.line([m, ((m[0] + n[0]) / 2 * 0.94 + hub[0] * 0.06, (m[1] + n[1]) / 2 * 0.94 + hub[1] * 0.06), n], 0.7, 0.5, 0.7, ink="8d7a9e", clip=back)
    red = ("a8304a", "5e1a2c")
    s.form([[(436, 404), (458, 398), (482, 402)], [(482, 402), (466, 424), (486, 450)], [(486, 450), (460, 458), (438, 452)], [(438, 452), (452, 428), (436, 404)]], *red, 5, 1.2, (0.8, 2.6), clip=back)
    for x, y, t in ((338, 352, 200), (478, 336, 300), (508, 372, 340), (494, 456, 40), (440, 492, 80)):  # thorns, small ones
        m = place(x, y, 1, t)
        s.form([m([(-2, -5), (8, -3), (17, 1)]), m([(17, 1), (7, 4), (-2, 5)])], "6d5668", SHELL2, 2, 0.8, (0.7, 2))
    for x, y, r in ((366, 334, 13), (394, 320, 16), (424, 316, 12), (444, 322, 8)):
        rose(s, look, x, y, r, x * 2)
    # her hips go over into shell without asking
    hip = s.form([[(212, 398), (204, 426), (218, 456), (248, 474), (270, 478)], [(270, 478), (296, 474), (322, 456), (336, 426), (326, 398)], [(326, 398), (270, 380), (212, 398)]], SHELL, SHELL2, 13, 2.2, (1.2, 4.4))
    for q in ([(222, 440), (270, 458), (318, 440)], [(234, 458), (270, 470), (306, 458)]):
        s.line(q, 0.5, 2, 0.5, clip=hip)
        s.line([(x, y - 2.6) for x, y in q], 0.3, 1.1, 0.3, ink="8f7c9c", clip=hip)
    for a, b, c in (((320, 440), (414, 474), (446, 592)), ((222, 440), (128, 474), (96, 592)), ((302, 462), (338, 498), (330, 606)), ((240, 462), (206, 498), (214, 606))):
        leg(s, a, b, c, 7, True)


def body(s, look, cut):
    """The gown, from the collar to where the spider begins. Its middle is x 268."""
    # a short peplum, torn into petals, over the seam between the two of her
    hem = [(204, 404), (216, 426), (230, 412), (248, 440), (268, 418), (290, 442), (306, 412), (322, 428), (334, 402)]
    sk = s.form([[(244, 330), (234, 356), (214, 382), (204, 404)]] + [[a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 3), b] for a, b in zip(hem, hem[1:])] + [[(334, 402), (324, 380), (304, 356), (292, 330)], [(292, 330), (268, 336), (244, 330)]],
        look["gown"], look["gown2"], 11, 2.2, (1.2, 4.6), more=[[(278, 340), (298, 380), (296, 450), (345, 430), (326, 370), (296, 330)]])
    for pts in ([(256, 338), (240, 372), (226, 412)], [(266, 340), (260, 380), (250, 430)], [(276, 340), (284, 380), (288, 432)], [(286, 338), (306, 372), (318, 416)]):
        s.line(pts, 0.5, 2.2, 0.8, clip=sk)
    for i in range(len(hem) - 1):  # lace
        s.lay(s.mask(spline(oval((hem[i][0] + hem[i + 1][0]) / 2, (hem[i][1] + hem[i + 1][1]) / 2 - 7, 2.8, 3.4)[0])), look["lace"])
    # the bodice
    sides = [[(232, 212), (222, 236), (226, 262), (238, 288), (246, 310), (243, 336)], [(243, 336), (268, 346), (293, 336)], [(293, 336), (290, 310), (298, 288), (310, 262), (314, 236), (304, 212)], [(304, 212), (268, 204), (232, 212)]]
    b = s.form(sides, look["gown"], look["gown2"], 9, 2, (1.2, 4.4), more=[[(286, 262), (278, 300), (280, 344), (300, 340), (312, 262)], [(232, 262), (250, 274), (268, 268), (286, 274), (306, 262), (296, 282), (268, 278), (242, 284)]])
    for pts in ([(250, 276), (256, 304), (256, 340)], [(286, 276), (280, 304), (280, 340)]):  # boning
        s.line(pts, 0.5, 1.8, 0.8, clip=b)
    for y in range(282, 338, 11):
        s.form(oval(268, y, 2.6, 2.6), look["lace"], None, 0, 0, (0.6, 1.4))
    yoke = s.form([[(234, 206), (226, 230), (230, 246)], [(230, 246), (250, 238), (268, 248)], [(268, 248), (286, 238), (306, 246)], [(306, 246), (310, 230), (302, 206)], [(302, 206), (268, 196), (234, 206)]], look["lace"] if cut != "b" else SKIN, look["gown"] if cut != "b" else SKIN2, 5, 1, (0.8, 2.4))
    if cut != "b":  # lace up to the chin
        for k in range(-3, 9):
            s.line([(226 + k * 12, 204), (246 + k * 12, 250)], 0.5, 0.7, 0.5, ink=look["gown2"], clip=yoke)
            s.line([(246 + k * 12, 204), (226 + k * 12, 250)], 0.5, 0.7, 0.5, ink=look["gown2"], clip=yoke)
    else:  # collarbones, a string of black pearls
        s.line([(240, 214), (254, 218), (263, 215)], 0.4, 1.6, 0.4, ink=SKIN2)
        s.line([(296, 214), (282, 218), (273, 215)], 0.4, 1.6, 0.4, ink=SKIN2)
    s.line([(230, 246), (250, 238), (268, 248), (286, 238), (306, 246)], 1.4, 2.8, 1.4)


def neck(s, look, cut):
    n = s.form([[(258, 168), (257, 190), (244, 208)], [(244, 208), (268, 214), (292, 208)], [(292, 208), (279, 190), (278, 168)], [(278, 168), (258, 168)]], SKIN, SKIN2, 5, 0, (0.9, 2.8), more=[[(254, 166), (284, 166), (280, 186), (262, 180)]], skip=(1, 3))
    if cut == "b":
        for i in range(9):
            t = i / 8
            s.form(oval(252 + 32 * t, 196 + 9 * math.sin(t * math.pi), 3.4, 3.4), "3a3346", "17121d", 1.5, 0.9, (0.6, 1.4))
    else:
        s.form([[(255, 184), (253, 200), (244, 210)], [(244, 210), (268, 218), (292, 210)], [(292, 210), (283, 200), (281, 184)], [(281, 184), (268, 190), (255, 184)]], look["gown"], look["gown2"], 4, 1.4, (0.9, 2.8))
        s.form(oval(268, 200, 5, 6.5), look["rose"], look["rose2"], 2, 1.4, (0.8, 2))


def arm(s, look, pts, widths, glove=0.42):
    line = spline(pts)
    k = int(len(line) * glove)
    step = max(k // 5, 1)
    w = along(widths, len(line))
    s.rod(line[:k + 6:step] + [line[k + 6]], [w[i] for i in range(0, k + 6, step)] + [w[k + 6]], SKIN if look is LOOKS["b"] else look["gown"], SKIN2 if look is LOOKS["b"] else look["gown2"], 4, 1.4, (1, 3.4))
    rest = line[k:]
    step = max(len(rest) // 7, 1)
    s.rod(rest[::step] + [rest[-1]], [w[k + i] + 1.5 for i in range(0, len(rest), step)] + [w[-1]], look["gown2"], INK, 3.4, 1.4, (1, 3.2))


def hand(s, look, x, y, turn, flip=False, curl=1.0, size=1.0):
    """A gloved hand, seen from the back, fingers long and in no hurry."""
    at = place(x, y, size, turn, flip)
    c, d = look["gown2"], INK
    for pts in ([(-5, 8), (-9, 18), (-7 + 6 * curl, 29)], [(-1, 10), (-3, 22), (0 + 6 * curl, 34)], [(4, 9), (4, 21), (6 + 6 * curl, 31)], [(8, 7), (11, 16), (13 + 5 * curl, 24)]):
        s.rod(at(pts), (6.4 * size, 5.4 * size, 3 * size), c, d, 1.6, 0.9, (0.8, 2.2), 0.9)
    s.form([at([(-7, -4), (-9, 6), (-6, 13)]), at([(-6, 13), (2, 15), (10, 11)]), at([(10, 11), (10, 2), (7, -4)]), at([(7, -4), (-7, -4)])], c, d, 2.4, 1, (0.9, 2.4), skip=(1, 3))
    s.rod(at([(-6, 0), (-13, 7), (-14, 17)]), (6 * size, 5 * size, 2.8 * size), c, d, 1.6, 0.9, (0.8, 2.2), 0.9)


def face(s, look, at, wink=0.0, smirk=2.6):
    """Around the middle between the eyes, about 104 high."""
    f = s.form([at([(-33, -30), (-37, -8), (-35, 12), (-24, 32), (-7, 46)]), at([(-7, 46), (0, 48.6), (7, 46)]), at([(7, 46), (24, 32), (35, 12), (37, -8), (33, -30)]), at([(33, -30), (0, -52), (-33, -30)])],
        SKIN, SKIN2, 5, 1.4, (1, 3.4), more=[at([(38, 6), (31, 18), (20, 32), (8, 50), (30, 42)])], skip=(3,))
    for k in (-1, 1):
        a = lambda pts: at([(k * u, v) for u, v in pts])
        s.lay(ImageChops.multiply(s.mask(spline(a([(6, 1), (14, -10), (29, -14), (39, -12), (31, -2), (18, 6), (5, 3)]))), f), look["shade"], 0.85)
        s.lay(ImageChops.multiply(s.mask(spline(a([(20, 14), (28, 11), (32, 15), (26, 20), (20, 14)]))), f), "c88aa0", 0.45)
        e = s.form([a([(5, 5), (14, -5), (25, -6), (31, -5)]), a([(31, -5), (26, 6), (16, 9), (5, 5)])], "f6efdc", "c9b8d0", 2.4, 0, (0.5, 1.2))
        s.lay(ImageChops.multiply(s.mask(spline(at(oval(k * 18, 1.5, 7, 8.4)[0]))), e), "8c4a12")
        s.lay(ImageChops.multiply(s.mask(spline(at(oval(k * 18, 2.6, 5.6, 6.4)[0]))), e), "f2a531")
        s.lay(ImageChops.multiply(s.mask(spline(at(oval(k * 18, 1.6, 2.2, 5.4)[0]))), e), INK)
        s.lay(ImageChops.multiply(s.mask(spline(at(oval(k * 18 - 2.6, -1.4, 1.7, 2)[0]))), e), "ffffff")
        low = 2.0 + wink * (k > 0)
        lid = [(4, 5), (13, -6), (25, -8), (32, -6), (31, -5), (25, -3.4 + low), (14, -2.2 + low), (4, 5)]
        s.lay(ImageChops.multiply(s.mask(spline(a(lid[:4])) + spline(a(lid[4:]))), f), look["shade"])
        s.line(a([(4, 5.5), (14, -2.6 + low), (25, -3.6 + low), (32, -5), (40, -12)]), 0.9, 3.4, 3.8, 3.4, 0.5)
        s.line(a([(12, 9.4), (22, 9), (30, -2)]), 0.4, 1.3, 1.0)
        for u, v, du, dv in ((22, -4, 4, -8), (27, -4.5, 7, -8), (31, -5, 10, -5)):
            s.line(a([(u, v), (u + du * 0.4, v + dv * 0.7), (u + du, v + dv)]), 1.8, 1.2, 0.3)
        s.line(a([(7, -14.5 - (k > 0) * 2), (17, -22 - (k > 0) * 4), (28, -24 - (k > 0) * 4), (38, -16 - (k > 0) * 2)]), 1.6, 2.6, 1.8, 0.4)
    s.line(at([(3, 10), (4.4, 17), (2.6, 20)]), 0.3, 1.1, 0.5, ink=SKIN2)
    s.line(at([(-3, 21), (0, 22.4), (3.6, 20.6)]), 0.4, 1.4, 0.4)
    r = smirk
    s.form([at([(-9, 32), (-3, 34), (3, 33.8), (10, 32 - r)]), at([(10, 32 - r), (5, 38), (0, 39.2), (-5, 37.8), (-9, 32)])], look["lip"], look["lip2"], 1.6, 0, (0.3, 1.1))
    s.form([at([(-9, 32), (-3.4, 28.8), (0, 30), (3.4, 28.4), (10, 32 - r)]), at([(10, 32 - r), (3, 33.4), (-3, 33.8), (-9, 32)])], look["lip"], look["lip2"], 1.2, 0, (0.3, 1.0))
    s.line(at([(-10, 31.6), (-3, 33.8), (3, 33.4), (10, 32 - r), (13.5, 29 - r)]), 0.5, 1.4, 1.4, 1.1, 0.3)
    s.lay(s.mask(spline(at(oval(1.4, 36, 2.6, 0.8)[0]))), "f0c0c8", 0.8)
    s.lay(s.mask(spline(at(oval(14.5, 23.5, 1.2, 1.2)[0]))), INK)  # a beauty spot
    s.line(at([(-24, 9), (-26, 18), (-24, 25)]), 1.1, 1.7, 0.4, ink="5b4470")  # she weeps, but only on one side
    s.form([at([(-24, 24), (-26.4, 29.4), (-24, 32)]), at([(-24, 32), (-21.6, 29.4), (-24, 24)])], "c9d8ea", "7d90b4", 1.5, 0.6, (0.5, 1.2))
    return f


def crown(s, look, at, wide=30, tall=1.0):
    for x, h, t in ((-0.8, 20, -20), (-0.42, 28, -9), (0, 36, 0), (0.42, 28, 9), (0.8, 20, 20)):
        m = lambda pts, x=x, t=t: at([(x * wide + u * math.cos(math.radians(t)) - v * math.sin(math.radians(t)), abs(x) * 9 + u * math.sin(math.radians(t)) + v * math.cos(math.radians(t))) for u, v in pts])
        h *= tall
        s.form([m([(-4, 4), (-2.4, -h * 0.5), (0, -h)]), m([(0, -h), (3, -h * 0.5), (4, 4)])], SHELL, SHELL2, 2.4, 1.2, (0.7, 2.2))
    for x, r in ((-0.98, 8), (0.98, 8), (-0.52, 9.5), (0.52, 9.5), (0, 11.5)):
        (px, py), = at([(x * wide, 3 + abs(x) * 10)])
        rose(s, look, px, py, r, x * 90)


def draw(which):
    look = LOOKS[which]
    s = Sheet(W, H, (-0.5, -0.86), "ece0c4", 7)
    H1, H2 = look["hair"], look["hair2"]
    if which == "a":  # long waves over one eye, half veil, a rose for whoever is next
        at = place(266, 126, 1.0, -5)
        s.form([[(236, 90), (206, 130), (212, 180), (190, 226), (206, 268), (198, 300)], [(198, 300), (226, 290), (236, 260), (262, 200)], [(262, 200), (300, 244), (320, 262), (316, 296)], [(316, 296), (340, 262), (330, 214), (330, 160), (322, 110), (300, 82)], [(300, 82), (268, 66), (236, 90)]], H1, H2, 10, 2, (1.2, 4.4))
        for pts in ([(226, 130), (222, 190), (206, 236), (214, 280)], [(238, 150), (232, 200), (222, 250)], [(312, 130), (314, 190), (328, 236), (320, 274)]):
            s.line(pts, 0.5, 2.2, 0.6, ink=look["shine"])
    if which == "b":  # a tower of hair with a white streak, a long veil down her back
        at = place(270, 132, 1.0, 5)
        v = s.form([[(232, 74), (196, 150), (190, 230), (166, 320), (176, 372)], [(176, 372), (200, 360), (214, 386)], [(214, 386), (268, 300), (330, 380)], [(330, 380), (352, 356), (378, 372)], [(378, 372), (366, 280), (346, 190), (312, 74)], [(312, 74), (270, 40), (232, 74)]], "93a7b6", "566b7d", 16, 2.4, (1, 3.6))
        for pts in ([(222, 130), (208, 230), (188, 350)], [(238, 150), (224, 260), (208, 366)], [(326, 140), (346, 250), (364, 356)], [(310, 170), (328, 270), (342, 360)]):
            s.line(pts, 0.4, 1.8, 0.6, ink="566b7d", clip=v)
    if which == "c":  # red, up in a roll under a hat as wide as her reputation
        at = place(264, 134, 1.0, -7)
        s.form([[(230, 110), (206, 146), (206, 186), (228, 208), (246, 200), (240, 186)], [(240, 186), (268, 176), (296, 180)], [(296, 180), (296, 198), (314, 200), (328, 176), (322, 138), (300, 104)], [(300, 104), (264, 90), (230, 110)]], H1, H2, 8, 2, (1.2, 4))
    spider(s, look)
    # the arm behind
    if which == "a":
        arm(s, look, [(304, 220), (336, 262), (332, 304), (300, 336)], (18, 15, 13, 9))
        hand(s, look, 303, 334, 62, False, 0.6, 0.85)
    if which == "b":
        arm(s, look, [(304, 218), (344, 256), (340, 304), (300, 334)], (17, 15, 13, 9))
        hand(s, look, 303, 332, 62, False, 0.6, 0.85)
        arm(s, look, [(232, 218), (192, 256), (196, 304), (236, 334)], (17, 15, 13, 9))
        hand(s, look, 233, 332, 62, True, 0.6, 0.85)
    if which == "c":
        arm(s, look, [(232, 220), (200, 262), (204, 304), (236, 334)], (18, 15, 13, 9))
        hand(s, look, 233, 332, 62, True, 0.6, 0.85)
    neck(s, look, which)
    body(s, look, which)
    neck(s, look, which)
    if which != "b":  # sleeves that begin with a flourish
        for x, k in ((234, -1), (302, 1)):
            m = place(x, 222, 1, 0, k > 0)
            s.form([m([(6, -16), (-10, -24), (-26, -12), (-26, 10), (-14, 22)]), m([(-14, 22), (-4, 14), (4, 18)]), m([(4, 18), (10, 0), (6, -16)])], look["gown"], look["gown2"], 7, 2, (1.1, 4))
            for q in ([(2, -12), (-10, -6), (-16, 14)], [(4, -6), (-4, 2), (-6, 14)]):
                s.line(m(q), 0.4, 1.8, 0.5)
    face(s, look, at, wink=2.4 if which == "c" else 0.8)
    if which == "a":
        s.form([at([(10, -47), (-16, -50), (-40, -30), (-47, 6), (-40, 38), (-50, 72)]), at([(-50, 72), (-24, 54), (-12, 28), (-6, 2), (2, -18), (16, -32)]), at([(14, -32), (16, -42), (10, -47)])], H1, H2, 5, 1.8, (1, 3.4))
        s.form([at([(2, -47), (26, -47), (44, -26), (48, 4), (43, 30), (56, 58)]), at([(56, 58), (36, 42), (35, 12), (31, -12), (12, -33)]), at([(12, -33), (2, -40), (2, -47)])], H1, H2, 7, 2, (1.1, 4))
        for q in ([(12, -40), (34, -22), (39, 6), (38, 34)], [(16, -44), (39, -24), (44, 4), (43, 36)], [(2, -40), (-22, -20), (-30, 8), (-28, 40)], [(-8, -44), (-32, -22), (-39, 8), (-35, 40)]):
            s.line(at(q), 0.4, 2.0, 0.5, ink=look["shine"])
        crown(s, look, lambda p: at([(x, y - 45) for x, y in p]), 30)
        arm(s, look, [(232, 222), (188, 262), (166, 246), (156, 200)], (18, 16, 13, 9), 0.4)
        stem = [(168, 226), (158, 186), (166, 140)]
        s.ribbon(spline(stem), along((3, 4.6, 4), len(spline(stem))))
        s.ribbon(spline(stem), along((1.2, 2.4, 2), len(spline(stem))), "7c8a58")
        s.form([[(160, 172), (146, 158), (134, 162)], [(134, 162), (146, 172), (160, 172)]], "7c8a58", "45543f", 3, 0, (0.7, 2))
        hand(s, look, 156, 204, 172, True, 1.6, 0.9)
        rose(s, look, 168, 128, 17, 20)
    if which == "b":
        tower = s.form([at([(-36, -4), (-44, -34), (-38, -72), (-20, -104), (8, -112), (32, -96), (42, -62), (44, -30), (36, -4)]), at([(36, -4), (30, -24), (12, -34), (0, -26)]), at([(0, -26), (-12, -34), (-30, -24), (-36, -4)])], H1, H2, 11, 2.2, (1.2, 4.6))
        s.form([at([(-26, -28), (-34, -60), (-20, -98)]), at([(-20, -98), (-8, -102), (-4, -108)]), at([(-4, -108), (-18, -70), (-14, -34)]), at([(-14, -34), (-26, -28)])], look["shine"], "93879f", 4, 1.2, (0.8, 2.4))
        for q in ([(2, -28), (-6, -66), (6, -106)], [(14, -34), (12, -68), (18, -102)], [(26, -26), (30, -60), (28, -92)]):
            s.line(at(q), 0.5, 2.0, 0.5, ink="6a5c80", clip=tower)
        for k in (-1, 1):
            s.lock(at([(k * 35, -10), (k * 41, 12), (k * 35, 30), (k * 40, 46)]), 9, H1, H2)
        crown(s, look, lambda p: at([(x, y - 45) for x, y in p]), 33, 1.1)
    if which == "c":
        s.form([at([(-4, -44), (-26, -38), (-38, -14), (-36, 14)]), at([(-36, 14), (-26, -6), (-6, -24), (14, -28)]), at([(14, -28), (6, -42), (-4, -44)])], H1, H2, 5, 1.8, (1, 3.4))
        s.form([at([(10, -44), (32, -34), (41, -8), (37, 22)]), at([(37, 22), (30, -6), (20, -20), (6, -28)]), at([(6, -28), (4, -40), (10, -44)])], H1, H2, 5, 1.8, (1, 3.4))
        for q in ([(-6, -38), (-24, -28), (-34, -6)], [(14, -38), (30, -24), (36, 0)]):
            s.line(at(q), 0.4, 2.2, 0.5, ink=look["shine"])
        brim = s.form([at([(-96, -22), (-70, -46), (0, -56), (72, -52), (100, -34)]), at([(100, -34), (60, -30), (0, -34), (-58, -22), (-96, -22)])], look["gown"], look["gown2"], 6, 2, (1.2, 4.4))
        s.form([at([(-34, -46), (-32, -78), (-10, -92), (18, -90), (36, -74), (36, -48)]), at([(36, -48), (0, -42), (-34, -46)])], look["gown"], look["gown2"], 9, 2, (1.2, 4.4))
        s.form([at([(-35, -50), (0, -46), (37, -52)]), at([(37, -52), (37, -62)]), at([(37, -62), (0, -56), (-34, -60)]), at([(-34, -60), (-35, -50)])], look["rose"], look["rose2"], 3, 1, (0.8, 2.4))
        for (x, y), r in ((at([(30, -58)])[0], 13), (at([(48, -50)])[0], 9), (at([(16, -52)])[0], 8)):
            rose(s, look, x, y, r, 30)
        net = s.mask(spline(at([(-92, -22), (-58, -20), (0, -32), (60, -29), (96, -33)])) + spline(at([(96, -33), (52, 4), (4, 14), (-50, 10), (-92, -22)])))
        for k in range(-8, 9):
            for q in ([(k * 17 - 40, -50), (k * 17 + 40, 30)], [(k * 17 + 40, -50), (k * 17 - 40, 30)]):
                s.line(at(q), 0.42, 0.42, ink=look["gown2"], clip=net)
        s.line(at([(-92, -22), (-50, 10), (4, 14), (52, 4), (96, -33)]), 0.6, 1.6, 0.6, ink=look["gown2"])
        arm(s, look, [(304, 222), (350, 258), (384, 236), (394, 196)], (18, 16, 13, 9), 0.4)  # a fan of web and bone
        fan = place(402, 172, 1.0, 16)
        tips = [(math.sin(math.radians(a)) * 74, -math.cos(math.radians(a)) * 74) for a in range(-62, 63, 21)]
        fm = s.form([fan([(0, 6), tips[0]])] + [fan([p, ((p[0] + q[0]) / 2 * 0.95, (p[1] + q[1]) / 2 * 0.95), q]) for p, q in zip(tips, tips[1:])] + [fan([tips[-1], (0, 6)])], look["gown"], look["gown2"], 8, 1.6, (1, 3.6))
        for p in tips:
            s.line(fan([(0, 6), p]), 2.6, 1.6, 1, ink=look["lace"])
        for r in (0.45, 0.7):
            s.line(fan([(p[0] * r, p[1] * r) for p in tips]), 0.9, 0.9, ink=look["lace"], clip=fm)
        hand(s, look, 395, 200, 186, False, 1.4, 0.9)
    return s


def picture(which, path):
    look, s = LOOKS[which], draw(which)
    k = 2
    fig = s.save(path + ".tmp.png", k)
    bg = Image.new("RGB", (W * k, H * k), nib.rgb(look["sky"]))
    d = ImageDraw.Draw(bg)
    for r, t in ((290, 0.35), (250, 0.65), (212, 1.0)):
        c = tuple(int(a + (b - a) * t) for a, b in zip(nib.rgb(look["sky"]), nib.rgb(look["sky2"])))
        d.ellipse([(300 - r) * k, (270 - r) * k, (300 + r) * k, (270 + r) * k], fill=c)
    mx = 140 if which == "b" else 446
    d.ellipse([(mx - 62) * k, (150 - 62) * k, (mx + 62) * k, (150 + 62) * k], fill=nib.rgb(look["moon"]))
    d.polygon([(0, 562 * k)] + [(x * k, (556 + 9 * math.sin(x / 70 + 1)) * k) for x in range(0, W + 10, 10)] + [(W * k, H * k), (0, H * k)], fill=nib.rgb("2a1f30"))
    sh = Image.new("L", bg.size, 0)
    ImageDraw.Draw(sh).ellipse([90 * k, 562 * k, 470 * k, 622 * k], fill=150)
    bg.paste(nib.rgb("140e18"), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
    if which == "b":
        fig = fig.transpose(Image.FLIP_LEFT_RIGHT)
    bg.paste(fig, (0, 0), fig)
    bg.save(path)
    import os
    os.remove(path + ".tmp.png")


if __name__ == "__main__":
    picture(sys.argv[1], sys.argv[2])
