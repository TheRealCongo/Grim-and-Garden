extends RefCounted
## Fields to write in, on paper: ink on nothing, with a red caret. line() for one line, page() for several.

const Ink := preload("res://ui/ink.gd")


static func line(box: Rect2, longest: int, size: int) -> LineEdit:
	var field := LineEdit.new()
	field.max_length = longest
	field.focus_entered.connect(field.edit.call_deferred)  # with keys and pad too, and not only after one more Enter
	field.alignment = HORIZONTAL_ALIGNMENT_CENTER
	field.caret_blink = true
	field.context_menu_enabled = false
	_dress(field, box, size)
	return field


static func page(box: Rect2, longest: int, size: int) -> TextEdit:
	var field := TextEdit.new()
	field.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	field.caret_blink = true
	field.context_menu_enabled = false
	field.tab_input_mode = false  # it leads on, as everywhere
	field.text_changed.connect(func():
		if field.text.length() > longest:
			var line := field.get_caret_line()
			var column := field.get_caret_column()
			field.text = field.text.left(longest)
			field.set_caret_line(mini(line, field.get_line_count() - 1))
			field.set_caret_column(column))
	_dress(field, box, size)
	return field


static func _dress(field: Control, box: Rect2, size: int) -> void:
	field.position = box.position
	field.size = box.size
	field.focus_mode = Control.FOCUS_ALL
	for state in ["normal", "focus", "read_only"]:
		field.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	field.add_theme_font_override("font", Ink.plain)
	field.add_theme_font_size_override("font_size", size)
	for what in ["font_color", "font_selected_color", "font_readonly_color", "font_uneditable_color"]:
		field.add_theme_color_override(what, Ink.INK)
	field.add_theme_color_override("font_placeholder_color", Color(Ink.INK, 0.6))
	field.add_theme_color_override("caret_color", Ink.BLOOD)
	field.add_theme_color_override("selection_color", Color(Ink.OCHRE, 0.6))
	field.add_theme_constant_override("caret_width", 3)


## The mouse may lie on a button while somebody writes: only a click takes the pen away.
static func undisturbed(field: Control, buttons: Array) -> void:
	for button: BaseButton in buttons:
		button.mouse_entered.disconnect(button.grab_focus)
		button.mouse_entered.connect(func(): if not field.has_focus(): button.grab_focus())


## Whether every font of ours has this letter.
static func can_write(letter: String) -> bool:
	return Ink.plain.has_char(letter.unicode_at(0)) and Ink.tall.has_char(letter.unicode_at(0))
