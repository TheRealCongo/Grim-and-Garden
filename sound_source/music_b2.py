"""World 1, direction B, second version: the same crooked tune played by a small band in one room.
Usage: python music_b2.py <banjo|bass|saw|bow|bones|air> (one player each), then: python music_b2.py mix"""
import sys, json
from scipy.ndimage import map_coordinates
from synth import *
import bones
from music import parse, bone_bar

WORK = os.environ.get("SOUND_WORK", os.path.join(HERE, "work"))
os.makedirs(WORK, exist_ok=True)
TAIL = 6.0


# ---------- time: one shared pulse that breathes, then each player's own habits ----------
def setup(name, bars, bpm, lean=(4, 8, 12, 16, 20, 24), swing=0.61, seed=12):
    """Everything below plays the piece set up here; band.py sets up the others."""
    global NAME, BARS, START, BEATS, N, L, GRID, SWING
    NAME, BARS, SWING = name, list(bars), swing
    START = np.r_[0, np.cumsum(BARS)]
    BEATS = int(START[-1])
    N = round(BEATS * 60 / bpm * SR)
    L = N / SR
    r = np.random.default_rng(seed); b = np.arange(BEATS)
    beat = 1 + sum(0.006 * np.sin(2 * np.pi * (k * b / BEATS + r.random())) for k in (3, 5, 8, 13))
    for s in START[np.array(lean, int)]:
        beat[s - 2:s] *= 1.028                          # lean back before a new phrase
    GRID = np.r_[0, np.cumsum(beat)] / beat.sum() * L


setup("music_b2", [4, 4, 4, 4, 4, 4, 4, 6, 4, 4, 4, 4] * 2, 86)     # bar eight still waits two beats too long


def at(b, swing=True):
    w = np.floor(b); f = b - w
    if swing:
        f = f / 0.5 * SWING if f <= 0.5 else SWING + (f - 0.5) / 0.5 * (1 - SWING)
    b = w + f
    return float(np.interp(b, np.arange(BEATS + 1), GRID) if b <= BEATS else L + np.interp(b - BEATS, np.arange(BEATS + 1), GRID))


class Feel:
    """Drags or pushes, wandering slowly, with a little shake on every note."""
    def __init__(self, rng, offset, wander, shake):
        self.r, self.o, self.w, self.s, self.x = rng, offset, wander, shake, 0.0

    def __call__(self):
        self.x = 0.8 * self.x + 0.6 * self.r.normal(0, self.w)
        return (self.o + self.x + self.r.normal(0, self.s)) / 1000


def seat(buf, x, t, g=1.0, pan=0.0):
    """Two ears: level and arrival time."""
    d = int(abs(pan) * 0.00045 * SR)
    a = (pan * 0.85 + 1) * np.pi / 4
    x = np.atleast_2d(x)
    l, r = x[0], x[-1]
    t = max(0.0, t)
    put(buf[0], l, t + (d / SR if pan > 0 else 0), g * np.cos(a))
    put(buf[1], r, t + (d / SR if pan < 0 else 0), g * np.sin(a))


# ---------- strings ----------
def string(rng, f, dur, t60, damp, exc, stiff=-0.3, nap=2):
    """Plucked string: tuned delay loop with losses, and stiffness that sharpens the upper partials."""
    P = SR / f
    w = 2 * np.pi / P
    z = np.exp(-1j * w)
    pd = -np.angle((stiff + z) / (1 + stiff * z)) / w * nap
    M = int(np.floor(P - 2 - pd)); D = P - 1 - pd - M
    k = np.arange(4)
    lag = np.array([np.prod([(D - j) / (i - j) for j in k if j != i]) for i in k])
    num = np.convolve([damp, 1 - 2 * damp, damp], lag) * 10 ** (-3 / (f * t60))
    den = np.array([1.0])
    for _ in range(nap):
        num = np.convolve(num, [stiff, 1]); den = np.convolve(den, [1, stiff])
    a = np.zeros(M + len(num)); a[:len(den)] = den; a[M:] -= num
    x = np.zeros(int(dur * SR)); m = min(len(x), len(exc)); x[:m] = exc[:m]
    return signal.lfilter(den, a, x)


def pulled(rng, f, pos, bright, rough, snap=0.0):
    """The shape a finger leaves behind, never twice the same."""
    P = int(round(SR / f)); s = max(2, int(pos * P))
    x = np.r_[np.linspace(0, 1, s), np.linspace(1, 0, P - s)]
    x = np.diff(np.r_[x, 0], prepend=0) * P * 0.25
    x = x + snap * np.diff(x, append=x[-1])              # a light bridge passes the corner of the wave, not its bulk
    x += rough * rng.standard_normal(len(x))
    x -= x.mean()
    return lowpass(np.r_[x, np.zeros(P)], bright, 1)


def bend(y, cents):
    """Play y back along a pitch curve (cents per sample): slides, hammer-ons, strain at the pluck."""
    if np.abs(cents).max() < 0.5:
        return y
    pos = np.cumsum(2 ** (cents / 1200)); pos -= pos[0]
    return map_coordinates(y, [np.minimum(pos, len(y) - 1)], order=3, mode="constant")


def pot(rng, lo, hi, count, t_lo, shape, dur):
    """Impulse response of an instrument body for two ears: many crowded, quickly dying modes."""
    t = tt(dur)
    f = np.exp(np.sort(rng.uniform(np.log(lo), np.log(hi), count)))
    ir = np.zeros((2, len(t)))
    for q in f:
        d = t_lo * (lo / q) ** 0.6 * rng.uniform(0.7, 1.3)
        a = rng.uniform(0.4, 1.3)
        w = np.exp(-6.91 * t / d)
        for e in (0, 1):
            ir[e] += a / (q * d) ** 0.5 * rng.uniform(0.55, 1.2) * w * np.sin(2 * np.pi * q * t + rng.uniform(-0.8, 0.8) * (q > 500))
    ir[:, :6] *= np.linspace(0, 1, 6)
    # low modes ring longer and lie closer, which would act as a blanket: even that out, so `shape` is what is heard
    n = 1 << 15
    F = np.fft.rfftfreq(n, 1 / SR); S = np.fft.rfft(ir, n)
    c = lo * 0.5 * 2 ** (np.arange(0, np.log2(SR / 2 / (lo * 0.5)), 0.25))
    P = (np.abs(S) ** 2).mean(0)
    env = np.array([np.sqrt((P * bump(np.maximum(F, 1), q, 0.3)).sum() / bump(np.maximum(F, 1), q, 0.3).sum()) for q in c])
    want = shape(c) * (c / lo) ** 3 / (1 + (c / lo) ** 3)
    ir = np.fft.irfft(S * np.interp(F, c, want / (env + env.max() * 1e-3)), n)[:, :len(t)]
    ir *= np.minimum(1, (dur - t) / (0.3 * dur))
    return ir / np.sqrt((ir ** 2).sum(1, keepdims=True))


def through(y, ir, dry):
    return np.array([dry * y + signal.fftconvolve(y, c)[:len(y)] for c in ir])


def buzz(y, amount, floor=0.4):
    p = np.abs(y).max() + 1e-9
    return y + amount * p * highpass(np.maximum(0, np.abs(y / p) - floor), 1400)


# ---------- banjo ----------
OPEN = [("G4", 0), ("D3", 4), ("G3", 3), ("C4", 2), ("D4", 1)]     # old "mountain" tuning
CHORD = {"G": ["G3", "D4", "G4"], "F": ["F3", "A3", "C4"], "C": ["G3", "C4", "E4"], "Db": ["Ab3", "Db4", "F4"], "D": ["A3", "D4", "G4"]}


def which_string(m):
    return 0 if m == 67 else 4 if m < 55 else 3 if m < 60 else 2 if m == 60 else 1


# s slide up into it, h hammered on from below, x also brush the chord after it, . damped short
RIFF = ["G3x:1 -:.5 G4:.5 Bb3h:.5 C4:.5 -:.5 G4:.5", "D4s:.5 Db4:.5 C4:.5 G4:.5 Bb3:.5 G3x:1 -:.5",
        "F3x:1 -:.5 G4:.5 A3:.5 C4x:1 G4:.5", "Bb3:.5 A3h:.5 G3:1 -:1 D4s:.5 G4:.5",
        "G4x:1.5 E4:.5 G4:.5 C4:.5 F4s:1", "D4x:1 -:.5 G4:.5 D4h:.5 C4:.5 Bb3:.5 G3:.5",
        "Db4x:1 -:.5 F4:.5 Ab3:1 Db4s:.5 F4:.5", "D4:.5 C4:.5 A3:.5 G4:.5 D3x:1 -:3",
        "G3.:.5 -:1.5 Bb3.:.5 -:1.5", "C4:.5 -:1 G4:.5 Db4s:.5 C4:.5 Bb3:.5 G4:.5",
        "D4x:1 -:.5 G4:.5 A3h:.5 C4:.5 -:.5 G4:.5", "Bb3:.5 A3:.5 G3x:1.5 G4:.5 -:1",
        # second time round: holes first, then the banjo takes the tune an octave down
        "G3:1.5 G4:.5 -:2", "-:1.5 G4:.5 Bb3:.5 G3.:.5 -:1", "D4s:1.5 G4:.5 D4:1 F4h:1", "E4:1 -:.5 G4:.5 C4:1 D4s:1",
        "-:1.5 G4:.5 -:2", "-:1.5 G4:.5 D4:.5 C4:.5 Bb3:1", "Db4:1 -:1 Ab3:1.5 F4:.5", "D4x:1 -:5",
        "-:4", "-:3 Bb3h:.5 G4:.5", "D4x:1 -:.5 G4:.5 A3h:.5 C4:.5 -:.5 G4:.5", "Bb3:.5 A3:.5 G3x:3"]
TAPS = (0, 4, 8, 12, 15, 19, 20, 22)
HARM = "G G F G C G Db D G C D G".split()


def tokens(text):
    out = []
    for b, nm, d in parse(text)[0]:
        core = nm.rstrip("shx.")
        out.append((b, core, d, nm[len(core):]))
    return out


def part_banjo():
    rng = np.random.default_rng(41)
    ir = pot(rng, 190, 9500, 110, 0.085, lambda q: 0.5 * np.exp(-0.5 * (np.log2(q / 310) / 0.5) ** 2) + np.exp(-0.5 * (np.log2(q / 1000) / 0.9) ** 2) + 0.7 * np.exp(-0.5 * (np.log2(q / 3300) / 0.6) ** 2), 0.12)
    feel = Feel(rng, 13, 7, 7)
    ev = []
    for i, text in enumerate(RIFF):
        for b, nm, d, fl in tokens(text):
            m = midi(nm); drone = m == 67 and d < 1
            strong = b == int(b) and b % 2 == 0
            v = (0.36 if drone else 0.62) * (1.25 if strong else 0.9) * np.exp(rng.normal(0, 0.24)) * (1.12 if i % 4 == 2 else 1)
            t = max(0.0, at(START[i] + b) + feel())
            ev.append([t, m, min(v, 1.1), fl, drone])
            if "x" in fl:                                # the back of the nails across the skin and strings
                tb = at(START[i] + b + (0.5 if d < 1.4 else 1)) + feel()
                for q, c in enumerate(CHORD[HARM[i % len(HARM)]]):
                    ev.append([tb + q * rng.uniform(0.007, 0.015), midi(c), 0.24 * np.exp(rng.normal(0, 0.25)), "n", False])
    ev.sort(key=lambda e: e[0])
    dry = np.zeros(int((L + TAIL) * SR))
    for j, (t, m, v, fl, drone) in enumerate(ev):
        stop = next((e[0] for e in ev[j + 1:] if which_string(e[1]) == which_string(m) and e[0] > t + 0.03), t + 3)
        dur = min(stop - t + 0.03, 2.6)
        if "." in fl: dur = min(dur, 0.17)
        f = hz(m) * 2 ** (rng.normal(0, 2.5) / 1200)
        pos = rng.uniform(0.07, 0.13) if drone else rng.uniform(0.09, 0.24)
        br = 3500 + 8500 * min(v, 1) * rng.uniform(0.7, 1.3)
        exc = pulled(rng, f, pos, br, rng.uniform(0.25, 0.6), rng.uniform(3, 6))
        t60 = 0.95 * (250 / f) ** 0.4 * rng.uniform(0.85, 1.15)
        y = string(rng, f, dur, t60, 0.02, exc) + 0.35 * string(rng, f * 2 ** (rng.uniform(1, 3) / 1200), dur, t60 * 2.1, 0.04, exc)
        n = len(y); tm = np.arange(n) / SR
        c = 14 * min(v, 1) * np.exp(-tm / 0.035)
        if "s" in fl:
            c = c - 100 * rng.integers(1, 3) * (1 - np.clip((tm - 0.03) / 0.09, 0, 1)) ** 1.5
        if "h" in fl:
            c = c - 200 * (tm < 0.085)
        elif dur > 0.7 and not drone:
            c = c + 7 * np.sin(2 * np.pi * rng.uniform(4, 5.5) * tm) * np.clip((tm - 0.25) / 0.3, 0, 1)
        y = bend(y, c)
        if "h" in fl:                                    # the finger landing
            k = int(0.085 * SR)
            y[k:] += 0.5 * string(rng, f, dur, t60, 0.09, pulled(rng, f, 0.5, 1800, 0.2))[:n - k]
        if rng.random() < 0.35 and not drone:
            y = buzz(y, rng.uniform(0.15, 0.5))
        y /= np.abs(y).max() + 1e-9
        rel = min(n, int(rng.uniform(0.02, 0.05) * SR))
        y[-rel:] *= np.linspace(1, 0, rel) ** 1.5
        nail = band(rng.standard_normal(int(0.009 * SR)), rng.uniform(900, 2200), rng.uniform(4500, 9000), 1) * np.hanning(int(0.009 * SR))
        put(dry, nail, max(0, t - 0.004), v * rng.uniform(0.15, 0.55) * (1.7 if "n" in fl else 1))
        put(dry, y, t, v)
        if not drone and rng.random() < 0.6:             # knuckle on the skin
            put(dry, lowpass(rng.standard_normal(1400), 2200) * np.exp(-np.arange(1400) / 260), t + rng.uniform(0, 0.006), 0.45 * v)
    for i in TAPS:                                       # palm taps on the head
        put(dry, bones.strike(rng, [205, 330, 498, 710, 1010], [.09, .07, .05, .035, .02], [1, .9, .6, .5, .3], 0.6, 0.3, 0.2), at(START[i] + 3) + feel(), rng.uniform(0.10, 0.2))
    sym = np.zeros_like(dry)                             # the strings nobody touched answer anyway
    for nm, _ in OPEN:
        sym += string(rng, hz(nm), (len(dry) + 0.5) / SR, 1.6, 0.06, 0.012 * dry)
    y = through(highpass(dry + sym, 120), ir, 0.35)
    y = np.array([lowpass(c, 8500, 1) for c in y])
    st = np.zeros((2, len(dry)))
    a = (-0.55 * 0.85 + 1) * np.pi / 4
    st[0] = y[0] * np.cos(a); st[1, 14:] = y[1][:-14] * np.sin(a)
    save_stem("banjo", st)


# ---------- plucked bass ----------
BASS = ["G2:1.5 D2.:.5 G2:1 -:1", "G2:1.5 -:.5 D2:1 F2s:1", "F2:1.5 C2.:.5 F2:1 -:1", "G2:2 D2:1 -:.5 Bb2.:.5",
        "C2:1.5 G2.:.5 C3:1 -:1", "G2:1.5 -:.5 D2:1 G2.:1", "Db2s:2 Ab2:1 Db2:1", "D2:2 A2:1 D2:1 -:2",
        "G2:.5 -:3.5", "C2:.5 -:2.5 Db2s:1", "D2:1.5 A2.:.5 D2:1 -:1", "G2:2 D2:1 -:1",
        "G2:3 -:1", "-:2 D2:1 F2.:1", "G2:1.5 D2.:.5 -:2", "C2s:2 G2:2",
        "C2:1.5 G2.:.5 -:2", "G2:2 -:2", "Db2s:3 -:1", "D2:2 -:4",
        "-:4", "-:3 Db2.:1", "D2:1.5 A2.:.5 D2:1 -:1", "G2s:4"]


def part_bass():
    rng = np.random.default_rng(42)
    ir = pot(rng, 58, 4200, 80, 0.16, lambda q: np.exp(-0.5 * (np.log2(q / 105) / 0.7) ** 2) + 0.9 * np.exp(-0.5 * (np.log2(q / 260) / 0.9) ** 2) + 0.6 * np.exp(-0.5 * (np.log2(q / 1100) / 1.0) ** 2), 0.3)
    feel = Feel(rng, 4, 6, 6)
    dry = np.zeros(int((L + TAIL) * SR))
    ev = []
    for i, text in enumerate(BASS):
        for b, nm, d, fl in tokens(text):
            v = 0.8 * (1.12 if b == 0 else 0.85) * np.exp(rng.normal(0, 0.16)) * (0.6 if "." in fl else 1)
            ev.append((max(0.0, at(START[i] + b) + feel()), midi(nm), v, fl))
    for j, (t, m, v, fl) in enumerate(ev):
        nxt = ev[j + 1][0] if j + 1 < len(ev) else t + 3
        dur = min(nxt - t + 0.12, 3.2) if "." not in fl else 0.28
        f = hz(m)
        exc = pulled(rng, f, rng.uniform(0.13, 0.26), 1400 + 2600 * v * rng.uniform(0.7, 1.4), rng.uniform(0.08, 0.2), rng.uniform(1.5, 4))
        y = string(rng, f, dur, 2.4 * rng.uniform(0.8, 1.2), 0.045, exc, -0.2, 1) + 0.3 * string(rng, f * 1.0015, dur, 4.0, 0.1, exc, -0.2, 1)
        tm = np.arange(len(y)) / SR
        c = 10 * v * np.exp(-tm / 0.06)
        if "s" in fl:
            c = c - 200 * (1 - np.clip((tm - 0.02) / 0.13, 0, 1)) ** 1.3
        y = buzz(bend(y, c), rng.uniform(0.10, 0.45), 0.35)          # string growling on the fingerboard
        y /= np.abs(y).max()
        rel = min(len(y), int(0.09 * SR)); y[-rel:] *= np.linspace(1, 0, rel) ** 2
        put(dry, y, t, v)
        thumb = band(rng.standard_normal(int(0.05 * SR)), 120, 1500, 1) * np.exp(-tt(0.05) * 90)
        put(dry, thumb, max(0, t - 0.006), v * rng.uniform(0.25, 0.6))
        if "s" in fl or rng.random() < 0.25:             # a hand moving along wound strings
            d = rng.uniform(0.07, 0.14); f0 = rng.uniform(900, 1500)
            put(dry, tf_noise(rng, d, lambda q, F: bump(F, f0 * (1 + 3 * q), 0.12) + 0.4 * bump(F, 2 * f0 * (1 + 3 * q), 0.12)) * np.hanning(int(d * SR)), max(0, t - d), 0.22)
        if rng.random() < 0.22:                          # ghost note, only skin and string
            put(dry, y[:int(0.06 * SR)] * np.exp(-tt(0.06) * 60), t + (nxt - t) * 0.61, 0.25)
    y = through(highpass(dry, 34), ir, 0.35)
    save_stem("bass", y * np.array([[0.72], [0.70]]))


# ---------- bowed low string, simulated sample by sample ----------
def bowed_string(rng, f, dur, force):
    """Friction bow on a string: sticks, slips and scratches by itself. 22 kHz, then doubled."""
    fs = SR // 2
    n = int(dur * fs)
    t = np.arange(n) / fs
    speed = (0.10 + 0.05 * force) * np.minimum(1, t / 0.30) * np.clip((dur - t) / 0.45, 0, 1) * (1 + 0.13 * slow_noise(rng, n, 5))
    speed = (speed + 0.004 * rng.standard_normal(n) * np.minimum(1, t / 0.05)).tolist()
    slope = (4.0 - 1.6 * force + 0.7 * slow_noise(rng, n, 3)).tolist()
    P = fs / f * 1.0 - 2.55
    beta = rng.uniform(0.10, 0.145)
    lb = max(3.0, P * beta); ln = P - lb
    lbi, lbf = int(lb), lb - int(lb); lni, lnf = int(ln), ln - int(ln)
    B = [0.0] * (lbi + 2); K = [0.0] * (lni + 2)
    nb, nk = len(B), len(K); ib = ik = 0
    lp = 0.0; out = [0.0] * n
    for i in range(n):
        b0 = B[(ib - lbi) % nb]; b1 = B[(ib - lbi - 1) % nb]
        k0 = K[(ik - lni) % nk]; k1 = K[(ik - lni - 1) % nk]
        yb = b0 + lbf * (b1 - b0); yk = k0 + lnf * (k1 - k0)
        lp = 0.62 * yb * 0.965 + 0.38 * lp
        dv = speed[i] + lp + yk
        s = abs(dv * slope[i]) + 0.75
        s = s * s; s = 1 / (s * s)
        if s > 0.98: s = 0.98
        w = dv * s
        B[ib] = w - yk; K[ik] = w - lp
        ib = (ib + 1) % nb; ik = (ik + 1) % nk
        out[i] = yb
    return signal.resample_poly(np.array(out), 2, 1)


def rosin(rng, n):
    """Dry hair on the string."""
    return 0.10 * band(rng.standard_normal(n), 1100, 5200, 1) * np.clip(1 + 0.7 * slow_noise(rng, n, 14), 0, 3) * np.minimum(1, np.linspace(0, 1, n) * 8) * np.minimum(1, np.linspace(1, 0, n) * 6)


BOW = [(4, "C2:4"), (5, "G2:4"), (6, "Db2:4"), (7, "D2:4.5"), (10, "D2:4"), (11, "G2:4"),
       (12, "G2:7.6"), (14, "F2:4"), (15, "C2:4"), (17, "G2:4"), (18, "Db2:4"), (19, "D2:5.5"), (22, "D3:2 A2:2 | G2:4")]


def part_bow():
    rng = np.random.default_rng(43)
    ir = pot(rng, 90, 5200, 90, 0.10, lambda q: np.exp(-0.5 * (np.log2(q / 240) / 0.8) ** 2) + 0.6 * np.exp(-0.5 * (np.log2(q / 1100) / 1.1) ** 2), 0.22)
    st = np.zeros((2, int((L + TAIL) * SR)))
    feel = Feel(rng, 25, 12, 10)
    log = []
    for bar, text in BOW:
        for b, nm, d in parse(text)[0]:
            t0, t1 = at(START[bar] + b) + feel(), at(START[bar] + b + d)
            f = hz(nm); dur = t1 - t0 + 0.4
            probe = bowed_string(np.random.default_rng(9), f, 1.4, 0.5)[int(.5 * SR):int(1.2 * SR)]
            F = np.abs(np.fft.rfft(probe * np.hanning(len(probe)), 1 << 18)); hps = F[:30000].copy()
            for k in (2, 3, 4): hps *= F[::k][:30000] + 1e-9
            a, z = int(f * .85 * (1 << 18) / SR), int(f * 1.15 * (1 << 18) / SR)
            got = (a + hps[a:z].argmax()) * SR / (1 << 18)
            y = bowed_string(rng, f * f / got, dur, rng.uniform(0.3, 0.7))
            y = highpass(y, 45); y /= np.sqrt(np.mean(y ** 2)) + 1e-9
            seat(st, np.array([fades(c, 0.01, 0.2) for c in through(y + rosin(rng, len(y)), ir, 0.12)]), t0, 0.9 + 0.2 * rng.random(), 0.4)
            log.append([t0, t1, nm])
    json.dump(log, open(os.path.join(WORK, NAME.replace("music_", "") + "_bow.json"), "w"))
    save_stem("bow", st)


# ---------- singing saw ----------
# "~" = the blade is only bent to the next note while it rings; otherwise a new bow stroke
SAW = [(2, "D5:3 F5~:1 E5:2 C5~:1 D5~:1"), (6, "F5:2 Db5:2 D5:3.4"), (9, "-:2 Bb4:.9 C5:1.1 D5:2 A4~:2 G4:3.2"),
       (16, "G4:3 F4~:1 D4:3.5"), (23, "-:1 G4:2.6")]


def part_saw():
    rng = np.random.default_rng(44)
    st = np.zeros((2, int((L + TAIL) * SR)))
    log = []
    for bar, text in SAW:
        ph, _ = parse(text)
        ph = [(at(START[bar] + b), nm.rstrip("~"), at(START[bar] + b + d), "~" in nm) for b, nm, d in ph]
        t0 = ph[0][0]
        n = int((ph[-1][2] - t0 + 3.2) * SR)
        t = np.arange(n) / SR
        pitch = np.full(n, float(midi(ph[0][1])) - 1.6)
        bow = np.zeros(n); level = np.zeros(n); vib = np.zeros(n); vph = np.zeros(n)
        prev = pitch[0]
        for i, (a, nm, b, slid) in enumerate(ph):
            a = a - t0 + rng.uniform(0.03, 0.09); b = b - t0
            m = midi(nm)
            g = rng.uniform(0.22, 0.36) if i else 0.3
            s = np.clip((t - a + 0.12) / g, 0, 1); s = s * s * (3 - 2 * s)
            over = rng.uniform(-0.22, 0.30) * np.exp(-((t - a - g) / 0.12) ** 2)      # misses, then finds it
            pitch = np.where(t >= a - 0.12, prev + (m - prev) * s + over, pitch)
            prev = m
            if not slid:                                  # slow swell under the bow, then it is let go and rings
                off = b - min(rng.uniform(0.2, 0.5), 0.2 * (b - a))
                sw = np.clip((t - a) / min(rng.uniform(0.35, 0.6), 0.45 * (b - a)), 0, 1) ** 1.4 * np.where(t > off, np.exp(-(t - off) * 14), 1)
                bow = np.maximum(bow, sw * rng.uniform(0.75, 1.05))
            late = rng.uniform(0.45, 0.85)
            depth = rng.uniform(0.14, 0.42) * np.clip((t - a - late) / 0.7, 0, 1)
            vib = np.where(t >= a, depth, vib)
            rate = rng.uniform(3.9, 5.1) + rng.uniform(0.2, 1.1) * np.clip((t - a - late) / 1.2, 0, 1)
            vph = np.where(t >= a, rate, np.where(vph > 0, vph, 4.8))
            log.append([a + t0, b + t0, nm])
        bow *= np.clip(1 + 0.16 * slow_noise(rng, n, 6) + 0.10 * slow_noise(rng, n, 19), 0, 2)
        # energy in the blade: filled by the bow, lost slowly (a saw rings for seconds)
        r = np.exp(-1 / (0.8 * SR))
        level = signal.lfilter([1 - np.exp(-1 / (0.14 * SR))], [1, -r], bow) * (1 - r) / (1 - np.exp(-1 / (0.14 * SR)))
        vib = signal.sosfiltfilt(signal.butter(1, 4, fs=SR, output="sos"), vib)
        wave_ = np.sin(2 * np.pi * np.cumsum(vph * (1 + 0.10 * slow_noise(rng, n, 1.5))) / SR)
        semis = pitch + vib * wave_ * (1 + 0.3 * slow_noise(rng, n, 2)) + 0.045 * slow_noise(rng, n, 4) + 0.02 * slow_noise(rng, n, 25) * (0.3 + bow)
        f = 440 * 2 ** ((semis - 69) / 12)
        cyc = 2 * np.pi * np.cumsum(f) / SR
        rough = lowpass(rng.standard_normal(n), 55, 1) * 14       # friction shakes the tone: noise hugging the pitch
        y = level * (1 + 0.14 * vib / 0.4 * wave_) * (np.sin(cyc) * (1 + 0.42 * bow * rough) + 0.40 * bow * lowpass(rng.standard_normal(n), 70, 1) * 14 * np.cos(cyc))
        for k, a in ((2, .20), (3, .16), (4, .085), (5, .07), (6, .04), (7, .035), (9, .02)):   # only while the bow bites
            y += a * bow * level * np.sin(k * cyc + k) * (1 + 0.6 * slow_noise(rng, n, 12))
        for q, a, d in ((2.41, .10, .5), (4.27, .07, .3), (6.6, .05, .2)):                       # other modes of the blade
            e = signal.lfilter([1], [1, -np.exp(-1 / (d * SR / 3))], np.maximum(0, np.diff(bow, prepend=0))) 
            y += a * np.minimum(e, 1.2) * np.sin(q * (cyc * 0.7 + 0.3 * 2 * np.pi * f.mean() * t))
        hair = rng.standard_normal(n)
        hair = 0.30 * band(hair, 700, 3200, 1) + 0.22 * band(hair, 3000, 8500, 1)
        saw_teeth = 0.55 + 0.45 * np.sin(cyc) ** 2                                                # hair noise in time with the slip
        y += 0.60 * bow * hair * saw_teeth * np.clip(1 + 0.6 * slow_noise(rng, n, 24), 0, 3)
        y = np.array([fades(c, 0.02, 0.5) for c in (y, y)])
        seat(st, y, t0, 1, 0.42)
    json.dump(log, open(os.path.join(WORK, NAME.replace("music_", "") + "_saw.json"), "w"))
    save_stem("saw", st)


# ---------- bones ----------
def part_bones():
    rng = np.random.default_rng(45)
    size = int((L + TAIL) * SR)
    st = np.zeros((2, size)); bar_st = np.zeros((2, size))
    feel = {k: Feel(rng, o, 4, 5) for k, o in dict(skull=-2, thigh=2, pelvis=4, jaw=6, rib=-4, fingers=0, teeth=8, spine=0).items()}

    def hit(k, i, b, v, swing=True):
        v = float(np.clip(v * np.exp(rng.normal(0, 0.13)), 0.08, 1.15))
        seat(st, bones.play(k, rng, v), at(START[i] + b, swing) + feel[k](), 1, bones.PAN[k] + rng.uniform(-0.06, 0.06))

    for i in range(24):
        k = i % 12; second = i >= 12
        if not second:                                    # first time: a shuffling two-step
            if k == 8:                                    # everybody stops
                hit("skull", i, 0, 1.05); hit("jaw", i, 1.5, .7); hit("thigh", i, 2, .8); hit("rib", i, 3, .55); hit("rib", i, 3.5, .75)
                continue
            hit("skull", i, 0, 1.0)
            hit("thigh", i, 2.5, .85)
            hit("pelvis", i, 1, .75); hit("pelvis", i, 3, .85)
            if k % 2: hit("thigh", i, 3.5, .55)
            for b in ((1.5, 2, 3.5) if k % 2 == 0 else (.5, 1.5, 2)):
                hit("rib", i, b, rng.choice([.35, .5, .75]))
            if k % 4 == 1: hit("jaw", i, 2, .75)
            if k % 4 == 3: hit("jaw", i, 1.5, .6); hit("jaw", i, 2.5, .8)
            for b in range(4): hit("teeth", i, b + .5 * (b % 2), .34 + .16 * (b % 2))
            if k in (0, 2, 5, 10): hit("fingers", i, 3 if k != 2 else 3.5, .7)
            if k == 1: hit("spine", i, 3, .6)
            if k == 7:                                    # the two empty beats belong to the bones
                hit("skull", i, 4, .7); hit("fingers", i, 4.5, .6); hit("spine", i, 5, .8)
        else:                                             # second time: half as fast, mostly deep, small ones in threes
            if k in (8, 9):                               # bones alone
                a = [("skull", 0, 1), ("thigh", .5, .6), ("pelvis", 1, .8), ("jaw", 2, .8), ("rib", 2.5, .6), ("rib", 3, .8), ("fingers", 3.5, .7)]
                z = [("skull", 0, 1), ("skull", .5, .5), ("thigh", 1, .8), ("pelvis", 1.5, .7), ("jaw", 2, .7), ("teeth", 2.5, .7), ("spine", 3, .85)]
                for nm, b, v in (a if k == 8 else z): hit(nm, i, b, v)
                continue
            hit("skull", i, 0, .95)
            if k % 2: hit("skull", i, 2.5, .5)
            hit("thigh" if k % 2 else "pelvis", i, 2, .75)
            for q in ((4, 5) if k % 2 == 0 else (4, 5, 10)):
                hit("rib", i, q / 3, rng.choice([.35, .55, .7]), swing=False)
            if k % 4 == 1: hit("jaw", i, 3, .7)
            if k % 4 == 2: hit("fingers", i, 3, .5)
            if k % 2 == 0: hit("teeth", i, 1, .35); hit("teeth", i, 3.5, .5)
            if k == 7: hit("thigh", i, 4, .7); hit("jaw", i, 4.5, .6); hit("skull", i, 5, .6); hit("fingers", i, 5.5, .55)
            if k == 11: hit("spine", i, 3, .5)
    # the old bone xylophone answers now and then
    for i, text in {0: "-:3 G5:.5 F5:.5", 7: "-:4 D5:.5 Bb4:.5 Db5:.5 A4:.5", 9: "-:1 D5:.5 F5:.5 -:2", 12: "-:2 G5:.5 F5:.5 D5:1", 17: "-:3 Bb4:.5 A4:.5", 21: "-:1 D5:.5 F5:.5 -:1 E5:.5 C5:.5"}.items():
        for b, nm, d in parse(text)[0]:
            v = 0.8 * np.exp(rng.normal(0, 0.25))
            y = bone_bar(rng, hz(nm) * 2 ** (rng.normal(0, 5) / 1200), v)
            y = y + 0.25 * v * np.pad(bones.rib(rng, .5), (0, len(y)))[:len(y)] / 3
            seat(bar_st, y, at(START[i] + b) + feel["jaw"](), 1, 0.55)
    save_stem("bones", st); save_stem("bonebar", bar_st)


# ---------- the room itself ----------
CREAKS = ((7, 4.3, .5, .9), (3, 2.2, -.6, .5), (12, 1, .3, .6), (19, 2.6, -.4, 1.0), (20, 3.2, .6, .5), (16, 3, -.7, .4))


def part_air():
    rng = np.random.default_rng(46)
    st = np.zeros((2, int((L + TAIL) * SR)))
    F = np.fft.rfftfreq(N, 1 / SR)
    for c in (0, 1):                                      # underground air, seamless by construction
        spec = np.fft.rfft(rng.standard_normal(N)) * (bump(np.maximum(F, 1), 240, 1.1) + 0.12 * bump(np.maximum(F, 1), 2600, 0.8))
        st[c, :N] = np.fft.irfft(spec, N)
    st *= 0.011 / np.std(st[:, :N])
    for bar, b, p, g in CREAKS:
        b = START[bar] + b
        d = rng.uniform(0.6, 1.0)                         # a chair, or a coffin, taking the weight
        y = creak(rng, d, rng.uniform(14, 40, 5), rng.uniform(0.9, 1.5)) * np.hanning(int(d * SR))
        seat(st, y / np.abs(y).max(), at(b), 0.38 * g, p)
    for i in range(len(BARS)):                            # hands on the wooden box
        if rng.random() < 0.5 and i != 8:
            y = bones.strike(rng, [92, 151, 243, 388, 610], [.2, .14, .1, .07, .04], [1, .8, .7, .5, .3], .5, .1, .35)
            seat(st, y / np.abs(y).max(), at(START[i] + rng.choice([1, 3])) + rng.normal(0.01, 0.008), rng.uniform(.10, .22), 0.1)
        if rng.random() < 0.5:                            # sleeves and boots
            y = tf_noise(rng, .3, lambda t, f: bump(f, 700, .9)) * np.hanning(int(.3 * SR))
            seat(st, y / np.abs(y).max(), at(START[i] + rng.uniform(0, 3.5)), .05, rng.uniform(-.7, .7))
    save_stem("air", st)


def save_stem(k, x):
    np.save(os.path.join(WORK, f"raw_{NAME}_{k}.npy"), x.astype("f4"))
    print(k, "made")


# ---------- one room, one tape ----------
LEVEL = dict(banjo=-22.5, bass=-22.5, saw=-28.5, bow=-27.5, bones=-22.0, bonebar=-32.0, air=-40.0)
SEND = dict(banjo=0.24, bass=0.12, saw=0.60, bow=0.32, bones=0.24, bonebar=0.5, air=0.15)


def fold(x):
    """What rings past the end goes on under the beginning."""
    return np.pad(x, ((0, 0), (0, -x.shape[1] % N))).reshape(2, -1, N).sum(1)


def tape(x):
    n = x.shape[1]; t = np.arange(n) / N             # turns that fit the loop a whole number of times
    off = sum(a * np.sin(2 * np.pi * (c * t + p)) for c, a, p in ((11, 28, .1), (37, 11, .4), (59, 6.5, .7), (431, .55, .2), (653, .3, .9)))
    pos = np.arange(n) + off
    x = np.array([map_coordinates(c, [pos], order=3, mode="grid-wrap" if n == N else "constant") for c in x])
    F = np.fft.rfftfreq(n, 1 / SR)
    eq = (F / 36) ** 2 / (1 + (F / 36) ** 2) / np.sqrt(1 + (F / 9500) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * eq, n)


def warm(x):
    return (np.tanh(1.5 * x + 0.06) - np.tanh(0.06)) / 1.5


def mix(once=None, loud=-20):
    """once = seconds of ringing after the last bar, for a piece that ends; without it the end is folded onto the start."""
    rng = np.random.default_rng(47)
    ir = [room(rng, 1.25, 2600, 0.011), room(rng, 1.25, 2600, 0.013)]
    line = 0
    for k in LEVEL:
        x = np.load(os.path.join(WORK, f"raw_{NAME}_{k}.npy")).astype(float)
        x = x * db(LEVEL[k] - lufs(fold(x)))
        np.save(os.path.join(WORK, f"stem_{NAME}_{k}.npy"), fold(x).astype("f4"))
        m = x.mean(0)                                     # every player excites the same walls
        x = x + SEND[k] * np.array([signal.fftconvolve(0.35 * m + 0.65 * x[c], ir[c])[:x.shape[1]] for c in (0, 1)])
        np.save(os.path.join(WORK, f"line_{NAME}_{k}.npy"), x.astype("f4"))
        line = line + x

    loop = tape(fold(line)); g = db(-20 - lufs(loop))
    for _ in range(4):
        g *= db(-20 - lufs(warm(loop * g)))
    if once is None:
        y = warm(loop * g); y -= y.mean(1, keepdims=True)
        y = limit(np.hstack([y, y, y]), -2.0)[:, N:2 * N]
    else:
        whole = tape(line)[:, :N + int(once * SR)]
        for _ in range(4):
            g *= db(loud - lufs(warm(whole * g)))
        y = np.array([fades(c, 0.003, min(1.5, 0.8 * once)) for c in limit(warm(whole * g), -2.0)])
    save_wav(os.path.join(WORK, NAME + ".wav"), y)
    ffmpeg("-i", os.path.join(WORK, NAME + ".wav"), "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "6", os.path.join(OUT, NAME + ".ogg"))
    lead = os.path.join(WORK, NAME.replace("music_", "") + "_saw.json"); notes = json.load(open(lead)) if os.path.exists(lead) else []
    json.dump(dict(length=L, samples=N, beats=BEATS, notes=notes, gain=g), open(os.path.join(WORK, NAME + ".json"), "w"))
    print("seconds", round(L, 2), "LUFS", round(lufs(y), 2), "peak", round(20 * np.log10(np.abs(y).max()), 2))


if __name__ == "__main__":
    {"mix": mix, "banjo": part_banjo, "bass": part_bass, "bow": part_bow, "saw": part_saw, "bones": part_bones, "air": part_air}[sys.argv[1]]()
