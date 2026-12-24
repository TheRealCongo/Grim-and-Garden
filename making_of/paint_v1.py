"""Paints every picture of the menus and the HUD: a scratchy nib, solid black ink, loose patches of colour.
python paint.py [picture ...]      without names it paints them all into ui/pictures"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pen import K, Page, curve, ellipse, move, resample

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


def corpse(p, x, y, on):
    body(p, [(x - 34, y), (x - 50, y - 108), (x - 24, y - 158), (x + 22, y - 160), (x + 48, y - 110), (x + 32, y)], "8a5b3c", 84, on=on)
    p.fill([(x - 25, y - 6), (x - 39, y - 106), (x - 18, y - 147), (x + 17, y - 149), (x + 38, y - 108), (x + 23, y - 6)], INK)
    face = curve([(x - 20, y - 122), (x, y - 134), (x + 19, y - 122), (x + 14, y - 88), (x + 1, y - 74), (x - 13, y - 88)], True)
    p.fill(face, BONE)
    p.outline(face, 1.6)
    for s in (-1, 1):  # two coins on the eyes
        p.fill(ellipse(x + s * 9, y - 108, 7, 7), OCHRE)
        p.outline(ellipse(x + s * 9, y - 108, 7, 7), 1.6)
        p.pen(curve([(x + s * 26, y - 58), (x + s * 8, y - 50), (x - s * 10, y - 58)]), 8, BONE, taper=(0, 0), press=0.1)
    p.pen([(x - 1, y - 104), (x + 3, y - 93)], 1.8)
    p.pen(curve([(x - 7, y - 85), (x, y - 88), (x + 8, y - 84)]), 1.8)
    p.pen(curve([(x + 2, y - 20), (x - 2, y - 46), (x + 4, y - 70)]), 3, MOSS)
    fl = move([(-9, 2), (-7, -14), (-2, -5), (1, -16), (4, -5), (10, -13), (8, 3)], x + 4, y - 66)
    p.fill(fl, RUST)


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
    if lit:
        with p.inside(s):
            p.fill([(0, 0), (16, 0), (16, 18), (0, 18)] if lit == 1 else [(16, 0), (32, 0), (32, 18), (16, 18)], RUST)
    p.outline(s, 2.2)
    p.pen([(4, 18), (28, 18)], 1.8)
    p.pen([(16, 4), (16, 18)], 1.8)
    return p


def mouse_left(): return mouse(1)
def mouse_right(): return mouse(2)
def mouse_move(): return mouse(0)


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


def shaft(strata):
    """The way down into one strata: 270 x 250."""
    p = Page(270, 250, seed=35 + strata)
    r = p.rng
    outer = curve([(28, 246), (22, 130), (48, 52), (134, 8), (222, 50), (248, 128), (242, 246)])
    inner = curve([(50, 246), (46, 136), (68, 74), (134, 34), (202, 72), (224, 134), (220, 246)])
    p.fill(rag(p, outer, 1.5), INK)
    hairs(p, outer, 36, 12)
    p.fill(inner, [OCHRE, "6f5a78", "7f8a72"][strata])
    with p.inside(inner):
        moon = ellipse(164, 92, 24, 23, wob=0.03, rng=r)
        if strata == 0:
            p.fill(moon, BONE)
            p.outline(moon, 1.8, again=2)
            hill = curve([(30, 176), (90, 146), (150, 172), (240, 140)]) + [(240, 250), (30, 250)]
            p.fill(hill, MOSS)
            p.hatch(hill, 72, 6, 1.1, keep=0.6)
            p.pen(hill[:-2], 2.4, again=1.5)
            t = move(curve([(-26, 0), (-22, -24), (0, -30), (24, -22), (27, 2), (14, 24), (0, 40), (-14, 22)], True), 104, 186)
            p.fill(t, LILAC)
            with p.inside(t):
                p.hatch(move(t, 14, 0), 60, 4.5, 1.2)
                p.fill(move(curve([(-30, 14), (0, 22), (30, 12), (30, 50), (-30, 50)]), 104, 186), BONE, 0.8)
            p.outline(t, 2.6)
            for a, long in ((-124, 34), (-92, 44), (-62, 34)):
                lf = move(curve([(0, 0), (long * 0.5, -8), (long, 0), (long * 0.5, 8)], True), 104, 156, 1, a)
                p.fill(lf, "8f9a55")
                p.outline(lf, 2)
            grave(p, 180, 204, 34, 7, 0, TEAL)
        elif strata == 1:
            back = curve([(30, 250), (60, 120), (134, 60), (210, 124), (240, 250)])
            p.fill(back, "4b3a55")
            for x, y in ((74, 150), (176, 146), (74, 196), (176, 194)):  # niches with their tenants
                n = [(x - 18, y + 18), (x - 16, y - 12), (x, y - 20), (x + 17, y - 12), (x + 18, y + 18)]
                p.fill(n, INK)
                p.outline(n, 1.8, SCRATCH)
                sk = curve([(x - 9, y + 2), (x - 6, y - 9), (x + 6, y - 9), (x + 9, y + 2), (x + 4, y + 12), (x - 4, y + 12)], True)
                p.fill(sk, BONE)
                p.fill(ellipse(x - 3.6, y, 2.4, 3), INK)
                p.fill(ellipse(x + 3.6, y, 2.4, 3), INK)
            for pts in ([(36, 250), (60, 200), (100, 170), (130, 196), (120, 224), (100, 206)], [(236, 250), (206, 190), (170, 160), (134, 120), (152, 92), (172, 106)], [(90, 250), (124, 220), (170, 226), (214, 250)]):
                line = curve(pts)
                p.pen(line, 8, INK, taper=(0, 0.6))
                for x, y in resample(line, 13)[1:-1]:
                    p.pen([(x, y), (x + r.uniform(-10, 10), y - r.uniform(6, 11))], 3, INK, taper=(0, 0.9))
            for x, y in ((152, 98), (112, 208)):
                p.fill(ellipse(x, y, 9, 8, wob=0.12, rng=r), RUST)
                p.outline(ellipse(x, y, 9, 8), 1.8)
        else:
            for x, y, w in ((78, 150, 60), (190, 156, 66)):  # tents
                tent = [(x - w / 2, y + 40), (x - 2, y - 26), (x + w / 2, y + 38)]
                p.fill(tent, SAND)
                with p.inside(tent):
                    p.hatch([(x, y - 30), (x + w, y - 30), (x + w, y + 50), (x + 4, y + 50)], 64, 5, 1.2)
                p.outline(tent, 2.4, again=1.6)
                p.fill([(x - 8, y + 40), (x - 1, y - 2), (x + 9, y + 40)], INK)
            ground = curve([(30, 200), (130, 186), (240, 198)]) + [(240, 250), (30, 250)]
            p.fill(ground, "6b5236")
            p.hatch(ground, 10, 6, 1.2, keep=0.6)
            p.pen(ground[:-2], 2.6)
            p.pen([(134, 206), (132, 78)], 4)
            flag = curve([(134, 80), (156, 72), (172, 84), (190, 78)]) + [(188, 106), (172, 112), (152, 102), (133, 108)]
            p.fill(flag, RUST)
            p.outline(flag, 2)
            for x, y, s in ((106, 224, 1.0), (164, 230, 0.8)):  # toadstools on parade, helmets on
                p.fill(move([(-7, 0), (-5, -22), (6, -22), (8, 0)], x, y, s), BONE)
                p.outline(move([(-7, 0), (-5, -22), (6, -22), (8, 0)], x, y, s), 2)
                capp = move(curve([(-22, -20), (-14, -38), (2, -44), (17, -37), (23, -19)]), x, y, s)
                p.fill(capp, MOSS)
                p.outline(capp, 2.6)
    p.pen(inner, 2.4, SCRATCH, again=1.5)
    return p


def shaft_duke(): return shaft(0)
def shaft_widow(): return shaft(1)
def shaft_morell(): return shaft(2)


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


ROT, BLO, BUR, BOTH = "a3ad5c", "b987b4", SAND, "7fa3a2"
ICONS = [("spore_burst", 0, ROT), ("festering", 1, ROT), ("comfy_rot", 2, ROT), ("mold", 4, ROT), ("thorns", 6, BLO), ("pumpkin", 5, BLO), ("roots", 3, BLO), ("sap", 8, BLO),
         ("paws", 7, BUR), ("tunnel", 9, BUR), ("claw", 10, BUR), ("worm", 11, BUR), ("fermented", 12, BOTH), ("rooted", 13, BOTH), ("fungal_cap", 14, BOTH), ("moles", 15, BOTH), ("splinter", 16, BOTH)]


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


def ending_back():
    """A cut through the ground: a coffin with its side away. Who lies in it depends on how it went."""
    p = Page(1280, 720, PAPER, 102)
    r = p.rng
    p.fill(rag(p, curve([(-20, -20), (330, -20), (300, 90), (380, 170), (340, 320), (-20, 320)]), 4), PLUM, 0.72)
    p.fill(rag(p, curve([(330, -20), (300, 90), (380, 170), (340, 340), (1300, 340), (1300, -20)]), 4), OCHRE, 0.62)
    moon = ellipse(120, 96, 50, 48, wob=0.02, rng=r)
    p.fill(moon, BONE)
    p.outline(moon, 2, again=2.5)
    p.hatch(ellipse(140, 104, 38, 40), 64, 5, 1, keep=0.6)
    far = curve([(-20, 250), (120, 210), (300, 246), (520, 200), (760, 240), (1300, 210)]) + [(1300, 380), (-20, 380)]
    p.fill(far, MOSS, 0.8)
    with p.inside(far):
        p.hatch(far, 74, 7, 1.1, keep=0.6)
    p.pen(far[:-2], 2.4, again=2)
    tree(p, 540, 300, 80, -84, 16)
    top = curve([(-20, 306), (120, 292), (320, 304), (520, 290), (760, 306), (1300, 286)])
    soil = top + [(1300, 740), (-20, 740)]
    p.fill(soil, SOIL)
    soil_scratches(p, soil, ((-20, 320, 12, 15), (260, 340, -8, 17), (-20, 560, 16, 15), (300, 580, -14, 17), (640, 330, 9, 19), (700, 560, -12, 17), (960, 400, 14, 19)))
    p.pen(top, 5, again=3)
    for i in range(130):
        x, y = top[r.randrange(4, len(top) - 4)]
        p.pen([(x, y + 2), (x + r.uniform(-7, 7), y - r.uniform(5, 15))], 1.7, taper=(0, 0.8))
    grave(p, 330, 302, 96, -4, 0, TEAL)
    box_ = [(70, 452), (128, 398), (512, 410), (512, 566), (128, 580), (70, 524)]
    p.fill(move(box_, 7, 9), INK)
    p.fill(box_, WOOD)
    with p.inside(box_):
        p.hatch(box_, 2, 5, 1.2, keep=0.7)
    p.outline(box_, 4, again=3)
    inside = [(90, 460), (138, 416), (496, 426), (496, 550), (138, 562), (90, 518)]
    p.fill(inside, "120c14")
    p.pen(inside + [inside[0]], 2.2, SCRATCH, again=1.6)
    for x, y, t in ((560, 640, 24), (40, 640, -30), (250, 668, 10)):
        bone(p, x, y, t)
    return p


WARES = {"coat": coat, "blade": blade, "gut": gut, "satchel": satchel, "corpse": corpse, "boots": boots, "map": chart, "keepsake": box}
PICTURES = {f.__name__.strip("_"): f for f in (title_back, sleeper, sleeper_eyes, sleeper_leaves, open_grave, logo,
    coffin_plain, coffin_lit, coffin_dull, hand, label_plain, label_dear, label_lit, slip, tag, sheet, key_, lock, seed_, scratch, dot, arrow,
    keycap, pad_button, mouse_left, mouse_right, mouse_move, tick_box, tick, bench_back, hole, seed_jar, shaft_duke, shaft_widow, shaft_morell, boards,
    stain_left, stain_right, stain_top, stain_low, stain_row, pill, blot, health_back, health_fill, heart, pack_back, pack_rotten, pack_bloom, pack_burrow, pack_front, pack_lid,
    bud_back, bud_fill, wax, wax_none, eye, map_sheet, map_edge, mark_start, mark_place, mark_done, mark_boss, mark_secret, mark_you, boss_back, boss_fill, earth, ending_back)}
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
