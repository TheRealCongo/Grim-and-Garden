extends CanvasLayer
## The developers' menu, on ~. For trying things out: worlds, the tank, growths, relics, the bench, the shed, and not dying.
## It never ships: export_presets.cfg leaves this folder out, and ui/title.gd only opens it where it is there.
## The first thing you change cuts the game off from its files, so nothing of it is ever saved; the title reads them afresh.

const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const Ledger := preload("res://ledger.gd")
const Progress := preload("res://progress.gd")
const World := preload("res://world.gd")
const Title := preload("res://ui/title.gd")
const Tools := preload("res://tools.gd")
const Strength := preload("res://strength.gd")
const Digging := preload("res://ui/digging.gd")
const Book := preload("res://ui/book.gd")
const Sprouting := preload("res://ui/sprouting.gd")
const Belt := preload("res://ui/belt.gd")

const TIERS := ["", "  I", "  II", "  III"]
const PLAIN := Color("e8dcc0")
const ON := Color("a8e060")
const CURSED := Color("e58a78")

var testing := false  # something was changed: nothing is saved until the next title
var invincible := false
var buttons := {}  # name -> its button; the tests press them by these names
var _looks := {}  # name -> what says how it looks now: [text, whether it is on, whether it can be pressed]
var _right := false  # the last click was one
var _sheet := Panel.new()
var _hint := Label.new()
var _mark := Label.new()


func _init() -> void:
	name = "DevMenu"
	layer = 100
	process_mode = PROCESS_MODE_ALWAYS


func _ready() -> void:
	get_tree().node_added.connect(_notice)
	add_child(_mark)
	_mark.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 8)
	_mark.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_mark.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_mark.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_mark.add_theme_font_size_override("font_size", 15)
	_mark.add_theme_color_override("font_color", ON)
	_mark.add_theme_constant_override("outline_size", 5)
	_mark.add_theme_color_override("font_outline_color", Color.BLACK)
	add_child(_sheet)
	_sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var paint := StyleBoxFlat.new()
	paint.bg_color = Color(0.07, 0.06, 0.07, 0.93)
	_sheet.add_theme_stylebox_override("panel", paint)
	_sheet.hide()
	_say_at("DEVELOPER MENU", Vector2(24, 12), 24, ON)
	_say_at("~ or Esc closes it.  Left click: on, or one up.  Right click: off, or one down.  Nothing you do here is saved.", Vector2(270, 19), 16, PLAIN)
	_you(24, 56)
	_places(24, 330)
	_growths(336, 56)
	_bench(336, 400)
	_relics(780, 56)
	_shed(780, 540)
	_sheet.add_child(_hint)
	_hint.position = Vector2(24, 684)
	_hint.add_theme_font_size_override("font_size", 17)


# ---------------------------------------------------------------- what is on it

func _you(x: float, y: float) -> void:
	_say_at("You", Vector2(x, y), 18, ON)
	_add("invincible", Rect2(x, y + 28, 288, 34), "Nothing takes health from you. Hits still show.",
		func(step): invincible = step > 0 and not invincible, func(): return ["Invincible" + (": on" if invincible else ": off"), invincible, true])
	_add("health_full", Rect2(x, y + 68, 140, 34), "All of your health back.", func(_step): _player().hp = _player().max_hp(), func(): return ["Full health", false, _digs()])
	_add("health_low", Rect2(x + 148, y + 68, 140, 34), "A tenth of your health left.", func(_step): _player().hp = _player().max_hp() * 0.1, func(): return ["Nearly dead", false, _digs()])
	_say_at("The two tanks", Vector2(x, y + 112), 18, ON)
	_add("tank_full", Rect2(x, y + 140, 91, 34), "Mulch to the brim, a third of each kind. A full jar smokes and slows you, as always.", func(_step): _fill(["rotten", "bloom", "burrow"]), func(): return ["Fill the jar", false, _digs()])
	_add("tea_full", Rect2(x + 197, y + 140, 91, 34), "Compost tea to the brim. That is what you spray.", func(_step): _player().tea = _player().tea_max(), func(): return ["Fill the tea", false, _digs() and _player().worn.cost > 0.0])
	_add("tank_empty", Rect2(x + 98.5, y + 140, 91, 34), "Nothing left in it. The tea stays.", func(_step): _fill([]), func(): return ["Empty it", false, _digs()])
	var at := x
	for family: String in Content.FAMILY_COLORS:
		_add("tank_" + family, Rect2(at, y + 180, 91, 34), "Fill it with nothing but this. What you compost decides what grows.", func(_step): _fill([family]), func(): return [family.capitalize(), false, _digs()], Content.FAMILY_COLORS[family])
		at += 98.5
	_add("offer", Rect2(x, y + 220, 288, 34), "Three growths to pick from, as if the green bar were full. They show once you close this.",
		func(_step): if _player().choices.is_empty(): _player()._sprout(), func(): return ["Offer me three growths", false, _digs() and _player().choices.is_empty()])


func _places(x: float, y: float) -> void:
	_say_at("Worlds and bosses", Vector2(x, y), 18, ON)
	for i in Content.STRATA.size():
		_add("world_%d" % (i + 1), Rect2(x, y + 28 + i * 38, 288, 34), "From the title: a fresh grave there. In a run: you fall there with all you carry, and the vermin are as strong as after the worlds before it.",
			func(_step): _go_to(i), func(): return ["%d  %s" % [i + 1, Content.STRATA[i].name], _run() != null and _run().strata == Content.STRATA[i], _run() != null or _on_title()])
	_add("next", Rect2(x, y + 184, 140, 34), "The next world down.", func(_step): _go_to(Content.STRATA.find(_run().strata) + 1), func(): return ["Next world", false, _run() != null and _run().strata != Content.STRATA[-1]])
	_add("seal", Rect2(x + 148, y + 184, 140, 34), "A wax seal. Three open the boss's gate.", func(_step): _run().earn_seal(), func(): return ["Win a seal", false, _digs()])
	_add("boss", Rect2(x, y + 222, 288, 34), "Opens the gate and puts you in front of it. Walk in when you are ready.", func(_step): _to_boss(), func(): return ["To the boss's gate", false, _boss_sleeps()])
	_add("boss_half", Rect2(x, y + 260, 140, 34), "Straight to the second half of the fight.", func(_step): _run().boss.hp = minf(_run().boss.hp, _run().boss.stats.hp * 0.5), func(): return ["Boss at half", false, _boss_fights()])
	_add("boss_dead", Rect2(x + 148, y + 260, 140, 34), "You win. The ground opens, or the last one sinks into his heap.", func(_step): _run().kill(_run().boss), func(): return ["Beat the boss", false, _boss_fights()])
	_add("clear", Rect2(x, y + 298, 288, 34), "Every common vermin is gone. Bosses and mini-bosses stay.", func(_step): _clear(), func(): return ["Clear the vermin", false, _digs()])


func _growths(x: float, y: float) -> void:
	_say_at("Growths: click for the next tier", Vector2(x, y), 18, ON)
	_all_or_none("growths", x + 284, y - 4, func(up): for id in Content.MUTATIONS: _grow(id, 3 if up else 0))
	var i := 0
	for id: String in Content.MUTATIONS:
		var info: Dictionary = Content.MUTATIONS[id]
		_add("growth_" + id, Rect2(x + i % 3 * 142, y + 34 + i / 3 * 38, 138, 34), info.text, func(step): _grow(id, wrapi(_player().tier(id) + step, 0, 4)),
			func(): return [info.name + (TIERS[_player().tier(id)] if _digs() else ""), _digs() and _player().grew(id), _digs()], Content.FAMILY_COLORS[info.family], func(): return info.more[_player().tier(id) - 2] if _digs() and _player().tier(id) > 1 else info.text)
		i += 1
	_say_at("Pairs that work together switch themselves on.", Vector2(x, y + 342), 15, PLAIN)


func _bench(x: float, y: float) -> void:
	_say_at("Potting bench", Vector2(x, y), 18, ON)
	_all_or_none("bench", x + 284, y - 4, func(up): for id in Progress.UPGRADES: _run().progress.bought[id] = Progress.UPGRADES[id].levels if up else 0)
	var i := 0
	for id: String in Progress.UPGRADES:
		var info: Dictionary = Progress.UPGRADES[id]
		_add("bench_" + id, Rect2(x + i % 3 * 142, y + 34 + i / 3 * 38, 138, 34), info.text + (". From the next grave on." if id in ["map", "keepsake", "fussy"] else ""),
			func(step): _run().progress.bought[id] = wrapi(_run().progress.level(id) + step, 0, info.levels + 1),
			func(): return ["%s  %d/%d" % [info.name, _run().progress.level(id) if _digs() else 0, info.levels], _digs() and _run().progress.level(id) > 0, _digs()])
		i += 1


## The left click puts a tool in his hands and then goes up its steps, the right one goes down again. At once, not from the next grave on.
func _shed(x: float, y: float) -> void:
	_say_at("Tool shed: click for the next step", Vector2(x, y), 18, ON)
	var i := 0
	for id: String in Tools.TOOLS:
		var tool: Dictionary = Tools.TOOLS[id]
		_add("tool_" + id, Rect2(x + i % 3 * 159, y + 30 + i / 3 * 38, 153, 34), tool.text, func(step): _arm(id, step),
			func(): return ["%s  %d/%d" % [tool.name.trim_prefix("the ").capitalize(), _run().progress.steps(id) if _digs() else 0, tool.steps.size()], _digs() and id in [_player().held.id, _player().worn.id], _digs()],
			PLAIN, func():
				var had: int = _run().progress.steps(id) if _digs() else 0
				return tool.text if had == 0 else "%s: %s" % [tool.steps[had - 1].name, tool.steps[had - 1].text])
		i += 1


func _relics(x: float, y: float) -> void:
	_say_at("Relics", Vector2(x, y), 18, ON)
	_all_or_none("relics", x + 336, y - 4, func(up): for id in Content.RELICS.keys() + ([] if up else Content.CURSED.keys()): _hold(id, up))
	var i := 0
	for id: String in Content.RELICS.keys() + Content.CURSED.keys():
		var info: Dictionary = Content.RELICS.get(id, Content.CURSED.get(id))
		var cursed := Content.CURSED.has(id)
		if i == Content.RELICS.size():
			_say_at("Cursed relics", Vector2(x, y + 34 + ceili(i / 3.0) * 38 + 6), 18, ON)
			i = ceili(i / 3.0) * 3
			y += 34
		_add("relic_" + id, Rect2(x + i % 3 * 159, y + 34 + i / 3 * 38, 153, 34), info.text, func(step): _hold(id, step > 0 and id not in _player().relics),
			func(): return [info.name, _digs() and id in _player().relics, _digs()], CURSED if cursed else PLAIN)
		i += 1


# ---------------------------------------------------------------- what it does

func _run() -> Node2D:  # the grave you are in, or null
	return get_tree().current_scene if get_tree().current_scene is World else null


func _player() -> Node2D:
	return _run().player


func _digs() -> bool:
	return _run() != null and _run().over == "" and _run().descent == 0.0


func _on_title() -> bool:
	return get_tree().current_scene is Title and get_tree().current_scene.waiting == null


func _boss_sleeps() -> bool:
	return _digs() and _run().boss != null and not _run().boss.awake


func _boss_fights() -> bool:
	return _digs() and _run().boss != null and _run().boss.awake


## From here on the files are out of reach. What was won honestly until now is written down first.
func _unplug() -> void:
	if testing:
		return
	testing = true
	var progress: RefCounted = _run().progress if _run() != null else get_tree().current_scene.progress
	progress.save_file()
	progress.path = ""
	Ledger.save_file()
	Ledger.path = ""


## A title without a run behind it is a new beginning: it gets its shelves from the file, and opens the ledger again itself.
func _notice(node: Node) -> void:
	if testing and node is Title and node.waiting == null:
		testing = false
		invincible = false
		node.progress = Progress.new()


func _fill(families: Array) -> void:
	for family: String in _player().pack:
		_player().pack[family] = _player().pack_max() / families.size() if family in families else 0.0


func _grow(id: String, to: int) -> void:
	var player := _player()
	player.tiers.erase(id)
	var old: String = player.in_place_of(id)
	if to > 0 and old != "":
		player.tiers.erase(old)
		player.mutations.erase(old)
	if to == 0:
		player.mutations.erase(id)
	elif id not in player.mutations:
		player.mutations.append(id)
	if to > 1:
		player.tiers[id] = to
	player.mold_used = mini(player.mold_used, player.tier("mold"))
	_pair()
	_run().threat = mini(_run().threat, Strength.anger(player.tiers.values().count(player.TIERS)))  # what is already hardened stays so
	_run().stir()
	_run().view.sprouted()


func _arm(id: String, step: int) -> void:
	var player := _player()
	var has: bool = id in [player.held.id, player.worn.id]
	var shed: RefCounted = _run().progress
	shed.tools[id] = wrapi(shed.steps(id) + (step if has else 0), 0, Tools.TOOLS[id].steps.size() + 1)
	shed.carry(id)
	player.let_go()
	player.equip(shed.carries("hand"), shed.carries("back"))
	_run().view.dress()


func _hold(id: String, wanted: bool) -> void:
	_player().relics.erase(id)
	if wanted:
		_player().relics.append(id)
	_pair()


## Pairs end when half of them is gone, and nobody keeps more health or mulch than he can hold.
func _pair() -> void:
	var player := _player()
	player._match_synergies()


func _go_to(which: int) -> void:
	var here := get_tree().current_scene
	for i in which:
		if Content.STRATA[i].boss not in here.progress.keys:
			here.progress.keys.append(Content.STRATA[i].boss)
	close()
	if here is Title:
		here.progress.strata = which
		here._go()
		return
	var hud: Control = here.get_node("HudLayer/Hud")
	get_tree().paused = true  # until the new grave is there
	Digging.first(hud, Content.STRATA[which], func():
		here.progress.strata = which
		here.descended = which - 1  # start() counts one on
		here.player.seed_left = 0.0
		here.player.killer = ""
		here.start(-1, false, here.player)
		hud._new_grave())


func _to_boss() -> void:
	var world := _run()
	var court: Dictionary = world.level.places[1]
	world.seals = maxi(world.seals, world.SEALS_NEEDED)
	var gate := Vector2.ZERO
	for tile: Vector2i in court.doors:
		gate += Level.middle(tile) / court.doors.size()
	var at := gate
	while at.distance_to(court.pos) < gate.distance_to(court.pos) + 60.0 or world.level.blocked(at, 24.0) and at.distance_to(gate) < 400.0:
		at += court.pos.direction_to(gate) * 8.0
	world.player.let_go()
	world.player.position = at


func _clear() -> void:
	for enemy in _run().enemies.duplicate():
		if enemy != _run().boss and not enemy.seal:
			_run().enemies.erase(enemy)
			enemy.queue_free()


# ---------------------------------------------------------------- opening it, and its buttons

## Kept in front of whatever scene came later, so that it hears every key before the game does.
func _input(event: InputEvent) -> void:
	if not event is InputEventKey:
		return
	if event.physical_keycode == KEY_QUOTELEFT or _sheet.visible and event.physical_keycode == KEY_ESCAPE:
		if event.pressed and not event.echo:
			if _sheet.visible:
				close()
			else:
				open()
		get_viewport().set_input_as_handled()
	elif _sheet.visible:
		get_viewport().set_input_as_handled()


func open() -> void:
	var here := get_tree().current_scene
	if not (here is World or here is Title) or here.find_child("Digging", true, false) != null:
		return
	get_tree().root.move_child(self, -1)
	get_tree().paused = _run() != null
	_hint.text = "On the title only the worlds work. Pick one to dig there at once." if _on_title() else "A run is waiting. Go back to your grave first." if _run() == null else "" if _digs() else "This grave is over. Pick a world to go on with what you carry."
	_sheet.show()
	_refresh()


func close() -> void:
	_sheet.hide()
	if _run() != null:
		var screen: Control = _run().get_node("HudLayer/Hud").screen
		get_tree().paused = screen is Book or screen is Sprouting or screen is Belt


func _process(_delta: float) -> void:
	if _run() != null:
		_run().player.immortal = invincible
	_mark.text = ("INVINCIBLE\n" if invincible else "") + "TEST GRAVE: nothing is saved"
	_mark.visible = testing and not _sheet.visible


func _refresh() -> void:
	if _digs():
		var player := _player()
		player.hp = minf(player.hp, player.max_hp())
		if player.pack_total() > player.pack_max():
			player.spend(player.pack_total() - player.pack_max())
	for id: String in buttons:
		var look: Array = _looks[id].call()
		buttons[id].text = look[0]
		buttons[id].set_pressed_no_signal(look[1])
		buttons[id].disabled = not look[2]


func _say_at(text: String, at: Vector2, high: int, color: Color) -> void:
	var label := Label.new()
	label.text = text
	label.position = at
	label.add_theme_font_size_override("font_size", high)
	label.add_theme_color_override("font_color", color)
	_sheet.add_child(label)


## `does` gets 1 for a left and -1 for a right click.
func _add(id: String, box: Rect2, tip: String, does: Callable, looks: Callable, color := PLAIN, longer := Callable()) -> void:
	var button := Button.new()
	button.position = box.position
	button.size = box.size
	button.clip_text = true
	button.toggle_mode = true
	button.focus_mode = Control.FOCUS_NONE
	button.button_mask = MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT
	button.add_theme_font_size_override("font_size", 15)
	button.add_theme_color_override("font_color", color)
	button.add_theme_color_override("font_hover_color", color.lightened(0.3))
	for state in ["font_pressed_color", "font_hover_pressed_color"]:
		button.add_theme_color_override(state, Color.BLACK)
	var lit := StyleBoxFlat.new()
	lit.bg_color = ON
	lit.set_corner_radius_all(4)
	button.add_theme_stylebox_override("pressed", lit)
	button.add_theme_stylebox_override("hover_pressed", lit)
	var say := func(): _hint.text = longer.call() if longer.is_valid() else tip
	button.mouse_entered.connect(say)
	button.pressed.connect(func():
		_unplug()
		does.call(-1 if _right else 1)
		say.call()
		_refresh())
	button.gui_input.connect(func(event): if event is InputEventMouseButton: _right = event.button_index == MOUSE_BUTTON_RIGHT)
	_sheet.add_child(button)
	buttons[id] = button
	_looks[id] = looks



func _all_or_none(what: String, x: float, y: float, does: Callable) -> void:
	for up: bool in [true, false]:
		_add(what + ("_all" if up else "_none"), Rect2(x + (0.0 if up else 72.0), y, 66, 28), "Everything at its highest." if up else "Nothing of it.", func(_step): does.call(up), func(): return ["All" if up else "None", false, _digs()])
