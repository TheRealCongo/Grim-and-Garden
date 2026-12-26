"""python check_sfx.py files      measures every file named in sounds.json
python check_sfx.py warnings   how alike the warnings are
python check_sfx.py warnings hurt mold_holds   and how far these are from every warning, and from everything else"""
import sys
from sfx_core import *
from check_tools import peak_hz, dbfs
import make_sfx
make_sfx.everything()
WHAT = sys.argv[1] if len(sys.argv) > 1 else 'files'
J = json.load(open(os.path.join(OUT, "sounds.json"), encoding="utf8"))
bad = {k: [] for k in ("peak above -1", "loudness off by more than 1.5", "DC", "clicks at the ends", "slow to speak (>60 ms)", "longer than its move +0.35 s", "thin on a small speaker (>5 dB lost)")}
total = 0; peaks = []
for n, v in J.items():
    if WHAT != "files" or n not in BOOK: continue         # music and last words have checks of their own; prowl_ is step_ once more
    for f in v["takes"]:
        x = load(os.path.join(OUT, f)); m = x.mean(0) if v["loop"] else x[0]; total += 1
        pk = dbfs(np.abs(x).max()); peaks.append(pk)
        if pk > -1: bad["peak above -1"].append(f)
        loud = lufs(x) if v["loop"] else loudest(x)
        if abs(loud - BOOK[n]["db"]) > 1.5: bad["loudness off by more than 1.5"].append((f, round(loud - BOOK[n]["db"], 1)))
        if abs(m.mean()) > .001: bad["DC"].append(f)
        if v["loop"]:
            d = np.abs(np.diff(np.hstack([x, x]), 3)).max(0); N = x.shape[1]
            w = np.array([d[i:i + 64].max() for i in range(0, N - 64, 64)])
            print(f"loop {f}: {N/SR:.2f} s, step at the join {np.abs(x[:,0]-x[:,-1]).max():.5f} (usual largest {np.abs(np.diff(x)).max():.5f}), sharpness {d[N-40:N+40].max():.5f} against 99% {np.percentile(w,99):.5f}, LUFS {loud:.1f}")
            continue
        if max(abs(m[0]), abs(m[-1])) > .002: bad["clicks at the ends"].append(f)
        e = np.sqrt(np.convolve(m ** 2, np.ones(220) / 220, "same")); t = 1000 * np.argmax(e > .1 * e.max()) / SR
        if t > 60 and "windup" not in n and "move_seconds" not in v: bad["slow to speak (>60 ms)"].append((f, int(t)))
        if v.get("move_seconds", 9) + .36 < len(m) / SR: bad["longer than its move +0.35 s"].append((f, round(len(m) / SR, 2), v["move_seconds"]))
        lost = loudest(m) - loudest(highpass(m, 200, 4))
        if lost > 5: bad["thin on a small speaker (>5 dB lost)"].append((f, round(lost, 1)))
if WHAT == "files":
  print(total, "files; highest peak", round(max(peaks), 1), "dBFS")
  for k, l in bad.items(): print(f"{k}: {len(l)}  {l}")

if WHAT == 'files': sys.exit()
# ---- could two warnings be mistaken for each other?
WARN = [n for n in J if make_sfx.is_warning(n)]
edges = np.geomspace(60, 9000, 21)


def portrait(x):
    """What the ear keeps: colour over time (20 bands, 10 slices), roughness and beat, tone against noise, length."""
    n = 1024; x = np.pad(x, (0, n)); idx = np.linspace(0, len(x) - n, 60).astype(int)
    F = np.array([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2 for i in idx]) + 1e-12; f = np.fft.rfftfreq(n, 1 / SR)
    B = np.array([F[:, (f >= a) & (f < b)].sum(1) if ((f >= a) & (f < b)).any() else F[:, np.argmin(abs(f - a))] for a, b in zip(edges[:-1], edges[1:])]).T
    D = 10 * np.log10(B); D = np.maximum(D - D.max(), -45)
    pic = D.reshape(10, 6, 20).mean(1)
    e = np.sqrt(np.convolve(x ** 2, np.ones(132) / 132, "same"))[::66]; e = e - e.mean(); M = np.abs(np.fft.rfft(e * np.hanning(len(e)), 2048)); q = np.fft.rfftfreq(2048, 66 / SR)
    beat = [M[(q >= a) & (q < b)].sum() for a, b in ((2, 5), (5, 10), (10, 20), (20, 40), (40, 90))]; beat = 10 * np.log10(np.array(beat) / sum(beat) + .01)
    P = F.mean(0)[(f > 80) & (f < 8000)]; flat = 10 * np.log10(np.exp(np.log(P).mean()) / P.mean())
    return np.r_[pic.ravel() / np.sqrt(200) / 6, beat / np.sqrt(5) / 4, flat / 6, len(x) / SR / .25 * .5]


own, face = {}, {}
for n in WARN:
    x = load(os.path.join(OUT, J[n]["takes"][0]))[0]; face[n] = portrait(x)
    others = [portrait(speed(y, s)) for s in J[n]["pitch"] for y in [x] + [load(os.path.join(OUT, f))[0] for f in J[n]["takes"][1:]]]
    own[n] = max(np.linalg.norm(o - face[n]) for o in others)
print("\nWARNINGS: distance to the most similar other one, against how far the same warning changes with its takes and pitch range")
for n in WARN:
    near = sorted((np.linalg.norm(face[n] - face[m]), m) for m in WARN if m != n)
    print(f"  {n:24s} own drift {own[n]:.2f}   nearest {near[0][1]:22s} {near[0][0]:.2f}   next {near[1][1]:22s} {near[1][0]:.2f}   {'TOO CLOSE' if near[0][0] < max(1.15, 1.5 * max(own[n], own[near[0][1]])) else ''}")

if len(sys.argv) > 2:
    every = {n: face[n] if n in face else portrait(load(os.path.join(OUT, v["takes"][0]))[0]) for n, v in J.items() if v["group"] not in ("music", "record", "speech") and not v["loop"]}
    print("\nNOT WARNINGS: every take at both ends of its pitch range, against every warning, and against all other effects")
    for n in sys.argv[2:]:
        mine = [portrait(speed(load(os.path.join(OUT, f))[0], s)) for f in J[n]["takes"] for s in J[n]["pitch"]]
        far = lambda names: sorted((min(np.linalg.norm(a - every[m]) for a in mine), m) for m in names if m != n)[:3]
        drift = max(np.linalg.norm(a - mine[0]) for a in mine)
        print(f"  {n:16s} own drift {drift:.2f}   warnings: " + ", ".join(f"{m} {d:.2f}" for d, m in far(WARN)) + "   others: " + ", ".join(f"{m} {d:.2f}" for d, m in far([m for m in every if m not in WARN]))
              + ("   TOO CLOSE" if far(WARN)[0][0] < max(1.15, 1.5 * drift) else ""))
