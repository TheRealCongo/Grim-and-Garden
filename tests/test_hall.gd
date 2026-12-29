extends SceneTree
## Rule checks for Dampley Hall and its lord. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/test_hall.gd [-- _front _relay, for only those groups]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const House := preload("res://dampley_hall.gd")
const Sound := preload("res://sound.gd")
const Dampley := preload("res://dampley.gd")

var world: Node2D
var player: Node2D
var dungeon: RefCounted
var lord: Node2D
var failures := 0
var passed := 0
var ran := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	world = Bot.open(self, false)
	world.hide()
	await physics_frame
	for group in [_first_room, _another, _pull, _turns, _front, _rope, _servant, _on_his_way, _dead, _in_the_door, _heights, _wires, _relay, _beds, _folk, _away, _room, _first, _half_rung, _his_rope, _tea, _served, _pan, _carpet, _half, _corpse, _leaves, _tools, _end]:
		var asked := OS.get_cmdline_user_args()
		if asked.is_empty() or group.get_method() in asked:
			ran += 1
			await group.call()
	Bot.release_all()
	failures += errors.report()
	if ran == 0:
		failures += 1
		print("FAIL  no such group")
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d DAMPLEY HALL CHECKS PASSED in %d groups" % [passed, ran])
	quit(1 if failures else 0)


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failures += 1
		print("FAIL  " + what)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


## Into the house, by its door. `alone`: nobody but the staff and his lordship.
func house(seed := 4, alone := true) -> void:
	Bot.release_all()
	await frames(2)
	world.progress.strata = 0
	world.start(seed)
	player = world.player
	world.open_door("dampley_hall", player.position + Vector2(60, 0))
	while world.is_digging():
		OS.delay_msec(3)
		await physics_frame
	world.enter("dampley_hall")
	dungeon = world.dungeon
	lord = dungeon.delve
	if alone:
		for enemy in world.enemies.duplicate():
			if enemy != lord and enemy not in dungeon.staff:
				world.enemies.erase(enemy)
				enemy.queue_free()
	await frames(3)


func number(called: String) -> int:
	for i in world.level.gates.size():
		if world.level.gates[i].name == called:
			return i
	return -1


func gate(called: String) -> Dictionary:
	return world.level.gates[number(called)]


func go(tile: Vector2i) -> void:
	player.position = Level.middle(tile)
	await frames(2)


func until(what: Callable, most := 20.0) -> float:
	for i in roundi(most * 60.0):
		if what.call():
			return i / 60.0
		player.hp = player.max_hp()
		await physics_frame
	return -1.0


## Pulls that rope as a person does, from the tile before it.
func pull(thing: Dictionary) -> void:
	await until(func(): return player.tug_left <= 0.0, 1.0)
	await go(thing.tile)
	Input.action_press("use")
	await frames(2)
	Input.action_release("use")
	await frames(14)


func ropes_of(called: String) -> Array:
	return world.level.ropes.filter(func(rope): return rope.gate == number(called))


## Nobody has to guess what this house runs on. (Congo, Dec 28: killed the coat and asked how one gets him to pull the handle)
func _first_room() -> void:
	await house()
	dungeon._idle = 0.0
	await go(world.level.tile_of(world.level.start))
	player.news = ""
	var word := await until(func(): return player.news != "", 30.0)
	check(word > 19.0 and "Pull the bell rope" in player.news, "In the first room words only come after twenty seconds (%.1f, %s)" % [word, player.news])
	var shines: Array = world.level.ropes.filter(func(rope): return rope.has("calls"))
	check(not shines.is_empty() and shines.all(func(rope): return world.level.gates[rope.gate].name == "front" and world.level.in_sight(world.level.start, Level.middle(rope.tile))), "Its rope is in sight and shines (%d)" % shines.size())
	check(shines.all(func(rope): return world.level.is_seen_at_once(rope.wall)), "and hangs on a wall one sees")
	await pull(ropes_of("front")[0])
	check(world.level.ropes.all(func(rope): return not rope.has("calls")), "Once it has been pulled it hangs like any other")
	player.news = ""
	var servant: Node2D = dungeon.staff[world.level.hooks.find_custom(func(hook): return hook.gate == number("front"))]
	await until(func(): return servant.mode == "holds")
	player.position = world.level.slide(servant.position, Vector2(60, 0), player.RADIUS)
	await until(func(): return servant.mode == "free", 6.0)
	var health: float = player.max_hp()
	player.hp = health
	servant.hurt(5.0, Vector2.ZERO)
	for i in 60 * 6:
		player.position = world.level.slide(servant.position, Vector2(50, 0), player.RADIUS) if servant.mode == "free" else player.position
		await physics_frame
	check(player.hp == health and not servant.alert, "As long as nobody has been through a door he lays hands on nobody")
	check(not dungeon.passed, "for that is where one learns the rule")


## He dies in the first room: the next ring brings another, and one is told so.
func _another() -> void:
	await house()
	var index: int = world.level.hooks.find_custom(func(hook): return hook.gate == number("front"))
	await pull(ropes_of("front")[0])
	check(gate("front").get("lit", false), "The rope is pulled, and its door has an outline at once")
	await frames(110)
	check(gate("front").get("lit", false), "for two seconds")
	await frames(15)
	check(not gate("front").has("lit"), "and no longer")
	await until(func(): return dungeon.staff[index].mode == "holds")
	await frames(2)
	check(gate("front").open and not gate("front").has("lit"), "none while it stands open")
	player.news = ""
	dungeon.staff[index].hurt(9999.0, Vector2.ZERO)
	await frames(3)
	check(player.news == "" and ropes_of("front")[0].get("calls") == "use", "The coat is dead, and the rope calls again")
	await until(func(): return not gate("front").open, 8.0)
	check(not gate("front").has("lit"), "nor when it is shut again")
	check(await until(func(): return "They send another" in player.news, 30.0) > 10.0, "after twenty seconds a word (%s)" % player.news)
	await pull(ropes_of("front")[0])
	check(await until(func(): return gate("front").open, 15.0) > 0.0, "Ring again, and another opens")
	check(dungeon.staff[index] != null, "It is a new one")
	check(not ropes_of("front")[0].has("calls"), "and the rope is quiet")


## With the use button, one press. (Congo, Dec 28: "instead of hitting the ropes with your weapon, let's make an interact")
func _pull() -> void:
	await house()
	var rope: Dictionary = ropes_of("front")[0]
	await go(rope.tile)
	check(world.usable().get("what") == rope, "Before the rope it is what the button is for")
	player.shovel_cooldown = 0.0
	player.aim = Vector2(rope.wall)
	Input.action_press("shovel")
	await frames(3)
	Input.action_release("shovel")
	await frames(40)
	check(dungeon.calls.is_empty() and not gate("front").has("lit") and rope.has("calls"), "A blow rings nothing")
	Input.action_press("use")
	await frames(2)
	Input.action_release("use")
	check(player.tug_left > 0.0 and dungeon.calls.is_empty(), "One press: he reaches up")
	check(world.usable().is_empty(), "and the button is gone")
	var at: Vector2 = player.position
	Input.action_press("left")
	var took := await until(func(): return not dungeon.calls.is_empty(), 2.0)
	check(took > 0.12 and took < 0.3, "at the tug it rings (%.2f s)" % took)
	check(player.position.distance_to(at) < 1.0, "he stands still for it")
	await until(func(): return player.tug_left <= 0.0, 1.0)
	await frames(12)
	check(player.position.distance_to(at) > 5.0, "and walks on afterwards")
	Input.action_release("left")
	check(gate("front").get("lit", false) and not rope.has("calls"), "its door has an outline")
	check(player.TUG < 0.5, "under half a second in all")
	for what: String in ["blow", "dash", "dead"]:
		await house()
		await go(ropes_of("front")[0].tile)
		Input.action_press("use")
		await frames(3)
		Input.action_release("use")
		match what:
			"blow":
				player.grace_left = 0.0
				player.hurt(10.0, null, "tailcoat")
			"dash":
				Input.action_press("dash")
			"dead":
				Input.action_press("play_dead")
		await frames(20)
		Bot.release_all()
		check(dungeon.calls.size() == 1, "and it rings all the same after a %s" % what)
	await house()  # a relic in front of it, and mulch
	rope = ropes_of("front")[0]
	var before: Vector2 = Level.middle(rope.tile)
	world.things.append({"kind": "relic", "id": "clover", "pos": before - Vector2(rope.wall) * 40.0, "cursed": false, "group": 1, "place": -1})
	world.add_pile(before, 20.0, "burrow")
	player.position = before
	await frames(2)
	check(world.usable().get("what") == rope, "What lies before it is not in its way")
	world.things.clear()


## Two coats at him, standing and lying there: they take turns. (Congo, Dec 28: five blows within seven seconds, 209 health down to 35)
func _turns() -> void:
	for lies: bool in [false, true]:  # staff does not lay hands on the dead
		await house()
		dungeon.passed = true
		await go(world.level.tile_of(world.level.start))
		for i in 2:
			var coat: Node2D = dungeon.staff[i]
			coat.mode = "free"
			coat.alert = true
			coat.position = world.level.slide(player.position, Vector2(70.0 * (1 - 2 * i), 0), 19.0)
			coat.last_known = player.position
		if lies:
			Input.action_press("play_dead")
		player.hp = player.max_hp()
		var lost := 0.0
		var blows: Array[float] = []
		for i in 60 * 7:
			await physics_frame
			if player.hp < player.max_hp() - 5.0:
				blows.append(snappedf(i / 60.0, 0.1))
				lost += player.max_hp() - player.hp
			player.hp = player.max_hp()
		Input.action_release("play_dead")
		print("    two coats, 7 s, he %s: %d blows %s, %.0f health" % ["lies there" if lies else "stands", blows.size(), blows, lost])
		check(blows.size() in ([0, 1] if lies else [2, 3]), "Two coats %s (%d)" % ["leave him alone while he lies there" if lies else "strike in turns", blows.size()])


func _front() -> void:
	await house()
	var front := gate("front")
	check(not front.open, "The door is shut")
	await go(front.front)
	await frames(120)
	check(not front.open, "for an undertaker it stays shut")
	await pull(ropes_of("front")[0])
	check(front.get("lit", false), "Hit the rope, and its bell rings")
	var took := await until(func(): return front.open)
	check(took > 0.0, "a servant opens it")
	print("    from the rope to the open door: %.1f s" % took)
	await go(Vector2i(world.level.tile_of(world.level.start)))
	var stays := await until(func(): return not front.open)
	check(absf(stays - House.HOLDS) < 0.4, "it stays open for three seconds (%.1f)" % stays)


## Can he run from each rope to its door in time?
func _rope() -> void:
	await house()
	var worst := 0.0
	for rope: Dictionary in world.level.ropes:
		if world.level.gates[rope.gate].name == "bedroom":
			continue
		var far: PackedInt32Array = world.level._steps(rope.tile)
		var steps := -1
		for side: Vector2i in [world.level.gates[rope.gate].front, world.level.gates[rope.gate].back]:
			if far[world.level._row(side)] >= 0:
				steps = far[world.level._row(side)] if steps < 0 else mini(steps, far[world.level._row(side)])
		worst = maxf(worst, steps)
	check(worst > 0 and worst <= 24, "No rope is further than 24 steps from its door (%d)" % worst)
	check(world.level.ropes.size() >= 12 and world.level.hooks.size() == dungeon.staff.size(), "as many servants as hooks (%d)" % dungeon.staff.size())


func _servant() -> void:
	await house()
	dungeon.passed = true
	var servant: Node2D = dungeon.staff[0]
	var at: Vector2 = servant.position
	player.position = at + Vector2(0, -60)
	player.immortal = true
	await frames(120)
	check(servant.mode == "hangs" and servant.position == at and not servant.alert, "On his hook he smells nobody")
	await pull(ropes_of("front")[0])
	await until(func(): return servant.mode == "holds")
	player.position = servant.position + Vector2(-50, 0)
	await frames(60)
	check(servant.mode == "holds" and not servant.alert, "nor while he holds the door")
	check(await until(func(): return servant.alert, 6.0) > 0.0, "after that he does")
	await go(world.level.tile_of(world.level.start))
	dungeon.ring(number("front"))
	await until(func(): return servant.mode == "comes", 5.0)
	check(servant.mode in ["comes", "holds"], "and a bell calls him off again")
	servant.hurt(1.0, Vector2.ZERO)
	check(servant.mode == "free", "whoever hits him has him after him")
	player.immortal = false


## A door shuts in front of one who is on his way, and one is rung for from the far end of the house.
func _on_his_way() -> void:
	await house()
	await pull(ropes_of("relay2")[0])
	var man: Node2D = dungeon.staff[dungeon._hook_for(number("relay2"))]
	await until(func(): return man.mode == "comes", 3.0)
	man.position = Level.middle(gate("relay2").back)
	man.job.gate = number("relay1")
	world.level.open_gate(number("relay3"), true)
	dungeon._swing(number("relay3"), false)
	check(man.mode != "comes", "A door shuts in front of him: he gives up, and the bell rings on")
	await house()
	var nearest: Node2D = dungeon.staff[dungeon._hook_for(number("corridor"))]
	var from := nearest.position
	player.position = Level.middle(world.level.start) if world.level.start is Vector2i else world.level.start
	if player.position.distance_to(from) > 1200.0:
		dungeon.ring(number("corridor"))
		check(await until(func(): return nearest.position.distance_to(from) > 20.0, 3.0) >= 0.0, "He sets off, however far away one rings")
	else:
		player.position = from + Vector2(0, 1.0) * 1500.0
		dungeon.ring(number("corridor"))
		check(await until(func(): return nearest.position.distance_to(from) > 20.0 or nearest.mode == "holds", 3.0) >= 0.0, "He sets off, however far away one rings")


func _dead() -> void:
	await house()
	dungeon.staff[0].hurt(9999.0, Vector2.ZERO)
	await frames(5)
	check(dungeon.staff[0] == null, "The servant is dead")
	dungeon.ring(number("front"))
	check(await until(func(): return gate("front").open, 12.0) > 0.0, "another one comes off the hook, or he would sit here for ever")
	check(dungeon.staff[0].worth == 0.0, "and he leaves nothing")


func _in_the_door() -> void:
	await house()
	dungeon.ring(number("front"))
	await until(func(): return gate("front").open)
	await go(gate("front").tiles[gate("front").tiles.size() / 2])
	player.immortal = true
	await frames(60 * 6)
	check(gate("front").open, "Nobody is shut in a door")
	await go(gate("front").back + gate("front").along * 2)
	check(await until(func(): return not gate("front").open, 25.0) >= 0.0, "it shuts behind him")
	await pull(ropes_of("front")[1])
	check(await until(func(): return gate("front").open, 14.0) > 0.0, "and there is a rope on the other side")
	player.immortal = false


## Over a railing nobody reaches: he does not reach them, they do not reach him, and on one floor all is as ever.
func _heights() -> void:
	var over: Array[Vector2i] = []
	var flat: Array[Vector2i] = []
	for seed in [4, 5, 6, 7, 8, 9]:
		await house(seed)
		var level: RefCounted = world.level
		for y in range(3, level.size.y - 3):
			for x in range(3, level.size.x - 3):
				var a := Vector2i(x, y)
				for way: Vector2i in [Vector2i.RIGHT, Vector2i.DOWN]:
					var b := a + way * 2
					if level.tile_at(a) != Level.FLOOR or level.tile_at(b) != Level.FLOOR or not level.in_sight(Level.middle(a), Level.middle(b)):
						continue
					var gap := absf(level.height_at(Level.middle(a)) - level.height_at(Level.middle(b)))
					if level.tile_at(a + way) == Level.FENCE and gap > 0.9 and over.is_empty():
						over = [a, b]
					elif level.tile_at(a + way) == Level.FLOOR and gap < 0.01 and flat.is_empty():
						flat = [a, b]
		if not over.is_empty() and not flat.is_empty():
			break
		over.clear()
		flat.clear()
	check(not over.is_empty(), "There is a railing with a floor below it")
	if over.is_empty():
		return
	for pair: Array in [over, flat]:
		var one: bool = pair == flat
		player.position = Level.middle(pair[0])
		player.grace_left = 0.0
		player.hp = player.max_hp()
		var coat: Node2D = world.spawn("tailcoat", Level.middle(pair[1]))
		coat.stats.reach = 90.0
		check(coat._strike() == one and (player.hp < player.max_hp()) == one, "On one floor a blow lands" if one else "across the railing none does")
		var was: float = coat.hp
		player.facing = player.position.direction_to(coat.position)
		check(player._meets(player.facing, coat.position, coat.stats.radius, 110.0, 2.0) == one, "and the shovel the same")
		check(player._in_cone(player.facing, coat.position, coat.stats.radius, 110.0, 2.0), "the tea gets over it")
		world.enemies.erase(coat)
		coat.queue_free()


func _wires() -> void:
	await house()
	for called: String in ["wires", "pantry"]:
		var rope: Dictionary = ropes_of(called)[0]
		await pull(rope)
		check(gate(called).get("lit", false), "%s: its own bell" % called)
		check(await until(func(): return gate(called).open, 14.0) > 0.0, "%s opens" % called)
		await until(func(): return not gate(called).open, 14.0)


func _relay() -> void:
	await house()
	player.immortal = true
	var three: Array = world.level.ropes.filter(func(rope): return world.level.gates[rope.gate].name.begins_with("relay")).filter(func(rope): return rope.wall.y != 0 or rope.wall.x != 0)
	three = [ropes_of("relay1")[0], ropes_of("relay2")[0], ropes_of("relay3")[0]]
	for i in 3:
		await pull(three[i])
	check(dungeon.calls.size() == 3 or gate("relay1").open, "Three ropes, three bells, one swing each (%d)" % dungeon.calls.size())
	for i in 3:
		check(await until(func(): return gate("relay%d" % (i + 1)).open, 12.0) >= 0.0, "door %d opens" % (i + 1))
		await go(gate("relay%d" % (i + 1)).back)
	check(player.position.distance_to(Level.middle(gate("relay3").back)) < 50.0, "and he is through")
	await house()  # the same man locked out behind his second door, in the middle of a dash that never ends because he is so far away
	var man: Node2D = dungeon.staff[dungeon._hook_for(number("relay1"))]
	man.mode = "free"
	man.position = Level.middle(gate("relay2").back)
	man.rush_left = 0.4
	three = [ropes_of("relay1")[0], ropes_of("relay2")[0], ropes_of("relay3")[0]]
	for i in 3:
		await pull(three[i])
	for i in 3:
		check(await until(func(): return gate("relay%d" % (i + 1)).open, 12.0) >= 0.0, "Locked out before: door %d opens in its turn all the same" % (i + 1))
		await go(gate("relay%d" % (i + 1)).back)
	await house()
	await pull(ropes_of("relay3")[0])
	check(await until(func(): return dungeon.calls.is_empty(), 14.0) > 8.0 and not gate("relay3").open, "The third bell alone brings nobody")
	player.immortal = false


func _beds() -> void:
	await house()
	check(not gate("bedroom").open, "His lordship's door is shut")
	for i in 2:
		await pull(world.level.weights[i])
		check(world.level.weights[i].get("down", false), "Pull the night cord")
		check(dungeon.needs() == {"id": "cord", "has": i + 1, "of": 2}, "and it counts (%s)" % [dungeon.needs()])
		check(gate("bedroom").open == (i == 1), "both wings have to sleep")
	check(gate("wires").open and gate("relay3").open, "their doors stay open")
	await frames(60 * 6)
	check(gate("wires").open and gate("relay1").open, "for good")
	check(dungeon.staff.filter(func(servant): return servant != null and servant.mode == "bed").size() == world.level.hooks.filter(func(hook): return world.level.weights.any(func(cord): return cord.spot == world.level.gates[hook.gate].spot)).size(), "their servants are in bed")


func _folk() -> void:
	await house(4, false)
	var kinds := {}
	for enemy in world.enemies:
		kinds[enemy.kind] = kinds.get(enemy.kind, 0) + 1
		check(not world.level.blocked(enemy.position, 12.0), "%s stands in nothing" % enemy.kind)
	print("    who lives there: %s" % kinds)
	check(kinds.get("heapling", 0) >= 2 and kinds.get("teapot", 0) + kinds.get("tailcoat", 0) >= 7, "Somebody in every wing")


func _away() -> void:
	await house()
	dungeon.ring(number("front"))
	await until(func(): return gate("front").open)
	dungeon.left()
	dungeon.back()
	check(not gate("front").open and dungeon.calls.is_empty() and dungeon.staff[0].mode == "hangs", "Whoever comes back finds everybody on his hook")


## Room to fight in, in every house: the bed at a wall, twelve tiles by nine with nothing in them, three doors, none of them the one he came
## in by, and from any corner time to walk to the furthest.
func _room() -> void:
	var seen := [0, 0, 0, 0]  # so many of the three doors hang where one sees them at once
	var most := 0.0
	for seed in range(1, 25):
		await house(seed)
		var level: RefCounted = world.level
		var room: Rect2i = dungeon.bedroom
		var head: Vector2i = level.bed.head
		check(not room.has_point(level.bed.area.get_center() + head * 3) and room.encloses(level.bed.area), "%d: the bed stands with its head to a wall" % seed)
		check((level.ropes + level.mats).all(func(thing): return dungeon.TONES.has(thing.colour)), "%d: every colour has a bell" % seed)
		var worn: Array = level.gates.filter(func(gate): return gate.has("colour")).map(func(gate): return gate.colour)
		check(worn.all(func(colour): return worn.count(colour) == 1), "%d: no two doors in the same colour" % seed)
		var view: Node2D = world.view
		check(level.ropes.all(func(rope): return view._wires.get(view._wire_name(rope.tile, rope.wall), []).any(func(wire): return wire[0] == view.ROPES[rope.colour] and not wire[2].is_empty())),
				"%d: a wire runs from every rope to its door" % seed)
		check(level.mats.size() == 3 and level.mats.all(func(mat): return mat.wall != head and not room.has_point(mat.tile + mat.wall)), "%d: a door in each of the other three" % seed)
		var free := false
		for wide: Vector2i in [Vector2i(12, 9), Vector2i(9, 12)]:
			for x in range(room.position.x, room.end.x - wide.x + 1):
				for y in range(room.position.y, room.end.y - wide.y + 1):
					free = free or not Rect2i(x, y, wide.x, wide.y).intersects(level.bed.area)
		check(free, "%d: twelve by nine are free (%s)" % [seed, room])
		for x in range(room.position.x, room.end.x):
			for y in range(room.position.y, room.end.y):
				if level.tile_at(Vector2i(x, y)) != Level.FLOOR and not level.bed.area.has_point(Vector2i(x, y)):
					check(false, "%d: something stands at %s" % [seed, Vector2i(x, y)])
		var in_by: Vector2 = Level.middle(gate("bedroom").front if room.has_point(gate("bedroom").front) else gate("bedroom").back)
		check(level.mats.all(func(mat): return Level.middle(mat.tile).distance_to(in_by) > 3.5 * Level.TILE), "%d: nobody waits for the tea in the doorway" % seed)
		var in_sight: int = level.mats.filter(func(mat): return level.is_seen_at_once(mat.wall)).size()
		seen[in_sight] += 1
		for corner: Vector2i in [room.position, room.end - Vector2i.ONE, Vector2i(room.position.x, room.end.y - 1), Vector2i(room.end.x - 1, room.position.y)]:
			for mat: Dictionary in level.mats:
				var at: Vector2 = Level.middle(corner)
				var far := 0.0
				while at.distance_to(Level.middle(mat.tile)) > lord.ON_MAT and far < 3000.0:  # as somebody walks who goes round the bed
					var next: Vector2 = at.move_toward(level.next_step(at, Level.middle(mat.tile), player.RADIUS), 8.0)
					far += maxf(at.distance_to(next), 1.0)
					at = next
				most = maxf(most, far / player.SPEED)
	print("    doors in plain sight 0 to 3: %s, the longest way %.1f s" % [seen, most])
	check(seen[0] == 0 and most <= 3.4, "one of them always, and all of them within 3.4 seconds, however long his bell rings")


## In the Bedroom, his lordship awake.
func duel(off := Vector2(150, 0)) -> void:
	await house()
	player.position = world.level.slide(lord.position, off, player.RADIUS)
	await frames(2)


func _first() -> void:
	await duel()
	check(lord.awake, "He is awake")
	check(await until(func(): return lord.mode == "reach", 3.0) > 0.0, "First of all he rings")
	var index: int = lord._last
	check(not world.level.mats.any(func(mat): return mat.has("lit")) and lord.bell.is_empty(), "nothing is lit before he pulls")
	var tugs := []
	var silent: bool = Sound.off
	Sound.off = false  # it goes to the silent sound card
	Sound._last_time.erase("rope_pulled")
	var since := [0.0]
	var reached := await until(func():
		since[0] += 1.0 / 60.0
		if Sound._last_time.has("rope_pulled"):
			tugs.append(since[0])
		return not lord.bell.is_empty() or world.level.mats.any(func(mat): return mat.has("lit")), 2.0)
	Sound.off = silent
	Sound._wanted.clear()
	check(tugs.size() > 0 and absf(tugs[0] - Dampley.TUGS) < 0.1, "one hears the rope when his arm goes down with it, not before (%s)" % [tugs.slice(0, 2)])
	check(absf(reached - 1.0) < 0.1, "that takes a second (%.1f)" % reached)
	check(world.level.mats[index].get("rings", false) and world.level.mats[index].get("lit", false) and lord.bell.get("mat") == index, "bell, light and door come together")
	var took := await until(func(): return lord.bell.is_empty(), 8.0)
	check(absf(took - 5.6) < 0.1, "more than five seconds, the first time (%.1f)" % took)
	check(lord._since_bell < 7.0, "and not again for a while")
	var again := await until(func(): return lord.mode == "reach", 25.0)
	check(again + took >= 8.0, "nine seconds between two (%.1f)" % (again + took))


## Whatever happens while he reaches: either it has rung, with its light and its door, or nothing at all is lit.
func _half_rung() -> void:
	for what: String in ["blow", "tool", "half", "leaves", "gone", "dies"]:
		await duel()
		await until(func(): return lord.mode == "reach", 5.0)
		await frames(30)
		match what:
			"blow":
				lord.hurt(40.0, Vector2(200, 0), true)
			"tool":
				lord.daze(3.0)
				lord.hold(3.0)
				lord.shove(Vector2.RIGHT, 200.0)
			"half":
				lord.hurt(lord.hp - lord.stats.hp * 0.4, Vector2.ZERO)
			"leaves", "gone":
				player.position = Level.middle(world.level.gates[number("front")].tiles[0])
			"dies":
				lord.hurt(lord.hp + 1.0, Vector2.ZERO)
		var halves := 0
		var rang := 0
		for i in 60 if what != "gone" else int((House.STAYS_OUT + 2.0) * 60.0):
			await physics_frame
			player.hp = player.max_hp()
			for mat: Dictionary in world.level.mats:
				var lit: bool = mat.get("lit", false)
				var rings: bool = is_instance_valid(lord) and not lord.bell.is_empty() and world.level.mats[lord.bell.mat] == mat
				halves += int(lit != rings or lit != mat.get("rings", false))
				rang += int(lit)
		check(halves == 0, "%s while he reaches: bell and light go together (%d pictures not)" % [what, halves])
		check((rang > 0) == (what in ["blow", "tool", "half"]), "%s: he %s" % [what, "rings all the same" if rang > 0 else "does not ring"])


## A rope comes down to him for every bell, in the colour of the door, is in his sleeve before he pulls, and never stays behind.
func _his_rope() -> void:
	world.show()
	for seed in [4, 5]:
		await house(seed)
		await duel()
		for eighth in 8:
			world.view.step = eighth
			world.view._lay(eighth)
			lord.clear_away()
			lord.alert = true
			lord.last_known = player.position
			lord._reach()
			var colour: String = world.level.mats[lord._last].colour
			var cut_short := eighth % 4 == 3
			var wrong := 0
			var held := 0
			while lord.mode == "reach":
				player.hp = player.max_hp()
				await process_frame
				var rope: Dictionary = world.view._bell_rope
				wrong += int(lord.mode == "reach" and (rope.is_empty() or rope.colour != colour))
				held += int(rope.get("held", false) and rope.up == 0.0)
				if cut_short and held == 3:
					lord._begin("sits", 2.0)
			check(wrong <= 1 and held >= 3, "View %d: the %s rope is there while he rings, and in his sleeve (%d pictures without, %d in it)" % [eighth, colour, wrong, held])
			await frames(12)
			check(not world.view._bell_rope.get("held", false), "View %d: he has let go of it%s" % [eighth, ", though something came between" if cut_short else ""])
			await frames(30)
			check(world.view._bell_rope.is_empty(), "View %d: it is gone again" % eighth)
	world.hide()


func _tea() -> void:
	await duel()
	for i in 5:
		await until(func(): return not lord.bell.is_empty(), 25.0)
		player.immortal = true
		player.position = lord._mat(lord.bell.mat)
		var before: float = lord.hp
		var took := await until(func(): return lord.bell.is_empty(), 8.0)
		check(absf(took - (5.6 if i == 0 else 4.4)) < 0.1, "Whoever has poured once has 4.4 seconds (%.1f)" % took)
		check(lord.mode == "sits" and lord.dazed, "Whoever stands on the mat is the tea: he sits")
		check(absf(before - lord.hp - (lord.stats.hp * 0.15 if i < 4 else 0.0)) < 5.0, "that costs him 15 percent, four times (%.0f)" % (before - lord.hp))
		lord.hp = lord.stats.hp
		await frames(5)
	player.immortal = false


func _served() -> void:
	await duel()
	player.immortal = true
	player.news = ""
	for i in 2:
		check(await until(func(): return not lord.bell.is_empty(), 25.0) < (4.0 if i == 0 else 25.0), "He rings")
		check(world.level.is_seen_at_once(world.level.mats[lord.bell.mat].wall) and lord._mat(lord.bell.mat).distance_to(player.position) > lord.ON_MAT, "for a door in plain sight that he has to walk to")
		check(player.news == "" and world.level.mats.filter(func(mat): return mat.has("lit")).size() == 1, "without a word, and only one mat shines (%s)" % player.news)
		await until(func(): return lord.bell.is_empty(), 8.0)
	check(await until(func(): return "the shining mat" in player.news, 60.0) > 0.0 and world.blasts.is_empty(), "After twenty seconds a word, while nothing comes down")
	await until(func(): return not lord.bell.is_empty(), 25.0)
	player.position = lord._mat(lord.bell.mat)
	await until(func(): return lord.bell.is_empty(), 8.0)
	player.news = ""
	await until(func(): return not lord.bell.is_empty(), 25.0)
	check(not "shining mat" in player.news, "and then no more")
	await duel()
	player.immortal = true
	for i in 4:
		await until(func(): return not lord.bell.is_empty(), 25.0)
		await until(func(): return lord.bell.is_empty(), 8.0)
		check(world.blasts.filter(func(blast): return blast.get("tea", false)).size() == 3, "The mat is empty: he throws the tea")
		check(world.enemies.filter(func(enemy): return enemy.kind == "tailcoat" and enemy not in dungeon.staff).size() == mini(i + 1, 2), "a coat has brought it, two at most")
	player.immortal = false


func _pan() -> void:
	await duel(Vector2(110, 0))
	lord._since_bell = 0.0
	player.immortal = false
	var along: Vector2 = lord.position.direction_to(lord._meet()).orthogonal()  # there is room for the embers
	player.position = world.level.slide(lord.position, along * 120.0, player.RADIUS)
	await until(func(): return lord.mode == "pan", 4.0)
	check(lord.mode == "pan", "Near him the pan goes up")
	var blast: Dictionary = world.blasts[-1]
	check(player.position.distance_to(blast.pos) < blast.radius and blast.left > 0.85, "over him, 0.9 s before")
	check(absf(blast.damage - lord.stats.damage) < 0.1 and lord.stats.damage > 43.0, "44 (%.0f)" % blast.damage)
	await until(func(): return lord.mode == "lid", 3.0)
	var embers: Array = world.clouds.filter(func(cloud): return cloud.has("embers"))
	check(embers.size() >= 6, "embers in stripes (%d)" % embers.size())
	var between: Vector2 = lord.position + lord.rush_direction.rotated(lord.EMBER_FAN * 0.5) * 260.0
	check(embers.all(func(cloud): return cloud.pos.distance_to(between) > cloud.radius + player.RADIUS), "with room between them")
	var lid := await until(func(): return lord.mode != "lid", 4.0)
	check(absf(lid - Dampley.LID) < 0.1, "then he looks for the lid (%.1f)" % lid)


func _carpet() -> void:
	await duel()
	lord._since_bell = 0.0
	lord.position = lord._meet() + Vector2(world.level.mats[2].wall) * 170.0
	player.position = lord._mat(0) - Vector2(world.level.mats[0].wall) * 20.0
	await until(func(): return lord.mode == "fold", 6.0)
	check(lord.mode == "fold" and lord.strip == 0, "On the carpet: he takes hold of it (%s %d)" % [lord.mode, lord.strip])
	var before: float = player.position.distance_to(lord._meet())
	player.hp = player.max_hp()
	player.grace_left = 0.0
	await until(func(): return lord.mode == "pull", 2.0)
	check(player.hp < player.max_hp(), "whoever stands on it falls")
	await until(func(): return lord.mode != "pull", 2.0)
	check(before - player.position.distance_to(lord._meet()) > 20.0, "and slides towards the bed (%.0f)" % (before - player.position.distance_to(lord._meet())))
	check(lord._next_pan, "the pan is next")
	await duel()
	lord.bell = {"mat": 2, "left": 9.0}
	player.position = lord._mat(0)
	check(lord._strip_under() == -1, "While he waits for his tea he pulls none")


func _half() -> void:
	await duel()
	lord.hurt(lord.stats.hp * 0.55, Vector2.ZERO)
	check(await until(func(): return lord.broken, 8.0) >= 0.0 and lord.mode == "nobody", "Below half he looks down his own collar")
	lord._poured = true
	lord._since_bell = 99.0
	await until(func(): return not lord.bell.is_empty(), 25.0)
	check(lord.bell.left <= 4.0 and lord.bell.left > 3.9, "the door opens sooner")
	await frames(3)
	check(lord.mode != "waits", "and he does not wait for it")


func _corpse() -> void:
	await duel(Vector2(100, 0))
	Input.action_press("play_dead")
	await until(func(): return player.looks_dead(), 5.0)
	world.blasts.clear()
	lord.bell = {}
	lord._since_bell = 99.0
	lord._begin("rest", 0.3)
	var aimed := 0
	var rang := 0
	for i in 60 * 14:
		for blast in world.blasts:
			aimed += int(blast.by == "dampley")
		rang += int(lord.mode == "reach")
		player.still_time = 9.0
		for coat in lord._coats.duplicate():
			if is_instance_valid(coat) and coat in world.enemies:
				world.enemies.erase(coat)
				coat.queue_free()
		await physics_frame
	Input.action_release("play_dead")
	check(aimed == 0, "Nothing is aimed at a corpse (%d)" % aimed)
	check(rang > 0, "but he rings")


func _leaves() -> void:
	await duel()
	player.immortal = true
	await until(func(): return not lord._coats.is_empty(), 25.0)
	lord.hurt(500.0, Vector2.ZERO)
	var left: float = lord.hp
	var inside: Vector2 = player.position
	var door := gate("bedroom")
	await go(door.front if not dungeon.bedroom.has_point(door.front) else door.back)  # just over the threshold
	await frames(20)
	check(not dungeon.in_bedroom(), "He has stepped out of the Bedroom")
	lord.hurt(500.0, Vector2.ZERO)
	check(lord.awake and lord.hp == left, "One step out does not heal him, and from there nobody hurts him (%.0f, %.0f)" % [lord.hp, left])
	player.position = inside
	await frames(5)
	lord.hurt(10.0, Vector2.ZERO)
	check(lord.hp < left, "back in, it goes on")
	await go(world.level.tile_of(world.level.start))
	await frames(60 * 5 + 5)
	check(lord.hp == lord.stats.hp and not lord.awake and lord.bell.is_empty(), "Whoever leaves finds him well again")
	check(world.enemies.size() == dungeon.staff.size() + 1 and world.blasts.is_empty(), "and the coats are gone")
	player.immortal = false


func _tools() -> void:
	await duel()
	var at: Vector2 = lord.position
	lord.daze(3.0)
	lord.shove(Vector2.RIGHT, 200.0)
	lord.drag(player.position, 200.0)
	lord.doze(3.0)
	lord.hold(3.0)
	check(not lord.lure(player.position, 3.0) and not lord.dazed and lord.sleep_left == 0.0 and lord.position == at, "Nothing stops or moves him")
	check(absf(lord.stats.hp - 9000.0) < 100.0, "9000 health on Medium (%.0f)" % lord.stats.hp)


func _end() -> void:
	await duel()
	await until(func(): return not lord.bell.is_empty(), 25.0)
	var last: Node2D = dungeon.staff.filter(func(one): return one != null)[0]
	last.mode = "free"
	last.alert = true
	last.position = player.position + Vector2(40, 0)
	check(not dungeon.is_quiet(), "One of the servants is at his heels")
	lord.hurt(99999.0, Vector2.ZERO)
	await frames(3)
	check(dungeon.won and dungeon.prizes.size() == 2, "He is beaten, two things lie there (%d)" % dungeon.prizes.size())
	check(dungeon.is_quiet(), "his servants leave off at once: nobody pays them")
	check(world.level.gates.all(func(gate): return gate.open), "and every door stands open")
	check(world.level.mats.all(func(mat): return not mat.has("rings") and not mat.has("lit")), "and the bells are silent")
	check(world.things.any(func(thing): return thing.kind == "door" and thing.pos == world.level.way_out.pos), "there is a way out")
	for prize in dungeon.prizes:
		check(not world.level.blocked(prize.pos, 10.0), "a prize stands free")
	await frames(120)
	check(world.over == "", "and the world goes on")
