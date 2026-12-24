extends SceneTree
## Builds hundreds of worlds and checks that every one can be finished, every reward reached, and no two are alike. Headless:
##   godot --headless --path . -s tests/test_level.gd -- <first seed> <count> <strata> [folder for pictures]

const Level := preload("res://level.gd")
const Content := preload("res://content.gd")

var failures := 0
var totals := {}  # how many of everything there is in a world on average; hidden places are counted over all worlds


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	var first := int(words[0])
	var count := int(words[1])
	var alike := {}
	var began := Time.get_ticks_msec()
	for run in range(first, first + count):
		var rng := RandomNumberGenerator.new()
		rng.seed = run
		var level := Level.new()
		level.strata = Content.STRATA[int(words[2]) - 1]
		level.generate(rng)
		if words.size() > 3:
			_picture(level).save_png("%s/world_%d.png" % [words[3], run])
		_check(level, run)
		if alike.has(level.tiles):
			fail("seeds %d and %d build the same land" % [run, alike[level.tiles]])
		alike[level.tiles] = run
		for mark in level.marks:
			totals[mark.kind] = totals.get(mark.kind, 0.0) + 1.0 / count
		for kind in [Level.WALL, Level.FLOOR, Level.TREE, Level.POOL]:
			totals["tile%d" % kind] = totals.get("tile%d" % kind, 0.0) + level.tiles.count(kind) / float(count)
	for key in totals:
		if totals[key] is float:
			totals[key] = roundi(totals[key])
	print("%d worlds from seed %d, %d ms each, all different: %s. On average %s" % [count, first, (Time.get_ticks_msec() - began) / count, alike.size() == count, totals])
	print("FAILED: %d" % failures if failures else "ALL LEVEL CHECKS PASSED")
	quit(1 if failures else 0)


func fail(text: String) -> void:
	failures += 1
	if failures <= 8:
		print("FAIL  " + text)


func _check(level: Level, run: int) -> void:
	var start := Level.tile_of(level.places[0].pos)
	var open := level._flood(start)
	var with_gate := level._flood(start, [Level.FLOOR, Level.SHUT])
	var with_all := level._flood(start, [Level.FLOOR, Level.SHUT, Level.CRACKED, Level.THORNS])
	if open.has(Level.tile_of(level.places[1].pos)):
		fail("seed %d: the Duke's garden is open from the start" % run)
	if not with_gate.has(Level.tile_of(level.places[1].pos)):
		fail("seed %d: the Duke's garden cannot be reached" % run)
	for y in level.size.y:
		for x in level.size.x:
			if level.tile_at(Vector2i(x, y)) == Level.FLOOR and not with_all.has(Vector2i(x, y)):
				fail("seed %d: ground at %d, %d is cut off" % [run, x, y])
				return
	for mark in level.marks:
		var tile := Level.tile_of(mark.pos)
		if mark.kind in "ETZVYU":
			continue
		if level.tile_at(tile) != Level.FLOOR:
			fail("seed %d: '%s' is not on open ground" % [run, mark.kind])
		var hidden: bool = (mark.kind == "$" and mark.place < 0) or (mark.place >= 0 and level.places[mark.place].type == "secret")
		var behind_thorns: bool = mark.kind == "C" and mark.place < 0
		if (hidden or behind_thorns) and with_gate.has(tile):
			fail("seed %d: a secret is open to everyone" % run)
		elif not hidden and not behind_thorns and mark.place != 1 and not open.has(tile):
			fail("seed %d: '%s' cannot be reached before the Duke" % [run, mark.kind])
		if mark.kind in "tgpwbnksrheqv" and mark.pos.distance_to(level.places[0].pos) < 10.0 * Level.TILE:
			fail("seed %d: vermin at the start" % run)
	_check_hollows(level, run, open)
	for index in [1, 2]:
		if level.places[index].doors.is_empty():
			fail("seed %d: %s has no gate" % [run, level.places[index].name])


## Exactly one hidden mini dungeon and at least one nook in every world: reachable, never needed, and out of sight from the
## usual side, with nothing but its own mouth open to the world. Sealed rooms have nothing but their crack or thorns.
func _check_hollows(level: Level, run: int, open: Dictionary) -> void:
	var kinds := {"hollow": 0, "nook": 0}
	for index in level.mouths:
		var place: Dictionary = level.places[index]
		kinds[place.type] += 1
		var sized := "%s radius %.1f" % [place.type, place.radius]
		totals[sized] = totals.get(sized, 0) + 1
		if place.type == "nook" and place.pos.distance_to(level.places[0].pos) < 37.0 * Level.TILE:
			totals["nook near the start"] = totals.get("nook near the start", 0) + 1
		if not place.get("hidden", false) or not open.has(Level.tile_of(place.pos)):
			fail("seed %d: %s cannot be reached" % [run, place.name])
		if level.mouths[index][1] not in [Vector2i.LEFT, Vector2i.UP]:
			fail("seed %d: the mouth of %s shows from the usual side" % [run, place.name])
	if kinds.hollow != 1 or kinds.nook < 1:
		fail("seed %d: %d hidden dungeons and %d nooks" % [run, kinds.hollow, kinds.nook])
	for vault: Array in level.vaults:
		for tile: Vector2i in vault[1]:
			for side in Level.SIDES:
				if level.tile_at(tile + side) != Level.WALL and tile + side not in vault[1] and tile + side != vault[0]:
					fail("seed %d: the sealed room at %s has a second way in" % [run, vault[0]])
	var hidden: Array = level.hollows.keys().filter(func(tile): return level.hollows[tile] < Level.SEALED)
	if level.hollows.size() != hidden.size() + 9 * level.vaults.size() or level.vaults.size() != Level.SECRETS + Level.THORN_NOOKS:
		fail("seed %d: sealed rooms are missing or overlap" % run)
	for tile: Vector2i in hidden:
		var mouth: Array = level.mouths[level.hollows[tile]]
		for side in Level.SIDES:
			if level.tile_at(tile + side) != Level.WALL and not level.hollows.has(tile + side) and side != mouth[1]:
				fail("seed %d: %s has a second way in" % [run, level.places[level.hollows[tile]].name])
	# Without them, everything else is still there.
	for tile: Vector2i in hidden:
		level._put(tile, Level.WALL)
	var rest := level._flood(Level.tile_of(level.places[0].pos))
	for tile: Vector2i in hidden:
		level._put(tile, Level.FLOOR)
	if rest.size() + hidden.size() != open.size():
		fail("seed %d: a hollow is the only way somewhere" % run)


func _picture(level: Level) -> Image:
	var image := Image.create_empty(level.size.x, level.size.y, false, Image.FORMAT_RGB8)
	for y in level.size.y:
		for x in level.size.x:
			var tile := Vector2i(x, y)
			var color: Color = Content.REGIONS[level.region_at(tile)].map
			match level.tile_at(tile):
				Level.WALL: color = Color("120d0b")
				Level.TREE: color = color.darkened(0.45)
				Level.POOL: color = Color("26505a")
				Level.CRACKED: color = Color.YELLOW
				Level.THORNS: color = Color.MAGENTA
				Level.FENCE, Level.SHUT: color = Color.WHITE
				_: color = color.lightened(0.35) if level.trail.has(tile) else color
			image.set_pixelv(tile, color)
	for mark in level.marks:
		image.set_pixelv(Level.tile_of(mark.pos), {"P": Color.GREEN, "o": Color.ORANGE, "L": Color.CYAN, "G": Color.LIGHT_GRAY, "H": Color.PINK, "C": Color.GOLD}.get(mark.kind, Color.RED))
	image.resize(level.size.x * 5, level.size.y * 5, Image.INTERPOLATE_NEAREST)
	return image
