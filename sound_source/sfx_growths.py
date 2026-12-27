"""What grew on him in BETA 1.3, the five relics that came with it, and the tank of compost tea on his back. The first effects cut from recordings:
mud, drums, wood, an anvil, plucked strings, all CC0. No recording goes into the game as it is.
SOUND_RECORDINGS names the folder that holds `mud_sounds` and `instruments`; without it nothing here can be made again.
python sfx_growths.py [names]   makes them all or only these, and writes their own entries in sounds.json, no others"""
from sfx_core import *

RAW = {}
MUD = "mud_sounds/mud_%02d.ogg"
VCSL, VSCO = "instruments/VCSL/", "instruments/VSCO-2-CE/"
RATCHET = VCSL + "Idiophones/Struck Idiophones/Ratchet/Ratchet%s_Mid.wav"
ANVIL = VCSL + "Idiophones/Struck Idiophones/Anvil/Anvil_Hit%s_rr1_Mid.wav"
CHIME = VCSL + "Idiophones/Struck Idiophones/Tubular Bells 1/chimes_%s.wav"
FRAME = VCSL + "Membranophones/Struck Membranophones/Frame Drum/HDrum%s_Sum.wav"
DRUM = VCSL + "Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_%s.wav"
WOOD = VSCO + "Percussion/Xylo/Xylo_Medium_%s_ff_01_far.wav"
PIZZ = VSCO + "Strings/Solo Violin/Pizz/LLVln_Pizz_%s.wav"


def cut(name, a=0.0, b=None, k=1.0, lo=None, hi=None, up=.002, down=.03, back=False):
    """A piece of a recording from second a to b, played k times faster; k = (from, to) lets it speed up or run down on the way."""
    if name not in RAW:
        RAW[name] = load(os.path.join(os.environ["SOUND_RECORDINGS"], name)).mean(0)
    x = RAW[name][int(a * SR):None if b is None else int(b * SR)]
    if back: x = x[::-1]
    if np.ndim(k):
        at = [0.0]
        while at[-1] < len(x) - 1: at.append(at[-1] + k[0] * (k[1] / k[0]) ** (at[-1] / len(x)))
        x = np.interp(at[:-1], np.arange(len(x)), x)
    else:
        x = speed(lowpass(x, .45 * SR / k, 4) if k > 1.2 else x, k)
    if lo: x = highpass(x, lo)
    if hi: x = lowpass(x, hi)
    return fades(x, up, min(down, len(x) / SR / 2))


mud = lambda i, *a, **o: cut(MUD % i, *a, **o)
near = lambda r, k=1.0, by=.04: k * (1 + r.uniform(-by, by))       # no two of a kind at the same speed


def dead(x, t):
    """A hand on it: whatever rings is gone after t seconds."""
    x = x[:int(2.2 * t * SR)]
    return fades(x * np.exp(-6.91 * np.arange(len(x)) / SR / t), .0008, .01)


def tock(r, bar, k=1.0, t=.05):
    """A bar of wood, choked before it can become a note, and something duller struck with it."""
    x = dead(cut(WOOD % bar, 0, .3, near(r, k)), t); y = dead(cut(FRAME % "S_HitMuted_v3_rr1", 0, .3, near(r, 1.5 * k), lo=250), t)
    return mix(len(x) / SR + .02, (0, x, -3), (0, y, 0))


def click(r, which=0, k=1.0):
    """One tooth of the ratchet."""
    a = [(.004, .042), (.053, .095), (.115, .16), (.18, .225)][which % 4]
    return cut(RATCHET % "2_Slow_rr1", *a, k=near(r, k), lo=300, hi=7500, down=.02)


# ---------- growths
@sound("gob_lands", 4, db=-24, vol=-5, voices=3, pitch=.06, when="_run_gobs(): a hot gob of mulch lands, up to three times a second", room_=(.06, .2), over=.36)
def _(r, k):
    i, a, b, q = [(24, 0, .11, .92), (20, .09, .23, 1.15), (25, .055, .125, .95), (12, .10, .24, 1.2)][k]
    hiss = cut(MUD % (7, 21, 9, 7)[k], *((.03, .20), (.01, .10), (.10, .27), (.05, .19))[k], k=near(r, (1.0, .6, 1.0, .85)[k]), lo=2600, hi=8500, up=.015, down=.10)
    return mix(.32, (0, mud(i, a, b, near(r, q), lo=110, hi=5200), 0), (.03, hiss, -13), (.0, thud(190, 95, .07, 40, 50), -9))


@sound("slop_wave", 3, db=-17, vol=-3, voices=1, when="slop(): every third swing without letting go, a whole wave of hot mulch", room_=(.10, .3), over=.95)
def _(r, k):
    one, two, late = [(4, 2, 17), (2, 4, 20), (4, 16, 19)][k]
    long_ = {4: (.02, .24), 2: (.02, .22), 16: (.15, .36)}; end = {17: (.27, .40), 20: (.09, .32), 19: (.05, .16)}
    flung = env(mud(one, *long_[one], k=(near(r, .95), .5), lo=90, hi=7500, up=.006), (0, .8), (.10, 1), (.45, .7), (1, 0))          # it leaves the shovel at once, bright, and runs out dark
    slap = mix(.2, (0, mud((20, 12, 25)[k], *((.09, .20), (.10, .21), (.06, .13))[k], k=near(r, .75), hi=6000), 0), (0, dead(cut(DRUM % "hit_mp1", 0, .4, 1.5, hi=600), .16), -3))
    back = env(mud(two, *long_[two], k=(near(r, .7), .42), hi=2600, up=.05), (0, .15), (.35, 1), (1, 0))
    steam = env(mud(7, .02, .21, near(r, .42), lo=2200, hi=8000), (0, 1), (.4, .6), (1, 0))
    y = mix(.9, (0, slap, 3), (.012, flung, 1), (.24, back, -5), (.42, mud(late, *end[late], k=near(r, .7), hi=3000), -7), (.05, steam, -10))
    drops(r, y, .3, .8, 9, 420, 1300, .12 * np.abs(y).max()); return y


@sound("puncture", 3, db=-17.5, vol=-3, voices=1, when="whistle(): a blow goes into the swollen waistcoat and the wind whistles out", room_=(.14, .3), over=1.0)
def _(r, k):
    d = (.56, .62, .52)[k]; n = int(d * SR)
    path = [[(0, 1500), (.10, 2350), (.55, 1650), (1, 700)], [(0, 1700), (.08, 2100), (.42, 1250), (.50, 1900), (1, 640)], [(0, 1300), (.14, 2650), (.35, 1950), (.7, 1500), (1, 820)]][k]
    f = glide(r, n, path, .025, .014); u = np.linspace(0, 1, n)
    flap = np.clip(1 + (.25 + .55 * u) * sway(15 + 9 * u, n, r), .08, 2)                            # the lips of the hole flutter, the more the less wind there is
    c = np.interp(np.linspace(0, 1, 400), u, f)
    wind = tf_noise(r, d, lambda t, q: bump(q, np.interp(t / d, np.linspace(0, 1, 400), c), .085) + .35 * bump(q, 2.03 * np.interp(t / d, np.linspace(0, 1, 400), c), .12) + .05 * bump(q, 3800, .8))[:n]
    body = env((wind / np.std(wind) + .55 * hum(f, 1.0, r)) * flap, (0, 0), (.05, 1), (.6, .75), (.9, .35), (1, 0))
    skin = cut(DRUM % "rub10", 1.15 + .2 * k, 2.3 + .2 * k, (5.2, 3.0), lo=420, hi=3000, up=.02, down=.1)       # leather giving way
    slap = mix(.14, (0, dead(cut(FRAME % f"S_HitMuted_v3_rr{1 + k % 2}", 0, .3, near(r, 1.1)), .09), 0), (0, dead(cut(FRAME % "L_HitMuted_v3_rr2", 0, .3, near(r, 1.4), hi=1500), .08), -3))
    return mix(.8, (0, slap, -4), (.03, body, 3), (.05, env(skin * np.clip(1 + slow_noise(r, len(skin), 60), 0, 3), (0, 0), (.2, 1), (1, .2)), -13), (d - .02, dead(cut(FRAME % "S_HitMuted_v3_rr2", 0, .2, near(r, 1.9), lo=300), .035), -12))


@sound("vermin_dozes", 3, db=-26, vol=-4, voices=2, pitch=.07, when="doze(): vermin falls asleep on its feet", room_=(.08, .25), over=.85)
def _(r, k):
    hi, lo = [(390, 190), (335, 170), (440, 225)][k]
    sigh = throat(r, .60, [(0, hi * .92), (.16, hi), (.55, .72 * hi), (1, lo)], [["eh", "uh", "mm"], ["ah", "oo", "mm"], ["ee", "uh", "oo"]][k], .62, .75, .10, 14, shape=((0, 0), (.18, 1), (.5, .6), (1, 0)))
    lips = env(band(white(r, .16), 500, 2600, 1) * np.clip(.4 + sway(17, int(.16 * SR), r), 0, 2), (0, 0), (.3, 1), (1, 0))
    return mix(.8, (0, sigh, 0), (.02, air(r, .5, [(0, 1500), (1, 520)], .5, (0, 0), (.25, 1), (1, 0)), -9), (.56, lips, -13))


@sound("flower_bites", 4, db=-24, vol=-5, voices=2, pitch=.05, when="lie(): the Snapdragons bite, once a second while he lies there", room_=(.05, .2), over=.24)
def _(r, k):
    q = (1.0, 1.16, .9, 1.07)[k]; gap = (.016, .022, .013, .026)[k]
    return mix(.16, (0, click(r, k, .8 * q), -4), (gap, tock(r, ("G5", "C6", "G5", "C5")[k], (1.1, .95, 1.25, 1.6)[k], .03), 0), (gap, click(r, k + 1, .62 * q), -2), (gap + .018, click(r, k + 2, 1.3), -11))


@sound("turnip_up", 3, db=-19, vol=-5, voices=2, pitch=.05, when="_call_volunteers(): a small turnip pulls itself out of the earth", room_=(.14, .25), over=.75)
def _(r, k):
    pull = [mud(13, .02, .125, (near(r, .8), 1.4), hi=4000), mud(16, .15, .25, (near(r, .75), 1.3), hi=4000), mud(12, .04, .14, (near(r, .85), 1.5), hi=4500)][k]
    pop = [mud(15, .085, .13, near(r, .62)), mud(6, .05, .085, near(r, .55)), mud(3, .158, .22, near(r, 1.35), lo=150)][k]
    a = .115; s = (.13, .105, .12)[k]
    foot = lambda i: mix(.09, (0, mud((5, 23)[i % 2], *((.07, .13), (.04, .08))[i % 2], k=near(r, 1.35), lo=200, hi=5000), 0), (0, dead(cut(FRAME % "S_HitMuted_v3_rr2", 0, .2, near(r, 1.7)), .035), -2))
    return mix(.5, (0, pull, -5), (a, pop, 2), (a, thud(260, 130, .06, 45, 50), -6), (a + .02, crumbs(r, .16, 16, 1100, 4500), -14), (a + .10, foot(k), -7), (a + .10 + s, foot(k + 1), -9))


def fray(r, d, n, size):
    """A stem pulled tight, fibre by fibre: creak() gives way so evenly that it buzzes, here no two gaps are alike."""
    gaps = np.geomspace(.007, .046, n) * r.uniform(.85, 1.15, n); r.shuffle(gaps); at = np.cumsum(gaps); at = (at * d * .93 / at[-1] * SR).astype(int)
    x = np.zeros(int(d * SR)); x[at] = r.uniform(.3, 1, n)
    return mode_filter(lowpass(x, 5000, 1), np.array([310, 540, 870, 1450, 2300]) / size, [.03, .028, .02, .014, .009], [.8, .9, 1, .7, .4]) * 30


@sound("bed_holds", 3, db=-25, vol=-4, voices=2, pitch=.05, when="_run_beds(): vermin steps into the flower bed and is held", room_=(.14, .2), over=.70)
def _(r, k):
    n = int(.24 * SR); leaf = tf_noise(r, .24, lambda t, f: bump(f, 2300 - 2600 * t, .75))[:n] * np.clip(slow_noise(r, n, 55) * 1.3 + .15, 0, 3)
    stem = cut(DRUM % "rub10", 1.72 + .12 * k, 2.42 + .12 * k, ((2.3, 3.9), (2.0, 3.6), (2.6, 4.2))[k], lo=300, hi=2600, up=.05, down=.02)
    fibre = fray(r, .25, (9, 8, 10)[k], (.75, .85, .68)[k])
    return mix(.45, (0, env(leaf, (0, 0), (.12, 1), (.6, .5), (1, 0)), 0), (0, mud((9, 16, 7)[k], *((.12, .24), (.22, .36), (.05, .17))[k], k=near(r, .8), lo=900, hi=5000, up=.01, down=.08), -7),
               (.10, env(stem * np.clip(1 + slow_noise(r, len(stem), 70), 0, 3), (0, .1), (.8, 1), (1, 0)), -11), (.09, env(fibre, (0, .3), (1, 1)), -3), (.355, tock(r, "C5", 1.1, .022), -9))


@sound("unseen_blow", 2, db=-17, vol=-3, voices=2, when="_swing_shovel(): Nightshade doubles the first blow against somebody who has not noticed him; on top of the ordinary hit", room_=(.14, .3), over=.75)
def _(r, k):
    low = dead(cut(DRUM % ("hit_mf1", "hit_mf2")[k], 0, .5, near(r, 1.35), hi=420), .30)
    return mix(.5, (0, low, 0), (0, dead(cut(FRAME % f"L_HitMuted_v3_rr{k + 1}", 0, .4, near(r, 1.05), hi=1100), .16), 2), (.004, dead(cut(FRAME % f"S_HitMuted_v3_rr{k + 1}", 0, .3, near(r, .7), hi=900), .12), 1), (.01, mud(14, .245, .30, near(r, .55), hi=700), -3),
               (.135, lowpass(plank(r, (118, 104)[k], .13, .5), 1100), -4), (.135, dead(cut(FRAME % "L_HitMuted_v3_rr1", 0, .3, near(r, .8), hi=700), .12), -5))          # and a knock from under some lid answers


@sound("arm_throws", 3, db=-16, vol=-2, voices=2, when="throw(): the shovel catches vermin in full flight and sends it off", room_=(.14, .3), over=.95)
def _(r, k):
    n = int(.46 * SR); u = np.linspace(0, 1, n)
    crack = mix(.2, (0, dead(cut(ANVIL % ("2_v3", "3_v3", "1_v3")[k], .004, .3, near(r, (.62, .55, .6)[k]), hi=6500), .07), -4), (0, tock(r, ("G3", "C4", "G3")[k], (1.0, .8, 1.15)[k], .09), 0), (0, dead(cut(FRAME % f"L_HitMuted_v3_rr{1 + k % 2}", 0, .4, near(r, 1.1)), .14), 1))
    spin = air(r, .46, [(0, 900), (.2, 1500), (1, 420)], .45, (0, 0), (.1, 1), (.5, .6), (1, 0))[:n]
    turns = np.clip(.45 + .8 * sway((11.5, 10, 13)[k] - 3 * u, n, r), .04, 2)                       # over and over, and further away each time
    tail = env(mud((16, 4, 16)[k], .16, .38, near(r, .6), lo=250, hi=2600), (0, .2), (.3, 1), (1, 0))[:n]; tail = tail * turns[:len(tail)]
    return mix(.7, (0, crack, 2), (.05, spin * turns, -2), (.06, tail, -7), (.02, crumbs(r, .2, 12, 1200, 4500), -14))


@sound("undertow", 3, db=-20, vol=-3, voices=1, pitch=.03, when="pull_up(): the dash ends and vermin come sliding after", room_=(.14, .25), over=.75)
def _(r, k):
    stop = (.31, .34, .285)[k]; n = int(stop * SR)
    stones = cut(RATCHET % ("1_Slow_rr1", "1_Fast_rr1", "2_Fast_rr1")[k], (.4, 1.2, 2.6)[k], (.4, 1.2, 2.6)[k] + .2, (.8, .34), lo=180, hi=1500)[:n]
    earth = mud((16, 2, 9)[k], *((.14, .36), (.08, .22), (.06, .26))[k], k=(near(r, .85), .5), hi=2800, up=.01)[:n]
    heap = mix(.2, (0, mud((3, 14, 5)[k], *((.158, .26), (.24, .33), (.07, .15))[k], k=near(r, .85), hi=3500), 0), (0, dead(cut(FRAME % "L_HitMuted_v3_rr2", 0, .3, near(r, 1.2), hi=1200), .10), -2))
    brake = lambda x: env(x, (0, .3), (.10, 1), (.45, .6), (.9, .2), (1, 0))                       # it brakes and dies down: something that swells and then strikes is a warning
    return mix(.52, (0, brake(earth), 0), (0, brake(stones), -4), (0, brake(crumbs(r, stop, 50, 450, 2200)[:n]), -6), (stop - .015, heap, -4), (stop + .03, crumbs(r, .14, 9, 900, 3600), -13))


@sound("quills_out", 3, db=-20, vol=-3, voices=1, when="set_off(): all his quills leave his back at once", room_=(.14, .22), over=.60)
def _(r, k):
    count = (7, 6, 8)[k]; at = np.cumsum(np.r_[0, np.exp(r.normal(0, .75, count - 1))]); at *= (.17, .15, .19)[k] / at[-1]
    names = r.permutation(["A5_p_RR1", "E6_f_RR2", "G5_p_RR2", "C7_f", "A6_f_RR1", "E5_p_RR1", "E6_f_RR1", "G5_f_RR2"])[:count]
    quill = lambda i, s: mix(.09, (0, dead(cut(PIZZ % s, 0, .25, r.uniform(.8, 1.3), lo=500), r.uniform(.035, .06)), 0), (0, click(r, i, r.uniform(1.0, 1.7)), -5))
    fan = cut(RATCHET % ("1_Crank_rr1", "2_Crank_v1_rr1", "1_Crank_rr3")[k], .005, .10, near(r, .8), lo=700, hi=7000)
    return mix(.36, (0, fan, -5), *[(t, quill(i, s), -1 - 3 * r.random()) for i, (t, s) in enumerate(zip(at, names))], (.02, env(air(r, .2, [(0, 1300), (1, 3000)], .5), (0, 0), (.3, 1), (1, 0)), -13))


@sound("quills_back", 3, db=-21, vol=-4, voices=2, when="pass_by(): the quills are pulled out of vermin again", room_=(.14, .2), over=.55)
def _(r, k):
    pull = cut(RATCHET % ("2_Crank_v1_rr2", "1_Crank_rr1", "2_Crank_v1_rr1")[k], .01, .15, (.8, 1.35), lo=400, hi=6000, up=.012, down=.005, back=True)
    at = np.r_[0, np.sort(r.uniform(.05, .17, 2 + k % 2))]; names = r.permutation(["A5_f_RR1", "E5_f_RR2", "G5_f_RR1", "C5_f_RR1"])
    back = lambda i: cut(PIZZ % names[i], .015, .055, near(r, 1.0 + .16 * i), lo=350, back=True, up=.008, down=.002)      # swells, and snaps out
    pip = lambda i: mud((15, 6, 1)[(i + k) % 3], *((.085, .115), (.05, .08), (.31, .335))[(i + k) % 3], k=near(r, (.9, .8, .6)[(i + k) % 3]), lo=300)
    return mix(.32, (0, env(pull, (0, .35), (.85, 1), (1, .3)), -3), *[x for i, t in enumerate(at) for x in ((t, back(i), -6), (t + .034, pip(i), 0))])


# ---------- relics
@sound("safety_bell", 2, db=-18, vol=-2, voices=1, pitch=.02, when="ring_bell(): the Safety Bell rings where his last dash began, once each time he lies down", room_=(.20, .5), over=3.1)
def _(r, k):
    """One small cracked bell, jerked by a cord: it hurries, drags, and gives up."""
    at = [[0, .31, .55, .97, 1.30, 1.83, 2.42], [0, .24, .63, .92, 1.45, 1.79, 2.38]][k]; loud = [0, -1.5, -1, -4, -5.5, -9, -13]
    def stroke(i):
        n = int(.62 * SR); t = tt(.62)[:n]; q = (1.02, .90)[k] * r.uniform(.98, 1.02); q = (q * 1.012, q * .99)
        x = cut(CHIME % "E4_ff_rr2", 0, 1.0, q); y = cut(CHIME % "C4_ff_rr2", 0, 1.0, q[1] * (1.335, 1.41)[k]); z = cut(ANVIL % "2_v3", .004, .5, .52 * q[0], hi=5500)
        ring = (x[:n] / np.std(x[:4000]) + .7 * y[:n] / np.std(y[:4000])) * np.exp(-6.91 * t / (.62 if i % 2 else .52))
        crack = np.clip(sway(63, n, r) + .1, 0, 1) * np.exp(-t / .07)                               # the two lips of the crack chatter
        buzz = band(np.tanh(2.5 * ring / np.abs(ring).max()), 1400, 6500, 1)
        return mix(.62, (0, ring * (1 - .35 * np.clip(sway(29, n, r), 0, 1) * np.exp(-t / .2)), 0), (0, buzz * crack, (-3, 0)[k]), (0, dead(z, .06), -4), (0, tock(r, "G5", .8, .02), -10))
    cord = mix(.2, (0, creak(r, .16, [20, 45, 30], 1.1), 0))
    return mix(3.1, *[(t + .01, stroke(i), g) for i, (t, g) in enumerate(zip(at, loud))], *[(max(0, t - .12), cord, g - 17) for t, g in list(zip(at, loud))[1::2]])


@sound("return_to_sender", 3, db=-22, vol=-3, voices=1, when="_send_back() and _bat_shell() with Return to Sender: one flies back as three; on top of the batted sound", room_=(.14, .2), over=.50)
def _(r, k):
    at = [(0, .062, .148), (0, .085, .139), (0, .050, .122)][k]
    tick = lambda i: mix(.1, (0, tock(r, ("C6", "G6", "C6")[(i + k) % 3], (.86, .71, 1.13)[(i + k) % 3], .028), 0), (0, dead(cut(ANVIL % ("3_v2", "2_v2", "1_v2")[(i + k) % 3], .004, .2, near(r, .8)), .03), -8), (0, click(r, i + k, 1.2), -3))
    return mix(.3, *[(t, tick(i), (0, -2.5, -1)[i]) for i, t in enumerate(at)])


@sound("wheel_rolls", 3, db=-19, vol=-4, voices=1, when="_roll_over(): the Hearse Wheel has run over enough mulch for another dash", room_=(.14, .25), over=.75)
def _(r, k):
    d = .34; n = int(d * SR); bump_at = (.12, .15, .10)[k]
    spokes = cut(RATCHET % "2_Slow_rr1", (1.0, 2.2, 3.4)[k], (1.0, 2.2, 3.4)[k] + .33, (.42, 1.05), lo=160, hi=3000)[:n]
    rumble = cut(DRUM % "rub10", (.5, .8, .3)[k], (.5, .8, .3)[k] + 1.1, (2.4, 4.2), lo=170, hi=1500)[:n]
    axle = creak(r, .2, [26, 48, 88], (.95, .85, 1.05)[k])
    over = mix(.16, (0, tock(r, "G3", (.8, .72, .88)[k], .06), 0), (0, dead(cut(FRAME % "L_HitMuted_v3_rr1", 0, .3, near(r, 1.25)), .09), 1), (0, stone(r, 520, .02), -7))
    up = [(d - .10, tock(r, "C4", 1.0, .035), -5), (d - .035, tock(r, "C4", 1.32, .035), -3), (d + .02, tock(r, "C4", 1.75, .04), -2)]     # the last spokes, each a little higher: again
    return mix(.46, (0, env(rumble * np.clip(1 + slow_noise(r, len(rumble), 45), 0, 3), (0, .2), (.4, 1), (1, .3)), -8), (0, env(spokes, (0, .4), (1, 1)), -3), (bump_at, over, 1), (bump_at + .02, axle, -8), *up)


@sound("coat_lies", 2, db=-25, vol=-3, voices=1, when="leave_coat(): he gets up and the coat stays where it is", room_=(.14, .25), over=.85)
def _(r, k):
    y = []
    for i, (t, c, g) in enumerate([[(0, 1300, -2), (.13, 900, 0), (.29, 620, -2)], [(0, 1100, 0), (.17, 1000, -3), (.27, 560, 0)]][k]):       # one fold after the other
        d = r.uniform(.17, .23); n = int(d * SR)
        fold = tf_noise(r, d, lambda q, f: bump(f, c * (1 - .45 * q / d), .55) + .25 * bump(f, 3.1 * c, .4))[:n] * np.clip(.35 + .9 * slow_noise(r, n, 34), 0, 2.5)
        y.append((t, env(fold, (0, 0), (.22, 1), (.5, .5), (1, 0)), g))
    return mix(.6, *y, (.01, cut(DRUM % "rub10", .2, .9, (3.0, 1.8), lo=200, hi=900, up=.06, down=.2), -9), (.40, dead(cut(FRAME % "L_HitMuted_v2_rr1", 0, .4, .95, lo=90, hi=900), .16), -3), (.42, ticks(r, .1, [0, .03], 900, 1500, .012, .5), -15))


@sound("front_turns", 3, db=-22.8, vol=.8, voices=2, when="_run_darts() and _run_blasts() with the Starched Front: something bounces off his shirt in a dash", room_=(.14, .2), over=.50)
def _(r, k):
    board = cut(WOOD % ("C4", "G3", "C4")[k], 0, .3, near(r, (.55, .74, .62)[k]), hi=1900)
    chest = lambda q: dead(cut(FRAME % f"L_HitMuted_v3_rr{1 + k % 2}", 0, .3, near(r, q), lo=130, hi=1700), .07)
    card = env(band(white(r, .09), 450, 1700, 1) * np.clip(1 + sway(70, int(.09 * SR), r), 0, 2), (0, 1), (.4, .5), (1, 0))             # starch buzzing after the knock
    again = (.082, .097, .070)[k]
    return mix(.26, (0, dead(board, .05), 0), (0, chest(1.5), 2), (.004, card, -7), (again, chest(1.85), -7), (again, tock(r, "G3", .9, .02), -13))


# ---------- the tank of compost tea
def tank(x, warm=1.0, t=1.0):
    """The same half-full tank round everything that falls into it: thick old glass, tea up to its waist, so it answers dully and stops at once."""
    return mode_filter(np.pad(x, (0, int(.12 * SR))), np.array([392, 1240, 1655, 2230]) * warm, np.array([.075, .060, .042, .022]) * t, [.55, 1, .75, .22], .25)


def plop(r, f, d):
    """Water closing over a drop: the pitch falls while the hole opens and climbs as it shuts, rough all the way."""
    n = int(d * SR); u = np.linspace(0, 1, n); path = glide(r, n, [(0, 1.35 * f), (r.uniform(.16, .26), .80 * f), (.6, 1.12 * f), (1, r.uniform(1.5, 2.0) * f)], .03, .02)
    skin = tf_noise(r, d, lambda t, q: bump(q, 2.1 * f, .6))[:n]
    return (hum(path, .9, r) + .55 * skin / np.std(skin)) * np.minimum(1, u / .06) * np.exp(-r.uniform(1.7, 2.5) * u) * np.clip((1 - u) / .15, 0, 1)


DROPS = [(4, .565, .610, 1.15, 420, .090, 0), (6, .090, .122, .80, 640, .055, 0), (15, .088, .125, .70, 290, .120, 0), (20, .205, .232, .95, 470, .070, .085),      # recording, from, to, speed; bubble, its length; a second, smaller drop after so long
         (2, .478, .520, 1.10, 780, .042, 0), (5, .368, .405, .75, 335, .105, 0), (17, .425, .462, .90, 560, .062, .120), (4, .632, .675, 1.00, 500, .080, 0)]


@sound("tea_drips", 8, db=-27, vol=0, voices=2, pitch=.03, when="_drip(): one drop of compost tea falls into the tank on his back, while he lies there and brews; sound.gd says when", room_=(.05, .2), over=.34)
def _(r, k):
    i, a, b, q, f, d, again = DROPS[k]
    def drop(q, f, d):
        wet = mud(i, a, b, near(r, q), lo=350, hi=2600, up=.005, down=.012)
        splash = env(band(white(r, .022), 900, 2600, 1) * np.clip(1 + slow_noise(r, int(.022 * SR), 200), 0, 3), (0, 0), (.12, 1), (1, 0))
        return mix(d + .15, (0, tank(mix(.05, (0, wet, 0), (0, splash, -4)), r.uniform(.95, 1.06), r.uniform(.7, 1.3)), 0), (.007, plop(r, f, d), (0, -4, 3, -1, -5, 2, -2, 0)[k]))
    y = mix(.30, (0, drop(q, f, d), 0), *([(again, drop(1.25 * q, 1.3 * f, .7 * d), -6)] if again else []))
    return lowpass(y, 2300, 1)


@sound("tea_full", 3, db=-21, vol=0, voices=1, pitch=.02, when="_drip(): the tank is full, once until some of it has been used", room_=(.12, .3), over=.60)
def _(r, k):
    """A cork goes in: it rubs, it sits, and the full tank says so, dully."""
    n = int((.13, .10, .16)[k] * SR); d = n / SR
    rub = cut(DRUM % "rub10", (1.75, 1.95, 1.60)[k], (1.75, 1.95, 1.60)[k] + 3.2 * d, ((2.2, 3.4), (2.6, 3.6), (2.0, 3.0))[k], lo=280, hi=1900, up=.02, down=.01)[:n]
    rub = env(rub * np.clip(.7 + 1.1 * slow_noise(r, len(rub), 80), 0, 3), (0, .15), (.75, 1), (1, .4))
    sits = mix(.09, (0, tock(r, "C4", (.72, .80, .66)[k], .035), 0), (0, dead(cut(FRAME % "S_HitMuted_v3_rr2", 0, .3, near(r, (.95, 1.05, .88)[k]), hi=1500), .06), 2))
    full = lowpass(tank(sits, (.62, .67, .58)[k], 1.5), 1500, 1)                                          # full to the cork, the glass is lower and slower
    parts = [(0, rub, -7), (d, sits, 0), (d, full, 0)]
    if k == 2: parts += [(d + .115, tank(dead(cut(WOOD % "G4", 0, .2, .8, hi=1800), .022), .62, 1.0), -9)]      # and a pat on top
    return mix(.5, *parts)


NAMES = [n for n, e in BOOK.items() if e["fn"] and e["fn"].__module__ == __name__]


def entries(names):
    """Only their own lines, everything else in sounds.json stays as it is. Loudness as in make_sfx.py."""
    path = os.path.join(OUT, "sounds.json"); J = json.load(open(path, encoding="utf8"))
    for n in names:
        e = BOOK[n]; fs = [next(f for x in (".ogg", ".wav") if os.path.exists(os.path.join(OUT, f := f"{n}_{k + 1}{x}"))) for k in range(e["takes"])]
        xs = [load(os.path.join(OUT, f))[0] for f in fs]; short = np.mean([e["db"] - loudest(x) for x in xs]); peak = max(20 * np.log10(np.abs(x).max()) for x in xs)
        vol = round(float(e["vol"] + max(0, min(short, 1 - peak - e["vol"]))), 1) if short > 1 else e["vol"]
        J[n] = dict(group="growths", takes=fs, volume_db=vol, pitch=[round(1 - e["pitch"], 3), round(1 + e["pitch"], 3)], max_at_once=e["voices"], loop=False, seconds=round(max(len(x) for x in xs) / SR, 2), when=e["when"])
    json.dump(J, open(path, "w", encoding="utf8", newline="\n"), indent="\t", ensure_ascii=False)


if __name__ == "__main__":
    import sys
    names = [n for n in NAMES if n in sys.argv[1:] or len(sys.argv) < 2]; build(names); entries(names); print(len(names), "sounds")
