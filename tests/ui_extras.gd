extends "res://tests/ui_shots.gd"
## The ledger, the wardrobe, the four difficulties, the credits and the treat tag, with real key, mouse and pad events; and
## what a hardcore death takes, with a full normal save lying next to it. Runs like ui_shots.gd:
##   godot --path . --fixed-fps 60 --disable-vsync -s tests/ui_extras.gd [-- <picture folder> [parts, such as timelapse]]

const Progress := preload("res://progress.gd")
const Opening := preload("res://ui/studio/opening.gd")
const Fights := preload("res://fights.gd")
const Difficulty := preload("res://ui/difficulty.gd")
const SeedCard := preload("res://ui/seed_card.gd")
const Seeds := preload("res://seeds.gd")
const Writing := preload("res://ui/writing.gd")
const Letters := preload("res://ui/letters.gd")
const LedgerBook := preload("res://ui/ledger_book.gd")
const Wardrobe := preload("res://ui/wardrobe.gd")
const Credits := preload("res://ui/credits.gd")
const Timelapse := preload("res://ui/timelapse.gd")
const Sprouting := preload("res://ui/sprouting.gd")
const Belt := preload("res://ui/belt.gd")
const Trade := preload("res://ui/trade.gd")
const GrowthCard := preload("res://ui/growth_card.gd")
const HowTo := preload("res://ui/how_to.gd")
const Keys := preload("res://keys.gd")
const Outfit := preload("res://ui/outfit.gd")
const Model := preload("res://world3d/model.gd")
const Pages := preload("res://pages.gd")
const Greenhouse := preload("res://ui/greenhouse.gd")
const Shed := preload("res://ui/shed.gd")
const Tools := preload("res://tools.gd")
const Extras := preload("res://ui/extras.gd")
const Sound := preload("res://sound.gd")
const Portraits := preload("res://portraits.gd")

var MY_NORMAL := "user://test_extras_normal_%d.json" % OS.get_process_id()  # several of us test at once
var MY_HARDCORE := "user://test_extras_hardcore_%d.json" % OS.get_process_id()  # several of us test at once
var MY_LEDGER := "user://test_extras_ledger_%d.json" % OS.get_process_id()  # several of us test at once
const REAL_FILES := ["user://grim_and_garden.json", "user://grim_and_garden_hardcore.json", "user://grim_and_garden_ledger.json"]
const FULL_SAVE := {"shelves": 2, "seeds": 50, "runs": 12, "strata": 1, "keys": ["duke"], "bought": {"coat": 2, "blade": 1, "keepsake": 1}}
const HARDCORE_SAVE := {"shelves": 2, "seeds": 20, "runs": 3, "strata": 1, "keys": ["duke"], "bought": {"coat": 2}}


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
	Ledger.name_him("")  # or the title would ask first
	_counts()
	for part: String in (words.slice(1) if words.size() > 1 else ["title", "opening", "greenhouse", "daily_title", "gramophone", "ledger", "below", "fights", "grown", "own_dig", "wardrobe", "bench", "bench_wall", "tanks", "shed", "shed_after", "tools", "difficulty", "enter_seed", "wares_below", "hardcore_saves", "dressed", "tag", "credits", "torn_page", "timelapse", "how_to", "settings", "wipe", "habits", "presets", "won", "worn", "suits", "buried", "words", "daily", "hints", "quitters", "limits", "picker", "rescue", "portraits", "letters", "trade"]):
		await call("_" + part)
	for path: String in [MY_NORMAL, MY_HARDCORE, MY_LEDGER]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	check(REAL_FILES.map(read) == real, "the real files were not touched")
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d EXTRA UI CHECKS PASSED" % passed)
	quit(1 if failures else 0)


## Every tool is used once with real drawing, the scythe also all the way round: what cannot be drawn is counted as an error.
func _tools() -> void:
	var world := Bot.open(self)
	world.start(9, true)
	await wait(0.2)
	var player = world.player
	Bot.push("aim_", Vector2.RIGHT)
	for pair: Array in [["shovel", "sprayer"], ["rake", "wheezer"], ["scythe", "sprayer"], ["trowel", "sprayer"]]:
		player.equip(pair[0], pair[1])
		world.view.dress()
		player.let_go()
		for turn in 2:
			if turn == 1:
				Input.action_press("play_dead")
				await wait(1.9)
				Input.action_release("play_dead")
				await wait(0.45)
			var ready: bool = player.risen_left > 0.0
			var foe = world.spawn("grub", player.position + Vector2.RIGHT * 60.0)
			foe.recover_left = 1000.0
			var before: float = foe.hp
			Input.action_press("shovel")
			await wait(0.1)
			Input.action_release("shovel")
			await wait(0.3)
			check(foe.hp < before, "the %s hits%s" % [pair[0], " after playing dead" if turn == 1 else ""])
			check(ready == (turn == 1 and pair[0] == "scythe") and player.swung.round == ready, "only the scythe goes all the way round, and only after a while of playing dead: %s" % pair[0])
			world.enemies.erase(foe)
			foe.queue_free()
			player.pack.rotten = 60.0
			Input.action_press("spray")
			await wait(0.4)
			Input.action_release("spray")
			await wait(0.3)
			player.pack.rotten = 0.0  # or he composts it, and a growth on offer stops everything
	Bot.release_all()
	world.queue_free()
	await wait(0.1)


## Gerald walks in on the last fight: one picture from each part of it, standing and lying dead.
func _rescue() -> void:
	var world := Bot.open(self)
	for lying in [false, true]:
		world.progress.keys.assign(Ledger.BOSSES)
		world.progress.strata = 3
		world.start(301)
		world.seals = 3
		await wait(0.1)
		var player = world.player
		player.position = world.level.places[1].pos + Vector2(120, 200)
		await wait(0.5)
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.free()
		world.boss.position = world.level.places[1].pos
		world.boss._switch("inhale" if lying else "rest", 2.0)
		if lying:
			player.grace_left = 5.0
			Input.action_press("play_dead")
			await wait(0.8)
		player.hp = player.max_hp() * 0.6
		var seen := {}
		for i in 700:
			await process_frame
			var part := "%s_%d" % [world.rescue.stage, int(world.rescue.clock / 0.7)]
			if world.rescue.stage in ["", "done"] or seen.has(part) or (lying and not part.ends_with("_0")):
				continue
			seen[part] = true
			await wait(0.3)
			await picture("rescue_%s%s" % [part, "_lying" if lying else ""])
		Input.action_release("play_dead")
		check(world.rescue.stage == "done" and seen.size() >= 6, "Gerald was here %s" % [seen.keys()])
	world.free()


## The missing pictures: what is left on the wall, what lies on the way, who looks there, and the thing itself.
func _portraits() -> void:
	Ledger._counts = {}
	var world := Bot.open(self)
	for strata in 4:
		world.progress.keys.assign(Ledger.BOSSES)
		world.progress.strata = strata
		world.start(41)
		await wait(0.2)
		world.camera.position_smoothing_enabled = false
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.free()
		var player = world.player
		var portrait: Dictionary = world.level.portrait
		var out: Vector2 = portrait.pos.direction_to(world.level.middle(portrait.door))
		player.position = world.gerald.pos + Vector2(-90, 110)
		world.gerald.clock = world.gerald.GLANCE_EVERY - 1.0
		await wait(0.5)
		check(world.gerald.glances(), "Gerald glances")
		await picture("portrait_%d_gerald" % strata)
		for clue: Dictionary in portrait.clues:
			player.position = world.level.slide(clue.pos, Vector2(-50, 50), 12.0)
			await wait(0.5)
			await picture("portrait_%d_%s" % [strata, clue.kind])
		player.position = world.level.slide(world.level.middle(portrait.door) + out * 130.0, Vector2(50, 50), 12.0)
		await wait(0.5)
		await picture("portrait_%d_wall" % strata)
		world.break_wall(portrait.door)
		await wait(1.2)
		await picture("portrait_%d_open" % strata)
		player.position = portrait.pos + out * 60.0
		await wait(0.8)
		await picture("portrait_%d_near" % strata)
		player.position = portrait.pos
		await wait(1.2)
		await picture("portrait_%d_found" % strata)
		check(Ledger.has(Portraits.PICTURES[Ledger.BOSSES[strata]].treat), "found in strata %d" % (strata + 1))
	world.free()
	Ledger.wearing = {"coat": "gardener_smock"}
	var screen: Control = await show_alone(Wardrobe.new())
	await wait(1.0)
	await picture("portrait_wardrobe")
	screen.queue_free()
	Ledger.open("")
	screen = await show_alone(Wardrobe.new())
	for peg in screen.rows.coat:
		if peg.treat == "groom_tails":
			await click(middle(peg))
	await wait(0.4)
	await picture("portrait_wardrobe_hint")
	screen.queue_free()
	Ledger.open(MY_LEDGER)
	Ledger._counts = {}
	Ledger.wearing = {}
	_counts()


## What sits there already, leaving all three, and a seventh relic: by keyboard, mouse and controller.
func _limits() -> void:
	var world := Bot.open(self)
	await wait(0.2)
	world.start(5)
	var hud: Control = world.get_node("HudLayer/Hud")
	var player = world.player
	for enemy in world.enemies:
		enemy.position = Vector2(-9000, -9000)
	for id in ["thorns", "thorns", "thorns", "spore_burst", "spore_burst"]:
		player.grow(id)
	for how: String in ["mouse", "keys", "pad"]:
		player.choices.assign(["pumpkin", "festering", "comfy_rot"])
		await wait(1.2)
		if how == "mouse":
			hud.screen.cards[2].grab_focus()
			await wait(0.3)
			await picture("picker_instead")
			await click(middle(hud.screen.leave))
		elif how == "keys":
			await key(KEY_ESCAPE)
			check(hud.screen is Sprouting and hud.screen.picked == -1 and focus() == hud.screen.leave, "Escape only points at leaving them")
			await key(KEY_ENTER)
		else:
			await pad(JOY_BUTTON_DPAD_DOWN)
			check(focus() == hud.screen.leave, "down leads to leaving them")
			await pad(JOY_BUTTON_A)
		await wait(1.0)
		check(hud.screen == null and not paused and player.choices.is_empty() and player.growths() == 5, how + ": he can leave all three")

	# --- what sits there already goes only after a question, and what has asked it does not answer it
	var as_it_was := func() -> Array: return [player.mutations.duplicate(), player.tiers.duplicate(), player.synergies.duplicate(), player.choices.duplicate(), player.offers, world.rng.state, player.hp, player.max_hp()]
	player.choices.assign(["pumpkin", "festering", "spore_burst"])
	await wait(1.2)
	var before: Array = as_it_was.call()
	for id: String in Content.MUTATIONS:
		for tier in [1, 2, 3]:
			var text := Content.does(id, tier)
			text = text.left(1).to_upper() + text.substr(1) + "."
			var of: int = GrowthCard.small(text, GrowthCard.ROOM)
			check(Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, 200.0, of).y <= GrowthCard.ROOM and of >= 15, "%s, tier %d: fits above the red board, in %d" % [id, tier, of])
	check(hud.screen.cards.map(func(card): return card.old) == ["thorns", "", ""], "only what would take a place says so")
	for how: String in ["double click", "double Enter", "held Enter", "double number", "double pad", "held pad", "click"]:
		hud.screen.cards[0].grab_focus()
		await wait(0.3)
		match how:
			"double click", "click":
				await click(middle(hud.screen.cards[0]))
				if how == "double click":
					for i in 4:
						await click(middle(hud.screen.cards[0]))
			"double Enter":
				for i in 5:
					await key(KEY_ENTER)
			"double number":
				for i in 5:
					await key(KEY_1)
			"double pad":
				for i in 5:
					await pad(JOY_BUTTON_A)
			"held Enter", "held pad":
				var held: InputEvent = InputEventKey.new() if how == "held Enter" else InputEventJoypadButton.new()
				if held is InputEventKey:
					held.physical_keycode = KEY_ENTER
					held.keycode = KEY_ENTER
				else:
					held.button_index = JOY_BUTTON_A
				held.pressed = true
				Input.parse_input_event(held)
				await wait(0.1)
				if hud.screen.question == null:  # a button answers when it is let go
					held = held.duplicate()
					held.pressed = false
					Input.parse_input_event(held)
					await wait(0.05)
					held = held.duplicate()
					held.pressed = true
					Input.parse_input_event(held)
				await wait(0.8)
				check(hud.screen.question != null and not hud.screen.question.is_ready(), how + ": as long as it is down the question waits")
				held = held.duplicate()
				held.pressed = false
				Input.parse_input_event(held)
				await wait(0.1)
		check(hud.screen.question != null and hud.screen.picked == -1 and as_it_was.call() == before, how + ": asks, and has answered nothing")
		if hud.screen.question == null:
			continue
		check(focus() == hud.screen.question.keep and not hud.screen.cards[0].visible, how + ": points at keeping it")
		await wait(0.6)
		match how:
			"double click": await click(middle(hud.screen.question.keep))
			"double Enter", "held Enter": await key(KEY_ENTER)
			"double number": await key(KEY_ESCAPE)
			"double pad": await pad(JOY_BUTTON_A)
			"held pad": await pad(JOY_BUTTON_B)
			"click":
				await picture("replacing")
				await key(KEY_ESCAPE)
		await wait(0.3)
		check(hud.screen is Sprouting and hud.screen.question == null and hud.screen.cards[0].visible and as_it_was.call() == before, how + ": keeping it changes nothing, and the three cards are back")
	for how: String in ["mouse", "keys", "pad"]:
		if how != "mouse":
			player.choices.assign([{"keys": "thorns", "pad": "pumpkin"}[how], "festering", "roots"])
			await wait(1.2)
		var id: String = hud.screen.cards[0].id
		hud.screen.cards[0].grab_focus()
		await wait(0.2)
		await key(KEY_1)
		await wait(0.6)
		match how:
			"mouse": await click(middle(hud.screen.question.replace))
			"keys":
				await key(KEY_RIGHT)
				await key(KEY_ENTER)
			"pad":
				await pad(JOY_BUTTON_DPAD_RIGHT)
				await pad(JOY_BUTTON_A)
		await wait(1.0)
		check(hud.screen == null and not paused and player.tier(id) == 3 and player.growths() == 5 and player.choices.is_empty(), how + ": replaced, at the tier the old one had")
	check(player.tier("pumpkin") == 3 and not player.grew("thorns") and player.synergies == ["fungal_cap"], "the pumpkin sits where the thorns were, and has woken something")
	await picture("instead_grown")

	for id in ["truffle", "nail", "pack", "gourd", "dandelion", "tooth"]:
		player.take_relic(id)
	for how: String in ["Escape", "mouse", "keys", "pad"]:
		var wanted: String = {"Escape": "hourglass", "mouse": "hourglass", "keys": "locket", "pad": "salts"}[how]
		if how != "mouse":
			world.things.append({"kind": "relic", "id": wanted, "pos": player.position + Vector2(20, 0), "group": 999, "cursed": wanted == "hourglass", "place": -1})
		await wait(0.2)
		await key(KEY_F)
		await wait(0.1)
		check(hud.screen is Belt and paused and hud.screen.slips.size() == 6 and focus() == hud.screen.leave, how + ": a full belt asks which one goes back")
		if not hud.screen is Belt:
			continue
		await key(KEY_1)
		check(hud.screen is Belt and wanted not in player.relics, how + ": a finger that was on a button answers nothing")
		hud.screen.leave.grab_focus()
		await wait(0.6)
		var held: Array = player.relics.duplicate()
		var gone := ""
		match how:
			"Escape":
				await picture("belt")
				await key(KEY_ESCAPE)
			"mouse":
				gone = held[1]
				await click(middle(hud.screen.slips[1]))
			"keys":
				gone = held[2]
				await key(KEY_3)
			"pad":
				await pad(JOY_BUTTON_DPAD_UP)
				check(focus() in hud.screen.slips, "up leads from the button to the relics")
				gone = focus().id
				await pad(JOY_BUTTON_A)
		await wait(0.2)
		check(hud.screen == null and not paused and world.asking.is_empty(), how + ": and the world goes on")
		if gone == "":
			check(player.relics == held and world.things.any(func(thing): return thing.get("id") == wanted), "it stays where it lies")
		else:
			check(player.relics.size() == 6 and wanted in player.relics and gone not in player.relics and not world.things.any(func(thing): return thing.get("group") == 999), how + ": the one he pointed at goes back")
	world.things.append({"kind": "relic", "id": "wick", "pos": player.position + Vector2(20, 0), "group": 999, "cursed": false, "place": -1})
	await wait(0.2)
	await key(KEY_F)
	await wait(0.1)
	world.start(6)
	await wait(0.2)
	check(hud.screen == null and not paused and world.asking.is_empty(), "a new grave asks nothing")
	world.free()


## The trade at the end of a dungeon: one growth, one ware, or nothing at all.
func _trade() -> void:
	var world := Bot.open(self)
	world.start(5)
	await wait(0.3)
	var hud: Control = world.get_node("HudLayer/Hud")
	var growths := [{"id": "lullaby", "tier": 3, "ends": []}, {"id": "mold", "tier": 1, "used": true, "ends": []}, {"id": "thorns", "tier": 2, "ends": ["The Haunting"]}]
	var wares := ["blade", "boots", "flask"].map(func(id): return {"id": id, "name": world.progress.UPGRADES[id].name, "up": "2 levels up", "text": "more of it"})
	for how: String in ["Escape", "mouse", "keys", "pad"]:
		world.trading = {"growths": growths, "wares": wares}
		await wait(0.1)
		check(hud.screen is Trade and paused and focus() == hud.screen.keep, how + ": the trade opens, and nothing is agreed yet")
		if not hud.screen is Trade:
			continue
		var said := []
		hud.screen.chose.connect(func(growth, ware): said.append([growth, ware]))
		await key(KEY_ESCAPE)
		check(hud.screen is Trade, how + ": a finger that was on a button answers nothing")
		await wait(0.6)
		var screen = hud.screen
		var wanted := ["thorns", "boots"]
		match how:
			"Escape":
				wanted = ["", ""]
				await key(KEY_ESCAPE)
			"mouse":
				await click(middle(screen.shake))
				check(hud.screen is Trade and said.is_empty(), "no hand is shaken over nothing")
				await click(middle(screen.gives[1]))
				check(not screen.gives[1].chosen, "nobody takes a mold that is used up")
				await click(middle(screen.gives[0]))
				await click(middle(screen.gives[2]))
				await click(middle(screen.gets[1]))
				check([screen.gives[0].chosen, screen.gives[2].chosen, screen.gets[1].chosen] == [false, true, true], "one growth and one ware lie on the table")
				await picture("trade")
				await click(middle(screen.shake))
			"keys", "pad":
				var press: Callable = func(way: Key, button: JoyButton):
					if how == "keys":
						await key(way)
					else:
						await pad(button)
				await press.call(KEY_UP, JOY_BUTTON_DPAD_UP)
				check(focus() in screen.gives, how + ": up leads from the button to the growths")
				screen.gives[2].grab_focus()
				await press.call(KEY_ENTER, JOY_BUTTON_A)
				check(focus() == screen.gets[0], how + ": and then on to the wares")
				await press.call(KEY_DOWN, JOY_BUTTON_DPAD_DOWN)
				await press.call(KEY_ENTER, JOY_BUTTON_A)
				check(focus() == screen.shake, how + ": and then to the hand")
				await press.call(KEY_ENTER, JOY_BUTTON_A)
		await wait(0.2)
		check(said == [wanted] and hud.screen == null and not paused and world.trading.is_empty(), how + ": that was his answer, and the world goes on %s" % [said])
	world.trading = {"growths": growths, "wares": wares}
	await wait(0.1)
	world.start(6)
	await wait(0.2)
	check(hud.screen == null and not paused and world.trading.is_empty(), "a new grave has nothing to trade")
	world.free()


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
		screen.cards[wanted].old = ""  # that question has its own test, see _limits()
		var tier: int = player.next_tier(id)  # it may sit in the place of another
		var more: int = before + int(player.in_place_of(id) == "")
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
		check(hud.screen == null and not paused and player.tier(id) == tier and player.growths() == more and player.choices.is_empty(), how + ": it grows, once, and the world goes on")
		check(shows.call(true), how + ": and the display is back")
		Input.action_release("play_dead")
		await wait(0.5)
	world.player.choices.assign(["thorns", "paws", "sap"])
	await wait(0.2)
	check(hud.screen is Sprouting, "offered again")
	root.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)  # the way Windows says it: through the whole tree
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
		["beat_duke", 6], ["best_duke", 412], ["shovel_duke", 1], ["shovel_bosses", 1], ["beat_widow", 1], ["best_widow", 655], ["gerald", 4], ["gerald_hit", 2], ["evening", 1]]:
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
	check(title.menu.get_children().map(func(plank): return str(planks.find_key(plank))) == ["dig", "greenhouse", "settings", "extras", "quit", "daily", "news", "report"], "and has eight things to press, no more")
	var boxes: Array = planks.values().map(func(plank): return plank.get_global_rect())
	check(boxes.all(func(box): return Rect2(0, 0, 1280, 720).encloses(box) and boxes.all(func(other): return box == other or not box.intersects(other))), "none of them over another or off the screen")
	for step: Array in [[KEY_S, "greenhouse"], [KEY_S, "settings"], [KEY_D, "extras"], [KEY_D, "quit"], [KEY_D, "report"], [KEY_W, "news"], [KEY_S, "report"], [KEY_S, "dig"], [KEY_W, "quit"], [KEY_A, "extras"], [KEY_A, "settings"], [KEY_A, "daily"], [KEY_D, "dig"]]:
		await key(step[0])
		check(focus() == planks[step[1]], "%s leads to the %s" % [OS.get_keycode_string(step[0]), step[1]])
	# the card with everything about the game
	await click(middle(planks.extras))
	var extras: Control = title.get_children().filter(func(child): return child is Extras)[0]
	check(focus() == extras.planks.how_to, "Extras opens a card")
	await wait(0.4)
	await picture("x_extras")
	Sound.off = false  # nobody hears it: the checks run without a sound card
	Sound.music("title")
	for what: String in ["how_to", "timelapse", "credits"]:
		await click(middle(extras.planks[what]))
		var opened: Control = extras.get_child(-1)
		check(opened.get_script() == {"how_to": HowTo, "timelapse": Timelapse, "credits": Credits}[what] and not extras.planks.back.is_visible_in_tree(), "a click opens the " + what)
		await wait(0.2)
		await key(KEY_ESCAPE)
		check(is_instance_valid(extras) and focus() == extras.planks[what] and Sound._tracks.music == "music_title", "and Escape goes back to the card, on the %s" % what)
	Sound.off = true
	for i in 12:
		await key([KEY_S, KEY_A, KEY_D, KEY_W, KEY_TAB][randi() % 5])
		check(focus() in extras.planks.values(), "no key leads below the card")
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(not is_instance_valid(extras) and focus() == planks.extras, "B puts it away")
	title.queue_free()
	await wait(0.1)


## The name of the studio: the anvil comes down with its sound, and whoever presses something is only rid of the opening.
func _opening() -> void:
	check(absf(Opening.WAITS + Opening.FALLS - 0.771) < 0.02, "the anvil lands when studio_anvil_1.ogg has its blow, at 0.771 s")
	var title := _open_title(new_progress())
	await wait(0.2)
	check(title.get_children().all(func(one): return one.get_script() != Opening), "only the game itself has the opening, no test")
	var opened: CanvasLayer = load("res://ui/studio/opening.tscn").instantiate()
	var overs := [0]
	opened.over.connect(func(): overs[0] += 1)
	root.add_child(opened)
	await wait(1.1)
	check(opened.words.modulate.a == 1.0 and absf(opened.anvil.position.y - 2.0) < 0.1 and overs[0] == 0, "the name is there and the anvil is down (%.2f, %.1f)" % [opened.words.modulate.a, opened.anvil.position.y])
	await picture("x_opening")
	var there := title.get_child_count()
	await key(KEY_ENTER)
	check(overs[0] == 1 and title.get_child_count() == there, "a key ends it, and the title behind it does not hear of it")
	await wait(1.0)
	check(not is_instance_valid(opened) and overs[0] == 1, "and it is gone")
	title.queue_free()
	await wait(0.1)


## The room behind the title: what stands in it opens, everything leads back into it, and it tells the truth.
func _greenhouse() -> void:
	var title := _open_title(new_progress())
	title.progress.keys.assign(["duke", "widow"])
	await wait(0.8)
	await key(KEY_S)
	await key(KEY_ENTER)
	var room: Greenhouse = title.screen
	check(room != null and focus() == room.things.bench and not title.menu.visible, "the greenhouse opens on the potting bench")
	var row := ["bench", "shed", "wardrobe", "ledger", "gramophone"]
	check(room.things.keys().map(str) == row and range(4).all(func(i): return room.things[row[i]].get_global_rect().end.x <= room.things[row[i + 1]].global_position.x), "five things from left to right, none over another")
	for i in 5:
		await wait(0.35)
		check(focus() == room.things[row[i]] and room.things[row[i]].lit == 1.0, "the %s stands in its own light" % row[i])
		await picture("x_room_" + row[i])
		if i % 2 == 0:
			await key(KEY_D)
		else:
			await pad(JOY_BUTTON_DPAD_RIGHT)
	check(focus() == room.things.gramophone, "right of the gramophone is nothing")
	await key(KEY_S)
	check(focus() == room.things.gramophone, "nor below it")
	await key(KEY_W)
	check(focus() == room.back, "above is the way back")
	await wait(0.3)
	await picture("x_room_back")
	await key(KEY_S)
	check(focus() == room.things.bench, "and below that the bench")
	for i in 60:
		await key([KEY_A, KEY_D, KEY_S, KEY_W, KEY_TAB][randi() % 5])
		if not (focus() in room.things.values() or focus() == room.back):
			check(false, "the arrows stay in the room")
			break
	for what: String in ["bench", "shed", "wardrobe", "ledger"]:
		for how: String in ["mouse", "pad"]:
			if how == "mouse":
				await click(room.things[what].global_position + Vector2(room.things[what].size.x / 2.0, 60))  # on the thing, not on its label
			else:
				room.things[what].grab_focus()
				await pad(JOY_BUTTON_A)
			var opened: Control = room.get_child(-1)
			check(opened.get_script() == {"bench": Bench, "shed": Shed, "wardrobe": Wardrobe, "ledger": LedgerBook}[what] and not room.things.bench.is_visible_in_tree(), "the %s opens the %s" % [how, what])
			await wait(0.2)
			await key(KEY_ESCAPE)
			check(title.screen == room and focus() == room.things[what] and room.back.is_visible_in_tree(), "and Escape leads back to it, not to the title")
			await wait(0.1)
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(title.screen == null and focus() == title.planks.greenhouse and title.menu.visible, "B leads back to the title")
	var kept := [weakref(load("res://ui/pictures/x_room_back.png")), weakref(load("res://ui/pictures/x_room_bench.png"))]
	await wait(0.1)
	check(kept.all(func(picture): return picture.get_ref() == null) and not Ink._pictures.keys().any(func(id): return id.begins_with("x_room")), "and the room is let go of")
	# nobody home yet, and everything there is
	for full in [false, true]:
		title.progress.keys.assign(["duke", "widow", "morell", "count"] if full else [])
		title.progress.seeds = 1284 if full else 0
		Ledger.fresh.assign([] if not full else ["halo", "duke_crown", "bee_bonnet"])
		await click(middle(title.planks.greenhouse))
		await wait(0.5)
		await picture("x_room_full" if full else "x_room_empty")
		await click(middle(title.screen.back))
		await wait(0.1)
		check(title.screen == null and focus() == title.planks.greenhouse, "Back leads back")
	title.queue_free()
	await wait(0.1)
	Ledger.fresh.assign(["halo", "duke_crown"])
	# a run that waits: everything can be looked at, nothing bought, and the way back into it is on the title
	var world := await dig_in("medium")
	await _to_the_title(world)
	title = current_scene
	await click(middle(title.planks.greenhouse))
	await click(middle(title.screen.things.bench))
	var bench: Bench = title.screen.get_child(-1)
	check(bench.waiting and bench.digger == null and focus() == bench.wares[0], "the bench knows that a run is waiting, and has no way down either")
	await wait(0.3)
	await picture("x_bench_waiting")
	await key(KEY_ESCAPE)
	await key(KEY_ESCAPE)
	title.planks.dig.grab_focus()
	await key(KEY_ENTER)
	await wait(0.8)
	check(current_scene == world, "the title leads back into it")
	world.free()
	paused = false


func show_alone(screen: Control) -> Control:
	root.add_child(screen)
	await wait(0.5)
	return screen


## The leaf on the title: asks, starts today's, stays shut until midnight, and leaves the shelves alone.
func _daily_title() -> void:
	const Daily := preload("res://daily.gd")
	const DailyCard := preload("res://ui/daily_card.gd")
	# afterwards the title looks for its shelves where the game keeps them: only ever in the folder of this run
	if not "/tools/ad/" in OS.get_user_data_dir().replace("\\", "/"):
		check(false, "this part needs a save folder of its own")
		return
	Ledger.daily = {}
	var ours := not FileAccess.file_exists(REAL_FILES[0])
	if ours:
		write(REAL_FILES[0], FULL_SAVE)
	var shelf := read(REAL_FILES[0])
	var title := _open_title(new_progress())
	var before := [read(MY_NORMAL), read(MY_HARDCORE)]
	await wait(1.4)
	await picture("d_title_open")
	var leaf: Control = title.planks.daily
	await key(KEY_S)
	await key(KEY_A)
	check(focus() == leaf, "left of the greenhouse hangs today's leaf")
	await pad(JOY_BUTTON_DPAD_RIGHT)
	check(focus() == title.planks.dig, "and right leads back")
	await click(middle(leaf))
	var card: Control = focus().get_parent()
	check(card.get_script() == DailyCard and focus() == card.no, "a click asks first, with the hand on Not yet")
	await wait(0.3)
	await picture("d_card")
	await key(KEY_ENTER)
	await wait(0.1)
	check(Daily.is_open() and focus() == leaf and not is_instance_valid(card), "Not yet costs nothing")
	await pad(JOY_BUTTON_A)
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(Daily.is_open() and focus() == leaf, "nor does B")
	await key(KEY_ENTER)
	card = focus().get_parent()
	await key(KEY_A)
	check(focus() == card.yes, "Dig is one step away")
	await key(KEY_ENTER)
	await until(func(): return current_scene is Node2D, 20.0)
	var world: Node2D = current_scene
	check(world.daily == Daily.today() and world.progress.path == "", "today's grave has begun, with shelves of its own")
	check(not Daily.is_open() and JSON.parse_string(read(MY_LEDGER)).daily.has(Daily.today()), "and the chance is used up, on disk too")
	await wait(0.5)
	world.player.hurt(5000.0, null, "wasp")
	await wait(4.0)
	await key(KEY_ENTER)
	await wait(1.6)
	title = current_scene
	check(title.name == "Title" and title.progress.seeds == int(JSON.parse_string(shelf).seeds), "back on the title, with the shelves you had")
	check(before == [read(MY_NORMAL), read(MY_HARDCORE)] and read(REAL_FILES[0]) == shelf, "no save has changed by a single letter")
	await picture("d_title_used")
	leaf = title.planks.daily
	await click(middle(leaf))
	card = focus().get_parent()
	check(not card.yes.visible and focus() == card.no, "used up, it only tells how it went")
	await wait(0.3)
	await picture("d_card_used")
	Daily.later = 86400
	await wait(0.2)
	check(card.yes.visible and focus() == card.no and Daily.is_open(), "midnight opens it while you look at it")
	await picture("d_card_midnight")
	await key(KEY_ESCAPE)
	await wait(0.2)
	await picture("d_title_midnight")
	Daily.later = -86400 * 3
	check(Daily.is_open() and DailyCard.shown() == Daily.today(), "a clock put back finds a day that was never dug, and that one is open")
	Daily.later = 0
	title.queue_free()
	await wait(0.1)
	Ledger.daily = {}
	card = DailyCard.new(true)
	root.add_child(card)
	await wait(0.2)
	check(not card.yes.visible, "nor while another grave is waiting")
	await picture("d_card_busy")
	card.queue_free()
	for pair: Array in [["won", "You came back up from the Loam Grotto in 12:05."], ["lost", "You lasted 12:05 in the Loam Grotto."], ["gave_up", "You gave up in the Loam Grotto after 12:05."], ["left", "You walked out of the Loam Grotto."]]:
		check(DailyCard.told({"result": pair[0], "world": 1, "time": 725.0}) == pair[1], pair[1])
	if ours:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(REAL_FILES[0]))


## The gramophone in the greenhouse plays what has been won.
func _gramophone() -> void:
	const Gramophone := preload("res://ui/gramophone.gd")
	var counts: Dictionary = Ledger._counts.duplicate()
	for boss: String in Sound.RECORDS:
		Ledger._counts.erase("beat_" + boss)
	Ledger.record = ""
	var title := _open_title(new_progress())
	await wait(0.4)
	await click(middle(title.planks.greenhouse))
	var horn: Control = title.screen.things.gramophone
	Sound.off = false  # nobody hears it: the checks run without a sound card
	Sound.music("title")
	horn.grab_focus()
	await wait(0.4)
	await picture("g_none")
	await key(KEY_ENTER)
	check(Ledger.record == "" and horn.shudder > 0.0, "nobody beaten, nothing to change")
	Ledger._counts.beat_duke = 1.0
	await key(KEY_ENTER)
	check(Ledger.record == "duke" and Gramophone.whose(Gramophone.on()) == "Duke's record" and Sound._tracks.music == "music_record_duke", "a key puts on the Duke's")
	await wait(0.4)
	await picture("g_one")
	await pad(JOY_BUTTON_A)
	check(Ledger.record == "", "the pad the next one, which is the house's own")
	for boss: String in Sound.RECORDS:
		Ledger._counts["beat_" + boss] = 1.0
	var heard := []
	for i in 5:
		await click(middle(horn))
		heard.append(Ledger.record)
		await wait(0.6)
		if i == 3:
			await picture("g_all")
	check(heard == ["duke", "widow", "morell", "count", ""], "clicks go through all of them: %s" % [heard])
	await click(middle(horn))
	check(JSON.parse_string(read(MY_LEDGER)).record == "duke", "and it is still on the next time")
	await key(KEY_ESCAPE)
	check(title.screen == null and Sound._tracks.music == "music_record_duke", "it plays on when you leave the room")
	Sound.off = true
	await click(middle(title.planks.greenhouse))
	horn = title.screen.things.gramophone
	var played: float = horn.clock
	await wait(0.2)
	check(horn.clock > played, "notes come out of the horn")
	var loud: float = Settings.now.Music
	Settings.now.Music = 0.0
	played = horn.clock
	await wait(0.2)
	check(horn.clock == played, "but not when the music is off")
	Settings.now.Music = loud
	title.queue_free()
	await wait(0.1)
	Ledger.record = ""
	Ledger._counts = counts


## The Daily Grave from the first step to the title: no way to keep it, and none to dig it again.
func _daily() -> void:
	const Daily := preload("res://daily.gd")
	Ledger.daily = {}
	var world: Node2D = Daily.dig()
	root.add_child(world)
	current_scene = world
	await wait(0.5)
	var hud: Control = world.get_node("HudLayer/Hud")
	await key(KEY_ESCAPE)
	await wait(0.3)
	await picture("daily_paused")
	check(hud.screen != null and not hud.screen.tabs.has("title"), "a Daily Grave cannot be left waiting")
	await key(KEY_ESCAPE)
	await wait(0.3)
	world.kill(world.boss)
	await until(func(): return is_down(world), 12.0)
	await wait(3.6)
	await picture("daily_between")
	hud.screen.down.emit()
	await until(func(): return world.over == "" and world.descended == 1, 12.0)
	await wait(0.3)
	world.player.hurt(5000.0, null, "wasp")
	await wait(4.0)
	await picture("daily_lost")
	await key(KEY_R)
	await wait(0.3)
	check(world.over == "lost", "R does not dig it again")
	await key(KEY_ENTER)
	await wait(0.8)
	check(current_scene.name == "Title" and current_scene.progress != world.progress if is_instance_valid(world) else current_scene.name == "Title", "the one button leads to the title")
	check(current_scene.progress.bought != Daily.KIT, "with the shelves you had")
	current_scene.queue_free()
	Ledger.daily = {}
	await wait(0.2)


## What a boss says, and what the last run has left at the shaft.
func _words() -> void:
	var world := Bot.open(self)
	Ledger.last = {"result": "won", "by": "count", "hit_gerald": false}
	Ledger.wearing = {"hat": "gerald_bowler"}
	world.start(3)
	await wait(0.3)
	world.camera.position_smoothing_enabled = false
	world.player.position = world.gerald.pos + Vector2(-70, 100)
	await wait(0.7)
	await picture("words_gerald_looks")
	await wait(1.6)
	await picture("words_gerald_looks_away")
	world.player.position = world.gerald.pos + Vector2(-90, 60)
	world.gerald._near_for = 60.0
	await wait(0.8)
	await picture("words_gerald_hums")
	Ledger.wearing = {}
	for ending: Array in [["won", ""], ["lost", "wasp"], ["lost", "teapot"], ["gave_up", ""]]:
		Ledger.last = {"result": ending[0], "by": ending[1], "hit_gerald": false}
		Ledger.killer = ending[1]
		Ledger.killer_again = 3
		world.start(3)
		await wait(0.6)
		await picture("words_shaft_%s_%s" % ending)
	for i in 4:
		world.progress.keys.assign(Ledger.BOSSES)
		world.progress.strata = i
		Ledger.grudges = {Ledger.BOSSES[i]: 3}
		Ledger.stopped_before = Ledger.BOSSES[i] if i == 1 else ""
		world.start(3)
		world.seals = 2
		for tile: Vector2i in world.level.trail:
			if world.level.place_at(Bot.Level.middle(tile)) < 0 and not world.level.blocked(Bot.Level.middle(tile), 150.0):
				world.player.position = Bot.Level.middle(tile)
				break
		await wait(0.3)
		world.scouts.sent = 1
		world.scouts.coming = 1.0
		world.announce(world.scouts.NEWS[Ledger.BOSSES[i]][0], world.scouts.NEWS[Ledger.BOSSES[i]][1])
		await wait(1.9)
		await picture("words_scout_%s" % Ledger.BOSSES[i])
		world.seals = 3
		await wait(0.1)
		world.player.position = world.level.places[1].pos + Vector2(0, 7.0 * world.TILE)
		await wait(1.2)
		await picture("words_greeting_%s" % Ledger.BOSSES[i])
		if i in [0, 1, 3]:
			world.boss.buried = false
		if i == 3:
			world.player.hp = 1000.0
			for around in 4:
				world.spawn("heapling", world.level.slide(world.boss.position, Vector2.from_angle(around * 1.4 + 0.4) * 170.0, 20.0))
			world.boss._switch("toast", 0.6)
			await wait(0.45)
			await picture("words_toast")
			world.boss.mode = "rest"
		world.player.hp = 1000.0
		world.boss.hurt(1000000.0, Vector2.ZERO)
		await wait(1.2)
		await picture("words_last_%s" % Ledger.BOSSES[i])
	world.queue_free()
	Ledger.grudges = {}
	Ledger.last = {}
	await wait(0.1)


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
	Ledger._counts.gerald = 14.0
	Ledger._counts.postcards = 3.0
	Ledger.sets.assign(["duke", "count"])
	Ledger.called = "Congo"
	await key(KEY_RIGHT)
	await wait(0.6)
	await picture("x_ledger_5")
	Ledger.daily = {"2026-12-22": {"result": "won", "world": 2, "seals": 4, "time": 1210.0}, "2026-12-23": {"result": "left", "world": 1, "seals": 0, "time": 0.0}, "2026-12-24": {"result": "lost", "world": 4, "seals": 1, "time": 3725.0}}
	await key(KEY_RIGHT)
	await wait(0.6)
	await picture("x_ledger_6")
	Ledger.called = ""
	check(["Congo", "the undertaker", "Al", "PHIL", "7"].map(LedgerBook.misspelt) == ["Cogno", "the undertacker", "All", "PHYL", "77"], "Gerald cannot spell %s" % [["Congo", "the undertaker", "Al", "PHIL", "7"].map(LedgerBook.misspelt)])
	while book.spread < book.LAST:
		await key(KEY_RIGHT)
	await key(KEY_RIGHT)
	check(book.spread == book.LAST and focus() != null, "there is nothing behind the last page")
	for i in book.LAST:
		await key(KEY_A)
	check(book.spread == 0 and focus() != null and not focus().disabled, "and nothing before the first")
	await click(middle(book.buttons.close))
	check(closed[0], "the book can be closed")
	book.queue_free()


## The fights with the four: an empty book, one fight, and three hundred.
## The big ones of the dungeons and what they kept: nobody met, one of each, all of it.
func _below() -> void:
	for all: int in 3:
		Ledger._counts = [{}, {"slain_suet": 1.0, "dungeons_beaten": 1.0, "found_brass_weight": 1.0}, {"slain_suet": 12.0, "slain_delve": 3.0, "slain_dampley": 1.0, "dungeons_beaten": 16.0,
			"found_brass_weight": 7.0, "found_short_cut": 2.0, "found_perkins": 1.0}][all]
		var book: Control = await show_alone(LedgerBook.new())
		book.turn(book.BELOW)
		await until(func(): return book._turning == 0.0, 9.0)
		await wait(0.1)
		check(book.spread == book.BELOW, "the page of the dungeons")
		await picture("x_below_%d" % all)
		book.queue_free()
		await wait(0.1)
	Ledger._counts = {}
	_counts()


func _fights() -> void:
	var before: String = Fights.path
	Fights.path = "user://test_fights_%d.jsonl" % OS.get_process_id()
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for many: int in [0, 1, 7, 300]:
		var lines := PackedStringArray()
		for i in many:
			var result: String = ["lost", "won", "won", "left", "lost"][i % 5] if many > 1 else "lost"
			var boss: String = Ledger.BOSSES[dice.randi() % (4 if many > 7 else 2)]
			lines.append(JSON.stringify({"boss": boss, "difficulty": Ledger.DIFFICULTIES.keys()[(i / 2) % 4], "result": result, "by": "" if result != "lost" else ["heapling", boss, "sergeant", "pallbearer"][i / 5 % 4] if many > 1 else boss, "seconds": dice.randf_range(41.0, 340.0) if i != many - 3 else 3725.0, "lost": 60.0,
				"hits": {boss + ":charge": {"n": dice.randi() % 9, "lost": 41.0}, "turnip": {"n": dice.randi() % 4, "lost": 8.0}}, "molds": 0, "dandelion": false, "hand": "shovel", "back": "sprayer", "tools": {}, "growths": {}, "relics": [], "version": "BETA 1.2.2", "date": "2026-12-26 01:30", "grave": i + 1, "world": 1}))
		var file := FileAccess.open(Fights.path, FileAccess.WRITE)
		file.store_string("\n".join(lines) + "\n")
		file.close()
		Fights._known = null  # it is read once, and this is another book
		if many == Fights.MOST:
			Fights.add({"boss": "count", "difficulty": "hard", "result": "won", "seconds": 187.0, "hits": {"count:slam": {"n": 2, "lost": 30.0}, "teapot": {"n": 1, "lost": 6.0}}})
			check(Fights.last(1)[0].boss == "count" and Fights.last().size() == many, "one more goes on top, and the oldest makes room")
		var book: Control = await show_alone(LedgerBook.new())
		book.turn(book.FIGHTS)
		await wait(0.6)
		await picture("x_fights_%d" % many)
		check(Ledger.BOSSES.all(func(boss): return Fights.tally(boss).won == 0 or book._records[boss].best > 0.0), "%d: whoever was beaten has a best time" % many)
		check(book.spread == book.FIGHTS and book.fights.size() == many, "%d fights in the book" % many)
		var owner := focus()
		await key(KEY_DOWN)
		if many <= book.LINES:
			check(book.first == 0 and focus() != owner, "%d: nothing more below, so down goes to the next button" % many)
		else:
			await wait(0.1)
			check(book.first == 1 and focus() == owner, "down shows an older one (%d)" % book.first)
			await pad(JOY_BUTTON_DPAD_DOWN)
			await wait(0.1)
			check(book.first == 2 and focus() == owner, "so does the pad (%d)" % book.first)
			var wheel := InputEventMouseButton.new()
			wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN
			wheel.position = root.get_final_transform() * Vector2(900, 300)
			wheel.global_position = wheel.position
			await press(wheel)
			check(book.first == 5, "and the wheel, three at a time (%d)" % book.first)
			Input.action_press("ui_down")
			await until(func(): return book.first == many - book.LINES, 9.0)
			Input.action_release("ui_down")
			check(book.first == many - book.LINES, "held, it goes to the very first fight (%d)" % book.first)
			await picture("x_fights_oldest")
			await key(KEY_DOWN)
			check(focus() != owner, "and from there to the buttons")
			await key(KEY_UP)
			await wait(0.1)
			check(book.first == many - book.LINES - 1, "up goes back to the later ones (%d)" % book.first)
		await key(KEY_RIGHT)
		await wait(0.6)
		check(book.spread == book.FIGHTS + 1, "right still turns the page")
		book.queue_free()
		await wait(0.1)
	# Whoever was beaten before there was a diary is no stranger.
	var counted := Ledger._counts.duplicate()
	Ledger._counts = {"beat_duke": 4.0, "beat_count": 2.0, "fights_lost_duke": 1.0, "fights_lost_widow": 1.0}
	Fights.path = "user://test_fights_none.jsonl"
	Fights._known = null
	var veteran: Control = await show_alone(LedgerBook.new())
	veteran.turn(veteran.FIGHTS)
	await wait(0.6)
	await picture("x_fights_veteran")
	check(veteran._records.duke.lost == 1 and veteran._records.count.lost == 0 and veteran.fights.is_empty(), "the totals outlive the diary")
	check(Ledger.BOSSES.all(func(boss): return veteran._records[boss].won == Ledger.count("beat_" + boss)), "and both pages about the gentry count the same")
	veteran.queue_free()
	Ledger._counts = counted
	Fights.path = "user://test_fights_%d.jsonl" % OS.get_process_id()
	for boss: String in Ledger.BOSSES:
		for by: String in LedgerBook.BY:
			var ended: String = LedgerBook.how_it_ended({"result": "lost", "by": by, "boss": boss})
			check(Ink.fitting(ended, LedgerBook.WIDE - 18.0 - 292.0, 21) >= 17, "'%s' can be read in its column" % ended)
	check(Epitaphs.KILLERS.keys().all(func(id): return id in LedgerBook.BY or id in Ledger.BOSSES), "whoever can kill him has a name here")
	check(LedgerBook.how_it_ended({"result": "lost", "by": "something new", "boss": "duke"}) == "lost to somebody", "whoever is not known yet is somebody")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Fights.path))
	Fights.path = before
	Fights._known = null
	Fights._late.clear()


## Everything that can grow on him or hang on his belt is in the book, and what is written about it fits on the page.
func _grown() -> void:
	for id in ["claw", "lullaby"]:
		Ledger._counts["grew_" + id] = 3.0
	Ledger._counts.took_bell = 1.0
	var book: Control = await show_alone(LedgerBook.new())
	book.turn(book.GROWN)
	await wait(0.6)
	check(book.things.size() == Content.MUTATIONS.size() + Content.RELICS.size() + Content.CURSED.size(), "all of them are there")
	var boxes: Array = book.things.values()
	check(range(boxes.size()).all(func(i): return range(i).all(func(j): return not boxes[i].grow(-1).intersects(boxes[j]))), "and none on top of another")
	check(boxes.all(func(box): return box.position.y >= 84 and box.end.y < 296), "all above the writing")
	await picture("x_grown_1")
	await key(KEY_DOWN)
	check(book.chosen[0] == book.things.keys()[1], "down goes to the next")
	for id: String in ["lullaby", "bell", "candle"]:
		await point(book.LEFT + book.things[id].get_center())
		check(id in book.chosen and book._last_chosen == id, "the mouse points at " + id)
		await wait(0.1)
		await picture("x_grown_" + id)
	var low := {}
	for id: String in Content.MUTATIONS:
		var y := 390.0
		for tier in [1, 2, 3]:
			var text := Content.does(id, tier) + "."
			y += Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, book.WIDE - 34.0, 18).y + 6.0
		if y > 590.0:  # the last line stands 31 above this
			low[id] = y
	check(low.is_empty(), "the writing ends on the page: %s" % low)
	while book._last_chosen != book.things.keys()[-1]:
		await key(KEY_DOWN)
	await key(KEY_DOWN)
	check(book._last_chosen == "candle" and focus() != null, "nothing comes after the last one")
	await pad(JOY_BUTTON_DPAD_RIGHT)
	await wait(0.6)
	check(book.spread == book.LAST, "right still turns the page")
	book.queue_free()


## A torn page as it lies in each kind of hidden place, and what is said when it is picked up on foot.
func _torn_page() -> void:
	var world: Node2D = load("res://tests/bot.gd").open(self)
	world.camera.position_smoothing_enabled = false
	var seen := {}
	for run_seed in range(1000, 1040):
		world.progress.strata = 0
		world.start(run_seed)
		var pages: Array = world.things.filter(func(thing): return thing.kind == "page")
		if pages.is_empty():
			continue
		var place: Dictionary = world.level.places[world.level.place_at(pages[0].pos)]
		if seen.has(place.type):
			continue
		seen[place.type] = true
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.queue_free()
		var step := Vector2.ZERO
		for i in 16:
			step = Vector2.from_angle(i * TAU / 16.0) * 92.0
			if not world.level.blocked(pages[0].pos + step, 16.0) and not world.level.blocked(pages[0].pos + step * 0.5, 16.0):
				break
		world.player.position = pages[0].pos + step
		await wait(1.6)
		await picture("x_torn_page_%s" % place.type)
		var before := Ledger.pages.size()
		var way: Vector2 = load("res://view.gd").iso(-step).normalized()
		for pair in [["left", -way.x], ["right", way.x], ["up", -way.y], ["down", way.y]]:
			if pair[1] > 0.3:
				Input.action_press(pair[0])
		await until(func(): return Ledger.pages.size() > before, 1.5)
		for action in ["left", "right", "up", "down"]:
			Input.action_release(action)
		check(Ledger.pages.size() == before + 1, "walked onto a torn page in %s" % place.name)
		await wait(0.4)
		await picture("x_torn_page_%s_found" % place.type)
		if seen.size() == 2:
			break
	check(seen.size() == 2, "they lie in nooks and in hollows")
	Ledger.pages.clear()
	world.queue_free()
	await wait(0.1)


## The last pages, as they look after so many graves.
func _own_dig() -> void:
	const KILLED := ["wasp", "geyser", "wasp", "duke", "wasp", "", "hog", "eye", "widow", "teapot", "wire", "wasp", "pendulum"]
	var runs := Ledger.count("runs")
	for graves: int in [0, 9, 10, 20, 47, 400]:
		Ledger._counts.runs = float(graves)
		Ledger.layers = {}
		for tenth in range(10, graves + 1, 10):
			if tenth > {20: 20, 47: 20, 400: 230}.get(graves, 0):
				Ledger.layers[str(tenth)] = {"result": "won" if tenth % 70 == 30 else "gave_up" if KILLED[tenth / 10 % 13] == "" else "lost", "by": "duke" if tenth % 70 == 30 else KILLED[tenth / 10 % 13]}
		var book: Control = await show_alone(LedgerBook.new())
		book.turn(book.LAST)
		await wait(0.6)
		await picture("x_own_dig_%d" % graves)
		var dig: Control = book.dig
		check(dig.visible and dig.bands[0].to == graves, "%d graves: %d bands, %d pixels to scroll" % [graves, dig.bands.size(), dig.deepest()])
		var before := focus()
		if dig.deepest() == 0.0:
			await key(KEY_DOWN)
			check(focus() != before, "nothing to scroll: down goes to the next button")
		else:
			await key(KEY_DOWN)
			await pad(JOY_BUTTON_DPAD_DOWN)
			await wait(0.3)
			check(dig.way > 2.0 and focus() == before, "%d: down and the pad dig (%d)" % [graves, dig.way])
			var way: float = dig.way
			var wheel := InputEventMouseButton.new()
			wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN
			wheel.position = root.get_final_transform() * middle(dig)
			wheel.global_position = wheel.position
			await press(wheel)
			await wait(0.3)
			check(dig.way > way + 20.0, "so does the wheel (%d)" % dig.way)
			Input.action_press("ui_down")
			await until(func(): return dig.way > dig.deepest() - 2.0, 7.0)
			Input.action_release("ui_down")
			check(dig.way > dig.deepest() - 2.0, "a held key gets to the bottom")
			await picture("x_own_dig_%d_bottom" % graves)
			await key(KEY_DOWN)
			check(focus() != before, "at the bottom, down goes to the next button")
			dig._to = dig.deepest() * 0.5
			await wait(0.5)
			await picture("x_own_dig_%d_middle" % graves)
		book.queue_free()
		await process_frame
	Ledger._counts.runs = float(runs)
	Ledger.layers = {}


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
	await click(middle(title.planks.greenhouse))
	var room: Greenhouse = title.screen
	await click(middle(room.things.bench))
	var bench: Bench = room.get_child(-1)
	await point(middle(bench.wardrobe))
	await wait(0.4)
	await picture("x_bench")
	await click(middle(bench.wardrobe))
	await wait(0.3)
	check(focus() is Wardrobe.Peg and not bench.ledger.is_visible_in_tree(), "the wardrobe opens from the bench")
	await pad(JOY_BUTTON_B)
	check(room.get_child(-1) == bench and focus() == bench.wardrobe and bench.ledger.is_visible_in_tree(), "and leads back to it")
	await click(middle(bench.shelves))
	check(title.progress.difficulty == "hardcore" and title.progress.seeds == 20 and title.progress.level("coat") == 2, "the hardcore shelves are others")
	await wait(1.2)
	await picture("x_bench_hardcore")
	await key(KEY_F)
	check(title.progress.difficulty == "medium" and title.progress.seeds == 50 and title.progress.level("coat") == 2, "and the usual ones are as they were")
	# no way down from here: runs start on the title
	check(bench.digger == null and not bench.get_children().any(func(child): return child is Bench.Dig), "the bench in the Greenhouse has no way down")
	await key(KEY_R)
	await wait(0.2)
	check(current_scene == title and room.get_child(-1) == bench, "nor a key for one")
	var side := [bench.ledger, bench.wardrobe, bench.back]
	bench.wares[3].grab_focus()
	await pad(JOY_BUTTON_DPAD_RIGHT)
	check(focus() in side, "the pad gets from the upper shelf to the side")
	bench.wares[7].grab_focus()
	await pad(JOY_BUTTON_DPAD_RIGHT)
	check(focus() in side, "and from the lower one")
	bench.ledger.grab_focus()
	for what: Control in [bench.wardrobe, bench.back]:
		await pad(JOY_BUTTON_DPAD_DOWN)
		check(focus() == what, "down the side to %s" % what.label)
	for what: Control in [bench.wardrobe, bench.ledger]:
		await pad(JOY_BUTTON_DPAD_UP)
		check(focus() == what, "and up to %s" % what.label)
	await pad(JOY_BUTTON_DPAD_LEFT)
	check(focus() in bench.wares, "and left are the shelves")
	check([-1, 0, 1, 14, 15, 49, 50, 1284].map(Bench.filling) == [0, 0, 1, 1, 2, 2, 3, 3], "the jar is empty, holds a few, is half full, or full")
	bench.wares[1].grab_focus()
	for seeds: int in [0, 2, 20, 1284]:
		title.progress.seeds = seeds
		await wait(2.5)
		await picture("x_bench_%d" % seeds)
		await key(KEY_ESCAPE)
		await wait(0.4)
		await picture("x_jar_%d" % seeds)
		await key(KEY_ENTER)
		bench = room.get_child(-1)
	title.queue_free()
	await wait(0.1)
	# after a run it is the other way about
	var progress := new_progress()
	progress.keys.assign(["duke"])
	progress.strata = 0
	bench = Bench.new(progress, "Last grave: 4:12, 1 seal, 14 seeds")
	root.add_child(bench)
	await wait(0.3)
	bench.wares[3].grab_focus()
	await key(KEY_D)
	check(focus() == bench.digger, "right of the shelves is the way down")
	await key(KEY_D)
	await key(KEY_D)
	await wait(0.4)
	await picture("bench_locked")
	check(progress.strata == 1 and bench.digger.shown == 2, "with the same choice of strata as on the title")
	for i in 3:
		await key(KEY_A)
	check(progress.strata == 0 and focus() in bench.wares, "and left of the first strata are the shelves again")
	check(bench.digger != null and bench.digger.label == "Dig a new Grave" and bench.shelves == null, "the bench after a grave has its way down")
	await click(bench.digger.global_position + Vector2(156, 290))
	check(bench.get_child(-1) is Difficulty, "which asks how hard")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(focus() == bench.digger, "Escape goes back to the bench")
	var dug := [0]
	bench.dig.connect(func(): dug[0] += 1)
	await key(KEY_R)
	check(dug[0] == 1, "and the key digs at once")
	bench.queue_free()
	await wait(0.1)


## The same letters on every PC: both fonts come with the game and know every letter it writes.
func _letters() -> void:
	for font: Font in [Ink.plain, Ink.tall]:
		check(font is FontFile and font.allow_system_fallback == (font == Ink.plain) and font.fallbacks.is_empty(), "%s comes with the game; only the hand asks the PC, for letters it has not got" % font.resource_path)
		for letter in range(32, 127):
			check(font.has_char(letter), "%s has '%s'" % [font.resource_path, char(letter)])
	var strange := {}
	for folder in ["res://", "res://ui/"]:
		for file in DirAccess.get_files_at(folder):
			if file.get_extension() in ["gd", "json"]:
				for letter in FileAccess.get_file_as_string(folder + file):
					if letter.unicode_at(0) > 126 and not Ink.plain.has_char(letter.unicode_at(0)):
						strange[letter] = file
	check(strange.is_empty(), "no letter in any text that the hand cannot write, so nothing of ours is ever borrowed %s" % strange)
	for letter in "ÀÉÑÖØßçîłŃŘŠšŽž":
		check(Writing.can_write(letter), "a name may have %s in it" % letter)
	for line: String in Epitaphs.KILLERS.wasp + [Epitaphs.GAVE_UP] + Epitaphs.ALWAYS:
		for size in range(20, 45):
			var broken := Ink.broken(line, 216, size, Ink.tall)
			check(broken.replace("\n", " ") == line and Array(broken.split("\n")).all(func(part): return Ink.width(part, size, Ink.tall) <= 216.0 or not " " in part), "'%s' keeps every letter in %d" % [line, size])
	await wait(0.0)


## The wall of the bench slides: by wheel, by its bar, by the paper that says there is more, and to whatever is chosen.
func _bench_wall() -> void:
	for after: bool in [false, true]:
		var progress := new_progress()
		progress.seeds = 200
		progress.keys.assign(["duke"])
		var bench := Bench.new(progress, "Last grave: 4:12, 1 seal, 14 seeds" if after else "")
		root.add_child(bench)
		await wait(0.6)
		var name := "after a run: " if after else ""
		var whole := func(ware: Control) -> bool:  # the thing, its label and its price
			var y: float = ware.global_position.y
			return y + 33.0 >= 88.0 and y + 226.0 <= 562.0
		check(bench.wares.size() == progress.UPGRADES.size() and bench.way == 0.0 and whole.call(bench.wares[0]) and whole.call(bench.wares[7]) and not whole.call(bench.wares[8]), name + "two shelves are in sight, the third is not")
		check(range(14).all(func(i): return range(i).all(func(j): return not Rect2(bench.wares[i].position + Vector2(0, 162), Vector2(204, 64)).intersects(Rect2(bench.wares[j].position + Vector2(0, 162), Vector2(204, 64))))), name + "no label on another one")
		await picture("x_wall_top_%d" % int(after))
		var turn := func(to: int) -> void:
			var event := InputEventMouseButton.new()
			event.button_index = to
			event.position = root.get_final_transform() * Vector2(440, 300)
			event.global_position = event.position
			await press(event)
			await wait(0.6)
		var chosen := focus()
		for i in 6:
			await turn.call(MOUSE_BUTTON_WHEEL_DOWN)
		check(bench.way == bench.deepest() and range(8, 14).all(func(i): return whole.call(bench.wares[i])), name + "six turns of the wheel show the two lowest shelves")
		check(focus() == chosen, name + "and choose nothing")
		await picture("x_wall_low_%d" % int(after))
		await turn.call(MOUSE_BUTTON_WHEEL_DOWN)
		check(bench.way == bench.deepest(), name + "it goes no further")
		for i in 7:
			await turn.call(MOUSE_BUTTON_WHEEL_UP)
		check(bench.way == 0.0, name + "and all the way back")
		# the bar
		var rail: Rect2 = Bench.RAIL
		await _pull(Vector2(rail.get_center().x, rail.position.y + 60), Vector2(rail.get_center().x, rail.position.y + 60 + (rail.size.y - bench._grip().size.y) / 2.0))
		check(absf(bench.way - bench.deepest() / 2.0) < 3.0, name + "the bar, pulled half its way, slides the wall half its way (%.0f)" % bench.way)
		await _pull(rail.position + bench._grip().get_center(), Vector2(200, 719))
		check(bench.way == bench.deepest(), name + "the mouse may leave it on the way")
		await click(rail.position + Vector2(rail.size.x / 2.0, 6))
		await wait(0.5)
		check(bench.way == 0.0, name + "a click above its grip slides it up")
		await click(Bench.MORE.get_center())
		await wait(0.8)
		check(bench.way == bench.deepest() and focus() == chosen, name + "the paper below leads down")
		# choosing: every one of them, there and back, with the keys and with the pad
		await key(KEY_D)
		await key(KEY_A)
		await wait(0.6)
		check(focus() == bench.wares[0] and bench.way == 0.0, name + "what is chosen comes into sight")
		var lost := []
		var road := [KEY_D, KEY_D, KEY_D, KEY_S, KEY_A, KEY_A, KEY_A, KEY_S, KEY_D, KEY_D, KEY_D, KEY_W, KEY_W, KEY_S, KEY_S, KEY_S, KEY_S, KEY_A, KEY_W, KEY_W]
		var stops := [1, 2, 3, 7, 6, 5, 4, 8, 9, 10, 11, 7, 3, 7, 11, 13, 13, 12, 8, 4]
		for i in road.size():
			await key(road[i])
			await wait(0.6)
			if focus() != bench.wares[stops[i]] or not whole.call(focus()):
				lost.append([i, focus()])
		check(lost.is_empty(), name + "the keys walk all shelves and never lose the chosen one %s" % [lost])
		lost.clear()
		var pads := {KEY_D: JOY_BUTTON_DPAD_RIGHT, KEY_A: JOY_BUTTON_DPAD_LEFT, KEY_S: JOY_BUTTON_DPAD_DOWN, KEY_W: JOY_BUTTON_DPAD_UP}
		bench.wares[0].grab_focus()
		for i in road.size():
			await pad(pads[road[i]])
			await wait(0.6)
			if focus() != bench.wares[stops[i]] or not whole.call(focus()):
				lost.append([i, focus()])
		check(lost.is_empty(), name + "nor does the pad %s" % [lost])
		await wait(0.3)
		await picture("x_wall_pad_%d" % int(after))
		# off to the side and back to where one was
		for i in 4:
			var last: Control = bench.wares[mini(i * 4 + 3, 13)]
			last.grab_focus()
			await wait(0.5)
			await pad(JOY_BUTTON_DPAD_RIGHT)
			var beside := focus()
			check(beside not in bench.wares and beside != null, name + "right of shelf %d is the side" % (i + 1))
			for k in 3:  # the way down has other graves on its left first
				if focus() == beside:
					await pad(JOY_BUTTON_DPAD_LEFT)
			check(focus() == last, name + "and left of that the same ware")
		# buying below
		await turn.call(MOUSE_BUTTON_WHEEL_UP)
		bench.wares[9].grab_focus()
		await wait(0.6)
		for i in 6:
			await turn.call(MOUSE_BUTTON_WHEEL_UP)
		check(bench.way == 0.0 and focus() == bench.wares[9], name + "the wheel may leave the chosen one behind")
		await key(KEY_F)
		await wait(0.18)
		await picture("x_wall_bought_%d" % int(after))
		await wait(0.6)
		check(progress.level("flask") == 1 and whole.call(bench.wares[9]), name + "to buy it brings it back into sight")
		await click(bench.wares[10].global_position + Vector2(100, 100))
		check(focus() == bench.wares[10] and progress.level("fall") == 0, name + "the first click picks")
		await click(bench.wares[10].global_position + Vector2(100, 100))
		check(progress.level("fall") == 1, name + "the second buys")
		for id: String in ["brew", "tank"]:
			bench.wares[progress.UPGRADES.keys().find(id)].grab_focus()
			await wait(0.6)
			for level in progress.UPGRADES[id].levels:
				if not after:
					await picture("x_wall_%s_%d" % [id, level])
				progress.seeds = 100
				await key(KEY_F)
				await wait(0.2)
				check(progress.level(id) == level + 1, name + "%s, level %d can be bought" % [id, level + 1])
			await wait(2.8)
			if not after:
				await picture("x_wall_%s_full" % id)
		await click(bench.wares[8].global_position + Vector2(100, 210))
		check(focus() == bench.wares[8], name + "a click on a price means the ware above it, not the one below")
		bench.queue_free()
		await wait(0.1)
	# what can be paid first lies on the lowest shelf
	var rich := new_progress()
	for id: String in rich.UPGRADES:
		if id != "fussy":
			rich.bought[id] = rich.UPGRADES[id].levels
	rich.seeds = 20
	var low := Bench.new(rich)
	root.add_child(low)
	await wait(0.1)
	check(focus() == low.wares[11] and low.way > 0.0, "it opens where there is something to buy")
	low.queue_free()
	await wait(0.1)


## The two tanks: how full they are, with 4, 5 and 6 seconds, dry, while he brews, with Old Wheezer, and what stands beside them at its longest.
func _tanks() -> void:
	var world := await dig_in("medium")
	var player = world.player
	var hud: Control = world.get_node("HudLayer/Hud")
	for enemy in world.enemies:
		enemy.position = Vector2(-9000, -9000)
	world.time = 60.0
	player.pack = {"rotten": 31.0, "bloom": 20.0, "burrow": 13.0}
	for tank in 3:
		if tank > 0:
			world.progress.bought.tank = tank
		player.tea = [2.0, 5.0, 0.7][tank]
		await wait(0.3)
		check(player.tea_max() == 4.0 + tank, "the tank holds %d seconds" % (4 + tank))
		await picture("tanks_%d" % (4 + tank))
	player.pack = {"rotten": 40.0, "bloom": 40.0, "burrow": 20.0}
	await wait(0.3)
	check(player.bloated and "Spray" not in hud._overfull(), "overfull: only lying down helps")
	await picture("tanks_overfull")
	for level in 6:
		world.progress.bought.brew = level
		var says := Bench.total("brew", level)
		check(absf(player.tea_from(100.0) - float(says)) < 0.051 and (level == 0 or says.trim_suffix(" s") + " second" in world.progress.UPGRADES.brew.steps[level - 1]), "the bench is right about the brew at level %d: %s" % [level, says])
	world.progress.bought.erase("brew")
	# Dry: the tip comes, he lies down, and it never comes again.
	player.tea = 0.0
	player.pack = {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
	player.hp = player.max_hp()
	await wait(1.6)
	check(hud._lesson == "dry", "no more tea: what to do about it (%s)" % hud._lesson)
	await picture("tanks_dry")
	player.pack.bloom = 90.0
	Input.action_press("play_dead")
	await wait(1.6)
	check(player.brewing and player.tea > 0.2 and player.hp == player.max_hp(), "lying down makes tea, with full health too (%.2f)" % player.tea)
	await picture("tanks_brewing")
	Input.action_release("play_dead")
	await wait(0.6)
	player.tea = 0.0
	player.choices.clear()
	await wait(2.5)
	check(hud._lesson != "dry", "whoever has done it once knows it")
	Ledger._counts.erase("refilled")
	# Everything at its longest.
	world.progress.bought = {"coat": 3, "satchel": 2, "tank": 2, "crust": 3}
	player.crust = 35.0
	player.mutations.assign(["mold", "claw", "roots", "worm", "paws", "sap", "festering", "boiling"])
	for id: String in player.mutations:
		player.tiers[id] = 3
	player.relics.assign(["pack", "jar_lid", "nail", "gourd"])
	player.hp = player.max_hp()
	player.tea = 6.0
	player.pack = {"rotten": 80.0, "bloom": 60.0, "burrow": 40.0}
	player.bloated = true
	var longest := ""
	for strata: Dictionary in Content.STRATA:
		for place: Dictionary in strata.places.values():
			longest = place.name if place.name.length() > longest.length() else longest
	world.banner = longest
	world.banner_tip = "Win 3 of its 5 wax seals to open the Count's court. Mulch left lying gets up."
	world.banner_left = 3.0
	await wait(0.4)
	check(Ink.width("%d / %d +%d" % [player.hp, player.max_hp(), player.crust], 29) < 224.0 and player.crust == 35.0, "the longest health and crust fit into the coffin (%d +35)" % player.max_hp())
	await picture("tanks_longest")
	world.banner_left = 0.0
	world.caption = {"who": "The Count", "text": "I buried you. I was quite thorough. And then I had the gravel raked again.", "left": world.CAPTION_TIME}
	await wait(0.6)
	check(hud._room_above().y <= hud.size.x - 262.0, "what is said above keeps clear of the map")
	check(hud.HEALTH.x + 266.0 * hud.HEALTH_SIZE < hud.MoldSaves.ROW.x - 12.0 and hud._things_from() >= hud.MoldSaves.ROW.x + 3 * hud.MoldSaves.APART - 12.0, "three tufts have their room between the health and the growths")
	check(hud._belt_end() < hud.size.x - 60.0, "the longest belt ends on the screen (%.0f)" % hud._belt_end())
	await picture("tanks_caption")
	world.caption = {}
	# Old Wheezer: his horn in place of the tank.
	player.mutations.assign(["claw"])
	player.tiers.clear()
	player.relics.clear()
	player.bloated = false
	player.pack = {"rotten": 20.0, "bloom": 10.0, "burrow": 0.0}
	world.progress.tools = {"wheezer": 2}
	player.equip("shovel", "wheezer")
	world.view.dress()
	player.tea = 0.0
	await wait(1.6)
	check(hud._lesson != "dry", "nobody tells Old Wheezer about tea")
	await picture("tanks_horn_empty")
	for load: Array in [["thorn"], ["bloom"], ["turnip"], ["spore", "rotten"], ["wasp", "private"], ["heapling", "briarling"]]:
		player.loads.assign(load)
		await wait(0.2)
		await picture("tanks_horn_" + "_".join(load))
	Input.action_release("play_dead")
	paused = false
	world.free()


func _pull(from: Vector2, to: Vector2) -> void:
	for i in 12:
		var event: InputEventMouse = InputEventMouseButton.new() if i in [0, 11] else InputEventMouseMotion.new()
		event.position = from.lerp(to, clampf((i - 1) / 9.0, 0.0, 1.0))
		event.button_mask = MOUSE_BUTTON_MASK_LEFT if i < 11 else 0
		if event is InputEventMouseButton:
			event.button_index = MOUSE_BUTTON_LEFT
			event.pressed = i == 0
		root.push_input(event, true)  # these places are the picture's own, whatever size the window has
		await wait(0.03)
	await wait(0.3)


## The tool shed: looked at, bought in and chosen from, by mouse, keys and pad.
func _shed() -> void:
	var fooled := Ledger.count("fooled")
	var scooped := Ledger.count("scooped")
	Ledger._counts.fooled = 23
	Ledger._counts.scooped = 640
	var progress := new_progress()
	progress.keys.assign(["duke"])
	var title := _open_title(progress)
	await wait(0.8)
	await click(middle(title.planks.greenhouse))
	var room: Greenhouse = title.screen
	await key(KEY_D)
	await wait(0.4)
	await picture("x_shed_greenhouse")
	await key(KEY_ENTER)
	var shed: Shed = room.get_child(-1)
	check(shed.hooks.keys() == Tools.TOOLS.keys() and focus() == shed.hooks.shovel and shed.tool == "shovel", "the shed opens on the tool in his hand")
	var taken := func(shed: Shed) -> Array: return shed.hooks.values().filter(func(hook): return hook.is_taken()).map(func(hook): return hook.id)
	var cards := func() -> Array: return shed.steps.filter(func(step): return step.visible)
	check(taken.call(shed) == ["shovel", "sprayer"], "at first the Shovel and the Sprayer go along")
	await wait(0.4)
	await picture("x_shed_start")
	# what is written: all of it, large enough, nothing over anything else
	for id: String in Tools.TOOLS:
		shed.hooks[id].grab_focus()
		await wait(0.3)
		await picture("x_shed_" + id)
		check(shed.tool == id and cards.call().size() == Tools.TOOLS[id].steps.size(), "%s: a card for every step" % id)
		_shed_fits(shed, id)
		for step: Control in cards.call():
			step.grab_focus()
			await wait(0.05)
			_shed_fits(shed, id + ", step %d" % step.index)
			var info: Dictionary = Tools.TOOLS[id].steps[step.index]
			check(Ink.plain.get_multiline_string_size(info.text, HORIZONTAL_ALIGNMENT_LEFT, 266, 18).y < 80.0 and Ink.width(info.name, 23) <= 190.0, "%s fits on its card" % info.name)
	var boxes: Array = (shed.hooks.values() + shed.steps + [shed.back, shed.shelves]).map(func(one): return one.get_global_rect())
	boxes.append(Shed.BUY)
	for i in boxes.size():
		check(Rect2(0, 0, 1280, 720).encloses(boxes[i]) and boxes.slice(i + 1).all(func(other): return not boxes[i].grow(-1).intersects(other)), "nothing lies over anything else (%d)" % i)
	# not for sale yet: the count, and no way to pay
	await click(middle(shed.hooks.scythe))
	check(shed.words().state.contains("23 of 40") and shed.button() == ["23 of 40", "note"], "the scythe says how far you are")
	await key(KEY_ENTER)
	check(not progress.owns("scythe") and progress.seeds == 50 and shed._word.contains("23 of 40"), "and is not sold before that")
	await click(middle(shed.hooks.trowel))
	check(shed.words().state.contains("first world") and shed.button() == ["Not for sale", "note"], "the trowel says where it lies")
	await click(Shed.BUY.get_center())
	check(not progress.owns("trowel") and progress.seeds == 50, "and is not for sale")
	# by mouse: the first click looks, the second one pays, and what he has bought goes along
	await click(middle(shed.hooks.rake))
	check(focus() == shed.hooks.rake and not progress.owns("rake") and shed.button() == ["Buy for 20", "lit"], "the first click on the rake only looks")
	await click(middle(shed.steps[0]))
	check(not progress.owns("rake") and focus() == shed.steps[0], "a click on its step too")
	await click(middle(shed.steps[0]))
	check(progress.steps("rake") == 0 and progress.seeds == 50 and shed._word.contains("First the tool"), "no steps for a tool that is not his")
	await click(middle(shed.hooks.rake))
	await click(middle(shed.hooks.rake))
	check(progress.owns("rake") and progress.seeds == 30 and taken.call(shed) == ["rake", "sprayer"], "the second click buys it, and it goes along at once")
	await wait(0.3)
	await picture("x_shed_bought")
	await click(middle(shed.hooks.rake))
	await click(Shed.BUY.get_center())
	await key(KEY_F)
	check(progress.seeds == 30 and progress.steps("rake") == 0, "pressing it again never costs anything")
	check(shed.button() == ["", "note"], "and with the tag on it there is nothing left to press")
	await click(middle(shed.hooks.shovel))
	check(focus() == shed.hooks.shovel and shed.tool == "shovel" and taken.call(shed) == ["rake", "sprayer"] and shed.button() == ["Take it", "lit"], "the first click on the shovel only shows it and its steps")
	await wait(0.4)
	await picture("x_shed_look")
	await click(Shed.BUY.get_center())
	check(taken.call(shed) == ["shovel", "sprayer"], "the button takes it along")
	for i in 2:
		await click(middle(shed.hooks.rake))
	check(taken.call(shed) == ["rake", "sprayer"] and progress.seeds == 30, "and so does a second click")
	# by keys: back to the shovel, then down to a step
	await key(KEY_A)
	check(taken.call(shed) == ["rake", "sprayer"], "walking past changes nothing")
	await key(KEY_F)
	check(taken.call(shed) == ["shovel", "sprayer"] and progress.seeds == 30, "a press takes the shovel along")
	await key(KEY_S)
	check(focus() == shed.steps[0], "below it are its steps")
	await key(KEY_D)
	await key(KEY_F)
	check(progress.steps("shovel") == 0 and progress.seeds == 30 and shed._word == "First comes Flat Side.", "one after the other")
	await key(KEY_A)
	await key(KEY_F)
	check(progress.steps("shovel") == 1 and progress.seeds == 15 and taken.call(shed) == ["shovel", "sprayer"], "a press on the card buys the step")
	await key(KEY_F)
	check(progress.steps("shovel") == 1 and progress.seeds == 15, "once")
	await key(KEY_D)
	await key(KEY_F)
	check(progress.steps("shovel") == 1 and progress.seeds == 15 and shed._word.begins_with("Not enough seeds"), "not without the seeds")
	await wait(0.3)
	await picture("x_shed_poor")
	# by pad: the rake once more, and one of its steps
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_DPAD_RIGHT)
	await pad(JOY_BUTTON_A)
	check(taken.call(shed) == ["rake", "sprayer"], "the pad takes the rake along")
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	check(progress.steps("rake") == 1 and progress.seeds == 0, "and buys its first step with the last seeds")
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_DPAD_UP)
	check(focus() == shed.back, "above the tools is the way back")
	for i in 80:
		await key([KEY_A, KEY_D, KEY_S, KEY_W, KEY_TAB][randi() % 5])
		if focus() == null or focus().get_parent() != shed or not focus().visible:
			check(false, "the arrows stay in the shed")
			break
	# the hardcore shed is another one
	await click(middle(shed.shelves))
	check(progress.difficulty == "hardcore" and progress.seeds == 20 and not progress.owns("rake") and taken.call(shed) == ["shovel", "sprayer"], "the hardcore shed has its own tools and seeds")
	await wait(1.0)
	await picture("x_shed_hardcore")
	await click(middle(shed.hooks.rake))
	await click(middle(shed.hooks.rake))
	check(progress.owns("rake") and progress.seeds == 0, "one can buy there too")
	await click(middle(shed.shelves))
	check(progress.difficulty == "medium" and progress.steps("rake") == 1 and progress.steps("shovel") == 1 and progress.seeds == 0, "and the usual one is as it was")
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(title.screen == room and focus() == room.things.shed, "B leads back to the Greenhouse")
	await key(KEY_ESCAPE)
	await wait(0.2)
	check(Outfit.tools == {"hand": "rake", "back": "sprayer"} and title.outfit.has("wear_rake"), "and on the title he stands there with the rake")
	await picture("x_shed_title")
	title.queue_free()
	await wait(0.1)
	var again := Progress.new()
	again.path = MY_NORMAL
	again.hardcore_path = MY_HARDCORE
	again.load_file()
	check(again.carries("hand") == "rake" and again.steps("rake") == 1 and again.steps("shovel") == 1, "all of it is saved")
	# everything his; and what the count says once the deed is done
	Ledger._counts.fooled = 40
	Ledger._counts.scooped = 1500
	progress = new_progress()
	progress.seeds = 45
	shed = await show_alone(Shed.new(progress))
	await click(middle(shed.hooks.scythe))
	check(shed.button() == ["Buy for 30", "lit"], "forty fooled, and the scythe is for sale")
	await click(Shed.BUY.get_center())
	check(progress.carries("hand") == "scythe" and progress.seeds == 15, "the button buys it as well")
	await click(middle(shed.hooks.wheezer))
	await click(middle(shed.hooks.wheezer))
	check(not progress.owns("wheezer") and progress.seeds == 15, "with too few seeds nothing changes hands")
	for id: String in Tools.TOOLS:
		progress.tools[id] = Tools.TOOLS[id].steps.size()
	progress.seeds = 1284
	for i in 2:
		await click(middle(shed.hooks.wheezer))
	check(taken.call(shed) == ["scythe", "wheezer"] and progress.seeds == 1284, "one for the hand, one for the back")
	await wait(2.0)
	await picture("x_shed_full")
	shed.free()
	# while a run waits
	progress = new_progress()
	shed = await show_alone(Shed.new(progress, true))
	check(shed.shelves == null, "a run that waits keeps its shelves")
	progress.tools.rake = 0
	for press: int in 3:
		await click(middle(shed.hooks.rake))
	await click(middle(shed.steps[0]))
	await click(middle(shed.steps[0]))
	await click(middle(shed.hooks.trowel))
	await key(KEY_F)
	check(progress.seeds == 50 and progress.steps("rake") == 0 and taken.call(shed) == ["shovel", "sprayer"], "nothing is bought or changed meanwhile")
	await click(middle(shed.hooks.rake))
	await key(KEY_F)
	check(shed._word == "Finish the grave you are in first." and shed.button() == ["Take it", "dull"], "and it says why")
	await picture("x_shed_waiting")
	shed.queue_free()
	Ledger._counts.fooled = fooled
	Ledger._counts.scooped = scooped
	await wait(0.1)


## After a run the bench leads into the shed and back, on the usual shelves and on the hardcore ones; and the next grave has the tools.
func _shed_after() -> void:
	for difficulty: String in ["medium", "hardcore"]:
		var world := await dig_in(difficulty)
		var progress: RefCounted = world.progress
		var hud: Control = world.get_node("HudLayer/Hud")
		world.player.hurt(9999.0, null, "turnip")
		await until(func(): return hud.screen is Ending, 6.0)
		progress.seeds = 40  # hardcore has just lost its own
		await wait(1.0)
		await click(middle(hud.screen.planks[0]))
		var bench: Bench = hud.screen
		check(bench.shed != null and progress.difficulty == difficulty, difficulty + ": after a run the bench has a label for the shed")
		var side := [bench.digger, bench.shed, bench.wardrobe, bench.ledger, bench.back]
		for i in side.size():
			check(Rect2(0, 0, 1280, 720).encloses(side[i].get_global_rect()) and (side + bench.wares).slice(0, side.size()).all(func(other): return other == side[i] or not side[i].get_global_rect().grow(-1).intersects(other.get_global_rect())) and not side[i].get_global_rect().intersects(Bench.BUY), "%s has room of its own" % side[i].label)
		await wait(0.4)
		await picture("x_after_" + difficulty)
		bench.digger.grab_focus()
		await key(KEY_S)
		check(focus() == bench.shed, "below the way down is the shed")
		await key(KEY_D)
		check(focus() == bench.wardrobe, "right of it the wardrobe")
		await key(KEY_S)
		check(focus() == bench.back, "below that the way back")
		await pad(JOY_BUTTON_DPAD_LEFT)
		check(focus() == bench.ledger, "left of that the ledger")
		await pad(JOY_BUTTON_DPAD_UP)
		check(focus() == bench.shed, "and above it the shed again")
		await wait(0.3)
		await picture("x_after_%s_shed" % difficulty)
		await pad(JOY_BUTTON_A)
		var shed: Shed = bench.get_child(-1)
		check(shed.shelves == null and progress.difficulty == difficulty, "the shed stays with the shelves of that run")
		await pad(JOY_BUTTON_DPAD_RIGHT)
		await pad(JOY_BUTTON_A)
		check(progress.carries("hand") == "rake" and progress.seeds == 20, "the rake is bought with the pad")
		await key(KEY_R)
		await wait(0.2)
		check(world.over != "" and hud.screen == bench and is_instance_valid(shed), "the key for digging does nothing in there")
		await pad(JOY_BUTTON_B)
		await wait(2.5)
		check(hud.screen == bench and focus() == bench.shed and bench.digger.is_visible_in_tree() and roundi(bench._shown_seeds) == 20, "B leads back to the bench, which has counted the seeds again")
		await picture("x_after_%s_back" % difficulty)
		await click(middle(bench.shed))
		check(bench.get_child(-1) is Shed, "the mouse opens it too")
		await click(middle(bench.get_child(-1).back))
		await wait(0.1)
		check(focus() == bench.shed, "and Back closes it")
		await key(KEY_R)
		await wait(0.4)
		check(world.over == "" and hud.screen == null and world.player.held.id == "rake" and world.view.outfit.has("wear_rake"), "and he digs again, with the rake in his hand")
		world.free()
		paused = false


## What is written on the earth stays on it, clear of the button, and is never small.
func _shed_fits(shed: Control, what: String) -> void:
	var says: Dictionary = shed.words()
	var wide: float = Ink.width(says.title.to_upper(), 36, Ink.tall)
	check(Ink.width(says.state, 18) <= Shed.WRITING - 24.0 - wide, "%s: how things stand is written large enough" % what)
	check(Ink.width(says.text, 20) <= Shed.WRITING, "%s: what it does stands in one line" % what)
	if says.has("bad"):
		check(maxf(Ink.width(says.good, 19), Ink.width(says.bad, 19)) + 90.0 + Ink.width(Shed.DAILY, 18) < Shed.WRITING - 20.0, "%s: what it is good and bad for ends before the line on the Daily Grave" % what)
	check(Ink.width(shed.button()[0], 28, Ink.tall) < Shed.BUY.size.x - 100.0, "%s: the button holds its words" % what)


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


## What the four wares of 1.3 show in a grave: the crust beside the health, the flask with its button, and the plank that sends growths back.
func _wares_below() -> void:
	var world := await dig_in("medium")
	var player = world.player
	var hud: Control = world.get_node("HudLayer/Hud")
	for enemy in world.enemies:
		enemy.position = Vector2(-9000, -9000)
	var asks: int = hud._drawn[3].size()
	world.progress.bought.merge({"crust": 2, "flask": 3, "fall": 1, "fussy": 2}, true)
	player.crust = 18.0
	player.flask = 2
	player.mutations.assign(["claw", "lullaby"])
	player.relics.assign(["nail", "gourd"])
	await wait(0.5)
	await picture("x_below_hud")
	player.flask = 0
	player.crust = 0.0
	await wait(0.2)
	await picture("x_below_empty")
	check(hud._drawn[3].size() == asks and 0 in hud._drawn[3].slice(-3), "the list notices an empty flask")
	player.refusals = 2
	player._sprout()
	var first: Array = player.choices.duplicate()
	await wait(1.2)
	var screen = hud.screen
	check(screen is Sprouting and screen.back != null, "somebody fussy may send them back")
	await picture("x_fussy")
	await key(KEY_S)
	await key(KEY_D)
	check(focus() == screen.back, "down and right leads there")
	await wait(0.2)
	await picture("x_fussy_chosen")
	await key(KEY_ENTER)
	await wait(1.2)
	check(hud.screen is Sprouting and hud.screen != screen and hud.screen.cards.map(func(card): return card.id) == player.choices and paused and player.refusals == 1, "and there are three others")
	check(player.choices.all(func(id): return id not in first), "none of the old ones among them")
	await picture("x_fussy_again")
	await click(middle(hud.screen.back))
	await wait(1.2)
	check(player.refusals == 0 and hud.screen.back == null, "until there is no more to send back")
	await pad(JOY_BUTTON_DPAD_DOWN)
	check(focus() == hud.screen.leave, "then it is as it always was")
	await pad(JOY_BUTTON_A)
	await wait(1.2)
	check(hud.screen == null and not paused, "and the world goes on")
	await key(KEY_ESCAPE)
	await wait(0.2)
	await click(middle(hud.screen.planks.carry))
	for id: String in ["volunteers", "spare_coat", "fall"]:
		var cell: Control = hud.screen.cells.filter(func(one): return one.id == id)[0]
		await point(middle(cell))
		check(focus() == cell, "the mouse reads " + id)
		await wait(0.2)
		await picture("x_carry_" + id)
	var boxes: Array = hud.screen.cells.map(func(cell): return cell.get_rect().grow(-1))
	check(range(boxes.size()).all(func(i): return range(i).all(func(j): return not boxes[i].intersects(boxes[j]))) and boxes.all(func(box): return box.end.y < 458), "every one has its own place in the table")
	hud.screen.turn_to("controls")
	await wait(0.2)
	await picture("x_controls")
	paused = false
	world.free()


## Letters and digits as they are typed on a keyboard.
func type_in(text: String) -> void:
	for letter in text:
		var event := pressed_key(OS.find_keycode_from_string(letter.to_upper()))
		event.unicode = letter.unicode_at(0)
		await press(event)


func _asked(title: Control) -> Difficulty:
	return title.get_children().filter(func(child): return child is Difficulty)[0]


## Locked until the Count is beaten; then a number typed in is the land of the next grave, and of no other.
func _enter_seed() -> void:
	var had: float = Ledger._counts.get("beat_count", 0.0)
	Ledger._counts.erase("beat_count")
	var title := _open_title(new_progress())
	await wait(0.8)
	await key(KEY_ENTER)
	await wait(0.4)
	var asked := _asked(title)
	await key(KEY_S)
	check(focus() == asked.seed_tag, "below the graves is the seed")
	await wait(0.4)
	await picture("x_seed_locked")
	await key(KEY_ENTER)
	check(asked.get_child(-1).get_script() != SeedCard and Seeds.next == "", "and it is locked before the Count is beaten")
	await key(KEY_S)
	check(focus() == asked.back, "then the way back")
	await key(KEY_S)
	check(focus() == asked.stones.hardcore, "then a grave again")
	Ledger._counts.beat_count = 1.0
	await key(KEY_S)
	await wait(0.4)
	await picture("x_seed_open")
	await key(KEY_ENTER)
	await wait(0.3)
	var card: Control = asked.get_child(-1)
	check(card.get_script() == SeedCard and focus() == card.field, "once he is, it asks for a seed")
	await picture("x_seed_card")
	await key(KEY_ENTER)
	check(is_instance_valid(card) and Seeds.next == "", "nothing is no seed")
	await type_in("k7-qf 2m")
	check(card.field.text == "K7QF2M", "capitals and digits, and nothing else: " + card.field.text)
	await wait(0.3)
	await picture("x_seed_typed")
	check(asked.is_inside_tree() and title.screen == null, "and the letters do nothing else")
	await key(KEY_ENTER)
	await wait(0.3)
	check(Seeds.next == "K7QF2M" and focus() == asked.seed_tag and asked.seed_tag.label == "Seed K7QF2M", "Enter takes it, and the label says so: " + asked.seed_tag.label)
	await picture("x_seed_chosen")
	await key(KEY_ESCAPE)
	await wait(0.2)
	check(Seeds.next == "" and focus() == title.planks.dig, "whoever goes back has chosen nothing")
	await key(KEY_ENTER)  # now with a controller
	await wait(0.4)
	asked = _asked(title)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await wait(0.2)
	card = asked.get_child(-1)
	await pad(JOY_BUTTON_A)
	await wait(0.2)
	var board: Control = card.get_child(-1)
	check(board is Letters and focus() == board, "a controller gets a board")
	for button: JoyButton in [JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_A, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_A, JOY_BUTTON_A, JOY_BUTTON_X]:
		await pad(button)
	check(card.field.text == "BL", "it writes, goes round and takes back: " + card.field.text)
	await wait(0.2)
	await picture("x_seed_pad")
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_A)
	await wait(0.1)
	check(not is_instance_valid(board) and focus() == card.field, "Done puts it away")
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await wait(0.2)
	check(Seeds.next == "BL" and asked.seed_tag.label == "Seed BL", "and a controller gets its seed: " + asked.seed_tag.label)
	await click(middle(asked.seed_tag))  # and with the mouse
	await wait(0.2)
	card = asked.get_child(-1)
	check(card.get_script() == SeedCard and card.field.text == "BL", "it can be changed")
	await click(middle(card.any))
	await wait(0.2)
	check(Seeds.next == "" and asked.seed_tag.label == "Enter Seed", "or left to chance again")
	await click(middle(asked.seed_tag))
	await wait(0.2)
	card = asked.get_child(-1)
	await type_in("mildred1888w")
	await click(middle(card.use))
	await wait(0.2)
	await click(middle(asked.stones.easy) + Vector2(0, 60))
	await until(func(): return current_scene != null and current_scene.name == "World", 10.0)
	await wait(0.5)
	var world: Node2D = current_scene
	check(world.seed_text == "MILDRED1888W" and Seeds.next == "", "the run is dug from it: " + world.seed_text)
	var tiles := var_to_bytes(world.level.tiles)
	var hud: Control = world.get_node("HudLayer/Hud")
	await key(KEY_ESCAPE)
	await wait(0.3)
	check(hud.screen.below == "Seed MILDRED1888W", "the pause screen says it: " + hud.screen.below)
	await picture("x_seed_paused")
	await key(KEY_ESCAPE)
	world.time_above = 2580.0  # as if there had been worlds above this one
	world.finish("lost")
	await until(func(): return hud.screen != null, 12.0)
	await wait(3.0)
	check(hud.screen != null and hud.screen.run.facts[-1][1] == "MILDRED1888W", "and so does the paper at the end")
	check(hud.screen.run.facts[0][1].begins_with("43:") and hud.screen.run.time > 2580.0, "which counts the time of all worlds: " + hud.screen.run.facts[0][1])
	await picture("x_seed_lost")
	await key(KEY_R)
	await until(func(): return hud.screen == null, 10.0)
	await wait(0.3)
	check(world.seed_text.length() == 6 and var_to_bytes(world.level.tiles) != tiles, "the next grave is another one")
	Seeds.next = "MILDRED1888W"
	world.start()
	check(world.seed_text == "MILDRED1888W" and var_to_bytes(world.level.tiles) == tiles, "and the same seed digs the same land")
	world.free()
	Ledger._counts.beat_count = had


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
			if card[0] == "shovel":
				for says: String in HowTo.SWINGS.values():
					check(Ink.plain.get_multiline_string_size(says, HORIZONTAL_ALIGNMENT_LEFT, HowTo.PHOTO.size.x, 22).y < 122.0, "and so does: " + says)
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
	await click(middle(title.planks.extras))
	var extras: Control = focus().get_parent()
	await click(middle(extras.planks.how_to))
	await wait(0.3)
	check(extras.get_child(-1) is HowTo and extras.get_child(-1).back.label == "Close", "the title has it for good")
	await pad(JOY_BUTTON_B)
	await wait(0.1)
	check(focus() == extras.planks.how_to, "and takes you back")
	title.free()
	Ledger._counts = kept


## Wipe Player Data, with real keys and the mouse, from the title's settings.
func _wipe() -> void:
	var before: String = Fights.path
	Fights.path = "user://test_wipe_ui_%d.jsonl" % OS.get_process_id()
	Fights.add({"boss": "duke", "result": "won", "seconds": 70.5})
	Ledger.name_him("Ida")
	var progress := new_progress()
	var title := _open_title(progress)
	await wait(1.0)
	await click(middle(title.planks.settings))
	await click(middle(title.screen.tabs.save))
	await wait(0.2)
	await picture("x_wipe_page")
	var button: Control = title.screen.lines.save[0]
	await click(middle(button))
	var card: Control = title.screen.get_child(-1)
	check(card is Book.WipeCard and focus() == card.no, "it asks first, and stands on No")
	await wait(0.2)
	await picture("x_wipe_once")
	await key(KEY_ESCAPE)
	check(title.screen is Book and focus() == button and progress.seeds > 0, "Escape changes nothing")
	await click(middle(button))
	card = title.screen.get_child(-1)
	var at := middle(card.yes)
	await click(at)
	check(card.asked == 2 and focus() == card.no and progress.seeds > 0, "it asks twice, and stands on No again")
	await wait(0.2)
	await picture("x_wipe_twice")
	await click(at)
	check(not is_instance_valid(card) or card.is_queued_for_deletion(), "a second click on the same spot is a No")
	check(progress.seeds > 0 and FileAccess.file_exists(MY_NORMAL), "and nothing is gone")
	await click(middle(button))
	card = title.screen.get_child(-1)
	var hands := [FileAccess.open(MY_HARDCORE, FileAccess.READ)]
	await click(middle(card.yes))
	await click(middle(card.yes))
	check(card.failed and progress.seeds > 0 and Ledger.called == "Ida", "another program holds it: it says so, and nothing is gone")
	await wait(0.2)
	await picture("x_wipe_held")
	hands.clear()
	await click(middle(card.yes))
	await wait(1.4)
	check(not is_instance_valid(title) and current_scene != null and current_scene.progress == progress, "wiped, the title opens anew")
	check(progress.seeds == 0 and progress.keys.is_empty() and Ledger.count("deaths") == 0 and Ledger.called == "" and Fights.last().is_empty(), "with nothing in it")
	check(current_scene.get_children().any(func(child): return child.is_in_group("over")), "and it asks for a name, as on the first day")
	await picture("x_wipe_after")
	current_scene.queue_free()
	await wait(0.1)
	# where there is a run to lose it only says where to go
	var book := Book.new("Settings", {"settings": "Settings", "controls": "Controls", "close": "Back"}, "settings")
	await show_alone(book)
	await click(middle(book.tabs.save))
	await click(middle(book.lines.save[0]))
	check(not book.get_child(-1).is_in_group("over") and "title" in book._said, "in a run nothing can be wiped: " + book._said)
	await wait(0.2)
	await picture("x_wipe_in_a_run")
	book.queue_free()
	for file: String in [MY_NORMAL, MY_HARDCORE, MY_LEDGER, Fights.path]:
		for end: String in ["", ".new", ".wiped", ".wiped.new"]:
			DirAccess.remove_absolute(file + end)
	Fights.path = before
	Fights.forget()
	Ledger.open(MY_LEDGER)
	Ledger.name_him("")
	_counts()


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
		check(here.size() >= (1 if tab == "save" else 4) and here.all(func(line): return line.position.y + line.size.y <= 594.0 and line.position.x + line.size.x <= 1144.0), "%s fits on its page" % tab)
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
	check(Settings.now.swing == "mouse", "the shovel swings at the mouse until you say otherwise")
	for i in 3:
		await key(KEY_DOWN)
	check(focus().label == "Shovel swings", "how it swings stands below: " + focus().label)
	await key(KEY_RIGHT)
	check(Settings.now.swing == "walk", "it can be the way he walks")
	await picture("x_settings_swing")
	Settings.now = Settings.DEFAULTS.duplicate()
	Settings.open(file)
	check(Settings.now.swing == "walk", "and that is kept")
	var saved: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
	var older := saved.duplicate()
	older.erase("swing")
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(older))
	Settings.open(file)
	check(Settings.now.swing == "mouse" and Settings.now.play_dead == "press", "settings from before that know nothing of it: at the mouse, and the rest stays")
	Settings.change("swing", "walk")
	await key(KEY_LEFT)
	check(Settings.now.swing == "mouse", "and back")
	for i in 3:
		await key(KEY_UP)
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
	write(file, {"buttons": {"keys": Keys.DEFAULTS["keys"].merged({"turn_back": "C"}, true), "pad": Keys.DEFAULTS.pad}})
	Settings.open(file)
	check(Keys.chosen["keys"].turn_back == "Alt", "C to turn the view back becomes Alt")
	Keys.put("keys", "turn_back", "C")
	Settings.save_file()
	Settings.open(file)
	check(Keys.chosen["keys"].turn_back == "C", "but whoever wants C keeps it")
	Keys.reset("keys")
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
	player.tea = 0.4
	await tap.call("spray")
	check(player.spraying, "so does spraying")
	await wait(1.0)
	check(not player.spraying and player.tea == 0.0 and player.pack.rotten == 12.0, "until the tank is dry")
	player.tea = 2.0
	await wait(0.2)
	check(not player.spraying, "and fresh tea does not start it again")
	# clicking away
	Settings.now.pause_away = true
	await tap.call("play_dead")
	root.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await wait(0.2)
	check(paused and hud.screen is Book and hud.screen.is_inside_tree() and hud.screen.is_visible_in_tree(), "clicking away pauses, and the page is there to go on from")
	root.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await key(KEY_ESCAPE)
	await wait(0.2)
	check(not paused and hud.screen == null and player.lying, "once, and everything is as it was")
	Settings.now.pause_away = false
	root.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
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
	var page := func() -> Texture2D: return world.view._sheet("grab_widow")[0]  # a drawing for good, whoever else becomes a model
	var small_pages := func() -> bool: return page.call().resource_path.begins_with("res://art/small/")
	check(picture_of.small == null and paper.get_parent() == world and not small_pages.call(), "High is the picture as it always was")
	var whole: Vector2 = page.call().get_size()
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
		check(whole == page.call().get_size() or preset == "low", "and they are whole")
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
	check(view.outfit.all(func(id): return view.sheets.has(id) or Model.has(id)) and not view.sheets.has("undertaker")
		and view.sheets.keys().all(func(id): return not id.begins_with("wear_") or id in view.outfit), "and only those are loaded")
	await wait(0.3)
	Ledger.wearing = {"hat": "nest"}
	root.remove_child(world)
	root.add_child(world)
	check(view.outfit == ["undertaker_bare", "wear_coat", "wear_nest", "wear_shovel"] and not view.sheets.has("wear_halo"), "changed in the title, he comes back changed")
	var four: Array[String] = ["bare", "coat", "hat", "shovel"]
	var orders := {"bare": {"order": ["0123", "3210"]}, "rake": {"order": ["1111"], "back": ["1234"]}, "wheezer": {"back": ["1144"]}}
	check(Outfit.in_order(four, {}, 2, 1) == four and Outfit.in_order(four, orders, 1, 0) == ["bare", "coat", "shovel", "hat"]
		and Outfit.in_order(four, orders, 2, 0) == ["bare", "hat", "shovel", "coat"] and Outfit.in_order(four, orders, 0, 1) == ["bare", "shovel", "coat", "hat"], "every frame says what lies over what")
	check(Outfit.in_order(["bare", "coat", "hat", "rake", "wheezer"] as Array[String], orders, 2, 0) == ["bare", "coat", "rake", "wheezer", "hat"]
		and Outfit.in_order(["bare", "coat", "hat", "shovel", "wheezer"] as Array[String], orders, 0, 0) == ["bare", "wheezer", "coat", "hat", "shovel"], "and for every tool in its own way")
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
	var people: Array = credits.lines.filter(func(line): return line.has("person"))
	check(people.size() == 30 and Credits.GROUPS.all(func(group): return not group[1].is_empty()), "30 names in %d groups, none of them empty" % Credits.GROUPS.size())
	var beside: Array = people.filter(func(line): return line.person[3] not in ["", "gerald"])
	check(beside.filter(func(line): return line.person[3] == "terrys")[0].side == 1, "Big Terry hangs in from the right")
	var reach := func(line: Dictionary) -> Rect2:
		var size: Vector2 = Ink.picture("x_gag_" + line.person[3]).get_size() / 2.0 * Credits.shrunk(line.person[3]) + Vector2(32, 26)
		var middle := Vector2(104 if line.side == 0 else 1176, line.y + 34.0)
		if line.person[3] == "terrys":
			middle.x = 1280.0 - size.x / 2.0 + 16.0
		return Rect2(middle - size / 2.0, size)
	for i in beside.size():
		var hole: Rect2 = reach.call(beside[i])
		check(beside.slice(i + 1).all(func(other): return not hole.intersects(reach.call(other))), "%s touches nobody else" % beside[i].person[1])
	var written := []
	for line: Dictionary in people:
		var wide: float = 640.0 if line.x == 640.0 else Credits.COLUMN
		var name_size := Ink.fitting(line.person[1], wide, 38, Ink.tall)
		var word_size := Ink.fitting(line.person[2], wide, 21)
		check(name_size >= 30 and word_size >= 19 and Ink.width(line.person[0], 21) <= wide, "%s fits into the column in one line" % line.person[1])
		var half := maxf(Ink.width(line.person[1], name_size, Ink.tall), maxf(Ink.width(line.person[2], word_size), Ink.width(line.person[0], 21))) / 2.0
		var words := Rect2(line.x - half, line.y - 20.0, half * 2.0, 100.0)
		check(words.position.x >= 244.0 and words.end.x <= 1036.0, "and stays clear of the walls")
		check(written.all(func(other): return not words.intersects(other)), "and of the others")
		written.append(words)
	for line: Dictionary in credits.lines:
		if line.has("head"):
			var head := Rect2(640.0 - Ink.width(line.head, Credits.LARGE, Ink.tall) / 2.0, line.y - 16.0, Ink.width(line.head, Credits.LARGE, Ink.tall), 62.0)
			check(head.size.x < 560.0 and written.all(func(other): return not head.intersects(other)), "%s stands alone" % line.head)
	check(people[-1].person[3] == "gerald" and people[-1].y + 90.0 < credits.tunnel - 236.0, "Gerald walks below his name, not over it")
	var steps := range(0, 680).map(func(i): return credits.down((i + 1) * 0.1) - credits.down(i * 0.1))
	check(steps.min() >= 0.0 and steps.max() <= 9.0, "the roll never jumps (at most %.0f pixels a second)" % (steps.max() * 10.0))
	check(is_equal_approx(credits.down(Credits.REST), credits.bottom - 350.0) and credits.down(Credits.REST - 0.1) < credits.bottom - 350.0, "the last line stands when the band falls over")
	check(absf(-130.0 + (600.0 - credits.tunnel + credits.down(48.0)) * 2.7) < 40.0, "Gerald comes in when his music does, in the 48th second")
	check(load("res://sound/music_credits.ogg").get_length() >= whole, "and there is music to the end")
	for i in 14:
		credits.clock = 1.0 + (whole - 5.5) * i / 13.0
		await wait(0.1)
		await picture("x_credits_%02d" % i)
	var before: float = credits.clock - 10.0
	credits.clock = before
	await process_frame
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
	Sound.off = false
	credits = await show_alone(Credits.new())
	credits.leave.connect(func(): left[0] += 1)
	check(Sound._tracks.music == "music_credits", "they have their music")
	for who: String in ["phil", "artie", "paige", "noah", "lolly", "drew", "bill", "mark", "anna", "vandal", "mailbox", "bones"]:
		var line: Dictionary = credits.lines.filter(func(one): return one.has("person") and one.person[3] == who)[0]
		credits.clock = credits.when(line.y - 300.0)
		await wait(0.1)
		await picture("x_credits_" + who)
	credits.clock = whole - 0.1
	await wait(0.5)
	check(left[0] == 2 and Sound._tracks.music == "music_encore", "the encore comes after the last line, not before")
	await until(func(): return left[0] > 2, Credits.ENCORE - 1.0)
	check(left[0] == 2, "and is played to the end")
	await until(func(): return left[0] > 2, 1.5)
	check(left[0] == 3, "and then it is over")
	credits.queue_free()
	await _credits_again()
	Sound.off = true


## Holds a key, a button or the stick for a while.
func hold_down(event: InputEvent, seconds: float) -> void:
	Input.parse_input_event(event)
	await wait(seconds)
	var up: InputEvent = event.duplicate()
	if up is InputEventJoypadMotion:
		up.axis_value = 0.0
	else:
		up.pressed = false
	Input.parse_input_event(up)
	await process_frame


func wheel(turns: int) -> void:
	for i in absi(turns):
		for down: bool in [true, false]:
			var event := InputEventMouseButton.new()
			event.button_index = MOUSE_BUTTON_WHEEL_DOWN if turns > 0 else MOUSE_BUTTON_WHEEL_UP
			event.pressed = down
			event.position = Vector2(640, 300)
			event.global_position = event.position
			Input.parse_input_event(event)
		await process_frame


func pressed_key(code: Key) -> InputEventKey:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = true
	return event


func pressed_pad(button: JoyButton) -> InputEventJoypadButton:
	var event := InputEventJoypadButton.new()
	event.button_index = button
	event.pressed = true
	return event


func pushed_stick(way: float) -> InputEventJoypadMotion:
	var event := InputEventJoypadMotion.new()
	event.axis = JOY_AXIS_LEFT_Y
	event.axis_value = way
	return event


## Going back up to see something again.
func _credits_again() -> void:
	var left := [0]
	var credits: Control = await show_alone(Credits.new())
	credits.leave.connect(func(): left[0] += 1)
	var deepest: float = credits.bottom - 350.0
	for deep in range(0, int(deepest), 50):
		if absf(credits.down(credits.when(deep)) - deep) > 0.1:
			check(false, "every depth has its time (%d)" % deep)
	# in the middle, with everything there is to scroll with
	for how: Array in [["wheel up", null, -1], ["wheel down", null, 1], ["Up", pressed_key(KEY_UP), -1], ["Down", pressed_key(KEY_DOWN), 1], ["W", pressed_key(KEY_W), -1], ["S", pressed_key(KEY_S), 1],
			["Page Up", pressed_key(KEY_PAGEUP), -1], ["Page Down", pressed_key(KEY_PAGEDOWN), 1], ["the stick up", pushed_stick(-1.0), -1], ["the stick down", pushed_stick(1.0), 1],
			["the d-pad up", pressed_pad(JOY_BUTTON_DPAD_UP), -1], ["the d-pad down", pressed_pad(JOY_BUTTON_DPAD_DOWN), 1]]:
		credits._looking = 0.0
		credits.clock = 30.0
		await wait(0.05)
		var from: float = credits.way
		var most := [0.0, from]
		var watch := func(): most[0] = maxf(most[0], absf(credits.way - most[1])); most[1] = credits.way
		process_frame.connect(watch)
		if how[1] == null:
			await wheel(how[2] * 3)
		else:
			await hold_down(how[1], 0.5)
		await wait(0.5)
		process_frame.disconnect(watch)
		var there: float = credits.way
		check((there - from) * how[2] > 150.0 and most[0] < 100.0 and not credits._hurried, "%s scrolls (%d), and smoothly (at most %d in a frame)" % [how[0], there - from, most[0]])
		if how[2] < 0 and how[0] in ["Up", "the stick up"]:
			await picture("x_credits_scroll_" + ("pad" if Ink.on_pad else "keys"))
	await wait(0.4)
	var stood: float = credits.way
	await wait(1.4)
	check(absf(credits.way - stood) < 1.0, "it waits while somebody looks")
	await wait(1.3)
	check(credits.way > stood + 20.0 and credits.way < stood + 120.0, "and goes on by itself after three seconds, from there")
	# top and bottom
	credits.clock = 5.0
	await process_frame
	await hold_down(pressed_key(KEY_UP), 1.5)
	check(credits.way >= 0.0 and credits.way < 1.0, "nothing is above the beginning")
	await picture("x_credits_top")
	await wait(3.6)
	check(credits.way > 5.0 and credits.way < 150.0, "and from there it sets off again")
	var lowest := [0.0]
	var watch_low := func(): lowest[0] = maxf(lowest[0], credits.way)
	process_frame.connect(watch_low)
	for i in 14:
		await hold_down(pressed_key(KEY_PAGEDOWN), 0.05)
	await wait(1.0)
	check(lowest[0] <= deepest and credits.way > deepest - 1.0, "nothing is below the last line")
	for i in 5:
		await wait(2.0)
		await wheel(1)
	check(left[0] == 0 and Sound._tracks.music == "music_credits", "it does not close, nor play the encore, while somebody still scrolls")
	await hold_down(pressed_key(KEY_UP), 1.0)
	await wait(0.3)
	check(credits.way < deepest - 300.0, "from the last line it goes back up")
	process_frame.disconnect(watch_low)
	# Gerald, both ways
	for up: bool in [false, true]:
		credits._looking = 0.0
		credits.clock = credits.when(credits.tunnel - 360.0)
		await process_frame
		await wheel(-2 if up else 1)
		await wait(0.12)
		check(credits._back == up, "Gerald looks where he is going")
		await picture("x_credits_gerald_" + ("up" if up else "down"))
	# the encore: for whoever scrolled but never hurried, once, and the band comes back for whoever goes up again
	await until(func(): return Sound._tracks.music == "music_encore", 40.0)
	check(Sound._tracks.music == "music_encore" and left[0] == 0 and not credits._hurried, "whoever only scrolled gets the encore")
	await wait(1.0)
	await hold_down(pressed_pad(JOY_BUTTON_DPAD_UP), 1.6)
	check(Sound._tracks.music == "music_credits" and left[0] == 0, "going up during it brings the band back")
	var bands := [0]
	for i in 60:
		await process_frame
		bands[0] = maxi(bands[0], Sound._hub.decks.filter(func(deck): return deck.kind == "music").size())
	check(bands[0] == 1, "one band at a time")
	var encores := [0, "music_credits"]
	var count := func():
		if Sound._tracks.music != encores[1]:
			encores[1] = Sound._tracks.music
			encores[0] += 1
	process_frame.connect(count)
	await until(func(): return left[0] > 0, 40.0)
	process_frame.disconnect(count)
	check(left[0] == 1 and encores[0] == 0, "the encore comes once, and then it ends")
	credits.queue_free()
	# the record: put back by whole bars, and the roll makes up the rest
	credits = await show_alone(Credits.new())
	for by: float in [-9.0, -4.0, 3.0, 11.0]:
		credits.clock = 34.0
		await process_frame
		Sound.skip(34.0 + by - Sound.needle())
		var was: float = Sound.needle()
		credits._loose = true
		credits._calm = 1.0
		credits._set_needle()
		var bars: float = (Sound.needle() - was) / Credits.BAR
		check(absf(bars - roundf(bars)) < 0.02 and absf(Sound.needle() - credits.clock - credits._late) < 0.05 and absf(credits._late) <= Credits.BAR / 2.0 + 0.01 and credits._making_up < 0.45, "%+.0f seconds apart: %.1f bars, and %.2f seconds to make up" % [by, bars, credits._late])
	# faster goes on at once, and skip skips
	await wheel(-3)
	await wait(0.3)
	stood = credits.way
	await hold_down(pressed_key(KEY_F), 0.5)
	check(credits.way > stood + 150.0 and credits._looking <= 0.0, "faster goes on at once")
	credits.leave.connect(func(): left[0] += 1)
	Input.parse_input_event(pressed_key(KEY_UP))
	await wait(0.2)
	await key(KEY_ESCAPE)
	check(left[0] == 2, "skip works while somebody scrolls")
	await hold_down(pressed_key(KEY_UP), 0.0)
	credits.queue_free()


## In real time, without --fixed-fps: whether the roll and the record end together after somebody has looked round. By name only.
func _credits_music() -> void:
	Sound.off = false
	var credits: Control = await show_alone(Credits.new())
	credits.clock = 49.0
	Sound.skip(49.0 - Sound.needle())
	var most := [0]
	var watch := func(): most[0] = maxi(most[0], Sound._hub.decks.filter(func(deck): return deck.kind == "music").size() if is_instance_valid(Sound._hub) else 0)
	process_frame.connect(watch)
	await create_timer(2.0).timeout
	print("before: roll %.2f, record %.2f" % [credits.clock, Sound.needle()])
	for i in 3:
		await hold_down(pressed_key(KEY_PAGEUP), 0.05)
	await create_timer(5.0).timeout
	var rests := [-1.0]
	while credits.clock < Credits.REST:
		if int(credits.time * 60.0) % 300 == 0:
			print("roll %.2f, record %.2f, to make up %.2f" % [credits.clock, Sound.needle(), credits._late])
		await process_frame
	rests[0] = Sound.needle()
	check(absf(rests[0] - Credits.REST) < 0.12, "the band falls over as the last line comes to rest (%.2f)" % rests[0])
	process_frame.disconnect(watch)  # the last chord still rings when the encore begins, with two beats of nothing
	while not credits._encore:
		await process_frame
	await create_timer(2.0).timeout
	await wheel(-6)
	process_frame.connect(watch)
	await create_timer(1.0).timeout
	check(Sound._tracks.music == "music_credits" and Sound.needle() > 1.0, "the band is back (%.2f, roll %.2f)" % [Sound.needle(), credits.clock])
	while credits.clock < Credits.REST:
		await process_frame
	check(absf(Sound.needle() - Credits.REST) < 0.12, "and falls over on time again (%.2f)" % Sound.needle())
	process_frame.disconnect(watch)
	check(most[0] == 1, "one band at a time (%d)" % most[0])
	credits.queue_free()
	Sound.off = true


func _timelapse() -> void:
	var reel: Control = await show_alone(Timelapse.new())
	var left := [0]
	reel.leave.connect(func(): left[0] += 1)
	var whole: float = reel.lasts()
	check(whole >= 45.0 and whole <= 60.0 and Timelapse.STAY >= 2.5 and Ledger.pages.is_empty(), "the timelapse takes 45 to 60 seconds (%.1f), and every find stays long enough" % whole)
	var quotes := FileAccess.get_file_as_string("res://making_of/timeline.md").replace("\n", " ")
	for one: Dictionary in Timelapse.LAYERS:
		check(not one.has("quote") or one.quote in quotes, "word for word: " + one.get("quote", "-"))
		check(one.finds.all(func(find): return reel._finds.has(find[0])), "and its pictures are there")
	await wait(1.0)
	await picture("x_dug_00")
	for i in Timelapse.LAYERS.size():
		reel.clock = reel.starts[i] + Timelapse.CUT + 0.6
		await wait(0.1)
		await picture("x_dug_%02d" % (i + 1))
	for k in 4:
		reel.clock = reel.starts[3] + Timelapse.CUT * [0.18, 0.32, 0.5, 0.75][k]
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

	# The torn pages: some, and all of them.
	for some: int in [4, Pages.PAGES.size()]:
		Ledger.pages.assign(Pages.PAGES.keys().filter(func(id): return some > 4 or id in ["tea", "count", "hanging", "heads"]))
		reel = await show_alone(Timelapse.new())
		check(absf(reel.lasts() - whole - some * Timelapse.LOOK) < 0.01, "%d torn pages: %.1f seconds" % [some, reel.lasts()])
		var wall: float = reel.starts[Timelapse.LAYERS.size() - 2] + Timelapse.CUT
		reel.clock = wall + 0.5
		await wait(0.1)
		await picture("x_dug_pages_%d" % some)
		for k in some:
			reel.clock = wall + 1.0 + (k + 0.5) * Timelapse.LOOK
			await process_frame
			await process_frame
			await picture("x_dug_pages_%d_%02d" % [some, k])
		reel.queue_free()
	Ledger.pages.clear()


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
		reels[0].clock = reels[0].lasts() - 0.1
		await wait(0.3)
		reels[0]._encored = reels[0].ENCORE - 0.5  # which keeps its own time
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
	await wait(world.ABYSS_OPEN + 0.1)
	Bot.look_down(world)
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
		await wait(world.ABYSS_OPEN + 0.1)
		Bot.look_down(world)
		await wait(2.7)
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


## The losing screen in every hat and coat there is, dead and given up, and six times as somebody might really lie there.
func _buried() -> void:
	var of := func(slot: String) -> Array: return Ledger.TREATS.keys().filter(func(id): return Ledger.TREATS[id].slot == slot)
	var hats: Array = of.call("hat")
	var coats: Array = of.call("coat")
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://ui/pictures/z_places.json"))
	check(Outfit.lying_layers({}, false) == ["lying"] and Outfit.lying_layers({}, true) == ["lying_awake"] and Outfit.lying_layers({"shovel": "parasol"}, false) == ["lying"], "in his own clothes he lies there as always")
	check("ui/pictures/z_places.json" in read("res://export_presets.cfg"), "the exported game knows where the pieces lie")
	for hat: String in hats + [""]:
		for coat: String in coats + [""]:
			for awake in [false, true]:
				var wearing := {}
				if hat != "":
					wearing.hat = hat
				if coat != "":
					wearing.coat = coat
				var layers: Array[String] = Outfit.lying_layers(wearing, awake)
				check(layers.all(func(id): return Ink.picture(id) != null and (wearing.is_empty() or places.has(id.trim_prefix("z_")))), "%s and %s can be buried" % [hat, coat])
				check(wearing.values().all(func(id): return "z_" + id in layers) and ("z_awake" in layers or "lying_awake" in layers) == awake, "and are")
	var facts := [["Time below", "4:12"], ["Growths", "3"], ["Killed by", "the ground"]]
	var shots := []
	for i in maxi(hats.size(), coats.size()):
		shots.append(["all_%d" % i, hats[i % hats.size()], coats[i % coats.size()], i % 2 == 1, "turnip", "rotten"])
	shots.append_array([["0_shroud", "nightcap", "shroud", false, "widow", "rotten"], ["1_tall", "count_topper", "groom_tails", false, "count", "burrow"], ["2_gave_up", "halo", "skeleton_suit", true, "", "bloom"],
		["3_wide", "bee_bonnet", "patchwork", false, "wasp", "rotten"], ["4_uniform", "iron_cap", "dress_uniform", false, "morell", "bloom"], ["5_husk", "", "pumpkin_husk", false, "duke", "burrow"], ["6_own", "", "", false, "turnip", "rotten"]])
	for shot: Array in shots:
		Ledger.wearing = {}
		for i in 2:
			if shot[1 + i] != "":
				Ledger.wearing[["hat", "coat"][i]] = shot[1 + i]
		var ending: Control = await show_alone(Ending.new({"gave_up": shot[3], "killer": shot[4], "line": "I was lying down anyway.", "number": 7, "difficulty": "medium", "seeds": 14, "headline": "Hole filled at last", "facts": facts, "hook": "3 more seeds buy the Whetted Shovel at the potting bench.", "family": shot[5], "spend": false}))
		ending.clock = 4.0
		await wait(0.1)
		await picture("x_buried_" + shot[0])
		ending.free()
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
						current_scene.planks.greenhouse.grab_focus()
						await key(KEY_ENTER)
						current_scene.screen.things.wardrobe.grab_focus()
						await key(KEY_ENTER)
						await wait(0.6)
						await picture("x_quit_wardrobe")
						await key(KEY_ESCAPE)
						await key(KEY_ESCAPE)
						await wait(0.3)
					current_scene.planks.dig.grab_focus()
					await key(KEY_ENTER)
					await wait(1.0)
					check(world.is_inside_tree() and paused and hud.screen != null and once.call(), story + "his grave comes back, still paused")
					await key(KEY_ESCAPE)
					await until(func(): return hud.is_inside_tree() and is_down(world), 14.0)
					await wait(0.5)
					check(world.over == "descended", story + "back in the grave he is pulled down")
				"close":
					hud.close()
					check(world.over in ["", "descended"] and Ledger.count("deaths") == 0, story + "closing the game is no death")
				"down":
					await wait(1.5)
					await picture("x_quit_tag_" + difficulty)
					await until(func(): return is_down(world), 14.0)
					await wait(0.5)
					check(Ledger.count("runs") == 1 and Ledger.count("deaths") == 0, story + "one run, no death")
					check(hud.screen != null and hud.screen.run.get("difficulty") == difficulty, story + "the paper says how hard it was")
					world.go_down()
					await wait(0.3)
				"won":
					await until(func(): return hud.screen != null and hud.screen.get_script() == Won, 12.0)
					check(hud.screen != null and hud.screen.get_script() == Won and Ledger.count("runs") == 1 and hud.screen.run.difficulty == difficulty, story + "the last page, and how hard it was")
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
				if level.tile_at(tile) == level.CRACKED and tile != level.portrait.get("door"):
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
		world.earn_seal()
		earned.call("merchant", "and a wax seal has seeds in it")
	for boss: String in Portraits.PICTURES:
		nearly.call(Portraits.PICTURES[boss].treat)
		world.things.append({"kind": "portrait", "id": boss, "pos": player.position})
		await wait(0.1)
		earned.call(Portraits.PICTURES[boss].treat, "the picture of " + boss)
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
