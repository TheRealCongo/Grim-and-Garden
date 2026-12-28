"""The three big ones behind the gravestone and in the Ledger: ui/pictures/killer_delve.png, killer_suet.png, killer_dampley.png.
    python killers.py [name ...]
Painted by kit.py like their models, but seen from nearly the height of their eyes, on nothing, and pleased with themselves."""
import sys, kit, math
kit.W, kit.H, kit.SC, kit.SS = 900, 900, 4, 2
from kit import *
import suet, dampley
from suet import body, worn
from dampley import lord, cup
kit.W, kit.H, kit.SC, kit.SS = 900, 900, 4, 2
flat = kit.C_ * [1, 1, 0]; flat = flat / np.linalg.norm(flat); up = arr([0, 0, 1.])
def look_down(deg):
    """the game itself has 30"""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); kit.C_ = (flat * c + up * n).astype(np.float32); kit.U_ = (up * c - flat * n).astype(np.float32)

def fine(m):
    """at this size the hatching of a model would lie on it like a net"""
    crossed = (m.look[:, 0] >= .499) * .5; m.look = m.look.copy(); m.look[:, 0] = crossed + (m.look[:, 0] - crossed) * .4; return m
fine(body)
def delve(s): kit._mdl["delve"] = fine(Mdl("delve")); s.figure("delve", (0, 0), 28, "windup", 7, size=2., shadow=False)
def alderman(s):
    l = dict(up=44, nod=38, cheeks=.12); body.look_ = l; s.figure("suet", (0, 0), 24, "idle", 5, size=suet.BIG, shadow=False)
    for g in worn(l, (.05, 0, .05, 16)): s.geo(g, (0, 0), -24, suet.BIG, shadow=0, fig=1)
def his_lordship(s):
    r = ((.34, -.10, .10), (.44, -.26, .40)); l = ((.38, .06, .02), (.62, -.02, .24)); turn = 90 - 32
    for g in [lord(R=r, L=l, sway=-.04, cap=(0, -.02, 1.16), tilt=(4, 14, 0), droop=1.3), cup(1.35).x((.33 + .46, -.08 - .30, 1.02 + .56 + .42))]: s.geo(g, (0, 0), turn, dampley.BIG, shadow=0, fig=1)
WHO = dict(delve=(delve, 610, 28), suet=(alderman, 600, 14), dampley=(his_lordship, 680, 14))          # how high it is in the file, and from how high one sees it: she throws her head back

def picture(name):
    draw, high, deg = WHO[name]; look_down(deg); s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + (330 if deg < 20 else 260) * kit.SS); draw(s)
    w, h = kit.W * kit.SS, kit.H * kit.SS; s.land_z = np.full((h, w), -1e6, np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.zeros((h, w, 3), np.float32); s.paint(cast_on_floor=0)
    a = (s.r.t.reshape(h, w) >= 0).astype(np.float32); ys, xs = np.nonzero(a); print(name, "from", xs.min(), ys.min(), "to", xs.max(), ys.max(), "of", w, h)
    c = np.clip(s.col, 0, 1)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; k = high / len(a); size = (round(a.shape[1] * k), high)
    c = cv2.resize(c * a[..., None], size, interpolation=cv2.INTER_AREA); a = cv2.resize(a, size, interpolation=cv2.INTER_AREA); c = c / np.maximum(a, 1e-4)[..., None]
    X, Y = np.meshgrid(np.arange(size[0]), np.arange(size[1])); grain = 1 + .16 * (noise2(X / 5., Y / 5.) - .5) + .12 * (noise2(X / 38., Y / 38.) - .5); c = np.clip(c * grain[..., None], 0, 1)          # the paper of the others
    full = np.zeros((high + 40 + size[1] % 2, size[0] + 60 + size[0] % 2, 4), np.float32); full[24:24 + high, 30:30 + size[0]] = np.dstack([c, a]); Image.fromarray((full * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(GAME, "ui", "pictures", "killer_%s.png" % name), optimize=True)
for one in sys.argv[1:] or WHO: picture(one)
