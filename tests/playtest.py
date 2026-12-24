"""Plays many runs at once and sums up the results.

    python tests/playtest.py <runs per style> [style ...]      styles: normal, never, rush, maxed, career, strata2, strata3, onward, fallen2, fallen3, strata4, fallen4;
    with _easy, _hard or _hardcore behind any of them, such as career_easy, and _spent<seeds> for the same upgrades in every run (_cheap: bought strictly by price)
"""
import collections
import json
import os
import subprocess
import sys
import tempfile
import time

LIMIT = int(os.environ.get("LIMIT", 105))  # seconds

GODOT = os.path.expanduser(r"~\Dev\Godot_4.8\Godot_v4.8-stable_win64.exe")  # not the console one: that is a wrapper, and killing it leaves the game running
WORKERS = 2  # at idle priority: others use this PC too
STYLES = {"normal": "explores and plays dead", "never": "explores, never plays dead", "rush": "rushes to the Duke", "maxed": "with every upgrade", "career": "run after run, buying upgrades", "strata2": "strata 2, run after run", "strata3": "strata 3, run after run", "onward": "run after run, always on into the next strata", "fallen2": "strata 2 straight from strata 1", "fallen3": "strata 3 straight from strata 2", "strata4": "strata 4, run after run", "fallen4": "strata 4 straight from strata 3"}
CAREERS = ("career", "strata2", "strata3", "strata4", "onward")

runs = int(sys.argv[1])
styles = sys.argv[2:] or ["normal", "never", "maxed", "career"]
project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
started = time.time()
per_style = max(1, WORKERS // len(styles))
jobs = []
for style in styles:
    for worker in range(per_style):
        share = runs // per_style + (worker < runs % per_style)
        first = 100 + worker * 100
        log = tempfile.TemporaryFile("w+", encoding="utf-8")
        jobs.append((style, log, subprocess.Popen(
            [GODOT, "--headless", "--fixed-fps", "60", "--path", project, "-s", "tests/playtest.gd", "--", str(first), str(share), *style.split("_")],
            stdout=log, stderr=subprocess.STDOUT, creationflags=0x08000000 | subprocess.IDLE_PRIORITY_CLASS)))
results = collections.defaultdict(list)
problems = []
for style, log, job in jobs:
    try:
        job.wait(timeout=max(1, LIMIT - (time.time() - started)))
    except subprocess.TimeoutExpired:
        job.kill()
        job.wait()
        problems.append(f"{style}: a worker ran out of time")
    log.seek(0)
    for line in log.read().splitlines():
        if line.startswith("RUN "):
            row = json.loads(line[4:])
            results[f"{style} {row['strata']}" if style.startswith("onward") else style].append(row)
        elif ("ERROR" in line and "StringName" not in line and "Unreferenced" not in line) or line.strip().startswith("at:"):
            problems.append(line.strip())
for name in [style for style in styles if not style.startswith("onward")] + sorted(name for name in results if name.startswith("onward")):
    rows = results[name]
    style, _, strata = name.partition(" ")
    style, _, difficulty = style.partition("_")
    if not rows:
        continue
    n = len(rows)
    mean = lambda key: sum(row[key] for row in rows) / n
    wins = [row for row in rows if row["result"] == "won"]
    print(f"\n{STYLES[style]}{strata and ', strata ' + strata}{difficulty and ', ' + difficulty.replace('_', ' ')}: won {len(wins)} of {n} | {mean('time') / 60:.1f} min | explored {mean('explored'):.0f}% | seals {mean('seals'):.1f} | "
          f"secrets {mean('secrets'):.1f} of {mean('secrets_total'):.1f} | relics {mean('relics'):.1f} | mutations {mean('mutations'):.1f} | lying {mean('lying'):.0f} s")
    if strata:
        print(f"  seeds spent before {mean('spent'):.0f} | relics and mutations include those carried down")
    print(f"  seeds a run {mean('seeds'):.1f}", "| the first win came on run" if style in CAREERS else "", [row["career_runs"] for row in wins] if style in CAREERS else "")
    if style in CAREERS:
        by_run = {}
        for row in rows:
            by_run.setdefault(min(row["career_runs"], 10), []).append(row["result"] == "won")
        print("  won, by run number:", ", ".join(f"{run}{'+' if run == 10 else ''}: {sum(won)}/{len(won)}" for run, won in sorted(by_run.items())))
    damage = collections.Counter()
    for row in rows:
        damage.update(row["damage"])
    print("  damage a run:", ", ".join(f"{room} {total / n:.0f}" for room, total in damage.most_common()))
    fights = {}
    for kind in ("wilds", "elite", "ambush", "vigil", "gauntlet", "loom", "nursery", "colours", "range", "banquet", "pendulum", "loot", "boss"):
        times = [row["fighting"][kind] for row in rows if kind in row["fighting"]]
        hits = [row["damage"].get(kind, 0) for row in rows if kind in row["fighting"]]
        if times:
            fights[kind] = f"{kind} {sum(times) / len(times):.0f} s and {sum(hits) / len(hits):.0f} damage ({len(times)} runs)"
    print("  when fought:", ", ".join(fights.values()))
    lengths = sorted(row["boss_time"] for row in wins)
    if lengths:
        print(f"  won boss fights took {sum(lengths) / len(lengths):.0f} s on average, {lengths[0]} to {lengths[-1]} s")
    synergies = sum(row["synergies"] for row in rows) / n
    reborn = [row for row in rows if row["reborn"]]
    print(f"  synergies {synergies:.1f} | dandelion used {len(reborn)}, then won {sum(row['result'] == 'won' for row in reborn)}")
    lost = collections.Counter(row["where"] for row in rows if row["result"] == "lost")
    if lost:
        print("  lost in:", ", ".join(f"{place} {count}" for place, count in lost.most_common()))
    for row in rows:
        if row["result"] == "STUCK":
            print("  STUCK", {key: row[key] for key in ("seed", "where", "doing", "at", "seals", "boss_hp", "foes")})
for problem, count in collections.Counter(problems).most_common(8):
    print("PROBLEM", count, "x", problem)
print(f"took {time.time() - started:.0f} s")
