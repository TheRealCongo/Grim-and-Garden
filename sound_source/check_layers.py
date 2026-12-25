"""Do all players together still make the tune it was? Compares the decoded files with the single file, and with what the codec alone changes.
The single files are in sound_source/single: they are what was approved, and the game does not need them."""
import os, sys
import numpy as np
from scipy import signal
from synth import lufs, SR, OUT, HERE
from music_b2 import WORK
from band import PLAYERS
import subprocess, wave

BANDS = [(20, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 16000)]
db = lambda v: 20 * np.log10(max(v, 1e-9))


def ogg(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, creationflags=0x08000000).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).T.astype(float)


def bands(x):
    p = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(x.shape[1], 1 / SR)
    return np.array([10 * np.log10(p[:, (f >= a) & (f < b)].sum() + 1e-12) for a, b in BANDS])


if __name__ == "__main__":
    for name in sys.argv[1:] or PLAYERS:
        one = ogg(os.path.join(HERE, "single", f"music_{name}.ogg")); parts = [ogg(os.path.join(OUT, f"music_{name}_{k}.ogg")) for k in PLAYERS[name]]; room = parts[0]; both = sum(parts)
        with wave.open(os.path.join(WORK, f"music_{name}.wav")) as w: mix = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).T / 32767
        print(name, "samples", one.shape[1], *[p.shape[1] for p in parts])
        n = one.shape[1]; lag = int(np.argmax(signal.fftconvolve(both[0][:SR * 20], one[0][:SR * 20][::-1])) - SR * 20 + 1)
        print("  LUFS %.2f / %.2f   peak %.2f / %.2f   shift %d samples" % (lufs(one), lufs(both), db(np.abs(one).max()), db(np.abs(both).max()), lag))
        print("  level per band, new minus old:", np.round(bands(both) - bands(one), 2))
        print("  difference below the tune, dB:   old file vs mix", np.round(bands(mix) - bands(one - mix), 1), " layers vs mix", np.round(bands(mix) - bands(both - mix), 1))
        e = lambda x: np.sqrt((x[:, :n // 4096 * 4096] ** 2).mean(0).reshape(-1, 4096).mean(1)); r = 20 * np.log10(e(both) / np.maximum(e(one), 1e-4))
        print("  loudness every 0.09 s, new minus old: worst %.2f dB" % np.abs(r).max(), " seam step old %.4f new %.4f" % (np.abs(one[:, 0] - one[:, -1]).max(), np.abs(both[:, 0] - both[:, -1]).max()))
        print("  room alone LUFS %.1f, bands under the whole tune:" % lufs(room), np.round(bands(room) - bands(one), 1))
        print("  LUFS as they leave, all to the last:", *[round(lufs(sum(parts[:k])), 1) for k in range(len(parts), 0, -1)])
