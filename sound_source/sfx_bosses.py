"""The two big ones at the end of the houses: Alderman Suet in The Weigh House and Lord Dampley in Dampley Hall.
Neither of them has a voice. Suet is lard, silk and brass; Dampley is cloth, felt and copper with nobody in it.
Brass and copper are always choked: no gong, no note that sings. Every blow is louder than its own warning, also after the game has let the rest step back by 5 dB.
Cut from the same recordings as sfx_growths.py, and SOUND_RECORDINGS has to name their folder.
python sfx_bosses.py [names]   makes them all or only these, and writes their entries into entries_bosses.json beside sounds.json"""
from sfx_growths import *
from sfx_dungeons import EARTH, earth, drum, skin, ragged, fall, uneven

painted = tf_noise
tf_noise = lambda r, d, gain: painted(r, d, lambda t, f: gain(np.minimum(t, d), f))           # a short stroke of noise: its curve ends where the stroke ends


# ---------- what they are made of
def hushed(x, n=1024, most=1.6):
    """Takes the singing out of a rubbed skin or a struck plate: no single tone may stand out of the noise around it."""
    m = len(x); f, t, Z = signal.stft(np.pad(x, (0, n)), SR, nperseg=n, noverlap=3 * n // 4); A = np.abs(Z) + 1e-12
    mid = signal.medfilt2d(A, (15, 1)); return signal.istft(Z * np.minimum(1, most * mid / A), SR, nperseg=n, noverlap=3 * n // 4)[1][:m]


def plate(r, q=1.0, t=.16, hi=3000, hard=2):
    """A brass pan as big as a room, and something fat lies on it: it answers, and stops."""
    n = r.integers(1, 4)
    y = mix(1.6 * t + .06, (0, dead(cut(ANVIL % f"{n}_v{hard}", .004, 1.4, near(r, .31 * q), lo=110, hi=hi), t), 0), (0, dead(cut(CHIME % "D3_ff_rr1", 0, 1.4, near(r, .57 * q), lo=120, hi=.6 * hi), .7 * t), -4),
               (0, dead(sheet(r, 165 * q, 1.5 * t, .9, .3), .8 * t), -2), (0, skin(r, "L_HitMuted_v3_rr1", .62 * q, t, hi=900), -2))
    if t < .15: return y
    c = int(.02 * SR); w = np.clip((np.arange(len(y)) - c) / c, 0, 1); return y * (1 - w) + hushed(y, 2048, 2.2) * w                 # the blow stays, what would sing after it goes


def lard(r, i, q, hi=1900, d=None):
    """Cold fat: mud, slow, with the lid on."""
    x = fall(earth(i, near(r, q), lo=95, hi=hi), .8); return x if d is None else x[:int(d * SR)]


def flat(r, d, c=1500, wide=1.0):
    """Wet skin comes down flat on something: all of it, only not quite at once."""
    y = np.zeros(int((d + .03) * SR))
    for t, g in ((0, 1), (r.uniform(.006, .012), .6), (r.uniform(.016, .028), .4)): put(y, fall(tf_noise(r, d, lambda q, f: bump(f, c * (1 - .5 * q / d), wide)), 2.6), t, g)
    return y


def wobble(r, d, first, last, c=330):
    """And then it wobbles, each time a little less."""
    n = int(d * SR); at = np.cumsum(np.geomspace(first, last, 9) * np.exp(r.normal(0, .14, 9))); y = np.zeros(n)
    for i, t in enumerate(np.r_[0, at]):
        if t < d - .06: put(y, fall(tf_noise(r, .10, lambda q, f: bump(f, c * (1.25 - .5 * q / .1) * (1 + .15 * (i % 2)), .5) + .2 * bump(f, 4 * c, .6)), .9), t, .84 ** i * r.uniform(.8, 1.1))
    return y


def wet(r, d, k, lo=500, hi=4200, shape=((0, .2), (.15, 1), (.8, .8), (1, 0))):
    """Wet skin rubbed over brass. Always high up: what is slow and low sounds rude."""
    a = r.uniform(.8, 2.0); x = cut(DRUM % "rub10", a, a + d * 1.4 * max(np.atleast_1d(k)) + .1, k, lo=lo, hi=hi)[:int(d * SR)]
    x = hushed(x)                                                                                                 # left alone the skin sings one note under every squeak
    return env(ragged(r, x, 34, .8), *shape)


def silk(r, d, n, size=.62):
    """A top hat of silk on pasteboard gives way at the brim."""
    return mix(d, (0, fray(r, d, n, size), 0), (0, ragged(r, tf_noise(r, d, lambda t, f: bump(f, 3300, .4)), 55), -11))


def link(r, q=1.0, t=.032):
    """One link of a chain of office falls onto the next: brass, thick, and not one of them rings."""
    a = dead(cut(ANVIL % f"{r.integers(1, 4)}_v2", .004, .4, near(r, .78 * q, .12), lo=280, hi=6500), t); b = dead(metal(r, r.uniform(560, 900) * q, .06, .7), .8 * t)
    return mix(.11, (0, a, 0), (0, highpass(b, 350), -3), (r.uniform(.005, .013), dead(cut(ANVIL % f"{r.integers(1, 4)}_v1", .004, .3, near(r, 1.15 * q, .15), lo=500, hi=7000), .6 * t), -6))


def hat(r, q=1.0):
    """The top hat comes down on its crown: hollow, light, a little offended."""
    one = lambda s, g: mix(.12, (0, skin(r, "S_HitMuted_v2_rr1", .95 * q * s, .07, lo=140, hi=1500), 0), (0, tock(r, "G3", .85 * q * s, .035), -3), (0, lowpass(fray(r, .04, 3, .7), 3500), -8))
    return mix(.42, (0, one(1, 0), 0), (.115, one(1.08, 0), -7), (.185, one(1.12, 0), -11), (.02, ragged(r, env(tf_noise(r, .3, lambda t, f: bump(f, 1500, .5)), (0, 1), (1, 0)), 22), -14))


def iron(r, d, f, n, long=.09):
    """The rim groans: metal slips on metal, no two gaps alike."""
    g = np.exp(r.normal(0, .6, n)); at = (np.cumsum(g) / g.sum() * d * .96 * SR).astype(int); x = np.zeros(int(d * SR)); x[at] = r.uniform(.3, 1, n)
    k = np.array([1, 1.41, 2.13, 2.87, 4.3, 6.1]) * r.uniform(.97, 1.03, 6); return mode_filter(lowpass(x, 4500, 1), f * k, long * k ** -.7, [1, .9, .9, .7, .4, .2]) * 30


def cloth(r, d, c, sink=.45, rough=30, shape=((0, 0), (.08, 1), (.45, .55), (1, 0))):
    """Quilt, carpet, gown: all of them heavy, all of them full of dust."""
    n = int(d * SR); return env(ragged(r, tf_noise(r, d, lambda t, f: bump(f, c * (1 - sink * t / d), .55) + .30 * bump(f, 3.0 * c, .45))[:n], rough, .9), *shape)


def tile(r, q=1.0, t=.022):
    """A floor tile gets a knock."""
    f = r.uniform(900, 1300) * q; return dead(strike(r, np.array([1, 1.62, 2.41, 3.3, 5.1]) * f, np.array([.03, .024, .016, .012, .008]), [1, .9, .7, .4, .25], .8, .9, .07, .6), t)


def copper(r, q=1.0, t=.05, hi=5200):
    """Thin beaten copper: brighter than brass, and just as dead."""
    return mix(1.5 * t + .05, (0, dead(sheet(r, 430 * q, 2 * t, 1.0, .5), t), 0), (0, dead(cut(ANVIL % f"{r.integers(1, 4)}_v2", .004, .5, near(r, .60 * q, .08), lo=260, hi=hi), .8 * t), -2), (0, tock(r, "G4", .9 * q, .6 * t), -5))


def china(r, f, t=.03):
    return dead(strike(r, np.array([1, 1.71, 2.32, 3.4]) * f, [.05, .035, .02, .012], [1, .6, .5, .3], .6, .95, .1, .3), t)


def felt(r, q=1.0, t=.07):
    """A slipper is set down."""
    return mix(.2, (0, skin(r, "S_HitMuted_v2_rr2", .75 * q, t, lo=110, hi=1000), 0), (0, fall(tf_noise(r, .09, lambda a, f: bump(f, 750 * q, .7)), 1.6), 0))


def shut_in(r, x, size=.35):
    """The same thing, deep inside something quilted."""
    x = np.pad(x, (0, int(size * SR))); w = signal.fftconvolve(x, room(r, size, 1100, .012))[:len(x)]; return x / np.abs(x).max() + .8 * w / np.abs(w).max()


# ---------- Alderman Suet
@sound("suet_helping_windup", 1, db=-18.5, vol=0, voices=1, pitch=.02, when="Alderman Suet: his cheeks fill and the hat rises, 0.6 s until the lump leaves him; it then flies for 0.95 s", room_=(.10, .25), fit=.6, over=.78)
def _(r, k):
    y = []                                                                                                       # two helpings into the same two cheeks: the second hardly fits
    for i, (t, d) in enumerate([(0, .19), (.24, .36)]):
        s = (1.7, 3.0)[i]; g = (-6, 0)[i]
        y += [(t, wet(r, d, (s, 1.4 * s), 290 + 230 * i, 1700 + 1900 * i, ((0, .15), (.7, 1), (1, .3 if i < 1 else 1))), g), (t, env(squelch(r, .9 * d, 440 + 370 * i, 950 + 950 * i), (0, .3), (.6, 1), (1, .3)), g - 2)]
        y.append((t + .7 * d, silk(r, (.11, .10)[i], (5, 8)[i], (.85, .58)[i]), g - 2))
    cheeks = hushed(mix(.61, *[p for i, p in enumerate(y) if i % 3 < 2]), 2048, 1.35)
    return mix(.61, (0, cheeks, 0), *[(t, x, g - 1) for t, x, g in y[2::3]])


@sound("suet_helping", 2, db=-14, vol=3, voices=2, pitch=.05, when="Alderman Suet: the lump leaves him", room_=(.12, .3), over=.58)
def _(r, k):
    q = (1.0, .88)[k]; n = int(.09 * SR); f = glide(r, n, [(0, 330 * q), (.35, 560 * q), (1, 640 * q)], .02, .02)
    cork = env(hum(f, .7, r) + .5 * band(white(r, .09), 400, 2600, 1)[:n], (0, .2), (.04, 1), (.3, .5), (1, 0))
    pop = mix(.24, (0, cork, 0), (0, skin(r, "L_HitMuted_v3_rr2", 1.05 * q, .10, hi=1500), 2), (0, lard(r, (24, 12)[k], .62 * q, 2800), 2), (0, squelch(r, .12, 1100 * q, 330 * q), 0), (0, thud(210 * q, 105, .12, 40, 30), -5))
    y = mix(.55, (0, pop, 4), (.13, wobble(r, .40, .062, .10, 420 * q), -5), (.10, lard(r, (5, 25)[k], .8, 2200), -8)); drops(r, y, .08, .38, 6, 500, 1300, .10 * np.abs(y).max()); return y


@sound("fat_lands", 4, db=-17, vol=1, voices=3, pitch=.07, when="Alderman Suet: a lump of fat lies down on a pan, several at a time", room_=(.12, .3), over=.58)
def _(r, k):
    q = (1.0, .88, 1.12, .95)[k]; i, j = [(24, 12), (16, 25), (4, 5), (14, 23)][k]
    slap = mix(.3, (0, flat(r, .09, 1700 * q, .8), 1), (0, lard(r, i, .60 * q, 2300), 1), (0, skin(r, "L_HitMuted_v3_rr2", 1.0 * q, .09, hi=1200), 0))
    return mix(.52, (0, slap, 3), (.006, plate(r, 1.25 * q, .13, 3000), 1.5), ((.075, .11, .06, .095)[k], lard(r, j, .72 * q, 1700), -5), ((.10, .13, .09, .12)[k], wobble(r, .28, .065, .09, 360 * q), -9))


@sound("suet_lean_windup", 1, db=-17.5, vol=0, voices=1, pitch=.02, when="Alderman Suet: he rears up over the rim, 0.75 s until he drops", room_=(.14, .35), fit=.75, over=.93)
def _(r, k):
    n = int(.75 * SR); u = np.linspace(0, 1, n)
    rim = np.concatenate([env(iron(r, d, f, m, .10), (0, .6), (.2, 1), (1, .5)) * g for d, f, m, g in ((.22, 190, 12, .35), (.20, 228, 13, .6), (.34, 290, 27, 1))])[:n]
    fat = ragged(r, tf_noise(r, .76, lambda t, f: bump(f, 230 + 250 * t, .6))[:n], 7, .7) * (.25 + .75 * u ** 1.2)
    at = [(0, .8), (.05, 1.1), (.24, .75), (.28, 1.25), (.41, .95), (.53, .8), (.565, 1.05), (.66, .9), (.71, 1.15)]                       # chain and medal, whenever he sways
    return mix(.77, (0, lowpass(rim, 1500), 1), (0, fat, 2), *[(t, lowpass(link(r, .8 * q, .04), 3800), -10 + 7 * t) for t, q in at], (.05, creak(r, .18, [12, 20, 9], 1.9), -8), (.43, env(wet(r, .31, (1.5, 2.3), 240, 1700), (0, .2), (1, 1)), -3))


@sound("suet_lean", 2, db=-13.5, vol=3, voices=1, pitch=.03, when="Alderman Suet: he drops over the rim on his belly", room_=(.18, .4), over=1.08)
def _(r, k):
    q = (1.0, .92)[k]; second = (.075, .10)[k]
    belly = mix(.6, (0, flat(r, .16, 1300 * q, .95), 3), (0, lard(r, (4, 14)[k], .42 * q, 2600), 2), (0, skin(r, "L_HitMuted_v3_rr1", .72 * q, .20, hi=1500), 2), (0, drum(r, ("hit_ff", "hit_f")[k], 1.0 * q, .30, hi=700), 1), (0, thud(130 * q, 52, .30, 28, 15), -1))
    return mix(1.05, (0, belly, 4), (.008, plate(r, .85 * q, .24, 2600, 3), 0), (second, mix(.3, (0, flat(r, .10, 1000, .8), 0), (0, lard(r, (24, 16)[k], .5, 1800), 0)), -2), (second + .02, plate(r, 1.05 * q, .10, 2200), -7),
               (.21, wobble(r, .62, .085, .13, 290 * q), -5), (.17, link(r, .8, .05), -9), (.31, link(r, 1.05, .04), -13))


@sound("suet_wriggles", 2, db=-15, vol=1, voices=1, pitch=.03, when="Alderman Suet: he hangs over the rim and works his way back for 1.5 s: hit him now", room_=(.07, .25), over=1.38)
def _(r, k):
    """A big wet thumb on a brass plate: eek. Eek-eek. He thinks about it. Eeeeek, and he is a hand's width further."""
    plan = [((0, .15, 1), (.21, .10, 0), (.335, .13, 1), (.57, .24, 2), (.89, .25, 2)), ((0, .11, 1), (.13, .10, 0), (.33, .24, 2), (.64, .10, 0), (.755, .12, 1), (.93, .25, 2))][k]
    y = []
    for i, (t, d, how) in enumerate(plan):
        m = int(d * SR); s = r.uniform(.92, 1.08) * (1.34, 1.24)[k]; path = {0: [(0, 1180), (.5, 1020), (1, 820)], 1: [(0, 780), (.6, 1090), (1, 1240)], 2: [(0, 690), (.25, 900), (.55, 860), (.8, 1230), (1, 1480)]}[how]
        f = glide(r, m, [(a, b * s) for a, b in path], .035, .03); skid = np.clip(1 + 1.0 * slow_noise(r, m, 62), .05, 2.4)
        note = (hum(f, .5, r) + .55 * hum(2.01 * f, .6, r) + .32 * hum(3.03 * f, .7, r)) * skid; note = env(mode_filter(note, np.array([870, 1390, 1930, 2710, 3570]) * r.uniform(.96, 1.04, 5), [.004, .005, .005, .004, .004], [.2, 1, .8, .8, .6], .4), (0, 0), (.05, 1), (.92, .9), (1, 0))       # brass answers, not a throat
        skin_ = wet(r, d, (3.6 * s, 4.7 * s) if how else (4.5 * s, 3.5 * s), 900, 5200)
        y += [(t, note, 0 if how < 2 else 2), (t, skin_, -7 if how < 2 else -6), (t + .8 * d, mix(.12, (0, flat(r, .05, 1100, .7), 0), (0, lard(r, (24, 5, 25)[i % 3], .8, 1700, .1), 0)), -6)]
    return mix(1.36, *y, (.02, link(r, .9), -13), (plan[3][0] + .1, link(r, 1.1), -14), (plan[-1][0] + plan[-1][1] + .02, mix(.18, (0, lard(r, 16, .55, 1700), 0), (0, plate(r, 1.3, .07, 2000), -4)), -3))


@sound("suet_chain_windup", 1, db=-18.5, vol=0, voices=1, pitch=.02, when="Alderman Suet: the chain of office goes round over his hat, 0.9 s until the medal flies", room_=(.10, .25), fit=.9, over=1.08)
def _(r, k):
    y = [(0, link(r, .7), -6), (.03, link(r, .85), -8)]                                                          # one round after the other, each shorter
    for i, (t, d) in enumerate([(0, .20), (.275, .17), (.50, .125), (.655, .10), (.775, .115)]):
        g = (-4, -3.5, -2.5, -1.5, 0)[i]; y.append((t, whoosh(r, d + .04, 330 + 50 * i, 900 + 260 * i, .55, .45), g - 1))
        y += [(t + .45 * d + a, link(r, (.62, .66, .74, .82, .92)[i] * r.uniform(.9, 1.15), .03), g + b) for a, b in zip(uneven(r, (5, 4, 4, 3, 4)[i], .012, .030 - .003 * i, .6), (0, -2, -3, -5, -6))]
    return mix(.91, *y)


@sound("suet_chain", 2, db=-13.5, vol=3, voices=1, pitch=.03, when="Alderman Suet: the medal flies and pulls", room_=(.14, .3), over=.78)
def _(r, k):
    hit = (.165, .145)[k]; tight = (.40, .44)[k]; at = uneven(r, 9, .022, .014, .5); at = at[at < hit]
    clap = mix(.3, (0, plate(r, 1.75, .10, 4200, 3), 2), (0, metal(r, 310, .12, .7), 0), (0, tile(r, .7, .03), 0), (0, skin(r, "L_HitMuted_v3_rr1", (1.0, 1.1)[k], .10, lo=130, hi=1400), 1), (0, thud(190, 90, .12, 36, 30), -5), (0, flat(r, .05, 1700, .9), 1))
    taut = mix(.26, (0, dead(cut(PIZZ % ("C5_f_RR1", "E5_f_RR2")[k], 0, .3, .30), .09), 0), (0, link(r, .55, .06), 1), (.018, link(r, .75, .045), -2), (.045, link(r, .65, .05), -4), (0, skin(r, "L_HitMuted_v2_rr1", 1.3, .06, hi=900), -2))
    return mix(.75, (0, whoosh(r, hit + .05, 700, 2100, .5, .5), -2), (0, link(r, .6, .05), 1), *[(t, link(r, r.uniform(.75, 1.2)), -1 - 10 * t) for t in at], (hit, clap, 6), (hit + .07, link(r, .9), -8), (tight, taut, 0), (tight + .11, link(r, .85), -10))


@sound("suet_stamp_windup", 1, db=-17.5, vol=0, voices=1, pitch=.02, when="Alderman Suet: he pushes himself up on all his little legs and both pans tremble, 1.0 s until he comes down", room_=(.12, .3), fit=1.0, over=1.18)
def _(r, k):
    feet = np.zeros(int(1.05 * SR))                                                                              # up on all his little feet, and down again; none of them in step. The third time it holds
    for a, b, g, gap in ((0, .17, .55, .024), (.27, .50, .7, .022), (.61, .975, 1, .017)):
        t = a
        while t < b:
            x = mix(.05, (0, dead(cut(ANVIL % f"{r.integers(1, 4)}_v1", .004, .3, r.uniform(1.0, 1.7), lo=650, hi=5500), .016), 1), (0, skin(r, "S_HitMuted_v2_rr1", r.uniform(1.9, 2.8), .018, lo=350, hi=2600), 0))
            put(feet, x / np.abs(x).max(), t, r.uniform(.35, 1) * g * (.6 + .4 * (t - a) / (b - a))); t += float(np.exp(r.normal(np.log(gap), .5)))
    n = int(.37 * SR); shake = ragged(r, tf_noise(r, .37, lambda q, f: bump(f, 1100 + 900 * q, .45))[:n], 24, 1.3) * np.linspace(.2, 1, n)
    return mix(1.02, (0, feet, 3), (.61, shake, -3), *[(q, plate(r, r.uniform(1.7, 2.2), .05, 3000), g) for q, g in ((.18, -7), (.515, -5), (.70, -8), (.84, -6), (.93, -4))])


@sound("suet_stamp", 2, db=-13.5, vol=3, voices=1, pitch=.04, when="Alderman Suet: down, and every lump on the other pan hops up", room_=(.16, .4), over=.88)
def _(r, k):
    q = (1.0, .93)[k]
    blow = mix(.6, (0, drum(r, ("hit_ff", "hit_f")[k], 1.1 * q, .30, hi=900), 2), (0, skin(r, "L_HitMuted_v3_rr2", .8 * q, .18, hi=1600), 2), (0, plate(r, .72 * q, .20, 2300, 3), 1), (0, thud(120 * q, 50, .26, 30, 17), 0), (0, lard(r, (14, 4)[k], .5, 1900), 0))
    hops = [(t, mix(.2, (0, plate(r, r.uniform(1.6, 2.3), .05, 3000), 0), (0, lard(r, i, r.uniform(.75, .95), 2200, .13), 1)), g) for t, i, g in zip(.16 + np.r_[0, np.cumsum(r.uniform(.05, .13, 4))], (24, 5, 25, 12, 23), (-6, -9, -8, -12, -13))]
    return mix(.86, (0, blow, 5), *hops, (.10, link(r, .8, .04), -10), (.24, link(r, 1.05, .03), -13))


@sound("suet_diet", 1, db=-15, vol=2, voices=1, pitch=.0, when="Alderman Suet: once below half his health the collar bursts and its six buttons fly", room_=(.16, .4), over=1.78)
def _(r, k):
    n = int(.50 * SR); strain = mix(.52, (0, wet(r, .5, (1.3, 2.4), 220, 1900, ((0, .6), (.3, .7), (1, 1))), 0), (0, fray(r, .5, 22, 1.0), 0), (.0, mix(.12, (0, cloth(r, .1, 900), 0), (0, tock(r, "G4", 1.1, .02), -4)), 1), (.31, silk(r, .19, 12, .7), 0))
    rip = env(band(white(r, .16), 700, 6500, 1) * np.clip(.3 + 1.3 * slow_noise(r, int(.16 * SR), 140), 0, 4), (0, 1), (.4, .6), (1, 0))
    burst = mix(.4, (0, skin(r, "L_HitMuted_v3_rr1", 1.1, .11, hi=1800), 2), (0, flat(r, .06, 1900, .9), 2), (0, rip, 0), (0, thud(180, 85, .14, 36, 26), 0), (.02, cloth(r, .22, 700), -5))
    y = [(0, strain[:n], -1), (.50, burst, 5)]
    def button(q, t): return mix(.09, (0, dead(cut(ANVIL % f"{r.integers(1, 4)}_v2", .004, .3, near(r, 1.5 * q, .08), lo=900), t), 0), (0, china(r, 1900 * q, t), -4), (0, skin(r, "S_HitMuted_v2_rr1", 2.2 * q, .02), -3))
    for i, t in enumerate(.50 + np.array([.10, .165, .29, .335, .52, .73])):                                     # six of them. Each lands once, hops, and thinks no more of it
        q = (1.0, 1.22, .86, 1.35, 1.1, .94)[i]; hop = r.uniform(.05, .13)
        y += [(t, button(q, .030), 1.5 - .8 * i), (t + hop, button(1.06 * q, .018), -5 - i)] + ([(t + hop * 1.55, button(1.1 * q, .014), -13 - i)] if i % 2 else [])
    return mix(1.75, *y, (1.42, mix(.3, *[(a, button(.94 * (1 + .03 * j), .014), -3 * j) for j, a in enumerate(np.cumsum([0, .062, .041, .029, .018]))]), -12))


@sound("pan_falls", 2, db=-13.5, vol=3, voices=1, pitch=.03, when="Alderman Suet: he has become the heavier one, his pan falls and he with it, stunned for 3 s; the hat comes last", room_=(.20, .5), over=1.78)
def _(r, k):
    land = (.44, .40)[k]; q = (1.0, .93)[k]; at = uneven(r, 22, .034, .011, .45); at = at[at < land - .01]; top = (1.20, 1.27)[k]
    pan = mix(.9, (0, plate(r, .60 * q, .38, 2600, 3), 3), (0, drum(r, ("hit_ff", "hit_f")[k], .95 * q, .34, hi=800), 1), (0, thud(125 * q, 46, .36, 24, 13), 0), (0, skin(r, "L_HitMuted_v3_rr1", .66 * q, .2, hi=1300), 1), (0, tile(r, .5, .04), -3), (.17, plate(r, .82 * q, .13, 2300), -5), (.275, plate(r, .95 * q, .09, 2100), -9), (.345, plate(r, 1.0 * q, .07, 2000), -13))
    fat = mix(.5, (0, flat(r, .13, 1200, .9), 1), (0, lard(r, (4, 14)[k], .48, 2200), 0), (.12, wobble(r, .36, .08, .12, 300), -8))
    return mix(1.75, (0, mix(.2, (0, link(r, .5, .07), 1), (0, metal(r, 260, .12, .7), 0), (0, skin(r, "L_HitMuted_v3_rr2", 1.1, .08, hi=1200), 0)), 0), (0, env(iron(r, land, 520, 30, .04), (0, .7), (1, 1)), -6), *[(t, link(r, r.uniform(.6, 1.0)), -4 + 4 * t / land) for t in at],
               (land, pan, 6), (land + (.062, .085)[k], fat, 1), (land + .50, link(r, .8, .05), -10), (land + .59, link(r, 1.0, .04), -14), (top, hat(r, (1.0, .92)[k]), -4))


@sound("suet_hurt", 4, db=-16, vol=-1, voices=3, pitch=.05, when="the shovel hits Alderman Suet, at most four times a second", room_=(.10, .25), over=.48)
def _(r, k):
    q = (1.0, .90, 1.10, .96)[k]; i, j = [(24, 5), (12, 25), (16, 23), (19, 13)][k]; out = (.115, .15, .10, .135)[k]
    blade = mix(.12, (0, dead(cut(ANVIL % f"{1 + k % 3}_v2", .004, .4, .74 * q, lo=350, hi=4200), .022), 0), (0, fall(tf_noise(r, .07, lambda t, f: bump(f, 2300 - 1400 * t / .07, .6)), 1.2), 1))
    thick = mix(.26, (0, lard(r, i, .52 * q, 2000), 1), (0, skin(r, "L_HitMuted_v3_rr2", .95 * q, .09, hi=1000), 2), (0, squelch(r, .11, 820 * q, 260 * q), 0), (0, thud(150 * q, 72, .13, 36, 28), -1))
    return mix(.42, (0, blade, 2.5), (.004, thick, 3), (out, mix(.12, (0, env(squelch(r, .07, 420 * q, 980 * q), (0, .3), (.7, 1), (1, 0)), 0), (.02, lard(r, j, 1.0, 2400, .09), -2)), -5))


@sound("suet_die", 1, db=-15.5, vol=1, voices=1, pitch=.0, when="Alderman Suet: he shrinks to hat, collar and chain, and his pan goes up", room_=(.18, .45), over=2.98)
def _(r, k):
    """What leaves him is only air, through a seam, in three goes: a hiss, never a note."""
    seam = lambda d, c: env(ragged(r, tf_noise(r, d, lambda t, f: bump(f, c * (1 - .30 * t / d), .42)), 23, .8), (0, .9), (.06, 1), (.5, .55), (1, 0))
    hide = lambda d, n, s: mix(d, (0, fray(r, d, n, s), 0), (0, creak(r, d, [13, 8, 15, 5], 1.25 * s), -3))
    first = mix(.4, (0, lard(r, 14, .5, 1700), 1), (0, skin(r, "L_HitMuted_v3_rr1", .8, .14, hi=900), 1), (0, flat(r, .08, 1100), -1))
    y = [(0, first, 1), (.03, seam(.66, 4100), 0), (.10, hide(.52, 10, 1.5), -3), (.74, seam(.55, 3500), -4), (.82, hide(.42, 8, 1.7), -5), (1.30, seam(.42, 3000), -8), (1.36, hide(.3, 5, 1.9), -8), (.72, lard(r, 4, .42, 1100), -6), (1.29, lard(r, 16, .42, 950), -9)]
    y += [(t, link(r, q, .045), g) for t, q, g in ((.55, .8, -8), (.93, 1.0, -8), (1.12, .72, -7), (1.45, .95, -6), (1.60, .8, -7), (1.86, 1.05, -8), (2.11, .75, -9))]       # link by link
    return mix(2.95, *y, (1.86, plate(r, 1.9, .06, 2400), -10), (2.33, hat(r, .95), -3), (2.70, env(iron(r, .22, 420, 6, .05), (0, 1), (1, .2)), -14))


# ---------- Lord Dampley
@sound("tea_in_lap", 2, db=-17, vol=1, voices=1, pitch=.03, when="Lord Dampley: he takes him for the staff and gets the tea into his lap, or where one would be; he sits for 4 s", room_=(.10, .3), over=1.38)
def _(r, k):
    d = (.70, .62)[k]; n = int(d * SR); stream = ragged(r, tf_noise(r, d, lambda t, f: bump(f, 760 - 260 * t / d, .6) + .45 * bump(f, 2300 - 700 * t / d, .5))[:n], 40, .8)
    y = mix(1.35, (0, env(stream, (0, .7), (.08, 1), (.6, .8), (1, 0)), 1), (0, lard(r, (21, 9)[k], 1.1, 2600), 0), (.03, cloth(r, .5, 480, .2, 24), -3), (.02, skin(r, "S_HitMuted_v2_rr1", .8, .08, hi=800), -4))
    drops(r, y, .02, d + .05, 34, 380, 1500, .16 * np.abs(y).max()); drops(r, y, d, d + .38, 5, 420, 900, .10 * np.abs(y).max())
    t = (.24, .20)[k] + uneven(r, 17, .050, .036, .42); stop = (1.08, 1.02)[k]; cup = np.zeros(len(y))
    for i, a in enumerate(t[t < stop]):
        x = mix(.08, (0, china(r, (1720, 2050)[i % 2] * (1, .93)[k] * r.uniform(.98, 1.02), .035), 0), (0, tock(r, "C6", .8, .012), -8)); put(cup, x / np.abs(x).max(), a, r.uniform(.35, 1))
    end = mix(.12, (0, china(r, 1500, .03), 0), (0, tock(r, "G5", .8, .02), -4))                                  # a cuff is laid on it
    return mix(1.36, (0, y, 2), (0, cup, -4), (stop + .02, end, -11))


@sound("dampley_pan_windup", 1, db=-17.5, vol=0, voices=1, pitch=.02, when="Lord Dampley: the warming pan goes up over his cap, 0.9 s until it comes down", room_=(.10, .25), fit=.9, over=1.08)
def _(r, k):
    lid = np.zeros(int(.92 * SR))                                                                                # the lid on its hinge: it chatters, stops, chatters worse
    for a, b, g0, g1, gap in ((0, .17, .30, .40, .036), (.27, .49, .4, .6, .030), (.56, .895, .6, 1, .023)):
        t = a
        while t < b:
            x = copper(r, r.uniform(1.5, 1.9) * (1 + .25 * t), .022); put(lid, x / np.abs(x).max(), t, (g0 + (g1 - g0) * (t - a) / (b - a)) * r.uniform(.45, 1)); t += float(np.exp(r.normal(np.log(gap), .42)))
    n = int(.90 * SR); u = np.linspace(0, 1, n); slide = ragged(r, tf_noise(r, .9, lambda t, f: bump(f, 1500 + 1500 * t, .5) + .4 * bump(f, 560, .5))[:n], 13, 1.0) * (.2 + .8 * u)
    return mix(.92, (0, lid, 2), (0, slide, -4), (0, crumbs(r, .88, 60, 1600, 5200) * np.linspace(.2, 1, int(.88 * SR)), -7), (0, cloth(r, .22, 700), -6), (.46, env(tf_noise(r, .43, lambda t, f: bump(f, 380 + 500 * t, .5)), (0, 0), (1, 1)), -5))


@sound("dampley_pan", 2, db=-13.5, vol=3, voices=1, pitch=.03, when="Lord Dampley: the warming pan comes down on the tiles, the lid flies off and the embers run", room_=(.14, .35), over=1.28)
def _(r, k):
    q = (1.0, .92)[k]; lid = [(.16, .27, .345, .40), (.19, .28, .375, .42)][k]
    blow = mix(.5, (0, copper(r, .62 * q, .13, 3600), 3), (0, copper(r, .95 * q, .07), 0), (0, tile(r, .8, .035), 1), (.006, tile(r, 1.15, .02), -3), (0, skin(r, "L_HitMuted_v3_rr1", .95 * q, .13, hi=1500), 2), (0, thud(150 * q, 62, .20, 34, 21), 0), (0, drum(r, "hit_mf1", 1.3, .15, hi=700), 0))
    embers = np.zeros(int(1.0 * SR))
    for t in np.sort(r.beta(1.0, 2.0, 46)) * .95: x = dead(stone(r, r.uniform(1100, 2900), .010), .014); put(embers, x / np.abs(x).max(), t, r.uniform(.15, 1) ** 1.5 * (1 - .75 * t))
    glow = fall(ragged(r, tf_noise(r, .9, lambda t, f: bump(f, 2600 - 900 * t, .7)), 28, .9), 1.7)
    return mix(1.25, (0, blow, 5), *[(t, mix(.14, (0, copper(r, 1.55 + .12 * i, .035), 0), (0, tile(r, 1.2, .015), -5)), -4 - 2.5 * i) for i, t in enumerate(lid)], (.07, embers, -7), (.05, glow, -10))


@sound("dampley_lid", 2, db=-15.5, vol=1, voices=1, pitch=.03, when="Lord Dampley: he looks for the lid for 1.8 s while it rolls round on its rim: hit him now", room_=(.12, .3), over=1.58)
def _(r, k):
    """Everybody knows this one: a lid goes round on its edge, wa-wa-wa-wawawa, faster the lower it gets, and lies down."""
    end = (1.36, 1.30)[k]; y = np.zeros(int(1.55 * SR)); t = 0.0; i = 0; n = int(end * SR); beat = np.zeros(n)
    while t < end - .012:
        left = 1 - t / end; gap = (.022 + .160 * left ** 1.05) * np.exp(r.normal(0, .10)); s = (1.28 - .30 * t / end) * (1.07 if i % 2 else 1)
        x = mix(.16, (0, copper(r, s, .045 + .045 * left), 0), (0, tile(r, .8 * s, .014), -5)); put(y, x / np.abs(x).max(), t, (.55 + .45 * left) * (1 if i % 2 else .72) * r.uniform(.8, 1.05))
        a, m = int(t * SR), int(1.05 * gap * SR); w = np.sin(np.pi * np.linspace(0, 1, m)) ** 3; beat[a:a + m] = np.maximum(beat[a:a + m], w[:len(beat[a:a + m])]); t += gap; i += 1
    roll_ = mode_filter(band(white(r, end), 400, 3000, 1)[:n], np.array([520, 830, 1290, 1980, 2900]), [.012, .010, .008, .005, .004], [1, 1, .9, .6, .3], .05) * beat          # it scrapes along between two knocks
    flat_ = mix(.2, (0, copper(r, .85, .045), 1), (0, tile(r, .9, .02), 0), (0, skin(r, "S_HitMuted_v3_rr1", 1.1, .06, hi=1500), 0))
    return mix(1.52, (0, y, 2), (0, env(roll_, (0, .8), (.7, 1), (1, .7)), -5), (end, flat_, 1))


@sound("dampley_carpet_windup", 1, db=-18.5, vol=0, voices=1, pitch=.02, when="Lord Dampley: he takes hold of the carpet and a fold runs along it, 0.9 s until he pulls", room_=(.10, .25), fit=.9, over=1.08)
def _(r, k):
    def drag(d, a, b, rough): n = int(d * SR); return ragged(r, tf_noise(r, d, lambda t, f: bump(f, a * (b / a) ** (t / d), .50) + .25 * bump(f, 3.2 * a, .5))[:n], rough, .9)
    grip = mix(.16, (0, cloth(r, .12, 620, .2, 60), 0), (0, skin(r, "L_HitMuted_v2_rr1", 1.0, .07, hi=600), 0))
    tight = env(hushed(cut(DRUM % "rub7", .3, 1.4, (1.7, 2.9), lo=230, hi=2000)[:int(.36 * SR)]), (0, .1), (1, 1))
    fringe = [(t, tile(r, r.uniform(1.0, 1.5), .010), -16 + 9 * t) for t in uneven(r, 13, .11, .035, .5) if t < .86]
    return mix(.92, (0, grip, -3), (.09, env(drag(.33, 330, 470, 19), (0, .3), (.75, 1), (1, .1)), -3), (.47, env(drag(.43, 430, 980, 27), (0, .15), (.9, 1), (1, 1)), 2), (.52, ragged(r, tight, 26), -3), *fringe)


@sound("dampley_carpet", 2, db=-13.5, vol=3, voices=1, pitch=.04, when="Lord Dampley: he pulls, and whoever stands on the carpet slides towards him", room_=(.12, .3), over=.88)
def _(r, k):
    q = (1.0, .9)[k]; bump_ = (.40, .45)[k]; n = int(.05 * SR)
    crack = env(tf_noise(r, .05, lambda t, f: bump(f, 1500 * q, 1.1))[:n], (0, 1), (.25, .5), (1, 0))
    whip = mix(.3, (0, crack, 3), (0, skin(r, "L_HitMuted_v3_rr2", .92 * q, .11, hi=1700), 2), (.012, crack[::-1][::-1] * .7, -2), (0, cloth(r, .2, 900 * q, .6, 45, ((0, 1), (.3, .6), (1, 0))), 1), (0, thud(140 * q, 62, .16, 34, 24), 0), (0, drum(r, "hit_mf2", 1.25, .14, hi=600), -1))
    slide = cloth(r, .5, 800, .5, 23, ((0, .5), (.1, 1), (.6, .6), (1, 0)))
    return mix(.85, (0, whip, 6), (.07, slide, -2), (.09, fall(tf_noise(r, .6, lambda t, f: bump(f, 2600 - 1500 * t, .8)), 1.8), -9), (.06, wet(r, .26, (2.4, 1.6), 350, 2200), -9), (bump_, mix(.15, (0, skin(r, "L_HitMuted_v2_rr1", .85, .10, hi=900), 0), (0, tile(r, .7, .015), -6)), -5), *[(t, tile(r, r.uniform(1.0, 1.4), .010), -15) for t in (.11, .16, .27, .31)])


@sound("dampley_slipper_windup", 1, db=-18.5, vol=0, voices=1, pitch=.02, when="Lord Dampley: he stands on one slipper and draws the other back, 0.7 s until it flies", room_=(.08, .25), fit=.7, over=.88)
def _(r, k):
    n = int(.70 * SR); u = np.linspace(0, 1, n); f0 = lambda t: 1150 - 620 * np.clip(t / .6, 0, 1)
    rub = tf_noise(r, .7, lambda t, f: bump(f, f0(t), .33) + .22 * bump(f, 3.1 * f0(t), .35))[:n] * np.clip(.55 + .9 * slow_noise(r, n, 16), .03, 2) * np.interp(u, [0, .1, .32, .40, .8, .97, 1], [.1, .5, .55, .2, .95, 1, .9])
    knock = [(t, felt(r, q, .05), g) for t, q, g in ((0, 1.25, -5), (.245, 1.1, -8), (.60, .85, -1))]
    return mix(.72, (0, rub, 2), *knock, *[(t, tile(r, r.uniform(.8, 1.0), .012), -13 + 6 * t) for t in (.085, .14, .33, .40, .44, .53)])


@sound("dampley_slipper", 2, db=-14.5, vol=3, voices=2, pitch=.05, when="Lord Dampley: a felt slipper flies there and back", room_=(.08, .25), over=.98)
def _(r, k):
    y = []; t = .075; turn = (.44, .40)[k]                                                                         # sole over heel; it hangs a moment where it turns
    while t < .86:
        far_ = np.exp(-.5 * ((t - turn) / .13) ** 2); c = (1050 if t < turn else 1300) * (1 - .35 * far_) * r.uniform(.9, 1.1)
        y.append((t, fall(tf_noise(r, .06, lambda a, f: bump(f, c * (1 - .4 * a / .06), .55)), 1.1), -3 - 7 * far_ - (3 if len(y) % 2 else 0))); y.append((t, skin(r, "S_HitMuted_v2_rr1", 1.4 * c / 1000, .03, hi=1200), -8 - 7 * far_)); t += (.052 + .040 * far_) * np.exp(r.normal(0, .20))
    kick = mix(.2, (0, felt(r, 1.0, .08), 2), (0, whoosh(r, .16, 500, 1500, .25, .5), 0), (0, skin(r, "L_HitMuted_v2_rr1", 1.3, .07, hi=1200), 0))
    return mix(.95, (0, kick, 6), *y, (.86, felt(r, 1.1, .06), -4))


@sound("dampley_nobody", 1, db=-17, vol=1, voices=1, pitch=.0, when="Lord Dampley: once below half his health he looks down his own collar", room_=(.10, .3), over=1.58)
def _(r, k):
    """The quilt is pulled open. A pause. Far down inside a wooden hanger goes tock, and once more, for the sake of order."""
    knock = lambda q: mix(.1, (0, tock(r, "G3", 1.05 * q, .06), 0), (0, tock(r, "C4", 1.2 * q, .04), -4), (0, skin(r, "S_HitMuted_v3_rr2", 1.0 * q, .06, lo=200, hi=1300), -5))
    open_ = mix(.5, (0, cloth(r, .16, 1100, .2, 50), 0), (.02, fray(r, .12, 7, .6), -8), (.17, cloth(r, .28, 680, -.35, 24, ((0, .2), (.4, 1), (1, 0))), 0))
    rail = highpass(metal(r, 900, .05, .6), 600)
    return mix(1.55, (0, open_, 1), (.92, shut_in(r, knock(1.0), .40), 2), (.93, shut_in(r, rail, .25), -14), (1.165, shut_in(r, knock(1.07), .30), -6), (1.30, cloth(r, .14, 520), -15))


@sound("dampley_hurt", 4, db=-16, vol=-1, voices=3, pitch=.05, when="the shovel hits Lord Dampley, at most four times a second", room_=(.08, .25), over=.48)
def _(r, k):
    q = (1.0, .9, 1.12, .95)[k]; n = int(.035 * SR)
    cane = [(t, env(tf_noise(r, .035, lambda a, f: bump(f, 2100 * q, .8))[:n], (0, 1), (.3, .4), (1, 0)), g) for t, g in ((0, 1), (r.uniform(.006, .012), -3), (r.uniform(.017, .026), -6))]
    gown = mix(.3, (0, skin(r, f"L_HitMuted_v{2 + k % 2}_rr{1 + k // 2}", 1.15 * q, .08, hi=1300), 2), (0, cloth(r, .15, 760 * q, .5, 42, ((0, 1), (.3, .6), (1, 0))), 2), (0, skin(r, "S_HitMuted_v2_rr2", .8 * q, .05, lo=150, hi=900), -1))
    dust = fall(ragged(r, tf_noise(r, .32, lambda t, f: bump(f, 2700 - 1700 * t / .32, .7)), 25, .7), 1.4)
    return mix(.42, *cane, (.002, gown, 3), (.04, dust, -7), ((.13, .16, .11, .145)[k], cloth(r, .16, 430 * q), -8))


@sound("dampley_die", 1, db=-16.5, vol=1, voices=1, pitch=.0, when="Lord Dampley: the gown lays itself across the bed, folded, and the slippers side by side in front of it", room_=(.14, .4), over=2.98)
def _(r, k):
    pat = lambda q: mix(.25, (0, skin(r, "L_HitMuted_v2_rr2", .9 * q, .10, hi=800), 0), (0, cloth(r, .13, 620 * q, .5, 45, ((0, 1), (.4, .5), (1, 0))), 0))
    shoe = lambda q: mix(.2, (0, felt(r, q, .07), 1), (.028, tile(r, .75 * q, .016), -7))
    sink = mix(1.0, (0, pat(1.0), 0), (0, cloth(r, .62, 900, .6, 15, ((0, 1), (.25, .8), (.6, .5), (1, 0))), 1), (.42, cloth(r, .48, 560, .5, 13), -3), (.46, skin(r, "L_HitMuted_v2_rr1", .7, .14, hi=500), -4))
    turn = lambda c: cloth(r, .24, c, -.5, 26, ((0, 0), (.7, 1), (1, .2)))
    return mix(2.9, (0, sink, 2), (1.02, turn(700), -4), (1.24, pat(1.1), -1), (1.50, turn(820), -5), (1.69, pat(1.25), -2), (2.16, shoe(1.0), 0), (2.50, shoe(1.07), -2))


NAMES = [n for n, e in BOOK.items() if e["fn"] and e["fn"].__module__ == __name__]


def entries(names):
    """Only their own lines, everything else in sounds.json stays as it is. Loudness as in make_sfx.py. The same lines alone go into entries_bosses.json."""
    path = os.path.join(OUT, "sounds.json"); J = json.load(open(path, encoding="utf8"))
    for n in names:
        e = BOOK[n]; fs = [next(f for x in (".ogg", ".wav") if os.path.exists(os.path.join(OUT, f := f"{n}_{k + 1}{x}"))) for k in range(e["takes"])]
        xs = [load(os.path.join(OUT, f))[0] for f in fs]; short = np.mean([e["db"] - loudest(x) for x in xs]); peak = max(20 * np.log10(np.abs(x).max()) for x in xs)
        vol = round(float(e["vol"] + max(0, min(short, 1 - peak - e["vol"]))), 1) if short > 1 else e["vol"]
        J[n] = dict(group="bosses", takes=fs, volume_db=vol, pitch=[round(1 - e["pitch"], 3), round(1 + e["pitch"], 3)], max_at_once=e["voices"], loop=False, seconds=round(max(len(x) for x in xs) / SR, 2), when=e["when"])
        if e["fit"]: J[n] |= dict(move_seconds=e["fit"], warning=True)
    save = lambda p, d: json.dump(d, open(p, "w", encoding="utf8", newline="\n"), indent="\t", ensure_ascii=False)
    save(path, J); save(os.path.join(os.environ.get("SOUND_WORK", HERE), "entries_bosses.json"), {n: J[n] for n in NAMES if n in J})


if __name__ == "__main__":
    import sys
    names = [n for n in NAMES if n in sys.argv[1:] or len(sys.argv) < 2]; build(names); entries(names); print(len(names), "sounds")
