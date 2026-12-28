"""Visits to a house with the picture on, and a watch outside the game: whoever gives no sign of life for so long hangs, is ended, and counts
as a failure. Then it goes on with the next seed.
    python tests/drawn_visits.py <godot> <save folder> weigh_house|dampley_hall <how many> <first seed>"""
import os, queue, subprocess, sys, threading, time

godot, home, house, many, first = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
QUIET = 90.0  # seconds: 600 pictures take 2 to 10
os.makedirs(home, exist_ok=True)
env = dict(os.environ, APPDATA=os.path.abspath(home))
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hangs, fails, faults, done = [], [], [], 0
at, last = first, first + many
while at < last:
    run = subprocess.Popen([godot, "--headless", "--path", here, "--audio-driver", "Dummy", "--fixed-fps", "60", "-s", "tests/test_through.gd", "--", house, str(last - at), str(at), "drawn"],
        env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.IDLE_PRIORITY_CLASS)
    said = queue.Queue()
    threading.Thread(target=lambda: ([said.put(line) for line in run.stdout], said.put(None)), daemon=True).start()
    seed, end = at - 1, False
    while True:
        try:
            line = said.get(timeout=QUIET)
        except queue.Empty:
            run.kill()
            run.wait()
            hangs.append(seed)
            print("HANGS seed %d" % seed, flush=True)
            break
        if line is None:
            end = True
            break
        if line.startswith("SEED"):
            seed = int(line.split()[1])
            done += 1
        elif line.startswith("FAIL "):
            fails.append(line.strip())
            print(line.strip(), flush=True)
        elif "SCRIPT ERROR" in line or line.startswith(("ALL PASSED", "FAILED")):
            faults += [line.strip()] if "SCRIPT" in line else []
            print(line.strip()[:200], flush=True)
    if end and seed < last - 1 and run.wait() != 0:
        fails.append("seed %d: the game ended by itself" % seed)
        print(fails[-1], flush=True)
    elif end:
        break
    at = seed + 1
print("%s %s: %d visits begun, %d hang %s, %d fail, %d script errors" % ("ALL PASSED" if not hangs + fails + faults else "FAILED", house, done, len(hangs), hangs, len(fails), len(faults)), flush=True)
