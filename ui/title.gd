extends Control
## The title screen. A run left from the pause screen waits here, untouched, until you go back to it.

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Dig := preload("res://ui/dig.gd")
const Book := preload("res://ui/book.gd")
const Greenhouse := preload("res://ui/greenhouse.gd")
const Extras := preload("res://ui/extras.gd")
const Settings := preload("res://ui/settings.gd")
const Tag := preload("res://ui/tag.gd")
const Difficulty := preload("res://ui/difficulty.gd")
const HowTo := preload("res://ui/how_to.gd")
const NameCard := preload("res://ui/name_card.gd")
const UpdateCard := preload("res://ui/update_card.gd")
const Updater := preload("res://updater.gd")
const News := preload("res://ui/news.gd")
const Report := preload("res://ui/report.gd")
const Outfit := preload("res://ui/outfit.gd")
const Daily := preload("res://daily.gd")
const DailyLeaf := preload("res://ui/daily_leaf.gd")
const DailyCard := preload("res://ui/daily_card.gd")
const Ledger := preload("res://ledger.gd")
const Fights := preload("res://fights.gd")
const Sound := preload("res://sound.gd")
const Progress := preload("res://progress.gd")
const Digging := preload("res://ui/digging.gd")
const View := preload("res://view.gd")
const World := preload("res://world.gd")
const Content := preload("res://content.gd")
const Opening := preload("res://ui/studio/opening.gd")

const WORLD := "res://world.tscn"
const BED := Vector2(1066, 588)  # the middle of what sleeps there
const DEV_MENU := "res://dev/menu.gd"  # on ~; releases are built without it
const LEAVES := [Color("a04526"), Color("c99b48"), Color("a04526"), Color("80577a")]

## The version, on a slip of paper in the corner of the sky: pressing it opens the newspaper.
class Corner extends "res://ui/plank.gd":
	func _init(text: String) -> void:
		var wide := Ink.width(text, 20) + 44.0
		super(text, Rect2(1270 - wide, 8, wide, 36))

	func _draw() -> void:
		Ink.strip(self, "slip", Rect2(Vector2.ZERO, size), 18, Color(0.86, 0.84, 0.82).lerp(Color.WHITE, lit))
		Ink.write(self, label, Vector2(21, 25), 20, Ink.INK.lerp(Ink.BLOOD, lit))
		if lit > 0.0:
			Ink.draw(self, "hand", Vector2(-62.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, 0), 0.5, Color(Ink.BONE, lit))


var progress: RefCounted = Progress.new()
var waiting: Node2D = null  # a paused run
var menu := Control.new()
var planks := {}
var screen: Control = null  # the greenhouse, the settings or the form, while one is open
var outfit: Array[String] = ["undertaker"]  # what he digs in
var _calling := false  # there are seeds to spend, and the greenhouse has not been looked at
var updater := Updater.new()
var _told := ""  # the version on the note in the corner
var clock := 0.0
var _dark := ColorRect.new()
var _falling: Array[Dictionary] = []
var _leaving := false
var _daily := false  # it is the Daily Grave we are off to


func _ready() -> void:
	Ink.add_inputs()
	if ResourceLoader.exists(DEV_MENU) and not get_tree().root.has_node("DevMenu"):
		get_tree().root.add_child.call_deferred(load(DEV_MENU).new())
	add_child(updater)
	if waiting == null:
		Updater.arrived()
		progress.load_file()
	if progress.path != "":  # tests keep their hands off the real files
		Settings.open(Settings.FILE)
		if Settings.starts_again():
			process_mode = PROCESS_MODE_DISABLED  # the next one takes over from here
			hide()
			return
	if Ledger.path == "" and progress.path == Progress.FILE:
		Ledger.open(Ledger.FILE)
		Fights.path = Fights.FILE
	if waiting == null:
		progress.choose(Ledger.difficulty)
	Ledger.save_file()
	_dress()
	progress.strata = clampi(progress.strata, 0, progress.open_strata() - 1)
	for i in 16:
		_falling.append({"at": Vector2(randf_range(600, 1400), randf() * 420), "fall": randf_range(16, 34), "phase": randf() * TAU, "size": randf_range(4, 7), "color": LEAVES[i % 4]})
	for part: Control in [menu, _dark]:
		part.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(part)
		part.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_dark.color = Ink.INK
	planks.dig = Dig.new(progress, "Dig a Grave" if waiting == null else "Back to your Grave", Rect2(318, 462, 380, 86), -0.045, waiting != null)
	planks.dig.dug.connect(_dig)
	planks.greenhouse = Plank.new("The Greenhouse", Rect2(368, 560, 330, 62), 0.035)
	planks.greenhouse.fresh = func(): return Ledger.fresh.size()
	planks.settings = Tag.new("Settings", Rect2(330, 646, 142, 46), -0.025)
	planks.extras = Tag.new("Extras", Rect2(488, 650, 124, 46), 0.02)
	planks.quit = Tag.new("Quit", Rect2(628, 645, 104, 46), -0.02)
	if _is_deadly():
		planks.quit = Tag.new("Quit, and be buried", Rect2(628, 645, 210, 46), -0.02)
	planks.daily = DailyLeaf.new("", Rect2(26, 446, 158, 112), 0.025)
	planks.news = Corner.new(Ledger.version())
	if Report.is_open():
		planks.report = Tag.new("Bugs and ideas", Rect2(1102, 50, 164, 44), -0.02)
	_calling = waiting == null and progress.UPGRADES.keys().any(func(id): return progress.price(id) > 0 and progress.price(id) <= progress.seeds)
	for what: String in planks:
		menu.add_child(planks[what])
		if what != "dig":
			planks[what].pressed.connect(_choose.bind(what))
	_order()
	planks.dig.grab_focus()
	if Opening.is_due(self):  # the name of the studio first
		_dark.color.a = 0.0
		set_process(false)
		var opening: Node = load("res://ui/studio/opening.tscn").instantiate()
		opening.over.connect(_begin)
		add_child(opening)
	else:
		create_tween().tween_property(_dark, "color:a", 0.0, 0.6)
		_begin()


func _begin() -> void:
	set_process(true)
	Sound.music("title")
	Sound.ambience("")
	_greet()
	if waiting == null and Settings.now.updates:
		updater.look()


## The coffins, the labels below them, the leaf to their left, and in the corner whatever hangs there today.
func _order() -> void:
	var corner := ["news", "report", "update"].filter(func(what): return planks.has(what))
	for i in corner.size():
		_lead(corner[i], "dig", corner[i - 1] if i > 0 else corner[i], corner[i], corner[i + 1] if i + 1 < corner.size() else "dig")
	_lead("dig", "dig", "quit", "dig", "greenhouse")  # to the side it only leafs through the worlds
	_lead("greenhouse", "daily", "dig", corner[-1], "settings")
	_lead("settings", "daily", "greenhouse", "extras", "dig")
	_lead("extras", "settings", "greenhouse", "quit", "dig")
	_lead("quit", "extras", "greenhouse", corner[-1], "dig")
	_lead("daily", "daily", "dig", "dig", "greenhouse")


func _lead(from: String, left: String, up: String, right: String, down: String) -> void:
	for way in [[SIDE_LEFT, left], [SIDE_TOP, up], [SIDE_RIGHT, right], [SIDE_BOTTOM, down]]:
		planks[from].set_focus_neighbor(way[0], planks[from].get_path_to(planks[way[1]]))


## What has to be said before anything else: whose grave it will be, and what is new. One after the other.
func _greet() -> void:
	if waiting != null or Ledger.path == "":
		return
	if not Ledger.asked:
		Ink.lay_over(self, NameCard.new(true), _greet)
	elif News.is_due():
		Ink.lay_over(self, News.new())
	move_child(_dark, -1)


## There is a newer version: a note under the labels in the corner says so, and nothing else happens. A later answer may change it.
func _tell() -> void:
	_told = updater.found.get("version", "")
	if planks.has("update"):
		if planks.update.has_focus():
			planks.dig.grab_focus()
		planks.update.queue_free()
		planks.erase("update")
	if _told == "":
		_order()
		return
	planks.update = Tag.new(updater.found.version + " is out", Rect2(1068, 98 if planks.has("report") else 52, 196, 44), 0.03)
	menu.add_child(planks.update)
	planks.update.pressed.connect(_choose.bind("update"))
	_order()


func _choose(what: String) -> void:
	if _leaving:
		return
	match what:
		"greenhouse":
			screen = Greenhouse.new(progress, waiting != null)
			screen.calling = _calling
			_calling = false
			screen.leave.connect(_close.bind("greenhouse"))
			_show_screen()
		"extras":
			Ink.lay_over(self, Extras.new())
			move_child(_dark, -1)
		"settings":
			screen = Book.new("Settings", {"settings": "Settings", "controls": "Controls", "close": "Back"}, "settings")
			screen.may_restart = waiting == null
			screen.updater = updater if waiting == null and Updater.active else null
			if waiting == null:
				screen.wipe = _wipe
			screen.chose.connect(func(_answer): _close("settings"))
			_show_screen()
		"news":
			Ink.lay_over(self, News.new())
			move_child(_dark, -1)
		"update":
			updater.hush()
			Ink.lay_over(self, UpdateCard.new(updater))
			move_child(_dark, -1)
		"daily":
			var card := DailyCard.new(waiting != null)
			Ink.lay_over(self, card)
			move_child(_dark, -1)
			card.dig.connect(func():
				card.leave.emit()
				_daily = true
				_teach())
		"report":
			screen = Report.new(waiting)
			screen.leave.connect(_close.bind(what))
			_show_screen()
		"quit":
			_forget_run()
			get_tree().quit()


## All he has is gone, and the title opens as it does for somebody new.
func _wipe() -> bool:
	if _leaving or not progress.wipe():
		return false
	_leaving = true
	Ink.sound("wax_seal", 0.9)
	var tree := get_tree()
	var title: Control = load("res://ui/title.tscn").instantiate()
	title.progress = progress
	tree.root.add_child.call_deferred(title)
	tree.set_deferred("current_scene", title)
	queue_free()
	return true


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
	planks.dig.shown = progress.strata
	_dress()
	planks[from].grab_focus()


func _dress() -> void:
	Outfit.tools = {"hand": progress.carries("hand"), "back": progress.carries("back")}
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
		if not _daily:  # that one is made by its date
			World.prepare(_strata())
		add_child(Digging.new(_strata(), _enter, [WORLD]))
		return
	_dark.mouse_filter = MOUSE_FILTER_STOP
	var tween := create_tween()
	tween.tween_property(_dark, "color:a", 1.0, 0.35)
	tween.tween_interval(0.05)
	tween.tween_callback(_enter)


func _strata() -> Dictionary:
	if _daily:
		return Content.STRATA[0]
	return Content.STRATA[clampi(progress.strata, 0, progress.open_strata() - 1)]


func _enter() -> void:
	var world := waiting
	if _daily:
		world = Daily.dig()
		if world == null:  # somebody has put the clock back in the meantime
			_daily = false
			_leaving = false
			return
	elif world == null:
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
	if updater.found.get("version", "") != _told:
		_tell()
	if waiting == null and clock > 0.7 and not updater.is_busy():  # the grave is got ready while you look around
		View.fetch(_strata(), [WORLD])
		if not _daily:  # also on the way down: a seed may have been typed while another land was being dug
			World.prepare(_strata())
	for leaf in _falling:
		leaf.at += Vector2(sin(clock * 0.9 + leaf.phase) * 26.0 - 12.0, leaf.fall) * delta
		if leaf.at.y > 415.0:
			leaf.at = Vector2(randf_range(700, 1400), -12)
	if _calling:  # it nods, now and then
		planks.greenhouse.tilt = 0.035 + 0.05 * sin(clock * 16.0) * maxf(0.0, 1.0 - fmod(clock, 2.6) / 0.8)
	if screen == null or screen is Book or screen is Report:  # the others cover everything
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


## What survived so far, on a luggage label.
func _draw_kept() -> void:
	draw_set_transform(Vector2(34, 564), -0.05)
	Ink.draw(self, "tag", Vector2.ZERO, 0.94)
	var buried := "never buried yet" if progress.runs == 0 else "buried once" if progress.runs == 1 else "buried %d times" % progress.runs
	if progress.difficulty == "hardcore":
		buried = "Hardcore, " + buried
	Ink.write_middle(self, buried, Vector2(106, 34), Ink.fitting(buried, 186, 21))
	Ink.write_middle(self, "%d heirloom %s" % [progress.seeds, "seed" if progress.seeds == 1 else "seeds"], Vector2(106, 59), 21)
	draw_set_transform(Vector2.ZERO)
