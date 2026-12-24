extends SceneTree
## Checks sound.gd in silence: without a sound card everything is still mixed, so the mix itself can be measured.
## Nothing here looks at the clock on the wall: sound.gd's own time is wound on by hand, and the mix is measured by what
## has come out of it, however long that takes. Only a sound that has to end by itself is waited for.
##   godot --headless --path . -s tests/test_sound.gd

const Bot := preload("res://tests/bot.gd")
const Sound := preload("res://sound.gd")
const View := preload("res://view.gd")
const Level := preload("res://level.gd")

var failures := 0
var passed := 0
var capture := AudioEffectCapture.new()


func _initialize() -> void:
	_run()


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failures += 1
		print("FAIL  " + what)


## Winds sound.gd's own time on.
func wind(seconds: float) -> void:
	for i in maxi(1, roundi(seconds / 0.05)):
		Sound._hub._process(minf(seconds, 0.05))


## Waits until something has happened, on a slow computer for as long as a minute.
func until(happened: Callable) -> bool:
	var began := Time.get_ticks_msec()
	while not happened.call():
		if Time.get_ticks_msec() - began > 60000:
			return false
		await process_frame
		wind(0.05)
	return true


## The next frames out of the mix.
func mixed(frames: int) -> PackedVector2Array:
	await until(func(): return capture.get_frames_available() >= frames)
	return capture.get_buffer(frames)


## Loudness left and right in dB of the first third of a second of a sound, from where it begins.
func heard(id: String, at: Variant) -> Vector2:
	await quiet()
	var silent := false
	while not silent:
		capture.clear_buffer()
		silent = Array(await mixed(4096)).all(func(frame): return frame.length() < 0.0001)
	Sound._last_time.erase(id)
	Sound.play(id, at)
	wind(0.02)
	var sum := Vector2.ZERO
	var count := 0
	for tries in 200:
		for frame in await mixed(1024):
			if count > 0 or frame.length() > 0.0005:
				sum += frame * frame
				count += 1
		if count > 14000:
			break
	sum /= maxf(count, 1.0)
	return Vector2(linear_to_db(sqrt(sum.x) + 1e-6), linear_to_db(sqrt(sum.y) + 1e-6))


func quiet() -> void:
	for voice in Sound._hub.voices.duplicate():
		Sound._hub._end(voice)
	await process_frame


func ids() -> Array:
	return Sound._hub.voices.map(func(voice): return voice.id)


## The same drum three times, so that one take or pitch does not decide.
func drum(at: Vector2) -> Vector2:
	var total := Vector2.ZERO
	for i in 3:
		total += (await heard("drum_beat", at)) / 3.0
	return total


## Does each of these things, and looks whether its sound is asked for.
func expect(what: String, world: Node2D, steps: Array) -> void:
	for i in 4:
		Sound.follow(world)
	for step in steps:
		Sound._wanted.clear()
		Sound._last_time.clear()
		step[0].call()
		for i in 4:
			Sound.follow(world)
		var asked := Sound._wanted.map(func(wish): return wish.id)
		check(step[1] in asked, "%s: %s, got %s" % [what, step[1], asked])
	Sound._wanted.clear()


## The Count is beaten: he groans, sinks, his hat follows, a held breath, and with the daylight the music.
func the_end(world: Node2D) -> void:
	if world.get("farewell") == null:
		print("NOT CHECKED: the Count's end, world.gd has no farewell")
		return
	var at := func(seconds: float): world.farewell = maxf(world.FAREWELL_TIME - seconds, 0.0)
	world.over = ""
	Sound.follow(world)
	world.over = "won"
	at.call(0.0)
	Sound.follow(world)
	check(Sound._tracks.music == "" and Sound._hub._music_fade < 0.5, "the fight's music is gone at the last blow")
	expect("the Count's end", world, [[at.bind(1.52), "count_sinks"], [at.bind(2.47), "count_hat_pops"], [at.bind(3.12), "count_hat_lands"]])
	check(Sound._tracks.music == "" and Sound._tracks.ambience == "", "a held breath")
	wind(1.0)
	expect("the Count's end", world, [[at.bind(3.77), "warm_light"]])
	check(Sound._tracks.music == "music_victory", "the music comes with the light")
	wind(0.5)
	var tune = Sound._hub.decks.filter(func(deck): return deck.id == "music_victory")[0].node
	at.call(5.6)
	for i in 3:
		Sound.follow(world)
		wind(1.0)
	check(Sound._tracks.music == "music_victory" and is_instance_valid(tune) and Sound._hub.decks.any(func(deck): return deck.node == tune), "and goes on when the page opens")
	world.over = ""
	Sound.follow(world)
	world.over = "won"
	at.call(1.6)
	Sound.follow(world)
	wind(0.05)
	at.call(5.6)
	Sound.follow(world)
	check(Sound._tracks.music == "music_victory" and Sound._hub.voices.all(func(voice): return voice.id != "count_sinks" or voice.leaving), "skipped: music at once, and he is quiet")


## How loud each layer of the music is, and that both have come equally far.
func layers() -> Array:
	return Sound._hub.decks.filter(func(deck): return deck.kind == "music")[-1].layers


## Plays dead in a world with vermin walking past, during a boss fight, and just for a moment.
func plays_dead(world: Node2D, number: int) -> void:
	var here := "playing dead in world %d: " % number
	world.boss.awake = false
	world.player.lying = false
	Sound.follow(world)
	wind(4.0)  # until the tune before is gone
	await process_frame
	var deck: Dictionary = Sound._hub.decks.filter(func(one): return one.kind == "music")[-1]
	check(Sound._hub.decks.filter(func(one): return one.kind == "music").size() == 1 and deck.layers == [1.0, 1.0], here + "standing, everybody plays: %s" % str(deck.layers))
	world.player.lying = true
	Sound.follow(world)
	wind(0.3)
	check(deck.layers[0] == 1.0 and deck.layers[1] > 0.7 and deck.layers[1] < 0.8, here + "just for a moment is only a dip: %s" % str(deck.layers))
	wind(1.0)
	check(deck.layers[0] == 1.0 and deck.layers[1] == 0.0, here + "the band has stopped, bass and room have not: %s" % str(deck.layers))
	check(deck.node.stream.get_sync_stream_volume(1) <= -79.0 and deck.node.stream.get_sync_stream_volume(0) == 0.0, here + "and so it is mixed")
	check(Sound._tracks.ambience == "ambience_" + Sound.AMBIENCES[number - 1], here + "the ambience stays")
	# somebody walks past, and it is nobody's step but theirs
	var others: Array = world.enemies.duplicate()
	var foe: Node2D = world.spawn("turnip", world.player.position + Vector2(150, 0))
	var wasp: Node2D = world.spawn("wasp", world.player.position + Vector2(-150, 0))
	world.enemies.assign([foe, wasp])
	Sound._hub._prowling.clear()
	Sound._wanted.clear()
	Sound.follow(world)
	var steps := []
	for i in 60:
		foe.position.y += 4.0
		wasp.position.y += 4.0
		Sound.follow(world)
		for wish in Sound._wanted:
			if str(wish.id).begins_with("prowl_"):
				steps.append(wish.at)
		Sound._wanted.clear()
	check(steps.size() in [5, 6, 7] and steps.all(func(at): return at.x > world.player.position.x), here + "a turnip's footsteps, from where it walks, and no wasp's: %d" % steps.size())
	foe.position = world.player.position + Vector2(Sound.PROWL + 200.0, 0)
	var asked := func() -> bool:
		Sound._wanted.clear()
		for i in 40:
			foe.position.y += 4.0
			Sound.follow(world)
		return Sound._wanted.any(func(wish): return str(wish.id).begins_with("prowl_"))
	check(not asked.call(), here + "far away nobody walks")
	foe.position = world.player.position + Vector2(100, 0)
	world.player.lying = false
	check(not asked.call(), here + "and on your feet you do not hear them")
	Sound.follow(world)
	wind(0.4)
	check(deck.layers[1] > 0.4 and deck.layers[1] < 0.6, here + "getting up, the band comes back: %s" % str(deck.layers))
	wind(0.5)
	check(deck.layers == [1.0, 1.0] and is_instance_valid(deck.node) and deck.node.playing, here + "all of it, and nothing started over")
	# in a fight with a boss the layers belong to the boss
	world.boss.awake = true
	world.boss.broken = false
	Sound.follow(world)
	wind(4.0)
	var fight := layers().duplicate()
	world.player.lying = true
	check(not asked.call(), here + "no footsteps in a boss fight")
	wind(2.0)
	check(layers() == fight and fight.any(func(level): return level > 0.0), here + "a boss does not stop the band for you: %s" % str(fight))
	world.boss.broken = true
	Sound.follow(world)
	wind(2.0)
	check(layers() != fight, here + "and the second half still begins while you lie there")
	world.boss.awake = false
	Sound.follow(world)
	wind(0.05)
	check(layers()[1] == 0.0, here + "a tune that begins while you lie there begins without the band")
	world.boss.broken = false
	world.boss.awake = true
	world.player.lying = false
	foe.free()
	wasp.free()
	world.enemies.assign(others)
	Sound._wanted.clear()


## Every world tune, mixed as the game does it, against its two layers read one by one: they must never drift apart,
## also not where the tune begins again.
func in_step() -> void:
	for number in 4:
		var info: Dictionary = Sound.list["music_world_%d" % (number + 1)]
		var parts: Array = info.takes.map(func(take): return load("res://sound/" + take))
		check(parts[0].get_length() == parts[1].get_length(), "both layers of world %d are equally long: %s" % [number + 1, parts[0].get_length() - parts[1].get_length()])
		var both := AudioStreamSynchronized.new()
		both.stream_count = 2
		for i in 2:
			both.set_sync_stream(i, parts[i])
		for start: float in [0.0, parts[0].get_length() - 0.5]:  # the second one goes over the seam, twice as long as what is left
			var players := [both, parts[0], parts[1]].map(func(stream): return stream.instantiate_playback())
			for player in players:
				player.start(start)
			var worst := 0.0
			var loud := 0.0
			for i in 24:
				var sound := players.map(func(player): return player.mix_audio(1.0, 2048))
				for k in 2048:
					worst = maxf(worst, (sound[0][k] - sound[1][k] - sound[2][k]).length())
					loud = maxf(loud, sound[0][k].length())
			check(loud > 0.02 and worst < 0.0001, "world %d from %.1f s: the layers stay in step, off by %.6f of %.3f" % [number + 1, start, worst, loud])


func _run() -> void:
	check(Sound.off, "off in tests and without a sound card")
	Sound.play("no_such_sound")
	Sound.music("title")
	check(Sound._hub == null and Sound.list.is_empty(), "off means nothing is even read")
	var began := Time.get_ticks_usec()
	for i in 100000:
		Sound.play("dash", Vector2.ZERO)
	print("off: %.3f microseconds a call" % ((Time.get_ticks_usec() - began) / 100000.0))

	Sound.off = false
	capture.buffer_length = 10.0
	AudioServer.add_bus_effect(0, capture)
	Sound.play("menu_move")
	for i in 3:
		await process_frame
	Sound._hub.set_process(false)  # from here on by hand
	wind(0.05)
	check(Sound._hub.is_inside_tree() and Sound._last_time.has("menu_move"), "sets itself up, and the very first sound is played")

	var files := {}
	for id: String in Sound.list:
		for file: String in Sound.list[id].takes:
			files[file] = files.get(file, false) or Sound.list[id].loop
	for file: String in files:
		var stream = load("res://sound/" + file)
		check(stream != null, "%s loads" % file)
		if file.ends_with(".ogg") and stream != null:
			check(stream.loop == files[file], "%s loops: %s" % [file, files[file]])

	Sound.play("no_such_sound")
	Sound.play("no_such_sound")
	Sound.hold("no_such_loop")
	Sound.music("no_such_tune")
	check(Sound._warned.size() == 3 and Sound._tracks.music == "", "a missing name is noted once and changes nothing")

	var last := -1
	var twice := 0
	for i in 60:
		var take: int = Sound._hub._choose("step_earth", Sound.list.step_earth)
		twice += int(take == last)
		last = take
	check(twice == 0, "no take twice in a row")
	var ticks := range(4).map(func(_i): return Sound._hub._choose("clock_tick", Sound.list.clock_tick))
	check(ticks == [0, 1, 0, 1], "tick and tock take turns %s" % str(ticks))

	await quiet()
	for i in 5:
		Sound.play("turnip_die", Vector2(i, 0))
		wind(0.05)
	check(ids().count("turnip_die") == 3, "at most max_at_once: %d" % ids().count("turnip_die"))
	await quiet()
	Sound.play("dash")
	Sound.play("dash")
	wind(0.05)
	check(ids().count("dash") == 1, "the same sound twice in one frame is heard once")
	await quiet()
	for i in 200:
		Sound.play(Sound.list.keys()[i], Vector2.ZERO)
	wind(0.05)
	check(Sound._hub.voices.filter(func(voice): return not voice.warning).size() <= Sound.CROWD, "a crowd stays a crowd: %d voices" % Sound._hub.voices.size())
	Sound.play("beetle_windup", Vector2.ZERO)
	wind(0.05)
	check("beetle_windup" in ids(), "a warning always gets in")

	# far and near, left and right, whichever way the view is turned
	await quiet()
	root.canvas_transform = Transform2D(0.0, Vector2(root.get_visible_rect().size) / 2.0)
	Sound._hub.ears = Vector2.ZERO
	View.set_turn(0.0)
	var level := await drum(Vector2.ZERO)
	check(absf(level.x - level.y) < 0.6, "in front of you: both ears alike %s" % level)
	var side := await drum(Vector2(300, -300))
	check(side.y - side.x > 3.0, "to the right it is louder on the right %s" % side)
	View.set_turn(PI)
	var other := await drum(Vector2(300, -300))
	check(other.x - other.y > 3.0, "with the view turned round it is on the left %s" % other)
	View.set_turn(0.0)
	var away := await drum(Vector2(800, 0))
	check(level.x - maxf(away.x, away.y) > 12.0, "far away it is much fainter %s" % away)
	var plain := await heard("drum_beat", null)
	check(absf(plain.x - level.x) < 2.0, "a place in front of you changes nothing %s" % plain)
	await quiet()
	Sound.play("drum_beat", Vector2(1200, 0))
	wind(0.05)
	check("drum_beat" not in ids(), "beyond hearing it is not played")
	for i in 10:
		Sound.hold("widow_weeping", Vector2(200, 0))
		wind(0.05)
	check(Sound._hub.decks.size() == 1, "a held loop plays")
	wind(1.0)
	check(Sound._hub.decks.is_empty(), "and ends by itself")

	# a warning in the noise of a fight
	for id in ["shovel_hit_turnip", "turnip_die", "shell_land"]:
		Sound.play(id, Vector2(60, 0))
	Sound.play("grub_windup", Vector2(900, 0))
	wind(0.25)
	var warning = Sound._hub.voices.filter(func(voice): return voice.warning)
	check(not warning.is_empty() and warning[0].node.volume_db >= Sound.list.grub_windup.volume_db + Sound.CENTRE_DB + Sound.WARNING_DB - 0.01, "a far warning keeps its floor")
	check(Sound._hub.duck > 0.9, "and the rest steps back")

	await quiet()
	Sound.music("world_1")
	wind(0.4)
	check(Sound._hub.decks.size() == 1 and Sound._hub.decks[0].node.playing, "music plays")
	var tune = Sound._hub.decks[0].node
	Sound.music("")
	wind(0.3)
	check(is_instance_valid(tune), "it fades")
	wind(1.8)
	await process_frame
	check(not is_instance_valid(tune), "and is gone after that")
	paused = true
	Sound.play("turnip_windup", Vector2.ZERO)
	Sound.play("turnip_windup", Vector2.ZERO, 1.0, 5.0)
	Sound.play("menu_pause")
	wind(0.05)
	check(await until(func(): return "menu_pause" not in ids()), "the menu does not wait while the game is paused")
	check("turnip_windup" in ids() and Sound._wanted.size() == 1 and Sound._wanted[0].wait == 5.0, "a warning does, and so does one still to come")
	paused = false
	Sound._wanted.clear()
	check(await until(func(): return "turnip_windup" not in ids()), "and it goes on after that")

	# a real run: what follow() hears by itself
	var world: Node2D = Bot.open(self)
	check(world.get_script() != null and world.has_method("start"), "the world itself runs")
	var worlds_checked := 0
	for strata in 4:
		world.progress.keys.assign(["duke", "widow", "morell"])
		world.progress.strata = strata
		world.start(11)
		Sound._last_time.clear()
		var bot := Bot.new()
		for i in 240:
			bot.step(world)
			Sound.follow(world)
			wind(1.0 / 60.0)
			await physics_frame
		check(Sound._tracks.music == "music_world_%d" % (strata + 1) and Sound._tracks.ambience == "ambience_" + Sound.AMBIENCES[strata], "music and ambience of world %d" % (strata + 1))
		check(Sound._last_time.keys().any(func(id): return id.begins_with("step_")), "footsteps in world %d" % (strata + 1))
		if strata == 2:
			check(Sound._last_time.has("drum_beat"), "the drill drum beats")
		expect("what follow() hears in world %d" % (strata + 1), world, [
			[func(): world.player.lying = true, "play_dead"], [func(): world.player.lying = false, "get_up"], [func(): world.player.bloated = true, "satchel_full"],
			[func(): world.player.dash_left = 0.1, "dash"], [func(): world.player.mutations.append("claw"), "sprout"], [func(): world.seals += 1, "wax_seal"],
			[func(): world.player.spraying = true, "spray"], [func(): world.banner = "Somewhere new", "place_found"],
			[func(): world.level.places[1].state = "open", "seal_stone"],
			[func(): world.level.set_tile(world.level.places[1].doors[0], Level.FLOOR), "gate_open"],
			[func(): world.gerald.mode = "lie", "gerald_saucer"], [func(): world.gerald._switch("offended"), "gerald_hat_pops_off"], [func(): world.gerald.clock = 1.0, "gerald_hm"],
			[func(): world.boss.awake = true, world.boss.kind + "_entrance"]])
		var spot: Vector2 = world.player.position + Vector2(50, 0)
		world.geysers.append({"pos": spot, "phase": fposmod(-world.time, world.GEYSER_CYCLE)})
		world.watchers.append({"pos": spot, "turn": 0.0, "lit": 0.0, "out": 0.0})
		expect("a lantern on a geyser's spot in world %d" % (strata + 1), world, [
			[func(): world.watchers[-1].lit = 0.2, "lantern_notice"], [func(): world.geysers[-1].phase = fposmod(-world.time - 0.05, world.GEYSER_CYCLE), "geyser_burst"]])
		var foe: Node2D = world.spawn("beetle", world.player.position + Vector2(60, 0))
		expect("vermin in world %d" % (strata + 1), world, [
			[func(): foe.alert = true, "beetle_notice"], [func(): foe.windup_left = 0.5, "beetle_windup"], [func(): foe.windup_left = 0.0, "beetle_attack"],
			[func(): foe.dazed = false; Sound.hit(foe, true), "beetle_shell"], [func(): foe.dazed = true; Sound.hit(foe, true), "shovel_hit_turnip"]])
		for mode: String in Sound.MODES[world.boss.kind]:
			world.boss.mode = mode
			world.boss.clock = 0.5
			expect("mode " + mode, world, [[func(): Sound.mode(world.boss), Sound.MODES[world.boss.kind][mode]]])
		check(Sound._tracks.music == "music_boss_" + world.boss.kind, "music of " + world.boss.kind)
		world.boss.broken = true
		Sound.follow(world)
		check(Sound._tracks.music.ends_with("_half"), "and of the second half")
		await plays_dead(world, strata + 1)
		worlds_checked += 1
	check(worlds_checked == 4, "all four worlds were run")
	world.boss = null
	world.progress.strata = 2  # from the last one there is no way down
	world.remains = {"pos": Vector2.ZERO, "boss": "widow"}
	expect("the way down", world, [
		[func(): world.descent = world.GRAB_TIME + 1.0, "floor_crack"], [func(): world.descent = world.GRAB_TIME - 1.3, "grab_morell"], [func(): world.descent = world.GRAB_TIME - 3.1, "yanked"],
		[func(): world.descent = world.GRAB_TIME - 3.5, "hat_drops_in"], [func(): world.descent = world.GRAB_TIME - 3.95, "hat_taken"], [func(): world.over = "descended", "long_fall"]])
	for boss: String in Sound.GRABS:
		var hand: String = Sound.GRABS[boss]
		world.over = ""
		world.remains.boss = boss
		world.descent = world.GRAB_TIME - Sound.REACHES[hand] + 0.02
		expect("the hand after " + boss, world, [[func(): world.descent -= 0.04, hand]])
	world.over = "descended"
	Sound.follow(world)
	check(Sound._tracks.ambience == "between_worlds" and Sound._tracks.music == "music_between", "in between")
	var shrugs := {}
	for i in 12:
		world.over = "won" if i % 2 else "lost"
		Sound.follow(world)
		wind(4.0)
		for deck in Sound._hub.decks:
			shrugs[deck.node.stream.resource_path.get_file()] = true
	the_end(world)
	world.over = "won"
	Sound.follow(world)
	Sound.music("credits")
	Sound.follow(world)
	check(Sound._tracks.music == "music_credits", "the finished run does not talk over the credits")
	wind(4.0)
	Sound.music("encore")
	Sound.follow(world)
	wind(2.0)
	var last_bar = Sound._hub.decks.filter(func(deck): return deck.id == "music_encore")
	check(Sound._tracks.music == "music_encore" and last_bar.size() == 1 and last_bar[0].node.playing and last_bar[0].level == 1.0, "nor over the encore")
	in_step()
	Sound.music("title")
	check(shrugs.size() == 4, "one victory, and three ways to shrug at a death: %s" % str(shrugs.keys()))
	Bot.release_all()
	Sound._hub.queue_free()
	world.queue_free()
	await process_frame
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d SOUND CHECKS PASSED" % passed)
	quit(1 if failures else 0)
