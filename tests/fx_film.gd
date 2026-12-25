extends SceneTree
## Films the attacks (fx.gd) one after the other, picture by picture and always the same way, so that before and after can be laid
## side by side. Needs a real renderer (run it through run_hidden.py), reads and saves nothing but the pictures:
##   godot --path . --resolution 1920x1080 --fixed-fps 60 -s tests/fx_film.gd -- <folder> <scene,scene@degrees,...> [strata, from 1] [low]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")
const LENGTHS := {"miss": 40, "swing": 130, "all": 45, "one": 75, "many": 80, "dash": 40, "scoop": 60, "dead": 110, "boss": 70, "solo": 45, "ten": 95, "sand": 150, "empty": 60}

var world: Node2D
var folder := ""
var spot := Vector2.ZERO


func _initialize() -> void:
	_run()


func _run() -> void:
	var given := OS.get_cmdline_user_args()
	folder = given[0]
	Ledger.path = ""
	world = Bot.open(self)
	await physics_frame
	if "low" in given:
		load("res://ui/settings.gd").change("graphics", "low")
		load("res://ui/settings.gd").now.shake = 0.0
	var number := maxi(int(given[2]), 1) if given.size() > 2 else 1
	world.progress.keys.assign(world.Content.STRATA.slice(0, number - 1).map(func(entry): return entry.boss))
	world.progress.strata = number - 1
	world.start(3)
	world.time = 60.0
	world.get_node("HudLayer").visible = false
	for i in 5:
		await physics_frame
	spot = _open_spot()
	for i in 30:
		await physics_frame
	for scene: String in given[1].split(","):
		await _play(scene)
	quit()


## The emptiest place that no hidden room or vermin is near.
func _open_spot() -> Vector2:
	var best := INF
	var found := Vector2.ZERO
	for y in range(6, world.level.size.y - 6, 2):
		for x in range(6, world.level.size.x - 6, 2):
			var much := 0.0
			for dy in range(-6, 7):
				for dx in range(-6, 7):
					if world.level.tile_at(Vector2i(x + dx, y + dy)) != Level.FLOOR:
						much += 3.0 if maxi(absi(dx), absi(dy)) < 4 else 1.0
			var at := Level.middle(Vector2i(x, y))
			for thing in world.pots + world.plants.map(func(plant): return plant.pos) + world.geysers.map(func(geyser): return geyser.pos):
				much += 6.0 if thing.distance_to(at) < 260.0 else 0.0
			if much < best:
				best = much
				found = at
	print("SPOT ", found, " clutter ", best)
	return found


func _foe(kind: String, way: Vector2, gap: float) -> Node2D:
	var enemy: Node2D = world.spawn(kind, world.player.position + way.normalized() * gap)
	enemy.recover_left = 1000.0
	enemy.alert = true
	return enemy


func _play(scene: String) -> void:
	print("SCENE ", scene, " at ", Time.get_ticks_msec())
	seed(7)
	Bot.release_all()
	for enemy in world.enemies.duplicate():
		if enemy != world.boss or scene != "boss":
			world.enemies.erase(enemy)
			enemy.queue_free()
			if enemy == world.boss:
				world.boss = null
	for list in [world.piles, world.clouds, world.blasts]:
		list.clear()
	if world.view.get("effects") != null:
		world.view.effects.clear()
	var player = world.player
	player.let_go()
	player.hp = player.max_hp()
	player.position = spot
	player.pack = {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
	player.bloated = false
	player.news_left = 0.0
	world.banner_left = 0.0
	var shown := scene
	var right := Vector2(1, -1).normalized().rotated(deg_to_rad(float(scene.get_slice("@", 1))) if "@" in scene else 0.0)  # to the right on the screen
	scene = scene.get_slice("@", 0)
	var down := Vector2(1, 1).normalized()
	player.facing = right
	player.aim = right
	match scene:
		"miss":
			pass
		"swing":  # two that die at the third blow, a heavy one
			_foe("turnip", right, 78.0)
			_foe("turnip", right.rotated(1.1), 84.0)
			_foe("grub", right.rotated(-0.8), 100.0)
		"solo":
			_foe("turnip", right, 88.0).hp = 20.0
		"all":
			for i in 7:
				_foe(["turnip", "grub", "puffer"][i % 3], right.rotated(lerpf(-1.3, 1.3, i / 6.0)), 80.0 + 34.0 * (i % 2)).hp = 24.0
		"one", "empty":
			player.pack.rotten = 60.0
			if scene == "one":
				_foe("turnip", right, 130.0)
		"many":
			player.pack = {"rotten": 0.0, "bloom": 60.0, "burrow": 0.0}
			for i in 7:
				_foe(["turnip", "grub", "puffer"][i % 3], right.rotated(lerpf(-0.42, 0.42, (i * 3 % 7) / 6.0)), 80.0 + 19.0 * i)
		"ten":
			player.pack = {"rotten": 30.0, "bloom": 0.0, "burrow": 30.0}
			for i in 10:
				_foe(["turnip", "grub", "puffer", "wasp", "turnip"][i % 5], right.rotated(lerpf(-0.55, 0.55, (i * 3 % 10) / 9.0)), 78.0 + 17.0 * i)
		"sand":  # the pale path to the left of the spot
			player.position = spot - right * 150.0
			player.pack.rotten = 60.0
			_foe("turnip", right, 88.0)
		"scoop":
			for i in 4:
				world.add_pile(spot + right.rotated(i * 0.7 - 1.0) * (80.0 + 12.0 * i), 9.0, ["rotten", "bloom", "burrow"][i % 3])
		"boss":
			if world.boss == null:
				world.spawn(world.strata.boss, spot)
			world.boss.position = spot + right * 118.0
			world.boss.awake = true
			world.boss.recover_left = 1000.0
			world.boss.set_physics_process(false)
			player.pack.burrow = 60.0
	for i in 12:
		await physics_frame
	for tick in LENGTHS[scene]:
		match scene:
			"miss":
				_press("shovel", tick == 6)
			"swing":
				_press("shovel", tick in [6, 40, 74])
			"all", "solo":
				_press("shovel", tick == 6)
			"sand":
				_press("shovel", tick == 6)
				_press("spray", tick >= 36 and tick < 90)
			"one", "many", "empty":
				_press("spray", tick >= 6 and tick < 55)
			"ten":
				_press("spray", tick >= 6 and tick < 55)
				_press("shovel", tick in [60, 85])
			"dash":
				_press("dash", tick == 6)
				Bot.push("", right if tick < 20 else Vector2.ZERO)
			"scoop":
				_press("scoop", tick >= 6 and tick < 50)
			"dead":
				_press("play_dead", tick >= 6 and tick < 70)
			"boss":
				if world.boss != null:
					world.boss.flash_left = maxf(world.boss.flash_left - 1.0 / 60.0, 0.0)
				_press("shovel", tick == 6)
				_press("spray", tick >= 34 and tick < 62)
		await physics_frame
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().get_region(Rect2i(480, 170, 960, 680)).save_jpg("%s/%s_%03d.jpg" % [folder, shown, tick], 0.95)
	Bot.release_all()
	for i in 20:
		await physics_frame


func _press(action: String, down: bool) -> void:
	if down:
		Input.action_press(action)
	else:
		Input.action_release(action)
