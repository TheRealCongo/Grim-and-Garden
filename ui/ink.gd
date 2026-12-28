extends RefCounted
## What every screen draws with: fonts, colours, painted pictures, poster lettering and button hints.

const Sound := preload("res://sound.gd")
const Keys := preload("res://keys.gd")

const INK := Color("1d1620")
const PAPER := Color("d8c8a0")
const BONE := Color("e9dcb8")
const RUST := Color("a04526")
const OCHRE := Color("d8a850")
const WRITTEN := Color(INK, 0.95)  # ink that has sunk into worn paper
const BLOOD := Color("53180c")  # red writing on worn paper, where RUST would be hard to read
const LEAF := Color("363f18")  # good news, on paper
const PALE := Color("b7a6b4")  # quiet writing on ink
const GROWN := {"rotten": Color("a9b465"), "bloom": Color("cf9fca"), "burrow": Color("d3b679")}
const SPARE := 6.0  # room beside a column of writing

static var plain: Font = preload("res://ui/fonts/grim_hand.ttf")  # both are made by ui/source/fonts.py
static var tall: Font = preload("res://ui/fonts/grim_headline.ttf")
static var on_pad := false  # was the last thing touched a controller?
static var _added := false
static var _pictures := {}
static var _sheets := {}
static var _broken := {}
static var _last_sound := -1  # the frame it began in


## The game's own actions, plus menus that also listen to WASD, F and the pad.
static func add_inputs() -> void:
	Keys.add()
	if _added:
		return
	_added = true
	for pair in [["ui_up", KEY_W], ["ui_down", KEY_S], ["ui_left", KEY_A], ["ui_right", KEY_D], ["ui_accept", KEY_F]]:
		_bind(pair[0], pair[1])
	_bind_pad("ui_accept", JOY_BUTTON_A)
	_bind_pad("ui_accept", JOY_BUTTON_X)
	_bind_pad("ui_cancel", JOY_BUTTON_B)


static func _bind(action: String, key: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = key
	event.device = -1
	InputMap.action_add_event(action, event)


static func _bind_pad(action: String, button: JoyButton) -> void:
	var event := InputEventJoypadButton.new()
	event.button_index = button
	event.device = -1
	InputMap.action_add_event(action, event)


## Remembers whether to show keys or pad buttons.
static func notice(event: InputEvent) -> void:
	if event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.4):
		on_pad = true
	elif event is InputEventKey or event is InputEventMouseButton or (event is InputEventMouseMotion and event.relative.length() > 3.0):
		on_pad = false


## A menu sound. Moving to another button is silent when something louder just happened.
static func sound(id: String, pitch := 1.0) -> void:
	if id == "menu_move" and _last_sound == Engine.get_process_frames():
		return
	_last_sound = Engine.get_process_frames()
	Sound.play(id, null, pitch)


## Opens a screen on top of another one, which gets its focus back once that screen says "leave". Then calls `then`.
static func lay_over(parent: Control, screen: Control, then := Callable()) -> Control:
	var before := parent.get_viewport().gui_get_focus_owner()
	parent.add_child(screen)
	screen.leave.connect(func():
		screen.queue_free()
		if is_instance_valid(before):
			before.grab_focus()
		if then.is_valid():
			then.call(), CONNECT_ONE_SHOT)
	return screen


## Opens a screen that takes the place of everything in `parent`, until it says "leave". Then calls `then`.
static func go_into(parent: Control, screen: Control, then := Callable()) -> void:
	var before := parent.get_viewport().gui_get_focus_owner()
	var here := parent.get_children().filter(func(child): return child.visible)
	for child in here:
		child.hide()
	parent.add_child(screen)
	screen.leave.connect(func():
		screen.queue_free()
		for child in here:
			child.show()
		if before != null:
			before.grab_focus()
		if then.is_valid():
			then.call(), CONNECT_ONE_SHOT)


## A painted picture by name, or null where there is none.
static func picture(id: String) -> Texture2D:
	if not _pictures.has(id):
		_pictures[id] = null
		for path in ["res://ui/pictures/%s.png" % id, "res://art/%s.png" % id]:
			if ResourceLoader.exists(path):
				_pictures[id] = load(path)
				break
	return _pictures[id]


## A picture of ours at its own size (they are painted twice as large as they are shown), times `size`.
static func draw(canvas: CanvasItem, id: String, at: Vector2, size := 1.0, tint := Color.WHITE) -> void:
	var texture := picture(id)
	canvas.draw_texture_rect(texture, Rect2(at, texture.get_size() / 2.0 * size), false, tint)


## Where the points of a shape lie on the quiet upper half of the big sheet, to cut them out of its paper.
static func on_sheet(points: PackedVector2Array) -> PackedVector2Array:
	var middle := Vector2.ZERO
	for point in points:
		middle += point / points.size()
	var on := PackedVector2Array()
	for point in points:
		on.append(Vector2(0.5, 0.31) + (point - middle) * 2.0 / picture("sheet").get_size() * 0.6)
	return on


## The big sheet cut down to a card: its torn edges stay as they are, only the paper between them shrinks.
static func card(canvas: CanvasItem, box: Rect2) -> void:
	var texture := picture("sheet")
	var whole := texture.get_size()
	var edge := 70.0  # of a picture that is twice as large as it is shown
	var xs := [[0.0, edge], [edge, whole.x - edge * 2.0], [whole.x - edge, edge]]
	var ys := [[0.0, edge], [edge, whole.y - edge * 2.0], [whole.y - edge, edge]]
	var at := box.position
	for y in 3:
		var high := edge / 2.0 if y != 1 else box.size.y - edge
		at.x = box.position.x
		for x in 3:
			var wide := edge / 2.0 if x != 1 else box.size.x - edge
			canvas.draw_texture_rect_region(texture, Rect2(at, Vector2(wide, high)), Rect2(xs[x][0], ys[y][0], xs[x][1], ys[y][1]))
			at.x += wide
		at.y += high


## Only part of a picture, from its left side or, with `up`, from its bottom. For bars and the mulch jar.
static func draw_part(canvas: CanvasItem, id: String, at: Vector2, from: float, to: float, size := 1.0, up := false, tint := Color.WHITE) -> void:
	var texture := picture(id)
	var whole := texture.get_size()
	var region := Rect2(0, whole.y * (1.0 - to), whole.x, whole.y * (to - from)) if up else Rect2(whole.x * from, 0, whole.x * (to - from), whole.y)
	canvas.draw_texture_rect_region(texture, Rect2(at + region.position / 2.0 * size, region.size / 2.0 * size), region, tint)


## Relics have sprites in art/; growths have pictures of their own.
static func icon(canvas: CanvasItem, id: String, middle: Vector2, wide: float, tint := Color.WHITE) -> void:
	var texture := picture("relic_" + id)
	if texture == null:
		texture = picture(id)
	if texture == null:  # what only lies at the end of a dungeon
		texture = picture("dungeon/relic_" + id)
	if texture != null:
		var size := texture.get_size()
		size *= wide / maxf(size.x, size.y)
		canvas.draw_texture_rect(texture, Rect2(middle - size / 2.0, size), false, tint)


## A picture that keeps its two ends and stretches in between. `cap` is how wide an end is.
static func strip(canvas: CanvasItem, id: String, box: Rect2, cap: float, tint := Color.WHITE) -> void:
	var texture := picture(id)
	var size := texture.get_size()
	var high := box.size.y / size.y
	var end := minf(cap * 2.0 * high, box.size.x / 2.0)
	canvas.draw_texture_rect_region(texture, Rect2(box.position, Vector2(end, box.size.y)), Rect2(0, 0, cap * 2.0, size.y), tint)
	canvas.draw_texture_rect_region(texture, Rect2(box.position + Vector2(end, 0), Vector2(box.size.x - end * 2.0, box.size.y)), Rect2(cap * 2.0, 0, size.x - cap * 4.0, size.y), tint)
	canvas.draw_texture_rect_region(texture, Rect2(box.end - Vector2(end, box.size.y), Vector2(end, box.size.y)), Rect2(size.x - cap * 2.0, 0, cap * 2.0, size.y), tint)


static func width(text: String, size: int, font: Font = plain) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


static func write(canvas: CanvasItem, text: String, at: Vector2, size: int, color := WRITTEN, font: Font = plain) -> void:
	canvas.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


static func write_middle(canvas: CanvasItem, text: String, at: Vector2, size: int, color := WRITTEN, font: Font = plain) -> void:
	write(canvas, text, at - Vector2(width(text, size, font) / 2.0, 0), size, color, font)


## The same text with its lines broken for a column. The engine takes a line that fills its column to the last dot, and then, when
## the picture is turned or enlarged, leaves out the last letter for want of room: so every column is drawn with some to spare.
static func broken(text: String, wide: float, size: int, font: Font = plain) -> String:
	var key := [text, wide, size, font]
	if not _broken.has(key):
		var column := TextParagraph.new()
		column.width = wide
		column.break_flags = TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND
		column.add_string(text, font, size)
		var lines := PackedStringArray()
		for i in column.get_line_count():
			var part := column.get_line_range(i)
			lines.append(text.substr(part.x, part.y - part.x).strip_edges())
		if _broken.size() > 400:
			_broken.clear()
		_broken[key] = "\n".join(lines)
	return _broken[key]


## Writing in a column that begins at `at`, its lines on the left.
static func write_lines(canvas: CanvasItem, text: String, at: Vector2, wide: float, size: int, color := WRITTEN, font: Font = plain) -> void:
	canvas.draw_multiline_string(font, at, broken(text, wide, size, font), HORIZONTAL_ALIGNMENT_LEFT, wide + SPARE * 2.0, size, -1, color)


## Writing in a column, each line in the middle. Returns the height it took.
static func write_column(canvas: CanvasItem, text: String, at: Vector2, wide: float, size: int, color := WRITTEN, font: Font = plain) -> float:
	canvas.draw_multiline_string(font, at - Vector2(wide / 2.0 + SPARE, 0), broken(text, wide, size, font), HORIZONTAL_ALIGNMENT_CENTER, wide + SPARE * 2.0, size, -1, color)
	return font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, wide, size).y


## Poster capitals: tall and short, each leaning its own way, gone over a second time with the nib. Returns the width.
static func poster(canvas: CanvasItem, text: String, at: Vector2, size: int, color := INK, middle := false, base := Transform2D.IDENTITY) -> float:
	text = text.to_upper()
	var wide := width(text, size, tall)
	var x := at.x - (wide / 2.0 if middle else 0.0)
	for i in text.length():
		var stretch := Vector2(1.0, 1.0 + 0.15 * sin(i * 1.9 + 0.6))
		canvas.draw_set_transform_matrix(base * Transform2D(sin(i * 4.1) * 0.035, stretch, sin(i * 2.7) * 0.05, Vector2(x, at.y + sin(i * 2.3) * size * 0.03)))
		canvas.draw_string(tall, Vector2.ZERO, text[i], HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)
		canvas.draw_string_outline(tall, Vector2(sin(i * 5.3), cos(i * 3.1)) * size * 0.004, text[i], HORIZONTAL_ALIGNMENT_LEFT, -1, size, 1, color)
		x += width(text[i], size, tall)
	canvas.draw_set_transform_matrix(base)
	return wide


## The largest size at which the text still fits.
static func fitting(text: String, wide: float, size: int, font: Font = plain) -> int:
	while size > 9 and width(text, size, font) > wide:
		size -= 1
	return size


## Levels as scratches in the wood: what you have is a mark, what may still come a dot.
static func tally(canvas: CanvasItem, at: Vector2, have: int, most: int, color := INK, step := 13.0) -> void:
	for i in most:
		if i < have:
			draw(canvas, "scratch", at + Vector2(i * step, -13), 1.0, color)
		else:
			draw(canvas, "dot", at + Vector2(i * step - 1.0, -5), 1.0, color)


## Draws what to press for an action, `at` being the middle of its left side. Returns its width.
static func hint(canvas: CanvasItem, action: String, at: Vector2, high := 30.0, pad := on_pad, tint := Color.WHITE, alone := false) -> float:
	var what: String = Keys.say(Keys.chosen["pad" if pad else "keys"][action]) if alone else Keys.hint(action, pad)
	var wide := hint_width(action, high, pad, alone)
	if what.begins_with("mouse"):
		draw(canvas, what, at - Vector2(0, high * 0.62), high / 32.0, tint)
		return wide
	var size := maxi(int(high * 0.6), 17)
	if pad and what.length() == 1:
		draw(canvas, "pad_button", at - Vector2(0, high * 0.57), high / 33.0, tint)
		write_middle(canvas, what, at + Vector2(high * 0.57, size * 0.34), size, Color(INK, tint.a))
		return wide
	strip(canvas, "keycap", Rect2(at - Vector2(0, high * 0.55), Vector2(wide, high * 1.1)), 12, tint)
	write_middle(canvas, what, at + Vector2(wide / 2.0, size * 0.32), size, Color(INK, tint.a))
	return wide


## How much room a hint takes.
static func hint_width(action: String, high := 30.0, pad := on_pad, alone := false) -> float:
	var what: String = Keys.say(Keys.chosen["pad" if pad else "keys"][action]) if alone else Keys.hint(action, pad)
	if what.begins_with("mouse"):
		return high
	if pad and what.length() == 1:
		return high * 1.15
	return maxf(width(what, maxi(int(high * 0.6), 17)) + high * 0.6, high)


## One frame of a character from art/, standing at `at`. `row` is one of the eight ways it can face; 1 looks at us.
## A clock below 0 holds the last frame. Sheets are a plain grid, or packed with every frame cut out (as in view.gd).
static func character(canvas: CanvasItem, id: String, pose: String, clock: float, row: int, at: Vector2, size: float, tint := Color.WHITE) -> void:
	var sheet := _sheet(id)
	if sheet.is_empty():
		return
	var anim: Dictionary = sheet.anims[pose]
	var frame: int = int(anim.start) + (int(anim.count) - 1 if clock < 0.0 else int(clock * anim.fps) % int(anim.count))
	var cell := Vector2(sheet.frame[0], sheet.frame[1])
	var source := Rect2(Vector2(frame, row) * cell, cell)
	var offset := -Vector2(sheet.anchor[0], sheet.anchor[1])
	var page := 0
	if sheet.has("rects"):
		var cut: Array = sheet.rects[row * int(sheet.columns) + frame]
		page = int(cut[0])
		source = Rect2(cut[1], cut[2], cut[3], cut[4])
		offset += Vector2(cut[5], cut[6])
	var file: String = sheet.get("pages", [sheet.get("file")])[page]
	canvas.draw_texture_rect_region(picture(file.trim_suffix(".png")), Rect2(at + offset * size, source.size * size), source, tint)


## How long a pose takes, in seconds.
static func lasts(id: String, pose: String) -> float:
	var sheet := _sheet(id)
	return 1.0 if sheet.is_empty() else sheet.anims[pose].count / float(sheet.anims[pose].fps)


## Lets go of a character's big pictures.
static func forget(id: String) -> void:
	for file: String in _sheet(id).get("pages", [_sheet(id).get("file", "")]):
		_pictures.erase(file.trim_suffix(".png"))


## Lets go of the pictures of the ledger, the wardrobe and the credits. They are large and seldom looked at.
static func put_away() -> void:
	for id: String in _pictures.keys():
		if id.begins_with("x_"):
			_pictures.erase(id)


static func _sheet(id: String) -> Dictionary:  # empty while the artist has not drawn it yet
	if _sheets.is_empty():
		_sheets = JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json")).characters
	return _sheets.get(id, {})
