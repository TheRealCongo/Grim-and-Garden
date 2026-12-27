extends Control
## The root under your health is full: something wants out, and you say what. Three cards in the undergrowth, one to pick.
## Everything else stands still meanwhile. The vines creep in, and the two you leave wither.

signal chose(id: String)  # "" for none of them
signal refused  # and three others, please: Fussy Appetite

const Ink := preload("res://ui/ink.gd")
const Content := preload("res://content.gd")
const Card := preload("res://ui/growth_card.gd")
const Plank := preload("res://ui/plank.gd")
const Replacing := preload("res://ui/replacing.gd")

const READY_AFTER := 0.65  # before this nothing can be picked: you came here with a finger on a button
const LEAVES := 0.75  # seconds from the pick to the end
const HEADINGS := ["Something wants out", "You feel a sprout coming on", "Rot has its rewards", "That itch again"]
const AGAIN := "Fussy, are we?"  # over the next three

var cards: Array[Card] = []
var clock := 0.0
var leave: Plank
var back: Plank = null  # sends them back, as long as he may
var question: Replacing  # what sits there already would go: is that what you want?
var picked := -1  # the last one is to leave them all
var _left := LEAVES
var _heading := ""


func _init(ids: Array, player: Node2D, others := false) -> void:
	_heading = AGAIN if others else HEADINGS[player.growths() % HEADINGS.size()]
	for i in ids.size():
		var middle := 640.0 + (i - (ids.size() - 1) / 2.0) * 335.0
		var card := Card.new(ids[i], Rect2(middle - 155.0, 168.0, 310.0, 430.0), [-0.025, 0.012, 0.03][i % 3], _then(ids[i], player), str(i + 1), player.next_tier(ids[i]))
		card.pressed.connect(_pick.bind(i))
		cards.append(card)
	leave = Plank.new("Leave all three", Rect2(480.0, 630.0, 320.0, 60.0))
	leave.pressed.connect(_pick.bind(ids.size()))
	if player.refusals > 0:
		leave.position.x -= 184.0
		back = Plank.new("Send them back (%d left)" % player.refusals, Rect2(650.0, 630.0, 350.0, 60.0), 0.015)
		back.pressed.connect(func():
			if picked < 0 and clock >= READY_AFTER:
				refused.emit())


## What else it would change, a line for each.
static func _then(id: String, player: Node2D) -> Array:
	var old: String = player.in_place_of(id)
	var after: Dictionary = player.grown()
	after.erase(old)
	after[id] = player.next_tier(id)
	return [old, player.changes(after, player.relics)]


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for card in cards:
		add_child(card)
	for i in cards.size():
		cards[i].focus_neighbor_left = cards[i].get_path_to(cards[i - 1])
		cards[i].focus_neighbor_right = cards[i].get_path_to(cards[(i + 1) % cards.size()])
	add_child(leave)
	leave.focus_neighbor_top = leave.get_path_to(cards[cards.size() / 2])
	if back != null:
		add_child(back)
		leave.focus_neighbor_right = leave.get_path_to(back)
		back.focus_neighbor_left = back.get_path_to(leave)
		back.focus_neighbor_top = back.get_path_to(cards[-1])
		cards[-1].focus_neighbor_bottom = cards[-1].get_path_to(back)
		cards[0].focus_neighbor_bottom = cards[0].get_path_to(leave)
	cards[cards.size() / 2].grab_focus()
	Ink.sound("page_turn", 0.6)


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if question != null:
		if event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			_answered(false)
	elif event.is_action_pressed("ui_cancel") and clock >= READY_AFTER:
		get_viewport().set_input_as_handled()
		leave.grab_focus()  # and not more: Escape is pressed in haste
	elif event is InputEventKey and event.pressed and not event.echo:
		var which: int = event.physical_keycode - KEY_1
		if which >= 0 and which < cards.size():
			get_viewport().set_input_as_handled()
			if picked < 0 and clock >= READY_AFTER:
				cards[which].grab_focus()
			_pick(which)


func _pick(which: int) -> void:
	if picked >= 0 or clock < READY_AFTER or question != null:
		return
	if which < cards.size() and cards[which].old != "":
		Ink.sound("page_turn", 0.8)
		question = Replacing.new(cards[which].old, cards[which].id, cards[which].tier, cards[which].then)
		question.answered.connect(_answered)
		question.set_meta("which", which)
		add_child(question)
		_show_cards(false)
		return
	_take(which)


func _show_cards(there: bool) -> void:
	for plank: Plank in cards + _planks():
		plank.visible = there


func _planks() -> Array:
	return [leave] if back == null else [leave, back]


## Keeping it leads back to the three cards, as if nothing had been asked.
func _answered(yes: bool) -> void:
	var which: int = question.get_meta("which")
	question.queue_free()
	question = null
	_show_cards(true)
	if yes:
		_take(which)
	else:
		Ink.sound("page_turn", 1.1)
		clock = READY_AFTER - 0.25
		for card in cards:
			card.up = 1.0
	cards[which].grab_focus()


func _take(which: int) -> void:
	picked = which
	Ink.sound("menu_confirm")
	for card in cards:
		card.kept = which < cards.size() and card == cards[which]
		card.over = true


func _process(delta: float) -> void:
	clock += delta
	for i in cards.size():
		cards[i].up = maxf(cards[i].up, clampf((clock - 0.12 * i) / 0.45, 0.0, 1.0))
	for plank: Plank in _planks():
		plank.modulate.a = clampf((clock - 0.5) / 0.3, 0.0, 1.0) if picked < 0 else clampf(_left / 0.3, 0.0, 1.0)
	if picked >= 0:
		_left -= delta
		if _left <= 0.0:
			set_process(false)
			chose.emit(cards[picked].id if picked < cards.size() else "")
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
	if question != null:
		return
	Ink.poster(self, _heading, Vector2(640, 66), 46, tint, true)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Ink.write_middle(self, "Pick what grows on you. One growth to each place, and each can grow three times.", Vector2(640, 104), 21, Color(Ink.PALE, here))


func _paint(id: String, at: Vector2) -> void:
	if Ink.picture(id) != null:  # empty while the artist has not drawn it yet
		Ink.draw(self, id, at, 1.0, Color(0.9, 0.9, 0.9))
