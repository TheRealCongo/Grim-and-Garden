"""Holds the game's books shut while it starts, as a virus scanner or a backup may, and lets go later. A few seconds; only on Windows.

    python tests/held_shut.py"""
import ctypes, os, subprocess, sys, tempfile, threading, time
from ctypes import wintypes as w

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT = os.environ.get("GODOT", "C:/Users/%s/Dev/Godot_4.8/Godot_v4.8-stable_win64.exe" % os.environ.get("USERNAME", ""))
system = ctypes.WinDLL("kernel32")
system.CreateFileW.restype = w.HANDLE
system.CreateFileW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE]
system.CloseHandle.argtypes = [w.HANDLE]
held = []


def hold(folder, ends=(".json", ".jsonl"), others_may=0):
    for name in os.listdir(folder):
        if name.startswith("held_") and name.endswith(ends):
            hand = system.CreateFileW(os.path.join(folder, name), 0x80000000, others_may, None, 3, 0, None)  # to read; others_may 0: nobody else meanwhile, 3: read and write, but not rename
            assert hand != w.HANDLE(-1).value, name
            held.append(hand)


def let_go():
    while held: system.CloseHandle(held.pop())


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
    game = subprocess.Popen([GODOT, "--headless", "--path", HERE, "--audio-driver", "Dummy", "-s", "tests/held_shut.gd"], env={**os.environ, "APPDATA": home},
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", creationflags=0x08000000 | 0x00000040)
    end = threading.Timer(60, game.kill); end.start()
    for line in game.stdout:
        if line.startswith("ASKS"):
            what = line.split()[1]
            folder = next(at for at, _, names in os.walk(home) if "held_shelves.json" in names)
            if what.startswith("let_go"): let_go()
            elif what == "hold_new": hold(folder, (".new",), 3)
            else: hold(folder)
            if what == "hold_for_a_moment": threading.Timer(0.25, let_go).start()
            open(os.path.join(folder, what), "w").close()
        elif line.startswith(("ok", "FAILED", "ALL", "SCRIPT")) or " FAILED" in line: print(line.rstrip())
    end.cancel(); let_go(); sys.exit(game.wait())
