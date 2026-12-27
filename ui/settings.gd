extends RefCounted
## What you can set, kept in a small file of its own. The presets only make the picture less work; the game stays the same.

const Keys := preload("res://keys.gd")
const Ledger := preload("res://ledger.gd")

const FILE := "user://settings.json"
const DEFAULTS := {"graphics": "high", "resolution": 1.0, "engine": "opengl", "card": "", "screen": "window", "monitor": 0, "frames": 0, "vsync": true, "brightness": 1.0, "fps": false,
	"output": "Default", "Master": 1.0, "Music": 0.8, "Effects": 0.8, "Surroundings": 0.8, "Menus": 0.8, "quiet_away": false, "shake": 1.0, "play_dead": "hold", "scoop": "hold", "spray": "hold", "swing": "mouse", "pause_away": true, "updates": true}
## What can be picked one after the other, with what the page calls it.
const CHOICES := {
	"graphics": {"low": "Low", "medium": "Medium", "high": "High"},
	"engine": {"opengl": "OpenGL", "dx11": "DirectX 11", "dx12": "DirectX 12", "vulkan": "Vulkan"},
	"screen": {"window": "Window", "borderless": "Fullscreen, borderless", "exclusive": "Fullscreen, exclusive"},
	"frames": {30: "30 a second", 60: "60 a second", 120: "120 a second", 0: "No limit"},
	"play_dead": {"hold": "hold the button", "press": "press once"},
	"scoop": {"hold": "hold the button", "press": "press once"},
	"spray": {"hold": "hold the button", "press": "press once"},
	"swing": {"mouse": "At the mouse", "walk": "The way he walks"},
}
const RANGES := {"resolution": [0.4, 1.0], "brightness": [0.6, 1.6], "Master": [0.0, 1.0], "Music": [0.0, 1.0], "Effects": [0.0, 1.0], "Surroundings": [0.0, 1.0], "Menus": [0.0, 1.0], "shake": [0.0, 1.0]}
## How much of the picture is worth drawing. `resolution` is where the slider goes when the preset is picked; `glows` is how many
## lights may shine besides the lantern; `small` takes the characters from art/small. The two paints are described in their shaders.
const PRESETS := {
	"low": {"resolution": 0.55, "page": 0, "ground": 0, "glows": 0, "small": true},
	"medium": {"resolution": 0.75, "page": 1, "ground": 1, "glows": 4, "small": false},
	"high": {"resolution": 1.0, "page": 2, "ground": 2, "glows": 1000, "small": false},
}
const BUSES := ["Master", "Music", "Effects", "Surroundings", "Menus"]
const MODES := {"window": DisplayServer.WINDOW_MODE_WINDOWED, "borderless": DisplayServer.WINDOW_MODE_FULLSCREEN, "exclusive": DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN}

static var path := ""  # empty: nothing is read or written (the tests start like that; the title opens FILE)
static var now := DEFAULTS.duplicate()
static var failed := ""  # the graphics engine that did not start last time
static var chip := 0  # which card the engine was told to take, counted its way
static var _shown := {}  # what the window was last told
static var _cards := []
static var _asked_cards := false
static var _unread := false  # another program had its hands on the file: nothing is written over it before it has been read
static var _since := {}  # what he has changed all the same: it goes on top once it has been read
static var _trying := ""  # the engine we are about to start again with, until its first pictures are there


static func open(file: String) -> void:
	path = file
	now = DEFAULTS.duplicate()
	_unread = false
	_since = {}
	var saved: Variant = null
	if path != "" and Ledger.is_there(path):
		saved = Ledger.read(path)
		_unread = Ledger.shut
	if saved is Dictionary:
		if saved.has("volume") or saved.has("fullscreen"):  # from before Dec 24
			saved = {"screen": "borderless" if saved.get("fullscreen") == true else "window", "shake": 1.0 if saved.get("shake", true) == true else 0.0}.merged(saved.get("volume", {}))
		if saved.has("Effects"):  # these two were a part of it before
			saved = saved.merged({"Surroundings": saved.Effects, "Menus": saved.Effects})
		for what: String in now:
			if saved.has(what):
				_take(what, saved[what])
	chip = int(saved.chip) if saved is Dictionary and saved.get("chip") is float else 0
	_trying = str(saved.get("trying", "")) if saved is Dictionary else ""
	var buttons: Variant = saved.get("buttons") if saved is Dictionary else null
	if buttons is Dictionary and not saved.has("alt") and buttons.get("keys") is Dictionary and buttons["keys"].get("turn_back") == "C" and "Alt" not in buttons["keys"].values():
		buttons["keys"].turn_back = "Alt"  # C was only what it began with, until Dec 24
	Keys.take(buttons)
	apply()


## Changes one thing, now and for good.
static func change(what: String, value: Variant) -> void:
	_choose(what, value)
	if _unread:
		_since.erase(what)  # the latest comes last
		_since[what] = value
	apply()
	save_file()


static func _choose(what: String, value: Variant) -> void:
	_take(what, value)
	if what == "graphics":
		now.resolution = PRESETS[now.graphics].resolution


static func _take(what: String, value: Variant) -> void:
	if CHOICES.has(what):
		if value is float:  # JSON knows no other numbers
			value = int(value)
		if CHOICES[what].has(value):
			now[what] = value
	elif RANGES.has(what):
		if value is float or value is int:
			now[what] = clampf(snappedf(value, 0.05), RANGES[what][0], RANGES[what][1])
	elif what == "monitor":
		if value is float or value is int:
			now.monitor = int(value)
	elif value is String and now[what] is String or value is bool and now[what] is bool:
		now[what] = value


static func preset(what: String) -> Variant:
	return PRESETS[now.graphics][what]


static func save_file() -> void:
	if _unread and Ledger.is_free(path):
		var since := _since
		open(path)
		for what: String in since:
			_choose(what, since[what])
		apply()
	if path != "" and not _unread:
		Ledger.write(path, JSON.stringify(now.merged({"buttons": Keys.chosen, "chip": chip, "trying": _trying, "alt": true}), "\t"))


static func apply() -> void:
	_tell_window()
	Engine.max_fps = now.frames
	var output: String = now.output if now.output in AudioServer.get_output_device_list() else "Default"  # it may be unplugged today
	if AudioServer.output_device != output:
		AudioServer.output_device = output
	for bus: String in BUSES:
		var index := AudioServer.get_bus_index(bus)
		if index >= 0:
			AudioServer.set_bus_volume_linear(index, now[bus])
			AudioServer.set_bus_mute(index, now[bus] == 0.0)
	var tree := Engine.get_main_loop() as SceneTree
	if tree != null:
		tree.call_group("picture", "adopt")
		if path != "" and not _shown.has("watch"):
			_shown.watch = load("res://ui/watch.gd").new()
			tree.root.add_child.call_deferred(_shown.watch)


## Only says what has changed: every order makes the window flicker.
static func _tell_window() -> void:
	if now.vsync != _shown.get("vsync", true):
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if now.vsync else DisplayServer.VSYNC_DISABLED)
	_shown.vsync = now.vsync
	var mode := DisplayServer.window_get_mode()
	var filled := mode in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	var moving: bool = now.monitor in range(DisplayServer.get_screen_count()) and now.monitor != DisplayServer.window_get_current_screen() and now.monitor != _shown.get("monitor", 0)
	if moving:
		if filled:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			mode = DisplayServer.WINDOW_MODE_WINDOWED
			filled = false
		DisplayServer.window_set_current_screen(now.monitor)
	_shown.monitor = now.monitor
	if mode != MODES[now.screen] and (filled or now.screen != "window"):  # a maximised window is a window too
		DisplayServer.window_set_mode(MODES[now.screen])


# ---------------------------------------------------------------- which engine draws, and on which card

## The engine that is drawing now, or "" without a window.
static func engine() -> String:
	return {"opengl3": "opengl", "opengl3_angle": "dx11", "d3d12": "dx12", "vulkan": "vulkan"}.get(RenderingServer.get_current_rendering_driver_name(), "") if DisplayServer.get_name() != "headless" else ""


## The graphics cards in this PC, by name.
static func cards() -> Array:
	if not _asked_cards and OS.get_name() == "Windows":
		var said := []
		_asked_cards = 0 == OS.execute("reg", ["query", "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Class\\{4d36e968-e325-11ce-bfc1-08002be10318}", "/s", "/v", "DriverDesc"], said)
		for line: String in "".join(said).split("\n"):
			var name := line.get_slice("REG_SZ", 1).strip_edges()
			if "REG_SZ" in line and name not in _cards and ["nvidia", "geforce", "amd", "radeon", "intel", "qualcomm", "adreno"].any(func(maker): return maker in name.to_lower()):
				_cards.append(name)
	return _cards


## Only the two newer engines can be told which card to take.
static func can_pick_card() -> bool:
	return now.engine in ["dx12", "vulkan"]


static func pick_card(name: String) -> void:
	now.card = name
	chip = 0
	if name != "" and not can_pick_card():
		now.engine = "dx12"
	save_file()


static func pick_engine(what: String) -> void:
	now.engine = what
	failed = ""
	if not can_pick_card():
		now.card = ""
	save_file()


## Whether something was picked that only a fresh start can bring.
static func needs_restart() -> bool:
	return engine() != "" and (now.engine != engine() or now.card != "" and now.card != RenderingServer.get_video_adapter_name())


## At the start of the game. The game always comes up with OpenGL first; if another engine was picked it starts again with that.
## True if it does: whoever asks has to stop there. If that engine never got as far as a picture, OpenGL it is.
static func starts_again() -> bool:
	if engine() == "" or path == "":
		return false
	var told := "engine" in OS.get_cmdline_user_args()
	if engine() == "opengl" and not told:
		if _trying != "":
			failed = _trying
			_trying = ""
			now.engine = "opengl"
			now.card = ""
			save_file()
		elif now.engine != "opengl":
			restart()
			return true
	elif told and now.card != "" and now.card != RenderingServer.get_video_adapter_name():  # the engines count the cards their own way
		chip += 1
		if chip < cards().size():
			restart()
			return true
		chip = 0
		now.card = ""
		save_file()
	return false


static func restart() -> void:
	_trying = now.engine
	save_file()
	OS.create_instance(_line())
	(Engine.get_main_loop() as SceneTree).quit()


static func _line() -> PackedStringArray:
	var line := PackedStringArray()
	if OS.has_feature("editor"):
		line.append_array(["--path", ProjectSettings.globalize_path("res://").trim_suffix("/")])
	line.append_array(["--rendering-method", "mobile" if can_pick_card() else "gl_compatibility", "--rendering-driver", {"opengl": "opengl3", "dx11": "opengl3_angle", "dx12": "d3d12", "vulkan": "vulkan"}[now.engine]])
	if now.card != "":
		line.append_array(["--gpu-index", str(chip)])
	if AudioServer.get_driver_name() == "Dummy":  # what was silent stays silent
		line.append_array(["--audio-driver", "Dummy"])
	line.append_array(["--", "engine"])
	return line


## The first pictures are on the screen: this engine works.
static func it_works() -> void:
	if _trying != "":
		_trying = ""
		save_file()
