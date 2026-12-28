extends "res://tests/test_through.gd"
## The dungeon of a world as the seed deals it: how often, who has the key, the locked door, going in and out, the prize, the trade, the three
## relics. And whole worlds with real keys, from the shaft through mini-boss, key, door, big one and prize, and out again.
##   godot --headless --fixed-fps 60 --path . -s tests/test_keys.gd                                       (the rules)
##   godot --headless --fixed-fps 60 --path . -s tests/test_keys.gd -- world <1, 2 or 4> <how many> <first seed> [boss]   (only seeds that have a dungeon there; he cannot die, and
##                                                                                      the big one falls at one blow; `boss`: on to the boss of that world as well)
##   godot --headless --fixed-fps 60 --path . -s tests/test_keys.gd -- words <file with one word a line>  (what lies in the worlds of these seeds)

const Visits := preload("res://visits.gd")
const Content := preload("res://content.gd")
const World := preload("res://world.gd")
const Daily := preload("res://daily.gd")
const Seeds := preload("res://seeds.gd")
const Ledger := preload("res://ledger.gd")
const Strength := preload("res://strength.gd")
const Pairs := preload("res://pairs.gd")
const LONGEST := 1500.0  # seconds up there
const KINDS := {"weigh_house": 0, "night": 1, "dampley_hall": 3}

var failures := 0
var passed := 0


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	world = Bot.open(self)
	world.hide()
	await physics_frame
	world.progress.runs = 5
	world.progress.keys.assign(["duke", "widow", "morell", "count"])
	if words.is_empty():
		_deals()
		for kind: String in KINDS:
			await _locked(kind)
		await _shut_for_good()
		await _dug_again()
		await _prepared()
		await _prize()
		await _trades()
		await _weight()
		await _perkins()
	elif words[0] == "words":
		_words(words[1])
	else:
		var number := int(words[1]) - 1
		var run_seed := int(words[3])
		for i in int(words[2]):
			while _below(number, run_seed).is_empty():
				run_seed += 1
			await _whole_world(number, run_seed, "boss" in words)
			run_seed += 1
	Bot.release_all()
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d CHECKS OF KEY AND DOOR PASSED" % passed)
	quit(1 if failures else 0)


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failures += 1
		print("FAIL  " + what)


func _start(number: int, run_seed: int) -> void:
	Bot.release_all()
	world.deals = true
	world.progress.strata = number
	world.start(run_seed)
	player = world.player
	level = world.level
	player.immortal = true


## What the seed deals to a world that is started with this number.
func _below(number: int, run_seed: int) -> Dictionary:
	var dice := RandomNumberGenerator.new()
	dice.seed = run_seed
	return World.dungeon_of(Content.STRATA[number], dice.state)


## The first seed from there on that has a dungeon in this world, and with whom its key is.
func _with(number: int, from := 1, holder := "") -> int:
	while _below(number, from).is_empty() or holder != "" and _below(number, from).holder != holder:
		from += 1
	return from


func _dug() -> void:
	while world.is_digging():
		OS.delay_msec(3)
		await physics_frame
	await frames(3)


func _door() -> Dictionary:
	for thing: Dictionary in world.things:
		if thing.kind == "door":
			return thing
	return {}


func _holder() -> Node2D:
	for enemy in world.enemies:
		if enemy.seal and enemy.home_place == world.cellar.place:
			return enemy
	return null


# ---------------------------------------------------------------- what the seed deals

func _deals() -> void:
	var many := {}
	var with := {"loot": 0, "elite": 0}
	var runs := [0, 0, 0, 0]
	for i in 4000:
		var text := "DEAL%d" % i
		var got := 0
		for number in 4:
			var dice := RandomNumberGenerator.new()
			dice.seed = Daily.dice(text, number)
			var below: Dictionary = World.dungeon_of(Content.STRATA[number], dice.state)
			check(below == World.dungeon_of(Content.STRATA[number], dice.state), "the same seed, the same dungeon")
			if not below.is_empty():
				got += 1
				many[below.kind] = many.get(below.kind, 0) + 1
				with[below.holder] += 1
		runs[got] += 1
	for kind: String in KINDS:
		check(absf(many[kind] / 4000.0 - 0.4) < 0.025, "%s: in 40 of 100, it was %.1f" % [kind, many[kind] / 40.0])
	check(many.size() == 3, "and nothing else: " + str(many))
	check(absf(with.loot / float(with.loot + with.elite) - 0.5) < 0.03, "either mini-boss has the key half of the time (%s)" % with)
	print("    of 4000 runs, with 0, 1, 2, 3 dungeons: ", runs)


## Seeds as one types them, and which of their worlds have a dungeon.
func _words(path: String) -> void:
	for word: String in FileAccess.get_file_as_string(path).split("\n", false):
		var says := []
		for number in 4:
			var dice := RandomNumberGenerator.new()
			dice.seed = Daily.dice(Seeds.clean(word), number)
			var below: Dictionary = World.dungeon_of(Content.STRATA[number], dice.state)
			if not below.is_empty():
				says.append("%d %s (%s)" % [number + 1, below.kind, Content.STRATA[number].guards[below.holder].name])
		print("WORD %s | %s | %s" % [Seeds.clean(word), word, ", ".join(says)])


# ---------------------------------------------------------------- key and door

func _locked(kind: String) -> void:
	for holder: String in ["loot", "elite"]:
		var number: int = KINDS[kind]
		var run_seed := _with(number, 1, holder)
		var who := "%s, seed %d, %s: " % [kind, run_seed, holder]
		_start(number, run_seed)
		check(world.cellar.kind == kind and level.places[world.cellar.place].type == holder, who + "it is there, and the right one has the key")
		await _dug()
		var door := _door()
		check(door.get("to") == kind and not door.get("open", true) and door.pos == level.door_at, who + "a locked door")
		var place: Dictionary = level.places[world.cellar.place]
		check(world.holds_key(place) and level.places.filter(world.holds_key).size() == 1 and world.holds_seal(place), who + "that one place has key and seal")
		check(world.door_mark().is_empty(), who + "nobody knows of the door yet")
		for enemy in world.enemies.duplicate():
			if enemy != _holder():
				world.enemies.erase(enemy)
				enemy.queue_free()
		player.position = level.slide(door.pos, Vector2(30, 30), 14.0)
		await frames(4)
		check(world.door_mark().get("state") == "locked", who + "seen, it is on the map")
		var thing: Dictionary = world.usable()
		check(thing == door and "Locked" in world.door_says(thing) and world._key_holder() in world.door_says(thing), who + world.door_says(thing))
		world.use(thing)
		await frames(3)
		check(world.crossing.is_empty() and world.dungeon == null and level.is_seen(Level.tile_of(place.pos)), who + "it does not open, but says who has the key and where")
		player.position = level.slide(place.pos, Vector2(0, 0), 14.0)
		await frames(4)
		check(place.visited and "a wax seal and a key" in world.banner_tip, who + "the tip: " + world.banner_tip)
		var relics: int = world.things.filter(func(one): return one.kind == "relic").size()
		var it := _holder()
		it.hp = 1.0
		world.kill(it)
		await frames(2)
		check(world.cellar.key and world.seals == 1 and place.state == "done" and not world.holds_key(place), who + "key and seal, both")
		check(world.things.filter(func(one): return one.kind == "relic").size() - relics == (2 if holder == "elite" else 0), who + "and the relics as ever")
		check("wax seal" in world.banner, who + "first the word about the seal")
		await frames(int(world.KEY_LATER * 60.0) + 5)
		check(world.banner == "A key: " + world.DUNGEONS[kind][0], who + "then the one about the key")
		check(world.door_mark().get("state") == "open" and _door().open, who + "the door is open, and on the map")
		player.position = level.slide(door.pos, Vector2(30, 30), 14.0)
		await frames(3)
		for visit in 3:
			world.use(world.usable())
			check(not world.crossing.is_empty(), who + "in he goes, %d" % visit)
			for i in 400:
				if world.dungeon != null and world.crossing.is_empty():
					break
				await step()
			check(world.level.kind == kind and world.dungeon != null and world.visit.key_from == place.name and world.door_mark().is_empty(), who + "he is in there")
			world.player.position = world.level.start
			var out: Dictionary = {}
			for one: Dictionary in world.things:
				if one.kind == "door" and one.to == "out":
					out = one
			world.enemies.map(func(enemy): enemy.alert = false)
			world.use(out)
			for i in 400:
				if world.dungeon == null and world.crossing.is_empty():
					break
				await step()
			check(world.dungeon == null and world.level == level and world.door_mark().get("state") == "open", who + "and out again")


## The boss has fallen, and the key is still in his pocket.
func _shut_for_good() -> void:
	_start(0, _with(0))
	await _dug()
	world.kill(_holder())
	world.seals = world.SEALS_NEEDED
	await frames(2)
	var court: Dictionary = level.places[1]
	check(court.state == "open", "the gate is open")
	player.position = level.footing(court.pos) * Level.TILE + Vector2(20, 20)
	for i in 40:
		player.position = level.slide(court.pos, Vector2.from_angle(PI / 2.0) * 11.0 * Level.TILE, 14.0)
		await frames(1)
		if world.cellar.warned:
			break
	check(world.cellar.warned and "You still have a key" in player.news, "near the gate he hears of it: " + player.news)
	world.kill(world.boss)
	await frames(3)
	check(world.descent > 0.0 and not _door().open and world.door_mark().is_empty() and "Shut." in world.door_says(_door()), "then it is shut for good")
	world.use(_door())
	check(world.crossing.is_empty(), "and does not let him in")
	world.start(_with(0) + 1, false, player)
	check(world.cellar.is_empty() == _below(0, _with(0) + 1).is_empty(), "the next world has its own")


func _dug_again() -> void:
	_start(0, _with(0))
	var land = load("res://house_level.gd").new()
	world._drop_cave()
	world._cave = {"land": land, "kind": "weigh_house", "at": level.door_at, "again": 0, "task": WorkerThreadPool.add_task(func(): pass)}
	await frames(3)
	check(world._cave.get("again") == 1, "what cannot be dug is dug anew")
	await _dug()
	check(_door().get("to") == "weigh_house", "until there is a door")


## Dug beside the game or on the spot, typed or daily: the same.
func _prepared() -> void:
	for word: String in ["TURNIP", "BANANAS", "PERKINS", "COMPOST"]:
		Bot.release_all()
		world.progress.strata = 0
		var seen := []
		for ahead: bool in [true, false]:
			Seeds.next = Seeds.clean(word)
			if ahead:
				World.prepare(Content.STRATA[0])
				while not World.is_prepared():
					OS.delay_msec(3)
			world.start()
			seen.append([world.seed_text, world.cellar.duplicate(), world.level.door_at, hash(world.level.tiles), world.level.dungeon])
		check(seen[0] == seen[1], "%s: the same, dug ahead or not: %s" % [word, seen[0][1]])
	world.daily = "2026-12-27"
	world.start(Daily.dice(world.daily, 0))
	var first: Dictionary = world.cellar.duplicate()
	world.start(Daily.dice(world.daily, 0))
	check(first == world.cellar, "the Daily Grave is the same for everybody: %s" % first)
	world.daily = ""


# ---------------------------------------------------------------- the prize

func _win(kind: String) -> void:
	_start(KINDS[kind], _with(KINDS[kind]))
	await _dug()
	world.kill(_holder())
	world.enter(kind)
	await frames(3)
	dungeon = world.dungeon
	for enemy in world.enemies.duplicate():
		if enemy != dungeon.delve:
			world.enemies.erase(enemy)
			enemy.queue_free()
	var big: Node2D = dungeon.delve
	world.enemies.erase(big)
	dungeon._won()
	if big != null:
		big.queue_free()


func _prize() -> void:
	for kind: String in KINDS:
		var beaten := Ledger.count("dungeons_beaten")
		await _win(kind)
		var relic: String = dungeon.prizes[0].id
		var had := Ledger.count("found_" + relic)
		check(dungeon.prizes.size() == 2 and Content.FOUND.has(relic) and dungeon.prizes[1].id == "trade" and dungeon.stands.any(func(stand): return stand.id == "relic_" + relic), kind + ": its relic, or the trade")
		check(Ledger.count("dungeons_beaten") == beaten + 1 and world.cellar.won and not world.cellar.done, kind + ": it counts as beaten")
		player.position = dungeon.prizes[1].pos
		check("Nothing grows on you" in world.usable().text, kind + ": with nothing on him the trade says so")
		world.use(world.usable())
		check(world.trading.is_empty() and dungeon.prizes.size() == 2, kind + ": and does not open")
		player.mutations.assign(["mold"])
		player.mold_used = 1
		check("used up" in world.usable().text, kind + ": nor for a used-up mold")
		world.use(world.usable())
		check(world.trading.is_empty(), kind + ": for that neither")
		player.position = dungeon.prizes[0].pos
		world.use(world.usable())
		check(player.found == [relic] and player.relics.is_empty() and dungeon.prizes.is_empty() and Ledger.count("found_" + relic) == had + 1 and world.cellar.done, kind + ": he has it, and it is in the Ledger")
		world.leave()
		check(world.door_mark().state == "done", kind + ": the map says that there is nothing left")
		await frames(5)


## Every growth at every tier: what goes, goes at once and altogether, and nothing gets cheaper.
func _trades() -> void:
	await _win("weigh_house")
	for id: String in Content.MUTATIONS:
		for tier in range(1, 4):
			for full: bool in [false, true]:
				player.mutations.assign([id])
				player.tiers = {} if tier == 1 else {id: tier}
				if full:  # everything else as well, one for each place
					for other: String in Content.MUTATIONS:
						if player.mutations.all(func(one): return Content.MUTATIONS[one].place != Content.MUTATIONS[other].place):
							player.mutations.append(other)
							player.tiers[other] = 3
				player.given = 0
				player.mold_used = 0
				player.lent = {}
				player._match_synergies()
				world.threat = Strength.anger(player.tiers.values().count(3))
				player.hp = player.max_hp()
				var before := {"cost": player.mutation_cost(), "growths": player.growths(), "pairs": player.synergies.duplicate(), "power": player.power(), "threat": world.threat}
				var gives: Array = player.to_give()
				var mine: Dictionary = gives.filter(func(one): return one.id == id)[0]
				check(gives.size() == player.mutations.size() and mine.tier == tier and not mine.used, "%s %d: it is on the list" % [id, tier])
				world.trading = {"growths": gives, "wares": dungeon.wares.map(dungeon._ware)}
				if dungeon.prizes.is_empty():
					dungeon._lay_out("brass_weight")
				var ware: Dictionary = world.trading.wares[0]
				var had: float = player.bench(ware.id)
				world.trade("", "")
				check(player.growths() == before.growths and world.trading.is_empty() and not dungeon.prizes.is_empty(), "%s %d: he may go back" % [id, tier])
				world.trade(id, ware.id)
				check(player.tier(id) == tier - 1 and player.growths() == before.growths - 1 and player.grew(id) == (tier > 1), "%s %d: a tier less" % [id, tier])
				check(player.mutation_cost() >= before.cost, "%s %d%s: what grows next is not cheaper (%.0f, was %.0f)" % [id, tier, " of all" if full else "", player.mutation_cost(), before.cost])
				check(player.bench(ware.id) > had and player.perk(ware.id) == Content.LEVELS_UP, "%s %d: %s two levels up" % [id, tier, ware.id])
				check(player.hp <= player.max_hp(), "%s %d: no more health than he can have" % [id, tier])
				var gone: Array = before.pairs.filter(func(pair): return pair not in player.synergies).map(func(pair): return Content.SYNERGIES[pair].name)
				check(gone == mine.ends or ware.id == "crust", "%s %d: the pairs it said, and no others: %s, %s" % [id, tier, mine.ends, gone])
				check(world.threat <= before.threat and world.threat == Strength.anger(player.tiers.values().count(3)), "%s %d: the world is as angry as he is grown" % [id, tier])
				check(dungeon.prizes.is_empty() and "Done." in player.news and "%" not in player.news, player.news)
				await physics_frame
	player.mutations.assign(["mold"])
	player.tiers = {"mold": 3}
	for used in 4:
		player.mold_used = used
		check(player.to_give()[0].used == (used == 3), "of three molds %d are used up" % used)
	player.mold_used = 2
	player.wilt("mold")
	check(player.tier("mold") == 2 and player.to_give()[0].used, "the last fresh one can go, the used ones stay")
	print("    three wares, as they are offered: ", dungeon.wares.map(dungeon._ware))
	# the same seed has the same wares
	var once: Array = dungeon.wares.duplicate()
	await _win("weigh_house")
	print("    ", once, dungeon.wares)


# ---------------------------------------------------------------- the relics

func _dash(way: Vector2) -> float:
	var from: Vector2 = player.position
	player.dash_cooldown = 0.0
	player._dash(way)
	await frames(20)
	return player.position.distance_to(from)


func _weight() -> void:
	world.deals = false
	world.start(3, true)
	player = world.player
	player.immortal = true
	level = world.level
	var left := Level.middle(Vector2i(4, 9))
	player.position = left
	var plain := await _dash(Vector2.RIGHT)
	player.found.append("brass_weight")
	for mulch: Array in [[0.0, 4.0 / 3.0], [10.0, 4.0 / 3.0], [11.0, 1.0], [60.0, 1.0]]:
		player.pack.bloom = mulch[0]
		player.position = left
		var far := await _dash(Vector2.RIGHT)
		check(absf(far / plain - mulch[1]) < 0.05, "The Brass Weight, with %d mulch: %.2f times as far" % [mulch[0], far / plain])
	for kind: String in ["turnip", "wasp", "puffer", "briarling", "needler", "private", "heapling", "tailcoat", "teapot", "beetle", "grub", "hog"]:
		var small: bool = Content.ENEMIES[kind].radius <= 20.0
		for mulch: float in [49.0, 50.0]:
			player.pack.bloom = mulch
			player.position = left
			var enemy: Node2D = world.spawn(kind, left + Vector2(90, 0))
			var health: float = enemy.hp
			player._dash(Vector2.RIGHT)
			await frames(9)
			check((enemy.toppled > 0.0) == (small and mulch >= 50.0), "%s, with %d mulch: %s" % [kind, mulch, "it lies" if small and mulch >= 50.0 else "it stands"])
			check(enemy.hp == health, kind + ": it does it no harm")
			if enemy.toppled > 0.0:
				var from: Vector2 = enemy.position
				await frames(25)
				check(enemy.position.distance_to(from) < 15.0 and enemy.windup_left <= 0.0, kind + ": and does nothing, only nudged aside (%.1f, %.1f)" % [enemy.position.distance_to(from), enemy.windup_left])
				await frames(20)
				check(enemy.toppled <= 0.0 and not enemy.topple(0.6), kind + ": up again, and not to be bowled over at once")
				await frames(120)
				check(enemy.topple(0.6), kind + ": but after a while")
			world.enemies.erase(enemy)
			enemy.queue_free()
			player.dash_left = 0.0
	var guard: Node2D = world.spawn("turnip", left + Vector2(90, 0))
	guard.title = "Auntie"
	check(not guard.topple(0.6), "a mini-boss stays on its feet")
	world.enemies.erase(guard)
	guard.queue_free()


func _perkins() -> void:
	world.start(3, true)
	player = world.player
	player.immortal = true
	level = world.level
	player.position = Level.middle(Vector2i(6, 9))
	await frames(5)
	check(world.perkins.is_empty(), "without him, nobody walks there")
	player.found.append("perkins")
	await frames(5)
	check(world.perkins.does == "walks" and world.perkins.pos.distance_to(player.position) < 90.0, "Perkins comes")
	for i in 5:
		world.add_pile(player.position + Vector2(180 + 40 * i, -90 + 45 * i), 18.0, "bloom")
	var swept := false
	for i in 60 * 20:
		await physics_frame
		swept = swept or world.perkins.does == "sweeps"
		if world.piles.is_empty():
			break
	check(swept and world.piles.is_empty() and absf(player.pack_total() - 90.0) < 1.0, "he sweeps up all five: %.0f in the jar" % player.pack_total())
	world.add_pile(player.position + Vector2(150, 0), 30.0, "bloom")
	await frames(300)
	check(player.pack_total() <= player.pack_max() - 9.9 and world.piles.size() == 1, "and stops ten before it is full (%.0f of %.0f)" % [player.pack_total(), player.pack_max()])
	player.pack.bloom = 70.0
	var at: Vector2 = world.piles[0].pos
	await frames(300)
	check(absf(player.pack_total() - 90.0) < 0.5 and world.piles.size() == 1 and absf(world.piles[0].amount - 10.0) < 0.5 and world.piles[0].pos == at, "what does not fit stays where it lies (%.0f, %.0f left)" % [player.pack_total(), world.piles[0].amount])
	player.pack.bloom = 0.0
	player.synergies.append("small_jar")
	world.add_pile(player.position + Vector2(150, 0), 90.0, "bloom")
	await frames(300)
	check(player.pack_total() <= 40.5 and not player.brimful, "with The Small Jar he stops ten before half of it (%.0f)" % player.pack_total())
	player.synergies.clear()
	world.piles.clear()
	player.pack.bloom = 0.0
	var duke: Node2D = world.spawn("duke", player.position + Vector2(500, 0))
	duke.awake = true
	world.add_pile(player.position + Vector2(150, 0), 20.0, "bloom")
	await frames(120)
	check(world.perkins.does == "waits" and world.piles.size() >= 1 and player.pack_total() == 0.0, "while a boss is awake he waits")
	world.enemies.erase(duke)
	duke.queue_free()
	world.boss = null
	await frames(240)
	check(player.pack_total() >= 19.0, "and afterwards goes on")
	# a heap he cannot get at does not hold him for ever
	world.piles.clear()
	player.pack.bloom = 0.0
	world.add_pile(Vector2(20, 20), 20.0, "bloom")
	world.piles[0].pos = Vector2(Level.TILE * 0.5, player.position.y)
	world.add_pile(player.position + Vector2(-60, 90), 20.0, "bloom")
	await frames(60 * 12)
	check(player.pack_total() >= 19.0, "a heap in the wall does not keep him from the others")
	# through doors, and in a real world
	var number: int = KINDS.dampley_hall
	_start(number, _with(number))
	await _dug()
	player.found.append("perkins")
	await frames(10)
	var outside: Vector2 = world.perkins.pos
	world.kill(_holder())
	world.enter("dampley_hall")
	await frames(5)
	check(world.perkins.pos.distance_to(player.position) < 120.0 and world.perkins.does == "waits", "he comes along through the door, and waits while his lordship is up")
	world.leave()
	await frames(5)
	check(world.perkins.pos.distance_to(player.position) < 120.0, "and out again")
	check(outside != Vector2.INF, "")


# ---------------------------------------------------------------- a whole world

func _whole_world(number: int, run_seed: int, boss: bool) -> void:
	_start(number, run_seed)
	stuck = ""
	takes = run_seed % 2
	var bot := Bot.new()
	bot.enters = true
	var clock := 0.0
	var stood := Vector2.ZERO
	var leans := false
	var told := ""
	var holder: String = _holder().title
	Visits.book.clear()
	while stuck == "" and (told == "" or boss and not (is_instance_valid(world.boss) and world.boss.awake)):
		if world.over != "":
			stuck = "it was over: " + world.over
		elif world.dungeon == null:
			if not world.cellar.key and world.seals >= world.SEALS_NEEDED:  # the gate stays shut until he has the key: he would stroll through it on his way
				world.seals -= 1
			bot.step(world)
			if fmod(clock, 5.0) < 1.0 / 60.0:
				leans = player.position.distance_to(stood) < 4.0
				stood = player.position
			if leans and fmod(clock, 5.0) < 1.0:  # he cannot die, and so leans on a wall for ever where anybody else walks round
				Bot.push("", Vector2.from_angle(floorf(clock / 5.0) * 2.4))
			await physics_frame
			clock += 1.0 / 60.0
			if clock > LONGEST:
				stuck = "up there for ever: %s at %s, %d seals, %s" % [bot.goal_name, player.position, world.seals, world.cellar]
		elif not world.crossing.is_empty():
			Bot.release_all()
			await step()
		else:
			var came: float = world.time
			await _solve()
			while stuck == "" and not world.crossing.is_empty():
				await step()
			level = world.level
			told = "in after %d s, %d s in there, took %s" % [came, world.time - came, Visits.book[-1].prize if not Visits.book.is_empty() else "?"]
			bot = Bot.new()
			bot.enters = true
	Bot.release_all()
	check(stuck == "", "world %d, seed %d: %s" % [number + 1, run_seed, stuck])
	if stuck == "":
		check(world.cellar.done and world.door_mark().state == "done" and Visits.book[-1].won, "world %d, seed %d: all of it is done" % [number + 1, run_seed])
	print("world %d, seed %d: %s, %s%s" % [number + 1, run_seed, holder, told, "; the boss after %d s, %d seals" % [world.time, world.seals] if boss else ""])
