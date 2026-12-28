extends SceneTree
## Walks through every menu with real key, mouse and pad events, checks what they do, and saves pictures.
## Needs a real renderer for the pictures (run it through run_hidden.py); --headless only checks:
##   godot --path . --fixed-fps 60 --disable-vsync -s tests/ui_shots.gd [-- <picture folder>]
## Its waits count frames, so without --fixed-fps 60 a fast screen makes it look too early and fail.

const Bot := preload("res://tests/bot.gd")
const Ink := preload("res://ui/ink.gd")
const Settings := preload("res://ui/settings.gd")
const Bench := preload("res://ui/bench.gd")
const Book := preload("res://ui/book.gd")
const Ending := preload("res://ui/ending.gd")
const Between := preload("res://ui/between.gd")
const Won := preload("res://ui/won.gd")
const Hud := preload("res://hud.gd")
const Content := preload("res://content.gd")
const Epitaphs := preload("res://ui/epitaphs.gd")
const Ledger := preload("res://ledger.gd")

## Several of these may run at once, and they share user://
var SAVE := "user://test_ui_progress_%d.json" % OS.get_process_id()
var HARDCORE := "user://test_ui_hardcore_%d.json" % OS.get_process_id()
var SETTINGS := "user://test_ui_settings_%d.json" % OS.get_process_id()

var folder := ""
var passed := 0
var failures := 0
var errors: Logger


func _initialize() -> void:
	errors = load("res://tests/errors.gd").listen()
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0] if words.size() > 0 else ""
	_sweep()
	seed(5)
	if words.size() > 1:
		await _gallery(words.slice(1))
		_sweep()
		quit()
		return
	await process_frame  # or the title would only wake up after its paths were set
	await _title_and_bench()
	await _run_and_pause()
	await _hardcore()
	await _hud()
	await _newcomer()
	await _pulled()
	_epitaphs()
	_headlines()
	_card_texts()
	_sweep()
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d UI CHECKS PASSED" % passed)
	quit(1 if failures else 0)


func _sweep() -> void:
	for path: String in [SAVE, HARDCORE, SETTINGS]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


## Only looks at the ends of a run: `gallery` or the killers and bosses to show.
func _gallery(which: Array) -> void:
	await process_frame
	for id: String in which:
		if id == "title_drawn":  # how the title would look with him by pen
			await _title_drawn()
			continue
		if id == "pulled":
			await _pulled()
			print("%d passed, %d FAILED" % [passed, failures])
			continue
		if id == "card_texts":
			_card_texts()
			print("%d passed, %d FAILED" % [passed, failures])
			continue
		if id == "newcomer":
			await _newcomer()
			print("%d passed, %d FAILED" % [passed, failures])
			continue
		var killer := id.trim_prefix("after_")
		var run := {"gave_up": id == "crow", "killer": "" if id == "crow" else killer, "line": Epitaphs.KILLERS.get(killer, [Epitaphs.GAVE_UP])[0], "number": 7, "difficulty": Ledger.DIFFICULTIES.keys()[which.find(id) % 4], "seeds": 14, "headline": "Hole filled at last", "facts": [["Time below", "4:12"], ["Wax seals", "3"], ["Growths", "11"], ["Relics", "6"], ["Seed", "MILDRED1888W"]],
			"hook": "3 more seeds buy the Whetted Shovel at the potting bench.", "family": ["rotten", "bloom", "burrow"][which.find(id) % 3], "spend": false}
		if id.begins_with("after_"):
			var at: int = range(Content.STRATA.size()).filter(func(i): return Content.STRATA[i].boss == killer)[0]
			run.merge({"boss": killer, "key": Content.STRATA[at].key, "next": Content.STRATA[at + 1], "headline": Content.STRATA[at].won, "hook": "Your 28 seeds would buy any of 3 upgrades at the potting bench."}, true)
		if id == "crow":
			run.headline = "Undertaker takes nap"
		if id == "won":
			run.headline = Content.STRATA[-1].won
		for strata: Dictionary in Content.STRATA:
			if id == strata.boss:
				run.headline = Hud.at_large(strata.boss_name)
		var ending: Control = (Between if id.begins_with("after_") else Won if id == "won" else Ending).new(run)
		root.add_child(ending)
		if id.begins_with("after_"):
			await wait(3.4)
		await wait(3.6)
		await picture(id)
		ending.queue_free()


## Whatever the paper prints ends above the number of seeds and stays large enough to read.
func _headlines() -> void:
	for strata: Dictionary in Content.STRATA:
		for line: String in [strata.won, Hud.at_large(strata.boss_name)]:
			check(Ink.fitting(line.to_upper(), 312, 40, Ink.tall) >= 26 or Ending.column_size(line) >= 24, "'%s' fits into the paper" % line)
	for id: String in Ledger.DIFFICULTIES:
		check(Ending.grave_size("Grave number 9999, dug on", Ledger.DIFFICULTIES[id].name.to_upper()) >= 16, "grave 9999 on %s can still be read" % id)


## What growths and relics do can be read wherever it stands: on the card, on the slip at the belt and in the line that announces it.
func _card_texts() -> void:
	const GrowthCard := preload("res://ui/growth_card.gd")
	for id: String in Content.MUTATIONS:
		for tier in [1, 2, 3]:
			var text := Content.does(id, tier) + "."
			var sizes := [GrowthCard.small(text, 132.0), GrowthCard.small(text, GrowthCard.ROOM), Ink.fitting(text, 760, 22)]
			var high := Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, 200.0, sizes[1]).y
			print("%s %d: %s, %d of %d high" % [id, tier, sizes, high, GrowthCard.ROOM])
			check(sizes[0] >= 17 and high <= GrowthCard.ROOM and sizes[2] >= 16, "%s, tier %d can be read %s" % [id, tier, sizes])
	for list: Dictionary in [Content.RELICS, Content.CURSED, Content.SYNERGIES]:
		for id: String in list:
			var text: String = list[id].text + "."
			var high := Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, 266.0, 17).y
			print("%s: %d high, %d" % [id, high, Ink.fitting(text, 760, 22)])
			check((high <= 70.0 or list == Content.SYNERGIES) and Ink.fitting(text, 760, 22) >= 16, "%s can be read (%d high, %d)" % [id, high, Ink.fitting(text, 760, 22)])


## While a hand pulls you down, the screen belongs to the hand.
func _pulled() -> void:
	Ledger.open("")
	var world := Bot.open(self)
	await wait(0.2)
	world.start(3)
	var hud: Control = world.get_node("HudLayer/Hud")
	world.add_pile(world.player.position + Vector2(90, 0), 40.0, "bloom")
	await wait(0.6)
	check(hud._shown == 1.0 and hud.self_modulate.a == 1.0, "the display is there")
	world.descent = world.GRAB_TIME + 0.05
	await wait(1.2)
	check(hud._shown == 1.0 and world.pulled() == 0.0, "it stays while the abyss waits")
	Bot.look_down(world)
	await wait(1.0)
	check(world.pulled() > 0.0 and hud._shown == 1.0 and world.player.news == "The abyss looks like a hand...", "and while he looks into it, or nobody could read what he sees")
	await wait(0.6)
	check(hud._shown > 0.0 and hud._shown < 1.0, "it fades when a hand has you")
	await wait(0.22)
	check(hud._shown == 0.0 and hud._tag.modulate.a == 0.0 and (hud.self_modulate.a == 0.0 or world.descent < world.GRAB_TIME - world.GRAB_SKIP), "all of it, and nothing says skip before you can")
	await wait(0.6)
	check(hud.self_modulate.a > 0.7, "then a quiet word in the corner")
	Ledger.news.assign(["halo"])
	await wait(0.1)
	check(hud._tag.treat == "", "a treat waits until somebody can see it")
	await picture("pulled")
	Input.action_press("use")
	await wait(0.1)
	Input.action_release("use")
	check(world.over == "descended", "and it is true")
	await wait(0.4)
	hud.screen.down.emit()
	await wait(0.6)
	check(world.over == "" and hud._shown == 1.0 and hud.self_modulate.a == 1.0, "after the landing it is all back")
	check(hud._tag.treat != "" and ("halo" in Ledger.news or hud._tag.treat == "halo"), "and so are the treats")
	await picture("landed")
	world.free()
	paused = false


## The first ten minutes of somebody who has never seen any of this. Every lesson comes when it is needed, and goes once you have done it.
func _newcomer() -> void:
	_sweep()  # nothing from the tests before
	Ledger.open("")
	var progress = load("res://progress.gd").new()
	progress.path = ""
	var title := _open_title(progress)
	Settings.open(SETTINGS)
	Settings.change("pause_away", false)  # another test may take the focus
	progress.path = SAVE
	progress.hardcore_path = HARDCORE
	await wait(1.4)
	await picture("first_1_title")
	await key(KEY_ENTER)
	await wait(0.6)
	await picture("first_2_how_hard")
	await key(KEY_ENTER)
	await wait(0.9)
	await picture("first_3_how_to")
	await key(KEY_ESCAPE)  # whoever knows it all can skip it
	await wait(1.6)
	var world := current_scene
	check(world.name == "World", "two presses and a skip from the title into the first grave")
	if world.name != "World":
		return
	check(world.progress.seeds == 0 and world.progress.bought.is_empty() and world.strata.boss == "duke", "which starts with nothing, in the first world")
	world.start(3)
	await wait(1.0)
	var hud: Control = world.get_node("HudLayer/Hud")
	var player = world.player
	await picture("first_3_run")
	var clear := func():
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.queue_free()
		world.piles.clear()
	clear.call()
	await wait(1.2)
	check(hud._lesson == "", "nothing to learn, nothing said")
	world.time = 8.5
	world.view._hinted = true
	world.view.hint_left = 5.0
	await wait(1.2)
	check(hud._lesson == "", "never two hints at once")
	world.view.hint_left = 0.0
	await wait(1.2)
	check(hud._lesson == "trail", "whoever just stands there is shown the trail")
	await picture("first_3_trail")
	var here: Vector2 = player.position
	player.position = world.gerald.pos + Vector2(70, 0)
	await wait(1.6)
	check(hud._lesson == "gerald", "and Gerald is introduced")
	await picture("first_3_gerald")
	player.position = here
	world.time = 2.0
	await wait(1.2)
	check(hud._lesson == "", "away from him, not a word")
	world.add_pile(player.position + Vector2(90, 0), 40.0, "bloom")
	await wait(1.2)
	check(hud._lesson == "scoop", "the first mulch explains the scoop")
	await picture("first_4_scoop")
	Input.action_press("scoop")
	await wait(1.6)
	Input.action_release("scoop")
	check(player.pack_total() > 25.0, "holding it fills the jar")
	await wait(1.2)
	check(hud._lesson == "compost", "a jar with something in it explains lying down")
	await picture("first_5_compost")
	player.hp = 50.0
	Input.action_press("play_dead")
	await wait(1.9)
	check(hud._lesson == "grow" and player.hp > 50.0, "and lying down explains the root")
	await picture("first_6_grow")
	Input.action_release("play_dead")
	await wait(0.8)
	player.pack.bloom = 45.0
	player.tea = 1.0
	world.spawn("turnip", player.position + Vector2(170, 60))
	world.enemies[-1].alert = true
	player.hp = 90.0
	await wait(1.1)
	check(hud._lesson == "spray", "a turnip and some tea explain the spray")
	await picture("first_7_spray")
	Input.action_press("spray")
	await wait(1.3)
	Input.action_release("spray")
	player.hp = 90.0
	player.grace_left = 5.0
	await wait(1.1)
	check(player.tea <= 0.0 and hud._lesson == "dry", "a dry tank explains where tea comes from (%s, %.1f)" % [hud._lesson, player.tea])
	await picture("first_7b_dry")
	player.hp = 40.0
	player.grace_left = 5.0
	await wait(1.1)
	check(hud._lesson == "dead", "a beating explains playing dead")
	await picture("first_8_dead")
	clear.call()
	player.pack.bloom = 0.0
	Ledger.add("refilled")
	Ledger.add("runs")  # or, still standing at the start, you would be shown the trail
	world.time = hud.HELP_TIME + 0.5
	await wait(2.4)
	check(hud._lesson == "seals", "with nothing else going on: where the seals are")
	await picture("first_9_seals")
	for id in ["scooped", "compostings", "sprayed", "refilled", "fooled", "seals", "runs"]:
		Ledger.add(id, 40)
	world.add_pile(player.position + Vector2(90, 0), 40.0, "bloom")
	await wait(2.4)
	check(hud._lesson == "", "who has done it all is left alone")
	player.tea = 1.0
	hud._dry = false
	for i in 6:
		hud._teach(9.0)
		Ledger.open("")
		hud._teach(9.0)
		Ledger.add("scooped", 40)
		Ledger.add("compostings", 40)
	check(hud._said.scoop == 4, "nobody is told more than four times")
	for said in hud.LESSONS.values():
		check(Ink.width(said[1], 22) < 860.0, "short enough: " + said[1])
	Ledger.open("")
	world.earn_seeds("seal")
	player._die("turnip")
	await wait(4.5)
	await picture("first_a_death")
	hud.screen.bench.emit()
	await wait(0.9)
	await picture("first_b_bench")
	world.free()
	paused = false


func _title_drawn() -> void:
	var progress = load("res://progress.gd").new()
	progress.path = ""
	progress.seeds = 14
	progress.runs = 9
	progress.keys.assign(["duke"])
	var title := _open_title(progress)
	await process_frame
	Ledger.open("")
	title.outfit = [] as Array[String]
	var drawn := Control.new()
	drawn.draw.connect(func():
		drawn.draw_set_transform(Vector2(938, 430), 0.0, Vector2(0.42, 0.42))
		Ink.draw(drawn, "standing", Vector2(-190, -676)))
	title.add_child(drawn)
	await wait(1.4)
	await picture("title_drawn")
	title.queue_free()


## Every line fits the stone, every condition can be met, and nothing repeats too soon.
func _epitaphs() -> void:
	var dull := {"gave_up": false, "killer": "turnip", "deaths": 7, "same_killer": 1, "boss_left": 0.0, "lying": false, "cursed": false, "time": 300.0, "played_dead": true, "jar": 0.2, "gourd": false, "threw": false,
		"could_afford": false, "upgrades": 3, "secrets": 1, "hit_gerald": false}
	var met := {"first death": {"deaths": 1}, "50th death": {"deaths": 50}, "third time running": {"same_killer": 3}, "boss nearly dead": {"boss_left": 0.05}, "playing dead": {"lying": true}, "cursed": {"cursed": true}, "under a minute": {"time": 20.0},
		"twenty minutes": {"time": 1300.0}, "never played dead": {"played_dead": false}, "full jar": {"jar": 1.0}, "gourd unused": {"gourd": true}, "rich": {"could_afford": true}, "no upgrades": {"upgrades": 0}, "no secrets": {"secrets": 0}, "hit Gerald": {"hit_gerald": true}}
	var moments: Dictionary = Epitaphs.RARE.merged(Epitaphs.MOMENTS)
	for moment: String in moments:
		check(met.has(moment) and Epitaphs.fits(moment, dull.merged(met.get(moment, {}), true)) and not Epitaphs.fits(moment, dull), "\"%s\" can happen" % moment)
	for killer: String in Epitaphs.KILLERS:
		check(Epitaphs.KILLERS[killer].size() >= 2 and Ink.picture("killer_" + Ending.ITS_MASTER.get(killer, killer)) != null, killer + " has two lines or more, and somebody to be pleased")
	var lines: Array = moments.values() + Epitaphs.ALWAYS + [Epitaphs.GAVE_UP]
	for killer: String in Epitaphs.KILLERS:
		lines += Epitaphs.KILLERS[killer]
	for line: String in lines:
		check(Ending.epitaph_size(line) >= 26, "\"%s\" fits the stone, large (%d)" % [line, Ending.epitaph_size(line)])
	for kind: String in load("res://content.gd").ENEMIES:
		check(Epitaphs.KILLERS.has(kind), kind + " has something on its stone")
	Ledger.told.clear()
	var seen: Array[String] = []
	var of_wasp := 0
	for i in 90:
		var line: String = Epitaphs.choose(dull.merged({"killer": "wasp", "deaths": 60 + i}, true))
		check(seen.is_empty() or seen[-1] != line, "no line twice running")
		seen.append(line)
		of_wasp += int(line in Epitaphs.KILLERS.wasp)
	check(of_wasp == 60, "two deaths in three speak of the killer (%d of 90)" % of_wasp)
	for i in 300:
		check(Epitaphs.choose(dull.merged({"killer": Epitaphs.KILLERS.keys().filter(func(id): return id != "wasp").pick_random(), "deaths": 60 + i}, true)) not in Epitaphs.KILLERS.wasp, "bees only for wasps")
	Ledger.open("")


## Below, after a look into the abyss as soon as there is one.
func is_down(world: Node2D) -> bool:
	if is_instance_valid(world):
		Bot.look_down(world)
	return is_instance_valid(world) and world.over == "descended"


func until(done: Callable, longest: float) -> void:
	for i in int(longest * 60.0):
		if done.call():
			return
		await process_frame


func check(ok: bool, what: String) -> void:
	passed += int(ok)
	failures += int(not ok)
	if not ok:
		print("FAIL  " + what)


func wait(time: float) -> void:
	for i in maxi(roundi(time * 60.0), 1):
		await process_frame


func press(event: InputEvent) -> void:
	event.pressed = true
	Input.parse_input_event(event)
	await wait(0.05)
	var release: InputEvent = event.duplicate()
	release.pressed = false
	Input.parse_input_event(release)
	await wait(0.05)


func key(code: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	await press(event)


func pad(button: JoyButton) -> void:
	var event := InputEventJoypadButton.new()
	event.button_index = button
	await press(event)


func point(at: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.position = root.get_final_transform() * at
	event.global_position = event.position
	event.relative = Vector2(9, 0)
	Input.parse_input_event(event)
	await wait(0.05)


func click(at: Vector2) -> void:
	await point(at)
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.button_mask = MOUSE_BUTTON_MASK_LEFT
	event.position = root.get_final_transform() * at
	event.global_position = event.position
	await press(event)


func middle(button: Control) -> Vector2:
	return button.get_global_rect().get_center()


func focus() -> Control:
	return root.gui_get_focus_owner()


func picture(title: String) -> void:
	if folder != "":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/ui_%s.png" % [folder, title])


func _open_title(progress: RefCounted) -> Control:
	var title: Control = load("res://ui/title.tscn").instantiate()
	title.progress = progress
	root.add_child(title)
	current_scene = title
	return title


func _title_and_bench() -> void:
	var progress = load("res://progress.gd").new()
	progress.path = ""  # set the scene without reading or writing anything
	progress.seeds = 27
	progress.runs = 9
	progress.keys.assign(["duke"])
	progress.bought = {"coat": 1, "gut": 1, "urea": 10, "boots": 1}
	var title := _open_title(progress)
	Settings.open(SETTINGS)
	Settings.change("pause_away", false)  # another test may take the focus
	progress.path = SAVE
	progress.hardcore_path = HARDCORE
	await wait(1.4)
	await picture("title")
	var planks: Dictionary = title.planks
	check(focus() == planks.dig, "the title starts on Dig a Grave")
	await key(KEY_S)
	check(focus() == planks.greenhouse, "S goes down")
	await key(KEY_UP)
	await key(KEY_W)
	check(focus() == planks.quit, "and up goes round to the last one")
	await pad(JOY_BUTTON_DPAD_DOWN)
	check(focus() == planks.dig and Ink.on_pad, "the pad moves too")
	await point(middle(planks.settings))
	check(focus() == planks.settings and not Ink.on_pad, "the mouse chooses what it is over")
	# which strata
	planks.dig.grab_focus()
	await key(KEY_LEFT)
	check(progress.strata == 0 and focus() == planks.dig, "there is nothing left of the first strata")
	await key(KEY_D)
	check(progress.strata == 1, "right chooses the second strata")
	await pad(JOY_BUTTON_DPAD_RIGHT)
	check(progress.strata == 1 and planks.dig.shown == 2 and planks.dig.need() == "The Widow's Key opens it", "a locked strata is shown but not chosen")
	await wait(0.3)
	await picture("title_locked")
	await key(KEY_ENTER)
	await wait(0.8)
	check(current_scene == title and is_instance_valid(title) and not title._leaving, "and cannot be entered")
	await click(planks.dig.global_position + Vector2(24, 44))
	await click(planks.dig.global_position + Vector2(24, 44))
	check(progress.strata == 0, "a click on the arrow goes back")
	# settings
	await click(middle(planks.settings))
	check(title.screen is Book, "a click opens the settings")
	await key(KEY_ENTER)
	await wait(0.3)
	await picture("settings")
	await key(KEY_LEFT)
	check(Settings.now.graphics == "medium" and Settings.now.resolution == 0.75, "left turns the graphics down, and the resolution with them")
	await pad(JOY_BUTTON_DPAD_RIGHT)
	Settings.now.graphics = "low"
	Settings.open(SETTINGS)
	check(Settings.now.graphics == "high" and Settings.now.resolution == 1.0, "the pad turns them up again, and that is what the file says")
	await click(middle(title.screen.tabs.sound))
	await picture("settings_sound")
	var level_of := func(bus: String) -> float: return AudioServer.get_bus_volume_linear(AudioServer.get_bus_index(bus))
	await point(middle(title.screen.lines.sound[2]))
	await key(KEY_LEFT)
	await key(KEY_A)
	check(is_equal_approx(Settings.now.Music, 0.6) and is_equal_approx(level_of.call("Music"), 0.6), "left turns the music down")
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_DPAD_RIGHT)
	check(is_equal_approx(Settings.now.Effects, 0.9) and is_equal_approx(level_of.call("Effects"), 0.9), "the pad turns the effects up")
	var stroke: Control = focus()
	await click(stroke.global_position + Vector2(stroke.FROM, stroke.size.y / 2.0))
	check(Settings.now.Effects == 0.0 and AudioServer.is_bus_mute(AudioServer.get_bus_index("Effects")), "a click at its left end silences them")
	Settings.now.Effects = 1.0
	Settings.open(SETTINGS)
	check(is_equal_approx(Settings.now.Music, 0.6) and Settings.now.Effects == 0.0, "both are remembered")
	Settings.change("Effects", 0.8)
	Settings.change("Music", 0.8)
	await key(KEY_ESCAPE)
	check(title.screen is Book and focus() == title.screen.planks.settings, "Escape goes back one step")
	await key(KEY_DOWN)
	await key(KEY_F)
	await wait(0.3)
	await picture("controls")
	check(focus() == title.screen.lines["keys"][0], "F goes into the page")
	await pad(JOY_BUTTON_B)
	check(title.screen is Book and focus() == title.screen.planks.controls, "B out of it")
	await pad(JOY_BUTTON_B)
	check(title.screen == null and focus() == planks.settings, "and another one closes them")
	# the bench
	await key(KEY_UP)
	await pad(JOY_BUTTON_X)
	await key(KEY_F)
	var room: Control = title.screen
	var bench: Bench = room.get_child(-1)
	check(bench != null and focus() == bench.wares[1], "the bench opens on the first thing you can pay")
	await wait(0.4)
	await picture("bench")
	await key(KEY_F)
	check(progress.level("blade") == 1 and progress.seeds == 2, "F buys")
	await wait(0.18)
	await picture("bench_bought")
	await key(KEY_F)
	check(progress.level("blade") == 1 and progress.seeds == 2 and bench._word.begins_with("Not enough"), "but not what costs too much")
	await wait(0.1)
	await picture("bench_poor")
	await key(KEY_DOWN)
	await key(KEY_LEFT)
	check(focus() == bench.wares[4], "arrows walk the shelves")
	progress.seeds = 60
	await pad(JOY_BUTTON_A)
	check(progress.level("urea") == 10 and progress.seeds == 60 and bench._word.begins_with("You have all"), "nothing goes past its last level")
	await wait(0.4)
	await picture("bench_full")
	await click(bench.wares[3].global_position + Vector2(100, 100))
	check(focus() == bench.wares[3] and progress.level("satchel") == 0, "the first click only picks")
	await click(bench.wares[3].global_position + Vector2(100, 100))
	check(progress.level("satchel") == 1 and progress.seeds == 45, "the second one buys")
	await point(middle(bench.wares[6]))
	await click(Bench.BUY.get_center())
	check(progress.level("satchel") == 2 and progress.level("map") == 0 and progress.seeds == 20, "so does the Buy button, whatever the mouse crossed")
	await key(KEY_D)
	check(focus() in [bench.ledger, bench.wardrobe, bench.back], "right of the shelves is the side")
	await key(KEY_A)
	check(focus() in bench.wares, "and left of it are the shelves again")
	var saved = load("res://progress.gd").new()
	saved.path = SAVE
	saved.hardcore_path = HARDCORE
	saved.load_file()
	check(saved.seeds == 20 and saved.level("blade") == 1 and saved.level("satchel") == 2, "everything bought is saved")
	await key(KEY_ESCAPE)
	check(title.screen == room and focus() == room.things.bench, "Escape leaves the bench")
	await pad(JOY_BUTTON_B)
	check(title.screen == null and focus() == planks.greenhouse, "and B the greenhouse")
	await key(KEY_UP)
	await key(KEY_ENTER)
	await wait(0.3)
	await picture("how_hard")
	check(current_scene == title, "Dig a Grave asks how hard")
	await key(KEY_ENTER)
	await wait(0.4)
	await key(KEY_ESCAPE)  # How to Play, because the ledger is empty here
	await wait(0.8)


func _run_and_pause() -> void:
	var world := current_scene
	check(world.name == "World" and world.progress.seeds >= 20 and world.strata.boss == "duke", "Dig a Grave starts a run with your seeds")
	if world.name != "World":
		return
	await wait(0.5)
	await picture("run_start")
	world.player.mutations.assign(["paws", "roots", "tunnel"])
	world.player.synergies.assign(["rooted"])
	world.player.relics.assign(["truffle", "gourd"])
	await key(KEY_ESCAPE)
	var hud: Control = world.get_node("HudLayer/Hud")
	check(paused and hud.screen is Book, "Escape pauses")
	var before: float = world.time
	await wait(0.4)
	check(world.time == before, "and the run stands still")
	await picture("pause")
	await key(KEY_ENTER)
	await wait(0.1)
	check(not paused and hud.screen == null and world.time > before, "Keep digging goes on")
	await pad(JOY_BUTTON_START)
	check(paused, "Start pauses")
	await pad(JOY_BUTTON_START)
	check(not paused and world.over == "", "and goes on again")
	# to the title and back, with the run as it was
	await key(KEY_P)
	await key(KEY_UP)
	await key(KEY_F)
	await wait(0.3)
	var title := current_scene
	check(title.name == "Title" and title.waiting == world and not paused, "the run waits in the title")
	if title.name != "Title":
		return
	await wait(0.8)
	await picture("title_waiting")
	await key(KEY_DOWN)
	await key(KEY_ENTER)
	await key(KEY_ENTER)
	var had: int = world.progress.seeds
	title.screen.get_child(-1).wares[1].grab_focus()
	await key(KEY_F)
	check(world.progress.seeds == had, "nothing can be bought while it does")
	await key(KEY_ESCAPE)
	await key(KEY_ESCAPE)
	await key(KEY_UP)
	await key(KEY_ENTER)
	await wait(0.8)
	check(current_scene == world and paused and hud.screen is Book and world.player.relics.size() == 2, "and it comes back paused")
	await key(KEY_ESCAPE)
	check(not paused, "ready to go on")
	# give up
	await key(KEY_ESCAPE)
	await key(KEY_UP)
	await key(KEY_UP)
	await key(KEY_ENTER)
	await wait(0.3)
	await picture("give_up")
	await key(KEY_ENTER)
	check(world.over == "" and paused, "giving up asks first")
	await key(KEY_ENTER)
	await key(KEY_DOWN)
	await key(KEY_ENTER)
	await wait(0.6)
	check(world.over == "lost" and hud.screen is Ending and not paused, "then ends the run")
	await wait(2.6)
	await picture("gave_up")
	world.start()
	await wait(0.2)
	check(world.over == "" and hud.screen == null, "a new run clears the screen")
	# lose, look at the bench, dig again
	world.earned = 6
	world.seals = 2
	world.player.hurt(9999.0, null, "turnip")
	await wait(3.6)
	await picture("lost")
	check(hud.screen is Ending, "dying shows how it went")
	await pad(JOY_BUTTON_X)
	check(hud.screen is Bench and hud.screen.last != "", "then the bench")
	await wait(0.4)
	await picture("bench_after")
	world.start()
	await wait(0.1)
	world.earned = 11
	world.seals = 3
	world.player.mutations.assign(["paws", "roots", "claw"])
	world.player.hurt(9999.0, null, "widow")
	await wait(3.6)
	await picture("lost_widow")
	var runs: int = world.progress.runs
	await key(KEY_R)
	await wait(0.1)
	check(world.over == "" and hud.screen == null and world.progress.runs == runs, "R digs again")
	world.player.mutations.assign(["paws", "roots"])
	world.secrets_found = 1
	world.seals = 3
	for i in Content.STRATA.size():  # beaten, dragged down, and on or home
		var beaten: String = world.strata.boss
		var last: bool = i + 1 >= Content.STRATA.size()
		var wins: int = Ledger.count("wins")
		world.kill(world.boss)
		if last:
			await until(func(): return hud.screen is Won, 12.0)
			await wait(3.0)
			await picture("won")
			check(hud.screen is Won and hud.screen.run.headline == Content.STRATA[i].won, "after the last one there is tea")
			check(Ledger.count("wins") == wins + 1, "which is one win in the ledger")
			await pad(JOY_BUTTON_A)
			await wait(0.2)
			check(hud.screen.has_method("lasts"), "then the credits")
			await wait(4.0)
			await picture("won_credits")
			await key(KEY_ESCAPE)
			await wait(0.4)
			check(current_scene.name == "Title" and current_scene.waiting == null and not is_instance_valid(world), "and then the title")
			var after = current_scene.progress
			current_scene.queue_free()
			await wait(0.1)
			world = Bot.open(self)
			world.progress.keys = after.keys
			hud = world.get_node("HudLayer/Hud")
			break
		await until(func(): return is_down(world), 12.0)
		await wait(0.25)
		check(hud.screen is Between and beaten in world.progress.keys, "beating %s leads to the way down" % beaten)
		check(Ledger.count("wins") == wins + 1, "and is one win in the ledger")
		await wait(3.4)
		await picture("between_" + beaten)
		await wait(4.0)
		await picture("between_%s_gerald" % beaten)
		var kept: Array = world.player.mutations.duplicate()
		runs = world.progress.runs
		await key(KEY_F)
		await key(KEY_F)
		await wait(0.55)
		await picture("between_%s_falling" % beaten)
		await wait(1.0)
		check(world.over == "" and hud.screen == null and world.strata == Content.STRATA[i + 1], "Keep going lands in the next world")
		check(world.player.mutations == kept and world.progress.runs == runs, "with everything that grew, in the same run")
	world.progress.strata = 0
	world.start()
	await wait(0.2)
	runs = world.progress.runs
	world.kill(world.boss)
	await until(func(): return is_down(world), 12.0)
	await wait(0.4)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await wait(0.5)
	check(current_scene.name == "Title" and current_scene.waiting == null and not is_instance_valid(world), "Return to menu leads to the title")
	check(current_scene.progress.runs == runs + 1, "and counts as a run")
	current_scene.queue_free()
	await wait(0.1)


## Death takes the shelves, and so do giving up and closing the game; the way down does not.
func _hardcore() -> void:
	var world: Node2D = Bot.open(self)
	await wait(0.1)
	var hud: Control = world.get_node("HudLayer/Hud")
	var progress: RefCounted = world.progress
	world.player.hurt(9999.0, null, "turnip")
	await wait(3.6)
	await click(middle(hud.screen.planks[1]))
	await wait(0.4)
	await picture("again")
	var asked: Array = hud.screen.get_children().filter(func(child): return "stones" in child)
	check(asked.size() == 1, "Dig again asks how hard")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(focus() == hud.screen.planks[1], "and going back leaves you where you were")
	await click(middle(hud.screen.planks[1]))
	await wait(0.1)
	asked = hud.screen.get_children().filter(func(child): return "stones" in child)
	asked[0].stones.hardcore.pressed.emit()
	await wait(0.1)
	check(world.over == "" and hud.screen == null and progress.difficulty == "hardcore", "hardcore can be chosen there")
	for way: String in ["killed", "gives up", "closes the game"]:
		progress.seeds = 20
		progress.keys.assign(["duke"])
		progress.bought = {"coat": 2}
		var deaths: int = Ledger.count("deaths")
		match way:
			"killed":
				world.player.hurt(9999.0, null, "turnip")
			"gives up":
				await key(KEY_ESCAPE)
				await picture("hardcore_paused")
				hud._paused_chose("abandon")
			"closes the game":
				hud.close()
		await wait(3.6)
		check(world.over == "lost" and progress.bought.is_empty() and progress.keys.is_empty() and progress.seeds == 0, "hardcore: who %s loses the shelves" % way)
		check(Ledger.count("deaths") == deaths + 1, "hardcore: who %s dies once (%d)" % [way, Ledger.count("deaths") - deaths])
		if way == "gives up":
			await picture("hardcore_gave_up")
		world.start()
		await wait(0.1)
	progress.bought = {"coat": 2}
	world.kill(world.boss)
	await until(func(): return is_down(world), 12.0)
	hud.close()
	check(progress.bought == {"coat": 2} and "duke" in progress.keys, "hardcore: closing the game between two worlds loses nothing")
	progress.choose("medium")
	world.queue_free()
	await wait(0.1)


## Every state of the HUD, one after the other.
func _hud() -> void:
	Settings.path = ""
	var world: Node2D = Bot.open(self)
	await wait(0.1)
	for i in 3:  # the map turns with the view
		world.view.hint_left = 5.0
		await wait(0.2)
		await picture("hud_turned_%d" % i)
		await key(KEY_CTRL)
		await wait(1.2)
	check(not is_zero_approx(wrapf(world.view.turn, -PI, PI)), "Ctrl turns the view")
	world.view.set_turn(0.0)
	world.view.hint_left = 0.0
	world.start(3)
	var player = world.player
	var bot := Bot.new()
	for i in 60 * 16:
		if world.over != "":
			break
		player.hp = maxf(player.hp, 60.0)
		bot.step(world)
		await physics_frame
	Bot.release_all()
	player.pack = {"rotten": 31.0, "bloom": 20.0, "burrow": 13.0}
	player.composted.bloom = 26.0
	world.banner_left = 3.0
	world.banner = "The Litter Fields"
	world.banner_tip = ""
	player.hp = 66.0
	await wait(0.3)
	await picture("hud_early")
	for enemy in world.enemies.duplicate():
		if enemy != world.boss and enemy.position.distance_to(player.position) < 900.0:
			world.enemies.erase(enemy)
			enemy.queue_free()
	world.time = 60.0
	world.secrets_found = 1
	world.earn_seal()
	player.mutations.assign(["paws", "roots", "tunnel"])
	player.synergies.assign(["rooted"])
	player.relics.assign(["truffle", "gourd"])
	player.gourd_cooldown = 4.4
	player.pack = {"rotten": 48.0, "bloom": 35.0, "burrow": 17.0}
	player.bloated = true
	world.things.clear()
	world.offer_relics(player.position, world.Content.RELICS)
	await wait(0.4)
	await picture("hud_overfull")
	player.pack = {"rotten": 10.0, "bloom": 5.0, "burrow": 0.0}
	player.bloated = false
	world.things.clear()
	world.offer_relics(player.position, world.Content.CURSED)
	player.snared_left = 0.9
	player.hp = 20.0
	await wait(0.25)
	await picture("hud_tangled")
	world.things.clear()
	world.things.append({"kind": "thorns", "pos": player.position + Vector2(30, 0)})
	await wait(0.2)
	await picture("hud_thorns")
	world.things.clear()
	player.news_left = 0.0
	Input.action_press("play_dead")
	await wait(0.3)
	await picture("hud_lying")
	await wait(1.0)
	await picture("hud_dead")
	Input.action_release("play_dead")
	await wait(0.6)
	player.mutations.assign(world.Content.MUTATIONS.keys())
	player.synergies.assign(world.Content.SYNERGIES.keys())
	player.relics.assign(["nail", "spats", "tooth", "wick", "gourd"])
	player.hp = player.max_hp()
	world.boss.awake = true
	world.boss.hp = world.boss.stats.hp * 0.62
	player.tell("Something new grows on you: Worm Sense")
	await wait(0.3)
	await picture("hud_boss")
	await key(KEY_ESCAPE)
	await wait(0.3)
	await picture("pause_many")
	var pause: Control = world.get_node("HudLayer/Hud").screen
	await click(middle(pause.planks.carry))
	check(focus() == pause.cells[0], "What you carry leads into the table")
	for i in pause._headings.size() - 1:
		check(pause._headings[i + 1][4] - pause._headings[i][4] >= 38.0, "%s: how many of them stands above the next kind" % pause._headings[i][0])
	check(pause.cells.size() == Content.MUTATIONS.size() + Content.RELICS.size() + Content.CURSED.size() + Content.FOUND.size() + Content.SYNERGIES.size() + player.world.progress.UPGRADES.size() and pause.cells.all(func(cell): return Ink.picture("relic_" + cell.id) != null or Ink.picture(cell.id) != null or Ink.picture("dungeon/relic_" + cell.id) != null), "everything there is has its place and its picture")
	check(pause.cells.filter(func(cell): return cell.count > 0).size() == Content.MUTATIONS.size() + 5 + player.found.size() + Content.SYNERGIES.size() + player.world.progress.UPGRADES.keys().filter(func(id): return player.perk(id) > 0).size(), "what you have is not grey")
	for cell in pause.cells:
		for text: String in pause._about(cell):
			check(text.length() > 3 and "%d" not in text and "%s" not in text, "it says what it is")
	for id: String in ["nail", "button", "tooth", "fermented", "blade"]:
		var cell: Control = pause.cells.filter(func(one): return one.id == id)[0]
		await point(middle(cell))
		check(focus() == cell, "the mouse reads " + id)
		await wait(0.2)
		await picture("pause_reads_" + id)
	for i in 14:
		if focus() in pause.cells:
			await key(KEY_LEFT)
	check(focus() in pause.planks.values(), "left leads back to the coffins")
	await point(middle(pause.cells[0]))
	await key(KEY_ESCAPE)
	check(focus() == pause.planks.carry, "and so does Escape")
	await key(KEY_ESCAPE)
	world.boss.awake = false
	player.seed_left = 7.3
	await wait(0.1)
	await picture("hud_seed")
	player.seed_left = 0.0
	# a relic that is still held, in the second strata
	world.progress.keys.assign(["duke"])
	world.progress.strata = 1
	world.start(4)
	for place in world.level.places:
		if place.type == "loom":
			world.player.position = place.pos + Vector2(40, 0)
	world.time = 60.0
	await wait(1.2)
	await picture("hud_bound")
	world.queue_free()
	await wait(0.1)
