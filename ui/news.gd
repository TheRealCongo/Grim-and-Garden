extends Control
## The Daily Compost: what is new in this version, and the older issues behind it. It lies on the title once after every
## update, and again whenever somebody clicks the version number. What it says is in ui/news.json, the newest issue
## first. An issue with a lot to say is several entries with the same version, one for each page.
## "What really changed" turns it over: there the same file's `changes` stand in plain words, every version one after the other. An entry with
## `waiting` is the version being made. Players never see it; for the release it gets its number and loses that word.

signal leave

const Ink := preload("res://ui/ink.gd")
const Note := preload("res://ui/ledger_book.gd").Note
const Report := preload("res://ui/report.gd")
const Ledger := preload("res://ledger.gd")

const FILE := "res://ui/news.json"
const PAPER := Rect2(168, 10, 944, 700)
const LEFT := 212.0
const WIDE := 856.0
const COLUMN := 270.0
const GAP := 23.0
const TOP := 254.0
const BOTTOM := 628.0
const PICTURE := 128.0
const LIST_TOP := 146.0
const LIST_COLUMN := 412.0
const LIST_SIZE := 18
const DASH := 16.0  # how far a line of the list stands in

var _printed: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILE))
var issues: Array = _printed.issues
var open := 0
var sheets := _set_list(_printed.changes)  # the pages of the back: {version, waiting, columns: [[{text, y, title}]]}
var sheet := 0
var turned := false  # the back is up
var buttons := {}
var ends: Array[float] = []  # where each column of the open issue ends


## Whether this version has something to say that has not been read yet.
static func is_due() -> bool:
	return Ledger.paper_read != Ledger.version() and JSON.parse_string(FileAccess.get_file_as_string(FILE)).issues.any(func(issue): return issue.version == Ledger.version())


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for note in [["back", "‹ page before", Rect2(206, 632, 170, 44)], ["close", "Fold it up", Rect2(430, 632, 150, 44)], ["turn", "What really changed", Rect2(640, 632, 210, 44)], ["on", "next page ›", Rect2(894, 632, 170, 44)]]:
		buttons[note[0]] = Note.new(note[1], note[2])
		add_child(buttons[note[0]])
	buttons.on.pressed.connect(leaf.bind(1))
	buttons.back.pressed.connect(leaf.bind(-1))
	buttons.close.pressed.connect(leave.emit)
	buttons.turn.pressed.connect(turn_over)
	open = maxi(issues.find_custom(func(issue): return issue.version == Ledger.version()), 0)
	Ledger.paper_read = Ledger.version()
	Ledger.save_file()
	leaf(0)
	buttons.close.grab_focus()


func leaf(way: int) -> void:
	var last := (sheets if turned else issues).size() - 1
	var at := clampi((sheet if turned else open) + way, 0, last)
	if turned:
		sheet = at
	else:
		open = at
	if way != 0:
		Ink.sound("page_turn")
	buttons.on.disabled = at == last
	buttons.back.disabled = at == 0
	var there: Array = buttons.values().filter(func(button): return not button.disabled)
	for button: Control in buttons.values():
		button.focus_mode = FOCUS_NONE if button.disabled else FOCUS_ALL
		button.queue_redraw()
	for i in there.size():
		for side in [[SIDE_TOP, i - 1], [SIDE_BOTTOM, (i + 1) % there.size()], [SIDE_LEFT, i - 1], [SIDE_RIGHT, (i + 1) % there.size()]]:
			there[i].set_focus_neighbor(side[0], there[i].get_path_to(there[side[1]]))
	if get_viewport().gui_get_focus_owner() not in there:
		buttons.close.grab_focus()
	queue_redraw()


## To the other side, at the same version. From the newest issue to the top of the list, where the version being made lies.
func turn_over() -> void:
	turned = not turned
	if turned:
		var newest: bool = issues[open].version == issues[0].version
		sheet = 0 if newest else maxi(sheets.find_custom(func(page): return page.version == issues[open].version), 0)
	else:
		open = maxi(issues.find_custom(func(issue): return issue.version == sheets[sheet].version), 0)
	buttons.turn.label = "Front page" if turned else "What really changed"
	Ink.sound("page_turn")
	leaf(0)


## Fills columns and pages from top to bottom. A heading stands over its first line, and again over every column it runs on into.
func _set_list(changes: Array) -> Array:
	var pages := []
	for entry: Dictionary in changes:
		if entry.has("waiting") and OS.has_feature("template"):
			continue
		var column := 2
		var y := 0.0
		for section: Dictionary in entry.sections:
			for i in section.lines.size():
				var text: String = section.lines[i]
				var high := Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, LIST_COLUMN - DASH, LIST_SIZE).y + 5.0
				var headed: bool = i == 0
				if column == 2 or y + high + (40.0 if headed else 0.0) > BOTTOM:
					column += 1
					if column > 1:
						column = 0
						pages.append({"version": entry.version, "waiting": entry.has("waiting"), "columns": [[], []]})
					y = LIST_TOP
					headed = true
				if headed:
					y += 10.0 if y > LIST_TOP else 0.0
					pages[-1].columns[column].append({"title": section.title, "y": y})
					y += 30.0
				pages[-1].columns[column].append({"text": text, "y": y, "end": y + high})
				y += high
	return pages


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.card(self, PAPER)
	if turned:
		_draw_list(sheets[sheet])
		return
	var issue: Dictionary = issues[open]
	var middle := LEFT + WIDE / 2.0
	Ink.poster(self, "The Daily Compost", Vector2(middle, 85), 50, Ink.INK, true)
	_rule(98, 2.5)
	var before := issues.slice(0, open).filter(func(other): return other.version == issue.version).size()
	Ink.write(self, "Issue: " + issue.version + (", page %d" % (before + 1) if before > 0 else ""), Vector2(LEFT, 119), 18)
	Ink.write_middle(self, "All the news that fits the hole", Vector2(middle, 119), 18)
	Ink.write(self, issue.price, Vector2(LEFT + WIDE - Ink.width(issue.price, 18), 119), 18)
	_rule(128, 1.2)
	Ink.poster(self, issue.headline, Vector2(middle, 184), Ink.fitting(issue.headline.to_upper(), WIDE - 40.0, 50, Ink.tall), Ink.BLOOD, true)
	Ink.write_middle(self, issue.lead, Vector2(middle, 217), Ink.fitting(issue.lead, WIDE, 22))
	_rule(232, 1.2)
	ends = [TOP, TOP, TOP]
	if issue.has("picture"):
		ends[0] = _picture(issue.picture, issue.caption)
	for story: Dictionary in issue.stories:
		if story.get("if") == "report" and not Report.is_open():
			continue  # nobody reads about a form that is not there
		var column := ends.find(ends.min())
		ends[column] = _story(story, LEFT + column * (COLUMN + GAP), ends[column])
	for i in 2:
		var x := LEFT + COLUMN + GAP / 2.0 + i * (COLUMN + GAP)
		draw_line(Vector2(x, TOP - 8), Vector2(x + 1, BOTTOM), Color(Ink.INK, 0.45), 1.2, true)


func _draw_list(page: Dictionary) -> void:
	Ink.poster(self, page.version + ": what changed", Vector2(LEFT + WIDE / 2.0, 80), 42, Ink.INK, true)
	_rule(94, 2.5)
	Ink.write(self, "Not out yet. Players do not see this page." if page.waiting else "No jokes on this side.", Vector2(LEFT, 115), 18)
	var same := sheets.filter(func(other): return other.version == page.version)
	if same.size() > 1:
		var number := "Page %d of %d" % [same.find(page) + 1, same.size()]
		Ink.write(self, number, Vector2(LEFT + WIDE - Ink.width(number, 18), 115), 18)
	_rule(124, 1.2)
	for i in 2:
		var x := LEFT + i * (WIDE - LIST_COLUMN)
		for line: Dictionary in page.columns[i]:
			if line.has("title"):
				Ink.write(self, line.title, Vector2(x, line.y + 18.0), 23, Ink.BLOOD, Ink.tall)
				continue
			var at := Vector2(x + DASH, line.y + Ink.plain.get_ascent(LIST_SIZE))
			draw_line(Vector2(x + 1.0, at.y - 5.0), Vector2(x + 9.0, at.y - 6.0), Ink.INK, 2.0, true)
			draw_multiline_string(Ink.plain, at, line.text, HORIZONTAL_ALIGNMENT_LEFT, LIST_COLUMN - DASH, LIST_SIZE, -1, Ink.WRITTEN)
			var named: int = line.text.find(": ")
			if named > 0 and named < 40 and "." not in line.text.left(named):  # what the line is about, once more in red
				Ink.write(self, line.text.left(named + 1), at, LIST_SIZE, Ink.BLOOD)
	draw_line(Vector2(LEFT + WIDE / 2.0, LIST_TOP), Vector2(LEFT + WIDE / 2.0 + 1.0, BOTTOM), Color(Ink.INK, 0.45), 1.2, true)


func _rule(y: float, thick: float) -> void:
	draw_polyline(PackedVector2Array([Vector2(LEFT, y), Vector2(LEFT + WIDE * 0.4, y + 1), Vector2(LEFT + WIDE, y - 0.5)]), Ink.INK, thick, true)


## Framed, at the top of the first column. Gives where it ends.
func _picture(id: String, caption: String) -> float:
	var frame := Rect2(LEFT, TOP - 6.0, COLUMN, PICTURE + 14.0)
	draw_rect(frame, Color(Ink.INK, 0.12))
	draw_rect(frame, Ink.INK, false, 2.0, true)
	var texture := Ink.picture(id)
	var whole := texture.get_size()
	whole.y = minf(whole.y, whole.x * 0.85)  # of tall ones only the head and shoulders
	var fitted := whole * minf(PICTURE / whole.y, (COLUMN - 20.0) / whole.x)
	draw_texture_rect_region(texture, Rect2(frame.get_center() - fitted / 2.0, fitted), Rect2(Vector2.ZERO, whole), Color(0.93, 0.86, 0.76))
	Ink.write_middle(self, caption, Vector2(LEFT + COLUMN / 2.0, frame.end.y + 20.0), Ink.fitting(caption, COLUMN, 17))
	return frame.end.y + 48.0


func _story(story: Dictionary, x: float, y: float) -> float:
	var large := Ink.fitting(story.title, COLUMN, 23, Ink.tall)
	Ink.write(self, story.title, Vector2(x, y + 14.0), large, Ink.BLOOD, Ink.tall)
	draw_multiline_string(Ink.plain, Vector2(x, y + 38.0), story.text, HORIZONTAL_ALIGNMENT_LEFT, COLUMN, 19, -1, Ink.WRITTEN)
	return y + 38.0 + Ink.plain.get_multiline_string_size(story.text, HORIZONTAL_ALIGNMENT_LEFT, COLUMN, 19).y + 8.0
