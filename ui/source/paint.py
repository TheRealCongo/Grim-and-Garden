"""Paints every picture of the menus and the HUD: a scratchy nib, solid black ink, loose patches of colour.
python paint.py [picture ...]      without names it paints them all into ui/pictures"""
import math, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from pen import K, Page, curve, ellipse, move, resample, rgb

PAPER, INK, SOIL, SCRATCH = "d8c8a0", "1d1620", "2b1f2d", "6d5668"
PLUM, RUST, MOSS, OCHRE, TEAL, BONE = "80577a", "a04526", "747b45", "c99b48", "5f8283", "e9dcb8"
WOOD, LILAC, SAND, WALL, HOLLOW = "8a5b3c", "a06a9c", "d3b679", "694864", "3b2a38"
SIGN = "C:/Windows/Fonts/BRITANIC.TTF"


def rag(p, line, size=3.0):
    """A torn or brushed edge."""
    return [(x + p.rng.uniform(-size, size), y + p.rng.uniform(-size, size)) for x, y in resample(line + [line[0]], 9)]


def tree(p, x, y, long, angle=-90, width=16, color=INK, depth=0):
    """Bare and jagged; grows by itself."""
    r, pts, a = p.rng, [(x, y)], angle
    for i in range(4):
        a += r.uniform(-16, 16)
        x += math.cos(math.radians(a)) * long / 4
        y += math.sin(math.radians(a)) * long / 4
        pts.append((x, y))
    line = resample(curve(pts), 4)
    n, end = len(line), width * 0.62
    left, right = [], []
    for i, (px, py) in enumerate(line):
        q = line[min(i + 1, n - 1)] if i < n - 1 else (2 * px - line[i - 1][0], 2 * py - line[i - 1][1])
        d = math.dist((px, py), q) or 1
        nx, ny = -(q[1] - py) / d, (q[0] - px) / d
        half = (width + (end - width) * i / n) / 2 + r.uniform(-0.3, 0.3)
        if depth == 0:
            half += width * 0.5 * max(0, 1 - i / 9) ** 2
        left.append((px + nx * half, py + ny * half))
        right.append((px - nx * half, py - ny * half))
    p.fill(left + right[::-1], color)
    if width > 1.6 and depth < 6:
        for k in range(2 if depth else 3):
            tree(p, x, y, long * r.uniform(0.55, 0.85), a + r.uniform(18, 62) * (1 if k % 2 else -1), end * r.uniform(0.6, 0.95), color, depth + 1)
        if depth < 3:
            m = line[int(n * r.uniform(0.45, 0.75))]
            tree(p, m[0], m[1], long * 0.4, a + r.choice([-70, 70]), width * 0.3, color, depth + 2)
    elif depth and r.random() < 0.55:
        leaf(p, x, y, r.uniform(4, 7), r.uniform(0, 180), r.choice([RUST, RUST, OCHRE]))


def leaf(p, x, y, size, turn, color):
    p.fill(move([(-1, 0), (-0.2, -0.5), (1, 0), (-0.1, 0.5)], x, y, size, turn), color)


def grave(p, x, y, size, turn=0, kind=0, wash=TEAL):
    shape = [curve([(-0.5, 0), (-0.46, -1.0), (-0.2, -1.42), (0.22, -1.4), (0.47, -0.95), (0.5, 0)]),
             [(-0.16, 0), (-0.13, -0.8), (-0.5, -0.84), (-0.48, -1.1), (-0.12, -1.07), (-0.1, -1.5), (0.14, -1.5), (0.13, -1.06), (0.5, -1.1), (0.48, -0.82), (0.15, -0.8), (0.18, 0)],
             [(-0.4, 0), (-0.55, -1.0), (-0.22, -1.6), (0.24, -1.58), (0.5, -0.95), (0.38, 0)]][kind]
    s = move(shape, x, y, size, turn)
    p.fill(s, BONE)
    p.fill(move(shape, x + 3, y + 1, size, turn), wash, 0.55)
    with p.inside(s):
        p.hatch(move([(0.12, 0), (0.16, -1.7), (0.7, -1.7), (0.7, 0)], x, y, size, turn), 62 + turn, 3.6, 1.0)
    p.outline(s, 2.6)
    if kind != 1 and size > 22:
        for k in range(3):
            p.pen(move([(-0.26, -0.95 + k * 0.17), (0.08 - 0.05 * k, -0.96 + k * 0.17)], x, y, size, turn), 1.3)


def coffin(x, y, w, h, turn=0):
    """Lying on its side, head to the left."""
    return move([(-0.5 * w, -0.26 * h), (-0.37 * w, -0.5 * h), (0.5 * w, -0.34 * h), (0.5 * w, 0.34 * h), (-0.37 * w, 0.5 * h), (-0.5 * w, 0.26 * h)], x, y, 1, turn)


def tower(p, x, y):
    """A chapel no builder would sign."""
    body = [(x - 24, y), (x - 15, y - 120), (x + 6, y - 215), (x + 40, y - 212), (x + 34, y - 118), (x + 40, y)]
    roof = [(x - 6, y - 208), (x + 34, y - 340), (x + 54, y - 204)]
    side = [(x + 36, y), (x + 34, y - 72), (x + 82, y - 80), (x + 92, y)]
    sroof = [(x + 24, y - 68), (x + 62, y - 128), (x + 100, y - 76)]
    for s, c in ((side, PLUM), (body, PLUM), (sroof, INK), (roof, INK)):
        p.fill(s, c)
    for s in (side, body):
        with p.inside(s):
            p.hatch(s, 84, 4.5, 1.2, keep=0.85)
            p.hatch([(q[0] + 16, q[1]) for q in s], 20, 5, 1.1, keep=0.75)
        p.outline(s, 2.8)
    p.outline(roof, 2.5)
    p.pen([(x + 34, y - 336), (x + 39, y - 372)], 2.6)
    p.pen([(x + 28, y - 358), (x + 48, y - 361)], 2.4)
    for dx, dy, w, h in ((8, -176, 7, 14), (4, -84, 8, 17), (60, -40, 7, 12)):
        win = curve([(x + dx - w, y + dy + h), (x + dx - w + 1, y + dy - 2), (x + dx + 1, y + dy - h), (x + dx + w, y + dy - 1), (x + dx + w - 1, y + dy + h)])
        p.fill(win, OCHRE)
        p.outline(win, 2.2)
        p.pen([(x + dx, y + dy - h), (x + dx, y + dy + h)], 1.4)


def fence(p, line, every=17, tall=44):
    line = resample(line, every)
    for i, (x, y) in enumerate(line):
        t = tall * p.rng.uniform(0.8, 1.15)
        lean = p.rng.uniform(-4, 5)
        p.pen([(x, y + 4), (x + lean, y - t)], 3, press=0.2, taper=(0, 0.1))
        p.fill(move([(-3.4, 2), (0, -9), (3.4, 2)], x + lean, y - t), INK)
    for k in (0.35, 0.72):
        p.pen([(x, y - tall * k) for x, y in line], 2.2, shake=0.8, again=1)


def duke(p, x, y, s=1.0):
    """What sleeps under the hill: a turnip far too large for its bed."""
    r = p.rng
    body = move(curve([(-150, -40), (-120, -118), (-30, -138), (70, -128), (150, -74), (168, 10), (120, 92), (30, 128), (-70, 116), (-140, 50)], True), x, y, s)
    p.fill(rag(p, move(body, 5, 4), 2), PLUM)
    with p.inside(body):
        p.fill(move(curve([(-170, 60), (-80, 40), (20, 74), (110, 30), (190, -10), (190, 180), (-170, 180)]), x, y, s), BONE, 0.8)
        for k in range(9):  # contour strokes follow the bulge
            q = -120 + k * 30
            p.pen(move(curve([(q * 1.05, -135), (q * 1.25, -60), (q * 1.28, 20), (q, 125)]), x, y, s), 1.5, taper=(0.2, 0.4), again=1.5)
        p.hatch(move(curve([(60, -150), (110, -60), (120, 40), (60, 140), (200, 140), (200, -150)]), x, y, s), 58, 4.4, 1.4)
        p.hatch(move([(-150, 90), (0, 70), (170, 60), (170, 150), (-150, 150)], x, y, s), -30, 5, 1.2, keep=0.8)
    p.outline(body, 4.4, again=3)
    for ex, ey, w, t in ((-62, -28, 40, 8), (52, -34, 50, -7)):  # shut eyes, badly slept
        eye = move(ellipse(0, 0, w, w * 0.62, wob=0.05, rng=r), x + ex * s, y + ey * s, s, t)
        p.fill(eye, INK)
        lid = move(ellipse(0, -4, w * 0.88, w * 0.46, wob=0.05, rng=r), x + ex * s, y + ey * s, s, t)
        p.fill(lid, "a98aa0")
        p.pen(move(curve([(-w * 0.85, 2), (0, w * 0.36), (w * 0.9, -1)]), x + ex * s, y + ey * s, s, t), 3.6)
        for k in range(5):
            q = -0.7 + k * 0.35
            p.pen(move([(w * q, w * 0.3 * (1 - q * q) + 3), (w * q * 1.25, w * 0.3 + 15)], x + ex * s, y + ey * s, s, t), 2)
    mouth = move(curve([(-84, 38), (-30, 60), (30, 58), (92, 30), (60, 76), (0, 92), (-56, 78)], True), x, y, s)
    p.fill(mouth, INK)
    with p.inside(mouth):
        for k in range(9):
            q = -78 + k * 20
            p.fill(move([(q, 30), (q + 17, 30), (q + 8 + r.uniform(-3, 3), 66 + r.uniform(-6, 6))], x, y, s), BONE)
            p.fill(move([(q + 9, 100), (q + 25, 100), (q + 17, 72 + r.uniform(-4, 6))], x, y, s), BONE)
    for k in range(9):  # roots for whiskers
        a = math.radians(40 + k * 13)
        q = (x + math.cos(a) * 140 * s, y + math.sin(a) * 116 * s)
        pts = [q]
        for m in range(4):
            q = (q[0] + math.cos(a) * 16 + r.uniform(-9, 9), q[1] + math.sin(a) * 14)
            pts.append(q)
        p.pen(curve(pts), 5, "a98aa0", taper=(0, 0.7))


def key(p, x, y, s=1.0):
    p.pen(ellipse(x - 26 * s, y, 11 * s, 9 * s, wob=0.08, rng=p.rng), 5 * s, OCHRE, press=0.3, taper=(0, 0))
    p.pen([(x - 15 * s, y), (x + 20 * s, y - 3 * s)], 5 * s, OCHRE, taper=(0, 0), press=0.2)
    for k in (8, 17):
        p.pen([(x + k * s, y - 2 * s), (x + (k + 1) * s, y + 10 * s)], 4 * s, OCHRE, taper=(0, 0))


def body(p, shape, color, hatch=60, wide=2.6, shade=0.45, on=True):
    """Flat colour a little off its lines, strokes on the dark side, outline. Without `on` it stays bare paper."""
    xs, ys = [q[0] for q in shape], [q[1] for q in shape]
    p.fill(shape, BONE if on else PAPER)
    if on:
        p.fill([(x + 2.5, y + 2) for x, y in shape], color)
    x = max(xs) - (max(xs) - min(xs)) * shade
    with p.inside(shape):
        p.hatch([(x + 8, min(ys)), (max(xs) + 5, min(ys)), (max(xs) + 5, max(ys)), (x, max(ys))], hatch, 4.6, 1.15, keep=0.85)
    p.outline(shape, wide)


def coat(p, x, y, on):
    p.pen(curve([(x - 4, y - 172), (x + 6, y - 160), (x, y - 148)]), 3)
    for s in (-1, 1):
        body(p, curve([(x + s * 26, y - 140), (x + s * 50, y - 112), (x + s * 64, y - 52), (x + s * 48, y - 44), (x + s * 30, y - 100)], True), PLUM, 70, on=on)
    body(p, [(x - 34, y - 146), (x - 10, y - 152), (x + 12, y - 152), (x + 36, y - 144), (x + 32, y - 80), (x + 46, y - 14), (x + 34, y - 24), (x + 26, y - 6), (x + 14, y - 22), (x + 4, y - 4), (x - 10, y - 22), (x - 24, y - 4), (x - 32, y - 22), (x - 46, y - 10), (x - 32, y - 82)], PLUM, 78, on=on)
    p.pen([(x - 10, y - 150), (x + 2, y - 104), (x + 4, y - 14)], 2.4)
    p.fill([(x - 12, y - 150), (x + 2, y - 106), (x + 14, y - 151)], INK)
    for k in range(3):
        p.fill(ellipse(x + 12, y - 92 + k * 20, 3.6, 3.6), OCHRE if on else INK)
    sq = move([(-9, -9), (9, -8), (8, 9), (-9, 8)], x - 18, y - 48, 1, 8)
    p.fill(sq, MOSS if on else PAPER)
    p.outline(sq, 1.8)


def blade(p, x, y, on):
    p.pen([(x + 20, y - 176), (x - 6, y - 66)], 9, INK, taper=(0, 0), press=0.15)
    p.pen([(x + 20, y - 174), (x - 6, y - 68)], 4.6, OCHRE if on else PAPER, taper=(0, 0), press=0.1)
    p.pen([(x + 4, y - 180), (x + 38, y - 172)], 9, INK, taper=(0, 0), press=0.2)
    body(p, move(curve([(-26, -34), (0, -40), (27, -32), (24, 6), (2, 42), (-22, 8)], True), x - 16, y - 40, 1, 13), TEAL, 62, on=on)
    p.pen([(x - 12, y - 66), (x - 24, y - 26)], 2)
    for k in range(3):  # sparks from the whetstone
        a = math.radians(200 + k * 24)
        p.pen([(x - 48 + math.cos(a) * 6, y - 24 + math.sin(a) * 6), (x - 48 + math.cos(a) * 20, y - 24 + math.sin(a) * 20)], 2.4, RUST)
    body(p, move([(-26, -9), (24, -11), (27, 8), (-24, 10)], x + 30, y - 11, 1, -3), RUST, 40, on=on)


def gut(p, x, y, on):
    glass = curve([(x - 34, y - 112), (x - 44, y - 92), (x - 46, y - 8), (x - 34, y), (x + 36, y - 1), (x + 46, y - 12), (x + 42, y - 94), (x + 32, y - 113)])
    p.fill(glass, TEAL if on else PAPER, 0.6)
    coil = curve([(x - 4, y - 112), (x - 2, y - 98), (x + 26, y - 92), (x + 26, y - 74), (x - 24, y - 72), (x - 27, y - 54), (x + 25, y - 52), (x + 27, y - 34), (x - 22, y - 32), (x - 24, y - 15), (x + 14, y - 13)])
    p.pen(coil, 17, INK, taper=(0, 0), press=0.08)  # a gut, neatly folded
    p.pen(coil, 12, RUST if on else PAPER, taper=(0, 0), press=0.08)
    for qx, qy in resample(coil, 11)[2:-1]:
        p.pen([(qx - 1, qy + 2), (qx + 1, qy + 6)], 1.3)
    p.outline(glass, 2.8)
    lid = [(x - 40, y - 128), (x + 38, y - 131), (x + 40, y - 113), (x - 38, y - 110)]
    body(p, lid, OCHRE, 80, on=on)
    p.pen(curve([(x - 2, y - 130), (x + 2, y - 148), (x - 6, y - 164)]), 3)
    for s in (-1, 1):
        lf = move(curve([(0, 0), (12, -9), (28, -5), (14, 5)], True), x - 5, y - 160, 1, -20 if s > 0 else 200)
        p.fill(lf, MOSS if on else PAPER)
        p.outline(lf, 1.8)


def satchel(p, x, y, on):
    p.pen(curve([(x - 44, y - 76), (x - 26, y - 150), (x + 4, y - 176), (x + 30, y - 148), (x + 48, y - 78)]), 5, press=0.2)
    body(p, curve([(x - 54, y - 80), (x - 60, y - 14), (x - 34, y + 1), (x + 36, y), (x + 62, y - 18), (x + 54, y - 82), (x, y - 88)], True), "8a5b3c", 64, on=on)
    flap = [(x - 58, y - 84), (x + 58, y - 88), (x + 46, y - 48), (x + 4, y - 34), (x - 44, y - 46)]
    body(p, flap, OCHRE, 30, on=on)
    p.fill(ellipse(x + 2, y - 42, 7, 8), INK)
    for k in range(7):
        p.pen([(x - 46 + k * 15, y - 78), (x - 40 + k * 15, y - 80)], 1.8)
    for a, c in ((-108, MOSS), (-70, RUST)):
        lf = move(curve([(0, 0), (16, -8), (36, -2), (16, 8)], True), x + 26, y - 82, 1, a)
        p.fill(lf, c if on else PAPER)
        p.outline(lf, 2)


def urea(p, x, y, on):
    """A sack of it, tied up and too full, and some that got out."""
    sack = curve([(x - 40, y), (x - 57, y - 30), (x - 50, y - 84), (x - 30, y - 116), (x - 15, y - 128), (x + 15, y - 130), (x + 32, y - 114), (x + 53, y - 80), (x + 57, y - 26), (x + 38, y + 1)])
    body(p, sack, SAND, 70, on=on)
    ears = [(x - 15, y - 127), (x - 36, y - 158), (x - 17, y - 153), (x - 5, y - 168), (x + 8, y - 152), (x + 32, y - 161), (x + 15, y - 129)]
    body(p, ears, SAND, 40, on=on)
    for k in (-3, 3):  # string
        p.pen([(x - 19, y - 127 + k), (x + 19, y - 130 + k)], 3.4, RUST if on else INK)
    p.pen(curve([(x + 17, y - 128), (x + 34, y - 122), (x + 30, y - 104)]), 2.6, RUST if on else INK)
    for a, b in ((-8, -30), (9, 26), (0, 2)):  # folds below it
        p.pen(curve([(x + a, y - 122), (x + (a + b) / 2, y - 108), (x + b, y - 92)]), 1.7)
    patch = [(x - 38, y - 42), (x - 20, y - 45), (x - 18, y - 16), (x - 37, y - 13)]
    p.fill(patch, MOSS if on else PAPER)
    p.outline(patch, 2)
    for q in patch:
        p.pen([(q[0] - 4, q[1] - 3), (q[0] + 4, q[1] + 3)], 1.6)
    for word, wx, wy, s in (("U", -34, -76, 1), ("R", -14, -78, 1), ("E", 8, -78, 1), ("A", 29, -76, 1)):  # stencilled on by hand
        strokes = {"U": [[(-6, -12), (-6, 6), (0, 12), (6, 6), (6, -12)]], "R": [[(-6, 12), (-6, -12), (4, -10), (5, -3), (-5, 1), (7, 12)]],
                   "E": [[(6, -12), (-6, -12), (-6, 12), (7, 12)], [(-6, 0), (4, 0)]], "A": [[(-8, 12), (0, -13), (8, 12)], [(-5, 4), (5, 4)]]}[word]
        for line in strokes:
            p.pen([(x + wx + a * s, y + wy + b * s) for a, b in line], 4.2, INK, taper=(0.05, 0.05), press=0.15)
    heap = curve([(x + 6, y + 2), (x + 26, y - 15), (x + 42, y - 21), (x + 58, y - 12), (x + 74, y + 2)], True)
    p.fill(heap, BONE)
    p.outline(heap, 2.2)
    for dx, dy in ((24, -6), (36, -13), (48, -6), (58, -4), (40, -3), (16, -1), (-2, 3)):
        p.fill(ellipse(x + dx, y + dy, 2.6, 2.3), INK)
        p.fill(ellipse(x + dx, y + dy, 1.6, 1.4), BONE)


def boots(p, x, y, on):
    for dx, t, c in ((-26, -5, "8a5b3c"), (28, 5, "8a5b3c")):
        b = move([(-20, -108), (14, -112), (15, -44), (40, -22), (44, -2), (-20, 0), (-16, -48)], x + dx, y, 1, t)
        body(p, b, c, 66, on=on)
        cuff = move([(-24, -112), (18, -116), (18, -92), (-22, -88)], x + dx, y, 1, t)
        body(p, cuff, RUST, 20, 2.2, on=on)
        p.pen(move([(-20, -5), (44, -7)], x + dx, y, 1, t), 5)
        for k in range(4):
            p.pen(move([(-4, -80 + k * 12), (14, -84 + k * 13)], x + dx, y, 1, t), 1.9, BONE if on else INK)


def chart(p, x, y, on):
    m = [(x - 62, y - 136), (x - 20, y - 150), (x + 22, y - 134), (x + 62, y - 148), (x + 58, y - 22), (x + 20, y - 8), (x - 22, y - 24), (x - 66, y - 10)]
    body(p, m, "cdb27a", 70, shade=0.3, on=on)
    for a, b in ((1, 6), (2, 5)):
        p.pen([m[a], m[b]], 1.8)
    for q in (curve([(x - 58, y - 100), (x - 34, y - 86), (x - 22, y - 104)]), curve([(x - 18, y - 60), (x + 4, y - 74), (x + 18, y - 50), (x + 40, y - 62)])):
        for k in range(0, len(q) - 5, 9):
            p.pen(q[k:k + 6], 2.6)
    p.pen([(x + 34, y - 100), (x + 52, y - 82)], 4.4, RUST)
    p.pen([(x + 52, y - 102), (x + 35, y - 80)], 4.4, RUST)
    hole = curve([(x - 48, y - 40), (x - 40, y - 62), (x - 30, y - 42)], True)
    p.fill(hole, MOSS if on else INK)
    p.fill(ellipse(x, y - 146, 5, 5), INK)


def box(p, x, y, on):
    body(p, [(x - 56, y - 62), (x + 54, y - 66), (x + 50, y), (x - 52, y)], PLUM, 74, on=on)
    p.fill([(x - 56, y - 64), (x + 54, y - 68), (x + 58, y - 88), (x - 52, y - 72)], INK)
    for s in (-14, 12):  # somebody is home
        p.fill(ellipse(x + s, y - 73, 6, 5), OCHRE)
        p.fill(ellipse(x + s + 1, y - 73, 2, 4), INK)
    body(p, curve([(x - 54, y - 74), (x - 48, y - 106), (x - 8, y - 126), (x + 40, y - 120), (x + 60, y - 90)], True), RUST, 40, on=on)
    h = move(curve([(0, 14), (-13, -1), (-8, -12), (0, -5), (9, -12), (13, 0)], True), x, y - 34)
    p.fill(h, OCHRE if on else PAPER)
    p.outline(h, 2)
    p.pen([(x, y - 38), (x + 1, y - 28)], 3)


def crust(p, x, y, on):
    """A pie that has set."""
    dish = [(x - 66, y - 34), (x + 66, y - 36), (x + 50, y), (x - 50, y + 1)]
    top = curve([(x - 72, y - 36), (x - 66, y - 66), (x - 38, y - 92), (x + 2, y - 100), (x + 42, y - 90), (x + 68, y - 64), (x + 72, y - 38), (x, y - 30)], True)
    body(p, dish, TEAL, 70, on=on)
    body(p, top, SAND, 60, on=on)
    for q in ([(x - 30, y - 82), (x - 20, y - 64), (x - 34, y - 50)], [(x + 4, y - 94), (x + 10, y - 72), (x - 2, y - 58), (x + 8, y - 42)], [(x + 42, y - 80), (x + 34, y - 62), (x + 46, y - 48)]):
        p.pen(q, 3.4)
    for k in range(9):
        p.pen(curve([(x - 68 + k * 16, y - 36), (x - 60 + k * 16, y - 46), (x - 52 + k * 16, y - 36)]), 2.2)
    for a in (-1, 1):
        lf = move(curve([(0, 0), (12, -9), (28, -5), (14, 5)], True), x + 4, y - 112, 1, -24 if a > 0 else 204)
        p.fill(lf, MOSS if on else PAPER); p.outline(lf, 1.8)
    p.pen(curve([(x + 4, y - 112), (x + 6, y - 98)]), 3)


def flask(p, x, y, on):
    """Leather round the belly, and a heart on it."""
    b = curve([(x - 44, y - 96), (x - 50, y - 50), (x - 44, y - 4), (x, y + 1), (x + 44, y - 4), (x + 50, y - 50), (x + 42, y - 98), (x, y - 106)], True)
    body(p, [(x - 16, y - 126), (x + 15, y - 127), (x + 17, y - 100), (x - 18, y - 99)], BONE, 80, on=on)
    body(p, b, TEAL, 66, on=on)
    lea = curve([(x - 49, y - 58), (x, y - 50), (x + 49, y - 60), (x + 44, y - 6), (x, y - 1), (x - 44, y - 6)], True)
    body(p, lea, "8a5b3c", 50, on=on)
    body(p, [(x - 21, y - 150), (x + 20, y - 152), (x + 21, y - 126), (x - 22, y - 124)], RUST, 80, on=on)
    p.pen(curve([(x + 21, y - 138), (x + 44, y - 128), (x + 36, y - 104)]), 2.6)
    h = move(curve([(0, 14), (-13, -1), (-8, -12), (0, -5), (9, -12), (13, 0)], True), x, y - 78, 0.95)
    p.fill(h, RUST if on else PAPER); p.outline(h, 2)


def fall(p, x, y, on):
    """He lies on a small stage, boots up, between red curtains."""
    body(p, [(x - 66, y - 18), (x + 66, y - 20), (x + 70, y), (x - 70, y + 1)], "8a5b3c", 20, on=on)
    p.fill([(x - 58, y - 128), (x + 58, y - 130), (x + 58, y - 20), (x - 58, y - 18)], INK)
    p.fill([(x - 14, y - 128), (x + 14, y - 128), (x + 50, y - 22), (x - 50, y - 22)], "4a3f3c")  # the limelight
    body(p, [(x + 8, y - 38), (x + 37, y - 36), (x + 37, y - 23), (x + 8, y - 22)], "6f7f86", 90, on=on)  # his legs
    for dx in (33, 41):  # and his boots, toes up
        body(p, curve([(x + dx - 5, y - 22), (x + dx - 6, y - 40), (x + dx - 4, y - 52), (x + dx + 3, y - 53), (x + dx + 7, y - 42), (x + dx + 7, y - 22)], True), OCHRE, 90, on=on)
    body(p, curve([(x - 26, y - 23), (x - 25, y - 38), (x - 10, y - 47), (x + 8, y - 45), (x + 17, y - 33), (x + 17, y - 22)], True), PLUM, 70, on=on)
    head = ellipse(x - 34, y - 36, 14, 12.5, wob=0.03, rng=p.rng)
    p.fill(head, BONE); p.outline(head, 2.4)
    p.fill(curve([(x - 47, y - 22), (x - 52, y - 38), (x - 43, y - 50), (x - 33, y - 49), (x - 40, y - 38), (x - 38, y - 24)], True), INK)  # his hair
    p.pen([(x - 33, y - 47), (x - 27, y - 59), (x - 25, y - 45)], 2.6)  # his nose
    for q in ([(x - 37, y - 42), (x - 31, y - 36)], [(x - 31, y - 42), (x - 37, y - 36)]):  # dead, as far as anybody can see
        p.pen(q, 2.2, taper=(0, 0))
    p.pen([(x - 4, y - 43), (x - 5, y - 70)], 3, MOSS if on else PAPER)  # with a flower
    for a in range(0, 360, 72):
        c = move(ellipse(0, -8, 4.6, 6.4), x - 5, y - 75, 1, a)
        p.fill(c, BONE); p.outline(c, 1.6)
    p.fill(ellipse(x - 5, y - 75, 4, 4), OCHRE if on else PAPER)
    for s in (-1, 1):
        c = curve([(x + s * 67, y - 136), (x + s * 20, y - 136), (x + s * 34, y - 98), (x + s * 53, y - 74), (x + s * 50, y - 20), (x + s * 67, y - 18)], True)
        body(p, c, RUST, 88, on=on)
    body(p, curve([(x - 70, y - 150), (x, y - 158), (x + 70, y - 151), (x + 66, y - 122), (x + 44, y - 112), (x + 22, y - 124), (x, y - 112), (x - 22, y - 124), (x - 44, y - 112), (x - 66, y - 122)], True), PLUM, 80, on=on)


def fussy(p, x, y, on):
    """One sprout on a plate, sent back."""
    pl = ellipse(x - 4, y - 66, 60, 62, wob=0.02, rng=p.rng)
    body(p, pl, BONE, 60, on=on)
    p.outline(ellipse(x - 4, y - 66, 40, 41, wob=0.03, rng=p.rng), 1.8)
    p.pen(curve([(x - 4, y - 40), (x - 2, y - 62), (x - 10, y - 78)]), 3)
    for a in (-34, 214):  # one sprout, not touched
        lf = move(curve([(0, 0), (12, -10), (30, -5), (14, 6)], True), x - 8, y - 74, 1, a)
        p.fill(lf, MOSS if on else PAPER); p.outline(lf, 2)
    body(p, [(x + 53, y - 1), (x + 50, y - 84), (x + 60, y - 85), (x + 64, y - 2)], OCHRE, 90, on=on)
    head = [(x + 38, y - 124), (x + 43, y - 124), (x + 45, y - 104), (x + 49, y - 104), (x + 50, y - 126), (x + 56, y - 126), (x + 58, y - 104), (x + 62, y - 104), (x + 63, y - 125), (x + 69, y - 125), (x + 68, y - 96), (x + 60, y - 84), (x + 49, y - 84), (x + 41, y - 95)]
    body(p, head, "a9a69a", 90, on=on)
    p.pen([(x - 48, y - 108), (x + 38, y - 22)], 5, RUST)  # no, thank you


def seed(p, x, y, s=1.0):
    q = move(curve([(0, -13), (8, 2), (4, 11), (-4, 11), (-8, 1)], True), x, y, s, 14)
    p.fill(q, OCHRE)
    p.outline(q, 2 * s, again=0)
    p.pen(move([(1, -8), (0, 7)], x, y, s, 14), 1.3 * s)


def lettering(p, words, x0, x1, top, bottom, color, scratch=None):
    """Poster capitals pulled to fill the space between two curves, then gone over with the nib."""
    font = ImageFont.truetype(SIGN, 400)
    box = font.getbbox(words)
    m = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
    ImageDraw.Draw(m).text((-box[0], -box[1]), words, font=font, fill=255)
    src, out = np.asarray(m), np.zeros((p.h * K, p.w * K), np.uint8)
    n = int((x1 - x0) * K)
    for i in range(n):
        u = i / (n - 1)
        a, b = top(u) * K, bottom(u) * K
        ys = np.arange(int(a), int(b))
        rows = np.clip(((ys - a) / (b - a) * src.shape[0]).astype(int), 0, src.shape[0] - 1)
        ok = (ys >= 0) & (ys < out.shape[0])
        out[ys[ok], int(x0 * K) + i] = src[rows[ok], int(u * (src.shape[1] - 1))]
    mask = Image.fromarray(out)
    p._lay(mask, color)
    import cv2
    edges, _ = cv2.findContours((out > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    lines = [[(q[0][0] / K, q[0][1] / K) for q in e[::6]] for e in edges if len(e) > 60]
    for line in lines:
        p.pen(line + line[:3], 2.6, color, 0.55, (0.02, 0.05), 1.8, 0.7, 6)
        for k in range(len(line) // 60 + 1):  # the nib slips past the corners
            i = p.rng.randrange(len(line))
            p.pen([(x + p.rng.uniform(-1.5, 1.5), y + p.rng.uniform(-1.5, 1.5)) for x, y in (line + line)[i:i + 26]], 1.6, color, 0.6, past=8)
    if scratch:  # shade inside the letters, as strokes
        old, p.clip = p.clip, mask
        p.hatch([(x0, 0), (x1, 0), (x1, p.h), (x0, p.h)], 58, 7, 1.1, scratch, keep=0.32)
        p.clip = old


def soil_scratches(p, soil, zones):
    for x, y, a, g in zones:
        zone = curve([(x, y), (x + 200, y - 30), (x + 440, y + 20), (x + 420, y + 130), (x + 160, y + 160), (x - 30, y + 90)], True)
        with p.inside(soil):
            p.hatch(zone, a, g / 2.4, 1.1, SCRATCH, keep=0.5, bend=5)
            p.hatch(zone, a + 70, g / 2, 1.0, SCRATCH, keep=0.3, bend=4)


def bone(p, x, y, turn):
    a = move([(-22, 0), (22, 0)], x, y, 1, turn)
    p.pen(a, 6, BONE, taper=(0, 0), press=0.2)
    for q, sgn in ((a[0], -1), (a[1], 1)):
        for k in (-4, 4):
            p.fill(ellipse(q[0] + sgn, q[1] + k, 4.6, 4.6), BONE)


# ------------------------------------------------ the title

def title_back():
    p = Page(1280, 720, PAPER, 5)
    r = p.rng
    # washes: flat, hard-edged, missing the lines on purpose
    p.fill(rag(p, curve([(560, -20), (690, 120), (640, 260), (700, 420), (1300, 470), (1300, -20)]), 4), OCHRE, 0.62)
    p.fill(rag(p, curve([(820, -20), (900, 70), (1070, 96), (1120, 190), (1300, 214), (1300, -20)]), 4), PLUM, 0.72)
    p.fill(rag(p, curve([(-20, 318), (120, 300), (300, 352), (520, 330), (640, 372), (640, 480), (-20, 480)]), 3), TEAL, 0.6)
    moon = ellipse(1010, 150, 62, 60, wob=0.02, rng=r)
    p.fill(moon, BONE)
    p.outline(moon, 2, again=2.5)
    p.hatch(ellipse(1034, 160, 46, 50), 64, 5, 1, keep=0.6)
    far = curve([(560, 440), (660, 372), (760, 398), (900, 330), (1080, 372), (1190, 320), (1300, 350)]) + [(1300, 520), (560, 520)]
    p.fill(far, MOSS, 0.8)
    with p.inside(far):
        p.hatch(far, 74, 7, 1.1, keep=0.6)
    p.pen(far[:-2], 2.4, again=2)
    tower(p, 712, 408)
    tree(p, 1196, 420, 120, -96, 25)
    # the ground everything stands on and the menu lies in
    top = curve([(-20, 452), (90, 436), (230, 452), (360, 430), (520, 446), (650, 420), (770, 412), (880, 384), (990, 388), (1090, 420), (1300, 408)])
    soil = top + [(1300, 740), (-20, 740)]
    p.fill(soil, SOIL)
    soil_scratches(p, soil, ((-20, 440, 12, 15), (300, 500, -8, 17), (700, 480, 16, 15), (60, 600, -14, 17), (560, 620, 9, 19), (780, 560, -12, 17), (-30, 610, 14, 19)))
    p.pen(top, 5, again=3)
    for i in range(150):  # grass is a few angry strokes
        x, y = top[r.randrange(8, len(top) - 8)]
        p.pen([(x, y + 2), (x + r.uniform(-7, 7), y - r.uniform(5, 15))], 1.7, taper=(0, 0.8))
    for x, y, t in ((84, 516, 20), (300, 694, -30), (846, 690, 60)):
        bone(p, x, y, t)
    for x, y, s, t, k in ((60, 442, 42, -9, 0), (142, 446, 34, 8, 1), (232, 452, 46, -4, 2), (828, 398, 36, -12, 1)):
        grave(p, x, y, s, t, k, [TEAL, OCHRE, PLUM, TEAL][k])
    fence(p, curve([(300, 442), (420, 440), (560, 446)]))
    return p


def sleeper():
    """What sleeps under the title: 400 x 340, its middle at 200, 170."""
    p = Page(400, 340, seed=5)
    p.pen(curve([(284, 6), (278, 30), (262, 52)]), 13, "a98aa0", taper=(0, 0))
    duke(p, 200, 170, 0.98)
    return p


def sleeper_eyes():
    """The same eyes, open, for when he has heard you. Laid over the sleeper."""
    p = Page(400, 340, seed=6)
    for ex, ey, w, t in ((-62, -28, 40, 8), (52, -34, 50, -7)):
        x, y = 200 + ex * 0.98, 170 + ey * 0.98
        p.fill(move(ellipse(0, 0, w, w * 0.62, wob=0.05, rng=p.rng), x, y, 0.98, t), INK)
        p.fill(move(ellipse(0, 0, w * 0.86, w * 0.5, wob=0.05, rng=p.rng), x, y, 0.98, t), OCHRE)
        p.outline(move(ellipse(0, 0, w * 0.86, w * 0.5), x, y, 0.98, t), 2.4, again=2)
        p.fill(move(ellipse(-w * 0.2, 1, w * 0.13, w * 0.38), x, y, 0.98, t), INK)
        for k in range(4):
            a = math.radians(200 + k * 46)
            p.pen(move([(math.cos(a) * w * 0.8, math.sin(a) * w * 0.44), (math.cos(a) * w * 0.45, math.sin(a) * w * 0.24)], x, y, 0.98, t), 1.4, RUST)
    return p


def sleeper_leaves():
    """His leaves, which you took for weeds: 200 x 130, growing from 92, 116."""
    p = Page(200, 130, seed=7)
    for dx, dy, a, long, c in ((0, 0, -112, 74, MOSS), (4, 0, -84, 92, MOSS), (8, 2, -56, 70, OCHRE)):
        ox, oy = 92 + dx, 116 + dy
        shape = move(curve([(0, 0), (long * 0.3, -9), (long * 0.5, -5), (long * 0.72, -17), (long, 2), (long * 0.7, 13), (long * 0.5, 5), (long * 0.28, 9)], True), ox, oy, 1, a)
        p.fill(shape, c)
        with p.inside(shape):
            p.hatch(move([(0, 0), (long, 2), (long, 30), (0, 30)], ox, oy, 1, a), a + 50, 4.5, 1.1)
        p.outline(shape, 2.4)
        p.pen(move([(0, 0), (long * 0.9, 1)], ox, oy, 1, a), 1.8)
    return p


def open_grave():
    """The hole and its heap: 270 x 150, laid at 870, 335 over the sleeper."""
    p = Page(270, 150, seed=8)
    hole = move(curve([(884, 392), (900, 402), (906, 470), (1000, 474), (1002, 404), (1012, 394)]), -870, -335)
    p.fill(hole, "120c14")
    p.pen(hole, 2.4, SCRATCH, again=2)
    heap = move(curve([(1004, 396), (1030, 352), (1056, 344), (1096, 380), (1118, 418)]), -870, -335)
    p.fill(heap, SOIL)
    p.pen(heap, 3, again=2)
    with p.inside(heap):
        p.hatch(heap, 40, 5, 1.1, SCRATCH, keep=0.6)
    return p


def logo():
    p = Page(600, 380, seed=9)
    wave = lambda u, a, b, c: a + b * math.sin(u * math.pi) + c * math.sin(u * math.pi * 2)
    lettering(p, "GRIM", 34, 420, lambda u: 104 - 82 * math.sin(math.pi * (0.1 + 0.8 * u)) + 10 * u, lambda u: wave(u, 186, 22, 16), INK, SCRATCH)
    lettering(p, "&", 446, 524, lambda u: 66 - 16 * u, lambda u: 176 + 4 * u, RUST)
    lettering(p, "GARDEN", 44, 572, lambda u: wave(u, 214, 24, 18) - 30 * u, lambda u: wave(u, 352, 12, -18) + 4 * u, INK, SCRATCH)
    return p


# ------------------------------------------------ parts every screen shares

def plank(color, edge, seed_, size=(320, 84)):
    """A coffin on its side, to press. The game stretches its middle."""
    w, h = size
    p = Page(w, h, seed=seed_)
    c = coffin(w / 2 - 3, h / 2 - 3, w - 14, h - 16)
    p.fill(move(c, 6, 7), INK)
    p.fill(c, color)
    with p.inside(c):
        p.hatch([(60, h * 0.84), (w, h * 0.78), (w, h), (60, h)], 62, 4.8, 1.2, INK)
    p.outline(c, 4, edge, again=2.6)
    if edge != INK:
        p.outline(coffin(w / 2 - 3, h / 2 - 3, w - 7, h - 9), 1.6, INK, again=0)
    return p


def coffin_plain(): return plank(BONE, INK, 11)
def coffin_lit(): return plank(RUST, BONE, 12)
def coffin_dull(): return plank("a99b7c", INK, 13)


def hand():
    """A bony finger: 150 x 70, pointing right."""
    p = Page(150, 70, seed=14)
    hx, hy = 92, 28
    p.pen([(hx - 84, hy + 34), (hx - 34, hy + 9)], 9, BONE, taper=(0, 0), press=0.15)
    p.fill(curve([(hx - 38, hy - 6), (hx - 8, hy - 14), (hx + 8, hy + 2), (hx - 2, hy + 18), (hx - 30, hy + 18)], True), BONE)
    p.pen(curve([(hx, hy - 7), (hx + 22, hy - 12), (hx + 48, hy - 10)]), 7, BONE, taper=(0, 0.25), press=0.3)
    for k in range(3):
        p.pen(curve([(hx + 2, hy + 1 + k * 6), (hx + 14, hy + 3 + k * 6), (hx + 6, hy + 8 + k * 6)]), 5.4, BONE, taper=(0, 0.2))
        p.pen([(hx - 28 + k * 9, hy - 6), (hx - 25 + k * 9, hy + 14)], 1.3, INK)
    p.pen([(hx + 21, hy - 16), (hx + 23, hy - 8)], 1.3, INK)
    return p


def paper(w, h, shape, color, seed_, drop=4):
    p = Page(w, h, seed=seed_)
    shape = rag(p, shape, 1.0)
    p.fill(move(shape, drop, drop), INK)
    p.fill(shape, color)
    p.outline(shape, 2.4)
    return p


def label_plain(): return paper(204, 72, [(5, 6), (195, 3), (197, 63), (7, 66)], BONE, 15)
def label_dear(): return paper(204, 72, [(5, 6), (195, 3), (197, 63), (7, 66)], "bfae88", 16)
def label_lit(): return paper(204, 72, [(5, 6), (195, 3), (197, 63), (7, 66)], RUST, 17)
def slip(): return paper(320, 72, [(5, 8), (312, 4), (313, 62), (6, 65)], PAPER, 18)


def tag():
    """A luggage label with its point to the right."""
    p = paper(260, 84, [(5, 8), (218, 4), (250, 38), (224, 74), (7, 76)], PAPER, 19)
    p.fill(ellipse(230, 39, 4.5, 4.5), INK)
    return p


def heft_tag():
    """The label tied to the jar in a dungeon, its point to the right."""
    p = paper(122, 84, [(5, 9), (92, 5), (113, 38), (95, 72), (7, 76)], PAPER, 191)
    with p.inside([(5, 9), (92, 5), (113, 38), (95, 72), (7, 76)]):
        p.hatch([(4, 60), (40, 78), (4, 80)], 46, 5, 1.1, SCRATCH, keep=0.7)
    p.fill(ellipse(102, 38, 3.8, 3.8), INK)
    return p


def weigh_dial():
    """The face of the Great Scale: half a moon without any marks. The needle turns on (78, 84), the two who are weighed sit at its feet."""
    p = Page(156, 116, seed=192)

    def moon(x, y, r, low=14):
        return [(x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r) for a in range(180, 361, 6)] + [(x + r, y + low), (x - r, y + low)]
    p.fill(moon(81, 80, 63, 26), INK)
    p.fill(moon(78, 76, 63, 26), OCHRE)
    with p.inside(moon(78, 76, 63, 26)):
        p.hatch([(78, 60), (150, 20), (150, 104), (40, 104)], 60, 5, 1.6)
    p.outline(moon(78, 76, 63, 26), 3)
    p.fill(moon(78, 75, 53), BONE)
    with p.inside(moon(78, 75, 53)):
        p.hatch([(30, 74), (126, 74), (126, 90), (30, 90)], 46, 6, 1.1, SCRATCH, keep=0.7)
    p.outline(moon(78, 75, 53), 2.2)
    return p


def weighed(picture, part, high):
    """Who sits on that side of the scale, cut out of one of his pictures. The game lays the round ground under it, pale or golden."""
    p = Page(56, 56, seed=193)
    who = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", picture + ".png")).convert("RGBA").crop(part)
    who = who.resize((round(high * K * who.width / who.height), round(high * K)), Image.LANCZOS)
    at = ((p.img.width - who.width) // 2, (p.img.height - who.height) // 2)
    seen = Image.new("L", p.img.size, 0)
    seen.paste(who.getchannel("A"), at)
    seen = ImageChops.multiply(seen, p.mask(ellipse(28, 28, 25, 25)))
    whole = Image.new("RGB", p.img.size, rgb(INK))
    whole.paste(who.convert("RGB"), at)
    p.img.paste(whole, (0, 0), seen)
    p.seen.paste(255, (0, 0), seen)
    p.outline(ellipse(28, 28, 25, 25), 3.2)
    return p


def weigh_you():
    return weighed("hat", (0, 0, 340, 360), 42)


def weigh_him():
    return weighed("killer_suet", (130, 0, 554, 530), 52)


def sheet():
    """A big page, nailed up."""
    p = Page(660, 600, seed=20)
    s = rag(p, [(12, 22), (240, 14), (640, 24), (644, 300), (636, 574), (560, 580), (420, 572), (300, 584), (16, 572), (20, 300)], 2.2)
    p.fill(move(s, 9, 11), INK)
    p.fill(s, PAPER)
    with p.inside(s):
        for zone, a in (([(12, 12), (90, 12), (12, 110)], 46), ([(650, 480), (650, 590), (520, 590)], 46), ([(650, 520), (650, 590), (580, 590)], -40)):
            p.hatch(zone, a, 6, 1.1, SCRATCH, keep=0.7)
    p.outline(s, 3.2, again=2.6)
    p.pen([(322, 0), (327, 30)], 8, INK, taper=(0, 0.6))
    p.fill(ellipse(322, 6, 9, 5, 8), INK)
    return p


def key_():
    p = Page(84, 40, seed=21)
    key(p, 38, 20, 1.0)
    return p


def lock():
    p = Page(60, 72, seed=22)
    p.pen(curve([(16, 36), (14, 16), (30, 6), (46, 16), (44, 36)]), 9, INK, taper=(0, 0), press=0.15)
    p.pen(curve([(16, 36), (14, 16), (30, 6), (46, 16), (44, 36)]), 4, BONE, taper=(0, 0), press=0.1)
    b = curve([(8, 34), (30, 30), (52, 34), (54, 56), (44, 68), (16, 68), (6, 56)], True)
    p.fill(b, OCHRE)
    with p.inside(b):
        p.hatch([(34, 28), (60, 28), (60, 72), (30, 72)], 60, 4.4, 1.2)
    p.outline(b, 3, again=1.6)
    p.fill(ellipse(30, 47, 5, 5), INK)
    p.fill([(28, 48), (32, 48), (35, 60), (26, 60)], INK)
    return p


def seed_():
    p = Page(26, 32, seed=23)
    seed(p, 13, 16, 1.1)
    return p


def scratch():
    """One tally mark; white, the game colours it."""
    p = Page(10, 26, seed=24)
    p.pen([(6, 2), (3, 23)], 5, "ffffff", taper=(0, 0.35))
    return p


def dot():
    p = Page(10, 10, seed=24)
    p.fill(ellipse(5, 5, 3, 3), "ffffff")
    return p


def arrow():
    p = Page(80, 36, seed=25)
    p.pen(curve([(4, 20), (28, 11), (58, 18)]), 5, RUST, taper=(0.1, 0))
    p.fill([(52, 4), (77, 19), (54, 32)], RUST)
    return p


def keycap():
    p = Page(60, 38, seed=26)
    s = rag(p, [(4, 4), (55, 3), (56, 32), (5, 33)], 0.7)
    p.fill(s, BONE)
    p.outline(s, 2.2)
    p.pen([(8, 29), (52, 28)], 1.6)
    return p


def pad_button():
    p = Page(38, 38, seed=27)
    s = ellipse(19, 19, 15, 15, wob=0.03, rng=p.rng)
    p.fill(s, BONE)
    p.outline(s, 2.4)
    return p


def mouse(lit):
    p = Page(32, 40, seed=28)
    s = curve([(5, 12), (16, 4), (27, 12), (28, 28), (16, 37), (4, 28)], True)
    p.fill(s, BONE)
    if lit in (1, 2):
        with p.inside(s):
            p.fill([(0, 0), (16, 0), (16, 18), (0, 18)] if lit == 1 else [(16, 0), (32, 0), (32, 18), (16, 18)], RUST)
    p.outline(s, 2.2)
    p.pen([(4, 18), (28, 18)], 1.8)
    p.pen([(16, 4), (16, 18)], 1.8)
    if lit == 3:
        wheel = ellipse(16, 13, 4.4, 7)
        p.fill(wheel, RUST)
        p.outline(wheel, 1.8)
    return p


def mouse_left(): return mouse(1)
def mouse_right(): return mouse(2)
def mouse_move(): return mouse(0)
def mouse_wheel(): return mouse(3)


def tick_box():
    p = Page(48, 48, seed=29)
    s = rag(p, [(6, 9), (40, 6), (42, 41), (8, 43)], 1)
    p.fill(s, BONE)
    p.outline(s, 3, again=2)
    return p


def tick():
    p = Page(48, 48, seed=30)
    p.pen([(9, 11), (38, 40)], 6, RUST, taper=(0, 0.2))
    p.pen([(41, 7), (10, 38)], 6, RUST, taper=(0, 0.3))
    return p


# ------------------------------------------------ the potting bench

def turnips(p, shape, color, gap=74, size=30):
    """Wallpaper: a turnip with its leaves, in rows, tone on tone."""
    xs, ys = [q[0] for q in shape], [q[1] for q in shape]
    with p.inside(shape):
        everything = []
        for row in range(int((max(ys) - min(ys)) / gap / 0.72) + 2):
            for col in range(int((max(xs) - min(xs)) / gap) + 2):
                x, y, t = min(xs) + col * gap + (gap / 2 if row % 2 else 0), min(ys) + row * gap * 0.72, p.rng.uniform(-5, 5)
                everything.append(move(curve([(0, -0.1), (0.42, 0.12), (0.3, 0.62), (0, 1.15), (-0.3, 0.62), (-0.42, 0.12)], True, 6), x, y, size, t))
                everything.append(move([(0, -1.4), (0.13, -1.05), (0, -0.7), (-0.13, -1.05)], x, y, size, t))
                for s in (-1, 1):
                    everything.append(move(curve([(0, -0.1), (s * 0.2, -0.75), (s * 0.72, -1.0), (s * 0.5, -0.5)], True, 6), x, y, size, t))
                    everything.append(move(curve([(s * 0.5, 0.3), (s * 0.95, 0.0), (s * 1.1, 0.4), (s * 0.8, 0.62)], True, 6), x, y, size, t))
        p._strokes(everything, color)


SHELVES = (246, 470)
SHELF_X = [122 + i * 212 for i in range(4)]


def bench_back():
    p = Page(1280, 720, PAPER, 31)
    r = p.rng
    wall = rag(p, curve([(-20, 88), (240, 74), (520, 96), (900, 78), (1000, 92), (1000, 600), (-20, 600)]), 4)
    p.fill(wall, "a5ad94")
    turnips(p, wall, "98a189", 76, 29)
    right = rag(p, curve([(908, -20), (926, 130), (898, 330), (920, 620)]) + [(1300, 620), (1300, -20)], 4)
    p.fill(right, WALL)
    turnips(p, right, "5e4259", 80, 31)
    p.pen(curve([(908, -20), (926, 130), (898, 330), (920, 620)]), 3, again=3)
    for zone, a in (([(-10, 84), (150, 84), (60, 190), (-10, 330)], 48), ([(-10, 84), (90, 84), (-10, 230)], -42), ([(740, 84), (905, 84), (890, 240), (840, 170)], 130), ([(1180, -10), (1290, -10), (1290, 150)], 40)):
        p.hatch(zone, a, 6, 1.2, keep=0.8)
    for row, y in enumerate(SHELVES):  # neither of them level
        lip = 3 if row == 0 else -4
        board = [(14, y + lip), (886, y - lip), (890, y + 13 - lip), (12, y + 15 + lip)]
        for bx in (34, 866):
            p.pen(curve([(bx, y + 12), (bx + (16 if bx < 400 else -16), y + 34), (bx, y + 54)]), 5)
        p.fill(board, WOOD)
        with p.inside(board):
            p.hatch(board, 3, 4, 1.1, keep=0.6)
        p.outline(board, 3, again=2.5)
    # ink rises from below and carries the writing about the chosen thing
    bar = rag(p, curve([(-20, 580), (200, 570), (480, 582), (800, 568), (1060, 580), (1300, 570)]) + [(1300, 740), (-20, 740)], 3)
    p.fill(bar, INK)
    hairs(p, curve([(-20, 580), (200, 570), (480, 582), (800, 568), (1060, 580), (1300, 570)]), 90)
    return p


def hairs(p, line, count, long=15, color=INK):
    """Loose pen strokes along the edge of black ink."""
    line = resample(line, 6)
    for k in range(count):
        x, y = line[p.rng.randrange(len(line))]
        p.pen(move([(-13, 0), (long, p.rng.uniform(-3, 3))], x, y, 1, p.rng.uniform(0, 360)), 2.4, color)


def hole():
    """What opens in the wall behind the chosen thing: 220 x 220, its floor at 206."""
    p = Page(220, 220, seed=32)
    x, y, r = 110, 206, p.rng
    p.fill(rag(p, curve([(x - 98, y - 60), (x - 88, y - 162), (x - 10, y - 186), (x + 84, y - 166), (x + 98, y - 70), (x + 92, y + 2), (x - 92, y + 2)], True), 4), INK)
    for k in range(26):
        a = r.uniform(3.3, 6.1)
        q = (x + math.cos(a) * 92, y - 92 + math.sin(a) * 94)
        p.pen([q, (q[0] + math.cos(a + 0.4) * 20, q[1] + math.sin(a + 0.4) * 20)], 2)
    p.fill(rag(p, curve([(x - 60, y - 40), (x - 54, y - 150), (x + 10, y - 176), (x + 62, y - 142), (x + 66, y - 30), (x, y - 4)], True), 2), BONE)
    return p


def ware(draw, on):
    """Something on the shelf, its feet at 80, 186. What you cannot pay stays bare paper."""
    p = Page(160, 192, seed=33)
    draw(p, 80, 186, on)
    return p


def seed_jar():
    p = Page(76, 96, seed=34)
    jar = curve([(16, 24), (8, 36), (9, 84), (20, 91), (56, 90), (66, 82), (65, 34), (57, 23)])
    p.fill(jar, BONE)
    with p.inside(jar):
        for k in range(18):
            seed(p, 14 + p.rng.random() * 46, 54 + p.rng.random() * 32, 0.55)
        p.hatch([(50, 20), (70, 20), (70, 95), (52, 95)], 70, 4.5, 1.1, keep=0.7)
    p.outline(jar, 2.6)
    lid = [(12, 10), (61, 8), (62, 22), (13, 25)]
    p.fill(lid, RUST)
    p.outline(lid, 2.4)
    return p


def big_jar(rows):
    """For the bench in the Greenhouse, with so many rows of seeds in it. The label comes from ui/bench.gd."""
    p = Page(216, 312, seed=35)
    jar = curve([(52, 50), (26, 74), (20, 110), (18, 280), (30, 300), (60, 305), (156, 305), (188, 299), (198, 280), (196, 110), (190, 74), (164, 50)])
    p.fill(jar, BONE)
    with p.inside(jar):
        p.fill([(20, 60), (200, 60), (200, 92), (20, 86)], SAND, 0.5)
        p.hatch([(166, 40), (204, 40), (204, 310), (172, 310)], 70, 6, 1.3, keep=0.7)
        top = 298 - rows * 14.5
        if rows:
            p.fill(rag(p, [(0, top), (216, top), (216, 312), (0, 312)]), "5a3a1e")
        for row in reversed(range(rows)):          # each row lies over the one behind it
            for i in range(12):
                seed(p, 22 + (i + 0.5 * (row % 2)) * 16 + p.rng.uniform(-2, 2), 290 - row * 14.5 + p.rng.uniform(-3, 3), 0.85)
        p.pen(curve([(38, 100), (34, 160), (36, 236)]), 3.2, "fff6dc", shake=0.2)
    p.outline(jar, 3.6, again=2)
    lid = [(40, 12), (176, 8), (179, 50), (38, 54)]
    p.fill(lid, RUST)
    with p.inside(lid):
        p.hatch([(120, 6), (182, 6), (182, 56), (112, 56)], 80, 6, 1.4, keep=0.8)
    p.outline(lid, 3.2, again=2)
    p.pen([(42, 40), (177, 36)], 1.8)
    return p


def boards():
    """Nailed over a shaft that is still locked."""
    p = Page(270, 250, seed=39)
    for x0, y0, x1, y1 in ((26, 92, 246, 118), (30, 168, 240, 142), (24, 206, 246, 218)):
        b = [(x0, y0 - 14), (x1, y1 - 15), (x1 + 4, y1 + 12), (x0 - 4, y0 + 13)]
        p.fill(move(b, 3, 5), INK)
        p.fill(b, WOOD)
        with p.inside(b):
            p.hatch(b, math.degrees(math.atan2(y1 - y0, x1 - x0)) + 2, 4.5, 1.2, keep=0.7)
        p.outline(b, 2.8, again=2)
        for x, y in ((x0 + 12, y0), (x1 - 12, y1)):
            p.fill(ellipse(x, y, 3.4, 3.4), INK)
    return p


# ------------------------------------------------ the HUD: ink that grows in from the edges

def stain(w, h, line, count, seed_, close):
    p = Page(w, h, seed=seed_)
    p.fill(rag(p, line + close, 2.4), INK)
    hairs(p, line, count, 12)
    return p


def stain_left():
    return stain(390, 180, curve([(366, -12), (352, 28), (334, 62), (306, 82), (190, 88), (122, 100), (112, 150), (70, 163), (-12, 158)]), 34, 41, [(-12, -12)])


def stain_right():
    return stain(290, 210, curve([(134, -12), (104, 16), (52, 44), (14, 66), (30, 84), (58, 100), (66, 134), (70, 184), (150, 194), (302, 190)]), 34, 42, [(302, -12)])


def stain_top():
    """Drips from the top edge; the game stretches its middle."""
    return stain(560, 110, curve([(14, -14), (28, 46), (70, 82), (180, 90), (300, 84), (420, 92), (500, 78), (536, 40), (548, -14)]), 34, 43, [])


def stain_low():
    """Lies along the bottom edge; the game stretches its middle."""
    return stain(700, 64, curve([(14, 78), (26, 30), (60, 12), (200, 8), (360, 13), (520, 7), (650, 13), (676, 32), (688, 78)]), 40, 44, [])


def stain_row():
    """One line of the growth list, creeping in from the left edge."""
    return stain(300, 52, curve([(-14, 3), (120, 5), (250, 3), (282, 16), (286, 32), (262, 47), (130, 47), (-14, 49)]), 22, 45, [])


def pill():
    """A strip of ink that stands by itself."""
    return stain(340, 58, curve([(12, 30), (18, 12), (50, 6), (170, 9), (290, 5), (322, 13), (329, 30), (320, 46), (290, 51), (170, 48), (50, 52), (20, 46)], True), 30, 47, [])


def blot():
    return stain(120, 90, curve([(14, 44), (24, 16), (60, 8), (98, 18), (108, 46), (92, 76), (56, 82), (22, 72)], True), 20, 46, [])


HEALTH = [(6, 18), (30, 5), (246, 9), (246, 41), (30, 45), (6, 32)]


def health_back():
    p = Page(256, 50, seed=51)
    p.fill(HEALTH, HOLLOW)
    p.outline(HEALTH, 3, BONE, again=1.6)
    return p


def health_fill():
    p = Page(256, 50, seed=52)
    shape = move(HEALTH, 0, 0)
    p.fill(shape, RUST)
    with p.inside(shape):
        p.hatch([(0, 33), (256, 31), (256, 50), (0, 50)], 60, 5, 1.3)
    p.outline(HEALTH, 3, BONE, again=1.6)
    return p


def heart():
    p = Page(48, 48, seed=53)
    h = move(curve([(0, 20), (-20, -1), (-13, -18), (0, -8), (12, -19), (20, -1)], True), 24, 26)
    p.fill(h, RUST)
    with p.inside(h):
        p.hatch(move([(4, -20), (24, -20), (24, 20), (0, 20)], 24, 26), 60, 4.4, 1.2)
    p.outline(h, 2.2, BONE, again=1)
    p.pen(curve([(21, 14), (16, 5), (25, 2)]), 3.2, BONE)
    return p


JAR = curve([(20, 26), (8, 44), (8, 104), (20, 122), (72, 122), (85, 104), (84, 44), (72, 25)], True)


def pack_back():
    p = Page(92, 130, seed=54)
    p.fill(JAR, HOLLOW)
    return p


def mulch(color, mark, seed_):
    """A whole jar of one kind; the game shows as much of it as you carry. Kinds differ by colour and by mark."""
    p = Page(92, 130, seed=seed_)
    p.fill(JAR, color)
    with p.inside(JAR):
        if mark == "rotten":
            for k in range(70):
                p.fill(ellipse(p.rng.uniform(8, 86), p.rng.uniform(24, 122), 2.6, 2.4), INK)
        elif mark == "bloom":
            for row in range(9):
                for col in range(8):
                    x, y = 10 + col * 12 + (row % 2) * 6, 28 + row * 12
                    p.pen([(x - 4, y), (x + 4, y)], 1.8)
                    p.pen([(x, y - 4), (x, y + 4)], 1.8)
        else:
            p.hatch([(4, 20), (90, 20), (90, 126), (4, 126)], 90, 7, 2, keep=1)
    return p


def pack_rotten(): return mulch("8a9448", "rotten", 55)
def pack_bloom(): return mulch(LILAC, "bloom", 56)
def pack_burrow(): return mulch(SAND, "burrow", 57)


def pack_front():
    p = Page(92, 130, seed=58)
    p.pen(curve([(18, 42), (15, 70), (17, 100)]), 4, BONE, taper=(0.4, 0.5))
    p.outline(JAR, 3, BONE, again=2)
    return p


def pack_lid():
    p = Page(92, 34, seed=59)
    lid = [(13, 9), (78, 6), (80, 25), (15, 29)]
    p.fill(lid, RUST)
    with p.inside(lid):
        p.hatch([(45, 4), (82, 4), (82, 30), (45, 30)], 70, 4.4, 1.2)
    p.outline(lid, 2.6, BONE, again=1.4)
    return p


# ------------------------------------------------ the two tanks: mulch on the left, compost tea on the right
# One sheet of 196 x 166 for tanks_back, tea, tanks_front and tanks_horn; it lies at (0, 0) of the screen. The left glass is JAR, 12 to the
# right and 4 down, so the layers of mulch fit as they are. The right one is empty at 122 and full at 44; hud.gd knows these numbers.

COPPER, PATINA, TEA = "b9733f", "6fa08c", "96d6d4"
GLASS_LEFT = move(JAR, 12, 4)
GLASS_RIGHT = curve([(107, 116), (106, 48), (110, 32), (120, 24), (136, 24), (146, 32), (150, 48), (149, 116), (143, 125), (113, 125)], True)
PLATE = [(13, 128), (60, 127), (66, 129.5), (73, 127), (155, 126), (158, 140), (155, 145), (159, 159), (121, 160), (115, 157.5), (108, 160.6), (18, 162), (11, 156)]  # it has been dropped


def tanks_sheet(seed_): return Page(196, 166, seed=seed_)


def tanks_back():
    p = tanks_sheet(151)
    p.fill(GLASS_LEFT, HOLLOW)
    p.fill(GLASS_RIGHT, HOLLOW)
    return p


def ripple(p, x, y, color, s=1.0):
    """A small wave; too small for the pen, which would make a zigzag of it."""
    top = [(x + (t - 5) * s, y + s * 1.7 * math.sin(t * math.pi / 5)) for t in np.linspace(0, 10, 21)]
    p.fill(top + [(a, b + s * 1.8 * math.sin((a - x + 5 * s) / (10 * s) * math.pi) ** 0.6 if 0 < (a - x + 5 * s) / (10 * s) < 1 else b) for a, b in top[::-1]], color)


def tea():
    """The right glass full to the brim; the game cuts it off where the tea ends."""
    p = tanks_sheet(152)
    p.fill(GLASS_RIGHT, TEA)
    with p.inside(GLASS_RIGHT):
        for row in range(9):
            for col in range(4):
                ripple(p, 109 + col * 13 + (row % 2) * 6, 32 + row * 11.5, "2c6468")
    return p


def tea_top():
    """Its surface."""
    p = Page(44, 10, seed=153)
    wave = [(x, 5 + 1.7 * math.sin(x / 14 * 2 * math.pi)) for x in np.linspace(1.5, 42.5, 50)]
    p.fill(wave + [(42.5, 10), (1.5, 10)], TEA)
    p.fill([(x, y - 1.6) for x, y in wave] + [(x, y + 1.4) for x, y in wave[::-1]], "f4fbf2")
    return p


def tea_mark():
    """One second of spray."""
    p = Page(20, 6, seed=154)
    p.pen([(1, 3), (19, 3)], 5.4, INK, taper=(0, 0), press=0.05, shake=0.1)
    p.pen([(3, 3), (19, 3)], 2.6, BONE, taper=(0, 0), press=0.05, shake=0.1)
    return p


def drop(p, x, y, s, color):
    d = move(curve([(0, -13), (5, -4), (8.5, 4), (5, 10.5), (-5, 10.5), (-8.5, 4), (-5, -4)], True), x, y, s)
    p.fill(d, color)
    return d


def tea_drop():
    p = Page(24, 26, seed=155)
    p.outline(drop(p, 12, 13.6, 0.76, TEA), 1.4, "f4fbf2", again=0)
    p.pen(curve([(9, 15), (9.6, 18.2), (12, 19.4)]), 1.7, "f4fbf2")
    return p


def tea_dry():
    """Nothing left."""
    p = Page(30, 30, seed=156)
    p.outline(drop(p, 15, 15.6, 0.84, HOLLOW), 2.2, BONE, again=0)
    p.pen([(3, 23), (27, 8)], 5.6, INK, taper=(0, 0), press=0.05)
    p.pen([(3, 23), (27, 8)], 2.8, "f07a48", taper=(0, 0), press=0.05)
    return p


def patina(p, *spots):
    for x, y, a, b in spots:
        p.fill(ellipse(x, y, a, b, wob=0.22, rng=p.rng), PATINA)


def glass(p, shape, shine):
    p.outline(shape, 5.4, INK, again=0)
    p.outline(shape, 3, BONE, again=1)
    p.pen(curve(shine), 3.4, BONE, taper=(0.4, 0.5))


def tanks_plate(p, right=True):
    """The copper box they stand in, with a window for the number and one for the drop."""
    p.fill(PLATE, COPPER)
    with p.inside(PLATE):
        patina(p, (15, 129, 9, 7), (88, 160, 13, 4.5), (157, 154, 5, 9), (103, 128, 7, 5), (14, 152, 5, 9))
        p.hatch([(8, 154), (162, 152), (162, 166), (8, 166)], 62, 5, 1.2, keep=0.8)
        p.pen([(17, 130), (60, 129), (66, 131), (73, 129), (152, 128)], 1.5, "e2a06a")
        for q in ([(150, 139), (155, 143), (151, 149)], [(110, 155), (115, 159), (121, 155)]):  # dents
            p.pen(q, 1.5)
    p.outline(PLATE, 2.8, INK, again=1)
    windows = [[(20, 132.5), (97, 132), (97, 155), (19, 155.5)]] + ([[(108, 132), (149, 131.5), (150, 154), (107, 155)]] if right else [])
    for w in windows:
        p.fill(w, INK)
        p.pen([w[3], w[2], w[1]], 1.3, "e2a06a", taper=(0, 0))
    for x, y in ((102.4, 136), (102.6, 151)):
        p.fill(ellipse(x, y, 2.3, 2.3), INK)
        p.fill(ellipse(x - 0.4, y - 0.4, 1.2, 1.2), "e2a06a")


def tanks_front():
    p = tanks_sheet(157)
    hose = curve([(128, 21), (129, 11), (138, 6), (158, 6), (172, 12), (177, 28), (174, 52), (178, 74), (175, 92)])
    p.pen(hose, 12.5, INK, taper=(0, 0), press=0.05)
    p.pen(hose, 8, MOSS, taper=(0, 0), press=0.05)
    for a, b in zip(resample(hose, 7)[1:-1], resample(hose, 7)[2:]):  # ribs
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        p.pen([(a[0] - dy / n * 3.6, a[1] + dx / n * 3.6), (a[0] + dy / n * 1.2, a[1] - dx / n * 1.2)], 1.3)
    glass(p, GLASS_LEFT, [(30, 46), (27, 74), (29, 104)])
    glass(p, GLASS_RIGHT, [(114, 48), (112.5, 72), (114, 98)])
    cap = [(117, 17), (139, 16), (141, 27), (115, 28)]  # where the hose begins
    p.fill(cap, COPPER)
    with p.inside(cap):
        patina(p, (138, 26, 5, 4))
        p.hatch([(130, 14), (142, 14), (142, 30), (128, 30)], 80, 3.6, 1.1)
    p.outline(cap, 2.4, again=0)
    strap = [(93, 70), (109, 69), (110, 81), (93, 82)]  # holds the two together
    p.fill(strap, COPPER)
    with p.inside(strap):
        patina(p, (108, 80, 6, 4))
    p.outline(strap, 2.2, again=0)
    p.fill(ellipse(101, 75.5, 2.4, 2.4), INK)
    tanks_plate(p)
    # the nozzle: a brass grip with a lever, and its mouth
    lever = [(171, 92), (163, 92), (161, 96), (162, 111)]
    p.pen(lever, 6, INK, taper=(0, 0), press=0.05)
    p.pen(lever, 2.8, "b9c0b4", taper=(0, 0), press=0.05)
    collar = [(167, 86), (184, 86), (184, 94), (167, 94)]
    grip = [(168, 94), (183, 94), (181, 111), (170, 111)]
    mouth = [(170, 111), (181, 111), (188, 125), (163, 125)]
    for shape, color in ((grip, OCHRE), (mouth, COPPER), (collar, COPPER)):
        p.fill(shape, color)
        with p.inside(shape):
            if shape is mouth:
                patina(p, (184, 124, 6, 4))
            p.hatch([(178, 84), (190, 84), (190, 127), (177, 127)], 80, 3.4, 1.1)
        p.outline(shape, 2.2, again=0)
    for y in (99, 104):
        p.pen([(170, y), (178, y - 0.6)], 1.5)
    return p


def tanks_horn():
    """Old Wheezer has no tea. His horn looks at you instead, with room for what is stuck in it."""
    p = tanks_sheet(159)
    glass(p, GLASS_LEFT, [(30, 46), (27, 74), (29, 104)])
    for k, (a, b) in enumerate(((21, 122), (25, 114), (21, 106))):  # the bellows
        fold = [(132 - a, b - 5), (132 + a, b - 5.5), (132 + a, b + 4), (132 - a, b + 4)]
        p.fill(fold, PLUM if k % 2 == 0 else "a4603a")
        with p.inside(fold):
            p.hatch([(140, b - 6), (160, b - 6), (160, b + 5), (138, b + 5)], 70, 3.6, 1.1)
        p.outline(fold, 2.2, again=0)
    neck = [(123, 80), (149, 80), (143, 102), (122, 102)]
    p.fill(neck, COPPER)
    with p.inside(neck):
        patina(p, (125, 100, 6, 5))
        p.hatch([(136, 76), (152, 76), (152, 104), (134, 104)], 80, 3.6, 1.1)
    p.outline(neck, 2.4, again=0)
    x, y = 140, 48  # brass at the edge, copper towards the throat, which lies a little lower: he holds it up to you
    round_ = lambda k, a, cx=x, cy=y: (cx + k * math.cos(a), cy + k * math.sin(a))
    rim = [round_(36 + 1.1 * math.cos(a * 11), a) for a in np.linspace(0, 2 * math.pi, 120)[:-1]]
    bell = ellipse(x, y, 31.5, 31.5)
    p.fill(rim, OCHRE)
    p.outline(rim, 2.2, again=0)
    p.fill(bell, COPPER)
    with p.inside(bell):
        patina(p, (116, 64, 9, 8), (164, 30, 7, 8))
        p.hatch([(148, 20), (180, 20), (180, 90), (138, 90)], 60, 3.8, 1.2, keep=0.8)
    p.outline(bell, 1.8, again=0)
    p.pen([round_(28, a) for a in np.linspace(3.5, 4.6, 12)], 2.6, "f0c08c", taper=(0.4, 0.5))
    x, y = 137, 52
    throat = ellipse(x, y, 23.5, 22.5, wob=0.02, rng=p.rng)
    p.fill(throat, "5a3352")
    p.outline(throat, 2.4, again=0)
    p.fill(ellipse(x - 1, y + 2, 17, 15, wob=0.03, rng=p.rng), "3a2239")
    strap = [(93, 100), (110, 99), (110, 110), (93, 111)]
    p.fill(strap, COPPER)
    p.outline(strap, 2.2, again=0)
    p.fill(ellipse(101, 105, 2.4, 2.4), INK)
    tanks_plate(p)
    p.fill(ellipse(128, 138, 4.6, 4.8), OCHRE)  # the keyhole of his box
    p.fill([(126, 139), (130, 139), (132.6, 150), (123.4, 150)], OCHRE)
    return p


def brew(p, x, y, on):
    """More tea out of the same mulch: a dented copper pot, a bag of mulch in it, a drop at the spout."""
    x += 3
    handle = curve([(x + 38, y - 88), (x + 60, y - 94), (x + 65, y - 62), (x + 40, y - 34)])
    p.pen(handle, 13, INK, taper=(0, 0), press=0.05)
    p.pen(handle, 7, "8a5b3c" if on else PAPER, taper=(0, 0), press=0.05)
    spout = curve([(x - 34, y - 34), (x - 53, y - 56), (x - 54, y - 90), (x - 68, y - 98)]) + curve([(x - 56, y - 112), (x - 42, y - 96), (x - 38, y - 78), (x - 28, y - 72)])
    body(p, spout, COPPER, 60, on=on)
    pot = curve([(x - 26, y - 104), (x - 46, y - 76), (x - 48, y - 34), (x - 30, y - 6), (x + 2, y), (x + 32, y - 6), (x + 50, y - 36), (x + 46, y - 78), (x + 26, y - 104)], True)
    body(p, pot, COPPER, 66, on=on)
    if on:
        with p.inside(pot):
            patina(p, (x - 40, y - 22, 12, 16), (x + 26, y - 102, 16, 7), (x + 12, y - 2, 16, 6))
        p.outline(pot, 2.6)
    p.pen(curve([(x - 34, y - 70), (x - 38, y - 50), (x - 34, y - 34)]), 3.6, "f0c08c" if on else INK, taper=(0.4, 0.5))
    for q in ([(x - 22, y - 26), (x - 12, y - 17), (x - 6, y - 28)], [(x - 14, y - 32), (x - 11, y - 23)]):  # a dent
        p.pen(q, 2.2)
    lid = curve([(x - 32, y - 104), (x - 20, y - 122), (x + 2, y - 128), (x + 22, y - 121), (x + 33, y - 105), (x, y - 99)], True)
    body(p, lid, RUST, 60, on=on)
    knob = ellipse(x + 1, y - 135, 8, 8, wob=0.05, rng=p.rng)
    p.fill(knob, OCHRE if on else PAPER)
    p.outline(knob, 2.4)
    p.pen(curve([(x + 14, y - 104), (x + 20, y - 88), (x + 12, y - 76)]), 2.6, BONE if on else INK)  # the bag's string, and its label
    tag_ = move([(-11, -12), (10, -13), (12, 13), (-10, 14)], x + 10, y - 60, 1, 7)
    p.fill(tag_, BONE if on else PAPER)
    p.outline(tag_, 2.2)
    lf = move(curve([(-9, 1), (0, -6), (10, -2), (1, 6)], True), x + 10, y - 60, 0.95, -38)
    p.fill(lf, MOSS if on else INK)
    p.outline(lf, 1.5, again=0)
    p.outline(drop(p, x - 67, y - 72, 1.1, TEA if on else PAPER), 2.2, again=0)
    pool = ellipse(x - 60, y - 5, 19, 6, wob=0.05, rng=p.rng)
    p.fill(pool, TEA if on else PAPER)
    p.outline(pool, 2.2)
    for dx, h in ((-14, 166), (20, 172)):  # steam
        p.pen(curve([(x + dx, y - h + 32), (x + dx - 6, y - h + 22), (x + dx + 4, y - h + 12), (x + dx - 2, y - h)]), 3.4, INK)


def tank(p, x, y, on):
    """Another second of spray: the right tank by itself, with marks on it."""
    hose = curve([(x + 2, y - 150), (x + 8, y - 172), (x + 40, y - 172), (x + 58, y - 146), (x + 52, y - 104), (x + 58, y - 66)])
    p.pen(hose, 15, INK, taper=(0, 0), press=0.05)
    p.pen(hose, 9.5, MOSS if on else PAPER, taper=(0, 0), press=0.05)
    g = curve([(x - 40, y - 20), (x - 42, y - 108), (x - 34, y - 130), (x - 14, y - 142), (x + 8, y - 142), (x + 26, y - 130), (x + 34, y - 108), (x + 32, y - 20)])
    p.fill(g, "c3d6cd" if on else PAPER)
    with p.inside(g):
        if on:
            p.fill([(x - 50, y - 96)] + [(x - 50 + k, y - 96 + 3 * math.sin(k / 5.5)) for k in range(0, 100, 2)] + [(x + 50, y), (x - 50, y)], TEA)
            for row in range(5):
                for col in range(4):
                    ripple(p, x - 30 + col * 21 + (row % 2) * 10, y - 78 + row * 15, "2c6468", 1.5)
        p.pen([(x - 50 + k, y - 96 + 3 * math.sin(k / 5.5)) for k in range(0, 100, 2)], 3, "f4fbf2" if on else INK, taper=(0, 0))
        p.hatch([(x + 14, y - 146), (x + 40, y - 146), (x + 40, y), (x + 20, y)], 74, 5, 1.2, keep=0.7)
    p.pen(curve([(x - 29, y - 112), (x - 32, y - 86), (x - 30, y - 56)]), 4.4, "f4fbf2" if on else INK, taper=(0.4, 0.5))
    for k in range(4):  # four marks, and one more
        p.pen([(x + 8, y - 40 - k * 21), (x + 32, y - 40 - k * 21)], 4.6, INK, taper=(0, 0), press=0.05)
    p.outline(g, 3)
    cap = [(x - 18, y - 154), (x + 14, y - 156), (x + 18, y - 137), (x - 22, y - 135)]
    foot = [(x - 50, y - 26), (x - 6, y - 28), (x + 1, y - 24), (x + 8, y - 28), (x + 43, y - 29), (x + 46, y), (x - 53, y + 1)]
    for shape, spots in ((cap, ((x + 14, y - 138, 8, 6),)), (foot, ((x - 46, y - 24, 14, 8), (x + 30, y - 1, 18, 6)))):
        body(p, shape, COPPER, 66, on=on)
        if on:
            with p.inside(shape):
                patina(p, *spots)
            p.outline(shape, 2.4, again=0)
    for dx in (-38, 32):
        p.fill(ellipse(x + dx, y - 14, 3.4, 3.4), INK)
    body(p, [(x + 50, y - 68), (x + 66, y - 69), (x + 64, y - 38), (x + 53, y - 38)], OCHRE, 80, 2.4, on=on)
    body(p, [(x + 52, y - 38), (x + 65, y - 38), (x + 74, y - 18), (x + 47, y - 17)], COPPER, 80, 2.4, on=on)


def stain_tanks():
    return stain(480, 190, curve([(456, -12), (442, 28), (424, 62), (396, 82), (280, 90), (208, 104), (196, 130), (174, 146), (166, 168), (74, 175), (-12, 170)]), 40, 158, [(-12, -12)])


def bud_back():
    """A root on its way to a flower: 240 x 34."""
    p = Page(240, 34, seed=60)
    p.pen(curve([(4, 20), (60, 15), (130, 23), (204, 16)]), 2.6, SCRATCH, taper=(0, 0))
    b = move(curve([(0, 10), (-9, 0), (0, -14), (9, 0)], True), 220, 16, 1, 30)
    p.fill(b, HOLLOW)
    p.outline(b, 2, SCRATCH)
    return p


def bud_fill():
    p = Page(240, 34, seed=61)
    p.pen(curve([(4, 20), (60, 15), (130, 23), (204, 16)]), 5.4, "95a052", taper=(0, 0), press=0.25)
    for k in range(8):
        x = 22 + k * 23
        y = 18 + 3 * math.sin(k)
        lf = move(curve([(0, 0), (6, -5), (15, -1), (7, 4)], True), x, y, 1, -48 if k % 2 else 44)
        p.fill(lf, "95a052")
    b = move(curve([(0, 10), (-9, 0), (0, -14), (9, 0)], True), 220, 16, 1, 30)
    p.fill(b, LILAC)
    p.outline(b, 2, BONE)
    return p


def wax():
    p = Page(32, 32, seed=62)
    w = ellipse(16, 16, 13, 12, wob=0.09, rng=p.rng)
    p.fill(w, RUST)
    p.outline(w, 1.8, BONE)
    p.fill(ellipse(12, 14, 2.4, 3), INK)
    p.fill(ellipse(20, 14, 2.4, 3), INK)
    p.pen([(12, 21), (20, 21)], 1.6)
    return p


def wax_none():
    p = Page(32, 32, seed=63)
    p.outline(ellipse(16, 16, 12, 11, wob=0.09, rng=p.rng), 1.9, "9a8197", again=1.6)
    return p


def eye():
    p = Page(40, 26, seed=64)
    e = curve([(4, 14), (19, 4), (36, 13), (19, 22)], True)
    p.fill(e, BONE)
    p.fill(ellipse(20, 13, 4.6, 6), INK)
    return p


def map_sheet():
    """Paper hatched over where you have not been: 256 x 138, the map lies in its middle."""
    p = Page(256, 138, seed=65)
    s = rag(p, [(128, 4), (250, 68), (129, 133), (6, 69)], 1.4)
    p.fill(s, PAPER)
    with p.inside(s):
        p.hatch(s, 45, 5.4, 1.2, SCRATCH)
        p.hatch(s, -45, 6, 1.1, SCRATCH, keep=0.7)
    return p


def map_edge():
    p = Page(256, 138, seed=65)
    p.outline(rag(p, [(128, 4), (250, 68), (129, 133), (6, 69)], 1.4), 3, INK, again=2)
    p.outline(rag(p, [(128, 2), (253, 68), (129, 136), (3, 69)], 1.0), 1.8, BONE, again=0)
    return p


def mark(shape, color, seed_, more=None):
    p = Page(26, 26, seed=seed_)
    p.fill(move(shape, 13, 14, 1.28), INK)
    p.fill(move(shape, 13, 14), color)
    if more:
        more(p)
    return p


HOUSE = [(-7, 6), (-7, -3), (0, -10), (7, -3), (7, 6)]


def mark_start(): return mark([(-8, 6), (-6, -4), (0, -7), (6, -4), (8, 6)], TEAL, 66)
def mark_place(): return mark(HOUSE, OCHRE, 67)
def mark_done(): return mark(HOUSE, "8d8672", 68)
def mark_boss(): return mark([(-9, 7), (-10, -8), (-4, -2), (0, -10), (4, -2), (10, -8), (9, 7)], "c8583a", 69)
def mark_secret(): return mark([(0, -9), (3, -3), (9, -1), (4, 3), (6, 9), (0, 5), (-6, 9), (-4, 3), (-9, -1), (-3, -3)], BONE, 70)
def mark_you(): return mark([(0, -10), (7, 7), (0, 3), (-7, 7)], "fff4d2", 71)


# ------------------------------------------------ the belt: one strip of ink at the bottom middle with all that is his (1.3)

SHIELD, LIGHT = "58b8ff", "e6f6ff"  # much stronger than the pale blue of the tea


def shine(p, lines, width, color, soft, strength=1.0):
    """Light round the lines: the only soft edge in the HUD. It goes on an empty page, before anything else."""
    m = Image.new("L", p.img.size, 0)
    d = ImageDraw.Draw(m)
    for line in lines:
        d.line(p._up(line), fill=255, width=round(width * K), joint="curve")
    p.img.paste(rgb(color), (0, 0) + p.img.size)
    p.seen = m.filter(ImageFilter.GaussianBlur(soft * K)).point(lambda v: min(255, int(v * strength)))


def light(p, lines, width):
    """Lines of light, with ink on both sides so that they are drawn ones."""
    for wide, color, ends in ((width * 1.7, INK, 0), (width, SHIELD, 0), (width * 0.42, LIGHT, 0.14)):
        for line in lines:
            p.pen(line, wide, color, shake=0.16, taper=(ends, ends), press=0.3 if ends else 0.16)


def health_shield():
    """The crust, all round the coffin of health. It lies over health_back at 1.04 times its size, 25 further left and up, and is empty inside."""
    p = Page(316, 102, seed=171)
    on = lambda points: move(points, 25, 25, 1.04)
    sides = [[(-3, 25), (-1.6, 14.6), (28.4, -2)], [(26, -3), (84, -0.6), (150, -1.4), (205, 1.6), (254.6, 1.2)],
             [(253, -0.6), (254.4, 14), (252.6, 33), (254, 50)], [(255.4, 48.4), (196, 48.8), (130, 51.6), (76, 50.6), (26, 53.4)], [(29, 52.4), (-1.4, 35.6), (-3, 24)]]
    sides = [on(curve(s) if len(s) > 3 else s) for s in sides]
    shine(p, sides, 9, SHIELD, 5.6, 1.5)
    light(p, sides, 5.2)
    p.erase(on([(4.6, 17.4), (29.6, 3.6), (247.6, 7.6), (247.6, 42.4), (29.6, 46.4), (4.6, 32.6)]))
    return p


SPLINTERS = [[(-10, 3.6), (0, -3.6), (10, -1.6)], [(-9.5, -1.6), (9.5, 1)]]  # bits of the ring
SLIVERS = [[(-10.5, 2.4), (1, -5), (10, -1.6), (0, 2.8)], [(-6, 4.6), (1.4, -6.4), (6, 4)]]


def shield_bit(k):
    """What flies off when the crust breaks."""
    p = Page(32, 24, seed=172 + k)
    if k < 2:
        line = move(SPLINTERS[k], 16, 12)
        shine(p, [line], 4.4, SHIELD, 2.1, 1.5)
        light(p, [line], 4)
    else:
        shape = move(SLIVERS[k - 2], 16, 12)
        shine(p, [shape + [shape[0]]], 3.6, SHIELD, 2.1, 1.5)
        p.fill(shape, SHIELD)
        p.fill(move(SLIVERS[k - 2], 15.6, 11.6, 0.5), LIGHT)
        p.outline(shape, 1.3, again=0)
    return p


# The next growth. root_back and root_fill: 310 x 48, the middle of the root at a height of 24; it begins at 10 and ends at 290, under the
# bud, which is a page of its own, 48 x 48, with its middle 16 further right.
ROOT = [(11, 5), (15, 9), (32, 7.4), (50, 9.6), (68, 6.6), (94, 7.4), (114, 9), (132, 6), (160, 6.4), (180, 8.4), (198, 5.4), (224, 5.6), (244, 7), (260, 4.4), (278, 3.6), (290, 3)]
QUARTERS = (80, 150, 220)


def root_line(x): return 24 + (2 * math.sin(x / 27) + 1.1 * math.sin(x / 9.7)) * min(1, (290 - x) / 40)


def root(full):
    p = Page(310, 48, seed=177)
    skin, dark, vein = ("7d8f3e", "95a052", INK) if full else (HOLLOW, "8a7086", SCRATCH)
    up, low = [(x, root_line(x) - r) for x, r in ROOT], [(x, root_line(x) + r * (1.2 if k % 2 else 0.9)) for k, (x, r) in enumerate(ROOT)]
    shape = curve(up + low[::-1], True, 10)
    for x, long, lean in ((22, 12, -8), (56, 13, 5), (106, 14, -9), (126, 10, 8), (176, 13, 7), (190, 9, -5), (240, 13, 9)):  # rootlets
        y = root_line(x) + 5
        p.pen(curve([(x, y), (x + lean * 0.2, y + long * 0.55), (x + lean, y + long)]), 3.8, dark, taper=(0, 0.7))
    p.fill(shape, skin)
    with p.inside(shape):
        if full:
            p.pen([(x, y + 3.4) for x, y in curve(up)], 4.4, "b4c06a", taper=(0.02, 0.2), press=0.3)
        for x, long in ((20, 40), (72, 34), (118, 44), (152, 22), (184, 40), (230, 34)):  # its grain runs along it
            p.pen(curve([(x, root_line(x) + 1), (x + long * 0.5, root_line(x + long * 0.5) + 3), (x + long, root_line(x + long) + 1)]), 1.7, vein, taper=(0.4, 0.5))
        p.hatch([(0, 27), (300, 27), (300, 46), (0, 46)], 62, 6, 1.2, keep=0.6)
    p.outline(shape, 2.4, BONE, again=0)
    for x in QUARTERS:  # a nick from above
        y = root_line(x) - 10
        p.fill([(x - 2.8, y), (x + 2.8, y), (x + 0.3, y + 9)], INK)
    return p


def root_back(): return root(False)
def root_fill(): return root(True)


def bud(open_):
    p = Page(48, 48, seed=179)
    on = lambda points: move(curve(points, True, 8), 24, 22, 1.02, 6)
    if open_:
        f, inner = on([(0, 17), (-10, 12), (-15, 1), (-13.5, -13), (-6.5, -6), (0, -18), (6.5, -6), (13.5, -13), (15, 1), (10, 12)]), on([(0, 17), (-7, 6), (0, -18), (7, 6)])
        leaves = [(0, 41), (9, 42), (18, 36), (21, 26), (12, 30), (4, 36)]
    else:  # still shut, its leaves close about it
        f = on([(0, 18), (-9, 14), (-13, 5), (-11.5, -4), (-5.5, -11), (0.5, -13), (6.5, -11), (12, -4), (13, 5), (9, 14)])
        leaves = [(0, 41), (8, 42), (17, 37), (20, 27), (12, 30), (4, 36)]
    p.fill(f, "b679b2" if open_ else "694864")
    with p.inside(f):
        if open_:
            p.fill(inner, "dba6d6")
            p.outline(inner, 1.8, INK, again=0)
        else:  # petals wound round each other, like a rose that has not decided yet
            for petal in ([(-14, -1), (-5, 3), (4, -1), (9, -13)], [(14, 2), (5, 8), (-4, 5), (-8, 1.5)], [(-3, -13), (-1, -7), (5, -5)]):
                p.pen(move(curve(petal), 24, 22, 1.02, 6), 2.2, taper=(0, 0.3))
        p.hatch(move([(4, -20), (20, -20), (20, 20), (4, 20)], 24, 22), 64, 4, 1.1)
    p.outline(f, 2.4, BONE, again=0)
    for side in (-1, 1):
        lf = [(24 + side * x, y) for x, y in curve(leaves, True)]
        p.fill(lf, "95a052" if open_ else "5d6340")
        p.outline(lf, 1.8, BONE, again=0)
    return p


def root_bud(): return bud(False)
def root_bud_open(): return bud(True)


def root_leaf():
    """Two leaves where the growth has got to; its foot is at (18, 26) and stands on the middle of the root."""
    p = Page(40, 32, seed=178)
    for shape, vein, color in (([(17, 26), (10, 22), (3, 12), (4, 6), (13, 10), (18, 19)], [(17, 24), (12, 16), (7, 10)], "8f9c4a"),
                               ([(17, 26), (19, 14), (27, 5), (37, 5), (36, 14), (27, 23)], [(19, 23), (26, 15), (33, 9)], "b4c06a")):
        lf = curve(shape, True)
        p.fill(lf, color)
        p.outline(lf, 2.4, again=0)
        p.pen(curve(vein), 1.5, taper=(0, 0.5))
    return p


def stain_belt():
    """The ink they lie on; the game keeps 60 at each end and stretches what lies between."""
    top = [(12, 150), (15, 98), (24, 50), (50, 25), (92, 19)] + [(x, 19.5 + 1.6 * math.sin(x / 41) + 0.8 * math.sin(x / 17)) for x in range(130, 590, 40)]
    return stain(700, 128, curve(top + [(608, 19), (650, 25), (676, 50), (685, 98), (688, 150)]), 62, 179, [])


def smooth_noise(gen, wide, high, cells):
    small = Image.fromarray((gen.random((max(2, round(cells * high / wide)), cells)) * 255).astype("uint8"))
    return np.asarray(small.resize((wide, high), Image.BICUBIC), float) / 255 - 0.5


def low_edges():
    """Red ink that soaks in from the edges of the screen when he is nearly dead. Half as fine as the others: 640 x 360 for a whole screen,
    of any shape; it is so soft that stretching does not show."""
    p = Page(640, 360)
    w, h = p.img.size
    gen = np.random.default_rng(181)
    y, x = np.mgrid[0:h, 0:w] * 1280 / w  # in steps of a screen of 1280 x 720
    x += 64 * smooth_noise(gen, w, h, 16) + 24 * smooth_noise(gen, w, h, 44)
    y += 40 * smooth_noise(gen, w, h, 16) + 26 * smooth_noise(gen, w, h, 44)
    a, b = np.clip(1 - np.minimum(x, 1280 - x) / 150, 0, 1.4), np.clip(1 - np.minimum(y, 720 - y) / 82, 0, 1.4)
    deep = np.sqrt(a * a + b * b)  # 0 where the paper is dry, 1 at the edge, more in the corners
    ease = lambda v, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1))
    wet = 0.2 * ease(deep, 0, 0.42) + 0.36 * ease(deep, 0.4, 1.2)  # never more than a little over half: vermin come from there
    wet += 0.07 * np.exp(-((deep - 0.36) / 0.07) ** 2)  # the darker line that ink leaves where it dries
    wet *= 1 + 0.5 * smooth_noise(gen, w, h, 26)
    p.img = Image.new("RGB", (w, h), rgb("8f1d14"))
    p.seen = Image.fromarray(np.clip(wet * 255 + gen.random((h, w)) - 0.5, 0, 160).astype("uint8"))
    return p


# The two tanks on the belt, at six tenths. The large ones crumble at that size, so these are drawn again with fewer and thicker strokes.
# Same places as on the large sheet, times 0.6: here a page of 118 x 100 that is shown as it is. Mulch, tea_top and lid are the large ones.

def six(points): return [(x * 0.6, y * 0.6) for x, y in points]


PLATE_SMALL = [(4, 77), (40, 76.4), (62, 77.4), (95, 76), (96.6, 85), (95, 96), (70, 97), (66, 95.6), (62, 97.2), (5, 97.6), (3, 88)]


def tea_small():
    p = Page(118, 100, seed=182)
    p.fill(six(GLASS_RIGHT), TEA)
    with p.inside(six(GLASS_RIGHT)):
        for row in range(5):
            for col in range(3):
                ripple(p, 68 + col * 13 + (row % 2) * 6.5, 24 + row * 11, "2c6468", 0.92)
    return p


def tea_mark_small():
    p = Page(16, 6, seed=183)
    p.pen([(0, 3), (16, 3)], 5.6, INK, taper=(0, 0), press=0.04, shake=0)
    p.pen([(1.5, 3), (16, 3)], 2.6, BONE, taper=(0, 0), press=0.04, shake=0)
    return p


def glass_small(p, shape):
    p.outline(six(shape), 4.2, INK, again=0)
    p.outline(six(shape), 2.4, BONE, again=0)


def lump(p, shape, color, *spots, wide=1.8):
    p.fill(shape, color)
    with p.inside(shape):
        patina(p, *spots)
    p.outline(shape, wide, again=0)


def plate_small(p):
    lump(p, PLATE_SMALL, COPPER, (5, 97, 8, 6), (95, 77, 9, 5), (64, 97, 6, 4), wide=2.2)
    for w in ([(7, 79.6), (65, 79.2), (65, 93.6), (7, 94)], [(70, 79), (91.6, 78.8), (92, 93.4), (70, 93.6)]):
        p.fill(w, INK)


def tanks_front_small():
    p = Page(118, 100, seed=184)
    hose = six(curve([(128, 21), (129, 11), (138, 6), (158, 6), (172, 12), (177, 28), (174, 52), (178, 74), (175, 92)]))
    p.pen(hose, 8.6, INK, taper=(0, 0), press=0.04)
    p.pen(hose, 5.2, MOSS, taper=(0, 0), press=0.04)
    p.pen([(x - 1, y) for x, y in hose[30:-6]], 1.4, "a9b465", taper=(0.2, 0.2))
    glass_small(p, GLASS_LEFT)
    glass_small(p, GLASS_RIGHT)
    p.pen(six(curve([(30, 48), (27, 74), (29, 100)])), 2.6, BONE, taper=(0.3, 0.4))
    lump(p, six([(116, 14), (140, 13), (142, 28), (114, 29)]), COPPER, (84, 17, 4, 3))
    lump(p, six([(92, 68), (110, 67), (111, 83), (92, 84)]), COPPER, (66, 50, 4, 3))
    plate_small(p)
    p.pen(six([(171, 92), (161, 93), (160, 111)]), 5, INK, taper=(0, 0), press=0.04)
    p.pen(six([(171, 92), (161, 93), (160, 111)]), 2.4, "c8cfc2", taper=(0, 0), press=0.04)
    lump(p, six([(167, 90), (185, 90), (182, 112), (169, 112)]), OCHRE)
    lump(p, six([(169, 111), (182, 111), (190, 127), (161, 127)]), COPPER, (113, 76, 4, 3))
    return p


def tanks_horn_small():
    """Old Wheezer's. What is stuck in it lies round (82, 31), 22 wide."""
    p = Page(118, 100, seed=185)
    glass_small(p, GLASS_LEFT)
    p.pen(six(curve([(30, 48), (27, 74), (29, 100)])), 2.6, BONE, taper=(0.3, 0.4))
    for y, color in ((73.4, PLUM), (67.4, "a4603a"), (61.4, PLUM)):  # the bellows
        lump(p, [(66, y - 2.8), (92, y - 3), (92, y + 2.8), (66, y + 2.8)], color)
    lump(p, [(73, 48), (90, 48), (87, 59), (74, 59)], COPPER, (75, 58, 4, 3))
    lump(p, six([(92, 98), (111, 97), (111, 111), (92, 112)]), COPPER)
    round_ = lambda k, n: [(83 + k * math.cos(a), 29 + k * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n)[:-1]]
    lump(p, [(83 + (22 + 0.8 * math.cos(a * 9)) * math.cos(a), 29 + (22 + 0.8 * math.cos(a * 9)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)[:-1]], OCHRE)
    lump(p, round_(18.4, 60), COPPER, (69, 39, 5, 5), (98, 19, 4, 5), wide=1.5)
    p.pen([(83 + 16.4 * math.cos(a), 29 + 16.4 * math.sin(a)) for a in np.linspace(3.5, 4.6, 12)], 1.8, "f0c08c", taper=(0.4, 0.5))
    throat = ellipse(82, 31, 13.8, 13.4)
    p.fill(throat, "3a2239")
    p.outline(throat, 1.7, again=0)
    plate_small(p)
    p.fill(ellipse(81, 83.4, 2.9, 3), OCHRE)
    p.fill([(79.8, 84), (82.2, 84), (84, 91), (78, 91)], OCHRE)
    return p


BOSS = [(8, 26), (40, 8), (612, 12), (612, 48), (40, 54), (8, 38)]


def boss_back():
    p = Page(624, 62, seed=72)
    p.fill(BOSS, HOLLOW)
    p.outline(BOSS, 3.4, BONE, again=2)
    return p


def boss_fill():
    p = Page(624, 62, seed=73)
    p.fill(BOSS, "8d4f86")
    with p.inside(BOSS):
        p.hatch([(0, 38), (624, 34), (624, 62), (0, 62)], 60, 5, 1.3)
        p.hatch([(0, 0), (624, 0), (624, 62), (0, 62)], 84, 26, 1.2, keep=0.7)
    p.outline(BOSS, 3.4, BONE, again=2)
    return p


# ------------------------------------------------ growths: each on a scrap of its own odd shape, 64 x 64

SHAPES = [
    curve([(0, -28), (24, -23), (28, 0), (22, 22), (0, 27), (-23, 21), (-27, -2), (-22, -24)], True),
    [(-14, -29), (15, -30), (26, -12), (17, 28), (-16, 29), (-25, -11)],
    curve([(-23, 27), (-25, -5), (-17, -23), (0, -30), (18, -22), (25, -4), (23, 27)]),
    [(-23, -24), (0, -30), (25, -21), (26, 7), (2, 30), (-26, 9)],
    [(-24, 26), (-21, -15), (0, -31), (22, -14), (25, 27)],
    curve([(-26, -21), (0, -25), (27, -20), (22, 0), (27, 24), (0, 27), (-27, 23), (-22, 1)], True),
    [(-27, -20), (24, -26), (28, 22), (-24, 27)],
    curve([(0, -30), (17, -19), (28, 0), (18, 20), (0, 29), (-19, 19), (-28, -1), (-17, -20)], True),
    curve([(0, -31), (14, -10), (25, 8), (16, 26), (-2, 29), (-20, 24), (-25, 7), (-12, -12)], True),
    [(-20, -26), (22, -28), (27, 26), (-28, 28)],
    [(-29, -4), (-14, -27), (17, -26), (29, 0), (15, 27), (-16, 26)],
    curve([(-27, -14), (-10, -27), (14, -26), (27, -8), (20, 12), (24, 27), (0, 24), (-22, 28), (-20, 8)], True),
    [(0, -31), (28, -8), (18, 27), (-17, 28), (-28, -6)],
    curve([(-28, -18), (0, -28), (28, -18), (18, 6), (0, 30), (-18, 7)], True),
    [(-27, -26), (26, -22), (14, 0), (28, 27), (-25, 25), (-15, 1)],
    curve([(-22, -26), (20, -28), (29, 4), (12, 28), (-14, 27), (-29, 2)], True),
    [(-25, -12), (-8, -30), (24, -24), (27, 14), (8, 29), (-26, 24)],
    [(-24, -27), (2, -24), (25, -29), (22, 2), (27, 26), (-3, 29), (-27, 25), (-23, -1)],
    curve([(-29, 2), (-20, -20), (2, -29), (22, -20), (29, 3), (19, 23), (-2, 28), (-22, 22)], True),
    [(-26, 27), (-28, -12), (-9, -30), (12, -28), (28, -10), (25, 28)],
    curve([(-27, -24), (4, -29), (27, -22), (24, 4), (10, 27), (-10, 28), (-25, 6)], True),
    [(-19, -29), (20, -27), (28, -8), (22, 27), (-21, 28), (-28, -9)],
    curve([(0, -31), (22, -22), (25, 2), (13, 22), (0, 31), (-13, 22), (-25, 2), (-22, -22)], True),
    [(-29, -17), (-15, -28), (28, -24), (29, 18), (14, 28), (-28, 24)],
    curve([(-20, -28), (12, -29), (28, -14), (22, 8), (27, 25), (2, 28), (-26, 26), (-28, 0)], True),
    [(-29, -16), (-6, -28), (28, -24), (25, 2), (29, 25), (-26, 28)],
    curve([(-29, 20), (-27, -8), (-10, -27), (13, -27), (28, -8), (29, 20), (0, 27)], True),
    curve([(-20, -27), (2, -30), (21, -25), (19, -4), (28, 21), (4, 29), (-27, 23), (-19, -4)], True),
    [(0, -31), (12, -23), (27, -22), (24, -3), (29, 14), (13, 21), (2, 30), (-12, 22), (-28, 17), (-23, 0), (-28, -18), (-11, -22)],
    curve([(-29, -3), (-20, -23), (4, -28), (24, -19), (29, 4), (17, 24), (-7, 28), (-25, 17)], True),
    [(-28, -22), (24, -29), (28, 6), (18, 28), (-19, 26), (-26, 6)],
    curve([(-16, -29), (14, -30), (25, -16), (15, 4), (18, 28), (-15, 29), (-14, 5), (-26, -14)], True),
    [(-22, 28), (-26, -14), (-15, -29), (17, -27), (27, -11), (22, 28)],
    curve([(-24, 24), (-28, -2), (-14, -26), (6, -30), (25, -17), (24, 6), (29, 26), (10, 23), (-6, 29)], True),
    [(-29, -21), (-2, -25), (28, -30), (30, 23), (2, 25), (-28, 29)],
    curve([(-25, -23), (0, -28), (25, -25), (28, 3), (19, 27), (-18, 28), (-29, 5)], True),
    [(-26, -28), (22, -25), (29, 1), (23, 26), (-25, 28), (-30, -2)],
]


def icon(index, color, draw):
    p = Page(64, 64, seed=80 + index)
    s = move(SHAPES[index], 32, 32)
    p.fill(s, color)
    with p.inside(s):
        p.hatch([(40, 0), (64, 0), (64, 64), (34, 64)], 60, 5, 1.0, keep=0.55)
        draw(p, lambda pts, turn=0, size=1.0: move(pts, 32, 32, size, turn))
    p.outline(s, 4.6, INK, again=0)
    p.outline(s, 2.4, BONE, again=1.2)
    return p


def cloud(p, q, dx, dy, s=1.0, color=INK):
    for x, y, rr in ((-9, 2, 7), (0, -4, 9), (9, 1, 7), (1, 5, 8)):
        p.fill(q(ellipse(dx + x * s, dy + y * s, rr * s, rr * s)), color)


def toadstool(p, q, dx, dy, s=1.0):
    at = lambda pts: q([(dx + x * s, dy + y * s) for x, y in pts])
    p.fill(at([(-5, 14), (-3, -2), (4, -2), (6, 14)]), BONE)
    p.outline(at([(-5, 14), (-3, -2), (4, -2), (6, 14)]), 1.8, again=0)
    p.fill(at(curve([(-17, 1), (-12, -12), (0, -18), (13, -12), (17, 1), (0, 3)], True)), RUST)
    p.outline(at(curve([(-17, 1), (-12, -12), (0, -18), (13, -12), (17, 1), (0, 3)], True)), 2, again=0)
    for x, y in ((-7, -7), (3, -12), (9, -4)):
        p.fill(at(ellipse(x, y, 2.4, 2)), BONE)


def shovel(p, q, turn, head=TEAL):
    p.pen(q([(0, -24), (0, 6)], turn), 5, INK, taper=(0, 0), press=0.1)
    p.pen(q([(-6, -24), (6, -24)], turn), 5, INK, taper=(0, 0), press=0.1)
    s = q(curve([(-9, 2), (0, 0), (9, 2), (8, 14), (0, 24), (-8, 14)], True), turn)
    p.fill(s, head)
    p.outline(s, 2.2, again=0)


def rooting(p, q, dx=0, dy=0, s=1.0):
    for x in (-17, -7, 6, 16):
        p.pen(q(curve([(dx, dy - 16 * s), (dx + x * 0.25 * s, dy), (dx + x * s, dy + 20 * s)])), 6 * s, INK, taper=(0, 0.8))
    p.pen(q([(dx, dy - 24 * s), (dx, dy - 8 * s)]), 7 * s, INK, taper=(0, 0))


def draw_spore_burst(p, q):
    toadstool(p, q, 0, 8, 0.95)
    for a in (-150, -120, -90, -60, -30):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.fill(q(ellipse(x * 23, 4 + y * 23, 2.6, 2.6)), INK)


def draw_festering(p, q):
    shovel(p, q, 28, "95a052")
    for x, y, r in ((-14, 4, 3.4), (-19, 13, 2.4), (15, -12, 2.6)):
        p.fill(q(ellipse(x, y, r, r)), INK)


def draw_comfy_rot(p, q):  # a stuffed knapsack with a contented face
    for x in (-15, 15):
        p.pen(q(curve([(x, -8), (x * 1.5, 4), (x, 17)])), 4)
    s = q(curve([(-15, 20), (-17, 0), (-13, -12), (13, -12), (17, 0), (15, 20), (0, 23)], True))
    p.fill(s, OCHRE)
    p.outline(s, 2.4, again=0)
    f = q([(-16, -12), (-9, -19), (9, -19), (16, -12), (13, -3), (-13, -3)])
    p.fill(f, RUST)
    p.outline(f, 2.4, again=0)
    for x in (-6, 6):
        p.pen(q(curve([(x - 4, 5), (x, 8), (x + 4, 5)])), 2.2)
    p.pen(q(curve([(-5, 14), (0, 17), (6, 13)])), 2.2)
    for x in (-8, 2, 10):
        p.pen(q([(x, -19), (x + 2, -26)]), 2.6, "5f6b33")


def draw_mold(p, q):  # a skull with a hat of mold
    s = q(curve([(-14, 0), (-12, -14), (0, -19), (12, -14), (14, 0), (8, 8), (7, 18), (-7, 18), (-8, 8)], True))
    p.fill(s, BONE)
    p.outline(s, 2.2, again=0)
    for x in (-6, 6):
        p.fill(q(ellipse(x, -1, 4, 4.6)), INK)
    for x in (-3, 0, 3):
        p.pen(q([(x, 11), (x, 18)]), 1.5)
    cloud(p, q, 0, -18, 0.8, "5f6b33")


def draw_thorns(p, q):
    line = q(curve([(-24, 18), (-12, 2), (4, 6), (10, -8), (24, -18)]))
    p.pen(line, 6, INK, taper=(0, 0.3))
    for i, (x, y) in enumerate(resample(line, 9)[1:]):
        side = 1 if i % 2 else -1
        p.fill([(x - 4, y), (x + 4, y), (x + side * 5, y + side * 14)], INK)


def draw_pumpkin(p, q):
    for x, w in ((-9, 11), (9, 11), (0, 10)):
        p.fill(q(ellipse(x, 5, w, 14)), "bf6a34")
        p.outline(q(ellipse(x, 5, w, 14)), 1.8, again=0)
    p.pen(q([(0, -8), (4, -20)]), 5, "5f6b33", taper=(0, 0))
    for x in (-8, 8):
        p.fill(q([(x - 5, 4), (x, -4), (x + 5, 4)]), INK)
    p.fill(q([(-12, 9), (-5, 12), (0, 9), (5, 12), (12, 9), (6, 17), (-6, 17)]), INK)


def draw_roots(p, q): rooting(p, q)


def draw_sap(p, q):  # a cut stem that squirts
    p.pen(q([(-24, 20), (-6, 4)]), 13, INK, taper=(0, 0), press=0)
    p.pen(q([(-23, 19), (-7, 5)]), 8, "5f6b33", taper=(0, 0), press=0)
    p.fill(q(ellipse(-5, 3, 5, 7, 45)), BONE)
    p.outline(q(ellipse(-5, 3, 5, 7, 45)), 2, again=0)
    for a, d, s in ((-78, 21, 0.8), (-42, 25, 1.0), (-8, 21, 0.8)):
        x, y = -3 + math.cos(math.radians(a)) * d, 1 + math.sin(math.radians(a)) * d
        drop = move(curve([(-11, 0), (2, -5), (7, 0), (2, 5)], True), *q([(x, y)])[0], s, a)
        p.fill(drop, OCHRE)
        p.outline(drop, 2, again=0)
        p.pen(q([(-3 + math.cos(math.radians(a)) * 5, 1 + math.sin(math.radians(a)) * 5), (-3 + math.cos(math.radians(a)) * 10, 1 + math.sin(math.radians(a)) * 10)]), 2)


def draw_paws(p, q):
    s = q(curve([(-16, 20), (-17, 4), (0, -4), (17, 4), (16, 20), (0, 25)], True))
    p.fill(s, INK)
    for k in range(5):
        x = -17 + k * 8.5
        top = -22 + abs(k - 2) * 4
        p.fill(q([(x - 4, 6), (x + 1, top), (x + 4, 6)]), INK)


def draw_tunnel(p, q):  # a mound with something racing beneath it
    p.fill(q(curve([(-28, 12), (-14, 4), (-4, -12), (8, -14), (18, 2), (30, 10), (30, 34), (-28, 34)])), WOOD)
    p.pen(q(curve([(-28, 12), (-14, 4), (-4, -12), (8, -14), (18, 2), (30, 10)])), 3)
    for y, x in ((14, -20), (20, -14), (26, -20)):
        p.pen(q([(x, y), (x + 26, y - 1)]), 2.6)
    p.fill(q([(8, 8), (22, 19), (8, 30)]), INK)


def draw_claw(p, q):
    shovel(p, q, 38, TEAL)
    shovel(p, q, -38, RUST)


def draw_worm(p, q):  # an ear to the ground: a worm with a very big eye
    line = q(curve([(-22, 18), (-18, 2), (-6, 4), (-2, 18), (10, 18), (12, 0), (6, -10)]))
    p.pen(line, 11, INK, taper=(0.3, 0), press=0.05)
    p.pen(line, 7, "c98a86", taper=(0.3, 0), press=0.05)
    p.fill(q(ellipse(5, -13, 10, 9)), INK)
    p.fill(q(ellipse(5, -13, 7.6, 6.8)), BONE)
    p.fill(q(ellipse(7, -13, 3, 4)), INK)


def draw_fermented(p, q):
    b = q(curve([(-5, -22), (-5, -8), (-15, 4), (-14, 20), (0, 24), (14, 20), (15, 4), (5, -8), (5, -22)], True))
    p.fill(b, "8a9448")
    p.outline(b, 2.6, again=0)
    p.fill(q([(-6, -28), (6, -28), (6, -19), (-6, -19)]), WOOD)
    for x, y, r in ((-5, 10, 3), (4, 4, 2.6), (6, 14, 3.4)):
        p.outline(q(ellipse(x, y, r, r)), 1.6, INK, again=0)


def draw_rooted(p, q):  # roots under a line of earth
    p.fill(q([(-34, -34), (34, -34), (34, -8), (-34, -6)]), BONE, 0.85)
    p.pen(q([(-30, -6), (30, -8)]), 3.4, INK, taper=(0, 0))
    rooting(p, q, 0, 6, 0.85)
    for x in (-9, 9):
        p.pen(q([(x - 4, -16), (x + 4, -16)]), 2.4)


def draw_fungal_cap(p, q):
    toadstool(p, q, 0, 4, 1.25)
    p.pen(q(curve([(-24, 22), (-10, 18), (0, 23), (12, 18), (24, 22)])), 3)


def draw_moles(p, q):  # two mole skulls, all snout, with digging claws
    for x, s in ((-11, 1), (12, 0.88)):
        at = lambda pts: q([(x + a * s, 2 + b * s) for a, b in pts])
        for side in (-1, 1):
            p.pen(at([(side * 6, 8), (side * 11, 19)]), 3, BONE, taper=(0, 0.6))
        h = at([(-10, -9), (-5, -15), (5, -15), (10, -9), (8, 0), (2, 17), (-2, 17), (-8, 0)])
        p.fill(h, BONE)
        p.outline(h, 2.2, again=0)
        for e in (-4.4, 4.4):
            p.fill(at(ellipse(e, -6, 2.6, 3)), INK)
        p.pen(at([(0, 0), (0, 11)]), 1.6)


def draw_splinter(p, q):
    s = q(ellipse(0, 3, 12, 11, wob=0.08, rng=p.rng))
    p.fill(s, WOOD)
    p.outline(s, 2.6, again=0)
    p.pen(q([(-6, -4), (0, 3), (-3, 11)]), 2.2)
    p.pen(q([(0, 3), (8, 1)]), 2.2)
    for a in range(0, 360, 45):
        x, y = math.cos(math.radians(a + 12)), math.sin(math.radians(a + 12))
        p.fill(q([(x * 16 - y * 3, 3 + y * 16 + x * 3), (x * 25, 3 + y * 25), (x * 16 + y * 3, 3 + y * 16 - x * 3)]), INK)


def draw_boiling(p, q):  # a black pot, the lid flies, it runs down the side
    for x in (-10, 10):
        p.pen(q([(x, 18), (x * 1.3, 27)]), 5, INK, taper=(0, 0), press=0)
    for x in (-19, 19):
        p.outline(q(ellipse(x, 5, 4, 4)), 2.6, again=0)
    p.fill(q(curve([(-15, -6), (-20, 6), (-14, 20), (0, 24), (14, 20), (20, 6), (15, -6)], True)), INK)
    s = q(curve([(-18, -5), (-14, -12), (-6, -10), (0, -15), (8, -11), (15, -12), (18, -5), (15, 0), (11, 1), (10, 13), (5, 13), (4, 1), (-3, 1), (-4, 6), (-8, 6), (-10, 1), (-16, 0)], True))
    p.fill(s, "dde38f")
    p.outline(s, 2.2, again=0)
    lid = [(x + 3, y - 20) for x, y in q(curve([(-14, 3), (-8, -3), (0, -5), (8, -3), (14, 3)]), -14)]
    p.fill(lid, RUST)
    p.outline(lid, 2.2, again=0)
    for x, y in ((-17, -17), (22, -12)):
        p.fill(q(ellipse(x, y, 3, 3)), "dde38f")
        p.outline(q(ellipse(x, y, 3, 3)), 1.8, again=0)


def draw_puncture(p, q):  # his waistcoat, blown up tight, whistling at the side
    for x in (-13, 1):  # its two points
        p.fill(q([(x - 7, 14), (x + 7, 14), (x, 28)]), INK)
    b = q(ellipse(-6, 6, 17, 16))
    p.fill(b, "9a94a0")
    with p.inside(b):
        for x in (-18, -12, 0, 6):
            p.pen(q(curve([(-6 + (x + 6) * 0.4, -14), (x, 6), (-6 + (x + 6) * 0.4, 24)])), 1.8, taper=(0, 0))
        v = q([(-15, -14), (3, -14), (-6, 4)])
        p.fill(v, BONE)
        p.outline(v, 2.2, again=0)
    p.outline(b, 2.6, again=0)
    for y in (9, 17):
        p.fill(q(ellipse(-6, y, 2.6, 2.6)), OCHRE)
    for side in (-1, 1):
        t = q([(-6, -12), (-6 + side * 9, -18), (-6 + side * 9, -6)])
        p.fill(t, RUST)
        p.outline(t, 2, again=0)
    p.fill(q(ellipse(8, 0, 4, 5, 25)), INK)
    for x, y, r in ((13, -7, 3.4), (18, -14, 5.6)):  # the air
        p.fill(q(ellipse(x, y, r, r)), "fff4d2")
        p.outline(q(ellipse(x, y, r, r)), 2.2, again=0)


def draw_lullaby(p, q):  # a toadstool asleep under its nightcap
    s = q(curve([(-10, 25), (-10, -2), (8, -2), (9, 25), (0, 27)], True))
    p.fill(s, BONE)
    p.outline(s, 2.4, again=0)
    for x in (-5, 4):
        p.fill(q([(x - 4, 8), (x + 3.4, 8), (x + 2, 11.6), (x - 2.4, 11.6)]), INK)
    p.fill(q(ellipse(0, 18, 2.2, 2.6)), INK)
    c = q(curve([(-19, 0), (-15, -14), (-3, -23), (9, -21), (18, -10), (21, 6), (16, 7), (12, -4), (8, 1)]))
    p.fill(c, "3f7b80")
    with p.inside(c):
        for line in ([(-24, -6), (-10, -10), (-2, -28)], [(-6, 4), (2, -10), (8, -28)], [(8, 0), (14, -6), (26, -8)]):
            p.pen(q(curve(line)), 4.6, BONE, taper=(0, 0), press=0)
    p.outline(c, 2.4, again=0)
    r = q(curve([(-20, -3), (-4, 0), (10, -3), (11, 3), (-4, 6), (-20, 3)], True))
    p.fill(r, BONE)
    p.outline(r, 2, again=0)
    p.fill(q(ellipse(18, 10, 5, 5)), BONE)
    p.outline(q(ellipse(18, 10, 5, 5)), 2, again=0)


def draw_snapdragons(p, q):  # a flower that is all mouth
    stem = q(curve([(2, 14), (3, 22), (-6, 26), (-16, 34)]))
    p.pen(stem, 6, INK, taper=(0, 0), press=0)
    p.pen(stem, 3.4, "4d5a2c", taper=(0, 0), press=0)
    red, dark = "c04a5e", "8e2f45"
    back = q(curve([(-20, -2), (-24, -14), (-15, -20), (-9, -26), (0, -20), (9, -26), (15, -20), (24, -14), (20, -2)], True))
    p.fill(back, dark)
    p.outline(back, 2.4, again=0)
    low = q(curve([(-15, 2), (-20, 11), (-12, 15), (-7, 22), (0, 17), (7, 22), (12, 15), (20, 11), (15, 2)], True))
    p.fill(low, red)
    p.outline(low, 2.4, again=0)
    p.fill(q(ellipse(0, 2, 15, 8)), INK)
    up = q(curve([(-18, 1), (-19, -9), (-9, -14), (0, -10), (9, -14), (19, -9), (18, 1), (9, -3), (0, -1), (-9, -3)], True))
    p.fill(up, red)
    p.outline(up, 2.4, again=0)
    for x, y in ((-10, -2), (-3, -1), (4, -1), (11, -2)):
        p.fill(q([(x - 3.4, y), (x + 3.4, y), (x, y + 9)]), BONE)
    for x in (-7, 7):
        p.fill(q(ellipse(x, -13, 5.4, 5.4)), BONE)
        p.outline(q(ellipse(x, -13, 5.4, 5.4)), 2, again=0)
        p.fill(q(ellipse(x * 0.8, -12, 2.2, 2.4)), INK)


def draw_volunteers(p, q):  # a turnip that reports for duty
    for x in (-9, 1):
        p.pen(q(curve([(x, 16), (x + (x + 4) * 0.2, 21), (x + (x + 4) * 0.5, 24)])), 4, INK, taper=(0, 0))
    arm = q(curve([(6, 6), (15, 0), (16, -13)]))
    p.pen(arm, 7.6, INK, taper=(0, 0), press=0)
    for a in (-135, -90, -45):
        p.pen(q([(16, -13), (16 + math.cos(math.radians(a)) * 9, -13 + math.sin(math.radians(a)) * 9)]), 5.4, INK, taper=(0, 0), press=0)
    p.pen(arm, 3.6, BONE, taper=(0, 0), press=0)
    for a in (-135, -90, -45):
        p.pen(q([(16, -13), (16 + math.cos(math.radians(a)) * 7.6, -13 + math.sin(math.radians(a)) * 7.6)]), 2.2, BONE, taper=(0, 0), press=0)
    p.pen(q(curve([(-16, 5), (-22, 10), (-16, 15)])), 4, INK, taper=(0, 0))
    for x, y in ((-13, -21), (-5, -25), (3, -20)):
        p.fill(q(curve([(-7, -8), (x - 3, y + 6), (x, y), (x + 3, y + 7), (-2, -8)], True)), "4d5a2c")
    b = q(curve([(-4, -10), (8, -7), (11, 3), (4, 14), (-4, 20), (-12, 14), (-19, 3), (-16, -7)], True))
    p.fill(b, BONE)
    with p.inside(b):
        p.fill(q([(-24, -20), (16, -20), (16, -3), (6, 0), (-4, -3), (-14, 0), (-24, -3)]), "7a3f6d")
    p.outline(b, 2.6, again=0)
    for x in (-9, 2):
        p.fill(q(ellipse(x, 4, 2.4, 3)), INK)
    p.pen(q(curve([(-9, 10), (-3, 13), (3, 9)])), 2.4, taper=(0, 0))


def draw_nightshade(p, q):  # it hangs, dark, and has berries
    p.pen(q(curve([(-26, -4), (-17, -20), (-4, -25), (3, -18), (2, -8)])), 4, "4d5a2c", taper=(0, 0))
    p.pen(q(curve([(-19, -17), (-17, -8), (-16, 0)])), 2.4, "4d5a2c", taper=(0, 0))
    p.fill(q(curve([(-2, -23), (6, -29), (18, -24), (8, -19)], True)), "4d5a2c")
    p.fill(q(ellipse(-16, -2, 5, 5)), INK)
    p.fill(q(ellipse(-17.6, -3.8, 1.6, 1.6)), BONE)
    star = []
    for i in range(10):
        a, r = math.radians(-90 + i * 36), (10, 21)[i % 2]
        star.append((3 + math.cos(a) * r, 5 + math.sin(a) * r))
    p.fill(q(star), "3d2f63")
    for i in range(1, 10, 2):
        a = math.radians(-90 + i * 36)
        p.pen(q([(3 + math.cos(a) * 6, 5 + math.sin(a) * 6), (3 + math.cos(a) * 15, 5 + math.sin(a) * 15)]), 2.6, "80577a", taper=(0, 0.5))
    p.outline(q(star), 2.6, again=0)
    c = q(ellipse(3, 5, 5, 5))
    p.fill(c, "e0ac3e")
    p.outline(c, 1.8, again=0)


def draw_unmade_bed(p, q):  # a bed, a flower bed
    p.pen(q([(-20, 12), (-20, 24)]), 6, INK, taper=(0, 0), press=0)
    p.pen(q([(21, 12), (21, 24)]), 6, INK, taper=(0, 0), press=0)
    for x, top in ((-20, -14), (21, 0)):
        h = q(curve([(x - 4, 16), (x - 4, top + 3), (x, top - 1), (x + 4, top + 3), (x + 4, 16)], True))
        p.fill(h, OCHRE)
        p.outline(h, 2, again=0)
    p.fill(q([(-18, 12), (18, 12), (18, 19), (-18, 19)]), OCHRE)
    p.outline(q([(-18, 12), (18, 12), (18, 19), (-18, 19)]), 2, again=0)
    pillow = q(curve([(-16, 4), (-14, -2), (-5, -1), (-3, 5), (-5, 12), (-15, 12)], True))
    p.fill(pillow, BONE)
    p.outline(pillow, 2, again=0)
    s = q(curve([(-8, 14), (-4, 3), (3, 5), (9, 1), (15, 4), (17, 12), (16, 18), (12, 15), (6, 21), (0, 15)], True))
    p.fill(s, "5a3526")
    p.outline(s, 2.2, again=0)
    for x, y, foot, r in ((-4, -14, 1, 5.4), (11, -9, 10, 4.8)):
        p.pen(q(curve([(foot, 5), (x + 1, -4), (x, y)])), 2.6, "4d5a2c", taper=(0, 0))
        for i in range(6):
            a = math.radians(i * 60 + 15)
            e = q(ellipse(x + math.cos(a) * r, y + math.sin(a) * r, r * 0.65, r * 0.65))
            p.outline(e, 2, again=0)
            p.fill(e, "f4ead0")
        p.fill(q(ellipse(x, y, 3.2, 3.2)), "d9902f")


def draw_good_arm(p, q):  # his sleeve, somebody else's hand
    fur = "6b4a3e"
    for x, y, tx, ty in ((-12, -4, -17, -25), (-4, -8, -5, -29), (5, -8, 8, -28), (12, -3, 20, -22)):  # claws
        d = math.hypot(tx - x, ty - y)
        nx, ny = -(ty - y) / d * 4, (tx - x) / d * 4
        mx, my = x + (tx - x) * 0.45, y + (ty - y) * 0.45
        t = q([(mx - nx, my - ny), (tx, ty), (mx + nx, my + ny)])
        p.fill(t, BONE)
        p.outline(t, 2, again=0)
        f = q(curve([(x - nx, y - ny + 5), (mx - nx * 1.2, my - ny * 1.2), (mx + (tx - x) * 0.12, my + (ty - y) * 0.12), (mx + nx * 1.2, my + ny * 1.2), (x + nx, y + ny + 5)], True))
        p.fill(f, fur)
        p.outline(f, 2, again=0)
    t = q([(-20, 6), (-27, -8), (-15, -1)])  # the thumb
    p.fill(t, BONE)
    p.outline(t, 2, again=0)
    h = q(curve([(-15, -3), (0, -6), (15, -2), (15, 8), (9, 17), (-9, 17), (-19, 8)], True))
    p.fill(h, fur)
    p.outline(h, 2.4, again=0)
    for x, y in ((-8, 3), (0, 1), (8, 4), (-3, 8), (5, 10)):
        p.pen(q([(x, y), (x + 1, y + 5)]), 1.8, taper=(0, 0.5))
    s = q([(-13, 20), (13, 20), (17, 36), (-17, 36)])
    p.fill(s, "7a3f6d")
    p.outline(s, 2.4, again=0)
    c = q([(-14, 13), (14, 13), (14, 20), (-14, 20)])
    p.fill(c, BONE)
    p.outline(c, 2.2, again=0)


def draw_undertow(p, q):  # a long arm that lets nobody stay where they are
    blue = "4a5c8f"
    ground = q(curve([(-34, 13), (-12, 15), (10, 12), (34, 14)]) + [(34, 36), (-34, 36)])
    p.fill(ground, WOOD)
    p.pen(q(curve([(-34, 13), (-12, 15), (10, 12), (34, 14)])), 2.6, taper=(0, 0))
    line = q(curve([(36, -14), (22, -19), (12, -8), (-4, -5)]))
    p.pen(line, 13, INK, taper=(0, 0), press=0)
    p.pen(line, 8.6, blue, taper=(0, 0), press=0)
    for x, tx, ty in ((-15, -24, 15), (-8, -13, 20), (-1, -2, 20), (5, 9, 17)):
        c = q(curve([(x - 3.6, 0), ((x + tx) / 2 - 4.4, 8), (tx, ty)]) + curve([(tx, ty), ((x + tx) / 2 + 2.6, 8), (x + 3.6, 0)]))
        p.fill(c, BONE)
        p.outline(c, 2, again=0)
    h = q(curve([(-20, 0), (-16, -9), (-5, -12), (6, -9), (10, 0), (2, 5), (-12, 5)], True))
    p.fill(h, blue)
    p.outline(h, 2.4, again=0)
    for x, y in ((14, 18), (5, 23)):  # the way it went
        p.pen(q([(x, y), (x + 20, y)]), 2.8, taper=(0, 0.4))


def draw_hedgehog(p, q):  # it forgets nothing
    for i in range(9):
        a = math.radians(-172 + i * 24)
        x, y = 4 + math.cos(a) * 11, 6 + math.sin(a) * 10
        long = 15 if i % 2 else 12
        tip = (x + math.cos(a) * long, y + math.sin(a) * long)
        t = q([(x - math.sin(a) * 4.4, y + math.cos(a) * 4.4), tip, (x + math.sin(a) * 4.4, y - math.cos(a) * 4.4)])
        p.fill(t, BONE)
        p.outline(t, 2, again=0)
    b = q(curve([(-10, 0), (-2, -8), (10, -7), (18, 3), (18, 16), (8, 20), (-8, 20)], True))
    p.fill(b, INK)
    f = q(curve([(-6, -2), (-14, 2), (-25, 13), (-20, 18), (-6, 20), (1, 10)], True))
    p.fill(f, "b98352")
    p.outline(f, 2.4, again=0)
    p.fill(q(ellipse(-24, 13, 3.4, 3)), INK)
    p.fill(q(ellipse(-9, 8, 3, 3)), INK)
    p.pen(q([(-15, 3), (-4, 7)]), 3, taper=(0, 0))
    for x in (-4, 12):
        p.pen(q([(x, 18), (x - 2, 25)]), 5, INK, taper=(0, 0))


def cross(p, q, x, y, r=3.6, w=3):
    for s in (-1, 1):
        p.pen(q([(x - r, y - r * s), (x + r, y + r * s)]), w, INK, taper=(0, 0), press=0)


def draw_appointment(p, q):  # the bell bites
    t = lambda pts: q([(x, y) for x, y in move(pts, 0, 0, 1, 8)])
    p.outline(t(ellipse(0, -23, 4.6, 4.6)), 3.4, again=0)
    p.fill(t(curve([(-19, 6), (19, 6), (17, 22), (0, 27), (-17, 22)], True)), INK)
    for x, long in ((-13.5, 11), (-4.5, 14), (4.5, 14), (13.5, 11)):
        p.fill(t([(x - 4.2, 7), (x + 4.2, 7), (x, 8 + long)]), "fff4d2")
    b = t(curve([(-22, 7), (-14, -1), (-12, -11), (0, -20), (12, -11), (14, -1), (22, 7), (0, 8)], True))
    p.fill(b, "dba63f")
    p.outline(b, 2.8, again=0)
    p.pen(t(curve([(-6, -11), (-8, -5), (-10, 0)])), 3, "f3dc9a")


def draw_empty_coat(p, q):  # nobody in it, and off it goes
    star = []
    for i in range(16):
        a, r = math.radians(i * 22.5 - 90), (29, 18)[i % 2]
        star.append((math.cos(a) * r, 1 + math.sin(a) * r))
    p.fill(q(star), "e8b23c")
    p.outline(q(star), 2.4, again=0)
    z = lambda pts: q([(x * 0.76, 1 + y * 0.76) for x, y in pts])
    c = z([(-6, -15), (6, -15), (14, -11), (23, 5), (16, 9), (11, 2), (12, 21), (2, 18), (0, 12), (-2, 18), (-12, 21), (-11, 2), (-16, 9), (-23, 5), (-14, -11)])
    p.fill(c, "7a3f6d")
    p.outline(c, 2.6, again=0)
    p.fill(z([(-7, -15), (7, -15), (0, 2)]), INK)
    p.pen(z([(0, 0), (0, 13)]), 2.2, taper=(0, 0))


def draw_carried(p, q):  # his hat, and what goes round it
    ring = ellipse(0, 3, 24, 14, -14)
    p.pen(q(ring[24:]), 3, INK, taper=(0, 0), press=0)
    z = lambda pts: q([(x * 0.74, y * 0.74) for x, y in pts])
    h = z([(-13, -20), (13, -21), (10, 11), (-10, 11)])
    p.fill(h, "57505c")
    p.outline(h, 2.6, again=0)
    p.fill(z([(-10.6, 0), (10.6, 0), (10, 9), (-10, 9)]), "b04468")
    b = z(curve([(-19, 7), (0, 11), (19, 7), (15, 14), (0, 17), (-15, 14)], True))
    p.fill(b, "57505c")
    p.outline(b, 2.6, again=0)
    p.pen(q(ring[:25]), 3, INK, taper=(0, 0), press=0)
    for i, r in ((26, 4.4), (43, 5)):  # shots
        p.fill(q(ellipse(*ring[i], r, r)), "e8b23c")
        p.outline(q(ellipse(*ring[i], r, r)), 2.2, again=0)
    x, y = ring[14]  # and one of the vermin, dizzy
    p.fill(q(ellipse(x, y, 8, 7)), BONE)
    p.outline(q(ellipse(x, y, 8, 7)), 2.4, again=0)
    for e in (-3, 3):
        p.fill(q(ellipse(x + e, y - 1, 1.8, 2.4)), INK)


def draw_help_wanted(p, q):  # out of the pot and to work
    for x, y in ((-11, -23), (-1, -29), (9, -23)):
        p.fill(q(curve([(-3, -10), (x - 4, y + 7), (x, y), (x + 4, y + 7), (3, -10)], True)), "4d5a2c")
    b = q(curve([(0, -14), (13, -10), (15, 1), (8, 14), (-8, 14), (-15, 1), (-13, -10)], True))
    p.fill(b, BONE)
    with p.inside(b):
        p.fill(q([(-20, -20), (20, -20), (20, -6), (10, -3), (0, -6), (-10, -3), (-20, -6)]), "7a3f6d")
    p.outline(b, 2.6, again=0)
    for x in (-6, 6):
        p.fill(q(ellipse(x, 1, 2.8, 3.2)), INK)
    pot = q([(-20, 6), (-12, 11), (-6, 5), (1, 12), (8, 6), (14, 11), (20, 5), (14, 26), (-14, 26)])
    p.fill(pot, "b5603a")
    p.outline(pot, 2.8, again=0)
    for x in (-15, 15):  # two hands on the rim
        p.fill(q(ellipse(x, 7, 4.6, 4)), BONE)
        p.outline(q(ellipse(x, 7, 4.6, 4)), 2, again=0)
    for s in ([(-24, -8), (-17, -12), (-19, -3)], [(19, -14), (25, -8), (18, -5)]):
        p.fill(q(s), "b5603a")
        p.outline(q(s), 1.8, again=0)


def draw_funeral(p, q):  # a coffin on a dandelion seed
    p.pen(q([(0, -10), (0, 4)]), 3.4, INK, taper=(0, 0), press=0)
    for i in range(9):
        a = math.radians(-180 + i * 22.5)
        x, y = math.cos(a) * 22, -9 + math.sin(a) * 18
        p.pen(q([(0, -8), (x, y)]), 5, INK, taper=(0, 0), press=0)
    for i in range(9):
        a = math.radians(-180 + i * 22.5)
        x, y = math.cos(a) * 21, -9 + math.sin(a) * 17
        p.pen(q([(0, -8), (x, y)]), 2.4, "fff4d2", taper=(0, 0), press=0)
        p.fill(q(ellipse(x, y, 3, 3)), "fff4d2")
    c = q([(-5, 0), (5, 0), (10, 8), (6, 27), (-6, 27), (-10, 8)], -8)
    p.fill(c, "a8683f")
    p.outline(c, 2.8, again=0)
    p.pen(q([(0, 5), (0, 20)], -8), 3, INK, taper=(0, 0), press=0)
    p.pen(q([(-4.4, 10), (4.4, 10)], -8), 3, INK, taper=(0, 0), press=0)


def draw_convincing(p, q):  # a gravestone on two feet
    for x in (-8, 8):
        p.pen(q([(x, 12), (x, 22)]), 5, INK, taper=(0, 0), press=0)
        b = q(curve([(x - 5, 19), (x + 3, 19), (x + 8, 23), (x + 8, 27), (x - 5, 27)], True))
        p.fill(b, "6b4a3e")
        p.outline(b, 2, again=0)
    s = q(curve([(-16, 16), (-17, -8), (-11, -21), (0, -25), (11, -21), (17, -8), (16, 16)]))
    p.fill(s, "c4bba8")
    p.outline(s, 3, again=0)
    for x in (-7, 7):
        cross(p, q, x, -7)
    p.pen(q([(-6, 6), (6, 6)]), 3, taper=(0, 0))


def draw_haunting(p, q):  # boo, in a bedsheet
    s = q(curve([(-12, 24), (-13, 6), (-24, 2), (-25, -8), (-13, -8), (-11, -20), (0, -26), (11, -20), (13, -8), (25, -8), (24, 2), (13, 6), (12, 24), (6, 18), (0, 25), (-6, 18)], True))
    p.fill(s, "f4ead0")
    p.outline(s, 2.8, again=0)
    for x in (-5, 5):
        p.fill(q(ellipse(x, -12, 3, 4)), INK)
    p.fill(q(ellipse(0, 1, 5, 7)), INK)


def draw_wrong_side(p, q):  # two that got up badly
    for side, color in ((-1, "a03a5c"), (1, "dba63f")):
        at = lambda pts: q([(side * 14 + side * a, 1 + b) for a, b in move(pts, 0, 0, 1, -16)])
        b = at(curve([(-8, 18), (-8, -2), (8, -2), (8, 18), (0, 20)], True))
        p.fill(b, BONE)
        p.outline(b, 2.4, again=0)
        c = at(curve([(-14, 0), (-10, -13), (0, -18), (10, -13), (14, 0), (0, 3)], True))
        p.fill(c, color)
        p.outline(c, 2.6, again=0)
        for x in (-4.4, 2.6):
            p.fill(at(ellipse(x, 9, 2, 2.6)), INK)
        p.pen(at([(-7.6, 7), (-1, 9)]), 2.6, taper=(0, 0))
        p.pen(at([(5.6, 4), (0, 8)]), 2.6, taper=(0, 0))
    star = []
    for i in range(12):
        a, r = math.radians(i * 30 - 90), (12, 5)[i % 2]
        star.append((math.cos(a) * r, -16 + math.sin(a) * r))
    p.fill(q(star), "fff4d2")
    p.outline(q(star), 2, again=0)


def draw_small_jar(p, q):  # half full, and already too much
    j = q(curve([(-12, -8), (-18, 0), (-18, 20), (-12, 25), (12, 25), (18, 20), (18, 0), (12, -8)], True))
    p.fill(j, "f4ead0")
    with p.inside(j):
        p.fill(q(curve([(-24, 9), (-10, 6), (4, 10), (24, 6)]) + [(24, 40), (-24, 40)]), "8a9a3c")
        p.pen(q(curve([(-24, 9), (-10, 6), (4, 10), (24, 6)])), 2.6, taper=(0, 0))
    p.outline(j, 3, again=0)
    lid = [(x + 2, y - 16) for x, y in q([(-14, -4), (14, -4), (14, 4), (-14, 4)], -14)]
    p.fill(lid, RUST)
    p.outline(lid, 2.6, again=0)
    for a, b in (((-20, -12), (-26, -18)), ((20, -8), (27, -12))):
        p.pen(q([a, b]), 3, taper=(0, 0))


def draw_nailed(p, q):  # a beetle for the collection
    w = q([(-40, -17), (40, -20), (40, 20), (-40, 22)])
    p.fill(w, "b98352")
    p.outline(w, 2.8, again=0)
    p.pen(q([(-36, 9), (36, 6)]), 1.8, taper=(0, 0))
    for side in (-1, 1):
        for y0, x, y in ((-4, 19, -13), (3, 23, 3), (9, 19, 18)):
            p.pen(q([(side * 6, y0), (side * 14, y0 + (y - y0) * 0.35), (side * x, y)]), 4, INK, taper=(0, 0), press=0)
        p.pen(q(curve([(side * 3, -13), (side * 7, -19), (side * 12, -21)])), 3, INK, taper=(0, 0), press=0)
    p.fill(q(ellipse(0, -11, 7.5, 6)), INK)
    b = q(ellipse(0, 5, 12, 15))
    p.fill(b, "a03a5c")
    p.outline(b, 2.8, again=0)
    p.pen(q([(0, -8), (0, 20)]), 2.4, taper=(0, 0))
    n = q([(8, -16), (14, -12), (1, 7)])
    p.fill(n, "d3cfd8")
    p.outline(n, 2.4, again=0)
    p.pen(q([(3, -21), (20, -10)]), 9, INK, taper=(0, 0), press=0)
    p.pen(q([(5, -19.7), (18, -11.3)]), 4.4, "d3cfd8", taper=(0, 0), press=0)


ROT, BLO, BUR, BOTH = "a3ad5c", "b987b4", SAND, "7fa3a2"
ICONS = [("spore_burst", 0, ROT), ("festering", 1, ROT), ("comfy_rot", 2, ROT), ("mold", 4, ROT), ("thorns", 6, BLO), ("pumpkin", 5, BLO), ("roots", 3, BLO), ("sap", 8, BLO),
         ("paws", 7, BUR), ("tunnel", 9, BUR), ("claw", 10, BUR), ("worm", 11, BUR), ("fermented", 12, BOTH), ("rooted", 13, BOTH), ("fungal_cap", 14, BOTH), ("moles", 15, BOTH), ("splinter", 16, BOTH),
         ("boiling", 17, ROT), ("puncture", 18, ROT), ("lullaby", 19, ROT), ("snapdragons", 20, BLO), ("volunteers", 21, BLO), ("nightshade", 22, BLO), ("unmade_bed", 23, BLO),
         ("good_arm", 24, BUR), ("undertow", 25, BUR), ("hedgehog", 26, BUR),
         ("appointment", 27, BOTH), ("empty_coat", 28, BOTH), ("carried", 29, BOTH), ("help_wanted", 30, BOTH), ("funeral", 31, BOTH),
         ("convincing", 32, BOTH), ("haunting", 33, BOTH), ("wrong_side", 34, BOTH), ("small_jar", 35, BOTH), ("nailed", 36, BOTH)]


# ------------------------------------------------ pause and ending

def earth():
    """Soil with a torn right edge, for the buttons of a page to lie in: 480 x 720."""
    p = Page(480, 720, seed=101)
    line = curve([(392, -20), (430, 90), (398, 230), (440, 380), (404, 520), (436, 640), (410, 740)])
    soil = rag(p, line + [(-20, 740), (-20, -20)], 3)
    p.fill(soil, SOIL)
    soil_scratches(p, soil, ((-40, 40, 12, 15), (20, 190, -10, 17), (-40, 340, 15, 15), (10, 480, -9, 17), (-40, 600, 11, 17), (120, 90, -14, 19), (160, 420, 12, 19)))
    p.pen(line, 5, again=3)
    hairs(p, line, 40, 16, INK)
    for x, y, t in ((350, 640, 24), (70, 680, -18)):
        bone(p, x, y, t)
    return p


WARES = {"coat": coat, "blade": blade, "gut": gut, "satchel": satchel, "urea": urea, "boots": boots, "map": chart, "keepsake": box, "crust": crust, "flask": flask, "fall": fall, "fussy": fussy, "brew": brew, "tank": tank}
PICTURES = {f.__name__.strip("_"): f for f in (title_back, sleeper, sleeper_eyes, sleeper_leaves, open_grave, logo,
    coffin_plain, coffin_lit, coffin_dull, hand, label_plain, label_dear, label_lit, slip, tag, heft_tag, weigh_dial, weigh_you, weigh_him, sheet, key_, lock, seed_, scratch, dot, arrow,
    keycap, pad_button, mouse_left, mouse_right, mouse_move, mouse_wheel, tick_box, tick, bench_back, hole, seed_jar, boards,
    stain_left, stain_right, stain_top, stain_low, stain_row, pill, blot, health_back, health_fill, heart, pack_back, pack_rotten, pack_bloom, pack_burrow, pack_front, pack_lid, tanks_back, tea, tea_top, tea_mark, tea_drop, tea_dry, tanks_front, tanks_horn, stain_tanks,
    bud_back, bud_fill, stain_belt, health_shield, root_back, root_fill, root_leaf, root_bud, root_bud_open, low_edges, tanks_front_small, tanks_horn_small, tea_small, tea_mark_small, wax, wax_none, eye, map_sheet, map_edge, mark_start, mark_place, mark_done, mark_boss, mark_secret, mark_you, boss_back, boss_fill, earth)}
for k in range(4):
    PICTURES["shield_bit_%d" % k] = lambda k=k: shield_bit(k)
for step, rows in enumerate((0, 2, 6, 12)):
    PICTURES["jar_%d" % step] = lambda rows=rows: big_jar(rows)
for name, draw in WARES.items():
    PICTURES[name] = lambda draw=draw: ware(draw, True)
    PICTURES[name + "_dear"] = lambda draw=draw: ware(draw, False)
for name, shape, color in ICONS:
    PICTURES[name] = lambda name=name, shape=shape, color=color: icon(shape, color, globals()["draw_" + name])

if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures")
    os.makedirs(folder, exist_ok=True)
    for name in sys.argv[1:] or PICTURES:
        PICTURES[name]().save(os.path.join(folder, name + ".png"))
        print(name, flush=True)
