extends RefCounted
## The last fight is interrupted, once: when a third of your health is gone, Gerald walks in, lifts his bowler and takes a
## cross out from under it. Until the hat is back on nobody else moves and nobody is hurt, except the Count: it costs him a
## third of all the health he ever had, but never the last of it. Then Gerald leaves, and the fight goes on around him.

const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")

const READ := 1.6  # if the blow that calls him in was a killing one: so many seconds to read what saved you
const LOST := 1.0 / 3.0  # of your health
const BURN := 1.0 / 3.0  # of his
const WALK := 2.5  # seconds he takes to come in: calm, but nobody wants to wait, and his hum is as long
const SLOWEST := 120.0  # if he has not far to go
const PACE := 210.0  # on his way out
const TIMES := {"hat": 0.9, "cross": 1.1, "burn": 1.5, "after": 0.7}  # seconds, in this order
const GRACE := 1.0  # nothing that was in the air hits you in the first moment after it

var world: Node2D
var stage := ""  # "", "walk", one of TIMES, "leave" or "done"
var clock := 0.0  # seconds in this stage
var age := 0.0  # and in all
var pos := Vector2.ZERO
var stand := Vector2.ZERO  # where he stops
var facing := Vector2.RIGHT
var _way := Curve2D.new()  # from the gate to there
var _pace := SLOWEST
var _line := ""  # about him, for you to read, once you have read what else has just happened
var _began_with := -1.0  # your health when the fight began


func _init(new_world: Node2D) -> void:
	world = new_world


## Returns whether everything else has to wait.
func run(delta: float) -> bool:
	if stage == "done":
		return false
	if stage == "":
		if not _is_due():
			return false
		_begin()
	clock += delta
	age += delta
	if _line != "" and (age > READ or not world.player.news.begins_with("Stubborn Mold") or world.player.news_left <= 0.0):
		world.player.tell(_line)
		_line = ""
	match stage:
		"walk":
			_walk(clock * _pace, 1.0)
			if clock * _pace >= _way.get_baked_length():
				facing = pos.direction_to(world.boss.position)
				_switch("hat")
				world.boss.order = "Who let the vegetable in?"
		"leave":
			var left := _way.get_baked_length() - clock * PACE
			_walk(maxf(left, 0.0), -1.0)
			if left <= 0.0:
				_switch("done")
		_:
			if clock >= TIMES[stage]:
				_next()
	return holds()


## While this is so, nobody else moves.
func holds() -> bool:
	return stage == "walk" or TIMES.has(stage)


## Nobody is hurt while it lasts, nor in the first moment after it.
func spares() -> bool:
	return holds() or (stage == "leave" and clock < GRACE)


## In the picture at all.
func is_here() -> bool:
	return stage == "leave" or holds()


## How far he is gone from the gate, 0 to 1 over his first few steps: there he comes into the picture and leaves it.
func there() -> float:
	return clampf((_way.get_closest_offset(pos) if is_here() else 0.0) / 60.0, 0.0, 1.0)


func _is_due() -> bool:
	if not is_instance_valid(world.boss) or not world.boss.awake:
		return false
	var boss: Node2D = world.boss
	var player: Node2D = world.player
	if _began_with < 0.0:
		_began_with = player.hp
	return boss.mode != "enter" and boss.hp > 0.0 and player.seed_left <= 0.0 and player.hp < _began_with and player.hp <= player.max_hp() * (1.0 - LOST) + 0.001


func _begin() -> void:
	var boss: Node2D = world.boss
	boss.interrupt()
	_find_way()
	_switch("walk")
	facing = pos.direction_to(stand)
	boss.order = "I am eating."
	world.shake = 0.0
	if world.gerald_hit or Ledger.last.get("hit_gerald", false):
		_line = "Gerald. After everything you did to him."
	else:
		_line = "It is Gerald. He was not invited either."


func _next() -> void:
	match stage:
		"hat":
			_switch("cross")
			world.boss.order = "Put that away. We are at table."
		"cross":
			_switch("burn")
			world.boss.burn(BURN)
			world.shake = 14.0
			world.boss.order = "NOT THE SILVER!"
		"burn":
			_switch("after")
			world.boss.order = ""
		"after":
			_switch("leave")


func _switch(new_stage: String) -> void:
	stage = new_stage
	clock = 0.0


func _walk(far: float, way: float) -> void:
	var before := pos
	pos = _way.sample_baked(minf(far, _way.get_baked_length()))
	if pos != before:
		facing = before.direction_to(pos)


## Beside the Count, where nobody stands, on the side of the gate; and the way there.
func _find_way() -> void:
	var level: Level = world.level
	var boss: Node2D = world.boss
	var court: Dictionary = level.places[1] if level.places.size() > 1 else {}
	var gate: Vector2 = level.slide(boss.position, Vector2(-400, 0), 20.0)
	if not court.is_empty() and not court.doors.is_empty():
		gate = Level.middle(court.doors[court.doors.size() / 2])
	var best := INF
	stand = level.slide(boss.position, boss.position.direction_to(gate) * (boss.stats.radius + 80.0), 14.0)
	for i in 16:
		var at: Vector2 = boss.position + Vector2.from_angle(TAU * i / 16.0) * (boss.stats.radius + 80.0)
		var far := at.distance_to(gate)
		if far < best and not level.blocked(at, 20.0) and at.distance_to(world.player.position) > 80.0:
			best = far
			stand = at
	_way = Curve2D.new()
	_way.add_point(gate)
	for step in level.paths.get_point_path(Level.tile_of(gate), Level.tile_of(stand)).slice(1, -1):
		_way.add_point(step)
	_way.add_point(stand)
	_pace = maxf(SLOWEST, _way.get_baked_length() / WALK)
	pos = gate
