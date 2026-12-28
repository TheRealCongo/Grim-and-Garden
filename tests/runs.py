"""How many whole runs does somebody win who picks sensibly, who takes any card, who always takes the worst one?

    python tests/runs.py <kind>:<bench>:<runs>[:<first seed>],... [name=value ...]     ("show" behind it only prints.)
    python tests/runs.py typical:200:24,random:200:24 step=30           with other numbers of strength.gd; value is JSON

kind: typical, random or weak, or somebody who goes for one build on purpose: claw, poison, spray, corpse; "planned" stands for all four, each with so many runs. bench: seeds spent at the potting bench before the first run; all of it costs 602. Medium, Shovel and Sprayer unless it says typical+rake1 (that tool, one of its steps bought) or spray+brew5+tank2 (these wares on top of the bench).
It goes on where it stopped: every run is kept in runs_results.jsonl beside it, under a name made of its numbers. AFTER A CHANGE ANYWHERE BUT IN strength.gd
DELETE THAT FILE FIRST. SLOTS=2 at a time, never more than MOST_GODOTS=3 on this machine, and nothing starts while somebody plays (hd.sh sees to that).
A bot is no person: believe the comparisons."""
import collections, concurrent.futures, hashlib, json, os, re, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strength import HERE, RUNNER, TASTE, RELICS, CURSED, mean, wilson

OUT = os.environ.get("RUNS_RESULTS") or os.path.join(HERE, "tests", "runs_results.jsonl")
NAMES = ["Duke's", "Widow's", "General's", "Count's"]
LOCK = threading.Lock()
DUNGEONS = os.environ.get("DUNGEONS") == "1"  # he fetches the keys and goes in, see runs.gd
MOST = int(os.environ.get("MOST_GODOTS", 3))  # on this whole machine, whoever they belong to


# Somebody with a plan: what he takes when he can get it, in this order. The rest of the places and loops he fills with whatever helps.
BUILDS = {
    "claw": dict(grow="claw tunnel roots mold pumpkin spore_burst sap", wear="tooth nail gourd weeds dandelion jar_lid truffle"),
    "poison": dict(grow="festering sap mold tunnel roots pumpkin spore_burst", wear="weeds jar_lid tooth gourd candle dandelion nail"),
    "spray": dict(grow="sap roots festering mold spore_burst pumpkin tunnel", wear="candle weeds jar_lid pack dandelion gourd tooth"),
    "corpse": dict(grow="pumpkin spore_burst roots mold tunnel claw paws", wear="pallor truffle salts dandelion jar_lid nail pack"),
}


def cell(kind, bench, change):
    kind, *tools = kind.split("+")  # typical+rake1: with that tool and so many of its steps
    numbers = re.search(r"NUMBERS := \{.*?\n\}", open(os.path.join(HERE, "strength.gd"), encoding="utf-8").read(), re.S)[0]
    numbers += "".join(re.findall(r'"[a-z]+": \{"hp": [\d.]+', open(os.path.join(HERE, "content.gd"), encoding="utf-8").read()))
    job = dict(kind=kind, bench=bench, change=change, numbers=hashlib.md5(re.sub(r"#.*", "", numbers).encode()).hexdigest()[:8])
    if tools: job["tools"] = tools
    if DUNGEONS: job["dungeons"] = True
    taste, relics = TASTE, {**RELICS, **CURSED}
    if kind in BUILDS:
        plan = BUILDS[kind]; job["plan"] = plan
        order = lambda words, all_: {**{k: v * .3 for k, v in all_.items()}, **{k: 1 - .06 * i for i, k in enumerate(words.split())}}
        taste, relics = order(plan["grow"], TASTE), order(plan["wear"], relics)
    return dict(job, cell=hashlib.md5(json.dumps(job, sort_keys=True).encode()).hexdigest()[:10], taste=taste, relics=relics, style=kind)


def results():
    found = collections.defaultdict(dict)
    if os.path.exists(OUT):
        for text in open(OUT, encoding="utf-8"):
            r = json.loads(text); found[r["cell"]][r["seed"]] = r
    return found


def godots(): return subprocess.run(["tasklist"], capture_output=True, text=True, creationflags=0x08000000).stdout.lower().count("godot")


def play(job, slot):
    path = os.path.join(os.path.dirname(OUT), "run_%d_%d.json" % (os.getpid(), slot)).replace("\\", "/")
    json.dump(job, open(path, "w"))
    while True:
        with LOCK:
            while godots() >= MOST: time.sleep(5)
            started = subprocess.Popen(["bash", RUNNER.replace("\\", "/"), os.path.basename(HERE), "run%d" % slot, "900", "--fixed-fps", "60", "--disable-render-loop", "-s", "tests/runs.gd", "--", path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", creationflags=0x08000000)
            time.sleep(3)  # until it is on the list
        text = started.communicate()[0]
        if "SOMEBODY IS PLAYING" not in text: break
        time.sleep(60)
    os.remove(path)
    got = [json.loads(l[4:]) for l in text.splitlines() if l.startswith("RUN ")]
    if "SCRIPT ERROR" in text or not got: print("NO RUN CAME BACK (%s, seed %d):\n%s" % (job["cell"], job["seed"], text[-900:]), flush=True); return
    if "STUCK" in text: print(text[text.index("STUCK"):][:1500], "\n", job["kind"], job["seed"], flush=True)
    with LOCK, open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps({**got[0], "seed": int(got[0]["seed"])}) + "\n")


def measure(jobs, slots=int(os.environ.get("SLOTS", 2))):
    """The first seeds of all cells first, so that an early stop leaves them equally sure."""
    found = results(); todo = sorted((s, n) for n, (c, seeds) in enumerate(jobs) for s in seeds if s not in found[c["cell"]])
    free = list(range(slots))
    def one(item):
        with LOCK: slot = free.pop()
        try: play(dict(jobs[item[1]][0], seed=item[0]), slot)
        finally:
            with LOCK: free.append(slot)
    with concurrent.futures.ThreadPoolExecutor(slots) as pool: list(pool.map(one, todo))


def line(c, seeds, found):
    r = [x for s, x in found[c["cell"]].items() if s in seeds]
    if not r: return "%-17s bench %3d  nothing yet" % ("+".join([c["kind"], *c.get("tools", [])]), c["bench"])
    won = sum(x["won"] for x in r); lost = [sum(len(x["worlds"]) == w + 1 and not x["won"] for x in r) for w in range(4)]; came = [sum(len(x["worlds"]) > w for x in r) for w in range(4)]
    there = [x["worlds"][3]["boss"] for x in r if len(x["worlds"]) == 4 and x["worlds"][3]["boss"]]
    text = "%-17s bench %3d  n %3d | won %3.0f %% (%2.0f-%2.0f) | lost in world 1 to 4: %s of %s" % ("+".join([c["kind"], *c.get("tools", [])]), c["bench"], len(r), 100 * won / len(r), *wilson(won, len(r)), " ".join("%2d" % l for l in lost), " ".join("%2d" % l for l in came))
    text += " | before a boss " + " ".join("%4.1f" % mean([x["worlds"][w]["boss"]["steps"] for x in r if len(x["worlds"]) > w and x["worlds"][w]["boss"]] or [0]) for w in range(4)) + " steps"
    if there: text += ", at the Count %.1f at tier 3" % mean([t["third"] for t in there])
    stuck = sum(x["worlds"][-1]["over"] == "" for x in r)
    return text + " | %.0f min" % (mean([sum(w["end"]["at"] for w in x["worlds"]) for x in r]) / 60) + (", %d STUCK" % stuck if stuck else "")


SIZES = {"small": "turnip wasp briarling private heapling", "middling": "puffer needler mortar tailcoat", "big": "grub mole hog teapot"}


def vermin(c, seeds, found, start=120):
    """How long ordinary vermin last in the first two minutes of each world: middle values, and how many fall to a single blow."""
    text = []
    middle = lambda l: sorted(l)[len(l) // 2] if l else 0
    for w in range(4):
        dead = [k for s, x in found[c["cell"]].items() if s in seeds and len(x["worlds"]) > w for k in x["worlds"][w].get("kills", []) if k[3] <= start]
        if not dead: continue
        size = {s: [k for k in dead if k[0] in kinds.split()] for s, kinds in SIZES.items()}
        text.append("    world %d: %3d dead, %2.0f %% of them from one blow and %2.0f %% from none" % (w + 1, len(dead), 100 * mean([k[1] == 1 and k[2] < .05 for k in dead]), 100 * mean([k[1] == 0 for k in dead])) + "".join(" | %s %d blows, %.1f s" % (s, middle([k[1] for k in l if k[1]]), middle([k[2] for k in l])) for s, l in size.items() if l))
    return "\n".join(text)


if __name__ == "__main__":
    words = [w for w in sys.argv[1:] if w != "show"]; change = {k: json.loads(v) for k, v in (w.split("=", 1) for w in words[1:])}
    jobs = [(cell(k, int(b), change), range(int((first or [1])[0]), int((first or [1])[0]) + int(n))) for k, b, n, *first in (w.split(":") for w in words[0].split(",")) for k in (BUILDS if k == "planned" else [k])]
    if "show" not in sys.argv: measure(jobs)
    found = results()
    if change: print(change)
    for c, n in jobs: print(line(c, n, found)); print(vermin(c, n, found))
