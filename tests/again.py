"""Digs six graves in one sitting, and each of them again in a fresh process: both must come out the same.

    python tests/again.py [timeout seconds]

First what the graves are like while a bot plays them, every five seconds (health, place, vermin, damage, seeds, time, dice).
Then every variable that was different right after a start: most may be (pictures already loaded, the ledger, clocks).
"""
import collections
import os
import re
import subprocess
import sys
import tempfile
import time

GODOT = os.path.expanduser(r"~\Dev\Godot_4.8\Godot_v4.8-stable_win64.exe")
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 900
FRESH = [0, 1, 2, 3, 4, 0]  # the last grave of the row is the first one once more
project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
started = time.time()


def start(*words):
    log = tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace")
    return log, subprocess.Popen([GODOT, "--headless", "--fixed-fps", "60", "--path", project, "-s", "tests/again.gd", "--", *words],
                                 stdout=log, stderr=subprocess.STDOUT, creationflags=0x08000000 | subprocess.IDLE_PRIORITY_CLASS)


def result(run):
    log, job = run
    try:
        job.wait(timeout=max(1, LIMIT - (time.time() - started)))
    except subprocess.TimeoutExpired:
        job.kill()
        job.wait()
        print("a run took too long and was stopped")
    log.seek(0)
    play, state, names = collections.defaultdict(dict), collections.defaultdict(dict), {}
    for line in log.read().splitlines():
        part = line.split("\t")
        if part[0] == "PLAY":
            play[int(part[1])][int(part[2])] = part[3]
        elif part[0] == "STATE":
            state[int(part[1])][part[2], part[3]] = re.sub(r"again_\d+_", "", part[4])
        elif part[0] == "GRAVE":
            names[int(part[1]) - 1] = part[2]
        elif part[0] == "SHELVES":
            print(part[1], "", part[2])
        elif "SCRIPT ERROR" in line or line.strip().startswith("at:") and "res://" in line:
            print("  ", line.strip())
    return play, state, names


row = start("row")
fresh = {i: result(start("only", str(i))) for i in sorted(set(FRESH))}  # one beside the row: two at most
row = result(row)
bad = 0
changed = collections.defaultdict(list)
for number, i in enumerate(FRESH):
    a, b = fresh[i][0][i], row[0][number]
    off = [tick for tick in sorted(set(a) | set(b)) if a.get(tick) != b.get(tick)]
    ok = not off and len(a) > 2
    bad += not ok
    print(f"{'same     ' if ok else 'DIFFERENT'} grave {number + 1}, {len(a)} looks. {row[2].get(number, 'never dug')}")
    if off:
        print(f"      after {off[0] / 60:.0f} s, fresh:  {a.get(off[0])}\n      after {off[0] / 60:.0f} s, in row: {b.get(off[0])}")
    a, b = fresh[i][1][i], row[1][number]
    for key in sorted(set(a) | set(b)) if b else []:
        if a.get(key) != b.get(key):
            changed[re.sub(r"^enemy\d+", "enemy", key[1])].append((number + 1, a.get(key), b.get(key)))
print("\nnot the same right after a start:")
for name, list in changed.items():
    print(f"  {name}  in graves {sorted(set(entry[0] for entry in list))}: {str(list[-1][1])[:90]} -> {str(list[-1][2])[:90]}")
print("\nTHE SIXTH GRAVE IS LIKE THE FIRST" if not bad else f"\n{bad} GRAVES CAME OUT DIFFERENT")
sys.exit(bad)
