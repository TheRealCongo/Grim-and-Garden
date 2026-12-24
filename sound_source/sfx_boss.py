"""Duke Rutabaga, the Weeping Bramble Widow, General Morell."""
from sfx_core import *
import bones as B

BIGROOM = (.32, .9)


def boss(name, when, takes=1, **o):
    return sound(name, takes, when=when, **{**dict(voices=1, room_=BIGROOM), **o})


# ---------- Duke: a fat, furious root vegetable with a wheelbarrow ----------
def duke(r, d, p, w, **o):
    return throat(r, d, p, w, 1.55, **{**dict(breath=.12, growl=.85, rasp=23), **o})


def wheel(r, d, a, b):
    """Iron rim over cobbles, and one axle nobody ever oiled."""
    y = mix(d + .2, *[(t, mix(.2, (0, plank(r, r.uniform(120, 190), .07), 0), (0, metal(r, r.uniform(700, 1100), .08), -5)), r.uniform(-4, 0)) for t in rush_of(a, b, d)])
    n = int(d * SR); sq = harmonics(np.full(n, 1180.) * (1 + .04 * slow_noise(r, n, 9)), lambda q: 1 / q ** 1.3) * np.clip(sway(np.linspace(a, b, n) / 3, n, r), 0, 1) ** 3
    return y + mix(d + .2, (0, sq, -9))


@boss("duke_entrance", "boss.awake becomes true in the Duke's Garden")
def _(r, k):
    return mix(3.0, (0, wheel(r, .8, 7, 11), -5), (.75, duke(r, .5, [(0, 95), (1, 150)], ["mm", "rr", "ah"]), 0), (1.3, duke(r, .95, [(0, 120), (.3, 185), (1, 78)], ["ah", "oh", "uh", "mm"]), 3), (1.3, crumbs(r, .9, 90, 1800, 6500), -8), (2.2, plank(r, 110, .2), -3), (2.25, metal(r, 520, .4), -8))


@boss("duke_charge_windup", "mode becomes wind: he aims his wheelbarrow for 0.8 s", fit=.8)
def _(r, k):
    return mix(.95, (0, duke(r, .78, [(0, 62), (1, 150)], ["mm", "rr", "ah"], rasp=17, shape=((0, .2), (.92, 1), (1, 0))), 0), (0, env(wheel(r, .74, 5, 17), (0, .3), (1, 1)), -3))


@boss("duke_charge", "mode becomes charge (1.1 s)", fit=1.1)
def _(r, k):
    return mix(1.4, (0, duke(r, .4, [(0, 175), (1, 120)], ["ah", "oh"]), 0), (0, wheel(r, 1.1, 20, 26), 1), (0, whoosh(r, 1.1, 250, 700, .4, .6), -4))


@boss("duke_throw", "_act('throw'): five turnip bombs are in the air")
def _(r, k):
    y = mix(1.2, (0, duke(r, .3, [(0, 110), (1, 190)], ["uh", "ah"]), 0))
    return y + mix(1.2, *[(.12 + .11 * i, whoosh(r, .3, 500, 1300 + 150 * i, .3), -4) for i in range(5)], *[(.12 + .11 * i, env(hum(glide(r, 9000, [(0, 420 + 60 * i), (1, 900 + 70 * i)], .03, .02), 1.2, r), (0, 0), (.3, 1), (1, 0)), -15) for i in range(5)])


@boss("duke_dive", "mode becomes dive: he goes underground")
def _(r, k):
    return mix(1.6, (0, duke(r, .35, [(0, 150), (1, 80)], ["oh", "mm"]), -2), (.1, thud(120, 42, .5, 20, 9), 2), (.1, crumbs(r, 1.2, 160, 350, 3000), 0), (.4, env(tf_noise(r, 1.0, lambda t, f: bump(f, 90, .6)) * np.clip(1 + .8 * slow_noise(r, int(1.0 * SR), 14), 0, 3), (0, 0), (.3, 1), (1, 0)), -1))


@boss("duke_rise_warning", "add_blast() under you: he comes up in 0.65 s", fit=.65)
def _(r, k):
    n = int(.62 * SR)
    return mix(.75, (0, env(tf_noise(r, .62, lambda t, f: bump(f, 80 + 160 * t, .6)) * np.clip(1 + .8 * sway(np.linspace(8, 24, n), n, r), 0, 3), (0, .2), (.95, 1), (1, 0)), -5), (.05, env(crumbs(r, .55, 90, 500, 3500), (0, .3), (1, 1)), -9), (.0, duke(r, .62, [(0, 105), (1, 290)], ["mm", "mm", "oo"], shape=((0, .1), (.95, 1), (1, 0))), 0))


@boss("duke_rise", "mode rise ends: he bursts out of the ground")
def _(r, k):
    return mix(1.6, (0, thud(150, 40, .7, 16, 7), 3), (0, stone(r, 200, .1), 0), (0, crumbs(r, 1.2, 170, 400, 3800), 1), (.03, duke(r, .55, [(0, 140), (.3, 200), (1, 100)], ["ah", "oh", "uh"]), 0))


@boss("duke_hurt", "he loses health", 3, vol=-3)
def _(r, k):
    return mix(.6, (0, duke(r, .24 + .03 * k, [(0, 165 + 18 * k), (1, 100)], ["uh", "oh"][::1 if k % 2 else -1]), 0), (0, plank(r, 150, .08), -4), (0, squelch(r, .13, 800, 350), -4))


@boss("duke_half", "_break_chariot(): the wheelbarrow breaks at half health")
def _(r, k):
    y = mix(2.4, (0, plank(r, 130, .14, 1), 2), (0, metal(r, 430, .7, .85), 1), (.0, crumbs(r, .6, 50, 1200, 4500), -5), (.12, duke(r, .9, [(0, 210), (.3, 230), (1, 90)], ["ah", "eh", "oh", "mm"]), 1), *[(.1 + .07 * i + r.uniform(0, .05), plank(r, r.uniform(170, 420), .07, .9), -3 - i) for i in range(7)])
    return y + mix(2.4, *[(.9 + sum(.24 * .78 ** j for j in range(i)), metal(r, 640 + 12 * i, .2), -6 - 1.6 * i) for i in range(8)])       # the wheel, still going


@boss("duke_defeat", "world.kill(boss) in the first world")
def _(r, k):
    y = mix(3.8, (0, duke(r, 1.5, [(0, 200), (.15, 215), (.5, 140), (1, 42)], ["ah", "oh", "uh", "oo", "mm"], rasp=15, growl=1, shape=((0, 0), (.04, 1), (.6, .8), (1, 0))), 0), (1.25, thud(125, 38, .8, 16, 6), 4), (1.27, splat(r, 2.2), 2), (1.3, crumbs(r, 1.2, 120, 500, 4500), -2))
    return y + mix(3.8, *[(1.9 + .1 * i, bubble(r, 240 + 30 * (i * 5 % 7), .1, .8), -7) for i in range(9)], *[(2.45 + .16 * i, bell(r, hz(n), 1.1, .1), -4) for i, n in enumerate(("G4", "Bb4", "D5"))])


# ---------- Widow: glass, silk and grief ----------
def glass(r, d, path, *shape):
    """A wet finger on the rim of a glass."""
    n = int(d * SR); u = np.linspace(0, 1, n); p = np.array(path, float)
    f = np.exp(np.interp(u, p[:, 0], np.log(p[:, 1]))) * (1 + .005 * sway(4.8, n, r) + .002 * slow_noise(r, n, 8))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (hum(f, .6, r) + .3 * hum(2.32 * f, .8, r) + .12 * hum(4.25 * f, .8, r)) * (1 + .3 * slow_noise(r, n, 9)) + .25 * tf_noise(r, d, lambda t, q: bump(q, np.interp(t, u * d, f), .10))[:n]
    return env(y, *(shape or [(0, 0), (.3, 1), (.8, .8), (1, 0)]))


def sob(r, d, a, b, **o):
    return throat(r, d, [(0, a * .93), (.2, a), (1, b)], ["oo", "oh", "oo"], .95, **{**dict(breath=.55, growl=0, shake=.02, shape=((0, 0), (.25, 1), (.6, .55), (1, 0))), **o})


def silk(r, d, a=2500, b=5000):
    return air(r, d, [(0, a), (1, b)], .5, (0, 0), (.4, 1), (1, 0))


@boss("widow_entrance", "boss.awake in the Widow's Chapel: the weeping stops, she turns round")
def _(r, k):
    return mix(3.4, (0, sob(r, .9, 420, 330), -2), (.95, sob(r, .35, 400, 360), -6), (1.35, glass(r, 1.7, [(0, 392), (.4, 554), (1, 523)]), 0), (1.4, ticks(r, 1.0, rush_of(7, 22, .9), 700, 1500, .035), -3), (1.45, silk(r, .8), -7), (2.35, B.skull(r, 1), 1))


@boss("widow_aim", "mode becomes aim: she takes aim for 0.6 s (0.5 s before the second volley)", fit=.6)
def _(r, k):
    return mix(.72, (0, glass(r, .58, [(0, 620), (1, 1240)], (0, .15), (.93, 1), (1, 0)), 0), (0, silk(r, .5, 1800, 4800), -6), (.05, env(creak(r, .5, [35, 70, 130], .5), (0, .2), (1, 1)), -9))


@boss("widow_volley", "_volley(): a fan of thorns flies", 2)
def _(r, k):
    return mix(.8, *[(.018 * i, strike(r, np.array([1, 2.03, 3.1, 4.6]) * r.uniform(330, 520), [.13, .09, .06, .04], [1, .8, .6, .4], 1, 1, .2), -1 - i * .5) for i in range(5)], (.01, whoosh(r, .35, 1500, 4800, .2), -1), (0, metal(r, 2100, .2), -9))


@boss("widow_leap", "_leap(): she is in the air for 0.8 s and will land on the marked spot", fit=.8)
def _(r, k):
    return mix(.95, (0, ticks(r, .15, [0, .02, .05, .07], 600, 1100, .04), -2), (.03, air(r, .75, [(0, 500), (.45, 1700), (1, 700)], .5, (0, 0), (.3, 1), (.7, .6), (1, .9)), 0), (.1, glass(r, .68, [(0, 880), (1, 392)], (0, .2), (.9, 1), (1, 0)), -5), (.05, silk(r, .6), -8))


@boss("widow_land", "the leap ends: she slams down", 2)
def _(r, k):
    return mix(1.1, (0, thud(145, 48, .45, 22, 11), 2), *[(.012 * i, B.rib(r, 1, i % 5), -1) for i in range(6)], (.02, crumbs(r, .6, 60, 700, 4000), -3), (.05, silk(r, .5, 3000, 1500), -7))


@boss("widow_wires", "_string_wires(): she strings three wires")
def _(r, k):
    return mix(1.4, *[(.2 * i, mix(.6, (0, whoosh(r, .2, 1500, 4000, .4), -4), (.13, strike(r, np.array([1, 2.01, 3.03, 4.1]) * (290 + 75 * i), [.4, .28, .18, .1], [1, .8, .6, .4], 1, .9, .5), 0), (.17, bell(r, 2100 + 160 * i, .3), -8)), 0) for i in range(3)])


@boss("widow_cradles", "_lay_cradles(): she lays cradles that will hatch")
def _(r, k):
    y = mix(1.5, *[(.24 * i, splat(r, .7), -1) for i in range(3)], *[(.24 * i + .1, creak(r, .2, [30, 18], .9), -6) for i in range(3)])
    return y + mix(1.5, *[(.1 + .24 * i, bell(r, hz(n), .8, .1), -7) for i, n in enumerate(("Bb4", "G4", "Db4"))])


@boss("widow_wrap_windup", "weeping over you as you play dead: 0.6 s before she wraps you", fit=.6)
def _(r, k):
    return mix(.75, (0, throat(r, .58, [(0, 300), (1, 560)], ["oo", "ee"], .95, .7, 0, shape=((0, .1), (.95, 1), (1, 0))), 0), (.0, silk(r, .58, 1500, 6000), -2), (.1, ticks(r, .5, rush_of(10, 30, .42), 900, 1700, .03), -6))


@boss("widow_veil", "the shovel meets the closed veil and does little", 2, vol=-4, voices=2)
def _(r, k):
    return mix(.45, (0, air(r, .22, [(0, 2600 + 300 * k), (1, 1100)], .6, (0, 0), (.08, 1), (1, 0)), 0), (0, thud(170, 110, .08, 40, 40), -2), (.02, bell(r, 1700 + 200 * k, .2, .05), -11))


@boss("widow_veil_torn", "pierce(): her own thorn tears the veil open")
def _(r, k):
    n = int(.5 * SR); rip = env(tf_noise(r, .5, lambda t, f: bump(f, 1500 + 5000 * t, .7)) * np.clip(slow_noise(r, n, 130) + .5, 0, 3), (0, .4), (.8, 1), (1, 0))
    return mix(1.9, (0, rip, 0), (.42, glass(r, 1.0, [(0, 1170), (.15, 1240), (1, 420)], (0, 0), (.06, 1), (.5, .7), (1, 0)), 0), *[(.42 + .5 * u, bell(r, r.uniform(2200, 3900), .3, .3), -8 - 8 * u) for u in np.sort(r.random(8))], (.45, sob(r, .5, 560, 360), -4))


@boss("widow_hurt", "she loses health", 3, vol=-3)
def _(r, k):
    return mix(.65, (0, glass(r, .32, [(0, 780 + 110 * k), (1, 520)], (0, 0), (.06, 1), (1, 0)), 0), (0, B.rib(r, .9, k), -1), (.02, sob(r, .28, 470 + 40 * k, 350), -4))


@boss("widow_half", "at half health she tears off her ring; the cradles rock")
def _(r, k):
    y = mix(2.8, (0, glass(r, 1.3, [(0, 466), (.3, 932), (.6, 880), (1, 415)]), 0), (.05, sob(r, 1.2, 520, 300, breath=.35), -2), (.9, B.skull(r, 1), 1))
    return y + mix(2.8, *[(1.15 + sum(.26 * .76 ** j for j in range(i)), bell(r, 2640 + 25 * i, .35, .3), -4 - 1.3 * i) for i in range(8)])       # the ring rolls away


@boss("widow_defeat", "world.kill(boss) in the second world: she weeps no more", room_=(.45, 1.3))
def _(r, k):
    y = mix(4.2, (0, glass(r, 2.0, [(0, 932), (.2, 988), (1, 247)], (0, 0), (.05, 1), (.7, .6), (1, 0)), 0), (.3, sob(r, .8, 480, 330), -2), (1.15, sob(r, .8, 400, 240), -4), *[(1.5 + .09 * i + r.uniform(0, .04), B.rib(r, .9, r.integers(5)), -2 - .6 * i) for i in range(9)], (1.55, thud(110, 45, .5, 22, 10), 1), (1.7, silk(r, 1.2, 3000, 1000), -7))
    return y + mix(4.2, *[(2.75 + .2 * i, bell(r, hz(n), 1.2, .05), -5) for i, n in enumerate(("D5", "Bb4", "G4"))])


# ---------- Morell: brass, iron and drill ----------
def general(r, d, p, w, **o):
    return throat(r, d, p, w, 1.3, **{**dict(breath=.15, growl=.6, rasp=29), **o})


def call(r, notes, t0=0, vel=.85, g=0):
    out, t = [], t0
    for n, d in notes:
        if n: out.append((t, reed(r, hz(n), d * .92, vel), g))
        t += d
    return out


@boss("morell_entrance", "boss.awake in the General's Redoubt")
def _(r, k):
    roll = [(1 - .86 ** (i + 1)) * 0 + i * .052 for i in range(17)]
    return mix(3.3, *[(t, strike(r, [96, 151, 207, 290], [.16, .11, .08, .05], [1, .7, .5, .4], .8, .4, .3, .5), -9 + .5 * i) for i, t in enumerate(roll)], *call(r, [("G3", .16), ("G3", .16), ("D4", .3), ("Db4", .3), ("G4", .7)], .95), (.95, B.skull(r, 1), 1), (2.6, general(r, .38, [(0, 110), (.4, 150), (1, 95)], ["mm", "ah", "mm"]), -1), (2.75, metal(r, 640, .4), -9))


@boss("morell_whistle_windup", "mode becomes whistle: he draws breath for 0.7 s, then orders his men", fit=.7)
def _(r, k):
    return mix(.8, (0, air(r, .62, [(0, 500), (1, 1700)], .45, (0, .1), (.85, 1), (1, 0)), 0), *[(.04 + .15 * i, strike(r, [96, 151, 207, 290], [.12, .09, .06, .04], [1, .7, .5, .4], .8, .5, .25, .6), -5 + 1.5 * i) for i in range(4)], (.1, ticks(r, .4, [0, .15, .3], 2600, 3600, .03), -9))


@boss("morell_fall_in", "_command() with few men: 'Fall in!', he whistles up more")
def _(r, k):
    return mix(1.35, (0, pea(r, .14, 2100), 0), (.2, pea(r, .14, 2100), 0), (.4, pea(r, .6, 2300), 0), (.1, general(r, .25, [(0, 130), (1, 180)], ["ah", "nn"]), -7))


@boss("morell_charge_order", "_command() with men on the field: 'Charge!', all of them attack")
def _(r, k):
    return mix(1.3, *call(r, [("G4", .10), ("G4", .10), ("Bb4", .10), ("D5", .55)]), (.3, pea(r, .5, 2500), -5), (.3, general(r, .35, [(0, 150), (.4, 210), (1, 130)], ["ah", "ah", "uh"]), -4))


@boss("morell_horn_breath", "mode becomes horn: 0.45 s of breath before the first note", fit=.45)
def _(r, k):
    return mix(.55, (0, air(r, .42, [(0, 900), (1, 2600)], .4, (0, .1), (.9, 1), (1, 0)), 0), (0, metal(r, 900, .06), -8), (.05, throat(r, .36, [(0, 150), (1, 230)], ["oo", "oo"], 1.3, 1.2, 0, shape=((0, .1), (.9, 1), (1, 0))), -6))


@boss("morell_horn", "_blow(), first half: one fan of spores, every 0.7 s", 2, voices=2)
def _(r, k):
    n = ("Db4", "D4")[k]
    return mix(.8, (0, reed(r, hz(n), .42, 1.0, .12), 0), (0, reed(r, hz(n) * 1.498, .38, .8, .12), -6), (0, env(band(white(r, .35), 500, 3500, 1), (0, 1), (.2, .3), (1, 0)), -5), (0, thud(150, 80, .12, 34, 26), -4))


@boss("morell_horn_spiral", "_blow(), second half: one spore of the spiral, every 0.09 s", 4, db=-20, voices=4, pitch=.02, room_=(.15, .3))
def _(r, k):
    return mix(.25, (0, reed(r, hz(("G4", "Bb4", "Db5", "D5")[k]), .10, .95, .1), 0), (0, bubble(r, 500, .05, .5), -6))


@boss("morell_mortars", "_shout('Mortars!'): shells are called down")
def _(r, k):
    y = mix(1.5, (0, general(r, .2, [(0, 140), (1, 175)], ["mm", "oh"]), 0), (.2, general(r, .28, [(0, 180), (1, 115)], ["ah", "uh"]), 0))
    return y + mix(1.5, *[(.42 + .2 * i, mix(.45, (0, thud(200, 72, .25, 22, 16), 1), (0, metal(r, 190 + 12 * i, .2, .6, soft=.4), -3), (0, env(band(white(r, .3), 250, 2000, 1), (0, 1), (.15, .4), (1, 0)), -4)), -1) for i in range(3)])


@boss("morell_stamp_windup", "_march() when you crowd him: he lifts his boot, 0.7 s until the stamp", fit=.7)
def _(r, k):
    return mix(.82, (0, general(r, .66, [(0, 85), (1, 160)], ["mm", "nn", "ah"], growl=1, rasp=36, shape=((0, .15), (.93, 1), (1, 0))), -5), (.06, ticks(r, .56, [0, .13, .25, .37, .47], 2200, 3000, .05), 1), (.12, env(creak(r, .54, [22, 38, 70], .62), (0, .4), (1, 1)), 1))      # boot leather and spurs


@boss("morell_stamp", "the stamp lands")
def _(r, k):
    return mix(1.2, (0, thud(155, 44, .55, 18, 9), 3), (0, stone(r, 230, .09), 1), (0, metal(r, 560, .35), -4), (.03, crumbs(r, .7, 70, 600, 3800), -4))


@boss("morell_last_post", "mode becomes honours: he bares his head and plays for the fallen (3.6 s). Stay down too long and he buries you", vol=-3, room_=(.5, 1.5), fit=3.6)
def _(r, k):
    tune = [("D4", .42), ("Bb4", .30), ("G4", .78), ("F4", .30), ("Db5", .62), ("C5", .30), ("G4", .80)]
    y = mix(4.0, *call(r, tune, .0, .55))
    return y + mix(4.0, (.0, metal(r, 480, .5, soft=.5), -14), (1.5, strike(r, [90, 142, 200], [.3, .2, .12], [1, .6, .4], .5, .2, .5), -12), (3.0, strike(r, [90, 142, 200], [.3, .2, .12], [1, .6, .4], .5, .2, .5), -10))


@boss("morell_bury", "'Bury him!': the salute ends while you lie still, three shells follow")
def _(r, k):
    return mix(1.2, (0, general(r, .2, [(0, 170), (1, 150)], ["eh", "rr"]), 0), (.22, general(r, .42, [(0, 185), (1, 95)], ["ee", "uh", "mm"]), 1), (.1, metal(r, 700, .25), -8), (.62, B.skull(r, 1), 1))


@boss("morell_cap", "the shovel meets his iron cap and does little", 2, vol=-3, voices=2)
def _(r, k):
    return mix(.8, (0, metal(r, 520 + 60 * k, .45, .8), 0), (0, metal(r, 1240, .15), -4), (0, plank(r, 200, .05), -4))


@boss("morell_cap_off", "daze(): the cap is knocked off, he is open for 3.2 s")
def _(r, k):
    y = mix(2.1, (0, metal(r, 430, .8, .85), 2), (0, thud(170, 80, .2, 32, 22), 0), (.05, general(r, .35, [(0, 230), (1, 130)], ["ah", "oh"], growl=.3), -2))
    return y + mix(2.1, *[(.55 + sum(.27 * .77 ** j for j in range(i)), metal(r, 610 + 14 * i, .26, .8), -3 - 1.5 * i) for i in range(8)])


@boss("morell_hurt", "he loses health", 3, vol=-3)
def _(r, k):
    return mix(.6, (0, general(r, .24, [(0, 160 + 16 * k), (1, 98)], [("uh", "mm"), ("ah", "uh"), ("eh", "mm")][k]), 0), (0, squelch(r, .12, 850, 400), -3), (.02, ticks(r, .2, [0, .05, .09], 2300, 3400, .03), -9))


@boss("morell_half", "at half health he tears off his medals: 'All of you! Now!'")
def _(r, k):
    y = mix(2.4, (0, air(r, .3, [(0, 1500), (1, 4500)], .7, (0, .4), (.8, 1), (1, 0)), 0), (.32, general(r, .8, [(0, 150), (.4, 225), (1, 140)], ["ah", "oh", "ah", "uh"]), 1), *[(.3 + .55 * u, metal(r, r.uniform(1700, 3300), .25), -5 - 7 * u) for u in np.sort(r.random(10))])
    return y + mix(2.4, *call(r, [("G4", .12), ("Db5", .12), ("D5", .6)], 1.15), (1.39, B.skull(r, 1), 1))


@boss("morell_defeat", "world.kill(boss) in the third world: he is discharged", room_=(.45, 1.2))
def _(r, k):
    n = int(1.3 * SR); u = np.linspace(0, 1, n)
    sag = env(mode_filter(harmonics(hz("D4") * .32 ** (u ** 1.5) * (1 + .02 * sway(4.6, n, r)), lambda q: 1 / q ** .7), [600, 1350], [.006, .005], [1, .8], .3), (0, 0), (.05, 1), (.7, .8), (1, 0))   # the trumpet dies first
    y = mix(4.0, (0, sag, 0), (.2, general(r, 1.1, [(0, 170), (.3, 150), (1, 48)], ["ah", "oh", "uh", "mm"], growl=1), -1), (1.3, thud(120, 38, .8, 16, 7), 4), (1.3, metal(r, 330, 1.0, .85), 0), *[(1.75 + sum(.25 * .78 ** j for j in range(i)), metal(r, 600 + 12 * i, .25), -4 - 1.7 * i) for i in range(7)])
    return y + mix(4.0, *[(2.75 + .33 * i, strike(r, [90, 142, 200], [.3, .2, .12], [1, .6, .4], .5, .25, .5), -4 - 2 * i) for i in range(3)])
