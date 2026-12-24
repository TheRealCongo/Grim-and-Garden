"""python chip.py <folder> [<folder>]   how much like an old games chip each group sounds, with the ten approved effects as
the yardstick. Blind measures; every one is a property a chip has and a recorded room has not."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from synth import *
GOOD = "shovel_swing shovel_hit_turnip hurt scoop_mulch spray play_dead composting wax_seal gourd_burst menu_confirm".split()
SAY = ["clean", "steps", "even", "attack", "squeezed", "tail", "flat", "grit", "steady"]
MEANS = """clean    share of energy in thin, clean partials, %
steps    pitch of the strongest partial: how straight its slide is (100 = ruled with a ruler, or standing still)
even     how regular its beats are: height of the second peak of the envelope's own echo, %
attack   ms from a tenth to nine tenths of the first loud peak
squeezed crest: dB between peak and loudness of the loudest 50 ms (low = flat-topped, square-ish)
tail     ms from the last loud moment until 40 dB down: the room
flat     flatness of the noise between 500 Hz and 6 kHz, % (white = 100)
grit     what the file format adds: noise above 60 % of the band that does not belong, dB under the sound
steady   dB by which partials waver from moment to moment (a machine: near 0)"""


def measure(x):
    x = np.atleast_2d(x).mean(0); x = x[np.abs(x) > 0] if not len(x) else x
    x = np.r_[np.zeros(800), x, np.zeros(3000)]; n, h = 2048, 256
    f, t, Z = signal.stft(x, SR, nperseg=n, noverlap=n - h, boundary=None, padded=False); P = np.abs(Z) ** 2 + 1e-14
    use = (f > 60) & (f < 12000); P = P[use]; f = f[use]; e = P.sum(0); loud = e > e.max() * 1e-2; Q = P[:, loud]
    med = signal.medfilt2d(Q, (31, 1)) if Q.shape[1] else Q
    peak = (Q > 30 * med) & (Q >= np.maximum(np.roll(Q, 1, 0), np.roll(Q, -1, 0)))
    around = peak | np.roll(peak, 1, 0) | np.roll(peak, -1, 0)
    clean = 100 * (Q * around).sum() / Q.sum()
    top = Q.argmax(0); a = np.clip(top, 1, len(f) - 2); c = np.arange(Q.shape[1]); L = np.log(Q)
    off = .5 * (L[a - 1, c] - L[a + 1, c]) / (L[a - 1, c] - 2 * L[a, c] + L[a + 1, c] - 1e-9)
    pitch = 1200 * np.log2((a + np.clip(off, -.5, .5)) * SR / n + 60)
    dev = [np.std(pitch[i:i + 10] - np.polyval(np.polyfit(np.arange(10), pitch[i:i + 10], 1), np.arange(10))) for i in range(0, max(1, len(pitch) - 10), 3)] if len(pitch) > 12 else [40]
    steps = 100 * np.mean(np.exp(-np.array(dev) / 25))
    env = np.sqrt(np.convolve(x ** 2, np.ones(220) / 220, "same"))[::44]; q = env - signal.savgol_filter(env, min(len(env) // 2 * 2 - 1, 201), 2); ac = np.correlate(q, q, "full")[len(q) - 1:]; ac = ac / (ac[0] + 1e-12)
    pk = signal.find_peaks(ac[12:min(len(ac), 400)])[0]; even = 100 * max([ac[12 + i] for i in pk] + [0])
    s = np.sqrt(np.convolve(x ** 2, np.ones(66) / 66, "same")); m = s.max(); first = signal.find_peaks(np.r_[s, 0], height=.5 * m)[0]; first = first[0] if len(first) else s.argmax()
    up = s[:first + 1]; attack = 1000 * (len(up) - 1 - np.flatnonzero(up < .1 * s[first])[-1] - (len(up) - 1 - np.flatnonzero(up < .9 * s[first])[-1])) / SR
    w = np.sqrt(np.convolve(x ** 2, np.ones(2205) / 2205, "same")); squeezed = 20 * np.log10(np.abs(x).max() / w.max())
    k = np.flatnonzero(w > .5 * w.max())[-1]; end = np.flatnonzero(w > .01 * w.max())[-1]; tail = 1000 * (end - k) / SR
    b = (f > 500) & (f < 6000); B = np.minimum(Q, 6 * med + 1e-14)[b].mean(1); B = np.convolve(B, np.ones(15) / 15, "valid"); flat = 100 * np.exp(np.log(B).mean()) / B.mean()
    grit_ = 10 * np.log10(P[f > 7200].sum() / P.sum())
    st = []
    for j in np.argsort(-Q.sum(1))[:12]:
        l = 10 * np.log10(Q[j] + 1e-12); st.append(np.std(l - signal.savgol_filter(l, 9, 2)) if len(l) > 9 else 3)
    return [clean, steps, even, attack, squeezed, tail, flat, grit_, np.mean(st)]


SCALE = np.array([20, 20, 20, 6, 3, 180, 20, 10, 1.2])


def table(folder):
    J = json.load(open(os.path.join(folder, "sounds.json"), encoding="utf8")); jobs = [(n, v, f) for n, v in J.items() if not v["loop"] and v["group"] != "music" for f in v["takes"]]
    with ThreadPoolExecutor(6) as ex: M = list(ex.map(lambda j: measure(load(os.path.join(folder, j[2]))), jobs))
    out = {}
    for (n, v, f), m in zip(jobs, M): out.setdefault("approved" if n in GOOD and f.split(".")[0].endswith("_1") else v["group"], []).append((n, m))
    return out


if __name__ == "__main__":
    print(MEANS)
    for folder in sys.argv[1:]:
        T = table(folder); ref = np.array([m for _, m in T["approved"]]); mid = np.median(ref, 0)
        print(f"\n{'':9s}" + "".join(f"{s:>9s}" for s in SAY) + "   far from the approved ten")
        chippy = lambda m: np.maximum(0, (np.array(m) - mid) * np.array([1, 1, 1, -1, -1, -1, 0, 0, -1]) / SCALE).sum()
        for g, rows in T.items():
            a = np.array([m for _, m in rows]); far = [chippy(m) for m in a]
            print(f"{g:9s}" + "".join(f"{q:9.1f}" for q in np.median(a, 0)) + f"   {np.mean(far):5.2f}   worst " + ", ".join(f"{rows[i][0]} {far[i]:.1f}" for i in np.argsort(far)[::-1][:9]))
