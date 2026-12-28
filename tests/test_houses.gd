extends SceneTree
## Digs the two houses with many seeds and draws a few of them in letters: -s tests/test_houses.gd -- 40 [weigh_house|dampley_hall] [map]

const House := preload("res://house_level.gd")
const Content := preload("res://content.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var many := int(args[0]) if args.size() > 0 else 40
	var bad := 0
	for kind: String in ["weigh_house", "dampley_hall"]:
		if args.size() > 1 and args[1] != kind and args[1] != "map":
			continue
		var most := 0
		var sum := 0
		var none := 0
		var twice := 0
		var floors := []
		var why := {}
		var began := Time.get_ticks_msec()
		for i in many:
			var house := _dig(kind, 1000 + i * 77)
			most = maxi(most, house.tries)
			sum += house.tries
			for fault: String in house.why:
				why[fault] = why.get(fault, 0) + house.why[fault]
			if not house.found:
				none += 1
				continue
			floors.append(house.tiles.count(House.FLOOR))
			var again := _dig(kind, 1000 + i * 77)
			if again.tiles != house.tiles or again.props != house.props or str(again.ropes) != str(house.ropes):
				twice += 1
			if "map" in args and i < 2:
				_draw(house)
		floors.sort()
		print("%s: %d dug, %d without one, %d not the same twice, tries %.1f (most %d), %d ms each, floor %s to %s" % [kind, many, none, twice, sum / float(many), most,
			(Time.get_ticks_msec() - began) / maxi(many * 2, 1), floors[0] if floors else "-", floors[-1] if floors else "-"])
		print("  failed of: ", why)
		bad += none + twice
		bad += _sabotage(kind)
	print("PASSED" if bad == 0 else "FAILED %d" % bad)
	quit(0 if bad == 0 else 1)


func _dig(kind: String, dice: int) -> House:
	var house := House.new()
	house.kind = kind
	house.strata = Content.STRATA[0].duplicate()
	house.strata.regions = house.grounds()
	house.dig(kind, dice)
	return house


## The proof has to say no when something is missing.
func _sabotage(kind: String) -> int:
	var missed := 0
	for i in 10:
		var house := _dig(kind, 5000 + i)
		if not house.found:
			continue
		var list: Array = house.heaps if kind == "weigh_house" else house.ropes
		for k in list.size():
			var gone: Dictionary = list.pop_at(k)
			var needed: bool = kind == "dampley_hall" or house.spots[gone.spot].name in ["The Front Step", "The Two Plates"]
			if house._prove_house() == "" and needed:
				missed += 1
				print("FAIL %s: nobody misses number %d" % [kind, k])
			list.insert(k, gone)
		if house._prove_house() != "":
			missed += 1
			print("FAIL %s: not whole again" % kind)
	return missed


func _draw(house: House) -> void:
	var signs := {}
	for tile: Vector2i in house.carpet:
		signs[tile] = ":"
	for tile: Vector2i in house.boards:
		signs[tile] = "="
	for tile: Vector2i in house.grates:
		signs[tile] = "#"
	for tile: Vector2i in house.props:
		signs[tile] = "o"
	for pair: Array in [[house.plates, "P"], [house.heaps, "h"], [house.weights, "W"], [house.ropes, "r"], [house.hooks, "k"], [house.mats, "m"], [house.fronts, "f"]]:
		for thing: Dictionary in pair[0]:
			signs[thing.tile] = pair[1]
	for gate in house.gates:
		for tile: Vector2i in gate.tiles:
			signs[tile] = "D"
	signs[House.tile_of(house.start)] = "S"
	for y in house.size.y:
		var line := ""
		for x in house.size.x:
			var tile := Vector2i(x, y)
			line += signs.get(tile, " " if house.tile_at(tile) == House.WALL else ".")
		if line.strip_edges() != "":
			print(line)
