"""The tool shed: python ui/source/shed.py [names]. Six tools as the wares on the potting bench are drawn (tool_<id>.png, bare paper as
tool_<id>_dear.png, 160 x 192 each) and the shed itself (x_shed_back.png). Its chalk outlines are made from the tools, so that both always fit."""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageFilter
from scipy import ndimage
from paint import BONE, INK, MOSS, OCHRE, PAPER, PLUM, RUST, TEAL, WOOD, body, rag, ware
from pen import K, Page, curve, ellipse, move

STEEL, LEATHER, COPPER, OLD = "b9c0b4", "a4603a", "b9733f", "a8593a"


def pole(p, line, wide, color, on):
    p.pen(line, wide, INK, taper=(0, 0), press=0.1)
    p.pen(line, wide - 4.6, color if on else PAPER, taper=(0, 0), press=0.08)


def ribs(p, lines, wide, color, on):
    for q in lines:
        p.pen(q, wide, INK, taper=(0, 0), press=0.1)
        p.pen(q, wide - 3.4, color if on else PAPER, taper=(0, 0), press=0.1)


def shovel(p, x, y, on):
    pole(p, curve([(x + 13, y - 158), (x + 6, y - 110), (x - 2, y - 62)]), 11, OCHRE, on)
    grip = move([(-19, -9), (19, -10), (13, 13), (-12, 13)], x + 15, y - 164, 1, 9)
    body(p, grip, WOOD, 80, on=on)
    p.fill(move([(-9, -2), (9, -2), (6, 7), (-6, 7)], x + 15, y - 164, 1, 9), INK)
    body(p, move(curve([(-31, -40), (-10, -46), (12, -46), (32, -38), (31, 0), (20, 26), (0, 44), (-20, 27), (-31, 2)], True), x - 7, y - 47, 1, 8), TEAL, 62, on=on)
    p.pen(curve([(x - 3, y - 88), (x - 8, y - 62), (x - 9, y - 40)]), 3)
    p.pen([(x - 28, y - 70), (x - 30, y - 42)], 2.4, BONE if on else INK)


def rake(p, x, y, on):
    pole(p, curve([(x - 8, y - 2), (x - 3, y - 70), (x + 2, y - 150)]), 10, WOOD, on)
    for s in (-1, 1):
        p.pen(curve([(x + 1, y - 124), (x + s * 22 + 1, y - 136), (x + s * 34, y - 156)]), 4.6, taper=(0, 0))
    for k in range(9):
        a = x - 60 + k * 15
        long = 34 if k != 6 else 20  # stepped on, once
        q = curve([(a, y - 160), (a - 1, y - 160 + long * 0.6), (a + 4, y - 160 + long)])
        p.pen(q, 8, INK, taper=(0, 0.35), press=0.1)
        p.pen(q, 3.4, STEEL if on else PAPER, taper=(0, 0.35), press=0.1)
    body(p, move([(-70, -9), (70, -11), (72, 7), (-69, 9)], x + 1, y - 165, 1, -2), RUST, 78, on=on)
    body(p, move([(-9, -12), (9, -12), (8, 12), (-8, 12)], x + 1, y - 146), TEAL, 80, 2, on=on)


def scythe(p, x, y, on):
    pole(p, curve([(x + 24, y - 2), (x + 42, y - 52), (x + 34, y - 104), (x + 48, y - 158)]), 11, PLUM, on)
    pole(p, curve([(x + 40, y - 66), (x + 24, y - 72), (x + 16, y - 84)]), 9, PLUM, on)
    out = curve([(x + 56, y - 166), (x + 22, y - 180), (x - 26, y - 172), (x - 58, y - 134), (x - 72, y - 74)])
    back = curve([(x - 72, y - 74), (x - 46, y - 116), (x - 14, y - 141), (x + 22, y - 147), (x + 54, y - 143)])
    blade = out + back[1:]
    body(p, blade, STEEL, 40, on=on)
    p.pen(curve([(x + 40, y - 163), (x + 12, y - 168), (x - 24, y - 160), (x - 48, y - 132)]), 2)
    body(p, move([(-12, -13), (12, -13), (11, 13), (-11, 13)], x + 48, y - 154, 1, 14), OCHRE, 80, 2.2, on=on)


def trowel(p, x, y, on):
    p.pen(curve([(x + 21, y - 124), (x + 14, y - 146), (x + 24, y - 154), (x + 33, y - 144), (x + 22, y - 124)]), 2.6, taper=(0, 0))
    at = lambda q: move(q, x + 2, y - 74, 1, 19)
    p.pen(at([(0, -22), (0, 2)]), 8, INK, taper=(0, 0))
    body(p, at(curve([(-22, -2), (0, -9), (22, -2), (19, 22), (0, 54), (-19, 22)], True)), OLD, 60, on=on)
    if on:
        p.fill(rag(p, at(curve([(-17, 0), (-6, 2), (-8, 14), (-15, 20)], True)), 1), "7f4634")
        p.fill(rag(p, at(curve([(4, 18), (13, 14), (10, 30), (3, 38)], True)), 1), "7f4634")
        p.fill(rag(p, at(curve([(-6, 26), (-1, 24), (-2, 40)], True)), 1), "d79a5c")
    p.pen(at([(0, 0), (0, 24)]), 2)
    body(p, at(curve([(-9, -20), (-11, -36), (-8, -54), (8, -54), (11, -36), (9, -20)]) ), TEAL, 80, on=on)
    p.pen(at([(-10, -28), (10, -28)]), 2.4)
    for a, b in ((-34, -14), (-26, -4), (-40, 0)):  # some of it has come off
        p.fill(ellipse(x + a, y + b, 3.2, 2.2), RUST if on else INK)


def sprayer(p, x, y, on):
    p.pen(curve([(x + 26, y - 128), (x + 34, y - 164), (x + 62, y - 150), (x + 60, y - 90), (x + 64, y - 42)]), 11, INK, taper=(0, 0), press=0.05)
    p.pen(curve([(x + 26, y - 128), (x + 34, y - 164), (x + 62, y - 150), (x + 60, y - 90), (x + 64, y - 42)]), 6, MOSS if on else PAPER, taper=(0, 0), press=0.05)
    tank = curve([(x - 44, y - 44), (x - 46, y - 122), (x - 36, y - 140), (x - 18, y - 146), (x - 2, y - 138), (x + 4, y - 120), (x + 2, y - 44)])
    body(p, tank, COPPER, 74, on=on)
    glass = curve([(x + 10, y - 44), (x + 10, y - 114), (x + 16, y - 126), (x + 32, y - 126), (x + 40, y - 114), (x + 40, y - 44)])
    body(p, glass, "9dbb5c", 74, on=on)
    p.pen([(x + 17, y - 108), (x + 16, y - 66)], 3.4, BONE if on else INK)
    for b in (-116, -76):
        p.pen([(x - 47, y + b), (x + 42, y + b + 2)], 4.6, taper=(0, 0))
    body(p, move([(-52, -27), (50, -29), (53, 27), (-54, 28)], x - 3, y - 29), COPPER, 60, on=on)
    for k in (-26, 14):
        p.fill(ellipse(x + k, y - 30, 12, 12), BONE if on else PAPER)
        p.outline(ellipse(x + k, y - 30, 12, 12), 2.4)
        p.pen([(x + k, y - 30), (x + k + 7, y - 37)], 2.4, RUST if on else INK)
    body(p, move([(-6, -16), (6, -16), (4, 22), (-4, 22)], x + 65, y - 30, 1, -8), OCHRE, 80, 2.2, on=on)


def wheezer(p, x, y, on):
    # the horn, up and out to the side
    p.pen(curve([(x + 14, y - 126), (x + 20, y - 142), (x + 32, y - 148)]), 15, INK, taper=(0, 0), press=0.05)
    p.pen(curve([(x + 14, y - 126), (x + 20, y - 142), (x + 32, y - 148)]), 9, OCHRE if on else PAPER, taper=(0, 0), press=0.05)
    at = lambda q: move(q, x + 26, y - 145, 1, -14)
    body(p, at(curve([(-4, -8), (14, -13), (34, -30)]) + curve([(34, -30), (42, 2), (36, 32)]) + curve([(36, 32), (14, 13), (-4, 8)])), COPPER, 40, on=on)
    rim = at([(37 + (12 + 1.6 * math.cos(a * 7)) * math.cos(a), 1 + (32 + 2.6 * math.cos(a * 7)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)[:-1]])
    body(p, rim, OCHRE, 60, on=on)
    p.fill(at(ellipse(38, 1, 7.5, 23)), "5a3352" if on else INK)
    p.fill(at(ellipse(36, 1, 3.4, 9)), INK)
    # leather between box and lid, seen from the side
    shape = lambda dx, k=1.0: [(x + dx + a * k, y - 64 + (b + 64) * k) for a, b in ((-22, -2), (24, -2), (46, -84), (26, -128), (-24, -128), (-44, -84))]
    body(p, shape(20), PLUM, 74, on=on)
    for k, dx in enumerate((15, 9, 3)):
        q = shape(dx, 1.0 if k % 2 == 0 else 0.95)
        body(p, q, LEATHER, 74, 2.2, on=on)
        p.pen(q[1:4], 4.2, OCHRE if on else INK, taper=(0, 0))
        p.pen([(a + 2.6, b) for a, b in q[1:4]], 1.4)
    lid = shape(-10)
    body(p, lid, PLUM, 82, 3, on=on)
    inner = shape(-10, 0.80)
    p.outline(inner, 2, OCHRE if on else INK, again=0.5)
    for a in (-18, 0):
        p.pen([(x - 2 + a, y - 112), (x - 1 + a, y - 20)], 1.5)
    plate = move([(-15, -8), (15, -9), (15, 8), (-15, 9)], x - 10, y - 86, 1, -3)
    body(p, plate, OCHRE, 60, 2, on=on)
    p.pen(curve([(x - 19, y - 85), (x - 14, y - 88), (x - 9, y - 84), (x - 2, y - 87)]), 1.6)
    p.fill(ellipse(x - 10, y - 50, 4, 4), INK)
    p.fill([(x - 11, y - 50), (x - 8, y - 50), (x - 6, y - 37), (x - 13, y - 37)], INK)


TOOLS = {"shovel": shovel, "rake": rake, "scythe": scythe, "trowel": trowel, "sprayer": sprayer, "wheezer": wheezer}
SIZE = 1.25  # so much larger they hang here than on the bench
PLACES = {"shovel": (36, 150), "rake": (226, 150), "scythe": (416, 150), "trowel": (606, 150), "sprayer": (820, 153), "wheezer": (1020, 153)}  # upper left corner of each picture
PEGS = {"shovel": [(95, 21)], "rake": [(44, 32), (118, 32)], "scythe": [(100, 53), (134, 50)], "trowel": [(104, 32)]}  # in the picture


W, H = 2560, 1440  # the shed is painted at the size it is saved in


def cloud(r, h, w, qy, qx):
    """Soft noise, stretched as you like."""
    small = r.normal(0, 1, (int(h / qy) + 3, int(w / qx) + 3)).astype(np.float32)
    return np.asarray(Image.fromarray(small).resize((w, h), Image.BICUBIC))


def shadow(mask, dx, dy, blur, much):
    return 1 - much * ndimage.shift(ndimage.gaussian_filter(mask, blur), (dy, dx), order=1, mode="nearest")[..., None]


def wood(long, wide, color, seed, knots=()):
    """An old board, `long` down and `wide` across: fibres that run round the knots, cracks, light from the upper left. Knots: (along, across, size)."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:long, 0:wide].astype(np.float32)
    x += cloud(r, long, wide, 260, 400) * 7
    dark = np.zeros((long, wide), np.float32)
    for ky, kx, size in knots:
        d, near = x - kx, np.exp(-((y - ky) / (size * 2.6)) ** 2)
        far = np.hypot(d, (y - ky) * 0.62)
        x = kx + np.sign(d) * np.maximum(np.abs(d) - size * near * np.clip(1.6 - np.abs(d) / (size * 3), 0, 1), 0) + 0.35 * far * near * np.clip(1 - far / (size * 1.6), 0, 1)
        dark += 0.55 * np.clip(1.15 - far / size, 0, 1) ** 0.6
    height = np.zeros((long, wide), np.float32)
    for q, much in ((260, 0.5), (90, 0.5), (34, 0.45)):
        fibres = np.asarray(cloud(r, long, wide * 2, q * 5, 3.2 + q / 26))
        height += much * ndimage.map_coordinates(fibres, (y, np.clip(x + wide / 2, 0, wide * 2 - 1)), order=1)
    fine = cloud(r, long, wide, 60, 1.6)
    grey = ndimage.sobel(height, 1) * 0.055 + ndimage.sobel(height, 0) * 0.02
    crack = np.clip(-height - 1.35, 0, 1)
    light = 1 + 0.05 * fine + 0.10 * height + np.clip(grey, -0.30, 0.30) + 0.07 * cloud(r, long, wide, 220, 90) - 0.55 * crack - dark
    tint = 1 + cloud(r, long, wide, 300, 120)[..., None] * np.array([0.014, 0.0, -0.018])
    return np.array(color, np.float32) * tint * np.clip(light, 0.18, 1.5)[..., None]


def stained(r, wall, x, y, rx, ry, much):
    """Where it has rained in: darker, with a rim."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    far = np.hypot((xx - x) / rx, (yy - y) / ry) + 0.13 * cloud(r, H, W, 120, 120) + 0.035 * cloud(r, H, W, 26, 26)
    inside, rim = np.clip((1 - far) * 28, 0, 1), np.exp(-((far - 0.985) / 0.022) ** 2)
    return wall * (1 - (inside * much + rim * much * 0.9)[..., None] * np.array([0.8, 0.95, 1.15]))


def outlines(name):
    """What a tool covers, and the chalk line somebody has drawn round it, so that it finds its way home."""
    seen = ware(TOOLS[name], True).seen
    k = SIZE * 2 / K
    seen = seen.resize((int(seen.width * k), int(seen.height * k)), Image.LANCZOS)
    seen.paste(0, (0, int(168 * SIZE * 2), seen.width, seen.height)) if name == "trowel" else None  # not round what has come off
    if name == "rake":  # nor round every tooth
        small = seen.resize((seen.width // 2, seen.height // 2)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))
        seen = ImageChops.lighter(seen, small.resize(seen.size, Image.LANCZOS))
    whole = Image.new("L", (W, H), 0)
    whole.paste(seen, tuple(int(v * 2) for v in PLACES[name]))
    whole = whole.filter(ImageFilter.GaussianBlur(4.5)).point(lambda v: 255 if v > 70 else 0)
    ring = ImageChops.subtract(whole.filter(ImageFilter.MaxFilter(11)), whole.filter(ImageFilter.MaxFilter(3))).filter(ImageFilter.GaussianBlur(0.9))
    return np.asarray(whole, np.float32) / 255, np.asarray(ring, np.float32) / 255


def back():
    """Hooks for four tools on the left, a shelf at 386 for two machines on the right, earth for the writing from 582 on.
    The paper above, the earth below and the irons under the shelf are those of the potting bench."""
    r = np.random.default_rng(77)
    bench = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", "bench_back.png")).convert("RGB"), np.float32)
    wall = np.zeros((H, W, 3), np.float32)
    lay = lambda under, color, alpha: under * (1 - alpha[..., None]) + np.array(color, np.float32) * alpha[..., None]
    # boards, none quite like the next; never two knots on one level, or the wall has eyes
    x, n, gaps, nails, knots = -40, 0, [], [], [964, 1088, 940, 1040, 905]
    while x < W:
        w = int(r.integers(150, 206))
        here = [(knots.pop(), w * r.uniform(0.35, 0.65), r.uniform(13, 19))] if knots and n % 3 == 1 else []
        tone = np.array([(119, 110, 103), (108, 103, 101), (125, 114, 102), (112, 103, 99)][int(r.integers(4))]) * r.uniform(0.92, 1.04)
        board = wood(H, w, tone, 100 + n, here)
        edge = np.minimum(np.arange(w), np.arange(w)[::-1])
        board *= (1 - 0.38 * np.exp(-edge / 7.0))[None, :, None]
        a, b = max(x, 0), min(x + w, W)
        wall[:, a:b] = board[:, a - x:b - x]
        gaps.append(x + w)
        nails += [(x + w * r.uniform(0.42, 0.58), 232 + r.uniform(-5, 5)), (x + w * r.uniform(0.42, 0.58), 938 + r.uniform(-6, 6))]
        x, n = x + w, n + 1
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for g in gaps:
        bend = g + cloud(r, H, 1, 240, 1)[:, :1] * 2.6
        wide = 3.2 + 1.1 * cloud(r, H, 1, 90, 1)[:, :1]
        s = slice(max(g - 24, 0), min(g + 24, W))
        if s.stop > s.start:
            d = np.abs(xx[:, s] - bend)
            wall[:, s] *= (1 - 0.88 * np.clip(wide - d + 0.5, 0, 1))[..., None]
            wall[:, s] *= (1 + 0.28 * np.exp(-((xx[:, s] - bend - wide - 2) / 1.6) ** 2))[..., None]
    for spot in ((200, 1010, 330, 210, 0.17), (1530, 170, 300, 230, 0.16), (2360, 960, 260, 250, 0.18), (1010, 1130, 330, 120, 0.15)):
        wall = stained(r, wall, *spot)
    for x, y in nails:  # rusty, and it has run
        run = np.exp(-((xx - x - 1.5 * np.sin(yy / 17)) / 4.5) ** 2) * np.clip((yy - y) / 6, 0, 1) * np.exp(-np.clip(yy - y, 0, None) / 34)
        wall = lay(wall, (74, 44, 30), 0.42 * run)
        d = np.hypot(xx - x, yy - y)
        wall *= (1 - 0.5 * np.clip(1.6 - np.hypot(xx - x - 2, yy - y - 3) / 6, 0, 1))[..., None]
        wall = lay(wall, (104, 62, 42), np.clip(5.6 - d, 0, 1))
        wall = lay(wall, (178, 122, 86), 0.7 * np.clip(2.6 - np.hypot(xx - x + 1.6, yy - y + 1.8), 0, 1))
    # the light comes in from the upper left, where the door is; the corners stay dark
    beam = np.clip(1 - np.abs((xx - 760 + (yy - 200) * 0.42) / 760), 0, 1)
    glow = 0.95 + 0.44 * beam ** 1.3 + 0.05 * cloud(r, H, W, 420, 420)
    corners = 1 - 0.58 * np.clip(np.hypot((xx / W - 0.47) / 0.62, (yy / 1160 - 0.52) / 0.80) - 0.58, 0, 1) ** 1.15
    wall *= (glow * corners)[..., None] * (1 + (glow - 1.05)[..., None] * np.array([0.22, 0.06, -0.20]))
    for name in TOOLS:
        whole, ring = outlines(name)
        wall *= (1 - 0.20 * ndimage.gaussian_filter(whole, 5))[..., None]  # paler all round: it has hung here for years
        dust = np.clip(0.72 + 0.42 * cloud(r, H, W, 5, 5) + 0.30 * cloud(r, H, W, 34, 34), 0, 1)
        wall = lay(wall, (226, 217, 194), ring * dust * 0.80)
        wall = lay(wall, (226, 217, 194), ndimage.gaussian_filter(ring, 6) * 0.22)
    # a cobweb in the corner
    p = Page(1280, 720, None, 5)
    ray = lambda k, d: (1284 - math.cos(math.radians(6 + k * 17)) * d, 92 + math.sin(math.radians(6 + k * 17)) * d * 0.9)
    for k in range(6):
        p.pen([ray(k, 0), ray(k, 112)], 1.2, taper=(0, 0.3))
    for d in (30, 54, 80):
        p.pen(curve([ray(k / 2, d * (1 if k % 2 == 0 else 0.88)) for k in range(11)]), 1.0, taper=(0, 0))
    wall = lay(wall, (196, 188, 172), np.asarray(p.seen.resize((W, H), Image.LANCZOS), np.float32) / 255 * 0.6)
    for name, spots in PEGS.items():  # turned wood, shiny with use
        for a, b in spots:
            x, y = (PLACES[name][0] + a * SIZE) * 2, (PLACES[name][1] + b * SIZE) * 2
            wall *= (1 - 0.62 * np.clip(1.35 - np.hypot(xx - x - 7, yy - y - 11) / 19, 0, 1) ** 1.2)[..., None]
            d = np.hypot(xx - x, yy - y) / 15.5
            ball = np.clip(0.72 - 0.42 * ((xx - x) + (yy - y) * 1.2) / 22 - 0.25 * d ** 3 + 0.05 * np.sin(yy * 0.9 + xx * 0.25), 0.15, 1.4)
            knob = np.array([172, 122, 72], np.float32) * ball[..., None] + 120 * np.exp(-(np.hypot(xx - x + 5, yy - y + 6) / 3.4) ** 2)[..., None]
            wall = lay(wall, (30, 20, 16), np.clip((1.10 - d) * 15, 0, 1))
            m = np.clip((1 - d) * 15, 0, 1)[..., None]
            wall = wall * (1 - m) + knob * m
    # the irons, cut out of the bench, then the shelf on them
    iron = bench[536:652, 1284:1328]
    m = ndimage.gaussian_filter(ndimage.binary_opening(ndimage.binary_closing(iron[..., 0] - iron[..., 1] > 13, iterations=2), iterations=1).astype(np.float32), 0.7)
    for x in (1700, 2016, 2352):
        full = np.zeros((H, W), np.float32)
        full[790:790 + m.shape[0], x:x + m.shape[1]] = m
        wall *= shadow(full, 5, 7, 6, 0.55)
        part = wall[790:790 + m.shape[0], x:x + m.shape[1]]
        part[:] = part * (1 - m[..., None]) + iron * m[..., None] * 0.92
    long, thick = 846, 38
    shelf = np.swapaxes(wood(long, thick, (142, 108, 80), 9, [(610, 21, 7)]), 0, 1)
    shelf *= np.interp(np.arange(thick), [0, 3, 7, 28, thick - 1], [1.45, 1.3, 1.02, 0.92, 0.5])[:, None, None]
    ends = np.random.default_rng(3).uniform(0, 1, (2, thick // 4 + 1)).repeat(4, 1)[:, :thick] * 9
    m = np.clip(np.minimum(np.arange(long)[None] - ends[0][:, None], long - 1 - ends[1][:, None] - np.arange(long)[None]), 0, 1).astype(np.float32)
    lip = np.round(np.linspace(3, -3, long) + 1.5 * cloud(np.random.default_rng(4), 1, long, 1, 90)[0]).astype(int)
    full, face = np.zeros((H, W), np.float32), np.zeros_like(wall)
    for k in range(long):
        full[768 + lip[k]:768 + lip[k] + thick, 1618 + k] = m[:, k]
        face[768 + lip[k]:768 + lip[k] + thick, 1618 + k] = shelf[:, k]
    wall *= shadow(full, 6, 16, 9, 0.62)
    wall = wall * (1 - full[..., None]) + face * full[..., None]
    # earth, with what grows along the foot of a wall
    q = bench[..., 0], bench[..., 1], bench[..., 2]
    soil = ((q[0] - q[1] > 5) & (q[1] > q[2] - 1) & (q[0] < 112)).astype(np.float32)
    run = ndimage.uniform_filter1d(soil, 25, axis=0, origin=-12)
    top = ndimage.maximum_filter1d(1112 + np.argmax(run[1112:1200] > 0.95, axis=0), 9).astype(np.float32)
    top = ndimage.gaussian_filter1d(np.clip(top, 1138, 1180), 3) + 5 + 2.5 * cloud(r, 1, W, 1, 14)[0] + 1.5 * cloud(r, 1, W, 1, 5)[0]
    wall *= (1 - 0.55 * np.exp(-np.clip(top[None] - yy, 0, None) / 26))[..., None]
    p = Page(1280, 720, None, 8)
    for k in range(430):
        x = p.rng.uniform(-10, 1290)
        if math.sin(x / 61) + math.sin(x / 23 + 2) < p.rng.uniform(-1.6, 1.2):
            continue
        y, tall, lean = top[int(min(max(x * 2, 0), W - 1))] / 2 + 3, p.rng.uniform(7, 21), p.rng.uniform(-9, 9)
        p.pen(curve([(x, y), (x + lean * 0.3, y - tall * 0.6), (x + lean, y - tall)]), p.rng.uniform(1.0, 1.9), p.rng.choice(("33361f", "45462a", "57502f", "2a2a1c")), taper=(0, 0.8))
    m = np.asarray(p.seen.resize((W, H), Image.LANCZOS), np.float32) / 255
    wall = wall * (1 - m[..., None]) + np.asarray(p.img.resize((W, H), Image.LANCZOS), np.float32) * m[..., None]
    m = np.clip(yy - top[None], 0, 1)[..., None]
    wall = wall * (1 - m) + bench * m
    # the paper: its three sheets, and the second one again where the bench has other wallpaper
    dark = bench[120:215].max(-1) < 76
    torn = np.where(dark.any(0), 120 + np.argmax(dark, axis=0), 165)
    source = np.concatenate([np.arange(1813), np.arange(640, 1262), np.arange(2560 - 1813 - 622) + 90])[:W]
    lift = np.zeros(W)
    for seam in (1813, 2435):  # their edges meet
        step = torn[source[seam]] - torn[source[seam - 1]]
        lift[seam:] += -step * np.exp(-(np.arange(W - seam)) / 170.0)
    rows = np.arange(220)[:, None] - lift[None]
    paper = np.stack([ndimage.map_coordinates(bench[..., c], (np.abs(rows), np.broadcast_to(source[None], rows.shape)), order=1) for c in range(3)], -1)
    for seam in (1813, 2435):  # a fold, as between the other sheets
        d = np.arange(W)[None] - seam - 1.2 * np.sin(np.arange(220)[:, None] / 31)
        paper *= (1 - 0.30 * np.exp(-(d / 2.0) ** 2) + 0.12 * np.exp(-((d - 4) / 2.0) ** 2))[..., None]
    m = np.zeros((H, W), np.float32)
    m[:220] = np.clip((torn[source] + lift)[None] - np.arange(220)[:, None], 0, 1)
    wall *= shadow(m, 4, 9, 7, 0.72)
    wall[:220] = wall[:220] * (1 - m[:220, :, None]) + paper * m[:220, :, None]
    wall *= 1 + 0.018 * r.normal(0, 1, (H, W, 1)) * (yy < top[None])[..., None]  # grain
    return Image.fromarray(np.clip(wall, 0, 255).astype(np.uint8))


PICTURES = {"x_shed_back": back}
for name, draw in TOOLS.items():
    PICTURES["tool_" + name] = lambda draw=draw: ware(draw, True)
    PICTURES["tool_" + name + "_dear"] = lambda draw=draw: ware(draw, False)

if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures")
    for name in sys.argv[1:] or PICTURES:
        PICTURES[name]().save(os.path.join(folder, name + ".png"))
        print(name, flush=True)
