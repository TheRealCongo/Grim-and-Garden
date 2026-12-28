"""Everything drawn for the mole cave in one picture at the size of the game (1920 x 1080). For looking at, not for the game.
    python look.py <picture.png>"""
from kit import *
from shapes import *
import mother_delve as md, kit
kit.W, kit.H, kit.SC, kit.SS = 1920, 1080, 1.5, 2
D = json.load(open(os.path.join(OUT, "pieces.json"))); it = lambda n: dict(path=os.path.join(OUT, n + ".png"), file="dungeon/%s.png" % n, anchor=D[n]["anchor"]); pic = lambda n: np.asarray(Image.open(os.path.join(OUT, n + ".png")).convert("RGBA"), np.float32) / 255
F = (17., 17.)
def P(x, y): a, b = x / 48, y / 24; return (F[0] + (a + b) / 2, F[1] + (b - a) / 2)
poly = lambda L: [P(*p) for p in L]; s = Scene(F, size=(34, 34)); r = np.random.RandomState(4)
s.dig(poly([(-660, 60), (-600, -60), (-500, -150), (-380, -236), (-250, -276), (-60, -270), (90, -282), (240, -250), (400, -210), (520, -130), (660, -20), (680, 170), (620, 266), (430, 320), (330, 370), (60, 390), (-120, 380), (-300, 360), (-460, 322), (-600, 270), (-690, 190)]))
hard = np.zeros(s.floor.shape, np.uint8); cv2.fillPoly(hard, [np.round(arr(poly([(-720, 0), (-560, -60), (-420, -96), (-250, -120), (-60, -130), (120, -150), (300, -150), (420, -120), (400, -70), (240, -40), (110, -36), (0, -52), (-160, -20), (-330, 46), (-480, 100), (-620, 150), (-720, 170)])) * s.px).astype(np.int32)], 1)
a, b = arr(P(-440, -190)), arr(P(-170, 60)); d = (b - a) / np.linalg.norm(b - a); n = arr([-d[1], d[0]]); q = n * .98; cv2.fillPoly(hard, [np.round(arr([a - q, b - q, b + q, a + q]) * s.px).astype(np.int32)], 0); off = lambda x, y: np.abs((x - a[0]) * n[0] + (y - a[1]) * n[1])
s.figure("undertaker", F, 45, "idle", 2)
delve = P(-300, 214); dm = Mdl("mole"); dm.paint = os.path.join(OUT, "delve.png"); kit._mdl["delve"] = dm; s.figure("delve", delve, 20, "idle", 4, size=2., shadow=True)
for g, bone in md.pieces(): s.geo(md.moved(g, bone, "idle", 4, dm), delve, -20, 2., shadow=0, fig=s.figs)
s.land(high=1.26, ground=os.path.join(OUT, "ground_cave.png"), side=pic("cave_side")[..., :3], top=pic("cave_top")[..., :3], hard=hard, hard_side=pic("hard_side")[..., :3], hard_top=pic("hard_top")[..., :3], hard_high=1.02, hard_size=(6.03, 1.2), torn=pic("hard_torn")[..., :3], torn_where=lambda x, y: ss(1.22 - off(x, y), 0, .08), marks=[(pic("hard_scrapes"), P(96, -38), arr(P(180, -50)) - arr(P(20, -40)), .56, 1.15)])
for k, t in enumerate(np.linspace(-.12, 1.14, 7)): s.decal(it("loose_earth%d" % (k % 2)), tuple(a + (b - a) * t), 1., k % 3 == 1)
s.decal(it("mole_hole"), P(-100, 122), 1.)
for nm, x, y in (("door_night", -330, -196), ("post", 300, 60), ("post_broken", 440, 128), ("roof_rubble0", 560, 60), ("roof_rubble1", 330, 218), ("shelf_turnips", 520, -36), ("hat_tuesday", 414, -14), ("tin", 80, 66), ("bed_earth", 130, 196), ("slippers", 214, 250), ("shovel_snapped", 170, 6), ("earth_heap", 24, 170), ("earth_heap", -540, 240), ("relic_short_cut", 0, 232)): s.sprite(it(nm), P(x, y), 1.)
for (x, y), c_, p_ in (((-330, -150), "#f0b060", .30), ((470, 20), "#f0a860", .34), ((160, 210), "#f0a860", .30), ((-300, 200), "#ffe2a0", .50), ((560, 170), "#86d8b0", .22), ((-520, 160), "#86d8b0", .20)): s.lamp(P(x, y), c_, p_, 1.2)
s.paint(); c = s.finish(ambient=(.34, .315, .42), lantern=("#f8d79c", 1.05, 1.05), fog=.20, seed=1); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)) if isinstance(c, np.ndarray) else c; im.save(sys.argv[1])
