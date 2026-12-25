"""python last_words.py   puts the spoken last words (voices/) into the place where they are spoken, and lets the speaker sink
python last_words.py widow   only hers
python last_words.py check   whether each voice belongs to its speaker, and no two could be the same person"""
import sys
from sfx_core import *
from sfx_heap import gloop
from sfx_world import *
from itertools import combinations
from check_tools import speaker

# room = seconds, darkness, share; sink = when it begins (share of the line) and how dull it is at the end
WHO = dict(
    duke=dict(room=(.7, 2400, .20), sink=(.62, 1500), body=(220, 2.0), top=5.0),
    widow=dict(room=(1.7, 3000, .20), sink=(.85, 4200), body=(210, 1.5), top=2.0),
    morell=dict(room=(.9, 3000, .22), sink=(.55, 1700), body=(260, 0.0), top=0.0),
    count=dict(room=(1.1, 1900, .26), sink=(.35, 1300), body=(180, 2.0), top=3.0),
)


def dull(x, begin, end_hz):
    """The earth closes over it: the top goes first."""
    f, t, Z = signal.stft(x, SR, nperseg=1024, noverlap=768); u = np.clip((t / t[-1] - begin) / (1 - begin), 0, 1)
    cut = 13000 * (end_hz / 13000) ** (u ** 1.3); return signal.istft(Z / np.sqrt(1 + (f[:, None] / cut[None]) ** 6), SR, nperseg=1024, noverlap=768)[1][:len(x)]


def earth(r, who, d):
    """What falls on them, or gives way under them, beside the words and well below them."""
    y = np.zeros(int((d + 2) * SR)); add = lambda t, x, g: put(y, x * db(g - 16 - loudest(x)), t)
    if who == "duke": add(.62 * d, crumbs(r, 1.4, 90, 400, 3800), -19); add(.97 * d, thud(105, 40, .4, 18, 8), -13); add(d + .15, gloop(r, .7, 5, 110, 240), -17)
    if who == "widow": add(.75 * d, crumbs(r, 1.2, 50, 1500, 6000), -26); add(d + .1, tf_noise(r, 1.1, lambda t, f: bump(f, 3000 - 1500 * t, .8)) * np.hanning(int(1.1 * SR)), -29)
    if who == "morell":
        for i, t in enumerate((.60, .77, .94, 1.09)): add(t * d, thud(118 - 9 * i, 55 - 4 * i, .12, 30, 20), -13 - 2.5 * i)        # his boots, further down each time
        add(.7 * d, crumbs(r, 1.4, 70, 500, 3500), -22)
    if who == "count": add(.2 * d, gloop(r, .9, 6, 100, 230), -17); add(.7 * d, gloop(r, 1.1, 8, 90, 210), -14); add(.9 * d, crumbs(r, .8, 40, 500, 2500), -21)
    return y


def speak(who):
    p = WHO[who]
    r = np.random.default_rng(72 + 10 * len(who)); HAND[0] = r
    x = load(os.path.join(HERE, "voices", who + ".wav")).mean(0); x = signal.sosfilt(signal.butter(2, 75, "high", fs=SR, output="sos"), x)
    X = np.fft.rfft(x); F = np.fft.rfftfreq(len(x), 1 / SR); X *= db(p["body"][1] * bump(F, p["body"][0], .8) + p["top"] / (1 + (3200 / np.maximum(F, 1)) ** 3)); x = np.fft.irfft(X, len(x))
    e = np.sqrt(lowpass(x ** 2, 12, 1).clip(1e-9)); x = x * np.clip(e / (e.max() * .35), .001, 9) ** -.3                          # the quiet words come forward
    d = len(x) / SR; x = dull(x, *p["sink"]); x *= db(-16 - loudest(x)); q = np.zeros(int((d + 2) * SR)); put(q, x * np.interp(np.arange(len(x)) / len(x), [0, p["sink"][0], 1], [1, 1, .72]), 0)
    q = q + earth(r, who, d); t60, dark, share = p["room"]; wet = np.array([signal.fftconvolve(q, room(r, t60, dark, .012 + .003 * c))[:len(q)] for c in (0, 1)])
    y = np.array([q, q]) + wet * share * np.sqrt((q ** 2).sum() / (wet[0] ** 2).sum()); y = y * db(-14 - loudest(y)); y = limit(y, -2.0)
    last = np.nonzero(np.abs(y).max(0) > db(-55))[0][-1]; y = np.array([fades(c[:last + 1], .003, .25) for c in y])
    tmp = os.path.join(os.environ.get("SOUND_WORK", HERE), "lw.wav"); save_wav(tmp, y); out = os.path.join(OUT, f"last_words_{who}.ogg")
    ffmpeg("-i", tmp, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "6", out); os.remove(tmp)
    print(who, round(y.shape[1] / SR, 2), "s, loudest", round(loudest(load(out)), 1), "peak", round(20 * np.log10(np.abs(load(out)).max()), 1))


# pitch in Hz, throat in cm: the words can be right and the wrong person says them
FITS = dict(duke=((100, 125), (18, 21)), widow=((172, 215), (13, 15.6)), morell=((112, 140), (16.5, 19)), count=((72, 95), (16.5, 20)))


def apart(a, b):
    """1 = one step in pitch, throat or brightness that anybody hears. The Widow and the General were at 1.2 once, and taken for one person."""
    return float(np.hypot(np.hypot(12 * np.log2(a["pitch"] / b["pitch"]) / 2, np.log(a["throat"] / b["throat"]) / .06), np.log2(a["bright"] / b["bright"]) / .35))


def check():
    them = {who: speaker(os.path.join(OUT, f"last_words_{who}.ogg")) for who in WHO}; fine = True
    for who, m in them.items():
        (lo, hi), (short, long) = FITS[who]; ok = lo <= m["pitch"] <= hi and short <= m["throat"] <= long; fine = fine and ok
        print("ok  " if ok else "NO  ", who, "pitch %(pitch).0f Hz, moves %(moves).1f semitones, throat %(throat).1f cm, brightness %(bright).0f Hz" % m)
    for a, b in combinations(them, 2):
        d = apart(them[a], them[b]); fine = fine and d >= 2; print("ok  " if d >= 2 else "NO  ", a, "and", b, "are", round(d, 1), "apart")
    return fine


if __name__ == "__main__":
    asked = sys.argv[1:]
    for who in [w for w in asked if w in WHO] or ([] if asked else WHO): speak(who)
    sys.exit(0 if check() else 1)
