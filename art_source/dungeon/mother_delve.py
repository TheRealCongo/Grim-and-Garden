"""Mother Delve: the bone mole's own body, twice as big, with a paint of her own, a headscarf, a pit lamp and an apron.
    python mother_delve.py <sheet.png>     writes art/dungeon/delve.png (same layout as models/mole.png) and the sheet
The three pieces are measured on the first picture of "idle": scarf and lamp hang on the bone of the ears (113), the apron on the body (114).
Not on the skull (112): the model has one skull with the mouth shut and one with it open, and whichever is not needed is shrunk to nothing."""
import kit
kit.W, kit.H, kit.SC, kit.SS = 620, 560, 2, 2
from kit import *
from shapes import *
from PIL import ImageDraw, ImageFont
HEAD, BODY = 113, 114
LOOK = dict(fur="#5f5c62", muzzle="#8b8d92", bone="#d2bd8b", skin="#a87468", scarf="#8a3b3c", dots="#dcc48f", apron="#b9ab8e", stripe="#5d6f7d", brass="#d2a243", light="#ffe2a0")
def paint():
    """the mole's paint, older: slate fur with grey in it, yellowed bone"""
    t = np.asarray(Image.open(os.path.join(GAME, "models", "mole.png")).convert("RGBA"), np.float32) / 255; c = t[..., :3]; r, g, b = c[..., 0], c[..., 1], c[..., 2]; l = c @ np.array([.3, .55, .15], np.float32); X, Y = np.meshgrid(np.arange(t.shape[1]) / 40, np.arange(t.shape[0]) / 40); n = noise2(X, Y); n2 = noise2(X * 5, Y * 1.6)
    to = lambda h, ref: hexc(gg.tone(h)) * (l / ref)[..., None]; fur = ((b > g + .035) & (l > .2)); skin = ((r > g + .16) & (r > .55) & (b > .35) & ~fur); bone = ((r > .62) & (g > .55) & (b > .42) & ~skin)
    o = c.copy(); f = mix(to(LOOK["fur"], .47), to(LOOK["muzzle"], .47), (ss(n2, .60, .72) * .7)[..., None]); o[fur] = f[fur]; o[skin] = to(LOOK["skin"], .60)[skin]; o[bone] = (to(LOOK["bone"], .84) * (1 - .16 * ss(n, .55, .7))[..., None])[bone]
    Image.fromarray((np.clip(np.dstack([o, t[..., 3]]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "delve.png"), optimize=True)
def dotted(w=512, h=512):
    im = Image.new("RGB", (w, h), LOOK["scarf"]); d = ImageDraw.Draw(im); n = 6
    for i in range(n):
        for j in range(n): x, y = (i + .5 * (j % 2) + .25) * w / n, (j + .5) * h / n; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=LOOK["dots"])
    d.rectangle([0, 0, 22, h], fill="#5e2630"); d.line([(26, 0), (26, h)], fill="#2a1820", width=6); return np.asarray(im, np.float32) / 255
def striped(w=512, h=512):
    im = Image.new("RGB", (w, h), LOOK["apron"]); d = ImageDraw.Draw(im)
    for k in range(9): x = (k + .5) * w / 9; d.rectangle([x - 9, 0, x + 9, h], fill=LOOK["stripe"])
    d.rectangle([150, 190, 362, 372], fill="#a99a7d", outline="#2a1820", width=8)
    for x in range(160, 360, 22): d.line([(x, 202), (x + 11, 202)], fill="#5b4038", width=5)
    d.ellipse([396, 360, 470, 418], fill="#6b4a42"); d.ellipse([60, 420, 104, 452], fill="#6b4a42"); return np.asarray(im, np.float32) / 255
mat("scarf", "#ffffff", tex=dotted(), hatch=.3, edge=.4, crack=0, tn=.1); mat("scarfb", LOOK["scarf"], "#5e2630", ns=5); mat("apron", "#ffffff", tex=striped(), hatch=.3, edge=.4, crack=0, tn=.1); mat("apronb", LOOK["apron"], "#8a7d68"); mat("strap", "#5b4038", "#3a2830", ns=6); mat("lens", LOOK["light"], "#ffcf74", emit=1., hatch=0, edge=0)
def pieces():
    c = arr([.135, 0, .585]); R = arr([.312, .312, .285]); rad = math.radians
    def cap(U_, V_): f = rad(66) + U_ * rad(146); s = rad(12) + V_ * rad(156); k = 1 + .018 * np.sin(V_ * 21) * U_; return c[0] + R[0] * np.cos(f) * np.sin(s) * k, c[1] + R[1] * np.cos(s) * k, c[2] + R[2] * np.sin(f) * np.sin(s) * k
    nape = arr([-.190, 0, .500]); sc = [sheet(cap, "scarf", 26, 26, .022, 1., back="scarfb"), ball((.045, .052, .042), "scarfb", 14, 10, .05, 2).x(tuple(nape))]
    for s in (-1, 1): sc.append(sheet(lambda U_, V_, s=s: (nape[0] - .02 - .10 * U_, s * (.02 + .13 * U_) + (V_ - .5) * (.05 + .10 * U_), nape[2] - .03 - .15 * U_ + .02 * np.sin(V_ * 5)), "scarfb", 8, 6, .018, .9))
    top = arr([.395, 0, .775]); lamp = [tube([(c[0] + (.315 if math.cos(a) > 0 else .312) * math.cos(a) * 1.02, .318 * math.sin(a), .640 + .130 * math.cos(a) - (.10 if math.cos(a) < 0 else 0) * math.cos(a) ** 2) for a in np.linspace(0, 6.28, 41)[:-1]], .020, "strap", 7, 1, .8, closed=True)]
    body = lathe([(0, -.05), (.052, -.05), (.060, 0), (.078, .055), (.080, .075), (.066, .078)], "brass", 22, .01, 1, 2) + lathe([(.064, .070), (.050, .092), (0, .098)], "lens", 20, 0, 0, 2, .5) + lathe([(0, -.085), (.030, -.08), (.034, -.05)], "brassd", 14, .01, 2, 1); lamp += [body.x(tuple(top), (0, 78, 0)), box((.05, .09, .07), "strap", .012, .01).x((top[0] - .045, 0, top[2] - .045))]
    def bib(U_, V_): a = (.5 - U_) * rad(122); z = .47 - .44 * V_; r = .335 + .075 * np.sin(np.clip((z + .02) / .5, 0, 1) * math.pi) ** .7; return -.02 + r * np.cos(a) * 1.02, r * np.sin(a) * 1.03, z
    ap = [sheet(bib, "apron", 24, 18, .02, 1., back="apronb"), tube([(-.02 + .418 * math.cos(a), .418 * math.sin(a), .20) for a in np.linspace(rad(58), rad(302), 30)], .017, "apronb", 6, 1, .7)]
    for s in (-1, 1): ap.append(sheet(lambda U_, V_, s=s: (-.45 - .02 * U_, s * (.01 + .15 * U_), .20 + .055 * np.sin(U_ * 3.) * (1 - 2 * (V_ > .5)) * 1. + (V_ - .5) * .07 * U_), "apronb", 7, 6, .014, .8))
    return [(gsum(sc + lamp), HEAD), (gsum(ap), BODY)]
Zu = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
def moved(g, bone, pose, k, d):
    """from the first picture of idle to any other"""
    def B(a, i): an = d.head["anims"][a]; m = np.eye(4); m[:3] = d.moves[int(an["start"]) + i % int(an["count"]), bone]; return m
    return g.x(m=Zu @ B(pose, k) @ np.linalg.inv(B("idle", 0)) @ np.linalg.inv(Zu))
def view(facing, pose="idle", k=0, size=2., him=False, ground=(.30, .27, .31)):
    d = Mdl("mole"); d.paint = os.path.join(OUT, "delve.png"); kit._mdl["delve"] = d; s = Scene((0, 0)); up = 90; s.r.o = (s.r.o[0], s.r.o[1] + up * kit.SS); s.figure("delve", (0, 0), facing, pose, k, size=size, shadow=False)
    for g, b in pieces(): s.geo(moved(g, b, pose, k, d), (0, 0), -facing, size, shadow=0, fig=1)
    if him: s.figure("undertaker", (1.05, -1.0), 60, "idle", 2, shadow=False)
    w, h = kit.W * kit.SS, kit.H * kit.SS; b = -((np.arange(h) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .03)[:, None], w, 1).astype(np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.ones((h, w, 3), np.float32) * np.array(ground, np.float32); s.gx = s.gy = s.land_z; s.paint(cast_on_floor=.35); return cv2.resize(np.clip(s.col, 0, 1), (kit.W, kit.H), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    paint(); top_ = np.hstack([view(45), view(0), view(315)]); low = np.hstack([view(225), view(45, "windup", 7), view(45, him=True)]); a = np.vstack([top_, low]); im = Image.fromarray((a * 255).astype(np.uint8)); full = Image.new("RGB", (im.width, im.height + 150), (30, 23, 30)); full.paste(im, (0, 0)); d = ImageDraw.Draw(full); f = lambda n, z: ImageFont.truetype(os.path.join(GAME, "ui", "fonts", n + ".ttf"), z)
    for k, t in enumerate(("front", "half", "side", "back", "about to strike", "beside him")): d.text(((k % 3) * kit.W + 24, (k // 3) * kit.H + 16), t, font=f("grim_hand", 34), fill=(232, 216, 176))
    for k, (n, c) in enumerate(LOOK.items()): x = 24 + k * 183; y = im.height + 18; d.rectangle([x, y, x + 150, y + 62], fill=c, outline=(12, 8, 12), width=4); d.text((x, y + 68), n + " " + c, font=f("grim_hand", 23), fill=(232, 216, 176))
    full.save(sys.argv[1], optimize=True)
