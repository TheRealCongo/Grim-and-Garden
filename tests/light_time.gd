extends SceneTree
## How long a house takes to light the next room: ... -s tests/light_time.gd -- weigh_house

const Bot := preload("res://tests/bot.gd")


func _initialize() -> void:
	var world: Node2D = Bot.open(self, false)
	var kind: String = OS.get_cmdline_user_args()[0]
	await physics_frame
	world.start(4)
	world.open_door(kind, world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter(kind)
	await physics_frame
	var view = world.view
	for i in world.level.gates.size():  # nothing else changes what one sees
		world.level.open_gate(i, true)
		var began := 0
		var took := 0.0
		var calls := 0
		while not world.level.fresh.is_empty() or view._light_up_next > 0:  # as in the game: the walls first, a few in every frame
			began = Time.get_ticks_usec()
			view._light_rooms(false)
			took = maxf(took, (Time.get_ticks_usec() - began) / 1000.0)
			calls += 1
		began = Time.get_ticks_usec()
		view.queue_redraw()
		await process_frame
		await process_frame
		print("gate %d light in %d frames, the longest %.1f ms, the two frames after it %.1f ms" % [i, calls, took, (Time.get_ticks_usec() - began) / 1000.0])
	for i in world.level.rooms.size():
		var room: Dictionary = world.level.rooms[i]
		if room.way:
			continue
		world.player.position = world.level.slide(world.level.middle(room.area.get_center()), Vector2.ZERO, 18.0)
		var began := Time.get_ticks_usec()
		view._light_rooms()
		var took := (Time.get_ticks_usec() - began) / 1000.0
		began = Time.get_ticks_usec()
		view.queue_redraw()
		await process_frame
		await process_frame
		print("room %d light %.1f ms, the two frames after it %.1f ms" % [i, took, (Time.get_ticks_usec() - began) / 1000.0])
	Bot.release_all()
	quit()
