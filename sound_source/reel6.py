"""Sixth listening reel: worlds 3 and 4, the end of the game, three deaths, the fall between worlds, and three sounds made rougher.
Needs the old three in SOUND_WORK/before3."""
import music_b2 as b
from band import *
from check_tools import meter
clock = lambda s: f"{int(round(s, 1)) // 60}:{round(s, 1) % 60:04.1f}"
parts, text, t = [], [], 0.0


def add(x, say, fade=1.5, gap=.5, start=.02):
    global t
    x = np.vstack([x, x]) if len(x) == 1 else x; x = np.array([fades(c, start, fade) for c in x])
    if say: text.append(f"{clock(t)} to {clock(t + x.shape[1] / SR)}   {say}")
    parts.append(np.pad(x, ((0, 0), (0, int(gap * SR))))); t += parts[-1].shape[1] / SR


def tune(f, bar0, bar1, say, fade=1.5, gap=.5):
    PIECES[f](); x = load(next(p for p in (os.path.join(d, f"music_{f}.ogg") for d in (os.path.join(HERE, "single"), OUT)) if os.path.exists(p))); z = x.shape[1] if bar1 is None else int(b.at(b.START[bar1]) * SR); add(x[:, int(b.at(b.START[bar0]) * SR):z], say, fade, gap)


tune("world_3", 0, 8, "world 3, the Spore Barracks: the march, on a muted horn that has been drinking")
tune("world_3", 16, 22, "    its middle: the saw is homesick")
tune("world_4", 4, 20, "world 4, the Heap: the waltz, on the piano that fell down the stairs")
tune("world_4", 28, 44, "    the dead guests dance alone, then everybody")
tune("victory", 1, 9, "the final win: nobody quite believes it")
tune("credits", 0, 6, "the credits: for once they play warmly", 1.0)
tune("credits", 16, None, "    Gerald's walk, everybody together, and the last note", .3)
for k, say in ((1, "dead: the tune thinks better of it"), (2, "dead: half a salute"), (3, "dead: a shrug and the lid")):
    PIECES[f"death_{k}"](); x = load(os.path.join(OUT, f"music_death_{k}.ogg")); add(x[:, int(1.6 * SR):], say + " (in the game after the coffin lid)", .3, .3)
tune("between", 0, 4, "between two worlds: down and down")
for n, say in (("tray_block_1", "the butler's tray"), ("shovel_iron_1", "shovel on iron"), ("lantern_notice_1", "a lantern cap notices you")):
    old, new = (load(os.path.join(d, n + ".ogg"))[:1] for d in (os.path.join(WORK, "before3"), OUT)); new = new * db(loudest(old[0]) - loudest(new[0])); a = t
    add(old, "", .05, .25, .001); mid = t; add(new, "", .05, .5, .001); text.append(f"{clock(a)} old, {clock(mid)} new   {say}")
x = np.hstack(parts); save_wav(os.path.join(WORK, "reel6.wav"), limit(x, -1.5))
ffmpeg("-i", os.path.join(WORK, "reel6.wav"), "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "reel6.mp3"))
open(os.path.join(HERE, "reel_times6.txt"), "w", encoding="utf8", newline="\n").write("Grim & Garden, sixth reel: the rest of the music (minutes:seconds)\n\n" + "\n".join(text) + "\n")
print(open(os.path.join(HERE, "reel_times6.txt"), encoding="utf8").read(), f"\n{t:.1f} s, loudness and true peak", meter(os.path.join(HERE, "reel6.mp3")))
