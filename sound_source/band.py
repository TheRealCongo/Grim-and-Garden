"""The other tunes, by the band of music_b2.py and a few guests.
python band.py <piece> <player> ...   one or more players of that piece ("all" for every one)
python band.py <piece> mix            pieces: title world_2 world_3 world_4 boss credits victory between encore death_1 death_2 death_3
python band.py split          the four world tunes, from their finished mixes, player by player"""
import sys, wave as wave_
import music_b2 as b
from music_b2 import *
from sfx_core import reed, glide, hum, thud, HAND, modal as struck
WORK = b.WORK


def lines(phrases):
    """{bar: "G4:2 F4~:1"} -> [(second, second, note, marks)], one list for each phrase. Several of them sound together."""
    out = []
    for bar, text in sorted(phrases.items()) if isinstance(phrases, dict) else [p for one in phrases for p in sorted(one.items())]:
        ph = []
        for q, nm, d in parse(text)[0]:
            core = nm.rstrip("~.!"); ph.append((b.at(b.START[bar] + q), b.at(b.START[bar] + q + d), core, nm[len(core):]))
        out.append(ph)
    return out


def note_log(k, phrases):
    json.dump([[s, e, n] for ph in lines(phrases) for s, e, n, _ in ph], open(os.path.join(WORK, f"{b.NAME.replace('music_', '')}_{k}.json"), "w"))


def stage():
    return np.zeros((2, int((b.L + TAIL) * SR)))


_tuned = {}


def true_pitch(f):
    """The simulated bow plays a little flat, by an amount that depends on the note: find out, once for each."""
    if f not in _tuned:
        y = b.bowed_string(np.random.default_rng(9), f, 1.4, 0.5)[int(.5 * SR):int(1.2 * SR)]
        F = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18)); h = F[:30000].copy()
        for k in (2, 3, 4): h *= F[::k][:30000] + 1e-9
        lo, hi = int(f * .85 * (1 << 18) / SR), int(f * 1.15 * (1 << 18) / SR)
        _tuned[f] = (lo + h[lo:hi].argmax()) * SR / (1 << 18)
    return _tuned[f]


def fiddle(phrases, seed, pan, body=(260, 6500, .8), shift=0, press=.55, vib=.16, late=20):
    """One bow stroke for each run of notes tied with ~; the finger slides, misses a little, finds it and trembles."""
    rng = np.random.default_rng(seed); st = stage(); feel = b.Feel(rng, late, 10, 9)
    lo = body[0]
    ir = b.pot(rng, lo * .7, body[1], 90, .075, lambda q: np.exp(-.5 * (np.log2(q / lo) / body[2]) ** 2) + .8 * np.exp(-.5 * (np.log2(q / (lo * 3.6)) / .9) ** 2) + .45 * np.exp(-.5 * (np.log2(q / (lo * 9)) / .7) ** 2), .16)
    for ph in lines(phrases):
        strokes = []
        for n in ph:
            if "~" in n[3]: strokes[-1].append(n)
            else: strokes.append([n])
        for run in strokes:
            t0 = run[0][0] + feel(); dur = run[-1][1] - run[0][0] + .22; pitches = [midi(n[2]) + shift for n in run]
            base = float(np.average(pitches, weights=[n[1] - n[0] for n in run])); f = hz(base); force = float(np.clip(rng.normal(press, .1), .25, .85))
            y = b.bowed_string(rng, f * f / true_pitch(f), dur, force); n = len(y); t = np.arange(n) / SR
            c = np.full(n, pitches[0] - rng.uniform(.3, 1.1)); prev = c[0]
            depth = np.zeros(n)
            for i, (note, p) in enumerate(zip(run, pitches)):
                a = note[0] - run[0][0] - (.05 if i else 0); g = rng.uniform(.07, .16) if i else rng.uniform(.05, .10)
                s = np.clip((t - a) / g, 0, 1); s = s * s * (3 - 2 * s)
                c = np.where(t >= a, prev + (p + rng.normal(0, .05) * np.exp(-np.maximum(t - a, 0) / .3) - prev) * s, c); prev = p
                depth = np.where(t >= a, vib * rng.uniform(.6, 1.4) * np.clip((t - a - rng.uniform(.18, .4)) / .4, 0, 1), depth)
            depth = signal.sosfiltfilt(signal.butter(1, 5, fs=SR, output="sos"), depth)
            wave = np.sin(2 * np.pi * np.cumsum(rng.uniform(4.6, 5.6) * (1 + .12 * slow_noise(rng, n, 2))) / SR)
            c = c + depth * wave + .03 * slow_noise(rng, n, 6)
            y = highpass(y, 45); y /= np.sqrt(np.mean(y ** 2)) + 1e-9
            y = b.bend(y * (1 + .5 * depth * wave), 100 * (c - base))
            y = y * np.minimum(1, t / rng.uniform(.03, .09)) * (.82 + .18 * np.sin(np.pi * np.clip(t / dur, 0, 1)))
            st_ = np.array([fades(x, .008, .16) for x in b.through(y + 1.8 * b.rosin(rng, n), ir, .10)])
            b.seat(st, st_, t0, 1.12 if "!" in run[0][3] else rng.uniform(.88, 1.05), pan)
    return st


def saw(phrases, seed=44, tie=True):
    note_log("saw", phrases); keep = b.SAW; b.SAW = [(k, v) for k, v in phrases.items()]
    save, got = b.save_stem, []
    b.save_stem = lambda k, x: got.append(x); b.part_saw(); b.save_stem = save; b.SAW = keep
    return got[0]


KIND = dict(S="skull", T="thigh", P="pelvis", J="jaw", R="rib", F="fingers", E="teeth", N="spine")
FORCE = dict(S=.95, T=.8, P=.75, J=.7, R=.55, F=.6, E=.42, N=.65)


def knocks(bars, seed=45, soft=1.0):
    """bars = {bar: "S0 P1 R1.5'"}; ' = lighter, ! = harder."""
    rng = np.random.default_rng(seed); st = stage()
    feel = {k: b.Feel(rng, o, 4, 5) for k, o in dict(S=-2, T=2, P=4, J=6, R=-4, F=0, E=8, N=0).items()}
    for bar, text in bars.items():
        for w in text.split():
            v = FORCE[w[0]] * (.6 if "'" in w else 1.25 if "!" in w else 1) * np.exp(rng.normal(0, .13)) * soft
            b.seat(st, bones.play(KIND[w[0]], rng, float(np.clip(v, .08, 1.15))), b.at(b.START[bar] + float(w[1:].rstrip("'!"))) + feel[w[0]](), 1, bones.PAN[KIND[w[0]]] + rng.uniform(-.06, .06))
    return st


def bonebar(phrases, seed=48):
    rng = np.random.default_rng(seed); st = stage(); feel = b.Feel(rng, 6, 5, 6)
    for ph in lines(phrases):
        for s, e, nm, _ in ph:
            v = .8 * np.exp(rng.normal(0, .25)); y = bone_bar(rng, hz(nm) * 2 ** (rng.normal(0, 5) / 1200), v)
            b.seat(st, y + .25 * v * np.pad(bones.rib(rng, .5), (0, len(y)))[:len(y)] / 3, s + feel(), 1, .55)
    return st


def glass(phrases, seed=49, pan=.6):
    """Bones so thin that light comes through: a dry little knock first, then a cold ring that cannot hold its pitch."""
    rng = np.random.default_rng(seed); st = stage(); feel = b.Feel(rng, 4, 8, 8)
    for ph in lines(phrases):
        for s, e, nm, m in ph:
            v = float(np.clip(.75 * np.exp(rng.normal(0, .28)), .3, 1.2)); f = hz(nm) * 2 ** (rng.normal(0, 7) / 1200); d = rng.uniform(.7, 1.3)
            y = struck(1.7, [f, 2.32 * f, 4.25 * f, 6.63 * f], [d, .4 * d, .14, .05], [1, .30 * v, .16 * v, .10 * v], rng)
            t = np.arange(len(y)) / SR
            y = b.bend(y, 9 * np.sin(2 * np.pi * rng.uniform(2.5, 4) * t + rng.random() * 6) * np.minimum(1, t * 3) - 14 * np.exp(-t / .03))
            rub = band(rng.standard_normal(len(y)), f * .97, f * 1.03, 1); y = y + .5 * rub / np.std(rub) * .08 * np.exp(-t * 4) * np.clip(1 + slow_noise(rng, len(y), 18), 0, 3)
            y = y * v + .30 * v * np.pad(bones.rib(rng, .45), (0, len(y)))[:len(y)] / 3
            b.seat(st, fades(y, .0008, .1), s + feel(), 1, pan + rng.uniform(-.2, .2))
            if rng.random() < .25:                        # and it hits its neighbour
                b.seat(st, fades(y[:9000], .001, .05), s + feel() + rng.uniform(.05, .09), .3, pan - .2)
    return st


def horn(phrases, seed=50, pan=-.3, shift=0, late=10, sour=0, drunk=1.0):
    """The General's own horn with a glove in it. late in ms, sour in cents, drunk = how far it misses."""
    rng = np.random.default_rng(seed); HAND[0] = np.random.default_rng(seed + 1); st = stage(); feel = b.Feel(rng, late, 8 * drunk, 8 * drunk)
    for ph in lines(phrases):
        for s, e, nm, m in ph:
            d = max(.12, (e - s) * (.5 if "." in m else .93)) + .05; f = hz(midi(nm) + shift) * 2 ** (rng.normal(sour, 6 * drunk) / 1200)
            y = reed(rng, f, d, rng.uniform(.62, .8), rng.uniform(.04, .09) * drunk, .8) + .4 * reed(rng, f * 2 ** (rng.uniform(5, 11) / 1200), d, .6, .05, .8)
            y = mode_filter(y, [480, 1150, 1900], [.009, .007, .004], [.7, 1, .3], .15)
            b.seat(st, fades(lowpass(y, 3000, 1), .006, .05), s + feel(), rng.uniform(.85, 1.1), pan)
    return st


def drum(bars, seed=51, pan=-.05):
    """A drill drum with bones under the skin. x = full stroke, r = roll of so many beats, o = rim."""
    rng = np.random.default_rng(seed); st = stage(); feel = b.Feel(rng, 0, 4, 5)

    def stroke(v):
        y = bones.strike(rng, np.array([92, 147, 201, 238, 296]) * rng.uniform(.98, 1.02), [.26, .18, .13, .1, .08], [1, .7, .6, .4, .3], v, .15 + .25 * v, .4, .15); n = len(y)
        snare = band(rng.standard_normal(n), 900, 4600, 1); return y / np.abs(y).max() * v + .42 * v * snare / np.abs(snare).max() * np.exp(-np.arange(n) / SR * rng.uniform(17, 26))
    for bar, text in bars.items():
        for w in text.split():
            p, *more = w[1:].split("/"); t = b.at(b.START[bar] + float(p.rstrip("'!"))) + feel(); v = .75 * (.45 if "'" in w else 1.25 if "!" in w else 1) * np.exp(rng.normal(0, .12))
            if w[0] == "r":
                end = b.at(b.START[bar] + float(p) + float(more[0])); q = t; k = 0
                while q < end:                            # two hands, one of them lazier
                    b.seat(st, stroke(v * (.35 + .5 * (q - t) / (end - t)) * (1 if k % 2 else .75) * np.exp(rng.normal(0, .15))), q, 1, pan); q += rng.normal(.066, .007); k += 1
            else:
                b.seat(st, stroke(v) if w[0] == "x" else bones.strike(rng, [410, 660, 1180, 1900], [.05, .04, .03, .02], [1, .8, .6, .4], .7, .6, .12) * v * .5, t, 1, pan)
    return st


def piano(phrases, seed=52, pan=.25, shift=0, dead=0.0, even=0.0):
    """A parlour piano that came down the stairs: three strings to a note, no two agreeing, and `dead` hammers only knock.
    Its body carries some notes ten times better than others; even = how much of that the player makes up for."""
    rng = np.random.default_rng(seed); st = stage(); feel = b.Feel(rng, 5, 7, 7)
    ir = b.pot(rng, 85, 5200, 110, .15, lambda q: np.exp(-.5 * (np.log2(q / 210) / .9) ** 2) + .7 * np.exp(-.5 * (np.log2(q / 900) / 1.0) ** 2) + .2 * np.exp(-.5 * (np.log2(q / 3200) / .7) ** 2), .24)
    sour = {}
    for ph in lines(phrases):
        for s, e, nm, mk in ph:
            m = midi(nm) + shift; f = hz(m); t = s + feel(); dur = min(e - s + .12, 2.4) if "." not in mk else .16; v = .72 * np.exp(rng.normal(0, .2)) * (1.25 if "!" in mk else 1)
            if m not in sour: sour[m] = (rng.normal(0, 3), rng.uniform(4, 11), -rng.uniform(5, 22), rng.random() < dead)
            P = int(SR / f * .12); ham = np.hanning(max(8, int(.0022 * SR / (.6 + .5 * v)))); exc = np.r_[ham, np.zeros(P), -.8 * ham] + 0
            exc = exc + .06 * rng.standard_normal(len(exc)); y = 0
            for cents, g in zip(sour[m][:3], (1, .7, .55)):
                y = y + g * b.string(rng, f * 2 ** (cents / 1200), dur, 3.2 * (200 / f) ** .5 * rng.uniform(.8, 1.1), .06, exc, -.35 if m > 52 else -.2, 2 if m < 76 else 1)
            y = y / (np.abs(y).max() + 1e-9) * (.35 if sour[m][3] else 1); n = len(y)
            felt = lowpass(rng.standard_normal(n), 900, 1) * np.exp(-np.arange(n) / SR * 55); y = y + (.9 if sour[m][3] else .35) * felt / np.abs(felt).max()
            y[-min(n, 1500):] *= np.linspace(1, 0, min(n, 1500)) ** 1.5
            z = b.through(np.pad(y, (0, 9000)), ir, .22); z = z * (.45 / np.sqrt(np.mean(z[:, :int(.3 * SR)] ** 2) * 9)) ** even if not sour[m][3] else z
            b.seat(st, z, t, v, pan)
    return st


def deep(phrases):
    keep, b.BOW = b.BOW, [(k, v) for k, v in phrases.items()]
    save, got = b.save_stem, []; b.save_stem = lambda k, x: got.append(x); b.part_bow(); b.save_stem = save; b.BOW = keep
    return got[0]


def own(part, **names):
    """Lets one of the first tune's players play other notes."""
    for k, v in names.items(): setattr(b, k, v)
    save, got = b.save_stem, []; b.save_stem = lambda k, x: got.append(x); part(); b.save_stem = save
    return got[0]


# ================================================================ title: the same crooked tune, much later in the night
def title():
    b.setup("music_title", [4, 4, 4, 4, 4, 4, 4, 6, 4, 4, 4, 4, 4, 4, 4, 5], 60, (4, 8, 12), .59, 21)
    riff = ["G3:1.5 G4:.5 Bb3h:1 -:1", "D4s:1.5 Db4:.5 C4:1 -:1", "F3:1.5 A3:.5 C4:2", "Bb3:.5 A3h:.5 G3:3",
            "C4:1 G4:.5 E4:1.5 -:1", "D4:1.5 Bb3:.5 G3:2", "Db4s:2 F4:.5 Ab3:1.5", "D4x:2 -:2 A3:1 -:1",
            "-:1.5 G3:.5 Bb3:.5 G4:.5 -:1", "-:2 F3:.5 A3:.5 C4:1", "-:3 G4:.5 E4:.5", "Bb3:.5 A3h:.5 G3:3", "Db4s:2 -:1 F4:1", "D4:1 A3:1 -:2", "G3x:2 -:2", "-:1 G4:.5 Bb3:.5 D4:3"]
    return dict(
        banjo=lambda: own(b.part_banjo, RIFF=riff, HARM="G G F G C G Db D G F C G Db D G G".split(), TAPS=(3, 7, 11, 15)),
        saw=lambda: saw({3: "-:2 G4:1 Bb4~:1", 4: "C5:3 E5~:1", 8: "D5:3 F5~:1 E5:2 C5~:2 E5:3 C5~:1 D5:2 Bb4~:2", 12: "-:1 F5:2 Db5~:1 D5:4", 14: "-:1 Bb4:1 A4:1 G4~:4"}),
        bow=lambda: deep({3: "G2:4", 5: "G2:4", 6: "Db2:4", 7: "D2:5", 8: "G2:4", 9: "F2:4", 10: "C2:4", 11: "G2:4", 12: "Db2:4", 13: "D2:4", 14: "G2:7"}),
        bass=lambda: own(b.part_bass, BASS=["-:4"] * 8 + ["G2:3 D2:1", "F2:3 C2:1", "C2:2 G2:2", "G2:4", "Db2s:4", "D2:3 A2:1", "G2:4", "-:5"]),
        bones=lambda: knocks({1: "E3 E3.5'", 3: "N2", 5: "E1.5 R3'", 7: "S0' J4 E4.5 E5", 8: "S0' R2.5'", 9: "T2'", 10: "S0' E3", 11: "R2 R2.5' F3", 12: "S0'", 13: "J2 T3'", 14: "S0'", 15: "N2.5"}, 61, .7),
        bonebar=lambda: bonebar({3: "-:3 F5:.5 D5:.5", 5: "-:3 Bb4:.5 A4:.5", 11: "-:3 G5:.5 F5:.5", 15: "-:2 D5:1 Db5:2"}),
        air=lambda: own(b.part_air, CREAKS=((3, 2.6, .5, 1.0), (7, 3.4, -.6, .8), (13, 2.2, .3, .9))),
    ), dict(banjo=-24, saw=-26, bow=-29, bass=-27, bones=-30, bonebar=-33, air=-35), dict(banjo=.34, saw=.7, bow=.4, bass=.15, bones=.45, bonebar=.6, air=.15)


# ================================================================ world 2: a wedding that never got to the cake
def world_2():
    b.setup("music_world_2", [4, 4, 4, 4, 4, 4, 4, 5, 4, 4, 4, 4] * 2, 78, (4, 8, 12, 16, 20), .60, 22)
    riff = ["D3x:1 -:.5 A3:.5 F4:.5 E4:.5 -:.5 A3:.5", "D4s:.5 Db4:.5 C4:.5 A3:.5 F3:1 -:1", "E3x:1 -:.5 G3:.5 C4:1 -:1", "A3:.5 F3h:.5 D3:1 -:1 A3:1",
            "G3x:1.5 Bb3:.5 D4:.5 Bb3:.5 -:1", "D3:1 -:.5 A3:.5 F4h:.5 E4:.5 D4:1", "Ab3x:1 -:.5 Eb4:.5 C4:1 Ab3:1", "A3:.5 G3:.5 E3:.5 -:.5 A3x:1 -:2",
            "D3.:.5 -:1.5 F3.:.5 -:1.5", "E3.:.5 -:1.5 G3.:.5 -:1.5", "Ab3x:1 -:1 C4:1 Eb4:1", "D3x:2 -:2",
            "D3:1.5 A3:.5 -:2", "-:1.5 F4:.5 D4:.5 A3.:.5 -:1", "E3x:1.5 G3:.5 C4:1 -:1", "D3:1 -:1 A3s:1 F3:1",
            "G3x:1 -:.5 D4:.5 Bb3:.5 G3:.5 -:1", "D3:1 -:.5 A3:.5 F4:.5 E4:.5 D4h:.5 A3:.5", "Ab3x:1 -:.5 Eb4:.5 C4:.5 Ab3:.5 Eb4:1", "A3x:1 -:1 Db4:1 E4:1 -:1",
            "D3x:1 -:.5 A3:.5 F4:.5 E4:.5 -:.5 A3:.5", "E3x:1 -:.5 G3:.5 C4:.5 G3:.5 E3:1", "Ab3x:2 -:1 C4:1", "D3x:4"]
    bass = ["D2:1.5 A2.:.5 D2:1 -:1", "D2:1.5 -:.5 F2:1 E2s:1", "C2:1.5 G2.:.5 C2:1 -:1", "D2:2 A2:1 -:.5 F2.:.5", "G2:1.5 D2.:.5 G2:1 -:1", "D2:1.5 -:.5 A2:1 F2.:1", "Ab2s:2 Eb2:1 Ab2:1", "A2:2 E2:1 A2:1 -:1",
            "D2:.5 -:3.5", "C2:.5 -:2.5 C2.:1", "Ab2s:3 -:1", "D2:2 A2:1 -:1", "D2:3 -:1", "-:2 A2:1 F2.:1", "C2:1.5 G2.:.5 -:2", "D2s:2 A2:2", "G2:1.5 D2.:.5 G2:1 -:1", "D2:2 F2:1 E2.:1", "Ab2s:3 -:1", "A2:3 E2:1 -:1",
            "D2:1.5 A2.:.5 D2:1 -:1", "C2:1.5 G2.:.5 C2:1 -:1", "Ab2s:3 -:1", "D2:4"]
    chords = dict(D=["D3", "A3", "F4"], C=["E3", "G3", "C4"], G=["G3", "Bb3", "D4"], Ab=["Ab3", "C4", "Eb4"], A=["A3", "Db4", "E4"])
    tune = {2: "G4:2 E4~:1 F4:1", 3: "D4:3", 4: "-:.5 D4:1 G4~:.5 Bb4:2 A4:2.5 F4~:1.5", 6: "Ab4:2.5 C5~:.5 Eb5:1 Db5:3 A4~:1.5", 8: "D5!:3 F5~:1 E5:2 C5~:2", 10: "Eb5!:1.5 C5~:.5 Ab4:2 A4:1 F4~:.5 E4~:.5 D4:2",
            14: "E4:3 G4~:1 F4:3", 16: "D4:1 G4~:1 Bb4:2 A4:2 F4~:1 A4~:1", 18: "Ab4:2 Eb5~:2 E5!:1 Db5~:3.6", 20: "F5!:3 E5~:1 D5:1 C5~:1 E5:2", 22: "Eb5!:2 C5~:1 Ab4~:1 A4:.5 F4~:.5 D4:3"}
    rings = {1: "-:2 A5:.5 F5:.5 D5:1", 3: "-:3 F5:.5 E5:.5", 7: "-:3 A5:.5 E5:.5 Db5:1", 9: "-:3 G5:.5 E5:.5", 11: "-:2 A5:.5 F5:.5 D5:1", 12: "D5:1.5 F5:.5 E5:1 D5:1", 13: "A5:1.5 F5:.5 D5:2", 14: "G5:1 E5:1 C5:2", 15: "F5:.5 E5:.5 D5:3",
             17: "-:2 F5:.5 A5:.5 D6:1", 19: "-:3 E5:.5 A5:.5 Db6:1", 21: "-:3 G5:.5 C6:.5", 23: "-:1 A5:.5 F5:.5 D5:2"}
    step = ["S0 P1' R1.5' R2 T2.5' P3' E3.5", "S0 P1' R.5' R2.5 F3 E1'", "S0 P1' R1.5 R2' T2.5' P3' E1.5'", "S0 J1.5' P2' R3 R3.5' E.5"]
    beat = {i: step[i % 4] for i in range(24) if i not in (7, 8, 9, 12, 13, 14, 15, 19, 23)}
    beat |= {7: "S0 J1.5' T2' F3 N3.5", 8: "S0! R1' R1.5' J2.5'", 9: "T0 R1' R1.5 E2.5 E3'", 12: "S0'", 13: "R2' R2.5'", 14: "S0' E3'", 15: "T0' F2.5", 19: "S0 J1.5 T2' R3 R3.33' R3.67' N4'", 23: "S0' N2"}
    note_log("fiddle", tune); note_log("glass", rings)
    return dict(
        banjo=lambda: own(b.part_banjo, RIFF=riff, CHORD=chords, HARM="D D C D G D Ab A D C Ab D".split(), TAPS=(0, 4, 11, 16, 20)),
        bass=lambda: own(b.part_bass, BASS=bass), bones=lambda: knocks(beat, 62, .85),
        fiddle=lambda: fiddle(tune, 63, .30), glass=lambda: glass(rings, 64, -.55),
        bow=lambda: deep({4: "G2:4", 6: "Ab2:4", 7: "A2:4.5", 12: "D2:7.6", 14: "C2:4", 15: "D2:4", 18: "Ab2:4", 19: "A2:4.5", 22: "Ab2:4", 23: "D2:4"}),
        air=lambda: own(b.part_air, CREAKS=((7, 3.4, .5, .8), (9, 2.2, -.6, .7), (13, 1, .3, .6), (19, 3.4, -.4, .8))),
    ), dict(banjo=-26, bass=-24, bones=-25, fiddle=-22.5, glass=-28, bow=-29, air=-39), dict(banjo=.26, bass=.12, bones=.3, fiddle=.34, glass=.55, bow=.35, air=.15)


# ================================================================ the bosses: one tune in layers, each boss sings it in their own voice
def boss():
    b.setup("music_boss", [4] * 28, 108, (8, 16, 24), .57, 23)
    G, E, D, C, F = ["G2:.5 G2.:.5 Bb2:.5 G2.:.5 Db3:.5 C3:.5 Bb2.:.5 G2.:.5", "G2:.5 G2.:.5 Bb2:.5 C3.:.5 Db3:1 D3:1"], "Eb2:.5 Eb2.:.5 G2:.5 Eb2.:.5 Bb2:1 G2.:1", "D2:.5 D2.:.5 A2:.5 D2.:.5 Gb2:1 A2.:1", "C2:.5 C2.:.5 Eb2:.5 C2.:.5 G2:1 Eb2.:1", "Db2s:.5 Db2.:.5 F2:.5 Db2.:.5 Ab2:1 F2.:1"
    bass = [G[0], G[1], E, D, G[0], G[1], F, D] * 2 + [C, C, G[0], G[1], F, F, D, "D2:1 D2:1 Gb2:1 A2:1"] + ["G2:2 -:2", "G2:1 -:3", "Db2s:2 -:2", "D2:1 D2.:.5 D2.:.5 Gb2:1 A2:1"]
    R = dict(G="G3x:.5 G4:.5 Bb3h:.5 G4:.5 C4:.5 G4:.5 Bb3:.5 G4:.5", g="D4s:.5 G4:.5 Db4:.5 C4:.5 G4:.5 Bb3:.5 G3x:1", E="Eb3x:.5 G4:.5 G3:.5 Bb3:.5 G4:.5 Eb4:.5 D4:.5 Bb3:.5", D="D3x:.5 A3:.5 C4:.5 Gb4:.5 D4:.5 C4:.5 A3:.5 Gb3:.5",
             C="C4x:.5 G4:.5 Eb4:.5 G4:.5 G3:.5 C4:.5 Eb4h:.5 G4:.5", F="Db4x:.5 F4:.5 Ab3:.5 F4:.5 Db4s:.5 Ab3:.5 F3:.5 Ab3:.5")
    form = "G g E D G g F D G g E D G g F D C C G g F F D D".split(); riff = [R[k] for k in form] + ["G3x:1 -:3", "-:2 G4:.5 Bb3:.5 G3:1", "Db4x:1 -:3", R["D"]]
    chords = dict(G=["G3", "Bb3", "D4"], E=["Eb3", "G3", "Bb3"], D=["A3", "C4", "Gb4"], C=["G3", "C4", "Eb4"], F=["Ab3", "Db4", "F4"])
    A = ["G4!:1.5 Bb4~:.5 Db5:1 C5~:1", "Bb4:1 G4~:2 -:1", "Eb5!:1.5 D5~:.5 Bb4:1 G4~:1", "A4:1.5 Gb4~:.5 D4:2", "G4!:1.5 Bb4~:.5 Db5:1 C5~:1", "D5:1 F5~:1 D5:1 Bb4~:1", "Db5!:1.5 F5~:.5 Ab5:1 F5~:1", "Gb5:1 D5~:1 A4:1 -:1"]
    Z = ["G4!:.5 Bb4~:.5 D5:.5 G5~:.5 Db5:1 C5~:1", "Bb4:.5 C5~:.5 Bb4~:.5 A4~:.5 G4:1 -:1"] + A[2:]
    M = dict(enumerate(A + Z + ["C5!:3 Eb5~:1", "D5:1 C5~:1 G4:2", "Bb4:3 D5~:1", "C5:1 Bb4~:1 G4:2", "F5!:3 Ab5~:1", "Gb5:1 F5~:1 Db5:2", "A4:1 C5~:1 D5:1 Gb5~:1", "A5!:2 Gb5~:1 D5~:1", "G4:3.5 -:.5", "-:4", "Db5:3.5 -:.5", "D5:2 Gb4~:1.5 -:.5"]))
    note_log("widow", M)
    low = {i: ("S0! P1 T1.5' P2 S2.5' P3 T3.5'" if i % 2 == 0 else "S0 P1 T1.5' S2 P3 J3.5") for i in range(24)} | {7: "S0 P1 S2 J2.5 J3 F3.5'", 15: "S0 P1 S2 J2.5 J3 F3.5'", 23: "S0! S1 S2! S3 T3.5", 24: "S0! N2", 25: "S0 E2.5 E3'", 26: "S0! N2.5", 27: "S0 T1' S2 T2.5' S3 T3.5"}
    rib = {i: "R.5' R1 R1.5' R2.33' R2.67' R3 E3.5" if i % 2 else "R.5 R1.5' R2 R2.5' R3.5 E1' E3'" for i in range(24)} | {24: "E1 E1.5' E3'", 25: "R0 R.33' R.67' R1", 26: "E1 E1.5' E3'", 27: "R0 R.5' R1 R1.5' R2 R2.33' R2.67' R3 R3.33' R3.67'"}
    trot = {i: "S0! S.75' P1 S2 S2.75' P3 T3.5" for i in range(24)} | {25: "T3'", 27: "S0 S.5' S1 S1.5' S2 S2.5' S3 S3.5'"}
    oom = {i: q for i, q in enumerate([{"G": "G2:.5 -:.5 D3.:.5 -:.5 G2:.5 -:.5 D3.:.5 -:.5", "g": "G2:.5 -:.5 D3.:.5 -:.5 Db3:.5 -:.5 D3.:.5 -:.5", "E": "Eb2:.5 -:.5 Bb2.:.5 -:.5 Eb2:.5 -:.5 Bb2.:.5 -:.5", "D": "D2:.5 -:.5 A2.:.5 -:.5 Gb2:.5 -:.5 A2.:.5 -:.5", "C": "C2:.5 -:.5 G2.:.5 -:.5 C2:.5 -:.5 G2.:.5 -:.5", "F": "Db2:.5 -:.5 Ab2.:.5 -:.5 Db2:.5 -:.5 Ab2.:.5 -:.5"}[k] for k in form])}
    chop = {i: "-:.5 {0}.:.5 -:.5 {1}.:.5 -:.5 {0}.:.5 -:.5 {1}.:.5".format(*chords[dict(g="G").get(k, k)][1:]) for i, k in enumerate(form)}
    march = {i: "x0! x.75' x1 x1.5' x2 x2.5' x2.75' x3 o3.5" if i % 2 == 0 else "x0 x.75' x1 x1.5' x2 r3/.9" for i in range(24)} | {24: "x0! r2/1.9", 25: "x0 o2 o3", 26: "x0! r2/1.9", 27: "x0 x1 r2/1.9"}
    icy = {i: "-:2 " + "{0}5:.33 {1}5:.33 {2}5:.34 -:1".format(*[c.rstrip("0123456789") for c in chords[dict(g="G").get(k, k)]]) for i, k in enumerate(form) if i % 2} | {24: "-:1 Db6:.5 Bb5:.5 G5:2", 25: "D6:.5 Db6:.5 Bb5:1 -:2", 26: "-:1 Ab5:.5 F5:.5 Db5:2"}
    cry = {4: "D5:4", 5: "F5:2 D5~:2", 6: "Ab5:4", 7: "Gb5:3.5", 12: "G5:4", 13: "F5:2 D5~:2", 14: "Ab5:4", 15: "A5:3.5", 16: "Eb5:4", 17: "G5:4", 18: "D5:4", 19: "Bb4:3.5", 20: "Db5:4", 21: "F5:4", 22: "Gb5:4", 23: "A5:3.8", 25: "-:1 G5:1 Gb5~:1 F5~:1"}
    duo = lambda *x: sum(b.fold_level(y, g) for y, g in x)
    return dict(
        engine=lambda: duo((own(b.part_bass, BASS=bass), -22), (knocks(low, 71), -22.5), (knocks({i: "E.5' R1.5' E2' R3.5'" for i in range(24)}, 85), -30)),
        banjo=lambda: duo((own(b.part_banjo, RIFF=riff, CHORD=chords, HARM=[dict(g="G").get(k, k) for k in form] + ["G", "G", "F", "D"], TAPS=()), -23), (knocks(rib, 72, .8), -27)),
        duke=lambda: duo((fiddle(M, 73, .15, (120, 3600, .8), -24, .75, .10, 28), -21), (fiddle(M, 74, .3, (170, 4200, .8), -12, .7, .12, 34), -27), (knocks(trot, 75), -27)),
        widow=lambda: duo((fiddle(M, 76, .25, (280, 6500, .8), 0, .5, .2), -21.5), (glass(icy, 77), -29)),
        morell=lambda: duo((horn(M, 78, -.25, -12), -22), (drum(march, 79), -23.5)),
        count=lambda: duo((piano(M, 80, .25), -22.5), (piano(M, 81, .2, -12), -25.5), (piano(oom, 82, .1, dead=.1), -24), (piano(chop, 83, .1, dead=.25), -27)),
        panic=lambda: duo((saw(cry), -26), (knocks({i: "J.5 T1.5 J2.5 T3 F3.5'" for i in range(24)} | {27: "J0 J1 J2 J2.5 J3 J3.5"}, 84, .9), -27)),
    ), None, dict(engine=.10, banjo=.2, duke=.22, widow=.34, morell=.28, count=.24, panic=.4)


# ================================================================ world 3: the regiment is still marching home, nobody knows where that is
def world_3():
    b.setup("music_world_3", [4, 4, 4, 4, 4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 4, 5] + [4] * 8, 82, (8, 16, 20), .645, 31)     # bar eight trips over a beat, bar sixteen looks for its boot
    form = "C C F C A E D G C C F C A D G C E E B E A D G G".split()
    chords = dict(C=["G3", "C4", "Eb4"], F=["Ab3", "C4", "F4"], A=["Ab3", "C4", "Eb4"], E=["G3", "Bb3", "Eb4"], D=["Ab3", "Db4", "F4"], G=["G3", "B3", "D4"], B=["F3", "Bb3", "D4"])
    low = dict(C=("C2", "G2"), F=("F2", "C2"), A=("Ab2", "Eb2"), E=("Eb2", "Bb2"), D=("Db2", "Ab2"), G=("G2", "D2"), B=("Bb2", "F2"))
    bass = [("{0}:1.5 -:.5 {1}.:1 -:1" if i % 4 != 3 else "{0}:1 -:1 {1}.:1 {0}.:.5 -:.5").format(*low[k]) for i, k in enumerate(form)]
    bass[7] = "G2:1 D2.:1 -:1"; bass[15] = "C2:2 -:3"; bass[23] = "G2:1 D2.:1 G2s:1 B2.:1"
    chop = ["-:1 {1}x.:.5 -:1.5 {2}.:.5 -:.5", "-:1 {2}.:.5 -:1 G4:.5 {1}.:.5 -:.5", "-:3 {1}x.:.5 -:.5", "-:1 {1}.:.5 {2}.:.5 -:2"]
    riff = [chop[i % 4].format(*chords[k]) for i, k in enumerate(form)]
    riff[7] = "-:1 B3.:.5 -:1.5"; riff[15] = "-:3 G3.:.5 Eb4h:.5 C4:1"; riff[19] = "-:1.5 G4:.5 Eb4:.5 D4:.5 Bb3:1"; riff[23] = "-:2 F4s:.5 D4:.5 B3:1"
    tune = {0: "G4.:.5 G4.:.5 C5:1.5 Eb5:.5 D5:1", 1: "C5:1 G4:2.4", 2: "Ab4.:.5 Ab4.:.5 C5:1.5 F5:.5 Eb5:1", 3: "D5:1 C5:2.4", 4: "Eb5:1.5 D5:.5 C5:1 Ab4:1", 5: "Bb4:1.5 C5:.5 Bb4:1 G4:1", 6: "Ab4:1.5 F4:.5 Db5:2", 7: "B4:1 G4.:.5",
            8: "G4.:.5 G4.:.5 C5:1.5 Eb5:.5 D5:1", 9: "C5:1 G4:1.5 -:1 Gb5.:.25", 10: "Ab4.:.5 Ab4.:.5 C5:1.5 F5:.5 Eb5:1", 11: "D5:1 C5:2.4", 12: "Eb5:1.5 F5:.5 G5:1 Eb5:1", 13: "F5:1.5 Db5:.5 Ab4:2", 14: "G4:1 B4:1 D5:1.5 B4:.5", 15: "C5:3",
            19: "-:2 Bb3.:.5 Eb4.:.5 G4:1", 21: "-:3 Ab4.:.5 F4.:.5", 23: "-:1 D4.:.5 F4.:.5 B4:1"}
    second = {2: "-:1 Ab4:1.5 -:.5 C5:1", 4: "C5:1.5 Bb4:.5 Ab4:1 Eb4:1", 6: "F4:1.5 Db4:.5 Ab4:2", 8: "-:1 G4:1.5 C5:.5 B4:1", 10: "-:1 Ab4:1.5 Db5:.5 C5:1", 11: "B4:1 G4:2", 12: "C5:1.5 D5:.5 Eb5:1 C5:1", 13: "Db5:1.5 Ab4:.5 F4:2", 14: "D4:1 G4:1 B4:1.5 G4:.5", 15: "Eb4:2.5"}
    boots = {i: ("x0 x1.5' x2 x3'" if i % 4 in (0, 2) else "x0 o1 x2 x2.75' r3/.8" if i % 4 == 1 else "x0' x2 o3") for i in range(24)}
    boots |= {7: "x0 x1! o1.5", 15: "x0 r2/1.8", 16: "r0/1.6 x2'", 17: "x0' o3", 18: "x0' r2/1.8", 19: "x0'", 20: "r0/1.6 x2'", 21: "x0'", 22: "x0' x2' x3'", 23: "r0/3.6"}
    note_log("horn", tune); glove = lambda st: np.array([lowpass(c, 1300, 1) for c in st])      # deep in the horn: falling shells whistle where it would be loudest
    return dict(
        horn=lambda: glove(horn(tune, 91, -.25, 0, 22, 0, 1.5)), second=lambda: glove(horn(second, 92, .35, 0, 88, -19, 2.0)), tuba=lambda: horn({i: t.replace("s:", ":") for i, t in enumerate(bass) if i % 8 not in (3, 6)}, 93, .12, 0, 45, 4, 1.6),
        drum=lambda: drum(boots, 94), bass=lambda: own(b.part_bass, BASS=bass), banjo=lambda: own(b.part_banjo, RIFF=riff, CHORD=chords, HARM=form, TAPS=()),
        saw=lambda: saw({16: "G4:3 Bb4~:1 Eb5:2 D5~:1 C5~:1", 18: "D5:3 Bb4~:1 G4:2.6", 20: "C5:2 Eb5~:2 F5:2 Db5~:2", 22: "D5:2 B4~:2 G4:2.6"}),
        bones=lambda: knocks({i: ["S0 T1.5' S2 P3'", "S0 J1.5' T2 R3 R3.5'", "S0 P1' S2", "S0 T2 E2.5' F3"][i % 4] for i in range(24) if i not in (7, 15)} | {7: "S0 J1! R1.33 E1.67' F2'", 15: "S0 T2' N3 P4' R4.5'"}, 95, .8),
        air=lambda: own(b.part_air, CREAKS=((7, 1.6, .5, .8), (15, 2.4, -.6, 1.0), (19, 2.2, .3, .6))),
    ), dict(horn=-23, second=-27.5, tuba=-29, drum=-29.5, bass=-25, banjo=-28.5, saw=-25.5, bones=-26, air=-38), dict(horn=.36, second=.45, tuba=.3, drum=.34, bass=.12, banjo=.28, saw=.6, bones=.28, air=.15)


# ================================================================ world 4: a waltz for guests who have been dead for a long time
def world_4():
    b.setup("music_world_4", [3] * 19 + [5] + [3] * 24, 114, (4, 12, 20, 28, 36), .56, 32)
    form = "A E A E A A E E D B E A A A C C F B E A F F C C D D E E D A B A D A E E A A E E D B E A".split()
    chords = dict(A=["A3", "C4", "E4"], E=["Ab3", "B3", "E4"], D=["A3", "D4", "F4"], B=["Bb3", "D4", "F4"], C=["G3", "C4", "E4"], F=["A3", "C4", "F4"])
    low = dict(A=("A2", "E2"), E=("E2", "B2"), D=("D2", "A2"), B=("Bb2", "F2"), C=("C3", "G2"), F=("F2", "C3"))
    root = [low[k][i % 2 if i and form[i - 1] == k else 0] for i, k in enumerate(form)]
    left = {i: f"{r}:1.6" for i, r in enumerate(root) if i not in (31, 35)}
    pah = [{i: ("-:1 {0}.:.9 -:.1 {0}.:.8" if i % 4 != 3 else "-:1 {0}.:.9").format(chords[k][j]) for i, k in enumerate(form) if not 28 <= i < 36 or i % 2 == 0} for j in (1, 2)]
    tune = {4: "E5:2 C5:1", 5: "A4:2 B4:.5 C5:.5", 6: "D5:2 B4:1", 7: "Ab4:2.4", 8: "F5:2 D5:1", 9: "Bb4:1 D5:1 F5:1", 10: "E5:1 D5:.5 B4:.5 Ab4:1", 11: "A4:2.5",
            12: "E5:2 C5:1", 13: "A5!:2 G5:1", 14: "G5:2 E5:1", 15: "C5:2 E5:.5 F5:.5", 16: "F5:1 A5:1 C6!:1", 17: "Bb5:2 F5:1", 18: "E5:1 Ab4:1 B4:1", 19: "A4:3",
            36: "E5!:2 C5:1", 37: "A4:2 B4:.5 C5:.5", 38: "D5:2 B4:1", 39: "Ab4:1 B4:1 D5:1", 40: "F5!:2 D5:1", 41: "Bb4:1 D5:1 F5:1", 42: "E5:1 D5:.5 B4:.5 Ab4:1", 43: "A4:2.6"}
    sweet = {20: "A4:1 C5~:1 F5~:1", 21: "E5:2 D5~:1", 22: "C5:1 E5~:1 G5~:1", 23: "E5:2.8", 24: "D5:1 F5~:1 A5~:1", 25: "G5:2 F5~:1", 26: "E5:2 B4~:1", 27: "Ab4:2.6",
             36: "C5:2 A4~:1", 37: "E4:2 E4:1", 38: "B4:2 Ab4~:1", 39: "E4:2.8", 40: "D5:2 A4~:1", 41: "F4:1 Bb4~:1 D5~:1", 42: "B4:1 E4~:2", 43: "A3:2.6"}
    toast = {3: "-:1 E6:.5 B5:1", 11: "-:2 E6:1", 15: "-:1 G5:.5 C6:.5", 19: "-:3 A5:.5 E6:.5 C6:1", 23: "-:1 C6:.5 E6:1", 27: "-:1 D6:.5 B5:.5 Ab5:1", 29: "-:1 A5:1 E5:1", 31: "-:1 C6:.5 A5:.5 E5:1", 33: "-:1 E6:1 C6:1", 35: "B5:1 D6:1 E6:1", 39: "-:2 B5:.5 E6:.5"}
    spoons = {i: ["S0' F1' E2'", "E1 F2'", "S0' J1' E1.5' F2'", "R1 E2 E2.5'"][i % 4] for i in range(4, 44) if not 28 <= i < 36}
    spoons |= {19: "S0 F2' N3 J4'", 28: "R1 R2'", 30: "F1 E2'", 32: "R1' R2 E2.5'", 34: "T0' J1' F2", 35: "N1'", 43: "S0 N1.5'"}
    note_log("piano", tune); note_log("fiddle", {k: v for k, v in sweet.items() if k < 36}); note_log("under", {k: v for k, v in sweet.items() if k >= 36}); note_log("glass", toast)
    return dict(
        piano=lambda: piano(tune, 101, .2, even=.8), left=lambda: piano([left] + pah, 102, -.05, dead=.12, even=.6), fiddle=lambda: fiddle({k: v for k, v in sweet.items() if k < 36}, 103, -.35, press=.42, vib=.24, late=32), under=lambda: fiddle({k: v for k, v in sweet.items() if k >= 36}, 107, -.35, press=.42, vib=.24, late=38), glass=lambda: glass(toast, 104, .6),
        saw=lambda: saw({28: "D5:3 E5~:2 C5~:1 Bb4:3 A4~:2.6", 32: "D5:2 F5~:1 E5:3 E5:2 D5~:1 B4~:2.6"}), bones=lambda: knocks(spoons, 105, .7),
        bass=lambda: own(b.part_bass, BASS=[(f"{r}:2.2" if i % 2 == 0 else f"{r}.:.8") + (" -:.8" if i % 2 == 0 else " -:2.2") for i, r in enumerate(root)]),
        bow=lambda: deep({8: "D2:3", 9: "Bb2:3", 16: "F2:3", 17: "Bb2:3", 28: "D2:3", 29: "A2:3", 30: "Bb2:3", 31: "A2:3", 32: "D2:3", 33: "A2:3", 34: "E2:6", 40: "D2:3", 41: "Bb2:3", 42: "E2:3"}),
        air=lambda: own(b.part_air, CREAKS=((3, 1.5, .5, .8), (19, 3.2, -.5, 1.0), (31, 1.4, .4, .7), (35, 1.6, -.3, .8))),
    ), dict(piano=-22, left=-26, fiddle=-25, under=-30, glass=-30.5, saw=-28.5, bones=-31, bass=-27, bow=-32.5, air=-38), dict(piano=.32, left=.26, fiddle=.5, under=.5, glass=.6, saw=.7, bones=.4, bass=.12, bow=.4, air=.15)


# ================================================================ the credits: for once they play warmly. They nearly make it to the end
def credits_():
    b.setup("music_credits", [4] * 24 + [7], 85, (6, 10, 14, 17, 20), .61, 33)      # beat 96 is second 67.8, when the last line of ui/credits.gd comes to rest
    form = "G D G C G D G C D G C G A D G C D G E D G C D D G".split()
    chords = dict(G=["G3", "B3", "D4"], C=["G3", "C4", "E4"], D=["A3", "D4", "Gb4"], A=["A3", "Db4", "E4"], E=["G3", "B3", "E4"])
    low = dict(G=("G2", "D2"), C=("C2", "G2"), D=("D2", "A2"), A=("A2", "E2"), E=("E2", "B2"))
    bass = ["-:4", "-:2 D2:1 Gb2.:1"] + ["{0}:1.5 {1}.:.5 {0}:1 {1}.:1".format(*low[k]) if i % 2 == 0 else "{0}:1.5 -:.5 {1}:1 {0}.:1".format(*low[k]) for i, k in enumerate(form[2:])]
    bass[13] = "D2:2 A2:1 Gb2.:1"; bass[17] = "G2.:1 B2.:1 D2.:1 B2.:1"; bass[18] = "E2.:1 G2.:1 B2.:1 G2.:1"; bass[19] = "D2.:1 Gb2.:1 A2:1 C3s:1"; bass[22] = "D2:1 E2:1 Gb2:1 A2:1"; bass[23] = "D2:1.5 -:.5 D2:1 D2.:1"; bass[24] = "G2:3 -:4"
    r = ["{0}x:1 -:.5 G4:.5 {2}:.5 {1}h:.5 {2}:.5 G4:.5", "{2}s:.5 {1}:.5 {0}:.5 G4:.5 {1}:.5 {0}x:1 -:.5", "{0}x:1 G4:.5 {1}:.5 {2}x:1 G4:.5 {1}:.5"]
    riff = [r[i % 3].format(*chords[k]) for i, k in enumerate(form)]
    riff[0] = "-:1 D4:.5 B3h:.5 G3:1 G4:.5 B3:.5"; riff[1] = "D4s:.5 E4:.5 D4:.5 B3:.5 A3x:1 -:1"; riff[13] = "D4x:1 -:.5 G4:.5 A3h:.5 C4:.5 D4:1"
    riff[17] = "-:1.5 G4.:.5 -:1.5 G4.:.5"; riff[18] = "-:1.5 G4.:.5 -:1 E4s.:.5 G4.:.5"; riff[19] = "-:2 A3:.5 C4:.5 D4:.5 Gb4s:.5"; riff[23] = "D4x:.5 A3:.5 D4:.5 Gb4:.5 D4x:1 D4x:1"; riff[24] = "G3x:1.6 -:3.9 G4:1.5"
    one = {2: "D5:3 G5~:1", 3: "E5:2 C5~:1 D5~:1", 4: "B4:3 D5~:1", 5: "A4:2.8"}
    last = {20: "D5!:3 G5~:1", 21: "E5:2 C5~:1 E5~:1", 22: "D5:1 C5~:1 B4:1 A4~:1", 23: "Gb4:1 A4~:1 D5!:2"}
    under = {14: "B4:3 D5~:1", 15: "C5:2 G4~:2", 16: "Gb4:2 D4~:2"}
    horns = {6: "D4:1.5 G4.:.5 B4:1 D5:1", 7: "E5:2 C5:1 G4:1", 8: "A4:1.5 B4:.5 C5:1 A4:1", 9: "G4:3"}
    keys = {10: "G5:1 E5:.5 G5:.5 C6!:1 G5:1", 11: "D5:1 B4:.5 D5:.5 G5:2", 12: "E5:1 Db5:.5 E5:.5 A5!:1 G5:1", 13: "Gb5:2 D5:1.5"}
    oom = [{i: "{0}:.8 -:.2 -:1 {1}:.8 -:.2 -:1".format(*low[k]) for i, k in enumerate(form) if 6 <= i < 17 or 20 <= i < 24}] + [{i: "-:1 {0}.:.8 -:.2 -:1 {0}.:.8".format(chords[k][j]) for i, k in enumerate(form) if 6 <= i < 17 or 20 <= i < 24} for j in (1, 2)]
    fall = [{24: "G2!:1.5"}, {24: "B4!:1.2"}, {24: "D5!:1.2"}, {24: "G5!:1.2"}, {24: "-:1.5 F3!:1.5"}, {24: "-:1.5 Gb3!:1.5"}, {24: "-:1.6 Ab3!:1.4"}, {24: "-:1.65 Bb3!:1.4"}, {24: "-:2.6 Db3:.8"}]      # and an elbow
    walk = {17: "T0 E1 T2 E3", 18: "T0 E1 T2 E3 R3.5'", 19: "T0 E1 J2 F3"}
    note_log("fiddle", one | under | last); note_log("horn", horns); note_log("piano", keys)
    return dict(
        banjo=lambda: own(b.part_banjo, RIFF=riff, CHORD=chords, HARM=form, TAPS=(5, 9, 13)), bass=lambda: own(b.part_bass, BASS=bass),
        fiddle=lambda: fiddle(one | under | last | {24: "G5!:1.3 D5~:.4 G4~:.5 C4~:.6"}, 113, .3, vib=.2),
        horn=lambda: horn(horns | {14: "-:2 G4:1 B4:1", 16: "A4:2 C5:2", 20: "G4:2 B4:2", 21: "G4:2 E4:2", 22: "Gb4:2 A4:2", 23: "D4:1 Gb4:1 A4:2", 24: "B4:1.2 Bb4:.35 A4:.35 Ab4:.4 E4:.7"}, 114, -.3),
        piano=lambda: piano([keys, {20: "-:3 B5:.5 D6:.5", 22: "-:3 A5:.5 C6:.5"}], 115, .2, even=.8), crash=lambda: piano(fall, 117, .2), oom=lambda: piano(oom, 116, .05, dead=.06, even=.6),
        saw=lambda: saw({9: "-:2 B4:1 D5~:1 E5:2 G5~:1.6", 14: "D5:3 G5~:1 E5:2 C5~:2 D5:2 A4~:1.8", 20: "G5:3 B5~:1 G5:3.6", 24: "D5:1.6 G4~:2"}),
        glass=lambda: glass({5: "-:2 A5:.5 D6:.5 A5:1", 9: "-:3 G5:.5 B5:.5", 15: "-:2 E6:.5 C6:.5 G5:1", 17: "-:3 D6:1", 18: "-:3 B5:.5 E6:.5", 19: "-:1 A5:.5 D6:1", 24: "-:3.4 D6:.4 Ab5:1"}, 118, -.5),
        bones=lambda: knocks({i: ["S0 P1 T2.5' P3 E3.5'", "S0 R.5' P1 J2 R2.5' P3", "S0 P1' R1.5 T2.5' P3 F3.5'"][i % 3] for i in list(range(2, 17)) + [20, 21, 22]} | walk | {23: "S0 S1 J1.5 S2 T2.5 S3 R3.33 R3.67", 24: "S0! P0 J.33 S1.5! T1.7 P1.95 R2.15 J2.3 R2.45' F2.6 R2.9' E3.1 E3.3' R3.9' R5.5'"}, 119, .85),
        drum=lambda: drum({i: "x0' o1 x2' o3 x3.5'" for i in range(6, 17)} | {19: "r2/1.8", 20: "x0 o1 x2 o3", 21: "x0 o1 x2 x3 x3.5'", 22: "x0 o1 x2 o3", 23: "x0 x1 r2/1.8", 24: "x0! x1.55! x2.05 x2.42 x2.7 x2.92' x3.09' x3.22' x3.32' x3.4'"}, 120),
        air=lambda: own(b.part_air, CREAKS=((1, 2.2, .4, .6), (24, 1.9, -.5, 1.0), (24, 4.4, .4, .7))),
    ), dict(banjo=-24, bass=-24, fiddle=-24, horn=-26, piano=-24.5, crash=-22, oom=-28.5, saw=-27.5, glass=-33, bones=-26.5, drum=-32, air=-40), dict(banjo=.24, bass=.12, fiddle=.34, horn=.36, piano=.3, crash=.34, oom=.26, saw=.6, glass=.55, bones=.28, drum=.34, air=.15), 1.0


# ================================================================ everybody is buried: nobody quite believes it. It stops on the chord the credits begin after
def victory():
    b.setup("music_victory", [4] * 15 + [6], 85, (4, 8, 12), .61, 34)
    form = "G G G D G C G D C G C D G C G D".split(); chords = dict(G=["G3", "B3", "D4"], C=["G3", "C4", "E4"], D=["A3", "D4", "Gb4"])
    riff = ["-:2.5 G3:.5 Bb3h:.5 A3:.5", "G3:1 -:2 Db4s:.5 C4:.5", "Bb3:.5 A3:.5 G3:1 -:2", "-:1 A3:.5 C4:.5 D4:2",
            "G3:1.5 G4:.5 B3h:1 D4:1", "C4x:1.5 G4:.5 E4:1 -:1", "D4:.5 B3:.5 G3:1 -:.5 G4:.5 B3:1", "A3x:1 -:.5 Gb4s:.5 D4:2",
            "C4x:1 -:.5 G4:.5 E4:.5 C4:.5 G3:.5 G4:.5", "D4s:.5 B3:.5 G3:1 -:.5 G4:.5 B3:.5 D4:.5", "C4x:1 -:.5 G4:.5 E4:1 G4:1", "D4x:1 A3:.5 Gb4:.5 D4:1 -:1",
            "G3x:1.5 G4:.5 B3:.5 D4:.5 -:1", "C4:1.5 G4:.5 E4:1 -:1", "B3:.5 D4:.5 G3:1 -:2", "A3:.5 D4:.5 Gb4:1 D4x:3 -:1"]
    bass = ["-:4", "-:4", "-:4", "-:2 D2:2", "G2:3 D2.:1", "C2:3 G2.:1", "G2:3 B2.:1", "D2:3 A2.:1", "C2:2 G2:1 C2.:1", "G2:2 D2:1 G2.:1", "C2:2 E2:1 G2.:1", "D2:2 A2:2", "G2:4", "C2:4", "G2:4", "D2:6"]
    glad = {4: "B4:3 D5~:1", 5: "E5:2 D5~:1 C5~:1", 6: "D5:3 B4~:1", 7: "A4:3.4", 12: "B4:2 D5~:2", 13: "G5:2 E5~:2", 14: "D5:2 B4~:2", 15: "A4:4.6"}
    note_log("fiddle", glad)
    return dict(
        banjo=lambda: own(b.part_banjo, RIFF=riff, CHORD=chords, HARM=form, TAPS=(3, 11)), bass=lambda: own(b.part_bass, BASS=bass), fiddle=lambda: fiddle(glad, 123, .3, press=.45, vib=.22),
        saw=lambda: saw({8: "G4:2 E4~:1 G4~:1 B4:2 D5~:2", 10: "E5:3 C5~:1 D5:3.2"}), horn=lambda: horn({10: "G4:2 E4:2", 11: "Gb4:3", 13: "-:2 C5:1 E5:1", 14: "D5:1.5 G4:2", 15: "Gb4:4"}, 124, -.3),
        bones=lambda: knocks({0: "S.5' R2'", 2: "J2' E3'", 3: "N1.5'"} | {i: ["S0' E2.5' R3'", "S0' P2' E3.5'"][i % 2] for i in range(4, 8)} | {i: ["S0 P1' T2.5' P3'", "S0 P1' R2 E2.5' P3'"][i % 2] for i in range(8, 12)} | {12: "S0' R3'", 13: "S0'", 14: "E3'", 15: "S0' N3' R5'"}, 125, .75),
        glass=lambda: glass({7: "-:2 A5:.5 D6:.5", 11: "-:2 Gb5:.5 A5:.5 D6:1", 15: "-:3.5 A5:.5 D6:1"}, 126, -.5), air=lambda: own(b.part_air, CREAKS=((2, 2.4, .4, .8), (7, 3, -.5, .5), (15, 2.5, .3, .9))),
    ), dict(banjo=-23.5, bass=-26, fiddle=-24.5, saw=-28, horn=-29, bones=-29, glass=-33, air=-37), dict(banjo=.3, bass=.14, fiddle=.4, saw=.65, horn=.42, bones=.4, glass=.6, air=.15), 3.0


# ================================================================ between two worlds: a scale that goes down and down and never gets anywhere
def between():
    b.setup("music_between", [4] * 8, 74, (4,), .58, 35)
    down = {0: "D5:2 C5~:2 Bb4:2 A4~:2 G4:2 F4~:2 E4:2 Eb4~:1.9", 4: "D5:2 Db5~:2 B4:2 Bb4~:2 Ab4:2 G4~:2 F4:2 E4~:1.9"}
    slow = {k: v for k, v in enumerate(["D4:2 C4~:2", "Bb3:2 A3~:2", "G3:2 F3~:2", "E3:2 Eb3~:1.9", "D4:2 Db4~:2", "B3:2 Bb3~:2", "Ab3:2 G3~:2", "F3:2 E3~:1.9"])}
    note_log("fiddle", slow)

    def swell(st, up):
        """Each octave comes in out of nothing at the top, or goes out into nothing at the bottom, every four bars."""
        n = st.shape[1]; q = np.interp(np.arange(n) / SR, [b.at(k) for k in range(37)], np.arange(37)) % 16 / 16; q = signal.sosfiltfilt(signal.butter(1, 3, fs=SR, output="sos"), q)
        return st * (.18 + .82 * (np.sin(q * np.pi / 2) if up else np.cos(q * np.pi / 2)))
    return dict(
        glass=lambda: swell(glass({0: "-:1 D6:2 C6:2 Bb5:2 A5:2 G5:2 F5:2 E5:2 Eb5:1", 4: "-:1 D6:2 Db6:2 B5:2 Bb5:2 Ab5:2 G5:2 F5:2 E5:1"}, 131, -.5), True), saw=lambda: saw(down), fiddle=lambda: swell(fiddle(slow, 132, .35, (170, 4600, .8), press=.45), False),
        bow=lambda: deep({0: "D2:7.6", 2: "G2:4", 3: "E2:3.8", 4: "D2:7.6", 6: "Ab2:4", 7: "E2:3.8"}),
        banjo=lambda: own(b.part_banjo, RIFF=["-:4", "-:2 D4:.5 C4:.5 A3:.5 G3:.5", "F3:1 -:3", "-:4", "-:1 F4:.5 D4:.5 B3:.5 Ab3:.5 F3:1", "-:4", "-:3 C4:.5 Ab3:.5", "G3:.5 E3:.5 D3:1 -:2"], HARM=["G"], TAPS=()),
        bones=lambda: knocks({1: "R3' R3.33' J3.67'", 2: "T0' R.5'", 5: "F0 R.4' R.7' J1 T1.4' R2.1' E3'", 7: "R1' E1.4'"}, 133, .6), air=lambda: own(b.part_air, CREAKS=((3, 1.2, .5, .7), (6, 1.4, -.6, .8))),
    ), dict(glass=-29, saw=-25, fiddle=-25.5, bow=-28, banjo=-29, bones=-31, air=-33), dict(glass=.8, saw=.9, fiddle=.7, bow=.5, banjo=.6, bones=.7, air=.2)


# ================================================================ dead again: nobody makes a fuss. The first two beats are empty, that is where the earth falls
def death(k):
    b.setup(f"music_death_{k}", [4, 4], 84 if k != 2 else 80, (), .61, 40 + k)
    if k == 1:      # the tune begins, and thinks better of it
        return dict(banjo=lambda: own(b.part_banjo, RIFF=["-:2.5 D4s:.5 Db4:.5 C4:.5", "Bb3:.5 A3:.5 -:3"], HARM=["G"], TAPS=()), bones=lambda: knocks({1: "P2' S2.5"}, 141, .8)), dict(banjo=-22, bones=-24), dict(banjo=.3, bones=.4), 1.5, -22
    if k == 2:      # half a salute
        return dict(horn=lambda: horn({0: "-:2.5 G4.:.5 G4.:.5 Db4:.5", 1: "C4:1.3"}, 142, -.2, drunk=2.2), bass=lambda: own(b.part_bass, BASS=["-:4", "-:2 G2:2"]), bones=lambda: knocks({1: "E2.5'"}, 143, .8)), dict(horn=-23, bass=-24, bones=-31), dict(horn=.36, bass=.14, bones=.5), 1.5, -22
    # a shrug: up, down, and the lid
    return dict(bass=lambda: own(b.part_bass, BASS=["-:2.5 Ab2s:.5 -:.5 G2.:.5", "-:4"]), piano=lambda: piano({0: "-:3 Db4.:.5", 1: "-:1 B3:1.4"}, 144, .3), bones=lambda: knocks({1: "J0' N2.5'"}, 145, .8)), dict(bass=-23, piano=-25, bones=-28), dict(bass=.14, piano=.34, bones=.45), 1.5, -22


# ================================================================ whoever stays to the very end: one more bar, badly
def encore():
    b.setup("music_encore", [4, 3, 4, 4], 85, (), .61, 51)      # two beats of nothing first: they are still lying there; then bones are gathered, somebody knocks into the banjo, and counts
    chords = dict(G=["G3", "B3", "D4"], F=["F3", "A3", "C4"])
    return dict(
        bones=lambda: knocks({0: "J1.95' P2.2' R2.75' T2.9' N3.0' E3.6'", 1: "E0.1 E1.0 E1.75 F2.6'", 2: "S0 T1.4 P2.3 J2.45 R3.6", 3: "S0.15 T1.1' N1.5 S2.9! R3.15'"}, 151, .9),
        banjo=lambda: own(b.part_banjo, RIFF=["-:3.2 D3:.3 G3.:.5", "-:2.5 D4s:.5", "G3x:.9 G4:.4 B3:.4 D4:.4 G4:.4 B3:.4 G4:1.1", "F3x:1 -:1.2 G3x:1.8"], CHORD=chords, HARM=["G", "G", "G", "F"], TAPS=()),
        fiddle=lambda: fiddle({1: "-:1.9 A4.:.3 E5.:.25", 2: "-:.3 D5:2.5 G5~:1", 3: "E5:.6 C5~:.5"}, 152, .3, shift=.8, vib=.3, late=60), horn=lambda: horn({2: "-:.9 D4:1.3 G4.:.4 B4:1.2", 3: "G4:.8 Eb4:.4 -:2.2 G4.:.3"}, 153, -.3, late=40, sour=-38, drunk=2.4),
        piano=lambda: piano([{2: "-:.15 G2:1 D2:1 G2:1", 3: "C2:1.2"}, {2: "-:1.1 B3.:.8 -:.2 D4.:.8", 3: "-:.4 F4.:.6"}], 154, .1, dead=.35, even=.6), saw=lambda: saw({2: "-:1.6 G5:1.8 B4~:.6"}),
        bass=lambda: own(b.part_bass, BASS=["-:4", "-:3", "G2:1.2 D2.:.6 A2:1.1 -:1.1", "G2:1 -:3"]),
    ), dict(bones=-25, banjo=-23, fiddle=-24, horn=-25, piano=-26, saw=-30, bass=-25), dict(bones=.3, banjo=.26, fiddle=.36, horn=.38, piano=.32, saw=.6, bass=.12), .7, -21


# ================================================================ the tunes of the four worlds, player by player
# The first layer is what is left while you play dead. The others leave from the last to the second as your health runs out, so the
# bones and the bass string are what is left of the band.
PLAYERS = {
    "b2": dict(room=("bass", "air"), bones=("bones", "bonebar"), banjo=("banjo",), bow=("bow",), saw=("saw",)),
    "world_2": dict(room=("bass", "air"), bones=("bones",), banjo=("banjo",), fiddle=("fiddle",), bow=("bow",), glass=("glass",)),
    "world_3": dict(room=("bass", "air"), bones=("bones",), banjo=("banjo",), tuba=("tuba",), drum=("drum",), horns=("horn", "second"), saw=("saw",)),
    "world_4": dict(room=("bass", "air"), bones=("bones",), piano=("piano", "left"), bow=("bow",), fiddle=("fiddle", "under"), saw=("saw",), glass=("glass",)),
}


def split(name):
    """A layer is what its players add to the finished mix of those who stay longer than they do, and the last one is whatever is still
    missing from the finished tune. So everybody together are that tune, and those who are left sound as if only they had been recorded."""
    setups = {"b2": lambda: b.setup("music_b2", [4, 4, 4, 4, 4, 4, 4, 6, 4, 4, 4, 4] * 2, 86)}
    setups.get(name, lambda: PIECES[name]())(); f = b.NAME; g = json.load(open(os.path.join(WORK, f + ".json")))["gain"]
    with wave_.open(os.path.join(WORK, f + ".wav")) as w: tune = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).T / 32767
    if os.path.exists(whole := os.path.join(OUT, f + ".ogg")):        # what mix() has just made: kept to compare with
        os.makedirs(os.path.join(HERE, "single"), exist_ok=True); os.replace(whole, os.path.join(HERE, "single", f + ".ogg"))
    line = before = 0; layers = list(PLAYERS[name].items())
    for i, (k, who) in enumerate(layers):
        line = line + sum(np.load(os.path.join(WORK, f"line_{f}_{p}.npy")).astype(float) for p in who)
        so_far = b.warm(b.tape(b.fold(line)) * g); so_far = tune if i == len(layers) - 1 else so_far - so_far.mean(1, keepdims=True)
        y = so_far - before; before = so_far; tmp = os.path.join(WORK, f"{f}_{k}.wav"); save_wav(tmp, y)
        ffmpeg("-i", tmp, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "6" if i == 0 else "5", os.path.join(OUT, f"{f}_{k}.ogg"))
        print(f, k, y.shape[1], "samples, LUFS", round(lufs(y), 1), "peak", round(20 * np.log10(np.abs(y).max()), 1), "size", round(os.path.getsize(os.path.join(OUT, f"{f}_{k}.ogg")) / 1e6, 2))


def fold_level(x, want):
    n = b.N; y = x[:, :n] + np.pad(x[:, n:], ((0, 0), (0, 2 * n - x.shape[1])))
    return x * db(want - lufs(y))


b.fold_level = fold_level
# which layers each boss gets, in dB, and how fast; the second half adds the panic
BOSSES = {"duke": (dict(engine=0, banjo=-5, duke=0), .95), "widow": (dict(engine=-3, banjo=-5, widow=0), 1.0), "morell": (dict(engine=-1, banjo=-9, morell=0), 1.02), "count": (dict(engine=-3, banjo=-7, count=0), .92)}


def mix_layers(send):
    """The boss tune stays in layers. Each gets the room and the tape by itself, gently, so that any sum of them holds."""
    rng = np.random.default_rng(47); ir = [room(rng, 1.25, 2600, .011), room(rng, 1.25, 2600, .013)]; N = b.N
    fold = lambda x: x[:, :N] + np.pad(x[:, N:], ((0, 0), (0, 2 * N - x.shape[1])))
    F = np.fft.rfftfreq(N, 1 / SR); eq = (F / 36) ** 2 / (1 + (F / 36) ** 2) / np.sqrt(1 + (F / 9500) ** 4)
    t = np.arange(N) / N; off = sum(a * np.sin(2 * np.pi * (c * t + p)) for c, a, p in ((11, 28, .1), (37, 11, .4), (59, 6.5, .7), (431, .55, .2)))       # one tape for all of them, or they would drift apart
    out = {}
    for k in send:
        x = np.load(os.path.join(WORK, f"raw_{b.NAME}_{k}.npy")).astype(float); m = x.mean(0)
        x = x + send[k] * np.array([signal.fftconvolve(.35 * m + .65 * x[c], ir[c])[:x.shape[1]] for c in (0, 1)])
        y = np.array([map_coordinates(c, [np.arange(N) + off], order=3, mode="grid-wrap") for c in fold(x)]); y = np.fft.irfft(np.fft.rfft(y) * eq, N)
        out[k] = (np.tanh(1.5 * y + .05) - np.tanh(.05)) / 1.5
    return out


def layers_table(out):
    """dB for each layer and each boss, so that every fight is as loud as the rest of the music."""
    table = {}
    for who, (want, speed) in BOSSES.items():
        for half in ("", "_half"):
            g = {k: want.get(k, -80) for k in out}
            if half: g["panic"] = -1.0; g["banjo"] = max(g["banjo"] + 3, -5)
            y = sum(out[k] * db(g[k]) for k in out if g[k] > -60); fix = -20.0 - lufs(y) + (1.0 if half else 0)
            peak = 20 * np.log10(np.abs(y).max()) + fix
            table[who + half] = dict(layers=[round(g[k] + fix, 1) if g[k] > -60 else -80 for k in out], speed=round(speed + (.045 if half else 0), 3), peak=round(peak, 1))
    return table


PIECES = dict(title=title, world_2=world_2, world_3=world_3, world_4=world_4, boss=boss, credits=credits_, victory=victory, between=between, encore=encore, death_1=lambda: death(1), death_2=lambda: death(2), death_3=lambda: death(3))


def main():
    what, who = sys.argv[1], sys.argv[2:]
    if what == "split":
        for name in who or PLAYERS: split(name)
        return
    parts, level, send, *end = PIECES[what]()
    if who == ["mix"] and what != "boss":
        b.LEVEL, b.SEND = level, send; b.mix(*end); return
    if who == ["mix"]:
        out = mix_layers(send); top = max(np.abs(y).max() for y in out.values()); table = layers_table({k: y * db(-3) / top for k, y in out.items()})
        for k, y in out.items():
            y = y * db(-3) / top; tmp = os.path.join(WORK, f"{b.NAME}_{k}.wav"); save_wav(tmp, y - y.mean(1, keepdims=True))
            ffmpeg("-i", tmp, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "5", os.path.join(OUT, f"{b.NAME}_{k}.ogg"))
        json.dump(dict(stems=list(out), table=table, length=b.L, samples=b.N, bars=[round(b.at(s), 3) for s in b.START[:-1]]), open(os.path.join(HERE, "boss_layers.json"), "w"), indent="\t")
        print(json.dumps(table)); return
    for k in parts if who == ["all"] else who:
        b.save_stem(k, parts[k]())


if __name__ == "__main__":
    main()
