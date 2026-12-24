"""Gerald the Turnip, who is having his tea. Quiet and dry: hardly any room around him."""
from sfx_core import *
from sfx_heap import china

DRY = (.05, .12)


def dry(name, when, **o):
    return sound(name, 1, when="Gerald: " + when, **{**dict(db=-21, voices=1, pitch=.02, room_=DRY), **o})


@dry("gerald_sip", "a long, unhurried sip of tea (1.5 s, then a small breath out)")
def _(r, k):
    d = 1.15; n = int(d * SR)
    flutter = np.clip(1 + .9 * slow_noise(r, n, 26), 0, 3)
    slurp = env(tf_noise(r, d, lambda t, f: bump(f, 1100 + 1300 * (t / d) ** 2, .22) + .45 * bump(f, 3100 + 900 * t / d, .25)) * flutter, (0, 0), (.12, .5), (.8, 1), (.97, .8), (1, 0))
    return mix(2.0, (0, slurp, 0), *[(t, bubble(r, r.uniform(500, 900), .035, .6), -9) for t in np.sort(r.uniform(.15, 1.05, 7))], (1.2, squelch(r, .06, 420, 260), -8), (1.42, throat(r, .4, [(0, 150), (1, 112)], ["ah", "uh"], .95, 1.8, 0, shape=((0, 0), (.2, 1), (1, 0))), -9))


@dry("gerald_saucer", "the cup is set down on its saucer, exactly in the middle")
def _(r, k):
    return mix(.6, (0, china(r, 1480, .06), 0), (.055, china(r, 1920, .035), -7), (.1, china(r, 1500, .03), -13), (0, plank(r, 480, .025, .4), -6))


@dry("gerald_hat_pops_off", "his hat pops off")
def _(r, k):
    return mix(.6, (0, bubble(r, 330, .07, 1.7), 0), (0, plank(r, 620, .03, .3), -4), (.03, whoosh(r, .2, 700, 1500, .4), -14), (.36, plank(r, 540, .035, .3), -9))


@dry("gerald_hm", "one deeply disappointed 'hm'")
def _(r, k):
    return throat(r, .62, [(0, 132), (.18, 138), (.55, 104), (1, 84)], ["mm", "mm", "nn"], 1.0, .12, .12, 27, shape=((0, 0), (.07, 1), (.4, .85), (1, 0)))
