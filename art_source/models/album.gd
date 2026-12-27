extends SceneTree
## Every move of a creature out of its sheet and as a model, for ../team/tools/world3d_album.py. -- <folder> <id,...> [zoom]
const View := preload("res://view.gd")
const Stage := preload("res://world3d/stage.gd")
const Model := preload("res://world3d/model.gd")
class Board extends Node2D:
	var all := []
	func _draw() -> void:
		for one in all: draw_texture_rect_region(one[0], one[1], one[2])
func _initialize() -> void: _run()
func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var zoom := float(a[2]) if a.size() > 2 else 2.5
	var art: Dictionary = View._all_art()
	var paper := SubViewport.new()
	paper.transparent_bg = true
	paper.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var board := Board.new()
	board.scale = Vector2.ONE * zoom
	paper.add_child(board)
	root.add_child(paper)
	for id: String in (a[1].get_slice(",", 0) + "," + a[1]).split(","):  # the first one twice: the very first pictures lack the shadow on the ground
		var stage := Stage.new()
		root.add_child(stage)
		stage.msaa_3d = Viewport.MSAA_4X
		stage.casts = true
		board.all.clear()
		var sheet: Dictionary = art.characters[id]
		var model: Model = Model.of(id)
		var small := 0.5 / float(sheet.get("sharp", 1.0))
		var list := []
		var first: String = model.anims.keys()[0]
		for k in 8: list.append([first, 0.0, k])
		for move: String in model.anims:
			for i: float in [0.1, 0.4, 0.75]:
				for k in ([1, 6] if move != "hurt" else [1]): list.append([move, i, k])
		stage.size.x = Stage.WIDTHS[1]
		stage.begin(View.GROUND, zoom)
		var cells := []
		for one: Array in list:
			var column := int(model.anims[one[0]].start) + int(model.anims[one[0]].count * one[1])
			var reach: Array[Rect2] = model.reach(column, one[2] * PI / 4.0)
			var cut: Array = sheet.rects[one[2] * int(sheet.columns) + column]
			var flat := Rect2((Vector2(cut[5], cut[6]) - Vector2(sheet.anchor[0], sheet.anchor[1])) * small, Vector2(cut[3], cut[4]) * small)
			reach[0] = reach[0].merge(Rect2(-model.blob * 1.25, -model.blob * 0.625, model.blob * 2.5, model.blob * 1.25))
			var place := stage.cell(reach)
			stage.put(id, place, one[2] * PI / 4.0, model.row(column, one[2] * PI / 4.0), model.anims[one[0]].get("hole", 0.0))
			stage.shade(place, model.blob)
			board.all.append([load("res://art/" + View._files(sheet)[int(cut[0])]), Rect2(place.foot / zoom + flat.position, flat.size), Rect2(cut[1], cut[2], cut[3], cut[4])])
			cells.append([one[0], column, one[2], place.foot.x, place.foot.y, place.source.position.x, place.source.position.y, place.source.size.x, place.source.size.y])
		stage.finish()
		paper.size = stage.size
		board.queue_redraw()
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		stage.get_texture().get_image().save_png(a[0] + "/" + id + "-model.png")
		paper.get_texture().get_image().save_png(a[0] + "/" + id + "-sheet.png")
		FileAccess.open(a[0] + "/" + id + ".json", FileAccess.WRITE).store_string(JSON.stringify(cells))
		stage.queue_free()
		print("READY ", id, " ", stage.size)
	quit()
