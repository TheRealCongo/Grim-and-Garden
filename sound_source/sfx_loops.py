"""Quiet loops: one air for each world, and the Widow's weeping. Tails are folded back onto the start, as in the music."""
from sfx_core import *
from sfx_boss import sob, glass
import bones as B


def loop(name, L, level, when, vol=0.0, stereo=True):
    def reg(fn):
        BOOK[name] = dict(fn=fn, L=L, takes=1, db=level, vol=vol, pitch=0.0, voices=1, when=when, room=None, keep=0, fit=None, loop=True, stereo=stereo)
        return fn
    return reg


def air_bed(r, L, tilt, sway=.35):
    """Seamless noise: shaped in one piece, with swells that fit the loop."""
    n = int(L * SR); F = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1); t = np.arange(n) / n
    out = []
    for c in (0, 1):
        x = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * tilt(F), n)
        s = sum(np.sin(2 * np.pi * (k * t + r.random())) / 2 for k in (1, 2, 3, 5, 7)) / 1.5
        out.append(x / np.std(x) * (1 + sway * s))
    return np.array(out)


def scatter(r, L, n, make, lo, hi, pan=.8):
    y = np.zeros((2, int((L + 4) * SR)))
    for _ in range(n):
        x = make(); put2(y, x * db(r.uniform(lo, hi) - loudest(x)), r.uniform(0, L), 1, r.uniform(-pan, pan))
    return y


def drip(r):
    return mix(.5, (0, bubble(r, r.uniform(700, 1500), r.uniform(.03, .06), .6), 0), (r.uniform(.05, .09), bubble(r, r.uniform(1000, 1900), .03, .5), -8))


@loop("ambience_grotto", 36.0, -40.0, "all the time in The Loam Grotto")
def _(r, L):
    y = scatter(r, L, 15, lambda: drip(r), -52, -40)
    y += scatter(r, L, 26, lambda: crumbs(r, r.uniform(.2, .6), r.integers(6, 24), 1800, 6000), -58, -46)      # leaves, and what walks under them
    y += scatter(r, L, 5, lambda: creak(r, r.uniform(.5, 1.1), r.uniform(8, 30, 4), r.uniform(1.0, 1.7)), -54, -46)
    y += scatter(r, L, 4, lambda: mix(.7, *[(.09 * i, bubble(r, 240 + 30 * i, .08, .7), -i) for i in range(4)]), -52, -45)
    y += scatter(r, L, 3, lambda: throat(r, .5, [(0, 150), (.5, 190), (1, 140)], ["mm", "oo"], .8, .2, .5, 14), -58, -52)           # somebody else down here
    return y, air_bed(r, L, lambda F: bump(F, 190, 1.2) + .10 * bump(F, 1800, 1.0)), -43


@loop("ambience_catacombs", 38.0, -40.0, "all the time in The Bramble Catacombs")
def _(r, L):
    y = scatter(r, L, 24, lambda: drip(r), -52, -39)
    y += scatter(r, L, 5, lambda: glass(r, r.uniform(1.8, 3.0), [(0, r.choice([392, 466, 554])), (1, r.choice([370, 392, 440]))]), -58, -50)
    y += scatter(r, L, 7, lambda: B.fingers(r, .5), -58, -48)
    y += scatter(r, L, 4, lambda: bell(r, r.uniform(1900, 2600), .6, .1), -60, -52)
    y += scatter(r, L, 4, lambda: creak(r, r.uniform(.6, 1.2), r.uniform(6, 20, 4), 1.9), -54, -47)
    return y, air_bed(r, L, lambda F: bump(F, 260, .7) + .5 * bump(F, 520, .25) + .05 * bump(F, 3000, .9), .5), -43


@loop("ambience_barracks", 34.0, -40.0, "all the time in The Spore Barracks (under the drill drum)")
def _(r, L):
    y = scatter(r, L, 6, lambda: lowpass(thud(90, 42, .7, 14, 6), 180), -50, -42)                                                     # guns, far away
    y += scatter(r, L, 10, lambda: ticks(r, .4, np.sort(r.uniform(0, .3, 4)), 1500, 3000, .03), -58, -49)
    y += scatter(r, L, 9, lambda: crumbs(r, .5, 20, 700, 3500), -56, -47)
    y += scatter(r, L, 4, lambda: creak(r, .6, r.uniform(15, 45, 4), .9), -55, -48)                                                    # bunks
    y += scatter(r, L, 3, lambda: throat(r, 1.1, [(0, 95), (.5, 80), (1, 90)], ["nn", "rr"], 1.0, .9, .9, 24, shape=((0, 0), (.4, 1), (1, 0))), -57, -51)   # one of them snores
    y += scatter(r, L, 2, lambda: mix(1.0, (0, reed(r, hz("G4"), .25, .4), 0), (.28, reed(r, hz("D4"), .5, .4), 0)), -62, -57)
    return y, air_bed(r, L, lambda F: bump(F, 130, 1.0) + .18 * bump(F, 900, .9) + .03 * bump(F, 4000, .8), .4), -43


@loop("ambience_heap", 36.0, -40.0, "all the time in The Heap")
def _(r, L):
    from sfx_heap import spoons, tick_tock, gloop, china
    y = np.zeros((2, int((L + 4) * SR)))
    for i in range(int(L / 1.5)):                                                       # a clock that has given up on being right
        x = tick_tock(r, 900 if i % 2 else 690, True); put2(y, x * db(-57 - loudest(x)), 1.5 * i + r.uniform(0, .05) + (.2 if i % 7 == 5 else 0), 1, .5)
    y += scatter(r, L, 9, lambda: gloop(r, r.uniform(.3, .8), r.integers(3, 8), 110, 260), -54, -44)
    y += scatter(r, L, 9, lambda: spoons(r, r.uniform(.1, .5), r.integers(2, 6)), -60, -49)
    y += scatter(r, L, 6, lambda: china(r, r.uniform(1200, 1800)), -60, -52)
    y += scatter(r, L, 16, lambda: crumbs(r, r.uniform(.2, .6), 16, 700, 3600), -58, -47)
    y += scatter(r, L, 3, lambda: throat(r, .9, [(0, 120), (.4, 138), (1, 104)], ["mm", "oh", "mm"], 1.3, .2, .2, 12), -59, -54)      # polite conversation, some way down
    return y, air_bed(r, L, lambda F: bump(F, 150, .9) + .3 * bump(F, 420, .5) + .04 * bump(F, 2500, .9), .45), -43


@loop("between_worlds", 30.0, -36.0, "the in-between screen: hanging in the dark, held by the next boss's hand")
def _(r, L):
    y = scatter(r, L, 13, lambda: drip(r), -50, -38, .6)
    y += scatter(r, L, 9, lambda: (B.skull, B.thigh, B.rib, B.fingers, B.spine)[r.integers(5)](r, .6), -58, -48)
    y += scatter(r, L, 3, lambda: creak(r, 1.0, r.uniform(6, 18, 4), 1.9), -55, -49)
    n = int(L * SR); t = np.arange(n) / n; w = np.zeros((2, n)); F = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)       # wind finding notes in a shaft
    for i, (f, a) in enumerate(((98, 1), (147, .7), (196, .5), (277, .25))):
        for c in (0, 1):
            x = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * bump(F, f, .035), n)
            w[c] += a * x / np.std(x) * (.55 + .45 * np.sin(2 * np.pi * ((i + 1) * t + .3 * i)))
    y[:, :n] += w * db(-44 - lufs(w))
    return y, air_bed(r, L, lambda F: bump(F, 210, .9) + .06 * bump(F, 1600, .9), .6), -40


@loop("widow_weeping", 12.0, -30.0, "mode weep, and faintly while you are near the closed chapel", stereo=False)
def _(r, L):
    y = np.zeros((2, int((L + 4) * SR)))
    for t, d, a, b, g in ((.2, 1.5, 415, 330, 0), (2.1, .28, 370, 350, -6), (2.5, .28, 370, 345, -7), (2.9, 1.1, 392, 311, -2), (5.0, 1.8, 466, 330, 0), (7.1, .3, 350, 330, -7), (7.5, 1.2, 370, 277, -3), (9.6, 1.4, 392, 294, -3)):
        x = sob(r, d, a, b, breath=.45); put2(y, x * db(g - 20 - loudest(x)), t)
        if d > 1: x = glass(r, d, [(0, a * 2), (1, b * 2)]); put2(y, x * db(g - 33 - loudest(x)), t + .1)
        x = air(r, .35, [(0, 900), (1, 2200)], .5, (0, 0), (.8, 1), (1, 0)); put2(y, x * db(g - 34 - loudest(x)), max(0, t - .3))      # breath drawn in
    return y, None, 0


# ---------- Gerald hums the tune of the Loam Grotto, two octaves down, to himself. He knows most of it.
WRONG = 2 ** (-55 / 1200)                                                            # a little flat, until he notices
HUMMED = [  # start, then (note, seconds): "!" starts flat and slides up to it, "~" is reached without a new breath, "?" is only tried
    (1.0, "D3:1.95 F3~:.75 E3:1.35 C3~:.7 D3~:1.5"),
    (8.2, "F3!:1.4 D3?:.5 Db3:1.0 D3~:1.9"),                                          # not that one. That one
    (14.4, "Bb2:.62 C3~:.7 D3:1.5 A2~:1.2 G2:1.7"),
    (22.6, "D3:1.7 F3~:.7 E3:1.2 C3~:.8 E3?:1.0"),                                    # and how did it go on
    (29.4, "D3!:.6 D3:2.0"),
]


def hummed(r, text):
    """One breath of it: the sound and its length."""
    notes = [t.split(":") for t in text.split()]; d = sum(float(q) for _, q in notes) + .45; n = int(d * SR); t = np.arange(n) / SR
    pts = []; loud = np.zeros(n); at = .06
    for i, (nm, q) in enumerate(notes):
        q = float(q) * r.uniform(.95, 1.06); f = hz(nm.rstrip("!~?")) * 2 ** (r.normal(0, 9) / 1200); near = q * .3
        g = .16 if "~" in nm else .07                                            # how long it takes him to get there
        pts += [(at + g * .6, f * (WRONG if "!" in nm else 1)), (at + q * (.62 if "!" in nm else .5), f), (at + q - .1, f * 2 ** (-(28 if i == len(notes) - 1 else 6) / 1200))]
        up = .11 if "~" in nm else .16; a = np.clip((t - at) / up, 0, 1); z = np.clip((at + q + .06 - t) / (.3 if i == len(notes) - 1 else .14), 0, 1)
        size = r.uniform(.85, 1.05) * (.55 if "?" in nm else 1) * (.93 if "~" in nm else 1)
        loud = np.maximum(loud, size * (a * a * (3 - 2 * a)) * (z * z * (3 - 2 * z)) * (1 - .22 * np.clip((t - at) / q, 0, 1)) * (.78 + .22 * np.clip(1 - np.abs(t - at - near) / near, 0, 1)))
        at += q
    path = [(0, pts[0][1] * .93)] + [(p / d, f) for p, f in pts] + [(1, pts[-1][1] * .96)]
    late = np.clip((loud / loud.max() - .55) * 2, 0, 1)                          # a long note begins to swing a little
    f0 = glide(r, n, path, .0035, .0015) * (1 + .0045 * late * sway(4.8, n, r)); src = folds(r, n, f0, .16, .02, 24, .35)
    shut, half = (mode_filter(src, F, [.024, .017, .011, .007], [1, a, a * .5, a * .2], .03) for F, a in (([255, 1000, 2200, 3300], .3), ([330, 1150, 2350, 3300], .6)))
    soft = np.clip(.5 + .5 * slow_noise(r, n, 1.2), 0, 1) * .6; x = shut * (1 - soft) + half * soft + .3 * mode_filter(src, [135, 240], [.05, .035], [1, .8])      # the lips are closed, the jaw is not
    x = np.tanh(.7 * x / np.abs(x).max())
    x = x / np.abs(x).max() * loud[:len(x)]
    x += .05 * np.pad(tf_noise(r, d, lambda u, f: bump(f, 900, .5) + .4 * bump(f, 2300, .4))[:len(x)], (0, max(0, len(x) - int(d * SR)))) * loud[:len(x)] * .3    # air through the nose
    return x


@loop("gerald_hum", 35.0, -33.0, "Gerald hums the tune of the Loam Grotto to himself, not quite right; Sound.hum() switches it on and off", vol=5.0, stereo=False)
def _(r, L):
    y = np.zeros((2, int((L + 4) * SR)))
    for start, text in HUMMED:
        x = hummed(r, text)
        put2(y, x * db(-20 - loudest(x)), start)
        b = env(tf_noise(r, .42, lambda u, f: bump(f, 1300 + 500 * u, .5) + .3 * bump(f, 3200, .4)), (0, 0), (.6, 1), (.9, .7), (1, 0)); put2(y, b * db(-41 - loudest(b)), start - .5)      # he breathes in
    return y, None, 0


def build_loop(name):
    e = BOOK[name]; r = np.random.default_rng(seed_of(name, 0)); L = e["L"]; n = int(L * SR)
    y, bed, bed_db = e["fn"](r, L)
    ir = [room(r, 1.6, 2400, .012), room(r, 1.6, 2400, .014)]
    y = y + (.14 if name == "gerald_hum" else .55) * np.array([signal.fftconvolve(c, i)[:y.shape[1]] for c, i in zip(y, ir)])
    y = y[:, :n] + np.pad(y[:, n:], ((0, 0), (0, 2 * n - y.shape[1])))
    if bed is not None: y = y + bed * db(bed_db - lufs(bed))
    F = np.fft.rfftfreq(n, 1 / SR); y = np.fft.irfft(np.fft.rfft(y) * (F / 45) ** 2 / (1 + (F / 45) ** 2) / np.sqrt(1 + (F / 9000) ** 4), n)
    if not e["stereo"]: y = np.array([y.mean(0)] * 2)
    y = y * db(e["db"] - lufs(y))
    p = os.path.join(OUT, name + ".ogg"); tmp = os.path.join(os.environ.get("SOUND_WORK", HERE), name + ".wav")

    def encode(at):                                                             # starts the loop somewhere else, and says how rough the join became in the ogg
        z = np.roll(y, -at, 1); save_wav(tmp, z if e["stereo"] else z[0])
        ffmpeg("-i", tmp, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "5", p)
        x = load(p); x = np.concatenate([x[:, -400:], x[:, :400]], 1); return np.abs(np.diff(x, 2)).max(0)[385:415].max()
    spots = [0] if name in ("widow_weeping", "gerald_hum") else [int(n * q / 14) for q in range(14)]
    encode(min(spots, key=encode)); os.remove(tmp)
