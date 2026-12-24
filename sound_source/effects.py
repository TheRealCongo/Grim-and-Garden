"""The ten sample effects. Usage: python effects.py"""
from synth import *

ORDER = ["shovel_swing", "shovel_hit_turnip", "scoop_mulch", "spray", "play_dead",
         "composting", "hurt", "wax_seal", "gourd_burst", "menu_confirm"]


def noise(rng, dur):
    return rng.standard_normal(int(dur * SR))


def thud(f0, f1, dur, fall=30, decay=12):
    """Something heavy landing: a low tone whose pitch drops at once."""
    t = tt(dur)
    return fades(np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * fall)) / SR) * np.exp(-t * decay), 0.0015, 0.04)


def squelch(rng, dur, f0, f1, wet=1.0):
    """Wet flesh: noise squeezed through a sliding, bubbling opening."""
    n = tf_noise(rng, dur, lambda t, f: bump(f, f0 * (f1 / f0) ** (t / dur), 0.33) + 0.35 * bump(f, 2.6 * f0 * (f1 / f0) ** (t / dur), 0.25))
    t = tt(dur)
    m = len(n)
    gargle = np.clip(0.55 + 0.6 * slow_noise(rng, m, 55), 0, 2)
    return fades(n * gargle * np.minimum(1, t / 0.006) * np.exp(-t * 3.2 / dur) * wet, 0.002, 0.03)


def drops(rng, buf, t0, t1, count, lo, hi, g):
    for _ in range(count):
        u = rng.uniform(0, 1) ** 1.5
        put(buf, bubble(rng, rng.uniform(lo, hi), rng.uniform(0.025, 0.06), rng.uniform(0.2, 0.7)), t0 + u * (t1 - t0), g * rng.uniform(0.3, 1) * (1 - 0.6 * u))


def grit(rng, buf, t0, t1, count, lo, hi, g, shape=1.0):
    """Crumbs of soil: many tiny filtered ticks."""
    for _ in range(count):
        d = rng.uniform(0.003, 0.014)
        x = noise(rng, d) * np.exp(-tt(d) * 5 / d)
        f = rng.uniform(lo, hi)
        x = band(x, f * 0.7, min(f * 1.4, 15000), 1)
        put(buf, x, t0 + rng.beta(1.3, 1.8) * (t1 - t0) * shape, g * rng.uniform(0.2, 1) ** 2)


def shovel_swing(rng):
    d = 0.46
    y = np.zeros(int(0.6 * SR))
    c = lambda t: 330 + 1250 * np.exp(-((t - 0.12) / 0.075) ** 2)
    air = tf_noise(rng, d, lambda t, f: bump(f, c(t), 0.42) + 0.22 * bump(f, 2.7 * c(t), 0.35))
    t = tt(d)
    env = np.exp(-(np.where(t < 0.12, (t - 0.12) / 0.055, (t - 0.12) / 0.10)) ** 2)
    put(y, air * env * (1 + 0.25 * slow_noise(rng, len(t), 45)), 0, 1)
    sleeve = tf_noise(rng, 0.2, lambda t, f: bump(f, 520, 0.6)) * np.sin(np.pi * tt(0.2) / 0.2) ** 2
    put(y, sleeve, 0.0, 0.22)                      # coat sleeve
    ring = modal(0.4, [1310, 2240, 3170], [0.3, 0.2, 0.12], [1, 0.6, 0.3])
    put(y, fades(ring * np.minimum(1, tt(0.4) / 0.05), 0.01), 0.08, 0.012)   # the blade hums
    return y


def shovel_hit_turnip(rng):
    y = np.zeros(int(0.75 * SR))
    crack = band(noise(rng, 0.02), 900, 6000) * np.exp(-tt(0.02) * 260)
    put(y, crack, 0, 0.8)
    put(y, modal(0.3, [612, 1130, 1870, 2960], [0.10, 0.09, 0.06, 0.04], [0.8, 0.7, 0.5, 0.3], rng, 0.02), 0, 0.22)   # flat of the blade, held in a hand
    put(y, thud(230, 104, 0.30, 38, 22), 0.002, 0.95)
    put(y, modal(0.25, [178, 296, 431, 655], [0.12, 0.09, 0.06, 0.04], [0.8, 0.9, 0.7, 0.4], rng, 0.03), 0.002, 1.1)   # dense root
    put(y, squelch(rng, 0.26, 1500, 380), 0.012, 3.0)
    drops(rng, y, 0.10, 0.42, 9, 600, 1500, 0.30)
    return y


def scoop_mulch(rng):
    y = np.zeros(int(1.05 * SR))
    d = 0.42
    t = tt(d)
    dig = tf_noise(rng, d, lambda t, f: bump(f, 700 + 1500 * t / d, 0.7)) * np.sin(np.pi * (t / d) ** 0.7) ** 1.3
    put(y, dig * np.abs(slow_noise(rng, len(t), 95)), 0, 0.75)
    grit(rng, y, 0.0, 0.5, 150, 700, 5200, 1.3)
    scrape = tf_noise(rng, 0.3, lambda t, f: bump(f, 2350 + 900 * t, 0.07) + bump(f, 3900 + 1300 * t, 0.06)) * np.sin(np.pi * tt(0.3) / 0.3)
    put(y, scrape, 0.06, 0.35)
    put(y, thud(170, 95, 0.20, 35, 26), 0.55, 0.40)    # the lump lands in the satchel
    put(y, squelch(rng, 0.17, 760, 330), 0.55, 1.2)
    grit(rng, y, 0.56, 0.9, 45, 900, 5000, 0.7)
    return y


def spray(rng):
    y = np.zeros(int(0.95 * SR))
    put(y, modal(0.06, [1450, 2600, 4100], [0.03, 0.02, 0.015], [1, 0.8, 0.4], rng, 0.03), 0, 0.5)    # trigger
    t = tt(0.07)
    put(y, fades(np.sin(2 * np.pi * np.cumsum(900 + 700 * t / 0.07) / SR) * np.sin(np.pi * t / 0.07), 0.004), 0.015, 0.07)   # dry little squeak
    d = 0.5
    t = tt(d)
    mist = tf_noise(rng, d, lambda t, f: bump(f, 5200 - 1700 * t / d, 0.55) + 0.35 * bump(f, 1500, 0.5) * np.exp(-t * 14))
    env = np.minimum(1, t / 0.012) * (np.exp(-t * 7) + 0.12 * np.exp(-t * 3))
    put(y, mist * env * (1 + 0.3 * slow_noise(rng, len(t), 120)), 0.075, 1)
    grit(rng, y, 0.25, 0.8, 38, 2500, 7000, 0.35)     # mist settling on leaves
    drops(rng, y, 0.35, 0.8, 4, 1300, 2300, 0.05)
    return y


def play_dead(rng):
    y = np.zeros(int(3.0 * SR))
    cloth = tf_noise(rng, 0.25, lambda t, f: bump(f, 900, 0.8)) * np.sin(np.pi * tt(0.25) / 0.25) ** 2
    put(y, cloth, 0, 0.35)
    for t0, g in ((0.17, 0.55), (0.30, 1.5)):          # knees, then the rest of them
        put(y, thud(130, 58, 0.45, 28, 11), t0, g)
        put(y, modal(0.2, [118, 187, 262], [0.12, 0.09, 0.07], [1, 0.7, 0.5], rng, 0.05), t0, 0.5 * g)
        put(y, lowpass(noise(rng, 0.12), 1400) * np.exp(-tt(0.12) * 38), t0, 0.35 * g)
    grit(rng, y, 0.31, 0.75, 70, 1200, 6000, 0.6)      # leaves thrown up
    put(y, modal(0.12, [540, 905, 1600], [0.06, 0.04, 0.02], [1, 0.5, 0.3]), 0.78, 0.30)      # the hat arrives
    put(y, modal(0.12, [560, 930, 1650], [0.05, 0.04, 0.02], [1, 0.5, 0.3]), 0.90, 0.13)
    d = 1.35                                           # last little sigh, held a moment too long
    t = tt(d)
    f0 = curve(t, [(0, 128), (0.18, 141), (0.8, 98), (d, 72)])
    s = voice(rng, f0, 0.20, [690, 1120, 2450], [400, 820, 2250], np.clip(t / 0.8, 0, 1),
              curve(t, [(0, 0), (0.12, 0.9), (0.6, 0.7), (1.1, 0.3), (d, 0)]))
    dark = np.clip(t / 1.0, 0, 1)
    s = lowpass(s, 4500) * (1 - dark) + lowpass(s, 1100) * dark
    s *= curve(t, [(0, 0), (0.16, 1), (0.45, 0.75), (1.0, 0.28), (d, 0)])
    put(y, fades(s, 0.02, 0.1), 1.25, 0.55)
    return y


def composting(rng):
    y = np.zeros(int(2.9 * SR))
    n = 46
    for i in range(n):                                 # slow plops becoming a simmer
        u = (i / n) ** 0.62
        f = rng.uniform(170, 420) * (1 + 1.3 * u)
        put(y, bubble(rng, f, rng.uniform(0.05, 0.13), rng.uniform(0.4, 1.0)), 0.02 + 1.75 * u + rng.uniform(0, 0.05), rng.uniform(0.3, 0.8))
    d = 2.0
    t = tt(d)
    mud = tf_noise(rng, d, lambda t, f: bump(f, 260 + 260 * t / d, 0.6)) * np.clip(0.4 + 0.6 * slow_noise(rng, len(t), 14), 0, 2)
    put(y, mud * np.sin(np.pi * (t / d) ** 1.3), 0, 0.45)
    put(y, creak(rng, 0.9, [22, 38, 60, 95, 140], 0.8) * curve(tt(0.9), [(0, 0), (0.3, 0.7), (0.8, 1), (0.9, 0)]), 1.05, 0.22)   # a stem stretching
    grit(rng, y, 1.0, 2.1, 60, 1800, 6500, 0.35)
    t = tt(0.09)
    put(y, fades(np.sin(2 * np.pi * np.cumsum(330 + 700 * (t / 0.09) ** 2) / SR) * np.sin(np.pi * t / 0.09), 0.003), 1.97, 0.55)   # it pops up
    for k, nm in enumerate(("A4", "D5", "F5")):        # soft wooden notes: this one is good for you
        f = hz(nm)
        put(y, fades(modal(0.75, [f, 3.95 * f, 9.2 * f], [0.55, 0.12, 0.03], [1, 0.22, 0.08]), 0.002), 2.03 + 0.085 * k, 0.42)
    return y


def hurt(rng):
    y = np.zeros(int(0.8 * SR))
    put(y, thud(190, 88, 0.22, 40, 22), 0, 0.9)
    put(y, lowpass(noise(rng, 0.06), 2600) * np.exp(-tt(0.06) * 80), 0, 0.7)
    d = 0.36                                           # "hrngh"
    t = tt(d)
    f0 = curve(t, [(0, 118), (0.06, 152), (0.2, 118), (d, 84)])
    s = voice(rng, f0, 0.09, [610, 1050, 2350, 3300], [330, 1180, 2200, 3100], np.clip((t - 0.1) / 0.16, 0, 1),
              1.0 + 0.25 * np.sign(np.sin(2 * np.pi * np.cumsum(f0 / 2) / SR)))
    put(y, fades(saturate(s * curve(t, [(0, 0), (0.035, 1), (0.17, 0.8), (d, 0)]), 0.8), 0.004, 0.04), 0.03, 1.3)
    cloth = tf_noise(rng, 0.2, lambda t, f: bump(f, 1500, 0.7)) * np.sin(np.pi * tt(0.2) / 0.2) ** 2
    put(y, cloth, 0.05, 0.25)
    return y


def wax_seal(rng):
    y = np.zeros(int(2.6 * SR))
    put(y, thud(170, 95, 0.18, 40, 26), 0, 1.0)        # the stamp goes down
    put(y, modal(0.12, [390, 640, 1180], [0.06, 0.05, 0.03], [1, 0.7, 0.5], rng, 0.02), 0, 0.5)
    put(y, squelch(rng, 0.14, 900, 520), 0.01, 0.35)   # warm wax gives
    for k, (nm, g) in enumerate((("A5", 0.7), ("C#6", 0.7), ("E6", 0.75), ("D6", 1.0), ("F6", 0.6), ("A6", 0.45))):
        f = hz(nm) * 2 ** (rng.uniform(-6, 6) / 1200)
        at = [0.20, 0.29, 0.38, 0.52, 0.535, 0.55][k]
        bell = modal(1.9, [f / 2, f, f * 1.0015, f * 1.193, f * 1.506, f * 2.0, f * 2.67, f * 3.76],
                     [0.7, 1.5, 1.2, 0.5, 0.4, 0.5, 0.22, 0.10], [0.10, 1, 0.5, 0.20, 0.12, 0.30, 0.16, 0.12])
        bell[:300] += 0.25 * band(noise(rng, 300 / SR + 1e-6)[:300], 2500, 9000) * np.exp(-np.arange(300) / 60)
        put(y, fades(bell, 0.0008, 0.3), at, 0.30 * g)
    return y


def gourd_burst(rng):
    y = np.zeros(int(1.6 * SR))
    put(y, band(noise(rng, 0.03), 700, 8000) * np.exp(-tt(0.03) * 170), 0, 1.6)      # the rind splits
    put(y, modal(0.3, [236, 398, 610, 905, 1390], [0.13, 0.10, 0.07, 0.05, 0.03], [1, 1, 0.8, 0.5, 0.4], rng, 0.03), 0, 1.0)   # hollow shell
    put(y, thud(190, 58, 0.6, 18, 9), 0.004, 1.5)
    d = 0.6
    t = tt(d)
    blast = tf_noise(rng, d, lambda t, f: 1 / (1 + (f / (300 + 5200 * np.exp(-t * 13))) ** 2.2)) * np.exp(-t * 9)
    put(y, blast, 0.002, 1.0)
    for t0, g in ((0.07, 0.8), (0.17, 0.6), (0.30, 0.5), (0.43, 0.35)):              # wet lumps landing
        put(y, squelch(rng, 0.15, rng.uniform(900, 1500), 350), t0, 3.2 * g)
        put(y, thud(140, 85, 0.12, 40, 30), t0, 0.5 * g)
    grit(rng, y, 0.25, 1.35, 60, 1600, 5200, 1.6)      # seeds pattering down
    return y


def menu_confirm(rng):
    y = np.zeros(int(0.8 * SR))
    lid = lambda k: modal(0.45, np.array([128, 203, 317, 466, 742, 1180]) * k, [0.26, 0.20, 0.13, 0.08, 0.05, 0.03],
                          [1.0, 1.0, 0.8, 0.6, 0.4, 0.25], rng, 0.015)
    for t0, g, k in ((0, 1.0, 1.0), (0.155, 0.62, 1.03)):
        put(y, fades(lid(k), 0.0008), t0, g)
        put(y, lowpass(noise(rng, 0.012), 3200) * np.exp(-tt(0.012) * 420), t0, 1.2 * g)       # knuckle
    put(y, modal(0.08, [1720, 2890, 4300], [0.05, 0.03, 0.02], [1, 0.6, 0.4], rng, 0.03), 0.163, 0.05)   # loose handle
    return y


def finish(rng, y, wet, t60):
    ir = room(rng, t60, 3000, 0.004)
    y = np.pad(y, (0, int(t60 * SR)))
    y = y + wet * signal.fftconvolve(y, ir)[:len(y)]
    y = lowpass(highpass(y, 35), 12000, 1)
    y /= np.abs(y).max()
    y = saturate(y, 1.3)
    g = db(-16 - loudest(y))
    for _ in range(6):                                 # match loudness, keep peaks under the ceiling
        z = limit(y * g, -2.0)
        g *= db(-16 - loudest(z))
    z = limit(y * g, -2.0)
    z -= z.mean()
    e = np.sqrt(np.convolve(z ** 2, np.ones(441) / 441, "same"))
    last = np.flatnonzero(e > db(-58))[-1] + int(0.03 * SR)
    z = fades(z[:last], 0.0007, 0.06)
    return z


if __name__ == "__main__":
    for i, name in enumerate(ORDER):
        rng = np.random.default_rng(700 + i)
        wet, t60 = {"wax_seal": (0.35, 0.8), "play_dead": (0.22, 0.45), "gourd_burst": (0.25, 0.55), "composting": (0.2, 0.4)}.get(name, (0.16, 0.3))
        z = finish(rng, globals()[name](rng), wet, t60)
        save_wav(os.path.join(OUT, name + "_1.wav"), z)
        print(f"{name:18s} {len(z)/SR:5.2f}s  loudest {loudest(z):6.1f}  peak {20*np.log10(np.abs(z).max()):5.1f}")
