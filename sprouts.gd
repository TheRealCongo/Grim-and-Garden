extends RefCounted
## What has grown on him and does something out there: hot gobs, a flower bed, vermin in the air, quills, teeth. player.gd says when,
## this says what then. One of these belongs to each world; what he carries from one to the next (quills) is his own.

const Strength := preload("res://strength.gd")
const Sound := preload("res://sound.gd")

const OUT := 220.0  # Boiling Over: so far a gob flies, and the wave
const GOB_SPEED := 520.0
const GOB_RADIUS := 14.0
const PUDDLE := 55.0
const PUDDLE_TIME := 3.0
const WAVE_ARC := deg_to_rad(110.0)
const WAVE_EVERY := 3  # swings without letting go

const WHISTLE := 150.0  # Slow Puncture blows them back from so near
const WHISTLE_FAR := 130.0  # and so far

const LULL := 130.0  # Lullaby Caps: beside the corpse
const SNORE := 110.0  # and beside whoever snores
const NAP := 3.0

const SNAP := 105.0  # as far as the necks of the Snapdragons reach
const SNAP_EVERY := 1.0
const GRIP := 0.6

const BED := 52.0  # Unmade Bed
const BED_AFTER := 2.0  # seconds of lying that leave one
const BED_HOLDS := 1.0

const THROW_SPEED := 640.0  # Good Arm
const THROW_TIME := 0.6
const THROW_DAZE := 1.2

const TOW := [0.0, 90.0, 140.0, 140.0]  # Undertow: from so near the way he dashes
const SMALL := 20.0  # radius of what it can move at first
const HEAPED := 48.0  # they end up so far from him

const QUILL_REACH := 340.0  # Hedgehog's Grudge
const QUILL_SPEED := 680.0
const RECALL := 110.0

var world: Node2D
var gobs: Array[Dictionary] = []  # {pos, way, left}
var beds: Array[Dictionary] = []  # {pos, under}: who has been held since stepping in
var flights: Array[Dictionary] = []  # {enemy, way, left, bounces, harm, back, struck}: `harm` is what it takes when it lands
var quills: Array[Dictionary] = []  # {pos, way, left}
var _towed := []
var _snap_left := 0.0


func _init(the_world: Node2D) -> void:
	world = the_world


func run(delta: float) -> void:
	_run_gobs(delta)
	_run_flights(delta)
	_run_quills(delta)
	_run_beds()
	if world.player.grew("lullaby"):
		_lull(delta)


## Whoever can be thrown, held, dragged or put to sleep: no boss, no mini-boss, and nobody who is under the ground.
static func _is_game(enemy: Node2D) -> bool:
	return not enemy.is_heavy() and enemy.hp > 0.0 and not enemy.under and not enemy.thrown


## Whom teeth and quills go for, the nearest first.
func _prey(reach: float) -> Array:
	var at: Vector2 = world.player.position
	var prey: Array = world.enemies.filter(func(enemy): return enemy.position.distance_to(at) < reach + enemy.stats.radius and not enemy.get("asleep") and not enemy.get("buried") and not enemy.under and world.level.in_sight(at, enemy.position))
	prey.sort_custom(func(a, b): return a.position.distance_squared_to(at) < b.position.distance_squared_to(at))
	return prey


# ---------------------------------------------------------------- Boiling Over

## A swing with an overfull jar. `nth`: since he began swinging without a pause.
func slop(way: Vector2, nth: int) -> void:
	var player = world.player
	if player.tier("boiling") == player.TIERS and nth % WAVE_EVERY == 0:
		Sound.play("slop_wave", player.position)
		world.shake = maxf(world.shake, 6.0)
		for enemy in world.enemies.duplicate():
			if player._in_cone(way, enemy.position, enemy.stats.radius, OUT, WAVE_ARC) and not enemy.get("asleep"):
				enemy.hurt(Strength.now.wave * player.power(), way * 300.0)
		for turned: float in [-0.6, 0.0, 0.6]:
			_puddle(world.level.slide(player.position, way.rotated(turned) * 140.0, 10.0))
		return
	gobs.append({"pos": player.position + way * 30.0, "way": way, "left": (OUT - 30.0) / GOB_SPEED})


func _run_gobs(delta: float) -> void:
	for gob in gobs.duplicate():
		gob.left -= delta
		gob.pos += gob.way * GOB_SPEED * delta
		var hit := false
		for enemy in world.enemies.duplicate():
			if enemy.position.distance_to(gob.pos) < enemy.stats.radius + GOB_RADIUS and not enemy.get("buried") and not enemy.under:
				enemy.hurt(Strength.now.gob * world.player.power(), gob.way * 60.0)
				hit = true
				break
		if hit or gob.left <= 0.0 or world._stops_dart(gob.pos):
			gobs.erase(gob)
			Sound.play("gob_lands", gob.pos)
			if world.player.tier("boiling") > 1:
				_puddle(gob.pos)


func _puddle(at: Vector2) -> void:
	world.clouds.append({"pos": at, "radius": PUDDLE, "left": PUDDLE_TIME, "dps": Strength.now.puddle * world.player.power(), "hurts": "vermin", "steam": true})


# ---------------------------------------------------------------- Slow Puncture

## A blow has gone into the waistcoat, and the wind comes out of it.
func whistle(attacker: Node2D) -> void:
	var player = world.player
	Sound.play("puncture", player.position)
	if player.tier("puncture") < 2:
		return
	for enemy in world.enemies:
		if enemy.position.distance_to(player.position) < WHISTLE + enemy.stats.radius and _is_game(enemy):
			enemy.shove(player.position.direction_to(enemy.position), WHISTLE_FAR)
	if player.tier("puncture") == player.TIERS and not player.lying:
		player.blown(attacker.position.direction_to(player.position) if attacker != null else -player.facing)


# ---------------------------------------------------------------- playing dead

## Every step he lies there.
func lie(delta: float) -> void:
	_snap_left -= delta
	var heads: int = mini(world.player.tier("snapdragons"), 2)
	if heads == 0 or _snap_left > 0.0:
		return
	var prey := _prey(SNAP)
	if prey.is_empty():
		return
	_snap_left = SNAP_EVERY
	Sound.play("flower_bites", world.player.position)
	for i in heads:  # with only one to bite, both bite that one
		var enemy: Node2D = prey[mini(i, prey.size() - 1)]
		if enemy.hp <= 0.0:
			continue
		enemy.hurt(Strength.now.bite * world.player.power(), Vector2.ZERO)
		if world.player.tier("snapdragons") == world.player.TIERS and enemy.hp > 0.0:
			enemy.hold(GRIP)


## Lullaby Caps: whoever stands about beside a corpse gets heavy eyes, and at the last tier beside whoever snores as well.
func _lull(delta: float) -> void:
	var player = world.player
	var need: float = player.by_tier("lullaby", INF, 3.0, 2.0, 2.0)
	var snorers: Array = world.enemies.filter(func(enemy): return enemy.sleep_left > 0.0) if player.tier("lullaby") == player.TIERS else []
	for enemy in world.enemies:
		if enemy.rested_left > 0.0 or not _is_game(enemy):
			continue
		var rings: bool = world.pairs.on("appointment") and not world.bell.is_empty() and player.tier("lullaby") >= player.JOINS_IN and enemy.position.distance_to(world.bell.pos) < LULL + enemy.stats.radius
		var tired: bool = rings or player.looks_dead() and enemy.position.distance_to(player.position) < LULL + enemy.stats.radius \
				or snorers.any(func(other): return other.position.distance_to(enemy.position) < SNORE + enemy.stats.radius)
		enemy.drowsy = enemy.drowsy + delta if tired else maxf(enemy.drowsy - delta, 0.0)
		if enemy.drowsy >= need:
			enemy.doze(NAP)


# ---------------------------------------------------------------- Unmade Bed

func make_bed(at: Vector2) -> void:
	beds.append({"pos": at, "under": []})
	while beds.size() > mini(world.player.tier("unmade_bed"), 2):
		beds.pop_front()


func in_bed(at: Vector2) -> bool:
	return beds.any(func(bed): return bed.pos.distance_to(at) < BED)


func _run_beds() -> void:
	for bed in beds:
		bed.under = bed.under.filter(func(enemy): return is_instance_valid(enemy) and enemy.position.distance_to(bed.pos) < BED + 40.0)
		for enemy in world.enemies:
			if enemy not in bed.under and enemy.position.distance_to(bed.pos) < BED and _is_game(enemy):
				bed.under.append(enemy)
				enemy.hold(BED_HOLDS)
				Sound.play("bed_holds", enemy.position)


# ---------------------------------------------------------------- Good Arm

## The shovel meets somebody in full flight: off he goes, where the pointer is. False if he was not flying, or is too much of a somebody.
func throw(enemy: Node2D, way: Vector2, blow: float) -> bool:
	var again := flights.filter(func(flight): return flight.enemy == enemy)
	if not again.is_empty():
		if not again[0].back:
			return true  # he is on his way already
		flights.erase(again[0])
		enemy.thrown = false
		enemy.hurt(again[0].harm, Vector2.ZERO, true)
		if enemy.hp <= 0.0:
			return true
	elif not enemy.is_rushing() or not _is_game(enemy):
		return false
	enemy.hold(0.0)
	enemy.thrown = true
	flights.append({"enemy": enemy, "way": way, "left": THROW_TIME, "bounces": int(world.player.tier("good_arm") > 1), "harm": blow + Strength.now.thrown * world.player.power(), "back": false, "struck": [enemy]})
	Sound.play("arm_throws", enemy.position)
	world.shake = maxf(world.shake, 5.0)
	return true


func _run_flights(delta: float) -> void:
	for flight in flights.duplicate():
		var enemy = flight.enemy
		if not is_instance_valid(enemy) or enemy.hp <= 0.0:
			flights.erase(flight)
			continue
		flight.left -= delta
		if flight.back:
			flight.way = enemy.position.direction_to(world.player.position)
		var step: Vector2 = flight.way * THROW_SPEED * delta
		var wall: bool = world.level.blocked(enemy.position + step, 14.0)
		if wall and flight.bounces > 0 and not world.pairs.on("nailed"):
			flight.bounces -= 1
			flight.way = _off_the_wall(enemy.position, step)
			flight.struck = [enemy]
			flight.left = maxf(flight.left, THROW_TIME / 2.0)
			Sound.play("shovel_wood", enemy.position)
			continue
		if not wall:
			enemy.position += step
		elif not flight.has("carried") and world.pairs.on("nailed"):
			flights.erase(flight)
			enemy.thrown = false
			Sound.play("shovel_wood", enemy.position)
			enemy.hurt(flight.harm, Vector2.ZERO, true)
			if enemy.hp > 0.0:
				enemy.daze(world.pairs.NAILED)
			continue
		for other in world.enemies.duplicate():
			if other not in flight.struck and not other.get("asleep") and not other.get("buried") and other.position.distance_to(enemy.position) < other.stats.radius + enemy.stats.radius:
				flight.struck.append(other)
				if flight.has("carried"):
					world.pairs.pay(other, Strength.now.thrown * world.player.power(), flight.way * 260.0)
				else:
					other.hurt(Strength.now.thrown * world.player.power(), flight.way * 260.0, true)
		if not wall and flight.left > 0.0 and not (flight.back and enemy.position.distance_to(world.player.position) < HEAPED):
			continue
		if world.player.tier("good_arm") == world.player.TIERS and not flight.back and not flight.has("carried"):
			flight.back = true
			flight.left = THROW_TIME * 1.5
			flight.struck = [enemy]
			continue
		flights.erase(flight)
		enemy.thrown = false
		enemy.daze(THROW_DAZE)
		enemy.hurt(flight.harm, Vector2.ZERO, not flight.has("carried"))


func _off_the_wall(at: Vector2, step: Vector2) -> Vector2:
	var flat: bool = world.level.blocked(at + Vector2(step.x, 0), 14.0)
	var steep: bool = world.level.blocked(at + Vector2(0, step.y), 14.0)
	return Vector2(-step.x if flat or not steep else step.x, -step.y if steep or not flat else step.y).normalized()


# ---------------------------------------------------------------- dashing

## A dash begins: whatever quills he has go for whoever is near, and all round if nobody is.
func set_off() -> void:
	var player = world.player
	_towed.clear()
	if player.quills == 0:
		return
	Sound.play("quills_out", player.position)
	var prey := _prey(QUILL_REACH)
	for i in player.quills:
		var way := Vector2.from_angle(TAU * i / player.quills)
		if not prey.is_empty():  # each takes one, then they begin again a little to its left, a little to its right
			var nth: int = i / prey.size()
			way = player.position.direction_to(prey[i % prey.size()].position).rotated(0.03 * ((nth + 1) / 2) * (1 if nth % 2 == 0 else -1))
		quills.append({"pos": player.position, "way": way, "left": QUILL_REACH / QUILL_SPEED})
	player.quills = 0


## Every step of a dash.
func pass_by() -> void:
	var player = world.player
	var reach: float = TOW[player.tier("undertow")]
	for enemy in world.enemies.duplicate():
		var gap: float = enemy.position.distance_to(player.position) - enemy.stats.radius
		if enemy.quills > 0 and gap < RECALL:
			var harm: float = enemy.quills * Strength.now.quill * player.power()
			enemy.quills = 0
			Sound.play("quills_back", enemy.position)
			enemy.hurt(harm, enemy.position.direction_to(player.position) * 160.0)
		if gap < reach and enemy not in _towed and _is_game(enemy) and (player.tier("undertow") > 1 or enemy.stats.radius <= SMALL):
			_towed.append(enemy)


## And its end: whoever was near the way comes along.
func pull_up() -> void:
	var player = world.player
	var heard := false  # one rustle for all of them
	for enemy in _towed:
		if is_instance_valid(enemy) and _is_game(enemy):
			if not heard:
				heard = true
				Sound.play("undertow", player.position)
			if player.tier("undertow") == player.TIERS:
				enemy.daze(1.0)
			else:
				enemy.hold(0.3)
			enemy.shove(enemy.position.direction_to(player.position), maxf(enemy.position.distance_to(player.position) - HEAPED, 0.0))
	_towed.clear()


func _run_quills(delta: float) -> void:
	for quill in quills.duplicate():
		quill.left -= delta
		quill.pos += quill.way * QUILL_SPEED * delta
		if quill.left <= 0.0 or world._stops_dart(quill.pos):
			quills.erase(quill)
			continue
		for enemy in world.enemies.duplicate():
			if enemy.position.distance_to(quill.pos) < enemy.stats.radius + 8.0 and not enemy.get("asleep") and not enemy.get("buried") and not enemy.under:
				quills.erase(quill)
				enemy.hurt(Strength.now.quill * world.player.power(), quill.way * 80.0)
				if world.player.tier("hedgehog") == world.player.TIERS:
					enemy.quills += 1
				break
