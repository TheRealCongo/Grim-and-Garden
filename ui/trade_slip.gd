extends "res://ui/plank.gd"
## One thing on the table at the trade: a growth he could give, or a ware he could have for it.

const Content := preload("res://content.gd")

var id := ""
var chosen := false
var dead := false  # nobody wants it
var _title := ""
var _says := ""
var _red := ""  # what else he would lose
var _ware := false
var _out := 0.0  # how far it is pushed across the table


func _init(what: String, title: String, says: String, red: String, ware: bool, box: Rect2, lean: float, used := false) -> void:
	super("", box, lean)
	id = what
	dead = used
	_title = title
	_says = says
	_red = red
	_ware = ware


func _pressed() -> void:
	pass  # the table has its own sounds for it


func _process(delta: float) -> void:
	super(delta)
	_out = move_toward(_out, 1.0 if chosen else 0.0, delta * 6.0)


func _draw() -> void:
	var base := pose()
	base.origin.x += (-12.0 if _ware else 12.0) * ease(_out, 0.4)
	draw_set_transform_matrix(base)
	var box := Rect2(-size / 2.0, size)
	Ink.card(self, box.grow(14.0))
	if dead:
		draw_rect(box.grow(4.0), Color(Ink.INK, 0.3))
	if lit > 0.0:
		draw_polyline(PackedVector2Array([Vector2(box.position.x + 84.0, box.end.y - 6.0), Vector2(0, box.end.y - 8.0), Vector2(box.end.x - 20.0, box.end.y - 5.0)]), Color(Ink.RUST, lit), 3.0, true)
	var left := box.position + Vector2(106.0 if _ware else 78.0, 0.0)
	var wide := box.end.x - left.x - (12.0 if _out == 0.0 or _ware else 52.0)
	if _out > 0.0:  # a wax seal on whatever is part of the bargain
		var wax := Ink.picture("wax").get_size() / 2.0
		draw_set_transform_matrix(base * Transform2D(0.2, Vector2.ONE * 52.0 / wax.x * (1.4 - 0.4 * _out), 0.0, Vector2(box.end.x - 30.0, box.position.y + 28.0)))
		Ink.draw(self, "wax", -wax / 2.0, 1.0, Color(1, 1, 1, _out))
		draw_set_transform_matrix(base)
	if _ware:
		var middle := box.position + Vector2(52.0, size.y - 10.0)
		draw_set_transform_matrix(base * Transform2D(0.0, Vector2.ONE * 0.56, 0.0, middle))
		Ink.draw(self, id, Vector2(-80, -186))
		draw_set_transform_matrix(base)
		Ink.write(self, _title, left + Vector2(0, 34), Ink.fitting(_title, wide, 25), Ink.INK)
		Ink.write_lines(self, _says, left + Vector2(0, 60), wide, 19, Ink.INK)
		return
	Ink.icon(self, id, box.position + Vector2(39, size.y / 2.0), 58.0, Color(1, 1, 1, 0.5 if dead else 1.0))
	var high := size.y / 2.0 + (-2.0 if _red == "" else -9.0)
	Ink.write(self, _title, left + Vector2(0, high), Ink.fitting(_title, wide, 23), Ink.INK)
	Ink.write(self, _says, left + Vector2(0, high + (21.0 if _red == "" else 18.0)), Ink.fitting(_says, wide, 18 if _red == "" else 17), Ink.INK)
	if _red != "":
		Ink.write(self, _red, left + Vector2(0, high + 35.0), Ink.fitting(_red, wide, 17), Ink.BLOOD)
