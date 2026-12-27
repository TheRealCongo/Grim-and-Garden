extends Node2D
## Draws the game. The rules run on a flat square grid; this turns them into an isometric picture made of
## sprites that were rendered from 3D models. Nothing in here changes how the game plays.

const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const Player := preload("res://player.gd")
const Ink := preload("res://ui/ink.gd")
const Effects := preload("res://fx.gd")

const TILE := Level.TILE
## Flat ground to screen, at the usual angle: +x runs down-right, +y down-left, and everything is half as high as it is
## wide. The view can be turned in eighths: `laid` is what holds at the moment, and what everything is drawn with.
const GROUND := Transform2D(Vector2(1.0, 0.5), Vector2(-1.0, 0.5), Vector2.ZERO)
const TALL := 59.0  # screen height of one tile's worth of "up"
const ART_SCALE := 0.5  # sprites are made at twice the size
const DANGER := Color(0.93, 0.2, 0.12)
const BANK_SHARE := 0.7  # how bright the top of an earth bank is beside the floor around it
const BANK_COOL := Color(0.97, 0.97, 1.05)  # and a little cooler, so that it is never the same brown
const BANK_FACE := Color(0.84, 0.82, 0.86)
const BANK_RIM := Color("b08f6c")
const PAINT_TOP := Rect2i(0, 0, 1024, 512)  # where the paints lie in the one picture for all banks
const PAINT_SIDE := Rect2i(0, 642, 1024, 256)
const PAINT_WHITE := 902
const FOOT := 15.0  # how far the shadow at the foot of a bank reaches

const SHOVEL_SWING := 0.3
const SAVED_TIME := 0.55  # seconds the light runs round him when Stubborn Mold has caught a blow
const TRAP_JUMPS := 0.45  # the handle of the rake, into somebody

# The way down, in seconds. The same times stand as numbers in world.gd (_run_descent) and sound.gd (_way_down).
const JERKS := [0.32, 0.6, 0.88]  # the floor opens in three, and stays open: seconds since it began to
const STEPS_UP := 0.8  # from the moment he looks: he goes to the middle of the near edge
const PULL_RISE := 1.7  # the hand comes up
const PULL_GRAB := 2.47  # it closes over him
const PULL_DOWN := 3.78  # after 0.3 s in which he looks at you: down
const PULL_HAT := 4.33  # it is back

# The end of the last boss, in seconds after his death. As numbers in world.gd (_run_farewell) and sound.gd too.
const SWAYS := 0.5  # he has clutched his hat; now he reels
const STEPS_BACK := 0.4  # you make room, if you stand where nobody would see you
const SINKS := [1.5, 1.9, 2.3]  # into his own heap, in three jerks
const HAT_UP := 2.45  # his hat jumps out of it
const HAT_DOWN := 3.1  # and lands on top. Then nothing, for once
const SUNBEAM := 3.75
const GOLD := Color("f0c684")  # what the beam ends in: the sunrise page comes in over it

const STILL_ROOM := 48.0  # the camera may move this far before the order of what stands still is made anew

const POSE_TIME := 0.13  # a new pose springs into shape this long
const JUMP := 90.0  # further than this in one step is not a step

var art := {"characters": {}, "props": {}, "textures": {}}
var _shrunk := {}  # see _draw_small()
var textures := {}
const PAINT := Vector2i(1024, 512)  # a sheet of ground
var _paints_of := ""  # the strata whose ground is in the shader
var _half := false  # whether the pages in `sheets` are the small ones
var sheets := {}  # character -> its pages; only those this strata needs
var motion := {}  # body -> {was, now, facing, walked, moving, phase, pose, changed}: what the sprites need to know about movement
var clock := 0.0  # seconds of drawing, for springs
var lantern := PointLight2D.new()
var puff: Texture2D  # a soft white spot
var front := Node2D.new()  # over everything but the display: what a boss says, and the daylight at the very end
var glows: Array[PointLight2D] = []
var glow_spots := PackedVector2Array()  # where each of them stands on the ground
const PATCH := 20  # tiles; litter is painted in patches of this size
var floors: Array[Node2D] = []  # the litter patches, painted once
var page := ShaderMaterial.new()  # the storybook look over the finished picture
var ground := Polygon2D.new()  # the whole land, one surface
var banks := {}  # tile -> Bank, see _shape_banks()
var earth_paint: ImageTexture  # the paint for tops, that for faces and a white spot in one picture
var _side_paint: Texture2D  # what earth is painted with, face and top
var _top_paint: Texture2D
var _lids_of := {}  # hidden place -> the tiles of `lids` that belong to it
var _still := []  # what stands on the screen and never moves, in drawing order ...
var _still_for := []  # ... and what that order was made for
var _still_at := Vector2.ZERO
var _strips := {}  # step of the view -> all Strips, see _cut_strips()
var _ahead_of := []  # where _look_ahead() is looking, and how many tiles are left there
var _ahead_left := 0
var _ahead_done := PackedByteArray()  # tiles that were ready for this step of the view (counted from 1) when last looked at
var _strip_rows := {}  # row -> the strips on screen that lie in it
var _soon := []  # strips a little way off the screen, to be built before they are seen
var _frame := 0
var _close := {}  # what _close_to() has found
var _lamps := []
var _in_view := {}  # vermin on the screen -> where it is shown
var _beams := {}  # lantern cap -> [which way it looked, the outline of its light]
var _before := []  # see _lift_veils()
var _before_for := INF
var _trees_before := {}  # tile -> the trees that could hide somebody there
var _discs := PackedVector2Array()  # round marks on their way to the graphics card, see _disc()
var _disc_colors := PackedColorArray()
var _cuts := {}  # prop -> the room its picture takes round its foot
static var _round := PackedVector2Array()  # a circle in triangles
static var _brews := {}  # what _draw_brewing() has worked out
var _trodden: Node2D  # the footprints, painted once
var _squares: Node2D  # the ground of the first evening, painted once
static var _decals := {}  # all litter in one picture, see _decal_sheet()
var _to_build := 0  # how many meshes may still be built in this frame
var _ahead := 0  # which tile near him is looked after next, see _look_ahead()
var earths := {}  # region -> the tint of its bank tops, see _earth_tint()
var lids := {}  # tile -> [Bank, hidden place]: the ground over hidden places, as it looks while they are closed
var _mapped := {}  # hidden places that have been drawn onto the map
var shut := {}  # hidden place -> 1 while it looks like solid ground, 0 once you see into it
var prints := []  # footprints that lead up to the hidden places: [where, which way]
var hint_left := 0.0  # above 0 while the button for turning should be shown
var _hinted := false
var map: Image
var map_texture: ImageTexture
var _inner := PackedByteArray()  # how deep each tile lies in a bank, see _depths_in_banks()
var _painted := {}  # name of the first end of a face -> its share of the paint
var _raw_heights: Array[Dictionary] = []  # for each step of the view, and 8 more with the hidden places closed: tile -> how high the earth stands there
var _heights: Array[Dictionary] = []  # the same, smoothed
var walls := {}  # tile -> [middle, sprite, kind, tile], for every wall that can be seen
var veils := {}  # tile -> how far what stands there has faded, because it hides you or a danger
var _minded: Array[Vector2] = []  # you, and the vermin around: nothing may hide these
var _sight := 1.0  # the camera on its way to sight()
var _screen := Rect2()  # what the camera sees, and some room around it for what is tall or wide
var near := 0.0  # 1 while the camera is close to him, for the way down
var abyss := PointLight2D.new()  # what shines out of the crack
var _saved := -INF  # when Stubborn Mold last caught a blow, and how many it had
var _molds := 0
var _stage := Vector2.INF  # how far he staggers to where the crack has room; INF until it is known
var _daylight := Color.WHITE
var fetched := {}  # the pages for it: null while one is loading
static var _listed := {}  # see _all_art()
static var _kept := {}  # file -> what fetch() has loaded, null while it is loading
static var _kept_for := ""  # the boss of the strata it is for, and what he wears
static var _missing := []  # what it has not begun with
var page_dead := 0.0
var _aside := 0.0  # how far the camera has gone over to an interruption
var effects: Effects
var stretch := Vector2.ONE  # how the next body gives under a blow
var draw_time := 0.0  # milliseconds the last frame took to draw

const Model := preload("res://world3d/model.gd")
const Outfit := preload("res://ui/outfit.gd")
const Picture := preload("res://picture.gd")
const Settings := preload("res://ui/settings.gd")
const TORN_PAGE := preload("res://ui/pages/found.png")
const GROWN := ["roots", "comfy_rot", "mold", "spore_burst", "tunnel", "claw", "thorns", "sap", "pumpkin", "festering", "paws", "worm",
	"hedgehog", "boiling", "volunteers", "undertow", "unmade_bed", "snapdragons", "puncture", "good_arm", "lullaby", "nightshade"]  # which lies over which
const STEAM := {"boiling": [1.0, 0.78], "puncture": [0.68]}  # how large the clouds of each leak are
var _steam := {}  # growth -> for each of the eight sides: start x, y, end x, y and before or behind him, for every frame and leak
var _sprouting: Array[String] = []  # files being loaded while you pick
var outfit: Array[String] = ["undertaker"]  # the sheets he is drawn from, one over the other: see ui/outfit.gd

const TURN_TIME := 0.3  # one step of the view, an eighth of a circle
const TURN_HOLD := 0.35  # held this long, it keeps turning
static var turn := 0.0  # how far the land lies turned, clockwise; 0 at the start of every run
static var laid := GROUND  # GROUND, with that turn in it
static var _nearer := Vector2(1.0, 1.0)  # how much each flat axis comes towards you
var step := 0  # the last eighth it came to rest at, 0 to 7
var way := 0  # 1 or -1 while it glides on to the next
var glide := 0.0  # how far on, eased, 0 to 1
var _glide_time := 0.0
var _turns := 0  # taps still to follow
var _held := 0.0

@onready var world: Node2D = get_parent()


## One piece of an earth bank: a top, and a face where the outline of the bank runs through it.
class Bank:
	var spot: Vector2  # what it is sorted by
	var flats := PackedVector2Array()  # where each point stands on the ground
	var from := PackedInt32Array()  # the height of a point lies between those of two tiles ...
	var to := PackedInt32Array()
	var share := PackedFloat32Array()  # ... this far on from the first
	var closed := false  # part of a lid
	var clear := 0.0  # how far it has faded, 0 to 1
	var shades := PackedColorArray()
	var paint := PackedVector2Array()
	var faces: Array[PackedInt32Array] = []  # [point, next point, name of the first end, name of the second]
	var outs := PackedVector2Array()  # where each face looks
	var ends := PackedVector2Array()  # how far along the outline each face begins and ends, for its paint
	var heights := {}  # step of the view -> the height of each point
	var parts := {}  # step of the view -> its corners, colours and paint, and the room it takes, see _build_parts()
	var meshes := {}  # the same as a mesh, where it is drawn alone
	var drawn := -1  # the step for which the rest is right, or -1
	var top: PackedVector2Array
	var rims: Array[PackedVector2Array] = []
	var sides: Array[Array] = []  # [corners, shades, paint]


## Banks that lie side by side as seen from one step of the view: one mesh, because every mesh costs the same to draw.
class Strip:
	var banks: Array[Bank] = []  # from the back to the front
	var row := 0
	var from := 0.0  # the depth at which it is drawn
	var cut_at := []  # where something stands in it for good, and what it is cut into there
	var pieces: Array[Strip] = []
	var low := INF  # the depth of the first and the last
	var high := -INF
	var spots := Rect2()  # where they stand on the screen, without their height
	var box := Rect2()  # all of it
	var mesh: ArrayMesh
	var owner := 0  # the sealed room it belongs to ...
	var lid := false  # ... and whether it lies over it or shows it open
	var apart := 0  # the frame in which something stands in the middle of it, so that each bank is drawn alone


static func iso(flat_pos: Vector2) -> Vector2:
	return laid * flat_pos


static func flat(screen_pos: Vector2) -> Vector2:
	return laid.affine_inverse() * screen_pos


## Which way on the ground a push on the stick goes: up on the stick is up on the screen, and all ways are equally fast.
static func walk(stick: Vector2) -> Vector2:
	return stick.rotated(-PI / 4.0 - turn)


static func unwalk(direction: Vector2) -> Vector2:
	return direction.rotated(PI / 4.0 + turn)


static func set_turn(angle: float) -> void:
	turn = angle
	laid = GROUND * Transform2D(angle, Vector2.ZERO)
	_nearer = Vector2(laid.x.y, laid.y.y) * 2.0


## Turns the view while its button is tapped or held. Only the picture and the meaning of "up" change, never the rules.
func turn_view(delta: float) -> void:
	for pair: Array in [["turn", 1], ["turn_back", -1]] if world.over == "" and world.pulled() == 0.0 else []:
		if Input.is_action_just_pressed(pair[0]):
			_turns = clampi(_turns + pair[1], -2, 2)
			_held = 0.0
		elif Input.is_action_pressed(pair[0]):
			_held += delta
			if _held > TURN_HOLD and way == 0 and _turns == 0:
				_turns = pair[1]
	if way == 0 and _turns != 0:
		hint_left = minf(hint_left, 0.6)
		_hinted = true
		way = signi(_turns)
		_turns -= way
		_glide_time = 0.0
	if way == 0:
		return
	_glide_time += delta
	glide = smoothstep(0.0, TURN_TIME, _glide_time)
	if glide >= 1.0:
		step = posmod(step + way, 8)
		way = 0
		glide = 0.0
	_lay(step + way * glide)


## Lays the land at this many eighths of a turn.
func _lay(eighths: float) -> void:
	set_turn(eighths * PI / 4.0)
	ground.transform = laid
	ground.material.set_shader_parameter("up", laid.affine_inverse().basis_xform(Vector2.UP) / TILE)
	for painted in floors:
		painted.transform = laid * GROUND.affine_inverse()
	if _trodden != null:
		_trodden.transform = laid
		_squares.transform = laid
	for i in glows.size():
		glows[i].position = iso(glow_spots[i]) + Vector2(0, -16)


## What there is in art/. Read once.
static func _all_art() -> Dictionary:
	if _listed.is_empty():
		_listed = {"characters": {}, "props": {}, "textures": {}}
		if FileAccess.file_exists("res://art/sprites.json"):
			var listed: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json"))
			for group in _listed:
				for id in listed.get(group, {}):
					if Model.has(id) or _files(listed[group][id]).all(func(file): return ResourceLoader.exists("res://art/" + file)):
						_listed[group][id] = listed[group][id]
	return _listed


## Loads the pictures of a strata beside the game, before its world is built. Call it every frame; true once all are there.
## They are kept until that world has taken them, see _load_strata(). `more`: other files that will be needed.
static func fetch(strata: Dictionary, more: Array = []) -> bool:
	var who: String = strata.boss + str(Outfit.Ledger.wearing) + str(Outfit.tools) + str(Settings.preset("small"))
	if _kept_for != who:
		_kept_for = who
		var all := _all_art()
		var files := more.duplicate()
		for id in _cast(strata, Outfit.layers(all.characters)):
			if all.characters.has(id) and not Model.has(id):
				files.append_array(_files(all.characters[id]).map(_page))
		for id in all.props:
			files.append("res://art/" + all.props[id].file)
		for id in all.textures:
			if not id.begins_with("ground_") or id in _grounds(strata):
				files.append("res://art/" + all.textures[id].file)
		for file in _kept.keys():
			if _kept[file] != null and file not in files:
				_kept.erase(file)
		_missing = files.filter(func(file): return not _kept.has(file))
	var loading := 0
	for file: String in _kept:
		if _kept[file] == null:
			if ResourceLoader.load_threaded_get_status(file) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				loading += 1
			else:
				_kept[file] = ResourceLoader.load_threaded_get(file)
	while loading < 6 and not _missing.is_empty():
		var file: String = _missing.pop_back()
		if ResourceLoader.has_cached(file):
			_kept[file] = load(file)
		elif not _kept.has(file):
			ResourceLoader.load_threaded_request(file)
			_kept[file] = null
			loading += 1
	return loading == 0


func _ready() -> void:
	art = _all_art().duplicate()
	effects = Effects.new(self)
	for id in art.props:
		textures[id] = load("res://art/" + art.props[id].file)
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	var paint := ShaderMaterial.new()
	paint.shader = load("res://ground.gdshader")
	var rough := FastNoiseLite.new()
	rough.frequency = 0.03
	var channels := []
	for i in 3:
		rough.seed = 11 + i
		channels.append(rough.get_seamless_image(256, 256))
	var bytes := PackedByteArray()
	bytes.resize(256 * 256 * 3)
	for i in 3:
		var from: PackedByteArray = channels[i].get_data()  # one byte for each pixel
		var at := i
		for shade in from:
			bytes[at] = shade
			at += 3
	var mixed := Image.create_from_data(256, 256, false, Image.FORMAT_RGB8, bytes)
	var rough_texture := ImageTexture.create_from_image(mixed)
	paint.set_shader_parameter("noise", rough_texture)
	page.shader = load("res://page.gdshader")
	page.set_shader_parameter("noise", rough_texture)
	get_node("../PageLayer/Page").material = page
	ground.material = paint
	ground.show_behind_parent = true
	add_child(ground)
	lantern.texture = _light_texture(Color.BLACK)
	puff = _light_texture(Color(1, 1, 1, 0))
	lantern.color = Color("f2d9b0")
	add_child(lantern)
	abyss.texture = lantern.texture
	abyss.visible = false
	add_child(abyss)
	var over_all := CanvasLayer.new()
	over_all.layer = 2
	add_child(over_all)
	over_all.add_child(front)
	front.draw.connect(_draw_front)
	_daylight = get_node("../Darkness").color
	_half = Settings.preset("small")
	add_child(Picture.new(self))


## Where a page of a character lies: weak graphics cards get it at half its size.
static func _page(file: String) -> String:
	var half := "res://art/small/" + file
	return half if Settings.preset("small") and ResourceLoader.exists(half) else "res://art/" + file


## A page of half the size passes for a whole one: everything that draws from it goes on counting in the big one's pixels.
static func _whole(texture: Texture2D) -> Texture2D:
	if texture != null and texture.resource_path.begins_with("res://art/small/"):
		RenderingServer.texture_set_size_override(texture.get_rid(), texture.get_width() * 2, texture.get_height() * 2)
	return texture


## Someone picked another size in the settings.
func take_pages(half: bool) -> void:
	if half != _half:
		_half = half
		if not sheets.is_empty():
			sheets.clear()
			_load_strata()
			queue_redraw()  # behind the pause menu nothing else would
			front.queue_redraw()


static func _files(entry: Dictionary) -> Array:
	return entry.get("pages", [entry.get("file", "")])


## Whoever can turn up in a strata.
static func _cast(strata: Dictionary, wearing: Array[String]) -> Array:
	var cast: Array = wearing + ["gerald" if _all_art().characters.has("gerald") else "turnip", strata.boss, strata.boss + "_foot", strata.elite, strata.swarm]
	for region: String in strata.regions:
		for letter in Content.PACKS[region]:
			cast.append(load("res://world.gd").KIND_OF[letter])
	for wave: Array in strata.waves:
		cast.append_array(wave)
	return cast


static func _grounds(strata: Dictionary) -> Array:
	return strata.regions.map(func(region): return "ground_" + region) + ["ground_path", "ground_pool"]


## Loads the characters and grounds of this strata and lets go of the rest: all of them together are very large.
func _load_strata() -> void:
	Outfit.tools = {"hand": world.player.held.id, "back": world.player.worn.id}
	outfit = Outfit.layers(art.characters)
	var cast := _cast(world.strata, outfit) + _grown(world.player.mutations)
	for id in sheets.keys():
		if id not in cast:
			sheets.erase(id)
	for id in cast:
		_sheet(id)
	var grounds := _grounds(world.strata)
	for id in art.textures:
		if not id.begins_with("ground_") or id in grounds:
			if not textures.has(id):
				textures[id] = load("res://art/" + art.textures[id].file)
		else:
			textures.erase(id)
	for file in _kept.keys():
		if _kept[file] != null:
			_kept.erase(file)
	_kept_for = ""


## Back from the title, perhaps in other clothes: only the pages of what he wears stay loaded.
func _enter_tree() -> void:
	if is_node_ready():
		dress()


## Other clothes or other tools.
func dress() -> void:
	for id in outfit:
		sheets.erase(id)
	Outfit.tools = {"hand": world.player.held.id, "back": world.player.worn.id}
	outfit = Outfit.layers(art.characters)
	for id in outfit:
		_sheet(id)


## The pages of a character. One from another strata, like the bone moles on your side, is loaded when it first shows up.
func _sheet(id: String) -> Array:
	if not sheets.has(id) and art.characters.has(id):
		sheets[id] = _files(art.characters[id]).map(func(file): return _whole(load(_page(file))))
		if not sheets[id].all(is_instance_valid):
			push_warning("The pages of %s can't be loaded: a stand-in is drawn." % id)
			sheets[id] = []
	return sheets.get(id, [])


## A new grotto: forget the old lights and movement.
func reset() -> void:
	effects.clear()
	_load_strata()
	motion.clear()
	_stage = Vector2.INF
	fetched.clear()
	if world.descended == 0:
		near = 0.0
	veils.clear()
	for glow in glows:
		glow.queue_free()
	glows.clear()
	glow_spots.clear()
	step = 0
	way = 0
	_turns = 0
	set_turn(0.0)
	for mark in world.level.marks:
		if mark.kind == "L":
			_add_glow(mark.pos, Color("86d8b0"), 0.8, 1.0)
		elif mark.kind == "E":
			_add_glow(mark.pos, Color("e0705a"), 0.6, 1.2)
	for painted in floors:
		painted.queue_free()
	floors.clear()
	_inner = _depths_in_banks()
	_lay_ground()
	for y in range(0, world.level.size.y, PATCH):
		for x in range(0, world.level.size.x, PATCH):
			var painted := Node2D.new()
			painted.show_behind_parent = true
			painted.draw.connect(_paint_litter.bind(painted, Rect2i(x, y, PATCH, PATCH)))
			add_child(painted)
			floors.append(painted)
	if _trodden != null:
		_trodden.queue_free()
	_trodden = Node2D.new()
	_trodden.show_behind_parent = true
	_trodden.draw.connect(_paint_prints.bind(_trodden))
	add_child(_trodden)
	if _squares != null:
		_squares.queue_free()
	_squares = Node2D.new()
	_squares.show_behind_parent = true
	_squares.draw.connect(_paint_squares.bind(_squares))
	add_child(_squares)
	_close.clear()
	_beams.clear()
	_strips.clear()
	_soon.clear()
	_lamps = world.level.marks.filter(func(mark): return mark.kind == "L")
	_lay(0.0)
	if earth_paint == null:
		_mix_earth_paint()
	_shape_banks()
	_side_paint = _texture("cliff_side", Color("5b4234"))
	_top_paint = _texture("cliff_top", Color("3c2f2a"))
	_find_walls()
	_lids_of.clear()
	for tile: Vector2i in lids:
		if not _lids_of.has(lids[tile][1]):
			_lids_of[lids[tile][1]] = []
		_lids_of[lids[tile][1]].append(tile)
	_hide_places()
	_look_ahead(100000, 2000)
	for eighth in 8:
		_cut_strips(eighth)
	map = Image.create_empty(world.level.size.x, world.level.size.y, false, Image.FORMAT_RGBA8)
	map_texture = ImageTexture.create_from_image(map)


## Draws newly seen tiles onto the map.
func map_seen(fresh: Array[Vector2i]) -> void:
	if fresh.is_empty() or map == null:
		return
	for tile in fresh:
		var color: Color = Content.REGIONS[world.level.region_at(tile)].map
		match Level.WALL if _is_secret(tile) else world.level.tile_at(tile):
			Level.WALL, Level.CRACKED: color = Color("2a1f1a")
			Level.TREE: color = color.darkened(0.35)
			Level.POOL: color = Color("2f4038")
			Level.FENCE, Level.SHUT: color = Color("b0b0a8")
			Level.THORNS: color = Color("c04a78")
			_: color = color.lightened(0.3) if world.level.trail.has(tile) else color
		map.set_pixelv(tile, color)
	map_texture.update(map)


## Hidden places are not on the map until you have found them.
func _is_secret(tile: Vector2i) -> bool:
	return world.level.hollows.has(tile) and not world.level.is_found(world.level.hollows[tile])


## Call when a gate, thorn or cracked wall opens or closes.
func tiles_changed() -> void:
	_find_walls()


func _find_walls() -> void:
	walls.clear()
	_trees_before.clear()
	_ahead_done.clear()
	_beams.clear()
	_still_for.clear()
	var tiles: PackedByteArray = world.level.tiles
	var wide: int = world.level.size.x
	var into := {}  # a crack or thorns -> where the room behind lies
	for vault: Array in world.level.vaults:
		into[vault[0]] = Vector2(vault[1][4] - vault[0]).normalized()
	for i in tiles.size():
		var kind := tiles[i]
		if kind == Level.FLOOR or kind == Level.WALL or kind == Level.POOL:
			continue
		var tile := Vector2i(i % wide, i / wide)
		walls[tile] = [Level.middle(tile), _object_sprite(tile, kind), kind, tile, into.get(tile, Vector2.ZERO)]


func _object_sprite(tile: Vector2i, kind: int) -> String:
	match kind:
		Level.CRACKED: return "rubble" if art.props.has("rubble") else "wall_cracked"
		Level.THORNS: return "bramble" if art.props.has("bramble") else "thorns"
		Level.SHUT: return "gate_spikes" if art.props.has("gate_spikes") else "gate"
	var id: String = world.level.props[tile]
	if id == "rock":  # several stones: the place decides which
		var stones := ["rock", "rock1", "rock2", "rock3"].filter(func(stone): return stone == id or art.props.has(stone))
		return stones[_scatter(tile) % stones.size()]
	return id


func _texture(id: String, plain: Color) -> Texture2D:
	if not textures.has(id):
		var dot := Image.create_empty(4, 4, false, Image.FORMAT_RGB8)
		dot.fill(plain)
		textures[id] = ImageTexture.create_from_image(dot)
	return textures[id]


## One sheet of ground for the stack, all of them the same size.
func _paint(id: String, plain: Color) -> Image:
	var paint := _texture(id, plain).get_image()
	paint.convert(Image.FORMAT_RGBA8)
	if paint.get_size() != PAINT:
		paint.resize(PAINT.x, PAINT.y)
	paint.generate_mipmaps()  # the weak presets draw the ground smaller than it was painted
	return paint


## Hands the shader two small maps of what lies where, and the paint for each kind of ground.
func _lay_ground() -> void:
	var level = world.level
	if _paints_of != level.strata.boss:
		_paints_of = level.strata.boss
		var paints: Array[Image] = []
		for region: String in level.strata.regions:
			paints.append(_paint("ground_" + region, Content.REGIONS[region].map))
		paints.append(_paint("ground_path", Color("b09070")))
		paints.append(_paint("ground_pool", Color("2a4038")))
		var stack := Texture2DArray.new()
		stack.create_from_images(paints)
		ground.material.set_shader_parameter("paints", stack)
	ground.material.set_shader_parameter("earth", _texture("cliff_side", Color("5b4234")))
	# Every tile takes its share from the nine around it: 4 sixteenths from itself, 2 from its sides and 1 from its corners.
	# This runs over the whole world before each run, so it counts in whole numbers and writes bytes.
	var wide: int = level.size.x
	var high: int = level.size.y
	var regions: PackedByteArray = level.regions
	var ponds: PackedFloat32Array = level.ponds
	var trails := PackedByteArray()
	trails.resize(regions.size())
	for tile: Vector2i in level.trail:
		trails[tile.y * wide + tile.x] = 1
	var a := PackedByteArray()
	var b := PackedByteArray()
	a.resize(regions.size() * 4)
	b.resize(regions.size() * 4)
	var shares := PackedInt32Array([0, 0, 0, 0, 0])
	var at := 0
	for y in high:
		var above := -wide if y > 0 else 0
		var below := wide if y < high - 1 else 0
		for x in wide:
			var left := -1 if x > 0 else 0
			var right := 1 if x < wide - 1 else 0
			var own := regions[at]
			var up := at + above
			var down := at + below
			var spot := at * 4
			if regions[up] == own and regions[down] == own and regions[at + left] == own and regions[at + right] == own and regions[up + left] == own and regions[up + right] == own \
					and regions[down + left] == own and regions[down + right] == own:
				if own < 4:
					a[spot + own] = 255
				else:
					b[spot] = 255
			else:
				shares.fill(0)
				shares[own] += 4
				shares[regions[up]] += 2
				shares[regions[down]] += 2
				shares[regions[at + left]] += 2
				shares[regions[at + right]] += 2
				shares[regions[up + left]] += 1
				shares[regions[up + right]] += 1
				shares[regions[down + left]] += 1
				shares[regions[down + right]] += 1
				for i in 4:
					a[spot + i] = (shares[i] * 255 + 8) / 16
				b[spot] = (shares[4] * 255 + 8) / 16
			b[spot + 1] = ((trails[at] * 4 + (trails[up] + trails[down] + trails[at + left] + trails[at + right]) * 2 \
				+ trails[up + left] + trails[up + right] + trails[down + left] + trails[down + right]) * 255 + 8) / 16
			b[spot + 2] = roundi(ponds[at] * 255.0)
			b[spot + 3] = 255 if _inner[at] > 1 else 0  # under a bank: black, so nothing shows past the world's edge
			at += 1
	var kinds_a := Image.create_from_data(wide, high, false, Image.FORMAT_RGBA8, a)
	var kinds_b := Image.create_from_data(wide, high, false, Image.FORMAT_RGBA8, b)
	var paint: ShaderMaterial = ground.material
	paint.set_shader_parameter("kinds_a", ImageTexture.create_from_image(kinds_a))
	paint.set_shader_parameter("kinds_b", ImageTexture.create_from_image(kinds_b))
	paint.set_shader_parameter("tiles", Vector2(level.size))
	var past := Rect2(Vector2.ZERO, Vector2(level.size)).grow(40.0)  # it goes on beyond the last tile, as black as that one
	ground.polygon = PackedVector2Array([past.position * TILE, Vector2(past.end.x, past.position.y) * TILE, past.end * TILE, Vector2(past.position.x, past.end.y) * TILE])
	ground.texture = _texture("blank", Color.WHITE)  # a polygon without a texture ignores its uv; this one is 4 x 4
	var uv := PackedVector2Array()
	for corner in ground.polygon:
		uv.append(corner / TILE / Vector2(level.size) * 4.0)
	ground.uv = uv


## How many tiles of solid earth lie between each tile and open ground, up to 5, counted like a king moves. 0 is open
## ground. Once over the world from the top and once from the bottom: each tile knows it from those before it.
func _depths_in_banks(closed := false) -> PackedByteArray:
	var wide: int = world.level.size.x
	var high: int = world.level.size.y
	var tiles: PackedByteArray = world.level.tiles.duplicate()
	if closed:
		for tile: Vector2i in world.level.hollows:
			tiles[tile.y * wide + tile.x] = Level.WALL
	var depths := PackedByteArray()
	depths.resize(tiles.size())
	for y in high:
		for x in wide:
			var at := y * wide + x
			if tiles[at] != Level.WALL:
				continue
			var least := 4
			if x > 0:
				least = mini(least, depths[at - 1])
			if y > 0:
				least = mini(least, depths[at - wide])
				if x > 0:
					least = mini(least, depths[at - wide - 1])
				if x < wide - 1:
					least = mini(least, depths[at - wide + 1])
			depths[at] = least + 1
	for y in range(high - 1, -1, -1):
		for x in range(wide - 1, -1, -1):
			var at := y * wide + x
			var least := depths[at]
			if least < 2:
				continue
			if x < wide - 1:
				least = mini(least, depths[at + 1] + 1)
			if y < high - 1:
				least = mini(least, depths[at + wide] + 1)
				if x > 0:
					least = mini(least, depths[at + wide - 1] + 1)
				if x < wide - 1:
					least = mini(least, depths[at + wide + 1] + 1)
			depths[at] = least
	for y in high:
		for x: int in range(wide) if y < 4 or y > high - 5 else [0, 1, 2, 3, wide - 4, wide - 3, wide - 2, wide - 1]:
			var at := y * wide + x
			if depths[at] > 0 and depths[at] < 5:  # the world ends in the dark
				depths[at] = maxi(depths[at], 4 - mini(mini(x, y), mini(wide - 1 - x, high - 1 - y)))
	return depths


## `closed`: as it looks while the hidden places are.
func _is_earth(tile: Vector2i, closed := false) -> bool:
	return world.level.tile_at(tile) == Level.WALL or (closed and world.level.hollows.has(tile))


## Cuts the earth banks along their smooth outline into small pieces. How they look depends on the view, see _lay_bank().
func _shape_banks() -> void:
	var level = world.level
	_raw_heights.clear()
	_heights.clear()
	for i in 16:
		_raw_heights.append({})
		_heights.append({})
	var cells: Array[Vector2i] = []
	for y in range(0, level.size.y - 1):
		for x in range(0, level.size.x - 1):
			cells.append(Vector2i(x, y))
	banks = _cut_banks(cells, false)
	# The lids are cut in the same way, as if the hidden places had never been dug. They reach as far around them as the
	# daylight does into a bank.
	var owners := {}
	var nearest := {}
	for tile: Vector2i in level.hollows:
		for y in range(-6, 6):
			for x in range(-6, 6):
				var cell := (tile + Vector2i(x, y)).clamp(Vector2i.ZERO, level.size - Vector2i(2, 2))
				var far := tile.distance_squared_to(cell)
				if far < nearest.get(cell, 1000):
					nearest[cell] = far
					owners[cell] = level.hollows[tile]
	cells.assign(owners.keys())
	var closed := _cut_banks(cells, true)
	lids.clear()
	for cell in cells:
		lids[cell] = [closed.get(cell), owners[cell]]


func _cut_banks(cells: Array[Vector2i], closed: bool) -> Dictionary:
	var made := {}
	var level = world.level
	var field: PackedFloat32Array = level.lids if closed else level.banks
	const CORNERS := [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]
	var inner := _depths_in_banks(true) if closed else _inner
	var wide: int = level.size.x
	var regions: PackedByteArray = level.regions
	var tints: Array = level.strata.regions.map(func(region): return _earth_tint(region))
	var starts := {}  # end of a face -> [bank, face] that goes on from there
	for cell in cells:
		var at := cell.y * wide + cell.x
		var most := maxi(maxi(inner[at], inner[at + 1]), maxi(inner[at + wide], inner[at + wide + 1]))
		if most == 0 or (not closed and mini(mini(inner[at], inner[at + 1]), mini(inner[at + wide], inner[at + wide + 1])) > 4):
			continue
		var bank := Bank.new()
		bank.closed = closed
		var ends := PackedInt32Array()  # for points on the outline, the name of the edge they lie on; otherwise -1
		for i in 4:
			var a: Vector2i = cell + CORNERS[i]
			var b: Vector2i = cell + CORNERS[(i + 1) % 4]
			var at_a: int = a.y * level.size.x + a.x
			var at_b: int = b.y * level.size.x + b.x
			if field[at_a] > 0.5:
				_add_point(bank, a, at_a, at_a, 0.0, _bank_shade(inner[at_a], tints[regions[at_a]]))
				ends.append(-1)
			if (field[at_a] > 0.5) != (field[at_b] > 0.5):
				var share := (0.5 - field[at_a]) / (field[at_b] - field[at_a])
				_add_point(bank, Vector2(a).lerp(b, share), at_a, at_b, share, tints[regions[at_a]])
				ends.append(mini(at_a, at_b) * 2 + (1 if a.x == b.x else 0))
		if bank.flats.size() < 3:
			continue
		var centre := Vector2.ZERO
		for point in bank.flats:
			centre += point / bank.flats.size()
		bank.spot = centre
		for i in bank.flats.size():
			var j := (i + 1) % bank.flats.size()
			if ends[i] < 0 or ends[j] < 0:
				continue
			var out := bank.flats[i].direction_to(bank.flats[j]).orthogonal()
			starts[ends[i]] = [bank, bank.faces.size()]
			bank.faces.append(PackedInt32Array([i, j, ends[i], ends[j]]))
			bank.outs.append(out if out.dot(bank.flats[i] - centre) > 0.0 else -out)
			bank.ends.append(Vector2.ZERO)
			bank.spot = (bank.flats[i] + bank.flats[j]) / 2.0
		made[cell] = bank
	if closed:  # painted like the open ones, wherever both have the same face
		for name: int in starts:
			starts[name][0].ends[starts[name][1]] = _painted.get(name, Vector2(0, 0.13))
	else:
		_measure_outlines(starts)
	return made


func _add_point(bank: Bank, tile: Vector2, from: int, to: int, share: float, shade: Color) -> void:
	var at := (tile + Vector2(0.5, 0.5)) * TILE
	bank.flats.append(at)
	bank.from.append(from)
	bank.to.append(to)
	bank.share.append(share)
	bank.shades.append(shade)
	bank.paint.append(GROUND * at / Vector2(512, 256))


## The paint on the faces runs along the outline, so that it stays where it is on the earth when the view turns. Every
## outline ends where it began, so its length is made a whole number of pictures.
func _measure_outlines(starts: Dictionary) -> void:
	_painted.clear()
	const PICTURE := 362.0  # ground covered by one width of the paint
	for first: int in starts.keys():
		var chain := []
		var length := 0.0
		var end := first
		while starts.has(end):
			var link: Array = starts[end]
			starts.erase(end)
			var bank: Bank = link[0]
			var face := bank.faces[link[1]]
			var long := bank.flats[face[0]].distance_to(bank.flats[face[1]])
			bank.ends[link[1]] = Vector2(length, length + long)
			length += long
			chain.append(link)
			end = face[3]
		var fit := maxf(roundf(length / PICTURE), 1.0) / maxf(length, 1.0)
		for link: Array in chain:
			link[0].ends[link[1]] *= fit
			_painted[link[0].faces[link[1]][2]] = link[0].ends[link[1]]


static func _bank_shade(inner: int, tint: Color) -> Color:
	var light: float = [1.0, 0.97, 0.76, 0.4, 0.0, 0.0][inner]
	return Color(tint * light, 1.0)


## Floors differ a lot in brightness, and the top of a bank has to be clearly darker than its own floor without turning
## into a black hole: so its tint is worked out from the two pictures.
func _earth_tint(region: String) -> Color:
	if not earths.has(region):
		var light := func(id: String, plain: Color) -> float:
			var picture := _texture(id, plain).get_image()
			var sum := 0.0
			for i in 400:
				sum += picture.get_pixel(i * 37 % picture.get_width(), i * 53 % picture.get_height()).get_luminance() / 400.0
			return sum
		var share: float = BANK_SHARE * light.call("ground_" + region, Content.REGIONS[region].map) / light.call("cliff_top", Color("3c2f2a"))
		earths[region] = Color(BANK_COOL * share, 1.0)
	return earths[region]


## How high the earth stands at a tile when seen from this step of the view: low where it has something behind it to see,
## tall where it has not. Worked out when first needed.
func _height(eighth: int, tile: int) -> float:
	var known = _heights[eighth].get(tile)
	if known != null:
		return known
	var wide: int = world.level.size.x
	var total := 0.0
	var count := 0.0
	for y in range(tile / wide - 1, tile / wide + 2):
		for x in range(tile % wide - 1, tile % wide + 2):
			var raw := _raw_height(eighth, Vector2i(x, y))
			if raw > 0.0:
				total += raw
				count += 1.0
	var height := total / count if count > 0.0 else 0.0
	_heights[eighth][tile] = height
	return height


func _raw_height(eighth: int, tile: Vector2i) -> float:
	var known = _raw_heights[eighth].get(tile)
	if known != null:
		return known
	var raw := 0.0
	var closed := eighth > 7
	if _is_earth(tile, closed):
		raw = 74.0
		for behind: Vector2i in [Vector2i(-1, 0), Vector2i(-2, 0)] if eighth % 2 == 1 else [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(-2, -1), Vector2i(-1, -2)]:
			for quarter in eighth % 8 / 2:
				behind = Vector2i(behind.y, -behind.x)
			if world.level.inside(tile + behind) and not _is_earth(tile + behind, closed):
				raw = 24.0
			elif not world.level.inside(tile - behind * 2):  # the last earth before the dark: tall, it would not reach down to it
				raw = 24.0
		raw += _scatter(tile) % 19
	_raw_heights[eighth][tile] = raw
	return raw


func _bank_heights(bank: Bank, eighth: int) -> PackedFloat32Array:
	if not bank.heights.has(eighth):
		var tall := PackedFloat32Array()
		var known := eighth + 8 if bank.closed else eighth
		for i in bank.flats.size():
			tall.append(lerpf(_height(known, bank.from[i]), _height(known, bank.to[i]), bank.share[i]))
		bank.heights[eighth] = tall
	return bank.heights[eighth]


## Works out what a bank looks like from here: its top, and those faces that look towards us.
func _lay_bank(bank: Bank) -> void:
	bank.drawn = step
	var tall := _bank_heights(bank, step)
	var feet := laid * bank.flats
	bank.top = feet.duplicate()
	for i in tall.size():
		bank.top[i].y -= tall[i]
	bank.rims.clear()
	bank.sides.clear()
	for k in bank.faces.size():
		var i := bank.faces[k][0]
		var j := bank.faces[k][1]
		bank.rims.append(PackedVector2Array([bank.top[i], bank.top[j]]))
		var out := bank.outs[k]
		if out.dot(_nearer) <= 0.02:
			continue
		var light := clampf(0.8 - laid.basis_xform(out).x * 0.22, 0.5, 1.0)
		var bright := Color(BANK_FACE * light, 1.0)
		bank.sides.append([PackedVector2Array([bank.top[i], bank.top[j], feet[j], feet[i]]), PackedColorArray([bright, bright, bright * 0.7, bright * 0.7]),
			PackedVector2Array([Vector2(bank.ends[k].x, 0), Vector2(bank.ends[k].y, 0), Vector2(bank.ends[k].y, minf(tall[j] / 104.0, 1.0)), Vector2(bank.ends[k].x, minf(tall[i] / 104.0, 1.0))]),
			PackedVector2Array([feet[i], feet[j], feet[j] + Vector2(0, FOOT), feet[i] + Vector2(0, FOOT)])])


func _draw_bank(bank: Bank) -> void:
	if way != 0:
		_draw_turning(bank)
		return
	if bank.clear == 0.0:
		if not bank.meshes.has(step) and (_to_build > 0 or bank.parts.has(step)):
			if not bank.parts.has(step):
				_to_build -= 1
				_build_parts(bank)
			bank.meshes[step] = _mesh_of([bank.parts[step]])
		if bank.meshes.has(step):
			draw_mesh(bank.meshes[step], earth_paint, Transform2D.IDENTITY, Color(2, 2, 2))
			return
	if bank.drawn != step:
		_lay_bank(bank)
	var there := 1.0 - bank.clear
	for side in bank.sides:
		draw_primitive(side[3], [Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)], [])
		draw_primitive(side[0], side[1] if there == 1.0 else _faded(side[1], there), side[2], _texture("cliff_side", Color("5b4234")))
		draw_line(side[0][3], side[0][2], Color(0.07, 0.04, 0.05, 0.55 * there), 3.0)
	var shades := bank.shades if there == 1.0 else _faded(bank.shades, there)
	if bank.top.size() <= 4:
		draw_primitive(bank.top, shades, bank.paint, _texture("cliff_top", Color("3c2f2a")))
	else:
		draw_polygon(bank.top, shades, bank.paint, _texture("cliff_top", Color("3c2f2a")))
	for rim in bank.rims:
		draw_line(rim[0], rim[1], Color(0.07, 0.04, 0.05, 0.9 * there), 2.5)
	for side in bank.sides:  # the edge towards you catches the light
		draw_line(side[0][0] - Vector2(0, 3), side[0][1] - Vector2(0, 3), Color(BANK_RIM, 0.75 * there), 2.5)


## The same between two steps of the view. Every bank on the screen comes through here in every frame of a turn, so it
## keeps nothing and draws lines of one colour together.
func _draw_turning(bank: Bank) -> void:
	var here := _bank_heights(bank, step)
	var next := _bank_heights(bank, posmod(step + way, 8))
	var there := 1.0 - bank.clear
	var feet := laid * bank.flats
	var top := feet.duplicate()
	for i in here.size():
		top[i].y -= lerpf(here[i], next[i], glide)
	var rims := PackedVector2Array()
	var edges := PackedVector2Array()
	for k in bank.faces.size():
		var i := bank.faces[k][0]
		var j := bank.faces[k][1]
		rims.append(top[i])
		rims.append(top[j])
		var out := bank.outs[k]
		if out.dot(_nearer) <= 0.02:
			continue
		edges.append(top[i] - Vector2(0, 3))
		edges.append(top[j] - Vector2(0, 3))
		var light := clampf(0.8 - laid.basis_xform(out).x * 0.22, 0.5, 1.0)
		var bright := Color(BANK_FACE * light, 1.0)
		var low := bright * 0.7
		if there < 1.0:
			bright.a = there
			low.a = there
		var ends := bank.ends[k]
		draw_primitive([feet[i], feet[j], feet[j] + Vector2(0, FOOT), feet[i] + Vector2(0, FOOT)], [Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)], [])
		draw_primitive([top[i], top[j], feet[j], feet[i]], [bright, bright, low, low],
			[Vector2(ends.x, 0), Vector2(ends.y, 0), Vector2(ends.y, minf((feet[j].y - top[j].y) / 104.0, 1.0)), Vector2(ends.x, minf((feet[i].y - top[i].y) / 104.0, 1.0))], _side_paint)
		draw_line(feet[i], feet[j], Color(0.07, 0.04, 0.05, 0.55 * there), 3.0)
	var shades := bank.shades if there == 1.0 else _faded(bank.shades, there)
	if top.size() <= 4:
		draw_primitive(top, shades, bank.paint, _top_paint)
	else:
		draw_polygon(top, shades, bank.paint, _top_paint)
	if not rims.is_empty():
		draw_multiline(rims, Color(0.07, 0.04, 0.05, 0.9 * there), 2.5)
	if not edges.is_empty():  # the edge towards you catches the light
		draw_multiline(edges, Color(BANK_RIM, 0.75 * there), 2.5)


## Puts the banks into strips for one step of the view: rows as deep as a tile, from the back to the front, cut into
## lengths. Those over hidden places stay alone, because they come and go with every turn. A sealed room opens once: it
## has strips of its own, for before and after.
func _cut_strips(eighth: int) -> void:
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	var nearer := Vector2(lies.x.y, lies.y.y) * 2.0
	var by_place := {}
	var all := []  # [tile, bank, the sealed room it belongs to, whether it is the lid over it]
	for tile: Vector2i in banks:
		var owner: int = lids[tile][1] if lids.has(tile) else 0
		if owner == 0 or owner >= Level.SEALED:
			all.append([tile, banks[tile], owner, false])
	for tile: Vector2i in lids:
		if lids[tile][1] >= Level.SEALED and lids[tile][0] != null:
			all.append([tile, lids[tile][0], lids[tile][1], true])
	for one: Array in all:
		var bank: Bank = one[1]
		var depth := bank.spot.dot(nearer)
		var at := lies * bank.spot
		var place := [floori(depth / TILE), floori(at.x / 800.0), one[2], one[3]]
		var strip: Strip = by_place.get(place)
		if strip == null:
			strip = Strip.new()
			strip.row = place[0]
			strip.owner = one[2]
			strip.lid = one[3]
			strip.spots = Rect2(at, Vector2.ZERO)
			by_place[place] = strip
		strip.banks.append(bank)
		strip.low = minf(strip.low, depth)
		strip.high = maxf(strip.high, depth)
		strip.spots = strip.spots.expand(at)
	for strip: Strip in by_place.values():
		strip.banks.sort_custom(func(a, b): return a.spot.dot(nearer) < b.spot.dot(nearer))
		strip.from = strip.low - 0.01
	_strips[eighth] = by_place.values()


func _cut_up(strip: Strip, at: Array) -> void:
	strip.cut_at = at
	strip.pieces.clear()
	var next := 0
	for bank in strip.banks:
		var depth := _depth(bank.spot)
		var begins := strip.pieces.is_empty()
		while next < at.size() and at[next] <= depth:  # at the same depth the bank comes second
			next += 1
			begins = true
		if begins:
			var piece := Strip.new()
			piece.row = strip.row
			piece.low = depth
			piece.from = maxf(depth - 0.01, at[next - 1] + 0.001 if next > 0 else -INF)
			piece.spots = Rect2(iso(bank.spot), Vector2.ZERO)
			strip.pieces.append(piece)
		strip.pieces[-1].banks.append(bank)
		strip.pieces[-1].high = depth


func _draw_strip(strip: Strip) -> void:
	if strip.apart == _frame:  # its banks are drawn one by one, among whatever stands there
		return
	if strip.mesh == null:
		_build_strip(strip)
	if strip.mesh != null:
		draw_mesh(strip.mesh, earth_paint, Transform2D.IDENTITY, Color(2, 2, 2))
		return
	for bank in strip.banks:
		_draw_bank(bank)


## As much of it as may still be built in this frame.
func _build_strip(strip: Strip) -> void:
	for bank in strip.banks:
		if not bank.parts.has(step):
			if _to_build <= 0:
				return
			_to_build -= 1
			_build_parts(bank)
	strip.box = strip.banks[0].parts[step][3]
	for bank in strip.banks:
		strip.box = strip.box.merge(bank.parts[step][3])
	strip.mesh = _mesh_of(strip.banks.map(func(bank): return bank.parts[step]))


## Whether something at this depth, taking this much room, stands between the banks of a strip: behind one that would hide
## it. Otherwise it makes no difference that the strip is drawn first.
func _is_among(strip: Strip, depth: float, box: Rect2) -> bool:
	if depth < strip.low or depth > strip.high or strip.apart == _frame:
		return false
	if strip.mesh != null and not strip.box.intersects(box):
		return false
	for i in range(strip.banks.size() - 1, -1, -1):
		var bank := strip.banks[i]
		if _depth(bank.spot) < depth:  # at the same depth the bank comes second
			return false
		if bank.parts.has(step):
			if bank.parts[step][3].intersects(box):
				return true
		elif Rect2(iso(bank.spot) - Vector2(80, 150), Vector2(160, 210)).intersects(box):
			return true
	return false


## The same as _draw_bank() draws piece by piece, as one list of corners. Its colours are halved: a mesh keeps none above 1.
func _build_parts(bank: Bank) -> void:
	if bank.drawn != step:
		_lay_bank(bank)
	var points := PackedVector2Array()
	var shades := PackedColorArray()
	var paint := PackedVector2Array()
	var add := func(corners: PackedVector2Array, colors: PackedColorArray, spots: PackedVector2Array) -> void:
		var order := PackedInt32Array([0, 1, 2]) if corners.size() == 3 else PackedInt32Array([0, 1, 2, 0, 2, 3]) if corners.size() == 4 else Geometry2D.triangulate_polygon(corners)
		for i in order:
			points.append(corners[i])
			shades.append(Color(colors[i] * 0.5, colors[i].a))
			paint.append(spots[i] / Vector2(earth_paint.get_size()))
	var plain := func(corners: PackedVector2Array, above: Color, below: Color) -> void:
		var white := Vector2(6, PAINT_WHITE + 6)
		add.call(corners, PackedColorArray([above, above, below, below]), PackedVector2Array([white, white, white, white]))
	var line := func(from: Vector2, to: Vector2, color: Color, wide: float) -> void:
		var side := (from - to).orthogonal().normalized() * wide / 2.0
		plain.call(PackedVector2Array([from + side, from - side, to - side, to + side]), color, color)
	for side in bank.sides:
		plain.call(side[3], Color(0.03, 0.02, 0.05, 0.6), Color(0.03, 0.02, 0.05, 0.0))
		var whole := floorf(minf(side[2][0].x, side[2][1].x))
		add.call(side[0], side[1], Transform2D(0.0, Vector2(PAINT_SIDE.size), 0.0, Vector2(PAINT_SIDE.position) - Vector2(whole * PAINT_SIDE.size.x, 0)) * side[2])
		line.call(side[0][3], side[0][2], Color(0.07, 0.04, 0.05, 0.55), 3.0)
	var least := bank.paint[0]
	for spot in bank.paint:
		least = least.min(spot)
	add.call(bank.top, bank.shades, Transform2D(0.0, Vector2(PAINT_TOP.size), 0.0, -least.floor() * Vector2(PAINT_TOP.size)) * bank.paint)
	for rim in bank.rims:
		line.call(rim[0], rim[1], Color(0.07, 0.04, 0.05, 0.9), 2.5)
	for side in bank.sides:
		line.call(side[0][0] - Vector2(0, 3), side[0][1] - Vector2(0, 3), Color(BANK_RIM, 0.75), 2.5)
	var box := Rect2(points[0], Vector2.ZERO)
	for point in points:
		box = box.expand(point)
	bank.parts[step] = [points, shades, paint, box]


static func _mesh_of(parts: Array) -> ArrayMesh:
	var points := PackedVector2Array()
	var shades := PackedColorArray()
	var paint := PackedVector2Array()
	for part: Array in parts:
		points.append_array(part[0])
		shades.append_array(part[1])
		paint.append_array(part[2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_COLOR] = shades
	arrays[Mesh.ARRAY_TEX_UV] = paint
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Both paints run on past their edges here by more than one bank is wide, because a part of a picture cannot repeat.
func _mix_earth_paint() -> void:
	var mixed := Image.create_empty(PAINT_TOP.size.x + 256, PAINT_WHITE + 12, false, Image.FORMAT_RGBA8)
	for pair: Array in [[_texture("cliff_top", Color("3c2f2a")), PAINT_TOP, Vector2i(256, 128)], [_texture("cliff_side", Color("5b4234")), PAINT_SIDE, Vector2i(256, 2)]]:
		var picture: Image = pair[0].get_image()
		picture.convert(Image.FORMAT_RGBA8)
		if picture.get_size() != pair[1].size:
			picture.resize(pair[1].size.x, pair[1].size.y)
		for y in 2:
			for x in 2:
				var part := Vector2i(pair[2].x if x == 1 else pair[1].size.x, pair[2].y if y == 1 else pair[1].size.y)
				mixed.blit_rect(picture, Rect2i(Vector2i.ZERO, part), pair[1].position + Vector2i(x, y) * pair[1].size)
	mixed.fill_rect(Rect2i(0, PAINT_WHITE, 12, 12), Color.WHITE)
	earth_paint = ImageTexture.create_from_image(mixed)


## Works out the heights of the banks around him for a turn to either side, a few in each frame, so that a turn does not
## begin with all of them at once.
func _look_ahead(most: int, tiles: int) -> void:
	const NEAR := 18
	const ACROSS := NEAR * 2 + 1
	if tiles < 100:  # in the game, not before it
		if _to_build > 9 and not _soon.is_empty():
			_to_build = 3
			_build_strip(_soon[-1])
			if _soon[-1].mesh != null:
				_soon.pop_back()
			return
	var middle := Level.tile_of(world.player.position) - Vector2i(NEAR, NEAR)
	if _ahead_of != [middle, step]:
		_ahead_of = [middle, step]
		_ahead_left = ACROSS * ACROSS
	if _ahead_done.is_empty():
		_ahead_done.resize(world.level.size.x * world.level.size.y)
	for i in tiles:
		if _ahead_left <= 0:  # all of it is there
			return
		_ahead_left -= 1
		_ahead = (_ahead + 1) % (ACROSS * ACROSS)
		var tile := middle + Vector2i(_ahead % ACROSS, _ahead / ACROSS)
		if tile.x < 0 or tile.y < 0 or tile.x >= world.level.size.x or tile.y >= world.level.size.y:
			continue
		var at: int = tile.y * world.level.size.x + tile.x
		if _ahead_done[at] == step + 1:
			continue
		_ahead_done[at] = step + 1
		var lid = lids.get(tile)
		for bank: Bank in [banks.get(tile), lid[0] if lid != null else null]:
			if bank == null:
				continue
			for side in [1, 7]:
				if not bank.heights.has((step + side) % 8):
					_bank_heights(bank, (step + side) % 8)
					most -= 1
		if most <= 0:
			return


static func _faded(shades: PackedColorArray, there: float) -> PackedColorArray:
	var faded := shades.duplicate()
	for i in faded.size():
		faded[i].a = there
	return faded


# ---------------------------------------------------------------- hidden places

## From the usual side and its two neighbours a hidden place looks like the solid ground it was dug into. Only its clues
## show: smoke or a glint above it, and footprints that leave a trail and end at a wall.
func _hide_places() -> void:
	shut.clear()
	_mapped.clear()
	prints.clear()
	hint_left = 0.0
	_hinted = world.progress.runs > 0 or world.progress.strata > 0 or world.level.mouths.is_empty()
	var open: Dictionary = world.level._flood(Level.tile_of(world.player.position))
	for i in world.level.vaults.size():
		shut[Level.SEALED + i] = 1.0
	for index: int in world.level.mouths:
		shut[index] = 1.0
		var place: Dictionary = world.level.places[index]
		if place.type == "evening":  # wide and white: there was no light and shade then
			_add_glow(place.pos, Color("c8d0ff"), 0.12, 2.4)
		else:
			_add_glow(place.pos, Color("ffb468"), 0.75 if place.type == "hollow" else 0.5, 0.8 if place.type == "hollow" else 0.45)
		_lead_prints(world.level.mouths[index][0], open)


## Somebody left the nearest trail here and never came back. Hidden places lie at the edge of the world, and the trails
## are where everybody walks.
func _lead_prints(mouth: Vector2i, open: Dictionary) -> void:
	var from := mouth
	var least := INF
	for tile: Vector2i in world.level.trail:
		if tile.distance_squared_to(mouth) < least and open.has(tile):
			least = tile.distance_squared_to(mouth)
			from = tile
	var route: PackedVector2Array = world.level.paths.get_point_path(from, mouth)
	var line := Curve2D.new()  # nobody walks in squares
	for i in route.size():
		var middle := Vector2.ZERO
		var few := mini(3, mini(i, route.size() - 1 - i))
		for near in range(i - few, i + few + 1):
			middle += route[near] / (few * 2 + 1)
		line.add_point(middle)
	for i in range(2, int(line.get_baked_length() / 21.0) - 1):
		var at := line.sample_baked(i * 21.0)
		var ahead := at.direction_to(line.sample_baked(i * 21.0 + 12.0))
		at += ahead.orthogonal() * ((6.0 if i % 2 == 0 else -6.0) + 5.0 * sin(i * 0.4))
		if world.level.tile_at(Level.tile_of(at)) == Level.FLOOR:
			prints.append([at, ahead])


## Whether this spot lies in a hidden place that is closed at the moment, so that nothing there is drawn.
func _is_covered(at: Vector2) -> bool:
	var index: int = world.level.hollows.get(Level.tile_of(at), -1)
	return index >= 0 and shut[index] > 0.5


## Whether something here has to be drawn: near enough to the screen, and not in a place that is closed.
func _shows(at: Vector2) -> bool:
	return _screen.has_point(iso(at)) and not _is_covered(at)


## They open while you look from another side, for good once you have been in there, and for whatever comes after you.
## Sealed rooms open only with the crack or the thorns in front of them, or around whoever got in some other way.
func _open_places(delta: float) -> void:
	var from_front := posmod(step + way, 8) in [7, 0, 1]
	var entered := {}
	entered[world.level.hollows.get(Level.tile_of(world.player.position), -1)] = true
	if from_front:
		for enemy in world.enemies:
			if enemy.alert:
				entered[world.level.hollows.get(Level.tile_of(enemy.position), -1)] = true
	for index: int in shut:
		var found: bool = world.level.is_found(index)
		var closed: bool = (from_front or index >= Level.SEALED) and not found and not entered.has(index)
		shut[index] = move_toward(shut[index], 1.0 if closed else 0.0, delta / TURN_TIME)
		if found and not _mapped.has(index):
			_mapped[index] = true
			var fresh: Array[Vector2i] = []
			fresh.assign(world.level.hollows.keys().filter(func(tile): return world.level.hollows[tile] == index and world.level.is_seen(tile)))
			map_seen(fresh)
	# In the very first run, one line teaches the turn: at the first footprints, or after a minute.
	hint_left = maxf(hint_left - delta, 0.0)
	if not _hinted and world.time > 6.0:
		if world.time > 60.0 or prints.any(func(print_at): return print_at[0].distance_to(world.player.position) < 3.0 * TILE):
			_hinted = true
			hint_left = 8.0


## All of them in one piece: as many circles would cost as much as everything else on the ground.
func _paint_prints(canvas: Node2D) -> void:
	const CORNERS := 64
	var points := PackedVector2Array()
	var colors := PackedColorArray()
	var order := PackedInt32Array()
	for print_at: Array in prints:
		var lies := Transform2D(print_at[1].angle(), print_at[0])
		for sole: Array in [[Vector2(4, 0), 5.2], [Vector2(-5.5, 0), 3.9]]:  # with a pale rim, where the light catches it
			for circle: Array in [[sole[0] + Vector2(1.2, 1.2), sole[1] + 0.8, Color(0.75, 0.68, 0.58, 0.22)], [sole[0], sole[1], Color(0.05, 0.03, 0.04, 0.62)]]:
				var first := points.size()
				for i in CORNERS:
					points.append(lies * (circle[0] + Vector2.from_angle(i * TAU / CORNERS) * circle[1]))
					colors.append(circle[2])
				for i in range(1, CORNERS - 1):
					order.append_array([first, first + i, first + i + 1])
	if not points.is_empty():
		RenderingServer.canvas_item_add_triangle_array(canvas.get_canvas_item(), order, points, colors)


## The first evening had brown squares in a dark frame. Here one square is one tile, and nothing is softened at the edge.
func _paint_squares(canvas: Node2D) -> void:
	const FRAME := 14.0  # as far as a bank may draw back from its tile
	var room: Rect2i = world.level.evening
	if not room.has_area():
		return
	canvas.draw_rect(Rect2(Vector2(room.position) * TILE, Vector2(room.size) * TILE).grow(FRAME), Color("251914"))
	for y in range(room.position.y, room.end.y):
		for x in range(room.position.x, room.end.x):
			canvas.draw_rect(Rect2(Vector2(x, y) * TILE, Vector2(TILE, TILE)), Color("5e4d45") if (x + y) % 2 == 0 else Color("4f4039"))


## A thread of smoke over a mini dungeon, a glint over a nook. They stand above the ground that hides them.
func _draw_clues() -> void:
	for index: int in world.level.mouths:
		var place: Dictionary = world.level.places[index]
		if place.visited:
			continue
		var at := iso(place.pos)
		if not _screen.grow(320.0).has_point(at):
			continue
		if place.type == "hollow":
			var glimmer := 0.3 + 0.05 * sin(world.time * 5.0) + 0.04 * sin(world.time * 8.3)
			draw_texture_rect(puff, Rect2(at + Vector2(-110, -125), Vector2(220, 110)), false, Color(1.0, 0.62, 0.28, glimmer * shut[index]))
			for i in 26:
				var high := fmod(world.time * 0.055 + i / 26.0, 1.0)
				var wide := 11.0 + 44.0 * high
				var drift := Vector2(sin(high * 7.0 - world.time * 0.5) * 20.0 * high + high * 26.0, -58.0 - 215.0 * high)
				draw_texture_rect(puff, Rect2(at + drift - Vector2(wide, wide * 1.3) / 2.0, Vector2(wide, wide * 1.3)), false, Color(0.87, 0.82, 0.78, 0.62 * minf(high * 8.0, 1.0) * (1.0 - high)))
		else:
			var beat := fmod(world.time + index * 0.7, 2.6)
			if beat < 0.7 and shut[index] > 0.0:
				var long := 17.0 * sin(PI * beat / 0.7)
				var glint := at + Vector2(6, -78)
				for arm: Vector2 in [Vector2(1, 0), Vector2(0, 1.4)]:
					draw_line(glint - arm * long, glint + arm * long, Color(1.0, 0.93, 0.65, 0.95), 2.4)
				draw_circle(glint, 2.0 + long * 0.16, Color(1.0, 0.97, 0.85))


## Leaves, twigs and pebbles, scattered where the ground is dry. They lie flat, so the whole patch turns with the ground.
func _paint_litter(canvas: Node2D, area: Rect2i) -> void:
	var litter: Array = art.props.keys().filter(func(id): return id.begins_with("decal") and (world.progress.strata == 0 or not id.begins_with("decal_leaf")))
	if litter.is_empty():
		return
	var sheet := _decal_sheet()
	var whole := sheet.get_size()
	var points := PackedVector2Array()
	var places := PackedVector2Array()
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var tile := Vector2i(x, y)
			var roll := _scatter(tile)
			var at := Level.middle(tile) + Vector2(roll % 41 - 20, roll % 37 - 18)
			if roll % 9 < 2 and world.level.tile_at(tile) == Level.FLOOR and world.level.depth_at(world.level.ponds, at) < 0.3:
				var id: String = litter[roll % litter.size()]
				var prop: Dictionary = art.props[id]
				var scaled := ART_SCALE * (0.7 + (roll % 40) * 0.012)
				var box := Rect2(GROUND * at - Vector2(prop.anchor[0], prop.anchor[1]) * scaled, Vector2(prop.size[0], prop.size[1]) * scaled)
				var cut: Rect2 = _decals[id]
				for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
					points.append(box.position + box.size * corner)
					places.append((cut.position + cut.size * corner) / whole)
	if points.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = places
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	canvas.set_meta("mesh", mesh)
	canvas.draw_mesh(mesh, sheet)


## All litter in one picture, so that a whole patch is drawn at once. Each piece has a rim of what lies past its edges
## when a picture repeats.
func _decal_sheet() -> Texture2D:
	if not _decals.has("sheet"):
		var ids: Array = art.props.keys().filter(func(id): return id.begins_with("decal"))
		var room := Vector2i.ZERO
		for id: String in ids:
			room = Vector2i(maxi(room.x, textures[id].get_width() + 4), room.y + textures[id].get_height() + 4)
		var mixed := Image.create_empty(room.x, room.y, false, Image.FORMAT_RGBA8)
		var y := 0
		for id: String in ids:
			var picture: Image = textures[id].get_image()
			picture.convert(Image.FORMAT_RGBA8)
			var large := picture.get_size()
			var cell := Image.create_empty(large.x + 4, large.y + 4, false, Image.FORMAT_RGBA8)
			for across in [-1, 0, 1]:
				for down in [-1, 0, 1]:
					cell.blit_rect(picture, Rect2i(Vector2i.ZERO, large), Vector2i(2, 2) + large * Vector2i(across, down))
			mixed.blit_rect(cell, Rect2i(Vector2i.ZERO, cell.get_size()), Vector2i(0, y))
			_decals[id] = Rect2(2, y + 2, large.x, large.y)
			y += cell.get_height()
		_decals.sheet = ImageTexture.create_from_image(mixed)
	return _decals.sheet


static func _scatter(tile: Vector2i) -> int:
	return absi(tile.x * 7349 + tile.y * 9151 + tile.x * tile.y * 31) % 1013


func _add_glow(at: Vector2, color: Color, energy: float, reach: float) -> void:
	var glow := PointLight2D.new()
	glow.texture = lantern.texture
	glow.position = iso(at) + Vector2(0, -16)
	glow.color = color
	glow.energy = energy
	glow.scale = Vector2(reach, reach * 0.62)
	add_child(glow)
	glows.append(glow)
	glow_spots.append(at)


static func _light_texture(rim: Color) -> Texture2D:
	var fade := Gradient.new()
	fade.set_color(0, Color.WHITE)
	fade.set_color(1, rim)
	var texture := GradientTexture2D.new()
	texture.gradient = fade
	texture.width = 512
	texture.height = 512
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	return texture


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	var player = world.player
	var reach: float = (0.7 if "candle" in player.relics else 1.25 if "wick" in player.relics else 1.0) * (1.4 if player.lying else 2.6)
	lantern.position = iso(_shown(player)) + Vector2(0, -28)
	lantern.scale = lantern.scale.move_toward(Vector2(reach, reach * 0.62), delta * 4.0)
	lantern.energy = move_toward(lantern.energy, 0.6 if _pull_time() >= 0.0 else 0.55 if player.lying else 0.86, delta * 2.0)
	clock += delta
	ground.material.set_shader_parameter("time", world.time)
	page.set_shader_parameter("time", world.time)
	page_dead = move_toward(page_dead, 1.0 if player.looks_dead() else 0.0, delta * 2.5)
	page.set_shader_parameter("dead", page_dead)
	_lift_veils(delta)
	_open_places(delta)
	if way == 0:
		_look_ahead(8, 60)
	front.queue_redraw()
	if world.descent > 0.0 or world.boss != null and world.boss.hp < world.boss.stats.hp * 0.25:
		_fetch_way_down()
	queue_redraw()


## The crack and the next hand are large and seen once: they are loaded beside the game while the boss is nearly done.
func _fetch_way_down() -> void:
	if world.progress.strata + 1 >= Content.STRATA.size():
		return
	for id: String in ["crack", "grab_" + Content.STRATA[world.progress.strata + 1].boss]:
		if sheets.has(id) or not art.characters.has(id) or Model.has(id):
			continue
		var files := _files(art.characters[id]).map(_page)
		for file: String in files:  # one step a frame, so that none of them is felt
			if not fetched.has(file):
				ResourceLoader.load_threaded_request(file)
				fetched[file] = null
				return
			if fetched[file] == null:
				if ResourceLoader.load_threaded_get_status(file) != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
					fetched[file] = ResourceLoader.load_threaded_get(file)
				return
		_sheet(id)


## Trees and stones fade while they stand in front of you, of vermin that is near or after you, or of a hazard close by.
func _lift_veils(delta: float) -> void:
	var player: Vector2 = _shown(world.player)
	var spots: Array[Vector2] = [player]
	for enemy in world.enemies:
		if enemy.position.distance_to(player) < (700.0 if enemy.alert or enemy == world.boss else 420.0):
			spots.append(_shown(enemy))
	_minded = spots.duplicate()
	for geyser in _close_to("geysers", world.geysers):
		if geyser.pos.distance_to(player) < 200.0 and world.geyser_state(geyser) != "off":
			spots.append(geyser.pos)
	for danger: Dictionary in world.blasts + world.clouds + world.cocoons + world.watchers:
		if danger.pos.distance_to(player) < 300.0:
			spots.append(danger.pos)
	for wire in world.wires:
		if wire.a.distance_to(player) < 300.0:
			spots.append((wire.a + wire.b) / 2.0)
	if world.gerald != null and world.gerald.pos.distance_to(player) < 700.0:
		spots.append(world.gerald.pos)
	if _before_for != turn:
		_before_for = turn
		_trees_before.clear()
		_before.clear()  # tiles that lie before another, as seen from here
		for y in range(-4, 5):
			for x in range(-4, 5):
				var gap := laid.basis_xform(Vector2(x, y) * TILE)
				if gap.y > -36.0 and gap.y < 170.0 and absf(gap.x) < 130.0:
					_before.append(Vector2i(x, y))
	var hiding := {}
	var around := _screen.grow(400.0)
	for spot in spots:
		if not around.has_point(iso(spot)):
			continue
		var tile := Level.tile_of(spot)
		var trees = _trees_before.get(tile)
		if trees == null:
			trees = _before.map(func(step_on): return walls.get(tile + step_on)).filter(func(wall): return wall != null and wall[2] == Level.TREE)
			_trees_before[tile] = trees
		for wall: Array in trees:
			if hiding.has(wall[3]):
				continue
			var prop: Dictionary = art.props.get(wall[1], {"size": [180, 200], "anchor": [90, 180]})
			var gap := laid.basis_xform(wall[0] - spot)
			if gap.y > -2.0 and gap.y < prop.anchor[1] * ART_SCALE and absf(gap.x) < prop.size[0] * ART_SCALE * 0.4 + 14.0:
				hiding[wall[3]] = true
	for tile in hiding:
		veils[tile] = minf(veils.get(tile, 0.0) + delta * 6.0, 1.0)
	for tile in veils.keys():
		if not hiding.has(tile):
			veils[tile] -= delta * 6.0
			if veils[tile] <= 0.0:
				veils.erase(tile)


## After every step of the rules: where everything was and is, so that the picture can glide between the two.
func _physics_process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	for body in world.enemies + [world.player]:
		_follow(body, delta)
	for thing: Dictionary in world.piles + world.allies:
		thing.was = thing.get("now", thing.pos)
		thing.now = thing.pos
	effects.follow(delta)


## How long ago the last step of the rules would have to be for things to be where they are shown, in seconds.
func _late() -> float:
	return 0.0 if world.over != "" else (1.0 - Engine.get_physics_interpolation_fraction()) / Engine.physics_ticks_per_second


## Where a body is drawn: between its last two steps.
func _shown(body: Node2D) -> Vector2:
	var seen = motion.get(body)
	var at: Vector2 = body.position if seen == null else seen.was.lerp(seen.now, Engine.get_physics_interpolation_fraction())
	if body == world.player and _farewell_time() >= 0.0 and _stage != Vector2.INF:
		at += _stage * smoothstep(STEPS_BACK, SINKS[0], _farewell_time())
	elif body == world.player and _pull_time() >= 0.0:
		return _round_abyss(at, smoothstep(0.0, STEPS_UP, _pull_time()))
	return at


## The same for piles you scoop and moles on your side.
func _dug_at(thing: Dictionary) -> Vector2:
	return thing.pos if not thing.has("was") else thing.was.lerp(thing.now, Engine.get_physics_interpolation_fraction())


func _dart_at(dart: Dictionary) -> Vector2:
	return dart.pos - dart.way * world.dart_speed(dart) * _late()


func _follow(body: Node, delta: float) -> void:
	if not motion.has(body):
		# Everyone starts their loops at another moment, except soldiers: those are drilled.
		motion[body] = {"was": body.position, "now": body.position, "facing": 90.0, "walked": 0.0, "moving": false,
			"phase": 0.0 if body != world.player and body.stats.has("beat") else randf() * 10.0, "pose": "", "changed": -1.0}
	var seen: Dictionary = motion[body]
	seen.was = seen.now if seen.now.distance_to(body.position) < JUMP else body.position
	seen.now = body.position
	var step: Vector2 = seen.now - seen.was
	seen.moving = step.length() > 12.0 * delta
	if seen.moving:
		seen.walked += delta
		seen.facing = rad_to_deg(step.angle())


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	var began := Time.get_ticks_usec()
	var standing := []  # [depth, function, argument], drawn back to front
	var wide := _seen()
	_screen = Rect2(world.camera.position - wide / 2.0, wide).grow_individual(200, 160, 200, 320)
	_to_build = 12
	_frame += 1
	var still_for := [step, shut.values(), wide]
	if way != 0 or still_for != _still_for or _still_at.distance_to(world.camera.position) > STILL_ROOM:
		_still.clear()
		_close.clear()
		_gather_walls(_still)
		_still = _in_order(_still)
		_still_for = still_for if way == 0 else []
		_still_at = world.camera.position
	_in_view.clear()
	var back := laid.affine_inverse()
	var far := 0.0
	for corner: Vector2 in [_screen.position, _screen.end]:
		far = maxf(far, (back * corner).distance_to(back * world.camera.position))
		far = maxf(far, (back * Vector2(_screen.end.x + _screen.position.x - corner.x, corner.y)).distance_to(back * world.camera.position))
	far = pow(far + JUMP, 2.0)
	var middle: Vector2 = back * world.camera.position
	for enemy: Node2D in world.enemies:
		if enemy.position.distance_squared_to(middle) < far:
			var at := _shown(enemy)
			if _shows(at):
				_in_view[enemy] = at
	draw_set_transform_matrix(laid)
	_draw_ground_marks()
	draw_set_transform_matrix(Transform2D.IDENTITY)
	# On the same spot, what comes later in here is drawn in front.
	if world.abyss != Vector2.INF:
		standing.append([_depth(world.abyss) - 60.0, _draw_crack, world.abyss])  # below whoever stands at its far edge
	if not world.remains.is_empty():
		standing.append([_depth(world.remains.pos), _draw_remains, world.remains])
	for pile in world.piles:
		var at := _dug_at(pile)
		if _shows(at):
			standing.append([_depth(at), _draw_pile, pile])
	for pot in _close_to("pots", world.pots):
		if _shows(pot):
			standing.append([_depth(pot), _draw_pot, pot])
	for plant in _close_to("plants", world.plants):
		if _shows(plant.pos):
			standing.append([_depth(plant.pos), _draw_plant, plant])
	for thing in _close_to("things", world.things):
		if thing.kind != "thorns" and _shows(thing.pos):
			standing.append([_depth(thing.pos), _draw_thing, thing])
	for cocoon in _close_to("cocoons", world.cocoons):
		if _shows(cocoon.pos):
			standing.append([_depth(cocoon.pos), _draw_cocoon, cocoon])
	for geyser in _close_to("geysers", world.geysers):
		if world.geyser_state(geyser) == "on" and _shows(geyser.pos):
			standing.append([_depth(geyser.pos), _draw_jet, geyser])
	for mark in _close_to("lamps", _lamps):
		if _shows(mark.pos):
			standing.append([_depth(mark.pos), _draw_fixture, mark])
	for enemy in _in_view:
		standing.append([_depth(_in_view[enemy]), _draw_enemy, enemy])
	for dart in world.darts:
		standing.append([_depth(_dart_at(dart)), _draw_dart, dart])
	if art.props.has("unmade_bed"):
		for bed in world.sprouts.beds:  # whoever is held in it stands in front of it
			standing.append([_depth(bed.pos) - world.sprouts.BED, func(lies): _draw_prop("unmade_bed", lies.pos), bed])
	for gob in world.sprouts.gobs:
		standing.append([_depth(gob.pos), _draw_gob, gob])
	for one in world.pairs.along:
		if one.has("dart"):
			standing.append([_depth(one.dart.pos), _draw_dart, one.dart.merged({"owner": world.player}, true)])  # his now, so gold
	for quill in world.sprouts.quills:
		standing.append([_depth(quill.pos), _draw_quill, quill])
	if art.props.has("puffs"):
		for cloud in world.clouds:
			if cloud.has("steam"):
				standing.append([_depth(cloud.pos), _draw_steam_over, cloud])
	for gourd in world.gourds:
		standing.append([_depth(gourd.to) + 40.0, _draw_gourd, gourd])
	for coat in world.coats:
		standing.append([_depth(coat.pos), _draw_spare_coat, coat])
	if not world.bell.is_empty():
		standing.append([_depth(world.bell.pos), _draw_lure.bind("relic_bell"), world.bell])
	for ally in world.allies:
		if _shows(_dug_at(ally)):
			standing.append([_depth(_dug_at(ally)), _draw_ally, ally])
	for watcher in _close_to("watchers", world.watchers):
		if _shows(watcher.pos):
			standing.append([_depth(watcher.pos), _draw_watcher, watcher])
	for blast in world.blasts:
		if blast.has("from"):
			standing.append([_depth(blast.pos) + 40.0, _draw_shell, blast])
	if world.here >= 0 and world.level.places[world.here].type == "colours":
		standing.append([_depth(world.level.places[world.here].pos) + 1.0, _draw_flag, world.level.places[world.here].pos])
	for wire in world.wires:
		if _screen.has_point(iso((wire.a + wire.b) / 2.0)) or _screen.has_point(iso(wire.a)) or _screen.has_point(iso(wire.b)):
			standing.append([_depth((wire.a + wire.b) / 2.0), _draw_wire, wire])
	if world.heap != null:
		for pendulum in world.heap.pendulums:
			if pendulum.place == world.here:
				standing.append([_depth(world.heap.bob(pendulum, -_late())), _draw_pendulum, pendulum])
	for blast in world.blasts:
		if blast.has("root") and blast.left < 0.16:
			standing.append([_depth(blast.pos), _draw_roots, blast])
	if world.boss != null and world.boss.kind == "duke":
		for spot in world.boss.spots:
			standing.append([_depth(spot.pos), _draw_tremor, spot])
	if not world.scouts.mole.is_empty():
		standing.append([_depth(world.scouts.mole.pos), _draw_mole, world.scouts.mole])
	for clue in world.level.portrait.get("clues", []):
		if _shows(clue.pos):
			standing.append([_depth(clue.pos), _draw_clue, clue])
	for thing in world.left_over:
		standing.append([_depth(thing.pos), _draw_left_over, thing])
	if world.gerald != null and world.gerald.mode != "gone":
		standing.append([_depth(world.gerald.pos), _draw_gerald, world.gerald])
	if world.rescue != null and world.rescue.is_here() and world.over == "":
		standing.append([_depth(world.rescue.pos), _draw_rescue, world.rescue])
	if world.held() and world.rescue.stage in ["burn", "after"]:
		standing.append([_depth(world.boss.position) + 400.0, _draw_burn, world.rescue])
	if not world.player.trap.is_empty():
		standing.append([_depth(world.player.trap.pos) + 60.0, _draw_trap, world.player.trap])
	standing.append([_depth(_shown(world.player)), _draw_player, world.player])
	if not world.player.loads.is_empty() and not world.player.lying:
		standing.append([_depth(_shown(world.player)) + (30.0 if iso(world.player.aim).y > 0.0 else -1.0), _draw_loads, world.player])
	effects.gather(standing)
	_part_strips(standing)
	var next := 0  # what never moves is in order already: it goes in between
	for item: Array in _in_order(standing):
		while next < _still.size() and _still[next][0] < item[0]:
			_still[next][1].call(_still[next][2])
			next += 1
		item[1].call(item[2])
	for i in range(next, _still.size()):
		_still[i][1].call(_still[i][2])
	_draw_above()
	draw_time = (Time.get_ticks_usec() - began) / 1000.0


## From the back to the front. Two things on one spot keep their order from frame to frame.
static func _in_order(items: Array) -> Array:
	var places := PackedInt64Array()  # the depth, and behind it the number in the list
	for i in items.size():
		places.append((int(items[i][0] * 4096.0) << 16) + i)
	places.sort()
	var order := []
	for place in places:
		order.append(items[place & 0xffff])
	return order


## Strips that something stands in the middle of are drawn bank by bank, with it in between.
func _part_strips(standing: Array) -> void:
	if way != 0:
		return
	for i in standing.size():
		var item: Array = standing[i]
		for strip: Strip in _strip_rows.get(floori(item[0] / TILE), []):
			if item[0] >= strip.low and item[0] <= strip.high and strip.apart != _frame and _is_among(strip, item[0], _room_of(item[2])):
				strip.apart = _frame
				for bank in strip.banks:
					standing.append([_depth(bank.spot), _draw_bank, bank])


## About how much of the screen it takes, rather too much than too little.
func _room_of(what) -> Rect2:
	if what is Vector2:
		return Rect2(iso(what) - Vector2(110, 190), Vector2(220, 230))
	if what is Dictionary:
		if what.has("pos"):
			var side := 110.0 if not what.has("boss") and not what.has("from") else 420.0
			return Rect2(iso(_dug_at(what)) - Vector2(side, side * 1.8), Vector2(side * 2.0, side * 2.2))
		if what.has("a"):
			return Rect2(iso(what.a), Vector2.ZERO).expand(iso(what.b)).grow(60.0)
	elif what is Node2D and what != world.boss and (what != world.player or world.pulled() <= 0.0 and world.farewell <= 0.0):
		return Rect2(iso(_shown(what)) - Vector2(120, 230), Vector2(240, 270))
	return _screen


## Those of a list that never move and stand near the screen: found again when the camera has moved on, or when one was
## taken or added.
func _close_to(what: String, all: Array) -> Array:
	var known = _close.get(what)
	if known != null and known[0] == all.size() and (all.is_empty() or is_same(known[1], all[-1])):
		return known[2]
	var room := _screen.grow(STILL_ROOM)
	var near := all.filter(func(one): return room.has_point(iso(one if one is Vector2 else one.pos)))
	_close[what] = [all.size(), null if all.is_empty() else all[-1], near]
	return near


static func _depth(at: Vector2) -> float:
	return at.dot(_nearer)


## The walls on screen, to be sorted in with everything that stands up.
func _gather_walls(standing: Array) -> void:
	_strip_rows.clear()
	var middle: Vector2 = world.camera.position + Vector2(0, 50)  # things below the screen reach up into it
	var half := _seen() / 2.0 + Vector2(80, 110)
	if way == 0:  # while it turns, this is made anew in every frame
		half += Vector2(STILL_ROOM, STILL_ROOM)
	var window := Rect2(middle - half, half * 2.0)
	for wall: Array in walls.values():
		if window.has_point(laid * wall[0]) and not (wall[2] == Level.TREE and _is_covered(wall[0])):
			# The clue to a sealed room stands in front of the earth around it, but not in front of whoever stands before it.
			var out: float = 0.0 if wall[4] == Vector2.ZERO else 60.0 if wall[4].dot(_nearer) > -0.3 else 24.0
			standing.append([_depth(wall[0]) + out, _draw_wall, wall])
	if way != 0:
		_gather_banks(standing, window)
		return
	for index: int in _lids_of:
		var closed: float = shut[index]
		if index >= Level.SEALED and (closed == 0.0 or closed == 1.0):  # it has strips
			continue
		for tile: Vector2i in _lids_of[index]:
			if window.has_point(iso(Level.middle(tile))):
				_gather_lid(standing, tile, closed)
	_soon.clear()
	var soon := window.grow(260.0)
	for strip: Strip in _strips[step]:
		if not soon.intersects(strip.spots, true) or strip.owner != 0 and shut[strip.owner] != (1.0 if strip.lid else 0.0):
			continue
		if window.intersects(strip.spots, true):
			if not _strip_rows.has(strip.row):
				_strip_rows[strip.row] = []
			_strip_rows[strip.row].append(strip)
		elif strip.mesh == null and strip.cut_at.is_empty():
			_soon.append(strip)
	# A strip with something still in the middle of it is cut there.
	var cuts := {}
	for item: Array in standing.duplicate():
		var room: Rect2
		if item[2] is Bank:
			room = Rect2(iso(item[2].spot) - Vector2(80, 150), Vector2(160, 210))
		else:
			room = Rect2(iso(item[2][0]) - Vector2(130, 260), Vector2(260, 300))
		var row: Array = _strip_rows.get(floori(item[0] / TILE), [])
		for strip: Strip in row.duplicate():
			if _is_among(strip, item[0], room):
				if not cuts.has(strip):
					cuts[strip] = []
				if item[0] not in cuts[strip]:
					cuts[strip].append(item[0])
	for strip: Strip in cuts:
		cuts[strip].sort()
		if strip.cut_at != cuts[strip]:
			_cut_up(strip, cuts[strip])
		_strip_rows[strip.row].erase(strip)
		_strip_rows[strip.row].append_array(strip.pieces)
	for item: Array in standing:
		if item[2] is Array and item[2][2] == Level.TREE and art.props.has(item[2][1]) and not (world.heap != null and item[2][1] in ["host", "table", "weight", "clock"]) and item[2][1] != "eye":
			var prop: Dictionary = art.props[item[2][1]]
			item[1] = _draw_tree
			item[2] = [textures[item[2][1]], Rect2(iso(item[2][0]) - Vector2(prop.anchor[0], prop.anchor[1]) * ART_SCALE, Vector2(prop.size[0], prop.size[1]) * ART_SCALE), item[2][3]]
	for row: Array in _strip_rows.values():
		for strip: Strip in row:
			standing.append([strip.from, _draw_strip, strip])

## Every bank by itself, while the view turns.
func _gather_banks(standing: Array, window: Rect2) -> void:
	var corners := laid.affine_inverse() * PackedVector2Array([window.position, window.end, Vector2(window.end.x, window.position.y), Vector2(window.position.x, window.end.y)])
	var middle := window.get_center()
	var half := window.size / 2.0
	var top := INF
	var bottom := -INF
	for corner in corners:
		top = minf(top, corner.y / TILE)
		bottom = maxf(bottom, corner.y / TILE)
	var wide: int = world.level.size.x
	for y in range(maxi(floori(top), 0), mini(ceili(bottom), world.level.size.y - 1) + 1):
		var left := 0.0  # the stretch of this row that is on the screen
		var right := wide - 1.0
		for axis in 2:
			var along := laid.x[axis] * TILE
			var here := along * 0.5 + laid.y[axis] * TILE * (y + 0.5) - middle[axis]
			if absf(along) < 0.01:
				right = right if absf(here) < half[axis] else -1.0
				continue
			left = maxf(left, (-half[axis] * signf(along) - here) / along)
			right = minf(right, (half[axis] * signf(along) - here) / along)
		for x in range(ceili(left), floori(right) + 1):
			var tile := Vector2i(x, y)
			var lid = lids.get(tile)
			if lid != null:
				_gather_lid(standing, tile, shut[lid[1]])
				continue
			var bank = banks.get(tile)
			if bank != null:
				standing.append([_depth(bank.spot), _draw_bank, bank])


## A tile of a hidden place: the earth over it, the earth in it, or both while it opens.
func _gather_lid(standing: Array, tile: Vector2i, closed: float) -> void:
	var lid: Array = lids[tile]
	var bank: Bank = banks.get(tile) if closed < 1.0 else null
	if bank != null:
		standing.append([_depth(bank.spot), _draw_bank, bank])
	if closed > 0.0 and lid[0] != null:
		lid[0].clear = 1.0 - closed
		# While it fades it lies over everything, in one layer: between the banks below it, its pieces would show.
		standing.append([_depth(lid[0].spot) + (0.5 if closed == 1.0 else 1000000.0), _draw_bank, lid[0]])


## A tree or a stone: nothing about it changes but how much of it is lifted off whoever is behind it.
func _draw_tree(tree: Array) -> void:
	draw_texture_rect(tree[0], tree[1], false, Color(1, 1, 1, 1.0 - 0.6 * veils[tree[2]]) if veils.has(tree[2]) else Color.WHITE)


func _draw_wall(wall: Array) -> void:
	if wall[1] == "eye":
		_draw_prop("eye_" + world.eye_state(), wall[0])
		return
	if world.heap != null and wall[1] in ["host", "table", "weight", "clock"]:
		_draw_heap_piece(wall[1], wall[0])
		return
	if wall[1] in ["fence_x", "fence_y"]:
		_draw_fence(wall[1], wall[0])
		return
	if wall[1] == "fence_post":  # the fence on either side runs on to it
		var ends := []
		for side: Vector2i in Level.SIDES:
			var next = walls.get(wall[3] + side)
			if next != null and next[1] in ["fence_x", "fence_y"]:
				ends.append([_depth(Vector2(side)), next[1], side])
		for end: Array in ends:
			if end[0] < 0.0:
				_draw_fence(end[1], wall[0], end[2])
		_draw_prop(wall[1], wall[0])
		for end: Array in ends:
			if end[0] >= 0.0:
				_draw_fence(end[1], wall[0], end[2])
		return
	if wall[2] == Level.TREE:
		_draw_prop(wall[1], wall[0], Color(1, 1, 1, 1.0 - 0.6 * veils.get(wall[3], 0.0)))
		return
	if wall[3] == world.level.portrait.get("door"):
		_draw_pale_patch(wall[3], wall[4])
		return
	_draw_prop(wall[1], wall[0], Color(1.35, 1.25, 0.8) if wall[2] == Level.CRACKED and world.player.grew("worm") else Color.WHITE)


## A fence is flat, so its picture can be leaned to lie along its own line from wherever you look. With `half`, only the
## half of it on that side is drawn.
func _draw_fence(id: String, at: Vector2, half := Vector2i.ZERO) -> void:
	var along := laid.x if id == "fence_x" else -laid.y
	var end := half.x if id == "fence_x" else -half.y  # -1 or 1: which half of the picture; 0: all of it
	if absf(along.x) < 0.45 and art.props.has(id):  # end on there is nothing to see but one bar behind the other
		var down := 1.0 if along.y > 0.0 else -1.0
		for share: float in [-0.25, 0.25]:
			if end == 0 or signf(share * down) == end:
				var foot := iso(at) + along * TILE * share * down + Vector2(signf(share) * 1.5, 0)
				draw_texture_rect_region(textures.fence_x, Rect2(foot - Vector2(4.5, 50), Vector2(9, 52)), Rect2(51, 21, 15, 99))
		return
	var lean := along - Vector2(1.0, 0.5 if id == "fence_x" else -0.5)
	draw_set_transform_matrix(Transform2D(Vector2(along.x, lean.y), Vector2(0, 1), iso(at)))
	if end == 0 or not art.props.has(id):
		_draw_sprite(id, Vector2.ZERO)
	else:
		var prop: Dictionary = art.props[id]
		var kept := Rect2(prop.anchor[0] if end > 0 else 0.0, 0, prop.size[0] / 2.0, prop.size[1])
		draw_texture_rect_region(textures[id], Rect2((kept.position - Vector2(prop.anchor[0], prop.anchor[1])) * ART_SCALE, kept.size * ART_SCALE), kept)
	draw_set_transform_matrix(Transform2D.IDENTITY)


## Everything painted on the floor, in flat coordinates: danger zones, clouds, shadows, cones.
func _draw_ground_marks() -> void:
	var player = world.player
	for geyser in _close_to("geysers", world.geysers):
		if not art.props.has("geyser"):
			draw_circle(geyser.pos, 13.0, Color("1a120e"))
		if world.geyser_state(geyser) == "warn" and _shows(geyser.pos):
			_draw_brewing(geyser)
	_lay_discs()
	if world.here >= 0 and world.level.places[world.here].type == "loom" and world.level.places[world.here].state != "done":
		for loom in world.looms:
			if loom.quiet:
				continue
			for i in 3:  # the threads that hold the relics
				var middle: Vector2 = world.level.places[world.here].pos + Vector2((i - 1) * 26.0, 0)
				draw_line(loom.pos, middle, Color(0.85, 0.3, 0.36, 0.28 + 0.1 * sin(world.time * 3.0 + i)), 1.6)
			if world.loom_wait(loom) < world.LOOM_WARN:
				draw_circle(loom.pos, 30.0, Color(0.95, 0.25, 0.3, 0.5))
				draw_dashed_line(loom.pos, _shown(player), Color(0.95, 0.25, 0.3, 0.35), 3.0, 14.0)
	for watcher in world.watchers:
		if watcher.out <= 0.0 and _screen.grow_individual(480, 240, 480, 240).has_point(iso(watcher.pos)) and not _is_covered(watcher.pos) and watcher.pos.distance_to(player.position) < 1500.0:
			_draw_beam(watcher)
	if world.here >= 0 and world.level.places[world.here].type == "colours" and world.level.places[world.here].state == "":
		var pole: Vector2 = world.level.places[world.here].pos
		draw_arc(pole, world.FLAG_REACH, 0, TAU, 48, Color(0.9, 0.85, 0.6, 0.35), 3.0)
		draw_arc(pole, world.FLAG_REACH, -PI / 2.0, -PI / 2.0 + TAU * world.flag, 48, Color(0.98, 0.85, 0.4, 0.9), 6.0)
	for enemy in world.enemies:
		if enemy.kind in ["pallbearer", "butler"] and not enemy.dazed:  # the side its coffin covers, or his tray
			draw_arc(_shown(enemy), enemy.stats.radius + 12.0, enemy.guard.angle() - 1.4, enemy.guard.angle() + 1.4, 20, Color(0.75, 0.72, 0.8, 0.6), 5.0)
	if world.heap != null:
		_draw_heap_marks()
	if not art.props.has("unmade_bed"):
		for bed in world.sprouts.beds:
			_draw_bed(bed.pos)
	for cloud in world.clouds:
		if cloud.get("tea", false):
			_lay_discs()
			draw_circle(cloud.pos, cloud.radius, Color(0.42, 0.2, 0.06, 0.5 * minf(cloud.left * 2.0, 1.0)))
			draw_arc(cloud.pos, cloud.radius, 0, TAU, 32, Color(0.95, 0.66, 0.35, 0.7 * minf(cloud.left * 2.0, 1.0)), 2.5)
			continue
		if cloud.has("steam"):
			_disc(cloud.pos, cloud.radius, Color(0.34, 0.3, 0.1, 0.45 * minf(cloud.left * 2.0, 1.0)))
			_disc(cloud.pos, cloud.radius * (0.5 + 0.4 * fmod(world.time * 0.9, 1.0)), Color(0.9, 0.92, 0.8, 0.25 * (1.0 - fmod(world.time * 0.9, 1.0))))
			continue
		var color := Color(0.72, 0.8, 0.2, 0.3) if cloud.hurts == "player" else Color(0.35, 0.9, 0.6, 0.25)
		_disc(cloud.pos, cloud.radius, color)
	_lay_discs()
	for blast in world.blasts:
		_danger_circle(blast.pos, blast.radius, 1.0 - blast.left / blast.time)
		if blast.has("from") and blast.left < (world.FRONT_LATE if "front" in player.relics else player.held.late):  # now it can be sent back
			draw_arc(blast.pos, 30.0, 0, TAU, 24, Color(1.0, 0.85, 0.4, 0.9), 4.0)
	for enemy in world.enemies:
		if _in_view.has(enemy):
			_disc(_in_view[enemy], enemy.stats.radius * 0.95, Color(0, 0, 0, 0.28))
		if enemy.windup_left > 0.0 and not _is_covered(_shown(enemy)):  # may reach the screen from outside it
			_lay_discs()
			_draw_warning(enemy, 1.0 - enemy.windup_left / enemy.stats.windup)
	_lay_discs()
	if world.gerald != null and world.gerald.mode in ["idle", "lie", "offended"]:
		draw_circle(world.gerald.pos, 17.0, Color(0, 0, 0, 0.28))
	if _pull_time() < PULL_GRAB + 0.4:  # until his feet leave the floor
		draw_circle(_shown(player), 17.0, Color(0, 0, 0, 0.32))
	if player.bloated and not player.lying and world.pulled() == 0.0:
		draw_circle(_shown(player), player.gas_reach(), Color(0.6, 0.8, 0.2, 0.2))
	effects.draw_ground()
	if player.scooping:
		draw_arc(_shown(player), player.scoop_reach(), 0, TAU, 48, Color(0.95, 0.88, 0.6, 0.4), 2.5)
	for truffle in world.truffles:
		draw_circle(truffle.pos, 9.0, Color("3a2a22"))
		draw_arc(truffle.pos, 13.0, 0, TAU, 16, Color(0.95, 0.8, 0.4, 0.7), 2.0)
	if player.seed_left > 0.0:
		for ring in 3:
			draw_arc(world.soil, 14.0 + fmod(world.time * 30.0 + ring * 16.0, 48.0), 0, TAU, 32, Color(1.0, 0.9, 0.4, 0.8), 4.0)
		draw_circle(world.soil, 18.0, Color("7a4c28"))
	if player.glow > 0.0 and world.pulled() == 0.0:
		draw_circle(_shown(player), 110.0 * (1.0 - player.glow / 0.8) + 16.0, Color(0.6, 1.0, 0.5, player.glow * 0.5))


## draw_circle(), but all that follow each other go to the graphics card as one piece. Call _lay_discs() before anything
## else is drawn over them.
func _disc(at: Vector2, radius: float, color: Color) -> void:
	const CORNERS := 64
	if _round.is_empty():
		for i in range(1, CORNERS - 1):
			for corner: int in [0, i, i + 1]:
				_round.append(Vector2.from_angle(corner * TAU / CORNERS))
	_shape(_round, Transform2D(Vector2(radius, 0), Vector2(0, radius), at), color)


func _lay_discs() -> void:
	if _discs.is_empty():
		return
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), PackedInt32Array(), _discs, _disc_colors)
	_discs.clear()
	_disc_colors.clear()


## A line in triangles, as draw_polyline() would have it. If it ends where it began, it is closed.
static func _ribbon(points: PackedVector2Array, width: float) -> PackedVector2Array:
	var last := points.size() - 1
	var closed := points[0].is_equal_approx(points[last])
	var sides := PackedVector2Array()
	for i in points.size():
		var before := points[i].direction_to(points[i + 1]) if i == 0 else points[i - 1].direction_to(points[i])
		var after := before if i == last else points[i].direction_to(points[i + 1])
		if closed and i == 0:
			before = points[last - 1].direction_to(points[last])
		elif closed and i == last:
			after = points[0].direction_to(points[1])
		var out := (before + after).normalized().orthogonal()
		sides.append(out * width / 2.0 / maxf(out.dot(before.orthogonal()), 0.5))
	var ribbon := PackedVector2Array()
	for i in last:
		for corner in [points[i] + sides[i], points[i] - sides[i], points[i + 1] + sides[i + 1], points[i + 1] + sides[i + 1], points[i] - sides[i], points[i + 1] - sides[i + 1]]:
			ribbon.append(corner)
	return ribbon


## Triangles for _lay_discs(), in one colour.
func _shape(shape: PackedVector2Array, at: Transform2D, color: Color) -> void:
	_discs.append_array(at * shape)
	var shade := PackedColorArray()
	shade.resize(shape.size())
	shade.fill(color)
	_disc_colors.append_array(shade)


## A geyser about to go off: the ground round it swells and cracks, and what is below shines through. Dozens do so at once:
## they go to the graphics card in one piece, and every shape is worked out once.
func _draw_brewing(geyser: Dictionary) -> void:
	var until: float = world.GEYSER_CYCLE - world.GEYSER_ON - fmod(world.time + geyser.phase, world.GEYSER_CYCLE)
	var ripe := 1.0 - clampf(until / world.GEYSER_WARN, 0.0, 1.0)
	var seed_of := _scatter(Level.tile_of(geyser.pos))
	var jitter := int(world.time * 15.0) % 3
	var here := Transform2D(0.0, geyser.pos)
	var rim := Vector3i(0, seed_of, jitter)
	if not _brews.has(rim):
		var edge := PackedVector2Array()
		var fan := PackedVector2Array()
		for i in 19:
			var n := i % 18
			edge.append(Vector2.from_angle(TAU * n / 18.0) * (21.0 + (seed_of * (n + 3) * 7 % 11) * 0.6 + (jitter + n * 5) % 3 * 0.7))
		for i in 18:
			fan.append_array([Vector2.ZERO, edge[i], edge[i + 1]])
		_brews[rim] = [fan, _ribbon(edge, 2.5)]
	_shape(_brews[rim][0], here, Color(0.3, 0.17, 0.09, 0.6))
	_shape(_brews[rim][0], here.scaled_local(Vector2.ONE * (0.3 + 0.55 * ripe)), Color(0.96, 0.62, 0.22, 0.35 + 0.45 * ripe))
	_shape(_brews[rim][1], here, Color(0.07, 0.04, 0.05, 0.85))
	var open := Vector3i(1, seed_of, roundi(ripe * 24.0))
	if not _brews.has(open):
		var cracks := PackedVector2Array()
		for i in 6:
			var turned := TAU * i / 6.0 + seed_of
			cracks.append_array(_ribbon([Vector2.from_angle(turned) * 5.0, Vector2.from_angle(turned) * 13.0, Vector2.from_angle(turned + 0.35 * (1 if i % 2 == 0 else -1)) * (20.0 + open.z / 2.0)], 2.4))
		_brews[open] = cracks
	_shape(_brews[open], here, Color(0.07, 0.04, 0.05, 0.9))
	for i in 4:  # and it bubbles
		var beat := fmod(world.time * 3.0 + i * 0.29 + seed_of * 0.1, 1.0)
		var at: Vector2 = geyser.pos + Vector2.from_angle(seed_of + i * 2.4) * 11.0
		_disc(at, 1.5 + 4.5 * beat, Color(1.0, 0.86, 0.5, 0.9 * (1.0 - beat)))
		var ring := Vector3i(2, 0, roundi(beat * 18.0))
		if not _brews.has(ring):
			_brews[ring] = _ribbon(range(10).map(func(n): return Vector2.from_angle(TAU * (n % 9) / 9.0) * (1.5 + ring.z / 4.0)), 1.4)
		_shape(_brews[ring], Transform2D(0.0, at), Color(0.07, 0.04, 0.05, 0.8 * (1.0 - beat)))


func _danger_circle(at: Vector2, radius: float, filled: float) -> void:
	_disc(at, radius, Color(DANGER, 0.2))
	_disc(at, radius * filled, Color(DANGER, 0.3))
	_lay_discs()
	draw_arc(at, radius, 0, TAU, 40, Color(DANGER, 0.7), 2.5)


func _draw_warning(enemy: Node2D, filled: float) -> void:
	match enemy.stats.attack:
		"slam":
			_danger_circle(_shown(enemy), enemy.stats.reach, filled)
		"lunge", "charge":
			var path: Vector2 = enemy.rush_direction * enemy.stats.rush * minf(enemy.stats.rush_time, 0.6)
			draw_line(_shown(enemy), _shown(enemy) + path, Color(DANGER, 0.22), enemy.stats.reach * 1.6)
			draw_line(_shown(enemy), _shown(enemy) + path * filled, Color(DANGER, 0.4), enemy.stats.reach * 1.6)


func _draw_pile(pile: Dictionary) -> void:
	var size := clampf(0.55 + pile.amount * 0.018, 0.6, 1.5) * minf(0.5 + pile.amount / 16.0, 1.0)
	if world.level.evening.has_point(Level.tile_of(_dug_at(pile))):
		var middle := iso(_dug_at(pile)) - Vector2(0, 7)
		var color: Color = Content.FAMILY_COLORS[pile.family].darkened(0.2)
		draw_circle(middle, 16.0 * size, color)
		draw_circle(middle + Vector2(-4, -4) * size, 7.0 * size, color.lightened(0.3))
		return
	if world.heap != null and world.heap.is_wriggling(pile):
		_draw_wriggle(pile, size)
		return
	_draw_prop("mulch_" + pile.family, _dug_at(pile), Color.WHITE, size * effects.grown(pile))


func _draw_pot(at: Vector2) -> void:
	_draw_prop("pot", at)


func _draw_plant(plant: Dictionary) -> void:
	_draw_prop("plant_" + plant.family, plant.pos, Color.WHITE, 1.0 if art.props.has("plant_" + plant.family) else 0.8)


func _draw_jet(geyser: Dictionary) -> void:
	var hides := _minded.any(func(spot):
		var gap := laid.basis_xform(geyser.pos - spot)
		return gap.y > 0.0 and gap.y < 95.0 and absf(gap.x) < 34.0)
	_draw_prop("geyser_on", geyser.pos, Color(1, 1, 1, 0.5 if hides else 1.0))


func _draw_fixture(mark: Dictionary) -> void:
	_draw_prop("lamp", mark.pos, Color(0.62, 0.66, 0.62))  # it stands in its own light


func _draw_thing(thing: Dictionary) -> void:
	if thing.kind == "jar":
		_draw_prop("jar", thing.pos)
		return
	if thing.kind == "page":  # it stirs, although there is no wind down here
		draw_set_transform(iso(thing.pos), 0.16 + 0.05 * sin(world.time * 2.3), Vector2(0.56, 0.4))
		draw_texture(TORN_PAGE, Vector2(-38, -56), Color(0.1, 0.07, 0.1, 0.5))
		draw_set_transform(iso(thing.pos) - Vector2(0, 13.0 + 2.5 * sin(world.time * 2.3)), 0.16 + 0.05 * sin(world.time * 2.3), Vector2(0.56, 0.41))
		draw_texture(TORN_PAGE, Vector2(-42, -56), Color(0.74, 0.7, 0.68))  # the lamp in there is bright
		draw_set_transform(Vector2.ZERO)
		return
	if thing.kind == "portrait":
		_draw_portrait(thing)
		return
	if thing.kind == "tool":
		_draw_lying_tool(thing)
		return
	_draw_prop("pedestal", thing.pos, Color(1.0, 0.7, 0.75) if thing.cursed else Color.WHITE)
	_draw_prop("relic_" + thing.id, thing.pos, Color.WHITE, 1.0, 30.0 + sin(world.time * 3.0) * 3.0)


## What is stuck in the horn of Old Wheezer, until he lets go.
func _draw_loads(player: Node2D) -> void:
	for i in player.loads.size():
		var at: Vector2 = iso(_shown(player) + player.aim * 30.0) - Vector2(0, 34.0 + i * 15.0)
		var what: String = player.loads[i]
		if Content.FAMILY_COLORS.has(what):
			_draw_sprite("mulch_" + what, at + Vector2(0, 6), Color.WHITE, 0.55)
		elif what in ["thorn", "spore"]:
			draw_circle(at, 7.5, Color("1c1518"))
			draw_circle(at, 5.5, Color("ffd27a") if what == "thorn" else Color("c9e06a"))
		else:
			_draw_character(what, flat(at + Vector2(0, 12)), {"facing": 90.0, "walked": 0.0, "moving": false}, "hurt", 0.5, Color.WHITE, Color("ffd27a"), 24.0, 0.0, 0.0, 0.55)


## Something out of the shed that lies about: a rusty trowel, stuck in the ground.
func _draw_lying_tool(thing: Dictionary) -> void:
	var foot := iso(thing.pos)
	draw_set_transform(foot, 0.0, Vector2(1.0, 0.5))
	draw_circle(Vector2.ZERO, 15.0, Color(0.08, 0.05, 0.07, 0.6))
	draw_set_transform(Vector2.ZERO)
	_draw_small("tool_" + thing.id, foot - Vector2(25, 64), 0.4)


## Somebody has stepped on the rake: its handle jumps up and falls down again. While it only lies there it is part of him.
func _draw_trap(rake: Dictionary) -> void:
	if rake.sprung >= TRAP_JUMPS:
		return
	var up := sin(rake.sprung / TRAP_JUMPS * PI) ** 0.5
	draw_set_transform(iso(rake.pos), lerpf(0.5, -0.55, up), Vector2.ONE)
	_draw_sprite("rake_lies", Vector2.ZERO, Color.WHITE, 1.3)
	draw_set_transform(Vector2.ZERO)


## Where the pale patch lies: [the spot at the foot of the earth, along it, how high that is], or nothing if it looks away.
func patch_spot(door: Vector2i, into: Vector2) -> Array:
	var edge: Vector2 = Level.middle(door) - into * TILE * 0.5
	var nearest := TILE as float
	var found := []
	for y in range(-2, 2):
		for x in range(-2, 2):
			var bank: Bank = lids.get(door + Vector2i(x, y), [null])[0]
			for k in bank.faces.size() if bank != null else 0:
				var ends := bank.faces[k]
				var spot := Geometry2D.get_closest_point_to_segment(edge, bank.flats[ends[0]], bank.flats[ends[1]])
				if spot.distance_to(edge) < nearest:
					nearest = spot.distance_to(edge)
					var heights := _bank_heights(bank, step)
					found = [spot, bank.flats[ends[0]].direction_to(bank.flats[ends[1]]), minf(heights[ends[0]], heights[ends[1]])] if bank.outs[k].dot(_nearer) > 0.02 else []
	return found


## Where a picture has hung for long the wall stays pale. The nail is still there, bent. It lies flat on the face of the
## earth, wherever you look from; from behind there is nothing to see.
func _draw_pale_patch(door: Vector2i, into: Vector2) -> void:
	var spot := patch_spot(door, into)
	if spot.is_empty():
		return
	var right := laid.basis_xform(spot[1])
	right *= signf(right.x)
	draw_set_transform_matrix(Transform2D(right, Vector2(-0.05, 1.0), laid * spot[0] - Vector2(0, spot[2] * 0.5)))
	var clear := 1.6 if world.player.grew("worm") else 1.0
	if art.props.has("portrait_patch"):
		draw_texture_rect(_texture("portrait_patch", Color.WHITE), Rect2(-22, -24, 44, 48), false, Color(clear, clear, clear))
	else:
		draw_rect(Rect2(-17, -19, 34, 40), Color(0.06, 0.04, 0.05, 0.45), false, 2.5)
		draw_rect(Rect2(-16, -18, 32, 38), Color(0.93, 0.84, 0.68, 0.3 * clear))
		draw_rect(Rect2(-12, -14, 24, 30), Color(0.96, 0.9, 0.76, 0.16 * clear))
		_draw_nail(Vector2(-3, -26), 0.5)
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw_nail(at: Vector2, lean: float) -> void:
	var tip := at + Vector2(0, 11).rotated(lean)
	for pen: Array in [[Color("1c1518"), 5.0], [Color("a9a39a"), 2.4]]:
		draw_line(at, tip, pen[0], pen[1], true)
		draw_line(at + Vector2(-4, 0).rotated(lean), at + Vector2(4, 0).rotated(lean), pen[0], pen[1], true)


## A broken corner of a gilded frame, its long side the way it went; or a nail that has been trodden on.
func _draw_clue(clue: Dictionary) -> void:
	if art.props.has("portrait_" + clue.kind):
		_draw_prop("portrait_" + clue.kind, clue.pos)
		return
	var long: Vector2 = clue.way
	var parts := [[-long * 11.0, long * 12.0], [-long * 11.0, -long * 11.0 + long.orthogonal() * 13.0]]
	var pens := [[Color(0, 0, 0, 0.35), 10.0, 3.0], [Color("231a17"), 8.0, 0.0], [Color("7d6032"), 5.0, 0.0], [Color("a8864a"), 1.4, -1.5]]
	if clue.kind == "nail":
		parts = [[-long * 11.0, long * 3.0], [long * 3.0, long * 9.0 + long.orthogonal() * 5.0], [-long * 11.0 - long.orthogonal() * 5.0, -long * 11.0 + long.orthogonal() * 5.0]]
		pens = [[Color(0, 0, 0, 0.35), 6.0, 2.5], [Color("1c1518"), 5.5, 0.0], [Color("8f8a84"), 2.6, 0.0]]
	for pen: Array in pens:
		for part: Array in parts:
			draw_line(iso(clue.pos + part[0]) + Vector2(0, pen[2]), iso(clue.pos + part[1]) + Vector2(0, pen[2]), pen[0], pen[1], true)


func _draw_portrait(thing: Dictionary) -> void:
	if art.props.has("portrait_" + thing.id):
		_draw_prop("portrait_" + thing.id, thing.pos)
		return
	var who := Rect2(-25, -34, 50, 66)
	draw_set_transform(iso(thing.pos) - Vector2(0, 36), -0.07)
	for frame: Array in [[11.0, Color("1c1518")], [8.0, Color("b98d3e")], [2.0, Color("1c1518")], [0.0, Color("4a3b52")]]:
		draw_rect(who.grow(frame[0]), frame[1])
	draw_circle(Vector2(0, -9), 12.0, Color("d8cbb2"))
	draw_colored_polygon(PackedVector2Array([Vector2(-20, 32), Vector2(-12, 6), Vector2(12, 6), Vector2(20, 32)]), {"duke": Color("7a8a4e"), "widow": Color("2c2633"), "morell": Color("d9d2c0"), "count": Color("6d4a6a")}[thing.id])
	draw_set_transform(Vector2.ZERO)


func _draw_cocoon(cocoon: Dictionary) -> void:
	var lit: bool = cocoon.fuse >= 0.0
	var swell: float = 1.0 + (0.25 * (1.0 - cocoon.fuse / world.COCOON_FUSE) if lit else 0.05 * sin(world.time * 2.0 + cocoon.pos.x))
	if cocoon.hatch > 0.0:  # one of the Widow's cradles: it rocks harder and harder
		swell += 0.12 * sin(world.time * (20.0 - cocoon.hatch * 2.0))
	var tint := Color(2.0, 1.5, 1.0) if lit and fmod(world.time, 0.14) < 0.07 else Color.WHITE
	if art.props.has("cocoon"):
		_draw_prop("cocoon", cocoon.pos, tint, swell)
	else:
		_draw_plain(iso(cocoon.pos), Color("cfd0c0") * tint, 40.0 * swell)


func _draw_gourd(gourd: Dictionary) -> void:
	var way: float = 1.0 - minf((gourd.left + _late()) / world.GOURD_FLIGHT, 1.0)
	var at := iso(gourd.from.lerp(gourd.to, way)) + Vector2(0, -30.0 - sin(PI * way) * 95.0)
	draw_set_transform(at, way * 9.0, Vector2.ONE)
	if art.props.has("gourd"):
		_draw_sprite("gourd", Vector2.ZERO)
		draw_set_transform(Vector2.ZERO)
		return
	for side in [-6.0, 6.0, 0.0]:
		draw_circle(Vector2(side, 0), 11.0, Color(0.08, 0.05, 0.05))
		draw_circle(Vector2(side, 0), 9.0, Color("d9782a") if side == 0.0 else Color("b85c22"))
	draw_line(Vector2(0, -9), Vector2(4, -17), Color("5d6b32"), 4.0)
	draw_set_transform(Vector2.ZERO)


## Earth and daisies where he has lain.
func _draw_bed(at: Vector2) -> void:
	_disc(at, world.sprouts.BED, Color("2c1d14", 0.8))
	_disc(at, world.sprouts.BED * 0.8, Color("46301f", 0.9))
	for i in 9:
		var flower: Vector2 = at + Vector2.from_angle(i * 2.4) * world.sprouts.BED * (0.25 + 0.075 * i)
		for petal in 5:
			_disc(flower + Vector2.from_angle(TAU * petal / 5.0) * 5.0, 3.6, Color("e9e2cf"))
		_disc(flower, 3.2, Color("d39a35"))


func _draw_gob(gob: Dictionary) -> void:
	var at := iso(gob.pos) + Vector2(0, -26)
	var back := -iso(gob.way).normalized()
	var drops: Array[Vector2] = [at + back * 25.0 + Vector2(0, 3.0), at + back * 14.0, at]  # it loses some on the way
	for i in 3:
		draw_circle(drops[i], [5.0, 8.5, 12.5][i], Color("1a120c"))
	for i in 3:
		draw_circle(drops[i], [3.2, 6.6, 10.4][i], Color("7d8a34"))
	draw_circle(at + Vector2(1.5, 2.5), 6.5, Color("65702a"))
	draw_circle(at + Vector2(-1.0, -1.5), 6.0, Color("7d8a34"))
	draw_circle(at + Vector2(-3.5, -4.5), 2.4, Color("c9cf86"))


func _draw_quill(quill: Dictionary) -> void:
	var at := iso(quill.pos) + Vector2(0, -26)
	var way: Vector2 = iso(quill.way).normalized()
	if art.props.has("quill"):
		_draw_spike(at - way * 20.0, way, 1.2)
		return
	draw_line(at - way * 16.0, at + way * 16.0, Color("1a120c"), 7.0)
	draw_line(at - way * 14.0, at + way * 14.0, Color("d9c7a0"), 3.5)
	draw_line(at + way * 6.0, at + way * 14.0, Color("4a382a"), 3.5)


## Somebody on your side: a bone mole, a ghostly mound with a lantern-yellow glint; a small turnip; or his own body, while he is out of it.
func _draw_ally(ally: Dictionary) -> void:
	if ally.has("body"):
		var goes: float = ally.pos.x + ally.pos.y
		_draw_undertaker(_dug_at(ally), {"facing": rad_to_deg(ally.get("way", 0.0)), "walked": goes / 60.0, "moving": true}, "shovel" if ally.bite > 0.1 else "walk", clampf(1.0 - ally.bite * 2.0, 0.0, 0.99) if ally.bite > 0.1 else -1.0, Color(0.75, 0.85, 0.95, minf(ally.left * 2.0, 1.0)))
		return
	if ally.has("turnip"):
		var walked: float = ally.pos.x + ally.pos.y
		var rests: bool = world.player.lying and world.player.tier("volunteers") == world.player.TIERS
		_draw_character("turnip", _dug_at(ally), {"facing": rad_to_deg(ally.get("way", 0.0)), "walked": walked / 60.0, "moving": true}, "hurt" if rests else "attack" if ally.bite > 0.25 else "walk", 0.5 if rests else -1.0, Color(0.85, 1.15, 0.8, minf(ally.left, 1.0)), Color("a07a9a"), 26.0, 0.0, 0.0, 0.7)
		return
	var tint := Color(0.75, 1.1, 0.95, minf(ally.left, 1.0))
	if art.characters.has("mole"):
		_draw_character("mole", _dug_at(ally), {"facing": rad_to_deg(sin(_dug_at(ally).x * 0.01) * PI), "walked": 0.0, "moving": false}, "attack" if ally.bite > 0.25 else "idle", -1.0, tint, Color("f0e8d0"), 40.0, 0.0)
	else:
		_draw_prop("mulch_burrow", _dug_at(ally) + Vector2(sin(world.time * 26.0 + _dug_at(ally).x) * 3.0, 0), tint, 1.3)


## One of his long quills: where its root is, where it points, how long.
func _draw_spike(root: Vector2, way: Vector2, size: float) -> void:
	draw_set_transform(root, way.angle() + PI / 2.0, Vector2.ONE)
	_draw_sprite("quill", Vector2.ZERO, Color.WHITE, size)
	draw_set_transform(Vector2.ZERO)


## The coat he has left lying: the one he wears, on the ground as it lay on him.
func _draw_spare_coat(coat: Dictionary) -> void:
	var id: String = "wear_" + Outfit.Ledger.wearing.get("coat", "coat")
	var tint := Color(1, 1, 1, minf(coat.left * 3.0, 1.0))
	if _sheet(id).is_empty():
		_draw_prop("relic_spare_coat", coat.pos, tint)
	else:
		_draw_character(id, coat.pos, {"facing": 155.0 - rad_to_deg(turn), "walked": 0.0, "moving": false}, "lie", 0.999, tint, Color("7a4568"), 20.0)


## The bell that vermin are looking at: the same picture as the relic, and it shakes.
func _draw_lure(lure: Dictionary, id: String) -> void:
	var shaken := Vector2(sin(world.time * 40.0) * 4.0, 0) if id == "relic_bell" else Vector2.ZERO
	_draw_prop(id, lure.pos + shaken, Color(1, 1, 1, minf(lure.left * 3.0, 1.0)))


func _draw_dart(dart: Dictionary) -> void:
	var at := iso(_dart_at(dart)) + Vector2(0, -26)
	var way: Vector2 = iso(dart.way).normalized()
	if dart.has("plate"):
		draw_set_transform(at, 0.0, Vector2(1.0, 0.45))
		draw_circle(Vector2.ZERO, 14.0, Color(0.08, 0.05, 0.05))
		draw_circle(Vector2.ZERO, 12.0, Color("ffd27a") if dart.owner == world.player else Color("dfe3e8"))
		draw_arc(Vector2.ZERO, 7.0, world.time * 20.0, world.time * 20.0 + 4.0, 12, Color("8c8f9a"), 2.0)
		draw_set_transform(Vector2.ZERO)
		return
	var color := Color("ffd27a") if dart.owner == world.player else Color("d8485a")
	if dart.get("load", "thorn") not in ["thorn", "spore"]:  # head over heels out of Old Wheezer
		if Content.FAMILY_COLORS.has(dart.load):
			_draw_prop("mulch_" + dart.load, _dart_at(dart), Color.WHITE, 0.75, 26.0)
		else:
			_draw_character(dart.load, _dart_at(dart), {"facing": world.time * 1300.0, "walked": 0.0, "moving": false}, "hurt", 0.5, Color(1.25, 1.15, 0.9), Color("ffd27a"), 34.0, 22.0)
		return
	if dart.get("spore", false):
		draw_circle(at, 11.0 + sin(world.time * 14.0) * 1.5, Color(color, 0.35))
		draw_circle(at, 7.0, color)
		return
	draw_line(at - way * 34.0, at, Color(color, 0.35), 5.0)
	draw_colored_polygon(PackedVector2Array([at + way * 14.0, at + way.orthogonal() * 5.0 - way * 9.0, at - way.orthogonal() * 5.0 - way * 9.0]), color)


## A lantern cap's light, in the shape it searches. The earth stops it.
func _draw_beam(watcher: Dictionary) -> void:
	var hot: float = clampf(watcher.lit / world.BEAM_NOTICE, 0.0, 1.0)
	var known: Array = _beams.get(watcher.pos, [INF, null])
	if known[0] != watcher.turn:  # it turns with the rules, which are slower than the picture
		var outline := PackedVector2Array([watcher.pos])
		var tiles: PackedByteArray = world.level.tiles
		var wide: int = world.level.size.x
		var high: int = world.level.size.y
		for i in 11:
			var ray := Vector2.from_angle(watcher.turn + lerpf(-0.5, 0.5, i / 10.0) * world.BEAM_ARC)
			var far := 0.0
			while far < world.BEAM_REACH:
				var on := Vector2i(((watcher.pos + ray * far) / TILE).floor())  # Level.tile_at(), without the calls: 11 rays of 20 steps
				if on.x < 0 or on.y < 0 or on.x >= wide or on.y >= high or tiles[on.y * wide + on.x] == Level.WALL:
					break
				far += 22.0
			outline.append(watcher.pos + ray * minf(far, world.BEAM_REACH))
		known = [watcher.turn, outline]
		_beams[watcher.pos] = known
	var points: PackedVector2Array = known[1]
	draw_colored_polygon(points, Color(1.0, 0.85, 0.45, 0.2).lerp(Color(1.0, 0.3, 0.15, 0.42), hot))


func _draw_watcher(watcher: Dictionary) -> void:
	var dark: bool = watcher.out > 0.0
	if art.props.has("watcher"):
		_draw_prop("watcher", watcher.pos, Color(0.6, 0.6, 0.65) if dark else Color.WHITE)
		return
	var foot := iso(watcher.pos)
	draw_rect(Rect2(foot + Vector2(-5, -46), Vector2(10, 46)), Color("b8a98c"))
	draw_circle(foot + Vector2(0, -50), 17.0, Color("4a3a3a"))
	draw_circle(foot + Vector2(0, -44) + iso(Vector2.from_angle(watcher.turn)) * 7.0, 8.0, Color("6a5a50") if dark else Color("ffd98a"))


## A pumpkin shell on its way down.
func _draw_shell(blast: Dictionary) -> void:
	var way: float = 1.0 - minf((blast.left + _late()) / blast.time, 1.0)
	var at := iso(blast.from.lerp(blast.pos, way)) + Vector2(0, -20.0 - sin(PI * way) * 260.0)
	if art.props.has("shell"):
		_draw_sprite("shell", at)
		return
	draw_circle(at, 15.0, Color(0.08, 0.05, 0.05))
	draw_circle(at, 12.5, Color("c9692a"))
	draw_circle(at + Vector2(-4, -4), 4.0, Color("f0a050"))


## Yours climbs the pole.
func _draw_flag(pole: Vector2) -> void:
	var top := iso(pole) + Vector2(0, lerpf(-40.0, -118.0, world.flag))
	var points := PackedVector2Array()
	for i in 7:
		points.append(top + Vector2(i * 8.0, sin(world.time * 4.0 + i) * 3.0))
	for i in range(6, -1, -1):
		points.append(top + Vector2(i * 8.0, 26.0 + sin(world.time * 4.0 + i) * 3.0))
	draw_colored_polygon(points, Color("6d4a78"))
	draw_circle(top + Vector2(24, 13), 6.0, Color("e8dcc0"))


# ---------------------------------------------------------------- the Heap

## The host and the tables of the Dinner Party, the clock and its weights.
func _draw_heap_piece(id: String, at: Vector2) -> void:
	match id:
		"host": _draw_prop("host_" + world.heap.host, at)
		"clock": _draw_prop("clock", at)
		"table":
			var table: Dictionary = _nearest(world.heap.tables, at)
			_draw_prop("table", at)
			_draw_prop("plate_empty" if table.eaten >= 1.0 else "plate_full", at, Color.WHITE, 1.0, 34.0)
		"weight":
			_draw_prop("weight_wound" if _nearest(world.heap.weights, at).wound else "weight", at)


static func _nearest(list: Array, at: Vector2) -> Dictionary:
	var best: Dictionary = list[0]
	for item: Dictionary in list:
		if item.pos.distance_squared_to(at) < best.pos.distance_squared_to(at):
			best = item
	return best


## On the floor: how far each plate is eaten, how long the clock still runs, where the pendulums swing, what the Count sucks in.
func _draw_heap_marks() -> void:
	var heap = world.heap
	var place: Dictionary = world.level.places[world.here] if world.here >= 0 else {"type": "", "state": ""}
	if place.type == "banquet" and place.state == "":
		if heap.host != "eats":  # his look goes all round
			var hot := 1.0 if heap.host == "looks" else 0.4 + 0.25 * sin(world.time * 14.0)
			draw_circle(place.pos, place.radius * TILE, Color(0.95, 0.3, 0.2, 0.2 * hot))
			draw_arc(place.pos, place.radius * TILE, 0, TAU, 64, Color(0.95, 0.3, 0.2, 0.8 * hot), 4.0)
		for table in heap.tables:
			if table.eaten < 1.0:
				draw_arc(table.pos, heap.EAT_REACH - 16.0, 0, TAU, 32, Color(0.9, 0.85, 0.6, 0.35), 2.5)
				draw_arc(table.pos, heap.EAT_REACH - 16.0, -PI / 2.0, -PI / 2.0 + TAU * table.eaten, 32, Color(0.98, 0.85, 0.4, 0.9), 5.0)
	for pendulum in heap.pendulums:
		if pendulum.place != world.here:
			continue
		draw_line(pendulum.a, pendulum.b, Color(0.08, 0.05, 0.05, 0.55), 12.0)
		draw_line(pendulum.a, pendulum.b, Color(0.85, 0.7, 0.35, 0.45), 3.0)
		if place.state == "":
			var at: Vector2 = heap.bob(pendulum, -_late())
			draw_circle(at, heap.BOB, Color(DANGER, 0.35))
			draw_arc(at, heap.BOB, 0, TAU, 28, Color(DANGER, 0.8), 2.5)
	if place.type == "pendulum" and place.state == "":
		for weight in heap.weights:
			draw_arc(weight.pos, 34.0, 0, TAU, 28, Color(0.98, 0.85, 0.4, 0.9) if weight.wound else Color(0.9, 0.85, 0.6, 0.45), 5.0 if weight.wound else 2.5)
	if heap.clock_left > 0.0 and place.type == "pendulum":
		draw_arc(place.pos, 62.0, -PI / 2.0, -PI / 2.0 + TAU * heap.clock_left / heap.CLOCK_TIME, 48, Color(1.0, 0.45, 0.25, 0.95) if heap.clock_left < 5.0 else Color(0.98, 0.85, 0.4, 0.9), 7.0)
	var count: Node2D = world.boss
	if count != null and count.kind == "count" and count.awake:
		var hungry: bool = count.mode in ["breath", "inhale"]
		for pile in world.piles:  # what he can swallow shows on any floor
			var wide: float = (30.0 + minf(pile.amount, 24.0) * 0.5) * (1.12 + 0.12 * sin(world.time * 12.0) if hungry else 1.0)
			var rim: Color = Content.FAMILY_COLORS[pile.family].lightened(0.35)
			draw_circle(_dug_at(pile), wide + 7.0, Color(0.03, 0.02, 0.04, 0.6))
			draw_circle(_dug_at(pile), wide, Color(rim, 0.5 if hungry else 0.28))
			draw_arc(_dug_at(pile), wide, 0, TAU, 28, Color(rim, 1.0 if hungry else 0.75), 6.0 if hungry else 3.5)
	if count != null and count.kind == "count" and count.awake and count.mode in ["toast", "knives"]:  # it will reach everywhere
		var at := _shown(count)
		var near: float = 1.0 - count.clock / count.TOAST_TIME if count.mode == "toast" else 1.0
		for i in 3:
			_draw_ring(at, 150.0 + i * 170.0, Color(DANGER, 0.15 + 0.5 * near), 4.0)
		if count.mode == "knives":
			_draw_ring(at, count.knives_out(), Color(0.05, 0.03, 0.04, 0.4), 16.0)
	if count != null and count.awake and not count.buried and count.mode in ["breath", "inhale"]:
		var at := _shown(count)
		for i in 26:  # it all runs inwards
			var far := 1.0 - fmod(world.time * (0.7 if count.mode == "breath" else 1.3) + i * 0.37, 1.0)
			var angle := i * TAU / 13.0 + far * 1.6
			draw_arc(at, 60.0 + far * 460.0, angle, angle + 0.35, 8, Color(0.92, 0.86, 0.66, 0.85 * (1.0 - far)), 6.0)
		draw_arc(at, count.stats.radius + 32.0, 0, TAU, 32, Color(DANGER, 0.8), 3.0)


## It hangs from somewhere above the light.
func _draw_pendulum(pendulum: Dictionary) -> void:
	var at := iso(world.heap.bob(pendulum, -_late()))
	var top := iso((pendulum.a + pendulum.b) / 2.0) + Vector2(0, -430)
	draw_line(top, at + Vector2(0, -30), Color(0.06, 0.04, 0.05), 8.0)
	draw_line(top, at + Vector2(0, -30), Color("a88a4c"), 4.0)
	if art.props.has("pendulum"):
		_draw_sprite("pendulum", at)
		return
	draw_circle(at + Vector2(0, -26), 30.0, Color(0.06, 0.04, 0.05))
	draw_circle(at + Vector2(0, -26), 26.0, Color("c9a24a"))
	draw_circle(at + Vector2(-6, -32), 11.0, Color("ecd48a"))


## Mulch about to get up: it hops, higher and higher, squashes where it lands, and throws crumbs.
func _draw_wriggle(pile: Dictionary, size: float) -> void:
	var near: float = clampf((pile.lain - world.heap.REST) / world.heap.WRIGGLE, 0.0, 1.0)
	var beat := fmod(pile.lain * 2.4, 1.0)
	var hop := sin(PI * minf(beat / 0.7, 1.0))
	var at := _dug_at(pile) + Vector2(sin(world.time * 34.0), sin(world.time * 27.0)) * (2.0 + 2.5 * near)
	for i in 5:
		var out := Vector2.from_angle(i * TAU / 5.0 + pile.pos.x) * (16.0 + 26.0 * beat)
		draw_circle(iso(at + out) + Vector2(0, -34.0 * hop * (0.6 + 0.4 * near)), 3.5, Color("4a3524"))
	_draw_prop("mulch_" + pile.family, at, Color(1.0, 1.0, 1.0).lerp(Color(1.5, 1.15, 0.8), near * (0.5 + 0.5 * sin(world.time * 16.0))), size * (0.95 + 0.25 * hop), hop * (8.0 + 16.0 * near))


## He swells before he breathes in, and shivers with it while he does.
func _breath(count: Node2D) -> float:
	if count.mode == "breath":
		return 1.0 + 0.16 * (1.0 - count.clock / count.BREATH_TIME)
	return 1.12 + 0.03 * sin(world.time * 40.0) if count.mode == "inhale" else 1.0


## A circle on the ground that stops where the banks begin.
func _draw_ring(at: Vector2, radius: float, color: Color, width: float) -> void:
	for i in 64:
		var from := at + Vector2.from_angle(TAU * i / 64.0) * radius
		var to := at + Vector2.from_angle(TAU * (i + 1) / 64.0) * radius
		if world.level.tile_at(Level.tile_of(from)) != Level.WALL and world.level.tile_at(Level.tile_of(to)) != Level.WALL:
			draw_line(from, to, color, width)


## A ring of cutlery at chest height, over the heads of the dead. While he speaks it already hangs around him, trembling.
func _draw_knives(count: Node2D) -> void:
	var out: float = count.knives_out() - _late() * count.KNIVES_SPEED
	if count.mode == "toast":
		var near: float = 1.0 - count.clock / count.TOAST_TIME
		out = count.stats.radius + 30.0 + 26.0 * smoothstep(0.0, 0.5, near) + near * 4.0 * sin(world.time * 50.0)
	for i in 40:
		var way := Vector2.from_angle(i * TAU / 40.0 + 0.1 * (i % 3))
		var at := _shown(count) + way * (out + 12.0 * (i % 2))
		if world.level.tile_at(Level.tile_of(at)) == Level.WALL:
			continue
		var tip := iso(at + way * 26.0) + Vector2(0, -46)
		var end := iso(at) + Vector2(0, -46)
		draw_line(end, tip, Color(0.06, 0.04, 0.05), 7.0)
		draw_line(end, tip, Color("dfe3e8"), 3.5)
		draw_line(iso(at - way * 40.0) + Vector2(0, -46), end, Color(0.9, 0.92, 1.0, 0.25), 2.0)


## Roots shoot up out of a marked spot the moment it strikes.
func _draw_roots(blast: Dictionary) -> void:
	var up: float = clampf(1.0 - blast.left / 0.16, 0.0, 1.0)
	for i in 5:
		var foot := iso(blast.pos + Vector2.from_angle(i * TAU / 5.0 + blast.pos.x) * 22.0)
		var lean := (12.0 + 5.0 * (i % 3)) * (1.0 if i % 2 else -1.0)
		var tall: float = (44.0 + 15.0 * (i % 3)) * up
		_draw_root(foot, lean, tall, 15.0, Color(0.11, 0.07, 0.07))
		_draw_root(foot, lean, tall - 3.0, 11.5, Color("a5845c"))
		_draw_root(foot + Vector2(2.0, 0), lean, tall - 6.0, 5.0, Color("6b4c33"))


## One bent root that thins out towards the tip. It only ever climbs, or its outline would cross itself.
func _draw_root(foot: Vector2, lean: float, tall: float, thick: float, colour: Color) -> void:
	if tall < 4.0:
		return
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	for k in 7:
		var t := k / 6.0
		var at := foot + Vector2(lean * t * t + sin(t * 5.0) * lean * 0.22, -tall * (1.0 - pow(1.0 - t, 1.5)))
		var half := thick * 0.5 * (1.0 - t * 0.9) + (1.5 if k == 0 else 0.0)
		left.append(at + Vector2(-half, 0))
		right.append(at + Vector2(half, 0))
	right.reverse()
	draw_colored_polygon(left + right, colour)


## Soil that trembles while the Duke is quiet. Where he really is there are flowers on it, and it shakes harder.
func _draw_tremor(spot: Dictionary) -> void:
	var shake := Vector2(sin(world.time * (42.0 if spot.real else 24.0) + spot.pos.x) * (4.5 if spot.real else 2.0), 0)
	_draw_prop("mulch_bloom", spot.pos + shake, Color(0.8, 0.65, 0.5), 1.7)
	if spot.real:
		for i in 3:
			_draw_sprite("growth_bloom", iso(spot.pos) + shake * 1.6 + Vector2(-19.0 + 19.0 * i, -20.0 - 8.0 * (i % 2)), Color.WHITE, 1.5)


## The Count on his way through the ground: nothing shows but the hat, and the earth it ploughs up.
func _draw_diving_hat(count: Node2D) -> void:
	var at := _shown(count)
	_draw_prop("mulch_bloom", at + Vector2(sin(world.time * 30.0) * 4.0, 0), Color(0.8, 0.65, 0.5), 2.4)
	_draw_prop("count_hat", at, Color.WHITE, 1.0, 10.0 + 3.0 * sin(world.time * 14.0))


## Stand-ins for the props of the Heap. False if this is none of them.
func _draw_heap_prop(id: String, foot: Vector2, tint: Color) -> bool:
	var ink := Color("1c1518") * tint
	match id:
		"table":
			draw_rect(Rect2(foot + Vector2(-4, -32), Vector2(8, 34)), ink)
			draw_set_transform(foot + Vector2(0, -34), 0.0, Vector2(1.0, 0.5))
			draw_circle(Vector2.ZERO, 34.0, ink)
			draw_circle(Vector2.ZERO, 31.0, Color("d8ccb4") * tint)
			draw_set_transform(Vector2.ZERO)
		"plate_full":
			draw_circle(foot + Vector2(0, -6), 13.0, ink)
			draw_circle(foot + Vector2(0, -6), 11.0, Color("c4c8d0") * tint)
			draw_circle(foot + Vector2(0, -19), 3.5, Color("c4c8d0") * tint)
		"plate_empty":
			draw_set_transform(foot, 0.0, Vector2(1.0, 0.5))
			draw_circle(Vector2.ZERO, 14.0, Color("eae6dc") * tint)
			draw_circle(Vector2.ZERO, 8.0, Color("b9b2a4") * tint)
			draw_set_transform(Vector2.ZERO)
		"guest0", "guest1", "guest2":
			draw_rect(Rect2(foot + Vector2(-14, -62), Vector2(28, 62)), Color("4a3328") * tint)
			draw_circle(foot + Vector2(3, -50), 12.0, Color("cfc7b0") * tint)
			draw_rect(Rect2(foot + Vector2(-10, -40), Vector2(20, 26)), Color(["5a3f5c", "3f5c50", "6a4038"][int(id.right(1))]) * tint)
		"host_eats", "host_warn", "host_looks":
			draw_rect(Rect2(foot + Vector2(-20, -96), Vector2(40, 96)), Color("4c2a34") * tint)
			var head := foot + Vector2(0, -78.0 if id == "host_eats" else -96.0 if id == "host_warn" else -108.0)
			draw_circle(head, 20.0, Color("b8b094") * tint)
			for side in [-7.0, 7.0]:
				draw_circle(head + Vector2(side, 0), 5.5 if id == "host_looks" else 2.0, Color("ff6a4d") if id == "host_looks" else ink)
		"clock":
			draw_rect(Rect2(foot + Vector2(-27, -170), Vector2(54, 172)), ink)
			draw_rect(Rect2(foot + Vector2(-24, -167), Vector2(48, 166)), Color("6a4326") * tint)
			draw_circle(foot + Vector2(0, -138), 20.0, Color("e8dcc0") * tint)
			for hand in [[world.time * 0.9, 16.0], [world.time * 0.08, 10.0]]:
				draw_line(foot + Vector2(0, -138), foot + Vector2(0, -138) + Vector2.from_angle(hand[0]) * hand[1], ink, 2.5)
		"weight", "weight_wound":
			var up := 34.0 if id == "weight_wound" else 0.0
			draw_line(foot + Vector2(0, -110), foot + Vector2(0, -40.0 - up), Color("a88a4c") * tint, 3.0)
			draw_rect(Rect2(foot + Vector2(-13, -52.0 - up), Vector2(26, 50)), ink)
			draw_rect(Rect2(foot + Vector2(-10, -49.0 - up), Vector2(20, 44)), (Color("f0cf70") if up > 0.0 else Color("8f7a48")) * tint)
		"count_hat":
			draw_rect(Rect2(foot + Vector2(-24, -58), Vector2(48, 52)), ink)
			draw_rect(Rect2(foot + Vector2(-24, -18), Vector2(48, 9)), Color("7a2f4a") * tint)
			draw_rect(Rect2(foot + Vector2(-42, -8), Vector2(84, 9)), ink)
		_: return false
	return true


## Stand-ins for the vermin of the Heap, with the outline they should have. False if this is none of them.
func _draw_heap_body(id: String, foot: Vector2, color: Color, height: float, pose: String) -> bool:
	var ink := Color(0.1, 0.07, 0.08)
	var up := -6.0 if pose == "windup" else 0.0
	match id:
		"heapling":
			for side in [-11.0, 0.0, 11.0]:
				draw_circle(foot + Vector2(side, -9.0 + up * (1.0 if side == 0.0 else 0.3)), 11.0, ink)
				draw_circle(foot + Vector2(side, -9.0 + up * (1.0 if side == 0.0 else 0.3)), 9.0, color.darkened(0.25))
			draw_line(foot + Vector2(6, -16), foot + Vector2(13, -32), Color("c4c8d0"), 3.0)
		"teapot":
			for side in [-18.0, -9.0, 9.0, 18.0]:
				draw_line(foot + Vector2(side * 0.6, -14), foot + Vector2(side * 1.3, 0), Color("b5563a"), 4.0)
			draw_circle(foot + Vector2(0, -29.0 + up), 20.0, ink)
			draw_circle(foot + Vector2(0, -29.0 + up), 17.5, Color("e4e0d4").lerp(color, 0.25))
			draw_line(foot + Vector2(15, -28.0 + up), foot + Vector2(31, -44.0 + up), Color("e4e0d4").lerp(color, 0.25), 7.0)
			draw_circle(foot + Vector2(0, -50.0 + up), 4.5, ink)
		"tailcoat":
			var high := foot + Vector2(0, -34.0 + 4.0 * sin(world.time * 4.0) + up)
			draw_colored_polygon(PackedVector2Array([high + Vector2(-19, -26), high + Vector2(19, -26), high + Vector2(13, 4), high + Vector2(17, 27), high + Vector2(0, 9), high + Vector2(-17, 27), high + Vector2(-13, 4)]), ink)
			draw_colored_polygon(PackedVector2Array([high + Vector2(-6, -26), high + Vector2(6, -26), high + Vector2(0, -6)]), Color("e8e2d2").lerp(color, 0.3))
			for side in [-1.0, 1.0]:
				draw_line(high + Vector2(side * 18.0, -22), high + Vector2(side * 30.0, 4), ink, 8.0)
		"butler":
			var tall := 92.0 if pose == "dazed" else 124.0
			draw_rect(Rect2(foot + Vector2(-9, -tall), Vector2(18, tall)), ink)
			draw_rect(Rect2(foot + Vector2(-4, 12.0 - tall), Vector2(8, 30)), Color("e8e2d2"))
			draw_circle(foot + Vector2(12.0 if pose == "dazed" else 0.0, -tall - 8.0), 12.0, Color("b8b094").lerp(color, 0.3))
			draw_circle(foot + Vector2(20, -64), 15.0, Color("c4c8d0"))
		"count":
			var wide := height * 0.56
			draw_circle(foot + Vector2(0, -wide * 0.8), wide + 3.0, ink)
			draw_circle(foot + Vector2(0, -wide * 0.8), wide, Color("5a4a34").lerp(color, 0.3))
			for i in 7:
				draw_circle(foot + Vector2.from_angle(i * 2.1) * wide * 0.7 + Vector2(0, -wide * 0.8), wide * 0.16, Color(["8a909a", "7a4a5c", "9a7a44", "7c7a3c"][i % 4]))
			var mouth := wide * (0.42 if pose in ["inhale", "belch", "dazed"] else 0.12)
			draw_circle(foot + Vector2(0, -wide * 0.75), mouth, ink)
			_draw_heap_prop("count_hat", foot + Vector2(0, -wide * (1.4 if pose == "bow" else 1.62) + up), Color.WHITE)
		_: return false
	return true


func _draw_wire(wire: Dictionary) -> void:
	var from := iso(wire.a) + Vector2(0, -16)
	var to := iso(wire.b) + Vector2(0, -16)
	var points := PackedVector2Array()
	for i in 9:
		points.append(from.lerp(to, i / 8.0) + Vector2(0, sin(PI * i / 8.0) * 9.0))
	draw_polyline(points, Color(0.05, 0.03, 0.05, 0.9), 4.5)
	var glint := pow(maxf(sin(world.time * 2.4 + wire.a.x), 0.0), 6.0)
	draw_polyline(points, Color("b9a7a0").lerp(Color("fff2c8"), glint), 1.8 + glint * 1.6)
	for i in range(1, 8):  # thorns, and two bells
		draw_line(points[i], points[i] + Vector2(3 if i % 2 == 0 else -3, -7), Color("b9a7a0"), 1.8)
	for i in [3, 5]:
		draw_circle(points[i] + Vector2(0, 7), 4.5, Color(0.05, 0.03, 0.05))
		draw_circle(points[i] + Vector2(0, 7), 3.0, Color("d9a441"))


## The Eye's stare, health bars and alarm marks go over everything.
func _draw_above() -> void:
	if world.boss != null and world.boss.kind == "count" and world.boss.mode in ["toast", "knives"]:
		_draw_knives(world.boss)
	_draw_clues()
	if world.here >= 0 and world.level.places[world.here].type == "vigil" and world.eye_state() == "open" and world.seen_by_eye():
		var eye: Vector2 = iso(world.level.places[world.here].pos) + Vector2(0, -30)
		draw_line(eye, iso(_shown(world.player)) + Vector2(0, -30), Color(0.95, 0.2, 0.2, 0.4), 4.0)
	for enemy: Node2D in _in_view:
		if enemy == world.boss or enemy.title != "":  # that health is on the display
			continue
		var top: Vector2 = iso(_in_view[enemy]) + Vector2(0, -enemy.stats.radius * 2.4 - 24.0)
		if enemy.hp < enemy.stats.hp:
			var half: float = enemy.stats.radius
			draw_rect(Rect2(top + Vector2(-half - 1, -1), Vector2(half * 2.0 + 2, 6)), Color(0, 0, 0, 0.6))
			draw_rect(Rect2(top + Vector2(-half, 0), Vector2(half * 2.0 * maxf(enemy.hp, 0.0) / enemy.stats.hp, 4)), Color("e8604a"))
		var mark := "!" if enemy.alert else ("?" if enemy.search_left > 0.0 else "")
		if enemy.stats.sighted and mark != "":
			draw_string_outline(ThemeDB.fallback_font, top + Vector2(-5, -4), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 6, Color(0, 0, 0, 0.7))
			draw_string(ThemeDB.fallback_font, top + Vector2(-5, -4), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("ff6a4d") if enemy.alert else Color("ffe08a"))


func _draw_front() -> void:
	var boss: Node2D = world.boss
	if boss != null and boss.awake:
		if boss.kind == "count" and boss.order != "":
			_draw_words(boss.order, iso(_shown(boss)) + Vector2(0, -285.0 * boss.size()))
		elif boss.kind == "morell" and boss.order != "" and boss.act_left > 0.0:
			_draw_words(boss.order, iso(_shown(boss)) + Vector2(0, -150))
	if _farewell_time() >= SUNBEAM:
		_draw_sun()


## What a boss says: over his head, or as near to it as the display leaves room.
func _draw_words(words: String, at: Vector2) -> void:
	const SIZE := 32
	var half: float = Ink.plain.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE).x / 2.0
	var room := get_viewport_rect().size
	var spot: Vector2 = get_viewport_transform() * at
	spot.x = clampf(spot.x, 30.0 + half, room.x - 30.0 - half) - half
	var under_map := smoothstep(room.x - 335.0, room.x - 275.0, spot.x + half * 2.0)  # that is on the right, the mulch jar on the left
	var under_jar := smoothstep(280.0, 220.0, spot.x)
	spot.y = clampf(spot.y, 180.0 + 52.0 * under_map + 35.0 * under_jar, room.y - 190.0)
	front.draw_string_outline(Ink.plain, spot, words, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, 10, Color(0, 0, 0, 0.85))
	front.draw_string(Ink.plain, spot, words, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, Color("ffe08a"))


# ---------------------------------------------------------------- characters

func _draw_remains(remains: Dictionary) -> void:
	if remains.boss == "count":
		_draw_farewell(remains)
	elif art.props.has("heap_" + remains.boss):
		_draw_prop("heap_" + remains.boss, remains.pos)
	else:
		_draw_prop("mulch_rotten", remains.pos, Color.WHITE, 3.0)


# ---------------------------------------------------------------- the last one

## Seconds since the Count died, or -1.
func _farewell_time() -> float:
	return world.FAREWELL_TIME - world.farewell if world.over == "won" and world.remains.get("boss") == "count" else -1.0


## Whoever stands behind him, or behind what is left of him, steps out to the side. Only what you see moves.
func _step_out() -> void:
	_stage = Vector2.ZERO
	var from := iso(world.player.position)
	var gap: Vector2 = from - iso(world.remains.pos)
	var wide: float = 165.0 * world.remains.size
	if gap.y > 12.0 or gap.y < -250.0 * world.remains.size or absf(gap.x) > wide:
		return
	for side: float in [1.0, -1.0] if gap.x >= 0.0 else [-1.0, 1.0]:
		var spot := flat(from + Vector2(side * wide - gap.x, 0))
		if world.level.tile_at(Level.tile_of(spot)) == Level.FLOOR:
			_stage = spot - world.player.position
			return


## A little light on him, for he likes that. Then none, and then the sun.
func _light_farewell(f: float) -> void:
	if _stage == Vector2.INF:
		_step_out()
	var beam := smoothstep(SUNBEAM, SUNBEAM + 0.35, f)
	get_node("../Darkness").color = _daylight.lerp(Color(0.2, 0.17, 0.26), smoothstep(0.0, 1.2, f)).lerp(Color(0.85, 0.7, 0.5), smoothstep(SUNBEAM + 0.3, world.FAREWELL_TIME, f))
	abyss.visible = true
	if f < SUNBEAM:
		abyss.position = iso(world.remains.pos) + Vector2(0, -50)
		abyss.color = Color("e8d8c8")
		abyss.scale = Vector2(2.6, 2.0)
		var apart := (iso(_shown(world.player)) - iso(world.remains.pos)).length()  # your own light does the rest
		abyss.energy = (0.6 + 0.5 * smoothstep(150.0, 400.0, apart)) * smoothstep(0.0, 0.6, f) * (1.0 - 0.6 * smoothstep(HAT_DOWN + 0.1, SUNBEAM - 0.1, f))
	else:
		abyss.position = iso(_shown(world.player)) + Vector2(0, -26)
		abyss.color = Color("ffd27a")
		abyss.scale = Vector2(1.1, 0.9) * (1.0 + 3.0 * smoothstep(SUNBEAM + 0.3, world.FAREWELL_TIME, f))
		abyss.energy = 0.5 * beam


## How far each jerk has got, 0 to 1.
static func _jerked(f: float, i: int) -> float:
	return ease(clampf((f - SINKS[i]) / 0.17, 0.0, 1.0), 0.4)


## He clutches his hat, reels, and sinks into his own heap. The hat has its own idea of an exit.
func _draw_farewell(remains: Dictionary) -> void:
	var f := _farewell_time()
	var foot := iso(remains.pos)
	var large: float = remains.size
	var seen := {"facing": 45.0 - rad_to_deg(turn), "walked": 0.0, "moving": false}
	var sunk := 0.1 * _jerked(f, 0) + 0.2 * _jerked(f, 1) + 0.7 * _jerked(f, 2)
	var grown := 0.3 * _jerked(f, 0) + 0.35 * _jerked(f, 1) + 0.35 * _jerked(f, 2)
	var wide := 1.75 * large
	if f < SINKS[2] + 0.17:
		var reel := smoothstep(SWAYS, SWAYS + 0.35, f)
		var lean := 0.085 * reel * sin((f - SWAYS) * TAU * 0.95) + 0.012 * (1.0 - reel) * sin(f * 60.0)
		draw_set_transform_matrix(Transform2D(lean, foot) * Transform2D(0.0, -foot))
		_draw_character("count", remains.pos, seen, "hurt" if f < SWAYS else "dazed", -1.0, Color.WHITE, Color("5a4a34"), 100.0, 0.0, sunk * 262.0 * large, large, foot + Vector2(0, -12) if sunk > 0.0 else Vector2.INF)
		draw_set_transform_matrix(Transform2D.IDENTITY)
	if grown > 0.0:
		var bounce := 0.0
		for start: float in SINKS + [HAT_DOWN]:
			var old := (f - start) / 0.28
			bounce += sin(old * PI) * (0.1 if start != HAT_DOWN else 0.05) if old > 0.0 and old < 1.0 else 0.0
		draw_set_transform(foot, 0.0, Vector2((1.0 + bounce) * (0.6 + 0.4 * grown), (1.0 - bounce) * (0.15 + 0.85 * grown)) * wide)
		_draw_sprite("heap_count_bare", Vector2.ZERO, Color(1, 1, 1, minf(grown * 4.0, 1.0)), 0.5)
		draw_set_transform_matrix(Transform2D.IDENTITY)
	for i in 3:
		_draw_burst(foot, (f - SINKS[i]) / 0.9, 105.0 * large, [0.6, 0.75, 1.0][i], i)
	var up := (f - HAT_UP) / (HAT_DOWN - HAT_UP)
	if up >= 0.0:
		var rest := Vector2(-20, -44) * wide  # the middle of the hat as it lies there
		var landed := clampf((f - HAT_DOWN) / 0.22, 0.0, 1.0)
		var squash := 0.24 * sin(landed * PI) * (1.0 - landed * 0.4)
		var part := minf(up, 1.0)
		var at := foot + rest + Vector2(0, 26.0 * (1.0 - smoothstep(0.0, 0.25, part)) - 4.0 * 64.0 * large * part * (1.0 - part))
		draw_set_transform_matrix(Transform2D(TAU * (part - 1.0) if part < 1.0 else 0.0, at + Vector2(0, 26.0 * squash * wide)) * Transform2D(0.0, Vector2(1.0 + squash, 1.0 - squash) * wide * lerpf(0.45, 1.0, smoothstep(0.0, 0.2, part)), 0.0, Vector2.ZERO) * Transform2D(0.0, -rest / wide))
		_draw_sprite("heap_count_hat" if part == 1.0 else "heap_count_hat_whole", Vector2.ZERO, Color(1, 1, 1, clampf(part * 12.0, 0.0, 1.0)), 0.5)
		draw_set_transform_matrix(Transform2D.IDENTITY)
	_draw_burst(foot + Vector2(0, -50.0 * wide), (f - HAT_DOWN) / 0.6, 45.0 * large, 0.4, 7)
	_draw_steam(foot + Vector2(0, -34.0 * wide), f - SINKS[1], large)


## Dust in a ring, clods that jump, and leaves that take their time. `old`: 0 to 1; the leaves are slower.
func _draw_burst(at: Vector2, old: float, wide: float, much: float, which: int) -> void:
	if old < 0.0 or old > 4.0:
		return
	if old < 1.0:
		for i in 14:
			var spread := Vector2.from_angle(TAU * i / 14.0) * Vector2(1.0, 0.42) * wide * (0.75 + 0.55 * sqrt(old))
			var size := (46.0 + 60.0 * old) * much
			draw_texture_rect(puff, Rect2(at + spread - Vector2(size, size * 0.8 + 36.0 * old) / 2.0, Vector2(size, size * 0.8)), false, Color(0.72, 0.63, 0.6, 0.75 * much * pow(1.0 - old, 1.4)))
		for i in int(26 * much):
			var way := fposmod(i * 0.618 + which * 0.31, 1.0) * TAU
			var reach := wide * (0.5 + 0.9 * fposmod(i * 0.37, 1.0)) * old
			var high := (60.0 + 90.0 * fposmod(i * 0.77, 1.0)) * much * 4.0 * old * (1.0 - old)
			draw_circle(at + Vector2(cos(way) * (wide * 0.35 + reach), sin(way) * reach * 0.42 - high - 20.0 * (1.0 - old)), (1.4 + 0.7 * (i % 4)) * (1.0 - 0.4 * old), [Color("4a3428"), Color("6b4a34"), Color("5e6a34"), Color("7a5c38")][i % 4])
	for i in int(7 * much):
		var life := old / (2.4 + 0.2 * (i % 5))
		if life < 1.0 and old > 0.0:
			var side := fposmod(i * 0.618 + which * 0.23, 1.0) * 2.0 - 1.0
			var high := 170.0 * much * (1.0 - pow(1.0 - minf(life * 4.0, 1.0), 2.0)) * (1.0 - smoothstep(0.2, 1.0, life))
			var spot := at + Vector2(side * wide * (0.45 + 1.25 * sqrt(life)) + 12.0 * sin(old * 5.0 + i), 22.0 * fposmod(i * 0.4, 1.0) - high)
			draw_set_transform(spot, old * (2.0 + i % 3) * signf(side) + i, Vector2(1.0, 0.35 + 0.65 * absf(sin(old * 4.0 + i))) * 1.15)
			_draw_sprite("decal_leaf%d" % (i % 2), Vector2.ZERO, Color([Color("d8c0a0"), Color.WHITE, Color("c8d890")][i % 3], 1.0 - smoothstep(0.8, 1.0, life)))
			draw_set_transform_matrix(Transform2D.IDENTITY)


## What is left of all that hot air.
func _draw_steam(at: Vector2, t: float, large: float) -> void:
	if t <= 0.0:
		return
	for i in 10:
		var life := fposmod(t * 0.38 + i * 0.618, 1.0)
		if life > t * 0.38 + 0.02:  # not before it started
			continue
		var x := (fposmod(i * 0.37, 1.0) - 0.5) * 110.0 * large + 16.0 * sin(t * 1.6 + i * 2.0 + life * 3.0)
		var size := (26.0 + 60.0 * life) * large
		draw_texture_rect(puff, Rect2(at + Vector2(x, -130.0 * life * large) - Vector2(size, size * 1.3) / 2.0, Vector2(size, size * 1.3)), false, Color(1.0, 0.98, 0.9, 0.3 * sin(life * PI)))


## The first daylight in the whole game: a thread of it finds you, opens, and is everywhere.
func _draw_sun() -> void:
	var f := _farewell_time()
	var t := f - SUNBEAM
	var full := get_viewport_rect().size
	var foot: Vector2 = get_viewport().get_canvas_transform() * (iso(_shown(world.player)) + Vector2(0, 2))
	var near_by: float = world.camera.zoom.x
	var in_it := smoothstep(0.0, 0.3, t)
	var half := (24.0 + 26.0 * smoothstep(0.0, 1.0, t)) * near_by * lerpf(0.4, 1.0, in_it) + 950.0 * pow(clampf((t - 0.35) / 1.25, 0.0, 1.0), 2.3)
	var top := Vector2(foot.x + (foot.y + 60.0) * 0.16, -60.0)
	var none := Color(GOLD, 0.0)
	var down := lerpf(0.35, 1.0, ease(clampf(t / 0.22, 0.0, 1.0), 0.5))  # it falls
	var end := top.lerp(foot, down)
	for ray: Array in [[1.0, 0.0, 0.3], [0.62, -0.12, 0.2], [0.34, 0.22, 0.16], [0.16, -0.45, 0.18]]:  # share of its width, how far aside, how bright
		var glow := Color("ffd27c", ray[2] * in_it * (1.0 + 0.8 * smoothstep(0.5, 1.1, t)) * (1.0 + 0.1 * sin(world.time * 3.0 + ray[1] * 20.0)))
		var low := Color(glow, glow.a * 0.5)  # he is to be seen in it
		var middle := Vector2(half * ray[1], 0)
		for side in [-1.0, 1.0]:
			var out := Vector2(side * half * ray[0], 0)
			front.draw_primitive([top + middle * 0.6, top + (middle + out) * 0.6, end + middle + out, end + middle], [glow, none, none, low], [])
			front.draw_primitive([end + middle, end + middle + out, end + middle * 0.8 + Vector2(0, half * ray[0] * 0.42)], [low, none, none], [])
	var pool := Vector2(half * 2.7, half * 1.25)
	front.draw_texture_rect(puff, Rect2(foot - pool / 2.0, pool), false, Color(1.0, 0.86, 0.55, 0.24 * in_it * smoothstep(0.75, 1.0, down)))
	for i in 34:  # what floats in it
		var life := fposmod(world.time * (0.07 + 0.012 * (i % 5)) + i * 0.618, 1.0)
		var along := top.lerp(foot, 0.25 + 0.75 * life)
		var aside := (fposmod(i * 0.377, 1.0) * 2.0 - 1.0) * minf(half, 260.0) * 0.72 + 9.0 * sin(world.time * 1.3 + i)
		front.draw_circle(along + Vector2(aside, 0), 1.2 + 0.5 * (i % 4), Color(1.0, 0.95, 0.78, 0.75 * in_it * sin(life * PI) * (0.6 + 0.4 * sin(world.time * 4.0 + i * 1.9))))
	front.draw_rect(Rect2(Vector2.ZERO, full), Color(GOLD, smoothstep(0.85, 1.65, t)))


# ---------------------------------------------------------------- the way down

## Seconds since he looked into the abyss, or -1.
func _pull_time() -> float:
	return -1.0 if world.pulled() == 0.0 else world.GRAB_TIME if world.over != "" else world.pulled() * world.GRAB_TIME


## The camera goes in close for the way down, and out again once you have landed. Returns the zoom.
func close_in(delta: float) -> float:
	var f := _farewell_time()
	if f >= 0.0:
		_light_farewell(f)
		return lerpf(_sight, 1.0, smoothstep(0.0, 1.0, f)) + minf(0.55, 0.66 / world.remains.size) * smoothstep(0.0, 1.0, f) + 0.2 * smoothstep(SUNBEAM - 0.3, world.FAREWELL_TIME, f)
	_aside = move_toward(_aside, 1.0 if world.held() else 0.0, delta / 0.7)
	var t := _pull_time()
	near = smoothstep(0.0, 0.9, t) if t >= 0.0 else move_toward(near, 0.0, delta / 1.2)
	get_node("../Darkness").color = _daylight.lerp(Color(0.13, 0.11, 0.2), near)
	abyss.visible = world.abyss != Vector2.INF
	if abyss.visible:
		var open := clampf((world.gape - JERKS[0]) / (world.ABYSS_OPEN - JERKS[0]), 0.0, 1.0)
		abyss.color = _depths()
		abyss.position = iso(world.abyss) + Vector2(0, 26)
		abyss.scale = Vector2(1.7, 1.0) * (0.4 + 0.6 * open)
		abyss.energy = 0.62 * open + 0.05 * sin(world.time * 9.0) + 0.03 * sin(world.time * 23.0)
	_sight = move_toward(_sight, sight(), delta * 0.5)
	return lerpf(_sight, 2.2, smoothstep(0.0, 1.0, near))


## How close the camera is by the light you carry: the further it reaches, the more of the land you see.
func sight() -> float:
	return 1.25 if "candle" in world.player.relics else 0.8 if "wick" in world.player.relics else 1.0  # the Candle wins


## How much of the land has to be drawn. As soon as the light grows, not only once the camera has got there.
func _seen() -> Vector2:
	return get_viewport_rect().size / minf(sight(), minf(_sight, 1.0))


## Where on the screen's plane the camera looks: at you, and at the very end also at who is going.
func looks_at() -> Vector2:
	var you := iso(_shown(world.player))
	var f := _farewell_time()
	if f < 0.0:
		if _aside > 0.0 and world.rescue != null and is_instance_valid(world.boss):
			you = you.lerp((iso(world.boss.position) + iso(world.rescue.stand)) / 2.0 + Vector2(0, -60), 0.55 * smoothstep(0.0, 1.0, _aside))
		return you
	var him := iso(world.remains.pos)
	var apart := maxf((him - you).length(), 1.0)
	var share := lerpf(maxf(0.6, 1.0 - 170.0 / apart), minf(0.35, 120.0 / apart), smoothstep(HAT_DOWN + 0.2, SUNBEAM + 0.5, f))  # both stay in the picture
	var high := lerpf(118.0, 46.0, smoothstep(SINKS[0], SINKS[2], f)) * float(world.remains.size)
	return (you.lerp(him, share) + Vector2(0, -high) - you) * smoothstep(0.0, 0.9, f) + you


## The camera goes up a little with the rising hand, and down with it.
func look_up() -> float:
	var t := _pull_time()
	return 34.0 * (smoothstep(PULL_RISE, PULL_RISE + 0.45, t) - smoothstep(PULL_GRAB, PULL_GRAB + 0.35, t))


## The light that comes up from the world below.
func _depths() -> Color:
	var next: String = Content.STRATA[mini(world.progress.strata + 1, Content.STRATA.size() - 1)].boss
	return {"widow": Color("a796f2"), "morell": Color("9fd98a"), "count": Color("78c0e0")}.get(next, Color("9fb4e8"))


## On his way round the edge to where he looks into it: `far` from 0 to 1. Never across.
func _round_abyss(from: Vector2, far: float) -> Vector2:
	var stand := Vector2(0, iso(Vector2.ONE.rotated(-turn) * world.ABYSS_STAND * TILE).y)
	var off: Vector2 = (iso(from) - iso(world.abyss)) / world.ABYSS
	var angle := lerp_angle(off.angle(), PI / 2.0, far)
	return flat(iso(world.abyss) + Vector2.from_angle(angle) * lerpf(off.length(), stand.y / world.ABYSS.y, far) * world.ABYSS)


## The crack itself. It opens in three jerks and then waits.
func _draw_crack(at: Vector2) -> void:
	var burst := 0
	for jerk: Array in [[JERKS[0], 1], [JERKS[0] + 0.07, 2], [JERKS[1], 3], [JERKS[1] + 0.07, 4], [JERKS[2], 5], [JERKS[2] + 0.06, 6], [JERKS[2] + 0.12, 7]]:
		burst = jerk[1] if world.gape >= jerk[0] else burst
	if burst > 0:
		_draw_character("crack", at, {"facing": 0.0, "walked": 0.0, "moving": false}, "open", (burst + 0.5) / 8.0, Color.WHITE, Color("0c0709"), 10.0, 0.0, 0.0, 2.5)
		_draw_depths(iso(at), burst / 7.0, world.gape)


## He looks into the crack, the next boss's hand rises, closes over him, holds you for one look, and pulls you
## down. His hat stays. Then it comes back for the hat.
func _draw_pull(player: Node2D) -> void:
	const FPS := 15.0
	const PALM := {"grab_widow": Vector2(18, 97), "grab_morell": Vector2(21, 104), "grab_count": Vector2(55, 137)}  # from his hat to where each hand is drawn from
	var t := _pull_time()
	var at := _shown(player)
	var crack: Vector2 = world.abyss
	var hand: String = "grab_" + Content.STRATA[world.progress.strata + 1].boss
	var still := {"facing": 0.0, "walked": 0.0, "moving": false}
	var plain := Color("3a2230")
	var hole := flat(iso(crack) + Vector2(0, 34))  # just inside its nearer edge
	var palm: Vector2 = PALM[hand]
	var from := iso(hole) - palm
	var closing := func(name: String, frame: float, count: int, lower := 0.0, mouth := Vector2.INF) -> void:
		_draw_character(hand, flat(from + Vector2(0, lower)), still, name, (clampf(floorf(frame), 0.0, count - 1.0) + 0.5) / count, Color.WHITE, plain, 80.0, 0.0, 0.0, 1.7 if hand == "grab_morell" else 2.0, mouth)
	var below := {"grab_widow": 114.0, "grab_morell": 80.0, "grab_count": 187.0}
	var held_low := 1.0 - (smoothstep(0.13, 0.47, t - PULL_GRAB) if hand == "grab_morell" else smoothstep(0.1, 0.27, t - PULL_GRAB))  # a long arm stays partly below, or its hand would leave the picture
	if t >= PULL_RISE and t < PULL_GRAB:
		closing.call("rise", (t - PULL_RISE) * FPS, 12, below[hand], iso(crack))
	var reaching := t - PULL_GRAB < 0.26  # the arms are behind you until the hands come down in front
	var grab := func() -> void:
		closing.call("grab", (t - PULL_GRAB) * FPS, 10, below[hand] * held_low, iso(crack) if reaching or held_low > 0.0 else Vector2.INF)
	if t >= PULL_GRAB and reaching:
		grab.call()
	if t < PULL_GRAB:
		var goes := _round_abyss(player.position, smoothstep(0.0, STEPS_UP, t + 0.05)) - at
		var walks := t < STEPS_UP and goes.length() > 2.0
		_draw_undertaker(at, {"facing": rad_to_deg(goes.angle()) if walks else (225.0 if t < PULL_GRAB - 0.25 else 45.0) - rad_to_deg(turn), "walked": t, "moving": walks}, "walk" if walks else "idle", -1.0, Color.WHITE)
		return
	at = at.lerp(hole, smoothstep(0.35, 0.6, t - PULL_GRAB))  # off his feet, over the edge
	var frame := minf(floorf((t - PULL_GRAB) * FPS), 15.0)  # of the 24 in which he is grabbed; in the 15th he looks at you
	if t >= PULL_DOWN:
		frame = minf(16.0 + floorf((t - PULL_DOWN) * FPS), 22.0)
	var back := t - PULL_HAT  # the hand comes back
	var taken := smoothstep(0.32, 0.55, back) * 75.0
	if back >= 0.0 and back < 0.6:
		var high := smoothstep(0.0, 0.25, back) * 3.0
		_draw_character(hand, flat(iso(hole) + Vector2(-14.0 if hand == "grab_count" else -20.0, -16.0 + taken)), still, "rise", (roundf(high) + 0.5) / 12.0, Color.WHITE, plain, 40.0, 0.0, 0.0, 1.2, iso(crack))
	var rest := 22.0 * (smoothstep(0.27, 0.45, t - PULL_DOWN) - smoothstep(0.25, 0.33, back))  # the hat settles on the edge
	if taken < 74.0:
		_draw_undertaker(flat(iso(at) + Vector2(0, rest)), still, "grabbed", (frame + 0.5) / 24.0, Color.WHITE, taken)
	if t < PULL_DOWN:
		if not reaching:
			grab.call()
	else:
		var sinks := (t - PULL_DOWN) * FPS * 1.6
		closing.call("pull", sinks, 16, 60.0 * smoothstep(1.0, 4.5, sinks), iso(crack))


## Light, and dust that trickles in. `open`: how far the crack is open.
func _draw_depths(at: Vector2, open: float, t: float) -> void:
	if open <= 0.0:
		return
	var light := _depths()
	var wide := 225.0 * open
	draw_texture_rect(puff, Rect2(at + Vector2(-wide * 0.95, -34), Vector2(wide * 1.9, 74)), false, Color(light, 0.75 * open))
	for i in 7:  # shafts of it
		var x := (i - 3) / 3.0 * wide * 0.75
		var lean := (i - 3) * 13.0 + 5.0 * sin(world.time * 0.9 + i)
		var high := (95.0 + 40.0 * sin(i * 2.3 + world.time * 0.7)) * open
		var foot := at + Vector2(x, 6.0 - 10.0 * absf(i - 3) / 3.0)
		var glow := Color(light, (0.26 + 0.08 * sin(world.time * 2.0 + i * 1.7)) * open)
		var none := Color(light, 0)
		for half in [-1.0, 1.0]:  # bright along its middle, nothing at its edges
			draw_primitive([foot, foot + Vector2(half * 20.0, 0), foot + Vector2(lean + half * 34.0, -high), foot + Vector2(lean, -high)], [glow, none, none, none], [])
			draw_primitive([foot, foot + Vector2(half * 20.0, 0), foot + Vector2(0, 30)], [glow, none, none], [])
	for i in 34:  # crumbs over the edge
		var life := fmod(t * (0.9 + 0.05 * (i % 7)) + i * 0.373, 1.0)
		var along := fmod(i * 0.6180339, 1.0) * 2.0 - 1.0
		var side := -1.0 if i % 2 == 0 else 1.0
		var edge := at + Vector2(along * wide, side * 52.0 * (1.0 - along * along) * open)
		var fall := edge + Vector2(-along * 14.0 * life, -side * 26.0 * life + 30.0 * life * life)
		draw_circle(fall, (1.3 + i % 3) * (1.0 - 0.6 * life), Color(0.42, 0.3, 0.24, 1.0 - life))
	for jerk: float in JERKS:  # and a cloud of it with every jerk
		var old := (t - jerk) / 0.7
		if old >= 0.0 and old < 1.0:
			for i in 12:
				var spread := Vector2.from_angle(TAU * i / 12.0) * Vector2(wide * (0.85 + 0.35 * old), (46.0 + 26.0 * old) * open)
				var size := 34.0 + 46.0 * old
				draw_texture_rect(puff, Rect2(at + spread - Vector2(size, size * 0.8 + 24.0 * old) / 2.0, Vector2(size, size * 0.8)), false, Color(0.56, 0.45, 0.38, 0.5 * (1.0 - old)))


func _draw_player(player: Node2D) -> void:
	var seen: Dictionary = motion.get(player, {"facing": 90.0, "walked": 0.0, "moving": false})
	if player.mold_used > _molds:
		_saved = clock
	_molds = player.mold_used
	if world.pulled() > 0.0:
		_draw_pull(player)
		return
	var f := _farewell_time()
	if f >= 0.0 and player.shovel_cooldown <= player.shovel_time() - SHOVEL_SWING:  # he watches; when it gets warm he turns to us
		var there: Vector2 = world.remains.pos - _shown(player)
		if _stage.length() > 8.0 and f > STEPS_BACK and f < SINKS[0]:
			_draw_undertaker(_shown(player), {"facing": rad_to_deg(_stage.angle()), "walked": f, "moving": true}, "walk", -1.0, Color.WHITE)
			return
		_draw_undertaker(_shown(player), {"facing": rad_to_deg(there.angle()) if f < SUNBEAM + 0.45 else 45.0 - rad_to_deg(turn), "walked": 0.0, "moving": false}, "idle", -1.0, Color.WHITE)
		return
	if player.seed_left > 0.0:
		_draw_seed(player)
		return
	if world.held() and not player.lying:  # he looks at who comes in, and then at what it does
		var at: Vector2 = world.boss.position if world.rescue.stage == "burn" else world.rescue.pos
		var looks := {"facing": rad_to_deg((at - _shown(player)).angle()), "walked": 0.0, "moving": false}
		_draw_saved(player, looks, "idle", fmod(world.rescue.age / 1.2, 1.0), -_start_up())  # often it is this very blow that calls him in
		_draw_undertaker(_shown(player), looks, "idle", fmod(world.rescue.age / 1.2, 1.0), Color.WHITE, -_start_up())
		return
	var blade: float = effects.blade(player)
	var pose := "idle"
	var progress := -1.0  # 0..1 for one-off moves, -1 for loops
	if player.lying:
		pose = "lie"
		progress = clampf(player.still_time / 0.35, 0.0, 1.0)
	elif player.rise_left > 0.0:
		pose = "lie"
		progress = player.rise_left / player.RISE_TIME
	elif player.dash_left > 0.0:
		pose = "dash"
	elif blade >= 0.0:
		pose = "shovel"
		progress = blade
	elif player.grace_left > player.HIT_GRACE - 0.2:
		pose = "hurt"
	elif player.spraying or player.breathing:
		pose = "spray"
	elif player.scooping:
		pose = "scoop"
	elif seen.moving:
		pose = "walk"
	seen.facing = rad_to_deg(player.facing.angle())
	var tint := Color.WHITE
	if player.grace_left > 0.0:
		tint = Color(1.0, 0.55, 0.5)
	elif player.lying and player.looks_dead():
		tint = Color(0.72, 0.85, 0.72)
	_draw_saved(player, seen, pose, progress)
	_draw_leaks(player, seen, pose, progress, 0)
	_draw_undertaker(_shown(player), seen, pose, progress, tint)
	_draw_leaks(player, seen, pose, progress, 1)


## Overfull, Boiling Over steams from the jar and Slow Puncture leaks at the patch: three clouds one behind the other, from where
## they come out to where they are gone. `side` 0 draws those behind him, 1 those before him.
func _draw_leaks(player: Node2D, seen: Dictionary, pose: String, progress: float, side: int) -> void:
	if not player.bloated or not art.props.has("puffs"):
		return
	for id: String in STEAM:
		if id not in player.mutations or not art.characters.has("grow_" + id):
			continue
		var layer: Dictionary = art.characters["grow_" + id]
		var cell := _cell(layer, seen, pose, progress)
		if not _steam.has(id):
			_steam[id] = layer.puffs.map(func(line): return line.split_floats(","))
		var ways: PackedFloat64Array = _steam[id][cell.y]
		for k in STEAM[id].size():
			var i: int = (cell.x * STEAM[id].size() + k) * 5
			if int(ways[i + 4]) != side:
				continue
			var parts := range(3).map(func(j): return fmod((j + world.time * 0.9 + k * 0.4) / 3.0, 1.0))
			for j: int in [0, 1, 2]:
				var u: float = parts[j]
				var there := Vector2(lerpf(ways[i], ways[i + 2], 1.0 - pow(1.0 - u, 1.6)) + 4.0 * sin(u * 9.0), lerpf(ways[i + 1], ways[i + 3], pow(u, 1.25)))
				_draw_puff(j, iso(_shown(player)) + there * ART_SCALE, u, STEAM[id][k])


## One of three small clouds: `u` is how far it is between coming (0) and being gone (1).
func _draw_puff(which: int, at: Vector2, u: float, size: float) -> void:
	var cloud := Vector2(art.props.puffs.size[1], art.props.puffs.size[1])
	var box := cloud * ART_SCALE * size * (lerpf(0.15, 0.95, u / 0.5) if u < 0.5 else lerpf(0.95, 1.0, (u - 0.5) / 0.35) if u < 0.85 else lerpf(1.0, 0.1, (u - 0.85) / 0.15))
	draw_texture_rect_region(textures.puffs, Rect2(at - box / 2.0, box), Rect2(Vector2(cloud.x * which, 0.0), cloud), Color(1, 1, 1, 0.9))


## A hot puddle steams at four places, one after the other. The last half second it only dries.
func _draw_steam_over(puddle: Dictionary) -> void:
	for i in 4:
		var u := fmod(world.time * 0.7 + i * 0.27, 1.0)
		var foot := iso(puddle.pos + Vector2.from_angle(i * 1.7 + 0.4) * puddle.radius * (0.25 + 0.15 * i))
		_draw_puff(i % 3, foot + Vector2(3.0 * sin(u * 8.0 + i), -34.0 * u), u, 0.75 * minf(puddle.left * 2.0, 1.0))


## Stubborn Mold has caught a killing blow: a light runs round him once. It is his own picture behind him, a little aside: only
## its ink looks out, and that times these colours is pale green, or grey the last time.
func _draw_saved(player: Node2D, seen: Dictionary, pose: String, progress: float, sunk := 0.0) -> void:
	var part: float = (clock - _saved) / SAVED_TIME
	if part >= 1.0:
		return
	var color := Color(4.6, 5.2, 4.6) if player.mold_used >= player.tier("mold") else Color(3.6, 7.4, 1.9)
	for i in 12:
		if part * 1.7 > i / 12.0:
			draw_set_transform(Vector2.from_angle(PI / 2.0 + TAU * i / 12.0) * 4.5)  # from his feet, clockwise
			_draw_undertaker(_shown(player), seen, pose, progress, Color(color, 1.0 - smoothstep(0.75, 1.0, part)), sunk)
	draw_set_transform(Vector2.ZERO)


## Him and what he wears, all with the same frame. In a pose his clothes have not learned yet he wears his own.
func _draw_undertaker(at: Vector2, seen: Dictionary, pose: String, progress: float, tint: Color, sunk := 0.0) -> void:
	var worn := outfit
	if art.characters.has("undertaker") and art.characters.undertaker.anims.has(pose) and not outfit.all(func(id): return art.characters[id].anims.has(pose)):
		worn = Outfit.USUAL
	var sheet: Dictionary = art.characters.get(worn[0], {})
	var cell := _cell(sheet, seen, pose, progress) if sheet.has("anims") and sheet.anims.has(pose) else Vector2i.ZERO
	for id: String in Outfit.in_order(worn, art.characters, cell.x, cell.y):
		if id == "wear_rake" and world.player.lying and world.player.trap.get("sprung", INF) < TRAP_JUMPS:
			continue  # it is just hitting somebody
		if id == worn[0] or not _sheet(id).is_empty():  # one stand-in will do
			_draw_character(id, at, seen, pose, progress, tint, Color("7a4568"), 52.0, 0.0, sunk)
	for id: String in _grown(world.player.mutations):
		if art.characters[id].anims.has(pose) and not _sheet(id).is_empty():
			_draw_character(id, at, seen, pose, progress, tint, Color.WHITE, 0.0, 0.0, sunk)


## What has grown on him: layers with the same frames as he, from the back to the front. The worm looks out of his own top
## hat; under any other hat it has moved to his pocket.
func _grown(mutations: Array) -> Array:
	var layers := []
	for id: String in GROWN:
		if id in mutations:
			var layer := "grow_worm_pocket" if id == "worm" and "wear_hat" not in outfit and outfit != Outfit.USUAL else "grow_" + id
			if id == "snapdragons":  # each head by itself: the second one comes with the second step
				layers.append_array(["grow_snapdragons_1", "grow_snapdragons_2"].slice(0, clampi(world.player.tier(id), 1, 2)))
			elif art.characters.has(layer):
				layers.append(layer)
			if id == "hedgehog":  # and as many long quills as he has
				var quills: Variant = world.player.get("quills")
				for k in 8 if quills == null else mini(quills, 8):
					layers.append("grow_quill_%d" % (k + 1))
	return layers


## The cards are on the table and the world waits: loads what may grow next, so that growing it does not make the game stutter.
func sprout_ahead(choices: Array) -> void:
	for id: String in _grown(choices):
		if not sheets.has(id) and not Model.has(id):
			for file in _files(art.characters[id]):
				if _page(file) not in _sprouting:  # a new grave may have closed the cards before
					ResourceLoader.load_threaded_request(_page(file))
					_sprouting.append(_page(file))


## One is picked: it is taken, the rest may go.
func sprouted() -> void:
	var taken := _sprouting.map(func(file): return ResourceLoader.load_threaded_get(file))
	for id: String in _grown(world.player.mutations):
		_sheet(id)
	taken.clear()
	_sprouting.clear()


## Gerald on his stool. He looks at you once you are near, and otherwise out of the picture.
func _draw_gerald(gerald: RefCounted) -> void:
	var to_player: Vector2 = _shown(world.player) - gerald.pos
	var seen := {"facing": rad_to_deg(to_player.angle()) if to_player.length() < 220.0 else 45.0 - rad_to_deg(turn), "walked": 0.0, "moving": false}
	var pose: String = gerald.mode
	var progress := -1.0
	var tint := Color.WHITE
	match gerald.mode:
		"idle":
			if gerald.eyed >= 0.0 and gerald.eyed < gerald.LOOK_TIME:  # that is his bowler
				pose = "offended"
				progress = 0.0
			elif gerald.glances():
				seen.facing = rad_to_deg((world.level.portrait.pos - gerald.pos).angle())
			elif gerald.eyed >= 0.0 and to_player.length() < 220.0:  # and he will not look again
				seen.facing += 125.0
			if fmod(gerald.clock, 7.0) > 5.6 and pose == "idle" and not gerald.glances():
				pose = "sip"
				progress = (fmod(gerald.clock, 7.0) - 5.6) / 1.4
		"lie": progress = minf(gerald.clock / 0.4, 1.0)
		"offended": progress = gerald.clock / gerald.OFFENDED_TIME
		"leave":
			progress = gerald.clock / gerald.LEAVE_TIME
			tint.a = clampf((1.0 - progress) * 4.0, 0.0, 1.0)
	if art.characters.has("gerald"):
		_draw_character("gerald", gerald.pos, seen, pose, progress, tint, Color("a07a9a"), 40.0)
		if gerald.humming:
			_draw_humming(iso(gerald.pos))
		return
	_draw_character("turnip", gerald.pos, seen, "hurt" if gerald.mode == "lie" else "idle", -1.0, tint, Color("a07a9a"), 40.0)
	var hat := iso(gerald.pos) + Vector2(0, -44.0 - (30.0 * sin(PI * progress) if gerald.mode == "offended" else 0.0))
	draw_circle(hat, 12.0, Color(Color("1c1518"), tint.a))
	draw_rect(Rect2(hat + Vector2(-19, 1), Vector2(38, 5)), Color(Color("1c1518"), tint.a))


## How far above the ground he is, startled: when somebody walks in, and when it begins to burn.
func _start_up() -> float:
	var since: float = world.rescue.age if world.rescue.stage == "walk" else world.rescue.clock if world.rescue.stage == "burn" else 9.0
	return 22.0 * sin(PI * since / 0.35) if since < 0.35 else 0.0


## Where the beams of his cross meet once he holds it out, from his feet, for each of the 8 ways he may face.
const CROSS := [Vector2(1, -56), Vector2(-73, -71), Vector2(-105, -108), Vector2(-75, -145), Vector2(-1, -161), Vector2(73, -146), Vector2(105, -109), Vector2(75, -72)]
const CROSS_SEEN := 0.4  # so much of his movement goes before the cross shows


## Gerald in the last fight: he walks in, lifts his hat, and has something under it.
func _draw_rescue(rescue: RefCounted) -> void:
	var part: float = rescue.clock / rescue.TIMES.get(rescue.stage, 1.0)
	var seen := {"facing": rad_to_deg(rescue.facing.angle()), "walked": rescue.age, "moving": true}
	var tint := Color(1, 1, 1, rescue.there())
	if not rescue.holds() or rescue.stage == "walk":
		_draw_character("gerald", rescue.pos, seen, "walk", -1.0, tint, Color("a07a9a"), 40.0)
		return
	var out: float = {"hat": CROSS_SEEN * part, "cross": lerpf(CROSS_SEEN, 1.0, minf(part * 1.8, 1.0)), "after": 1.0 - part}.get(rescue.stage, 1.0)
	# its light lies behind him, or nobody would see what he holds
	var glow := (1.0 if rescue.stage == "burn" else 0.35) * smoothstep(0.75, 1.0, out) * (1.0 + 0.08 * sin(rescue.age * 17.0))
	for ring: Array in [[330.0, 0.5], [170.0, 0.9]]:
		var wide: float = ring[0] * glow
		draw_texture_rect(puff, Rect2(_cross_of(rescue) - Vector2(wide, wide) / 2.0, Vector2(wide, wide)), false, Color(1.0, 0.9, 0.55, minf(ring[1] * glow, 1.0)))
	_draw_character("gerald", rescue.pos, seen, "lift", out, tint, Color("a07a9a"), 40.0)


func _cross_of(rescue: RefCounted) -> Vector2:
	return iso(rescue.pos) + CROSS[posmod(roundi(rad_to_deg(rescue.facing.angle() + turn) / 45.0), 8)] * ART_SCALE


## In front of everybody: its light on the Count, and what that does to him.
func _draw_burn(rescue: RefCounted) -> void:
	var count: Node2D = world.boss
	var from := _cross_of(rescue)
	var at := iso(_shown(count)) + Vector2(0, -105.0 * count.size())
	var part: float = clampf(rescue.clock / rescue.TIMES.burn, 0.0, 1.0) if rescue.stage == "burn" else 1.0
	var glow := minf(part * 8.0, 1.0) * (1.0 - smoothstep(0.75, 1.0, part))
	if glow > 0.0:
		var across := from.direction_to(at).orthogonal()
		for i in 5:  # rays that waver, each on its own
			var wide: float = (13.0 + 7.0 * sin(rescue.age * (9.0 + i) + i * 2.0)) * count.size()
			var end: Vector2 = at + across * (i - 2) * 38.0 * count.size()
			var light := Color(1.0, 0.86, 0.45, 0.5 * glow)
			draw_polygon(PackedVector2Array([from, end + across * wide, end - across * wide]), PackedColorArray([light, Color(light, 0.0), Color(light, 0.0)]))
	for i in 16:  # he smokes where it meets him, and long after that
		var life := fposmod(rescue.age * 0.9 + i * 0.618, 1.0)
		var size: float = (30.0 + 62.0 * life) * count.size()
		var spot: Vector2 = at + Vector2((fposmod(i * 0.37, 1.0) - 0.5) * 150.0 + 14.0 * sin(rescue.age * 2.0 + i), 80.0 - 190.0 * life) * count.size()
		var fire := i % 2 == 0 and life < 0.55 and glow > 0.0
		var tint := Color(1.0, 0.55 - 0.35 * life, 0.12, 0.85 * glow * (1.0 - life / 0.55)) if fire else Color(0.42, 0.36, 0.42, 0.5 * sin(life * PI) * minf(part * 5.0, 1.0) * (1.0 if rescue.stage == "burn" else 1.0 - rescue.clock / rescue.TIMES.after))
		size *= 0.6 if fire else 1.0
		draw_texture_rect(puff, Rect2(spot - Vector2(size, size * 1.3) / 2.0, Vector2(size, size * 1.3)), false, tint)


## Small notes, for whoever plays without sound.
func _draw_humming(foot: Vector2) -> void:
	for i in 2:
		var up := fmod(world.time * 0.4 + i * 0.5, 1.0)
		var at := foot + Vector2(34.0 + 9.0 * sin(up * 6.0 + i * 2.0), -84.0 - 34.0 * up)
		var ink := Color(Ink.BONE, 0.8 * sin(PI * up))
		draw_set_transform(at, -0.35, Vector2(1.0, 0.75))
		draw_circle(Vector2.ZERO, 4.5, ink)
		draw_set_transform(Vector2.ZERO)
		draw_line(at + Vector2(4, -1), at + Vector2(4, -15), ink, 2.0, true)
		draw_line(at + Vector2(4, -15), at + Vector2(10, -11), ink, 2.5, true)


## A picture of the paper screens, much smaller than it was painted: made smaller once, or it would flicker.
func _draw_small(id: String, at: Vector2, size: float, more := 1.0) -> void:
	var wide := Ink.picture(id).get_size() / 2.0 * size
	if not _shrunk.has(id):
		var image := Ink.picture(id).get_image()
		image.resize(roundi(wide.x * more * 1.5), roundi(wide.y * more * 1.5), Image.INTERPOLATE_LANCZOS)
		_shrunk[id] = ImageTexture.create_from_image(image)
	draw_texture_rect(_shrunk[id], Rect2(at, wide), false)


## The Duke's heap on its way to you, as when he digs himself.
func _draw_mole(mole: Dictionary) -> void:
	_draw_prop("mulch_bloom", _dug_at(mole) + Vector2(sin(world.time * 30.0) * 4.0, 0), Color(0.8, 0.65, 0.5), 1.7)


## What the last run left beside the shaft.
func _draw_left_over(thing: Dictionary) -> void:
	var foot := iso(thing.pos)
	if thing.what == "count_hat":
		_draw_sprite("heap_count_hat", foot, Color.WHITE, 0.36)
	elif thing.what == "trophy":
		_draw_character(thing.kind, thing.pos, {"facing": 45.0 - rad_to_deg(turn), "walked": 0.0, "moving": false}, "idle", -1.0, Color.WHITE, Content.FAMILY_COLORS[Content.ENEMIES[thing.kind].family], 40.0)
		var beside := foot + Vector2(62, 14)
		_draw_sprite("pedestal", beside, Color.WHITE, 0.6)
		_draw_small("x_hat", beside + Vector2(-23, -61), 0.3)
	else:
		draw_set_transform(foot, 0.05 * sin(world.time * 1.3 + thing.pos.x), Vector2.ONE * 0.55)
		_draw_small(thing.what, Vector2(-45, -108), 1.0, 0.55)
		draw_set_transform(Vector2.ZERO)


func _draw_seed(player: Node2D) -> void:
	var at := iso(_shown(player)) + Vector2(sin(world.time * 3.0) * 5.0, -34.0 + sin(world.time * 5.0) * 4.0)
	draw_line(at, at + Vector2(0, 22), Color("d8c89a"), 2.0)
	draw_circle(at + Vector2(0, 24), 3.5, Color("7a5a30"))
	for i in 11:
		var tip := at + Vector2.UP.rotated((i - 5) * 0.28) * 20.0
		draw_line(at, tip, Color(1.0, 0.95, 0.75, 0.8), 1.5)
		draw_circle(tip, 2.5, Color("ffe680"))


func _draw_enemy(enemy: Node2D) -> void:
	var seen: Dictionary = motion.get(enemy, {"facing": 90.0, "walked": 0.0, "moving": false})
	var id: String = enemy.kind
	if id == "duke" and enemy.broken:
		id = "duke_foot"
	var pose := "idle"
	var progress := -1.0
	if enemy.act_left > 0.0:
		pose = enemy.act
		progress = 1.0 - enemy.act_left / enemy.ACT_TIME
	elif enemy.dazed:
		pose = "dazed"
	elif enemy.windup_left > 0.0:
		pose = "windup"
		progress = 1.0 - enemy.windup_left / enemy.stats.windup
	elif enemy.rush_left > 0.0:
		pose = "attack"
		progress = -1.0 if enemy.stats.attack == "charge" else 1.0 - enemy.rush_left / enemy.stats.rush_time
	elif enemy.push.length() > 60.0:
		pose = "hurt"
	elif seen.moving:
		pose = "walk"
	if enemy.thrown:  # through the air, head over heels
		pose = "hurt"
		progress = 0.5
	elif enemy.sleep_left > 0.0:  # frame 12 of standing about is where they all blink: that, for as long as it takes
		pose = "idle"
		progress = 0.7
	if enemy.kind == "morell" and enemy.mode == "honours":
		pose = "salute"
	if enemy.flat:  # a heap again, as before it got up
		pose = "rise"
		progress = 0.0
	if enemy.windup_left > 0.0 or enemy.rush_left > 0.0:
		seen.facing = rad_to_deg(enemy.rush_direction.angle())
	if enemy.kind == "widow" and enemy.buried:  # high in the air
		_draw_character(id, _shown(enemy), seen, "attack", -1.0, Color.WHITE, Color("3a2230"), 80.0, 190.0 * sin(PI * clampf((enemy.clock + _late()) / enemy.LEAP_TIME, 0.0, 1.0)))
		return
	if enemy.kind == "count":
		if enemy.buried:
			_draw_diving_hat(enemy)
			return
		if enemy.mode == "enter":
			pose = "bow"
			progress = 1.0 - enemy.clock / enemy.ENTER_TIME
		elif enemy.mode in ["belch", "inhale", "toast"]:
			pose = enemy.mode
			progress = -1.0
	if enemy.kind == "count" and world.held():
		seen.facing = rad_to_deg((world.rescue.pos - enemy.position).angle())
		pose = {"burn": "burn", "after": "dazed"}.get(world.rescue.stage, "idle")
		progress = clampf(world.rescue.clock / world.rescue.TIMES.burn, 0.0, 1.0) if pose == "burn" else fmod(world.rescue.age / 1.2, 1.0)
	if enemy.kind in ["pallbearer", "butler"]:
		seen.facing = rad_to_deg(enemy.guard.angle())
	if enemy.kind == "duke" and enemy.mode == "hush":
		return
	if (enemy.kind == "duke" and enemy.buried) or enemy.under:
		_draw_prop("mulch_bloom", _shown(enemy) + Vector2(sin(world.time * 30.0) * 4.0, 0), Color(0.8, 0.65, 0.5), 2.4 if enemy == world.boss else 1.3)
		return
	var tint := Color.WHITE
	if enemy.kind == "count" and world.held() and world.rescue.stage == "burn":
		tint = Color(1.9, 1.25, 0.8).lerp(Color(1.12, 1.0, 0.92), minf(world.rescue.clock / 0.45, 1.0))  # it flares up, and then one sees what it did
	elif enemy.flash_left > 0.0 and effects.is_flashing(enemy):
		tint = Color(1.8, 1.6, 1.5) if enemy.kind != "count" else Color(1.3, 1.22, 1.18)  # so much of him, hit so often
	if enemy.burn_left > 0.0:
		tint *= Color(1.6, 0.88, 0.48).lerp(Color(1.15, 0.6, 0.35), 0.5 + 0.5 * sin(world.time * 23.0))
	elif enemy.slow_left > 0.0 and enemy.soaked > 0.0:  # wet with tea; poisoned as well, it is between the two
		tint *= (Color(0.68, 0.94, 1.2) if enemy.poison_left <= 0.0 else Color(0.66, 1.0, 0.9)) if enemy.kind != "count" else Color(0.88, 0.97, 1.06)
	elif enemy.slow_left > 0.0 or enemy.poison_left > 0.0:
		tint *= Color(0.7, 1.0, 0.6) if enemy.kind != "count" else Color(0.92, 1.0, 0.86)  # he is poisoned most of the time, and has colours of his own
	if enemy.kind == "count":  # so large that he would hide you: he thins out while you are behind him
		var behind: Vector2 = (iso(_shown(enemy)) - iso(_shown(world.player))) / enemy.size()
		tint.a = 1.0 - 0.5 * smoothstep(105.0, 65.0, absf(behind.x)) * smoothstep(4.0, 26.0, behind.y) * smoothstep(290.0, 230.0, behind.y)
	var lift := 22.0 if enemy.kind == "wasp" and not art.characters.has("wasp") else 0.0
	var at := _shown(enemy)
	if enemy.thrown:
		lift = 30.0
		seen.facing = world.time * 900.0
	if enemy.kind == "tailcoat" and not enemy.dazed:  # nobody in it: it hangs in the air and swings, which no coat rack does
		var swing: float = world.time * 2.6 + enemy.get_instance_id() % 7
		lift = 9.0 + 5.0 * sin(swing * 2.0)
		at += flat(Vector2(7.0 * sin(swing), 0))
	for i in enemy.quills:  # stuck in it: its body hides how deep
		var out := Vector2.from_angle(-PI / 2.0 + (i - (enemy.quills - 1) / 2.0) * 0.42)
		_draw_spike(iso(at) + (out * 1.5 + Vector2.UP) * enemy.stats.radius * enemy.grown, out, 1.0)
	if _is_round(enemy):
		_draw_round_turnip(enemy, at, seen, tint)
	else:
		if effects.blows.has(enemy):
			stretch = effects.squash(enemy)
		_draw_character(id, at, seen, pose, progress, tint, Content.FAMILY_COLORS[enemy.stats.family], enemy.stats.radius * 2.2, lift, 0.0, enemy.size() * _breath(enemy) if enemy.kind == "count" else enemy.grown)
		stretch = Vector2.ONE
	if enemy.seal:
		_draw_carried_seal(enemy)
	if enemy.sleep_left > 0.0:
		_draw_snoring(iso(_shown(enemy)) - Vector2(0, enemy.stats.radius * 2.6))
	if enemy.dazed:
		var high: float = 192.0 if enemy.kind == "widow" else enemy.stats.radius * 2.6  # she stands taller than she is wide
		var head := iso(_shown(enemy)) - Vector2(0, high)
		for i in 3:
			draw_circle(head + Vector2.from_angle(world.time * 5.0 + TAU * i / 3.0) * Vector2(26, 9), 4.0, Color("ffe08a"))


## A turnip that lives in the first evening, or has run into it.
func _is_round(enemy: Node2D) -> bool:
	return enemy.kind == "turnip" and enemy.title == "" and (world.level.evening.has_point(Level.tile_of(enemy.position)) \
			or enemy.home_place >= 0 and world.level.places[enemy.home_place].type == "evening")


## What a turnip was at 19:56: a circle with two eyes and a knife, its health below and a mark above once it has seen you.
## The numbers are measured on the pictures in making_of/.
func _draw_round_turnip(enemy: Node2D, at: Vector2, seen: Dictionary, tint: Color) -> void:
	var ahead := laid.basis_xform(Vector2.from_angle(deg_to_rad(seen.facing))).normalized()
	draw_set_transform(iso(at) - Vector2(0, 19) * enemy.grown, 0.0, Vector2.ONE * enemy.grown)
	for lean: float in [-0.42, 0.0, 0.42]:
		draw_line(Vector2(0, -14), Vector2(0, -14) + Vector2.UP.rotated(lean) * 17.0, Color("6fae35") * tint, 6.0)
	draw_circle(Vector2.ZERO, 17.0, Color("8a5fa8") * tint)
	for side: float in [-6.0, 6.0]:
		var eye := Vector2(side, -3.5) + ahead * 3.0
		draw_circle(eye, 4.7, Color("fff3d6"))
		draw_circle(eye + ahead * 1.6, 2.1, Color("120b0c"))
	draw_line(Vector2(0, 3), Vector2(0, 3) + ahead * 28.0, Color("c4c2c4"), 4.0)
	draw_rect(Rect2(-17, 26, 34, 4), Color("251914"))
	draw_rect(Rect2(-17, 26, 34.0 * clampf(enemy.hp / enemy.stats.hp, 0.0, 1.0), 4), Color("d0523a"))
	if enemy.alert:
		draw_rect(Rect2(-2, -62, 4, 15), Color("e8604f"))
		draw_rect(Rect2(-2, -45, 4, 4), Color("e8604f"))
	draw_set_transform_matrix(Transform2D.IDENTITY)


## The wax seal a mini-boss carries, over its head, and its snoring while it sleeps.
func _draw_carried_seal(enemy: Node2D) -> void:
	var high: float = art.characters[enemy.kind].anchor[1] * ART_SCALE * enemy.grown * 0.9 if art.characters.has(enemy.kind) else enemy.stats.radius * 3.0
	var head := iso(_shown(enemy)) - Vector2(0, high + 22.0 - 3.0 * sin(world.time * 2.4))
	draw_circle(head, 21.0, Color(0.08, 0.05, 0.08, 0.55))
	Ink.draw(self, "wax", head - Vector2(13, 13), 1.0)
	if "asleep" in enemy and enemy.asleep:
		_draw_snoring(head)


func _draw_snoring(head: Vector2) -> void:
	for i in 3:
		var rise := fmod(world.time * 0.45 + i / 3.0, 1.0)
		draw_string(Ink.plain, head + Vector2(26.0 + 16.0 * rise, 12.0 - 34.0 * rise), "z", HORIZONTAL_ALIGNMENT_LEFT, -1, 18 + int(12.0 * rise), Color(0.95, 0.92, 0.82, sin(PI * rise)))


## The frame of a sheet that fits what somebody is doing: its column, and the row for the way he faces.
func _cell(sheet: Dictionary, seen: Dictionary, pose: String, progress: float) -> Vector2i:
	var anim: Dictionary = sheet.anims[pose]
	var count: int = anim.count
	var beat: float = (seen.walked if pose == "walk" else world.time) + seen.get("phase", 0.0)
	var frame: int = int(beat * anim.get("fps", 8.0)) % count if progress < 0.0 else mini(int(progress * count), count - 1)
	return Vector2i(int(anim.start) + frame, posmod(roundi((seen.facing + rad_to_deg(turn)) / 45.0), 8))


## One frame from a character sheet: rows are the 8 directions, columns the frames.
func _draw_character(id: String, at: Vector2, seen: Dictionary, pose: String, progress: float, tint: Color, plain: Color, height: float, lift := 0.0, sunk := 0.0, size_share := 1.0, mouth := Vector2.INF) -> void:
	var on_screen := iso(at) - Vector2(0, lift - sunk)
	if _sheet(id).is_empty():
		if not _draw_heap_body(id, on_screen, plain * tint, height, pose):
			_draw_plain(on_screen, plain * tint, height)
		return
	var sheet: Dictionary = art.characters[id]
	if not sheet.anims.has(pose):
		pose = "fly" if sheet.anims.has("fly") else "walk" if pose == "attack" and sheet.anims.has("walk") else "idle"
		progress = -1.0
	var cell := _cell(sheet, seen, pose, progress)
	var page := 0
	var size := Vector2(sheet.frame[0], sheet.frame[1])
	var source := Rect2(Vector2(cell) * size, size)
	var offset := -Vector2(sheet.anchor[0], sheet.anchor[1])
	if sheet.has("rects"):  # packed: each frame cut out where something is drawn
		var cut: Array = sheet.rects[cell.y * int(sheet.columns) + cell.x]
		page = int(cut[0])
		source = Rect2(cut[1], cut[2], cut[3], cut[4])
		offset += Vector2(cut[5], cut[6])
	var spring := _spring(seen, pose, 0.33 if sheet.has("rects") else 1.0) * ART_SCALE * size_share / float(sheet.get("sharp", 1.0)) * stretch  # around the feet; packed frames are drawn with some already
	var box := Rect2(on_screen + offset * spring, source.size * spring)
	if sunk > 0.0:  # what is below the floor is not drawn
		var kept := clampf((on_screen.y - sunk + 8.0 - box.position.y) / box.size.y, 0.0, 1.0)
		box.size.y *= kept
		source.size.y *= kept
	if mouth == Vector2.INF:
		draw_texture_rect_region(_sheet(id)[page], box, source, tint)
	else:
		_draw_out_of(mouth, _sheet(id)[page], box, source, tint)


## Out of the crack whose middle is `mouth`: the picture ends along its nearer edge and fades into the light there.
func _draw_out_of(mouth: Vector2, texture: Texture2D, box: Rect2, source: Rect2, tint: Color) -> void:
	const WIDE := 10.0
	var points := PackedVector2Array()
	var colors := PackedColorArray()
	var places := PackedVector2Array()
	var corners := PackedInt32Array()
	var columns := ceili(box.size.x / WIDE)
	for i in columns + 1:
		var x := minf(box.position.x + i * WIDE, box.end.x)
		var edge := minf(mouth.y + 2.0 + 32.0 * clampf((225.0 - absf(x - mouth.x)) / 80.0, 0.0, 1.0), box.end.y)
		for part: Array in [[box.position.y, 1.0], [edge - 26.0, 1.0], [edge, 0.0]]:
			var y := maxf(part[0], box.position.y)
			points.append(Vector2(x, y))
			places.append((source.position + (Vector2(x, y) - box.position) / box.size * source.size) / texture.get_size())
			colors.append(Color(tint, tint.a * part[1]))
		if i < columns:
			for row: int in [i * 3, i * 3 + 1]:
				corners.append_array([row, row + 1, row + 3, row + 1, row + 4, row + 3])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), corners, points, colors, places, PackedInt32Array(), PackedFloat32Array(), texture.get_rid())


## A body that changes its pose squashes and springs back, so that the change does not pop.
func _spring(seen: Dictionary, pose: String, share: float) -> Vector2:
	if not seen.has("pose"):
		return Vector2.ONE
	if seen.pose != pose:
		seen.changed = clock if seen.pose != "" else -1.0
		seen.depth = 0.03 if pose in ["idle", "walk"] else 0.08
		seen.pose = pose
	var way: float = (clock - seen.changed) / POSE_TIME
	if seen.changed < 0.0 or way >= 1.0:
		return Vector2.ONE
	var squash: float = seen.depth * share * sin(way * PI)
	return Vector2(1.0 + squash, 1.0 - squash)


## Stand-in for a character that has no sprites yet.
func _draw_plain(at: Vector2, color: Color, height: float) -> void:
	draw_rect(Rect2(at + Vector2(-height * 0.22, -height * 0.75), Vector2(height * 0.44, height * 0.75)), color)
	draw_circle(at + Vector2(0, -height * 0.85), height * 0.26, color.lightened(0.2))


func _draw_prop(id: String, at: Vector2, tint := Color.WHITE, size := 1.0, lift := 0.0, canvas: Node2D = self) -> void:
	var on_screen := iso(at) - Vector2(0, lift)
	if art.props.has(id):
		_draw_sprite(id, on_screen, tint, size, canvas)
	elif id.begins_with("floor"):
		_draw_block(on_screen, 0.0, Color("5a4434") * tint, canvas)
	elif id.begins_with("wall_low"):
		_draw_block(on_screen, TALL * 0.3, Color("3a2a20"))
	elif id.begins_with("tree") or id.begins_with("rock") or id == "stone":
		var tall := 90.0 if id.begins_with("tree") and "grave" not in id else 48.0
		var body: Color = {"tree_fungal": Color("7fa39a"), "tree_garden": Color("c77a3a"), "tree_roots": Color("8a7050"), "tree_grave": Color("8d918a")}.get(id.rstrip("01"), Color("6b4a34"))
		canvas.draw_rect(Rect2(on_screen + Vector2(-7, -tall), Vector2(14, tall)), body * tint)
		if id.begins_with("tree") and "grave" not in id:
			canvas.draw_circle(on_screen + Vector2(0, -tall), 26.0, body.lightened(0.1) * tint)
	elif _draw_heap_prop(id, on_screen, tint):
		pass
	elif id in ["horn", "gun", "target", "flagpole"]:
		var height: float = {"horn": 62.0, "gun": 40.0, "target": 66.0, "flagpole": 128.0}[id]
		var wide: float = {"horn": 18.0, "gun": 34.0, "target": 26.0, "flagpole": 6.0}[id]
		canvas.draw_rect(Rect2(on_screen + Vector2(-wide / 2.0, -height), Vector2(wide, height)), Color({"horn": "c9a24a", "gun": "55504e", "target": "7d868c", "flagpole": "8a7050"}[id]) * tint)
		if id != "flagpole":
			canvas.draw_circle(on_screen + Vector2(0, -height), wide * 0.6, Color("3a3030") * tint)
	elif id.begins_with("fence"):
		_draw_block(on_screen, TALL * 0.45, Color(0.5, 0.5, 0.52, 0.5))
	elif id.begins_with("wall") or id in ["thorns", "gate"]:
		_draw_block(on_screen, TALL, Color("46342a") * tint if id != "thorns" else Color("7a3b52"))
	else:
		var color := Color("c8764a")
		for family in Content.FAMILY_COLORS:
			if id.ends_with(family):
				color = Content.FAMILY_COLORS[family]
		draw_circle(on_screen + Vector2(0, -7), 12.0 * size, color * tint)


func _draw_sprite(id: String, on_screen: Vector2, tint := Color.WHITE, size := 1.0, canvas: Node2D = self) -> void:
	var cut = _cuts.get(id)
	if cut == null:
		if not art.props.has(id):
			return
		var prop: Dictionary = art.props[id]
		cut = Rect2(-Vector2(prop.anchor[0], prop.anchor[1]) * ART_SCALE, Vector2(prop.size[0], prop.size[1]) * ART_SCALE)
		_cuts[id] = cut
	canvas.draw_texture_rect(textures[id], Rect2(on_screen + cut.position * size, cut.size * size), false, tint)


## Stand-in for a tile that has no sprite yet.
func _draw_block(at: Vector2, height: float, color: Color, canvas: Node2D = self) -> void:
	var up := at - Vector2(0, height)
	if height > 0.0:
		draw_colored_polygon(PackedVector2Array([up + Vector2(-48, 0), up + Vector2(0, 24), at + Vector2(0, 24), at + Vector2(-48, 0)]), color.darkened(0.15))
		draw_colored_polygon(PackedVector2Array([up + Vector2(48, 0), up + Vector2(0, 24), at + Vector2(0, 24), at + Vector2(48, 0)]), color.darkened(0.35))
	canvas.draw_colored_polygon(PackedVector2Array([up + Vector2(-48, 0), up + Vector2(0, -24), up + Vector2(48, 0), up + Vector2(0, 24)]), color)
