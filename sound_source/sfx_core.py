"""Shared tools for the full effect set: a register of sounds, throats, metal, wood, air, and the finishing."""
import json, zlib
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import maximum_filter1d
from synth import *
import bones, effects
from effects import squelch, drops, grit

BOOK = {}                                               # name -> what sounds.json will say, plus how to make it


HAND = [np.random.default_rng(1)]                       # the unsteady hand in every sound; build() gives each its own


# ---------- nothing here may be as clean or as even as a machine ----------
def glide(r, n, path, wander=.010, shake=.005):
    """A pitch curve through [(share, Hz)] as a throat or an arm makes it: rounded corners, never quite on the line."""
    p = np.array(path, float)
    c = PchipInterpolator(p[:, 0], np.log(p[:, 1]))(np.linspace(0, 1, n)) if len(p) > 1 else np.full(n, np.log(p[0, 1]))
    return np.exp(c) * (1 + wander * slow_noise(r, n, 5) + shake * slow_noise(r, n, 26))


def sway(rate, n, r=None):
    """In place of a steady sine: comes and goes at about this rate, sometimes late, sometimes weaker."""
    r = r or HAND[0]
    f = np.broadcast_to(np.asarray(rate, float), (n,)) * np.clip(1 + .22 * slow_noise(r, n, 4), .4, 1.7)
    return np.sin(2 * np.pi * (np.cumsum(f) / SR + r.random())) * np.clip(1 + .25 * slow_noise(r, n, 7), .3, 1.6)


def hum(f, rough=.35, r=None):
    """One partial, rubbed or blown: friction shakes it, and noise clings to its pitch."""
    r = r or HAND[0]; n = len(f)
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * slow_noise(r, n, 6) + .003 * slow_noise(r, n, 31))) / SR
    q = lambda c: lowpass(r.standard_normal(n), c, 1) * (SR / np.pi / c) ** .5
    return np.sin(ph) * (1 + .5 * rough * q(55) + .12 * slow_noise(r, n, 9)) + .5 * rough * q(90) * np.cos(ph)


def harmonics(freq, amps, r=None, rough=.35):
    """Like synth.harmonics, but every overtone lives a little life of its own."""
    r = r or HAND[0]; n = len(freq); y = np.zeros(n); k = 1
    f = freq * (1 + .005 * slow_noise(r, n, 7) + .004 * slow_noise(r, n, 33)); ph = 2 * np.pi * np.cumsum(f) / SR
    q = lambda c: lowpass(r.standard_normal(n), c, 1) * (SR / np.pi / c) ** .5
    while k * f.max() < 8000 and k <= 40:
        y += amps(k) / (1 + (k * f.mean() / 4200) ** 2) * (np.sin(k * ph + 6.28 * r.random()) * (1 + .3 * slow_noise(r, n, 11) + .4 * rough * q(50)) + .5 * rough * q(60 + 20 * k) * np.cos(k * ph)); k += 1
    return y


def modal(dur, freqs, t60s, amps, rng=None, spread=0.0):
    """Struck wood or metal: each tone is a pair a few cents apart, one dying sooner, and none starts at full height."""
    r = rng or HAND[0]; t = tt(dur); y = np.zeros(len(t))
    for i, (f, d, a) in enumerate(zip(freqs, t60s, amps)):
        if f > 15000: continue
        f = f * (1 + r.normal(0, .0015) + spread * r.uniform(-1, 1)); up = 1 - np.exp(-t / r.uniform(.0006, .0022))
        y += a * r.uniform(.85, 1.15) * up * (np.exp(-6.91 * t / d) * np.sin(2 * np.pi * f * t) + r.uniform(.3, .55) * np.exp(-6.91 * t / (d * r.uniform(.45, .75))) * np.sin(2 * np.pi * f * (1 + r.uniform(.0016, .005)) * t + r.random()))
    c = min(len(t), int(.03 * SR)); knock = band(r.standard_normal(c), 250, min(3800, 5 * freqs[0]), 1) * np.exp(-np.arange(c) / 210)
    y[:c] += .30 * sum(amps[:2]) * knock / (np.abs(knock).max() + 1e-9)
    return y


def strike(rng, freqs, t60s, amps, force, hard, dur, grit=.25):
    """bones.strike with a second, weaker answer from the same body, slightly out of tune with it."""
    y = bones.strike(rng, freqs, t60s, amps, force, hard, dur, grit)
    return y + rng.uniform(.35, .6) * bones.strike(rng, np.asarray(freqs) * rng.uniform(1.003, 1.012), np.asarray(t60s) * .65, amps, force, hard * .8, dur, grit)


def thud(f0, f1, dur, fall=30, decay=12):
    """Something heavy landing on earth: skin, a dull body and a puff of dust, not only a falling tone."""
    r = HAND[0]; t = tt(dur); n = len(t)
    f = (f1 + (f0 - f1) * np.exp(-t * fall * r.uniform(.8, 1.2))) * (1 + .02 * slow_noise(r, n, 14)) * r.uniform(.97, 1.03)
    ph = 2 * np.pi * np.cumsum(f) / SR; up = 1 - np.exp(-t / .0018)
    y = np.sin(ph) * np.exp(-t * decay) + .35 * np.sin(1.59 * ph + 1) * np.exp(-t * decay * 1.9) + .2 * np.sin(2.31 * ph + 2) * np.exp(-t * decay * 2.8)
    dust = lowpass(r.standard_normal(n), 5.5 * f1, 2); body = band(r.standard_normal(n), 1.6 * f1, 9 * f1, 1)
    y += .55 * dust / np.std(dust) * np.exp(-t * decay * 1.7) * .5 + .30 * body / np.std(body) * np.exp(-t * max(38, 3 * decay)) * .6
    return fades(y * up, .0015, .04)


def bubble(rng, f, dur, rise=.5):
    """Air leaving mud: a pitch that climbs in its own way, inside a wet skin."""
    t = tt(dur); n = len(t); u = t / dur
    fr = f * (1 + rise * u ** rng.uniform(1.1, 2.4)) * (1 + .02 * slow_noise(rng, n, 40))
    e = np.minimum(1, t / rng.uniform(.002, .006)) * np.exp(-rng.uniform(3.8, 6) * u)
    skin = band(rng.standard_normal(n), f * .7, min(f * 2.6, 15000), 1)
    return fades((hum(fr, .3, rng) + .45 * skin / (np.std(skin) + 1e-9)) * e, .002, .012)


effects.bubble = bubble                                  # drops() falls into the same mud


def sound(name, takes=1, db=-16.0, vol=0.0, pitch=0.04, voices=2, when="", room_=(0.16, 0.3), keep=0, fit=None, over=None):
    """Registers fn(rng, take). db = loudness of the file, vol = starting volume in the game, pitch = random range,
    keep = how many already approved takes come first, fit = the move's length in the game, in seconds,
    over = when nothing of it may be left, not even the room, in seconds."""
    def reg(fn):
        BOOK[name] = dict(fn=fn, takes=takes, db=db, vol=vol, pitch=pitch, voices=voices, when=when, room=room_, keep=keep, fit=fit, over=over)
        return fn
    return reg


def mix(dur, *parts):
    """parts = (start s, sound, loudness dB). Each part is first brought to the same loudness, since nobody can listen.
    Nothing falls exactly on its time or is exactly as loud as planned."""
    y = np.zeros(int(dur * SR)); h = HAND[0]
    for t, x, g in parts:
        x = np.asarray(x); t = t + h.normal(0, .006 * min(1, t / .06)) if t else 0; g = g + np.clip(h.normal(0, .8), -1.6, 1.6)
        put(y, x * db(g - 20 - loudest(x)), max(0, t))
    return y


def white(r, d):
    return r.standard_normal(int(d * SR))


def env(x, *pts):
    """Volume curve; times as shares of the sound's length."""
    return x * curve(np.linspace(0, 1, len(x)), pts)


def speed(x, k):
    """Played k times faster and higher."""
    return np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)


def air(r, d, path, width=0.4, *shape):
    """Noise whose centre follows path [(share, Hz)]."""
    p = np.array(path, float)
    c = glide(r, 400, p, .07, .04)                        # breath and cloth never draw a straight line
    x = tf_noise(r, d, lambda t, f: bump(f, np.interp(t / d, np.linspace(0, 1, 400), c), width))
    return env(x, *(shape or [(0, 0), (.1, 1), (1, 0)]))


def whoosh(r, d, lo, hi, peak=0.35, width=0.4):
    return env(air(r, d, [(0, lo), (peak, hi), (1, lo)], width, (0, 1), (1, 1)), (0, 0), (peak * .5, .25), (peak, 1), (min(.95, peak + .3), .35), (1, 0))


VOWEL = dict(ah=(700, 1150, 2500), oh=(450, 850, 2400), oo=(320, 750, 2300), ee=(290, 2200, 2950), eh=(530, 1800, 2480),
             uh=(600, 1050, 2400), mm=(260, 1000, 2200), rr=(430, 1150, 1600), nn=(300, 1500, 2500))


def folds(r, n, f0, breath, growl, rasp, load):
    """A pair of vocal folds, four times oversampled: no two beats are equally long, wide or strong."""
    N = 4 * n; up = lambda x: np.interp(np.arange(N) / 4, np.arange(n), x); f = up(f0)
    beat = np.floor(np.cumsum(f) / SR / 4).astype(int); m = beat[-1] + 3
    f = f * (1 + (.012 + .025 * growl) * r.standard_normal(m)[beat])
    ph = np.cumsum(f) / SR / 4; beat = np.minimum(np.floor(ph).astype(int), m - 1); fr = ph % 1
    top = np.clip(.42 + .04 * r.standard_normal(m), .3, .55)[beat]; shut = top * r.uniform(1.30, 1.6)
    flow = np.where(fr < top, .5 - .5 * np.cos(np.pi * fr / top), np.where(fr < shut, np.cos(np.pi / 2 * np.clip((fr - top) / (shut - top), 0, 1)), 0))
    strong = (1 + (.10 + .16 * growl) * r.standard_normal(m))
    strong[1::2] *= 1 - growl * .42 * r.uniform(.4, 1.1, len(strong[1::2]))          # a voice breaking up, not a divider
    src = signal.resample_poly(np.diff(flow * strong[beat], prepend=0) * SR * 4 / f, 1, 4)[:n] / 6
    if growl:                                             # loose skin rattling along, without a beat of its own
        src = src * np.clip(1 + growl * (.55 * slow_noise(r, n, rasp * 1.7) + .35 * slow_noise(r, n, 55)), .15, 2.4)
    src = lowpass(src, 2600 + 2600 * load, 1)
    blow = r.standard_normal(n); blow = .6 * blow + .8 * band(blow, 700, 4200, 1)
    return src + 1.25 * breath * blow * (.55 + .8 * (fr[::4][:n] < shut[::4][:n]))


def throat(r, d, pitch, vowels, size=1.0, breath=0.12, growl=0.0, rasp=30, kazoo=0.0, shake=0.012, shape=((0, 0), (.12, 1), (.7, .8), (1, 0))):
    """Something with a mouth. pitch = [(share, Hz)], vowels = names in order, size < 1 = small creature,
    growl = how much the voice breaks up, kazoo = a paper membrane buzzing along."""
    n = int(d * SR); u = np.linspace(0, 1, n)
    f0 = glide(r, n, pitch, .012 + shake * .6, shake * .8) * (1 + .03 * growl * slow_noise(r, n, rasp * 1.5))
    src = folds(r, n, f0, breath, growl, rasp, .5) + .35 * folds(r, n, f0 * (1 + .012 * slow_noise(r, n, 3)), breath, growl, rasp, .2)
    ys = []; own = 1 + .05 * r.standard_normal(5)          # nobody's mouth is the one in the book
    for v in vowels:
        F = [q / size * o for q, o in zip([*VOWEL[v], 3400, 4500], own)]
        ys.append(mode_filter(src, F, [.024, .017, .011, .007, .005], [1, .72, .38, .16, .08], .03))
    pos = np.clip(u * (len(ys) - 1) + .06 * slow_noise(r, n, 7) if len(ys) > 1 else u * 0, 0, len(ys) - 1)
    y = sum(x * np.clip(1 - np.abs(pos - i), 0, 1) for i, x in enumerate(ys))
    y = y + .22 * mode_filter(src, [135 / size ** .5, 240 / size ** .5], [.05, .035], [1, .8])            # and there is a chest under it
    if kazoo:
        q = signal.resample_poly(y / (np.abs(y).max() + 1e-9), 4, 1); b = signal.resample_poly(np.tanh(2.6 * q + .3), 1, 4)[:n]
        y = y / (np.abs(y).max() + 1e-9) + .7 * kazoo * mode_filter(highpass(b, 400), [1150, 2300, 3600], [.005, .004, .003], [1, .7, .35], .12) * np.clip(1 + .4 * slow_noise(r, n, 35), .2, 2)
    return env(np.tanh(.9 * y / (np.abs(y).max() + 1e-9) + .08) - np.tanh(.08), *shape)


def wings(r, d, pitch, shape=((0, 0), (.1, 1), (.8, 1), (1, 0)), dry=0.3):
    """Two pairs of leather wings that never quite beat together."""
    n = int(d * SR); y = np.zeros(n)
    for q, g in ((1, 1), (r.uniform(1.012, 1.03), .7)):
        f = glide(r, n, pitch, .02, .02) * q; ph = np.cumsum(f) / SR; m = int(ph[-1]) + 3; b = np.floor(ph).astype(int)
        beat = (np.sin(np.pi * (ph % 1) ** .7) ** 2) * (1 + .22 * r.standard_normal(m)[b])
        y += g * (np.diff(lowpass(beat, 1500, 1), prepend=0) * 9 + (.5 + dry) * .5 * beat * band(r.standard_normal(n), 500, 4600, 1))
    y = mode_filter(y, [430, 980, 1900, 3300], [.007, .005, .003, .002], [.8, 1, .6, .25], .25) * np.clip(1 + .3 * slow_noise(r, n, 28), .2, 2)
    return env(y, *shape)


def ticks(r, d, times, lo, hi, ring=.02, hard=1.0, amp=None):
    """Many small dry knocks: legs, pins, teeth, buttons."""
    y = np.zeros(int(d * SR))
    for i, t in enumerate(times):
        f = r.uniform(lo, hi)
        put(y, strike(r, [f, 1.67 * f, 2.73 * f], [ring, ring * .6, ring * .4], [1, .6, .35], .7, hard, ring * 2.5, .5), max(0, t),
            (r.uniform(.45, 1) if amp is None else amp[i] * r.uniform(.8, 1.1)))
    return y


def rush_of(a, b, d):
    """Times of ticks whose rate runs from a to b per second."""
    t, out = 0.0, []
    while t < d:
        out.append(t); t += 1 / (a * (b / a) ** (t / d))
    return out


def metal(r, f, ring, bright=.7, dur=None, soft=0.0):
    """Hammered iron held in a hand: a crowd of tones, no single one clean, the high ones gone at once."""
    k = np.r_[1, 1.483, 2.02, 2.71, np.sort(np.exp(r.uniform(np.log(1.2), np.log(8.5), 12)))] * r.uniform(.985, 1.015, 16)
    a = bright ** (np.log2(k) * 2.6) * np.r_[1, .8, .75, .7, r.uniform(.25, .7, 12)]
    y = strike(r, k * f, ring * .8 * k ** -.75, a, .8, .85 - .85 * soft, dur or ring * .9, .55)
    return y * np.clip(1 + .10 * slow_noise(r, len(y), 23), 0, 2)


def sheet(r, f, ring, dents=.6, rattle=.5):
    """Thin beaten metal, a tray or a gate: dozens of tones too close to tell apart, that sag as the blow wears off,
    and something loose that chatters against it for as long as it still moves."""
    d = ring * 1.3; n = int(d * SR); t = tt(d); k = np.sort(np.exp(r.uniform(0, np.log(11), 46))); k[0] = 1
    y = np.zeros(n); sag = 1 + .022 * dents * np.exp(-t / .045) + .004 * slow_noise(r, n, 12)
    for q in k:
        if q * f < 11000:
            on = 1 - np.exp(-t / r.uniform(.0004, .003)); ph = 2 * np.pi * np.cumsum(q * f * sag) / SR
            y += r.uniform(.15, 1) ** 1.6 * q ** -.25 * on * np.exp(-6.91 * t / (ring * q ** -.8 * r.uniform(.4, 1.1))) * np.sin(ph + r.random() * 6)
    scrape = band(r.standard_normal(n), 1.5 * f, min(9 * f, 9000), 1) * np.exp(-t / .018) * np.clip(1 + .8 * slow_noise(r, n, 160), 0, 3)
    y = y / np.std(y[:2000]) + .55 * scrape / np.std(scrape[:2000])
    shake = np.clip(sway(r.uniform(27, 41), n, r) - .25, 0, 1) ** .5 * np.exp(-t / (ring * .33))
    loose = band(r.standard_normal(n), 1900, 6800, 1) * np.clip(1 + slow_noise(r, n, 220), 0, 3)
    return fades(y + rattle * 1.1 * shake * loose / np.std(loose), .0008, .05)


def bell(r, f, ring=1.4, g=.25):
    y = modal(ring * 1.1, [f / 2, f, f * 1.0015, f * 1.193, f * 1.506, f * 2, f * 2.67, f * 3.76],
              [ring * .45, ring, ring * .8, ring * .35, ring * .3, ring * .35, ring * .15, ring * .07], [.10, 1, .5, .2, .12, .3, .16, .12])
    c = min(300, len(y)); y[:c] += g * band(r.standard_normal(c), 2500, 9000) * np.exp(-np.arange(c) / 60)
    return fades(y, .0008, .1)


SKIN = []                                               # the banjo's body, made when it is first needed


def pluck(r, note, dur=1.0, v=.7, mute=0.0):
    """One string of the band's own banjo, close by. mute = the edge of a hand on it."""
    import music_b2 as band_
    if not SKIN: SKIN.append(band_.pot(np.random.default_rng(41), 190, 9500, 110, .085, lambda q: .5 * np.exp(-.5 * (np.log2(q / 310) / .5) ** 2) + np.exp(-.5 * (np.log2(q / 1000) / .9) ** 2) + .7 * np.exp(-.5 * (np.log2(q / 3300) / .6) ** 2), .12)[0])
    f = hz(note) * 2 ** (r.normal(0, 5) / 1200); long = .95 * (250 / f) ** .4 * r.uniform(.85, 1.15) * (1 - .8 * mute)
    exc = band_.pulled(r, f, r.uniform(.09, .24), (3500 + 7000 * v) * (1 - .6 * mute), r.uniform(.25, .6), r.uniform(2, 5))
    y = band_.string(r, f, dur, long, .02 + .1 * mute, exc) + .35 * band_.string(r, f * 2 ** (r.uniform(1, 3) / 1200), dur, 2 * long, .04 + .1 * mute, exc)
    n = len(y); y = band_.bend(y, 14 * v * np.exp(-np.arange(n) / SR / .035) - (100 * (1 - np.clip(np.arange(n) / SR / .08, 0, 1)) ** 1.5 if r.random() < .3 and not mute else 0))
    y = y / np.abs(y).max(); c = min(n, 1400); y[:c] += .4 * lowpass(r.standard_normal(c), 2200) * np.exp(-np.arange(c) / 260)
    return fades(.35 * y + signal.fftconvolve(highpass(y, 120), SKIN[0])[:n], .0008, .06)


def roll(r, notes, gap=.09, dur=1.1, start=0.0, g=0.0, mute=0.0):
    """Notes rolled off by a thumb and two fingers: never even, never equally loud; for mix()."""
    t = np.cumsum(np.r_[0, gap * r.uniform(.45, 1.6, len(notes) - 1)]); loud = r.uniform(-3.5, .5, len(notes)); loud[-1] = 0
    return [(start + a + .001, pluck(r, n, dur, .75 * db(q), mute), g + q) for a, n, q in zip(t, notes, loud)]


def plank(r, f=150, ring=.16, hard=.6):
    return strike(r, np.array([1, 1.58, 2.47, 3.66, 5.8, 9.2]) * f, ring * np.array([1, .8, .55, .35, .22, .12]), [1, 1, .8, .6, .4, .25], .8, hard, ring * 2)


def stone(r, f=420, ring=.05):
    return strike(r, np.array([1, 1.9, 3.3, 5.1, 8.3]) * f, ring * np.array([1, .8, .6, .4, .25]), [1, .9, .8, .6, .4], .9, .9, ring * 3, .7)


def crumbs(r, d, n, lo=900, hi=5000, shape=1.0):
    y = np.zeros(int(d * SR)); grit(r, y, 0, d * .9, n, lo, hi, 1.0, shape); return y


def grind(r, d, f=300, rate=(18, 30), size=1.6):
    """Heavy stone dragged over stone."""
    x = creak(r, d, rate, size)
    low = tf_noise(r, d, lambda t, q: bump(q, f, .7)) * np.clip(1 + .7 * slow_noise(r, int(d * SR), 26), 0, 3)
    return env(x / (np.abs(x).max() + 1e-9) + .5 * low / (np.abs(low).max() + 1e-9), (0, 0), (.08, 1), (.85, .9), (1, 0))


def fizz(r, d):
    y = tf_noise(r, d, lambda t, f: bump(f, 5200, .6)) * np.clip(.4 + slow_noise(r, int(d * SR), 90), 0, 3)
    return y + .5 * crumbs(r, d, int(60 * d), 3000, 9000)[:len(y)]


def reed(r, f, d, vel=.8, scoop=.06, muted=0.0):
    """Brass: the louder the brighter, lips a little late."""
    n = int(d * SR); t = np.arange(n) / SR
    a = np.minimum(1, t / .035) * np.clip((d - t) / .06, 0, 1) * (1 + .05 * slow_noise(r, n, 8))
    fr = f * (1 - scoop * np.exp(-t / .03)) * (1 + .004 * slow_noise(r, n, 6))
    y = harmonics(fr * (1 + .006 * np.clip((t - .25) / .3, 0, 1) * sway(5.2, n, r)), lambda k: (a * vel) ** (1 + .22 * (k - 1)) * min(1, k / 2.0) / k ** .6)
    y += .16 * band(r.standard_normal(n), 500, 3600, 1) * a * np.clip(1 + .5 * slow_noise(r, n, 40), 0, 2)
    return mode_filter(y, [600, 1350, 2500], [.006, .005, .003], [.8, 1, .6], .35 - .25 * muted)


def pea(r, d, f=2350, trill=34):
    """A pea whistle: a narrow storm of air, with a ball in it that knocks about as it likes."""
    n = int(d * SR); w = sway(trill, n, r) * .8 + .5 * slow_noise(r, n, trill * 1.6)
    fr = f * r.uniform(.98, 1.02) * (1 + .020 * w + .012 * slow_noise(r, n, 9)) * (1 - .05 * np.exp(-tt(d)[:n] / .02))
    a = np.clip(.68 + .30 * w, .12, 1.3)
    storm = tf_noise(r, d, lambda t, q: bump(q, f, .10) + .25 * bump(q, 2 * f, .12) + .12 * bump(q, 4200, .7))[:n]
    y = (hum(fr, .8, r) + .16 * hum(2 * fr, .9, r) + .3 * hum(fr * 1.021, .9, r)) * a + .75 * storm / np.std(storm) * (.5 + .5 * a)
    return env(lowpass(y, 5200, 1), (0, 0), (.08, 1), (.8, .9), (1, 0))


def splat(r, size=1.0):
    d = .22 * size ** .5
    y = np.zeros(int((d + .3) * SR))
    put(y, squelch(r, d, 1300 / size, 340 / size), 0, 1.6)
    put(y, thud(170 / size ** .5, 80 / size ** .5, .16, 40, 28), 0, .5)
    drops(r, y, .05, d + .22, 8, 600 / size, 1600 / size, .18)
    return y


def seed_of(name, k):
    return zlib.crc32(f"{name}/{k}".encode())


WALLS = room(np.random.default_rng(47), .95, 2500, .011)  # one cellar for everything, like the band's


def soften(x, ceiling, most):
    """Gives way slowly in place of flattening: gain may fall by at most `most` dB, and takes its time to come back."""
    pk = maximum_filter1d(np.abs(x), int(.010 * SR)); g = np.minimum(1, ceiling / np.maximum(pk, 1e-9)); g = np.maximum(g, db(-most))
    k = np.exp(-1 / (.05 * SR)); s = np.log(g); out = np.empty_like(s); now = 0.0
    for i in range(0, len(s), 16):                        # falls at once (the filter looked ahead), rises in 50 ms
        now = min(s[i:i + 16].min(), now * k ** 16); out[i:i + 16] = now
    h = np.hanning(int(.008 * SR)); return x * np.exp(np.convolve(np.pad(out, len(h) // 2, mode="edge"), h / h.sum(), "same")[len(h) // 2:len(h) // 2 + len(x)])


def finish(name, y):
    e = BOOK[name]
    r = np.random.default_rng(seed_of(name, 99))
    wet, t60 = e["room"]; far = .05 if t60 < .28 else .10
    y = np.pad(y, (0, int((max(t60, .95) + .1) * SR)))
    y = y + (wet + .04) * signal.fftconvolve(y, room(r, max(t60, .3), 2700, .004))[:len(y)] + far * signal.fftconvolve(y, WALLS)[:len(y)]
    y = lowpass(lowpass(highpass(y, 38), 12000, 1), 15000, 1); y /= np.abs(y).max()
    q = signal.resample_poly(y, 4, 1); y = signal.resample_poly(np.tanh(1.1 * q + .07) - np.tanh(.07), 1, 4)[:len(y)]     # warm, and nothing folds back
    want = e["db"]; g = min(db(want - loudest(y)), db(-2.0) * db(3.5) / np.abs(y).max())
    for _ in range(4):                                      # a short click may stay quieter than the rest; it is not squashed
        z = soften(y * g, db(-2.0), 3.5); g = min(g * db(want - loudest(z)), db(-2.0) * db(3.5) / np.abs(y).max())
    z = limit(soften(y * g, db(-2.0), 3.5), -1.5)
    m = np.sqrt(np.convolve(z ** 2, np.ones(882) / 882, "same"))
    last = np.flatnonzero(m > m.max() * db(-54))[-1] + int(.02 * SR); z = z[:last]
    if e["fit"] and e["fit"] < 3:                           # a warning is over when the blow falls: only the room is left
        a = int((e["fit"] - .02) * SR); w = np.ones(len(z)); m = min(int(.32 * SR), max(1, len(z) - a)); w[a:a + m] = np.cos(np.linspace(0, np.pi / 2, len(w[a:a + m]))) ** 2; w[a + m:] = 0
        z = (z * w)[:a + m]
    if e["over"]:
        z = z[:int((e["over"] - .003) * SR)]; m = max(0, len(z) - int((e["over"] - .20) * SR)); z[len(z) - m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return np.r_[np.zeros(int(.003 * SR)), fades(z - z.mean(), .0012, min(.12, len(z) / SR / 4))]        # a breath of silence, so that Vorbis has room to begin


def store(name, k, z):
    """Short ones as they are, longer ones as good Vorbis."""
    wav, ogg = (os.path.join(OUT, f"{name}_{k + 1}{x}") for x in (".wav", ".ogg"))
    for old in (wav, ogg):
        if os.path.exists(old): os.remove(old)
    if len(z) < .6 * SR:
        save_wav(wav, z); return
    tmp = os.path.join(os.environ.get("SOUND_WORK", HERE), f"{name}_{k + 1}.tmp.wav"); save_wav(tmp, z)
    ffmpeg("-i", tmp, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "6", ogg); os.remove(tmp)


def make(name, k, seed=None):
    HAND[0] = np.random.default_rng(seed_of(name, k + 1000) if seed is None else seed + 1)
    return finish(name, BOOK[name]["fn"](np.random.default_rng(seed_of(name, k) if seed is None else seed), k))


def build(names):
    for name in names:
        e = BOOK[name]
        for k in range(e["keep"], e["takes"]):
            store(name, k, make(name, k))
