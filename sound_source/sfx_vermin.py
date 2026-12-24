"""Every kind in ENEMIES but the bosses. Each has its own way of making noise, so a warning is known by ear:
turnip growls, grub gurgles, puffball inflates, wasp buzzes up, beetle paws the ground, briarling ticks faster and faster,
needler draws a string, bone mole rumbles and rattles, pallbearer creaks like a lid, private toots, mortar ratchets,
hog snorts twice, sergeant draws iron."""
from sfx_core import *

WIND = dict(turnip=.5, grub=.6, puffer=.7, wasp=.35, beetle=.8, briarling=.4, needler=.75, mole=.65, pallbearer=.85, private=.45, mortar=.6, hog=.65, sergeant=.8)
BIG = ("beetle", "pallbearer", "sergeant")


def leafy(r, d=.25, n=40):
    return crumbs(r, d, n, 2200, 7500)


def pig(r, d, a, b, size=.8, up=1.0):
    """A snort: air pulled through a wet nose."""
    x = throat(r, d, [(0, a), (.4, b * up), (1, a * .8)], ["nn", "eh", "nn"], size, .9, 1.0, 38, shape=((0, 0), (.15, 1), (.6, .8), (1, 0)))
    return x


def turnip(m, r, k):
    v = lambda d, p, w, **o: throat(r, d, p, w, .72, **{**dict(breath=.18, growl=.8, rasp=30), **o})
    if m == "notice": return mix(.45, (0, v(.24, [(0, 190), (1, 330)], ["rr", "eh"]), 0), (0, leafy(r, .2, 30), -8))
    if m == "windup": return mix(.62, (0, v(.48, [(0, 125), (1, 290)], ["mm", "rr", "ah"], growl=1, rasp=27, shape=((0, .15), (.85, 1), (1, 0))), 0), (0, env(leafy(r, .46, 90), (0, .2), (1, 1)), -9))
    if m == "attack": return mix(.5, (0, v(.20, [(0, 330), (1, 210)], ["ah", "eh"], growl=.5), 0), (0, whoosh(r, .26, 500, 1700, .35), -3), (.03, leafy(r, .2, 26), -10))
    if m == "hurt": return mix(.4, (0, v(.17, [(0, 300 + 50 * k), (1, 170)], ["eh", "uh"], growl=.5), 0), (0, plank(r, 230, .06), -7))
    return mix(1.0, (0, splat(r, .9), 0), (.05, v(.5, [(0, 280 - 40 * k), (.3, 230), (1, 80)], ["ah", "oh", "mm"], growl=1, rasp=19 + 6 * k), -2), (.35, leafy(r, .35, 40), -9))


def grub(m, r, k):
    v = lambda d, p, w, **o: throat(r, d, p, w, 1.15, **{**dict(breath=.1, growl=.25, rasp=9, shake=.03), **o})
    def gargle(d, lo, hi, n):
        y = np.zeros(int((d + .15) * SR))
        for i in range(n): put(y, bubble(r, lo * (hi / lo) ** (i / n) * r.uniform(.9, 1.1), r.uniform(.08, .14), .8), d * i / n, r.uniform(.6, 1))
        return y
    if m == "notice": return mix(.6, (0, v(.32, [(0, 150), (.5, 210), (1, 175)], ["oo", "oh", "oo"]), 0), (.05, gargle(.2, 300, 420, 3), -8))
    if m == "windup": return mix(.72, (0, gargle(.50, 120, 330, 7), 0), (0, v(.55, [(0, 70), (1, 135)], ["mm", "oo", "oh"], rasp=11, growl=.5, shape=((0, .2), (.9, 1), (1, 0))), -3))
    if m == "attack": return mix(.8, (0, thud(125, 52, .35, 26, 13), 0), (0, splat(r, 1.0), 3), (0, v(.2, [(0, 160), (1, 90)], ["oh", "uh"]), -6))
    if m == "hurt": return mix(.5, (0, squelch(r, .16, 620 + 120 * k, 260), 0), (.0, v(.24, [(0, 230 + 30 * k), (.3, 260), (1, 150)], ["oh", "oo"]), 0))
    return mix(1.3, (0, v(.6, [(0, 190 + 25 * k), (.3, 170), (1, 62)], ["oh", "oo", "mm"], growl=.6, rasp=8), 0), (.25, gargle(.4, 420, 150, 7), -3), (.68, splat(r, 1.5), 1), (.8, air(r, .35, [(0, 900), (1, 500)], .6), -10))


def puffer(m, r, k):
    def balloon(d, a, b, steps):                           # rubber skin stretching in little jerks
        n = int(d * SR); u = np.linspace(0, 1, n)
        at = np.r_[0, np.sort(r.uniform(0, 1, steps - 1)) * .3 + np.linspace(0, 1, steps + 1)[1:-1] * .7, 1]; go = PchipInterpolator(at, np.linspace(0, 1, steps + 1) ** r.uniform(.8, 1.3))(u)      # it gives a little, sticks, gives again
        f = a * (b / a) ** go * (1 + .035 * slow_noise(r, n, 34) + .02 * slow_noise(r, n, 90))
        y = harmonics(f, lambda q: 1 / q ** 1.5, r, 1.1) * np.clip(.65 + .6 * slow_noise(r, n, steps / d * 1.5), .08, 1.6) + .5 * tf_noise(r, d, lambda t, q: bump(q, np.interp(t, u * d, f) * 1.5, .5))[:n]
        return mode_filter(y, [1100, 2300], [.01, .006], [1, .6], .4)
    if m == "notice": return mix(.45, (0, balloon(.2, 500, 760, 2), 0), (0, air(r, .22, [(0, 900), (1, 1800)], .5), -4))
    if m == "windup": return mix(.8, (0, air(r, .66, [(0, 420), (1, 2900)], .38, (0, .1), (.92, 1), (1, 0)), 0), (.06, env(balloon(.58, 480, 1350, 6), (0, .3), (1, 1)), -6))
    if m == "attack": return mix(.75, (0, thud(230, 95, .16, 30, 26), -1), (0, env(band(white(r, .5), 500, 3800, 1), (0, 1), (.12, .5), (1, 0)), 0), (0, throat(r, .1, [(0, 260), (1, 170)], ["oo", "uh"], .7, .5), -3))
    if m == "hurt": return mix(.4, (0, balloon(.15, 900 + 200 * k, 520, 2), 0), (0, squelch(r, .1, 900, 500), -4), (.02, air(r, .2, [(0, 2500), (1, 1200)], .5), -7))
    n = .75 + .15 * k                                      # the air goes out of it, with dignity
    return mix(1.3, (0, squelch(r, .14, 1100, 500), -2), (.04, air(r, n, [(0, 2600), (.5, 1500), (1, 500)], .3, (0, 0), (.05, 1), (.7, .6), (1, 0)), 0),
               (.04, throat(r, n, [(0, 420 + 60 * k), (.4, 300), (1, 95)], ["ee", "eh", "oo"], .7, .2, 1, 17, shape=((0, 0), (.05, 1), (.7, .8), (1, 0))), -3))


def wasp(m, r, k):
    if m == "notice": return wings(r, .28, [(0, 190), (.5, 300), (1, 250)])
    if m == "windup": return mix(.4, (0, wings(r, .34, [(0, 210), (1, 560)], ((0, .3), (.9, 1), (1, 0)), .4), 0))
    if m == "attack": return mix(.42, (0, wings(r, .28, [(0, 620), (.35, 540), (1, 270)], ((0, .4), (.3, 1), (1, 0))), 0), (0, whoosh(r, .24, 900, 3000, .3), -5))
    if m == "hurt": return mix(.35, (0, wings(r, .16, [(0, 380 + 90 * k), (.3, 240), (1, 400)], ((0, 1), (.3, .3), (.5, 1), (1, 0))), 0), (0, stone(r, 1300, .02), -6))
    w = wings(r, .62, [(0, 420 + 60 * k), (.4, 210), (1, 60)], ((0, 1), (.5, .8), (1, 0)))
    w = w * np.clip(2.5 * (sway(np.linspace(34, 9, len(w)), len(w), r) + .45), 0, 1)
    return mix(.9, (0, lowpass(w, 6000), 0), (.6, ticks(r, .15, [0, .07], 1300, 1900, .02), -7), (0, squelch(r, .07, 1500, 800), -5))


def beetle(m, r, k):
    snort = lambda d, a: throat(r, d, [(0, a), (1, a * .75)], ["nn", "uh"], 1.4, 1.0, 1.0, 26)
    paw = lambda: mix(.22, (0, air(r, .17, [(0, 380), (1, 850)], .6, (0, 0), (.3, 1), (1, 0)), 0), (0, crumbs(r, .16, 26, 600, 3200), -2), (.0, thud(95, 60, .1, 40, 30), -1))
    if m == "notice": return mix(.6, (0, snort(.34, 82), 0), (.05, ticks(r, .3, [0, .05, .12], 500, 800, .04), -8))
    if m == "windup": return mix(.95, (.02, paw(), -2), (.28, paw(), -1), (.54, paw(), 1), (.5, snort(.28, 74), -1))
    if m == "attack":
        y = mix(1.3, (0, snort(.22, 105), 0))
        return y + mix(1.3, *[(.10 + .098 * i + r.uniform(-.01, .01), mix(.2, (0, thud(105, 62, .11, 36, 30), 0), (0, crumbs(r, .12, 10, 600, 3000), -5), (0, plank(r, 260, .04), -6)), -4 + .3 * min(i, 8)) for i in range(11)])
    if m == "hurt": return mix(.55, (0, snort(.26, 98 + 12 * k), 0), (0, plank(r, 180, .08), -2), (0, squelch(r, .1, 700, 350), -6))
    return mix(1.7, (0, snort(.55, 92 - 8 * k), 0), (.38, thud(110, 45, .45, 24, 11), 3), (.38, plank(r, 280, .10, .9), 3), *[(.62 + sum(.2 * .72 ** j for j in range(i)), plank(r, 235 + 14 * i, .06), -4 - 2 * i) for i in range(6)], (.4, crumbs(r, .5, 50, 600, 3500), -7))


def briarling(m, r, k):
    legs = lambda d, a, b, lo=2300, hi=5200: ticks(r, d + .08, rush_of(a, b, d), lo, hi, .012)
    chirp = lambda d, a, b: env(harmonics(np.linspace(a, b, int(d * SR)) * (1 + .03 * slow_noise(r, int(d * SR), 60)), lambda q: 1 / q ** 1.6, r, 1.2) * (1 + .7 * sway(48, int(d * SR), r)), (0, 0), (.1, 1), (1, 0))
    if m == "notice": return mix(.4, (0, legs(.2, 22, 30), 0), (.04, chirp(.12, 1500, 2100), -4))
    if m == "windup": return mix(.5, (0, env(legs(.38, 11, 62), (0, .5), (1, 1)), 0), (.02, air(r, .37, [(0, 3200), (1, 6400)], .35, (0, .1), (.9, 1), (1, 0)), -5))
    if m == "attack": return mix(.4, (0, air(r, .2, [(0, 5200), (1, 2600)], .45, (0, .3), (.2, 1), (1, 0)), 0), (.13, stone(r, 1500, .02), 0), (.155, stone(r, 1900, .015), -4))
    if m == "hurt": return mix(.35, (0, chirp(.15, 1900 + 300 * k, 1250), 0), (0, ticks(r, .12, [0, .02, .045], 1200, 2200, .02), -2))
    return mix(1.0, (0, chirp(.32, 1800 + 250 * k, 650), -1), (.02, ticks(r, .75, sorted(r.uniform(.03, .6, 22) ** 1.3), 800, 2600, .025), 0), (.25, air(r, .5, [(0, 1500), (1, 900)], .7), -11))


def needler(m, r, k):
    pins = lambda n, d: mix(d + .3, *[(r.uniform(0, d), metal(r, r.uniform(2300, 3900), .16, .6), r.uniform(-9, 0)) for _ in range(n)])
    def tension(d):                                        # a gut string pulled tight over wood
        n = int(d * SR); f = 210 * 2.1 ** (np.linspace(0, 1, n) ** 1.3) * (1 + .006 * slow_noise(r, n, 15))
        return env(mode_filter(harmonics(f, lambda q: 1 / q ** .8), [650, 1250, 2300], [.02, .012, .008], [1, .8, .5], .1) * np.clip(.7 + .5 * slow_noise(r, n, 50), 0, 2), (0, .1), (.9, 1), (1, 0))
    if m == "notice": return mix(.55, (0, pins(4, .12), 0), (0, tension(.2), -6))
    if m == "windup": return mix(.85, (0, tension(.72), 0), (0, creak(r, .7, [9, 14, 26], .8), -2))
    if m == "attack": return mix(.65, (0, fades(speed(np.r_[strike(r, [175, 352, 531, 712, 1070, 1440], [.3, .22, .15, .1, .07, .05], [1, .9, .8, .6, .5, .4], .9, .9, .4)], 1.0), .0005, .1), 0), (.012, whoosh(r, .2, 1800, 5200, .25, .35), -5), (0, metal(r, 2700, .12), -9))
    if m == "hurt": return mix(.55, (0, pins(6, .1), 0), (0, squelch(r, .1, 800 + 200 * k, 420), -4), (0, throat(r, .13, [(0, 420 + 60 * k), (1, 280)], ["ee", "eh"], .6, .2, .4), -4))
    return mix(1.4, (0, squelch(r, .16, 900, 350), -3), (0, throat(r, .3, [(0, 430 + 60 * k), (1, 150)], ["ee", "uh"], .6, .2, .6), -4),
               *[(.08 + .9 * u ** 1.7, metal(r, r.uniform(2000, 4300), .13, .6), -2 - 9 * u) for u in np.sort(r.random(17))])


def mole(m, r, k):
    import bones as B
    rumble = lambda d, *s: env(tf_noise(r, d, lambda t, f: bump(f, 95, .6) + .25 * bump(f, 320, .6)) * np.clip(1 + .8 * slow_noise(r, int(d * SR), 17), 0, 3), *s)
    claws = lambda n, d: mix(d + .15, *[(d * i / n + r.uniform(-.01, .01), B.rib(r, .8, r.integers(5)), -3 + 3 * i / n) for i in range(n)])
    if m == "notice": return mix(.5, (0, rumble(.35, (0, 0), (.3, 1), (1, 0)), 0), (.08, claws(2, .1), -3))
    if m == "windup": return mix(.78, (0, rumble(.64, (0, .15), (.9, 1), (1, 0)), -7), *[(t, B.rib(r, .8, v), g) for t, v, g in ((.03, 0, -2), (.10, 2, -1), (.27, 0, -1), (.34, 2, 0), (.50, 0, 0), (.57, 2, 1))], (.1, crumbs(r, .5, 50, 600, 3000), -10))       # digs with both hands: click-clack, click-clack, click-clack
    if m == "attack": return mix(.85, (0, thud(130, 50, .4, 24, 12), 1), (0, B.thigh(r, 1), 1), (.01, B.pelvis(r, .9), 0), (.02, crumbs(r, .6, 80, 600, 3800), -2))
    if m == "hurt": return mix(.5, (0, B.jaw(r, .9), 0), (.0, B.rib(r, .8, (k * 2) % 5), -2), (.02, throat(r, .14, [(0, 330 + 50 * k), (1, 210)], ["nn", "eh"], .8, .5, .5), -5))
    order = [B.pelvis, B.thigh, B.rib, B.rib, B.jaw, B.rib, B.rib, B.fingers]
    return mix(1.3, (0, throat(r, .28, [(0, 300 + 40 * k), (1, 120)], ["eh", "nn"], .8, .5, .7), -4), *[(.05 + .085 * i + r.uniform(0, .04), f(r, .8), -1 - 1.0 * i) for i, f in enumerate(order)], (.15, crumbs(r, .6, 40, 600, 3500), -8))


def pallbearer(m, r, k):
    box = lambda f=88, g=.8: mix(.5, (0, plank(r, f, .26, g), 0), (0, plank(r, f * 1.52, .18, g), -2), (.006, plank(r, f * 3.4, .08, 1), 0))
    hum = lambda d, a, b, **o: throat(r, d, [(0, a), (1, b)], ["mm", "oo", "mm"], 1.45, .08, .3, 21, **o)
    if m == "notice": return mix(.75, (0, box(120, .6), -2), (.1, hum(.45, 82, 98), 0))
    if m == "windup": return mix(1.0, (0, creak(r, .82, [8, 13, 19, 31], 1.9), 0), (0, hum(.8, 58, 88, shape=((0, .2), (.9, 1), (1, 0))), -3))
    if m == "attack": return mix(1.0, (0, box(74, .9), 2), (0, thud(105, 44, .45, 24, 10), 1), (.09, box(96, .5), -9), (.0, crumbs(r, .4, 30, 700, 3200), -10))
    if m == "hurt": return mix(.6, (0, hum(.3, 118 + 14 * k, 84, shape=((0, 0), (.08, 1), (1, 0))), 0), (0, squelch(r, .12, 600, 300), -3), (0, plank(r, 170, .08), -5))
    return mix(2.0, (0, hum(.7, 105 - 8 * k, 48, shape=((0, 0), (.1, 1), (.7, .7), (1, 0))), 0), (.55, box(70), 4), (.55, thud(100, 42, .5, 22, 9), 2), (.85, box(108, .6), -4), (1.05, box(116, .5), -8), (1.18, box(121, .4), -12), (.6, metal(r, 900, .3), -13), (.65, crumbs(r, .7, 40, 700, 3500), -10))


def private(m, r, k):
    toot = lambda d, a, b=None, g=.9: throat(r, d, [(0, a * .9), (.12, a), (1, b or a)], ["oo", "ah"], .62, .06, 0, kazoo=g, shape=((0, 0), (.06, 1), (.8, .9), (1, 0)))
    kit = lambda: ticks(r, .2, [0, .03, .075, .1], 2400, 3800, .02)
    if m == "notice": return mix(.42, (0, toot(.12, 392, 466), 0), (.1, kit(), -9))
    if m == "windup": return mix(.55, (0, toot(.12, 392), -1), (.17, toot(.25, 587), 0), (0, kit(), -9), (.17, stone(r, 900, .02), -6))
    if m == "attack": return mix(.45, (0, toot(.22, 698, 500), 0), (0, whoosh(r, .24, 700, 2300, .3), -4), (.02, kit(), -11))
    if m == "hurt": return mix(.35, (0, toot(.13, 620 + 90 * k, 420), 0), (0, metal(r, 1250, .10, .6), -5), (0, squelch(r, .08, 900, 500), -5))
    return mix(1.2, (0, toot(.2, 587 + 60 * k, 440), 0), (.2, toot(.36, 392, 185), -1), (.45, metal(r, 1050, .22, .7), -3), (.62, metal(r, 1110, .16, .7), -7), (.73, metal(r, 1150, .12, .7), -10), (.8, metal(r, 1170, .1, .7), -13), (0, squelch(r, .12, 900, 400), -4))


def mortar(m, r, k):
    pot = lambda f=240, q=.35: mix(q + .2, (0, metal(r, f, q, .6, soft=.4), 0), (0, plank(r, f * .5, .1), -4))
    clunk = lambda f: mix(.15, (0, metal(r, f, .07, .7), 0), (0, plank(r, 190, .05), -2))
    if m == "notice": return mix(.5, (0, clunk(520), 0), (.06, throat(r, .2, [(0, 130), (1, 170)], ["mm", "oh"], 1.1, .1, .3), -2))
    if m == "windup": return mix(.72, (0, clunk(430), -1), (.16, clunk(480), 0), (.32, clunk(540), 1), (.30, env(fizz(r, .32), (0, .2), (1, 1)), -2))
    if m == "attack": return mix(.85, (0, thud(210, 70, .3, 20, 14), 2), (0, pot(165, .3), -1), (0, env(band(white(r, .4), 250, 2200, 1), (0, 1), (.15, .4), (1, 0)), -2))
    if m == "hurt": return mix(.55, (0, pot(300 + 45 * k, .25), 0), (0, throat(r, .16, [(0, 200 + 30 * k), (1, 130)], ["oh", "mm"], 1.1, .1, .4), -1))
    return mix(1.6, (0, throat(r, .35, [(0, 185 - 20 * k), (1, 70)], ["oh", "mm"], 1.1, .15, .6), -1), (.22, pot(215, .5), 1), *[(.5 + sum(.24 * .75 ** j for j in range(i)), pot(260 + 9 * i, .14), -4 - 2.4 * i) for i in range(6)], (.1, squelch(r, .15, 700, 300), -5))


def hog(m, r, k):
    if m == "notice": return mix(.45, (0, pig(r, .13, 120, 165), 0), (.15, pig(r, .11, 150, 210), -1))
    if m == "windup": return mix(.75, (0, pig(r, .24, 88, 125, 1.0), 0), (.33, pig(r, .30, 98, 175, .9), 1), (.05, crumbs(r, .5, 34, 700, 3600), -9))
    if m == "attack":
        y = mix(1.15, (0, throat(r, .42, [(0, 240), (.3, 430), (1, 260)], ["ee", "eh", "nn"], .8, .4, .8, 40), 0))
        return y + mix(1.15, *[(.06 + .1 * i, mix(.15, (0, thud(125, 80, .08, 38, 38), 0), (0, crumbs(r, .1, 8, 700, 3500), -4)), -6) for i in range(9)], (.55, pig(r, .16, 130, 180), -4))
    if m == "hurt": return mix(.42, (0, throat(r, .2, [(0, 330 + 60 * k), (.3, 460 + 60 * k), (1, 250)], ["ee", "nn"], .8, .4, .7, 42), 0), (0, plank(r, 170, .06), -5))
    return mix(1.4, (0, throat(r, .75, [(0, 380 + 40 * k), (.25, 430), (.6, 220), (1, 85)], ["ee", "eh", "nn", "mm"], .85, .35, .9, 30, shape=((0, 0), (.06, 1), (.6, .7), (1, 0))), 0), (.62, thud(120, 55, .3, 26, 15), 2), (.85, pig(r, .3, 90, 70, 1.0), -8), (.65, crumbs(r, .4, 40, 700, 3500), -7))


def sergeant(m, r, k):
    v = lambda d, p, w, **o: throat(r, d, p, w, 1.2, **{**dict(breath=.12, growl=.7, rasp=26), **o})
    def drawn(d):                                          # iron pulled over iron: a sheen that climbs
        return air(r, d, [(0, 1300), (1, 4600)], .10, (0, 0), (.15, .6), (.95, 1), (1, 0)) + .8 * air(r, d, [(0, 2100), (1, 7000)], .08, (0, 0), (.15, .5), (.95, 1), (1, 0))
    if m == "notice": return mix(.6, (0, v(.18, [(0, 115), (1, 165)], ["mm", "ah"]), 0), (.2, v(.16, [(0, 165), (1, 120)], ["ah", "mm"]), 0), (.05, metal(r, 1500, .15), -10))
    if m == "windup": return mix(1.0, (0, drawn(.74), 0), (.72, metal(r, 1900, .22, .8), -4), (.05, v(.5, [(0, 80), (1, 118)], ["mm", "rr"], growl=1), -5))
    if m == "attack": return mix(1.1, (0, metal(r, 520, .6, .8), 0), (0, stone(r, 300, .07), 0), (0, thud(120, 50, .35, 24, 13), 1), (0, v(.2, [(0, 190), (1, 120)], ["ah", "uh"]), -5), (.02, crumbs(r, .4, 34, 1200, 5000), -9))
    if m == "hurt": return mix(.5, (0, v(.25, [(0, 175 + 20 * k), (1, 100)], ["uh", "mm"]), 0), (0, metal(r, 880, .15), -5))
    return mix(1.9, (0, v(.75, [(0, 170 - 12 * k), (.3, 150), (1, 55)], ["ah", "oh", "mm"], growl=1), 0), (.6, thud(110, 45, .4, 24, 11), 2), (.62, metal(r, 480, .5, .8), -1), (.86, metal(r, 700, .3, .8), -4), (1.02, metal(r, 820, .2, .8), -8), (1.13, metal(r, 880, .15, .8), -11))


SAYS = dict(notice="it has noticed you (alert turns true)", windup="windup_left starts: the player's warning, {w} s long", attack="_attack(): the blow, rush or shot itself",
            hurt="it loses health and lives", die="world.kill()")
for kind in WIND:
    for m in SAYS:
        big = kind in BIG
        sound(f"{kind}_{m}", 2 if m in ("hurt", "die") else 1, vol=dict(notice=-7, windup=-1, attack=-3, hurt=-4, die=-2)[m] + (1 if big else 0), pitch=.03 if m == "windup" else .06,
              voices=dict(notice=1, windup=3, attack=3, hurt=3, die=3)[m], when=SAYS[m].format(w=WIND[kind]), fit=WIND[kind] if m == "windup" else None)(lambda r, k, f=globals()[kind], m=m: f(m, r, k))


@sound("beetle_shell", 2, vol=1, when="the shovel hits a beetle that is not dazed: its shell takes it")
def _(r, k):
    return mix(.5, (0, stone(r, 520 + 60 * k, .06), 0), (0, plank(r, 310, .07, .9), 0), (0, metal(r, 1150, .22, .7), -1), (0, plank(r, 420, .14, .6), -1))


@sound("coffin_block", 2, vol=-3, when="the shovel hits the pallbearer's coffin (shielded)")
def _(r, k):
    return mix(.6, (0, plank(r, 118 + 14 * k, .24, .8), 0), (0, plank(r, 190, .15, .9), -1), (.004, metal(r, 1050, .08, .6), -8), (.09, plank(r, 125, .1, .4), -12))


@sound("charge_crash", 2, vol=0, when="a beetle, a hog or the Duke charges into a wall and is dazed")
def _(r, k):
    return mix(1.2, (0, thud(135, 48, .45, 22, 10), 1), (0, stone(r, 260, .09), 0), (.01, crumbs(r, .9, 90, 500, 3600), -2), (.35, bell(r, 1560 + 90 * k, .4, .05), -13), (.5, bell(r, 1750, .4, .05), -15), (.65, bell(r, 1480, .4, .05), -17))


@sound("sergeant_whistle", 1, when="_call_squad(): he whistles up three privates")
def _(r, k):
    return mix(1.0, (0, pea(r, .16), 0), (.24, pea(r, .5, 2450), 0))


@sound("mole_dig", 2, db=-22, voices=2, when="a bone mole goes under and tunnels; repeat every 0.6 s while under")
def _(r, k):
    return mix(.75, (0, env(tf_noise(r, .6, lambda t, f: bump(f, 120, .7) + .3 * bump(f, 500, .8)) * np.clip(1 + slow_noise(r, int(.6 * SR), 13), 0, 3), (0, 0), (.3, 1), (1, 0)), 0), (.05, crumbs(r, .55, 46, 500, 2600), -3))
