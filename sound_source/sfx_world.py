"""Things, places, traps and the three worlds' own hazards."""
from sfx_core import *
import bones as B


def chimes(r, notes, gap=.09, ring=1.2, g0=0):
    return roll(r, notes, gap, ring, 0.0, g0)


@sound("seal_stone", 1, voices=1, when="a wax seal is set into the boss gate, or the third seal opens it (with gate_open)", room_=(.3, .7))
def _(r, k):
    return mix(1.7, (0, grind(r, .75, 260, (15, 26), 1.8), 0), (.76, stone(r, 210, .12), 3), (.76, thud(115, 55, .3, 28, 15), 2), (.95, bell(r, hz("G4"), .9, .1), -8), (.8, crumbs(r, .4, 24, 900, 4000), -9))


@sound("gate_open", 1, voices=1, when="_shut(index, false): iron gates and gates of the court swing open", room_=(.3, .7))
def _(r, k):
    d = 1.05; n = int(d * SR)
    f = 340 * (1 + .55 * np.linspace(0, 1, n) ** 1.5) * (1 + .03 * slow_noise(r, n, 9))
    sq = env(mode_filter(harmonics(f, lambda q: 1 / q ** .7), [900, 1700, 3000], [.012, .008, .005], [1, .9, .5], .05) * np.clip(.5 + .9 * slow_noise(r, n, 17), 0, 2), (0, 0), (.1, 1), (.8, .7), (1, 0))
    return mix(1.9, (0, metal(r, 420, .25), -3), (.08, sq, 0), (.05, grind(r, 1.0, 200, (10, 18), 1.7), -6), (1.12, metal(r, 330, .6, .8), 1), (1.12, thud(120, 60, .2, 30, 20), 0))


@sound("gate_shut", 1, voices=1, when="_shut(index, true): the iron gates slam behind you", room_=(.32, .8))
def _(r, k):
    return mix(1.6, (0, ticks(r, .3, rush_of(18, 40, .22), 900, 1500, .03), -4), (.24, metal(r, 290, .8, .85), 1), (.24, metal(r, 437, .6, .85), -1), (.24, thud(130, 50, .4, 26, 12), 3), (.33, metal(r, 505, .3), -6), (.5, ticks(r, .3, [0, .08], 1500, 2200, .03), -10))


@sound("pot_break", 3, vol=-3, pitch=.07, voices=3, when="smash_pot()")
def _(r, k):
    y = mix(.8, (0, stone(r, 620 + 70 * k, .05), 0), (0, plank(r, 240, .05), -2), (0, air(r, .12, [(0, 3500), (1, 1800)], .7, (0, 1), (1, 0)), -4))
    return y + mix(.8, *[(.02 + .5 * u ** 1.6, stone(r, r.uniform(1300, 3000), .03), -5 - 9 * u) for u in np.sort(r.random(13))])


@sound("chest_open", 1, voices=1, when="a chest is opened")
def _(r, k):
    return mix(1.1, (0, metal(r, 1250, .08), -2), (.05, metal(r, 960, .09), -3), (.13, creak(r, .5, [16, 30, 52], .9), 0), (.62, plank(r, 175, .12), 0), (.6, air(r, .35, [(0, 900), (1, 1800)], .7), -11))


@sound("relic_taken", 1, voices=1, when="take_relic(): a relic is yours", room_=(.35, .8))
def _(r, k):
    return mix(1.9, (0, plank(r, 330, .05), -6), (0, air(r, .3, [(0, 700), (1, 2600)], .5), -8), *[(t + .06, x, g) for t, x, g in chimes(r, ("G4", "D5", "F5", "Bb5"), .10)], (.38, B.rib(r, .5, 3), -12))


@sound("relic_cursed", 1, voices=1, when="take_relic() of one of the CURSED", room_=(.4, .9))
def _(r, k):
    low = throat(r, .9, [(0, 95), (1, 62)], ["oo", "mm"], 1.6, .3, .7, 13)
    return mix(2.0, *[(t + .04, x, g) for t, x, g in chimes(r, ("G4", "Db5", "C5", "Gb4"), .15)], (.1, low, -4), (.5, B.teeth(r, .6), -9))


@sound("relic_bound", 1, voices=1, when="use() on a relic that is still held (is_bound)")
def _(r, k):
    return mix(.8, (0, creak(r, .3, [40, 70, 50], .7), 0), (.12, metal(r, 1450, .12), -7), (.3, plank(r, 200, .07, .4), -3), (.05, air(r, .25, [(0, 2500), (1, 1600)], .4), -11))


@sound("secret_found", 1, voices=1, when="break_wall(): a cracked wall gives way", room_=(.35, .8))
def _(r, k):
    y = mix(2.3, (0, stone(r, 280, .08), 0), (0, thud(125, 52, .4, 24, 12), 1), (.02, crumbs(r, .9, 120, 400, 3600), 0), *[(.08 + .09 * i + r.uniform(0, .04), stone(r, r.uniform(240, 700), .05), -4 - i) for i in range(6)])
    return y + mix(2.3, *[(.75 + t, x, g - 3) for t, x, g in chimes(r, ("D5", "C5", "F5", "G5"), .13, 1.0)])


@sound("coffin_open", 1, voices=1, when="a coffin opens, or the dead rise in the ambush places", room_=(.28, .6))
def _(r, k):
    return mix(1.6, (0, creak(r, .85, [9, 15, 24, 40], 1.6), 0), (.86, plank(r, 90, .28, .6), 2), (.86, plank(r, 142, .18, .7), 0), (.94, plank(r, 100, .14, .4), -8), (.5, air(r, .6, [(0, 400), (1, 900)], .7), -9))


@sound("dungeon_start", 1, voices=1, when="a mini dungeon begins: the grave shuts, the cradles rock, the guns wake", room_=(.4, 1.0))
def _(r, k):
    return mix(2.0, (0, B.skull(r, 1), 3), (.30, B.skull(r, .8), 1), (.60, B.skull(r, 1), 4), (.6, bell(r, hz("Db4"), 1.2, .1), -3), (.6, bell(r, hz("G3"), 1.2, .1), -2), (.45, B.teeth(r, .7), -9))


@sound("dungeon_clear", 1, voices=1, when="a mini dungeon is finished (place.state becomes done or up)", room_=(.4, .9))
def _(r, k):
    from music_b2 import string, pulled                      # the banjo from the tune says well done
    pl = lambda n, d=.8: (lambda f: fades(string(r, f, d, .8, .02, pulled(r, f, .13, 7000, .4, 4)), .0006, .08))(hz(n))
    return mix(2.0, (0, pl("G3"), 0), (.14, pl("Bb3"), 0), (.28, pl("C4"), 0), (.42, pl("D4"), 1), (.62, pl("G3", 1.1), 0), (.635, pl("D4", 1.1), 0), (.65, pl("G4", 1.1), 1), (.62, B.skull(r, .8), 0), (.62, bell(r, hz("G5"), 1.0), -8), (.42, B.rib(r, .8, 2), -6))


@sound("geyser_hiss", 1, db=-20, voices=3, fit=.5, when="geyser_state() becomes warn, 0.5 s before it bursts")
def _(r, k):
    y = env(air(r, .5, [(0, 2200), (1, 5200)], .5, (0, 1), (1, 1)), (0, .05), (.9, 1), (1, .2))
    return y + mix(.5, *[(.04 + .06 * i, bubble(r, 260 + 45 * i, .07, .8), -6 + i) for i in range(7)]) * .5


@sound("geyser_burst", 2, vol=-3, voices=3, fit=.7, when="geyser_state() becomes on, for 0.7 s")
def _(r, k):
    d = .68
    jet = env(tf_noise(r, d, lambda t, f: 1 / (1 + (f / 2600) ** 1.6) * (f > 180)) * np.clip(1 + .4 * slow_noise(r, int(d * SR), 30), 0, 3), (0, 1), (.15, .8), (.75, .5), (1, 0))
    y = mix(.95, (0, thud(170, 62, .3, 24, 14), 1), (0, jet, 0)); drops(r, y, .3, .85, 14, 500, 1700, .08 * np.abs(y).max()); return y


@sound("tripwire_bells", 1, voices=2, when="_run_wires(): you walk into a wire; its bells call vermin", room_=(.3, .7))
def _(r, k):
    ts = np.sort(r.uniform(0, .75, 15)) ** 1.15
    return mix(1.6, (0, strike(r, [220, 446, 690, 1120], [.2, .12, .08, .05], [1, .8, .6, .4], 1, .9, .3), -1), *[(.03 + t, bell(r, r.choice([1870, 2110, 2490, 2790]) * r.uniform(.99, 1.01), .45, .3), -2 - 9 * t) for t in ts])


@sound("wire_cut", 1, vol=-5, when="swing_at(): the shovel snaps a wire")
def _(r, k):
    return mix(.5, (0, strike(r, [310, 633, 985, 1420, 2080], [.16, .11, .08, .05, .03], [1, .9, .7, .6, .4], 1, 1, .25), 0), (.01, whoosh(r, .16, 1500, 4000, .2), -7), (.05, bell(r, 2300, .25), -9))


@sound("cocoon_fuse", 1, vol=-3, voices=3, fit=.55, when="a cocoon is hit and will burst in 0.55 s")
def _(r, k):
    return mix(.65, (0, squelch(r, .1, 700, 400), -3), *[(.05 + .48 * (1 - .8 ** i) / (1 - .8 ** 9), plank(r, 200 + 26 * i, .04, .5), -4 + .5 * i) for i in range(9)], (.05, env(creak(r, .48, [30, 60, 120], .6), (0, .2), (1, 1)), -4))


@sound("cocoon_burst", 2, voices=3, when="_pop(): a cocoon bursts")
def _(r, k):
    return mix(1.0, (0, splat(r, 1.3), 1), (0, thud(180, 62, .35, 24, 14), 0), (0, env(band(white(r, .1), 700, 6000), (0, 1), (.2, .4), (1, 0)), -1), (.05, air(r, .5, [(0, 2600), (1, 1400)], .5), -8), (.15, ticks(r, .5, np.sort(r.uniform(0, .45, 9)), 1500, 3000, .02), -9))


@sound("cocoon_hatch", 2, vol=-4, voices=3, when="a cradle hatches")
def _(r, k):
    return mix(.8, (0, air(r, .35, [(0, 900), (1, 2800)], .45, (0, 0), (.8, 1), (1, 0)), -2), (.1, creak(r, .3, [50, 100, 160], .6), -2), (.38, squelch(r, .14, 1100, 500), 0), (.45, ticks(r, .25, rush_of(18, 40, .2), 2300, 5000, .012), -4))


@sound("cradles_rock", 1, voices=1, when="_rock_cradles(), and the Widow's cradles: they begin to rock", room_=(.35, .8))
def _(r, k):
    y = mix(2.0, *[(.42 * i, creak(r, .34, [18, 34, 20] if i % 2 else [30, 18, 12], 1.0), -2 * (i == 3)) for i in range(4)], *[(.42 * i + .34, plank(r, 160 + 20 * (i % 2), .07, .3), -6) for i in range(4)])
    return y + mix(2.0, *[(.1 + .42 * i, bell(r, hz(n), .8, .15), -11) for i, n in enumerate(("Bb5", "G5", "Db6", "G5"))])


@sound("eye_warn", 1, voices=1, fit=1.0, when="eye_state() becomes warn: the lids open for a second")
def _(r, k):
    return mix(1.1, (0, grind(r, .95, 230, (9, 16), 2.0), -3), (.1, env(squelch(r, .8, 520, 1500), (0, .3), (1, 1)), 2), (0, air(r, .95, [(0, 180), (1, 420)], .5, (0, 0), (.95, 1), (1, 0)), -4))


@sound("eye_open", 1, voices=1, fit=1.2, when="eye_state() becomes open: it looks for 1.2 s", room_=(.4, .9))
def _(r, k):
    d = 1.15; n = int(d * SR)
    gl = sum(hum(np.full(n, f) * (1 + .006 * slow_noise(r, n, 5)), .7, r) * (1 + .5 * slow_noise(r, n, 7)) for i, f in enumerate((233, 247, 349, 370, 523)))
    return mix(1.3, (0, splat(r, .7), -4), (0, env(gl + .4 * band(r.standard_normal(n), 300, 1500), (0, 0), (.06, 1), (.8, .8), (1, 0)), 0), (.02, B.skull(r, .7), -3))


@sound("lantern_notice", 1, voices=2, fit=.5, when="you stand in a lantern cap's light (lit counts up for 0.5 s)")
def _(r, k):
    moan = throat(r, .48, [(0, 250), (.35, 290), (1, 520)], ["oo", "oo", "eh"], .52, .4, .3, 24, shape=((0, .1), (.85, 1), (1, .2)))      # the cap draws itself up
    glass_ = ticks(r, .48, rush_of(10, 46, .45), 1700, 3900, .018, .8)                                                                     # and its panes begin to shiver
    return mix(.6, (0, moan, 0), (0, env(glass_, (0, .2), (1, 1)), -5), (.02, creak(r, .42, [16, 30, 62], .6), -6), (0, env(fizz(r, .48), (0, .2), (1, 1)), -9))


@sound("lantern_alarm", 1, voices=1, when="a lantern cap raises the alarm: 'Alarm! Move!'")
def _(r, k):
    bar = lambda f: metal(r, f, .5, .8)
    return mix(1.4, *[(.115 * i, bar(760 if i % 2 else 690), 0 - .3 * i) for i in range(8)], (.0, throat(r, .3, [(0, 420), (1, 640)], ["oo", "ah"], .7, .1, .3, kazoo=.8), -4))


@sound("lantern_burst", 1, vol=-3, voices=2, when="the shovel bursts a lantern cap")
def _(r, k):
    return mix(.8, (0, squelch(r, .13, 1200, 500), 0), (0, stone(r, 1900, .04), -1), *[(.02 + .3 * u, stone(r, r.uniform(2600, 4600), .03), -6 - 10 * u) for u in np.sort(r.random(8))], (.03, air(r, .4, [(0, 3000), (1, 900)], .5), -6))


@sound("shell_whistle", 2, vol=-4, pitch=.05, voices=4, fit=1.3, when="lob(): a pumpkin shell is in the air, 1.3 s until it lands")
def _(r, k):
    d = 1.25; n = int(d * SR); u = np.linspace(0, 1, n)
    f = (1750 - 80 * k) * (520 / 1750) ** (u ** 1.25) * (1 + .016 * sway(6, n, r) + .004 * slow_noise(r, n, 30))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = hum(f, .9, r) + .22 * hum(2 * f, 1, r) + .3 * hum(f * 1.012, 1, r)
    hiss = tf_noise(r, d, lambda t, q: bump(q, np.interp(t, np.arange(n) / SR, f), .12))
    return env(tone + 2.0 * hiss / np.std(hiss) * .2, (0, 0), (.15, .25), (.95, 1), (1, .1))


@sound("shell_land", 3, vol=-1, voices=4, when="_land_shell() and other blasts: a pumpkin shell or a turnip bomb bursts on the ground")
def _(r, k):
    return mix(1.0, (0, thud(165 - 12 * k, 52, .4, 20, 12), 1), (0, splat(r, 1.4), 0), (0, plank(r, 230, .06), -1), (0, env(band(white(r, .25), 300, 4500, 1), (0, 1), (.15, .4), (1, 0)), 0), (.1, crumbs(r, .7, 50, 700, 4200), -6))


@sound("shell_batted", 2, vol=1, voices=2, when="_bat_shell(): the shovel sends a shell back. Should feel great")
def _(r, k):
    return mix(.95, (0, metal(r, 700 + 40 * k, .5, .85), 0), (0, plank(r, 250, .10, .9), 0), (0, thud(200, 95, .16, 36, 24), 0), (.03, whoosh(r, .45, 700, 2600, .2), -3), (.03, bell(r, hz("G5"), .5, .2), -9))


@sound("thorn_shot", 2, vol=-5, voices=3, when="a loom stone shoots a thorn (shoot() without an owner)")
def _(r, k):
    return mix(.45, (0, strike(r, [240, 487, 742, 1105, 1610], [.14, .1, .07, .05, .03], [1, .9, .8, .5, .4], 1, .9, .22), 0), (.01, whoosh(r, .18, 1700, 4600, .25), -4))


@sound("thorn_batted", 2, vol=0, voices=2, when="swing_at(): a thorn or spore flies back")
def _(r, k):
    return mix(.6, (0, metal(r, 1180 + 80 * k, .3, .75), 0), (0, plank(r, 420, .05, 1), -1), (.015, whoosh(r, .25, 1500, 4800, .2), -4))


@sound("spore_bounce", 2, db=-22, vol=-4, voices=3, when="_bounce(): a trumpet spore bounces off a wall")
def _(r, k):
    n = int(.12 * SR)
    return mix(.25, (0, fades(hum((260 + 60 * k) * (1 + 1.2 * np.exp(-np.arange(n) / 500)), .8, r) * np.exp(-np.arange(n) / 1500), .002, .02), 0), (0, squelch(r, .06, 900, 600), -6))


@sound("drum_beat", 2, db=-25, pitch=.02, voices=1, when="the drill drum, every 1.7 s in the third world (fmod(time, 1.7) wraps round): the soldiers' beat", room_=(.45, .9))
def _(r, k):
    skin = strike(r, [78, 124, 167, 181, 226], [.34, .22, .16, .14, .1], [1, .6, .5, .35, .3], .6, .15, .6, .1)
    return mix(.9, (0, skin, 0), (0, thud(110, 72, .2, 34, 16), -4), (.004, env(band(white(r, .16), 1200, 4200), (0, .6), (.3, .5), (1, 0)), -8), (0, plank(r, 390, .03, .8), -7))


@sound("flag_raised", 1, voices=1, when="_raise_flag(): your colours are up", room_=(.35, .8))
def _(r, k):
    cloth = env(tf_noise(r, .9, lambda t, f: bump(f, 700, .8)) * np.clip(sway(7.5, int(.9 * SR), r) + .3, 0, 2), (0, .3), (.3, 1), (1, 0))
    h = lambda n, d: reed(r, hz(n), d, .75)
    return mix(1.9, (0, ticks(r, .3, rush_of(14, 20, .25), 1300, 1900, .03), -8), (.25, cloth, -3), (.25, h("D4", .15), -1), (.42, h("G4", .15), -1), (.59, h("Bb4", .15), 0), (.76, h("D5", .6), 1), (.76, B.skull(r, .8), 0))


@sound("key_taken", 1, voices=1, when="the boss's key is yours and the next strata opens", room_=(.4, 1.0))
def _(r, k):
    return mix(2.3, (0, metal(r, 1650, .3, .8), -2), (.07, metal(r, 2050, .25, .8), -4), (.15, metal(r, 1820, .3, .8), -5), *[(.35 + t, x, g + 1) for t, x, g in chimes(r, ("D5", "G5", "Bb5", "D6"), .12, 1.4)], (.95, metal(r, 420, .2), -1), (.95, plank(r, 150, .12), 0), (1.02, metal(r, 560, .2), -4))


@sound("jar_drunk", 1, vol=-2, voices=1, when="you pick up a jar and heal")
def _(r, k):
    return mix(.95, (0, bubble(r, 700, .05, .5), 0), (0, stone(r, 1500, .03), -6), *[(.12 + .11 * i, bubble(r, 300 + 40 * i, .09, .9), 0) for i in range(3)], *roll(r, ("D5", "G5"), .07, 0.7, .48, -3))


@sound("sprout", 1, voices=1, when="_sprout(): a new growth", room_=(.3, .6))
def _(r, k):
    y = mix(1.7, (0, creak(r, .5, [30, 60, 110, 180], .7), -2), (.1, crumbs(r, .5, 40, 1500, 6000), -6), (.5, air(r, .25, [(0, 1200), (1, 3800)], .4), -6), (.5, bubble(r, 330, .1, 1.4), 0))
    return y + mix(1.7, *roll(r, ("G4", "Bb4", "C5", "F5"), .08, 1.0, .55, 0))


@sound("synergy", 1, voices=1, when="_match_synergies(): two things grow together", room_=(.35, .8))
def _(r, k):
    return mix(1.8, *roll(r, ("G4", "D5", "F5", "Bb5"), .07, 1.1, 0, -1), *[(.30 + t, x, g - 2) for t, x, g in chimes(r, ("G5", "D6"), .08)], (.28, B.skull(r, .8), -1), (0, air(r, .4, [(0, 600), (1, 3200)], .5), -9))


@sound("thorns_cleared", 1, vol=-1, voices=1, when="use() on a thorn hedge: it withers and opens")
def _(r, k):
    return mix(1.2, (0, creak(r, .6, [70, 40, 22], .8), 0), (.1, ticks(r, .9, np.sort(r.uniform(0, .8, 26)), 900, 2600, .025), -1), (.2, air(r, .7, [(0, 1800), (1, 600)], .7), -7))


@sound("seed_drift", 1, voices=1, when="the Golden Dandelion: you drift off as a seed", room_=(.45, 1.0))
def _(r, k):
    return mix(2.0, (0, air(r, 1.4, [(0, 700), (.4, 2200), (1, 1200)], .35, (0, 0), (.25, 1), (1, 0)), 0), *[(.15 + .13 * i, bell(r, hz(n), 1.0, .05), -6) for i, n in enumerate(("D6", "Bb5", "G5", "F5", "D5"))])


@sound("resprout", 1, voices=1, when="you reach the soil and resprout", room_=(.3, .6))
def _(r, k):
    return mix(1.6, (0, thud(150, 70, .2, 30, 18), 0), (.02, crumbs(r, .5, 60, 700, 4000), -2), (.15, throat(r, .45, [(0, 90), (.7, 170), (1, 140)], ["mm", "uh", "ah"], 1.05, .4, .3), -1), *[(.45 + .09 * i, bell(r, hz(n), .9, .1), -6) for i, n in enumerate(("G4", "D5", "G5"))])


@sound("truffle_burst", 1, vol=-2, voices=3, when="_burst(): a planted truffle goes off")
def _(r, k):
    return mix(.8, (0, thud(230, 85, .22, 28, 20), 0), (0, splat(r, .8), 0), (0, env(band(white(r, .3), 500, 4000, 1), (0, 1), (.2, .3), (1, 0)), -2))


@sound("stone_silenced", 1, voices=2, when="a loom stone or a horn is stopped, or an iron dummy falls")
def _(r, k):
    n = int(.6 * SR)
    down = env(harmonics(300 * .35 ** np.linspace(0, 1, n), lambda q: 1 / q) * (1 + .5 * sway(np.linspace(20, 4, n), n, r)), (0, 1), (1, 0))
    return mix(1.2, (0, stone(r, 340, .08), 1), (0, metal(r, 640, .25), -3), (.03, down, -4), (.45, thud(110, 55, .25, 28, 16), 1), (.47, crumbs(r, .4, 30, 600, 3200), -5))


@sound("place_found", 1, vol=-5, voices=1, when="_announce(): a landmark or region is entered for the first time", room_=(.45, 1.1))
def _(r, k):
    return mix(1.8, (0, B.thigh(r, .7), -1), (.02, bell(r, hz("G3"), 1.2, .05), -1), (.22, bell(r, hz("D4"), 1.2, .05), -3), (.1, air(r, .7, [(0, 500), (1, 900)], .5), -9))
