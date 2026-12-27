extends SceneTree
## The same moments, in the old picture or the new one. -- <old|new> <wide> <high> <folder> <seed> <strata> <moments,...> [preset]
const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Settings := preload("res://ui/settings.gd")
func _initialize() -> void: _run()
func frames(n: int) -> void:
	for i in n: await process_frame
func shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	var p := root.get_texture().get_image()
	p.convert(Image.FORMAT_RGB8)
	p.save_png(path)
func hold(action: String, n: int) -> void:
	Input.action_press(action)
	await frames(n)
	Input.action_release(action)
func _run() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(int(a[1]), int(a[2]))
	seed(4)
	Settings.path = ""
	var world: Node2D = load("res://world.tscn").instantiate()
	if a[0] == "old": world.get_node("View").set_script(load("res://view.gd"))
	world.progress.path = ""
	Settings.now.pause_away = false
	if a.size() > 7:
		Settings.now.graphics = a[7]
		Settings.now.resolution = Settings.PRESETS[a[7]].resolution
	root.add_child(world)
	await physics_frame
	call_group("picture", "adopt")
	world.progress.keys.assign(world.Ledger.BOSSES)
	world.progress.strata = int(a[5]) - 1
	var t := Time.get_ticks_msec()
	world.start(int(a[4]))
	print("WORLD READY after ", Time.get_ticks_msec() - t, " ms")
	await frames(10)
	var out := a[3] + "/" + a[0] + "_"
	for word: String in a[6].split(","):
		world.player.hp = world.player.max_hp()
		var name := word.get_slice(":", 0)
		var more := word.get_slice(":", 1) if ":" in word else ""
		match name:
			"start": await frames(20)
			"tile":
				world.player.position = Level.middle(Vector2i(int(more.get_slice("x", 0)), int(more.get_slice("x", 1))))
				await frames(30)
			"place":
				for place in world.level.places:
					if place.type == more: world.player.position = place.pos + Vector2(70, 70)
				await frames(30)
			"foes":  # three of them round him, asleep to the rules
				for enemy in world.enemies.duplicate():
					if enemy.kind == "turnip" and enemy.position.distance_to(world.player.position) > 400.0 and int(more) > 0:
						more = str(int(more) - 1)
						enemy.position = world.player.position + Vector2.from_angle(int(more) * 2.1 + 0.4) * (105.0 + 20 * int(more))
				for enemy in world.enemies: enemy.set_physics_process(false)
				await frames(12)
			"bring":  # one of each kind up to him, wide awake
				for kind in more.split("+"):
					for enemy in world.enemies:
						if enemy.kind == kind and enemy.position.distance_to(world.player.position) > 260.0:
							enemy.position = world.player.position + Vector2.from_angle(more.find(kind) * 0.7 + 3.4) * 190.0
							break
			"near":  # to the nearest turnip
				var best = null
				for enemy in world.enemies:
					if enemy.kind == "turnip" and (best == null or enemy.position.distance_to(world.player.position) < best.position.distance_to(world.player.position)): best = enemy
				world.player.position = best.position + Vector2(90, 40)
				await frames(12)
			"walk": Input.action_press(more); await frames(24)
			"stop": Bot.release_all(); await frames(12)
			"swing": Bot.push("aim_", Vector2.from_angle(float(more))); Input.action_press("shovel"); await frames(8)
			"spray": Bot.push("aim_", Vector2.from_angle(float(more))); Input.action_press("spray"); await frames(30)
			"scoop": Input.action_press("scoop"); await frames(20)
			"lie": Input.action_press("play_dead"); await frames(int(more) if more != "" else 70)
			"up": Input.action_release("play_dead"); await frames(40)
			"turn":
				for i in int(more): await hold("turn", 2); await frames(28)
			"glide": Input.action_press("turn"); await frames(2); Input.action_release("turn"); await frames(7)
			"mulch": for f in world.player.pack: world.player.pack[f] = float(more) if more != "" else 25.0
			"tool":
				var Tools := load("res://tools.gd")
				world.player.set({"hand": "held", "back": "worn"}[Tools.TOOLS[more].place], Tools.made(more, 0)); world.view.dress(); await frames(4)
			"wear":
				world.Ledger.wearing.clear()
				for pair in more.split("+"): world.Ledger.wearing[pair.get_slice("=", 0)] = pair.get_slice("=", 1)
				world.view.dress(); await frames(4)
			"grow":
				world.player.mutations.assign(more.split("+")); await frames(4)
			"flying":  # thorns, a gourd and a wire, all just behind the nearest things and the turnips round him
				for enemy in world.enemies: enemy.set_physics_process(false)
				var to_us: Vector2 = Vector2(1, 1).normalized()
				var by: Array = (world.enemies + world.things.map(func(thing): return {"position": thing.pos})).filter(func(one): return one.position.distance_to(world.player.position) < 260.0)
				for one in by.slice(0, 7):
					world.shoot(one.position - to_us * 26.0 - Vector2(1, -1).normalized() * 30.0, Vector2(1, -1).normalized(), 0.0, null, "needler")
				world.wires.append({"a": world.player.position - to_us * 30.0 + Vector2(-80, 80), "b": world.player.position - to_us * 30.0 + Vector2(80, -80)})
				world.gourds.append({"from": world.player.position - to_us * 60.0 + Vector2(-90, 90), "to": world.player.position - to_us * 60.0 + Vector2(90, -90), "left": 0.4})
				await frames(2)
			"abyss":  # the floor opens, he looks into it, and is pulled down; "wait" from here on
				for enemy in world.enemies:
					enemy.set_physics_process(false)
					enemy.position = Vector2(-9000, -9000)
				world._open_abyss()
				world.descent = world.GRAB_TIME
				await frames(70)
				world._peer()
			"boss":  # the boss of this world stands before him: boss:<move>x<frame>x<how he is turned>; frame -1: he goes on moving (belch, inhale, toast)
				var boss = world.boss
				for enemy in world.enemies:
					enemy.set_physics_process(false)
					if enemy != boss and enemy.position.distance_to(boss.position) < 900.0: enemy.position = Vector2(-9000, -9000)
				world.player.position = boss.position + Vector2(-125, 125)  # beside him on the picture
				boss.awake = true
				boss.mode = "rest"
				boss.set("buried", false)
				boss.act = more.get_slice("x", 0)
				var many: float = world.view.art.characters["duke_foot" if boss.get("broken") else boss.kind].anims[boss.act].count
				boss.act_left = boss.ACT_TIME * (1.0 - (float(more.get_slice("x", 1)) + 0.5) / many)
				if more.get_slice("x", 1) == "-1": boss.mode = boss.act
				if world.view.motion.has(boss): world.view.motion[boss].facing = float(more.get_slice("x", 2))
				await frames(3)
				if world.view.motion.has(boss): world.view.motion[boss].facing = float(more.get_slice("x", 2))
				await frames(40)
			"foot": world.boss.broken = true  # the Duke without his barrow; before "boss:"
			"trial":  # see CARE in view3d.gd: trial:casts=false+many=1
				var other := {}
				for pair in more.split("+"): other[pair.get_slice("=", 0)] = str_to_var(pair.get_slice("=", 1))
				load("res://world3d/view3d.gd").trial = other
			"crowd":  # thirty turnips round him, asleep to the rules
				var turnips: Array = world.enemies.filter(func(enemy): return enemy.kind == "turnip").slice(0, 30)
				for i in turnips.size(): turnips[i].position = world.player.position + Vector2.from_angle(i * 2.4) * (50.0 + 38.0 * sqrt(i))
				for enemy in world.enemies: enemy.set_physics_process(false)
				await frames(20)
			"saved":  # Stubborn Mold has just caught a blow: so many frames ago; "saved:20xlast" for the last one
				world.player.mutations.append("mold")
				world.player.tiers.mold = 1 if more.ends_with("last") else 3
				world.player.mold_used += 1
				await frames(int(more))
			"wait": await frames(int(more))
			"pic":
				await shot(out + more + ".png")
				print("PIC ", more, " at ", world.player.position, " step ", world.view.step, " draw ms ", world.view.draw_time)
	Bot.release_all()
	quit()
