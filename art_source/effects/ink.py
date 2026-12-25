"""Paints the ink the attacks are drawn with: python ink.py <folder for the pictures>.
White is what takes the colour of the mulch or the metal, black is the outline."""
import sys
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter

OUT = sys.argv[1]
K = 4  # painted so much larger, then made small: to half of the sizes given below, so that nothing shimmers on a small screen
INK = np.array([22, 12, 20], float)


def noise(h, w, size, seed, along=1.0, wrap=False):
    r = np.random.default_rng(seed).standard_normal((h, w))
    n = gaussian_filter(r, (size, size * along), mode="wrap" if wrap else "reflect")
    return (n - n.mean()) / n.std()


def finish(tone, alpha, w, h):
    """tone 0..1 between ink and white, alpha 0..1; both K times too large."""
    w, h = w // 2, h // 2
    a = np.clip(alpha, 0, 1)
    rgb = INK + (255 - INK) * np.clip(tone, 0, 1)[..., None]
    pre = cv2.resize(rgb * a[..., None], (w, h), interpolation=cv2.INTER_AREA)
    small = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    rgb = np.where(small[..., None] > 0.004, pre / np.maximum(small, 0.004)[..., None], INK)
    return np.dstack([np.clip(rgb, 0, 255), small * 255]).astype(np.uint8)


def body(points, w, h, line, seed, light=(-0.5, -0.85), hatch=True):
    """A closed shape: outline that swells and thins, light above, shade and pen strokes below."""
    W, H = w * K, h * K
    mask = np.zeros((H, W), np.uint8)
    for part in points if isinstance(points, list) else [points]:
        cv2.fillPoly(mask, [np.round(np.array(part) * K * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    solid = mask > 127
    out = cv2.distanceTransform((~solid).astype(np.uint8), cv2.DIST_L2, 5)
    into = cv2.distanceTransform(solid.astype(np.uint8), cv2.DIST_L2, 5)
    yy, xx = np.mgrid[0:H, 0:W]
    soft = gaussian_filter(into, 3 * K)
    gy, gx = np.gradient(soft)
    long = np.hypot(gx, gy) + 1e-6
    lit = -(gx * light[0] * -1 + gy * light[1] * -1) / long  # 1 where the side looks into the light
    lit = -lit
    deep = into / max(into.max(), 1.0)
    swell = line * K * (1.0 + 0.35 * noise(H, W, 9 * K, seed) * 0.5 - 0.35 * lit)
    tone = np.full((H, W), 0.90)
    shade = (lit < -0.25) & (deep < 0.62)
    tone[shade] = 0.66
    if hatch:
        lines = np.sin((xx * 0.75 + yy) / K * 1.5) > 0.45
        tone[shade & lines & (deep < 0.42)] = 0.36
    shine = (lit > 0.45) & (deep > 0.22) & (deep < 0.45)
    tone[shine] = 1.0
    ink = into < swell * 0.35
    tone[ink] = 0.0
    alpha = np.clip((swell - out) / 2.0 + 0.5, 0, 1)
    alpha[solid] = 1.0
    tone[~solid] = 0.0
    return finish(tone, alpha, w, h)


def smooth(pts, times=3):
    for _ in range(times):
        q = np.roll(pts, -1, axis=0)
        pts = np.stack([pts * 0.75 + q * 0.25, pts * 0.25 + q * 0.75], 1).reshape(-1, 2)
    return pts


def drop(w, h, seed, tail):
    r = np.random.default_rng(seed)
    cx, cy, rad = w * 0.70, h * 0.5, h * 0.29
    pts = []
    for a in np.linspace(-2.2, 2.2, 14):
        pts.append([cx + rad * 1.12 * np.cos(a) * (1 + r.normal() * 0.04), cy + rad * np.sin(a) * (1 + r.normal() * 0.05)])
    pts += [[w * 0.40, cy + rad * 0.42], [w * (0.70 - tail * 0.6), cy + rad * r.uniform(-0.1, 0.25)], [w * 0.42, cy - rad * 0.36]]
    return smooth(np.array(pts))


def balls(w, h, spots, melt):
    """Round lumps that melt into each other, as thick liquid does. How far each point lies inside."""
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W] / float(K)
    near = np.zeros((H, W))
    for x, y, rad in spots:
        near += np.exp(np.clip((rad - np.hypot(xx - x, yy - y)) / melt, -60, 60))
    return melt * np.log(near + 1e-30)


def wet(w, h, spots, line, rim, seed, melt=3.0):
    """Mulch lying or flying as one mass: thick in the middle, its edge a darker shade of its own colour."""
    solid = balls(w, h, spots, melt) > 0.0
    into = cv2.distanceTransform(solid.astype(np.uint8), cv2.DIST_L2, 5)
    H, W = solid.shape
    deep = gaussian_filter(into, 2.5 * K)
    gy, gx = np.gradient(deep)
    long = np.hypot(gx, gy) + 1e-6
    lit = (gx * 0.45 + gy * 0.9) / long  # 1 on the slopes that look up
    thick = deep / max(deep.max(), 1.0)
    tone = np.where(thick > 0.42, 0.92, 0.80)
    tone = np.where((lit < -0.35) & (thick < 0.42), 0.68, tone)
    tone = np.where((lit > 0.55) & (thick > 0.24) & (thick < 0.52), 1.0, tone)
    swell = line * K * (1.0 + 0.12 * noise(H, W, 9 * K, seed) - 0.25 * lit)
    tone = np.where(into < swell, rim, tone)
    return finish(gaussian_filter(tone, 0.4 * K), cv2.GaussianBlur(solid.astype(np.float64), (0, 0), 0.35 * K), w, h)


def puddle(size, seed):
    """One round lumpy mass, two or three fat fingers of different length, one or two loose drops."""
    r = np.random.default_rng(seed)
    c, lean = size / 2, r.uniform(0, 7)
    spots = [(c + np.cos(lean) * size * d, c + np.sin(lean) * size * d, size * 0.15) for d in (-0.05, 0.05)]
    for i in range(7):  # the lumps along its edge
        a = 2 * np.pi * i / 7 + r.uniform(-0.25, 0.25)
        far = 0.155 + 0.05 * abs(np.cos(a - lean))
        spots.append((c + np.cos(a) * size * far, c + np.sin(a) * size * far, size * r.uniform(0.045, 0.085)))
    a = lean + r.uniform(-0.5, 0.5)
    for i in range(2 + seed % 2):
        far = size * [0.335, 0.29, 0.27][i]
        for d, rad in ((0.70, 0.040), (0.86, 0.036), (1.0, 0.046)):
            spots.append((c + np.cos(a) * far * d, c + np.sin(a) * far * d, size * rad * r.uniform(0.9, 1.15)))
        if i < 1 + seed % 2:
            spots.append((c + np.cos(a + 0.1) * size * 0.435, c + np.sin(a + 0.1) * size * 0.435, size * r.uniform(0.022, 0.034)))
        a += r.uniform(1.7, 2.6)
    return wet(size, size, spots, 2.4, 0.42, seed, size * 0.016)


def spurt(w, h, seed):
    """What leaves the nozzle all at once: narrow at the left end, breaking up into gobs at the right."""
    r = np.random.default_rng(seed)
    spots = [(w * (0.03 + 0.42 * s), h * (0.5 + 0.05 * np.sin(s * 6 + seed)), h * (0.05 + 0.17 * s)) for s in np.linspace(0, 1, 9)]
    for side, long in zip((-0.24, 0.02, 0.25), ((0.70, 0.82, 0.62), (0.62, 0.74, 0.80))[seed % 2]):
        for s in np.linspace(0, 1, 5):
            spots.append((w * (0.42 + (long - 0.42) * s), h * (0.5 + side * (0.4 + 0.75 * s)), h * (0.13 - 0.045 * s + (0.03 if s == 1 else 0))))
        spots.append((w * min(long + r.uniform(0.09, 0.13), 0.95), h * (0.5 + side * 1.35), h * r.uniform(0.045, 0.075)))
    return wet(w, h, spots, 3.6, 0.0, seed, 3.0)


def star(size, seed, n=9):
    r = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        a = 2 * np.pi * i / n + r.uniform(-0.13, 0.13)
        pts.append([np.cos(a) * size * r.uniform(0.27, 0.46), np.sin(a) * size * r.uniform(0.27, 0.46)])
        a += np.pi / n
        pts.append([np.cos(a) * size * 0.15, np.sin(a) * size * 0.15])
    return np.array(pts) + size / 2


def clod(size, seed):
    r = np.random.default_rng(seed)
    n = 7
    return np.array([[size / 2 + np.cos(2 * np.pi * (i + r.uniform(-0.2, 0.2)) / n) * size * r.uniform(0.24, 0.38),
                      size / 2 + np.sin(2 * np.pi * (i + r.uniform(-0.2, 0.2)) / n) * size * r.uniform(0.22, 0.34)] for i in range(n)])


def crown(w, h, seed, up):
    """A splash from the side, 0..1 grown: three round tongues of different height, and a drop or two torn off."""
    r = np.random.default_rng(seed)
    foot, spots = h * 0.84, []
    wide = w * (0.15 + 0.07 * up)
    for i in range(5):
        spots.append((w / 2 + (i / 2.0 - 1) * wide, foot + h * 0.02 * (i % 2), h * 0.085))
    for side, tall in ((-0.95, 0.95), (0.42, 0.62), (1.05, 0.34)):
        high = h * (0.16 + 0.34 * up) * tall
        for s in np.linspace(0, 1, 9):
            spots.append((w / 2 + side * wide * (0.75 + 0.7 * s * s * up), foot - high * s, h * (0.088 - 0.045 * s + (0.014 if s == 1 else 0))))
        if up > 0.5 and tall > 0.5:
            spots.append((w / 2 + side * wide * 1.9 + w * 0.02, foot - high - h * 0.14, h * r.uniform(0.034, 0.048)))
    return wet(w, h, spots, 3.0, 0.0, seed, 3.4)


def cloud(size, seed, gone):
    """Dust as a pen would draw it: one heap of lobes that comes apart into single ones, each a crescent in the end."""
    r = np.random.default_rng(seed)
    W = size * K
    yy, xx = np.mgrid[0:W, 0:W] / float(W)
    field, lobes = np.full((W, W), 9.0), []
    for i in range(7):
        a = 2 * np.pi * i / 7 + r.uniform(-0.25, 0.25)
        far = 0.17 + 0.12 * gone
        y, x, rad = 0.5 + far * 0.8 * np.sin(a), 0.5 + far * np.cos(a), r.uniform(0.12, 0.19) * (1 - 0.42 * gone)
        lobe = np.hypot(xx - x, yy - y) - rad
        if gone > 0.7:
            lobe = np.maximum(lobe, -(np.hypot(xx - x - 0.03, yy - y - 0.06) - rad * 0.95))
        field = np.minimum(field, lobe)
        lobes.append((x, y, rad))
    if gone < 0.3:
        field = np.minimum(field, np.hypot(xx - 0.5, yy - 0.5) - 0.2)
    tone = np.where((yy > 0.55 + 0.05 * np.sin(xx * 22)), 0.72, 0.95)
    for i, (x, y, rad) in enumerate(lobes if gone < 0.3 else []):  # curls inside, where one lobe lies before the next
        turned = np.angle(np.exp(1j * (np.arctan2(yy - y, xx - x) - (0.5 + 1.9 * i))))
        tone = np.where((np.abs(np.hypot(xx - x, yy - y) - rad * 0.86) < 0.011 * (1 - np.abs(turned) / 0.95)), 0.05, tone)
    tone = np.where(field > -0.020, 0.0, tone)
    return finish(tone, np.clip(-field * W / 3 + 0.5, 0, 1), size, size)


sheet = np.zeros((400, 512, 4), np.uint8)


def put(x, y, picture):
    sheet[y:y + picture.shape[0], x:x + picture.shape[1]] = picture


for i in range(3):
    put(96 * i, 0, body(drop(192, 128, 20 + i, [1.0, 0.75, 0.95][i]), 192, 128, 4.6, i))
    put(96 * i, 64, crown(192, 160, 61, [0.2, 0.75, 1.0][i]))
    put(288 + 72 * i, 64, cloud(144, 70, [0, 0.5, 1.0][i]))
for i in range(4):
    put(288 + 48 * i, 0, body(clod(96, 41 + i), 96, 96, 4.2, i))
    put(128 * i, 144, puddle(256, 80 + i))
for i in range(2):
    put(128 * i, 272, body(star(256, 90 + i), 256, 256, 6.0, i, hatch=False))
    put(256 + 128 * i, 272, spurt(256, 112, 3 + i))
cv2.imwrite(OUT + "/fx_ink.png", cv2.cvtColor(sheet, cv2.COLOR_RGBA2BGRA))


# The stroke: from left to right the way of the shovel, the blade at the right end; the upper edge is how far it reaches.
W, H = 1024 * K // 2, 256 * K // 2
K2 = K // 2
yy, xx = np.mgrid[0:H, 0:W]
u, v = xx / W, yy / H


def fibres(seed, size, along):
    return noise(H, W, size, seed, along)


# A heavy shape with an outline; its tail frays into single strokes of the pen.
nose = np.clip((u - 0.80) / 0.19, 0, 1)  # round like the blade that draws it
inner = 0.07 + 0.86 * np.clip(u / 0.86, 0, 1) ** 0.85 - 0.0
outer = 0.035 + 0.010 * np.sin(u * 23) * (1 - u) + 0.40 * (1 - np.sqrt(np.maximum(1 - nose ** 2.4, 0)))
inner = inner - 0.50 * (1 - np.sqrt(np.maximum(1 - nose ** 2.4, 0)))
fr = fibres(1, 2.2 * K2, 34)
fray = fr * (0.17 * np.clip(1 - u / 0.62, 0, 1) + 0.012)
edge = np.minimum(v - outer, inner + fray - v) * H  # above 0: inside
gaps = (fr > (0.35 + 2.6 * u)) & (v > outer + 0.10)
edge = np.where(gaps, -9, edge)
line = (5.5 + 3.5 * u) * K2
where = (v - outer) / np.maximum(inner - outer, 0.02)
tone = np.where(where < 0.20, 1.0, np.where(where < 0.62 + 0.10 * fibres(2, 3 * K2, 60), 0.90, 0.68))
pen = np.abs(fibres(3, 1.7 * K2, 90)) < 0.10 + 0.06 * u
tone = np.where(pen & (where > 0.24), 0.20, tone)
tone = np.where(edge < line, 0.0, tone)
picture = finish(tone, np.clip(edge / 2 + 0.5, 0, 1), 1024, 256)
cv2.imwrite(OUT + "/fx_stroke.png", cv2.cvtColor(picture, cv2.COLOR_RGBA2BGRA))
