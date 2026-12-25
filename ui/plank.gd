extends BaseButton
## A coffin lid to press. The other buttons build on it: whatever the mouse is over is also what the keys have chosen.

const Ink := preload("res://ui/ink.gd")

var label := ""
var below := ""  # a second, smaller line
var tilt := 0.0
var lit := 0.0  # 0..1: how chosen it is
var kick := 0.0  # jumps to 1 when pressed, then fades
var shudder := 0.0  # the same, for "no"
var _seen := false  # not while its screen is still opening
var twin := false  # of another board than its neighbours
var fresh := Callable()  # counts what is new behind it
var finger := Color.WHITE  # dark where the coffin lies on paper


func _init(text := "", box := Rect2(), lean := 0.0) -> void:
	label = text
	position = box.position
	size = box.size
	tilt = lean
	focus_mode = Control.FOCUS_ALL
	mouse_entered.connect(grab_focus)
	button_down.connect(func(): kick = 1.0)
	focus_entered.connect(func(): if _seen: Ink.sound("menu_move"))


## Every other one is cut from another board or sheet, so that no two next to each other have the same stains.
func _ready() -> void:
	for before in get_parent().get_children().slice(0, get_index()):
		twin = twin != (before.get_script() == get_script())


func _pressed() -> void:
	Ink.sound("menu_confirm")


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_seen = true
	lit = move_toward(lit, 1.0 if has_focus() else 0.0, delta * 8.0)
	kick = move_toward(kick, 0.0, delta * 4.0)
	shudder = move_toward(shudder, 0.0, delta * 2.5)
	queue_redraw()


## Leans, grows when chosen, shrinks when pressed and shudders when refused. Draws around its own middle.
func pose() -> Transform2D:
	var grown := 1.0 + 0.06 * lit - 0.08 * kick
	return Transform2D(tilt + shudder * sin(shudder * 40.0) * 0.05, Vector2.ONE * grown, 0.0, size / 2.0)


func _draw() -> void:
	draw_set_transform_matrix(pose())
	coffin(Rect2(-size / 2.0, size), label, below)
	ticket(pose(), size / 2.0 * Vector2(1, -1) + Vector2(11, 9))


## How much is new, on a red ticket in the corner.
func ticket(base: Transform2D, corner: Vector2) -> void:
	if fresh.is_valid() and fresh.call() > 0:
		draw_set_transform_matrix(base * Transform2D(0.12, corner))
		Ink.draw(self, "x_treat_new", Vector2(-33, -17))
		Ink.write_middle(self, "%d new" % fresh.call(), Vector2(3, 6), 18, Ink.BONE)


func other(id: String) -> String:
	return id + "_2" if twin else id


## The lid, its writing, and the bony finger that shows it is the chosen one.
func coffin(box: Rect2, text: String, second := "") -> void:
	Ink.strip(self, other("coffin_plain"), box, 62)
	if lit > 0.0:
		Ink.strip(self, "coffin_lit", box, 62, Color(1, 1, 1, lit))
		Ink.draw(self, "hand", box.position + Vector2(-116.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, box.size.y / 2.0 - 32.0), 0.85, Color(finger, lit))
	var color := Ink.WRITTEN.lerp(Ink.BONE, lit)
	var middle := box.get_center() + Vector2(box.size.x * 0.02, 0)
	var high := int(box.size.y * (0.46 if second == "" else 0.34))
	var free := box.size.x - (76.0 if second == "" else 104.0)
	Ink.write_middle(self, text, middle + Vector2(0, high * 0.28 if second == "" else -high * 0.16), Ink.fitting(text, free, high), color)
	if second != "":
		Ink.write_middle(self, second, middle + Vector2(0, box.size.y * 0.22), Ink.fitting(second, free, 18), color)
