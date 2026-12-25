extends SceneTree
## Records the listening clip "last words, a thinner band, records, the encore and Gerald" from the game's own mix, in silence. The mix is the clock.
##   godot --headless --path . -s sound_source/reel8.gd -- <file for the raw sound>
const Bot := preload("res://tests/bot.gd")
const Sound := preload("res://sound.gd")
const View := preload("res://view.gd")
const Ledger := preload("res://ledger.gd")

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


func pass_by(seconds: float) -> void:
	var end := time + seconds
	while time < end:
		await step()


func note(what: String) -> void:
	print("%d:%02d  %s" % [int(time) / 60, int(time) % 60, what])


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
	var angle := 0.0
	var before := 1.0
	note("The Loam Grotto in good health")
	while time < 38.0:
		var delta := await step()
		angle += delta * 240.0 / 150.0
		world.player.position = around + Vector2.from_angle(angle) * 150.0
		var share: float = 1.0 if time < 5.0 or time > 27.0 else 0.24 if time < 10.0 else 0.15 if time < 15.0 else 0.06
		if share != before:
			note("health at %d%%" % roundi(share * 100.0))
			before = share
		world.player.hp = world.player.max_hp() * share
		root.canvas_transform = Transform2D(0.0, Vector2(root.get_visible_rect().size) / 2.0 - View.iso(world.player.position))
		Sound.follow(world)
	world.free()  # the page over it goes on asking for its music otherwise
	Sound.music("")
	await pass_by(2.0)
	for i in 4:
		Sound.music("boss_" + Sound.RECORDS[i] + "_half")
		Sound.ambience("ambience_" + Sound.AMBIENCES[i])
		await pass_by(3.5)
		note("the last words of the %s, as in the game" % Sound.RECORDS[i])
		Sound._last_take["last_words_" + Sound.RECORDS[i]] = 1  # the first way now
		Sound.play(Sound.RECORDS[i] + "_defeat")
		Sound.say("last_words_" + Sound.RECORDS[i])
		if i == 3:
			Sound._hub._music_fade = 0.35
		Sound.music("")
		await pass_by(8.5)
		Sound._hub._music_fade = Sound.FADES.music
	Sound.ambience("")
	await pass_by(1.5)
	for i in 4:
		note("the other way the %s says it, alone" % Sound.RECORDS[i])
		Sound._last_take["last_words_" + Sound.RECORDS[i]] = 0
		Sound.say("last_words_" + Sound.RECORDS[i])
		await pass_by(6.8)
	Ledger._counts = {"beat_duke": 1.0, "beat_widow": 1.0, "beat_morell": 1.0, "beat_count": 1.0}
	note("the title's own tune")
	Sound.music("title")
	await pass_by(8.0)
	for boss: String in Sound.RECORDS:
		note("the record of the " + boss)
		Sound.put_on(boss)
		await pass_by(14.0)
	Ledger._counts = {}
	Ledger.record = ""
	Sound.music("")
	await pass_by(3.0)
	Sound.music("credits")
	await step()
	Sound._hub.decks[-1].node.seek(62.0)
	note("the end of the credits")
	await pass_by(10.8)
	Sound.music("encore")
	note("the encore")
	await pass_by(12.0)
	Sound.music("world_1")
	Sound.ambience("ambience_grotto")
	await pass_by(4.0)
	note("Gerald hums, with the band playing")
	Sound.hum(true)
	await pass_by(20.0)
	Sound.hum(false)
	Sound.music("")
	await pass_by(2.5)
	note("Gerald hums, all of it, only the grotto around him")
	Sound.hum(true)
	await pass_by(34.0)
	Sound.hum(false)
	Sound.ambience("")
	await pass_by(2.5)
	note("the end")
	out.close()
	quit()
