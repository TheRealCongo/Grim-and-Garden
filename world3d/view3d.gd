extends "res://view.gd"
## The game with models for whoever has one: stage.gd paints them for every frame, each into a cell, and they are drawn from there
## just where the frame out of their sheet would be. Everything else, and the order of it all, is in view.gd.

const Stage := preload("res://world3d/stage.gd")
const Keep := preload("res://world3d/keep.gd")
## How much work a body may be: how smooth its edges are, how many pixels of the sheet there are for one of the picture (`small`: when
## the whole picture is not much more than 1280 x 720), and whether it has shadows. A chip that is part of the processor smooths less:
## for it that is a tenth of the frame, and one has to look twice to see it.
const CARE := {
	"low": {"edges": Viewport.MSAA_4X, "sharp": 1.0, "small": 1.0, "casts": false},
	"medium": {"edges": Viewport.MSAA_4X, "sharp": 1.0, "small": 1.0, "casts": true},
	"high": {"edges": Viewport.MSAA_4X, "sharp": 1.0, "small": 1.5, "casts": true},
}
const CREEPS := 1.3  # how quickly slime creeps down; on Low it stays where it is
const TURNS := 20.0  # how quickly a body comes round to where it looks

static var built_in := RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU
static var trial := {}  # something else instead, for a comparison

var stage := Stage.new()
var keep := Keep.new()
var _seen_in: Viewport
var _layers := []  # he and what he wears share a cell ...
var _shared := {}  # ... which is this one; empty as long as there is none
var _looks := []  # what everybody's cell depends on


func _ready() -> void:
	super()
	add_child(keep)
	keep.add_child(stage)
	RenderingServer.viewport_set_parent_viewport(stage.get_viewport_rid(), keep.get_viewport_rid())  # so it is painted before that
	material = ShaderMaterial.new()
	material.shader = load("res://world3d/view.gdshader")
	material.set_shader_parameter("even", RenderingServer.get_rendering_device() != null)


func reset() -> void:
	stage.empty()
	keep.empty()
	super()


## Whoever has a model needs no sheet.
func _sheet(id: String) -> Array:
	return [null] if Model.has(id) else super(id)


func _draw() -> void:
	var seen_in: Viewport = get_tree().root
	for child in get_children():
		if child is Picture and child.small != null:
			seen_in = child.small
	if seen_in != _seen_in:
		_seen_in = seen_in
		RenderingServer.viewport_set_parent_viewport(keep.get_viewport_rid(), seen_in.get_viewport_rid())  # so it is painted before that
	var care: Dictionary = CARE[Settings.now.graphics].merged(trial, true)
	stage.msaa_3d = mini(care.edges, Viewport.MSAA_2X) if built_in and not trial.has("edges") else care.edges
	stage.casts = care.casts
	keep.at_once = care.get("at_once", 10)
	var pixels := (seen_in.get_final_transform() * get_tree().root.canvas_transform).get_scale().y
	stage.begin(laid, pixels * (care.small if pixels < 1.25 else care.sharp))
	keep.begin()
	_looks = [stage.fine, care.hash()]
	super()
	stage.creep = clock * CREEPS if Settings.now.graphics != "low" else 0.0
	stage.finish()
	keep.finish(stage.get_texture(), stage.fine)
	material.set_shader_parameter("cells", Vector2(stage.size))
	material.set_shader_parameter("fine", stage.fine)


func _draw_undertaker(at: Vector2, seen: Dictionary, pose: String, progress: float, tint: Color, sunk := 0.0) -> void:
	_layers = (outfit + Outfit.USUAL + _grown(world.player.mutations)).filter(Model.has)
	super(at, seen, pose, progress, tint, sunk)
	_layers = []
	_shared = {}


func _draw_character(id: String, at: Vector2, seen: Dictionary, pose: String, progress: float, tint: Color, plain: Color, height: float, lift := 0.0, sunk := 0.0, size_share := 1.0, mouth := Vector2.INF) -> void:
	if not Model.has(id):
		super(id, at, seen, pose, progress, tint, plain, height, lift, sunk, size_share, mouth)
		return
	var model: Model = Model.of(id)
	if not model.anims.has(pose):
		pose = "fly" if model.anims.has("fly") else "walk" if pose == "attack" and model.anims.has("walk") else "idle"
		progress = -1.0
	var facing: float = deg_to_rad(seen.facing)
	if seen.has("pose"):  # somebody who lives, and turns
		var last: float = seen.get("turned", facing)
		if seen.get("turned_at", -1.0) != clock:
			last = lerp_angle(last, facing, 1.0 - exp(-get_process_delta_time() * TURNS))
			seen.turned = last
			seen.turned_at = clock
		facing = last
	var column := _cell({"anims": model.anims}, seen, pose, progress).x
	var hole: float = model.anims[pose].get("hole", 0.0)
	if model.anims[pose].has("front"):  # it only ever faces us
		facing = PI / 4.0 - turn
	if id in _layers and not _shared.is_empty():
		if _shared.has("foot"):
			stage.put(id, _shared, facing, column, hole)
		return
	var lives: bool = seen.has("pose")
	var key := [pose, column, id, hole, snappedf(size_share, 0.01), _layers if id in _layers else [], floorf(stage.creep * 15.0) if model.oozes else 0.0] + _looks
	var kept: Keep.Place = keep.find(seen, key, facing + turn, id in _layers) if lives else null
	if kept != null:
		if id in _layers:
			_shared = {"kept": true}
		_draw_cell(at, seen, pose, tint, lift, sunk, size_share, mouth, keep.get_texture(), kept.box, kept.source)
		return
	var reach := model.reach(column, facing + turn)
	for other: String in _layers:
		var its: Array[Rect2] = Model.of(other).reach(column, facing + turn)
		for i in 2:
			reach[i] = reach[i].merge(its[i])
	var wide: float = model.blobs[column][1] if not model.blobs.is_empty() else model.blob
	var before: float = model.blobs[column][0] if not model.blobs.is_empty() else 0.0
	if wide > 0.01:
		reach[0] = reach[0].merge(Rect2(-wide * 1.25, before / 2.0 - wide * 0.625, wide * 2.5, wide * 1.25))
	var cell := stage.cell(reach, size_share)
	if id in _layers:
		_shared = cell
	stage.put(id, cell, facing, column, hole)
	if wide > 0.01:
		stage.shade(cell, wide, Vector3(cos(facing), 0.0, sin(facing)) * before)
	if lives:
		keep.take(seen, key, facing + turn, cell, Stage.GAP)
	_draw_cell(at, seen, pose, tint, lift, sunk, size_share, mouth, stage.get_texture(), cell.box, cell.source)


func _draw_cell(at: Vector2, seen: Dictionary, pose: String, tint: Color, lift: float, sunk: float, size_share: float, mouth: Vector2, sheet: Texture2D, reaches: Rect2, source: Rect2) -> void:
	var spring := _spring(seen, pose, 0.33) * size_share * stretch
	var on_screen := iso(at) - Vector2(0, lift - sunk)
	var box := Rect2(on_screen + reaches.position * spring, reaches.size * spring)
	if sunk > 0.0:  # what is below the floor is not drawn
		var kept := clampf((on_screen.y - sunk + 8.0 - box.position.y) / box.size.y, 0.0, 1.0)
		box.size.y *= kept
		source.size.y *= kept
	if mouth == Vector2.INF:
		draw_texture_rect_region(sheet, box, source, tint)
	else:
		_draw_out_of(mouth, sheet, box, source, tint)
