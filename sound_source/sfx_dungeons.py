"""The three dungeons. So far: The Night Shift, the moles' cave. No music plays in there, so every sound stands alone:
a mole through the wall, a mole close by, and Mother Delve must be told apart with closed eyes.
Cut from the same recordings as the growths (mud, drums, wood, an anvil, a ratchet, all CC0) and from the bones of the band.
SOUND_RECORDINGS names the folder that holds `mud_sounds` and `instruments`; without it nothing here can be made again.
python sfx_dungeons.py [names]   makes them all or only these, and writes their own entries in sounds.json, no others"""
from sfx_core import *
from sfx_growths import cut, mud, near, dead, tock, click, fray, DRUM, FRAME, WOOD, ANVIL, CHIME, RATCHET

B = bones
#         recording: from, to      a handful of earth in each, without the silence round it
EARTH = {2: (.02, .17), 3: (.158, .25), 4: (.03, .20), 5: (.055, .13), 7: (.03, .17), 9: (.07, .23), 12: (.04, .16), 13: (.09, .19), 14: (.185, .30), 16: (.15, .31),
         17: (.265, .38), 19: (.02, .09), 20: (.09, .19), 21: (.01, .10), 23: (.045, .11), 24: (.004, .11), 25: (.022, .13)}
earth = lambda i, k=1.0, **o: mud(i, *EARTH[i], k, **o)
drum = lambda r, name, k, t, **o: dead(cut(DRUM % name, 0, 1.2, near(r, k), **o), t)
skin = lambda r, name, k, t, **o: dead(cut(FRAME % name, 0, .5, near(r, k), **o), t)
ragged = lambda r, x, rate, much=1.0: x * np.clip(1 + much * slow_noise(r, len(x), rate), 0, 3)      # nothing drags evenly
fall = lambda x, p=1.6: x * np.minimum(1, np.arange(len(x)) / (.004 * SR)) * (1 - np.linspace(0, 1, len(x))) ** p


def uneven(r, n, first, last, wild=.30):
    """n moments with gaps from first to last, none like the one before."""
    g = np.geomspace(first, last, max(1, n - 1)) * np.exp(r.normal(0, wild, max(1, n - 1)))
    return np.r_[0, np.cumsum(g)][:n]


late = lambda t, x: np.r_[np.zeros(int(t * SR)), x]            # the game calls the digging by the clock; a take that comes in late breaks the beat


def rake(r, d, lo, hi, claws=4):
    """Bone claws through earth: every claw has its own voice and its own snags, and leaves the ground at its own moment."""
    n = int(d * SR); y = np.zeros(n)
    for c in np.geomspace(lo, hi, claws) * r.uniform(.9, 1.1, claws):
        a = int(r.uniform(0, .18) * n); m = int(n * r.uniform(.6, .82)); x = band(r.standard_normal(m), .72 * c, 1.38 * c, 1)
        x = x / np.std(x) * np.clip(slow_noise(r, m, 95) * 1.2 + .35, 0, 3) * np.clip(1 + slow_noise(r, m, 21), .1, 3)
        y[a:a + m] += fall(x, 1.1)[:n - a] * r.uniform(.6, 1) * (lo / c) ** .35
    return y


def stones(r, d, n, lo, hi, late=False, ring=.018):
    """Single stones, not grit: each one falls once. late = more and more of them."""
    u = np.sort(r.beta(2.6, 1.0, n) if late else r.beta(1.0, 2.2, n)); y = np.zeros(int((d + .08) * SR))
    for q in u: put(y, stone(r, lo * (hi / lo) ** r.random(), ring * r.uniform(.6, 1.3)), .96 * d * q, r.uniform(.25, 1) ** 1.5 * (.35 + .65 * q if late else 1 - .6 * q))
    return y


def boards(r, bar, k, t=.06):
    return mix(t + .08, (0, dead(cut(WOOD % bar, 0, .3, near(r, k), hi=3500), t), -2), (0, dead(plank(r, r.uniform(120, 170), .12, .7), t), 0), (0, skin(r, "L_HitMuted_v3_rr2", 1.3, t, hi=1200), -1))


def snap(r, k=1.0):
    """Old timber breaking: a few fibres, the whole beam, a few more."""
    y = np.zeros(int(.20 * SR))
    for t, g in ((0, .55), (r.uniform(.008, .014), .4), (r.uniform(.022, .032), 1), (r.uniform(.052, .068), .5), (r.uniform(.09, .13), .3)):
        x = env(band(white(r, .02), 700 * k, 5200 * k, 1), (0, 1), (.2, .45), (1, 0)); put(y, x / np.abs(x).max(), t, g)
        z = dead(plank(r, r.uniform(210, 330) * k, .06, .9), .045); put(y, z / np.abs(z).max(), t, .9 * g)
    return y


# ---------- The Night Shift: who digs there
@sound("dig_far", 4, db=-23, vol=0, voices=3, pitch=.06, when="a mole behind the wall: every 0.35 s at a hole that stirs, every 1.6 s behind the first wall", room_=(.20, .3), over=.68)
def _(r, k):
    at = [(0, .16, .40), (0, .25), (0, .11, .33), (0, .29, .38)][k]; which = [(4, 14, 2), (12, 4), (2, 25, 12), (14, 24, 4)][k]
    y = []
    for i, (t, w) in enumerate(zip(at, which)):
        g = (0, -2.5, -5)[i]
        y += [(t, fall(ragged(r, earth(w, near(r, (.62, .72, .55)[i]), hi=900), 38), .8), g), (t + .008, rake(r, r.uniform(.11, .17), 260, 640, 3), g - 4), (t, skin(r, "L_HitMuted_v2_rr1", r.uniform(.8, 1.1), .08, hi=500), g - 5)]
    y.append((at[-1] + r.uniform(.10, .15), dead(stone(r, r.uniform(380, 520), .02), .03), -9))                    # and a crumb falls
    return late((0, .055, .02, .04)[k], lowpass(lowpass(mix(.60, *y), 820, 3), 1100, 2))


@sound("dig_near", 4, db=-20, vol=-1, voices=3, pitch=.05, when="a mole is on its straight way to him, every 0.45 s", room_=(.08, .2), over=.58)
def _(r, k):
    second = (.19, .25, .15, .22)[k]; a, b = [(16, 9), (2, 21), (7, 16), (4, 20)][k]
    def paw(w, q, g, t):
        return [(t, fall(earth(w, near(r, q), lo=120, up=.004), .7), g), (t, rake(r, .12, 900, 4200, 4), g - 3), (t, skin(r, "S_HitMuted_v2_rr1", 1.0, .05, hi=900), g - 7), (t + .03, crumbs(r, .16, 22, 1300, 6500), g - 7)]
    return late((0, .05, .025, .06)[k], mix(.5, *paw(a, 1.0, 0, 0), *paw(b, 1.12, -2.5, second), (second + .07, stones(r, .16, 5, 900, 2400), -11)))


@sound("wall_bursts", 6, db=-21, vol=2.5, voices=4, pitch=.08, when="a tile of hard earth gives way, up to 5 a second", room_=(.07, .2), over=.43)
def _(r, k):
    n, wide, hi, clods, q = [(3, .018, 3600, (19, 5), .85), (5, .045, 3000, (23, 12, 25), 1.0), (2, .012, 2500, (25,), .7), (6, .060, 4100, (5, 19), 1.1), (4, .030, 2800, (14, 23), .9), (3, .038, 3300, (20, 19, 5), .8)][k]
    crack = np.zeros(int(.12 * SR))                                                                              # a biscuit: it goes in several places, quite dry
    for i, t in enumerate(np.r_[0, np.sort(r.uniform(.004, wide, n - 1))]):
        d = r.uniform(.006, .016); x = band(white(r, d), r.uniform(550, 900), hi * r.uniform(.8, 1.15), 1) * np.exp(-5 * tt(d)[:int(d * SR)] / d); put(crack, x / np.abs(x).max(), t, r.uniform(.45, 1) if i else 1)
        z = dead(strike(r, np.array([1, 1.7, 2.9]) * r.uniform(420, 760), [.02, .014, .008], [1, .8, .5], .8, .9, .04, .8), .016); put(crack, z / np.abs(z).max(), t, .6)
    at = .03 + np.r_[0, np.cumsum(r.uniform(.04, .11, len(clods)))]
    return highpass(mix(.36, (0, crack, 4), (.002, fall(ragged(r, earth((16, 21, 9, 7, 2, 4)[k], 1.1, lo=300, hi=4500), 60), 1.8), -6),
               *[(t, fall(earth(c, near(r, q), lo=230, hi=2600), .6), -4 - 2 * i) for i, (t, c) in enumerate(zip(at, clods))], (.02, skin(r, f"L_HitMuted_v2_rr{1 + k % 2}", (1.3, 1.6, 1.1, 1.8, 1.45, 1.2)[k], .04, lo=200, hi=1100), -9), (.05, crumbs(r, .22, (12, 20, 8, 24, 15, 10)[k], 900, 3600), -10)), 190)


@sound("mole_bumps", 3, db=-18, vol=0, voices=2, pitch=.05, when="nose against rock, dazed for 1.7 s", room_=(.12, .25), over=.78)
def _(r, k):
    knock = mix(.2, (0, dead(B.pelvis(r, .9), .07), 0), (0, dead(stone(r, (300, 340, 275)[k], .04), .05), -1), (0, tock(r, ("C4", "G3", "C4")[k], (.75, .95, .68)[k], .05), 0), (0, skin(r, "L_HitMuted_v3_rr1", 1.2, .10, hi=800), -1))
    teeth = B.teeth(r, .8); teeth = teeth[int(.02 * SR):int(.26 * SR)]
    n = (6, 5, 7)[k]; t = .30 + uneven(r, n, (.035, .045, .03)[k], .10, .55); t = t[t < .66]                          # a pebble trundles off, slower and slower, never on the beat
    pebble = [(q, dead(stone(r, r.uniform(620, 900), .015), .022), -9 - 1.3 * i - 5 * r.random()) for i, q in enumerate(t)]
    return mix(.72, (0, knock, 2), (.055, dead(tock(r, "G4", .8, .03), .03), -7), (.085, fall(lowpass(teeth, 5200, 1), .8), -6), *pebble, (.31, ragged(r, fall(cut(RATCHET % "2_Slow_rr1", 1.0 + k, 1.0 + k + .2, .7, lo=400, hi=2600), .8), 30), -16))


@sound("post_cracks", 3, db=-16, vol=0, voices=2, pitch=.03, when="a wooden prop goes; the roof comes down 0.6 s later", room_=(.14, .3), fit=.6)
def _(r, k):
    n = int(.60 * SR)
    groan = creak(r, .56, [(16, 11, 24, 44), (22, 13, 19, 52), (13, 18, 15, 38)][k], (2.3, 1.9, 2.7)[k])
    pull = cut(DRUM % "rub10", (.6, 1.1, 1.6)[k], (.6, 1.1, 1.6)[k] + 1.0, (1.5, 2.7), lo=130, hi=1500)[:n]
    sift = crumbs(r, .6, 90, 500, 3800); sift = sift * np.linspace(.1, 1, len(sift)) ** 1.5
    load_ = tf_noise(r, .6, lambda t, f: bump(f, 150 + 160 * t, .7) + .3 * bump(f, 600, .8))[:n]
    up = np.linspace(0, 1, int(.62 * SR)); up = .16 + .84 * np.minimum(1, up * .62 / .585) ** 2
    return mix(.62, (0, snap(r, (1, .82, 1.15)[k]), 1), (0, up * mix(.62, (.05, env(groan, (0, .25), (.5, .6), (1, 1.3)), 0), (.08, env(ragged(r, pull, 40), (0, .1), (1, 1)), -5), (0, env(sift, (0, .1), (1, 1)), -4), (0, stones(r, .54, 13, 380, 1300, True), -5), (0, env(ragged(r, load_, 20), (0, .03), (.4, .2), (.97, 1), (1, .8)), 0)), 3), (.535, snap(r, .9)[:int(.065 * SR)], 0))


@sound("roof_falls", 3, db=-14, vol=3, voices=2, pitch=.04, when="the roof lands, on whoever stands there", room_=(.20, .5), over=1.48)
def _(r, k):
    a, b, c = [(4, 14, 12), (2, 24, 17), (14, 4, 25)][k]
    blow = mix(.7, (0, drum(r, ("hit_ff", "hit_f", "hit_ff")[k], (1.0, .95, .88)[k], .42), 2), (0, thud(120, 44, .4, 22, 11), 0), (0, skin(r, "L_HitMuted_v3_rr1", .85, .16, hi=1500), 1), (.004, fall(earth(a, .5, hi=2600), .7), 2), (.03, fall(earth(b, .42, hi=2000), .7), 0))
    slide = fall(ragged(r, tf_noise(r, .8, lambda t, f: bump(f, 700 - 420 * t, 1.0) + .25 * bump(f, 2600 - 1500 * t, .8)), 26), 2.0)      # what a small speaker hears of it
    beams = [(t + r.uniform(0, .02), boards(r, bar, q, .08), g) for t, bar, q, g in [((.05, "G3", .62, -1), (.17, "C4", .60, -4), (.36, "G3", .72, -7)), ((.03, "C4", .55, -2), (.23, "G3", .66, -3), (.31, "C4", .74, -7)), ((.07, "G3", .56, -1), (.13, "G3", .8, -4), (.44, "C4", .62, -7))][k]]
    late = [(.55 + t, dead(stone(r, r.uniform(420, 900), .02), .035), -14 - .8 * i - 7 * r.random()) for i, t in enumerate(uneven(r, 7, .04, .17, .75)) if t < .62]
    dust = fall(tf_noise(r, 1.1, lambda t, f: bump(f, 2400 - 900 * t, .9)), 1.6)
    return mix(1.4, (0, blow, 3), (0, slide, 0), *beams, (.10, fall(earth(c, .6, hi=2400), .7), -5), (.06, stones(r, .75, 26, 380, 1700), -6), (.05, dust, -15), (.1, crumbs(r, 1.0, 45, 900, 3800), -14), *late)


# ---------- Mother Delve
def big_paw(r, w, q, g, t):
    """One stroke of hers: what a mole throws in a tenth of a second takes her a quarter."""
    return [(t, fall(earth(w, near(r, q), hi=4200, up=.006), .6), g), (t, rake(r, .24, 330, 1900, 5), g - 2), (t, drum(r, "hit_mf1", 1.25, .16, hi=420), g - 1), (t, skin(r, "L_HitMuted_v3_rr2", .8, .10, hi=900), g - 2), (t + .06, stones(r, .24, 9, 300, 1100, ring=.026), g - 7)]


@sound("delve_rumbles", 3, db=-20, vol=0, voices=2, pitch=.03, when="she has smelled the second lunch: the ground trembles, every 0.8 s for 2.4 s", room_=(.18, .4), over=.98)
def _(r, k):
    n = int(.86 * SR)
    deep = tf_noise(r, .86, lambda t, f: bump(f, 74, .55) + .35 * bump(f, 240, .55))[:n]; deep = ragged(r, deep, (9, 12, 8)[k], 1.1)
    gravel = mix(.86, *[(t, fall(earth(w, r.uniform(.30, .42), lo=190, hi=1300), .7), -2 * i) for i, (t, w) in enumerate(zip((0, r.uniform(.17, .24), r.uniform(.40, .50)), [(4, 7, 12), (2, 14, 4), (7, 16, 2)][k]))])
    jars = np.zeros(int(.8 * SR)); t = 0.02                                                                      # jars against jars, shelves against pegs: whenever it shakes them, not by the clock
    while t < .66:
        f = r.uniform(760, 1900); x = strike(r, np.array([1, 1.46, 2.3, 3.1]) * f, [.03, .022, .014, .01], [1, .8, .5, .3], .6, .7, .06, .6) if r.random() < .6 else tock(r, "C4", r.uniform(.8, 1.5), .02)
        x = dead(x, .026); put(jars, x / np.abs(x).max(), t, r.uniform(.2, 1) ** 1.6 * (1 - .8 * t)); t += float(np.exp(r.normal(np.log(.045), .75)))
    return mix(.92, (0, fall(deep, 1.4), 1), (0, drum(r, "hit_mp1", .9, .3, hi=500), -3), (0, gravel, 1), (0, stones(r, .7, 22, 260, 900), -5), (0, jars, -6), (.02, fall(crumbs(r, .7, 30, 500, 2200), .7), -9))


@sound("delve_digs", 4, db=-17, vol=0, voices=2, pitch=.04, when="she is under way, every 0.55 s", room_=(.12, .3), over=.78)
def _(r, k):
    a, b = [(4, 12), (2, 14), (16, 24), (14, 4)][k]; second = (.30, .36, .26, .33)[k]
    return late((0, .06, .03, .045)[k], mix(.7, *big_paw(r, a, .52, 0, 0), *big_paw(r, b, .60, -6, second)))


@sound("delve_blow_windup", 1, db=-16, vol=0, voices=1, pitch=.02, when="she comes up under him: 0.7 s until the blow", room_=(.12, .3), fit=.7)
def _(r, k):
    y = []                                                                                                       # she shoves, and shoves again, and every shove sends more stones down her back
    for i, (t, w, q, d) in enumerate([(0, 14, .62, .15), (.21, 4, .66, .20), (.45, 16, .80, .25)]):
        shove = earth(w, near(r, q), lo=130, hi=(1500, 2400, 3800)[i])[:int(d * SR)]; g = (-9, -4, 0)[i]
        y += [(t, env(shove, (0, .15), (.55, 1), (1, .35 if i < 2 else 1)), g), (t, skin(r, "L_HitMuted_v2_rr1", .8 + .1 * i, .07, hi=700), g - 7), (t + .05, stones(r, d + .02, (7, 13, 24)[i], 620, 2600, i == 2, .024), g + 1)]
    return mix(.71, *y, (.45, env(rake(r, .25, 700, 2600, 4)[::-1], (0, .1), (1, 1)), -3))


@sound("delve_blow", 2, db=-15, vol=3, voices=2, pitch=.05, when="one paw comes down", room_=(.16, .3), over=.78)
def _(r, k):
    claws = [(.012 + .017 * i + r.uniform(0, .008), dead(B.rib(r, .9, (0, 2, 1, 3)[(i + k) % 4]) if i % 2 else B.thigh(r, .9), .05), -2 - i) for i in range(4)]
    return mix(.7, (0, drum(r, ("hit_f", "hit_mf2")[k], 1.1, .26), 2), (0, skin(r, "L_HitMuted_v3_rr1", .95, .12), 2), *claws, (.01, fall(earth((14, 4)[k], .62, hi=4000), .7), 2), (.03, rake(r, .30, 420, 2600, 4), 0), (.08, stones(r, .4, 14, 420, 1700), -8), (.1, crumbs(r, .4, 26, 900, 4200), -12))


@sound("delve_hands_windup", 1, db=-16, vol=0, voices=1, pitch=.02, when="both her claws go up: 1.1 s until they come down", room_=(.12, .3), fit=1.1)
def _(r, k):
    at = [.0, .15, .235, .41, .50, .70, .765]; y = []                                                            # joint after joint, each a little higher, then all of them hold
    for i, t in enumerate(at):
        s = 1.75 * .84 ** i; d = (.13, .08, .15, .08, .17, .07, .12)[i]
        y += [(t, env(fray(r, d, (7, 5, 8, 5, 9, 4, 7)[i], s), (0, .4), (.8, 1), (1, .3)), -5 + .8 * i), (t + .8 * d, dead(B.rib(r, .9, min(4, i // 2 + i % 2)) if i % 2 else speed(B.thigh(r, .9), 1.0 + .13 * i), .04), -3 + .7 * i)]
    hold = mix(.36, *[(.055 * i, dead(fray(r, .07, 5, .74 * .90 ** i * r.uniform(.94, 1.06)), .06), -5 + 1.3 * i) for i in range(6)]); tight = env(ragged(r, cut(DRUM % "rub10", 1.4, 2.8, (3.0, 4.3), lo=420, hi=2600), 45), (0, .1), (.95, 1), (1, .7))
    return mix(1.12, *y, (.76, hold, 5), (.74, env(tight[:int(.35 * SR)], (0, .3), (1, 1)), 3), (0, env(ragged(r, tf_noise(r, 1.1, lambda t, f: bump(f, 170 + 90 * t, .5)), 15), (0, .02), (.6, .3), (.97, 1), (1, .7)), -3))


@sound("delve_hands", 2, db=-14.5, vol=3, voices=1, pitch=.04, when="both hands slap the ground, and the claws rake back", room_=(.18, .4), over=1.18)
def _(r, k):
    slap = lambda q, w: mix(.4, (0, drum(r, "hit_f", 1.15 * q, .22), 1), (0, skin(r, "L_HitMuted_v3_rr2", q, .12), 2), (0, fall(earth(w, .8 * q, lo=140), .7), 2), (0, thud(150, 62, .2, 40, 24), -2), (.004, env(band(white(r, .05), 500, 4200, 1), (0, 1), (.3, .4), (1, 0)), -4))
    gap = (.062, .085)[k]
    return mix(1.1, (0, slap(1.0, (24, 12)[k]), 3), (gap, slap(1.14, (20, 24)[k]), 1), ((.27, .30)[k], rake(r, .55, 360, 2100, 5), -4), ((.29, .32)[k], fall(earth((4, 2)[k], .34, hi=2200), .9), -5), (.33, stones(r, .5, 12, 350, 1300), -11), (.12, crumbs(r, .7, 30, 800, 3600), -13))


@sound("delve_shovel_windup", 1, db=-16, vol=0, voices=1, pitch=.02, when="she digs her claws in: 0.75 s until three lumps fly", room_=(.10, .25), fit=.75)
def _(r, k):
    n = int(.60 * SR); u = np.linspace(0, 1, n)
    bite = mix(.14, (0, fall(earth(21, .8, lo=500), 1), 0), (0, rake(r, .11, 1200, 4200, 3), 0), (0, dead(cut(ANVIL % "2_v2", .004, .2, .5, lo=300, hi=3800), .025), -9))
    gravel = np.zeros(n + SR // 10)
    for q in np.sort(r.beta(1.9, 1.0, 210)): put(gravel, dead(stone(r, 700 * 2.6 ** r.random() * (.8 + .7 * q), .010), .014), .59 * q, r.uniform(.1, 1) ** 1.8 * (.2 + .8 * q))
    drag = tf_noise(r, .60, lambda t, f: bump(f, 900 + 2100 * (t / .6) ** 1.4, .5) + .35 * bump(f, 420, .6))[:n]
    return mix(.77, (0, bite, -4), (.14, gravel[:n], 3), (.14, ragged(r, drag, 33) * (.12 + .88 * u ** 1.3), 1), (.14, env(ragged(r, cut(RATCHET % "2_Slow_rr1", 1.2, 1.9, (.7, 1.5), lo=500, hi=4000), 40)[:n], (0, .1), (1, 1)), -9))


@sound("delve_shovel", 2, db=-17, vol=4, voices=1, pitch=.04, when="three lumps of earth are in the air", room_=(.12, .25), over=.88)
def _(r, k):
    y = []
    for i, (t, w) in enumerate(zip([(0, .20, .47), (0, .29, .45)][k], [(4, 16, 2), (16, 12, 4)][k])):
        g = (0, -1.5, -3)[i]; q = (.8, .95, .88)[i]
        y += [(t, fall(earth(w, (near(r, 1.7 * q), 1.0 * q), lo=110, hi=5000), 1.0), g + 2), (t, rake(r, .09, 600, 2800, 4), g - 3), (t, skin(r, "L_HitMuted_v3_rr2", 1.25 * q, .07, hi=900), g), (t + .02, env(air(r, .14, [(0, 1100), (1, 420)], .55, (0, .6), (.15, 1), (1, 0)), (0, 1), (1, .3)), g - 6)]
    return mix(.8, *y, (.05, crumbs(r, .6, 28, 900, 4200), -12))


@sound("lump_lands", 4, db=-19, vol=0, voices=3, pitch=.07, when="one of her lumps bursts on the ground, up to three in 0.4 s", room_=(.10, .25), over=.58)
def _(r, k):
    w, w2, q, t = [(24, 25, .62, .07), (12, 19, .66, .11), (25, 13, .55, .05), (20, 5, .58, .09)][k]
    y = mix(.5, (0, fall(earth(w, near(r, q), hi=3600), .6), 2), (0, drum(r, "hit_mp1", 1.5, .08, hi=500), -6), (0, earth((21, 9, 21, 16)[k], .8, lo=500, hi=3400), -3), (0, squelch(r, .13, (900, 760, 1050, 840)[k], (260, 230, 300, 210)[k]), 0), (t, fall(earth(w2, .8, lo=180, hi=2600), .7), -4), (t + .08, stones(r, .16, 5, 380, 900), -11))
    drops(r, y, .06, .34, 9, 420, 1200, .20 * np.abs(y).max()); return y


@sound("delve_overtime", 1, db=-16, vol=0, voices=1, pitch=.01, when="once, below half her health: from now on she digs twice, and two moles are called", room_=(.12, .3), over=1.28)
def _(r, k):
    """She clocks in again. A lever, a ratchet that hesitates, ka-chunk, and a bell somebody has stuffed a sock into."""
    lever = mix(.18, (0, tock(r, "G3", .9, .05), 0), (0, dead(cut(ANVIL % "1_v2", .004, .3, .42, hi=3000), .035), -5), (.03, creak(r, .12, [40, 22], 1.0), -8))
    teeth = [(t, click(r, i, (.62, .72, .58, .80, .66, .75)[i]), -2 + .3 * i) for i, t in enumerate((.17, .235, .345, .385, .505, .56))]
    ka = mix(.12, (0, boards(r, "C4", .9, .04), 0), (0, dead(cut(ANVIL % "3_v2", .004, .3, .5, hi=3500), .03), -3))
    chunk = mix(.4, (0, boards(r, "G3", .6, .10), 1), (0, drum(r, "hit_mf1", 1.3, .18), 0), (0, dead(cut(ANVIL % "2_v3", .004, .4, .34, hi=3200), .06), 0), (0, click(r, 1, .5), -2))
    bell_ = mix(.2, (0, dead(cut(CHIME % "E4_ff_rr2", 0, .5, .74, hi=2600), .10), 0), (0, dead(cut(ANVIL % "3_v2", .004, .4, .61, hi=3000), .08), 0), (0, tock(r, "C5", .8, .03), -2))
    return mix(1.2, (0, lever, 2), *teeth, (.70, ka, 0), (.775, chunk, 4), (.93, bell_, -3), (1.0, fall(ragged(r, cut(RATCHET % "2_Slow_rr1", 2.0, 2.16, .8, lo=300, hi=3000), 40)), -13))


def squeak(r, up, d=.10, k=1.0):
    """A dry pin in a dry eye: skin rubbed on skin, played fast, there and back."""
    x = cut(DRUM % "rub10", r.uniform(1.0, 2.4), 3.4, (6.5 * k, 8.6 * k) if up else (8.0 * k, 5.8 * k), lo=700, hi=3600)[:int(d * SR)]
    x = ragged(r, x * np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, 24), r.uniform(.1, 1, 24)), 110, 1.2); y = tf_noise(r, d, lambda t, f: bump(f, 1500 * k, .35))[:len(x)]
    return env(x / np.std(x) + .5 * y[:len(x)] / np.std(y), (0, 0), (.12, 1), (.6, .5), (1, 0))


@sound("delve_stunned", 2, db=-18, vol=0, voices=1, pitch=.03, when="under the roof or with her nose against rock: she sits down for 3 s", room_=(.14, .3), over=1.58)
def _(r, k):
    helmet = lambda q: mix(.14, (0, dead(cut(ANVIL % ("1_v3", "3_v3")[k], .004, .4, .36 * q, hi=2600), .055), 0), (0, tock(r, "C4", .85 * q, .045), 0), (0, skin(r, "S_HitMuted_v3_rr2", .9 * q, .06), -2))
    sits = mix(.4, (0, drum(r, "hit_mf2", 1.2, .24, hi=600), 0), (0, skin(r, "L_HitMuted_v3_rr2", .8, .12, hi=900), 0), (0, fall(earth((4, 14)[k], .55, hi=1800), .7), 0))
    t = [(.24, .41, .66, .99, 1.33), (.27, .49, .70, 1.07, 1.36)][k]                                              # the lamp: each way a little longer
    return mix(1.5, (0, helmet(1.0), 3), ((.10, .08)[k], sits, 2), ((.17, .20)[k], helmet(1.18), -5), *[(q, squeak(r, i % 2 == 0, .07 + .010 * i, (1.0, .9)[k] * (1 - .04 * i) * r.uniform(.88, 1.12)), -4 - 1.6 * i) for i, q in enumerate(t)], *[(q + .06, click(r, i, .55), -14 - 1.5 * i) for i, q in enumerate(t[:4])], (.12, crumbs(r, .4, 18, 700, 3000), -13))


@sound("delve_hurt", 4, db=-16, vol=-1, voices=3, pitch=.05, when="the shovel hits her, at most four times a second", room_=(.10, .25), over=.58)
def _(r, k):
    bone = [B.rib(r, .9, 0), B.pelvis(r, .9), B.thigh(r, .9), speed(B.jaw(r, .9), .85)][k]
    return mix(.5, (0, drum(r, ("hit_mf1", "hit_mf2", "hit_mp1", "hit_mf1")[k], (1.35, 1.5, 1.3, 1.6)[k], .20, hi=700), 1), (0, skin(r, f"L_HitMuted_v3_rr{1 + k % 2}", (.9, 1.0, .82, 1.1)[k], .10, hi=1600), 1), (.002, dead(bone, .07), 4), ((.045, .06, .038, .052)[k], dead(B.rib(r, .8, (2, 0, 3, 1)[k]), .045), -2),
               (0, env(band(white(r, .10), 350, 2200, 1), (0, 1), (.3, .4), (1, 0)), -5), (.03, fall(earth((25, 5, 23, 19)[k], .75, hi=2400), .8), -7))


@sound("delve_die", 1, db=-16, vol=0, voices=1, pitch=.01, when="she falls into loose earth, her tools after her, the lamp last", room_=(.18, .4), over=2.98)
def _(r, k):
    body = mix(.9, (0, drum(r, "hit_ff", .95, .40, hi=900), 2), (0, skin(r, "L_HitMuted_v3_rr1", .75, .16, hi=1400), 1), (0, fall(earth(4, .42, hi=2600), .7), 2), (.02, dead(B.thigh(r, 1), .09), -2), (.05, rake(r, .4, 300, 1300, 4), -5), (.27, drum(r, "hit_mf1", 1.05, .25, hi=600), -5), (.27, fall(earth(12, .5, hi=1800), .7), -4))
    pick = mix(.3, (0, dead(cut(ANVIL % "2_v3", .004, .4, .47, hi=4200), .07), 0), (0, tock(r, "G3", 1.0, .06), 1), (.10, dead(cut(ANVIL % "2_v2", .004, .3, .55, hi=3800), .035), -7), (.115, tock(r, "C4", 1.0, .04), -7))
    spade = mix(.3, (0, dead(cut(ANVIL % "3_v3", .004, .4, .38, hi=3600), .08), 0), (0, skin(r, "S_HitMuted_v3_rr1", 1.0, .06), 0), (.075, fall(earth(21, .8, lo=400), .9), -8))
    helmet = mix(.2, (0, dead(cut(ANVIL % "1_v2", .004, .3, .34, hi=2400), .05), 0), (0, tock(r, "C4", .7, .05), 0))
    at = 1.98 + uneven(r, 9, .04, .17, .50); at = at[at < 2.66]                                                    # the lamp rolls, and comes to rest on a stone
    lamp = [(t, mix(.06, (0, dead(cut(ANVIL % "3_v1", .004, .2, near(r, .8, .12), lo=350, hi=3200), .022), 0), (0, tock(r, "C5", r.uniform(.7, 1.0), .02), -1)), -10 - .7 * i) for i, t in enumerate(at)]
    roll_ = fall(ragged(r, cut(RATCHET % "2_Slow_rr1", 2.4, 2.75, (.62, .36), lo=250, hi=1800), 24), .8)
    return mix(2.9, (0, body, 4), (.08, stones(r, .7, 20, 380, 1400), -8), (.1, crumbs(r, .9, 34, 800, 3400), -14), (.83, pick, -3), (1.22, spade, -5), (1.61, helmet, -8), (1.95, roll_, -15), *lamp, (at[-1] + .16, dead(stone(r, 520, .02), .03), -13))


# ---------- the door and the tins
@sound("night_door", 2, db=-17, vol=0, voices=1, pitch=.03, when="through the round door, in and out", room_=(.16, .4), over=1.38)
def _(r, k):
    n = int(1.0 * SR); u = np.linspace(0, 1, n)
    slab = ragged(r, tf_noise(r, 1.0, lambda t, f: bump(f, 150 - 40 * t, .6) + .5 * bump(f, 430 - 150 * t, .7) + .12 * bump(f, 1500, .7))[:n], 12, 1.0)
    wood_ = ragged(r, cut(DRUM % "rub10", (.4, 1.0)[k], (.4, 1.0)[k] + 1.6, (2.1, 1.35), lo=170, hi=1600)[:n], 22)
    lumps = [(t, mix(.2, (0, skin(r, "L_HitMuted_v3_rr2", .8, .10, hi=800), 0), (0, tock(r, "G3", .65, .05), -3)), -3 - 2 * i) for i, t in enumerate([(.13, .34, .47, .79), (.18, .29, .58, .74)][k])]      # it is not quite round
    plate = [(t, dead(cut(ANVIL % ("1_v1", "3_v1")[k], .004, .2, near(r, .95), lo=600, hi=4500), .02), g) for t, g in [((.27, -11), (.335, -15), (.70, -13), (1.03, -12), (1.075, -17)), ((.22, -13), (.52, -11), (.555, -16), (.98, -12), (1.07, -16))][k]]
    return mix(1.3, (0, boards(r, "G3", .62, .09), 2), (0, fall(earth(4, .7, hi=2200), .8), -2), (0, fall(slab, .7), 1), (.03, fall(wood_, .7), -1), (.02, fall(creak(r, .7, (17, 28, 12), 2.1), .7), -5), *lumps, (.05, crumbs(r, .9, 34, 600, 2800), -11), *plate, (1.0, boards(r, "C4", .55, .06), -6))


@sound("tin_taken", 2, db=-19, vol=0, voices=1, pitch=.04, when="a lunch tin is his; now they smell him from further off", room_=(.10, .25), over=.88)
def _(r, k):
    lid_ = mix(.2, (0, dead(sheet(r, (520, 610)[k], .12, .8, .4), .06), 0), (0, dead(cut(ANVIL % ("3_v2", "1_v3")[k], .004, .3, (.62, .7)[k], hi=4200), .045), -2), (0, tock(r, "C5", .8, .035), -1))
    slide = ragged(r, tf_noise(r, .20, lambda t, f: bump(f, 1500 - 2400 * t, .5) + .3 * bump(f, 520, .5)), 55, 1.1)
    inside = mix(.12, (0, dead(sheet(r, (430, 480)[k], .08, .8, .2), .035), -4), (0, skin(r, "S_HitMuted_v3_rr2", 1.2, .05), 0), (0, earth(23, .8, lo=250, hi=2200), -2))
    return mix(.8, (0, lid_, 2), ((.085, .11)[k], dead(sheet(r, 700, .06, .8, .5), .03), -7), ((.20, .24)[k], fall(slide, .6), -5), ((.37, .43)[k], inside, -5), ((.50, .54)[k], inside * .6, -13))


NAMES = [n for n, e in BOOK.items() if e["fn"] and e["fn"].__module__ == __name__]


def entries(names):
    """Only their own lines, everything else in sounds.json stays as it is. Loudness as in make_sfx.py. The same lines alone go into entries.json."""
    path = os.path.join(OUT, "sounds.json"); J = json.load(open(path, encoding="utf8"))
    for n in names:
        e = BOOK[n]; fs = [next(f for x in (".ogg", ".wav") if os.path.exists(os.path.join(OUT, f := f"{n}_{k + 1}{x}"))) for k in range(e["takes"])]
        xs = [load(os.path.join(OUT, f))[0] for f in fs]; short = np.mean([e["db"] - loudest(x) for x in xs]); peak = max(20 * np.log10(np.abs(x).max()) for x in xs)
        vol = round(float(e["vol"] + max(0, min(short, 1 - peak - e["vol"]))), 1) if short > 1 else e["vol"]
        J[n] = dict(group="dungeons", takes=fs, volume_db=vol, pitch=[round(1 - e["pitch"], 3), round(1 + e["pitch"], 3)], max_at_once=e["voices"], loop=False, seconds=round(max(len(x) for x in xs) / SR, 2), when=e["when"])
        if e["fit"]: J[n] |= dict(move_seconds=e["fit"], warning=True)
        if n in ("dig_far", "delve_rumbles", "delve_digs"): J[n]["carries"] = 2.0      # heard from twice as far: whoever digs must be heard before he is there
    save = lambda p, d: json.dump(d, open(p, "w", encoding="utf8", newline="\n"), indent="\t", ensure_ascii=False)
    save(path, J); save(os.path.join(os.environ.get("SOUND_WORK", HERE), "entries.json"), {n: J[n] for n in NAMES if n in J})


if __name__ == "__main__":
    import sys
    names = [n for n in NAMES if n in sys.argv[1:] or len(sys.argv) < 2]; build(names); entries(names); print(len(names), "sounds")
