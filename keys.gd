extends RefCounted
## Which button does what, on the keyboard and mouse and on a pad. Every action has one button of each kind that can be
## changed; if another action had it, the two trade places. Menus keep their own: arrows, Enter, Esc, A and B always work.
## Buttons are written as text ("W", "mouse 1", "pad 0", "axis 5"), so that the settings file can be read by people.

const DEFAULTS := {
	"keys": {"up": "W", "down": "S", "left": "A", "right": "D", "shovel": "mouse 1", "spray": "mouse 2", "dash": "Space", "scoop": "E", "play_dead": "Shift",
		"use": "F", "throw": "Q", "drink": "C", "turn": "Ctrl", "turn_back": "Alt", "pause": "P"},
	"pad": {"walk": "left stick", "aim": "right stick", "shovel": "axis 5", "spray": "pad 10", "dash": "pad 0", "scoop": "pad 9", "play_dead": "axis 4",
		"use": "pad 2", "throw": "pad 3", "drink": "pad 1", "turn": "pad 14", "turn_back": "pad 13", "pause": "pad 6"},
}
const LATER := ["drink"]  # files from before 1.3 know nothing of it
## Work too, unless they were given to something else.
const SPARE := {"up": ["Up"], "down": ["Down"], "left": ["Left"], "right": ["Right"]}
## Nobody can change these.
const FIXED := {"pause": ["Escape"], "restart": ["R", "Enter", "pad 6"], "spin": ["Q", "pad 3"]}
const STICKS := {"walk": ["left", "right", "up", "down"], "aim": ["aim_left", "aim_right", "aim_up", "aim_down"]}
const DEADZONE := 0.25
## What menus answer to: [keyboard, pad].
const IN_MENUS := {"back": ["Esc", "B"], "restart": ["R", "Start"], "take": ["F", "X"], "spin": ["Q", "Y"], "scroll": ["↑ ↓", "D-pad"]}
const SHORT := {"Escape": "Esc", "Enter": "Enter", "Kp Enter": "Num Enter", "PageUp": "PgUp", "PageDown": "PgDn", "CapsLock": "Caps", "Backspace": "Back", "QuoteLeft": "`", "Minus": "-",
	"Equal": "=", "BracketLeft": "[", "BracketRight": "]", "Semicolon": ";", "Apostrophe": "'", "Comma": ",", "Period": ".", "Slash": "/", "BackSlash": "\\", "Up": "↑", "Down": "↓", "Left": "←", "Right": "→"}
const PAD_NAMES := ["A", "B", "X", "Y", "Back", "Guide", "Start", "L3", "R3", "LB", "RB", "D-pad ↑", "D-pad ↓", "D-pad ←", "D-pad →"]

static var chosen := DEFAULTS.duplicate(true)
static var _names := {}  # what the hints say, until something changes


## Tells the engine, once. The tests and every screen ask for it.
static func add() -> void:
	if not InputMap.has_action("left"):
		apply()


static func apply() -> void:
	_names.clear()
	var events := {}  # action -> its buttons
	for action: String in _actions():
		events[action] = []
	for action: String in chosen["keys"]:
		events[action].append(chosen["keys"][action])
	for action: String in SPARE:
		events[action].append_array(SPARE[action].filter(func(code): return code not in chosen["keys"].values()))
	for action: String in chosen.pad:
		if not STICKS.has(action):
			events[action].append(chosen.pad[action])
	for action: String in FIXED:
		events[action].append_array(FIXED[action])
	for action: String in events:
		if InputMap.has_action(action):
			InputMap.action_erase_events(action)
			Input.action_release(action)
		else:
			InputMap.add_action(action, DEADZONE)
		for code: String in events[action]:
			InputMap.action_add_event(action, _event(code))
	for what: String in STICKS:
		var across: int = JOY_AXIS_LEFT_X if chosen.pad[what] == "left stick" else JOY_AXIS_RIGHT_X
		for i in 4:
			var event := InputEventJoypadMotion.new()
			event.axis = across + i / 2
			event.axis_value = -1.0 if i % 2 == 0 else 1.0
			event.device = -1
			InputMap.action_add_event(STICKS[what][i], event)


static func _actions() -> Array:
	return DEFAULTS["keys"].keys() + FIXED.keys().filter(func(action): return not DEFAULTS["keys"].has(action)) + STICKS.aim


## Gives `action` this button. Returns the action that had it and now has the old one, or "".
static func put(side: String, action: String, code: String) -> String:
	var had: String = chosen[side][action]
	var other := ""
	for who: String in chosen[side]:
		if who != action and chosen[side][who] == code:
			chosen[side][who] = had
			other = who
	chosen[side][action] = code
	apply()
	return other


static func reset(side: String) -> void:
	chosen[side] = DEFAULTS[side].duplicate()
	apply()


## Takes what a settings file says. Anything odd in it, and that side stays as it was made.
static func take(saved: Variant) -> void:
	for side: String in DEFAULTS:
		chosen[side] = DEFAULTS[side].duplicate()
		if saved is not Dictionary or saved.get(side) is not Dictionary:
			continue
		var wanted := {}
		for action: String in DEFAULTS[side]:
			var code := str(saved[side].get(action, DEFAULTS[side][action]))
			wanted[action] = code if STICKS.has(action) and code in ["left stick", "right stick"] or not STICKS.has(action) and _event(code) != null and is_pad(code) == (side == "pad") else ""
		for action: String in LATER:  # its button may have another job by now: then it gets one that nobody has
			if not saved[side].has(action) and wanted.values().count(wanted[action]) > 1:
				wanted[action] = DEFAULTS[side].values().filter(func(code): return code not in wanted.values())[0]
		if "" not in wanted.values() and wanted.values().all(func(code): return wanted.values().count(code) == 1):
			chosen[side] = wanted
	apply()


static func is_pad(code: String) -> bool:
	return code.begins_with("pad ") or code.begins_with("axis ")


static func _event(code: String) -> InputEvent:  # null if there is no such button
	var event: InputEvent = null
	if code.begins_with("mouse "):
		event = InputEventMouseButton.new()
		event.button_index = int(code)
		if event.button_index not in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE, MOUSE_BUTTON_XBUTTON1, MOUSE_BUTTON_XBUTTON2]:
			return null
	elif code.begins_with("pad "):
		event = InputEventJoypadButton.new()
		event.button_index = int(code)
	elif code.begins_with("axis "):
		if int(code) not in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
			return null
		event = InputEventJoypadMotion.new()
		event.axis = int(code)
		event.axis_value = 1.0
	else:
		var key := OS.find_keycode_from_string(code)
		if key == KEY_NONE:
			return null
		event = InputEventKey.new()
		event.physical_keycode = key
	event.device = -1  # any keyboard, mouse or pad
	return event


## The button that was just pressed, in our words. "" for anything that can't be given to an action.
static func read(event: InputEvent) -> String:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode in [KEY_NONE, KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_META, KEY_PRINT, KEY_MENU]:
			return ""
		var code := OS.get_keycode_string(event.physical_keycode)
		return code if OS.find_keycode_from_string(code) == event.physical_keycode else ""
	if event is InputEventMouseButton and event.pressed and _event("mouse %d" % event.button_index) != null:
		return "mouse %d" % event.button_index
	if event is InputEventJoypadButton and event.pressed and event.button_index != JOY_BUTTON_GUIDE:
		return "pad %d" % event.button_index
	if event is InputEventJoypadMotion and event.axis_value > 0.6 and event.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		return "axis %d" % event.axis
	return ""


## What a hint says for an action: a word for a key cap, one letter for a round button, or the name of a drawing (mouse_...).
static func hint(action: String, pad: bool) -> String:
	var id := action + (" pad" if pad else "")
	if not _names.has(id):
		_names[id] = _hint(action, pad)
	return _names[id]


static func has(action: String) -> bool:
	return action in ["walk", "aim"] or IN_MENUS.has(action) or DEFAULTS["keys"].has(action)


static func _hint(action: String, pad: bool) -> String:
	if IN_MENUS.has(action):
		return IN_MENUS[action][int(pad)]
	if pad:
		if action == "turn" and [chosen.pad.turn, chosen.pad.turn_back] in [["pad 14", "pad 13"], ["pad 13", "pad 14"]]:
			return "D-pad"
		return say(chosen.pad[action])
	if action == "aim":
		return "mouse_move"
	if action == "walk":
		var four: Array = ["up", "left", "down", "right"].map(func(way): return say(chosen["keys"][way]))
		return "".join(four) if four.all(func(one): return one.length() == 1) else "%s …" % four[0]
	return say(chosen["keys"][action])


## A button's name, as short as it can be. Keys go by what is printed on them on this keyboard.
static func say(code: String) -> String:
	if code.ends_with(" stick"):
		return code[0].to_upper()
	if code.begins_with("mouse "):
		return {1: "mouse_left", 2: "mouse_right"}.get(int(code), "Mouse %d" % (int(code) if int(code) == 3 else int(code) - 4))
	if code.begins_with("axis "):
		return "LT" if int(code) == JOY_AXIS_TRIGGER_LEFT else "RT"
	if code.begins_with("pad "):
		return PAD_NAMES[int(code)] if int(code) in range(PAD_NAMES.size()) else "Pad %d" % int(code)
	var printed := OS.get_keycode_string(DisplayServer.keyboard_get_label_from_physical(OS.find_keycode_from_string(code))) if DisplayServer.get_name() != "headless" else code
	return SHORT.get(code if printed == "" else printed, code if printed == "" else printed).replace("Kp ", "Num ")
