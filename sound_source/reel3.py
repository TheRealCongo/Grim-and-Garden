"""Third listening reel: the most characteristic effects, grouped. Taken from the finished files."""
from synth import *
from check_tools import meter
WORK = os.environ.get("SOUND_WORK", HERE)
GROUPS = [
    ("Shovel on stone, wood, earth, iron", "shovel_stone_1 shovel_wood_1 shovel_earth_1 shovel_iron_1", .12, 0),
    ("Footsteps on leaves, mud, stone, planks, tile, cutlery (turned up; much quieter in the game)", " ".join(f"step_{g}_{k}" for g in ("earth", "mud", "stone", "planks", "tile", "cutlery") for k in (1, 2)), None, 9),
    ("Warnings, world 1: turnip, grub, puffball, wasp, beetle", " ".join(k + "_windup_1" for k in "turnip grub puffer wasp beetle".split()), .22, 0),
    ("Warnings, world 2: briarling, needler, bone mole, pallbearer", " ".join(k + "_windup_1" for k in "briarling needler mole pallbearer".split()), .22, 0),
    ("Warnings, world 3: private, mortar, hog, sergeant", " ".join(k + "_windup_1" for k in "private mortar hog sergeant".split()), .22, 0),
    ("Warnings, world 4: heapling, teapot, tailcoat, butler", " ".join(k + "_windup_1" for k in "heapling teapot tailcoat butler".split()), .22, 0),
    ("Last words: turnip, wasp, private, hog, teapot", "turnip_die_1 wasp_die_1 private_die_1 hog_die_1 teapot_die_1", .15, 0),
    ("World: gate slams, tripwire bells, shell whistles and is batted back, secret found, mini dungeon cleared", "gate_shut_1 tripwire_bells_1 shell_whistle_1 shell_batted_1 secret_found_1 dungeon_clear_1", .08, 0),
    ("Duke Rutabaga arrives", "duke_entrance_1", .2, 0), ("The Widow stops weeping", "widow_entrance_1", .2, 0),
    ("General Morell arrives; his salute to the fallen", "morell_entrance_1 morell_last_post_1", .2, 0), ("Count Compost arrives, and inhales", "count_entrance_1 count_inhale_1", .1, 0),
    ("The descent: the floor cracks, the Widow's arm, the marching hands, the Count's hand, yanked, the hat, landing", "floor_crack_1 grab_widow_1 grab_morell_1 grab_count_1 yanked_1 hat_drops_in_1 landing_1", .1, 0),
    ("Gerald: a sip, the saucer, his hat, his opinion", "gerald_sip_1 gerald_saucer_1 gerald_hat_pops_off_1 gerald_hm_1", .25, 3),
    ("Menus: move, refused, buy, page, seeds counted (turned up)", "menu_move_1 menu_move_2 menu_refused_1 menu_buy_1 page_turn_1 seed_count_1 seed_count_2 seed_count_3 seed_count_4", .1, 5)]
clock = lambda s: f"{int(round(s, 1)) // 60}:{round(s, 1) % 60:04.1f}"
parts, lines, t = [], [], 0.0
for say, names, gap, up in GROUPS:
    begin = t
    for n in names.split():
        x = load(os.path.join(OUT, n + ".wav"))[0]
        g = np.zeros(int(gap * SR)) if gap is not None else np.zeros(max(0, int(.36 * SR) - len(x)))      # steps at walking pace
        x = np.r_[limit(x * db(up), -2.0), g]; parts.append(x); t += len(x) / SR
    lines.append(f"{clock(begin)} to {clock(t)}   {say}")
    x = np.zeros(int(.42 * SR)); parts.append(x); t += len(x) / SR
x = np.concatenate(parts)
save_wav(os.path.join(WORK, "reel3.wav"), np.array([x, x]))
ffmpeg("-i", os.path.join(WORK, "reel3.wav"), "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "reel3.mp3"))
open(os.path.join(HERE, "reel_times3.txt"), "w", encoding="utf8", newline="\n").write("Grim & Garden, third reel: effects (minutes:seconds)\n\n" + "\n".join(lines) + "\n")
print(open(os.path.join(HERE, "reel_times3.txt"), encoding="utf8").read(), f"\n{t:.1f} s, loudness and true peak", meter(os.path.join(HERE, "reel3.mp3")))
