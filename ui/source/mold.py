"""What shows Stubborn Mold on the screen: python ui/source/mold.py [folder]
Writes mold_tuft, mold_gone, mold_crumb_0..3, mold_dust_0..3, mold_chip_0/1 into ui/pictures. Drawn by ui/mold_saves.gd."""
import math, os, random, sys
from pen import Page, ellipse

INK, BONE, MOLD, PALE, EDGE = "1d1620", "e9dcb8", "747b45", "a9b465", "c3cf78"
RIM = "f0ecc4"
DUST = "c9bfa6"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures")


def save(p, name):
    p.save(os.path.join(OUT, name + ".png"))


def scruff(p, x, y, wide, high, n, seed):
    r = random.Random(seed)
    return [(x + math.cos(i / n * math.tau) * wide * (1 if i % 2 else 0.72) * r.uniform(0.92, 1.08), y + math.sin(i / n * math.tau) * high * (1 if i % 2 else 0.72) * r.uniform(0.92, 1.08)) for i in range(n)]


def tufts():
    for name in ("mold_tuft", "mold_gone"):
        p = Page(52, 44, seed=3)
        ring = scruff(p, 26, 22, 19, 14, 18, 5)
        if name == "mold_gone":
            p.fill(ring, "2b1f2d")
            p.outline(ring, 2.4, "8d8068", again=0)
        else:
            p.fill(ring, PALE)
            with p.inside(ring):
                p.fill(ellipse(29, 30, 18, 9), MOLD)
            p.outline(ring, 2.6, EDGE, again=0)
            for x, y in ((19, 19), (27, 14), (32, 22), (24, 27)):
                p.fill(ellipse(x, y, 2.1, 1.9), INK)
        save(p, name)


def crumbs():
    for k in range(4):
        for name, colors, edge in (("crumb", (PALE, MOLD), INK), ("dust", (BONE, DUST), INK)):
            p = Page(34, 34, seed=k)
            r = random.Random(40 + k)  # crooked lumps: even points and a dot in the middle are a daisy
            ring = [(17 + math.cos(a) * 12 * r.uniform(0.62, 1.05), 17 + math.sin(a) * 10 * r.uniform(0.62, 1.05)) for a in (i / 9 * math.tau + r.uniform(-0.2, 0.2) for i in range(9))]
            p.pen(ring + ring[:2], 7, edge, taper=(0, 0), press=0)
            p.fill(ring, colors[k % 2])
            with p.inside(ring):  # no dots: they make buttons of them
                p.fill(ellipse(21, 24, 13, 6), "8d8068" if name == "dust" else "5f6638")
            p.pen(ring + ring[:2], 2, RIM, taper=(0, 0), press=0)  # pale, or it could be taken for spores that hurt
            save(p, "mold_%s_%d" % (name, k))
    for k, shard in enumerate(([(6, 21), (12, 10), (27, 9), (24, 17), (13, 25)], [(8, 11), (18, 8), (27, 20), (21, 25), (15, 17)])):  # splinters of bone
        p = Page(34, 34, seed=k)
        p.pen(shard + shard[:2], 5, INK, taper=(0, 0), press=0)
        p.fill(shard, BONE)
        save(p, "mold_chip_%d" % k)


tufts(); crumbs()
