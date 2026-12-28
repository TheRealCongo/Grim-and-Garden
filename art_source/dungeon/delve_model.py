"""Mother Delve as the game wants her: the bone mole's model with three pieces more, and her paint on one sheet with theirs.
    python delve_model.py           writes models/delve.mdl and models/delve.png. No Blender: mother_delve.py makes the pieces, export.py laid down the file.
Every piece hangs on one bone. The new corners go before the old ones, because ink and shadow only take the beginning of the corners."""
from mother_delve import *
STRIPE = 512          # so much more paint under the 1024 x 1024 of the body
T, S = 1024, 1024 + STRIPE
C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])          # as in export.py: what is up here is y in the game

raw = open(os.path.join(GAME, "models", "mole.mdl"), "rb").read(); a, b, c = struct.unpack("<III", raw[4:16]); head = json.loads(raw[16:16 + a]); body = zlib.decompress(raw[16 + a:16 + a + b])
part = {n: body[int(o):int(o + l)] for n, o, l in head["arrays"]}; many = int(head["corners"]); moves = np.frombuffer(part["moves"], np.float16).reshape(-1, int(head["bones"]), 3, 4).astype(np.float64)
old = lambda n, kind, w: np.frombuffer(part[n], kind).reshape(many, w)

# the paint: his body above; under it the scarf's dots, the apron, and a patch for everything of one colour
if not os.path.exists(os.path.join(OUT, "delve.png")): paint()
sheet_ = np.zeros((S, T, 4), np.float32); sheet_[:1024] = np.asarray(Image.open(os.path.join(OUT, "delve.png")).convert("RGBA"), np.float32) / 255
plain = [m for m in dict.fromkeys(m for g, _ in pieces() for m in g.m) if MATS[m]["tex"] is None]; where = {}
X, Y = np.meshgrid(np.arange(448), np.arange(448)); uneven = .75 + (noise2(X / 40, Y / 40) - .5) * .25
for k, m in enumerate(("scarf", "apron")):
    im = cv2.resize(MATS[m]["tex"].astype(np.float32), (448, 448), interpolation=cv2.INTER_AREA); x = 8 + k * 456; sheet_[1032:1480, x:x + 448, :3] = im; sheet_[1032:1480, x:x + 448, 3] = uneven; where[m] = (x + 3, 1035, 442, 442)
for k, m in enumerate(plain):
    y, x = 1032 + k * 50, 920; n = noise2(X[:48, :100] / 14 + 9 * k, Y[:48, :100] / 14)[..., None]; q = MATS[m]; two = hexc(q["c"]) * n + hexc(q["c2"]) * (1 - n) if not q["emit"] else np.broadcast_to(hexc(q["c"]), (48, 100, 3))
    sheet_[y - 2:y + 48 - 2, x:x + 100, :3] = two; sheet_[y - 2:y + 46, x:x + 100, 3] = uneven[:48, :100]; where[m] = (x + 12, y + 8, 76, 28)
assert 1032 + len(plain) * 50 <= S
Image.fromarray((np.clip(sheet_, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(GAME, "models", "delve.png"), optimize=True)

P, N, UV, PEN, LOOK_, BONES, F, o = [], [], [], [], [], [], [], many * 0
for g, bone in pieces():
    B = np.eye(4); B[:3] = moves[int(head["anims"]["idle"]["start"]), bone]; back = np.linalg.inv(B) @ C          # they were measured on the first picture of idle
    hv, _ = g.fin(); ink = np.linalg.norm(hv - g.v, axis=1); norm = g.normals(); mats = np.array(g.m)
    for m in dict.fromkeys(g.m):          # a corner that two materials share is needed twice
        f = g.f[mats == m]; on = np.unique(f); new = np.zeros(len(g.v), int); new[on] = np.arange(len(on)); q = MATS[m]; x, y, w, h = where[m]; st = np.clip(g.st[on], 0, 1); tc = g.tc[on]
        P.append(xf(back, g.v[on])); n = norm[on] @ back[:3, :3].T; n /= np.linalg.norm(n, axis=1)[:, None]; N.append(np.hstack([np.round(n * 127), np.round(np.clip(ink[on] / .06, 0, 1) * 127)[:, None]]))
        UV.append(np.stack([(x + st[:, 0] * w) / T, (y + st[:, 1] * h) / S], 1)); PEN.append(np.stack([(tc @ [.75, .6, .8]) * q["hf"], (tc @ [-.72, .62, .62]) * q["hf"] * 1.1], 1))
        LOOK_.append(np.tile(np.round(np.clip([q["hatch"] * .49, q["gloss"], q["edge"], .5 + .5 * q["emit"] if q["emit"] else .5 * q["flatlit"]], 0, 1) * np.float64(255)), (len(on), 1))); BONES.append(np.tile([bone, bone, 1., 0.], (len(on), 1))); F.append(new[f][:, ::-1] + o); o += len(on)
P, N, UV, PEN, LOOK_, BONES, F = (np.concatenate(x) for x in (P, N, UV, PEN, LOOK_, BONES, F))
uv = old("uv", np.float16, 2).astype(np.float64) * [1, 1024 / S]
part |= {n: np.vstack([new.astype(kind), was]).astype(kind).tobytes() for n, kind, new, was in (("position", np.float16, P, old("position", np.float16, 3)), ("uv", np.float16, UV, uv), ("pen", np.float16, PEN, old("pen", np.float16, 2)), ("normal", np.int8, N, old("normal", np.int8, 4)), ("bones", np.float16, BONES, old("bones", np.float16, 4)), ("look", np.uint8, LOOK_, old("look", np.uint8, 4)))}
for n in ("faces", "ink", "cast"): part[n] = np.vstack([F, np.frombuffer(part[n], np.int32).reshape(-1, 3) + o]).astype(np.int32).tobytes(); head["upto"][n] = int(head["upto"][n]) + o

# how far she reaches: the same sum as spans() in export.py, for the new corners, and the larger of both
R, U, D = gg.RIGHT, gg.CUP, gg.CDIR; K = -R * .80 + gg.TOWARD * .42 + arr([0, 0, 1]) * 1.05; K /= np.linalg.norm(K); A = np.cross([0, 0, 1.], K); A /= np.linalg.norm(A); axes = np.stack([R, U, A, np.cross(K, A)])
was = np.frombuffer(part["spans"], np.uint8).reshape(-1, 16, 8) / 255 * head["span"]; far = np.zeros_like(was); H = np.hstack([P, np.ones((len(P), 1))]); wide = N[:, 3:] / 127 * .06 * .85 + .01
for f, m in enumerate(moves):
    q = np.einsum("nab,nb->na", m[BONES[:, 0].astype(int)], H) @ C[:3, :3]          # back to z up
    for k in range(16): e = q @ (axes @ gg.rotm(0, 0, -22.5 * k)).T; far[f, k] = np.stack([(wide - e).max(0), (e + wide).max(0)], 1).reshape(-1)[[0, 1, 3, 2, 4, 5, 7, 6]]
far = np.maximum(np.maximum(far, 0), was); head["span"] = round(float(far.max()), 4); part["spans"] = np.ceil(np.minimum(far / head["span"], 1) * 255).astype(np.uint8).tobytes()

head |= dict(name="delve", corners=many + o, arrays=[]); body = b""
for n, x in part.items(): head["arrays"].append([n, len(body), len(x)]); body += x
h = json.dumps(head).encode(); z = zlib.compress(body, 9); open(os.path.join(GAME, "models", "delve.mdl"), "wb").write(struct.pack("<4sIII", b"GGM1", len(h), len(z), len(body)) + h + z)
if not os.path.exists(os.path.join(GAME, "models", "delve.png.import")): open(os.path.join(GAME, "models", "delve.png.import"), "w", newline="\n").write("[remap]\n\nimporter=\"texture\"\ntype=\"CompressedTexture2D\"\n\n[params]\n\ncompress/mode=1\ncompress/lossy_quality=0.85\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n")
print("delve:", o, "corners more,", len(F), "faces more, reaches", head["span"], "instead of", 1.6059)
