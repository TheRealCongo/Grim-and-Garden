"""Two directions for world 1. Usage: python music.py a | b
Everything is laid on a line longer than the loop; whatever rings past the end is folded back
onto the start, so the loop point falls inside ringing sound instead of a cut."""
import sys, os
from synth import *

TAIL = 5.0
WORK = os.environ.get("SOUND_WORK", os.path.join(HERE, "work"))
os.makedirs(WORK, exist_ok=True)


def parse(text):
    """'F5:1.5 -:1 | ...' -> [(beat, name, beats)] ; bars are only for reading."""
    out, b = [], 0.0
    for tok in text.replace("|", " ").split():
        n, d = tok.split(":")
        if n != "-":
            out.append((b, n, float(d)))
        b += float(d)
    return out, b


# ---------- instruments ----------
def box(rng, f, vel, cents):
    """Music-box tooth: a clamped steel tine (overtones near 6.3 and 17.5) on a small wooden board."""
    f = f * 2 ** (cents / 1200)
    d = 2.6 * (700 / f) ** 0.6
    y = modal(d * 1.1, [f, f * 1.0011, 2 * f, 3.01 * f, 6.27 * f, 17.55 * f],
              [d, d * 0.8, d * 0.4, d * 0.25, 0.16, 0.03], [0.8, 0.45, 0.16 * vel, 0.07 * vel, 0.20 * vel, 0.06], rng, 0)
    click = band(rng.standard_normal(int(0.02 * SR)), 1800, 6500) * np.exp(-tt(0.02) * 400)
    y[:len(click)] += 0.35 * vel * click
    y = y + mode_filter(y, [410, 760, 1240, 2100], [0.05, 0.04, 0.03, 0.02], [0.5, 0.5, 0.4, 0.3])
    return fades(y * vel, 0.0008, 0.08)


BODY = ([98, 196, 285, 440, 530, 770, 1050, 1600, 2500], [0.09, 0.08, 0.07, 0.05, 0.05, 0.035, 0.03, 0.02, 0.012])


def pizz(rng, f, vel, long=1.0):
    y = pluck(rng, f, 1.3 * long, (0.75 if f < 150 else 0.5) * long, 0.12 if f < 150 else 0.09, 900 + 2200 * vel, 0.22, 0.35)
    t = tt(0.03)
    thumb = lowpass(rng.standard_normal(len(t)), 700) * np.exp(-t * 180)
    y[:len(t)] += 0.5 * thumb
    return vel * mode_filter(y, *BODY, [1.4, 1.6, 1.2, 1.0, 1.0, 0.7, 0.5, 0.4, 0.3], 0.45)


def bowed(rng, f, dur, vel, rough=1.0):
    """Low string under an unsteady bow: slow start, pitch wander, scratch in time with the string."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    wob = 0.004 * slow_noise(rng, n, 3) + 0.0025 * rough * slow_noise(rng, n, 28)
    fr = f * (1 + wob - 0.012 * np.exp(-t * 7))
    y = harmonics(fr, lambda k: 1 / k ** 1.05 * (1 + 0.25 * slow_noise(rng, n, 4)))
    ph = (np.cumsum(fr) / SR) % 1
    y += rough * 0.55 * band(rng.standard_normal(n), 500, 4200) * np.exp(-ph * 5)
    y = mode_filter(y, *BODY, [1.0, 1.5, 1.2, 1.2, 1.0, 0.6, 0.45, 0.25, 0.1], 0.2)
    env = np.minimum(1, t / 0.28) ** 1.5 * np.minimum(1, (dur - t) / 0.35)
    return vel * lowpass(y, 2600) * env * (1 + 0.18 * slow_noise(rng, n, 5))


def harmonium(rng, notes, dur, vel):
    """Two rows of brass reeds, never quite in tune, on leaky bellows."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    press = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.45)
    pump = 1 + 0.16 * np.sin(2 * np.pi * 0.7 * t + rng.uniform(0, 6)) + 0.07 * slow_noise(rng, n, 3)
    y = np.zeros(n)
    for m in notes:
        for c in (-5, 6):
            f = hz(m) * 2 ** ((c + rng.uniform(-3, 3)) / 1200) * (1 - 0.007 * (1 - press) + 0.0012 * slow_noise(rng, n, 5))
            y += harmonics(f, lambda k: (1.0 if k % 2 else 0.6) / k ** 1.15)
    y = mode_filter(y, [520, 980, 1900], [0.012, 0.010, 0.006], [1.6, 1.0, 0.5], 0.3)
    wheeze = band(rng.standard_normal(n), 900, 3000) * (0.6 + 0.4 * slow_noise(rng, n, 6)) * (1.6 - press)
    return vel * (lowpass(y, 3000) * press * pump + 0.10 * len(notes) * wheeze * np.sqrt(press))


def banjo(rng, f, vel):
    """Gut string near the bridge, over a skin drum head."""
    d = 0.85 * (250 / f) ** 0.35
    y = pluck(rng, f * 1.0, d * 1.5, d, 0.035, 3500 + 4500 * vel, 0.11, 0.5)
    y = highpass(y, 160)
    head = mode_filter(y, [285, 460, 690, 980, 1500, 2300, 3300], [0.05, 0.04, 0.035, 0.03, 0.02, 0.015, 0.01],
                       [0.8, 1.3, 1.3, 1.4, 1.1, 0.9, 0.5], 0.3)
    t = tt(0.05)
    head[:len(t)] += 0.5 * modal(0.05, [240, 410, 660], [0.05, 0.04, 0.03], [1, 0.7, 0.5]) * np.std(y[:4000]) * 2
    return vel * fades(head, 0.0006, 0.05)


def upright(rng, f, vel, dur=1.8):
    y = pluck(rng, f, dur, 1.7, 0.16, 700 + 900 * vel, 0.18, 0.25)
    t = tt(0.05)
    y[:len(t)] += 0.7 * lowpass(rng.standard_normal(len(t)), 900) * np.exp(-t * 110)
    y = mode_filter(y, [62, 104, 175, 290, 480, 820], [0.12, 0.11, 0.08, 0.06, 0.04, 0.02], [0.8, 1.2, 1.4, 1.2, 1.0, 0.8], 0.6)
    return vel * saturate(y, 1.2)


def saw_blade(rng, phrase, total, end_ring=0.9):
    """Bowed saw: one glassy moving tone. phrase = [(t0, f, t1)] ; it slides between notes."""
    n = int((total + end_ring) * SR)
    t = np.arange(n) / SR
    lf = np.full(n, np.log2(phrase[0][1]))
    trem = np.zeros(n)
    env = np.zeros(n)
    for i, (a, f, b) in enumerate(phrase):
        g = 0.19 if i else 0.10
        s = np.clip((t - a + g * 0.5) / g, 0, 1)
        s = s * s * (3 - 2 * s)
        prev = np.log2(phrase[i - 1][1]) if i else np.log2(f) - 0.10
        lf = np.where(t >= a - g * 0.5, prev + (np.log2(f) - prev) * s, lf) if i else prev + (np.log2(f) - prev) * s
        trem = np.where(t >= a, np.clip((t - a - 0.18) / 0.5, 0, 1), trem)
        env = np.maximum(env, np.where(t >= a, np.clip((t - a) / 0.16, 0, 1) * np.where(t > b, np.exp(-(t - b) * 5), 1), 0))
    for a, f, b in phrase[1:]:                       # the bow eases off as it changes note
        env *= 1 - 0.38 * np.exp(-((t - a) / 0.09) ** 2)
    trem = np.maximum(0, signal.sosfiltfilt(signal.butter(1, 5, fs=SR, output="sos"), trem))
    env = signal.sosfiltfilt(signal.butter(1, 9, fs=SR, output="sos"), env)
    vib = 30 / 1200 * trem * np.sin(2 * np.pi * np.cumsum(5.3 + 0.35 * slow_noise(rng, n, 2)) / SR)
    f = 2 ** (lf + vib + 0.0018 * slow_noise(rng, n, 7))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.10 * np.sin(2 * ph + 1) + 0.045 * np.sin(2.76 * ph) + 0.03 * np.sin(3 * ph)
    hair = band(rng.standard_normal(n), 1200, 5500) * 0.045 * (1 + 0.6 * slow_noise(rng, n, 20))
    return fades(env * (y * (1 + 0.12 * trem * np.sin(2 * np.pi * 5.3 * t + 1)) + hair), 0.01, 0.1)


def bones(rng, vel):
    f = rng.uniform(0.95, 1.05)
    y = modal(0.09, np.array([1240, 1980, 2950, 4300]) * f, [0.05, 0.04, 0.025, 0.012], [0.7, 1, 0.6, 0.4], rng, 0.03)
    y[:200] += 0.6 * rng.standard_normal(200) * np.exp(-np.arange(200) / 40)
    return vel * fades(y, 0.0004, 0.02)


def wood(rng, vel, f=520):
    y = modal(0.2, np.array([1, 1.62, 2.71, 4.2]) * f, [0.10, 0.07, 0.04, 0.02], [1, 0.6, 0.45, 0.25], rng, 0.02)
    y[:300] += 0.4 * lowpass(rng.standard_normal(300), 4000) * np.exp(-np.arange(300) / 60)
    return vel * fades(y, 0.0006, 0.03)


def log_thump(rng, vel):
    t = tt(0.4)
    y = np.sin(2 * np.pi * np.cumsum(72 + 45 * np.exp(-t * 40)) / SR) * np.exp(-t * 14)
    y += modal(0.4, [148, 233, 390], [0.16, 0.11, 0.06], [0.6, 0.45, 0.35], rng, 0.02)
    y[:900] += 0.4 * lowpass(rng.standard_normal(900), 1200) * np.exp(-np.arange(900) / 250)
    return vel * fades(y, 0.001, 0.05)


def leaves(rng, vel, dur=0.13):
    t = tt(dur)
    y = band(rng.standard_normal(len(t)), 2200, 7500) * np.abs(slow_noise(rng, len(t), 160))
    return vel * fades(y * np.sin(np.pi * (t / dur) ** 0.6) ** 1.5, 0.004, 0.03)


def bone_bar(rng, f, vel):
    """Xylophone of old bone."""
    y = modal(0.7, [f, 3.02 * f, 6.1 * f, 9.4 * f], [0.42, 0.14, 0.05, 0.03], [1, 0.35, 0.22, 0.1])
    y[:250] += 0.3 * band(rng.standard_normal(250), 900, 5000) * np.exp(-np.arange(250) / 50)
    return vel * fades(y, 0.0006, 0.05)


# ---------- finishing ----------
def master(name, L, stems, levels, wet, ir, notes):
    """Stems are levelled by measured loudness, because nobody could listen while mixing."""
    n = int(round(L * SR))
    fold = lambda x: x[:, :n] + np.pad(x[:, n:2 * n], ((0, 0), (0, 2 * n - x.shape[1])))
    line = 0
    for k, x in stems.items():
        g = db(levels[k] - lufs(fold(x)))
        x = x * g
        rev = np.array([signal.fftconvolve(x[c], ir[c])[:x.shape[1]] for c in (0, 1)])
        line = line + x + wet[k] * rev
        np.save(os.path.join(WORK, f"stem_{name}_{k}.npy"), fold(x).astype("f4"))

    def finish(x, circular):
        m = x.shape[1]
        if not circular:
            x = np.pad(x, ((0, 0), (0, SR)))
        F = np.fft.rfftfreq(x.shape[1], 1 / SR)
        eq = (F / 38) ** 2 / (1 + (F / 38) ** 2) / np.sqrt(1 + (F / 11000) ** 4)
        x = np.fft.irfft(np.fft.rfft(x) * eq, x.shape[1])[:, :m]
        return x

    loop = finish(fold(line), True)
    g = db(-20 - lufs(loop))
    for _ in range(3):
        y = saturate(loop * g, 1.1)
        g *= db(-20 - lufs(y))
    y = saturate(loop * g, 1.1)
    once = saturate(finish(line, False) * g, 1.1)[:, :n + int(2.2 * SR)]
    once = np.array([fades(c, 0.003, 1.2) for c in once])
    # limiting is done on three copies end to end so the loop point stays seamless
    y = limit(np.hstack([y, y, y]), -2.0)[:, n:2 * n]
    once = limit(once, -2.0)
    save_wav(os.path.join(WORK, f"{name}.wav"), y)
    np.save(os.path.join(WORK, f"{name}_once.npy"), once)
    ffmpeg("-i", os.path.join(WORK, f"{name}.wav"), "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "6",
           os.path.join(HERE, f"{name}.ogg"))
    import json
    json.dump({"length": L, "samples": n, "notes": notes}, open(os.path.join(WORK, f"{name}.json"), "w"))
    print(name, "seconds", round(L, 3), "LUFS", round(lufs(y), 2), "peak dB", round(20 * np.log10(np.abs(y).max()), 2))


def music_a():
    rng = np.random.default_rng(1871)
    # D harmonic minor, with E flat for the lurch and C natural in the middle part.
    tune = """F5:1.5 E5:.5 D5:1 | A5:1 -:.5 A5:.5 Bb5:1 | G5:1.5 F5:.5 E5:1 | C#5:1 -:1 E5:.5 F5:.5 |
              G5:1 Bb5:1 D6:1 | A5:2 F5:1 | G5:.5 F5:.5 Eb5:1 Bb4:1 | C#5:1 A4:1 |
              D6:1 Bb5:.5 D6:.5 F6:1 | C6:1.5 A5:.5 F5:1 | Bb5:1 G5:.5 Bb5:.5 D6:1 | A5:2 -:1 |
              D6:.5 C6:.5 Bb5:1 F5:1 | G5:.5 Bb5:.5 E6:1.5 D6:.5 | C#6:1 E6:.5 C#6:.5 Bb5:1 | A5:1 G5:.5 E5:.5 |
              F5:1.5 E5:.5 D5:1 | A5:1 -:.5 A5:.5 Bb5:1 | G5:1.5 F5:.5 E5:1 | C#6:1 A5:1 E5:1 |
              D6:1 Bb5:.5 G5:.5 Bb5:1 | G5:1 Eb5:1 Bb5:1 | A5:.5 G5:.5 E5:1 C#5:1 | D5:2"""
    tune, total = parse(tune)
    chords = {"Dm": ("D2", "A2", ["F3", "A3", "D4"]), "A7": ("A2", "E2", ["G3", "C#4", "E4"]), "Gm": ("G2", "D2", ["G3", "Bb3", "D4"]),
              "Eb": ("Eb2", "Bb2", ["G3", "Bb3", "Eb4"]), "Bb": ("Bb2", "F2", ["F3", "Bb3", "D4"]), "F": ("F2", "C3", ["F3", "A3", "C4"]),
              "Eo": ("E2", "Bb2", ["G3", "Bb3", "E4"])}
    bars = "Dm Dm A7 A7 Gm Dm Eb A7 Bb F Gm Dm Bb Eo A7 A7 Dm Dm A7 A7 Gm Eb A7 Dm".split()
    size = [3, 3, 3, 3, 3, 3, 3, 2] * 3          # every eighth bar trips over a missing beat
    starts = np.r_[0, np.cumsum(size)]
    assert total == starts[-1], total
    # the limp: heavy first beat, hurried second, and the spring running down before each trip
    beat = []
    for i, s in enumerate(size):
        w = [1.05, 0.93, 1.02][:s]
        if i % 8 == 6: w = [1.05, 1.0, 1.10]
        if i % 8 == 7: w = [1.14, 1.24]
        beat += w
    L = 34.0
    grid = np.r_[0, np.cumsum(beat)] * L / sum(beat)
    at = lambda b: float(np.interp(b, np.arange(len(grid)), grid))
    N = int((L + TAIL) * SR)
    st = {k: np.zeros((2, N)) for k in ("box", "pizz", "bass", "harmonium", "strings", "creak", "ticks")}
    tooth = {m: rng.uniform(-14, 14) for m in range(40, 110)}   # each tooth is out of tune its own way
    notes = []
    for b, nm, d in tune:
        m = midi(nm)
        t = at(b) + rng.uniform(0, 0.012)
        v = rng.uniform(0.75, 0.95) + (0.1 if b in starts else 0)
        mid = starts[8] <= b < starts[16]
        put2(st["box"], box(rng, hz(m), v, tooth[m]), t, 1, -0.12)
        if not mid and b >= starts[16]:            # last part: a second, slacker octave
            put2(st["box"], box(rng, hz(m + 12), v * 0.55, tooth[m + 12] + 9), t + 0.018, 1, 0.3)
        if mid and d >= 1 and b % 2 == 0:          # middle part: a hiccup before some notes
            put2(st["box"], box(rng, hz(m), v * 0.35, tooth[m]), t - 0.07, 1, -0.12)
        notes.append([t, at(b + d), nm])
    for i, c in enumerate(bars):
        r1, r2, ch = chords[c]
        b0, s = starts[i], size[i]
        put2(st["bass"], pizz(rng, hz(r1 if i % 2 == 0 or c not in (bars[i - 1],) else r2), 1.0, 1.4), at(b0) + 0.006, 1, -0.05)
        for j in range(1, s):
            late = 0.022 if j == 2 else 0.0
            for q, nm in enumerate(ch):
                put2(st["pizz"], pizz(rng, hz(nm), rng.uniform(0.5, 0.65) * (0.8 if j == 2 else 1)),
                     at(b0 + j) + late + 0.007 * q + rng.uniform(0, 0.006), 1, 0.25 + 0.12 * q)
        if 4 <= i:                                 # the harmonium wakes up a little late
            v = [0, 0.7, 1.0][i // 8] if i >= 8 else 0.45
            lo = [midi(x) for x in ch]
            t0, t1 = at(b0), at(b0 + s)
            put2(st["harmonium"], harmonium(rng, lo, t1 - t0 + 0.35, max(v, 0.45)), t0, 1, 0.15)
        if i % 2 == 0:                             # low strings lean on every second bar
            t0, t1 = at(b0), at(starts[i + 2])
            put2(st["strings"], bowed(rng, hz(r1) if hz(r1) > 70 else 2 * hz(r1), t1 - t0 + 0.2, 1.0), t0, 1, -0.35)
        if i % 8 == 7:
            put2(st["creak"], creak(rng, 0.95, [16, 30, 48, 26, 12]) * np.sin(np.linspace(0, np.pi, int(0.95 * SR))), at(b0) + 0.12, 1, 0.45)
    for h in range(int(total) * 2):                # the clockwork
        tk = band(rng.standard_normal(int(0.012 * SR)), 2500, 7000) * np.exp(-tt(0.012) * 500)
        put2(st["ticks"], tk, at(h / 2), rng.uniform(0.5, 1) * (1 if h % 2 else 0.6), 0.1)
    ir = [room(rng, 1.3), room(rng, 1.3)]
    master("music_a", L, st,
           dict(box=-20, pizz=-26, bass=-24, harmonium=-30, strings=-30, creak=-36, ticks=-46),
           dict(box=0.35, pizz=0.28, bass=0.15, harmonium=0.3, strings=0.3, creak=0.45, ticks=0.2), ir, notes)


def music_b():
    rng = np.random.default_rng(1888)
    # G dorian (G A Bb C D E F) with D flat as the wrong note.
    beats = [4, 4, 4, 4, 4, 4, 4, 6, 4, 4, 4, 4]     # bar eight waits two beats too long
    starts = np.r_[0, np.cumsum(beats)]
    total = starts[-1]
    L = total * 60 / 85
    def at(b):                                      # lazy swing on the eighths
        w = np.floor(b); f = b - w
        f = f / 0.5 * 0.61 if f <= 0.5 else 0.61 + (f - 0.5) / 0.5 * 0.39
        return (w + f) * L / total
    N = int((L + TAIL) * SR)
    st = {k: np.zeros((2, N)) for k in ("banjo", "bass", "saw", "bonebar", "bones", "wood", "thump", "leaves")}
    riff = {1: "G3:1 -:.5 G4:.5 Bb3:.5 C4:.5 -:.5 G4:.5", 2: "D4:.5 Db4:.5 C4:.5 G4:.5 Bb3:.5 G3:1 -:.5",
            3: "F3:1 -:.5 G4:.5 A3:.5 C4:1 G4:.5", 4: "Bb3:.5 A3:.5 G3:1 -:1 D4:.5 G4:.5",
            5: "C4:1 -:.5 G4:.5 E4:.5 C4:.5 -:.5 G4:.5", 6: "D4:.5 C4:.5 Bb3:.5 G4:.5 G3:1 -:1",
            7: "Db4:1 -:.5 F4:.5 Ab3:1 Db4:.5 F4:.5", 8: "D4:.5 C4:.5 A3:.5 G4:.5 D3:1 -:3",
            9: "G3:.5 -:1.5 Bb3:.5 -:1.5", 10: "C4:.5 -:1 G4:.5 Db4:.5 C4:.5 Bb3:.5 G4:.5",
            11: "D4:1 -:.5 G4:.5 A3:.5 C4:.5 -:.5 G4:.5", 12: "Bb3:.5 A3:.5 G3:1.5 G4:.5 -:1"}
    bass = {1: "G2:1.5 D2:.5 G2:1 -:1", 2: "G2:1.5 -:.5 D2:1 F2:1", 3: "F2:1.5 C2:.5 F2:1 -:1", 4: "G2:2 D2:1 -:1",
            5: "C2:1.5 G2:.5 C3:1 -:1", 6: "G2:1.5 -:.5 D2:1 G2:1", 7: "Db2:2 Ab2:1 Db2:1", 8: "D2:2 A2:1 D2:1 -:2",
            9: "G2:.5 -:3.5", 10: "C2:.5 -:2.5 Db2:1", 11: "D2:1.5 A2:.5 D2:1 -:1", 12: "G2:2 D2:1 -:1"}
    saw = [(2, "D5:3 F5:1 | E5:2 C5:1 D5:1"), (4, "G5:3 F5:1 | D5:3.5"), (6, "F5:2 Db5:2 | D5:3.5"),
           (9, "Bb4:2 C5:2 | D5:2 A4:2 | G4:3.2")]
    bar_tune = {8: "-:1 D5:.5 F5:.5 -:1 E5:.5 C5:.5", 9: "-:3 G5:.5 D5:.5", 7: "-:4 D5:.5 Bb4:.5 Db5:.5 A4:.5", 0: "-:3 G5:.5 F5:.5"}
    notes = []
    cents = {}
    for i in range(12):
        for b, nm, d in parse(riff[i + 1])[0]:
            f = hz(nm) * 2 ** (cents.setdefault(nm, rng.uniform(-6, 6)) / 1200)
            v = (0.55 if nm == "G4" else 0.85) * rng.uniform(0.85, 1.1)
            put2(st["banjo"], banjo(rng, f, v), at(starts[i] + b) + rng.uniform(0, 0.012), 1, -0.3)
        for b, nm, d in parse(bass[i + 1])[0]:
            put2(st["bass"], upright(rng, hz(nm), rng.uniform(0.85, 1), 0.9 + 0.5 * d), at(starts[i] + b) + 0.004, 1, 0.0)
        for b, nm, d in parse(bar_tune.get(i, "-:1"))[0]:
            put2(st["bonebar"], bone_bar(rng, hz(nm), rng.uniform(0.8, 1)), at(starts[i] + b) + rng.uniform(0, 0.01), 1, 0.5)
        stop = i == 8
        put2(st["thump"], log_thump(rng, 1), at(starts[i]) + 0.003, 1, 0)
        if not stop:
            put2(st["thump"], log_thump(rng, 0.6), at(starts[i] + 2.5), 1, 0)
        for b in (1, 3):
            put2(st["wood"], wood(rng, rng.uniform(0.7, 1), 520 if b == 1 else 430), at(starts[i] + b) + 0.01, 1, 0.3)
        for h in range(0 if stop else 8):
            put2(st["leaves"], leaves(rng, rng.uniform(0.4, 0.7) * (1.4 if h % 2 else 0.8)), at(starts[i] + h / 2), 1, 0.45)
        if i % 2 == 1:                              # a pair of rib bones, rattled between fingers
            b0 = starts[i] + (4 if i == 7 else 3)
            for q, v in zip((0, 1 / 3, 2 / 3, 1, 4 / 3, 5 / 3)[:6 if i == 7 else 3], (0.8, 0.5, 0.65, 0.9, 0.5, 0.4)):
                put2(st["bones"], bones(rng, v), (b0 + q) * L / total + rng.uniform(0, 0.008), 1, -0.5)
        else:
            put2(st["bones"], bones(rng, 0.7), at(starts[i] + 1.5), 1, -0.5)
    for bar, text in saw:
        ph, dur = parse(text)
        t0 = at(starts[bar])
        seg = [(at(starts[bar] + b) - t0, hz(nm), at(starts[bar] + b + d) - t0) for b, nm, d in ph]
        put2(st["saw"], saw_blade(rng, seg, seg[-1][2]), t0, 1, 0.12)
        notes += [[t0 + a, t0 + e, nm] for (a, f, e), (_, nm, _) in zip(seg, ph)]
    ir = [room(rng, 1.0, 3000), room(rng, 1.0, 3000)]
    master("music_b", L, st,
           dict(banjo=-22.5, bass=-22, saw=-23, bonebar=-28, bones=-32, wood=-32, thump=-28, leaves=-40),
           dict(banjo=0.22, bass=0.1, saw=0.55, bonebar=0.4, bones=0.35, wood=0.35, thump=0.2, leaves=0.2), ir, notes)


if __name__ == "__main__":
    {"a": music_a, "b": music_b}[sys.argv[1]]()
