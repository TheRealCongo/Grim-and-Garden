extends SceneTree
## Takes the photographs for the How to Play cards, in the real game. Needs a real renderer (run it through run_hidden.py):
##   godot --path . --resolution 2560x1440 --fixed-fps 60 --disable-vsync -s tests/how_shots.gd -- <folder> [names]
## Afterwards `godot --headless --path . --import` lets the game see new ones.

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const View := preload("res://view.gd")
const Ledger := preload("res://ledger.gd")
static var TURN_SEED := 3 if OS.get_environment("TURN_SEED") == "" else int(OS.get_environment("TURN_SEED"))
const SHAPE := Vector2(340, 230)  # as the cards show them; saved twice as large

var folder := ""
var world: Node2D
var player: Node2D


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	for id: String in (words.slice(1) if words.size() > 1 else ["shovel", "dash", "dead", "scoop", "spray", "compost", "growths", "relics", "seeds", "shed", "seals", "gate", "key", "prize", "trade", "crack", "thorns", "turn"]):
		seed(5)
		await call("_" + id)
		Bot.release_all()
		if is_instance_valid(world):
			world.free()
	quit()


func _open(run_seed: int, strata := 0) -> void:
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 3
	world.progress.keys.assign(world.Content.STRATA.slice(0, strata).map(func(entry): return entry.boss))
	world.progress.strata = strata
	world.start(run_seed)
	player = world.player
	world.get_node("HudLayer").hide()
	world.gerald.mode = "gone"
	for enemy in world.enemies.duplicate():
		if enemy != world.boss:
			world.enemies.erase(enemy)
			enemy.queue_free()
	await frames(3)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


## A direction on the flat map that looks like this one on the screen.
func _way(on_screen: Vector2) -> Vector2:
	return View.laid.affine_inverse().basis_xform(on_screen).normalized()


## Vermin that stands where it is put.
func _put(kind: String, off: Vector2, alert := true, frozen := true) -> Node2D:
	var enemy: Node2D = world.spawn(kind, player.position + off)
	enemy.alert = alert
	enemy.last_known = player.position
	enemy.set_physics_process(not frozen)
	return enemy


## The part of the screen around a spot, `wide` across.
func _snap(id: String, at: Vector2, wide := 460.0) -> void:
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	var scale := picture.get_width() / 1280.0
	var room := SHAPE * wide / SHAPE.x
	var corner := (at - room / 2.0).clamp(Vector2.ZERO, Vector2(1280, 720) - room)
	picture = picture.get_region(Rect2i(corner * scale, room * scale))
	picture.convert(Image.FORMAT_RGB8)
	picture.resize(int(SHAPE.x * 2), int(SHAPE.y * 2), Image.INTERPOLATE_LANCZOS)
	picture.save_jpg("%s/%s.jpg" % [folder, id], 0.92)
	print(id)


## Where a spot on the flat map is on the screen.
func _on_screen(at: Vector2) -> Vector2:
	return world.get_viewport().get_canvas_transform() * View.iso(at) if world.view.get_canvas_transform() == world.get_viewport().get_canvas_transform() else world.view.get_canvas_transform() * View.iso(at)


func _here() -> Vector2:
	return _on_screen(player.position) - Vector2(0, 40)


## A clear, pretty spot: open ground all round and something growing near it.
func _clearing() -> void:
	var best := player.position
	var most := -1
	for tile: Vector2i in world.level.trail:
		var at := Level.middle(tile)
		var open: bool = world.level.places.all(func(place): return place.pos.distance_to(at) > (place.radius + 3.0) * Level.TILE)
		for y in range(-3, 4):
			for x in range(-3, 4):
				open = open and world.level.tile_at(tile + Vector2i(x, y)) == Level.FLOOR
		if not open or world.level.marks.any(func(mark): return mark.kind == "L" and mark.pos.distance_to(at) < 220.0):
			continue
		var near: int = world.plants.filter(func(plant): return plant.pos.distance_to(at) < 330.0 and plant.pos.distance_to(at) > 120.0).size()
		if near > most:
			most = near
			best = at
	player.position = best
	await frames(30)


func _shovel() -> void:
	await _open(11)
	await _clearing()
	var right := _way(Vector2(1, 0.25))
	_put("grub", right * 78.0)
	_put("turnip", right.rotated(0.75) * 96.0)
	Bot.push("", right)
	await frames(2)
	Bot.push("", Vector2.ZERO)
	Input.action_press("shovel")
	await frames(5)
	await _snap("shovel", _here() + Vector2(40, 0), 400)


func _dash() -> void:
	await _open(12)
	await _clearing()
	var left := _way(Vector2(-1, 0.15))
	var hog := _put("wasp", -left * 40.0)
	hog.windup_left = 0.3
	_put("grub", -left.rotated(0.7) * 80.0)
	Bot.push("", left)
	Input.action_press("dash")
	await frames(9)
	await _snap("dash", _here() + Vector2(50, 0), 400)


func _dead() -> void:
	await _open(13)
	await _clearing()
	Input.action_press("play_dead")
	await frames(80)
	var side := _way(Vector2(1, 0))
	_put("turnip", side * 120.0, false)
	_put("grub", -side.rotated(0.35) * 125.0, false)
	await frames(6)
	await _snap("dead", _here() + Vector2(0, 10), 420)


func _scoop() -> void:
	await _open(14)
	await _clearing()
	var side := _way(Vector2(1, 0.4))
	world.add_pile(player.position + side * 52.0, 90.0, "bloom")
	world.add_pile(player.position + side.rotated(1.2) * 92.0, 90.0, "rotten")
	world.add_pile(player.position + side.rotated(-1.3) * 100.0, 90.0, "burrow")
	Bot.push("", side)
	await frames(2)
	Bot.push("", Vector2.ZERO)
	await frames(50)
	Input.action_press("scoop")
	await frames(12)
	await _snap("scoop", _here() + Vector2(15, 10), 380)


func _spray() -> void:
	await _open(15)
	await _clearing()
	player.tea = player.tea_max()
	var side := _way(Vector2(1, 0.1))
	_put("grub", side * 130.0)
	_put("turnip", side.rotated(0.35) * 165.0)
	Bot.push("aim_", side)
	Input.action_press("spray")
	await frames(34)
	await _snap("spray", _here() + Vector2(75, 0), 420)


## He lies there, and in the belt the mulch becomes health, growth and tea.
func _compost() -> void:
	await _open(16)
	await _clearing()
	player.hp = 30.0
	player.pack.bloom = 90.0
	player.tea = 1.4
	Input.action_press("play_dead")
	await frames(125)  # any longer, and something grows on him
	await _snap("compost", _here() + Vector2(-15, 28), 380)
	world.get_node("HudLayer").show()
	await frames(5)
	await RenderingServer.frame_post_draw
	var hud := root.get_texture().get_image().get_region(Rect2i(236, 1204, 1020, 236))  # tanks, health and root, out of the belt
	hud.convert(Image.FORMAT_RGB8)
	hud.resize(510, 118, Image.INTERPOLATE_LANCZOS)
	var picture := Image.load_from_file("%s/compost.jpg" % folder)
	picture.blit_rect(hud, Rect2i(0, 0, 510, 118), Vector2i(0, picture.get_height() - 118))
	picture.save_jpg("%s/compost.jpg" % folder, 0.92)


func _growths() -> void:
	await _open(7)
	for growth: String in ["roots", "spore_burst", "sap", "worm", "pumpkin"]:
		player.grow(growth)
	player.position = world.level.places[0].pos + Vector2(40, 60)
	Input.action_press("down")
	await frames(20)
	Input.action_release("down")
	await frames(20)
	await _snap("growths", _here(), 260)


func _relics() -> void:
	await _open(18)
	await _clearing()
	world.offer_relics(player.position + _way(Vector2(0.2, -1)) * 62.0, world.Content.RELICS)
	await frames(20)
	await _snap("relics", _here() + Vector2(0, -20), 400)


func _seeds() -> void:
	var progress = load("res://progress.gd").new()
	progress.path = ""
	progress.seeds = 28  # so that the shovel is the first he can pay
	progress.bought = {"coat": 1, "urea": 2}
	var bench: Control = load("res://ui/bench.gd").new(progress, "", false)
	root.add_child(bench)
	for i in 80:
		await process_frame
	await _snap("seeds", Vector2(300, 170), 560)
	bench.free()


func _shed() -> void:
	var progress = load("res://progress.gd").new()
	progress.path = ""
	progress.seeds = 14
	progress.tools = {"rake": 1}
	progress.carried = {"hand": "rake"}
	Ledger._counts.fooled = 23
	var shed: Control = load("res://ui/shed.gd").new(progress)
	root.add_child(shed)
	for i in 80:
		await process_frame
	await _snap("shed", Vector2(325, 268), 600)
	shed.free()


func _stand_at(type: String, off: Vector2) -> Dictionary:
	for place in world.level.places:
		if place.type == type:
			player.position = place.pos + off
			await frames(40)
			return place
	return {}


func _seals() -> void:
	await _open(19)
	var place := await _stand_at("loot", Vector2(150, 90))
	world.spawn_guard("loot", place.pos, world.level.places.find(place))
	await frames(50)
	await _snap("seals", _on_screen(place.pos) + Vector2(10, -15), 480)


func _gate() -> void:
	for one in range(20, 40):
		await _open(one)
		var court: Dictionary = world.level.places[1]
		var middle := Vector2.ZERO
		for door: Vector2i in court.doors:
			middle += Level.middle(door) / court.doors.size()
		var out: Vector2 = court.pos.direction_to(middle)
		if View.iso(out).normalized().y > 0.8:
			player.position = middle + out * 105.0 + _way(Vector2(-1, 0)) * 50.0
			player.facing = -out
			await frames(40)
			await _snap("gate", _on_screen(middle) - Vector2(0, 20), 560)
			return
		world.free()


## In front of the back door of Dampley Hall.
func _key() -> void:
	await _open(22, 3)
	var at: Vector2 = world.level.beside_the_trail(3.5, true)
	world.open_door("dampley_hall", at)
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	player.position = world.level.slide(at, _way(Vector2(-0.35, 1)) * 105.0, 12.0)
	player.facing = player.position.direction_to(at)
	await frames(60)
	await _snap("key", _on_screen(at) - Vector2(0, 50), 470)


## Where Mother Delve was: only her relic is left, and he stands beside it.
func _beaten() -> void:
	await _open(7, 1)
	world.open_door("night", world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter("night")
	await frames(10)
	world.dungeon.tins = 2
	player.position = world.level.slide(world.dungeon.heart, _way(Vector2(0, 1)) * 60.0, 12.0)
	world.dungeon._wake_her()
	await frames(3)
	var her: Node2D = world.dungeon.delve
	her.under = false
	her.hurt(99999.0, Vector2.ZERO, true)
	await frames(200)
	world.remains.clear()
	var stand: Dictionary = world.dungeon.stands.filter(func(one): return one.id == "relic_short_cut")[0]
	for other in world.dungeon.stands.duplicate():
		if other != stand and world.dungeon.prizes.any(func(prize): return prize.pos == other.pos):
			world.dungeon.stands.erase(other)
	player.position = world.level.slide(stand.pos, _way(Vector2(-1, -0.12)) * 60.0, 12.0)
	player.facing = _way(Vector2(1, 0.7))
	await frames(60)


func _prize() -> void:
	await _beaten()
	var stand: Dictionary = world.dungeon.stands.filter(func(one): return one.id == "relic_short_cut")[0]
	await _snap("prize", (_on_screen(stand.pos) + _here()) / 2.0 - Vector2(0, 12), 300)


## The table with a growth and a ware laid on it.
func _trade() -> void:
	await _beaten()
	var over := CanvasLayer.new()
	root.add_child(over)
	var trade: Control = load("res://ui/trade.gd").new(
		[{"id": "worm", "tier": 1}, {"id": "good_arm", "tier": 3}, {"id": "pumpkin", "tier": 1}, {"id": "roots", "tier": 2}, {"id": "festering", "tier": 1}, {"id": "nightshade", "tier": 2}, {"id": "sap", "tier": 1}, {"id": "volunteers", "tier": 1}, {"id": "paws", "tier": 1}, {"id": "comfy_rot", "tier": 3}],
		[{"id": "blade", "name": "Whetted Shovel", "up": "2 levels up", "text": "25% more damage"}, {"id": "coat", "name": "Thicker Coat", "up": "2 levels up", "text": "27 more health"}, {"id": "flask", "name": "Hip Flask", "up": "2 levels up", "text": "2 more jars in the flask, and they are full"}])
	over.add_child(trade)
	for i in 40:
		await process_frame
	trade._put(trade.gives[1], trade.gives)
	trade._put(trade.gets[0], trade.gets)
	for i in 40:
		await process_frame
	await _snap("trade", Vector2(722, 350), 640)
	over.free()


## In front of a room behind a crack or thorns whose clue shows well: one that leads up and away from us.
func _before(kind: int, seeds: Array) -> Vector2:
	for one: int in seeds:
		await _open(one)
		for vault: Array in world.level.vaults:
			var into: Vector2 = Vector2(vault[1][4] - vault[0]).normalized()
			if world.level.tile_at(vault[0]) == kind and into in [Vector2.UP, Vector2.LEFT]:
				player.position = Level.middle(vault[0]) - into * 92.0 + into.orthogonal() * 34.0
				player.facing = into
				await frames(40)
				return Level.middle(vault[0])
		world.free()
	return Vector2.ZERO


func _crack() -> void:
	var from := 21 if OS.get_environment("CRACK_SEED") == "" else int(OS.get_environment("CRACK_SEED"))
	var at := await _before(Level.CRACKED, range(from, from + 20))
	await _snap("crack" + OS.get_environment("CRACK_SEED"), (_here() + _on_screen(at)) / 2.0, 420)


func _thorns() -> void:
	var at := await _before(Level.THORNS, range(21, 40))
	await _snap("thorns", (_here() + _on_screen(at)) / 2.0, 420)


## The same place from the usual side and from another one.
func _turn() -> void:
	await _open(TURN_SEED)
	for place in world.level.places:
		if place.type == "hollow":
			var mouth: Array = world.level.mouths[world.level.places.find(place)]
			player.position = world.level.slide(Level.middle(mouth[0]), Vector2(mouth[1]) * 1.2 * Level.TILE, 12.0)
			for i in 40:
				if world.level.place_at(player.position) >= 0:
					player.position = world.level.slide(player.position, Vector2(mouth[1]) * 12.0, 12.0)
			var halves: Array[Image] = []
			for half in 2:
				await frames(60)
				await RenderingServer.frame_post_draw
				var picture := root.get_texture().get_image()
				var scale := picture.get_width() / 1280.0
				var room := Vector2(SHAPE.x / 2.0 - 2.0, SHAPE.y) * 1.9
				var corner := (_on_screen(place.pos.lerp(player.position, 0.12)) - Vector2(0, 55) - room / 2.0).clamp(Vector2.ZERO, Vector2(1280, 720) - room)
				halves.append(picture.get_region(Rect2i(corner * scale, room * scale)))
				halves[-1].convert(Image.FORMAT_RGB8)
				halves[-1].resize(int(SHAPE.x) - 4, int(SHAPE.y * 2), Image.INTERPOLATE_LANCZOS)
				for i in 4:
					Input.action_press("turn")
					await frames(2)
					Input.action_release("turn")
					await frames(26)
			var both := Image.create_empty(int(SHAPE.x * 2), int(SHAPE.y * 2), false, Image.FORMAT_RGB8)
			both.fill(Color("e6dcc6"))
			for half in 2:
				both.blit_rect(halves[half], Rect2i(Vector2i.ZERO, halves[half].get_size()), Vector2i(half * (int(SHAPE.x) + 4), 0))
			both.save_jpg("%s/turn%s.jpg" % [folder, OS.get_environment("TURN_SEED")], 0.92)
			print("turn")
			return
