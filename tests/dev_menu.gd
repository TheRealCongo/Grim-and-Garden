extends SceneTree
## Presses ~ and every button of the developers' menu with real key and mouse events, in all four worlds, and checks that
## the files stay as they were. It writes to user://, so give it an APPDATA of its own:
##   godot --path . --fixed-fps 60 --disable-vsync -s tests/dev_menu.gd [-- <picture folder>]

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")
const Progress := preload("res://progress.gd")
const World := preload("res://world.gd")
const Title := preload("res://ui/title.gd")
const Sprouting := preload("res://ui/sprouting.gd")
const Tools := preload("res://tools.gd")

var folder := ""
var passed := 0
var failures := 0
var menu: CanvasLayer


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0] if words.size() > 0 else ""
	seed(5)
	if FileAccess.file_exists(Progress.FILE) and JSON.parse_string(FileAccess.get_file_as_string(Progress.FILE)).get("test") == null:
		print("There is a real save here. Give this test an APPDATA of its own.")
		quit(1)
		return
	_write(Progress.FILE, {"test": 1, "seeds": 7, "runs": 4, "strata": 0, "keys": [], "bought": {"coat": 1}, "gerald_due": 0})
	_write(Ledger.FILE, {"counts": {"deaths": 3, "runs": 4, "slain_turnip": 11}, "difficulty": "medium"})
	await process_frame
	load("res://ui/settings.gd").now.pause_away = false
	var title: Control = load("res://ui/title.tscn").instantiate()
	root.add_child(title)
	current_scene = title
	await wait(0.8)
	menu = root.get_node_or_null("DevMenu")
	check(menu != null, "the menu is there")
	await _on_the_title()
	await _on_you()
	await _what_you_carry()
	await _all_worlds()
	await _back_to_the_title()
	await _in_the_middle_of_a_real_grave()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d DEV MENU CHECKS PASSED" % passed)
	quit(1 if failures else 0)


func _on_the_title() -> void:
	check(not menu._sheet.visible and not menu._mark.visible, "nothing shows until you ask")
	await key(KEY_QUOTELEFT)
	check(menu._sheet.visible, "~ opens it on the title")
	check(range(4).all(func(i): return not menu.buttons["world_%d" % (i + 1)].disabled) and menu.buttons.invincible.disabled == false and menu.buttons.tank_full.disabled and menu.buttons.growth_mold.disabled, "there only the worlds work")
	await picture("title")
	await key(KEY_QUOTELEFT)
	check(not menu._sheet.visible, "~ closes it")
	await key(KEY_QUOTELEFT)
	await key(KEY_ESCAPE)
	check(not menu._sheet.visible and current_scene is Title, "so does Esc")
	check(not menu.testing, "looking changes nothing")
	await key(KEY_QUOTELEFT)
	await click("world_3")
	await until(func(): return current_scene is World, 12.0)
	await wait(0.8)
	check(current_scene is World and world().strata == Content.STRATA[2] and world().descended == 0, "a fresh grave in the third world, without a key to it")
	check(world().progress.path == "" and Ledger.path == "" and menu.testing and menu._mark.visible, "cut off from the files, and it says so")
	await picture("world_3")


func _on_you() -> void:
	var player = world().player
	await key(KEY_QUOTELEFT)
	check(menu._sheet.visible and paused, "the game waits while it is open")
	var at: Vector2 = player.position
	await key(KEY_P)
	check(world().get_node("HudLayer/Hud").screen == null, "the game does not hear the keys")
	await click("health_low")
	check(is_equal_approx(player.hp, player.max_hp() * 0.1), "nearly dead")
	await click("invincible")
	await key(KEY_QUOTELEFT)
	check(not paused, "and goes on after it")
	player.hurt(5000.0, null, "geyser")
	player.sicken(5000.0, "puffer")
	check(world().over == "" and is_equal_approx(player.hp, player.max_hp() * 0.1), "nothing takes health from you")
	await key(KEY_QUOTELEFT)
	await click("health_full")
	check(player.hp == player.max_hp(), "all of your health")
	await click("invincible")
	await wait(0.05)
	check(not player.immortal, "and off again")
	await click("tank_full")
	check(is_equal_approx(player.pack_total(), player.pack_max()) and is_equal_approx(player.pack.rotten, player.pack.burrow), "a full tank of everything")
	for family: String in player.pack:
		await click("tank_" + family)
		check(is_equal_approx(player.pack[family], player.pack_max()) and is_equal_approx(player.pack_total(), player.pack_max()), "a tank of " + family)
	await click("tank_empty")
	check(player.pack_total() == 0.0 and player.tea == 2.0, "an empty jar, and the tea is still there")
	await click("tea_full")
	check(player.tea == player.tea_max() and player.pack_total() == 0.0, "and the tea to the brim")
	await click("offer")
	check(player.choices.size() == 3, "three growths on offer")
	await key(KEY_QUOTELEFT)
	await wait(0.2)
	check(world().get_node("HudLayer/Hud").screen is Sprouting and paused, "and the cards wait for you")
	await picture("cards")
	player.grow(player.choices[0])
	await wait(0.2)
	check(not paused and player.growths() == 1, "one is taken and the game goes on")
	check(player.position.distance_to(at) < 60.0, "nobody walked anywhere")


func _what_you_carry() -> void:
	var player = world().player
	await key(KEY_QUOTELEFT)
	await click("growths_none")
	check(player.growths() == 0, "no growths")
	for id: String in Content.MUTATIONS:
		for tier in [1, 2, 3, 0]:
			await click("growth_" + id)
			check(player.tier(id) == tier, "%s at tier %d" % [id, tier])
		await click("growth_" + id, MOUSE_BUTTON_RIGHT)
		check(player.tier(id) == 3, id + ": a right click goes the other way")
		await click("growth_" + id, MOUSE_BUTTON_RIGHT)
	check(world().threat == 0, "one at the top does not wake them")
	for id: String in Content.RELICS.keys() + Content.CURSED.keys():
		await click("relic_" + id)
		check(player.relics.count(id) == 1, id + " is yours")
		await click("relic_" + id)
		check(id not in player.relics, id + " is gone")
	await click("bench_none")  # the save had a coat
	for id: String in Progress.UPGRADES:
		for level in range(1, Progress.UPGRADES[id].levels + 1) + [0]:
			await click("bench_" + id)
			check(world().progress.level(id) == level, "%s at level %d" % [id, level])
	await click("growths_all")
	await click("relics_all")
	await click("bench_all")
	check(player.growths() == 3 * Content.places() and player.relics.size() == Content.RELICS.size() and world().threat == 2, "one of all in each place, every relic, and the vermin grow too")
	await click("health_full")
	await picture("all")
	await key(KEY_QUOTELEFT)
	await wait(0.5)
	await picture("all_on_him")
	await key(KEY_QUOTELEFT)
	await click("relics_none")
	check(player.relics.is_empty() and player.synergies == player.pairs(player.grown(), player.Pairs.halves(player, [])), "a pair ends with its half")
	check(player.hp <= player.max_hp(), "no more health than fits")
	await click("growths_none")
	check(player.synergies.is_empty() and world().threat == 0, "nothing left")
	await click("bench_none")
	for id: String in Tools.TOOLS:
		var place: String = Tools.TOOLS[id].place
		if id not in [player.held.id, player.worn.id]:
			await click("tool_" + id)
		check(id in [player.held.id, player.worn.id] and world().progress.carries(place) == id, "he carries " + id)
		for step in range(1, Tools.TOOLS[id].steps.size() + 1) + [0]:
			await click("tool_" + id)
			var tool: Dictionary = player.held if place == "hand" else player.worn
			check(world().progress.steps(id) == step and tool.can.size() == step, "%s with %d steps" % [id, step])
	await click("tool_rake")
	await click("tool_rake")
	await click("tool_rake", MOUSE_BUTTON_RIGHT)
	check(player.held.id == "rake" and player.held.can.is_empty(), "the right button takes a step away again")
	await picture("tools")
	await key(KEY_QUOTELEFT)
	await wait(0.3)
	await picture("tools_on_him")
	await key(KEY_QUOTELEFT)
	await click("tool_shovel")
	await click("tool_sprayer")
	await key(KEY_QUOTELEFT)


func _all_worlds() -> void:
	for i in 4:
		await key(KEY_QUOTELEFT)
		await click("world_%d" % (i + 1))
		await until(func(): return world().strata == Content.STRATA[i] and not paused, 12.0)
		await wait(0.4)
		var name: String = Content.STRATA[i].boss
		check(world().strata == Content.STRATA[i] and world().boss.kind == name and world().descended == i, "world %d, as after a fall" % (i + 1))
		await key(KEY_QUOTELEFT)
		if not menu.invincible:
			await click("invincible")
		check(menu.buttons.boss_half.disabled and menu.buttons.boss_dead.disabled, name + " cannot be hurt before the fight")
		var had: int = world().seals
		await click("seal")
		check(world().seals == had + 1, "a seal")
		await click("clear")
		check(world().enemies.all(func(enemy): return enemy == world().boss or enemy.seal), "only the big ones are left")
		await click("boss")
		await key(KEY_QUOTELEFT)
		await wait(0.3)
		var court: Dictionary = world().level.places[1]
		var stood: Vector2 = world().player.position
		check(court.state == "open" and not world().boss.awake and stood.distance_to(court.pos) < 1100.0 and not world().level.blocked(stood, 16.0), "in front of an open gate")
		await picture("gate_%d" % (i + 1))
		for step in 600:
			if world().boss.awake:
				break
			Bot.push("", world().player.position.direction_to(court.pos))
			await process_frame
		Bot.release_all()
		check(world().boss.awake, name + " wakes once you walk in")
		await wait(2.5)
		await key(KEY_QUOTELEFT)
		await click("boss_half")
		await key(KEY_QUOTELEFT)
		await until(func(): return world().boss.broken, 12.0)
		check(world().boss.broken, name + " goes on to the second half")
		await wait(0.6)
		await picture("half_%d" % (i + 1))
		await key(KEY_QUOTELEFT)
		await click("boss_dead")
		check(world().descent > 0.0 if i < 3 else world().farewell > 0.0, name + " is beaten")
		await key(KEY_QUOTELEFT)
		await wait(0.4)
	await until(func(): return world().farewell <= 0.0, 10.0)
	await wait(1.5)
	check(world().over == "won" and world().get_node("HudLayer/Hud").screen != null, "the winning screen comes")
	await key(KEY_QUOTELEFT)
	check(menu.buttons.tank_full.disabled and not menu.buttons.world_1.disabled, "nothing to change once it is over, but you may go on elsewhere")
	await key(KEY_QUOTELEFT)
	world().start()
	world().get_node("HudLayer/Hud")._new_grave()
	await wait(0.4)
	await key(KEY_QUOTELEFT)
	var from: int = Content.STRATA.find(world().strata)
	check(from == 3 and menu.buttons.next.disabled, "nothing lies below the last world")
	await click("world_1")
	await until(func(): return world().strata == Content.STRATA[0] and not paused, 12.0)
	await wait(0.3)
	await key(KEY_QUOTELEFT)
	await click("next")
	await until(func(): return world().strata == Content.STRATA[1] and not paused, 12.0)
	check(world().strata == Content.STRATA[1] and world().player.immortal, "the next world down, and still invincible")


func _back_to_the_title() -> void:
	await wait(0.3)
	world().get_node("HudLayer/Hud")._to_title(true)
	await wait(0.6)
	check(current_scene is Title and current_scene.waiting != null and menu.testing, "a test grave that waits stays one")
	await key(KEY_QUOTELEFT)
	check(menu.buttons.world_1.disabled, "it is not thrown away by accident")
	await key(KEY_QUOTELEFT)
	current_scene._go()
	await until(func(): return current_scene is World, 5.0)
	await wait(0.3)
	world().get_node("HudLayer/Hud")._to_title(false)
	await wait(0.6)
	var progress = current_scene.progress
	check(not menu.testing and not menu.invincible and not menu._mark.visible, "the test is over at the title")
	check(progress.path == Progress.FILE and progress.seeds == 7 and progress.runs == 4 and progress.keys.is_empty() and progress.bought == {"coat": 1}, "your own shelves are back")
	check(Ledger.path == Ledger.FILE and Ledger.count("deaths") == 3 and Ledger.count("wins") == 0 and Ledger.count("slain_turnip") == 11 and Ledger.fresh.is_empty(), "and your own ledger")
	_files_hold(7, 3)


func _in_the_middle_of_a_real_grave() -> void:
	current_scene._go()
	await until(func(): return current_scene is World, 12.0)
	await wait(0.4)
	check(world().progress.path == Progress.FILE and not menu.testing, "a real grave is a real grave")
	world().earn_seeds("hollow")
	await key(KEY_QUOTELEFT)
	await key(KEY_QUOTELEFT)
	check(not menu.testing, "looking changes nothing here either")
	await key(KEY_QUOTELEFT)
	await click("tank_full")
	await key(KEY_QUOTELEFT)
	world().earn_seeds("boss")
	world().player.hurt(5000.0, null, "geyser")
	await wait(3.0)
	check(world().over == "lost", "without the switch you can die")
	await key(KEY_QUOTELEFT)
	await click("world_2")
	await until(func(): return world().strata == Content.STRATA[1] and not paused, 12.0)
	await wait(0.3)
	check(world().over == "" and world().player.hp > 0.0 and world().get_node("HudLayer/Hud").screen == null, "and get up again in another world")
	world().get_node("HudLayer/Hud")._to_title(false)
	await wait(0.6)
	check(current_scene.progress.seeds == 10, "what you had found before the first switch is yours, nothing after it")
	_files_hold(10, 3)


func _files_hold(seeds: int, deaths: int) -> void:
	var shelf: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Progress.FILE))
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Ledger.FILE))
	check(shelf.seeds == seeds and shelf["keys"].is_empty() and shelf.strata == 0 and shelf.bought == {"coat": 1.0}, "the save file holds %d seeds and no key" % seeds)
	check(book.counts.get("deaths") == deaths and book.counts.get("wins", 0) == 0, "the ledger file knows nothing of it")
	check(not FileAccess.file_exists(Progress.HARDCORE_FILE), "and hardcore was never touched")


# ---------------------------------------------------------------- helpers

func world() -> Node2D:
	return current_scene


func _write(file: String, what: Dictionary) -> void:
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(what))


func check(ok: bool, what: String) -> void:
	passed += int(ok)
	failures += int(not ok)
	if not ok:
		print("FAIL  " + what)


func wait(time: float) -> void:
	for i in maxi(roundi(time * 60.0), 1):
		await process_frame


func until(what: Callable, most: float) -> void:
	for i in roundi(most * 60.0):
		if what.call():
			return
		await process_frame


func key(code: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = down
		Input.parse_input_event(event)
		await wait(0.05)


func click(id: String, which := MOUSE_BUTTON_LEFT) -> void:
	var button: Button = menu.buttons[id]
	if button.disabled or not button.is_visible_in_tree():
		check(false, id + " can be pressed")
	var at: Vector2 = root.get_final_transform() * button.get_global_rect().get_center()
	var move := InputEventMouseMotion.new()
	move.position = at
	Input.parse_input_event(move)
	await process_frame
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = which
		event.position = at
		event.pressed = down
		Input.parse_input_event(event)
		await process_frame
	await process_frame


func picture(title: String) -> void:
	if folder != "":
		await wait(0.05)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/dev_%s.png" % [folder, title])
