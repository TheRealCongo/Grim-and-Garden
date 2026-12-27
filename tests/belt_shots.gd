extends "res://tests/ui_shots.gd"
## The belt in a fight, for looking at: pictures, and a film out of single frames (30 a second).
##   godot --path . --fixed-fps 60 --disable-vsync --resolution 1920x1080 -s tests/belt_shots.gd -- <folder> [normal] [crowded] [shield] [low] [film]

const Belts := preload("res://content.gd")


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	Settings.path = ""
	Ledger.path = ""
	seed(7)
	for scene: String in words.slice(1):
		await call("_" + scene)
	Bot.release_all()
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d CHECKS PASSED" % passed)
	quit(1 if failures else 0)


func _dig(strata: int, bought: Dictionary, run_seed := 3) -> Node2D:
	var world: Node2D = Bot.open(self)
	await physics_frame
	world.progress.keys.assign(Belts.STRATA.slice(0, strata).map(func(entry): return entry.boss))
	world.progress.bought = bought
	world.progress.strata = strata
	world.start(run_seed)
	world.time = 60.0
	for id in ["scooped", "compostings", "sprayed", "refilled", "fooled", "seals", "runs", "gerald"]:
		Ledger.add(id, 40)
	await wait(0.3)
	world.view.hint_left = 0.0
	return world


func _wear(player: Node2D, growths: Dictionary, relics: Array) -> void:
	player.mutations.assign(growths.keys())
	for id: String in growths:
		player.tiers[id] = growths[id]
	player.relics.assign(relics)
	player._match_synergies()
	player.world.view.dress()


## The first world, some way in: two growths, two relics, no boss.
func _normal() -> void:
	var world := await _dig(0, {"coat": 1})
	var player = world.player
	_wear(player, {"festering": 1, "roots": 2}, ["nail", "spats"])
	player.hp = 84.0
	player.tea = 2.6
	player.pack = {"rotten": 18.0, "bloom": 22.0, "burrow": 5.0}
	player.composted.bloom = 30.0
	var bot := Bot.new()
	for i in 60 * 7:
		bot.step(world)
		player.hp = maxf(player.hp, 60.0)
		player.choices.clear()
		await physics_frame
	Bot.release_all()
	for i in 3:
		world.spawn("turnip" if i < 2 else "puffer", world.level.slide(player.position, [Vector2(150, 20), Vector2(30, 190), Vector2(-210, 90)][i], 20.0))
		world.enemies[-1].alert = true
	world.banner_left = 0.0
	player.hp = 84.0
	await wait(0.35)
	await picture("belt_normal")
	world.free()
	paused = false


func _court(hp := 1.0, strata := 3) -> Node2D:
	var world := await _dig(strata, {"coat": 2, "crust": 3, "flask": 2, "tank": 1})
	var player = world.player
	_wear(player, {"thorns": 1, "sap": 2, "claw": 3, "mold": 3, "roots": 1, "festering": 3, "boiling": 2, "worm": 1}, ["nail", "locket", "pack", "candle", "bell", "gourd"])
	player.mold_used = 1
	player.offers = 16
	player.flask = 2
	player.tea = 3.4
	player.pack = {"rotten": 40.0, "bloom": 30.0, "burrow": 12.0}
	player.composted.rotten = 25.0
	player.hp = player.max_hp()
	player.crust = 35.0
	world.seals = 3
	await wait(0.1)
	player.position = world.level.places[1].pos + Vector2(120, 220)
	world.boss.hp = world.boss.stats.hp * hp
	return world


func _crowded() -> void:
	var world := await _court(0.62)
	var player = world.player
	await wait(0.4)
	world.spawn("teapot", world.level.slide(player.position, Vector2(60, 230), 20.0))
	world.spawn("tailcoat", world.level.slide(player.position, Vector2(-190, 60), 20.0))
	world.caption = {}
	world.banner_left = 0.0
	player.crust = 35.0
	player.hp = player.max_hp()
	await wait(0.1)
	await picture("belt_crowded")
	Ink.on_pad = true  # with a controller
	await wait(0.1)
	await picture("belt_pad")
	Ink.on_pad = false
	world.caption = {"who": "The Count", "text": "I buried you. I was quite thorough. And then I had the gravel raked again.", "left": world.CAPTION_TIME}
	player.crust = 35.0
	player.hp = player.max_hp()
	await wait(0.5)
	await picture("belt_caption")
	world.free()
	paused = false


## The shield as it stands, the moment it breaks, and just after.
func _shield() -> void:
	var world := await _dig(0, {"coat": 2, "crust": 3, "flask": 2})
	var player = world.player
	for enemy in world.enemies:
		enemy.position = Vector2(-9000, -9000)
	player.offers = 3
	_wear(player, {"mold": 2}, ["nail"])
	player.hp = player.max_hp()
	player.crust = 35.0
	await wait(0.5)
	await picture("belt_shield")
	var hud: Control = world.get_node("HudLayer/Hud")
	for blow in 2:
		player.grace_left = 0.0
		player.hurt(24.0, null, "turnip")
		await wait(0.03)
		await picture("belt_shield_blow_%d" % blow)
		check(player.crust > 0.0 and player.hp == player.max_hp() and hud._crust.time == INF, "the crust wears down and holds: %.0f left" % player.crust)
		await wait(0.5)
		await picture("belt_shield_worn_%d" % blow)
	check(hud._crust.cracks > 0, "worn down it has cracks")
	player.grace_left = 0.0
	player.hurt(24.0, null, "turnip")
	await wait(0.03)
	check(player.crust == 0.0 and hud._crust.time < INF, "used up it breaks")
	for i in 5:
		await wait(0.06)
		await picture("belt_shield_break_%d" % i)
	await wait(0.6)
	await picture("belt_shield_gone")
	player.hp = 12.0
	await wait(1.5)
	await picture("belt_low")
	world.free()
	paused = false


## The number in the bud: none at first, one more for each full root, through all the worlds, and none again in the next grave.
func _level() -> void:
	var world := await _dig(0, {})
	var player = world.player
	var hud: Control = world.get_node("HudLayer/Hud")
	for enemy in world.enemies:
		enemy.position = Vector2(-9000, -9000)
	check(player.offers == 0 and hud._filled == 0, "no number before the first growth")
	await picture("belt_level_0")
	for time in 3:
		player.composted.bloom = player.mutation_cost() - 1.0
		player.pack.bloom = 10.0
		await wait(0.3)
		player._compost(5.0)
		await wait(0.6)
		check(paused and hud.screen != null and hud._filled == time + 1 and hud._bloom == 1.0, "full for the %d. time: the number is there while you choose" % (time + 1))
		await picture("belt_level_choose_%d" % (time + 1))
		player.grow(["", player.choices[0], player.choices[1]][time])
		await wait(0.3)
		check(hud.screen == null and hud._bloom > 0.0 and hud._bloom < 1.0, "picked or not, it counts, and the bud pops")
		await picture("belt_level_pop_%d" % (time + 1))
		await wait(1.2)
		check(hud._bloom == 0.0, "and closes")
	await picture("belt_level_3")
	world.progress.keys.append("duke")
	world.progress.strata = 1
	world.start(5, false, player)
	await wait(0.4)
	check(world.player == player and hud._filled == 3, "in the next world it goes on from 3")
	world.progress.strata = 0
	world.start(5)
	await wait(0.4)
	check(world.player.offers == 0 and hud._filled == 0 and hud._bloom == 0.0, "a new grave begins without")
	world.free()
	paused = false


## How much of the land the belt hides, in every world and at the widest and the nearest view: where vermin that come straight up
## from below step out from behind it, and how long the fastest then need to reach him.
func _hidden() -> void:
	for strata in 4:
		var world := await _dig(strata, {})
		var player = world.player
		var hud: Control = world.get_node("HudLayer/Hud")
		await wait(0.8)
		var onto: Transform2D = world.get_viewport().get_canvas_transform()
		var feet: Vector2 = onto * world.view.iso(player.position)
		var tile: float = (onto.basis_xform(world.view.iso(player.position + Vector2(34, 34)) - world.view.iso(player.position))).y  # one tile straight down the screen
		print("world %d: zoom %.2f, feet at %.0f, a tile down is %.1f high" % [strata + 1, onto.get_scale().x, feet.y, tile])
		for edge: Array in [["top edge", 0.0, -1.0], ["below a boss", hud.BOSS, -1.0], ["belt", hud.BELT, 1.0], ["bottom", 720.0, 1.0]]:
			print("   %s: %.1f tiles away" % [edge[0], (edge[1] - feet.y) * edge[2] / tile])
		world.free()
		paused = false
	for id: String in Belts.ENEMIES:
		var stats: Dictionary = Belts.ENEMIES[id]
		print("%s: starts from %.1f tiles, %.1f tiles a second" % [id, stats.start / 48.0, stats.speed / 48.0])


## How often a boss in a fight has his eyes behind his bar, or behind the belt, and how many of his moves begin there. The bot fights,
## so this only says how large the matter is, not how it is for people. "below, before": behind the bar when that was at the bottom.
func _behind() -> void:
	for strata in 4:
		var counts := {"time": 0, "above": 0, "belt": 0, "below, before": 0, "moves": 0, "moves above": 0, "moves belt": 0}
		for fight in 8:
			var world := await _court(1.0, strata)
			var player = world.player
			var hud: Control = world.get_node("HudLayer/Hud")
			var bot := Bot.new()
			var mode := ""
			for i in 60 * 45:
				if not is_instance_valid(world.boss) or world.over != "" or world.descent > 0.0:
					break
				bot.step(world)
				player.choices.clear()
				player.hp = player.max_hp()
				await physics_frame
				if not is_instance_valid(world.boss) or not world.boss.awake:
					continue
				var feet: Vector2 = world.get_viewport().get_canvas_transform() * world.view.iso(world.boss.position)
				var eyes: float = feet.y - 137.0 * world.boss.stats.radius / 48.0
				var above: bool = eyes < 66.0 and feet.y > 0.0 and absf(feet.x - 640.0) < 274.0
				var belt: bool = eyes > hud.BELT and feet.x > 100.0 and feet.x < hud._belt_end()
				counts.time += 1
				counts.above += int(above)
				counts.belt += int(belt)
				counts["below, before"] += int(eyes > 620.0 and absf(feet.x - 640.0) < 346.0)
				if world.boss.mode != mode:
					mode = world.boss.mode
					counts.moves += 1
					counts["moves above"] += int(above)
					counts["moves belt"] += int(belt)
			Bot.release_all()
			world.free()
			paused = false
		print("boss %d: %d s, eyes behind the bar %.1f %%, behind the belt %.1f %%, below before %.1f %%, moves %d, begun behind the bar %d, behind the belt %d" % [strata + 1, counts.time / 60, 100.0 * counts.above / counts.time, 100.0 * counts.belt / counts.time, 100.0 * counts["below, before"] / counts.time, counts.moves, counts["moves above"], counts["moves belt"]])


func _film() -> void:
	var world := await _court(0.97, 0)  # the Duke: at the table of the Count nobody is hurt
	await wait(0.2)
	world.banner_left = 0.0
	world.player.news_left = 0.0
	world.view.hint_left = 0.0
	var player = world.player
	var hud: Control = world.get_node("HudLayer/Hud")
	var bot := Bot.new()
	bot.plays_dead = false
	var frame := 0
	var broke := -1
	var popped := -1
	player.offers = 8
	hud._filled = 8
	player.composted.rotten = player.mutation_cost() * 0.97
	for i in 60 * 14:
		if i == 20 or popped > 0 and i - popped == 50:  # full: 9, and later 10
			player._sprout()
			player.composted.rotten = 0.0
		if i == 110:
			player.composted.rotten = player.mutation_cost() * 0.95
		bot.step(world)
		player.choices.clear()
		if broke < 0:
			if player.crust <= 0.0:
				broke = i
			elif i not in [50, 95, 140]:
				player.grace_left = 0.2  # only my blows land
				if i < 50:
					player.crust = 35.0
			else:
				player.grace_left = 0.0
				player.dash_left = 0.0
				player.hurt(26.0, null, "duke")
		elif popped < 0:
			if i - broke > 50:
				player.hp = minf(player.hp, 26.0)  # the bot may drink, and the locket heals
			if player.mold_used > 1:
				popped = i
			elif i - broke > 130:
				player.grace_left = 0.0
				player.dash_left = 0.0
				player.hurt(60.0, null, "duke")
		else:
			player.hp = maxf(player.hp, 20.0)
		if popped > 0 and i - popped > 150:
			break
		await physics_frame
		if i % 2 == 0:
			await process_frame
			root.get_texture().get_image().save_jpg("%s/film_%04d.jpg" % [folder, frame], 0.93)
			frame += 1
	print("frames %d, broke %d, popped %d" % [frame, broke / 2, popped / 2])
	check(broke > 0 and popped > 0, "the shield breaks and a mold pops")
	world.free()
	paused = false
