extends SceneTree
## Writes the ground plans of some dungeons into a file, for tools that draw them: -s tests/map_dump.gd -- <file> <kind> <how many> [<first seed>]

const Content := preload("res://content.gd")


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	var kind := words[1]
	var plans := []
	for i in int(words[2]):
		var level = load("res://dungeon_level.gd" if kind == "night" else "res://house_level.gd").new()
		level.kind = kind
		level.strata = Content.STRATA[1].duplicate()
		level.strata.regions = level.grounds()
		level.dig(kind, (int(words[3]) if words.size() > 3 else 1) + i)
		if not level.found:
			plans.append(null)
			continue
		var plan := {"seed": (int(words[3]) if words.size() > 3 else 1) + i, "wide": level.size.x, "tries": level.tries, "tiles": Array(level.tiles), "regions": Array(level.regions), "start": _flat(level.tile_of(level.start)),
			"spots": level.spots.map(func(spot): return [spot.name, _flat(spot.pos), spot.role, _flat(spot.room.position), _flat(spot.room.size)]), "holes": level.holes.map(_flat), "posts": level.posts.map(func(post): return _flat(post.tile))}
		if kind != "night":
			plan.rooms = level.rooms.map(func(room): return [_flat(room.area.position), _flat(room.area.size), room.way, room.floor])
			plan.gates = level.gates.map(func(gate): return [gate.name, gate.tiles.map(_flat), gate.get("colour", "")])
			plan.ropes = level.ropes.map(func(rope): return [_flat(rope.tile), rope.colour])
			plan.stairs = level.stairs.map(func(one): return [_flat(one.area.position), _flat(one.area.size), _flat(one.down)])
			for list: String in ["plates", "heaps", "weights"]:
				plan[list] = level.get(list).map(func(one): return _flat(one.tile))
			plan.boards = level.boards.keys().map(_flat)
			plan.grates = level.grates.keys().map(_flat)
			plan.carpet = level.carpet.keys().map(_flat)
			plan.heights = Array(level.heights) if "heights" in level else []
		plans.append(plan)
	FileAccess.open(words[0], FileAccess.WRITE).store_string(JSON.stringify(plans))
	print("%d plans" % plans.size())
	quit()


func _flat(at: Vector2i) -> Array:
	return [at.x, at.y]
