"""Second listening reel: old B against new B, then the bones on their own."""
from synth import *
import bones, music_b2 as M
from check_tools import meter
parts, lines, t = [], [], 0.0
clock = lambda s: f"{int(round(s, 1)) // 60}:{round(s, 1) % 60:04.1f}"


def add(x, say=None):
    global t
    d = x.shape[1] / SR
    if say:
        lines.append(f"{clock(t)} to {clock(t + d)}   {say}")
    parts.append(x)
    t += d


def quiet(s):
    add(np.zeros((2, int(s * SR))))


old = load(os.path.join(HERE, "music_b.ogg"))[:, int(5.1 * SR):int(17.1 * SR)]
add(np.array([fades(c, 0.03, 0.8) for c in old]), "The OLD music B, 12 seconds of it")
quiet(1.2)
add(np.load(os.path.join(M.WORK, "music_b2_once.npy")), f"The NEW music B, all of it once (the second time round starts at about {clock(t + M.at(M.START[12]))})")
quiet(1.5)
rng = np.random.default_rng(77)
ir = [room(rng, 0.9, 2600, 0.011), room(rng, 0.9, 2600, 0.013)]
for k in bones.KIT:                                     # three strikes each: medium, soft, hard
    n = int((2.35 if k == "spine" else 1.75) * SR)
    x = np.zeros((2, n))
    for q, v in ((0, .75), (.42, .45), (.84, 1.0)) if k != "spine" else ((0, .7), (1.0, 1.0)):
        M.seat(x, bones.play(k, rng, v), q, 1, 0.4 * bones.PAN[k])
    x = x + 0.24 * np.array([signal.fftconvolve(c, i)[:n] for c, i in zip(x, ir)])
    x = np.array([fades(c, 0.0005, 0.1) for c in x])
    add(limit(x * db(-17 - loudest(x)), -2.0), "Bones: " + bones.SAY[k])
    quiet(0.35)
quiet(0.8)
g = np.load(os.path.join(M.WORK, "line_music_b2_bones.npy")).astype(float)[:, :int(M.at(M.START[2]) * SR + 2.9 * SR)]
g = np.array([fades(c, 0.0005, 0.5) for c in g])
add(limit(g * db(-19 - lufs(g)), -2.0), "The bone groove on its own, as it opens the tune")
quiet(0.3)
x = np.hstack(parts)
save_wav(os.path.join(M.WORK, "reel2.wav"), x)
ffmpeg("-i", os.path.join(M.WORK, "reel2.wav"), "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "sample_reel2.mp3"))
with open(os.path.join(HERE, "reel_times2.txt"), "w", encoding="utf8", newline="\n") as f:
    f.write("Grim & Garden, second sample reel (minutes:seconds)\n\n" + "\n".join(lines) +
            "\n\nThe single bones are played medium, soft, hard, and turned up a little compared with the music.\n"
            "In the reel the new tune rings out; music_b2.ogg repeats without a gap.\n")
print(open(os.path.join(HERE, "reel_times2.txt"), encoding="utf8").read())
z = load(os.path.join(HERE, "sample_reel2.mp3"))
print(f"reel {z.shape[1]/SR:.1f} s, peak {20*np.log10(abs(z).max()):.1f}, loudness/true peak {meter(os.path.join(HERE, 'sample_reel2.mp3'))}")
