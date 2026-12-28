extends SceneTree
## The door of a dungeon in the real worlds. For the same seed nothing else may be in another place because of it, and it stands where one gets to.
##   godot --headless --fixed-fps 60 --path . -s tests/test_doors.gd -- <how many seeds> [<the first>] [<another level.gd to compare with>]

const Level := preload("res://level.gd")
const Content := preload("res://content.gd")
const Pages := preload("res://pages.gd")
const Daily := preload("res://daily.gd")
const View := preload("res://view.gd")
const TILE := Level.TILE

var failed := 0


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	var first := int(words[1]) if words.size() > 1 else 1
	var other: Script = load(words[2]) if words.size() > 2 else Level
	Pages.Ledger.pages.clear()
	var none := 0
	var far := []
	var rooms := 0
	var closest := INF
	var regions := {}
	var backs := 0  # doors that show us their back until somebody turns the view
	for number in range(first, first + int(words[0])):
		for strata in Content.STRATA.size():
			var plain := [_dig(other, number, strata, true, ""), _dig(other, number, strata, false, "")]
			for i in 2 if other != Level else 0:  # a world that has no dungeon
				_check(_what(plain[i]) == _what(_dig(Level, number, strata, i == 0, "")), "seed %d, world %d: without a dungeon all is as it was" % [number, strata + 1])
			var doors := [_dig(Level, number, strata, true, "x"), _dig(Level, number, strata, false, "x")]
			for i in 2:
				var a := _what(plain[i])
				var b := _what(doors[i])
				for what: String in a:
					_check(a[what] == b[what], "seed %d, world %d, %s: %s is as it was" % [number, strata + 1, ["nobody has the picture", "he has the picture"][i], what])
			_check(doors[0].door_at == doors[1].door_at, "seed %d, world %d: with and without the picture the same door" % [number, strata + 1])
			if doors[0].door_at == Vector2.INF:
				none += 1
				print("no door: seed %d, world %d" % [number, strata + 1])
				continue
			var land: RefCounted = doors[0]
			var start := Level.tile_of(land.places[0].pos)
			var stands := Level.tile_of(land.door_at)
			var nearest := INF  # to the room of the picture: the tiles that are only dug for whoever still lacks it
			for i in land.tiles.size():
				if land.tiles[i] != doors[1].tiles[i]:
					nearest = minf(nearest, Vector2(i % land.size.x, i / land.size.x).distance_to(stands))
			if nearest < INF:
				rooms += 1
				closest = minf(closest, nearest)
				_check(nearest >= 4.0, "seed %d, world %d: the door keeps away from the room of the picture, %.1f tiles" % [number, strata + 1, nearest])
			far.append(land.door_at.distance_to(land.places[0].pos) / TILE)
			var region: String = land.region_at(Level.tile_of(land.door_at))
			regions[region] = regions.get(region, 0) + 1
			var looks: Vector2 = View.trail_from(land, land.door_at)
			_check(looks != Vector2.ZERO and land.trail.has(Level.tile_of(land.door_at + looks)), "seed %d, world %d: its front looks to the trail" % [number, strata + 1])
			backs += 1 if looks.normalized().dot(Vector2(1, 1) / sqrt(2.0)) < -0.38 else 0
			_check(land._flood(start).has(Level.tile_of(land.door_at)), "seed %d, world %d: one gets to the door" % [number, strata + 1])
			_check(not land.blocked(land.door_at + Vector2(56, 4), 18.0), "seed %d, world %d: and stands before it" % [number, strata + 1])
	far.sort()
	print("%d worlds without a place for it; from the shaft %.0f to %.0f tiles, middle %.0f; %s" % [none, far[0], far[-1], far[far.size() / 2], regions])
	print("%d of %d doors show their back at first" % [backs, far.size()])
	print("%d worlds have a room for the picture that is not dug for whoever has it; the door comes no nearer to it than %.1f tiles" % [rooms, closest])
	print("%s" % ("ALL PASSED" if failed == 0 else "%d FAILED" % failed))
	quit(mini(failed, 1))


func _dig(script: Script, number: int, strata: int, lacks: bool, dungeon: String) -> RefCounted:
	var land: RefCounted = script.new()
	land.strata = Content.STRATA[strata]
	land.with_portrait = lacks
	if dungeon != "":
		land.dungeon = dungeon
	var dice := RandomNumberGenerator.new()
	dice.seed = Daily.dice("DOOR%d" % number, strata)
	land.generate(dice)
	land.set_meta("dice", dice.state)
	return land


func _what(land: RefCounted) -> Dictionary:
	return {"the land": hash([land.size, land.tiles, land.regions, land.props]), "what stands there": hash(land.marks), "every place": hash(land.places),
		"the picture": hash(land.portrait), "the evening": land.evening, "the torn page": hash(Pages.hide(land)), "what is hidden": hash([land.vaults, land.hollows]), "the dice": land.get_meta("dice")}


func _check(fine: bool, what: String) -> void:
	if not fine:
		failed += 1
		print("FAIL  " + what)
