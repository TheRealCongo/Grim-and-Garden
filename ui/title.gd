extends Control
## The title screen. A run left from the pause screen waits here, untouched, until you go back to it.

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Dig := preload("res://ui/dig.gd")
const Bench := preload("res://ui/bench.gd")
const Book := preload("res://ui/book.gd")
const Settings := preload("res://ui/settings.gd")
const Tag := preload("res://ui/tag.gd")
const Difficulty := preload("res://ui/difficulty.gd")
const LedgerBook := preload("res://ui/ledger_book.gd")
const Wardrobe := preload("res://ui/wardrobe.gd")
const Credits := preload("res://ui/credits.gd")
const Timelapse := preload("res://ui/timelapse.gd")
const HowTo := preload("res://ui/how_to.gd")
const Outfit := preload("res://ui/outfit.gd")
const Ledger := preload("res://ledger.gd")
const Sound := preload("res://sound.gd")
const Progress := preload("res://progress.gd")
const Digging := preload("res://ui/digging.gd")
const View := preload("res://view.gd")
const World := preload("res://world.gd")
const Content := preload("res://content.gd")

const WORLD := "res://world.tscn"
const BED := Vector2(1066, 588)  # the middle of what sleeps there
const LEAVES := [Color("a04526"), Color("c99b48"), Color("a04526"), Color("80577a")]

var progress: RefCounted = Progress.new()
var waiting: Node2D = null  # a paused run
var menu := Control.new()
var planks := {}
var screen: Control = null  # the bench, the settings or one of the others, while one is open
var outfit: Array[String] = ["undertaker"]  # what he digs in
var _calling := false  # there are seeds to spend, and the bench has not been looked at
var clock := 0.0
var _dark := ColorRect.new()
var _falling: Array[Dictionary] = []
var _leaving := false


func _ready() -> void:
	Ink.add_inputs()
	if waiting == null:
		progress.load_file()
	if progress.path != "":  # tests keep their hands off the real files
		Settings.open(Settings.FILE)
		if Settings.starts_again():
			process_mode = PROCESS_MODE_DISABLED  # the next one takes over from here
			hide()
			return
	if Ledger.path == "" and progress.path == Progress.FILE:
		Ledger.open(Ledger.FILE)
	if waiting == null:
		progress.choose(Ledger.difficulty)
	Ledger.save_file()
	_dress()
	Sound.music("title")
	Sound.ambience("")
	progress.strata = clampi(progress.strata, 0, progress.open_strata() - 1)
	for i in 16:
		_falling.append({"at": Vector2(randf_range(600, 1400), randf() * 420), "fall": randf_range(16, 34), "phase": randf() * TAU, "size": randf_range(4, 7), "color": LEAVES[i % 4]})
	for part: Control in [menu, _dark]:
		part.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(part)
		part.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_dark.color = Ink.INK
	create_tween().tween_property(_dark, "color:a", 0.0, 0.6)
	planks.dig = Dig.new(progress, "Dig a Grave" if waiting == null else "Back to your Grave", Rect2(314, 456, 380, 86), -0.045, waiting != null)
	planks.dig.dug.connect(_dig)
	planks.bench = Plank.new("Potting Bench", Rect2(404, 545, 304, 58), 0.045)
	planks.settings = Plank.new("Settings", Rect2(346, 601, 246, 54), -0.03)
	planks.quit = Plank.new("Quit", Rect2(462, 657, 206, 52), 0.035)
	if _is_deadly():
		planks.quit = Plank.new("Quit, and be buried", Rect2(414, 656, 290, 54), 0.03)
	planks.how_to = Tag.new("How to Play", Rect2(720, 456, 172, 46), -0.02)
	planks.ledger = Tag.new("The Ledger", Rect2(726, 506, 168, 46), 0.03)
	planks.wardrobe = Tag.new("The Wardrobe", Rect2(716, 556, 178, 46), -0.03)
	planks.wardrobe.fresh = func(): return Ledger.fresh.size()
	planks.credits = Tag.new("The Credits", Rect2(726, 606, 162, 46), 0.02)
	planks.timelapse = Tag.new("How it was dug", Rect2(716, 656, 178, 46), -0.025)
	_calling = waiting == null and progress.UPGRADES.keys().any(func(id): return progress.price(id) > 0 and progress.price(id) <= progress.seeds)
	for what: String in planks:
		menu.add_child(planks[what])
		if what != "dig":
			planks[what].pressed.connect(_choose.bind(what))
	planks.dig.focus_neighbor_top = planks.dig.get_path_to(planks.quit)
	planks.quit.focus_neighbor_bottom = planks.quit.get_path_to(planks.dig)
	planks.dig.grab_focus()


func _choose(what: String) -> void:
	if _leaving:
		return
	match what:
		"bench":
			_calling = false
			screen = Bench.new(progress, "", waiting != null)
			screen.dig.connect(_teach)
			screen.leave.connect(_close.bind("bench"))
			_show_screen()
		"settings":
			screen = Book.new("Settings", {"settings": "Settings", "controls": "Controls", "close": "Back"}, "settings")
			screen.may_restart = waiting == null
			screen.chose.connect(func(_answer): _close("settings"))
			_show_screen()
		"how_to", "ledger", "wardrobe", "credits", "timelapse":
			screen = {"how_to": HowTo, "ledger": LedgerBook, "wardrobe": Wardrobe, "credits": Credits, "timelapse": Timelapse}[what].new()
			screen.leave.connect(_close.bind(what))
			_show_screen()
		"quit":
			_forget_run()
			get_tree().quit()


func _show_screen() -> void:
	menu.hide()
	add_child(screen)
	move_child(_dark, -1)


func _close(from: String) -> void:
	if _leaving:
		return
	screen.queue_free()
	screen = null
	menu.show()
	Sound.music("title")  # the credits have their own
	planks.dig.shown = progress.strata
	_dress()
	planks[from].grab_focus()


func _dress() -> void:
	for id in outfit:
		Ink.forget(id)
	outfit = Outfit.layers(JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json")).characters)


## Whether leaving the game now is a death.
func _is_deadly() -> bool:
	return waiting != null and waiting.over == "" and progress.difficulty == "hardcore"


## A new grave first asks how hard it should be.
func _dig() -> void:
	if waiting != null:
		_go()
	elif not _leaving:
		Difficulty.ask(self, progress, _teach)
		move_child(_dark, -1)


## Whoever has never dug before is shown how, once.
func _teach() -> void:
	if waiting == null and HowTo.is_due():
		HowTo.show_over(self, _go, true)
		move_child(_dark, -1)
	else:
		_go()


## Into the ground: the screen goes black, then the run starts or goes on.
func _go() -> void:
	if _leaving:
		return
	_leaving = true
	if waiting == null:
		World.prepare(_strata())
		add_child(Digging.new(_strata(), _enter, [WORLD]))
		return
	_dark.mouse_filter = MOUSE_FILTER_STOP
	var tween := create_tween()
	tween.tween_property(_dark, "color:a", 1.0, 0.35)
	tween.tween_interval(0.05)
	tween.tween_callback(_enter)


func _strata() -> Dictionary:
	return Content.STRATA[clampi(progress.strata, 0, progress.open_strata() - 1)]


func _enter() -> void:
	var world := waiting
	if world == null:
		world = load(WORLD).instantiate()
		world.progress = progress
	waiting = null
	var tree := get_tree()
	tree.root.add_child(world)
	tree.current_scene = world
	queue_free()


func _forget_run() -> void:
	if waiting != null:
		waiting.get_node("HudLayer/Hud").close()  # the seeds it found stay yours; a hardcore grave does not
		waiting.free()
		waiting = null


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		_forget_run()


func _input(event: InputEvent) -> void:
	Ink.notice(event)


func _process(delta: float) -> void:
	clock += delta
	if waiting == null and clock > 0.7:  # the grave is got ready while you look around
		View.fetch(_strata(), [WORLD])
		if not _leaving:
			World.prepare(_strata())
	for leaf in _falling:
		leaf.at += Vector2(sin(clock * 0.9 + leaf.phase) * 26.0 - 12.0, leaf.fall) * delta
		if leaf.at.y > 415.0:
			leaf.at = Vector2(randf_range(700, 1400), -12)
	if _calling:  # it nods, now and then
		planks.bench.tilt = 0.045 + 0.05 * sin(clock * 16.0) * maxf(0.0, 1.0 - fmod(clock, 2.6) / 0.8)
	if screen == null or screen is Book:  # the others cover everything
		queue_redraw()


func _draw() -> void:
	Ink.draw(self, "title_back", Vector2.ZERO)
	# He breathes. Now and then he has heard something.
	var breath := sin(clock * 0.9)
	draw_set_transform(BED + Vector2(0, 150), 0.0, Vector2(1.0 + breath * 0.008, 1.0 - breath * 0.012))
	Ink.draw(self, "sleeper", Vector2(-200, -320))
	var awake := fmod(clock, 17.0)
	if awake > 11.0 and awake < 14.0 and not (awake > 12.3 and awake < 12.42):
		Ink.draw(self, "sleeper_eyes", Vector2(-200, -320))
	draw_set_transform(Vector2(1150, 424), sin(clock * 0.9 + 0.5) * 0.04 + (0.05 * sin(clock * 30.0) if awake > 11.0 and awake < 11.3 else 0.0))
	Ink.draw(self, "sleeper_leaves", Vector2(-92, -116))
	draw_set_transform(Vector2.ZERO)
	draw_set_transform(BED + Vector2(4, -122 - breath * 3.5), -0.13)  # it is Gerald's, and Gerald's hat
	Ink.draw(self, "x_gerald_bowler", Vector2(-55, -62), 1.2)
	draw_set_transform(Vector2.ZERO)
	Ink.draw(self, "open_grave", Vector2(870, 335))
	var beat := fmod(clock, 1.5)  # one heave of the shovel, then a breath
	if awake > 11.0 and awake < 14.6 or fmod(clock, 9.0) > 6.0 or beat >= Ink.lasts("undertaker", "scoop"):
		Outfit.undertaker(self, outfit, "idle", clock, 1, Vector2(938, 392), 0.82)
	else:
		Outfit.undertaker(self, outfit, "scoop", beat, 2, Vector2(938, 392), 0.82)
	for leaf in _falling:
		draw_set_transform(leaf.at, clock * 1.3 + leaf.phase, Vector2(1.0, 0.35 + 0.65 * absf(sin(clock * 1.7 + leaf.phase))))
		draw_colored_polygon(PackedVector2Array([Vector2(-leaf.size, 0), Vector2(0, -leaf.size * 0.55), Vector2(leaf.size, 0), Vector2(0, leaf.size * 0.55)]), leaf.color)
	draw_set_transform(Vector2.ZERO)
	if screen == null:
		Ink.draw(self, "logo", Vector2(30, 14), 1.02)
		_draw_kept()
		var version: String = ProjectSettings.get_setting("application/config/version")
		Ink.write(self, version, Vector2(1264 - Ink.width(version, 18), 28), 18)


## What survived so far, on a luggage label.
func _draw_kept() -> void:
	draw_set_transform(Vector2(34, 562), -0.05)
	Ink.draw(self, "tag", Vector2.ZERO, 0.94)
	var buried := "never buried yet" if progress.runs == 0 else "buried once" if progress.runs == 1 else "buried %d times" % progress.runs
	if progress.difficulty == "hardcore":
		buried = "Hardcore, " + buried
	Ink.write_middle(self, buried, Vector2(106, 34), Ink.fitting(buried, 186, 21))
	Ink.write_middle(self, "%d heirloom %s" % [progress.seeds, "seed" if progress.seeds == 1 else "seeds"], Vector2(106, 59), 21)
	draw_set_transform(Vector2.ZERO)
	var many: bool = progress.keys.size() > 2
	var y := 645.0 if many else 662.0
	for strata in Content.STRATA:
		if strata.boss in progress.keys:
			Ink.draw(self, "key", Vector2(42, y - 11), 0.56)
			Ink.write(self, strata.key, Vector2(90, y + 6), 18, Ink.BONE)
			y += 21.0 if many else 24.0
