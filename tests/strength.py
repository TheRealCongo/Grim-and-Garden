"""How strong is the undertaker, and how strong are they? One command:

    python tests/strength.py <plan>:<fights per cell>,<plan>:<fights>...      ("show" behind it only prints.)
    python tests/strength.py verdict                   does the curve hold? About 30 minutes
    python tests/strength.py judge <growth>            may a new growth stay as it is? About 15 minutes

Plans: see PLANS at the bottom. It goes on where it stopped; changed numbers in strength.gd are
measured by themselves. AFTER A CHANGE ANYWHERE ELSE IN THE GAME DELETE THE RESULTS FILE FIRST.

The numbers of the game stand in strength.gd. This file makes up the people who play, starts one Godot after the other (tests/strength.gd, through hd.sh in the folder above the project), keeps every fight
in strength_results.jsonl beside it and prints one line for each cell. A cell is named after everything that is in it, so changed numbers are new cells."""
import collections, hashlib, json, math, os, random, re, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(os.path.dirname(HERE), "hd.sh")
OUT = os.environ.get("STRENGTH_RESULTS") or os.path.join(HERE, "tests", "strength_results.jsonl")
BOSSES = ["duke", "widow", "morell", "count"]
BENCH = [80, 120, 200, 280]  # seeds spent at the potting bench by the time people meet each of them
PLACES = dict(tunnel="head", worm="head", thorns="shoulders", pumpkin="shoulders", spore_burst="back", comfy_rot="belly", mold="belly", claw="shovel", festering="shovel", sap="spray", paws="spray", roots="feet",
    lullaby="head", nightshade="head", boiling="back", volunteers="back", hedgehog="back", puncture="belly", good_arm="shovel", snapdragons="coat", undertow="coat", unmade_bed="feet")
# How much a sensible player wants each: my reading of the numbers
TASTE = dict(claw=1., mold=.9, roots=.8, paws=.75, tunnel=.65, sap=.6, spore_burst=.6, pumpkin=.6, festering=.55, comfy_rot=.4, thorns=.25, worm=.15,
    volunteers=.7, snapdragons=.55, undertow=.5, hedgehog=.45, nightshade=.45, puncture=.45, boiling=.4, lullaby=.4, good_arm=.4, unmade_bed=.35)
RELICS = dict(weeds=.9, dandelion=.85, jar_lid=.8, nail=.75, gourd=.75, truffle=.6, gloves=.5, spats=.5, salts=.5, wheel=.5, locket=.45, letters=.4, front=.4, spare_coat=.4, pallor=.4, pack=.4, bell=.35, button=.2, wick=.2)
CURSED = dict(tooth=.9, candle=.4, glutton=.35, hourglass=.15)


def person(kind, steps, worlds, seed):
    """Growths with tiers and relics of somebody with so many growths behind him. typical: takes the best of three by taste; random: any; weak: the worst."""
    dice = random.Random("%s %s" % (kind, seed)); best = {"typical": max, "weak": min}.get(kind); have = {}; own = []
    pool = list(PLACES)
    for _ in range(steps):
        left = [g for g in pool if have.get(g, 0) < 3 and not (g not in have and any(PLACES[h] == PLACES[g] for h in have))]
        if not left: break
        cards = dice.sample(left, min(3, len(left)))
        pick = best(cards, key=lambda g: TASTE[g] * (.7 if g in have else 1)) if best else dice.choice(cards)
        have[pick] = have.get(pick, 0) + 1
    for world in range(worlds):
        for stock, times in ((RELICS, 6), (CURSED, 1)):
            for _ in range(times):
                left = [r for r in stock if r not in own]
                if not left: continue
                cards = dice.sample(left, min(2, len(left))); worth = lambda r: RELICS.get(r, CURSED.get(r))
                pick = best(cards, key=worth) if best else dice.choice(cards)
                if kind == "typical" and worth(pick) < .38 and stock is CURSED: continue  # leaves that where it lies
                if len(own) < 6: own.append(pick)
                else:  # one goes back
                    out = best(own, key=lambda r: -worth(r)) if best else dice.choice(own)
                    if best is None or best([worth(pick), worth(out)]) == worth(pick) != worth(out): own[own.index(out)] = pick
    return have, own


def cell(boss, fallen, kind="typical", steps=None, worlds=None, change=None, growths=None, relics=None, bench=None, **more):
    i = BOSSES.index(boss); steps = steps if steps is not None else 11; worlds = worlds if worlds is not None else (i + 1 if fallen else 1)
    job = dict(boss=boss, fallen=i if fallen else 0, bench=BENCH[i] if bench is None else bench, kind=kind, steps=steps, worlds=worlds, change=change or {}, growths=growths, relics=relics, **more)
    numbers = re.search(r'NUMBERS := \{.*?\n\}', open(os.path.join(HERE, "strength.gd"), encoding="utf-8").read(), re.S)[0]
    for other in set(BOSSES) - {boss}: numbers = re.sub(r'"%s": [0-9.]+,? ?' % other, "", numbers)
    if not more.get("whole_world"): numbers = re.sub(r'"first":.*', "", numbers)  # what growths cost does not matter in one fight
    if boss != "morell": numbers = re.sub(r'"cap":.*', "", numbers)
    job["numbers"] = hashlib.md5(numbers.encode()).hexdigest()[:8]
    job["name"] = hashlib.md5(json.dumps(job, sort_keys=True).encode()).hexdigest()[:10]
    return job


def results():
    found = collections.defaultdict(dict)
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            r = json.loads(line); found[r["cell"]][r["seed"]] = r
    return found


def measure(cells, fights, first=1):
    """Until every cell has its fights. Round by round, so that an early stop leaves all cells equally sure."""
    names = {}
    while True:
        found = results(); missing = [(len(found[c["name"]]), n, c) for n, c in enumerate(cells) if len(found[c["name"]]) < fights]
        if not missing: return
        job = min(missing, key=lambda m: m[:2])[2]; todo = []
        for seed in [s for s in range(first, first + fights) if s not in found[job["name"]]][:20]:
            have, own = person(job["kind"], job["steps"], job["worlds"], seed)
            todo.append(dict(seed=seed, growths=job["growths"] if job["growths"] is not None else have, relics=job["relics"] if job["relics"] is not None else own))
        path = os.path.join(os.path.dirname(OUT), "job_%d.json" % os.getpid())
        with open(path, "w") as f: json.dump({**job, "fights": todo}, f)
        text = subprocess.run(["bash", RUNNER.replace("\\", "/"), os.path.basename(HERE), "str", "170", "--fixed-fps", "60", "--disable-render-loop", "-s", "tests/strength.gd", "--", path.replace("\\", "/")], capture_output=True, text=True, creationflags=0x08000000).stdout
        os.remove(path)
        got = [json.loads(l[6:]) for l in text.splitlines() if l.startswith("FIGHT ")]
        if "SOMEBODY IS PLAYING" in text: time.sleep(60); continue
        if "SCRIPT ERROR" in text or not got: sys.exit("no fight came back:\n" + text[-1500:])
        if any(r.pop("job") != job["name"] for r in got): sys.exit("these are the fights of another job")
        with open(OUT, "a", encoding="utf-8") as f:
            for r in got: f.write(json.dumps({**r, "seed": int(r["seed"]), "cell": job["name"]}) + "\n")


def mean(l): return sum(l) / len(l)
def spread(l): return 1.96 * (sum((x - mean(l)) ** 2 for x in l) / max(1, len(l) - 1) / len(l)) ** .5  # 95 %
def wilson(k, n): p, z = k / n, 1.96; m = (p + z * z / 2 / n) / (1 + z * z / n); d = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return 100 * (m - d), 100 * (m + d)


def line(label, job, found):
    r = list(found[job["name"]].values())
    if not r: return "%-34s nothing yet" % label
    if job.get("whole_world"):
        ok = [x for x in r if x["done"]]
        return "%-34s %2d of %2d got through | %4.0f s, boss after %4.0f s | mulch composted %4.0f ± %3.0f, before the boss %4.0f | relics %.1f | lost %.1f times, %.1f times his health" % (label, len(ok), len(r), *[mean([x[k] for x in ok]) for k in ("seconds", "boss_at", "mulch")], spread([x["mulch"] for x in ok]), *[mean([x[k] for x in ok]) for k in ("mulch_before_boss", "relics", "deaths")], mean([x.get("harm", 0) / x.get("health", 1) for x in ok]))
    won = sum(x["deaths"] == 0 for x in r); t = [x["seconds"] for x in r]; lives = [x["harm"] / x["health"] for x in r]
    clean = 100 * mean([x["deaths"] + x["second_lives"] == 0 for x in r])
    return "%-34s n %3d | won %3.0f %% (%2.0f-%2.0f), without a second life %3.0f %% | %4.0f s ± %2.0f | lost %4.1f ± %3.1f times his health, %4.0f a minute | boss %5.0f, power %.2f, health %3.0f, threat %.1f%s" % (label, len(r), 100 * won / len(r), *wilson(won, len(r)), clean, mean(t), spread(t), mean(lives), spread(lives),
        60 * mean([x["harm"] / x["seconds"] for x in r]), mean([x["boss"] for x in r]), mean([x["power"] for x in r]), mean([x["health"] for x in r]), mean([x["threat"] for x in r]), "" if all(x["done"] for x in r) else ", %d not finished" % sum(not x["done"] for x in r))


def explain(plan, found):
    """What each thing is worth, from fights in which everybody carried something else. Least squares on the logarithm of time and on health lost."""
    import numpy as np
    rows, T, H = [], [], []; bosses = sorted({c["boss"] for _, c in plan}); things = [g for g in PLACES if g not in ("roots", "spore_burst")] + list(RELICS) + list(CURSED)
    for _, c in plan:
        for seed, r in found[c["name"]].items():
            have, own = person(c["kind"], c["steps"], c["worlds"], seed)
            rows.append([c["boss"] == b for b in bosses] + [have.get(t, 0) / 3 if t in PLACES else t in own for t in things]); T.append(math.log(r["seconds"])); H.append(r["harm"] / r["health"])
    X = np.array(rows, float); inv = np.linalg.pinv(X.T @ X + .5 * np.diag([0.] * len(bosses) + [1.] * len(things)))
    print("%d fights. Full tier 3 against not having it, for relics having it. Bosses together." % len(T)); out = []
    est = []
    for y in (np.array(T), np.array(H)):
        b = inv @ X.T @ y; left = y - X @ b; sd = (left @ left / (len(y) - X.shape[1])) ** .5 * np.diag(inv) ** .5; est.append((b, sd))
    for n, t in enumerate(things, len(bosses)): out.append((est[0][0][n], t, est[0][1][n], est[1][0][n], est[1][1][n]))
    for b, t, sd, h, hs in sorted(out): print("%-12s fight %+4.0f %% (%+4.0f to %+4.0f) | health lost %+.1f ± %.1f times" % (t, 100 * (math.exp(b) - 1), 100 * (math.exp(b - 1.96 * sd) - 1), 100 * (math.exp(b + 1.96 * sd) - 1), h, 1.96 * hs))


# Growths behind him when he meets each boss, from the mulch bots compost in each world (plan "harvest")
STEPS = {"fallen": [10, 13, 15, 16], "fresh": [10, 11, 11, 11]}  # from tests/runs.py. 21 is everything, as long as nothing grows on the coat
WAYS = [("duke", False), ("widow", True), ("widow", False), ("morell", True), ("morell", False), ("count", True), ("count", False)]
FALLEN = [w for w in WAYS if w[1] or w[0] == "duke"]
GOOD = dict(pumpkin=3, spore_burst=3, mold=3, tunnel=3, sap=3, roots=3)
POOR = dict(thorns=3, spore_burst=3, comfy_rot=3, worm=3, paws=3, roots=3)
BUILDS = {  # full bodies: the strongest, and what is missing when one thing is missing
    "shovel": (dict(GOOD, claw=3), "tooth nail weeds gourd jar_lid dandelion"),
    "poison instead of claw": (dict(GOOD, festering=3), "tooth nail weeds gourd jar_lid dandelion"),
    "no gourd": (dict(GOOD, claw=3), "tooth nail weeds candle jar_lid dandelion"),
    "no shovel relic": (dict(GOOD, claw=3), "gourd truffle candle locket jar_lid dandelion"),
    "poor growths, shovel relics": (dict(POOR, claw=3), "tooth nail weeds gourd jar_lid dandelion"),
    "poor all through": (dict(POOR, festering=3), "locket spats salts pack button pallor"),
}


def ways(kind="typical", which=WAYS, change=None, **more):
    return [("%s %s %s" % (b, "fallen" if f else "fresh", kind), cell(b, f, kind, STEPS["fallen" if f else "fresh"][BOSSES.index(b)], change=change, **more)) for b, f in which]


def verdict(found):
    """Does the curve hold? Run it after every change to strength.gd, a growth or a relic that hurts or protects."""
    took = lambda job: mean([x["seconds"] for x in found[job["name"]].values()]); won = lambda job: mean([x["deaths"] == 0 for x in found[job["name"]].values()]); ok = True
    def say(good, text):
        nonlocal ok; ok = ok and good; print("%-5s %s" % ("ok" if good else "FAIL", text))
    typical = {(j["boss"], j["fallen"] > 0): j for _, j in PLANS["typical"]()}; builds = {tuple(l.split(": ")): j for l, j in PLANS["builds"]()}
    for (boss, fell), job in typical.items():
        t = took(job); say(.85 <= t / TARGET[boss] <= 1.15, "%s %s: a typical fight takes %.0f s, meant are %d" % (boss, "fallen" if fell else "fresh", t, TARGET[boss]))
        say(won(job) >= .75, "%s %s: the typical one wins %.0f %%, meant are at least 75" % (boss, "fallen" if fell else "fresh", 100 * won(job)))
    for boss in BOSSES[1:]:
        times = {name: took(job) for (b, name), job in builds.items() if b == boss}; usual = took(typical[boss, True]); best = min(times, key=times.get)
        say(times[best] >= usual * 2 / 3, "%s: the strongest (%s) needs %.0f %% of the typical time, at least 67" % (boss, best, 100 * times[best] / usual))
        for name in ("poison instead of claw", "no gourd", "no shovel relic"): say(times[name] <= times["shovel"] * 1.5, "%s: %s takes %.2f times as long, at most 1.5" % (boss, name, times[name] / times["shovel"]))
        print("      %s: the poorest full body takes %.2f times the typical time. No mark: a poor build may lose" % (boss, times["poor all through"] / usual))
    second, third = (took(j) for _, j in PLANS["third"]()); say(third <= second * 1.05, "count: with every growth at tier 3 it takes %.2f times as long as at tier 2, at most 1.05" % (third / second))
    print("THE CURVE HOLDS" if ok else "THE CURVE DOES NOT HOLD")


def judge(growth, found, show=False):
    """A new growth, full grown on an otherwise good body, against nothing at all in its place. Put it into PLACES here first. "nothing" gives what every growth gives, and no more."""
    cells = {}
    for boss in BOSSES[1:]:
        body = {g: t for g, t in dict(GOOD, claw=3).items() if PLACES[g] != PLACES[growth]}
        for who in (growth, "nothing"): cells[boss, who] = cell(boss, True, "judge " + growth, 21, growths={**body, who: 3}, relics="nail truffle weeds gourd jar_lid dandelion".split())
    if not show: measure(list(cells.values()), 24); found = results()
    good = True
    for boss in BOSSES[1:]:
        a, b = (list(found[cells[boss, who]["name"]].values()) for who in (growth, "nothing")); t = mean([x["seconds"] for x in a]) / mean([x["seconds"] for x in b]); h = mean([x["harm"] for x in a]) / mean([x["harm"] for x in b])
        fine = .7 <= t <= 1.1 and h <= 1.25; good = good and fine; print("%-5s %s: %.2f times the fight (0.70 to 1.10), %.2f times the harm (up to 1.25) of an empty place" % ("ok" if fine else "FAIL", boss, t, h))
    print("%s MAY STAY" % growth.upper() if good else "%s HAS TO CHANGE" % growth.upper())


TARGET = dict(duke=60, widow=66, morell=70, count=66)  # seconds a typical fight is meant to take
PLANS = {
    "harvest": lambda: [("%s, whole world" % b, cell(b, True, steps=[0, 11, 17, 21][i], worlds=i, whole_world=True)) for i, b in enumerate(BOSSES)],
    "typical": lambda: ways(),
    "weak": lambda: ways("weak"),
    "random": lambda: ways("random", FALLEN),
    "third": lambda: [("count, every growth at tier %d" % t, cell("count", True, "tier %d" % t, 21, growths={g: t for g in dict(GOOD, claw=3)}, relics="nail truffle weeds gourd jar_lid dandelion".split())) for t in (2, 3)],
    "builds": lambda: [("%s: %s" % (b, name), cell(b, True, name, 21, growths=g, relics=r.split())) for b in ("widow", "morell", "count") for name, (g, r) in BUILDS.items()],
}
if __name__ == "__main__":
    show = "show" in sys.argv
    if not show:
        lock = socket.socket()  # one at a time, however often this is started; it is free again as soon as this ends
        try: lock.bind(("127.0.0.1", 47811))
        except OSError: sys.exit("already measuring")
    if sys.argv[1] == "judge": judge(sys.argv[2], results(), show); sys.exit()
    if sys.argv[1] == "verdict": sys.argv[1] = "typical:24,builds:8,third:24"
    names = [n.partition(":") for n in sys.argv[1].split(",")]; plan = [c for name, _, _ in names for c in PLANS[name]()]; os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if not show:
        for name, _, n in names: measure([c for _, c in PLANS[name]()], int(n or 16))
    found = results()
    for label, job in plan: print(line(label, job, found))
    if sys.argv[1] == "typical:24,builds:8,third:24": verdict(found)
    if "explain" in sys.argv: explain(plan, found)
