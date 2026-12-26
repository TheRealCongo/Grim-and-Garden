extends Control
## Ink that grows in from the edges: health, the mulch jar, growths and relics, the map, prompts and messages. Also opens
## the pause screen during a run, and the obituary and the potting bench after it.

const Ink := preload("res://ui/ink.gd")
const Book := preload("res://ui/book.gd")
const Sprouting := preload("res://ui/sprouting.gd")
const Belt := preload("res://ui/belt.gd")
const Bench := preload("res://ui/bench.gd")
const Ending := preload("res://ui/ending.gd")
const Between := preload("res://ui/between.gd")
const Won := preload("res://ui/won.gd")
const Credits := preload("res://ui/credits.gd")
const Difficulty := preload("res://ui/difficulty.gd")
const Epitaphs := preload("res://ui/epitaphs.gd")
const HowTo := preload("res://ui/how_to.gd")
const Report := preload("res://ui/report.gd")
const Settings := preload("res://ui/settings.gd")
const Sound := preload("res://sound.gd")
const Ledger := preload("res://ledger.gd")
const TreatTag := preload("res://ui/treat_tag.gd")
const Digging := preload("res://ui/digging.gd")
const MoldSaves := preload("res://ui/mold_saves.gd")
const Content := preload("res://content.gd")
const Level := preload("res://level.gd")

const HELP_TIME := 25.0
const ENDING_AFTER := 1.1  # seconds you may look at your own remains
const NEAR := 330.0  # vermin this close are what you are thinking about
## Said when it matters, until you have done it: what to press, and what it is good for.
const LESSONS := {
	"grow": ["", "The mulch mends you. Once the root under your health is full, you pick a growth"],
	"dead": ["play_dead", "Get out of reach, then hold it: most vermin leave a corpse alone"],
	"spray": ["spray", "Hold it to spray your mulch: it burns and slows"],
	"scoop": ["scoop", "Hold it to scoop up what they leave behind"],
	"compost": ["play_dead", "Hold it to lie down: your mulch turns into health, and into growths"],
	"gerald": ["play_dead", "That is Gerald. Play dead beside him and he will do the same, badly"],
	"trail": ["walk", "Follow the pale trail"],
	"seals": ["", "Win three wax seals to open the boss's gate. Red wax on your map shows where"],
}
const NEWS_WIDE := 800.0  # or it would lie on the list on the left
const NAMED := 6  # this many growths and relics are written out; older ones shrink to their picture

@onready var world: Node2D = owner

var screen: Control = null  # the pause screen, the obituary or the bench, while one is open
var _player: Node2D
var _gave_up := false
var _over_for := 0.0
var _clock := 0.0
var _flash := 0.0  # health just went down
var _last_hp := 0.0
var _begun := {}  # what you had when this run began: {seeds, upgrades, gerald}
var _played_dead := false
var _lay := 9.0  # seconds since you last lay down
var _threw := false  # the gourd grenade
var _tag: Control
var _caption: Node2D
var _mold: MoldSaves
var _shown := 1.0  # 0: gone, because a hand has you and that wants the screen to itself
var _lesson := ""
var _lesson_left := 0.0
var _parts: Array[Node2D] = []  # what seldom changes is kept as it was drawn: health and jar, the map, you on it, growths
var _drawn := []  # what each part was last drawn from, and the rest in the middle
var _smelled := {}  # what Worm Sense puts on the map
var _marks := []  # the places on the map: [which mark, where]
var _said := {}  # lesson -> how often; whoever has read it four times does not want it


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Ink.add_inputs()


func _ready() -> void:
	for draws: Callable in [_draw_vitals, _draw_map, _draw_you, _draw_growths]:
		var part := Node2D.new()
		part.show_behind_parent = true
		part.hide()
		part.draw.connect(draws.bind(part))
		add_child(part)
		_parts.append(part)
	_mold = MoldSaves.new()
	add_child(_mold)
	_caption = Node2D.new()
	_caption.draw.connect(_draw_caption)
	add_child(_caption)
	_tag = TreatTag.new(self)
	add_child(_tag)  # "New in the wardrobe"


func _enter_tree() -> void:
	if screen is Book:  # back from the title, with the run still paused
		get_tree().paused = true


# ---------------------------------------------------------------- the screens on top

func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("pause") and _can_pause():
		get_viewport().set_input_as_handled()
		_pause()


func _can_pause() -> bool:
	return screen == null and world.over == "" and is_visible_in_tree()


func _pause() -> void:
	var choices := {"close": "Keep digging", "carry": "What you carry", "controls": "Controls", "how_to": "How to Play", "settings": "Settings", "report": "Bugs and ideas", "abandon": "Give up", "title": "To the title"}
	if not Report.is_open():
		choices.erase("report")
	if world.daily != "":  # it does not wait for anybody
		choices.erase("title")
	_open(Book.new("Paused", choices, "carry", world.player))
	screen.chose.connect(_paused_chose)
	get_tree().paused = true
	Ink.sound("menu_pause")


func _open(what: Control) -> void:
	if screen != null:
		screen.queue_free()
	screen = what
	queue_redraw()
	if what != null:
		add_child(what)


## Something grows on you, and you say what. The world waits.
func _show_growths() -> void:
	_open(Sprouting.new(_player.choices, _player))
	screen.chose.connect(func(id: String):
		_player.grow(id)
		_player.world.view.sprouted()
		_close_growths())
	_player.world.view.sprout_ahead(_player.choices)
	get_tree().paused = true


## His belt is full and he wants another relic.
func _show_belt() -> void:
	_open(Belt.new(world.asking.id, _player))
	screen.chose.connect(func(out: String):
		world.swap(out)
		_close_growths())
	get_tree().paused = true


func _close_growths() -> void:
	_open(null)
	get_tree().paused = false


func _paused_chose(what: String) -> void:
	if what == "title":
		_to_title(true)
		return
	if what == "report":
		Ink.lay_over(screen, Report.new(world))
		return
	if what == "how_to":
		HowTo.show_over(screen, func(): pass)
		return
	_open(null)
	get_tree().paused = false
	if what == "close":
		Ink.sound("menu_pause", 1.15)
	if what == "abandon":
		_gave_up = true
		world.end_fight("left")
		world.finish("lost")


func _book() -> void:
	var result: String = "won" if world.over != "lost" else "gave_up" if _gave_up and world.progress.difficulty != "hardcore" else "lost"
	Ledger.run_over(result, Content.STRATA.find(world.strata) + 1, world.time, world.strata.boss if result == "won" else "" if _gave_up else world.player.killer, world.gerald_hit)
	if world.daily != "":
		Ledger.dug_daily(world.daily, result, Content.STRATA.find(world.strata) + 1, world.seals, world.time_above + world.time)


func _show_ending() -> void:
	var player = world.player
	var progress = world.progress
	var run := {"gave_up": _gave_up, "killer": player.killer, "time": world.time, "secrets": world.secrets_found, "deaths": Ledger.count("deaths"), "same_killer": 0,
		"boss_left": 0.0, "lying": _lay < 0.5, "cursed": player.relics.any(func(id): return Content.CURSED.has(id)), "played_dead": _played_dead, "jar": player.pack_total() / player.pack_max(),
		"gourd": "gourd" in player.relics, "threw": _threw, "could_afford": _within_reach(_begun.seeds) > 0, "upgrades": _begun.upgrades, "hit_gerald": Ledger.count("gerald_hit") > _begun.gerald,
		"number": progress.runs, "difficulty": progress.difficulty, "seeds": world.earned, "family": _family(), "spend": _within_reach(progress.seeds) > 0, "hook": _hook()}
	if world.boss != null and world.boss.awake:
		run.boss_left = world.boss.hp / world.boss.stats.hp
	if not _gave_up:
		run.same_killer = Ledger.killed_by(player.killer, world.strata.boss, Content.ENEMIES.has(player.killer) and player.killer not in Ledger.BOSSES)
	if world.daily != "":
		run.merge({"daily": world.daily, "seeds": 0, "hook": "That was today's.\nTomorrow there is another."}, true)
	run.line = Epitaphs.choose(run)
	run.headline = _headline(run)
	run.facts = _facts([["Wax seals", world.seals], ["Growths", player.growths()], ["Relics", player.relics.size()], ["Secrets", world.secrets_found]])
	Ledger.save_file()
	if world.over == "won":
		run.headline = world.strata.won
		_open(Won.new(run))
		screen.credits.connect(func():
			_open(Credits.new())
			screen.leave.connect(_to_title.bind(false)))
	else:
		_open(Ending.new(run))
	if world.daily == "":  # that one is dug once
		screen.again.connect(func(): Difficulty.ask(screen, progress, _dig))
		screen.bench.connect(_show_bench)
		screen.dig.connect(_dig)
	screen.leave.connect(_to_title.bind(false))


## The hole goes deeper: on with everything you have, or home with the key.
func _show_between() -> void:
	var player = world.player
	var below: int = Content.STRATA.find(world.strata) + 1
	_open(Between.new({"number": world.progress.runs + 1, "difficulty": world.progress.difficulty, "seeds": world.earned, "headline": world.strata.won, "boss": world.strata.boss, "key": world.strata.key, "next": Content.STRATA[below],
		"facts": _facts([["Secrets", world.secrets_found], ["Growths", player.growths()], ["Relics", player.relics.size()]]),
		"daily": world.daily, "hook": _hook() if world.daily == "" else "Today's grave goes deeper."}))
	screen.down.connect(func(): Digging.first(self, Content.STRATA[below], func():
		world.go_down()
		_new_grave()))
	screen.home.connect(func():
		world.go_home()
		_to_title(false))


## Another run. Another strata may have been chosen for it on the bench, and that has to be loaded first.
func _dig() -> void:
	Digging.first(self, Content.STRATA[clampi(world.progress.strata, 0, world.progress.open_strata() - 1)], world.start)


## For the paper: how long it took, and whatever is not nothing.
func _facts(list: Array) -> Array:
	var facts := [["Time below", _time()]]
	for fact in list:
		if fact[1] > 0 and facts.size() < 4:
			facts.append([fact[0], str(fact[1])])
	return facts


func _headline(run: Dictionary) -> String:
	if _gave_up:
		return ("%s takes nap" % Ledger.called) if Ledger.called != "" else "Undertaker takes nap"
	if run.deaths == 1:
		return ("%s digs own grave" % Ledger.called) if Ledger.called != "" else "Local digs own grave"
	if run.killer == world.strata.boss:
		return at_large(world.strata.boss_name)
	if run.seeds >= 20:
		return "Rich pickings at funeral"
	return [("%s undertaken" % Ledger.called) if Ledger.called != "" else "Undertaker undertaken", "Business is dead", "Funeral director attends own", "Hole filled at last"][run.number % 4]


## The paper leaves out the title: "Duke Rutabaga, the Overgrown Sovereign" would need four lines.
static func at_large(boss_name: String) -> String:
	return "%s still at large" % boss_name.get_slice(",", 0)


## What you used most, and what will therefore grow from you.
func _family() -> String:
	var most := {}
	for family in _player.composted:
		most[family] = _player.composted[family] + _player.pack[family]
	for id in _player.mutations:
		most[Content.MUTATIONS[id].family] += _player.mutation_cost()
	var best := "rotten"
	for family in most:
		if most[family] > most[best]:
			best = family
	return best


## How many of the upgrades so many seeds could buy one level of.
func _within_reach(seeds: int) -> int:
	return world.progress.UPGRADES.keys().filter(func(id): return world.progress.price(id) > 0 and world.progress.price(id) <= seeds).size()


func _hook() -> String:
	var progress = world.progress
	if progress.difficulty == "hardcore" and world.over == "lost":
		return "The shelves are bare.\nThat was the deal."
	var some := _within_reach(progress.seeds)
	if some > 0:
		return "Your %d seeds would buy %s at the potting bench." % [progress.seeds, "an upgrade" if some == 1 else "any of %d upgrades" % some]
	var next := ""
	for id: String in progress.UPGRADES:
		if progress.price(id) > 0 and (next == "" or progress.price(id) < progress.price(next)):
			next = id
	if next == "":
		return "There is nothing left to buy. No more excuses."
	var short: int = progress.price(next) - progress.seeds
	return "%s the %s at the potting bench." % ["One more seed buys" if short == 1 else "%d more seeds buy" % short, progress.UPGRADES[next].name]


func _show_bench() -> void:
	_open(Bench.new(world.progress, "Last grave: %s, %d %s, %d %s" % [_time(), world.seals, "seal" if world.seals == 1 else "seals", world.earned, "seed" if world.earned == 1 else "seeds"]))
	screen.dig.connect(_dig)
	screen.leave.connect(_to_title.bind(false))


func _time() -> String:
	var whole: int = int(world.time if world.daily == "" else world.time_above + world.time)
	return "%d:%02d" % [whole / 60, whole % 60]


## A run you keep waits in the title, paused as it is, and comes back from there.
func _to_title(keep: bool) -> void:
	var tree := get_tree()
	var title: Control = load("res://ui/title.tscn").instantiate()
	if world.daily == "":
		title.progress = world.progress  # otherwise the title gets its own from the shelf
	world.progress.save_file()
	tree.paused = false
	if keep:
		title.waiting = world
		tree.root.remove_child.call_deferred(world)
	else:
		world.queue_free()
	tree.root.add_child.call_deferred(title)
	tree.set_deferred("current_scene", title)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and is_inside_tree():
		close()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT and Settings.now.pause_away and is_inside_tree() and is_node_ready():
		_pause_away.call_deferred()  # nothing can be added to the tree while it is being told: the page would be missing, and the game stand still


func _pause_away() -> void:
	if is_inside_tree() and _can_pause():
		_pause()


## The game is about to end, on purpose. A hardcore grave you leave this way is yours.
func close() -> void:
	world.end_fight("left")
	if world.over == "" and world.progress.difficulty == "hardcore":
		world.finish("lost")
		if world.over == "lost":
			_book()
			_over_for = 0.01  # booked
	world.progress.save_file()
	Ledger.save_file()


func _physics_process(_delta: float) -> void:
	if world.over != "" and world.over != "won" and screen == null and world.daily == "" and _over_for > 0.6 and Input.is_action_just_pressed("restart"):
		world.start()


func _process(delta: float) -> void:
	_clock += delta
	Sound.follow(world)
	if world.player != _player:  # a new run
		_player = world.player
		_new_grave()
	if world.over == "":
		_lay = 0.0 if _player.looks_dead() else _lay + delta
		_played_dead = _played_dead or _player.looks_dead()
		_threw = _threw or _player.gourd_cooldown > 0.0
		_teach(delta)
	if screen is Sprouting:
		if _player.choices.is_empty():
			_close_growths()
	elif screen is Belt:
		if world.asking.is_empty():
			_close_growths()
	elif screen == null and world.over == "" and world.pulled() == 0.0 and not _player.choices.is_empty() and is_visible_in_tree():
		_show_growths()
	elif screen == null and world.over == "" and not world.asking.is_empty() and is_visible_in_tree():
		_show_belt()
	if world.over != "" and screen == null and is_visible_in_tree():
		if _over_for == 0.0:
			_book()
		_over_for += delta
		if world.over == "descended":
			_show_between()
		elif world.farewell > 0.0:  # the last boss is still sinking
			pass
		elif world.over == "won" or _over_for >= ENDING_AFTER or _gave_up:
			_show_ending()
	if world.over != "" and world.farewell <= 0.0:
		world.prepare(Content.STRATA[mini(world.progress.strata + 1, Content.STRATA.size() - 1) if world.over == "descended" else clampi(world.progress.strata, 0, world.progress.open_strata() - 1)], world.rng.state)
	if (world.descent > 0.0 or world.over == "descended") and world.progress.strata + 1 < Content.STRATA.size():
		var below: Dictionary = Content.STRATA[world.progress.strata + 1]  # it is loaded on the way down
		world.view.fetch(below, Between.pictures(below.boss, world.strata.boss))
	if _player.hp < _last_hp - 0.5:
		_flash = 1.0
	_last_hp = _player.hp
	if not get_tree().paused:
		_mold.follow(_player, get_viewport().get_canvas_transform() * (world.view.iso(_player.position) - Vector2(0, 38)), delta)
		if _mold.time == 0.0:  # health goes up then, and this was still a blow
			_flash = 1.0
	_flash = move_toward(_flash, 0.0, delta * 2.5)
	_shown = move_toward(_shown, 0.0 if world.snatched() or world.farewell > 0.0 else 1.0, delta / 0.3)
	_tag.modulate.a = _shown
	_tag.set_process(_shown > 0.0)  # or it would announce a treat to nobody
	# Once all is gone, only the word "skip" is left, from the moment it is true.
	var scene: float = world.FAREWELL_TIME - world.farewell if world.farewell > 0.0 else world.GRAB_TIME - world.descent
	if world.farewell > 0.0:  # and gone again before the picture is all sun
		scene = minf(scene, world.farewell)
	self_modulate.a = _shown if _shown > 0.0 else clampf((scene - (world.FAREWELL_SKIP if world.farewell > 0.0 else world.GRAB_SKIP)) / 0.3, 0.0, 0.8)
	var said: float = world.caption.left if screen == null and not world.caption.is_empty() and (world.banner_left <= 0.0 or world.over != "") else 0.0
	_caption.visible = said > 0.0
	if said > 0.0:  # slides in from the top edge and out again
		_caption.position.y = -90.0 * (1.0 - ease(clampf(minf(said, world.CAPTION_TIME - said) * 4.0, 0.0, 1.0), 0.4))
		_caption.queue_redraw()
	_redraw_changes()


## Draws again only what looks different now.
func _redraw_changes() -> void:
	var player := _player
	var view = world.view
	var any := [player, size, get_window().size, Ink.on_pad, screen]
	var gone := _shown <= 0.0 or screen is Ending or screen is Bench or screen is Sprouting or screen is Belt
	_mold.visible = not gone
	_mold.modulate.a = _shown
	for part in _parts:
		part.visible = not gone
		part.modulate.a = _shown
	if not gone:
		if Engine.get_process_frames() % 4 == 0 or _marks.is_empty():
			_marks = _places()
		var moving: float = _clock if player.bloated or player.hp < 0.3 * player.max_hp() else _flash
		var you: Transform2D = view.laid
		you.origin = player.position
		for part: Array in [
				[0, any, moving, player.pack.values(), player.pack_max(), player.hp, player.max_hp(), player.composted.values(), player.mutation_cost(), player.tier("mold")],
				[1, any, view.laid, view.map_texture, _marks, world.seals, world.progress.seeds, world.secrets_found, world.secrets_total],
				[2, any, you, player.facing],
				[3, any, player.mutations.duplicate(), player.tiers.duplicate(), player.synergies.duplicate(), player.relics.duplicate(), player.mold_used, player.gourd_cooldown]]:
			if _changed(part):
				_parts[part[0]].queue_redraw()
	# What is said in the middle, and how much of it shows.
	var thing: Dictionary = world.usable() if world.over == "" else {}
	var boss = world.boss if world.boss != null and world.boss.awake else world.guard()
	if _changed([4, any, gone, _shown <= 0.0, world.over, world.farewell > 0.0, minf((HELP_TIME - world.time) * 1.5, 1.0) if world.time < HELP_TIME else 0.0, boss.hp if boss != null else 0.0,
			minf(view.hint_left / 0.6, 1.0), thing.get("pos"), world.is_bound(thing) if not thing.is_empty() else false, world.things.size(), player.pack_total() >= world.THORN_MULCH,
			player.snared_left, player.lying, player.looks_dead(), player.bloated, _lesson, minf(_lesson_left * 2.0, 1.0), player.news, minf(player.news_left * 2.0, 1.0),
			world.banner, world.banner_tip, clampf(minf(world.banner_left * 2.0, (4.0 - world.banner_left) * 4.0), 0.0, 1.0), player.seed_left]):
		queue_redraw()


func _changed(part: Array) -> bool:
	if _drawn.size() <= part[0]:
		_drawn.resize(part[0] + 1)
	if _drawn[part[0]] == part:
		return false
	_drawn[part[0]] = part
	return true


func _teach(delta: float) -> void:
	if _player.spraying and Ledger.count("sprayed") == 0:
		Ledger.add("sprayed")
	var wanted := _needed()
	if wanted != _lesson and _said.get(wanted, 0) >= 4:
		wanted = ""
	if wanted == _lesson and wanted != "":
		_lesson_left = 1.0
	else:
		_lesson_left -= delta
		if _lesson_left <= 0.0:
			if wanted != "" and wanted != _lesson:
				_said[wanted] = _said.get(wanted, 0) + 1
			_lesson = wanted
			_lesson_left = 1.0


## The one thing worth knowing now that you have not done yet, or "".
func _needed() -> String:
	var mulch: float = _player.pack_total()
	if _player.lying:
		return "grow" if mulch > 0.0 and _player.looks_dead() and Ledger.count("compostings") <= 3 else ""
	if _player.seed_left > 0.0 or (world.boss != null and world.boss.awake):
		return ""
	if world.enemies.any(func(enemy): return enemy.alert and enemy.position.distance_to(_player.position) < NEAR):
		if Ledger.count("fooled") == 0 and _player.hp < 0.6 * _player.max_hp():
			return "dead"
		return "spray" if Ledger.count("sprayed") == 0 and mulch >= 25.0 and not _player.worn.has("pull") else ""
	if world.view.hint_left > 0.0:  # one thing at a time
		return ""
	if Ledger.count("scooped") < 30 and world.piles.any(func(pile): return pile.pos.distance_to(_player.position) < NEAR):
		return "scoop"
	if Ledger.count("compostings") < 2 and mulch >= 25.0:
		return "compost"
	var gerald = world.gerald
	if gerald != null and gerald.mode == "idle" and Ledger.count("gerald") == 0 and gerald.pos.distance_to(_player.position) < gerald.NEAR:
		return "gerald"
	if Ledger.count("runs") == 0 and world.time > 8.0 and _player.position.distance_to(world.level.places[0].pos) < 6.0 * Level.TILE:
		return "trail"
	return "seals" if world.seals == 0 and Ledger.count("seals") < 3 and world.time > HELP_TIME and world.time < HELP_TIME + 14.0 else ""


func _new_grave() -> void:
	_lesson = ""
	_last_hp = _player.hp
	_gave_up = false
	_played_dead = false
	_threw = false
	_begun = {"seeds": world.progress.seeds, "upgrades": world.progress.bought.size(), "gerald": Ledger.count("gerald_hit")}
	_over_for = 0.0
	_open(null)
	get_tree().paused = false


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	if _player == null or screen is Ending or screen is Bench or screen is Sprouting or screen is Belt:  # the way down is an Ending too
		return
	if _shown <= 0.0:
		if world.over == "" or world.farewell > 0.0:
			var x := size.x - Ink.width("skip", 19) - 22.0
			for off: Vector2 in [Vector2(-1.5, 0), Vector2(1.5, 0), Vector2(0, -1.5), Vector2(0, 1.5)]:  # readable on a pale floor too
				Ink.write(self, "skip", Vector2(x, size.y - 17) + off, 19, Ink.INK)
			Ink.write(self, "skip", Vector2(x, size.y - 17), 19, Ink.BONE)
			Ink.hint(self, "use", Vector2(x - Ink.hint_width("use", 26) - 9.0, size.y - 23), 26)
		return
	var y := size.y - 14.0  # the lowest free line in the middle
	var foe = world.boss if world.boss != null and world.boss.awake else world.guard()
	if foe != null and world.over == "":
		_draw_boss(foe)
		y -= 92.0
	elif world.time < HELP_TIME and world.over == "":
		_draw_help(minf((HELP_TIME - world.time) * 1.5, 1.0))
		y -= 50.0
	if world.over == "":
		if world.view.hint_left > 0.0:
			_draw_turn_hint(minf(world.view.hint_left / 0.6, 1.0))
		y = _draw_prompt(y)
		y = _draw_state(y)
		if _lesson != "" and world.usable().is_empty() and not _player.bloated and not world.peered:
			y -= 50.0
			_say(LESSONS[_lesson][0], LESSONS[_lesson][1], y, minf(_lesson_left * 2.0, 1.0))
	_draw_news(y)
	_draw_banner()
	if _player.seed_left > 0.0:
		Ink.draw(self, "blot", Vector2(size.x / 2.0 - 78, 128), 1.3)
		Ink.poster(self, "%.1f" % _player.seed_left, Vector2(size.x / 2.0, 202), 48, Ink.OCHRE, true)


## A strip of ink with writing in it, standing on `bottom`. Returns where the next one may stand.
func _pill(text: String, bottom: float, color := Ink.BONE, picture := "", part := -1.0) -> float:
	var wide := Ink.width(text, 22) + (112.0 if picture != "" else 76.0)
	var box := Rect2(size.x / 2.0 - wide / 2.0, bottom - 46.0, wide, 46.0)
	Ink.strip(self, "pill", box, 40)
	var x := box.position.x + 38.0
	if picture != "":
		Ink.icon(self, picture, Vector2(x + 12.0, box.get_center().y), 36)
		x += 36.0
	Ink.write(self, text, Vector2(x, box.get_center().y + 7.0), 22, color)
	if part >= 0.0:
		draw_line(Vector2(x, box.end.y - 8.0), Vector2(x + (Ink.width(text, 22)) * part, box.end.y - 8.0), Ink.RUST.lightened(0.2), 4.0)
	return box.position.y - 4.0


## What gets rid of it depends on what he has on his back.
func _overfull() -> String:
	return "Overfull! Cough or lie down" if _player.can("the_cough") else "Overfull! Lie down" if _player.worn.has("pull") else "Overfull! Spray or lie down"


func _draw_vitals(on: Node2D) -> void:
	var player := _player
	var full: float = player.pack_total() / player.pack_max()
	if player.bloated:
		Ink.strip(on, "stain_row", Rect2(96, 74, 342, 46), 36)
	if player.tier("mold") > 0:  # under its tufts, see ui/mold_saves.gd
		Ink.strip(on, "stain_row", Rect2(MoldSaves.ROW - Vector2(44, 25), Vector2(MoldSaves.APART * player.tier("mold") + 62.0, 50)), 36)
	Ink.draw(on, "stain_left", Vector2.ZERO)
	if player.bloated:
		Ink.write(on, "Ripe! Let them come close" if player.grew("comfy_rot") else _overfull(), Vector2(130, 106), 21, Ink.GROWN.rotten if fmod(_clock, 0.6) < 0.42 else Ink.BONE)
	# The jar, filled from the bottom with what you carry.
	var jar := Vector2(12, 4)
	if player.bloated:
		jar += Vector2(sin(_clock * 41.0), cos(_clock * 37.0)) * 1.4
	Ink.draw(on, "pack_back", jar)
	var from := 0.06  # where the glass begins and ends within its picture
	for family in player.pack:
		var to: float = from + 0.75 * minf(player.pack[family] / player.pack_max(), 1.0)
		if to > from:
			Ink.draw_part(on, "pack_" + family, jar, from, to, 1.0, true)
			var line := jar.y + 130.0 * (1.0 - to)
			on.draw_line(Vector2(jar.x + 9, line), Vector2(jar.x + 83, line - 1.5), Ink.INK, 2.2)
		from = to
	Ink.draw(on, "pack_front", jar)
	if player.bloated:  # the lid has blown off
		on.draw_set_transform(jar + Vector2(52, 14 - 5.0 * absf(sin(_clock * 9.0))), -0.28)
		Ink.draw(on, "pack_lid", Vector2(-46, -17))
		on.draw_set_transform(Vector2.ZERO)
	else:
		Ink.draw(on, "pack_lid", jar + Vector2(0, -1))
	Ink.write_middle(on, "%d/%d" % [player.pack_total(), player.pack_max()], Vector2(57, 151), 20, Ink.GROWN.rotten if player.bloated else Ink.BONE)
	# Health: a coffin with what is left of you in it.
	var part := clampf(player.hp / player.max_hp(), 0.0, 1.0)
	var low: bool = part < 0.3 and player.hp > 0.0
	Ink.draw(on, "health_back", Vector2(146, 9), 0.8)
	if part > 0.0:
		Ink.draw_part(on, "health_fill", Vector2(146, 9), 0.0, lerpf(0.05, 1.0, part), 0.8)
	if _flash > 0.0:
		Ink.draw(on, "health_back", Vector2(146, 9), 0.8, Color(3, 3, 3, _flash * 0.6))
	var beat := 1.0 + (0.14 * maxf(sin(_clock * 9.0), 0.0) if low else 0.0) + 0.2 * _flash
	on.draw_set_transform(Vector2(126, 29), 0.0, Vector2.ONE * beat)
	Ink.draw(on, "heart", Vector2(-24, -26))
	on.draw_set_transform(Vector2.ZERO)
	Ink.write_middle(on, "%d / %d" % [ceili(player.hp), player.max_hp()], Vector2(250, 37), 23, Ink.BONE)
	# The next growth: a root on its way to a flower.
	var grown: float = clampf((player.composted.rotten + player.composted.bloom + player.composted.burrow) / player.mutation_cost(), 0.0, 1.0)
	Ink.draw(on, "bud_back", Vector2(112, 52), 0.92)
	Ink.draw_part(on, "bud_fill", Vector2(112, 52), 0.0, grown * 0.86, 0.92)


## From tiles to the map on the screen.
func _map_lies() -> Transform2D:
	var wide := Vector2(world.level.size)
	var zoom := 236.0 / (wide.x + wide.y)
	var turned: Transform2D = world.view.laid.scaled_local(Vector2(zoom, zoom))
	turned.origin = Vector2(size.x - 134.0, 71) - turned.basis_xform(wide / 2.0)
	return turned


## The map lies the way the world is seen, and turns along with it.
func _draw_map(on: Node2D) -> void:
	var level = world.level
	var corner := Vector2(size.x - 262.0, 2)
	Ink.draw(on, "stain_right", Vector2(size.x - 290.0, 0))
	var middle := corner + Vector2(128, 69)
	var turned := _map_lies()
	var sheet: Transform2D = world.view.laid * world.view.GROUND.affine_inverse()  # the paper is painted for the usual view
	sheet.origin = middle - sheet.basis_xform(middle)
	on.draw_set_transform_matrix(sheet)
	Ink.draw(on, "map_sheet", corner)
	on.draw_set_transform_matrix(turned)
	on.draw_texture(world.view.map_texture, Vector2.ZERO)
	on.draw_set_transform_matrix(sheet)
	Ink.draw(on, "map_edge", corner)
	on.draw_set_transform(Vector2.ZERO)
	var north := middle + turned.basis_xform(Vector2(-0.5, -0.5) * minf(level.size.x, level.size.y)) * 0.82
	on.draw_circle(north, 9.0, Color(Ink.PAPER, 0.9))
	Ink.write_middle(on, "N", north + Vector2(0, 6), 17, Ink.BLOOD, Ink.tall)
	for mark: Array in _marks:
		if mark[0] == "seal":
			Ink.draw(on, "wax", turned * mark[1] - Vector2(10, 10), 0.72)
		elif mark[0] == "dot":
			on.draw_circle(turned * mark[1], 3.6, Ink.INK)
			on.draw_circle(turned * mark[1], 2.6, mark[2])
		else:
			Ink.draw(on, "mark_" + mark[0], turned * mark[1] - Vector2(11, 12), 0.85)
	var x := size.x - 214.0
	for i in world.SEALS_NEEDED:
		Ink.draw(on, "wax" if i < world.seals else "wax_none", Vector2(x - 2 + i * 27, 141), 0.82)
	Ink.write(on, "seals %d/%d" % [mini(world.seals, world.SEALS_NEEDED), world.SEALS_NEEDED], Vector2(x + 86, 160), 19, Ink.BONE)
	Ink.draw(on, "seed", Vector2(x + 2, 166), 0.8)
	Ink.write(on, str(world.progress.seeds), Vector2(x + 28, 186), 20, Ink.OCHRE)
	Ink.draw(on, "eye", Vector2(size.x - 142, 168), 0.85)
	Ink.write(on, "%d/%d secrets" % [world.secrets_found, world.secrets_total], Vector2(size.x - 104, 186), 18, Ink.BONE)


func _draw_you(on: Node2D) -> void:
	var turned := _map_lies()
	var way: Vector2 = turned.basis_xform(_player.facing)
	on.draw_set_transform(turned * (_player.position / Level.TILE), way.angle() + PI / 2.0)
	Ink.draw(on, "mark_you", Vector2(-13, -13))


## The places that are on the map by now.
func _places() -> Array:
	var marks := []
	for place in world.level.places:
		var known: bool = place.visited or (place.type != "secret" and not place.get("hidden", false) and (world.level.is_seen(Level.tile_of(place.pos)) or world.progress.level("map") > 0 or place.type == "loot"))  # the mini-boss that sleeps is on the map from the start
		if (not known and place.type != "boss") or place.type == "arena":
			continue
		var done: bool = place.state == "done"
		var mark: String = "secret" if place.type in ["nook", "evening"] else place.type if place.type in ["start", "boss", "secret"] else "done" if done else "seal" if world.holds_seal(place) else "place"
		marks.append([mark, place.pos / Level.TILE])
	if _player.grew("worm"):
		var shut: int = world.level.tiles.count(Level.CRACKED) + world.level.tiles.count(Level.THORNS)
		if _smelled.get("shut") != shut or _smelled.get("level") != world.level:
			var wide: int = world.level.size.x
			_smelled = {"shut": shut, "level": world.level, "at": range(world.level.tiles.size()).filter(func(i): return world.level.tiles[i] in [Level.CRACKED, Level.THORNS]).map(func(i): return ["secret", Vector2(i % wide + 0.5, i / wide + 0.5)])}
		marks.append_array(_smelled.at)
	if _player.tier("worm") >= 2:  # what lies about and who digs, in steps of half a tile
		var dots: Array = world.piles.map(func(pile): return ["dot", (pile.pos / Level.TILE * 2.0).round() / 2.0, Ink.GROWN[pile.family]])
		dots.append_array(world.enemies.filter(func(enemy): return enemy.stats.has("burrows")).map(func(enemy): return ["dot", (enemy.position / Level.TILE * 2.0).round() / 2.0, Ink.RUST]))
		marks = dots + marks
	return marks


## Creeps in from the left edge, one line for each thing, no further than there are things.
func _draw_growths(on: Node2D) -> void:
	var things := []
	for id in _player.mutations:
		var info: Dictionary = Content.MUTATIONS[id]
		var used: bool = id == "mold" and _player.mold_used >= _player.tier("mold")
		things.append([id, info.name + ["", "", " II", " III"][_player.tier(id)] + (", used up" if used else ", %d left" % (_player.tier(id) - _player.mold_used) if id == "mold" else ""), Ink.PALE if used else Ink.GROWN[info.family]])
	for id in _player.synergies:
		things.append([id, Content.SYNERGIES[id].name, Color("9cc4c2")])
	for id in _player.relics:
		if id != "gourd":
			things.append([id, (Content.CURSED if Content.CURSED.has(id) else Content.RELICS)[id].name, Ink.PALE if id == "dandelion" and _player.dandelion_used else Color("e58a78") if Content.CURSED.has(id) else Ink.BONE])
	if "gourd" in _player.relics:  # last, so its button stays in sight
		things.append(["gourd", Content.RELICS.gourd.name, Ink.BONE])
	var crowd := maxi(things.size() - NAMED, 0) if things.size() > NAMED + 2 else 0
	var y := size.y - 28.0
	for i in range(things.size() - 1, crowd - 1, -1):
		var id: String = things[i][0]
		var wide := Ink.width(things[i][1], 20) + 84.0
		var at := Vector2(30, y)
		if id == "gourd":
			wide += 44.0
		Ink.strip(on, "stain_row", Rect2(-4, y - 22, wide, 46), 36)
		if id == "gourd" and _player.gourd_cooldown > 0.0:
			Ink.icon(on, id, at, 38, Color(0.35, 0.3, 0.38))
			Ink.write_middle(on, str(ceili(_player.gourd_cooldown)), at + Vector2(0, 8), 23, Ink.BONE)
			on.draw_line(Vector2(54, y + 15), Vector2(54 + (wide - 100.0) * (1.0 - _player.gourd_cooldown / _player.GOURD_TIME), y + 15), Ink.OCHRE, 3.0)
			Ink.write(on, things[i][1], Vector2(54, y + 6), 20, Ink.PALE)
		else:
			Ink.icon(on, id, at, 40)
			Ink.write(on, things[i][1], Vector2(54, y + 6), 20, things[i][2])
			if id == "gourd":
				Ink.hint(on, "throw", Vector2(wide - 60.0, y), 27)
		y -= 37.0
	for row in ceili(crowd / 5.0):
		var here := mini(crowd - row * 5, 5)
		Ink.strip(on, "stain_row", Rect2(-4, y - 22, here * 38.0 + 32.0, 46), 36)
		for i in here:
			Ink.icon(on, things[row * 5 + i][0], Vector2(28 + i * 38, y), 36)
		y -= 37.0


func _draw_boss(foe: Node2D) -> void:
	var at := Vector2(size.x / 2.0 - 312.0, size.y - 58.0)
	Ink.strip(self, "stain_low", Rect2(at.x - 34, size.y - 100, 692, 100), 60)
	Ink.draw(self, "boss_back", at + Vector2(25, 0), 0.92)
	Ink.draw_part(self, "boss_fill", at + Vector2(25, 0), 0.0, lerpf(0.02, 1.0, clampf(foe.hp / foe.stats.hp, 0.0, 1.0)), 0.92)
	Ink.poster(self, world.strata.boss_name if foe == world.boss else foe.title, Vector2(size.x / 2.0, size.y - 64.0), 24, Ink.BONE, true)


func _draw_help(shown: float) -> void:
	var words := [["walk", "walk"], ["shovel", _player.held.verb], ["dash", "dash"], ["scoop", "scoop"], ["spray", _player.worn.verb], ["play_dead", "play dead"]]
	var wide := 36.0
	for word in words:
		wide += Ink.hint_width(word[0], 29) + 32.0 + Ink.width(word[1], 20)
	var x := (size.x - wide) / 2.0
	var drop := (1.0 - shown) * 56.0
	Ink.strip(self, "stain_low", Rect2(x - 16, size.y - 52 + drop, wide + 20, 56), 60)
	x += 30.0
	for word in words:
		x += Ink.hint(self, word[0], Vector2(x, size.y - 22 + drop), 29) + 8.0
		Ink.write(self, word[1], Vector2(x, size.y - 15 + drop), 20, Ink.BONE)
		x += Ink.width(word[1], 20) + 24.0


## Shown once, near the first thing that hides something.
func _draw_turn_hint(shown: float) -> void:
	_say("turn", "Some things only look solid from the front", 196, shown)


## A strip of ink with a button to press, if there is one, and what it does.
func _say(action: String, words: String, top: float, shown: float) -> void:
	var button := Ink.hint_width(action, 30) + 12.0 if action != "" else 0.0
	var wide := Ink.width(words, 22) + button + 76.0
	var box := Rect2((size.x - wide) / 2.0, top, wide, 50)
	Ink.strip(self, "pill", box, 40, Color(1, 1, 1, shown))
	var x := box.position.x + 38.0
	if action != "":
		Ink.hint(self, action, Vector2(x, box.get_center().y), 30, Ink.on_pad, Color(1, 1, 1, shown))
	Ink.write(self, words, Vector2(x + button, box.get_center().y + 7), 22, Color(Ink.BONE, shown))


## What you could take or open, on a slip of paper.
func _draw_prompt(bottom: float) -> float:
	var thing: Dictionary = world.usable()
	if thing.is_empty():
		return bottom
	var title := ""
	var text := ""
	var color := Ink.INK
	var bound: bool = world.is_bound(thing)
	if thing.kind == "relic":
		var info: Dictionary = (Content.CURSED if thing.cursed else Content.RELICS)[thing.id]
		title = ("Take " if not bound else "") + info.name
		text = info.text
		if thing.cursed:
			color = Ink.BLOOD
		if bound:
			text += "\n" + world.bond(thing)
		elif world.things.any(func(other): return other != thing and other.get("group", 0) == thing.group):
			text += "\nThe other one crumbles."
		if not bound and thing.id not in _player.relics and _player.relics.size() >= _player.LOOPS:
			text += "\nYour belt is full. One would have to go back."
	elif thing.kind == "abyss":
		title = "Peer into the abyss"
		text = "Take what you want from up here first"
	else:
		title = "Feed the thorn gate"
		text = "It wants %d mulch" % world.THORN_MULCH if _player.pack_total() >= world.THORN_MULCH else "Not enough mulch. It takes %d health instead" % world.THORN_BLOOD
	var lines := text.split("\n")
	var wide := Ink.width(title, 28, Ink.tall) + 60.0
	for line in lines:
		wide = maxf(wide, Ink.width(line, 20))
	wide += 118.0 if thing.kind == "relic" else 56.0
	var high := 62.0 + lines.size() * 24.0
	var box := Rect2((size.x - wide) / 2.0, bottom - high, wide, high)
	Ink.strip(self, "slip", box, 24)
	var x := box.position.x + 26.0
	if thing.kind == "relic":
		Ink.icon(self, thing.id, Vector2(x + 26, box.position.y + high / 2.0 - 2), 58)
		x += 68.0
	var after := x
	if bound:
		Ink.draw(self, "lock", Vector2(x, box.position.y + 12), 0.46)
		after += 36.0
	else:
		after += Ink.hint(self, "use", Vector2(x, box.position.y + 28), 30) + 10.0
	Ink.write(self, title, Vector2(after, box.position.y + 38), 28, color, Ink.tall)
	for i in lines.size():
		Ink.write(self, lines[i], Vector2(x, box.position.y + 66 + i * 24), 20, Ink.BLOOD if bound and i == 1 else Ink.INK)
	return box.position.y - 4.0


## What is being done to you, or what you are pretending.
func _draw_state(bottom: float) -> float:
	if _player.snared_left > 0.0:
		bottom = _pill("Tangled in a tripwire!", bottom, Color("e58a78"), "", minf(_player.snared_left / world.WIRE_SNARE, 1.0))
	if _player.lying:
		bottom = _pill("They think you are dead" if _player.looks_dead() else "Lie still...", bottom, Ink.GROWN.rotten if _player.looks_dead() else Ink.PALE, "mold" if _player.looks_dead() else "")
	return bottom


## What a boss says to you: a slip of paper at the top edge, between the jar and the map, where nobody fights.
func _draw_caption() -> void:
	if world.caption.is_empty():
		return
	var most := size.x - 2.0 * 300.0
	var letters := Ink.fitting(world.caption.text, most - 60.0, 25)
	var wide := maxf(Ink.width(world.caption.text, letters), 150.0) + 60.0
	var box := Rect2((size.x - wide) / 2.0, 6, wide, 70)
	Ink.strip(_caption, "slip", box, 24)
	Ink.write_middle(_caption, world.caption.who, box.position + Vector2(wide / 2.0, 24), 18, Ink.BLOOD, Ink.tall)
	Ink.write_middle(_caption, world.caption.text, box.position + Vector2(wide / 2.0, 50), letters)


func _draw_news(bottom: float) -> void:
	if _player.news_left > 0.0:
		var shown := minf(_player.news_left * 2.0, 1.0)
		var lines := PackedStringArray([_player.news])
		if Ink.width(_player.news, 22) + 64.0 > NEWS_WIDE:  # what it is, and below that what it does
			lines = _player.news.split(": ", true, 1)
		var longest: String = lines[-1]
		var wide := minf(Ink.width(longest, 22) + 64.0, NEWS_WIDE)
		var tall := 30.0 + 24.0 * lines.size()
		var box := Rect2((size.x - wide) / 2.0, bottom - tall, wide, tall)
		Ink.strip(self, "slip", box, 24, Color(1, 1, 1, shown))
		var at := box.get_center() + Vector2(-2, 6 - 12.0 * (lines.size() - 1))
		for i in lines.size():
			var title := i < lines.size() - 1
			Ink.write_middle(self, lines[i], at + Vector2(0, 24.0 * i), Ink.fitting(longest, wide - 40.0, 22), Color(Ink.BLOOD if title else Ink.INK, shown))


## The name of a place drips in from the top edge.
func _draw_banner() -> void:
	if world.banner_left <= 0.0 or world.over != "":
		return
	var drop := -130.0 * (1.0 - ease(clampf(minf(world.banner_left * 2.0, (4.0 - world.banner_left) * 4.0), 0.0, 1.0), 0.4))
	var wide := clampf(maxf(Ink.width(world.banner.to_upper(), 36, Ink.tall), Ink.width(world.banner_tip, 20)) + 130.0, 330.0, 580.0)
	var tip := Ink.fitting(world.banner_tip, wide - 110.0, 20)
	Ink.strip(self, "stain_top", Rect2((size.x - wide) / 2.0, drop - 4, wide, 100 if world.banner_tip != "" else 66), 70)
	var room := wide - 80.0
	if _player.tier("mold") > 0:  # the long names end before its tufts
		room = minf(room, size.x - 2.0 * (MoldSaves.ROW.x + MoldSaves.APART * _player.tier("mold") - 8.0))
	Ink.poster(self, world.banner, Vector2(size.x / 2.0, 43 + drop), Ink.fitting(world.banner.to_upper(), room, 36, Ink.tall), Ink.BONE, true)
	Ink.write_middle(self, world.banner_tip, Vector2(size.x / 2.0, 70 + drop), tip, Ink.PALE)
