"""python make_sfx.py player|vermin|world|boss|heap|descent|gerald|menu|loops|rescue|growths   makes that group
python make_sfx.py json   writes sound/sounds.json from all of them"""
import sys
from sfx_core import *
GROUPS = ("player", "vermin", "world", "boss", "heap", "descent", "gerald", "menu", "loops", "rescue", "growths", "dungeons", "houses", "bosses")


ORDER = {"clock_tick": "alternate", "seed_count": "climb"}
ENDS = {n: ["mold_holds", "mold_tears"] for n in ("mold_holds", "mold_tears")}       # whose place it takes: they fade out quickly as it begins
STAYS = ("mold_holds", "mold_tears")                                                # heard to the end even when Gerald walks in and everything else stops
FRONT = STAYS                                                                       # everything but the warnings makes room for them
WARNINGS = ("widow_aim", "duke_rise_warning", "morell_horn_breath", "geyser_hiss", "eye_warn", "lantern_notice", "cocoon_fuse", "shell_whistle", "count_rise_warning", "count_inhale", "count_toast", "host_looks_up", "post_cracks")
CARRIES = ("dig_far", "delve_rumbles", "delve_digs")                               # heard from twice as far as anything else
is_warning = lambda n: n.endswith("_windup") or n in WARNINGS

PROWL_DB = 3.0                                                       # loud enough to be heard over the bass from half a screen away
LAYERS = json.load(open(os.path.join(HERE, "boss_layers.json")))     # from band.py: the bosses share one tune, in layers
PLAYERS = {"b2": "room bones banjo bow saw", "world_2": "room bones banjo fiddle bow glass", "world_3": "room bones banjo tuba drum horns saw", "world_4": "room bones piano bow fiddle saw glass"}      # from band.py, in the order they stay
players = lambda n, when: dict(takes=[f"music_{n}_{k}.ogg" for k in PLAYERS[n].split()], layers=[0] * len(PLAYERS[n].split()), lying=[0] + [-80] * (len(PLAYERS[n].split()) - 1), when=when)
MUSIC = {
    "title": dict(takes=["music_title.ogg"], when="the title screen, the bench and the settings"),
    "world_1": players("b2", "The Loam Grotto"),
    "world_2": players("world_2", "The Bramble Catacombs"),
    "world_3": players("world_3", "The Spore Barracks"),
    "world_4": players("world_4", "The Heap"),
    "victory": dict(takes=["music_victory.ogg"], loop=False, when="the golden victory scene; it stops on the chord that the credits begin after"),
    "credits": dict(takes=["music_credits.ogg"], loop=False, when="the credits; the band falls over when the last line comes to rest"),
    "encore": dict(takes=["music_encore.ogg"], loop=False, when="after the credits, for whoever did not hurry them: one more bar, badly; two beats of silence first"),
    "death": dict(takes=[f"music_death_{k}.ogg" for k in (1, 2, 3)], loop=False, when="the obituary: one of three"),
    "between": dict(takes=["music_between.ogg"], when="the in-between screen, over the ambience of the same name"),
} | {f"boss_{b}{h}": dict(takes=[f"music_boss_{k}.ogg" for k in LAYERS["stems"]], layers=LAYERS["table"][b + h]["layers"], speed=LAYERS["table"][b + h]["speed"], **({"bars": LAYERS["bars"]} if b == "count" else {}), when=f"{w}{', from half health on' if h else ''}") for b, w in dict(duke="Duke Rutabaga", widow="the Widow", morell="General Morell", count="Count Compost").items() for h in ("", "_half")}
for b, w in dict(duke="Duke Rutabaga", widow="the Widow", morell="General Morell", count="Count Compost").items():       # the first half of their fight, without the players who only wait there
    e = LAYERS["table"][b]; on = [(k, v) for k, v in zip(LAYERS["stems"], e["layers"]) if v > -60]
    MUSIC["record_" + b] = dict(group="record", takes=[f"music_boss_{k}.ogg" for k, _ in on], layers=[v for _, v in on], speed=e["speed"], when=f"the title, with the record of {w} on")
WAIT = {"duke": 1.75, "widow": 2.15, "morell": 1.4, "count": 1.25}    # seconds after the last blow: first they die, then they talk
SPOKEN = {"duke": "You can't bury me. I'm a root vegetable.", "widow": "Don't send flowers.", "morell": "This is not a retreat. I am advancing downward.", "count": "I was only resting."}


def members(group):
    """Imports a group and says which sounds it brought; groups it leans on come first and are not counted."""
    for first in {"heap": ("world", "boss"), "descent": ("world", "boss", "heap"), "gerald": ("world", "boss", "heap"), "loops": ("boss",), "rescue": ("world", "boss", "heap", "loops"), "dungeons": ("growths",), "houses": ("growths",), "bosses": ("growths", "dungeons", "houses")}.get(group, ()): __import__("sfx_" + first)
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
            if n in ENDS: out[n]["ends"] = ENDS[n]
            if n in STAYS: out[n]["stays"] = True
            if n in FRONT: out[n]["front"] = True
            if n in CARRIES: out[n]["carries"] = 2.0
            if n == "shovel_swing": out[n]["from"] = [0.045, 0.06, 0.055, 0.05]         # begins where it is about to strike
        for n in [n for n in out if n.startswith("step_")]:           # the same steps, but somebody else's
            out["prowl_" + n[5:]] = out[n] | dict(group="vermin", volume_db=PROWL_DB, max_at_once=6, when="vermin walking near you while you play dead, on the same ground as " + n)
        for n, e in MUSIC.items():
            out["music_" + n] = dict(group="music", takes=[], volume_db=0.0, loop=True, when="") | e
        for b, line in SPOKEN.items():                                # from last_words.py
            fs = [f"last_words_{b}.ogg"]
            out["last_words_" + b] = dict(group="speech", takes=fs, volume_db=0.0, pitch=[1.0, 1.0], max_at_once=1, loop=False, wait=WAIT[b], seconds=round(max(load(os.path.join(OUT, f)).shape[1] / SR for f in fs), 2), when=f"the end of {b}: {line}")
        out = {m: v for n, e in out.items() for m, v in (sys.modules["sfx_houses"].bells(e) if n == "bell_calls" else [(n, e)])}
        for f in {f for v in out.values() for f in v["takes"]}: assert os.path.exists(os.path.join(OUT, f)), f
        json.dump(out, open(os.path.join(OUT, "sounds.json"), "w", encoding="utf8", newline="\n"), indent="\t", ensure_ascii=False)
        print(len(out), "names,", len({f for v in out.values() for f in v["takes"]}), "files,", round(sum(os.path.getsize(os.path.join(OUT, f)) for f in {f for v in out.values() for f in v["takes"]}) / 1e6, 2), "MB")
