"""Inking for figures: splines with real corners, strokes with pressure, one shadow shape, one rim of light, paper grain."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

K = 5  # drawn this many times larger, then shrunk
INK = "1d1620"


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def spline(pts, gap=1.6):
    """A smooth line through the points (centripetal, so it never loops or kinks between them)."""
    pts = [np.array(q, float) for q in pts]
    if len(pts) == 2:
        n = max(int(math.dist(*pts) / gap), 1)
        return [tuple(pts[0] + (pts[1] - pts[0]) * i / n) for i in range(n + 1)]
    pts = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    out = []
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        t = [0.0]
        for u, v in ((a, b), (b, c), (c, d)):
            t.append(t[-1] + max(np.linalg.norm(v - u), 1e-3) ** 0.5)
        n = max(int(np.linalg.norm(c - b) / gap), 2)
        for i in range(n):
            x = t[1] + (t[2] - t[1]) * i / n
            m = lambda p, q, i0, i1: (p * (t[i1] - x) + q * (x - t[i0])) / (t[i1] - t[i0])
            a1, a2, a3 = m(a, b, 0, 1), m(b, c, 1, 2), m(c, d, 2, 3)
            out.append(tuple(m(m(a1, a2, 0, 2), m(a2, a3, 1, 3), 1, 2)))
    return out + [tuple(pts[-2])]


def normals(a):
    d = np.gradient(a, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]
    return np.stack([-d[:, 1], d[:, 0]], 1)


def along(values, n):
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(values)), values)


def place(x, y, size=1.0, turn=0.0, flip=False):
    """A function that puts points drawn around 0, 0 somewhere else."""
    c, s = math.cos(math.radians(turn)) * size, math.sin(math.radians(turn)) * size
    return lambda pts: [(x + (-a if flip else a) * c - b * s, y + (-a if flip else a) * s + b * c) for a, b in pts]


def limb(a, b, c, wa, wb, wc, bow=0.05, sharp=1.0):
    """Two bones with a pointed joint, as smooth sides, the last one round the top. Half-widths at the top, the joint and the end."""
    a, b, c = (np.array(q, float) for q in (a, b, c))
    u, v = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
    side = 1.0 if u[0] * v[1] - u[1] * v[0] < 0 else -1.0  # the outside of the bend gets the point
    nu, nv = np.array([-u[1], u[0]]) * side, np.array([-v[1], v[0]]) * side
    k = nu + nv
    k /= max(np.linalg.norm(k), 0.2)
    lu, lv = np.linalg.norm(b - a), np.linalg.norm(c - b)
    tip, pit = b + k * wb * (1.0 + 0.35 * sharp), b - k * wb * 0.85
    mid = lambda p, q, n, w: (p + q) / 2 + n * w
    return [[a + nu * wa, mid(a, b, nu, (wa + wb) / 2 + lu * bow), tip], [tip, mid(b, c, nv, (wb + wc) / 2 + lv * bow), c + nv * wc],
            [c + nv * wc, c - nv * wc], [c - nv * wc, mid(b, c, -nv, (wb + wc) / 2 - lv * bow * 0.3), pit], [pit, mid(a, b, -nu, (wa + wb) / 2 + lu * bow * 0.5), a - nu * wa],
            [a - nu * wa, a - nu * wa * 0.7 - u * wa * 0.75, a - u * wa * 1.05, a + nu * wa * 0.7 - u * wa * 0.75, a + nu * wa]]


class Sheet:
    def __init__(self, w, h, light=(-0.5, -0.86), rim="f3e3ae", seed=1, shift=(0, 0)):
        self.w, self.h, self.shift = w, h, shift
        self.size = (int(w * K), int(h * K))
        self.img = Image.new("RGB", self.size, rgb(INK))
        self.seen = Image.new("L", self.size, 0)
        self.light, self.rim = light, rim
        self.rng = np.random.default_rng(seed)
        cloud = lambda q: np.asarray(Image.fromarray(self.rng.normal(0, 1, (int(h / q) + 3, int(w / q) + 3)).astype(np.float32)).resize(self.size, Image.BICUBIC))
        self.grain = 1.0 + cloud(1.3) * 0.026 + cloud(24) * 0.024

    def mask(self, *polys):
        m = Image.new("L", self.size, 0)
        d = ImageDraw.Draw(m)
        for q in polys:
            if len(q) > 2:
                d.polygon([((x + self.shift[0]) * K, (y + self.shift[1]) * K) for x, y in q], fill=255)
        return m

    def lay(self, mask, color, alpha=1.0, grain=True):
        box = mask.getbbox()
        if not box:
            return
        part = mask.crop(box)
        if alpha < 1:
            part = part.point(lambda v: int(v * alpha))
        flat = np.broadcast_to(np.array(rgb(color), np.float32), (box[3] - box[1], box[2] - box[0], 3))
        if grain:
            flat = flat * self.grain[box[1]:box[3], box[0]:box[2], None]
        self.img.paste(Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8)), box[:2], part)
        self.seen.paste(255, box[:2], part)

    def moved(self, mask, dx, dy):
        out = Image.new("L", self.size, 0)
        out.paste(mask, (int(round(dx * K)), int(round(dy * K))))
        return out

    def form(self, sides, color, dark=None, deep=7.0, rim=1.8, line=(1.0, 4.0), more=(), skip=(), clip=None):
        """One part of a figure. `sides`: smooth sides that meet in corners. `deep`: how far the shadow reaches in from
        the side away from the light. `more`: further shadow shapes. `skip`: sides without a line. Returns its mask."""
        sides = [spline(s) for s in sides]
        outline = [q for s in sides for q in s]
        whole = self.mask(outline)
        if clip:
            whole = ImageChops.multiply(whole, clip)
        lx, ly = self.light
        self.lay(whole, color)
        if dark:
            shade = ImageChops.subtract(whole, self.moved(whole, lx * deep, ly * deep))
            for q in more:
                shade = ImageChops.lighter(shade, ImageChops.multiply(self.mask(spline(q + [q[0]])), whole))
            self.lay(shade.filter(ImageFilter.MedianFilter(5)), dark)
        if rim:
            self.lay(ImageChops.subtract(whole, self.moved(whole, -lx * rim, -ly * rim)), self.rim, 0.75)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
        for i, s in enumerate(sides):
            if i not in skip:
                self.contour(s, line, 1.0 if area > 0 else -1.0, clip)
        return whole

    def contour(self, s, line, way, clip=None):
        """Hairline towards the light, heavy away from it; starts and ends thin."""
        if len(s) < 3:
            return
        a = np.array(s)
        away = normals(a) @ np.array(self.light) * way
        away = np.convolve(np.pad(away, 6, "edge"), np.ones(13) / 13, "valid")
        w = line[0] + (line[1] - line[0]) * np.clip(away * 0.62 + 0.42, 0, 1) ** 1.3
        t = np.linspace(0, 1, len(a))
        self.ribbon(a, w * (0.4 + 0.6 * np.clip(np.minimum(t, 1 - t) / 0.2, 0, 1) ** 0.6), INK, clip)

    def ribbon(self, a, w, ink=INK, clip=None):
        a = np.array(a, float)
        n = normals(a)
        t = np.arange(len(a))
        p = self.rng.uniform(0, 9, 3)
        w = w * (1 + 0.07 * np.sin(t * 0.09 + p[0]) + 0.05 * np.sin(t * 0.23 + p[1]))  # the hand is not a machine
        a = a + n * (0.2 * np.sin(t * 0.06 + p[2]))[:, None]
        m = self.swath(a, w)
        self.lay(ImageChops.multiply(m, clip) if clip else m, ink, grain=False)

    def swath(self, a, w):
        a, w = np.array(a, float), np.array(w)
        left, right = a + normals(a) * w[:, None] / 2, a - normals(a) * w[:, None] / 2
        return self.mask(*[[tuple(left[i]), tuple(left[i + 1]), tuple(right[i + 1]), tuple(right[i])] for i in range(len(a) - 1)])

    def line(self, pts, *w, ink=INK, clip=None):
        """A stroke through the points; `w` are widths along it."""
        s = spline(pts)
        self.ribbon(s, np.convolve(np.pad(along(w, len(s)), 5, "edge"), np.ones(11) / 11, "valid"), ink, clip)

    def rod(self, pts, w, color, dark=None, deep=3.0, rim=1.0, line=(0.8, 2.8), tip=0.6):
        """Something long and thin with a round end: a finger, a neck, a handle. `w` are widths along it."""
        a = np.array(spline(pts))
        n, h = normals(a), along(w, len(a))[:, None] / 2
        end = a[-1] + (a[-1] - a[-2]) / max(np.linalg.norm(a[-1] - a[-2]), 1e-6) * h[-1] * tip * 2
        left, right = a + n * h, a - n * h
        round_ = [tuple(left[-1]), tuple((left[-1] + end) / 2 + (left[-1] - right[-1]) * 0.12), tuple(end), tuple((right[-1] + end) / 2 + (right[-1] - left[-1]) * 0.12), tuple(right[-1])]
        step = max(len(a) // 8, 1)
        pick = list(range(0, len(a), step)) + [len(a) - 1]
        self.form([[tuple(left[i]) for i in pick], round_, [tuple(right[i]) for i in pick[::-1]], [tuple(right[0]), tuple(left[0])]], color, dark, deep, rim, line, skip=(3,))

    def lock(self, pts, wide, color, dark=None, line=(0.6, 2.6), rim=0):
        """A lock of hair: it swells, then runs out in a point."""
        a = np.array(spline(pts))
        t = np.linspace(0, 1, len(a))
        w = wide / 2 * (0.15 + 0.85 * np.sin(np.minimum(t / 0.35, 1) * math.pi / 2)) * np.clip((1 - t) / 0.7, 0, 1) ** 0.8
        left, right = a + normals(a) * w[:, None], a - normals(a) * w[:, None]
        whole = self.mask([tuple(q) for q in left] + [tuple(q) for q in right[::-1]])
        self.lay(whole, color)
        lx, ly = self.light
        if dark:
            self.lay(ImageChops.subtract(whole, self.moved(whole, lx * wide * 0.3, ly * wide * 0.3)), dark)
        if rim:
            self.lay(ImageChops.subtract(whole, self.moved(whole, -lx * rim, -ly * rim)), self.rim, 0.5)
        self.contour([tuple(q) for q in left], line, -1.0)
        self.contour([tuple(q) for q in right], line, 1.0)

    def across(self, one, two, n, w=1.2, part=(0.0, 1.0), clip=None, ink=INK):
        """Hatching that follows the form: strokes from one edge towards another."""
        one, two = np.array(spline(one)), np.array(spline(two))
        for i in range(n):
            t = (i + self.rng.uniform(0.25, 0.75)) / n
            a, b = one[int(t * (len(one) - 1))], two[int(t * (len(two) - 1))]
            d, q = b - a, part[1] * self.rng.uniform(0.65, 1.0)
            at = lambda k: a + d * k
            self.line([tuple(at(part[0])), tuple(at((part[0] + q) / 2) + np.array([-d[1], d[0]]) * 0.05), tuple(at(q))], w * 1.4, w, 0.25, ink=ink, clip=clip)

    def save(self, path, scale=2.0):
        img = self.img.copy()
        img.putalpha(self.seen)
        img = img.convert("RGBa").resize((round(self.w * scale), round(self.h * scale)), Image.LANCZOS).convert("RGBA")
        img.save(path, optimize=True)
        return img
