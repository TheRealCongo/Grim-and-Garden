extends "res://dungeon.gd"
## The rules of the Weigh House: mulch in the jar has a weight. Heavy, he presses plates down and falls through rotten boards; light, he
## walks over them. The map is house_level.gd. At the end sits Alderman Suet, suet.gd, on the other pan of the Great Scale.

const Suet := preload("res://suet.gd")

const HEAVY := 50.0  # a plate goes down under this
const LIGHT := 10.0  # rotten boards and hot grates carry this and no more
const WEIGHS := {"grub": 60.0}  # everybody else in here is too light for a plate
const HEAP := 50.0
const HEAP_BACK := 10.0  # seconds after it has gone
const CREAK := 0.35  # so long rotten boards hold somebody heavy ...
const CREAK_LONG := 0.65  # ... and somebody middling: time to turn back, too short to walk across
const MENDS := 15.0
const REACHES := 1.3 * Level.TILE  # so near he has to come to a counterweight
const PUFF_EVERY := 3.0
const PUFF_WARN := 0.8
const PUFF_TIME := 0.6
const PUFF := 6.0
const GRUBS := 2  # in the room with the two plates; one of them has to stand on one
const GRUB_SLIDES := 1.5 * Level.TILE  # at a blow, while their gate is shut
const GRUB_BACK := 15.0
const FOLK := {"": [["turnip", "turnip"], ["grub"], ["turnip", "turnip", "turnip"]], "loft": [["wasp", "wasp"], ["puffer"], ["puffer", "wasp"]], "cellar": [["grub"], ["turnip", "turnip"], ["grub", "turnip"]]}
const SENDS := 1.25  # so far off the way to him a blow may point, and the lump still flies over the rim
const SHORT := 3.0 * Level.TILE  # otherwise it only goes so far
const FAT := 26.0  # how thick a lump is for the shovel
const DOT := 26.0  # from one dot of its way to the next
const ROOM_EACH := 70.0  # tiles of a room for one group of them

var tilt := 0.0  # of the Great Scale: 1 when your pan is all the way down, -1 when his is. view.gd draws it
var heaps: Array[Dictionary] = []  # {pos, pile, left}
var _creak := 0.0
var _broken := {}  # tile -> seconds until somebody has nailed a new board over it
var _puff_left := PUFF_EVERY
var _grub_left := 0.0
var _told_grub := false
var _two := -1  # the spot with the two plates


func furnish() -> void:
	var level: RefCounted = world.level
	entrance = level.start
	heart = Level.middle(level.pans[0].get_center())
	for i in level.spots.size():
		if level.spots[i].name == "The Two Plates":
			_two = i
	for heap: Dictionary in level.heaps:
		var at := Level.middle(heap.tile)
		world.add_pile(at, HEAP, "burrow")
		heaps.append({"pos": at, "pile": world.piles[-1], "left": HEAP_BACK})
	for i in GRUBS:
		_new_grub()
	_fill_rooms(FOLK, ROOM_EACH)
	delve = Suet.new()
	delve.setup("suet", world)
	delve.harden(world.threat)
	delve.sit_down()
	world.enemies.append(delve)
	world.actors.add_child(delve)


func _new_grub() -> void:
	var room: Rect2i = world.level.spots[_two].room
	var grub := _settle("grub", world.level.slide(Level.middle(room.get_center()), Vector2((world.rng.randf() - 0.5) * 200.0, 0), 22.0))
	grub.home_place = -2  # one of these two
	grub.likes_gas = true  # a full jar would kill it, and he has to come here with one


func run(delta: float) -> void:
	delta *= world.tempo()
	_run_heaps(delta)
	_run_sunk()
	_run_plates()
	_run_boards(delta)
	_run_steam(delta)
	_run_weights()
	_look_ahead()
	if _grubs() > 0:
		_grub_left = GRUB_BACK
	else:
		_grub_left -= delta
		if _grub_left <= 0.0 and not _all_open("plates"):
			_new_grub()


func _grubs() -> int:
	return world.enemies.filter(func(enemy): return enemy.home_place == -2).size()


func _all_open(gate_name: String) -> bool:
	return world.level.gates.all(func(gate): return gate.name != gate_name or gate.open)


## What somebody weighs. What he carries in the jar, nothing else.
func carried() -> float:
	return world.player.pack_total()


func marks() -> Array[float]:
	if not scale().is_empty():
		return []
	return [LIGHT, HEAVY]


## What the Great Scale shows during the fight, empty otherwise: the lumps on both sides, and with how many a pan is down. `near`: 1 when one
## more will do it. `lumps`: something lies on your side that wants to be hit.
func scale() -> Dictionary:
	if delve == null or not delve.awake:
		return {}
	var yours: int = delve._lumps(0).size()
	return {"his": Suet.CRASH if delve.mode == "fallen" else delve._lumps(1).size(), "yours": yours, "of": Suet.CRASH, "near": delve.near_fall(), "lumps": yours > 0}


func heft() -> String:
	return "light" if carried() <= LIGHT else "middling" if carried() < HEAVY else "heavy"


## The two grubs are needed until their gate is open.
func spares(enemy: Node2D) -> bool:
	return enemy.home_place == -2 and not _all_open("plates")


func bounced(enemy: Node2D, way: Vector2) -> void:
	if not enemy.sunk:
		enemy.shove(way, GRUB_SLIDES)
	if not _told_grub:
		_told_grub = true
		world.player.tell("Too fat to feel that. But it slides.")


## One that is after him, or has been shoved, sinks into the first plate it gets onto and stays there. One that only strolls over it does not, or
## the gate would open by itself.
func _run_sunk() -> void:
	for enemy in world.enemies:
		if enemy.home_place != -2:
			continue
		if _all_open("plates"):
			enemy.sunk = false
			continue
		for plate: Dictionary in world.level.plates:
			if plate.spot == _two and _on(plate, enemy.position) and (enemy.sunk or enemy.alert):
				if not enemy.sunk:
					enemy.sunk = true
					world.shake = maxf(world.shake, 6.0)
				enemy.position = Level.middle(plate.tile)
				enemy.push = Vector2.ZERO
				enemy.hold(0.2)


func _run_heaps(delta: float) -> void:
	for heap in heaps:
		if heap.pile in world.piles:
			continue
		heap.left -= delta
		if heap.left > 0.0:
			continue
		world.add_pile(heap.pos, HEAP, "burrow")
		heap.pile = world.piles[-1]
		heap.pile.stale = true  # or one could grow here for ever
		heap.left = HEAP_BACK


func _run_plates() -> void:
	var level: RefCounted = world.level
	for plate: Dictionary in level.plates:
		var on := 0.0
		if _on(plate, world.player.position):
			on += carried()
		for enemy in world.enemies:
			if WEIGHS.has(enemy.kind) and _on(plate, enemy.position):
				on += WEIGHS[enemy.kind]
		var down := on >= HEAVY
		plate.on = on
		var there := _on(plate, world.player.position)
		if down and not plate.get("down", false):
			Sound.play("plate_sinks", Level.middle(plate.tile))
		elif there and not down and not plate.get("there", false):  # too light: it hardly moves
			Sound.play("plate_light", Level.middle(plate.tile))
		plate.there = there
		plate.down = down
	for i in level.gates.size():
		var own: Array = level.plates.filter(func(plate): return plate.gate == i)
		if not level.gates[i].open and not own.is_empty() and own.all(func(plate): return plate.down):
			_open(i)


func _on(plate: Dictionary, at: Vector2) -> bool:
	return Rect2i(plate.tile - Vector2i.ONE, Vector2i(3, 3)).has_point(Level.tile_of(at))


func _open(gate: int) -> void:
	world.level.open_gate(gate, true)
	world.view.tiles_changed()
	Sound.play("gate_open", Level.middle(world.level.gates[gate].tiles[0]))
	world.shake = maxf(world.shake, 6.0)


## A dash carries him over.
func _run_boards(delta: float) -> void:
	var level: RefCounted = world.level
	for tile: Vector2i in _broken.keys():
		_broken[tile] -= delta
		if _broken[tile] <= 0.0 and Level.middle(tile).distance_to(world.player.position) > 2.0 * Level.TILE:
			_broken.erase(tile)
			level.gone.erase(tile)
			world.view.tiles_changed()
	var under := Level.tile_of(world.player.position)
	if not level.boards.has(under) or world.player.dash_left > 0.0:
		_creak = 0.0
		return
	if level.gone.has(under):
		_fall(under)
	elif carried() > LIGHT:
		if _creak == 0.0:
			Sound.play("boards_creak", world.player.position)
		_creak += delta
		if _creak >= (CREAK if carried() >= HEAVY else CREAK_LONG):
			_fall(under)
	else:
		_creak = 0.0
		if under != _creaked:  # they hold him, and say how gladly
			Sound.play("boards_creak", world.player.position)
	_creaked = under


## Into the Cellar. It costs nothing but the way back.
func _fall(tile: Vector2i) -> void:
	_creak = 0.0
	_broken[tile] = MENDS
	world.level.gone[tile] = true
	world.player.let_go()
	world.player.dashed_from = Vector2.INF
	world.player.position = world.level.slide(Level.middle(world.level.fall_to), Vector2.ZERO, world.player.RADIUS)
	world.view.tiles_changed()
	world.shake = maxf(world.shake, 12.0)
	Sound.play("boards_break", world.player.position)
	world.player.tell("Too heavy for the boards.")


## Two places blow steam: the grate on the way, for whoever is heavy, and your pan while it is down.
func _run_steam(delta: float) -> void:
	var level: RefCounted = world.level
	var before := _puff_left
	_puff_left -= delta
	var on_grate: bool = level.grates.has(Level.tile_of(world.player.position)) and carried() > LIGHT
	var pan_down: bool = delve != null and delve.awake and delve.you_are_down
	if before > PUFF_WARN and _puff_left <= PUFF_WARN:
		if pan_down:
			var dice: Array = level.vents.duplicate()
			while dice.size() > level.vents.size() / 2:
				var out: Vector2i = dice.pop_at(world.rng.randi() % dice.size())
				if _last_vents.size() == dice.size() and dice.size() == level.vents.size() / 2 and dice.all(func(tile): return tile in _last_vents):
					dice[0] = out
			_last_vents = dice
			for tile: Vector2i in dice:
				shadows.append({"pos": Level.middle(tile), "radius": Level.TILE, "dark": 0.45, "vent": true})
		if pan_down or on_grate:
			Sound.play("geyser_hiss", world.player.position)
	if before > 0.0 and _puff_left <= 0.0:
		if pan_down or on_grate:
			Sound.play("steam_blows", world.player.position)
		_unshade()
		level.hot.clear()
		if pan_down:
			for tile in _last_vents:
				level.hot[tile] = true
			if _last_vents.any(func(tile): return Level.middle(tile).distance_to(world.player.position) < Level.TILE + world.player.RADIUS):
				world.player.sicken(PUFF, "suet", "steam")
		if on_grate:
			world.player.sicken(PUFF, "suet", "steam")
			world.clouds.append({"pos": world.player.position, "radius": 1.5 * Level.TILE, "left": PUFF_TIME, "dps": 0.0, "hurts": "player", "by": "suet", "steam": true})
	if _puff_left <= -PUFF_TIME:
		level.hot.clear()
		_puff_left = PUFF_EVERY - PUFF_TIME


var _last_vents: Array = []
var _creaked := Vector2i.MAX  # the rotten board he was on last


func _unshade() -> void:
	for shadow in shadows.duplicate():
		if shadow.has("vent"):
			shadows.erase(shadow)


func _run_weights() -> void:
	var level: RefCounted = world.level
	for i in level.weights.size():
		var weight: Dictionary = level.weights[i]
		if weight.get("down", false) or Level.middle(weight.tile).distance_to(world.player.position) > REACHES:
			continue
		weight.down = true
		done[weight.spot] = true
		world.shake = maxf(world.shake, 14.0)
		Sound.play("weight_falls")  # without a place: the whole house hears it
		if level.weights.all(func(other): return other.get("down", false)):
			world.player.tell("The second weight. Somewhere a gate goes up.")
			for gate in level.gates.size():
				if level.gates[gate].name == "scale":
					_open(gate)
		else:
			world.player.tell("A weight thuds to the ground. One more, and the last gate goes up.")


# ---------------------------------------------------------------- the Great Scale

func pan(which: int) -> Rect2:
	var area := Rect2(world.level.pans[which])
	return Rect2(area.position * Level.TILE, area.size * Level.TILE)


func on_your_pan() -> bool:
	return pan(0).grow(0.5 * Level.TILE).has_point(world.player.position)


## In the room with the Great Scale. As long as he is, the fight goes on.
func at_the_scale() -> bool:
	return world.level.spots.any(func(spot): return spot.role == "last" and spot.room.has_point(Level.tile_of(world.player.position)))


## The mulch that lies on a pan.
func lies_on(which: int) -> Array:
	return world.piles.filter(func(pile): return pan(which).has_point(pile.pos))


## One swing sends one lump off: world.gd asks here what it met.
func struck(in_swing: Callable) -> void:
	var lump := _nearest(in_swing)
	if lump.is_empty():
		return
	world.piles.erase(lump)
	world.gourds.append({"from": lump.pos, "to": lands(lump.pos, world.player.swung.way), "left": world.GOURD_FLIGHT, "lump": true, "amount": lump.amount})
	Sound.play("shell_batted", lump.pos)
	world.shake = maxf(world.shake, 6.0)


## The one lump on your side that a blow would send off. The dots and the blow both ask here and in lands(), so that they never tell two
## different things.
func _nearest(in_swing: Callable) -> Dictionary:
	var found := {}
	for lump: Dictionary in delve._lumps() if delve != null and delve.awake else []:
		if in_swing.call(lump.pos, FAT) and (found.is_empty() or lump.pos.distance_to(world.player.position) < found.pos.distance_to(world.player.position)):
			found = lump
	return found


## Where a lump comes down if it is hit that way: roughly towards him it always gets over the rim, to the next free place on his pan.
func lands(from: Vector2, way: Vector2) -> Vector2:
	var across := Vector2(world.level.scale.across)
	if absf(way.angle_to(across)) < SENDS or absf(way.angle_to(delve.position - from)) < SENDS * 0.6:
		var on_way: int = world.gourds.filter(func(gourd): return gourd.has("lump") and pan(1).has_point(gourd.to)).size()
		return pan(1).get_center() + across.orthogonal() * [-2.0, 2.0, 0.0][(delve._lumps(1).size() + on_way) % Suet.CRASH] * Level.TILE
	var yours := pan(0).grow(-0.8 * Level.TILE)
	return (from + way * SHORT).clamp(yours.position, yours.end)


## The dots on the ground, while a lump lies within his reach.
func _look_ahead() -> void:
	lies.assign(lies.filter(func(one): return not one.has("dot")))
	if world.player.lying or delve == null:
		return
	var lump := _nearest(world.would_strike)
	if lump.is_empty():
		return
	var end := lands(lump.pos, world.player.swings_to())
	for i in range(1, int(lump.pos.distance_to(end) / DOT)):
		lies.append({"id": "fat_dot", "pos": lump.pos.move_toward(end, DOT * i), "size": 1.0, "dot": true})
	lies.append({"id": "fat_dot", "pos": end, "size": 2.2, "dot": true})


## A lump that has been hit comes down. On his pan nobody can fetch it back.
func lump_lands(at: Vector2, amount := Suet.LUMP) -> void:
	world.add_pile(at, amount, "burrow")
	lies_there(world.piles[-1])
	if pan(1).has_point(at):
		world.piles[-1].kept = true
	Sound.play("fat_lands", at)


## A lump that has come down. From the fourth one he has made on nothing grows from them any more. Perkins does not sweep them up.
func lies_there(pile: Dictionary) -> void:
	pile.lump = true
	pile.unswept = INF
	if delve != null and delve.made > Suet.LUMPS_FREE:
		pile.stale = true


func needs() -> Dictionary:
	var all: Array = world.level.weights
	return {} if won else {"id": "weight", "has": all.filter(func(one): return one.get("down", false)).size(), "of": all.size()}


func fell(enemy: Node2D) -> void:
	if enemy == delve:
		_won()


func _won() -> void:
	delve = null
	won = true
	tilt = 0.0
	_look_ahead()
	_unshade()
	world.level.hot.clear()
	world.blasts.clear()
	world.gourds.clear()
	for pile in lies_on(1):
		world.piles.erase(pile)
	_lay_out("brass_weight")
