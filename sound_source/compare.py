"""How 'chip-like' is a track? Everything is read from audio. Usage: python compare.py music_b music_b2"""
import sys, json
from synth import *
WORK = os.environ.get("SOUND_WORK", os.path.join(HERE, "work"))


def frames(x, n=4096, hop=2048):
    i = np.arange(0, len(x) - n, hop)[:, None] + np.arange(n)
    return np.abs(np.fft.rfft(x[i] * np.hanning(n), axis=1)) ** 2


def split_noise(x):
    """Share of energy that does not sit in narrow spectral peaks, and lines within 40 dB of the strongest."""
    P = frames(x) + 1e-12
    P = P[P.sum(1) > P.sum(1).max() * 1e-4]
    from scipy.ndimage import median_filter, maximum_filter1d
    base = median_filter(P, size=(1, 31))
    top = (P == maximum_filter1d(P, 5, axis=1)) & (P > 16 * base)
    line = maximum_filter1d(top.astype("u1"), 7, axis=1).astype(bool)
    f = np.fft.rfftfreq(4096, 1 / SR)
    use = (f > 60) & (f < 12000)
    share = np.minimum(P, base)[:, use] * line[:, use] + P[:, use] * ~line[:, use]
    noise = share.sum(1) / P[:, use].sum(1)
    lines = (top & (P > P.max(1, keepdims=True) * 1e-4))[:, use].sum(1)
    hi = f > 1000
    crest = P[:, hi & use].sum(1) / P[:, use].sum(1)
    return 100 * np.mean(noise), np.median(lines), 100 * np.mean(crest), 100 * np.mean(P[:, use].max(1) * 1.5 / P[:, use].sum(1))


def onsets(x, low):
    h = 128
    e = highpass(x, 60 if low else 300) ** 2
    if low:                      # bass strings pulse; look at 25 ms at a time
        e = np.convolve(e, np.ones(1100) / 1100, "full")[1099:]
    e = 10 * np.log10(np.add.reduceat(e, np.arange(0, len(e), h)) / h + 1e-9)
    w = 10 if low else 4
    r = e[w:] - e[:-w]
    pk = signal.find_peaks(r, height=5 if low else 9, distance=int(0.07 * SR / h))[0] + 2
    pk = pk[e[np.minimum(pk + 4, len(e) - 1)] > e.max() - 45]
    return pk * h / SR


def players(x, beat, low):
    t = onsets(x, low)
    pos = t / beat
    grid = np.concatenate([np.floor(pos)[:, None] + np.array([0, .61, 1])], 1)
    off = (pos[:, None] - grid)
    off = off[np.arange(len(t)), np.argmin(np.abs(off), 1)] * beat * 1000
    off = off[np.abs(off) < 110]
    lv, cen = [], []
    for a in t:
        s = x[int(a * SR):int((a + .08) * SR)]
        if len(s) < 3000: continue
        F = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; f = np.fft.rfftfreq(len(s), 1 / SR)
        lv.append(10 * np.log10(np.mean(s ** 2) + 1e-12)); cen.append(np.log2((F * f).sum() / F.sum()))
    return len(t), 1.48 * np.median(np.abs(off - np.median(off))), np.std(lv), np.std(cen)


def holes(x):
    e = 10 * np.log10(np.convolve(x ** 2, np.ones(2205) / 2205, "same")[::441] + 1e-12)
    return np.percentile(e, 50) - np.percentile(e, 5)


def saw_track(x):
    """Pitch every 10 ms of the loudest line, for vibrato."""
    n = 2048; hop = 441
    P = np.array([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n), 16384)) for i in range(0, len(x) - n, hop)])
    a, b = int(180 * 16384 / SR), int(1600 * 16384 / SR)
    k = a + P[:, a:b].argmax(1)
    amp = P[np.arange(len(P)), k]
    m = 12 * np.log2(k * SR / 16384 / 440)
    return np.where(amp > amp.max() * .05, m, np.nan)


def report(name):
    x = load(os.path.join(HERE if name in ("music_a", "music_b") else OUT, name + ".ogg"))
    L = json.load(open(os.path.join(WORK, name + ".json")))
    beats = L.get("beats", 50); beat = L["length"] / beats
    out = {}
    n, l, h, one = split_noise(x.mean(0))
    out["mix: energy outside clean spectral lines %"] = n
    out["mix: spectral lines sounding at once (median)"] = l
    out["mix: energy above 1 kHz %"] = h
    out["mix: gap between usual and quietest moments dB"] = holes(x.mean(0))
    M, S = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
    out["stereo: side against middle dB"] = 10 * np.log10((S ** 2).sum() / (M ** 2).sum())
    hM, hS = highpass(M, 200), highpass(S, 200)
    out["stereo: same, above 200 Hz dB"] = 10 * np.log10((hS ** 2).sum() / (hM ** 2).sum())
    out["speaker: loudness lost when only >200 Hz is left dB"] = lufs(x) - lufs(np.array([highpass(c, 200, 4) for c in x]))
    P = (np.abs(np.fft.rfft(x, axis=1)) ** 2).sum(0); f = np.fft.rfftfreq(x.shape[1], 1 / SR)
    for c in (62.5, 125, 250, 500, 1000, 2000, 4000, 8000):
        out[f"octave around {c:g} Hz dB"] = 10 * np.log10(P[(f > c / 2 ** .5) & (f <= c * 2 ** .5)].sum() / P.sum())
    for s in ("saw", "banjo", "bass"):
        p = os.path.join(WORK, f"stem_{name}_{s}.npy")
        z = np.load(p).astype(float); lv = lufs(z); z = z.mean(0)
        n, l, h, one = split_noise(z)
        out[f"{s}: level in LUFS"] = lv
        out[f"{s}: energy in its single strongest line %"] = one
        out[f"{s}: spectral lines (median)"] = l
        out[f"{s}: energy outside clean lines %"] = n
        if s != "saw":
            k, t, v, c = players(z, beat, s == "bass")
            out[f"{s}: note starts found"] = k
            out[f"{s}: timing spread from a metronome ms"] = t
            out[f"{s}: loudness spread of note starts dB"] = v
            out[f"{s}: brightness spread of attacks, octaves"] = c
        else:
            m = saw_track(z); ok = ~np.isnan(m)
            out["saw: share of the time it sounds %"] = 100 * ok.mean()
            sl = m - np.array([np.nanmedian(m[max(0, i - 15):i + 16]) if ok[i] else np.nan for i in range(len(m))])
            rates, deps = [], []
            for i in range(0, len(m) - 60, 60):
                w = sl[i:i + 60]
                if np.isnan(w).any() or np.ptp(w) > 2: continue
                F = np.abs(np.fft.rfft((w - w.mean()) * np.hanning(60), 1024)); q = np.fft.rfftfreq(1024, .01)
                g = (q > 3) & (q < 9); deps.append(100 * np.std(w) * 1.41); rates.append(q[g][F[g].argmax()])
            if rates:
                out["saw: vibrato speed Hz, mean"] = np.mean(rates); out["saw: vibrato speed spread Hz"] = np.std(rates)
                out["saw: vibrato depth cents, mean"] = np.mean(deps); out["saw: vibrato depth spread cents"] = np.std(deps)
    return out


if __name__ == "__main__":
    cols = [report(n) for n in sys.argv[1:]]
    print(f"{'':56s}" + "".join(f"{n:>11s}" for n in sys.argv[1:]))
    for k in cols[0]:
        print(f"{k:56s}" + "".join(f"{c.get(k, float('nan')):11.1f}" for c in cols))
