extends RefCounted
## One open stretch of underground land: regions that run into each other, trails between landmarks, ponds, trees and
## hidden hollows. Built from noise, so every seed is a new world. Then answers questions about walls, sight and paths.

const Content := preload("res://content.gd")

const TILE := 48.0
const SIZE := Vector2i(118, 118)
const LAND := 53.0  # rough radius of the land, in tiles
const SIDES := [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.DOWN, Vector2i.UP]
const WILDS := 6  # further points that only spread their region
const SECRETS := 5
const THORN_NOOKS := 2
const PACKS := 17
const NOOKS := 2
const SEALED := 1000  # from here on a hidden place is one of the `vaults`
## The one mini dungeon of each world that only shows once you turn the view: name and tip, by the boss of the strata.
const HOLLOWS := {
	"duke": ["The Back Garden", "He never shows it to visitors."],
	"widow": ["The First Husband", "She never mentions him. He never moved out."],
	"morell": ["The Missing Regiment", "Officially, they are on leave."],
	"count": ["The Bottom Drawer", "Things he meant to throw away, and things he meant to keep."],
}
## The one spot in the first world that still looks as everything did on the first evening (view.gd draws it so).
const EVENING := ["The First Evening", "The trees had not been delivered yet."]

enum {WALL, FLOOR, CRACKED, THORNS, SHUT, TREE, FENCE, POOL, HARD}  # HARD: pale earth that only a mole gets through, see dig_tunnel()

var strata: Dictionary = Content.STRATA[0]
var dug_from := 0  # the dice this land was made with: generate() makes it again with a `state` like this
static var ROUND := range(8).map(func(i): return Vector2.from_angle(TAU * i / 8.0))
static var CLOCK := range(12).map(func(i): return Vector2.from_angle(TAU * i / 12.0))

var size := SIZE
var tiles := PackedByteArray()
var regions := PackedByteArray()  # index into strata.regions for every tile
var seen := PackedByteArray()  # 1 where the player has looked
var banks := PackedFloat32Array()  # how deep each tile lies inside a bank of earth, 0 to 1
var ponds := PackedFloat32Array()
var with_portrait := false  # whether a picture is still to be found here
var dungeon := ""  # which dungeon this land has a door to; "" for none. Nothing else in it depends on that
var door_at := Vector2.INF  # where that door stands
var portrait := {}  # {door, pos, clues: [{kind, pos, way}]}: its sealed room, and what lies on the way there from the nearest trail
var unwanted := false  # nobody will ever go in: stop digging
var straight := false  # nothing is softened: walls run along the tiles
var faces := {}  # tile -> where the front of what stands there looks
var runs := {}  # tile -> true: what stands there is long, and runs along the y of the map instead of its x
var hollows := {}  # tile -> the hidden place it belongs to, or SEALED + a number in `vaults`; closed, these look like solid ground
var vaults: Array[Array] = []  # [the cracked wall or thorns in front, the tiles behind]: rooms that nobody sees until those are gone
var evening := Rect2i()  # the square room of the first evening; empty where there is none
var mouths := {}  # hidden place -> [the tile you enter it by, the way out of it]
var lids := PackedFloat32Array()  # `banks` as they look while every hollow is closed
var _lies := PackedByteArray()  # what the ground round each tile is like, as far as blocked() has asked, see _look_at()
var _solid := {}  # and what stands there: [banks or ponds?, middles of trunks, corners of all that is square]
var _cells := PackedByteArray()  # the same for the smooth outlines, see _cell()
var trail := {}  # tiles that belong to a trail
var props := {}  # tile -> what stands there, for TREE and FENCE tiles
var places: Array[Dictionary] = []  # {type, name, tip, pos, radius, visited, state, doors}
var marks: Array[Dictionary] = []  # {kind, pos, place}: everything the world should place
var paths := AStarGrid2D.new()
var _noise := FastNoiseLite.new()


func generate(rng: RandomNumberGenerator) -> void:
	dug_from = rng.state
	while not _dig_all(rng):
		if unwanted:
			return
	door_at = _find_door() if dungeon != "" else Vector2.INF
	if not with_portrait and not portrait.is_empty():  # its wall was only kept free, so that the world is the same without it
		portrait = {}
		var room: Array = vaults.pop_back()
		for tile: Vector2i in room[1] + [room[0]]:
			_put(tile, WALL)
	_build_paths()


## A whole world with its hidden places. False: begin again, something that belongs in it found no room.
func _dig_all(rng: RandomNumberGenerator) -> bool:
	if not _build(rng):
		return false
	_dig_hollows()
	evening = Rect2i()
	portrait = _hang_portrait() if with_portrait or strata.boss == "duke" or dungeon != "" else {}
	if strata.boss != "duke":
		return true
	_dig_evening()
	return evening.has_area()


## One empty cave, for the rule checks.
func make_arena(wide := Vector2i(25, 19)) -> void:
	size = wide
	tiles.resize(size.x * size.y)
	tiles.fill(FLOOR)
	regions.resize(tiles.size())
	seen.resize(tiles.size())
	for x in size.x:
		for y in size.y:
			if x == 0 or y == 0 or x == size.x - 1 or y == size.y - 1:
				_put(Vector2i(x, y), WALL)
	places = [_place("arena", {"name": "", "tip": "", "radius": 0.0}, size / 2)]
	_build_paths()


# ---------------------------------------------------------------- building

func _build(rng: RandomNumberGenerator) -> bool:
	places.clear()
	marks.clear()
	trail.clear()
	props.clear()
	for list: PackedByteArray in [tiles, regions, seen]:
		list.resize(size.x * size.y)
	tiles.fill(WALL)
	seen.fill(0)
	_noise.seed = rng.randi()
	_noise.frequency = 0.045
	var sites := _choose_sites(rng)
	for a in places.size():
		for b in a:
			var room: float = places[a].radius + places[b].radius + (7.0 if b == 1 or a == 1 else 3.0)
			if places[a].pos.distance_to(places[b].pos) < room * TILE:
				return false
	_shape_land(sites)
	_dig_trails(sites, rng)
	var start: Vector2i = sites[0].tile
	var court: Dictionary = places[1]
	_stamp_court(court)
	_stamp_graveyard(places[2], rng)
	if court.doors.is_empty() or places[2].doors.is_empty():
		return false
	# The Duke's gate stays shut for a long time: everything else must be reachable without it.
	var open := _flood(start)
	for place in places:
		if place != court and not _near_open(tile_of(place.pos), open):
			return false
	if not _fill_unreachable(start, court):
		return false
	_clear_stubs()
	_stamp_places(rng)
	_plant_trees(rng)
	if not _hide_secrets(rng):
		return false
	_scatter(rng)
	return true


func _place(type: String, info: Dictionary, tile: Vector2i) -> Dictionary:
	return {"type": type, "name": info.name, "tip": info.tip, "pos": middle(tile), "radius": info.radius, "visited": false, "state": "", "doors": []}


## Spreads the landmarks and wild points far apart. The Duke lives furthest from where you start.
func _choose_sites(rng: RandomNumberGenerator) -> Array:
	var spots: Array[Vector2] = [Vector2.from_angle(rng.randf() * TAU) * 40.0]
	while spots.size() < strata.places.size() + WILDS:
		var best := Vector2.ZERO
		var best_gap := -1.0
		for i in 40:
			var spot := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * 43.0
			var gap := INF
			for other in spots:
				gap = minf(gap, spot.distance_to(other))
			if gap > best_gap:
				best = spot
				best_gap = gap
		spots.append(best)
	var first: Vector2 = spots.pop_front()
	spots.sort_custom(func(a, b): return a.distance_to(first) > b.distance_to(first))
	var last: Vector2 = spots.pop_front()
	var ordered := [first, last]
	# The other landmarks take the best spread spots, the wilds what is left.
	for i in range(spots.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var swap: Vector2 = spots[i]
		spots[i] = spots[j]
		spots[j] = swap
	ordered.append_array(spots)
	var sites := []
	var types: Array = strata.places.keys()
	for i in ordered.size():
		var tile := Vector2i(ordered[i]) + size / 2
		if i < types.size():
			var info: Dictionary = strata.places[types[i]]
			places.append(_place(types[i], info, tile))
			sites.append({"tile": tile, "radius": info.radius, "region": strata.regions.find(info.region)})
		else:
			sites.append({"tile": tile, "radius": 3.0, "region": rng.randi() % strata.regions.size()})
	return sites


func _shape_land(sites: Array) -> void:
	var spots := PackedVector2Array(sites.map(func(site): return Vector2(site.tile)))
	var reaches := PackedFloat64Array(sites.map(func(site): return site.radius + 2.0))
	var many := spots.size()
	for y in size.y:
		for x in size.x:
			var at := Vector2(x, y)
			var bend := Vector2(_noise.get_noise_2d(x * 1.7, y * 1.7), _noise.get_noise_2d(x * 1.7 + 500.0, y * 1.7)) * 16.0
			var bent := at + bend
			var nearest := 0
			var gap := bent.distance_squared_to(spots[0])
			for i in range(1, many):
				var other := bent.distance_squared_to(spots[i])
				if other < gap:
					nearest = i
					gap = other
			regions[y * size.x + x] = sites[nearest].region
			var tile := Vector2i(x, y)
			if x < 3 or y < 3 or x > size.x - 4 or y > size.y - 4:
				continue
			var ridge := _noise.get_noise_2d(x * 2.4 + 200.0, y * 2.4)
			var cleared := false
			for i in many:
				if at.distance_to(spots[i]) < reaches[i] + ridge * 2.0:
					cleared = true
					break
			if cleared:
				_put(tile, FLOOR)
			elif at.distance_to(Vector2(size) / 2.0) / LAND + _noise.get_noise_2d(x * 0.9, y * 0.9 + 900.0) * 0.35 < 1.0:
				_put(tile, WALL if ridge > strata.solid else POOL if _noise.get_noise_2d(x * 1.9, y * 1.9 + 300.0) > strata.wet else FLOOR)


## Joins every site to the nearest one already joined, with a wandering trail. The Duke comes last, so no trail needs him.
func _dig_trails(sites: Array, rng: RandomNumberGenerator) -> void:
	var joined := [sites[0]]
	var waiting := sites.slice(2)
	while not waiting.is_empty():
		var from: Dictionary = joined[0]
		var to: Dictionary = waiting[0]
		for a in joined:
			for b in waiting:
				if a.tile.distance_squared_to(b.tile) < from.tile.distance_squared_to(to.tile):
					from = a
					to = b
		waiting.erase(to)
		joined.append(to)
		_dig(from.tile, to.tile, rng)
	var closest: Dictionary = joined[0]
	for site in joined:
		if site.tile.distance_squared_to(sites[1].tile) < closest.tile.distance_squared_to(sites[1].tile):
			closest = site
	_dig(closest.tile, sites[1].tile, rng)


func _dig(from: Vector2i, to: Vector2i, rng: RandomNumberGenerator) -> void:
	var at := Vector2(from)
	var drift := rng.randf_range(-0.7, 0.7)
	while at.distance_to(to) > 1.0:
		drift = clampf(drift + rng.randf_range(-0.35, 0.35), -0.9, 0.9)
		var slack := clampf(at.distance_to(to) / 14.0, 0.0, 1.0)
		at += at.direction_to(to).rotated(drift * slack)
		at = at.clamp(Vector2(5, 5), Vector2(size) - Vector2(6, 6))
		for y in range(-1, 2):
			for x in range(-1, 2):
				var tile := Vector2i(at.round()) + Vector2i(x, y)
				_put(tile, FLOOR)
				if x * y == 0:
					trail[tile] = true


## A round garden behind a thick hedge of soil. Where the trail comes in stands the gate.
func _stamp_court(place: Dictionary) -> void:
	var centre := tile_of(place.pos)
	for tile in _disc(centre, 12.4):
		var gap := Vector2(tile).distance_to(centre)
		if gap < 9.6:
			_put(tile, FLOOR)
		elif gap < 11.4:
			if trail.has(tile):
				_put(tile, SHUT)
				place.doors.append(tile)
			else:
				_put(tile, WALL)


const YARD := Rect2(Vector2(-7.5, -6.5) * TILE, Vector2(15, 13) * TILE)  # what lies inside its fence, seen from its middle


## An iron-fenced yard. The fence is open where trails cross it, until the gates slam.
func _stamp_graveyard(place: Dictionary, rng: RandomNumberGenerator) -> void:
	var centre := tile_of(place.pos)
	for y in range(-7, 8):
		for x in range(-8, 9):
			var tile := centre + Vector2i(x, y)
			if absi(x) == 8 or absi(y) == 7:
				if trail.has(tile):
					_put(tile, FLOOR)
					place.doors.append(tile)
				else:
					_put(tile, FENCE)
					props[tile] = "fence_post" if absi(x) == 8 and absi(y) == 7 else "fence_y" if absi(x) == 8 else "fence_x"
			else:
				_put(tile, FLOOR)
				if absi(x) in [3, 6] and absi(y) in [2, 5] and rng.randf() < 0.85 and not trail.has(tile):
					_stand(tile, "tree_grave%d" % rng.randi_range(0, 1))


func _stamp_places(rng: RandomNumberGenerator) -> void:
	for index in places.size():
		var place := places[index]
		var centre := tile_of(place.pos)
		match place.type:
			"start":
				_mark("S", centre, index)
				_mark("L", centre + Vector2i(4, -2), index)
				for spot in [Vector2i(-4, 1), Vector2i(-3, 3), Vector2i(3, 4)]:
					_mark("o", centre + spot, index)
			"boss":
				_mark("D", centre, index)
				for spot in [Vector2i(-6, -5), Vector2i(6, -5), Vector2i(-6, 5), Vector2i(6, 5)]:
					_mark("L", centre + spot, index)
			"ambush":
				_mark("A", centre, index)
			"vigil":
				_stand(centre, "eye")
				_mark("E", centre, index)
				_mark("C", centre + Vector2i(0, 2), index)
				_mark("g", centre + Vector2i(5, 1), index)
				for ring in [[4.2, 5], [7.4, 8]]:
					var turn := rng.randf() * TAU
					for i in ring[1]:
						_stand(centre + Vector2i((Vector2.from_angle(turn + TAU * i / ring[1]) * ring[0]).round()), "stone")
			"gauntlet":
				_mark("C", centre, index)
				for tile in _disc(centre, 9.5):
					for ring in [2.5, 5.5, 8.5]:  # with room to stand and wait in between
						if absf(Vector2(tile).distance_to(centre) - ring) < 0.6:
							_mark("G", tile, index)
							marks[-1].ring = ring
			"elite":
				_mark("B", centre, index)
				var turn := rng.randf() * TAU
				for i in 6:
					_stand(centre + Vector2i((Vector2.from_angle(turn + TAU * i / 6.0) * rng.randf_range(4.5, 6.5)).round()), "rock")
			"loom":
				_mark("C", centre, index)
				_mark("L", centre + Vector2i(1, -3), index)
				var turn := rng.randf() * TAU
				for i in 6:  # stones that shoot thorns inwards, in turn
					var spot := centre + Vector2i((Vector2.from_angle(turn + TAU * i / 6.0) * 8.2).round())
					_stand(spot, "stone")
					_mark("Z", spot, index)
					marks[-1].ring = i
			"colours":
				_stand(centre, "flagpole")
				_mark("C", centre + Vector2i(0, 2), index)
				var turn := rng.randf() * TAU
				for i in 5:  # horns that blow bouncing spores
					var spot := centre + Vector2i((Vector2.from_angle(turn + TAU * i / 5.0) * 8.2).round())
					_stand(spot, "horn")
					_mark("Z", spot, index)
					marks[-1].ring = i
			"range":
				_mark("C", centre, index)
				var turn := rng.randf() * TAU
				for i in 4:
					var spot := centre + Vector2i((Vector2.from_angle(turn + TAU * i / 4.0) * 4.6).round())
					_stand(spot, "target")
					_mark("V", spot, index)
				for spot in [Vector2i(0, -2), Vector2i(2, 1), Vector2i(-2, 1)]:
					_mark("s", centre + spot, index)
				for i in 3:  # guns that shell you, in turn
					var spot := centre + Vector2i((Vector2.from_angle(turn + 0.5 + TAU * i / 3.0) * 8.6).round())
					_stand(spot, "gun")
					_mark("Z", spot, index)
					marks[-1].ring = i * 2
			"banquet":
				_stand(centre, "host")
				_mark("C", centre + Vector2i(0, 2), index)
				var turn := rng.randf() * TAU
				for i in 5:  # a plate on each table, and somebody who no longer wants it
					var out := Vector2.from_angle(turn + TAU * i / 5.0)
					var spot := centre + Vector2i((out * 5.4).round())
					_stand(spot, "table")
					_mark("Y", spot, index)
					_stand(centre + Vector2i((out * 6.7).round()), "guest%d" % (i % 3))
			"pendulum":
				_stand(centre, "clock")
				_mark("C", centre + Vector2i(0, 2), index)
				var turn := rng.randf() * TAU
				for i in 4:  # between every two weights a pendulum swings in and out
					var spot := centre + Vector2i((Vector2.from_angle(turn + TAU * i / 4.0) * 7.0).round())
					_stand(spot, "weight")
					_mark("U", spot, index)
					var out := Vector2.from_angle(turn + TAU * (i + 0.5) / 4.0)
					_mark("Q", centre + Vector2i((out * 5.6).round()), index)
					marks[-1].ends = [middle(centre) + out * 2.6 * TILE, middle(centre) + out * 9.0 * TILE]
					marks[-1].ring = i
			"nursery":
				_mark("C", centre, index)
				for i in 13:
					_mark("c", centre + Vector2i((Vector2.from_angle(i * 2.4) * (2.2 + i * 0.48)).round()), index)
			"loot":
				_mark("M", centre + Vector2i(-3, -1), index)
				_mark("X", centre, index)
				_mark("L", centre + Vector2i(-3, -2), index)
				_mark("H", centre + Vector2i(3, -2), index)
				for spot in [Vector2i(-3, 2), Vector2i(-1, 4), Vector2i(2, 3), Vector2i(4, 1), Vector2i(-4, 0)]:
					_mark("o", centre + spot, index)
				var guards: String = Content.PACKS[place_region(place)]
				_mark(guards[0], centre + Vector2i(0, -4), index)
				_mark(guards[-1], centre + Vector2i(-2, -4), index)


## A spot in the open beside a trail out of the burial shaft, about `gap` tiles from its middle: Gerald's.
func beside_the_trail(gap: float, tall := false) -> Vector2:
	var centre := tile_of(places[0].pos)
	var best := centre
	var best_score := INF
	for tile in _disc(centre, 8.0):
		var score := absf(Vector2(tile).distance_to(centre) - gap)
		if score >= best_score or tile_at(tile) != FLOOR or not _all_open(tile):
			continue
		var off := tile - centre
		if tall and off.x + off.y > 1 and absi(off.x - off.y) < 6:  # between him and whoever looks: he would come out of the shaft behind it
			continue
		var to_trail := INF
		for y in range(-3, 4):
			for x in range(-3, 4):
				if trail.has(tile + Vector2i(x, y)) and Vector2(tile + Vector2i(x, y)).distance_to(centre) > 3.0:
					to_trail = minf(to_trail, Vector2(x, y).length())
		if to_trail > 1.5 and to_trail < 3.2 and marks.all(func(mark): return mark.pos.distance_to(middle(tile)) > 1.8 * TILE):
			best = tile
			best_score = score
	return middle(best)


## Where the door of a dungeon stands: in the open beside a trail, a good way from the shaft and away from everything else. It changes no
## tile, and is chosen while the picture's room is there for everybody, so the same seed has the same door whether you have that picture or not.
func _find_door() -> Vector2:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(tiles) + 4
	var start := tile_of(places[0].pos)
	var open := _flood(start)
	var closed: Array = vaults.map(func(vault): return vault[0])  # a crack in the wall is to be seen, and to be got at
	var clues: Array = portrait.get("clues", []).map(func(clue): return clue.pos)
	for room in [3.2, 2.3, 1.5]:  # so many tiles round it are open, for a house front is wide; less only where a world has no more
		var spots: Array[Vector2i] = []
		for tile: Vector2i in open:
			if trail.has(tile) or hollows.has(tile) or tile_at(tile) != FLOOR or not _all_open(tile) or Vector2(tile).distance_to(start) < 16.0:
				continue
			var to_trail := INF
			for y in range(-4, 5):
				for x in range(-4, 5):
					if trail.has(tile + Vector2i(x, y)):
						to_trail = minf(to_trail, Vector2(x, y).length())
			if to_trail < 2.0 or to_trail > 4.5:
				continue
			if not range(2, 5).all(func(i): return [Vector2i(i, i), Vector2i(i + 1, i), Vector2i(i, i + 1)].all(func(step): return tile_at(tile + step) == FLOOR)) or not _disc(tile, room).all(func(near): return tile_at(near) == FLOOR):
				continue  # something in its way, or between it and whoever looks
			var at := middle(tile)
			if places.any(func(place): return place.pos.distance_to(at) < (place.radius + 3.0) * TILE) or marks.any(func(mark): return mark.pos.distance_to(at) < 2.5 * TILE) \
					or closed.any(func(other): return Vector2(other).distance_to(tile) < 5.0) or clues.any(func(other): return other.distance_to(at) < 2.5 * TILE):
				continue
			spots.append(tile)
		if not spots.is_empty():
			return middle(spots[rng.randi() % spots.size()])
	return Vector2.INF


## A tree only grows where all eight neighbours stay open, so trees can never close off a way through.
func _plant_trees(rng: RandomNumberGenerator) -> void:
	for i in 9000:  # random spots, so they do not line up; groves where the noise is high
		var tile := Vector2i(rng.randi_range(3, size.x - 4), rng.randi_range(3, size.y - 4))
		var grove := 0.05 + maxf(_noise.get_noise_2d(tile.x * 2.6 + 700.0, tile.y * 2.6), 0.0) * 1.3
		if tile_at(tile) == FLOOR and rng.randf() < grove and not trail.has(tile) and _is_wild(tile, 1.0) and _all_open(tile):
			var id: String = "rock" if rng.randf() < 0.12 else "tree_%s%d" % [region_at(tile), rng.randi_range(0, 1)]
			if id.begins_with("tree_parlour"):  # a living room, not a warehouse; and a coat rack is only a trick while it is rare
				if rng.randf() < 0.35:
					continue
				id = "tree_parlour%d" % (0 if rng.randf() < 0.25 else 1)
			_stand(tile, id)


func _all_open(tile: Vector2i) -> bool:
	for y in range(-1, 2):
		for x in range(-1, 2):
			if tile_at(tile + Vector2i(x, y)) != FLOOR:
				return false
	return true


## Rooms dug into solid ground, most behind a cracked wall, some behind thorns. Only the crack or the thorns show.
func _hide_secrets(rng: RandomNumberGenerator) -> bool:
	vaults.clear()
	var made := 0
	for attempt in 6000:
		if made == SECRETS + THORN_NOOKS:
			return true
		var tile := Vector2i(rng.randi_range(4, size.x - 5), rng.randi_range(4, size.y - 5))
		var side: Vector2i = SIDES[rng.randi() % 4]
		if tile_at(tile) != FLOOR or not _is_wild(tile, 3.0) or not _is_solid(tile, side):
			continue
		if vaults.any(func(vault): return Vector2(tile + side * 3).distance_to(vault[1][4]) < 10.0):
			continue  # apart enough that one can be open and the other closed
		var across := Vector2i(side.y, side.x)
		var thorny := made >= SECRETS
		_put(tile + side, THORNS if thorny else CRACKED)
		var room: Array[Vector2i] = []
		for depth in range(2, 5):
			for width in range(-1, 2):
				room.append(tile + side * depth + across * width)
				_put(room[-1], FLOOR)
		vaults.append([tile + side, room])
		if thorny:
			_mark("T", tile + side)
			_mark("C", tile + side * 3)
		elif made == 0:
			places.append(_place("secret", {"name": "The Forgotten Plot", "tip": "Nobody has mourned here in a long time.", "radius": 2.0}, tile + side * 3))
			_mark("C", tile + side * 3, places.size() - 1)
			_mark("H", tile + side * 4, places.size() - 1)
		else:
			_mark("$", tile + side * 3)
			_mark("$", tile + side * 4 + across * rng.randi_range(-1, 1))
		made += 1
	return false


## Hidden places: one mini dungeon and a few nooks, dug into solid ground with their mouths turned away from the usual
## side of the view. They come last and roll their own dice, so the rest of a world stays what it was. Nobody needs them.
func _dig_hollows() -> void:
	hollows.clear()
	mouths.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(tiles)
	var solid := _solidity()
	var start := tile_of(places[0].pos)
	var open := _flood(start)
	# How far it reaches, how wide its way in is, and how long that may be: the best that fits. From its mouth you should
	# see the smoke over it.
	for shape in [[5.4, 1, 4.0], [4.6, 1, 4.0], [5.4, 0, 4.0], [4.6, 0, 4.0], [3.8, 1, 4.0], [5.4, 1, 12.0], [4.6, 1, 12.0], [3.8, 0, 12.0], [3.2, 0, 12.0]]:
		if _dig_hollow(rng, "hollow", shape[0], shape[1], shape[2], solid, open, func(tile): return Vector2(tile).distance_to(start) > 14.0):
			_fill_hollow(rng, places.size() - 1, shape[0])
			break
	for i in NOOKS:
		for reach: float in [22.0, 36.0, 200.0] if i == 0 else [200.0]:  # the first one near the start
			if _dig_hollow(rng, "nook", 1.5, 0, 4.0, solid, open, func(tile): return Vector2(tile).distance_to(start) < reach and Vector2(tile).distance_to(start) > 7.0):
				var index := places.size() - 1
				var centre := tile_of(places[index].pos)
				_mark("C" if i == 0 else "$", centre, index)
				_mark("o", centre + Vector2i(1, -1), index)
				_mark("o", centre + Vector2i(-1, 1), index)
				break


## Whether a hidden place has been found: it stays open from then on.
func is_found(index: int) -> bool:
	return places[index].visited if index < SEALED else tile_at(vaults[index - SEALED][0]) == FLOOR


## Digs one hidden room where the ground is solid enough, with a way out to the left or up on the map: both lie behind it.
## `wide`: tiles on either side of the middle of that way; `way`: how long it may be.
func _dig_hollow(rng: RandomNumberGenerator, type: String, reach: float, wide: int, way: float, solid: PackedByteArray, open: Dictionary, fits: Callable) -> bool:
	var spots: Array[Vector2i] = []
	for y in range(3, size.y - 3):
		for x in range(3, size.x - 3):
			if solid[y * size.x + x] > ceili(reach) and fits.call(Vector2i(x, y)):
				spots.append(Vector2i(x, y))
	while not spots.is_empty():
		var pick := rng.randi() % spots.size()
		var centre := spots[pick]
		spots[pick] = spots[-1]
		spots.pop_back()
		if hollows.keys().any(func(tile): return Vector2(tile).distance_to(centre) < reach + 13.0) or vaults.any(func(vault): return Vector2(vault[1][4]).distance_to(centre) < reach + 8.0):
			continue  # apart enough that one can be open and the other closed
		for out: Vector2i in [Vector2i.LEFT, Vector2i.UP] if rng.randf() < 0.5 else [Vector2i.UP, Vector2i.LEFT]:
			var across := Vector2i(out.y, out.x)
			var long := 1
			while tile_at(centre + out * long) == WALL and long < reach + way:
				long += 1
			var outside := centre + out * long
			if not open.has(outside) or not _is_wild(outside, 0.0) or marks.any(func(mark): return mark.pos.distance_to(middle(outside)) < 1.5 * TILE):
				continue
			var clear := true
			for depth in range(1, long):
				for side in range(-wide - 1, wide + 2):
					clear = clear and tile_at(centre + out * depth + across * side) == WALL
			for side in range(-wide, wide + 1):
				clear = clear and open.has(outside + across * side)
			if not clear:
				continue
			var info: Array = HOLLOWS.get(strata.boss, HOLLOWS.duke) if type == "hollow" else EVENING if type == "evening" else ["A Blind Spot", "It only looked solid from the front."]
			places.append(_place(type, {"name": info[0], "tip": info[1], "radius": reach}, centre))
			places[-1].hidden = true
			mouths[places.size() - 1] = [outside - out, out]
			var dug := _disc(centre, reach) if type != "evening" else _disc(centre, reach * 2.0).filter(func(tile): return maxi(absi(tile.x - centre.x), absi(tile.y - centre.y)) <= int(reach))
			for depth in range(1, long):
				for side in range(-wide, wide + 1):
					dug.append(centre + out * depth + across * side)
			for tile in dug:
				_put(tile, FLOOR)
				hollows[tile] = places.size() - 1
			return true
	return false


## Harder than what gives a seal: geysers that fire in a wave round the room, some of the locals, and whatever else this
## strata is known for. In the middle lie two relics, and both are yours.
func _fill_hollow(rng: RandomNumberGenerator, index: int, reach: float) -> void:
	var centre := tile_of(places[index].pos)
	_mark("K", centre, index)
	for ring: float in [reach - 1.5, reach - 3.5]:
		for tile in _disc(centre, reach):
			if ring > 1.0 and absf(Vector2(tile).distance_to(centre) - ring) < 0.6:
				_mark("G", tile, index)
				marks[-1].ring = (Vector2(tile - centre).angle() / TAU + 1.0) * (2.0 if ring > 2.0 else -1.0) / 0.31 + 20.0
	var turn := rng.randf() * TAU
	var locals: String = Content.PACKS[place_region(places[index])]
	for i in 3:  # at the far end, so that they do not notice you before you have found the way in
		_mark(locals[-1 - i], centre + Vector2i((-Vector2(mouths[index][1]).rotated(i - 1.0) * (reach - 1.6)).round()), index)
	for i in 4 if strata.cocoons > 0 else 0:
		_mark("c", centre + Vector2i((Vector2.from_angle(turn + 0.5 + TAU * i / 4.0) * (reach - 0.9)).round()), index)
	if strata.boss == "count":  # a pendulum across the way to the relics
		var out: Vector2i = mouths[index][1]
		var wide := Vector2(out).orthogonal() * TILE * minf(sqrt(reach * reach - 4.0) - 0.6, 3.2)
		_mark("Q", centre + out * 2, index)
		marks[-1].ends = [middle(centre + out * 2) - wide, middle(centre + out * 2) + wide]
		marks[-1].ring = 0.0
	if strata.watchers > 0:
		_mark("W", centre + Vector2i((Vector2.from_angle(turn + 1.0) * (reach - 1.2)).round()), index)
	if strata.wires > 0:
		var mouth: Array = mouths[index]
		var across := Vector2(mouth[1]).orthogonal() * TILE * 2.0
		_mark("|", mouth[0], index)
		marks[-1].ends = [middle(mouth[0]) - across, middle(mouth[0]) + across]


## One more hidden place in the first world. It comes after everything else with dice of its own, so the rest stays what it was.
func _dig_evening() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(tiles) + 3
	var start := tile_of(places[0].pos)
	var solid := _solidity()
	var open := _flood(start)
	for shape in [[4.5, 4.0], [3.5, 4.0], [4.5, 12.0], [3.5, 12.0]]:
		if _dig_hollow(rng, "evening", shape[0], 0, shape[1], solid, open, func(tile): return Vector2(tile).distance_to(start) > 16.0):
			_fill_evening(rng, places.size() - 1, int(shape[0]))
			return


## A square room, trees that are sticks with a circle on top, and one to three turnips. It is to be looked at, and in the first
## world the Rusty Trowel lies in it (world.gd). The way in from its mouth stays clear.
func _fill_evening(rng: RandomNumberGenerator, index: int, reach: int) -> void:
	var centre := tile_of(places[index].pos)
	var out: Vector2i = mouths[index][1]
	evening = Rect2i(centre - Vector2i(reach, reach), Vector2i(reach, reach) * 2 + Vector2i.ONE)
	var trees := 0
	for attempt in 200:
		var step := Vector2i(rng.randi_range(1 - reach, reach - 1), rng.randi_range(1 - reach, reach - 1))
		if trees <= reach and step * Vector2i(out.y, out.x) != Vector2i.ZERO and _all_open(centre + step):
			_stand(centre + step, "tree_evening")
			trees += 1
	var far: Array[Vector2i] = []  # from the mouth
	for x in range(evening.position.x, evening.end.x):
		for y in range(evening.position.y, evening.end.y):
			if tile_at(Vector2i(x, y)) == FLOOR and Vector2(Vector2i(x, y) - centre).dot(out) < 0.0:
				far.append(Vector2i(x, y))
	for i in rng.randi_range(1, 3):
		_mark("t", far.pop_at(rng.randi() % far.size()), index)


## One more sealed room, for a picture. It comes after everything else with dice of its own, so the rest of a world stays what it
## was. Best a short walk off the trails: room for a clue where you leave them and for another halfway.
func _hang_portrait() -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(tiles) + 2
	var start := tile_of(places[0].pos)
	var open := _flood(start)
	var steps := {}  # open tile -> the next one on the way to the nearest trail, and how far that is
	var queue: Array[Vector2i] = []
	for tile: Vector2i in trail:
		if open.has(tile):
			steps[tile] = [tile, 0]
			queue.append(tile)
	var next := 0
	while next < queue.size():
		var tile := queue[next]
		next += 1
		for side: Vector2i in SIDES:
			if open.has(tile + side) and not steps.has(tile + side):
				steps[tile + side] = [tile, steps[tile][1] + 1]
				queue.append(tile + side)
	var solid := _solidity()
	var spots := []  # [how unsuitable, tile, side]
	for tile: Vector2i in open:
		if not SIDES.any(func(side): return solid[(tile.y + side.y * 3) * size.x + tile.x + side.x * 3] >= 3 if inside(tile + side * 3) else false):
			continue
		if not _is_wild(tile, 1.0) or hollows.has(tile):
			continue
		for side: Vector2i in SIDES:
			if side.x + side.y > 0 or not _is_solid(tile, side):  # a wall whose face you see from the usual side
				continue
			var heart := tile + side * 3
			var apart := 99.0  # from other hidden places: enough that one can be open and the other closed, better more
			for vault: Array in vaults:
				apart = minf(apart, Vector2(heart).distance_to(vault[1][4]))
			for index: int in mouths:
				apart = minf(apart, Vector2(heart).distance_to(tile_of(places[index].pos)) - places[index].radius + 2.0)
			if apart < 8.0:
				continue
			var far: int = steps[tile][1] if steps.has(tile) else 99
			if not open.has(tile - Vector2i(side.y, side.x)):
				continue  # the corner there would turn the pale patch away
			spots.append([(0 if apart >= 10.0 else 40) + (0 if open.has(tile + Vector2i(side.y, side.x)) else 4) + maxi(5 - far, 0) * 3 + maxi(far - 14, 0) + (20 if Vector2(tile).distance_to(start) < 16.0 else 0), tile, side])
	if spots.is_empty():
		return {}
	var least: int = spots.reduce(func(low, spot): return mini(low, spot[0]), 1000)
	spots = spots.filter(func(spot): return spot[0] == least)
	var spot: Array = spots[rng.randi() % spots.size()]
	var door: Vector2i = spot[1] + spot[2]
	var across := Vector2i(spot[2].y, spot[2].x)
	_put(door, CRACKED)
	var room: Array[Vector2i] = []
	for depth in range(2, 5):
		for width in range(-1, 2):
			room.append(spot[1] + spot[2] * depth + across * width)
			_put(room[-1], FLOOR)
	vaults.append([door, room])
	var route: Array[Vector2i] = [spot[1]]
	while steps.has(route[-1]) and steps[route[-1]][1] > 0:
		route.append(steps[route[-1]][0])
	return {"door": door, "pos": middle(room[4]), "clues": _drop_clues(route)}


## Somebody carried it off in a hurry: a corner of the frame where they left the trail, a bent nail halfway.
func _drop_clues(route: Array[Vector2i]) -> Array[Dictionary]:
	var clues: Array[Dictionary] = []
	for clue: Array in [["frame", route.size() - 1], ["nail", route.size() / 2]]:
		for i in range(clue[1], -1, -1):  # the nearest tile on the way, or right beside it, where nothing else lies
			var free: Array = ([Vector2i.ZERO] + SIDES + SIDES.map(func(side): return side * 2)).map(func(side): return route[i] + side).filter(func(tile):
				return tile_at(tile) == FLOOR and not marks.any(func(mark): return mark.pos.distance_to(middle(tile)) < TILE * (2.0 if mark.kind in "CKXY" else 1.0)) \
						and not clues.any(func(other): return other.pos.distance_to(middle(tile)) < 1.5 * TILE))
			if not free.is_empty():
				clues.append({"kind": clue[0], "pos": middle(free[0]), "way": middle(route[i]).direction_to(middle(route[maxi(i - 3, 0)])) if i > 0 else Vector2.RIGHT})
				break
	return clues


## How far each tile lies from anything that is not solid ground, up to 9, counted like a king moves.
func _solidity() -> PackedByteArray:
	var far := PackedByteArray()
	far.resize(size.x * size.y)
	for y in range(1, size.y - 1):
		for x in range(1, size.x - 1):
			var at := y * size.x + x
			if tiles[at] == WALL:
				far[at] = mini(mini(mini(far[at - 1], far[at - size.x]), mini(far[at - size.x - 1], far[at - size.x + 1])) + 1, 9)
	for y in range(size.y - 2, 0, -1):
		for x in range(size.x - 2, 0, -1):
			var at := y * size.x + x
			far[at] = mini(mini(mini(far[at + 1], far[at + size.x]), mini(far[at + size.x + 1], far[at + size.x - 1])) + 1, far[at])
	return far


func _is_solid(tile: Vector2i, side: Vector2i) -> bool:
	var across := Vector2i(side.y, side.x)
	for depth in range(1, 6):
		for width in range(-2, 3):
			var at := tile + side * depth + across * width
			if tile_at(at) != WALL or at.x < 2 or at.y < 2 or at.x > size.x - 3 or at.y > size.y - 3:
				return false
	return true


## Plants, pots, lamps and packs of vermin, each kept apart from its own kind.
func _scatter(rng: RandomNumberGenerator) -> void:
	for spot in _spread(rng, 46, 5.0, 0.0):
		_mark("P", spot)
	for spot in _spread(rng, 16, 9.0, 0.0):
		_mark("o", spot)
	for spot in _spread(rng, 13, 13.0, 2.0):
		_mark("L", spot)
	for spot in _spread(rng, 4, 20.0, 2.0):
		_mark("H", spot)
	for spot in _spread(rng, strata.cocoons, 9.0, 1.0):
		_mark("c", spot)
	for spot in _spread(rng, strata.watchers, 12.0, 2.0):
		_mark("W", spot)
	_string_wires(rng)
	var start: Vector2i = tile_of(places[0].pos)
	for spot in _spread(rng, PACKS, 11.0, 3.0):
		var far := Vector2(spot).distance_to(start)
		if far < 13.0:
			continue
		var kinds: String = Content.PACKS[region_at(spot)]
		for i in rng.randi_range(1, 2) if far < 32.0 else rng.randi_range(2, 4):
			var at: Vector2i = spot + Vector2i(rng.randi_range(-2, 2), rng.randi_range(-2, 2))
			if tile_at(at) == FLOOR and _is_outside(at) and _is_wild(at, 0.0):
				_mark(kinds[rng.randi() % kinds.length()], at)


## Tripwires across narrow ways, from one solid thing to another.
func _string_wires(rng: RandomNumberGenerator) -> void:
	var strung: Array[Vector2i] = []
	for attempt in 4000:
		if strung.size() >= strata.wires:
			return
		var tile := Vector2i(rng.randi_range(4, size.x - 5), rng.randi_range(4, size.y - 5))
		if tile_at(tile) != FLOOR or not _is_wild(tile, 1.0) or not _is_outside(tile) or strung.any(func(other): return Vector2(other).distance_to(tile) < 7.0):
			continue
		var side: Vector2i = SIDES[rng.randi_range(0, 1) * 2]
		var from := tile
		var to := tile
		while tile_at(from - side) == FLOOR and to.distance_squared_to(from) < 50:
			from -= side
		while tile_at(to + side) == FLOOR and to.distance_squared_to(from) < 50:
			to += side
		var length := Vector2(to).distance_to(from)
		if length < 1.0 or length > 5.5:
			continue
		strung.append(tile)
		_mark("|", tile)
		marks[-1].ends = [middle(from) - Vector2(side) * TILE * 0.55, middle(to) + Vector2(side) * TILE * 0.55]


func place_region(place: Dictionary) -> String:
	return region_at(tile_of(place.pos))


## Up to `count` open wild tiles at least `gap` tiles apart and `clear` tiles away from any landmark.
func _spread(rng: RandomNumberGenerator, count: int, gap: float, clear: float) -> Array:
	var found := []
	for attempt in count * 30:
		var tile := Vector2i(rng.randi_range(4, size.x - 5), rng.randi_range(4, size.y - 5))
		if tile_at(tile) == FLOOR and not trail.has(tile) and _is_wild(tile, clear) and _is_outside(tile) \
				and found.all(func(other): return Vector2(tile).distance_to(other) >= gap):
			found.append(tile)
			if found.size() == count:
				break
	return found


## Not in a hidden hollow: those are only 3 tiles wide.
func _is_outside(tile: Vector2i) -> bool:
	for place in places:
		if place.type == "secret" and middle(tile).distance_to(place.pos) < 4.0 * TILE:
			return false
	for mark in marks:
		if mark.kind in "$TC" and mark.place < 0 and middle(tile).distance_to(mark.pos) < 4.0 * TILE:
			return false
	return true


func _is_wild(tile: Vector2i, clear: float) -> bool:
	for place in places:
		if middle(tile).distance_to(place.pos) < (place.radius + 1.0 + clear + (3.0 if place.type == "boss" else 0.0)) * TILE:
			return false
	return true


func _mark(kind: String, tile: Vector2i, place := -1) -> void:
	marks.append({"kind": kind, "pos": middle(tile), "place": place})


## A single tile of earth or water standing alone looks like a post or a stain: make it a boulder, or fill it in.
func _clear_stubs() -> void:
	for y in range(1, size.y - 1):
		for x in range(1, size.x - 1):
			var tile := Vector2i(x, y)
			var kind := tile_at(tile)
			if (kind != WALL and kind != POOL) or SIDES.any(func(side): return tile_at(tile + side) != FLOOR):
				continue
			if kind == POOL:
				_put(tile, FLOOR)
			else:
				_stand(tile, "rock")


## The tile of an area nearest to its middle that no tree stands on or in front of.
func clear_spot(area: Rect2i) -> Vector2:
	var tiles: Array[Vector2i] = []
	for x in range(area.position.x, area.end.x):
		for y in range(area.position.y, area.end.y):
			if range(4).all(func(i): return tile_at(Vector2i(x + i, y + i)) != TREE and tile_at(Vector2i(x + i + 1, y + i)) != TREE and tile_at(Vector2i(x + i, y + i + 1)) != TREE) and tile_at(Vector2i(x, y)) == FLOOR:
				tiles.append(Vector2i(x, y))
	var centre := area.get_center()
	tiles.sort_custom(func(a, b): return a.distance_squared_to(centre) < b.distance_squared_to(centre) or a.distance_squared_to(centre) == b.distance_squared_to(centre) and a < b)
	return middle(tiles[0] if not tiles.is_empty() else centre)


func _stand(tile: Vector2i, prop: String) -> void:
	_put(tile, TREE)
	props[tile] = prop


func _disc(centre: Vector2i, radius: float) -> Array[Vector2i]:
	var found: Array[Vector2i] = []
	var reach := ceili(radius)
	for y in range(-reach, reach + 1):
		for x in range(-reach, reach + 1):
			if Vector2(x, y).length() < radius:
				found.append(centre + Vector2i(x, y))
	return found


func _flood(from: Vector2i, through: Array = [FLOOR]) -> Dictionary:
	var found := {from: true}
	var queue: Array[Vector2i] = [from]
	while not queue.is_empty():
		var tile: Vector2i = queue.pop_back()
		for side: Vector2i in SIDES:
			var next := tile + side
			if not found.has(next) and (tiles[next.y * size.x + next.x] if inside(next) else WALL) in through:
				found[next] = true
				queue.append(next)
	return found


func _near_open(tile: Vector2i, open: Dictionary) -> bool:
	return _disc(tile, 2.0).any(func(near): return open.has(near))


## Whatever cannot be walked to becomes solid ground. False if too little land is left.
func _fill_unreachable(start: Vector2i, court: Dictionary) -> bool:
	var open := _flood(start, [FLOOR, SHUT])
	if not open.has(tile_of(court.pos)):
		return false
	for y in size.y:
		for x in size.x:
			if tile_at(Vector2i(x, y)) == FLOOR and not open.has(Vector2i(x, y)):
				_put(Vector2i(x, y), WALL)
	return open.size() > 4200


func _build_paths() -> void:
	for i in vaults.size():
		for tile in vaults[i][1]:
			hollows[tile] = SEALED + i
	if not portrait.is_empty():  # no crack: this one looks like any other wall
		hollows[portrait.door] = SEALED + vaults.size() - 1
	banks.resize(tiles.size())
	ponds.resize(tiles.size())
	var dug := tiles.duplicate()
	for tile: Vector2i in hollows:
		_put(tile, WALL)
	_soften(Vector2i.ZERO, size)
	lids = banks.duplicate()
	for tile: Vector2i in hollows:
		_put(tile, dug[tile.y * size.x + tile.x])
	for tile: Vector2i in hollows:
		_soften(tile - Vector2i.ONE, tile + Vector2i(2, 2))
	paths.region = Rect2i(Vector2i.ZERO, size)
	paths.cell_size = Vector2(TILE, TILE)
	paths.offset = Vector2(TILE, TILE) / 2.0
	paths.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	paths.update()
	paths.fill_solid_region(paths.region)
	for y in size.y:
		for x in size.x:
			if tiles[y * size.x + x] == FLOOR:
				paths.set_point_solid(Vector2i(x, y), false)


# ---------------------------------------------------------------- hard earth, and those who dig in it

const TUNNEL := 1.01  # tiles to either side of the line a mole takes: its tunnel is two wide
var shell := {}  # hard earth that no ordinary mole gets through
var loose := {}  # tile -> the thing it belongs to, by its tile: what the moles have dragged in, and it breaks when one comes through
var posts: Array[Dictionary] = []  # {tile, pos, spot, whole}: they stand like a tree until something goes through them
var tunnels := {}  # tiles that a mole has opened
var fresh: Array[Vector2i] = []  # what has changed since view.gd last looked


## Where a mole gets to that goes straight from `from` to `to`, and what it opens on the way: {tiles, posts, end, stopped}. It goes
## through open ground, hard earth, posts and what lies about loose; ordinary earth, rock and water stop it. `great`: she who gets through the shell, too.
func mole_line(from: Vector2, to: Vector2, great := false) -> Dictionary:
	var line := {"tiles": [] as Array[Vector2i], "posts": [] as Array[int], "end": to, "stopped": false}
	var free := _digs_until(from / TILE, to / TILE, great)
	if free < 1.0:
		line.stopped = true
		line.end = from.lerp(to, maxf(free - 1.0 / maxf(from.distance_to(to), 1.0), 0.0))
	var room := Rect2(from, Vector2.ZERO).expand(line.end).grow(TUNNEL * TILE)
	var first := tile_of(room.position)
	var last := tile_of(room.end)
	for y in range(first.y, last.y + 1):
		for x in range(first.x, last.x + 1):
			var tile := Vector2i(x, y)
			if tile_at(tile) == HARD and (great or not shell.has(tile)) and _far_from(from, line.end, tile) <= TUNNEL * TILE:
				line.tiles.append(tile)
			elif loose.has(tile) and tile_at(tile) == TREE and _far_from(from, line.end, tile) <= 0.71 * TILE:  # as far as a corner of it: whatever the line touches
				line.tiles.append(tile)
	for i in posts.size():
		if posts[i].whole and _far_from(from, line.end, posts[i].tile) <= TUNNEL * TILE:
			line.posts.append(i)
	return line


## How far of the way is free for a mole, 1 for all of it. Visits every tile the line crosses, as _crosses_only() does; exactly through a
## corner it goes if one of the two tiles beside it lets it.
func _digs_until(from: Vector2, to: Vector2, great: bool) -> float:
	var tile := Vector2i(from.floor())
	var last := Vector2i(to.floor())
	if not digs(tile, great):
		return 0.0
	var line := to - from
	var step := Vector2i(int(signf(line.x)), int(signf(line.y)))
	var stride := Vector2(1.0 / absf(line.x) if line.x != 0.0 else INF, 1.0 / absf(line.y) if line.y != 0.0 else INF)
	var next := Vector2(
		(tile.x + 1 - from.x if step.x > 0 else from.x - tile.x) * stride.x if step.x != 0 else INF,
		(tile.y + 1 - from.y if step.y > 0 else from.y - tile.y) * stride.y if step.y != 0 else INF)
	while tile != last:
		var at := minf(next.x, next.y)
		if at > 1.0:
			break
		if absf(next.x - next.y) < 0.00001:
			if not digs(tile + Vector2i(step.x, 0), great) and not digs(tile + Vector2i(0, step.y), great):
				return at
			tile += step
			next += stride
		elif next.x < next.y:
			tile.x += step.x
			next.x += stride.x
		else:
			tile.y += step.y
			next.y += stride.y
		if not digs(tile, great):
			return at
	return 1.0


## The same, and it is dug: for good. The whole way at once, or step by step while something is under way. Returns what it opened.
func dig_tunnel(from: Vector2, to: Vector2, great := false) -> Array[Vector2i]:
	var opened: Array[Vector2i] = mole_line(from, to, great).tiles
	for tile in opened:
		if tile_at(tile) == TREE:
			break_loose(tile)
			continue
		set_tile(tile, FLOOR)
		tunnels[tile] = true
		fresh.append(tile)
	return opened


## Rubble lies on these tiles from now on: nobody gets through, and no mole either.
func bury(under: Array[Vector2i]) -> void:
	for tile in under:
		props[tile] = "roof_rubble%d" % ((tile.x * 7 + tile.y * 3) % 2)
		tunnels.erase(tile)
		set_tile(tile, TREE)
		fresh.append(tile)


## The long shelf falls as a whole.
func break_loose(tile: Vector2i) -> void:
	var todo: Array[Vector2i] = [tile]
	for at in todo:  # it grows while we walk along it
		if not loose.has(at) or tile_at(at) != TREE:
			continue
		for side: Vector2i in SIDES:
			if loose.get(at + side) == loose[at]:
				todo.append(at + side)
		loose.erase(at)
		props.erase(at)
		runs.erase(at)
		set_tile(at, FLOOR)
		fresh.append(at)


const HELPS := [3, -3, 6, -6, 9, -9, 12, -12]  # degrees, the nearest first

## Where a mole goes that wants to get to `to`. If the straight way is barred, and one a little beside it leads through the wall he stands
## behind, it takes that one. It opens nothing he does not stand behind, and changes nothing where the way is free.
func helped(from: Vector2, to: Vector2) -> Vector2:
	var line := mole_line(from, to)
	if not line.stopped:
		return to
	var shut := _hard_between(line.end, to)
	if shut.is_empty():
		return to
	for turn: int in HELPS:
		var other := mole_line(from, from + (to - from).rotated(deg_to_rad(turn)))
		if tile_at(tile_of(other.end)) == FLOOR and _is_open_between(other.end, to) and _hard_between(from, other.end).any(func(tile): return shut.any(func(wall): return wall.distance_squared_to(tile) <= 9)):
			return other.end
	return to


## Nothing between the two but ground and what lies about: whoever stands at one end is on the same side as the other.
func _is_open_between(from: Vector2, to: Vector2) -> bool:
	return not mole_line(from, to).stopped and _hard_between(from, to).is_empty()


func _hard_between(from: Vector2, to: Vector2) -> Array[Vector2i]:
	var found: Array[Vector2i] = []
	var many := ceili(from.distance_to(to) / TILE * 4.0)
	for i in many + 1:
		var tile := tile_of(from.lerp(to, float(i) / maxi(many, 1)))
		if tile_at(tile) == HARD and not shell.has(tile) and tile not in found:
			found.append(tile)
	return found


func break_post(index: int) -> void:
	if posts[index].whole:
		posts[index].whole = false
		props.erase(posts[index].tile)
		set_tile(posts[index].tile, FLOOR)
		fresh.append(posts[index].tile)


func _far_from(from: Vector2, to: Vector2, tile: Vector2i) -> float:
	return Geometry2D.get_closest_point_to_segment(middle(tile), from, to).distance_to(middle(tile))


## Does a mole get through here?
func digs(tile: Vector2i, great := false) -> bool:
	match tile_at(tile):
		FLOOR: return true
		HARD: return great or not shell.has(tile)
		TREE: return loose.has(tile) or posts.any(func(post): return post.whole and post.tile == tile)
	return false


# ---------------------------------------------------------------- questions

static func middle(tile: Vector2i) -> Vector2:
	return (Vector2(tile) + Vector2(0.5, 0.5)) * TILE


static func tile_of(pos: Vector2) -> Vector2i:
	return Vector2i((pos / TILE).floor())


func _put(tile: Vector2i, value: int) -> void:
	_lies.clear()
	_solid.clear()
	_cells.clear()
	tiles[tile.y * size.x + tile.x] = value


func inside(tile: Vector2i) -> bool:
	return tile.x >= 0 and tile.y >= 0 and tile.x < size.x and tile.y < size.y


func tile_at(tile: Vector2i) -> int:
	return tiles[tile.y * size.x + tile.x] if inside(tile) else WALL


func set_tile(tile: Vector2i, value: int) -> void:
	_put(tile, value)
	_soften(tile - Vector2i.ONE, tile + Vector2i(2, 2))
	paths.set_point_solid(tile, value != FLOOR)


func region_at(tile: Vector2i) -> String:
	return strata.regions[regions[tile.y * size.x + tile.x]] if inside(tile) else strata.regions[0]


## The landmark you are standing in, or -1 out in the wilds. They are round, but a fenced yard goes right into its corners.
func place_at(pos: Vector2) -> int:
	for index in places.size():
		if pos.distance_to(places[index].pos) < places[index].radius * TILE or (places[index].type == "ambush" and YARD.has_point(pos - places[index].pos)):
			return index
	return -1


## Marks what is close enough to see, for the map. Returns the tiles that are new.
func look_around(pos: Vector2, reach: int) -> Array[Vector2i]:
	var found: Array[Vector2i] = []
	for tile in _disc(tile_of(pos), reach):
		if inside(tile) and seen[tile.y * size.x + tile.x] == 0:
			seen[tile.y * size.x + tile.x] = 1
			found.append(tile)
	return found


func is_seen(tile: Vector2i) -> bool:
	return inside(tile) and seen[tile.y * size.x + tile.x] == 1


## How deep a point is inside a bank or a pond: above 0.5 is solid. `field` is `banks` or `ponds`.
func depth_at(field: PackedFloat32Array, pos: Vector2) -> float:
	var at := pos / TILE - Vector2(0.5, 0.5)
	var x := clampi(floori(at.x), 0, size.x - 2)
	var y := clampi(floori(at.y), 0, size.y - 2)
	var fx := clampf(at.x - x, 0.0, 1.0)
	var fy := clampf(at.y - y, 0.0, 1.0)
	var row := y * size.x + x
	return lerpf(lerpf(field[row], field[row + 1], fx), lerpf(field[row + size.x], field[row + size.x + 1], fx), fy)


## The smooth outlines: every tile gets a depth, softened by its neighbours and a little noise. The middle of an open
## tile always stays open, so a way found on the tiles can be walked.
func _soften(from: Vector2i, to: Vector2i) -> void:
	_cells.clear()
	for y in range(maxi(from.y, 0), mini(to.y, size.y)):
		for x in range(maxi(from.x, 0), mini(to.x, size.x)):
			var at := y * size.x + x
			var here := tiles[at]
			var bank := 0.0
			var pond := 0.0
			var alike := x > 0 and y > 0 and x < size.x - 1 and y < size.y - 1 and tiles[at - 1] == here and tiles[at + 1] == here
			for around: int in [at - size.x - 1, at - size.x, at - size.x + 1, at + size.x - 1, at + size.x, at + size.x + 1] if alike else []:
				alike = alike and tiles[around] == here
			if alike:  # most tiles: nothing to soften
				bank = 1.0 if here == WALL or here == HARD else 0.0
				pond = 1.0 if here == POOL else 0.0
			else:
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						var weight := (2.0 - absi(dx)) * (2.0 - absi(dy)) / 16.0
						var kind := tile_at(Vector2i(x + dx, y + dy))
						bank += weight if kind == WALL or kind == HARD else 0.0
						pond += weight if kind == POOL else 0.0
			var rough := _noise.get_noise_2d(x * 11.0, y * 11.0) * 0.35
			if straight or evening.grow(1).has_point(Vector2i(x, y)):  # nobody had softened anything yet: straight along the tiles
				banks[at] = 1.0 if here == WALL or here == HARD else 0.0
				ponds[at] = 1.0 if here == POOL else 0.0
				continue
			banks[at] = clampf(bank + rough, 0.62, 1.0) if here == WALL or here == HARD else clampf(bank + rough, 0.0, 0.2)
			ponds[at] = clampf(pond + rough, 0.62, 1.0) if here == POOL else clampf(pond + rough, 0.0, 0.2)


func _in_bank(pos: Vector2) -> bool:
	var at := pos / TILE - Vector2(0.5, 0.5)  # depth_at(), for both at once
	var x := clampi(floori(at.x), 0, size.x - 2)
	var y := clampi(floori(at.y), 0, size.y - 2)
	var fx := clampf(at.x - x, 0.0, 1.0)
	var fy := clampf(at.y - y, 0.0, 1.0)
	var row := y * size.x + x
	var sure := 0 if _cells.is_empty() else _cells[row]
	if sure == 0:
		sure = _cell(row)
	if sure != 3:
		return sure == 2
	var under := row + size.x
	var bank := lerpf(lerpf(banks[row], banks[row + 1], fx), lerpf(banks[under], banks[under + 1], fx), fy)
	var pond := lerpf(lerpf(ponds[row], ponds[row + 1], fx), lerpf(ponds[under], ponds[under + 1], fx), fy)
	if bank > 0.5 or pond > 0.5:
		return true
	return bank + pond > 0.5 and tile_at(tile_of(pos)) in [WALL, POOL, HARD]  # no slit to slip into where a pond meets a bank


## The 16 tiles that matter to a body with its upper left corner in this one: 1 all open, 2 banks or ponds among them but
## nothing else, 3 something that has to be looked at.
func _look_at(tile: Vector2i) -> int:
	if _lies.is_empty():
		_lies.resize(tiles.size())
	var lies := 1
	var bank := false
	var trunks := PackedVector2Array()
	var blocks := PackedVector2Array()
	for y in range(tile.y - 1, tile.y + 3):
		for x in range(tile.x - 1, tile.x + 3):
			var kind := tile_at(Vector2i(x, y))
			if kind == WALL or kind == POOL or kind == HARD:
				bank = true
			elif kind == TREE:
				trunks.append(middle(Vector2i(x, y)))
			elif kind != FLOOR:
				blocks.append(Vector2(x, y) * TILE)
			lies = maxi(lies, 1 if kind == FLOOR else 2 if kind == WALL or kind == POOL or kind == HARD else 3)
	var row := tile.y * size.x + tile.x
	if lies == 3:
		_solid[row] = [bank, trunks, blocks]
	_lies[row] = lies
	return lies


## Between the middles of four tiles, the first being this one: 1 nowhere in a bank, 2 everywhere, 3 it depends on where.
func _cell(row: int) -> int:
	if _cells.is_empty():
		_cells.resize(tiles.size())
	var most_bank := 0.0
	var most_pond := 0.0
	var least_bank := 1.0
	var least_pond := 1.0
	for at: int in [row, row + 1, row + size.x, row + size.x + 1]:
		most_bank = maxf(most_bank, banks[at])
		most_pond = maxf(most_pond, ponds[at])
		least_bank = minf(least_bank, banks[at])
		least_pond = minf(least_pond, ponds[at])
	_cells[row] = 1 if most_bank + most_pond < 0.499 else 2 if least_bank > 0.501 or least_pond > 0.501 else 3
	return _cells[row]


func blocked(pos: Vector2, radius: float) -> bool:
	var from := tile_of(pos - Vector2(radius, radius))
	var near_bank := true
	if radius <= TILE / 2.0 and from.x >= 0 and from.y >= 0 and from.x < size.x and from.y < size.y:
		var row := from.y * size.x + from.x
		var lies := 0 if _lies.is_empty() else _lies[row]
		if lies == 0:
			lies = _look_at(from)
		if lies == 1:
			return false
		if lies == 3:
			var solid: Array = _solid[row]
			near_bank = solid[0]
			var round := (radius + 16.0) * (radius + 16.0)
			for trunk: Vector2 in solid[1]:  # a trunk is round, so you can brush past it
				if pos.distance_squared_to(trunk) < round:
					return true
			for corner: Vector2 in solid[2]:
				if pos.distance_squared_to(pos.clamp(corner, corner + Vector2(TILE, TILE))) < radius * radius:
					return true
	else:
		near_bank = false
		var to := tile_of(pos + Vector2(radius, radius))
		for y in range(from.y - 1, to.y + 2):
			for x in range(from.x - 1, to.x + 2):
				var kind := tile_at(Vector2i(x, y))
				if kind == FLOOR:
					continue
				if kind == WALL or kind == POOL or kind == HARD:
					near_bank = true
				elif kind == TREE:
					if pos.distance_squared_to(middle(Vector2i(x, y))) < pow(radius + 16.0, 2.0):
						return true
				else:
					var corner := Vector2(x, y) * TILE
					if pos.distance_squared_to(pos.clamp(corner, corner + Vector2(TILE, TILE))) < radius * radius:
						return true
	if near_bank:
		var middle_at := pos / TILE - Vector2(0.5, 0.5)
		var room := Vector2(radius, radius) / TILE
		var cell := Vector2i((middle_at - room).floor())
		if cell == Vector2i((middle_at + room).floor()) and cell.x >= 0 and cell.y >= 0 and cell.x < size.x - 1 and cell.y < size.y - 1:
			var row := cell.y * size.x + cell.x  # all of the body between the same four tiles
			var sure := 0 if _cells.is_empty() else _cells[row]
			if sure == 0:
				sure = _cell(row)
			if sure != 3:
				return sure == 2
		if _in_bank(pos):
			return true
		for way: Vector2 in ROUND:
			if _in_bank(pos + way * radius):
				return true
	return false


## Moves a round body, sliding along banks, trunks and fences.
func slide(pos: Vector2, step: Vector2, radius: float) -> Vector2:
	var next := pos + step
	if step == Vector2.ZERO or not blocked(next, radius):
		return next
	var out := Vector2.ZERO  # points away from whatever is in the way
	for way: Vector2 in CLOCK:
		if blocked(next + way * radius * 0.9, 3.0):
			out -= way
	if out != Vector2.ZERO:
		out = out.normalized()
		var along := pos + step - out * minf(step.dot(out), 0.0) + out * 0.4
		if not blocked(along, radius):
			return along
		if blocked(pos, radius):  # caught inside something: work free
			return pos + out * 2.0
	if not blocked(pos + Vector2(step.x, 0), radius):
		return pos + Vector2(step.x, 0)
	return pos + Vector2(0, step.y) if not blocked(pos + Vector2(0, step.y), radius) else pos


## Can something at `from` see `to`? Ponds, fences and gates do not block sight. Trees and stones do, but not the ones
## either of them stands against: a body can be over the corner of a trunk's tile.
func in_sight(from: Vector2, to: Vector2) -> bool:
	return _crosses_only(from / TILE, to / TILE, true)


## Can a body of this width walk straight from `from` to `to`?
func clear_line(from: Vector2, to: Vector2, width: float) -> bool:
	var side := from.direction_to(to).orthogonal() * width
	return _crosses_only((from + side) / TILE, (to + side) / TILE, false) and _crosses_only((from - side) / TILE, (to - side) / TILE, false)


## Visits every tile the line crosses, so sight works the same in both directions.
func _crosses_only(from: Vector2, to: Vector2, sight: bool) -> bool:
	var tile := Vector2i(from.floor())
	var last := Vector2i(to.floor())
	var line := to - from
	var step := Vector2i(int(signf(line.x)), int(signf(line.y)))
	var stride := Vector2(1.0 / absf(line.x) if line.x != 0.0 else INF, 1.0 / absf(line.y) if line.y != 0.0 else INF)
	var next := Vector2(
		(tile.x + 1 - from.x if step.x > 0 else from.x - tile.x) * stride.x if step.x != 0 else INF,
		(tile.y + 1 - from.y if step.y > 0 else from.y - tile.y) * stride.y if step.y != 0 else INF)
	if not sight and not _lets_through(tile, sight):
		return false
	for i in absi(last.x - tile.x) + absi(last.y - tile.y):
		if next.x < next.y:
			tile.x += step.x
			next.x += stride.x
		else:
			tile.y += step.y
			next.y += stride.y
		if not (sight and tile == last) and not _lets_through(tile, sight):
			return false
	return true


func _lets_through(tile: Vector2i, sight: bool) -> bool:
	var kind := tile_at(tile)
	return kind == FLOOR or (sight and (kind == POOL or kind == FENCE or kind == SHUT))


## The open tile you stand on. Beside a round trunk you can be over the corner of its tile: then the nearest open one.
func footing(pos: Vector2) -> Vector2i:
	var tile := tile_of(pos)
	if tile_at(tile) == FLOOR:
		return tile
	var best := tile
	for side: Vector2i in SIDES:
		if tile_at(tile + side) == FLOOR and (best == tile or pos.distance_to(middle(tile + side)) < pos.distance_to(middle(best))):
			best = tile + side
	return best


## The next point to walk to on the way to `to`, or `from` if there is no way.
func next_step(from: Vector2, to: Vector2, radius: float) -> Vector2:
	if clear_line(from, to, radius):
		return to
	var route := paths.get_point_path(footing(from), footing(to), true)
	if route.size() < 2:  # already on the right tile, or there is no way
		return to if route.size() == 1 else from
	var best := route[1]
	for i in range(2, mini(route.size(), 9)):
		if not clear_line(from, route[i], radius):
			break
		best = route[i]
	return best
