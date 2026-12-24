extends "res://tests/ui_shots.gd"
## The menus on a PC with nothing but the fonts that come with Windows.


func _initialize() -> void:
	Ink.plain.base_font.font_names = PackedStringArray(["Ink Free", "Segoe Print", "sans-serif"])
	Ink.tall.base_font.font_names = PackedStringArray(["Franklin Gothic", "Georgia", "serif"])
	super()
