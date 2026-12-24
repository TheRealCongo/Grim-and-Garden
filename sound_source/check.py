"""Measures the finished files (decoded again from disk), not the code that made them."""
import json
from synth import *
from check_tools import peak_hz, dbfs, meter
from effects import ORDER
import music
WORK = music.WORK


def off_key(f, scale):
    m = 69 + 12 * np.log2(f / 440)
    c = [(m - s + 6) % 12 - 6 for s in scale]
    return 100 * min(c, key=abs)


print("FILES: peak/true peak dBFS, loudness, DC, first and last sample, start-up click")
for n in ORDER:
    p = os.path.join(OUT, n + "_1.wav")
    x = load(p)[0]
    e = np.sqrt(np.convolve(x ** 2, np.ones(220) / 220, "same"))
    print(f"{n:18s} {len(x)/SR:5.2f}s peak {dbfs(abs(x).max()):6.1f} true {meter(p)[1]:6.1f} loudest-0.4s {loudest(x):6.1f} DC {x.mean():+.5f} "
          f"ends {x[0]:+.4f} {x[-1]:+.4f} audible at {1000*np.argmax(e > .1*e.max())/SR:4.0f} ms, loudest at {1000*np.argmax(e)/SR:4.0f} ms")
for n in ("music_a", "music_b"):
    p = os.path.join(HERE, n + ".ogg")
    x = load(p); info = json.load(open(os.path.join(WORK, n + ".json")))
    I, tp = meter(p)
    print(f"\n{n}: {x.shape[1]} samples (made {info['samples']}), LUFS {lufs(x):.2f} (ffmpeg says {I}), peak {dbfs(abs(x).max()):.1f}, true peak {tp}, DC {x.mean(1).round(6)}")
    # loop point: play end into start; is there more sudden high-frequency energy than elsewhere?
    y = np.hstack([x, x]); N = x.shape[1]
    d = np.abs(np.diff(y, 3)).max(0)
    win = np.array([d[i:i + 64].max() for i in range(0, N - 64, 64)])
    print(f"  loop point: step {np.abs(x[:,0]-x[:,-1]).max():.4f}, usual step max {np.abs(np.diff(x)).max():.4f}; "
          f"sharpness at join {d[N-40:N+4].max():.5f} vs median {np.median(win):.5f}, 99% {np.percentile(win, 99):.5f}")
    r = lambda a: dbfs(np.sqrt((a ** 2).mean()))
    print(f"  level just before/after join {r(x[:, -4410:]):.1f} / {r(x[:, :4410]):.1f} dB")
    L4 = [lufs(x[:, int(i * N / 4):int((i + 1) * N / 4)]) for i in range(4)]
    print("  loudness of each quarter", np.round(L4, 1))
    stem = np.load(os.path.join(WORK, f"stem_{n}_{'box' if n == 'music_a' else 'saw'}.npy")).mean(0).astype(float)
    mix = x.mean(0)
    scale = [2, 4, 5, 7, 9, 10, 1, 3, 0] if n == "music_a" else [7, 9, 10, 0, 2, 4, 5, 1]
    blind, inmix, wrong, lvl = [], [], [], []
    for a, b, nm in info["notes"]:
        s = a + (0.03 if n == "music_a" else 0.3)
        e = min(b, a + 0.45) if n == "music_a" else b - 0.12
        w = slice(int(s * SR), int(e * SR))
        f = peak_hz(stem[w], 250, 1600)                      # told nothing about the note
        c = 1200 * np.log2(f / hz(nm)); blind.append(off_key(f, scale))
        if abs(c) > 50: wrong.append((round(a, 2), nm, round(f, 1), round(c)))
        g = peak_hz(mix[w], hz(nm) * 2 ** (-0.6 / 12), hz(nm) * 2 ** (0.6 / 12))   # narrower than a semitone: the last note still rings
        inmix.append(1200 * np.log2(g / hz(nm)))
    print(f"  melody notes {len(blind)}; blind reading of the melody part: worst {max(blind, key=abs):+.0f} cents from the scale; not the written note: {wrong}")
    print(f"  same notes looked for in the finished mix: worst {max(inmix, key=abs):+.0f} cents, {sum(abs(c) > 35 for c in inmix)} beyond 35")
print("\nPLUCKED NOTES, tuning of each instrument alone (cents)")
rng = np.random.default_rng(5)
for nm, fn, lo, hi in (("pizz", lambda r, f: music.pizz(r, f, .8), 38, 67), ("banjo", lambda r, f: music.banjo(r, f, .8), 50, 67),
                       ("upright", lambda r, f: music.upright(r, f, .9), 36, 48), ("bone bar", lambda r, f: music.bone_bar(r, f, .9), 69, 79)):
    c = [1200 * np.log2(peak_hz(fn(rng, hz(m))[1500:], hz(m) * .92, hz(m) * 1.08) / hz(m)) for m in range(lo, hi + 1)]
    print(f"  {nm:9s} worst {max(c, key=abs):+.1f}")
p = os.path.join(HERE, "sample_reel.mp3")
if os.path.exists(p):
    x = load(p); print(f"\nreel {x.shape[1]/SR:.1f} s, peak {dbfs(abs(x).max()):.1f}, ffmpeg loudness/true peak {meter(p)}")
