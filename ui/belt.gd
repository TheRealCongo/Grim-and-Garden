extends Control
## Six loops on his belt, and all of them taken: one relic goes back into the ground for the new one, or that stays where it lies.
## Everything else stands still meanwhile.

signal chose(id: String)  # what goes back, or "" for nothing

const Ink := preload("res://ui/ink.gd")
const Content := preload("res://content.gd")
const Plank := preload("res://ui/plank.gd")
const Slip := preload("res://ui/relic_slip.gd")

const READY_AFTER := 0.45  # you came here with a finger on a button

var slips: Array[Plank] = []
var leave: Plank
var clock := 0.0
var _new := ""


func _init(id: String, player: Node2D) -> void:
	_new = id
	var held: Array = player.relics.slice(0, player.LOOPS)
	for i in held.size():
		var kept: Array = player.relics.filter(func(other): return other != held[i])
		var slip := Slip.new(held[i], Rect2(64.0 + i % 3 * 390.0, 300.0 + i / 3 * 146.0, 372.0, 132.0), [-0.008, 0.006, -0.004][i % 3], str(i + 1), player.changes(player.grown(), kept + [id]), held[i] == "dandelion" and player.dandelion_used)
		slip.pressed.connect(_answer.bind(held[i]))
		slips.append(slip)
	leave = Plank.new("Leave it lying", Rect2(480.0, 612.0, 320.0, 62.0))
	leave.pressed.connect(_answer.bind(""))


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for slip in slips:
		add_child(slip)
	add_child(leave)
	leave.grab_focus()
	Ink.sound("page_turn", 0.8)


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		_answer("")
	elif event is InputEventKey and event.pressed and not event.echo:
		var which: int = event.physical_keycode - KEY_1
		if which >= 0 and which < slips.size():
			get_viewport().set_input_as_handled()
			slips[which].grab_focus()
			_answer(slips[which].id)


func _answer(id: String) -> void:
	if clock >= READY_AFTER:
		clock = -INF
		chose.emit(id)


func _process(delta: float) -> void:
	clock += delta
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.06, 0.04, 0.78 * clampf(clock / 0.25, 0.0, 1.0) if clock > 0.0 else 0.78))
	Ink.poster(self, "Your belt is full", Vector2(640, 72), 46, Ink.BONE, true)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	var cursed := Content.CURSED.has(_new)
	var about: Dictionary = (Content.CURSED if cursed else Content.RELICS)[_new]
	Ink.card(self, Rect2(374, 84, 532, 166))
	Ink.icon(self, _new, Vector2(448, 167), 84.0)
	Ink.write(self, about.name, Vector2(504, 144), Ink.fitting(about.name, 360.0, 28), Ink.BLOOD if cursed else Ink.INK)
	draw_multiline_string(Ink.plain, Vector2(504, 170), about.text.left(1).to_upper() + about.text.substr(1) + ".", HORIZONTAL_ALIGNMENT_LEFT, 366.0, 19, -1, Ink.INK)
	Ink.write_middle(self, "Six loops, six relics. Which one goes back into the ground for it? It stays there.", Vector2(640, 274), 21, Ink.PALE)
