extends RefCounted
## What two things on him do together and neither does alone: the ten pairs of 1.3. player.gd and world.gd say when, this says what then.
## None of them sets off another one, none takes mulch, and what they do to a boss goes through pay().

const Content := preload("res://content.gd")
const Strength := preload("res://strength.gd")
const Sound := preload("res://sound.gd")
const Progress := preload("res://progress.gd")
const Tools := preload("res://tools.gd")
const Sprouts := preload("res://sprouts.gd")

const PURSE := 0.5  # seconds: so much of the most they may do to a boss can come at once
const MOST_ALONG := 5  # Carried Along: so many circle him
const ALONG_TIME := 4.0
const ALONG_ROOM := 60.0  # so far from him
const ALONG_TURN := 5.0  # radians per second
const MEET := 220.0  # so far ahead of him their ways cross again
const MOURNED := 3.0  # Convincing
const HAUNT_TIME := 3.0
const HAUNT_REACH := 420.0
const HAUNT_FAR := 420.0
const BRAWL_TIME := 4.0  # Wrong Side of the Bed
const BRAWL_REACH := 240.0  # so near him they wake
const BRAWL_EVERY := 0.7
const NAILED := 4.0

var world: Node2D
var along: Array[Dictionary] = []  # {enemy or dart, turn, left}: who circles him
var brawls: Array[Dictionary] = []  # {enemy, left, bite}: woken in a foul temper
var _purses := {}  # boss or mini-boss: [what may still be done to it, when that was]
var _snap_left := 0.0


func _init(the_world: Node2D) -> void:
	world = the_world


func on(id: String) -> bool:
	return id in world.player.synergies


## What else can be one half: what he carries, wares he has bought and the tool in his hands.
static func halves(player: Node2D, held: Array) -> Array:
	return held + ["crust", "fall"].filter(func(ware): return player.perk(ware) > 0) + [player.held.get("id", "")]


## Any one of `need` will do. A growth joins in from its second tier.
static func has_half(need: Variant, growing: Dictionary, all: Array, joins: int) -> bool:
	return (need if need is Array else [need]).any(func(id): return id in all or growing.get(id, 0) >= joins)


static func name_of(id: String) -> String:
	for list: Dictionary in [Content.MUTATIONS, Content.RELICS, Content.CURSED, Progress.UPGRADES, Tools.TOOLS]:
		if list.has(id):
			return list[id].name
	return id


## All pairs together hurt a boss or mini-boss no more than so much a second. The rest is lost.
func pay(enemy: Node2D, harm: float, knock := Vector2.ZERO) -> void:
	if enemy.is_heavy():
		var most: float = Strength.now.purse * world.player.power()
		var purse: Array = _purses.get(enemy, [most * PURSE, world.time])
		var there := minf(purse[0] + most * (world.time - purse[1]), most * PURSE)
		harm = minf(harm, there)
		_purses[enemy] = [there - harm, world.time]
	if harm > 0.0:
		enemy.hurt(harm, knock)


func run(delta: float) -> void:
	if on("appointment") and not world.bell.is_empty():
		_serve(delta)
	_run_along(delta)
	_run_brawls(delta)


# ---------------------------------------------------------------- By Appointment

## The heads bite at the bell as well. The caps are in sprouts.gd: they ask where a corpse, or a bell, is.
func _serve(delta: float) -> void:
	_snap_left -= delta
	var player = world.player
	if player.tier("snapdragons") < player.JOINS_IN or _snap_left > 0.0:
		return
	var at: Vector2 = world.bell.pos
	var prey: Array = world.enemies.filter(func(enemy): return enemy.position.distance_to(at) < Sprouts.SNAP + enemy.stats.radius and _can_be_hit(enemy) and world.level.in_sight(at, enemy.position))
	if prey.is_empty():
		return
	prey.sort_custom(func(a, b): return a.position.distance_squared_to(at) < b.position.distance_squared_to(at))
	_snap_left = Sprouts.SNAP_EVERY
	Sound.play("flower_bites", at)
	for enemy in prey.slice(0, 2):
		pay(enemy, Strength.now.bite * player.power())


static func _can_be_hit(enemy: Node2D) -> bool:
	return enemy.hp > 0.0 and not enemy.get("asleep") and not enemy.get("buried") and not enemy.under


# ---------------------------------------------------------------- The Empty Coat

func burst_coat(at: Vector2) -> void:
	var player = world.player
	Sound.play("truffle_burst", at)
	world.shake = maxf(world.shake, 8.0)
	var reach: float = player.WAKE_REACH * player.by_tier("pumpkin", 1.0, 1.0, 1.25, 1.5)
	world.clouds.append({"pos": at, "radius": reach, "left": 0.25, "dps": 0.0, "hurts": "vermin"})
	for enemy in world.enemies.duplicate():
		if enemy.position.distance_to(at) < reach + enemy.stats.radius and _can_be_hit(enemy):
			pay(enemy, Strength.now.wake[player.tier("pumpkin")] * player.power(), at.direction_to(enemy.position) * 400.0)


# ---------------------------------------------------------------- Carried Along

## Every step of a dash: small vermin he goes through come along.
func pass_by() -> void:
	for enemy in world.enemies:
		if along.size() < MOST_ALONG and Sprouts._is_game(enemy) and enemy.stats.radius <= Sprouts.SMALL and enemy.position.distance_to(world.player.position) < enemy.stats.radius + world.player.RADIUS + 12.0:
			enemy.hold(0.0)
			enemy.thrown = true
			_take_along({"enemy": enemy})


## A thorn or spore he dashes through. False when there is no room for it.
func catch_dart(dart: Dictionary) -> bool:
	if not on("carried") or along.size() >= MOST_ALONG:
		return false
	_take_along({"dart": dart})
	return true


func _take_along(who: Dictionary) -> void:
	Sound.play("spore_bounce", world.player.position)
	along.append(who.merged({"turn": TAU * along.size() / MOST_ALONG, "left": ALONG_TIME}))


func _run_along(delta: float) -> void:
	for one in along.duplicate():
		one.left -= delta
		one.turn += ALONG_TURN * delta
		var at: Vector2 = world.level.slide(world.player.position, Vector2.from_angle(one.turn) * ALONG_ROOM, 10.0)
		if one.has("dart"):
			one.dart.pos = at
			if one.left <= 0.0:
				along.erase(one)
			continue
		var enemy = one.enemy
		if not is_instance_valid(enemy) or enemy.hp <= 0.0:
			along.erase(one)
			continue
		enemy.position = at
		if one.left <= 0.0 or world.player.seed_left > 0.0:
			along.erase(one)
			enemy.thrown = false
			enemy.daze(0.6)


## He swings: off they go, all of them where he points.
func let_loose(way: Vector2) -> void:
	for i in along.size():
		var one := along[i]
		var to := way.rotated((i - (along.size() - 1) / 2.0) * 0.12)
		if one.has("dart"):
			one.dart.merge({"pos": world.player.position + to * 30.0, "way": to, "left": 1.6, "owner": world.player, "through": false, "dashed": true}, true)
			world.darts.append(one.dart)
		elif is_instance_valid(one.enemy) and one.enemy.hp > 0.0:
			world.sprouts.flights.append({"enemy": one.enemy, "way": one.enemy.position.direction_to(world.player.position + to * MEET), "left": Sprouts.THROW_TIME, "bounces": 0, "harm": Strength.now.thrown * world.player.power(), "back": false, "struck": [one.enemy], "carried": true})
	if not along.is_empty():
		Sound.play("shell_batted", world.player.position)
	along.clear()


# ---------------------------------------------------------------- the rest

## Help Wanted: somebody climbs out of every pot he smashes.
func hire(at: Vector2) -> void:
	if world.allies.filter(func(ally): return ally.has("turnip")).size() < 3:
		world.allies.append({"pos": at, "left": world.player.VOLUNTEER_TIME, "bite": 0.0, "turnip": true})
		Sound.play("turnip_up", at)


## The Second Funeral: while he flies about as a seed, the body goes on without him.
func bury(at: Vector2, time: float) -> void:
	world.allies.append({"pos": at, "left": time, "bite": 0.0, "body": true})


## Convincing: the Mold has just saved him, and nobody believes it.
func pass_away() -> void:
	world.player.mourned_left = MOURNED
	for enemy in world.enemies:
		if not enemy.is_heavy() and enemy.alert:
			enemy.alert = false
			enemy.unseen = 0.0
			enemy.windup_left = 0.0
			enemy.rush_left = 0.0
			enemy.search_left = enemy.SEARCH_TIME


## The Haunting: whoever sees the dead get up runs.
func haunt(at: Vector2) -> void:
	Sound.play("wheeze_puff", at)
	for enemy in world.enemies:
		if not enemy.is_heavy() and enemy.stats.sighted and enemy.sleep_left <= 0.0 and enemy.position.distance_to(at) < HAUNT_REACH and world.level.in_sight(enemy.position, at):
			enemy.rush_left = 0.0
			enemy.lure(world.level.slide(enemy.position, at.direction_to(enemy.position) * HAUNT_FAR, 20.0), HAUNT_TIME)


## Wrong Side of the Bed: he gets up, and whoever is asleep or caught beside him gets up as well, badly.
func wake_up(at: Vector2) -> void:
	for enemy in world.enemies:
		var caught: bool = world.sprouts.beds.any(func(bed): return enemy in bed.under) and enemy.recover_left > 0.0
		if (enemy.sleep_left > 0.0 or caught) and Sprouts._is_game(enemy) and enemy.position.distance_to(at) < BRAWL_REACH:
			enemy.sleep_left = 0.0
			enemy.recover_left = 0.0
			brawls.append({"enemy": enemy, "left": BRAWL_TIME, "bite": BRAWL_EVERY / 2.0})
	if not brawls.is_empty():
		Sound.play("mold_tears", at)


func _run_brawls(delta: float) -> void:
	for brawl in brawls.duplicate():
		brawl.left -= delta
		brawl.bite -= delta
		var enemy = brawl.enemy
		if brawl.left <= 0.0 or not is_instance_valid(enemy) or enemy.hp <= 0.0:
			brawls.erase(brawl)
			continue
		var foe: Node2D = null
		for other in world.enemies:
			if other != enemy and _can_be_hit(other) and other.position.distance_to(enemy.position) < (foe.position.distance_to(enemy.position) if foe != null else HAUNT_REACH):
				foe = other
		if foe == null:
			continue
		enemy.lure(foe.position, 0.2)
		if brawl.bite <= 0.0 and enemy.position.distance_to(foe.position) < enemy.stats.radius + foe.stats.radius + 20.0:
			brawl.bite = BRAWL_EVERY
			enemy.act = "attack"
			enemy.act_left = enemy.ACT_TIME
			pay(foe, Strength.now.brawl * world.player.power())
