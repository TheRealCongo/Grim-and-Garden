"""The fourth world, the Heap: what the Empire threw away, and it has manners. Made from the plan in DECISION_RECORD.md
before the world was built, so the lengths of the warnings (WIND) are a guess."""
from sfx_core import *
from sfx_boss import BIGROOM
from sfx_world import chimes
import bones as B

WIND = dict(heapling=.4, teapot=.75, tailcoat=.5, butler=.85)


def spoons(r, d, n, lo=1900, hi=4200, ring=.12):
    """Cutlery: thin metal, many small collisions."""
    return mix(d + .25, *[(t, metal(r, r.uniform(lo, hi), ring * r.uniform(.6, 1.3), .65), r.uniform(-9, 0)) for t in np.sort(r.uniform(0, d, n))])


def china(r, f=1500, ring=.07):
    return strike(r, np.array([1, 1.71, 2.86, 4.3]) * f, ring * np.array([1, .7, .5, .3]), [1, .8, .6, .4], .8, .9, ring * 3, .3)


def kettle(r, d, a, b, *shape):
    """Steam finding a note."""
    n = int(d * SR); u = np.linspace(0, 1, n); f = a * (b / a) ** u * (1 + .008 * slow_noise(r, n, 18))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = hum(f, .9, r) + .5 * hum(1.193 * f, 1, r) + .2 * hum(2 * f, 1, r)
    y = y / np.std(y) + .7 * (lambda q: q / np.std(q))(tf_noise(r, d, lambda t, F: bump(F, np.interp(t, u * d, f), .25) + .3 * bump(F, 5500, .5)))
    return env(y, *(shape or [(0, 0), (.9, 1), (1, 0)]))


def cloth(r, d, flaps, lo=500):
    n = int(d * SR)
    return env(tf_noise(r, d, lambda t, f: bump(f, lo, .8) + .3 * bump(f, 4 * lo, .6)) * np.clip(sway(flaps / d, n, r) + .25, 0, 2) ** 1.5, (0, .4), (.3, 1), (1, .2))


def tick_tock(r, f=900, soft=False):
    return mix(.2, (0, plank(r, f * .55, .05, .4 if soft else .9), 0), (0, metal(r, f * 2.3, .05, .6), -7))


def heapling(m, r, k):
    v = lambda d, p, w, **o: throat(r, d, p, w, .58, **{**dict(breath=.3, growl=.4, rasp=21), **o})
    if m == "notice": return mix(.4, (0, v(.16, [(0, 260), (1, 420)], ["mm", "oh"]), 0), (0, crumbs(r, .25, 20, 900, 4000), -4))
    if m == "windup":                                      # tins and crumbs shaken together, then a hiccup of a voice
        return mix(.5, *[(.055 * i, metal(r, 720 + 60 * i, .05, .6, soft=.4), -5 + .7 * i) for i in range(6)], (0, env(crumbs(r, .38, 60, 700, 3600), (0, .3), (1, 1)), -1), (.2, v(.18, [(0, 330), (.5, 520), (1, 610)], ["oh", "eh"]), 0))
    if m == "attack": return mix(.45, (0, v(.15, [(0, 560), (1, 330)], ["eh", "uh"]), 0), (0, whoosh(r, .22, 600, 1900, .3), -4), (.12, crumbs(r, .2, 24, 800, 4000), -3))
    if m == "hurt": return mix(.35, (0, v(.12, [(0, 520 + 90 * k), (1, 330)], ["eh", "oh"]), 0), (0, metal(r, 980, .06, .6), -4), (0, crumbs(r, .2, 22, 800, 3800), -3))
    return mix(.9, (0, v(.3, [(0, 480 + 60 * k), (1, 150)], ["eh", "oh", "mm"]), 0), (.05, crumbs(r, .7, 80, 600, 3600), 0), (.18, metal(r, 860, .1, .6), -3), (.33, metal(r, 930, .08, .6), -6), (.42, china(r, 1400), -6))


def teapot(m, r, k):
    lid = lambda n, d: mix(d + .1, *[(d * i / n, china(r, r.uniform(1350, 1650), .035), -4 + 3 * i / n) for i in range(n)])
    if m == "notice": return mix(.5, (0, lid(3, .16), 0), (.1, kettle(r, .22, 900, 1300), -6))
    if m == "windup": return mix(.85, (0, kettle(r, .73, 640, 2050, (0, .1), (.93, 1), (1, 0)), 0), (0, lid(11, .68), -4), *[(.05 + .09 * i, bubble(r, 330 + 50 * i, .06, .7), -7) for i in range(7)])
    if m == "attack": return mix(.75, (0, env(tf_noise(r, .4, lambda t, f: bump(f, 2600, .9)), (0, 0), (.04, 1), (.4, .5), (1, 0)), 0), (0, squelch(r, .12, 1300, 700), -3), (.0, china(r, 1100, .05), -5), *[(.1 + .06 * i, bubble(r, r.uniform(700, 1500), .04, .5), -9) for i in range(5)])
    if m == "hurt": return mix(.4, (0, china(r, 1250 + 160 * k, .10), 0), (.03, china(r, 1900, .05), -4), (.04, kettle(r, .16, 1700, 1100, (0, 1), (1, 0)), -4))
    return mix(1.3, (0, china(r, 900, .08), 2), (0, stone(r, 1300, .05), 0), (.02, kettle(r, .55 + .1 * k, 1900, 420, (0, 1), (.6, .6), (1, 0)), -2), *[(.03 + .65 * u ** 1.6, china(r, r.uniform(1500, 3400), .06), -3 - 9 * u) for u in np.sort(r.random(14))], (.1, squelch(r, .2, 900, 400), -5))


def tailcoat(m, r, k):
    sigh = lambda d, a, b, *s: throat(r, d, [(0, a), (1, b)], ["oo", "oh"], 1.15, 1.3, 0, shape=s or ((0, 0), (.3, 1), (1, 0)))
    if m == "notice": return mix(.5, (0, cloth(r, .3, 2, 700), 0), (0, sigh(.3, 170, 240), -4))
    if m == "windup": return mix(.6, (0, cloth(r, .46, 4, 420), 0), (0, air(r, .47, [(0, 1500), (1, 330)], .4, (0, .2), (.95, 1), (1, 0)), 0), (.42, B.rib(r, .6, 0), -9))     # draws back: the only warning that falls
    if m == "attack": return mix(.6, (0, whoosh(r, .42, 260, 1300, .35, .6), 0), (0, cloth(r, .35, 5, 900), -3), (.02, sigh(.3, 300, 170), -5))
    if m == "hurt": return mix(.4, (0, thud(180, 100, .09, 40, 38), -2), (0, air(r, .16, [(0, 1700 + 300 * k), (1, 700)], .7, (0, 0), (.08, 1), (1, 0)), 0), (0, sigh(.2, 260 + 30 * k, 180), -3))
    return mix(1.3, (0, sigh(.7, 290 - 30 * k, 95, (0, 0), (.1, 1), (1, 0)), 0), (.05, cloth(r, .7, 5, 650), -1), (.72, air(r, .25, [(0, 800), (1, 400)], .7, (0, 0), (.1, 1), (1, 0)), -2), *[(.75 + .08 * i, china(r, 2100 + 90 * i, .02), -7 - 2 * i) for i in range(4)])       # buttons


def butler(m, r, k):
    v = lambda d, p, w, **o: throat(r, d, p, w, 1.12, **{**dict(breath=.2, growl=.12, rasp=24, shake=.007), **o})
    ahem = lambda: mix(.45, (0, v(.13, [(0, 128), (1, 120)], ["uh", "mm"], breath=.6), -2), (.17, v(.22, [(0, 118), (.4, 140), (1, 112)], ["eh", "mm"]), 0))
    if m == "notice": return mix(.7, (0, ahem(), 0), (.4, metal(r, 1750, .2, .6, soft=.4), -7))
    if m == "windup": return mix(1.0, (0, ahem(), 0), (.38, air(r, .45, [(0, 2300), (1, 3900)], .09, (0, 0), (.9, 1), (1, 0)), -3), (.38, metal(r, 880, .55, .8, soft=.5), -4), (.5, v(.33, [(0, 105), (1, 158)], ["mm", "mm"], shape=((0, .1), (.9, 1), (1, 0))), -1))
    if m == "attack": return mix(1.0, (0, metal(r, 780, .6, .85), 1), (0, whoosh(r, .3, 500, 1700, .25), -3), (0, thud(150, 75, .2, 32, 20), -1), (.05, spoons(r, .35, 6), -8))
    if m == "hurt": return mix(.5, (0, v(.24, [(0, 175 + 20 * k), (.3, 190), (1, 125)], ["oh", "mm"]), 0), (0, plank(r, 210, .06), -4), (.05, spoons(r, .1, 3), -9))
    y = mix(2.1, (0, v(.85, [(0, 180 - 14 * k), (.3, 165), (1, 72)], ["oh", "uh", "oo", "mm"], breath=.35), 0), (.7, thud(125, 55, .3, 26, 15), 1), (.72, spoons(r, .4, 9), -3))
    return y + mix(2.1, *[(.8 + sum(.22 * .8 ** j for j in range(i)), metal(r, 760 + 12 * i, .3, .8), -3 - 1.6 * i) for i in range(8)])         # the tray takes its time


SAYS = dict(notice="it has noticed you", windup="the warning; made for {w} s, tell me the real length", attack="the blow, spit or swoop itself", hurt="it loses health and lives", die="world.kill()")
for kind in WIND:
    for m in SAYS:
        sound(f"{kind}_{m}", 2 if m in ("hurt", "die") else 1, vol=dict(notice=-7, windup=-1, attack=-3, hurt=-4, die=-2)[m] + (kind == "butler"), pitch=.03 if m == "windup" else .06,
              voices=dict(notice=1, windup=3, attack=3, hurt=3, die=3)[m], when=SAYS[m].format(w=WIND[kind]), fit=WIND[kind] if m == "windup" else None)(lambda r, k, f=globals()[kind], m=m: f(m, r, k))


@sound("heapling_rise", 2, vol=-4, voices=3, when="a mulch pile has lain too long and gets up as a heapling")
def _(r, k):
    return mix(.8, (0, squelch(r, .3, 320, 900), 0), (0, env(crumbs(r, .5, 60, 600, 3400), (0, .3), (1, 1)), 0), (.42, throat(r, .14, [(0, 240), (1, 480)], ["mm", "eh"], .58, .3, .4), -2))


@sound("tray_block", 2, vol=-3, voices=2, when="the shovel hits the butler's silver tray")
def _(r, k):
    cups = ticks(r, .55, np.sort(r.uniform(.03, .42, 7)) ** 1.1, 2300, 5200, .022, .9, np.linspace(1, .35, 7))      # what was standing on it
    return mix(1.0, (0, sheet(r, 620 + 60 * k, .85, 1, .18), 0), (0, plank(r, 230, .05), -3), (.02, cups, -10), (0, thud(210, 120, .07, 40, 45), -7))


@sound("tea_puddle", 1, db=-22, voices=2, when="a tea puddle lands and steams; repeat every 0.9 s while it lasts")
def _(r, k):
    y = env(air(r, .95, [(0, 4200), (1, 2600)], .6, (0, 1), (1, 1)), (0, 0), (.08, 1), (.5, .4), (1, 0)) * np.clip(1 + .5 * slow_noise(r, int(.95 * SR), 30), 0, 3)
    return y + mix(.95, *[(r.uniform(0, .8), bubble(r, r.uniform(400, 1000), .06, .6), -6) for _ in range(9)])[:len(y)] * .5


@sound("step_cutlery", 4, db=-29, voices=2, pitch=.06, when="a footstep on cutlery or clock parts (cutlery, clocks)", room_=(.10, .25))
def _(r, k):
    return mix(.4, (0, thud(135, 85, .06, 40, 45), -3), (0, spoons(r, .07, 4, 1500, 3400, .06), 0), (.07, spoons(r, .1, 4, 2000, 4200, .05), -4))


@sound("host_looks_up", 1, voices=1, fit=1.0, when="the Dinner Party: the host begins to look up, lie still (made for 1 s)", room_=(.35, .9))
def _(r, k):
    return mix(1.1, (0, metal(r, 2350, .5, .7), 0), (.16, metal(r, 2350, .5, .7), 0), (.32, metal(r, 2400, .6, .7), 1), (.35, creak(r, .6, [12, 22, 34], 1.5), -1), (.4, throat(r, .55, [(0, 82), (1, 120)], ["mm", "oh"], 1.4, .2, .6, 19, shape=((0, .1), (.9, 1), (1, 0))), -2))


@sound("host_looks_away", 1, vol=-3, voices=1, when="the host goes back to dinner")
def _(r, k):
    return mix(1.0, (0, throat(r, .35, [(0, 125), (1, 78)], ["mm", "nn"], 1.4, .2, .5, 19), 0), (.4, spoons(r, .3, 5), -5), (.35, creak(r, .3, [26, 14], 1.5), -6))


@sound("host_catches", 1, voices=1, when="the host sees you move: 'You are not on the list'", room_=(.35, .9))
def _(r, k):
    return mix(1.4, (0, B.skull(r, 1), 2), (0, china(r, 900, .1), 0), (.02, spoons(r, .5, 16), -2), (.02, throat(r, .6, [(0, 130), (.3, 205), (1, 90)], ["ah", "oh", "uh"], 1.4, .15, .9, 23), 0))


@sound("pendulum_swing", 2, vol=-3, voices=3, when="the Grandfather Clock: a pendulum sweeps past (0.9 s, loudest in the middle)")
def _(r, k):
    return mix(1.0, (0, whoosh(r, .95, 170, 620, .5, .55), 0), (0, env(metal(r, 310 + 20 * k, .9, .6, soft=.6), (0, .2), (.5, 1), (1, .3)), -9), (.0, creak(r, .5, [16, 26], 1.7), -9))


@sound("clock_tick", 2, db=-24, pitch=.0, voices=1, when="the Clockwork Midden and the Grandfather Clock: take 1 is tick, take 2 is tock")
def _(r, k):
    return tick_tock(r, 950 - 210 * k)


@sound("clock_strike", 1, voices=1, when="the Grandfather Clock is beaten, or its time runs out", room_=(.45, 1.2))
def _(r, k):
    return mix(2.2, (0, ticks(r, .3, rush_of(20, 40, .25), 1200, 1900, .02), -8), *[(.3 + .62 * i, mix(1.5, (0, bell(r, hz("G3"), 1.5, .1), 0), (0, metal(r, 412, .7, .7), -8)), 0) for i in range(2)])


# ---------- Count Compost: everything at once, in a silk hat ----------
def count(r, d, p, w, **o):
    n = int(d * SR)
    y = throat(r, d, p, w, 1.7, **{**dict(breath=.25, growl=.55, rasp=13, shake=.03), **o})
    return y * (1 + .4 * sway(6.5, n, r))        # he wobbles like a pudding


def gloop(r, d, n, lo, hi, g=0):
    return mix(d + .2, *[(d * i / n + r.uniform(0, .03), bubble(r, lo * (hi / lo) ** (i / n) * r.uniform(.85, 1.15), r.uniform(.09, .17), .7), g + r.uniform(-4, 0)) for i in range(n)])


def boss(name, when, takes=1, **o):
    return sound(name, takes, when=when, **{**dict(voices=1, room_=BIGROOM), **o})


@boss("count_entrance", "the Count rises out of the Heap and lifts his hat")
def _(r, k):
    y = mix(3.6, (0, gloop(r, 1.1, 13, 90, 260), 0), (0, env(crumbs(r, 1.2, 130, 400, 3000), (0, .2), (1, 1)), -3), (.2, spoons(r, .9, 12), -9), (1.15, thud(120, 45, .5, 20, 9), 2), (1.4, count(r, .8, [(0, 88), (.4, 128), (1, 96)], ["oh", "ah", "oh"]), 1))
    return y + mix(3.6, (2.25, plank(r, 620, .05, .3), -6), *[(2.35 + .13 * i, metal(r, hz(n) * 1.0, .5, .55, soft=.6), -4) for i, n in enumerate(("G4", "C5", "Eb5", "D5"))], (2.75, count(r, .5, [(0, 110), (1, 70)], ["mm", "oo", "mm"], growl=.2), -2))


@boss("count_inhale", "he sucks in the mulch left lying about; repeat every 1.2 s while he does")
def _(r, k):
    d = 1.3
    return mix(1.4, (0, env(tf_noise(r, d, lambda t, f: bump(f, 260 * 5 ** (t / d), .5)), (0, .1), (.85, 1), (1, 0)), 0), (0, count(r, d, [(0, 60), (1, 145)], ["oo", "oh"], breath=1.2, shape=((0, .1), (.9, 1), (1, 0))), -3), *[(.15 + .11 * i, bubble(r, 260 + 90 * (i * 3 % 7), .06, 1.2), -8 + .4 * i) for i in range(9)])


@boss("count_grow", "he has swallowed a pile and grows", 2, vol=-2)
def _(r, k):
    return mix(1.0, (0, squelch(r, .25, 900, 260), 0), (.08, count(r, .4, [(0, 120 + 10 * k), (1, 66)], ["mm", "oh", "mm"], growl=1), 0), (.3, creak(r, .35, [20, 45, 80], 1.2), -6), (.42, thud(95, 55, .25, 24, 16), 0))


@boss("count_windup", "he aims a blow; made for 0.8 s", fit=.8)
def _(r, k):
    gasp = lambda d, a, b: mix(d, (0, count(r, d, [(0, a), (1, b)], ["uh", "ah"], breath=1.3, growl=.2, shape=((0, 0), (.6, 1), (.85, .8), (1, 0))), 0), (0, air(r, d, [(0, 700), (1, 1900)], .5, (0, 0), (.7, 1), (1, 0)), -1))
    return mix(.9, (.0, gasp(.17, 96, 118), -5), (.25, gasp(.19, 118, 150), -2), (.50, gasp(.29, 150, 235), 2), (.52, spoons(r, .22, 6), -9))      # ah, ah, AAH: about to sneeze


@boss("count_slam", "the blow lands")
def _(r, k):
    return mix(1.3, (0, thud(150, 40, .6, 17, 8), 3), (0, splat(r, 2.2), 2), (.02, spoons(r, .5, 12), -5), (.02, china(r, 1000, .06), -5), (.05, crumbs(r, .7, 70, 500, 3600), -4))


@boss("count_spores", "his rotten attack: a cloud of spores", 1)
def _(r, k):
    return mix(1.2, (0, throat(r, .3, [(0, 95), (1, 60)], ["oh", "oo"], 1.6, .5, 1, 17), 0), (.08, env(band(white(r, .9), 350, 2800, 1), (0, 0), (.05, 1), (.4, .45), (1, 0)), 0), (.1, gloop(r, .5, 6, 240, 420), -6))


@boss("count_roots", "his bloom attack: roots and thorns come up")
def _(r, k):
    return mix(1.3, (0, creak(r, .9, [18, 40, 80, 130], 1.3), 0), (0, env(crumbs(r, .8, 90, 600, 3600), (0, .3), (1, 1)), -3), *[(.35 + .1 * i, strike(r, np.array([1, 2.1, 3.4]) * (260 + 60 * i), [.1, .06, .04], [1, .8, .5], 1, 1, .2), -2) for i in range(5)], (.1, count(r, .4, [(0, 90), (1, 130)], ["mm", "ah"]), -4))


@boss("count_dive", "his burrow attack: he sinks into the Heap")
def _(r, k):
    return mix(1.5, (0, gloop(r, .9, 12, 330, 85), 0), (0, squelch(r, .6, 700, 160), 0), (.2, env(crumbs(r, 1.0, 110, 400, 2800), (0, 1), (1, .2)), -3), (.05, plank(r, 620, .05, .3), -8))


@boss("count_rise_warning", "he is about to come up beneath you; made for 0.65 s", fit=.65)
def _(r, k):
    return mix(.78, (0, env(gloop(r, .55, 8, 380, 900), (0, .4), (1, 1)), 0), (0, env(spoons(r, .5, 16, 1500, 3000, .05), (0, .1), (1, 1)), 0), (0, env(tf_noise(r, .62, lambda t, f: bump(f, 90, .6)), (0, .1), (.95, 1), (1, 0)), -2))


@boss("count_rise", "he bursts out")
def _(r, k):
    return mix(1.5, (0, thud(145, 42, .6, 17, 8), 2), (0, splat(r, 2.0), 1), (0, crumbs(r, 1.0, 130, 450, 3800), 0), (.02, spoons(r, .7, 14), -5), (.05, count(r, .5, [(0, 120), (.3, 170), (1, 85)], ["ah", "oh"]), 0))


@boss("count_hurt", "he loses health", 3, vol=-3)
def _(r, k):
    return mix(.6, (0, squelch(r, .18, 900 + 140 * k, 300), 0), (0, count(r, .26, [(0, 140 + 15 * k), (1, 88)], [("oh", "mm"), ("uh", "oh"), ("ah", "mm")][k]), 0), (.01, (china(r, 1300), spoons(r, .08, 3), metal(r, 800, .1))[k], -6))


@boss("count_half", "at half health")
def _(r, k):
    y = mix(2.6, (0, count(r, 1.1, [(0, 130), (.3, 215), (1, 100)], ["oh", "ah", "ah", "oh"], growl=.9), 1), (.1, gloop(r, 1.0, 14, 200, 700), -2), (.0, spoons(r, 1.0, 20), -4), (1.1, thud(125, 40, .6, 18, 8), 3))
    return y + mix(2.6, *[(1.3 + .2 * i, bell(r, hz(n), .9, .1), -5) for i, n in enumerate(("Db5", "C5", "Gb4"))])


# the end of the game, in the order of world.farewell: he groans, sinks in three jerks, the hat, a held breath, daylight
@boss("count_defeat", "world.kill(boss) in the fourth world: the last blow, he clutches his hat (over within 1.5 s)", room_=(.2, .5), pitch=0)
def _(r, k):
    groan = count(r, 1.3, [(0, 150), (.12, 205), (.45, 128), (1, 52)], ["ah", "oh", "uh", "oo", "mm"], growl=.8, shape=((0, 0), (.04, 1), (.6, .75), (1, 0)))
    return mix(1.4, (0, groan, 0), (0, thud(130, 60, .16, 30, 20), -3), (.15, gloop(r, 1.0, 11, 420, 110), -7), (.5, cloth(r, .6, 3, 600), -12))


@boss("count_sinks", "1.5 s after that: he sinks into his own heap in three jerks, at 0, 0.4 and 0.8 s, the third is the big one", room_=(.2, .55), pitch=0)
def _(r, k):
    y = np.zeros(int(2.3 * SR))
    for i, t in enumerate((0, .4, .8)):
        big = i == 2; g = (-5, -3, 3)[i]
        y += mix(2.3, (t, thud(128 - 12 * i, 58 - 10 * i, .3 + .25 * big, 20, 9 if big else 16), g), (t, splat(r, 1.4 + .6 * i), g - 1), (t + .02, spoons(r, .3 + .3 * big, 7 + 9 * i), g - 7), (t + .03, china(r, 1150 - 130 * i, .06 + .03 * big), g - 7), (t + .03, crumbs(r, .4 + .5 * big, 30 + 40 * i, 450, 3600), g - 6))
    return y + mix(2.3, (1.2, env(crumbs(r, 1.0, 34, 700, 3200), (0, 1), (1, .1)), -13), (1.45, bubble(r, 150, .16, .6), -14), (1.9, ticks(r, .1, [0], 1500, 2400, .02), -19))      # last bits trickle


@boss("count_hat_pops", "2.45 s: his hat pops up out of the heap and turns over once", room_=(.16, .3), pitch=0)
def _(r, k):
    return mix(.75, (0, squelch(r, .09, 420, 1300), 0), (.03, plank(r, 310, .05, .4), -1), (.03, thud(190, 95, .09, 36, 34), -2), (.08, air(r, .28, [(0, 700), (1, 1500)], .5, (0, 0), (.4, 1), (1, 0)), -7), (.33, air(r, .28, [(0, 1400), (1, 650)], .5, (0, 0), (.4, 1), (1, 0)), -9))


@boss("count_hat_lands", "3.1 s: the hat lands on top, and a teaspoon falls over", room_=(.14, .3), pitch=0)
def _(r, k):
    felt = env(tf_noise(r, .2, lambda t, f: bump(f, 420, .9)), (0, 0), (.06, 1), (.3, .4), (1, 0))
    return mix(.6, (0, felt, 0), (0, thud(135, 76, .13, 34, 26), 0), (.01, crumbs(r, .14, 9, 600, 2200), -12), (.17, strike(r, [2350, 3910, 5480], [.09, .06, .035], [1, .6, .35], .5, .8, .14, .4), -11), (.235, strike(r, [2290, 3820], [.05, .03], [1, .5], .35, .7, .08, .5), -18))


@boss("warm_light", "3.75 s: a beam of daylight falls on the undertaker; the music begins under it", db=-26, room_=(.5, 1.4), pitch=0)
def _(r, k):
    d = 1.75; n = int(d * SR); rise = (0, 0), (.45, 1), (.75, .8), (1, 0)
    dust = env(tf_noise(r, d, lambda t, f: bump(f, 3200 + 1500 * t / d, .5) + .5 * bump(f, 900, .6)) * np.clip(.6 + .5 * slow_noise(r, n, 9), 0, 2), *rise)
    warm = env(sum(g * hum(np.full(n, hz(m)) * (1 + .003 * slow_noise(r, n, 3)), .9, r) * np.clip(.7 + .5 * slow_noise(r, n, 3), 0, 2) for m, g in (("G3", 1), ("D4", .7), ("B4", .4), ("G5", .16))), *rise)      # as on the rim of a glass
    motes = ticks(r, d, np.sort(r.uniform(.3, 1.5, 12)), 2600, 5200, .03, .4)
    return mix(d, (0, dust, -2), (0, warm, 0), (0, motes, -15))


@boss("count_choke", "mode becomes choke: nothing left to swallow, he is open for 3.2 s")
def _(r, k):
    cough = lambda d, a, b: mix(d, (0, count(r, d, [(0, a), (.3, b), (1, a * .7)], ["ah", "uh"], breath=1.1, growl=.8, shape=((0, 0), (.06, 1), (.4, .5), (1, 0))), 0), (0, thud(130, 70, .12, 30, 26), -5))
    return mix(2.9, (0, cough(.3, 120, 190), 0), (.42, cough(.26, 110, 170), -1), (.74, cough(.42, 130, 215), 1), (1.25, count(r, .9, [(0, 210), (.5, 150), (1, 95)], ["ee", "uh", "mm"], breath=1.2, growl=.6), -4), (1.0, spoons(r, .8, 9), -7), (2.2, cough(.3, 100, 140), -5))


@boss("count_crumb", "_crumble(): a mouthful falls off him", 2, vol=-4, voices=2)
def _(r, k):
    return mix(.8, (0, squelch(r, .22, 260, 700), 0), (.13, thud(120, 65, .16, 28, 20), -1), (.16, spoons(r, .25, 4), -7), (.2, crumbs(r, .3, 14, 600, 2600), -8))


@sound("plate_cleared", 2, vol=-2, voices=2, when="the Dinner Party: a plate is clean")
def _(r, k):
    return mix(1.0, (0, grind(r, .16, 1500, (30, 60), .6), -5), (.17, throat(r, .17, [(0, 190), (1, 120)], ["oo", "mm"], .9, .8, .1), -3), (.42, metal(r, 1240 + 160 * k, .16, .6, None, .5), -4), (.43, plank(r, 260, .06), -5))


@sound("weight_wound", 1, voices=2, when="the Grandfather Clock: the shovel winds a weight")
def _(r, k):
    return mix(1.5, (0, metal(r, 310, .5, .65), 0), (.06, ticks(r, .8, np.cumsum(r.uniform(.045, .085, 11)), 1300, 2300, .02), -3), (.95, plank(r, 140, .12), -3), (.1, creak(r, .7, [30, 55, 35], .8), -8))


@sound("pile_wriggles", 3, vol=-6, voices=2, when="mulch that has lain too long stirs before it gets up; repeat every 0.9 s")
def _(r, k):
    n = int(.7 * SR); leaves = tf_noise(r, .7, lambda t, f: bump(f, 1500, .8))[:n] * np.clip(slow_noise(r, n, 7), 0, 3) ** 1.5
    return mix(.9, (0, env(leaves, (0, 0), (.2, 1), (.8, .8), (1, 0)), 0), (.1, crumbs(r, .5, 26, 500, 3000), -5), (r.uniform(.15, .3), squelch(r, .2, 200, 420), -6), (.45, throat(r, .16, [(0, 210), (1, 260)], ["mm", "mm"], .7, .4, .3), -10))


@sound("butler_plates", 2, voices=2, when="the butler serves three plates from afar")
def _(r, k):
    spin = lambda: china(r, r.uniform(1150, 1600), .10)
    return mix(1.0, (0, cloth(r, .25, 2), -4), *[(.03 + .07 * i + r.uniform(0, .02), spin(), -2 - i) for i in range(3)], (.1, air(r, .5, [(0, 900), (.4, 1900), (1, 1300)], .4), -5), (.05, throat(r, .2, [(0, 150), (1, 118)], ["mm", "eh"], 1.15, .3, .1), -5))


@boss("count_toast", "mode becomes toast: he taps his glass and raises it, 'To the dear departed!'. Lie down within 1.7 s", vol=2, fit=1.7)
def _(r, k):
    def tap(v):                                           # a cracked wine glass, half full
        f = 1180 * r.uniform(.995, 1.005); return modal(.8, [f, 1.013 * f, 2.24 * f, 3.9 * f], [.55, .4, .2, .07], [v, .6 * v, .35 * v, .2 * v], r)
    says = count(r, 1.02, [(0, 92), (.25, 140), (.45, 118), (.7, 190), (1, 235)], ["oo", "eh", "ee", "uh", "ah"], growl=.45, shape=((0, .3), (.75, 1), (.95, 1), (1, 0)))
    return mix(1.9, *[(t, tap(v), g) for t, v, g in ((0, .8, -3), (.16, 1, -1), (.31, .9, -2))], (.02, spoons(r, .35, 4), -10), (.64, says, 2), (.7, env(cloth(r, .9, 6), (0, .2), (1, 1)), -8), (1.0, env(tf_noise(r, .68, lambda t, f: bump(f, 500 * 4 ** (t / .68), .5)), (0, 0), (.95, 1), (1, 0)), -4))


@boss("count_knives", "mode becomes knives: a ring of cutlery flies out at chest height")
def _(r, k):
    fly = lambda a: air(r, .55, [(0, a), (.3, 1.5 * a), (1, .6 * a)], .3, (0, 0), (.12, 1), (1, 0)) * np.clip(1 + .8 * sway(r.uniform(16, 24), int(.55 * SR), r), 0, 2)
    return mix(1.4, (0, thud(140, 60, .25, 26, 14), -1), (0, spoons(r, .22, 16), 1), *[(.03 + .05 * i, fly(q), -2 - i) for i, q in enumerate((1700, 2300, 1300))], (.5, spoons(r, .5, 9), -8))
