"""Does the old game leave quietly after it has updated itself? Packs two small games with the real updater.gd and lets one fetch the other.

    python tests/update_swap.py <godot> <empty folder to work in>

Hidden, silent, with a save folder of its own and a server on this PC: GitHub is never asked. Needs the export templates, takes about a minute.
"""
import hashlib
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path

GAME = Path(__file__).resolve().parent.parent
GODOT, WORK = sys.argv[1], Path(sys.argv[2]).resolve()
NAME = "Swap check"
ENV = dict(os.environ, APPDATA=str(WORK / "appdata"))
PROJECT = """config_version=5
[application]
config/name="Swap check"
config/version="%s"
run/main_scene="res://main.tscn"
config/features=PackedStringArray("4.8", "GL Compatibility")
[rendering]
renderer/rendering_method="gl_compatibility"
"""
PRESET = """[preset.0]
name="Windows"
platform="Windows Desktop"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path=""
script_export_mode=2
[preset.0.options]
binary_format/embed_pck=false
binary_format/architecture="x86_64"
texture_format/s3tc_bptc=true
application/modify_resources=false
"""
failed = 0


def check(good: bool, what: str) -> None:
    global failed
    failed += not good
    print("ok   " if good else "FAIL ", what)


def pack(version: str, padding: int) -> Path:
    """Two versions never have the same thing in the same place of their files."""
    source, out = WORK / ("source " + version), WORK / version
    for folder in (source, out, WORK / "appdata"):
        folder.mkdir(parents=True, exist_ok=True)
    (source / "project.godot").write_text(PROJECT % version, encoding="utf-8")
    (source / "export_presets.cfg").write_text(PRESET, encoding="utf-8")
    (source / "main.tscn").write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://main.gd" id="1"]\n[node name="Main" type="Node2D"]\nscript = ExtResource("1")\n', encoding="utf-8")
    (source / "aaa.tres").write_text('[gd_resource type="Gradient" format=3]\n[resource]\nresource_name = "%s"\n' % ("x" * padding), encoding="utf-8")
    (source / "late.tres").write_text('[gd_resource type="Gradient" format=3]\n[resource]\n', encoding="utf-8")
    shutil.copy(GAME / "tests/update_swap.gd", source / "main.gd")
    shutil.copy(GAME / "updater.gd", source)
    shutil.copy(GAME / "ui/pictures/sleeper_eyes.png", source / "late.png")
    for job in (["--import"], ["--export-release", "Windows", str(out / (NAME + ".exe"))]):
        subprocess.run([GODOT, "--headless", "--path", str(source), *job], env=ENV, check=True, capture_output=True, creationflags=0x08000000 | subprocess.IDLE_PRIORITY_CLASS)
    return out


class Answers(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = PAGE if self.path == "/releases" else ZIP
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_words) -> None:
        pass


def update(how: str) -> tuple[str, str, Path]:
    here = WORK / ("played, new one " + how)
    shutil.copytree(old, here)
    log = WORK / (how + ".log")
    ended = subprocess.run([sys.executable, str(GAME / "tests/run_hidden.py"), "90", str(here / (NAME + ".exe")), "--audio-driver", "Dummy", "--log-file", str(log)],
                           env=dict(ENV, SWAP_SERVER=SERVER, SWAP_NEW=how), cwd=here, capture_output=True)
    time.sleep(4)  # the new one is on its way out as well
    code = re.search(r"ended with (0x[0-9A-F]+)", ended.stdout.decode(errors="replace"))
    return code[1] if code else str(ended.returncode), log.read_text(encoding="utf-8", errors="replace"), here


assert not WORK.exists() or not any(WORK.iterdir()), "the folder is not empty"
old, new = pack("BETA 1.0", 10), pack("BETA 2.0", 5000)
with zipfile.ZipFile(WORK / "new.zip", "w") as file:
    for one in new.iterdir():
        file.write(one, one.name)
ZIP = (WORK / "new.zip").read_bytes()
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answers)
SERVER = "http://127.0.0.1:%d/" % server.server_port
PAGE = json.dumps([{"tag_name": "BETA-2.0", "assets": [{"name": "game.zip", "size": len(ZIP), "digest": "sha256:" + hashlib.sha256(ZIP).hexdigest(), "browser_download_url": SERVER + "releases/download/x/game.zip"}]}]).encode()
threading.Thread(target=server.serve_forever, daemon=True).start()

code, log, here = update("comes up")
check((here / (NAME + ".pck")).read_bytes() == (new / (NAME + ".pck")).read_bytes(), "the new game lies in the old one's place")
check(code == "0", "the old game leaves without a crash (%s)" % code)
check("ERROR" not in log and "sound:" not in log, "and reads nothing any more once the files have changed places")
code, log, here = update("falls over")
check((here / (NAME + ".pck")).read_bytes() == (old / (NAME + ".pck")).read_bytes(), "a new game that does not start: the old one is back in its place")
check(code == "0" and "back, and the picture is (" in log, "and goes on, with everything it needs (%s)" % code)
server.shutdown()
print("ALL UPDATE CHECKS PASSED" if not failed else "%d FAILED" % failed)
sys.exit(failed > 0)
