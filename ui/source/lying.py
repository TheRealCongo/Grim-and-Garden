"""The undertaker on the losing screen in whatever he had on: python ui/source/lying.py [names].

The pictures `lying` and `lying_awake` stay as they are, and are what he looks like in his own clothes. This cuts them into
layers, paints what was hidden (the board under his hair and coat, his hip, the toes under the hat), and draws every other
hat and coat on top in the same pose. Everything is measured as on `lying`, 740 x 300, and lands in ui/pictures/ as
z_<name>.png; z_places.json says where it belongs. From the back to the front:
z_body, z_tuft (only without a hat on his head), [z_<coat>], z_head, [z_awake], z_hands, [z_<hat>].
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from doll import BONE, BONE2, BRAID, BRASS, BRASS2, CLARET, CLARET2, CUTS, SOUP, STAIN, blob, dot, leaf, packet, poly, rose, splash, stitches, tin
from nib import INK, Sheet, place, spline
from undertaker import HAIR, HAIR2, HAT2, SHIRT, SHIRT2, oval

OUT = Path(__file__).resolve().parent.parent / "pictures"
W, H, SHIFT = 860, 420, (100, 110)  # the sheet the new pieces are drawn on, and where the corner of `lying` is on it
BOARD_BACK = 85  # so far to the right the board looks the same, and is not covered


def old(name="lying"):
    return np.asarray(Image.open(OUT / f"{name}.png").convert("RGBA")).astype(np.float32)


def area(*polys, smooth=False, soft=0.0):
    """What lies inside these outlines, 0 to 1, on the pixels of `lying`."""
    m = Image.new("L", (1480 * 3, 600 * 3), 0)
    for q in polys:
        ImageDraw.Draw(m).polygon([(x * 6, y * 6) for x, y in (spline(q + [q[0]]) if smooth else q)], fill=255)
    m = m.resize((1480, 600), Image.BOX)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(soft)) if soft else m).astype(np.float32) / 255


def grown(m, by):
    """by > 0: wider by so many pixels, by < 0: narrower."""
    f = ImageFilter.MaxFilter if by > 0 else ImageFilter.MinFilter
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(f(abs(by) * 2 + 1))).astype(np.float32) / 255


def joined(m, x, y):
    """Only what hangs together with this point."""
    i = Image.fromarray((m > 0.5).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(i, (int(x * 2), int(y * 2)), 128)
    return (np.asarray(i) == 128).astype(np.float32)


def softened(m, by=0.7):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(by))).astype(np.float32) / 255


# ---------------------------------------------------------------- cutting up what is there
BROW, UP = (106, 165), 26.0  # the middle of where a hat sits, and how far his crown points up from the left


def over_the_brow(x, y):
    """How far beyond the brim, and how far to the side (his left is up)."""
    a = math.radians(UP)
    dx, dy = x - BROW[0], y - BROW[1]
    return -dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) - dy * math.cos(a)


def masks():
    p = old()
    light = p[..., :3].mean(2)
    seen = p[..., 3] / 255
    dark = ((light < 78) & (seen > 0.2)).astype(np.float32)
    pale = ((p[..., 0] > 140) & (p[..., 2] > 118) & (seen > 0.5)).astype(np.float32)
    hand = area([(250, 150), (304, 150), (304, 199), (292, 193.4), (285, 192.6), (280, 194.4), (270, 199), (246, 188)])
    hand = joined(grown(grown(grown(pale * hand, 3), -6), 3) * hand, 285, 188)  # skin only: the ink round it is drawn anew, his sleeve was mixed into it
    round_head = area([(20, 90), (205, 90), (203, 172), (192, 184), (192, 194), (184, 207), (170, 215), (166, 217), (173, 226), (171, 240), (150, 252), (60, 252.6), (57, 247), (66, 241), (56, 239), (20, 238)])
    hair = joined(dark * round_head, 100, 200)
    face = area([(106, 170), (112, 150), (125, 144), (148, 146), (170, 160), (190, 180), (193, 192), (186, 205), (168, 215.5), (146, 219), (146, 230), (136, 236), (122, 236), (118, 220)])
    head = np.maximum(grown(grown(hair, 4), -4), face * (light > 0)) * round_head * (seen > 0)
    y, x = np.mgrid[0:600, 0:1480] / 2.0
    beyond, aside = over_the_brow(x, y)
    # how the hair ends where a hat holds it down: in points
    edge = 2 + 7 * np.abs(((aside / 13.0) % 1.0) * 2 - 1) + np.clip(np.abs(aside) - 54, 0, 30) * 1.6
    behind = area([(0, 60), (160, 60), (160, 255), (36, 255), (0, 240)])
    tuft = (beyond > edge) * np.maximum(head, behind * (y < 254.6)) * (seen > 0)
    coat = area([(171, 224), (171, 219), (196, 204), (203, 200), (214, 200), (238, 193), (252, 191), (236, 187), (214, 185.6), (201, 191), (192, 193.4), (190, 190), (203, 178), (222, 175), (250, 176), (300, 180), (330, 183), (359, 191.4), (359, 195), (346, 194.4), (320, 197),
                 (341, 212), (355, 236), (383, 230), (392, 238), (418, 246), (398, 254), (399, 288), (361, 297), (330, 275), (322, 254.4), (300, 254), (200, 251), (180, 240)])
    hat = area([(570, 20), (720, 20), (720, 175), (657, 170), (655.6, 168.4), (643.4, 168.0), (637.6, 166.6), (620, 165.4), (570, 160)])
    shirt = area([(194, 186), (262, 170), (262, 200), (200, 206), (194, 206)])
    toes = area([(612, 140), (664, 140), (660, 173), (612, 171)])
    hip = area([(300, 182), (352, 190), (355, 236), (300, 246)])
    coat = np.clip(coat + shirt + hip + grown(hand, 6), 0, 1)
    return p, dict(hand=hand, head=head * (1 - tuft), tuft=tuft, coat=coat * (1 - head), hat=np.clip(hat + toes, 0, 1) * (seen > 0))


def cut(p, m):
    q = p.copy()
    q[..., 3] *= np.clip(m, 0, 1)
    return q


def onto(under, over):
    a = over[..., 3:] / 255
    b = under[..., 3:] / 255
    all_ = a + b * (1 - a)
    q = np.zeros_like(under)
    q[..., :3] = (over[..., :3] * a + under[..., :3] * b * (1 - a)) / np.maximum(all_, 1e-6)
    q[..., 3:] = all_ * 255
    return q


def sheet(seed, light=(-0.3, -0.95), rim="ead9b4"):
    return Sheet(W, H, light, rim, seed, SHIFT)


def drawn(s, dull=True):
    img = s.img.copy()
    img.putalpha(s.seen)
    p = np.asarray(img.convert("RGBa").resize((W * 2, H * 2), Image.LANCZOS).convert("RGBA")).astype(np.float32)
    return toned(p) if dull else p


def at_home(p):
    """From the large sheet to the pixels of `lying`."""
    return p[SHIFT[1] * 2:SHIFT[1] * 2 + 600, SHIFT[0] * 2:SHIFT[0] * 2 + 1480]


def toned(p):
    """As dull as the picture it lies on: less blue in what is cool."""
    q = p.copy()
    mean = (q[..., 0] + q[..., 1]) / 2
    q[..., 2] -= 0.25 * np.maximum(q[..., 2] - 0.92 * mean, 0) * np.clip(mean / 60, 0, 1)
    q[..., :3] *= 0.95
    return q


def plank(p, gone):
    """The board without anybody on it: what can be seen of it, repeated where he lies."""
    light = p[..., :3].mean(2)
    lines = []
    for y0, y1 in ((250, 259), (266, 275)):
        known = []
        for x in range(90, 1340, 6):
            column = light[y0 * 2:y1 * 2, x] + (255 - p[y0 * 2:y1 * 2, x, 3])
            if gone[y0 * 2 - 4:y1 * 2 + 2, x].max() == 0 and column.min() < 90:
                known.append((x, y0 * 2 + float(np.average(np.arange(len(column)), weights=np.clip(100 - column, 0, None) + 1e-3))))
        xs, ys = zip(*known)
        lines.append(np.interp(np.arange(1480), xs, ys))
    out = np.zeros_like(p)
    y = np.arange(600)
    for x in range(78, 860):
        k = (x - 78) % 560
        source = 900 + (k if k < 280 else 559 - k)
        top, low = lines[0][x], lines[1][x]
        t0, l0 = lines[0][source], lines[1][source]
        k = (top - y) % 32
        above = t0 - 5 - np.where(k < 16, k, 32 - k)  # nothing but wood is to be seen so far above the front edge
        row = np.where(y > low, y - low + l0, np.where(y > top, t0 + (y - top) * (l0 - t0) / (low - top), above))
        row = np.clip(row, 0, 599)
        i = np.floor(row).astype(int)
        f = (row - i)[:, None]
        out[:, x] = p[i, source] * (1 - f) + p[np.minimum(i + 1, 599), source] * f
    return cut(out, area([(38, 253), (120, 211), (430, 211), (430, 290), (39, 290)]))


def under_it(p, m):
    """What his hair, coat and hat had been hiding."""
    gone = np.maximum(grown(np.clip(m["tuft"] + m["coat"] + m["hat"], 0, 1), 3), m["head"])
    out = plank(p, grown(gone, 2))
    s = sheet(11)
    s.line([(38, 254), (66, 239.5), (122, 210)], 2.0, 2.2, 2.0)
    s.form([[(196, 193), (222, 181), (262, 183), (318, 188)], [(318, 188), (322, 232)], [(322, 232), (260, 244), (196, 236), (176, 222)], [(176, 222), (196, 193)]], "e9e0c7", "b8aeb2", 9, 0, (1, 2.4))  # a shirt, for coats that stand open
    c = s.form([[(300, 187), (330, 188.6), (362, 195.4)], [(362, 195.4), (362, 230)], [(362, 230), (350, 236), (324, 243), (300, 244)], [(300, 244), (294, 216), (300, 187)]], "7c7e88", "55515b", 7, 1.2, (1.0, 2.6), skip=(1,))
    for k in range(5):
        s.line([(303, 206 + k * 6.6), (330, 207 + k * 5.9), (362, 208.4 + k * 5.1)], 1.5, 1.6, 1.8, ink="4a424d", clip=c)
    s.form([[(192, 196), (199, 193), (206, 194.6)], [(206, 194.6), (206, 200.4)], [(206, 200.4), (199, 206), (195, 203)], [(195, 203), (192, 196)]], "3b2a37", "2a1c28", 3, 0, (1.0, 2.0))  # his tie
    s.form([[(206, 194.6), (222, 189.6), (244, 188), (258, 190)], [(258, 190), (238, 194), (222, 198), (206, 200.4)], [(206, 200.4), (206, 194.6)]], "3b2a37", "2a1c28", 4, 0, (1.0, 2.0))
    for x0, x2, top in ((620, 637.6, 150), (641, 657.8, 152.6)):  # his toes
        mid, y = (x0 + x2) / 2 + 1, 176
        c = s.form([[(x0 - 0.4, y), (x0 + 0.6, y - 10), (x0 + 3.4, top + 5.4), (mid, top), (x2 - 2.4, top + 4), (x2, y - 11), (x2 + 0.4, y)], [(x2 + 0.4, y), (x0 - 0.4, y)]], "724d35", None, 0, 1.0, (1.6, 2.8), skip=(1,))
        s.line([(x2 - 4.2, y + 1), (x2 - 4.6, y - 10), (x2 - 6.2, top + 6), (mid - 1, top + 2)], 1.8, 1.7, 1.4, 0.4, clip=c)
    out = onto(out, at_home(drawn(s, False)))
    out = onto(out, cut(p, 1 - np.where(softened(gone, 5) * area([(340, 188), (380, 194), (380, 240), (340, 240)]) > 0, softened(gone, 4), gone)))
    s = sheet(12)  # the underside of his leg, where the coat has been
    s.line([(342, 238.4), (356, 236), (370, 233), (388, 230)], 2.0, 2.8, 2.8, 2.4)
    return onto(out, at_home(drawn(s, False)))


def folded(p, m):
    """His hands, with a line of ink round them."""
    ink = np.zeros_like(p)
    ink[..., :3] = (44, 27, 37)
    ink[..., 3] = 255 * softened(grown(m["hand"], 4), 0.9)
    return onto(ink, cut(p, softened(m["hand"], 0.6)))


# ---------------------------------------------------------------- coats
# He lies on his back, head to the left: what is his right hand side on the paper doll is towards us here.
LEGS = [(316, 196), (345, 193), (412, 199.5), (597, 189), (599, 216), (609, 214), (613, 238), (540, 232), (480, 228), (430, 229.6), (388, 229), (370, 231.6), (356, 234.4), (345, 220)]
OPEN = [(168, 217), (198, 205), (214, 200), (238, 194), (257, 190.4), (236, 187), (214, 187), (201, 191), (188, 195)]  # where the shirt shows
CHEST = [(195, 193), (204, 184.4), (216, 180.4), (250, 180.6), (300, 184), (330, 187.6), (358, 194.6)]
BACK = [(303, 246), (250, 247), (200, 243), (184, 236), (171, 222)]
NECK = [(171, 222), (182, 208), (195, 193)]
SLIT = [(358, 194.6), (338, 195), (316, 197)]
WAIST = (303, 246)

# from the button on: the front edge, the hem, and back along the side that hangs over the board; then what shows of the far side
CUT_AS = {
    "tails": ([SLIT, [(316, 197), (334, 207), (348, 228), (358, 252), (366, 285)], [(366, 285), (361, 291)], [(361, 291), (350, 281), (337, 270), (327, 254), WAIST]],
              [[(350, 226), (384, 226)], [(384, 226), (392, 240), (411, 246)], [(411, 246), (395, 253)], [(395, 253), (397, 271), (385, 286)], [(385, 286), (380, 282), (360, 288)], [(360, 288), (350, 226)]]),
    "long": ([SLIT, [(316, 197), (340, 210), (380, 219), (440, 223), (496, 224)], [(496, 224), (506, 240), (509, 262), (505, 285)], [(505, 285), (489, 279), (474, 284)], [(474, 284), (452, 277), (430, 283)], [(430, 283), (404, 275), (378, 282)], [(378, 282), (348, 275), (327, 256), WAIST]],
             [[(480, 226), (534, 228)], [(534, 228), (541, 238), (537, 248)], [(537, 248), (520, 244), (500, 250)], [(500, 250), (480, 226)]]),
    "coach": ([SLIT, [(316, 197), (346, 212), (392, 222), (446, 226), (512, 226)], [(512, 226), (520, 246), (518, 272), (522, 287)], [(522, 287), (500, 281), (480, 287), (460, 281)], [(460, 281), (430, 287), (402, 279), (376, 284)], [(376, 284), (346, 274), (327, 256), WAIST]],
              [[(500, 226), (548, 228)], [(548, 228), (556, 240), (551, 250)], [(551, 250), (530, 246), (505, 250)], [(505, 250), (500, 226)]]),
    "bell": ([[(358, 194.6), (400, 191), (440, 191), (480, 195)], [(480, 195), (490, 212), (489, 236), (495, 262), (491, 286)], [(491, 286), (474, 279), (456, 285)], [(456, 285), (434, 278), (412, 285)], [(412, 285), (390, 277), (366, 283)], [(366, 283), (342, 274), (326, 256), WAIST]], None),
    "peel": ([SLIT, [(316, 197), (352, 210), (392, 214), (436, 206)], [(436, 206), (414, 226), (378, 233)], [(378, 233), (404, 246), (410, 268), (396, 291)], [(396, 291), (388, 272), (360, 256)], [(360, 256), (362, 274), (344, 292)], [(344, 292), (342, 272), (324, 254), WAIST]],
             [[(384, 230), (430, 232)], [(430, 232), (450, 240), (470, 236)], [(470, 236), (452, 252), (404, 250)], [(404, 250), (384, 230)]]),
    "rags": ([[(358, 194.6), (400, 194), (440, 193), (520, 189), (586, 185)], [(586, 185), (603, 190), (592, 200)], [(592, 200), (611, 209), (594, 215)], [(594, 215), (616, 228), (598, 231)], [(598, 231), (604, 241), (580, 240)], [(580, 240), (520, 236), (450, 237), (380, 243), WAIST]], None),
    "uneven": ([SLIT, [(316, 197), (333, 207), (347, 226), (356, 248)], [(356, 248), (352, 262), (356, 272)], [(356, 272), (344, 268), (334, 274)], [(334, 274), (326, 256), WAIST]],
               [[(350, 226), (424, 222)], [(424, 222), (436, 256), (440, 287)], [(440, 287), (420, 281), (400, 289), (374, 282)], [(374, 282), (364, 262), (350, 226)]]),
    "swallow": ([[(330, 187.6), (320, 192), (314, 206), (320, 240)], [(320, 240), (360, 246), (400, 262), (428, 291)], [(428, 291), (382, 281), (340, 264), WAIST]],
                [[(350, 226), (410, 226), (478, 247)], [(478, 247), (420, 253), (370, 251)], [(370, 251), (350, 226)]]),
    "cutaway": ([SLIT, [(316, 197), (344, 212), (392, 230), (448, 238)], [(448, 238), (470, 248), (470, 270), (452, 284)], [(452, 284), (418, 277), (388, 284), (350, 276)], [(350, 276), (327, 256), WAIST]],
                [[(430, 230), (492, 230)], [(492, 230), (504, 240), (494, 251)], [(494, 251), (460, 250)], [(460, 250), (430, 230)]]),
    "short": ([[(330, 187.6), (337, 200), (336, 224), (330, 248)], [(330, 248), WAIST]], None),
}
ARM = [[(187, 232), (188.4, 223.4), (196, 219.6), (206, 219.8), (240, 223.4), (275, 227)], [(275, 227), (278, 214), (278.6, 201.6)], [(278.6, 201.6), (290, 200.4), (303.4, 203)], [(303.4, 203), (305, 220), (302, 250.6)], [(302, 250.6), (250, 249.6), (206, 246), (192, 241), (187, 232)]]


def shadow(s, pts, alpha=0.4):
    s.lay(s.mask(spline(pts + [pts[0]])), "3a2430", alpha, False)


def erase(s, m):
    s.seen = ImageChops.subtract(s.seen, m)


class Lying:
    """How one coat differs: what goes under it, on the body, over the lapels, on the arm, and beside him."""
    def __init__(self, under=None, body=None, top=None, arm=None, wrist=True, after=None, wide=0):
        self.under, self.body, self.top, self.arm, self.wrist, self.after, self.wide = under, body, top, arm, wrist, after, wide


def coat(s, name):
    cut, does = CUTS[name], HOW[name]
    near, far = CUT_AS[cut.tails]
    low = max(q[1] for side in near for q in side)
    if low > 262:  # what hangs over the board throws a shadow on it
        x0, x1 = min(q[0] for side in near for q in side if q[1] > 262), max(q[0] for side in near for q in side if q[1] > 250)
        m = s.mask(spline([(x0 - 8, 252), (x1 + 6, 252), (x1 + 8, 269.6), (x0 - 2, 269.6), (x0 - 8, 252)]))
        s.lay(ImageChops.multiply(m, s.mask([(0, 252), (740, 252), (740, 269.6), (0, 269.6)])), "3a2430", 0.35, False)
    if far:
        s.form(far, cut.dark, None, 0, 1.0, (1.2, 3.4))
        x = [q[0] for q in far[0]]
        mid = (sum(q[0] for q in far[1]) / len(far[1]) + sum(x) / 2) / 2
        s.line([(mid - 12, 240), (mid - 2, 254), (mid + 1, 268)] if low > 262 and max(q[1] for side in far for q in side) > 262 else [(mid - 8, 240), (mid + 8, 243)], 0.5, 2.0, 0.4)
        erase(s, s.mask(LEGS))
    if does.under:
        does.under(s, cut)
    chest = [q for q in CHEST if q[0] <= near[0][0][0]]
    body = s.form([chest] + near + [BACK, NECK], cut.color, cut.dark, 9, 1.8, (1.2, 4.2), more=[[(303, 200), (311, 226), (324, 262), (300, 262)]])
    if name not in ("shroud", "cook_apron", "dress_uniform", "pumpkin_husk"):
        for pts, w in ((((310, 200), (326, 222), (340, 256)), (2.6, 1.6, 0.3)), (((306, 236), (322, 246), (334, 262)), (2.0, 1.2, 0.3))):
            s.line(pts, *w, clip=body)
    if does.body:
        does.body(s, body, cut)
    if cut.shirt or name in ("groom_tails", "old_livery"):
        erase(s, s.mask(spline(OPEN + [OPEN[0]])))
    if cut.lapel:
        s.form([[(194, 193.6), (204, 184.6), (215, 180.2)], [(215, 180.2), (220, 185)], [(220, 185), (227, 180.2)], [(227, 180.2), (242, 184.6), (257, 190.4)], [(257, 190.4), (234, 187), (212, 187.4), (200, 191.4)], [(200, 191.4), (194, 193.6)]], cut.lapel, cut.dark, 3, 0.8, (1.0, 2.6))
        s.form([[(170, 219), (184, 211), (198, 205), (214, 200), (238, 194), (257, 190.4)], [(257, 190.4), (238, 201), (211, 214)], [(211, 214), (205, 207)], [(205, 207), (200, 217)], [(200, 217), (186, 220), (173, 226)], [(173, 226), (170, 219)]], cut.lapel, cut.dark, 4, 0.8, (1.0, 2.8))
    if does.top:
        does.top(s, body, cut)
    w = does.wide
    a = s.form([[(x, y - (w if 200 < x < 270 else 0)) for x, y in ARM[0]]] + ARM[1:], cut.color, cut.dark, 7, 1.6, (1.2, 4.0))
    s.line([(276, 226.6), (281, 230), (284, 236)], 1.8, 1.6, 0.3)
    s.line([(277, 226), (283, 227.6), (288, 231)], 1.6, 1.2, 0.3)
    if does.arm:
        does.arm(s, a, cut)
    if does.wrist is True:
        s.form([[(279.6, 202), (279, 195)], [(279, 195), (288, 192.4), (297.6, 195.6)], [(297.6, 195.6), (298.4, 203)], [(298.4, 203), (288, 200.6), (279.6, 202)]], SHIRT, SHIRT2, 3, 0, (0.9, 2.2))
        if cut.button:
            dot(s, 298, 208, 2.1, cut.button)
    if does.after:
        does.after(s, cut)


def husk_ribs(s, body, cut):
    for pts in ([(196, 189), (250, 186), (316, 189.6), (352, 194)], [(180, 212), (240, 203), (310, 205), (356, 216), (420, 212)], [(178, 222), (240, 216), (306, 217), (346, 232), (392, 252), (398, 284)], [(306, 230), (334, 246), (352, 262), (348, 286)]):
        s.line(pts, 1.0, 3.0, 2.4, 0.6, ink="7c3f24", clip=body)
        s.line([(x, y - 3) for x, y in pts], 0.4, 2.0, 0.4, ink="d98a4a", clip=body)
    for x, y, r in ((372, 222, 3.4), (322, 214, 3), (392, 262, 3)):
        dot(s, x, y, r, "6b3a2a", body)


def husk_top(s, body, cut):
    s.line([(172, 221), (200, 206), (232, 197), (257, 191)], 1.2, 3.0, 1.4)
    s.line([(196, 192), (222, 186), (257, 190)], 1.0, 2.4, 1.0)
    dot(s, 258, 191, 3, cut.button)
    for x, y, t, k in ((212, 186, -38, 0.9), (206, 188, -72, 0.86), (199, 213, -118, 0.92), (190, 222, -146, 0.86)):  # the stalk, for a collar
        at = place(x, y, k, t)
        s.form([at([(-10, 6), (-8, -10), (1, -30)]), at([(1, -30), (8, -10), (11, 6)]), at([(11, 6), (0, 10), (-10, 6)])], "6f7a3c", "454d2a", 5, 1.2, (0.9, 3.2))
        s.line(at([(0, 4), (0, -16)]), 1.8, 0.4)


def husk_arm(s, arm, cut):
    for pts in ([(192, 230), (232, 232), (272, 237), (296, 240)], [(287, 238), (287, 220), (287, 204)], [(296, 240), (297, 220), (296, 204)]):
        s.line(pts, 0.8, 2.6, 0.8, ink="7c3f24", clip=arm)


def husk_after(s, cut):
    for x, y, t in ((492, 243, 10), (508, 249, -24), (527, 244, 40), (541, 250, 6), (424, 263, 70)):  # pips
        blob(s, x, y, 6.4, 3.6, "e6d9b4", "b09a78", 2, t, (0.9, 2.0))


def belt(s, body, color, dark, w=8.0):
    s.form([[(310 - w / 2, 184.6), (308 - w / 2, 214), (306 - w / 2, 247)], [(306 - w / 2, 247), (306 + w / 2, 248)], [(306 + w / 2, 248), (309 + w / 2, 214), (311 + w / 2, 185.6)], [(311 + w / 2, 185.6), (310 - w / 2, 184.6)]], color, dark, 3, 0.8, (1.0, 2.6), clip=body)


def pocket(s, x, y, turn, k=1.0, mark=0, color="8b5a80", fallen=False):
    """Its mouth towards his head."""
    if not fallen:
        q = place(x, y, k, turn)
        packet(s, *q([(1, -13)])[0], turn + 7, color, mark)
    at = place(x, y, k, turn)
    s.form([at([(-14, -5), (0, -3), (14, -6)]), at([(14, -6), (13, 14)]), at([(13, 14), (0, 18), (-13, 15)]), at([(-13, 15), (-14, -5)])], "8a8754", "55553a", 4, 0.8, (0.9, 2.8))
    stitches(s, at([(-11, 12), (0, 14), (10, 11)]), None, 6, 1.4, "3d3d2a", 1.1)


def merchant_body(s, body, cut):
    belt(s, body, "4e3428", "2e1d1a", 9)
    poly(s, [(304, 191), (316, 191.6), (315, 203), (303, 202)], BRASS, BRASS2, 3, 0.8, (0.9, 2.2))
    for pts in ([(400, 224), (404, 252), (402, 276)], [(476, 226), (482, 254), (476, 282)]):
        s.line(pts, 0.5, 2.0, 0.6, clip=body)
    pocket(s, 368, 240, -80, 0.96, 2, "c07a35")
    pocket(s, 446, 250, -84, 0.96, 0, "8b5a80")


def merchant_top(s, body, cut):
    pocket(s, 254, 212, -86, 0.72, 1, "a04526")


def keys(s, x, y):
    blob(s, x, y, 7, 7, "4e3428", None, 0, 0, (1.6, 2.4), 0)
    dot(s, x, y, 3.4, "8a8754")
    for a in (-22, 2, 24):
        at = place(x, y + 6, 0.9, a)
        for w, ink in ((3.6, INK), (1.8, BRASS)):
            s.line(at([(0, 0), (0, 22)]), w, w, ink=ink)
            s.line(at([(0, 21), (6, 21)]), w, w, ink=ink)
            s.line(at([(0, 15), (5, 15)]), w * 0.8, w * 0.8, ink=ink)


def merchant_after(s, cut):
    keys(s, 316, 257)
    packet(s, 566, 246, -98, "a04526", 1)  # one has fallen out
    for x, y in ((584, 247), (592, 250), (597, 245), (606, 249)):
        blob(s, x, y, 2.6, 2, "5d4636", None, 0, 0, (0.6, 1.2), 0)
    s.line([(603, 249), (604, 240), (601, 231)], 3.0, 2.4, 1.4)  # and one seed has not lost any time
    s.line([(603, 249), (604, 240), (601, 231)], 1.4, 1.0, 0.6, ink="93a04c")
    for x, y, t in ((595, 229, 28), (608, 227, -32)):
        blob(s, x, y, 7, 3.6, "a3b058", "5f6e38", 2, t, (0.9, 2.2))


def patch(s, whole, pts, color, look=None):
    q = ImageChops.multiply(s.mask(pts), whole)
    s.lay(q, color)
    if look == "stripes":
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        for k in range(16):
            s.line([(x0 - 20, y0 + k * 8), (x0 + 110, y0 + k * 8 - 26)], 1.3, 1.3, ink="4a3a55", clip=q)
    elif look == "lines":
        x0 = min(p[0] for p in pts)
        for k in range(16):
            s.line([(x0 + k * 7, 160), (x0 + 3 + k * 7, 300)], 1.3, 1.3, ink="5b4433", clip=q)
    elif look == "flowers":  # somebody's curtain
        for k, (x, y) in enumerate(((318, 210), (332, 224), (312, 232), (330, 244), (346, 236), (318, 250), (343, 258))):
            for a in range(5):
                dot(s, x + math.cos(a * 1.26 + k) * 4.0, y + math.sin(a * 1.26 + k) * 4.0, 2.5, "8a4a55", q)
            dot(s, x, y, 1.8, "d8c07a", q)
    return q


def seams(s, whole, *lines):
    for pts in lines:
        s.line(pts, 1.8, 1.4, 1.8, clip=whole)
        stitches(s, pts, whole, 9, 4)


def shaded(s, whole, deep=9):
    lx, ly = s.light
    s.lay(ImageChops.subtract(whole, s.moved(whole, lx * deep, ly * deep)), "3f3047", 0.55)


def patchwork_under(s, cut):
    far = CUT_AS["uneven"][1]
    m = ImageChops.subtract(s.mask([q for side in far for q in spline(side)]), s.mask(LEGS))
    patch(s, m, [(340, 225), (404, 225), (412, 300), (340, 300)], "5f7472")
    patch(s, m, [(404, 225), (460, 225), (460, 300), (412, 300)], "86557f", "stripes")
    shaded(s, m, 7)
    seams(s, m, [(404, 230), (407, 256), (412, 290)])
    for side in far[1:]:
        s.contour(spline(side), (1.4, 3.8), 1.0)


def patchwork_body(s, body, cut):
    patch(s, body, [(165, 175), (236, 175), (232, 250), (165, 250)], "7d6b86")
    patch(s, body, [(236, 175), (300, 175), (300, 250), (232, 250)], "7a4a4e")
    patch(s, body, [(300, 175), (370, 175), (350, 204), (302, 200)], "8a6a4a", "lines")
    patch(s, body, [(302, 200), (340, 200), (372, 262), (300, 262)], "9a8a62", "flowers")
    patch(s, body, [(300, 252), (372, 246), (372, 296), (300, 296)], "5e6a80")
    shaded(s, body, 8)
    seams(s, body, [(236, 180), (234, 214), (232, 246)], [(302, 183), (302, 214), (302, 246)], [(302, 200), (318, 200), (334, 206)], [(320, 253), (340, 251), (360, 248)])


def patchwork_arm(s, arm, cut):
    patch(s, arm, [(180, 210), (226, 210), (222, 256), (180, 256)], "8a6a4a")
    patch(s, arm, [(262, 214), (310, 214), (310, 256), (256, 256)], "6d7a62", "stripes")
    shaded(s, arm, 7)
    seams(s, arm, [(225, 220), (223, 234), (221, 250)], [(263, 224), (260, 238), (257, 252)], [(278, 216), (291, 214), (306, 216)])


def patchwork_after(s, cut):
    for side in (CHEST, *CUT_AS["uneven"][0][1:], BACK, *ARM[:4]):
        s.contour(spline(side), (1.2, 4.0), 1.0)
    s.line([(338, 270), (333, 280), (340, 287), (331, 291)], 1.6, 1.4, 1.2, ink="d8c07a")  # not finished, and now it never will be
    s.line([(331, 290), (322, 283), (313, 277)], 4.0, 3.8, 1.8)
    s.line([(330, 289.4), (322, 283), (315, 278.4)], 1.8, 1.5, 0.6, ink="c5c8cf")


def shroud_body(s, body, cut):
    for i in range(33):
        x = 182 + i * 13
        lean = 4 + (i * 7) % 9 - (9 if i % 4 == 1 else 0)
        pts = [(x + lean, 170), (x + 5 * math.sin(i), 212), (x - lean, 254)]
        s.line(pts, 1.6, 2.6, 1.4, ink="6d6078", clip=body)
        if i % 3 == 0:
            s.line([(a + 3, b) for a, b in pts], 0.8, 1.4, 0.8, ink="d5ccd2", clip=body)
    for x, y in ((352, 206), (446, 214), (530, 204)):
        s.across([(x, y - 8), (x, y + 8)], [(x + 10, y - 6), (x + 10, y + 10)], 4, 1.1, clip=body, ink="6d6078")


def shroud_arm(s, arm, cut):
    for i in range(9):
        s.line([(192 + i * 12, 214), (190 + i * 12 - (i % 2) * 7, 254)], 1.8, 1.8, ink="6d6078", clip=arm)
    for i in range(4):
        s.line([(274, 208 + i * 9), (308, 212 + i * 9 - (i % 2) * 6)], 1.8, 1.8, ink="6d6078", clip=arm)


def shroud_after(s, cut):
    for pts, w in (([(238, 236), (228, 258), (235, 274), (226, 290)], 14), ([(392, 226), (404, 254), (396, 272), (404, 292)], 15), ([(416, 226), (418, 250), (411, 266)], 11)):
        s.lock(pts, w, "b5abb8", "7f7488")
    s.line([(655, 184), (664, 188), (669, 196)], 2.6, 2.4, 2.4)  # so that nobody mixes him up
    s.line([(655, 184), (664, 188), (669, 196)], 1.2, 1.0, 1.0, ink="cdbb90")
    at = place(676, 211, 1, -14)
    poly(s, at([(-6, -15), (6, -15), (11, -9), (11, 15), (-11, 15), (-11, -9)]), "dccda6", "a99478", 4, 0.8, (1.0, 2.6))
    dot(s, *at([(0, -10)])[0], 2, INK)
    for k, half in ((-2, 7), (3, 6), (8, 7)):
        s.line(at([(-half, k), (0, k - 1), (half - 2, k)]), 1.2, 1.4, 0.8)


def frogs(s, body, cut):
    s.line([(196, 193), (240, 190), (312, 193)], 1.6, 2.4, 1.6, clip=body)
    for x in (222, 238, 254, 300):
        near, far = [(x, 193), (x - 2, 203), (x + 1, 214)], [(x, 189), (x + 1, 184)]
        for w, ink in ((5.6, INK), (2.8, BRASS)):
            s.line(near, w, w * 0.9, w, ink=ink, clip=body)
            s.line(far, w * 0.9, w * 0.8, ink=ink, clip=body)
        dot(s, x + 1, 214, 4.6, INK)
        dot(s, x + 1, 213.6, 3.0, BRASS)
    belt(s, body, SHIRT, SHIRT2, 9)


def toadstool(s, x, y, t, k=1.0, fringe=True):
    at = place(x, y, k, t)
    if fringe:
        for i in range(6):
            s.line(at([(-15 + i * 6, 3), (-16 + i * 6.4, 17 + i % 2 * 3)]), 3.4, 1.6)
            s.line(at([(-15 + i * 6, 3), (-16 + i * 6.4, 15 + i % 2 * 3)]), 1.6, 0.8, ink=BRASS)
    else:
        s.form([at([(-7, 2), (-6, 16), (-9, 32)]), at([(-9, 32), (0, 35), (10, 32)]), at([(10, 32), (7, 16), (7, 2)]), at([(7, 2), (-7, 2)])], "ddd0ae", "a39482", 5, 0.8, (1.2, 3.8))
    s.form([at([(-22, 6), (-18, -8), (0, -15), (19, -8), (23, 5)]), at([(23, 5), (0, 9), (-22, 6)])], "8c4038", "5a2730", 6, 1.4, (1, 3.4))
    for dx, dy, r in ((-9, -4, 3), (4, -8, 2.6), (13, 0, 2.4)):
        dot(s, *at([(dx, dy)])[0], r * k, SHIRT)


def uniform_top(s, body, cut):
    s.form([[(170, 223), (182, 208), (194, 192)], [(194, 192), (206, 192)], [(206, 192), (194, 211), (183, 228)], [(183, 228), (170, 223)]], BRASS, BRASS2, 4, 1, (1.0, 2.8))
    toadstool(s, 214, 182, -28, 0.72)


def uniform_after(s, cut):
    toadstool(s, 197, 228, -112, 0.94)
    for x, k in ((505, 0.62), (524, 0.7), (542, 0.58)):  # reporting for duty
        toadstool(s, x, 250 - 34 * k, 0, k, False)


def ribs(s, body, cut):
    paint = dict(ink=BONE, clip=body)
    s.line([(200, 193), (250, 190), (314, 194)], 5, 4.6, 5.4, **paint)
    for i in range(9):
        s.line([(208 + i * 12, 186), (208 + i * 12, 198)], 1.5, 1.5, clip=body)
    for i in range(6):
        x = 213 + i * 15
        s.line([(x, 193), (x - 3, 204), (x + 5, 217 - (i == 2) * 3)], 4.6, 4.2, 2.0, **paint)
        s.line([(x, 190), (x - 1, 185), (x + 3, 181)], 3.2, 2.8, 1.6, **paint)
    s.form([[(316, 189), (330, 191), (334, 200)], [(334, 200), (326, 204), (330, 214)], [(330, 214), (318, 216), (310, 206)], [(310, 206), (316, 189)]], BONE, BONE2, 3, 0, (0.4, 0.8), clip=body)
    bone(s, (334, 224), (352, 270), body)


def bone(s, a, b, clip):
    s.line([a, ((a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2 - 1), b], 6.0, 3.8, 6.0, ink=BONE, clip=clip)
    d = math.dist(a, b)
    nx, ny = -(b[1] - a[1]) / d * 2.6, (b[0] - a[0]) / d * 2.6
    for x, y in (a, b):
        dot(s, x + nx, y + ny, 3.7, BONE, clip)
        dot(s, x - nx, y - ny, 3.5, BONE, clip)


def skeleton_arm(s, arm, cut):
    bone(s, (203, 231), (272, 239), arm)
    bone(s, (292, 238), (291, 211), arm)


def smock_body(s, body, cut):
    mud = ImageChops.multiply(s.mask(spline([(520, 180), (462, 186), (470, 204), (452, 222), (468, 240), (446, 256), (460, 274), (444, 300), (520, 300), (520, 180)])), body)
    s.lay(mud, "7a6246")
    s.lay(ImageChops.multiply(ImageChops.subtract(body, s.moved(body, 5, -10)), mud), "57442f")
    for x, y in ((444, 236), (452, 208), (438, 266), (430, 250), (448, 194)):
        dot(s, x, y, 2.3, "7a6246", body)
    for pts in ([(318, 200), (390, 204), (474, 206)], [(318, 216), (380, 226), (462, 230), (478, 232)], [(316, 230), (356, 246), (392, 254), (400, 276)], [(420, 244), (440, 258), (444, 278)], [(312, 240), (334, 256), (344, 272)]):
        s.line(pts, 1.8, 1.4, 0.4, clip=body)
    for y in (186, 194, 202, 210, 219):
        s.line([(272, y), (306, y + 1)], 0.5, 1.6, 1.0, clip=body)
    for r, x in enumerate((226, 238, 250, 262)):
        up = 4.6 if r % 2 else -4.6
        pts = [(x + (up if k % 2 else -up), 178 + k * 6) for k in range(9)]
        for w, ink in ((4.0, INK), (2.0, "efe6cc")):
            for a, b in zip(pts, pts[1:]):
                s.line([a, b], w, w, ink=ink, clip=body)
    for w, ink in ((7.5, INK), (4.6, "9a7446")):
        s.line([(311, 184), (310, 214), (306, 248)], w, w, w, ink=ink, clip=body)
    for i in range(10):
        s.line([(306 + 0.0 * i, 187 + i * 6.2), (314 - i * 0.3, 191 + i * 6.2)], 1.1, 0.8, clip=body)
    for pts in ([(312, 200), (330, 206), (352, 204)], [(312, 200), (326, 212), (341, 216)]):
        s.line(pts, 6.0, 6.0, 5.4)
        s.line(pts, 3.4, 3.4, 2.8, ink="9a7446")
    dot(s, 312, 200, 6.2, INK)
    dot(s, 312, 199.5, 4.2, "9a7446")
    at = place(390, 236, 1, 6)
    poly(s, at([(-15, -14), (15, -13), (16, 15), (-14, 15)]), "a98a5a", "806640", 4, 0, (0.9, 2.2))
    for a, b in (((-15, -14), (15, -13)), ((15, -13), (16, 15)), ((16, 15), (-14, 15)), ((-14, 15), (-15, -14))):
        stitches(s, at([a, b]), None, 8, 3.6, ink="efe6cc", w=1.6)


def smock_top(s, body, cut):
    s.form([[(168, 222), (182, 208), (196, 200)], [(196, 200), (216, 202), (230, 214)], [(230, 214), (216, 226), (196, 230)], [(196, 230), (178, 230), (168, 222)]], "d9caa0", "ab9870", 5, 1.2, (1.0, 3.2))
    s.form([[(192, 196), (202, 182), (216, 177)], [(216, 177), (230, 180), (232, 188)], [(232, 188), (214, 193), (196, 200)], [(196, 200), (192, 196)]], "d9caa0", "ab9870", 4, 1.2, (1.0, 3.0))
    green = ("64784a", "465636")
    s.form([[(166, 218), (180, 204), (194, 188)], [(194, 188), (206, 191)], [(206, 191), (196, 206), (180, 226)], [(180, 226), (166, 218)]], *green, 4, 1, (1.0, 3.0))
    s.form([[(204, 198), (222, 196), (238, 201)], [(238, 201), (228, 210), (204, 205)], [(204, 205), (204, 198)]], *green, 4, 1, (1.0, 2.8))
    s.form([[(203, 194), (218, 186), (232, 187)], [(232, 187), (222, 194), (206, 200)], [(206, 200), (203, 194)]], *green, 4, 1, (1.0, 2.8))
    blob(s, 203, 199, 7, 7.4, *green, 3)


def smock_after(s, cut):
    at = place(534, 249, 1, 0)  # slipped out of his pocket, landed on its feet, still growing
    for a, n in ((-38, 26), (4, 34), (40, 24)):
        q = place(*at([(0, -28)])[0], 1, a)
        s.lock(q([(0, 4), (3, -n * 0.5), (0, -n)]), 11, "7f9a48", "56703a")
    poly(s, at([(-12, -28), (12, -28), (9, 0), (-9, 0)]), "a85f42", "7c4432", 4, 0.8, (1.0, 3.0))
    poly(s, at([(-15, -33), (15, -33), (14, -24), (-14, -24)]), "a85f42", "7c4432", 3, 0.8, (1.0, 3.0))


def groom_under(s, cut):
    for pts in ([(452, 250), (486, 252), (512, 246), (531, 243)], [(440, 266), (489, 252), (506, 253), (507, 260)]):
        s.line(pts, 3.6, 3.6, 3.6)
        s.line(pts, 1.7, 1.7, 1.7, ink="cdbb90")
    can(s, 534, 240, -84)
    can(s, 507, 258, 6)


def can(s, x, y, t):
    tin(s, (x, y - 1), (x, y), t)


def groom_body(s, body, cut):
    for x, y, r in ((420, 262, 5), (432, 254, 3), (356, 262, 4)):
        dot(s, x, y, r + 1.4, INK, body)
        dot(s, x, y, r, "39424d", body)
    for pts in ([(330, 214), (376, 238), (440, 254)], [(388, 240), (398, 260), (392, 278)]):
        s.line(pts, 0.5, 2.0, 0.6, clip=body)
    at = place(372, 250, 1, 16)
    poly(s, at([(-12, -12), (13, -11), (12, 12), (-13, 11)]), "9a8f7c", "6f6658", 4, 0, (0.9, 2.2))
    for a, b in (((-12, -12), (13, -11)), ((13, -11), (12, 12)), ((12, 12), (-13, 11)), ((-13, 11), (-12, -12))):
        stitches(s, at([a, b]), None, 7, 3, w=1.3)


def groom_top(s, body, cut):
    front = s.mask(spline(OPEN + [OPEN[0]]))
    for i in range(6):  # frills
        x = 208 + i * 8
        s.form([[(x, 206 - i * 1.7), (x + 8, 204 - i * 1.8), (x + 9, 197)], [(x + 9, 197), (x + 8, 189), (x, 186)], [(x, 186), (x, 206 - i * 1.7)]], "efe7d0", "bcae8c", 3, 0, (0.8, 2.0), clip=front, skip=(2,))
    at = place(201, 200, 0.7, -72)  # the bow, not straight, and nobody has said so
    for side in (1, -1):
        m = lambda pts: at([(x * side, y) for x, y in pts])
        s.form([m([(3, -4), (16, -14), (30, -15)]), m([(30, -15), (26, 0), (31, 13)]), m([(31, 13), (16, 11), (3, 4)]), m([(3, 4), (3, -4)])], "47505f", "2d343f", 5, 1.2, (1.0, 2.8))
    blob(s, *at([(0, 0)])[0], 4.6, 5, "47505f", "2d343f", 3)


def groom_after(s, cut):
    # the rose has not been told yet
    s.line([(233, 184), (230, 172), (232, 158)], 4.4, 4.0, 3.8)
    s.line([(233, 184), (230, 172), (232, 158)], 2.2, 2.0, 1.8, ink="6f7d48")
    s.lock([(231, 176), (242, 168), (252, 171)], 9, "6f7d48", "515d36")
    for dx, dy, r, c in ((-9, 5, 9, "d8caa2"), (9, 6, 9, "cdbd92"), (0, 9, 9, "c6b487"), (-6, -5, 9, "e6dcc0"), (7, -4, 9, "dfd3b2"), (0, 1, 8, "ece3ca")):
        blob(s, 232 + dx, 152 + dy, r, r * 0.9, c, "b59f74", 3, dx * 4, (0.9, 2.4), 0)
    s.line([(228, 153), (232, 148), (237, 152), (233, 157), (229, 155)], 1.6, 1.4, 0.5)
    for x, y, t in ((560, 247, 20), (574, 251, -30)):
        blob(s, x, y, 6, 3.4, "d8caa2", "b59f74", 2, t, (0.8, 1.8), 0)


def cook_body(s, body, cut):
    for y in (183, 190, 198, 207, 217, 228, 240):
        s.line([(186, y + 6), (240, y - 1), (336, y + 1)], 3.4, 3.4, 3.4, ink="ddcfae", clip=body)


def cook_top(s, body, cut):
    white, dim = "e9e2cf", "bcb196"
    for pts in ([(196, 212), (208, 210), (228, 208)], [(204, 185), (214, 184), (228, 185)]):
        s.line(pts, 8.4, 8.4, 8.4)
        s.line(pts, 5.4, 5.4, 5.4, ink=white)
    s.form([[(170, 222), (182, 207), (194, 192)], [(194, 192), (205, 193)], [(205, 193), (194, 210), (183, 227)], [(183, 227), (170, 222)]], "d8caa6", "ab9c7a", 4, 1, (1.0, 3.0))
    a = s.form([[(224, 218), (221, 200), (226, 180.6)], [(226, 180.6), (262, 180), (312, 184)], [(312, 184), (360, 189), (410, 190), (466, 194)], [(466, 194), (478, 214), (475, 240), (482, 264), (476, 287)], [(476, 287), (458, 280), (440, 287)], [(440, 287), (418, 279), (396, 286)], [(396, 286), (370, 277), (346, 281)],
                [(346, 281), (328, 262), (314, 246)], [(314, 246), (308, 232), (306, 219)], [(306, 219), (262, 219), (224, 218)]], white, dim, 9, 1.8, (1.2, 4.2))
    for pts in ([(318, 204), (390, 206), (470, 208)], [(320, 220), (370, 234), (414, 252), (420, 276)], [(440, 236), (456, 254), (458, 276)], [(318, 238), (338, 256), (350, 274)]):
        s.line(pts, 2.2, 1.6, 0.3, clip=a)
    for x, y, r, c, k in ((243, 207, 6, STAIN, 1), (366, 252, 11, SOUP, 3), (448, 222, 10, STAIN, 5), (398, 268, 8, STAIN, 4), (454, 268, 8, SOUP, 6)):
        splash(s, x, y, r, c, a, k)
    for w, ink in ((8.4, INK), (5.4, white)):
        s.line([(312, 183), (311, 214), (307, 250)], w, w, w, ink=ink)
    at = place(330, 212, 0.94, -82)  # and his ladle beside him
    s.line(at([(4, 0), (8, -12), (0, -16), (-4, -8)]), 7, 7, 6, 5)
    s.line(at([(4, 0), (8, -12), (0, -16), (-4, -8)]), 3.8, 3.8, 3.2, 2.4, ink="9ea3ab")
    s.line(at([(4, -2), (2, 40), (4, 80)]), 7.4, 6.6, 7.4)
    s.line(at([(4, -2), (2, 40), (4, 80)]), 4.4, 3.8, 4.4, ink="9ea3ab")
    s.form([at([(-15, 82), (-12, 102), (4, 108), (20, 102), (23, 82)]), at([(23, 82), (4, 87), (-15, 82)])], "9ea3ab", "6f757f", 6, 1.4, (1, 3.4))


def cook_arm(s, arm, cut):
    for y in (223, 231, 240):
        s.line([(190, y + 1), (230, y + 2), (276, y + 5)], 3.0, 3.0, 3.0, ink="ddcfae", clip=arm)
    q = ImageChops.multiply(s.mask([(262, 190), (312, 190), (312, 260), (262, 260)]), arm)
    s.lay(q, "d8caa6")
    s.lay(ImageChops.multiply(ImageChops.subtract(arm, s.moved(arm, -2, -7)), q), "ab9c7a")
    s.line([(275, 227), (281, 231), (284, 237)], 1.8, 1.6, 0.3)
    s.form([[(256, 223), (264, 221), (273, 224)], [(273, 224), (276, 236), (272, 252)], [(272, 252), (264, 254), (256, 251)], [(256, 251), (253, 237), (256, 223)]], "d8caa6", "ab9c7a", 4, 1, (1.0, 3.2))
    s.line([(265, 224), (267, 238), (264, 251)], 0.5, 1.6, 0.5)


def cook_after(s, cut):
    s.rod([(424, 238), (426, 248), (425, 262)], (12, 6.4, 7.4), "9a9d58", "6c6f3c", 2, 0.8, (0.9, 2.6))  # there was some left in it
    blob(s, 425.6, 284, 4.2, 5.4, "9a9d58", "6c6f3c", 2, 0, (0.9, 2.4))


def braid(s, pts, clip=None):
    s.line(pts, *[5.4] * 4, clip=clip)
    s.line(pts, *[3.0] * 4, ink=BRAID, clip=clip)


def livery_body(s, body, cut):
    braid(s, [(318, 202), (348, 217), (392, 227), (446, 231), (518, 231)], body)
    braid(s, [(506, 228), (514, 246), (512, 272), (516, 290)], body)
    for pts in ([(400, 234), (410, 256), (404, 276)], [(468, 236), (474, 258), (468, 280)]):
        s.line(pts, 0.5, 2.0, 0.6, clip=body)
    at = place(362, 240, 1, -78)
    poly(s, at([(-15, -9), (15, -9), (13, 8), (0, 13), (-13, 8)]), CLARET, CLARET2, 4, 0.8, (1.0, 2.8))
    for k in (-8, 0, 8):
        dot(s, *at([(k, 1)])[0], 3.0, INK)
        dot(s, *at([(k, 1)])[0], 1.9, BRAID)
    for x, y, r in ((434, 262, 5), (446, 270, 3), (424, 252, 3)):
        dot(s, x, y, r + 1.4, INK, body)
        dot(s, x, y, r, "43202a", body)
    # the lodger who made them
    at = place(462, 246, 1, 24)
    for side in (1, -1):
        m = lambda pts: at([(x * side, y) for x, y in pts])
        s.form([m([(1, -3), (10, -13), (19, -11)]), m([(19, -11), (18, 0), (9, 5)]), m([(9, 5), (1, 3)]), m([(1, 3), (1, -3)])], "cbbd9f", "8f8070", 4, 0.8, (0.9, 2.6))
        dot(s, *m([(12, -5)])[0], 2.4, "6d5a55")
        s.line(m([(1, -8), (4, -16), (8, -18)]), 1.4, 0.8, 0.5)
    s.form([at([(-3, -7), (0, -11), (3, -7)]), at([(3, -7), (3, 4), (0, 11)]), at([(0, 11), (-3, 4), (-3, -7)])], "8f8070", "5d5048", 2, 0, (0.8, 2.0))


def livery_top(s, body, cut):
    for x, w in ((230, 9), (216, 11), (203, 12)):
        s.form([[(x - 16, 199), (x - 2, 199 - w * 0.9), (x + 6, 194 - w * 0.6)], [(x + 6, 194 - w * 0.6), (x + 11, 195), (x + 6, 199), (x + 11, 203), (x + 4, 199 + w)], [(x + 4, 199 + w), (x - 4, 201 + w * 0.6), (x - 16, 199)]], "e8dfc8", "b3a688", 4, 0, (1.0, 2.6))
        for k in (-0.4, 0.2):
            s.line([(x - 6, 198 + k * w), (x + 6, 198 + k * w * 1.6)], 0.5, 1.5)
    for pts in ([(236, 184), (250, 196), (246, 214)], [(236, 184), (242, 200), (236, 216)]):
        s.line(pts, 5.0, 5.0, 5.0)
        s.line(pts, 2.6, 2.6, 2.6, ink=BRAID)
    for x, t in ((247, 4), (235, 12)):
        q = place(x, 213, 0.8, t)
        poly(s, q([(-4, 0), (4, 0), (6, 14), (-6, 14)]), CLARET, CLARET2, 3, 0.5, (0.9, 2.2))
    blob(s, 236, 183, 7, 6, BRAID, "9b9280", 3)


def livery_after(s, cut):
    s.form([[(279.6, 203), (279, 194)], [(279, 194), (288, 191.4), (298, 194.6)], [(298, 194.6), (299, 203)], [(299, 203), (279.6, 203)]], "e8dfc8", "bdb093", 3, 0, (0.9, 2.2))
    s.form([[(275, 203), (290, 199), (306.6, 204)], [(306.6, 204), (309, 224)], [(309, 224), (290, 220), (272, 224)], [(272, 224), (275, 203)]], CLARET, CLARET2, 5, 1.2, (1.0, 3.4))
    s.line([(274, 220), (290, 216.4), (308, 220)], 3.0, 3.0, 3.0, ink=BRAID)
    for x in (282, 291, 300):
        dot(s, x, 210, 3.0, INK)
        dot(s, x, 210, 1.9, BRAID)


HOW = {
    "pumpkin_husk": Lying(body=husk_ribs, top=husk_top, arm=husk_arm, after=husk_after),
    "merchant": Lying(body=merchant_body, top=merchant_top, after=merchant_after),
    "patchwork": Lying(under=patchwork_under, body=patchwork_body, arm=patchwork_arm, after=patchwork_after),
    "shroud": Lying(body=shroud_body, arm=shroud_arm, wrist=False, after=shroud_after),
    "dress_uniform": Lying(body=frogs, top=uniform_top, after=uniform_after),
    "skeleton_suit": Lying(body=ribs, arm=skeleton_arm),
    "gardener_smock": Lying(body=smock_body, top=smock_top, wrist=False, after=smock_after, wide=2),
    "groom_tails": Lying(under=groom_under, body=groom_body, top=groom_top, after=groom_after),
    "cook_apron": Lying(body=cook_body, top=cook_top, arm=cook_arm, wrist=False, after=cook_after),
    "old_livery": Lying(body=livery_body, top=livery_top, wrist=False, after=livery_after),
}


# ---------------------------------------------------------------- hats: he has them on, except his own, which is on his boots
def on_brow(turn=0.0, size=1.0, dx=0.0, dy=0.0):
    """As on the doll: the middle of the brim at 0, 0 and the crown upwards, which is to the left here."""
    return place(BROW[0] + dx, BROW[1] + dy, size, UP - 90 + turn)


def turnip_top(s):
    at = on_brow(4, 1.04)
    for t, long, w in ((-62, 56, 13), (-138, 52, 12), (-104, 64, 14)):  # they hang now
        leaf(s, lambda p, t=t: place(46, 138, 1, t)(p), long, w)
    c = s.form([at([(-54, 4), (-60, -24), (-44, -58), (-14, -78), (8, -84)]), at([(8, -84), (34, -74), (56, -46), (60, -14), (52, 4)]), at([(52, 4), (34, -4), (16, 7), (-4, -2), (-24, 8), (-40, -1), (-54, 4)])], "86557f", "553558", 12, 2, (1.2, 4.4))
    s.lay(ImageChops.multiply(s.mask(spline(at([(-70, 14), (-62, -14), (-40, -20), (-10, -14), (20, -22), (48, -15), (70, -22), (70, 20), (-70, 14)]))), c), "dccda6")
    s.lay(ImageChops.multiply(s.mask(spline(at([(-26, -18), (-48, -14), (-72, -20), (-66, 16), (-34, 6), (-26, -18)]))), c), "b39c92")
    s.line(at([(-54, 4), (-40, -1), (-24, 8), (-4, -2), (16, 7), (34, -4), (52, 4)]), 1.2, 3.4, 1.2)
    for y, a, b in ((-60, 0, 26), (-46, 14, 44), (-34, -24, 4)):
        s.line(at([(a, y + 3), ((a + b) / 2, y - 1), (b, y + 2)]), 0.4, 2.0, 0.4, clip=c)
    s.across(at([(-56, -20), (-52, -44), (-32, -68)]), at([(-28, -20), (-26, -42), (-10, -66)]), 8, 1.2, (0, 0.7), c)


def bee_bonnet(s):
    at = on_brow(2, 0.98)
    fall = [(138, 120), (166, 122), (196, 146), (214, 180), (232, 200), (222, 214), (204, 226), (182, 246), (150, 256), (116, 251), (92, 253), (78, 234), (88, 214), (112, 170), (138, 120)]
    net = s.mask(spline(fall))
    s.lay(net, "cfc6c0", 0.26, False)
    s.seen = ImageChops.lighter(ImageChops.subtract(s.seen, net), net.point(lambda v: v * 72 // 255))
    for k in range(-14, 16):
        for w in (1, -1):
            s.line([(150 + k * 13 - w * 40, 112), (152 + k * 13, 184), (150 + k * 13 + w * 44, 262)], 1.2, 1.2, 1.2, ink="4a3f4e", clip=net)
    s.line(fall, 1.2, 1.6, 2.4, 3.0, 3.4, 3.4, 3.0, 1.4)
    s.form([at([(-92, 6), (-50, -10), (0, -14), (52, -10), (94, 0)]), at([(94, 0), (58, 14), (2, 18), (-54, 16), (-92, 6)])], "c2a263", "8a6a42", 7, 1.8, (1.1, 4.0))
    c = s.form([at([(-40, 0), (-40, -26), (-20, -40), (6, -42)]), at([(6, -42), (30, -36), (42, -22), (42, -2)]), at([(42, -2), (0, 8), (-40, 0)])], "c2a263", "8a6a42", 10, 1.8, (1.1, 4.0))
    for y in (-32, -22):
        s.line(at([(-42, y + 6), (0, y + 9), (44, y + 4)]), 0.8, 1.4, 0.8, ink="7a5c38", clip=c)
    s.form([at([(-40, -12), (0, -5), (42, -13)]), at([(42, -13), (42, 0)]), at([(42, 0), (0, 8), (-40, 1)]), at([(-40, 1), (-40, -12)])], "6b4f70", "4a3450", 5, 0, (0.9, 2.6), skip=(1, 3))
    for x, y in ((-84, 5), (88, 4), (80, 9)):
        s.line(at([(x, y), (x + (9 if x > 0 else -9), y + 5)]), 1.8, 0.5)
    f = place(66, 247, 1.05, 186)  # the smallest wasp there is, out of sympathy
    for t in (-64, -112):
        w = place(-1, -4, 1, t)
        s.form([f(w([(0, 0), (-5, -12), (2, -22), (7, -12), (0, 0)]))], "d9d3cf", "a59aa8", 2, 0, (0.7, 1.4))
    b = s.form([f([(-15, 2), (-6, -6), (8, -6), (15, 0)]), f([(15, 0), (6, 7), (-8, 7), (-15, 2)])], "c9983e", "8a6430", 3, 0, (0.8, 2.4))
    for x in (-7, 0):
        s.line(f([(x, -8), (x - 1, 8)]), 3.2, 3.2, clip=b)
    for x in (-4, 2, 8):
        s.line(f([(x, 6), (x + 2, 12), (x - 1, 16)]), 1.6, 1.4, 1.0)
    for d in (-1, 1):
        s.line(f([(9 + d * 2, -3), (12 + d * 2, 1)]), 1.1, 1.1)
        s.line(f([(12 + d * 2, -3), (9 + d * 2, 1)]), 1.1, 1.1)


def halo(s):
    wire = [(84, 176), (62, 172), (46, 158), (42, 142)]
    s.line(wire, 1.4, 4.6, 4.6, 4.6)
    s.line(wire, 0.4, 1.8, 1.8, 1.8, ink="8d8696")
    s.line([(55, 164), (49, 170), (58, 171)], 2.8, 2.4, 1.8)
    ring = place(52, 118, 1, -38)  # it has slipped, and is not what it was
    outer, inner = [ring(oval(0, 0, rx, ry)[0]) for rx, ry in ((58, 19), (44, 10))]
    m = ImageChops.subtract(s.mask(spline(outer)), s.mask(spline(inner)))
    s.lay(s.mask(spline(ring(oval(0, 0, 61, 22)[0]))), INK, 1, False)
    erase(s, s.mask(spline(ring(oval(0, 0.5, 42, 8.6)[0]))))
    s.lay(m, BRASS)
    s.lay(ImageChops.multiply(m, s.mask(spline(ring([(-70, 2), (0, 10), (70, -2), (70, 32), (-70, 32), (-70, 2)])))), BRASS2)
    s.lay(ImageChops.multiply(m, s.mask(ring([(-50, -12), (-20, -22), (-14, -12), (-44, -4)]))), "ecd48e")
    for x, y in ((24, 13), (30, 14), (-30, 12)):
        s.line(ring([(x - 6, y - 1), (x, y + 3), (x + 6, y)]), 0.6, 2.4, 0.6)
    for a, k in ((-140, 1.0), (-112, 1.0), (-84, 0.5)):  # the others have gone out
        r = math.radians(a)
        s.line(ring([(math.cos(r) * 70, math.sin(r) * 32), (math.cos(r) * (70 + 14 * k), math.sin(r) * (32 + 13 * k))]), 2.6, 0.6, ink=BRASS)


def nightcap(s):
    c = s.form([[(133, 118), (108, 98), (74, 96), (42, 116), (22, 150), (12, 192), (12, 226)], [(12, 226), (22, 231), (34, 228)], [(34, 228), (38, 206), (50, 190)], [(50, 190), (64, 200), (86, 215)], [(86, 215), (112, 170), (133, 118)]], "d2c4a4", "9a8a80", 11, 2, (1.2, 4.4))
    for pts in ([(112, 92), (104, 140), (68, 206)], [(82, 90), (70, 138), (46, 194)], [(48, 104), (46, 144), (32, 196)], [(8, 160), (24, 172), (40, 186)], [(4, 200), (22, 206), (44, 206)]):
        s.line(pts, 11, 12, 11, ink="7d5478", clip=c)
    s.line([(50, 190), (56, 172), (54, 156)], 3.2, 1.8, 0.3, clip=c)
    s.line([(44, 197), (38, 180), (40, 166)], 2.2, 1.4, 0.3, clip=c)
    s.across([(88, 212), (66, 200), (52, 190)], [(96, 194), (76, 178), (62, 166)], 8, 1.2, (0, 0.7), c)
    s.form([[(134, 110), (118, 142), (102, 176), (83, 218)], [(83, 218), (88, 226), (98, 224)], [(98, 224), (116, 188), (134, 152), (148, 119)], [(148, 119), (144, 110), (134, 110)]], "e0d5b8", "a4958c", 6, 1.6, (1.1, 4.0))
    blob(s, 22, 242, 14, 14, "7d5478", "4f3452", 6, 0, (1, 3))
    for a in range(9):
        r = a * 0.7
        s.line([(22 + math.cos(r) * 11, 242 + math.sin(r) * 11), (22 + math.cos(r) * 18, 242 + math.sin(r) * 18)], 2.8, 0.6)
    poly(s, [(84, 128), (97, 124), (100, 137), (87, 140)], "8a6f86", "6b5069", 3, 0, (0.8, 1.8))
    for q in (((81, 130), (88, 130)), ((96, 134), (103, 133)), ((90, 122), (91, 129))):
        s.line(q, 1.4, 1.4)


def nest(s):
    """He turned over; the house did not."""
    rng = s.rng
    at = place(104, 126, 0.96, -5)
    s.form([at([(-56, -8), (-50, -22), (-20, -28), (22, -28), (52, -22), (58, -8)]), at([(58, -8), (42, 6), (0, 10), (-40, 7), (-56, -8)])], "4a3428", None, 0, 0, (1, 3))
    b = lambda pts: at(place(2, -30, 1, 4)([(-x, y) for x, y in pts]))
    s.form([b([(-46, -10), (-72, -20), (-86, -14)]), b([(-86, -14), (-64, -2), (-38, 6)]), b([(-38, 6), (-46, -10)])], "2c2733", INK, 4, 1, (0.9, 3))
    s.form([b([(-44, 8), (-40, -18), (-16, -34), (4, -40)]), b([(4, -40), (6, -58), (22, -68), (38, -60), (40, -46)]), b([(40, -46), (34, -22), (24, 8)]), b([(24, 8), (-10, 14), (-44, 8)])], "3a3442", "211c28", 9, 1.8, (1.1, 4.0))
    s.form([b([(38, -58), (52, -56), (66, -46)]), b([(66, -46), (52, -46), (40, -46)]), b([(40, -46), (38, -58)])], "8d8696", "5d5766", 3, 0.8, (0.8, 2.8))
    dot(s, *b([(26, -56)])[0], 5.2, "e9dcb8")
    dot(s, *b([(28, -56)])[0], 2.2, INK)
    s.line(b([(19, -62), (32, -61)]), 3.4, 2.0)
    w = s.form([b([(-30, -14), (-8, -26), (12, -12)]), b([(12, -12), (-14, 6), (-52, 8)]), b([(-52, 8), (-30, -14)])], "2c2733", INK, 5, 1.2, (0.9, 3.0))
    for k in range(3):
        s.line(b([(-2 - k * 11, -14 + k * 4), (-16 - k * 12, 2 + k * 2)]), 1.6, 0.4, ink="6d6678", clip=w)
    for i in range(120):
        x = rng.uniform(-56, 56)
        y = rng.uniform(-26, 12) - (x / 56) ** 2 * 6
        a = rng.uniform(-0.45, 0.45) + x / 190
        long = rng.uniform(16, 34)
        q = at([(x - math.cos(a) * long, y - math.sin(a) * long), (x, y + rng.uniform(-3, 3)), (x + math.cos(a) * long, y + math.sin(a) * long)])
        s.line(q, 0.8, 3.6, 0.8)
        s.line(q, 0.3, 1.8, 0.3, ink=("9a7a4e", "6f5238", "b3945e")[i % 3])
    blob(s, 62, 244, 13, 10, "b9c0b0", "7f8a86", 4, -8)  # nobody caught it
    for x, y in ((56, 240), (64, 237), (60, 247), (69, 244)):
        dot(s, x, y, 1.6, "5d5a52")
    s.line([(70, 238), (66, 242), (71, 245), (68, 250)], 1.6, 1.4, 1.4, 0.6)


def duke_crown(s):
    at = on_brow(17, 1.02, 1, 0)
    leaf(s, lambda p: at(place(-20, -14, 1, -30)(p)), 62, 12)
    leaf(s, lambda p: at(place(26, -14, 1, 24)(p)), 70, 13)
    s.form([at([(-50, -30), (0, -22), (52, -32)]), at([(52, -32), (48, -40), (0, -34), (-46, -38)]), at([(-46, -38), (-50, -30)])], "262838", None, 0, 0, (1, 2))
    prongs = [at([(-56, 6), (-58, -26)]), at([(-58, -26), (-66, -62)]), at([(-66, -62), (-42, -34)]), at([(-42, -34), (-34, -84)]), at([(-34, -84), (-16, -32)]), at([(-16, -32), (-6, -58), (12, -76), (26, -68)]), at([(26, -68), (12, -56), (14, -32)]),
              at([(14, -32), (38, -82)]), at([(38, -82), (42, -34)]), at([(42, -34), (68, -66)]), at([(68, -66), (60, -26)]), at([(60, -26), (58, 4)]), at([(58, 4), (0, 16), (-56, 6)])]
    c = s.form(prongs, "59607e", "343850", 7, 2, (1.2, 4.2))
    s.line(at([(-58, -12), (0, -3), (60, -14)]), 2.2, 2.6, 2.2, clip=c)
    for k in range(6):
        x = -46 + k * 18.5
        dot(s, *at([(x, 6 - abs(x) * 0.09)])[0], 3.6, INK)
        dot(s, *at([(x - 0.6, 5 - abs(x) * 0.09)])[0], 2.2, "98a0c0")
    for x, y in ((-30, -26), (30, -24), (-52, -40), (48, -44)):
        s.line(at([(x, y), (x + 5, y + 9), (x + 2, y + 16)]), 0.5, 2.0, 0.4, ink="b0643a", clip=c)
    leaf(s, lambda p: at(place(-4, -4, 0.62, -64)(p)), 46, 13)
    leaf(s, lambda p: at(place(2, -4, 0.62, 58)(p)), 52, 13, "a08a44", "6a5a34")
    leaf(s, lambda p: place(92, 250, 0.7, -82)(p), 46, 14, "a08a44", "6a5a34")  # the first to go


def widow_veil(s):
    at = on_brow(3, 1.06)
    side = [(132, 112), (100, 96), (58, 100), (26, 124), (8, 160), (4, 204), (10, 240), (4, 276), (22, 266), (36, 288), (50, 264), (68, 280), (78, 254), (94, 262), (98, 232), (92, 206), (112, 170), (132, 112)]
    m = s.mask(spline(side))
    s.lay(m, "a595b8", 1, False)
    s.seen = ImageChops.lighter(ImageChops.subtract(s.seen, m), m.point(lambda v: v * 222 // 255))
    for k in range(9):
        s.line([(116 - k * 4, 108 + k * 9), (72 - k * 6 + k * k * 0.4, 128 + k * 8), (24 + k * 8, 200 + k * 2), (14 + k * 9.6, 290)], 0.8, 1.6, 1.6, 0.8, ink="6f5f86", clip=m)
    for x, y in ((48, 128), (26, 164), (50, 210), (20, 216), (76, 236), (38, 250)):
        for a in range(6):
            dot(s, x + math.cos(a * 1.05) * 4.4, y + math.sin(a * 1.05) * 4.4, 1.5, "ded3e2", m)
    s.line(side, *([1.2, 2.6] * 8), 1.2)
    s.form([at([(-46, -12), (-46, -46), (-40, -56)]), at([(-40, -56), (0, -62), (42, -58)]), at([(42, -58), (48, -46), (46, -14)]), at([(46, -14), (0, -4), (-46, -12)])], "3a3040", "211a26", 9, 1.8, (1.1, 4.2))
    s.form([at([(-40, -56), (0, -64), (42, -58)]), at([(42, -58), (0, -49), (-40, -56)])], "4d4154", None, 0, 1, (0.9, 2.2))
    s.line(at([(-46, -20), (0, -11), (46, -22)]), 3.6, 4.2, 3.6, ink="6f5f86")
    for x, y, t in ((-46, -30, -80), (-10, -28, 40)):
        leaf(s, lambda p, x=x, y=y, t=t: at(place(x, y, 0.5, t)(p)), 44, 12, "6f7448", "474c34")
    rose(s, *at([(-26, -28)])[0], 17)
    rose(s, *at([(1, -19)])[0], 10.5, "8a5a50", "5a3a3a")
    for x, y, t in ((116, 252, 14), (132, 249, -30)):  # the roses are in mourning too
        blob(s, x, y, 5.6, 3.2, "7a3644", "43202e", 2, t, (0.8, 1.8), 0.6)


def iron_cap(s):
    at = on_brow(3, 1.02)
    strap = [(84, 216), (112, 240), (152, 234), (184, 211)]
    s.line(strap, 5.4, 5.4, 5.0, 4.0)
    s.line(strap, 2.8, 2.8, 2.4, 1.8, ink="7a5a3c")
    poly(s, place(151, 234, 1, -14)([(-6, -5), (6, -5), (6, 5), (-6, 5)]), BRASS, BRASS2, 2, 0.6, (0.9, 2.2))
    for k in range(-6, 7):
        a = math.radians(k * 11 - 90)
        x0, y0 = math.cos(a) * 14, -76 + math.sin(a) * 6
        q = at([(x0, y0 + 8), (x0 + math.cos(a) * 18, y0 + math.sin(a) * 20), (x0 + math.cos(a) * 30 + 4, y0 + math.sin(a) * 36 + 4 * (k % 2))])
        s.lock([q[0], (q[1][0], q[1][1] + 2), (q[2][0], q[2][1] + 9)], 13, "9c4434", "652a2c")
    poly(s, at([(-17, -72), (16, -73), (14, -60), (-15, -60)]), "5a5564", "3a3644", 4, 1, (0.9, 3))
    c = s.form([at([(-58, 2), (-60, -30), (-40, -56), (-4, -66)]), at([(-4, -66), (36, -58), (58, -32), (58, 0)]), at([(58, 0), (0, 13), (-58, 2)])], "8d95a0", "5b6372", 12, 2.2, (1.2, 4.6), more=[at([(10, -40), (24, -46), (34, -34), (22, -28), (10, -40)])])
    s.line(at([(8, -40), (22, -30), (36, -36)]), 0.6, 2.8, 0.8, clip=c)
    for y, half, n in ((-50, 26, 4), (-36, 42, 6), (-21, 50, 7), (-7, 50, 7)):
        for k in range(n):
            x = -half + (2 * half) * k / (n - 1)
            dot(s, *at([(x, y + 9 - (x / 50) ** 2 * 7)])[0], 3.6, "26202c", c, UP, 1.0)
    for side in (-1, 1):  # its handles
        h = [(side * 56, -8), (side * 76, -14), (side * 78, 0), (side * 58, 4)]
        s.line(at(h), 7, 7, 7)
        s.line(at(h), 3.4, 3.4, 3.4, ink="8d95a0")
    s.form([at([(-62, -2), (0, 9), (62, -4)]), at([(62, -4), (62, 6)]), at([(62, 6), (0, 20), (-62, 8)]), at([(-62, 8), (-62, -2)])], "a3abb4", "6b7382", 4, 1.4, (1, 3.4))


def count_topper(s):
    """No grave is long enough for it."""
    at = on_brow(2, 1.0)
    silk, dark = "2f5a68", "1a3542"
    s.form([at([(-80, 5), (-46, -9), (0, -15), (48, -10), (82, 1)]), at([(82, 1), (52, 10), (2, 15), (-50, 15), (-80, 5)])], HAT2, None, 0, 0, (1, 3))
    low, high = at([(-42, 2), (-44, -34), (-34, -54), (-46, -82), (-42, -96)]), at([(44, -66), (38, -48), (44, -28), (45, -1)])
    x1, y1 = low[-1]
    x0, y0 = high[0]
    c = s.form([low, [low[-1], ((x1 + x0) / 2 - 4, (y1 + y0) / 2 - 4), high[0]], high, at([(45, -1), (0, 9), (-42, 2)])], silk, dark, 14, 2.2, (1.3, 4.6), skip=(1, 3))
    top = s.form([[(x1, y1), (x1 - 12, y1 - 28), (-4, 82), (-10, 46)], [(-10, 46), (22, 32), (56, 34), (78, 48)], [(78, 48), (64, 66), (72, 84), (x0, y0)], [(x0, y0), (44, 122), (22, 134), (x1, y1)]], silk, dark, 13, 2.2, (1.3, 4.6), more=[[(x1, y1), (22, 128), (x0, y0), (70, 96), (30, 112), (0, 134)]])
    s.line([(-10, 46), (24, 54), (56, 54), (78, 48)], 0.6, 2.8, 0.8)
    for pts in ([(x0, y0), (44, 118), (24, 122)], [(x1, y1), (14, 140), (30, 134)], [(x1 + 6, y1 + 6), (30, 150), (46, 138)], [(68, 74), (50, 80), (38, 78)]):
        s.line(pts, 3.4, 1.8, 0.3)
    s.across([(74, 54), (64, 68), (70, 86)], [(44, 56), (38, 72), (42, 92)], 7, 1.3, (0, 0.72), top, ink="10222a")
    s.across(at([(-43, -30), (-36, -54), (-44, -84)]), at([(-14, -32), (-10, -54), (-14, -80)]), 8, 1.3, (0, 0.72), c, ink="10222a")
    s.line([(4, 64), (6, 84)], 0.6, 3.2, 0.6, ink="8fb4b8", clip=top)
    s.line(at([(30, -36), (30, -56)]), 0.6, 3.2, 0.6, ink="8fb4b8", clip=c)
    s.form([at([(-42, -26), (0, -17), (45, -28)]), at([(45, -28), (45, -1)]), at([(45, -1), (0, 9), (-42, 2)]), at([(-42, 2), (-42, -26)])], "a83c30", "5a2730", 9, 0, (1, 2.8), skip=(1, 3))
    f = lambda pts: at(place(-20, -16, 0.92, -24)(pts))  # dinner is still with him
    for w0, ink in ((1.0, INK), (0.5, BONE)):
        s.line(f([(0, 6), (0, -52)]), 6.4 * (w0 + 0.05), 5.4 * w0, ink=ink)
        for k in range(4):
            w = 16 - k * 3
            s.line(f([(-w, -18 - k * 9), (0, -10 - k * 9), (w, -18 - k * 9)]), 3.0 * w0, 5.0 * w0, 3.0 * w0, ink=ink)
    s.form([f([(-10, -50), (-9, -64), (0, -72), (9, -64), (10, -50)]), f([(10, -50), (0, -46), (-10, -50)])], BONE, BONE2, 4, 0, (0.9, 2.6))
    for d in (-1, 1):
        s.line(f([(1 - 3 * d, -63), (1 + 3 * d, -57)]), 1.4, 1.4)
    g = lambda pts: at(place(26, -16, 1, 16)(pts))
    s.line(g([(0, 6), (0, -34)]), 6, 6)
    s.line(g([(0, 6), (0, -34)]), 3, 3, ink="a9adb6")
    s.form([g([(-9, -36), (-10, -46), (-9, -66)]), g([(-9, -66), (-5, -66), (-4, -50)]), g([(-4, -50), (-2, -50), (-2, -67)]), g([(-2, -67), (2, -67), (2, -50)]), g([(2, -50), (4, -50), (5, -66)]), g([(5, -66), (9, -65), (10, -46), (9, -36)]), g([(9, -36), (0, -30), (-9, -36)])], "a9adb6", "6f7482", 3, 0.6, (0.8, 2))
    s.form([at([(-86, 6), (-56, 4), (0, 10), (54, 1), (88, -7)]), at([(88, -7), (62, 12), (4, 24), (-54, 18), (-86, 6)])], silk, dark, 6, 1.8, (1.0, 4.2))


def gerald_bowler(s):
    at = on_brow(-10, 0.86, -37, -29)
    s.form([at([(-52, 4), (-28, -8), (2, -10), (30, -9), (54, 0)]), at([(54, 0), (30, 11), (0, 14), (-30, 12), (-52, 4)])], "2c212e", None, 0, 0, (1, 3))
    c = s.form([at([(-34, 0), (-36, -24), (-22, -44), (4, -48)]), at([(4, -48), (28, -44), (38, -24), (36, -2)]), at([(36, -2), (0, 8), (-34, 0)])], "4a3a48", "2c212e", 9, 2, (1.1, 4.2), skip=(2,))
    s.across(at([(-35, -8), (-35, -26), (-24, -42)]), at([(-12, -6), (-12, -24), (-6, -40)]), 7, 1.2, (0, 0.75), c)
    s.form([at([(-35, -13), (0, -5), (37, -15)]), at([(37, -15), (36, -2)]), at([(36, -2), (0, 8), (-34, 0)]), at([(-34, 0), (-35, -13)])], "6b5a4c", "3f332f", 5, 0, (0.9, 2.4), skip=(1, 3))
    s.form([at([(-56, 0), (-40, 5), (0, 9), (38, 1), (56, -8)]), at([(56, -8), (44, 10), (4, 20), (-38, 16), (-56, 0)])], "4a3a48", "2c212e", 5, 1.6, (1.0, 3.8))
    for t in (24, -52):
        q = lambda pts, t=t: at(place(4, -28, 1, t)(pts))
        poly(s, q([(-15, -4.6), (15, -4.6), (16, 4.6), (-16, 4.6)]), "e3c9a4", "b0917a", 2, 0.4, (0.7, 1.8))
        for x in (-11, 11):
            dot(s, *q([(x, 0)])[0], 1, "7a5a4a")


HATS = {f.__name__: f for f in (turnip_top, bee_bonnet, halo, nightcap, nest, duke_crown, widow_veil, iron_cap, count_topper, gerald_bowler)}


# ---------------------------------------------------------------- saving
def large(p):
    """From the pixels of `lying` to the large sheet."""
    q = np.zeros((H * 2, W * 2, 4), np.float32)
    at_home(q)[:] = p
    return q


def his_own():
    """The layers that are cut from the picture there is."""
    p, m = masks()
    awake = old("lying_awake")
    eyes = grown((np.abs(awake - p).max(2) > 0).astype(np.float32), 2)
    return {"body": under_it(p, m), "tuft": cut(p, grown(m["tuft"], 4)), "coat": cut(p, grown(m["coat"], 4)),
        "head": cut(p, m["head"]), "awake": cut(awake, eyes * m["head"]), "hands": folded(p, m), "hat": cut(p, grown(m["hat"], 2))}


def make(name):
    s = sheet(400 + len(name) * 7)
    if name in HOW:
        coat(s, name)
    else:
        HATS[name](s)
    return name, drawn(s)


def save(name, p):
    img = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8))
    x0, y0, x1, y1 = img.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
    box = [max(x0 // 2 * 2 - 2, 0), max(y0 // 2 * 2 - 2, 0), min((x1 + 1) // 2 * 2 + 2, W * 2), min((y1 + 1) // 2 * 2 + 2, H * 2)]
    if x0 == 0 or y0 == 0 or x1 == W * 2 or y1 == H * 2:
        print("WARNING", name, "reaches out of the sheet")
    q = np.array(img.crop(box))
    q[q[..., 3] == 0] = 0
    Image.fromarray(q).save(OUT / f"z_{name}.png", optimize=True)
    return [box[0] // 2 - SHIFT[0], box[1] // 2 - SHIFT[1]]


if __name__ == "__main__":
    places = OUT / "z_places.json"
    known = json.loads(places.read_text()) if places.exists() else {}
    wanted = sys.argv[1:] or ["own", *HOW, *HATS]
    if "own" in wanted:
        for name, p in his_own().items():
            known[name] = save(name, large(p))
    with Pool(6) as pool:
        for name, p in pool.imap_unordered(make, [n for n in wanted if n != "own"]):
            known[name] = save(name, p)
    places.write_text("{\n" + ",\n".join(f'"{name}": {json.dumps(known[name])}' for name in sorted(known)) + "\n}\n")
