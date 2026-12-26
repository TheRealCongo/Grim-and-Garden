extends SubViewport
## What stage.gd has painted, kept until it looks different. Somebody who stands about has 15 poses a second, whoever walks 24, and
## where he is does not matter to his cell: so most frames need only a few new ones. This picture is never wiped; everybody who
## lives has a place in it, and the new cells are laid over their old ones, with their edges already done: from here on they are as
## little work as a frame of a sheet from the disk.

const Rows := preload("res://world3d/stage.gd").Rows
const WIDTHS := [1026, 2050, 4098]  # not those of stage.gd: view.gdshader still has work to do with those
const HIGH := 512  # it grows by so much, and has to be painted anew then
const FORGET := 40  # frames after which the place of whoever has gone is free
const TURNED := 0.1  # radians: who turns less than this does it with his next pose, a few hundredths of a second later
var at_once := 10  # so many new cells for a frame. With 60 frames a second 25 may walk, and more of them walk a little less smoothly

## Somebody's place.
class Place:
	var room := Rect2i()  # in this picture
	var key := []  # what he looked like: whatever changes the cell, the pose first
	var facing := 0.0
	var box := Rect2()  # round his feet, see cell() in stage.gd
	var source := Rect2()
	var used := -1000  # frames
	var painted := -1000
	var waits := false
	var next := false  # it is his turn

var _places: Array[Place] = []
var _free: Array[Rect2i] = []
var _rows := Rows.new()
var _frame := 0
var _left := 0
var _wipe := true  # once, whenever nothing in here counts any more
var _short := false  # somebody found no room
var _fresh := []  # [from in the stage, to in here]
var _canvas := RenderingServer.canvas_create()
var _item := RenderingServer.canvas_item_create()
var _paint := ShaderMaterial.new()


func _init() -> void:
	disable_3d = true
	transparent_bg = true
	gui_disable_input = true
	size = Vector2i(WIDTHS[1], HIGH * 2)
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_paint.shader = load("res://world3d/figures.gdshader")
	_paint.set_shader_parameter("even", RenderingServer.get_rendering_device() != null)
	RenderingServer.canvas_item_set_parent(_item, _canvas)
	RenderingServer.canvas_item_set_material(_item, _paint.get_rid())
	RenderingServer.canvas_item_set_default_texture_filter(_item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_LINEAR)


func _ready() -> void:
	RenderingServer.viewport_attach_canvas(get_viewport_rid(), _canvas)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		RenderingServer.free_rid(_item)
		RenderingServer.free_rid(_canvas)


func begin() -> void:
	_frame += 1
	_fresh.clear()
	if _short:
		_short = false
		empty()
		size.y += HIGH
	var waiting: Array[Place] = []
	for i in range(_places.size() - 1, -1, -1):
		var one := _places[i]
		if one.used < _frame - FORGET:
			_free.append(one.room)
			one.room = Rect2i()
			one.key = []
			_places.remove_at(i)
		elif one.waits and one.used == _frame - 1:
			waiting.append(one)
		one.next = false
		one.waits = false
	waiting.sort_custom(func(a, b): return a.painted < b.painted)  # whoever has waited longest
	_left = at_once
	for one in waiting.slice(0, at_once):
		one.next = true
		_left -= 1


## Nobody has a place any more.
func empty() -> void:
	for one in _places:
		one.room = Rect2i()
		one.key = []
	_places.clear()
	_free.clear()
	_rows.begin()
	_wipe = true


## His place, if there is something in it to draw; or null: then he needs a new cell, and take() after it.
## `now`: he does not wait for his turn.
func find(seen: Dictionary, key: Array, facing: float, now: bool) -> Place:
	var place: Place = seen.get_or_add("place", Place.new())
	var same: bool = place.key == key and absf(angle_difference(place.facing, facing)) < TURNED
	if place.used == _frame and not same:  # twice in one frame, and not the same: that is somebody else
		return null
	place.used = _frame
	if same:
		return place
	if place.key.is_empty() or now or place.key[0] != key[0] or place.key.slice(2) != key.slice(2) or place.next:
		return null
	if _left > 0:
		_left -= 1
		return null
	place.waits = true
	return place


## Room for the cell he has got from the stage. If there is none, he is drawn from there this time.
func take(seen: Dictionary, key: Array, facing: float, cell: Dictionary, gap: int) -> void:
	var place: Place = seen.place
	if place.painted == _frame:
		return
	var needs := Vector2i(cell.source.size.ceil()) + Vector2i(gap, gap) * 2
	if needs.x > place.room.size.x or needs.y > place.room.size.y:
		if place.room.has_area():
			_free.append(place.room)
		else:
			_places.append(place)
		place.room = _room((needs + Vector2i(31, 31)) / 16 * 16)
	if not place.room.has_area():
		_places.erase(place)
		place.key = []
		_short = true
		return
	_fresh.append([Rect2(cell.source.position - Vector2(gap, gap), needs), Rect2(place.room.position, needs)])
	place.key = key
	place.facing = facing
	place.box = cell.box
	place.source = Rect2(place.room.position + Vector2i(gap, gap), cell.source.size)
	place.painted = _frame


func _room(needs: Vector2i) -> Rect2i:
	var best := -1
	for i in _free.size():
		if _free[i].size.x >= needs.x and _free[i].size.y >= needs.y and (best < 0 or _free[i].get_area() < _free[best].get_area()):
			best = i
	if best >= 0:
		return _free.pop_at(best)
	return _rows.within(needs, size)


## Everybody has his cell: the new ones go over the old ones as soon as the stage has painted them.
func finish(from: Texture2D, fine: float) -> void:
	_paint.set_shader_parameter("fine", fine)
	RenderingServer.canvas_item_clear(_item)
	for one: Array in _fresh:
		RenderingServer.canvas_item_add_texture_rect_region(_item, one[1], from.get_rid(), one[0])
	if _wipe:
		RenderingServer.viewport_set_clear_mode(get_viewport_rid(), RenderingServer.VIEWPORT_CLEAR_ONLY_NEXT_FRAME)
	render_target_update_mode = SubViewport.UPDATE_ALWAYS if _fresh or _wipe else SubViewport.UPDATE_DISABLED
	_wipe = false
