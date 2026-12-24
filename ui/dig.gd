extends "res://ui/plank.gd"
## The way down. Left and right (or a click on the arrows) choose the strata; a locked one says whose key opens it.

signal dug

const Content := preload("res://content.gd")

var progress: RefCounted
var shown := 0  # the strata you look at; only an open one becomes the one you dig in
var arch := false  # with a picture of the shaft above the lid
var back := false  # a run is waiting, so there is nothing to choose
var _slide := 0.0


func _init(the_progress: RefCounted, text: String, box: Rect2, lean := 0.0, is_waiting := false) -> void:
	super(text, box, lean)
	progress = the_progress
	shown = progress.strata
	back = is_waiting
	arch = box.size.y > 200.0
	focus_exited.connect(func(): shown = progress.strata)


func is_open() -> bool:
	return shown < progress.open_strata()


## Which key is missing, in words.
func need() -> String:
	return "%s opens it" % Content.STRATA[shown - 1].key


## False at either end, so the arrows then move on to the next button.
func turn(step: int) -> bool:
	if back or shown + step < 0 or shown + step >= Content.STRATA.size():
		return false
	shown += step
	_slide = step
	Ink.sound("menu_move")
	if is_open():
		progress.strata = shown
		progress.save_file()
	return true


func _gui_input(event: InputEvent) -> void:
	var step := 0
	if event.is_action_pressed("ui_left"):
		step = -1
	elif event.is_action_pressed("ui_right"):
		step = 1
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		step = -1 if event.position.x < size.x * 0.2 else 1 if event.position.x > size.x * 0.8 else 0
	if step != 0 and turn(step):
		accept_event()


func _pressed() -> void:
	if back or is_open():
		super()
		dug.emit()
	else:
		Ink.sound("menu_refused")
		shudder = 1.0


func _process(delta: float) -> void:
	super(delta)
	_slide = move_toward(_slide, 0.0, delta * 5.0)


func _draw() -> void:
	var at := pose()
	draw_set_transform_matrix(at)
	var strata: Dictionary = Content.STRATA[shown]
	var lid := Rect2(-size / 2.0, size)
	if arch:
		lid = Rect2(-size.x / 2.0, size.y / 2.0 - 84.0, size.x, 84.0)
		var corner := Vector2(-135.0 + _slide * 30.0, -size.y / 2.0)
		Ink.draw(self, "shaft_" + strata.boss, corner, 1.0, Color.WHITE if is_open() else Color(0.55, 0.5, 0.55))
		if not is_open():
			Ink.draw(self, "boards", corner)
			Ink.draw(self, "lock", corner + Vector2(100, 92), 1.2)
	var below: String = "" if back else strata.name if is_open() else need()
	coffin(lid, label if is_open() else strata.name, below)
	if back:
		return
	var color := Ink.INK.lerp(Ink.BONE, lit)
	var y := lid.get_center().y + 11.0
	if shown > 0:
		Ink.write(self, "‹", Vector2(lid.position.x + 24.0 - _slide * minf(0.0, _slide) * 8.0, y), 40, color)
	if shown < Content.STRATA.size() - 1:
		Ink.write(self, "›", Vector2(lid.end.x - 38.0 + _slide * maxf(0.0, _slide) * 8.0, y), 40, color)
	if not is_open() and not arch:
		Ink.draw(self, "lock", Vector2(lid.end.x - 14.0, lid.position.y - 18.0), 0.7)
