import re
from synth import *


def dbfs(v):
    return 20 * np.log10(max(v, 1e-9))


def meter(path):
    """ffmpeg's own loudness meter, as a second opinion: (integrated LUFS, true peak)."""
    s = ffmpeg("-i", path, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-").stderr.decode(errors="ignore")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", s)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s)[-1])


def peak_hz(x, lo, hi):
    """Strongest frequency between lo and hi."""
    n = 1 << 18
    F = np.abs(np.fft.rfft(x * np.hanning(len(x)), n))
    a, b = int(lo * n / SR), int(hi * n / SR)
    return (a + int(np.argmax(F[a:b]))) * SR / n


def speaker(path):
    """Who is talking, by numbers: pitch in Hz (median, and how far it moves in semitones), length of the throat in cm
    from the spacing of its formants (a woman's is about 14 to 15.5, a man's 16.5 and more), and brightness in Hz."""
    x = load(path).mean(0); q = signal.resample_poly(x, 1, 4); sr = SR / 4; n = 512; f0, forms = [], []; top = np.sqrt((q ** 2).mean())
    for i in range(0, len(q) - n, 110):
        w = q[i:i + n] * np.hanning(n)
        if np.sqrt((q[i:i + n] ** 2).mean()) < .35 * top: continue
        a = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:n]; own = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n), 4 * n)) ** 2)[:n]; a = a / a[0] / (own / own[0]).clip(.05)
        lo, hi = int(sr / 400), int(sr / 55); k = lo + int(np.argmax(a[lo:hi] - .0006 * np.arange(lo, hi)))
        if a[k] < .6: continue
        f0.append(sr / k); e = np.append(w[0], w[1:] - .95 * w[:-1]); c = np.correlate(e, e, "full")[n - 1:n + 11]
        z = np.roots(np.r_[1, -np.linalg.solve(np.array([[c[abs(u - v)] for v in range(11)] for u in range(11)]) + 1e-6 * c[0] * np.eye(11), c[1:12])]); z = z[z.imag > .01]
        fr = np.sort(np.angle(z) * sr / 2 / np.pi)[(np.abs(z[np.argsort(np.angle(z))]) > .8)]; fr = fr[(fr > 200) & (fr < 5200)]
        if len(fr) >= 4: forms.append(fr[:4])
    F = np.median(forms, 0); odd = np.array([1, 3, 5, 7]); X = np.abs(np.fft.rfft(x)); H = np.fft.rfftfreq(len(x), 1 / SR); st = 12 * np.log2(np.array(f0) / np.median(f0))
    return dict(pitch=float(np.median(f0)), moves=float(np.percentile(st, 90) - np.percentile(st, 10)), throat=float(35000 / 4 / ((F * odd).sum() / (odd ** 2).sum())), bright=float((H * X).sum() / X.sum()))
