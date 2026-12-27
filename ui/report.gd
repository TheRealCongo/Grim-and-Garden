extends Control
## The form for a bug or an idea, from the title and the pause screen. It goes to a small relay of ours (relay/), which writes
## it into the public list on the game's page; the game itself knows no key. What goes along is what the form says, no more.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Tag := preload("res://ui/tag.gd")
const Writing := preload("res://ui/writing.gd")
const Letters := preload("res://ui/letters.gd")
const Settings := preload("res://ui/settings.gd")
const Ledger := preload("res://ledger.gd")

const ADDRESS := "https://grim-and-garden-post.anvilco.workers.dev"  # of the relay. Empty: releases show no button at all
const FOLDER := "user://reports"  # where the developers' version puts them while there is no address

const LONGEST := 1000  # letters; the relay takes no more either
const SHORTEST := 10
const EVERY := 60.0  # seconds between two reports
const PATIENCE := 15.0  # seconds for an answer
const PAGE := Vector2(310, 52)
const LEFT := 362.0
const WIDE := 552.0
const MIDDLE := 638.0
const FIELD := Rect2(362, 216, 552, 192)
const LINE := 32.0
const KINDS := {"bug": "Something is broken", "idea": "I have an idea"}

static var address := ADDRESS
static var dev := not OS.has_feature("template")
static var draft := ""  # kept until it has arrived
static var kind := "bug"
static var _sent_at := -1.0  # on the clock of this start

var world: Node2D = null  # the run it is about, if there is one
var about := {}  # what goes along
var field := Writing.page(FIELD, LONGEST, 22)
var kinds := {}
var send := Plank.new("Send it", Rect2(436, 567, 200, 54), -0.015)
var back := Plank.new("Back", Rect2(672, 567, 180, 54), 0.02)
var said := ""  # what became of it
var state := "writing"  # "sending", "sent"
var _post := HTTPRequest.new()
var _got_through := false  # there was somebody at the other end


## Whether there is anywhere to send it, or a developer to tell.
static func is_open() -> bool:
	return address != "" or dev


## All that goes along. No names, no files, no address of anybody.
static func what_goes_along(the_world: Node2D) -> Dictionary:
	return {
		"version": Ledger.version(),
		"world": "none, on the title" if the_world == null else str(the_world.strata.name),
		"difficulty": str(Ledger.difficulty if the_world == null else the_world.progress.difficulty),
		"graphics": "%s, %d%%" % [Settings.CHOICES.graphics[Settings.now.graphics], roundi(Settings.now.resolution * 100.0)],
		"engine": str(Settings.CHOICES.engine.get(Settings.engine(), "none")),
		"card": RenderingServer.get_video_adapter_name(),
		"seed": "none" if the_world == null else the_world.seed_text if the_world.seed_text != "" else str(the_world.level.dug_from),
	}


func _init(the_world: Node2D = null) -> void:
	world = the_world
	process_mode = PROCESS_MODE_ALWAYS
	add_to_group("over")


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	about = what_goes_along(world)
	for what: String in KINDS:
		kinds[what] = Tag.new(KINDS[what], Rect2(372 + kinds.size() * 274, 158, 260, 42), [-0.012, 0.012][kinds.size()])
		kinds[what].pressed.connect(func():
			kind = what
			field.grab_focus())
		add_child(kinds[what])
	field.placeholder_text = "What happened, and what were you doing?"
	field.text = draft
	field.add_theme_constant_override("line_spacing", 0)
	add_child(field)
	field.add_theme_constant_override("line_spacing", roundi(LINE - field.get_line_height()))
	field.text_changed.connect(func():
		draft = field.text
		said = "")
	for plank: Plank in [send, back]:
		plank.finger = Ink.INK
		add_child(plank)
	send.pressed.connect(_send)
	back.pressed.connect(leave.emit)
	var ring: Array[Control] = [kinds.bug, kinds.idea, field, send, back]  # all ways are named, so that the keys never reach what lies below
	for i in ring.size():
		ring[i].focus_next = ring[i].get_path_to(ring[(i + 1) % ring.size()])
		ring[i].focus_previous = ring[i].get_path_to(ring[i - 1])
	for ways: Array in [[kinds.bug, kinds.idea, kinds.idea, send, field], [kinds.idea, kinds.bug, kinds.bug, back, field], [field, field, field, kinds[kind], send], [send, back, back, field, kinds.bug], [back, send, send, field, kinds.idea]]:
		for i in 4:
			ways[0].set("focus_neighbor_" + ["left", "right", "top", "bottom"][i], ways[0].get_path_to(ways[i + 1]))
	_post.timeout = PATIENCE
	_post.body_size_limit = 4096
	_post.max_redirects = 0
	_post.request_completed.connect(_answered)
	add_child(_post)
	Writing.undisturbed(field, [kinds.bug, kinds.idea, send, back])
	field.set_caret_line(field.get_line_count() - 1)
	field.set_caret_column(9999)
	field.grab_focus()


# ---------------------------------------------------------------- on its way

func _send() -> void:
	if state == "sending":
		return
	if state == "sent":
		leave.emit()
		return
	if draft.strip_edges().length() < SHORTEST:
		_no("A few more words, please.")
		return
	var wait := EVERY - (Time.get_ticks_msec() / 1000.0 - _sent_at) if _sent_at >= 0.0 else 0.0
	if wait > 0.0:
		_no("One report a minute. The next one can go in %d seconds." % ceili(wait))
		return
	var letter := JSON.stringify({"kind": kind, "text": draft.strip_edges(), "about": about})
	if address == "":
		_file(letter)
		return
	state = "sending"
	_got_through = false
	said = "On its way..."
	field.editable = false
	if _post.request(address, ["Content-Type: application/json"], HTTPClient.METHOD_POST, letter) != OK:
		_no("It could not be sent from here.")


func _answered(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var paper := JSON.new()  # it may be anything, a hotel's login page for one
	var said_back: Variant = paper.data if paper.parse(body.get_string_from_utf8()) == OK else null
	if result == HTTPRequest.RESULT_SUCCESS and code == 201 and said_back is Dictionary and said_back.get("number") is float:
		_arrived("Report number %d. Thank you, it will be read." % said_back.number)
	elif result == HTTPRequest.RESULT_TIMEOUT and _got_through:
		_no("Nobody answered in %d seconds." % roundi(PATIENCE))
	elif result != HTTPRequest.RESULT_SUCCESS:
		_no("The post office cannot be reached. Are you online?")
	elif code == 429:
		_no("Too many letters at once. Try again in a minute.")
	elif code in [400, 413]:
		_no("The post office would not take it.")
	else:
		_no("The post office is having a bad day (%d)." % code)


func _arrived(words: String) -> void:
	_sent_at = Time.get_ticks_msec() / 1000.0
	state = "sent"
	said = words
	draft = ""
	field.editable = false
	send.label = "Close"
	back.hide()
	send.position.x = MIDDLE - send.size.x / 2.0
	for way in ["left", "right", "top", "bottom"]:
		send.set("focus_neighbor_" + way, ".")
	send.focus_next = "."
	send.focus_previous = "."
	send.grab_focus()
	Ink.sound("wax_seal", 0.9)


## Not gone. The words stay where they are.
func _no(why: String) -> void:
	state = "writing"
	said = why + (" Your words are kept." if draft.length() >= SHORTEST else "")
	field.editable = true
	send.shudder = 1.0
	Ink.sound("menu_back")


## The developers' version, before there is a relay.
func _file(letter: String) -> void:
	DirAccess.make_dir_recursive_absolute(FOLDER)
	var name_of := "report_%s.json" % Time.get_datetime_string_from_system().replace(":", "-")
	var file := FileAccess.open(FOLDER.path_join(name_of), FileAccess.WRITE)
	if file == null:
		_no("The save folder does not take it.")
		return
	file.store_string(letter)
	file.close()
	_arrived("Developer version: nothing was sent. It is in the save folder, reports/%s." % name_of)


# ---------------------------------------------------------------- hands and eyes

func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if get_children().any(func(child): return child is Letters):
		return  # they hear it themselves
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		if field.has_focus():  # out of the writing first
			send.grab_focus()
		else:
			leave.emit()
	elif Letters.wanted(event, field):
		get_viewport().set_input_as_handled()
		add_child(Letters.new(field, Vector2(MIDDLE - Letters.SIZE.x / 2.0, 412)))


func _process(_delta: float) -> void:
	_got_through = _got_through or _post.get_http_client_status() >= HTTPClient.STATUS_CONNECTED
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.draw(self, "sheet", PAGE)
	Ink.poster(self, "Complaints and ideas", Vector2(MIDDLE, 134), 40, Ink.INK, true)
	var chosen: Control = kinds[kind]
	draw_polyline(PackedVector2Array([Vector2(chosen.position.x + 12, 204), Vector2(chosen.position.x + 130, 206), Vector2(chosen.position.x + 248, 203)]), Ink.BLOOD, 4.0, true)
	for i in 6:
		var y := FIELD.position.y + LINE * (i + 1) - 3.0
		draw_line(Vector2(LEFT, y), Vector2(LEFT + WIDE, y + (1.0 if i % 2 == 0 else -1.0)), Color(Ink.INK, 0.3 if not field.has_focus() else 0.5), 1.2, true)
	var room := "%d of %d" % [field.text.length(), LONGEST]
	Ink.write(self, room, Vector2(LEFT + WIDE - Ink.width(room, 17), 428), 17, Color(Ink.INK, 0.9) if field.text.length() < LONGEST else Ink.BLOOD)
	Ink.write(self, "This goes along, and nothing else:", Vector2(LEFT, 430), 19, Ink.BLOOD)
	var lines := ["Game %s.  World: %s.  Difficulty: %s." % [about.version, about.world, about.difficulty], "Graphics: %s, %s.  Seed: %s." % [about.graphics, about.engine, about.seed], "Card: %s." % about.card]
	for i in lines.size():
		Ink.write(self, lines[i], Vector2(LEFT, 454 + i * 23), Ink.fitting(lines[i], WIDE, 18))
	Ink.write_column(self, "It ends up on the game's public page, where anybody can read it.\nSo leave names and addresses out. We do too.", Vector2(MIDDLE, 524), WIDE, 18, Ink.BLOOD)
	if said != "":
		var box := Rect2(LEFT - 6, 506, WIDE + 12, 52)
		draw_colored_polygon(PackedVector2Array([box.position, box.position + Vector2(box.size.x, 3), box.end, box.position + Vector2(-3, box.size.y - 2)]), Ink.INK)
		Ink.write_column(self, said, Vector2(MIDDLE, 539 if Ink.width(said, 19) < WIDE - 10 else 527), WIDE - 10, 19, Ink.BONE)
