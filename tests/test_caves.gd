extends SceneTree
## Digs many caves and proves each of them again from the outside, with the tunnels the game really digs. No world, no picture:
##   godot --headless --path . -s tests/test_caves.gd -- <how many> [<first seed>]

const Cave := preload("res://dungeon_level.gd")
const Content := preload("res://content.gd")


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	var many := int(words[0]) if words.size() > 0 else 100
	var first := int(words[1]) if words.size() > 1 else 1
	var bad := 0
	var stuck := 0
	var lucky := 0
	var small := 0
	var noticed := 0
	var walled := 0
	var why := {}
	var lists := {"tries": [], "ms": [], "holes": [], "veins": [], "needed": [], "floor": []}
	for run_seed in range(first, first + many):
		var cave := Cave.new()
		cave.strata = Content.STRATA[1]
		var began := Time.get_ticks_usec()
		cave.dig("night", run_seed)
		lists.ms.append((Time.get_ticks_usec() - began) / 1000)
		lists.tries.append(cave.tries)
		for fault in cave.why:
			why[fault] = why.get(fault, 0) + cave.why[fault]
		if not cave.found:
			small += 1
			continue
		lists.holes.append(cave.holes.size())
		lists.veins.append(cave._veins.size())
		lists.needed.append(cave.needed())
		lists.floor.append(cave.tiles.count(cave.FLOOR))
		for piece: Dictionary in cave.lies + cave.stands + cave.marks:
			if cave.tile_at(cave.tile_of(piece.pos)) in [cave.WALL, cave.HARD]:
				walled += 1
				print("FAIL  seed %d: a %s lies inside the earth" % [run_seed, piece.get("id", "lamp")])
		var again := Cave.new()
		again.strata = Content.STRATA[1]
		again.dig("night", run_seed)
		if again.tiles != cave.tiles or again.holes != cave.holes:
			bad += 1
			print("FAIL  seed %d is not the same cave twice" % run_seed)
		if not _fair(cave):
			lucky += 1
			print("FAIL  seed %d needs one lucky place" % run_seed)
		for turn in 3:
			if not _clumsy(cave, run_seed * 10 + turn):
				stuck += 1
				print("FAIL  seed %d, player %d is stuck" % [run_seed, turn])
		for vein in again._veins:  # the proof must also be able to say no
			vein.from = PackedInt32Array()
		noticed += 0 if again.solve()[1].is_empty() else 1
	print("%d caves, %d seeds without one, %d not the same twice, %d of %d clumsy players stuck, %d that need a lucky place, %d pieces inside the earth, sabotage noticed %d" % [many, small, bad, stuck, (many - small) * 3, lucky, walled, noticed])
	for what in lists:
		var row: Array = lists[what]
		row.sort()
		if not row.is_empty():
			print("   %-8s least %5d   middle %5d   most %5d" % [what, row[0], row[row.size() / 2], row[-1]])
	print("   thrown away: ", why)
	quit(1 if bad + stuck + small + lucky + walled > 0 else 0)


## Somebody who lets himself be found wherever he happens to stand. Every tunnel is there for good: can he still get everywhere?
func _clumsy(cave: Cave, dice_seed: int) -> bool:
	var kept := cave.tiles.duplicate()
	var dice := RandomNumberGenerator.new()
	dice.seed = dice_seed
	for i in dice.randi_range(1, 14):
		var reach := cave._reach()
		var stands := PackedInt32Array()
		for row in reach.size():
			if reach[row] == 1 and Vector2(row % cave.WIDE, row / cave.WIDE).distance_to(cave.spots[0].pos) >= cave.DOORSTEP:
				stands.append(row)
		var row := stands[dice.randi() % stands.size()]
		var at := Vector2i(row % cave.WIDE, row / cave.WIDE)
		var near := cave.holes.filter(func(hole): return Vector2(hole).distance_to(at) < cave.SMELL)
		if near.is_empty():
			continue
		for tile: Vector2i in cave.mole_line(cave.middle(near[dice.randi() % near.size()]), cave.middle(at)).tiles:
			cave.tiles[tile.y * cave.WIDE + tile.x] = cave.FLOOR
	var fine: bool = cave.solve()[1].is_empty()
	cave.tiles = kept
	return fine


## Without the proof's own lists: every hole and every place he can stand in, and only what gives way from eight of them for one hole.
func _fair(cave: Cave) -> bool:
	var kept := cave.tiles.duplicate()
	var new := true
	var done := {}
	var often := {}
	while new:
		new = false
		var reach := cave._reach()
		for hole: Vector2i in cave.holes:
			for y in range(maxi(hole.y - 13, 0), mini(hole.y + 14, cave.WIDE)):
				for x in range(maxi(hole.x - 13, 0), mini(hole.x + 14, cave.WIDE)):
					var at := Vector2i(x, y)
					if reach[y * cave.WIDE + x] == 0 or done.has([hole, at]) or Vector2(hole).distance_to(at) > cave.SMELL or Vector2(at).distance_to(cave.spots[0].pos) < cave.DOORSTEP:
						continue
					done[[hole, at]] = true
					var now := cave.tiles
					cave.tiles = kept
					var line: Array = cave.mole_line(cave.middle(hole), cave.middle(at)).tiles
					cave.tiles = now
					for tile: Vector2i in line:
						often[[hole, tile]] = often.get([hole, tile], 0) + 1
						if often[[hole, tile]] == 8 and (cave.tile_at(tile) == cave.HARD or cave.loose.has(tile) and cave.tile_at(tile) == cave.TREE):
							cave.tiles[tile.y * cave.WIDE + tile.x] = cave.FLOOR
							new = true
	var end := cave._reach()
	cave.tiles = kept
	return cave.spots.all(func(spot): return spot.role == "last" or end[spot.pos.y * cave.WIDE + spot.pos.x] == 1)
