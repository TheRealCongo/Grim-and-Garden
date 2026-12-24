"""Joins the samples into one listening reel and writes down what is heard when."""
from synth import *
from effects import ORDER
WORK = os.environ.get("SOUND_WORK", os.path.join(HERE, "work"))
SAY = dict(shovel_swing="Shovel swing", shovel_hit_turnip="Shovel hits a turnip (wet thunk)", scoop_mulch="Scooping mulch",
           spray="Spray", play_dead="Play Dead: falls over, hat lands, a last little sigh", composting="Composting: bubbling, growing, healed",
           hurt="Getting hurt", wax_seal="Wax seal earned: stamp and small bells", gourd_burst="Gourd Grenade bursts",
           menu_confirm="Menu confirm: knock on a coffin lid")
parts, lines, t = [], [], 0.0


def add(x, say=None):
    global t
    x = np.atleast_2d(x)
    if x.shape[0] == 1:
        x = np.vstack([x, x])
    if say:
        lines.append(f"{int(t) // 60}:{t % 60:04.1f} to {int(t + x.shape[1] / SR) // 60}:{(t + x.shape[1] / SR) % 60:04.1f}   {say}")
    parts.append(x)
    t += x.shape[1] / SR


def quiet(s):
    add(np.zeros((2, int(s * SR))))


add(np.load(os.path.join(WORK, "music_a_once.npy")), "Music A: crooked music-box waltz")
quiet(1.0)
add(np.load(os.path.join(WORK, "music_b_once.npy")), "Music B: banjo, upright bass, bones and singing saw")
quiet(1.5)
for i, n in enumerate(ORDER):
    if i:
        quiet(0.8)
    add(load(os.path.join(OUT, n + "_1.wav")), f"Effect {i + 1}: {SAY[n]}")
quiet(0.3)
x = np.hstack(parts)
save_wav(os.path.join(WORK, "reel.wav"), x)
ffmpeg("-i", os.path.join(WORK, "reel.wav"), "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "sample_reel.mp3"))
with open(os.path.join(HERE, "reel_times.txt"), "w", encoding="utf8", newline="\n") as f:
    f.write("Grim & Garden sample reel (minutes:seconds)\n\n" + "\n".join(lines) +
            "\n\nIn the reel each tune plays once and rings out. In the game files (music_a.ogg, music_b.ogg)\n"
            "the ringing end is folded into the start, so they repeat without a gap.\n")
print(open(os.path.join(HERE, "reel_times.txt"), encoding="utf8").read())
