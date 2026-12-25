extends SceneTree
## The takes for the clip in making_of/, one scene at a time, with the game's own sound. Nothing is read from or saved to disk.
##   python tests/run_hidden.py 170 godot --path . --audio-driver Dummy --fixed-fps 60 --write-movie <take>.avi -s tests/clip.gd -- <scene>
## Scenes: title, gerald, fight, hidden, duke, world2, world3, world4, count. Each prints the frames at which it begins and ends.

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")

var world: Node2D
var hud: Control
var bot := Bot.new()


func _initialize() -> void:
	_run()


func _run() -> void:
	seed(7)
	var scene: String = OS.get_cmdline_user_args()[0]
	Ledger.path = ""
	if scene == "title":
		var title: Control = load("res://ui/title.tscn").instantiate()
		title.progress.path = ""
		title.progress.seeds = 0
		root.add_child(title)
		await _wait(60)
		await _take(210)
		quit()
		return
	world = Bot.open(self)
	hud = world.get_node("HudLayer/Hud")
	await physics_frame
	await call("_" + scene)
	Bot.release_all()
	quit()


func _gerald() -> void:
	var side := Vector2.ZERO
	var best := INF
	var chosen := 1
	for run_seed in range(1, 9):
		_begin(1, run_seed, {})
		for angle in 8:
			var way := Vector2.from_angle(TAU * angle / 8.0)
			var at: Vector2 = world.gerald.pos
			if range(1, 9).any(func(i): return world.level.blocked(at + way * 40.0 * i, 16.0)):
				continue
			# he should stand beside Gerald on the screen, not before or behind him
			var score := _clutter(at + way * 74.0, 3) + _clutter(at + way * 220.0, 2) + 3.0 * absf((way.x + way.y) / 1.414)
			if score < best:
				best = score
				side = way
				chosen = run_seed
	_begin(1, chosen, {})
	print("CHOSEN seed ", chosen, " clutter ", best)
	var gerald = world.gerald
	for enemy in world.enemies.duplicate():
		if enemy != world.boss and enemy.position.distance_to(gerald.pos) < 700.0:
			world.enemies.erase(enemy)
			enemy.queue_free()
	world.player.position = gerald.pos + side * 260.0
	world.player.hp = 62.0
	world.player.pack.bloom = 22.0
	await _wait(150)
	_mark("begin")
	await _walk_to(gerald.pos + side * 74.0, 70)
	await _wait(8)
	Input.action_press("play_dead")
	await _wait(140)
	Input.action_release("play_dead")
	await _wait(60)
	_mark("end")


func _fight() -> void:
	await _wilds(1, {})


func _world2() -> void:
	await _wilds(2, {})


func _world3() -> void:
	await _wilds(3, {"coat": "pumpkin_husk", "hat": "gerald_bowler", "shovel": "rib_shovel"})


func _world4() -> void:
	await _wilds(4, {"hat": "turnip_top", "shovel": "soup_ladle"})


## A fight with the largest pack that stands in the open, out of eight gardens (or the garden and spot given).
func _wilds(number: int, clothes: Dictionary) -> void:
	var found: Array = []
	for run_seed in range(1, 9):
		_begin(number, run_seed, clothes)
		for enemy in _packs(14):
			var pack: Array = world.enemies.filter(func(other): return other != world.boss and other.position.distance_to(enemy.position) < 260.0)
			found.append([minf(pack.size(), 5.0) * 3.0 - _clutter(enemy.position, 4) * 0.7, run_seed, enemy.position, pack.size()])
	found.sort_custom(func(a, b): return a[0] > b[0])
	var given := OS.get_cmdline_user_args()
	var pick: Array = found[int(given[1]) * 4 if given.size() > 1 else 0]
	print("CHOSEN ", pick)
	_begin(number, pick[1], clothes)
	await _wait(90)
	_before(pick[2], 6)
	bot.plays_dead = false
	await _wait(45)
	_mark("begin")
	await _play(330)
	_mark("end")


func _hidden() -> void:
	var best := INF
	var chosen := 1
	var index := 0
	for run_seed in range(1, 13):
		_begin(1, run_seed, {})
		for i: int in world.level.mouths:
			var out := Vector2(world.level.mouths[i][1])
			if world.level.places[i].type != "hollow":
				continue
			var score := _clutter(_doorstep(i), 3)
			print("  hollow seed ", run_seed, " ", i, " way out ", out, " clutter ", score)
			if score < best:
				best = score
				chosen = run_seed
				index = i
	_begin(1, chosen, {})
	var out: Vector2i = world.level.mouths[index][1]
	print("CHOSEN seed ", chosen, " way out ", out, " clutter ", best)
	await _wait(90)
	_before(_doorstep(index), 5)
	await _wait(45)
	_mark("begin")
	await _walk_to(_doorstep(index), 70)
	await _wait(12)
	for i in 3:
		await _turn("turn")
		await _wait(26)
	await _wait(6)
	await _walk_to(world.level.places[index].pos, 100)
	_mark("end")


func _doorstep(index: int) -> Vector2:
	return Level.middle(world.level.mouths[index][0]) + Vector2(world.level.mouths[index][1]) * Level.TILE * 1.4


func _duke() -> void:
	_begin(1, 3, {})
	var duke = world.boss
	world.seals = 3  # or he would not be here
	world.player.position = duke.position + Vector2(190, 120)
	duke.awake = true
	bot.plays_dead = false
	for i in 3:
		await _turn("turn")
		await _wait(26)
	duke.hp = duke.stats.hp * 0.45
	await _brave(200)
	duke.hp = duke.stats.hp * 0.14
	world.player.news_left = 0.0
	_mark("begin")
	await _brave(205)  # his next blow lands in full view: that is the last
	if world.boss != null:
		duke.hp = 1.0
		await _brave(120)
	if world.boss != null:
		duke.hurt(1000.0, Vector2.ZERO)
	_mark("falls")
	await _wait(8)
	var heap: Vector2 = world.remains.pos
	var aside := heap  # beside the heap on the screen, not in it
	for way in [Vector2(150, 0), Vector2(-150, 0), Vector2(0, 150), Vector2(0, -150)]:
		var here: Vector2 = heap + world.view.flat(way) - world.view.flat(Vector2.ZERO)
		if _clutter(here, 2) < 1.0 and (aside == heap or here.distance_to(world.player.position) < aside.distance_to(world.player.position)):
			aside = here
	await _walk_to(aside, 36)
	world.descent = world.GRAB_TIME + 1.45
	while world.pulled() == 0.0:
		Bot.look_down(world, 1.5)
		await physics_frame
	_mark("pull")
	while world.over == "":
		await physics_frame
	_mark("gone")
	await _wait(140)
	_mark("end")


## The last supper, and then the sun.
func _count() -> void:
	_begin(4, 3, {"hat": "turnip_top", "shovel": "soup_ladle"})
	world.progress.runs = 12
	world.earned = 31
	world.progress.seeds = 31
	world.time = 1874.0
	bot.plays_dead = false
	var count = world.boss
	world.seals = 3  # or he would not be here
	world.player.position = count.position + Vector2(230, 170)
	count.awake = true
	count.hp = count.stats.hp * 0.45
	await _brave(330)
	count.hp = count.stats.hp * 0.16
	world.player.news_left = 0.0
	_mark("begin")
	await _brave(560)
	count.hp = count.stats.hp * 0.02  # the next blow of the shovel is the last
	await _brave(600)
	if world.over == "":
		count.hurt(100000.0, Vector2.ZERO)
	_mark("falls")
	while hud.screen == null:
		await physics_frame
	_mark("sunrise")
	await _wait(330)
	_mark("end")


# ---------------------------------------------------------------- helpers

func _begin(number: int, run_seed: int, clothes: Dictionary) -> void:
	Ledger.wearing = clothes
	world.progress.keys.assign(world.Content.STRATA.slice(0, number - 1).map(func(entry): return entry.boss))
	world.progress.strata = number - 1
	world.progress.runs = 3
	world.start(run_seed)
	world.time = 60.0  # the keys have been read by then
	for boss in ["duke", "widow", "morell", "count"]:
		Ledger.add("beat_" + boss)
	Ledger.add("shovel_bosses", 9.0)
	Ledger.news.clear()  # so nothing is "New in the wardrobe"
	for lesson in ["dead", "spray", "scoop", "compost", "gerald", "trail", "seals", "grow"]:
		hud._said[lesson] = 9  # he has heard it all
	world.view.hint_left = 0.0
	world.view._hinted = true


func _packs(steps: int) -> Array:
	var level = world.level
	var start: Vector2 = level.places[0].pos
	var found: Array = world.enemies.filter(func(enemy): return enemy != world.boss and not level.hollows.has(Level.tile_of(enemy.position)) and level.paths.get_id_path(level.footing(start), level.footing(enemy.position)).size() > steps)
	found.sort_custom(func(a, b): return a.position.distance_to(start) < b.position.distance_to(start))
	return found


## Puts him this many tiles before a spot, on the way there from the start.
func _before(spot: Vector2, tiles: int) -> void:
	var path: Array = world.level.paths.get_id_path(world.level.footing(world.level.places[0].pos), world.level.footing(spot))
	world.player.position = Level.middle(path[maxi(path.size() - 1 - tiles, 0)])
	world.player.hp = world.player.max_hp()
	world.banner_left = 0.0


## How much stands around a spot that could hide him: walls, trees, pots and plants.
func _clutter(at: Vector2, reach: int) -> float:
	var much := 0.0
	var middle := Level.tile_of(at)
	for y in range(-reach, reach + 1):
		for x in range(-reach, reach + 1):
			if world.level.tile_at(middle + Vector2i(x, y)) != Level.FLOOR:
				much += 1.0
	for pot in world.pots:
		much += 1.0 if pot.distance_to(at) < reach * Level.TILE else 0.0
	for plant in world.plants:
		much += 1.0 if plant.pos.distance_to(at) < reach * Level.TILE else 0.0
	return much


## Plays on, and is not allowed to die of it.
func _brave(ticks: int) -> void:
	for i in ticks:
		if world.over != "" or world.descent > 0.0:
			break
		world.player.hp = maxf(world.player.hp, 45.0)
		world.player.news_left = 0.0
		bot.step(world)
		await physics_frame
	Bot.release_all()


func _play(ticks: int) -> void:
	for i in ticks:
		bot.step(world)
		await physics_frame
	Bot.release_all()


func _walk_to(spot: Vector2, ticks: int) -> void:
	for i in ticks:
		Bot.release_all()
		if world.player.position.distance_to(spot) > 10.0:
			bot._walk(world, spot)
		await physics_frame
	Bot.release_all()


func _turn(action: String) -> void:
	await process_frame
	Input.action_press(action)
	await _wait(3)
	Input.action_release(action)


func _take(ticks: int) -> void:
	_mark("begin")
	await _wait(ticks)
	_mark("end")


func _mark(name: String) -> void:
	print("MARK ", name, " ", Engine.get_process_frames())


func _wait(ticks: int) -> void:
	for i in ticks:
		await physics_frame
