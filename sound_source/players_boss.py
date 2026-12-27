"""python players_boss.py <SOUND_WORK> <new work> <out folder> [layers]: the layers of the boss tune that have recorded players (engine, duke, widow, morell, count).
Same room and same tape as band.py, and every layer exactly as loud as the computed one, so boss_layers.json stays as it is. banjo and panic are not touched.
With a list like morell,count the other layers are taken from the out folder, where they lie from before."""
import sys, os, json; SRC = os.path.dirname(os.path.abspath(__file__)); OLD, NEW, OUT_ = [os.path.abspath(p) for p in sys.argv[1:4]]; ONLY = sys.argv[4].split(",") if len(sys.argv) > 4 else ["engine", "duke", "widow", "morell", "count"]; os.environ["SOUND_WORK"] = OLD; sys.path.insert(0, SRC); os.chdir(SRC)
import numpy as np
import band as t, music_b2 as b
from synth import *
_, _, send = t.boss(); old = t.mix_layers(send); g = db(-3) / max(np.abs(y).max() for y in old.values()); old = {k: y * g for k, y in old.items()}
t.WORK = NEW; new = t.mix_layers({k: send[k] for k in ONLY}); dec = lambda p: np.frombuffer(ffmpeg("-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-").stdout, "<f4").reshape(-1, 2).T.astype(float)
both = dict(old)
for k in old:                                             # layers made before, already in the out folder
    p = os.path.join(OUT_, f"music_boss_{k}.ogg")
    if k not in ONLY and os.path.exists(p): both[k] = dec(p)
for k, y in new.items():
    y = y * db(lufs(old[k]) - lufs(y)); y -= y.mean(1, keepdims=True); both[k] = y; tmp = os.path.join(NEW, f"music_boss_{k}.wav"); save_wav(tmp, y); r = ffmpeg("-y", "-i", tmp, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "5", os.path.join(OUT_, f"music_boss_{k}.ogg")); assert r.returncode == 0
    print(k, y.shape[1], "samples, was", old[k].shape[1], "; LUFS", round(lufs(old[k]), 2), round(lufs(y), 2), "; peak", *[round(20 * np.log10(np.abs(x).max()), 1) for x in (old[k], y)], "; step at the join against the steepest in the second around it", *[round(float(np.abs(x[:, 0] - x[:, -1]).max() / max(np.abs(np.diff(x[:, :SR // 2])).max(), np.abs(np.diff(x[:, -SR // 2:])).max())), 2) for x in (old[k], y)])
T = json.load(open(os.path.join(SRC, "boss_layers.json"))); print("table", T["samples"], "samples, layers", T["stems"])
for who, q in T["table"].items():
    o, n = [sum(d[k] * db(v) for k, v in zip(T["stems"], q["layers"]) if v > -60) for d in (old, both)]; print(f"{who:12s} LUFS {lufs(o):.2f} -> {lufs(n):.2f}, peak {20 * np.log10(np.abs(o).max()):.1f} -> {20 * np.log10(np.abs(n).max()):.1f}")
    for nm, x in (("old", o), ("new", n)): save_wav(os.path.join(NEW, f"{who}_{nm}.wav"), x)
