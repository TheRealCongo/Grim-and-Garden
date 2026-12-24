"""python make_sfx.py player|vermin|world|boss|heap|descent|gerald|menu|loops   makes that group
python make_sfx.py json   writes sound/sounds.json from all of them"""
import sys
from sfx_core import *
GROUPS = ("player", "vermin", "world", "boss", "heap", "descent", "gerald", "menu", "loops")


ORDER = {"clock_tick": "alternate", "seed_count": "climb"}
WARNINGS = ("widow_aim", "duke_rise_warning", "morell_horn_breath", "geyser_hiss", "eye_warn", "lantern_notice", "cocoon_fuse", "shell_whistle", "count_rise_warning", "count_inhale", "count_toast", "host_looks_up")
is_warning = lambda n: n.endswith("_windup") or n in WARNINGS

PROWL_DB = 3.0                                                       # loud enough to be heard over the bass from half a screen away
LAYERS = json.load(open(os.path.join(HERE, "boss_layers.json")))     # from band.py: the bosses share one tune, in layers
MUSIC = {
    "title": dict(takes=["music_title.ogg"], when="the title screen, the bench and the settings"),
    "world_1": dict(takes=["music_b2_room.ogg", "music_b2_band.ogg"], layers=[0, 0], lying=[0, -80], when="The Loam Grotto"),
    "world_2": dict(takes=["music_world_2_room.ogg", "music_world_2_band.ogg"], layers=[0, 0], lying=[0, -80], when="The Bramble Catacombs"),
    "world_3": dict(takes=["music_world_3_room.ogg", "music_world_3_band.ogg"], layers=[0, 0], lying=[0, -80], when="The Spore Barracks"),
    "world_4": dict(takes=["music_world_4_room.ogg", "music_world_4_band.ogg"], layers=[0, 0], lying=[0, -80], when="The Heap"),
    "victory": dict(takes=["music_victory.ogg"], loop=False, when="the golden victory scene; it stops on the chord that the credits begin after"),
    "credits": dict(takes=["music_credits.ogg"], loop=False, when="the credits; the band falls over when the last line comes to rest"),
    "encore": dict(takes=["music_encore.ogg"], loop=False, when="after the credits, for whoever did not hurry them: one more bar, badly; two beats of silence first"),
    "death": dict(takes=[f"music_death_{k}.ogg" for k in (1, 2, 3)], loop=False, when="the obituary: one of three"),
    "between": dict(takes=["music_between.ogg"], when="the in-between screen, over the ambience of the same name"),
} | {f"boss_{b}{h}": dict(takes=[f"music_boss_{k}.ogg" for k in LAYERS["stems"]], layers=LAYERS["table"][b + h]["layers"], speed=LAYERS["table"][b + h]["speed"], when=f"{w}{', from half health on' if h else ''}") for b, w in dict(duke="Duke Rutabaga", widow="the Widow", morell="General Morell", count="Count Compost").items() for h in ("", "_half")}


def members(group):
    """Imports a group and says which sounds it brought; groups it leans on come first and are not counted."""
    for first in {"heap": ("world", "boss"), "descent": ("world", "boss", "heap"), "gerald": ("world", "boss", "heap"), "loops": ("boss",)}.get(group, ()): __import__("sfx_" + first)
    before = set(BOOK); __import__("sfx_" + group); return [n for n in BOOK if n not in before]


def everything():
    owner = {}
    for g in GROUPS:
        for n in members(g): owner[n] = g
    return owner


def files(name):
    e = BOOK[name]
    return [name + ".ogg"] if e.get("loop") else [next(f for x in (".ogg", ".wav") if os.path.exists(os.path.join(OUT, f := f"{name}_{k + 1}{x}"))) for k in range(e["takes"])]


if __name__ == "__main__":
    if sys.argv[1] != "json":
        names = members(sys.argv[1])
        names = [n for n in names if n in sys.argv[2:]] if len(sys.argv) > 2 else names
        for n in names:
            if BOOK[n].get("loop"): sys.modules["sfx_loops"].build_loop(n)
            elif BOOK[n]["fn"]: build([n])
        print(sys.argv[1], len(names), "sounds")
    else:
        owner = everything(); out = {}
        for n, g in owner.items():
            e = BOOK[n]; fs = files(n)
            secs = [load(os.path.join(OUT, f)).shape[1] / SR for f in fs]
            out[n] = dict(group=g, takes=fs, volume_db=e["vol"], pitch=[round(1 - e["pitch"], 3), round(1 + e["pitch"], 3)], max_at_once=e["voices"], loop=bool(e.get("loop")),
                          seconds=round(max(secs), 2), when=e["when"])
            if not e.get("loop"):                                     # short clicks were not squashed to full loudness: the game turns them up a little
                xs = [load(os.path.join(OUT, f))[0] for f in fs]; short = np.mean([e["db"] - loudest(x) for x in xs]); peak = max(20 * np.log10(np.abs(x).max()) for x in xs)
                if short > 1: out[n]["volume_db"] = round(float(e["vol"] + max(0, min(short, 1 - peak - e["vol"]))), 1)
            if e["fit"]: out[n]["move_seconds"] = e["fit"]
            if is_warning(n): out[n]["warning"] = True                 # heard over everything else
            if n in ORDER: out[n]["order"] = ORDER[n]
        for n in [n for n in out if n.startswith("step_")]:           # the same steps, but somebody else's
            out["prowl_" + n[5:]] = out[n] | dict(group="vermin", volume_db=PROWL_DB, max_at_once=6, when="vermin walking near you while you play dead, on the same ground as " + n)
        for n, e in MUSIC.items():
            out["music_" + n] = dict(group="music", takes=[], volume_db=0.0, loop=True, when="") | e
        for f in {f for v in out.values() for f in v["takes"]}: assert os.path.exists(os.path.join(OUT, f)), f
        json.dump(out, open(os.path.join(OUT, "sounds.json"), "w", encoding="utf8", newline="\n"), indent="\t", ensure_ascii=False)
        print(len(out), "names,", len({f for v in out.values() for f in v["takes"]}), "files,", round(sum(os.path.getsize(os.path.join(OUT, f)) for f in {f for v in out.values() for f in v["takes"]}) / 1e6, 2), "MB")
