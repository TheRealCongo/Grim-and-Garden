extends Node
## Plays everything in sound/, as sounds.json describes it. Call it from anywhere, nothing needs to be set up:
##   const Sound := preload("res://sound.gd")
##   Sound.play("pot_break", at)          once, at a place on the flat ground; without a place it has no direction
##   Sound.every("spray", 0.45, at)       call it each tick: repeats after so many seconds for as long as you call
##   Sound.hold("widow_weeping", at)      call it each tick: a loop that fades out once you stop calling
##   Sound.music("title")                 crossfades to music_title; "" is silence
##   Sound.say("last_words_duke")         somebody speaks, and the music steps back; says how many seconds that takes, 0 if there is no voice for it
##   Sound.hum(true)                      Gerald hums to himself until Sound.hum(false); in a run you hear him from where he sits
##   Sound.records()                      which bosses have left a record for the title; Sound.put_on("duke") chooses one, "" the title's own tune
##   Sound.follow(world)                  each frame during a run: everything that can be told from how the world stands
##                                        and so does Gerald with the cross: world.rescue has a stage, pos and holds(), and the band waits
##   Sound.mode(self), Sound.hit(self, shovel)   a boss changes its mind; a blow lands on vermin
## Headless, without a sound card and in test scripts it is off and does nothing.

const View := preload("res://view.gd")
const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")
const FOLDER := "res://sound/"

const NEAR := 180.0  # up to here a sound is at its full volume (half the screen is about 450 on the ground)
const FAR := 1000.0  # and from here on it is not heard
const FAR_DB := -30.0  # what is left just before that
const WARNING_DB := -7.0  # a warning never gets fainter than this
const DUCK := {"Effects": -5.0, "Surroundings": -5.0, "Music": -5.0}  # how far the rest steps back while a warning sounds
const ASIDE_DB := -7.0  # and how far everything but warnings and voices makes room for what must not be missed, from its very first moment on
const BACK := 0.45  # seconds in which it returns afterwards
const SIDES := 2.0  # how far sounds spread left and right
const CENTRE_DB := 6.0  # Godot plays a sound with a place at half its level in each ear: made good here
const AGAIN := 0.04  # the same sound twice within this time is heard once
const CROWD := 28  # more voices than this, and only warnings are let in
const FADES := {"music": 1.6, "ambience": 2.5, "held": 0.5}
const HOLD := 0.2  # a held loop ends this long after the last call
const STEP := 88.0  # ground covered with one footstep
const DOWN := 1.2  # seconds in which the band stops playing when you play dead; the bass and the room stay
const UP := 0.8  # and in which it is back
const POORLY := 0.25  # below this share of your health the players leave the band one by one
const DYING := 0.07  # and from here on only the bones and the bass string are left
const NEXT := 0.7  # seconds between two of them, however hard you were hit
const SPEECH_DB := -5.0  # how far the music and everything else but the warnings step back for a voice
const HUM_DB := -4.0  # and when Gerald hums right beside you
const LIFT := 0.18  # seconds to lift the needle off a record, and to set it down again somewhere else
const STOPPED := 0.05  # seconds in which the band falls silent when Gerald walks in on the last fight
const PICKUP := 0.6  # and how long before the end of it somebody counts them in again
const SMALL_STEP := 40.0  # ground he covers with one footstep
const RECORDS := ["duke", "widow", "morell", "count"]
const PROWL := 520.0  # while you lie there you hear the vermin walk, up to this far away
const AMBIENCES := ["grotto", "catacombs", "barracks", "heap"]
const DRUM := 1.7
const CLOSE := 260.0  # this near you hear Gerald drink
const DRIPS := [0.45, 1.1]  # seconds from one drop into the tank on his back to the next, new dice each time
const FIRST_DRIP := [0.2, 0.4]  # and until the first one
const TANK_USED := 0.9  # below this share the tank counts as used: only then can it be heard to get full again

## What a boss's new mode sounds like.
const MODES := {
	"duke": {"wind": "duke_charge_windup", "charge": "duke_charge", "dive": "duke_dive", "rise": "duke_rise_warning"},
	"widow": {"aim": "widow_aim", "leap": "widow_leap"},
	"morell": {"whistle": "morell_whistle_windup", "horn": "morell_horn_breath", "honours": "morell_last_post"},
	"count": {"throw": "count_windup", "spores": "count_windup", "roots": "count_windup", "slam": "count_windup", "breath": "count_inhale", "belch": "count_spores",
		"dig": "count_dive", "rise": "count_rise_warning", "choke": "count_choke", "toast": "count_toast", "knives": "count_knives"},
}
## Whose hand comes for you after which boss.
const GRABS := {"duke": "grab_widow", "widow": "grab_morell", "morell": "grab_count"}
## The Count's end: from how many seconds after the last blow, and with what sound.
const FAREWELL := [["heap", 1.5, "count_sinks"], ["hat", 2.45, "count_hat_pops"], ["lands", 3.1, "count_hat_lands"], ["light", 3.75, "warm_light"]]
## Gerald and the cross: what each part of it sounds like.
const RESCUE := {"walk": "band_stops", "hat": "gerald_hat_lifted", "cross": "cross_drawn", "burn": "count_burnt"}
## When each hand's sound starts, in seconds after the pull does: so that its hardest beat falls when the fingers close, at about 2.0.
const REACHES := {"grab_widow": 1.11, "grab_morell": 0.53, "grab_count": 0.8}

const STEPS := {"fungal": "mud", "grave": "mud", "bones": "stone", "crypt": "stone", "powder": "stone", "bunks": "planks", "ward": "tile",
	"cutlery": "cutlery", "clocks": "cutlery", "parlour": "planks", "court": "tile", "peel": "mud"}  # everywhere else it is earth

static var off := _is_off()
static var list := {}
static var clock := 0.0  # seconds since the first sound
static var _hub: Node = null
static var _wanted: Array[Dictionary] = []  # asked for since the last frame
static var _last_time := {}
static var _last_take := {}
static var _warned := {}
static var _held := {}  # name -> {at, until}
static var _humming := false
static var _from := 0.0  # where the next piece begins
static var _tracks := {"music": "", "ambience": ""}  # what should be playing on each

var voices: Array[Dictionary] = []  # {id, node, at, db, warning}
var decks: Array[Dictionary] = []  # {kind, id, key, node, level, layers}: long pieces that fade in and out
var duck := 0.0  # 0 to 1
var hush := 0.0  # 0 to 1, while somebody speaks
var aside := 0.0  # 0 to 1, while something with "front" in sounds.json is going on; a warning or a voice never makes room for it, but it does for them, for a warning just as far
var murmur := 0.0  # 0 to 1, how near the humming is
var ears := Vector2.ZERO  # where the player stands
var _paused_with_game := Node.new()
var _states := {}  # what follow() saw last
var _walked := 0.0
var _was_at := Vector2.INF
var _level: Level = null
var _looked := 0
var _music_fade: float = FADES.music
var _vermin := {}  # enemy -> [alert, winding up, whistling], as last seen
var _lying := false
var _health := 1.0  # the share you have left
var _gerald = null  # where he sits; null outside a run
var _busy := false  # he has something better to do than hum
var _halted := false  # the band has stopped in the middle of a bar
var _small_steps := [Vector2.ZERO, 0.0]  # where Gerald was on his way in, and how far he has come since his last footstep
var _followed := -INF  # when follow() was last called
var _prowling := {}  # enemy -> [where it was, how far it is from its next footstep], while you lie


static func play(id: String, at = null, pitch := 1.0, wait := 0.0) -> void:
	if off or not _knows(id):
		return
	_wanted.append({"id": id, "at": at, "pitch": pitch, "wait": wait})


static func every(id: String, seconds: float, at = null) -> void:
	if off or clock - _last_time.get(id, -INF) < seconds:
		return
	play(id, at)


## Lets a sound that is still going die away quickly.
static func stop(id: String) -> void:
	if off or not is_instance_valid(_hub):
		return
	for voice in _hub.voices:
		if voice.id == id:
			voice.leaving = true


static func hold(id: String, at = null) -> void:
	if off or not _knows(id):
		return
	_held[id] = {"at": at, "until": clock + HOLD}


## `from`: where in the piece it begins, in seconds. Then whatever is on is taken off first: never two bands at once.
static func music(id: String, from := 0.0) -> void:
	if id == "title" and Ledger.record in records():
		id = "record_" + Ledger.record
	if _tracks.music != "music_" + id:
		_from = from
	_put_on("music", "music_" + id if id != "" else "")


## How far the music that is on has come, in seconds. -1 while there is none.
static func needle() -> float:
	if off or not is_instance_valid(_hub):
		return -1.0
	for deck in _hub.decks:
		if deck.kind == "music" and deck.id == _tracks.music:
			return deck.skip + (deck.node.get_playback_position() if deck.node.playing else deck.node.stream.get_length())
	return -1.0


## Sets the needle down so many seconds further on, or back. By whole bars it stays in step.
static func skip(seconds: float) -> void:
	if off or not is_instance_valid(_hub):
		return
	for deck in _hub.decks:
		if deck.kind == "music" and deck.id == _tracks.music:
			deck.skip += seconds


## A voice, close by, once the noise of the blow is over. Says in how many seconds it will have finished, and is silent where there is no file for it.
static func say(id: String) -> float:
	if off:
		return 0.0
	_wake()
	if not list.has(id) or list[id].takes.is_empty():
		return 0.0
	play(id, null, 1.0, list[id].wait)
	return list[id].wait + list[id].seconds


static func hum(on: bool) -> void:
	_humming = on


## The bosses you have beaten, each of whom left a record with their own tune.
static func records() -> Array:
	return RECORDS.filter(func(boss): return Ledger.count("beat_" + boss) > 0)


## Chooses what the title plays from now on. "" is its own tune.
static func put_on(boss: String) -> void:
	if boss != "" and boss not in records():
		return
	Ledger.record = boss
	Ledger.save_file()
	if _at_the_title():
		play("needle_drop")


static func _at_the_title() -> bool:
	return _tracks.music == "music_title" or _tracks.music.begins_with("music_record_")


static func ambience(id: String) -> void:
	_put_on("ambience", id)


## What the shovel rings on when it meets something solid.
static func clang(level: Level, tile: Vector2i, at: Vector2) -> void:
	if off:
		return
	match level.tile_at(tile):
		Level.WALL: play("shovel_earth" if level.strata.boss == "duke" else "shovel_stone", at)
		Level.CRACKED, Level.HARD: play("shovel_stone", at)
		Level.SHUT, Level.FENCE: play("shovel_iron", at)
		Level.TREE:
			var prop: String = level.props.get(tile, "")
			play("shovel_stone" if prop == "rock" or level.region_at(tile) in ["grave", "bones", "crypt"] else "shovel_iron" if prop == "" else "shovel_wood", at)


## A boss has just changed its mode. A warning made for a shorter time waits, so that it still ends with the blow.
static func mode(boss: Node2D) -> void:
	if off:
		return
	var id: String = MODES[boss.kind].get(boss.mode, "")
	if boss.kind == "morell" and id != "morell_last_post":
		stop("morell_last_post")  # he is interrupted
	if id != "" and _knows(id):
		var early: float = boss.clock - list[id].get("move_seconds", INF)
		play(id, boss.position, 1.0, early if early > 0.15 else 0.0)


## A blow has just landed: what it landed on, and what whoever got it thinks of that.
static func hit(enemy: Node2D, shovel: bool) -> void:
	if off:
		return
	var at := enemy.position
	if shovel:
		if enemy.kind == "beetle" and not enemy.dazed: play("beetle_shell", at)
		elif enemy.has_method("shielded") and enemy.shielded(enemy.world.player.position): play("tray_block" if enemy.kind == "butler" else "coffin_block", at)
		elif enemy.kind == "widow" and enemy.torn_left <= 0.0: play("widow_veil", at)
		elif enemy.kind == "morell" and enemy.bare_left <= 0.0: play("morell_cap", at)
		else: play("shovel_hit_turnip", at)
	if enemy.hp > 0.0:
		every(enemy.kind + "_hurt", 0.25 if shovel else 0.7, at)


## Everything that follows from how the world stands, rather than from something that happens in it.
static func follow(world: Node2D) -> void:
	if off:
		return
	_wake()
	if _hub.is_inside_tree():
		_hub._follow(world)


# ---------------------------------------------------------------- inside

## Movies are recorded without a sound card, but with sound.
static func _is_off() -> bool:
	if OS.has_feature("movie"):
		return false
	var words := OS.get_cmdline_args()
	return AudioServer.get_driver_name() == "Dummy" or "-s" in words or "--script" in words


static func _knows(id: String) -> bool:
	_wake()
	if list.has(id):
		return true
	if not _warned.has(id):
		_warned[id] = true
		push_warning("There is no sound called '%s' in sound/sounds.json" % id)
	return false


static func _wake() -> void:
	if list.is_empty():
		var read = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "sounds.json"))
		list = read if read is Dictionary else {}
	if not is_instance_valid(_hub):
		_hub = new()
		_hub.name = "Sound"
		(Engine.get_main_loop() as SceneTree).root.add_child.call_deferred(_hub)
		var limiter := AudioEffectHardLimiter.new()  # a busy fight would clip, and that is an ugly, digital noise
		limiter.ceiling_db = -1.0
		limiter.release = 0.15
		AudioServer.add_bus_effect(0, limiter, 0)


static func _put_on(kind: String, id: String) -> void:
	if off or _tracks[kind] == id or (id != "" and not _knows(id)):
		return
	_wake()
	_tracks[kind] = id


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 100  # after everyone has asked
	_paused_with_game.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(_paused_with_game)


func _process(delta: float) -> void:
	clock += delta
	for wish in _wanted.duplicate():
		if wish.wait > 0.0:
			wish.wait -= 0.0 if get_tree().paused else delta
			continue
		_wanted.erase(wish)
		_start(wish)
	for voice in voices.duplicate():
		if voice.leaving:
			voice.db -= 200.0 * delta
			if voice.db < -60.0:
				_end(voice)
				continue
		if not voice.node.playing and not voice.node.stream_paused and voice.node.can_process():
			_end(voice)
	duck = move_toward(duck, 1.0 if voices.any(func(voice): return voice.warning) else 0.0, delta * 8.0)
	aside = 1.0 if voices.any(func(voice): return voice.front and not voice.leaving and voice.node.can_process()) else move_toward(aside, 0.0, delta / BACK)  # at once: what it has to be heard over begins in the same moment
	hush = move_toward(hush, 1.0 if voices.any(func(voice): return voice.speech and not voice.leaving) else 0.0, delta * (5.0 if hush > 0.0 else 8.0))
	for voice in voices:
		_place(voice)
	_run_decks(delta)


func _start(wish: Dictionary) -> void:
	var info: Dictionary = list[wish.id]
	var warning: bool = info.get("warning", false)
	if clock - _last_time.get(wish.id, -INF) < AGAIN and _last_time.has(wish.id):
		return
	if wish.at != null and _distance(wish.at) / info.get("carries", 1.0) >= FAR or (voices.size() >= CROWD and not warning and info.group != "speech") or info.takes.is_empty():
		return
	for voice in voices:
		if voice.id in info.get("ends", []):  # it takes their place, instead of piling up on them
			voice.leaving = true
	var same := voices.filter(func(voice): return voice.id == wish.id)
	if same.size() >= info.max_at_once:
		_end(same[0])
	var node := _player("Menus" if info.group == "menu" else "Effects", wish.at != null)
	var take := _choose(wish.id, info)
	node.stream = load(FOLDER + info.takes[take])
	node.pitch_scale = wish.pitch * randf_range(info.pitch[0], info.pitch[1])
	var voice := {"id": wish.id, "node": node, "at": wish.at, "db": float(info.volume_db), "warning": warning, "speech": info.group == "speech", "front": info.get("front", false), "carries": info.get("carries", 1.0), "leaving": false}
	(self if info.group == "menu" else _paused_with_game).add_child(node)
	_place(voice)
	node.play(info.from[take] if info.has("from") else 0.0)  # some swell before they strike: they begin where they are about to
	voices.append(voice)
	_last_time[wish.id] = clock


func _player(bus: String, placed: bool) -> Node:
	var node: Node = AudioStreamPlayer2D.new() if placed else AudioStreamPlayer.new()
	if placed:  # how loud it is, is worked out in _place(), from the distance on the ground
		node.max_distance = 1000000.0
		node.attenuation = 0.00001
		node.panning_strength = SIDES
	node.bus = bus
	return node


## Never the same take twice in a row. "alternate" goes round in order; "climb" does too, but begins anew after a pause.
func _choose(id: String, info: Dictionary) -> int:
	var count: int = info.takes.size()
	var last: int = _last_take.get(id, -1)
	var order: String = info.get("order", "")
	var take := 0
	if order == "climb":
		take = mini(last + 1, count - 1) if clock - _last_time.get(id, -INF) < 0.6 else 0
	elif order == "alternate" or last < 0:
		take = (last + 1) % count if order != "" else randi() % count
	elif count > 1:
		take = (last + 1 + randi() % (count - 1)) % count
	_last_take[id] = take
	return take


func _end(voice: Dictionary) -> void:
	voices.erase(voice)
	voice.node.queue_free()


## Volume from the distance on the ground, left and right from where it is on the screen, however the view is turned.
func _place(voice: Dictionary) -> void:
	var front: bool = voice.get("front", false) and not voice.leaving
	var level: float = voice.db + (0.0 if voice.warning else minf((ASIDE_DB if front else DUCK.Effects) * duck, 0.0 if voice.get("speech", false) else minf(SPEECH_DB * hush, 0.0 if front else ASIDE_DB * aside)))
	if voice.at != null:
		var far := FAR_DB * clampf((_distance(voice.at) / voice.get("carries", 1.0) - NEAR) / (FAR - NEAR), 0.0, 1.0)
		level += CENTRE_DB + (maxf(far, WARNING_DB) if voice.warning else far)
		voice.node.position = View.iso(voice.at)
	voice.node.volume_db = level


func _distance(at: Vector2) -> float:
	return at.distance_to(ears)


# ---------------------------------------------------------------- long pieces

## One deck for each piece that is still to be heard. Pieces that share their files (the boss tune) never start over:
## only the volume of their layers changes.
func _run_decks(delta: float) -> void:
	if _at_the_title():  # another record may be on by now
		music("title")
	for kind: String in _tracks:
		_want(kind, _tracks[kind])
	if clock - _followed > 0.5:  # no run
		_gerald = null
		_busy = false
		_halted = false
	if _humming and not _busy:
		hold("gerald_hum", _gerald)
	var hummed := decks.filter(func(deck): return deck.id == "gerald_hum")
	murmur = 0.0 if hummed.is_empty() else hummed[0].level * (1.0 if hummed[0].at == null else clampf(2.0 - _distance(hummed[0].at) / NEAR, 0.0, 1.0))
	for id: String in _held.keys():
		if _held[id].until < clock and not get_tree().paused:
			_held.erase(id)
		else:
			_want("held", id)
	for deck in decks.duplicate():
		var info: Dictionary = list[deck.id]
		if deck.skip != 0.0 or deck.lifted > 0.0:
			_lift(deck, delta)
		var wanted: bool = _held.has(deck.id) if deck.kind == "held" else _tracks[deck.kind] == deck.id
		deck.level = move_toward(deck.level, 1.0 if wanted else 0.0, delta / (LIFT * 2.0 if deck.kind == "music" and _from > 0.0 else _music_fade if deck.kind == "music" else FADES[deck.kind]))
		if (deck.level == 0.0 and not wanted) or not (deck.node.playing or deck.node.stream_paused or not deck.node.can_process()):
			if not wanted:
				decks.erase(deck)
				deck.node.queue_free()
			continue
		deck.at = _held[deck.id].at if _held.has(deck.id) else deck.at
		var level: float = info.volume_db + linear_to_db(maxf(sin(deck.level * PI / 2.0), 0.001))
		if deck.kind == "held":
			_place({"node": deck.node, "at": deck.at, "db": level, "warning": false})
		else:
			if deck.kind == "music":
				_halt(deck, info, delta)
				level += linear_to_db(maxf(1.0 - maxf(deck.still, deck.lifted), 0.0001))
			deck.node.volume_db = level + minf(minf(DUCK[str(deck.node.bus)] * duck, ASIDE_DB * aside), minf(SPEECH_DB * hush, HUM_DB * murmur))
		deck.node.pitch_scale = move_toward(deck.node.pitch_scale, info.get("speed", 1.0), delta * 0.05)
		if info.has("lying"):
			deck.left = move_toward(deck.left, _leaving(info), delta / NEXT)
		var layers := _layers(info, ceili(deck.left))
		for i in layers.size():
			var time: float = FADES.music if not info.has("lying") else DOWN if layers[i] < deck.layers[i] else UP
			deck.layers[i] = move_toward(deck.layers[i], layers[i], delta / time)
			deck.node.stream.set_sync_stream_volume(i, linear_to_db(maxf(deck.layers[i], 0.0001)))


## Up, across, and down again.
func _lift(deck: Dictionary, delta: float) -> void:
	if deck.skip == 0.0:
		deck.lifted = move_toward(deck.lifted, 0.0, delta / LIFT)
	elif deck.lifted < 1.0 and deck.node.playing:
		deck.lifted = move_toward(deck.lifted, 1.0, delta / LIFT)
	else:
		deck.node.play(maxf((deck.node.get_playback_position() if deck.node.playing else deck.node.stream.get_length()) + deck.skip, 0.0))
		deck.skip = 0.0
		deck.lifted = 1.0


## In the middle of a bar they stop, all at once; and when they go on, it is with the first beat of the next one.
func _halt(deck: Dictionary, info: Dictionary, delta: float) -> void:
	if _halted:
		deck.still = move_toward(deck.still, 1.0, delta / STOPPED)
		if deck.still == 1.0:
			deck.node.stream_paused = true
	elif deck.still > 0.0:
		deck.still = 0.0
		var at: float = deck.node.get_playback_position()
		var later: Array = info.get("bars", []).filter(func(bar): return bar > at)
		deck.node.stream_paused = false
		if info.has("bars"):
			deck.node.seek(later[0] if later else 0.0)


## How many players of a world tune your health has cost. The first two layers, bass and bones, never leave.
func _leaving(info: Dictionary) -> int:
	var others: int = info.layers.size() - 2
	return clampi(ceili((POORLY - _health) / (POORLY - DYING) * (others - 1) + 0.001), 0, others) if _health < POORLY else 0


## How loud each layer of a piece should be now, 0 to 1. The world tunes have a second set for while you play dead, and
## the last `left` of their layers have gone home; the boss tune has neither, because there the layers say how the fight stands.
func _layers(info: Dictionary, left := 0) -> Array:
	var levels: Array = info.get("lying", info.get("layers", [])) if _lying else info.get("layers", [])
	return range(levels.size()).map(func(i): return db_to_linear(levels[i]) if levels[i] > -60.0 and i < levels.size() - left else 0.0)


func _want(kind: String, id: String) -> void:
	if id == "" or list[id].takes.is_empty():
		return
	var info: Dictionary = list[id]
	var key: String = info.takes[0] if info.group != "record" else id  # another record is put on from its beginning
	for deck in decks:
		if deck.kind == kind and deck.key == key:
			deck.id = id
			return
	if kind == "music" and _from > 0.0 and decks.any(func(deck): return deck.kind == "music"):
		return
	var node := _player({"music": "Music", "ambience": "Surroundings"}.get(kind, "Effects"), kind == "held" and _held[id].at != null)
	node.pitch_scale = info.get("speed", 1.0)
	node.volume_db = -60.0
	var left := _leaving(info) if info.has("lying") else 0
	var layers := _layers(info, left)
	if not layers.is_empty():
		node.stream = AudioStreamSynchronized.new()
		node.stream.stream_count = info.takes.size()
		for i in info.takes.size():
			node.stream.set_sync_stream(i, load(FOLDER + info.takes[i]))
			node.stream.set_sync_stream_volume(i, linear_to_db(maxf(layers[i], 0.0001)))
	else:
		node.stream = load(FOLDER + info.takes[_choose(id, info)])  # you die often: not always to the same shrug
	(_paused_with_game if kind == "held" else self).add_child(node)
	node.play(_from if kind == "music" else 0.0)
	if kind == "music":
		_from = 0.0
	# a first piece, or one after silence, comes in at once; the ear only needs a fade between two
	decks.append({"kind": kind, "id": id, "key": key, "node": node, "level": 0.0 if kind != "music" or decks.any(func(deck): return deck.kind == "music") else 0.7, "layers": layers, "left": float(left), "still": 0.0, "skip": 0.0, "lifted": 0.0, "at": _held[id].at if kind == "held" else null})


# ---------------------------------------------------------------- the run

func _follow(world: Node2D) -> void:
	ears = world.player.position
	if world.level != _level:  # another run, or the next world: nothing in it has changed yet
		_level = world.level
		_prowling.clear()
		_states.clear()
		_vermin.clear()
		_wanted = _wanted.filter(func(wish): return wish.wait <= 0.0)
		if world.descended > 0 and world.crossing.is_empty():  # not through a door
			play("landing")
	var number: int = world.progress.strata
	var place := "ambience_" + str(AMBIENCES[number])
	var boss: Node2D = world.boss
	var ending := _farewell(world)
	_lying = world.player.lying and world.over == ""
	_health = world.player.hp / world.player.max_hp()
	_followed = clock
	_gerald = world.gerald.pos if world.gerald != null else null
	_busy = world.gerald == null or world.gerald.mode != "idle" or world.over != "" or _distance(world.gerald.pos) > FAR
	_music_fade = 0.35 if ending in ["groan", "heap", "hat", "lands"] else FADES.music
	if ending in ["groan", "heap", "hat", "lands"]:  # nothing but him, until it gets light
		music("")
		ambience(place if ending == "groan" else "")
	elif world.over == "descended":
		music("between")
		ambience("between_worlds")
	elif world.over != "":
		if _tracks.music not in ["music_credits", "music_encore"]:  # they roll while the finished run is still there behind them
			music("victory" if world.over == "won" else "death")
		ambience("")
	elif world.descent > 0.0:
		music("")
		ambience(place)
	elif boss != null and boss.awake:
		music("boss_%s%s" % [boss.kind, "_half" if boss.get("broken") else ""])
		ambience(place)
	elif world.dungeon != null:  # quiet, so that one hears who digs
		music("")
		ambience(place)
	else:
		music("world_%d" % (number + 1))
		ambience(place)
	if world.is_queued_for_deletion() or get_tree().paused:
		return
	_way_down(world)
	if _interrupted(world.get("rescue")):
		return
	if _turned("lost", world.over == "lost", {true: "death"}, null) or world.over != "":
		return
	_undertaker(world)
	_drip(world.player)
	_looked += 1
	if _looked % 4 == 0:  # nothing there is in such a hurry
		_places(world, number)
	if boss != null:
		_turned("awake", boss.awake, {true: boss.kind + "_entrance"}, boss.position)
		_turned("broken", boss.get("broken"), {true: boss.kind + "_half"}, boss.position)
		if boss.kind == "widow" and (boss.mode == "weep" or not boss.awake):
			hold("widow_weeping", boss.position)
		if boss.kind == "widow" and boss.mode == "weep":
			_turned("wrap", boss.windup_left > 0.0, {true: "widow_wrap_windup"}, boss.position)
		if boss.kind == "count" and boss.mode == "inhale":
			every("count_inhale", 1.2, boss.position)
	for enemy in world.enemies:
		if enemy != boss:
			_watch(enemy)
	if not _lying or (boss != null and boss.awake):
		_prowling.clear()
		return
	for enemy in world.enemies:
		_prowl(world, enemy)


## Gerald walks in on the last fight. Says whether everybody waits for him; then there is nothing else to hear.
func _interrupted(rescue: RefCounted) -> bool:
	if rescue == null:
		_halted = false
		return false
	var stops: bool = rescue.holds() and not _halted
	_halted = rescue.holds()
	if stops:
		for voice in voices:  # but what has just saved you is heard to its end: often the blow that brought him in was a killing one
			voice.leaving = voice.leaving or not list[voice.id].get("stays", false)
		_wanted = _wanted.filter(func(wish): return list[wish.id].get("stays", false))
		play("gerald_hums_in", null, 1.0, 0.7)
		_small_steps = [rescue.pos, 0.0]
	if _turned("rescue", rescue.stage, RESCUE, null):
		if rescue.stage == "hat":
			stop("gerald_hums_in")
		elif rescue.stage == "after":
			play("band_back", null, 1.0, maxf(rescue.TIMES.after - PICKUP, 0.0))
	if rescue.stage in ["walk", "leave"]:
		_small_steps[1] += rescue.pos.distance_to(_small_steps[0])
		_small_steps[0] = rescue.pos
		if _small_steps[1] >= SMALL_STEP:
			_small_steps[1] = 0.0
			play("gerald_step", rescue.pos)
	return _halted


## What the undertaker does and what becomes of them.
func _undertaker(world: Node2D) -> void:
	var player: Node2D = world.player
	_footsteps(world)
	_turned("lying", player.lying, {true: "play_dead", false: "get_up"}, null)
	_turned("dash", player.dash_left > 0.0 or player.hook != null, {true: "dash"}, null)
	_turned("full", player.bloated, {true: "satchel_full"}, null)
	_turned("seed", player.seed_left > 0.0, {true: "seed_drift", false: "resprout"}, null)
	_turned("growths", [player.growths(), player.mutations.duplicate()], {}, null, "sprout")
	_turned("synergies", player.synergies.size(), {}, null, "synergy")
	if _turned("seals", world.seals, {}, null):
		play("wax_seal", null, 1.0, 0.45)  # after whatever earned it
	if player.spraying:
		every("spray", 0.45)
	if player.breathing:
		every("wheeze" if _knows("wheeze") else "spray", 0.45)
	if player.looks_dead() and player.pack_total() > 0.0:
		every("composting", list.composting.seconds * 0.8)


## Mulch turns into compost tea: it drips into the tank on his back, a little higher as that fills, until it is full.
func _drip(player: Node2D) -> void:
	if not player.has_method("tea_max") or player.get("tea") == null:
		return
	var full: float = player.tea / maxf(player.tea_max(), 0.001)
	var brewing: bool = player.get("brewing") == true
	if not brewing:
		_states.erase("drip")
	elif not _states.has("drip"):
		_states.drip = clock + randf_range(FIRST_DRIP[0], FIRST_DRIP[1])
	elif clock >= _states.drip:
		_states.drip = clock + randf_range(DRIPS[0], DRIPS[1])
		play("tea_drips", null, lerpf(0.94, 1.1, clampf(full, 0.0, 1.0)))
	if full < TANK_USED:
		_states.tank = false
	elif full > 0.999:
		if not _states.get("tank", true) and (brewing or player.lying):  # a tank that was full when this world began has been heard before
			play("tea_full")
		_states.tank = true


func _places(world: Node2D, number: int) -> void:
	for geyser in world.geysers:
		if _distance(geyser.pos) < FAR:
			_turned(["geyser", geyser.pos], world.geyser_state(geyser), {"warn": "geyser_hiss", "on": "geyser_burst"}, geyser.pos)
	for watcher in world.watchers:
		_turned(["lantern", watcher.pos], watcher.lit > 0.0, {true: "lantern_notice"}, watcher.pos)
	if number == 2 and world.descent == 0.0:
		_turned("drum", int(world.time / DRUM), {}, null, "drum_beat")
	if world.banner != "A wax seal":  # that one has its own
		_turned("banner", world.banner, {}, null, "place_found")
	var tea := INF
	for cloud in world.clouds:
		if cloud.get("tea", false) and _distance(cloud.pos) < tea:
			tea = _distance(cloud.pos)
			every("tea_puddle", 0.9, cloud.pos)
	if world.heap != null:
		for pile in world.piles:
			if world.heap.is_wriggling(pile) and _distance(pile.pos) < FAR:
				every("pile_wriggles", 0.9, pile.pos)
	var gerald: RefCounted = world.gerald
	if gerald != null and _distance(gerald.pos) < FAR:
		_turned("gerald", gerald.mode, {"lie": "gerald_saucer", "offended": "gerald_hat_pops_off", "leave": "gerald_hat_pops_off"}, gerald.pos)
		_turned("hm", gerald.mode in ["offended", "leave"] and gerald.clock > 0.9, {true: "gerald_hm"}, gerald.pos)
		if gerald.mode == "idle" and _distance(gerald.pos) < CLOSE:
			every("gerald_sip", 9.0, gerald.pos)
	for i in world.level.places.size():
		var gates: Dictionary = world.level.places[i]
		if not gates.doors.is_empty():
			_turned("gate%d" % i, world.level.tile_at(gates.doors[0]) == Level.SHUT, {true: "gate_shut", false: "gate_open"}, gates.pos)
	_turned("court", world.level.places[1].state if world.level.places.size() > 1 else "", {"open": "seal_stone"}, null)
	if world.here < 0:
		return
	var place: Dictionary = world.level.places[world.here]
	if place.type != "boss":
		_turned("place%d" % world.here, place.state, {"shut": "dungeon_start", "awake": "dungeon_start", "done": "dungeon_clear" if place.type == "ambush" else "", "up": "flag_raised" if place.type == "colours" else "dungeon_clear"}, null)
	if place.type == "vigil":
		_turned("eye", world.eye_state(), {"warn": "eye_warn", "open": "eye_open"}, place.pos)
	elif place.type == "banquet" and place.state == "":
		_turned("host", world.heap.host, {"warn": "host_looks_up", "eats": "host_looks_away"}, place.pos)
	elif place.type == "pendulum" and place.state == "":
		every("clock_tick", 0.7 if world.heap.clock_left <= 0.0 else lerpf(0.32, 0.6, world.heap.clock_left / world.heap.CLOCK_TIME), place.pos)
		for pendulum in world.heap.pendulums:  # a little after it turns, so that it is loudest in the middle of its way
			_turned(["pendulum", pendulum.a], int(((world.time - 0.25) / world.heap.SWING_TIME + pendulum.phase) * 2.0), {}, (pendulum.a + pendulum.b) / 2.0, "pendulum_swing")


## The Count sinks into his own heap, his hat comes down last, and it gets light. Says how far that is; "" is over, or skipped.
func _farewell(world: Node2D) -> String:
	var left = world.get("farewell")
	var stage := ""
	if world.over == "won" and left != null and left > 0.0:
		stage = "groan"
		for part: Array in FAREWELL:
			if world.FAREWELL_TIME - left >= part[1]:
				stage = part[0]
	var sounds := {}
	for part: Array in FAREWELL:
		sounds[part[0]] = part[2]
	if _turned("farewell", stage, sounds, null) and stage == "":  # skipped: whatever is still going on stops
		for id in ["count_defeat", "count_sinks", "count_hat_pops", "count_hat_lands"]:
			stop(id)
	return stage


## The floor cracks, a hand comes up, and down you go.
func _way_down(world: Node2D) -> void:
	var left: float = world.descent - world.GRAB_TIME
	var hand: String = GRABS.get(world.remains.get("boss"), "grab_widow")
	# from view.gd's JERKS and PULL_ times: the ground bursts 1.65 s into its sound
	var stage := "fall" if world.over == "descended" else "" if world.descent <= 0.0 or left > 1.33 else "crack" if left > -REACHES[hand] - 0.75 else "grab" if left > -3.4 \
		else "look" if left > -3.73 else "down" if left > -4.17 else "hat" if left > -4.63 else "gone"
	_turned("way down", stage, {"crack": "floor_crack", "grab": hand, "down": "yanked", "hat": "hat_drops_in", "gone": "hat_taken", "fall": "long_fall"}, null)
	if stage == "look":  # he looks at you, and nobody says anything
		stop(hand)


func _watch(enemy: Node2D) -> void:
	if enemy.kind in ["delve", "suet", "dampley"]:  # they say themselves what they do; here only her way under the ground
		if enemy.kind == "delve" and (enemy.digging or enemy.diving > 0.0):
			every("delve_digs", 0.55, enemy.position)
		return
	var now := [enemy.alert, enemy.windup_left > 0.0, enemy.act == "whistle" and enemy.act_left > 0.0]
	var before: Array = _vermin.get(enemy, now)
	_vermin[enemy] = now
	if enemy.under and enemy.get("digging"):  # straight at him, through whatever is there
		every("dig_near", 0.45, enemy.position)
	elif enemy.under:
		every("mole_dig", 0.6, enemy.position)
	if now[1] and not before[1]:
		play(enemy.kind + "_windup", enemy.position)
	elif now[0] and not before[0]:
		play(enemy.kind + "_notice", enemy.position)
	elif before[1] and not now[1] and (not enemy.dazed or enemy.act_left > enemy.ACT_TIME - 0.1):  # dazed: it was stopped, unless it bows after its blow
		play("butler_plates" if enemy.kind == "butler" and enemy.act == "throw" else enemy.kind + "_attack", enemy.position)
	if now[2] and not before[2]:
		play("sergeant_whistle", enemy.position)


## Plays a sound when something has changed since the last look: the one named for its new state, or `any`.
## `what` needs a name of its own: two things can stand on the same spot.
func _turned(what: Variant, state: Variant, sounds: Dictionary, at: Variant, any := "") -> bool:
	var first := not _states.has(what)
	if not first and _states[what] == state:
		return false
	_states[what] = state
	var id: String = sounds.get(state, any)
	if not first and id != "":
		play(id, at)
	return not first


func _footsteps(world: Node2D) -> void:
	var player: Node2D = world.player
	var step := player.position.distance_to(_was_at)
	_was_at = player.position
	if step > 60.0 or player.dash_left > 0.0 or player.lying or player.seed_left > 0.0 or world.pulled() > 0.0:
		return
	_walked += step
	if _walked >= STEP:
		_walked = 0.0
		play("step_" + _ground(world.level, player.position), null)


## What somebody walks on there.
func _ground(level: Level, at: Vector2) -> String:
	var tile := Level.tile_of(at)
	return "mud" if level.tile_at(tile) == Level.POOL else STEPS.get(level.region_at(tile), "earth")


## Somebody is walking about near your body. The heavier, the slower and the lower.
func _prowl(world: Node2D, enemy: Node2D) -> void:
	if enemy.kind == "wasp" or enemy.under or enemy.hp <= 0.0 or _distance(enemy.position) > PROWL:
		_prowling.erase(enemy)
		return
	var stride: float = 26.0 + enemy.stats.radius
	var walk: Array = _prowling.get_or_add(enemy, [enemy.position, stride * randf()])
	walk[1] -= enemy.position.distance_to(walk[0])
	walk[0] = enemy.position
	if walk[1] <= 0.0:
		walk[1] = stride * randf_range(0.85, 1.15)
		play("prowl_" + _ground(world.level, enemy.position), enemy.position, remap(enemy.stats.radius, 14.0, 36.0, 1.1, 0.8))
