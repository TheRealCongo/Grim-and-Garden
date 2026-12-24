"""Grim & Garden sound workshop: every sound is computed here, no recordings are used."""
import os, subprocess, wave
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("SOUND_OUT", os.path.join(HERE, "..", "sound"))
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    """'C#5' -> 73"""
    acc = name.count("#") - name[1:].count("b")
    return NAMES[name[0]] + acc + 12 * (int(name[-1]) + 1)


def hz(name_or_midi):
    m = midi(name_or_midi) if isinstance(name_or_midi, str) else name_or_midi
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def db(x):
    return 10 ** (x / 20)


def fades(x, a=0.001, r=0.02):
    x = x.copy()
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    x[:na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    x[-nr:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, nr + 1) / nr)
    return x


def curve(t, pts):
    """Smooth-ish envelope through (time, value) points."""
    p = np.array(pts, float)
    return np.interp(t, p[:, 0], p[:, 1])


def band(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def lowpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "low", fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "high", fs=SR, output="sos"), x)


def slow_noise(rng, n, rate):
    """Random wander of about unit size, changing `rate` times a second."""
    k = max(4, int(n / SR * rate) + 4)
    pts = rng.standard_normal(k)
    x = np.linspace(0, k - 1.001, n)
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return pts[i] * (1 - f) + pts[np.minimum(i + 1, k - 1)] * f


def modal(dur, freqs, t60s, amps, rng=None, spread=0.0):
    """Struck object: a sum of ringing modes, each with its own decay."""
    t = tt(dur)
    y = np.zeros_like(t)
    for f, d, a in zip(freqs, t60s, amps):
        if rng is not None and spread:
            f = f * (1 + spread * rng.uniform(-1, 1))
            a = a * (1 + 2 * spread * rng.uniform(-1, 1))
        if f < SR / 2.2:
            y += a * np.exp(-6.91 * t / d) * np.sin(2 * np.pi * f * t)
    return y


def mode_filter(x, freqs, t60s, amps, dry=0.0):
    """The same modes, driven by any input (soundboard, coffin lid, throat)."""
    y = dry * x
    for f, d, a in zip(freqs, t60s, amps):
        r = 10 ** (-3 / (d * SR))
        w = 2 * np.pi * f / SR
        y = y + a * signal.lfilter([(1 - r * r) * 0.5, 0, -(1 - r * r) * 0.5], [1, -2 * r * np.cos(w), r * r], x)
    return y


def tf_noise(rng, dur, gain):
    """Noise painted in time and frequency; gain(t, f) returns amplitude."""
    n = int(dur * SR)
    f, t, Z = signal.stft(rng.standard_normal(n + 2048), SR, nperseg=512, noverlap=384)
    G = gain(t[None, :], np.maximum(f, 1)[:, None])
    _, y = signal.istft(Z * G, SR, nperseg=512, noverlap=384)
    return y[:n]


def bump(f, centre, octaves):
    return np.exp(-0.5 * (np.log2(f / centre) / octaves) ** 2)


def pluck(rng, f, dur, t60, damp, bright, pos, noise=0.6):
    """Karplus-Strong string with a tuned fractional delay."""
    P = SR / f
    M = int(np.floor(P - 2))
    D = P - 1 - M
    k = np.arange(4)
    lag = np.array([np.prod([(D - j) / (i - j) for j in k if j != i]) for i in k])
    loop = np.convolve([damp, 1 - 2 * damp, damp], lag) * 10 ** (-3 / (f * t60))
    a = np.zeros(M + len(loop))
    a[0] = 1
    a[M:] -= loop
    n = int(dur * SR)
    m = int(round(P))
    burst = noise * rng.standard_normal(m) + (1 - noise) * np.r_[np.ones(m // 2), -np.ones(m - m // 2)]
    burst = lowpass(np.r_[burst - burst.mean(), np.zeros(m)], min(bright, 18000), 1)
    x = np.zeros(n)
    x[:min(n, 2 * m)] = burst[:n]
    s = max(1, int(pos * P))
    x[s:] -= 0.9 * x[:-s].copy()
    return fades(signal.lfilter([1], a, x), 0.0006, min(0.05, dur / 4))


def harmonics(freq, amps):
    """Additive tone that follows a frequency curve; amps(k) may be scalar or curve."""
    ph = 2 * np.pi * np.cumsum(freq) / SR
    y = np.zeros_like(freq)
    top = freq.max()
    k = 1
    while k * top < 9000 and k <= 60:
        y += amps(k) * np.sin(k * ph + 0.7 * k * k)
        k += 1
    return y


def voice(rng, f0, breath, v1, v2, morph, voiced):
    """Throat: glottal buzz and breath through two vowels, cross-faded by `morph`."""
    n = len(f0)
    f0 = f0 * (1 + 0.012 * slow_noise(rng, n, 25))
    ph = np.cumsum(f0) / SR
    frac = ph % 1
    glot = np.where(frac < 0.6, np.sin(np.pi * frac / 0.6) ** 2, 0)
    glot = np.diff(glot, prepend=glot[0]) * SR / f0 / 6
    src = glot * voiced + rng.standard_normal(n) * breath * (0.75 + 0.5 * (frac < 0.6))
    def vowel(v):
        return mode_filter(src, v, [0.035, 0.026, 0.016, 0.010][:len(v)], [1, 0.7, 0.35, 0.2][:len(v)], 0.02) * 8
    return vowel(v1) * (1 - morph) + vowel(v2) * morph


def creak(rng, dur, rate, size=1.0):
    """Stick-slip: irregular small slips exciting old wood. rate = curve of slips per second."""
    n = int(dur * SR)
    r = np.interp(np.arange(n) / n, np.linspace(0, 1, len(rate)), rate)
    ph = np.cumsum(r * (1 + 0.35 * slow_noise(rng, n, 30))) / SR
    hits = np.flatnonzero(np.diff(np.floor(ph)) > 0)
    x = np.zeros(n)
    x[hits] = rng.uniform(0.4, 1, len(hits))
    f = np.array([310, 540, 870, 1450, 2300]) / size
    return mode_filter(lowpass(x, 5000, 1), f, [0.05, 0.045, 0.03, 0.02, 0.012], [1, 0.9, 1.0, 0.6, 0.3]) * 30


def bubble(rng, f, dur, rise=0.5):
    """An air bubble leaving mud: a short ring whose pitch climbs."""
    t = tt(dur)
    fr = f * (1 + rise * (t / dur) ** 1.5)
    return fades(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-5 * t / dur), 0.002, 0.01)


def put(buf, x, t, g=1.0):
    i = int(t * SR)
    m = min(len(x), len(buf) - i)
    if m > 0:
        buf[i:i + m] += g * x[:m]


def put2(buf, x, t, g=1.0, pan=0.0):
    a = (pan + 1) * np.pi / 4
    i = max(0, int(t * SR))
    m = min(len(x), buf.shape[1] - i)
    buf[0, i:i + m] += g * np.cos(a) * x[:m]
    buf[1, i:i + m] += g * np.sin(a) * x[:m]


def room(rng, t60, dark=3500, predelay=0.008):
    """Room echo built from a few early bounces and decaying noise, highs dying first."""
    n = int(t60 * 1.2 * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    y = lowpass(x, dark) * np.exp(-6.91 * t / t60) + 0.5 * highpass(lowpass(x, 9000), dark) * np.exp(-6.91 * t / (t60 * 0.45))
    y *= np.minimum(1, t / 0.02)
    for _ in range(7):
        i = int(rng.uniform(0.004, 0.035) * SR)
        y[i] += rng.choice([-1, 1]) * rng.uniform(1.5, 4)
    y = highpass(y, 150)
    y = np.r_[np.zeros(int(predelay * SR)), y]
    return y / np.sqrt(np.sum(y ** 2))


def saturate(x, drive):
    return np.tanh(drive * x) / drive


def limit(x, ceiling_db):
    """Look-ahead limiter; pushes peaks under the ceiling without clipping."""
    c = db(ceiling_db)
    pk = np.abs(x) if x.ndim == 1 else np.abs(x).max(0)
    g = np.minimum(1, c / np.maximum(pk, 1e-9))
    w = 133
    g = minimum_filter1d(g, 2 * w + 1)
    h = np.hanning(w + 2)[1:-1]
    g = np.convolve(np.pad(g, w // 2, mode="edge"), h / h.sum(), "valid")
    return x * g


def _k(x):
    K = np.tan(np.pi * 1681.974450955533 / SR); Q = 0.7071752369554196
    Vh = 10 ** (3.999843853973347 / 20); Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    x = signal.lfilter(np.array([Vh + Vb * K / Q + K * K, 2 * (K * K - Vh), Vh - Vb * K / Q + K * K]) / a0,
                       [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], x)
    K = np.tan(np.pi * 38.13547087602444 / SR); Q = 0.5003270373238773
    a0 = 1 + K / Q + K * K
    return signal.lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], x)


def _blocks(x):
    x = np.atleast_2d(x)
    if x.shape[0] == 1:          # a mono file comes out of both speakers
        x = np.vstack([x, x])
    x = np.pad(x, ((0, 0), (0, int(0.4 * SR))))
    e = np.array([np.cumsum(_k(c) ** 2) for c in x]).sum(0)
    w, h = int(0.4 * SR), int(0.1 * SR) // 10
    return (e[w::h] - e[:-w:h][:len(e[w::h])]) / w


def lufs(x):
    """Integrated loudness, BS.1770 gating."""
    p = _blocks(x)[::10]
    L = -0.691 + 10 * np.log10(p + 1e-12)
    p = p[L > -70]
    L = L[L > -70]
    return -0.691 + 10 * np.log10(p[L > -0.691 + 10 * np.log10(p.mean()) - 10].mean())


def loudest(x):
    """Loudest 0.4 s, the fair measure for a short effect."""
    return -0.691 + 10 * np.log10(_blocks(x).max() + 1e-12)


def save_wav(path, x, rate=SR):
    x = np.atleast_2d(x)
    rng = np.random.default_rng(1)
    d = x * 32767 + rng.uniform(-0.5, 0.5, x.shape) + rng.uniform(-0.5, 0.5, x.shape)
    d[np.abs(x).max(0)[None].repeat(len(x), 0) == 0] = 0
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[0]); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(np.clip(np.round(d), -32768, 32767).astype("<i2").T.tobytes())


def ffmpeg(*args):
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", *args], capture_output=True, creationflags=flags)


def load(path):
    """Decode any finished file to floats, channels first: one for mono files and any .wav, else two."""
    n = 1 if path.endswith(".wav") else 2
    r = ffmpeg("-loglevel", "error", "-i", path, "-f", "wav", "-c:a", "pcm_f32le", "-ar", str(SR), "-").stdout
    have = int.from_bytes(r[22:24], "little"); at = r.index(b"data") + 8       # asked for two, ffmpeg would play mono 3 dB softer
    x = np.frombuffer(r[at:at + (len(r) - at) // (4 * have) * 4 * have], "<f4").reshape(-1, have).T.astype(float)
    return x[:n]
