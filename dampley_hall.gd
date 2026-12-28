extends "res://dungeon.gd"
## The rules of Dampley Hall: no door here opens for an undertaker. Pull a bell rope, and a servant walks to the door it belongs to and holds
## it open. Pull the night cord of a wing, and its servants go to bed. With both wings asleep his lordship's own door stands open:
## dampley.gd. The map is house_level.gd.

const Servant := preload("res://servant.gd")
const Dampley := preload("res://dampley.gd")

const HOLDS := 3.0  # seconds a door stays open
const RELAY_HOLDS := 4.0  # there he has three ropes to strike and three doors to reach
const ONWARD := 0.8  # so long he stands there if somebody else has rung already
const PATIENCE := 10.0  # after that nobody comes any more
const SHOWS := 2.0  # seconds from the pull that its door has an outline
const UNSEEN := 420.0
const TURNS := 2.5  # seconds between the blows of two coats: staff takes turns
const TONES := {"red": 1, "blue": 2, "gold": 3, "green": 4, "plum": 1, "ivory": 2, "turquoise": 3, "pink": 4}  # which bell is hung over a door of that colour
const FOLK := {"": [["tailcoat"]], "kitchen": [["teapot"], ["teapot", "tailcoat"]], "attic": [["heapling", "heapling"], ["tailcoat"], ["heapling", "heapling", "heapling"]]}
const ROOM_EACH := 55.0

var calls: Array[Dictionary] = []  # {gate, left, by}
var staff: Array = []  # one for each of level.hooks, null while he is dead
var open_left := {}  # gate -> seconds
var shows := {}  # gate -> seconds one still sees whose bell that was
var kept := {}  # gate -> true: it stays open
var bedroom := Rect2i()
var passed := false  # somebody has been through a door. Until then no coat on the staff lays hands on him: nobody is to learn that one kills them for the way on
var _rung := false
var _pulled := {}  # {what, left}: the rope he has in his hand, and how long until it gives
var _idle := 0.0  # seconds a rope has been calling in the first room
var _another := false  # a coat has died: only a ring brings the next
var _struck_at := -INF
var _hired := {}  # hooks somebody has come off already


func furnish() -> void:
	var level: RefCounted = world.level
	entrance = level.start
	bedroom = level.spots.filter(func(spot): return spot.role == "last")[0].room
	heart = meet()
	for i in level.hooks.size():
		staff.append(null)
		_hire(i)
	for rope: Dictionary in level.ropes:
		if level._steps(Level.tile_of(entrance))[level._row(rope.tile)] >= 0:
			rope.calls = "use"  # not pulled yet: after a while one line of text helps
	_fill_rooms(FOLK, ROOM_EACH)
	delve = Dampley.new()
	delve.setup("dampley", world)
	delve.harden(world.threat)
	world.enemies.append(delve)
	world.actors.add_child(delve)
	delve.settle()


## One coat after the other, whoever they are after. In the Bedroom his lordship says who does what. They smell him wherever he is, but staff does
## not lay hands on the dead: it stands round him and waits.
func must_wait(enemy: Node2D) -> bool:
	if enemy.kind != "tailcoat":
		return false
	if world.player.looks_dead():
		return true
	if in_bedroom():
		return false
	if world.time - _struck_at < TURNS:
		return true
	_struck_at = world.time
	return false


func _hire(index: int) -> void:
	var servant := Servant.new()
	servant.setup("tailcoat", world)
	servant.harden(world.threat)
	servant.worth = 0.0 if _hired.has(index) else WORTH  # only the first one leaves anything
	_hired[index] = true
	servant.hook = world.level.slide(Level.middle(world.level.hooks[index].tile), Vector2.ZERO, 19.0)
	servant.position = servant.hook
	servant.hang()
	staff[index] = servant
	world.enemies.append(servant)
	world.actors.add_child(servant)


## Where the three carpets meet, in the middle of the floor.
func meet() -> Vector2:
	return Level.middle(world.level.bed.meet)


## There his lordship stands and waits.
func before_bed() -> Vector2:
	return meet() + Vector2(world.level.bed.head) * 1.5 * Level.TILE


func in_bedroom() -> bool:
	return bedroom.has_point(Level.tile_of(world.player.position))


# ---------------------------------------------------------------- ropes and doors

## The nearest bell rope or night cord he can reach, if it still does anything. Of two side by side only that one shows its button: whoever
## presses twice does not ring the other one by mistake.
func usable() -> Dictionary:
	var prize := super()
	if not prize.is_empty():
		return prize
	var level: RefCounted = world.level
	var here: Vector2 = world.player.position
	var best := {}
	var least := REACH
	for thing: Dictionary in level.ropes + level.weights:
		var at := Level.middle(thing.tile) + Vector2(thing.get("wall", Vector2i.ZERO)) * 0.4 * Level.TILE
		var far: float = at.distance_to(here)
		if far < least and level.in_sight(here, Level.middle(thing.tile)):
			least = far
			best = {"kind": "rope", "pos": at, "what": thing}
	if best.is_empty() or best.what == _pulled.get("what") or not _does_something(best.what):
		return {}
	return best


func _does_something(thing: Dictionary) -> bool:
	if thing.has("gate"):
		return not kept.has(thing.gate) and not calls.any(func(call): return call.gate == thing.gate)
	return not thing.get("down", false)


## One press: he reaches up and tugs, and the bell rings at the tug, whatever happens to him meanwhile.
func use(thing: Dictionary) -> void:
	if thing.get("kind") != "rope":
		super(thing)
		return
	_pulled = {"what": thing.what, "left": world.player.TUG * world.player.TUG_AT}
	world.player.tug(thing.pos)


func _run_pull(delta: float) -> void:
	if _pulled.is_empty():
		return
	_pulled.left -= delta
	if _pulled.left > 0.0:
		return
	var thing: Dictionary = _pulled.what
	_pulled = {}
	thing.tugged = world.time
	if thing.has("gate"):
		ring(thing.gate)
	elif not thing.get("down", false):
		_send_to_bed(thing)


func ring(gate: int) -> void:
	_rung = true
	_idle = 0.0
	for rope: Dictionary in world.level.ropes:
		rope.erase("calls")
	Sound.play("rope_pulled", world.player.position)
	Sound.play("bell_calls_%d" % TONES[world.level.gates[gate].colour], _door(gate), 1.0, 0.35)  # once the wire has run there
	if not world.level.gates[gate].open:
		shows[gate] = SHOWS
		world.level.gates[gate].lit = true
	if kept.has(gate) or calls.any(func(call): return call.gate == gate):
		return
	calls.append({"gate": gate, "left": PATIENCE, "waits": 0.0})


func _door(gate: int) -> Vector2:
	return Level.middle(world.level.gates[gate].tiles[0])


## Whose door it is. In the Relay one servant has all three.
func _hook_for(gate: int) -> int:
	var level: RefCounted = world.level
	var called: String = level.gates[gate].name
	for i in level.hooks.size():
		if level.hooks[i].gate == gate and called not in ["relay2", "relay3"] or called.begins_with("relay") and level.gates[level.hooks[i].gate].name == "relay1":
			return i
	return 0


func run(delta: float) -> void:
	_run_pull(delta)
	delta *= world.tempo()
	for i in staff.size():
		if staff[i] != null and (not is_instance_valid(staff[i]) or staff[i] not in world.enemies):
			staff[i] = null
			if not won and not kept.has(world.level.hooks[i].gate) and not calls.any(func(call): return _hook_for(call.gate) == i):
				_another = true
				for rope: Dictionary in world.level.ropes:
					if _hook_for(rope.gate) == i:
						rope.calls = "use"
	if not passed:
		_run_first_room(delta)
	_run_calls(delta)
	for servant in staff:
		if servant != null and servant.mode == "holds":
			_hold(servant, delta)
	_run_doors(delta)
	for gate: int in shows.keys():
		shows[gate] -= delta
		if shows[gate] <= 0.0:
			shows.erase(gate)
			world.level.gates[gate].erase("lit")


## The rope calls. Words only come if it has done so for a while and nobody has pulled it, or not again since the coat died.
func _run_first_room(delta: float) -> void:
	passed = world.level.gates.size() > 0 and range(world.level.gates.size()).any(func(gate): return _stands_in(gate, world.player.position))
	if passed or _rung and not world.level.ropes.any(func(rope): return rope.has("calls")):
		return
	_idle += delta
	if _idle >= WORDS_AFTER and time_to_read():
		_idle = 0.0
		world.player.tell("Pull the rope again. They send another coat." if _rung and _another else "Pull the bell rope on the wall.")


func _run_calls(delta: float) -> void:
	for call in calls.duplicate():
		if staff.any(func(servant): return servant != null and servant.job == call):
			continue
		call.left -= delta
		call.waits += delta
		if call.left <= 0.0:
			_end(call)
			world.player.tell("Nobody comes. Somebody would have to get to that door first.")
			continue
		var index := _hook_for(call.gate)
		if staff[index] == null:
			_hire(index)
		var servant: Node2D = staff[index]
		if servant.mode == "free" and not servant.alert and servant.position.distance_to(world.player.position) > UNSEEN and (not servant.is_free_to_go() or not _can_go_home(servant)):
			servant.position = servant.hook  # he went after somebody and got locked out, or stands frozen in a dash, as far vermin do
			servant.hang()
			servant.recover_left = 0.0
			servant.sleep_left = 0.0
		if not servant.is_free_to_go():
			continue
		var to := _way_to(servant.position, call.gate)
		if to != Vector2.INF:
			servant.send(to, call)


func _can_go_home(servant: Node2D) -> bool:
	return world.level._steps(Level.tile_of(servant.position))[world.level._row(Level.tile_of(servant.hook))] >= 0


## In front of that door or behind it, whichever is nearer for him; INF where he does not get.
func _way_to(from: Vector2, gate: int) -> Vector2:
	var level: RefCounted = world.level
	var far: PackedInt32Array = level._steps(Level.tile_of(from))
	var best := Vector2.INF
	var least := 1 << 30
	for side: Vector2i in [level.gates[gate].front, level.gates[gate].back]:
		var steps := far[level._row(side)]
		if steps >= 0 and steps < least:
			least = steps
			best = Level.middle(side)
	return best


func _end(call: Dictionary) -> void:
	calls.erase(call)


## He stands at the door, and it is open.
func _hold(servant: Node2D, delta: float) -> void:
	if not servant.job.has("held"):
		servant.job.held = 0.0
		_swing(servant.job.gate, true)
		open_left[servant.job.gate] = RELAY_HOLDS if world.level.gates[servant.job.gate].name.begins_with("relay") else HOLDS
		calls.erase(servant.job)
	servant.job.held += delta
	var others: Array = calls.filter(func(call): return staff[_hook_for(call.gate)] == servant)
	if servant.job.held >= (HOLDS if others.is_empty() else ONWARD):
		servant.job = {}
		servant.mode = "free"
		for call in others:  # work first: he only looks at who is standing there once nobody rings any more
			var to := _way_to(servant.position, call.gate)
			if to != Vector2.INF:
				servant.send(to, call)
				return


func _swing(gate: int, open: bool) -> void:
	if world.level.gates[gate].open == open:
		return
	world.level.open_gate(gate, open)
	world.view.tiles_changed()
	Sound.play("staff_door_opens" if open else "staff_door_shuts", _door(gate))
	for servant in staff if not open else []:
		if servant != null and is_instance_valid(servant) and servant.mode == "comes":
			var to := _way_to(servant.position, servant.job.gate)
			if to != Vector2.INF:
				servant.goal = to
			else:  # it shut in front of him; the bell rings on
				servant.job = {}
				servant.mode = "free"


## Shut again, unless somebody stands in it.
func _run_doors(delta: float) -> void:
	for gate: int in open_left.keys():
		open_left[gate] -= delta
		if open_left[gate] > 0.0 or ([world.player] + world.enemies).any(func(body): return _stands_in(gate, body.position)):
			continue
		open_left.erase(gate)
		_swing(gate, false)


func _stands_in(gate: int, at: Vector2) -> bool:
	return world.level.gates[gate].tiles.any(func(tile): return Rect2(Vector2(tile) * Level.TILE, Vector2.ONE * Level.TILE).grow(20.0).has_point(at))


func _keep(gate: int) -> void:
	kept[gate] = true
	open_left.erase(gate)
	for call in calls.duplicate():
		if call.gate == gate:
			_end(call)
	_swing(gate, true)


## The night cord: every coat of the wing goes back on its hook, and its doors stay open.
func _send_to_bed(cord: Dictionary) -> void:
	var level: RefCounted = world.level
	cord.down = true
	done[cord.spot] = true
	world.shake = maxf(world.shake, 6.0)
	Sound.play("night_cord", Level.middle(cord.tile))
	for gate in level.gates.size():
		if level.gates[gate].spot == cord.spot:
			_keep(gate)
	for i in level.hooks.size():
		if level.gates[level.hooks[i].gate].spot == cord.spot and staff[i] != null:
			staff[i].position = staff[i].hook
			staff[i].worth = 0.0
			staff[i].hang(true)
	for enemy in world.enemies:
		if enemy.kind in ["tailcoat", "teapot"] and enemy not in staff and _wing_at(level.spots, Level.tile_of(enemy.position)) == level.spots[cord.spot].wing:
			enemy.alert = false
			enemy.worth = 0.0
			enemy.sleep_left = NAP
	if level.weights.all(func(other): return other.get("down", false)):
		Sound.play("lord_rings", null, 1.0, 2.6)  # when the last hanger is still
		world.player.tell("His lordship rings, and nobody comes. His door stands open.")
		for gate in level.gates.size():
			if level.gates[gate].name == "bedroom":
				_keep(gate)
	else:
		world.player.tell("The first of two night bells. Every coat in this wing goes back on its hanger and sleeps.")


# ---------------------------------------------------------------- his lordship

func needs() -> Dictionary:
	var all: Array = world.level.weights
	return {} if won else {"id": "cord", "has": all.filter(func(one): return one.get("down", false)).size(), "of": all.size()}


func fell(enemy: Node2D) -> void:
	if enemy == delve:
		_won()


## Nobody pays them any more. Or one of them stays at his heels, and the door does not let him out.
func _all_to_bed() -> void:
	for call in calls.duplicate():
		_end(call)
	for gate in world.level.gates.size():
		_keep(gate)
	for servant in staff:
		if servant != null and is_instance_valid(servant):
			servant.worth = 0.0
			servant.hang(true)
	for enemy in world.enemies:
		if enemy.kind in ["tailcoat", "teapot"] and enemy not in staff:
			enemy.alert = false
			enemy.sleep_left = NAP


func _won() -> void:
	delve.clear_away()
	delve = null
	won = true
	_all_to_bed()
	world.player.tell("\"Dead? Since when? Who has been paying Perkins?\"")
	_lay_out("perkins")


func left() -> void:
	super()
	if delve != null:
		delve.settle()


func back() -> void:
	super()
	_pulled = {}
	for call in calls.duplicate():
		_end(call)
	for gate: int in open_left.keys():
		open_left.erase(gate)
		_swing(gate, false)
	for servant in staff:
		if servant != null and is_instance_valid(servant):
			servant.position = servant.hook
			servant.hang(servant.mode == "bed")
