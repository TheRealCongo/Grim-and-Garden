extends SubViewport
## What stage.gd has painted, kept for whoever looks like that next. A cell depends on who it is, his pose and which way he looks, not
## on where he is: so thirty turnips share theirs, and a cave has painted most of what it needs after a few seconds. This picture is
## never wiped; new cells are laid into it with their edges already done, and from then on they are as little work as a frame of a
## sheet from the disk. When it is full, whatever nobody has looked like for the longest time makes room.
## What is in here exists nowhere else, and the graphics card may lose it while the player is in another window: whoever has lost his
## cell would be invisible for good. So it all starts from nothing when the player comes back or goes on after a pause, and what is old
## is painted once more.

const SIZES := [Vector2i(4098, 4096), Vector2i(4098, 8192)]  # for small pictures and for large ones; no width of stage.gd: view.gdshader still has work to do with those
const LARGE := 1.0  # pixels for one flat pixel from which on it is the large one
const ROUND := 32  # rooms are so many pixels, or twice as many, ...: then they fit the next one, too
const ALONE := 1.4  # whoever is so much larger than usual has hardly anybody to share with: he paints over his own last cell
const FORGET := 20  # frames for which nobody must have looked like that
const TRIES := 60  # so often somebody finds no room, and it starts from nothing
const LASTS := 5000  # milliseconds after which a cell is painted once more, in case it has been lost and nobody has told us
var at_once := 10  # so many new cells for a frame; whoever has to wait is a pose behind until then

## What somebody looks like.
class Cell:
	var key := []
	var room := Rect2i()  # in this picture
	var box := Rect2()  # round his feet, see cell() in stage.gd
	var source := Rect2()
	var used := 0  # frame
	var painted := 0  # milliseconds
	var again := false  # whether anybody has looked like that again since the last search for a room
	var there := true  # nobody else has got the room yet

## Somebody.
class Who:
	var cell: Cell
	var painted := -1000  # frames
	var waits := -1000
	var next := false  # it is his turn

var _cells := {}  # key -> Cell
var _rooms := {}  # size -> [the cells in rooms of that size]
var _hands := {}  # size -> where in that list to look for the next one to go
var _rows := []  # [from the top, how high, how much of it is taken]: everybody in a row is as high as the next
var _down := 0  # to where there are rows
var _waiting: Array[Who] = []
var _frame := 0
var _left := 0
var _short := 0
var _looks := []
var _wipe := true  # once, whenever nothing in here counts any more
var _fresh := []  # [from in the stage, to in here]
var _laid := true  # what was fresh last time is really in here now
var _old := 1  # so many cells are painted once more in a frame
var _canvas := RenderingServer.canvas_create()
var _item := RenderingServer.canvas_item_create()
var _paint := ShaderMaterial.new()


func _init() -> void:
	disable_3d = true
	transparent_bg = true
	gui_disable_input = true
	size = SIZES[0]
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_paint.shader = load("res://world3d/figures.gdshader")
	_paint.set_shader_parameter("even", RenderingServer.get_rendering_device() != null)
	RenderingServer.canvas_item_set_parent(_item, _canvas)
	RenderingServer.canvas_item_set_material(_item, _paint.get_rid())
	RenderingServer.canvas_item_set_default_texture_filter(_item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_LINEAR)


func _ready() -> void:
	RenderingServer.viewport_attach_canvas(get_viewport_rid(), _canvas)
	RenderingServer.frame_post_draw.connect(func(): _laid = true)
	get_tree().root.size_changed.connect(empty)


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_IN, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_UNPAUSED, NOTIFICATION_ENTER_TREE]:
		empty()
	elif what == NOTIFICATION_PREDELETE:
		RenderingServer.free_rid(_item)
		RenderingServer.free_rid(_canvas)


## `looks`: what everybody's cell depends on, how large they are painted first.
func begin(looks: Array) -> void:
	_frame += 1
	if not _laid and _fresh:  # the view was drawn twice for one picture, as when the window changes its size: those cells are empty
		empty()
	_fresh.clear()
	_old = 1
	if looks != _looks or _short > TRIES:
		_looks = looks
		empty()
		var wanted: Vector2i = SIZES[1 if looks[0] > LARGE else 0]
		if size != wanted:
			size = wanted
	_left = at_once
	if _waiting:
		_waiting = _waiting.filter(func(one): return one.waits == _frame - 1)
		_waiting.sort_custom(func(a, b): return a.painted < b.painted)  # whoever has waited longest
		for i in mini(_waiting.size(), at_once):
			_waiting[i].next = true
			_left -= 1
		_waiting.clear()


## Nobody has a cell any more.
func empty() -> void:
	for cell: Cell in _cells.values():
		cell.there = false
	_cells.clear()
	_rooms.clear()
	_hands.clear()
	_rows.clear()
	_down = 0
	_short = 0
	_wipe = true


## The cell for somebody who looks like that, or null: then he needs a new one, and take() after it. `key`: the frame and the way he
## looks come last; with only these changed he may have to wait, and keeps the cell he had. `now`: he does not wait for his turn.
func find(seen: Dictionary, key: Array, now: bool) -> Cell:
	var who: Who = seen.get("who")
	if who == null:
		who = Who.new()
		seen.who = who
	var cell: Cell = _cells.get(key)
	if cell != null:
		who.cell = cell
		cell.again = true
		if _old > 0 and Time.get_ticks_msec() - cell.painted > LASTS:
			_old -= 1
			return null
	else:
		cell = who.cell
		if now or who.next or cell == null or not cell.there or cell.key[0] != key[0] or cell.key[1] != key[1] or cell.key[2] != key[2]:
			who.next = false
			return null
		if _left > 0:
			_left -= 1
			return null
		who.waits = _frame
		_waiting.append(who)
	who.next = false
	cell.used = _frame
	return cell


## Room for the cell he has got from the stage. If there is none, he is drawn from there this time. It must not be taken before he is
## sure to be seen in it: an empty one would come back again and again. Whoever is much larger than usual paints
## over his own last one: hardly anybody ever looks like that again.
func take(seen: Dictionary, key: Array, from: Dictionary, gap: int) -> void:
	var needs := Vector2i(from.source.size.ceil()) + Vector2i(gap, gap) * 2
	var cell: Cell = _cells.get(key)
	if cell != null:  # once more
		cell.used = _frame
		cell.painted = Time.get_ticks_msec()
		_fresh.append([Rect2(from.source.position - Vector2(gap, gap), needs), Rect2(cell.room.position, needs)])
		return
	cell = Cell.new()
	var last: Cell = seen.who.cell
	if key[2] > ALONE and last != null and last.there and last.used < _frame and last.room.size.x >= needs.x and last.room.size.y >= needs.y:
		cell.room = last.room
		last.there = false
		_cells.erase(last.key)
		_rooms[last.room.size].erase(last)
	else:
		cell.room = _room(Vector2i(_rounded(needs.x), _rounded(needs.y)))
	if not cell.room.has_area():
		_short += 1
		return
	cell.key = key
	cell.box = from.box
	cell.source = Rect2(cell.room.position + Vector2i(gap, gap), from.source.size)
	cell.used = _frame
	cell.painted = Time.get_ticks_msec()
	_cells[key] = cell
	_rooms.get_or_add(cell.room.size, []).append(cell)
	_fresh.append([Rect2(from.source.position - Vector2(gap, gap), needs), Rect2(cell.room.position, needs)])
	seen.who.cell = cell
	seen.who.painted = _frame


static func _rounded(pixels: int) -> int:
	return ceili(pixels / float(ROUND)) * ROUND


## A new one as long as there are any, then one that nobody needs: of the same size, or else the next larger.
func _room(needs: Vector2i) -> Rect2i:
	for row: Array in _rows:
		if row[1] == needs.y and row[2] + needs.x <= size.x:
			row[2] += needs.x
			return Rect2i(Vector2i(row[2] - needs.x, row[0]), needs)
	if _down + needs.y <= size.y and needs.x <= size.x:
		_rows.append([_down, needs.y, needs.x])
		_down += needs.y
		return Rect2i(Vector2i(0, _down - needs.y), needs)
	var room := _freed(needs)
	if room.has_area():
		return room
	var larger := _rooms.keys().filter(func(its): return its.x >= needs.x and its.y >= needs.y and its != needs)
	larger.sort_custom(func(a, b): return a.x * a.y < b.x * b.y)
	for its: Vector2i in larger:
		room = _freed(its)
		if room.has_area():
			return room
	return Rect2i()


func _freed(its: Vector2i) -> Rect2i:
	var list: Array = _rooms.get(its, [])
	var hand: int = _hands.get(its, 0)
	var goes := -1
	for i in mini(list.size(), 40):
		hand = (hand + 1) % list.size()
		var cell: Cell = list[hand]
		if cell.used < _frame - FORGET:
			goes = hand
			if not cell.again:
				break
			cell.again = false  # not this time
	_hands[its] = hand
	if goes < 0:
		return Rect2i()
	var gone: Cell = list[goes]
	gone.there = false
	_cells.erase(gone.key)
	list[goes] = list[-1]
	list.pop_back()
	return gone.room


## Everybody has his cell: the new ones are laid in here as soon as the stage has painted them.
func finish(from: Texture2D, fine: float) -> void:
	_paint.set_shader_parameter("fine", fine)
	RenderingServer.canvas_item_clear(_item)
	for one: Array in _fresh:
		RenderingServer.canvas_item_add_texture_rect_region(_item, one[1], from.get_rid(), one[0])
	if _wipe:
		RenderingServer.viewport_set_clear_mode(get_viewport_rid(), RenderingServer.VIEWPORT_CLEAR_ONLY_NEXT_FRAME)
	render_target_update_mode = SubViewport.UPDATE_ALWAYS if _fresh or _wipe else SubViewport.UPDATE_DISABLED
	_wipe = false
	_laid = false
