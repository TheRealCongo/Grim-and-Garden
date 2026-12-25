extends "res://ui/plank.gd"
## The Daily Grave on the title: today's leaf of a calendar. Used up, it stays to be read. It looks at the clock itself, so
## that midnight tears it off while the title is open.

const Daily := preload("res://daily.gd")
const Ledger := preload("res://ledger.gd")
const DailyCard := preload("res://ui/daily_card.gd")


func _draw() -> void:
	draw_set_transform_matrix(pose())
	var open := Daily.is_open()
	var worn := Color.WHITE if open else Color(0.72, 0.68, 0.68).lerp(Color.WHITE, lit * 0.6)
	Ink.draw(self, "x_daily_leaf", -size / 2.0, 1.0, worn)
	Ink.write_middle(self, "Daily Grave", Vector2(0, -size.y / 2.0 + 30), 21, Ink.BONE * worn, Ink.tall)
	Ink.write_middle(self, DailyCard.day(DailyCard.shown(), true), Vector2(0, 18), 34, Ink.INK, Ink.tall)
	var text: String = "still open" if open else DailyCard.short(Ledger.daily.get(DailyCard.shown(), {}))
	Ink.write_middle(self, text, Vector2(0, 42), Ink.fitting(text, size.x - 22.0, 21), Ink.WRITTEN if open else Ink.BLOOD)
	if lit > 0.0:
		draw_polyline(PackedVector2Array([Vector2(-52, 48), Vector2(0, 46), Vector2(54, 49)]), Color(Ink.BLOOD, lit), 3.0, true)

