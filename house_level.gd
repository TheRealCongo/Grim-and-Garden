extends "res://dungeon_level.gd"
## The ground of the two houses. A house grows room by room from its front door: each new room goes to a wall where it fits best, so that
## the plan stays as close as that of a real building. The spots are drawn here by hand and turned the way they fit; the rooms between
## them, their bays, the doors that join them and the furniture are the dice's. Walls are three tiles thick, or the view would draw them
## low (see _raw_height() there). Nothing lies over anything else: upstairs and the cellar are higher and lower land beside the hall.
## What the rules find in it stands in the lists below. The proof at the end is that of the cave: walk in, open what can be opened from
## where one is, again and again.

const RUN := 18  # steps from a rope to its door, no more: that is what three seconds are good for
## The rope and the bell of a staff door, by the name of the door: none is there twice, for the colour is all that tells them apart from afar.
const COLOURS := {"front": "red", "relay1": "blue", "relay2": "gold", "relay3": "green", "corridor": "plum", "staff1": "ivory", "wires": "turquoise", "pantry": "pink"}

var gates: Array[Dictionary] = []  # {tiles, spot, name, open, front, back}: `front` and `back` are tiles before and behind it
var plates: Array[Dictionary] = []  # {tile (its middle), spot, gate}, three tiles by three
var heaps: Array[Dictionary] = []  # {tile, spot}: where a heap of mulch comes back
var boards := {}  # tile -> number of the group it falls with: gives way under the heavy
var gone := {}  # tile -> true: here one of them gave way
var fall_to := Vector2i.ZERO  # and there one lands
var grates := {}  # tile -> true: steam comes up
var weights: Array[Dictionary] = []  # {tile, spot}: what opens the end; in Dampley Hall the night cords
var ropes: Array[Dictionary] = []  # {tile, wall (the way to the wall it hangs on), spot, gate, colour}
var hooks: Array[Dictionary] = []  # {tile, gate}: where the servant hangs
var mats: Array[Dictionary] = []  # {tile, wall, colour}: the three doors of the Bedroom, `long`: how many tiles its carpet runs. The rules may set `rings`, `lit` and `open`
var pans: Array[Rect2i] = []  # yours and his ...
var vents: Array[Vector2i] = []  # ... the steam comes up through these in yours ...
var scale := {}  # ... and the post they hang on: {foot, across (the way from your pan to his)}
var bed := {}  # {area, head: the way to its wall, meet: where the three carpets do}
var carpet := {}  # tile -> true ...
var runners: Array[Rect2i] = []  # ... laid in these strips, two tiles across
var spills: Array[Dictionary] = []  # {id, tile}: lies flat on the floor and is in nobody's way
var stairs: Array[Dictionary] = []  # {area, down}: from one floor to the next, `down` is the way down
var hot := {}  # tile out of `vents` -> true while steam comes up there: for the rules to set
var fronts: Array[Dictionary] = []  # {id, tile, wall}: what hangs on the walls
var way_out := {}  # {tile, wall, pos, open}: the door in the last room, nailed up until the big one is dead
var rooms: Array[Dictionary] = []  # {area, way: a passage?, gate: its number or -1, floor, home: rooms without a wall between them share one, zone, level, ground, more: whether further doors may go in}
var heights := PackedFloat32Array()  # in floors, for every tile; see height_at()
var ramps := {}  # tile of a flight of stairs -> [height where it begins, how much it rises over one tile, the way up]
var rails := {}  # tile of a railing -> true
var passages := {}  # tile -> the gate it belongs to
var jambs := {}  # wall beside and over a door, two tiles each way -> [its gate, whether that is the end in front of it]
var behind_ropes := {}  # wall a rope hangs on, a tile more each way -> [the tile in front of it, the way to the wall]
var _floor := ""  # which one is being drawn: its walls have a paint of their own, "" is the first
var _origin := Vector2i.ZERO  # where the pencil is, ...
var _turn := 0  # ... and which of eight ways it holds the paper
var _entry: Array = [Vector2i(1, 0), Vector2i(0, 1)]
var _zone := 0  # what one can walk between without a door that has to be opened
var _zones := 0
var _home := 0  # the one being drawn, ...
var _last_home := 0  # ... and the highest number given away
var _level := 0.0
var _kept: Array[Vector2i] = []  # before these no wall may be broken open
var _joined := {}  # pairs of homes with a way between them
var _floors := {}  # tile -> its floor, see floor_near()
var _sights := {}  # rooms he is in -> what seen_from() says, until a door opens or shuts
var _latest := {}  # the first room of what was put in last
var _dice: RandomNumberGenerator


func _init() -> void:
	straight = true
	WIDE = 68


func towards_us() -> Array:
	return _entry


## Whether what hangs on a wall on this side of a room is seen from where the view stands at first.
func is_seen_at_once(wall: Vector2i) -> bool:
	return towards_us().reduce(func(sum, way): return sum - way.x * wall.x - way.y * wall.y, 0) > 0


func grounds() -> Array:
	return ["litter", "bunks", "grave", "bunks", "bunks"] if kind == "weigh_house" else ["ward", "bunks", "cutlery", "ward", "ward"]


func _dig_once(rng: RandomNumberGenerator) -> String:
	_clear(Vector2i(WIDE, WIDE))
	for list: Array in [gates, plates, heaps, weights, ropes, hooks, mats, pans, fronts, rooms, vents, runners, stairs, spills, _kept]:
		list.clear()
	for list: Dictionary in [boards, gone, grates, carpet, scale, bed, hot, passages, jambs, behind_ropes, ramps, rails, way_out, _joined, _sights, _floors]:
		list.clear()
	heights.resize(size.x * size.y)
	heights.fill(0.0)
	_dice = rng
	_noise.seed = rng.randi()
	_floor = ""
	_level = 0.0
	_zone = 0
	_zones = 0
	_home = 0
	_last_home = 0
	var fault := _plan_weigh_house() if kind == "weigh_house" else _plan_dampley_hall()
	if fault == "":
		fault = _prove_house()
	if fault == "":
		way_out = _find_way_out()
		for on_wall: Dictionary in mats + ([way_out] if not way_out.is_empty() else []):
			_keep_high(on_wall.tile, on_wall.wall)
	return fault


## What hangs here needs its wall, whatever lies behind it: two tiles more each way.
func _keep_high(tile: Vector2i, wall: Vector2i) -> void:
	for i in range(-2, 3):
		var at := tile + wall + Vector2i(wall.y, wall.x) * i
		if tile_at(at) == WALL and not jambs.has(at):
			behind_ropes[at] = [tile, wall]


## A piece of wall in the last room, on the side of whoever fights there: five tiles of it whole, two tiles thick, with nothing hanging on it
## and nothing standing before it. Rather a wall that stands behind the room as long as nobody turns the view, and near its middle. It takes
## no dice: a seed digs the same house as ever.
func _find_way_out() -> Dictionary:
	var room: Rect2i = spots.filter(func(spot): return spot.role == "last")[0].room
	if not pans.is_empty():
		room = room.intersection(pans[0].grow(1))
	var best := {}
	var least := INF
	for tile: Vector2i in _edge_of(room):
		var wall := _wall_beside(tile)
		var along := Vector2i(wall.y, wall.x)
		if wall == Vector2i.ZERO or not range(-1, 2).all(func(i): return tile_at(tile + along * i) == FLOOR and tile_at(tile + along * i - wall) == FLOOR and tile_at(tile + along * i + wall * 2) == WALL):
			continue
		if range(-2, 3).any(func(i): return jambs.has(tile + along * i + wall)):
			continue
		if (fronts + ropes + mats).any(func(one): return one.wall == wall and one.tile.distance_squared_to(tile) < 9):
			continue
		var worth := Vector2(tile).distance_to(Vector2(room.get_center())) + (100.0 if wall.x + wall.y > 0 else 0.0)
		if range(-2, 3).any(func(i): return tile_at(tile + along * i + wall * 4) != WALL or tile_at(tile + along * i + wall * 5) != WALL):
			worth += 50.0  # with a room right behind it the view cuts it off low
		if worth < least:
			least = worth
			best = {"tile": tile, "wall": wall, "pos": middle(tile) + Vector2(wall) * 16.0, "open": false}
	return best


## How high the floor lies here, in floors.
func height_at(pos: Vector2) -> float:
	var tile := tile_of(pos)
	if not inside(tile) or heights.is_empty():
		return 0.0
	var ramp = ramps.get(tile)
	if ramp == null:
		return heights[_row(tile)]
	return ramp[0] + ramp[1] * clampf((pos - middle(tile)).dot(Vector2(ramp[2])) / TILE + 0.5, 0.0, 1.0)


## Which floor or wing one is on.
func floor_at(tile: Vector2i) -> String:
	for room in rooms:
		if room.area.has_point(tile):
			return room.floor
	return ""


## The same for a tile in no room at all, in a doorway or behind a wall: that of the nearest room.
func floor_near(tile: Vector2i) -> String:
	if _floors.has(tile):
		return _floors[tile]
	var nearest := 1000000
	var found := ""
	for room in rooms:
		var far: int = (tile.clamp(room.area.position, room.area.end - Vector2i.ONE) - tile).length_squared()
		if far < nearest:
			nearest = far
			found = room.floor
	_floors[tile] = found
	return found


# ---------------------------------------------------------------- one room at a time

## The numbers of the rooms one sees from here: this one, and every other one to which the way is open. What is open never looks shut, so
## the light ends nowhere but at a wall or at a door that is.
func seen_from(at: Vector2i) -> Array:
	var from := []
	for i in rooms.size():
		if rooms[i].area.has_point(at) and _is_way_open(i):
			from.append(i)
	if from.is_empty():  # in a doorway that is shut: the room beside it
		for i in rooms.size():
			if not rooms[i].way and rooms[i].area.grow(1).has_point(at):
				from.append(i)
	if not _sights.has(from):
		var all := from.duplicate()
		for i: int in all:  # it grows while we walk along it
			if _is_way_open(i):
				for k in rooms.size():
					if k not in all and _touch(i, k):
						all.append(k)
		all.sort()
		_sights[from] = all
	return _sights[from]


func _is_way_open(i: int) -> bool:
	return rooms[i].gate < 0 or gates[rooms[i].gate].open


func _touch(a: int, b: int) -> bool:
	var both: Rect2i = rooms[a].area.grow(1).intersection(rooms[b].area)
	return both.get_area() > 1


## The tiles of these rooms. A doorway that is shut is a piece of wall with a door on it.
func light_up(some: Array) -> PackedByteArray:
	var lit := PackedByteArray()
	lit.resize(tiles.size())
	for i: int in some:
		var room := rooms[i]
		if _is_way_open(i):
			for tile in _tiles_of(room.area):
				lit[_row(tile)] = 1
	return lit


func look_around(pos: Vector2, reach: int) -> Array[Vector2i]:
	var found: Array[Vector2i] = []
	var lit := light_up(seen_from(tile_of(pos)))
	for tile in super(pos, reach):
		if [Vector2i.ZERO, Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)].any(func(side): return inside(tile + side) and lit[_row(tile + side)] == 1):
			found.append(tile)
		else:
			seen[_row(tile)] = 0
	return found


# ---------------------------------------------------------------- the pencil: a piece is drawn as if one came into it from the left

func _way(x: int, y: int) -> Vector2i:
	var to := Vector2i(x, -y if _turn > 3 else y)
	for i in _turn % 4:
		to = Vector2i(-to.y, to.x)
	return to


func _at(x: int, y: int) -> Vector2i:
	return _origin + _way(x, y)


func _area(x: int, y: int, wide: int, high: int) -> Rect2i:
	var a := _at(x, y)
	var b := _at(x + wide - 1, y + high - 1)
	return Rect2i(mini(a.x, b.x), mini(a.y, b.y), absi(a.x - b.x) + 1, absi(a.y - b.y) + 1)


static func _tiles_of(area: Rect2i) -> Array[Vector2i]:
	var list: Array[Vector2i] = []
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			list.append(Vector2i(x, y))
	return list


## Open floor. `ground` is a number in the regions of this house.
func _cut(x: int, y: int, wide: int, high: int, ground: int) -> Rect2i:
	return _cut_out(_area(x, y, wide, high), ground)


func _cut_out(area: Rect2i, ground: int) -> Rect2i:
	for tile in _tiles_of(area):
		_lay(tile, FLOOR)
		regions[_row(tile)] = ground
		heights[_row(tile)] = _level
	rooms.append({"area": area, "way": false, "gate": -1, "floor": _floor, "home": _home, "zone": _zone, "level": _level, "ground": ground, "more": true})
	return area


## A way through a wall with nothing shut in it. Between two floors it is a flight of stairs.
func _passage(area: Rect2i, along: Vector2i, from: Dictionary, to: Dictionary) -> void:
	_cut_out(area, from.ground if from.level < to.level else to.ground)
	var way: Dictionary = rooms[-1]
	way.way = true
	way.floor = from.floor
	way.zone = from.zone
	way.level = from.level
	_joined[_pair(from, to)] = true
	for tile in _tiles_of(area):
		heights[_row(tile)] = from.level
	if from.level != to.level:
		if maxi(area.size.x, area.size.y) > 5 and maxi(area.size.x * absi(along.x), area.size.y * absi(along.y)) > 5:  # four steps are enough, at the far end
			var far := area.size * along.abs() - along.abs() * 4
			area = Rect2i(area.position + (far if along.x + along.y > 0 else Vector2i.ZERO), area.size - far)
		_flight(area, along if to.level > from.level else -along, minf(from.level, to.level), absf(from.level - to.level))


func _pair(a: Dictionary, b: Dictionary) -> Vector2i:
	return Vector2i(mini(a.home, b.home), maxi(a.home, b.home))


func _flight(area: Rect2i, up: Vector2i, low: float, rises: float) -> void:
	var long: int = area.size.x if up.x != 0 else area.size.y
	stairs.append({"area": area, "down": -up})
	for tile in _tiles_of(area):
		var steps: int = (tile.x - area.position.x if up.x > 0 else area.end.x - 1 - tile.x) if up.x != 0 else (tile.y - area.position.y if up.y > 0 else area.end.y - 1 - tile.y)
		ramps[tile] = [low + rises * steps / long, rises / long, up]
		heights[_row(tile)] = low + rises * (steps + 0.5) / long


# ---------------------------------------------------------------- the builder

const APART := 3  # tiles of wall between two rooms

## Whether these rooms can stand here, all but the wall they share with `beside`.
func _is_free(area: Rect2i, home := -1, apart := APART) -> bool:
	if area.position.x < MARGIN or area.position.y < MARGIN or area.end.x > WIDE - MARGIN or area.end.y > WIDE - MARGIN:
		return false
	var wide := area.grow(apart)
	for room in rooms:
		if room.home != home and wide.intersects(room.area):
			return false
	return true


## Puts a piece where it fits best: {takes: its rooms, drawn from the way in at (0, 0), draw: what does it, across: how wide that way is,
## deep}. `from`: which rooms may lead there. `how`: {floor, level, gate: the name of what is shut in the way, spot, colour: a staff door}.
## Returns the first of its rooms, {} if there is no place.
func _add(piece: Dictionary, from: Callable, how := {}) -> Dictionary:
	var across: int = 3 if how.has("colour") and not piece.has("deep") and piece.get("across", 3) > 3 else piece.get("across", 3)
	var deep: int = piece.get("deep", 3)
	var whole := rooms[0].area as Rect2i
	for room in rooms:
		whole = whole.merge(room.area)
	var best := INF
	var place := []
	for room in rooms:
		if room.way or not room.more or not from.call(room):
			continue
		var area: Rect2i = room.area
		for turn in 8:
			_turn = turn
			var out := _way(1, 0)
			var along := _way(0, 1)
			var corner := area.position
			if out.x > 0 or along.x < 0:
				corner.x = area.end.x - 1
			if out.y > 0 or along.y < 0:
				corner.y = area.end.y - 1
			var long: int = area.size.x if along.x != 0 else area.size.y
			for i in range(2, long - across + 1):
				if _dice.randf() < 0.45:
					continue
				_origin = corner + along * i + out
				var cost := _dice.randf() * 14.0
				if not _is_all_wall(across) or _is_kept(across):
					continue
				if not _is_free(_area(0, -1, deep, across), room.home, 2):
					continue
				var fits := true
				var after := whole
				for take: Rect2i in piece.takes:
					var stands := _area(take.position.x, take.position.y, take.size.x, take.size.y)
					if not _is_free(stands):
						fits = false
						break
					after = after.merge(stands)
					var near := stands.grow(APART + 1)
					for other in rooms:  # wall to wall, or better still where there can be a door in that wall
						if near.intersects(other.area):
							cost -= 24.0 if piece.has("plain") and not how.has("gate") and other.home != room.home and _could_join(stands, other, room.zone, how.get("level", room.level)) else 4.0
				if not fits:
					continue
				cost += (after.get_area() - whole.get_area()) / 14.0
				if gates.is_empty():  # the hall: there has to be room on all its sides
					cost += (Vector2(after.get_center()) - Vector2(size) / 2.0).length() * 3.0
				if cost < best:
					best = cost
					place = [_origin, turn, room]
	if place.is_empty():
		return {}
	_origin = place[0]
	_turn = place[1]
	var parent: Dictionary = place[2]
	_floor = how.get("floor", parent.floor)
	_level = how.get("level", parent.level)
	_last_home += 1
	_home = _last_home
	var way := _area(0, -1, deep, across)
	var to := {"home": _home, "level": _level, "ground": piece.ground, "floor": _floor, "zone": parent.zone}
	if how.has("gate"):
		_zones += 1
		_zone = _zones
		_gate(how.gate, how.get("spot", spots.size()), 0, -1, across, deep, Vector2i(1, 0), piece.ground)
		_joined[_pair(parent, to)] = true
		if how.has("colour"):
			gates[-1].colour = COLOURS[how.gate]
	else:
		_zone = parent.zone
		_passage(way, _way(1, 0), parent, to)
	var first := rooms.size()
	piece.draw.call()
	return rooms[first]


## [what it is called, what draws one, where it may lead off, how]: some of these come in another shape every time.
func _try(piece: Array) -> bool:
	for i in 6:
		if i in [2, 4]:  # no wall is free for it: one more room, and it may lead off that
			_add(_room(Vector2i(6, 9), Vector2i(6, 8), 1), piece[2])
		_latest = _add(piece[1].call(), piece[2], piece[3])
		if not _latest.is_empty():
			return true
	return false


func _could_join(stands: Rect2i, other: Dictionary, zone: int, on: float) -> bool:
	if other.way or not other.more or other.zone != zone or absf(other.level - on) > 1.0:
		return false
	var low: Vector2i = stands.position.max(other.area.position)
	var both: Vector2i = stands.end.min(other.area.end) - low
	return mini(both.x, both.y) == -APART and maxi(both.x, both.y) >= 5


## The wall beside a doorway: nothing may be cut into it yet.
func _is_all_wall(across: int) -> bool:
	var at := _at(0, -3)
	var along := _way(0, 1)
	for y in across + 5:
		if tile_at(at) != WALL:
			return false
		at += along
	return true


func _is_kept(across: int) -> bool:
	var before := _area(-1, -1, 1, across).grow(1)
	for tile in _kept:
		if before.has_point(tile):
			return true
	return false


## A room as rooms are: a rectangle, entered anywhere along its side. Bays make other shapes of it later.
func _room(wide: Vector2i, high: Vector2i, ground: int) -> Dictionary:
	var takes := Vector2i(_dice.randi_range(wide.x, wide.y), _dice.randi_range(high.x, high.y))
	var across := mini([3, 3, 5, 6, 7][_dice.randi() % 5], takes.y - 2)  # a doorway, or one room opens into the next
	var area := Rect2i(Vector2i(3, -_dice.randi_range(2, takes.y - across)), takes)
	return {"takes": [area], "plain": true, "across": across, "ground": ground, "draw": func(): _cut(area.position.x, area.position.y, area.size.x, area.size.y, ground)}


## Makes an L, a T or a niche of a room.
func _grow_bay(room: Dictionary) -> void:
	for i in 8:
		var area: Rect2i = room.area
		var side: Vector2i = SIDES[_dice.randi() % 4]
		var long: int = area.size.y if side.x != 0 else area.size.x
		var wide := _dice.randi_range(4, maxi(4, long - 1))
		var deep := _dice.randi_range(2, 5)
		var at := _dice.randi_range(0, maxi(0, long - wide))
		var bay := Rect2i(area.position + Vector2i(at, area.size.y if side.y > 0 else -deep), Vector2i(wide, deep))
		if side.x != 0:
			bay = Rect2i(area.position + Vector2i(area.size.x if side.x > 0 else -deep, at), Vector2i(deep, wide))
		if not _is_free(bay, room.home):
			continue
		if rooms.any(func(other): return other.home == room.home and other != room and other.area.grow(APART).intersects(bay)):
			continue
		if rooms.any(func(other): return other.way and other.area.grow(2).intersects(bay)) or _kept.any(func(tile): return bay.grow(2).has_point(tile)):
			continue
		_take_up(room)
		_cut_out(bay, room.ground)
		return


func _take_up(room: Dictionary) -> void:
	_floor = room.floor
	_level = room.level
	_zone = room.zone
	_home = room.home


## What is drawn next lies behind a door of its own.
func _behind_a_door() -> void:
	_last_home += 1
	_home = _last_home
	_zones += 1
	_zone = _zones


## Doors between rooms that lie side by side: a house goes round in rings.
func _join_rooms_of_house(chance: float) -> void:
	for a in rooms.size():
		for b in range(a + 1, rooms.size()):
			var one := rooms[a]
			var two := rooms[b]
			if one.way or two.way or not one.more or not two.more or one.home == two.home or one.zone != two.zone or absf(one.level - two.level) > 1.0 or _joined.has(_pair(one, two)):
				continue
			for along: Vector2i in SIDES:
				var from: Rect2i = one.area
				var to: Rect2i = two.area
				var gap: int = to.position.x - from.end.x if along.x > 0 else from.position.x - to.end.x if along.x < 0 else to.position.y - from.end.y if along.y > 0 else from.position.y - to.end.y
				if gap < APART or gap > (6 if one.level != two.level else 8):
					continue
				var low: int = maxi(from.position.y, to.position.y) if along.x != 0 else maxi(from.position.x, to.position.x)
				var high: int = mini(from.end.y, to.end.y) if along.x != 0 else mini(from.end.x, to.end.x)
				if high - low < 5 or _dice.randf() > chance:
					continue
				_turn = SIDES.find(along)
				for turn in 4:
					_turn = turn
					if _way(1, 0) == along:
						break
				var across := 3 if one.level != two.level else _dice.randi_range(3, clampi(high - low - 2, 3, 7))
				var at := _dice.randi_range(low + 1, high - 1 - across)
				_origin = Vector2i(from.end.x if along.x > 0 else from.position.x - 1, at) if along.x != 0 else Vector2i(at, from.end.y if along.y > 0 else from.position.y - 1)
				if _way(0, 1).x + _way(0, 1).y > 0:
					_origin += _way(0, 1)
				else:
					_origin -= _way(0, 1) * (across - 2)
				var way := _area(0, -1, gap, across)
				if rooms.any(func(other): return other != one and other != two and way.grow(2).intersects(other.area)) or _is_kept(across):
					continue
				_origin += along * (gap + 1)
				if _is_kept(across):
					continue
				if _tiles_of(way.grow(1)).any(func(tile): return not from.has_point(tile) and not to.has_point(tile) and tile_at(tile) != WALL):
					continue
				_level = one.level
				_passage(way, along, one, two)
				break


## Corridors, straight or round one corner, between rooms that are a long walk apart: then there is always another way back.
func _lay_corridors(many: int) -> void:
	var ends := range(rooms.size()).filter(func(i): return not rooms[i].way and rooms[i].more)
	var pairs: Array = []
	for a: int in ends:
		for b: int in ends:
			if a < b and rooms[a].home != rooms[b].home and rooms[a].zone == rooms[b].zone and absf(rooms[a].level - rooms[b].level) <= 1.0:
				pairs.append([a, b])
	for pair: Array in _shuffled(pairs, _dice):
		if many == 0:
			return
		var one := rooms[pair[0]]
		var two := rooms[pair[1]]
		var far := -1
		for i in 60:
			var out: Vector2i = SIDES[_dice.randi() % 4]
			var back: Vector2i = SIDES[_dice.randi() % 4]
			if out == back:
				continue
			var from := _before(one.area, out)
			var to := _before(two.area, back)
			if out == -back:  # one after the other
				if out.x != 0:
					to.y = from.y
				else:
					to.x = from.x
				if not two.area.grow_individual(-1, -1, -1, -1).has_point(to - back * 2):
					continue
			var corner := Vector2i(to.x, from.y) if out.x != 0 else Vector2i(from.x, to.y)
			var first: int = (corner - from).x * out.x + (corner - from).y * out.y
			var second: int = (corner - to).x * back.x + (corner - to).y * back.y
			if first < 2 or second < (4 if out != -back else 0) or first + second > 28:
				continue
			var turns := out != -back
			var legs := [_leg(from, corner + (out if turns else Vector2i.ZERO), out)]
			if turns:
				legs.append(_leg(to, corner - back * 2, back))
			if _kept.any(func(tile): return maxi(absi(tile.x - from.x + out.x), absi(tile.y - from.y + out.y)) < 3 or maxi(absi(tile.x - to.x + back.x), absi(tile.y - to.y + back.y)) < 3):
				continue
			if legs.any(func(leg): return not Rect2i(MARGIN, MARGIN, WIDE - MARGIN * 2, WIDE - MARGIN * 2).encloses(leg) or rooms.any(func(other): return other.home != one.home and other.home != two.home and leg.grow(2).intersects(other.area))):
				continue
			var ours: Array = legs.map(func(leg): return _tiles_of(leg)).reduce(func(sum, more): return sum + more)
			if ours.any(func(tile): return tile_at(tile) != WALL) or legs.any(func(leg): return _touches_more(leg, from - out, to - back, [one.area, two.area])):
				continue
			if far < 0:
				far = _steps(one.area.get_center() if tile_at(one.area.get_center()) == FLOOR else from - out)[_row(to - back)]
			if far < 18:
				break
			_level = one.level
			if turns:  # flat as far as the corner, and stairs from there if the other one lies higher or lower
				_passage(legs[0], out, one, one.merged({"home": two.home}, true))
				_level = two.level
				_passage(legs[1], back, two, one)
			else:
				_passage(legs[0], out, one, two)
			many -= 1
			break


## A tile right outside a wall of this room, not near its corners.
func _before(area: Rect2i, out: Vector2i) -> Vector2i:
	var at := Vector2i(_dice.randi_range(area.position.x + 2, maxi(area.position.x + 2, area.end.x - 3)), _dice.randi_range(area.position.y + 2, maxi(area.position.y + 2, area.end.y - 3)))
	if out.x != 0:
		at.x = area.end.x if out.x > 0 else area.position.x - 1
	else:
		at.y = area.end.y if out.y > 0 else area.position.y - 1
	return at


## Three tiles wide, from this tile to that one.
static func _leg(from: Vector2i, to: Vector2i, out: Vector2i) -> Rect2i:
	var side := Vector2i(absi(out.y), absi(out.x))
	var least := from.min(to) - side
	return Rect2i(least, from.max(to) + side - least + Vector2i.ONE)


## Whether a corridor runs along one of its rooms, or into it at another place than its ends.
func _touches_more(leg: Rect2i, a: Vector2i, b: Vector2i, both: Array) -> bool:
	for tile in _tiles_of(leg.grow(1)):
		if leg.has_point(tile) or tile_at(tile) == WALL:
			continue
		if mini((tile - a).abs().x + (tile - a).abs().y, (tile - b).abs().x + (tile - b).abs().y) > 2:
			return true
	return both.any(func(area): return leg.intersects(area))


## A gallery three tiles deep along the far side of a hall, and the great stairs that lead up to it. (x, y) is its first tile, and it lies
## beyond the hall as seen from the way in: `out` is the way there.
func _gallery(x: int, y: int, wide: int, ground: int) -> void:
	var hall_level := _level
	var at := _dice.randi_range(2, wide - 7)  # where the stairs are
	_cut(x, y, wide, 1, ground)
	rooms[-1].more = false
	for i in wide:
		var tile := _at(x + i, y)
		heights[_row(tile)] = hall_level + 1.0
		if i < at + 1 or i > at + 3:
			_rail(tile)
	_level = hall_level + 1.0
	_cut(x, y + 1, wide, 3, ground)
	_level = hall_level
	_flight(_area(x + at + 1, y - 4, 3, 4), _way(0, 1), hall_level, 1.0)
	for k in range(1, 5):
		_rail(_at(x + at, y - k))
		_rail(_at(x + at + 4, y - k))


## The same, with the gallery at the far end of the way in instead of beside it.
func _gallery_across(x: int, y: int, wide: int, ground: int) -> void:
	_turn = {0: 5, 1: 6, 2: 7, 3: 4, 4: 3, 5: 0, 6: 1, 7: 2}[_turn]
	_gallery(y, x, wide, ground)


func _rail(tile: Vector2i) -> void:
	_lay(tile, FENCE)
	props[tile] = "nothing"
	rails[tile] = true


# ---------------------------------------------------------------- what is in it

func _spot(called: String, room: Rect2i, role: String, wing: int, at := Vector2i.ZERO) -> int:
	spots.append({"name": called, "pos": at if at != Vector2i.ZERO else room.get_center(), "room": room, "wing": wing, "role": role, "inward": _way(1, 0)})
	return spots.size() - 1


## A way through a wall, with something shut in it. (x, y) is its first tile, `along` the way one goes through; it is `deep` tiles long.
func _gate(called: String, spot: int, x: int, y: int, across: int, deep: int, along: Vector2i, ground: int) -> int:
	var side := Vector2i(absi(along.y), absi(along.x))
	var takes := side * across + along.abs() * deep
	_cut(x, y, takes.x, takes.y, ground)
	for tile in _tiles_of(rooms[-1].area):
		_kept.append(tile)
	var tiles_in: Array[Vector2i] = []
	for far: int in [deep / 2] + range(deep).filter(func(row): return row != deep / 2):  # the middle first; all of it is shut, for it is drawn at either end
		for i in across:
			var tile := Vector2i(x, y) + side * i + along.abs() * far
			tiles_in.append(_at(tile.x, tile.y))
			_lay(tiles_in[-1], SHUT)
	var middle_of := Vector2i(x, y) + side * (across / 2) + along.abs() * (deep / 2)
	var first := deep / 2 + 1  # from the middle to the tile before the first one ...
	var last := deep - deep / 2  # ... and to the one after the last
	var forth := along.x + along.y > 0
	var before := middle_of - along * (first if forth else last)
	var behind := middle_of + along * (last if forth else first)
	for tile in _tiles_of(rooms[-1].area):
		passages[tile] = gates.size()
	for i in range(-2, across + 2):
		for end: int in [0, deep - 1]:
			var beside := Vector2i(x, y) + side * i + along.abs() * end
			jambs[_at(beside.x, beside.y)] = [gates.size(), (end == 0) == forth]
	rooms[-1].way = true
	rooms[-1].gate = gates.size()
	rooms[-1].home = -1 - gates.size()  # the doorway is neither here nor there
	gates.append({"tiles": tiles_in, "spot": spot, "name": called, "open": false, "front": _at(before.x, before.y), "back": _at(behind.x, behind.y), "along": _way(along.x, along.y), "deep": deep, "wide": across})
	return gates.size() - 1


## For the rules: opens or shuts it. Whoever calls this tells the view.
func open_gate(index: int, open: bool) -> void:
	var gate := gates[index]
	if gate.open == open:
		return
	gate.open = open
	_sights.clear()
	for tile: Vector2i in gate.tiles:
		set_tile(tile, FLOOR if open else SHUT)
		fresh.append(tile)


func _set_down(prop: String, x: int, y: int) -> void:
	var tile := _at(x, y)
	if tile_at(tile) == FLOOR:
		_lay(tile, TREE)
		props[tile] = prop


## Three tiles long, with its back to a wall and its front to `face`. (x, y) is its middle.
func _set_long(prop: String, x: int, y: int, face: Vector2i) -> void:
	var along := Vector2i(face.y, face.x).abs()
	var takes := [_at(x, y), _at(x - along.x, y - along.y), _at(x + along.x, y + along.y)]
	if not takes.all(func(tile): return tile_at(tile) == FLOOR):
		return
	for tile: Vector2i in takes:
		_lay(tile, TREE)
		props[tile] = "nothing"
	props[takes[0]] = prop
	faces[takes[0]] = _way(face.x, face.y)


func _hang(id: String, x: int, y: int, wall: Vector2i) -> void:
	fronts.append({"id": id, "tile": _at(x, y), "wall": _way(wall.x, wall.y)})


## On the wall beside this tile, if three tiles of it are whole and nothing else hangs there.
func _hang_beside(id: String, tile: Vector2i, wide := 1) -> bool:
	for side in SIDES:
		if range(-wide, wide + 1).all(func(i): return tile_at(tile + side + Vector2i(side.y, side.x) * i) == WALL):
			if (fronts + ropes).any(func(one): return one.wall == side and Vector2(one.tile).distance_to(tile) < 3.0):
				continue
			fronts.append({"id": id, "tile": tile, "wall": side})
			return true
	return false


## These, one after the other, on the walls of a room.
func _furnish(ids: Array, area: Rect2i) -> void:
	var edge := _shuffled(_edge_of(area), _dice)
	for id: String in ids:
		while not edge.is_empty():
			var tile: Vector2i = edge.pop_back()
			if tile_at(tile) == FLOOR and not jambs.has(tile) and _hang_beside(id, tile):
				break


## The tiles of a room that lie along its walls, but for its corners.
func _edge_of(area: Rect2i) -> Array:
	var edge := []
	for x in range(area.position.x + 1, area.end.x - 1):
		edge.append_array([Vector2i(x, area.position.y), Vector2i(x, area.end.y - 1)])
	for y in range(area.position.y + 1, area.end.y - 1):
		edge.append_array([Vector2i(area.position.x, y), Vector2i(area.end.x - 1, y)])
	return edge


## The side on which the wall behind this tile is whole, five tiles of it. ZERO if there is none.
func _wall_beside(tile: Vector2i, half := 2) -> Vector2i:
	for side: Vector2i in SIDES:
		if range(-half, half + 1).all(func(i): return tile_at(tile + side + Vector2i(side.y, side.x) * i) == WALL):
			return side
	return Vector2i.ZERO


## Whether something may stand here: not before a rope, on a plate, on rotten boards or on the stairs.
func _is_clear(tile: Vector2i) -> bool:
	if tile_at(tile) != FLOOR or boards.has(tile) or ramps.has(tile) or carpet.has(tile) or grates.has(tile):
		return false
	for list: Array in [ropes, hooks, plates, heaps, weights]:
		for thing: Dictionary in list:
			var off: Vector2i = (thing.tile - tile).abs()
			if maxi(off.x, off.y) < 3:
				return false
	return true


## Long things with their backs to the walls of a room.
func _line_up(ids: Array, area: Rect2i, many: int) -> void:
	for tile: Vector2i in _shuffled(_edge_of(area), _dice):
		if many == 0:
			return
		var side := _wall_beside(tile, 3)
		var along := Vector2i(absi(side.y), absi(side.x))
		if side == Vector2i.ZERO or range(-2, 3).any(func(i): return not _is_clear(tile + along * i)):
			continue
		_set_long_at(ids[_dice.randi() % ids.size()], tile, -side)
		many -= 1


func _set_long_at(prop: String, tile: Vector2i, face: Vector2i) -> void:
	var along := Vector2i(absi(face.y), absi(face.x))
	for i in range(-1, 2):
		if not _is_clear(tile + along * i):
			return
	for i in range(-1, 2):
		_lay(tile + along * i, TREE)
		props[tile + along * i] = prop if i == 0 else "nothing"
	faces[tile] = face


func _lay_runner(x: int, y: int, wide: int, high: int) -> void:
	runners.append(_area(x, y, wide, high))
	for tile in _tiles_of(runners[-1]):
		carpet[tile] = true


func _come_in(x: int, y: int) -> void:
	start = middle(_at(x + 1, y))
	door = middle(_at(x, y)) - Vector2(_way(1, 0)) * 16.0
	_entry = [_way(1, 0), _way(0, 1)]


## The first room lies near the edge of the paper.
func _begin() -> void:
	_turn = _dice.randi() % 8
	var edge := MARGIN + _dice.randi_range(0, 8)
	var along := _way(0, 1)
	var from := Vector2i(edge if _way(1, 0).x > 0 else WIDE - 1 - edge, 0) if _way(1, 0).x != 0 else Vector2i(0, edge if _way(1, 0).y > 0 else WIDE - 1 - edge)
	_origin = from - _way(3, 0) + along.abs() * _dice.randi_range(18, WIDE - 19)


# ---------------------------------------------------------------- the weigh house

## Grounds: 0 straw on boards  1 boards  2 the wet cellar.
func _plan_weigh_house() -> String:
	_begin()
	var front := _spot("The Front Step", _cut(3, -4, 7, 9, 1), "start", 0, _at(4, 0))
	_come_in(3, 0)
	for y in range(-4, 5):
		_kept.append(_at(3, y))
	plates.append({"tile": _at(7, 0), "spot": front, "gate": 0})
	heaps.append({"tile": _at(5, -3), "spot": front})
	if not _try(["", _shop_floor, func(_room): return true, {"gate": "step", "spot": front}]):
		return "no place for the shop floor"
	var hall := _latest
	var ground := func(room): return room.floor == "" and room.zone == hall.zone
	var loft := func(room): return room.floor == "loft"
	var cellar := func(room): return room.floor == "cellar"
	# What there is on each floor, in any order. A floor begins with a flight of stairs from the one below or above it.
	var up := _dice.randf() < 0.6  # the beam sticks out over the hall, or it is upstairs
	var steam_below := _dice.randf() < 0.3
	var todo: Array = [
		["the beam", _beam, loft if up else ground, {}],
		["the steam", _steam, cellar if steam_below else ground, {}],
		["the loft", func(): return _room(Vector2i(8, 12), Vector2i(8, 11), 0), ground, {"floor": "loft", "level": 1.0}],
		["the cellar", _big_cellar, ground, {"floor": "cellar", "level": -1.0}],
		["the two plates", _two_plates, cellar, {}],
		["the great scale", _great_scale, ground, {"gate": "scale"}],
	]
	if _dice.randf() < 0.5:
		todo.append(["", func(): return _room(Vector2i(6, 9), Vector2i(6, 9), 1), ground, {}])
	todo = _shuffled(todo, _dice)
	todo.sort_custom(func(a, b): return (1 if a[2] != ground else 0) < (1 if b[2] != ground else 0))
	for piece: Array in todo:
		if not _try(piece) and piece[0] != "":
			return "no place for " + piece[0]
	for i in _dice.randi_range(4, 7):
		_add(_room(Vector2i(5, 9), Vector2i(5, 8), [1, 0, 1, 2][i % 4]), [ground, loft, ground, cellar][i % 4])
	_finish()
	for room in rooms.duplicate():
		if room.way or not room.more or room.home == rooms[0].home:
			continue
		var area: Rect2i = room.area
		if area.get_area() > 40:
			_line_up(["shelf_scales", "counter"] if room.floor == "" else ["shelf_scales"], area, _dice.randi_range(0, 2) if room.floor != "cellar" else 0)
			_furnish(["weigh_pigeonholes", "weigh_pigeonholes"] if room.floor == "loft" else ["weigh_bars"] if room.floor == "" else [], area)
		_scatter_goods(area, area.get_area() / 22)
	_scatter_goods(rooms[0].area, 2)
	return ""


## The hall of the house. Somewhere in it the boards are rotten, and along its far wall there may be a gallery.
func _shop_floor() -> Dictionary:
	var wide := _dice.randi_range(14, 18)
	var high := _dice.randi_range(14, 19)
	var gallery := _dice.randf() < 0.55
	var from := -_dice.randi_range(3, high - 5)
	var takes := Rect2i(3, from, wide, high)
	return {"takes": [takes], "ground": 1, "draw": func():
		if gallery:  # the stairs come down towards the door
			var turned := [_origin, _turn]
			_cut(3, from, wide - 4, high, 1)
			_gallery_across(3 + wide - 4, from, high, 0)
			_origin = turned[0]
			_turn = turned[1]
		else:
			_cut(3, from, wide, high, 1)
		var deep := wide - 4 if gallery else wide
		_rot(3 + _dice.randi_range(3, maxi(3, deep - 11)), from + _dice.randi_range(2, high - 7), 4, 5)}


## Rotten boards. What hangs together falls together.
func _rot(x: int, y: int, wide: int, high: int) -> void:
	var number := 1
	for tile: Vector2i in boards:
		number = maxi(number, boards[tile] + 1)
	for tile in _tiles_of(_area(x, y, wide, high)):
		if tile_at(tile) == FLOOR and not ramps.has(tile):
			boards[tile] = number


func _steam() -> Dictionary:
	return {"takes": [Rect2i(3, -4, 9, 9)], "ground": 1, "draw": func():
		var steam := _spot("The Steam Grate", _cut(3, -4, 9, 9, 2 if _floor == "cellar" else 1), "spot", 0)
		for tile in _tiles_of(_area(5, -2, 5, 5)):
			grates[tile] = true
		heaps.append({"tile": _at(7, 0), "spot": steam})}


func _beam() -> Dictionary:
	return {"takes": [Rect2i(3, -3, 13, 7)], "ground": 1, "draw": func():
		var beam := _spot("The Beam", _cut(3, -3, 13, 7, 1), "token", 1, _at(14, 0))
		_rot(8, -3, 8, 7)
		for x in range(7, 16):
			_kept.append_array([_at(x, -3), _at(x, 3)])
		for y in range(-3, 4):
			_kept.append(_at(15, y))
		weights.append({"tile": _at(14, 0), "spot": beam})
		heaps.append({"tile": _at(4, 2), "spot": beam})}


func _big_cellar() -> Dictionary:
	var wide := _dice.randi_range(12, 17)
	var high := _dice.randi_range(9, 12)
	var from := -_dice.randi_range(2, high - 3)
	return {"takes": [Rect2i(3, from, wide, high)], "ground": 2, "draw": func():
		_cut(3, from, wide, high, 2)
		fall_to = _at(3 + wide / 2, from + high / 2)}


func _two_plates() -> Dictionary:
	return {"takes": [Rect2i(3, -4, 13, 9), Rect2i(7, 8, 5, 4)], "ground": 2, "draw": func():
		var two := _spot("The Two Plates", _cut(3, -4, 13, 9, 2), "token", 2, _at(9, 10))
		for x in range(5, 14):
			_kept.append(_at(x, 4))
		var niche := _gate("plates", two, 8, 5, 3, 3, Vector2i(0, 1), 2)
		_behind_a_door()
		_cut(7, 8, 5, 4, 2)
		rooms[-1].more = false
		for x: int in [6, 13]:
			plates.append({"tile": _at(x, 0), "spot": two, "gate": niche})
		heaps.append({"tile": _at(9, -3), "spot": two})
		weights.append({"tile": _at(9, 10), "spot": two})}


## Your pan, the rim nobody crosses, and his, which is smaller. One comes in at the side of yours: whoever backs away from him has a wall behind
## him and not the door.
func _great_scale() -> Dictionary:
	return {"takes": [Rect2i(3, -5, 12, 22)], "ground": 1, "draw": func():
		_spot("The Great Scale", _cut(3, -5, 12, 22, 1), "last", 3, _at(8, 0))
		rooms[-1].more = false
		pans = [_area(4, -4, 10, 10), _area(5, 7, 8, 8)]
		for x in range(3, 15):
			_lay(_at(x, 6), FENCE)
			props[_at(x, 6)] = "nothing"
		for at: Vector2i in [Vector2i(8, -3), Vector2i(11, -2), Vector2i(6, -1), Vector2i(9, 0), Vector2i(12, 1), Vector2i(5, 2), Vector2i(8, 3), Vector2i(11, 4)]:
			vents.append(_at(at.x, at.y))
		for thing: Array in [["weigh_barrels", 14, -5], ["sacks", 13, -5], ["weigh_barrel_candle", 3, -5], ["brass_weight", 14, 5], ["weigh_weight_iron", 3, 15], ["weigh_barrel_candle", 3, 16], ["sacks", 14, 16], ["barrel", 14, 15]]:
			_set_down(thing[0], thing[1], thing[2])  # in the corners the pans leave
		scale = {"foot": _at(3, 6), "across": _way(0, 1)}}


## Bays, rings, and nothing more is broken open after that.
func _finish() -> void:
	for room in rooms.duplicate():
		if room.more and not room.way and room.home != rooms[0].home and not spots.any(func(spot): return spot.room.intersects(room.area)):
			for i in _dice.randi_range(0, 2):
				_grow_bay(room)
	_join_rooms_of_house(0.9)
	_lay_corridors(4)


## Barrels, sacks and candles along the walls of a room, never where a way goes in or out and never on rotten boards.
func _scatter_goods(area: Rect2i, many: int) -> void:
	for tile: Vector2i in _shuffled(_edge_of(area), _dice):
		if many == 0:
			return
		if not _is_clear(tile) or _has_near(tile, TREE, 1) or _wall_beside(tile) == Vector2i.ZERO:
			continue
		many -= 1
		if many % 3 == 2:
			_mark("L", tile)
		else:
			_lay(tile, TREE)
			props[tile] = ["barrel", "sacks", "brass_weight", "weigh_barrels", "weigh_barrel_candle", "weigh_weight_iron"][_dice.randi() % 6] if kind == "weigh_house" \
				else ["hall_bin", "side_table", "hall_pail", "coat_stand"][_dice.randi() % 4]


# ---------------------------------------------------------------- the mansion

## Grounds: 0 black and white tiles  1 floorboards  2 the kitchen.
func _plan_dampley_hall() -> String:
	_begin()
	_spot("The Front Hall", _cut(3, -3, 7, 7, 0), "start", 0, _at(4, 0))
	_come_in(3, 0)
	for y in range(-3, 4):
		_kept.append(_at(3, y))
	if not _try(["", _great_hall, func(_room): return true, {"gate": "front", "colour": true}]):
		return "no place for the hall"
	var hall := _latest
	var ground := func(room): return room.floor == "" and room.zone == hall.zone and room.level == 0.0
	var upstairs := func(room): return room.zone == hall.zone and room.level == 1.0
	var kitchen := func(room): return room.floor == "kitchen"
	var todo := _shuffled([  # the long ones first, or there is never room for them
		["the relay", _relay, ground, {}],
		["the wires", _crossed_wires, ground, {"gate": "corridor", "colour": true, "floor": ""}],
		["the bedroom", _bedroom, ground, {"gate": "bedroom"}],
	], _dice) + _shuffled([
		["the top floor", func(): return _room(Vector2i(7, 12), Vector2i(7, 10), 1), upstairs, {"floor": "attic"}],
		["the kitchen", func(): return _room(Vector2i(8, 11), Vector2i(7, 9), 2), ground, {"floor": "kitchen", "level": -1.0}],
	], _dice)
	for piece: Array in todo:
		if not _try(piece) and piece[0] != "":
			return "no place for " + piece[0]
	var more := 0
	for i in _dice.randi_range(4, 7):
		var where: Callable = [upstairs, ground, ground, kitchen][i % 4]
		var how := {"floor": "attic"} if i % 4 == 0 else {}
		if i == 1 and _dice.randf() < 0.7:  # one of them only opens to those who ring
			more += 1
			how = {"gate": "staff%d" % more, "colour": true}
		_add(_room(Vector2i(5, 9), Vector2i(5, 8), 2 if i % 4 == 3 else 1 if _dice.randf() < 0.6 else 0), where, how)
	_finish()
	for i in gates.size():  # a rope on both sides of every staff door, and a servant near it
		if gates[i].has("colour"):
			for before: bool in [true, false]:
				if gates[i].name not in ["relay1", "relay2", "relay3"] and not _find_rope(i, before):
					return "no wall for a rope at " + gates[i].name
			if gates[i].name not in ["relay2", "relay3"]:  # one servant walks through all three
				_find_hook(i)
	for room in rooms.duplicate():
		if room.way or not room.more or room.home == rooms[0].home:
			continue
		var area: Rect2i = room.area
		var big := area.get_area() > 40
		if room.floor == "kitchen":
			_line_up(["hall_stove"], area, 1 if big else 0)
			_line_up(["hall_table"], area, 1 if big else 0)
			_furnish(["hall_pots", "hall_pantry"], area)
		elif room.floor == "attic":
			_line_up(["hall_linen"], area, 1 if big else 0)
			_furnish(["hall_bookcase"], area)
			_put_things_away(area, area.get_area() / 24)
		elif room.home == hall.home:
			if area.size.x > 5 and area.size.y > 5:
				_put_things_away(area, area.get_area() / 28)
		else:
			_furnish([["hall_bookcase", "portrait2"], ["hall_pantry"], ["portrait0", "portrait3"]][_dice.randi() % 3], area)
			_put_things_away(area, area.get_area() / 34)
		_scatter_goods(area, area.get_area() / 40)
	for hook in hooks:
		_hang_beside("hall_hooks", hook.tile)
	return ""


## The long corridor, open on one side to the hall below its gallery. One comes in at its end or in the middle of its wall.
func _great_hall() -> Dictionary:
	var long := _dice.randi_range(20, 27)  # the corridor
	var wide := _dice.randi_range(15, 19)  # the hall
	var deep := _dice.randi_range(8, 10)
	var shift := _dice.randi_range(0, long - wide)
	var end_on := _dice.randf() < 0.6
	# As if one came in at the end of it: the corridor runs along x, the hall lies below it.
	var corner := Vector2i(3, -2) if end_on else Vector2i(-_dice.randi_range(4, long - 5), 3)
	var takes := [Rect2i(corner, Vector2i(long, 5)), Rect2i(corner + Vector2i(shift, 5), Vector2i(wide, deep + 4))]
	if not end_on:  # turned by a quarter: x goes down into the hall
		takes = takes.map(func(area): return Rect2i(area.position.y, area.position.x, area.size.y, area.size.x))
	return {"takes": takes, "ground": 0, "draw": func():
		if not end_on:
			_turn = {0: 5, 1: 6, 2: 7, 3: 4, 4: 3, 5: 0, 6: 1, 7: 2}[_turn]  # x and y change places
		var corridor := _spot("The Long Corridor", _cut(corner.x, corner.y, long, 5, 0), "spot", 0)
		_lay_runner(corner.x, corner.y + 2, long, 2)
		var under := corner + Vector2i(shift, 5)
		_cut(under.x, under.y, wide, deep, 1)
		_gallery(under.x, under.y + deep, wide, 0)
		for i in _dice.randi_range(3, 5):
			var at := Vector2i(corner.x + _dice.randi_range(2, long - 3), corner.y)
			if tile_at(_at(at.x, at.y - 1)) == WALL:
				_hang("portrait%d" % (_dice.randi() % 4), at.x, at.y, Vector2i(0, -1))
		_spill(under.x + _dice.randi_range(1, wide - 2), under.y + _dice.randi_range(1, 3))
		spots[corridor].pos = _at(corner.x + long / 2, corner.y + 1)}


## The bed stands with its head to a wall, as beds do, and there is a door in each of the other three. Rather a wall one does not see when one
## comes in, so that the doors hang where one does. One comes in at a corner, and none of the three is there. The carpets meet before the bed.
func _bedroom() -> Dictionary:
	return {"takes": [Rect2i(4, -2, 16, 14)], "deep": 4, "ground": 0, "draw": func():
		_spot("The Bedroom", _cut(4, -2, 16, 14, 0), "last", 3, _at(5, 0))
		rooms[-1].more = false
		var head := Vector2i(1, 0)  # to the wall over there, or to one at the side
		var meet := Vector2i(10, 5)
		for way: Array in [[Vector2i(0, 1), Vector2i(12, 4)], [Vector2i(0, -1), Vector2i(12, 6)]]:
			if is_seen_at_once(_way(head.x, head.y)) and not is_seen_at_once(_way(way[0].x, way[0].y)):
				head = way[0]
				meet = way[1]
		var rests := {Vector2i(1, 0): Vector2i(17, meet.y), Vector2i(0, 1): Vector2i(meet.x, 9), Vector2i(0, -1): Vector2i(meet.x, 0)}
		var middle_of: Vector2i = rests[head]
		for wall: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1)]:
			if wall == head:
				continue
			var tile := Vector2i(4 if wall.x < 0 else 19 if wall.x > 0 else meet.x, -2 if wall.y < 0 else 11 if wall.y > 0 else meet.y)
			var far := (meet - tile).abs()
			mats.append({"tile": _at(tile.x, tile.y), "wall": _way(wall.x, wall.y), "colour": ["red", "blue", "gold"][mats.size()], "long": mini(far.x + far.y, 8)})
		var half := Vector2i(2, 1) if head.x != 0 else Vector2i(1, 2)
		var corner := middle_of - half
		bed = {"area": _area(corner.x, corner.y, half.x * 2 + 1, half.y * 2 + 1), "head": _way(head.x, head.y), "meet": _at(meet.x, meet.y)}
		for tile in _tiles_of(bed.area):
			_lay(tile, TREE)
			props[tile] = "nothing"
		var pillow := _at(middle_of.x, middle_of.y)
		props[pillow] = "bed"
		faces[pillow] = -bed.head
		_hang("portrait1", 4, 9, Vector2i(-1, 0))}


## One door leads to the cord, the other into the pantry, and each has the other one's rope beside it: that is the joke.
func _crossed_wires() -> Dictionary:
	var apart := _dice.randf() < 0.35  # the two doors in opposite walls, or side by side
	var high := _dice.randi_range(8, 10) if apart else 11
	var top := -_dice.randi_range(3, high - 4)
	var one := Vector2i(_dice.randi_range(5, 8), 5)
	var two := Vector2i(_dice.randi_range(5, 8), 5)
	var a := Vector2i(4 - _dice.randi_range(1, one.x - 4), top - 3 - one.y) if apart else Vector2i(12, top - 1)
	var b := Vector2i(4 - _dice.randi_range(1, two.x - 4), top + high + 3) if apart else Vector2i(12, top + 7)
	return {"takes": [Rect2i(3, top, 6, high), Rect2i(a, one), Rect2i(b, two)], "across": 2, "ground": 2, "draw": func():
		var wires := _spot("Crossed Wires", _cut(3, top, 6, high, 2), "token", 1)
		var here := [_home, _zone]
		for x in range(3, 9):
			_kept.append_array([_at(x, top), _at(x, top + high - 1)])
		for y in range(top, top + high):
			_kept.append(_at(8, y))
		var up := _staff_door("wires", wires, 5, top - 3, Vector2i(0, -1), 1) if apart else _staff_door("wires", wires, 9, top + 1, Vector2i(1, 0), 1)
		_behind_a_door()
		_cut(a.x, a.y, one.x, one.y, 1)
		var down := _staff_door("pantry", wires, 5, top + high, Vector2i(0, 1), 1) if apart else _staff_door("pantry", wires, 9, top + 8, Vector2i(1, 0), 1)
		_behind_a_door()
		_cut(b.x, b.y, two.x, two.y, 1)
		_home = here[0]
		_zone = here[1]
		if apart:
			_rope(up, wires, 8, top + high - 3, Vector2i(1, 0))
			_rope(down, wires, 8, top + 2, Vector2i(1, 0))
			_rope(up, wires, a.x, a.y + 2, Vector2i(-1, 0))
			_rope(down, wires, b.x, b.y + 2, Vector2i(-1, 0))
		else:
			_rope(up, wires, 6, top + high - 1, Vector2i(0, 1))
			_rope(down, wires, 6, top, Vector2i(0, -1))
			_rope(up, wires, a.x + 1, a.y, Vector2i(0, -1))
			_rope(down, wires, b.x + 1, b.y, Vector2i(0, -1))
		var cord := _at(a.x + one.x - 2, a.y + 2) if _dice.randf() < 0.5 else _at(b.x + two.x - 2, b.y + 2)
		spots[wires].pos = cord
		weights.append({"tile": cord, "spot": wires})}


## Three doors one after the other, straight on or round corners, and their three ropes in one place.
func _relay() -> Dictionary:
	var takes: Array[Rect2i] = [Rect2i(3, -3, 5, 7), Rect2i(3, 6, 5, 4)]
	var turns := [false]  # whether one goes to the right instead of down
	for i in 2:
		var next := Vector2i(5, 4) if i == 0 else Vector2i(_dice.randi_range(5, 7), _dice.randi_range(5, 7))
		var before: Rect2i = takes[-1]
		turns.append(_dice.randf() < 0.6)
		takes.append(Rect2i(before.position + (Vector2i(before.size.x + 2, 0) if turns[-1] else Vector2i(0, before.size.y + 2)), next))
	return {"takes": takes, "ground": 0, "draw": func():
		var relay := _spot("The Relay", _cut(3, -3, 5, 7, 0), "token", 2)
		for y in range(-3, 4):
			_kept.append(_at(7, y))
		for i in 3:
			var from := takes[i]
			var to := takes[i + 1]
			var right: bool = turns[i]
			var at := Vector2i(from.end.x, from.position.y + 1) if right else Vector2i(from.position.x + 1, from.end.y)
			var one := _staff_door("relay%d" % (i + 1), relay, at.x, at.y, Vector2i(1, 0) if right else Vector2i(0, 1), 0, 2)
			_rope(one, relay, 7, i * 2 - 2, Vector2i(1, 0))  # the furthest door hangs nearest
			_behind_a_door()
			_cut(to.position.x, to.position.y, to.size.x, to.size.y, 0)
			rooms[-1].more = false
			if right:
				_rope(one, relay, to.position.x + 2, to.position.y, Vector2i(0, -1))
			else:
				_rope(one, relay, to.position.x, to.position.y + 2, Vector2i(-1, 0))
		var cord := _at(takes[3].end.x - 2, takes[3].end.y - 2)
		spots[relay].pos = cord
		weights.append({"tile": cord, "spot": relay})}


## A wall for the rope of this door on this side of it, if it has none yet: some steps away, but near enough to run.
## The one in the first room rather on a wall one sees as one comes in: what hangs on the near ones shows only after the view has been turned.
func _find_rope(index: int, before: bool) -> bool:
	var gate := gates[index]
	var far := _steps(gate.front if before else gate.back)
	if ropes.any(func(rope): return rope.gate == index and far[_row(rope.tile)] >= 0):
		return true
	var home := rooms.filter(func(room): return not room.way and room.area.has_point(gate.front if before else gate.back))
	var edge := _shuffled(_edge_of(home[0].area), _dice) + _edge_of(home[0].area)
	for i in edge.size() * 2:
		var tile: Vector2i = edge[i % edge.size()]
		var steps := far[_row(tile)]
		var side := _wall_beside(tile, 1)
		if i < edge.size() and far[_row(tile_of(start))] >= 0 and not is_seen_at_once(side):
			continue
		if steps < 3 or steps > 12 or side == Vector2i.ZERO or not _is_clear(tile) or jambs.has(tile + side) or tile_of(start).distance_squared_to(tile) < 5:
			continue
		if fronts.any(func(one): return one.tile.distance_squared_to(tile) < 5) or ropes.any(func(rope): return rope.tile.distance_squared_to(tile) < 9):
			continue
		_hang_rope(index, gate.spot, tile, side)
		return true
	return false


func _find_hook(index: int) -> void:
	var gate := gates[index]
	for before: Vector2i in [gate.front, gate.back]:
		var far := _steps(before)
		var home := rooms.filter(func(room): return not room.way and room.area.has_point(before))
		for tile: Vector2i in _shuffled(_edge_of(home[0].area), _dice):
			if far[_row(tile)] >= 3 and _is_clear(tile) and _wall_beside(tile, 1) != Vector2i.ZERO and not fronts.any(func(one): return one.tile.distance_squared_to(tile) < 5):
				hooks.append({"tile": tile, "gate": index})
				return
	hooks.append({"tile": gate.front, "gate": index})


## Things under sheets, in the middle of a room. Whoever walks round them always gets past.
func _put_things_away(area: Rect2i, many: int) -> void:
	var inner := area.grow(-2)
	if inner.size.x < 1 or inner.size.y < 1:
		return
	for tile: Vector2i in _shuffled(_tiles_of(inner), _dice):
		if many == 0:
			return
		if not _is_clear(tile) or range(25).any(func(i): return tile_at(tile + Vector2i(i % 5 - 2, i / 5 - 2)) != FLOOR or ramps.has(tile + Vector2i(i % 5 - 2, i / 5 - 2))):
			continue
		many -= 1
		if _dice.randf() < 0.45:
			_set_long_at("hall_sofa", tile, SIDES[_dice.randi() % 4])
		else:
			_lay(tile, TREE)
			props[tile] = "dust_sheet%d" % (_dice.randi() % 3)


## The roof is not what it was: a puddle, and mostly a pail in it.
func _spill(x: int, y: int) -> void:
	spills.append({"id": "hall_puddle%d" % (_dice.randi() % 2), "tile": _at(x, y)})
	if _dice.randf() < 0.7 and not _has_near(_at(x, y), TREE, 1):
		_set_down("hall_pail", x, y)


func _staff_door(called: String, spot: int, x: int, y: int, along: Vector2i, ground: int, deep := 3) -> int:
	var index := _gate(called, spot, x, y, 2, deep, along, ground)
	gates[index].colour = COLOURS[called]
	return index


func _rope(gate: int, spot: int, x: int, y: int, wall: Vector2i) -> void:
	_hang_rope(gate, spot, _at(x, y), _way(wall.x, wall.y))
	_kept.append(_at(x, y))


func _hang_rope(gate: int, spot: int, tile: Vector2i, wall: Vector2i) -> void:
	ropes.append({"tile": tile, "wall": wall, "spot": spot, "gate": gate, "colour": gates[gate].colour})
	for i in range(-1, 2):
		var behind := tile + wall + Vector2i(wall.y, wall.x) * i
		if not jambs.has(behind):
			behind_ropes[behind] = [tile, wall]


# ---------------------------------------------------------------- the proof

## How many steps it is from here to everywhere, over open floor; -1 where one does not get.
func _steps(from: Vector2i) -> PackedInt32Array:
	var far := PackedInt32Array()
	far.resize(tiles.size())
	far.fill(-1)
	var todo := PackedInt32Array([_row(from)])
	far[todo[0]] = 0
	var next := 0
	while next < todo.size():
		var row := todo[next]
		next += 1
		for side: int in [1, -1, WIDE, -WIDE]:
			if far[row + side] < 0 and tiles[row + side] == FLOOR:
				far[row + side] = far[row] + 1
				todo.append(row + side)
	return far


func _set_gate(gate: Dictionary, to: int) -> void:
	for tile: Vector2i in gate.tiles:
		tiles[_row(tile)] = to


func _prove_house() -> String:
	for list: Array in [plates, heaps, weights, ropes, hooks, mats]:
		for thing: Dictionary in list:
			if tile_at(thing.tile) != FLOOR:
				return "something stands in the wall"
	var kept := tiles.duplicate()
	var fault := _walk_through()
	tiles = kept.duplicate()
	if fault == "" and not ropes.is_empty():
		fault = _nobody_locked_in()
		tiles = kept
	return fault


## From the front door, opening what can be opened from where one is.
func _walk_through() -> String:
	var open := {}
	var got := 0
	var news := true
	while news:
		news = false
		var far := _steps(tile_of(start))
		got = weights.filter(func(weight): return far[_row(weight.tile)] >= 0).size()
		for i in gates.size():
			if open.has(i):
				continue
			var gate := gates[i]
			var may := false
			if gate.name in ["scale", "bedroom"]:
				may = got == weights.size() and far[_row(gate.front)] >= 0
			elif ropes.is_empty():
				var own := plates.filter(func(plate): return plate.gate == i)
				may = not own.is_empty() and own.all(func(plate): return far[_row(plate.tile)] >= 0) \
					and heaps.any(func(heap): return heap.spot == gate.spot and far[_row(heap.tile)] >= 0)
			else:
				for rope in ropes:
					if rope.gate == i and far[_row(rope.tile)] >= 0:
						var run := _steps(rope.tile)[_row(gate.front)]
						may = may or run >= 0 and run <= RUN
			if may:
				open[i] = true
				_set_gate(gate, FLOOR)
				news = true
	if open.size() < gates.size():
		return "no way through " + gates[range(gates.size()).filter(func(i): return not open.has(i))[0]].name
	var end := _steps(tile_of(start))
	for spot in spots:
		if end[_row(spot.pos)] < 0:
			return "no way to " + spot.name
	if not boards.is_empty():
		if end[_row(fall_to)] < 0:
			return "no way out of the cellar"
		for tile: Vector2i in boards:  # whoever stays off them gets everywhere but to what lies on them
			tiles[_row(tile)] = WALL
		var round := _steps(tile_of(start))
		if round[_row(fall_to)] < 0 or round[_row(gates.filter(func(gate): return gate.name == "scale")[0].front)] < 0:
			return "no way but over the boards"
	return ""


## Every door shut again: from each room there is a rope that leads back towards the front door.
func _nobody_locked_in() -> String:
	var home := {}  # rows of tiles from which one gets back
	var far := _steps(tile_of(start))
	for row in far.size():
		if far[row] >= 0:
			home[row] = true
	var last: Rect2i = spots.filter(func(spot): return spot.role == "last")[0].room.grow(4)
	var news := true
	while news:
		news = false
		for rope in ropes:
			if home.has(_row(rope.tile)):
				continue
			var gate := gates[rope.gate]
			var from_here := _steps(rope.tile)
			var here: Vector2i = gate.back if from_here[_row(gate.back)] >= 0 else gate.front
			var there: Vector2i = gate.front if here == gate.back else gate.back
			if from_here[_row(here)] >= 0 and from_here[_row(here)] <= RUN and home.has(_row(there)):
				for row in from_here.size():
					if from_here[row] >= 0:
						home[row] = true
				news = true
	for row in tiles.size():
		if tiles[row] == FLOOR and not home.has(row) and not last.has_point(Vector2i(row % WIDE, row / WIDE)):
			return "somebody is locked in"
	return ""
