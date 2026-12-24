"""Measures music_b2 from the finished file and its separate players."""
import json
from synth import *
import bones, music_b2 as M
from check_tools import peak_hz, dbfs, meter
W, L, N = M.WORK, M.L, M.N
p = os.path.join(HERE, "single", "music_b2.ogg"); x = load(p)
I, tp = meter(p)
print(f"samples {x.shape[1]} (made {N}), {L:.2f} s, LUFS {lufs(x):.2f} (ffmpeg {I}), peak {dbfs(abs(x).max()):.1f}, true peak {tp}, DC {x.mean(1).round(6)}")
y = np.hstack([x, x]); d = np.abs(np.diff(y, 3)).max(0)
win = np.array([d[i:i + 64].max() for i in range(0, N - 64, 64)])
print(f"loop: step {np.abs(x[:,0]-x[:,-1]).max():.4f} (usual largest {np.abs(np.diff(x)).max():.3f}); sharpness in the last 40 samples and first 4: {d[N-40:N+1].max():.5f}, "
      f"first 300: {d[N:N+300].max():.4f}, everywhere: median {np.median(win):.5f}, 99% {np.percentile(win,99):.4f}")
bars = [lufs(x[:, int(M.at(M.START[i]) * SR):int(M.at(M.START[i + 1]) * SR)]) for i in range(24)]
print("loudness per bar, first time ", np.round(bars[:12], 1)); print("loudness per bar, second time", np.round(bars[12:], 1))
stem = {k: np.load(os.path.join(W, f"stem_music_b2_{k}.npy")).astype(float).mean(0) for k in M.LEVEL}
print("loudness of each player, first / second half:", {k: (round(lufs(s[:N // 2]), 1), round(lufs(s[N // 2:]), 1)) for k, s in stem.items()})
SCALE = [7, 9, 10, 0, 2, 4, 5, 1, 8]      # G dorian, D flat, and the A flat of the D flat chord


def tune(name, notes, lo, hi, lead, tailcut, longest, harmonic):
    """Blind reading: told only when, not what."""
    bad, off = [], []
    for a, b, nm in notes:
        s, e = a + lead, min(b - tailcut, a + longest)
        if e - s < 0.10: continue
        z = np.take(stem[name], range(int(s * SR), int(e * SR)), mode="wrap")
        F = np.abs(np.fft.rfft(z * np.hanning(len(z)), 1 << 18)); f = np.arange(len(F)) * SR / (1 << 18)
        cand = hz(np.arange(lo * 20, hi * 20) / 20)
        bin_ = lambda q: F[np.clip(np.round(q * (1 << 18) / SR).astype(int), 0, len(F) - 1)]
        sc = sum(bin_(cand * k) ** 0.5 * 0.8 ** (k - 1) for k in range(1, harmonic + 1))
        m = lo + np.argmax(sc) / 20
        c = 100 * (m - midi(nm)); off.append(c)
        if abs(c) > 50: bad.append((round(a, 1), nm, round(m, 1)))
    ok = [c for c in off if abs(c) <= 50]
    print(f"{name}: {len(off)} notes read, {len(ok)} as written, those within {max(map(abs, ok)):.0f} cents, middle value {np.median(np.abs(ok)):.0f}; others {bad}")


tune("saw", json.load(open(os.path.join(W, "b2_saw.json"))), 60, 80, 0.45, 0.15, 3, 1)
tune("bow", json.load(open(os.path.join(W, "b2_bow.json"))), 34, 54, 0.4, 0.3, 3, 8)
for name, part, lo, hi in (("banjo", M.RIFF, 48, 69), ("bass", M.BASS, 34, 50)):
    ev = [(M.at(M.START[i] + b), M.at(M.START[i] + b + dd), nm) for i, tx in enumerate(part) for b, nm, dd, fl in M.tokens(tx)]
    print("written notes outside the scale:", [n for *_, n in ev if midi(n) % 12 not in SCALE])
    tune(name, [e for e in ev if e[2] != "G4" and e[1] - e[0] > 0.5], lo, hi, 0.15, 0.03, 0.8, 6)
print("\nBONES, eight strikes each at the same force: deepest strong tone Hz, middle of energy Hz, dies to -40 dB in ms, lost on a small speaker (<200 Hz gone) dB, differences between strikes: loudness dB / shape %")
for k in bones.KIT:
    r = np.random.default_rng(8); lows, cen, dec, loss, lv, S = [], [], [], [], [], []
    for _ in range(8):
        z = bones.play(k, r, 0.8); F = np.abs(np.fft.rfft(z, 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / SR)
        g = np.convolve(F, np.ones(9) / 9, "same"); lows.append(f[np.flatnonzero((g > g.max() * .1) & (f > 50))[0]])
        cs = np.cumsum(F); cen.append(f[np.searchsorted(cs, cs[-1] / 2)])
        e = np.sqrt(np.convolve(z ** 2, np.ones(220) / 220, "same")); dec.append(1000 * np.flatnonzero(e > e.max() * .01)[-1] / SR)
        loss.append(loudest(z) - loudest(highpass(z, 200, 4))); lv.append(loudest(z)); S.append(np.log(np.interp(np.geomspace(60, 9000, 60), f, g) + 1e-12))
    print(f"  {k:8s} {np.median(lows):6.0f} {np.median(cen):7.0f} {np.median(dec):6.0f} {np.median(loss):6.1f}   {np.std(lv):4.1f} / {4.34 * np.mean(np.std(S, 0)):4.1f} dB per band")
