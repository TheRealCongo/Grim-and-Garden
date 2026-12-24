extends "res://tests/ui_shots.gd"
## The ledger, the wardrobe, the four difficulties, the credits and the treat tag, with real key, mouse and pad events; and
## what a hardcore death takes, with a full normal save lying next to it. Runs like ui_shots.gd:
##   godot --path . --fixed-fps 60 --disable-vsync -s tests/ui_extras.gd [-- <picture folder> [parts, such as timelapse]]

const Progress := preload("res://progress.gd")
const Difficulty := preload("res://ui/difficulty.gd")
const LedgerBook := preload("res://ui/ledger_book.gd")
const Wardrobe := preload("res://ui/wardrobe.gd")
const Credits := preload("res://ui/credits.gd")
const Timelapse := preload("res://ui/timelapse.gd")
const Sprouting := preload("res://ui/sprouting.gd")
const HowTo := preload("res://ui/how_to.gd")
const Keys := preload("res://keys.gd")
const Outfit := preload("res://ui/outfit.gd")

var MY_NORMAL := "user://test_extras_normal_%d.json" % OS.get_process_id()  # several of us test at once
var MY_HARDCORE := "user://test_extras_hardcore_%d.json" % OS.get_process_id()  # several of us test at once
var MY_LEDGER := "user://test_extras_ledger_%d.json" % OS.get_process_id()  # several of us test at once
const REAL_FILES := ["user://grim_and_garden.json", "user://grim_and_garden_hardcore.json", "user://grim_and_garden_ledger.json"]
const FULL_SAVE := {"seeds": 50, "runs": 12, "strata": 1, "keys": ["duke"], "bought": {"coat": 3, "blade": 2, "keepsake": 1}}
const HARDCORE_SAVE := {"seeds": 20, "runs": 3, "strata": 1, "keys": ["duke"], "bought": {"coat": 2}}


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0] if words.size() > 0 else ""
	var real := REAL_FILES.map(read)
	for path: String in [MY_NORMAL, MY_HARDCORE, MY_LEDGER]:  # of a run that was cut short
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	seed(5)
	await process_frame
	Ink.add_inputs()
	Ledger.open(MY_LEDGER)
	_counts()
	for part: String in (words.slice(1) if words.size() > 1 else ["title", "ledger", "wardrobe", "bench", "difficulty", "hardcore_saves", "dressed", "tag", "credits", "timelapse", "how_to", "settings", "habits", "presets", "won", "worn", "suits", "hints", "quitters", "picker"]):
		await call("_" + part)
	for path: String in [MY_NORMAL, MY_HARDCORE, MY_LEDGER]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	check(REAL_FILES.map(read) == real, "the real files were not touched")
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d EXTRA UI CHECKS PASSED" % passed)
	quit(1 if failures else 0)


## The root is full: three cards, by keyboard, mouse and controller.
func _picker() -> void:
	var world := Bot.open(self)
	await wait(0.2)
	world.start(5)
	var hud: Control = world.get_node("HudLayer/Hud")
	var shows := func(there: bool) -> bool: return hud._parts.all(func(part): return part.visible == there) and hud._tag.visible == there
	for how: String in ["number", "mouse", "keys", "pad"]:
		var player = world.player
		for enemy in world.enemies:
			enemy.position = Vector2(-9000, -9000)
		var before: int = player.growths()
		player.pack = {"rotten": 30.0, "bloom": 10.0, "burrow": 0.0}
		player.composted.rotten = player.mutation_cost() - 5.0
		Input.action_press("play_dead")
		await until(func(): return hud.screen != null, 4.0)
		check(hud.screen is Sprouting and paused and hud.screen.cards.size() == 3, how + ": a full root opens the cards and the world waits")
		if not hud.screen is Sprouting:
			continue
		var screen = hud.screen
		var time: float = world.time
		check(shows.call(false), how + ": the display makes room for them")
		await key(KEY_1)
		check(screen.picked == -1, how + ": a finger that was on a button picks nothing")
		await key(KEY_ESCAPE)
		check(hud.screen == screen, how + ": Escape does not skip it")
		await wait(1.0)
		check(focus() == screen.cards[1] and world.time == time, how + ": it waits as long as you like")
		if how == "number":
			await picture("picker")
		var wanted: int = {"number": 2, "mouse": 0, "keys": 2, "pad": 0}[how]
		var id: String = screen.cards[wanted].id
		var tier: int = player.tier(id)
		match how:
			"number": await key(KEY_3)
			"mouse": await click(middle(screen.cards[0]))
			"keys":
				await key(KEY_RIGHT)
				await key(KEY_ENTER)
			"pad":
				await pad(JOY_BUTTON_DPAD_LEFT)
				await pad(JOY_BUTTON_A)
		check(screen.picked == wanted, how + ": picks the card it points at")
		await wait(0.35)
		if how == "number":
			await picture("picker_taken")
		await wait(0.7)
		check(hud.screen == null and not paused and player.tier(id) == tier + 1 and player.growths() == before + 1 and player.choices.is_empty(), how + ": it grows, once, and the world goes on")
		check(shows.call(true), how + ": and the display is back")
		Input.action_release("play_dead")
		await wait(0.5)
	world.player.choices.assign(["thorns", "paws", "sap"])
	await wait(0.2)
	check(hud.screen is Sprouting, "offered again")
	hud.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await key(KEY_P)
	await wait(0.2)
	check(hud.screen is Sprouting and paused and shows.call(false), "pausing in between changes nothing")
	world.start(6)
	await wait(0.2)
	check(hud.screen == null and not paused, "a new grave leaves no cards behind")
	check(shows.call(true), "and has its display")
	world.player.choices.assign(["thorns", "paws", "sap"])
	await wait(0.2)
	check(hud.screen is Sprouting and shows.call(false), "and offered once more")
	world.player.choices.clear()  # what they were for is gone
	await wait(0.2)
	check(hud.screen == null and not paused and shows.call(true), "with nothing to pick, all is as before")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(hud.screen is Book and hud._parts.all(func(part): return part.visible), "the pause screen lies over the display, as always")
	await key(KEY_ESCAPE)
	world.player.choices.assign(["thorns", "paws", "sap"])
	await wait(0.2)
	world.finish("lost")  # dead while they are open
	world.player.choices.clear()
	await until(func(): return hud.screen is Ending, 6.0)
	check(hud.screen is Ending and not paused, "whoever dies meanwhile gets a stone")
	world.start(7)
	await wait(0.4)
	check(hud.screen == null and shows.call(true) and hud._shown == 1.0, "and the display in the next grave")
	world.free()
	paused = false


## All waiting goes through these two. The world goes on meanwhile, and its vermin must not decide a check: once in a
## while a teapot killed him while a test stood about.
func wait(time: float) -> void:
	for i in maxi(roundi(time * 60.0), 1):
		_nurse()
		await process_frame


func until(done: Callable, longest: float) -> void:
	for i in int(longest * 60.0):
		if done.call():
			return
		_nurse()
		await process_frame


func _nurse() -> void:
	if is_instance_valid(current_scene) and current_scene.get("player") != null and current_scene.over == "":
		current_scene.player.hp = maxf(current_scene.player.hp, current_scene.player.max_hp())


func read(path: String) -> String:
	return FileAccess.get_file_as_string(path) if FileAccess.file_exists(path) else ""


func write(path: String, what: Dictionary) -> void:
	FileAccess.open(path, FileAccess.WRITE).store_string(JSON.stringify(what, "\t"))


## A long and varied career.
func _counts() -> void:
	for pair in [["runs", 41], ["deaths", 29], ["wins", 7], ["time", 20520], ["played_dead", 312], ["lain", 1130], ["fooled", 96], ["compostings", 288], ["scooped", 12480], ["seeds", 214], ["seals", 74], ["secrets", 33],
		["dungeons", 27], ["relics", 61], ["slain_turnip", 412], ["slain_wasp", 187], ["slain_grub", 96], ["slain_puffer", 141], ["slain_beetle", 19], ["slain_briarling", 118], ["slain_needler", 44], ["slain_mole", 31], ["slain_private", 12],
		["beat_duke", 6], ["best_duke", 412], ["shovel_duke", 1], ["shovel_bosses", 1], ["beat_widow", 1], ["best_widow", 655], ["gerald", 4], ["gerald_hit", 2]]:
		Ledger.add(pair[0], pair[1])
	Ledger.news.clear()
	Ledger.fresh.assign(["halo", "duke_crown"])


func new_progress(difficulty := "medium") -> RefCounted:
	write(MY_NORMAL, FULL_SAVE)
	write(MY_HARDCORE, HARDCORE_SAVE)
	var progress := Progress.new()
	progress.path = MY_NORMAL
	progress.hardcore_path = MY_HARDCORE
	progress.load_file()
	progress.choose(difficulty)
	Ledger.difficulty = difficulty
	return progress


func _title() -> void:
	var title := _open_title(new_progress())
	await wait(1.4)
	await picture("x_title")
	var planks: Dictionary = title.planks
	check(focus() == planks.dig, "the title still starts on Dig a Grave")
	await key(KEY_S)
	await key(KEY_D)
	check(focus() in [planks.ledger, planks.wardrobe], "right of the coffins hang the labels")
	await pad(JOY_BUTTON_DPAD_LEFT)
	check(focus() in [planks.bench, planks.settings], "and left leads back")
	for what: String in ["ledger", "wardrobe", "credits", "timelapse"]:
		await click(middle(planks[what]))
		check(title.screen != null and title.screen.get_script() == {"ledger": LedgerBook, "wardrobe": Wardrobe, "credits": Credits, "timelapse": Timelapse}[what], "a click opens the " + what)
		await wait(0.2)
		await key(KEY_ESCAPE)
		check(title.screen == null and focus() == planks[what], "and Escape leaves the %s again" % what)
	title.queue_free()
	await wait(0.1)


func show_alone(screen: Control) -> Control:
	root.add_child(screen)
	await wait(0.5)
	return screen


func _ledger() -> void:
	var book: Control = await show_alone(LedgerBook.new())
	var closed := [false]
	book.leave.connect(func(): closed[0] = true)
	await picture("x_ledger_1")
	await key(KEY_D)
	await wait(0.1)
	await picture("x_ledger_turning")
	await wait(0.5)
	check(book.spread == 1, "right turns the page")
	await picture("x_ledger_2")
	await pad(JOY_BUTTON_DPAD_RIGHT)
	await wait(0.6)
	await picture("x_ledger_3")
	await click(middle(book.buttons.next))
	await wait(0.6)
	check(book.spread == 3, "so do the pad and the mouse")
	await picture("x_ledger_4")
	await key(KEY_RIGHT)
	check(book.spread == 3 and focus() != null, "there is nothing behind the last page")
	await key(KEY_A)
	await key(KEY_A)
	await key(KEY_A)
	await key(KEY_A)
	check(book.spread == 0 and focus() != null and not focus().disabled, "and nothing before the first")
	await click(middle(book.buttons.close))
	check(closed[0], "the book can be closed")
	book.queue_free()


func _wardrobe() -> void:
	Ledger.fresh.assign(["halo", "duke_crown"])
	var screen: Control = await show_alone(Wardrobe.new())
	check(screen.picked.treat == "halo", "the wardrobe opens on what is new")
	var sewn: Dictionary = screen.characters.duplicate()
	screen.characters = {}
	await key(KEY_F)
	check(Ledger.wearing.is_empty(), "what the game cannot draw yet cannot be worn")
	await wait(0.5)
	await picture("x_wardrobe_tailor")
	for id: String in ["undertaker_bare", "wear_hat", "wear_coat", "wear_shovel"] + Ledger.TREATS.keys().map(func(treat): return "wear_" + treat):
		screen.characters[id] = {}
	await key(KEY_F)
	check(Ledger.wearing.get("hat") == "halo", "F puts it on")
	await wait(0.12)
	await picture("x_wardrobe_spin")
	await wait(1.2)
	await picture("x_wardrobe_new")
	await key(KEY_D)
	check("halo" not in Ledger.fresh and screen.picked.treat != "halo", "looked at, it is no longer new")
	var pegs: Array = screen.rows.values().reduce(func(all, row): return all + row, [])
	var at := func(treat: String) -> Control: return pegs.filter(func(peg): return peg.treat == treat)[0]
	await point(middle(at.call("nest")))
	await wait(0.4)
	await picture("x_wardrobe_locked")
	await click(middle(at.call("nest")))
	check(Ledger.wearing.get("hat") == "halo", "a locked piece stays where it is")
	await click(middle(at.call("shroud")))
	await wait(0.4)
	await picture("x_wardrobe_minutes")
	for treat: String in ["turnip_top", "gilded_spade"]:
		await click(middle(at.call(treat)))
	check(Ledger.wearing == {"hat": "turnip_top", "shovel": "gilded_spade"}, "the mouse dresses him too")
	await pad(JOY_BUTTON_Y)
	await wait(1.0)
	check(cos(screen.turned) < -0.9, "Y turns him round")
	await picture("x_wardrobe_back")
	await click(Vector2(215, 300))
	await wait(1.0)
	check(cos(screen.turned) > 0.9, "and so does a click on him")
	for id in Ledger.TREATS:
		Ledger._counts[Ledger.TREATS[id].count] = maxf(Ledger.count(Ledger.TREATS[id].count), Ledger.TREATS[id].need)
	for treat: String in ["count_topper", "patchwork", "rib_shovel"]:
		await click(middle(at.call(treat)))
	await wait(1.3)
	await picture("x_wardrobe_all")
	await click(middle(at.call("patchwork")))
	check(not Ledger.wearing.has("coat"), "a second press takes it off")
	for i in 40:  # nowhere do the arrows lead off the screen
		await key([KEY_D, KEY_S, KEY_A, KEY_W, KEY_S][randi() % 5])
		if not (focus() in pegs or focus() == screen.back):
			check(false, "the arrows stay in the wardrobe")
			break
	check(sewn.has("undertaker"), "the wardrobe reads the artist's list")
	Ledger.wearing = {}
	screen.queue_free()
	Ledger.open(MY_LEDGER)
	Ledger._counts = {}
	Ledger.wearing = {}
	_counts()


func _bench() -> void:
	var title := _open_title(new_progress())
	await wait(0.8)
	await click(middle(title.planks.bench))
	var bench: Bench = title.screen
	await point(middle(bench.wardrobe))
	await wait(0.4)
	await picture("x_bench")
	await click(middle(bench.wardrobe))
	await wait(0.3)
	check(focus() is Wardrobe.Peg and not bench.ledger.is_visible_in_tree(), "the wardrobe opens from the bench")
	await pad(JOY_BUTTON_B)
	check(title.screen == bench and focus() == bench.wardrobe and bench.ledger.is_visible_in_tree(), "and leads back to it")
	await click(middle(bench.shelves))
	check(title.progress.difficulty == "hardcore" and title.progress.seeds == 20 and title.progress.level("coat") == 2, "the hardcore shelves are others")
	await wait(1.2)
	await picture("x_bench_hardcore")
	await key(KEY_F)
	check(title.progress.difficulty == "medium" and title.progress.seeds == 50 and title.progress.level("coat") == 3, "and the usual ones are as they were")
	await click(bench.digger.global_position + Vector2(156, 290))
	check(bench.get_child(-1) is Difficulty, "a new grave from the bench asks how hard")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(title.screen == bench and focus() == bench.digger, "Escape goes back to the bench")
	title.progress.seeds = 2
	bench.wares[1].grab_focus()
	await wait(2.5)
	await picture("x_bench_poor")
	title.queue_free()
	await wait(0.1)


func _difficulty() -> void:
	for id in Ledger.DIFFICULTIES:
		var progress := new_progress(id)
		var info: Dictionary = Ledger.DIFFICULTIES[id]
		check(["hp", "damage", "seeds"].all(func(what): return progress.factor(what) == info[what]) and (id != "medium" or [info.hp, info.damage, info.seeds] == [1.0, 1.0, 1.0]), "%s has its own numbers, and medium is exactly 1" % id)
	var title := _open_title(new_progress())
	await wait(0.8)
	await key(KEY_ENTER)
	await wait(0.4)
	var asked: Difficulty = title.get_children().filter(func(child): return child is Difficulty)[0]
	check(focus() == asked.stones.medium, "a new grave asks, with Medium chosen")
	await picture("x_difficulty")
	await key(KEY_D)
	await key(KEY_D)
	await wait(0.4)
	check(asked.picked == "hardcore" and asked.shelves.seeds == 20, "hardcore tells what is on its shelves")
	await picture("x_difficulty_hardcore")
	await key(KEY_TAB)
	await key(KEY_DOWN)
	await key(KEY_DOWN)
	check(focus() == asked.back or focus() in asked.stones.values(), "no key leads below the question")
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(is_instance_valid(title) and focus() == title.planks.dig and title.progress.difficulty == "medium", "going back changes nothing")
	await key(KEY_ENTER)
	await wait(0.2)
	asked = title.get_children().filter(func(child): return child is Difficulty)[0]
	await click(middle(asked.stones.easy) + Vector2(0, 60))
	await wait(0.8)
	check(current_scene.name == "World" and current_scene.progress.difficulty == "easy" and Ledger.difficulty == "easy" and current_scene.progress.seeds == 50, "a click digs, and the choice is remembered")
	current_scene.free()


## The cards come up by themselves once, before the very first grave, and are there to be read again after that.
func _how_to() -> void:
	var kept := Ledger._counts.duplicate()
	Ledger._counts = {}
	var title := _open_title(new_progress())
	await wait(0.8)
	await picture("x_title_how_to")
	var shown := func() -> Array: return title.get_children().filter(func(child): return child is HowTo)
	await key(KEY_ENTER)
	await wait(0.3)
	await key(KEY_ENTER)
	await wait(0.3)
	check(shown.call().size() == 1 and not title._leaving and focus() == shown.call()[0].next, "the first grave ever begins with How to Play")
	var cards: Control = shown.call()[0]
	for i in HowTo.SLIDES.size():
		await wait(0.7)
		await picture("x_how_to_%d" % (i + 1))
		check(cards.slide == i and HowTo.SLIDES[i][1].size() in [2, 3], "slide %d has two or three cards" % (i + 1))
		for card: Array in HowTo.SLIDES[i][1]:
			check(ResourceLoader.exists("res://ui/howto/%s.jpg" % card[0]) and (card[2] == "" or Keys.has(card[2])), "%s has a photograph and a button that exists" % card[1])
			check(Ink.plain.get_multiline_string_size(card[3], HORIZONTAL_ALIGNMENT_LEFT, HowTo.PHOTO.size.x, 22).y < 122.0, "what %s does fits on its card" % card[1])
		if i < HowTo.SLIDES.size() - 1:
			await key(KEY_F if i % 2 == 0 else KEY_D)
	await key(KEY_D)
	check(cards.slide == HowTo.SLIDES.size() - 1 and not title._leaving, "the arrows never close it")
	await key(KEY_A)
	check(cards.slide == HowTo.SLIDES.size() - 2, "and lead back too")
	await key(KEY_D)
	await click(middle(cards.next))
	check(title._leaving and Ledger.count("how_to") == 1, "the last button starts the digging")
	await until(func(): return current_scene != null and current_scene.name == "World", 20.0)
	check(current_scene.name == "World", "and there is the grave")
	await wait(0.3)
	await key(KEY_ESCAPE)
	await wait(0.3)
	var hud: Control = current_scene.get_node("HudLayer/Hud")
	await picture("x_how_to_paused")
	await click(middle(hud.screen.planks.how_to))
	await wait(0.3)
	var over: Array = hud.screen.get_children().filter(func(child): return child is HowTo)
	check(over.size() == 1 and paused, "it opens from the pause screen")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(paused and hud.screen != null and focus() == hud.screen.planks.how_to, "and goes back to it, still paused")
	paused = false
	current_scene.free()
	title = _open_title(new_progress())
	await wait(0.8)
	check(not HowTo.is_due(), "nobody is shown it twice")
	await click(middle(title.planks.how_to))
	await wait(0.3)
	check(title.screen is HowTo and title.screen.back.label == "Close", "the title has it for good")
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(title.screen == null and focus() == title.planks.how_to, "and takes you back")
	title.free()
	Ledger._counts = kept


## Every page of the settings, with real keys, mouse and pad: what they say is what the engine does.
func _settings() -> void:
	var file := "user://test_extras_settings_%d.json" % OS.get_process_id()
	Settings.open(file)
	var book := Book.new("Settings", {"settings": "Settings", "controls": "Controls", "close": "Back"}, "settings")
	book.may_restart = true
	await show_alone(book)
	await click(middle(book.planks.settings))
	for tab: String in book.TABS.settings:
		await click(middle(book.tabs[tab]))
		await wait(0.2)
		await picture("x_settings_" + tab)
		var here: Array = book.lines[tab].filter(func(line): return line.visible)
		check(here.size() >= 4 and here.all(func(line): return line.position.y + line.size.y <= 594.0 and line.position.x + line.size.x <= 1144.0), "%s fits on its page" % tab)
		check(book.lines.values().all(func(some): return some == book.lines[tab] or some.all(func(line): return not line.visible)), "and nothing else is on it")
	# everything can be reached with the keys alone, and turned
	await click(middle(book.tabs.playing))
	await key(KEY_DOWN)
	check(focus() == book.lines.playing[0], "down leads from the label to its lines")
	await key(KEY_LEFT)
	check(is_equal_approx(Settings.now.shake, 0.9), "shaking can be turned down a little")
	await key(KEY_DOWN)
	await key(KEY_RIGHT)
	check(Settings.now.play_dead == "press", "playing dead can be a single press")
	await key(KEY_UP)
	await key(KEY_UP)
	check(focus() in book.tabs.values(), "and up leads back to the labels")
	await click(middle(book.tabs.screen))
	var lines := {}
	for line: Control in book.lines.screen:
		lines[line.label] = line
	await point(middle(lines["Frame limit"]))
	await key(KEY_RIGHT)
	check(Settings.now.frames == 30 and Engine.max_fps == 30, "30 frames a second")
	Settings.change("frames", 0)
	check(Engine.max_fps == 0, "or as many as it can")
	await click(middle(lines["Show frames per second"]))
	await wait(0.2)
	check(Settings.now.fps and is_instance_valid(Settings._shown.watch) and Settings._shown.watch._words.visible, "the frames are counted in the corner")
	await picture("x_settings_fps")
	await click(middle(lines["Show frames per second"]))
	var before := DisplayServer.window_get_mode()
	await point(middle(lines.Screen))
	await key(KEY_RIGHT)
	check(Settings.now.screen == "borderless" and DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN, "the window fills the screen")
	await key(KEY_LEFT)
	await wait(0.3)
	check(DisplayServer.window_get_mode() == before, "and is a window again")
	# another engine takes a fresh start, and only where there is no run to lose
	await click(middle(book.tabs.picture))
	check(not book.again.visible and not Settings.needs_restart(), "nothing to start again for")
	Settings.pick_engine("vulkan")
	book.turn_to("settings")
	await wait(0.2)
	check(Settings.needs_restart() and book.again.visible, "another engine needs a fresh start")
	await picture("x_settings_again")
	Settings.pick_engine("opengl")
	Settings.pick_card("Some Card")
	check(Settings.now.engine == "dx12", "a card can only be picked with the newer engines")
	Settings.pick_engine("dx11")
	check(Settings.now.card == "", "and is forgotten with the others")
	Settings._trying = "vulkan"
	Settings.save_file()
	Settings.open(file)
	check(not Settings.starts_again() and Settings.failed == "vulkan" and Settings.now.engine == "opengl", "an engine that did not start is given up")
	Settings.failed = ""
	# buttons
	await click(middle(book.planks.controls))
	for tab: String in ["keys", "pad"]:
		await click(middle(book.tabs[tab]))
		await wait(0.2)
		await picture("x_controls_" + tab)
	await click(middle(book.tabs.keys))
	var line_of := func(side: String, action: String) -> Control: return book.lines[side].filter(func(line): return line is Book.Binding and line.action == action)[0]
	await click(middle(line_of.call("keys", "dash")))
	check(line_of.call("keys", "dash").waiting, "a line waits for its new button")
	await wait(0.2)
	await picture("x_controls_waiting")
	await key(KEY_ESCAPE)
	check(not line_of.call("keys", "dash").waiting and Keys.chosen["keys"].dash == "Space" and book.is_inside_tree(), "Escape leaves it as it was")
	await click(middle(line_of.call("keys", "dash")))
	await key(KEY_G)
	check(Keys.chosen["keys"].dash == "G" and Keys.hint("dash", false) == "G" and _does("dash", KEY_G) and not _does("dash", KEY_SPACE), "G dashes now, and the hints say so")
	await click(middle(line_of.call("keys", "scoop")))
	await key(KEY_G)
	check(Keys.chosen["keys"].scoop == "G" and Keys.chosen["keys"].dash == "E" and _does("dash", KEY_E), "a button that was taken is traded")
	await wait(0.2)
	await picture("x_controls_traded")
	await click(middle(line_of.call("keys", "use")))
	await click(middle(line_of.call("keys", "use")))
	check(Keys.chosen["keys"].use == "mouse 1" and Keys.chosen["keys"].shovel == "F", "the mouse can be given away too")
	await click(middle(line_of.call("keys", "up")))
	await key(KEY_LEFT)
	check(Keys.chosen["keys"].up == "Left" and not _does("left", KEY_LEFT) and _does("left", KEY_A), "an arrow that gets another job loses the old one")
	check(Keys.hint("walk", false) != "WASD", "the hint for walking follows")
	Settings.open(file)
	check(Keys.chosen["keys"].scoop == "G" and Keys.chosen["keys"].up == "Left", "all of it is remembered")
	await click(middle(book.tabs.pad))
	await click(middle(line_of.call("pad", "dash")))
	await pad(JOY_BUTTON_Y)
	check(Keys.chosen.pad.dash == "pad 3" and Keys.chosen.pad.throw == "pad 0" and Keys.hint("dash", true) == "Y", "a pad button can be traded")
	await click(middle(line_of.call("pad", "walk")))
	check(Keys.chosen.pad.walk == "right stick" and Keys.chosen.pad.aim == "left stick", "and so can the sticks")
	await click(middle(line_of.call("pad", "use")))
	var pull := InputEventJoypadMotion.new()
	pull.axis = JOY_AXIS_TRIGGER_RIGHT
	pull.axis_value = 1.0
	Input.parse_input_event(pull)
	await wait(0.1)
	check(Keys.chosen.pad.use == "axis 5" and Keys.chosen.pad.shovel == "pad 2", "a trigger is a button as well")
	await click(middle(book.lines.pad[-1]))
	check(Keys.chosen.pad == Keys.DEFAULTS.pad and Keys.chosen["keys"].scoop == "G", "one press puts the pad back, and only the pad")
	await click(middle(book.tabs.keys))
	await click(middle(book.lines["keys"][-1]))
	check(Keys.chosen["keys"] == Keys.DEFAULTS["keys"] and Keys.hint("walk", false) == "WASD", "and one the keys")
	Keys.take({"keys": {"dash": "nonsense"}, "pad": {"dash": "pad 2"}})
	check(Keys.chosen == Keys.DEFAULTS, "a broken file changes nothing")
	# files from before
	var old := FileAccess.open(file, FileAccess.WRITE)
	old.store_string('{"fullscreen": false, "shake": false, "volume": {"Music": 0.4, "Effects": 0.3}}')
	old.close()
	Settings.open(file)
	check(Settings.now.shake == 0.0 and is_equal_approx(Settings.now.Music, 0.4) and is_equal_approx(Settings.now.Surroundings, 0.3) and Settings.now.graphics == "high", "an old file is understood")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	Settings.path = "user://test_extras_nothing.json"
	Settings.open(Settings.path)
	Settings.path = ""
	book.free()


## Press once instead of holding, and the pause when you click away.
func _habits() -> void:
	Settings.now = Settings.DEFAULTS.duplicate()
	var world := Bot.open(self)
	await wait(0.2)
	world.start(3)
	await wait(0.3)
	var hud: Control = world.get_node("HudLayer/Hud")
	var player: Node2D = world.player
	var tap := func(action: String) -> void:
		Input.action_press(action)
		await wait(0.1)
		Input.action_release(action)
		await wait(0.1)
	await tap.call("play_dead")
	check(not player.lying, "held, he gets up when you let go")
	for action: String in ["play_dead", "scoop", "spray"]:
		Settings.now[action] = "press"
	await tap.call("play_dead")
	check(player.lying, "pressed once, he stays down")
	await tap.call("play_dead")
	check(not player.lying, "and once more, he gets up")
	await tap.call("play_dead")
	await tap.call("dash")
	await wait(0.3)
	check(not player.lying, "a dash ends it too")
	await tap.call("scoop")
	check(player.scooping, "scooping goes on by itself")
	await tap.call("play_dead")
	check(player.lying and not player.scooping, "until he does something else")
	await tap.call("play_dead")
	player.pack.rotten = 12.0
	await tap.call("spray")
	check(player.spraying, "so does spraying")
	await wait(3.0)
	check(not player.spraying and player.pack_total() <= 0.0, "until the jar is empty")
	player.pack.rotten = 20.0
	await wait(0.2)
	check(not player.spraying, "and a full jar does not start it again")
	# clicking away
	Settings.now.pause_away = true
	await tap.call("play_dead")
	hud.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await wait(0.2)
	check(paused and hud.screen is Book, "clicking away pauses")
	hud.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await key(KEY_ESCAPE)
	await wait(0.2)
	check(not paused and hud.screen == null and player.lying, "once, and everything is as it was")
	Settings.now.pause_away = false
	hud.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await wait(0.1)
	check(not paused, "unless you would rather not")
	Settings.now = Settings.DEFAULTS.duplicate()
	Input.action_press("play_dead")
	await wait(0.1)
	Input.action_release("play_dead")
	await wait(0.1)
	check(not player.lying, "back to holding, nothing goes on by itself")
	world.free()


## The three levels of graphics, switched behind the pause menu and carried to the title and back.
func _presets() -> void:
	Settings.now = Settings.DEFAULTS.duplicate()
	var world := Bot.open(self)
	await wait(0.2)
	world.start(7)
	await wait(0.4)
	var picture_of: Node = world.view.get_children().filter(func(child): return "small" in child and "shown" in child)[0]
	var paper: CanvasLayer = picture_of.page
	var small_pages := func() -> bool: return world.view.sheets.undertaker[0].resource_path.begins_with("res://art/small/")
	check(picture_of.small == null and paper.get_parent() == world and not small_pages.call(), "High is the picture as it always was")
	var whole: Vector2 = world.view.sheets.undertaker[0].get_size()
	var hud: Control = world.get_node("HudLayer/Hud")
	hud._pause()
	await wait(0.2)
	for preset: String in ["low", "medium", "high", "low"]:
		Settings.change("graphics", preset)
		await wait(0.1)
		var share: float = Settings.now.resolution
		check((picture_of.small == null) == (preset == "high") and paper.is_inside_tree() and (paper.get_parent() == world) == (preset == "high"), preset + " has its own picture, or none")
		check(picture_of.small == null or absf(picture_of.small.size.x - root.size.x * share) < 2.0, preset + " is as large as it says")
		check(small_pages.call() == (preset == "low"), preset + " takes the right drawings")
		check(whole == world.view.sheets.undertaker[0].get_size() or preset == "low", "and they are whole")
		var lit: int = world.view.glows.filter(func(glow): return glow.enabled).size()
		await wait(0.3)
		await picture("x_preset_" + preset)
		check(lit <= Settings.preset("glows"), preset + " keeps to its lights")
	hud._paused_chose("close")
	await wait(0.2)
	Settings.change("resolution", 0.8)
	check(Settings.now.graphics == "low" and absf(picture_of.small.size.x - root.size.x * 0.8) < 2.0, "the slider goes in between")
	root.remove_child(world)
	check(root.canvas_cull_mask & 2 != 0, "the title is seen whole")
	Settings.change("graphics", "high")
	root.add_child(world)
	await wait(0.2)
	check(picture_of.small == null and paper.get_parent() == world, "and what was changed there is there on the way back")
	Settings.change("graphics", "low")
	await wait(0.1)
	world.start(8)
	await wait(0.3)
	check(small_pages.call(), "the next run stays small")
	world.free()
	await wait(0.1)
	Settings.now = Settings.DEFAULTS.duplicate()


func _does(action: String, code: Key) -> bool:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	return event.is_action(action)


func dig_in(difficulty: String) -> Node2D:
	var world: Node2D = load("res://world.tscn").instantiate()
	world.progress = new_progress(difficulty)
	root.add_child(world)
	current_scene = world
	await wait(0.3)
	return world


func is_wiped() -> bool:
	var kept = JSON.parse_string(read(MY_HARDCORE))
	return kept.seeds == 0 and kept.bought.is_empty() and kept.keys.is_empty() and kept.strata == 0


func _hardcore_saves() -> void:
	var usual := func() -> String: return JSON.stringify(JSON.parse_string(read(MY_NORMAL)))
	var full := JSON.stringify(JSON.parse_string(JSON.stringify(FULL_SAVE)))
	# 1: dead
	var world := await dig_in("hardcore")
	var deaths := Ledger.count("deaths")
	Ledger.wearing = {"hat": "halo"}
	world.player.hp = 1.0
	world.player.take_hit(500.0, world.player.position + Vector2(20, 0)) if world.player.has_method("take_hit") else world.finish("lost")
	if world.over == "":
		world.finish("lost")
	await wait(2.0)
	check(is_wiped() and Ledger.count("deaths") == deaths + 1, "a hardcore death empties the shelves")
	check(usual.call() == full, "and not one line of the normal save")
	check(Ledger.wearing == {"hat": "halo"} and Ledger.count("slain_turnip") >= 412, "the ledger and the clothes stay")
	Ledger.wearing = {}
	world.free()
	# 2: given up, after the warning
	world = await dig_in("hardcore")
	var hud: Control = world.get_node("HudLayer/Hud")
	await key(KEY_ESCAPE)
	hud.screen.planks.abandon.grab_focus()
	await key(KEY_ENTER)
	await wait(0.3)
	check(not is_wiped() and hud.screen.page == "abandon", "giving up asks first")
	await picture("x_hardcore_give_up")
	await click(middle(hud.screen.answers[1]))
	await wait(0.5)
	check(is_wiped() and usual.call() == full, "giving up is a death, on hardcore only")
	world.free()
	paused = false
	# 3: the window is closed
	world = await dig_in("hardcore")
	deaths = Ledger.count("deaths")
	root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	check(is_wiped() and usual.call() == full and Ledger.count("deaths") == deaths + 1, "so is closing the window")
	world.free()
	# 4: the run waits in the title, and goes on
	world = await dig_in("hardcore")
	await _to_the_title(world)
	var title := current_scene
	check(title.waiting == world and not is_wiped(), "a run that waits in the title is not lost")
	await wait(0.8)
	await picture("x_title_waiting")
	await key(KEY_ENTER)
	await wait(0.8)
	check(current_scene == world and world.over == "" and not is_wiped(), "and goes on without a question")
	# 5: quitting there
	await key(KEY_ESCAPE)
	await _to_the_title(world)
	title = current_scene
	check(title.planks.quit.label == "Quit, and be buried", "the title says what quitting means")
	title._forget_run()  # what the button does before it quits
	check(is_wiped() and usual.call() == full, "quitting there buries you")
	title.free()
	world = await dig_in("hardcore")
	await _to_the_title(world)
	deaths = Ledger.count("deaths")
	root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	check(is_wiped() and usual.call() == full and Ledger.count("deaths") == deaths + 1, "and so does closing the window there, once")
	current_scene.free()
	# 6: a crash is nobody's fault
	world = await dig_in("hardcore")
	var before := read(MY_HARDCORE)
	world.free()
	check(read(MY_HARDCORE) == before and not is_wiped(), "a crash is not a death")
	# 7: and none of it happens elsewhere
	for id: String in ["easy", "medium", "hard"]:
		world = await dig_in(id)
		before = read(MY_HARDCORE)
		root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
		world.finish("lost")
		var kept: Dictionary = JSON.parse_string(read(MY_NORMAL))
		check(kept.seeds == 50 and kept.bought.size() == 3 and kept.keys == ["duke"] and read(MY_HARDCORE) == before, "%s: closing and dying cost nothing" % id)
		world.free()


## What he wears in the game: four sheets instead of one, only of what is worn, and never half an outfit.
func _dressed() -> void:
	var world := await dig_in("medium")
	var view: Node2D = world.view
	var real: Dictionary = view.art.characters
	print("he wears %s; %.0f MB of pictures" % [view.outfit, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0])
	Ledger.wearing = {"hat": "halo", "shovel": "soup_ladle"}
	var art := real.duplicate()
	for id in art.keys():
		if id.begins_with("wear_") or id == "undertaker_bare":
			art.erase(id)
	view.art.characters = art
	view.reset()
	check(view.outfit == Outfit.USUAL and not Outfit.is_sewn(art, "halo"), "without sprites he looks as always")
	for id: String in ["undertaker_bare", "wear_hat", "wear_coat", "wear_shovel", "wear_halo", "wear_soup_ladle", "wear_nest"]:
		art[id] = real.get(id, art.undertaker)
	view.reset()
	check(view.outfit == ["undertaker_bare", "wear_coat", "wear_halo", "wear_soup_ladle"] and Outfit.is_sewn(art, "halo"), "with them he is drawn in layers")
	check(view.sheets.keys().filter(func(id): return id.begins_with("wear_")).size() == 3 and not view.sheets.has("undertaker"), "and only those are loaded")
	await wait(0.3)
	Ledger.wearing = {"hat": "nest"}
	root.remove_child(world)
	root.add_child(world)
	check(view.outfit == ["undertaker_bare", "wear_coat", "wear_nest", "wear_shovel"] and not view.sheets.has("wear_halo"), "changed in the title, he comes back changed")
	var four: Array[String] = ["bare", "coat", "hat", "shovel"]
	var orders := {"order": ["0123", "3210"]}
	check(Outfit.in_order(four, {}, 2, 1) == four and Outfit.in_order(four, orders, 1, 0) == ["bare", "coat", "shovel", "hat"]
		and Outfit.in_order(four, orders, 2, 0) == ["bare", "hat", "shovel", "coat"] and Outfit.in_order(four, orders, 0, 1) == ["bare", "shovel", "coat", "hat"], "every frame says what lies over what")
	Ledger.wearing = {}
	view.art.characters = real
	world.free()
	current_scene = null


func _to_the_title(world: Node2D) -> void:
	var hud: Control = world.get_node("HudLayer/Hud")
	if hud.screen == null:
		await key(KEY_ESCAPE)
	hud.screen.planks.title.grab_focus()
	await key(KEY_ENTER)
	await wait(0.4)


func _tag() -> void:
	var world := await dig_in("medium")
	Ledger.news.assign(["bee_bonnet", "gilded_spade"])
	await wait(1.0)
	await picture("x_treat_tag")
	var tag: Control = world.get_node("HudLayer/Hud").get_children().filter(func(child): return child.get_script() == load("res://ui/treat_tag.gd"))[0]
	check(tag.treat == "bee_bonnet" and tag.visible, "a new treat is announced")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(not tag.visible, "but not over the pause screen")
	await key(KEY_ESCAPE)
	await wait(5.2)
	check(tag.treat == "gilded_spade", "one after the other")
	world.free()


func _credits() -> void:
	var credits: Control = await show_alone(Credits.new())
	var left := [0]
	credits.leave.connect(func(): left[0] += 1)
	var whole: float = credits.lasts()
	check(whole >= 60.0 and whole <= 75.0, "the credits take 60 to 75 seconds (%.1f)" % whole)
	for i in 14:
		credits.clock = 1.0 + (whole - 5.5) * i / 13.0
		await wait(0.1)
		await picture("x_credits_%02d" % i)
	var before: float = credits.clock - 10.0
	credits.clock = before
	Input.action_press("ui_accept")
	await wait(0.5)
	Input.action_release("ui_accept")
	check(credits.clock - before > 2.0, "holding a key hurries them")
	await until(func(): return left[0] > 0, 20.0)
	check(left[0] == 1, "they end by themselves")
	credits.queue_free()
	credits = await show_alone(Credits.new())
	credits.leave.connect(func(): left[0] += 1)
	await pad(JOY_BUTTON_B)
	check(left[0] == 2, "and can be skipped")
	credits.queue_free()


func _timelapse() -> void:
	var reel: Control = await show_alone(Timelapse.new())
	var left := [0]
	reel.leave.connect(func(): left[0] += 1)
	var whole: float = reel.lasts()
	check(whole >= 45.0 and whole <= 60.0 and Timelapse.STAY >= 2.5, "the timelapse takes 45 to 60 seconds (%.1f), and every find stays long enough" % whole)
	var quotes := FileAccess.get_file_as_string("res://making_of/timeline.md").replace("\n", " ")
	for one: Dictionary in Timelapse.LAYERS:
		check(not one.has("quote") or one.quote in quotes, "word for word: " + one.get("quote", "-"))
		check(one.finds.all(func(find): return reel._finds.has(find[0])), "and its pictures are there")
	await wait(1.0)
	await picture("x_dug_00")
	for i in Timelapse.LAYERS.size():
		reel.clock = Timelapse.START + i * (Timelapse.CUT + Timelapse.STAY) + Timelapse.CUT + 0.6
		await wait(0.1)
		await picture("x_dug_%02d" % (i + 1))
	for k in 4:
		reel.clock = Timelapse.START + 3 * (Timelapse.CUT + Timelapse.STAY) + Timelapse.CUT * [0.18, 0.32, 0.5, 0.75][k]
		await process_frame
		await picture("x_dug_cut_%d" % k)
	var before: float = reel.clock
	Input.action_press("ui_accept")
	await wait(0.5)
	Input.action_release("ui_accept")
	check(reel.clock - before > 2.0, "holding a key hurries it")
	reel.clock = whole - 0.5
	await until(func(): return left[0] > 0, 3.0)
	check(left[0] == 1, "it ends by itself")
	reel.queue_free()
	reel = await show_alone(Timelapse.new())
	reel.leave.connect(func(): left[0] += 1)
	await pad(JOY_BUTTON_B)
	check(left[0] == 2, "and can be skipped")
	reel.queue_free()


## All the way: the last boss dies, the page, the credits, the title.
func _won() -> void:
	var world: Node2D = load("res://world.tscn").instantiate()
	world.progress = new_progress()
	world.progress.keys.assign(["duke", "widow", "morell"])
	world.progress.strata = Content.STRATA.size() - 1
	world.progress.save_file()  # the world reads it again
	root.add_child(world)
	current_scene = world
	await wait(0.5)
	check(world.boss != null, "somebody waits at the very bottom")
	var count: Node2D = world.boss
	count.hurt(1e6, Vector2.ZERO, true)
	if world.over == "":
		world.kill(count)
	check(world.over == "won" and "count" in world.progress.keys, "without him the garden is won")
	var hud: Control = world.get_node("HudLayer/Hud")
	await until(func(): return hud.screen != null and hud.screen.get_script() == Won, 12.0)
	check(hud.screen != null and hud.screen.get_script() == Won, "the last page opens")
	await wait(4.0)
	await picture("x_won_page")
	var roll: Array = root.find_children("*", "BaseButton", true, false).filter(func(plank): return plank.is_visible_in_tree() and plank.get("label") == "Roll the credits")
	check(roll.size() == 1, "with a way to the credits")
	if roll.size() == 1:
		await click(middle(roll[0]))
	await wait(1.5)
	var reels := root.find_children("*", "Control", true, false).filter(func(child): return child.get_script() == Credits)
	check(reels.size() == 1, "they roll")
	await picture("x_won_credits")
	if reels.size() == 1:
		reels[0].clock = reels[0].lasts() + reels[0].ENCORE - 0.5
	await wait(3.0)
	check(is_instance_valid(current_scene) and current_scene.get("planks") != null and current_scene.waiting == null and focus() == current_scene.planks.dig, "and end at the title, with no grave waiting")
	await picture("x_won_title")
	check(not is_instance_valid(world) or world.is_queued_for_deletion(), "the world is gone")
	if is_instance_valid(current_scene):
		current_scene.queue_free()


## The artist's layers: in his usual clothes he must look as on the one usual sheet, in every pose and direction.
func _worn() -> void:
	var characters: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json")).characters
	var sewn: Array = Ledger.TREATS.keys().filter(func(treat): return Outfit.is_sewn(characters, treat))
	print("sewn: ", sewn)
	if sewn.is_empty():
		return
	var usual: Array[String] = ["undertaker_bare", "wear_coat", "wear_hat", "wear_shovel"]
	for treat: String in sewn:
		var with: Dictionary = characters["wear_" + treat]
		check(with.frame == characters.undertaker.frame and with.anchor == characters.undertaker.anchor and with.columns == characters.undertaker.columns and characters.undertaker.anims.keys().all(func(pose): return with.anims.has(pose)), "%s fits him in every pose" % treat)
	var stage := Control.new()
	stage.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(stage)
	var shown := {"outfit": usual, "pose": "idle", "clock": 0.0}
	stage.draw.connect(func():
		stage.draw_rect(Rect2(0, 0, 1280, 720), Color("6b4a35"))
		for row in 8:
			Outfit.undertaker(stage, shown.outfit, shown.pose, shown.clock, row, Vector2(170 + row % 4 * 310, 300 + int(row / 4.0) * 350), 1.0))
	var suit: Array[String] = ["undertaker_bare", "wear_coat", "wear_hat", "wear_shovel"]
	for treat: String in sewn:
		suit[1 + ["coat", "hat", "shovel"].find(Ledger.TREATS[treat].slot)] = "wear_" + treat
	for pose: String in characters.undertaker.anims:
		shown.pose = pose
		shown.clock = (int(characters.undertaker.anims[pose].count) / 2 + 0.5) / float(characters.undertaker.anims[pose].fps)
		for pair in [["usual", Outfit.USUAL], ["layers", usual], ["suit", suit]]:
			shown.outfit = pair[1]
			stage.queue_redraw()
			await wait(0.1)
			await picture("x_worn_%s_%s" % [pose, pair[0]])
	# The shovel passes behind his coat and hat: with the artist's order he must be closer to the usual sheet than without it.
	# (Never the same: on the usual sheet his shadow falls on the shovel.)
	var bare: Dictionary = Ink._sheet("undertaker_bare")
	var order: Array = bare.order
	var off := [0.0, 0.0]
	for frame in int(characters.undertaker.anims.walk.count) if folder != "" else 0:
		var seen: Array[Image] = []
		for clothes in [Outfit.USUAL, usual, usual]:
			if seen.size() == 2:
				bare.erase("order")
			shown.merge({"outfit": clothes, "pose": "walk", "clock": (frame + 0.5) / float(characters.undertaker.anims.walk.fps)}, true)
			stage.queue_redraw()
			await process_frame
			await RenderingServer.frame_post_draw
			seen.append(root.get_texture().get_image())
		bare.order = order
		for i in 2:
			off[i] += seen[0].compute_image_metrics(seen[1 + i], false).mean_squared
	print("walking, off the usual sheet: %.1f in the artist's order, %.1f without" % off)
	check(folder == "" or off[0] < off[1] * 0.8, "the layers lie in the right order")
	stage.free()
	for id: String in suit + usual + Outfit.USUAL:
		Ink.forget(id)
	# and in the game: walking, digging, lying, and pulled into the crack
	Ledger.wearing = {}
	for treat: String in sewn:
		Ledger.wearing[Ledger.TREATS[treat].slot] = treat
	var world := await dig_in("medium")
	check(world.view.outfit == suit, "the game draws what he wears")
	print("he wears %s; %.0f MB of pictures" % [world.view.outfit, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0])
	for action: String in ["right", "down", "left", "up", "play_dead", "shovel"]:
		if InputMap.has_action(action):
			Input.action_press(action)
			await wait(0.35)
			await picture("x_worn_game_" + action)
			Input.action_release(action)
			await wait(0.3)
	world.kill(world.boss)
	world.descent = world.GRAB_TIME
	for i in 4:
		await wait(0.65)
		await picture("x_worn_pulled_%d" % i)
	Ledger.wearing = {}
	world.free()
	current_scene = null
	await wait(0.3)
	world = await dig_in("medium")
	print("he wears %s; %.0f MB of pictures" % [world.view.outfit, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0])
	world.free()
	current_scene = null
	# and on the menus
	for treat: String in sewn:
		Ledger.wearing[Ledger.TREATS[treat].slot] = treat
	var title: Control = await show_alone(load("res://ui/title.tscn").instantiate())
	await wait(1.0)
	await picture("x_worn_title")
	title.free()
	Ledger.wearing = {}


## Suits together that show pieces nobody has seen in the game yet: walking, swinging, lying, pulled down, and on the title.
func _suits() -> void:
	for suit: Array in [["bee_bonnet", "merchant", "gilded_spade"], ["nest", "dress_uniform", "parasol"], ["count_topper", "skeleton_suit", "gilded_spade"], ["duke_crown", "patchwork", "parasol"]]:
		Ledger.wearing = {"hat": suit[0], "coat": suit[1], "shovel": suit[2]}
		var world := await dig_in("medium")
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.queue_free()
		check(world.view.outfit == ["undertaker_bare", "wear_" + suit[1], "wear_" + suit[0], "wear_" + suit[2]], "he wears %s" % [suit])
		for action: String in ["down", "up", "right", "shovel", "play_dead"]:
			Input.action_press(action)
			await wait(0.12 if action == "shovel" else 0.55)
			await picture("x_suit_%s_%s" % [suit[1], action])
			Input.action_release(action)
			await wait(0.4)
		world.kill(world.boss)
		world.descent = world.GRAB_TIME
		await wait(1.95)
		await picture("x_suit_%s_pulled_0" % suit[1])
		await wait(0.65)
		await picture("x_suit_%s_pulled_1" % suit[1])
		world.free()
		current_scene = null
		var title: Control = await show_alone(load("res://ui/title.tscn").instantiate())
		await wait(1.0)
		await picture("x_suit_%s_title" % suit[1])
		title.free()
		var room: Control = Wardrobe.new()
		await show_alone(room)
		await picture("x_suit_%s_wardrobe" % suit[1])
		room.free()
	Ledger.wearing = {}


## A win counts from the moment the boss falls: once, whether you quit in that second, close the game, or go on; on hardcore too.
func _quitters() -> void:
	var room := Wardrobe.new()
	for difficulty in ["medium", "hardcore"]:
		for way in ["title", "close", "down", "won"]:
			Ledger.wearing = {}
			Ledger._counts = {}
			Ledger.fresh.clear()
			Ledger.news.clear()
			Ledger.save_file()
			var world: Node2D = load("res://world.tscn").instantiate()
			world.progress = new_progress(difficulty)
			world.progress.keys.assign(["duke", "widow", "morell"] if way == "won" else [])
			world.progress.strata = Content.STRATA.size() - 1 if way == "won" else 0
			world.progress.save_file()
			root.add_child(world)
			current_scene = world
			await wait(0.3)
			var hud: Control = world.get_node("HudLayer/Hud")
			var boss: Node2D = world.boss
			var kind: String = boss.kind
			boss.awake = true
			boss.hurt(1e6, Vector2.ZERO, true)
			if world.boss != null:
				world.kill(boss)
			var saved := func(id: String) -> int:
				return int(JSON.parse_string(read(MY_LEDGER)).counts.get(id, 0))
			var once := func() -> bool:
				return ["wins", "wins_" + difficulty, "beat_" + kind, "shovel_" + kind, "shovel_bosses"].all(func(id): return Ledger.count(id) == 1 and saved.call(id) == 1) and Ledger._counts.has("best_" + kind) \
					and Ledger.count("beat_%s_hardcore" % kind) == (1 if difficulty == "hardcore" else 0)
			var story := "%s, %s: " % [difficulty, way]
			check(once.call() and kind in world.progress.keys, story + "in the ledger file the moment the boss falls, with the key")
			match way:
				"title":
					await key(KEY_ESCAPE)
					await wait(0.1)
					check(hud.screen != null, story + "you can still pause")
					hud._paused_chose("title")
					await wait(1.0)
					check(current_scene.name == "Title" and current_scene.waiting == world, story + "and be back at the title")
					Ledger.open(MY_LEDGER)
					check(Ledger.has("duke_crown") and Ledger.has("gilded_spade") and "duke_crown" in Ledger.fresh, story + "the pieces hang in the wardrobe")
					if difficulty == "medium":
						current_scene.planks.wardrobe.grab_focus()
						await key(KEY_ENTER)
						await wait(0.6)
						await picture("x_quit_wardrobe")
						await key(KEY_ESCAPE)
						await wait(0.3)
					current_scene.planks.dig.grab_focus()
					await key(KEY_ENTER)
					await wait(1.0)
					check(world.is_inside_tree() and paused and hud.screen != null and once.call(), story + "his grave comes back, still paused")
					await key(KEY_ESCAPE)
					await until(func(): return hud.is_inside_tree() and world.over == "descended", 14.0)
					await wait(0.5)
					check(world.over == "descended", story + "back in the grave he is pulled down")
				"close":
					hud.close()
					check(world.over in ["", "descended"] and Ledger.count("deaths") == 0, story + "closing the game is no death")
				"down":
					await wait(1.5)
					await picture("x_quit_tag_" + difficulty)
					await until(func(): return world.over == "descended", 14.0)
					await wait(0.5)
					check(Ledger.count("runs") == 1 and Ledger.count("deaths") == 0, story + "one run, no death")
					world.go_down()
					await wait(0.3)
				"won":
					await until(func(): return hud.screen != null and hud.screen.get_script() == Won, 12.0)
					check(hud.screen != null and hud.screen.get_script() == Won and Ledger.count("runs") == 1, story + "the last page")
			Ledger.save_file()
			check(once.call(), story + "and still exactly once")
			if is_instance_valid(world):
				world.free()
			if is_instance_valid(current_scene) and not current_scene.is_queued_for_deletion():
				current_scene.free()
			current_scene = null
			await wait(0.1)
	# the two long hints
	for treat in ["gilded_spade", "plain_truth"]:
		var text: String = Ledger.TREATS[treat].hint
		print("%s: %d px letters" % [treat, Ink.fitting(text, 600, 25)])
	Ledger._counts = {}
	await show_alone(room)
	for treat in ["gilded_spade", "plain_truth"]:
		for child in room.find_children("*", "Control", true, false):
			if child.get("treat") == treat:
				child.grab_focus()
		await wait(0.4)
		await picture("x_quit_hint_" + treat)
	room.free()


## What a world holds of the things the hints ask for, on average over some worlds.
func _plenty() -> void:
	var world := await dig_in("medium")
	world.progress.keys.assign(["duke", "widow", "morell"])
	world.progress.save_file()
	for depth in Content.STRATA.size():
		var sum := {}
		for i in 5:
			world.progress.strata = depth
			world.start()
			await process_frame
			for enemy in world.enemies:
				sum[enemy.kind] = sum.get(enemy.kind, 0) + 1
			for wave: Array in world.strata.waves:
				for kind in wave:
					sum[kind] = sum.get(kind, 0) + 1
			sum.SECRETS = sum.get("SECRETS", 0) + world.secrets_total
			sum.DUNGEONS = sum.get("DUNGEONS", 0) + world.level.places.filter(func(place): return place.type in ["ambush", "vigil", "gauntlet", "loom", "nursery", "colours", "range", "banquet", "pendulum", "hollow"]).size()
			sum.PLACES = sum.get("PLACES", 0) + world.level.places.size()
		for what in sum:
			sum[what] /= 5.0
		print("world %d: %s" % [depth + 1, sum])
	world.free()
	current_scene = null


## Every hint in the wardrobe, done for real with one left to do: it must be possible, and the treat must come by itself.
func _hints() -> void:
	var kinds := {"turnip_top": "turnip", "bee_bonnet": "wasp", "rib_shovel": "mole"}
	Ledger._counts = {}
	var done: Array[String] = []
	var nearly := func(treat: String) -> void:
		var info: Dictionary = Ledger.TREATS[treat]
		Ledger._counts[info.count] = float(info.need) - 1.0
		Ledger.news.clear()
		Ledger.fresh.clear()
	var earned := func(treat: String, how: String) -> void:
		check(Ledger.has(treat) and treat in Ledger.fresh, "%s: %s" % [treat, how])
		done.append(treat)
	var world := await dig_in("medium")
	world.progress.keys.assign(["duke", "widow", "morell"])
	world.progress.bought = {}
	world.progress.save_file()
	world.start()
	await wait(0.2)
	var player: Node2D = world.player
	var clear := func() -> void:
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.queue_free()
	clear.call()
	for treat: String in kinds:
		nearly.call(treat)
		var one: Node2D = world.spawn(kinds[treat], player.position + Vector2(40, 0))
		one.hp = 1.0
		player.aim = Vector2.RIGHT
		player.facing = player.aim
		player._swing_shovel()
		earned.call(treat, "the shovel puts down one more %s" % kinds[treat])
	for treat in ["nightcap", "shroud", "nest"]:
		nearly.call(treat)
	var looking: Node2D = world.spawn("turnip", player.position + Vector2(260, 0))
	looking.alert = true
	looking.recover_left = 9.0
	Input.action_press("play_dead")
	await wait(2.0)
	Input.action_release("play_dead")
	print("he lay ", Ledger._counts.lain - 1799.0, " s; fooled ", Ledger._counts.fooled)
	earned.call("nightcap", "lying down once more")
	earned.call("shroud", "a second longer")
	if not Ledger.has("nest"):  # he was still busy
		looking.recover_left = 0.0
		Input.action_press("play_dead")
		await wait(2.0)
		Input.action_release("play_dead")
	earned.call("nest", "an alert turnip believes it")
	clear.call()
	await wait(0.6)
	nearly.call("gerald_bowler")
	player.position = world.gerald.pos + Vector2(60, 0)
	Input.action_press("play_dead")
	await wait(3.0)
	Input.action_release("play_dead")
	await wait(0.5)
	earned.call("gerald_bowler", "lying down beside Gerald, and up again")
	nearly.call("soup_ladle")
	world.add_pile(player.position + Vector2(20, 0), 20.0, "bloom")
	Input.action_press("scoop")
	await wait(0.6)
	Input.action_release("scoop")
	earned.call("soup_ladle", "one more heap of mulch")
	# secrets: behind a cracked wall, and in a nook
	var level = world.level
	for way in ["wall", "nook"]:
		nearly.call("pumpkin_husk")
		nearly.call("merchant")
		var before: int = world.secrets_found
		if way == "wall":
			for i in level.tiles.size():
				var tile := Vector2i(i % level.size.x, int(i / float(level.size.x)))
				if level.tile_at(tile) == level.CRACKED:
					for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
						if world.secrets_found == before and level.tile_at(tile + side) == level.FLOOR:
							player.position = level.middle(tile + side)
							player.aim = -Vector2(side)
							player.facing = player.aim
							player._swing_shovel()
					break
		else:
			var nooks: Array = level.places.filter(func(place): return place.type == "nook" and not place.visited)
			if not nooks.is_empty():
				player.position = nooks[0].pos
				await wait(0.3)
		clear.call()
		check(world.secrets_found == before + 1, "a secret found (%s)" % way)
		earned.call("pumpkin_husk", "a %s counts" % way)
		earned.call("merchant", "and there is a seed in it")
	# every kind of mini dungeon there is
	var last: int = Content.STRATA.size()
	for depth in last:
		if depth > 0:
			world.progress.strata = depth
			world.start()
			await wait(0.2)
			player = world.player
		clear.call()
		player.hp = 1e6
		for i in world.level.places.size():
			var place: Dictionary = world.level.places[i]
			if place.type not in ["vigil", "gauntlet", "loom", "nursery", "colours", "range", "banquet", "pendulum", "hollow"]:
				continue
			nearly.call("dinner_fork")
			var gifts: Array = world.things.filter(func(thing): return thing.kind == "relic" and thing.place == i)
			if gifts.is_empty():
				check(false, "%s in world %d has something to take" % [place.type, depth + 1])
				continue
			world.looms.clear()  # solved
			world.cocoons.clear()
			world.targets.clear()
			player.position = gifts[0].pos
			await wait(0.1)
			clear.call()
			if place.state == "":
				place.state = "up"
			world.use(gifts[0])
			earned.call("dinner_fork", "%s in world %d" % [place.type, depth + 1])
		for i in world.level.places.size():
			var place: Dictionary = world.level.places[i]
			if place.type == "ambush":
				nearly.call("dinner_fork")
				player.position = place.pos
				await wait(0.2)
				for wave in 5:
					if place.state != "shut":
						break
					for enemy in world.enemies.duplicate():
						if enemy.home_place == i:
							world.kill(enemy)
					await wait(0.15)
				print("ambush in world %d: %s after %d waves, %s still there" % [depth + 1, place.state, world.ambush_wave, world.enemies.filter(func(enemy): return enemy.home_place == i).map(func(enemy): return enemy.kind)])
				earned.call("dinner_fork", "ambush in world %d" % (depth + 1))
	# the bosses, by shovel
	var bosses := {"duke": ["duke_crown", "gilded_spade"], "widow": ["widow_veil", "plain_truth"], "morell": ["iron_cap", "dress_uniform"], "count": ["count_topper", "skeleton_suit", "parasol"]}
	for depth in last:
		var kind: String = Content.STRATA[depth].boss
		for treat: String in bosses[kind]:
			if treat == "parasol":  # the third time; the topper is for the first
				continue
			world.free()
			var difficulty := "hard" if treat == "dress_uniform" else "hardcore" if treat == "skeleton_suit" else "medium"
			world = load("res://world.tscn").instantiate()
			world.progress = new_progress(difficulty)
			world.progress.keys.assign(["duke", "widow", "morell"])
			world.progress.strata = depth
			world.progress.save_file()
			root.add_child(world)
			current_scene = world
			await wait(0.3)
			nearly.call(treat)
			if treat == "count_topper":
				Ledger._counts["beat_count"] = 0.0
			await _shovel_down(world)
			earned.call(treat, "%s falls to the shovel on %s" % [kind, difficulty])
	nearly.call("parasol")
	world.free()
	world = load("res://world.tscn").instantiate()
	world.progress = new_progress()
	world.progress.keys.assign(["duke", "widow", "morell"])
	world.progress.strata = last - 1
	world.progress.save_file()
	root.add_child(world)
	current_scene = world
	await wait(0.3)
	await _shovel_down(world)
	earned.call("parasol", "the Count falls for the third time")
	for treat in ["halo", "patchwork"]:
		world.free()
		world = await dig_in("medium")
		nearly.call(treat)
		world.player.grace_left = 0.0
		world.player.hurt(1e6, null, "wasp")
		await wait(0.5)
		earned.call(treat, "one more death")
	var left := Ledger.TREATS.keys().filter(func(treat): return treat not in done)
	check(left.is_empty(), "no hint is left over %s" % [left])
	world.free()
	current_scene = null
	Ledger.news.clear()


## The last blow with the shovel, and everything until it is in the ledger.
func _shovel_down(world: Node2D) -> void:
	var boss: Node2D = world.boss
	var player: Node2D = world.player
	player.hp = 1e6
	boss.awake = true
	await wait(0.2)
	await until(func(): return not boss.get("buried"), 15.0)
	boss.hp = 0.01
	for i in 40:
		if not is_instance_valid(boss) or boss.hp <= 0.0:
			break
		boss.hp = 0.01
		player.hp = 1e6
		player.position = world.level.slide(boss.position, Vector2(boss.stats.radius + 25.0, 0), 12.0)
		player.aim = player.position.direction_to(boss.position)
		player.facing = player.aim
		player._swing_shovel()
		await wait(0.2)
	check(world.boss == null or world.over == "won", "the shovel is enough")
	check(world.shovel_win, "and the game knows it was only the shovel")
	await until(func(): return world.over in ["descended", "won"], 20.0)
	await wait(0.3)
