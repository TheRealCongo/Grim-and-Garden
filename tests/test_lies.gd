extends SceneTree
## Nothing may lie where nobody ever gets: goes into many dungeons and looks for every vermin, find and spot of theirs.
##   godot --headless --fixed-fps 60 --path . -s tests/test_lies.gd -- night|weigh_house|dampley_hall <how many> <first seed>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var bad := 0
var looked := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	world = Bot.open(self, false)
	world.hide()
	await physics_frame
	var apart := 0
	for i in int(words[1]):
		var run_seed := int(words[2]) + i
		world.start(run_seed)
		world.open_door(words[0], world.level.beside_the_trail(3.5, true))
		while world.is_digging():
			OS.delay_msec(5)
			await physics_frame
		world.enter(words[0])
		var got := _gets_to(world.level)
		for row in got.size():
			if got[row] == 0 and world.level.tiles[row] == Level.FLOOR:
				apart += 1
		for enemy in world.enemies:
			if enemy.kind != "suet":  # he sits on the other pan, behind the rail
				_look(got, enemy.position, enemy.kind, run_seed)
		for list: String in ["things", "pots", "plants", "piles", "seeds", "relics", "truffles", "pumpkins", "bodies"]:
			var all = world.get(list)
			for thing in all if all is Array else []:
				if thing is Dictionary and thing.has("pos"):
					_look(got, thing.pos, list + " " + str(thing.get("kind", "")), run_seed)
		for spot: Dictionary in world.level.spots:
			_look(got, Level.middle(spot.pos), spot.name, run_seed)
		for list: String in ["heaps", "weights", "ropes", "plates"]:
			var all = world.level.get(list)
			for thing in all if all is Array else []:
				_look(got, Level.middle(thing.tile), list, run_seed)
		world.leave()
	print("%s: %s, %d things in %d dungeons looked for, %d where nobody gets; open tiles nobody gets to: %d" % ["PASSED" if bad == 0 else "FAILED", words[0], looked, int(words[1]), bad, apart])
	quit(1 if bad > 0 else 0)


## Every tile he may ever stand on: with all doors of a house open, or with every tunnel a mole can be led to dig.
func _gets_to(level: RefCounted) -> PackedByteArray:
	var kept: PackedByteArray = level.tiles.duplicate()
	if level.straight:
		for gate: Dictionary in level.gates:
			for tile: Vector2i in gate.tiles:
				level.tiles[level._row(tile)] = Level.FLOOR
	else:
		var many := -1
		var tried := {}
		while many != level.tiles.count(Level.FLOOR):
			many = level.tiles.count(Level.FLOOR)
			var reach: PackedByteArray = level._reach()
			for hole: Vector2i in level.holes:
				for row in reach.size():
					var at := Vector2i(row % level.WIDE, row / level.WIDE)
					if reach[row] == 0 or Vector2(hole).distance_to(at) >= level.SMELL or tried.has([hole, row]):
						continue
					tried[[hole, row]] = true
					for tile: Vector2i in level.mole_line(level.middle(hole), level.middle(at)).tiles:
						level.tiles[level._row(tile)] = Level.FLOOR
		for tile: Vector2i in level.shell if level.get("shell") else {}:  # she breaks it herself
			level.tiles[level._row(tile)] = Level.FLOOR
	var got: PackedByteArray = level._reach()
	level.tiles = kept
	return got


func _look(got: PackedByteArray, at: Vector2, what: String, run_seed: int) -> void:
	looked += 1
	var tile := Level.tile_of(at)
	for x in range(-1, 2):
		for y in range(-1, 2):
			if got[world.level._row(tile + Vector2i(x, y))] == 1:
				return
	bad += 1
	print("FAIL  seed %d: %s at %s" % [run_seed, what, tile])
