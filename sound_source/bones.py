"""A skeleton's worth of percussion. Every strike differs in force, place and pitch."""
from synth import *

PAN = dict(skull=0.05, thigh=-0.22, pelvis=0.38, jaw=-0.48, rib=0.6, fingers=-0.8, teeth=0.85, spine=0.0)
KIT = list(PAN)                                        # deepest first
SAY = dict(skull="skull, deep and hollow", thigh="thigh bone", pelvis="pelvis knock", jaw="jaw, with its little bounce",
           rib="ribs, dry clacks", fingers="finger-bone rattle", teeth="loose teeth, shaken", spine="stick down the spine")


def strike(rng, freqs, t60s, amps, force, hard, dur, grit=0.25):
    """A stick meets bone: a short push (shorter when hit harder) wakes the modes that the place allows."""
    n = int(dur * SR)
    w = max(6, int(SR * 0.001 * (2.6 - 2.1 * hard) * (1.35 - 0.5 * force)))
    push = np.zeros(n)
    push[:w] = np.hanning(w + 2)[1:-1] / w * 4
    g = rng.standard_normal(4 * w) * np.exp(-np.arange(4 * w) / w)
    push[:len(g)] += grit * g / w
    place = rng.uniform(0.16, 0.46)
    tune = 1 + rng.uniform(-0.022, 0.022)
    y = 0.12 * push * w / 4
    for k, (f, d, a) in enumerate(zip(freqs, t60s, amps)):
        a = a * (0.35 + abs(np.sin(np.pi * (k + 1) * place))) * rng.uniform(0.8, 1.2)
        d = d * rng.uniform(0.85, 1.15)
        if f > 17000:                                    # above hearing, and it would fold back as a wrong tone
            continue
        r = 10 ** (-3 / (d * SR)); w0 = 2 * np.pi * f * tune * (1 + rng.uniform(-0.012, 0.012)) / SR
        y = y + a * signal.lfilter([0, np.sin(w0)], [1, -2 * r * np.cos(w0), r * r], push)
    return fades(y, 0.0003, min(0.05, dur / 4))


def skull(rng, v):
    y = strike(rng, [79, 128, 226, 372, 585, 905, 1430, 2250], [0.42, 0.26, 0.15, 0.10, 0.07, 0.05, 0.035, 0.02],
               [1.0, 0.6, 0.9, 1.5, 1.8, 1.7, 1.3, 0.8], v, 0.62, 0.6)
    puff = band(rng.standard_normal(len(y)), 90, 420, 1) * np.exp(-tt(0.6)[:len(y)] * 26)
    return y + 0.10 * np.abs(y).max() * puff             # air leaves the eye sockets


def thigh(rng, v):
    return strike(rng, [106, 197, 334, 548, 872, 1390, 2130], [0.26, 0.17, 0.11, 0.075, 0.05, 0.035, 0.02],
                  [1.0, 0.7, 1.0, 1.25, 1.2, 0.9, 0.6], v, 0.62, 0.45)


def pelvis(rng, v):
    return strike(rng, [176, 268, 431, 716, 1140, 1920, 2900], [0.15, 0.12, 0.08, 0.055, 0.04, 0.025, 0.015],
                  [1.0, 0.8, 0.7, 0.6, 0.45, 0.35, 0.2], v, 0.6, 0.3)


def jaw(rng, v):
    y = np.zeros(int(0.32 * SR))
    f = [238, 402, 655, 1060, 1730, 2700]
    put(y, strike(rng, f, [0.10, 0.08, 0.06, 0.04, 0.025, 0.015], [1, .9, .7, .6, .4, .3], v, 0.6, 0.2), 0)
    t = rng.uniform(0.055, 0.085)
    put(y, strike(rng, f, [0.07, 0.06, 0.04, 0.03, 0.02, 0.012], [.7, .9, .8, .7, .5, .4], v * 0.6, 0.8, 0.14), t, rng.uniform(0.25, 0.5))
    for _ in range(rng.integers(1, 4)):
        put(y, strike(rng, [rng.uniform(2600, 4200), 6100], [0.012, 0.008], [1, .5], v, 1, 0.03), t + rng.uniform(0, 0.05), 0.10)
    return y


def rib(rng, v, which=None):
    f = [540, 655, 800, 985, 1210][rng.integers(5) if which is None else which]
    return strike(rng, np.array([1, 2.24, 3.86, 5.9]) * f, [0.055, 0.035, 0.02, 0.012], [1, .8, .5, .3], v, 0.8, 0.12, 0.45)


def fingers(rng, v):
    """Small bones spilled across a table edge."""
    y = np.zeros(int(0.42 * SR))
    t = 0.0
    n = rng.integers(7, 12)
    for i in range(n):
        f = rng.uniform(1700, 3900)
        put(y, strike(rng, [f, 1.71 * f, 2.6 * f], [0.022, 0.014, 0.008], [1, .7, .4], v, 0.9, 0.05, 0.6), t, rng.uniform(0.35, 1) * (1 - 0.55 * i / n))
        t += rng.uniform(0.012, 0.045) * (0.8 + 0.7 * i / n)
    return y


def teeth(rng, v):
    """A handful of teeth in a cupped hand, one shake there and back."""
    y = np.zeros(int(0.36 * SR))
    for _ in range(rng.integers(30, 44)):
        t = (0.05 if rng.random() < 0.62 else 0.17) + rng.normal(0, 0.022)
        f = rng.uniform(2600, 6800)
        put(y, strike(rng, [f, 1.6 * f], [0.012, 0.007], [1, .5], v, 1, 0.03, 0.8), max(0, t), rng.uniform(0.15, 1) ** 1.5)
    return y + 0.6 * mode_filter(y, [780, 1250], [0.02, 0.015], [1, 1])


def spine(rng, v):
    """A stick dragged down the vertebrae."""
    y = np.zeros(int(0.85 * SR))
    t = 0.0
    n = rng.integers(10, 14)
    for i in range(n):
        f = 1250 * (430 / 1250) ** (i / n) * rng.uniform(0.94, 1.06)
        put(y, strike(rng, [f, 1.9 * f, 3.3 * f], [0.05, 0.03, 0.015], [1, .7, .5], v, 0.75, 0.12, 0.5), t, rng.uniform(0.55, 1) * (0.6 + 0.4 * i / n))
        t += rng.uniform(0.036, 0.058)
    return y


_gain = {}


def play(name, rng, v):
    """One strike at force v (0..1), with every member of the kit first brought to equal loudness."""
    fn = globals()[name]
    if name not in _gain:
        r = np.random.default_rng(3)
        _gain[name] = db(-20 - np.mean([loudest(fn(r, 0.8)) for _ in range(6)]))
    return fn(rng, v) * _gain[name] * v ** 1.4
