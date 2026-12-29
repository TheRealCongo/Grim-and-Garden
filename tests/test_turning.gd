extends SceneTree
## Turns the view all the way round in every room of a house, with the undertaker and vermin side by side at the walls, and at rest too.
## The one question: does a picture ever take for ever? A second thread counts the seconds, so a game that hangs is a red test, not a stuck one.
##   ... --headless --fixed-fps 60 -s tests/test_turning.gd -- <weigh_house or dampley_hall> <first seed> <how many seeds>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const LONGEST := 20000  # milliseconds without a picture, digging apart

var world: Node2D
var turns := 0
var rooms := 0
var slowest := {}  # at the door, at rest, while turning -> the slowest picture in milliseconds
var place := ""  # where he stands, for the watch
var beat := 0  # when the last picture was done
var watch := Thread.new()
var done := false
var old_pieces := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	world = Bot.open(self, false)
	await physics_frame
	beat = Time.get_ticks_msec()
	watch.start(_watch)
	for index in int(words[2]):
		var dice := int(words[1]) + index
		seed(dice)
		place = ""
		world.progress.runs = 5
		world.start(dice)
		world.player.immortal = true
		world.open_door(words[0], world.level.beside_the_trail(3.5, true))
		while world.is_digging():
			OS.delay_msec(2)
			await _beat()
		world.enter(words[0])
		for i in 200:
			await _beat()
		await _house(dice)
		printerr("seed %d: %d rooms, %d turns so far, none hung" % [dice, rooms, turns])  # a long run that is cut short has said something
	done = true
	watch.wait_to_finish()
	print("%s %s: %d houses, %d rooms, %d turns by an eighth, slowest pictures in ms %s, %d old pieces of wall remembered, %d script errors" % [
		"PASS" if turns > 0 and old_pieces == 0 and errors._many == 0 else "FAIL", words[0], int(words[2]), rooms, turns, slowest, old_pieces, errors._many])
	quit(0 if turns > 0 and old_pieces == 0 and errors._many == 0 else 1)


func _house(dice: int) -> void:
	var level: RefCounted = world.level
	for index in level.gates.size():
		level.open_gate(index, true)
	for number in level.rooms.size():
		var corners := _corners(level.rooms[number].area)
		if corners.is_empty():
			continue
		rooms += 1
		var at: Vector2 = corners[randi() % corners.size()]
		corners.sort_custom(func(a, b): return a.distance_squared_to(at) < b.distance_squared_to(at))
		for i in mini(4, mini(world.enemies.size(), corners.size() - 1)):
			world.enemies[i].position = corners[i + 1]
		world.player.position = at
		world.camera.position = world.view.iso(at)
		place = "seed %d room %d at %s" % [dice, number, Level.tile_of(at)]
		for i in 5:
			await _beat()
		var button := "turn" if number % 2 == 0 else "turn_back"
		for eighth in 8:
			Input.action_press(button)
			await _beat()
			Input.action_release(button)
			for i in 3:
				await _beat()
			while world.view.way != 0:
				await _beat()
			turns += 1
	var doorways := {}  # number of the door -> a tile in it
	for tile in level.passages:
		doorways[level.passages[tile]] = tile
	for index: int in doorways:  # the walls round a doorway are made anew when he steps into it, and once more when he leaves it
		var out := Vector2i.ZERO
		for side: Vector2i in Level.SIDES:
			if level.tile_at(doorways[index] + side * 2) == Level.FLOOR and level.tile_at(doorways[index] + side) == Level.FLOOR:
				out = side * 2
		for tile: Vector2i in [doorways[index] + out, doorways[index], doorways[index] + out]:
			world.player.position = Level.middle(tile)
			world.camera.position = world.view.iso(world.player.position)
			place = "seed %d door %d at %s" % [dice, index, tile]
			for i in 12:
				await _beat()
			Input.action_press("turn")
			await _beat()
			Input.action_release("turn")
			await _beat()
			while world.view.way != 0:
				await _beat()
			_remembers_what_stands(dice)


## A gate that opens gets new pieces of wall round it. What the view remembers of the old ones would be put right without anybody seeing it.
func _remembers_what_stands(dice: int) -> void:
	var stands := {}
	for bank in world.view.banks.values():
		stands[bank] = true
	var gone := 0
	for found: Array in world.view._walls_by.values():
		for one in found:
			for bank in one.map(func(entry): return entry[0]) if one is Array else [one]:
				gone += int(not stands.has(bank))
	for bank in stands:
		for found: Array in bank.hides.values():
			gone += found.filter(func(other): return not stands.has(other)).size()
	old_pieces += gone
	if gone > 0 and old_pieces == gone:
		printerr("seed %d: %d times the view remembers a piece of wall that is not there any more, first %s" % [dice, gone, place])


## Beside the walls of a room, where two of them meet if there is such a place.
func _corners(area: Rect2i) -> Array:
	var found := []
	var beside := []
	for x in range(area.position.x, area.end.x):
		for y in range(area.position.y, area.end.y):
			var tile := Vector2i(x, y)
			if world.level.tile_at(tile) != Level.FLOOR:
				continue
			var walls := Level.SIDES.filter(func(side): return world.level.tile_at(tile + side) == Level.WALL)
			if walls.is_empty():
				continue
			var to := Vector2.ZERO
			for side: Vector2i in walls:
				to += Vector2(side) * randf_range(2.0, 18.0)
			(found if walls.size() > 1 else beside).append(Level.middle(tile) + to)
	beside.shuffle()
	return found + beside.slice(0, maxi(5 - found.size(), 0))


func _beat() -> void:
	await process_frame
	var kind := "coming in" if place == "" else "turning" if world.view.way != 0 else "at rest"
	slowest[kind] = maxi(slowest.get(kind, 0), Time.get_ticks_msec() - beat)
	beat = Time.get_ticks_msec()


func _watch() -> void:
	while not done:
		OS.delay_msec(200)
		if Time.get_ticks_msec() - beat > LONGEST:
			printerr("FAIL: HANGS, no picture for %d seconds: %s, view at %d turning %d" % [LONGEST / 1000, place if place != "" else "coming in", world.view.step, world.view.way])
			OS.kill(OS.get_process_id())
