extends Node
## For trying the models on another PC: one cave of the first world, today's drawing and the models in turn, and what each of them
## costs. Nothing in here is in a release. It has its own save folder, asks no server and sends nothing. As a build (the preset
## "Cave"), or from the project: Godot --path <project> res://dev/cave/cave.tscn. There override.cfg sees to the save folder.

const Settings := preload("res://ui/settings.gd")
const Level := preload("res://level.gd")
const Report := preload("res://ui/report.gd")
const Models := preload("res://world3d/view3d.gd")
const SEED := 11
const NOTES := "cave numbers.txt"
const OWN := "Grim and Garden cave test"
const TOUR := [["old", "low"], ["new", "low"], ["old", "medium"], ["new", "medium"], ["old", "high"], ["new", "high"]]
const TRIALS := [{}, {"casts": true}, {"casts": false}, {"edges": Viewport.MSAA_4X}, {"edges": Viewport.MSAA_DISABLED}, {"sharp": 1.15}]  # what each saves, on Low and on High
const SETTLE := 2.0  # seconds that do not count after something was changed
const LONG := 5.0  # seconds for each part of the tour
const KEYS := "F5  these numbers on/off\nF6  today's drawing / the models\nF7  Low / Medium / High\nF8  measure all six: 1 minute, hands off\nF9  next graphics card or renderer"

var kind := "new"
var world: Node2D
var board := Label.new()
var times: Array[float] = []
var chip: Array[float] = []
var each := {}  # picture -> what the card needs for it alone
var since := 0.0
var last := 0
var tour := -1
var parts := TOUR
var tour_turn := 0.0
var wrote := ""
var busy := false
var size_of := 0.0  # how high the stage is, and how many cells are new, all frames together
var painted := 0.0
var crowd := []  # who walks
var turnips_near := 0


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	if OS.get_user_data_dir().get_file() != OWN:  # override.cfg is missing: then rather nothing at all
		OS.alert("The cave has no save folder of its own here. Is override.cfg missing?")
		get_tree().quit(1)
		return
	Report.address = ""
	Report.dev = false
	Settings.open(Settings.FILE)
	Settings.now.updates = false
	Settings.now.pause_away = false
	if Settings.starts_again():
		return
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)
	board.position = Vector2(14, 176)
	board.add_theme_font_size_override("font_size", 14)
	board.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.05))
	board.add_theme_constant_override("outline_size", 8)
	layer.add_child(board)
	if "tour" in OS.get_cmdline_user_args():  # for a check without hands
		_tour(0)
	else:
		await dig()
	if "cards" in OS.get_cmdline_user_args():
		await get_tree().create_timer(9.0).timeout
		_note()
		if "card1" in OS.get_cmdline_user_args():
			get_tree().quit()
		else:
			_next_card()


## The cave from the start, or from where he stands now.
func dig(at := Vector2.INF) -> void:
	busy = true
	if is_instance_valid(world):
		world.free()
	Input.flush_buffered_events()
	world = load("res://world.tscn").instantiate()
	if kind == "old":
		world.get_node("View").set_script(load("res://view.gd"))
	world.progress.path = ""  # nothing is kept
	get_tree().paused = false
	get_tree().root.add_child.call_deferred(world)
	await world.ready
	get_tree().current_scene = world
	world.start(SEED)
	if at != Vector2.INF:
		world.player.position = at
	busy = false
	_forget()


func _forget() -> void:
	times.clear()
	chip.clear()
	each.clear()
	size_of = 0.0
	painted = 0.0
	since = 0.0


func _process(delta: float) -> void:
	if busy or world == null:
		return
	if not is_instance_valid(world) or get_tree().current_scene != world:  # he went to the title: there is none here
		if get_tree().current_scene != null and get_tree().current_scene != world:
			get_tree().current_scene.queue_free()
		dig()
		return
	var now := Time.get_ticks_usec()
	since += delta
	if since > SETTLE and not get_tree().paused:
		times.append((now - last) / 1000.0)
		var sum := 0.0
		var pictures := _pictures()
		for name: String in pictures:
			RenderingServer.viewport_set_measure_render_time(pictures[name], true)
			var its := RenderingServer.viewport_get_measured_render_time_gpu(pictures[name])
			each.get_or_add(name, []).append(its)
			sum += its
		chip.append(sum)
		if kind == "new":
			size_of += world.view.stage.size.y
			painted += world.view.keep._fresh.size()
	last = now
	if Engine.get_process_frames() % 20 == 0:
		board.text = "%s\n\n%s\n\n%s" % [_line().replace(" | ", "\n").replace(", slowest", "\n    slowest").replace(", the slowest", "\n    the slowest"), "Measuring, %d of %d. Hands off, please." % [tour + 1, parts.size()] if tour >= 0 else "Written to\n" + wrote if wrote != "" else "", KEYS]
	for i in crowd.size():  # they walk in small circles
		crowd[i].position += Vector2.from_angle(since * 1.5 + i) * 60.0 * delta
	if tour >= 0:
		world.player.hp = world.player.max_hp()
		tour_turn += delta
		if tour_turn > 1.5:
			tour_turn = 0.0
			Input.action_press("turn")
		elif tour_turn > 0.2:
			Input.action_release("turn")
		if since > SETTLE + LONG:
			_note()
			_tour(tour + 1)


## Every picture that is painted for a frame: the window, the smaller one of Low and Medium, and the room with the models.
func _pictures() -> Dictionary:
	var all := {"window": get_tree().root.get_viewport_rid()}
	for one: SubViewport in world.find_children("*", "SubViewport", true, false):
		if one.render_target_update_mode == SubViewport.UPDATE_ALWAYS:
			all["shadows" if one is Models.Stage.Shadows else "kept" if one is Models.Keep else "bodies" if one is Models.Stage else "smaller picture"] = one.get_viewport_rid()
	return all


func _line() -> String:
	var a := times.duplicate()
	var b := chip.duplicate()
	a.sort()
	b.sort()
	var count := a.size()
	var alone := []
	for name: String in each:
		each[name].sort()
		alone.append("%s %.1f" % [name, each[name][each[name].size() / 2]])
	var size := get_tree().root.size
	return "%s | %s | %d x %d | %s | %s | %s" % [RenderingServer.get_video_adapter_name(), Settings.CHOICES.engine.get(Settings.engine(), "?"), size.x, size.y,
		Settings.CHOICES.graphics[Settings.now.graphics], ("the models" + (" " + str(Models.trial) if Models.trial else "")) if kind == "new" else "today's drawing",
		"..." if count < 30 else "a frame takes %.1f ms in the middle, the slowest 1 %% from %.1f ms | the card works %.1f ms, slowest 1 %% from %.1f ms (%s) | %d frames%s" % [a[count / 2], a[count * 99 / 100], b[count / 2], b[count * 99 / 100], "%d turnips%s; " % [turnips_near, ", built-in chip" if Models.built_in else ""] + ", ".join(alone) + (", %.1f new cells a frame, stage %d high" % [painted / count, size_of / count] if kind == "new" and count > 0 else ""), count, " | held to the screen's own pace" if Settings.now.vsync else ""]]


## Beside the game, or in the folder of the project; in the save folder if nothing may be written there.
func _note() -> void:
	if times.size() < 60:
		return
	for folder: String in [OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://"), "user://"]:
		var path := folder.path_join(NOTES)
		var file := FileAccess.open(path, FileAccess.READ_WRITE if FileAccess.file_exists(path) else FileAccess.WRITE)
		if file == null:
			continue
		if file.get_length() == 0:
			file.store_line("Processor: %s, %d threads. Windows %s." % [OS.get_processor_name(), OS.get_processor_count(), OS.get_version()])
		file.seek_end()
		file.store_line("%s | %s%s" % [Time.get_datetime_string_from_system(false, true), "measured: " if tour >= 0 else "played: ", _line()])
		file.close()
		wrote = ProjectSettings.globalize_path(path)
		return


## Both drawings with all three presets at the same place, the view turning, as fast as the card can.
func _tour(which: int) -> void:
	tour = which
	Input.action_release("turn")
	if "trials" in OS.get_cmdline_user_args():
		parts = []
		for preset in (["high"] if "high" in OS.get_cmdline_user_args() else ["low"]):
			for trial in TRIALS:
				parts.append(["new", preset, trial])
	Models.trial = parts[which][2] if which < parts.size() and parts[which].size() > 2 else {}
	if which >= parts.size():
		tour = -1
		board.visible = true  # it says where the numbers are
		Settings.change("vsync", true)
		_forget()
		if "tour" in OS.get_cmdline_user_args():
			get_tree().quit()
		return
	kind = parts[which][0]
	Settings.change("vsync", false)
	Settings.change("graphics", parts[which][1])
	if world == null:
		await dig()
		await get_tree().process_frame
	await dig(_camp())
	if "thirty" in OS.get_cmdline_user_args():
		while world.enemies.filter(func(enemy): return enemy.kind == "turnip").size() < 30:
			world.spawn("turnip", world.player.position)
	if "crowd" in OS.get_cmdline_user_args():  # every turnip there is comes to him: 20 with this seed, 30 with the word "thirty"
		var turnips: Array = world.enemies.filter(func(enemy): return enemy.kind == "turnip").slice(0, 30)
		for i in turnips.size():
			turnips[i].position = world.player.position + Vector2.from_angle(i * 2.4) * (50.0 + 38.0 * sqrt(i))
	turnips_near = world.enemies.filter(func(enemy): return enemy.kind == "turnip" and enemy.position.distance_to(world.player.position) < 420.0).size()
	crowd = world.enemies.filter(func(enemy): return enemy.position.distance_to(world.player.position) < 420.0) if "march" in OS.get_cmdline_user_args() else []
	for enemy in world.enemies:  # nobody disturbs
		enemy.set_physics_process(false)


func _camp() -> Vector2:
	for place in world.level.places:
		if place.type == "loot":
			return place.pos + Vector2(70, 70)
	return Vector2.INF


func _input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo or busy or world == null or tour >= 0:
		return
	match event.physical_keycode:
		KEY_F5:
			board.visible = not board.visible
		KEY_F6:
			_note()
			kind = "old" if kind == "new" else "new"
			dig(world.player.position)
		KEY_F7:
			_note()
			Settings.change("graphics", {"low": "medium", "medium": "high", "high": "low"}[Settings.now.graphics])
			_forget()
		KEY_F8:
			_note()
			_tour(0)
		KEY_F9:
			_note()
			_next_card()


## OpenGL on the card Windows chooses, then Vulkan on the first and on the second card, and round again. The program starts anew
## for that. The cards go by their number: Windows and the drivers do not always call them the same.
func _next_card() -> void:
	var said := OS.get_cmdline_user_args()
	var next := 0 if "card0" not in said and "card1" not in said else 1 if "card0" in said else -1
	var line := PackedStringArray(["--path", ProjectSettings.globalize_path("res://").trim_suffix("/"), scene_file_path] if OS.has_feature("editor") else [])
	line.append_array(["--rendering-method", "gl_compatibility", "--rendering-driver", "opengl3"] if next < 0 else ["--rendering-method", "mobile", "--rendering-driver", "vulkan", "--gpu-index", str(next)])
	if AudioServer.get_driver_name() == "Dummy":  # what was silent stays silent
		line.append_array(["--audio-driver", "Dummy"])
	line.append_array(["--", "engine"] + ([] if next < 0 else ["card%d" % next]))
	if "cards" in said:  # for a check without hands
		line.append("cards")
	OS.create_instance(line)
	get_tree().quit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and world != null and not busy:
		_note()
