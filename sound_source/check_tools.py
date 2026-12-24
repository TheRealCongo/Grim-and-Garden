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
