"""The potting bench in two pictures, made from the one it used to be (bench_back.png, beside this file).
bench_wall: the green wallpaper with four shelves on it, taller than the screen. It scrolls.
bench_front: all that hangs or lies before it: the paper with the headline, the purple side, the earth. Clear where the wall shows.
    python bench.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "pictures")
PITCH = 412  # from one shelf to the next. All numbers here are twice those of the screen
FIRST = 140  # where the wall picture begins
WIDE, HIGH = 1900, 1520 + PITCH
AGAIN = 228  # after so much the turnips repeat downwards
CLEAN = 600  # from here on, for a bit more than that, there is nothing but wallpaper, once the irons are out

old = np.asarray(Image.open(os.path.join(HERE, "bench_back.png")).convert("RGB"), np.float32)
r = np.random.default_rng(13)
light = old.mean(2)
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
yy, xx = np.mgrid[0:old.shape[0], 0:old.shape[1]].astype(np.float32)


def cloud(h, w, size):
    c = nd.gaussian_filter(r.normal(size=(h // 8 + 1, w // 8 + 1)), size / 8, mode="reflect")
    return nd.zoom(c / c.std(), 8, order=1)[:h, :w]


# ------------------------------------------------ the outlines of what lies in front
edge = np.zeros(WIDE, int)  # the torn lower edge of the paper
for x in range(WIDE):
    y = 120
    while y < 215 and (light[y:y + 7, x].max() > 130 or (old[y:y + 7, x, 0] - old[y:y + 7, x, 2]).max() > 42):
        y += 1
    edge[x] = y
edge = nd.minimum_filter1d(nd.maximum_filter1d(edge, 5), 5)
purple = nd.gaussian_filter(old[..., 2] - old[..., 1], 2) > 4
side = np.zeros(old.shape[0], int)  # the torn left edge of the purple side
for y in range(old.shape[0]):
    run = np.where(np.convolve(purple[y, 1780:2000].astype(int), np.ones(24), "valid") >= 23)[0]
    side[y] = 1780 + (run[0] if len(run) else 60)
rim = side - 20
beige = (nd.gaussian_filter(old[..., 0] - old[..., 1], 1) > 3) & (light > 92)
for y in list(range(175, 465)) + list(range(790, 915)) + list(range(1005, 1150)):  # not where a shelf ends or the plaster is bare
    x, miss = side[y], 0
    while miss < 7 and x > side[y] - 46:  # as far as the torn paper goes without a gap
        x -= 1
        miss = 0 if beige[y, x] else miss + 1
    rim[y] = min(rim[y], x + miss)
rim = np.minimum(nd.median_filter(rim, 9), side - 14) - 2
ground = np.zeros(old.shape[1], int)  # where the earth begins
for x in range(old.shape[1]):
    y = 1185
    while y > 1110 and light[y - 6:y, x].mean() < 66:
        y -= 1
    ground[x] = y

# ------------------------------------------------ the wall
low = np.dstack([nd.gaussian_filter(old[..., c], 45) for c in range(3)])
detail = np.clip(old / low, 0.6, 1.5)
wall = np.zeros((HIGH + FIRST, WIDE, 3), np.float32)
kept = old[:, :WIDE].copy()
below = yy[:, :WIDE] - edge[None, :]  # the paper's shadow moves with the paper, so out of the wall with it
tone = old[620:800, 260:1600].mean((0, 1))
fall = 1 - 0.27 * step(xx[0, :WIDE], 330, 0) ** 1.6 - 0.27 * step(xx[0, :WIDE], 1420, 1850) ** 1.6
soft = 1 + 0.055 * cloud(HIGH + FIRST, WIDE, 130)
warm = 0.017 * cloud(HIGH + FIRST, WIDE, 190)
clean = detail[CLEAN:CLEAN + AGAIN + 30, :WIDE].copy()


def borrow(a, b, move):  # columns a to b from further along, without a seam
    k = step(np.abs(np.arange(WIDE) - (a + b) / 2), (b - a) / 2 + 12, (b - a) / 2 - 12)[None, :, None]
    clean[:] = clean * (1 - k) + np.roll(clean, -move, 1) * k


for a, b, move in ((425, 490, 95), (850, 915, 95), (1275, 1335, 95), (-400, 236, 228), (1600, 2300, -304)):
    borrow(a, b, move)
paper, news = np.zeros_like(wall), np.zeros_like(wall)
for y in range(HIGH + FIRST):
    p = (y - CLEAN) % AGAIN
    d = clean[p] if p >= 30 else clean[p] * (p / 30) + clean[AGAIN + p] * (1 - p / 30)
    paper[y] = d
    new = d * tone * (fall * soft[y])[:, None] * (1 + warm[y][:, None] * np.array([1, 0.2, -1.4], np.float32))
    news[y] = new
    k = step(y, 806, 842)
    wall[y] = new if k >= 1 else kept[y] * (1 - k) + new * k
for x in range(1700, WIDE):  # under the torn edge the wall goes on
    for y in range(FIRST, 830):
        if x > side[y] - 34:
            if 536 < y < 778:
                wall[y, x] = wall[y, 2 * (side[y] - 34) - x]
            else:
                k = step(x, side[y] - 34, side[y] - 20)
                wall[y, x] = wall[y, x] * (1 - k) + news[y, x] * 0.8 * k
hue = np.stack([np.median(old[edge[x] + 46:edge[x] + 80, x] / paper[edge[x] + 46:edge[x] + 80, x], 0) for x in range(WIDE)])
hue = np.where((np.arange(WIDE) > 1790)[:, None], hue[1790], hue)
hue = nd.gaussian_filter1d(hue, 5, axis=0)
for x in range(WIDE):  # the shadow of the paper moves with the paper, so out of the wall with it
    k = step(np.arange(edge[x] + 60), edge[x] + 58, edge[x] + 30)[:, None]
    wall[:edge[x] + 60, x] = wall[:edge[x] + 60, x] * (1 - k) + paper[:edge[x] + 60, x] * hue[x] * k
for x, y, a, b, deep in ((1130, 1240, 300, 95, 0.10), (130, 1340, 230, 130, 0.12), (1700, 1080, 190, 105, 0.12), (1290, 1800, 260, 100, 0.11)):  # damp has been here
    gy, gx = np.mgrid[0:HIGH + FIRST, 0:WIDE].astype(np.float32)
    far = np.hypot((gx - x) / a, (gy - y) / b) + 0.13 * cloud(HIGH + FIRST, WIDE, 55)
    wet = step(far, 1.0, 0.985) * deep + np.exp(-((far - 0.99) / 0.012) ** 2) * 0.10
    wall *= 1 - wet[..., None] * np.array([0.8, 0.9, 1.35], np.float32)


# ------------------------------------------------ the shelves
def cut(box, least, holes=9, under=None):
    x0, y0, x1, y1 = box
    m = nd.gaussian_filter((old[y0:y1, x0:x1, 0] - old[y0:y1, x0:x1, 1]) / light[y0:y1, x0:x1], 0.8) > least
    m = nd.binary_fill_holes(nd.binary_closing(np.pad(m, holes), iterations=holes // 2))[holes:-holes, holes:-holes]
    if under:  # nothing below this line: what hangs there is not the board
        m &= yy[y0:y1, x0:x1] < np.linspace(under[0], under[1], x1 - x0)
    l, n = nd.label(nd.binary_opening(m, np.ones((1, 70))) if x1 - x0 > 500 else nd.binary_opening(m, iterations=2))
    m = l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1)))
    return old[y0:y1, x0:x1], nd.gaussian_filter(m.astype(np.float32), 0.8)


def lay(picture, mask, x, y, dark):
    global wall
    h, w = mask.shape
    big = np.zeros(wall.shape[:2], np.float32)
    big[y:y + h, x:x + w] = mask
    under = nd.shift(nd.gaussian_filter(big, dark[1]), (dark[0], 3), order=1)
    wall *= (1 - dark[2] * np.clip(under * 1.25, 0, 1) * (1 - big))[..., None]
    part = wall[y:y + h, x:x + w]
    wall[y:y + h, x:x + w] = part * (1 - mask[..., None]) + picture * mask[..., None]


irons = [cut((432, 540, 482, 660), 0.09), cut((856, 540, 906, 660), 0.09), cut((1280, 536, 1330, 656), 0.09)]
for y, (picture, mask), turned, order in ((882, cut((10, 918, 1802, 996), 0.13), False, (1, 0, 2, 1)), (881 + PITCH, cut((10, 470, 1796, 552), 0.13, under=(543, 531)), True, (2, 1, 0, 2)), (882 + 2 * PITCH, cut((10, 918, 1802, 996), 0.13), True, (0, 2, 1, 0))):
    if turned:
        picture, mask = picture[:, ::-1], mask[:, ::-1]
    for x, which in zip((432, 856, 1280, 1724), order):
        iron, m = irons[which]
        lay(iron, m, x, y + 56, (7, 6, 0.45))
    lay(picture, mask, 10, y, (16, 11, 0.62))
Image.fromarray(wall[FIRST:].clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "bench_wall.png"))

# ------------------------------------------------ the front
front = np.dstack([old, np.full(light.shape, 255, np.float32)])
clear = np.ones(light.shape, np.float32)
clear[:, :WIDE] *= step(below, 0, 3)
clear *= step(rim[:, None] - xx, 0, 3)
clear *= step(ground[None, :] - yy, 0, 3)
black = np.zeros_like(clear)
black[:, :WIDE] = 0.62 * np.exp(-np.clip(below, 0, None) / 11)
black = np.maximum(black, 0.42 * np.exp(-np.clip(rim[:, None] - xx, 0, None) / 9))
# grass: what is darker than the wall behind it. Before the bare plaster it is borrowed from further along
ref = np.interp(xx[0], [0, 330, 1420, 1850, 2560], [92, 118, 118, 90, 90])
blades = np.clip((0.80 - light / ref[None, :]) * 5, 0, 1) * step(yy, 1096, 1112)
color = old.copy()
for a, b, move in ((0, 140, 170), (1190, 1345, -190)):
    for x in range(a, b):
        up = ground[x + move] - ground[x]
        ys = np.clip(np.arange(1090, 1180) + up, 0, old.shape[0] - 1)
        blades[1090:1180, x], color[1090:1180, x] = blades[ys, x + move], old[ys, x + move]
alpha = black + (1 - black) * blades
rgb = np.where((blades > 0.02)[..., None], color * (blades / np.maximum(alpha, 0.001))[..., None], 0)
front[..., :3] = old * (1 - clear[..., None]) + rgb * clear[..., None]
front[..., 3] = 255 * (1 - clear * (1 - alpha))
solid = clear < 1  # at the very edge the colour is that of what lies there
front[..., :3] = np.where(solid[..., None], old, front[..., :3])
Image.fromarray(front.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "bench_front.png"))
