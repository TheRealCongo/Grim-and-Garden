extends SceneTree
## Plays a dungeon from its door to the prize and out again, with many seeds: real keys, real walking, no jumping about. It knows only what
## one can see from where one stands: ropes, plates, heaps, cords. The big one at the end falls at one blow, that fight is not the question.
##   godot --headless --fixed-fps 60 --path . -s tests/test_through.gd -- night|weigh_house|dampley_hall <how many> <first seed> [drawn]
## Without "drawn" nothing of view.gd is asked. With it every picture is put in order, the view turns again and again, and it says that it is
## still alive: a loop without an end can only be seen from outside, see drawn_visits.py.

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const HEAVY := 50.0
const LIGHT := 10.0

var world: Node2D
var player: Node2D
var dungeon: RefCounted
var level: RefCounted
var keys := Bot.new()
var stuck := ""
var lures: Array[int] = []  # how often he had to go until a grub stood on the other plate
var tries := 0
var takes := 0  # which prize: the relic, or 1, the trade
var drawn := false
var _ticks := 0
var _turns := RandomNumberGenerator.new()


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	world = Bot.open(self, false)
	drawn = words.has("drawn")
	if not drawn:
		world.hide()
	await physics_frame
	var good := 0
	var times: Array[int] = []
	var none := 0
	for house in int(words[1]):
		Bot.release_all()
		await frames(2)
		world.progress.strata = 0
		world.start(int(words[2]) + house)
		player = world.player
		player.immortal = true
		world.open_door(words[0], player.position + Vector2(60, 0))
		while world.is_digging():
			OS.delay_msec(3)
			await physics_frame
		await frames(2)
		if not world.things.any(func(thing): return thing.kind == "door" and thing.get("to") == words[0]):
			none += 1
			continue
		_turns.seed = int(words[2]) + house
		if drawn:
			print("SEED %d" % (int(words[2]) + house))
		world.enter(words[0])
		dungeon = world.dungeon
		level = world.level
		var began: float = world.time
		await _solve()
		if stuck == "":
			good += 1
			times.append(roundi(world.time - began) if world.dungeon == null else 0)
		else:
			print("FAIL  seed %d: %s" % [int(words[2]) + house, stuck])
	Bot.release_all()
	var faults: int = errors.report()
	print("%s %s: %d of %d played through, no house for %d, goes at the grub %s, seconds %s" % ["ALL PASSED" if good + none == int(words[1]) and faults == 0 else "FAILED", words[0], good, int(words[1]), none, lures, times])
	quit()


func frames(count: int) -> void:
	for i in count:
		await step()


## One frame. Lying down earns growths, and the game stands still until he has chosen one.
func step() -> void:
	Bot.pick(world)
	if drawn:
		_ticks += 1
		if _ticks % 600 == 0:
			print("ALIVE %d" % _ticks)
		if _ticks % 90 == 0:
			Input.action_press("turn" if _turns.randf() < 0.7 else "turn_back")
		elif _ticks % 90 == 3:
			Input.action_release("turn")
			Input.action_release("turn_back")
	await physics_frame


func here() -> Vector2i:
	return level.footing(player.position)


## The way there over open floor, tile by tile; empty where there is none.
func way(to: Vector2i, boards := true) -> Array[Vector2i]:
	var came := {to: to}
	var todo: Array[Vector2i] = [to]
	var from := here()
	var next := 0
	while next < todo.size() and not came.has(from):
		var tile := todo[next]
		next += 1
		for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var other := tile + side
			if came.has(other) or level.tile_at(other) != Level.FLOOR or (not boards and _boards().has(other)):
				continue
			came[other] = tile
			todo.append(other)
	var out: Array[Vector2i] = []
	if not came.has(from):
		return out
	while from != to:
		from = came[from]
		out.append(from)
	if out.is_empty():
		out.append(to)
	return out


func _boards() -> Dictionary:
	return level.boards if "boards" in level else {}


func can(to: Vector2i) -> bool:
	return not way(to).is_empty()


## Walks there with the keys.
func walk(to: Vector2i, near := 14.0) -> bool:
	var heavy: bool = not _boards().is_empty() and player.pack_total() > LIGHT
	var clock := 0.0
	while player.position.distance_to(Level.middle(to)) > near:
		var path := way(to, not heavy)
		if path.is_empty():
			if heavy and can(to):  # over the boards he only gets with an empty jar
				await _lighten()
				heavy = false
				continue
			Bot.release_all()
			return false
		var next := path[0]
		for i in range(1, mini(path.size(), 5)):
			if heavy or not level.clear_line(player.position, Level.middle(path[i]), 18.0):
				break
			next = path[i]
		Bot.release_all()
		keys.push("", player.position.direction_to(Level.middle(next)))
		await step()
		clock += 1.0 / 60.0
		if clock > 90.0:
			stuck = "walks and walks to %s from %s" % [to, here()]
			break
	Bot.release_all()
	return stuck == ""


func swing(at: Vector2) -> void:
	keys.push("aim_", player.position.direction_to(at))
	await step()
	Input.action_press("shovel")
	await frames(3)
	Bot.release_all()
	await frames(45)


# ---------------------------------------------------------------- Dampley Hall

func _hall() -> void:
	var been := {}  # doors gone through, and how often
	while stuck == "":
		tries += 1
		if tries > 40:
			stuck = "forty doors and no end, cords down: %s" % [level.weights.map(func(cord): return cord.get("down", false))]
			return
		for cord: Dictionary in level.weights:
			if not cord.get("down", false) and can(cord.tile):
				if await walk(cord.tile, 30.0):
					await _press("use")
					await frames(20)
				if not cord.get("down", false):
					stuck = "the cord does not move"
					return
		if level.weights.all(func(cord): return cord.get("down", false)):
			if can(Level.tile_of(dungeon.heart)):
				return
		var best := {}
		var least := 1 << 30
		for rope: Dictionary in level.ropes:
			var gate: Dictionary = level.gates[rope.gate]
			if gate.open or not can(rope.tile) or gate.name in ["relay2", "relay3"]:
				continue
			var far := can(gate.front) and can(gate.back)
			var cost: int = been.get(rope.gate, 0) * 1000 + way(rope.tile).size() + (100000 if far else 0)
			if cost < least:
				least = cost
				best = rope
		for rope: Dictionary in level.ropes if best.is_empty() else []:  # inside the Relay, and shut: the way back
			if not level.gates[rope.gate].open and can(rope.tile):
				best = rope
				break
		if best.is_empty():
			stuck = "no rope from %s" % here()
			return
		await _fight()
		been[best.gate] = been.get(best.gate, 0) + 1
		var row := [best]
		if level.gates[best.gate].name == "relay1" and can(level.gates[best.gate].front):
			for called: String in ["relay2", "relay3"]:
				row.append(level.ropes.filter(func(rope): return level.gates[rope.gate].name == called and can(rope.tile))[0])
		for rope: Dictionary in row:
			if await walk(rope.tile, 20.0):  # a door may fall shut on the way: then he looks for the next rope
				for again in 3:
					if not level.gates[rope.gate].get("lit", false) and not level.gates[rope.gate].open:
						await _press("use")
						await frames(20)
				if not level.gates[rope.gate].get("lit", false) and not level.gates[rope.gate].open:
					stuck = "the rope of %s rings nothing" % level.gates[rope.gate].name
		for rope: Dictionary in row:
			if stuck == "":
				await _through(level.gates[rope.gate])


## Whoever is after him gets the shovel. A coat that is after somebody hears no bell.
## But once the door he waits for is open he goes: it falls shut after three seconds, and then the same coat comes again with the next bell.
func _fight(blows := 40, door := {}) -> void:
	for blow in blows:
		if door.get("open", false):
			return
		var near: Array = world.enemies.filter(func(enemy): return enemy.alert and enemy != dungeon.delve and enemy.position.distance_to(player.position) < 3.0 * Level.TILE)
		if near.is_empty():
			return
		await swing(near[0].position)


## Waits before a shut door and slips through. It may be missed: then it is rung again.
func _through(gate: Dictionary) -> void:
	var side: Vector2i = gate.front if can(gate.front) else gate.back
	var other: Vector2i = gate.back if side == gate.front else gate.front
	await walk(side, 20.0)
	var clock := 0.0
	while not gate.open and stuck == "":
		await step()
		clock += 1.0 / 60.0
		if int(clock * 60.0) % 30 == 0:
			await _fight(40, gate)
		if clock > 14.0:
			return
	if can(other):
		await walk(other, 20.0)


# ---------------------------------------------------------------- the mole cave

## He opens nothing himself: he stands so that hard earth lies between a hole and him, and lets a mole dig straight at him.
func _cave() -> void:
	var been := {}
	var stood: Array[Vector2i] = []
	while stuck == "":
		if tries > 60:
			stuck = "sixty places for nothing and no end, %d tins" % dungeon.tins
			return
		for i in level.spots.size():
			if level.spots[i].role == "token" and not dungeon.done.has(i) and can(level.spots[i].pos):
				await walk(level.spots[i].pos, 20.0)
				await frames(5)
		if dungeon.delve != null and can(Level.tile_of(dungeon.heart)):
			return
		var best := Vector2i.ZERO
		var least := 1 << 30
		var which := -1
		var steps: PackedInt32Array = _far()
		var places := {-1: level._hers} if dungeon.delve != null else {}
		for vein in level._veins if dungeon.delve == null else []:
			if vein.name != "The Bad Prop" and vein.tiles.any(func(tile): return level.tile_at(tile) == Level.HARD):
				places[vein.number] = vein.from
				if not _hides(vein, steps):
					been[vein.number] = been.get(vein.number, 0) + 5  # nothing new behind it
		for number: int in places:
			for row: int in places[number]:
				var tile := Vector2i(row % level.WIDE, row / level.WIDE)
				if Level.middle(tile).distance_to(dungeon.entrance) < 3.5 * Level.TILE or tile in stood:  # so near the door nobody comes
					continue
				if steps[row] >= 0 and steps[row] + been.get(number, 0) * 1000 < least:
					least = steps[row] + been.get(number, 0) * 1000
					which = number
					best = tile
		if best == Vector2i.ZERO:
			stuck = "no place to stand and wait, %d tins" % dungeon.tins
			return
		been[which] = been.get(which, 0) + 1
		await walk(best, 6.0)
		var was := _reached()
		var since: float = world.time
		while _reached() <= was and stuck == "" and world.time - since < 40.0:
			await frames(30)
			await _fight(1)  # one blow, then he looks again whether the way is open: there is always another mole
			if player.position.distance_to(Level.middle(best)) > 20.0:  # a mole has pushed him
				await walk(best, 6.0)
		if _reached() <= was:  # only a place where nothing came of it is not worth another try
			tries += 1
			stood.append(best)


## Is there land he has not been to behind this vein, or behind others that lie against it?
func _hides(vein: Dictionary, steps: PackedInt32Array) -> bool:
	var todo: Array = vein.tiles.filter(func(tile): return level.tile_at(tile) == Level.HARD).map(func(tile): return level._row(tile))
	var been := {}
	while not todo.is_empty():
		var row: int = todo.pop_back()
		for side: int in [1, -1, level.WIDE, -level.WIDE]:
			var next := row + side
			if level.tiles[next] == Level.FLOOR and steps[next] < 0:
				return true
			if level.tiles[next] == Level.HARD and not been.has(next):
				been[next] = true
				todo.append(next)
	return false


func _far() -> PackedInt32Array:
	var far := PackedInt32Array()
	far.resize(level.tiles.size())
	far.fill(-1)
	var todo: Array[int] = [level._row(here())]
	far[todo[0]] = 0
	var next := 0
	while next < todo.size():
		var row := todo[next]
		next += 1
		for side: int in [1, -1, level.WIDE, -level.WIDE]:
			if far[row + side] < 0 and level.tiles[row + side] == Level.FLOOR:
				far[row + side] = far[row] + 1
				todo.append(row + side)
	return far


func _reached() -> int:
	return Array(_far()).filter(func(steps): return steps >= 0).size()


# ---------------------------------------------------------------- the Weigh House

func _weigh() -> void:
	while stuck == "":
		tries += 1
		if tries > 30:
			stuck = "thirty tries and no end, weights down: %s" % [level.weights.map(func(weight): return weight.get("down", false))]
			return
		var moved := false
		for weight: Dictionary in level.weights:
			if not weight.get("down", false) and can(weight.tile):
				moved = await walk(weight.tile, 30.0) or moved
				await frames(3)
		if level.weights.all(func(weight): return weight.get("down", false)) and can(level.pans[0].get_center()):
			await _lighten()
			return
		for i in level.gates.size():
			var gate: Dictionary = level.gates[i]
			var plates: Array = level.plates.filter(func(plate): return plate.gate == i)
			if gate.open or plates.is_empty() or not plates.all(func(plate): return can(plate.tile)) or stuck != "":
				continue
			moved = true
			if player.pack_total() < HEAVY:
				await _load(gate)
			var goes := 0
			while not gate.open and stuck == "":
				goes += 1
				if goes > 8:
					stuck = "%s stays shut with %.0f in the jar" % [gate.name, player.pack_total()]
					break
				if player.pack_total() < HEAVY:
					await _load(gate)
				if plates.size() > 1:
					if goes > 2 and player.bloated:  # too slow with it: they stay at his heels
						await _air()
					var spot: Vector2i = plates[1].tile
					if goes > 2:  # it came from the side of the other plate and never crossed this one: wait behind it, so that it has to
						for beyond: int in [1, 2]:
							var behind: Vector2i = plates[1].tile + (plates[1].tile - plates[0].tile).sign() * beyond
							if can(behind):
								spot = behind
					await _lure(spot, 1.6 if goes > 2 else 2.5)
				await walk(plates[0].tile)
				for f in 60 * 7:
					if gate.open:
						break
					await step()
			if plates.size() > 1:
				lures.append(goes)
			break
		if not moved and stuck == "":
			stuck = "nothing left to do from %s, open: %s" % [here(), level.gates.filter(func(gate): return gate.open).map(func(gate): return gate.name)]


## Stands on the far plate until a grub is close behind him; on the way to the other plate he then leads it over this one.
func _lure(plate: Vector2i, near := 2.5) -> void:
	await walk(plate)
	for f in 60 * 20:
		if world.enemies.any(func(enemy): return enemy.home_place == -2 and enemy.position.distance_to(player.position) < near * Level.TILE):
			return
		await step()


## Lies down until the jar no longer smokes; that is still enough for a plate.
func _air() -> void:
	Bot.release_all()
	for f in 60 * 12:
		if not player.bloated or player.pack_total() < HEAVY + 5.0:
			break
		Input.action_press("play_dead")
		await step()
	Bot.release_all()
	await frames(10)


func _load(gate: Dictionary) -> void:
	var clock := 0.0
	while player.pack_total() < HEAVY and stuck == "":
		var best := {}
		var least := 1 << 30
		for pile: Dictionary in world.piles:
			var path := way(level.footing(pile.pos))
			if not path.is_empty() and path.size() < least:
				least = path.size()
				best = pile
		if best.is_empty():
			await frames(30)
			clock += 0.5
		else:
			await walk(level.footing(best.pos), 40.0)
			Input.action_press("scoop")
			await frames(20)
			Bot.release_all()
			clock += 0.4
		if clock > 30.0:
			stuck = "nothing to load for " + gate.name


func _lighten() -> void:
	var clock := 0.0
	Bot.release_all()
	while player.pack_total() > LIGHT * 0.5 and clock < 20.0:
		Input.action_press("play_dead")
		await step()
		clock += 1.0 / 60.0
	Bot.release_all()
	await frames(40)
	if player.pack_total() > LIGHT:
		stuck = "cannot get rid of %.0f" % player.pack_total()


# ---------------------------------------------------------------- the end

## Whoever has just come in through the door: to the big one, to the prize and out again. The vermin that only live there are taken away.
func _solve() -> void:
	dungeon = world.dungeon
	level = world.level
	player = world.player
	stuck = ""
	tries = 0
	for enemy in world.enemies.duplicate():
		if enemy != dungeon.delve and enemy not in dungeon.get("staff") if level.kind == "dampley_hall" else enemy != dungeon.delve and enemy.home_place != -2:
			world.enemies.erase(enemy)
			enemy.queue_free()
	await frames(3)
	if level.kind == "night":
		await _cave()
	elif level.kind == "dampley_hall":
		await _hall()
	else:
		await _weigh()
	if stuck == "":
		await _end()


func _end() -> void:
	var at: Vector2i = level.pans[0].get_center() if "pans" in level and not level.pans.is_empty() else Level.tile_of(dungeon.heart)
	if not await walk(at, 40.0):
		stuck = "no way to the big one" if stuck == "" else stuck
		return
	await frames(10)
	var lord: Node2D = dungeon.delve
	if "awake" in lord and not lord.awake:
		stuck = "the big one sleeps on"
		return
	lord.hurt(99999.0, Vector2.ZERO)
	await frames(20)
	if dungeon.prizes.size() != 2:
		stuck = "%d prizes" % dungeon.prizes.size()
		return
	var prize: Dictionary = dungeon.prizes[takes if player.growths() > 0 else 0]
	if not await walk(level.footing(prize.pos), 30.0):
		stuck = "no way to the prize" if stuck == "" else stuck
		return
	await _press("use")
	await frames(3)
	if not dungeon.prizes.is_empty():
		stuck = "the prize does not let itself be taken"
		return
	var door: Dictionary = {}
	for thing: Dictionary in world.things:
		if thing.kind == "door" and (door.is_empty() or thing.pos.distance_to(player.position) < door.pos.distance_to(player.position)):
			door = thing
	if not await walk(level.footing(door.pos), 40.0):
		stuck = "no way to the door" if stuck == "" else stuck
		return
	await _press("use")
	for i in 60 * 12:
		if world.dungeon == null:
			return
		await step()
	stuck = "the door does not let him out"


func _press(key: String) -> void:
	await frames(3)
	Input.action_press(key)
	await frames(3)
	Input.action_release(key)
	await frames(3)
