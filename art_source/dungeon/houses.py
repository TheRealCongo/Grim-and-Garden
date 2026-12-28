"""Floors and walls of The Weigh House and Dampley Hall, after pictures 2 and 3 (research/dungeons/pictures).
    python houses.py [name ...]     writes art/dungeon/<name>.png
A floor of the game repeats after 10 2/3 tiles across and down the screen (ground.gdshader), so along the map after 5 1/3 one way and 5 1/3 the other.
A wall paint is six tiles long and as high as the wall: 2.0 tiles in the weigh house, 2.35 in the hall."""
from earth import *
from kit import noise2, mix, hexc, GAME
from kit import gg
def _wrapnoise(w, h, cell, seed, ratio=1.): return noise(w, h, cell, cell / ratio, seed)
def dull(h, k=.21): return hexc(gg.tone(h, k))
def _ink(c, m, a=.9): m = np.clip(m, 0, 1)[..., None] * a; return c * (1 - m) + np.array([.09, .06, .08], np.float32) * m
def mixhex(a, b, t): c = mix(hexc(a), hexc(b), t); return "#%02x%02x%02x" % tuple(int(v * 255) for v in c)
def wallpaper(w=1440, h=560, seed=1, paper="#5f7f78", dark="#3f5f5d", gold="#c0a45e", wood="#6b4636", tears=True, rail=.40):
    """torn wallpaper above, wooden panels below. Four tiles wide; from the ceiling to the floor"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); r = np.random.RandomState(seed); c = np.ones((h, w, 3), np.float32) * dull(paper, .1); st = 120                       # stripes with a sprig in each
    c = np.where(((X // (st / 2)) % 2 == 0)[..., None], c, dull(mixhex(paper, dark, .55), .1)); im = Image.fromarray((c * 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); g = tuple(int(v * 255) for v in dull(gold, .15))
    for x in np.arange(st / 4, w, st):                              # a small coffin with ivy: the pattern of the house
        for k, y in enumerate(np.arange(38, h * (1 - rail), 96)):
            y = y + (48 if int(x // st) % 2 else 0); s = 13; d.polygon([(x - s * .5, y - s * 1.5), (x + s * .5, y - s * 1.5), (x + s, y - s * .6), (x + s * .5, y + s * 1.5), (x - s * .5, y + s * 1.5), (x - s, y - s * .6)], outline=g + (255,), width=4); d.line([(x, y - s), (x, y + s * .5)], fill=g + (255,), width=4); d.line([(x - s * .4, y - s * .4), (x + s * .4, y - s * .4)], fill=g + (255,), width=4)
            for sg in (-1, 1): d.arc([x + sg * 26 - 13, y - 22, x + sg * 26 + 13, y + 26], 90 if sg > 0 else 270, 270 if sg > 0 else 90, fill=g + (200,), width=4); d.ellipse([x + sg * 24 - 6, y + 14, x + sg * 24 + 6, y + 24], fill=g + (220,))
    for x in np.arange(0, w, st / 2): d.line([(x, 0), (x, h)], fill=(30, 40, 42, 110), width=4)
    c = np.asarray(im, np.float32) / 255; c *= (.86 + .28 * _wrapnoise(w, h, 60, seed + 5, .7))[..., None]; c *= (1 - .30 * ss(_wrapnoise(w, h, 34, seed + 6, .45), .58, .74))[..., None]                                    # damp comes down
    if tears:                                                       # where it has come off: plaster, and lath behind that
        t = _wrapnoise(w, h, 46, seed + 8, .8) + .10 * (_wrapnoise(w, h, 7, seed + 9) - .5); m = t > .74; pl = np.ones((h, w, 3), np.float32) * dull("#cdbb98") * (.84 + .3 * _wrapnoise(w, h, 9, seed + 10))[..., None]; lath = ((Y % 34) < 25); deep = t > .83
        wd = np.where(lath[..., None], dull("#8d6a4a"), dull("#2a1d20")) * (.85 + .3 * _wrapnoise(w, h, 4, 13, .1))[..., None]; pl = np.where(deep[..., None], wd, pl); c = np.where(m[..., None], pl, c); e = np.abs(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.) - .5); c = _ink(c, ss(.5 - e, .16, .34), .9); e = np.abs(cv2.GaussianBlur(deep.astype(np.float32), (0, 0), 1.6) - .5); c = _ink(c, ss(.5 - e, .2, .4), .7)
        curl = np.roll(m, 13, 0) & ~m & (Y > 13); c = np.where(curl[..., None], c * .4 + dull("#d9cba8") * .6, c); e = np.abs(cv2.GaussianBlur(curl.astype(np.float32), (0, 0), 1.3) - .5); c = _ink(c, ss(.5 - e, .25, .42), .7)
    y0 = int(h * (1 - rail)); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); W1 = dull(wood); f = lambda k: tuple(int(v) for v in np.clip(W1 * k * 255, 0, 255)) + (255,); ik = (28, 18, 24, 255)
    d.rectangle([0, y0, w, h], fill=f(1.)); pw = 180
    for x in np.arange(0, w, pw): d.rectangle([x + 24, y0 + 48, x + pw - 24, h - 62], fill=f(.80), outline=ik, width=5); d.rectangle([x + 40, y0 + 64, x + pw - 40, h - 78], fill=f(1.12), outline=ik, width=4); d.line([(x, y0 + 26), (x, h - 36)], fill=ik, width=4)
    d.rectangle([0, y0 - 6, w, y0 + 20], fill=f(1.30), outline=ik, width=5); d.rectangle([0, h - 40, w, h], fill=f(.72), outline=ik, width=5); d.rectangle([0, 0, w, 20], fill=f(1.05)); d.line([(0, 21), (w, 21)], fill=ik, width=5)
    q = np.asarray(im, np.float32) / 255; wood_ = (Y > y0) | (Y < 21); grain = .82 + .36 * _wrapnoise(w, h, 5, seed + 14, .12); q = np.where(wood_[..., None], q * grain[..., None], q); hat = ss(np.sin((X + Y * .8) * .30), .6, .95) * ss(Y / h, .80, 1.) ; q = _ink(q, hat, .4)
    q *= (1 - .22 * ss(Y / h, .0, -.1))[..., None]; return np.clip(q, 0, 1)
def counting_wall(w=1440, h=480, seed=4, earth=True):
    """the wall of the old counting house: boards and plaster, and earth that has come through"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); bw = 80; i = (X // bw).astype(int); r = np.random.RandomState(seed); c = np.ones((h, w, 3), np.float32) * dull("#7d6146") * (.78 + .42 * r.rand(w // bw))[i][..., None]; c *= (.8 + .4 * _wrapnoise(w, h, 5, seed + 1, .10))[..., None]
    c = _ink(c, ss(4 - np.minimum(X % bw, bw - X % bw), 0, 2.5), .9); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for y, k in ((0, 1.), (h * .46, .95), (h - 46, .75)): col = tuple(int(v * 255 * k) for v in dull("#5e4334")); d.rectangle([0, y, w, y + 38], fill=col + (255,), outline=(28, 18, 24, 255), width=5)
    for x in np.arange(bw / 2, w, bw):
        for y in (19, h * .46 + 19): d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(70, 66, 72, 255), outline=(25, 18, 24, 255), width=2)
    c = np.asarray(im, np.float32) / 255; t = _wrapnoise(w, h, 60, seed + 3, .9) + .16 * (Y / h - .5) + .12 * (_wrapnoise(w, h, 8, seed + 4) - .5); m = (t > .67) & earth; e_ = np.asarray(Image.open(os.path.join(GAME, "art", "cliff_side.png")).convert("RGB").resize((w // 2 * 1, h)), np.float32) / 255; e_ = np.hstack([e_, e_])[:, :w]; c = np.where(m[..., None], e_ * .9, c)
    e = np.abs(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2) - .5); c = _ink(c, ss(.5 - e, .16, .34), .9); return np.clip(c, 0, 1)

GW, GH, LAP = 2048, 1024, 16 / 3
def floor_at():
    """where on the map each point of a floor picture lies"""
    X, Y = np.meshgrid((np.arange(GW) + .5) / GW * 2 * LAP, (np.arange(GH) + .5) / GH * 2 * LAP); return (X + Y) / 2, (Y - X) / 2
def lots(i, j, n, seed):
    """a number between 0 and 1 for every stone, the same again where the picture repeats"""
    i, j = i % (2 * n), j % (2 * n); q = i >= n; i, j = np.where(q, i - n, i), np.where(q, (j - n) % (2 * n), j); return np.random.RandomState(seed).rand(n, 2 * n)[i.astype(int), j.astype(int)]
def soft(seed, *much):
    """grain without speckle: three sizes of cloud"""
    return sum(k * (noise(GW, GH, 2 * c, c, seed + c) - .5) for k, c in zip(much, (3, 9, 26)))
def flags(cols, n, seed, joint=.022, lost=.04, dirt=.3, grout="#5a4438", sheen=0., pairs=0., r=.055):
    """stones in rows; cols: one colour, or two for a chequer; pairs: how many neighbours are one long stone"""
    mx, my = floor_at(); w = .030; mx, my = mx + w * (2 * noise(GW, GH, 50, 25, seed + 30) - 1) + w * .35 * (2 * noise(GW, GH, 12, 6, seed + 31) - 1), my + w * (2 * noise(GW, GH, 50, 25, seed + 32) - 1) + w * .35 * (2 * noise(GW, GH, 12, 6, seed + 33) - 1)
    t = LAP / n; i, j = np.floor(mx / t), np.floor(my / t); fx, fy = mx / t - i, my / t - j; left, right = fx, 1 - fx
    if pairs:
        k = np.where(i % (2 * n) >= n, (i % (2 * n)) - n, i % (2 * n)); one = (k % 2 == 0) & (k < n - 1); two = k % 2 == 1; first = i - two; on = (one | two) & (lots(first, j, n, seed + 9) < pairs); right = np.where(on & one, right + 1, right); left = np.where(on & two, left + 1, left); i = np.where(on, first, i); fx = np.where(on, (left / 2), fx)
    a, b, d = lots(i, j, n, seed), lots(i, j, n, seed + 1), lots(i, j, n, seed + 2)
    c = np.where((((i + j) % 2) == 0)[..., None], dull(cols[0], .15), dull(cols[-1], .15)); c = mix(c, dull("#8a6f58"), (.22 * b)[..., None]) * (.84 + .24 * a + soft(seed, .07, .16, .26))[..., None]
    ex, ey = np.minimum(left, right), np.minimum(fy, 1 - fy); q = np.hypot(np.maximum(r - ex, 0), np.maximum(r - ey, 0)); e = np.where((ex < r) & (ey < r), r - q, np.minimum(ex, ey)) * t                     # their corners are worn round
    c = c * (1 + .14 * ss(e, joint, joint + .015) * (1 - ss(e, joint + .02, joint + .05)))[..., None]; m = soft(seed + 40, .10, .22, .30); k = np.abs((fx - .5) * np.cos(b * 6.3) + (fy - .5) * np.sin(b * 6.3) + .5 * m - .1 * (d - .5)); cr = ss(.020 - k, 0, .012) * (d > .82) * (d >= lost); c = ink(c, cr, .85)
    gone = d < lost; hole = dull(grout) * (.70 + soft(seed + 60, .4, .5, .4))[..., None]; c = np.where(gone[..., None], hole, c); c = c * (1 - .55 * gone * ss(.10 - e, 0, .08))[..., None]
    c = ink(c, ss(joint + .012 * (noise(GW, GH, 6, 3, seed + 3) - .3) - e, 0, .012), .86); c = c * (1 - dirt * ss(noise(GW, GH, 60, 30, seed + 5) + .5 * soft(seed + 50, .2, .3, .2), .46, .82))[..., None]
    if sheen: q = noise(GW, GH, 70, 24, seed + 6) + .4 * soft(seed + 70, .1, .2, .3); c = c * (1 - .30 * ss(q, .66, .69))[..., None] + (sheen * ss(q, .68, .71) * ss(np.abs(noise(GW, GH, 90, 14, seed + 7) - .5), .022, .0))[..., None] * np.array([.7, .85, 1.], np.float32)
    return np.clip(c, 0, 1)
def boards(tint, grey=0., much=.55, seed=5, over_="litter", over_tint=(1., 1., 1.), dirt=.25):
    """the floorboards of the game, older, with what has been carried in lying on them"""
    c = ours("ground_bunks", GW, GH); g = (c @ np.array([.3, .55, .15], np.float32))[..., None]; c = mix(c, g, grey) * np.array(tint, np.float32); c = c * (1 - dirt * ss(noise(GW, GH, 60, 30, seed), .48, .72))[..., None]; fine = .22 * (noise(GW, GH, 12, 6, seed + 1) - .5) + .12 * (noise(GW, GH, 4, 2, seed + 2) - .5)
    if over_: m = noise(GW, GH, 90, 45, seed + 3) - .66 + fine; p = ours("ground_" + over_, GW, GH) * np.array(over_tint, np.float32); c = mix(c, p, (ss(m, 0, .06) * much)[..., None]); c = ink(c, ss(.02 - np.abs(m - .01), 0, .016), .22)
    return np.clip(c, 0, 1)
def ground_weigh(): return boards((.80, .84, .88), .12, .85, 5, "litter", (.80, .74, .70))
def ground_loft():
    """grey, dry, and one can see daylight between some of them"""
    c = boards((1.02, 1.06, 1.05), .62, .45, 31, "path", (.86, .84, .80), .15); return c
def ground_cellar(): return flags(("#7b7676", "#6e6a70"), 5, 51, .035, .03, .34, "#3a3230", .42, .6, .11)
def ground_hall(): return flags(("#b9ab93", "#4a4650"), 10, 61, .012, .045, .30)
def ground_kitchen(): return flags(("#8f5b45", "#7d4e40"), 10, 71, .013, .03, .32)
def ground_parlour(): return boards((.60, .60, .74), .26, .40, 41, "powder", (.62, .60, .64), .32)
def blocks(w, h, rows, seed, cols, joint=5., moss=0., cw=170, rough=.5):
    """a wall of cut stones, or of tiles"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); n = noise(w, h, 24, 24, seed) - .5; f = .5 + rough * (noise(w, h, 4, 4, seed + 1) - .5); rh = h / rows; j = np.floor(Y / rh); r = np.random.RandomState(seed); k = round(w / cw); u = (X + (j % 2) * w / k / 2) / (w / k); i = np.floor(u) % k; q = r.rand(rows + 1, k)[j.astype(int), i.astype(int)]
    e = np.minimum(np.minimum(u % 1, 1 - u % 1) * w / k, np.minimum(Y % rh, rh - Y % rh)) + n * joint * 1.4; c = mix(dull(cols[0]), dull(cols[1]), q[..., None]) * (.84 + .22 * q + .30 * (f - .5) + .5 * rough * n)[..., None]; c = c * (1 + .16 * ss(e, joint, joint + 3) * (1 - ss(e, joint + 3, joint + 9)))[..., None]; c = _ink(c, ss(joint - e, 0, 3), .88)
    if moss: m = noise(w, h, 40, 26, seed + 4) + .20 * (Y / h - .5); k = ss(m, .60, .66); c = mix(c, dull("#5b6442") * (.7 + .6 * f[..., None]), (k * moss)[..., None]); c = _ink(c, ss(.012 - np.abs(m - .60), 0, .010), .35)
    return c
def weigh_side_cellar(w=1440, h=480):
    c = blocks(w, h, 4, 81, ("#7a7580", "#625d68"), 6., .8, 190); wet = ss(noise(w, h, 8, 90, 85), .66, .78); Y = np.linspace(0, 1, h)[:, None]; c = c * (1 - .22 * wet)[..., None] + (wet * .06)[..., None] * np.array([.6, .8, .9], np.float32); return np.clip(c * (1 - .35 * ss(Y, .6, 1.))[..., None], 0, 1)
def weigh_side_loft(w=1440, h=480, seed=91):
    """the roof comes down to the floor here: rafters, laths, and daylight between the tiles"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); r = np.random.RandomState(seed); rh = 60; j = (Y // rh).astype(int); u = (X + (j % 2) * 45) / 90; q = r.rand(9, 16)[j, (np.floor(u) % 16).astype(int)]
    d = Y % rh - 12 * np.sqrt(np.clip(1 - ((u % 1) * 2 - 1) ** 2, 0, 1)); c = mix(dull("#6d4a42"), dull("#54404a"), q[..., None]) * (.80 + .4 * noise(w, h, 5, 5, seed))[..., None]; c = c * (1 - .35 * ss(26 - (Y % rh), 0, 26))[..., None]; e = np.minimum(np.minimum(u % 1, 1 - u % 1) * 90, np.minimum(Y % rh, rh - Y % rh)); c = _ink(c, ss(5 - e, 0, 3), .9)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); g = ImageDraw.Draw(im, "RGBA"); pen = (28, 18, 24, 255)
    for k in range(15):                                             # daylight, thin and pale
        x, y = r.uniform(30, w - 90), rh * r.randint(1, 7) - 4; l = r.uniform(24, 60); g.polygon([(x, y), (x + l, y - 3), (x + l - 6, y + 5), (x + 4, y + 4)], fill=(250, 236, 190, 255)); g.line([(x + l * .3, y + 6), (x + l * .3 + 14, y + 46)], fill=(250, 236, 190, 38), width=int(l * .5))
    wd = lambda k: tuple(int(v * 255 * k) for v in dull("#7d6146")) + (255,)
    for x in range(0, w, 240): g.rectangle([x + 100, -5, x + 140, h], fill=wd(.92), outline=pen, width=5); g.line([(x + 112, 0), (x + 112, h)], fill=wd(1.18), width=5)
    for y in (0, h - 52): g.rectangle([-5, y, w + 5, y + 46], fill=wd(.80), outline=pen, width=5)
    c = np.asarray(im, np.float32) / 255; return c * (.86 + .28 * noise(w, h, 5, 40, seed + 3))[..., None]
def weigh_side(): return counting_wall(earth=False)
def hall_side(): return wallpaper(tears=False)
def off_the_wall(name, whole, plain, tall, low=3500, most=2.0):
    """what has come through a wall, or off it, as pictures of their own: hung up by the game, whole, where there is room for it"""
    import json; at = os.path.join(GAME, "art", "dungeon", "flats.json"); flats = json.load(open(at, encoding="utf-8")); h, w = whole.shape[:2]; k = 362 / 48 / w; made = 0
    a = np.abs(whole - plain).max(2) > .02; a = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); x0 = int(np.argmin(a.sum(0))); a, c = np.roll(a, -x0, 1), np.roll(whole, -x0, 1); n, of, st, _ = cv2.connectedComponentsWithStats(a)
    for i in sorted(range(1, n), key=lambda i: -st[i][4]):
        x, y, b, d, much = st[i]
        if much < low or b * k > most: continue
        m = np.zeros((h, w), np.uint8); f, _ = cv2.findContours((of == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, f, -1, 255, -1); q = np.dstack([np.clip(c, 0, 1) * 255, m]).astype(np.uint8)[y:y + d, x:x + b]
        id = "%s%d" % (name, made); Image.fromarray(q, "RGBA").resize((round(b * 1024 / w), round(d * 1024 / w)), Image.LANCZOS).save(os.path.join(GAME, "art", "dungeon", id + ".png")); flats[id] = {"file": "dungeon/%s.png" % id, "on": "wall", "tiles": [round(b * k, 3), round(d / h * tall / 48, 3)], "up": round((h - y - d) / h * tall / 48, 3)}; made += 1
    json.dump(dict(sorted(flats.items())), open(at, "w", encoding="utf-8", newline="\n"), indent=1); print(name, made)
def hall_side_kitchen(w=1440, h=560, seed=101):
    """tiles as high as somebody can wipe, green plaster above, and what has been cooked"""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); c = np.ones((h, w, 3), np.float32) * dull("#7d8a6c", .1) * (.80 + .32 * noise(w, h, 60, 40, seed) + .16 * (noise(w, h, 5, 5, seed + 1) - .5))[..., None]; c *= (1 - .32 * ss(noise(w, h, 30, 80, seed + 2), .58, .74))[..., None]
    m = noise(w, h, 40, 34, seed + 3) + .10 * (noise(w, h, 6, 6, seed + 4) - .5); pl = np.ones_like(c) * dull("#b9a583") * (.84 + .3 * noise(w, h, 9, 9, seed + 5))[..., None]; c = np.where((m > .75)[..., None], pl, c); c = _ink(c, ss(.010 - np.abs(m - .75), 0, .008), .8); y0 = 230; t = blocks(w, h - y0, 5, seed + 6, ("#d6cbb0", "#c2b89c"), 4., 0, 72, .25); r = np.random.RandomState(seed); lost = r.rand(6, 40)
    c[y0:] = t; j, i = (np.mgrid[0:h - y0, 0:w][0] // 66).astype(int), (np.mgrid[0:h - y0, 0:w][1] // 72).astype(int)
    c[y0:] *= (1 - .42 * ss(noise(w, h - y0, 40, 30, seed + 7), .56, .74))[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); g = ImageDraw.Draw(im, "RGBA"); pen = (28, 18, 24, 255); F = lambda q, k=1.: tuple(int(v * 255 * k) for v in dull(q)) + (255,)
    g.rectangle([-5, y0 - 16, w + 5, y0 + 12], fill=F("#4f6f86"), outline=pen, width=5); g.line([(0, y0 - 7), (w, y0 - 7)], fill=F("#4f6f86", 1.35), width=4); g.rectangle([-5, h - 44, w + 5, h + 5], fill=F("#5a3d36"), outline=pen, width=5); g.rectangle([-5, -5, w + 5, 22], fill=F("#6b4636"), outline=pen, width=5)
    for k in range(9):                                              # one has fallen off here and there
        x, y = 72 * r.randint(0, 20), y0 + 66 * r.randint(1, 4); s = 36 if (y - y0) // 66 % 2 else 0; g.rectangle([x - s + 4, y + 4, x - s + 68, y + 62], fill=F("#8d7a62", .62), outline=pen, width=4); g.line([(x - s + 14, y + 20 + k % 3 * 9), (x - s + 50, y + 28), (x - s + 58, y + 46)], fill=(28, 18, 24, 160), width=3)
    c = np.asarray(im, np.float32) / 255; return c * (1 - .25 * ss(Y / h, .82, 1.))[..., None]
def hall_side_attic(w=1440, h=560, seed=111):
    """the top floor: the same paper two owners earlier, most of it down, laths behind"""
    c = wallpaper(w, h, seed, "#8a7a78", "#6f6068", "#b09a72", "#5c4438", True, .30); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); m = noise(w, h, 70, 60, seed + 1) + .12 * (noise(w, h, 8, 8, seed + 2) - .5); q = (m > .56) & (Y < h * .69) & (Y > 24); lath = (Y % 34) < 25
    wd = np.where(lath[..., None], dull("#8d6f52"), dull("#251a1e")) * (.82 + .34 * noise(w, h, 40, 4, seed + 3))[..., None]; c = np.where(q[..., None], wd, c); e = np.abs(cv2.GaussianBlur(q.astype(np.float32), (0, 0), 2.) - .5); c = _ink(c, ss(.5 - e, .16, .34), .9); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); g = ImageDraw.Draw(im, "RGBA"); f = tuple(int(v * 255) for v in dull("#6b4a38")) + (255,)
    for x in range(60, w, 360): g.rectangle([x, 0, x + 44, h], fill=f, outline=(28, 18, 24, 255), width=5)
    c = np.asarray(im, np.float32) / 255; return c * (.9 + .2 * noise(w, h, 5, 30, seed + 4))[..., None]
def house_top():
    """seen from above, between the rooms: joists and dust, nearly dark"""
    mx, my = floor_at(); n = 8; t = LAP / n; f = (mx / t) % 1; c = np.ones((GH, GW, 3), np.float32) * dull("#4a3a3c", .3) * (.62 + .30 * noise(GW, GH, 50, 25, 121) + .14 * (noise(GW, GH, 5, 3, 122) - .5))[..., None]; e = np.minimum(np.abs(f - .36), np.abs(f - .64)) * t; j = (f > .36) & (f < .64); c = np.where(j[..., None], c * 1.22, c); return np.clip(_ink(c, ss(.022 - e, 0, .012), .6), 0, 1)
ALL = dict(ground_weigh=1, ground_loft=1, ground_cellar=1, ground_hall=1, ground_kitchen=1, ground_parlour=1, house_top=1, weigh_side=(1024, 341), weigh_side_loft=(1024, 341), weigh_side_cellar=(1024, 341), hall_side=(1024, 398), hall_side_kitchen=(1024, 398), hall_side_attic=(1024, 398))
if __name__ == "__main__":
    if "patches" in sys.argv: off_the_wall("weigh_earth", counting_wall(), counting_wall(earth=False), 118.); off_the_wall("hall_tear", wallpaper(), wallpaper(tears=False), 128.); sys.argv.remove("patches"); sys.argv.append("weigh_side")
    for n in sys.argv[1:] or ALL: save(n, globals()[n](), (1024, 512) if ALL[n] == 1 else ALL[n])
