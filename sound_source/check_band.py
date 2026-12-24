"""python check_band.py [piece ...]   measures the tunes of band.py from their finished files, next to the approved one"""
import band
from band import *
from check_tools import peak_hz, dbfs


def seam(x):
    y = np.hstack([x, x]); d = np.abs(np.diff(y, 3)).max(0); N = x.shape[1]; w = np.array([d[i:i + 64].max() for i in range(0, N - 64, 64)])
    return f"step at the loop {np.abs(x[:, 0] - x[:, -1]).max():.4f} (usual largest {np.abs(np.diff(x)).max():.3f}), sharpness {d[N-40:N+40].max():.4f} against 99% {np.percentile(w, 99):.4f}"


def shape(x):
    m = x.mean(0); F = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR)
    bands = [10 * np.log10(F[(f >= a) & (f < z)].sum() / F.sum()) for a, z in ((40, 120), (120, 300), (300, 800), (800, 2000), (2000, 5000), (5000, 12000))]
    e = np.sqrt(np.convolve(m ** 2, np.ones(4410) / 4410, "same"))[::2205]; return "bands " + " ".join(f"{q:.0f}" for q in bands) + f"  loud to quiet {20*np.log10(np.percentile(e,95)/np.percentile(e,10)):.0f} dB"


def read(stem, notes, lead=.25, cut=.08, harmonic=4):
    off = []; bad = []
    for a, z, nm in notes:
        s, e = a + min(lead, .5 * (z - a)), min(z - cut, a + 2.5)
        if e - s < .12: continue
        y = np.take(stem, range(int(s * SR), int(e * SR)), mode="wrap"); F = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18))
        c = np.arange(midi(nm) - 3, midi(nm) + 3, .05); q = hz(c); sc = sum(F[np.round(q * k * (1 << 18) / SR).astype(int)] ** .5 * .8 ** (k - 1) for k in range(1, harmonic + 1))
        d = 100 * (c[sc.argmax()] - midi(nm)); off.append(d)
        if abs(d) > 45: bad.append((round(a, 1), nm, round(d)))
    off = np.array(off); print(f"    {len(off)} notes read, {np.sum(abs(off) <= 45)} within a quarter tone of what is written, middle distance {np.median(abs(off)):.0f} cents; others {bad}")


WANT = sys.argv[1:] or [k for k in PIECES]
for f in ["b2"] + [k for k in WANT if k != "boss"]:
    one = os.path.join(HERE, "single", f"music_{f}.ogg"); x = load(one if os.path.exists(one) else os.path.join(OUT, f"music_{f}.ogg")); ends = f in ("credits", "victory") or f.startswith("death")
    print(f"{f}: {x.shape[1]/SR:.2f} s, LUFS {lufs(x):.1f}, peak {dbfs(abs(x).max()):.1f}; {'ends at %.0f dB' % dbfs(abs(x[:, -400:]).max() + 1e-6) if ends else seam(x)}\n    {shape(x)}")
    if f != "b2":
        PIECES[f](); bars = [lufs(x[:, int(b.at(b.START[i]) * SR):int(b.at(b.START[i + 1]) * SR)]) for i in range(len(b.BARS))]; print("    each bar", np.round(bars).astype(int))
        for k in ("saw", "fiddle", "glass", "horn", "piano", "under"):
            p, q = os.path.join(WORK, f"{f}_{k}.json"), os.path.join(WORK, f"stem_music_{f}_{k}.npy")
            if os.path.exists(p) and os.path.exists(q): print("   ", k); read(np.load(q).astype(float).mean(0), json.load(open(p)), *((.25, .08) if k in ("saw", "fiddle", "glass", "under") else (.1, .03)), harmonic=1 if k in ("saw", "glass") else 5)
if "boss" not in WANT: sys.exit()
J = json.load(open(os.path.join(HERE, "boss_layers.json"))); S = {k: load(os.path.join(OUT, f"music_boss_{k}.ogg")) for k in J["stems"]}
print("boss layers", {k: (x.shape[1], round(lufs(x), 1), round(dbfs(abs(x).max()), 1)) for k, x in S.items()}, "made", J["samples"])
for who, e in J["table"].items():
    y = sum(S[k] * db(g) for k, g in zip(J["stems"], e["layers"]) if g > -60)
    print(f"  {who}: LUFS {lufs(y):.1f}, peak {dbfs(abs(y).max()):.1f}; {seam(y)}\n    {shape(y)}")
boss(); notes = json.load(open(os.path.join(WORK, "boss_widow.json")))
for k, down in (("widow", 0), ("duke", 24), ("morell", 12), ("count", 0)):
    print("   ", k); read(S[k].mean(0), [(a, z, "C D- D E- E F G- G A- A B- B".split()[(midi(n) - down) % 12].replace("-", "b") + str((midi(n) - down) // 12 - 1)) for a, z, n in notes], .1, .03, 5)
