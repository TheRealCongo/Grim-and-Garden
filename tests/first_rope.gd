extends SceneTree
## Where the bell rope of the first room of Dampley Hall hangs, seen from where one comes in:  -s tests/first_rope.gd -- <how many>

const House := preload("res://house_level.gd")
const Content := preload("res://content.gd")


func _initialize() -> void:
	var many := int(OS.get_cmdline_user_args()[0])
	var walls := {}
	var hidden := 0
	var unseen := 0
	var others := [0, 0]
	var far := 0.0
	var gates := {}
	for i in many:
		var house := House.new()
		house.kind = "dampley_hall"
		house.strata = Content.STRATA[0].duplicate()
		house.strata.regions = house.grounds()
		house.dig("dampley_hall", 7000 + i * 13)
		for rope: Dictionary in house.ropes:
			others[1] += 1
			others[0] += int(not _shows(house, rope))
		var steps: PackedInt32Array = house._steps(house.tile_of(house.start))
		for rope: Dictionary in house.ropes.filter(func(one): return steps[house._row(one.tile)] >= 0):
			walls[rope.wall] = walls.get(rope.wall, 0) + 1
			gates[house.gates[rope.gate].name] = gates.get(house.gates[rope.gate].name, 0) + 1
			unseen += int(not _shows(house, rope))
			hidden += int(not house.in_sight(house.start, House.middle(rope.tile)))
			far = maxf(far, house.start.distance_to(House.middle(rope.tile)) / House.TILE)
	print("on a wall that is not drawn as he comes in: ", unseen, " of ", many, "; of all ropes ", others)
	print("walls ", walls, " gates ", gates, " not in sight ", hidden, " furthest ", far, " tiles")
	quit()


## From the side from which the house is first seen.
func _shows(house: House, rope: Dictionary) -> bool:
	var ours := Vector2i.ZERO
	for way: Vector2i in house.towards_us():
		ours += way
	return Vector2(rope.wall).dot(ours) < 0.0
