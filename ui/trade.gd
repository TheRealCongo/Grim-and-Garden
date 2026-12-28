extends Control
## The trade at the end of a dungeon: one tier of a growth for one ware from the bench. He sees both sides before he agrees, and may keep
## what he has. Everything else stands still meanwhile. What may be given and had, the rules say, not this screen.

signal chose(growth: String, ware: String)  # both "" if he keeps what he has

const Ink := preload("res://ui/ink.gd")
const Content := preload("res://content.gd")
const Plank := preload("res://ui/plank.gd")
const Slip := preload("res://ui/trade_slip.gd")

const READY_AFTER := 0.45  # you came here with a finger on a button

var gives: Array[Slip] = []
var gets: Array[Slip] = []
var shake: Plank
var keep: Plank
var clock := 0.0
var _growths: Array
var _wares: Array
var _missing := ""  # what he has yet to choose, once he has tried without


## `growths`: [{id, tier, used: nobody wants it, ends: [the pairs that go with it, by name]}]. `wares`: [{id, up: "2 levels up", text}].
func _init(growths: Array, wares: Array) -> void:
	_growths = growths
	_wares = wares
	for i in growths.size():
		var one: Dictionary = growths[i]
		var says := "from tier %d to tier %d" % [one.tier, one.tier - 1] if one.tier > 1 else "all of it"
		var ends: Array = one.get("ends", [])
		var slip := Slip.new(one.id, Content.MUTATIONS[one.id].name, "Used up. Nobody wants it." if one.get("used", false) else says, "" if ends.is_empty() else "ends " + " and ".join(ends),
			false, Rect2(56.0 + i % 2 * 358.0, 142.0 + i / 2 * 77.0, 338.0, 70.0), [-0.006, 0.005, 0.004, -0.005][i % 4], one.get("used", false))
		slip.pressed.connect(_put.bind(slip, gives))
		gives.append(slip)
	for i in wares.size():
		var one: Dictionary = wares[i]
		var text: String = one.text
		var slip := Slip.new(one.id, one.name, "%s: %s." % [one.up.left(1).to_upper() + one.up.substr(1), text], "", true, Rect2(808.0, 142.0 + i * 128.0, 416.0, 114.0), [0.007, -0.006, 0.005][i % 3])
		slip.pressed.connect(_put.bind(slip, gets))
		gets.append(slip)
	keep = Plank.new("Keep what you have", Rect2(240.0, 654.0, 320.0, 56.0), -0.006)
	keep.pressed.connect(_leave)
	shake = Plank.new("Shake on it", Rect2(720.0, 654.0, 310.0, 56.0), 0.008)
	shake.pressed.connect(_agree)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for button: Plank in gives + gets + [keep, shake]:
		add_child(button)
	for side: Array in [[gives, keep, 2], [gets, shake, 1]]:  # up and down between what he picks and the button below it, however few there are
		var slips: Array = side[0]
		if not slips.is_empty():
			side[1].focus_neighbor_top = side[1].get_path_to(slips[-1])
			for slip: Slip in slips.slice(-side[2]):
				slip.focus_neighbor_bottom = slip.get_path_to(side[1])
	keep.focus_neighbor_right = keep.get_path_to(shake)
	shake.focus_neighbor_left = shake.get_path_to(keep)
	keep.grab_focus()
	Ink.sound("page_turn", 0.8)


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		_leave()


## Lays it on the table instead of what lay there, or takes it back.
func _put(slip: Slip, side: Array[Slip]) -> void:
	if clock < READY_AFTER:
		return
	_missing = ""
	if slip.dead:
		slip.shudder = 1.0
		Ink.sound("menu_refused")
		return
	for other in side:
		other.chosen = other == slip and not slip.chosen
	if not slip.chosen:
		Ink.sound("menu_move")
		return
	Ink.sound("trade_weighs")
	if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):  # with keys or a pad, on to what is still missing
		if _chosen(gets) == null:
			gets[0].grab_focus()
		elif _chosen(gives) == null:
			gives[0].grab_focus()
		else:
			shake.grab_focus()


func _chosen(side: Array[Slip]) -> Slip:
	for slip in side:
		if slip.chosen:
			return slip
	return null


func _agree() -> void:
	if clock < READY_AFTER:
		return
	var growth := _chosen(gives)
	var ware := _chosen(gets)
	if growth == null or ware == null:
		_missing = "Choose what you give." if growth == null else "Choose what you get."
		shake.shudder = 1.0
		Ink.sound("menu_refused")
		return
	clock = -INF
	Ink.sound("trade_signed")
	chose.emit(growth.id, ware.id)


func _leave() -> void:
	if clock >= READY_AFTER:
		clock = -INF
		Ink.sound("menu_back")
		chose.emit("", "")


func _process(delta: float) -> void:
	clock += delta
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.06, 0.04, 0.84 * clampf(clock / 0.25, 0.0, 1.0) if clock > 0.0 else 0.84))
	Ink.poster(self, "The trade", Vector2(640, 58), 46, Ink.BONE, true)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Ink.write_middle(self, "One tier of a growth for one ware. For this run.", Vector2(640, 92), 21, Ink.PALE)
	Ink.write_middle(self, "You give", Vector2(404, 126), 26, Ink.BONE)
	Ink.write_middle(self, "You get", Vector2(1016, 126), 26, Ink.BONE)
	Ink.card(self, Rect2(40, 526, 1200, 122))
	var growth := _chosen(gives)
	var ware := _chosen(gets)
	var what := "Choose what you give, and what you get." if _missing == "" else _missing
	if growth == null or ware == null and _missing != "":
		Ink.write_middle(self, what, Vector2(640, 594), 25, Ink.INK if _missing == "" else Ink.BLOOD)
		return
	var one: Dictionary = _growths[gives.find(growth)]
	var name_of: String = Content.MUTATIONS[one.id].name
	var bargain: String = "%s, from tier %d to tier %d" % [name_of, one.tier, one.tier - 1] if one.tier > 1 else name_of + ", all of it"
	if ware != null:
		var other: Dictionary = _wares[gets.find(ware)]
		bargain += ", for %s, %s" % [other.name, other.up]
	Ink.write(self, bargain + ".", Vector2(76, 571), Ink.fitting(bargain, 1120.0, 22), Ink.INK)
	var after: String = "After that: " + Content.does(one.id, one.tier - 1) if one.tier > 1 else "Gone then: " + Content.does(one.id, 1)
	Ink.write(self, after + ".", Vector2(76, 595), Ink.fitting(after, 1120.0, 18), Ink.INK)
	var ends: Array = one.get("ends", [])
	var warning := "It can grow again. It will not be cheaper."
	if not ends.is_empty():
		warning += " You lose the pair%s %s." % ["s" if ends.size() > 1 else "", " and ".join(ends)]
	Ink.write(self, warning, Vector2(76, 619), Ink.fitting(warning, 1120.0, 18), Ink.BLOOD)
