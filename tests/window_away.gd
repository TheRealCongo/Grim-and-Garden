extends SceneTree
## Do the figures survive it when the window is put away? window_away.gd -- <folder for pictures> [way ...]
## Counts the cells of world3d/keep.gd that count as painted and are empty: whoever looks like that is invisible.
## Needs a real renderer: through tests/run_hidden.py. "lost_..." and "cure_..." make the card forget them; up to BETA 1.3.1 nobody
## came back from that.

const Bot := preload("res://tests/bot.gd")
const Settings := preload("res://ui/settings.gd")
const WAYS := ["nothing", "minimised", "sized", "exclusive", "borderless", "title", "menu", "menu_exclusive", "menu_messages", "new_world", "lost_away", "lost_quietly", "stands", "cure_paused", "cure_played", "cure_window", "cure_title"]

var world: Node2D
var folder := ""
var painted := 0
var draws := 0
var last_painted := -1
var twice := 0  # drawn again before the first was painted
var lost := 0


func _initialize() -> void:
	_run()


func _frames(many: int) -> void:
	for i in many:
		await process_frame


## [cells, empty ones, his empty ones]
func _count() -> Array:
	var view: Node2D = world.view
	await RenderingServer.frame_post_draw
	var picture: Image = view.keep.get_texture().get_image()
	var empty := 0
	var his := 0
	for cell in view.keep._cells.values():
		if not cell.source.has_area() or picture.get_region(Rect2i(cell.source)).get_used_rect().has_area():
			continue
		empty += 1
		if empty <= 3 and view.keep._cells.size() < 900:
			print("      empty: ", cell.key, " last seen ", view.keep._frame - cell.used, " frames ago, ", cell.source)
		if cell.key[0] is Array:
			his += 1
	return [view.keep._cells.size(), empty, his]


## The card forgets what has been painted into it, and tells nobody.
func _lose() -> void:
	var keep: SubViewport = world.view.keep
	RenderingServer.canvas_item_clear(keep._item)
	RenderingServer.viewport_set_clear_mode(keep.get_viewport_rid(), RenderingServer.VIEWPORT_CLEAR_ONLY_NEXT_FRAME)
	keep.render_target_update_mode = SubViewport.UPDATE_ONCE
	await _frames(3)


func _messages() -> void:
	OS.execute("python", [ProjectSettings.globalize_path("res://tests/window_away.py"), str(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE))])


func _walk(seconds: float) -> void:
	var end := Time.get_ticks_msec() + seconds * 1000.0
	var side := 0
	while Time.get_ticks_msec() < end:
		Bot.push("", Vector2.RIGHT.rotated(side * PI / 4.0))
		side += 1
		var next := Time.get_ticks_msec() + 350
		while Time.get_ticks_msec() < next:
			await process_frame
	Bot.release_all()
	world.player.hp = world.player.max_hp()


func _picture(name: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, name])
	world.view.keep.get_texture().get_image().save_png("%s/%s_kept.png" % [folder, name])


func _mode(mode: int, seconds: float) -> void:
	DisplayServer.window_set_mode(mode)
	await create_timer(seconds, true).timeout


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	world = Bot.open(self)
	await physics_frame
	world.start(11)
	for i in 8:
		world.spawn("turnip", world.player.position + Vector2(140, 0).rotated(i * TAU / 8))
	physics_frame.connect(func(): world.player.hp = world.player.max_hp())
	RenderingServer.frame_post_draw.connect(func(): painted += 1)
	world.view.draw.connect(func():
		draws += 1
		if painted == last_painted:
			twice += 1
			if world.view.keep._fresh:
				lost += 1
		last_painted = painted)
	print("engine ", RenderingServer.get_video_adapter_name(), " ", RenderingServer.get_current_rendering_driver_name())
	for way: String in words.slice(1) if words.size() > 1 else WAYS:
		world.view.keep.empty()
		await _walk(4.0)
		var before: Array = await _count()
		twice = 0
		lost = 0
		var p := painted
		var d := draws
		var drawn := Engine.get_frames_drawn()
		var ticks := Engine.get_process_frames()
		match way:
			"minimised":
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
				print("   can draw: ", DisplayServer.window_can_draw(), " size ", root.size, " scale ", root.get_final_transform().get_scale())
				await _walk(3.0)
				print("   behind it: frames ", Engine.get_process_frames() - ticks, " drawn ", Engine.get_frames_drawn() - drawn, " painted ", painted - p, " view drew ", draws - d, " mode ", DisplayServer.window_get_mode(), " can draw ", DisplayServer.window_can_draw())
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
			"minimised_paused":
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
				paused = true
				await _frames(90)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
				paused = false
			"pause_then_minimised":
				paused = true
				await _frames(20)
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
				await _frames(90)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
				paused = false
			"sized":
				for size in [Vector2i(900, 500), Vector2i(1600, 900), Vector2i(1280, 720)]:
					DisplayServer.window_set_size(size)
					await _frames(10)
			"exclusive":
				await _mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN, 0.5)
				await _walk(1.0)
				await _mode(DisplayServer.WINDOW_MODE_MINIMIZED, 1.0)
				await _mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN, 1.0)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
			"borderless":
				await _mode(DisplayServer.WINDOW_MODE_FULLSCREEN, 0.5)
				await _walk(1.0)
				await _mode(DisplayServer.WINDOW_MODE_MINIMIZED, 1.0)
				await _mode(DisplayServer.WINDOW_MODE_FULLSCREEN, 1.0)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
			"title":
				root.remove_child(world)
				await _frames(20)
				root.add_child(world)
			"menu":  # as the player says: pause, away, back, on
				world.get_node("HudLayer/Hud")._pause()
				await _frames(60)
				await _mode(DisplayServer.WINDOW_MODE_MINIMIZED, 2.0)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
				await _frames(60)
				world.get_node("HudLayer/Hud")._paused_chose("close")
			"menu_exclusive":
				await _mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN, 0.5)
				await _walk(2.0)
				world.get_node("HudLayer/Hud")._pause()
				await _frames(60)
				await _mode(DisplayServer.WINDOW_MODE_MINIMIZED, 2.0)
				await _mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN, 0.5)
				world.get_node("HudLayer/Hud")._paused_chose("close")
				await _walk(1.0)
				print("   in it: ", await _count(), " size ", root.size)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
			"menu_messages":  # what a click into another window does, by itself
				Settings.now.pause_away = true
				_messages()
				await _frames(60)
				print("   paused by it: ", paused)
				Settings.now.pause_away = false
				if world.get_node("HudLayer/Hud").screen != null:
					world.get_node("HudLayer/Hud")._paused_chose("close")
			"lost_away":
				world.get_node("HudLayer/Hud")._pause()
				await _frames(20)
				await _lose()
				_messages()
				await _frames(60)
				world.get_node("HudLayer/Hud")._paused_chose("close")
			"lost_quietly":
				paused = true
				await _lose()
				paused = false
				await _frames(3)
				print("   at once: ", await _count())
				await _picture("lost_quietly_at_once")
				await _walk(14.0)
				print("   14 s later: ", await _count())
			"stands":  # everybody stays where he is: nobody has a pose he has not had
				for enemy in world.enemies:
					enemy.set_physics_process(false)
				await create_timer(5.0).timeout
				await _picture("stands_before")
				paused = true
				await _lose()
				paused = false
				await _frames(20)
				await _picture("stands_after")
				print("   20 frames later: ", await _count())
				await create_timer(14.0).timeout
				await _picture("stands_later")
				print("   14 s later: ", await _count())
				for enemy in world.enemies:
					enemy.set_physics_process(true)
			"cure_paused":  # there and back in the settings, while the game waits
				paused = true
				await _lose()
				Settings.change("graphics", "medium")
				await _frames(10)
				Settings.change("graphics", "high")
				await _frames(10)
				paused = false
			"cure_played":  # there, a moment of play, and back
				await _lose()
				Settings.change("graphics", "medium")
				await _frames(30)
				Settings.change("graphics", "high")
			"cure_window":
				await _lose()
				await _mode(DisplayServer.WINDOW_MODE_FULLSCREEN, 0.5)
				await _mode(DisplayServer.WINDOW_MODE_WINDOWED, 0.5)
			"cure_title":
				await _lose()
				root.remove_child(world)
				await _frames(20)
				root.add_child(world)
			"new_world":
				world.progress.strata = 1
				world.start(12)
				for i in 6:
					world.spawn("wasp" if i % 2 else "turnip", world.player.position + Vector2(140, 0).rotated(i * TAU / 6))
		await _frames(30)
		var after: Array = await _count()
		await _picture(way)
		await _walk(2.0)
		print(way, ": cells, empty, his empty: before ", before, " after ", after, " after 2 s more ", await _count(), " | drawn twice for one painting ", twice, ", with new cells ", lost, " | hp ", world.player.hp, " over '", world.over, "'")
	quit()
