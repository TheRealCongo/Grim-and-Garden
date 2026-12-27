extends SceneTree
## Every model exactly over its sheet, for measure.py: what the sheet shows, what the model shows, and what the model is made of there
## (bare paint, which way it faces, its numbers). -- <folder> [id,...]
const View := preload("res://view.gd")
const Stage := preload("res://world3d/stage.gd")
const Model := preload("res://world3d/model.gd")
const ZOOM := 2.0
const PARTS := {"paint": "vec3(painted_.r, painted_.g, painted_.b)", "faces": "normalize(NORMAL) * 0.5 + 0.5", "numbers": "vec3(look.x, look.y, look.z)", "light": "vec3(painted_.a, look.w, gl_)"}
class Board extends Node2D:
	var all := []
	func _draw() -> void:
		for one in all: draw_texture_rect_region(one[0], one[1], one[2])
func _initialize() -> void: _run()
func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var art: Dictionary = View._all_art()
	var ids := Array(DirAccess.get_files_at("res://models")).filter(func(f): return f.ends_with(".mdl")).map(func(f): return f.trim_suffix(".mdl"))
	if a.size() > 1: ids = Array(a[1].split(","))
	var paper := SubViewport.new()
	paper.transparent_bg = true
	paper.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var board := Board.new()
	board.scale = Vector2.ONE * ZOOM
	paper.add_child(board)
	root.add_child(paper)
	var folder := a[0] + "/"
	for id: String in ids:
		var stage := Stage.new()
		root.add_child(stage)
		board.all.clear()
		var sheet: Dictionary = art.characters[id]
		var model: Model = Model.of(id)
		var small := 0.5 / float(sheet.get("sharp", 1.0))
		var list := []
		for move in model.anims:
			for i: float in ([0.2, 0.75] if model.anims.size() > 5 else [0.1, 0.35, 0.6, 0.9]):
				for k in 8: list.append([k, int(model.anims[move].start) + int(model.anims[move].count * i)])
		stage.size.x = Stage.WIDTHS[1]
		stage.begin(View.GROUND, ZOOM)
		for one: Array in list:
			var place := stage.cell(model.reach(one[1], one[0] * PI / 4.0))
			stage.put(id, place, one[0] * PI / 4.0, one[1])
			var cut: Array = sheet.rects[one[0] * int(sheet.columns) + one[1]]
			board.all.append([load("res://art/" + View._files(sheet)[int(cut[0])]), Rect2(place.foot / ZOOM + (Vector2(cut[5], cut[6]) - Vector2(sheet.anchor[0], sheet.anchor[1])) * small, Vector2(cut[3], cut[4]) * small), Rect2(cut[1], cut[2], cut[3], cut[4])])
		stage.finish()
		paper.size = stage.size
		board.queue_redraw()
		await _keep(paper, folder + id + "-sheet.png")
		await _keep(stage, folder + id + "-model.png")
		var was := {}
		for key in Model._bodies: was[key] = Model._bodies[key].code
		for part: String in PARTS:
			for key in was.keys().filter(func(one): return one[0] != "CASTS"):
				Model._bodies[key].code = was[key].replace("ALBEDO = OUTPUT_IS_SRGB", "\n#ifdef INK\ncolor = vec3(0.0);\n#else\nvec4 painted_ = texture(paint, UV); float gl_ = FRONT_FACING ? 1.0 : 0.5;\ncolor = %s;\n#endif\nALBEDO = OUTPUT_IS_SRGB" % PARTS[part])
			await _keep(stage, folder + id + "-" + part + ".png")
		for key in was: Model._bodies[key].code = was[key]
		stage.queue_free()
		print("MEASURED ", id, " ", list.size())
	quit()
func _keep(from: SubViewport, path: String) -> void:
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	from.get_texture().get_image().save_png(path)
