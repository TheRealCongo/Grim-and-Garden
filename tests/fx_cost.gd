extends SceneTree
## What the picture of a heavy fight costs: 45 vermin on the screen, swinging and spraying without a pause. Always the same fight,
## so that two versions of the game can be compared picture by picture. Run them in turns, whatever else the PC does then falls on both:
##   godot --path <version> --resolution 2560x1440 --fixed-fps 60 --disable-vsync -s <this file> -- <file for the numbers> [low]
## Every line of that file is a picture: script (following the rules and drawing) and graphics card, in milliseconds, health of all vermin.

const Bot := preload("res://tests/bot.gd")
const Settings := preload("res://ui/settings.gd")
const VERMIN := 45
const TICKS := 700


func _initialize() -> void:
	_run()


func _run() -> void:
	var given := OS.get_cmdline_user_args()
	load("res://ledger.gd").path = ""
	var world: Node2D = Bot.open(self)
	await physics_frame
	world.start(3)
	if "low" in given:
		Settings.change("graphics", "low")
	Settings.now.shake = 0.0
	var screen := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(screen, true)
	var player: Node2D = world.player
	player.immortal = true
	for enemy in world.enemies.duplicate():
		world.enemies.erase(enemy)
		enemy.queue_free()
	world.boss = null
	var spot := Vector2(4632, 3768)  # open ground in the garden of this run
	player.position = spot
	for i in 60:
		await process_frame
	var dice := RandomNumberGenerator.new()
	dice.seed = 1
	world.view.set_physics_process(false)  # by hand, to see how long it takes
	var places := range(VERMIN).map(func(i): return spot + Vector2.from_angle(dice.randf_range(-1.3, 1.3) - PI / 4.0) * (dice.randf_range(60.0, 115.0) if i % 3 == 0 else dice.randf_range(115.0, 330.0)))
	var vermin := []
	vermin.resize(VERMIN)
	var file := FileAccess.open(given[0], FileAccess.WRITE)
	for tick in TICKS:
		player.position = spot
		player.pack = {"rotten": 20.0, "bloom": 20.0, "burrow": 20.0}
		world.piles.clear()
		for i in VERMIN:  # everybody has a place, a third of them within reach of the shovel, and whoever dies is replaced
			if vermin[i] == null or vermin[i].hp <= 0.0:
				vermin[i] = world.spawn(["turnip", "grub", "puffer", "wasp"][i % 4], places[i])
				vermin[i].recover_left = 1000.0
			vermin[i].position = places[i]
		Bot.push("aim_", Vector2(1, -1))
		Input.action_press("shovel")
		Input.action_press("spray")
		await physics_frame
		var began := Time.get_ticks_usec()
		world.view._physics_process(1.0 / 60.0)
		var followed := (Time.get_ticks_usec() - began) / 1000.0
		await process_frame
		await RenderingServer.frame_post_draw
		var health := 0.0
		for enemy in world.enemies:
			health += enemy.hp
		if tick >= 100:
			file.store_line("%.3f %.3f %.3f" % [followed + world.view.draw_time, RenderingServer.viewport_get_measured_render_time_gpu(screen), health])
	file.close()
	Bot.release_all()
	quit()
