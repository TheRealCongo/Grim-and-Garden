extends SceneTree
## Checks sound.gd in silence: without a sound card everything is still mixed, so the mix itself can be measured.
## Nothing here looks at the clock on the wall: sound.gd's own time is wound on by hand, and the mix is measured by what
## has come out of it, however long that takes. Only a sound that has to end by itself is waited for.
##   godot --headless --path . -s tests/test_sound.gd

const Bot := preload("res://tests/bot.gd")
const Sound := preload("res://sound.gd")
const View := preload("res://view.gd")
const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")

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


## Stubborn Mold catches one killing blow after the other: the next sound takes the place of the last, and never sounds like it.
func mold() -> void:
	var holds: Dictionary = Sound.list.get("mold_holds", {})
	var tears: Dictionary = Sound.list.get("mold_tears", {})
	check(not holds.is_empty() and not tears.is_empty(), "Stubborn Mold has a sound for holding and one for the last time")
	if holds.is_empty() or tears.is_empty():
		return
	check(holds.takes.size() >= 3 and tears.takes.size() >= 3 and not holds.has("from") and not tears.has("from"), "both have several takes, and begin at their beginning")
	check(holds.seconds / holds.pitch[0] <= 1.0 and tears.seconds / tears.pitch[0] <= 1.05, "even at its slowest it is over within 1.0 s, the last one within 1.05 s: %.2f and %.2f" % [holds.seconds / holds.pitch[0], tears.seconds / tears.pitch[0]])
	check(not holds.get("warning", false) and not tears.get("warning", false), "neither pushes the warnings aside")
	await makes_room(holds)
	await quiet()
	var before := ""
	for id: String in ["mold_holds", "mold_holds", "mold_holds", "mold_tears"]:
		Sound.play("hurt")
		Sound.play(id)
		wind(0.05)
		var here: Array = Sound._hub.voices.filter(func(voice): return voice.id.begins_with("mold_"))
		var now: Array = here.filter(func(voice): return not voice.leaving)
		check(now.size() == 1 and now[0].id == id and now[0].node.volume_db == float(Sound.list[id].volume_db), "%s after 0.2 s: only the new one stays, at its full volume" % id)
		check(here.all(func(voice): return voice == now[0] or voice.node.volume_db <= -9.0), "and what was still going is on its way out: %s" % str(here.map(func(voice): return voice.node.volume_db)))
		check("hurt" in ids(), "the blow itself is heard as well")
		check(now[0].node.stream.resource_path != before, "and it is another take")
		before = now[0].node.stream.resource_path
		wind(0.15)
		check(Sound._hub.voices.filter(func(voice): return voice.id.begins_with("mold_") and voice.node.volume_db > -35.0).size() == 1, "nothing piles up before the next one")
	await quiet()
	Sound.play("mold_holds")
	Sound.play("mold_tears")
	wind(0.05)
	check(Sound._hub.voices.filter(func(voice): return not voice.leaving).map(func(voice): return voice.id) == ["mold_tears"], "two killing blows in one frame: the last one is what you hear")
	for id: String in ["mold_holds", "mold_tears"]:
		for late: bool in [false, true]:  # Gerald walks in in the frame of the blow, or a moment after it
			await quiet()
			Sound.play("count_slam")
			Sound.play(id)
			if late:
				wind(0.05)
			var visit := Visit.new()
			visit.stage = "walk"
			Sound._hub._interrupted(visit)
			wind(0.05)
			var still: Array = Sound._hub.voices.filter(func(voice): return not voice.leaving).map(func(voice): return voice.id)
			check(id in still and "count_slam" not in still, "the blow that brings Gerald in: %s is still heard, the fight is not: %s" % [id, still])
			Sound._hub._interrupted(null)
			Sound._hub._states.erase("rescue")
			Sound._wanted.clear()
	await quiet()


## For Stubborn Mold everything makes room at once, except the warnings; and three in a row are one dip, not three.
func makes_room(holds: Dictionary) -> void:
	await quiet()
	Sound.music("boss_count_half")
	wind(4.0)
	var deck: Dictionary = Sound._hub.decks.filter(func(one): return one.kind == "music")[-1]
	var usual: float = deck.node.volume_db
	var level := func(id: String) -> float: return Sound._hub.voices.filter(func(voice): return voice.id == id)[-1].node.volume_db - Sound.list[id].volume_db
	for id: String in ["mold_holds", "mold_tears"]:
		await quiet()
		wind(1.0)
		check(absf(deck.node.volume_db - usual) < 0.01, "before it the band plays as always")
		Sound.play("count_slam")
		Sound.play("hurt")
		Sound.play(id)
		wind(0.01)
		check(absf(level.call("hurt") - Sound.ASIDE_DB) < 0.01 and absf(level.call("count_slam") - Sound.ASIDE_DB) < 0.01 and absf(deck.node.volume_db - usual - Sound.ASIDE_DB) < 0.01 and level.call(id) == 0.0,
			"%s: the blow and the band make room in the very same frame, it does not" % id)
		Sound.play("count_windup")
		wind(0.01)
		check(level.call("count_windup") == 0.0, "a warning does not make room for it")
		wind(0.3)
		check(level.call("count_windup") == 0.0 and absf(level.call(id) - Sound.ASIDE_DB) < 0.01 and deck.node.volume_db < usual + Sound.DUCK.Music + 0.01, "but it does for a warning, and so does the band")
	await quiet()
	wind(1.0)
	Sound.play("mold_holds")
	wind(0.1)
	paused = true
	wind(0.6)
	check(Sound._hub.aside == 0.0 and absf(deck.node.volume_db - usual) < 0.01, "a page that opens meanwhile does not keep the band down")
	paused = false
	await quiet()
	wind(1.0)
	check(Sound._hub.aside == 0.0 and absf(deck.node.volume_db - usual) < 0.01, "afterwards all is as it was")
	check(holds.seconds / holds.pitch[1] > 0.8, "three in 1.6 s: the next begins before the last is over")
	var lowest := 0.0
	var highest := -INF
	for i in 3:
		Sound.play("mold_holds")
		for step in 16:
			wind(0.05)
			lowest = minf(lowest, deck.node.volume_db - usual)
			highest = maxf(highest, deck.node.volume_db - usual)
	check(absf(lowest - Sound.ASIDE_DB) < 0.01 and absf(highest - Sound.ASIDE_DB) < 0.01, "and the band stays down for all three, it does not pump: between %.2f and %.2f" % [lowest, highest])
	await quiet()
	Sound.music("")
	wind(3.0)
	await quiet()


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


## A cut is heard once. What festers or burns in it afterwards is not another blow with the shovel, sixty times a second.
func festers(world: Node2D) -> void:
	var foe: Node2D = world.spawn("turnip", world.player.position + Vector2(100, 0))
	foe.alert = true
	for what: String in ["poison", "burn"]:
		foe.poison_left = 0.0
		foe.set(what + "_left", 3.0)
		var hp: float = foe.hp
		Sound._wanted.clear()
		for i in 60:
			foe._tick(1.0 / 60.0)
		check(foe.hp < hp and Sound._wanted.is_empty(), "%s eats at it in silence, got %d sounds in a second" % [what, Sound._wanted.size()])
	Sound._wanted.clear()
	world.enemies.erase(foe)
	foe.free()


## Plays dead in a world with vermin walking past, during a boss fight, and just for a moment.
func plays_dead(world: Node2D, number: int) -> void:
	var here := "playing dead in world %d: " % number
	world.boss.awake = false
	world.player.lying = false
	Sound.follow(world)
	wind(4.0)  # until the tune before is gone
	await process_frame
	var deck: Dictionary = Sound._hub.decks.filter(func(one): return one.kind == "music")[-1]
	check(Sound._hub.decks.filter(func(one): return one.kind == "music").size() == 1 and deck.layers.all(func(level): return level == 1.0), here + "standing, everybody plays: %s" % str(deck.layers))
	world.player.lying = true
	Sound.follow(world)
	wind(0.3)
	check(deck.layers[0] == 1.0 and deck.layers.slice(1).all(func(level): return level > 0.7 and level < 0.8), here + "just for a moment is only a dip: %s" % str(deck.layers))
	wind(1.0)
	check(deck.layers[0] == 1.0 and deck.layers.slice(1).all(func(level): return level == 0.0), here + "the band has stopped, bass and room have not: %s" % str(deck.layers))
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
	var from: float = foe.position.y
	var steps := []
	for i in 60:
		foe.position.y += 4.0
		wasp.position.y += 4.0
		Sound.follow(world)
		for wish in Sound._wanted:
			if str(wish.id).begins_with("prowl_"):
				steps.append(wish.at)
		Sound._wanted.clear()
	# how long a stride is, is drawn each time: so not how many there are, but that none is too short, too long or left out
	var stride: float = 26.0 + foe.stats.radius
	var walked: Array = [from] + steps.map(func(at): return at.y) + [foe.position.y]
	var gaps := range(1, walked.size()).map(func(i): return walked[i] - walked[i - 1])
	check(steps.size() > 2 and gaps.max() < stride * 1.15 + 4.01 and gaps.slice(1, -1).min() > stride * 0.85 - 0.01 and steps.all(func(at): return at.x > world.player.position.x), here + "a turnip's footsteps, from where it walks, and no wasp's: %s" % str(gaps))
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
	check(deck.layers.slice(1).all(func(level): return level > 0.4 and level < 0.6), here + "getting up, the band comes back: %s" % str(deck.layers))
	wind(0.5)
	check(deck.layers.all(func(level): return level == 1.0) and is_instance_valid(deck.node) and deck.node.playing, here + "all of it, and nothing started over")
	thins_out(world, deck, here)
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
	check(layers().slice(1).all(func(level): return level == 0.0), here + "a tune that begins while you lie there begins without the band")
	world.boss.broken = false
	world.boss.awake = true
	world.player.lying = false
	foe.free()
	wasp.free()
	world.enemies.assign(others)
	Sound._wanted.clear()


## The band leaves one by one as your health runs out, and comes back when you are healed.
func thins_out(world: Node2D, deck: Dictionary, here: String) -> void:
	var player: Node2D = world.player
	var whole: float = player.hp
	var others: int = deck.layers.size() - 2
	var playing := func() -> int: return deck.layers.filter(func(level): return level > 0.0).size()
	var settle := func(share: float) -> int:
		player.hp = player.max_hp() * share
		Sound.follow(world)
		wind(7.0)
		return playing.call()
	check(settle.call(0.26) == others + 2, here + "a quarter of your health: still everybody")
	var seen := []
	for share in [0.24, 0.2, 0.16, 0.12, 0.08, 0.02]:
		seen.append(settle.call(share))
	var sorted := seen.duplicate()
	sorted.sort()
	sorted.reverse()
	check(seen == sorted and seen[0] == others + 1 and seen[-1] == 2 and deck.layers[0] == 1.0 and deck.layers[1] == 1.0, here + "they leave one by one, down to the bones and the bass string: %s" % str(seen))
	player.lying = true
	Sound.follow(world)
	wind(1.5)
	check(playing.call() == 1 and deck.layers[0] == 1.0, here + "playing dead, nearly dead: only the bass and the room")
	player.lying = false
	Sound.follow(world)
	wind(1.5)
	check(playing.call() == 2, here + "and up again only the bones come back")
	check(settle.call(1.0) == others + 2 and deck.layers.all(func(level): return level == 1.0), here + "healed: everybody is back")
	# one hard blow: they still go one after the other, not all at once
	player.hp = player.max_hp() * 0.01
	Sound.follow(world)
	wind(0.5)
	check(deck.layers[-1] < 0.7 and deck.layers[-2] == 1.0, here + "after one hard blow the first leaves alone: %s" % str(deck.layers))
	settle.call(1.0)
	player.hp = whole
	Sound.follow(world)


## The four who have something to say, and that the music lets them.
func last_words(world: Node2D) -> void:
	world.over = ""
	world.descent = 0.0
	world.boss = null
	check(Sound.say("last_words_nobody") == 0.0 and Sound._wanted.is_empty(), "no voice, no sound, and no complaint")
	for boss: String in Sound.RECORDS:
		await quiet()
		Sound.follow(world)
		wind(3.0)
		var before: float = Sound._hub.decks[-1].node.volume_db
		var seconds := Sound.say("last_words_" + boss)
		Sound.play("drum_beat")
		wind(0.05)
		check("last_words_" + boss not in ids() and Sound._hub.hush == 0.0, "first the blow, then the words of " + boss)
		wind(Sound.list["last_words_" + boss].wait)
		Sound.play("drum_beat")
		wind(0.3)
		check(Sound._hub.voices.filter(func(voice): return voice.id == "drum_beat").all(func(voice): return voice.node.volume_db < voice.db + Sound.SPEECH_DB + 0.01), "everything else steps back for " + boss)
		check(seconds > 3.0 and seconds < 7.5 and "last_words_" + boss in ids() and Sound.list["last_words_" + boss].takes.size() == 1, "%s speaks for %.1f s" % [boss, seconds])
		check(absf(Sound._hub.decks[-1].node.volume_db - before - Sound.SPEECH_DB) < 0.01 and Sound._hub.voices.filter(func(voice): return voice.speech)[0].node.volume_db == 0.0, "the music steps back for " + boss)
		await quiet()
		wind(1.0)
		check(absf(Sound._hub.decks[-1].node.volume_db - before) < 0.01, "and comes back after " + boss)


## Gerald, wherever he is.
func hums(world: Node2D) -> void:
	world.over = ""
	world.gerald.mode = "idle"
	world.player.position = world.gerald.pos + Vector2(80, 0)
	var hum := func() -> Array: return Sound._hub.decks.filter(func(deck): return deck.id == "gerald_hum" and deck.level > 0.0)
	var listen := func(seconds: float) -> void:
		for i in roundi(seconds / 0.1):
			Sound.follow(world)
			wind(0.1)
	Sound.hum(true)
	listen.call(1.0)
	check(hum.call().size() == 1 and hum.call()[0].at == world.gerald.pos and hum.call()[0].node.bus == "Effects", "Gerald hums, from where he sits")
	check(Sound._hub.murmur == 1.0 and Sound._hub.decks.filter(func(deck): return deck.kind == "music")[-1].node.volume_db <= Sound.HUM_DB, "and the band is polite about it")
	world.gerald.mode = "offended"
	listen.call(1.0)
	check(hum.call().is_empty(), "not while he is offended")
	world.gerald.mode = "idle"
	listen.call(1.0)
	check(hum.call().size() == 1, "then he thinks better of it")
	Sound.hum(false)
	listen.call(1.0)
	check(hum.call().is_empty(), "until he is told to stop")
	wind(1.0)
	Sound.hum(true)
	wind(1.0)
	check(hum.call().size() == 1 and hum.call()[0].at == null, "and at the title he has no place")
	Sound.hum(false)
	wind(1.5)


## Waits until so many blocks have been mixed. The mixer has a thread of its own: a pause takes effect with its next block, and until
## then the playing position still moves, by up to a block. No frame may pass meanwhile: in it the hud would follow the real world.
func blocks_mixed(blocks: int) -> void:
	for i in blocks:
		var last := AudioServer.get_time_since_last_mix() - Time.get_ticks_usec() / 1e6
		while absf(AudioServer.get_time_since_last_mix() - Time.get_ticks_usec() / 1e6 - last) < 0.002:
			OS.delay_msec(1)


## A stand-in for him with nothing but a tank on his back.
class Brewer:
	extends Node2D
	var tea := 2.0
	var brewing := false
	var lying := false
	func tea_max() -> float:
		return 4.0


## It drips into the tank while he brews, unevenly, and is heard to get full once.
func tank() -> void:
	await quiet()
	var hub: Node = Sound._hub
	var kept: Dictionary = hub._states
	hub._states = {}
	var him := Brewer.new()
	var drops: Array[float] = []
	var pitches: Array[float] = []
	var full := [0]
	var lives := func(seconds: float) -> void:
		for i in roundi(seconds / 0.02):
			hub._drip(him)
			for wish in Sound._wanted:
				if wish.id == "tea_drips":
					drops.append(Sound.clock)
					pitches.append(wish.pitch)
				elif wish.id == "tea_full":
					full[0] += 1
			Sound._wanted.clear()
			hub._process(0.02)
	var nobody := Node2D.new()
	hub._drip(nobody)
	check(Sound._wanted.is_empty(), "somebody without a tank makes no sound")
	nobody.free()
	him.lying = true
	lives.call(5.0)
	check(drops.is_empty() and full[0] == 0, "no brewing, no drops: %d" % drops.size())
	him.brewing = true
	var began: float = Sound.clock
	lives.call(120.0)
	var gaps := range(1, drops.size()).map(func(i): return drops[i] - drops[i - 1])
	check(drops[0] - began >= 0.19 and drops[0] - began <= 0.43, "the first drop falls after 0.2 to 0.4 s: %.2f" % (drops[0] - began))
	check(gaps.min() >= 0.44 and gaps.max() <= 1.13, "then every 0.45 to 1.1 s: %.2f to %.2f" % [gaps.min(), gaps.max()])
	var beat := range(1, gaps.size()).filter(func(i): return absf(gaps[i] - gaps[i - 1]) < 0.03).size()
	check(beat < gaps.size() / 4 and gaps.max() - gaps.min() > 0.5, "and never to a beat: %d of %d as long as the one before" % [beat, gaps.size()])
	him.tea = 0.0
	lives.call(3.0)
	var low: float = pitches[-1]
	him.tea = 3.9
	lives.call(3.0)
	check(absf(low - 0.94) < 0.01 and pitches[-1] > 1.09 and pitches[-1] <= 1.1, "higher as it fills: %.2f to %.2f" % [low, pitches[-1]])
	him.tea = 4.0
	him.brewing = false
	drops.clear()
	lives.call(5.0)
	check(full[0] == 1 and drops.is_empty(), "full once, and it drips no more: %d, %d" % [full[0], drops.size()])
	him.tea = 3.8
	lives.call(0.1)
	him.tea = 4.0
	lives.call(0.1)
	check(full[0] == 1, "a trickle does not count")
	him.tea = 3.0
	lives.call(0.1)
	him.tea = 4.0
	lives.call(0.1)
	check(full[0] == 2, "a quarter of it does")
	him.tea = 1.0
	him.lying = false
	lives.call(0.1)
	him.tea = 4.0
	lives.call(0.1)
	him.lying = true
	lives.call(0.1)
	check(full[0] == 2, "filled on his feet it is silent, also when he lies down afterwards")
	hub._states = {}
	lives.call(1.0)
	check(full[0] == 2, "a full tank he brings into a new world is no news")
	him.free()
	hub._states = kept
	await quiet()


## Stands in for whoever writes the scene: all that the sounds want to know of it.
class Visit:
	extends RefCounted
	const TIMES := {"hat": 0.9, "cross": 1.1, "burn": 1.5, "after": 0.7}
	var stage := ""
	var pos := Vector2.ZERO
	func holds() -> bool:
		return stage == "walk" or TIMES.has(stage)


## Gerald walks in on the last fight: the band stops, waits, and is back on the first beat of a bar.
func walks_in(world: Node2D) -> void:
	await quiet()
	var visit := Visit.new()
	var hub = Sound._hub
	visit.pos = hub.ears
	var heard := {}
	var act := func(stage: String, seconds: float) -> void:
		visit.stage = stage
		for i in roundi(seconds / 0.05):
			if stage in ["walk", "leave"]:
				visit.pos.x += 210.0 * 0.05
			hub._interrupted(visit)
			hub._followed = Sound.clock
			wind(0.05)
			for id in ids():
				heard[id] = heard.get(id, Sound.clock)
	Sound._humming = false
	hub._states.clear()
	Sound.music("boss_count")
	act.call("", 3.0)
	var deck: Dictionary = hub.decks.filter(func(one): return one.kind == "music")[-1]
	Sound.play("count_slam")
	wind(0.05)
	check(deck.still == 0.0 and not deck.node.stream_paused and "count_slam" in ids(), "the last fight is loud")
	var began := Sound.clock
	act.call("walk", 0.4)
	check(deck.node.stream_paused and deck.node.volume_db < -60.0 and "count_slam" not in ids() and heard.has("band_stops"), "Gerald walks in: the band stops dead, and so does the fight")
	blocks_mixed(2)
	var stood: float = deck.node.get_playback_position()
	act.call("walk", 2.2)
	check(heard.has("gerald_step") and heard.has("gerald_hums_in") and heard.gerald_hums_in - began > 0.6 and heard.gerald_hums_in - began < 0.85, "only his small steps, and a scrap of the tune")
	act.call("hat", 0.9)
	act.call("cross", 1.1)
	act.call("burn", 1.5)
	check(["gerald_hat_lifted", "cross_drawn", "count_burnt"].all(func(id): return heard.has(id)) and "gerald_hums_in" not in ids(), "the hat, the cross, the burn: %s" % str(heard.keys()))
	check(deck.node.stream_paused and deck.node.get_playback_position() == stood, "the band waits where it stopped: at %.4f, now at %.4f" % [stood, deck.node.get_playback_position()])
	act.call("after", 0.7)
	check(heard.has("band_back") and deck.node.stream_paused, "somebody counts them in")
	act.call("leave", 0.05)
	var bars: Array = Sound.list.music_boss_count.bars
	var now: float = deck.node.get_playback_position()
	var next: float = bars.filter(func(bar): return bar > stood)[0]
	check(not deck.node.stream_paused and deck.node.volume_db > -10.0 and absf(now - next) < 0.15, "and they are back at the next bar: stopped at %.2f, went on at %.2f, bar at %.2f" % [stood, now, next])
	check(hub.decks.filter(func(one): return one.kind == "music").size() == 1, "the same band as before")
	heard.erase("gerald_step")
	act.call("leave", 1.0)
	check(heard.has("gerald_step"), "he walks out again while they play")
	# the last bar, and somebody who leaves in the middle of it
	deck.node.seek(bars[-1] + 0.5)
	act.call("walk", 0.3)
	act.call("leave", 0.05)
	check(deck.node.get_playback_position() < 0.3, "after the last bar comes the first")
	act.call("walk", 0.3)
	wind(0.7)
	check(not hub._halted and not deck.node.stream_paused, "nobody follows the run any more: the band does not wait for ever")
	check(bars.size() == 28 and Sound.list.music_boss_count_half.bars == bars and not Sound.list.portrait_found.takes.is_empty(), "both halves of his fight know their bars, and a picture has its sound")


## The gramophone.
func plays_records() -> void:
	var counts: Dictionary = Ledger._counts
	Ledger._counts = {}
	Sound.music("title")
	wind(3.0)
	check(Sound.records() == [] and Sound._tracks.music == "music_title", "nobody beaten, no records")
	Sound.put_on("duke")
	wind(0.1)
	check(Ledger.record == "" and Sound._tracks.music == "music_title", "and none to put on")
	Ledger._counts = {"beat_duke": 2.0, "beat_count": 1.0}
	check(Sound.records() == ["duke", "count"], "one from everybody who was beaten: %s" % str(Sound.records()))
	Sound.put_on("duke")
	wind(0.1)
	check(Sound._tracks.music == "music_record_duke" and "needle_drop" in ids(), "a record is put on")
	wind(3.0)
	var first = Sound._hub.decks[-1].node
	Sound.put_on("count")
	wind(3.0)
	check(Sound._tracks.music == "music_record_count" and Sound._hub.decks[-1].id == "music_record_count" and Sound._hub.decks[-1].node != first and Sound._hub.decks.filter(func(deck): return deck.kind == "music").size() == 1, "another one begins from its beginning")
	Sound.music("world_1")
	wind(0.1)
	Sound.music("title")
	wind(0.1)
	check(Sound._tracks.music == "music_record_count", "back at the title it is still on")
	var ledger := "user://test_sound_ledger.json"
	Ledger.path = ledger
	Ledger.save_file()
	Ledger.record = ""
	Ledger.open(ledger)
	wind(0.1)
	check(Ledger.record == "count" and Sound._tracks.music == "music_record_count", "and after starting the game again")
	Ledger._counts = {}
	wind(0.1)
	check(Sound._tracks.music == "music_title", "a record nobody left is not played")
	Sound.put_on("")
	check(Ledger.record == "", "the title's own tune can be put back")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(ledger))
	Ledger.open("")
	Ledger._counts = counts


## Every world tune, mixed as the game does it, against its layers read one by one: they must never drift apart,
## also not where the tune begins again.
func in_step() -> void:
	for id: String in ["world_1", "world_2", "world_3", "world_4", "record_duke", "record_widow", "record_morell", "record_count"]:
		var info: Dictionary = Sound.list["music_" + id]
		var parts: Array = info.takes.map(func(take): return load("res://sound/" + take))
		check(parts.all(func(part): return part.get_length() == parts[0].get_length()), "all layers of %s are equally long" % id)
		var both := AudioStreamSynchronized.new()
		both.stream_count = parts.size()
		for i in parts.size():
			both.set_sync_stream(i, parts[i])
		for start: float in [0.0, parts[0].get_length() - 0.5]:  # the second one goes over the seam, twice as long as what is left
			var players := ([both] + parts).map(func(stream): return stream.instantiate_playback())
			for player in players:
				player.start(start)
			var worst := 0.0
			var loud := 0.0
			for i in 24:
				var sound := players.map(func(player): return player.mix_audio(1.0, 2048))
				for k in range(0, 2048, 3):
					var one_by_one: Vector2 = sound[1][k]
					for part in range(2, sound.size()):
						one_by_one += sound[part][k]
					worst = maxf(worst, (sound[0][k] - one_by_one).length())
					loud = maxf(loud, sound[0][k].length())
			check(loud > 0.02 and worst < 0.0001, "%s from %.1f s: the layers stay in step, off by %.6f of %.3f" % [id, start, worst, loud])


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
	var wheeze: Dictionary = Sound.list.wheeze
	check(wheeze.seconds > 0.45 + 0.2 and wheeze.seconds < 0.45 * wheeze.max_at_once and wheeze.takes.size() > 4, "Old Wheezer's next breath begins before the last one is over, and cuts none short")
	await mold()
	await tank()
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
	Sound.play("shovel_swing")
	wind(0.05)
	var from: float = Sound._hub.voices[-1].node.get_playback_position()
	check(from >= Sound.list.shovel_swing.from.min() - 0.001, "the whoosh begins where it is about to strike, %d ms in" % (from * 1000))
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
		world.player.lying = false  # the bot may have lain down by itself
		expect("what follow() hears in world %d" % (strata + 1), world, [
			[func(): world.player.lying = true, "play_dead"], [func(): world.player.lying = false, "get_up"], [func(): world.player.bloated = true, "satchel_full"],
			[func(): world.player.dash_left = 0.1, "dash"], [func(): world.player.mutations.append("claw"), "sprout"], [func(): world.seals += 1, "wax_seal"],
			[func(): world.player.spraying = true, "spray"], [func(): world.player.breathing = true, "wheeze"], [func(): world.banner = "Somewhere new", "place_found"],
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
		festers(world)
		worlds_checked += 1
	check(worlds_checked == 4, "all four worlds were run")
	world.boss = null
	world.progress.strata = 2  # from the last one there is no way down
	world.remains = {"pos": Vector2.ZERO, "boss": "widow"}
	expect("the way down", world, [
		[func(): world.descent = world.GRAB_TIME + 1.0, "floor_crack"], [func(): world.descent = world.GRAB_TIME - 2.05, "grab_morell"], [func(): world.descent = world.GRAB_TIME - 3.85, "yanked"],
		[func(): world.descent = world.GRAB_TIME - 4.25, "hat_drops_in"], [func(): world.descent = world.GRAB_TIME - 4.7, "hat_taken"], [func(): world.over = "descended", "long_fall"]])
	for boss: String in Sound.GRABS:
		var hand: String = Sound.GRABS[boss]
		world.over = ""
		world.remains.boss = boss
		world.descent = world.GRAB_TIME - Sound.REACHES[hand] - 0.75 + 0.02
		expect("the hand after " + boss, world, [[func(): world.descent -= 0.04, hand]])
	world.over = "descended"
	Sound.follow(world)
	check(Sound._tracks.ambience == "between_worlds" and Sound._tracks.music == "music_between", "in between")
	var shrugs := {}
	for i in 40:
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
	await last_words(world)
	hums(world)
	await walks_in(world)
	Sound._hub._followed = -INF
	plays_records()
	Sound.music("title")
	check(shrugs.size() == 4, "one victory, and three ways to shrug at a death: %s" % str(shrugs.keys()))
	Bot.release_all()
	Sound._hub.queue_free()
	world.queue_free()
	await process_frame
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d SOUND CHECKS PASSED" % passed)
	quit(1 if failures else 0)
