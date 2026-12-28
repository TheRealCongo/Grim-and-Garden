extends SceneTree
## Pictures of the galleries, stairs and lofts of a house, from all eight sides. Needs a real renderer, like house_shots.gd:
##   ... -s tests/height_shots.gd -- <folder> <weigh_house or dampley_hall> <seed> [<steps of the view, as 0246>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var folder := ""


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	world.start(int(words[2]))
	world.player.immortal = true
	world.open_door(words[1], world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter(words[1])
	await _frames(200)
	var level: RefCounted = world.level
	var places := {}
	for tile: Vector2i in level.rails:  # on the gallery and below it, at the first piece of railing with floor on both sides
		for side: Vector2i in Level.SIDES:
			if places.is_empty() and level.tile_at(tile + side) == Level.FLOOR and level.tile_at(tile - side * 2) == Level.FLOOR and not level.ramps.has(tile - side * 2) \
					and level.height_at(Level.middle(tile + side)) > level.height_at(Level.middle(tile - side * 2)) + 0.9:
				places = {"above": tile + side, "below": tile - side, "away": tile - side * 3}
	var flights: Array = level.stairs.map(func(flight): return flight.area)
	for i in mini(flights.size(), 3):
		places["stairs%d" % i] = flights[i].get_center()
	print("%s at %s, stairs %s" % [words[1], places, flights])
	for step in (words[3] if words.size() > 3 else "0246").split("", false):
		world.view.step = int(step)
		world.view._lay(int(step))
		for place: String in places:
			world.player.position = Level.middle(places[place])
			await _frames(40)
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%s_%s.jpg" % [folder, place, step], 0.88)
	errors.report()
	Bot.release_all()
	quit()


func _frames(count: int) -> void:
	for i in count:
		await physics_frame
