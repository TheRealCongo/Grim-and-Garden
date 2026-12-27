extends SubViewport
## Models on the menus. Whoever draws there asks for a figure in his _draw(), as he would take a frame out of a sheet; all that were
## asked for in one frame are painted together, just before the picture is. ui/outfit.gd draws with it.

const Stage := preload("res://world3d/stage.gd")
const Model := preload("res://world3d/model.gd")
const LAID := Transform2D(Vector2(1.0, 0.5), Vector2(-1.0, 0.5), Vector2.ZERO)  # the land as at the start of a run

static var _one: SubViewport

var _stage := Stage.new()
var _sheet := TextureRect.new()
var _asked := -1  # the frame in which somebody was last asked for


static func _there() -> SubViewport:
	if not is_instance_valid(_one):
		_one = load("res://world3d/figures.gd").new()
		Engine.get_main_loop().root.add_child.call_deferred(_one)
	return _one


## Those who stand on one spot, one over the other: models of the same frame, each a whole or a piece of clothing.
static func draw(canvas: CanvasItem, ids: Array, pose: String, clock: float, row: int, at: Vector2, size: float, tint := Color.WHITE) -> void:
	_there()._paint(canvas, ids, pose, clock, row, at, size, tint)


func _init() -> void:
	transparent_bg = true
	disable_3d = true
	gui_disable_input = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	_stage.casts = true
	add_child(_stage)
	_sheet.material = ShaderMaterial.new()
	_sheet.material.shader = load("res://world3d/figures.gdshader")
	add_child(_sheet)


func _ready() -> void:
	_sheet.texture = _stage.get_texture()
	_stage.msaa_3d = Viewport.MSAA_4X
	_sheet.material.set_shader_parameter("even", RenderingServer.get_rendering_device() != null)
	RenderingServer.frame_pre_draw.connect(_finish)


func _paint(canvas: CanvasItem, ids: Array, pose: String, clock: float, row: int, at: Vector2, size: float, tint: Color) -> void:
	if not is_inside_tree():
		canvas.queue_redraw.call_deferred()  # it only just came: once more, then
		return
	if _asked != Engine.get_process_frames():
		_asked = Engine.get_process_frames()
		_stage.begin(LAID, get_tree().root.get_final_transform().get_scale().y * 1.15)
	var first: Model = Model.of(ids[0])
	var anim: Dictionary = first.anims[pose]
	var column: int = int(anim.start) + (int(anim.count) - 1 if clock < 0.0 else int(clock * anim.fps) % int(anim.count))
	var facing := row * PI / 4.0
	var reach := first.reach(column, facing)
	for id: String in ids.slice(1):
		var its: Array[Rect2] = Model.of(id).reach(column, facing)
		for i in 2:
			reach[i] = reach[i].merge(its[i])
	var wide := first.blob * 1.25
	reach[0] = reach[0].merge(Rect2(-wide, -wide / 2.0, wide * 2.0, wide))
	var share := size * 2.0  # a flat pixel is two of a sheet
	var cell := _stage.cell(reach, share)
	for id: String in ids:
		_stage.put(id, cell, facing, column)
	_stage.shade(cell, first.blob)
	canvas.draw_texture_rect_region(get_texture(), Rect2(at + cell.box.position * share, cell.box.size * share), cell.source, tint)


func _finish() -> void:
	var now := _asked == Engine.get_process_frames()
	if now:
		_stage.finish()
		size = _stage.size
		_sheet.size = size
		_sheet.material.set_shader_parameter("fine", _stage.fine)
	for sheet: SubViewport in [self, _stage, _stage.shadows]:
		sheet.render_target_update_mode = SubViewport.UPDATE_ONCE if now else SubViewport.UPDATE_DISABLED
