"""Turns the models of art_source/final into what the game draws: a mesh with bones, the moves as matrices, and a paint without light.
    blender -b --factory-startup -t 4 -P export.py -- <script> [names] [detail]
      turnip                     a character: every move of its script, as many frames as its sheet had
      undertaker
      count                      a character whose body has bones that stretch, see firm.py; count:inhale only that move
      wear:hat,scythe            pieces of the wardrobe, which move with him
      wear:hedgehog,quill_1      the growths of 1.3 too (wardrobe5.py), which become models/grow_<name>
      scenery:tree_litter0,rock  things that only stand there; also props:, tiles:, relics:
Writes models/<name>.mdl and models/<name>.png. Nothing is rendered. detail: 1 as in the script, .6 with 6 of 10 segments."""
import sys, os, time, json, struct, zlib, importlib, inspect
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "2"; sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(os.path.dirname(HERE)); OUT = os.environ.get("GG_MODELS", os.path.join(GAME, "models")); FINAL = os.path.join(GAME, "art_source", "final")
A = sys.argv[sys.argv.index("--")+1:]; what, _, names = A[0].partition(":"); names = names.split(",") if names else []; DETAIL = float(A[1]) if len(A) > 1 else .6; SIZE = int(A[2]) if len(A) > 2 else 0
sys.argv = ["blender", "--", "none"]; sys.path[:0] = [FINAL, HERE]; os.makedirs(OUT, exist_ok=True)
import bpy, gg, firm
gg.manifest = gg.contact = lambda *a, **k: None

def fewer(n, least): return max(least, int(round(n*DETAIL)))
def cut(fn, **least):
    sg = inspect.signature(fn)
    def f(*a, **k):
        b = sg.bind(*a, **k); b.apply_defaults()
        for x, l in least.items(): b.arguments[x] = min(b.arguments[x], fewer(b.arguments[x], l))
        return fn(*b.args, **b.kwargs)
    return f
if DETAIL != 1:
    _sheet, _leaf = gg.sheet, cut(gg.leaf, nu=5, nv=3)
    def leaf(*a, **k):          # its jagged edge is as long as nu: thinned here, and not once more in sheet()
        keep, gg.sheet = gg.sheet, _sheet
        try: return _leaf(*a, **k)
        finally: gg.sheet = keep
    gg.leaf = leaf; gg.ball = cut(gg.ball, seg=7, rings=5); gg.lathe = cut(gg.lathe, seg=9, sm=1); gg.tube = cut(gg.tube, seg=5, sm=2); gg.sheet = cut(gg.sheet, nu=4, nv=3); gg.box = cut(gg.box, n=2)

# ---- materials: the paint alone goes into the picture; what light and pen do with it is for the game's shader, a few numbers per corner
PARAM = {}
_mat, _flat = gg.mat, gg.flat; _sg = inspect.signature(_mat)
def mat(name, *a, **k):
    b = _sg.bind(name, *a, **k); b.apply_defaults(); q = b.arguments; sp = gg.SP[0]; hatch = q["hatch"]
    PARAM[name] = dict(hatch=min(hatch*1.2, .5) if sp else hatch, cross=1. if sp else 0., gloss=q["gloss"], edge=q["edge"], flatlit=q["flatlit"], emit=q["emit"], hf=q["hf"], ns=q["ns"])
    q["gloss"] = q["edge"] = q["emit"] = 0.; q["flatlit"] = 1.; q["hatch"] = 1e-6 if hatch else 0
    return _mat(*b.args, **b.kwargs)
def flat(name, c, cull=False, k=1.):
    PARAM[name] = dict(hatch=0., cross=0., gloss=0., edge=0., flatlit=1., emit=0., hf=0., ns=0.); return _flat(name, c, False, k)
def gauze(name, c, c2, alpha=.5, *a, **k):          # clouds, steam and dust: baked with their holes they came out dark. Now the paint is solid and the shader lets one see through
    m = mat(name, c, c2, var=.6, ns=4., hatch=.12, edge=0.); PARAM[name]["airy"] = alpha; return m
gg.mat, gg.flat, gg.gauze = mat, flat, gauze

# ---- bones out of posed frames
STRETCH = what == "count"          # his bones may also stretch and squash
def motions(rest, X, w, stretch=False):
    """best rigid motion of the weighted points from rest to every frame"""
    p0 = w @ rest; q0 = np.einsum("n,fnc->fc", w, X); H = np.einsum("n,na,fnb->fab", w, rest-p0, X-q0[:, None]); u, _s, vt = np.linalg.svd(H); d = np.sign(np.linalg.det(vt.transpose(0, 2, 1) @ u.transpose(0, 2, 1)))
    D = np.tile(np.eye(3), (len(X), 1, 1)); D[:, 2, 2] = d; R = vt.transpose(0, 2, 1) @ D @ u.transpose(0, 2, 1)
    if STRETCH or stretch: C = np.einsum("n,na,nb->ab", w, rest-p0, rest-p0); hold = 2e-3*np.trace(C)*np.eye(3)+1e-9*np.eye(3); R = np.linalg.solve(C+hold, H+hold @ R.transpose(0, 2, 1)).transpose(0, 2, 1)          # as rigid as the points allow
    m = np.tile(np.eye(4), (len(X), 1, 1)); m[:, :3, :3] = R; m[:, :3, 3] = q0-np.einsum("fab,b->fa", R, p0); return m
def two(P, X):
    """the best two bones for every point and their shares"""
    K = len(P); N = X.shape[1]; best = np.full(N, np.inf); W = np.zeros((N, K))
    for i in range(K):
        for j in range(i+1, K):
            e = P[i]-P[j]; y = X-P[j]; t = np.clip((e*y).sum((0, 2))/np.maximum((e*e).sum((0, 2)), 1e-12), 0, 1); er = ((y-t[None, :, None]*e)**2).sum((0, 2)); m = er < best; best[m] = er[m]; W[m] = 0; W[m, i] = t[m]; W[m, j] = 1-t[m]
    return W
def fit(X, K, rounds=10, stretch=False):
    """X (frames, points, 3) -> weights, motions[bone][frame], how far 99 of 100 points miss"""
    F, N, _ = X.shape; few = slice(None, None, max(1, F//90 if F > 300 else 1)); all_, X = X, X[few]; Y = X[:, ::max(1, N//500)]; n = Y.shape[1];          # very many frames (one for every side): some are enough to find out what moves together
    d = Y.transpose(1, 0, 2).reshape(n, -1); c = [int(np.argmax(((d-d.mean(0))**2).sum(1)))]
    for _ in range(K-1): c.append(int(np.argmax(np.min([((d-d[i])**2).sum(1) for i in c], 0))))
    W = np.eye(K)[np.argmin([((d-d[i])**2).sum(1) for i in c], 0)]
    for r in range(rounds):
        ms = []
        for k in range(K): w = W[:, k] if W[:, k].sum() > 1e-6 else np.ones(n); ms.append(motions(Y[0], Y, w/w.sum(), stretch))
        if r < rounds-1: W = two(np.stack([np.einsum("fab,nb->fna", m[:, :3, :3], Y[0])+m[:, None, :3, 3] for m in ms]), Y)
    P = np.stack([np.einsum("fab,nb->fna", m[:, :3, :3], X[0])+m[:, None, :3, 3] for m in ms]); W0 = W; W = two(P, X)
    if len(all_) > len(X):
        X = all_; Y = X[:, ::max(1, N//500)]; ms = [motions(Y[0], Y, w/w.sum(), stretch) for w in (W0[:, k] if W0[:, k].sum() > 1e-6 else np.ones(n) for k in range(K))]; P = np.stack([np.einsum("fab,nb->fna", m[:, :3, :3], X[0])+m[:, None, :3, 3] for m in ms])
    miss = np.linalg.norm(np.einsum("nk,kfnc->fnc", W, P)-X, axis=2)
    return W, ms, float(np.percentile(miss, 99)), float(miss.max())

def collect(frames):
    """[parts of a frame] -> pieces: [geo, {frame: (geo, matrix)}], followed through the frames by what they are made of"""
    seen = {}
    for f, parts in enumerate(frames):
        nth = {}
        for g, m in parts:
            if g is None or g.m[0] == "holdout": continue
            sig = (g.m[0], g.m[-1], len(g.v), len(g.f), bool(np.linalg.det(m[:3, :3]) > 0))          # a mirrored hand is another one: its ink would be inside out
            nth[sig] = nth.get(sig, 0)+1; seen.setdefault((*sig, nth[sig]), {})[f] = (g, m)
    return list(seen.values())

FACES = ("lid", "eye", "mouth", "teeth", "tooth", "pupil", "skin", "brow", "lip", "white", "iris")
def loose(g):
    """number of the loose part every corner belongs to"""
    n = np.arange(len(g.v))
    while True:
        low = n[g.f].min(1); k = n.copy()
        for i in range(3): np.minimum.at(k, g.f[:, i], low)
        k = k[k]
        if (k == n).all(): return n
        n = k
def some(g, on):
    """only these corners of it"""
    new = np.cumsum(on)-1; keep = on[g.f].all(1); return gg.Geo(g.v[on], new[g.f[keep]], [m for m, k in zip(g.m, keep) if k], g.st[on], g.ink[on], g.tc[on])
def shapes(X, most):
    """[points of a frame] -> [[frames in which it is the same shape, however it is turned, moved or squashed]]"""
    kinds = []
    for f, at in X:
        for a, group in kinds:
            if np.linalg.norm(a @ np.linalg.lstsq(a, at, rcond=None)[0]-at, axis=1).max() < .006: group.append(f); break
        else: kinds.append((np.hstack([at, np.ones((len(at), 1))]), [f]))
        if len(kinds) > most: return None
    return [k[1] for k in kinds]
def astray(X):
    """how far one bone alone would miss"""
    m = motions(X[0], X, np.full(X.shape[1], 1/X.shape[1])); return np.percentile(np.linalg.norm(np.einsum("fab,nb->fna", m[:, :3, :3], X[0])+m[:, None, :3, 3]-X, axis=2), 99)
def swapped(pieces):
    """lids and mouths change their shape, which no bone can do: a small part with only a few shapes becomes a piece for each, there in its own frames"""
    out = []
    for pc in pieces:
        fs = sorted(pc); g = pc[fs[0]][0]
        if len({id(q) for q, _m in pc.values()}) == 1: out.append(pc); continue
        rest = np.ones(len(g.v), bool); n = loose(g)
        mat = np.array([""]*len(g.v), dtype=object); mat[g.f[:, 0]] = g.m
        for k in np.unique(n):
            on = n == k
            if not any(w in m for w in FACES for m in set(mat[on])): continue          # hair and leaves bend well enough with their bones
            most = min(8, 1+900//on.sum()); X = [(f, gg.xf(pc[f][1], pc[f][0].v[on])) for f in fs]; groups = shapes(X, most) if most > 1 and astray(np.stack([x for _f, x in X])) > .02 else None
            if groups and len(groups) > 1:
                cuts = {}; rest &= ~on
                for group in groups: out.append({f: (cuts.setdefault(id(pc[f][0]), some(pc[f][0], on)), pc[f][1]) for f in group})
        if rest.all(): out.append(pc)
        elif rest.any(): cuts = {}; out.append({f: (cuts.setdefault(id(pc[f][0]), some(pc[f][0], rest)), pc[f][1]) for f in fs})
    return out

CLOSE = {"deepc", "glw"}          # skins with only .004 to what is behind them: the Count's throat before his mouth
def apart(pieces):
    """spikes, teeth and lids that lie in one piece but go their own ways: whichever loose part moves as one, stretched or not, gets a bone of its own"""
    out = []
    for pc in pieces:
        fs = sorted(pc); g, m0 = pc[fs[0]]
        if hasattr(m0, "bones") or len({id(q) for q, _m in pc.values()}) == 1: out.append(pc); continue
        X = np.stack([gg.xf(m, q.v) for q, m in (pc[f] for f in fs)]); n = loose(g); kinds = np.unique(n)
        if astray(X) < .012 or len(kinds) > 120: out.append(pc); continue
        rest = np.ones(len(g.v), bool); cuts = lambda on: (lambda had: {f: (had.setdefault(id(pc[f][0]), some(pc[f][0], on)), pc[f][1]) for f in fs})({})
        for k in kinds:
            on = n == k; x = X[:, on]; at = max(range(len(x)), key=lambda f: np.ptp(x[f], axis=0).sum()); ms = motions(x[at], x, np.full(on.sum(), 1/on.sum()), True)
            if np.linalg.norm(np.einsum("fab,nb->fna", ms[:, :3, :3], x[at])+ms[:, None, :3, 3]-x, axis=2).max() > (.001 if CLOSE & set(g.m) else .010): continue
            one = cuts(on); one[fs[0]][0].own = (x[at], ms); out.append(one); rest &= ~on
        if rest.all(): out.append(pc)
        elif rest.any(): out.append(cuts(rest))
    return out

def thinned(P, N, faces, ms, w, top, ink):
    """where a bend squeezes the ink so far that it turns inside out it would show as a black tear: there the line is thinner"""
    ink = ink.copy(); q = sum(np.einsum("nfab,nb->fna", ms[top[:, i]][:, :, :3, :3], P)*w[None, :, i, None]+ms[top[:, i]][:, :, :3, 3].transpose(1, 0, 2)*w[None, :, i, None] for i in (0, 1))
    n = sum(np.einsum("nfab,nb->fna", ms[top[:, i]][:, :, :3, :3], N)*w[None, :, i, None] for i in (0, 1)); n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    up = lambda v: np.cross(v[:, faces[:, 1]]-v[:, faces[:, 0]], v[:, faces[:, 2]]-v[:, faces[:, 0]]); true = up(q); bad = 0
    for _ in range(8):
        off = ((true*up(q+n*ink[None, :, None])).sum(2) < 0).any(0); at = np.unique(faces[off])
        if not len(at): break
        bad = max(bad, len(at)); ink[at] *= .6
    return ink, bad

def repaired(uv, T, V, MI, base, size, whole=()):
    """a face with hardly a pixel of its own wears its neighbour's paint, a white speck in a black eye: such faces take the paint of a proper face of the same stuff: of the nine nearest the one in the middle, for one alone may be a sliver with foreign paint itself"""
    u = uv.reshape(-1, 3, 2); e, g = u[:, 1]-u[:, 0], u[:, 2]-u[:, 0]; much = np.abs(e[:, 0]*g[:, 1]-e[:, 1]*g[:, 0])/2*size*size; mid = u.mean(1); at = np.clip((mid*size).astype(int), 0, size-1); got = base[at[:, 1], at[:, 0]]; where = V[T].mean(1); n = 0
    for m in np.setdiff1d(MI, whole):
        on = np.where(MI == m)[0]; good = on[much[on] >= min(12, np.percentile(much[on], 75))]
        for i in on[much[on] < 4]:
            near = good[np.argsort(((where[good]-where[i])**2).sum(1))[:9]]; j = near[np.argmin(np.abs(got[near]-np.median(got[near], 0)).max(1))]
            if np.abs(got[i]-got[j]).max() > .12: u[i] = mid[j]; n += 1
    return u.reshape(-1, 2), n

def spans(P, M, B0, B1, w, ink, sides=1):
    """how far it reaches in every frame, turned in 16 steps: left, right, up and down on the screen, and the same as the light sees it. The game cuts its cells by that. A frame made for one side only needs the steps next to it."""
    R, U, C = gg.RIGHT, gg.CUP, gg.CDIR; K = -R*.80+gg.TOWARD*.42+gg.arr([0, 0, 1])*1.05; K /= np.linalg.norm(K); A = np.cross([0, 0, 1.], K); A /= np.linalg.norm(A); axes = np.stack([R, U, A, np.cross(K, A)])
    H = np.hstack([P, np.ones((len(P), 1))]); out = np.zeros((len(M), 16, 8))
    for f, m in enumerate(M):
        q = np.einsum("nab,nb->na", m[B0], H)*w[:, None]+np.einsum("nab,nb->na", m[B1], H)*(1-w)[:, None]
        for k in (range(16) if sides == 1 else [x % 16 for s_ in (f//(len(M)//sides)*16//sides,) for x in range(s_-1, s_+2)]): e = q @ (axes @ gg.rotm(0, 0, -22.5*k)).T; out[f, k] = np.stack([(ink[:, None]-e).max(0), (e+ink[:, None]).max(0)], 1)[[0, 1, 2, 3]].reshape(-1)[[0, 1, 3, 2, 4, 5, 7, 6]]
    out = np.maximum(out, 0); most = float(out.max()); return np.ceil(out/most*255).astype(np.uint8), round(most, 4)

def export(name, frames, anims, blob, front=(), hole={}, flows=(), sides=1):
    """sides: how often the moves are there, one after the other, each time as she holds herself when seen from that side, a turn in so many steps; 
    front: moves that only ever face the viewer; hole: {move: how wide the round hole in the floor is through which he comes, or "split"}"""
    t0 = time.time(); F = len(frames); pieces = apart(swapped(collect(frames))); V = []; N = []; T = []; MI = []; TC = []; ST = []; INK = []; SKIN = []; HULL = []; B = []; W = []; mv = []; o = 0; mats = {}; hard = []; torn = 0; WIDE = []
    for pc in pieces:
        fs = sorted(pc); g, m0 = pc[fs[0]]; k0 = len(mv); rest = gg.xf(m0, g.v); same = len({id(pc[f][0]) for f in fs}) == 1
        def spread(ms):          # hidden in the frames that lack it
            a = np.zeros((F, 4, 4)); a[:, 3, 3] = 1; a[fs] = ms; return a
        if hasattr(m0, "bones"): b, w = firm.weights(g.v[:, 2]); b = b+k0; rest = g.v; mv += list(np.stack([spread([pc[f][1].bones[k] for f in fs]) for k in range(len(m0.bones))]))
        elif hasattr(g, "own"): rest, ms = g.own; mv.append(spread(ms)); b = np.full((len(rest), 2), k0); w = np.tile([1., 0.], (len(rest), 1))
        elif same: mv.append(spread([pc[f][1] @ np.linalg.inv(m0) for f in fs])); b = np.full((len(rest), 2), k0); w = np.tile([1., 0.], (len(rest), 1))
        else:
            X = np.stack([gg.xf(m, q.v) for q, m in (pc[f] for f in fs)])
            for K in (1, 2, 4, 8, 16, 24):
                if K == 1: ms = [motions(rest, X, np.full(len(rest), 1/len(rest)))]; P = np.einsum("fab,nb->fna", ms[0][:, :3, :3], rest)+ms[0][:, None, :3, 3]; p99 = float(np.percentile(np.linalg.norm(P-X, axis=2), 99)); wk = np.ones((len(rest), 1)); worst = p99
                elif K > len(rest)//4: break
                else: wk, ms, p99, worst = fit(X, K)
                if p99 < .012: break
            if p99 > .02:          # a mound that grows, a stalk that gets longer: stiff bones cannot do that
                for K in (1, 2, 4, 8):
                    if K > len(rest)//4: break
                    if K == 1: other = [motions(rest, X, np.full(len(rest), 1/len(rest)), True)]; miss = np.linalg.norm(np.einsum("fab,nb->fna", other[0][:, :3, :3], rest)+other[0][:, None, :3, 3]-X, axis=2); got = np.ones((len(rest), 1)), other, float(np.percentile(miss, 99)), float(miss.max())
                    else: got = fit(X, K, stretch=True)
                    if got[2] < p99*.8: wk, ms, p99, worst = got
                    if p99 < .012: break
            if p99 > .02: hard.append((g.m[0], len(rest), round(p99, 3)))
            mv += [spread(m) for m in ms]; top = np.argsort(-wk, 1)[:, :2]; w = np.take_along_axis(wk, top, 1); b = top+k0
            if w.shape[1] == 1: w = np.pad(w, ((0, 0), (0, 1))); b = np.pad(b, ((0, 0), (0, 1)), constant_values=k0)
        f = g.f if np.linalg.det(m0[:3, :3]) > 0 else g.f[:, ::-1]; hv, _ = g.fin(); scale = abs(np.linalg.det(m0[:3, :3]))**(1/3); ink = np.linalg.norm(hv-g.v, axis=1)*scale; norm = firm.hemmed(g, rest, gg.Geo(rest, f, g.m).normals())
        if not (same or hasattr(m0, "bones") or hasattr(g, "own")) and len(ms) > 1: ink, tore = thinned(rest, norm, f[(g.ink > 0)[f].all(1)], np.stack(ms), w, top, ink); torn += tore
        wide = rest          # as large as it ever gets: then it gets its share of the paint, also a mouth that is shut at first
        if not same and not hasattr(m0, "bones"):
            wide = max((gg.xf(m, q.v) for q, m in (pc[x] for x in fs)), key=lambda x: np.linalg.norm(np.cross(x[g.f[:, 1]]-x[g.f[:, 0]], x[g.f[:, 2]]-x[g.f[:, 0]]), axis=1).sum())
        laid = PARAM[g.m[0]].get("laid")          # a face that has a picture of its own: laid out flat as that picture, this large, so that no lip is cut in pieces
        if laid: on = np.unique(f[[m == g.m[0] for m in g.m]]); wide = wide.copy(); wide[on] = np.hstack([g.st[on]*laid, np.zeros((len(on), 1))])
        WIDE.append(wide); V.append(rest); N.append(norm); T.append(f+o); o += len(rest); MI += [mats.setdefault(x, len(mats)) for x in g.m]; TC.append(g.tc); ST.append(g.st); SKIN.append(np.full(len(rest), .5*hasattr(g, "skin"))); INK.append(ink); HULL.append((g.ink > 0)[f].all(1)); B.append(b); W.append(w)
    V, N, T, TC, ST, INK, SKIN, HULL, B, W = (np.concatenate(x) for x in (V, N, T, TC, ST, INK, SKIN, HULL, B, W)); MI = np.array(MI); mats = list(mats); t1 = time.time()
    a, b, c = (V[T[:, i]] for i in range(3)); area = np.linalg.norm(np.cross(b-a, c-a), axis=1).sum()/2; size = SIZE or next((s for s in (128, 256, 512, 1024) if (.42*s*s/area)**.5 > (75 if what in ("scenery", "props") else 120)), 2048)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(WIDE).tolist(), [], T.tolist()); [me.materials.append(gg._m[m]) for m in mats]; me.polygons.foreach_set("material_index", MI)
    for nm, d in (("tc", TC), ("st", np.hstack([ST, np.zeros((len(ST), 1))]))): me.attributes.new(nm, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", d.astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=1.5/size); bpy.ops.object.mode_set(mode="OBJECT")
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 4; sc.render.bake.margin = max(4, size//24)
    def baked(kind, colour):
        im = bpy.data.images.new("b", size, size); im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        for m in mats: t = gg._m[m].node_tree; n = t.nodes.new("ShaderNodeTexImage"); n.image = im; t.nodes.active = n
        bpy.ops.object.bake(type=kind); p = np.empty(size*size*4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); return p.reshape(size, size, 4)[::-1]
    base = baked("EMIT", True)[..., :3]
    was = []
    for m in mats:          # how uneven the light falls on it
        t = gg._m[m].node_tree; ns = PARAM[m]["ns"]; tr = gg.NT.__new__(gg.NT); tr.t = t; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        tc = tr.n("ShaderNodeAttribute", attribute_name="tc").outputs["Vector"]; v = .5 if not ns else tr.m("ADD", tr.m("MULTIPLY", tr.noise(tc, ns*4.6, 2.), .30), tr.m("ADD", tr.m("MULTIPLY", tr.noise(tc, float(ns), 3.), .16), .27))
        colour = out.inputs[0].links[0].from_socket; was.append((t, colour, out)); t.links.new(tr.n("ShaderNodeEmission", {"Color": tr.n("ShaderNodeCombineColor", {0: v, 1: v, 2: v}).outputs[0]}).outputs[0], out.inputs[0])
    uneven = baked("EMIT", False)[..., 0]-.5
    for t, colour, out in was: t.links.new(colour, out.inputs[0])          # the next thing may be made of the same
    paint = np.dstack([base, np.clip(.75+uneven, .04, 1)])
    gg.writepng8(os.path.join(OUT, name+".png"), (np.clip(paint, 0, 1)*255+.5).astype(np.uint8)); t2 = time.time()
    uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); uv[:, 1] = 1-uv[:, 1]; uv, specks = repaired(uv, T, V, MI, base, size, [i for i, m in enumerate(mats) if PARAM[m].get("laid")])
    key = np.hstack([T.reshape(-1, 1), np.repeat(MI, 3)[:, None], np.round(uv*size*4)]).astype(np.int64); _, first, ix = np.unique(key, axis=0, return_index=True, return_inverse=True); src = T.reshape(-1)[first]; mt = np.repeat(MI, 3)[first]; ix = ix.reshape(-1, 3)
    pr = lambda k: np.array([PARAM[m][k] for m in mats])[mt]; tc = TC[src]; hf = pr("hf")
    y = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); half = lambda *c: np.stack(c, 1).astype(np.float16); byte = lambda x: np.clip(np.round(x), 0, 255).astype(np.uint8)
    M_ = np.stack([C @ m @ C.T for m in mv], 1)[:, :, :3, :]          # frame, bone, row, column
    _, one, same = np.unique(np.round(M_, 4).transpose(1, 0, 2, 3).reshape(len(mv), -1), axis=0, return_index=True, return_inverse=True); M_ = M_[:, one]; B = same.reshape(-1)[B]; mv = [mv[i] for i in one]          # parts that go together share a bone
    b, w, nn = B[src], W[src], y(N[src]); ooze = SKIN[src]*(1+(np.array(mats)[mt] == "oozy")); airy = np.array([PARAM[m].get("airy", 0.) for m in mats])[mt]; ooze = np.where(airy > 0, -airy, ooze); arrays = dict(position=y(V[src]).astype(np.float16), uv=uv[first].astype(np.float16), pen=half((tc @ [.75, .6, .8])*hf, (tc @ [-.72, .62, .62])*hf*1.1),
                  normal=np.hstack([np.round(nn*127), np.round(np.clip(INK[src]/.06, 0, 1)*127)[:, None]]).astype(np.int8), bones=half(b[:, 0], b[:, 1], w[:, 0], ooze),
                  look=byte(np.stack([pr("cross")*.5+pr("hatch")*.49, pr("gloss"), pr("edge"), np.where(pr("emit") > 0, .5+.5*pr("emit"), .5*pr("flatlit"))], 1)*255),
                  faces=ix[:, ::-1].astype(np.int32), moves=M_.astype(np.float16))
    P = V[src]; head = dict(name=name, columns=F//sides, sides=sides, bones=len(mv), anims={}, blob=blob, tall=round(float(P[:, 2].max()), 3), wide=round(float(np.abs(P[:, :2]).max()), 3), paint=size, corners=len(src), arrays=[]); c = 0
    if isinstance(blob, dict): head["blobs"] = [[round(q[1]/(.5*gg.PPU), 3), round(q[2], 3)] for an, n, _ in anims for q in blob[an]]; head["blob"] = head["blobs"][0][1]          # how far before him, how wide
    if flows: head["flows"] = [round(x, 3) for x in flows]          # how far his slime has crept in every frame
    for an, n, fps in anims:
        head["anims"][an] = dict(start=c, count=n, fps=fps); c += n
        if an in front: head["anims"][an]["front"] = True
        if an in hole: head["anims"][an]["hole"] = -1 if hole[an] == "split" else hole[an]
    M4 = np.stack(mv, 1)[:, :, :3]; arrays["spans"], head["span"] = spans(P, M4, b[:, 0], b[:, 1], w[:, 0], INK[src]*.85+.01+(ooze > 0)*.07, sides)
    body = b""
    for k, x in arrays.items(): head["arrays"].append([k, len(body), x.nbytes]); body += x.tobytes()
    h = json.dumps(head).encode(); z = zlib.compress(body, 9)
    with open(os.path.join(OUT, name+".mdl"), "wb") as fh: fh.write(struct.pack("<4sIII", b"GGM1", len(h), len(z), len(body))+h+z)
    if not os.path.exists(os.path.join(OUT, name+".png.import")): open(os.path.join(OUT, name+".png.import"), "w").write(IMPORT)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); png = os.path.getsize(os.path.join(OUT, name+".png"))
    print("EXPORT", json.dumps(dict(name=name, tris=len(T), hull=int(HULL.sum()), corners=len(src), pieces=len(pieces), bones=len(mv), frames=F, area=round(area, 1), paint=size, mdl_kb=round(os.path.getsize(os.path.join(OUT, name+".mdl"))/1e3), png_kb=round(png/1e3), specks=specks, torn=torn, soft=sorted(hard, key=lambda x: -x[2])[:4], seconds=[round(t1-t0), round(t2-t1)])), flush=True)

# ---- what the scripts hand to the renderer comes here instead
# how Godot is to pack the paint: small on the disk, whole in the graphics card
IMPORT = "[remap]\n\nimporter=\"texture\"\ntype=\"CompressedTexture2D\"\n\n[params]\n\ncompress/mode=1\ncompress/lossy_quality=0.85\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n"
def render_char(name, pose, anims, w, h, ay, blob_r, *a, **k):
    front, hole, done = list(k.get("mono", ())), {}, lambda parts: parts
    if name == "undertaker":          # the hand from below fetches him: that was a sheet of its own
        import cleft; ns["flat"]("claw", "#3a2724"); cleft.holdout(); usual = pose; pose = lambda an, i, n: (ns["CROWN_"].__setitem__(0, True), ns["grabbed"](float(i)))[1] if an == "grabbed" else usual(an, i, n)
        blob_r = {an: [(0., 0., blob_r)]*n for an, n, _ in anims}; anims = list(anims)+[GRABBED]; blob_r["grabbed"] = grabbed_blobs(); front, hole = ["grabbed"], {"grabbed": "split"}
    if name in ("mole", "duke_foot"): ns["clip"] = lambda parts, z0=0.: parts; hole = {an: .44 if name == "mole" else .54 for an, _n, _f in anims}          # their scripts push what is under the ground into the hole; here the floor hides it
    if name == "count": gg.mat("oozy", "#ffffff", "#b8b8b8", var=.6, ns=5, hatch=.25, gloss=1., edge=.5); done = firm.firm(ns); hole = {"rise": 1.04, "bow": 1.04}
    if k.get("only"): anims = [q for q in anims if q[0] in k["only"]]
    D, flows = [], []
    for an, n, _ in anims:
        for i in range(n):
            D.append(done(list(pose(an, i, n))))
            if name == "count": flows.append(done.flow())
    export(name, D, anims, blob_r, front, hole, flows)
GRABBED = ("grabbed", 24, 15)
def grabbed_blobs():          # as in undertaker.py
    import cleft, math; R = [cleft.root(i) for i in range(24)]
    return [(0., (R[i][0, 3]+.45*max(0, math.sin(math.radians(cleft.path(i)[1]))))*.5*gg.PPU, (.30+.14*gg.ease((i-6)/3))*max(0., 1-max(0., (i-15)/4.))) for i in range(24)]
def render_prop(name, parts, w, h, ay, bl, *a, **k): export(name, [list(parts)], [("still", 1, 1)], bl); return np.zeros((4, 4, 4), np.float32)
gg.render_char, gg.render_prop = render_char, render_prop
if what == "wear":
    import wardrobe as R
    MOVES = R.MOVES; D = [R.split(an, i, n) for an, n, _ in MOVES for i in range(n)]
    for nm in names: export(R.key(nm), [list(R.piece(nm, d)) for d in D], MOVES, R.blobs() if nm == "bare" else 0., ["grabbed"], {"grabbed": "split"})
elif what == "grow":          # the mutations; what stands before them hides them by itself here
    import grow as R
    MOVES = R.MOVES; D = [R.frame(an, i, n) for an, n, _ in MOVES for i in range(n)]
    for nm in names or R.GROW: export(R.gkey(nm), [list(R.GROW[nm](d)) for d in D], MOVES, 0., ["grabbed"], {"grabbed": "split"})
else:
    path = os.path.join(FINAL, what+".py"); sys.argv = ["blender", "--"]+([] if not names else names)
    ns = dict(__name__="__main__", __file__=path); src_ = open(path, encoding="utf8").read()
    exec(compile(src_, path, "exec"), ns)
