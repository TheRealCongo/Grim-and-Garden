"""The paper doll of the wardrobe and everything it can wear: python ui/source/doll.py [names].

Every picture is drawn on the same sheet, 480 x 900, cut out and saved as ui/pictures/x_<name>.png; x_places.json says
where on the sheet it belongs. `_back` is the same thing from behind, `_dark` its silhouette for the shelves.
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
from nib import INK, Sheet, limb, place, rgb, spline
from undertaker import (BAND, BOOT, COAT, COAT2, HAIR, HAIR2, HAT, HAT2, LEAF, LINING, SHIRT, SHIRT2, SHINE, SKIN, SKIN2, STEEL, STEEL2, WOOD, WOOD2,
    boot, face, hand, locks, oval, topper, trousers)

W, H, SHIFT = 480, 900, (40, 190)
OUT = Path(__file__).resolve().parent.parent / "pictures"
HEAD = place(200, 150, 0.98, 2)  # between the eyes
BRIM = (200, 112)  # the middle of the hat's brim
GRIP = (334, 236)  # the top of what he holds
BONE, BONE2, BRASS, BRASS2 = "e6dbc0", "a99a8c", "c9a052", "7f5f38"
PINK, RUST, DEEP = "8b5a80", "a04526", "2a1a2e"
PICTURES = {}


def picture(f):
    PICTURES[f.__name__] = f
    return f


def sheet(seed):
    return Sheet(W, H, seed=seed, shift=SHIFT)


def dot(s, x, y, r, color, clip=None, turn=0, flat=1.0):
    m = s.mask(spline(oval(x, y, r, r * flat, turn)[0]))
    s.lay(ImageChops.multiply(m, clip) if clip else m, color)


def blob(s, x, y, rx, ry, color, dark=None, deep=3, turn=0, line=(0.8, 2.4), rim=0.8):
    return s.form(oval(x, y, rx, ry, turn), color, dark, deep, rim, line)


def poly(s, pts, color, dark=None, deep=4, rim=0.8, line=(0.9, 2.8), skip=(), clip=None):
    """Straight sides, sharp corners."""
    return s.form([[a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b] for a, b in zip(pts, pts[1:] + pts[:1])], color, dark, deep, rim, line, skip=skip, clip=clip)


# ---------------------------------------------------------------- the undertaker himself

def legs(s, back):
    boot(s, place(164, 690, 0.95, 0, True))
    boot(s, place(236, 690, 0.95, 0))
    for a, b, c in (((182, 318), (168, 480), (166, 660)), ((218, 318), (238, 474), (234, 660))):
        trousers(s, a, b, c, (17, 9.5, 8.5), 1.2)
    if back:
        s.line([(200, 320), (201, 345), (199, 362)], 0.6, 2.4, 0.4)


@picture
def doll_body():
    """Legs, and the shirt that shows where a coat does not cover it."""
    s = sheet(201)
    legs(s, False)
    s.form([[(178, 216), (174, 236), (182, 300)], [(182, 300), (182, 326)], [(182, 326), (218, 326)], [(218, 326), (218, 300)], [(218, 300), (226, 236), (222, 216)], [(222, 216), (200, 208), (178, 216)]], SHIRT, SHIRT2, 9, 0, (1, 3))
    return s


@picture
def doll_body_back():
    s = sheet(202)
    legs(s, True)
    return s


@picture
def doll_head():
    s = sheet(203)
    s.rod([(200, 220), (200, 206), (201, 192)], (15, 13, 14), SKIN, SKIN2, 6, 0.8)
    at = HEAD
    locks(s, at, [([(30, -14), (54, 6), (52, 36), (66, 62), (58, 88)], 27), ([(24, 6), (42, 38), (32, 66), (42, 98)], 22), ([(-34, -20), (-66, -2), (-74, 30), (-100, 52)], 32), ([(-34, -10), (-60, 22), (-62, 54), (-88, 78)], 30),
                  ([(-30, 0), (-50, 40), (-46, 72), (-66, 100)], 28), ([(-20, 10), (-36, 44), (-28, 76), (-42, 106)], 22)])
    s.form([at([(-22, 58), (-10, 72), (0, 66)]), at([(0, 66), (12, 72), (22, 58)]), at([(22, 58), (0, 62), (-22, 58)])], SHIRT, SHIRT2, 4, 0, (0.8, 2.4))
    s.form([at([(-30, -30), (-32, -44), (0, -52), (32, -46), (32, -30)]), at([(32, -30), (0, -24), (-30, -30)])], HAIR, HAIR2, 8, 0, (1, 3))
    face(s, at)
    locks(s, at, [([(-28, -44), (-60, -36), (-78, -8), (-108, 6)], 22), ([(-32, -36), (-56, -12), (-66, 16), (-92, 32)], 20), ([(-34, -34), (-47, -10), (-52, 18), (-66, 40), (-60, 64)], 14), ([(30, -42), (56, -28), (60, -2), (84, 8)], 20), ([(34, -34), (48, -8), (45, 18), (56, 38), (50, 56)], 14),
                  ([(-8, -46), (-14, -32), (-31, -21)], 10), ([(4, -46), (1, -32), (-9, -22)], 8), ([(16, -46), (24, -34), (38, -26)], 10)])
    for pts in ([(-56, -10), (-86, 20), (-122, 28)], [(-46, 60), (-56, 90), (-76, 116)], [(54, -6), (76, 14), (74, 40)], [(46, 40), (62, 74), (80, 84)]):
        s.line(at(pts), 1.8, 1.2, 0.3)
    return s


def tuft(s, at):
    """What stands up when no hat holds it down: only the halo and Gerald's bowler show it."""
    s.form([at([(-38, -24), (-42, -48), (-20, -70), (4, -74), (30, -68), (44, -46), (38, -24)]), at([(38, -24), (24, -40), (6, -34), (-14, -42), (-38, -24)])], HAIR, HAIR2, 9, 0, (1, 3.4), skip=(1,))
    locks(s, at, [([(-26, -58), (-50, -68), (-58, -56), (-80, -62)], 16), ([(-18, -62), (-34, -80), (-30, -94), (-46, -106)], 18), ([(28, -56), (50, -66), (62, -56), (82, -66)], 16), ([(18, -62), (34, -78), (34, -90), (52, -96)], 16), ([(2, -66), (2, -84), (16, -94), (10, -114)], 18), ([(-8, -64), (-14, -80), (-6, -94), (-16, -108)], 14),
                  ([(-6, -64), (-26, -54), (-36, -20)], 14), ([(8, -66), (30, -54), (40, -20)], 14), ([(-2, -66), (-10, -44), (-22, -24)], 11), ([(6, -66), (12, -44), (6, -24)], 11), ([(12, -64), (22, -44), (24, -26)], 10)])


@picture
def doll_tuft():
    s = sheet(207)
    tuft(s, HEAD)
    return s


@picture
def doll_head_back():
    """Hair. There is a head in there somewhere."""
    s = sheet(204)
    at = HEAD
    strands = [([(-30, -30), (-62, 0), (-70, 40), (-96, 66)], 34), ([(30, -30), (58, 0), (64, 40), (86, 70)], 32), ([(-22, 0), (-50, 40), (-46, 80), (-62, 112)], 32), ([(22, 0), (48, 40), (42, 82), (58, 114)], 30), ([(-8, 10), (-20, 60), (-8, 90), (-22, 126)], 30), ([(10, 10), (22, 60), (10, 92), (22, 128)], 30)]
    locks(s, at, strands)
    s.form([at([(-38, 34), (-52, 0), (-42, -38), (0, -48), (42, -38), (52, 0), (38, 36)]), at([(38, 36), (20, 62), (0, 48), (-20, 64), (-38, 34)])], HAIR, HAIR2, 10, 0, (1, 3.2), skip=(1,))
    locks(s, at, [([(0, -48), (-30, -26), (-36, 20), (-54, 58)], 22), ([(4, -48), (32, -26), (36, 20), (50, 62)], 22), ([(0, -48), (-10, -20), (-14, 30), (-28, 78)], 22), ([(4, -48), (14, -20), (12, 34), (26, 82)], 22), ([(2, -48), (2, 0), (0, 50), (-2, 92)], 20)])
    for pts in ([(-56, 10), (-84, 40), (-116, 48)], [(-30, 70), (-40, 100), (-60, 126)], [(56, 10), (84, 34), (110, 36)]):
        s.line(at(pts), 1.8, 1.2, 0.3)
    return s


@picture
def doll_hands():
    """Over the coat, and round whatever stands at the grip."""
    s = sheet(205)
    hand(s, place(118, 404, 0.95, 84), "rest")
    hand(s, place(GRIP[0] - 15, 262, 0.95, -20), "grip")
    return s


@picture
def doll_hands_back():
    s = sheet(206)
    hand(s, place(118, 404, 0.95, -86, True), "rest")
    # a fist from behind: knuckles only
    at = place(GRIP[0] - 15, 262, 0.95, -20)
    s.form([at([(-6, -7), (8, -13), (24, -12)]), at([(24, -12), (30, 0), (24, 12)]), at([(24, 12), (8, 12), (-6, 7)]), at([(-6, 7), (-6, -7)])], SKIN, SKIN2, 5, 1, (0.9, 3), skip=(3,))
    for k in range(3):
        s.line(at([(19, -6 + k * 6), (28, -6.5 + k * 6)]), 1.8, 0.6)
    return s


# ---------------------------------------------------------------- coats

class Cut:
    """What makes one coat different from the next."""
    def __init__(self, color, dark, lapel, button=BRASS, tails="tails", detail=None, shirt=True, cuffs=True, wide=11.0, under=None, last=None, end=None):
        self.wide, self.under, self.last, self.end = wide, under, last, end
        self.color, self.dark, self.lapel, self.button, self.tails, self.detail, self.shirt, self.cuffs = color, dark, lapel, button, tails, detail, shirt, cuffs


def sleeve(s, cut, a, b, c, wide=11.0):
    return s.form(limb(a, b, c, wide, 8, 8, 0.05, 1.6), cut.color, cut.dark, 6, 1.8, (1.1, 4.0), skip=(2,))


def wrist(s, cut, x, y, turn, w=10):
    if cut.end:
        return cut.end(s, cut, x, y, turn)
    at = place(x, y, 1, turn)
    if cut.cuffs:
        s.form([at([(4, -w + 1), (9, 0), (4, w - 1)]), at([(4, w - 1), (-4, w - 2)]), at([(-4, w - 2), (-4, -w + 2)]), at([(-4, -w + 2), (4, -w + 1)])], SHIRT, SHIRT2, 4, 0, (0.8, 2.2))
    s.form([at([(1, -w), (4.5, 0), (1, w)]), at([(1, w), (-15, w - 1.5)]), at([(-15, w - 1.5), (-15, -w + 1.5)]), at([(-15, -w + 1.5), (1, -w)])], cut.color, cut.dark, 5, 0, (0.9, 3.0), skip=(2,))
    if cut.button:
        dot(s, *at([(-6, 4)])[0], 2, cut.button)


def both(left):
    """The same on the other side, a little shorter."""
    return left, [[(402 - x, 300 + (y - 300) * 0.94) for x, y in side[::-1]] for side in left[::-1]]


SKIRTS = {  # from the waist on his right (our left) round the hem to the button, and the other half
    "tails": ([[(172, 300), (158, 350), (130, 404), (112, 446)], [(112, 446), (134, 440), (146, 460)], [(146, 460), (164, 424), (184, 372), (202, 308)]],
              [[(202, 308), (222, 372), (246, 420), (262, 456)], [(262, 456), (270, 436), (290, 438)], [(290, 438), (264, 396), (242, 350), (228, 300)]]),
    "long": ([[(172, 300), (156, 372), (138, 446), (128, 524)], [(128, 524), (146, 532), (168, 524), (188, 534)], [(188, 534), (194, 460), (200, 380), (202, 308)]],
             [[(202, 308), (206, 380), (214, 460), (224, 536)], [(224, 536), (244, 526), (262, 534), (280, 522)], [(280, 522), (266, 446), (246, 372), (228, 300)]]),
    "peel": both([[(172, 300), (150, 346), (118, 384), (84, 392)], [(84, 392), (110, 408), (130, 404)], [(130, 404), (122, 442), (100, 466)], [(100, 466), (136, 456), (154, 426)], [(154, 426), (160, 456), (152, 486)], [(152, 486), (178, 444), (192, 376), (202, 308)]]),
    "rags": both([[(172, 300), (154, 380), (130, 470), (112, 556)], [(112, 556), (132, 540), (142, 500)], [(142, 500), (150, 556), (142, 602)], [(142, 602), (164, 560), (168, 504)], [(168, 504), (178, 530), (178, 566)], [(178, 566), (196, 470), (202, 308)]]),
    "swallow": both([[(172, 300), (162, 316)], [(162, 316), (138, 396), (90, 476)], [(90, 476), (138, 440), (170, 378), (180, 326)], [(180, 326), (192, 330), (202, 330)], [(202, 330), (202, 308)]]),
    "uneven": ([[(172, 300), (160, 344), (144, 392)], [(144, 392), (150, 398), (158, 393), (190, 404)], [(190, 404), (200, 352), (202, 308)]],
               [[(202, 308), (214, 390), (226, 494)], [(226, 494), (246, 482), (258, 490), (286, 474)], [(286, 474), (264, 404), (242, 350), (228, 300)]]),
    "bell": both([[(172, 300), (150, 336), (124, 400), (106, 474)], [(106, 474), (134, 488), (162, 478), (184, 490), (202, 482)], [(202, 482), (203, 400), (202, 308)]]),
    "cutaway": both([[(172, 300), (158, 340), (134, 412), (112, 484)], [(112, 484), (128, 498), (150, 492)], [(150, 492), (170, 440), (188, 372), (202, 308)]]),
    "short": both([[(172, 300), (164, 322), (160, 348)], [(160, 348), (182, 358), (202, 350)], [(202, 350), (202, 330), (202, 308)]]),
    "coach": both([[(172, 300), (150, 360), (126, 440), (110, 518)], [(110, 518), (134, 530), (160, 522), (178, 531)], [(178, 531), (182, 450), (192, 372), (202, 308)]]),
}


def coat(s, cut, back=False):
    left, right = SKIRTS[cut.tails]
    if cut.under:
        cut.under(s, back)
    parts = [sleeve(s, cut, (160, 236), (112, 322), (120, 396), cut.wide), sleeve(s, cut, (238, 234), (284, 326), (318, 266), cut.wide)]
    torso = [[(178, 214), (160, 222), (152, 240), (160, 268), (172, 300)]]
    up = [[(228, 300), (240, 268), (248, 240), (240, 222), (222, 214)], [(222, 214), (200, 206), (178, 214)]]
    if back:
        a, b, slit = left[-2][-1], right[1][0], 420 if cut.tails in ("long", "rags") else 334
        hem = left[:-1] + [[a, ((a[0] + 200) / 2 + 4, (a[1] + slit) / 2), (200, slit)], [(200, slit), ((b[0] + 200) / 2 - 4, (b[1] + slit) / 2), b]] + right[1:]
        body = s.form(torso + hem + up, cut.color, cut.dark, 12, 2, (1.2, 4.6))
        s.line([(200, 214), (202, 260), (200, 330)], 0.6, 1.8, 2.4, clip=body)
        s.line([(172, 300), (200, 308), (228, 300)], 0.8, 2.6, 0.8, clip=body)
        for pts in ([(166, 232), (178, 268), (176, 300)], [(236, 232), (224, 268), (225, 300)]):
            s.line(pts, 0.4, 1.8, 0.8, clip=body)
        for x in (185, 215) if cut.button else ():
            dot(s, x, 311, 3.2, cut.button)
    else:
        body = s.form(torso + left + right + up, cut.color, cut.dark, 10, 2, (1.2, 4.6), more=[[(180, 304), (204, 312), (188, 372), (150, 452), (140, 430), (168, 370)]])
        if cut.shirt:
            s.form([[(188, 210), (194, 246), (202, 288)], [(202, 288), (211, 246), (213, 210)], [(213, 210), (200, 206), (188, 210)]], SHIRT, SHIRT2, 6, 0, (0.8, 2.2))
            s.form([[(197, 218), (193, 250), (202, 284)], [(202, 284), (209, 250), (204, 218)], [(204, 218), (200, 214), (197, 218)]], INK, None, 0, 0, (0.6, 1.4))
    for pts, w in ((((178, 306), (164, 356), (140, 420)), (3.0, 1.6, 0.3)), (((224, 308), (240, 356), (258, 410)), (2.4, 1.2, 0.3)), (((170, 262), (182, 280), (194, 286)), (0.3, 1.8, 0.3))):
        s.line(pts, *w, clip=body)
    if cut.detail:
        cut.detail(s, body, parts, back)
    for a in ((106, 318), (278, 330)):
        s.line([(a[0], a[1] - 8), (a[0] + 6, a[1] + 1), (a[0] + 14, a[1] - 2)], 0.4, 1.8, 0.4)
    if cut.lapel:
        if back:
            s.form([[(176, 212), (200, 222), (224, 212)], [(224, 212), (226, 198)], [(226, 198), (200, 206), (174, 198)], [(174, 198), (176, 212)]], cut.lapel, cut.dark, 4, 1, (0.9, 3))
        else:
            for side in (1, -1):
                m = lambda pts: [(200.5 + (x - 200.5) * side, y) for x, y in pts]
                s.form([m([(186, 204), (170, 216), (164, 232)]), m([(164, 232), (176, 233)]), m([(176, 233), (171, 243)]), m([(171, 243), (186, 268), (202, 292)]), m([(202, 292), (194, 248), (190, 206)]), m([(190, 206), (186, 204)])], cut.lapel, cut.dark, 5, 1.0, (0.9, 3.2))
    if not back and cut.button:
        dot(s, 202, 302, 3.4, cut.button)
    if cut.last:
        cut.last(s, body, parts, back)
    wrist(s, cut, 120, 396, 84)
    wrist(s, cut, 318, 266, -38)
    return body


def stitches(s, pts, clip=None, gap=9, long=4.5, ink=INK, w=1.5):
    line = spline(pts, 1.0)
    for i in range(4, len(line) - 2, gap):
        (x0, y0), (x1, y1) = line[i], line[i + 1]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d * long, (x1 - x0) / d * long
        k = 0.25 * math.sin(i)
        s.line([(x0 - nx - ny * k, y0 - ny + nx * k), (x0 + nx, y0 + ny)], w, w * 0.8, ink=ink, clip=clip)


def husk(s, body, parts, back):
    whole = ImageChops.lighter(body, ImageChops.lighter(*parts))
    for x0, x1, x2 in ((166, 170, 132), (178, 182, 152), (190, 192, 176), (214, 216, 238), (224, 224, 256), (236, 230, 276)):
        s.line([(x0, 214), ((x0 + x1) / 2 - 3, 258), (x1, 304), (x2, 456)], 1.0, 3.0, 2.2, 0.8, ink="7c3f24", clip=body)
        s.line([(x0 + 4, 220), ((x0 + x1) / 2 + 1, 258), (x1 + 4, 304)], 0.4, 2.2, 0.4, ink="d98a4a", clip=body)
    for a, b, c in (((154, 246), (108, 322), (114, 390)), ((244, 246), (286, 318), (312, 268))):
        s.line([a, b, c], 0.8, 2.2, 0.8, ink="7c3f24", clip=whole)
    for x, y, r in ((160, 392, 4), (246, 386, 3), (176, 288, 3), (232, 274, 2.6)):
        dot(s, x, y, r, "6b3a2a", body)
    # the stalk, for a collar
    for x, tilt in ((168, -46), (182, -24), (220, 26), (234, 48)) if not back else ((166, -48), (182, -22), (200, 2), (218, 24), (234, 48)):
        at = place(x, 226, 1, tilt)
        s.form([at([(-10, 6), (-8, -10), (1, -30)]), at([(1, -30), (8, -10), (11, 6)]), at([(11, 6), (0, 10), (-10, 6)])], "6f7a3c", "454d2a", 5, 1.2, (0.9, 3.2))
        s.line(at([(0, 4), (0, -16)]), 1.8, 0.4)
    if not back:
        s.line([(172, 236), (196, 268), (202, 300)], 1.0, 2.8, 1.0)
        s.line([(232, 236), (208, 268), (203, 300)], 1.0, 2.8, 1.0)


def packet(s, x, y, turn, color, mark):
    at = place(x, y, 1, turn)
    poly(s, at([(-10, -14), (9, -15), (11, 13), (-9, 14)]), "dccda6", "a99478", 4, 0.6, (0.8, 2.2))
    if mark == 0:
        blob(s, *at([(0, 2)])[0], 5, 6, color, None, 0, 0, (0.6, 1.2), 0)
        s.line(at([(0, -4), (3, -10)]), 1.6, 0.6)
    elif mark == 1:
        s.line(at([(0, 10), (0, -2)]), 1.6, 1.0)
        for a in range(5):
            dot(s, *at([(math.cos(a * 1.26) * 4, -4 + math.sin(a * 1.26) * 4)])[0], 2.6, color)
    else:
        s.lay(s.mask(spline(at([(0, 11), (-5, -2), (5, -2), (0, 11)]))), color)
        s.line(at([(0, -3), (-3, -10)]), 1.4, 0.5)
        s.line(at([(0, -3), (4, -9)]), 1.4, 0.5)


def pockets(s, body, parts, back):
    spots = [(176, 262, -8), (232, 262, 8), (160, 346, -12), (244, 344, 12), (152, 432, -8), (254, 430, 8)] if not back else [(180, 372, -4), (222, 372, 4), (166, 446, -6), (238, 444, 6)]
    for i, (x, y, t) in enumerate(spots):
        packet(s, x + 1, y - 13, t + (i % 3 - 1) * 9, ("8b5a80", "a04526", "c07a35")[i % 3], i % 3)
        at = place(x, y, 1, t)
        s.form([at([(-14, -5), (0, -3), (14, -6)]), at([(14, -6), (13, 14)]), at([(13, 14), (0, 18), (-13, 15)]), at([(-13, 15), (-14, -5)])], "8a8754", "55553a", 4, 0.8, (0.8, 2.8))
        stitches(s, at([(-11, 12), (0, 14), (10, 11)]), None, 6, 1.4, "3d3d2a", 1.1)
    s.form([[(170, 298), (200, 306), (230, 298)], [(230, 298), (231, 310)], [(231, 310), (200, 318), (168, 310)], [(168, 310), (170, 298)]], "4e3428", "2e1d1a", 4, 0.8, (0.9, 2.6))
    if not back:
        poly(s, [(196, 300), (210, 299), (211, 316), (196, 317)], BRASS, BRASS2, 3, 0.8, (0.8, 2))
        ring = [(182, 326)]
        blob(s, 182, 326, 8, 8, "4e3428", None, 0, 0, (1.6, 2.2), 0)
        dot(s, 182, 326, 5, "8a8754")
        for a in (-24, 2, 26):
            at = place(182, 333, 1, a)
            s.line(at([(0, 0), (0, 22)]), 3.4, 3.4)
            s.line(at([(0, 0), (0, 22)]), 1.6, 1.6, ink=BRASS)
            s.line(at([(0, 21), (6, 21)]), 3.2, 3.2)
            s.line(at([(0, 16), (5, 16)]), 2.6, 2.6)
            blob(s, *at([(0, 1)])[0], 4.4, 4.4, BRASS, BRASS2, 2, 0, (0.8, 1.6), 0)


def patches(s, body, parts, back):
    seams = [
        ([(150, 206), (204, 206), (196, 262), (140, 262)], "7d6b86"), ([(204, 206), (256, 206), (256, 250), (199, 252)], "8a6a4a"), ([(140, 262), (196, 262), (188, 306), (150, 306)], "6d7a62"), ([(199, 252), (256, 250), (244, 304), (194, 306)], "7a4a4e"),
        ([(120, 306), (204, 306), (176, 366), (110, 376)], "9a8a62"), ([(110, 376), (176, 366), (164, 470), (100, 470)], "5e6a80"), ([(200, 306), (270, 304), (262, 372), (212, 370)], "5f7472"), ([(212, 370), (262, 372), (300, 470), (222, 470)], "86557f")]
    for i, (pts, color) in enumerate(seams):
        q = ImageChops.multiply(s.mask(pts), body)
        s.lay(q, color)
        lx, ly = s.light
        shade = ImageChops.multiply(ImageChops.subtract(body, s.moved(body, lx * 9, ly * 9)), q)
        s.lay(shade, "3f3047", 0.55)
        if i == 4:  # somebody's curtain
            for k, (x, y) in enumerate(((146, 326), (168, 318), (150, 352), (184, 330), (134, 366))):
                for a in range(5):
                    dot(s, x + math.cos(a * 1.26 + k) * 4.6, y + math.sin(a * 1.26 + k) * 4.6, 2.8, "8a4a55", q)
                dot(s, x, y, 2, "d8c07a", q)
        if i in (2, 7):
            for k in range(-4, 20):
                s.line([(pts[0][0] - 30, pts[0][1] + k * 9), (pts[1][0] + 40, pts[0][1] + k * 9 - 30)], 1.1, 1.1, ink="4a3a55", clip=q)
        if i == 1:
            for k in range(8):
                s.line([(200 + k * 8, 200), (196 + k * 8, 256)], 1.3, 1.3, ink="5b4433", clip=q)
    for pts in ([(140, 262), (168, 260), (198, 262)], [(199, 252), (230, 250), (256, 250)], [(199, 208), (199, 252), (194, 306)], [(150, 306), (200, 308), (244, 304)], [(108, 378), (140, 370), (178, 366)], [(212, 370), (240, 372), (266, 372)]):
        s.line(pts, 1.8, 1.4, 1.8, clip=body)
        stitches(s, pts, body)
    for arm, (a, b), color in ((parts[0], ((96, 296), (150, 342)), "8a6a4a"), (parts[1], ((262, 292), (312, 322)), "6d7a62")):
        q = ImageChops.multiply(s.mask([(a[0], a[1]), (b[0], a[1] - 8), (b[0], b[1]), (a[0], b[1] + 6)]), arm)
        s.lay(q, color)
        stitches(s, [(a[0], a[1]), (b[0], a[1] - 8)], arm, 8, 4)
        stitches(s, [(a[0], b[1] + 6), (b[0], b[1])], arm, 8, 4)


def wraps(s, body, parts, back):
    whole = ImageChops.lighter(body, ImageChops.lighter(*parts))
    for i in range(27):
        y = 224 + i * 14
        lean = (-1) ** i * (10 + (i * 7) % 9)
        s.line([(90, y + lean), (200, y + 7 * math.sin(i)), (300, y - lean)], 1.6, 2.6, 1.4, ink="6d6078", clip=body)
        if i % 3 == 0:
            s.line([(90, y + lean + 4), (200, y + 4 + 7 * math.sin(i)), (300, y - lean + 4)], 0.8, 1.2, 0.8, ink="d5ccd2", clip=body)
    for i in range(7):
        s.line([(92, 252 + i * 20), (150, 262 + i * 20 - (i % 2) * 14)], 1.8, 1.8, ink="6d6078", clip=parts[0])
        s.line([(240 + i * 11, 240 + i * 4), (232 + i * 13, 340 - i * 6)], 1.8, 1.8, ink="6d6078", clip=parts[1])
    for pts, w in (([(116, 384), (100, 408), (108, 432), (92, 456)], 11), ([(272, 316), (286, 344), (276, 372), (290, 398)], 11), ([(150, 440), (132, 470), (142, 496), (126, 520)], 13)):
        s.lock(pts, w, "b5abb8", "7f7488")
    for x, y in ((172, 330), (236, 402), (186, 262)):
        s.across([(x - 9, y), (x + 9, y)], [(x - 6, y + 10), (x + 12, y + 10)], 4, 1.1, clip=body, ink="6d6078")


def frogs(s, body, parts, back):
    if not back:
        for i in range(5):
            y, half = 234 + i * 15, 30 - i * 3
            for side in (-1, 1):
                s.line([(201 + side * 3, y), (201 + side * half * 0.6, y - 3), (201 + side * half, y - 1)], 5.4, 5.0, 5.4, clip=body)
                s.line([(201 + side * 3, y), (201 + side * half * 0.6, y - 3), (201 + side * half, y - 1)], 2.8, 2.6, 2.8, ink=BRASS, clip=body)
                dot(s, 201 + side * (half + 1), y - 1, 4.6, INK)
                dot(s, 201 + side * (half + 1), y - 1.4, 3.0, BRASS)
        s.line([(201, 216), (202, 260), (202, 304)], 1.6, 2.4, 1.6)
    s.form([[(170, 298), (200, 306), (230, 298)], [(230, 298), (231, 309)], [(231, 309), (200, 317), (168, 309)], [(168, 309), (170, 298)]], SHIRT, SHIRT2, 4, 0.8, (0.9, 2.6))
    for x, y, t in ((144, 232, -28), (258, 230, 28)):  # the shoulder pieces are toadstools
        at = place(x, y, 1, t)
        for k in range(6):
            s.line(at([(-15 + k * 6, 3), (-16 + k * 6.4, 17 + k % 2 * 3)]), 3.4, 1.6)
            s.line(at([(-15 + k * 6, 3), (-16 + k * 6.4, 15 + k % 2 * 3)]), 1.6, 0.8, ink=BRASS)
        s.form([at([(-22, 6), (-18, -8), (0, -15), (19, -8), (23, 5)]), at([(23, 5), (0, 9), (-22, 6)])], "8c4038", "5a2730", 6, 1.4, (1, 3.4))
        for dx, dy, r in ((-9, -4, 3), (4, -8, 2.6), (13, 0, 2.4)):
            dot(s, *at([(dx, dy)])[0], r, SHIRT)
    s.form([[(178, 212), (177, 196)], [(177, 196), (200, 202), (224, 196)], [(224, 196), (222, 212)], [(222, 212), (200, 219), (178, 212)]], BRASS, BRASS2, 4, 1, (0.9, 2.8))


def ribs(s, body, parts, back):
    paint = dict(ink=BONE)
    s.line([(202, 224), (200, 260), (203, 300)], 6, 5, 6, clip=body, **paint)
    for i in range(6):
        s.line([(192, 226 + i * 13), (212, 227 + i * 13)], 1.6, 1.6, clip=body)
    for i in range(5):
        y, half = 234 + i * 13, (30, 35, 35, 31, 24)[i]
        for side in (-1, 1):
            s.line([(202 + side * 5, y), (202 + side * half * 0.75, y - 5), (202 + side * half, y + 6 + (i == 3) * side * 3)], 4.4, 4.0, 2.0, clip=body, **paint)
    s.form([[(176, 306), (170, 322), (184, 334)], [(184, 334), (202, 322), (222, 334)], [(222, 334), (234, 322), (226, 306)], [(226, 306), (202, 316), (176, 306)]], BONE, BONE2, 4, 0, (0.4, 0.8), clip=body)
    for a, b, arm in (((150, 252), (115, 312), parts[0]), ((112, 334), (117, 380), parts[0]), ((250, 252), (277, 312), parts[1]), ((292, 318), (308, 282), parts[1])):
        s.line([a, ((a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2), b], 6.5, 3.6, 6.5, clip=arm, **paint)
        for x, y in (a, b):
            dot(s, x - 2, y, 3.8, BONE, arm)
            dot(s, x + 2.6, y + 1, 3.6, BONE, arm)
    for x0, y0, x1, y1 in ((152, 372, 132, 436), (246, 368, 268, 430)):  # legs, in the wrong place
        s.line([(x0, y0), (x1, y1)], 5.5, 5.5, clip=body, **paint)
        for x, y in ((x0, y0), (x1, y1)):
            dot(s, x - 3, y, 3.8, BONE, body)
            dot(s, x + 3, y, 3.6, BONE, body)


def frock(s, body, parts, back):
    """The gardener's: honeycomb stitching, a neckerchief, and the beds up to the knees."""
    whole = ImageChops.lighter(body, ImageChops.lighter(*parts))
    mud = ImageChops.multiply(s.mask(spline([(60, 560), (90, 440), (118, 452), (136, 448), (158, 424), (178, 452), (206, 460), (232, 438), (250, 462), (282, 434), (300, 440), (330, 560), (60, 560)])), body)
    s.lay(mud, "7a6246")
    s.lay(ImageChops.multiply(ImageChops.subtract(body, s.moved(body, -6, -9)), mud), "57442f")
    for x, y in ((130, 430), (152, 424), (178, 428), (228, 426), (252, 432), (276, 430)):
        dot(s, x, y, 2.4, "7a6246", body)
    for x0, x1, y in ((176, 146, 470), (186, 168, 478), (196, 190, 474), (208, 214, 476), (218, 238, 478), (226, 262, 470)):
        s.line([(x0, 316), ((x0 + x1) / 2 - 1, 380), (x1, y)], 1.8, 1.2, 0.3, clip=body)
    for x in (178, 188, 198, 208, 218, 226):
        s.line([(x, 268), (x + (202 - x) * 0.1, 296)], 0.5, 1.6, 1.0, clip=body)
    for r, y in enumerate((226, 238, 250, 262)):
        up = 5 if r % 2 else -5
        pts = [(160 + k * 7, y + (up if k % 2 else -up)) for k in range(13)]
        for a, b in zip(pts, pts[1:]):
            s.line([a, b], 4.0, 4.0, clip=body)
        for a, b in zip(pts, pts[1:]):
            s.line([a, b], 2.0, 2.0, ink="efe6cc", clip=body)
    s.line([(170, 303), (200, 311), (230, 303)], 7.5, 7.5, 7.5)
    s.line([(170, 303), (200, 311), (230, 303)], 4.6, 4.6, 4.6, ink="9a7446")
    for i in range(9):
        s.line([(173 + i * 6.6, 300 + 3 * math.sin(i * 0.4)), (177 + i * 6.6, 310 + 3 * math.sin(i * 0.4))], 1.1, 0.8)
    if not back:
        for pts in ([(210, 310), (216, 332), (212, 352)], [(210, 310), (204, 328), (207, 342)]):
            s.line(pts, 6.0, 6.0, 5.4)
            s.line(pts, 3.4, 3.4, 2.8, ink="9a7446")
        dot(s, 210, 310, 6.4, INK)
        dot(s, 210, 309.5, 4.4, "9a7446")
        # a pot he forgot about, in a pocket somebody else sewed on
        at = place(240, 388, 1, 8)
        for a, n in ((-38, 26), (4, 32), (40, 24)):
            q = place(*at([(0, -30)])[0], 1, a + 8)
            s.lock(q([(0, 4), (3, -n * 0.5), (0, -n)]), 11, "7f9a48", "56703a")
        poly(s, at([(-13, -34), (13, -34), (10, -4), (-10, -4)]), "a85f42", "7c4432", 4, 0.8)
        poly(s, at([(-16, -39), (16, -39), (15, -30), (-15, -30)]), "a85f42", "7c4432", 3, 0.8)
        s.form([at([(-22, -14), (0, -11), (22, -15)]), at([(22, -15), (21, 18)]), at([(21, 18), (0, 24), (-21, 19)]), at([(-21, 19), (-22, -14)])], "a98a5a", "806640", 5, 1, (0.9, 3.0))
        stitches(s, at([(-17, 14), (0, 19), (17, 13)]), None, 7, 2, w=1.2)
    at = place(150, 392, 1, 14) if not back else place(236, 372, 1, -10)
    poly(s, at([(-15, -17), (15, -15), (16, 16), (-14, 17)]), "a98a5a", "806640", 4, 0, (0.8, 2.2))
    for a, b in (((-15, -17), (15, -15)), ((15, -15), (16, 16)), ((16, 16), (-14, 17)), ((-14, 17), (-15, -17))):
        stitches(s, at([a, b]), None, 8, 3.6, ink="efe6cc", w=1.6)


def frock_neck(s, body, parts, back):
    for side in (1, -1):
        m = lambda pts: [(200.5 + (x - 200.5) * side, y) for x, y in pts]
        if back:
            continue
        s.form([m([(184, 206), (164, 214), (150, 232)]), m([(150, 232), (166, 244), (184, 246)]), m([(184, 246), (196, 232), (200, 216)]), m([(200, 216), (192, 210), (184, 206)])], "d9caa0", "ab9870", 5, 1.2, (0.9, 3.2))
    if back:
        s.form([[(152, 216), (200, 204), (248, 216)], [(248, 216), (244, 240), (228, 250)], [(228, 250), (200, 244), (172, 250)], [(172, 250), (156, 240), (152, 216)]], "d9caa0", "ab9870", 5, 1.2, (0.9, 3.2))
        s.form([[(172, 206), (200, 214), (228, 206)], [(228, 206), (216, 232), (201, 256)], [(201, 256), (186, 232), (172, 206)]], "64784a", "465636", 5, 1, (0.9, 3.0))
    s.form([[(174, 216), (175, 206)], [(175, 206), (200, 213), (226, 206)], [(226, 206), (227, 216)], [(227, 216), (200, 227), (174, 216)]], "64784a", "465636", 5, 1, (0.9, 3.2))
    if not back:
        s.form([[(200, 222), (184, 244), (182, 262)], [(182, 262), (194, 256), (204, 226)], [(204, 226), (200, 222)]], "64784a", "465636", 4, 1, (0.9, 3.0))
        s.form([[(202, 222), (214, 240), (222, 254)], [(222, 254), (224, 238), (210, 220)], [(210, 220), (202, 222)]], "64784a", "465636", 4, 1, (0.9, 3.0))
        blob(s, 203, 220, 8, 7, "64784a", "465636", 3)


def tins(s, back):
    """Tied on behind, as is the custom."""
    for (x0, y0), (x1, y1), t in (((190, 320), (180, 462), 14), ((206, 320), (205, 494), -8), ((214, 320), (229, 452), -20)) if not back else ():
        tin(s, (x0, y0), (x1, y1), t)


def tin(s, a, b, t):
    s.line([a, ((a[0] + b[0]) / 2 + 5, (a[1] + b[1]) / 2), b], 3.6, 3.6, 3.6)
    s.line([a, ((a[0] + b[0]) / 2 + 5, (a[1] + b[1]) / 2), b], 1.7, 1.7, 1.7, ink="cdbb90")
    at = place(b[0], b[1], 1, t)
    s.form([at([(-13, 0), (-13, 28)]), at([(-13, 28), (0, 33), (13, 28)]), at([(13, 28), (13, 0)]), at([(13, 0), (0, 4), (-13, 0)])], "9fa5ad", "727985", 5, 1.2, (0.9, 3.2))
    s.form([at([(-13, 8), (0, 12), (13, 8)]), at([(13, 8), (13, 21)]), at([(13, 21), (0, 26), (-13, 21)]), at([(-13, 21), (-13, 8)])], "945148", "6b3a36", 5, 0, (0.5, 1.2))
    blob(s, *at([(0, 0)])[0], 13, 4.4, "5a606b", None, 0, t, (0.9, 2.2), 0)


def frills(s, body, parts, back):
    if back:
        for side in (1, -1):
            s.line([(200 + side * 4, 322), (200 + side * 24, 312), (200 + side * 40, 316)], 0.5, 1.8, 0.4, clip=body)
        for (x0, y0), b, t in (((190, 326), (160, 474), 12), ((201, 326), (203, 502), -6), ((212, 326), (246, 464), -16)):
            tin(s, (x0, y0), b, t)
        return
    s.form([[(184, 210), (190, 250), (200, 304)], [(200, 304), (206, 304)], [(206, 304), (213, 250), (218, 210)], [(218, 210), (200, 206), (184, 210)]], "e9e0c6", "b8aa88", 5, 0, (0.8, 2.0))
    for side in (1, -1):
        for i in range(6):
            y, wide = 232 + i * 11.5, 15 - i * 1.7
            x = 201.5 + side * 1.5
            s.form([[(x, y - 7), (x + side * wide * 0.7, y - 6), (x + side * wide, y + 1)], [(x + side * wide, y + 1), (x + side * wide * 0.6, y + 7), (x, y + 6)], [(x, y + 6), (x, y - 7)]], "efe7d0", "bcae8c", 3, 0, (0.8, 2.2), clip=body, skip=(2,))
            s.line([(x + side * 2, y), (x + side * wide * 0.7, y + 1)], 1.3, 0.4, clip=body)


def groom_top(s, body, parts, back):
    for x, y, r in ((146, 440, 5), (136, 452, 3), (252, 392, 4)) if not back else ((166, 268, 4), (228, 372, 5), (238, 384, 3)):
        dot(s, x, y, r + 1.4, INK, body)
        dot(s, x, y, r, "39424d", body)
    at = place(252, 436, 1, -10) if not back else place(150, 420, 1, 12)
    poly(s, at([(-12, -13), (13, -12), (12, 13), (-13, 12)]), "9a8f7c", "6f6658", 4, 0, (0.8, 2.2))
    for a, b in (((-12, -13), (13, -12)), ((13, -12), (12, 13)), ((12, 13), (-13, 12)), ((-13, 12), (-12, -13))):
        stitches(s, at([a, b]), None, 7, 3, w=1.3)
    if back:
        return
    # the bow, not straight, and nobody has said so
    at = place(202, 226, 0.94, -13)
    for side in (1, -1):
        m = lambda pts: at([(x * side, y) for x, y in pts])
        s.form([m([(3, -4), (16, -14), (30, -15)]), m([(30, -15), (26, 0), (31, 13)]), m([(31, 13), (16, 11), (3, 4)]), m([(3, 4), (3, -4)])], "47505f", "2d343f", 5, 1.2, (0.9, 3.2))
        s.line(m([(7, 0), (18, -3)]), 1.6, 0.4)
    blob(s, *at([(0, 0)])[0], 6, 7, "47505f", "2d343f", 3)
    # a white rose, some time ago
    s.lock([(238, 262), (232, 276), (238, 294)], 5, "6f7d48", "515d36")
    s.lock([(236, 266), (252, 272), (262, 286)], 13, "6f7d48", "515d36")
    for dx, dy, r, c in ((-9, 5, 9, "d8caa2"), (9, 6, 9, "cdbd92"), (0, 9, 9, "c6b487"), (-6, -5, 9, "e6dcc0"), (7, -4, 9, "dfd3b2"), (0, 1, 8, "ece3ca")):
        blob(s, 238 + dx, 252 + dy, r, r * 0.9, c, "b59f74", 3, dx * 4, (0.8, 2.4), 0)
    s.line([(234, 253), (238, 248), (243, 252), (239, 257), (235, 255)], 1.6, 1.4, 0.5)
    for a, b in (((262, 292), (258, 304)),):
        s.lock([a, b], 6, "d8caa2", "b59f74")


STAIN, SOUP = "93734a", "84874f"


def splash(s, x, y, r, color, clip, seed=0):
    pts = [(x + math.cos(a) * r * (1 + 0.28 * math.sin(a * 3 + seed) + 0.16 * math.sin(a * 5 + seed * 2)), y + math.sin(a) * r * 0.9 * (1 + 0.28 * math.sin(a * 3 + seed) + 0.16 * math.sin(a * 5 + seed * 2))) for a in [k * math.pi / 8 for k in range(17)]]
    s.lay(ImageChops.multiply(s.mask(spline(pts)), clip), color)
    s.line(pts, 0.8, 1.6, 0.8, ink="5d4630", clip=clip)
    for k in range(3):
        dot(s, x + math.cos(seed + k * 2.2) * r * 1.6, y + math.sin(seed + k * 2.2) * r * 1.5, r * 0.18, color, clip)


def apron_behind(s, back):
    if back:
        s.form([[(168, 304), (142, 380), (126, 462)], [(126, 462), (160, 474), (200, 464), (240, 474), (278, 460)], [(278, 460), (260, 380), (232, 304)], [(232, 304), (168, 304)]], "b9ae93", "93886e", 8, 0, (1.1, 4.0))


def stripes(s, body, parts, back):
    for k in range(12):
        x = 156 + k * 8.4
        s.line([(x, 206), (x * 0.86 + 28, 262), (x * 0.72 + 56, 304), (x * 0.9 + 20, 366)], 3.4, 3.4, 3.0, 3.6, ink="ddcfae", clip=body)
    for (a, b, c), arm in ((((160, 236), (112, 322), (120, 396)), parts[0]), (((238, 234), (284, 326), (318, 266)), parts[1])):
        for off in (-9, -1, 7):
            s.line([(a[0] + off, a[1] + 4), (b[0] + off * 0.8, b[1])], 3.0, 3.0, ink="ddcfae", clip=arm)
    # sleeves turned up: the forearm is what he wears below
    for poly_, arm, at in (([(84, 336), (150, 326), (150, 420), (84, 420)], parts[0], place(116, 332, 0.96, 2)), ([(286, 330), (276, 296), (300, 240), (350, 250), (330, 340)], parts[1], place(289, 312, 1, 34))):
        q = ImageChops.multiply(s.mask(poly_), arm)
        s.lay(q, "d8caa6")
        s.lay(ImageChops.multiply(ImageChops.subtract(arm, s.moved(arm, -2.5 * 2, -4.3 * 2)), q), "ab9c7a")
        s.form([at([(-13, -7), (0, -9), (15, -7)]), at([(15, -7), (18, 0), (15, 7)]), at([(15, 7), (0, 9), (-13, 7)]), at([(-13, 7), (-15, 0), (-13, -7)])], "d8caa6", "ab9c7a", 4, 1, (0.9, 3.2))
        s.line(at([(-13, 1), (0, -1), (14, 2)]), 0.5, 1.6, 0.5)
    if back:
        s.line([(182, 204), (190, 250), (228, 303)], 8, 8, 8)
        s.line([(182, 204), (190, 250), (228, 303)], 5, 5, 5, ink="e9e2cf")
        s.line([(219, 204), (211, 250), (172, 303)], 8, 8, 8)
        s.line([(219, 204), (211, 250), (172, 303)], 5, 5, 5, ink="e9e2cf")


def cook_front(s, body, parts, back):
    neck = "d8caa6"
    s.form([[(177, 217), (175, 205)], [(175, 205), (200, 212), (225, 205)], [(225, 205), (224, 217)], [(224, 217), (200, 226), (177, 217)]], neck, "ab9c7a", 4, 1, (0.9, 3.0))
    if back:
        s.line([(170, 303), (200, 311), (230, 303)], 9, 9, 9)
        s.line([(170, 303), (200, 311), (230, 303)], 6, 6, 6, ink="e9e2cf")
        for side in (1, -1):
            m = lambda pts: [(201 + x * side, 309 + y) for x, y in pts]
            s.lock(m([(3, 2), (12, 40), (22, 96), (18, 124)]), 17, "e9e2cf", "b3a98f")
            s.form([m([(2, 0), (20, -18), (38, -14)]), m([(38, -14), (42, 2), (30, 12)]), m([(30, 12), (14, 10), (2, 0)])], "e9e2cf", "b3a98f", 5, 1.2, (0.9, 3.2))
            s.line(m([(8, 0), (24, -3)]), 1.6, 0.4)
        blob(s, 201, 309, 7, 8, "e9e2cf", "b3a98f", 3)
        return
    for side in (1, -1):
        s.line([(200.5 + side * 24, 234), (200.5 + side * 20, 212)], 8.4, 8.4)
        s.line([(200.5 + side * 24, 234), (200.5 + side * 20, 210)], 5.4, 5.4, ink="e9e2cf")
    a = s.form([[(170, 230), (200, 236), (231, 230)], [(231, 230), (230, 268), (234, 304)], [(234, 304), (258, 372), (280, 470)], [(280, 470), (246, 482), (204, 474), (160, 484), (118, 470)], [(118, 470), (142, 372), (167, 304)], [(167, 304), (172, 268), (170, 230)]], "e9e2cf", "bcb196", 9, 2, (1.2, 4.4))
    for pts in ([(180, 312), (164, 390), (150, 474)], [(196, 314), (192, 400), (190, 470)], [(222, 312), (236, 380), (246, 440)]):
        s.line(pts, 2.4, 1.4, 0.3, clip=a)
    for x, y, r, c, k in ((190, 262, 11, STAIN, 1), (219, 284, 6, SOUP, 2), (236, 366, 13, SOUP, 3), (180, 372, 9, STAIN, 5), (184, 442, 15, SOUP, 4), (250, 436, 9, STAIN, 6)):
        splash(s, x, y, r, c, a, k)
    # fingers, wiped
    for k in range(4):
        s.line([(203 + k * 7, 336 + abs(k - 1) * 3), (199 + k * 7, 362 + k * 2)], 5, 4, 1.2, ink=STAIN, clip=a)
    s.line([(165, 303), (200, 311), (236, 303)], 9, 9, 9)
    s.line([(165, 303), (200, 311), (236, 303)], 6, 6, 6, ink="e9e2cf")
    at = place(158, 306, 0.92, 2)
    s.line(at([(4, 0), (8, -12), (0, -16), (-4, -8)]), 7, 7, 6, 5)
    s.line(at([(4, 0), (8, -12), (0, -16), (-4, -8)]), 3.8, 3.8, 3.2, 2.4, ink="9ea3ab")
    s.line(at([(4, -2), (2, 40), (4, 80)]), 7.4, 6.6, 7.4)
    s.line(at([(4, -2), (2, 40), (4, 80)]), 4.4, 3.8, 4.4, ink="9ea3ab")
    s.form([at([(-15, 82), (-12, 102), (4, 108), (20, 102), (23, 82)]), at([(23, 82), (4, 87), (-15, 82)])], "9ea3ab", "6f757f", 6, 1.4, (1, 3.4))


def plain_wrist(s, cut, x, y, turn):
    at = place(x, y, 1, turn)
    s.form([at([(1, -10), (4.5, 0), (1, 10)]), at([(1, 10), (-13, 9)]), at([(-13, 9), (-13, -9)]), at([(-13, -9), (1, -10)])], "d8caa6", "ab9c7a", 5, 0, (0.9, 3.0), skip=(2,))


BRAID, CLARET, CLARET2 = "cfc7b4", "7a3a48", "522631"


def saucer(s, cut, x, y, turn):
    """A cuff turned back as far as it goes."""
    at = place(x - 1, y, 1, turn)
    s.form([at([(3, -9), (8, 0), (3, 9)]), at([(4, 10), (-2, 10)]), at([(-2, 10), (-2, -10)]), at([(-2, -10), (4, -10)])], "e8dfc8", "bdb093", 4, 0, (0.8, 2.2))
    s.form([at([(2, -13), (5, 0), (2, 13)]), at([(2, 13), (-25, 17)]), at([(-25, 17), (-29, 0), (-25, -17)]), at([(-25, -17), (2, -13)])], CLARET, CLARET2, 6, 1.2, (1, 3.6))
    s.line(at([(-22, -14), (-25.5, 0), (-22, 14)]), 3.4, 3.4, 3.4, ink=BRAID)
    for k in (-8, 0, 8):
        dot(s, *at([(-11, k)])[0], 3.2, INK)
        dot(s, *at([(-11, k)])[0], 2.0, BRAID)


def braid(s, pts, clip=None):
    s.line(pts, *[5.6] * 4, clip=clip)
    s.line(pts, *[3.2] * 4, ink=BRAID, clip=clip)


def liveried(s, body, parts, back):
    if back:
        for x in (176, 226):
            s.line([(x, 312), (x + (x - 201) * 0.6, 400), (x + (x - 201) * 1.3, 520)], 1.8, 1.6, 0.4, clip=body)
        braid(s, [(108, 508), (134, 519), (160, 511), (184, 520)], body)
        braid(s, [(219, 507), (241, 498), (268, 506), (294, 495)], body)
        for x, t in ((178, 6), (224, -6)):
            at = place(x, 330, 1, t)
            poly(s, at([(-9, -14), (9, -14), (12, 22), (0, 30), (-12, 22)]), CLARET, CLARET2, 4, 0.8)
            for k in (-6, 6, 17):
                dot(s, *at([(0, k)])[0], 3.6, INK)
                dot(s, *at([(0, k)])[0], 2.3, BRAID)
        return
    v = s.form([[(184, 210), (178, 252), (176, 300)], [(176, 300), (188, 330), (201, 316)], [(201, 316), (216, 330), (228, 300)], [(228, 300), (222, 252), (218, 210)], [(218, 210), (200, 206), (184, 210)]], "ac9250", "7b663a", 6, 0, (0.9, 2.6))
    for k in range(9):
        s.line([(170, 238 + k * 11), (201, 241 + k * 11), (234, 238 + k * 11)], 5.4, 5.4, 5.4, ink="3b303c", clip=v)
    s.line([(201, 238), (202, 316)], 1.2, 2.2, clip=v)
    for k in range(4):
        dot(s, 205, 262 + k * 13, 2.8, INK)
        dot(s, 205, 262 + k * 13, 1.8, BRAID)
    for side in (1, -1):
        m = lambda pts: [(201 + (x - 201) * side, y if side > 0 else 300 + (y - 300) * 0.94) for x, y in pts]
        braid(s, m([(188, 334), (184, 400), (180, 460), (180, 530)]), body)
        braid(s, m([(176, 520), (152, 513), (134, 519), (110, 508)]), body)
        at = place(*m([(150, 366)])[0], 1, 12 * side)
        poly(s, at([(-17, -9), (17, -9), (15, 8), (0, 13), (-15, 8)]), CLARET, CLARET2, 4, 0.8)
        for k in (-9, 0, 9):
            dot(s, *at([(k, 1)])[0], 3.0, INK)
            dot(s, *at([(k, 1)])[0], 1.9, BRAID)
    # moths have been here
    for x, y, r in ((142, 470, 5), (150, 484, 3), (256, 420, 4)):
        dot(s, x, y, r + 1.4, INK, body)
        dot(s, x, y, r, "43202a", body)


def liveried_top(s, body, parts, back):
    if not back:
        for y, w in ((262, 15), (244, 17), (226, 15)):
            s.form([[(196, y - 20), (201 - w, y - 4), (201 - w - 3, y + 6)], [(201 - w - 3, y + 6), (201 - w * 0.5, y + 12), (201, y + 7), (201 + w * 0.5, y + 13), (201 + w + 3, y + 5)], [(201 + w + 3, y + 5), (201 + w, y - 4), (207, y - 20)], [(207, y - 20), (196, y - 20)]], "e8dfc8", "b3a688", 5, 0, (0.9, 2.8))
            for k in (-0.5, 0.05, 0.55):
                s.line([(201 + k * w * 0.6, y - 10), (201 + k * w * 1.2, y + 6)], 0.5, 1.6)
        s.form([[(184, 214), (184, 205)], [(184, 205), (200, 210), (217, 205)], [(217, 205), (217, 214)], [(217, 214), (200, 221), (184, 214)]], "e8dfc8", "b3a688", 4, 0, (0.8, 2.6))
    x, turn = (246, 24) if not back else (154, -24)          # the knot on his left shoulder
    at = place(x, 224, 1, turn)
    for pts in ([(0, 0), (-10, 26), (-4, 46), (2, 20), (0, 0)], [(0, 0), (12, 22), (10, 40), (3, 18), (0, 0)]):
        s.line(at(pts), *[5.6] * 5)
        s.line(at(pts), *[3.0] * 5, ink=BRAID)
    for x0, n in ((-3, 62), (6, 54)):
        s.line(at([(0, 6), (x0, n)]), 5.0, 5.0)
        s.line(at([(0, 6), (x0, n)]), 2.6, 2.6, ink=BRAID)
        q = place(*at([(x0, n)])[0], 1, turn * 0.3)
        poly(s, q([(-4, 0), (4, 0), (6, 16), (-6, 16)]), CLARET, CLARET2, 3, 0.5, (0.8, 2.2))
    blob(s, *at([(0, 0)])[0], 8, 7, BRAID, "9b9280", 3)


CUTS = {
    "coat": Cut(COAT, COAT2, "966390"),
    "pumpkin_husk": Cut("b86a33", "7c3f24", None, "454d2a", "peel", husk),
    "merchant": Cut("77754a", "4c4c34", "8a8754", tails="long", detail=pockets),
    "patchwork": Cut("7d6b86", "4a3d57", "6d5a48", tails="uneven", detail=patches),
    "shroud": Cut("a79dac", "766b80", None, None, "rags", wraps, shirt=False, cuffs=False),
    "dress_uniform": Cut("4d6b52", "2f4637", None, tails="swallow", detail=frogs, shirt=False),
    "skeleton_suit": Cut("3d3646", "241f2c", None, "6d5668", detail=ribs, shirt=False),
    "gardener_smock": Cut("cfbf96", "a08e68", None, None, "bell", frock, shirt=False, cuffs=False, wide=14.0, last=frock_neck),
    "groom_tails": Cut("7d8c98", "56636f", "47505f", None, "cutaway", frills, under=tins, last=groom_top),
    "cook_apron": Cut("94584c", "693b38", None, None, "short", stripes, shirt=False, cuffs=False, under=apron_behind, last=cook_front, end=plain_wrist),
    "old_livery": Cut("b08345", "7c5630", CLARET, None, "coach", liveried, last=liveried_top, end=saucer),
}

for n, (name, cut) in enumerate(CUTS.items()):
    def front(cut=cut, n=n):
        s = sheet(230 + n)
        coat(s, cut)
        return s

    def behind(cut=cut, n=n):
        s = sheet(250 + n)
        coat(s, cut, True)
        return s
    PICTURES[name], PICTURES[name + "_back"] = front, behind


# ---------------------------------------------------------------- hats: the origin is the middle of the brim

def leaf(s, at, long, wide, color="7d8a48", dark="4c5832"):
    """Points up from the origin."""
    whole = s.form([at([(0, 0), (-wide, -long * 0.4), (-wide * 0.55, -long * 0.8), (0, -long)]), at([(0, -long), (wide * 0.8, -long * 0.72), (wide, -long * 0.34), (0, 0)])], color, dark, wide * 0.6, 1.2, (0.9, 3.2))
    s.line(at([(0, -2), (-1, -long * 0.5), (0, -long * 0.88)]), 2.2, 1.4, 0.3, clip=whole)
    for k in (0.3, 0.5, 0.68):
        s.line(at([(0, -long * k), (wide * 0.6, -long * (k + 0.12))]), 1.2, 0.3, clip=whole)
        s.line(at([(0, -long * k), (-wide * 0.6, -long * (k + 0.12))]), 1.2, 0.3, clip=whole)


def hat(f):
    def make():
        s = sheet(300 + len(f.__name__))
        f(s, place(*BRIM, 1.0, 1), False)
        return s
    PICTURES[f.__name__] = make
    return f


def hat_back(f):
    def make():
        s = sheet(330 + len(f.__name__))
        f(s, place(*BRIM, 1.0, 1), True)
        return s
    PICTURES[f.__name__ + "_back"] = make
    return f


@hat
def hat_(s, at, back):
    topper(s, at)


PICTURES["hat"] = PICTURES.pop("hat_")


@hat
def turnip_top(s, at, back):
    for x, t, long, w in ((-14, -34, 62, 13), (12, 30, 70, 14), (-2, -4, 84, 14)):
        leaf(s, lambda p, x=x, t=t: at(place(x, -76, 1, t)(p)), long, w)
    c = s.form([at([(-54, 4), (-60, -24), (-44, -58), (-14, -78), (8, -84)]), at([(8, -84), (34, -74), (56, -46), (60, -14), (52, 4)]), at([(52, 4), (34, -4), (16, 7), (-4, -2), (-24, 8), (-40, -1), (-54, 4)])], "86557f", "553558", 12, 2, (1.2, 4.6))
    s.lay(ImageChops.multiply(s.mask(spline(at([(-70, 14), (-62, -14), (-40, -20), (-10, -14), (20, -22), (48, -15), (70, -22), (70, 20), (-70, 14)]))), c), "dccda6")
    s.lay(ImageChops.multiply(s.mask(spline(at([(26, -18), (48, -14), (70, -20), (66, 16), (34, 6), (26, -18)]))), c), "b39c92")
    s.line(at([(-54, 4), (-40, -1), (-24, 8), (-4, -2), (16, 7), (34, -4), (52, 4)]), 1.2, 3.4, 1.2)
    for y, a, b in ((-60, -30, -4), (-46, 14, 44), (-34, -48, -20)):
        s.line(at([(a, y + 3), ((a + b) / 2, y - 1), (b, y + 2)]), 0.4, 2.0, 0.4, clip=c)
    s.across(at([(56, -14), (50, -48), (30, -74)]), at([(28, -14), (24, -44), (10, -70)]), 9, 1.2, (0, 0.7), c)


@hat
def bee_bonnet(s, at, back):
    net = s.mask(spline(at([(-74, 2), (-80, 44), (-70, 104), (-40, 120), (0, 112), (44, 122), (72, 102), (80, 40), (74, 0), (0, 14), (-74, 2)])))
    s.lay(net, "cfc6c0", 0.26 if not back else 0.55, False)
    s.seen = ImageChops.lighter(ImageChops.subtract(s.seen, net), net.point(lambda v: v * (90 if not back else 170) // 255))
    for k in range(-13, 14):
        for w in (1, -1):
            s.line(at([(k * 13, -6), (k * 13 + w * 62, 126)]), 1.2, 1.2, ink="4a3f4e", clip=net)
    edge = at([(-74, 2), (-80, 44), (-70, 104), (-40, 120), (0, 112), (44, 122), (72, 102), (80, 40), (74, 0)])
    s.line(edge, 1.4, 3.0, 3.6, 3.0, 1.4)
    s.form([at([(-92, 6), (-50, -10), (0, -14), (52, -10), (94, 0)]), at([(94, 0), (58, 14), (2, 18), (-54, 16), (-92, 6)])], "c2a263", "8a6a42", 7, 1.8, (1.1, 4.2))
    c = s.form([at([(-40, 0), (-40, -26), (-20, -40), (6, -42)]), at([(6, -42), (30, -36), (42, -22), (42, -2)]), at([(42, -2), (0, 8), (-40, 0)])], "c2a263", "8a6a42", 10, 1.8, (1.1, 4.0))
    for y in (-32, -22, -12):
        s.line(at([(-42, y + 6), (0, y + 9), (44, y + 4)]), 0.8, 1.4, 0.8, ink="7a5c38", clip=c)
    s.form([at([(-40, -12), (0, -5), (42, -13)]), at([(42, -13), (42, 0)]), at([(42, 0), (0, 8), (-40, 1)]), at([(-40, 1), (-40, -12)])], "6b4f70", "4a3450", 5, 0, (0.9, 2.6), skip=(1, 3))
    for x, y, t in ((-84, 5, 30), (88, 4, -20), (80, 9, -45)):
        s.line(at([(x, y), (x + (9 if x > 0 else -9), y + 5)]), 1.8, 0.5)
    q = place(14, -50, 1, -14)  # the smallest wasp there is
    f = lambda pts: at(q(pts))
    for t in (-52, -18):
        w = place(-1, -5, 1, t)
        s.form([f(w([(0, 0), (-5, -12), (2, -22), (7, -12), (0, 0)]))], "d9d3cf", "a59aa8", 2, 0, (0.7, 1.4))
    b = s.form([f([(-15, 2), (-6, -6), (8, -6), (15, 0)]), f([(15, 0), (6, 7), (-8, 7), (-15, 2)])], "c9983e", "8a6430", 3, 0, (0.8, 2.4))
    for x in (-7, 0):
        s.line(f([(x, -8), (x - 1, 8)]), 3.2, 3.2, clip=b)
    dot(s, *f([(10, -1)])[0], 1.6, INK)


@hat
def halo(s, at, back):
    wire = [(-4, 118), (30, 96), (62, 40), (58, -20), (40, -58)]
    if not back:
        wire = [(56, 70), (70, 30), (62, -22), (40, -58)]
    s.line(at(wire), 5, 4.6, 5)
    s.line(at(wire), 2.0, 1.8, 2.0, ink="8d8696")
    s.line(at([(64, 0), (71, -4), (63, -10)]), 3, 2.6, 2)
    ring = place(4, -64, 1, -9)
    outer, inner = [at(ring(oval(0, 0, rx, ry)[0])) for rx, ry in ((58, 17), (44, 9))]
    m = ImageChops.subtract(s.mask(spline(outer)), s.mask(spline(inner)))
    s.lay(s.mask(spline(at(ring(oval(0, 0, 61, 20)[0])))), INK, 1, False)
    hole = s.mask(spline(at(ring(oval(0, 0.5, 42, 7.6)[0]))))
    s.seen = ImageChops.subtract(s.seen, hole)
    s.lay(m, BRASS)
    s.lay(ImageChops.multiply(m, s.mask(spline(at(ring([(-70, 2), (0, 9), (70, -2), (70, 30), (-70, 30), (-70, 2)]))))), BRASS2)
    s.lay(ImageChops.multiply(m, s.mask(at(ring([(-50, -12), (-20, -20), (-14, -12), (-44, -4)])))), "ecd48e")
    for x, y in ((24, 12), (30, 13), (-30, 11)):  # dents
        s.line(at(ring([(x - 6, y - 1), (x, y + 3), (x + 6, y)])), 0.6, 2.4, 0.6)
    for a in (-150, -120, -92, -62, -32):
        r = math.radians(a)
        s.line(at(ring([(math.cos(r) * 70, math.sin(r) * 30), (math.cos(r) * 84, math.sin(r) * 42)])), 2.6, 0.6, ink=BRASS)


@hat
def nightcap(s, at, back):
    c = s.form([at([(-52, 4), (-52, -30), (-34, -62), (-2, -80)]), at([(-2, -80), (34, -84), (62, -62), (76, -28)]), at([(76, -28), (82, -8), (74, 8)]), at([(74, 8), (58, 6), (54, -8)]), at([(54, -8), (50, -30), (38, -42)]), at([(38, -42), (50, -18), (50, 4)]), at([(50, 4), (0, 14), (-52, 4)])], "d2c4a4", "9a8a80", 12, 2, (1.2, 4.6))
    for k, (a, b) in enumerate((((-54, -14), (50, -16)), ((-48, -42), (44, -40)), ((-26, -70), (40, -62)))):
        s.line(at([a, ((a[0] + b[0]) / 2, a[1] + 11), b]), 11, 12, 11, ink="7d5478", clip=c)
    s.line(at([(44, -84), (62, -52), (54, -34)]), 11, 11, 10, ink="7d5478", clip=c)
    s.line(at([(82, -34), (68, -18), (50, -14)]), 10, 10, 10, ink="7d5478", clip=c)
    s.line(at([(38, -42), (46, -60), (40, -74)]), 3, 1.6, 0.3, clip=c)
    s.across(at([(48, 2), (48, -24), (36, -48)]), at([(20, 4), (20, -24), (12, -50)]), 8, 1.2, (0, 0.7), c)
    s.form([at([(-58, -4), (-20, 6), (22, 5), (56, -6)]), at([(56, -6), (62, 2), (58, 13)]), at([(58, 13), (20, 23), (-22, 23), (-58, 13)]), at([(-58, 13), (-63, 4), (-58, -4)])], "e0d5b8", "a4958c", 6, 1.6, (1.1, 4.0))
    s.form([at([(66, 6), (60, 18), (68, 30), (82, 30), (92, 20), (88, 8), (78, 2), (66, 6)])], "7d5478", "4f3452", 6, 1, (1, 3))
    for a in range(9):
        r = a * 0.7
        s.line(at([(76 + math.cos(r) * 12, 17 + math.sin(r) * 12), (76 + math.cos(r) * 19, 17 + math.sin(r) * 19)]), 2.8, 0.6)
    poly(s, at([(-34, -26), (-20, -28), (-18, -14), (-32, -12)]), "8a6f86", "6b5069", 3, 0, (0.8, 1.8))
    for p in (((-37, -24), (-30, -25)), ((-23, -16), (-15, -17)), ((-28, -31), (-27, -24))):
        s.line(at(p), 1.4, 1.4)


@hat
def nest(s, at, back):
    rng = s.rng
    s.form([at([(-56, -8), (-50, -22), (-20, -28), (22, -28), (52, -22), (58, -8)]), at([(58, -8), (42, 6), (0, 10), (-40, 7), (-56, -8)])], "4a3428", None, 0, 0, (1, 3))
    # one crow, looking elsewhere
    b = lambda pts: at(place(12, -30, 1, 0)(pts))
    s.form([b([(-46, -10), (-72, -20), (-86, -14)]), b([(-86, -14), (-64, -2), (-38, 6)]), b([(-38, 6), (-46, -10)])], "2c2733", INK, 4, 1, (0.9, 3))
    s.form([b([(-44, 8), (-40, -18), (-16, -34), (4, -40)]), b([(4, -40), (6, -58), (22, -68), (38, -60), (40, -46)]), b([(40, -46), (34, -22), (24, 8)]), b([(24, 8), (-10, 14), (-44, 8)])], "3a3442", "211c28", 9, 1.8, (1.1, 4.2))
    s.form([b([(38, -58), (52, -56), (66, -46)]), b([(66, -46), (52, -46), (40, -46)]), b([(40, -46), (38, -58)])], "8d8696", "5d5766", 3, 0.8, (0.8, 2.8))
    dot(s, *b([(26, -56)])[0], 5.2, "e9dcb8")
    dot(s, *b([(28, -56)])[0], 2.2, INK)
    s.line(b([(19, -62), (32, -61)]), 3.4, 2.0)
    w = s.form([b([(-30, -14), (-8, -26), (12, -12)]), b([(12, -12), (-14, 6), (-52, 8)]), b([(-52, 8), (-30, -14)])], "2c2733", INK, 5, 1.2, (0.9, 3.0))
    for k in range(3):
        s.line(b([(-2 - k * 11, -14 + k * 4), (-16 - k * 12, 2 + k * 2)]), 1.6, 0.4, ink="6d6678", clip=w)
    blob(s, *at([(-36, -36)])[0], 11, 14, "b9c0b0", "7f8a86", 4, -14)
    for x, y in ((-40, -40), (-33, -34), (-37, -30), (-32, -43)):
        dot(s, *at([(x, y)])[0], 1.6, "5d5a52")
    for i in range(120):
        x = rng.uniform(-56, 56)
        y = rng.uniform(-26, 12) - (x / 56) ** 2 * 6
        a = rng.uniform(-0.45, 0.45) + x / 190
        long = rng.uniform(16, 34)
        p = at([(x - math.cos(a) * long, y - math.sin(a) * long), (x, y + rng.uniform(-3, 3)), (x + math.cos(a) * long, y + math.sin(a) * long)])
        s.line(p, 0.8, 3.6, 0.8)
        s.line(p, 0.3, 1.8, 0.3, ink=("9a7a4e", "6f5238", "b3945e")[i % 3])
    for x, y, t in ((-60, 2, 200), (62, 0, -30), (40, 10, 30)):
        s.line(at([(x, y), (x + math.cos(math.radians(t)) * 26, y + math.sin(math.radians(t)) * -18)]), 2.6, 0.6)


@hat
def duke_crown(s, at, back):
    leaf(s, lambda p: at(place(-20, -14, 1, -30)(p)), 62, 12)
    leaf(s, lambda p: at(place(26, -14, 1, 24)(p)), 70, 13)
    s.form([at([(-50, -30), (0, -22), (52, -32)]), at([(52, -32), (48, -40), (0, -34), (-46, -38)]), at([(-46, -38), (-50, -30)])], "262838", None, 0, 0, (1, 2))
    prongs = [at([(-56, 6), (-58, -26)]), at([(-58, -26), (-66, -62)]), at([(-66, -62), (-42, -34)]), at([(-42, -34), (-34, -84)]), at([(-34, -84), (-16, -32)]), at([(-16, -32), (-6, -58), (12, -76), (26, -68)]), at([(26, -68), (12, -56), (14, -32)]),
              at([(14, -32), (38, -82)]), at([(38, -82), (42, -34)]), at([(42, -34), (68, -66)]), at([(68, -66), (60, -26)]), at([(60, -26), (58, 4)]), at([(58, 4), (0, 16), (-56, 6)])]
    c = s.form(prongs, "59607e", "343850", 8, 2, (1.2, 4.2))
    s.line(at([(-58, -12), (0, -3), (60, -14)]), 2.2, 2.6, 2.2, clip=c)
    for k in range(6):
        x = -46 + k * 18.5
        dot(s, *at([(x, 1 + 5 - abs(x) * 0.09)])[0], 3.6, INK)
        dot(s, *at([(x - 0.6, 5 - abs(x) * 0.09)])[0], 2.2, "98a0c0")
    for x, y in ((-30, -26), (30, -24), (-52, -40), (48, -44)):
        s.line(at([(x, y), (x + 5, y + 9), (x + 2, y + 16)]), 0.5, 2.0, 0.4, ink="b0643a", clip=c)
    s.line(at([(-14, -20), (-8, -10), (-12, 2)]), 0.4, 1.8, 0.4, clip=c)
    leaf(s, lambda p: at(place(-4, -4, 0.62, -64)(p)), 46, 13)
    leaf(s, lambda p: at(place(2, -4, 0.62, 58)(p)), 52, 13, "a08a44", "6a5a34")


def rose(s, x, y, r, color="6e2f3e", dark="43202e"):
    whole = s.form([[(x + math.cos(a * math.tau / 9) * r * (1 + 0.08 * math.sin(a * 2.3)), y + math.sin(a * math.tau / 9) * r * (1 + 0.08 * math.cos(a * 1.7))) for a in range(9)] + [(x + r, y)]], color, dark, r * 0.35, 1.2, (0.9, 3.0))
    s.line([(x + math.cos(a * 0.6) * r * (0.85 - a * 0.055), y + math.sin(a * 0.6) * r * (0.85 - a * 0.055)) for a in range(15)], 0.8, 2.2, 1.2, clip=whole)
    s.line([(x - r * 0.9, y + r * 0.1), (x - r * 0.2, y + r * 0.75), (x + r * 0.6, y + r * 0.6)], 0.4, 1.8, 0.4, clip=whole)


def lace(s, pts, alpha):
    m = s.mask(spline(pts + [pts[0]]))
    s.lay(m, "a595b8", 1, False)
    s.seen = ImageChops.lighter(ImageChops.subtract(s.seen, m), m.point(lambda v: v * alpha // 255))
    return m


@hat
def widow_veil(s, at, back):
    if back:
        side = [(-44, -24), (-66, 20), (-74, 84), (-86, 160), (-58, 142), (-44, 178), (-20, 150), (4, 186), (22, 150), (50, 172), (60, 138), (84, 152), (74, 84), (64, 20), (46, -24)]
    else:
        side = [(-44, -24), (-72, 6), (-90, 60), (-104, 128), (-80, 118), (-72, 146), (-54, 118), (-46, 60), (-44, 10), (0, -6), (44, 8), (50, 60), (58, 112), (74, 140), (82, 108), (104, 116), (90, 56), (70, 4), (46, -24)]
    m = lace(s, at(side), 215)
    for k in range(-9, 10):
        s.line(at([(k * 6, -20), (k * 10, 60), (k * 11.5, 190)]), 0.8, 1.6, 0.8, ink="6f5f86", clip=m)
    for i, (x, y) in enumerate(((-78, 70), (-66, 30), (68, 34), (76, 84), (-90, 108)) if not back else ((-40, 60), (10, 96), (44, 50), (-10, 40), (-54, 116), (40, 130))):
        for a in range(6):
            dot(s, *at([(x + math.cos(a * 1.05) * 4.4, y + math.sin(a * 1.05) * 4.4)])[0], 1.5, "ded3e2", m)
    s.line(at(side), *([1.2, 2.6] * 6), 1.2)
    s.form([at([(-46, -12), (-46, -46), (-40, -56)]), at([(-40, -56), (0, -62), (42, -58)]), at([(42, -58), (48, -46), (46, -14)]), at([(46, -14), (0, -4), (-46, -12)])], "3a3040", "211a26", 9, 1.8, (1.1, 4.2))
    s.form([at([(-40, -56), (0, -64), (42, -58)]), at([(42, -58), (0, -49), (-40, -56)])], "4d4154", None, 0, 1, (0.9, 2.2))
    s.line(at([(-46, -20), (0, -11), (46, -22)]), 3.6, 4.2, 3.6, ink="6f5f86")
    if not back:
        for x, y, t in ((-50, -30, -60), (-20, -26, 40)):
            leaf(s, lambda p, x=x, y=y, t=t: at(place(x, y, 0.5, t)(p)), 44, 12, "6f7448", "474c34")
        rose(s, *at([(-36, -30)])[0], 17)
        rose(s, *at([(-10, -20)])[0], 10.5, "8a5a50", "5a3a3a")


@hat
def iron_cap(s, at, back):
    if not back:
        for side in (-1, 1):
            s.line(at([(side * 50, 0), (side * 44, 50), (side * 20, 92)]), 5.4, 5.0, 4.6)
            s.line(at([(side * 50, 0), (side * 44, 50), (side * 20, 92)]), 2.8, 2.6, 2.4, ink="7a5a3c")
    for k in range(-6, 7):  # a brush, for the look of it
        a = math.radians(k * 11 - 90)
        x0, y0 = math.cos(a) * 14, -76 + math.sin(a) * 6
        s.lock(at([(x0, y0 + 8), (x0 + math.cos(a) * 18, y0 + math.sin(a) * 20), (x0 + math.cos(a) * 30 + 4, y0 + math.sin(a) * 36 + 4 * (k % 2))]), 13, "9c4434", "652a2c")
    poly(s, at([(-17, -72), (16, -73), (14, -60), (-15, -60)]), "5a5564", "3a3644", 4, 1, (0.9, 3))
    c = s.form([at([(-58, 2), (-60, -30), (-40, -56), (-4, -66)]), at([(-4, -66), (36, -58), (58, -32), (58, 0)]), at([(58, 0), (0, 13), (-58, 2)])], "8d95a0", "5b6372", 13, 2.2, (1.2, 4.8), more=[at([(10, -40), (24, -46), (34, -34), (22, -28), (10, -40)])])
    s.line(at([(8, -40), (22, -30), (36, -36)]), 0.6, 2.8, 0.8, clip=c)
    for row, (y, half, n) in enumerate(((-50, 26, 4), (-36, 42, 6), (-21, 50, 7), (-7, 50, 7))):
        for k in range(n):
            x = -half + (2 * half) * k / (n - 1)
            dot(s, *at([(x, y + 9 - (x / 50) ** 2 * 7)])[0], 3.6, "26202c", c, flat=1.15)
    for side in (-1, 1):  # its handles
        h = [(side * 56, -8), (side * 76, -14), (side * 78, 0), (side * 58, 4)]
        s.line(at(h), 7, 7, 7)
        s.line(at(h), 3.4, 3.4, 3.4, ink="8d95a0")
    s.form([at([(-62, -2), (0, 9), (62, -4)]), at([(62, -4), (62, 6)]), at([(62, 6), (0, 20), (-62, 8)]), at([(-62, 8), (-62, -2)])], "a3abb4", "6b7382", 4, 1.4, (1, 3.4))


@hat
def count_topper(s, at, back):
    s.form([at([(-80, 5), (-46, -9), (0, -15), (48, -10), (82, 1)]), at([(82, 1), (52, 10), (2, 15), (-50, 15), (-80, 5)])], HAT2, None, 0, 0, (1, 3))
    crown = [at([(-42, 2), (-44, -34), (-30, -52), (-40, -84), (-48, -108)]), at([(-48, -108), (-30, -122), (-38, -160), (-30, -196)]), at([(-30, -196), (4, -212), (40, -210), (62, -192)]),
             at([(62, -192), (58, -160), (40, -142), (50, -110)]), at([(50, -110), (54, -84), (38, -62), (44, -30), (45, -1)]), at([(45, -1), (0, 9), (-42, 2)])]
    c = s.form(crown, "2f5a68", "1a3542", 17, 2.4, (1.3, 5.0), more=[at([(-52, -44), (-24, -54), (10, -48), (-14, -36), (-48, -28), (-52, -44)]), at([(60, -146), (30, -140), (2, -128), (30, -124), (58, -120), (60, -146)])], skip=(5,))
    s.line(at([(-30, -196), (8, -191), (40, -197), (62, -192)]), 0.6, 2.8, 0.8)
    for pts in ([(-31, -52), (-10, -47), (6, -50)], [(-31, -122), (-8, -113), (8, -116)], [(42, -142), (22, -134), (8, -138)], [(39, -62), (22, -56), (10, -60)]):
        s.line(at(pts), 3.4, 1.8, 0.3)
    s.across(at([(54, -186), (40, -146), (48, -104), (36, -60), (42, -24)]), at([(12, -180), (6, -146), (10, -104), (4, -60), (6, -26)]), 19, 1.3, (0, 0.72), c, ink="10222a")
    for pts in ([(-26, -180), (-30, -150)], [(-36, -96), (-30, -70)]):
        s.line(at(pts), 0.6, 3.2, 0.6, ink="8fb4b8", clip=c)
    s.form([at([(-42, -26), (0, -17), (45, -28)]), at([(45, -28), (45, -1)]), at([(45, -1), (0, 9), (-42, 2)]), at([(-42, 2), (-42, -26)])], "a83c30", "5a2730", 9, 0, (1, 2.8), skip=(1, 3))
    # tucked into the band: what was left of dinner
    f = lambda pts: at(place(-22, -20, 0.92, -24)(pts))
    s.line(f([(0, 6), (0, -52)]), 6.4, 5.4)
    for k in range(4):
        w = 16 - k * 3
        s.line(f([(-w, -18 - k * 9), (0, -10 - k * 9), (w, -18 - k * 9)]), 3.0, 5.0, 3.0)
    s.line(f([(0, 6), (0, -52)]), 3.6, 2.8, ink=BONE)
    for k in range(4):
        w = 15 - k * 3
        s.line(f([(-w, -18 - k * 9), (0, -10 - k * 9), (w, -18 - k * 9)]), 1.2, 2.6, 1.2, ink=BONE)
    s.form([f([(-10, -50), (-9, -64), (0, -72), (9, -64), (10, -50)]), f([(10, -50), (0, -46), (-10, -50)])], BONE, BONE2, 4, 0, (0.9, 2.6))
    dot(s, *f([(1, -60)])[0], 3, INK)
    g = lambda pts: at(place(28, -18, 1, 16)(pts))
    s.line(g([(0, 6), (0, -34)]), 6, 6)
    s.line(g([(0, 6), (0, -34)]), 3, 3, ink="a9adb6")
    s.form([g([(-9, -36), (-10, -46), (-9, -66)]), g([(-9, -66), (-5, -66), (-4, -50)]), g([(-4, -50), (-2, -50), (-2, -67)]), g([(-2, -67), (2, -67), (2, -50)]), g([(2, -50), (4, -50), (5, -66)]), g([(5, -66), (9, -65), (10, -46), (9, -36)]), g([(9, -36), (0, -30), (-9, -36)])], "a9adb6", "6f7482", 3, 0.6, (0.8, 2))
    s.form([at([(-86, 6), (-56, 4), (0, 10), (54, 1), (88, -7)]), at([(88, -7), (62, 12), (4, 24), (-54, 18), (-86, 6)])], "2f5a68", "1a3542", 6, 1.8, (1.0, 4.4))


@hat
def gerald_bowler(s, at, back):
    at0 = at
    at = lambda pts: at0(place(2, -48, 0.8, -7)(pts))
    s.form([at([(-52, 4), (-28, -8), (2, -10), (30, -9), (54, 0)]), at([(54, 0), (30, 11), (0, 14), (-30, 12), (-52, 4)])], "2c212e", None, 0, 0, (1, 3))
    c = s.form([at([(-34, 0), (-36, -24), (-22, -44), (4, -48)]), at([(4, -48), (28, -44), (38, -24), (36, -2)]), at([(36, -2), (0, 8), (-34, 0)])], "4a3a48", "2c212e", 11, 2, (1.1, 4.4), skip=(2,))
    s.across(at([(37, -6), (36, -26), (24, -44)]), at([(14, -4), (14, -24), (8, -42)]), 8, 1.2, (0, 0.75), c)
    s.form([at([(-35, -13), (0, -5), (37, -15)]), at([(37, -15), (36, -2)]), at([(36, -2), (0, 8), (-34, 0)]), at([(-34, 0), (-35, -13)])], "6b5a4c", "3f332f", 5, 0, (0.9, 2.4), skip=(1, 3))
    s.form([at([(-56, 0), (-40, 5), (0, 9), (38, 1), (56, -8)]), at([(56, -8), (44, 10), (4, 20), (-38, 16), (-56, 0)])], "4a3a48", "2c212e", 5, 1.6, (1.0, 3.8))
    if not back:
        for t in (24, -52):
            q = lambda pts, t=t: at(place(-12, -28, 1, t)(pts))
            poly(s, q([(-15, -4.6), (15, -4.6), (16, 4.6), (-16, 4.6)]), "e3c9a4", "b0917a", 2, 0.4, (0.7, 1.8))
            for x in (-11, 11):
                dot(s, *q([(x, 0)])[0], 1, "7a5a4a")


for f in (hat_, turnip_top, bee_bonnet, halo, nightcap, nest, duke_crown, widow_veil, iron_cap, count_topper, gerald_bowler):
    hat_back(f)
PICTURES["hat_back"] = PICTURES.pop("hat__back")


# ---------------------------------------------------------------- shovels: from the grip at 0, 0 down to the ground

LONG = 450


def tool(f):
    def make():
        s = sheet(360 + len(f.__name__))
        f(s, place(*GRIP, 1.0, -1.2))
        return s
    PICTURES[f.__name__.rstrip("_")] = make
    return f


def spade(s, at, steel=STEEL, dark=STEEL2):
    s.rod(at([(0, 0), (-1.5, LONG * 0.5), (0, LONG - 78)]), (7, 7.6, 8), WOOD, WOOD2, 3, 1, (0.9, 3.2))
    low = lambda pts: at([(x, y + LONG) for x, y in pts])
    c = s.form([low([(-27, -88), (-28, -52), (-15, -16), (0, 0)]), low([(0, 0), (16, -18), (28, -54), (28, -90)]), low([(28, -90), (8, -86), (6, -104)]), low([(6, -104), (-6, -104)]), low([(-6, -104), (-8, -86), (-27, -88)])], steel, dark, 10, 2, (1.2, 4.2))
    s.line(low([(0, -84), (1, -50), (0, -22)]), 2.6, 1.4, 0.3)
    s.line(at([(-13, -2), (13, 2)]), 11, 11)
    s.line(at([(-12, -2.2), (12, 1.6)]), 6, 6, ink=WOOD)
    return c, low


@tool
def shovel_(s, at):
    spade(s, at)


@tool
def gilded_spade(s, at):
    """As the game has it: a broad gold blade with scalloped shoulders, and teal cord round the handle."""
    gold, dark, cord = "e9b93c", "a87420", "2f9c9c"
    s.rod(at([(0, 34), (-1.5, LONG * 0.5), (0, LONG - 100)]), (7, 7.6, 8), WOOD, WOOD2, 3, 1, (0.9, 3.2))
    c = s.form([at([(-10, 40), (-11, 160), (-10, 268)]), at([(-10, 268), (0, 272), (10, 268)]), at([(10, 268), (10, 160), (10, 40)]), at([(10, 40), (0, 36), (-10, 40)])], cord, "1d6468", 5, 1.4, (1.0, 3.8))
    for y in range(52, 266, 13):
        s.line(at([(-11, y + 3), (0, y - 1), (11, y - 4)]), 1.0, 2.2, 1.0, clip=c)
    low = lambda pts: at([(x, y + LONG) for x, y in pts])
    c = s.form([low([(-9, -150), (-10, -116)]), low([(-10, -116), (-20, -127), (-31, -117)]), low([(-31, -117), (-44, -124), (-50, -106)]), low([(-50, -106), (-52, -54), (-30, -16), (0, 6)]), low([(0, 6), (32, -18), (54, -56), (52, -108)]),
                low([(52, -108), (45, -125), (32, -118)]), low([(32, -118), (21, -128), (10, -116)]), low([(10, -116), (9, -150)]), low([(9, -150), (0, -154), (-9, -150)])], gold, dark, 15, 2.4, (1.3, 4.8))
    s.line(low([(0, -112), (1, -70), (0, -40)]), 3.0, 1.6, 0.3)
    s.line(low([(-34, -98), (-37, -72), (-31, -48)]), 1.0, 7.5, 1.0, ink="fff3c4", clip=c)
    s.line(low([(-25, -34), (-20, -26)]), 1.0, 4.0, 1.0, ink="fff3c4", clip=c)
    s.line(low([(-5, -146), (-5, -122)]), 0.6, 3.0, 0.6, ink="fff3c4", clip=c)
    bow, bar = at([(0, 42), (-13, 33), (-20, 14), (-20, -8)]), at([(0, 42), (13, 33), (20, 14), (20, -8)])
    across = at([(-24, -9), (24, -9)])
    for pts in (bow, bar, across):
        s.line(pts, 13, 13, 13)
    for pts in (bow, bar):
        s.line(pts, 7, 7, 7, ink=gold)
    s.line(at([(-22, -9), (22, -9)]), 7, 7, ink=WOOD)


@tool
def rib_shovel(s, at):
    s.line(at([(0, 4), (2, 180), (0, LONG - 80)]), 9, 9)
    for i in range(17):  # a spine, one vertebra after the other
        y = 14 + i * 20.5
        x = math.sin(i * 0.5) * 2.4
        for side in (-1, 1):
            s.form([at([(x + side * 5, y - 4), (x + side * 13, y - 1), (x + side * 16, y + 7)]), at([(x + side * 16, y + 7), (x + side * 9, y + 6), (x + side * 5, y + 7)]), at([(x + side * 5, y + 7), (x + side * 5, y - 4)])], BONE, BONE2, 3, 0, (0.8, 2.2))
        s.form([at([(x - 7.5, y - 7), (x, y - 5), (x + 7.5, y - 7)]), at([(x + 7.5, y - 7), (x + 5.5, y), (x + 7.5, y + 8)]), at([(x + 7.5, y + 8), (x, y + 10), (x - 7.5, y + 8)]), at([(x - 7.5, y + 8), (x - 5.5, y), (x - 7.5, y - 7)])], BONE, BONE2, 4, 0.8, (0.9, 2.8))
    s.line(at([(-18, 2), (18, -1)]), 11, 8.5, 11)
    for x, y in ((-20, -2), (-19, 6), (20, -5), (20, 3)):
        dot(s, *at([(x, y)])[0], 6.4, INK)
    s.line(at([(-18, 2), (18, -1)]), 6.4, 4.6, 6.4, ink=BONE)
    for x, y in ((-20, -2), (-19, 6), (20, -5), (20, 3)):
        dot(s, *at([(x, y)])[0], 4.3, BONE)
    s.form([at([(-12, 352), (0, 346), (12, 352)]), at([(12, 352), (24, 380), (22, 398)]), at([(22, 398), (0, 404), (-22, 398)]), at([(-22, 398), (-24, 380), (-12, 352)])], BONE2, "7d7068", 5, 0, (1, 3))
    for x, end in ((-38, 432), (38, 430), (-20, 446), (20, 444), (0, LONG)):  # ribs, spread like a rake that means it
        p = at([(x * 0.2, 356), (x * 0.75, 376), (x * 1.05, 404), (x, end)])
        s.line(p, 9, 12, 12, 4.5)
        s.line(p, 5.2, 8, 8, 1.8, ink=BONE)
        s.line(at([(x * 0.75 + 2.5, 380), (x * 1.05 + 3, 404), (x + 1.5, end - 12)]), 0.6, 2.6, 0.6, ink=BONE2)
    for y in (384, 390, 412):
        half = 34 if y < 400 else 40
        s.line(at([(-half - 4, y - 2), (0, y + 5), (half + 4, y - 3)]), 4.6, 4.6, 4.6)
        s.line(at([(-half - 4, y - 2), (0, y + 5), (half + 4, y - 3)]), 2.4, 2.4, 2.4, ink="a5824e")
    s.line(at([(36, 390), (48, 400), (46, 414)]), 2.6, 0.8)


@tool
def soup_ladle(s, at):
    pewter, dark = "9297a2", "5c6170"
    hook = at([(-20, 8), (-22, -10), (-8, -22), (4, -14), (3, 6)])
    s.line(hook, 6, 11, 12, 12, 13)
    s.rod(at([(2, 0), (0, LONG * 0.5), (-2, LONG - 58)]), (8, 9, 13), pewter, dark, 4, 1.2, (0.9, 3.2))
    s.line(hook, 2.5, 6.5, 7, 7, 8.5, ink=pewter)
    low = lambda pts: at([(x, y + LONG) for x, y in pts])
    s.form([low([(-46, -58), (0, -72), (48, -60)]), low([(48, -60), (2, -46), (-46, -58)])], "4a4e5c", None, 0, 0, (1.2, 2.4))
    c = s.form([low([(-46, -58), (0, -47), (48, -60)]), low([(48, -60), (46, -26), (24, -4), (0, 0)]), low([(0, 0), (-26, -4), (-46, -28), (-46, -58)])], pewter, dark, 13, 2.4, (1.2, 4.6))
    for pts in ([(-28, -40), (-20, -30), (-26, -20)], [(10, -30), (22, -24), (18, -12)]):
        s.line(low(pts), 0.6, 3.0, 0.6, clip=c)
    s.line(low([(-36, -44), (-34, -24)]), 0.8, 4, 0.8, ink="c9ced4", clip=c)
    s.line(low([(30, -58), (34, -36), (32, -20)]), 3.4, 5.4, 0.8, ink="7f8a4e", clip=c)  # soup


@tool
def dinner_fork(s, at):
    silver, dark = "a5a9b4", "666b7b"
    s.form([at([(-9, 6), (-13, 24), (-6, 70), (-4, 296)]), at([(-4, 296), (4, 296)]), at([(4, 296), (6, 70), (13, 24), (9, 6)]), at([(9, 6), (0, -8), (-9, 6)])], silver, dark, 5, 1.4, (1, 3.6))
    s.form([at([(-5, 14), (0, 8), (5, 14)]), at([(5, 14), (3, 44), (0, 56)]), at([(0, 56), (-3, 44), (-5, 14)])], silver, dark, 3, 0, (0.7, 1.6))
    y = LONG
    top = y - 104
    tines = [at([(-5, 288), (-9, 304), (-27, 322), (-29, top)]), at([(-29, top), (-28, y - 10), (-24, y)]), at([(-24, y), (-20, y - 10), (-18, top)]), at([(-18, top), (-15, top - 7), (-12, top)]), at([(-12, top), (-11, y - 6), (-8, y + 2)]), at([(-8, y + 2), (-4, y - 8), (-3, top)]), at([(-3, top), (0, top - 7), (3, top)]),
             at([(3, top), (4, y - 8), (8, y + 1)]), at([(8, y + 1), (12, y - 9), (12, top)]), at([(12, top), (15, top - 7), (18, top)]), at([(18, top), (19, y - 52), (25, y - 40)]), at([(25, y - 40), (24, y - 14), (31, y - 6)]), at([(31, y - 6), (34, y - 18), (34, y - 44)]), at([(34, y - 44), (29, y - 58), (29, top)]), at([(29, top), (27, 322), (9, 304), (5, 288)]), at([(5, 288), (-5, 288)])]
    c = s.form(tines, silver, dark, 5, 1.4, (1, 3.4), skip=(15,))
    s.line(at([(-22, 334), (-23.5, y - 20)]), 0.8, 3.0, 0.6, ink="d8dbe0", clip=c)


@tool
def plain_truth(s, at):
    y = LONG
    c = poly(s, at([(-11, -8), (10, -10), (14, 70), (17, 250), (22, y - 40), (16, y - 14), (10, y - 30), (4, y), (-3, y - 24), (-10, y - 6), (-15, y - 34), (-21, y - 20), (-19, 250), (-14, 70)]), "9a7750", "654a34", 7, 1.8, (1.1, 4.0))
    for pts in ([(-6, 6), (-4, 120), (-8, 260), (-9, y - 50)], [(4, 30), (7, 150), (5, 300), (8, y - 60)], [(-14, 180), (-12, 260), (-15, 340)], [(12, 200), (13, 290), (16, 380)]):
        s.line(at(pts), 0.6, 1.8, 0.6, ink="5b4230", clip=c)
    for q in ((0, 210), (3, 356)):
        blob(s, *at([q])[0], 5, 9, "6b4c34", "4a3326", 2, 0, (0.8, 1.8), 0)
    s.line(at([(-6, y - 86), (3, y - 88)]), 1.6, 1.6)
    s.line(at([(2, y - 88), (30, y - 98), (34, y - 90)]), 5.4, 5, 4)
    s.line(at([(2, y - 88), (30, y - 98), (34, y - 90)]), 2.6, 2.4, 1.6, ink="8d8696")


@tool
def parasol(s, at):
    """Half open, as he carries it: two rows of lace."""
    y = LONG
    hook = at([(0, 30), (0, -6), (-8, -22), (-22, -20), (-26, -4)])
    s.line(hook, 13, 13, 13, 13, 12)
    s.line(hook, 7.6, 7.6, 7.6, 7.6, 6.6, ink="7a4630")
    s.line(at([(0, 24), (0, 240)]), 11, 11)
    s.line(at([(0, 24), (0, 240)]), 6, 6, ink="7a4630")
    s.line(at([(-7, 40), (7, 40)]), 7, 7)
    s.line(at([(-6, 40), (6, 40)]), 3.4, 3.4, ink=BRASS)
    s.line(at([(0, y - 30), (0, y + 4)]), 9, 3)
    s.line(at([(0, y - 28), (0, y)]), 4, 1.4, ink="8d8696")
    hem = [(-62, 236), (-44, 218), (-31, 230), (-16, 212), (0, 226), (16, 212), (31, 230), (45, 218), (62, 236)]
    c = s.form([at([(-5, y - 22), (-30, 340), (-62, 236)])] + [at([a, ((a[0] + b[0]) / 2, min(a[1], b[1]) - 1), b]) for a, b in zip(hem, hem[1:])] + [at([(62, 236), (31, 340), (5, y - 22)]), at([(5, y - 22), (0, y - 18), (-5, y - 22)])], "4a3c62", "2c2140", 15, 2, (1.2, 4.6))
    for x in (-31, 0, 31):
        s.line(at([(x, 226), (x * 0.62, 320), (x * 0.05, y - 26)]), 1.4, 2.4, 0.8, clip=c)
    s.line(at([(-47, 250), (-28, 330), (-10, 392)]), 0.6, 3.6, 0.6, ink="7b6a94", clip=c)
    row = [(-37, 322), (-24, 308), (-12, 318), (0, 306), (12, 318), (24, 308), (37, 322)]
    s.line(at(row), *[9.5] * 7, clip=c)
    s.line(at(row), *[6] * 7, ink="b3a0c8", clip=c)
    frill = [(-64, 243)] + [(x, v - 3) for x, v in hem[1:-1]] + [(64, 243)]
    s.line(at(frill), 5, *[17] * 7, 5)
    s.line(at(frill), 1, *[12] * 7, 1, ink="c9b8d8")
    for x, v in hem[1:-1]:
        s.line(at([(x, v + 2), (x, v - 7)]), 1.0, 1.8, 0.6)


# ---------------------------------------------------------------- saving
LIKE = dict.fromkeys(("gardener_smock", "groom_tails", "cook_apron", "old_livery"), "merchant")


def silhouette(image):
    """Flat grey-mauve with a hint of paper: enough to guess by, and no more."""
    alpha = image.getchannel("A")
    out = Image.new("RGBA", image.size, rgb("5a5068") + (255,))
    out.putalpha(alpha)
    return out


def save(name):
    s = PICTURES[name]()
    img = s.img.copy()
    img.putalpha(s.seen)
    img = img.convert("RGBa").resize((W * 2, H * 2), Image.LANCZOS).convert("RGBA")
    box = img.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
    box = (box[0] // 2 * 2, box[1] // 2 * 2, (box[2] + 1) // 2 * 2, (box[3] + 1) // 2 * 2)
    like = LIKE.get(name.replace("_back", ""))
    if like:  # cut out exactly as another coat, whatever lies outside is lost
        x, y, w, h = json.loads((OUT / "x_places.json").read_text())[like + ("_back" if name.endswith("_back") else "")]
        if box[0] < x * 2 or box[1] < y * 2 or box[2] > (x + w) * 2 or box[3] > (y + h) * 2:
            print("WARNING", name, "reaches out of the picture:", box, (x * 2, y * 2, (x + w) * 2, (y + h) * 2))
        box = (x * 2, y * 2, (x + w) * 2, (y + h) * 2)
    img = img.crop(box)
    img.save(OUT / f"x_{name}.png", optimize=True)
    if not name.endswith("_back") and not name.startswith("doll"):
        silhouette(img).save(OUT / f"x_{name}_dark.png", optimize=True)
    return name, [v // 2 for v in (box[0], box[1], box[2] - box[0], box[3] - box[1])]


if __name__ == "__main__":
    places = OUT / "x_places.json"
    with Pool(4) as pool:
        new = dict(pool.map(save, sys.argv[1:] or PICTURES, 1))
    known = {**(json.loads(places.read_text()) if places.exists() else {}), **new}
    places.write_text("{\n" + ",\n".join(f'"{name}": {json.dumps(known[name])}' for name in sorted(known)) + "\n}\n")
