extends SceneTree
## Rule checks, in one empty cave unless a check needs a real grotto. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/test_rules.gd [-- _duke _descent, for only those groups]

const Bot := preload("res://tests/bot.gd")
const Rescue := preload("res://rescue.gd")
const Tools := preload("res://tools.gd")
const Seeds := preload("res://seeds.gd")
const Portraits := preload("res://portraits.gd")
const Level := preload("res://level.gd")
const Content := preload("res://content.gd")
const Progress := preload("res://progress.gd")
const OLD_FILE := "user://test_old_shelves.json"
const OLD_HARD := "user://test_old_shelves_hard.json"
const View := preload("res://view.gd")
const Ledger := preload("res://ledger.gd")
const Settings := preload("res://ui/settings.gd")
const Sound := preload("res://sound.gd")

var save := "user://test_progress_%d.json" % OS.get_process_id()  # several test runs at once share user://
var world: Node2D
var player: Node2D
var failures := 0
var passed := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	world = Bot.open(self)
	world.hide()
	await physics_frame
	for group in [_buttons, _directions, _turning, _light, _hidden_places, _facing, _playing_dead, _enemies, _gives_up, _shovel_and_compost, _overfull, _full_jar, _spray_and_dash, _effects,
			_rotten, _bloom, _burrow, _relics, _pots_and_jars, _gates_and_walls, _choices, _two_spots, _power_ups, _gourd, _synergies, _repairs, _pairs, _old_shelves, _hazards, _vigil, _ambush, _guards, _sick, _tiers, _threat, _cards_tell_the_truth, _limits, _beetle, _duke, _boss_health, _catacombs, _barracks, _heap, _rescue, _saved_and_rescued, _blame, _only_the_shovel, _descent, _farewell, _boss_words, _gerald, _gerald_alone, _left_over, _scouts, _daily, _ledger, _diary, _name, _wipe, _layers, _stones, _pages, _portraits, _evening, _difficulty, _spares, _endings, _bench, _shed, _found_trowel, _shovel_steps, _rake, _scythe, _trowel, _sprayer_steps, _wheezer,
			_lures, _growths_13, _relics_13, _wares_13, _offers_13, _pairs_13, _seeds, _two_tanks]:
		var asked := OS.get_cmdline_user_args()
		if asked.is_empty() or group.get_method() in asked:
			await group.call()
	Bot.release_all()
	if FileAccess.file_exists(save):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save))
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d RULE CHECKS PASSED" % passed)
	quit(1 if failures else 0)


const Strength := preload("res://strength.gd")
var picks := true  # takes whatever growth is on offer


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failures += 1
		print("FAIL  " + what)


func near(value: float, wanted: float, slack := 0.5) -> bool:
	return absf(value - wanted) <= slack


func fresh(run_seed := 7, arena := true) -> void:
	Bot.release_all()
	await frames(2)
	world.start(run_seed, arena)
	player = world.player


func frames(count: int) -> void:
	for i in count:
		await physics_frame
		if picks and player != null:
			Bot.pick(world)


func seconds(time: float) -> void:
	await frames(roundi(time * 60.0))


func hold(action: String, time: float) -> void:
	Input.action_press(action)
	await seconds(time)
	Input.action_release(action)
	await frames(1)


## An enemy that stands still and does nothing until told otherwise.
func dummy(kind: String, offset: Vector2) -> Node2D:
	var enemy = world.spawn(kind, player.position + offset)
	enemy.recover_left = 1000.0
	return enemy


## Sends device events, not actions, so a wrong button mapping shows up here.
func _buttons() -> void:
	await fresh()
	var keys := {"left": KEY_A, "right": KEY_D, "up": KEY_W, "down": KEY_S, "dash": KEY_SPACE, "scoop": KEY_E, "use": KEY_F, "throw": KEY_Q, "drink": KEY_C, "play_dead": KEY_SHIFT, "restart": KEY_R, "turn": KEY_CTRL, "turn_back": KEY_ALT}
	var mouse := {"shovel": MOUSE_BUTTON_LEFT, "spray": MOUSE_BUTTON_RIGHT}
	var pads := {"dash": JOY_BUTTON_A, "use": JOY_BUTTON_X, "throw": JOY_BUTTON_Y, "drink": JOY_BUTTON_B, "spray": JOY_BUTTON_RIGHT_SHOULDER, "scoop": JOY_BUTTON_LEFT_SHOULDER, "restart": JOY_BUTTON_START,
		"turn": JOY_BUTTON_DPAD_RIGHT, "turn_back": JOY_BUTTON_DPAD_LEFT}
	var axes := {"left": [JOY_AXIS_LEFT_X, -1.0], "down": [JOY_AXIS_LEFT_Y, 1.0], "aim_right": [JOY_AXIS_RIGHT_X, 1.0], "aim_up": [JOY_AXIS_RIGHT_Y, -1.0],
		"shovel": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "play_dead": [JOY_AXIS_TRIGGER_LEFT, 1.0]}
	var bad := []
	for device in [0, 1]:
		for action in keys:
			var event := InputEventKey.new()
			event.physical_keycode = keys[action]
			await _press(event, action, device, bad)
		for action in mouse:
			var event := InputEventMouseButton.new()
			event.button_index = mouse[action]
			await _press(event, action, device, bad)
		for action in pads:
			var event := InputEventJoypadButton.new()
			event.button_index = pads[action]
			await _press(event, action, device, bad)
		for action in axes:
			var event := InputEventJoypadMotion.new()
			event.axis = axes[action][0]
			event.axis_value = axes[action][1]
			await _press(event, action, device, bad)
	check(bad.is_empty(), "keyboard, mouse and controller buttons all reach the game %s" % [bad])


func _press(event: InputEvent, action: String, device: int, bad: Array) -> void:
	event.device = device
	if not event is InputEventJoypadMotion:
		event.pressed = true
	Input.parse_input_event(event)
	Input.flush_buffered_events()
	if not Input.is_action_pressed(action):
		bad.append("%s from %s %d" % [action, event.get_class(), device])
	var release: InputEvent = event.duplicate()
	if release is InputEventJoypadMotion:
		release.axis_value = 0.0
	else:
		release.pressed = false
	Input.parse_input_event(release)
	Input.flush_buffered_events()
	await physics_frame
	if Input.is_action_pressed(action):
		bad.append("%s stuck" % action)


## What you press must be what you see, although the map is turned under the isometric view.
func _directions() -> void:
	for pair in [["up", Vector2(0, -1)], ["down", Vector2(0, 1)], ["left", Vector2(-1, 0)], ["right", Vector2(1, 0)]]:
		await fresh()
		var from: Vector2 = View.iso(player.position)
		await hold(pair[0], 0.4)
		check(from.direction_to(View.iso(player.position)).dot(pair[1]) > 0.99, "pressing %s walks %s on the screen" % [pair[0], pair[0]])
		Input.action_press("aim_" + pair[0])
		await frames(2)
		check(View.iso(player.aim).normalized().dot(pair[1]) > 0.99, "aiming %s points %s on the screen" % [pair[0], pair[0]])
	check(View.flat(View.iso(Vector2(130, -45))).distance_to(Vector2(130, -45)) < 0.01, "screen and map positions convert both ways")


## The view turns, and up stays up on the screen: at all eight sides, and on the way from one to the next.
## The light you carry is how far you see.
func _light() -> void:
	for has: Array in [[[], 1.0], [["wick"], 0.8], [["candle"], 1.25], [["wick", "candle"], 1.25]]:
		await fresh()
		world.player.relics.assign(has[0])
		var full: Vector2 = root.get_visible_rect().size
		await process_frame
		await process_frame
		check(world.view._seen().x >= full.x / minf(has[1], 1.0) - 0.5, "with %s everything is drawn that comes into sight, from the first moment" % [has[0]])
		await seconds(1.2)
		check(is_equal_approx(world.camera.zoom.x, has[1]), "with %s the camera stands at %.2f (%.2f)" % [has[0], has[1], world.camera.zoom.x])
		var at: Vector2 = root.get_canvas_transform() * View.iso(world.player.position)
		check(at.distance_to(full / 2.0) < 60.0, "and he stays in the middle")


func _turning() -> void:
	await fresh()
	for i in 8:
		check(world.view.step == i and is_equal_approx(View.turn, i * PI / 4.0), "side %d is %d degrees round" % [i, i * 45])
		await _presses_match("at side %d" % i)
		await process_frame
		Input.action_press("turn")
		await frames(3)
		Input.action_release("turn")
		check(world.view.way == 1 and View.turn > i * PI / 4.0, "the view glides on from side %d" % i)
		await _presses_match("gliding from side %d" % i, 1)
		await seconds(0.5)
	check(world.view.step == 0 and View.laid == View.GROUND, "eight turns come back to exactly where you began")
	await process_frame
	await hold("turn_back", 0.1)
	await seconds(0.5)
	check(world.view.step == 7, "the other button turns the other way, and one tap is one step")
	await process_frame
	Input.action_press("turn")
	await seconds(1.0)
	Input.action_release("turn")
	await seconds(0.5)
	check(world.view.step == 3, "holding the button for a second turns four steps (%d)" % world.view.step)
	await fresh()
	check(world.view.step == 0 and View.turn == 0.0, "a new run starts at the usual side")

	# Ctrl and Alt are held together with everything else, and the keys then carry them as a modifier.
	for turning: Array in [["turn", KEY_CTRL, "ctrl_pressed", "Ctrl"], ["turn_back", KEY_ALT, "alt_pressed", "Alt"]]:
		for pair in [["up", KEY_W], ["play_dead", KEY_SHIFT], ["dash", KEY_SPACE], ["shovel", MOUSE_BUTTON_LEFT]]:
			var held := InputEventKey.new()
			held.physical_keycode = turning[1]
			held.set(turning[2], true)
			held.pressed = true
			Input.parse_input_event(held)
			var event: InputEventWithModifiers = InputEventMouseButton.new() if pair[0] == "shovel" else InputEventKey.new()
			if event is InputEventKey:
				event.physical_keycode = pair[1]
			else:
				event.button_index = pair[1]
			event.set(turning[2], true)
			event.pressed = true
			Input.parse_input_event(event)
			Input.flush_buffered_events()
			var both: bool = Input.is_action_pressed(pair[0]) and Input.is_action_pressed(turning[0])
			for down: InputEvent in [held.duplicate(), event.duplicate()]:  # it is let go first
				down.pressed = false
				Input.parse_input_event(down)
			Input.flush_buffered_events()
			check(both and not Input.is_action_pressed(pair[0]) and not Input.is_action_pressed(turning[0]), "%s works together with %s, and nothing sticks" % [turning[3], pair[0]])

	# The same fight, once from one side and once while the view turns at random.
	var ends := []
	for turned in [false, true]:
		await fresh(21, false)
		var bot := Bot.new()
		var chance := RandomNumberGenerator.new()
		chance.seed = 5
		var record := []
		var turns := 0
		for i in 60 * 25:
			bot.step(world)
			if turned and i % 40 == 0:
				var action := "turn" if chance.randf() < 0.7 else "turn_back"
				await process_frame
				Input.action_press(action)
				turns += 1
			elif turned and i % 40 == 5:
				Input.action_release("turn")
				Input.action_release("turn_back")
			await physics_frame
			if i % 60 == 59:
				record.append([player.position, player.hp, player.pack_total(), world.enemies.size(), world.piles.size(), world.earned])
		ends.append(record)
		if turned:
			check(turns > 30, "that run really turned (%d times)" % turns)
	var furthest := 0.0
	var same := true
	for i in ends[0].size():
		furthest = maxf(furthest, ends[0][i][0].distance_to(ends[1][i][0]))
		same = same and ends[0][i].slice(3) == ends[1][i].slice(3) and near(ends[0][i][1], ends[1][i][1], 0.01) and near(ends[0][i][2], ends[1][i][2], 0.1)
	check(same and furthest < 1.0, "a run with 37 turns ends like the same run without (%.3f apart at most)" % furthest)


## The view is not drawn in these checks, so it is told to look at its hidden places by hand.
func _hidden_places() -> void:
	for strata in Content.STRATA.size():
		await fresh(3, true)
		world.progress.runs = 0
		world.progress.keys.assign(Content.STRATA.slice(0, strata).map(func(entry): return entry.boss))
		world.progress.strata = strata
		world.start(3)
		player = world.player
		var level = world.level
		var view = world.view
		var name: String = Content.STRATA[strata].name
		var hollow: int = level.places.find_custom(func(place): return place.type == "hollow")
		var nook: int = level.places.find_custom(func(place): return place.type == "nook")
		for enemy in world.enemies:
			enemy.recover_left = 1000.0
			enemy.alert = false
		var bare: Array = level.hollows.keys().filter(func(tile): return view.lids[tile][0] == null)
		check(bare.is_empty(), "%s: from the usual side earth covers all of every hidden place (%d bare tiles)" % [name, bare.size()])
		check(view.prints.size() > 2, "%s: footprints lead up to them" % name)
		var wrong := []
		for side in 8:
			view.step = side
			view._open_places(1.0)
			for index in level.mouths:
				if view.shut[index] != (1.0 if side in [7, 0, 1] else 0.0):
					wrong.append(side)
		check(wrong.is_empty(), "%s: closed from the three front sides, open from the other five %s" % [name, wrong])
		view.step = 0
		view._open_places(1.0)
		var hiding: Array = world.enemies.filter(func(enemy): return level.hollows.get(Level.tile_of(enemy.position), -1) == hollow)
		check(not hiding.is_empty() and view._is_covered(hiding[0].position), "%s: locals wait in there, unseen" % name)
		hiding[0].alert = true
		view._open_places(1.0)
		check(view.shut[hollow] == 0.0 and not view._is_covered(hiding[0].position), "%s: vermin that is after you is never hidden" % name)
		hiding[0].alert = false
		view._open_places(1.0)
		var heart := Level.tile_of(level.places[hollow].pos)
		view.map_seen([heart] as Array[Vector2i])
		check(view.shut[hollow] == 1.0 and view.map.get_pixelv(heart).is_equal_approx(Color("2a1f1a")), "%s: on the map it is solid ground" % name)
		level.seen[heart.y * level.size.x + heart.x] = 1
		player.position = Level.middle(level.mouths[hollow][0])
		view._open_places(1.0)
		check(view.shut[hollow] == 0.0, "%s: it opens when you walk into the wall" % name)

		# Both relics are yours, and it earns seeds instead of a seal.
		for enemy in world.enemies.duplicate():
			world.enemies.erase(enemy)
			enemy.queue_free()
		world.geysers.clear()
		world.watchers.clear()
		world.cocoons.clear()
		player.position = level.places[hollow].pos
		await frames(3)
		view._open_places(1.0)
		check(level.places[hollow].visited and not view.map.get_pixelv(heart).is_equal_approx(Color("2a1f1a")), "%s: once visited it is on the map" % name)
		var before := [player.relics.size(), world.earned, world.seals]
		for thing in world.things.filter(func(thing): return thing.kind == "relic" and thing.place == hollow):
			world.use(thing)
		check(player.relics.size() == before[0] + 2, "%s: you keep both relics" % name)
		check(world.earned == before[1] + world.SEEDS.hollow and world.seals == before[2], "%s: seeds once, and no seal" % name)
		var found: int = world.secrets_found
		player.position = level.places[nook].pos
		await frames(3)
		check(world.secrets_found == found + 1 and world.secrets_found <= world.secrets_total, "%s: a nook counts as a secret" % name)

		# Rooms behind cracks and thorns stay solid ground from every side, until the crack or the thorns are gone.
		player.position = level.places[0].pos
		var seen_through := []
		for side in 8:
			view.step = side
			view._open_places(1.0)
			for i in level.vaults.size():
				if view.shut[level.SEALED + i] != 1.0 or not level.vaults[i][1].all(func(tile): return view._is_covered(Level.middle(tile))):
					seen_through.append([side, i])
		check(level.vaults.size() == level.SECRETS + level.THORN_NOOKS + 1 and seen_through.is_empty(), "%s: no side shows what is behind a crack or thorns %s" % [name, seen_through])
		view.step = 0
		for i in level.vaults.size():
			var door: Vector2i = level.vaults[i][0]
			var inside: Vector2i = level.vaults[i][1][4]
			view.map_seen([inside] as Array[Vector2i])
			var dark: bool = view.map.get_pixelv(inside).is_equal_approx(Color("2a1f1a"))
			level.seen[inside.y * level.size.x + inside.x] = 1
			if level.tile_at(door) == Level.CRACKED:
				world.break_wall(door)
			else:
				player.pack.bloom = 40.0
				world.use(world.things[world.things.find_custom(func(thing): return thing.kind == "thorns" and Level.tile_of(thing.pos) == door)])
			view._open_places(1.0)
			var open: Array = range(level.vaults.size()).filter(func(other): return view.shut[level.SEALED + other] == 0.0)
			check(dark and open == range(i + 1) and not view._is_covered(Level.middle(inside)) and not view.map.get_pixelv(inside).is_equal_approx(Color("2a1f1a")),
				"%s: room %d shows on the ground and on the map once it is open, and no other does" % [name, i])

	# Hidden places lie at the edge of the world: footprints lead there from where everybody walks.
	var missing := []
	var unseen := []
	for strata in Content.STRATA.size():
		world.progress.keys.assign(Content.STRATA.map(func(entry): return entry.boss))
		world.progress.strata = strata
		for i in 6:
			await fresh(20 + i if i < 4 else 37 + i, false)
			var open: Dictionary = world.level._flood(Level.tile_of(player.position))
			world.view.step = 0
			world.view._shape_banks()
			var door: Vector2i = world.level.portrait.door
			var patch: Array = world.view.patch_spot(door, Vector2(world.level.vaults[-1][1][4] - door).normalized())
			if patch.is_empty() or patch[2] < 40.0:
				unseen.append([strata + 1, 20 + i, patch])
			for index: int in world.level.mouths:
				var mouth: Vector2i = world.level.mouths[index][0]
				world.view.prints.clear()
				world.view._lead_prints(mouth, open)
				var steps: Array = world.view.prints
				if steps.is_empty() or steps[-1][0].distance_to(Level.middle(mouth)) > 3.0 * world.TILE \
						or not world.level.trail.keys().any(func(tile): return Level.middle(tile).distance_to(steps[0][0]) < 3.0 * world.TILE):
					missing.append([strata + 1, 20 + i, index])
	check(unseen.is_empty(), "the pale patch on the wall shows from the usual side: %s" % [unseen])
	check(missing.is_empty(), "footprints lead from a trail to every hidden place: %s" % [missing])

	# One line teaches the turn, in the first run only.
	for runs in [0, 1]:
		await fresh(3, true)
		world.progress.strata = 0
		world.progress.runs = runs
		world.start(3)
		var shown := []
		for i in 60:
			world.time = float(i)
			world.view._open_places(1.0)
			if world.view.hint_left > 0.0:
				shown.append(i)
		check(shown.size() in range(7, 10) if runs == 0 else shown.is_empty(), "the hint for turning shows %s" % ["once, for some seconds, in the first run" if runs == 0 else "never again"])
	world.progress.keys.clear()
	world.progress.runs = 0


## Presses each way, and compares with what the screen shows at that moment.
func _presses_match(when: String, ticks := 6) -> void:
	for pair in [["up", Vector2(0, -1)], ["down", Vector2(0, 1)], ["left", Vector2(-1, 0)], ["right", Vector2(1, 0)]]:
		Input.action_press(pair[0])
		Input.action_press("aim_" + pair[0])
		await physics_frame
		var laid: Transform2D = View.laid
		var from: Vector2 = player.position
		await frames(ticks)
		var moved: Vector2 = laid.basis_xform(player.position - from).normalized()
		var aimed: Vector2 = laid.basis_xform(player.aim).normalized()
		Input.action_release(pair[0])
		Input.action_release("aim_" + pair[0])
		check(moved.dot(pair[1]) > 0.99 and aimed.dot(pair[1]) > 0.99, "%s, %s walks and aims %s on the screen" % [when, pair[0], pair[0]])
	var pointer := InputEventMouseMotion.new()
	for spot: Vector2 in [Vector2(900, 200), Vector2(300, 550)]:
		pointer.position = spot
		pointer.global_position = spot
		Input.parse_input_event(pointer)
		Input.flush_buffered_events()
		await process_frame
		var here: Vector2 = root.get_canvas_transform() * View.iso(player.position)
		var wanted := here.direction_to(root.get_mouse_position() + Vector2(0, 25))
		var laid: Transform2D = View.laid
		await physics_frame
		await process_frame
		check(laid.basis_xform(player.aim).normalized().dot(wanted) > 0.99, "%s, the pointer at %s is aimed at (%.3f)" % [when, spot, laid.basis_xform(player.aim).normalized().dot(wanted)])


## Touches the mouse and says which way the pointer lies from him. Without a window it always stands in the corner of the
## screen, so it is he who walks this way and that.
func _touch_mouse() -> Vector2:
	var pointer := InputEventMouseMotion.new()
	pointer.position = Vector2(20, 20)
	pointer.global_position = pointer.position
	Input.parse_input_event(pointer)
	Input.flush_buffered_events()
	await frames(2)
	return player.aim


func _send(event: InputEvent, down: bool) -> void:
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


## Congo, Dec 24: he must never swing one way and look another. With the mouse he turns to the pointer for the swing; or,
## if you set it so, he hits the way he walks.
func _facing() -> void:
	const Settings := preload("res://ui/settings.gd")
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	for swing: String in ["mouse", "walk"]:
		Settings.now.swing = swing
		for turned: float in [0.0, 0.25, 0.5, 0.75]:
			await fresh()
			await seconds(0.5)  # until the picture stands still
			var there: Vector2 = await _touch_mouse()
			var way := there.rotated(PI + (turned - 0.375) * 1.6)  # never where the mouse is
			var name := "%s, he walks %d degrees off the mouse" % [swing, rad_to_deg(way.angle_to(there))]
			Bot.push("", way)
			await frames(4)
			var mouse := dummy("beetle", there * 90.0)
			var ahead := dummy("beetle", way * 90.0)
			for thing in [mouse, ahead]:
				thing.stats.radius = 20.0
			world.pots.clear()
			world.plants.clear()
			for side: Vector2 in [way, there]:
				world.pots.append(player.position + side.rotated(0.4) * 80.0)
				world.plants.append({"pos": player.position + side.rotated(-0.4) * 80.0, "family": "bloom"})
			await frames(2)
			check(player.facing.dot(way) > 0.99 and player.aim.dot(there) > 0.95, name + ": he looks where he walks (%.2f, aim %.2f)" % [player.facing.dot(way), player.aim.dot(there)])
			var wanted := there if swing == "mouse" else way
			_send(click, true)
			await physics_frame
			await physics_frame
			_send(click, false)
			var from: Vector2 = player.position
			var looked := 1.0
			for i in 14:
				looked = minf(looked, player.facing.dot(wanted))
				await physics_frame
			var hit := [mouse.hp < mouse.stats.hp, ahead.hp < ahead.stats.hp]
			check(looked > 0.95 and (player.position - from).dot(way) > 20.0, name + ": for the whole swing he looks where it goes, and walks on (%.2f)" % looked)
			check(hit == [swing == "mouse", swing == "walk"], name + ": it hits there and nowhere else %s" % [hit])
			check(world.pots.size() == 1 and world.plants.size() == 1 and (world.pots[0] - from).dot(wanted) < 0.0 and (world.plants[0].pos - from).dot(wanted) < 0.0, name + ": pots and plants too")
			await seconds(0.3)
			check(player.facing.dot(way) > 0.99, name + ": then he looks where he walks again")
			Bot.release_all()
	Settings.now.swing = "mouse"
	# a cracked wall behind his back
	await fresh()
	await seconds(0.5)
	var there: Vector2 = await _touch_mouse()
	Bot.push("", -there)
	await frames(4)
	Bot.release_all()
	await frames(2)
	var crack := Level.tile_of(player.position + there * 58.0)
	world.level.set_tile(crack, Level.CRACKED)
	check(player.facing.dot(there) < -0.95, "he stands with his back to the mouse")
	_send(click, true)
	await frames(3)
	_send(click, false)
	check(world.level.tile_at(crack) == Level.FLOOR, "a cracked wall at the mouse breaks, whichever way he had walked")
	await seconds(0.5)
	check(player.facing.dot(there) > 0.95, "and standing still he goes on looking there")
	# with the quickest shovel there is no time left between two swings
	await fresh()
	player.mutations.assign(["claw"])
	player.tiers = {"claw": 3}
	await seconds(0.5)
	there = await _touch_mouse()
	Bot.push("", -there)
	_send(click, true)
	await seconds(0.5)
	check(player.facing.dot(there) > 0.9, "swinging without a pause he goes on looking at the mouse")
	_send(click, false)
	await seconds(0.4)
	check(player.facing.dot(there) < -0.95, "and lets go of it when he stops")
	Bot.release_all()
	# without the mouse it is as it was, whatever is set
	for swing: String in ["mouse", "walk"]:
		Settings.now.swing = swing
		await fresh()
		await _touch_mouse()
		var tilt := InputEventJoypadMotion.new()
		tilt.axis = JOY_AXIS_LEFT_X
		tilt.axis_value = -1.0
		Input.parse_input_event(tilt)
		Input.flush_buffered_events()
		await frames(4)
		var trigger := InputEventJoypadMotion.new()
		trigger.axis = JOY_AXIS_TRIGGER_RIGHT
		trigger.axis_value = 1.0
		Input.parse_input_event(trigger)
		Input.flush_buffered_events()
		await frames(3)
		var walked := View.walk(Vector2.LEFT).normalized()
		check(player.shovel_cooldown > 0.0 and player.facing.dot(walked) > 0.95, swing + ", controller: he swings the way he walks (%.2f)" % player.facing.dot(walked))
		var stick := InputEventJoypadMotion.new()
		stick.axis = JOY_AXIS_RIGHT_X
		stick.axis_value = 1.0
		Input.parse_input_event(stick)
		Input.flush_buffered_events()
		await seconds(0.5)
		check(player.facing.dot(View.flat(Vector2.RIGHT).normalized()) > 0.95, swing + ", controller: the right stick turns him")
		for event: InputEventJoypadMotion in [tilt, trigger, stick]:
			event.axis_value = 0.0
			Input.parse_input_event(event)
		Input.flush_buffered_events()
		await fresh()
		Bot.push("", Vector2.UP)
		await frames(4)
		var ahead := dummy("beetle", Vector2(0, -90))
		await hold("shovel", 0.1)
		Bot.release_all()
		check(ahead.hp < ahead.stats.hp and player.facing.dot(Vector2.UP) > 0.99, swing + ", keys alone: the way he walks")
	Settings.now.swing = "mouse"
	await fresh()
	await _touch_mouse()
	player.pack.bloom = 50.0
	await hold("spray", 0.1)
	check(player.facing.is_equal_approx(player.aim), "spraying turns him to the pointer")
	await fresh()


## What does not fit into the jar is not lost.
func _full_jar() -> void:
	var e := InputEventKey.new()
	e.physical_keycode = KEY_E
	var begin := func(have: float, amounts: Array, relics := []) -> void:
		await fresh()
		_alone()
		world.piles.clear()
		player.relics.assign(relics)
		player.pack.bloom = have
		for i in amounts.size():
			world.add_pile(player.position + Vector2(60 + 10 * i, 0), amounts[i], "rotten")
	await begin.call(99.0, [10.0])
	_send(e, true)
	await seconds(0.8)
	_send(e, false)
	check(near(player.pack_total(), 100.0, 0.01) and world.piles.size() == 1 and near(world.piles[0].amount, 9.0, 0.01), "99 of 100 and a pile of 10: the jar is full and 9 stay")
	check("jar is full" in player.news and player.bloated, "and he is told: " + player.news)
	await seconds(1.0)
	player.spend(8.0)
	_send(e, true)
	await seconds(0.3)
	check(near(world.piles[0].amount, 9.0, 0.01) and near(player.pack_total(), 92.0, 0.01), "with room for 8 an overfull jar leaves a rest of 9 alone")
	player.spend(1.5)
	await seconds(0.3)
	check(world.piles.is_empty() and near(player.pack_total(), 99.5, 0.01), "with room for all of it, it is gone")
	_send(e, false)
	await begin.call(90.0, [10.0], ["glutton"])
	await hold("scoop", 0.6)
	check(near(player.pack_total(), 100.0, 0.01) and near(world.piles[0].amount, 5.0, 0.01), "Glutton's double: 10 in the jar are 5 off the pile")
	await begin.call(50.0, [10.0], ["glutton"])
	await hold("scoop", 0.6)
	check(near(player.pack_total(), 70.0, 0.01) and world.piles.is_empty(), "and a whole pile counts twice")
	await begin.call(95.0, [5.3])
	await hold("scoop", 0.6)
	check(world.piles.is_empty(), "a crumb of 0.3 is not left lying")
	await begin.call(100.0, [40.0])
	var lay: Vector2 = world.piles[0].pos
	await hold("scoop", 0.6)
	check(world.piles[0].amount == 40.0 and world.piles[0].pos == lay, "a full jar does not even pull")
	await begin.call(99.0, [12.0])
	world.piles[0].lain = 8.0
	await hold("scoop", 0.6)
	check(near(world.piles[0].amount, 11.0, 0.01) and world.piles[0].lain == 0.0, "in the Heap a rest lies still from the beginning again")
	# spraying and scooping at once: both go on, and no mulch vanishes
	for relics: Array in [[], ["glutton"]]:
		await begin.call(95.0, [40.0, 40.0], relics)
		var worth := 2.0 if "glutton" in relics else 1.0
		player.tea = 2.0
		Input.action_press("scoop")
		Input.action_press("spray")
		await seconds(1.0)
		Bot.release_all()
		var left: float = world.piles.reduce(func(sum, pile): return sum + pile.amount, 0.0)
		check(near(player.pack_total(), 100.0, 0.01) and near(left, 80.0 - 5.0 / worth, 0.01) and near(player.tea, 1.0, 0.04), "spraying while scooping %s: the jar fills, the tea goes, and not a crumb is lost (%.1f left, %.2f s)" % [relics, left, player.tea])


func _playing_dead() -> void:
	await fresh()
	var turnip = world.spawn("turnip", player.position + Vector2(300, 0))
	await seconds(0.8)
	check(turnip.alert, "a turnip spots a standing player")
	Input.action_press("play_dead")
	await seconds(0.7)
	check(player.looks_dead() and not turnip.alert, "a turnip loses a player who plays dead")
	var hp: float = player.hp
	await seconds(6.0)
	check(player.hp == hp, "a turnip never attacks the 'corpse' in 6 s")
	turnip.position = player.position + Vector2(200, 0)
	Input.action_release("play_dead")
	await seconds(0.8)
	check(turnip.alert, "a turnip spots the player again after standing up")

	await fresh()
	world.spawn("grub", player.position + Vector2(200, 0))
	await hold("play_dead", 5.0)
	check(player.hp < 100.0, "a blind grub still finds and hits a player lying still")

	# what the display says about it: see hud.gd, _draw_state()
	await fresh()
	turnip = dummy("turnip", Vector2(300, 0))
	var grub = world.spawn("grub", player.position + Vector2(0, 250))
	turnip.alert = true
	await seconds(0.8)
	Input.action_press("play_dead")
	await seconds(0.7)
	check(player.looks_dead() and grub.alert and player.smelled_out(), "playing dead with something blind after him: the display says that it smells him")
	grub.lure(player.position + Vector2(0, 500), 2.0)
	check(not player.smelled_out(), "not while a bell draws it away")
	grub.lured_left = 0.0
	grub.alert = true
	grub.sleep_left = 1.0
	check(not player.smelled_out(), "nor while it sleeps")
	grub.sleep_left = 0.0
	check(player.smelled_out(), "awake again, it does")
	player.synergies.append("rooted")
	check(not player.smelled_out(), "nor with Rooted Burrow, where nobody finds him")
	player.synergies.erase("rooted")
	world.enemies.erase(grub)
	grub.queue_free()
	turnip.alert = true
	check(not player.smelled_out(), "nor because of a turnip, which goes by its eyes")
	Input.action_release("play_dead")

	await fresh()
	turnip = world.spawn("turnip", player.position + Vector2(380, 0))
	Input.action_press("play_dead")
	await seconds(2.0)
	var fooled: bool = not turnip.alert
	player.hurt(5.0, null)
	await frames(26)
	check(fooled and turnip.alert, "being hit while playing dead gives you away")


func _enemies() -> void:
	await fresh()
	world.spawn("turnip", player.position + Vector2(300, 0))
	await seconds(4.0)
	check(player.hp < 100.0, "a turnip's lunge hits a player who just stands there")
	await fresh()
	world.spawn("wasp", player.position + Vector2(300, 0))
	await seconds(4.0)
	check(player.hp < 100.0, "a wasp stings a player who just stands there")
	await fresh()
	var puffer = world.spawn("puffer", player.position + Vector2(300, 0))
	await seconds(2.6)
	check(player.hp < 100.0 and puffer.position.distance_to(player.position) > 150.0, "a puffer hits from a distance with a spore cloud")
	await fresh()
	for x in range(-3, 4):
		world.level.set_tile(Level.tile_of(player.position + Vector2(x * 48, -120)), Level.WALL)
	var turnip = world.spawn("turnip", player.position + Vector2(0, -230))
	await seconds(1.5)
	check(not turnip.alert, "a turnip does not see through walls")
	turnip.alert = true
	turnip.last_known = player.position
	for i in 240:
		turnip.unseen = 0.0
		await physics_frame
	check(turnip.position.y > player.position.y - 110.0, "vermin walk around walls to reach you")


## He has got away in the middle of a blow. The vermin strike a few more times at where he was, not for minutes.
func _gives_up() -> void:
	for kind: String in ["briarling", "turnip", "mole", "heapling", "tailcoat", "pallbearer"]:
		await fresh()
		player.immortal = true
		var here: Vector2 = player.position
		var foe: Node2D = world.spawn(kind, here + Vector2(60, 0))
		foe.alert = true
		foe.last_known = here
		for i in 600:
			if foe.windup_left > 0.0:
				break
			await physics_frame
		check(foe.windup_left > 0.0, "%s: strikes at him" % kind)
		var time := 0.0
		while foe.alert and time < 12.0:
			player.position = here + Vector2(0, 3000)
			await physics_frame
			time += 1.0 / 60.0
		check(time > 2.0 and time < 12.0, "%s: gives up within twelve seconds once he is gone (%.1f)" % [kind, time])
	player.immortal = false


func _shovel_and_compost() -> void:
	await fresh()
	dummy("turnip", Vector2(48, 0))
	Bot.push("aim_", Vector2.RIGHT)
	Input.action_press("shovel")
	await seconds(0.3)
	check(world.enemies.size() == 1, "one shovel hit does not kill a turnip")
	for i in 42:  # it gets knocked away; keep it in reach
		if not world.enemies.is_empty():
			world.enemies[0].position = player.position + Vector2(48, 0)
		await physics_frame
	check(world.enemies.is_empty() and world.piles.size() == 1, "a third hit kills it and leaves mulch")
	Bot.release_all()
	await seconds(0.3)
	check(player.pack_total() == 0.0, "mulch is not collected without scooping")
	Bot.push("", Vector2.RIGHT)
	await hold("scoop", 0.8)
	check(near(player.pack.bloom, 15.0) and world.piles.is_empty(), "scooping fills the pack with Bloom mulch")
	Bot.release_all()
	player.hp = 50.0
	await hold("play_dead", 2.0)
	check(near(player.hp, 57.5) and player.pack_total() < 0.01, "playing dead turns 15 mulch into 7.5 health")
	for family in Content.FAMILY_COLORS:
		await fresh()
		player.pack = {"rotten": 8.0, "bloom": 8.0, "burrow": 8.0}
		player.pack[family] = 32.0
		picks = false
		await hold("play_dead", 3.5)
		picks = true
		var kinds: Array = player.choices.map(func(id): return Content.MUTATIONS[id].family)
		check(player.mutations.is_empty() and paused and player.choices.size() == 3 and kinds.count(family) == 2, "a full root offers three growths, two of them %s, and the world waits: %s" % [family, kinds])
		var mulch: float = player.pack_total()
		var offered: Array = player.choices.duplicate()
		Bot.pick(world)
		await frames(4)
		check(not paused and player.pack_total() <= mulch, "then it goes on")
		check(player.mutations.size() == 1 and player.mutations[0] in offered and player.choices.is_empty(), "what you take is what you get: %s" % family)
	await fresh()
	player.mutations.assign(Content.MUTATIONS.keys())
	player.pack.bloom = 100.0
	player.composted.bloom = 130.0
	await hold("play_dead", 3.0)
	check(player.mutations.size() == Content.MUTATIONS.size(), "composting goes on quietly once all of them have sprouted")


func _overfull() -> void:
	await fresh()
	player.position = Vector2(300, 460)
	player.pack.bloom = 100.0
	var grub = dummy("grub", Vector2(90, 0))
	await seconds(0.5)
	check(player.bloated and grub.hp < 130.0, "an overfull pack gases nearby enemies")
	world.enemies.clear()
	grub.queue_free()
	var from: Vector2 = player.position
	await hold("right", 1.0)
	check(near(from.distance_to(player.position), 150.0, 8.0), "an overfull pack slows walking to 60%%")
	await hold("play_dead", 2.6)
	check(not player.bloated, "lying down clears it")
	await fresh()
	player.pack.bloom = 100.0
	await hold("spray", 1.4)
	check(player.bloated and player.pack_total() == 100.0, "spraying does not")


## fx.gd only shows what the rules have done. What it shows as dangerous is exactly what hurts, and nothing depends on it.
func _effects() -> void:
	await fresh()
	var effects = world.view.effects
	Bot.push("aim_", Vector2.RIGHT)
	await _brawl()
	var here: Vector2 = player.position
	var strip: PackedVector2Array = effects.stroke_strip(here, 0.04)
	var way: Vector2 = effects._stroke[1]
	var edge := range(0, strip.size(), 2).map(func(i): return strip[i] - here)
	check(edge.all(func(spot): return near(spot.length(), player.held.reach, 0.01)), "the outer edge of the swing is how far the shovel reaches")
	check(near(way.angle_to(edge[0]), deg_to_rad(80.0), 0.001) and near(way.angle_to(edge[-1]), -deg_to_rad(80.0), 0.001), "and it goes as far round as the shovel hits")
	for tier in 4:
		player.mutations.assign(["sap"] if tier > 0 else [])
		player.tiers.sap = tier
		var area := Array(effects.spray_area(player)).map(func(spot): return spot - world.view._shown(player))
		check(near(area.map(func(spot): return spot.length()).max(), player.spray_reach(), 0.01) and near(area.map(func(spot): return absf(player.aim.angle_to(spot))).max(), deg_to_rad(22.0), 0.001),
			"the wedge of the spray is as long and as wide as it hurts, %d px" % player.spray_reach())
	check(not effects._flying.is_empty() and not effects._stains.is_empty() and not effects.is_empty(), "there is something to clear away")
	world.start(8, true)
	check(effects.is_empty() and world.piles.is_empty(), "nothing of it is left in a new grotto")
	var fights := []
	for shown in [true, false]:
		await fresh(21)
		Bot.push("aim_", Vector2.RIGHT)
		await _brawl(shown)
		fights.append([world.enemies.map(func(enemy): return [enemy.kind, enemy.hp, enemy.position]), world.piles.map(func(pile): return [pile.pos, pile.amount, pile.family]), player.pack, player.hp, world.rng.state])
	check(fights[0] == fights[1] and fights[0][1].size() > 0, "a fight ends the same whether anybody looks or not")


## Swings and sprays at the same time for a second and a half, and ends in the middle of a swing. `shown`: with the picture.
func _brawl(shown := true) -> void:
	world.visible = shown
	player.pack = {"rotten": 20.0, "bloom": 20.0, "burrow": 20.0}
	for i in 6:
		dummy(["turnip", "grub", "puffer"][i % 3], Vector2.from_angle(lerpf(-1.0, 1.0, i / 5.0)) * (60.0 + 20.0 * i))
	for enemy in world.enemies:  # nothing is drawn here
		world.view._in_view[enemy] = enemy.position
	Input.action_press("shovel")
	Input.action_press("spray")
	await frames(80)
	Bot.release_all()
	world.hide()


func _spray_and_dash() -> void:
	await fresh()
	player.pack.burrow = 50.0
	var grub = dummy("grub", Vector2(150, 0))
	Bot.push("aim_", Vector2.RIGHT)
	await hold("spray", 0.6)
	check(grub.hp < 108.0 and grub.slow_left > 0.0 and player.pack.burrow == 50.0 and near(player.tea, 1.4, 0.04), "spray hurts and slows at range and costs tea")
	await fresh()
	Input.action_press("dash")
	await frames(2)
	player.hurt(20.0, null)
	check(player.hp == 100.0 and player.dash_left > 0.0, "a hit during the dash does nothing")


func _rotten() -> void:
	await fresh()
	player.mutations.assign(["spore_burst"])
	var grub = dummy("grub", Vector2(200, 0))
	world.kill(dummy("turnip", Vector2(180, 0)))
	await seconds(1.0)
	check(grub.hp < 115.0, "Spore Burst: a kill hurts the vermin next to it")
	await fresh()
	player.mutations.assign(["festering"])
	grub = dummy("grub", Vector2(60, 0))
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	await seconds(0.6)
	check(grub.poison_left > 1.0 and grub.flash_left == 0.0, "poison eats at it without a flash")
	await seconds(2.6)
	check(near(grub.hp, 130.0 - 26.5 * (1.0 + Strength.now.venom[1]) - 24.0, 1.5), "Festering Shovel: one hit poisons for 24 more, and for a good part of itself")
	await fresh()
	player.mutations.assign(["comfy_rot"])
	player.pack.bloom = 100.0
	var from: Vector2 = player.position
	await hold("right", 0.6)
	check(from.distance_to(player.position) > 145.0, "Comfortable Rot: full speed with an overfull pack")
	await fresh()
	player.mutations.assign(["mold"])
	player.hurt(500.0, null)
	check(player.hp == player.MOLD_HP and world.over == "", "Stubborn Mold: survives a killing blow")
	player.grace_left = 0.0
	player.hurt(500.0, null)
	check(world.over == "lost", "Stubborn Mold: only once")


func _bloom() -> void:
	await fresh()
	player.mutations.assign(["thorns"])
	var grub = dummy("grub", Vector2(60, 0))
	player.hurt(10.0, grub)
	check(near(grub.hp, 130.0 - player.THORN_DAMAGE), "Thorns: the attacker gets hurt")
	await fresh()
	player.mutations.assign(["pumpkin"])
	grub = dummy("grub", Vector2(100, 0))
	await hold("play_dead", 0.8)
	await frames(2)
	check(near(grub.hp, 130.0 - Strength.now.wake[1] * 1.06), "Pumpkin Wake: getting up explodes")
	await fresh()
	player.mutations.assign(["roots"])
	player.hp = 50.0
	player.pack.bloom = 20.0
	await hold("play_dead", 2.2)
	check(near(player.hp, 65.0), "Deep Roots: composting heals half as much again")
	await fresh()
	player.mutations.assign(["sap"])
	player.pack.bloom = 50.0
	grub = dummy("grub", Vector2(270, 0))
	Bot.push("aim_", Vector2.RIGHT)
	await hold("spray", 0.5)
	check(grub.hp < 105.0, "Pressurised Sap: spray reaches further and hits harder")


func _burrow() -> void:
	await fresh()
	player.mutations.assign(["paws"])
	await hold("dash", 0.03)
	check(player.dash_cooldown < 0.5, "Mole Paws: dash comes back faster")
	await fresh()
	player.mutations.assign(["tunnel"])
	var grub = dummy("grub", Vector2(70, 0))
	Bot.push("", Vector2.RIGHT)
	await hold("dash", 0.3)
	check(near(grub.hp, 100.3), "Tunnel Dash: dashing through hurts once")
	await fresh()
	player.mutations.assign(["claw"])
	check(player.shovel_time() < 0.31, "Second Claw: faster swings")


func _relics() -> void:
	await fresh()
	for id in Content.RELICS.keys() + Content.CURSED.keys():
		player.take_relic(id)
	check(near(player.max_hp(), 95.0) and player.hp <= player.max_hp(), "Pickled Heart and Red Tooth change health")
	check(near(player.shovel_damage(), 25.0 * 1.85), "Coffin Nail and Red Tooth add up")
	check(player.pack_max() == 140.0, "Deep Pockets: the pack holds 140")
	player.hp = 50.0
	world.kill(dummy("turnip", Vector2(500, 0)))
	check(near(player.hp, 52.0, 0.01), "Mourner's Locket: a kill heals 2")
	world.piles.clear()
	world.add_pile(player.position + Vector2(200, 0), 15.0, "bloom")
	await hold("scoop", 0.7)
	check(near(player.pack.bloom, 30.0), "Digger's Gloves reach further and the Glutton's Spoon doubles mulch")
	player.pack.bloom = 10.0
	Input.action_press("play_dead")
	await frames(17)
	check(player.looks_dead(), "Pallor Powder: looks dead in half the time")
	Input.action_release("play_dead")
	await frames(2)
	check(player.rise_left <= 0.0 and not player.lying, "Smelling Salts: gets up at once")


func _pots_and_jars() -> void:
	await fresh()
	world.plants.append({"pos": player.position + Vector2(60, 0), "family": "rotten"})
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	check(world.plants.is_empty() and world.piles.size() == 1 and world.piles[0].family == "rotten", "the shovel digs up plants for mulch")
	await fresh()
	world.pots.append(player.position + Vector2(60, 0))
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	check(world.pots.is_empty(), "the shovel smashes pots")
	await fresh()
	for i in 400:
		world.smash_pot(player.position + Vector2(400, 0))
	var jars: int = world.things.size()
	check(jars > 25 and jars < 75 and world.piles.size() > 140 and world.enemies.size() > 25, "pots hold jars, mulch, wasps or nothing")
	await fresh()
	player.relics.assign(["button"])
	for i in 200:
		world.smash_pot(player.position + Vector2(400, 0))
	check(world.enemies.is_empty() and world.things.size() + world.piles.size() == 200, "Lucky Button: pots always hold something good")
	await fresh()
	world.things.append({"kind": "jar", "pos": player.position})
	await frames(3)
	check(world.things.size() == 1, "a jar is left alone at full health")
	player.hp = 40.0
	await frames(3)
	check(world.things.is_empty() and near(player.hp, 40.0 + world.JAR_HEAL), "a jar heals when you are hurt")


func _gates_and_walls() -> void:
	for mulch in [40.0, 0.0]:
		await fresh()
		var gate := Level.tile_of(player.position + Vector2(48, 0))
		world.level.set_tile(gate, Level.THORNS)
		world.things.append({"kind": "thorns", "pos": Level.middle(gate)})
		player.pack.bloom = mulch
		await hold("use", 0.05)
		var paid: bool = near(player.pack_total(), 15.0) if mulch > 0.0 else near(player.hp, 80.0)
		check(world.level.tile_at(gate) == Level.FLOOR and world.things.is_empty() and paid, "a thorn gate opens for %s" % ("mulch" if mulch > 0.0 else "blood"))
	await fresh()
	var crack := Level.tile_of(player.position + Vector2(48, 0))
	world.level.set_tile(crack, Level.CRACKED)
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	check(world.level.tile_at(crack) == Level.FLOOR and world.secrets_found == 1, "a shovel hit opens a cracked wall")


## Wherever a mini-boss falls, both relics can be reached for.
func _two_spots() -> void:
	await fresh(7, false)
	var tight := 0
	var least := INF
	for tile: Vector2i in world.level._disc(Level.tile_of(world.level.places[1].pos), 60.0):
		if world.level.tile_at(tile) == Level.FLOOR and Level.SIDES.any(func(side): return world.level.tile_at(tile + side) != Level.FLOOR):
			var at := Level.middle(tile)
			var two: Array[Vector2] = world._side_by_side(at)
			tight += int(world.level.slide(at, Vector2(-40, 0), 12.0).distance_to(world.level.slide(at, Vector2(40, 0), 12.0)) < 45.0)
			least = minf(least, two[0].distance_to(two[1]))
	check(tight > 20 and least > 28.0, "two relics never lie on one spot: at least %.0f apart, %d places were tight" % [least, tight])


func _choices() -> void:
	await fresh()
	world.offer_relics(player.position, Content.RELICS)
	check(world.things.size() == 2 and world.things[0].id != world.things[1].id, "two different relics are on offer")
	var id: String = world.usable().id
	await hold("use", 0.05)
	check(player.relics == [id] and world.things.is_empty(), "taking one relic removes the other")
	player.relics.assign(Content.RELICS.keys())
	world.offer_relics(player.position, Content.RELICS)
	await frames(2)
	id = world.usable().id
	await hold("use", 0.05)
	var most := 0
	for i in 300:
		world.things.clear()
		player.relics.clear()
		world._place_secret(player.position)
		world._place_secret(player.position + Vector2(48, 48))
		most = maxi(most, world.things.filter(func(thing): return thing.kind == "relic").size())
	check(most == 2, "a secret room never offers relics twice")
	world.things.clear()
	player.relics.assign([id])
	check(player.relics.count(id) == 1 and world.earned == 0 and world.piles.back().amount == world.SPARE and world.things.is_empty(), "a relic you own already is only worth mulch")


func _power_ups() -> void:
	await fresh()
	player.mutations.assign(["paws", "worm"])
	check(near(player.shovel_damage(), 28.0) and player.max_hp() == 112.0, "every mutation adds a little damage and health")
	await fresh()
	player.relics.assign(["truffle"])
	Bot.push("", Vector2.RIGHT)
	await hold("dash", 0.4)
	Bot.release_all()
	check(world.truffles.size() == 1, "Truffle Shuffle: a dash plants a truffle")
	var grub = dummy("grub", world.truffles[0].pos - player.position)
	await frames(3)
	check(near(grub.hp, 100.0) and grub.dazed and world.truffles.is_empty(), "and it bursts under vermin")
	await fresh()
	player.relics.assign(["weeds"])
	grub = dummy("grub", Vector2(60, 0))
	player.pack.bloom = 50.0
	Bot.push("aim_", Vector2.RIGHT)
	await hold("spray", 0.05)
	var was: float = grub.hp
	await hold("shovel", 0.1)
	check(near(grub.hp, was - 25.0), "Widow's Weeds: a puff of spray is not enough")
	await hold("spray", 0.5)
	await seconds(0.3)
	was = grub.hp
	await hold("shovel", 0.1)
	check(near(grub.hp, was - 40.0), "half a second of it makes them brittle")
	await seconds(1.1)
	was = grub.hp
	await hold("shovel", 0.1)
	check(near(grub.hp, was - 25.0), "until they are dry again")
	await fresh()
	player.relics.assign(["dandelion"])
	player.hurt(500.0, null)
	check(world.over == "" and player.seed_left > 9.0 and world.soil.distance_to(player.position) > 300.0, "Golden Dandelion: you become a seed, with soil some way off")
	player.position = world.soil
	await frames(2)
	check(player.seed_left == 0.0 and near(player.hp, 25.0), "and resprout there with a quarter of your health")
	player.grace_left = 0.0
	player.hurt(500.0, null)
	check(world.over == "lost", "but only once")
	await fresh()
	player.relics.assign(["dandelion"])
	player.hurt(500.0, null)
	await seconds(10.2)
	check(world.over == "lost", "a seed that finds no soil in 10 s is lost")


func _gourd() -> void:
	await fresh()
	player.relics.assign(["gourd"])
	var grub = dummy("grub", Vector2(player.GOURD_THROW, 0))
	world.cocoons.append({"pos": player.position + Vector2(player.GOURD_THROW, 80), "fuse": -1.0, "hatch": -1.0})
	Bot.push("aim_", Vector2.RIGHT)
	await frames(2)
	await hold("throw", 0.05)
	check(world.gourds.size() == 1 and grub.hp == 130.0, "Gourd Grenade: Q throws it")
	await seconds(0.55)
	check(near(grub.hp, 130.0 - world.GOURD_DAMAGE) and grub.dazed and world.cocoons[0].fuse >= 0.0, "it bursts, stuns and lights cocoons")
	await hold("throw", 0.05)
	check(world.gourds.is_empty(), "the next one takes a while to ripen")
	await fresh()
	player.mutations.assign(["roots", "tunnel"])
	player.tiers = {"roots": 2, "tunnel": 2}
	player.take_relic("gourd")
	check("moles" in player.synergies, "Rooted Burrow and the gourd wake the Skeleton Crew")
	grub = dummy("grub", Vector2(330, 0))
	world.throw_gourd(player.position, player.position + Vector2(0, 200))
	await seconds(3.0)
	check(world.allies.size() == 2 and grub.hp < 130.0, "two bone moles fight for you")
	await seconds(world.ALLY_TIME)
	check(world.allies.is_empty(), "and crumble after a while")


func _synergies() -> void:
	await fresh()
	player.mutations.assign(["festering", "sap"])
	player.tiers = {"festering": 2, "sap": 2}
	player._match_synergies()
	player.pack.bloom = 50.0
	var grub = dummy("grub", Vector2(150, 0))
	Bot.push("aim_", Vector2.RIGHT)
	await hold("spray", 0.1)
	check(player.synergies == ["fermented"] and grub.poison_left > 2.0, "Fermented Sap: spray poisons")
	grub.poison_left = 6.0
	player._spray(0.01)
	check(grub.poison_left > 5.5, "and cuts nothing short that the shovel began")
	var seeps := []
	for wet in [0.0, 1.0]:
		grub.slow_left = wet
		grub.venom = 0.0
		grub.poison_left = 1.0
		grub.poison = 10.0
		var before: float = grub.hp
		grub._tick(0.1)
		seeps.append(before - grub.hp)
	check(near(seeps[0], 1.0, 0.01) and near(seeps[1], Strength.now.wet_venom, 0.01), "poison does more to whoever is wet %s" % [seeps])
	await fresh()
	player.mutations.assign(["roots", "tunnel"])
	player.tiers = {"roots": 2, "tunnel": 2}
	player._match_synergies()
	Input.action_press("play_dead")
	await seconds(0.6)
	world.spawn("grub", player.position + Vector2(120, 0))
	await seconds(4.0)
	check(player.hp == 100.0, "Rooted Burrow: a blind grub cannot find you lying still")
	await fresh()
	player.mutations.assign(["spore_burst"])
	player.take_relic("truffle")
	check(player.synergies.is_empty(), "a growth that has only just sprouted joins in with nobody")
	player.grow("spore_burst")
	check(player.synergies == ["splinter"], "but from its second tier on, with a relic too")
	player.grow("comfy_rot")
	check(player.synergies == ["splinter"], "whatever else grows")
	player.take_relic("nail", "truffle")
	check(player.synergies.is_empty() and player.relics == ["nail"], "and the pair ends with its half")
	await fresh()
	player.mutations.assign(["spore_burst", "pumpkin"])
	player.tiers = {"spore_burst": 2, "pumpkin": 2}
	player._match_synergies()
	await hold("play_dead", 0.8)
	await frames(2)
	check(world.clouds.size() == 1, "Fungal Cap: getting up leaves a spore cloud")


## What nobody felt, and what it does since.
func _repairs() -> void:
	# --- relics
	await fresh()
	player.relics.assign(["spats"])
	Bot.push("", Vector2.RIGHT)
	await seconds(0.3)
	var from: Vector2 = player.position
	await seconds(0.2)
	check(near(from.distance_to(player.position), 50.0, 5.0), "Spat Boots: walking is as fast as ever")
	Input.action_press("dash")
	await seconds(0.25)
	Bot.release_all()
	Bot.push("", Vector2.LEFT)
	from = player.position
	await seconds(0.4)
	check(near(from.distance_to(player.position), 150.0, 9.0), "but after a dash half as fast again (%d)" % from.distance_to(player.position))
	await seconds(1.3)
	Bot.push("", Vector2.RIGHT)
	from = player.position
	await seconds(0.4)
	check(near(from.distance_to(player.position), 100.0, 7.0), "for a second and a half")
	await fresh()
	_alone()
	player.relics.assign(["pack"])
	player.pack.bloom = 140.0
	player.hp = 20.0
	await frames(3)
	check(not player.bloated and player.pack_max() == 140.0, "Deep Pockets: 140 in the jar, and not overfull")
	Input.action_press("play_dead")
	await seconds(0.45)
	check(player.hp == 20.0, "nothing heals before he looks dead")
	await frames(6)
	check(player.hp > 40.0 and player.hp < 42.0 and player.pack_total() < 100.0, "then the 40 heal 20 at once (%.1f)" % player.hp)
	Input.action_release("play_dead")
	await seconds(0.5)
	var hp: float = player.hp
	await hold("play_dead", 0.55)
	check(player.hp - hp < 1.5, "and not again from what is left in the jar")
	await fresh()
	_alone()
	player.relics.assign(["locket"])
	player.hp = 10.0
	var heals := []
	for i in 7:
		hp = player.hp
		world.kill(dummy("turnip", Vector2(400, 0)))
		heals.append(roundi(player.hp - hp))
		await seconds(0.4)
	check(heals == [2, 4, 6, 8, 10, 10, 10], "Mourner's Locket: kills in a row heal more and more %s" % [heals])
	await seconds(3.1)
	hp = player.hp
	world.kill(dummy("turnip", Vector2(400, 0)))
	check(near(player.hp, hp + 2.0, 0.01), "three seconds without one, and it starts again")
	for powder: Array in [[], ["pallor"]]:
		await fresh()
		player.relics.assign(powder)
		Input.action_press("play_dead")
		await seconds(0.6)
		player.hurt(5.0, null)
		check(player.looks_dead() == (powder != []) and player.hp < 100.0, "a blow on the corpse %s: he %s dead" % [powder, "still looks" if powder != [] else "no longer looks"])
		player.grace_left = 0.0
		player.hurt(5.0, null)
		check(not player.looks_dead(), "the second one always tells")
		await seconds(0.6)
		player.hurt(5.0, null)
		check(not player.looks_dead(), "Pallor Powder hides one blow each time he lies down")
		Bot.release_all()
	await fresh()
	player.relics.assign(["salts"])
	Input.action_press("dash")
	await frames(2)
	Input.action_release("dash")
	await seconds(0.2)
	Input.action_press("play_dead")
	await seconds(0.2)
	Input.action_press("dash")
	await frames(2)
	check(player.lying and player.dash_left <= 0.0, "Smelling Salts: who does not look dead yet has to wait for his breath")
	Input.action_release("dash")
	await seconds(0.3)
	player.dash_cooldown = 0.5
	Input.action_press("dash")
	await frames(2)
	check(player.dash_left > 0.0 and not player.lying, "from the dead he dashes at once, out of breath or not")
	Input.action_release("dash")
	await seconds(0.3)
	check(player.lying, "and lies down again if you still hold it")
	Bot.release_all()
	await fresh()
	Input.action_press("play_dead")
	await seconds(0.7)
	Input.action_press("dash")
	await frames(3)
	check(player.lying, "without the Salts there is no dash out of lying")
	Bot.release_all()
	for button: Array in [[], ["button"]]:
		await fresh()
		player.relics.assign(button)
		var close = dummy("grub", Vector2(120, 0))
		var far = dummy("grub", Vector2(260, 0))
		world.pots.append(player.position + Vector2(70, 60))
		Bot.push("aim_", Vector2(0.7, 0.7))
		player.position += Vector2(-30, 0)
		await hold("shovel", 0.1)
		check(world.pots.is_empty() and near(close.hp, 130.0 - (40.0 if button != [] else 0.0)) and far.hp == 130.0, "Lucky Button %s: a pot bursts at who stands beside it" % [button])
	# --- the Hourglass slows wind-ups and rushes as well as walking, and you a little
	var took := {}
	for glass: Array in [[], ["hourglass"]]:
		await fresh()
		player.relics.assign(glass)
		player.immortal = true
		var turnip = dummy("turnip", Vector2(60, 0))
		turnip.recover_left = 0.0
		turnip.alert = true
		turnip.last_known = player.position
		turnip.windup_left = 0.6
		turnip.rush_direction = Vector2.LEFT
		var marks := []
		var clock := 0
		while clock < 300 and turnip.windup_left > 0.0:
			await physics_frame
			clock += 1
		marks.append(clock)
		player.position += Vector2(0, 400)
		var start: Vector2 = turnip.position
		await frames(6)
		marks.append(start.distance_to(turnip.position))
		world.add_blast(player.position + Vector2(400, 0), 30.0, 0.6, 1.0, "turnip")
		world.shoot(player.position + Vector2(-300, 0), Vector2.RIGHT, 1.0, turnip, "turnip")
		var dart: Dictionary = world.darts[-1]
		start = dart.pos
		await frames(12)
		marks.append(start.distance_to(dart.pos))
		clock = 12
		while clock < 300 and not world.blasts.is_empty():
			await physics_frame
			clock += 1
		marks.append(clock)
		marks.append(player.shovel_time())
		took[glass.size()] = marks
		player.immortal = false
	check(range(5).all(func(i): return near(float(took[1][i]) / took[0][i], [1.333, 0.75, 0.75, 1.333, 1.111][i], 0.1)), "the Empty Hourglass: wind-up, rush, thorn, circle, your own swing %s" % [took])
	await fresh()
	player.relics.assign(["hourglass"])
	var sick = dummy("grub", Vector2(300, 0))
	sick.poison_left = 1.0
	await seconds(1.1)
	check(near(sick.hp, 122.0), "but poison works as fast as ever")
	# --- the Black Candle
	await fresh()
	_alone()
	player.relics.assign(["candle"])
	player.pack.bloom = 60.0
	var grub = dummy("grub", Vector2(120, 0))
	var beside = dummy("grub", Vector2(120, 100))
	var third = dummy("grub", Vector2(120, 200))
	for one in [beside, third]:
		one.alert = true
	Bot.push("aim_", Vector2.RIGHT)
	await hold("spray", 0.3)
	check(grub.burn_left <= 0.0 and near(grub.hp, 130.0 - 0.3 * 45.0, 1.6), "the Black Candle: a little spray only makes them wet, and is no stronger")
	await hold("spray", 0.3)
	check(grub.burn_left > 2.5 and beside.burn_left > 2.5 and third.burn_left <= 0.0, "half a second lights one, and it leaps over once")
	await seconds(0.6)
	check(beside.burn_left > 1.0 and beside.flash_left == 0.0, "it burns without a flash")
	await seconds(2.6)
	check(near(beside.hp, 130.0 - 3.0 * Strength.now.burn, 1.5) and grub.burn_left <= 0.0, "30 a second, three seconds long (%.1f)" % beside.hp)
	# --- growths
	for times in [1, 3]:
		await fresh()
		player.mutations.assign(["thorns"])
		player.tiers = {"thorns": times}
		grub = dummy("grub", Vector2(35, 0))
		grub.stats.steady = 0.0
		grub.stats.hp = 1000.0
		grub.hp = 1000.0
		var away = dummy("grub", Vector2(160, 0))
		await seconds(0.3)
		check(grub.hp == 1000.0, "Thorns: nobody is pricked while he stands")
		await hold("play_dead", 0.9)
		check(near(grub.hp, 1000.0 - 22.0 * times, 0.1) and away.hp == 130.0, "but whoever touches the corpse is, tier %d" % times)
		for i in 5:  # lying down over and over is no quicker
			await hold("play_dead", 0.1)
			await seconds(0.05)
		check(grub.hp >= 1000.0 - 44.0 * times - 0.1, "once a second")
	await fresh()
	_alone()
	var seeds: int = world.earned
	player.mutations.assign(["worm"])
	for times in 3:
		player.tiers = {"worm": times + 1}
		world.piles.clear()
		world.add_pile(player.position + Vector2(300, 0), 10.0, "bloom")
		world.add_pile(player.position + Vector2(-700, 0), 10.0, "bloom")
		var hud: Control = world.get_node("HudLayer/Hud")
		var mole = dummy("mole", Vector2(0, 300))
		var dots: Array = hud._places().filter(func(mark): return mark[0] == "dot")
		check(dots.size() == (0 if times == 0 else 3), "Worm Sense, tier %d: %d dots on the map for mulch and moles" % [times + 1, dots.size()])
		world.enemies.erase(mole)
		mole.queue_free()
		await hold("play_dead", 2.0)
		var gap: float = world.piles[0].pos.distance_to(player.position)
		check((gap < 40.0) == (times == 2) and world.piles[1].pos.distance_to(player.position) > 690.0 and player.pack_total() == 0.0, "tier %d: %s" % [times + 1, "the worms bring it, but he has to scoop it" if times == 2 else "mulch stays where it is"])
	world.level.set_tile(Level.tile_of(player.position + Vector2(48, 0)), Level.CRACKED)
	world.break_wall(Level.tile_of(player.position + Vector2(48, 0)))
	check(world.earned == seeds, "a secret is its own reward: no seeds")
	# --- the bench
	for levels in [0, 1, 4, 10]:
		await fresh()
		world.progress.bought = {"urea": levels}
		player.pack.bloom = 100.0
		picks = false
		await hold("play_dead", 1.5)
		picks = true
		check(near(100.0 - player.pack_total(), 24.0 * (1.0 + 0.1 * levels), 1.2 + 0.15 * levels), "Sack of Urea %d: %.1f mulch in a second" % [levels, 100.0 - player.pack_total()])
	world.progress.bought = {"satchel": 2, "boots": 1}
	await fresh()
	check(near(player.pack_total(), 35.0, 0.01) and player.pack_max() == 140.0, "Bigger Satchel 2: a quarter of a jar to start with")
	for soles in [0, 1, 2]:
		world.progress.bought = {"boots": soles}
		await fresh()
		_alone()
		player.pack.bloom = 100.0
		Bot.push("", Vector2.RIGHT)
		await seconds(0.2)
		from = player.position
		await seconds(0.4)
		check(near(from.distance_to(player.position), [60.0, 84.8, 89.6][soles], 5.0), "Resoled Boots %d: overfull he does %d in 0.4 s" % [soles, from.distance_to(player.position)])
		Bot.release_all()
		player.pack.bloom = 0.0
		await frames(2)
		player.hp = 100.0
		world.wires.append({"a": player.position + Vector2(40, -60), "b": player.position + Vector2(40, 60)})
		Bot.push("", Vector2.RIGHT)
		await seconds(0.4)
		check((player.hp == 100.0 and world.wires.size() == 1) == (soles == 2), "and a tripwire %s" % ("is stepped over" if soles == 2 else "trips him"))
		Bot.release_all()
	world.progress.bought = {}
	await fresh()


## Two good things that must not spoil each other, nor break the game.
func _pairs() -> void:
	for times in [1, 2, 3]:
		await fresh()
		player.mutations.assign(["festering", "sap"])
		player.tiers = {"festering": times, "sap": 2}
		player._match_synergies()
		player.pack.bloom = 50.0
		var grub = dummy("grub", Vector2(150, 0))
		Bot.push("aim_", Vector2.RIGHT)
		await hold("spray", 0.1)
		check(grub.poison_left == 0.0 if times == 1 else grub.poison == [8.0, 14.0, 20.0][times - 1] and grub.poison_left > [2.8, 2.8, 5.8][times - 1], "Fermented Sap, tier %d: the spray poisons as the shovel does, from the second on" % times)
	for bag: Array in [[], ["pack"]]:
		world.progress.bought = {"satchel": 2}
		await fresh()
		player.relics.assign(bag)
		player.mutations.assign(["comfy_rot"])
		player.pack = {"rotten": 0.0, "bloom": 98.0, "burrow": 0.0}
		await frames(3)
		check(not player.bloated, "Comfortable Rot: no gas at 98")
		player.pack.bloom = 100.0
		await frames(3)
		check(player.bloated and player.pack_max() == 140.0 + 40.0 * bag.size(), "but at 100, though the jar holds %d" % player.pack_max())
	world.progress.bought = {}
	# getting up over and over, as fast as it goes, and dashing to and fro through the same one. Before the caps: 146, 223 and 302 a second
	# all round for the one, 57, 124 and 331 for the other, against 90 to 150 for the shovel with Second Claw.
	for times in [1, 2, 3]:
		await fresh()
		player.relics.assign(["pallor", "salts"])
		player.mutations.assign(["pumpkin"])
		player.tiers = {"pumpkin": times}
		var post = dummy("grub", Vector2(70, 0))
		post.stats.merge({"hp": 1e6, "steady": 0.0}, true)
		post.hp = 1e6
		for i in 600:
			if player.looks_dead():
				Input.action_release("play_dead")
			else:
				Input.action_press("play_dead")
			await physics_frame
		Bot.release_all()
		var each: float = (1e6 - post.hp) / 10.0
		check(each > 30.0 and each < 102.0 * player.power(), "twitching, tier %d: %.0f a second (at most %.0f)" % [times, each, 102.0 * player.power()])
		await fresh()
		player.mutations.assign(["tunnel", "paws"])
		player.tiers = {"tunnel": times, "paws": times}
		post = dummy("grub", Vector2(70, 0))
		post.stats.merge({"hp": 1e6, "steady": 0.0}, true)
		post.hp = 1e6
		for i in 600:
			Bot.push("", player.position.direction_to(post.position) if player.dash_left <= 0.0 else player.dash_direction)
			if player.dash_cooldown <= 0.0 and i % 2 == 0:
				Input.action_press("dash")
			else:
				Input.action_release("dash")
			await physics_frame
		Bot.release_all()
		each = (1e6 - post.hp) / 10.0
		check(each > 30.0 and each < 155.0 * player.power(), "dashing, tier %d: %.0f a second" % [times, each])
	# without any relic getting up is as strong as ever, and so is the first dash through somebody
	await fresh()
	player.mutations.assign(["pumpkin"])
	var stump = dummy("grub", Vector2(70, 0))
	for i in 2:
		await hold("play_dead", 0.55)
		await seconds(0.36)
	check(near(stump.hp, 130.0 - 2.0 * Strength.now.wake[1] * 1.06, 0.2), "Pumpkin Wake: twice in a row at an honest pace is twice in full (%.1f)" % stump.hp)
	await fresh()


## Shelves from 1.0 and 1.1 are changed for today's once, and nobody loses by it.
func _old_shelves() -> void:
	await fresh()
	var write := func(file: String, what: Variant) -> void:
		FileAccess.open(file, FileAccess.WRITE).store_string(what if what is String else JSON.stringify(what))
	var read := func(hard := false) -> RefCounted:
		var shelves: RefCounted = Progress.new()
		shelves.path = OLD_FILE
		shelves.hardcore_path = OLD_HARD
		if hard:
			shelves.choose("hardcore")
		else:
			shelves.load_file()
		return shelves
	var cost := {"coat": 9, "blade": 9, "gut": 5, "satchel": 4, "corpse": 4, "boots": 5}
	var did := {"coat": [5, 10, 15, 27, 39], "blade": [5, 10, 15, 25, 35], "gut": [10, 20, 30, 40, 50], "satchel": [10, 20, 30, 40], "boots": [3, 6, 9, 12]}
	for id: String in cost:
		for had in range(1, 5 if id in ["satchel", "corpse", "boots"] else 6):
			var paid := 0
			for level in had:
				paid += cost[id] * (level + 1)
			for hard in [false, true]:
				write.call(OLD_HARD if hard else OLD_FILE, {"seeds": 7, "runs": 3, "strata": 1, "keys": ["duke"], "bought": {id: had, "map": 1}})
				var shelves = read.call(hard)
				var today: String = "urea" if id == "corpse" else id
				var worth: int = Progress.UPGRADES[today].prices.slice(0, shelves.level(today)).reduce(func(sum, price): return sum + price, 0)
				check(shelves.seeds == 7 + maxi(paid - worth, 0) and shelves.level("map") == 1 and shelves.keys == ["duke"] and shelves.runs == 3 and shelves.strata == 1,
					"%s %d, %s: %d seeds paid, today's %d are worth %d, %d back" % [id, had, "hardcore" if hard else "usual", paid, shelves.level(today), worth, shelves.seeds - 7])
				check(shelves.gives(id) >= did[id][had - 1] if did.has(id) else player.COMPOST_RATE * (1.0 + shelves.gives("urea") / 100.0) >= 16.0 * (1.0 + 0.25 * had), "and it is no weaker")
				var now := [shelves.seeds, shelves.bought.duplicate()]
				shelves = read.call(hard)
				check([shelves.seeds, shelves.bought] == now, "read again before anything was saved, it is the same")
				shelves.save_file()
				for i in 2:
					shelves = read.call(hard)
					shelves.save_file()
				check([shelves.seeds, shelves.bought] == now and shelves.returned == 0, "and once saved it is never changed again")
	write.call(OLD_FILE, {"seeds": 0, "bought": {"coat": 5, "blade": 5, "gut": 5, "satchel": 4, "corpse": 4, "boots": 4, "map": 1, "keepsake": 1}})
	var all = read.call()
	check(all.seeds == 12 and all.level("urea") == 4 and Progress.UPGRADES.keys().slice(0, 8).all(func(id): return id == "urea" or all.price(id) == 0), "who had everything has everything, but for the rest of the Urea")
	write.call(OLD_FILE, {"shelves": 2, "seeds": 1, "bought": {"corpse": 3, "coat": 2}})
	all = read.call()
	check(all.level("urea") == 3 and all.level("coat") == 2 and all.seeds == 1 + 24 - 18, "the Practised Corpse of the newer shelves too: %d seeds" % all.seeds)
	all.save_file()
	all = read.call()
	check(all.level("urea") == 3 and all.seeds == 7 and all.returned == 0, "and only once")
	write.call(OLD_FILE, {"seeds": 5})
	check(read.call().seeds == 5 and read.call().bought.is_empty(), "a file without shelves")
	write.call(OLD_FILE, {"seeds": "many", "runs": null, "strata": [1], "keys": {"duke": 1}, "bought": {"coat": "x", "blade": -3, "gut": 99, "cellar": 2, "boots": null}, "shelves": "two"})
	all = read.call()
	check(all.seeds == 0 and all.keys.is_empty() and all.bought == {"gut": 3}, "nonsense is left out, the rest is kept: %s" % [all.bought])
	write.call(OLD_FILE, {"seeds": 4, "bought": [1, 2], "keys": "duke"})
	check(read.call().seeds == 4, "shelves of the wrong shape")
	for text: String in ["", "{\"seeds\": 40, \"bou", "[1, 2]"]:
		write.call(OLD_FILE, text)
		all = read.call()
		check(all.seeds == 0 and all.bought.is_empty(), "a broken file is a fresh start")
		all.save_file()
		check(FileAccess.file_exists(OLD_FILE + ".broken") == (text != "") and FileAccess.get_file_as_string(OLD_FILE + ".broken") == text, "but it is put aside before anything is written over it")
		DirAccess.remove_absolute(OLD_FILE + ".broken")
	for file: String in [OLD_FILE, OLD_HARD, OLD_FILE + ".broken"]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(file))


func _hazards() -> void:
	await fresh()
	world.geysers.append({"pos": player.position, "tile": Level.tile_of(player.position), "phase": 0.0})
	await seconds(world.GEYSER_CYCLE - world.GEYSER_ON - 0.1)
	check(player.hp == 100.0, "a geyser is safe until it blows")
	await seconds(0.3)
	check(near(player.hp, 100.0 - world.GEYSER_DAMAGE), "a geyser hurts when it blows")
	await fresh()
	world.add_blast(player.position, 80.0, 0.5, 20.0, "")
	await seconds(0.4)
	check(player.hp == 100.0, "a marked circle gives time to leave")
	await seconds(0.2)
	check(near(player.hp, 80.0), "and hurts if you stay")


func _enter(type: String) -> Dictionary:
	for run_seed in 1:
		await fresh(run_seed, false)
		for index in world.level.places.size():
			if world.level.places[index].type == type:
				for enemy in world.enemies.duplicate():
					if enemy != world.boss and not enemy.seal:
						world.enemies.erase(enemy)
						enemy.queue_free()
				player.position = world.level.places[index].pos
				return world.level.places[index]
	return {}


func _vigil() -> void:
	var room := await _enter("vigil")
	for turn in 32:
		player.position = room.pos + Vector2.from_angle(TAU * turn / 32.0) * 150.0
		await frames(1)
		if world.seen_by_eye() and not world.level.blocked(player.position, 16.0):
			break
	world.time = 0.0
	player.hp = 100.0
	Input.action_press("play_dead")
	await seconds(world.EYE_CYCLE)
	check(player.hp == 100.0, "the Eye ignores a corpse")
	Input.action_release("play_dead")
	await seconds(world.EYE_CYCLE)
	check(near(player.hp, 100.0 - world.EYE_DAMAGE), "the Eye burns you once per look if you stand")
	world.time = 0.0
	player.hp = 100.0
	world.level.set_tile(Level.tile_of(room.pos.lerp(player.position, 0.7)), Level.TREE)
	await seconds(world.EYE_CYCLE)
	check(player.hp == 100.0, "the Eye does not see you behind a stone")
	world.things = world.things.filter(func(thing): return thing.pos.distance_to(room.pos) < 200.0)
	player.position = world.things[0].pos
	await frames(2)
	await hold("use", 0.05)
	check(world.seals == 1 and room.state == "done", "its relic comes with a wax seal")
	await seconds(world.EYE_CYCLE)
	check(player.hp == 100.0, "and then it stays shut")


func _ambush() -> void:
	var room := await _enter("ambush")
	await frames(3)
	check(room.state == "shut" and room.doors.all(func(tile): return world.level.tile_at(tile) == Level.SHUT), "the Open Grave locks its gates")
	# The bot in the corner of the yard, right at the fence: a wasp beyond the fence is none of its business.
	player.position = room.pos + Vector2(6.9, 5.9) * world.TILE
	world._look_around()
	var inside: Array = world.enemies.filter(func(enemy): return enemy.home_place == world.level.places.find(room))
	for enemy in inside:
		enemy.recover_left = 1000.0
	var beyond := []
	for far: Vector2 in [Vector2(0, 2), Vector2(-7, 2), Vector2(2, 0)]:  # south of him, south of the middle, east
		beyond.append(dummy("wasp", far * world.TILE))
		beyond[-1].alert = true
	var bot := Bot.new()
	bot.step(world)
	Bot.release_all()
	check(world.here >= 0 and not inside.is_empty() and bot._foe in inside, "from the corner of a shut yard the bot goes for who is in it: %s" % [bot._foe.kind if bot._foe != null else "nobody"])
	player.position = room.pos + Vector2(-0.4, 5.9) * world.TILE
	world._look_around()
	bot = Bot.new()
	bot.step(world)
	Bot.release_all()
	check(world.here >= 0 and bot._foe in inside, "and from its long side too: %s" % [bot._foe.kind if bot._foe != null else "nobody"])
	for enemy in beyond:
		world.enemies.erase(enemy)
		enemy.queue_free()
	player.position = room.pos
	world._look_around()
	var waves := 0
	while room.state == "shut" and waves < 9:
		waves += 1
		check(world.enemies.all(func(enemy): return not world.level.blocked(enemy.position, 20.0)), "no ambusher starts inside a wall")
		for enemy in world.enemies.duplicate():
			if enemy.home_place == world.here:
				world.kill(enemy)
		await frames(3)
	check(waves == world.strata.waves.size() and room.state == "done", "every wave must be beaten")
	# The same with him in a corner each time the last one falls, which is outside the circle that a place is.
	room = await _enter("ambush")
	await frames(3)
	var corners := [Vector2(6.9, 5.9), Vector2(-6.9, 5.9), Vector2(-6.9, -5.9), Vector2(6.9, -5.9)]
	waves = 0
	while room.state == "shut" and waves < 9:
		player.position = room.pos + corners[waves % 4] * world.TILE
		world._look_around()
		check(world.level.places.find(room) == world.here and player.position.distance_to(room.pos) > room.radius * world.TILE, "the corner of the yard is a part of it")
		waves += 1
		for enemy in world.enemies.duplicate():
			if enemy.home_place == world.level.places.find(room):
				world.kill(enemy)
		await frames(3)
	check(waves == world.strata.waves.size() and room.state == "done", "from the corners too, the next wave comes and the gates open: %d waves" % waves)
	# Its helpers come out of the ground on his side of the fence, or the gates would never open again: wherever the mini-boss stands, right up against it too.
	room = await _enter("ambush")
	await frames(3)
	var out := []
	for at: Vector2 in [Vector2(6.9, 0), Vector2(-6.9, 0), Vector2(0, 5.9), Vector2(0, -5.9), Vector2(6.9, 5.9), Vector2(-6.9, -5.9)]:
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.queue_free()
		var guard = world.spawn_guard("ambush", world.level.slide(room.pos, at * world.TILE, 24.0), world.level.places.find(room))
		guard.hurt(guard.stats.hp * 0.6, Vector2.ZERO)
		var helpers: Array = world.enemies.filter(func(enemy): return enemy != guard and enemy != world.boss)
		check(helpers.size() == guard.HELPERS, "it calls for help")
		out.append_array(helpers.filter(func(helper): return world.level.paths.get_id_path(world.level.footing(room.pos), world.level.footing(helper.position)).is_empty()).map(func(helper): return ((helper.position - room.pos) / world.TILE).snappedf(0.1)))
	check(out.is_empty(), "and none of it lands beyond the fence: %s" % [out])
	room = await _enter("ambush")
	await frames(3)
	while room.state == "shut":
		for enemy in world.enemies.duplicate():
			if enemy.home_place == world.here:
				world.kill(enemy)
		await frames(3)
	check(room.doors.all(func(tile): return world.level.tile_at(tile) == Level.FLOOR), "then the gates open")
	check(world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(room.pos) < 60.0).size() == 2, "and a relic choice appears %s" % [world.things.filter(func(thing): return thing.pos.distance_to(room.pos) < 300.0)])
	check(world.seals == 1, "with a wax seal")


## Every number on a growth's card, measured.
func _cards_tell_the_truth() -> void:
	for pair: Array in [[Content.SYNERGIES.fungal_cap, "cap_cloud"], [Content.SYNERGIES.splinter, "splinter"], [Content.CURSED.candle, "burn"]]:
		check(" %d damage a second" % roundi(Strength.now[pair[1]]) in pair[0].text, pair[0].name + " says how much")
	for pair: Array in [[Content.SYNERGIES.funeral, "body"], [Content.SYNERGIES.wrong_side, "brawl"], [Content.SYNERGIES.carried, "thrown"]]:
		check(" %d damage" % roundi(Strength.now[pair[1]]) in pair[0].text, pair[0].name + " says how much")
	check(Strength.now.wet_venom == 1.5, "half as much again")
	var first := {}  # how far it reached at tier 1; the later cards say how much further that is now
	var further := func(id: String, far: float) -> Array:
		if not first.has(id):
			first[id] = far
			return []
		return [100.0 * (far / first[id] - 1.0)]
	for times in [1, 2, 3]:
		var worth := {}
		for id: String in Content.MUTATIONS:
			await fresh()
			player.mutations.assign([id])
			player.tiers = {id: times}
			var grub = dummy("grub", Vector2(70, 0))
			grub.stats.merge({"hp": 1000.0, "steady": 0.0}, true)
			grub.hp = 1000.0
			var lost := func() -> float: return (1000.0 - grub.hp) / player.power()
			match id:
				"spore_burst":
					world.kill(dummy("turnip", Vector2(300, 0)))
					worth[id] = [world.clouds[0].dps] + further.call(id, world.clouds[0].radius)
				"festering":
					grub.set_physics_process(false)  # or the poison is at work before it is read
					Bot.push("aim_", Vector2.RIGHT)
					await hold("shovel", 0.02)
					worth[id] = [100.0 * grub.venom / player.shovel_damage(), grub.poison, grub.poison_left, 100.0 - 100.0 * Strength.now.sick[times]]
				"comfy_rot":
					player.pack.bloom = 100.0
					await frames(3)
					grub.hp = 1000.0
					await seconds(1.0)
					worth[id] = [1000.0 - grub.hp] + further.call(id, player.gas_reach())
				"mold":
					for i in times:
						player.grace_left = 0.0
						player.hurt(9999.0, null)
					worth[id] = [player.hp] if player.mold_used == times and world.over == "" else [-1]
				"thorns":
					player.hurt(1.0, grub)
					worth[id] = [1000.0 - grub.hp]
				"pumpkin":
					var reach: float = 0.0
					for gap in range(120, 230):  # who is just reached
						if gap <= player.WAKE_REACH * player.by_tier("pumpkin", 1.0, 1.0, 1.25, 1.5):
							reach = gap
					var edge: Array = [dummy("grub", Vector2(0, reach - 1.0)), dummy("grub", Vector2(0, -reach - 3.0))]
					edge[0].position = player.position + Vector2(0, reach - 1.0 + edge[0].stats.radius)
					edge[1].position = player.position - Vector2(0, reach + 3.0 + edge[1].stats.radius)
					for body in edge:
						body.hp = 1000.0
					await hold("play_dead", 0.95)
					await frames(2)
					check(edge[0].hp < 1000.0 and edge[1].hp == 1000.0, "Pumpkin Wake, tier %d: reaches %d and no further" % [times, reach])
					worth[id] = [lost.call()] + further.call(id, player.WAKE_REACH * player.by_tier("pumpkin", 1.0, 1.0, 1.25, 1.5))  # to the pixel above, here to the percent
				"roots":
					player.hp = 1.0
					player.pack.bloom = 20.0
					player._compost(20.0)
					worth[id] = [100.0 * ((player.hp - 1.0) / 10.0 - 1.0)]
				"sap":
					player.pack.bloom = 50.0
					player.tea = 3.0
					player._spray(1.0)
					worth[id] = [100.0 * (player.spray_reach() / player.worn.reach - 1.0), 100.0 * (player.spray_damage() / player.power() / player.worn.damage - 1.0), ["1.4 times", "twice", "2.9 times"][times - 1] if near(player.worn.cost / (3.0 - player.tea), [1.4, 2.0, 2.9][times - 1], 0.05) else "something else"]
				"paws":
					Bot.push("", Vector2.LEFT)
					await hold("dash", 0.01)
					worth[id] = [player.DASH_COOLDOWN * player.by_tier("paws", 1.0, 0.6, 0.5, 0.33)]
					check(near(player.dash_cooldown, worth[id][0], 0.05), "and that is when the dash is ready")
				"tunnel":
					Bot.push("", Vector2.RIGHT)
					await hold("dash", 0.2)
					worth[id] = [lost.call()]
				"claw":
					worth[id] = [100.0 * (player.held.every / player.shovel_time() - 1.0)]
				"boiling":
					worth[id] = [Strength.now.gob]
					if times == 2:
						worth[id] += [Strength.now.puddle, world.sprouts.PUDDLE_TIME]
					elif times == 3:
						worth[id].append(Strength.now.wave)
				"snapdragons": worth[id] = [Strength.now.bite, world.sprouts.GRIP] if times == 3 else [Strength.now.bite]
				"volunteers": worth[id] = [player.VOLUNTEER, player.VOLUNTEER_TIME]
				"good_arm": worth[id] = [Strength.now.thrown, "%d%%" % roundi(100.0 * Strength.now.arm[times] - 100.0)]
				"unmade_bed": worth[id] = [world.sprouts.BED_AFTER, world.sprouts.BED_HOLDS, "%d%%" % roundi(100.0 * Strength.now.bed_heals - 100.0)]
				"hedgehog": worth[id] = [Strength.now.quill, player.by_tier(id, 0, 5, 8, 8)]
				_: worth[id] = []
			Bot.release_all()
			var says := Content.does(id, times)
			for number in worth[id]:
				var written: String = number if number is String else str(snappedf(number, 0.01)) if number < 1.0 else str(roundi(number))
				check(RegEx.create_from_string("(^|[^0-9.])" + written.replace(".", "\\.") + "([^0-9.]|$)").search(says) != null, "%s, tier %d: the card says %s (%s)" % [id, times, written, says])


## Each boss has at least a fifth more health than the one before, whoever starts afresh in his world and whoever falls into it, on every difficulty.
func _boss_health() -> void:
	for id in Ledger.DIFFICULTIES:
		world.progress.choose(id)
		for falls in [false, true]:
			await fresh()
			var bars := []
			for nth in Content.STRATA.size():
				world.descended = nth if falls else 0
				bars.append(dummy(Content.STRATA[nth].boss, Vector2(400, 0)).hp)
				check(near(bars[-1], Content.ENEMIES[Content.STRATA[nth].boss].hp * Ledger.DIFFICULTIES[id].hp * Strength.now.fall_hp[world.descended], 1.0), "what stands in content.gd is what he has")
				check(nth == 0 or bars[nth] >= bars[nth - 1] * 1.2 - 1.0, "%s, %s: every boss has a fifth more than the last %s" % [id, "after the fall" if falls else "afresh", bars])
	world.progress.choose("medium")


## Whoever is poisoned hits less hard, for as long as it is in him.
func _sick() -> void:
	for times in [1, 2, 3]:
		await fresh()
		player.mutations.assign(["festering"])
		player.tiers = {"festering": times}
		var grub = dummy("grub", Vector2(70, 0))
		grub.hp = 100000.0
		var full: float = grub.stats.damage
		player.aim = Vector2.RIGHT
		player.facing = player.aim
		await hold("shovel", 0.1)
		await seconds(0.3)
		check(near(grub.stats.damage, full * Strength.now.sick[times], 0.01), "tier %d: whoever is poisoned hits with %d%% of his strength" % [times, roundi(Strength.now.sick[times] * 100.0)])
		grub.harden(1)
		await seconds(9.0)
		check(grub.venom <= 0.0 and grub.poison_left <= 0.0 and near(grub.stats.damage, full * (1.0 + Strength.now.angry_damage), 0.01), "and with all of it once he is over it %.2f %.2f" % [grub.stats.damage, full])
	await fresh()
	player.mutations.assign(["festering"])
	player.tiers = {"festering": 3}
	var count = dummy("count", Vector2(200, 0))
	count.awake = true
	count._enter()
	count._switch("rest", 1000.0)
	var whole: float = count.stats.damage
	count.poison_left = 1.0
	await frames(3)
	count._grow(5)
	check(near(count.stats.damage, whole * 1.25 * 0.7, 0.01), "the Count too, however much he has eaten")
	count.poison_left = 0.0
	await frames(3)
	check(near(count.stats.damage, whole * 1.25, 0.01), "and then he has the whole of it back %.1f %.1f" % [count.stats.damage, whole])


func _tiers() -> void:
	await fresh()
	for id: String in Content.MUTATIONS:
		check(Content.MUTATIONS[id].more.size() == player.TIERS - 1, id + " says what every tier does")
	var said := [player.spray_reach(), player.shovel_time(), player.gas_reach(), player.max_hp(), player.power()]
	for times in 3:
		for id in ["sap", "claw", "comfy_rot"]:
			player.grow(id)
		var now := [player.spray_reach(), player.shovel_time(), player.gas_reach(), player.max_hp(), player.power()]
		check(now[0] > said[0] and now[1] < said[1] and now[2] > said[2] and now[3] > said[3] and now[4] > said[4], "tier %d is better than the one before" % (times + 1))
		said = now
	check(player.mutations.size() == 3 and player.growths() == 9 and player.tier("sap") == 3 and player.tier("roots") == 0, "growing again raises the tier")
	check(player.mutation_cost() == 45.0 + 17.0 * 9.0 + 90.0, "each one costs more than the last, and from the tenth on much more")
	for i in 40:
		player._sprout()
		check(player.choices.size() == 3 and player.choices.all(func(id): return player.tier(id) < 3), "never anything that is grown out")
		player.choices.clear()
	await fresh()
	for times in 2:
		player.grow("mold")
	player.hp = 1.0
	player.hurt(50.0, null)
	player.grace_left = 0.0
	player.hurt(500.0, null)
	check(world.over == "" and player.mold_used == 2 and player.news.ends_with("the last time"), "Stubborn Mold, tier 2: two killing blows, and it says which was the last")
	player.grace_left = 0.0
	player.hurt(500.0, null)
	check(world.over == "lost", "but not three")
	await fresh()
	for times in 3:
		player.grow("mold")
	player.hp = 1.0
	var left := []
	for i in 600:  # two blows and a cloud in every single frame
		if world.over != "":
			break
		player.hurt(86.0, null, "count")
		player.hurt(86.0, null, "count")
		player.sicken(0.3, "count")
		if left.is_empty() or left[-1] != 3 - player.mold_used:
			left.append(3 - player.mold_used)
		await frames(1)
	check(left == [2, 1, 0] and world.over == "lost", "tier 3: the blows may come as thick as they like, none of the three is skipped %s" % [left])


func _threat() -> void:
	await fresh()
	var turnip = dummy("turnip", Vector2(400, 0))
	var hp: float = turnip.hp
	var damage: float = turnip.stats.damage
	for id in ["roots", "sap"]:
		for times in 3:
			player.grow(id)
	check(world.threat == 0 and turnip.hp == hp, "two growths at their last tier: nobody minds")
	for times in 3:
		player.grow("thorns")
	check(world.threat == 1 and near(turnip.hp, hp * 1.05, 0.1) and near(turnip.stats.damage, damage * 1.03, 0.1) and turnip.stats.again, "the third: they get tougher and rush twice")
	check(near(dummy("turnip", Vector2(-400, 0)).stats.hp, hp * 1.05, 0.1), "whoever comes later is as tough")
	var needler = dummy("needler", Vector2(300, 100))
	needler.last_known = player.position
	needler._attack()
	check(world.darts.size() == 3, "needles come in threes")
	var grub = dummy("grub", Vector2(200, 100))
	grub._attack()
	check(world.blasts.size() == 1, "and the ground cracks a second time")
	for id in ["mold", "claw", "worm"]:
		for times in 3:
			player.grow(id)
	check(world.threat == 2, "six: the next step")
	var large := 0
	for i in 60:
		large += 1 if dummy("grub", Vector2(300, 0)).grown > 1.0 else 0
	check(large > 3 and large < 25, "some are overgrown: %d of 60" % large)
	await fresh()
	check(world.threat == 0, "a new grave is quiet again")


## One growth to each place, six relics, pairs worked out afresh, and the same offers for everybody in a Daily Grave.
func _limits() -> void:
	for id: String in Content.MUTATIONS:
		check(Content.PLACES.has(Content.MUTATIONS[id].place), id + " has its place")
	check(Content.places() == 8, "all eight have something to grow by now")
	await fresh()
	for times in 3:
		player.grow("thorns")
	player.grow("claw")
	var had := [player.max_hp(), player.power(), player.growths(), player.mutation_cost()]
	check(player.next_tier("pumpkin") == 3 and player.in_place_of("pumpkin") == "thorns" and player.in_place_of("thorns") == "", "it would take the place of the Thorns, and their tier")
	player.grow("pumpkin")
	check(player.mutations == ["pumpkin", "claw"] and player.tier("pumpkin") == 3 and player.tier("thorns") == 0, "and so it does")
	check(had == [player.max_hp(), player.power(), player.growths(), player.mutation_cost()], "nothing is lost by it, and the next one costs the same")
	player.grow("festering")
	check(player.tier("festering") == 1 and not player.grew("claw"), "a first tier stays a first tier")
	player._sprout()
	player.grow("")
	check(player.choices.is_empty() and player.mutations == ["pumpkin", "festering"], "he may leave all three")

	# --- a full body
	await fresh()
	for id in ["worm", "thorns", "spore_burst", "mold", "claw", "paws", "roots", "undertow"]:
		for times in 3:
			player.grow(id)
	check(player.growths() == 24 and player.mutation_cost() == 200.0 and world.threat == 2, "eight times three is everything, a change costs 200, and vermin are no angrier than at seven times three")
	player.mold_used = 3
	for i in 40:
		player._sprout()
		check(player.choices.size() == 3 and player.choices.all(func(id): return not player.grew(id)), "then only something else is on offer")
		player.choices.clear()
	player.grow("comfy_rot")
	for i in 40:
		player._sprout()
		check("mold" not in player.choices, "and no mold that is used up")
		player.choices.clear()

	# --- pairs come and go
	await fresh()
	for id in ["spore_burst", "pumpkin", "spore_burst"]:
		player.grow(id)
	check(player.synergies.is_empty(), "a tier 1 joins in with nobody")
	player.grow("pumpkin")
	check(player.synergies == ["fungal_cap"], "at tier 2 it does")
	var then := {"spore_burst": 2, "thorns": 2}
	check(player.changes(then, []) == "Ends Fungal Cap" and player.changes(player.grown(), ["truffle"]) == "Wakes Splinter Truffles", "and a card can say so before")
	player.grow("thorns")
	check(player.synergies.is_empty(), "the pair ends when half of it goes")

	# --- the belt
	picks = false  # nobody answers for him
	await fresh()
	var seeds: int = world.progress.seeds
	var held: Array = ["nail", "jar_lid", "pack", "spats", "button", "wick"]
	for id: String in held:
		player.take_relic(id)
	player.pack.bloom = player.pack_max()
	player.hp = player.max_hp()
	world.offer_relics(player.position, Content.RELICS)
	await frames(2)
	var wanted: String = world.usable().id
	await hold("use", 0.05)
	check(world.asking.get("id") == wanted and player.relics == held and world.things.size() == 2, "the seventh relic asks first")
	world.swap("")
	check(world.asking.is_empty() and player.relics == held and world.things.size() == 2, "he may leave it where it lies")
	await hold("use", 0.05)
	world.swap("jar_lid")
	check(player.relics.size() == 6 and wanted in player.relics and "jar_lid" not in player.relics and world.things.is_empty(), "or one goes back for it")
	check(player.hp <= player.max_hp(), "and its health with it")
	check(world.progress.seeds == seeds and world.piles.is_empty(), "neither what he left nor what went back pays anything")
	player.take_relic("salts", "pack")
	check(near(player.pack_total(), player.pack_max(), 0.01), "without Deep Pockets the jar holds no more than it can")
	world.things.append({"kind": "relic", "id": "nail", "pos": player.position, "group": 999, "cursed": false, "place": -1})
	await frames(2)
	await hold("use", 0.05)
	check(world.asking.is_empty() and world.things.is_empty() and world.progress.seeds == seeds and world.piles.any(func(pile): return near(pile.amount, world.SPARE, 0.01)), "one he has already crumbles into mulch, with a full belt too, and asks nothing")
	world.piles.clear()
	player.dandelion_used = true
	for i in 60:
		world.offer_relics(player.position, Content.RELICS)
		check(world.things.all(func(thing): return thing.id != "dandelion"), "no second dandelion in one run")
		world.things.clear()

	# --- its seal is earned whether he takes the relic or not
	var room := await _enter("vigil")
	var seals: int = world.seals
	for id: String in held:
		player.take_relic(id)
	player.position = room.pos
	world.things.assign([{"kind": "relic", "id": "gloves", "pos": player.position, "group": 998, "cursed": false, "place": world.level.places.find(room)}])
	await frames(2)
	await hold("use", 0.05)
	check(room.state == "done" and world.seals == seals + 1 and world.asking.get("id") == "gloves", "a mini dungeon is done although his belt is full")
	world.swap("")
	await hold("use", 0.05)
	check(world.seals == seals + 1, "but only once")
	world.swap("")

	picks = true

	# --- everybody in a Daily Grave
	var seen := []
	for i in 2:
		await fresh()
		world.daily = "2026-12-24"
		for j in i * 7:  # whatever else the dice have decided
			world.rng.randi()
		player.composted = {"rotten": 9.0, "bloom": 5.0, "burrow": 1.0}
		player._sprout()
		var first: Array = player.choices.duplicate()
		player.grow(first[0])
		player.composted = {"rotten": 9.0, "bloom": 5.0, "burrow": 1.0}
		player._sprout()
		world.offer_relics(player.position, Content.RELICS)
		seen.append([first, player.choices.duplicate(), world.things.map(func(thing): return thing.id)])
		player.choices.clear()
		world.daily = ""
	check(seen[0] == seen[1], "the same offers for whoever has done the same: %s" % [seen[0]])


func _guards() -> void:
	world.progress.keys.assign(Content.STRATA.map(func(entry): return entry.boss))
	for strata in Content.STRATA.size():
		world.progress.strata = strata
		var room := await _enter("loot")
		var name: String = Content.STRATA[strata].name
		check(world.level.places.filter(world.holds_seal).size() == 5, name + ": five places hold a seal")
		check(world.enemies.filter(func(enemy): return enemy.seal).size() == 2, name + ": two mini-bosses stand about, the third is buried")
		var guards = world.enemies.filter(func(enemy): return enemy.seal and enemy.home_place == world.level.places.find(room))
		check(guards.size() == 1 and guards[0].asleep and guards[0].title == Content.STRATA[strata].guards.loot.name, name + ": one of them sleeps by the relics")
		if guards.is_empty():
			continue
		var guard = guards[0]
		check(not world.level.blocked(guard.position, 16.0), name + ": and not inside a wall")
		player.position = world.level.slide(guard.position, Vector2(70, 0), 14.0)
		await seconds(1.5)
		check(guard.asleep and not guard.alert and world.guard() == null and player.hp == player.max_hp(), name + ": it lets you walk right past")
		var brawler: Node2D = world.spawn("grub", guard.position + Vector2(160, 0))
		brawler.alert = true
		guard.hurt(10.0, Vector2.ZERO, true)
		check(guard.asleep and guard.hp == guard.stats.hp, name + ": it sleeps through your fight with somebody else")
		world.enemies.erase(brawler)
		brawler.queue_free()
		guard.hurt(10.0, Vector2.ZERO, true)
		check(not guard.asleep and world.guard() == guard, name + ": until you hit it")
		await seconds(1.9)
		check(player.hp < player.max_hp(), name + ": whoever stays close gets stamped on")
		check(guard.recover_left > 0.4, name + ": and then it needs a moment")
		var before: int = world.enemies.size()
		player.hp = player.max_hp()
		guard.hurt(guard.hp - guard.stats.hp * 0.4, Vector2.ZERO, true)
		guard.hurt(1.0, Vector2.ZERO, true)
		check(world.enemies.size() == before + 3, name + ": at half its health it calls for help, once")
		guard.hurt(9999.0, Vector2.ZERO, true)
		check(world.seals == 1 and room.state == "done" and not world.holds_seal(room), name + ": its seal is yours")
		player.position = guard.position + Vector2(300, 0)
	world.progress.strata = 0
	world.progress.keys.clear()


func _beetle() -> void:
	await fresh()
	var beetle = dummy("beetle", Vector2(200, 0))
	beetle.hurt(100.0, Vector2.ZERO)
	check(near(beetle.stats.hp - beetle.hp, 30.0), "the beetle's shell turns 70% of a hit")
	beetle.recover_left = 0.0
	beetle.position = player.position + Vector2(300, 0)
	player.position.x -= 200.0
	var stunned := false
	for i in 400:
		if beetle.rush_left > 0.0 and beetle.position.distance_to(player.position) < 300.0:
			player.position.y = 200.0
		await physics_frame
		stunned = stunned or beetle.dazed
	check(stunned, "a beetle that charges into a wall is dazed")
	beetle.dazed = true
	var hp: float = beetle.hp
	beetle.hurt(50.0, Vector2.ZERO)
	check(near(hp - beetle.hp, 50.0), "and then takes full damage")
	world.kill(beetle)
	check(world.things.size() == 2, "it leaves a relic choice")


func _duke() -> void:
	var room := await _enter("boss")
	player.position.y += 200.0
	await frames(3)
	check(not world.boss.awake and room.doors.all(func(tile): return world.level.tile_at(tile) == Level.SHUT), "the Duke's gate is shut without seals")
	var inside: Vector2 = player.position
	player.position = world.level.places[0].pos
	world.seals = 3
	await frames(2)
	check(room.doors.all(func(tile): return world.level.tile_at(tile) == Level.FLOOR), "three seals open it")
	player.position = inside
	await frames(3)
	check(room.state == "shut" and world.boss.awake, "the Duke wakes and the gates close")
	player.hp = 100000.0
	var seen := {}
	for i in 900:
		player.grace_left = 0.0
		await physics_frame
		seen[world.boss.mode] = true
		seen["bombs"] = seen.has("bombs") or not world.blasts.is_empty()
	check(seen.has("charge") and seen.bombs, "he charges and throws bombs")
	check(player.hp < 99980.0, "he hurts someone who just stands there")
	_mixes(world.boss)
	world.boss.hp = world.boss.stats.hp * 0.5
	await frames(3)
	check(world.boss.broken and world.boss.buried, "at half health he goes underground")
	var hp: float = world.boss.hp
	world.boss.hurt(100.0, Vector2.ZERO)
	check(world.boss.hp == hp, "where nothing can hurt him")
	for i in 300:
		await physics_frame
		if not world.boss.buried:
			break
	world.boss.hurt(100.0, Vector2.ZERO)
	check(world.boss.hp < hp, "until he comes up")
	Input.action_press("play_dead")
	await seconds(0.7)
	check(not world.boss.alert, "he loses sight of a corpse too")
	Input.action_release("play_dead")
	await _duke_below(room)
	world.boss.buried = false
	world.boss.hurt(10000.0, Vector2.ZERO)
	check(world.over == "" and world.descent > 0.0 and world.boss == null, "beating him opens the way down")


## No boss keeps to an order, and none does the same twice in a row.
## The Widow and the General say how to get through what protects them: three times at most, and never once you have done it.
func _hints(boss: Node2D, word: String) -> void:
	var said := func(opened: bool) -> int:
		boss.opened = opened
		boss._offered = 0
		var times := 0
		for i in 80:
			world.player.news = ""
			boss.set("buried", false)
			boss._choose()
			if word in world.player.news:
				times += 1
				for part: String in world.player.news.split(": ", true, 1):
					check(preload("res://ui/ink.gd").width(part, 22) + 64.0 <= 800.0, "the hint fits: " + part)
		return times
	check(said.call(false) == 3 and said.call(true) == 0, "%s says how to get through, until you have" % boss.kind)
	world.player.news = ""
	world.player.news_left = 0.0


func _mixes(boss: Node2D) -> void:
	var done := []
	for i in 80:
		boss.dazed = false
		boss.set("buried", false)
		boss._choose()
		done.append(boss.last_move)
		world.blasts.clear()
		world.wires.clear()
		world.cocoons.clear()
		world.piles.clear()
	var twice := 0
	var follows := {}  # what came after each move
	for i in range(1, done.size()):
		twice += int(done[i] == done[i - 1])
		follows[done[i - 1]] = follows.get(done[i - 1], {})
		follows[done[i - 1]][done[i]] = true
	check(follows.size() >= 3 and follows.values().all(func(next): return next.size() >= 2), "%s: no fixed order: %s" % [boss.kind, follows])
	check(twice == 0, "%s: never the same twice in a row" % boss.kind)
	_alone(boss)
	boss.set("buried", false)
	boss.windup_left = 0.0
	boss._switch("rest", 5.0)


## Sends the Duke down for one burst of this kind and returns the circle he warns with.
func _dive_as(burst: String) -> Dictionary:
	var duke = world.boss
	world.blasts.clear()
	_alone(duke)
	duke.position = world.level.places[1].pos + Vector2(0, -250)
	duke.dazed = false
	duke.buried = true
	duke._hops = 0
	duke._haste = 1.0
	duke._dived = 0.0
	duke._shadow = {}
	duke.last_move = burst
	if burst == "hush":
		duke._hush()
	else:
		duke._switch("dive", duke.DIVE_TIME)
	for i in 200:
		await physics_frame
		if not world.blasts.is_empty():
			return world.blasts[0]
	return {}


## The ways he comes up, what gives each away, and how each is beaten.
func _duke_below(room: Dictionary) -> void:
	var duke = world.boss
	duke.broken = true
	duke.hp = duke.stats.hp * 0.4
	player.hp = 1000000.0
	var before := ""
	var again := 0
	for i in 300:
		var burst: String = duke._pick({"cut": 1.0, "shadow": 1.0, "hush": 5.0})
		again += int(burst == before)
		before = burst
	check(again == 0, "never the same burst twice in a row")

	player.position = room.pos + Vector2(200, 200)
	Input.action_press("up")
	var circle := await _dive_as("cut")
	check((circle.pos - player.position).dot(duke.pace.normalized()) > 50.0, "walk on, and he comes up in front of you")
	Input.action_release("up")

	player.position = room.pos
	circle = await _dive_as("shadow")
	Input.action_press("up")
	await seconds(0.3)
	check(circle.pos.distance_to(room.pos) > 30.0, "one circle follows you")
	await seconds(duke.RISE_WARNING - duke.SHADOW_LOCK - 0.25)
	var stopped: Vector2 = circle.pos
	await seconds(0.15)
	check(circle.pos == stopped and world.blasts.has(circle), "and stops before the blow, in time for a dash")
	Input.action_release("up")

	player.position = room.pos
	duke.position = room.pos + Vector2(0, -250)
	duke._pick({"hush": 1.0})
	duke.last_move = "hush"
	world.blasts.clear()
	_alone(duke)
	duke.buried = true
	duke._hops = 0
	duke._hush()
	await frames(3)
	check(duke.spots.size() == 3 and duke.spots.filter(func(spot): return spot.real).size() == 1 and world.blasts.is_empty(), "the soil trembles in three places, and one is his")
	var real: Dictionary = duke.spots.filter(func(spot): return spot.real)[0]
	for i in 100:
		await physics_frame
		if not world.blasts.is_empty():
			break
	check(world.blasts.size() == 1 and world.blasts[0].pos.distance_to(real.pos) < 6.0, "that is where he comes up")
	check(duke.squad().size() == 2 and duke.squad().all(func(enemy): return enemy.kind == "turnip" and enemy.recover_left > 0.5), "the others were turnips, and they need a moment")
	for i in 3:
		duke.spots.assign([{"pos": room.pos, "real": true}, {"pos": room.pos, "real": false}, {"pos": room.pos, "real": false}])
		duke._show_himself()
	check(duke.squad().size() <= duke.LITTER, "he never drags up more than %d at a time: %d" % [duke.LITTER, duke.squad().size()])

	player.position = room.pos
	await _dive_as("roots")
	while duke.buried:
		await physics_frame
	check(duke.dazed and duke.mode == "rest" and duke.clock > 2.0, "after the last burst he is stuck")
	var hp: float = duke.hp
	duke.hurt(100.0, Vector2.ZERO)
	check(near(hp - duke.hp, 140.0), "and every blow counts for more")
	var roots: Array = world.blasts.filter(func(blast): return blast.has("root"))
	check(roots.size() >= 12, "roots run out from him: %d" % roots.size())
	for far in [170.0, 240.0, 320.0]:
		var between: Vector2 = duke.position + Vector2.from_angle(duke.position.angle_to_point(duke.last_known) + PI / duke.ROOT_LINES) * far
		check(roots.all(func(blast): return blast.pos.distance_to(between) > blast.radius + player.RADIUS), "with room between them %d away" % far)

	player.position = room.pos
	await seconds(0.2)
	duke._missed_at = Vector2.INF
	Input.action_press("play_dead")
	await seconds(0.8)
	player.hp = 1000000.0  # composting has brought it back to normal
	var met := []
	for i in 2:
		circle = await _dive_as("cut")
		met.append(circle.pos.distance_to(player.position) < circle.radius)
		while duke.buried:
			await physics_frame
	Input.action_release("play_dead")
	player.hp = 1000000.0
	check(met == [false, true], "a corpse he misses, but only once in the same spot: %s" % [met])

	duke.hp = duke.stats.hp * 0.15
	duke.last_move = ""
	duke._switch("rest", 0.0)
	var bursts: Array[float] = []
	var gaps: Array[float] = []
	var time := 0.0
	for i in 60 * 40:
		_alone(duke)
		duke.hp = duke.stats.hp * 0.15
		await physics_frame
		time += 1.0 / 60.0
		for blast in world.blasts:
			if blast.radius == duke.RISE_REACH and not blast.has("told") and blast.left < 0.05:
				blast.told = true
				bursts.append(time)
				gaps.append(blast.pos.distance_to(player.position))
	var least := INF
	for i in range(1, bursts.size()):
		least = minf(least, bursts[i] - bursts[i - 1])
	check(bursts.size() >= 12 and least > player.DASH_COOLDOWN + player.DASH_TIME, "at the end he comes quickly, but a dash is ready each time: %d bursts, %.2f s apart at least" % [bursts.size(), least])
	check(gaps.max() < 380.0, "and never far from you: %d" % gaps.max())


## The second world: wires, cocoons, thorns, its own vermin and the Widow.
func _catacombs() -> void:
	await fresh()
	world.wires.append({"a": player.position + Vector2(60, -60), "b": player.position + Vector2(60, 60)})
	Bot.push("", Vector2.RIGHT)
	await seconds(0.4)
	check(player.snared_left > 0.0 and world.wires.is_empty() and near(player.hp, 100.0 - world.WIRE_DAMAGE), "a tripwire snares and hurts once")
	await fresh()
	world.wires.append({"a": player.position + Vector2(60, -60), "b": player.position + Vector2(60, 60)})
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	check(world.wires.is_empty() and player.hp == 100.0, "the shovel cuts a tripwire")
	await fresh()
	world.wires.append({"a": player.position + Vector2(60, -60), "b": player.position + Vector2(60, 60)})
	Bot.push("", Vector2.RIGHT)
	await hold("dash", 0.15)
	check(world.wires.size() == 1 and player.snared_left == 0.0, "a dash jumps a tripwire")

	await fresh()
	var grub = dummy("grub", Vector2(130, 0))
	for x in [70.0, 160.0]:
		world.cocoons.append({"pos": player.position + Vector2(x, 0), "fuse": -1.0, "hatch": -1.0})
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.05)
	Bot.push("", Vector2.LEFT)
	await seconds(0.45)
	Bot.release_all()
	await seconds(0.6)
	check(world.cocoons.is_empty() and (not is_instance_valid(grub) or grub.hp <= 60.0), "a cocoon bursts, hurts vermin and lights the next")

	await fresh()
	world.shoot(player.position + Vector2(300, 0), Vector2.LEFT, 20.0, null, "")
	await seconds(1.0)
	check(near(player.hp, 80.0) and world.darts.is_empty(), "a thorn hurts")
	await fresh()
	Input.action_press("play_dead")
	await seconds(0.2)
	world.shoot(player.position + Vector2(300, 0), Vector2.LEFT, 20.0, null, "")
	await seconds(1.2)
	check(player.hp == 100.0, "thorns fly over a corpse")
	await fresh()
	grub = dummy("grub", Vector2(320, 0))
	world.shoot(player.position + Vector2(250, 0), Vector2.LEFT, 20.0, null, "")
	Bot.push("aim_", Vector2.RIGHT)
	while world.darts[0].pos.x - player.position.x > 90.0:
		await physics_frame
	Input.action_press("shovel")
	await seconds(0.7)
	check(player.hp == 100.0 and near(grub.hp, 130.0 - 20.0 * world.BATTED), "a thorn hit with the shovel flies back harder")

	await fresh()
	var mole = world.spawn("mole", player.position + Vector2(300, 0))
	mole.alert = true
	mole.last_known = player.position
	await seconds(0.3)
	mole.hurt(50.0, Vector2.ZERO)
	check(mole.under and mole.hp == 150.0, "a mole under the soil cannot be hurt")
	Input.action_press("play_dead")
	await seconds(4.0)
	check(player.hp < 100.0, "and it finds a corpse")

	await fresh()
	var bearer = dummy("pallbearer", Vector2(60, 0))
	bearer.guard = Vector2.LEFT
	bearer.hurt(100.0, Vector2.ZERO)
	check(near(bearer.hp, bearer.stats.hp - 100.0 * bearer.COFFIN), "the coffin turns a blow from the front")
	bearer.guard = Vector2.RIGHT
	bearer.hurt(100.0, Vector2.ZERO)
	check(near(bearer.hp, bearer.stats.hp - 100.0 - 100.0 * bearer.COFFIN), "but not from behind")
	bearer.guard = Vector2.LEFT
	world._pop({"pos": bearer.position})
	check(bearer.dazed and not bearer.shielded(player.position), "a cocoon makes it drop the coffin")

	world.progress.keys = [] as Array[String]
	world.progress.strata = 1
	await fresh(7, false)
	check(world.strata.boss == "duke" and world.progress.open_strata() == 1, "strata 2 stays shut without the Duke's key")
	world.progress.keys = ["duke"] as Array[String]
	world.progress.strata = 1
	var room := await _enter("loom")
	player.hp = 1000.0
	check(world.strata.boss == "widow", "the Duke's key opens strata 2")
	await seconds(5.0)
	check(player.hp < 1000.0, "the Loom shoots thorns")
	player.position = room.pos
	await frames(2)
	await hold("use", 0.05)
	check(world.seals == 0, "its threads hold the relic")
	for loom in world.looms:
		world.darts.append({"pos": loom.pos + Vector2(60, 0), "way": Vector2.LEFT, "damage": 18.0, "left": 1.0, "owner": player})
	await seconds(0.3)
	check(world.looms.all(func(loom): return loom.quiet), "a stone hit by a batted thorn falls silent")
	player.position = room.pos
	await frames(2)
	await hold("use", 0.05)
	check(world.seals == 1 and room.state == "done", "then its relic comes free, with a seal")

	room = await _enter("nursery")
	await frames(3)
	check(room.state == "awake" and world.cocoons.any(func(cocoon): return cocoon.hatch > 0.0), "the Nursery's cradles begin to rock when you come close")
	var held: Dictionary = world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(room.pos) < 100.0)[0]
	check(world.is_bound(held), "and hold the relic")
	player.hp = 100000.0
	await seconds(world.NURSERY_FIRST + 1.0)
	var hatched: Array = world.enemies.filter(func(enemy): return enemy.kind == "briarling")
	check(hatched.size() == 1, "one after the other they hatch")
	world.cocoons = world.cocoons.filter(func(cocoon): return cocoon.get("place", -1) != held.place)
	check(world.is_bound(held), "the relic waits for the hatchlings too")
	world.kill(hatched[0])
	check(not world.is_bound(held), "and comes free when nothing is left")

	room = await _enter("boss")
	world.seals = 3
	await frames(3)
	player.position = room.pos + Vector2(0, 250)
	player.hp = 100000.0
	await frames(3)
	var widow = world.boss
	check(widow.awake and room.state == "shut", "the Widow wakes")
	var before: float = widow.hp
	widow.hurt(100.0, Vector2.ZERO)
	check(near(widow.hp, before - 100.0 * Strength.now.veil), "her veil stops most of a blow")
	widow.pierce()
	before = widow.hp
	widow.hurt(100.0, Vector2.ZERO)
	check(near(widow.hp, before - 100.0) and widow.torn_left > 0.0, "until her own thorn tears it")
	await seconds(14.0)
	check(player.hp < 99990.0, "she hurts someone who just stands there")
	Input.action_press("play_dead")
	var wept := false
	for i in 600:
		wept = wept or widow.mode == "weep"
		player.hp = 100000.0  # composting brings it back to normal
		await physics_frame
	check(wept, "she comes to weep over a corpse")
	Bot.release_all()
	_mixes(widow)
	_hints(widow, "thorns")
	world.darts.clear()
	player.position = room.pos + Vector2(0, 200)
	widow.position = room.pos
	widow.torn_left = 0.0
	widow._cuts = true
	widow._leaps = 1
	widow._leap()
	await seconds(widow.LEAP_TIME + 0.1)
	check(widow.mode == "bristle" and not widow.buried and world.darts.is_empty(), "where she lands she bristles first")
	player.position = room.pos + Vector2(0, -300)
	await seconds(widow.BRISTLE_TIME)
	check(world.darts.size() == 8 and widow.torn_left > 1.0, "and then thorns fly out all round, %d of them, and her veil hangs open" % world.darts.size())
	await frames(2)
	player.hp = 100000.0
	widow.buried = false
	widow.hp = widow.stats.hp * 0.5
	await frames(3)
	check(widow.broken and world.cocoons.any(func(cocoon): return cocoon.hatch > 0.0), "at half health her cradles start to rock")
	await seconds(9.0)
	check(world.enemies.any(func(enemy): return enemy.kind == "briarling"), "and hatch")
	widow.buried = false
	widow.torn_left = 1.0
	widow.hurt(100000.0, Vector2.ZERO)
	check(world.descent > 0.0 and world.progress.keys == ["duke", "widow"], "beating her gives the next key")
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0


## The third world: soldiers on the drum, shells you bat back, lantern caps, two mini dungeons and the General.
func _barracks() -> void:
	await fresh()
	for x in [-150, 150]:
		var soldier = world.spawn("private", player.position + Vector2(x, x * 0.4))
		soldier.alert = true
		soldier.last_known = player.position
	var together := false
	var alone := false
	for i in 220:
		await physics_frame
		var winding: int = world.enemies.filter(func(enemy): return enemy.windup_left > 0.0).size()
		together = together or winding == 2
		alone = alone or winding == 1
	check(together and not alone, "privates only strike on the drum, all at once")

	await fresh()
	world.lob(player.position + Vector2(300, 0), player.position, 20.0, null, "")
	await seconds(world.SHELL_TIME + 0.1)
	check(near(player.hp, 80.0), "a pumpkin shell hurts where it lands")
	await fresh()
	var gun = dummy("mortar", Vector2(300, 0))
	world.lob(gun.position, player.position, 20.0, gun, gun.kind)
	Bot.push("aim_", Vector2.RIGHT)
	await seconds(0.3)
	await hold("shovel", 0.05)
	check(world.blasts.size() == 1, "too early, and the shovel misses a shell")
	await seconds(world.SHELL_TIME - 0.65)
	await hold("shovel", 0.05)
	check(world.blasts.is_empty() and world.gourds.size() == 1, "in its last moments the shovel meets it")
	await seconds(0.6)
	check(player.hp == 100.0 and near(gun.hp, gun.stats.hp - world.GOURD_DAMAGE) and gun.dazed, "and it bursts on whoever fired it")
	await fresh()
	gun = world.spawn("mortar", player.position + Vector2(300, 0))
	await seconds(4.0)
	check(player.hp < 100.0 and gun.position.distance_to(player.position) > 200.0, "a mortar shells you from afar")
	gun.position = player.position + Vector2(100, 0)
	gun.windup_left = 0.0
	gun.recover_left = 0.0
	world.blasts.clear()
	await seconds(1.0)
	check(world.blasts.is_empty() and gun.position.distance_to(player.position) > 130.0, "but not from close by: it backs off")

	await fresh()
	world.spawn("hog", player.position + Vector2(260, 0))
	await hold("play_dead", 4.0)
	check(player.hp < 100.0, "a truffle hog finds a corpse")

	await fresh()
	var sergeant = world.spawn("sergeant", player.position + Vector2(200, 0))
	sergeant.alert = true
	sergeant.last_known = player.position
	await frames(3)
	check(sergeant.squad().size() == 3, "a sergeant whistles up three men")
	sergeant.hurt(60.0, Vector2.ZERO)
	check(sergeant.hp == sergeant.stats.hp and sergeant.squad().any(func(man): return near(man.hp, 15.0)), "who take the blows for him")
	for man in sergeant.squad():
		world.kill(man)
	sergeant.hurt(60.0, Vector2.ZERO)
	check(near(sergeant.hp, sergeant.stats.hp - 60.0) and world.piles.all(func(pile): return pile.amount < 5.0), "alone he feels them, and his men leave little mulch")
	player.hp = 100000.0
	await seconds(3.0)
	check(sergeant.squad().is_empty(), "for a while nobody comes")
	await seconds(world.enemies[0].CALL_TIME + 2.0)
	check(sergeant.squad().size() == 3, "then he whistles again")

	await fresh()
	world.shoot(player.position + Vector2(0, -200), Vector2.LEFT, 20.0, null, "", 2)
	var turned := false
	for i in 260:
		await physics_frame
		turned = turned or world.darts.any(func(dart): return dart.way.x > 0.9)
	check(turned, "a spore bounces off a wall")

	await fresh()
	world.watchers.append({"pos": player.position + Vector2(200, 0), "turn": PI, "lit": 0.0, "out": 0.0})
	Input.action_press("play_dead")
	await seconds(2.0)
	check(world.watchers[0].out == 0.0 and world.blasts.is_empty(), "a lantern cap passes over a corpse")
	Input.action_release("play_dead")
	world.watchers[0].turn = PI
	await seconds(world.BEAM_NOTICE + 0.2)
	check(world.watchers[0].out > 0.0 and world.blasts.size() == 3, "its light on anyone else brings three shells")
	world.watchers[0].pos = player.position + Vector2(60, 0)
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	check(world.watchers.is_empty(), "the shovel puts it out")

	await fresh()
	var trunk := Level.tile_of(player.position + Vector2(48, 0))
	player.position = Level.middle(trunk) + Vector2(-40, -30)
	world.level.set_tile(trunk, Level.TREE)
	var leaning = dummy("needler", Level.middle(trunk) + Vector2(19, -22) - player.position)
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.1)
	check(leaning.hp < leaning.stats.hp, "vermin leaning on a trunk can be hit")

	await fresh()
	for y in range(4, 14):
		world.level.set_tile(Vector2i(8, y), Level.WALL)
		world.level.set_tile(Vector2i(9, y), Level.POOL)
	var slit := false
	for y in range(5 * 48, 13 * 48, 6):
		slit = slit or range(8 * 48 + 20, 9 * 48 + 28, 4).any(func(x): return not world.level.blocked(Vector2(x, y), 2.0))
	check(not slit, "there is no slit between a bank and a pond to get stuck in")

	world.progress.keys = ["duke", "widow"] as Array[String]
	world.progress.strata = 2
	var room := await _enter("colours")
	check(world.strata.boss == "morell" and world.progress.open_strata() == 3, "the Widow's key opens strata 3")
	player.position = room.pos + Vector2(0, 90)
	player.hp = 100000.0
	await seconds(3.0)
	var raised: float = world.flag
	check(near(raised, 3.0 / world.FLAG_TIME, 0.03) and not world.darts.is_empty(), "your flag climbs while you stand by the pole, and the horns object")
	Input.action_press("play_dead")
	await seconds(1.0)
	check(world.flag < raised, "but not for a corpse")
	Input.action_release("play_dead")
	var held: Dictionary = world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(room.pos) < 200.0)[0]
	check(world.is_bound(held), "until then the relic is held")
	world.flag = 0.99
	player.hp = 100000.0
	await seconds(1.2)
	check(room.state == "up" and not world.is_bound(held), "at the top it comes free")
	player.position = held.pos
	await frames(2)
	await hold("use", 0.05)
	check(room.state == "done" and world.seals == 1, "with a seal")

	room = await _enter("range")
	player.hp = 100000.0
	check(world.targets.size() == 4, "four iron dummies stand on the Proving Ground")
	await seconds(4.0)
	check(world.blasts.any(func(blast): return blast.has("from")), "its guns shell you")
	held = world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(room.pos) < 200.0)[0]
	check(world.is_bound(held), "the dummies hold the relic")
	for target in world.targets.duplicate():
		world.lob(room.pos, target + Vector2(50, 0), 1.0, null, "")
	await seconds(world.SHELL_TIME + 0.1)
	check(world.targets.is_empty() and not world.is_bound(held), "shells that land by them break them")

	room = await _enter("boss")
	world.seals = 3
	await frames(3)
	player.position = room.pos + Vector2(0, 250)
	player.hp = 100000.0
	await frames(3)
	var morell = world.boss
	check(morell.awake and room.state == "shut", "the General wakes")
	var before: float = morell.hp
	morell.hurt(100.0, Vector2.ZERO)
	check(near(morell.hp, before - 100.0 * morell.Strength.now.cap), "his cap stops most of a blow")
	world._boom(morell.position, 100.0, 0.0, world.SHELL_DAZE, true)
	before = morell.hp
	morell.hurt(100.0, Vector2.ZERO)
	check(near(morell.hp, before - 100.0), "until a shell knocks it off")
	var seen := {}
	for i in 900:
		await physics_frame
		seen["men"] = seen.has("men") or not morell.squad().is_empty()
		seen["spores"] = seen.has("spores") or not world.darts.is_empty()
		seen["shells"] = seen.has("shells") or not world.blasts.is_empty()
	check(seen.men and seen.spores and seen.shells, "he whistles up men, blows spores and calls for shells")
	check(player.hp < 99980.0, "he hurts someone who just stands there")
	Input.action_press("play_dead")
	var saluted := false
	var buried := false
	for i in 900:
		player.hp = 100000.0
		await physics_frame
		saluted = saluted or morell.mode == "honours"
		buried = buried or morell.order == "Bury him!"
	check(saluted and buried, "he salutes a corpse, then has it buried")
	Input.action_release("play_dead")
	_mixes(morell)
	_hints(morell, "shell")
	morell.pace = Vector2(0, 250)
	morell.last_known = room.pos + Vector2(0, -150)
	while morell.last_move != "barrage":
		world.blasts.clear()
		morell._choose()
	check(world.blasts.size() == 4 and world.blasts[0].pos == morell.last_known and world.blasts[3].pos.y > morell.last_known.y + 200.0, "someone who walks gets his shells along the way")
	world.blasts.clear()
	morell._switch("rest", 5.0)
	morell.honours_wait = 0.0
	morell.bare_left = 0.0
	morell._switch("honours", 3.0)
	await frames(3)
	check(morell.bare_left > 1.0, "rise under his salute, and he is caught without his cap")
	morell.hp = morell.stats.hp * 0.5
	player.hp = 100000.0
	await frames(3)
	check(morell.broken and morell.squad().size() >= 4, "at half health he calls everyone")
	morell.bare_left = 1.0
	morell.hurt(100000.0, Vector2.ZERO)
	check(world.descent > 0.0 and "morell" in world.progress.keys, "beating him gives the next key")
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0


## The Heap: mulch that gets up, its vermin, its two mini dungeons, and the Count.
func _heap() -> void:
	world.progress.keys = ["duke", "widow", "morell"] as Array[String]
	world.progress.strata = 3
	await fresh()
	check(world.strata.boss == "count" and world.heap != null and world.progress.open_strata() == 4, "the General's key opens the Heap")
	var heap = world.heap
	world.add_pile(player.position + Vector2(200, 0), 20.0, "bloom")
	world.add_pile(player.position + Vector2(-200, 0), 3.0, "bloom")
	await seconds(heap.REST - 0.5)
	check(not heap.is_wriggling(world.piles[0]) and world.enemies.is_empty(), "for a while mulch lies still")
	await seconds(1.0)
	check(heap.is_wriggling(world.piles[0]) and world.enemies.is_empty(), "then it wriggles, for all to see")
	player.position = world.piles[0].pos - Vector2(60, 0)
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.05)
	check(world.piles.size() == 2 and not heap.is_wriggling(world.piles[0]), "a blow with the shovel settles it")
	world.piles[0].lain = heap.REST
	await seconds(heap.WRIGGLE + 0.1)
	check(world.piles.size() == 1 and world.enemies.size() == 1 and world.enemies[0].kind == "heapling", "otherwise it gets up as a heapling; crumbs do not")
	world.kill(world.enemies[0])
	check(near(world.piles[-1].amount, 20.0 * heap.LEFT) and world.piles[-1].family == "bloom", "which leaves less than it was made of, of the same family")
	await fresh()
	var bank: Vector2 = Level.middle(Level.tile_of(player.position))
	while not world.level.blocked(bank, 1.0):
		bank.x += Level.TILE
	heap.get_up({"pos": bank, "amount": 20.0, "family": "bloom"})
	check(world.enemies.size() == 1 and not world.level.blocked(world.enemies[0].position, 10.0), "mulch sucked into a bank gets up beside it, not inside")
	await fresh()
	world.add_pile(player.position + Vector2(200, 0), 20.0, "bloom")
	world.level.set_tile(Level.tile_of(player.position + Vector2(100, 0)), Level.WALL)
	await seconds(world.heap.REST + world.heap.WRIGGLE + 1.0)
	check(world.enemies.is_empty() and not world.piles[0].has("lain"), "mulch you have not seen yet waits for you")
	await fresh()
	for i in 8:
		world.add_pile(player.position + Vector2(220, i * 8 - 30), 20.0, "bloom")
		world.piles[-1].lain = world.heap.REST
	player.hp = 100000.0
	await seconds(world.heap.WRIGGLE + 0.3)
	check(world.enemies.size() == world.heap.CROWD, "never more than %d get up at once" % world.heap.CROWD)

	await fresh()
	var pot = world.spawn("teapot", player.position + Vector2(250, 0))
	await seconds(2.0)
	check(not world.blasts.is_empty() and world.blasts[0].has("tea"), "a teapot pours")
	await seconds(1.0)
	check(world.clouds.size() == 2 and world.clouds[0].tea and world.clouds[0].left > 2.5 and world.clouds[0].left <= world.TEA_TIME, "and the puddles stay hot")
	check(player.hp < 100.0 and pot.hp == pot.stats.hp, "scalding whoever stands in them")

	await fresh()
	var coat = world.spawn("tailcoat", player.position + Vector2(230, 0))
	Input.action_press("play_dead")
	await seconds(3.0)
	Input.action_release("play_dead")
	check(player.hp < 100.0, "a tailcoat has no eyes: it finds a corpse")
	await fresh()
	coat = dummy("tailcoat", Vector2(150, 0))
	coat.recover_left = 0.0
	coat.alert = true
	coat.rush_direction = Vector2(0.3, 1).normalized()
	coat.rush_left = 0.1
	await seconds(0.15)
	check(coat.turned and coat.windup_left > 0.0, "a swoop that misses comes back once, with a new warning")
	await seconds(coat.TURN_TIME + coat.stats.rush_time + 0.1)
	check(not coat.turned and coat.recover_left > 0.0, "and only once")

	await fresh()
	var butler = world.spawn("butler", player.position + Vector2(100, 0))
	butler.guard = Vector2.LEFT
	butler.alert = true
	butler.last_known = player.position
	butler.recover_left = 1000.0
	butler.hurt(100.0, Vector2.ZERO)
	check(near(butler.stats.hp - butler.hp, 100.0 * butler.COFFIN), "a butler's tray turns blows from the front")
	butler.recover_left = 0.0
	for i in 100:
		await physics_frame
		if butler.dazed:
			break
	var before: float = butler.hp
	butler.hurt(100.0, Vector2.ZERO)
	check(player.hp < 100.0 and butler.dazed and near(before - butler.hp, 100.0), "when he has served he bows, and feels every blow")
	await fresh()
	butler = world.spawn("butler", player.position + Vector2(butler.NEAR - 10.0, 0))
	butler.alert = true
	butler.last_known = player.position
	for i in 100:
		await physics_frame
		if butler.dazed:
			break
	check(butler.dazed and player.hp == 100.0, "just out of his reach he serves the air, and bows all the same")
	await fresh()
	butler = world.spawn("butler", player.position + Vector2(300, 0))
	for i in 300:
		await physics_frame
		if not world.darts.is_empty():
			break
	check(world.darts.size() == 3 and world.darts[0].has("plate"), "from afar he throws plates")
	for dart in world.darts:
		dart.owner = player
		dart.way = dart.pos.direction_to(butler.position)
	await seconds(0.8)
	check(butler.dazed, "one of them batted back makes him drop his tray")

	var room := await _enter("banquet")
	heap = world.heap
	_alone()
	check(heap.tables.size() == 5 and heap.host == "eats", "five plates at the Dinner Party")
	var held: Dictionary = world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(room.pos) < 200.0)[0]
	check(world.is_bound(held), "nobody leaves before the plates are clean")
	player.position = room.pos + Vector2(150, 100)
	heap._host("looks", heap.HOST_LOOK)
	heap._caught = false
	await frames(3)
	check(near(player.hp, 100.0 - heap.HOST_DAMAGE) and world.enemies.size() == 1, "the host sees you upright: that hurts, and wakes a guest")
	_alone()
	player.hp = 100.0
	heap._host("warn", 0.5)
	await hold("play_dead", 0.6 + heap.HOST_LOOK)
	check(player.hp == 100.0, "he takes no notice of a corpse")
	heap._host("eats", 100.0)
	for table in heap.tables:
		player.position = table.pos + table.pos.direction_to(room.pos) * 50.0
		await seconds(heap.EAT_TIME + 0.1)
	check(room.state == "up" and not world.is_bound(held), "five clean plates free the relics")
	player.position = held.pos
	await frames(2)
	await hold("use", 0.05)
	check(room.state == "done" and world.seals == 1, "with a seal")

	room = await _enter("pendulum")
	heap = world.heap
	_alone()
	check(heap.weights.size() == 4 and heap.pendulums.filter(func(pendulum): return pendulum.place == world.level.places.find(room)).size() == 4, "four weights and four pendulums in the Grandfather Clock")
	held = world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(room.pos) < 200.0)[0]
	var weighed := func(count: int) -> void:
		for i in count:
			var weight: Dictionary = heap.weights[i]
			player.grace_left = 10.0
			player.position = weight.pos + weight.pos.direction_to(room.pos) * 50.0
			player.aim = player.position.direction_to(weight.pos)
			player.facing = player.aim
			world.swing_at(player.aim, player.held.reach, deg_to_rad(player.held.arc))
			await frames(1)
	await weighed.call(2)
	check(heap.clock_left > 0.0 and heap.weights[1].wound and world.is_bound(held), "the first weight starts the clock")
	heap.clock_left = 0.05
	await frames(5)
	check(heap.weights.all(func(weight): return not weight.wound) and world.enemies.size() == 2, "when it strikes, the weights run down and company comes")
	_alone()
	await weighed.call(4)
	await frames(2)
	check(room.state == "up" and not world.is_bound(held), "all four in time, and it stops")
	room.state = ""
	player.grace_left = 0.0
	player.hp = 100.0
	player.position = heap.bob(heap.pendulums.filter(func(pendulum): return pendulum.place == world.here)[0])
	await frames(2)
	check(near(player.hp, 100.0 - heap.BOB_DAMAGE), "a pendulum hurts")

	for family in ["rotten", "bloom", "burrow"]:
		room = await _enter("boss")
		world.rescue.stage = "done"  # another check's
		world.seals = 3
		player.mutations.clear()
		player.used[family] = 100.0
		player.used.rotten += 20.0
		await frames(3)
		player.position = room.pos + Vector2(0, 260)
		player.hp = 100000.0
		await frames(4)
		var guest = world.boss
		check(guest.awake and guest.tastes.size() == 3 and guest.tastes[0] == family, "the Count tastes what you used most: %s" % family)
		guest.turn = 1
		guest._switch("rest", 0.0)
		var seen := {}
		for i in 240:
			await physics_frame
			for blast in world.blasts:
				seen["rotten" if blast.cloud else "bloom" if blast.has("root") else "burrow"] = true
		check(seen.keys() == [family], "and serves it back: %s" % [seen.keys()])

	room = await _enter("boss")
	world.rescue.stage = "done"  # another check's
	world.seals = 3
	await frames(3)
	player.position = room.pos + Vector2(0, 260)
	player.hp = 100000.0
	await frames(4)
	var count = world.boss
	count.last_known = count.position + Vector2(0, 240)
	for far in [200.0, 260.0, 340.0]:  # the first roots leave room between them, the second lot closes it
		for lot in 2:
			world.blasts.clear()
			count._rooted = {"pos": count.position, "aim": PI / 2.0}
			count._send_roots(0.5 * lot)
			var between: Vector2 = count.position + Vector2.from_angle(PI / 2.0 + count.ROOT_GAP / 2.0) * far
			var free := 0
			for step in range(-20, 21, 2):  # a stretch across the gap
				var spot: Vector2 = between + (between - count.position).orthogonal().normalized() * step
				free += 1 if world.blasts.all(func(blast): return blast.pos.distance_to(spot) > blast.radius + player.RADIUS * 0.5) else 0
			check(free >= 8 if lot == 0 else free < 21, "roots %d away: lot %d leaves %d of 21 spots free" % [far, lot + 1, free])
	world.blasts.clear()
	count._switch("roots", 0.01)
	await frames(6)
	var marked: int = world.blasts.size()
	await seconds(1.1)
	check(marked > 20 and world.blasts.size() < 6 and count.mode == "rooted", "the second lot is not marked before the first has struck")
	world.blasts.clear()
	count._switch("enter", 1.0)
	before = count.hp
	count.hurt(500.0, Vector2.ZERO)
	check(count.hp == before and count.mode == "enter", "the Count lifts his hat first; nobody is hurt meanwhile")
	count._switch("breath", 0.05)
	world.piles.clear()
	await seconds(0.2)
	check(count.mode == "inhale", "he breathes in")
	await seconds(count.INHALE_TIME)
	check(count.mode == "choke" and count.dazed and count.bulk == 0, "and chokes when there is nothing left to swallow")
	before = count.hp
	count.hurt(100.0, Vector2.ZERO)
	check(near(before - count.hp, 100.0 * count.CHOKE_HARM), "which is when blows count for more")
	world.piles.clear()
	world.add_pile(count.position + Vector2(200, 0), 30.0, "bloom")
	world.add_pile(count.position + Vector2(-200, 0), 20.0, "bloom")
	count._switch("breath", 0.05)
	count.dazed = false
	await seconds(count.INHALE_TIME + 0.3)
	check(world.piles.is_empty() and count.bulk == 4 and count.stats.radius > 60.0 and not count.dazed, "with mulch lying about he eats it, and grows")
	before = count.hp
	count.hurt(100.0, Vector2.ZERO)
	check(near(before - count.hp, 100.0 * (1.0 - 4 * count.THICK)), "the bigger he is, the less he feels")
	count.hurt(count.stats.hp * count.CRUMB * 1.6, Vector2.ZERO)
	check(count.bulk == 3 and world.piles.size() == 1, "but enough blows knock a mouthful out of him")
	count._switch("inhale", 1.0)
	count.daze(world.SHELL_DAZE)
	check(count.mode == "choke", "his own rubbish, batted into his open mouth, goes down the wrong way")
	count.dazed = false
	for lying in [false, true]:
		var guest = dummy("heapling", Vector2(120, 0))
		guest.position = count.position + Vector2(150, 0)
		guest.recover_left = 0.0
		guest.windup_left = 0.3
		count._switch("toast", 0.6)
		player.position = count.position + Vector2(0, 300)
		player.grace_left = 0.0
		player.hp = 100.0
		if lying:
			Input.action_press("play_dead")
		await frames(3)
		var down: bool = guest.flat and guest.windup_left == 0.0
		var lay: Vector2 = guest.position
		for i in 90:
			await physics_frame
			if count.mode == "rest":
				break
		check(down and guest.position == lay and guest.hp == guest.stats.hp, "his heaplings drop flat for the toast, and the knives fly over them too")
		await frames(2)
		check(not guest.flat and guest.act == "rise" and guest.recover_left > 0.0, "and then they get up")
		_alone(count)
		Input.action_release("play_dead")
		check((player.hp == 100.0) == lying, "his toast to the dead: %s" % ("a corpse is left alone" if lying else "whoever stands is hit"))
	count._switch("rest", 5.0)
	count.position = player.position + Vector2(300, 0)
	world.blasts.clear()
	world.piles.clear()
	_alone(count)
	player.hp = 100.0
	Input.action_press("play_dead")
	for i in 360:
		await physics_frame
		if player.hp < 100.0:
			break
	Input.action_release("play_dead")
	check(player.hp < 100.0 and player.hp > 0.0, "a corpse is leftovers to him: he comes and helps himself")
	check(count._sated > count.LEFTOVERS_WAIT - 4.0, "and then has had enough of cold meat for a while")
	var stood: Vector2 = count.position
	_mixes(count)
	count._switch("chase", 0.05)
	count.position = player.position + Vector2(300, 0)
	await frames(6)
	check(count.mode == "throw", "outrun him, and he throws something after you")
	count._switch("rest", 5.0)
	count.position = stood
	world.piles.clear()
	count.turn = 5
	count._choose()
	check(count.mode == "breath" and world.piles.size() == 2, "his first breath always finds mulch lying about")
	world.piles.clear()
	count._grow(count.BULK)
	count._crumbs = 0.0
	count.dazed = false
	count.hurt(count.stats.hp * count.CRUMB * 0.7, Vector2.ZERO)
	check(count.bulk == count.BULK - 1 and world.piles.size() == 1, "when he is full, a mouthful comes loose sooner")
	world.piles.clear()
	_alone(count)
	count.hp = count.stats.hp * 0.5
	await frames(2)
	check(count.broken and world.enemies.size() == 4 and world.enemies[1].kind == "heapling", "at half health dinner gets up")
	var away: Vector2 = player.position.direction_to(count.position)
	check(world.enemies.all(func(enemy): return enemy == count or (enemy.position - count.position).dot(away) > 0.0), "on his far side, not behind your back")
	count.dazed = false
	count.buried = false
	count._switch("rest", 5.0)
	count.hurt(100000.0, Vector2.ZERO)
	check(world.over == "won" and "count" in world.progress.keys and world.descent == 0.0, "beating the Count wins the game")
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0
	world.progress.seeds = 0


## The end of a run knows what caused it.


## Sends away all vermin but one.
func _alone(one = null) -> void:
	for enemy in world.enemies.duplicate():
		if enemy != one:
			world.enemies.erase(enemy)
			enemy.free()


## Gerald walks in on the last fight, whatever the Count is doing and whatever you have done to Gerald.
func _rescue() -> void:
	world.progress.keys = ["duke", "widow", "morell"] as Array[String]
	world.progress.strata = 3
	var room := await _enter("boss")
	world.seals = 3
	await frames(3)
	player.position = room.pos + Vector2(0, 260)
	await frames(4)
	var count = world.boss
	check(count.awake and world.rescue.stage == "", "the last fight begins without him")
	var again := func(hp: float) -> void:  # as if the fight had just begun
		_alone(count)
		for list: Array in [world.blasts, world.darts, world.clouds, world.piles]:
			list.clear()
		world.rescue = Rescue.new(world)
		world.rescue._began_with = player.max_hp()
		player.position = room.pos + Vector2(0, 260)
		player.hp = hp
		player.grace_left = 0.0
		count.position = room.pos
		count.buried = false
		count.dazed = false
		count.hp = count.stats.hp
		count.only_shovel = true
	var share: float = player.max_hp()
	count._switch("enter", 5.0)
	again.call(share * 0.5)
	await frames(3)
	check(world.rescue.stage == "", "not while the Count still bows")
	count._switch("rest", 50.0)
	count.position = room.pos
	again.call(share * 0.68)
	player.grace_left = 50.0
	await frames(3)
	check(world.rescue.stage == "", "nor with more than two thirds of your health")
	world.rescue._began_with = share * 0.5
	player.hp = share * 0.5
	await frames(3)
	check(world.rescue.stage == "", "nor before this fight has cost you anything")
	for mode: String in ["rest", "chase", "breath", "inhale", "choke", "throw", "belch", "roots", "rooted", "slam", "toast", "knives", "dig", "rise"]:
		for lying in [false, true]:
			count._switch("rest", 50.0)
			again.call(share)
			if lying:
				Input.action_press("play_dead")
				await seconds(0.8)
			count._rooted = {"pos": count.position, "aim": 0.0}
			count._switch(mode, 0.4)
			count.buried = mode in ["dig", "rise"]
			count.dazed = mode == "choke"
			var guest = world.spawn("heapling", player.position + Vector2(90, 0))
			guest.alert = true
			world.add_blast(player.position, 90.0, 0.2, 30.0, "count")
			world.shoot(player.position + Vector2(-60, 0), Vector2.RIGHT, 30.0, count, "count")
			world.clouds.append({"pos": player.position, "radius": 90.0, "left": 5.0, "dps": 30.0, "hurts": "you"})
			player.hp = share * 0.6
			var full: float = count.stats.hp
			await frames(1)
			var began: bool = world.held()
			var before := [player.hp, player.position, player.lying, guest.position, world.blasts[0].left, world.darts[0].pos, world.time, count.position]
			var stages := {}
			var ticks := 0
			var pressed := ["shovel", "dash", "left"][ticks % 3] as String
			Input.action_press(pressed)
			while world.held() and ticks < 900:
				stages[world.rescue.stage] = true
				ticks += 1
				if world.rescue.stage == "after":
					before.append(count.hp)
				await physics_frame
				if world.held() and [player.hp, player.position, player.lying, guest.position, world.blasts[0].left, world.darts[0].pos, world.time, count.position] != before.slice(0, 8):
					break
			Input.action_release(pressed)
			var name := "%s%s: " % [mode, ", you lie dead" if lying else ""]
			check(began and stages.keys() == ["walk", "hat", "cross", "burn", "after"] and ticks > 240 and ticks < 480, name + "nobody moves and nobody is hurt for %.1f s" % (ticks / 60.0))
			check(before.size() > 8 and near(before[8], full - full * Rescue.BURN), name + "it costs him a third of his full health")
			check(not count.buried and count.mode == "rest" and world.is_safe(), name + "he has forgotten what he was doing")
			await frames(20)
			check(world.time > before[6] and player.hp >= share * 0.6 - 12.0 and player.lying == lying, name + "and the fight goes on")
			Input.action_release("play_dead")
			await frames(1)
	await seconds(4.0)
	check(world.rescue.stage == "done" and not world.rescue.is_here(), "he has left")
	player.hp = share * 0.3
	await frames(5)
	check(not world.held(), "and does not come twice")
	for left: float in [0.2, 0.0001]:
		again.call(share * 0.5)
		count.broken = true
		count.hp = maxf(count.stats.hp * left, 0.5)
		player.grace_left = 50.0
		var had: float = count.hp
		await until_free()
		check(is_instance_valid(count) and count.hp == minf(had, 1.0) and world.over == "", "it is never the last blow (%.1f left)" % count.hp)
	again.call(share * 0.5)
	world.gerald_hit = true
	await frames(2)
	check(world.held() and "After everything" in player.news, "he comes for whoever has hit him, too")
	await until_free()
	check(near(count.hp, count.stats.hp * (1.0 - Rescue.BURN)) and count.only_shovel, "and a win by shovel stays one %s" % [[count.hp / count.stats.hp, count.only_shovel]])
	world.gerald_hit = false
	world.daily = "2026-01-01"
	world.start(3)
	player = world.player
	check(world.rescue != null and world.rescue.stage == "", "he comes in the Daily Grave as well")
	world.daily = ""
	Ledger.daily = {}
	world.progress.strata = 0
	world.start(3)
	check(world.rescue == null and not world.held(), "but to no other fight")
	player = world.player


func until_free() -> void:
	await frames(2)
	for i in 900:
		if not world.held():
			return
		await physics_frame


## The blow that Stubborn Mold catches is often the one that calls Gerald in. Both have something to say, one after the other.
func _saved_and_rescued() -> void:
	world.progress.keys = ["duke", "widow", "morell"] as Array[String]
	world.progress.strata = 3
	var room := await _enter("boss")
	world.seals = 3
	await frames(3)
	player.position = room.pos + Vector2(0, 260)
	await frames(4)
	player.grow("mold")
	world.boss._switch("rest", 50.0)
	await frames(3)
	player.grace_left = 0.0
	player.hurt(500.0, null, "count")
	await frames(3)
	check(world.held() and player.news.begins_with("Stubborn Mold"), "Gerald comes in at once, and it still says what saved you: " + player.news)
	await seconds(1.0)
	check(player.news.begins_with("Stubborn Mold"), "for long enough to read it")
	await seconds(0.8)
	check(world.held() and "Gerald" in player.news, "then it is about Gerald: " + player.news)


const Fights := preload("res://fights.gd")


## Into the boss's yard with three seals, and the boss stands still.
func _wake_boss(strata: int) -> void:
	world.progress.strata = strata
	var room := await _enter("boss")
	world.seals = 3
	await frames(3)
	player.position = room.pos + Vector2(0, 260)
	await frames(4)
	if world.boss.has_method("_switch"):
		world.boss._switch("rest", 50.0)
	await frames(2)


func _diary() -> void:
	var book := "user://test_fights.jsonl"
	var wipe := func():
		for end: String in ["", Fights.Ledger.HALF, ".broken"]:
			if FileAccess.file_exists(book + end):
				DirAccess.remove_absolute(book + end)
		Fights._late.clear()
		Fights._known = null
		Fights.Ledger.open("")
	Fights.path = ""
	wipe.call()
	check(Fights.last().is_empty() and Fights.best("duke") == 0.0 and Fights.usual("duke") == 0.0 and Fights.tally("duke") == {"won": 0, "lost": 0, "left": 0}, "an empty diary has an answer to everything")

	world.progress.keys = ["duke", "widow", "morell"] as Array[String]
	await _wake_boss(1)
	check(world.fight != null, "a fight begins as the boss wakes")
	check(Fights.last().is_empty(), "and is not written down before it is over")
	player.grow("mold")
	player.hp = 50.0
	player.grace_left = 0.0
	player.hurt(10.0, null, "footman")
	player.grace_left = 0.0
	player.hurt(5.0, null, "widow", "aim")
	for i in 20:
		player.sicken(0.1, "puffer")
		await frames(1)
	player.grace_left = 0.0
	world.boss.last_move = "leap"
	player.hurt(900.0, null, "widow")
	player.grace_left = 0.0
	var stopped: float = world.time
	await _stand_still()
	check(world.time == stopped, "the clock stands still in the menus")
	world.kill(world.boss)
	await frames(2)
	var entry: Dictionary = Fights.last(1)[0]
	check(world.fight == null and Fights.last().size() == 1 and entry.boss == "widow" and entry.result == "won" and entry.by == "", "a fight won is written down once")
	var factor: float = world.progress.factor("damage")
	check(entry.hits.footman.n == 1 and near(entry.hits.footman.lost, 10.0 * factor, 0.11), "by whom he was hit: %s" % entry.hits)
	check(entry.hits.has("widow:aim") and entry.hits.has("widow:leap"), "with what, and what flew before counts for what it was: %s" % entry.hits)
	check(entry.hits.puffer.n == 1 and near(entry.hits.puffer.lost, 2.0 * factor, 0.2), "a cloud is one hit however long he stands in it: %s" % entry.hits.puffer)
	check(near(entry.lost, 50.0, 0.3), "he lost what he had, not what the blow was worth: %s" % entry.lost)
	check(entry.molds == 1 and not entry.dandelion and entry.growths == {"mold": 1} and entry.world == 2 and entry.grave == world.progress.runs + 1, "with what it cost him and what he had: %s" % entry)
	check(entry.seconds < 3.0 and entry.date.length() == 16 and entry.version != "" and entry.hand == "shovel", "when, how long and with what in his hands: %s %s" % [entry.seconds, entry.date])
	world.go_down() if world.over == "descended" else world.finish("lost")
	check(Fights.last().size() == 1, "giving up after the boss is beaten is no second fight")

	await _wake_boss(0)
	player.grace_left = 0.0
	player.hurt(900.0, null, "duke")
	await frames(2)
	check(world.over == "lost" and Fights.last(1)[0].result == "lost" and Fights.last(1)[0].by == "duke" and Fights.last(1)[0].grave == world.progress.runs, "a fight lost, and to whom")
	await _wake_boss(0)
	world.get_node("HudLayer/Hud").close()
	check(Fights.last(1)[0].result == "left" and Fights.last(1)[0].by == "" and Fights.tally("duke") == {"won": 0, "lost": 1, "left": 1}, "the game was closed in the middle")
	world.get_node("HudLayer/Hud").close()
	world.finish("lost")
	check(Fights.last().size() == 3, "and that counts once")
	await _wake_boss(0)
	world.get_node("HudLayer/Hud")._paused_chose("abandon")
	check(world.over == "lost" and Fights.tally("duke") == {"won": 0, "lost": 1, "left": 2}, "giving up is no death")

	wipe.call()
	Fights.path = book
	for i in 303:
		Fights.add({"boss": "duke", "result": "won", "seconds": 10.0 + i, "grave": i, "difficulty": "hard" if i % 2 else "medium", "hits": {"duke:charge": {"n": 2, "lost": 3.5}}})
	Fights._known = null
	check(Fights.last().size() == Fights.MOST and Fights.last(1)[0].grave == 302 and Fights.last()[-1].grave == 3, "the last 300 are kept")
	check(Fights.last(1)[0].grave is int and Fights.last(1)[0].hits == {"duke:charge": {"n": 2, "lost": 3.5}} and Fights.last(1)[0].relics == [], "and read as they were written, with nothing missing")
	check(Fights.best("duke") == 10.0 and Fights.best("duke", "medium") == 14.0 and Fights.best("widow") == 0.0 and near(Fights.usual("duke"), 162.5, 0.01), "best %s, usual %s" % [Fights.best("duke"), Fights.usual("duke")])
	for i in Fights.MOST:
		Fights.add({"boss": "count", "result": "lost"})
	check(Fights.last(300, "duke").is_empty() and Fights.tally("duke").won == 303 and Fights.best("duke") == 10.0 and Fights.tally("count").lost == 300, "what the book has forgotten still counts: %s" % Fights.tally("duke"))
	wipe.call()
	for i in 303:
		Fights.add({"boss": "duke", "result": "won", "seconds": 10.0 + i, "grave": i})
	var full := {}
	for id in player.Content.MUTATIONS:
		full[id] = 3
	for i in Fights.MOST:
		Fights._late.append(JSON.stringify(Fights.BLANK.merged({"boss": "duke", "result": "won", "seconds": 60.0, "grave": i, "growths": full, "bench": full, "hits": full}, true)))
	var before := Time.get_ticks_usec()
	Fights.add({"boss": "duke", "result": "won", "seconds": 13.0, "grave": 302})
	print("    writing %d KB takes %.1f ms" % [FileAccess.get_file_as_bytes(book).size() / 1024, (Time.get_ticks_usec() - before) / 1000.0])
	before = Time.get_ticks_usec()
	Fights._known = null
	Fights.best("duke")
	print("    reading it %.1f ms" % ((Time.get_ticks_usec() - before) / 1000.0))
	var whole := FileAccess.get_file_as_string(book)
	check(whole.count("\n") == Fights.MOST, "a line for each")

	var spoil := func(name: String, text: String):
		var file := FileAccess.open(name, FileAccess.WRITE)
		file.store_string(text)
		file.close()
		Fights._known = null
	spoil.call(book + Fights.Ledger.HALF, whole.left(whole.length() / 2))
	check(Fights.last(1)[0].grave == 302, "half a new one beside it is nothing")
	spoil.call(book + Fights.Ledger.HALF, whole + JSON.stringify({"boss": "count", "result": "won", "seconds": 5.0}) + "\n")
	check(Fights.last(1)[0].boss == "count", "a whole one knows more")
	DirAccess.remove_absolute(book + Fights.Ledger.HALF)
	spoil.call(book, '{"boss": "duke", "result": "won", "seconds": 7.5}\nnonsense {{{\n[1, 2]\n{"boss": "nobody", "result": "won"}\n{"boss": "morell", "result": "lost", "hits": 7, "tools": {"rake": "x"}, "relics": [3, "tooth"], "seconds": "long"}\n')
	Fights.Ledger.open("")
	check(Fights.last().size() == 2 and Fights.best("duke") == 7.5, "broken lines are passed over, the others still count")
	check(Fights.last(1)[0].hits == {} and Fights.last(1)[0].tools == {} and Fights.last(1)[0].relics == ["tooth"] and Fights.last(1)[0].seconds == 0.0, "so is nonsense in a line")
	Fights.add({"boss": "duke", "result": "lost"})
	check(Fights.last().size() == 3 and "nonsense" in FileAccess.get_file_as_string(book + ".broken") and "nonsense" not in FileAccess.get_file_as_string(book), "and are put aside before anything is written")
	wipe.call()
	Fights.path = "user://no_such_folder/fights.jsonl"
	Fights.add({"boss": "duke", "result": "won", "seconds": 9.0})
	check(Fights.best("duke") == 9.0, "where nothing can be written it is still known until the game ends")
	Fights.path = book
	Fights.add({"boss": "duke", "result": "won", "seconds": 8.0})
	Fights._known = null
	check(Fights.last().size() == 2 and FileAccess.get_file_as_string(book).count("\n") == 2, "and goes in with the next one")
	wipe.call()
	Fights.path = ""


## Half a second of a paused game.
func _stand_still() -> void:
	paused = true
	for i in 30:
		await process_frame
	paused = false


func _blame() -> void:
	var ways := {
		"grub": func(): player.hurt(500.0, dummy("grub", Vector2(300, 0)), "grub"),
		"puffer": func(): world.add_blast(player.position, 60.0, 0.01, 500.0, "puffer", true),
		"needler": func():
			var needler = dummy("needler", Vector2(-120, 0))
			world.shoot(needler.position, Vector2.RIGHT, 500.0, needler, needler.kind),
		"mortar": func():
			var mortar = dummy("mortar", Vector2(-300, 0))
			world.lob(mortar.position, player.position, 500.0, mortar, mortar.kind),
		"geyser": func(): world.geysers.append({"pos": player.position, "phase": 0.0}),
		"wire": func(): world.wires.append({"a": player.position + Vector2(0, -40), "b": player.position + Vector2(0, 40)}),
		"cocoon": func(): world._pop({"pos": player.position}),
		"seed": func():
			player.relics.append("dandelion")
			player.hurt(500.0, null)
			player.seed_left = 0.1,
	}
	for by in ways:
		await fresh()
		player.hp = 1.0
		ways[by].call()
		for i in 240:
			if world.over != "":
				break
			await frames(1)
		check(world.over == "lost" and player.killer == by, "the %s is to blame, not \"%s\"" % [by, player.killer])
	await fresh()
	check(player.killer == "", "a new run forgets it")
	world.finish("lost")
	check(player.killer == "", "and giving up is nobody's fault")


func _only_the_shovel() -> void:
	world.progress.strata = 0  # whatever ran before may have left us with the Count
	await fresh()
	var target = dummy("beetle", Vector2(60, 0))
	target.hp = 100000.0
	player.aim = Vector2.RIGHT
	player.facing = player.aim
	player.mutations.append("festering")
	await hold("shovel", 0.1)
	await seconds(0.5)
	check(target.hp < 100000.0 and target.only_shovel, "the shovel, and what festers in its cuts, count as the shovel")
	target.position = player.position + Vector2(150, 0)
	player.mutations.clear()
	target.poison_left = 0.0
	var hp: float = target.hp
	world.shoot(player.position + Vector2(80, 0), Vector2.LEFT, 10.0, null, "loom")
	world.swing_at(Vector2.RIGHT, player.held.reach, deg_to_rad(player.held.arc))
	await seconds(0.5)
	world._boom(target.position, 100.0, 40.0, 0.0, true)
	await frames(5)
	check(target.hp < hp and target.only_shovel, "and so does what it bats back")
	var others := {
		"spray": func():
			player.pack.bloom = 50.0
			await hold("spray", 0.2),
		"gourd": func():
			world.throw_gourd(player.position, target.position)
			await seconds(0.7),
		"cloud": func():
			world.clouds.append({"pos": target.position, "radius": 60.0, "left": 0.3, "dps": 20.0, "hurts": "vermin"})
			await seconds(0.2),
		"truffle": func():
			world.truffles.append({"pos": target.position, "left": 8.0})
			await seconds(0.1),
		"mole": func():
			world.allies.append({"pos": target.position, "left": 1.0, "bite": 0.0})
			await seconds(0.2),
	}
	for what in others:
		target.only_shovel = true
		player.aim = Vector2.RIGHT
		player.facing = player.aim
		await others[what].call()
		check(not target.only_shovel, "the %s does not" % what)
	for clean in [true, false]:
		await fresh()
		var duke = world.spawn("duke", player.position + Vector2(400, 0))
		duke.awake = true
		duke.hurt(10.0, Vector2.ZERO, clean)
		duke.hurt(100000.0, Vector2.ZERO, true)
		check(world.shovel_win == clean, "the world knows whether a boss fell to the shovel alone (%s)" % clean)


## A beaten boss is not the end: you are pulled into the next strata.
func _descent() -> void:
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0
	world.progress.runs = 0
	await fresh(3, false)
	world.progress.path = save
	var duke = world.boss
	duke.awake = true
	player.position = duke.position + Vector2(200, 0)
	player.mutations.append("thorns")
	player.relics.append_array(["gloves", "truffle"])
	player.pack.bloom = 40.0
	player.hp = 5.0
	world.add_blast(player.position, 80.0, 0.3, 500.0, "duke")
	world.clouds.append({"pos": player.position, "radius": 90.0, "left": 60.0, "dps": 50.0, "hurts": "player", "by": "puffer"})
	dummy("grub", Vector2(30, 0))
	duke.hp = 1.0
	player.hurt(500.0, duke, "duke")  # his blow lands, and your thorns finish him
	check(world.descent > 0.0 and world.over == "" and player.hp == 5.0, "beating the boss with your last breath counts")
	check(world.enemies.is_empty() and world.boss == null and world.remains.boss == "duke", "the Duke is a heap, and the other vermin crumble")
	var copy = world.progress.get_script().new()
	copy.path = world.progress.path
	copy.load_file()
	check(copy.keys == ["duke"] and copy.seeds == world.progress.seeds and copy.seeds > 0, "key and seeds are saved at once")
	player.hurt(500.0, null)
	player.sicken(500.0)
	await seconds(1.0)
	check(player.hp >= 5.0 and world.over == "", "nothing can hurt you now")
	var before: Vector2 = player.position
	await hold("left", 0.5)
	check(player.position != before and world.pulled() == 0.0, "you have a moment to yourself")
	await seconds(world.PEACE_TIME - 1.1)
	check(world.abyss != Vector2.INF and world.gape < world.ABYSS_OPEN and world.usable().is_empty(), "then the floor opens (%.2f)" % world.gape)
	world.add_pile(player.position + Vector2(40, 0), 10.0, "bloom")
	var full: float = player.pack_total()
	await hold("scoop", 1.0)
	await seconds(30.0)
	check(world.pulled() == 0.0 and world.over == "" and player.pack_total() > full, "and waits, half a minute and longer, while you pick up what lies there")
	var sides := 0
	check(world.level.places[1].doors.all(func(tile): return world.level.tile_at(tile) == Level.FLOOR), "the way out of the arena is open again")
	player.position = world.level.places[0].pos
	player.hp = 10.0
	world.things.append({"kind": "jar", "pos": player.position})
	world.things.append({"kind": "page", "id": world.Pages.PAGES.keys()[0], "pos": player.position})
	await seconds(0.1)
	check(player.hp > 10.0 and world.page_found, "jars and torn pages can still be picked up")
	player.hp = 50.0
	check(world.over == "" and world.abyss.distance_to(world.remains.pos) < 900.0, "and it stays where it is")
	for i in 16:  # from every side
		player.position = world.abyss + View.flat(Vector2.from_angle(TAU * i / 16.0) * (world.ABYSS + Vector2(40, 30)))
		if world.level.blocked(player.position, player.RADIUS):
			continue
		sides += 1
		for step in 40:
			player._move((world.abyss - player.position).limit_length(8.0))
		check(world.beside_abyss(player.position).distance_to(player.position) < 1.0 and ((View.iso(player.position) - View.iso(world.abyss)) / world.ABYSS).length() > 0.99, "nobody walks over the hole, side %d" % i)
		check(world.usable().get("kind", "") == "abyss", "and from its edge you can look into it, side %d: %s" % [i, world.usable()])
	check(sides >= 10, "there is room around it: %d of 16 sides" % sides)
	player.position = world.abyss + Vector2(500, 0)
	await hold("use", 0.05)
	check(world.usable().is_empty() and not world.peered, "not from far away")
	player.position = world.abyss + View.flat(Vector2(0, world.ABYSS.y + 20.0))
	Input.action_press("play_dead")
	await seconds(1.0)
	check(player.looks_dead() and world.pulled() == 0.0, "nor does it come for the dead")
	Input.action_release("play_dead")
	await seconds(0.5)
	await hold("use", 0.05)
	check(world.peered and world.pulled() > 0.0 and world.over == "" and player.news == "The abyss looks like a hand...", "you look, and it looks like a hand")
	before = player.position
	await hold("left", 0.3)
	check(player.position == before, "which has you")
	await seconds(world.GRAB_TIME)
	check(world.over == "descended" and world.progress.runs == 0, "below, the game waits for you")
	player.pack.burrow = 20.0
	var mulch: float = player.pack_total()
	world.go_down()
	check(world.over == "" and world.strata.boss == "widow" and world.player == player and world.descended == 1, "the same undertaker lands in the next strata")
	check("thorns" in player.mutations and "gloves" in player.relics and player.pack_total() == mulch and player.hp >= player.max_hp() * 0.5, "with everything carried, and at least half the health")
	check(world.boss.kind == "widow" and world.level.places.size() >= 8 and world.remains.is_empty() and world.descent == 0.0, "in a whole new world")
	check(near(world.boss.hp, Content.ENEMIES.widow.hp * 1.2, 1.0) and near(dummy("briarling", Vector2(400, 0)).stats.hp, 50.0 * 1.2 * 1.6, 0.1), "where the vermin are tougher than for someone who starts there")
	await seconds(0.5)
	check(world.over == "" and world.here == 0 and not world.level.blocked(player.position, 10.0), "that starts like any other")
	check(world.time_above > 30.0 and world.time < world.time_above, "and remembers how long it took to get here (%.0f s)" % world.time_above)
	player.hp = 1.0
	player.hurt(500.0, null)
	check(world.over == "lost" and world.progress.runs == 1 and world.progress.keys == ["duke"], "dying there is one lost run, and the key stays")

	world.progress.strata = 0
	world.progress.runs = 0
	await fresh(3, false)
	check(world.descended == 0 and world.player.mutations.is_empty() and world.time_above == 0.0, "the next grave starts from nothing, its clock too")
	player.relics.append("dandelion")
	world.boss.awake = true
	player.hurt(500.0, null)
	check(player.seed_left > 0.0, "a drifting seed")
	world.boss.hurt(100000.0, Vector2.ZERO)
	check(player.seed_left == 0.0 and player.hp > 0.0, "resprouts when the boss falls")
	await seconds(world.PEACE_TIME + world.ABYSS_OPEN + 0.2)
	Bot.look_down(world)
	await seconds(0.2)
	await hold("dash", 0.02)
	check(world.over == "", "the pull cannot be skipped by accident")
	await seconds(world.GRAB_SKIP)
	await hold("dash", 0.02)
	check(world.over == "descended", "but it can be skipped")
	world.go_home()
	copy.load_file()
	check(world.progress.runs == 1 and copy.runs == 1 and copy.open_strata() == 2, "going home ends the run and keeps the key")

	await fresh(3, false)
	world.boss.awake = true
	world.boss.hurt(100000.0, Vector2.ZERO)
	world.finish("lost")
	check(world.over == "descended", "giving up after the boss does not lose the run")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(world.progress.path))
	world.progress.path = ""
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0
	world.progress.seeds = 0


## The end of the last boss: won and saved at once, safe, to be skipped, and over with the sunrise.
func _farewell() -> void:
	const Won := preload("res://ui/won.gd")
	var hud: Control = world.get_node("HudLayer/Hud")
	var court := func() -> Node2D:
		world.progress.keys = ["duke", "widow", "morell"] as Array[String]
		world.progress.strata = 3
		world.progress.runs = 0
		world.progress.seeds = 0
		await fresh(3, false)
		var count = world.boss
		count.awake = true
		player.position = count.position + Vector2(140, 60)
		for i in 400:
			player.hp = 100.0
			await physics_frame
			if count.mode != "enter":
				break
		count.buried = false
		count._switch("rest", 60.0)
		player.grace_left = 0.0
		return count
	world.progress.path = save
	var count: Node2D = await court.call()
	player.hp = 5.0
	player.mutations.append("thorns")
	dummy("grub", Vector2(30, 0))
	world.add_blast(player.position, 80.0, 0.3, 500.0, "count")
	world.clouds.append({"pos": player.position, "radius": 90.0, "left": 60.0, "dps": 50.0, "hurts": "player", "by": "count"})
	world.add_pile(player.position + Vector2(80, 0), 20.0, "bloom")
	count.hp = 1.0
	count.bulk = 0
	player.hurt(500.0, count, "count")  # his blow lands, and your thorns finish him
	check(world.over == "won" and player.hp == 5.0 and world.farewell == world.FAREWELL_TIME, "beating the Count with your last breath wins")
	check(world.enemies.is_empty() and world.blasts.is_empty() and world.clouds.is_empty() and world.darts.is_empty() and world.boss == null and world.remains.boss == "count", "whatever could hurt or warn is gone at once")
	var copy = world.progress.get_script().new()
	copy.path = world.progress.path
	copy.load_file()
	check(copy.keys.has("count") and copy.seeds == world.progress.seeds and copy.seeds > 0 and copy.runs == 1, "key, seeds and the run are saved at the moment of his death")
	var ended: float = world.time
	player.hurt(500.0, null)
	player.sicken(500.0)
	world.finish("lost")
	await seconds(4.0)
	check(world.over == "won" and player.hp == 5.0 and world.enemies.is_empty(), "nothing hurts you, and the mulch stays where it is")
	check(hud.screen == null and hud._shown == 0.0, "he has the picture to himself")
	await seconds(world.FAREWELL_TIME - 4.0 + 0.1)
	check(world.farewell == 0.0 and hud.screen is Won, "then the sun comes up")
	check(near(world.time, ended, 0.05) and world.progress.runs == 1, "his exit costs you no time, and counts once")

	count = await court.call()
	check(world.over == "" and world.farewell == 0.0 and world.remains.is_empty() and hud.screen == null, "the next grave starts like any other")
	player.relics.append("dandelion")
	player.hurt(500.0, null)
	check(player.seed_left > 0.0, "a drifting seed")
	count.hurt(100000.0, Vector2.ZERO)
	check(player.seed_left == 0.0 and player.hp > 0.0 and world.over == "won", "resprouts when the Count falls")
	await seconds(0.2)
	await hold("dash", 0.02)
	check(world.farewell > 0.0, "his end cannot be skipped by accident")
	await seconds(world.GRAB_SKIP)
	await hold("restart", 0.02)
	await frames(2)
	check(world.farewell == 0.0 and world.over == "won" and hud.screen is Won, "but it can be skipped, and skipping does not start a new run")

	count = await court.call()
	player.relics.clear()
	player.hp = 1.0
	player.hurt(500.0, null)
	check(world.over == "lost", "you die first")
	count.hurt(100000.0, Vector2.ZERO)
	check(world.over == "lost" and world.farewell == 0.0, "and then he does: that is lost")

	count = await court.call()
	world.progress.difficulty = "hardcore"
	count.hurt(100000.0, Vector2.ZERO)
	await seconds(1.0)
	hud.close()
	copy.load_file()
	check(world.over == "won" and copy.keys.has("count") and copy.seeds == world.progress.seeds and copy.runs == 1, "whoever quits during his end has won, on hardcore too")
	world.progress.difficulty = "medium"

	count = await court.call()
	count.hp = 1.0
	player.position = count.position + Vector2(70, 0)
	player.aim = Vector2.LEFT
	player.facing = player.aim
	await hold("shovel", 0.1)
	check(world.over == "won" and world.shovel_win and world.farewell > 0.0, "a win by shovel alone is one, and ends the same way")
	await seconds(world.FAREWELL_TIME + 0.2)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(world.progress.path))
	world.progress.path = ""
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0
	world.progress.seeds = 0


## A boss you lost to says so when you are back, and each has a last line.
func _boss_words() -> void:
	const Words := preload("res://words.gd")
	Ledger.grudges = {}
	Ledger.stopped_before = ""
	check(Words.greeting("duke") == "", "a boss who has never beaten you has nothing to say")
	var heard := []
	for i in 5:
		Ledger.killed_by("duke", "duke")
		heard.append(Words.greeting("duke"))
	check(heard.slice(0, 2) == Words.GREETINGS.duke.slice(0, 2) and heard[2] == Words.THIRD_TIME.duke and heard[3] == Words.GREETINGS.duke[2] and heard[4] == Words.GREETINGS.duke[0], "another line after each loss, and one for the third running")
	Ledger.killed_by("wasp", "duke", true)
	check(Words.greeting("duke") == Words.NEVER_ARRIVED.duke, "he has heard that vermin got you on the way back")
	Ledger.killed_by("geyser", "duke")
	check(Words.greeting("duke") == Words.GREETINGS.duke[0] and Words.greeting("widow") == "", "a geyser is nobody's vermin, and the others know nothing")
	for boss in Ledger.BOSSES:
		check(Words.GREETINGS[boss].size() == 3 and [Words.THIRD_TIME, Words.NEVER_ARRIVED, Words.LAST, Words.SPEAKERS].all(func(list): return list.has(boss)), "%s has all his lines" % boss)
	Ledger.path = save
	Ledger.save_file()
	Ledger.open(save)
	check(Ledger.grudges == {"duke": 5}, "grudges are kept")
	var old := FileAccess.open(save, FileAccess.WRITE)
	old.store_string('{"counts": {"runs": 4}, "killer": "duke", "killer_again": 2}')
	old.close()
	Ledger.open(save)
	check(Ledger.grudges == {"duke": 2} and Ledger.count("runs") == 4, "a file from before knows who beat you last")
	Ledger.open("")
	Ledger.grudges = {"duke": 1}

	await fresh(3, false)
	world.seals = 3
	await frames(2)
	player.position = world.level.places[1].pos + Vector2(0, 7.0 * world.TILE)
	player.hp = 1000.0
	await frames(3)
	check(world.boss.awake and world.caption.get("text") == Words.GREETINGS.duke[0], "he greets you as the fight starts")
	var before: Vector2 = player.position
	await hold("up", 0.2)
	check(player.position != before, "and you can move all the while")
	await seconds(0.5 + world.CAPTION_TIME)
	check(world.caption.is_empty(), "then the slip is gone")
	world.boss.hurt(100000.0, Vector2.ZERO)
	check(world.caption.get("text") == Words.LAST.duke and Ledger.grudges.is_empty(), "he has the last word, and no grudge any more")
	await seconds(world.CAPTION_TIME + 0.6)
	check(world.caption.is_empty() and world.pulled() == 0.0, "which is over before the hand comes")
	world.progress.keys = [] as Array[String]
	world.progress.seeds = 0


func _gerald() -> void:
	world.progress.gerald_due = 0
	world.progress.runs = 0
	var worlds := 0
	for strata in Content.STRATA.size():
		world.progress.keys.assign(Content.STRATA.map(func(entry): return entry.boss))
		world.progress.strata = strata
		for i in 12:
			await fresh(200 + i, false)
			var gap: float = world.gerald.pos.distance_to(player.position) / world.TILE
			if gap > 3.0 and gap < 7.5 and not world.level.trail.has(Level.tile_of(world.gerald.pos)) and not world.level.blocked(world.gerald.pos, 16.0):
				worlds += 1
	check(worlds == 12 * Content.STRATA.size(), "Gerald sits near the start, beside the trail, in every world: %d" % worlds)
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0

	await fresh(3, false)
	var gerald = world.gerald
	var dead_with: int = Ledger.count("gerald")
	var seeds: int = world.progress.seeds
	player.position = gerald.pos + Vector2(60, 0)
	var piles: int = world.piles.size()
	await hold("play_dead", 2.0)
	await frames(2)
	check(gerald.mode == "idle" and world.piles.size() == piles + 1 and world.progress.seeds == seeds + 1 and Ledger.count("gerald") == dead_with + 1, "play dead with Gerald, and he leaves a present")
	Input.action_press("play_dead")
	await seconds(1.0)
	check(gerald.mode == "lie", "he always joins in")
	Input.action_release("play_dead")
	await seconds(1.0)
	check(world.piles.size() == piles + 1 and world.progress.seeds == seeds + 1, "but gives once a run")
	await fresh(3, false)
	player.position = world.gerald.pos + Vector2(60, 0)
	await hold("play_dead", 2.0)
	await frames(2)
	check(world.gerald_gave and world.progress.seeds == seeds + 1, "and digging again at once brings no second seed")
	world.progress.runs = world.gerald.SEED_RUNS
	await fresh(3, false)
	player.position = world.gerald.pos + Vector2(60, 0)
	await hold("play_dead", 2.0)
	await frames(2)
	check(world.progress.seeds == seeds + 2, "some runs later it does")

	gerald = world.gerald
	var hits: int = Ledger.count("gerald_hit")
	var enemies: int = world.enemies.size()
	piles = world.piles.size()
	for i in 3:
		check(gerald.mode == "idle", "he puts his hat back on")
		for twice in 2:
			world.swing_at(player.position.direction_to(gerald.pos), player.held.reach, deg_to_rad(player.held.arc))
		await seconds(2.0)
	check(gerald.hits == 3 and Ledger.count("gerald_hit") == hits + 3 and gerald.mode == "leave", "the third time he goes")
	await seconds(1.0)
	check(gerald.mode == "gone" and world.piles.size() == piles and world.enemies.size() == enemies, "unharmed, and worth nothing")
	var before: float = gerald.pos.distance_to(world.level.places[0].pos)
	await fresh(3, false)
	check(world.gerald.plaster and world.gerald.pos.distance_to(world.level.places[0].pos) > before, "and next time he sits further off, with a plaster")
	await fresh(3, false)
	check(not world.gerald.plaster, "but he forgives")
	world.progress.seeds = 0
	world.progress.runs = 0


## His own bowler, humming, and the post.
func _gerald_alone() -> void:
	Ledger.last = {}
	await fresh(3, false)
	world.enemies.clear()
	var gerald = world.gerald
	player.position = gerald.pos + Vector2(80, 0)
	await seconds(1.0)
	check(gerald.eyed < 0.0 and not gerald.humming, "Gerald minds his own business")
	await seconds(gerald.HUM_AFTER)
	check(gerald.humming, "and hums once you have been there for a while")
	Ledger.wearing = {"hat": "gerald_bowler"}
	await frames(2)
	check(gerald.eyed >= 0.0, "he notices his bowler")
	player.position = gerald.pos + Vector2(900, 0)
	await frames(2)
	var eyed: float = gerald.eyed
	player.position = gerald.pos + Vector2(80, 0)
	await frames(2)
	check(not gerald.humming and gerald.eyed > eyed, "far away nobody hums, and he looks only once")
	Ledger.wearing = {}
	Ledger.last = {"result": "lost", "by": "wasp", "hit_gerald": true}
	await fresh(3, false)
	world.enemies.clear()
	player.position = world.gerald.pos + Vector2(300, 0)
	await frames(2)
	check(world.gerald.humming, "whoever hit him last time hears it from afar")
	player.position = world.gerald.pos + Vector2(80, 0)
	await seconds(world.gerald.HUM_AFTER + 0.5)
	check(not world.gerald.humming, "but not from close by")
	Ledger.last = {}
	await fresh(3, false)
	world.enemies.clear()
	world.descended = 3
	var cards: int = Ledger.count("postcards")
	var piles: int = world.piles.size()
	player.position = world.gerald.pos + Vector2(60, 0)
	await hold("play_dead", 2.0)
	await frames(2)
	check(Ledger.count("postcards") == cards + 1 and world.piles.size() == piles and world.gerald_gave, "after three worlds his present is a postcard")


## What the last run leaves beside the shaft, and an outfit that goes together.
func _left_over() -> void:
	var whats := func() -> Array: return world.left_over.map(func(thing): return thing.what)
	Ledger.last = {}
	await fresh(3, false)
	check(world.left_over.is_empty(), "nothing lies there before the first run")
	for ending: Array in [["won", "sprout_bloom"], ["lost", "sprout_rotten"], ["gave_up", "sprout_burrow"]]:
		Ledger.last = {"result": ending[0], "by": ""}
		var worlds := 0
		for i in 8:
			await fresh(40 + i, false)
			var all: Array = whats.call()
			worlds += int(all.size() > 0 and all.all(func(what): return what == ending[1]) and world.left_over.all(func(thing): return not world.level.blocked(thing.pos, 20.0) and not world.level.trail.has(Level.tile_of(thing.pos))))
		check(worlds == 8, "%s: %d of 8 worlds show it, off the trail" % [ending[0], worlds])
	Ledger.last = {"result": "lost", "by": "wasp"}
	Ledger.killer = "wasp"
	Ledger.killer_again = 2
	await fresh(3, false)
	check("trophy" not in whats.call(), "twice is no reason to celebrate")
	Ledger.killer_again = 3
	await fresh(3, false)
	var enemies: int = world.enemies.size()
	check("trophy" in whats.call() and world.left_over[0].kind == "wasp", "three times running is")
	player.position = world.left_over[0].pos
	await seconds(1.0)
	check(player.hp == player.max_hp() and world.enemies.size() == enemies, "and it does nothing but stand there")
	for id: String in ["delve", "suet", "dampley"]:
		Ledger.last = {"result": "lost", "by": id}
		Ledger.killer = id
		await fresh(3, false)
		check("trophy" not in whats.call() and not whats.call().is_empty(), "%s stays below, however often" % id)
	Ledger.last = {"result": "won", "by": "count"}
	await fresh(3, false)
	check("count_hat" in whats.call() and world.left_over[-1].pos.distance_to(world.gerald.pos) < 70.0, "the Count's hat has found its way to Gerald")
	Ledger.last = {"result": "won", "by": "duke"}
	await fresh(3, false)
	check("count_hat" not in whats.call(), "but not after any other")
	for id: String in Ledger.SETS:
		check(Ledger.SLOTS.all(func(slot): return Ledger.SETS[id][slot].all(func(treat): return Ledger.TREATS[treat].slot == slot)), "the outfit for %s is made of things that exist" % id)
	Ledger.sets.clear()
	Ledger.wearing = {"hat": "iron_cap", "coat": "dress_uniform"}
	await fresh(3, false)
	check(Ledger.sets.is_empty(), "two pieces are no outfit")
	Ledger.wearing.shovel = "soup_ladle"
	await fresh(3, false)
	var hp: float = player.max_hp()
	check(Ledger.sets == ["morell"], "three are, and the Ledger notes it")
	Ledger.wearing = {}
	Ledger.sets.clear()
	Ledger.last = {}
	Ledger.killer = ""
	Ledger.killer_again = 0
	await fresh(3, false)
	check(player.max_hp() == hp, "without making anybody stronger")


## With two seals the boss sends one of his moves out: announced, twice at most, and to be stepped aside from.
func _scouts() -> void:
	for i in 4:
		world.progress.keys.assign(Ledger.BOSSES)
		world.progress.strata = i
		var who: String = Ledger.BOSSES[i]
		await fresh(3, false)
		for enemy in world.enemies.duplicate():
			if enemy != world.boss:
				world.enemies.erase(enemy)
				enemy.queue_free()
		world.wires.clear()
		world.cocoons.clear()
		world.watchers.clear()
		var wild := Vector2.ZERO
		for tile: Vector2i in world.level.trail:
			if world.level.place_at(Level.middle(tile)) < 0 and range(8).all(func(k): return not world.level.blocked(Level.middle(tile) + Vector2.from_angle(TAU * k / 8.0) * 130.0, 20.0)):
				wild = Level.middle(tile)
				break
		player.position = wild
		await seconds(1.0)
		var scouts = world.scouts
		scouts.wait = 0.5
		world.seals = 1
		await seconds(1.0)
		check(scouts.sent == 0, "%s: one seal is beneath his notice" % who)
		world.seals = 2
		Input.action_press("play_dead")
		await seconds(1.0)
		check(scouts.sent == 0, "%s: nobody bothers a corpse" % who)
		Input.action_release("play_dead")
		await seconds(1.2)
		check(scouts.sent == 1 and world.banner == scouts.NEWS[who][0] and world.blasts.is_empty() and world.wires.is_empty(), "%s: it is announced first" % who)
		player.hp = 100.0
		player.grace_left = 0.0
		await seconds(scouts.NOTICE)
		var came: bool = not world.blasts.is_empty() or not scouts.mole.is_empty() or world.wires.size() > 0
		check(came, "%s: and then it comes" % who)
		if who != "widow":
			for k in 300:
				if not world.blasts.is_empty() and world.blasts[0].left < 0.7:
					break
				await physics_frame
			var away := Vector2.ZERO
			for k in 16:  # the best way out, as somebody who looks would take it
				var at := player.position + Vector2.from_angle(TAU * k / 16.0) * 170.0
				if world.blasts.all(func(blast): return blast.pos.distance_to(at) > blast.radius + 14.0) and world.level.clear_line(player.position, at, 14.0):
					away = Vector2.from_angle(TAU * k / 16.0)
					break
			Bot.push("", away)
			await seconds(0.72)
			Bot.release_all()
			await seconds(1.2)
			check(player.hp == 100.0, "%s: whoever walks off is not hit (%d)" % [who, player.hp])
		else:
			check(world.wires.all(func(wire): return Geometry2D.get_closest_point_to_segment(player.position, wire.a, wire.b).distance_to(player.position) > 60.0) and world.cocoons.size() == 1, "widow: no wire is strung through you")
		for list: Array in [world.blasts, world.wires, world.cocoons, world.piles]:
			list.clear()
		scouts.wait = 0.1
		await seconds(0.3)
		scouts.wait = 0.0
		var second: int = scouts.sent
		await seconds(scouts.NOTICE + 1.0)
		scouts.wait = 0.0
		await seconds(1.0)
		check(second == 2 and scouts.sent == 2, "%s: twice in a world, and that is all" % who)
	world.progress.keys = [] as Array[String]
	world.progress.strata = 0
	world.progress.seeds = 0


## One grave a day, the same for everybody, once.
func _daily() -> void:
	const Daily := preload("res://daily.gd")
	Ledger.daily = {}
	Ledger.path = save
	var kept: Array = [world.progress.seeds, world.progress.keys.duplicate(), world.progress.bought.duplicate()]
	check(Daily.is_open() and Daily.dice("2026-12-24", 0) != Daily.dice("2026-12-25", 0) and Daily.dice("2026-12-24", 0) != Daily.dice("2026-12-24", 1), "every day and every world of it has dice of its own")
	var first := []
	for go in 2:
		Ledger.daily = {}
		randomize()
		var other: Node2D = Daily.dig()
		root.add_child(other)
		await frames(2)
		var here := [other.level.tiles.duplicate(), other.enemies.map(func(enemy): return [enemy.kind, enemy.home]), other.things.map(func(thing): return [thing.kind, thing.get("id", "")]), other.player.max_hp(), other.progress.difficulty]
		if go == 0:
			first = here
			check(Ledger.daily[Daily.today()].result == "left" and not Daily.is_open() and Daily.dig() == null, "it is used up as soon as it starts")
			Ledger.open(save)
			check(not Daily.is_open(), "and stays used when the game is opened again")
		else:
			check(here == first, "the same land, vermin, finds and kit for everybody")
			other.progress.seeds = 99
			other.time = 65.0
			other.boss.awake = true
			other.boss.hurt(1000000.0, Vector2.ZERO)
			other.finish("lost")  # skips the way down
			await frames(3)
			check(Ledger.daily[Daily.today()].result == "won" and Ledger.daily[Daily.today()].time >= 65.0, "a win is written down")
			other.go_down()
			other.get_node("HudLayer/Hud")._new_grave()
			check(other.strata.boss == "widow" and Ledger.daily[Daily.today()].world == 2 and Ledger.daily[Daily.today()].time >= 65.0, "it goes on below, on the same clock")
			var deep: Array = other.level.tiles.duplicate()
			var land := Level.new()
			land.strata = other.strata
			var dice := RandomNumberGenerator.new()
			dice.seed = Daily.dice(Daily.today(), 1)
			land.generate(dice)
			check(deep == Array(land.tiles), "in the same second world for everybody")
			other.player.hp = 1.0
			other.player.hurt(500.0, null, "wasp")
			await seconds(1.5)
			var hud: Control = other.get_node("HudLayer/Hud")
			check(Ledger.daily[Daily.today()].result == "lost" and hud.screen != null and hud.screen.planks.size() == 1, "and ends with one way out")
			await hold("restart", 0.1)
			await frames(3)
			check(other.over == "lost", "nobody digs it again")
		other.queue_free()
		await frames(2)
	check([world.progress.seeds, world.progress.keys, world.progress.bought] == kept, "your own shelves know nothing of it")
	Ledger.daily = {"2999-01-01": {"result": "won", "world": 1, "seals": 3, "time": 1.0}}
	check([Daily.date_at(1798156800.0, 0), Daily.date_at(1798156799.0, 0), Daily.date_at(1798156800.0, -300), Daily.date_at(1798156800.0 + 17999.0, -300), Daily.date_at(1798156800.0 + 18000.0, -300), Daily.date_at(1798156799.0, 60)]
			== ["2026-12-25", "2026-12-24", "2026-12-24", "2026-12-24", "2026-12-25", "2026-12-25"], "the date changes at midnight where you are: %s" % Daily.date_at(1798156800.0, 0))
	var ahead: Dictionary = Ledger.daily
	var noon := 43200 - int(fposmod(Time.get_unix_time_from_system() + Time.get_time_zone_from_system().bias * 60, 86400.0))
	Daily.later = noon
	Ledger.daily = {Daily.today(): {"result": "lost", "world": 1, "seals": 0, "time": 1.0}}
	var here := Daily.is_open()
	Daily.later = noon - 10800
	var west := Daily.is_open()
	Daily.later = noon - 64800
	check(not here and not west and Daily.is_open(), "three hours further west today's is still used; where it is still yesterday, yesterday's is not")
	Daily.later = 0
	Ledger.daily = ahead
	check(Daily.is_open(), "a clock that ran ahead once costs that day and no other")
	Ledger.daily[Daily.today()] = Ledger.daily["2999-01-01"]
	check(not Daily.is_open(), "and today's is used once it is dug")
	Ledger.daily = {}
	for i in 15:
		Ledger.dug_daily("2999-01-%02d" % (i + 1), "lost", 1, 0, 5.0)
	check(Ledger.daily.size() == Ledger.DAYS, "the last %d days are kept" % Ledger.DAYS)
	Ledger.dug_daily(Daily.today(), "lost", 1, 0, 5.0)
	check(Ledger.daily.size() == Ledger.DAYS and not Daily.is_open(), "and today's is among them even after a clock that ran ahead")
	Ledger.open("")
	player = world.player


## Everything worth a treat is counted.
func _ledger() -> void:
	await fresh(3, false)
	check(Ledger.path == "", "the checks do not write in the real ledger")
	var before := {}
	var gained := func(id: String) -> int: return Ledger.count(id) - before.get(id, 0)
	for id in ["slain_grub", "slain_duke", "played_dead", "lain", "fooled", "scooped", "compostings", "seeds", "seals", "secrets", "dungeons", "relics", "wins", "beat_duke", "deaths"]:
		before[id] = Ledger.count(id)
	for enemy in world.enemies.duplicate():
		if enemy != world.boss:
			world.enemies.erase(enemy)
			enemy.queue_free()
	world.piles.clear()
	dummy("grub", Vector2(100, 0)).hurt(10000.0, Vector2.ZERO)
	check(gained.call("slain_grub") == 1, "a kill")
	world.piles.clear()
	world.add_pile(player.position + Vector2(30, 0), 30.0, "bloom")
	await hold("scoop", 0.4)
	check(gained.call("scooped") == 30, "scooped mulch %d" % gained.call("scooped"))
	var turnip = world.spawn("turnip", player.position + Vector2(200, 0))
	turnip.alert = true
	turnip.last_known = player.position
	turnip.stats.start = 0.0
	turnip.stats.speed = 0.0
	await hold("play_dead", 2.6)
	check(gained.call("played_dead") == 1 and gained.call("lain") in [2, 3] and gained.call("compostings") == 1, "playing dead and composting %s" % [["played_dead", "lain", "compostings"].map(gained)])
	check(gained.call("fooled") == 1, "a turnip that fell for it")
	await hold("play_dead", 1.0)
	check(gained.call("played_dead") == 2 and gained.call("compostings") == 1, "an empty pack composts nothing")
	player.take_relic("nail")
	world.break_wall(Vector2i(2, 2))
	check(gained.call("relics") == 1 and gained.call("secrets") == 1, "a relic and a secret")
	for i in world.level.places.size():
		if world.level.places[i].type == "gauntlet":
			player.position = world.level.places[i].pos
			world.geysers.clear()
			await frames(3)
			var offered = world.things.filter(func(thing): return thing.kind == "relic" and thing.place == i)
			world.use(offered[0])
	check(gained.call("dungeons") == 1 and gained.call("seals") == 1, "a mini dungeon and its seal")
	world.boss.awake = true
	world.boss.hurt(100000.0, Vector2.ZERO)
	check(gained.call("slain_duke") == 1 and gained.call("seeds") == world.earned and world.earned > 12, "the boss, and all seeds found")
	check(gained.call("wins") == 1 and gained.call("beat_duke") == 1 and world.over == "" and gained.call("deaths") == 0, "the win is written down while he still falls")
	world.progress.keys = [] as Array[String]
	world.progress.seeds = 0


## The name on the headstone, and books from before there was one.
func _name() -> void:
	const BOOK := "user://test_name_ledger.json"
	Ledger.open("")
	check(Ledger.name_or_not() == "the undertaker", "nameless he is the undertaker")
	DirAccess.remove_absolute(BOOK)
	Ledger.open(BOOK)
	check(not Ledger.asked and Ledger.paper_read == Ledger.version(), "somebody new is asked for a name, and has missed no news")
	var file := FileAccess.open(BOOK, FileAccess.WRITE)
	file.store_string('{"counts": {"deaths": 26}, "difficulty": "hard", "wearing": {"hat": "halo"}}')
	file.close()
	Ledger.open(BOOK)
	check(Ledger.count("deaths") == 26 and Ledger.difficulty == "hard" and Ledger.wearing == {"hat": "halo"}, "an old book opens as before")
	check(not Ledger.asked and Ledger.paper_read == "", "and its owner is asked too, and gets the news")
	Ledger.name_him("  A very long name, this one\n ")
	Ledger.open(BOOK)
	check(Ledger.name_or_not() == "A very long name" and Ledger.asked and Ledger.count("deaths") == 26, "a name is cut to fit and kept: " + Ledger.name_or_not())
	Ledger.name_him(" ")
	check(Ledger.name_or_not() == "the undertaker" and Ledger.asked, "no name is an answer too")
	Ledger.open("")
	DirAccess.remove_absolute(BOOK)
	_damaged_books(BOOK)


## Whatever happens to a book, what was in it is still somewhere, and a save that was cut short is not taken for one.
func _damaged_books(book: String) -> void:
	var put := func(file: String, text: String) -> void: FileAccess.open(file, FileAccess.WRITE).store_string(text)
	var kept := '{"counts": {"deaths": 26}}'
	for text: String in ["", kept.left(17), "[1, 2]"]:
		put.call(book, text)
		Ledger.open(book)
		check(Ledger.count("deaths") == 0, "a damaged ledger is a fresh start")
		Ledger.add("deaths")
		Ledger.save_file()
		check(FileAccess.file_exists(book + ".broken") == (text != "") and FileAccess.get_file_as_string(book + ".broken") == text, "but it is put aside before anything is written over it, unless it is empty: '%s'" % text)
		DirAccess.remove_absolute(book + ".broken")
	Ledger.open(book)
	check(Ledger.count("deaths") == 1 and not FileAccess.file_exists(book + ".new") and not FileAccess.file_exists(book + ".broken"), "a whole save leaves one file and nothing beside it")
	var asides := func() -> Array:
		return range(1, 11).map(func(i): return book + ".broken" + (str(i) if i > 1 else "")).filter(FileAccess.file_exists).map(FileAccess.get_file_as_string)
	put.call(book, "")
	put.call(book + ".new", kept.left(17))
	Ledger.open(book)
	Ledger.save_file()
	check(asides.call() == [kept.left(17)], "an empty book beside half a new one: the half is kept, not the nothing: %s" % [asides.call()])
	put.call(book, kept.left(12))
	put.call(book + ".new", kept.left(15))
	Ledger.open(book)
	Ledger.open(book)
	Ledger.save_file()
	check(asides.call() == [kept.left(17), kept.left(12), kept.left(15)], "damaged a second time: both halves go beside the first, each once: %s" % [asides.call()])
	for i in 9:
		put.call(book, "[%d]" % i)
		Ledger.open(book)
	check(asides.call().size() == 9 and asides.call()[0] == kept.left(17) and asides.call()[8] == "[8]", "nine at most, the first ones stay and the last gives way: %s" % [asides.call()])
	for i in range(1, 11):
		DirAccess.remove_absolute(book + ".broken" + (str(i) if i > 1 else ""))
	DirAccess.remove_absolute(book + ".new")
	put.call(book, kept)
	put.call(book + ".new", kept.left(17))
	Ledger.open(book)
	check(Ledger.count("deaths") == 26, "half a save beside a whole book: the book counts")
	Ledger.save_file()
	Ledger.open(book)
	check(Ledger.count("deaths") == 26 and not FileAccess.file_exists(book + ".new"), "and the next save goes through")
	DirAccess.remove_absolute(book)
	put.call(book + ".new", kept)
	Ledger.open(book)
	check(Ledger.count("deaths") == 26, "ended between the two: the new one is whole and counts")
	put.call(book, kept.left(17))
	put.call(book + ".new", kept)
	Ledger.open(book)
	check(Ledger.count("deaths") == 26, "a damaged book beside a whole new one: the new one counts")
	# somebody else has the book open, a virus scanner for one
	DirAccess.remove_absolute(book + ".new")
	put.call(book, kept)
	Ledger.open(book)
	var hands := [FileAccess.open(book, FileAccess.READ)]
	Ledger.add("deaths")
	var begun := Time.get_ticks_msec()
	Ledger.save_file()
	var took := Time.get_ticks_msec() - begun
	check(FileAccess.get_file_as_string(book) == kept and FileAccess.file_exists(book + ".new"), "while it is held the old book stays, and the new one waits beside it")
	check(took < 250, "and the game does not stand still for it: %d ms" % took)
	Ledger.open(book)
	check(Ledger.count("deaths") == 27, "nothing is lost by it: %d" % Ledger.count("deaths"))
	Ledger.add("deaths")
	Ledger.patience = 500  # on a busy PC the other one may be late
	var other := Thread.new()
	other.start(func() -> void:
		OS.delay_msec(60)
		hands.clear())
	Ledger.save_file()
	other.wait_to_finish()
	Ledger.patience = 5
	check(not FileAccess.file_exists(book + ".new") and JSON.parse_string(FileAccess.get_file_as_string(book)).counts.deaths == 28, "let go in time, the swap goes through at the second try")
	DirAccess.remove_absolute(book)
	var shelves: RefCounted = Progress.new()
	shelves.path = book
	DirAccess.remove_absolute(book + ".new")
	put.call(book + ".new", '{"shelves": 3, "seeds": 12}')
	shelves.load_file()
	check(shelves.seeds == 12, "the bench reads like that too")
	Ledger.open("")
	for file: String in [book, book + ".new", book + ".broken"]:
		DirAccess.remove_absolute(file)


## Wipe Player Data: everything of his, on every difficulty, or nothing at all if somebody else holds one of the books.
func _wipe() -> void:
	var books: Array[String] = ["user://test_wipe.json", "user://test_wipe_hard.json", "user://test_wipe_ledger.json", "user://test_wipe_fights.jsonl"]
	var other := "user://test_wipe_settings.json"  # a constant of a function is not known in its lambdas
	var sweep := func() -> void:
		for book: String in books + ([other] as Array[String]):
			for end: String in ["", ".new", ".wiped", ".wiped.new"]:
				DirAccess.remove_absolute(book + end)
	var full := ['{"shelves": 3, "seeds": 41, "runs": 7, "strata": 1, "keys": ["duke"], "bought": {"coat": 2}, "tools": {"rake": 1}}', '{"shelves": 3, "seeds": 9, "bought": {"blade": 1}}',
		'{"counts": {"deaths": 26, "beat_duke": 3}, "name": "Ida", "asked": true, "wearing": {"hat": "duke_crown"}, "difficulty": "hard"}', '{"boss": "duke", "result": "won", "seconds": 70.5, "difficulty": "hard"}\n']
	var fill := func(texts: Array) -> void:
		for i in books.size():
			FileAccess.open(books[i], FileAccess.WRITE).store_string(texts[i])
		FileAccess.open(other, FileAccess.WRITE).store_string("{}")
	var begin := func(difficulty: String) -> RefCounted:
		Ledger.open(books[2])
		Fights.path = books[3]
		Fights.forget()
		var shelves: RefCounted = Progress.new()
		shelves.path = books[0]
		shelves.hardcore_path = books[1]
		shelves.load_file()
		shelves.choose(difficulty)
		return shelves
	var there := func(end := "") -> Array: return books.map(func(book): return FileAccess.get_file_as_string(book + end) if FileAccess.file_exists(book + end) else "")
	for difficulty: String in ["hard", "hardcore"]:
		sweep.call()
		fill.call(full)
		var shelves: RefCounted = begin.call(difficulty)
		check(shelves.seeds == (9 if difficulty == "hardcore" else 41) and Ledger.called == "Ida" and Fights.last().size() == 1, "%s: he has something to lose" % difficulty)
		var hands := [FileAccess.open(books[3], FileAccess.READ)]
		check(not shelves.wipe() and there.call() == full and there.call(".wiped") == ["", "", "", ""], "while another program holds the last of the four, nothing is wiped: %s" % [there.call()])
		check(shelves.seeds > 0 and Ledger.called == "Ida" and Ledger.count("deaths") == 26, "and he still has it all")
		hands.clear()
		check(shelves.wipe() and there.call() == ["", "", "", ""] and there.call(".wiped") == full, "let go, all four are put away: %s" % [there.call(".wiped")])
		check(shelves.seeds == 0 and shelves.runs == 0 and shelves.keys.is_empty() and shelves.bought.is_empty() and shelves.tools.is_empty() and shelves.open_strata() == 1, "the shelves are bare")
		check(Ledger.count("deaths") == 0 and Ledger.wearing.is_empty() and Ledger.difficulty == "medium" and not Ledger.asked and Fights.last().is_empty(), "the ledger too, and he is asked for a name again")
		check(FileAccess.file_exists(other), "the settings are not his to lose")
		shelves.choose("medium")
		shelves.seeds = 3
		shelves.save_file()
		Ledger.save_file()
		shelves = begin.call("medium")
		check(shelves.seeds == 3 and shelves.path == books[0] and shelves.level("coat") == 0, "and what he digs up next is kept")
		shelves.choose("hardcore")
		check(shelves.seeds == 0 and shelves.bought.is_empty(), "on Hardcore he begins again as well")
	# again, and with half a save beside a damaged one
	FileAccess.open(books[0], FileAccess.WRITE).store_string("{\"seeds\": 4")
	FileAccess.open(books[0] + ".new", FileAccess.WRITE).store_string("{\"se")
	var damaged: RefCounted = begin.call("medium")
	check(damaged.wipe() and FileAccess.get_file_as_string(books[0] + ".wiped") == "{\"seeds\": 4" and FileAccess.get_file_as_string(books[0] + ".wiped.new") == "{\"se" and not Ledger.is_there(books[0]), "a damaged save goes too, with whatever lies beside it")
	check(not FileAccess.file_exists(books[1] + ".wiped") and not FileAccess.file_exists(books[3] + ".wiped"), "and nothing of the time before is left among it")
	var nowhere: RefCounted = Progress.new()
	nowhere.path = ""
	check(not nowhere.wipe(), "without a file there is nothing to wipe")
	Ledger.open("")
	Fights.path = ""
	Fights.forget()
	sweep.call()
	for i in range(1, 10):
		DirAccess.remove_absolute(books[0] + ".broken" + (str(i) if i > 1 else ""))


## What four headstones will tell. Kept in the counts, where a game from before leaves it alone.
func _stones() -> void:
	const BOOK := "user://test_stones_ledger.json"
	const NOTHING := {"usual": [], "deepest": [], "longest": [], "shortest": []}
	var file := FileAccess.open(BOOK, FileAccess.WRITE)
	file.store_string('{"counts": {"runs": 38, "deaths": 30, "furthest": 4, "fights_lost_duke": 9}, "killer": "wasp", "killer_again": 2}')
	file.close()
	Ledger.open(BOOK)
	check(Ledger.stones() == NOTHING and Ledger.count("deaths") == 30 and Ledger.killer == "wasp", "an old book opens as before, and its stones start at nothing")
	Ledger.run_over("won", 1, 400.0, "duke")
	Ledger.run_over("gave_up", 3, 9.0)
	Ledger.run_over("lost", 4, 8.0)  # Hardcore, given up
	check(Ledger.stones() == NOTHING and Ledger.count("deaths") == 31, "neither a win nor giving up is written on a stone")
	Ledger.run_over("lost", 2, 100.5, "bone_mole", false, 400.0)
	check(Ledger.stones() == {"usual": ["bone_mole", 1], "deepest": ["bone_mole", 2], "longest": ["bone_mole", 500.5], "shortest": ["bone_mole", 500.5]}, "one death is on all four, with the worlds above it: %s" % Ledger.stones())
	Ledger.run_over("lost", 1, 19.0, "wasp")
	Ledger.run_over("lost", 1, 60.0, "wasp")
	Ledger.run_over("won", 1, 5.0, "duke")
	Ledger.run_over("won", 4, 5.0, "count", false, 3000.0)
	var all := {"usual": ["wasp", 2], "deepest": ["bone_mole", 2], "longest": ["bone_mole", 500.5], "shortest": ["wasp", 19.0]}
	check(Ledger.stones() == all, "two by the same one, one deeper down: %s" % Ledger.stones())
	Ledger.open(BOOK)
	check(Ledger.stones() == all, "and on disk: %s" % Ledger.stones())
	Ledger.open("")
	check(Ledger.stones() == NOTHING, "a new book has none")
	DirAccess.remove_absolute(BOOK)


## Every tenth grave keeps what did it. Older books do not know, and say so.
func _layers() -> void:
	const BOOK := "user://test_layers_ledger.json"
	const OwnDig := preload("res://ui/own_dig.gd")
	var file := FileAccess.open(BOOK, FileAccess.WRITE)
	file.store_string('{"counts": {"runs": 38, "deaths": 30}, "killer": "wasp"}')
	file.close()
	Ledger.open(BOOK)
	check(Ledger.layers.is_empty() and Ledger.pages.is_empty(), "an old book has no layers and no pages")
	Ledger.run_over("lost", 1, 60.0, "hog")
	check(Ledger.layers.is_empty(), "the 39th grave is no layer")
	Ledger.run_over("lost", 2, 60.0, "geyser")
	for i in 9:
		Ledger.run_over("lost", 1, 60.0, "turnip")
	Ledger.run_over("won", 1, 60.0, "duke")
	Ledger.run_over("gave_up", 1, 60.0)
	Ledger.open(BOOK)
	check(Ledger.layers == {"40": {"result": "lost", "by": "geyser"}, "50": {"result": "won", "by": "duke"}}, "the 40th and the 50th are, on disk too: %s" % Ledger.layers)
	var bands := OwnDig.layers(Ledger.count("runs"), Ledger.layers)
	check(bands.map(func(band): return [band.kind, band.from, band.to]) == [["loose", 51, 51], ["known", 50, 50], ["known", 40, 40], ["undated", 1, 30], ["last", 0, 0]], "from the lawn down: loose, two layers, undated soil")
	check(OwnDig.layers(0, {}).size() == 1 and OwnDig.layers(9, {}).size() == 2 and OwnDig.layers(10, {}).size() == 3, "0, 9 and 10 graves")
	Ledger.open("")
	DirAccess.remove_absolute(BOOK)
	check("--audio-driver" in Settings._line() and AudioServer.get_driver_name() == "Dummy", "a silent game starts again silent")


## Torn pages: in hidden places only, one to a run, never one you have, and nothing gained by it.
## One picture in every world, behind a wall, and what the one in it wears.
func _portraits() -> void:
	Ledger.open("")
	var hanging := func() -> Array: return world.things.filter(func(thing): return thing.kind == "portrait")
	for strata in Content.STRATA.size():
		world.progress.keys.assign(Content.STRATA.map(func(entry): return entry.boss))
		world.progress.strata = strata
		var boss: String = Content.STRATA[strata].boss
		var treat: String = Portraits.PICTURES[boss].treat
		var name: String = Portraits.PICTURES[boss].name
		await fresh(40 + strata, false)
		_alone(world.boss)
		var level = world.level
		check(hanging.call().size() == 1 and not level.portrait.is_empty() and level.portrait.clues.size() == 2, "%s hangs somewhere, and two things lie on the way" % name)
		if level.portrait.is_empty():
			continue
		check(world.secrets_total == level.tiles.count(Level.CRACKED) - 1 + level.places.filter(func(place): return place.type == "nook").size(), name + " is not one of the secrets that are counted")
		check(level.portrait.clues.all(func(clue): return world.things.all(func(thing): return thing.pos.distance_to(clue.pos) > 40.0) and world.plants.all(func(plant): return plant.pos.distance_to(clue.pos) > 40.0)), name + ": nothing stands on what lies on the way")
		var glanced := 0
		for i in 660:
			world.gerald.clock = i / 60.0
			glanced += int(world.gerald.glances())
		check(glanced > 60 and glanced < 130, name + ": Gerald glances that way for %.1f s of 11" % (glanced / 60.0))
		var door: Vector2i = level.portrait.door
		var side: Vector2 = level.portrait.pos.direction_to(Level.middle(door))
		var before := [world.secrets_found, player.hp, player.relics.size(), player.pack_total()]
		player.position = Level.middle(door) + side * 60.0
		player.facing = -side
		check(not level.blocked(player.position, 10.0) and not Ledger.has(treat), name + ": you can stand in front of the wall")
		Bot.push("", -side)
		await frames(2)
		await hold("shovel", 0.1)
		await seconds(0.4)
		check(level.tile_at(door) == Level.FLOOR, name + ": the shovel opens it")
		for i in 200:
			if Ledger.has(treat):
				break
			await physics_frame
		Bot.release_all()
		check(Ledger.has(treat) and hanging.call().is_empty(), name + ": walking on is enough: " + player.news)
		check([world.secrets_found, player.hp, player.relics.size(), player.pack_total()] == before, name + " makes nobody stronger")
		var tiles: PackedByteArray = level.tiles.duplicate()
		var marks: Array = level.marks.map(func(mark): return [mark.kind, mark.pos])
		await fresh(40 + strata, false)
		check(hanging.call().is_empty() and world.level.portrait.is_empty() and not world.gerald.glances(), name + " does not hang there twice")
		for tile: Vector2i in level.vaults[-1][1] + [door]:
			tiles[tile.y * level.size.x + tile.x] = Level.WALL
		check(Array(tiles) == Array(world.level.tiles) and marks == world.level.marks.map(func(mark): return [mark.kind, mark.pos]), name + ": the rest of the world is the same without it")
	Ledger.open("")
	world.progress.strata = 0
	for run_seed in range(1000, 1040):  # what is written on a page
		await fresh(run_seed, false)
		var pages: Array = world.things.filter(func(thing): return thing.kind == "page")
		if pages.is_empty():
			continue
		check(world.level.place_at(pages[0].pos) != world.level.place_at(world.level.portrait.pos) and pages[0].pos.distance_to(world.level.portrait.pos) > 300.0, "a page and a picture do not share a room")
		_alone(world.boss)
		player.position = pages[0].pos
		await frames(3)
		check(world.caption.get("text", "") == Portraits.whisper(world.level), "the page says: " + world.caption.get("text", ""))
		break
	world.daily = "2026-01-01"
	world.start(1000)
	check(world.level.portrait.is_empty() and world.things.all(func(thing): return thing.kind not in ["portrait", "page"]), "nothing to take home hangs or lies in a Daily Grave")
	world.daily = ""
	Ledger.open("")
	player = world.player


## One room in the first world still looks like the first evening. In there everything is as anywhere else.
func _evening() -> void:
	const BOOK := "user://test_evening_ledger.json"
	Ledger.open(BOOK)
	world.progress.keys.assign(Content.STRATA.map(func(entry): return entry.boss))
	for strata in [1, 2, 3]:
		world.progress.strata = strata
		await fresh(60 + strata, false)
		check(not world.level.evening.has_area() and world.level.places.all(func(place): return place.type != "evening"), "world %d has no first evening" % (strata + 1))
	world.progress.strata = 0
	for run_seed in [60, 61, 701]:  # the last one once found no room for it
		await fresh(run_seed, false)
		var level = world.level
		var view = world.view
		var room: Rect2i = level.evening
		var index: int = level.places.find_custom(func(place): return place.type == "evening")
		var name := "evening of seed %d" % run_seed
		check(room.has_area() and index > 0, name + " is there")
		if index < 0:
			continue
		var turnips: Array = world.enemies.filter(func(enemy): return enemy.home_place == index)
		check(turnips.size() in [1, 2, 3] and turnips.all(func(enemy): return enemy.kind == "turnip" and room.has_point(Level.tile_of(enemy.position)) and view._is_round(enemy)), "%s: %d round turnips" % [name, turnips.size()])
		var other: Node2D = world.spawn("turnip", player.position + Vector2(90, 0))
		check(turnips[0].stats == other.stats and turnips[0].hp == other.hp and turnips[0].get_script() == other.get_script() and not view._is_round(other), name + ": ordinary turnips in everything but their looks, and nobody outside is round")
		other.position = level.places[index].pos
		check(view._is_round(other), name + ": whoever runs in there is round as well")
		turnips[0].position = player.position
		check(view._is_round(turnips[0]), name + ": and those who live there stay so outside")
		_alone(world.boss)
		view.step = 0
		view._open_places(1.0)
		var trees: Array = level.props.keys().filter(func(tile): return level.props[tile] == "tree_evening")
		check(trees.size() >= 3 and trees.all(func(tile): return room.has_point(tile) and level.tile_at(tile) == Level.TREE and view._is_covered(Level.middle(tile))), name + ": %d trees, unseen from the front" % trees.size())

		# In by the mouth and out again, on foot.
		var out := Vector2(level.mouths[index][1])
		var outside: Vector2 = Level.middle(level.mouths[index][0]) + out * Level.TILE
		player.position = outside
		await frames(3)
		check(not level.places[index].visited and Ledger.count("evening") == (0 if run_seed == 60 else 1), name + ": not found from outside")
		var before := [world.secrets_found, world.secrets_total, player.hp, player.relics.size(), player.pack_total(), world.seals]
		player.news = ""
		for i in 300:
			if room.grow(-1).has_point(Level.tile_of(player.position)):
				break
			Bot.push("", -out)
			await physics_frame
		check(room.grow(-1).has_point(Level.tile_of(player.position)) and level.places[index].visited and world.banner == Level.EVENING[0], name + ": you can walk in, and it has a name")
		check(Ledger.count("evening") == 1 and (player.news != "") == (run_seed == 60), name + ": the Ledger notes it the first time only")
		check([world.secrets_found, world.secrets_total, player.hp, player.relics.size(), player.pack_total(), world.seals] == before, name + " makes nobody stronger")
		for i in 300:
			if player.position.distance_to(outside) < 40.0:
				break
			Bot.push("", player.position.direction_to(level.next_step(player.position, outside, 14.0)))
			await physics_frame
		Bot.release_all()
		check(player.position.distance_to(outside) < 40.0, name + ": and out again")

		# One of them fights and falls like any other.
		player.position = level.places[index].pos + out * Level.TILE * 2.0
		var one: Node2D = world.spawn("turnip", player.position - out * 150.0)
		one.home_place = index
		player.grace_left = 0.0
		var health: float = player.hp
		for i in 400:
			if player.hp < health:
				break
			await physics_frame
		check(player.hp < health and one.alert, name + ": a round turnip sees you and bites")
		player.hp = player.max_hp()
		var heaps: int = world.piles.size()
		var slain := Ledger.count("slain_turnip")
		one.hp = 1.0
		one.position = level.slide(player.position, -out * 40.0, 10.0)
		one.recover_left = 1000.0
		one.hurt(5.0, Vector2.ZERO)
		await frames(2)
		check(world.piles.size() == heaps + 1 and Ledger.count("slain_turnip") == slain + 1, name + ": it leaves mulch, and counts as a turnip")
	Ledger.open("")
	check(Ledger.count("evening") == 0, "a book without it opens as before")
	Ledger.open(BOOK)
	check(Ledger.count("evening") == 1, "and the line is still there the next day")

	# In a Daily Grave it is the same for everybody, whatever is in their book, and nothing comes home.
	var lands := []
	for file: String in [BOOK, ""]:
		Ledger.open(file)
		if file == "":
			Ledger.add("portrait_duke")
		world.daily = "2026-01-01"
		world.start(77)
		player = world.player
		lands.append([world.level.tiles.duplicate(), world.level.evening, str(world.level.marks)])
	_alone(world.boss)
	player.position = world.level.places[world.level.places.find_custom(func(place): return place.type == "evening")].pos
	await frames(3)
	check(lands[0] == lands[1] and lands[0][1].has_area(), "the same one in everybody's Daily Grave")
	check(world.banner == Level.EVENING[0] and Ledger.count("evening") == 0, "which has its name, but no line in the Ledger")
	world.daily = ""
	Ledger.open("")
	DirAccess.remove_absolute(BOOK)
	await fresh()


func _pages() -> void:
	const Pages := preload("res://pages.gd")
	world.progress.runs = 0
	world.progress.keys.assign([])
	world.progress.strata = 0
	Ledger.pages.clear()
	var all: Array = Pages.PAGES.keys()
	check(all.size() == 12 and all.all(func(id): return ResourceLoader.exists("res://ui/pages/%s.png" % id)), "twelve pages, and their pictures")
	var lying := func() -> Array: return world.things.filter(func(thing): return thing.kind == "page")
	var with := 0
	var run_seed := -1
	for i in 32:
		var land := Level.new()
		land.strata = Content.STRATA[i % 4]
		land.with_portrait = true
		var dice := RandomNumberGenerator.new()
		dice.seed = 1000 + i
		land.generate(dice)
		var state := dice.state
		var page := Pages.hide(land)
		check(Pages.hide(land) == page and dice.state == state, "world %d: the same page again, and the world's dice lie still" % i)
		if page.is_empty():
			continue
		with += 1
		run_seed = 1000 + i if i % 4 == 0 else run_seed
		var at := land.place_at(page.pos)
		check(land.places[at].type in ["nook", "hollow"] and not land.blocked(page.pos, 10.0), "world %d: in %s, on free ground" % [i, land.places[at].name])
		check(land.marks.all(func(mark): return mark.pos.distance_to(page.pos) > 34.0), "world %d: and not under anything" % i)
	check(with >= 9 and with <= 23 and run_seed >= 0, "in about every other world (%d of 32)" % with)
	await fresh(run_seed, false)
	check(lying.call().size() == 1 and not world.page_found, "one lies there")
	var thing: Dictionary = lying.call()[0]
	for enemy in world.enemies.duplicate():
		world.enemies.erase(enemy)
		enemy.queue_free()
	var before := [player.hp, player.relics.size(), player.pack_total()]
	player.position = thing.pos
	check(world.usable().get("kind", "") != "page", "it needs no button")
	await frames(3)
	check(lying.call().is_empty() and Ledger.pages == [thing.id] and world.page_found, "walking over it is enough: " + player.news)
	check([player.hp, player.relics.size(), player.pack_total()] == before, "and it makes nobody stronger")
	world.start(run_seed)
	check(lying.call().size() == 1 and lying.call()[0].id != thing.id, "the next run has another one")
	world.page_found = true
	world.over = "descended"
	world.start(run_seed, false, world.player)
	check(lying.call().is_empty(), "deeper down in the same run there is no second one")
	Ledger.pages.assign(all)
	world.start(run_seed)
	check(lying.call().is_empty() and Pages.missing().is_empty(), "and none once all are found")
	Ledger.pages.clear()


func _difficulty() -> void:
	check(world.progress.difficulty == "medium" and ["hp", "damage", "seeds"].all(func(what): return world.progress.factor(what) == 1.0), "medium changes nothing")
	for id in Ledger.DIFFICULTIES:
		var share: Dictionary = Ledger.DIFFICULTIES[id]
		world.progress.choose(id)
		await fresh()
		var hp: float = player.hp
		player.hurt(20.0, null)
		player.sicken(10.0)
		check(near(hp - player.hp, 30.0 * share.damage, 0.01), "%s: blows and clouds" % id)
		check(near(dummy("grub", Vector2(300, 0)).hp, Content.ENEMIES.grub.hp * share.hp, 0.01), "%s: health of vermin" % id)
		world.earned = 0
		world.earn_seeds("boss")
		check(world.earned == roundi(world.SEEDS.boss * share.seeds), "%s: seeds" % id)
		var seeds: int = world.progress.seeds
		world.finish("lost")
		check(world.progress.seeds == (0 if id == "hardcore" else seeds), "%s: what a death leaves" % id)
	world.progress.choose("medium")
	world.progress.seeds = 0


## Someone who owns every relic can still clear the places that pay with one.
func _spares() -> void:
	await fresh(3, false)
	player.relics.assign(Content.RELICS.keys() + Content.CURSED.keys())
	for i in world.level.places.size():
		var place: Dictionary = world.level.places[i]
		if place.type in ["vigil", "gauntlet"]:
			player.position = place.pos + Vector2(0, 80)
			world.geysers.clear()
			await frames(3)
			world.offer_relics(place.pos, Content.RELICS)
			var offered = world.things.filter(func(thing): return thing.kind == "relic" and thing.place == i)
			var seals: int = world.seals
			var seeds: int = world.earned
			world.use(offered[-1])
			check(world.seals == seals + 1 and world.earned > seeds and player.relics.size() == Content.RELICS.size() + Content.CURSED.size(), "%s pays its seal to someone who owns everything" % place.name)


func _endings() -> void:
	await fresh(3, false)
	player.hurt(500.0, null)
	check(world.over == "lost" and player.hp == 0.0, "running out of health loses")
	await seconds(0.7)
	Input.action_press("restart")
	await frames(2)
	Input.action_release("restart")
	check(world.over == "" and world.player.hp == 100.0 and world.level.places.size() >= 8 and world.player.mutations.is_empty(), "restart gives a new world")


func _tap(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.physical_keycode = key
	event.pressed = true
	Input.parse_input_event(event)
	await frames(3)
	event = event.duplicate()
	event.pressed = false
	Input.parse_input_event(event)
	await frames(3)


## What the potting bench says all your levels add up to.
func screen_total(progress: RefCounted, id: String) -> float:
	return preload("res://ui/bench.gd").total(id, progress.level(id)).to_float()


func _bench() -> void:
	await fresh()
	var progress = world.progress
	progress.seeds = 70
	progress.bought = {}
	progress.keys.clear()
	player.hurt(500.0, null)
	await seconds(1.3)
	await _tap(KEY_F)  # from the obituary to the bench
	await _tap(KEY_F)
	check(progress.level("coat") == 1 and progress.seeds == 45, "seeds buy an upgrade on the bench")
	await _tap(KEY_F)
	check(progress.level("coat") == 2 and progress.seeds == 0, "the next level costs more")
	await _tap(KEY_F)
	check(progress.level("coat") == 2, "and you cannot buy what you cannot afford")
	var screen = world.get_node("HudLayer/Hud").screen
	await _tap(KEY_D)
	check(screen.picked.id == "blade", "the keys choose")
	await _tap(KEY_R)
	check(world.player.max_hp() == 127.0 and world.player.hp == 127.0 and progress.seeds == 0, "upgrades and seeds carry over to the next run %s" % [[world.over, world.player.max_hp(), world.player.hp, progress.seeds]])
	for id in progress.UPGRADES:
		progress.bought[id] = progress.UPGRADES[id].levels
		check(progress.price(id) == 0, "%s stops at its last level" % id)
	await fresh()
	check(player.max_hp() == 139.0 and player.pack_max() == 140.0 and near(player.shovel_damage(), 33.75), "full upgrades add up")
	check(screen_total(progress, "coat") == player.max_hp() - 100.0 and screen_total(progress, "satchel") == player.pack_max() - 100.0 and near(25.0 * (1.0 + screen_total(progress, "blade") / 100.0), player.shovel_damage()), "and the bench says the same")
	await fresh(3, false)
	check(world.things.filter(func(thing): return thing.kind == "relic" and thing.pos.distance_to(world.player.position) < 200.0).size() == 2, "the Keepsake Box offers relics at the start")
	world.kill(world.boss)
	check(progress.keys == ["duke"] and world.earned == world.SEEDS.boss, "beating the Duke gives his key and seeds")
	progress.path = save
	progress.save_file()
	var copy = progress.get_script().new()
	copy.path = progress.path
	copy.load_file()
	check(copy.seeds == progress.seeds and copy.keys == ["duke"] and copy.level("coat") == 3, "progress is saved and read back")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(progress.path))
	progress.path = ""
	progress.bought = {}  # or every later group plays with 139 health
	progress.keys.clear()
	progress.seeds = 0
	progress.runs = 0


# ---------------------------------------------------------------- the tool shed

## An empty cave, he looks to the right, and has these tools with so many steps.
func arm(hand: String, back := "sprayer", steps := 0) -> void:
	await fresh()
	_alone()
	world.progress.tools = {hand: steps, back: steps}
	player.equip(hand, back)
	world.progress.tools = {}
	Bot.push("aim_", Vector2.RIGHT)
	await frames(2)


func swing() -> void:
	Input.action_press("shovel")
	await frames(1)
	Input.action_release("shovel")
	await frames(1)


## What the shed's screen asks for, what a file keeps, and what a bad file does.
func _shed() -> void:
	const BOOK := "user://test_shed_ledger.json"
	var book: String = Ledger.path
	Ledger.open(BOOK)
	var shed: RefCounted = Progress.new()
	shed.path = OLD_FILE
	shed.hardcore_path = OLD_HARD
	var write := func(file: String, what: Dictionary) -> void: FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(what))
	check(Tools.in_place("hand") == ["shovel", "rake", "scythe", "trowel"] and Tools.in_place("back") == ["sprayer", "wheezer"], "six tools in two places")
	for id: String in Tools.TOOLS:
		var tool: Dictionary = Tools.TOOLS[id]
		check([tool.name, tool.text, tool.good, tool.bad, tool.verb].all(func(text): return text != "") and tool.steps.size() >= 2 and tool.steps.all(func(step): return step.seeds > 0 and step.text != ""), id + " says what it is")
		check(tool.steps.all(func(step): return step.get("gives", {}).keys().all(func(what): return tool.has(what))), id + ": its steps change numbers it has")
	write.call(OLD_FILE, {"shelves": 2, "seeds": 100, "runs": 3, "keys": ["duke"], "bought": {"coat": 1}})
	shed.load_file()
	check(Tools.TOOLS.keys().filter(shed.owns) == ["shovel", "sprayer"] and shed.carries("hand") == "shovel" and shed.carries("back") == "sprayer" and shed.steps("shovel") == 0, "an old file has the Shovel and the Sprayer, and nothing else")
	check(shed.can_buy_tool("rake") and shed.lacks("rake").is_empty(), "the Rake is for sale at once")
	check(shed.lacks("scythe") == {"text": "Fool 40 vermin by lying still", "count": 0, "need": 40} and not shed.can_buy_tool("scythe") and shed.tool_price("scythe") == 0, "the Scythe wants a deed first")
	check(shed.lacks("trowel").need == 0 and shed.tool_price("trowel") == 0 and not shed.buy_tool("trowel"), "nobody sells the Trowel")
	check(not shed.carry("rake") and not shed.buy_tool("scythe") and shed.seeds == 100, "nothing is taken along that is not his")
	Ledger.add("fooled", 39)
	check(shed.lacks("scythe").count == 39 and not shed.can_buy_tool("scythe"), "one vermin short")
	Ledger.add("fooled")
	Ledger.add("scooped", 1500)
	check(shed.can_buy_tool("scythe") and shed.can_buy_tool("wheezer") and shed.lacks("wheezer").is_empty(), "both deeds are done")
	check(shed.buy_tool("rake") and shed.seeds == 80 and shed.owns("rake") and shed.steps("rake") == 0, "20 seeds for the Rake")
	check(shed.buy_tool("rake") and shed.buy_tool("rake") and shed.seeds == 35 and shed.steps("rake") == 2, "then 15 and 30 for two steps")
	check(shed.buy_tool("wheezer") and shed.seeds == 5 and not shed.can_buy_tool("rake") and shed.tool_price("rake") == 30, "and then the seeds are gone")
	check(shed.carry("rake") and shed.carry("wheezer"), "he takes them along")
	var again: RefCounted = Progress.new()
	again.path = OLD_FILE
	again.hardcore_path = OLD_HARD
	again.load_file()
	check(again.tools == {"rake": 2, "wheezer": 0} and again.carries("hand") == "rake" and again.carries("back") == "wheezer" and again.seeds == 5 and again.level("coat") == 1, "all of it is in the file: %s" % [again.tools])
	again.choose("hardcore")
	check(again.tools.is_empty() and again.carries("hand") == "shovel" and not again.owns("rake"), "hardcore has a shed of its own")
	again.seeds = 50
	check(again.buy_tool("rake") and again.carry("rake"), "in which he can buy too")
	again.died()
	check(not again.owns("rake") and again.carries("hand") == "shovel", "and which a death empties")
	again.choose("medium")
	check(again.steps("rake") == 2 and again.carries("hand") == "rake", "the other one is as it was")
	for i in 2:
		again.seeds = 1000
		again.buy_tool("rake")
	check(again.steps("rake") == 3 and again.tool_price("rake") == 0 and not again.can_buy_tool("rake"), "after the last step there is nothing left to buy")
	write.call(OLD_FILE, {"shelves": 2, "seeds": 9, "tools": {"rake": 99, "scythe": -4, "wheezer": "two", "chainsaw": 1}, "carried": {"hand": "wheezer", "back": "sprayer", "nose": "rake"}})
	again.load_file()
	check(again.tools == {"rake": 3, "scythe": 0, "wheezer": 0} and again.carries("hand") == "shovel" and again.carries("back") == "sprayer" and again.seeds == 9, "nonsense is left out: %s %s" % [again.tools, again.carried])
	write.call(OLD_FILE, {"shelves": 2, "tools": [1], "carried": "rake"})
	again.load_file()
	check(again.tools.is_empty() and again.carries("hand") == "shovel", "a shed of the wrong shape")
	write.call(OLD_FILE, {"shelves": 2, "carried": {"hand": "scythe"}})
	again.load_file()
	check(again.carries("hand") == "shovel", "what is not his cannot be in his hand")

	await fresh()
	world.progress.tools = {"scythe": 1, "wheezer": 3}
	world.progress.carry("scythe")
	world.progress.carry("wheezer")
	check(player.held.id == "shovel" and player.worn.id == "sprayer", "nothing changes in the middle of a run")
	world.start(7, true)
	player = world.player
	check(player.held.id == "scythe" and player.can("whetstone") and not player.can("harvest_home") and player.worn.id == "wheezer" and player.can("the_cough"), "from the next grave on he has them")
	world.progress.carry("shovel")
	world.descended = 0
	world.start(7, false, player)
	check(world.player.held.id == "scythe", "and keeps them on the way down")
	world.progress.tools = {}
	world.progress.carried = {}
	Ledger.open(book)
	for file: String in [OLD_FILE, OLD_HARD, BOOK]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(file))


## The Rusty Trowel lies in the Back Garden of the first world until it is his.
func _found_trowel() -> void:
	var lying := func() -> Array: return world.things.filter(func(thing): return thing.kind == "tool")
	world.progress.strata = 0
	await fresh(60, false)
	check(lying.call().size() == 1 and world.level.evening.has_point(Level.tile_of(lying.call()[0].pos)) and not world.level.blocked(lying.call()[0].pos, 16.0), "the Trowel lies in the Back Garden, where he can get at it")
	for run_seed in range(61, 81):
		world.start(run_seed)
		check(lying.call().size() == int(world.level.evening.has_area()) and lying.call().all(func(thing): return not world.level.blocked(thing.pos, 16.0)), "seed %d: free ground" % run_seed)
	await fresh(60, false)
	player.position = lying.call()[0].pos
	await frames(3)
	check(world.usable().get("kind", "") != "tool", "it needs no button")
	check(world.progress.owns("trowel") and lying.call().is_empty() and "Trowel" in player.news and player.held.id == "shovel", "it is his, but for this run he keeps what he holds")
	await fresh(60, false)
	check(lying.call().is_empty(), "there is only one")
	world.progress.tools = {}
	world.daily = "2026-12-25"
	world.start(60)
	check(lying.call().is_empty(), "and none in a Daily Grave")
	world.daily = ""
	world.progress.strata = 1
	world.progress.keys.assign(["duke"])
	world.start(60)
	check(lying.call().is_empty(), "nor in the second world")
	world.progress.strata = 0
	world.progress.keys.clear()


## Flat Side and Quick Wrist.
func _shovel_steps() -> void:
	for steps in 3:
		await arm("shovel", "sprayer", steps)
		var front := dummy("grub", Vector2(180, 0))
		var behind := dummy("grub", Vector2(290, 0))
		var from: Vector2 = player.position
		world.shoot(player.position + Vector2(90, 0), Vector2.LEFT, 10.0, front, "needler")
		await swing()
		check(player.shovel_cooldown > 0.3, "%d steps: one swing" % steps)
		Input.action_press("shovel")
		await seconds(0.15)
		check((player.shovel_cooldown > player.shovel_time() - 0.08) == (steps == 2), "Quick Wrist, with %d steps: the next swing is %s" % [steps, "there at once" if steps == 2 else "not there yet"])
		Input.action_release("shovel")
		await seconds(0.6)
		check(near(front.stats.hp - front.hp, 30.0 * player.power(), 0.1) and near(behind.stats.hp - behind.hp, 30.0 * player.power() if steps > 0 else 0.0, 0.1),
			"Flat Side, with %d steps: the thorn hits the first for %.0f and the one behind for %.0f" % [steps, front.stats.hp - front.hp, behind.stats.hp - behind.hp])
		check(world.darts.is_empty() and player.position == from, "and then it is gone")
	await arm("shovel", "sprayer", 2)
	await swing()
	Input.action_press("shovel")
	await seconds(0.2)
	check(player.shovel_cooldown < player.shovel_time() - 0.15, "with nothing to bat a swing takes as long as ever")
	Bot.release_all()
	await arm("shovel", "sprayer", 1)
	var hog := dummy("grub", Vector2(0, 340))
	world.lob(player.position + Vector2(340, 0), player.position, 1.0, null, "gun")
	world.blasts[-1].left = 0.3
	await swing()
	await seconds(1.2)
	check(world.gourds.is_empty() and hog.hp == hog.stats.hp, "a batted shell hops on once, straight ahead, and that is the end of it")


## The Rake: the stroke hurts, drags in and trips; and it lies beside him when he does.
func _rake() -> void:
	await arm("rake")
	check(player.held.reach == 150.0 and player.held.arc == 90.0, "the Rake is long and narrow")
	var far := dummy("turnip", Vector2(150, 0))
	var beside := dummy("turnip", Vector2(60, 90))
	await swing()
	check(near(far.stats.hp - far.hp, player.shovel_damage(), 0.1) and beside.hp == beside.stats.hp, "it hits who is far in front, and nobody beside")
	await seconds(0.45)
	var gap: float = far.position.distance_to(player.position)
	check(gap > 50.0 and gap < 75.0, "and drags them to his feet (%.0f)" % gap)
	await seconds(0.2)
	await swing()
	check(near(far.stats.hp - far.hp, player.shovel_damage() * 2.0, 0.1), "where the next stroke hits them again")
	await seconds(0.5)
	check(absf(far.position.distance_to(player.position) - gap) < 8.0, "whoever is there already stays there")
	for kind: String in ["turnip", "briarling", "puffer", "needler", "private", "heapling"]:
		await arm("rake")
		var foe = world.spawn(kind, player.position + Vector2(140, 0))
		foe.alert = true
		foe.last_known = player.position
		foe.windup_left = 0.3
		await swing()
		check(foe.windup_left <= 0.0 and foe.recover_left > 0.1, "%s stumbles and forgets what it was about to do" % kind)
	await arm("rake")
	var grub := dummy("grub", Vector2(150, 0))
	await swing()
	await seconds(0.5)
	check(grub.position.distance_to(player.position) > 110.0 and grub.position.distance_to(player.position) < 135.0, "a grub comes only a little way (%.0f)" % grub.position.distance_to(player.position))
	for kind: String in ["duke", "widow", "morell", "count"]:
		await arm("rake")
		var boss := dummy(kind, Vector2(150, 0))
		boss.awake = true
		boss.mode = "rest"
		var stood: Vector2 = boss.position
		boss.set_physics_process(false)
		await swing()
		check(boss.hp < boss.stats.hp and boss.push == Vector2.ZERO and boss.position == stood, "%s does not budge, but is hurt" % kind)
	await arm("rake")
	var guard = world.spawn_guard("loot", player.position + Vector2(140, 0), -1)
	guard.recover_left = 1000.0
	await swing()
	check(guard.push == Vector2.ZERO and guard.hp < guard.stats.hp, "nor does a mini-boss")

	# --- it takes him to whoever does not budge
	for kind: String in ["duke", "widow", "morell", "count", "beetle", "sergeant", "guard"]:
		for way: Vector2 in [Vector2.RIGHT, Vector2.ZERO, Vector2.LEFT]:
			await arm("rake")
			var stood: Vector2 = player.position
			var heavy = world.spawn_guard("loot", stood + Vector2(140, 0), -1) if kind == "guard" else dummy(kind, Vector2(140, 0))
			heavy.position = stood + Vector2(130.0 + heavy.stats.radius, 0)
			heavy.set_physics_process(false)
			if heavy.get("awake") != null:
				heavy.awake = true
			Bot.push("", way)
			await swing()
			var hooked: bool = player.hook == heavy
			Bot.push("", Vector2.ZERO)
			await seconds(0.25)
			var left: float = heavy.position.distance_to(player.position) - heavy.stats.radius
			if way == Vector2.RIGHT:
				check(hooked and player.hook == null and left > 50.0 and left < 56.0, "%s: it pulls him there, and no closer (%.0f)" % [kind, left])
			else:
				check(not hooked and left > 120.0, "%s: not if he does not walk there" % kind)
	await arm("rake")
	var wall := dummy("duke", Vector2(110, 0))
	wall.awake = true
	wall.set_physics_process(false)
	Bot.push("", Vector2.RIGHT)
	await swing()
	check(player.hook == null and wall.hp < wall.stats.hp, "nor if he is there already")
	for what: String in ["wire", "pond", "wall", "blow", "dash"]:
		await arm("rake")
		var stood: Vector2 = player.position
		var duke := dummy("duke", Vector2(176, 0))
		duke.awake = true
		duke.set_physics_process(false)
		if what in ["pond", "wall"]:
			var there := Level.tile_of(stood + Vector2(70, 0))
			for y in range(-2, 3):
				world.level._put(there + Vector2i(0, y), Level.POOL if what == "pond" else Level.TREE)
				if what == "pond":
					world.level.ponds[(there.y + y) * world.level.size.x + there.x] = 1.0
		Bot.push("", Vector2.RIGHT)
		await swing()
		if what == "wire":  # one within reach the stroke has just cut
			world.wires.append({"a": stood + Vector2(70, -80), "b": stood + Vector2(70, 80)})
		await frames(2)
		if what == "blow":
			player.hurt(1.0, null)
		if what == "dash":
			Bot.push("", Vector2.UP)
			Input.action_press("dash")
			await frames(2)
			check(player.dash_left > 0.0 and player.hook == null, "he can dash out of it")
		Bot.release_all()
		if what != "wall":  # which nobody hits through
			check(duke.hp < duke.stats.hp, "he has hooked him")
		await seconds(0.3)
		check(player.hook == null and (player.position.x - stood.x < 62.0 or what == "dash") and player.snared_left <= 0.0 and not world.level.blocked(player.position, player.RADIUS), "%s stops it (%.0f)" % [what, player.position.x - stood.x])
	for steps: int in [0, 3]:
		await arm("rake", "sprayer", steps)
		world.add_pile(player.position + Vector2(130, 10), 12.0, "bloom")
		await swing()
		await seconds(0.4)
		if steps == 0:
			check(world.piles.size() == 1 and world.piles[0].pos.distance_to(player.position) < 40.0 and player.pack_total() == 0.0, "mulch comes to his feet")
		else:
			check(world.piles.is_empty() and player.pack.bloom == 12.0, "Tidy: and into the jar")
	player.pack.bloom = 95.0
	await seconds(0.3)
	world.add_pile(player.position + Vector2(130, 10), 12.0, "bloom")
	await swing()
	await seconds(0.4)
	check(player.pack_total() == 100.0 and world.piles.size() == 1 and near(world.piles[0].amount, 7.0, 0.01), "of which nothing is lost when the jar is full")
	await arm("rake", "sprayer", 1)
	check(player.held.reach == 180.0, "Longer Handle: 180")

	# --- beside the corpse
	for steps: int in [0, 2]:
		await arm("rake", "sprayer", steps)
		var early := dummy("turnip", player.facing * 26.0)
		Input.action_press("play_dead")
		await seconds(0.7)
		check(not player.trap.is_empty() and early.hp == early.stats.hp, "the rake lies beside him, and whoever stood there already does not step on it")
		early.position += Vector2(300, 0)
		var steppers := []
		for i in 3:
			var foe := dummy("turnip", Vector2(0, 200))
			await frames(2)
			foe.position = player.trap.pos + Vector2(10, 0)
			foe.recover_left = 0.0
			await frames(2)
			steppers.append(foe.stats.hp - foe.hp)
			if steppers[-1] > 0.0:
				check(foe.dazed and foe.recover_left > 1.3, "it gets the handle in the face, and sits down")
			foe.position += Vector2(0, 300)
		check(steppers.filter(func(harm): return near(harm, 40.0, 0.1)).size() == (1 if steps == 0 else 2) and steppers.count(0.0) == (2 if steps == 0 else 1), "%d steps: 40 for %s" % [steps, steppers])
		player.grace_left = 0.0
		player.hurt(1.0, null)
		await seconds(0.7)
		check(player.looks_dead() and player.trap.left == 0, "a flinch does not set it again")
		Input.action_release("play_dead")
		await seconds(0.5)
		check(player.trap.is_empty(), "he takes it with him when he gets up")
	await arm("rake")
	Input.action_press("play_dead")
	await seconds(0.7)
	Bot.release_all()
	await seconds(0.4)
	check(world.enemies.is_empty(), "nobody came")
	await arm("rake")
	var looker = world.spawn("turnip", player.position + Vector2(170, 60))
	looker.alert = true
	looker.last_known = player.position
	looker.recover_left = 0.6
	Input.action_press("play_dead")
	await seconds(4.0)
	check(looker.stats.hp - looker.hp > 39.0, "a turnip that comes to look finds the rake by itself")
	Bot.release_all()


## The Scythe: wide and slow, useless up close, and best after a death.
func _scythe() -> void:
	await arm("scythe")
	var ring := []
	for offset: Vector2 in [Vector2(150, 0), Vector2(20, 130), Vector2(20, -130), Vector2(-130, 0), Vector2(50, 0)]:
		ring.append(dummy("grub", offset))
	await swing()
	var harms := ring.map(func(foe): return roundi(foe.stats.hp - foe.hp))
	check(harms == [44, 44, 44, 0, 22], "one cut for everybody in front, only the handle for whoever is too close, nobody behind %s" % [harms])
	check(near(player.shovel_cooldown, 0.8, 0.05), "and it is slow")
	world.add_pile(player.position + Vector2(-60, 0), 10.0, "bloom")
	Input.action_press("scoop")
	await seconds(0.4)
	check(not player.scooping and player.pack_total() == 0.0, "no scooping while it swings")
	await seconds(0.8)
	check(player.scooping and player.pack_total() == 10.0, "and afterwards again")
	Bot.release_all()
	await arm("scythe", "sprayer", 1)
	var close := dummy("grub", Vector2(50, 0))
	await swing()
	check(near(close.stats.hp - close.hp, 44.0, 0.1), "Whetstone: the blade begins closer")
	for time: float in [0.7, 1.1]:
		await arm("scythe")
		ring.clear()
		for offset: Vector2 in [Vector2(120, 0), Vector2(-120, 0), Vector2(0, 120)]:
			ring.append(dummy("grub", offset))
			ring[-1].stats.hp = 1000.0
			ring[-1].hp = 1000.0
		await hold("play_dead", time)
		await seconds(0.45)
		await swing()
		harms = ring.map(func(foe): return roundi(foe.stats.hp - foe.hp))
		check(harms == ([88, 88, 88] if time > 1.0 else [44, 0, 44]), "after lying dead for %.1f s: %s" % [time, harms])
		await seconds(0.95)
		await swing()
		harms = ring.map(func(foe): return roundi(foe.stats.hp - foe.hp))
		check(harms[1] == (88 if time > 1.0 else 0), "only the first cut goes round")
	await arm("scythe")
	await hold("play_dead", 1.1)
	await seconds(3.6)
	var late := dummy("grub", Vector2(-120, 0))
	await swing()
	check(late.hp == late.stats.hp, "and only for three seconds")
	for fallen: int in [2, 3]:
		await arm("scythe", "sprayer", 2)
		for i in fallen:
			dummy("wasp", Vector2(110, -40 + i * 40))
		await swing()
		check(world.enemies.is_empty(), "%d wasps are felled" % fallen)
		Input.action_press("shovel")
		await seconds(0.2)
		check((player.shovel_cooldown > 0.65) == (fallen == 3), "Harvest Home: after %d the next cut is %s" % [fallen, "ready" if fallen == 3 else "not"])
		Bot.release_all()


## The Rusty Trowel: quick, short, and it draws blood and mulch, but never more mulch than there was.
func _trowel() -> void:
	await arm("trowel")
	var foe := dummy("pallbearer", Vector2(90, 0))
	foe.dazed = true
	Input.action_press("shovel")
	await seconds(1.0)
	Input.action_release("shovel")
	var stabs: float = (foe.stats.hp - foe.hp - 6.0) / 12.0
	check(stabs > 4.4 and stabs < 5.6, "five stabs a second (%.1f)" % stabs)
	await seconds(3.4)
	var hp: float = foe.hp
	await seconds(0.5)
	check(foe.hp == hp and foe.bleed_left <= 0.0, "the bleeding stops")
	await arm("trowel")
	foe = dummy("grub", Vector2(80, 0))
	await swing()
	await swing()
	hp = foe.hp
	await seconds(1.0)
	check(near(hp - foe.hp, 6.0, 0.3), "6 a second, however often (%.1f)" % (hp - foe.hp))
	check(foe.position.distance_to(player.position) < 90.0, "and it hardly moves")
	for kind: String in ["turnip", "grub", "duke"]:
		for steps: int in [0, 2]:
			await arm("trowel", "sprayer", steps)
			foe = dummy(kind, Vector2(70, 0))
			if kind == "duke":
				foe.awake = true
				foe.set_physics_process(false)
			var whole: float = foe.stats.mulch
			foe.hp = 100000.0
			Input.action_press("shovel")
			await seconds(22.0 if kind == "duke" else 6.0)
			Bot.release_all()
			await frames(2)
			var loose: float = world.piles.reduce(func(sum, pile): return sum + pile.amount, 0.0) + player.pack_total()
			check(loose > 0.0 and loose <= whole and foe.worth > 0.0, "%s, %d steps: %.0f of its %.0f mulch comes off in crumbs, and no more" % [kind, steps, loose, whole])
			check((player.pack_total() > 0.0) == (steps == 2) and world.piles.all(func(pile): return pile.amount < world.Heap.LEAST), "Straight to the Jar only with the step, and no crumb is large enough to get up")
			foe.hp = 1.0
			world.kill(foe)
			loose = world.piles.reduce(func(sum, pile): return sum + pile.amount, 0.0) + player.pack_total()
			if kind != "duke":
				check(near(loose, whole, 0.01), "with what it leaves that is what it was always worth (%.1f)" % loose)
	for steps: int in [0, 1]:
		await arm("trowel", "sprayer", steps)
		foe = dummy("grub", Vector2(80, 0))
		await swing()
		foe.recover_left = 0.0
		foe.windup_left = 0.6
		await seconds(0.3)
		check(near(foe.windup_left, 0.3 if steps == 0 else 0.375, 0.02), "Lockjaw, %d steps: %.2f s of the wind-up left" % [steps, foe.windup_left])
	for id: String in ["rake", "scythe", "trowel"]:  # what every tool can do
		await arm(id)
		world.wires.append({"a": player.position + Vector2(50, -40), "b": player.position + Vector2(50, 40)})
		world.plants.append({"pos": player.position + Vector2(60, 0), "family": "bloom"})
		world.pots.append(player.position + Vector2(55, 5))
		world.shoot(player.position + Vector2(100, 0), Vector2.LEFT, 5.0, null, "loom")
		await swing()
		check(world.wires.is_empty() and world.plants.is_empty() and world.pots.is_empty() and world.darts.all(func(dart): return dart.owner == player), "the %s cuts wires, digs up plants, breaks pots and bats thorns" % id)
		var wall := Level.tile_of(player.position + Vector2(58, 0))
		world.level.set_tile(wall, Level.CRACKED)
		await seconds(1.0)
		await swing()
		check(world.level.tile_at(wall) == Level.FLOOR, "and opens cracks")
		var boss := dummy("duke", Vector2(100, 0))
		boss.awake = true
		boss.set_physics_process(false)
		await seconds(1.0)
		await swing()
		check(boss.hp < boss.stats.hp and not boss.only_shovel, "but what it does is not done by shovel alone")


## Cold Mulch and Fine Rose.
func _sprayer_steps() -> void:
	for steps: int in [0, 1]:
		await arm("shovel", "sprayer", steps)
		player.pack.bloom = 100.0
		var foe = world.spawn("grub", player.position + Vector2(150, 0))
		foe.hp = 1000.0
		foe.alert = true
		Input.action_press("spray")
		await seconds(0.9)
		foe.recover_left = 0.0
		foe.windup_left = 0.6
		await seconds(0.25)
		check((foe.windup_left <= 0.0) == (steps == 1), "Cold Mulch, %d steps: %.2f s of the wind-up left" % [steps, foe.windup_left])
		Bot.release_all()
	await arm("shovel", "sprayer", 2)
	player.pack.bloom = 100.0
	var side := dummy("grub", Vector2.from_angle(deg_to_rad(38.0)) * 140.0)
	Input.action_press("spray")
	await seconds(0.5)
	check(side.hp < side.stats.hp and near(player.spray_reach(), 160.0, 0.01), "Fine Rose: wider and shorter")
	Bot.release_all()


## Old Wheezer: what goes in comes out again.
func _wheezer() -> void:
	await arm("shovel", "wheezer")
	world.add_pile(player.position + Vector2(200, 0), 12.0, "bloom")
	world.add_pile(player.position + Vector2(-60, 0), 12.0, "rotten")
	Input.action_press("spray")
	await seconds(0.7)
	check(player.breathing and player.pack.bloom == 12.0 and player.pack.rotten == 0.0 and player.loads == ["bloom"], "it takes in the mulch in front of him, with an empty jar too")
	var foe := dummy("grub", Vector2(150, 0))
	Input.action_release("spray")
	await seconds(0.4)
	check(near(foe.stats.hp - foe.hp, 42.0, 0.1) and player.loads.is_empty() and player.pack.bloom == 12.0 and not foe.only_shovel, "and spits a clod for 42, which costs no mulch")
	await hold("spray", 0.3)
	await seconds(0.4)
	check(near(foe.stats.hp - foe.hp, 42.0, 0.1), "with nothing in the horn nothing comes out")
	for bounces: int in [0, 3]:
		await arm("shovel", "wheezer")
		world.shoot(player.position + Vector2(200, 0), Vector2.LEFT, 10.0, null, "loom", bounces)
		Input.action_press("spray")
		await seconds(0.4)
		check(world.darts.is_empty() and player.hp == player.max_hp() and player.loads == ["spore" if bounces > 0 else "thorn"], "a %s goes in and does no harm" % player.loads)
		Bot.release_all()
	await arm("shovel", "wheezer")
	world.clouds.append({"pos": player.position + Vector2(100, 0), "radius": 60.0, "left": 2.0, "dps": 20.0, "hurts": "player", "by": "puffer"})
	await hold("spray", 0.5)
	check(world.clouds.is_empty(), "a cloud is breathed away")
	for kind: String in ["wasp", "turnip", "briarling", "private", "heapling", "grub", "beetle"]:
		await arm("shovel", "wheezer")
		foe = dummy(kind, Vector2(110, 0))
		foe.hp = foe.stats.hp * 0.45
		var small: bool = kind not in ["grub", "beetle"]
		await hold("spray", 1.0)
		check(world.enemies.is_empty() == small, "%s half dead %s" % [kind, "goes in" if small else "does not go in"])
		if not small:
			check(near(foe.position.distance_to(player.position), 110.0, 0.5), "and stands where it stood")
	await arm("shovel", "wheezer")
	foe = dummy("turnip", Vector2(200, 0))
	await hold("spray", 1.0)
	var came: float = 200.0 - foe.position.distance_to(player.position)
	check(near(came, 90.0, 4.0) and came < 130.0 and not foe.hp < foe.stats.hp, "a healthy turnip only comes closer (%.0f in a second)" % came)
	await arm("shovel", "wheezer")
	Bot.push("", Vector2.RIGHT)
	Input.action_press("spray")
	var from: Vector2 = player.position
	await seconds(0.5)
	check(near(from.distance_to(player.position), 250.0 * 0.7 * 0.5, 6.0), "he walks slower while it breathes")
	Bot.release_all()
	Input.action_press("play_dead")
	await seconds(0.9)
	check(not player.looks_dead(), "the wheezing gives him away")
	await seconds(0.2)
	check(player.looks_dead(), "for a whole second")
	Bot.release_all()

	# --- its steps
	await arm("shovel", "wheezer", 1)
	check(near(player.spray_reach(), 300.0, 0.01), "Longer Horn: 300")
	await arm("shovel", "wheezer", 2)
	for i in 3:
		world.shoot(player.position + Vector2(200, 0), Vector2.LEFT, 10.0, null, "loom")
		await hold("spray", 0.0)
		Input.action_press("spray")
		await seconds(0.4)
	check(player.loads == ["thorn"] or player.loads.size() == 2, "Second Lung: keeps two %s" % [player.loads])
	foe = dummy("grub", Vector2(100, 0))
	player.loads.assign(["thorn", "bloom"])
	Input.action_release("spray")
	await seconds(0.4)
	check(near(foe.stats.hp - foe.hp, 84.0, 0.1), "and both come out (%.0f)" % (foe.stats.hp - foe.hp))
	for steps: int in [2, 3]:
		for mulch: float in [60.0, 100.0]:
			await arm("shovel", "wheezer", steps)
			player.pack.bloom = mulch
			foe = dummy("turnip", Vector2(0, 100))
			await hold("spray", 0.6)
			await seconds(0.4)
			var blown: bool = foe.position.distance_to(player.position) > 180.0
			check(blown == (steps == 3 and mulch == 100.0) and near(player.pack_total(), mulch - (15.0 if blown else 0.0), 0.1), "The Cough, %d steps and %.0f mulch: %s" % [steps, mulch, "everybody is blown away" if blown else "nothing"])

	# --- two who breathe in at once, and a jar that is always full
	await arm("shovel", "wheezer")
	var count := dummy("count", Vector2(330, 0))
	count.awake = true
	count.alert = true
	count.last_known = player.position
	count.tastes = ["rotten", "bloom", "burrow"]
	count.recover_left = 0.0
	count._full = {"reach": count.stats.reach, "damage": count.stats.damage, "radius": count.stats.radius}
	count._switch("inhale", count.INHALE_TIME)
	world.add_pile(player.position + Vector2(165, 0), 12.0, "bloom")
	foe = dummy("turnip", Vector2(165, 30))
	foe.stats.steady = 0.0
	var mouth: Vector2 = player.position
	Input.action_press("spray")
	await seconds(0.4)
	check(world.piles.is_empty() or world.piles[0].pos.x - mouth.x > 185.0, "between the two of them mulch goes to the Count")
	check(not is_instance_valid(foe) or foe.position.x - mouth.x > 175.0, "and so do vermin")
	Bot.release_all()
	for growths: Array in [[], ["comfy_rot"]]:
		for relics: Array in [[], ["pack"]]:
			await arm("shovel", "wheezer", 3)
			player.mutations.assign(growths)
			player.relics.assign(relics)
			player.pack.bloom = player.pack_max()
			world.add_pile(player.position + Vector2(100, 0), 30.0, "bloom")
			await hold("spray", 1.0)
			var most: float = player.pack_max()
			check(player.pack_total() <= most and near(world.piles.reduce(func(sum, pile): return sum + pile.amount, 0.0), 30.0, 0.01) and player.loads.is_empty(), "%s %s: a full jar takes nothing and loses nothing" % [growths, relics])
			await seconds(0.2)
			check(near(player.pack_total(), most - 15.0, 0.1) and player.bloated == (growths != [] or relics == []), "and one cough makes room (%.0f of %.0f)" % [player.pack_total(), most])


## Something else has its attention: it goes there, sees nobody, and a blow brings it back.
func _lures() -> void:
	await fresh()
	for kind: String in ["turnip", "grub"]:  # one that sees and one that smells
		var there: Vector2 = player.position + Vector2(-90, 0)
		var enemy = world.spawn(kind, player.position + Vector2(60, 90))
		enemy.alert = true
		check(enemy.lure(there, 3.0), "a %s can be lured away" % kind)
		await seconds(2.8)
		check(not enemy.alert and enemy.position.distance_to(there) < 60.0, "it goes there and forgets you: %.0f away" % enemy.position.distance_to(there))
		enemy.hurt(1.0, Vector2.LEFT * 10.0)
		check(enemy.alert and enemy.lured_left == 0.0, "a blow brings it to its senses")
		world.kill(enemy)


## One growth on him at this tier, in an empty cave.
func _wearing(id: String, times: int) -> void:
	await fresh()
	player.mutations.assign([id])
	player.tiers = {id: times} if times > 1 else {}
	player.hp = player.max_hp()


## Somebody who can be hit for a long while.
func _tough(kind: String, offset: Vector2) -> Node2D:
	var enemy := dummy(kind, offset)
	enemy.stats.hp = 5000.0
	enemy.hp = 5000.0
	return enemy


## With a pair at work: growths with their tiers, relics.
func _paired(grown: Dictionary, held: Array, id: String) -> void:
	await fresh()
	player.mutations.assign(grown.keys())
	player.tiers = grown.duplicate()
	player.relics.assign(held)
	player._match_synergies()
	player.hp = player.max_hp()
	check(player.synergies == [id], "%s, and nothing else: %s" % [id, player.synergies])


## From here on every sound that is asked for is written down, though nobody plays it.
func _listen() -> void:
	Sound._wanted.clear()
	Sound._last_time.clear()
	Sound.off = false
	if not process_frame.is_connected(_hush):
		process_frame.connect(_hush)


## Sounds last as long as on a clock, and the checks run many times faster: 28 would soon be going at once, and no more are let in.
func _hush() -> void:
	if is_instance_valid(Sound._hub):
		for voice in Sound._hub.voices.duplicate():
			Sound._hub._end(voice)


func _heard(ids: Array) -> void:
	for id: String in ids:
		check(Sound._last_time.has(id) or Sound._wanted.any(func(wish): return wish.id == id), "%s is heard" % id)
	Sound.off = Sound._is_off()
	Sound._wanted.clear()


func _pairs_13() -> void:
	const Pairs := preload("res://pairs.gd")
	await fresh()
	# --- who joins whom: one of these and one of those, a growth from its second tier
	for id: String in Content.SYNERGIES:
		var needs: Array = Content.SYNERGIES[id].needs.map(func(need): return need if need is Array else [need])
		for i in needs.size():
			for one: String in needs[i]:
				var held: Array = needs.map(func(ways): return ways[0])
				held[i] = one
				check(id in player.pairs({}, held) and Pairs.name_of(one) != one, "%s with %s" % [id, one])
				held.remove_at(i)
				check(id not in player.pairs({}, held), "%s not without %s" % [id, one])
	check("nailed" not in player.pairs({"good_arm": 1}, ["nail"]) and "nailed" in player.pairs({"good_arm": 2}, ["nail"]), "a growth joins in from its second tier")
	await fresh()
	world.progress.bought = {"crust": 1, "fall": 1}
	check("crust" in Pairs.halves(player, []) and "fall" in Pairs.halves(player, []) and player.held.id in Pairs.halves(player, []), "wares and the tool in his hands count")
	world.progress.bought = {}
	check("crust" not in Pairs.halves(player, []), "a ware he has not bought does not")

	# --- By Appointment
	await _paired({"snapdragons": 2}, ["bell"], "appointment")
	var guest := _tough("grub", Vector2(300, 0))
	world.ring_bell(guest.position + Vector2(30, 0))
	await seconds(1.5)
	check(guest.hp < 5000.0 - 2 * 18.0 + 0.5 and guest.hp > 5000.0 - 3 * 18.0, "the flowers bite at the bell, once a second: %s" % guest.hp)
	await _paired({"lullaby": 2}, ["bell"], "appointment")
	guest = _tough("grub", Vector2(300, 0))
	world.ring_bell(guest.position + Vector2(30, 0))
	await seconds(2.3)
	check(guest.sleep_left > 0.0, "and the caps put them to sleep there")

	# --- The Empty Coat
	for paired in [true, false]:
		await _paired({"pumpkin": 2}, ["spare_coat"], "empty_coat")
		if not paired:
			player.synergies.clear()
		var near := _tough("grub", Vector2(80, 0))
		world.leave_coat(player.position)
		await seconds(2.8)
		check(near.hp == 5000.0, "the coat waits")
		await seconds(0.4)
		check(is_equal_approx(near.hp, 5000.0 - 100.0 * player.power()) if paired else near.hp == 5000.0, "then it bursts, only with the pair: %s" % near.hp)

	# --- Carried Along
	await _paired({"paws": 2}, ["wheel"], "carried")
	var small := _tough("turnip", Vector2(70, 0))
	var large := _tough("beetle", Vector2(70, 10))
	world.darts.append({"pos": player.position + Vector2(90, 0), "way": Vector2.LEFT, "damage": 10.0, "left": 2.0, "owner": null, "by": "needler", "bounces": 0})
	player._dash(Vector2.RIGHT)
	await seconds(0.3)
	check(small.thrown and not large.thrown and world.pairs.along.size() == 2 and world.darts.is_empty(), "small vermin and shots come along, large ones do not: %d" % world.pairs.along.size())
	check(small.position.distance_to(player.position) < 70.0 and player.hp == player.max_hp(), "they circle him and do him no harm")
	var aimed := _tough("grub", player.position + Vector2(180, 0) - player.position)
	world.pairs.let_loose(Vector2.RIGHT)
	await seconds(0.8)
	check(aimed.hp < 5000.0 - 70.0 and not small.thrown and small.hp < 5000.0 and world.pairs.along.is_empty(), "then they go where he points: %s, %s" % [aimed.hp, small.hp])
	await _paired({"paws": 2}, ["wheel"], "carried")
	small = _tough("turnip", Vector2(70, 0))
	player._dash(Vector2.RIGHT)
	await seconds(4.6)
	check(not small.thrown and world.pairs.along.is_empty(), "and not for ever")

	# --- Help Wanted
	await _paired({"volunteers": 2}, ["button"], "help_wanted")
	for i in 5:
		world.pots.append(player.position + Vector2(40, 0))
		world.smash_pot(world.pots[-1])
	check(world.allies.size() == 3 and world.allies.all(func(ally): return ally.has("turnip")), "one from each pot, three at most: %d" % world.allies.size())

	# --- The Second Funeral
	for growth: String in ["snapdragons", "mold"]:
		await _paired({growth: 2}, ["dandelion"], "funeral")
		player.mold_used = 2
		var mourner := _tough("grub", Vector2(70, 0))
		player.hurt(9999.0, null, "grub")
		check(player.seed_left > 0.0 and world.allies.size() == 1 and world.allies[0].has("body"), "the body stays up")
		await seconds(1.6)
		check(mourner.hp <= 4950.0, "and fights: %s" % mourner.hp)
		player.resprout()
		check(world.allies.is_empty(), "until he is back in it")

	# --- Convincing
	for paired in [true, false]:
		await _paired({"mold": 2}, ["pallor"], "convincing")
		if not paired:
			player.synergies.clear()
		var witness := _tough("grub", Vector2(120, 0))
		var blind := _tough("mole", Vector2(-120, 0))
		for one in [witness, blind]:
			one.recover_left = 0.0
			one.alert = true
			one.last_known = player.position
			one.stats.damage = 0.0
		player.hurt(9999.0, null, "grub")
		await frames(5)
		check(player.hp > 0.0 and witness.alert != paired and blind.alert != paired, "they believe he is dead, only with the pair")
		await seconds(1.0)
		check(not paired or not witness.alert and not blind.alert, "though he stands there")
		await seconds(2.8)
		check(player.mourned_left == 0.0 and (not paired or witness.alert or blind.alert), "for 3 seconds")

	# --- The Haunting
	for paired in [true, false]:
		await _paired({"unmade_bed": 2}, ["pallor"], "haunting")
		if not paired:
			player.synergies.clear()
		var seer := _tough("turnip", Vector2(110, 0))
		var named := _tough("turnip", Vector2(0, 110))
		named.title = "Somebody"
		seer.recover_left = 0.0
		player.lying = true
		player.still_time = 1.0
		player._get_up()
		var gap := seer.position.distance_to(player.position)
		await seconds(1.0)
		check((seer.position.distance_to(player.position) > gap + 40.0) == paired, "whoever sees it runs, only with the pair: %d, %d" % [gap, seer.position.distance_to(player.position)])
		check(named.lured_left == 0.0, "a mini-boss does not")

	# --- Wrong Side of the Bed
	for paired in [true, false]:
		await _paired({"lullaby": 2}, ["salts"], "wrong_side")
		if not paired:
			player.synergies.clear()
		var one := _tough("grub", Vector2(90, 0))
		var two := _tough("grub", Vector2(130, 50))
		for enemy in [one, two]:
			enemy.recover_left = 0.0
			enemy.doze(9.0)
		player.lying = true
		player.still_time = 1.0
		player._get_up()
		player.position += Vector2(-900, 0) if not world.level.blocked(player.position + Vector2(-900, 0), 30.0) else Vector2.ZERO
		await seconds(4.0)
		check((one.hp < 4990.0 and two.hp < 4990.0) == paired, "they go for each other, only with the pair: %s, %s" % [one.hp, two.hp])
		await seconds(0.4)
		check(world.pairs.brawls.is_empty(), "for 4 seconds")

	# --- The Small Jar
	for growth: String in ["comfy_rot", "boiling", "puncture"]:
		for relic: String in ["pack", "glutton"]:
			await _paired({growth: 2}, [relic], "small_jar")
			var half: float = (player.PACK if growth == "comfy_rot" else player.pack_max()) * 0.5
			player.pack.bloom = half - 2.0
			await frames(2)
			check(not (player.bloated if growth == "comfy_rot" else player.overfull()), "%s, %s: not yet" % [growth, relic])
			player.pack.bloom = half + 1.0
			await frames(2)
			check(player.overfull() and (growth == "comfy_rot" or not player.bloated), "half a jar is overfull, and slows nobody")

	# --- Nailed It
	for paired in [true, false]:
		await _paired({"good_arm": 3}, ["nail"], "nailed")
		if not paired:
			player.synergies.clear()
		var flown := _tough("turnip", Vector2(40, 0))
		var way := Vector2.RIGHT
		for i in 16:  # the nearest wall
			if world.level.blocked(player.position + Vector2.from_angle(TAU * i / 16.0) * 200.0, 14.0):
				way = Vector2.from_angle(TAU * i / 16.0)
		var wall := 40.0
		while not world.level.blocked(player.position + way * wall, 14.0) and wall < 900.0:
			wall += 10.0
		flown.position = player.position + way * (wall - 60.0)
		flown.rush_left = 0.2
		check(world.sprouts.throw(flown, way, 10.0), "off he goes")
		await seconds(0.4)
		check((not flown.thrown and flown.recover_left > 3.0) == paired, "he hangs on the wall, only with the pair: %s" % flown.recover_left)

	# --- the purse: a boss takes 60 a second from all of them together
	await fresh()
	var boss := _tough("grub", Vector2(100, 0))
	boss.title = "Somebody"
	for i in 60:
		world.pairs.pay(boss, 100.0)
		await frames(1)
	check(5000.0 - boss.hp > 80.0 and 5000.0 - boss.hp < 95.0, "a boss takes 60 a second at most, half a second of it at once: %s" % (5000.0 - boss.hp))
	var common := _tough("grub", Vector2(100, 0))
	world.pairs.pay(common, 100.0)
	check(common.hp == 4900.0, "for everybody else there is no limit")


func _growths_13() -> void:
	_listen()
	# --- Boiling Over: only overfull, no mulch, a puddle, every third swing a wave
	for full in [false, true]:
		await _wearing("boiling", 2)
		player.pack.bloom = player.pack_max() if full else 50.0
		await frames(2)
		var far := _tough("grub", Vector2(200, 0))
		var had: float = player.pack_total()
		Bot.push("aim_", Vector2.RIGHT)
		await hold("shovel", 0.05)
		await seconds(0.5)
		check((far.hp < 5000.0) == full, "a gob flies further than the shovel reaches, only from an overfull jar")
		check(player.pack_total() == had and world.clouds.any(func(cloud): return cloud.has("steam")) == full, "it costs nothing and leaves a puddle")
	await _wearing("boiling", 3)
	player.pack.bloom = player.pack_max()
	var row := [_tough("grub", Vector2(180, -60)), _tough("grub", Vector2(180, 60))]
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", player.shovel_time() * 2.0 + 0.1)
	check(row.all(func(enemy): return enemy.hp < 5000.0 - 59.0 * player.power()), "the third swing in a row reaches everybody in front")

	# --- Slow Puncture
	for full in [false, true]:
		await _wearing("puncture", 3)
		player.pack.bloom = player.pack_max() if full else 50.0
		await frames(2)
		var near_by := dummy("turnip", Vector2(60, 0))
		var from: Vector2 = player.position
		var whole: float = player.hp
		player.hurt(20.0, near_by)
		check(near(whole - player.hp, 10.0 if full else 20.0, 0.1), "overfull, half of it is wind")
		await seconds(0.4)
		check((player.position.x < from.x - 60.0) == full and (near_by.position.x > from.x + 100.0) == full, "which blows them one way and him the other")
		check(near(player.pack_total(), player.pack_max() if full else 50.0), "and no mulch is lost")

	# --- Lullaby Caps
	await _wearing("lullaby", 1)
	var watcher := _tough("grub", Vector2(80, 0))
	Input.action_press("play_dead")
	await seconds(3.0)
	check(watcher.sleep_left == 0.0, "not yet")
	await seconds(1.0)
	check(watcher.sleep_left > 0.0, "three seconds beside a corpse, and it sleeps")
	watcher.hurt(10.0, Vector2.ZERO)
	check(watcher.sleep_left == 0.0, "a blow wakes it")
	await _wearing("lullaby", 3)
	var first := _tough("grub", Vector2(100, 0))
	var second := _tough("grub", Vector2(230, 0))
	Input.action_press("play_dead")
	await seconds(3.4)
	check(first.sleep_left > 0.0 and second.sleep_left == 0.0, "two seconds, and only who stands beside him")
	await seconds(1.4)
	check(second.sleep_left > 0.0, "but snoring is catching")

	# --- Snapdragons
	for times in [1, 2]:
		await _wearing("snapdragons", times)
		var bitten := [_tough("grub", Vector2(80, 0)), _tough("grub", Vector2(0, 90)), _tough("grub", Vector2(-300, 0))]
		Input.action_press("play_dead")
		await seconds(0.5)
		check(bitten.map(func(enemy): return roundi((5000.0 - enemy.hp) / player.power())) == ([18, 0, 0] if times == 1 else [18, 18, 0]), "%d heads bite the nearest" % times)
	await _wearing("snapdragons", 3)
	var caught := _tough("turnip", Vector2(80, 0))
	caught.recover_left = 0.0
	Input.action_press("play_dead")
	await seconds(0.2)
	check(caught.recover_left > 0.0, "and do not let go")

	# --- Volunteers
	for times in [1, 2]:
		await _wearing("volunteers", times)
		player.hp = 1.0
		player.pack.bloom = 90.0
		Input.action_press("play_dead")
		await seconds(4.6)
		check(world.allies.size() == (1 if times == 1 else 3), "tier %d: %d are up" % [times, world.allies.size()])
	var foe := _tough("grub", Vector2(150, 0))
	await seconds(2.0)
	check(foe.hp < 5000.0, "and they bite")
	await _wearing("volunteers", 3)
	player.pack.bloom = 30.0
	player.hp = 1.0
	Input.action_press("play_dead")
	await seconds(3.0)
	check(world.allies.size() == 1 and world.allies[0].left == player.VOLUNTEER_TIME, "at the last tier they lie down with him and lose no time")
	Input.action_release("play_dead")
	await seconds(0.5)
	check(world.allies[0].left < player.VOLUNTEER_TIME, "until he gets up")

	# --- Nightshade
	await _wearing("nightshade", 2)
	var far_off := _tough("turnip", Vector2(280, 0))
	check(not far_off._senses(), "from here it would have seen anybody else")
	player.quiet_left = 1.0
	check(far_off._senses(), "and sees him once he has made himself noticed")
	for saw in [false, true]:
		await _wearing("nightshade", 3)
		var struck := _tough("grub", Vector2(70, 0))
		struck.alert = saw
		Bot.push("aim_", Vector2.RIGHT)
		await hold("shovel", 0.02)
		check(near(5000.0 - struck.hp, player.shovel_damage() * (1.0 if saw else 2.0)), "double for whoever has not seen him")
		check(not player.unnoticed(), "it has now")
	await _wearing("nightshade", 3)
	dummy("grub", Vector2(70, 0)).hp = 1.0
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.02)
	check(player.unnoticed(), "nobody is left who noticed")

	# nobody gets stuck at a beetle with it: the shell only opens after a charge, so it has to notice him in the end
	for steps in [1, 3]:
		await _wearing("nightshade", steps)
		var shell := dummy("beetle", Vector2(500, 0))
		shell.title = "Old Ironback"
		shell.recover_left = 0.0
		player.quiet_left = 0.0
		await seconds(1.0)
		var blind: bool = not shell.alert
		for i in 300:
			if shell.alert:
				break
			Bot.push("", player.position.direction_to(shell.position))
			await frames(1)
		Bot.release_all()
		check(blind and shell.alert and shell.hp == shell.stats.hp, "Nightshade %d: a beetle sees nothing from afar, and notices who walks up to it, at %d" % [steps, player.position.distance_to(shell.position)])
		var charged := false
		for i in 200:
			charged = charged or shell.rush_left > 0.0
			await frames(1)
		check(charged, "and then it charges")

	# --- Unmade Bed
	await _wearing("unmade_bed", 1)
	await hold("play_dead", 1.0)
	await seconds(0.5)
	check(world.sprouts.beds.is_empty(), "too short for a bed")
	await hold("play_dead", 2.2)
	await seconds(0.5)
	check(world.sprouts.beds.size() == 1, "two seconds leave one")
	var guest := _tough("turnip", Vector2(20, 0))
	guest.recover_left = 0.0
	await frames(2)
	check(guest.recover_left > 0.8, "whoever steps in is held")
	await seconds(1.2)
	check(guest.recover_left <= 0.0, "for a second, once")
	player.position += Vector2(200, 0)
	await hold("play_dead", 2.2)
	await seconds(0.5)
	check(world.sprouts.beds.size() == 1, "one at a time")
	for lies in [false, true]:
		player.position = world.sprouts.beds[0].pos + (Vector2.ZERO if lies else Vector2(300, 0))
		player.hp = 20.0
		player.pack.bloom = 20.0
		player._compost(20.0)
		check(near(player.hp, 20.0 + 20.0 * player.HEAL_PER_MULCH * (Strength.now.bed_heals if lies else 1.0), 0.01), "mulch heals more in the bed, and only there: %s" % player.hp)
	player.choices.clear()
	player.position = world.sprouts.beds[0].pos
	player.tiers.unmade_bed = 3
	Input.action_press("play_dead")
	await frames(3)
	check(player.looks_dead(), "and at the last tier he is dead in it at once")

	# --- Good Arm
	for times in 4:
		await _wearing("good_arm", times)
		player.mutations.assign(["good_arm"] if times > 0 else [])
		check(near(player.shovel_damage(), player.held.damage * player.power() * [1.0, 1.3, 1.55, 1.8][times], 0.01), "Good Arm %d: the shovel hits %.1f" % [times, player.shovel_damage()])
	for rushes in [false, true]:
		await _wearing("good_arm", 1)
		var thrown := _tough("turnip", Vector2(60, 0))
		thrown.rush_left = 0.2 if rushes else 0.0
		thrown.rush_direction = Vector2.LEFT
		thrown.recover_left = 0.0 if rushes else 9.0
		var bystander := _tough("grub", Vector2(260, 0))
		Bot.push("aim_", Vector2.RIGHT)
		await hold("shovel", 0.02)
		await seconds(1.0)
		check((bystander.hp < 5000.0) == rushes, "a rushing one flies and hits the next")
		check(near(5000.0 - thrown.hp, player.shovel_damage() + (Strength.now.thrown * player.power() if rushes else 0.0)), "and lands hard")
	await _wearing("good_arm", 3)
	var ball := _tough("turnip", Vector2(60, 0))
	ball.rush_left = 0.2
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.02)
	await seconds(1.6)
	check(not ball.thrown and ball.position.distance_to(player.position) < 90.0, "at the last tier it comes back: %.0f" % ball.position.distance_to(player.position))
	await _wearing("good_arm", 3)
	var chief := _tough("turnip", Vector2(60, 0))
	chief.title = "Somebody"
	chief.rush_left = 0.2
	Bot.push("aim_", Vector2.RIGHT)
	await hold("shovel", 0.02)
	check(not chief.thrown and world.sprouts.flights.is_empty(), "nobody throws a mini-boss")

	await _wearing("good_arm", 3)
	player.mutations.append_array(["undertow", "unmade_bed"])
	world.sprouts.make_bed(player.position)
	for i in 3:
		var doomed := _tough("turnip", Vector2(50, 0))
		doomed.rush_left = 0.2
		if i == 0:
			world.sprouts.throw(doomed, Vector2.RIGHT, 1.0)
		elif i == 1:
			world.sprouts._towed.append(doomed)
		await frames(2)
		world.kill(doomed)
		await frames(3)
	world.sprouts.pull_up()
	await frames(3)
	check(world.sprouts.flights.is_empty(), "whoever dies in the air is forgotten")

	# --- Undertow
	for times in [1, 2]:
		await _wearing("undertow", times)
		var small := _tough("turnip", Vector2(40, 70))
		var large := _tough("beetle", Vector2(40, -90))
		for body in [small, large]:
			body.recover_left = 9.0
		Bot.push("", Vector2.RIGHT)
		await hold("dash", 0.02)
		Bot.push("", Vector2.ZERO)
		await seconds(0.8)
		check(small.position.distance_to(player.position) < 75.0, "small ones come along: %.0f" % small.position.distance_to(player.position))
		check((large.position.distance_to(player.position) < 90.0) == (times == 2), "large ones from the second tier on: %.0f" % large.position.distance_to(player.position))
	await _wearing("undertow", 3)
	var heap_of := _tough("turnip", Vector2(40, 70))
	Bot.push("", Vector2.RIGHT)
	await hold("dash", 0.02)
	await seconds(0.25)
	check(heap_of.dazed, "and at the last they lie there")

	# --- Hedgehog's Grudge
	for times in [1, 3]:
		await _wearing("hedgehog", times)
		for i in 10:
			player.grace_left = 0.0
			player.hurt(1.0, null)
		check(player.quills == (5 if times == 1 else 8), "so many grow and no more")
		player.grace_left = 0.0
		var target := _tough("grub", Vector2(200, 0))
		var count: int = player.quills
		Bot.push("", Vector2.LEFT)
		await hold("dash", 0.02)
		Bot.push("", Vector2.ZERO)
		await seconds(0.9)
		check(player.quills == 0 and near(5000.0 - target.hp, count * 20.0 * player.power(), 1.0), "the next dash throws them all")
		check(target.quills == (0 if times == 1 else 8), "and at the last tier they stay in")
		target.position = player.position + Vector2(90, 0)
		Bot.push("", Vector2.LEFT)
		await hold("dash", 0.02)
		await seconds(0.3)
		check(near(5000.0 - target.hp, count * 20.0 * player.power() * (1 if times == 1 else 2), 1.0) and target.quills == 0, "until he dashes past")
	_heard(["gob_lands", "slop_wave", "puncture", "vermin_dozes", "flower_bites", "turnip_up", "bed_holds", "unseen_blow", "arm_throws", "undertow", "quills_out", "quills_back"])


## Safety Bell, Return to Sender, Hearse Wheel, Spare Coat and Starched Front.
func _relics_13() -> void:
	_listen()
	# --- the bell
	await fresh()
	player.relics.assign(["bell"])
	await hold("play_dead", 0.7)
	check(world.bell.is_empty(), "Safety Bell: nothing rings before he has dashed")
	await seconds(0.4)  # until he is up again
	var from: Vector2 = player.position
	await _dash_right()
	var sees = dummy("turnip", Vector2(300, 0))
	var smells = dummy("grub", Vector2(0, 300))
	var beyond = dummy("turnip", Vector2(560, 0))
	var there = world.spawn("grub", from + Vector2(-450, 0))  # near the bell, but not near him
	there.recover_left = 1000.0
	sees.alert = true
	Input.action_press("play_dead")
	await seconds(0.7)
	check(world.bell.get("pos", Vector2.INF).distance_to(from) < 5.0 and player.position.distance_to(from) > 100.0, "it rings where the last dash began")
	check([sees, smells, there].all(func(enemy): return enemy.lured_left > 2.5 and enemy.target == world.bell.pos and not enemy.alert) and beyond.lured_left == 0.0, "whoever is near him or the bell goes there, blind or not, and nobody else")
	check("%d s" % world.LURED in Content.RELICS.bell.text and "%d s" % world.LURED in Content.RELICS.spare_coat.text, "and the cards say for how long")
	world.bell = {}
	player.hurt(1.0, null)
	await seconds(0.7)
	check(player.looks_dead() and world.bell.is_empty(), "once each time he lies down, even if he flinches")
	Input.action_release("play_dead")
	await seconds(0.5)
	await hold("play_dead", 0.7)
	check(not world.bell.is_empty(), "and again the next time")

	# --- the post
	await fresh()
	player.relics.assign(["letters"])
	var gun = dummy("mortar", Vector2(300, 0))
	world.shoot(player.position + Vector2(90, 0), Vector2.LEFT, 10.0, gun, gun.kind)
	check(world.swing_at(Vector2.RIGHT, 110.0, 2.8) == 1 and world.darts.size() == 3, "Return to Sender: one thorn is batted, three fly")
	check(world.darts.all(func(dart): return dart.owner == player and dart.damage == 10.0) and near(absf(world.darts[1].way.angle_to(world.darts[2].way)), 0.44, 0.01), "side by side, and each as hard")
	check(world.swing_at(Vector2.RIGHT, 110.0, 2.8) == 0 and world.darts.size() == 3, "no copy is copied")
	world.darts.clear()
	var beside = dummy("grub", Vector2(300, world.POST_APART))
	world.lob(gun.position, player.position, 20.0, gun, gun.kind)
	world.blasts[-1].left = 0.3
	check(world.swing_at(Vector2.RIGHT, 110.0, 2.8) == 1 and world.gourds.size() == 3 and world.swing_at(Vector2.RIGHT, 110.0, 2.8) == 0, "a shell comes back as three too")
	await seconds(0.6)
	check(near(gun.hp, gun.stats.hp - world.GOURD_DAMAGE) and near(beside.hp, beside.stats.hp - world.GOURD_DAMAGE) and world.gourds.is_empty(), "one on whoever fired it, the others beside, and that is all")

	# --- the wheel
	for mulch: Array in [[4.0, 0.0, false], [5.0, 0.0, true], [5.0, 97.0, false], [20.0, 60.0, true], [60.0, 60.0, true], [20.0, 100.0, false]]:  # in the pile, in the jar, whether he may dash again
		await fresh()
		player.relics.assign(["wheel"])
		player.pack.bloom = mulch[1]
		world.add_pile(player.position + Vector2(90, 0), mulch[0], "rotten")
		await _dash_right()
		check(near(player.pack.rotten, clampf(99.0 - mulch[1], 0.0, mulch[0]), 0.01) and (not player.bloated or mulch[1] == 100.0) and (player.dash_cooldown == 0.0) == mulch[2],
			"Hearse Wheel: %.0f mulch and %.0f in the jar: %.0f go in, and the dash %s" % [mulch[0], mulch[1], player.pack.rotten, "is ready" if mulch[2] else "is not"])
	check("%d or more" % player.ROLL_LEAST in Content.RELICS.wheel.text, "and the card says how much it takes")
	await fresh()
	player.relics.assign(["wheel"])
	for i in 2:
		world.add_pile(player.position + Vector2(50 + 90 * i, 0), 10.0, "rotten")
	Bot.push("", Vector2.RIGHT)
	Input.action_press("dash")
	while player.dash_cooldown > 0.0 or player.pack.rotten == 0.0:
		await frames(1)
	player.dash_cooldown = 0.8
	await seconds(0.2)
	Bot.release_all()
	check(near(player.pack.rotten, 20.0, 0.01) and player.dash_cooldown > 0.5, "no dash readies the next one twice, so nobody dashes without end")

	# --- the coat
	await fresh()
	player.relics.assign(["spare_coat"])
	sees = dummy("turnip", Vector2(200, 0))
	smells = dummy("grub", Vector2(-200, 0))
	beyond = dummy("turnip", Vector2(440, 100))
	var hidden = dummy("turnip", Vector2(0, -200))
	world.level.set_tile(Level.tile_of(player.position + Vector2(0, -100)), Level.WALL)
	var guard = world.spawn_guard("ambush", player.position + Vector2(0, 250), -1)
	guard.recover_left = 1000.0
	await hold("play_dead", 0.3)
	check(world.coats.is_empty(), "Spare Coat: too short, and nothing stays lying")
	await seconds(0.5)
	from = player.position
	await hold("play_dead", 0.7)
	check(world.coats.size() == 1 and world.coats[0].pos == from, "he gets up and his coat does not")
	check([sees, guard].all(func(enemy): return enemy.lured_left > 2.5 and enemy.target == from) and [smells, beyond, hidden].all(func(enemy): return enemy.lured_left == 0.0), "whoever can see it stares at it, a mini-boss too; not the blind, the far or who is behind a wall")
	await seconds(0.5)
	await hold("play_dead", 0.7)
	check(world.coats.size() == 1, "he has only the one")
	await seconds(3.1)
	check(world.coats.is_empty() and sees.lured_left == 0.0, "after 3 s nobody is fooled any more")

	# --- the front
	for relics: Array in [[], ["front"], ["front", "letters"]]:
		await fresh()
		player.relics.assign(relics)
		gun = dummy("mortar", Vector2(300, 80))
		world.shoot(player.position + Vector2(130, 0), Vector2.LEFT, 10.0, gun, gun.kind)
		world.lob(gun.position, player.position + Vector2(100, 20), 20.0, gun, gun.kind)
		world.blasts[-1].left = 0.35
		await _dash_right()
		var sent: int = 0 if relics.is_empty() else relics.size() * 2 - 1
		check(player.hp == 100.0 and world.darts.size() == sent and world.gourds.size() == sent, "Starched Front, with %s: %d thorns and %d shells fly back" % [relics, world.darts.size(), world.gourds.size()])
		if relics == ["front"]:
			await seconds(0.7)
			check(near(gun.hp, gun.stats.hp - 10.0 * world.BATTED - world.GOURD_DAMAGE) and not gun.only_shovel, "at whoever sent them, as hard as batted ones, but the Shovel had no part in it")
	await fresh()
	player.relics.assign(["front"])
	world.shoot(player.position + Vector2(130, 0), Vector2.LEFT, 10.0, null, "loom")
	await _dash_right()
	check(world.darts.size() == 1 and world.darts[0].way == Vector2.RIGHT, "what nobody in particular sent goes back the way it came")
	_heard(["safety_bell", "return_to_sender", "wheel_rolls", "coat_lies", "front_turns"])


## One dash to the right on the map, and the rest of the time he stands.
func _dash_right() -> void:
	Bot.push("", Vector2.RIGHT)
	Input.action_press("dash")
	await frames(1)
	Bot.release_all()
	await seconds(0.25)


## One of the three on offer is the next tier of something he has, as long as anything can still grow.
func _offers_13() -> void:
	var due := func(id: String) -> bool: return player.grew(id) and player.tier(id) < player.TIERS and (id != "mold" or player.mold_used < player.tier(id) + 1)
	var family := func(id: String) -> String: return Content.MUTATIONS[id].family
	picks = false
	await fresh()
	var all: Array = Content.MUTATIONS.keys()
	var seen := {"without": 0, "with": 0, "twice": 0, "wrong": 0, "others": 0}
	for i in 300:
		player.mutations.clear()
		player.tiers.clear()
		player.mold_used = i % 4
		for j in i % 6:  # nothing at all, then up to five
			var id: String = all[(i * 7 + j * 5) % all.size()]
			if id not in player.mutations:
				player.mutations.append(id)
				player.tiers[id] = 1 + (i / 3 + j) % 3
		player.composted = {"rotten": float(i % 5), "bloom": float(i % 7), "burrow": float(i % 3) + 0.5}
		player._sprout()
		var can: Array = all.filter(due)
		if not can.is_empty():
			seen.with += 1
			var first: String = player._tastes.filter(func(taste): return can.any(func(id): return family.call(id) == taste))[0]
			seen.without += int(not player.choices.any(due))
			seen.wrong += int(family.call(player.choices[0]) != first or player.choices[0] not in can)
		seen.twice += int(player.choices.size() != 3 or player.choices.any(func(id): return player.choices.count(id) > 1 or player.tier(id) == player.TIERS or id == "mold" and player.mold_used >= player.next_tier("mold")))
		seen.others += int(player.choices.filter(func(id): return family.call(id) == player._tastes[0]).size() < 2)
		player.choices.clear()
	check(seen.with > 150 and seen.without == 0, "%d offers with something to grow, %d of them without a next tier" % [seen.with, seen.without])
	check(seen.wrong == 0, "it is from the family he composted most of that has one: %d are not" % seen.wrong)
	check(seen.twice == 0, "always three, none twice, none grown out and no mold that is used up: %d wrong" % seen.twice)
	check(seen.others == 0, "still two from what he composted most of: %d wrong" % seen.others)

	await fresh()
	player._sprout()
	check(player.choices.size() == 3 and not player.choices.any(player.grew), "nothing to grow on at first")
	player.choices.clear()
	for id: String in ["claw", "mold", "roots"]:
		player.mutations.append(id)
		player.tiers[id] = player.TIERS
	player.tiers.mold = 1
	player.mold_used = 2
	for i in 20:
		player._sprout()
		check(not player.choices.any(player.grew), "and none when all of it is grown out or used up")
		player.choices.clear()

	# --- every growth gets its turn before one comes again
	await fresh()
	var met := []
	for i in 12:  # 36 cards for 22 growths
		player.composted = {"rotten": float(i % 3 == 0), "bloom": float(i % 3 == 1), "burrow": float(i % 3 == 2)}
		player._sprout()
		met.append_array(player.choices)
		player.choices.clear()
	check(all.all(func(id): return id in met), "after 12 offers every growth has been on one: missing %s" % [all.filter(func(id): return id not in met)])
	for name_of: String in ["rotten", "bloom", "burrow"]:
		var times: Array = all.filter(func(id): return family.call(id) == name_of).map(func(id): return met.count(id))
		check(times.max() - times.min() <= 1, "%s: none has come twice more than another: %s" % [name_of, times])
	await fresh()
	check(player._shown.is_empty(), "a new grave begins afresh")

	# --- the same for whoever digs the same
	var offers := []
	for i in 2:
		await fresh()
		world.daily = "2026-12-24"
		for j in i * 7:
			world.rng.randi()
		player.mutations.assign(["claw", "roots", "mold"])
		player.composted = {"rotten": 9.0, "bloom": 5.0, "burrow": 1.0}
		player.refusals = 1
		player._sprout()
		offers.append(player.choices.duplicate())
		player.refuse()
		offers.append(player.choices.duplicate())
		player.choices.clear()
		world.daily = ""
	check(offers[0] == offers[2] and offers[1] == offers[3], "the same dice, the same three, sent back or not: %s" % [offers])

	# --- Fussy Appetite sends that card back too
	await fresh()
	player.mutations.assign(["claw", "roots"])
	player.composted = {"rotten": 0.0, "bloom": 9.0, "burrow": 5.0}
	player.refusals = 2
	player._sprout()
	var back: Array = player.choices.duplicate()
	var other: String = {"claw": "roots", "roots": "claw"}[back[0]]
	check(player.refuse() and player.choices.size() == 3 and not player.choices.any(func(id): return id in back), "sent back is sent back, the next tier too")
	check(other in player.choices or other in back, "and the next tier of something else takes its place")
	check(player.refuse() and player.choices.size() == 3 and not player.choices.any(player.grew), "until there is none left he has not refused")
	player.grow("")
	picks = true


## Mulch left, compost tea right. Only lying dead turns one into the other, and only tea is sprayed.
func _two_tanks() -> void:
	const Settings := preload("res://ui/settings.gd")
	const Daily := preload("res://daily.gd")
	var progress = world.progress
	progress.bought = {}
	picks = false
	await fresh()
	check(player.tea == 2.0 and player.tea_max() == 4.0, "a grave begins with half a tank: %s of %s s" % [player.tea, player.tea_max()])

	# --- Spraying takes tea, a second of it a second, and leaves the jar alone
	await arm("shovel")
	player.pack.bloom = 60.0
	await hold("spray", 1.0)
	check(near(player.tea, 1.0, 0.04) and player.pack.bloom == 60.0, "a second of spray takes a second of tea and no mulch (%.2f s, %.1f)" % [player.tea, player.pack.bloom])
	player.pack.bloom = 0.0
	await hold("spray", 0.5)
	check(near(player.tea, 0.5, 0.04), "with an empty jar he sprays as well")
	player.pack.bloom = 60.0
	Input.action_press("spray")
	await seconds(0.8)
	check(player.tea == 0.0 and not player.spraying and player.pack.bloom == 60.0, "the tank runs dry, and then nothing comes, whatever is in the jar")
	Input.action_release("spray")

	# --- Lying dead: health, growth and tea from the same mulch, at the speed there always was
	for full in [false, true]:
		await arm("shovel")
		player.tea = 0.0
		player.hp = player.max_hp() if full else 10.0
		player.pack = {"rotten": 20.0, "bloom": 10.0, "burrow": 10.0}
		await hold("play_dead", 0.4)
		check(player.tea == 0.0 and not player.brewing, "before he looks dead nothing brews")
		Input.action_press("play_dead")
		await seconds(1.5)
		check(player.brewing and near(player.pack_total(), 16.0, 0.9) and near(player.tea, 0.384, 0.02), "a second of it: 24 mulch are gone, %.3f s of tea are there" % player.tea)
		await seconds(1.5)
		check(near(player.tea, 0.64, 0.001) and player.pack_total() < 0.001 and not player.brewing, "40 mulch give 0.64 s, health full or not: %.3f" % player.tea)
		check(near(player.composted.rotten, 20.0, 0.01) and near(player.composted.burrow, 10.0, 0.01) and near(player.hp, player.max_hp() if full else 30.0, 0.01), "and health and growth as before")
		await seconds(1.0)
		check(near(player.tea, 0.64, 0.001), "nothing comes out of an empty jar, however long he lies")
		Bot.release_all()
		await seconds(0.5)
	player.pack.bloom = 30.0
	player.spend(25.0)
	await seconds(0.3)
	check(near(player.pack.bloom, 5.0, 0.01) and near(player.tea, 0.64, 0.001), "mulch that goes elsewhere makes no tea")

	# --- A full tank: what does not fit runs off
	await arm("shovel")
	player.tea = 3.9
	player.hp = 10.0
	player.pack.bloom = 40.0
	await hold("play_dead", 3.0)
	check(player.tea == 4.0 and near(player.hp, 30.0, 0.01) and player.pack_total() < 0.001 and not player.brewing, "a full tank stays full; health goes on")

	# --- He cannot spray while he lies, rises or flies as a seed
	for press in [false, true]:
		await arm("shovel")
		Settings.now.spray = "press" if press else "hold"
		player.pack.bloom = 40.0
		var had: float = player.tea
		Input.action_press("play_dead")
		await seconds(0.7)
		had = player.tea
		Input.action_press("spray")
		await seconds(0.5)
		check(player.lying and not player.spraying and player.tea > had, "the spray does nothing while he lies (press once: %s)" % press)
		Bot.release_all()
		await seconds(0.6)
	Settings.now.spray = "press"
	await arm("shovel")
	player.pack.bloom = 40.0
	player.tea = 0.5
	Input.action_press("spray")
	await frames(2)
	Input.action_release("spray")
	await seconds(0.3)
	check(player.spraying, "pressed once, it goes on")
	await seconds(0.5)
	check(player.tea == 0.0 and not player.spraying, "until the tank is dry")
	player.tea = 1.0
	await seconds(0.2)
	check(not player.spraying and near(player.tea, 1.0, 0.001), "and does not start again by itself when there is tea again")
	Settings.now.play_dead = "press"
	await arm("shovel")
	player.pack.bloom = 40.0
	player.tea = 0.0
	Input.action_press("play_dead")
	await frames(2)
	Bot.release_all()
	await seconds(0.2)
	Input.action_press("spray")
	await frames(2)
	Bot.release_all()
	await seconds(0.2)
	check(player.lying, "a tap on the spray with a dry tank does not get him up")
	Settings.now.play_dead = "hold"
	Settings.now.spray = "hold"
	player.let_go()
	await arm("shovel")
	player.pack.bloom = 40.0
	player.seed_left = 5.0
	await hold("spray", 0.5)
	check(player.tea == 2.0, "a seed on the wind sprays nothing")
	player.seed_left = 0.0

	# --- The two wares
	for level in 6:
		progress.bought = {"brew": level}
		await arm("shovel")
		player.tea = 0.0
		player.pack.bloom = 40.0
		await hold("play_dead", 3.0)
		var wanted: float = [0.64, 0.832, 1.024, 1.216, 1.408, 1.6][level]
		check(near(player.tea, wanted, 0.001), "the Stronger Brew, level %d: %.2f s out of 40 mulch" % [level, player.tea])
	for level in 3:
		progress.bought = {"tank": level}
		await fresh()
		check(player.tea_max() == 4.0 + level and player.tea == 2.0 + level / 2.0 and near(player.tea_from(100.0), 1.6, 0.001), "the Bigger Tank, level %d, half full, and mulch gives what it gave" % level)
	progress.bought = {}

	# --- Growths and relics
	for times in [1, 2, 3]:
		await arm("shovel")
		player.mutations.assign(["sap"])
		if times > 1:
			player.tiers = {"sap": times}
		await hold("spray", 1.0)
		check(near(2.0 - player.tea, [0.7, 0.5, 0.35][times - 1], 0.03), "Pressurised Sap, tier %d: a second takes %.2f s of tea" % [times, 2.0 - player.tea])
	await arm("shovel")
	player.relics.assign(["pack"])
	player.tea = 0.0
	player.pack.bloom = 140.0
	await hold("play_dead", 0.55)
	check(player.tea > 0.64 and player.tea < 0.75, "Deep Pockets: what turns at once makes tea at once (%.2f)" % player.tea)
	await arm("shovel")
	player.relics.assign(["glutton"])
	player.tea = 0.0
	player.pack.bloom = 40.0
	await hold("play_dead", 3.0)
	check(near(player.tea, 0.32, 0.001), "the Glutton's Spoon: half the tea")
	await arm("shovel")
	player.mutations.assign(["roots"])
	progress.bought = {"gut": 3}
	player.tea = 0.0
	player.pack.bloom = 40.0
	await hold("play_dead", 3.0)
	check(near(player.tea, 0.64, 0.001), "Compost Gut and Deep Roots help health and not the tea")
	progress.bought = {}

	# --- Old Wheezer has no use for it
	await arm("shovel", "wheezer")
	player.tea = 0.0
	player.pack.bloom = 40.0
	await hold("play_dead", 3.5)
	check(player.tea == 0.0 and not player.brewing and player.pack_total() < 0.001, "Old Wheezer brews nothing")
	progress.tools = {"wheezer": 0}
	progress.carried = {"back": "wheezer"}
	await fresh()
	check(player.worn.id == "wheezer" and player.tea == 0.0, "nor has he any to begin with")
	progress.tools = {}
	progress.carried = {}

	# --- Down a world both tanks come along; a new grave begins at half
	await fresh()
	player.pack.bloom = 33.0
	player.tea = 3.3
	world.start(8, true, player)
	check(world.player == player and near(player.tea, 3.3, 0.001) and near(player.pack.bloom, 33.0, 0.001) and not player.brewing and not player.spraying, "both tanks come along to the next world")
	await fresh()
	check(player.tea == 2.0, "a new grave: half a tank again")
	var other: Node2D = null
	var kept: Dictionary = Ledger.daily
	Ledger.daily = {}
	other = Daily.dig()
	root.add_child(other)
	await frames(2)
	check(other.player.tea == 2.0 and other.player.tea_max() == 4.0 and near(other.player.tea_from(100.0), 1.6, 0.001), "a Daily Grave: the same tank for everybody, whatever is on your bench")
	other.queue_free()
	Ledger.daily = kept
	await frames(2)
	picks = true


func _wares_13() -> void:
	const Keys := preload("res://keys.gd")
	var bench := preload("res://ui/bench.gd")
	var progress = world.progress
	var wares := {"crust": [[20, 30, 40], ["0", "15", "25", "35"]], "flask": [[20, 30, 40], ["no jar", "1 jar", "2 jars", "3 jars"]], "fall": [[35], ["not yet", "learned"]], "fussy": [[15, 35], ["never", "once", "twice"]],
		"brew": [[10, 15, 20, 25, 30], ["1.6 s", "2.1 s", "2.6 s", "3 s", "3.5 s", "4 s"]], "tank": [[15, 25], ["4 s", "5 s", "6 s"]]}
	check(progress.UPGRADES.keys().slice(8) == wares.keys() and wares.keys().all(func(id): return progress.UPGRADES[id].prices == wares[id][0] and range(progress.UPGRADES[id].levels + 1).map(func(level): return bench.total(id, level)) == wares[id][1]), "six more wares, what they cost, and what the bench says they add up to")
	progress.bought = {"coat": 3, "blade": 3, "gut": 3, "satchel": 2, "urea": 10, "boots": 2, "map": 1, "keepsake": 1}
	progress.seeds = 34
	check(world.get_node("HudLayer/Hud")._hook().begins_with("Your 34 seeds would buy any of 5"), "the obituary knows them")
	progress.bought.merge({"crust": 3, "flask": 3, "fussy": 2, "brew": 5, "tank": 2})
	check(world.get_node("HudLayer/Hud")._hook() == "One more seed buys the Stage Fall at the potting bench.", "by a name that fits: " + world.get_node("HudLayer/Hud")._hook())
	progress.seeds = 0

	# --- Crust
	for level in 4:
		progress.bought = {"crust": level}
		await fresh()
		_alone()
		player.pack.rotten = 100.0
		player.hp = player.max_hp() - 6.0  # 12 mulch heal that, the rest is for the crust: 24 a second, and four make one
		var most: float = [0.0, 15.0, 25.0, 35.0][level]
		Input.action_press("play_dead")
		for i in 180:
			if player.hp == player.max_hp():
				break
			await frames(1)
		await seconds(0.5)
		check(near(player.crust, minf(3.0, most), 0.5), "crust %d: half a second at full health, 12 mulch, sets into 3 (%.1f)" % [level, player.crust])
		player.pack.rotten = 100.0
		await seconds(4.0)
		player.pack.rotten = 100.0
		await seconds(2.5)
		check(is_equal_approx(player.crust, most) and player.crust_max() == most, "crust %d: up to %.0f" % [level, most])
		Input.action_release("play_dead")
		await seconds(0.5)
		player.pack.rotten = 0.0
		var full: float = player.hp
		player.sicken(5.0)
		check(near(full - player.hp, 5.0, 0.01) and is_equal_approx(player.crust, most), "crust %d: slow damage goes past it" % level)
		player.hurt(80.0, null)
		check(near(full - player.hp, 85.0 - 2.0 * most, 0.01) and player.crust == 0.0, "crust %d: it keeps %.0f of a big blow from him, and is gone" % [level, 2.0 * most])
	for gut in 4:  # nothing that makes mulch heal better makes more crust of it, and what he needs himself comes first
		progress.bought = {"crust": 3, "gut": gut}
		for missing: float in [0.0, 5.0]:
			await fresh()
			_alone()
			player.pack.rotten = 60.0
			player.hp = player.max_hp() - missing
			player._compost(20.0)
			var awaited := (20.0 - missing / (0.5 * (1.0 + 0.2 * gut))) * 0.25
			check(near(player.crust, awaited, 0.01) and player.hp == player.max_hp(), "Compost Gut %d, %d health missing: 20 mulch make %.2f crust (%.2f)" % [gut, missing, awaited, player.crust])
	for blow: Array in [[25.0, 10.0, 20.0, 0.0], [25.0, 5.0, 23.0, 0.0], [25.0, 1.0, 25.0, 0.0], [25.0, 50.0, 0.0, 0.0], [2.0, 5.0, 0.0, 0.0], [2.0, 10.0, 0.0, 6.0], [0.0, 10.0, 0.0, 10.0]]:  # crust before, the blow, crust after, health lost
		player.hp = player.max_hp()
		player.crust = blow[0]
		player.grace_left = 0.0
		player.hurt(blow[1], null)
		check(is_equal_approx(player.crust, blow[2]) and near(player.max_hp() - player.hp, blow[3], 0.01), "a blow of %d on a crust of %d leaves %d of it and costs %d health (%.1f, %.1f)" % [blow[1], blow[0], blow[2], blow[3], player.crust, player.max_hp() - player.hp])

	# --- Hip Flask
	for level in 3:
		progress.bought = {"flask": level + 1}
		await fresh()
		check(player.flask == 0 and player.flask_max() == level + 1, "flask %d: empty in a new grave" % (level + 1))
		for i in level + 2:
			world.things.append({"kind": "jar", "pos": player.position})
		await frames(8)
		check(player.flask == level + 1 and world.things.size() == 1, "flask %d: takes so many and leaves the next one lying" % (level + 1))
	player.hp = player.max_hp() - 34.0
	await frames(3)
	check(player.hp == player.max_hp() and world.things.is_empty() and player.flask == 3, "with no room in it a jar is drunk as ever")
	await hold("drink", 0.05)
	check(player.flask == 3 and not player.drink(), "whoever is whole drinks nothing")
	player.hp = 50.0
	await hold("drink", 0.2)
	check(player.flask == 2 and player.hp == 85.0, "one press, one jar, 35 health")
	world.things.append({"kind": "jar", "pos": player.position})
	player.hp = 65.0  # 35 are missing
	await frames(3)
	check(player.flask == 2 and player.hp == 100.0, "who needs all of a jar drinks it at once")
	player.hp = 66.0
	world.things.append({"kind": "jar", "pos": player.position})
	await frames(3)
	check(player.flask == 3 and player.hp == 66.0, "who needs less keeps it")
	paused = true  # B closes the pause screen, and that is all it does
	await process_frame
	Input.action_press("drink")
	paused = false
	await frames(3)
	Input.action_release("drink")
	check(player.flask == 3, "the button that closed a menu does not drink")
	world.start(8, false, player)
	check(player.flask == 3, "full jars go down with him")
	progress.bought = {}
	await fresh()
	world.things.append({"kind": "jar", "pos": player.position})
	player.hp = 90.0
	await frames(3)
	check(player.hp == 100.0 and not player.drink(), "without a flask everything is as it was")

	# --- its button, and settings from before there was one
	Keys.apply()
	var old := Keys.DEFAULTS.duplicate(true)
	for side in old:
		old[side].erase("drink")
	old["keys"].scoop = "G"
	Keys.take(old)
	check(Keys.chosen["keys"].drink == "C" and Keys.chosen.pad.drink == "pad 1" and Keys.chosen["keys"].scoop == "G", "old settings are kept and get the new button")
	old["keys"].scoop = "C"
	old.pad.dash = "pad 1"
	Keys.take(old)
	check(Keys.chosen["keys"].scoop == "C" and Keys.chosen["keys"].drink == "E" and Keys.chosen.pad.dash == "pad 1" and Keys.chosen.pad.drink == "pad 0", "also where that button has another job already: %s, %s" % [Keys.chosen["keys"].drink, Keys.chosen.pad.drink])
	Keys.take(null)
	check(Keys.chosen == Keys.DEFAULTS, "and back")

	# --- The Stage Fall
	for bought in [0, 1]:
		progress.bought = {"fall": bought}
		for wait: float in [0.1, 0.4]:  # before the blow
			await fresh()
			_alone()
			var played := Ledger.count("played_dead")
			Input.action_press("play_dead")
			await seconds(wait)
			player.hurt(20.0, null)
			var worked: bool = bought == 1 and wait < 0.25
			check(near(player.hp, 90.0 if worked else 80.0, 0.01) and player.looks_dead() == worked and (player.staged > 0.5) == worked, "fall %d, %.1f s before the blow: %s" % [bought, wait, "half of it, and dead at once" if worked else "all of it"])
			await seconds(0.2)
			check(player.looks_dead() == worked and Ledger.count("played_dead") == played + int(worked), "and so he stays")
			player.grace_left = 0.0
			player.hurt(20.0, null)
			check(near(player.hp, 70.0 if worked else 60.0, 0.01) and not player.looks_dead(), "the next blow counts in full, for the button was never let go")
			Input.action_release("play_dead")
	await seconds(1.0)
	check(player.staged == 0.0, "it is over soon")
	Settings.now.play_dead = "press"  # there the second press gets him up, and is no fall
	await fresh()
	await hold("play_dead", 0.05)
	await seconds(1.0)
	await hold("play_dead", 0.05)
	player.hurt(20.0, null)
	check(player.hp == 80.0 and player.staged == 0.0, "getting up is no Stage Fall")
	Settings.now.play_dead = "hold"

	# --- Fussy Appetite
	picks = false
	for level in 3:
		progress.bought = {"fussy": level}
		await fresh()
		check(player.refusals == level and not player.refuse() and player.refusals == level, "fussy %d: so often a grave, and not without an offer" % level)
		player.composted.bloom = 10.0
		player._sprout()
		var seen: Array = player.choices.duplicate()
		for i in level:
			check(player.refuse() and player.refusals == level - i - 1 and player.choices.size() == 3 and player.choices.all(func(id): return id not in seen), "fussy %d: three others" % level)
			check(player.choices.filter(func(id): return Content.MUTATIONS[id].family == "bloom").size() == 2, "still by what he has composted")
			seen.append_array(player.choices)
		var last: Array = player.choices.duplicate()
		check(not player.refuse() and player.choices == last, "fussy %d: and that was it" % level)
		player.grow("")
	await fresh()
	for id: String in Content.MUTATIONS:
		if id not in ["roots", "tunnel", "claw", "sap"]:
			player.mutations.append(id)
			player.tiers[id] = player.TIERS
	player._sprout()
	var three: Array = player.choices.duplicate()
	var fourth: Array = ["roots", "tunnel", "claw", "sap"].filter(func(id): return id not in three)
	check(three.size() == 3 and player.refuse() and fourth[0] in player.choices and player.choices.size() == 3, "where nothing else is left, some of them come back")
	player.grow("")
	picks = true
	progress.bought = {}
	await fresh()


## Everything a new grave holds, before anybody has moved: land, places, vermin, mulch, and what lies about. Without what is only his (a picture,
## a page, the Trowel, the Keepsake Box), and without the room behind that picture.
func _laid_out() -> Array:
	var level = world.level
	var tiles: PackedByteArray = level.tiles.duplicate()
	if not level.portrait.is_empty():
		for tile: Vector2i in level.vaults[-1][1] + [level.portrait.door]:
			tiles[tile.y * level.size.x + tile.x] = Level.WALL
	return [tiles, level.marks.map(func(mark): return [mark.kind, mark.pos]), world.enemies.map(func(enemy): return [enemy.kind, enemy.title, enemy.position]), world.watchers.map(func(watcher): return watcher.turn),
		world.piles.map(func(pile): return [pile.pos, pile.amount, pile.family]), world.things.filter(func(thing): return thing.kind not in ["portrait", "page", "tool"] and not thing.has("box")).map(func(thing): return [thing.kind, thing.pos])]


## The relics that lie there, and the ones he would get for three deeds.
func _on_offer() -> Array:
	var ids := func() -> Array: return world.things.filter(func(thing): return thing.kind == "relic" and not thing.has("box")).map(func(thing): return thing.id)
	var all: Array = ids.call()
	for i in [3, 4, 5]:
		world.offer_relics(world.level.places[i].pos, Content.RELICS, false, i)
	return [all, ids.call()]


func _seeds() -> void:
	const Daily := preload("res://daily.gd")
	Ledger.open("")
	picks = false
	var progress = world.progress
	progress.keys.assign(["duke", "widow", "morell"])

	# --- what was there before
	world.daily = "2026-12-25"
	var dug := []
	for strata in 4:
		progress.strata = strata
		world.start(Daily.dice(world.daily, strata))
		dug.append(hash(_laid_out()))
	check(dug == [1777573866, 3046572884, 994772999, 2516147768], "the Daily Graves of Christmas are still the ones of BETA 1.2.2: %s" % [dug])
	check(world.seed_text == "", "and have no seed")
	world.daily = ""
	Ledger.daily = {}
	dug.clear()
	for strata in 4:  # with the Keepsake Box, whose relics come out of the same dice there
		progress.strata = strata
		progress.bought = {"keepsake": 1}
		world.start(7)
		dug.append(hash([_laid_out(), world.rng.state]))
	check(dug == [3783867083, 2942616160, 1870401038, 1026298807], "and so are the graves that are dug from a number: %s" % [dug])
	check(world.seed_text == "" and world.dice("growth 1") == world.rng, "they have none either")
	progress.bought = {}
	progress.strata = 0

	# --- the word itself
	check(not Seeds.is_open(), "nothing to type before the Count has been beaten")
	Ledger.won("count", "easy", 500.0, false)
	check(Seeds.is_open(), "once is enough, on any difficulty")
	check([Seeds.clean(" big worm-7! "), Seeds.clean("abcdefghijklmnop"), Seeds.clean("\u00e4 \u4e16 ?"), Seeds.clean("")] == ["BIGWORM7", "ABCDEFGHIJKL", "", ""], "capitals and digits, twelve at most")
	var words := range(300).map(func(_i): return Seeds.random())
	check(words.all(func(word): return word.length() == 6 and Seeds.clean(word) == word and not ["0", "O", "1", "I"].any(func(sign): return sign in word)) and words.filter(func(word): return words.count(word) > 1).is_empty(), "random ones: six signs that nobody mixes up, always others: %s" % [words.slice(0, 3)])

	# --- whoever types the same digs the same
	world.start()
	var by_chance: String = world.seed_text
	var land := _laid_out()
	check(by_chance.length() == 6, "every grave has one: " + by_chance)
	world.start()
	check(world.seed_text != by_chance and _laid_out() != land, "and the next one has another")
	Seeds.next = by_chance
	world.start()
	check(world.seed_text == by_chance and Seeds.next == "" and _laid_out() == land, "typed, it digs the same grave again, and is used up")
	world.start()
	check(world.seed_text != by_chance, "for one grave")

	# --- and that has nothing to do with what he has found or bought
	var poor := []
	for rich in [false, true]:
		Ledger.open("")
		progress.bought = {}
		progress.tools = {}
		if rich:
			for id: String in progress.UPGRADES:
				progress.bought[id] = progress.UPGRADES[id].levels
			for id: String in Tools.TOOLS:
				progress.tools[id] = Tools.TOOLS[id].steps.size()
			for treat: String in Ledger.TREATS:
				Ledger.add(Ledger.TREATS[treat].count, Ledger.TREATS[treat].need)
			Ledger.pages.assign(preload("res://pages.gd").PAGES.keys())
			Ledger.last = {"result": "won", "by": "count", "hit_gerald": true}
			world.gerald_sulks = true
		progress.strata = 0
		Seeds.next = "BIGWORM7"
		world.start()
		for strata in 4:
			if strata > 0:
				world.over = "descended"
				if rich:  # and he comes down stronger than the other: some of the vermin are overgrown then
					world.threat = 3
				world.go_down()
			player = world.player
			check(world.seed_text == "BIGWORM7" and progress.strata == strata and world.things.any(func(thing): return thing.has("box")) == (rich and strata == 0), "world %d under the same seed, and only the rich one has a box" % (strata + 1))
			player.composted.bloom = 10.0
			player._sprout()
			var here := [_laid_out(), _on_offer(), player.choices.duplicate()]
			player.grow("")
			if not rich:
				poor.append(here)
				check(world.level.with_portrait, "world %d: he has yet to find the picture" % (strata + 1))
				continue
			check(not world.level.with_portrait, "world %d: he has found it" % (strata + 1))
			for i in 6:
				check(here[0][i] == poor[strata][0][i], "world %d is the same for both: %s" % [strata + 1, ["tiles", "marks", "vermin", "lanterns", "mulch", "things"][i]])
			check(here[1] == poor[strata][1], "world %d offers the same relics: %s" % [strata + 1, here[1][1]])
			check(here[2] == poor[strata][2], "world %d: and the same growths: %s" % [strata + 1, here[2]])
	check(range(3).all(func(i): return poor[i][0][0] != poor[i + 1][0][0]), "the four worlds are four")
	var three: Array = []
	for has: int in [0, 1]:  # what he carries is not offered again, and nothing else changes places
		world.things.clear()
		player.relics.assign(three.slice(0, has))
		world.offer_relics(player.position, Content.RELICS)
		three.append_array(world.things.map(func(thing): return thing.id))
	check(three.size() == 4 and three[0] != three[1] and three[2] == three[1] and three[3] not in three.slice(0, 2), "whoever has the first gets the second and the one after that: %s" % [three])
	Ledger.open("")
	progress.bought = {}
	progress.tools = {}

	# --- dug beside the game
	var ready := func() -> Level:
		for i in 1200:
			if world.is_prepared():
				break
			await process_frame
		return world._made.land
	progress.strata = 1
	world._drop_made()
	world.prepare(Content.STRATA[1])
	var beside: Level = await ready.call()
	var word: String = world._made.text
	world.start()
	check(world.level == beside and world.seed_text == word, "a new grave takes the land that lies ready, and its seed")
	land = _laid_out()
	Seeds.next = word
	world.start()
	check(world.level != beside and _laid_out() == land, "which is the one it would have dug itself")
	world.prepare(Content.STRATA[1])
	await ready.call()
	Seeds.next = "BIGWORM7"
	world.start()
	check(world.seed_text == "BIGWORM7" and _laid_out() == poor[1][0], "typed too late for the one that lies ready: it is not taken")
	Seeds.next = "BIGWORM7"
	world.prepare(Content.STRATA[1])
	beside = await ready.call()
	world.start()
	check(world.level == beside and _laid_out() == poor[1][0], "typed in time: it is")
	Seeds.next = "BIGWORM7"
	world.prepare(Content.STRATA[1])
	await ready.call()
	Seeds.next = ""
	world.start()
	check(world.seed_text != "BIGWORM7" and world.seed_text.length() == 6, "thought better of it: a random one")
	Seeds.next = "BIGWORM7"
	progress.strata = 0
	world.start()
	world.finish("lost")
	world.over = "descended"
	for i in 3:
		await process_frame
	beside = await ready.call()
	world.go_down()
	check(world.level == beside and _laid_out() == poor[1][0], "and on the way down the next world is dug while he falls")
	world._drop_made()
	progress.keys.clear()
	progress.strata = 0
	picks = true
	await fresh()
