extends Control
## Before something on him goes: the old growth and the new one side by side, and a plain question. Whatever button or key has brought him here
## answers nothing, not even when it is pressed twice.

signal answered(yes: bool)

const Ink := preload("res://ui/ink.gd")
const Content := preload("res://content.gd")
const Plank := preload("res://ui/plank.gd")

const READY_AFTER := 0.4  # since what could answer was let go

var keep: Plank
var replace: Plank
var old := ""
var new := ""
var tier := 1
var clock := 0.0
var _then := ""
var _meant := false  # the press began when it was time to answer


func _init(from: String, to: String, at_tier: int, then: String) -> void:
	old = from
	new = to
	tier = at_tier
	_then = then
	var gone: String = Content.MUTATIONS[old].name
	keep = Plank.new("Keep " + gone, Rect2(236.0, 610.0, 380.0, 66.0))
	replace = Plank.new("Replace it", Rect2(724.0, 610.0, 300.0, 66.0))
	for plank: Plank in [keep, replace]:
		plank.button_down.connect(func(): _meant = is_ready())
		plank.pressed.connect(_answer.bind(plank == replace))


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	add_child(keep)
	add_child(replace)
	for plank: Plank in [keep, replace]:
		for side in [SIDE_TOP, SIDE_BOTTOM]:
			plank.set_focus_neighbor(side, NodePath("."))
	keep.focus_neighbor_left = keep.get_path_to(replace)
	replace.focus_neighbor_right = replace.get_path_to(keep)
	keep.grab_focus()


func is_ready() -> bool:
	return clock >= READY_AFTER


func _answer(yes: bool) -> void:
	if _meant:
		_meant = false
		answered.emit(yes)


func _process(delta: float) -> void:
	if clock < READY_AFTER:
		clock = 0.0 if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) else clock + delta
	queue_redraw()


func _draw() -> void:
	Ink.poster(self, "Replace %s?" % Content.MUTATIONS[old].name, Vector2(640, 72), 46, Ink.BONE, true)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Ink.write_middle(self, "Both grow %s, and there is room for one." % Content.PLACES[Content.MUTATIONS[old].place].to_lower(), Vector2(640, 112), 22, Ink.PALE)
	_paper(Rect2(236, 134, 380, 400), "You have", old, false)
	_paper(Rect2(664, 134, 380, 400), "Instead of it", new, true)
	Ink.write_middle(self, "%s keeps the tier. %s is gone.%s" % [Content.MUTATIONS[new].name, Content.MUTATIONS[old].name, "" if _then == "" else " " + _then + "."], Vector2(640, 570), 21, Ink.BONE)


func _paper(box: Rect2, heading: String, id: String, is_new: bool) -> void:
	Ink.card(self, box)
	var middle := box.get_center().x
	var top := box.position.y
	Ink.write_middle(self, heading, Vector2(middle, top + 58), 24, Ink.LEAF if is_new else Ink.BLOOD)
	Ink.icon(self, id, Vector2(middle, top + 138), 124.0)
	var info: Dictionary = Content.MUTATIONS[id]
	Ink.write_middle(self, info.name, Vector2(middle, top + 234), Ink.fitting(info.name, 310.0, 32))
	Ink.write_middle(self, "Tier %d of 3" % tier, Vector2(middle, top + 262), 20, Color(Ink.INK, 0.8))
	var text := Content.does(id, tier)
	Ink.write_column(self, text.left(1).to_upper() + text.substr(1) + ".", Vector2(middle, top + 294), 310.0, 21)
