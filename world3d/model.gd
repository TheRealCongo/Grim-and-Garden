extends RefCounted
## One body or thing out of models/, as art_source/models/export.py wrote it: a mesh, its paint, and for whoever moves a picture in
## which every row is one frame and every three pixels are one bone.

const Beside := preload("res://beside.gd")
const FOLDER := "res://models/"
const ZSTD := 0xFD2FB528  # how such bytes begin: addons/packed_sheets packs the models again for the exported game

static var _known := {}  # name -> Model
static var _coming := {}  # name -> [the task that reads it, the Model as soon as that is done]
static var _none := {}  # whoever has none: to ask the disk takes a tenth of a millisecond, and everybody is asked for in every frame
static var _bodies := {}  # switches -> Shader

var id := ""
var anims := {}
var columns := 1
var sides := 1  # how often the moves are in there: whoever turns the head towards us has them once for every side
var tall := 1.0
var blob := 0.3  # how wide the shadow under it is
var blobs := []  # or for every frame: how far before him, and how wide
var flows := []  # for whoever is made of slime: how far it has crept down him in every frame
var hands := {}  # move -> for every frame where a sleeve ends and which way it opens, if the game hangs something there
var meshes := {}  # what for -> ArrayMesh: "faces" for the body and "ink" for its line, "cast" for the light, "air" for what one can see through, if there is any
var paint: Texture2D
var moves: ImageTexture
var _spans := PackedByteArray()  # for every frame and 16 ways to look at it: left, right, up, down for us, and the same for the light
var _span := 1.0  # what 255 means in there


static func has(name: String) -> bool:
	if _known.has(name):
		return true
	if not _none.has(name):
		_none[name] = not FileAccess.file_exists(FOLDER + name + ".mdl")
	return not _none[name]


static func of(name: String) -> RefCounted:
	if _coming.has(name):
		_take(name)
	if not _known.has(name):
		_known[name] = load("res://world3d/model.gd").new(name)
	return _known[name]


## Reads whoever will be seen soon beside the game. It takes up to a tenth of a second for each of them, and would be a jerk when they appear.
static func fetch(names: Array) -> void:
	for name: String in _coming.keys():
		if _is_here(name):
			_take(name)
	for name: String in names:
		if _known.has(name) or _coming.has(name) or not has(name):
			continue
		var one := [0, null]
		var kind: GDScript = load("res://world3d/model.gd")
		_coming[name] = one
		Beside.read(FOLDER + name + ".png")
		one[0] = Beside.begin(func(): one[1] = kind.new(name, true))


static func is_fetched() -> bool:
	return _coming.keys().all(_is_here)


static func _is_here(name: String) -> bool:
	return Beside.is_done(_coming[name][0]) and Beside.is_read(FOLDER + name + ".png")


static func _take(name: String) -> void:
	Beside.wait(_coming[name][0])
	_known[name] = _coming[name][1]
	_known[name].paint = Beside.take(FOLDER + name + ".png")
	_coming.erase(name)


## Lets go of whoever does not turn up any more.
static func keep(names: Array) -> void:
	for name in _known.keys():
		if name not in names:
			_known.erase(name)


## `beside`: this is a job of its own, and must not load() its paint: see beside.gd.
func _init(name: String, beside := false) -> void:
	id = name
	var file := FileAccess.open(FOLDER + name + ".mdl", FileAccess.READ)
	file.seek(4)
	var long := file.get_32()
	var packed := file.get_32()
	var plain := file.get_32()
	var head: Dictionary = JSON.parse_string(file.get_buffer(long).get_string_from_utf8())
	var bytes := file.get_buffer(packed)
	bytes = bytes.decompress(plain, FileAccess.COMPRESSION_ZSTD if bytes.decode_u32(0) == ZSTD else FileAccess.COMPRESSION_DEFLATE)
	var part := {}
	for entry: Array in head.arrays:
		part[entry[0]] = bytes.slice(int(entry[1]), int(entry[1] + entry[2]))
	anims = head.anims
	columns = int(head.columns)
	sides = int(head.get("sides", 1))
	tall = head.tall
	blob = head.blob
	blobs = head.get("blobs", [])
	flows = head.get("flows", [])
	hands = head.get("hands", {})
	_spans = part.spans
	_span = head.span
	var many := int(head.corners)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _wide(part.position, many, Image.FORMAT_RGBH, Image.FORMAT_RGBF).to_vector3_array()
	arrays[Mesh.ARRAY_TEX_UV] = _wide(part.uv, many, Image.FORMAT_RGH, Image.FORMAT_RGF).to_vector2_array()
	arrays[Mesh.ARRAY_TEX_UV2] = _wide(part.pen, many, Image.FORMAT_RGH, Image.FORMAT_RGF).to_vector2_array()
	arrays[Mesh.ARRAY_CUSTOM0] = part.normal
	arrays[Mesh.ARRAY_CUSTOM1] = part.bones
	arrays[Mesh.ARRAY_CUSTOM2] = part.look
	var formats := (Mesh.ARRAY_CUSTOM_RGBA8_SNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT)
	for what: String in head.upto:  # each needs only the beginning of the corners: see art_source/models/fewer.gd
		var some := arrays.map(func(list): return null if list == null else list.slice(0, list.size() / many * int(head.upto[what])))
		some[Mesh.ARRAY_INDEX] = part[what].to_int32_array()
		meshes[what] = ArrayMesh.new()
		meshes[what].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, some, [], {}, formats)
	if not beside:
		paint = load(FOLDER + name + ".png")
	if columns * sides > 1 or int(head.bones) > 1:
		moves = ImageTexture.create_from_image(Image.create_from_data(int(head.bones) * 3, columns * sides, false, Image.FORMAT_RGBAH, part.moves))


## Half as exact as the engine wants it: that is enough, and half as large on the disk.
static func _wide(bytes: PackedByteArray, many: int, from: Image.Format, to: Image.Format) -> PackedByteArray:
	var picture := Image.create_from_data(many, 1, false, from, bytes)
	picture.convert(to)
	return picture.get_data()


## The row of the moves for a frame, when it looks that way as we see it.
func row(column: int, yaw: float) -> int:
	return column if sides == 1 else column + columns * posmod(roundi(yaw / TAU * sides), sides)


## How far it reaches on the screen in a frame, round its feet, when it looks that way: [for us, for the light], in units.
func reach(column: int, yaw: float) -> Array[Rect2]:
	column = row(column, yaw)
	var boxes: Array[Rect2] = []
	var step := floori(yaw / TAU * 16.0)
	for whose in 2:
		var far := Vector4.ZERO  # the two ways between which it looks
		for way in 2:
			var at := (column * 16 + posmod(step + way, 16)) * 8 + whose * 4
			far = far.max(Vector4(_spans[at], _spans[at + 1], _spans[at + 2], _spans[at + 3]))
		far = far * (_span / 255.0 * 1.02) + Vector4.ONE * 0.01
		boxes.append(Rect2(-far.x, -far.z, far.x + far.y, far.z + far.w))
	return boxes


## What it is painted with: "" the body, "INK" the line round it, "AIR" what one can see through, "CASTS" as the light sees it. Every stage has its own shadows.
func look(what: String, shadows: Texture2D = null) -> ShaderMaterial:
	var material := _material(what)
	material.set_shader_parameter("shadows", shadows)
	return material


func _material(what: String) -> ShaderMaterial:
	var key := [what, moves != null, not flows.is_empty()]
	if not _bodies.has(key):
		var shader := Shader.new()
		shader.code = load("res://world3d/body.gdshader").code.replace("shadows_disabled;", "shadows_disabled, " + ("cull_front" if what == "INK" else "cull_disabled") + ";").replace("//SWITCHES", ("#define %s\n" % what if what != "" else "") + ("#define MOVES\n" if moves != null else "") + ("#define OOZE\n" if not flows.is_empty() else ""))
		_bodies[key] = shader
	var material := ShaderMaterial.new()
	material.shader = _bodies[key]
	material.set_shader_parameter("paint", paint)
	material.set_shader_parameter("moves", moves)
	return material
