extends "res://level.gd"
## The ground of a dungeon: a cave of its own behind a door. What happens in there is in dungeon.gd.
## The order it is dug in: 1 the rooms of the spots round the dome, and land between them  2 hard earth wherever the land of two spots
## meets, and all round one wing  3 walking in from the door, every vein gets a mole hole that can open it from the side one is on
## 4 the proof: open whatever can be opened from what is reached, again and again. Nothing in here ever closes and no hole ever falls
## silent, and only earth that can be dug from many places counts, so one such walk is enough, whatever somebody does in there. What fails is dug anew, with a limit on the tries, never on time.

var WIDE := 64  # a house takes more, see house_level.gd
const TRIES := 500
const SMELL := 13.0  # tiles; dungeon.gd counts with the same
const SMELL_LAST := 22.0  # for her who lives in the dome
const DOORSTEP := 3.0  # so near the way in no hole stirs, says dungeon.gd: nobody is found there
const STANDS := 8  # from so many tiles a vein has to open, or nobody finds the place
const TUNNELS := 3  # so many of them he cannot do without
const DOME := 7.0  # its floor, from the middle; dungeon.gd and delve.gd count with it
const SHELL := 9.2
const THICK := [2.2, 1.5, 3.2, 2.2, 2.2]  # the veins of each wing
const GROUNDS := [2, 0, 1, 1, 2]  # what lies in patches on the mud of each wing, as a number in REGIONS
const REGIONS := ["bones", "litter", "trench", "trench", "trench"]  # the General's mud with its boards looks most like a mine
const MARGIN := 3
## What the spots are and how much room they take: across, and from the side that looks to the middle to the far one.
const ROOMS := {
	"The Doorstep": Vector2i(9, 7),
	"The Bad Prop": Vector2i(11, 11),
	"The Shelves": Vector2i(13, 13),
	"The Stones": Vector2i(13, 11),
	"The Dead End": Vector2i(13, 5),
}

var stands: Array[Dictionary] = []  # {id, pos}: what stands about and is in nobody's way
var lies: Array[Dictionary] = []  # {id, pos}: the same, flat on the ground
var kind := "night"  # which dungeon this is
var door := Vector2.ZERO  # the way out, and where you stand when you come in
var start := Vector2.ZERO
var spots: Array[Dictionary] = []  # {name, pos (a tile), room, wing, role: "start", "spot", "token" or "last"}
var holes: Array[Vector2i] = []  # tiles that moles come out of
var closed_wing := 0  # the one that lies wholly behind hard earth
var tries := 0
var found := false  # false after dig(): there is no cave for this seed, and then there must be no door either
var why := {}  # what the tries before this one failed of -> how often
var _veins: Array[Dictionary] = []  # {tiles, hole, through, name, open_from}
var _land_of := PackedByteArray()  # which land each tile belongs to
var _wing := PackedByteArray()
var _room_of := PackedByteArray()  # number of the room + 1
var _taken: Array[Vector2i] = []
var _undug := PackedByteArray()  # `tiles` before anybody has dug in them, while holes are laid
var _dug_from := {}  # hole and place of his -> the hard earth between them: see _digs_for()
var _hers := PackedInt32Array()  # where she who lives in the dome comes for him


func dig(new_kind: String, run_seed: int) -> void:
	kind = new_kind
	var rng := RandomNumberGenerator.new()
	rng.seed = run_seed
	for i in TRIES:
		if unwanted:
			return
		tries = i + 1
		var fault := _dig_once(rng)
		if fault == "":
			_build_paths()
			found = true
			return
		why[fault] = why.get(fault, 0) + 1
	push_warning("No cave in %d tries, seed %d: no door" % [TRIES, run_seed])


## Directions that should point towards whoever looks when he comes in: then the door lies behind him and hides nothing.
func towards_us() -> Array:
	return [spots[0].inward]


## What its floors look like where nobody has painted one for it: names from Content.REGIONS.
func grounds() -> Array:
	return REGIONS


func _clear(new_size: Vector2i) -> void:
	size = new_size
	for list: PackedByteArray in [tiles, regions, seen, _land_of, _wing, _room_of]:
		list.resize(size.x * size.y)
		list.fill(0)
	tiles.fill(WALL)
	_hers.clear()
	for list: Array in [spots, holes, posts, _veins, _taken, fresh, marks, places, stands, lies]:
		list.clear()
	for list: Dictionary in [props, shell, loose, tunnels, trail, runs, faces]:
		list.clear()


func _stand_post(tile: Vector2i, spot: int) -> void:
	_put(tile, TREE)
	props[tile] = "post"
	posts.append({"tile": tile, "pos": middle(tile), "spot": spot, "whole": true})


# ---------------------------------------------------------------- the cave

## One try. Returns what is wrong with it, or "".
func _dig_once(rng: RandomNumberGenerator) -> String:
	_clear(Vector2i(WIDE, WIDE))
	_noise.seed = rng.randi()
	_noise.frequency = 0.045
	var heart := Vector2(WIDE, WIDE) / 2.0 + Vector2(rng.randf_range(-7.0, 7.0), rng.randf_range(-7.0, 7.0))
	# Round the dome: the door, and from there the four others. What shows the end comes early, so it lies beside the door.
	var first := rng.randf() * TAU
	var names := _shuffled(["The Shelves", "The Stones", "The Dead End"], rng)
	names.insert(0 if rng.randf() < 0.5 else 3, "The Bad Prop")
	var wings := _shuffled([1, 2, 3], rng)
	var double := rng.randi() % 3  # the wing with two spots in it
	var slots := []
	for i in 3:
		slots.append(wings[i])
		if i == double:
			slots.append(wings[i])
	var shut_in := range(4).filter(func(i): return names[i] in ["The Shelves", "The Stones"] and slots[i] != slots[names.find("The Bad Prop")])
	if shut_in.is_empty():
		return "no wing to shut off"
	var may_shut := _shuffled(shut_in.map(func(i): return slots[i]), rng)
	for i in 5:
		if not _add_spot("The Doorstep" if i == 0 else names[i - 1], heart, first + TAU * i / 5.0, 0 if i == 0 else slots[i - 1], rng):
			return "two rooms in one place"
	_shape_cave(heart, may_shut, rng)
	var pale := _stamp_rooms(rng)
	if pale != "":
		return pale
	_stamp_dome(heart)
	_find_veins()
	if not _close_off():
		return "a room without a way"
	_dress(rng)
	var fault := _lay_holes(rng)
	return fault if fault != "" else _prove()


static func _shuffled(list: Array, rng: RandomNumberGenerator) -> Array:
	for i in range(list.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var kept = list[i]
		list[i] = list[j]
		list[j] = kept
	return list


## `inward` is the side of a room that looks to the middle of the cave. All but the first lie askew, and their sides sway. False if there is
## no place for it.
func _add_spot(called: String, heart: Vector2, angle: float, wing: int, rng: RandomNumberGenerator) -> bool:
	var takes: Vector2i = ROOMS[called]
	var spot := {"name": called, "wing": wing, "role": "start" if called == "The Doorstep" else "token" if called in ["The Shelves", "The Stones"] else "spot"}
	for i in 90:
		var out := Vector2.from_angle(angle + (rng.randf_range(-0.3, 0.3) * (1.0 + i / 45.0) if i > 0 else 0.0))
		var at := heart + out * rng.randf_range(16.6, 28.0)
		var straight_in := Vector2i(-signi(roundi(out.x * 100.0)), 0) if absf(out.x) > absf(out.y) else Vector2i(0, -signi(roundi(out.y * 100.0)))
		spot.inward = straight_in
		spot.middle = at.round() if called == "The Doorstep" else at
		spot.turn = Vector2(straight_in) if called == "The Doorstep" else (-out).rotated(rng.randf_range(-0.45, 0.45))
		var side := Vector2(-spot.turn.y, spot.turn.x)
		var half := Vector2(takes - Vector2i.ONE) / 2.0
		spot.frame = Transform2D(side, -spot.turn, spot.middle - side * half.x + spot.turn * half.y).affine_inverse()
		var box := Rect2(spot.middle, Vector2.ZERO)
		var fits := true
		for across in range(-1, takes.x + 1, 2):
			for deep in range(-1, takes.y + 1, 2):
				if not fits:
					break
				var tile := _askew(spot, across, deep)
				box = box.expand(tile)
				if tile.x < MARGIN or tile.y < MARGIN or tile.x > WIDE - 1 - MARGIN or tile.y > WIDE - 1 - MARGIN or tile.distance_to(heart) < SHELL + 2.0 \
						or spots.any(func(other): return _off_room(other, tile) < (2.5 if other.role != "start" else 5.0)):
					fits = false
		if not fits:
			continue
		spot.box = Rect2i(Vector2i(box.position.round()), Vector2i(box.size.round()) + Vector2i.ONE)
		var stands := takes if straight_in.x == 0 else Vector2i(takes.y, takes.x)  # as if it did not lie askew: near enough for whoever asks from outside
		spot.room = Rect2i(Vector2i((spot.middle - Vector2(stands - Vector2i.ONE) / 2.0).round()), stands)
		spot.pos = Vector2i(Vector2(spot.middle).round())
		spots.append(spot)
		return true
	return false


## Where in the cave a place of this room is, ...
func _askew(spot: Dictionary, across: float, deep: float) -> Vector2:
	var takes: Vector2i = ROOMS[spot.name]
	var inward: Vector2 = spot.turn
	return spot.middle + Vector2(-inward.y, inward.x) * (across - (takes.x - 1) / 2.0) - inward * (deep - (takes.y - 1) / 2.0)


## ... and where in this room a place of the cave is: x across it, y how deep in, from the side that looks to the middle.
func _within(spot: Dictionary, at: Vector2) -> Vector2:
	return spot.frame * at


func _off_room(spot: Dictionary, at: Vector2) -> float:
	var here := _within(spot, at)
	return here.distance_to(here.clamp(Vector2.ZERO, Vector2(ROOMS[spot.name]) - Vector2.ONE))


## The same as whole numbers, with sides that sway.
func _place_in(spot: Dictionary, tile: Vector2i) -> Vector2i:
	var here := _within(spot, tile)
	if spot.role != "start":  # not so much where there is little room behind a vein
		here += Vector2(_noise.get_noise_2d(tile.x * 2.6, tile.y * 2.6), _noise.get_noise_2d(tile.x * 2.6 + 400.0, tile.y * 2.6)) * (2.6 if spot.name != "The Stones" else 1.6)
	return Vector2i(here.round())


## The tile that comes nearest to this place of a room.
func _in_room(spot: Dictionary, across: int, deep: int) -> Vector2i:
	var about := Vector2i(_askew(spot, across, deep).round())
	if spot.role == "start":
		return about
	var best := about
	var least := INF
	for y in range(-3, 4):
		for x in range(-3, 4):
			var tile := about + Vector2i(x, y)
			var off := Vector2(_place_in(spot, tile) - Vector2i(across, deep)).length_squared() + Vector2(x, y).length_squared() * 0.01
			if off < least:
				least = off
				best = tile
	return best


## Land round every room and round some places in between; hard earth where the land of two of them meets.
func _shape_cave(heart: Vector2, may_shut: Array, rng: RandomNumberGenerator) -> void:
	var sites := []  # [middle, its room or null, wing]
	for spot in spots.slice(1):
		sites.append([spot.middle, spot, spot.wing])
	for i in 80:
		if sites.size() == 14:
			break
		var at := Vector2(rng.randf_range(5, WIDE - 6), rng.randf_range(5, WIDE - 6))
		if at.distance_to(heart) > SHELL + 3.4 and spots.all(func(spot): return _off_room(spot, at) > 3.5) and sites.all(func(site): return site[0].distance_to(at) > 7.0):
			var nearest: Dictionary = spots[1]
			for spot in spots.slice(1):
				if _off_room(spot, at) < _off_room(nearest, at):
					nearest = spot
			sites.append([at, null, nearest.wing])
	var rough := FastNoiseLite.new()
	rough.seed = rng.randi()
	rough.frequency = 0.11
	var trails := _join_rooms(heart, rng)
	var frames: Array[Transform2D] = []
	var limits: Array[Vector2] = []
	for spot in spots.slice(1):
		frames.append(spot.frame)
		limits.append(Vector2(ROOMS[spot.name]) - Vector2.ONE)
	var second := PackedByteArray()
	second.resize(tiles.size())
	var gap := PackedFloat32Array()
	gap.resize(tiles.size())
	for y in WIDE:
		for x in WIDE:
			var at := Vector2(x, y)
			var bent := at + Vector2(rough.get_noise_2d(x, y), rough.get_noise_2d(x + 300, y)) * 4.0
			var best := INF
			var next := INF
			var own := 0
			var other := 0
			for i in sites.size():
				var far := 0.0
				if i < frames.size():
					var here := frames[i] * bent
					far = here.distance_to(here.clamp(Vector2.ZERO, limits[i]))
				else:
					far = maxf(bent.distance_to(sites[i][0]) - 3.4, 0.0)
				if far < best:
					next = best
					other = own
					best = far
					own = i
				elif far < next:
					next = far
					other = i
			var row := y * WIDE + x
			_land_of[row] = own + 1
			second[row] = other + 1
			gap[row] = next - best
			_wing[row] = sites[own][2]
			if x < 2 or y < 2 or x > WIDE - 3 or y > WIDE - 3:
				continue
			var ridge := rough.get_noise_2d(x * 2.0 + 700.0, y * 2.0)
			if best + rough.get_noise_2d(x + 900.0, y) * 4.0 < 2.6 and ridge < 0.32 or trails.has(Vector2i(x, y)) or at.distance_to(heart) < SHELL + 3.4 + ridge * 2.0:
				tiles[row] = FLOOR
	closed_wing = may_shut[0]
	for wing: int in may_shut:  # not the one he comes into first
		if wing != _wing[_row(_in_room(spots[0], ROOMS[spots[0].name].x / 2, -5))]:
			closed_wing = wing
	for y in range(2, WIDE - 2):
		for x in range(2, WIDE - 2):
			var row := y * WIDE + x
			if tiles[row] != FLOOR:
				continue
			var wing := _wing[row]
			var over: bool = gap[row] < THICK[wing]
			var across: int = _wing[row] if not over else sites[second[row] - 1][2]
			for side: int in [1, -1, WIDE, -WIDE]:
				if _land_of[row + side] != _land_of[row]:
					over = true
					across = _wing[row + side] if _wing[row + side] != wing else across
			if not over:
				continue
			var shuts := across != wing and (across == closed_wing or wing == closed_wing)
			if trails.has(Vector2i(x, y)) and not shuts:
				continue
			if rough.get_noise_2d(x * 3.0, y * 3.0 + 500.0) > 0.36 and not trails.has(Vector2i(x, y)):
				tiles[row] = TREE
				props[Vector2i(x, y)] = "rock"
			else:
				tiles[row] = HARD
	# Ponds in the wet seam, away from the trails and out of the rooms.
	for y in range(3, WIDE - 3):
		for x in range(3, WIDE - 3):
			var row := y * WIDE + x
			if _wing[row] == 3 and tiles[row] == FLOOR and rough.get_noise_2d(x * 1.6, y * 1.6 + 200.0) > 0.3 and not trails.has(Vector2i(x, y)):
				tiles[row] = POOL
	for row in tiles.size():
		regions[row] = GROUNDS[_wing[row]] if rough.get_noise_2d(row % WIDE * 1.1 - 400.0, row / WIDE * 1.1) > -0.02 else 2
		if tiles[row] == FLOOR and trails.has(Vector2i(row % WIDE, row / WIDE)):
			trail[Vector2i(row % WIDE, row / WIDE)] = true


## Trodden ways from each room to the next, all round the dome, three wide. One of them is missing: that is the long way.
func _join_rooms(heart: Vector2, rng: RandomNumberGenerator) -> Dictionary:
	var ways := {}
	var missing := rng.randi_range(1, 3)
	for i in 5:
		if i == missing:
			continue
		var at := _mouth(spots[i])
		var to := _mouth(spots[(i + 1) % 5])
		var drift := rng.randf_range(-0.5, 0.5)
		for k in 160:
			if at.distance_to(to) < 1.0:
				break
			drift = clampf(drift + rng.randf_range(-0.35, 0.35), -0.8, 0.8)
			var off := at - heart
			var way := (to - at).normalized().rotated(drift * minf(1.0, at.distance_to(to) / 12.0)) + off.normalized() * maxf(0.0, SHELL + 2.9 - off.length()) / 3.0
			at = (at + way).clamp(Vector2(4, 4), Vector2(WIDE - 5, WIDE - 5))
			for y in range(-1, 2):
				for x in range(-1, 2):
					ways[Vector2i(at.round()) + Vector2i(x, y)] = true
	return ways


## Just outside a room, on the side that looks to the middle.
func _mouth(spot: Dictionary) -> Vector2:
	return _askew(spot, ROOMS[spot.name].x / 2, -4 if spot.role == "start" else -1)


# ---------------------------------------------------------------- what the rooms look like

func _stamp_rooms(rng: RandomNumberGenerator) -> String:
	for index in spots.size():
		var spot := spots[index]
		var takes: Vector2i = ROOMS[spot.name]
		var halfway := takes.x / 2
		var turned := rng.randf() < 0.5
		for tile in _tiles_round(spot):
			var cell := _place_in(spot, tile)
			var across := cell.x
			var deep := cell.y
			var in_it := across >= 0 and deep >= 0 and across < takes.x and deep < takes.y
			var beside := not in_it and across >= -2 and across < takes.x + 2 and deep < takes.y + 2
			var corner := in_it and deep * 2 > takes.y and pow(absf(across - halfway) / (halfway + 0.5), 4.0) + pow((deep + 1.0) / (takes.y + 0.5), 4.0) > (1.35 if spot.name != "The Stones" else 1.7)
			var lay := FLOOR if in_it and not corner else -1
			match spot.name:
				"The Doorstep":  # no way on: earth all round, and pale earth where something snuffles
					if beside and deep >= 0 or corner:
						lay = WALL
					elif deep in [-3, -2, -1] and absi(across - halfway) < 7:
						lay = HARD if absi(across - halfway) < 3 else WALL
					elif deep in [-6, -5, -4] and absi(across - halfway) < 3:
						lay = FLOOR
				"The Bad Prop":
					if beside and deep >= 4 or corner:
						lay = WALL
				"The Shelves":  # a path all round a block of hard earth, and in the middle of that the stores
					if maxi(absi(across - 6), absi(deep - 6)) < 4:
						lay = FLOOR if maxi(absi(across - 6), absi(deep - 6)) < 2 else HARD
				"The Stones":  # what he wants lies behind a vein with grey rock in it
					if beside and deep >= 3 or corner:
						lay = WALL
					elif in_it and deep in [3, 4, 5]:
						lay = HARD
				"The Dead End":  # a passage that stops
					var from := takes.x - 1 - across if turned else across  # counted from where one goes in
					if beside and deep >= 0:
						lay = WALL
					elif in_it:
						lay = FLOOR if deep in [2, 3, 4] or from < 3 else HARD if from > 6 else WALL
					elif deep in [-2, -1] and across >= 0 and across < takes.x:
						lay = FLOOR if from < 3 or from > 6 else WALL
			if lay < 0:
				continue
			_lay(tile, lay)
			if in_it:
				var row := _row(tile)
				_wing[row] = spot.wing
				regions[row] = GROUNDS[4]
				_land_of[row] = 100 + index
				if spot.name == "The Shelves" and maxi(absi(across - 6), absi(deep - 6)) < 2 or spot.name == "The Stones" and deep > 5:
					_land_of[row] = 120 + index
			if in_it or spot.role == "start" and lay == HARD:
				_room_of[_row(tile)] = index + 1
		match spot.name:
			"The Doorstep":
				if _wing[_row(_in_room(spot, halfway, -5))] == closed_wing:
					return "the door in the closed wing"
				spot.pos = _in_room(spot, halfway, takes.y - 2)
				start = middle(spot.pos) - Vector2(spot.inward) * 10.0  # so near the door that he can turn round and go
				door = middle(_in_room(spot, halfway, takes.y - 1)) - Vector2(spot.inward) * 16.0
			"The Bad Prop":
				_stand_post(_in_room(spot, halfway, 5), index)
				spot.pos = _in_room(spot, halfway, 3)
			"The Shelves":
				spot.pos = _in_room(spot, 6, 6)
			"The Stones":
				for i in 3:
					var across := 2 + i * 4 + rng.randi_range(-1, 1)
					for k in 2 if rng.randf() < 0.6 else 1:
						var tile := _in_room(spot, across + k, 3 + rng.randi_range(0, 2))
						_lay(tile, TREE)
						props[tile] = "rock"
				spot.pos = _in_room(spot, halfway, 7)
			"The Dead End":
				spot.pos = _in_room(spot, 1 if turned else takes.x - 2, 3)
	return ""


## The tiles a room and what is laid round it could be on.
func _tiles_round(spot: Dictionary) -> Array[Vector2i]:
	var list: Array[Vector2i] = []
	var box: Rect2i = spot.box.grow(9 if spot.role == "start" else 5).intersection(Rect2i(2, 2, WIDE - 4, WIDE - 4))
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			list.append(Vector2i(x, y))
	return list


func _row(tile: Vector2i) -> int:
	return tile.y * WIDE + tile.x


## Not at the very edge of the world.
func _lay(tile: Vector2i, kind: int) -> void:
	if tile.x > 1 and tile.y > 1 and tile.x < WIDE - 2 and tile.y < WIDE - 2:
		tiles[_row(tile)] = kind
		if kind != TREE:
			props.erase(tile)


func _stamp_dome(heart: Vector2) -> void:
	var at := Vector2i(heart.round())
	for y in range(at.y - 11, at.y + 12):
		for x in range(at.x - 11, at.x + 12):
			var tile := Vector2i(x, y)
			var far := heart.distance_to(tile) + _noise.get_noise_2d(x * 9.0, y * 9.0)
			if far < SHELL:
				_lay(tile, FLOOR if far < DOME else HARD)
				_land_of[_row(tile)] = 200
				_wing[_row(tile)] = 4
				regions[_row(tile)] = GROUNDS[4]
				if far >= DOME:
					shell[tile] = true
	spots.append({"name": "The Dome", "pos": at, "room": Rect2i(at - Vector2i(7, 7), Vector2i(15, 15)), "wing": 4, "role": "last"})
	for way: Vector2i in [Vector2i(-4, -3), Vector2i(3, -4), Vector2i(4, 3), Vector2i(-3, 4)]:
		_stand_post(at + way, spots.size() - 1)


# ---------------------------------------------------------------- the veins

## Every piece of hard earth that hangs together between the same two lands is one vein.
func _find_veins() -> void:
	var known := {}
	for y in WIDE:
		for x in WIDE:
			var first := Vector2i(x, y)
			if tiles[_row(first)] != HARD or known.has(first) or shell.has(first):
				continue
			known[first] = true
			var part: Array[Vector2i] = [first]
			for tile in part:  # it grows while we walk along it
				for side: Vector2i in SIDES:
					var next := tile + side
					if tiles[_row(next)] == HARD and not known.has(next) and not shell.has(next) and _room_at(next) == _room_at(first):
						known[next] = true
						part.append(next)
			if part.size() < 5 and _room_at(first) == "":
				for tile in part:
					tiles[_row(tile)] = WALL
			else:
				_veins.append({"tiles": part, "name": _room_at(first), "hole": Vector2i.ZERO, "from": PackedInt32Array()})
	# The long ones are cut where they lie between other lands: each piece wants a hole of its own.
	for vein in _veins.duplicate():
		if vein.name == "" and vein.tiles.size() > 30:
			var by_land := {}
			for tile: Vector2i in vein.tiles:
				var land := _land_of[_row(tile)]
				if not by_land.has(land):
					by_land[land] = [] as Array[Vector2i]
				by_land[land].append(tile)
			_veins.erase(vein)
			for land: int in by_land:
				_veins.append({"tiles": by_land[land], "name": "", "hole": Vector2i.ZERO, "from": PackedInt32Array()})


## The name of the room whose own hard earth this is.
func _room_at(tile: Vector2i) -> String:
	var number := _room_of[_row(tile)]
	return spots[number - 1].name if number > 0 else ""


## What nobody could ever walk to becomes earth. False if a room is among it.
func _close_off() -> bool:
	var open := _reach(true)
	for spot in spots:
		if open[_row(spot.pos)] == 0:
			return false
	for row in tiles.size():
		if open[row] == 0:
			var tile := Vector2i(row % WIDE, row / WIDE)
			var kind := tiles[row]
			if kind in [FLOOR, HARD]:
				tiles[row] = WALL
			elif kind == TREE or kind == POOL:  # a rock or a pond that touches open ground may stay
				if not [1, -1, WIDE, -WIDE].any(func(side): return open[row + side] == 1):
					tiles[row] = WALL
					props.erase(tile)
	# A puddle of one tile looks like a hatch, and a wall of one tile like a crate: the first is floor, the second a boulder.
	_drain(4)
	for row in tiles.size():
		if tiles[row] == WALL and row > WIDE and row < tiles.size() - WIDE and [1, -1, WIDE, -WIDE].all(func(side): return tiles[row + side] == FLOOR):
			tiles[row] = TREE
			props[Vector2i(row % WIDE, row / WIDE)] = "rock"
	# One sees into the rock from above: a stone or a scrap of floor that lies shut in there looks like a mistake.
	var known := {}
	for row in tiles.size():
		if tiles[row] == TREE or tiles[row] == POOL:
			if not [1, -1, WIDE, -WIDE].any(func(side): return tiles[row + side] == FLOOR):
				props.erase(Vector2i(row % WIDE, row / WIDE))
				tiles[row] = WALL
		elif tiles[row] == FLOOR and not known.has(row):
			var scrap := [row]
			known[row] = true
			var i := 0
			while i < scrap.size():
				for side: int in [1, -1, WIDE, -WIDE]:
					var next: int = scrap[i] + side
					if tiles[next] == FLOOR and not known.has(next):
						known[next] = true
						scrap.append(next)
				i += 1
			if scrap.size() < 9 and not spots.any(func(spot): return _row(spot.pos) in scrap):
				for lost: int in scrap:
					tiles[lost] = WALL
	for vein in _veins:  # nor does a single speck of the other kind belong in hard earth
		for tile: Vector2i in vein.tiles.duplicate():
			for side: Vector2i in SIDES:
				var row := _row(tile + side)
				if tiles[row] == WALL and SIDES.all(func(other): return tiles[_row(tile + side + other)] == HARD):
					tiles[row] = HARD
					vein.tiles.append(tile + side)
					if shell.has(tile):
						shell[tile + side] = true
	for vein in _veins.duplicate():
		vein.tiles = vein.tiles.filter(func(tile): return tiles[_row(tile)] == HARD)
		if vein.tiles.is_empty():
			_veins.erase(vein)
	for tile: Vector2i in props:  # every rock, wherever it lies: nobody could tell one that breaks from one that does not
		if tiles[_row(tile)] == TREE and props[tile] == "rock":
			loose[tile] = tile
	return true


## Ponds smaller than this dry up.
func _drain(least: int) -> void:
	var known := {}
	for row in tiles.size():
		if tiles[row] != POOL or known.has(row):
			continue
		var pond := [row]
		known[row] = true
		var i := 0
		while i < pond.size():
			for side: int in [1, -1, WIDE, -WIDE]:
				var next: int = pond[i] + side
				if tiles[next] == POOL and not known.has(next):
					known[next] = true
					pond.append(next)
			i += 1
		if pond.size() < least:
			for wet: int in pond:
				tiles[wet] = FLOOR


## What the moles have dragged in: along the walls, where it is in nobody's way, and never beside hard earth. It is there before the
## holes are, so the proof counts with it.
func _dress(rng: RandomNumberGenerator) -> void:
	var places := []
	var off_wall := {}
	for y in range(4, WIDE - 4):
		for x in range(4, WIDE - 4):
			var tile := Vector2i(x, y)
			if tiles[_row(tile)] != FLOOR or trail.has(tile):
				continue
			for side: Vector2i in SIDES:
				var along := Vector2i(side.y, side.x)
				if tile_at(tile + side) == WALL and [-side, along, -along, along - side, -along - side].all(func(step): return tile_at(tile + step) == FLOOR):
					places.append(tile)
					off_wall[tile] = -side
					break
	var taken := spots.map(func(spot): return spot.pos) + posts.map(func(post): return post.tile)
	var many := 0
	for tile: Vector2i in _shuffled(places, rng):
		if taken.any(func(other): return Vector2(other).distance_to(tile) < 3.2) or _has_near(tile, HARD, 2):
			continue
		taken.append(tile)
		many += 1
		if many % 6 == 0:
			_mark("L", tile)
			continue
		if many % 6 == 3 and _put_larder(tile):
			continue
		var id: String = ["tree_bones0", "tree_bones1", "rock", "tree_bones0", "sacks"][many % 5]
		if id == "tree_bones0" or id == "tree_bones1":  # too wide to stand against a wall: it would cut them in half
			tile += off_wall[tile]
			if trail.has(tile) or range(9).any(func(i): return tile_at(tile + Vector2i(i % 3 - 1, i / 3 - 1)) != FLOOR):
				continue
			taken.append(tile)
		tiles[_row(tile)] = TREE
		props[tile] = id
		loose[tile] = tile
	for tile: Vector2i in _shuffled(trail.keys(), rng):  # timber over the trodden ways, and what has come down of the roof
		if stands.size() >= 7:
			break
		if tiles[_row(tile)] == FLOOR and SIDES.all(func(side): return trail.has(tile + side)) and _has_near(tile, WALL, 3) \
				and taken.all(func(other): return Vector2(other).distance_to(tile) > 3.5):
			taken.append(tile)
			stands.append({"id": "pit_frame%d" % (rng.randi() % 2), "pos": middle(tile)})
	var litter := ["boulders0", "boulder", "boulders1", "pit_beam", "candle_cave", "boulders1", "boulder"]
	for row in tiles.size():
		if tiles[row] == FLOOR and rng.randf() < 0.035:
			var tile := Vector2i(row % WIDE, row / WIDE)
			if taken.all(func(other): return Vector2(other).distance_to(tile) > 1.5):
				lies.append({"id": litter[rng.randi() % litter.size()], "pos": middle(tile) + Vector2(rng.randf_range(-14, 14), rng.randf_range(-14, 14))})


## The long shelf wants three tiles, with the wall right behind each of them.
func _put_larder(tile: Vector2i) -> bool:
	for side: Vector2i in SIDES:
		var along := Vector2i(absi(side.y), absi(side.x))
		if range(-2, 3).all(func(i): return tile_at(tile + side + along * i) == WALL and tile_at(tile + along * i) == FLOOR and tile_at(tile - side + along * i) == FLOOR \
				and not trail.has(tile + along * i)):
			for i in range(-1, 2):
				tiles[_row(tile + along * i)] = TREE
				props[tile + along * i] = "shelf_larder" if i == 0 else "nothing"
				loose[tile + along * i] = tile  # which shelf it is a piece of
			if along.y != 0:
				runs[tile] = true
			return true
	return false


func _has_near(tile: Vector2i, wanted: int, far: int) -> bool:
	for y in range(-far, far + 1):
		for x in range(-far, far + 1):
			if tile_at(tile + Vector2i(x, y)) == wanted:
				return true
	return false


## 1 for every tile somebody gets to from the door; `through`: if hard earth were none.
func _reach(through := false) -> PackedByteArray:
	var got := PackedByteArray()
	got.resize(tiles.size())
	var todo := PackedInt32Array([_row(tile_of(start))])
	got[todo[0]] = 1
	var next := 0
	while next < todo.size():
		var row := todo[next]
		next += 1
		for side: int in [1, -1, WIDE, -WIDE]:
			var to := row + side
			if got[to] == 0 and (tiles[to] == FLOOR or through and tiles[to] == HARD):
				got[to] = 1
				todo.append(to)
	return got


# ---------------------------------------------------------------- a hole for each of them

func _lay_holes(rng: RandomNumberGenerator) -> String:
	for spot in spots:
		_taken.append(spot.pos)
	for post in posts:
		_taken.append(post.tile)
	_undug = tiles.duplicate()
	_dug_from.clear()
	for i in _veins.size():
		_veins[i].number = i
	var left := _veins.duplicate()
	while true:
		var reach := _reach()
		var near := left.filter(func(vein): return _touches(vein.tiles, reach))
		if near.is_empty():
			break
		var vein: Dictionary = near[rng.randi() % near.size()]
		left.erase(vein)
		if _give_hole(vein, reach, rng):
			_open(vein, reach)
			continue
		if vein.name in ["The Doorstep", "The Shelves", "The Stones"]:
			return "no hole for " + vein.name
		# Without a hole it is only earth: a cave may lose a short cut, never its solution.
		_veins.erase(vein)
		for tile: Vector2i in vein.tiles:
			if tiles[_row(tile)] == HARD:
				tiles[_row(tile)] = WALL
				_undug[_row(tile)] = WALL
		_dug_from.clear()
	for vein: Dictionary in left:
		_veins.erase(vein)
	var far := _reach()
	tiles = _undug.duplicate()
	if not _hole_for_prop(far, rng):
		return "no hole for the prop"
	for vein in _veins:  # some may have become earth since
		vein.from = _lines(vein.hole, vein)
	return ""


func _touches(part: Array, reach: PackedByteArray) -> bool:
	for tile: Vector2i in part:
		var row := _row(tile)
		if reach[row + 1] + reach[row - 1] + reach[row + WIDE] + reach[row - WIDE] > 0:
			return true
	return false


## Best where he has not been: then something digs its way out to him.
func _give_hole(vein: Dictionary, reach: PackedByteArray, rng: RandomNumberGenerator) -> bool:
	for hole in holes:  # one that is there already does as well
		if _near_vein(hole, vein.tiles, 7) and _count(_lines(hole, vein), reach) >= STANDS + 4:
			vein.hole = hole
			vein.from = _lines(hole, vein)
			return true
	var fresh_ones: Array[Vector2i] = []
	var others: Array[Vector2i] = []
	var around := {}
	for tile: Vector2i in vein.tiles:
		for y in range(-5, 6, 1 if vein.tiles.size() < 40 else 2):
			for x in range(-5, 6):
				around[tile + Vector2i(x, y)] = true
	for tile: Vector2i in around:
		if tile.x < 3 or tile.y < 3 or tile.x > WIDE - 4 or tile.y > WIDE - 4 or shell.has(tile) or _land_of[_row(tile)] == 200 or not _is_open_round(tile):
			continue
		var own := 120 + spots.find_custom(func(spot): return spot.name == vein.name)
		if vein.name == "The Shelves" and _land_of[_row(tile)] == own or vein.name == "The Stones" and _land_of[_row(tile)] != own:
			continue
		if _taken.all(func(other): return Vector2(tile).distance_to(other) >= 2.5):
			if reach[_row(tile)] == 1:
				others.append(tile)
			else:
				fresh_ones.append(tile)
	for list: Array[Vector2i] in [fresh_ones, others]:
		for i in 10:
			if list.is_empty():
				break
			var hole: Vector2i = list.pop_at(rng.randi() % list.size())
			var lines := _lines(hole, vein)
			if _count(lines, reach) >= STANDS + 4:
				vein.hole = hole
				vein.from = lines
				holes.append(hole)
				_taken.append(hole)
				return true
	return false


func _near_vein(at: Vector2i, part: Array, far: int) -> bool:
	return part.any(func(tile): return maxi(absi(tile.x - at.x), absi(tile.y - at.y)) <= far)


func _is_open_round(tile: Vector2i) -> bool:
	var row := _row(tile)
	for y: int in [-WIDE, 0, WIDE]:
		if _undug[row + y - 1] != FLOOR or _undug[row + y] != FLOOR or _undug[row + y + 1] != FLOOR:
			return false
	return true


func _count(rows: PackedInt32Array, reach: PackedByteArray) -> int:
	var many := 0
	for row in rows:
		many += reach[row]
	return many


## Every tile from which a mole out of this hole comes straight through this vein. Digging only turns hard earth into open ground, so
## what lies in a line never changes, and this is worked out once. Into the stores of The Shelves it has to come as well.
func _lines(hole: Vector2i, vein: Dictionary) -> PackedInt32Array:
	var great: bool = vein.get("great", false)
	var smell := SMELL_LAST if great else SMELL
	var wants := {}
	for tile: Vector2i in vein.tiles:
		wants[_row(tile)] = true
	if vein.name == "The Shelves":
		wants.clear()
		var spot: Dictionary = spots[spots.find_custom(func(one): return one.name == vein.name)]
		for y in range(-1, 2):  # any of the nine lets him in
			for x in range(-1, 2):
				wants[_row(spot.pos + Vector2i(x, y))] = true
	var free := PackedByteArray()  # what does not stop it
	free.resize(tiles.size())
	for row in tiles.size():
		free[row] = 1 if tiles[row] == FLOOR or tiles[row] == HARD else 0
	for tile: Vector2i in loose:
		free[_row(tile)] = 1
	for tile: Vector2i in shell:
		free[_row(tile)] = 1 if great else 0
	for post in posts:
		free[_row(post.tile)] = 1
	var good := PackedInt32Array()
	var from := Vector2(hole) + Vector2(0.5, 0.5)
	var reaches := ceili(smell)
	for y in range(maxi(hole.y - reaches, 2), mini(hole.y + reaches, WIDE - 3) + 1):
		for x in range(maxi(hole.x - reaches, 2), mini(hole.x + reaches, WIDE - 3) + 1):
			var row := y * WIDE + x
			var to := Vector2(x + 0.5, y + 0.5)
			var far := from.distance_to(to)
			if free[row] == 0 or far > smell or far < 2.0 or tiles[row] == TREE or Vector2(x, y).distance_to(spots[0].pos) < DOORSTEP:
				continue
			if _land_of[row] == _land_of[_row(hole)] and not great and vein.name not in ["The Shelves", "The Bad Prop"]:
				continue
			# From middle to middle, tile by tile, as mole_line() goes.
			var across := x - hole.x
			var down := y - hole.y
			var side := signi(across)
			var under := signi(down) * WIDE
			var stride := Vector2(1.0 / absi(across) if across != 0 else INF, 1.0 / absi(down) if down != 0 else INF)
			var next := stride / 2.0
			var here := _row(hole)
			var hits := wants.has(here)
			var clear: bool = free[here] == 1
			while clear and here != row:
				if absf(next.x - next.y) < 0.00001:
					clear = free[here + side] + free[here + under] > 0
					here += side + under
					next += stride
				elif next.x < next.y:
					here += side
					next.x += stride.x
				else:
					here += under
					next.y += stride.y
				clear = clear and free[here] == 1
				hits = hits or wants.has(here)
			if clear and hits:
				good.append(row)
	return good


## One hole from which a mole can be led through the post: that spot shows how the end is won.
func _hole_for_prop(reach: PackedByteArray, rng: RandomNumberGenerator) -> bool:
	var index := spots.find_custom(func(spot): return spot.name == "The Bad Prop")
	var post: Dictionary = posts[posts.find_custom(func(one): return one.spot == index)]
	var prop := {"tiles": [post.tile], "name": "The Bad Prop"}
	for hole in holes:
		if hole.distance_squared_to(post.tile) < 90 and _count(_lines(hole, prop), reach) >= STANDS:
			return true
	var fits: Array[Vector2i] = []
	for tile in _disc(post.tile, 7):
		if tile.distance_squared_to(post.tile) > 17 and _is_open_round(tile) and reach[_row(tile)] == 1 and _taken.all(func(other): return Vector2(tile).distance_to(other) >= 2.5):
			fits.append(tile)
	for i in 14:
		if fits.is_empty():
			return false
		var hole: Vector2i = fits.pop_at(rng.randi() % fits.size())
		if _count(_lines(hole, prop), reach) >= STANDS:
			holes.append(hole)
			_taken.append(hole)
			return true
	return false


# ---------------------------------------------------------------- the proof

## Digs what the moles dig for certain: only hard earth that they get to from STANDS of the places he can stand in. What just one lucky
## place opens does not count, or he looks for that one for ever. Returns whether anything is new.
func _open(vein: Dictionary, reach: PackedByteArray) -> bool:
	var often := {}
	var new := false
	for row: int in vein.from:
		if reach[row] == 0:
			continue
		for tile in _digs_for(_row(vein.hole), row):
			often[tile] = often.get(tile, 0) + 1
			if often[tile] == STANDS and tiles[tile] != FLOOR:
				tiles[tile] = FLOOR
				new = true
	return new


## All hard earth on the way from this hole to him, as it was before anybody dug. Digging changes no line, so each is worked out once.
func _digs_for(hole: int, row: int) -> PackedInt32Array:
	var line := hole * tiles.size() + row
	if not _dug_from.has(line):
		var now := tiles
		tiles = _undug
		var out := PackedInt32Array()
		for tile: Vector2i in mole_line(middle(Vector2i(hole % WIDE, hole / WIDE)), middle(Vector2i(row % WIDE, row / WIDE))).tiles:
			out.append(_row(tile))
		tiles = now
		_dug_from[line] = out
	return _dug_from[line]


## Opens whatever can be opened, but not the vein with this number. As digging only ever opens more, what holds here holds whatever he
## does in there and in whichever order. Returns the veins that were, and the names of the rooms nobody gets to.
func solve(without := -1) -> Array:
	var kept := tiles.duplicate()
	var opened := []
	var new := true
	while new:
		new = false
		var reach := _reach()
		for vein in _veins:
			if vein.number != without and _open(vein, reach):
				new = true
				if vein not in opened:
					opened.append(vein)
	var got := _reach()
	var missing := spots.filter(func(spot): return spot.role != "last" and got[_row(spot.pos)] == 0).map(func(spot): return spot.name)
	if missing.is_empty() or not missing.any(func(name): return name in ["The Shelves", "The Stones"]):  # both tins: now she smells him
		if _hers.is_empty():
			_hers = _lines(spots[-1].pos, {"tiles": shell.keys(), "name": "The Dome", "great": true})
		if _count(_hers, got) < STANDS * 3:
			missing.append("The Dome")
	else:
		missing.append("The Dome")
	tiles = kept
	return [opened, missing]


func _prove() -> String:
	_undug = tiles.duplicate()
	_dug_from.clear()
	var first := _reach()
	if spots.any(func(spot): return spot.role != "start" and first[_row(spot.pos)] == 1):
		return "a way past the first room"
	var solved := solve()
	if not solved[1].is_empty():
		return "no way to " + solved[1][0]
	if needed() < TUNNELS:
		return "too few tunnels needed"
	if not _is_shut_in():
		return "the closed wing is open"
	if _bury_lost_land():
		_hers.clear()
		_undug = tiles.duplicate()
		_dug_from.clear()
		if not solve()[1].is_empty():
			return "lost land lay in the way"
	return ""


## Land that no way and no tunnel ever leads to is earth again: nobody would see why something lies there. Returns whether there was any.
func _bury_lost_land() -> bool:
	var got := _ever_reached()
	var lost := {}
	for row in tiles.size():
		if tiles[row] == FLOOR and got[row] == 0:
			lost[row] = true
	if lost.is_empty():
		return false
	for row: int in lost.keys():
		for y in range(-1, 2):
			for x in range(-1, 2):
				var beside: int = row + y * WIDE + x
				if tiles[beside] in [TREE, POOL] and not range(9).any(func(i): return got[beside + (i / 3 - 1) * WIDE + i % 3 - 1] == 1):
					lost[beside] = true
	for row: int in lost:
		tiles[row] = WALL
		props.erase(Vector2i(row % WIDE, row / WIDE))
	marks = marks.filter(func(mark): return not lost.has(_row(tile_of(mark.pos))))
	lies = lies.filter(func(piece): return not lost.has(_row(tile_of(piece.pos))))
	stands = stands.filter(func(piece): return not lost.has(_row(tile_of(piece.pos))))
	return true


## Everywhere he can come to at all: with a mole led from every hole to every place within its smell.
func _ever_reached() -> PackedByteArray:
	var kept := tiles.duplicate()
	var tried := {}
	var many := -1
	while many != tiles.count(FLOOR):
		many = tiles.count(FLOOR)
		var reach := _reach()
		for h in holes.size():
			for row in reach.size():
				if reach[row] == 0 or tried.has(row * holes.size() + h):
					continue
				var at := Vector2i(row % WIDE, row / WIDE)
				if Vector2(holes[h]).distance_to(at) >= SMELL:
					continue
				tried[row * holes.size() + h] = true
				for tile: Vector2i in mole_line(middle(holes[h]), middle(at)).tiles:
					tiles[_row(tile)] = FLOOR
	for tile: Vector2i in shell:  # she breaks that herself, wherever she comes out
		if tiles[_row(tile)] == HARD:
			tiles[_row(tile)] = FLOOR
	var got := _reach()
	tiles = kept
	return got


## How many of the tunnels he cannot do without.
func needed() -> int:
	return _veins.filter(func(vein): return "The Dome" in solve(vein.number)[1]).size()


## Without the veins round it, nobody gets into the closed wing.
func _is_shut_in() -> bool:
	var kept := tiles.duplicate()
	for list: Array in _veins.map(func(vein): return vein.tiles) + [loose.keys()]:
		for tile: Vector2i in list:
			if not SIDES.any(func(side): return _wing[_row(tile + side)] != _wing[_row(tile)] and closed_wing in [_wing[_row(tile + side)], _wing[_row(tile)]]) and _wing[_row(tile)] != closed_wing:
				tiles[_row(tile)] = FLOOR
	var got := _reach()
	tiles = kept
	return not spots.any(func(spot): return spot.wing == closed_wing and got[_row(spot.pos)] == 1)
