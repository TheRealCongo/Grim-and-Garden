"""Makes a model of the game out of a figure that is drawn here: a list of parts and where each is in every frame.
    A part is stiff (a place for every frame) or soft (the places of all its corners in every frame). For soft ones the fewest bones are sought that follow it.
    A bone may stretch and squash. Every corner hangs on two at most. In a frame without a place the part is not there.
No Blender. The file is the one that art_source/models/export.py writes and world3d/model.gd reads."""
from kit import *
Y = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])          # what is up here is y in the game
un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def normals(v, f):
    n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(3): np.add.at(n, f[:, i], c)
    return un(n)
class Part:
    """g: its shape at rest. at: [4x4 or None] for every frame. soft: [corners or None] for every frame. paint is laid out from g, or (uv, pen, look, ink) come with it. bones: ([[4x4 for every frame] for every bone], share of the first of two)"""
    def __init__(s, name, g, at=None, soft=None, ink=1., tol=.006, most=16, like=None, bones=None): s.bones = bones; s.name, s.g, s.at, s.soft, s.ink, s.tol, s.most, s.like = name, g, at, soft, ink, tol, most, like

def fit(p, n, X, N, tol, most):
    """p, n: corners and normals at rest; X, N: the same in every frame -> which two bones, their shares, the bones, how far 99 of 100 corners miss"""
    h = .04; F, m = len(X), len(p); few = np.unique(np.linspace(0, F - 1, min(F, 48)).astype(int)); sub = np.arange(m)[::max(1, m // 1500)]
    H = lambda q: np.hstack([q, np.ones((len(q), 1))]); P0, P1 = H(p), H(p + n * h); XX = X.astype(np.float64); X1 = XX + N * h; G = lambda i: (np.concatenate([P0[i], P1[i]]), lambda fr: np.concatenate([XX[fr][:, i], X1[fr][:, i]], 1))
    def solve(W, i, fr, prior=None):
        A, B = G(i); w = np.concatenate([W, W]); K = W.shape[1]; D = (w[:, :, None] * A[:, None, :]).reshape(len(A), -1); L = D.T @ D; b = np.einsum("nk,fnc->fkc", D, B(fr)); lam = 1e-4 * len(A) / K
        if prior is not None: b = b + lam * np.tile(prior.transpose(0, 2, 1), (1, K, 1)); L = L + lam * np.eye(4 * K)
        else: L = L + 1e-9 * np.eye(4 * K)
        return np.linalg.solve(L, b).reshape(len(b), K, 4, 3).transpose(1, 0, 3, 2)                  # bone, frame, 3, 4
    def two(T, i, fr):
        P = np.einsum("kfab,nb->kfna", T, P0[i]); Q = XX[fr][:, i]; K = len(T); best = np.full(len(i), np.inf); a = np.zeros(len(i), int); b = a.copy(); t_ = np.ones(len(i))
        for j in range(K):
            for k in range(j + 1, K):
                e = P[j] - P[k]; y = Q - P[k]; t = np.clip((e * y).sum((0, 2)) / np.maximum((e * e).sum((0, 2)), 1e-12), 0, 1); er = ((y - t[None, :, None] * e) ** 2).sum((0, 2)); q = er < best; best[q] = er[q]; a[q], b[q], t_[q] = j, k, t[q]
        sw = t_ < .5; a, b = np.where(sw, b, a), np.where(sw, a, b); return a, b, np.where(sw, 1 - t_, t_)
    whole = np.arange(m); one = np.ones((m, 1)); all_ = np.arange(F); T1 = solve(one, whole, all_); miss = lambda a, b, t, T: np.percentile(np.sqrt((((np.stack([np.einsum("fab,nb->fna", T[k], P0) for k in range(len(T))])[a, :, whole] * t[:, None, None] + np.stack([np.einsum("fab,nb->fna", T[k], P0) for k in range(len(T))])[b, :, whole] * (1 - t)[:, None, None]) - XX.transpose(1, 0, 2)) ** 2).sum(-1).max(1)), 99)
    zero = np.zeros(m, int); got = (zero, zero, np.ones(m), T1); far = miss(*got)
    if far <= tol: return (*got, far)
    d = XX[few][:, sub].transpose(1, 0, 2).reshape(len(sub), -1)
    for K in (2, 3, 4, 6, 8, 12, 16, 24):
        if K > most or K > m // 6: break
        c = [int(np.argmax(((d - d.mean(0)) ** 2).sum(1)))]
        for _ in range(K - 1): c.append(int(np.argmax(np.min([((d - d[i]) ** 2).sum(1) for i in c], 0))))
        W = np.eye(K)[np.argmin([((d - d[i]) ** 2).sum(1) for i in c], 0)]
        for _ in range(12): T = solve(W, sub, few, T1[0][few]); a, b, t = two(T, sub, few); W = np.zeros((len(sub), K)); W[np.arange(len(sub)), b] += 1 - t; W[np.arange(len(sub)), a] += t
        T = solve(W, sub, few, T1[0][few]); a, b, t = two(T, whole, few); W = np.zeros((m, K)); W[whole, b] += 1 - t; W[whole, a] += t; T = solve(W, whole, all_, T1[0]); now = miss(a, b, t, T)
        if now < far * .92: got, far = (a, b, t, T), now
        if far <= tol: break
    return (*got, far)

def loose(f, n):
    """number of the piece every corner belongs to"""
    q = np.arange(n)
    while True:
        low = q[f].min(1); k = q.copy()
        for i in range(3): np.minimum.at(k, f[:, i], low)
        k = k[k]
        if (k == q).all(): return q
        q = k
def laid(shapes, wide, fine, top=0):
    """lays every piece of every shape flat, by its own way round and along, and paints it. -> [(corner, uv in pixels, material, faces)] for each shape, the paint from `top` down"""
    todo = []; out = []
    for s, g in enumerate(shapes):
        q = loose(g.f, len(g.v)); mats = np.array(g.m, dtype=object); out.append([])
        for c in np.unique(q[g.f[:, 0]]):
            for m in dict.fromkeys(mats[q[g.f[:, 0]] == c]):
                f = g.f[(q[g.f[:, 0]] == c) & (mats == m)]; st = g.st[f].copy(); on = np.unique(f)          # face, corner, 2
                for ax in (0,):          # only the way round ever closes
                    if g.st[on, ax].max() < 1 - 1e-6 and np.ptp(g.st[on, ax]) > .5: turn = np.ptp(st[:, :, ax], axis=1) > .5; st[turn, :, ax] = np.where(st[turn, :, ax] < .5, st[turn, :, ax] + 1, st[turn, :, ax])          # once round: the last strip ends beyond the first
                key = np.column_stack([f.reshape(-1), np.round(st.reshape(-1, 2) * 1e5)]); _, first, ix = np.unique(key, axis=0, return_index=True, return_inverse=True); src = f.reshape(-1)[first]; uv = st.reshape(-1, 2)[first]; ix = ix.reshape(-1, 3)
                e1, e2 = g.v[f[:, 1]] - g.v[f[:, 0]], g.v[f[:, 2]] - g.v[f[:, 0]]; d1, d2 = st[:, 1] - st[:, 0], st[:, 2] - st[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; ok = np.abs(det) > 1e-9; long = [.02, .02]
                if ok.any(): u_ = (e1[ok] * d2[ok, 1:] - e2[ok] * d1[ok, 1:]) / det[ok, None]; v_ = (e2[ok] * d1[ok, :1] - e1[ok] * d2[ok, :1]) / det[ok, None]; long = [np.percentile(np.linalg.norm(x, axis=1), 70) * np.ptp(uv[:, i]) for i, x in enumerate((u_, v_))]
                lo = uv.min(0); size = np.clip(np.round(arr(long) * fine), 5, wide // 2 - 8).astype(int); todo.append([s, src, uv, lo, np.maximum(np.ptp(uv, axis=0), 1e-6), size, m, ix])
    x = y = 4; row = 0
    for t in sorted(todo, key=lambda t: -t[5][1]):
        if x + t[5][0] + 4 > wide: x, y, row = 4, y + row + 7, 0
        t.append((x, y)); x += t[5][0] + 7; row = max(row, t[5][1])
    high = int(math.ceil((y + row + 5) / 64) * 64); r = Raster(wide, high, arr([1, 0, 0]), arr([0, -1, 0]), arr([0, 0, 1]), 1., (0., 0.)); V, F, TC, ST, MI, o = [], [], [], [], [], 0
    for s, src, uv, lo, span, size, m, ix, at in todo:
        px = (uv - lo) / span * size + at; r_ = np.hstack([px, np.zeros((len(px), 1))]); V.append(r_); F.append(ix + o); TC.append(shapes[s].tc[src]); ST.append(uv); MI += [m] * len(ix); o += len(px); out[s].append((src, px + (0, top), m, ix))
    V, F, TC, ST = (np.concatenate(q) for q in (V, F, TC, ST)); MI = np.array(MI, dtype=object); r.draw(V, F, 0); hit = r.t >= 0; t = r.t[hit]; b1, b2 = r.b1[hit][:, None], r.b2[hit][:, None]; at = lambda a: (a[F[t, 0]] * (1 - b1 - b2) + a[F[t, 1]] * b1 + a[F[t, 2]] * b2).astype(np.float32); tc, st = at(TC), at(ST); col = np.zeros((len(t), 4), np.float32)
    for m in set(MI[t]): j = MI[t] == m; base, n1, n2 = Scene._base(MATS[m], tc[j], st[j]); col[j, :3] = srgb(base); col[j, 3] = np.clip(.75 + (n2 - .5) * .30 + (n1 - .5) * .16, .04, 1)
    full = np.zeros((wide * high, 4), np.float32); full[hit] = col; near = ndimage.distance_transform_edt(~hit.reshape(high, wide), return_distances=False, return_indices=True); return out, full.reshape(high, wide, 4)[near[0], near[1]]

def spans(P, M_, B0, B1, w, wide):
    """how far it reaches in every frame, seen from 16 sides, for us and for the light: the sum of export.py"""
    R, U, D = gg.RIGHT, gg.CUP, gg.CDIR; K = -R * .80 + gg.TOWARD * .42 + arr([0, 0, 1]) * 1.05; K /= np.linalg.norm(K); A = np.cross([0, 0, 1.], K); A /= np.linalg.norm(A); axes = np.stack([R, U, A, np.cross(K, A)]); H = np.hstack([P, np.ones((len(P), 1))]); far = np.zeros((len(M_), 16, 8)); w = w[:, None]
    for f, m in enumerate(M_):
        q = np.einsum("nab,nb->na", m[B0], H) * w + np.einsum("nab,nb->na", m[B1], H) * (1 - w)
        for k in range(16): e = q @ (axes @ gg.rotm(0, 0, -22.5 * k)).T; far[f, k] = np.stack([(wide - e).max(0), (e + wide).max(0)], 1).reshape(-1)[[0, 1, 3, 2, 4, 5, 7, 6]]
    far = np.maximum(far, 0); most = float(far.max()); return np.ceil(far / most * 255).astype(np.uint8), round(most, 4)

IMPORT = "[remap]\n\nimporter=\"texture\"\ntype=\"CompressedTexture2D\"\n\n[params]\n\ncompress/mode=1\ncompress/lossy_quality=0.85\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n"
def write(name, parts, anims, blob, paint=None, fine=200, hands=None):
    """anims: [(name, frames, frames a second)]. paint: a picture 1024 wide for the parts that bring their own uv (in shares of it); everything else is painted below it. hands: {move: [(where a sleeve ends, which way it opens) for every frame]}, for the game to hang something there"""
    F = sum(n for _, n, _ in anims); top = 0 if paint is None else paint.shape[0]; new = [p for p in parts if isinstance(p.g, Geo) and p.like is None]; flat, below = laid([p.g for p in new], 1024, fine, top); sheet_ = below if paint is None else np.vstack([paint, below]); high = len(sheet_)
    Image.fromarray((np.clip(sheet_, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(GAME, "models", name + ".png"), optimize=True)
    where = {id(p): q for p, q in zip(new, flat)}; bones = [None]; A = dict(p=[], n=[], uv=[], pen=[], look=[], b=[], ink=[]); faces = []; inked = []; o = 0; said = []
    bones = []; hidden = np.zeros((3, 4))
    for p in parts:
        g = p.g; base = len(bones)
        if isinstance(g, Geo): rest, norm, f0 = g.v, g.normals(), g.f; hv, _ = g.fin(); line = np.linalg.norm(hv - g.v, axis=1) * p.ink
        else: rest, norm, f0, line = g["v"], g["n"], g["f"], g["ink"]
        n0 = len(rest)
        if p.at is not None: bones.append([hidden if m is None else m[:3] for m in p.at]); a = b = np.zeros(n0, int); t = np.ones(n0); miss = 0
        elif p.bones is not None:
            for q in p.bones[0]: bones.append([m[:3] for m in q])
            t = p.bones[1]; a = np.where(t < .5, 1, 0); b = 1 - a; t = np.maximum(t, 1 - t)
        else:
            there = [i for i, x in enumerate(p.soft) if x is not None]; X = np.stack([p.soft[i][0] if isinstance(p.soft[i], tuple) else p.soft[i] for i in there]); N = np.stack([p.soft[i][1] if isinstance(p.soft[i], tuple) else normals(p.soft[i], f0) for i in there])
            a, b, t, T, miss = fit(rest, norm, X, N, p.tol, p.most)
            for k in range(len(T)): row = [hidden] * F; [row.__setitem__(i, T[k][j]) for j, i in enumerate(there)]; bones.append(row)
            said.append((p.name, len(T), round(float(miss), 4)))
        def add(src, uv, pen, look, f):
            nonlocal o
            A["p"].append(rest[src]); A["n"].append(norm[src]); A["uv"].append(uv); A["pen"].append(pen); A["look"].append(look); A["b"].append(np.stack([a[src] + base, b[src] + base, t[src]], 1)); A["ink"].append(line[src]); faces.append(f + o); inked.append((line[src][f] > 1e-5).any(1)); o += len(src)
        if isinstance(g, Geo):
            for src, px, m, f in where[id(p if p.like is None else p.like)]:
                q = MATS[m]; tc = g.tc[src]; look = np.clip([.5 + .49 * min(q["hatch"] * 1.2, .5) if q["hatch"] else 0, min(q["gloss"] * 1.4, 1), q["edge"], .5 + .5 * q["emit"] if q["emit"] else .5 * q["flatlit"]], 0, 1); add(src, px / (1024, high), np.stack([(tc @ [.75, .6, .8]) * q["hf"], (tc @ [-.72, .62, .62]) * q["hf"] * 1.1], 1), np.tile(look, (len(src), 1)), f)
        else: add(np.arange(n0), g["uv"] * (1, top / high), g["pen"], g["look"], f0)
    A = {k: np.concatenate(v) for k, v in A.items()}; faces = np.concatenate(faces); inked = np.concatenate(inked); M_ = np.stack([np.stack(b) for b in bones], 1); _, one, same = np.unique(np.round(M_, 4).transpose(1, 0, 2, 3).reshape(len(bones), -1), axis=0, return_index=True, return_inverse=True); same = same.reshape(-1); M_ = M_[:, one]; B = same[A["b"][:, :2].astype(int)]; w = A["b"][:, 2]
    full = np.zeros((*M_.shape[:2], 4, 4)); full[:, :, :3] = M_; full[:, :, 3, 3] = 1; inside = (Y @ full @ Y.T)[:, :, :3]; far, most = spans(A["p"], M_, B[:, 0], B[:, 1], w, (A["ink"] * .85 + .01)[:, None]); turned = faces[:, ::-1]
    arrays = dict(position=xf(Y, A["p"]).astype(np.float16), uv=A["uv"].astype(np.float16), pen=A["pen"].astype(np.float16), normal=np.hstack([np.round(xf(Y, A["n"]) * 127), np.round(np.clip(A["ink"] / .06, 0, 1) * 127)[:, None]]).astype(np.int8), bones=np.column_stack([B, w, 0 * w]).astype(np.float16), look=np.round(A["look"] * 255).astype(np.uint8), faces=turned.astype(np.int32), moves=inside.astype(np.float16), spans=far, ink=turned[inked].astype(np.int32), cast=turned.astype(np.int32))
    head = dict(name=name, columns=F, sides=1, bones=len(one), anims={}, blob=blob, tall=round(float(A["p"][:, 2].max()), 3), wide=round(float(np.abs(A["p"][:, :2]).max()), 3), paint=1024, corners=o, span=most, upto=dict(faces=o, ink=o, cast=o), arrays=[]); head.update({} if hands is None else dict(hands={n: [[round(float(x), 4) for v in both for x in Y[:3, :3] @ v] for both in q] for n, q in hands.items()})); c = 0
    for n, many, fps in anims: head["anims"][n] = dict(start=c, count=many, fps=fps); c += many
    body = b""
    for n, x in arrays.items(): head["arrays"].append([n, len(body), x.nbytes]); body += x.tobytes()
    h = json.dumps(head).encode(); z = zlib.compress(body, 9); path = os.path.join(GAME, "models", name + ".mdl"); open(path, "wb").write(struct.pack("<4sIII", b"GGM1", len(h), len(z), len(body)) + h + z)
    if not os.path.exists(path[:-4] + ".png.import"): open(path[:-4] + ".png.import", "w", newline="\n").write(IMPORT)
    print(name, dict(corners=o, faces=len(faces), bones=len(one), frames=F, reaches=most, paint=high, mdl=os.path.getsize(path), png=os.path.getsize(path[:-4] + ".png")), "\n  bones for", *said, flush=True)

def keys(t, *k):
    """k: (time, {what: how much}) -> everything at time t, softly from one to the next. What a key leaves out is 0 there, or what it was if it is no number"""
    names = dict.fromkeys(n for _, d in k for n in d); out = {}
    for n in names:
        q = [(a, d.get(n, 0)) for a, d in k]; i = max(0, min(len(q) - 2, sum(t >= a for a, _ in q) - 1)); (a, x), (b, y_) = q[i], q[i + 1]; s = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1)); s = s * s * (3 - 2 * s); out[n] = (1 - s) * np.asarray(x, float) + s * np.asarray(y_, float); out[n] = float(out[n]) if out[n].ndim == 0 else out[n]
    return out
def look(name, cells, size, png, up=90, n=6, w=420, h=400):
    """what is in the file now: [(move, frame, facing)] on one picture, as kit.py paints it"""
    from PIL import ImageDraw, ImageFont
    keep = kit_size(w, h); kit_mdl().pop(name, None); full = Image.new("RGB", (n * w, -(-len(cells) // n) * h)); d = ImageDraw.Draw(full); f = ImageFont.truetype(os.path.join(GAME, "ui", "fonts", "grim_hand.ttf"), 24)
    for i, (a, k, facing) in enumerate(cells):
        s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + up * SS); s.figure(name, (0, 0), facing, a, k, size=size, shadow=False); b = -((np.arange(h * SS) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .03)[:, None], w * SS, 1).astype(np.float32); s.typ = np.zeros((h * SS, w * SS), np.uint8); s.col = np.ones((h * SS, w * SS, 3), np.float32) * np.array((.30, .27, .31), np.float32); s.gx = s.gy = s.land_z; s.paint(cast_on_floor=.35)
        full.paste(Image.fromarray((cv2.resize(np.clip(s.col, 0, 1), (w, h), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)), (i % n * w, i // n * h)); d.text((i % n * w + 12, i // n * h + 8), "%s %d" % (a, k), font=f, fill=(232, 216, 176))
    full.save(png); kit_size(*keep)
def kit_mdl(): import kit; return kit._mdl
def kit_size(w, h):
    import kit
    old = kit.W, kit.H; kit.W, kit.H = w, h; return old
