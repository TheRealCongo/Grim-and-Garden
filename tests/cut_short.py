"""Pulls the plug while the game is saving, again and again, and counts how often the ledger is whole afterwards. About a minute.

    python tests/cut_short.py [how often, 60 unless you say so]

Ends the process the hard way (TerminateProcess), as a crash or the task manager does. A power cut is something else: this does not show what the disk still had in its cache."""
import concurrent.futures as cf, json, os, random, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT = os.environ.get("GODOT", "C:/Users/%s/Dev/Godot_4.8/Godot_v4.8-stable_win64.exe" % os.environ.get("USERNAME", ""))
TIMES = int(sys.argv[1]) if len(sys.argv) > 1 else 60


def pull(n):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        game = subprocess.Popen([GODOT, "--headless", "--path", HERE, "--audio-driver", "Dummy", "-s", "tests/cut_short.gd"], env={**os.environ, "APPDATA": home},
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", creationflags=0x08000000 | 0x00000040)
        try:
            for line in game.stdout:
                if "BEGUN" in line: break
            time.sleep(random.Random(n).uniform(0.4, 1.2))
        finally:
            game.kill(); game.wait()
        found = {name: open(os.path.join(at, name), encoding="utf-8", errors="replace").read() for at, _, names in os.walk(home) for name in names if name.startswith("cut_short.json")}
        def whole(name):
            try: return json.loads(found[name])["counts"]["runs"] > 0
            except (KeyError, ValueError, TypeError): return False
        book = "cut_short.json.new" if whole("cut_short.json.new") else "cut_short.json"  # what the game would read
        return whole(book), "%s, %d bytes" % (book, len(found.get(book, "")))


with cf.ThreadPoolExecutor(4) as pool: got = list(pool.map(pull, range(TIMES)))
lost = [what for ok, what in got if not ok]
print("%d times cut short: %d times the ledger was whole, %d times it was lost" % (TIMES, TIMES - len(lost), len(lost)), lost[:6])
sys.exit(bool(lost))
