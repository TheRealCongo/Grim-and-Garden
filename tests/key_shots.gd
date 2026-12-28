extends "res://tests/house_shots.gd"
## Pictures of what key, door, prizes and the two new relics look like in the game. Needs a real renderer, like house_shots.gd:
##   ... -s tests/key_shots.gd -- <folder>


func _run() -> void:
	folder = OS.get_cmdline_user_args()[0]
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self)
	await physics_frame
	world.progress.runs = 5
	load("res://seeds.gd").next = "SCALES"
	world.start()
	var player: Node2D = world.player
	player.immortal = true
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	for id: String in ["roots", "sap", "claw", "thorns"]:
		player.mutations.append(id)
	player.tiers = {"roots": 2, "claw": 3}
	player._match_synergies()
	world.view.sprouted()
	var level: RefCounted = world.level
	var door: Dictionary = world.things.filter(func(thing): return thing.kind == "door")[0]
	var holder: Node2D = null
	for enemy in world.enemies.duplicate():
		if enemy.seal and enemy.home_place == world.cellar.place:
			holder = enemy
		elif enemy != world.boss:
			world.enemies.erase(enemy)
			enemy.queue_free()
	player.position = level.slide(door.pos, Vector2(50, 20), 14.0)
	await _frames(120)
	await _shot("1_door_shut")
	world.use(world.usable())
	await _frames(40)
	await _shot("2_door_refuses")
	player.position = level.slide(level.places[world.cellar.place].pos, Vector2(90, 60), 14.0)
	await _frames(60)
	await _shot("3_holder")
	world.kill(holder)
	await _frames(190)
	await _shot("4_key")
	player.found.append("perkins")
	for i in 5:
		world.add_pile(level.slide(player.position, Vector2.from_angle(i * 1.3) * (110.0 + 20.0 * i), 14.0), 12.0, "bloom")
	await _frames(70)
	await _shot("5_perkins_a")
	await _frames(35)
	await _shot("5_perkins_b")
	await _frames(300)
	player.found.append("brass_weight")
	player.pack = {"bloom": 60.0, "burrow": 0.0, "rotten": 0.0}
	for i in 3:
		world.spawn(["turnip", "wasp", "briarling"][i], player.position + Vector2(70 + 45 * i, -14 + 14 * i))
	player.dash_cooldown = 0.0
	player._dash(Vector2.RIGHT)
	await _frames(18)
	await _shot("6_bowled_over")
	player.found.append("short_cut")
	for id: String in ["weeds", "gourd", "candle"]:
		player.relics.append(id)
	await _frames(20)
	await _shot("6b_belt")
	player.found.erase("short_cut")
	player.relics.clear()
	for enemy in world.enemies.duplicate():
		if enemy != world.boss:
			world.enemies.erase(enemy)
			enemy.queue_free()
	player.position = level.slide(door.pos, Vector2(50, 20), 14.0)
	await _frames(100)
	await _shot("7_door_open")
	world.enter("weigh_house")
	await _frames(60)
	for enemy in world.enemies.duplicate():
		if enemy != world.dungeon.delve:
			world.enemies.erase(enemy)
			enemy.queue_free()
	world.kill(world.dungeon.delve)
	for i in 900:
		if not world.dungeon.prizes.is_empty():
			break
		await physics_frame
	await _frames(30)
	player.position = world.dungeon.prizes[0].pos + Vector2(34, 60)
	await _frames(150)
	await _shot("8_prizes")
	player.position = world.dungeon.prizes[1].pos + Vector2(0, 24)
	await _frames(40)
	await _shot("9_at_the_trade")
	world.use(world.usable())
	for i in 40:
		await process_frame
	await _shot("10_trade")
	quit()
