"""Menus: wood, paper and seeds. All quieter than the world."""
from sfx_core import *

DRY = (.12, .25)


@sound("menu_move", 2, db=-26, pitch=.05, voices=2, when="another plank, ware or answer gets the focus", room_=DRY)
def _(r, k):
    return mix(.12, (0, plank(r, 330 + 40 * k, .035, .7), 0), (0, ticks(r, .05, [0], 1500, 1900, .012), -6))


@sound("menu_back", 1, db=-20, voices=1, when="back or Escape: a page or screen closes", room_=DRY)
def _(r, k):
    return mix(.45, (0, creak(r, .14, [50, 26], .7), -5), (.12, plank(r, 150, .12, .4), 0), (.12, plank(r, 240, .07, .5), -5))


@sound("menu_refused", 1, db=-19, voices=1, when="a plank shudders: too few seeds, or not yours yet", room_=DRY)
def _(r, k):
    return mix(.5, (0, plank(r, 160, .07, .5), 0), (.11, plank(r, 146, .08, .5), 0), (.0, throat(r, .22, [(0, 108), (1, 84)], ["mm", "nn"], 1.1, .1, .4), -3))


@sound("menu_buy", 1, db=-18, voices=1, when="bench.buy(): an upgrade is bought and planted", room_=(.25, .5))
def _(r, k):
    y = mix(1.2, *[(.035 * i, ticks(r, .06, [0], 1500, 2800, .014), -2) for i in range(5)], (.2, thud(150, 85, .12, 34, 28), 0), (.2, crumbs(r, .25, 30, 900, 4000), -3))
    return y + mix(1.2, *roll(r, ("G4", "D5", "G5"), .09, 0.8, .36, 0))


@sound("page_turn", 3, db=-22, pitch=.06, voices=1, when="book.turn_to(), and every page of the book", room_=DRY)
def _(r, k):
    d = .34 + .03 * k; n = int(d * SR)
    sheet = tf_noise(r, d, lambda t, f: bump(f, 1500 + 3200 * np.sin(np.pi * t / d), .8)) * np.clip(.7 + .7 * slow_noise(r, n, 60), 0, 3)
    return mix(.5, (0, env(sheet, (0, 0), (.25, .6), (.6, 1), (.8, .4), (1, 0)), 0), (d * .85, plank(r, 380, .03, .2), -8), (d * .85, air(r, .08, [(0, 1800), (1, 900)], .7), -5))


@sound("menu_pause", 1, db=-19, voices=1, when="the game is paused; play it at 1.15 speed when it goes on", room_=(.3, .6))
def _(r, k):
    n = int(.38 * SR); u = np.linspace(0, 1, n)
    return mix(1.0, (0, plank(r, 118, .2, .5), 0), (0, plank(r, 182, .12, .6), -3), (.04, env(harmonics(196 * .6 ** u, lambda q: 1 / q ** 1.6), (0, .8), (1, 0)), -7), (.02, bell(r, hz("G4"), .7, .05), -8))


@sound("seed_count", 4, db=-25, pitch=.03, voices=4, when="seeds are counted one by one; use the takes in order, they climb", room_=DRY)
def _(r, k):
    return mix(.34, (0, ticks(r, .05, [0], 2100, 2600, .014), -1), (0, pluck(r, ("G4", "Bb4", "C5", "D5")[k], .28, .5, .75), 0))


@sound("needle_drop", 1, db=-24, pitch=.03, voices=1, when="Sound.put_on(): the needle comes down on another record; the tune fades in under it", room_=DRY)
def _(r, k):
    n = int(1.3 * SR); dust = np.zeros(n)
    for t in np.sort(r.uniform(.12, 1.25, 26)): put(dust, ticks(r, .02, [0], 1100, 3200, .004), t, r.uniform(.1, 1) ** 2)
    groove = env(band(r.standard_normal(n), 300, 2600, 1) * np.clip(1 + .5 * slow_noise(r, n, 3), .2, 2), (0, 0), (.1, 0), (.14, 1), (.6, .7), (1, 0))
    return mix(1.5, (0, creak(r, .1, [60, 34], .5), -13), (.1, plank(r, 210, .05, .4), 0), (.1, thud(120, 70, .07, 30, 20), -3), (.1, dust, -6), (.1, groove, -17))
