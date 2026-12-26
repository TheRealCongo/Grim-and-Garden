extends SceneTree
## The same bot plays the same seeds with the old picture or the new one; both must print the same lines. -- <old|new> <seeds,...> <seconds>
const Bot := preload("res://tests/bot.gd")
func _initialize() -> void: _run()
func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var world: Node2D = load("res://world.tscn").instantiate()
	if a[0] == "old": world.get_node("View").set_script(load("res://view.gd"))
	world.progress.path = ""
	load("res://ui/settings.gd").now.pause_away = false
	root.add_child(world)
	await physics_frame
	for s in a[1].split(","):
		seed(9)
		Bot.release_all()
		await process_frame
		await physics_frame
		world.start(int(s))
		var bot := Bot.new()
		var i := 0
		while i < 60 * int(a[2]) and world.over == "":
			bot.step(world)
			await physics_frame
			i += 1
			if i % 60 == 0:
				print("STATE %s %d %s %s %s %d %d %s" % [s, i, var_to_str(world.player.position), world.player.hp, world.player.pack_total(), world.enemies.size(), world.piles.size(), hash(world.enemies.map(func(e): return [e.position, e.hp]))])
		print("STATE %s END %d %s seals %d earned %d" % [s, i, world.over, world.seals, world.earned])
	quit()
