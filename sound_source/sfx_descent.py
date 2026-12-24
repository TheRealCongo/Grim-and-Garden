"""The descent: the floor opens, the next boss reaches up, and down you go. In the order they are heard."""
from sfx_core import *
from sfx_boss import sob, silk, general
from sfx_heap import spoons, gloop, cloth, china
import bones as B


def fall(name, when, **o):
    return sound(name, 1, when=when, **{**dict(voices=1, room_=(.35, .9), pitch=.02), **o})


@fall("floor_crack", "the arena floor cracks open after the boss is composted (about 2 s)")
def _(r, k):
    y = mix(2.6, (0, stone(r, 240, .10), 1), (0, thud(125, 48, .5, 20, 9), 2), (.18, grind(r, 1.5, 150, (9, 22), 2.0), 0),
            (.1, env(tf_noise(r, 2.0, lambda t, f: bump(f, 75, .7) + .3 * bump(f, 260, .6)) * np.clip(1 + .7 * slow_noise(r, int(2.0 * SR), 9), 0, 3), (0, .2), (.7, 1), (1, 0)), 1))
    y += mix(2.6, *[(.35 + .16 * i + r.uniform(0, .07), (B.thigh, B.rib, B.pelvis, B.rib, B.jaw, B.rib, B.thigh, B.rib)[i](r, .9), -2 - (i % 3)) for i in range(8)])       # bones giving way
    y += mix(2.6, *[(.5 + .27 * i, creak(r, .24, [40, 90, 170], r.uniform(.8, 1.4)), -4) for i in range(5)], *[(.72 + .27 * i, plank(r, r.uniform(210, 380), .05, 1), -2) for i in range(5)])     # roots, one by one
    y = .5 * np.pad(y, (0, int(.6 * SR)))
    for i, t in enumerate((1.65, 1.93, 2.21)):            # it opens in three jerks (view.gd, JERKS), the last is the biggest
        y += mix(3.2, (t, stone(r, 215 - 16 * i, .12 + .02 * i), 1.5 * i - 2), (t, thud(125 - 9 * i, 46 - 5 * i, .4 + .15 * i, 18, 8), 1.7 * i - 1), (t + .03, crumbs(r, .4 + .2 * i, 40 + 25 * i, 400, 3000), 2 * i - 6))
    return y


@fall("grab_widow", "after the Duke: the Widow's long thorny arm takes you")
def _(r, k):
    return mix(2.0, (0, creak(r, .85, [14, 28, 45, 80], 1.1), 0), (.1, ticks(r, .8, rush_of(9, 26, .7), 700, 1700, .035), -2), (.15, silk(r, .7), -8), (.86, B.rib(r, 1, 1), 1), (.88, strike(r, [180, 372, 610, 980], [.12, .08, .05, .03], [1, .9, .7, .5], 1, 1, .25), 1), (.9, thud(140, 70, .2, 32, 20), 0), (1.02, sob(r, .8, 400, 311), -1))


@fall("grab_morell", "after the Widow: a row of gloved mushroom hands, heaving in step to a whistle")
def _(r, k):
    heave = lambda q: mix(.42, (0, thud(125, 62, .18, 32, 20), 1), (0, cloth(r, .18, 1, 500), -2), *[(.012 * i, throat(r, .2, [(0, 165 + 22 * i), (1, 118 + 18 * i)], ["oh", "mm"], .62 + .05 * i, .25, .3), -2) for i in range(3)], (.03, crumbs(r, .25, 20, 700, 3600), -6))
    return mix(2.1, (0, pea(r, .13, 2200), -3), (.18, heave(0), 0), (.62, pea(r, .13, 2200), -3), (.80, heave(1), 1), (1.24, pea(r, .13, 2300), -3), (1.42, heave(2), 3))


@fall("grab_count", "after Morell: the Count's hand of wet refuse in an evening glove; he coughs politely first")
def _(r, k):
    cough = lambda a: throat(r, .15, [(0, a), (1, a * .9)], ["uh", "mm"], 1.6, .7, .3, 13)
    return mix(2.1, (0, cough(112), -1), (.2, cough(124), 0), (.45, env(gloop(r, .75, 9, 120, 380), (0, .4), (1, 1)), 0), (.45, env(spoons(r, .7, 14), (0, .2), (1, 1)), -5), (1.2, splat(r, 2.0), 2), (1.2, thud(130, 55, .3, 26, 15), 1), (1.24, china(r, 1200), -7), (1.32, squelch(r, .5, 700, 220), -1))


@fall("yanked", "the undertaker as he is pulled under: annoyed, not afraid", room_=(.16, .3))
def _(r, k):
    return mix(.8, (0, throat(r, .16, [(0, 118), (1, 158)], ["mm", "uh"], 1.05, .12, .3), -1), (.17, throat(r, .36, [(0, 172), (.3, 150), (1, 88)], ["eh", "uh", "mm"], 1.05, .12, .55, 31), 0), (.12, cloth(r, .3, 2, 700), -6), (.4, crumbs(r, .3, 30, 1000, 4500), -7))


@fall("hat_drops_in", "the hat, alone on the edge")
def _(r, k):
    return mix(1.5, (0, throat(r, .12, [(0, 100), (1, 92)], ["mm"], 1.05, .1, .2), -14), (0, plank(r, 540, .05, .3), 0), (.17, plank(r, 575, .04, .3), -4), (.29, plank(r, 600, .03, .3), -8))


@fall("hat_taken", "the hand comes back for the hat and is gone with it (0.2 s)", room_=(.16, .3))
def _(r, k):
    felt = lambda d, a, z: env(tf_noise(r, d, lambda t, f: bump(f, a * (z / a) ** (t / d), .6)), (0, 0), (.15, 1), (1, 0))
    return mix(.6, (0, plank(r, 560, .035, .2), -3), (.02, felt(.09, 900, 1500), 0), (.10, felt(.22, 1300, 420), -2), (.13, thud(135, 70, .12, 34, 24), -4), (.14, crumbs(r, .3, 26, 800, 3600), -7))


@fall("long_fall", "falling between two worlds (2.6 s)", room_=(.5, 1.4))
def _(r, k):
    d = 2.6; n = int(d * SR)
    wind = env(tf_noise(r, d, lambda t, f: bump(f, 260 * 3.2 ** (t / d), .5) + .3 * bump(f, 1400, .5)), (0, .1), (.8, 1), (1, 0))
    coat = env(tf_noise(r, d, lambda t, f: bump(f, 620, .7)) * np.clip(np.sin(2 * np.pi * np.cumsum(np.linspace(6, 15, n)) / SR) + .2, 0, 2), (0, .3), (.8, 1), (1, 0))
    return mix(3.0, (0, wind, 0), (0, coat, -4), (.3, throat(r, 1.6, [(0, 150), (1, 74)], ["ah", "oh", "mm"], 1.05, .3, .1, shape=((0, 0), (.1, 1), (1, 0))), -7), (.9, B.rib(r, .8, 2), -6), (1.5, B.pelvis(r, .8), -6), (1.95, B.rib(r, .8, 4), -8))      # things on the way down


@fall("landing", "you land in the next world")
def _(r, k):
    return mix(1.5, (0, thud(150, 46, .5, 20, 10), 3), (0, B.pelvis(r, 1), 1), (0, crumbs(r, .8, 100, 600, 4200), 0), (.02, throat(r, .16, [(0, 140), (1, 95)], ["uh", "mm"], 1.05, .3, .4), -3), (.55, plank(r, 550, .05, .3), -4), (.68, plank(r, 585, .035, .3), -9))        # the hat again
