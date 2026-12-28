extends SceneTree
## What a house looks like from every room of it: an opening is an opening from everywhere, every wall has the paint of its own floor, and no
## wall ends below the floor before it, where there is nothing painted but white. No floor lies under a wall, or it would show between two
## storeys. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/test_sight.gd -- [<how many houses of each kind>] [<first seed>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const View := preload("res://view.gd")

var world: Node2D
var shut_ways := 0
var wrong_paint := 0
var hanging := 0
var buried := 0
var faces := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	var many := int(words[0]) if words.size() > 0 else 4
	var first := int(words[1]) if words.size() > 1 else 4
	world = Bot.open(self, false)
	await physics_frame
	for kind: String in ["weigh_house", "dampley_hall"]:
		for i in many:
			world.start(first + i)
			world.open_door(kind, world.level.beside_the_trail(3.5, true))
			while world.is_digging():
				OS.delay_msec(2)
				await physics_frame
			world.enter(kind)
			await physics_frame
			await _house()  # as one finds it ...
			for gate in world.level.gates.size():
				world.level.open_gate(gate, true)
			await _house()  # ... and with all its doors open
			print("%s %d: %d openings look shut, %d of %d faces in the wrong paint, %d upside down, %d stretches of floor inside a wall" % [kind, first + i, shut_ways, wrong_paint, faces, hanging, buried])
	var bad: int = shut_ways + wrong_paint + hanging + buried + errors.report()
	print("FAILED %d" % bad if bad else "PASSED")
	Bot.release_all()
	quit(1 if bad else 0)


func _house() -> void:
	var level = world.level
	var view = world.view
	var known := {}
	for room: Dictionary in level.rooms:
		for tile: Vector2i in level._tiles_of(room.area):
			if level.tile_at(tile) != Level.FLOOR:
				continue
			var rooms: Array = level.seen_from(tile)
			if known.has(rooms):
				continue
			known[rooms] = true
			world.player.position = Level.middle(tile)
			view._light_rooms()
			_openings()
			_walls()
			await physics_frame


## Where the light ends there is a wall or something shut, and never open floor.
func _openings() -> void:
	var level = world.level
	var view = world.view
	for row in level.tiles.size():
		var tile := Vector2i(row % level.size.x, row / level.size.x)
		if view._lit[row] == 0 or level.tiles[row] == Level.WALL:
			continue
		for side: Vector2i in Level.SIDES:
			var next := tile + side
			if level.tile_at(next) == Level.WALL or view._is_lit(next) or level.passages.has(next) and not level.gates[level.passages[next]].open:
				continue
			shut_ways += 1
	for part: PackedInt32Array in view.ground.polygons.slice(1):  # the first is the dark round it
		if view._inner[Level.tile_of(view.ground.polygon[part[0]] + Vector2(1, 1)).y * level.size.x + Level.tile_of(view.ground.polygon[part[0]] + Vector2(1, 1)).x] > 0:
			buried += 1


func _walls() -> void:
	var level = world.level
	var view = world.view
	for step: int in 8:
		view.step = step
		view._lay(step)
		for bank in view.banks.values():
			var tall: PackedFloat32Array = view._bank_heights(bank, step)
			var feet: PackedVector2Array = view._feet_of(bank)
			for k in bank.faces.size():
				if step == 0:
					faces += 1
					var before := Level.tile_of((bank.flats[bank.faces[k][0]] + bank.flats[bank.faces[k][1]]) / 2.0 + bank.outs[k] * 8.0)
					var paint: String = view._storeys.keys()[bank.storeys[k]]
					var right: Array = [level.floor_near(before)]
					if not view._is_lit(before):  # the dark end of a wall one sees: as one of the floors in the light beside it
						right = range(49).map(func(i): return before + Vector2i(i % 7 - 3, i / 7 - 3)).filter(func(tile): return level.inside(tile) and view._is_lit(tile) and level.tile_at(tile) != Level.WALL).map(func(tile): return level.floor_near(tile))
					wrong_paint += 1 if paint not in right and not right.is_empty() else 0
				for i in 2:
					var point: int = bank.faces[k][i]
					if (View.laid * bank.flats[point]).y - tall[point] > feet[point].y - 1.0:
						hanging += 1
	view.step = 0
	view._lay(0)
