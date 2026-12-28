extends RefCounted
## What the attacks look like: the swing, the spray, and what a blow does to whoever it hits. Only the picture: it watches the
## rules after every step (follow), draws what has happened, and rolls dice of its own.

const Content := preload("res://content.gd")
const INK := preload("res://art/fx_ink.png")
const STROKE := preload("res://art/fx_stroke.png")

const TICK := 1.0 / 60.0
const METAL := Color(0.94, 0.80, 0.60)
const SOIL := Color(0.52, 0.37, 0.32)
const DUST := Color(0.86, 0.78, 0.70)
const TEA := Color("9adcff")  # compost tea: whatever he sprays has this one colour. Bluer than in the right tank (96d6d4), for the lamplight is yellow
const SPARK := Color(1.0, 0.95, 0.80)
const DEEP := 84.0  # how far in from its edge the stroke reaches
const STEPS := 48  # pieces it is made of: enough for a cut that goes all the way round
const BLADE := [[1.0, 3], [2.5, 4], [5.0, 5], [8.5, 6], [12.0, 7], [15.0, 8]]  # up to which step of the game which picture of the pose is shown
const HELD := 0.05  # so long the picture of a blow that lands stands still. The game does not
const STROKE_TIME := 0.18
const TINES := 5
const WIND := 34.0  # streaks a second into the horn of Old Wheezer
const HAND := 36.0  # how high he holds the nozzle
const FLIGHT := 0.2
const STREAM := 78.0  # drops a second
const BESIDE := 41.0  # so far beside him the stream goes when he sprays up the screen: his hat would hide it
const MOST_STAINS := 20
const LARGEST_STAIN := 74.0
const SINKS := 1.4  # so long after the last drop a puddle is gone
## Where things lie in art/fx_ink.png, see art_source/effects/ink.py
const DROPS := [Rect2(0, 0, 96, 64), Rect2(96, 0, 96, 64), Rect2(192, 0, 96, 64)]
const DROP := Rect2(-0.5, -1.0 / 3.0, 1.0, 2.0 / 3.0)  # and round its middle, a unit wide; the same for clods and stains, which are square
const CLOD := Rect2(-0.5, -0.5, 1.0, 1.0)
const CLODS := [Rect2(288, 0, 48, 48), Rect2(336, 0, 48, 48), Rect2(384, 0, 48, 48), Rect2(432, 0, 48, 48)]
const SPLASHES := [Rect2(0, 64, 96, 80), Rect2(96, 64, 96, 80), Rect2(192, 64, 96, 80)]
const PUFFS := [Rect2(288, 64, 72, 72), Rect2(360, 64, 72, 72), Rect2(432, 64, 72, 72)]
const STAINS := [Rect2(0, 144, 128, 128), Rect2(128, 144, 128, 128), Rect2(256, 144, 128, 128), Rect2(384, 144, 128, 128)]
const STARS := [Rect2(0, 272, 128, 128), Rect2(128, 272, 128, 128)]
const SPURTS := [Rect2(256, 272, 128, 56), Rect2(384, 272, 128, 56)]

## Drops, crumbs and clods on their way.
class Flying:
	var born := 0.0
	var lives := 0.2
	var cell := Rect2()
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var high := 0.0  # above the ground at first
	var low := 0.0  # and in the end
	var rises := 0.0
	var size := 20.0
	var color := Color.WHITE
	var spins := 0.0
	var lands := ""  # "ground", "body", "speck", or it is just gone
	var behind := false  # passes behind whoever is sprayed
	var beside := 0.0  # comes round his hat from this side of the screen

var view: Node2D
var _dice := RandomNumberGenerator.new()  # its own, so that the rules roll the same as ever
var blows := {}  # vermin -> [when it was hit, where it stood, how much it gives]
var _known := {}  # vermin on the screen -> its health
var _wet := {}  # vermin -> when it was last sprayed
var _ghosts := []  # who has just died: they go down before the heap is there
var _flying: Array[Flying] = []
var _bursts := []  # what stays in its place: [born, cells, each lasts, where, high, size, colour, turned, stands, behind]
var _stains := []  # [last fed, born, cell, where, size, colour, turned]
var _smokes := []  # what puffs up behind a new heap: [born, where, high, size, colour, turned]
var _behind := 0.0  # the depth of what flies behind whoever is sprayed
var _passing := false  # and whether there is any
var _stroke := []  # the swing that is shown: [born, way, held, reach, arc, whether it pulls]
var _places := PackedVector2Array()  # of the stroke in its picture
var _order := PackedInt32Array()
var _cooldown := INF
var _began := -1.0  # when the spray did; -1: he does not spray
var _beside := 0.0  # how far beside him the stream starts, in pixels of the screen
var _side := 1.0  # which side of his hat the stream passes: where the hose is, unless he aims to the left of it
var _owed := 0.0


func _init(of: Node2D) -> void:
	view = of
	for i in STEPS + 1:
		_places.append_array([Vector2(float(i) / STEPS, 0.01), Vector2(float(i) / STEPS, 0.99)])
	for i in range(0, STEPS * 2, 2):
		_order.append_array([i, i + 2, i + 3, i, i + 3, i + 1])


## A new grotto.
func clear() -> void:
	for list in [_known, _wet, blows, _ghosts, _flying, _bursts, _stains, _smokes, _stroke]:
		list.clear()
	_cooldown = INF
	_began = -1.0
	_owed = 0.0
	_passing = false


func is_empty() -> bool:
	return [_known, _wet, blows, _ghosts, _flying, _bursts, _stains, _smokes, _stroke].all(func(list): return list.is_empty())


# ---------------------------------------------------------------- what has happened

## After every step of the rules.
func follow(delta: float) -> void:
	var now: float = view.clock
	var player: Node2D = view.world.player
	var began: bool = player.shovel_cooldown > _cooldown + 0.001
	_cooldown = player.shovel_cooldown
	var landed := 0
	var sprayed: Array[Node2D] = []
	var gone := []
	for enemy in _known:
		if not is_instance_valid(enemy):
			gone.append(enemy)
			continue
		var hp: float = enemy.hp
		var before: float = _known[enemy]
		if hp == before:
			continue
		_known[enemy] = hp
		if hp > before:
			continue
		if began and hp < before - 1.0:
			_strike(enemy, landed)
			landed += 1
		elif player.spraying and absf(player.aim.angle_to(enemy.position - player.position)) <= player.spray_arc() / 2.0:
			_wet[enemy] = now
			sprayed.append(enemy)
		if hp <= 0.0:
			_die(enemy)
			gone.append(enemy)
	for enemy in gone:
		_known.erase(enemy)
		_wet.erase(enemy)
		blows.erase(enemy)
	var seen: Array = view._in_view.keys()
	for enemy in [] if _known.has_all(seen) else seen:
		if not _known.has(enemy) and is_instance_valid(enemy) and enemy.hp > 0.0:
			_known[enemy] = enemy.hp
	for enemy in blows.keys():
		if now - blows[enemy][0] > 0.4:
			blows.erase(enemy)
		elif now - blows[enemy][0] < HELD + 0.07:
			_hold(enemy)
	if began:
		_stroke = [now, player.swung.way, HELD if landed > 0 else 0.0, player.swung.reach, player.swung.arc, player.held.has("drag")]
		_throw_soil(player)
	if player.spraying:
		_squirt(player, sprayed, delta)
	else:
		_began = -1.0
	if player.breathing:
		_draw_wind(player, delta)
	_passing = false
	for i in range(_flying.size() - 1, -1, -1):
		var thing := _flying[i]
		if now - thing.born > thing.lives:
			_flying.remove_at(i)
			if thing.lands != "":
				_land(thing)
		elif thing.behind:
			_passing = true
	for i in range(_bursts.size() - 1, -1, -1):
		if now - _bursts[i][0] > _bursts[i][2] * _bursts[i][1].size():
			_bursts.remove_at(i)
		elif _bursts[i][9]:
			_passing = true
	for i in range(_stains.size() - 1, -1, -1):
		if now - _stains[i][0] > SINKS:
			_stains.remove_at(i)
	for i in range(_smokes.size() - 1, -1, -1):
		if now - _smokes[i][0] > 0.27:
			_smokes.remove_at(i)
	for i in range(_ghosts.size() - 1, -1, -1):
		if now - _ghosts[i].born > 0.19:
			_burst_open(_ghosts[i])
			_ghosts.remove_at(i)
	if _stroke_age() < 0.0:
		_stroke.clear()


func _some(list: Array) -> Rect2:
	return list[_dice.randi() % list.size()]


func _throw(cell: Rect2, from: Vector2, to: Vector2, high: float, rises: float, lives: float, size: float, color: Color, spins := 0.0, lands := "") -> Flying:
	var thing := Flying.new()
	thing.born = view.clock
	thing.lives = lives
	thing.cell = cell
	thing.from = from
	thing.to = to
	thing.high = high
	thing.rises = rises
	thing.size = size
	thing.color = color
	thing.spins = spins
	thing.lands = lands
	_flying.append(thing)
	return thing


## Something heavy flies to bits: a rock, bones, sacks, a shelf.
func shatter(at: Vector2, color: Color) -> void:
	for i in 14:
		var out := Vector2.from_angle(_dice.randf() * TAU) * _dice.randf_range(25.0, 95.0)
		_throw(_some(CLODS), at + out * 0.2, at + out, _dice.randf_range(10.0, 60.0), _dice.randf_range(20.0, 55.0), _dice.randf_range(0.35, 0.6), _dice.randf_range(20.0, 38.0), color, 9.0)
	for i in 3:
		_smokes.append([view.clock + i * 0.03, at + view.flat_way(Vector2(-30 + 30 * i, 0)), 22.0 + 12.0 * i, 75.0, color.darkened(0.2), 0.5 * i])


## And what stays on the floor of it, always the same for the same `roll`.
func draw_bits(on: CanvasItem, at: Vector2, color: Color, roll: int) -> void:
	var foot: Vector2 = view.iso(at)
	for i in 9:
		var out := Vector2.from_angle(roll + i * 2.4) * (8.0 + 4.6 * i)
		var wide := 12.0 + (roll + i * 7) % 11
		on.draw_texture_rect_region(INK, Rect2(foot + Vector2(out.x, out.y * 0.5) - Vector2(wide, wide) / 2.0, Vector2(wide, wide)), CLODS[(roll + i) % CLODS.size()], color.darkened(0.12 * (i % 3)))


func _strike(enemy: Node2D, number: int) -> void:
	var stood := _stood(enemy)
	var heavy: bool = enemy == view.world.boss or enemy.title != ""
	var way: Vector2 = view.world.player.position.direction_to(enemy.position)
	blows[enemy] = [view.clock, stood, 0.3 if heavy else clampf(0.45 + enemy.stats.steady * 0.6, 0.5, 1.1)]
	var at: Vector2 = stood - way * enemy.stats.radius * 0.55
	var high: float = enemy.stats.radius * (1.5 if heavy else 1.15) + 6.0
	var size := 92.0 if heavy else 64.0 if number == 0 else 46.0
	_bursts.append([view.clock, [_some(STARS)], TICK * 5.0, at, high, size, SPARK, _dice.randf() * TAU, false, false])
	var color: Color = Content.FAMILY_COLORS[enemy.stats.family].lightened(0.12)
	for i in 5 if number < 3 else 1 if number < 8 else 0:  # in a crowd nobody can tell whose crumbs they are
		var out := way.rotated(_dice.randf_range(-0.9, 0.9)) * _dice.randf_range(45.0, 105.0)
		_throw(_some(DROPS if i % 2 == 0 else CLODS), at, at + out, high, _dice.randf_range(16.0, 44.0), _dice.randf_range(0.24, 0.38), _dice.randf_range(17.0, 27.0), color, 0.0 if i % 2 == 0 else 9.0, "speck")


## The picture of whoever is hit stays where it was for a moment, and then catches up. Never while it is about to strike.
func _hold(enemy: Node2D) -> void:
	if enemy.windup_left <= 0.0 and enemy.rush_left <= 0.0 and view.motion.has(enemy):
		view.motion[enemy].now = blows[enemy][1].lerp(enemy.position, smoothstep(HELD, HELD + 0.07, view.clock - blows[enemy][0]))


## Where it was a step ago, before the blow threw it back.
func _stood(enemy: Node2D) -> Vector2:
	return view.motion[enemy].was if view.motion.has(enemy) else enemy.position


func _die(enemy: Node2D) -> void:
	if enemy == view.world.boss or view._is_round(enemy):
		return
	var seen: Dictionary = view.motion.get(enemy, {"facing": 90.0, "walked": 0.0, "moving": false}).duplicate()
	var stood := _stood(enemy)
	var color: Color = Content.FAMILY_COLORS[enemy.stats.family]
	_ghosts.append({"born": view.clock, "kind": enemy.kind, "at": stood, "to": stood + view.world.player.position.direction_to(stood) * 8.0,
		"seen": seen, "size": enemy.grown, "color": color, "radius": enemy.stats.radius})
	for pile in view.world.piles:
		if not pile.has("fresh") and pile.pos.distance_to(stood) < 40.0:
			pile.fresh = view.clock + 0.13
	for i in 3:  # behind the heap, one after the other
		var side: float = [-1.35, 1.43, 0.15][i] * enemy.stats.radius * enemy.grown
		_smokes.append([view.clock + 0.12 + i * 0.025, stood + view.flat_way(Vector2(side, 0)), enemy.stats.radius * [0.8, 1.0, 1.6][i],
			enemy.stats.radius * enemy.grown * [2.6, 2.3, 2.8][i], color.darkened(0.34), 0.4 * i])


func _burst_open(ghost: Dictionary) -> void:
	var size: float = ghost.radius * ghost.size
	_puddle(ghost.to, size * 3.2, ghost.color)
	for i in 3:
		var out := Vector2.from_angle(_dice.randf() * TAU) * _dice.randf_range(30.0, 74.0)
		_throw(_some(CLODS), ghost.to, ghost.to + out, size * 0.6, _dice.randf_range(22.0, 48.0), _dice.randf_range(0.26, 0.4), _dice.randf_range(18.0, 27.0), ghost.color, 8.0)


func _throw_soil(player: Node2D) -> void:
	var half: float = _stroke[4] / 2.0
	var far: float = _stroke[3] / 110.0
	if _stroke[5]:  # raked towards him
		for i in 8:
			var side: Vector2 = _stroke[1].rotated(_dice.randf_range(-half, half))
			var from: Vector2 = player.position + side * _stroke[3] * _dice.randf_range(0.55, 0.95)
			_throw(_some(CLODS), from, player.position + side * _dice.randf_range(34.0, 60.0), 4.0, _dice.randf_range(10.0, 26.0), _dice.randf_range(0.18, 0.3), _dice.randf_range(14.0, 24.0), SOIL, 10.0)
		return
	for i in 8:  # torn off along the way of the blade: later ones go further round
		var side: Vector2 = _stroke[1].rotated(lerpf(half * 0.7, -half, (i + _dice.randf()) / 8.0 * 0.82))
		var from: Vector2 = player.position + side * _dice.randf_range(58.0, 96.0) * far
		var to := from + side.rotated(-0.9) * _dice.randf_range(30.0, 78.0)
		_throw(_some(CLODS), from, to, 6.0, _dice.randf_range(16.0, 42.0), _dice.randf_range(0.24, 0.42), _dice.randf_range(14.0, 27.0), SOIL, 10.0)
	var last: Vector2 = _stroke[1].rotated(-half * 0.94)
	for i in 2:
		_bursts.append([view.clock + 0.06 + i * 0.03, PUFFS, 0.055, player.position + last * (100.0 - i * 26.0) * far, 3.0, 34.0 - i * 10.0, DUST, 0.0, false, false])


func _squirt(player: Node2D, targets: Array[Node2D], delta: float) -> void:
	var early := 0
	if _began < 0.0:
		_began = view.clock
		early = 16  # it hurts at once, so it is out there at once
	if not targets.is_empty():
		_behind = INF
		for target in targets:
			_behind = minf(_behind, view._depth(target.position))
	_beside = _around(player)
	_owed += delta * (STREAM + (90.0 if view.clock - _began < 0.1 else 0.0))  # the first gulp
	for i in range(early, 0, -1):
		_emit(player, targets, i / 16.0 * FLIGHT * 0.8)
	while _owed >= 1.0:
		_emit(player, targets, 0.0)
		_owed -= 1.0


## Streaks of air, from where the horn still reaches to its mouth. What it carries flies in by itself.
func _draw_wind(player: Node2D, delta: float) -> void:
	_beside = _around(player)
	_owed += delta * WIND
	while _owed >= 1.0:
		_owed -= 1.0
		var side: Vector2 = player.aim.rotated(_dice.randf_range(-0.5, 0.5) * player.spray_arc())
		var gap: float = player.spray_reach() * _dice.randf_range(0.45, 1.0)
		var thing := _throw(_some(DROPS), player.position + side * gap, player.position + player.aim * 35.0, _dice.randf_range(4.0, 44.0), 4.0, 0.12 + gap / 900.0, _dice.randf_range(20.0, 38.0), Color(DUST, 0.55))
		thing.low = HAND


func _emit(player: Node2D, targets: Array[Node2D], ago: float) -> void:
	var from: Vector2 = player.position + player.aim * 22.0
	var gap: float = sqrt(_dice.randf_range(0.07, 1.0)) * player.spray_reach()
	var to: Vector2 = player.position + player.aim.rotated(_dice.randf_range(-0.5, 0.5) * player.spray_arc()) * gap
	var lands := "ground"
	var low := 0.0
	var behind := not targets.is_empty()  # what is meant for the ground flies past behind them: they stay in full view
	if behind and _dice.randf() < 0.55:
		var target: Node2D = targets[_dice.randi() % targets.size()]
		var radius: float = target.stats.radius
		to = target.position + player.aim.rotated(PI + _dice.randf_range(-0.6, 0.6)) * radius * 1.35  # the side he sees
		to += view.flat_way(Vector2(_beside / BESIDE * radius * 0.8, 0))  # its cheek, not its mouth
		low = radius * _dice.randf_range(0.2, 1.2)
		gap = from.distance_to(to)
		lands = "body"
		behind = view._depth(to) < view._depth(target.position) - radius * 0.6 or _is_barred(targets, target, from, to)
	var thing := _throw(_some(DROPS), from, to, HAND, 5.0 + gap * _dice.randf_range(0.03, 0.17), FLIGHT * (0.55 + 0.45 * gap / 200.0),
		lerpf(16.0 if ago == 0.0 else 24.0, 46.0, pow(_dice.randf(), 1.8)), TEA.darkened(0.14 * _dice.randf()), 0.0, lands)
	thing.born -= ago
	thing.low = low
	thing.behind = behind
	thing.beside = _beside


## Whether somebody else stands in the way.
func _is_barred(targets: Array[Node2D], target: Node2D, from: Vector2, to: Vector2) -> bool:
	var far := from.distance_squared_to(target.position)
	for other in targets:
		if other != target and other.position.distance_squared_to(from) < far:
			if Geometry2D.get_closest_point_to_segment(other.position, from, to).distance_to(other.position) < other.stats.radius:
				return true
	return false


## How far to the side the stream starts, in pixels of the screen: only when he sprays straight up it, away from us.
func _around(player: Node2D) -> float:
	var way: Vector2 = view.iso(player.aim).normalized()
	if way.x < -0.2:
		_side = -1.0
	elif way.x > -0.12:  # in between it stays where it is, or it would jump to and fro
		_side = 1.0
	return _side * BESIDE * smoothstep(0.78, 0.97, -way.y)


func _land(thing: Flying) -> void:
	var small := thing.lands == "speck"
	var body := thing.lands == "body"
	if not small and thing.size > 20.0 and _dice.randf() < (0.45 if body else 0.7):  # or one would not see who is hit
		_bursts.append([view.clock, SPLASHES, 0.035, thing.to, thing.low, maxf(thing.size * _dice.randf_range(0.9, 1.2) * (0.75 if body else 1.0), 27.0), thing.color, 0.0, true, thing.behind and not body])
	if not body and (not small or _dice.randf() < 0.4):
		_puddle(thing.to, thing.size * (0.9 if small else _dice.randf_range(1.2, 1.8)), thing.color)


## What lands beside a puddle runs into it. Round the feet of the living the ground stays clear.
func _puddle(at: Vector2, size: float, color: Color) -> void:
	for enemy: Node2D in _known:  # follow() has just struck off whoever is gone
		if enemy.position.distance_squared_to(at) < 4900.0 and enemy.position.distance_to(at) < enemy.stats.radius + size * 0.3:
			return
	for stain: Array in _stains:
		if stain[3].distance_to(at) < (stain[4] + size) * 0.33:
			stain[0] = view.clock
			stain[4] = maxf(stain[4], minf(sqrt(stain[4] * stain[4] + size * size * 0.35), LARGEST_STAIN))
			stain[5] = stain[5].lerp(color, 0.25)
			return
	if _stains.size() < MOST_STAINS:
		_stains.append([view.clock, view.clock, _some(STAINS), at, size, color, _dice.randf() * TAU])


# ---------------------------------------------------------------- what others ask

## Which picture of the swing to show, as a share of the pose; below 0: none. The blow falls at once, so the blade is in front of
## him at once; what is left of the time goes to the follow-through. Whoever keeps the button down gets the wind-up of the next.
func blade(player: Node2D) -> float:
	var since: float = player.shovel_time() - player.shovel_cooldown
	if player.shovel_cooldown <= 0.0:
		return -1.0
	if player.shovel_cooldown < 0.1 and since > 0.2 and Input.is_action_pressed("shovel"):
		return (2.5 - player.shovel_cooldown * 28.0) / 10.0
	if since >= view.SHOVEL_SWING:
		return -1.0
	if not _stroke.is_empty() and _stroke[2] > 0.0:
		since = since if since < TICK * 1.5 else maxf(since - _stroke[2], TICK * 1.5)
	for step: Array in BLADE:
		if since < step[0] * TICK:
			return (step[1] + 0.5) / 10.0
	return 0.95


## For whoever is in `blows`: how a body that was hit gives: [width, height].
func squash(enemy: Node2D) -> Vector2:
	var blow: Array = blows[enemy]
	var age: float = view.clock - blow[0]
	var give: float = blow[2] * (1.0 if age < HELD else exp(-(age - HELD) * 11.0) * cos((age - HELD) * 34.0))
	return Vector2(1.0 - 0.24 * give, 1.0 + 0.20 * give)


## Whether to show what the rules call a flash. A blow flashes for two pictures, everything else that hurts for as long as they say. The spray does not: it never stops hurting.
func is_flashing(enemy: Node2D) -> bool:
	if blows.has(enemy) and view.clock - blows[enemy][0] < 0.12:
		return view.clock - blows[enemy][0] < TICK * 2.5
	return view.clock - _wet.get(enemy, -INF) > 0.12


## A heap grows out of whoever has just died.
func grown(pile: Dictionary) -> float:
	if not pile.has("fresh"):
		return 1.0
	var age: float = view.clock - pile.fresh
	if age > 0.22:
		pile.erase("fresh")
		return 1.0
	return 0.0 if age < 0.0 else smoothstep(0.0, 0.10, age) * (1.0 + 0.28 * sin(PI * clampf((age - 0.04) / 0.18, 0.0, 1.0)))


# ---------------------------------------------------------------- drawing

## What has to be drawn between the bodies: [depth, function, argument] for view.gd.
func gather(standing: Array) -> void:
	for ghost in _ghosts:
		standing.append([view._depth(ghost.to) + 1.0, _draw_ghost, ghost])
	for smoke in _smokes:
		standing.append([view._depth(smoke[1]) - 3.0, _draw_smoke, smoke])
	if _passing:
		standing.append([_behind - 1.0, _draw_things, true])
	var player: Node2D = view.world.player
	if _flying.is_empty() and _bursts.is_empty() and not player.spraying:
		return
	var here: Vector2 = view._shown(player)
	var way: Vector2 = player.aim * player.spray_reach() if player.spraying or player.breathing or _stroke.is_empty() else _stroke[1] * _stroke[3]
	var seen: Vector2 = view.iso(way)
	var away := seen.y < -0.36 * seen.length()  # up on the screen: he stands in front of it
	standing.append([view._depth(here) - 1.0 if away else view._depth(here + way) + 60.0, _draw_things, false])


## One picture out of the sheet, a unit wide. `stands`: on its lower edge instead of round its middle.
func _put(cell: Rect2, on: Transform2D, color: Color, stands := false) -> void:
	view.draw_set_transform_matrix(on)
	var h := cell.size.y / cell.size.x
	view.draw_texture_rect_region(INK, Rect2(-0.5, -h if stands else -h / 2.0, 1.0, h), cell, color)


## On the floor, in flat coordinates.
func draw_ground() -> void:
	var now: float = view.clock
	var laid: Transform2D = view.laid
	for stain: Array in _stains:
		var age: float = (now - stain[0]) / SINKS
		var size: float = stain[4] * minf(0.6 + (now - stain[1]) * 6.0, 1.0) * (1.0 - 0.3 * smoothstep(0.3, 1.0, age))
		view.draw_set_transform_matrix(laid * Transform2D(stain[6], Vector2(size, size), 0.0, view.risen(stain[3])))
		view.draw_texture_rect_region(INK, CLOD, stain[2], Color(stain[5].lerp(SOIL, 0.3 + 0.5 * age), 0.68 * (1.0 - smoothstep(0.25, 1.0, age))))
	view.draw_set_transform_matrix(laid)
	var player: Node2D = view.world.player
	if player.spraying:
		view.draw_colored_polygon(spray_area(player), Color(TEA, 0.22))
	elif player.breathing:
		view.draw_colored_polygon(spray_area(player), Color(DUST, 0.16))
	if player.risen_left > 0.0 and not player.lying:  # the next cut goes all the way round: so far
		view.draw_arc(view.risen(view._shown(player)), player.held.reach, 0, TAU, 64, Color(METAL, 0.35 + 0.25 * sin(now * 16.0)), 4.0)
	var age := _stroke_age()
	if age >= 0.0:
		var at: Vector2 = view.risen(view._shown(player))
		if age < 0.09:
			var glow := Color(METAL, 0.20 * (1.0 - age / 0.12))
			if _stroke[4] >= TAU:  # a wedge that goes all the way round cannot be drawn
				view.draw_circle(at, _stroke[3], glow)
			else:
				view.draw_colored_polygon(_wedge(at, _stroke[1], 0.0, _stroke[3], _stroke[4]), glow)
		RenderingServer.canvas_item_add_triangle_array(view.get_canvas_item(), _order, stroke_strip(at, age), PackedColorArray([METAL]), _places, PackedInt32Array(), PackedFloat32Array(), STROKE.get_rid())
		if _stroke[5]:
			_draw_tines(at, age)


## Where the spray hurts, as it is shown.
func spray_area(player: Node2D) -> PackedVector2Array:
	return _wedge(view.risen(view._shown(player)), player.aim, 22.0, player.spray_reach(), player.spray_arc())


func _wedge(at: Vector2, way: Vector2, near: float, reach: float, arc: float) -> PackedVector2Array:
	var points := PackedVector2Array([at] if near == 0.0 else [at + way.rotated(arc / 2.0) * near, at + way.rotated(-arc / 2.0) * near])
	for i in 13:
		points.append(at + way.rotated(lerpf(-arc / 2.0, arc / 2.0, i / 12.0)) * reach)
	return points


## How far on the stroke is, without the moment it stands still. Below 0: there is none.
func _stroke_age() -> float:
	if _stroke.is_empty():
		return -1.0
	var age: float = view.clock - _stroke[0]
	if age > TICK * 2.5:
		age = maxf(age - _stroke[2], TICK * 2.5)
	return age if age < STROKE_TIME else -1.0


## A strip bent round him, its outer and its inner edge in turns. The outer one is exactly how far the tool reaches.
## The rake's is there all at once, and then comes in towards him.
func stroke_strip(at: Vector2, age: float) -> PackedVector2Array:
	var half: float = _stroke[4] / 2.0
	var lead := minf(0.5 + age / TICK * 0.27, 1.0)
	var tail := pow(clampf((age - 0.055) / (STROKE_TIME - 0.055), 0.0, 1.0), 1.4) * 0.97
	var reach: float = _stroke[3]
	var deep := minf(DEEP, reach * 0.8) * (1.0 - 0.65 * tail)
	if _stroke[5]:
		reach = _raked_to(age)
		deep = 40.0
		lead = 1.0
		tail = 0.0
	var points := PackedVector2Array()
	for i in STEPS + 1:
		var side: Vector2 = _stroke[1].rotated(lerpf(half, -half, lerpf(tail, lead, float(i) / STEPS)))
		points.append(at + side * reach)
		points.append(at + side * (reach - deep))
	return points


## How far out the teeth of the rake are.
func _raked_to(age: float) -> float:
	return lerpf(_stroke[3], 56.0, smoothstep(0.05, STROKE_TIME, age))


## The furrows it leaves, from the edge of its reach to where the teeth are now.
func _draw_tines(at: Vector2, age: float) -> void:
	var fades := 1.0 - 0.7 * smoothstep(0.1, STROKE_TIME, age)
	for i in TINES:
		var side: Vector2 = _stroke[1].rotated(lerpf(-0.5, 0.5, (i + 0.5) / TINES) * _stroke[4])
		view.draw_line(at + side * _stroke[3], at + side * (_raked_to(age) - 24.0), Color(SOIL.darkened(0.35), 0.75 * fades), 6.0)
		view.draw_line(at + side * (_raked_to(age) + 8.0), at + side * (_raked_to(age) - 34.0), Color(SPARK, 0.9 * fades), 4.0)


## Over the bodies, in the coordinates of the screen: drops, soil, splashes and stars. `behind`: those that pass behind whoever is sprayed.
func _draw_things(behind: bool) -> void:
	var now: float = view.clock
	var laid: Transform2D = view.laid
	if not behind and view.world.player.spraying:
		_draw_spurt(view.world.player)
	for thing in _flying:
		if thing.behind != behind:
			continue
		var age := clampf((now - thing.born) / thing.lives, 0.0, 1.0)
		var at := laid * thing.from.lerp(thing.to, age) - Vector2(0, lerpf(thing.high + view.lift_at(thing.from), thing.low + view.lift_at(thing.to), age) + thing.rises * 4.0 * age * (1.0 - age))
		var size := thing.size
		if thing.lands == "body":
			size *= 0.75 + 0.35 * age - 0.4 * smoothstep(0.6, 1.0, age)
		elif thing.lands == "ground":
			size *= 0.75 + 0.35 * age
		else:
			size *= 1.0 - 0.45 * smoothstep(0.6, 1.0, age)
		if thing.spins != 0.0:
			view.draw_set_transform(at, thing.spins * (now - thing.born) + thing.size, Vector2(size, size))
			view.draw_texture_rect_region(INK, CLOD, thing.cell, thing.color)
			continue
		var way := laid.basis_xform(thing.to - thing.from) - Vector2(0, thing.low - thing.high + thing.rises * 4.0 * (1.0 - 2.0 * age))
		if thing.beside != 0.0:
			at.x += thing.beside * (1.0 - age * age * age)
			way.x -= thing.beside * 3.0 * age * age
		view.draw_set_transform(at, way.angle(), Vector2(size * 1.18, size))
		view.draw_texture_rect_region(INK, DROP, thing.cell, thing.color)
	for burst: Array in _bursts:
		var age: float = now - burst[0]
		if age < 0.0 or burst[9] != behind:
			continue
		var size: float = burst[5]
		if burst[1].size() == 1:  # a star: there at once, and it shrinks to a point
			size *= [0.8, 1.0, 1.0, 0.72, 0.45][mini(int(age / TICK), 4)]
		_put(burst[1][mini(int(age / burst[2]), burst[1].size() - 1)], Transform2D(burst[7], Vector2(size, size), 0.0, view.iso(burst[3]) - Vector2(0, burst[4])), burst[6], burst[8])
	view.draw_set_transform_matrix(Transform2D.IDENTITY)


## At the nozzle it is one mass still: a great gulp at first, then as much as the stream needs.
func _draw_spurt(player: Node2D) -> void:
	var way: Vector2 = view.iso(player.aim)
	var long := lerpf(118.0, 46.0, smoothstep(0.05, 0.16, view.clock - _began)) * lerpf(0.55, 1.0, way.length() / 1.414)
	var frame := int(view.clock * 20.0)
	var at: Vector2 = view.iso(view._shown(player) + player.aim * 19.0) + Vector2(_beside, -HAND)
	_put(SPURTS[frame % 2], Transform2D(way.angle(), Vector2(long, long * (1.0 if frame % 4 < 2 else -1.0)), 0.0, at + way.normalized() * long * 0.5), TEA)


## Whoever has died goes up in a few small puffs, behind what is left of them.
func _draw_smoke(smoke: Array) -> void:
	var age: float = view.clock - smoke[0]
	if age < 0.0:
		return
	var size: float = smoke[3] * (minf(0.6 + age * 9.0, 1.0) - 0.55 * smoothstep(0.12, 0.25, age))  # it goes by shrinking: torn rings look like birds
	_put(PUFFS[0], Transform2D(smoke[5], Vector2(size, size), 0.0, view.iso(smoke[1]) - Vector2(0, smoke[2] + 40.0 * age)), smoke[4])
	view.draw_set_transform_matrix(Transform2D.IDENTITY)


## Struck, thrown, pressed together. Then it bursts and is a heap.
func _draw_ghost(ghost: Dictionary) -> void:
	var age: float = view.clock - ghost.born
	var down := smoothstep(0.07, 0.15, age)  # not flat: it has to stay who it was
	view.stretch = Vector2(lerpf(0.80, 1.20, down), lerpf(1.20, 0.68, down))
	var tint := Color(1.8, 1.6, 1.5) if age < TICK * 2.5 else Color.WHITE.lerp(ghost.color.lightened(0.3), 0.6 * down)
	view._draw_character(ghost.kind, ghost.at.lerp(ghost.to, smoothstep(0.03, 0.12, age)), ghost.seen, "hurt", clampf(age / 0.19, 0.0, 0.99), tint, ghost.color, ghost.radius * 2.2, 0.0, 0.0, ghost.size)
	view.stretch = Vector2.ONE
