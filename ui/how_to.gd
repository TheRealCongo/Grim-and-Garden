extends Control
## How to Play: worn snapshots with what they show written under them, two or three to a slide. It opens by itself before
## the very first grave, and later from the title and the pause screen. The snapshots are made by tests/how_shots.gd.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Ledger := preload("res://ledger.gd")
const Settings := preload("res://ui/settings.gd")

const PHOTO := Rect2(32, 32, 340, 230)  # where a photograph lies in its frame
const FRAME := Vector2(404, 474)
## How they landed on the table: [where the middle is, how far it is turned], one list for each slide.
const LIES := [
	[[Vector2(228, 366), -0.085], [Vector2(636, 338), 0.045], [Vector2(1050, 372), 0.095]],
	[[Vector2(226, 342), 0.075], [Vector2(640, 374), -0.095], [Vector2(1050, 344), 0.04]],
	[[Vector2(418, 370), 0.08], [Vector2(862, 342), -0.05]],
	[[Vector2(430, 344), -0.04], [Vector2(866, 368), 0.09]],
	[[Vector2(424, 366), -0.1], [Vector2(858, 344), 0.07]],
	[[Vector2(230, 370), 0.05], [Vector2(638, 342), -0.07], [Vector2(1050, 366), 0.08]],
	[[Vector2(228, 346), 0.06], [Vector2(640, 370), -0.045], [Vector2(1050, 348), 0.1]],
]
## [heading, [picture, name, what to press or "", what it does] ...]
const SLIDES := [
	["Fighting vermin", [
		["shovel", "Shovel", "shovel", ""],
		["dash", "Dash", "dash", "A quick jump out of trouble. Nothing can hurt you in the middle of a dash."],
		["dead", "Play dead", "play_dead", "Hold it and most vermin lose interest. It takes a moment to look dead, so get out of reach first."]]],
	["What mulch is for", [
		["scoop", "Scoop", "scoop", "Vermin leave mulch behind. Hold to scoop it into your jar. A full jar slows you down."],
		["compost", "Compost", "play_dead", "Play dead, and mulch becomes health, growth and tea for the sprayer. It is the main way to heal."],
		["spray", "Spray", "spray", "Hold to spray the tea where you aim. It burns vermin and slows them. Out of tea? Scoop, then play dead."]]],
	["Getting stronger", [
		["growths", "Growths", "", "Compost enough and pick one of three, by the colour of the mulch. If its place is taken, the old one goes, but you are asked first."],
		["relics", "Relics", "use", "Two on offer, and you may take one. Your belt holds six. Like growths, they last until you die."]]],
	["Between graves", [
		["seeds", "Seeds", "", "Wax seals, hidden places and bosses pay in seeds. You keep them when you die, except in Hardcore. Spend them at the Potting Bench."],
		["shed", "Tool Shed", "", "In the Greenhouse. Two tools go with you, one in hand and one on your back. Choose them before you dig, and buy others with seeds."]]],
	["Finding the boss", [
		["seals", "Wax seals", "", "Every world has five: three mini-bosses carry one, two odd places hide one. Red wax marks them on your map."],
		["gate", "The boss's gate", "", "Any three seals open it. Beat what waits behind it and the floor opens. Take what you want, then peer into the abyss."]]],
	["Dungeons", [
		["key", "Key and door", "", "Some worlds hide a dungeon. One mini-boss has the key, and with it the door is on your map. Go in or not, but once the boss falls, it stays shut."],
		["prize", "The prize", "use", "Beat the big one at the end and take the relic. It needs no loop on your belt and lasts until you die."],
		["trade", "The trade", "use", "Or leave the relic: give one tier of a growth, and get a better ware from the Potting Bench until you die."]]],
	["Finding secrets", [
		["crack", "Cracked rock", "shovel", "Not every rock is just a rock. Hit a cracked one with the shovel: there is a room behind it."],
		["thorns", "Thorns", "use", "Feed them mulch and they let you through. If you are short of mulch, they take blood instead."],
		["turn", "Look around", "turn", "Smoke over solid ground? Footprints that end at a wall? Turn the view. Some places only show from another side."]]],
]

## What the card for the shovel says: how he swings is a setting.
const SWINGS := {
	"mouse": "He turns to the mouse and hits there, wherever he walks. The Settings can change that.",
	"walk": "He hits the way he walks, not where the mouse points. The Settings can change that.",
	"pad": "He hits the way he faces. The right stick turns him, or just walk at them.",
}

var slide := 0
var age := 0.0  # of this slide, in seconds
var first := false  # before the first grave: it ends in the ground instead of a menu
var back := Plank.new("", Rect2(70, 646, 220, 58), -0.025)
var next := Plank.new("", Rect2(980, 646, 240, 58), 0.02)
var _pictures := {}


## Whether somebody is about to dig who has never done so, nor read this.
static func is_due() -> bool:
	return Ledger.count("runs") == 0 and Ledger.count("how_to") == 0


## Shows it over `parent`. `then` is called at the end; unless it is the `first` time, it has closed itself by then.
static func show_over(parent: Control, then: Callable, is_first := false) -> Control:
	var screen: Control = load("res://ui/how_to.gd").new()
	screen.first = is_first
	var before := parent.get_viewport().gui_get_focus_owner()
	parent.add_child(screen)
	screen.leave.connect(func():
		if not is_first:
			screen.queue_free()
			if is_instance_valid(before):
				before.grab_focus()
		then.call(), CONNECT_ONE_SHOT)
	return screen


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	Ledger.add("how_to")
	Ledger.save_file()
	for pair: Array in [["frame_0", "png"], ["frame_1", "png"], ["frame_2", "png"], ["table", "jpg"]] + SLIDES.reduce(func(all, one): return all + one[1].map(func(card): return [card[0], "jpg"]), []):
		_pictures[pair[0]] = load("res://ui/howto/%s.%s" % pair)
	back.pressed.connect(_turn_to.bind(-1))
	next.pressed.connect(_turn_to.bind(1))
	for plank: Control in [back, next]:
		add_child(plank)
	for pair: Array in [[back, next], [next, back]]:  # all ways are named, so that the keys never reach what lies below
		for way in ["left", "right", "top", "bottom"]:
			pair[0].set("focus_neighbor_" + way, pair[0].get_path_to(pair[1]))
		pair[0].focus_next = pair[0].get_path_to(pair[1])
		pair[0].focus_previous = pair[0].get_path_to(pair[1])
	_name_planks()
	next.grab_focus()


func _exit_tree() -> void:
	Ink.put_away()


func _name_planks() -> void:
	back.label = "Back" if slide > 0 else "Skip" if first else "Close"
	next.label = "Next" if slide < SLIDES.size() - 1 else "Start digging" if first else "Close"


## Past either end it closes.
func _turn_to(step: int) -> void:
	if slide + step < 0 or slide + step >= SLIDES.size():
		leave.emit()
		return
	slide += step
	age = 0.0
	Ink.sound("page_turn")
	_name_planks()
	(next if step > 0 or slide == 0 else back).grab_focus()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()
	elif event.is_action_pressed("ui_right") or event.is_action_pressed("ui_left"):
		get_viewport().set_input_as_handled()
		var step := 1 if event.is_action_pressed("ui_right") else -1
		if slide + step in range(SLIDES.size()):  # the arrows only leaf through it
			_turn_to(step)
	elif event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	age += delta
	queue_redraw()


func _draw() -> void:
	draw_texture_rect(_pictures.table, Rect2(Vector2.ZERO, size), false)
	Ink.poster(self, SLIDES[slide][0], Vector2(640, 66), 48, Ink.BONE, true)
	var cards: Array = SLIDES[slide][1]
	for i in cards.size():  # thrown one after the other, from where you sit
		var flown := clampf((age - i * 0.11) / 0.34, 0.0, 1.0)
		if flown > 0.0:
			var left := pow(1.0 - flown, 2.6)
			var lies: Array = LIES[slide][i]
			_draw_card(cards[i], lies[0].lerp(Vector2(640, 1080), left), lies[1] + left * (1.3 if i % 2 == 0 else -1.3), 1.0 + 0.25 * left, (slide + i) % 3)
	draw_set_transform(Vector2.ZERO)
	for i in SLIDES.size():
		var at := Vector2(640.0 + (i - (SLIDES.size() - 1) / 2.0) * 30.0, 676)
		draw_circle(at, 8.0, Ink.OCHRE if i == slide else Color(Ink.PALE, 0.35), true, -1.0, true)
		draw_arc(at, 8.0, 0, TAU, 24, Ink.INK, 2.0, true)


func _draw_card(card: Array, middle: Vector2, lean: float, grown: float, frame: int) -> void:
	var base := Transform2D(lean, Vector2.ONE * grown, 0.0, middle) * Transform2D(0.0, -FRAME / 2.0)
	for soft in 3:  # its shadow on the table
		draw_set_transform_matrix(base.translated(Vector2(4, 9) * (1.0 + (grown - 1.0) * 12.0)))
		draw_rect(Rect2(Vector2(12, 12), FRAME - Vector2(24, 24)).grow(4.0 - soft * 3.0), Color(Ink.INK, 0.22))
	draw_set_transform_matrix(base)
	draw_texture_rect(_pictures[card[0]], PHOTO.grow(2), false)
	draw_texture_rect(_pictures["frame_%d" % frame], Rect2(Vector2.ZERO, FRAME), false)
	var room := PHOTO.size.x
	if card[2] != "":
		var wide := Ink.hint_width(card[2], 32)
		Ink.hint(self, card[2], Vector2(PHOTO.end.x - wide, 294), 32)
		room -= wide + 12.0
	Ink.poster(self, card[1], Vector2(PHOTO.position.x, 304), Ink.fitting(card[1].to_upper(), room, 30, Ink.tall), Ink.BLOOD, false, base)
	var text: String = card[3] if card[0] != "shovel" else SWINGS["pad" if Ink.on_pad else Settings.now.swing]
	Ink.write_lines(self, text, Vector2(PHOTO.position.x, 338), PHOTO.size.x, 22, Ink.INK)
