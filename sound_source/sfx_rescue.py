"""Gerald walks in on the last fight, with a cross under his hat. The band has stopped for him, so everything here is heard
in silence, and may be small. The tune of that fight is in G minor and played slow (HIS): the cross answers in major."""
from sfx_core import *
from sfx_boss import BIGROOM
from sfx_heap import count, gloop, spoons, china, cloth
from sfx_loops import hummed
from sfx_world import chimes
import bones as B

HIS = .92                                                # boss_layers.json: how fast, and so how low, the Count's tune is played


def pipes(r, notes, d, tail):
    """A small, badly kept organ: every pipe speaks in its own time, with a puff first, and sinks a little when the wind goes."""
    n = int((d + tail) * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for nm in notes:
        for rank, g in ((1, 1), (2, .6), (3, .22), (4, .28)):
            late = abs(r.normal(.012, .008)) + .012 / rank; f = hz(nm) * HIS * rank * 2 ** (r.normal(0, 5) / 1200)
            if f > 5000: continue
            a = np.clip((t - late) / (.03 + .02 / rank), 0, 1) * np.clip((d + r.uniform(0, .05) - t) / .07, 0, 1)
            fr = f * (1 - .035 * np.exp(-np.clip(t - late, 0, None) / .02) - .02 * np.clip((t - d) / .06, 0, 1)) * (1 + .002 * slow_noise(r, n, 5))
            y += g * a * (hum(fr, .07, r) + .3 * hum(2 * fr, .1, r) + .12 * hum(3 * fr, .15, r))
            puff = band(r.standard_normal(n), 1.5 * f, min(5 * f, 9000), 1); y += .5 * g * puff / np.std(puff) * np.exp(-np.clip(t - late, 0, None) / .018) * (t > late)
    wind = tf_noise(r, n / SR + .01, lambda u, f: bump(f, 700, 1))[:n]
    return y + .05 * wind / np.std(wind) * np.std(y) * np.clip((d + .1 - t) / .1, 0, 1)


def singers(r, notes, d):
    """The ones in the back row, who were told to come in on "ah"."""
    y = np.zeros(int((d + .3) * SR))
    for nm in notes:
        for _ in range(3):
            f = hz(nm) * HIS * 2 ** (r.normal(0, 11) / 1200)
            put(y, throat(r, d * r.uniform(.9, 1.05), [(0, f * .94), (.12, f), (.8, f), (1, f * .97)], ["ah", "ah", "oh"], r.uniform(.85, 1.1) * (1 if f < 260 else .8), .10, .0, 24, shape=((0, 0), (.14, 1), (.75, .85), (1, 0))), abs(r.normal(.02, .015)), r.uniform(.6, 1))
    return y


@sound("band_stops", 1, db=-19, voices=1, pitch=0, when="the band stops dead: a hand on the strings, and one bone that nobody caught", room_=BIGROOM)
def _(r, k):
    return mix(1.3, (0, pluck(r, "G3", .2, .5, 1.0), -4), (.004, plank(r, 170, .06, .3), -3), (.02, thud(95, 60, .14, 30, 22), -4), (.46, B.rib(r, .6, 2), -7), (.60, B.rib(r, .35, 2), -13), (.68, B.rib(r, .2, 2), -19))


@sound("band_back", 1, db=-17, voices=1, pitch=0, when="somebody in the band counts: two bones and a teaspoon, and at 0.6 s they all play again", room_=(.2, .4))
def _(r, k):
    return mix(.75, (.001, B.thigh(r, .8), 0), (.30, B.thigh(r, .9), 1), (.45, B.rib(r, .7, 1), -5), (.45, spoons(r, .06, 2), -10))


@sound("gerald_step", 4, db=-24, voices=2, pitch=.05, when="one small, unhurried step", room_=(.2, .5))
def _(r, k):
    return mix(.2, (0, thud(190 + 14 * k, 120, .05, 40, 60), 0), (.004, squelch(r, .04, 700, 420), -8), (.0, crumbs(r, .06, 5, 900, 3200), -11))


@sound("gerald_hums_in", 1, db=-22, vol=-6, voices=1, pitch=0, when="he hums on his way in; the last note stays in the air when he sees who is there", room_=(.25, .7))
def _(r, k):
    x = hummed(r, "D3:.62 F3~:.42 E3:.5 C3~:.36"); return x


@sound("gerald_hat_lifted", 1, db=-20, voices=1, pitch=.02, when="he lifts his bowler, politely; something under it knocks against the brim (0.9 s)", room_=(.2, .5))
def _(r, k):
    return mix(.95, (0, cloth(r, .3, 2, 900), -9), (.05, bubble(r, 240, .06, 1.1), -3), (.05, plank(r, 430, .03, .2), -8), (.52, metal(r, 1650, .22, .5, None, .4), -7), (.60, metal(r, 1720, .12, .5, None, .5), -13))


@sound("cross_drawn", 1, voices=1, pitch=0, when="the cross is out: a shimmer, and at 0.45 s an organ and a choir who had been waiting for this", room_=(.5, 1.6))
def _(r, k):
    glint = mix(1.4, *[(.02 + .33 * u ** .8, bell(r, hz(n) * HIS, .7, .12), -6 + 3 * u) for u, n in zip(np.linspace(0, 1, 7), ("D6", "G6", "B6", "D7", "G6", "B6", "G7"))], (.0, metal(r, 2100, .5, .8), -9), (.05, env(tf_noise(r, .5, lambda t, f: bump(f, 4200 + 5000 * t, .5)), (0, 0), (.75, 1), (1, 0)), -10))
    return mix(2.1, (0, glint, 1), (.45, pipes(r, ("G2", "D3", "G3", "B3", "D4", "G4"), .55, .25), 1), (.45, singers(r, ("G3", "D4", "B4"), .75), -2), (.45, thud(105, 50, .25, 22, 14), -10))


@sound("count_burnt", 1, voices=1, pitch=0, when="the cross burns him: a sizzle for 1.5 s, and he howls, to the spoons in his sleeves", room_=BIGROOM)
def _(r, k):
    n = int(1.6 * SR); u = np.linspace(0, 1, n)
    fat = tf_noise(r, 1.6, lambda t, f: bump(f, 5600 - 1500 * t, .8) + .35 * bump(f, 1900, .6))[:n] * np.clip(.55 + .8 * slow_noise(r, n, 70), 0, 3)
    pops = crumbs(r, 1.6, 130, 1500, 7000)[:n]; pops = pops / (np.abs(pops).max() + 1e-9)
    sizzle = env(fat / np.std(fat) + 6 * pops, (0, 0), (.015, 1.2), (.35, .8), (1, 0))
    howl = count(r, 1.25, [(0, 135), (.10, 262), (.34, 238), (.5, 250), (.8, 140), (1, 74)], ["ah", "oh", "ah", "oh", "oo", "mm"], growl=.5, breath=.15, shape=((0, 0), (.04, 1), (.75, .9), (1, 0)))
    return mix(1.9, (0, sizzle, -7), (.09, howl, 3), (.0, thud(140, 60, .16, 30, 18), -4), (.25, spoons(r, .9, 14), -10), (.5, gloop(r, .9, 9, 160, 520), -8), (1.35, china(r, 1500), -13))


@sound("portrait_found", 1, db=-18, voices=1, pitch=.02, when="a hidden picture: lifted off its nail, the dust blown away, and he makes a small, pleased noise", room_=(.22, .5))
def _(r, k):
    d = .42; n = int(d * SR)
    blow = env(tf_noise(r, d, lambda t, f: bump(f, 1100 + 900 * t, .7) + .35 * bump(f, 3600, .7)) * np.clip(1 + .4 * slow_noise(r, n, 30), 0, 2), (0, 0), (.12, 1), (.5, .7), (1, 0))
    dust = env(tf_noise(r, .9, lambda t, f: bump(f, 5200 - 2600 * t, .6)), (0, 0), (.15, 1), (1, 0))
    pleased = [(t, throat(r, l, p, ["mm", "nn", "mm"], 1.12, .16, .06, 24, shape=((0, 0), (.12, 1), (.6, .8), (1, 0))), g) for t, l, p, g in ((.95, .17, [(0, 118), (1, 108)], -3), (1.19, .42, [(0, 112), (.35, 152), (1, 128)], 0))]
    return mix(2.0, (0, creak(r, .16, [34, 58], .6), -5), (.15, plank(r, 310, .06, .5), -5), (.19, plank(r, 235, .05, .4), -10), (.36, blow, 0), (.52, dust, -11), (.6, crumbs(r, .5, 26, 1800, 6000, 1.5), -12), *pleased)
