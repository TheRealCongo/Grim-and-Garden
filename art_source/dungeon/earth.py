"""Hard earth of the mole cave: a shovel does nothing here, a mole gets through.
    python earth.py        writes into art/dungeon
hard_side   1024 x 256   seamless to the sides, laid on like cliff_side (1024 = 6.03 tiles)
hard_top    1024 x 512   seamless both ways, laid on like cliff_top
hard_torn   1024 x 256   the same earth where a mole came through: the sides of its tunnel
hard_scrapes, hard_claws   transparent, for the face of a wall: what a shovel does, what a mole does
Numpy, OpenCV, SciPy and Pillow; no Godot, no Blender. Everything is painted twice as large and made small."""
import os, sys, math, ctypes
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
if os.name == "nt": ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)     # somebody may be playing
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
cv2.setNumThreads(2)
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, "..", "..", "art", "dungeon"))
INK = np.array([.085, .055, .075], np.float32)

def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def col(h, k=.21):
    """dusty, as everything here (gg.tone)"""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); g = c @ np.array([.3, .55, .15]); return (g + (c - g) * (1 - k)).astype(np.float32)
def noise(w, h, cx, cy, seed):
    """soft, 0..1, goes round at every edge"""
    a = np.random.RandomState(seed).normal(size=(h, w)).astype(np.float32); a = ndimage.gaussian_filter(a, (cy, cx), mode="wrap"); return np.clip(.5 + a / a.std() * .2, 0, 1)
def plates(w, h, n, seed, squash, rough=1., fine=1.):
    """broken into plates: distance to the nearest crack, which plate, and where in it"""
    r = np.random.RandomState(seed); g = r.uniform(0, 1, (n, 2)) * (w, h)
    for _ in range(3):                                              # a little order, or some are splinters
        q = np.vstack([g + (i * w, j * h) for i in (-1, 0, 1) for j in (-1, 0, 1)]); s = r.uniform(0, 1, (n * 60, 2)) * (w, h); k = cKDTree(g * (1, squash)).query(s * (1, squash))[1]
        g = np.array([s[k == i].mean(0) if (k == i).any() else g[i] for i in range(n)])
    q = np.vstack([g + (i * w, j * h) for i in (-1, 0, 1) for j in (-1, 0, 1)]); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    jx = rough * (46 * (noise(w, h, 30, 30, seed + 1) - .5) + fine * 16 * (noise(w, h, 8, 8, seed + 2) - .5)); jy = rough * (46 * (noise(w, h, 30, 30, seed + 3) - .5) + fine * 16 * (noise(w, h, 8, 8, seed + 4) - .5))
    p = np.stack([(X + jx).ravel(), (Y + jy).ravel()], -1); d, i = cKDTree(q * (1, squash)).query(p * (1, squash), k=2); a = q[i[:, 0]]
    return ((d[:, 1] - d[:, 0]) / 2).reshape(h, w).astype(np.float32), (i[:, 0] % n).reshape(h, w), ((p - a) / (w, h)).reshape(h, w, 2).astype(np.float32)
def ink(c, m, a=.92): m = (np.clip(m, 0, 1) * a)[..., None]; return c * (1 - m) + INK * m
def hatch(w, h, n, slope, thin=.62):
    """pen strokes; n of them round the picture, so that they join"""
    X, Y = np.meshgrid(np.arange(w), np.arange(h)); return ss(np.sin((X * n / w + Y * slope) * 2 * math.pi + 1.4 * noise(w, h, 40, 40, 77)), thin, thin + .3)
def raised(c, d, where, k=1.):
    """light on the upper left rim of a plate, shade on the lower right one"""
    e = cv2.GaussianBlur(np.minimum(d, 26), (0, 0), 3); gx = (np.roll(e, -3, 1) - np.roll(e, 3, 1)) / 6; gy = (np.roll(e, -3, 0) - np.roll(e, 3, 0)) / 6; l = gx * .5 + gy * .85
    return np.clip(c * (1 + k * where * (.55 * np.clip(l, 0, 1) - .60 * np.clip(-l, 0, 1)))[..., None], 0, 1)

def stones(c, spots, squash=1.):
    """a few of them, round, each with its shade; they go round at every edge"""
    h, w = c.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for n, (x, y, q) in enumerate(spots):
        u = (X - x + w / 2) % w - w / 2; v = ((Y - y + h / 2) % h - h / 2) * squash; a = np.arctan2(v, u); e = q * (1 + .09 * np.sin(2 * a + n) + .06 * np.sin(3 * a + 2.1 * n)); d = np.hypot(u, v) - e; shade = np.hypot(u - q * .35, v - q * .55) - e
        c = c * (1 - .42 * ss(-shade, -9, 5) * (d > 0))[..., None]; lit = .74 + .34 * ss(-(u * .5 + v * .86) / q, -.75, .75); c = mix(c, col(("#a5998a", "#8f8a86", "#b3a48c")[n % 3]) * lit[..., None], ss(-d, -1, 1.5)[..., None]); c = ink(c, ss(3.6 - np.abs(d), 0, 2.4), .9)
    return c
def damp(c, m, at, k=.62):
    """dark wet stains with an even rim: they and the grey tell this earth from the brown floor"""
    h, w = c.shape[:2]; q = ss(m, at, at + .018) * k; c = c * (1 - q)[..., None] + c * np.array([.40, .32, .30], np.float32) * q[..., None]; return ink(c, ss(.011 - np.abs(m - at - .006), 0, .010), .30)
def side(w=2048, h=512, seed=11, beds=None, n=9, shells=((300, 214, 25), (1420, 318, 28))):
    """calm soft layers, one over the other; a crack is the exception"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); y = Y + 54 * (noise(w, h, 170, 70, seed) - .5) + 9 * (noise(w, h, 40, 30, seed + 1) - .5)
    beds = beds or [(-99, "#c3b69c"), (104, "#ab9d84"), (186, "#b9ab92"), (274, "#a09279"), (352, "#ad9f86"), (430, "#84765f"), (999, "")]; c = np.zeros((h, w, 3), np.float32); edges = [q[0] for q in beds]
    for (a, k), (b, _) in zip(beds, beds[1:]): c = mix(c, np.ones_like(c) * col(k), ss(y, a - 7, a + 7)[..., None])                                       # one runs softly into the next
    c *= (.88 + .24 * noise(w, h, 90, 40, seed + 2))[..., None]; c *= (.95 + .10 * noise(w, h, 4, 4, seed + 3))[..., None]
    for a in edges[1:-1]: c = c * (1 - .22 * np.exp(-np.maximum(y - a, 0) / 22) * (y > a))[..., None]; c = ink(c, ss(3.6 - np.abs(y - a), 0, 2.6) * ss(noise(w, h, 80, 30, int(a) + 5), .34, .48), .62)
    d, i, at = plates(w, h, n, seed + 4, .55, 1.2, 0.); gap = ss(noise(w, h, 105, 120, seed + 9), .46, .58); c = raised(c, d, gap, .35); c = ink(c, ss(4.4 * gap - d, 0, 2.8), .85)
    m = noise(w, h, 60, 46, seed + 21) + .10 * (noise(w, h, 14, 12, seed + 22) - .5); c = damp(c, m, .80, .45)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); g = ImageDraw.Draw(im, "RGBA"); pen = (38, 27, 32, 255)                                 # what has been lying in it all along
    for n, (x, yy, s) in enumerate(shells):
        g.ellipse([x - s * 1.2, yy - s, x + s * 1.2, yy + s], fill=tuple(int(v * 255) for v in col("#a08e74")) + (255,), outline=pen, width=5); g.line([(x + s * .085 * t * math.cos(t * 1.15 + n), yy + s * .070 * t * math.sin(t * 1.15 + n)) for t in np.linspace(1, 11, 60)], fill=pen, width=4, joint="curve")
    c = np.asarray(im, np.float32) / 255; c = c * (1 + .20 * ss(Y, 70, 0) - .10 * ss(Y, 40, 110) * ss(Y, 190, 110))[..., None]                                 # a rounded upper edge: light on it, shade below
    c = ink(c, hatch(w, h, round(w * 150 / 2048), .012) * ss(Y / h, .70, 1.), .38); c *= (1 - .46 * ss(Y / h, .58, 1.))[..., None]; return c
def top(w=2048, h=1024, seed=31):
    """darker than its side: grey earth, few large plates with thin round cracks, damp stains, a few stones"""
    c = np.ones((h, w, 3), np.float32) * mix(col("#a79a86"), col("#8d806e"), ss(noise(w, h, 120, 60, seed), .3, .7)[..., None]); c *= (.95 + .10 * noise(w, h, 5, 3, seed + 1))[..., None]
    d, i, at = plates(w, h, 34, seed + 2, 2., 1.3, 0.); r = np.random.RandomState(8); gap = ss(noise(w, h, 130, 66, seed + 9), .34, .50); c *= (1 + .13 * (r.rand(34)[i] - .5) * gap)[..., None]; c = raised(c, d, gap, .45); c = ink(c, ss(4.6 * gap - d, 0, 2.8), .88)
    d2, _, _ = plates(w, h, 150, seed + 3, 2., 1., 0.); part = ss(noise(w, h, 90, 45, seed + 4), .64, .70); c = ink(c, ss(2.4 - d2, 0, 2.) * part, .5)
    m = noise(w, h, 62, 30, seed + 6) + .13 * (noise(w, h, 12, 6, seed + 7) - .5); c = damp(c, m, .665); c = stones(c, [(240, 300, 24), (300, 338, 13), (905, 700, 27), (1330, 210, 17), (1700, 560, 25), (1652, 604, 12), (560, 890, 16)], 1.7); return c
def torn(w=2048, h=512, seed=51):
    """where a mole came through: four claws at a time, all the way along, and the inside is darker and damp"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); c = side(w, h) * np.array([.74, .62, .54], np.float32); r = np.random.RandomState(seed); lay = lambda: np.zeros((h, w), np.uint8); hole, lip = lay(), lay()
    for row, (yy, n) in enumerate(((130, 2), (330, 3))):  # strokes of a paw: no two alike, some across others
        for k in range(n):
            x0 = (k + .45 * (row % 2) + r.uniform(-.14, .14)) * w / n; long_ = r.uniform(330, 470); tilt = r.uniform(-64, 40); bend = r.uniform(-34, 34); far = r.uniform(28, 35)
            for claw in range(4):
                a, b = x0 + (30, 0, 12, 56)[claw], x0 + long_ - (50, 0, 26, 96)[claw]; y = yy + (claw - 1.5) * far; q = (6, 9, 8, 6)[claw] * r.uniform(.85, 1.15)
                for shift in (-w, 0, w):
                    for on, dy in ((lip, 9), (hole, 0)): cv2.fillPoly(on, [np.round(np.array(blade(a + shift, y + dy, b + shift, y + tilt + dy, q, bend)) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    hole, lip = hole.astype(np.float32) / 255, lip.astype(np.float32) / 255; edge = np.clip(cv2.dilate(hole, np.ones((5, 5), np.uint8)) - hole, 0, 1); deep = np.clip(cv2.GaussianBlur(np.roll(hole, 7, 0), (0, 0), 4), 0, 1) * hole
    c = np.clip(c + (np.clip(lip - hole, 0, 1) * .26)[..., None] * col("#f0e2c0"), 0, 1); c = mix(c, c * (.62 - .38 * deep)[..., None], hole[..., None]); c = ink(c, edge, .7)
    return c * (1 - .35 * ss(Y / h, .70, 1.))[..., None]

def ours(n, w, h):
    """one of the game's own paints, as numbers"""
    return np.asarray(Image.open(os.path.join(ART, "..", n + ".png")).convert("RGB").resize((w, h), Image.LANCZOS), np.float32) / 255
def cave_side(w=2048, h=512, seed=91):
    """the walls of the cave: the brown earth of the drawing (1_the_night_shift.png), with dull moss instead of grass, and combed by claws"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); c = ours("cliff_side", w, h); g = c @ np.array([.3, .55, .15], np.float32); green = ss(c[..., 1] - np.maximum(c[..., 0], c[..., 2]), -.01, .02)[..., None]; c = c * (1 - green) + (g[..., None] * np.array([.98, 1., .74], np.float32)) * green * .66; stone = cv2.dilate(cv2.morphologyEx(((c.max(-1) - c.min(-1) < .10) & (c.max(-1) > .38)).astype(np.float32), cv2.MORPH_CLOSE, np.ones((31, 31))), np.ones((9, 9)))
    c *= (.84 + .32 * noise(w, h, 90, 60, seed + 2))[..., None]; r = np.random.RandomState(seed); hole = np.zeros((h, w), np.uint8); lip = hole.copy()
    for k in range(5):                                              # paws have been along here, too
        x0, yy, long_, tilt, bend = (k + r.uniform(.15, .5)) * w / 5, (250, 340, 290)[k % 3] + r.uniform(-16, 16), r.uniform(150, 220), r.uniform(-30, 50), r.uniform(-20, 20)
        for claw in range(4):
            a, b, yc, q = x0 + (18, 0, 8, 34)[claw], x0 + long_ - (30, 0, 16, 60)[claw], yy + (claw - 1.5) * 25, (6, 9, 8, 6)[claw]
            for shift in (-w, 0, w):
                for on, dy in ((lip, 6), (hole, 0)): cv2.fillPoly(on, [np.round(np.array(blade(a + shift, yc + dy, b + shift, yc + tilt + dy, q, bend)) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    hole, lip = hole / np.float32(255) * (1 - stone), lip / np.float32(255) * (1 - stone); c = np.clip(c + (np.clip(lip - hole, 0, 1) * .16)[..., None] * col("#d8b48c"), 0, 1); c = ink(c, hole, .74); return c * (1 - .30 * ss(Y / h, .66, 1.))[..., None]
def cave_top(w=2048, h=1024, seed=121):
    """what lies above: the same earth in the dark, so that the eye stays in the cave"""
    c = ours("cliff_top", w, h); g = c @ np.array([.3, .55, .15], np.float32); c = mix(c, g[..., None] * np.array([1.06, .96, .94], np.float32), .55) * .72; d, _, _ = plates(w, h, 70, seed + 2, 2., 1.6); k = ss(noise(w, h, 120, 60, seed + 3), .52, .62); return ink(c, ss(6 * k - d, 0, 3), .6)
def ground_cave(w=2048, h=1024, seed=141):
    """the floor of the drawing: brown mud with the duckboards of the trench, pale trodden ways, old leaves and a few bones"""
    c = ours("ground_trench", w, h); fine = .20 * (noise(w, h, 14, 7, seed + 9) - .5) + .10 * (noise(w, h, 5, 3, seed + 8) - .5)
    def lay(c, name, where, k, tint=(1., 1., 1.)):
        p = ours(name, w, h) * np.array(tint, np.float32); m = where + fine; q = (ss(m, .0, .035) * k)[..., None]; c = c * (1 - q) + p * q; e = ss(.022 - np.abs(m - .008), 0, .018) * k; return ink(c, e, .30)
    c = lay(c, "ground_litter", noise(w, h, 90, 45, seed + 1) - .66, .75, (.80, .74, .72)); c = lay(c, "ground_path", noise(w, h, 130, 40, seed + 2) - .67, .80, (.74, .64, .54)); c = lay(c, "ground_bones", noise(w, h, 80, 40, seed + 3) - .74, .75, (.86, .72, .60)); return c * (.92 + .16 * noise(w, h, 160, 80, seed + 4))[..., None] * .92

def flat_marks(w, h, draw):
    """drawn four times larger, with ink round it and nothing behind it"""
    im = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), im); a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:]; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); a[..., :3] /= np.maximum(a[..., 3:], 1e-4); return a
def blade(x0, y0, x1, y1, wide, bend=0., n=24):
    t = np.linspace(0, 1, n); dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; b = bend * np.sin(t * math.pi); q = wide * np.sin(np.clip(t * .92 + .05, 0, 1) * math.pi) ** .6
    x = x0 + dx * t + nx * b; y = y0 + dy * t + ny * b; return [(a + nx * k, c + ny * k) for a, c, k in zip(x, y, q)] + [(a - nx * k, c - ny * k) for a, c, k in zip(x[::-1], y[::-1], q[::-1])]
rgb = lambda h, a=255: tuple(int(v * 255) for v in col(h)) + (a,)
PEN = (24, 15, 21, 255)
def scrapes():
    """a shovel was here, and somebody has kept count. Crescents looked like sleeping eyes, straight scrapes like toothpicks"""
    def draw(g, im):
        r = np.random.RandomState(6); cut = []
        for x0, y0, n in ((70, 60, 5), (370, 44, 5), (120, 292, 5), (420, 286, 3)):
            for k in range(min(n, 4)): x = x0 + 50 * k + r.uniform(-6, 6); cut.append((x + r.uniform(-9, 9), y0 + r.uniform(-12, 12), x + r.uniform(-9, 9), y0 + 158 + r.uniform(-16, 12), 11))
            if n == 5: cut.append((x0 - 34, y0 + 122, x0 + 190, y0 + 34, 11))
        for x, y, u, v, q in cut: g.polygon(blade(x + 9, y + 7, u + 9, v + 7, q + 3), fill=rgb("#fff3d2"))
        for x, y, u, v, q in cut: g.polygon(blade(x, y, u, v, q), fill=PEN)
    return flat_marks(168, 124, draw)
def claws():
    """a mole was here: four at a time, long and deep"""
    def draw(g, im):
        for k, (y, a, b, q) in enumerate(((60, 110, 700, 23), (160, 40, 790, 28), (264, 60, 770, 27), (364, 150, 640, 21))): g.polygon(blade(a, y + 34, b, y - 20 + 14, q, -26), fill=rgb("#fbeecb")); g.polygon(blade(a, y + 18, b, y - 20, q, -26), fill=PEN); g.polygon(blade(a + 40, y + 13, b - 90, y - 16, q * .45, -26), fill=(62, 40, 40, 255))
    return flat_marks(208, 116, draw)

def save(name, a, size=None):
    if size: a = cv2.resize(a, size, interpolation=cv2.INTER_AREA)
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(ART, name + ".png"), optimize=True); print(name, a.shape[1], a.shape[0], os.path.getsize(os.path.join(ART, name + ".png")) // 1024, "KB")
def round_post():
    """goes once round a post and from its foot to its head; only pieces.py needs it"""
    k = ("#c3b69c", "#ab9d84", "#b9ab92", "#a09279", "#b6a88f", "#a5977e", "#bcae95", "#9f9178", "#ad9f86", "#84765f"); y = (-99, 88, 210, 300, 440, 560, 640, 790, 900, 1010, 9999)
    return cv2.resize(side(900, 1120, 71, [(a, b) for a, b in zip(y, k)] + [(9999, "")], 18, ((610, 700, 30),)), (450, 560), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    os.makedirs(ART, exist_ok=True)
    save("hard_side", side(), (1024, 256)); save("hard_top", top(), (1024, 512)); save("hard_torn", torn(), (1024, 256)); save("hard_scrapes", scrapes()); save("hard_claws", claws())
    save("cave_side", cave_side(), (1024, 256)); save("cave_top", cave_top(), (1024, 512)); save("ground_cave", ground_cave(), (1024, 512))
