"""The finished model out of models/delve.mdl in every kind of move, as kit.py paints it: python delve_check.py <picture.png>"""
from mother_delve import *
def one(facing, pose, k):
    s = Scene((0, 0)); s.r.o = (s.r.o[0], s.r.o[1] + 90 * kit.SS); s.figure("delve", (0, 0), facing, pose, k, size=2., shadow=False)
    w, h = kit.W * kit.SS, kit.H * kit.SS; b = -((np.arange(h) + .5) - s.r.o[1]) / s.r.k; s.land_z = np.repeat((-b * math.sqrt(3) - .03)[:, None], w, 1).astype(np.float32); s.typ = np.zeros((h, w), np.uint8); s.col = np.ones((h, w, 3), np.float32) * np.array((.30, .27, .31), np.float32); s.gx = s.gy = s.land_z; s.paint(cast_on_floor=.35); return cv2.resize(np.clip(s.col, 0, 1), (kit.W, kit.H), interpolation=cv2.INTER_AREA)
rows = [[one(45, "idle", 0), one(0, "idle", 9), one(225, "idle", 4)], [one(45, "windup", 7), one(0, "attack", 2), one(45, "attack", 5)], [one(315, "attack", 9), one(45, "hurt", 1), one(135, "hurt", 3)]]
Image.fromarray((np.vstack([np.hstack(r) for r in rows]) * 255).astype(np.uint8)).save(sys.argv[1])
