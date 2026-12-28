"""Two houses inside a level: The Weigh House and Dampley Hall. Dry boards, brass, iron and chain in the one; panelling, bell wires and coats without
anybody in them in the other. Cut from the same recordings as sfx_growths.py, and SOUND_RECORDINGS has to name their folder.
The Weigh House lives from one difference: light is one dry tick up high, heavy is deep, groans and takes its time.
In Dampley Hall four bells say where to run. They are four different bells, not one bell at four speeds.
Nothing in here is a warning, so everything starts strong and dies away.
python sfx_houses.py [names]   makes them all or only these, and writes their entries into entries_houses.json beside sounds.json"""
from sfx_growths import *

GLOCK = VSCO + "Percussion/Glock/glock_medium_%s.wav"
STICK = VCSL + "Membranophones/Struck Membranophones/Snare Drum, Rope Tension/RopeSnare_%s_rr%d.wav"


# ---------- what the houses are made of
def uneven(r, n, a, b, spread=.38, ratio=1.0):
    """n moments from a to b, no two gaps alike; ratio > 1: each gap is longer than the one before, it runs down."""
    g = np.exp(r.normal(0, spread, n - 1)) * ratio ** np.arange(n - 1); return a + np.r_[0, np.cumsum(g)] / g.sum() * (b - a)


def skin(r, q, t, lo=None, hi=None, big=True, soft=False):
    """The choked frame drum: whatever is hollow and gets a knock."""
    return dead(cut(FRAME % f"{'L' if big else 'S'}_HitMuted_v{2 if soft else 3}_rr{r.integers(1, 3)}", 0, .5, near(r, q), lo=lo, hi=hi), t)


def anvil(r, q, t, lo=None, hi=None, hard=3):
    return dead(cut(ANVIL % f"{r.integers(1, 4)}_v{hard}", .004, .9, near(r, q, .06), lo=lo, hi=hi), t)


def snap(r, q=1.0, t=.05):
    """Dry wood gives way: the rim of the snare, and splinters behind it."""
    teeth = cut(RATCHET % ("1_Crank_rr1", "2_Crank_v1_rr1", "1_Crank_rr3")[r.integers(3)], .005, .13, near(r, .55 * q, .1), lo=350, hi=6500, down=.08)
    return mix(.24, (0, dead(cut(STICK % ("sidestick_Main_vl2", r.integers(1, 3)), 0, .4, near(r, .8 * q), lo=220), t), 0), (.003, teeth, -5))


def board(r, f, t=.12, hard=.7):
    """A floor board, and the hollow under it."""
    return mix(2.4 * t + .05, (0, plank(r, f, t, hard), 0), (0, skin(r, f / 105, .9 * t, hi=1300), -1), (0, tock(r, "G3", f / 170, .35 * t), -5))


def small(r, f, ring, bright=.7):
    """Small metal weighs nothing: metal() without the thump underneath, which belongs to a gate."""
    return highpass(metal(r, f, ring, bright), .6 * f, 3)


def link(r, q=1.0, t=.035):
    """One link of a chain falls against the next."""
    return mix(.13, (0, anvil(r, r.uniform(.72, 1.05) * q, t, lo=300, hi=7500), 0), (0, small(r, r.uniform(620, 980) * q, .05, .75), -3), (r.uniform(.006, .014), anvil(r, r.uniform(1.0, 1.4) * q, .6 * t, lo=500, hi=7500, hard=2), -7))


def iron_groan(r, d, f, n, long=.11):
    """Iron plates give way against each other, slip by slip, no two gaps alike."""
    g = np.exp(r.normal(0, .55, n)); at = (np.cumsum(g) / g.sum() * d * .95 * SR).astype(int); x = np.zeros(int(d * SR)); x[at] = r.uniform(.3, 1, n)
    k = np.array([1, 1.483, 2.02, 2.71, 4.1, 6.3]) * r.uniform(.98, 1.02, 6); return mode_filter(lowpass(x, 5000, 1), f * k, long * k ** -.6, [1, .9, .9, .7, .4, .2]) * 30


def groan(r, a, d, k, lo=90, hi=1800, which="rub7"):
    """A drum skin rubbed with a wet thumb: heavy timber and iron that would rather not."""
    m = 1.3 * d * max(np.atleast_1d(k)) + .1; x = cut(DRUM % which, a, a + m, k, lo=lo, hi=hi, up=.004)[:int(d * SR)]; return fades(x * np.clip(1 + .8 * slow_noise(r, len(x), 24), .1, 3), .003, .05)


def fold(r, d, c, sink=.45, rough=34):
    """One fold of heavy cloth."""
    n = int(d * SR); x = tf_noise(r, d, lambda q, f: bump(f, c * (1 - sink * q / d), .55) + .25 * bump(f, 3.1 * c, .4))[:n] * np.clip(.35 + .9 * slow_noise(r, n, rough), 0, 2.5); return env(x, (0, 0), (.08, 1), (.45, .55), (1, 0))


def hanger(r, q=1.0, swing=2):
    """A wooden hanger's hook goes over a brass rail and rocks there."""
    hook = lambda g, s: mix(.12, (0, small(r, 1750 * q * s, .06, .7), -3), (0, tock(r, "C5", 1.05 * q * s, .03), 0), (0, anvil(r, 1.25 * q * s, .025, lo=600, hi=7000, hard=2), -6))
    at = np.cumsum(np.r_[0, r.uniform(.045, .085, swing) * 1.25 ** np.arange(swing)]); return mix(at[-1] + .14, *[(t, hook(i, r.uniform(.94, 1.06)), -5.5 * i) for i, t in enumerate(at)])


def latch(r, q=1.0):
    return mix(.12, (0, anvil(r, .85 * q, .035, lo=250, hi=6000, hard=2), 0), (0, tock(r, "G4", .9 * q, .03), 0), (r.uniform(.018, .03), click(r, r.integers(4), .8 * q), -4))


def straw(r, d, n, lo=2200, hi=7500):
    """Straw, grain, dust."""
    x = env(band(white(r, d), 900, 5200, 1) * np.clip(.5 + slow_noise(r, int(d * SR), 45), 0, 3), (0, 1), (.2, .55), (1, 0)); return mix(d + .02, (0, x, -3), (0, crumbs(r, d, n, lo, hi, .8), 0))


STRONGEST = {}


def struck_bell(r, f, t, crack, body, hard=.8, tube="E4_ff_rr2", bars=(1, 1.21, 1.52, 2.03, 2.74, 3.8), hand=.0):
    """One stroke on a small old bell. f = the tone one hears, t = seconds it lasts, crack 0 to 1 = how much its lips chatter, body = share of the hum below."""
    if tube not in STRONGEST:
        x = cut(CHIME % tube, .05, .6); S = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 17)); STRONGEST[tube] = np.argmax(S) * SR / (1 << 17)
    n = int(1.15 * t * SR); q = tt(1.15 * t)[:n]; a = cut(CHIME % tube, 0, 1.6 * t * f / STRONGEST[tube] + .1, f / STRONGEST[tube] * r.uniform(.997, 1.003))[:n]; a = highpass(np.pad(a, (0, n - len(a))), .8 * f, 4)            # what lies under its tone comes from the body, not from the long tube
    k = np.r_[.5, bars]; own = modal(1.15 * t, f * k, t * np.r_[.9, 1, .8, .55, .5, .3, .18], np.r_[body, 1, .35, .45, .5 * hard, .4 * hard, .3 * hard], r, .004)[:n]
    y = (a / np.std(a[:3000]) + 1.5 * own / np.std(own[:3000])) * np.exp(-6.91 * q / t)
    if hand: y *= np.where(q < hand, 1, np.exp(-(q - hand) / .012))                              # somebody takes hold of it
    lips = np.clip(sway(r.uniform(52, 74), n, r) + .15, 0, 1) * np.exp(-q / (.35 * t)); buzz = band(np.tanh(3 * y / np.abs(y).max()), 1.6 * f, min(9000, 9 * f), 1)
    y = y * (1 - .55 * crack * np.clip(sway(r.uniform(24, 33), n, r), 0, 1) * np.exp(-q / (.5 * t))) + crack * 1.1 * lips * buzz * np.std(y[:3000]) / np.std(buzz[:3000])
    c = int(.012 * SR); y[:c] += .8 * hard * np.std(y[:3000]) * band(r.standard_normal(c), 1800, 8000, 1) * np.exp(-np.arange(c) / 90); return fades(y, .0006, .02)


# ---------- The Weigh House
@sound("plate_light", 3, db=-24, vol=-2, voices=2, pitch=.05, when="the Weigh House: he steps on a plate and is too light, it hardly moves", room_=(.05, .2), over=.36)
def _(r, k):
    q = (1.0, 1.13, .9)[k]; gap = (.052, .038, .066)[k]
    rivet = mix(.08, (0, anvil(r, 1.35 * q, .026, lo=900, hard=2), 0), (0, tock(r, ("C6", "G5", "C6")[k], q, .02), 1), (0, small(r, 2050 * q, .03, .7), -5))
    return mix(.16, (0, rivet, 0), (gap, click(r, k, 1.5 * q), -13))


@sound("plate_sinks", 3, db=-16.5, vol=0, voices=1, pitch=.03, when="the Weigh House: he is heavy enough, the plate goes down a hand's width", room_=(.16, .4), over=1.0)
def _(r, k):
    q = (1.0, .90, 1.08)[k]; end = (.64, .70, .58)[k]
    first = mix(.5, (0, thud(118 * q, 50, .30, 28, 13), 0), (0, anvil(r, .30 * q, .28, lo=110, hi=3200), 1), (0, skin(r, .62 * q, .22, hi=900), 1))
    down = env(groan(r, (.35, .5, .42)[k], end, ((1.5, .85), (1.4, .8), (1.6, .9))[k], 110, 1700), (0, 1), (.35, .8), (.8, .45), (1, .2))
    slip = env(iron_groan(r, end, 185 * q, (34, 38, 31)[k], .20), (0, 1), (.5, .65), (1, .2))
    stop = mix(.25, (0, anvil(r, .48 * q, .09, lo=150, hi=4000), 0), (0, skin(r, .8 * q, .10, hi=800), 0), (.03, tock(r, "G3", .7 * q, .05), -5))
    return mix(1.0, (0, first, 2), (.03, down, 0), (.04, slip, -2), (end, stop, -1))


@sound("boards_creak", 5, db=-27, vol=4, voices=2, pitch=.06, when="the Weigh House: a step or two on rotten boards while they still hold", room_=(.06, .2), over=.50)
def _(r, k):
    q = (.62, .52, .70, .57, .66)[k]; first = (.16, .11, .24, .13, .19)[k]; again = [(.21, .13), (.17, .20), None, (.24, .10), (.25, .15)][k]
    def thin(d, z): return env(mix(d, (0, fray(r, d, int(d * r.uniform(58, 80)), z), 0), (0, creak(r, d, [r.uniform(60, 90), r.uniform(35, 60), r.uniform(80, 130)], .8 * z), -4)), (0, 1), (.5, .7), (1, 0))
    parts = [(0, tock(r, ("G4", "C5", "G4", "C5", "G4")[k], (1.0, .85, 1.15, 1.0, .9)[k], .025), -3), (0, thin(first, q), 0)]
    if again: parts += [(again[0], thin(again[1], .85 * q), -4)]
    return highpass(mix(.42, *parts), 330, 2)


@sound("boards_break", 2, db=-15, vol=0, voices=1, pitch=.03, when="the Weigh House: he is too heavy for the boards and falls into the Cellar", room_=(.18, .45), over=1.30)
def _(r, k):
    at = ((0, .125, .215), (0, .085, .245))[k]; land = (.80, .76)[k]
    go = lambda i: mix(.4, (0, snap(r, (.72, .85, .62)[(i + k) % 3], .08), 0), (0, board(r, (112, 132, 94)[(i + k) % 3], .15, .9), 0), (.02, fray(r, .12, 9, 1.0), -7), (.03, crumbs(r, .25, 16, 900, 4200), -12))
    fall = env(air(r, .5, [(0, 1100), (1, 380)], .55, (0, 1), (1, 1)), (0, .2), (.15, 1), (.8, .5), (1, .1))
    down = mix(.42, (0, thud(125, 52, .22, 34, 17), 0), (0, skin(r, .72, .16, hi=800), 0), (0, straw(r, .38, 60), -3), (.09, tock(r, "G3", .8, .05), -9))
    return mix(1.25, (at[0], go(0), 0), (at[1], go(1), -1), (at[2], go(2), 0), (at[2] + .08, fall, -9), (land, down, -3), (land + .19, board(r, 160, .06), -14))


@sound("lift_runs", 2, db=-19, vol=0, voices=1, pitch=.03, when="the Weigh House: a goods lift goes up or down; the game plays it deeper for the heavy", room_=(.12, .35), over=1.80)
def _(r, k):
    stop = (1.46, 1.38)[k]; q = (1.0, .9)[k]; at = uneven(r, (8, 7)[k], .10, stop - .09, .42, (1.07, 1.10)[k])
    turn = lambda i: mix(.22, (0, tock(r, ("G3", "C4", "G3", "C4")[i % 4], r.uniform(.72, 1.0) * q, .045), 0), (.01, creak(r, r.uniform(.09, .16), [r.uniform(24, 40), r.uniform(45, 85), r.uniform(20, 34)], r.uniform(1.0, 1.35) / q), -3))
    rope = env(cut(DRUM % "rub10", .4, .4 + 3.2 * stop, (2.9 * q, 1.9 * q), lo=260, hi=2400, up=.01)[:int(stop * SR)], (0, 1), (.4, .7), (1, .3)); rope = rope * np.clip(1 + .9 * slow_noise(r, len(rope), 13), .05, 3)
    jerk = mix(.3, (0, board(r, 118 * q, .10), 0), (0, link(r, .8 * q), -4), (.05, link(r, .9 * q), -8)); sits = mix(.25, (0, skin(r, .68 * q, .13, hi=650), 0), (.0, plank(r, 98 * q, .09, .3), -4), (.05, link(r, .75), -12))
    return mix(1.8, (0, jerk, 2), (.03, rope, -5), *[(t, turn(i), -1.5 - 4 * t / stop) for i, t in enumerate(at)], (stop, sits, -4))


@sound("steam_blows", 3, db=-19, vol=0, voices=2, pitch=.04, when="the Weigh House: a grate puffs", room_=(.12, .3), over=1.20)
def _(r, k):
    d = (1.0, .85, 1.08)[k]; n = int(d * SR); u = np.linspace(0, 1, n); top = (3100, 3600, 2700)[k]
    wet = tf_noise(r, d, lambda t, f: bump(f, top * (1 - .5 * t / d), .75) + .55 * bump(f, 760 - 260 * t / d, .6))[:n]
    wet = env(wet * np.clip(1 + (.25 + .7 * u) * slow_noise(r, n, 31), .05, 3), (0, .9), (.03, 1), [(.22, .62), (.16, .45), (.30, .7)][k], [(.55, .24), (.40, .38), (.60, .20)][k], (1, 0))       # the wetter the less of it is left
    spit = env(cut(MUD % 7, .02, .21, near(r, .32), lo=1500, hi=7000)[:n], (0, 1), (1, 0)); drip = np.zeros(int(1.1 * SR)); drops(r, drip, .15, d, 7, 700, 1900, .3)
    grate = mix(.4, (0, anvil(r, .62, .10, lo=250, hi=5000, hard=2), 0), (0, thud(170, 75, .16, 35, 24), -4), *[(t, anvil(r, r.uniform(.7, .95), .04, lo=400, hi=5000, hard=1), -7 - 30 * t) for t in uneven(r, 4, .05, .26, .5)])
    return mix(1.15, (0, wet, 1), (.005, spit, -7), (0, grate, -3), (0, drip, -13))


@sound("scale_tips", 3, db=-18, vol=0, voices=1, pitch=.03, when="the Weigh House: a big scale changes sides", room_=(.16, .4), over=.88)
def _(r, k):
    q = (1.0, .92, 1.07)[k]; at = uneven(r, (7, 8, 6)[k], .10, (.40, .44, .36)[k], .45, .88); tight = at[-1] + .05
    beam = mix(.6, (0, dead(cut(CHIME % "D3_ff_rr1", 0, 1.2, .92 * q, lo=130, hi=2600), .26), -2), (0, metal(r, 330 * q, .22, .75), 0), (0, anvil(r, .5 * q, .10, lo=180, hi=5000), 0), (0, plank(r, 140, .08), -4))
    knife = env(iron_groan(r, .22, 640 * q, 9, .05), (0, 1), (1, .2))
    taut = mix(.2, (0, anvil(r, .60 * q, .07, lo=220, hi=4500, hard=2), 0), (0, dead(cut(PIZZ % "C5_f_RR1", 0, .3, .32 * q), .09), -3), (.045, link(r, .8 * q), -7))
    return mix(.88, (0, beam, 2), (.03, knife, -9), *[(t, link(r, r.uniform(.8, 1.1) * q), -4 - 5 * t) for t in at], (tight, taut, -5))


@sound("weight_falls", 2, db=-13.5, vol=0, voices=1, pitch=.0, when="the Weigh House: a counterweight comes down, heard in the whole house, and far off a chain goes slack", room_=(.24, .8), over=2.40)
def _(r, k):
    """A brass lump as big as a coffin. The deep part is for whoever has a real loudspeaker; the brass and the boards between 200 and 2000 Hz are for all the others."""
    q = (1.0, .93)[k]; rock = ((.23, .39, .50), (.27, .43, .53))[k]
    lump = lambda s, t: mix(1.2, (0, dead(cut(CHIME % "C3_f_rr1", 0, 1.4, .62 * q * s, lo=120, hi=2400), .62 * t), 0), (0, dead(cut(CHIME % "D3_ff_rr1", 0, 1.4, .79 * q * s, lo=120, hi=2400), .45 * t), -3), (0, anvil(r, .27 * q * s, .50 * t, lo=120, hi=3200), 1), (0, metal(r, 205 * q * s, .55 * t, .7), -1))
    floor = mix(.7, (0, board(r, 82, .24, .9), 1), (.012, board(r, 118, .16, .8), -2), (.031, snap(r, .6, .06), -6), (0, skin(r, .5, .3, hi=700), 1))
    deep = mix(1.2, (0, dead(cut(DRUM % "hit_ff", 0, 1.6, .85 * q, hi=420), .85), 0), (0, thud(105, 39, .55, 22, 8), 1))
    n = (9, 8)[k]; at = uneven(r, n, .92, (2.18, 2.12)[k], .40, 1.10); far = np.zeros(int(2.4 * SR))                      # link by link, slower and slower
    for i, t in enumerate(at): put(far, lowpass(link(r, r.uniform(.66, .90) * (1 - .012 * i), .07), 3600 - 150 * i, 1), t, db(-1.1 * i + r.uniform(-2, 1)))
    far = far + .22 * signal.fftconvolve(far, room(r, .7, 2100, .02))[:len(far)]
    return mix(2.4, (0, deep, 0), (0, floor, 1), (0, lump(1, 1), 2), (rock[0], lump(1.07, .45), -9), (rock[0], skin(r, .6, .14, hi=800), -8), (rock[1], lump(1.10, .3), -14), (rock[2], lump(1.12, .2), -18), (.05, crumbs(r, .7, 40, 500, 3200), -15), (0, far, -8))


@sound("sack_falls", 3, db=-18, vol=0, voices=2, pitch=.05, when="the Weigh House: a sack comes off its rope", room_=(.10, .25), over=.68)
def _(r, k):
    q = (1.0, .9, 1.1)[k]; land = (.135, .16, .12)[k]
    rope = mix(.14, (0, dead(cut(PIZZ % ("C5_f_RR1", "G5_f_RR2", "E5_f_RR2")[k], 0, .3, .42 * q), .06), 0), (0, fray(r, .05, 7, .6), 0), (0, snap(r, 1.35, .02), -4))
    lands = mix(.42, (0, skin(r, .80 * q, .15, hi=850), 1), (0, thud(140 * q, 60, .16, 36, 22), 0), (.004, straw(r, .36, 95), 0), (.05, fold(r, .2, 620), -7))
    return mix(.66, (0, rope, 1), (.03, env(air(r, land, [(0, 900), (1, 500)], .5, (0, 1), (1, 1)), (0, 1), (1, .3)), -14), (land, lands, 1), (land + .10, crumbs(r, .3, 40, 2500, 7500, .9), -10))


@sound("barrel_rolls", 3, db=-17.5, vol=0, voices=2, pitch=.04, when="the Weigh House: a barrel is struck off the rack", room_=(.12, .35), over=1.10)
def _(r, k):
    q = (1.0, .9, 1.08)[k]; n = (9, 8, 10)[k]; at = uneven(r, n, .13, (.95, .98, .92)[k], .34, (1.10, 1.13, 1.07)[k])
    cask = lambda x, s=1.0: mode_filter(np.pad(x, (0, int(.12 * SR))), np.array([148, 262, 415, 640, 980]) * q * s, [.085, .075, .05, .035, .02], [1, 1, .8, .5, .3], .3)
    knock = mix(.3, (0, cask(tock(r, "C4", .8, .05)), 0), (0, skin(r, .95 * q, .12), 1), (0, small(r, 720 * q, .07, .7), -6), (0, tock(r, "G3", .9, .05), -1))
    stave = lambda i: cask(mix(.08, (0, tock(r, ("G3", "C4")[i % 2], r.uniform(.75, 1.0), .03), 0), (0, plank(r, r.uniform(120, 165), .04, .5), -2)), r.uniform(.95, 1.06))
    m = int(.92 * SR); hum_ = cask(band(white(r, .92), 110, 900, 1) * np.clip(.35 + .9 * slow_noise(r, m, 11), 0, 2.5))[:m]; y = np.zeros(int(1.05 * SR))
    for i, t in enumerate(at): put(y, lowpass(stave(i), 3600 - 260 * i, 1), t, db(-1.35 * i + r.uniform(-2.5, .5)))
    return mix(1.05, (0, knock, 2), (0, y, 0), (.08, env(hum_, (0, 1), (.5, .55), (1, 0)), -9), (at[2], small(r, 610 * q, .05), -16))


@sound("seesaw_flings", 2, db=-17, vol=0, voices=1, pitch=.03, when="the Weigh House: the plank of the seesaw throws him over the counter", room_=(.12, .3), over=.90)
def _(r, k):
    slap = mix(.4, (0, board(r, (104, 121)[k], .15, 1), 0), (0, tock(r, "G3", (.8, .92)[k], .08), 1), (0, dead(cut(STICK % ("sidestick_Main_vl2", 1 + k), 0, .4, .62), .09), -1), (.045, plank(r, (170, 150)[k], .10, .7), -5))
    d = .66; n = int(d * SR); u = np.linspace(0, 1, n); beat = np.clip(.25 + sway(15 - 7 * u, n, r), .03, 2)
    coat = tf_noise(r, d, lambda t, f: bump(f, 1150 - 700 * t / d, .6) + .3 * bump(f, 3000 - 1500 * t / d, .4))[:n] * beat
    return mix(.85, (0, slap, 3), (.04, env(coat, (0, .7), (.12, 1), (.5, .45), (1, 0)), -3), (.03, env(air(r, .4, [(0, 1700), (1, 480)], .45, (0, 1), (1, 1)), (0, 1), (1, 0)), -8), ((.17, .14)[k], board(r, 185, .05), -13))


@sound("weigh_slip", 1, db=-19, vol=0, voices=1, pitch=.0, when="the Weigh House: on the way out the scale prints a slip", room_=(.10, .3), over=1.60)
def _(r, k):
    """Two cogs nobody has oiled since 1851: they start, they think about it, they get there. Then the stamp, and the paper."""
    big = lambda i: mix(.12, (0, click(r, i, .52), 0), (0, tock(r, "G4", .8, .03), -3), (0, anvil(r, .7, .03, lo=350, hi=5000, hard=1), -5)); little = lambda i: mix(.08, (0, click(r, i + 1, 1.05), 0), (0, small(r, 1500, .03, .6), -8))
    one, two = [0, .115, .20, .345, .70, .775], [.055, .165, .27, .49, .735]
    stamp = mix(.25, (0, skin(r, 1.0, .08, hi=1600), 1), (0, tock(r, "C4", .75, .05), 0), (0, anvil(r, .55, .06, lo=200, hi=4500, hard=2), -2), (.075, click(r, 2, .6), -8))
    n = int(.24 * SR); rip = env(band(white(r, .24), 1300, 7500, 1) * np.clip(.2 + 1.3 * slow_noise(r, n, 130), 0, 4), (0, 1), (.5, .7), (.9, .5), (1, 0)); feed = env(band(white(r, .10), 1800, 6000, 1) * np.clip(1 + slow_noise(r, int(.10 * SR), 90), 0, 3), (0, 1), (1, .2))
    return mix(1.55, *[(t, big(i), (2, -1, 0, -2, 1, -2)[i]) for i, t in enumerate(one)], *[(t, little(i), (-4, -6, -4, -7, -5)[i]) for i, t in enumerate(two)], (.50, creak(r, .17, [14, 30, 11], 1.0), -7), (.88, stamp, 1), (1.02, feed, -10), (1.15, rip, -4), (1.17, fray(r, .16, 15, .5), -11))


# ---------- Dampley Hall
@sound("rope_pulled", 3, db=-21, vol=0, voices=1, pitch=.03, when="Dampley Hall: he strikes a bell rope", room_=(.12, .3), over=.60)
def _(r, k):
    q = (1.0, 1.12, .9)[k]; at = uneven(r, 5, .10, (.42, .40, .44)[k], .4, 1.0)
    cord = mix(.2, (0, dead(cut(PIZZ % ("C5_f_RR1", "E5_f_RR2", "G5_f_RR1")[k], 0, .3, .40 * q), .07), 0), (0, skin(r, 1.2 * q, .06, hi=1100, soft=True), 0), (0, fray(r, .07, 6, .8), -4), (.02, fold(r, .10, 1300), -6))
    m = int(.36 * SR); run = env(hum(glide(r, m, [(0, 1450 * q), (1, 2350 * q)], .02, .02), 1.3, r) + .8 * band(white(r, .36), 1500, 5000, 1), (0, 1), (.4, .5), (1, 0))          # the wire runs off through its eyelets, away from him
    return mix(.55, (0, cord, 2), (.06, run, -13), *[(t, lowpass(link(r, 1.5 * q * (1 + .05 * i), .016), 6500 - 800 * i, 1), -5 - 2.6 * i) for i, t in enumerate(at)])


BELLS = [dict(f=640, t=.55, crack=.45, body=.35, hard=.45, tube="E4_ff_rr2", bars=(1, 1.19, 1.47, 1.98, 2.60, 3.4), at=(0, .29, .475), loud=(0, -2, -7)),               # 1 the kitchen: low, dull, takes its time, three slow strokes
         dict(f=960, t=.40, crack=1.0, body=.30, hard=.80, tube="E4_ff_rr2", bars=(1, 1.31, 1.72, 2.24, 3.05, 4.3), at=(0, .07, .23, .285, .545, .60), loud=(0, -3, -2, -5, -4, -9)),        # 2 the split one: three shakes, more rattle than bell
         dict(f=1480, t=.55, crack=.25, body=.10, hard=.60, tube="E4_ff_rr2", bars=(1, 1.005, 2.02, 2.71, 3.9, 5.2), at=(0, .165, .245), loud=(0, -6, -2)),                                # 3 the drawing room: the thinnest and the clearest, one and a half shakes
         dict(f=2330, t=.17, crack=.60, body=.0, hard=1.0, tube="E4_ff_rr2", bars=(1, 1.27, 1.61, 1.93, 2.5, 3.1), at=(0, .040, .073, .120, .152, .30, .338, .392), loud=(0, -2, -4, -2, -6, -3, -5, -9))]      # 4 the nursery: a tin thing, all rattle, over before one has turned round


@sound("bell_calls", 4, db=-18.5, vol=0, voices=2, pitch=.008, when="Dampley Hall: the bell over a door rings; take 1 to 4 are four different bells, low to high", room_=(.10, .3), over=1.05)
def _(r, k):
    b = BELLS[k]; spring = lambda: mix(.07, (0, small(r, (420, 560, 760, 980)[k], .035, .6), 0), (0, click(r, r.integers(4), 1.2), -4))
    held = b["at"][-1] + .16 + .10 * (k in (0, 2))                                                    # a hand on it in the end, or rather: the spring stops
    y = mix(1.05, *[(t, struck_bell(r, b["f"] * r.uniform(.996, 1.004), b["t"], b["crack"], b["body"], b["hard"], b["tube"], b["bars"]), g) for t, g in zip(b["at"], b["loud"])])
    y *= np.where(tt(1.05)[:len(y)] < held, 1, np.exp(-np.maximum(0, tt(1.05)[:len(y)] - held) / .09))
    return mix(1.05, (0, y, 0), (.0, spring(), -9), *[(t + r.uniform(.02, .05), spring(), -13) for t in b["at"][1::2]])


@sound("coat_gets_up", 3, db=-22.5, vol=0, voices=3, pitch=.05, when="Dampley Hall: a servant comes off his hook", room_=(.12, .3), over=.80)
def _(r, k):
    q = (1.0, .92, 1.1)[k]; tug = (.44, .50, .40)[k]
    tugged = mix(.22, (0, fold(r, .07, 2100 * q, .2, 80), 0), (0, skin(r, 1.5, .03, lo=200, hi=1500, soft=True), -5), (.055, fold(r, .11, 1200), -7))                    # a sleeve is pulled straight
    return mix(.76, (0, hanger(r, q, 2), 1), (.05, fold(r, .26, 950 * q), 0), (.19, fold(r, .24, 640 * q), -1), (.09, skin(r, .9, .12, hi=600, soft=True), -6), (tug, tugged, -2))


@sound("coat_hangs_up", 3, db=-22.5, vol=0, voices=3, pitch=.05, when="Dampley Hall: and he goes back onto it", room_=(.12, .3), over=.80)
def _(r, k):
    q = (1.0, 1.08, .9)[k]; hook = (.30, .27, .34)[k]
    return mix(.78, (0, fold(r, .09, 1500 * q, .3, 70), 1), (.01, skin(r, 1.0 * q, .09, hi=800, soft=True), 0), (.07, fold(r, .24, 1000 * q), -1), (hook, hanger(r, .86 * q, 3), -2), (hook + .06, fold(r, .26, 520 * q), -4))


@sound("staff_door_opens", 2, db=-20, vol=0, voices=2, pitch=.03, when="Dampley Hall: a door opens for the staff", room_=(.16, .4), over=1.0)
def _(r, k):
    d = (.66, .58)[k]; q = (1.0, 1.14)[k]
    tired = env(mix(d, (0, creak(r, d, ([26, 38, 15, 21, 8], [32, 19, 34, 12, 7])[k], 1.25 / q), 0), (0, groan(r, (1.5, .9)[k], d, (3.0 * q, 2.1 * q), 230, 2200), -2)), (0, 1), (.3, .8), (.7, .45), (1, .1))
    return mix(.96, (0, latch(r, q), 3), (.015, board(r, 165 * q, .06, .5), -2), (.08, tired, 0), (d + .12, skin(r, .9, .08, hi=600, soft=True), -11))


@sound("staff_door_shuts", 2, db=-19, vol=0, voices=2, pitch=.03, when="Dampley Hall: and shuts behind them", room_=(.16, .4), over=.68)
def _(r, k):
    q = (1.0, 1.1)[k]
    panel = mode_filter(np.pad(mix(.1, (0, tock(r, "G3", 1.05 * q, .05), 0), (0, plank(r, 190 * q, .06, .7), 0)), (0, int(.3 * SR))), np.array([172, 268, 395, 610, 905]) * q, [.16, .14, .11, .08, .05], [1, 1, .9, .6, .4], .3)
    return mix(.62, (0, panel, 2), (0, skin(r, .82 * q, .10, lo=130, hi=1100), -3), ((.085, .105)[k], latch(r, .9 * q), 0), ((.20, .235)[k], small(r, 640 * q, .07, .75), -8), ((.23, .27)[k], tock(r, "G4", .8 * q, .03), -9))


@sound("door_refuses", 3, db=-22, vol=0, voices=1, pitch=.05, when="Dampley Hall: he tries the knob himself, and nothing happens", room_=(.10, .3), over=.50)
def _(r, k):
    q = (1.0, 1.1, .92)[k]; back = (.155, .185, .13)[k]
    knob = lambda s, g: mix(.12, (0, anvil(r, 1.0 * q * s, .03, lo=400, hi=6000, hard=2), 0), (0, click(r, r.integers(4), .9 * s), 0), (.012, small(r, 980 * q * s, .035, .6), -5))
    return mix(.4, (0, knob(1, 0), 1), (.02, iron_groan(r, back - .03, 760 * q, 6, .03), -7), (back, knob(.82, 0), -2), (back + (.07, .055, .085)[k], knob(.9, 0), -8), (back + .02, skin(r, 1.15 * q, .06, hi=900, soft=True), -5))


@sound("night_cord", 1, db=-17, vol=0, voices=1, pitch=.0, when="Dampley Hall: he strikes the red cord, and a whole wing is sent to bed", room_=(.20, .7), over=2.80)
def _(r, k):
    """One soft low bell with a cloth over it. Then nine of them hang themselves up, further and further away."""
    d = 2.3; n = int(d * SR); q = tt(d)[:n]
    tube = lambda s, sp, hi: cut(CHIME % s, 0, 2.6, sp, lo=110, hi=hi)[:n]
    ring = tube("C3_pp_rr2", .84, 1500) / 1; low = tube("D3_pp_rr3", .53, 900); ring = ring / np.std(ring[:9000]) + .8 * low / np.std(low[:9000])
    ring = lowpass(ring * np.exp(-6.91 * q / 2.6) * (1 - .22 * np.clip(sway(3.1, n, r), 0, 1)), 1300, 1); ring = fades(ring, .006, .5)
    felt = mix(.3, (0, skin(r, .75, .12, hi=700, soft=True), 0), (0, fold(r, .16, 700), -4))
    at = np.array([.80, .95, 1.04, 1.26, 1.40, 1.64, 1.78, 2.08, 2.40]) + r.uniform(-.012, .012, 9); away = np.zeros(int(2.8 * SR)); steps = room(r, .6, 2300, .012)
    for i, t in enumerate(at):
        x = lowpass(hanger(r, r.uniform(.80, 1.0), 1 + i % 2), 6500 * .82 ** i, 1); x = np.pad(x, (0, int(.35 * SR))); wet = signal.fftconvolve(x, steps)[:len(x)]; x = x / loudest_peak(x); wet = wet / loudest_peak(wet)
        put(away, (1 - .085 * i) * x + (.08 + .07 * i) * wet, t, db(-1.75 * i + r.uniform(-1, 1)))
    return mix(2.8, (0, ring, 2), (0, felt, -3), (.03, dead(cut(PIZZ % "C5_f_RR1", 0, .4, .3), .10), -9), (0, away, -6))


def loudest_peak(x): return np.abs(x).max() + 1e-9


@sound("lord_rings", 3, db=-17, vol=0, voices=1, pitch=.02, when="Dampley Hall: his lordship rings, and nobody comes", room_=(.18, .45), over=1.30)
def _(r, k):
    """A hand bell, impatient: to and fro, faster than it can swing, then he remembers his arm."""
    at = [(0, .115, .205, .335, .415, .55, .625, .80), (0, .10, .23, .31, .50, .575, .70, .765, .90), (0, .135, .215, .30, .455, .53, .72)][k]; f = 448
    cup = lambda i: mix(.62, (0, struck_bell(r, f * (1, 1.012)[i % 2], .62, .75, .9, .9, "C4_ff_rr2", (1, 1.26, 1.58, 2.11, 2.93, 4.05)), 0), (0, anvil(r, .72, .05, lo=300, hi=5500, hard=2), -7), (0, tock(r, "G4", .8, .02), -10))
    y = mix(1.28, *[(t, cup(i), (0, -3, -1, -4, -1.5, -4, -4, -7, -9)[i]) for i, t in enumerate(at)]); t = tt(1.28)[:len(y)]; end = at[-1] + .12
    return mix(1.28, (0, y * np.where(t < end, 1, np.exp(-np.maximum(0, t - end) / .07)), 0), (0, fold(r, .16, 1100), -12), (.4, fold(r, .2, 900), -14))


def rings(r, at, f, loud, q=1.0):
    """Curtain rings on a brass rail, one knocks the next."""
    one = lambda i: mix(.10, (0, small(r, r.uniform(.9, 1.12) * f * q, .055, .75), 0), (0, anvil(r, r.uniform(1.1, 1.5) * q, .03, lo=700, hard=2), -4)); return [(t, one(i), g) for i, (t, g) in enumerate(zip(at, loud))]


@sound("curtains_open", 2, db=-21, vol=0, voices=1, pitch=.03, when="Dampley Hall: his lordship takes him for the tea", room_=(.14, .35), over=.70)
def _(r, k):
    n = (9, 8)[k]; at = uneven(r, n, 0, (.47, .43)[k], .45, 1.13); d = .5; m = int(d * SR)
    rail = env(tf_noise(r, d, lambda t, f: bump(f, 2300 + 900 * t / d, .35))[:m] * np.clip(1 + slow_noise(r, m, 60), 0, 3), (0, 1), (.6, .5), (1, 0))
    return mix(.66, *rings(r, at, 1850, np.linspace(1, -8, n) + r.uniform(-2, 1, n)), (0, rail, -7), (0, fold(r, .30, 1250, -.1), -2), (.2, fold(r, .26, 1000), -6))


@sound("curtains_shut", 2, db=-20, vol=0, voices=1, pitch=.03, when="Dampley Hall: and he does not any more", room_=(.14, .35), over=.60)
def _(r, k):
    n = (7, 8)[k]; at = uneven(r, n, 0, (.20, .235)[k], .38, .92); end = at[-1] + .035
    slap = mix(.25, (0, skin(r, 1.05, .09, hi=1000), 0), (0, fold(r, .10, 800), 1), (.0, tock(r, "C4", 1.0, .035), -3), (.05, small(r, 1300, .05), -10))
    return mix(.52, *rings(r, at, 1350, np.linspace(1, -4, n) + r.uniform(-2, 1, n), .9), (0, fold(r, .24, 1500, .5, 60), 1), (end, slap, -1))


@sound("out_with_rubbish", 1, db=-17.5, vol=0, voices=1, pitch=.0, when="Dampley Hall: a servant carries him out with the rubbish and drops him", room_=(.14, .4), over=2.0)
def _(r, k):
    def drag(d, c): n = int(d * SR); return env(tf_noise(r, d, lambda t, f: bump(f, c - .3 * c * t / d, .6) + .3 * bump(f, 2.8 * c, .4))[:n] * np.clip(.3 + 1.1 * slow_noise(r, n, 26), 0, 3), (0, .8), (.12, 1), (.7, .5), (1, 0))
    tin = lambda f, t: mix(.4, (0, sheet(r, f, t, .7, .5), 0), (0, small(r, 1.6 * f, .6 * t, .8), -4), (0, anvil(r, f / 900, .05, lo=300, hard=2), -5))
    lands = 1.17; at = lands + np.array([0, .055, .13, .255, .335, .50, .60]); fs = (430, 760, 1010, 640, 1250, 890, 1400); g = (1, -1, -4, -5, -8, -12, -15)
    return mix(1.98, (0, skin(r, .85, .12, hi=900), 1), (0, fold(r, .12, 1300), 0), (.05, drag(.33, 900), 0), (.43, drag(.30, 760), -2), (.41, skin(r, 1.1, .07, hi=700, soft=True), -5),
               (.78, tin(560, .20), -4), (.83, iron_groan(r, .16, 700, 7, .04), -9), (.98, env(air(r, .2, [(0, 1200), (1, 600)], .5, (0, 1), (1, 1)), (0, 1), (1, .2)), -13), (lands, thud(150, 65, .14, 36, 24), -2), *[(t, tin(f, .22 - .015 * i), b) for i, (t, f, b) in enumerate(zip(at, fs, g))])


NAMES = [n for n, e in BOOK.items() if e["fn"] and e["fn"].__module__ == __name__]


def bells(e):
    """Four names, not four takes: the game picks takes by chance, and a bell says which door. Heard from twice as far, or the last door of the hall is silent."""
    colour = ("red", "blue", "yellow", "green")
    return [(f"bell_calls_{k + 1}", e | dict(takes=[f], carries=2.0, when=f"Dampley Hall: the bell over the {colour[k]} door rings; 1 is the lowest, 4 the highest")) for k, f in enumerate(e["takes"])]


def entries():
    """Their lines for sounds.json. Loudness as in make_sfx.py: a short click was not squashed to full loudness, the game turns it up a little."""
    J = {}
    for n in NAMES:
        e = BOOK[n]; fs = [next(f for x in (".ogg", ".wav") if os.path.exists(os.path.join(OUT, f := f"{n}_{k + 1}{x}"))) for k in range(e["takes"])]
        xs = [load(os.path.join(OUT, f))[0] for f in fs]; short = np.mean([e["db"] - loudest(x) for x in xs]); peak = max(20 * np.log10(np.abs(x).max()) for x in xs)
        vol = round(float(e["vol"] + max(0, min(short, 1 - peak - e["vol"]))), 1) if short > 1 else e["vol"]
        J[n] = dict(group="houses", takes=fs, volume_db=vol, pitch=[round(1 - e["pitch"], 3), round(1 + e["pitch"], 3)], max_at_once=e["voices"], loop=False, seconds=round(max(len(x) for x in xs) / SR, 2), when=e["when"])
    J = {m: v for n, e in J.items() for m, v in (bells(e) if n == "bell_calls" else [(n, e)])}
    json.dump(J, open(os.path.join(OUT, "entries_houses.json"), "w", encoding="utf8", newline="\n"), indent="\t", ensure_ascii=False); return J


if __name__ == "__main__":
    import sys
    names = [n for n in NAMES if n in sys.argv[1:] or len(sys.argv) < 2]; build(names)
    if len(sys.argv) < 2 or "json" in sys.argv: entries()
    print(len(names), "sounds")
