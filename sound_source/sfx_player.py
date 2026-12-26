"""The undertaker."""
from sfx_core import *
import effects as first


def like(fn, spread):
    """Another take of an approved sound: same recipe, fresh chance, slightly bigger or smaller."""
    return lambda r, k: speed(fn(r), 1 + spread * [0, -1, .6, 1][k % 4] + r.uniform(-.01, .01))


for nm, fn, sp, w in (("shovel_swing", first.shovel_swing, .06, "every swing of the shovel"), ("shovel_hit_turnip", first.shovel_hit_turnip, .06, "the shovel hits any soft vermin"),
                      ("hurt", first.hurt, .05, "player.hurt() takes health")):
    sound(nm, 4, keep=1, when=w, voices=3 if nm == "shovel_hit_turnip" else 1, vol=-5 if nm == "shovel_swing" else 0)(like(fn, sp))
for nm, w, v in (("scoop_mulch", "a pile of mulch reaches you", 2), ("spray", "spraying starts; repeat every 0.45 s while the button is held", 2), ("play_dead", "you lie down", 1),
              ("composting", "mulch turns into health while you look dead; repeat while it lasts", 1), ("wax_seal", "earn_seal()", 1), ("gourd_burst", "a gourd lands: _boom() from throw_gourd", 2),
              ("menu_confirm", "a plank or book entry is chosen", 1)):
    sound(nm, 1, keep=1, when=w, voices=v, vol=-4 if nm in ("spray", "scoop_mulch") else 0)(None)


@sound("shovel_stone", 2, vol=-2, when="the swing meets a rock, a tombstone or a wall")
def _(r, k):
    return mix(.6, (0, metal(r, 1050 + 90 * k, .30, .75), 0), (0, stone(r, 390 - 30 * k), 1), (0, plank(r, 210, .06), -8), (.02, crumbs(r, .35, 26, 1500, 6000), -9), (.045, metal(r, 1700, .08), -12))


@sound("shovel_wood", 2, vol=-2, when="the swing meets a root, a coffin, a crate or a fence of planks")
def _(r, k):
    return mix(.6, (0, plank(r, 165 + 25 * k, .17, .8), 0), (.004, env(band(white(r, .05), 700, 4500), (0, 1), (.2, .4), (1, 0)), -7), (0, metal(r, 780, .09, .6), -13), (.06, creak(r, .2, [60, 35, 20], .7), -13), (.03, crumbs(r, .3, 16, 1200, 4500), -14))


@sound("shovel_earth", 2, vol=-3, when="the swing meets an earth bank, or digs up a plant")
def _(r, k):
    return mix(.7, (0, thud(140 - 12 * k, 75, .2, 36, 24), 0), (0, air(r, .16, [(0, 1700), (1, 600)], .7, (0, 0), (.04, 1), (1, 0)), 0), (.02, crumbs(r, .55, 80, 700, 4800), -3), (.0, metal(r, 1250, .07, .5), -15))


@sound("shovel_iron", 2, vol=-3, when="the swing meets iron: a gate, a fence, an iron dummy")
def _(r, k):
    rust = crumbs(r, .4, 40, 1500, 6500); hinge = creak(r, .22, [70, 38, 22], .55)
    return mix(1.1, (0, sheet(r, 330 + 35 * k, .5, .7, .7), 0), (0, metal(r, 610 + 45 * k, .22, .7), -5), (0, thud(180, 100, .12, 40, 28), -2), (.015, rust, -9), (.10, hinge, -12), (.09, ticks(r, .3, [0, .05, .11, .15], 2200, 3600, .03), -14))


def step(ground):
    def make(r, k):
        heel, toe = 0, r.uniform(.055, .085)
        side = [0, 1, .35, .7][k]                          # left and right foot, neither quite the same
        if ground == "earth":
            return mix(.35, (heel, thud(120 - 14 * side, 70, .09, 40, 45), -3), (heel, air(r, .10, [(0, 900 + 300 * side), (1, 500)], .8, (0, 0), (.1, 1), (1, 0)), -2),
                       (.01, crumbs(r, .2, 22, 1100, 5200), 0), (toe, crumbs(r, .12, 14, 1600, 6000), -3))
        if ground == "mud":
            y = mix(.45, (heel, squelch(r, .13, 700 + 120 * side, 260), 0), (heel, thud(130, 75, .08, 40, 45), -5), (.11, squelch(r, .10, 420, 900 + 200 * side), -4))
            drops(r, y, .08, .3, 5, 700, 1700, .10 * np.abs(y).max()); return y
        if ground == "stone":
            return mix(.35, (heel, stone(r, 330 + 60 * side, .03), 0), (heel, plank(r, 190, .05, .5), -2), (toe, stone(r, 520 + 60 * side, .02), -7), (.01, crumbs(r, .16, 7, 1800, 5500), -10))
        if ground == "planks":
            y = mix(.4, (heel, plank(r, 112 + 22 * side, .13, .35), 0), (toe, plank(r, 150 + 20 * side, .09, .5), -6))
            return y + mix(.4, (.06, creak(r, .22, [22, 34, 18], 1.1), -15 if k % 2 else -11)) 
        return mix(.35, (heel, stone(r, 760 + 90 * side, .035), 0), (heel, plank(r, 230, .04, .7), -4), (toe, stone(r, 1050, .025), -5), (.015, metal(r, 2300, .05, .5), -17))
    return make


for g, w in (("earth", "leaves, soil and trails (litter, garden, roots, trench, parade)"), ("mud", "ponds and wet ground (any pond tile, fungal, grave)"), ("stone", "stone and bone (bones, crypt, powder)"),
             ("planks", "wooden boards (bunks, start shafts)"), ("tile", "glazed tile (ward, the Widow's chapel)")):
    sound("step_" + g, 4, db=-29, voices=2, pitch=.06, when="a footstep on " + w + ", about every 0.33 s of walking", room_=(.10, .25))(step(g))


@sound("dash", 2, vol=-4, voices=1, when="the dash starts (0.18 s)")
def _(r, k):
    return mix(.5, (0, whoosh(r, .30, 380, 1500 + 200 * k, .3, .5), 0), (0, env(tf_noise(r, .28, lambda t, f: bump(f, 650, .7)) * np.clip(1 + slow_noise(r, int(.28 * SR), 42), 0, 3), (0, 0), (.2, 1), (1, 0)), -3),
               (.0, crumbs(r, .2, 24, 900, 4500), -6), (.19, crumbs(r, .2, 18, 1100, 5000), -7), (.19, thud(130, 80, .08, 40, 40), -8))


@sound("get_up", 1, vol=-3, voices=1, when="you let go of Play Dead and rise (0.35 s)")
def _(r, k):
    return mix(.75, (0, throat(r, .36, [(0, 92), (.5, 135), (1, 108)], ["mm", "uh", "mm"], 1.05, .16, .35, 32), 0), (.02, air(r, .33, [(0, 500), (1, 1300)], .7, (0, 0), (.5, 1), (1, 0)), -4),
               (.05, crumbs(r, .5, 46, 1200, 6000), -4), (.12, ticks(r, .2, [0, .035, .09], 900, 1500, .02), -5), (.38, plank(r, 240, .04), -11))


@sound("satchel_full", 1, vol=-3, voices=1, when="the pack becomes overfull (bloated turns true)")
def _(r, k):
    d = .55
    belch = throat(r, d, [(0, 75), (.3, 98), (1, 58)], ["oh", "uh", "oo"], 1.25, .08, .9, 24)
    return mix(1.0, (.08, belch, 0), (0, creak(r, .2, [40, 90], .55), -8), (.55, air(r, .35, [(0, 1600), (1, 700)], .5, (0, 0), (.1, 1), (1, 0)), -10), (.0, plank(r, 300, .04, .3), -8))


@sound("spray_empty", 1, vol=-4, voices=1, when="the spray button is pressed with an empty pack")
def _(r, k):
    c = lambda q: ticks(r, .06, [0], 1300 * q, 1500 * q, .02)
    return mix(.6, (0, c(1), 0), (.03, air(r, .09, [(0, 3500), (1, 2200)], .5), -8), (.15, c(1.06), -2), (.18, air(r, .13, [(0, 2600), (1, 900)], .5), -8), (.33, bubble(r, 420, .06, .9), -8))


@sound("gourd_throw", 1, vol=-3, voices=1, when="throw_gourd(): the gourd leaves your hand (it flies 0.5 s)")
def _(r, k):
    spin = whoosh(r, .46, 420, 900, .45, .35); spin = spin * (1 + .7 * sway(13, len(spin), r))
    return mix(.75, (0, throat(r, .13, [(0, 120), (1, 95)], ["uh", "mm"], 1.05, .2, .2), -3), (.04, spin, 0), (.02, fizz(r, .5), -9), (0, plank(r, 260, .05, .3), -8))


@sound("death", 1, voices=1, when="world.finish('lost'): the undertaker is buried for good", room_=(.3, .7))
def _(r, k):
    lid = mix(.9, (0, plank(r, 92, .30, .5), 0), (0, plank(r, 141, .2, .7), -3), (.07, plank(r, 98, .2, .4), -9))
    sigh = throat(r, 1.1, [(0, 122), (.15, 128), (1, 58)], ["ah", "uh", "oo", "mm"], 1.05, .25, .15, shape=((0, 0), (.1, 1), (.5, .6), (1, 0)))
    y = mix(3.3, (0, thud(140, 55, .5, 26, 10), 2), (0, sigh, -2), (.95, creak(r, .5, [14, 26, 44], 1.4), -9), (1.45, lid, 3), (1.8, crumbs(r, .4, 60, 500, 3000), -3), (2.15, crumbs(r, .35, 50, 500, 2600), -6))
    return y


BREATH = (.20, .45)                                       # how long one breath takes to come and to go, and when the game asks for the next one


@sound("wheeze", 7, db=-20, vol=-2, voices=3, pitch=.015, when="Old Wheezer breathes in; repeat every 0.45 s while the button is held: each take fades in exactly as the one before fades out", room_=(.06, .2))
def _(r, k):
    d = sum(BREATH); n = int(d * SR); t = np.arange(n) / SR
    flap = 1 + .22 * np.clip(slow_noise(r, n, 19), -1.5, 2) + .12 * sway(11, n, r)                    # the leather gives and tightens
    own = 1 + .05 * np.sin(2.4 * k)                                                                    # the hose is never bent quite the same
    pipe = tf_noise(r, d, lambda q, f: bump(f, own * 520, .20) + .70 * bump(f, own * 1240, .13) + .22 * bump(f, own * 2650, .16) + .05 * bump(f, 1500, 1.2))[:n] * flap
    snore = throat(r, d, [(0, 62), (.5, 70), (1, 66)], ["rr", "uh"], 1.5, .22, .8, 21, shape=((0, 1), (1, 1)))[:n]
    lid = ticks(r, d, np.sort(r.uniform(.05, .55, 3 + k % 3)), 520, 980, .022, .5)                    # the coffin lid does not quite close
    parts = [(0, pipe, 0), (0, snore, -2), (0, lid, -7), (0, creak(r, d, r.uniform(14, 34, 3), 1.2), -10)]
    if k % 7 in (1, 4, 6):                                                                             # and one bronchus is of its own opinion
        m = int(.30 * SR); f = glide(r, m, [(0, 880 + 90 * k), (.6, 1010 + 90 * k), (1, 960 + 90 * k)], .02, .012)
        parts.append((r.uniform(.1, .2), env(hum(f, .9, r) * np.clip(1 + .5 * slow_noise(r, m, 24), 0, 2), (0, 0), (.35, 1), (.6, .8), (1, 0)), -10))
    y = mix(d, *parts)[:n]; a, at = BREATH
    return y * np.sin(np.pi / 2 * np.clip(t / a, 0, 1)) * np.cos(np.pi / 2 * np.clip((t - at) / a, 0, 1))


@sound("wheeze_puff", 3, vol=-3, voices=1, when="Old Wheezer coughs out what he had in the horn", room_=(.16, .35))
def _(r, k):
    f = (174, 156, 185)[k]; d = (.24, .28, .21)[k]
    toot = env(reed(r, glide(r, int(d * SR), [(0, f * .86), (.2, f), (.65, f * .92), (1, f * .55)], .02, .015), d, .95, .15), (0, .3), (.08, 1), (.6, .8), (1, 0))
    cough = throat(r, .17, [(0, 118), (.25, 150), (1, 74)], ["uh", "ah", "mm"], 1.3, .55, .8, 26, shape=((0, 0), (.06, 1), (.4, .6), (1, 0)))
    return mix(.8, (0, cough, -4), (.012, toot, 3), (0, thud(150, 70, .12, 40, 26), -5), (.01, air(r, .34, [(0, 1700), (1, 480)], .6, (0, 0), (.06, 1), (.3, .5), (1, 0)), -11),
               (d + .06, ticks(r, .16, [0, .045, .10], 520, 900, .025, .5), -7), (.10, crumbs(r, .3, 14, 1200, 4200), -15))


# ---------- Stubborn Mold: a bone cracks and the mold sews it shut. The picture, a flash, a tuft and flying crumbs, is over after 0.75 s.
SEWN, TORN, DROPPED = .60, .52, .745


def bone_crack(r, k):
    """Dry and close, all of it in 90 ms: one hard snap, then the crack runs on in splinters, each smaller and higher than the one before."""
    y = np.zeros(int(.18 * SR)); f = (690, 610, 760, 655)[k % 4]
    snap = band(white(r, .030), 1300, 9000, 1) * np.exp(-tt(.030) * 150)
    put(y, snap / np.abs(snap).max(), 0, 1.0)
    shell = strike(r, np.array([1, 1.71, 2.63, 3.9, 5.7]) * f, [.07, .06, .045, .03, .02], [.7, 1, 1, .9, .7], 1, 1, .14, .8)
    put(y, shell / np.abs(shell).max(), 0, 1.0)
    t = 0.0
    for i in range(4 + k % 2):
        t += r.uniform(.009, .021) * (1 + .12 * i); q = r.uniform(1700, 2500) * (1 + .16 * i)
        chip = strike(r, [q, 1.63 * q, 2.4 * q], [.022, .014, .008], [1, .8, .6], 1, 1, .035, 1.2) + .5 * band(white(r, .035), 2000, 8000, 1)[:int(.035 * SR)] * np.exp(-tt(.035) * 320)
        put(y, chip / np.abs(chip).max(), t, r.uniform(.55, .9) * .86 ** i)
    return np.tanh(3 * y / np.abs(y).max())                # more bone, less spike


def stitch(r, i, d):
    """A thread hauled through something wet: it catches, slides and goes tight. Each one sits higher than the last."""
    n = int(d * SR); wet = squelch(r, d, 420 * 1.2 ** i, 1150 * 1.2 ** i)
    slide = tf_noise(r, d, lambda t, f: bump(f, 1500 * 1.12 ** i * 2 ** (t / d), .20))[:n] * np.clip(.35 + .9 * slow_noise(r, n, 150), 0, 2.5)
    return mix(d + .05, (0, wet, 0), (0, env(slide, (0, .2), (.7, 1), (1, 0)), -2), (d * .55, bubble(r, r.uniform(520, 760) * 1.12 ** i, .045, .8), -7))


def sewing(r, k, at=(.125, .24, .345, .440), hard=5):
    """The crack and the stitches. The last time there are only two before it gives way."""
    at = np.array(at) + r.uniform(-.022, .022, len(at))
    return [(0, bone_crack(r, k), hard)] + [(t, stitch(r, i, d), g) for i, (t, d, g) in enumerate(zip(at, (.11, .10, .09, .08), (-1, -.5, 0, .5)))]


@sound("mold_holds", 4, db=-18.5, vol=2, voices=2, pitch=.02, when="player._lose(): Stubborn Mold catches a killing blow and has more left; crack at 0, sewn shut by 0.6 s", room_=(.05, .2), over=.95)
def _(r, k):
    shut = mix(.2, (0, squelch(r, .09, 1500, 520), 0), (0, thud(210, 120, .08, 40, 40), -2), (.004, strike(r, np.array([1, 1.9, 3.1]) * (400 + 25 * k), [.05, .03, .02], [1, .7, .4], .8, .5, .12), -3))
    return mix(.85, *sewing(r, k), (SEWN - .065, shut, 1))


@sound("mold_tears", 3, db=-18.5, vol=2, voices=2, pitch=.02, when="player._lose(): the last Stubborn Mold catches a killing blow; begins alike, but tears at 0.52 s and drops off at 0.75 s", room_=(.05, .2), over=1.0)
def _(r, k):
    n, m = int(.20 * SR), int(.20 * SR)
    pull = tf_noise(r, .20, lambda t, f: bump(f, 800 * 2.6 ** (t / .20), .22) + .5 * bump(f, 2100 * 2.2 ** (t / .20), .18))[:m] * np.clip(.2 + 1.1 * slow_noise(r, m, 75), 0, 2.5)
    threads = ticks(r, .20, np.sort(r.uniform(.01, .15, 4)), 1500, 3400, .016)             # they give way one after the other
    rip = tf_noise(r, .20, lambda t, f: bump(f, 4200 * .36 ** (t / .20), .8))[:n] * np.clip(.25 + 1.1 * slow_noise(r, n, 210), 0, 3)
    tear = mix(.33, (0, env(rip, (0, .5), (.05, 1), (.75, .8), (1, 0)), 0), (0, crumbs(r, .23, 55, 1600, 6000), -3), (0, stone(r, 900, .02), -9))
    flop = mix(.25, (0, squelch(r, .13, 780, 230), 0), (0, thud(125, 62, .11, 34, 30), -3), (.045, bubble(r, 300, .05, .5), -10))
    return mix(1.0, *sewing(r, k, (.115, .215), 7.5), (TORN - .195, env(pull, (0, .2), (.9, 1), (1, .4)), -1), (TORN - .18, threads, -6), (TORN, tear, 9), (DROPPED, flop, -4))
