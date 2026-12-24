extends SceneTree
## Every mini-boss, fought by the bot: how often it wins, how long it takes and what it costs. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/guards.gd -- <strata> <fights> <seeds spent> <growths> <relics>

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := Array(OS.get_cmdline_user_args()).map(func(word): return int(word))
	var world = Bot.open(self)
	world.hide()
	world.get_node("HudLayer").hide()
	await physics_frame
	var strata: int = words[0] - 1
	for type: String in ["loot", "elite", "ambush"]:
		var won := 0
		var times := []
		var lost := []
		for fight in words[1]:
			Bot.release_all()
			world.progress.keys.assign(Content.STRATA.slice(0, strata).map(func(entry): return entry.boss))
			world.progress.bought = {}
			world.progress.seeds = words[2]
			while true:
				var options: Array = world.progress.UPGRADES.keys().filter(func(id): return world.progress.price(id) > 0)
				options.sort_custom(func(a, b): return world.progress.price(a) < world.progress.price(b))
				if options.is_empty() or not world.progress.buy(options[0]):
					break
			world.progress.strata = strata
			world.start(300 + fight)
			var player = world.player
			for pair in [[Content.MUTATIONS.keys(), player.mutations, words[3]], [Content.RELICS.keys(), player.relics, words[4]]]:
				for i in pair[2]:
					pair[1].append(pair[0].pop_at(world.rng.randi() % pair[0].size()))
			player._match_synergies()
			player.pack.bloom = 25.0
			var places: Array = world.level.places
			var index: int = range(places.size()).filter(func(i): return places[i].type == type)[0]
			for enemy in world.enemies.duplicate():
				if enemy != world.boss and not (enemy.seal and enemy.home_place == index):
					world.enemies.erase(enemy)
					enemy.queue_free()
			player.position = world.level.slide(places[index].pos, Vector2(0, 90), 14.0)
			player.hp = player.max_hp()
			await physics_frame
			var guard = null
			if type == "ambush":  # only the last one
				world.ambush_wave = world.strata.waves.size() - 1
				places[index].state = "shut"
				world._shut(index, true)
				world.here = index
				world._ambush(places[index])
			for enemy in world.enemies:
				if enemy.seal:
					guard = enemy
			if type == "loot":
				guard.hurt(1.0, Vector2.ZERO, true)
			var bot := Bot.new()
			var hp: float = player.hp
			var harm := 0.0
			var time := 0.0
			while world.over == "" and world.seals == 0 and time < 150.0:
				bot.step(world)
				await physics_frame
				time += 1.0 / 60.0
				harm += maxf(hp - player.hp, 0.0)
				hp = player.hp
			won += 1 if world.seals > 0 else 0
			times.append(roundi(time))
			lost.append(roundi(harm))
		times.sort()
		lost.sort()
		print("%s  %-24s won %d of %d   seconds %s   health lost %s" % [words[0], Content.STRATA[strata].guards[type].name, won, words[1], times, lost])
	quit()
