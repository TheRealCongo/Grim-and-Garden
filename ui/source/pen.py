"""A small drawing kit: flat shapes, a scratchy nib and hatching. No airbrush, no noise."""
import math, random
from PIL import Image, ImageDraw, ImageChops

K = 4  # drawn this many times larger, then shrunk
OUT = 2  # pictures are saved this many times larger than they are shown, for big screens


def rgb(code):
    code = code.lstrip("#")
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def curve(points, closed=False, steps=14):
    """A smooth line through the points."""
    n, out = len(points), []
    for i in range(n if closed else n - 1):
        a, b, c, d = [points[j % n] if closed else points[max(0, min(n - 1, j))] for j in range(i - 1, i + 3)]
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    out.append(points[0] if closed else points[-1])
    return out


def resample(line, gap=5.0):
    out, left = [line[0]], gap
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        long = math.hypot(x1 - x0, y1 - y0)
        at = left
        while at <= long and long > 0:
            out.append((x0 + (x1 - x0) * at / long, y0 + (y1 - y0) * at / long))
            at += gap
        left = at - long
    if math.dist(out[-1], line[-1]) > 0.5:
        out.append(line[-1])
    return out


def ellipse(x, y, rx, ry, turn=0.0, start=0.0, end=360.0, wob=0.0, rng=random):
    out, c, s = [], math.cos(math.radians(turn)), math.sin(math.radians(turn))
    p1, p2 = rng.random() * 6, rng.random() * 6
    for i in range(49):
        a = math.radians(start + (end - start) * i / 48)
        k = 1 + wob * (math.sin(a * 2 + p1) + 0.6 * math.sin(a * 3 + p2))
        px, py = math.cos(a) * rx * k, math.sin(a) * ry * k
        out.append((x + px * c - py * s, y + px * s + py * c))
    return out


def move(points, x=0.0, y=0.0, size=1.0, turn=0.0, flip=False):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [(x + ((-px if flip else px) * c - py * s) * size, y + ((-px if flip else px) * s + py * c) * size) for px, py in points]


class Page:
    """A sheet to draw on. Without a ground colour it is clear, and only what you draw shows."""
    def __init__(self, width, height, ground=None, seed=1):
        self.w, self.h = width, height
        self.img = Image.new("RGB", (width * K, height * K), rgb(ground or "1d1620"))
        self.seen = Image.new("L", self.img.size, 255 if ground else 0)
        self.rng = random.Random(seed)
        self.clip = None
        self.shift = (0, 0)  # moves all that is drawn

    def _up(self, points):
        return [((x + self.shift[0]) * K, (y + self.shift[1]) * K) for x, y in points]

    def _lay(self, mask, color, alpha=1.0):
        if self.clip:
            mask = ImageChops.multiply(mask, self.clip)
        if alpha < 1:
            mask = mask.point(lambda v: int(v * alpha))
        box = mask.getbbox()
        if box:
            part = mask.crop(box)
            self.img.paste(Image.new("RGB", part.size, rgb(color)), box[:2], part)
            self.seen.paste(255, box[:2], part)

    def mask(self, *shapes):
        m = Image.new("L", self.img.size, 0)
        d = ImageDraw.Draw(m)
        for s in shapes:
            d.polygon(self._up(s), fill=255)
        return m

    def inside(self, *shapes):
        """`with page.inside(shape):` keeps the drawing within a shape."""
        page, old = self, self.clip

        class Within:
            def __enter__(_):
                m = page.mask(*shapes)
                page.clip = ImageChops.multiply(m, old) if old else m

            def __exit__(_, *a):
                page.clip = old
        return Within()

    def fill(self, points, color, alpha=1.0):
        if self.clip is None and alpha >= 1:
            ImageDraw.Draw(self.img).polygon(self._up(points), fill=rgb(color))
            ImageDraw.Draw(self.seen).polygon(self._up(points), fill=255)
        else:
            self._lay(self.mask(points), color, alpha)

    def _strokes(self, polys, color):
        if self.clip is None:
            d, e = ImageDraw.Draw(self.img), ImageDraw.Draw(self.seen)
            for p in polys:
                d.polygon(self._up(p), fill=rgb(color))
                e.polygon(self._up(p), fill=255)
        else:
            self._lay(self.mask(*polys), color)

    def ribbon(self, line, width, taper=(0.15, 0.1), shake=0.0, press=0.35):
        """The outline of one nib stroke: thick and thin come from pressure and direction."""
        line = resample(line, 4.0)
        n, r = len(line), self.rng
        if n < 2:
            return None
        a, b, c, phase = r.random() * 9, r.random() * 9, r.uniform(0.05, 0.09), r.random() * 9
        left, right = [], []
        for i, (x, y) in enumerate(line):
            x0, y0 = line[max(0, i - 1)]
            x1, y1 = line[min(n - 1, i + 1)]
            long = math.hypot(x1 - x0, y1 - y0) or 1
            nx, ny = -(y1 - y0) / long, (x1 - x0) / long
            x += (math.sin(i * 0.41 + a) + math.sin(i * 0.17 + b)) * shake
            y += (math.sin(i * 0.37 + b) + math.sin(i * 0.23 + a)) * shake
            t = i / (n - 1)
            ends = min(1, t / taper[0] if taper[0] else 1, (1 - t) / taper[1] if taper[1] else 1)
            half = width / 2 * (0.12 + 0.88 * ends ** 0.7) * (1 + press * math.sin(i * c + phase) + press * 0.6 * (nx * 0.6 - ny * 0.8))
            half = max(0.22, half)
            left.append((x + nx * half, y + ny * half))
            right.append((x - nx * half, y - ny * half))
        return left + right[::-1]

    def pen(self, line, width=2.2, color="1d1620", shake=0.35, taper=(0.12, 0.1), again=0.0, press=0.35, past=0.0):
        """One stroke; `again` goes over it a second time a little off, `past` lets it run past its end."""
        line = list(line)
        if past and len(line) > 1:
            (x0, y0), (x1, y1) = line[-2], line[-1]
            long = math.hypot(x1 - x0, y1 - y0) or 1
            line.append((x1 + (x1 - x0) / long * past, y1 + (y1 - y0) / long * past))
        polys = [self.ribbon(line, width, taper, shake, press)]
        if again:
            r = self.rng
            dx, dy = r.uniform(-again, again), r.uniform(-again, again)
            short = resample(line, 4.0)
            lo, hi = int(len(short) * r.uniform(0, 0.2)), int(len(short) * r.uniform(0.75, 1.0))
            if hi - lo > 2:
                polys.append(self.ribbon([(x + dx, y + dy) for x, y in short[lo:hi]], width * 0.45, (0.2, 0.3), shake * 2.2, press))
        self._strokes([p for p in polys if p], color)

    def outline(self, points, width=2.2, color="1d1620", shake=0.35, again=1.2, press=0.4):
        self.pen(list(points) + [points[0]], width, color, shake, (0.04, 0.03), again, press, past=3)

    def hatch(self, shape, angle=60, gap=5.0, width=1.1, color="1d1620", keep=0.9, bend=2.0, within=None):
        """Pen strokes across a shape; some are missing, some stop early."""
        r = self.rng
        xs, ys = [p[0] for p in shape], [p[1] for p in shape]
        cx, cy, far = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 4
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        polys, at = [], -far
        while at < far:
            at += gap * r.uniform(0.7, 1.3)
            run = -far
            while run < far:
                long = r.uniform(26, 90)
                if r.random() < keep:
                    mid = r.uniform(-bend, bend)
                    pts = [(cx + c * (run + long * t) - s * (at + mid * math.sin(math.pi * t)), cy + s * (run + long * t) + c * (at + mid * math.sin(math.pi * t))) for t in (0, 0.25, 0.5, 0.75, 1)]
                    p = self.ribbon(pts, width, (0.2, 0.35), 0.15, 0.3)
                    if p:
                        polys.append(p)
                run += long * r.uniform(0.85, 1.1)
        if not polys:
            return
        m = ImageChops.multiply(self.mask(*polys), self.mask(shape))
        self._lay(m, color)

    def erase(self, points):
        """Makes a hole."""
        ImageDraw.Draw(self.seen).polygon(self._up(points), fill=0)

    def save(self, path):
        size = (self.w * OUT, self.h * OUT)
        if self.seen.getextrema()[0] == 255:
            self.img.resize(size, Image.LANCZOS).save(path, optimize=True)
        else:
            self.img.putalpha(self.seen)
            self.img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA").save(path, optimize=True)
