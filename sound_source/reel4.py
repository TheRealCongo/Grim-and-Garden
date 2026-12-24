"""Fourth listening reel: eight sounds as they were and as they are now, then the highlights.
Needs the old set in SOUND_WORK/old."""
from synth import *
from check_tools import meter
WORK = os.environ.get("SOUND_WORK", HERE)
PAIRS = [("private_windup_1", "the private's voice"), ("wasp_windup_1", "the wasp's wings"), ("sergeant_whistle_1", "the sergeant's whistle"), ("shell_whistle_1", "a falling shell"),
         ("synergy_1", "two things grow together"), ("menu_buy_1", "buying in the menu"), ("puffer_windup_1", "the puffball fills up"), ("shovel_iron_1", "shovel on iron")]
GROUPS = [
    ("Shovel on stone, wood, earth", "shovel_stone_1 shovel_wood_1 shovel_earth_1", .1, 0),
    ("Footsteps on leaves, mud, stone, planks (turned up)", " ".join(f"step_{g}_{k}" for g in ("earth", "mud", "stone", "planks") for k in (1, 2)), None, 8),
    ("Warnings: turnip, grub, beetle, briarling, bone mole, pallbearer, hog, teapot, butler", " ".join(k + "_windup_1" for k in "turnip grub beetle briarling mole pallbearer hog teapot butler".split()), .0, 0),
    ("Last words: turnip, wasp, private, teapot", "turnip_die_1 wasp_die_1 private_die_1 teapot_die_1", .0, 0),
    ("World: gate slams, tripwire bells, secret found, a new growth, a cursed relic", "gate_shut_1 tripwire_bells_1 secret_found_1 sprout_1 relic_cursed_1", .0, 0),
    ("Duke Rutabaga, the Widow, General Morell and Count Compost arrive", "duke_entrance_1 widow_entrance_1 morell_entrance_1 count_entrance_1", .0, 0),
    ("The descent: the floor cracks, yanked, the hat, landing", "floor_crack_1 yanked_1 hat_drops_in_1 landing_1", .0, 0),
    ("Gerald: a sip, the saucer, his hat, his opinion", "gerald_sip_1 gerald_saucer_1 gerald_hat_pops_off_1 gerald_hm_1", .1, 2),
    ("Menus: move, refused, page, seeds counted (turned up)", "menu_move_1 menu_move_2 menu_refused_1 page_turn_1 seed_count_1 seed_count_2 seed_count_3 seed_count_4", None, 5)]
clock = lambda s: f"{int(round(s, 1)) // 60}:{round(s, 1) % 60:04.1f}"
parts, lines, t = [], [], 0.0


def add(x):
    global t
    parts.append(x); t += len(x) / SR


def find(folder, n):
    x = load(next(p for p in (os.path.join(folder, n + e) for e in (".ogg", ".wav")) if os.path.exists(p)))[0]
    e = np.sqrt(np.convolve(x ** 2, np.ones(882) / 882, "same")); return x[:np.flatnonzero(e > e.max() * db(-42))[-1]]      # tails may touch the next sound


for n, say in PAIRS:
    old, new = find(os.path.join(WORK, "old"), n), find(OUT, n); new = new * db(loudest(old) - loudest(new)); a = t
    add(limit(old, -2.0)); add(np.zeros(int(.28 * SR))); b = t; add(limit(new, -2.0)); add(np.zeros(int(.5 * SR)))
    lines.append(f"{clock(a)} old, {clock(b)} new   {say}")
lines.append("")
add(np.zeros(int(.4 * SR)))
for say, names, gap, up in GROUPS:
    begin = t
    for n in names.split():
        x = find(OUT, n); add(np.r_[fades(limit(x * db(up), -2.0), .001, .03), np.zeros(int(gap * SR) if gap is not None else max(0, int(.34 * SR) - len(x)))])
    lines.append(f"{clock(begin)} to {clock(t)}   {say}"); add(np.zeros(int(.3 * SR)))
x = np.concatenate(parts)
save_wav(os.path.join(WORK, "reel4.wav"), np.array([x, x]))
ffmpeg("-i", os.path.join(WORK, "reel4.wav"), "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "reel4.mp3"))
open(os.path.join(HERE, "reel_times4.txt"), "w", encoding="utf8", newline="\n").write("Grim & Garden, fourth reel: smoother effects (minutes:seconds)\n\n" + "\n".join(lines) + "\n")
print(open(os.path.join(HERE, "reel_times4.txt"), encoding="utf8").read(), f"\n{t:.1f} s, loudness and true peak", meter(os.path.join(HERE, "reel4.mp3")))
