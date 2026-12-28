extends "res://tests/test_through.gd"
## One whole run, from world 1 as far as he gets, by somebody who picks sensibly, any card or always the worst one. tests/runs.py starts it and does the sums.
##   godot --headless --fixed-fps 60 --disable-render-loop --path . -s tests/runs.gd -- <file with the job as JSON>
## Job: {"seed": 1, "kind": "typical", "bench": 200, "style": "", "taste": {growths}, "relics": {what a relic is worth}, "tools": ["rake1"], "change": {...numbers of strength.gd...}}
## With "dungeons": true he fetches the key and goes in. There the walker of test_through.gd takes over: the ordinary vermin are gone, nothing can hurt him and the big one falls at one
## blow, so it says what the prizes do to a run, not what a dungeon costs. "word": a typed seed instead of a number. "immortal": he cannot die up there either, to see it to the end.

const Visits := preload("res://visits.gd")
const Seeds := preload("res://seeds.gd")
const Content := preload("res://content.gd")
const Strength := preload("res://strength.gd")
const Fights := preload("res://fights.gd")
const LONGEST := 1500.0  # seconds in one world
const AGAIN := 0.7  # the next tier of a growth is worth so much of the first

var job: Dictionary
var kills := []  # of ordinary vermin: [kind, blows, seconds from the first hurt to the death, when in this world]
var harms := []  # what he took: [when in this world, from whom ("" for what flies or lies about), health lost, how he was, whether poison would have killed that one anyway]
var _grace := 0.0
var _health := 0.0
var _seen := {}  # enemy: {hp, first, blows}
var _cooldown := 0.0
var _swung := false


func _initialize() -> void:
	_run()


func _run() -> void:
	job = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	Strength.now = Strength.NUMBERS.duplicate(true)
	Strength.now.merge(job.get("change", {}), true)
	world = Bot.open(self)
	world.hide()
	world.get_node("HudLayer").hide()
	await physics_frame
	spend(world.progress, int(job.bench))
	Bot.shed(world, job.get("tools", []))
	for word: String in job.get("tools", []):  # "brew5": that ware at that level, on top of the seeds
		if world.progress.UPGRADES.has(word.rstrip("0123456789")):
			world.progress.bought[word.rstrip("0123456789")] = int(word)
	world.progress.strata = 0
	if job.has("word"):
		Seeds.next = Seeds.clean(job.word)
		world.start()
	else:
		world.start(int(job.seed) * 10)
	takes = int(job.seed) % 2
	Visits.book.clear()
	var worlds := []
	var begun := Time.get_ticks_msec()
	while true:
		var bot := Bot.new()
		bot.taste = _wants
		bot.enters = job.get("dungeons", false)
		var time := 0.0
		player = world.player
		player.immortal = job.get("immortal", false)
		var line := {}
		var fights := Fights.last().size()
		kills = []
		harms = []
		_grace = player.grace_left
		_health = player.hp
		_seen = {}
		while world.over == "" and time < LONGEST:
			if world.dungeon != null:
				player.immortal = true
				if world.crossing.is_empty():
					await _solve()
				else:
					Bot.release_all()
					await step()
				if stuck != "":
					print("STUCK in ", world.level.get("kind"), ": ", stuck)
					break
				if world.dungeon == null:
					bot = Bot.new()
					bot.taste = _wants
					bot.enters = true
					player.immortal = job.get("immortal", false)
				_grace = player.grace_left
				_health = player.hp
				continue
			_choose(world)
			bot.step(world)
			bot.play_build(world, job.get("style", ""))
			await physics_frame
			time += 1.0 / 60.0
			_count_blows(world, time)
			_count_harm(world, time)
			if line.is_empty() and is_instance_valid(world.boss) and world.boss.awake:
				line = _state(player, time)
		if stuck != "":
			break
		if world.over == "":  # so that a bot who cannot get on is not taken for a loser
			var places: Array = range(world.level.places.size()).filter(func(i): return world.level.places[i].get("state", "") != "done").map(func(i): return [i, world.level.places[i].type, world.level.places[i].state])
			print("STUCK ", {"goal": bot.goal_name, "foe": [bot._foe.kind, bot._foe.position, bot._foe.hp, bot._foe.title, bot._foe.get("mode")] if is_instance_valid(bot._foe) else [], "at": player.position, "heading": bot.heading, "here": world.here, "seals": world.seals, "relics": player.relics, "places": places, "things": world.things.map(func(thing): return [thing.kind, thing.get("id", ""), thing.pos]), "near": world.enemies.filter(func(enemy): return enemy.position.distance_to(player.position) < 700.0).map(func(enemy): return [enemy.kind, enemy.position, enemy.alert, enemy.hp])})
		worlds.append({"boss": line, "end": _state(player, time), "over": world.over, "by": player.killer if world.over == "lost" else "", "kills": kills, "harms": harms, "fight": Fights.last(1)[0] if Fights.last().size() > fights else {}})
		if world.over != "descended":
			break
		world.progress.strata += 1  # as go_down() does, but with dice that can be thrown again
		if job.has("word"):
			world.start(-1, false, player)
		else:
			world.start(int(job.seed) * 10 + world.progress.strata, false, player)
	Bot.release_all()
	print("RUN " + JSON.stringify({"seed": job.seed, "cell": job.cell, "won": world.over == "won", "worlds": worlds, "growths": world.player.mutations.map(func(id): return [id, world.player.tier(id)]), "relics": world.player.relics, "dungeons": Visits.book.filter(func(visit): return visit.has("dungeon")), "found": world.player.found, "lent": world.player.lent, "ms": Time.get_ticks_msec() - begun}))
	quit()


## In a dungeon, too, he picks as he always does.
func step() -> void:
	_choose(world)
	await physics_frame


## Watches from outside, so that the game knows nothing of it. A swing that takes a good part of a blow's worth off somebody was a blow.
func _count_blows(world: Node2D, time: float) -> void:
	var player = world.player
	_swung = player.shovel_cooldown > _cooldown
	_cooldown = player.shovel_cooldown
	var blow: float = player.shovel_damage() * 0.4
	for enemy in world.enemies:
		if not _seen.has(enemy):
			if enemy.title != "" or enemy.seal or enemy.stats.hp >= 500.0 or enemy.stats.sense >= 2000.0:
				continue
			_seen[enemy] = {"hp": enemy.hp, "first": -1.0, "blows": 0}
			if not enemy.tree_exiting.is_connected(_note_death):  # they leave it, too, while he is in a dungeon
				enemy.tree_exiting.connect(_note_death.bind(enemy, world))
		var was: Dictionary = _seen[enemy]
		if enemy.hp < was.hp:
			if was.first < 0.0:
				was.first = time
			if _swung and was.hp - enemy.hp > blow:
				was.blows += 1
		was.hp = enemy.hp
		was.time = time


## A blow gives him a moment's grace, and that is how it is seen. Whoever ran into him or slammed has just begun to get their breath back.
func _count_harm(world: Node2D, time: float) -> void:
	var player = world.player
	if player.grace_left > _grace:
		var by := ""
		var doomed := false
		for enemy in world.enemies:
			if enemy.recover_left >= enemy.RECOVER_TIME - 0.001 and not enemy.dazed and enemy.position.distance_to(player.position) <= enemy.stats.reach + player.RADIUS + 8.0:
				by = enemy.kind
				doomed = enemy.hp <= enemy.venom + enemy.poison * maxf(enemy.poison_left, 0.0) + Strength.now.burn * player.power() * maxf(enemy.burn_left, 0.0)
				break
		harms.append([roundi(time), by, roundi(maxf(_health - player.hp, 0.0)), "breathes in" if player.breathing else "dead" if player.looks_dead() else "lies" if player.lying else "scoops" if player.scooping else "", doomed])
	_grace = player.grace_left
	_health = player.hp


func _note_death(enemy: Node2D, world: Node2D) -> void:
	var was: Dictionary = _seen[enemy]
	_seen.erase(enemy)
	if enemy.hp > 0.0 or world.over == "descended" or enemy.title != "" or enemy.seal:
		return
	var time: float = was.get("time", 0.0) + 1.0 / 60.0
	var struck: bool = world.player.shovel_cooldown > _cooldown  # it died in this very tick, and the last look was one tick ago
	kills.append([enemy.kind, was.blows + int(struck), snappedf(time - was.first if was.first >= 0.0 else 0.0, 0.01), roundi(time)])


## Evenly over the shelves, the cheapest first: nobody carries ten sacks home before looking at a coat.
static func spend(progress: RefCounted, seeds: int) -> void:
	progress.bought = {}
	progress.seeds = seeds
	while true:
		var options: Array = progress.UPGRADES.keys().slice(0, 8).filter(func(id): return progress.price(id) > 0)  # those of 1.2: the bot cannot make use of all the later ones
		var spent := func(id: String) -> int: return progress.UPGRADES[id].prices.slice(0, progress.level(id) + 1).reduce(func(sum, cost): return sum + cost, 0)
		options.sort_custom(func(a, b): return spent.call(a) < spent.call(b))
		if options.is_empty() or not progress.buy(options[0]):
			return


func _state(player: Node2D, time: float) -> Dictionary:
	return {"at": roundi(time), "steps": player.growths(), "third": player.tiers.values().count(player.TIERS), "mulch": roundi(player.used.values().reduce(func(a, b): return a + b, 0.0)),
		"relics": player.relics.size(), "hp": roundi(player.hp), "max": roundi(player.max_hp()), "lives": player.mold_used + int(player.dandelion_used)}


func _choose(world: Node2D) -> void:
	var player = world.player
	if not world.asking.is_empty():
		world.swap(_goes_back(player, world.asking.id))
	if not world.trading.is_empty():
		var gives: Array = _sorted(world.trading.growths.filter(func(one): return not one.used), func(one): return job.taste[one.id] * (1.0 if one.tier == 1 else AGAIN))
		world.trade((gives[world.rng.randi() % gives.size()] if job.kind == "random" else gives[-1] if job.kind == "weak" else gives[0]).id, world.trading.wares[world.rng.randi() % world.trading.wares.size()].id)
	if not player.choices.is_empty():
		match job.kind:
			"random": player.grow(player.choices[world.rng.randi() % player.choices.size()])
			"weak": player.grow(_sorted(player.choices, func(id): return job.taste[id])[0])
			_:
				var worth := func(id: String) -> float:
					var old: String = player.in_place_of(id)
					return job.taste[id] * AGAIN if player.grew(id) else job.taste[id] if old == "" else (job.taste[id] - job.taste[old]) * player.tier(old) - 0.2
				var best: String = _sorted(player.choices, worth)[-1]
				player.grow(best if worth.call(best) > 0.0 else "")


func _sorted(list: Array, worth: Callable) -> Array:
	var by := list.duplicate()
	by.sort_custom(func(a, b): return worth.call(a) < worth.call(b))
	return by


## Which one makes room for it, or "" for none.
func _goes_back(player: Node2D, id: String) -> String:
	var held := _sorted(player.relics, func(relic): return job.relics[relic])
	match job.kind:
		"random": return held[player.world.rng.randi() % held.size()]
		"weak": return held[-1] if job.relics[id] < job.relics[held[-1]] else ""
	return held[0] if job.relics[id] > job.relics[held[0]] else ""


## Of two relics that lie together he goes for one, and for none when his belt is full of better ones. What a mini dungeon holds he takes hold of in any case: its seal hangs on it.
func _wants(world: Node2D, thing: Dictionary) -> bool:
	if job.kind == "random":
		return true
	var player = world.player
	var worth := func(relic: String) -> float: return (0.3 if relic in player.relics else job.relics[relic]) * (-1.0 if job.kind == "weak" else 1.0)
	if world.things.any(func(other): return other.get("group", 0) == thing.group and worth.call(other.id) > worth.call(thing.id)):
		return false
	if world.level.places[thing.place].state != "done" if thing.get("place", -1) >= 0 else false:
		return true
	return thing.id in player.relics or player.relics.size() < player.LOOPS or _goes_back(player, thing.id) != ""
