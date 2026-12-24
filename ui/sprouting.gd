extends Control
## The root under your health is full: something wants out, and you say what. Three cards in the undergrowth, one to pick.
## Everything else stands still meanwhile. The vines creep in, and the two you leave wither.

signal chose(id: String)

const Ink := preload("res://ui/ink.gd")
const Content := preload("res://content.gd")
const Card := preload("res://ui/growth_card.gd")

const READY_AFTER := 0.65  # before this nothing can be picked: you came here with a finger on a button
const LEAVES := 0.75  # seconds from the pick to the end
const HEADINGS := ["Something wants out", "You feel a sprout coming on", "Rot has its rewards", "That itch again"]

var cards: Array[Card] = []
var clock := 0.0
var picked := -1
var _left := LEAVES
var _heading := ""


func _init(ids: Array, player: Node2D) -> void:
	_heading = HEADINGS[player.growths() % HEADINGS.size()]
	for i in ids.size():
		var middle := 640.0 + (i - (ids.size() - 1) / 2.0) * 335.0
		var card := Card.new(ids[i], Rect2(middle - 155.0, 168.0, 310.0, 430.0), [-0.025, 0.012, 0.03][i % 3], _partner(ids[i], player), str(i + 1), player.tier(ids[i]) + 1)
		card.pressed.connect(_pick.bind(i))
		cards.append(card)


## The name of what it would wake together with something you already have, or "".
static func _partner(id: String, player: Node2D) -> String:
	if player.grew(id):
		return ""
	for both: Dictionary in Content.SYNERGIES.values():
		if id in both.needs and both.needs.all(func(need): return need == id or need in player.mutations or need in player.relics):
			return both.name
	return ""


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for card in cards:
		add_child(card)
	for i in cards.size():
		cards[i].focus_neighbor_left = cards[i].get_path_to(cards[i - 1])
		cards[i].focus_neighbor_right = cards[i].get_path_to(cards[(i + 1) % cards.size()])
	cards[cards.size() / 2].grab_focus()
	Ink.sound("page_turn", 0.6)


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event is InputEventKey and event.pressed and not event.echo:
		var which: int = event.physical_keycode - KEY_1
		if which >= 0 and which < cards.size():
			get_viewport().set_input_as_handled()
			if picked < 0 and clock >= READY_AFTER:
				cards[which].grab_focus()
			_pick(which)


func _pick(which: int) -> void:
	if picked >= 0 or clock < READY_AFTER:
		return
	picked = which
	Ink.sound("menu_confirm")
	for card in cards:
		card.kept = card == cards[which]
		card.over = true


func _process(delta: float) -> void:
	clock += delta
	for i in cards.size():
		cards[i].up = clampf((clock - 0.12 * i) / 0.45, 0.0, 1.0)
	if picked >= 0:
		_left -= delta
		if _left <= 0.0:
			set_process(false)
			chose.emit(cards[picked].id)
	queue_redraw()


func _draw() -> void:
	var gone := 1.0 - clampf(_left / 0.3, 0.0, 1.0)
	var here := minf(clock / 0.35, 1.0) * (1.0 - gone)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.06, 0.04, 0.72 * here))
	var grown := ease(clampf(clock / 0.9, 0.0, 1.0), 0.35) * (1.0 - gone)
	var sway := sin(clock * 0.9) * 4.0
	_paint("m_bottom", Vector2(0, 530 + 200.0 * (1.0 - grown)))
	_paint("m_left", Vector2(-350.0 * (1.0 - grown) - 6.0 + sway, sway * 0.5))
	_paint("m_right", Vector2(size.x - 344.0 + 350.0 * (1.0 - grown) + sway, -sway * 0.5))
	_paint("m_top", Vector2(sway * 0.4, -190.0 * (1.0 - grown)))
	var tint := Color(Ink.BONE, here)
	Ink.poster(self, _heading, Vector2(640, 66), 46, tint, true)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Ink.write_middle(self, "Pick what grows on you. The same thing can grow three times.", Vector2(640, 104), 21, Color(Ink.PALE, here))


func _paint(id: String, at: Vector2) -> void:
	if Ink.picture(id) != null:  # empty while the artist has not drawn it yet
		Ink.draw(self, id, at, 1.0, Color(0.9, 0.9, 0.9))
