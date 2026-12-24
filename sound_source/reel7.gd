extends SceneTree
## Records the listening clip "playing dead, and the encore" from the game's own mix, in silence. The mix is the clock.
##   godot --headless --path . -s sound_source/reel7.gd -- <file for the raw sound>
const Bot := preload("res://tests/bot.gd")
const Sound := preload("res://sound.gd")
const View := preload("res://view.gd")

var capture := AudioEffectCapture.new()
var out: FileAccess
var time := 0.0
var world: Node2D
var around: Vector2


func _initialize() -> void:
	_run()


## Goes on by as much as has been mixed since.
func step() -> float:
	while capture.get_frames_available() < 256:
		await process_frame
	var frames := capture.get_buffer(mini(capture.get_frames_available(), 1024))
	for frame in frames:
		out.store_float(frame.x)
		out.store_float(frame.y)
	var delta := frames.size() / AudioServer.get_mix_rate()
	time += delta
	Sound._hub._process(delta)
	return delta


func _run() -> void:
	Sound.off = false
	out = FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	for i in 3:
		await process_frame
	world = Bot.open(self)
	await process_frame
	world.progress.strata = 0
	world.start(11)
	world.process_mode = Node.PROCESS_MODE_DISABLED  # everybody goes where this script puts them
	world.gerald = null
	world.enemies.assign([])
	for i in 3:
		await process_frame
	around = world.player.position
	Sound.follow(world)
	for i in 5:
		await process_frame
	Sound._hub.set_process(false)
	capture.buffer_length = 10.0
	AudioServer.add_bus_effect(0, capture)
	capture.clear_buffer()
	var turnip: Node2D = null
	var beetle: Node2D = null
	var angle := 0.0
	while time < 37.0:
		var delta := await step()
		if time < 9.0 or time > 27.5:
			angle += delta * 240.0 / 150.0
			world.player.position = around + Vector2.from_angle(angle) * 150.0
		if turnip == null and time > 9.0:
			world.player.lying = true
			print("%.1f lies down" % time)
			turnip = world.spawn("turnip", world.player.position + Vector2(420, -330))
			beetle = world.spawn("beetle", world.player.position + Vector2(-480, 200))
			world.enemies.assign([turnip, beetle])
		if turnip != null and time < 27.0:
			turnip.position += Vector2(-420, 390).normalized() * 72.0 * delta
			beetle.position += Vector2(480, -60).normalized() * 50.0 * delta
		if time > 27.0 and world.player.lying:
			world.player.lying = false
			print("%.1f gets up" % time)
			world.enemies.assign([])
		root.canvas_transform = Transform2D(0.0, Vector2(root.get_visible_rect().size) / 2.0 - View.iso(world.player.position))
		Sound.follow(world)
	world.free()  # the page over it goes on asking for its music otherwise
	Sound.music("")
	Sound.ambience("")
	while time < 40.0:
		await step()
	Sound.music("credits")
	await step()
	var start := 57.0
	Sound._hub.decks[-1].node.seek(start)
	print("%.1f the end of the credits" % time)
	while time < 40.0 + 72.8 - start:
		await step()
	Sound.music("encore")
	print("%.1f the encore begins" % time)
	while time < 40.0 + 72.8 - start + 12.0:
		await step()
	print("%.1f end" % time)
	out.close()
	quit()
