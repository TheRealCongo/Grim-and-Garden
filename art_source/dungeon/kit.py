"""A stand-in for the game's picture, for sketches of places that do not exist yet. Python and numpy only: no Godot, no Blender.
Rules taken from view.gd, page.gdshader, world3d/body.gdshader and art_source/final/gg.py (BETA 1.3).
Coordinates: map tiles (mx, my) as in the game; shapes are gg.py's: x = mx, y = -my, z up, one unit = one tile."""
import os, sys, math, json, struct, zlib, types, ctypes
os.environ.setdefault("OMP_NUM_THREADS", "3"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "3")
if os.name == "nt": ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)  # idle: somebody may be playing
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
cv2.setNumThreads(3)
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, "art", "dungeon")

# ---- gg.py without Blender: only its shapes are used
if "bpy" not in sys.modules:
    b = types.ModuleType("bpy"); b.types = types.SimpleNamespace(NodeSocket=type("NodeSocket", (), {})); sys.modules["bpy"] = b
    u = types.ModuleType("mathutils"); u.Matrix = list; sys.modules["mathutils"] = u
sys.path.insert(0, os.path.join(GAME, "art_source", "final")); sys.dont_write_bytecode = True
import gg
from gg import Geo, gsum, ball, lathe, tube, sheet, leaf, box, stroke, M, frame_z, xf, wob, arr
MATS = {}
def mat(name, c, c2=None, var=.5, hatch=.35, gloss=0., emit=0., edge=.45, ns=5., grad=None, stripe=None, rings=None, spots=None, hf=15., flatlit=0., tex=None, tn=.21, crack=1.):
    MATS[name] = dict(c=c, c2=c2, var=var, hatch=hatch, gloss=gloss, emit=emit, edge=edge, ns=ns, grad=grad, stripe=stripe, rings=rings, spots=spots, hf=hf, flatlit=flatlit, tex=tex, tn=tn, crack=crack)
gg.mat = mat; gg.flat = lambda name, c, cull=False, k=1.: mat(name, c, c, var=0, hatch=0, edge=0, flatlit=1., tn=0, crack=0)
mat("ink", "#1f1519", "#1f1519", var=0, hatch=0, edge=0, flatlit=1., tn=0, crack=0); mat("inkline", "#241820", "#241820", var=0, hatch=0, edge=0, flatlit=1., tn=0, crack=0)

W, H, SS = 1920, 1080, 2
SC = 1.5                                            # pixels for one unit of the 1280 x 720 screen
WIDE = 67.882
R_ = arr([1, 1, 0]) / math.sqrt(2); T_ = arr([1, -1, 0]) / math.sqrt(2)
C_ = T_ * math.cos(math.radians(30)) + arr([0, 0, 1]) * .5; U_ = arr([0, 0, 1]) * math.cos(math.radians(30)) - T_ * .5
KEY = arr([-.578, .505, .641])
KEYW = R_ * KEY[0] + U_ * KEY[1] + C_ * KEY[2]

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def lin(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4).astype(np.float32)
def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def linh(h): return lin(hexc(h)) if isinstance(h, str) else np.asarray(h, np.float32)[:3]

_r = np.random.RandomState(5)
_vol = ndimage.gaussian_filter(_r.normal(size=(96, 96, 96)).astype(np.float32), .85, mode="wrap"); _vol /= _vol.std()
def noise3(p, scale, det=2.):
    """like Blender's noise: 0..1, mostly .3 to .7"""
    out = 0; amp = 1; tot = 0
    for o in range(int(det) + 1):
        q = (p * scale * 2 ** o * 1.3 + 11.3 * o).T
        out = out + amp * ndimage.map_coordinates(_vol, q, order=1, mode="grid-wrap", prefilter=False); tot += amp ** 2; amp *= .55
    return .5 + out / math.sqrt(tot) * .125
_pic = {}
_g2 = ndimage.gaussian_filter(_r.normal(size=(512, 512)).astype(np.float32), 1.1, mode="wrap"); _g2 /= _g2.std()
def noise2(x, y):
    """like the noise in page.gdshader: 0..1, one cell a unit"""
    return np.clip(.5 + .22 * sample(_g2[..., None], np.asarray(x) * 2.2 / 512, np.asarray(y) * 2.2 / 512)[..., 0], 0, 1)

def tex(path):
    if path not in _pic: _pic[path] = np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255
    return _pic[path]
def sample(t, u, v):
    """u, v in 0..1, repeated"""
    h, w = t.shape[:2]; t = np.vstack([t, t[:1]]); t = np.hstack([t, t[:, :1]])
    s = u.shape; u = u.reshape(-1); v = v.reshape(-1); n = len(u); k = 16384; m = -(-n // k)
    U = np.zeros(m * k, np.float32); V = U.copy(); U[:n] = (u % 1) * w; V[:n] = (v % 1) * h
    o = cv2.remap(t, U.reshape(m, k), V.reshape(m, k), cv2.INTER_LINEAR); return o.reshape(m * k, -1)[:n].reshape(*s, t.shape[2] if t.ndim == 3 else 1)

class Raster:
    """which triangle a pixel shows; painted afterwards"""
    def __init__(s, w, h, right, up, back, scale, origin):
        s.w, s.h, s.r, s.u, s.b, s.k, s.o = w, h, right, up, back, scale, origin
        s.z = np.full(w * h, -1e9, np.float32); s.t = np.full(w * h, -1, np.int32); s.b1 = np.zeros(w * h, np.float32); s.b2 = s.b1.copy()
    def at(s, P): return np.stack([(P @ s.r) * s.k + s.o[0], -(P @ s.u) * s.k + s.o[1], P @ s.b], -1)
    def draw(s, V, F, first, cull=False):
        p = s.at(V); a, b, c = (p[F[:, i]] for i in range(3))
        area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])      # y down: a front face is negative
        lo = np.floor(np.minimum(np.minimum(a, b), c)[:, :2]).astype(int); hi = np.ceil(np.maximum(np.maximum(a, b), c)[:, :2]).astype(int)
        ok = (np.abs(area) > 1e-6) & (hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < s.w) & (lo[:, 1] < s.h)
        if cull: ok &= area < 0
        big = (hi - lo).max(1) + 1; ids = np.arange(len(F))
        for size, prev in ((4, 0), (8, 4), (16, 8), (40, 16), (120, 40), (5000, 120)):
            I = ids[ok & (big <= size) & (big > prev)]
            if not len(I): continue
            if size == 5000:
                for i in I:
                    x0, y0 = np.maximum(lo[i], 0); x1, y1 = min(hi[i][0], s.w - 1), min(hi[i][1], s.h - 1)
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); s._put(X.ravel()[None], Y.ravel()[None], a[i:i + 1], b[i:i + 1], c[i:i + 1], area[i:i + 1], np.array([first + i]))
                continue
            gx, gy = np.meshgrid(np.arange(size), np.arange(size)); gx = gx.ravel(); gy = gy.ravel(); step = max(1, 3000000 // (size * size))
            for k in range(0, len(I), step):
                J = I[k:k + step]; s._put(lo[J, 0:1] + gx, lo[J, 1:2] + gy, a[J], b[J], c[J], area[J], first + J)
    def _put(s, X, Y, a, b, c, area, tid):
        x = X + .5; y = Y + .5
        w1 = ((x - a[:, 0:1]) * (c[:, 1:2] - a[:, 1:2]) - (c[:, 0:1] - a[:, 0:1]) * (y - a[:, 1:2])) / area[:, None]
        w2 = ((b[:, 0:1] - a[:, 0:1]) * (y - a[:, 1:2]) - (x - a[:, 0:1]) * (b[:, 1:2] - a[:, 1:2])) / area[:, None]
        e = -1e-5; q = (w1 >= e) & (w2 >= e) & (w1 + w2 <= 1 - e) & (X >= 0) & (Y >= 0) & (X < s.w) & (Y < s.h)
        i, j = np.nonzero(q)
        if not len(i): return
        w1 = w1[i, j]; w2 = w2[i, j]; z = (a[i, 2] + w1 * (b[i, 2] - a[i, 2]) + w2 * (c[i, 2] - a[i, 2])).astype(np.float32); p = Y[i if len(Y) > 1 else 0 * i, j] * s.w + X[i if len(X) > 1 else 0 * i, j]
        o = np.lexsort((z, p)); p = p[o]; last = np.append(p[1:] != p[:-1], True); o = o[last]; p = p[last]; z = z[o]; n = z > s.z[p]
        p = p[n]; o = o[n]; s.z[p] = z[n]; s.t[p] = np.broadcast_to(tid, len(area))[i[o]]; s.b1[p] = w1[o]; s.b2[p] = w2[o]

# ---- whoever has a model in the game
_mdl = {}
class Mdl:
    def __init__(s, name):
        f = open(os.path.join(GAME, "models", name + ".mdl"), "rb"); f.read(4); a, b, c = struct.unpack("<III", f.read(12)); h = json.loads(f.read(a)); raw = zlib.decompress(f.read(b))
        d = {n: raw[int(o):int(o + l)] for n, o, l in h["arrays"]}; n = int(h["corners"])
        half = lambda k, w: np.frombuffer(d[k], np.float16).reshape(n, w).astype(np.float32)
        s.p = half("position", 3); s.uv = half("uv", 2); s.pen = half("pen", 2); s.bones = half("bones", 4)
        s.n = np.frombuffer(d["normal"], np.int8).reshape(n, 4).astype(np.float32) / 127; s.look = np.frombuffer(d["look"], np.uint8).reshape(n, 4).astype(np.float32) / 255
        ix = lambda k: np.frombuffer(d[k], np.uint32).reshape(-1, 3).astype(np.int64)
        s.faces, s.ink = ix("faces"), ix("ink"); s.head = h
        s.moves = np.frombuffer(d["moves"], np.float16).reshape(int(h["columns"]) * int(h.get("sides", 1)), int(h["bones"]), 3, 4).astype(np.float32)
        s.paint = os.path.join(GAME, "models", name + ".png")
    def posed(s, pose, k):
        an = s.head["anims"][pose]; row = int(an["start"]) + int(k) % int(an["count"]); B = s.moves[row]; w = s.bones[:, 2:3, None]
        m = B[(s.bones[:, 0] + .5).astype(int)] * w + B[(s.bones[:, 1] + .5).astype(int)] * (1 - w)
        p = np.einsum("nij,nj->ni", m[:, :, :3], s.p) + m[:, :, 3]; A = m[:, :, :3]
        co = np.stack([np.cross(A[:, :, 1], A[:, :, 2]), np.cross(A[:, :, 2], A[:, :, 0]), np.cross(A[:, :, 0], A[:, :, 1])], -1); n = np.einsum("nij,nj->ni", co, s.n[:, :3])
        n *= np.where(np.linalg.det(A) < 0, -1, 1)[:, None]; hn = np.einsum("nij,nj->ni", A, s.n[:, :3])
        un = lambda v: v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
        return p, un(n), un(hn)
def zup(v): return np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1)

class Scene:
    def __init__(s, focus, px=32, size=(34, 34)):
        """focus: the map place in the middle of the screen (where he stands)"""
        s.focus = arr(focus); s.px = px; s.size = size
        f = arr([focus[0], -focus[1], 0.]); k = WIDE * SC * SS
        s.r = Raster(W * SS, H * SS, R_, U_, C_, k, (float(W * SS / 2 - (f @ R_) * k), float(H * SS / 2 + (f @ U_) * k)))
        s.parts = []; s.V = 0; s.F = 0; s.sprites = []; s.lights = []; s.foot = np.zeros((size[1] * px, size[0] * px), np.float32); s.figs = 0
        s.solid = np.zeros((size[1] * px, size[0] * px), np.uint8); s.tall = np.zeros_like(s.solid, np.float32)
    # -- things
    def geo(s, g, at=(0, 0), turn=0, size=1., z=0., m=None, shadow=.5, fig=0):
        """a shape of gg.py's; turn in degrees, against the clock seen from above"""
        P = M((at[0], -at[1], z), (0, 0, turn), size) @ (np.eye(4) if m is None else m)
        g = g.x(m=P) if not isinstance(g, list) else gsum([a.x(m=P @ b) for a, b in g if a is not None])
        g.tc = g.tc * size if size != 1 else g.tc
        s._add(dict(v=g.v, f=g.f, n=g.normals(), tc=g.tc, st=g.st, m=g.m, kind="gg", fig=fig)); hv, hf = g.fin()
        if size != 1: hv = g.v + (hv - g.v) * min(size, 1.35)
        if len(hf): s._add(dict(v=hv, f=hf, kind="ink", fig=fig))
        if shadow: s.under(g.v, shadow)
        return g
    def _add(s, p):
        p["v"] = np.asarray(p["v"], np.float64); p["f0"], p["v0"] = s.F, s.V; s.F += len(p["f"]); s.V += len(p["v"]); s.parts.append(p); s.r.draw(p["v"], p["f"], p["f0"], cull=p["kind"] == "ink")
    def under(s, v, much, high=.25):
        """the soft dark where a thing touches the floor"""
        q = v[(v[:, 2] < high) & (v[:, 2] > -.05)][:, :2] * (s.px, -s.px)
        if len(q) < 3: return
        lay = np.zeros_like(s.foot); cv2.fillConvexPoly(lay, cv2.convexHull(q.astype(np.float32)).astype(np.int32), 1.); s.foot = np.maximum(s.foot, much * lay)
    def blob(s, at, r, much=.6):
        lay = np.zeros_like(s.foot); cv2.circle(lay, (int(at[0] * s.px), int(at[1] * s.px)), int(r * s.px), 1., -1); s.foot = np.maximum(s.foot, much * lay)
    def figure(s, ids, at, facing, pose="idle", frame=0, size=1., z=0., shadow=True, extra=None):
        """somebody with a model; facing in flat degrees: 45 looks at us, 0 to the lower right, 90 to the lower left"""
        s.figs += 1
        for i in ([ids] if isinstance(ids, str) else ids):
            d = _mdl.setdefault(i, None) or Mdl(i); _mdl[i] = d; p, n, hn = d.posed(pose, frame); G = M((at[0], -at[1], z), (0, 0, -facing), size); R = G[:3, :3] / size
            v = xf(G, zup(p)); s._add(dict(v=v, f=d.faces, n=zup(n) @ R.T, uv=d.uv, pen=d.pen, look=d.look, paint=d.paint, kind="mdl", fig=s.figs))
            s._add(dict(v=xf(G, zup(p + hn * d.n[:, 3:4] * .051 * min(1., 1.45 / size))), f=d.ink, kind="ink", fig=s.figs))
        if shadow: s.blob(at, _mdl[ids if isinstance(ids, str) else ids[0]].head["blob"] * size, .62)
    def sprite(s, name, at, size=1., flip=False, z=0., tint=(1, 1, 1), shadow=0., alpha=1.):
        """a standing picture out of art/, as the game draws it"""
        d = json.load(open(os.path.join(GAME, "art", "sprites.json")))["props"][name] if isinstance(name, str) else name
        im = tex(os.path.join(GAME, "art", d["file"]) if "file" in d else d["path"]); ax, ay = d["anchor"]
        s.sprites.append((im[:, ::-1] if flip else im, (im.shape[1] - ax if flip else ax, ay), at, size, z, tint, alpha))
        if shadow: s.blob(at, shadow, .55)
    # -- land: 1 = floor. Everything else is bank.
    def dig(s, pts, soft=0.): s.floor = getattr(s, "floor", np.zeros(s.solid.shape, np.uint8)); cv2.fillPoly(s.floor, [np.round(arr(pts) * s.px).astype(np.int32)], 1)
    def lamp(s, at, color="#86d8b0", power=.5, reach=1., lift=16): s.lights.append((at, hexc(color) * power, 256 * reach, 159 * reach, lift))

    # -- the land, one row of the screen after another
    def land(s, high=1.26, low=.41, wobble=.35, soft=.30, ground="trench", patches=(), side=None, top=None, hard=None, hard_side=None, hard_top=None, hard_high=.95, hard_size=(4.2, 1.15), torn=None, torn_where=None, marks=(), house=False, stain=(1., 1., 1.), deep=(1., .97, .76, .4, 0, 0), under=None, side_wide=6.03, side_high=1.77, light=1.):
        """ground: name of a floor of the game; patches: [(name, mask function(mx, my) -> 0..1)]; side/top: pictures for the walls;
        hard: the same shape as floor, 1 where pale earth stands on the floor"""
        px = s.px; n = s.floor.shape; yy, xx = np.mgrid[0:n[0], 0:n[1]].astype(np.float32); mx, my = (xx + .5) / px, (yy + .5) / px
        rag = (noise2(mx * 1.1, my * 1.1) - .5) + .5 * (noise2(mx * 3.1 + 7, my * 3.1) - .5)
        f = s.floor.astype(np.float32)
        if soft: f = cv2.GaussianBlur(f, (0, 0), soft * px) + rag * wobble
        fl = f > .5; far = (cv2.distanceTransform((~fl).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(fl.astype(np.uint8), cv2.DIST_L2, 5)) / px   # tiles into the bank
        d = int((high / .5773 + .15) * px / math.sqrt(2)); K = np.zeros((2 * d + 1, 2 * d + 1), np.uint8); cv2.line(K, (0, 0), (d, d), 1, max(2, px // 10))       # is there floor behind it, away from us?
        behind = cv2.dilate(fl.astype(np.uint8), K, anchor=(d, d)); hh = np.where(behind > 0, low, high).astype(np.float32)
        hh = cv2.dilate(hh, np.ones((11, 11), np.uint8))                    # the first step into a wall is as high as the wall
        if not house: hh = cv2.GaussianBlur(hh, (0, 0), .45 * px) + .16 * (noise2(mx * .9, my * .9 + 3) - .5)
        kind = np.where(fl, 0, 1).astype(np.uint8); tall = hh.copy()
        if hard is not None:
            q = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), .14 * px) + rag * .30; h2 = (q > .5) & fl; kind[h2] = 2
            near = cv2.dilate(h2.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; tall = np.where(near & (kind != 1), hard_high + .22 * (noise2(mx * 1.7 + 5, my * 1.7) - .5), tall); far2 = cv2.distanceTransform(h2.astype(np.uint8), cv2.DIST_L2, 5) / px; s.hardmask = h2
        else: far2 = None
        edge_ = 1 - f if soft else cv2.GaussianBlur(1 - f, (0, 0), 1.2)
        if hard is not None: edge_ = np.maximum(edge_, q)
        s.kindmap, s.tallmap, s.far = kind, tall, far
        i_ = ndimage.distance_transform_edt(kind == 0, return_distances=False, return_indices=True); kf = kind[i_[0], i_[1]]     # the kind of the nearest wall: the smooth edge may stand a hair outside the stepped map
        # where the walls run: how far along, and which way they face
        def run(mask):
            cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); al = np.zeros(n, np.float32); tx, ty, qx, qy = al.copy(), al.copy(), al.copy(), al.copy(); on = np.ones(n, np.uint8)
            for c in cs:
                p = c[:, 0].astype(np.float32); q = ndimage.gaussian_filter1d(p, 6, axis=0, mode="wrap"); L = np.cumsum(np.hypot(*(q - np.roll(q, 1, 0)).T)) / px
                T = np.roll(q, -2, 0) - np.roll(q, 2, 0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]; tx[c[:, 0, 1], c[:, 0, 0]], ty[c[:, 0, 1], c[:, 0, 0]] = T.T; qx[c[:, 0, 1], c[:, 0, 0]], qy[c[:, 0, 1], c[:, 0, 0]] = q.T; al[c[:, 0, 1], c[:, 0, 0]] = L; on[c[:, 0, 1], c[:, 0, 0]] = 0
            i = ndimage.distance_transform_edt(on, return_distances=False, return_indices=True); tx, ty = tx[i[0], i[1]], ty[i[0], i[1]]; a = np.stack([al[i[0], i[1]] - ((qx[i[0], i[1]] + .5) * tx + (qy[i[0], i[1]] + .5) * ty) / px, tx, ty], -1)     # and with it: a + P . tangent
            g = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), (.05 if house else .16) * px); gy, gx = np.gradient(g); l = np.hypot(gx, gy) + 1e-6; return a, -gx / l, -gy / l          # out of the solid
        solid1 = kind == 1; a1, nx1, ny1 = run(solid1)
        if house: w_ = np.abs(nx1) > np.abs(ny1); a1 = np.stack([0 * mx, np.where(w_, 0, 1), np.where(w_, -1, 0)], -1)
        if far2 is not None: a2, nx2, ny2 = run(kind == 2); along = np.where((kf == 2)[..., None], a2, a1); nx = np.where(kf == 2, nx2, nx1); ny = np.where(kf == 2, ny2, ny1)
        else: along, nx, ny = a1, nx1, ny1
        # onto the screen
        w, h = W * SS, H * SS; k = WIDE * SC * SS; up_ = math.cos(math.radians(30)); most = int(math.ceil((max(high, hard_high if hard is not None else 0) + .25) * up_ * k)) + 2; g = h + most
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) + .5, np.arange(g, dtype=np.float32) + .5)
        a = (X - s.r.o[0]) / (48 * SC * SS); b = (Y - s.r.o[1]) / (24 * SC * SS); GX, GY = (a + b) / 2, (b - a) / 2       # map place of every pixel of the floor
        rm = lambda t, how=cv2.INTER_NEAREST, edge=0: cv2.remap(t, GX * px - .5, GY * px - .5, how, borderMode=cv2.BORDER_CONSTANT, borderValue=edge)
        Tl = rm(tall.astype(np.float32), cv2.INTER_LINEAR, high); sol = rm(edge_.astype(np.float32), cv2.INTER_LINEAR, 1) > .5; Hs = np.where(sol, np.maximum(Tl, .03), 0) * up_ * k; A = np.arange(g, dtype=np.float32)[:, None] - Hs
        G = np.full((h, w), -1, np.int32); row = np.arange(h, dtype=np.float32)[:, None]; open_ = np.ones((h, w), bool)
        for j in range(most - 1, -1, -1):
            hit = open_ & (A[j:j + h] <= row + .5); G[hit] = (np.broadcast_to(np.arange(h)[:, None], (h, w)) + j)[hit]; open_ &= ~hit
        ys, xs = np.mgrid[0:h, 0:w]; G = np.where(G < 0, ys, G); take = lambda t: t[G, xs]
        solg = take(sol); topd = ys - take(A); high_here = (G - ys) / (up_ * k); Kd = take(rm(kf)); typ = np.where(~solg, 0, np.where(topd < 2.2, 2, 1)).astype(np.uint8); Kd = np.where(solg, np.where(Kd == 0, 1, Kd), 0)
        px_, py_ = take(GX), take(GY); s.gx, s.gy = px_, py_; s.typ, s.lk = typ, Kd
        s.land_z = ((px_ + py_) / math.sqrt(2) * math.cos(math.radians(30)) + high_here * .5).astype(np.float32)
        # the paints
        uv = lambda q, r: ((q - r) * 48 / 512, (q + r) * 24 / 256)
        floor_ = np.zeros((h, w, 3), np.float32); m0 = typ == 0; u, v = uv(px_[m0], py_[m0]); x0, y0 = px_[m0], py_[m0]
        gt = lambda nm: tex(nm if os.path.isabs(nm) else os.path.join(GAME, "art", "ground_%s.png" % nm))[..., :3]
        n1 = noise2(x0 * 1.3, y0 * 1.3); n2 = noise2(x0 * 5.7 + 9, y0 * 5.7); c = sample(gt(ground), u, v) * np.array(stain, np.float32)
        for nm, fn, much in patches:
            t = fn(x0, y0) + (n2 - .5) * .5 + (n1 - .5) * .35; c = mix(c, sample(gt(nm), u, v), (ss(t, .42, .56) * much)[:, None]); c *= (1 - .22 * ss(t, .34, .44) * (1 - ss(t, .44, .56)) * much)[:, None]
        grey = c @ arr([.3, .55, .15]).astype(np.float32); c = (grey[:, None] + (c - grey[:, None]) * .8) * np.array([.92, .91, .93], np.float32) * (.86 + n1 * .28)[:, None]
        if under is not None: c = under(x0, y0, c)
        foot = cv2.GaussianBlur(s.foot, (0, 0), .085 * px); fd = ndimage.map_coordinates(foot, [y0 * px - .5, x0 * px - .5], order=1)
        fr = ndimage.map_coordinates(np.where(kind > 0, 0, cv2.distanceTransform((kind == 0).astype(np.uint8), cv2.DIST_L2, 5) / px).astype(np.float32), [y0 * px - .5, x0 * px - .5], order=1)
        c *= (1 - .62 * (1 - ss(fr, 0, .42)) ** 1.6)[:, None]; floor_[m0] = c * (1 - np.clip(fd, 0, .85))[:, None]; s.col = floor_
        sx = lambda q: (nx[q] - ny[q]) / math.sqrt(2)
        cy = np.clip((py_ * px).astype(int), 0, n[0] - 1); cx = np.clip((px_ * px).astype(int), 0, n[1] - 1); outx = sx((cy, cx)); al = along[cy, cx]; al = (al[..., 0] + al[..., 1] * px_ + al[..., 2] * py_).astype(np.float32); th = np.maximum(tall[cy, cx], .05)
        for kk, sd, tp, sw, sh in ((1, side, top, side_wide, side_high), (2, hard_side, hard_top, *hard_size)):
            q = (typ == 1) & (Kd == kk)
            if q.any():
                paint = sd if sd is not None else tex(os.path.join(GAME, "art", "cliff_side.png"))[..., :3]; z = high_here[q]; tt = th[q]
                vv = (tt - z) / sh if not house else 1 - z / sh; c = sample(paint, al[q] / sw, np.clip(vv, 0.002, .998))
                if kk == 2 and torn is not None: b_ = np.clip(torn_where(px_[q], py_[q]), 0, 1).astype(np.float32); c = mix(c, sample(torn, al[q] / sw, np.clip(vv, 0.002, .998)), b_[:, None])
                for im, at_, way, up__, long_ in (marks if kk == 2 else ()):                         # something scratched into the face: picture, where, which way the wall runs, how high, how long
                    w__ = np.array(way, np.float64) / math.hypot(*way); u_ = ((px_[q] - at_[0]) * w__[0] + (py_[q] - at_[1]) * w__[1]) / long_ + .5; v_ = .5 - (z - up__) / (long_ * im.shape[0] / im.shape[1]); on = (u_ > .01) & (u_ < .99) & (v_ > .01) & (v_ < .99) & (np.hypot(px_[q] - at_[0], py_[q] - at_[1]) < long_)
                    if on.any(): t_ = sample(im, u_[on].astype(np.float32), v_[on].astype(np.float32)); c[on] = c[on] * (1 - t_[:, 3:]) + t_[:, :3] * t_[:, 3:]
                l = np.clip(.8 - outx[q] * .26, .5, 1.02) * mix(.72, 1., ss(z, 0, .30)); s.col[q] = c * l[:, None] * np.array([.90, .86, .90], np.float32) * light
            q = (typ == 2) & (Kd == kk)
            if q.any():
                paint = tp if tp is not None else tex(os.path.join(GAME, "art", "cliff_top.png"))[..., :3]; u, v = uv(px_[q], py_[q]); c = sample(paint, u, v)
                f_ = np.clip((far if kk == 1 else far2 * 0)[cy[q], cx[q]], 0, 5); l = np.interp(f_, range(6), deep).astype(np.float32); s.col[q] = c * (l * .72 * (.86 + noise2(px_[q] * 1.3, py_[q] * 1.3) * .28))[:, None] * np.array([.97, .97, 1.05], np.float32) * (light if kk == 1 else 1.25)
        # the pen
        T = typ == 2; e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); u1 = SC * SS; ink = np.array([.07, .04, .05], np.float32)
        def lay(m, much, col=ink): m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .9)[..., None] * much; s.col[:] = s.col * (1 - m) + col * m
        dep = s.land_z; jump = (np.abs(cv2.dilate(dep, e(1)) - cv2.erode(dep, e(1))) > .28)                                       # one bank in front of another
        t8 = T.astype(np.uint8); side_ = (typ == 1).astype(np.uint8); rr = max(1, int(1.15 * u1)); dark = ss(s.col.max(-1), .02, .10)[..., None]
        shift = np.zeros_like(side_); a_, b_ = int(1.6 * u1), int(4.0 * u1)
        for j in range(a_, b_): shift[:-j] |= side_[j:]
        m = (shift > 0) & T; mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.)[..., None] * .62 * dark; s.col = s.col * (1 - mm) + hexc("#b08f6c") * mm * light
        lay((cv2.dilate(t8, e(rr)) > 0) & (cv2.dilate(1 - t8, e(rr)) > 0), .9)
        f0 = (typ == 0).astype(np.uint8); lay((cv2.dilate(side_, e(rr)) > 0) & (cv2.dilate(f0, e(rr)) > 0), .72); lay(cv2.dilate(jump.astype(np.uint8), e(1)) > 0, .5)
        return s
    def decal(s, name, at, size=.8, flip=False, alpha=1., turn=0):
        """lies flat on the floor"""
        d = json.load(open(os.path.join(GAME, "art", "sprites.json")))["props"][name] if isinstance(name, str) else name; im = tex(os.path.join(GAME, "art", d["file"]))
        s._stick(im[:, ::-1] if flip else im, d["anchor"], at, size, 0, (1, 1, 1), alpha, floor=True)
    def _stick(s, im, anchor, at, size, z, tint, alpha, floor=False):
        k = .5 * size * SC * SS; w, h = int(im.shape[1] * k), int(im.shape[0] * k); pm = im.copy(); pm[..., :3] *= pm[..., 3:]; t = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); t = np.clip(t, 0, 1)
        p = s.r.at(arr([[at[0], -at[1], z]]))[0]; x0, y0 = int(p[0] - anchor[0] * k), int(p[1] - anchor[1] * k); X0, Y0 = max(x0, 0), max(y0, 0); X1, Y1 = min(x0 + w, W * SS), min(y0 + h, H * SS)
        if X1 <= X0 or Y1 <= Y0: return
        t = t[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; box_ = (slice(Y0, Y1), slice(X0, X1)); a = t[..., 3] * alpha
        if floor: a = a * (s.typ[box_] == 0)
        else:
            up = (p[1] - np.arange(Y0, Y1)[:, None]) / (WIDE * SC * SS * .866); deep = p[2] + np.maximum(up, 0) * .5 + np.minimum(up, 0) * -1.5 + .12; a = a * (deep > s.zz[box_]); q = a > .5; s.zz[box_] = np.where(q, np.maximum(deep, s.zz[box_]), s.zz[box_]); s.isfig[box_] = np.where(q, 0, s.isfig[box_])
        s.col[box_] = s.col[box_] * (1 - a[..., None]) + t[..., :3] * alpha * np.array(tint, np.float32) * (a / np.maximum(t[..., 3] * alpha, 1e-6))[..., None]

    def ring(s, at, r, inner=0., much=.34, grown=.55):
        """where a blow is going to land, as the game warns of it"""
        q = s.typ == 0; d = np.hypot(s.gx - at[0], s.gy - at[1]); red = np.array([1.02, .27, .17], np.float32); a = ((d < r) & (d > inner)) * much + ((d < inner + (r - inner) * grown) & (d > inner)) * .16; e = .030
        for k in ((r,) if not inner else (r, inner)): a = np.maximum(a, .95 * (1 - ss(np.abs(d - k), e * .7, e * 1.3)))
        a = (a * q)[..., None]; s.col = s.col * (1 - a) + red * a

    # -- everything with a shape
    def paint(s, cast_on_floor=.42):
        w, h = W * SS, H * SS; r = s.r; z = r.z.reshape(h, w); t = r.t.reshape(h, w); s.zz = np.maximum(s.land_z, z); s.isfig = np.zeros((h, w), np.int16)
        # what the light sees
        ra = np.cross(arr([0, 0, 1]), KEYW); ra /= np.linalg.norm(ra); ub = np.cross(KEYW, ra); k = WIDE * SC * 1.35; f = arr([s.focus[0], -s.focus[1], 0]); sw, sh = 3400, 3000
        sm = Raster(sw, sh, ra, ub, KEYW, k, (sw / 2 - (f @ ra) * k, sh / 2 + (f @ ub) * k))
        for p in s.parts:
            if p["kind"] != "ink" and p.get("cast", True): sm.draw(p["v"], p["f"], 0)
        smz = sm.z.reshape(sh, sw)
        def free(P, bias):
            q = sm.at(P); x, y = q[:, 0] - .5, q[:, 1] - .5; o = 0
            for dx, dy in ((-.8, -.3), (.3, -.8), (.8, .3), (-.3, .8)):
                a = smz[np.clip(np.round(y + dy).astype(int), 0, sh - 1), np.clip(np.round(x + dx).astype(int), 0, sw - 1)]; o = o + (a - q[:, 2] < bias)
            return (o / 4).astype(np.float32)
        def place(yy, xx, zz):
            a = (xx + .5 - r.o[0]) / r.k; b = -(yy + .5 - r.o[1]) / r.k; return a[:, None] * R_ + b[:, None] * U_ + zz[:, None] * C_
        fl = s.typ == 0
        if cast_on_floor:
            yy, xx = np.nonzero(fl); P = place(yy, xx, s.land_z[fl]); m = np.zeros((h, w), np.float32); m[fl] = 1 - free(P, .06); m = cv2.GaussianBlur(m, (0, 0), 3.2 * SS); s.col[fl] *= (1 - cast_on_floor * m[fl])[:, None]
            q = (s.typ > 0); yy, xx = np.nonzero(q); m = np.zeros((h, w), np.float32); m[q] = 1 - free(place(yy, xx, s.land_z[q]), .06); m = cv2.GaussianBlur(m, (0, 0), 2.2 * SS); s.col[q] *= (1 - .5 * m[q])[:, None]
        see = (t >= 0) & (z > s.land_z)
        for p in s.parts:
            q = see & (t >= p["f0"]) & (t < p["f0"] + len(p["f"]))
            if not q.any(): continue
            yy, xx = np.nonzero(q); s.isfig[q] = p["fig"]
            if p["kind"] == "ink": s.col[q] = srgb(np.array([.0137, .0070, .0110])); continue
            F = p["f"][t[q] - p["f0"]]; b1 = r.b1.reshape(h, w)[q][:, None]; b2 = r.b2.reshape(h, w)[q][:, None]; at = lambda v: (v[F[:, 0]] * (1 - b1 - b2) + v[F[:, 1]] * b1 + v[F[:, 2]] * b2).astype(np.float32)
            N = at(p["n"]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; nz = N @ C_; N = np.where((nz < (-.3 if p["kind"] == "mdl" else 0))[:, None], -N, N); nz = N @ C_; P = place(yy, xx, z[q]); lit = free(P + N * .012, .035) if p.get("casts", True) else 1.
            nl = np.maximum(N @ KEYW, 0) * lit
            if p["kind"] == "gg":
                mi = np.array(p["m"], dtype=object)[t[q] - p["f0"]]; out = np.zeros((len(yy), 3), np.float32); tc = at(p["tc"]); st = at(p["st"])
                for name in set(mi): j = mi == name; out[j] = s._mat(MATS[name], tc[j], st[j], N[j], nz[j], nl[j], lit[j] if np.ndim(lit) else 1.)
                s.col[q] = srgb(out)
            else:
                pt = sample(tex(p["paint"]), *(at(p["uv"]).T)); base = lin(pt[:, :3]); L = nl + pt[:, 3] - .75; look = at(p["look"]); pen = at(p["pen"]); own = np.clip(look[:, 3] * 2 - 1, 0, 1); even = np.where(look[:, 3] <= .502, np.clip(look[:, 3] * 2, 0, 1), 0)
                sh_ = s._bands(L); c = base * mix(sh_, 1., even[:, None]); cr = (look[:, 0] >= .499).astype(np.float32); much = (look[:, 0] - cr * .5) / .49
                stroke_ = lambda a, lo, hi: 1 - ss(np.abs(a % 1 - .5), lo, hi)
                li = np.maximum(stroke_(pen[:, 0], .07, .16) * (1 - ss(L, .20, .42)), cr * stroke_(pen[:, 1], .05, .14) * (1 - ss(L, .10, .26))); c = mix(c, np.array([.012, .006, .012]), (li * much)[:, None])
                c = c * mix(1, np.array([.35, .26, .36]), (ss(1 - np.maximum(nz, 0), .5, .97) * look[:, 2])[:, None]); hv = R_ * -.319 + U_ * .279 + C_ * .906
                c = mix(c, np.array([1, .93, .75]), (ss(N @ hv, .945, .990) * .65 * lit * look[:, 1])[:, None]); s.col[q] = srgb(mix(c, base * 1.5, own[:, None]))
        # a pale line just inside the ink along every upper edge of whoever lives (view.gdshader)
        g = s.isfig > 0; a, b = int(1.5 * SC * SS / 1.5), int(2.8 * SC * SS / 1.5); sh = lambda k: np.vstack([np.zeros((k, w), bool), (s.isfig[k:] == s.isfig[:-k]) & g[k:]])
        m = cv2.GaussianBlur((sh(a) & ~sh(b)).astype(np.float32), (0, 0), .8)[..., None] * .28 * g[..., None]; s.col = mix(s.col, np.array([.93, .90, .84], np.float32), m)
        for im, an, at, size, zz, tint, alpha in sorted(s.sprites, key=lambda q: q[2][0] + q[2][1]): s._stick(im, an, at, size, zz, tint, alpha)
        return s
    @staticmethod
    def _bands(L):
        L = L[:, None]; t = mix(np.array([.48, .40, .58]), np.array([.78, .72, .82]), ss(L, .03, .17)); t = mix(t, np.array([1.04, 1.02, .98]), ss(L, .44, .60)); return mix(t, np.array([1.28, 1.24, 1.12]), ss(L, .84, .96))
    @staticmethod
    def _base(m, tc, st):
        """the paint of mat() in gg.py without any light, and how uneven the light falls on it"""
        tone = lambda h: linh(gg.tone(h, m["tn"]) if isinstance(h, str) else h)
        c = tone(m["c"]); c2 = tone(m["c2"]) if m["c2"] else c * np.array([.62, .52, .62], np.float32); ns = m["ns"]; col = lambda q: np.asarray(q, np.float32)
        n1 = noise3(tc, ns, 3); n2 = noise3(tc, ns * 4.6, 2); a1, a2 = n1 - .5, n2 - .5; f = ss(n1, .36, .68)[:, None]; base = mix(c, c2, np.clip(f * m["var"] * 1.5, 0, 1))
        if m["tex"] is not None: base = lin(sample(m["tex"], st[:, 0], st[:, 1])[:, :3])
        if m["grad"]: gc = tone(m["grad"][0]); z0, z1 = m["grad"][1:]; z = tc[:, 2] + a2 * abs(z1 - z0) * .8; g = ss(z, z0, z1) if z1 > z0 else 1 - ss(z, z1, z0); base = mix(base, mix(gc, gc * .65, f * .5), g[:, None])
        if m["spots"]: base = mix(base, tone(m["spots"][0]), ss(noise3(tc, m["spots"][1], 1), m["spots"][2], m["spots"][2] + .04)[:, None])
        for prm, ax in ((m["stripe"], 0), (m["rings"], 1)):
            if prm: fr = np.abs((st[:, ax] * prm[0]) % 1 - .5); base = mix(base, tone(prm[2]), (1 - ss(fr, prm[1] * .35, prm[1] * .65 + 1e-4))[:, None])
        base = mix(base, base * col([1.6, 1.55, 1.45]), (ss(noise3(tc, 46., 1), .5, .72) * .22)[:, None])
        if m["hatch"] and m["tex"] is None:
            base = mix(base, base * col([.62, .56, .54]), (ss(noise3(tc, 3.7, 3), .56, .66) * .34)[:, None])
            if m["crack"]: base = mix(base, col([.030, .017, .024]), ((1 - ss(np.abs(noise3(tc, 2.6, 3) - .5), .002, .009)) * ss(noise3(tc, 1.9, 1), .47, .56) * .62 * m["crack"])[:, None])
        return base, n1, n2
    @staticmethod
    def _mat(m, tc, st, N, nz, nl, lit):
        """mat() of gg.py, pixel by pixel"""
        base, n1, n2 = Scene._base(m, tc, st); col = lambda q: np.asarray(q, np.float32); L = nl + (n2 - .5) * .30 + (n1 - .5) * .16; c = base * mix(Scene._bands(L), 1., m["flatlit"]); hf = m["hf"]; hatch = min(m["hatch"] * 1.2, .5)
        w = tc @ col([.75, .6, .8]) + .10 * n1; k = (1 - ss(np.abs((w * hf) % 1 - .5), .07, .16)) * (1 - ss(L, .20, .42)); w2 = tc @ col([-.72, .62, .62]) + .07 * n2
        k = np.maximum(k, (1 - ss(np.abs((w2 * hf * 1.1) % 1 - .5), .05, .14)) * (1 - ss(L, .10, .26))); c = mix(c, col([.012, .006, .012]), (k * hatch)[:, None])
        c = c * mix(1, col([.35, .26, .36]), (ss(1 - np.clip(nz, 0, 1), .5, .97) * m["edge"])[:, None])
        if m["gloss"]: hv = R_ * -.319 + U_ * .279 + C_ * .906; c = mix(c, col([1, .93, .75]), (ss(N @ hv, .945, .990) * .65 * lit * min(m["gloss"] * 1.4, 1))[:, None])
        return mix(c, base * 1.5, m["emit"])

    # -- light and paper
    def finish(s, ambient=(.5, .48, .58), lantern=("#f2d9b0", .86, 1.), hue=None, fog=.42, seed=0, glow=()):
        s.flat = cv2.resize(np.clip(s.col, 0, 2), (W, H), interpolation=cv2.INTER_AREA); X, Y = np.meshgrid((np.arange(W) + .5) / SC, (np.arange(H) + .5) / SC)
        light = np.ones((H, W, 3), np.float32) * np.array(ambient, np.float32)
        def add(at, col, rx, ry, lift):
            p = s.r.at(arr([[at[0], -at[1], 0]]))[0] / SS / SC; d = np.hypot((X - p[0]) / rx, (Y - p[1] + lift) / ry); light[:] += np.clip(1 - d, 0, 1)[..., None].astype(np.float32) * col
        if lantern: add(s.focus, hexc(lantern[0]) * lantern[1], 666 * lantern[2], 413 * lantern[2], 28)
        for a in s.lights: add(*a)
        c = s.flat * light; c = page(c, fog, seed); s.picture = c; return c

def page(c, fog_much=.42, seed=0):
    g = SC; X, Y = np.meshgrid((np.arange(W) + .5) / g, (np.arange(H) + .5) / g); X = X + seed * 531.; dot = lambda c: c @ np.array([.3, .55, .15], np.float32); L = dot(c); N = lambda d, o=0: noise2(X / d * 32 + o, Y / d * 32 + o * 1.7)
    warm = ss(c[..., 0] - np.maximum(c[..., 1] * .8, c[..., 2]), .16, .46); c = mix(L[..., None], c, mix(.76, 1., warm)[..., None]); c = c * mix(np.array([1.02, 1., 1.16]), np.array([1.12, 1.07, .94]), ss(L, .04, .5)[..., None]); c = mix(c, c * c * 2.1, .14)
    px, py = X + (N(420, 3) - .5) * 5, Y + (N(420, 9) - .5) * 5; one = ss(np.sin((px + py * .8) * .95), .55, .95); two = ss(np.sin((px * .9 - py) * .9), .6, .95); gaps = N(170, 5)
    c = c * (1 - one * .28 * (1 - ss(L, .07, .24)) * ss(gaps, .35, .6))[..., None]; c = c * (1 - two * .26 * (1 - ss(L, .03, .13)) * (1 - ss(gaps, .4, .62)))[..., None]
    f = noise2(X / 5200 * 32 + 1.3, Y / 2400 * 32 + .4) * noise2(X / 3300 * 32 + 2.2, Y / 1500 * 32 + 3.1); c = c + np.array([.30, .33, .40]) * (ss(f, .16, .55) * fog_much * (1 - ss(L, .2, .7)))[..., None]
    c = c * (.95 + N(60, 1) * .1)[..., None]; far = np.hypot((X - seed * 531.) / 1280 - .5, (Y / 720 - .5) * .92); edge = far * 1.42 + (N(260, 7) - .5) * .24 + one * .03
    return np.clip(c * (1 - ss(edge, .72, 1.12) * .9)[..., None], 0, 1).astype(np.float32)

def spot(focus, sx, sy):
    """a place on the map from one on the screen, in units of 1280 x 720 from the middle"""
    return (focus[0] + (sx / 48 + sy / 24) / 2, focus[1] + (sy / 24 - sx / 48) / 2)
