extends SceneTree
## Whether a wall is ever drawn over something that stands or hangs before it, in every room of a house and all eight views, and whether
## what stands behind one shines through it. Looks at the order in which view.gd draws, so it needs no picture:
##   ... --headless --fixed-fps 60 -s tests/test_walls_cut.gd -- <weigh_house or dampley_hall> [<seed word or number>] [<how many seeds>] [turning] [places=<how many>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const View := preload("res://view.gd")
const EDGE := 0.2  # a wall that is turned to us no more than this is seen from its narrow side: nobody stands before it
const LEAST := 30.0  # square pixels of a thing that have to be gone

var world: Node2D
var cuts := {}  # what -> [how often, the largest, where]
var shines := {}
var holes := {}
var frames := 0
var _places := 0  # beside walls, or 0 for as many as usual
var pairs := 0
var last := -1
var stands := {}  # who -> where at the last look


func _initialize() -> void:
	_run()


func _run() -> void:
	seed(1)
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	var many := int(words[2]) if words.size() > 2 else 1
	for word in words:
		if word.begins_with("places="):
			_places = int(word.trim_prefix("places="))
	world = Bot.open(self, false)
	await physics_frame
	for index in many:
		world.progress.runs = 5
		var word := words[1] if words.size() > 1 else "TRADESMEN"
		if word.is_valid_int():
			world.start(int(word) + index)
		else:
			preload("res://seeds.gd").next = word
			world.start()
		world.player.immortal = true
		world.open_door(words[0], world.level.beside_the_trail(3.5, true))
		while world.is_digging():
			OS.delay_msec(2)
			await physics_frame
		world.enter(words[0])
		for i in 200:
			await physics_frame
		await _look(words.has("turning"))
	for list: Array in [["CUT", cuts], ["SHINES THROUGH", shines], ["WALL OVER WALL", holes]]:
		for what: String in list[1]:
			print("%s %s: %d times, at most %d px, %s" % [list[0], what, list[1][what][0], list[1][what][1], list[1][what][2]])
	print("%s: %d pictures, %d meetings of a thing with a wall, %d kinds cut, %d shine through, %d walls over walls, %d script errors" % [
		"PASS" if cuts.is_empty() and shines.is_empty() and holes.is_empty() and errors._many == 0 and pairs > 0 else "FAIL", frames, pairs, cuts.size(), shines.size(), holes.size(), errors._many])
	quit()


func _look(turning: bool) -> void:
	var level: RefCounted = world.level
	var by_wall: Array[Vector2] = []
	for y in range(1, level.size.y - 1):
		for x in range(1, level.size.x - 1):
			var tile := Vector2i(x, y)
			if level.tile_at(tile) == Level.WALL or level.tile_at(tile) == Level.TREE or level.passages.has(tile):
				continue
			for side: Vector2i in Level.SIDES:
				if level.tile_at(tile + side) == Level.WALL:
					by_wall.append(Level.middle(tile) + Vector2(side) * 5.0 + Vector2(side).orthogonal() * randf_range(-20.0, 20.0))
					break
	seed(level.size.x * 1000 + by_wall.size())  # the same places on a slow computer and on a fast one
	by_wall.shuffle()
	by_wall.resize(mini(by_wall.size(), _places if _places > 0 else 20 if turning else 160))
	print("PLACES ", by_wall.map(func(at): return Vector2i(at)))  # so that a red run can be found again
	print("%d places by a wall, %d doors" % [by_wall.size(), level.gates.size()])
	for open in [false, true]:  # then with every door open: more to see, and rooms behind the walls of others
		for index in level.gates.size() if open else 0:
			level.open_gate(index, true)
		await _go_round(by_wall, turning)


func _go_round(by_wall: Array[Vector2], turning: bool) -> void:
	for step in 8:
		if not turning:
			world.view.step = step
			world.view._lay(step)
		for i in by_wall.size():
			if step % 2 == 1 and i % 8 != 0 and not turning:  # there a wall runs level, and all of it is equally near
				continue
			world.player.position = by_wall[i]
			world.camera.position = world.view.iso(by_wall[i])
			if turning:
				await process_frame
				Input.action_press("turn")
				await process_frame
				Input.action_release("turn")
				for k in 24:
					await process_frame
					_check()
				continue
			for k in 5:  # until nobody is shown on the way there any more
				await process_frame
				if k == 3:
					_check()
			_check()


func _check() -> void:
	var view = world.view
	if view._frame == last:
		return
	last = view._frame
	frames += 1
	var all := []
	var next := 0
	for item: Array in view._order:
		while next < view._still.size() and view._still[next][0] < item[0]:
			all.append(view._still[next])
			next += 1
		all.append(item)
	all.append_array(view._still.slice(next))
	var places := {}
	var things := []  # [when it is drawn, its name, its foot, its picture]
	for i in all.size():
		var what = all[i][2]
		if what is View.Strip:
			if what.apart != view._frame:
				for bank in what.banks:
					places[bank] = i
		elif what is View.Bank:
			if places.has(what):
				holes["a piece drawn twice"] = [1, 0, ""]
			places[what] = i
		else:
			if all[i][1].get_method() == "_draw_picture" and all[i][0] < view._depth(view._foot_of_it(what)):  # it hangs on the far side
				continue
			var thing := _thing(all[i][1].get_method(), what)
			if not thing.is_empty():
				things.append([i] + thing)
	var walls := {}
	for thing: Array in things:
		var tile := Level.tile_of(thing[2])
		for y in range(-5, 6):
			for x in range(-5, 6):
				var bank = view.banks.get(tile + Vector2i(x, y))
				if bank == null or not places.has(bank):
					continue
				if not walls.has(bank):
					walls[bank] = _shapes(bank)
				var early: bool = places[bank] < thing[0]
				var before := _is_before(thing[2], bank)
				if early == before:
					continue
				if not before and view._depth(bank.spot) <= view._depth(thing[2]):
					continue
				var lost := _shared(walls[bank], thing[3])
				if lost < LEAST:
					continue
				_note(cuts if before else shines, thing[1], lost, "%s step %d%s" % [tile, view.step, " turning" if view.way != 0 else ""])
	pairs += things.size()
	var banks := walls.keys()
	for a in banks:
		for b in banks:
			if view._depth(a.spot) < view._depth(b.spot) and places[a] > places[b] and a.spot.distance_to(b.spot) < 5.0 * Level.TILE:
				var lost := 0.0
				for shape: PackedVector2Array in walls[a]:
					for other: PackedVector2Array in walls[b]:
						for piece in Geometry2D.intersect_polygons(shape, other):
							lost += _area(piece)
				if lost > LEAST * 2.0:
					_note(holes, "wall", lost, "%s over %s step %d%s" % [Level.tile_of(a.spot), Level.tile_of(b.spot), view.step, " turning" if view.way != 0 else ""])


func _note(where: Dictionary, what: String, lost: float, place: String) -> void:
	var known: Array = where.get_or_add(what, [0, 0.0, place])
	known[0] += 1
	if lost > known[1]:
		known[1] = lost
		known[2] = place


## [name, foot, the room it takes on the screen], as narrow as it really is.
func _thing(draws: String, what) -> Array:
	var view = world.view
	var foot: Vector2 = view._foot_of_it(what) if not what is Array else Vector2.INF
	if draws == "_draw_tree":
		return ["scenery", Level.middle(what[2]), what[1].grow_individual(-3, -3, -3, -3)]
	if foot == Vector2.INF:
		return []
	var at: Vector2 = view.iso(foot)
	if draws == "_draw_wall":
		return ["wall thing", foot, Rect2(at - Vector2(20, 60), Vector2(40, 60))]
	if draws == "_draw_stand" and view.art.props.has(what.id):
		var prop: Dictionary = view.art.props[what.id]
		var size: float = view.ART_SCALE * what.get("size", 1.0)
		return ["stand " + what.id, foot, Rect2(at - Vector2(prop.anchor[0], prop.anchor[1]) * size, Vector2(prop.size[0], prop.size[1]) * size).grow(-3)]
	if draws in ["_draw_door_frame", "_draw_mat_door", "_draw_way_out"]:
		return [draws, foot, Rect2(at - Vector2(40, 100), Vector2(80, 100))]
	if draws in ["_draw_rope", "_draw_picture"]:
		return [draws, foot, Rect2(at - Vector2(10, 80), Vector2(20, 50))]
	if draws in ["_draw_player", "_draw_enemy"]:
		var seen: Dictionary = view.motion.get(what, {"was": Vector2.ZERO, "now": Vector2.ZERO})
		var stood: Vector2 = stands.get(what, Vector2.INF)
		stands[what] = seen.now
		if seen.was != seen.now or stood != seen.now:  # by now it is shown elsewhere than when it was drawn
			return []
		return [draws, foot, Rect2(at - Vector2(26, 90), Vector2(52, 88))]
	if draws in ["_draw_door_behind", "_draw_door_edge", "_draw_way_out_low", "_draw_leaf", "_draw_loads", "_draw_steam_over", "_draw_scale", "_draw_pan_chain"]:
		return []
	return [draws, foot, Rect2(at - Vector2(14, 34), Vector2(28, 32))]


func _shapes(bank) -> Array:
	var view = world.view
	if bank.drawn != view.step and view.way == 0:
		view._lay_bank(bank)
	var shapes := []
	if view.way == 0:
		if bank.top.size() > 2:
			shapes.append(bank.top)
		for side in bank.sides:
			shapes.append(side[0])
		return shapes
	var tall: PackedFloat32Array = view._bank_heights(bank, view.step)
	var on: PackedFloat32Array = view._bank_heights(bank, posmod(view.step + view.way, 8))
	var feet: PackedVector2Array = view._feet_of(bank)
	var top: PackedVector2Array = view.laid * bank.flats
	for i in tall.size():
		top[i].y -= lerpf(tall[i], on[i], view.glide)
	shapes.append(top)
	for k in bank.faces.size():
		if bank.outs[k].dot(view._nearer) > 0.02:
			var i: int = bank.faces[k][0]
			var j: int = bank.faces[k][1]
			shapes.append(PackedVector2Array([top[i], top[j], feet[j], feet[i]]))
	return shapes


## Before a wall is whoever has all of this piece behind one of its own faces.
func _is_before(foot: Vector2, bank) -> bool:
	var nearer: Vector2 = world.view._nearer
	var fronts := 0
	var seen := 0
	for k in bank.faces.size():
		if bank.outs[k].dot(nearer) > EDGE:
			seen += 1
			if (foot - (bank.flats[bank.faces[k][0]] + bank.flats[bank.faces[k][1]]) / 2.0).dot(bank.outs[k]) >= -1.0:
				fronts += 1
	if seen > 0 and bank.tiles.size() == 3:
		return fronts == seen
	if fronts > 0:
		return true
	for out: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		if out.dot(nearer) > EDGE and Array(bank.flats).all(func(point): return (foot - point).dot(out) >= -1.0):
			return true
	return false


func _shared(shapes: Array, room: Rect2) -> float:
	var box := PackedVector2Array([room.position, Vector2(room.end.x, room.position.y), room.end, Vector2(room.position.x, room.end.y)])
	var most := 0.0
	for shape: PackedVector2Array in shapes:
		for piece in Geometry2D.intersect_polygons(shape, box):
			most += _area(piece)
	return most


static func _area(shape: PackedVector2Array) -> float:
	var twice := 0.0
	for i in shape.size():
		twice += shape[i].cross(shape[(i + 1) % shape.size()])
	return absf(twice) / 2.0
