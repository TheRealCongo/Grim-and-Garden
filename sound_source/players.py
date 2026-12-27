"""Recorded instruments for the band: the same notes at the same moments, played from recordings (VSCO 2 Community Edition and VCSL, both CC0).
SOUND_RECORDINGS names the folder that holds `instruments`; without it nothing here can be made again. The recordings are not in the project.

    python band.py <piece> all                                 the computed players, into SOUND_WORK (world 1: python music_b2.py banjo, bass, saw, bow, bones, air)
    python players.py <SOUND_WORK> <new work> <piece>          whoever has a recording is played anew into <new work>, everybody else is copied
    SOUND_WORK=<new work> python band.py <piece> mix           and mixed as ever (world 1: python music_b2.py mix); a world: python band.py split <piece>
    python players_boss.py <SOUND_WORK> <new work> <out>       for the boss tune instead of the last step: every layer as loud as it was

piece: title b2 (world 1) world_2 world_3 world_4 boss between credits victory encore death_2 death_3. The notes are never copied: the tune's own
script plays, and only the hands are changed. `only=horn,bass` makes just these. Banjo, bones, saw, glass and air are always the computed ones."""
import sys, os, re, json, shutil, inspect
SRC = os.path.dirname(os.path.abspath(__file__)); REC = os.path.join(os.environ["SOUND_RECORDINGS"], "instruments"); OLD, NEW = [os.path.abspath(p) for p in sys.argv[1:3]]
os.environ["SOUND_WORK"] = OLD; sys.path.insert(0, SRC); os.chdir(SRC)
import numpy as np
import band as tunes, music_b2 as b, bones
from music_b2 import *

VIOLIN = "VSCO-2-CE/Strings/Solo Violin/Arco Vib"
SOFT = "_p"            # the violin's soft takes
XYLO = "VSCO-2-CE/Percussion/Xylo"
PLUCKED = "VSCO-2-CE/Strings/Solo Contrabass/Pizz"
BOWED = "VSCO-2-CE/Strings/Solo Contrabass/SusVib"
STRETCH = []          # semitones every note was moved, for the report


def level(x, w=.03):
    n = int(w * SR); return np.sqrt(np.convolve((np.atleast_2d(x) ** 2).mean(0), np.ones(n) / n, "same"))


def pitch_of(x, f0):
    """Real pitch in Hz near f0: middle of the frame by frame periods (autocorrelation)."""
    n = 4096; out = []; lo, hi = int(SR / (f0 * 1.09)), int(SR / (f0 / 1.09)) + 2
    x = lowpass(x, min(9000, f0 * 8))
    for i in range(0, len(x) - 2 * n, 1024):
        a = x[i:i + 2 * n]; w = a[:n]
        c = signal.fftconvolve(a, w[::-1], "valid")[:hi + 2]; e = np.cumsum(np.r_[0, a ** 2]); e = np.sqrt((e[n:] - e[:-n])[:hi + 2] * (w @ w)) + 1e-12
        r = c / e; k = lo + r[lo:hi].argmax()
        if 0 < k < len(r) - 1 and r[k] > .6:
            p, q, s = r[k - 1:k + 2]; k = k + .5 * (p - s) / (p - 2 * q + s + 1e-12)
            out.append(SR / k)
    return float(np.median(out)) if len(out) > 3 else f0


def heard_pitch(x, f0):
    """Pitch of a plucked note as the ear takes it: all its partials together, from 60 to 700 ms after the pluck."""
    n = 1 << 17; w = x[int(.06 * SR):int(.7 * SR)]; F = np.abs(np.fft.rfft(w * np.hanning(len(w)), n)); g = f0 * 2 ** (np.arange(-90, 91) / 1200)
    s = sum(np.interp(g * k * n / SR, np.arange(len(F)), np.log(F + 1e-4 * F.max())) for k in range(1, 7)); return float(g[s.argmax()])


def shelve(x, f, gain, high):
    """First order shelf: `gain` dB above (high) or below f."""
    g = db(gain); w = np.tan(np.pi * f / SR)
    lo = signal.lfilter([w / (1 + w)] * 2, [1, -(1 - w) / (1 + w)], x); return lo + g * (x - lo) if high else g * lo + (x - lo)


def speaks(y):
    """Seconds until a stroke has half its weight."""
    e = level(y, .02); body = np.median(e[len(e) // 4:3 * len(e) // 4]); return np.flatnonzero(e > .5 * body)[0] / SR


class Recording:
    def __init__(self, path, octave, plucked):
        core = re.search(r"_([A-G]#?\d)_", os.path.basename(path))[1]; self.name = os.path.basename(path)[:-4]
        x = load_wide(path); x = highpass(x, 28); e = level(x); self.loud = 20 * np.log10(e.max())
        if plucked:
            snap = level(np.array([highpass(c, 250, 3) for c in x]), .004)[:int(.5 * SR)]; a = self.hit = np.flatnonzero(snap > .5 * snap.max())[0]; hold = x[:, a:a + int(.25 * SR)]
            self.at = heard_pitch(x[:, a:].mean(0), hz(midi(core) + 12 * octave)); self.end = x.shape[1]
            y = x[:, a:a + int(.5 * SR)]; top = lambda z: np.array([highpass(c, 250, 3) for c in z]); share = 10 * np.log10((top(y) ** 2).mean() / (y ** 2).mean())
            x = x + (db(np.clip(-14 - share, -4, 7)) - 1) * top(x)                                                            # every take equally bright, or a tune on dull and bright strings limps
            self.ring = 10 * np.log10((x[:, a + int(.6 * SR):a + int(.8 * SR)] ** 2).mean() / (x[:, a:a + int(.2 * SR)] ** 2).mean())
            self.x = x / np.sqrt((hold ** 2).mean()); return
        body = np.median(e[int(1.0 * SR):int(5 * SR)]); self.hit = np.flatnonzero(e > .5 * body)[0]                       # where it is half as loud as it will be
        self.end = np.flatnonzero(e > .55 * body)[-1]                                                                        # where the bow leaves the string
        self.at = pitch_of(x[:, self.hit + int(.3 * SR):self.hit + int(3.5 * SR)].mean(0), hz(midi(core) + 12 * octave))
        self.x = x / body


def hole(r, seconds):
    """How far the tone sinks in the first seconds, in dB: some players turn the bow round in the middle."""
    w = level(r.x[:, r.hit + int(.2 * SR):r.hit + int(seconds * SR)], .12)[2700:-2700]; return 20 * np.log10(np.median(w) / w.min())


def load_wide(path):
    """Both channels, with half the width: he stands in our room, not in theirs."""
    x = ffmpeg("-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-").stdout
    x = np.frombuffer(x, "<f4").reshape(-1, 2).T.astype(float); m, s = x.mean(0), (x[0] - x[1]) / 2
    return np.array([m + .5 * s, m - .5 * s])


def shelf(folder, octave=0, plucked=False, keep=""):
    out = [Recording(os.path.join(REC, folder, f), octave, plucked) for f in sorted(os.listdir(os.path.join(REC, folder))) if f.endswith(".wav") and re.search(keep, f)]
    return [r for r in out if not plucked or r.loud > -39 and r.ring < -4]       # the softest plucks are half noise once they are brought up; an open string booms on among stopped ones


def read(rec, start, semis):
    """Play from sample `start` along a pitch curve (semitones from the recording's own pitch)."""
    pos = start + np.cumsum(2 ** (semis / 12)) - 2 ** (semis[0] / 12)
    return np.array([map_coordinates(c, [pos], order=3, mode="constant") for c in rec.x])


def pick(shelf_, p, last, rng, want=1):
    """The nearest recordings, but never the one that has just been heard."""
    own = lambda r: 12 * np.log2(r.at / 440) + 69
    near = sorted(shelf_, key=lambda r: abs(own(r) - p) + (9 if r.name in last else 0) + rng.uniform(0, .25)); r = near[0]
    STRETCH.append((p - own(r), r.name)); last.append(r.name); del last[:-want]
    return r, p - own(r)


ease = lambda q: np.sin(np.clip(q, 0, 1) * np.pi / 2)


def stroke(shelf_, pitches, starts, c, dur, last, rng, attack=.05, late=.0, own_end=True):
    """One bow stroke over tied notes. c = pitch in semitones for every sample. Each note has its own recording; they change over while the
    finger slides. The end is the recording's own end, bow off and all. late = seconds until it has half its weight, as with the computed bow."""
    n = len(c); y = np.zeros((2, n + int(.6 * SR)))
    for i, p in enumerate(pitches):
        r, _ = pick(shelf_, p, last, rng); own = 12 * np.log2(r.at / 440) + 69
        a = int(max(0, late - attack) * SR) if i == 0 else max(0, int((starts[i] - .01) * SR)); z = n if i == len(pitches) - 1 else min(n, int((starts[i + 1] + .06) * SR))
        begin = max(0, r.hit - int(attack * SR)) if i == 0 else r.hit + int(rng.uniform(.35, .9) * SR)
        s = read(r, begin, c[a:z] - own); m = s.shape[1]
        if i == 0: s *= ease(np.arange(m) / (.012 * SR))
        else: s *= ease(np.arange(m) / (.07 * SR))
        if i < len(pitches) - 1: s *= ease((m - np.arange(m)) / (.07 * SR))
        elif not own_end: s *= ease((m - np.arange(m)) / (.22 * SR))
        else:                                              # over to the end of the recording
            cross = int(.06 * SR); tail = read(r, r.end - cross, np.full(int(.5 * SR) + cross, c[-1] - own)); tail /= max(.4, level(r.x[:, r.end - 3 * cross:r.end - cross]).mean())
            s[:, -cross:] *= ease((cross - np.arange(cross)) / cross); tail[:, :cross] *= ease(np.arange(cross) / cross)
            q = min(tail.shape[1], y.shape[1] - (z - cross)); tail = tail[:, :q] * ease((q - np.arange(q)) / (.05 * SR)); y[:, z - cross:z - cross + q] += tail
        y[:, a:z] += s
    return y


# ---------- the fiddle: tunes.fiddle with its own dice, so that every note keeps its moment, its slide and its weight
def dice(phrases, seed, body, shift, press, vib, late):
    """Everything tunes.fiddle throws for each stroke, in its order: when, how long, the pitch curve, the trembling, when it is heard, how loud."""
    rng = np.random.default_rng(seed); feel = b.Feel(rng, late, 10, 9); lo = body[0]
    b.pot(rng, lo * .7, body[1], 90, .075, lambda q: np.exp(-.5 * (np.log2(q / lo) / body[2]) ** 2) + .8 * np.exp(-.5 * (np.log2(q / (lo * 3.6)) / .9) ** 2) + .45 * np.exp(-.5 * (np.log2(q / (lo * 9)) / .7) ** 2), .16)
    for ph in tunes.lines(phrases):
        strokes = []
        for n in ph:
            if "~" in n[3]: strokes[-1].append(n)
            else: strokes.append([n])
        for run in strokes:
            t0 = run[0][0] + feel(); dur = run[-1][1] - run[0][0] + .22; pitches = [midi(n[2]) + shift for n in run]
            base = float(np.average(pitches, weights=[n[1] - n[0] for n in run])); f = hz(base); force = float(np.clip(rng.normal(press, .1), .25, .85))
            o = highpass(b.bowed_string(rng, f * f / tunes.true_pitch(f), dur, force), 45); n = len(o); t = np.arange(n) / SR      # for its dice, and for when it is heard
            c = np.full(n, pitches[0] - rng.uniform(.3, 1.1)); prev = c[0]; begins = []; depth = np.zeros(n)
            for i, (note, p) in enumerate(zip(run, pitches)):
                a = note[0] - run[0][0] - (.05 if i else 0); g = rng.uniform(.07, .16) if i else rng.uniform(.05, .10); begins.append(a + g / 2)
                s = np.clip((t - a) / g, 0, 1); s = s * s * (3 - 2 * s)
                c = np.where(t >= a, prev + (p + rng.normal(0, .05) * np.exp(-np.maximum(t - a, 0) / .3) - prev) * s, c); prev = p
                depth = np.where(t >= a, vib * rng.uniform(.6, 1.4) * np.clip((t - a - rng.uniform(.18, .4)) / .4, 0, 1), depth)
            tremble = signal.sosfiltfilt(signal.butter(1, 5, fs=SR, output="sos"), depth) * np.sin(2 * np.pi * np.cumsum(rng.uniform(4.6, 5.6) * (1 + .12 * slow_noise(rng, n, 2))) / SR)
            c = c + .03 * slow_noise(rng, n, 6); late_ = speaks(o * np.minimum(1, t / rng.uniform(.03, .09))); b.rosin(rng, n)
            yield t0, dur, pitches, begins, c, tremble, late_, 1.12 if "!" in run[0][3] else rng.uniform(.88, 1.05)


def swell(y, dur): return y * (.82 + .18 * np.sin(np.pi * np.clip(np.arange(y.shape[1]) / SR / dur, 0, 1)))


def fiddle(phrases, seed, pan, body=(260, 6500, .8), shift=0, press=.55, vib=.16, late=20):
    """The fiddle of world 2 as Congo heard it: do not change."""
    mine = np.random.default_rng(seed + 1000); st = tunes.stage(); violin = shelf(VIOLIN, 0, keep="_f"); last = []; log = []
    for t0, dur, pitches, begins, c, _, late_, g in dice(phrases, seed, body, shift, press, vib, late):
        y = swell(stroke(violin, pitches, begins, c, dur, last, mine, late=late_), dur); b.seat(st, y, t0, g, pan); log.append([t0, pitches, begins, late_, speaks(y[:, :len(c)])])
    return shelve(highpass(st, 170), 3000, -5, True), log


# ---------- fiddles for the tunes that go round for minutes: more recordings, more ways to begin
STRICT = [False]          # the tunes made before this rule came must come out as they were heard


class Bank:
    """One player: long notes, short strokes to begin with, and the tone they are given."""
    def __init__(self, longs, shorts, dress):
        self.longs, self.dress, self.used, self.last = longs, dress, {}, []; own = lambda r: 12 * np.log2(r.at / 440) + 69; self.own = own; self.shorts = []; self.spots = {}; self.twice = 0; self.reach = 3.2; self.strict = STRICT[0]
        top = lambda x: 10 * np.log10((highpass(x, 1500, 3) ** 2).mean() / (x ** 2).mean()); share = [top(r.x[:, r.hit + SR // 2:r.hit + 3 * SR].mean(0)) for r in longs]; mid = np.median(share)
        for r, q in zip(longs, share): r.x = np.array([shelve(c, 1500, float(np.clip(.6 * (mid - q), -6, 6)), True) for c in r.x])      # bright and dull strings side by side, but not from one note to the next
        for path, oct_ in shorts:
            core = re.search(r"_([A-G]#?\d)_", os.path.basename(path))[1]; x = highpass(load_wide(path), 28); e = level(x, .015)[:int(.6 * SR)]; q = type("Short", (), {})(); q.name = os.path.basename(path)[:-4]
            q.full = int(e.argmax()); q.on = max(0, int(np.flatnonzero(e > .08 * e.max())[0]) - 200); q.half = int(np.flatnonzero(e > .5 * e.max())[0]); q.at = pitch_of(x[:, q.on:q.on + int(.45 * SR)].mean(0), hz(midi(core) + 12 * oct_)); q.x = x / e.max()
            if 20 * np.log10(e.max()) > -40: self.shorts.append(q)

    def choose(self, among, pitches, rng, lately, rasp=None):
        """Near in pitch, not heard lately, not heard more than the others."""
        cost = lambda r: max(abs(self.own(r) - p) for p in pitches) + (9 if r.name in self.last[-1:] else 1.6 if r.name in self.last[-lately:] else 0) + .22 * self.used.get(r.name, 0) + rng.uniform(0, .3) + (.06 * abs(raspy(r) - rasp) if rasp is not None else 0)
        before = [q for q in self.last if q in {r.name for r in among}][-1:] if self.strict else []       # the last long note, even if a short one came between
        near = [r for r in among if r.name not in before and max(abs(self.own(r) - p) for p in pitches) <= self.reach] or among; r = min(near, key=cost); self.used[r.name] = self.used.get(r.name, 0) + 1; self.last.append(r.name); return r


def shorts(folder): return [(os.path.join(REC, folder, f), 1) for f in sorted(os.listdir(os.path.join(REC, folder))) if f.endswith(".wav")]


_banks = {}


def bank(who):
    if who not in _banks:
        if who == "violin": _banks[who] = Bank(shelf(VIOLIN, 0, keep="_[fp]"), shorts("VSCO-2-CE/Strings/Solo Violin/spic"), lambda y: shelve(shelve(highpass(y, 170), 3000, -8.5, True), 5500, -6, True))      # with the soft notes and short strokes brought up, this is as bright as the fiddle of world 2
        elif who == "horn": _banks[who] = Bank(shelf(HORN + "sus", 1), shorts(HORN + "stac"), None); _banks[who].reach = 7.6      # nothing between C4 and D5
        elif who == "tuba": _banks[who] = Bank(shelf(TUBA + "sus", 1), shorts(TUBA + "stac"), None); _banks[who].reach = 4
        else: _banks[who] = Bank([r for r in shelf(BOWED, 1) + shelf(BOWED.replace("SusVib", "SusNV"), 1) if r.loud > -42], shorts("VSCO-2-CE/Strings/Solo Contrabass/Spic"), lambda y: shelve(y, 150, -11, False))
    return _banks[who]


def slur(k, pitches, starts, c, tremble, dur, rng, late, bright_end):
    """One bow stroke. Notes within reach of one recording stay on it, so a slide is a slide. It begins with a short stroke's beginning or with the
    long note's own, by turns, and goes on in some even stretch of a long note, never the same one."""
    n = len(c); y = np.zeros((2, n + int(.6 * SR))); groups = [[0]]
    for i in range(1, len(pitches)):
        want = [pitches[q] for q in groups[-1]] + [pitches[i]]; groups[-1].append(i) if min(max(abs(k.own(r) - p) for p in want) for r in k.longs) <= 3 else groups.append([i])
    for j, g in enumerate(groups):
        r = k.choose(k.longs, [pitches[i] for i in g], rng, 3); own = k.own(r); STRETCH.append((max((pitches[i] - own for i in g), key=abs), r.name))
        z = n if j == len(groups) - 1 else min(n, int((starts[groups[j + 1][0]] + .06) * SR)); mine = j == 0 and r.name.endswith("_f") and rng.random() < .4 and level(r.x[:, r.hit:r.hit + int(.35 * SR)])[int(.1 * SR):int(.25 * SR)].mean() > .75 and hole(r, max(.7, z / SR)) < 4
        if j == 0 and not mine: q = k.choose(k.shorts, [pitches[0]], rng, 4); lead = min(q.full - q.on, int(.13 * SR))
        a = max(0, int((starts[g[0]] - .01) * SR)) if j else int(max(0, late - .05) * SR) if mine else max(0, int(late * SR) - max(0, q.half - (q.full - lead)))      # half its weight when the computed bow has it
        m = z - a; curve = c[a:z] - own + (tremble[a:z] if "NV" in r.name else .4 * tremble[a:z] if r.name.endswith("_p") else 0)
        if mine: s = read(r, max(0, r.hit - int(.05 * SR)), curve) * ease(np.arange(m) / (.012 * SR))
        else:
            for near in (.8,) * 6 + (1.6,) * 8 + (2.4,) * 8:        # a stretch that has not been heard in this tune yet
                begin, dip = flat(r, m / SR * 2 ** (max(0, curve.max()) / 12) + .1, rng, near)
                if all(abs(begin - v) > .3 * SR for v in k.spots.setdefault(r.name, [])): break
            else: k.twice += 1
            k.spots[r.name].append(begin); s = read(r, begin, curve); e = level(s, min(.4 if r.name[0] == "L" else .25, m / SR)); s = s / np.maximum(e, .3 * np.median(e)) ** .8 / np.median(e) ** .2
            if j == 0:                                     # the short stroke's beginning, then over into the long note
                over = min(m, int(.09 * SR)); u = min(m, lead + over); h = read(q, q.full - lead, c[a:a + u] - (12 * np.log2(q.at / 440) + 69))
                gate = np.ones(m); gate[:u] = ease((np.arange(u) - max(0, lead - int(.04 * SR))) / over); s = s * gate; h = h * ease(np.arange(u) / (.006 * SR)) * ease((u - np.arange(u)) / over); s[:, :u] += 1.15 * h
            else: s *= ease(np.arange(m) / (.07 * SR))
        if j < len(groups) - 1: s = s * ease((m - np.arange(m)) / (.07 * SR))
        elif not bright_end: s = s * ease((m - np.arange(m)) / (.22 * SR))
        else:
            cross = int(.06 * SR); tail = read(r, r.end - cross, np.full(int(.5 * SR) + cross, c[-1] - own)); tail /= max(.4, level(r.x[:, r.end - 3 * cross:r.end - cross]).mean())
            s[:, -cross:] *= ease((cross - np.arange(cross)) / cross); tail[:, :cross] *= ease(np.arange(cross) / cross); q = min(tail.shape[1], y.shape[1] - (z - cross)); tail = tail[:, :q] * ease((q - np.arange(q)) / (.05 * SR)); y[:, z - cross:z - cross + q] += tail
        y[:, a:z] += s
    return y


def strings(phrases, seed, pan, body=(260, 6500, .8), shift=0, press=.55, vib=.16, late=20):
    """tunes.fiddle for every tune but world 2. A line that lies low is played on the double bass; a violin line hands over the strokes it cannot reach."""
    mine = np.random.default_rng(seed + 1000); st = tunes.stage(); log = []; low = np.median([midi(n[2]) + shift for ph in tunes.lines(phrases) for n in ph]) < 55
    all_ = list(dice(phrases, seed, body, shift, press, vib, late))
    for (t0, dur, pitches, begins, c, tremble, late_, g), after in zip(all_, all_[1:] + [None]):
        if after and after[0] - (t0 + dur - .22) < .12:    # the next stroke follows at once: hold this one until that one is heard, or there is a hole at the change of bow
            more = int(np.clip(after[0] + after[6] + .08 - (t0 + dur), 0, .25) * SR); dur += more / SR; c = np.append(c, np.full(more, c[-1])); tremble = np.append(tremble, tremble[-1] * np.linspace(1, 0, more))
        who = "double bass" if low or min(pitches) < 52.5 else "violin"; k = bank(who); before = (list(k.last), dict(k.used), {a: list(v) for a, v in k.spots.items()}, k.twice, mine.bit_generator.state, len(STRETCH)); fix = 0
        for go in range(4):                                # the same stroke again, moved, until it is heard when the computed one is
            y = k.dress(swell(slur(k, pitches, begins, c, tremble, dur, mine, late_ + fix, who == "violin"), dur)); off = speaks(y[:, :len(c)]) - late_
            if abs(off) < .015 or go == 3: break
            fix -= off; k.last[:] = before[0]; k.used = dict(before[1]); k.spots = {a: list(v) for a, v in before[2].items()}; k.twice = before[3]; mine.bit_generator.state = before[4]; del STRETCH[before[5]:]
        body_ = y[:, int(min(.3, dur / 3) * SR):int((dur - .15) * SR)]
        y *= 1 / np.sqrt((body_ ** 2).mean()); b.seat(st, y, t0, g, pan); log.append([t0, pitches, begins, late_, speaks(y[:, :len(c)]), who])
    return st, log


# ---------- the plucked bass: the times and weights of music_b2.part_bass
def bass(lines_):
    rng = np.random.default_rng(42); mine = np.random.default_rng(1042)
    b.pot(rng, 58, 4200, 80, 0.16, lambda q: np.exp(-0.5 * (np.log2(q / 105) / 0.7) ** 2) + 0.9 * np.exp(-0.5 * (np.log2(q / 260) / 0.9) ** 2) + 0.6 * np.exp(-0.5 * (np.log2(q / 1100) / 1.0) ** 2), 0.3)
    feel = b.Feel(rng, 4, 6, 6); st = tunes.stage(); ev = []; low = shelf(PLUCKED, 1, True); last = []
    for i, text in enumerate(lines_):
        for q, nm, d, fl in b.tokens(text):
            v = 0.8 * (1.12 if q == 0 else 0.85) * np.exp(rng.normal(0, 0.16)) * (0.6 if "." in fl else 1); ev.append((max(0.0, b.at(b.START[i] + q) + feel()), midi(nm), v, fl))
    for j, (t, m, v, fl) in enumerate(ev):
        nxt = ev[j + 1][0] if j + 1 < len(ev) else t + 3; dur = min(nxt - t + .12, 3.2) if "." not in fl else .28
        r, move = pick(low, m, last, mine, 3); tm = np.arange(int(dur * SR)) / SR; c = np.full(len(tm), move)
        if "s" in fl: c = c - 2 * (1 - np.clip((tm - .02) / .13, 0, 1)) ** 1.3
        lead = min(r.hit, int(.03 * SR)); c = np.r_[np.full(lead, c[0]), c]; y = read(r, r.hit - lead, c); k = min(y.shape[1], int(.09 * SR)); y[:, -k:] *= np.linspace(1, 0, k) ** 2; y[:, :60] *= np.linspace(0, 1, 60)
        b.seat(st, y[:, max(0, lead - int((t + .012) * SR)):], t + .012 - lead / SR, v, -.02)
    return lowpass(shelve(shelve(st, 150, -11, False), 350, 8, True), 4500, 1), [e[:2] for e in ev]


def weight(y, dur): return np.sqrt((np.atleast_2d(y)[:, int(.4 * SR):int(min(2.5, dur) * SR)] ** 2).mean())


def bow(log, seats, weights=None):
    mine = np.random.default_rng(1043); low = [r for r in shelf(BOWED, 1) + shelf(BOWED.replace("SusVib", "SusNV"), 1) if r.loud > -42]; st = tunes.stage(); last = []; out = []
    for i, ((t0, t1, nm), (g, late_)) in enumerate(zip(log, seats)):
        # if the next one follows at once, this one is held until that one speaks
        late_ = min(late_, .35); n = int((t1 - t0 + (.33 if STRICT[0] and i + 1 < len(log) and log[i + 1][0] - t1 < .1 else .15)) * SR); y = stroke([r for r in low if hole(r, n / SR) < 4.2], [midi(nm)], [0], np.full(n, float(midi(nm))), n / SR, last, mine, .09, late_, own_end=False)      # their basses ring on for seconds; ours end with the bar
        if weights: y *= weight(weights[len(out)], t1 - t0) / weight(shelve(y, 150, -11, False), t1 - t0)                                                                                     # each note as heavy as the computed one; world 2 was heard without this and stays so
        b.seat(st, y, t0, g, .4); out.append([t0, midi(nm), 0, late_, speaks(y[:, :n])])
    return shelve(st, 150, -11, False), out


# ---------- the bone xylophone: a wooden one, struck where bone_bar was struck. The little rib beside each note stays
def xylophone():
    bars = []; last = []; mine = np.random.default_rng(1048); theirs = tunes.bone_bar
    for f in sorted(os.listdir(os.path.join(REC, XYLO))):
        x = load_wide(os.path.join(REC, XYLO, f)).mean(0); e = np.convolve(x ** 2, np.ones(220) / 220, "same"); r = type("Bar", (), {})(); r.hit = max(0, np.flatnonzero(e > .1 * e.max())[0] - 110); r.name = f[:-4]
        F = np.abs(np.fft.rfft(x[r.hit:r.hit + SR // 3] * np.hanning(SR // 3), 1 << 18)); r.at = F.argmax() * SR / (1 << 18); r.x = np.atleast_2d(x); bars.append(r)

    def bar(rng, f, vel):
        old = theirs(rng, f, vel); p = 69 + 12 * np.log2(f / 440); r, move = pick(bars, p, [], mine)
        y = fades(read(r, r.hit, np.full(int(.9 * SR), move))[0], .0006, .1); y = lowpass(y, 1500 + 2500 * min(vel, 1), 1)          # one stroke per bar, a hard one with a sharp beater: dulled, more for a light note
        k = int(.3 * SR); return y * np.sqrt((old[:k] ** 2).mean() / (y[:k] ** 2).mean())
    return bar


# ---------- the saw's part on the violin: soft, alone, with every slide of the saw
def flat(r, seconds, rng, near=.8):
    """A stretch of a long note without a turn of the bow in it. Their soft notes swell for seconds, so this is the middle of a note, not its start."""
    n = int(seconds * SR); e = level(r.x, .15); go = np.arange(r.hit + int(.6 * SR), r.end - n - 4000, SR // 5)
    dip = np.array([20 * np.log10(np.median(e[a:a + n]) / e[a:a + n].min()) for a in go]); ok = go[dip < dip.min() + near]; return int(rng.choice(ok)), float(dip.min())


def saw_on_violin():
    """Runs the saw's own script up to the point where it would sound, and takes its pitch curve and its swells."""
    # half the saw's trembling is kept, on top of the little the player has of their own
    take = []; src = inspect.getsource(saw_script); a, z = "y = np.array([fades(c, 0.02, 0.5) for c in (y, y)])", "seat(st, y, t0, 1, 0.42)"; assert a in src and z in src
    src = src.replace(a, "TAKE.append((t0, ph, log[-len(ph):], pitch + .5 * vib * wave_, level))").replace(z, "pass").replace('save_stem("saw", st)', "pass"); room_ = dict(vars(b), TAKE=take); exec(src, room_); room_["part_saw"]()
    mine = np.random.default_rng(1044); violin = shelf(VIOLIN, 0, keep=SOFT); own = lambda r: 12 * np.log2(r.at / 440) + 69; last = []; st = tunes.stage(); plan = []; dips = []
    for t0, ph, log, pitch, lev in take:
        runs = []
        for q, l in zip(ph, log): runs[-1].append((l[0] - t0, q[2] - t0, midi(q[1]))) if q[3] and runs else runs.append([(l[0] - t0, q[2] - t0, midi(q[1]))])
        out = np.zeros((2, len(pitch)))
        for i, run in enumerate(runs):
            parts = [[run[0]]]                              # one recording for the whole slide where it reaches, or the slide would be two violins
            for q in run[1:]:
                near = min(max(abs(own(r) - m[2]) for m in parts[-1] + [q]) for r in violin); parts[-1].append(q) if near <= 3 else parts.append([q])
            start = max(0, run[0][0] - .06); stop = run[-1][1] + (.10 if i + 1 < len(runs) and runs[i + 1][0][0] - run[-1][1] < .3 else 1.4)
            for j, notes in enumerate(parts):
                r = min(violin, key=lambda r: max(abs(own(r) - m[2]) for m in notes) + (1.5 if r.name in last else 0) + mine.uniform(0, .25)); last[:] = [r.name]; STRETCH.append((max((m[2] - own(r) for m in notes), key=abs), r.name))
                a = start if j == 0 else notes[0][0] - .01; z = min(stop if j == len(parts) - 1 else parts[j + 1][0][0] + .10, len(pitch) / SR); A, Z = int(a * SR), int(z * SR); c = pitch[A:Z] - own(r)
                begin, dip = flat(r, (Z - A) / SR * 2 ** (max(0, c.max()) / 12) + .1, mine); dips.append(dip); y = read(r, begin, c); e = level(y, .5); y = y / np.maximum(e, .3 * np.median(e)) ** .8 / np.median(e) ** .2
                fi, fo = (.09 if j == 0 else .10), (.12 if j == len(parts) - 1 and stop - run[-1][1] < .5 else 1.1 if j == len(parts) - 1 else .10); m = y.shape[1]; y = y * ease(np.arange(m) / (fi * SR)) * ease((m - np.arange(m)) / (fo * SR)); out[:, A:Z] += y
        out = out * (lev / lev.max()) ** .85; b.seat(st, out, t0, 1, .42)
        for l, q in zip(log, ph): plan.append([l[0], [midi(q[1])], [0], q[2] - l[0], bool(q[3])])
    print("        soft violin: the flattest stretch still dips by", round(max(dips), 1), "dB at most, middle", round(float(np.median(dips)), 1)); return shelve(highpass(st, 170), 1800, -10, True), plan      # darker than the wedding fiddle: nobody dances


# ---------- the General's horn and the tuba: tunes.horn throws the dice, sounds unheard, and lends every note its moment, weight, miss and half of its tone
HORN = "VSCO-2-CE/Brass/F Horn/"; TUBA = "VSCO-2-CE/Brass/Tuba/"


def cut_(rec, start, semis):
    """read(), but only the stretch that is needed is worked on."""
    pos = start + np.cumsum(2 ** (semis / 12)) - 2 ** (semis[0] / 12); a = max(0, int(pos[0]) - 200); z = int(pos.max()) + 200
    return np.array([map_coordinates(c[a:z], [pos - a], order=3, mode="constant") for c in rec.x])


def calm(r, seconds, rng, near):
    """flat(), but the level of a recording is worked out only once."""
    if not hasattr(r, "e"): r.e = level(r.x, .15)
    n = int(seconds * SR); go = np.arange(r.hit + int(.4 * SR), max(r.hit + int(.4 * SR) + 1, r.end - n - 4000), SR // 10); dip = np.array([20 * np.log10(np.median(r.e[a:a + n]) / r.e[a:a + n].min()) for a in go]); ok = go[dip < dip.min() + near]; return int(rng.choice(ok)), float(dip.min())


def raspy(r):
    """How much of a sound lies above 1200 Hz, in dB."""
    if isinstance(r, np.ndarray): x = r
    elif hasattr(r, "rasp"): return r.rasp
    else: a = getattr(r, "hit", getattr(r, "on", 0)); x = r.x[:, a:a + SR].mean(0)
    v = 10 * np.log10((highpass(x, 1200, 3) ** 2).mean() / (x ** 2).mean() + 1e-7)
    if not isinstance(r, np.ndarray): r.rasp = v
    return v


def script(part, old, new, take):
    """A player's own script with its last line changed: what it would have seated goes to `take`."""
    src = inspect.getsource(part); assert src.count(old) == 1, old; room_ = dict(vars(tunes), TAKE=take); exec(src.replace(old, new), room_); return room_[part.__name__]


def partials(y, f):
    w = np.atleast_2d(y).mean(0); w = w[int(.03 * SR):]; S = np.abs(np.fft.rfft(w * np.hanning(len(w)), 1 << 17)); k = np.arange(1, max(3, min(17, int(6500 / f)))); at = k * f * (1 << 17) / SR
    return k * f, np.array([np.sqrt((S[int(a * .97):int(a * 1.03) + 2] ** 2).sum()) for a in at])


def tone(y, old, f, share, most=12):
    """Moves the overtones of a recording `share` of the way to the computed note: a note moved far keeps no squeezed or stretched throat, and it is one and the same horn from bottom to top."""
    q, o = partials(old, f); _, n = partials(y, f); o, n = o / np.sqrt((o ** 2).sum()), n / np.sqrt((n ** 2).sum()); g = np.clip(share * 20 * np.log10((o + 1e-4) / (n + 1e-4)), -most, most)
    m = y.shape[1] + 4096; F = np.fft.rfftfreq(m, 1 / SR); G = np.interp(np.log2(np.maximum(F, 20)), np.log2(np.r_[q[0] * .5, q, 12000]), np.r_[g[0], g, min(0, g[-1])]); return np.fft.irfft(np.fft.rfft(y, m) * db(G), m)[:, :y.shape[1]]


def blown(k, m, d, old, rng):
    """One note: tongued like a short note, then over into some even stretch of a long one."""
    n = len(old); t = np.arange(n) / SR; late = speaks(old[None]); fix = 0
    c = m + 12 * np.log2(1 - .06 * np.exp(-t / .03)) + .07 * slow_noise(rng, n, 6) + .10 * np.clip((t - .25) / .3, 0, 1) * np.sin(2 * np.pi * np.cumsum(5.2 * (1 + .2 * slow_noise(rng, n, 3))) / SR)
    rasp = raspy(old); q = k.choose(k.shorts, [m], rng, 5, rasp); lead = min(q.full - q.on, int(.13 * SR)); STRETCH.append((m - k.own(q), q.name)); r = None
    if d > .34:
        r = k.choose(k.longs, [m], rng, 2, rasp)
        for near in (.8,) * 6 + (1.6,) * 8 + (2.4,) * 8:
            begin, _ = calm(r, d * 2 ** (max(0, (c - k.own(r)).max()) / 12) + .1, rng, near)
            if all(abs(begin - v) > .25 * SR for v in k.spots.setdefault(r.name, [])): break
        else: k.twice += 1
        k.spots[r.name].append(begin); STRETCH.append((m - k.own(r), r.name))
    same = lambda x: tone(x, old, hz(m), .7, 14)            # the tongued beginning and the held note get the same colour, each for itself
    short = same(cut_(q, q.full - lead, np.full(int(.3 * SR) if r else n + int(.1 * SR), m - k.own(q)) + np.interp(np.arange(int(.3 * SR) if r else n + int(.1 * SR)), np.arange(n), c - m)))
    if r: held = same(cut_(r, begin, c - k.own(r))); e = level(held, .3); held = held / np.maximum(e, .3 * np.median(e)) ** .7 / np.median(e) ** .3 * (1 + .06 * slow_noise(rng, n, 7)); short = short / level(short, .03).max()
    if r:                                                  # a tongue is a little brighter than the note it starts, not another player
        i = min(lead, short.shape[1] - int(.1 * SR)); more = raspy(short[:, i:i + int(.1 * SR)]) - raspy(held[:, int(.2 * SR):int(.5 * SR)]) - 1.5
        if more > 0: short = shelve(short, 1100, -min(more * 1.2, 12), True)
    for go in range(6):                                    # moved until it is heard when the computed one was
        y = np.zeros((2, n)); a = int((late + fix) * SR) - (q.half - (q.full - lead)); cut = max(0, -a); a = max(0, a); z = n - a
        if r is None: s = short[:, cut:cut + z]; s = np.pad(s, ((0, 0), (0, z - s.shape[1])))
        else:
            over = min(z, int(.08 * SR)); u = min(z, max(1, lead - cut) + over, short.shape[1] - cut); h = short[:, cut:cut + u]; s = held[:, a:].copy()
            gate = np.ones(z); gate[:u] = ease((np.arange(u) - max(0, u - over - int(.03 * SR))) / over); s = s * gate; s[:, :u] += 1.1 * h * ease((u - np.arange(u)) / over)
        y[:, a:] = s * ease(np.arange(z) / (.004 * SR)); off = speaks(y) - late
        if abs(off) < .006 or go == 5: break
        fix -= .8 * off
    y = y * ease((n - np.arange(n)) / (.055 * SR)); i, j = int(.03 * SR), max(int(.1 * SR), n - int(.06 * SR)); return y * np.sqrt((old[i:j] ** 2).mean() / (y[:, i:j] ** 2).mean()), late, speaks(y)


def horn(phrases, seed=50, pan=-.3, shift=0, late=10, sour=0, drunk=1.0):
    mine = np.random.default_rng(seed + 1000); st = tunes.stage(); log = []; notes = []
    script(blow_script, "b.seat(st, fades(lowpass(y, 3000, 1), .006, .05), s + feel(), rng.uniform(.85, 1.1), pan)", "TAKE.append((fades(lowpass(y, 3000, 1), .006, .05), s + feel(), rng.uniform(.85, 1.1), 69 + 12 * np.log2(f / 440), d))", notes)(phrases, seed, pan, shift, late, sour, drunk)
    k = bank("tuba" if np.median([q[3] for q in notes]) < 52 else "horn")
    for old, t, g, m, d in notes: y, a, z = blown(k, m, d, old, mine); b.seat(st, y, t, g, pan); log.append([t, [m], [0], a, z, d])
    return st, log


# ---------- the piano: an upright. Three strings to a note stay three strings, each as far out as it was, and a dead key stays dead
UPRIGHT = "VSCO-2-CE/Keys/Upright Piano"
_keys = []; _knocks = []        # the topmost keys have hardly a string: a hammer and wood


def upright():
    if not _keys:
        for f in sorted(os.listdir(os.path.join(REC, UPRIGHT))):
            g = re.fullmatch(r"Player_dyn(\d)_rr1_(\d+).wav", f)
            if not g: continue
            x = highpass(load_wide(os.path.join(REC, UPRIGHT, f)), 24); e = level(x, .004); r = type("Key", (), {})(); r.hit = max(0, int(np.flatnonzero(e[:SR] > .12 * e[:SR].max())[0]) - 60); r.m = 21 + 2 * int(g[2]); r.dyn = int(g[1]); r.name = f[:-4]; r.x = x / np.sqrt((x[:, r.hit:r.hit + int(.3 * SR)] ** 2).mean()); (_keys if int(g[2]) <= 36 else _knocks).append(r)
    return _keys


def piano(phrases, seed=52, pan=.25, shift=0, dead=0.0, even=0.0):
    mine = np.random.default_rng(seed + 1000); st = tunes.stage(); notes = []; log = []; used, before, last = {}, {}, []
    script(piano_script, "b.seat(st, z, t, v, pan)", "TAKE.append((z, t, v, m, sour[m], dur))", notes)(phrases, seed, pan, shift, dead, even)
    for z, t, v, m, (c0, c1, c2, mute), dur in sorted(notes, key=lambda q: q[1]):
        # the softest high keys are half room: left out
        dyns = (1, 2) if v < .6 and m < 62 else (2, 3); near = [r for r in upright() if abs(r.m - m) <= 3 and r.dyn in dyns and r.name not in last[-1:]] or sorted(upright(), key=lambda r: abs(r.m - m))[:3]
        r = min(near, key=lambda r: .8 * abs(r.m - m) + 3 * (r.name in last[-3:]) + 2 * (before.get(m) == r.name) + .12 * used.get(r.name, 0) + mine.uniform(0, .5)); used[r.name] = used.get(r.name, 0) + 1; before[m] = r.name; last.append(r.name); STRETCH.append((m - r.m, r.name))
        others = [q for q in upright() if q.m == r.m and q is not r]; n = int((dur + .09) * SR); go = r.m - mine.normal(0, .03); y = 0
        for q, cents, g in zip([r] + others, (c0, c1, c2), (1, .55, .4)): y = y + g * cut_(q, q.hit, np.full(n, m + cents / 100 - go))
        tm = np.arange(n) / SR; y = lowpass(y, float(np.clip(5200 * (v / .72) ** 1.2 * mine.uniform(.75, 1.35), 1500, 12000)), 1)
        y = highpass(y, .6 * hz(m), 3)
        y = y * ease((n - np.arange(n)) / (.08 * SR)) * np.minimum(1, np.arange(n) / 40); k = int(min(.3, dur) * SR)
        if mute:                                           # a dead key: the hammer knocks, and far behind it the string still sings
            j = int(.4 * k); h = _knocks[mine.integers(len(_knocks))]; h = lowpass(cut_(h, h.hit, np.full(n, mine.uniform(-7, -3))), 1100, 1); early = int(.045 * SR)
            y = y * np.sqrt((z[:, j:k] ** 2).mean() / (y[:, j:k] ** 2).mean()); left_ = max(0, (z[:, :early] ** 2).mean() - (y[:, :early] ** 2).mean()); y = y + h * np.sqrt(left_ / (h[:, :early] ** 2).mean())
        else: y = y * np.sqrt((z[:, :k] ** 2).mean() / (y[:, :k] ** 2).mean())
        b.seat(st, y, t, v, pan); log.append([t, m, v, bool(mute), r.name, dur])
    return st, log


# ---------- the drill drum: a large frame drum, damped, has its pitch. The bones under the skin still rattle as they did, and the rim is the old one
FRAME = "VCSL/Membranophones/Struck Membranophones/Frame Drum"


def skins(weigh):
    """Stands in for bones.strike while the drum plays: the same dice and the same length, another skin."""
    theirs = bones.strike; mine = np.random.default_rng(1051); takes = {2: [], 3: []}; last = []
    for f in sorted(os.listdir(os.path.join(REC, FRAME))):
        m = re.fullmatch(r"HDrumL_(HitMuted|Hit)_v(\d)_rr\d_Sum.wav", f)
        if m: x = highpass(load_wide(os.path.join(REC, FRAME, f)).mean(0), 45); e = np.abs(x); hit = int(np.flatnonzero(e > .25 * e.max())[0]); takes[int(m[2])].append((f, x[max(0, hit - 30):], m[1] == "Hit"))

    def strike(rng, freqs, *a, **k):
        old = theirs(rng, freqs, *a, **k); f = np.asarray(freqs)
        weigh[0] = 1; strength[0] = a[2]
        if len(f) != 5 or not 85 < f[0] < 99: return old
        v = a[2]; kind = takes[3 if v + mine.normal(0, .08) > .5 else 2]; free = [t for t in kind if t[0] not in last] or kind; name, x, rings = free[mine.integers(len(free))]; last[:] = (last + [name])[-2:]; STRETCH.append((float(12 * np.log2(f[0] / 92)), name))
        move = f[0] / 92 * 2 ** (mine.normal(0, .25) / 12); y = map_coordinates(x, [np.arange(len(old)) * move], order=3, mode="constant"); t = np.arange(len(y)) / SR
        y = y * np.exp(-t / (.046 if rings else .073)) * np.minimum(1, (len(y) - np.arange(len(y))) / 400); y = lowpass(y, float(np.clip(6000 * mine.uniform(.7, 1.4) * (.5 + v), 2500, 14000)), 1); y = shelve(y, 280, -6, True)
        heavy = lambda q: level(np.array([q]), .003).max() / np.abs(q).max(); weigh[0] = float(np.clip(heavy(old) / heavy(y), .4, 2)); return y      # the tune levels by the highest peak; a skin has more body behind its peak than bone
    return strike


SNARE = "VCSL/Membranophones/Struck Membranophones/Snare Drum, Rope Tension"


def rattle():
    """Stands in for the hiss of the bones under the skin: a rope drum's own snares, without its skin."""
    mine = np.random.default_rng(1052); takes = []; last = []
    for d in ("Low", "Hi"):
        for f in sorted(os.listdir(os.path.join(REC, SNARE, d))):
            g = re.search(r"_t?sn_Main_vl(\d)", f)
            if g: x = highpass(load_wide(os.path.join(REC, SNARE, d, f)).mean(0), 700, 2); e = np.abs(x); takes.append((int(g[1]), f, x[max(0, int(np.flatnonzero(e > .2 * e.max())[0]) - 20):]))

    def hiss(noise, *a):
        want = 1 + 3 * min(1, strength[0] / 1.0) + mine.normal(0, .3); _, name, x = min((q for q in takes if q[1] not in last), key=lambda q: abs(q[0] - want) + mine.uniform(0, 1.6)); last[:] = (last + [name])[-6:]
        return lowpass(map_coordinates(x, [np.arange(len(noise)) * mine.uniform(.93, 1.08)], order=3, mode="constant"), float(mine.uniform(5000, 9000)), 1)
    return hiss


strength = [0.0]


# ---------- who has a recording
def run(piece, changes):
    """Lets the tune's own script play, with other hands on the instruments that have a recording."""
    if piece == "b2": b.setup("music_b2", [4, 4, 4, 4, 4, 4, 4, 6, 4, 4, 4, 4] * 2, 86); parts = dict(bass=lambda: caught(b.part_bass), bow=lambda: caught(b.part_bow), bonebar=lambda: caught(b.part_bones, "bonebar"), saw=lambda: caught(b.part_saw))
    else: parts, *_ = tunes.PIECES[piece]()
    STRICT[0] = piece not in ("boss", "between", "victory", "death_2", "b2", "title", "world_2"); name = b.NAME; plan = {}; now = [""]; computed = tunes.fiddle; theirs = dict(bow=b.part_bow, bar=tunes.bone_bar, bass=b.part_bass)

    def caught(part, want=None):
        save, got = b.save_stem, {}; b.save_stem = got.__setitem__; part(); b.save_stem = save; return got[want] if want else list(got.values())[0]

    def fiddler(*a, **k):
        if piece == "world_2": x, plan["fiddle"] = fiddle(*a, **k); return x
        x, log = strings(*a, **k); solo("fiddle", x, log, lambda: computed(*a, **k)); return x

    def solo(k, x, log, old):
        """A boss layer holds several players: each is kept by itself as well, computed and recorded, to be compared."""
        if piece != "boss": plan[now[0]] = log; return
        k = next(q for q in [f"{now[0]}_{k}"] + [f"{now[0]}_{k}_{i}" for i in range(2, 9)] if q not in plan); plan[k] = log; np.save(os.path.join(NEW, f"solo_{k}.npy"), x.astype("f4")); np.save(os.path.join(NEW, f"solo_old_{k}.npy"), old().astype("f4"))

    def plucker():
        x, log = bass(b.BASS)
        if piece != "boss": plan["bass"] = log
        else: solo("bass", x, log, lambda: caught(theirs["bass"]))
        b.save_stem("bass", x)

    def bower():
        """The computed bow plays first, unheard: for its dice, and for when each note is heard."""
        seats, weights, seat, save = [], [], b.seat, b.save_stem; b.seat = lambda buf, x, t, g=1.0, pan=0.0: (seats.append((g, speaks(x))), weights.append(x)); b.save_stem = lambda k, x: None; theirs["bow"](); b.seat, b.save_stem = seat, save
        x, plan["bow"] = bow(json.load(open(os.path.join(OLD, name.replace("music_", "") + "_bow.json"))), seats, None if piece == "world_2" else weights); b.save_stem("bow", x)

    def singer(): x, plan["saw"] = saw_on_violin(); b.save_stem("saw", x)
    tunes.fiddle, b.part_bass, b.part_bow = fiddler, plucker, bower

    def struck():
        """The bone bars are played by their own script: here only the moments and notes are written down."""
        seat, log = b.seat, plan.setdefault("bonebar", []); bar_ = tunes.bone_bar; now = []
        def bar(rng, f, vel): now[:] = [69 + 12 * np.log2(f / 440)]; return bar_(rng, f, vel)
        def seat_(buf, x, t, g=1.0, pan=0.0): (log.append([t, now.pop()]) if now else None); seat(buf, x, t, g, pan)
        b.seat = seat_; tunes.bone_bar = b.bone_bar = bar; x = parts_["bonebar"](); b.seat = seat; tunes.bone_bar = b.bone_bar = bar_; return x
    def drummer(*a, **k):
        weigh = [1]; keep, sit = bones.strike, b.seat; bones.strike = skins(weigh); b.seat = lambda st, y, t, g, pan: sit(st, y, t, g * weigh[0], pan)
        tunes.band, hiss = rattle(), tunes.band; x = beat(*a, **k); tunes.band = hiss; bones.strike, b.seat = keep, sit; solo("drum", x, [], lambda: beat(*a, **k)); return x

    def hornist(*a, **k): x, log = horn(*a, **k); solo("horn", x, log, lambda: blow_script(*a, **k)); return x

    def pianist(*a, **k): x, log = piano(*a, **k); solo("piano", x, log, lambda: piano_script(*a, **k)); return x
    beat, tunes.drum, tunes.horn, tunes.piano = tunes.drum, drummer, hornist, pianist
    mine = ("fiddle", "under", "bass", "bow", "bonebar", "engine", "duke", "widow", "morell", "count", "drum", "horn", "second", "tuba", "piano", "left", "crash", "oom")      # with `only` the other recorded hands stay as they lie there
    who = [k for k in parts if k in mine and k in changes.get("only", k).split(",")]
    parts_ = dict(parts)
    if "bonebar" in who: tunes.bone_bar = b.bone_bar = xylophone(); parts["bonebar"] = struck
    if changes.get("saw") == "violin": b.part_saw = singer; who.append("saw")
    os.makedirs(NEW, exist_ok=True)
    for f in os.listdir(OLD):
        m = re.fullmatch(f"raw_{name}_(\\w+).npy", f)
        if m and m[1] in LEVELS(piece) and m[1] not in who and m[1] not in mine or f.startswith(name.replace("music_", "") + "_") and f.endswith(".json"): shutil.copy(os.path.join(OLD, f), NEW)
    for k in who:
        now[0] = k; n = len(STRETCH); x = parts[k](); np.save(os.path.join(NEW, f"raw_{name}_{k}.npy"), x.astype("f4")); s = np.array([q[0] for q in STRETCH[n:]] or [0])
        print(k, len(s), "notes; moved by at most", round(np.abs(s).max(), 2), "semitones, middle", round(np.median(np.abs(s)), 2), "; same recording twice in a row:", sum(p[1] == q[1] for p, q in zip(STRETCH[n:], STRETCH[n + 1:])), "; different recordings:", len({q[1] for q in STRETCH[n:]}))
    for w, k in _banks.items(): print("       ", w, "took a stretch it had used before", k.twice, "times out of", sum(map(len, k.spots.values())))
    json.dump(STRETCH, open(os.path.join(NEW, f"used_{piece}.json"), "w"), default=float); json.dump(plan, open(os.path.join(NEW, f"plan_{piece}.json"), "w"), default=float)


LEVELS = lambda piece: set(b.LEVEL) if piece == "b2" else set(tunes.PIECES[piece]()[1] or tunes.PIECES[piece]()[2])
saw_script, blow_script, piano_script = b.part_saw, tunes.horn, tunes.piano
if __name__ == "__main__":
    more = sys.argv[3:]; run(next(a for a in more if "=" not in a), dict(a.split("=") for a in more if "=" in a))
