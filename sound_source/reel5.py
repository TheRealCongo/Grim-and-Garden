"""Fifth listening reel: the title tune, world 2, and the boss tune as each boss sings it."""
import music_b2 as b
from band import *
from check_tools import meter
clock = lambda s: f"{int(round(s, 1)) // 60}:{round(s, 1) % 60:04.1f}"
J = json.load(open(os.path.join(HERE, "boss_layers.json"))); S = {k: load(os.path.join(OUT, f"music_boss_{k}.ogg")) for k in J["stems"]}
parts, text, t = [], [], 0.0


def add(x, say, fade=1.5):
    global t
    x = np.array([fades(c, .02, fade) for c in x]); text.append(f"{clock(t)} to {clock(t + x.shape[1] / SR)}   {say}"); parts.append(np.pad(x, ((0, 0), (0, int(.5 * SR))))); t += parts[-1].shape[1] / SR


def fight(who, bar0, bar1):
    """As the game plays it: layers at their levels, and the speed that also bends the pitch."""
    e = J["table"][who]; x = sum(S[k] * db(g) for k, g in zip(J["stems"], e["layers"]) if g > -60)
    x = x[:, int(b.at(b.START[bar0]) * SR):int(b.at(b.START[bar1]) * SR)]; n = int(x.shape[1] / e["speed"])
    return np.array([np.interp(np.arange(n) * e["speed"], np.arange(x.shape[1]), c) for c in x]) if e["speed"] == 1 else np.array([signal.resample_poly(c, 1000, round(1000 * e["speed"])) for c in x])


title(); x = load(os.path.join(OUT, "music_title.ogg")); add(x[:, int(b.at(b.START[2]) * SR):int(b.at(b.START[12]) * SR)], "title screen: the main tune, alone at night, answered by the saw", 2.5)
world_2(); x = load(os.path.join(HERE, "single", "music_world_2.ogg")); add(x[:, :int(b.at(b.START[12]) * SR)], "world 2, the Bramble Catacombs: fiddle and glassy bones", 2.0)
boss()
for who, say in (("duke", "Duke Rutabaga: a very low fiddle and stamping"), ("widow", "the Widow: the same tune on a high fiddle"), ("morell", "General Morell: muted horn and drill drum"), ("count", "Count Compost: a parlour piano that fell down the stairs")):
    add(fight(who, 0, 8), say, .6)
    if who in ("widow", "count"): add(fight(who + "_half", 16, 24), "    and its second half, when the saw joins in and it speeds up", .6)
x = np.hstack(parts); save_wav(os.path.join(WORK, "reel5.wav"), limit(x, -1.5))
ffmpeg("-i", os.path.join(WORK, "reel5.wav"), "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "reel5.mp3"))
open(os.path.join(HERE, "reel_times5.txt"), "w", encoding="utf8", newline="\n").write("Grim & Garden, fifth reel: new music (minutes:seconds)\n\n" + "\n".join(text) + "\n")
print(open(os.path.join(HERE, "reel_times5.txt"), encoding="utf8").read(), f"\n{t:.1f} s, loudness and true peak", meter(os.path.join(HERE, "reel5.mp3")))
