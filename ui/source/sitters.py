"""Who sat for the missing pictures: python ui/source/sitters.py. Paints the canvases (216 x 304, without a frame) that scene_props.py hangs in gilt."""
import math
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter
import doll
from doll import CUTS, blob, coat, dot, poly
from nib import INK, Sheet, place, rgb, spline
from undertaker import SHIRT, SHIRT2, SKIN, SKIN2, oval

W, H = 148, 208
SKINS = {"duke": ("d3b48a", "9c7a66"), "widow": (SKIN, SKIN2), "morell": ("dcb9a0", "a87f80"), "count": ("cdc7b4", "94899a")}


def canvas(seed, near, far):
    """The backdrop: dark, warmer behind the head, brushed on crosswise."""
    s = Sheet(W, H, seed=seed, shift=(-127, -108))
    whole = s.mask([(120, 100), (290, 100), (290, 330), (120, 330)])
    s.lay(whole, far)
    for r, c in ((86, 0.35), (70, 0.4), (54, 0.45)):
        s.lay(s.mask(spline(oval(201, 172, r, r * 1.12)[0])).filter(ImageFilter.GaussianBlur(26)), near, c)
    for k in range(46):
        x, y = 122 + s.rng.uniform(0, 156), 104 + s.rng.uniform(0, 216)
        s.line([(x, y), (x + 16, y - 11 + s.rng.uniform(-3, 3)), (x + 34, y - 20)], 0.4, 1.7, 0.3, ink=near if k % 2 else far)
    return s


def neck(s, skin, w=15):
    s.rod([(201, 226), (201, 210), (201, 190)], (w + 2, w, w), *skin, 6, 0.8)


def eyes(s, at, spots, lid, look=(0, 2), brow=None):
    """Two that have seen the painter's bill: (x, y, radius, how far shut)."""
    for x, y, r, shut in spots:
        s.lay(s.mask(spline(at(oval(x, y + 1, r * 1.3, r * 1.3)[0]))), lid)
        ball = blob(s, *at([(x, y)])[0], r, r * 0.94, "f1ead2", None, 0, 0, (0.8, 1.6), 0)
        dot(s, *at([(x + look[0], y + look[1])])[0], r * 0.32, INK, ball)
        edge = y - r + 2 * r * shut
        s.form([at([(x - r - 1.6, y + r * 0.2), (x, y - r * 1.35), (x + r + 1.6, y + r * 0.2)]), at([(x + r + 1.6, y + r * 0.2), (x, edge + 1), (x - r - 1.6, y + r * 0.2)])], lid, None, 0, 0, (0.8, 1.6))
        s.line(at([(x - r - 1.6, y + r * 0.2), (x, edge + 1), (x + r + 1.6, y + r * 0.2)]), 1.2, 2.8, 1.2)


def duke():
    """The First Gardener: straw hat, a beard things could grow in, sorry."""
    s = canvas(301, "7d7b52", "3c3b2e")
    skin = SKINS["duke"]
    coat(s, CUTS["gardener_smock"])
    at = place(201, 172, 0.92, -3)
    for side in (1, -1):
        blob(s, *at([(side * 37, 6)])[0], 7, 10, *skin, 3)
    s.form([at([(-34, -26), (-38, 4), (-30, 30)]), at([(-30, 30), (0, 48), (30, 30)]), at([(30, 30), (38, 4), (34, -26)]), at([(34, -26), (0, -34), (-34, -26)])], *skin, 7, 1.4, (1.2, 3.8), more=[at([(-44, -34), (44, -34), (40, -12), (0, -8), (-42, -12)])])
    eyes(s, at, ((-14, -1, 8, 0.42), (15, -1, 8, 0.42)), "a9826a", (0, 3))
    s.form([at([(-36, 14), (-46, 40), (-30, 64)]), at([(-30, 64), (-20, 60), (-14, 76)]), at([(-14, 76), (-2, 66), (8, 80)]), at([(8, 80), (16, 62), (30, 66)]), at([(30, 66), (46, 40), (36, 14)]), at([(36, 14), (18, 20), (0, 18), (-18, 20), (-36, 14)])], "d6cdb6", "a1968c", 8, 1.6, (1.1, 3.8))
    for x0, x1 in ((-26, -30), (-13, -14), (4, 4), (16, 17), (28, 31)):
        s.line(at([(x0, 34), ((x0 + x1) / 2 + 2, 46), (x1, 58)]), 0.4, 1.7, 0.4)
    for side in (1, -1):  # moustache, and brows of the same make
        s.lock(at([(side * 2, 17), (side * 18, 20), (side * 32, 32)]), 14, "e2dac5", "a1968c")
        s.lock(at([(side * 4, -13), (side * 16, -18), (side * 30, -9)]), 9, "e2dac5", "a1968c")
    blob(s, *at([(0, 9)])[0], 9, 11, "c08a6c", "8f5e55", 4)
    s.line(at([(-6, 30), (0, 28), (6, 30)]), 0.8, 2.4, 0.8)
    # a sprout has moved in
    s.lock(at([(20, 54), (24, 44), (33, 40)]), 7, "7f8f4c", "56663a")
    s.lock(at([(20, 54), (15, 44), (17, 36)]), 6, "7f8f4c", "56663a")
    s.form([at([(-70, -16), (-34, -30), (0, -33), (36, -30), (70, -19)]), at([(70, -19), (40, -13), (0, -14), (-40, -11), (-70, -16)])], "b99a58", "7d6438", 6, 1.6, (1.1, 3.8))
    s.form([at([(-35, -25), (-30, -54), (0, -60), (31, -55), (36, -26)]), at([(36, -26), (0, -20), (-35, -25)])], "b99a58", "7d6438", 8, 1.6, (1.1, 3.8))
    s.form([at([(-35, -25), (-34, -35)]), at([(-34, -35), (0, -31), (35, -36)]), at([(35, -36), (36, -26)]), at([(36, -26), (0, -20), (-35, -25)])], "64784a", "465636", 4, 0, (0.8, 2.4))
    for k in range(6):
        s.line(at([(-60 + k * 22, -21 - (4 if 0 < k < 5 else 0)), (-54 + k * 22, -14)]), 1.2, 0.4)
    s.line(at([(16, -58), (24, -50), (20, -42)]), 1.6, 0.8)
    return s


def widow():
    """The Ninth Husband: the painter got as far as this when he left."""
    s = canvas(302, "77707c", "3b3743")
    raw, pencil = "d2c3a0", "5b5148"
    coat(s, CUTS["groom_tails"])
    # nothing but primed canvas from here down, and round his right side
    edge = [(110, 236), (134, 226), (150, 244), (166, 238), (180, 262), (196, 254), (212, 276), (232, 268), (246, 286), (262, 276), (300, 290), (300, 340), (100, 340), (110, 236)]
    left = [(100, 100), (138, 100), (131, 128), (142, 152), (133, 182), (143, 204), (132, 236), (100, 250), (100, 100)]
    for q in (edge, left):
        s.lay(s.mask(spline(q)), raw)
    for k in range(30):  # dry brush at the border
        x = 112 + k * 5.6
        y = 232 + (x - 110) * 0.29
        s.line([(x, y - 6), (x + 3, y + 4), (x + 1, y + 10 + 9 * (k % 3))], 2.6, 1.8, 0.4, ink=("7d8c98", "3b3743", "56636f")[k % 3])
    for pts in ([(152, 246), (134, 288), (128, 326)], [(168, 262), (174, 296), (168, 326)], [(228, 280), (238, 326)], [(202, 270), (203, 326)], [(262, 280), (276, 304), (292, 318)], [(174, 300), (202, 308), (230, 300)], [(126, 250), (118, 280), (114, 326)]):
        s.line(pts, 0.5, 1.5, 0.4, ink=pencil)
    at = place(202, 168, 0.94, 3)
    neck(s, SKINS["widow"], 13)
    doll.CUTS["groom_tails"].last(s, s.mask([(0, 0), (1, 0), (1, 1)]), [], False)
    face = s.form([at([(-30, -30), (-33, 2), (-22, 30)]), at([(-22, 30), (0, 50), (22, 30)]), at([(22, 30), (33, 2), (30, -30)]), at([(30, -30), (0, -42), (-30, -30)])], *SKINS["widow"], 7, 1.4, (1.2, 3.8))
    # one half of him is done
    s.lay(ImageChops.multiply(s.mask(at([(-4, -60), (-60, -60), (-60, 60), (-4, 60), (-9, 30), (-1, 14), (-7, -8), (2, -30)])), face), "dccdaa")
    eyes(s, at, ((14, 0, 8.5, 0.30),), "a58aa0", (-3.5, 2))
    s.line(at([(6, -17), (15, -24), (26, -17)]), 1.2, 4.4, 1.0)
    for pts in ([(-3, -44), (-2, 0), (0, 48)], [(-34, 1), (0, 3), (-2, 3)], [(-26, 27), (-12, 29), (0, 29)]):
        s.line(at(pts), 0.6, 1.3, 0.5, ink=pencil)
    for r in (8.5, 7.6):
        s.line(at(oval(-14, 0, r, r * 0.9)[0]), 0.9, 0.9, ink=pencil)
    s.line(at([(1, 2), (6, 14), (0, 17)]), 0.8, 2.2, 0.8)
    s.line(at([(-2, 29), (7, 27.5), (16, 31)]), 0.8, 2.6, 0.8)
    s.line(at([(9, 37), (13, 41)]), 0.6, 1.2, 0.4)  # sweat, or paint
    s.lock(at([(26, -20), (31, -14), (30, -8)]), 5, "a9b8c0", "7f909a")
    s.form([at([(-2, -46), (18, -50), (34, -38), (35, -12)]), at([(35, -12), (30, -22), (22, -30), (-2, -34)]), at([(-2, -34), (-2, -46)])], "6e4f3a", "46302a", 6, 1.2, (1, 3.4))
    for k in range(6):
        s.line(at([(-4 - k * 5, -44 + k * 2.6), (-12 - k * 4.4, -34 + k * 4)]), 1.3, 0.4, ink=pencil)
    s.line(at([(-4, -46), (-22, -44), (-34, -30), (-35, -8)]), 0.5, 1.4, 0.4, ink=pencil)
    return s


def morell():
    """The Company Cook: decorated by the enemy, and wearing it."""
    s = canvas(303, "8a6a50", "42312c")
    skin = SKINS["morell"]
    coat(s, CUTS["cook_apron"])
    at = place(201, 178, 0.98, 2)
    for side in (1, -1):
        blob(s, *at([(side * 43, 2)])[0], 7, 9, *skin, 3)
    face = s.form([at([(-30, -34), (-40, -8), (-48, 18), (-40, 38)]), at([(-40, 38), (-20, 50), (0, 48), (22, 50), (42, 37)]), at([(42, 37), (49, 18), (40, -8), (30, -34)]), at([(30, -34), (0, -38), (-30, -34)])], *skin, 8, 1.6, (1.2, 4.0), more=[at([(-40, -40), (40, -40), (36, -20), (0, -17), (-38, -20)])])
    s.line(at([(-22, 41), (0, 44), (24, 41)]), 0.5, 2.0, 0.5, clip=face)
    eyes(s, at, ((-15, -5, 7, 0.55), (16, -6, 8.5, 0.34)), "b0837a", (2, 2))
    s.line(at([(-28, -14), (-15, -16), (-5, -9)]), 1.2, 4.6, 2.6)
    s.line(at([(6, -14), (17, -23), (30, -18)]), 2.2, 4.6, 1.0)
    for side in (1, -1):
        s.lock(at([(side * 1, 16), (side * 16, 14), (side * 30, 20), (side * 36, 10)]), 9, "4d3a34", "2f2322")
    blob(s, *at([(1, 6)])[0], 11, 9, "c98f7a", "94605c", 4)
    s.line(at([(-13, 28), (0, 25), (14, 29)]), 0.8, 2.8, 0.8)
    s.line(at([(-34, 6), (-28, 14), (-31, 22)]), 0.5, 1.8, 0.5)  # a ladle did that
    for t in (9, 14, 19):
        s.line(at([(-35, t), (-27, t - 1)]), 1.4, 0.8)
    s.form([at([(-36, -28), (-58, -44), (-50, -62), (-30, -62)]), at([(-30, -62), (-16, -76), (2, -68)]), at([(2, -68), (24, -78), (36, -62)]), at([(36, -62), (58, -58), (56, -40), (34, -28)]), at([(34, -28), (0, -34), (-36, -28)])], "e4dcc6", "aba08d", 9, 2, (1.2, 4.0))
    s.form([at([(-34, -24), (-36, -40)]), at([(-36, -40), (0, -46), (35, -40)]), at([(35, -40), (33, -24)]), at([(33, -24), (0, -30), (-34, -24)])], "e4dcc6", "aba08d", 5, 1, (1.0, 3.2))
    for x in (-18, 4, 22):
        s.line(at([(x, -46), (x * 1.3, -60)]), 1.8, 0.5)
    for k, c in enumerate(("a55a4a", "6f7f8c", "8a8a4e")):  # the medals: tin lids on ribbon
        x = 176 + k * 9
        poly(s, [(x - 3, 246), (x + 3, 246), (x + 3, 255), (x - 3, 255)], c, None, 0, 0, (0.6, 1.4))
        blob(s, x, 259, 4.4, 4.4, "c0a052", "7f6638", 2, 0, (0.8, 1.6))
    return s


def count():
    """The Butler, Before the Dust: every hair where he put it."""
    s = canvas(304, "6d6478", "2f2a36")
    skin = SKINS["count"]
    coat(s, CUTS["old_livery"])
    neck(s, ("e8dfc8", "b3a688"), 16)
    at = place(201, 160, 0.96, -2)
    for side in (1, -1):
        blob(s, *at([(side * 26, 6)])[0], 5, 9, *skin, 3)
    face = s.form([at([(-25, -32), (-27, 0), (-20, 30), (-13, 48)]), at([(-13, 48), (0, 54), (13, 48)]), at([(13, 48), (20, 30), (27, 0), (25, -32)]), at([(25, -32), (0, -42), (-25, -32)])], *skin, 6, 1.4, (1.2, 3.8))
    for side in (1, -1):  # cheeks one could keep spoons in
        s.line(at([(side * 22, 14), (side * 15, 24), (side * 14, 34)]), 0.5, 2.2, 0.5, clip=face)
    eyes(s, at, ((-11, 0, 7, 0.52), (12, 0, 7, 0.52)), "9a8c9c", (0, 2.4))
    s.line(at([(-21, -12), (-11, -18), (-4, -13)]), 1.0, 3.2, 1.0)
    s.line(at([(5, -17), (13, -25), (23, -19)]), 1.0, 3.2, 1.0)
    s.line(at([(2, -4), (6, 12), (8, 19), (0, 21)]), 0.8, 2.0, 2.4, 0.8)
    s.line(at([(-9, 33), (0, 31.5), (10, 33)]), 0.8, 2.4, 0.8)
    s.line(at([(-4, 43), (4, 43)]), 0.5, 1.2, 0.5)
    s.form([at([(-28, 2), (-33, -22), (-24, -46), (-2, -52)]), at([(-2, -52), (22, -50), (34, -26), (28, 2)]), at([(28, 2), (24, -18), (14, -32), (-8, -36)]), at([(-8, -36), (-22, -26), (-28, 2)])], "574c5c", "352d3b", 6, 1.8, (1.1, 3.8))
    s.line(at([(-8, -36), (-7, -46), (-4, -51)]), 1.0, 2.2, 0.8, ink="8f8694")
    for x in (4, 13, 21):
        s.line(at([(x - 8, -48), (x + 2, -42), (x + 5, -30)]), 0.4, 1.6, 0.4, ink="8f8694")
    return s


def aged(img, cracks=0.8, seed=5):
    """Old varnish: browner towards the edge, crackled."""
    import numpy as np
    r = np.random.default_rng(seed)
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    d = np.maximum(np.abs(x / w - 0.5), np.abs(y / h - 0.5)) * 2
    k = np.clip((d - 0.55) / 0.45, 0, 1)[..., None] ** 1.6 * 0.42
    a = a * (1 - k) + np.array([44, 30, 30]) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    for f in (duke, widow, morell, count):
        s = f()
        aged(s.img.resize((W * 2, H * 2), Image.LANCZOS)).save(out / f"canvas_{f.__name__}.png")
