extends "res://tactics.gd"
## Count Compost, Lord of the Heap. He throws his rubbish about and then sucks it all in again, and every mouthful makes
## him bigger. Scoop it first: with nothing to swallow he chokes, and that is the time to hit him. His other attacks are
## made of what you composted most: spores, roots, or the way of the mole. And when he drinks to the dead, be dead.

const ENTER_TIME := 2.4
const BULK := 5  # so many mouthfuls and he is full
const MOUTHFUL := 14.0  # mulch
const HUNGRY := 10.0  # less than this, and he chokes
const GROW := 0.09  # each mouthful makes him this much bigger,
const THICK := 0.09  # this much harder to hurt,
const STRONG := 0.05  # and his blows this much heavier
const CRUMB := 0.04  # for each such share of his health in blows, felt or not, a mouthful falls off him
const CRUMB_FULL := 1.5  # and faster when he is full
const CRUMB_MULCH := 10.0

const BREATH_TIME := 0.8
const INHALE_TIME := 2.6
const INHALE_REACH := 640.0
const PULL := 230.0  # how fast mulch comes flying,
const PULL_VERMIN := 130.0
const PULL_YOU := 95.0  # and how fast you slide, on your feet; twice as fast lying down
const BITE := 0.6  # share of his damage
const CHOKE_TIME := 3.2
const CHOKE_HARM := 1.5

const BELCH_EVERY := 0.42
const SPORE_REACH := 74.0
const SPORE_HARM := 0.35
const SPORE_STAYS := 3.6
const ROOT_REACH := 36.0
const ROOT_HARM := 0.5
const ROOTS := 7  # in one line
const ROOT_GAP := 0.62  # radians between two lines: from two steps away there is room to stand between them
const ROOT_TIME := 1.35  # the second lot is only marked once the first is through
const TOAST_TIME := 1.7
const KNIVES_TIME := 0.75
const KNIVES_SPEED := 900.0
const KNIVES_WIDE := 34.0
const DIG_SPEED := 250.0  # the hat gathers speed,
const DIG_SPRINT := 480.0  # up to this
const CUT := 0.5  # every other time he comes up where you will be in so many seconds
const DIG_TIME := 1.6
const RISE_TIME := 0.65
const RISE_REACH := 125.0
const RUBBISH_HARM := 0.45
const RUBBISH_MULCH := 12.0
const LOOM_TIME := 1.5  # how long he bends over a corpse before he helps himself
const LEFTOVERS_WAIT := 11.0  # then he has gone off cold meat for a while, and carries on around you

const TASTES := {
	"rotten": ["Spores for the table!", "\"Rotten. An excellent year. You shall have it back.\""],
	"bloom": ["Up, my roots!", "\"Bloom. Floral, with a hint of panic. You shall have it back.\""],
	"burrow": ["Excuse my digging.", "\"Burrow. Earthy. Very earthy. You shall have it back.\""],
}

var awake := false
var buried := false  # only his hat shows
var broken := false  # second phase
var mode := "enter"
var clock := ENTER_TIME
var turn := 0
var bulk := 0
var tastes: Array = []  # families, the one you used most first
var order := ""  # what he says at the moment
var _said_left := 0.0
var swallowed := 0.0  # with this breath
var _full := {}  # his measures without any mouthful
var _crumbs := 0.0
var _digs := 0
var _cuts := false
var _fasted := 0  # turns since he last breathed in
var _toasted := false
var _sated := 0.0  # until he looks at leftovers again
var _rooted := {}  # where he stood and aimed when he sent the first roots
var _shots := 0
var _next_shot := 0.0


func _physics_process(delta: float) -> void:
	if world.over != "" or not awake or not _tick(delta):
		return
	if tastes.is_empty():
		_enter()
	_watch(delta)
	delta *= world.tempo()
	var fallen := not alert
	if not broken and hp <= stats.hp * 0.5:
		_second_course()
	clock -= delta
	_said_left -= delta
	_sated -= delta
	if _said_left <= 0.0:
		order = ""
	for guest in world.enemies:  # his heaplings know their manners, and what comes after a toast
		if guest.kind == "heapling" and guest.title == "" and (guest.flat or guest.position.distance_to(position) < stats.radius + KNIVES_TIME * KNIVES_SPEED):
			guest.lie_flat(mode in ["toast", "knives"])
	match mode:
		"enter":
			if clock <= 0.0:
				_switch("rest", 0.6)
		"rest":
			_stroll(fallen and _sated <= 0.0, delta)
		"chase":  # quicker than he looks
			_walk(last_known, stats.speed * 1.7, delta)
			if position.distance_to(last_known) < stats.reach * 0.75:
				_wind("slam", 0.8)
			elif clock <= 0.0:  # you have outrun him
				_wind("throw" if position.distance_to(last_known) > stats.reach * 1.6 else "slam", 0.6)
		"breath", "throw", "spores", "roots", "slam", "toast":
			windup_left = maxf(clock, 0.01)
			if clock <= 0.0:
				windup_left = 0.0
				_release()
		"belch":
			_next_shot -= delta
			if _next_shot <= 0.0:
				_next_shot = BELCH_EVERY
				world.add_blast(last_known, SPORE_REACH, 0.8, stats.damage * SPORE_HARM, kind, true)
				world.blasts[-1].stays = SPORE_STAYS
			if clock <= 0.0:
				_switch("rest", 1.3)
		"rooted":  # both arms in the ground
			if clock <= 0.0:
				_send_roots(0.5)
				_switch("rest", 2.0)
		"knives":
			_throw_knives()
			if clock <= 0.0:
				_switch("rest", 1.6)
		"dig":
			position = world.level.slide(position, position.move_toward(_ahead(CUT) if _cuts and alert else last_known, lerpf(DIG_SPRINT, DIG_SPEED, clampf(clock / DIG_TIME, 0.0, 1.0)) * delta) - position, _girth())
			if clock <= 0.0:
				world.add_blast(position, RISE_REACH * size(), RISE_TIME, stats.damage, kind)
				_switch("rise", RISE_TIME)
		"rise":
			if clock <= 0.0:
				buried = false
				_say("rise", "")
				Sound.play("count_rise", position)
				_digs -= 1
				if _digs > 0:
					_dig(DIG_TIME * 0.7)
				else:
					_switch("rest", 1.9)
		"inhale":
			_inhale(delta)
		"choke":
			if clock <= 0.0:
				dazed = false
				_switch("rest", 0.6)


## How much bigger than he came he is.
func size() -> float:
	return 1.0 + GROW * bulk


func _enter() -> void:
	_full = {"reach": stats.reach, "damage": stats.damage, "radius": stats.radius}
	var used := {}
	for family: String in world.player.used:
		used[family] = world.player.used[family]
	for id: String in world.player.mutations:
		used[Content.MUTATIONS[id].family] += 50.0
	tastes = used.keys()
	tastes.sort_custom(func(a, b): return used[a] > used[b])
	_switch("enter", ENTER_TIME)
	world.shake = 12.0
	world.player.tell("He sniffs at you. " + TASTES[tastes[0]][1])


## Walks towards you. What lies there dead, he takes for his supper.
func _stroll(fallen: bool, delta: float) -> void:
	if position.distance_to(last_known) > stats.reach * 0.7:
		_walk(last_known, stats.speed, delta)
		if fallen:
			clock = maxf(clock, 0.2)
	elif fallen:
		_sated = LEFTOVERS_WAIT
		_say("", "Ah. Leftovers.")
		_wind("slam", LOOM_TIME)
		return
	if clock <= 0.0:
		_choose()


## First rubbish and something of yours; then as it suits him. From time to time he clears the table, and sooner if you
## leave a lot lying about.
func _choose() -> void:
	turn += 1
	_fasted += 1
	var gap := position.distance_to(last_known)
	var move := "breath"
	if turn <= 2:
		move = "throw" if turn == 1 else "special"
	elif turn < 6 or (turn > 6 and _fasted < (4 if world.piles.size() >= 3 else 6)):
		move = _pick({"throw": 2.0 if gap > stats.reach * 2.0 else 1.0, "special": 2.0, "second": 1.0 if broken else 0.0, "chase": 2.0 if gap < stats.reach * 3.0 else 1.0, "toast": 1.5 if _toasted else 3.0})
	last_move = move
	match move:
		"throw": _wind("throw", 0.6)
		"special": _special(tastes[0])
		"second": _special(tastes[1])
		"chase": _switch("chase", 1.3)
		"toast":
			_say("", "To the dear departed!")
			_wind("toast", TOAST_TIME)
			if not _toasted:
				_toasted = true
				world.player.tell("He drinks to the dead. Be one of them, or stand in the way of the cutlery.")
		"breath":
			_fasted = 0
			_say("", "Waste not...")
			_wind("breath", BREATH_TIME)
			if turn == 6 and world.piles.size() < 2:  # the first time there is always something to see
				var aside := position.direction_to(last_known).orthogonal()
				for side in [-1.0, 1.0]:
					world.add_pile(world.level.slide(position, aside * side * 270.0, 14.0), CRUMB_MULCH, tastes[1])


func _special(family: String) -> void:
	match family:
		"rotten": _wind("spores", 0.8)
		"bloom": _wind("roots", 0.8)
		"burrow":
			_digs = 2 if broken else 1
			_dig(DIG_TIME)
	_say("", TASTES[family][0])


func _release() -> void:
	match mode:
		"slam":
			_say("slam", "")
			Sound.play("count_slam", position)
			world.shake = maxf(world.shake, 9.0)
			_strike()
			_switch("rest", 1.3)
		"throw":
			_say("throw", "")
			for i in 5 if broken else 3:
				var spread: Vector2 = Vector2.ZERO if i == 0 else Vector2.from_angle(world.rng.randf() * TAU) * world.rng.randf_range(110.0, 210.0)
				world.lob(position, world.level.slide(_ahead(0.7) if i == 1 else last_known, Vector2.ZERO if i == 1 else spread, 14.0), stats.damage * RUBBISH_HARM, self, kind, 72.0, world.SHELL_TIME + i * 0.28)
				world.blasts[-1].mulch = RUBBISH_MULCH
			_switch("rest", 1.8)
		"spores":
			_next_shot = 0.0
			_switch("belch", BELCH_EVERY * (6.5 if broken else 4.5))
		"roots":
			_say("throw", "")
			_rooted = {"pos": position, "aim": position.angle_to_point(last_known)}
			_send_roots(0.0)
			_switch("rooted", ROOT_TIME)
		"toast":
			_say("throw", "")
			world.shake = maxf(world.shake, 8.0)
			_switch("knives", KNIVES_TIME)
		"breath":
			swallowed = 0.0
			_switch("inhale", INHALE_TIME)


## Lines of roots run outwards from where he stood. The second lot, half a gap further round, comes up between the first.
func _send_roots(shift: float) -> void:
	Sound.play("count_roots", position)
	var lines := 7 if broken else 5
	for i in lines:
		var way := Vector2.from_angle(_rooted.aim + (i - (lines - 1) / 2.0 + shift) * ROOT_GAP)
		for k in ROOTS:
			var at: Vector2 = _rooted.pos + way * (stats.radius + 40.0 + k * 74.0)
			if world.level.blocked(at, 4.0):
				break
			world.add_blast(at, ROOT_REACH, 0.7 + k * 0.08, stats.damage * ROOT_HARM, kind)
			world.blasts[-1].root = true


## How far out the ring of flying cutlery is.
func knives_out() -> float:
	return stats.radius + (KNIVES_TIME - clock) * KNIVES_SPEED


## At the height of the chest, all the way round, and over the heads of the dead. Whoever stands is hit, his own guests too.
func _throw_knives() -> void:
	var out := knives_out()
	for body: Node2D in world.enemies.duplicate() + [world.player]:
		if body == self or body.get("flat") or absf(body.position.distance_to(position) - out) > KNIVES_WIDE:
			continue
		if body != world.player:
			body.hurt(100.0, position.direction_to(body.position) * 200.0)
		elif not world.player.lying and world.player.seed_left <= 0.0:
			world.player.hurt(stats.damage, null, kind)


func _dig(time: float) -> void:
	buried = true
	_cuts = not _cuts
	_switch("dig", time)


## Everything loose comes flying. Vermin too; and you, if you let it.
func _inhale(delta: float) -> void:
	var mouth: float = stats.radius + 16.0
	for pile in world.piles.duplicate():
		if pile.pos.distance_to(position) < INHALE_REACH:
			pile.pos = pile.pos.move_toward(position, PULL * delta)
			if pile.pos.distance_to(position) < mouth:
				swallowed += pile.amount
				world.piles.erase(pile)
	for enemy in world.enemies.duplicate():
		if enemy != self and enemy.position.distance_to(position) < INHALE_REACH:
			enemy.position = world.level.slide(enemy.position, enemy.position.direction_to(position) * PULL_VERMIN * delta, 12.0)
			if enemy.position.distance_to(position) < mouth + enemy.stats.radius:
				swallowed += MOUTHFUL
				world.enemies.erase(enemy)
				enemy.queue_free()
	var player: Node2D = world.player
	if player.dash_left <= 0.0 and player.seed_left <= 0.0:
		player.position = world.level.slide(player.position, player.position.direction_to(position) * PULL_YOU * (2.0 if player.lying else 1.0) * delta, player.RADIUS)
	if player.position.distance_to(position) < mouth + 8.0:
		player.hurt(stats.damage * BITE, self, kind)
	if clock > 0.0:
		return
	if swallowed < HUNGRY:
		_choke()
	else:
		_grow(ceili(swallowed / MOUTHFUL))
		Sound.play("count_grow", position)
		_say("", "Compliments to the chef." if bulk < BULK else "Just one more...")
		_switch("rest", 1.0)


func _choke() -> void:
	windup_left = 0.0
	dazed = true
	_switch("choke", CHOKE_TIME)
	world.shake = 10.0
	world.player.tell("Nothing left to swallow. The Count chokes on thin air!")


func _grow(mouthfuls: int) -> void:
	bulk = clampi(bulk + mouthfuls, 0, BULK)
	stats.reach = _full.reach * size()
	stats.radius = _full.radius * size()
	stats.damage = _full.damage * (1.0 + STRONG * bulk)


func _second_course() -> void:
	broken = true
	world.earn_seeds("boss_half")
	world.shake = 14.0
	_say("throw", "Second course!")
	world.player.tell("He claps his hands twice. Dinner gets up.")
	var behind := last_known.direction_to(position)  # on his far side, so that nobody is caught against the hedge
	for i in 3:
		var at: Vector2 = world.level.slide(position, behind.rotated((i - 1) * 0.7) * 150.0, 16.0)
		world.heap.get_up({"pos": at, "amount": 10.0, "family": tastes[i]})


## A batted piece of rubbish or a gourd: down the wrong pipe if his mouth is open, otherwise it knocks something loose.
func daze(time: float) -> void:
	if time < 1.7 or not awake or buried:
		return
	if mode in ["breath", "inhale"]:
		_choke()
	elif bulk > 0:
		_crumble()


## Whatever he was about to do, he does not: somebody has walked in on him.
func interrupt() -> void:
	buried = false
	dazed = false
	windup_left = 0.0
	act_left = 0.0
	_digs = 0
	_switch("rest", 1.4)


## By silver, whatever he has eaten. It is a share of his full health, and never the end of him.
func burn(share: float) -> void:
	hp = maxf(hp - stats.hp * share, minf(hp, 1.0))
	flash_left = 0.1


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if buried or not awake or mode == "enter":
		return
	amount *= CHOKE_HARM if dazed else 1.0
	super.hurt(amount * (1.0 - THICK * bulk), knock, shovel)
	_crumbs += amount * (CRUMB_FULL if bulk == BULK else 1.0)
	if hp > 0.0 and _crumbs >= stats.hp * CRUMB:
		_crumbs -= stats.hp * CRUMB
		_crumble()


func _crumble() -> void:
	_grow(-1)
	var at: Vector2 = world.level.slide(position, Vector2.from_angle(world.rng.randf() * TAU) * (stats.radius + world.rng.randf_range(50.0, 120.0)), 14.0)
	Sound.play("count_crumb", at)
	world.add_pile(at, CRUMB_MULCH, tastes[world.rng.randi() % 3])


## Winds up for a move. Only the blow shows its circle this way; the rest marks the ground itself.
func _wind(new_mode: String, time: float) -> void:
	_switch(new_mode, time)
	stats.attack = new_mode
	stats.windup = time


func _say(move: String, words: String) -> void:
	if words != "":
		order = words
		_said_left = 1.8
	if move != "":
		act = move
		act_left = ACT_TIME


func _switch(new_mode: String, time: float) -> void:
	mode = new_mode
	clock = time
	Sound.mode(self)
