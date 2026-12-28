extends Control
## Coffins in the earth on the left, a nailed-up page on the right. The pause screen, and the title's settings. The settings and
## the controls have more to say than one page holds: paper labels along the top turn to the rest.

signal chose(what: String)

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Entry := preload("res://ui/entry.gd")
const Stroke := preload("res://ui/slider.gd")
const Choice := preload("res://ui/choice.gd")
const Binding := preload("res://ui/binding.gd")
const Tag := preload("res://ui/tag.gd")
const Cell := preload("res://ui/cell.gd")
const Settings := preload("res://ui/settings.gd")
const NameCard := preload("res://ui/name_card.gd")
const WipeCard := preload("res://ui/wipe_card.gd")
const Ledger := preload("res://ledger.gd")
const Keys := preload("res://keys.gd")
const Content := preload("res://content.gd")

const PAGE := Vector2(536, 58)
const LEFT := 584.0  # where the writing on the page begins
const WIDE := 556.0
const MIDDLE := 862.0
const MOVES := {"up": "Walk up", "down": "Walk down", "left": "Walk left", "right": "Walk right", "walk": "Walk", "aim": "Aim", "shovel": "Shovel", "dash": "Dash", "scoop": "Scoop mulch",
	"spray": "Spray tea", "play_dead": "Play dead", "use": "Take, open", "throw": "Throw a gourd", "drink": "Drink from the flask", "turn": "Turn the view", "turn_back": "Turn it back", "pause": "Pause"}
const TABS := {"settings": {"picture": "Picture", "screen": "Screen", "sound": "Sound", "playing": "Playing", "save": "Save"}, "controls": {"keys": "Keyboard and mouse", "pad": "Controller"}}
const TOP := 224.0  # where the first line of a page stands
const STEP := 50.0
const CLOSE := 45.0  # where there are eight of them
const PATIENCE := 8.0  # seconds a line waits for its new button
const CELL := 38.5  # how wide a place in the table of what you carry is
const ROW := 12  # places side by side
const TABLE := Vector2(676, 172)  # its corner; what each kind is called stands left of it
const SHORT := 12.0  # what a kind of a single row gets besides
const TABLE_END := 454.0
const HEADINGS := {"carry": "What you carry", "controls": "Controls", "settings": "Settings", "abandon": "Give up this grave?"}

var title := ""
var below := ""  # a line under it
var player: Node2D  # whose belongings to list, or null on the title
var page := ""
var first := ""  # the page it opens on
var planks := {}  # choice -> its button
var tabs := {}  # tab -> its label
var lines := {}  # tab -> what stands on it
var open_tab := {"settings": "picture", "controls": "keys"}  # page -> its tab
var may_restart := false  # there is no run to lose
var wipe := Callable()  # clears out the save and says whether it could; none where there is a run to lose
var again: Control  # the button for it
var updater: Node  # to ask for a newer version, or null where nobody could fetch one: in a run and in the developers' version
var ask_now: Control  # the button for it
var _looking := false  # it was pressed, so its answer belongs on the page
var answers := []
var cells := []  # the table of what you carry
var _headings := []  # [what, first cell, cell after the last, how many there can be]
var _asking: Binding = null  # the line that waits for a new button
var _asked := 0.0  # for how long already
var _said := ""  # what became of the last change


func _init(heading: String, choices: Dictionary, first_page: String, whose: Node2D = null) -> void:
	title = heading
	player = whose
	first = first_page
	for what: String in choices:
		var i := planks.size()
		var plank := Plank.new(choices[what], Rect2([128, 146, 122, 140][i % 4], 170 + i * minf(74.0, 536.0 / choices.size()), 246, 62 if choices.size() < 8 else 58), [-0.03, 0.025, -0.015, 0.03][i % 4])
		plank.pressed.connect(_choose.bind(what))
		add_child(plank)
		planks[what] = plank
	for of: String in TABS:
		var wide: float = 540.0 / TABS[of].size()
		for tab: String in TABS[of]:
			tabs[tab] = Tag.new(TABS[of][tab], Rect2(592 + (wide + 1.0) * lines.size() if of == "settings" else 592 + (wide + 1.0) * (lines.size() - TABS.settings.size()), 168, wide - 6.0, 38), [-0.012, 0.01, -0.006, 0.014][lines.size() % 4])
			tabs[tab].pressed.connect(show_tab.bind(tab))
			add_child(tabs[tab])
			lines[tab] = []
	_fill_settings()
	_fill_controls()
	if player != null:
		_fill_carry()
	for line in [["No, keep digging", "no"], ["Yes, bury me", "bury"]]:
		var answer := Plank.new(line[0], Rect2(740, 380 + answers.size() * 82, 290, 66), [0.02, -0.025][answers.size()])
		answer.finger = Ink.INK
		answer.pressed.connect(_answer.bind(line[1]))
		add_child(answer)
		answers.append(answer)
	for list: Array in [planks.values(), answers]:  # up and down go round; left and right change sides
		for i in list.size():
			list[i].ready.connect(func():
				list[i].focus_neighbor_top = list[i].get_path_to(list[i - 1])
				list[i].focus_neighbor_bottom = list[i].get_path_to(list[(i + 1) % list.size()]), CONNECT_DEFERRED)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	turn_to(first)
	planks.values()[0].grab_focus()


func turn_to(what: String) -> void:
	page = what
	_stop_asking()
	_said = ""
	_looking = false
	for of: String in TABS:
		for tab: String in TABS[of]:
			tabs[tab].visible = page == of
			for line: Control in lines[tab]:
				line.visible = page == of and open_tab[of] == tab
	again.visible = again.visible and may_restart and Settings.needs_restart()
	ask_now.visible = ask_now.visible and updater != null
	for answer in answers:
		answer.visible = page == "abandon"
	for cell in cells:
		cell.visible = page == "carry"


func show_tab(tab: String) -> void:
	open_tab[page] = tab
	turn_to(page)


func _choose(what: String) -> void:
	if HEADINGS.has(what):
		turn_to(what)
		if TABS.has(what):
			lines[open_tab[what]][0].grab_focus()
		elif what == "abandon":
			answers[0].grab_focus()
		elif what == "carry":
			cells[0].grab_focus()
	else:
		chose.emit(what)


# ---------------------------------------------------------------- what stands on the pages

func _put(tab: String, line: Control) -> void:
	add_child(line)
	lines[tab].append(line)


func _next_box(tab: String) -> Rect2:
	return Rect2(600, TOP + lines[tab].size() * (CLOSE if tab == "playing" else STEP), 540, 44)


func _add_choice(tab: String, label: String, now: Callable, turned: Callable) -> void:
	var choice := Choice.new(label, _next_box(tab))
	choice.now = now
	choice.turned = turned
	_put(tab, choice)


## One of the choices the settings list themselves.
func _add_pick(tab: String, label: String, what: String) -> void:
	var all: Dictionary = Settings.CHOICES[what]
	_add_choice(tab, label, func() -> String: return all[Settings.now[what]], func(step: int): Settings.change(what, _after(all.keys(), Settings.now[what], step)))


func _add_slider(tab: String, label: String, what: String) -> void:
	var slider := Stroke.new(label, _next_box(tab))
	slider.least = Settings.RANGES[what][0]
	slider.most = Settings.RANGES[what][1]
	slider.value = func() -> float: return Settings.now[what]
	slider.slid = func(to: float): Settings.change(what, to)
	_put(tab, slider)


func _add_tick(tab: String, label: String, what: String) -> void:
	var entry := Entry.new(label, _next_box(tab))
	entry.ticked = func() -> bool: return Settings.now[what]
	entry.pressed.connect(func(): Settings.change(what, not Settings.now[what]))
	_put(tab, entry)


static func _after(all: Array, one: Variant, step: int) -> Variant:
	return all[posmod(all.find(one) + step, all.size())]


func _fill_settings() -> void:
	_add_pick("picture", "Graphics", "graphics")
	_add_slider("picture", "Resolution", "resolution")
	_add_slider("picture", "Brightness", "brightness")
	_add_choice("picture", "Graphics engine", func() -> String: return Settings.CHOICES.engine[Settings.now.engine], func(step: int): Settings.pick_engine(_after(Settings.CHOICES.engine.keys(), Settings.now.engine, step)); turn_to(page))
	if Settings.cards().size() > 1:
		_add_choice("picture", "Graphics card", func() -> String: return "Automatic" if Settings.now.card == "" else Settings.now.card, func(step: int): Settings.pick_card(_after([""] + Settings.cards(), Settings.now.card, step)); turn_to(page))
	again = Plank.new("Restart now", Rect2(770, 524, 200, 48), -0.015)
	again.finger = Ink.INK
	again.pressed.connect(Settings.restart)
	_put("picture", again)
	_add_pick("screen", "Screen", "screen")
	if DisplayServer.get_screen_count() > 1:
		_add_choice("screen", "Monitor", func() -> String: return _monitor(Settings.now.monitor), func(step: int): Settings.change("monitor", _after(range(DisplayServer.get_screen_count()), mini(Settings.now.monitor, DisplayServer.get_screen_count() - 1), step)))
	_add_pick("screen", "Frame limit", "frames")
	_add_tick("screen", "Wait for the screen (VSync)", "vsync")
	_add_tick("screen", "Show frames per second", "fps")
	_add_choice("sound", "Output device", func() -> String: return Settings.now.output, func(step: int): Settings.change("output", _after(AudioServer.get_output_device_list(), Settings.now.output, step)))
	for line in [["Game volume", "Master"], ["Music", "Music"], ["Effects", "Effects"], ["Surroundings", "Surroundings"], ["Menus", "Menus"]]:
		_add_slider("sound", line[0], line[1])
	_add_tick("sound", "Mute when you click away", "quiet_away")
	_add_slider("playing", "Shake when things hit", "shake")
	for line in [["To play dead", "play_dead"], ["To scoop", "scoop"], ["To spray", "spray"]]:
		_add_pick("playing", line[0], line[1])
	_add_pick("playing", "Shovel swings", "swing")
	_add_tick("playing", "Pause when you click away", "pause_away")
	var called := Entry.new("Name on the headstone", _next_box("playing"))
	called.written = Ledger.name_or_not
	called.pressed.connect(func(): Ink.lay_over(self, NameCard.new()))
	_put("playing", called)
	_add_tick("playing", "Look for updates", "updates")
	var tick: Control = lines.playing[-1]
	tick.size.x = 376.0  # the rest of the line belongs to the button
	ask_now = Tag.new("Look now", Rect2(tick.position + Vector2(386, 2), Vector2(150, 40)), -0.012)
	ask_now.pressed.connect(func():
		_looking = true
		updater.ask())
	_put("playing", ask_now)
	ask_now.ready.connect(func():  # two in one line: up and down keep to the left one
		for way: Array in [[called, SIDE_BOTTOM, tick], [tick, SIDE_RIGHT, ask_now], [ask_now, SIDE_LEFT, tick], [ask_now, SIDE_TOP, called], [ask_now, SIDE_BOTTOM, ask_now]]:
			way[0].set_focus_neighbor(way[1], way[0].get_path_to(way[2])), CONNECT_DEFERRED)
	var clear := Plank.new("Wipe Player Data", Rect2(737, 470, 250, 56), -0.012)
	clear.finger = Ink.INK
	clear.pressed.connect(_ask_to_wipe)
	_put("save", clear)


func _ask_to_wipe() -> void:
	if wipe.is_valid():
		Ink.lay_over(self, WipeCard.new(wipe))
	else:
		_said = "Only from the title, and only while no grave waits for you."


static func _monitor(number: int) -> String:
	number = mini(number, DisplayServer.get_screen_count() - 1)
	var wide := DisplayServer.screen_get_size(number)
	return "%d  (%d x %d)" % [number + 1, wide.x, wide.y]


func _fill_controls() -> void:
	for side: String in ["keys", "pad"]:
		var actions: Array = Keys.DEFAULTS[side].keys()
		var rows := ceili(actions.size() / 2.0)
		var step := minf(316.0 / rows, 45.0)
		for i in actions.size():
			var line := Binding.new(actions[i], MOVES[actions[i]], side, Rect2(596 + 276 * (i / rows), 216 + (i % rows) * step, 262, step - 3.0))
			line.pressed.connect(_ask.bind(line))
			_put(side, line)
		var reset := Plank.new("Reset to default", Rect2(755, 534, 220, 46), 0.015)
		reset.finger = Ink.INK
		reset.pressed.connect(func():
			Keys.reset(side)
			Settings.save_file()
			_said = "Everything is back where it was.")
		_put(side, reset)


# ---------------------------------------------------------------- a new button

func _ask(line: Binding) -> void:
	_said = ""
	if Keys.STICKS.has(line.action):  # there are only two of them
		_give(line, "left stick" if Keys.chosen.pad[line.action] == "right stick" else "right stick")
		return
	_stop_asking()
	_asking = line
	_asked = 0.0
	line.waiting = true


func _stop_asking() -> void:
	if _asking != null:
		_asking.waiting = false
	_asking = null


func _give(line: Binding, code: String) -> void:
	var other := Keys.put(line.side, line.action, code)
	Settings.save_file()
	line.kick = 1.0
	_said = "" if other == "" else "%s had that one. The two have traded places." % MOVES[other]
	Ink.sound("menu_confirm")


## Everything that is pressed while a line waits is an answer to it.
func _hear(event: InputEvent) -> void:
	if event is InputEventMouseMotion or not (event.is_pressed() or event is InputEventJoypadMotion):
		return
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.physical_keycode == KEY_ESCAPE:
		Ink.sound("menu_back")
		_stop_asking()
		return
	var code := Keys.read(event)
	if code == "" or Keys.is_pad(code) != (_asking.side == "pad"):
		return
	var line := _asking
	_stop_asking()
	_give(line, code)


func _answer(what: String) -> void:
	if what == "bury":
		chose.emit("abandon")
	else:
		_step_back()


## From the page back to the coffins. False when we were there already.
func _step_back() -> bool:
	var focus := get_viewport().gui_get_focus_owner()
	if focus in planks.values() or focus == null:
		return false
	planks[page].grab_focus()
	if page == "abandon":
		turn_to(first)
	return true


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if get_child(-1).is_in_group("over"):  # something lies on top, and people write in it
		return
	if _asking != null:
		_hear(event)
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		if not _step_back():
			chose.emit("close")


func _process(delta: float) -> void:
	if _asking != null:
		_asked += delta
		if _asked > PATIENCE:
			_stop_asking()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.55))
	Ink.draw(self, "earth", Vector2.ZERO)
	Ink.draw(self, "sheet", PAGE)
	Ink.poster(self, title, Vector2(214, 122), 62, Ink.BONE, true)
	Ink.write_middle(self, below, Vector2(214, 151), 20, Ink.PALE)
	Ink.poster(self, HEADINGS[page], Vector2(MIDDLE, 142), 42, Ink.INK, true)
	match page:
		"carry": _draw_carry()
		"settings", "controls": _draw_tabs()
		"abandon":
			var hardcore: bool = player.world.progress.difficulty == "hardcore"
			Ink.write_column(self, "One life. Seeds, upgrades and keys are gone with it.\nThe ledger and the wardrobe are kept." if hardcore else "The run ends here. Growths and relics rot away.\nThe seeds you found are yours to keep.", Vector2(MIDDLE, 210), 500, 23)


## Which label is turned up, and a word below the lines.
func _draw_tabs() -> void:
	var tab: Control = tabs[open_tab[page]]
	draw_polyline(PackedVector2Array([Vector2(tab.position.x + 10, 209), Vector2(tab.position.x + tab.size.x * 0.5, 211), Vector2(tab.position.x + tab.size.x - 8, 208)]), Ink.BLOOD, 4.0, true)
	var word := _said
	match open_tab[page]:
		"picture":
			if Settings.failed != "":
				word = "%s did not start on this PC, so it is OpenGL again." % Settings.CHOICES.engine[Settings.failed]
			elif Settings.needs_restart():
				word = "This needs a restart." if again.visible else "This changes the next time the game starts."
			elif Settings.now.engine != "opengl":
				word = "Now on: %s" % RenderingServer.get_video_adapter_name()
		"playing":
			if _looking:
				word = {"asking": "Asking GitHub...", "newest": "You have the newest: %s." % Ledger.version(), "newer": "%s is out. Go back to the title to fetch it." % updater.found.get("version", ""), "unreached": "Could not reach GitHub. Try again later."}.get(updater.answer, "")
		"save":
			Ink.write_column(self, "Everything you dig up is kept on this PC: seeds, keys, the bench, the shed, the wardrobe and the Ledger.", Vector2(MIDDLE, 268), 500, 23)
			Ink.write_column(self, "Wipe it to begin again from the very first grave, or to be rid of a save that is damaged.", Vector2(MIDDLE, 376), 500, 23)
		"keys":
			word = word if word != "" else "Esc always pauses. Arrows and Enter always work here."
		"pad":
			word = word if word != "" else "In menus A and B always work."
	Ink.write_middle(self, word, Vector2(MIDDLE, 608), Ink.fitting(word, 540, 19))


## A table of everything there is to have, each kind beside its name.
func _fill_carry() -> void:
	_add_cells("Growths", Content.MUTATIONS.keys(), player.mutations, Content.places())
	_add_cells("Relics", Content.RELICS.keys() + Content.CURSED.keys(), player.relics, player.LOOPS)
	_add_cells("Dungeons", Content.FOUND.keys(), player.found)
	_add_cells("Pairs", Content.SYNERGIES.keys(), player.synergies)
	_add_cells("Bench", player.world.progress.UPGRADES.keys(), [])
	for cell in cells.slice(0, Content.MUTATIONS.size()):
		cell.count = player.tier(cell.id)
		cell.most = player.TIERS
	for cell in cells.slice(_headings[-1][1]):
		cell.count = player.perk(cell.id)
		cell.most = player.world.progress.UPGRADES[cell.id].levels
	var rows := 0
	var short := 0  # kinds of a single row: name and number beside it are higher than that
	for heading: Array in _headings:
		rows += ceili((heading[2] - heading[1]) / float(ROW))
		short += int(heading[2] - heading[1] <= ROW)
	var high := minf((TABLE_END - TABLE.y - 8.0 * (_headings.size() - 1) - SHORT * short) / rows, 46.0)  # and 8 between two kinds
	var y := TABLE.y
	for heading: Array in _headings:
		heading.append(y)
		for i in heading[2] - heading[1]:
			cells[heading[1] + i].place(Rect2(TABLE + Vector2(i % ROW * CELL, y - TABLE.y + i / ROW * high), Vector2(CELL, high)))
		y += ceili((heading[2] - heading[1]) / float(ROW)) * high + 8.0 + SHORT * int(heading[2] - heading[1] <= ROW)


func _add_cells(heading: String, ids: Array, have: Array, most := ids.size()) -> void:
	_headings.append([heading, cells.size(), cells.size() + ids.size(), most])
	for id: String in ids:
		var cell := Cell.new(id, Rect2(TABLE, Vector2(CELL, CELL)))
		cell.count = have.count(id)
		add_child(cell)
		cells.append(cell)


func _draw_carry() -> void:
	for heading: Array in _headings:
		var mine := 0
		for cell in cells.slice(heading[1], heading[2]):
			mine += 1 if cell.count > 0 else 0
		Ink.write(self, heading[0], Vector2(LEFT + 4, heading[4] + 20), 21, Ink.BLOOD)
		Ink.write(self, "%d of %d" % [mine, heading[3]], Vector2(LEFT + 4, heading[4] + 38), 16, Color(Ink.INK, 0.9))
	draw_polyline(PackedVector2Array([Vector2(LEFT + 4, 461), Vector2(MIDDLE - 60, 459), Vector2(LEFT + WIDE - 8, 462)]), Color(Ink.INK, 0.4), 1.5, true)
	var chosen := get_viewport().gui_get_focus_owner()
	if chosen not in cells:
		Ink.write_column(self, "Point at anything to read what it does. What you have not got yet is grey.\nScoop up mulch, then play dead: it becomes health, growth and tea for your sprayer.", Vector2(MIDDLE, 500), 520, 20)
		return
	Ink.icon(self, chosen.id, Vector2(LEFT + 38, 510), 68.0, Color.WHITE if chosen.count > 0 else Cell.GREY)
	var about := _about(chosen)
	Ink.write(self, about[0], Vector2(LEFT + 86, 490), 24, Ink.BLOOD)
	var y := 514.0
	for text: String in [about[1], about[2]]:
		Ink.write_lines(self, text, Vector2(LEFT + 86, y), WIDE - 96.0, 19, Ink.INK if y == 514.0 else Color(Ink.INK, 0.9))
		y += Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, WIDE - 96.0, 19).y + 6.0


## Its name, what it does, and how many you have.
func _about(cell: Cell) -> Array:
	var id := cell.id
	if Content.MUTATIONS.has(id):
		var grown: Dictionary = Content.MUTATIONS[id]
		var old: String = player.in_place_of(id)
		var next := "Not grown yet. Compost mostly %s mulch for it.%s" % [grown.family, "" if old == "" else " It would take the place of %s." % Content.MUTATIONS[old].name] if cell.count == 0 else "Tier 3 of 3. It cannot grow any further." if cell.count == cell.most else "Tier %d of 3. Next: %s." % [cell.count, grown.more[cell.count - 1]]
		return ["%s, %s" % [grown.name, Content.PLACES[grown.place].to_lower()], _sentence(Content.does(id, cell.count)), next]
	if Content.SYNERGIES.has(id):
		var both: Dictionary = Content.SYNERGIES[id]
		var all: Array = player.Pairs.halves(player, player.relics)
		var needs: Array = both.needs.map(func(need):
			var ways: Array = need if need is Array else [need]
			var mine: Array = ways.filter(func(way): return player.Pairs.has_half(way, player.grown(), all, player.JOINS_IN))
			if not mine.is_empty():
				return [player.Pairs.name_of(mine[0]), true]
			return [" or ".join(ways.map(func(way): return player.Pairs.name_of(way))) + (" (at tier 2)" if Content.MUTATIONS.has(ways[-1]) else ""), false])
		var names: Array = needs.map(func(need): return need[0] + (" (have it)" if need[1] and cell.count == 0 else ""))
		return [both.name, _sentence(both.text), ("At work, because you have " if cell.count > 0 else "Needs ") + " and ".join(names) + "."]
	if Content.FOUND.has(id):
		return [Content.FOUND[id].name, _sentence(Content.FOUND[id].text), "You have it, for this run. It takes up no place at the belt." if cell.count > 0 else "It lies at the end of a dungeon."]
	if player.world.progress.UPGRADES.has(id):
		var ware: Dictionary = player.world.progress.UPGRADES[id]
		var lent: int = player.lent.get(id, 0)
		if lent > 0:
			return [ware.name, _sentence(ware.text), "Level %d. %s for this run only: you traded a growth for it." % [cell.count, "It is yours" if lent == cell.count else "%d of it" % lent]]
		return [ware.name, _sentence(ware.text), ("Bought. It stays for every run." if cell.most == 1 else "Level %d of %d. The levels add up and stay for every run." % [cell.count, cell.most]) if cell.count > 0 else "Not bought yet. The potting bench sells it for seeds."]
	var relic: Dictionary = Content.CURSED.get(id, Content.RELICS.get(id))
	var cursed := "Cursed. " if Content.CURSED.has(id) else ""
	return [relic.name, _sentence(relic.text), cursed + ("You have 1, for this run. Relics work once: a second one turns into mulch." if cell.count > 0 else "Not found yet.")]


static func _sentence(text: String) -> String:
	return text.left(1).to_upper() + text.substr(1) + "."
