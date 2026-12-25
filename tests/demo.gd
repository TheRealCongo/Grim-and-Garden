extends SceneTree
## Shows the game off in a few staged scenes, played by the bot. Needs a real renderer (run it through run_hidden.py):
##   godot --path . -s tests/demo.gd -- <seed> [picture folder] [strata2, strata3, strata4 or descent]      add --write-movie <file> before -s to record it

const Bot := preload("res://tests/bot.gd")

var world: Node2D
var folder := ""


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[1] if words.size() > 1 else ""
	world = Bot.open(self)
	await physics_frame
	if "strata2" in words:
		await _later(int(words[0]), 1, ["loom", "nursery", "elite"])
		quit()
		return
	if "strata3" in words:
		await _later(int(words[0]), 2, ["colours", "range", "elite"])
		quit()
		return
	if "strata4" in words:
		await _later(int(words[0]), 3, ["banquet", "pendulum", "elite"])
		quit()
		return
	if "descent" in words:
		await _descent(int(words[0]))
		quit()
		return
	world.start(int(words[0]))
	await _play("start", 20.0)
	await _visit("ambush", 14.0)
	await _visit("vigil", 9.0)
	_grow_strong()
	await _visit("boss", 20.0)
	Bot.release_all()
	world.progress.seeds = 21
	world.finish("lost")
	for i in 240:
		if i in [110, 115, 170, 175]:  # from the obituary to the bench, then the first thing on it
			var key := InputEventKey.new()
			key.keycode = KEY_F
			key.physical_keycode = KEY_F
			key.pressed = i in [110, 170]
			Input.parse_input_event(key)
		await physics_frame
	await _picture("bench")
	quit()


func _later(run_seed: int, strata: int, stops: Array) -> void:
	world.progress.keys.assign(world.Content.STRATA.slice(0, strata).map(func(entry): return entry.boss))
	world.progress.strata = strata
	world.start(run_seed)
	await _play("wilds", 14.0)
	for stop in stops:
		await _visit(stop, 9.0)
	_grow_strong()
	await _visit("boss", 26.0)
	Bot.release_all()


## Every way down there is, from the last blow to the landing.
func _descent(run_seed: int) -> void:
	for strata in world.Content.STRATA.size() - 1:
		world.progress.strata = strata
		world.start(run_seed)
		_grow_strong()
		world.player.position = world.boss.position + Vector2(120, 60)
		world.boss.awake = true
		await physics_frame
		if "buried" in world.boss:
			world.boss.buried = false
		world.boss.hurt(1000000.0, Vector2.ZERO)
		while world.over == "":
			Bot.look_down(world, 3.0)
			await physics_frame
			var left: float = roundf(world.descent * 60.0)
			if left in [270.0, 162.0, 126.0, 96.0, 66.0, 36.0, 12.0]:
				await _picture("descent%d_%03d" % [strata + 1, 546 - left])
		await physics_frame
		await process_frame
		world.get_node("HudLayer/Hud").screen.down.emit()
		await _play("landed%d_" % (strata + 2), 4.0)


func _grow_strong() -> void:
	for id in ["burst", "pumpkin", "worm", "thorns", "sap"]:
		if id in world.Content.MUTATIONS and id not in world.player.mutations:
			world.player.mutations.append(id)
	while world.seals < world.SEALS_NEEDED:
		world.earn_seal()


func _visit(type: String, seconds: float) -> void:
	for place in world.level.places:
		if place.type == type and world.over == "":
			world.player.hp = world.player.max_hp()
			var edge: Vector2 = place.pos + Vector2(place.radius - 3.0, 0) * world.TILE
			world.player.position = place.pos if world.level.blocked(edge, 20.0) else edge
			world.camera.reset_smoothing()
			await _play(type, seconds)
			return


func _play(title: String, seconds: float) -> void:
	var bot := Bot.new()
	for i in int(seconds * 60.0):
		if world.over != "":
			break
		bot.step(world)
		await physics_frame
		if i % 240 == 200:
			await _picture("%s%d" % [title, i / 60])
	Bot.release_all()


func _picture(title: String) -> void:
	if folder != "":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/demo_%s.png" % [folder, title])
		print(title, " ", Engine.get_frames_per_second(), " fps, ", roundi(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0), " MB of textures for ", world.view.sheets.keys())
