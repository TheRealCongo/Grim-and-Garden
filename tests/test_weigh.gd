extends SceneTree
## Rule checks for the Weigh House and Alderman Suet. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/test_weigh.gd [-- _step _boards, for only those groups]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const House := preload("res://weigh_house.gd")
const Suet := preload("res://suet.gd")

var world: Node2D
var player: Node2D
var dungeon: RefCounted
var suet: Node2D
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
	for group in [_step, _boards, _grate, _plates, _heft, _weights, _heaps, _folk, _first, _room, _scale, _lump, _batted, _struck, _astray, _dots, _lean, _stamp, _chain, _falls, _yours, _diet, _dead, _leaves, _signs, _perkins, _steam, _tools, _trowel, _end]:
		var asked := OS.get_cmdline_user_args()
		if asked.is_empty() or group.get_method() in asked:
			ran += 1
			await group.call()
	Bot.release_all()
	failures += errors.report()
	if ran == 0:
		failures += 1
		print("FAIL  no such group")
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d WEIGH HOUSE CHECKS PASSED in %d groups" % [passed, ran])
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


## Into the house, by its door. `alone`: without the vermin, but for Suet and the grubs of the two plates.
func house(seed := 4, alone := true) -> void:
	Bot.release_all()
	await frames(2)
	world.progress.strata = 0
	world.start(seed)
	player = world.player
	world.open_door("weigh_house", player.position + Vector2(60, 0))
	while world.is_digging():
		OS.delay_msec(3)
		await physics_frame
	world.enter("weigh_house")
	dungeon = world.dungeon
	suet = dungeon.delve
	if alone:
		for enemy in world.enemies.duplicate():
			if enemy != suet and enemy.home_place != -2:
				world.enemies.erase(enemy)
				enemy.queue_free()
	await frames(3)


func carry(much: float) -> void:
	player.pack = {"rotten": much, "bloom": 0.0, "burrow": 0.0}


func gate(called: String) -> Dictionary:
	return world.level.gates.filter(func(one): return one.name == called)[0]


func go(tile: Vector2i) -> void:
	player.position = Level.middle(tile)
	await frames(3)


## On his own pan, that far from the rim in tiles, Suet awake and past his first lump.
func duel(far := 5.0, much := 0.0) -> void:
	await house()
	carry(much)
	suet.shown = true
	suet._knows = true
	stand(far)
	await frames(2)


## So many lumps on one side: 0 yours, 1 his.
func fat(side: int, many: int) -> void:
	for i in many:
		dungeon.lump_lands(dungeon.pan(side).get_center() + suet._over().orthogonal() * (i - 1) * 90.0)


## One blow with the real key, pointing that way.
func blow(way: Vector2) -> void:
	Bot.push("aim_", way)
	await frames(2)
	Input.action_press("shovel")
	await frames(3)
	Bot.release_all()


func stand(far: float) -> void:
	player.position = suet._rim() - suet._over() * far * Level.TILE


func until(what: Callable, most := 20.0) -> float:
	for i in roundi(most * 60.0):
		if what.call():
			return i / 60.0
		player.hp = player.max_hp()
		await physics_frame
	return -1.0


func _step() -> void:
	await house()
	var plate: Vector2i = world.level.plates[0].tile
	carry(0.0)
	await go(plate)
	check(not gate("step").open, "Empty he is too light for the plate")
	carry(49.0)
	await go(plate)
	check(not gate("step").open, "with 49 as well")
	carry(50.0)
	await go(plate)
	check(gate("step").open, "with 50 the gate goes up")
	carry(0.0)
	await go(world.level.tile_of(world.level.start))
	check(gate("step").open, "and stays up")


func _boards() -> void:
	await house()
	var tiles: Array = world.level.boards.keys()
	carry(10.0)
	await go(tiles[0])
	await frames(90)
	check(Level.tile_of(player.position) == tiles[0], "Light, the boards carry him")
	var hp: float = player.hp
	var held := []  # how long they hold somebody middling and somebody heavy
	for much: float in [49.0, 50.0]:
		dungeon._broken.clear()
		world.level.gone.clear()
		carry(0.0)
		await go(tiles[0])
		carry(much)
		held.append(await until(func(): return Level.tile_of(player.position) != tiles[0], 3.0))
	check(held[0] > 0.5 and held[0] < 0.75 and held[1] > 0.2 and held[0] > 1.7 * held[1], "the creak is a warning, and a shorter one for somebody heavy (%s)" % [held])
	check(player.position.distance_to(Level.middle(world.level.fall_to)) < Level.TILE, "then he is in the Cellar")
	check(player.hp == hp and world.level.floor_at(Level.tile_of(player.position)) == "cellar", "and nothing has happened to him")
	carry(0.0)
	await go(tiles[0])
	check(player.position.distance_to(Level.middle(world.level.fall_to)) < Level.TILE, "Through the hole falls whoever is light, too")
	await frames(60 * 16)
	await go(tiles[0])
	await frames(30)
	check(Level.tile_of(player.position) == tiles[0], "Later there is a new board")


func _grate() -> void:
	await house()
	var middle: Vector2i = world.level.heaps.filter(func(heap): return world.level.grates.has(heap.tile))[0].tile
	check(world.level.grates.has(middle), "The heap lies on the grate")
	carry(5.0)
	player.position = Level.middle(middle) + Vector2(0, 60)
	var hp: float = player.hp
	await frames(60 * 7)
	check(player.hp == hp, "Light, the steam does not reach him (%.1f)" % (hp - player.hp))
	carry(60.0)
	await frames(60 * 6)
	check(hp - player.hp >= 5.0 and hp - player.hp < 20.0, "heavy it does, a little (%.1f)" % (hp - player.hp))


func _plates() -> void:
	await house()
	var two: Array = world.level.plates.filter(func(plate): return world.level.gates[plate.gate].name == "plates")
	carry(100.0)
	await go(two[0].tile)
	check(not gate("plates").open, "One plate is not enough")
	var grub: Node2D = world.enemies.filter(func(enemy): return enemy.home_place == -2)[0]
	grub.position = Level.middle(two[1].tile)
	await frames(2)
	check(gate("plates").open, "with a grub on the other one it is")
	await house()
	grub = world.enemies.filter(func(enemy): return enemy.home_place == -2)[0]
	var before: float = grub.hp
	player.bloated = true
	grub.position = player.position + Vector2(30, 0)
	await frames(30)
	check(grub.hp == before, "and the gas of a full jar does it no harm (%.0f of %.0f)" % [grub.hp, before])
	await _shoved()
	await house()
	for enemy in world.enemies.duplicate():
		if enemy.home_place == -2:
			world.kill(enemy)
	check(dungeon._grubs() == 0, "Both grubs are dead")
	await frames(60 * 16)
	check(dungeon._grubs() == 1, "after a while there is a new one, or he would stand there for ever")


## While the gate is shut the two grubs are weights with teeth: whatever hits them only moves them, and one on a plate stays there.
func _shoved() -> void:
	await house()
	var both: Array = world.enemies.filter(func(enemy): return enemy.home_place == -2)
	var grub: Node2D = both[0]
	var two: Array = world.level.plates.filter(func(plate): return world.level.gates[plate.gate].name == "plates")
	var middle: Vector2 = Level.middle(world.level.spots[dungeon._two].room.get_center())
	both[1].position = middle + Vector2(-150, 60)
	carry(0.0)
	for how: String in ["the shovel", "the Tunnel's dash", "fire"]:
		grub.position = middle
		grub.push = Vector2.ZERO
		player.position = middle + Vector2(-40, 0)
		var hp: float = grub.hp
		match how:
			"the shovel": grub.hurt(500.0, Vector2(260, 0), true)
			"the Tunnel's dash": grub.hurt(500.0, Vector2(200, 0))
			"fire":
				grub.seeping = true
				grub.hurt(500.0, Vector2.ZERO)
				grub.seeping = false
		var from: float = grub.position.x
		await frames(30)
		check(is_instance_valid(grub) and grub.hp == hp, "%s takes nothing from a grub while the gate is shut" % how)
		if how != "fire":
			check(grub.position.x - from > 40.0, "%s shoves it (%.0f px)" % [how, grub.position.x - from])
	grub.alert = true
	grub.position = Level.middle(two[1].tile) + Vector2(20, 0)
	await frames(3)
	check(grub.get("sunk") == true and two[1].down, "On a plate it sinks in")
	player.position = middle
	for i in 5:
		grub.hurt(500.0, Vector2(0, 400))
		await frames(40)
	check(grub.position.distance_to(Level.middle(two[1].tile)) < 2.0 and two[1].down, "and nothing gets it off again (%.0f px)" % grub.position.distance_to(Level.middle(two[1].tile)))
	check(not gate("plates").open, "the gate waits for the other plate")
	var before: float = player.hp
	player.position = grub.position + Vector2(40, 0)
	await frames(120)
	check(player.hp == before, "stuck, it does no harm")
	carry(60.0)
	await go(two[0].tile)
	await frames(3)
	check(gate("plates").open and grub.get("sunk") == false, "With somebody heavy on the other one the gate opens, and it comes free")
	grub.hurt(500.0, Vector2.ZERO)
	check(grub.hp <= 0.0, "and from then on it is a grub like any other")
	# one that only strolls over a plate is not to do it alone
	await house()
	grub = world.enemies.filter(func(enemy): return enemy.home_place == -2)[0]
	two = world.level.plates.filter(func(plate): return world.level.gates[plate.gate].name == "plates")
	grub.alert = false
	grub.position = Level.middle(two[1].tile)
	await frames(1)
	check(grub.get("sunk") != true, "One that only strolls over it does not get stuck")


## The tag at the jar.
func _heft() -> void:
	await house()
	check(dungeon.marks() == [10.0, 50.0], "Two marks on the jar")
	for pair: Array in [[0.0, "light"], [10.0, "light"], [10.5, "middling"], [49.5, "middling"], [50.0, "heavy"], [100.0, "heavy"]]:
		carry(pair[0])
		check(dungeon.heft() == pair[1], "with %.1f he is %s (%s)" % [pair[0], pair[1], dungeon.heft()])


func _weights() -> void:
	await house()
	carry(0.0)
	check(not gate("scale").open, "The last gate is shut")
	check(dungeon.needs() == {"id": "weight", "has": 0, "of": 2}, "Two weights to go")
	await go(world.level.weights[0].tile)
	check(dungeon.needs().has == 1 and "one more" in player.news.to_lower(), "The first one says that there is another (%s)" % player.news)
	check(world.level.weights[0].down and not gate("scale").open, "one weight is not enough")
	await go(world.level.weights[1].tile)
	check(gate("scale").open, "two are")


func _heaps() -> void:
	await house()
	check(dungeon.heaps.size() == 4 and world.piles.size() == 4, "Four heaps (%d)" % world.piles.size())
	var first := _after(dungeon.heaps[0].pile)
	check(first == [10.0, true, 20.0], "Mulch from a new heap heals, brews and lets something grow (%s)" % [first])
	for round in 3:
		world.piles.erase(dungeon.heaps[0].pile)
		await frames(60 * 11)
		check(dungeon.heaps[0].pile in world.piles, "It comes back")
		player.news = ""
		var got := _after(dungeon.heaps[0].pile)
		check(got == [10.0, true, 0.0], "from one that has come back %d times it heals and brews all the same, but nothing grows (%s)" % [round + 1, got])
		check(("nothing grows" in player.news) == (round == 0), "and he is told so once")
	player.hp = player.max_hp()
	player.crust = 0.0
	player._compost(20.0)
	check(player.crust == 0.0, "nor does a crust")
	for i in 40:
		player.let_go()
		_after({"pos": player.position, "amount": 50.0, "family": "burrow", "stale": true})
	check(player.choices.is_empty() and player.growths() == 0, "however much of it he takes")
	carry(30.0)
	player.stale = 0.0
	player._draw_in({"pos": player.position, "amount": 30.0, "family": "rotten", "stale": true}, INF)
	var fed: float = player.composted.rotten
	player._compost(20.0)
	check(absf(player.composted.rotten - fed - 10.0) < 0.1 and absf(player.stale - 20.0) < 0.1, "half and half in the jar: half of it counts (%.1f, %.1f left)" % [player.composted.rotten - fed, player.stale])


## What 20 of this pile do to him with 50 health and a dry tank: [health, whether tea came of it, what counts for the next growth].
func _after(pile: Dictionary) -> Array:
	carry(0.0)
	player.hp = 50.0
	player.tea = 0.0
	var fed: float = player.composted.values().reduce(func(a, b): return a + b, 0.0)
	pile.pos = player.position
	player._draw_in(pile, INF)
	player._compost(20.0)
	return [snappedf(player.hp - 50.0, 0.1), player.tea > 0.0, snappedf(player.composted.values().reduce(func(a, b): return a + b, 0.0) - fed, 0.1)]


func _folk() -> void:
	await house(4, false)
	var floors := {"": 0, "loft": 0, "cellar": 0}
	for enemy in world.enemies:
		check(not world.level.blocked(enemy.position, 12.0), "%s stands in nothing" % enemy.kind)
		check(enemy == suet or enemy.position.distance_to(world.level.start) > 8.0 * Level.TILE, "and not at the door")
		floors[world.level.floor_at(Level.tile_of(enemy.position))] += 1
	print("    who lives there: %s" % floors)
	check(floors.values().all(func(many): return many >= 2), "Somebody on each floor")


func _scale() -> void:
	await duel(5.0, 100.0)
	await frames(40)
	check(suet.awake and not suet.you_are_down and dungeon.tilt == 0.0, "It hangs level, however much is in the jar (%.2f)" % dungeon.tilt)
	suet.set_physics_process(true)
	fat(0, 1)
	await frames(30)
	check(absf(dungeon.tilt - 1.0 / 3.0) < 0.01, "one lump on yours, and it sinks a third (%.2f)" % dungeon.tilt)
	world.piles.clear()
	fat(1, 2)
	await frames(30)
	check(absf(dungeon.tilt + 2.0 / 3.0) < 0.01 and suet.falls == 0, "two on his: two thirds the other way, and no more (%.2f)" % dungeon.tilt)


## His very first throw: one lump alone, and he waits.
func _first() -> void:
	await house()
	carry(0.0)
	stand(5.0)
	player.news = ""
	var thrown := 0
	var hit := 0
	var hp: float = player.hp
	var told := INF
	var until_next := 0.0
	for i in 60 * 14:
		for blast in world.blasts:
			thrown += int(blast.left > blast.time - 0.01)
		if thrown == 1:
			hit += int(world.blasts.any(func(blast): return blast.pos.distance_to(player.position) < blast.radius + player.RADIUS))
		if not suet._lumps().is_empty() and suet._lumps()[0].get("calls") == "shovel" and told == INF:
			told = i / 60.0
		if thrown > 1:
			until_next = i / 60.0
			break
		await physics_frame
	check(told < 3.0, "In the first three seconds it lies there and calls (%.1f)" % told)
	check(hit == 0 and player.hp == hp, "it lands beside him, not on him")
	check(player.news == "", "and no word of it (%s)" % player.news)
	check(until_next - told > 5.5, "and Suet waits for six seconds (%.1f)" % (until_next - told))
	await house()
	stand(5.0)
	await until(func(): return not suet._lumps().is_empty())
	await _to_the_lump()
	await blow(suet._over())
	var before: float = world.time
	await until(func(): return suet.mode != "waits", 5.0)
	check(suet._lumps(1).size() == 1 and world.time - before < 1.8, "Sent back, and he goes on at once (%.1f)" % (world.time - before))


func _to_the_lump() -> void:
	player.position = world.level.slide(suet._lumps()[0].pos, suet._over() * -40.0, player.RADIUS)
	await frames(2)


func _lump() -> void:
	await duel(5.5, 0.0)
	check(await until(func(): return world.blasts.any(func(blast): return blast.has("lump"))) > 0.0, "He throws a lump")
	check(world.blasts.any(func(blast): return blast.has("lump") and blast.pos.distance_to(player.position) < 60.0), "at him")
	stand(3.0)
	await until(func(): return not world.blasts.any(func(blast): return blast.has("lump")))
	check(suet._lumps().size() == 1 and suet._lumps()[0].amount == 30.0, "it lies there, with 30 mulch in it")
	stand(5.5)
	var most := 0
	for i in 60 * 40:
		most = maxi(most, dungeon.lies_on(0).size())
		player.hp = player.max_hp()
		await physics_frame
	check(most == Suet.CRASH, "never more than three (%d)" % most)
	suet.made = 4
	world.piles.clear()
	fat(0, 1)
	check(dungeon.lies_on(0).any(func(pile): return pile.has("lump") and pile.has("stale")), "from the fourth on nothing grows from them")
	var late: Array = _after(dungeon.lies_on(0).filter(func(pile): return pile.has("stale"))[0])
	check(late == [10.0, true, 0.0], "but they heal and brew (%s)" % [late])


func _batted() -> void:
	await duel(5.0, 0.0)
	player.relics.append("letters")
	await until(func(): return world.blasts.any(func(blast): return blast.has("lump")))
	var lump: Dictionary = world.blasts.filter(func(blast): return blast.has("lump"))[0]
	var before: float = suet.hp
	world._bat_shell(lump, player.position.direction_to(suet.position))
	await frames(45)
	check(suet._lumps(1).size() == 1, "Batted in the air, it lies on his side, and even with Return to Sender it stays one (%d)" % suet._lumps(1).size())
	check(suet.hp == before and not suet.dazed, "and does not burst")
	var pile: Dictionary = dungeon.lies_on(1)[0]
	check(not player._draw_in(pile, INF), "nobody fetches it back")
	await until(func(): return false, 10.0)
	check(pile in world.piles, "nor does he throw it again: it stays")
	player.relics.erase("letters")


## What lies on your pan, with the real key, from every corner and with every tool.
func _struck() -> void:
	await duel(5.0, 0.0)
	suet.set_physics_process(false)
	var area: Rect2 = dungeon.pan(0).grow(-0.8 * Level.TILE)
	for corner: Vector2 in [area.position, area.end, Vector2(area.position.x, area.end.y), Vector2(area.end.x, area.position.y), area.get_center()]:
		world.piles.clear()
		world.gourds.clear()
		dungeon.lump_lands(corner)
		var way: Vector2 = suet._lumps()[0].pos.direction_to(suet.position)
		player.position = world.level.slide(suet._lumps()[0].pos, way * -40.0, player.RADIUS)
		await blow(way)
		await frames(60)
		check(suet._lumps(0).is_empty() and suet._lumps(1).size() == 1, "From the corner %s it gets over the rim (%d, %d)" % [corner - area.position, suet._lumps(0).size(), suet._lumps(1).size()])
	world.piles.clear()
	fat(0, 2)
	suet._lumps()[1].pos = suet._lumps()[0].pos + Vector2(8, 8)
	await _to_the_lump()
	await blow(suet._over())
	check(world.gourds.size() == 1 and suet._lumps().size() == 1, "One blow sends one of them off")
	player.position = dungeon.pan(0).get_center()
	world.piles.clear()
	world.gourds.clear()
	dungeon.lump_lands(player.position - suet._over() * 40.0)
	await blow(suet._over())
	check(world.gourds.is_empty(), "What lies behind him it does not meet")


## Struck away from Suet it stays on your side.
func _astray() -> void:
	await duel(3.0, 0.0)
	suet.set_physics_process(false)
	dungeon.lump_lands(player.position - suet._over() * 40.0)
	suet._lumps()[0].amount = 12.0
	await blow(-suet._over())
	await frames(60)
	check(suet._lumps(0).size() == 1 and suet._lumps(1).is_empty(), "Struck away from him it only goes a little further")
	check(suet._lumps()[0].amount == 12.0, "with as much in it as before (%.0f)" % suet._lumps()[0].amount)


## What the dots promise is what the blow does.
func _dots() -> void:
	await duel(5.0, 0.0)
	suet.set_physics_process(false)
	var wrong := 0
	for i in 16:
		var way := Vector2.from_angle(TAU * i / 16.0)
		world.piles.clear()
		world.gourds.clear()
		player.position = dungeon.pan(0).get_center()
		dungeon.lump_lands(player.position + way * 50.0)
		Bot.push("aim_", way)
		await frames(3)
		var dots: Array = dungeon.lies.filter(func(one): return one.has("dot"))
		var end: Vector2 = dots[-1].pos if not dots.is_empty() else Vector2.INF
		await blow(way)
		wrong += int(world.gourds.size() != 1 or world.gourds[0].to.distance_to(end) > 6.0)
		await frames(40)
	check(wrong == 0, "Sixteen ways, and every time it lands where the last dot was (%d wrong)" % wrong)
	world.piles.clear()
	await frames(3)
	check(not dungeon.lies.any(func(one): return one.has("dot")), "Without a lump no dots")


func _lean() -> void:
	await duel(1.5, 0.0)
	check(await until(func(): return suet.mode == "lean", 8.0) > 0.0, "Near the rim he leans over it")
	var blast: Dictionary = world.blasts.filter(func(one): return one.by == "suet" and not one.has("from"))[0]
	check(player.position.distance_to(blast.pos) < blast.radius, "where he stands")
	check(blast.left > 0.7, "three quarters of a second before")
	stand(3.2)
	player.hp = player.max_hp()
	check(player.position.distance_to(blast.pos) > blast.radius + player.RADIUS, "up here three tiles are far enough")
	await until(func(): return suet.mode == "hang", 3.0)
	var hangs := await until(func(): return suet.mode != "hang", 5.0)
	check(absf(hangs - Suet.HANGS) < 0.1, "then he hangs there (%.1f)" % hangs)
	await duel(3.0)
	fat(0, 3)
	check(await until(func(): return suet.mode == "lean", 8.0) > 0.0, "Down there he leans further")
	blast = world.blasts.filter(func(one): return one.by == "suet" and not one.has("from"))[0]
	check(player.position.distance_to(blast.pos) < blast.radius + player.RADIUS, "and reaches three tiles")


func _stamp() -> void:
	await duel(3.0)
	player.immortal = true
	for i in 2:
		world.add_pile(dungeon.pan(0).get_center() + Vector2(i * 60 - 30, 40), 30.0, "bloom")
		world.piles[-1].lump = true
	suet._blows = 9
	suet._helped = true
	suet._begin("rest", 0.05)
	await until(func(): return suet.mode == "stamp", 2.0)
	check(suet.mode == "stamp", "Lumps on your pan: he stamps")
	await until(func(): return suet.mode != "stamp", 2.0)
	check(suet._lumps().is_empty(), "they hop up")
	var seen := 0
	for i in 60:
		seen = maxi(seen, world.blasts.filter(func(blast): return blast.has("lump")).size())
		player.position = dungeon.pan(0).get_center()
		await physics_frame
	check(seen == 2, "both of them (%d)" % seen)
	await until(func(): return world.blasts.is_empty(), 3.0)
	check(suet._lumps().size() >= 2, "and lie there again")
	player.immortal = false


func _chain() -> void:
	await duel(6.5)
	suet._helped = true
	suet._begin("rest", 0.05)
	await until(func(): return suet.mode == "chain", 2.0)
	check(suet.mode == "chain" and world.blasts.size() >= 4, "Far from him the chain swings (%s)" % suet.mode)
	var before: float = player.hp
	player.grace_left = 0.0
	await until(func(): return suet.mode != "chain", 2.0)
	check(before - player.hp > 13.0 and before - player.hp < 19.0, "14 for whoever stands in the stripe (%.0f)" % (before - player.hp))
	await until(func(): return suet.mode != "pull", 2.0)
	check((suet._rim() - player.position).dot(suet._over()) < 2.6 * Level.TILE and suet.mode == "lean", "it brings him to the rim, and the lean comes next")
	await duel(6.5)
	suet._helped = true
	suet._begin("rest", 0.05)
	await until(func(): return suet.mode == "chain", 2.0)
	player.position += suet._over().orthogonal() * 90.0
	before = player.hp
	await until(func(): return suet.mode not in ["chain", "pull"], 3.0)
	check(player.hp == before and suet.mode == "rest", "one step to the side, and it misses")


func _falls() -> void:
	await duel(5.0)
	suet._begin("rest", 60.0)
	fat(1, 2)
	await frames(30)
	check(suet.falls == 0 and dungeon.scale().near == 1.0, "With two his pan trembles, and holds")
	var before: float = suet.hp
	fat(0, 1)
	await _to_the_lump()
	await blow(suet._over())
	await frames(45)
	check(suet.mode == "fallen" and suet.dazed, "The third comes, and he falls")
	check(absf(before - suet.hp - suet.stats.hp * 0.15) < 1.0, "that costs him 15 percent (%.0f)" % (before - suet.hp))
	check(suet._lumps(1).is_empty() and "Down he goes" in player.news, "his side is empty again, and nobody misses that")
	await frames(30)
	check(dungeon.tilt == -1.0, "the pan is all the way down (%.2f)" % dungeon.tilt)
	await until(func(): return suet.mode != "fallen", 5.0)
	await frames(40)
	check(dungeon.tilt > -0.1, "and comes up again (%.2f)" % dungeon.tilt)
	for i in 4:
		suet.hp = suet.stats.hp
		world.piles.clear()
		fat(1, 3)
		await frames(3)
	check(suet.falls == 5, "Three are always enough, however often (%d)" % suet.falls)
	suet.hp = 100.0
	fat(1, 3)
	await frames(5)
	check(dungeon.won, "and the last one can be the end of him")


## The other way round: three on your side.
func _yours() -> void:
	await duel(5.0)
	suet._begin("rest", 60.0)
	fat(0, 2)
	await frames(30)
	check(not suet.you_are_down, "Two on yours, and nothing happens yet")
	fat(0, 1)
	await frames(40)
	check(suet.you_are_down and dungeon.tilt == 1.0, "with three you are down")
	await _to_the_lump()
	await blow(suet._over())
	await frames(3)
	check(not suet.you_are_down, "One sent back, and you are up")
	fat(0, 1)
	await frames(3)
	check(suet.you_are_down, "Down again")
	player.position = suet._lumps()[0].pos
	player.pack = {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
	Input.action_press("scoop")
	await frames(60)
	Input.action_release("scoop")
	check(not suet.you_are_down and player.pack_total() >= 29.0, "Scooped up it helps as well, and is in the jar (%.0f)" % player.pack_total())


## Whoever overlooks the lump and only hits him: is it shown again, then with a word to it, and does everything that is shown hold true?
func _signs() -> void:
	await house()
	player.immortal = true
	stand(5.0)
	var said := []
	var calm := true
	for i in 60 * 80:
		if "Hit that lump" in player.news:
			said.append(snappedf(i / 60.0, 0.1))
			calm = calm and suet.mode == "waits" and world.blasts.is_empty() and suet.clock > 4.0
			player.news = ""
		await physics_frame
	check(said.size() == 2 and said[0] > 20.0 and calm, "Twice he takes his time for it once more, after twenty seconds, and says so while nothing comes down (%s)" % [said])
	check(suet._lumps().all(func(pile): return pile.has("calls")), "they call as long as nobody has sent one back")
	fat(1, 1)
	player.news = ""
	for i in 60 * 40:
		if "Hit that lump" in player.news:
			break
		await physics_frame
	check("Hit that lump" not in player.news and not world.piles.any(func(pile): return pile.has("calls")), "after that never again")
	player.immortal = false
	await duel()
	suet._begin("rest", 60.0)
	fat(0, 2)
	fat(1, 1)
	await frames(2)
	var signs: Dictionary = dungeon.scale()
	check(signs.his == 1 and signs.yours == 2 and signs.of == 3 and signs.near == 0.0, "The needle knows both sides (%s)" % [signs])
	check(dungeon.marks().is_empty(), "The jar means nothing here, and shows no mark")
	await house()
	check(dungeon.scale().is_empty() and dungeon.marks() == [10.0, 50.0], "Before the fight there is nothing of all that")
	await go(world.level.plates[0].tile)
	carry(30.0)
	await frames(2)
	check(world.level.plates[0].on == 30.0, "A plate knows what lies on it")


func _perkins() -> void:
	await duel()
	fat(0, 1)
	check(suet._lumps()[0].unswept > world.time + 1000.0, "Perkins leaves the fat where it is")


func _diet() -> void:
	await duel(5.0, 60.0)
	suet.hurt(suet.stats.hp * 0.55, Vector2.ZERO)
	check(await until(func(): return suet.thin, 6.0) >= 0.0, "Below half he is on a diet")
	check(world.blasts.filter(func(one): return one.by == "suet" and not one.has("from")).size() == 6, "six buttons")
	check(await until(func(): return world.blasts.filter(func(one): return one.has("lump")).size() == 2, 8.0) > 0.0, "two lumps at a time")


func _dead() -> void:
	await duel(1.5, 0.0)
	Input.action_press("play_dead")
	await until(func(): return player.looks_dead(), 5.0)
	world.blasts.clear()
	suet._begin("rest", 0.9)
	var near := 0
	var leaned := false
	var lumps := 0
	for i in 60 * 14:
		leaned = leaned or suet.mode == "lean"
		for blast in world.blasts:
			near += int(blast.pos.distance_to(player.position) < blast.radius)
			lumps += int(blast.left > blast.time - 0.01)
		await physics_frame
	Input.action_release("play_dead")
	check(near == 0 and not leaned, "Nothing is aimed at a corpse (%d)" % near)
	check(lumps >= 2, "but he feels for it, now and then (%d)" % lumps)


func _leaves() -> void:
	await duel(5.0, 0.0)
	suet.hurt(500.0, Vector2.ZERO)
	await until(func(): return not suet._lumps().is_empty())
	var hurt: float = suet.hp
	var stood: bool = suet.you_are_down
	player.position = dungeon.pan(0).get_center() + suet._over().orthogonal() * (dungeon.pan(0).size.y * 0.5 + 30.0)
	await frames(3)
	check(not dungeon.on_your_pan() and suet.awake, "Whoever only steps off the pan has not left")
	var after := 0
	for i in 60 * 8:
		player.hp = player.max_hp()
		player.position = dungeon.pan(0).get_center() + suet._over().orthogonal() * (dungeon.pan(0).size.y * 0.5 + 30.0)
		after += int(world.blasts.any(func(blast): return blast.by == "suet" and blast.pos.distance_to(player.position) < 40.0))
		await physics_frame
	check(suet.hp <= hurt and suet.you_are_down == stood and suet.falls == 0, "the beam stays where it was")
	check(after > 0, "and he throws after him")
	player.position = Level.middle(gate("scale").front)
	await frames(60)
	check(suet.awake and suet.hp < suet.stats.hp, "One step out of the room does not heal him")
	await frames(60 * 4 + 5)
	check(suet.hp == suet.stats.hp and not suet.awake, "Whoever leaves finds him well again")
	check(world.piles.all(func(pile): return not pile.has("lump")) and world.blasts.is_empty(), "and nothing to take home")


## Room to fight in: ten tiles by ten, the rim beside it, and whoever backs away from him has no door behind him. One blow sends a lump over the
## rim from anywhere on it.
func _room() -> void:
	for seed in range(1, 13):
		await house(seed)
		var level: RefCounted = world.level
		check(level.pans[0].size == Vector2i(10, 10) and level.pans[1].size == Vector2i(8, 8), "%d: ten by ten, eight by eight" % seed)
		var across: Vector2 = suet._over()
		var rim: Vector2 = suet._rim()
		check(level.tile_at(Level.tile_of(rim)) == Level.FENCE and level.tile_at(Level.tile_of(rim + across * 48.0)) == Level.FLOOR and level.tile_at(Level.tile_of(rim - across * 48.0)) == Level.FLOOR, "%d: the rim lies between them" % seed)
		var scale_gate: Dictionary = level.gates.filter(func(one): return one.name == "scale")[0]
		check(absf(Vector2(scale_gate.along).dot(across)) < 0.1, "%d: the door is not behind him" % seed)
		var area: Rect2 = dungeon.pan(0).grow(-30.0)
		for spot: Vector2 in [area.position, area.end, area.get_center(), Vector2(area.position.x, area.end.y), Vector2(area.end.x, area.position.y)]:
			check(dungeon.pan(1).has_point(dungeon.lands(spot, across)), "%d: a lump from there lands on his pan" % seed)


func _steam() -> void:
	await duel(5.0)
	suet._begin("rest", 60.0)
	fat(0, 3)
	var seen := {}
	var last := []
	var same := 0
	for i in 60 * 16:
		player.hp = player.max_hp()
		if not world.level.hot.is_empty():
			var now: Array = world.level.hot.keys()
			now.sort()
			if now != last and not seen.has(i / 60):
				same += int(now == last)
				last = now
				seen[i / 60] = now.size()
		await physics_frame
	check(seen.size() >= 4 and seen.values().all(func(many): return many == 4), "Down there four of eight vents steam, again and again (%s)" % seen)
	world.piles.clear()
	await frames(60 * 4)
	check(world.level.hot.is_empty() and not dungeon.shadows.any(func(shadow): return shadow.has("vent")), "up there none")


func _tools() -> void:
	await duel(3.0, 0.0)
	var at: Vector2 = suet.position
	suet.daze(3.0)
	suet.shove(Vector2.RIGHT, 200.0)
	suet.drag(player.position, 200.0)
	suet.doze(3.0)
	suet.hold(3.0)
	check(not suet.lure(player.position, 3.0) and not suet.dazed and suet.sleep_left == 0.0 and suet.recover_left == 0.0, "Nothing stops him")
	await frames(5)
	check(suet.position.distance_to(at) < 15.0, "or moves him")
	await house()
	check(absf(suet.stats.hp - 4200.0) < 100.0, "4200 health on Medium (%.0f)" % suet.stats.hp)


## Can the shortest tool of all get at him over the rim?
func _trowel() -> void:
	await duel(0.8, 0.0)
	for step in 40:
		player.position = world.level.slide(player.position, suet._over() * 4.0, player.RADIUS)
	var far: float = player.position.distance_to(suet.position)
	check(not world.level.pans[1].has_point(Level.tile_of(player.position)), "He does not get over the rim")
	check(world.level.in_sight(player.position, suet.position), "but sees over it")
	check(far <= 85.0 + suet.stats.radius, "The trowel reaches him from the rim (%.0f of %.0f)" % [far, 85.0 + suet.stats.radius])
	print("    from the rim to his middle: %.0f px; trowel 85, shovel 110, and %.0f of him" % [far, suet.stats.radius])


func _end() -> void:
	await duel(5.0, 0.0)
	await until(func(): return not suet._lumps().is_empty())
	suet.hurt(99999.0, Vector2.ZERO)
	await frames(3)
	check(dungeon.won and dungeon.prizes.size() == 2, "He is beaten, two things lie there (%d)" % dungeon.prizes.size())
	check(world.things.any(func(thing): return thing.kind == "door" and thing.pos == world.level.way_out.pos), "and a way out")
	for prize in dungeon.prizes:
		check(not world.level.blocked(prize.pos, 10.0), "a prize stands free")
	await frames(120)
	check(world.over == "", "and the world goes on")
