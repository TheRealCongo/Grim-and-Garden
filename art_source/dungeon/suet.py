"""Alderman Suet: the game's own grub, twice as big, with a top hat and a gold chain, once with his collar and once without.
    python suet.py <sheet.png>     one picture for every move in research/dungeons/BIG_ONES.md
A move is a bend of the whole body: bent(points) raises everything before a given place, bit by bit. Hat and chain go through the same bend, so they stay where they belong. The collar is bone 3 of the grub, the head bone 8."""
import kit
kit.W, kit.H, kit.SC, kit.SS = 620, 560, 2, 2
from kit import *
from shapes import *
import shapes
from weigh import top_hat, lump, balance, fallen_collar, vent
from PIL import ImageDraw, ImageFont
kit.W, kit.H = 620, 560; BIG = 2.05; COLLAR, HEAD, JAWS = 3, 8, (0, 4, 5, 6, 7, 9, 10, 11, 12); LEGS = (1, 2, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22); BACK = (23, 24, 25, 26, 27, 28, 29)
rad = math.radians
LEG = {2: 0, 15: 0, 13: 2, 16: 2, 19: 4, 20: 4, 14: 1, 17: 1, 1: 3, 18: 3, 21: 5, 22: 5}          # two bones are one leg; the even ones step together
class Suet(Mdl):
    """look: up (degrees the front rises), start (from where), lift (all of him), cheeks, collar, thin, yaw (the front turns aside), sag"""
    def __init__(s): super().__init__("grub"); s.look_ = {}; s.bone = (s.bones[:, 0] + .5).astype(int); base = super().posed("idle", 5)[0]; s.rest = zup(base)
    def bend(s, v, l):
        """v: points, z up, x forward, before he is made twice as big. First the head nods, then the front rises"""
        v = np.array(v, np.float64)
        for deg, x0, L in ((-l.get("nod", 0), .08, .34), (l.get("up", 0), l.get("start", -.40), l.get("over", .42))):
            if abs(deg) < .01: continue
            up = rad(deg); z0 = .10; t = np.clip((v[:, 0] - x0) / L, 0, 1); a = up * t; r = L / up; z = v[:, 2] - z0; far = np.maximum(v[:, 0] - x0 - L, 0); on = v[:, 0] > x0; X = x0 + np.sin(a) * (r - z) + far * np.cos(a); Z = z0 + r - np.cos(a) * (r - z) + far * np.sin(a); v[on, 0], v[on, 2] = X[on], Z[on]
        if l.get("yaw"): t = np.clip((v[:, 0] + .2) / .6, 0, 1) * rad(l["yaw"]); x, y = v[:, 0].copy(), v[:, 1].copy(); v[:, 0], v[:, 1] = x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t)
        v[:, 2] += (l.get("lift", 0) + l.get("hop", 0)) / BIG          # lift: his feet stay on the floor; hop: they come along
        if l.get("tip"): t = rad(l["tip"]); y, z = v[:, 1].copy(), v[:, 2].copy(); v[:, 1], v[:, 2] = y * np.cos(t) - z * np.sin(t), z * np.cos(t) + y * np.sin(t) * np.clip(z / .3, 0, 1)      # he sways, his feet stay down
        if l.get("roll"): t = rad(l["roll"]); y, z = v[:, 1].copy(), v[:, 2] - .33; low = .30 + .03 * (1 + math.cos(t)) / 2; v[:, 1], v[:, 2] = y * np.cos(t) - z * np.sin(t), np.maximum(y * np.sin(t) + z * np.cos(t) + low, .012 + .02 * np.abs(y))      # on his back; what lies under him is squashed
        return v
    def posed(s, pose, k):
        l = s.look_; p, n, hn = super().posed(pose, k); q = zup(p).astype(np.float64); b = s.bone; h = np.isin(b, (HEAD,))
        if l.get("cheeks"): m = arr([.40, 0, .30]); q[h] = m + (q[h] - m) * [1.10, 1 + l["cheeks"], 1 + .4 * l["cheeks"]]
        if not l.get("collar", True): c = b == COLLAR; q[c] = [.12, 0, .26]
        if l.get("swell"): c = b == COLLAR; m = arr([.12, 0, .36]); q[c] = m + (q[c] - m) * (1 + l["swell"])
        if l.get("thin"): t = np.isin(b, BACK); k_ = float(l["thin"]); q[t] = (q[t] - [0, 0, .02]) * [1, 1 - .20 * k_, 1 - .18 * k_] + [0, 0, .02]
        if l.get("lift"): f = np.isin(b, LEGS); q[f, 2] -= l["lift"] / BIG * (1.12 - q[f, 2] / .16)
        if l.get("kick"):                            # his legs in the air, no two alike; paddle: how far round he is with his kicking
            for i, j in LEG.items(): f = b == i; w_ = l.get("paddle", 0.) * 6.2832 * (1 + j % 2); foot = (.20 - q[f, 2]) / .20 * float(l["kick"]); q[f, 2] -= foot * (.13 + .05 * math.sin(j * 2.1 + w_)); q[f, 0] += foot * .13 * math.sin(j * 1.7 + w_); q[f, 1] += foot * .14 * (1 if i in (1, 2, 15, 18, 19, 20) else -1)
        if "step" in l:                              # sideways along the rim: every other leg reaches out, the others push
            for i, j in LEG.items(): f = b == i; w_ = 6.2832 * (l["step"] + .5 * (j % 2)); foot = (.20 - q[f, 2]) / .20; q[f, 1] += foot * .055 * math.cos(w_); q[f, 2] += foot * .050 * max(0, math.sin(w_))
        e = 1e-3; nz = zup(n).astype(np.float64); P0 = s.bend(q, l); nn = s.bend(q + nz * e, l) - P0; hz = zup(hn).astype(np.float64); hh = s.bend(q + hz * e, l) - P0; back = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1).astype(np.float32); un = lambda v: v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]; return back(P0), back(un(nn)), back(un(hh))
body = Suet(); kit._mdl["suet"] = body
def chain_on(collar=True):
    """measured on his chin at rest: from ear to ear, always just before what sticks out furthest"""
    q = body.rest; q = q if collar else q[body.bone != COLLAR]; c = []
    for t in np.linspace(-1, 1, 27): y, z = .275 * t, .36 - .175 * (1 - t * t); n = q[(np.abs(q[:, 1] - y) < .06) & (np.abs(q[:, 2] - z) < .12) & (q[:, 0] > 0)]; c.append((n[:, 0].max() + .017 if len(n) else np.nan, y, z))
    c = arr(c); ok = ~np.isnan(c[:, 0]); c[:, 0] = np.interp(np.arange(27), np.arange(27)[ok], c[ok, 0]); c[:, 0] = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(c[:, 0], 5), 1.2) + .015; return c
def medal(): return gsum([lathe([(0, -.012), (.070, -.012), (.083, 0), (.070, .012), (0, .012)], "goldm", 24, .005, 1, 1).x((0, 0, 0), (90, 0, 90)), ball((.012, .028, .036), "brassd", 10, 6, 0, ink=.6).x((.014, 0, 0))])
HAT = arr([.30, 0, .72])
def hat_at(l, hat=(0, 0, 0, 0)):
    """a hat does not bend: it goes along with the place it sits on"""
    o = arr([HAT, HAT + (.02, 0, 0), HAT + (0, .02, 0)]); q = body.bend(o, l); X = q[1] - q[0]; Y = q[2] - q[0]; X /= np.linalg.norm(X); Z = np.cross(X, Y); Z /= np.linalg.norm(Z); F = np.eye(4); F[:3, 0], F[:3, 1], F[:3, 2], F[:3, 3] = X, np.cross(Z, X), Z, q[0]
    return F @ M(tuple(arr(hat[:3]) - (0, 0, .055)), (hat[3] * .4, -14 + hat[3], 0), 1 / BIG * 1.02)
def worn(l, hat=(0, 0, 0, 0), chain_=True, collar=True):
    """everything he has on, in the grub's own size; hat: how far it has gone up, and its tilt"""
    g = []
    if hat: stiff = top_hat().x(m=hat_at(l, hat))
    if chain_: c = chain_on(collar); g += [ball((.026,) * 3, "goldm", 10, 7, 0, ink=.9 / BIG).x(tuple(v)) for v in c] + [medal().x(tuple(c[13] + arr([.03, 0, -.07])))]
    return [x.d(lambda v: body.bend(v, l)) for x in g] + ([stiff] if hat else [])
def view(facing, l=(), pose="idle", k=5, on=None, more=(), him=False, wide=None, up=90, ground=(.30, .27, .31), at=(0, 0), who=()):
    """more: [(shape, place, turn)] beside him, not twice as big"""
    l = dict(l); body.look_ = l; s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + up * kit.SS); s.figure("suet", at, facing, pose, k, size=BIG, shadow=False)
    for g in (worn(l, collar=l.get("collar", True)) if on is None else on): s.geo(g, at, -facing, BIG, shadow=0, fig=1)
    for g, p, t in more: s.geo(g, p, t, shadow=0)
    if him: s.figure("undertaker", (1.15, -1.05), 60, "idle", 2, shadow=False)
    for n, p, f, po, kk in who: s.figure(n, p, f, po, kk, shadow=False)
    w, h = kit.W * kit.SS, kit.H * kit.SS; b = -((np.arange(h) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .03)[:, None], w, 1).astype(np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.ones((h, w, 3), np.float32) * np.array(ground, np.float32); s.gx = s.gy = s.land_z; s.paint(cast_on_floor=.35); return cv2.resize(np.clip(s.col, 0, 1), (kit.W, kit.H), interpolation=cv2.INTER_AREA)
def ahead(facing, d, side=0.):
    """a place d tiles before him"""
    t = rad(-facing); return (d * math.cos(t) - side * math.sin(t), -(d * math.sin(t) + side * math.cos(t)))
def rim(facing, d):
    """the brass rim between the two pans, d tiles before him"""
    g = gsum([box((3.6, .46, .10), "rust", .02, 0, 3, n=9), tube([(-1.8, 0, .10), (1.8, 0, .10)], .13, "brass", 14, 3)]); return (g, ahead(facing, d), 90 - facing)
def swing(r=.62, z=1.75):
    """the chain in his mouth, whirling over his head"""
    a = np.linspace(.4, 5.4, 24); q = [(.95 * 0 + r * t / 5.4 * math.cos(t), r * t / 5.4 * math.sin(t), z) for t in a]; return gsum([ball((.052,) * 3, "goldm", 10, 7, 0).x(v) for v in q] + [lathe([(0, 0), (.15, 0), (.17, .025), (0, .05)], "goldm", 24, .01, 1, 1).x((q[-1][0], q[-1][1] - .14, z))])
def moves():
    UP = dict(up=66, nod=52); HANG = dict(up=16, start=-.55, over=.35, nod=54, lift=.10); no = dict(collar=False, thin=True)
    yield "at rest", view(45); yield "half", view(0); yield "side", view(315); yield "back", view(225); yield "beside him", view(45, him=True)
    l = dict(cheeks=.42, up=12, nod=4); yield "the helping: cheeks full, hat rising", view(20, l, on=worn(l, (0, 0, .20, 4)))
    l = dict(up=20, nod=2, cheeks=-.10); yield "and out it comes", view(20, l, more=[(lump(3).x((0, 0, 2.25), (30, 20, 0)), ahead(20, 1.5, 1.15), 30)])
    yield "the lean: he rears up", view(20, UP, up=130, more=[rim(20, 1.35)]); yield "and hangs over the rim", view(20, HANG, on=worn(HANG, (.03, 0, .0, 8)), more=[rim(20, .62)], at=ahead(20, -.25))
    l = dict(up=44, nod=34); yield "the chain of office", view(20, l, up=130, on=worn(l, chain_=False), more=[(swing(1.05, 2.45), ahead(20, .35), 0)])
    l = dict(lift=.36); yield "the stamp: up on all his legs", view(20, l, on=worn(l, (0, 0, .06, 0)))
    l = dict(roll=172, kick=True, nod=-10)          # the 3 s in which one should hit him: seen from every side. The hat comes down last, onto his belly
    loose = gsum([ball((.052,) * 3, "goldm", 10, 7, 0).x((.42 * math.cos(q) - .18 * math.sin(2 * q), .62 * math.sin(q), .05)) for q in np.linspace(-2.2, 2.0, 24)] + [lathe([(0, 0), (.15, 0), (.17, .025), (0, .05)], "goldm", 24, .01, 1, 1).x((.30, -.72, .02))])
    for t, f in (("his pan has fallen: on his back", 20), ("the same from the side", 315), ("the same from behind", 225)): yield t, view(f, l, on=[], more=[(loose, ahead(f, 1.30), -f), (top_hat().x((0, 0, 1.72), (12, -10, 0), 1.05), ahead(f, .02), -f)])
    b = [(lathe([(0, .02), (.07, .02), (.10, .05), (.13, .04), (.13, 0), (0, 0)], "bone", 22, .01, 1, 1).x((0, 0, z), (r, r * 2, 0)), ahead(20, d, sd), 0) for z, r, d, sd in ((1.5, 40, 1.5, .5), (1.1, 70, 1.6, -.6), (2.1, 20, .9, -1.1), (.8, 50, 1.9, .1), (1.3, 10, 1.1, 1.0), (1.6, 80, 1.0, -1.0))]
    rags = [(sheet(lambda a, c, k=k: ((a - .5) * .34, (c - .5) * .24, .05 * np.sin(a * 6 + k) * c), "collar", 10, 6, .02, .9, back="collarb").x((0, 0, z), (40 * k, 25, 70 * k)), ahead(20, d, sd), 0) for k, (z, d, sd) in enumerate(((1.35, .75, 1.0), (1.75, .6, -.95), (.85, 1.1, -1.15), (.7, 1.0, 1.2)))]
    l = dict(up=22, nod=6, cheeks=.30, collar=False); yield "the diet: the collar bursts", view(20, l, on=worn(l, (0, 0, .10, 0), collar=False), more=b + rags)
    yield "from then on, without a collar", view(45, no); yield "nothing left but his things", None
if __name__ == "__main__":
    from PIL import Image
    only = sys.argv[2:]; cells = []
    for i, (t, a) in enumerate((t, a) for t, a in moves() if not only or any(o in t for o in only)):
        if a is None:
            s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + 60 * kit.SS); t_ = np.linspace(-.5, 3.6, 22)
            for g, turn in [(fallen_collar(.60), 0), (top_hat().x((.02, 0, .10), (0, 9, 0), 1.15), 30)] + [(ball((.052,) * 3, "goldm", 12, 8, 0).x((.86 * math.cos(-q), .80 * math.sin(-q), .06)), 0) for q in t_] + [(lathe([(0, 0), (.13, 0), (.14, .02), (0, .035)], "goldm", 26, .01, 1, 1).x((.86 * math.cos(-3.85), .80 * math.sin(-3.85), .03)), 0)]: s.geo(g, (0, 0), turn, shadow=0)
            w, h = kit.W * kit.SS, kit.H * kit.SS; b = -((np.arange(h) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .03)[:, None], w, 1).astype(np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.ones((h, w, 3), np.float32) * np.array((.30, .27, .31), np.float32); s.gx = s.gy = s.land_z; s.paint(cast_on_floor=.35); a = cv2.resize(np.clip(s.col, 0, 1), (kit.W, kit.H), interpolation=cv2.INTER_AREA)
        cells.append((t, a)); print(t, flush=True)
    n = 4; rows = (len(cells) + n - 1) // n; full = Image.new("RGB", (n * kit.W, rows * kit.H + 110), (77, 69, 79)); d = ImageDraw.Draw(full); f = lambda z: ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_hand.ttf"), z)
    for i, (t, a) in enumerate(cells): x, y = i % n * kit.W, i // n * kit.H; full.paste(Image.fromarray((a * 255).astype(np.uint8)), (x, y)); d.text((x + 22, y + 14), t, font=f(32), fill=(232, 216, 176))
    d.rectangle([0, rows * kit.H, n * kit.W, rows * kit.H + 110], fill=(30, 23, 30))
    for k, (t, c) in enumerate((("hat #3a3440", "#3a3440"), ("gold #e0b24a", "#e0b24a"), ("collar as the grub", "#9c8494"), ("fat #e6cfa6", "#e6cfa6"), ("veins #dba38c", "#dba38c"))): x = 24 + k * 330; y = rows * kit.H + 18; d.rectangle([x, y, x + 110, y + 70], fill=c, outline=(12, 8, 12), width=4); d.text((x + 122, y + 18), t, font=f(26), fill=(232, 216, 176))
    full.save(sys.argv[1], optimize=True)
