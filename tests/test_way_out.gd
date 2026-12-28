extends SceneTree
## Digs the houses with many seeds and looks for the way out of the last room: -s tests/test_way_out.gd -- 1000
## It is there, in a wall that can be seen, in nobody's way, and one gets to it from where the big one falls.

const House := preload("res://house_level.gd")
const Content := preload("res://content.gd")
const Player := preload("res://player.gd")
const REACH := 40.0  # the hand of the undertaker is not longer than that


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var many := int(args[0]) if args.size() > 0 else 100
	var bad := 0
	for kind: String in ["weigh_house", "dampley_hall"]:
		var count := {"houses": 0, "no door": 0, "in front": 0, "thin": 0}
		var faults := {}
		for i in many:
			var house := House.new()
			house.kind = kind
			house.strata = Content.STRATA[0].duplicate()
			house.strata.regions = house.grounds()
			house.dig(kind, 1000 + i * 77)
			if not house.found:
				continue
			count.houses += 1
			if house.way_out.is_empty():
				count["no door"] += 1
				continue
			var wall: Vector2i = house.way_out.wall
			count["in front"] += int(wall.x + wall.y > 0)
			var along := Vector2i(wall.y, wall.x)
			count.thin += int(range(-2, 3).any(func(k): return house.tile_at(house.way_out.tile + along * k + wall * 4) != House.WALL))
			for fault in _look_at(house):
				faults[fault] = faults.get(fault, 0) + 1
		print(kind, " ", count, " faults ", faults)
		bad += faults.size() + count["no door"]
	print("PASSED" if bad == 0 else "FAILED %d" % bad)
	quit(0 if bad == 0 else 1)


func _look_at(house: House) -> Array:
	var faults := []
	var door: Vector2 = house.way_out.pos
	var from := Vector2.ZERO
	if house.kind == "weigh_house":
		from = House.middle(house.pans[0].get_center())
	else:  # like meet() in dampley_hall.gd
		from = House.middle(house.bed.meet)
	for i in 2:  # the two prizes
		if door.distance_to(from + Vector2(1, 1).normalized() * 45.0 + Vector2(1, -1).normalized() * 110.0 * (i - 0.5)) < 70.0:
			faults.append("beside a prize")
	for gate: Dictionary in house.gates:
		if gate.tiles.any(func(tile): return House.middle(tile).distance_to(door) < 2.0 * House.TILE):
			faults.append("beside a gate")
	var seen := {}  # as wide as the undertaker, in steps of half a tile
	var todo := [Vector2i.ZERO]
	seen[Vector2i.ZERO] = true
	var near := INF
	while not todo.is_empty():
		var at: Vector2i = todo.pop_back()
		var stands := from + Vector2(at) * 24.0
		near = minf(near, stands.distance_to(door))
		for side: Vector2i in House.SIDES:
			if not seen.has(at + side) and not house.blocked(stands + Vector2(side) * 24.0, Player.RADIUS) and not house.blocked(stands + Vector2(side) * 12.0, Player.RADIUS):
				seen[at + side] = true
				todo.append(at + side)
	if near > REACH:
		faults.append("nobody gets there")
	return faults
