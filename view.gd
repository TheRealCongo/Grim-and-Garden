extends Node2D
## Draws the game. The rules run on a flat square grid; this turns them into an isometric picture made of
## sprites that were rendered from 3D models. Nothing in here changes how the game plays.

const Beside := preload("res://beside.gd")
const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const Player := preload("res://player.gd")
const Ink := preload("res://ui/ink.gd")
const Effects := preload("res://fx.gd")
const DungeonLevel := preload("res://dungeon_level.gd")
const Digger := preload("res://digger.gd")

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
## Hard earth, see Level.HARD: a bank like the others, but pale, and it can be dug away while you look.
const PAINT_HARD_TOP := Rect2i(0, 920, 1024, 512)
const PAINT_HARD_SIDE := Rect2i(0, 1562, 1024, 256)
const PAINT_TORN := Rect2i(0, 1822, 1024, 256)  # where a mole came through
const PAINT_TALLY := Rect2i(0, 2082, 1024, 256)  # where somebody has counted the shifts
const PAINT_FLOORS := [PAINT_SIDE, PAINT_HARD_SIDE, PAINT_TORN, PAINT_TALLY]  # a house has no such earth, but walls of another paint on every floor
const HARD_TALL := 80.0  # nearly as tall as he is: nobody gets over that
const HARD_PAINT := 84.0  # so high is its whole paint; that of the others 104
## What a wall may hide, as seen by the even and the odd eighths of the view; a tall one of a house hides more.
const BEHIND := [[Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(-2, -1), Vector2i(-1, -2)], [Vector2i(-1, 0), Vector2i(-2, 0)]]
const BEHIND_FAR := [[Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(-2, -1), Vector2i(-1, -2), Vector2i(-2, -2), Vector2i(-3, -2), Vector2i(-2, -3), Vector2i(-3, -3)],
	[Vector2i(-1, 0), Vector2i(-2, 0), Vector2i(-3, 0), Vector2i(-4, 0)]]
const HARD_LOW := 42.0  # where it would hide open ground
const HARD_TINT := Color(0.73, 0.76, 0.86)  # pale and cold beside all that brown
## What the picture knows of the land you stand on. It is set aside together with it, and costs nothing to come back to.
const LAND := ["glows", "glow_spots", "floors", "_trodden", "_squares", "banks", "lids", "_lids_of", "_lit", "_lit_before", "_lit_rooms", "_storeys", "_dark_ends", "_around", "_patches", "_doorway", "_swings", "_needles", "_faces", "_loose", "_bits", "_strips", "_strip_of", "_soon", "_lamps", "_wires", "_inner", "_painted", "_ends_at", "_tallies",
	"_raw_heights", "_heights", "walls", "_ahead_done", "_ahead_of", "_ahead_left", "earth_paint", "_side_paint", "_top_paint", "shut", "_mapped", "prints", "hint_left", "_hinted",
	"map", "map_texture", "_daylight", "_paints_of", "_ground_mix", "_cut_ones", "_next_lit", "_next_inner", "_next_cells", "_light_up_next", "_to_lay"]
const CAVE_LIGHT := Color(0.35, 0.31, 0.41)  # nobody has ever hung a lamp in there
## What a dungeon is built of: its paints in art/dungeon/, the floor each region of its map stands for, and how high its walls are.
## The doors of Dampley Hall cut out of their pictures, in the pixels of those: what stays, and every leaf with the side its hinge is
## on (-1 left, 1 right, 0 whichever is farther from us).
const LEAVES := {
	"hall_door": {"frame": [Rect2(0, 0, 299, 43), Rect2(0, 43, 49, 229), Rect2(249, 43, 50, 229)], "leaves": [[Rect2(49, 43, 200, 224), 0]]},
	"hall_gate": {"frame": [Rect2(0, 0, 448, 66), Rect2(0, 66, 60, 239), Rect2(388, 66, 60, 239), Rect2(198, 66, 52, 6)], "leaves": [[Rect2(60, 66, 164, 239), -1], [Rect2(224, 66, 164, 239), 1]]},
}
const LOOKS := {
	"night": {"side": "cave_side", "top": "cave_top", "grounds": {"trench": "ground_cave"}, "tall": 74.0},
	"weigh_house": {"side": "weigh_side", "top": "", "grounds": {"litter": "ground_loft", "bunks": "ground_weigh", "grave": "ground_cellar"}, "tall": 118.0},
	"dampley_hall": {"side": "hall_side", "top": "", "grounds": {"ward": "ground_hall", "bunks": "ground_parlour", "cutlery": "ground_kitchen"}, "tall": 128.0},
}
const DOOR_WIDE := 240.0  # the way out, on the screen, whatever size its picture has
const HILLS := 8
const HOUSE_TOP := Color(0.085, 0.07, 0.095)  # the top of a wall is nothing one could walk on: plain and nearly black
const CELL := [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]  # of a cell between four tiles
const HOUSE_LIGHT := [1.0, 0.8, 0.3, 0.06, 0.0, 0.0]  # how much of it reaches the top of a wall, so many tiles from the room
## What one may choose at the end of a dungeon: its picture, how large, how much higher than others it hangs.
const PRIZES := {"relic_short_cut": ["relic_short_cut", 1.3, 0.0], "relic_brass_weight": ["relic_brass_weight", 1.25, 4.0], "relic_perkins": ["relic_perkins", 1.05, 4.0],
	"trade": ["prize_trade", 1.0, 4.0], "mulch": ["mulch_bloom", 1.0, 0.0]}
const DOORS := {"night": "door_outside", "dampley_hall": "door_hall", "out": "door_night"}  # what a door leads to -> its eight pictures
const SIGN_AT := Vector2(-68, 16)  # the sign of the Weigh House, from the middle of the plate it speaks of
const LOCK_AT := {"night": Vector2(0, -14), "weigh_house": Vector2(0, -7), "dampley_hall": Vector2(0, -24)}  # where its padlock hangs, from the foot of a door
const PERKINS := 0.66  # as large as this he is beside the coats that want something of you
const PAN := 3.45  # half as wide as a pan of the Great Scale, in tiles
const SIZES := {"suet": 2.05, "suet_thin": 2.05, "grub": 2.05, "dampley": 1.15, "tailcoat": 1.6}  # how large the two of the houses are drawn, or whoever stands in for them
const PAN_SINKS := 24.0  # pixels, and rises as much: one lump of fat is a third of that, and it has to be seen
const ROPES := {"red": Color("c92a22"), "blue": Color("43a4fd"), "gold": Color("f2bb24"), "green": Color("66cc52"), "plum": Color("7620a5"), "ivory": Color("f4eede"),
	"turquoise": Color("2cc8be"), "pink": Color("f972ac")}
const ROPE_FRAMES := 14  # so many has his lordship for ringing, see art_source/dungeon/dampley_model.py ...
const ROPE_HELD := 5  # ... and from this one on he has the rope
const ROPE_LONG := 150.0  # so much of it one sees, before the dark
const ROPE_GOES := 0.5  # seconds until it is up there again
const WIRE := 2.45  # so many tiles over the floor the wires run, and the ropes hang from there
const LONG := ["shelf_larder", "shelf_scales", "counter"]  # these stand along a wall
const LAMP := [Color("f2d9b0"), 0.86]  # his own light: its colour and how strong it is ...
const CAVE_LAMP := [Color("f8d29a"), 1.2]  # ... and down there, where there is no other
const FOG := 0.42
const CAVE_FOG := 0.14
const GROUND_KNOWS := ["kinds_a", "kinds_b", "tiles", "earth", "paints", "storey"]  # and the shader of the ground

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
const DIAL := Vector2(0, -92)  # on the post of the Great Scale, from its foot
const LEANS := 0.9  # as far as its needle leans to one side, in radians: that is where the last of the places for lumps is
const NEEDLE := Color("c8452c")
const LIT := Color("ffc93c")  # the ground behind whoever is heavier
const UNLIT := Color("8f8470")
const GOLD := Color("f0c684")  # what the beam ends in: the sunrise page comes in over it

const STILL_ROOM := 48.0  # the camera may move this far before the order of what stands still is made anew

const POSE_TIME := 0.13  # a new pose springs into shape this long
const JUMP := 90.0  # further than this in one step is not a step

var art := {"characters": {}, "props": {}, "textures": {}}
var _shrunk := {}  # see _draw_small()
var textures := {}
const PAINT := Vector2i(1024, 512)  # a sheet of ground
var _edges: Array[Dictionary] = []  # see _find_edges()
var _edges_before: Array[Dictionary] = []  # what is drawn of them until the new light is ready
var _behind := {}  # tile -> true, where a gallery may hide somebody
var _cut_wide := 1.0  # so far apart are the two places _hidden() has looked at, from the middle
var _paints_of := ""  # the strata whose ground is in the shader
var _half := false  # whether the pages in `sheets` are the small ones
var sheets := {}  # character -> its pages; only those this strata needs
var motion := {}  # body -> {was, now, facing, walked, moving, phase, pose, changed}: what the sprites need to know about movement
var clock := 0.0  # seconds of drawing, for springs
var lantern := PointLight2D.new()
var puff: Texture2D  # a soft white spot
var shine := Node2D.new()  # the light round the doors that are rung for, see _draw_door_glows()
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
var _strip_with := {}  # in a house: piece of wall -> the strip on screen it is drawn in
var _early := {}  # in a house: piece of wall -> the depth it is drawn at instead of its own, because of what never moves, see _send_back()
var _bell_rope := {}  # that his lordship rings with: whose colour, where it hangs, how far up it still is
var _walls_by := {}  # in a house: step of the view * 100000 + tile -> the pieces of wall around it that are nearer, see _walls_by_tile()
var _wires := {}  # in a house: tile and side of it, see _wire_name() -> its wires, each as [colour, how many run above it, where it ends], see _lay_wires()
var _fixed := []  # in a house: its scenery that is on the screen
var _order := []  # everything else that was drawn between them, in that order
var _soon := []  # strips a little way off the screen, to be built before they are seen
var _frame := 0
var _close := {}  # what _close_to() has found
var _lamps := []
var _in_view := {}  # vermin on the screen -> where it is shown
var _perkins := {}  # where he was and is, and how he moves; like `motion` for the others
var _faces := {}  # what a door leads to and where it stands -> the way its front looks
var _loose := {}  # tile -> the picture of what the moles have dragged there, as long as it is whole
var _bits := {}  # tile -> the colour of what is left of it
var _needles := {}  # tile of a plate, "his" or "yours" -> how far its needle has got
var _scale_shows := 1.0  # beam and chains of the Great Scale: nearly gone once he is beaten, for the prizes lie behind them
var _beams := {}  # lantern cap -> [which way it looked, the outline of its light]
var _before := []  # see _lift_veils()
var _before_for := []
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
var _ends_at := {}  # name of the second end of a face -> where its paint ends
var _tallies := {}  # name of the first end of a face -> it carries a piece of the tally
var _strip_of := {}  # step of the view -> tile -> the strip its bank lies in; only where there is hard earth
var _other := {}  # LAND of where you are not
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
var flats := {}  # what lies on the floor of a house or hangs on its walls: name -> {file, on, tiles}, see art/dungeon/flats.json
var _doorway := -1  # the gate he is just walking through: the wall there is low as long as that takes
var _swings := {}  # gate -> how far its door has swung, 0 to 1
var _storeys := {}  # of a house: its floors, each with the paint of its walls, in the order of PAINT_FLOORS
var _around := PackedFloat32Array()  # see _look_around()
var _dark_ends := {}  # tile in the dark -> the floor whose paint a wall before it has, see _floor_before()
var _patches: Array[Dictionary] = []  # what has come through its walls: {id, tile, wall}, see _find_patches()
var _lit := PackedByteArray()  # in a house: 1 where one sees the floor. Everywhere else it is empty
var _lit_before := PackedByteArray()  # what one still sees of it until _light_up() is through
var _lit_rooms := []
var _cut_ones := {}  # a house: every piece of wall that has ever been cut, by its place and how far its corners are from the light
var _next_lit := PackedByteArray()  # the rooms he is about to see: they light up as soon as all their walls are cut
var _next_inner := PackedByteArray()
var _next_cells: Array[Vector2i] = []
var _to_lay := []  # the pieces of wall to be prepared for it
var _light_up_next := 0  # what is left to do of it, see _light_up()
var _ground_mix := PackedByteArray()  # what the ground is made of at every tile, as _lay_ground() has told the card
var _hills_of := Vector2.INF  # the door whose molehills these are
var _hill_list: Array[Dictionary] = []
var _up_here := Color.WHITE  # the same outside of any cave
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
const STOREY := 62.0  # so many pixels one floor lies above the other
static var stands := PackedFloat32Array()  # in a house: how high every tile lies, in pixels; a wall as high as the lit floor beside it
static var stands_wide := 1
static var slopes := {}  # the tiles of its stairs, as in HouseLevel.ramps
static var his_floor := 0.0  # and how high he stands
static var _upward := Vector2.ZERO  # one pixel up on the screen, as a way on the map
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
	var storeys := PackedInt32Array()  # in a house: on which floor lies what is before each face, by its number in _storeys
	var ends := PackedVector2Array()  # how far along the outline each face begins and ends, for its paint
	var around: Array[Array] = []  # out in the world, two for each face: where the others look that meet it at its first end, and at its second
	var heights := {}  # step of the view -> the height of each point
	var hard := false
	var torn := false  # its faces are the side of a tunnel
	var tally := false
	var takes := Rect2()  # in a house: the ground it covers
	var tiles := PackedInt32Array()  # in a house: the tiles of wall in it. All of it is as high as the lowest of them ...
	var borders: Array[Array] = []  # ... and where the next piece is lower one sees the cut: [point, next point, that piece]
	var broken := {}  # in a house: the faces before which one floor ends and a higher one begins, see _parts_of()
	var covers := {}  # in a house: step of the view -> the floors that lie before some of it, see _covers()
	var hides := {}  # in a house: step of the view -> the pieces of wall behind it, see _hides()
	var shapes := {}  # in a house: step of the view -> what it covers of the screen, see _outlines()
	var box: Rect2  # in a house, while the view turns: the room it takes ...
	var boxed := -1  # ... in this picture
	var beside: Bank  # the other half, where hard earth meets the other kind on top
	var seam := PackedInt32Array()  # the two points between which they meet
	var parts := {}  # step of the view -> its corners, colours and paint, and the room it takes, see _build_parts()
	var meshes := {}  # the same as a mesh, where it is drawn alone
	var drawn := -1  # the step for which the rest is right, or -1
	var top: PackedVector2Array
	var rims: Array[PackedVector2Array] = []
	var sides: Array[Array] = []  # [corners, shades, paint, the shadow at its foot, how much light its edge catches, the floor it is on, two for its bright line, whether the earth ends at either end]


## Banks that lie side by side as seen from one step of the view: one mesh, because every mesh costs the same to draw.
class Strip:
	var banks: Array[Bank] = []  # from the back to the front
	var row := 0
	var from := 0.0  # the depth at which it is drawn
	var cut_at := []  # where something stands in it for good, and what it is cut into there
	var sent := {}  # the pieces of wall that are drawn earlier than all of it, each by itself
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
	return laid * flat_pos if stands.is_empty() else laid * flat_pos - Vector2(0, lift_at(flat_pos))


## In a house it means the floor he stands on.
static func flat(screen_pos: Vector2) -> Vector2:
	return laid.affine_inverse() * (screen_pos + Vector2(0, his_floor))


## The same for a direction, which has no height of its own.
static func flat_way(way: Vector2) -> Vector2:
	return laid.affine_inverse().basis_xform(way)


## How high the floor lies there, in pixels of the picture. 0 everywhere but in a house.
static func lift_at(flat_pos: Vector2) -> float:
	if stands.is_empty():
		return 0.0
	var tile := Vector2i((flat_pos / TILE).floor()).clamp(Vector2i.ZERO, Vector2i(stands_wide - 1, stands.size() / stands_wide - 1))
	var ramp = slopes.get(tile)
	if ramp == null:
		return stands[tile.y * stands_wide + tile.x]
	return STOREY * (ramp[0] + ramp[1] * clampf((flat_pos / TILE - Vector2(tile) - Vector2(0.5, 0.5)).dot(Vector2(ramp[2])) + 0.5, 0.0, 1.0))


## The same place, moved as far as the floor there is raised: for what is drawn flat, with `laid`.
static func risen(flat_pos: Vector2) -> Vector2:
	return flat_pos if stands.is_empty() else flat_pos + _upward * lift_at(flat_pos)


## Which way on the ground a push on the stick goes: up on the stick is up on the screen, and all ways are equally fast.
static func walk(stick: Vector2) -> Vector2:
	return stick.rotated(-PI / 4.0 - turn)


static func unwalk(direction: Vector2) -> Vector2:
	return direction.rotated(PI / 4.0 + turn)


static func set_turn(angle: float) -> void:
	turn = angle
	laid = GROUND * Transform2D(angle, Vector2.ZERO)
	_nearer = Vector2(laid.x.y, laid.y.y) * 2.0
	_upward = laid.affine_inverse().basis_xform(Vector2.UP)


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
		if FileAccess.file_exists("res://art/dungeon/pieces.json"):  # until they are in the list
			var pieces: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/dungeon/pieces.json"))
			for id: String in pieces:
				if ResourceLoader.exists("res://art/" + pieces[id].file):
					_listed.props[id] = pieces[id]
	return _listed


## Loads the pictures of a strata beside the game, before its world is built. Call it every frame; true once all are there.
## They are kept until that world has taken them, see _load_strata(). `more`: other files that will be needed.
static func fetch(strata: Dictionary, more: Array = []) -> bool:
	var who: String = strata.boss + str(Outfit.Ledger.wearing) + str(Outfit.tools) + str(Settings.preset("small"))
	if _kept_for != who:
		_kept_for = who
		var all := _all_art()
		var files := more.duplicate()
		Model.fetch(_cast(strata, Outfit.layers(all.characters)))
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
			if not Beside.is_read(file):
				loading += 1
			else:
				_kept[file] = Beside.take(file)
	while loading < 6 and not _missing.is_empty():
		var file: String = _missing.pop_back()
		if ResourceLoader.has_cached(file):
			_kept[file] = load(file)
		elif not _kept.has(file):
			Beside.read(file)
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
	lantern.color = LAMP[0]
	add_child(lantern)
	abyss.texture = lantern.texture
	abyss.visible = false
	add_child(abyss)
	var over_all := CanvasLayer.new()
	over_all.layer = 2
	add_child(over_all)
	over_all.add_child(front)
	front.draw.connect(_draw_front)
	var adds := CanvasItemMaterial.new()
	adds.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	shine.material = adds
	front.add_child(shine)
	shine.draw.connect(_draw_door_glows)
	_up_here = get_node("../Darkness").color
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
	_forget_other()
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
	for painted in floors:
		painted.queue_free()
	floors.clear()
	for painted: Node2D in [_trodden, _squares]:
		if painted != null:
			painted.queue_free()
	_paint_land()


## Everything that is worked out once for the land you stand on.
func _paint_land() -> void:
	if world.level.straight and flats.is_empty() and FileAccess.file_exists("res://art/dungeon/flats.json"):
		flats = JSON.parse_string(FileAccess.get_file_as_string("res://art/dungeon/flats.json"))
		for id: String in flats:
			if ResourceLoader.exists("res://art/" + flats[id].file):
				textures[id] = load("res://art/" + flats[id].file)
	_daylight = CAVE_LIGHT if _in_cave() else _up_here
	lantern.color = (CAVE_LAMP if _in_cave() else LAMP)[0]
	page.set_shader_parameter("fog_much", CAVE_FOG if _in_cave() else FOG)
	for mark in world.level.marks:
		if mark.kind == "L":
			_add_glow(mark.pos, Color("86d8b0") if not _in_cave() else Color("e8cf9c"), 0.8, 1.0)
		elif mark.kind == "E":
			_add_glow(mark.pos, Color("e0705a"), 0.6, 1.2)
	_lay_wires()
	_lit_rooms = world.level.seen_from(Level.tile_of(world.player.position)) if world.level.straight else []
	_lit = world.level.light_up(_lit_rooms) if world.level.straight else PackedByteArray()
	_inner = _depths_in_banks()
	_find_heights()
	_lay_ground()
	for y in range(0, world.level.size.y, PATCH):
		for x in range(0, world.level.size.x, PATCH):
			var painted := Node2D.new()
			painted.show_behind_parent = true
			painted.draw.connect(_paint_litter.bind(painted, Rect2i(x, y, PATCH, PATCH)))
			add_child(painted)
			floors.append(painted)
	_trodden = Node2D.new()
	_trodden.show_behind_parent = true
	_trodden.draw.connect(_paint_prints.bind(_trodden))
	add_child(_trodden)
	_squares = Node2D.new()
	_squares.show_behind_parent = true
	_squares.draw.connect(_paint_squares.bind(_squares))
	add_child(_squares)
	_close.clear()
	_beams.clear()
	_strips.clear()
	_strip_of.clear()
	_walls_by.clear()
	_soon.clear()
	_lamps = world.level.marks.filter(func(mark): return mark.kind == "L")
	_lay(step)
	_doorway = -1
	_swings.clear()
	_needles.clear()
	_faces.clear()
	_bits.clear()
	_loose.clear()
	for tile: Vector2i in world.level.loose:
		_loose[tile] = world.level.props.get(tile, "")
	_storeys.clear()
	for room in world.level.rooms if world.level.straight else []:
		if not _storeys.has(room.floor):
			_storeys[room.floor] = _wall_paint("side", room.floor)
	_patches.clear()
	if world.level.straight:
		_find_patches()
		_look_around()
	if earth_paint == null:
		_mix_earth_paint()
	_cut_ones.clear()
	_next_lit = PackedByteArray()
	_light_up_next = 0
	_shape_banks()
	_side_paint = _wall_paint("side")
	_top_paint = _wall_paint("top")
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


## Which of the four straight views shows the place from its front.
func _best_step() -> int:
	var best := step
	var most := -INF
	for eighth: int in [0, 2, 4, 6]:
		var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
		var down := INF
		for toward: Vector2i in world.level.towards_us():
			down = minf(down, lies.basis_xform(Vector2(toward)).y)
		if down > most + 0.01:
			most = down
			best = eighth
	return best


## In a house one sees as far as the way is open: the rest is as black as the earth. That changes when a door opens or shuts.
## Not `at_once`: a few pictures later, when the walls are ready, and then in three of them. All of it in one would be a jerk at every door.
func _light_rooms(at_once := true) -> void:
	var at := Level.tile_of(world.player.position)
	at_once = at_once or not _is_seen(at)  # he has fallen in there: nobody wants to wait in the dark
	if _light_up_next > 0:
		_light_up(_light_up_next, not at_once)
		if not at_once:
			return
		while _light_up_next > 0:
			_light_up(_light_up_next)
	var rooms: Array = world.level.seen_from(at)
	var before := _doorway
	_doorway = world.level.passages.get(at, -1)
	if rooms == _lit_rooms and world.level.fresh.is_empty():
		for gate: int in [before, _doorway] if before != _doorway else []:
			if gate >= 0:
				_recut(world.level.gates[gate].tiles)
		return
	if not at_once and not _cut_ahead(rooms):
		return
	world.level.fresh.clear()
	_lit_rooms = rooms
	_lit_before = _lit
	_lit = world.level.light_up(rooms)
	_inner = _depths_in_banks() if at_once else _next_inner
	_light_up(0)
	while at_once and _light_up_next > 0:
		_light_up(_light_up_next)


## `slowly`: the third part takes as many pictures as it needs, and until the last one everything looks as it did.
func _light_up(part: int, slowly := false) -> void:
	_light_up_next = (part + 1) % 4
	for pan: Rect2i in world.level.pans if part > 0 else []:  # it hangs level while anything is cut to fit it, _draw() lets it swing again
		for y in range(pan.position.y, pan.end.y):
			for x in range(pan.position.x, pan.end.x):
				stands[y * stands_wide + x] = world.level.heights[y * stands_wide + x] * STOREY
	match part:
		0:
			_edges_before = _edges.duplicate()
			_find_heights()
		1:
			_shape_banks()
			_to_lay = banks.values()
		2:
			const LONG := 5000  # microseconds for one picture
			var began := Time.get_ticks_usec()
			while slowly and not _to_lay.is_empty():
				if Time.get_ticks_usec() - began > LONG:
					_light_up_next = 2
					return
				var bank: Bank = _to_lay.pop_back()
				if _screen.has_point(iso(bank.spot)):
					_build_parts(bank)
			_to_lay.clear()
		3:  # only now anything of it is seen, and all of it together
			_lay_ground(true)
			_find_walls()
			_strips.clear()
			_strip_of.clear()
			_still.clear()
			_still_for.clear()
			_strip_rows.clear()
			_walls_by.clear()
			_close.clear()
			_cut_strips(step)  # the other seven only when the view is turned
			for i in glows.size():
				glows[i].visible = _is_lit(Level.tile_of(glow_spots[i]))
			for painted in floors:
				painted.queue_redraw()


## Cuts some of the walls one will see when these rooms are lit. True once all of them are there.
func _cut_ahead(rooms: Array) -> bool:
	const LONG := 2500  # microseconds for one picture
	var began := Time.get_ticks_usec()
	var lit: PackedByteArray = world.level.light_up(rooms)
	if lit != _next_lit:
		_next_lit = lit
		var now := [_lit, _lit_rooms]
		_lit = lit
		_lit_rooms = rooms
		_next_inner = _depths_in_banks()
		_next_cells = _cells_within()
		_lit = now[0]
		_lit_rooms = now[1]
	while not _next_cells.is_empty():
		if Time.get_ticks_usec() - began > LONG:
			return false
		_house_bank(_next_cells.pop_back(), _next_inner)
	return true


## How high every tile lies as one sees it from this room: the walls take their height from the lit floor nearest to them.
func _find_heights() -> void:
	stands = PackedFloat32Array()
	slopes = {}
	his_floor = 0.0
	_edges.clear()
	_behind.clear()
	if not world.level.straight:
		return
	var level = world.level
	stands_wide = level.size.x
	slopes = level.ramps
	stands = level.heights.duplicate()
	var tiles := _kinds()
	var known := PackedByteArray()
	known.resize(stands.size())
	var next := PackedInt32Array()
	for row in stands.size():
		stands[row] *= STOREY
		if tiles[row] != Level.WALL:
			known[row] = 1
			next.append(row)
	_find_edges(next)
	for ring in 5:
		var last := next
		next = PackedInt32Array()
		for row in last:
			for way_on: int in [-1, 1, -stands_wide, stands_wide, -stands_wide - 1, -stands_wide + 1, stands_wide - 1, stands_wide + 1]:
				var to := row + way_on
				if to >= 0 and to < known.size() and known[to] == 0:
					known[to] = 1
					stands[to] = stands[row]
					next.append(to)
	his_floor = lift_at(world.player.position)


## Where a floor ends without a wall and another one lies lower: a gallery, and the sides of a staircase.
func _find_edges(open: PackedInt32Array) -> void:
	var is_open := {}
	for row in open:
		is_open[Vector2i(row % stands_wide, row / stands_wide)] = true
	for tile: Vector2i in is_open:
		for side: Vector2i in Level.SIDES:
			if not is_open.has(tile + side):
				continue
			if stands[tile.y * stands_wide + tile.x] <= stands[(tile.y + side.y) * stands_wide + tile.x + side.x] and not slopes.has(tile) and not slopes.has(tile + side):
				continue
			var middle := Level.middle(tile) + Vector2(side) * TILE * 0.5
			var half := Vector2(side.y, side.x).abs() * TILE * 0.5
			var ends := [middle - half, middle + half]
			var high := ends.map(func(end): return lift_at(end - Vector2(side) * 2.0 - (end - middle) * 0.02))
			var low := ends.map(func(end): return lift_at(end + Vector2(side) * 2.0 - (end - middle) * 0.02))
			if high[0] + high[1] < low[0] + low[1] + 6.0:
				continue
			_edges.append({"ends": ends, "high": high, "low": low, "out": Vector2(side), "tile": tile, "left": {}})
			for y in range(-3, 4):  # whoever stands here may have it before him
				for x in range(-3, 4):
					_behind[tile + side + Vector2i(x, y)] = true


## How much of somebody who stands there is hidden by a floor that lies higher and nearer to us, from his feet up: at his left and his right.
func _hidden(at: Vector2) -> Vector2:
	if not _behind.has(Level.tile_of(at)):
		return Vector2.ZERO
	var most := Vector2.ZERO
	var own := lift_at(at)
	var right := -_upward.orthogonal().normalized() * TILE * 0.6
	if laid.basis_xform(right).x < 0.0:
		right = -right
	var wide := laid.basis_xform(right).x
	for i in 2:
		for down in range(4, int(STOREY) + 4, 4):
			var spot := at + right * (1.0 if i == 1 else -1.0) - _upward * down
			if _is_lit(Level.tile_of(spot)) and world.level.tile_at(Level.tile_of(spot)) != Level.WALL:
				most[i] = maxf(most[i], lift_at(spot) - own - down)
	_cut_wide = wide
	return most


func _is_lit(tile: Vector2i) -> bool:
	return _lit.is_empty() or world.level.inside(tile) and _lit[tile.y * world.level.size.x + tile.x] == 1


## The same for everything that is drawn: while a new light is being prepared, the old one.
func _is_seen(tile: Vector2i) -> bool:
	if _light_up_next == 0 or _lit_before.is_empty():
		return _is_lit(tile)
	return world.level.inside(tile) and _lit_before[tile.y * world.level.size.x + tile.x] == 1


## The tiles as the picture knows them.
func _kinds() -> PackedByteArray:
	var tiles: PackedByteArray = world.level.tiles
	if _lit.is_empty():
		return tiles
	var there := tiles
	tiles = PackedByteArray()
	tiles.resize(there.size())  # all of it Level.WALL
	var within := _within()
	for y in range(within.position.y, within.end.y):
		for row in range(y * int(world.level.size.x) + within.position.x, y * int(world.level.size.x) + within.end.x):
			if _lit[row] == 1:
				tiles[row] = there[row]
	return tiles


## The tiles that count for the picture: in a house those of the lit rooms and the walls round them, as all the rest is as black as earth.
func _within() -> Rect2i:
	var all := Rect2i(Vector2i.ZERO, world.level.size)
	if _lit.is_empty() or _lit_rooms.is_empty():
		return all
	var some: Rect2i = world.level.rooms[_lit_rooms[0]].area
	for i: int in _lit_rooms:
		some = some.merge(world.level.rooms[i].area)
	return some.grow(6).intersection(all)


func _cells_within() -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	var within := _within()
	for y in range(within.position.y, mini(within.end.y, world.level.size.y - 1)):
		for x in range(within.position.x, mini(within.end.x, world.level.size.x - 1)):
			cells.append(Vector2i(x, y))
	return cells


## Of a house, those of them with a piece of wall that is not all dark.
func _wall_cells() -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	var wide: int = world.level.size.x
	var within := _within()
	for y in range(within.position.y, mini(within.end.y, world.level.size.y - 1)):
		var at := y * wide + within.position.x
		for x in range(within.position.x, mini(within.end.x, wide - 1)):
			var sum := _inner[at] + _inner[at + 1] + _inner[at + wide] + _inner[at + wide + 1]
			if sum > 0 and sum < 20:
				cells.append(Vector2i(x, y))
			at += 1
	return cells


## You have gone through a door: what belongs to the land goes with it, and that of the other side comes back as it was. `first`: it has
## never been seen, and is painted now.
func change_land(first: bool) -> void:
	effects.clear()
	motion.erase(world.player)
	veils.clear()
	_close.clear()
	_beams.clear()
	_trees_before.clear()
	_still.clear()
	_still_for.clear()
	_strip_rows.clear()
	_walls_by.clear()
	_in_view.clear()
	way = 0
	_turns = 0
	var stood := step
	if first:
		step = _best_step()
	else:
		step = _other.step
	set_turn(step * PI / 4.0)
	var away := {"step": stood, "ground": {}, "corners": ground.polygon, "uv": ground.uv, "parts": ground.polygons, "heights": ground.vertex_colors}
	for what: String in LAND:
		away[what] = get(what)
		if get(what) is Array or get(what) is Dictionary or get(what) is PackedVector2Array or get(what) is PackedByteArray:
			var fresh = get(what).duplicate()
			fresh.clear()
			set(what, fresh)
	for what: String in GROUND_KNOWS:
		away.ground[what] = ground.material.get_shader_parameter(what)
	for lies: CanvasItem in [] + away.glows + away.floors + [away._trodden, away._squares]:
		lies.visible = false
	var other := _other
	_other = away
	if first:
		earth_paint = null
		_paint_land()
		return
	for what: String in LAND:
		set(what, other[what])
	for what: String in GROUND_KNOWS:
		ground.material.set_shader_parameter(what, other.ground[what])
	ground.polygon = other.corners
	ground.uv = other.uv
	ground.vertex_colors = other.heights
	ground.polygons = other.parts
	_find_heights()
	for lies: CanvasItem in [] + glows + floors + [_trodden, _squares]:
		lies.visible = true
	_lay(step)


func _forget_other() -> void:
	if _other.is_empty():
		return
	for lies: CanvasItem in [] + _other.glows + _other.floors + [_other._trodden, _other._squares]:
		lies.queue_free()
	_other = {}
	earth_paint = null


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
			Level.HARD: color = Color("8f8470")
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


## Hard earth is gone from these tiles, or a post. Only what lies round them is cut anew.
func dug(tiles: Array[Vector2i]) -> void:
	var level = world.level
	for tile in tiles:
		if _loose.has(tile) and not level.loose.has(tile):  # a mole has come through it
			var what: String = _loose[tile]
			_loose.erase(tile)
			_bits[tile] = Color("9a948c") if what.begins_with("rock") else Color("e6d3a4") if "bones" in what else Color("b98a55") if "sack" in what else Color("8a5b3c")
			effects.shatter(Level.middle(tile), _bits[tile])
	var wide: int = level.size.x
	var high: int = level.size.y
	var stale := {}  # banks that look different now
	var seen_ones: Array[Vector2i] = []
	for tile in tiles:
		if level.is_seen(tile):
			seen_ones.append(tile)
		for y in range(maxi(tile.y - 4, 0), mini(tile.y + 5, high)):
			for x in range(maxi(tile.x - 4, 0), mini(tile.x + 5, wide)):
				var at := y * wide + x
				var far := maxi(absi(x - tile.x), absi(y - tile.y))
				var least := mini(_inner[at], far)
				if far > 0 and least > 0:  # the world ends in the dark
					least = mini(_inner[at], maxi(least, 4 - mini(mini(x, y), mini(wide - 1 - x, high - 1 - y))))
				if least < _inner[at] or far < 4:
					_inner[at] = least
					for cell: Vector2i in [Vector2i(x, y), Vector2i(x - 1, y), Vector2i(x, y - 1), Vector2i(x - 1, y - 1)]:
						if cell.x >= 0 and cell.y >= 0 and cell.x < wide - 1 and cell.y < high - 1:
							stale[cell] = true
				if far < 4:
					for eighth in 16:
						_heights[eighth].erase(at)
						if far < 3:
							_raw_heights[eighth].erase(Vector2i(x, y))
	var cells: Array[Vector2i] = []
	cells.assign(stale.keys())
	_blacken_ground()  # there has to be a floor now
	_cut_anew(cells)
	_find_walls()
	map_seen(seen_ones)


## The walls round a doorway once more, higher or lower than before.
func _recut(tiles: Array) -> void:
	var cells: Array[Vector2i] = []
	var wide: int = world.level.size.x
	var first: Vector2i = tiles[0] - Vector2i(6, 6)
	var last: Vector2i = tiles[-1] + Vector2i(6, 6)
	for y in range(maxi(first.y, 0), mini(last.y + 1, world.level.size.y - 1)):
		for x in range(maxi(first.x, 0), mini(last.x + 1, wide - 1)):
			cells.append(Vector2i(x, y))
			for eighth in 16:
				_heights[eighth].erase(y * wide + x)
				_raw_heights[eighth].erase(Vector2i(x, y))
	_cut_anew(cells)
	_find_walls()


func _cut_anew(cells: Array[Vector2i]) -> void:
	var made := _cut_banks(cells, false, true)
	_walls_by.clear()  # the old pieces are in there
	for cell in cells:
		var old: Bank = banks.get(cell)
		var new: Bank = made.get(cell)
		if new != null:
			banks[cell] = new
		else:
			banks.erase(cell)
		for eighth: int in _strips:
			_mend_strip(eighth, cell, old, new)
		if not _ahead_done.is_empty():
			_ahead_done[cell.y * world.level.size.x + cell.x] = 0
	if world.level.straight:
		var near := {}
		for cell in cells:
			for y in range(-4, 5):
				for x in range(-4, 5):
					near[cell + Vector2i(x, y)] = true
		for cell: Vector2i in near:  # and in what those around hide, and how low their cuts reach, see _outlines()
			if banks.has(cell):
				banks[cell].hides.clear()
				banks[cell].shapes.clear()


func _mend_strip(eighth: int, cell: Vector2i, old: Bank, new: Bank) -> void:
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	var nearer := Vector2(lies.x.y, lies.y.y) * 2.0
	var strip: Strip = _strip_of[eighth].get(cell)
	if strip == null:
		if new == null:
			return
		strip = Strip.new()
		strip.row = _row_of(new.spot.dot(nearer))
		strip.spots = Rect2(lies * new.spot, Vector2.ZERO)
		_strips[eighth].append(strip)
		_strip_of[eighth][cell] = strip
	strip.mesh = null
	strip.pieces.clear()
	strip.cut_at = []
	strip.sent = {}
	if old != null:
		strip.banks.erase(old)
	if new != null:
		var depth := new.spot.dot(nearer)
		var place := 0
		while place < strip.banks.size() and strip.banks[place].spot.dot(nearer) < depth:
			place += 1
		strip.banks.insert(place, new)
		strip.low = minf(strip.low, depth)
		strip.high = maxf(strip.high, depth)
		strip.from = strip.low - 0.01
		strip.spots = strip.spots.expand(lies * new.spot)
	if strip.banks.is_empty():
		_strips[eighth].erase(strip)
		_strip_of[eighth].erase(cell)


func _find_walls() -> void:
	walls.clear()
	_trees_before.clear()
	_ahead_done.clear()
	_beams.clear()
	_still_for.clear()
	var tiles := _kinds()
	var wide: int = world.level.size.x
	var into := {}  # a crack or thorns -> where the room behind lies
	for vault: Array in world.level.vaults:
		into[vault[0]] = Vector2(vault[1][4] - vault[0]).normalized()
	for i in tiles.size():
		var kind := tiles[i]
		if kind == Level.FLOOR or kind == Level.WALL or kind == Level.POOL or kind == Level.HARD:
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


## Whose ground lies here, and which picture of it.
func _ground_of() -> String:
	return world.level.kind if _in_cave() else str(world.level.strata.boss)


func _ground_in(region: String) -> String:
	var id := "ground_" + region
	if not _in_cave():
		return id
	var own: String = LOOKS[world.level.kind].grounds.get(region, "")
	if own != "" and ResourceLoader.exists("res://art/dungeon/%s.png" % own):  # the rest is borrowed from other worlds
		id = own
	if not textures.has(id):
		textures[id] = load("res://art/%s%s.png" % ["dungeon/" if id == own else "", id])
	return id


## Hands the shader two small maps of what lies where, and the paint for each kind of ground.
## `again`: the same floor, and other rooms are lit.
func _lay_ground(again := false) -> void:
	var level = world.level
	if again:
		_blacken_ground()
		_raise_ground()
		return
	if _paints_of != _ground_of():
		_paints_of = _ground_of()
		var paints: Array[Image] = []
		for region: String in level.strata.regions:
			paints.append(_paint(_ground_in(region), Content.REGIONS[region].map))
		paints.append(_paint("ground_path", Color("b09070")))
		paints.append(_paint("ground_pool", Color("2a4038")))
		var stack := Texture2DArray.new()
		stack.create_from_images(paints)
		ground.material.set_shader_parameter("paints", stack)
	ground.material.set_shader_parameter("earth", _wall_paint("side"))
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
			b[spot + 3] = 255 if _inner[at] > 1 else 0  # see _blacken_ground()
			at += 1
	_ground_mix = b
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
	ground.polygons = []
	ground.vertex_colors = PackedColorArray()
	paint.set_shader_parameter("storey", 0.0)
	if not stands.is_empty():
		_raise_ground()


## Under a bank the ground is black, so nothing shows past the world's edge or where the earth is too deep to be cut.
func _blacken_ground() -> void:
	for row in _inner.size():
		_ground_mix[row * 4 + 3] = 255 if _inner[row] > 1 else 0
	var size: Vector2i = world.level.size
	ground.material.set_shader_parameter("kinds_b", ImageTexture.create_from_image(Image.create_from_data(size.x, size.y, false, Image.FORMAT_RGBA8, _ground_mix)))


## The floor of a house: every stretch of tiles at its own height, which the shader reads from the colour of the corners.
func _raise_ground() -> void:
	var corners := PackedVector2Array()
	var uv := PackedVector2Array()
	var heights := PackedColorArray()
	var parts := []
	var size := Vector2(world.level.size)
	var add := func(from: Vector2, to: Vector2, inset: float) -> void:
		var first := corners.size()
		for corner: Vector2 in [from, Vector2(to.x, from.y), to, Vector2(from.x, to.y)]:
			corners.append(corner * TILE)
			uv.append(corner / size * 4.0)
			var within := corner.clamp(from + Vector2(inset, inset), to - Vector2(inset, inset))
			heights.append(Color(0.5 + lift_at(within * TILE) / (STOREY * 4.0), 0, 0))
		parts.append(PackedInt32Array([first, first + 1, first + 2, first + 3]))
	corners.append_array([Vector2(-40, -40) * TILE, Vector2(size.x + 40, -40) * TILE, (size + Vector2(40, 40)) * TILE, Vector2(-40, size.y + 40) * TILE])
	for i in 4:  # nothing but the dark round it
		uv.append(Vector2(0.001, 0.001))
		heights.append(Color(0.0, 0, 0))
	parts.append(PackedInt32Array([0, 1, 2, 3]))
	var within := _within()
	for y in range(within.position.y, within.end.y):
		var from := -1
		for x in range(within.position.x, within.end.x + 1):
			var row: int = y * stands_wide + x
			var there: bool = x < within.end.x and _inner[row] == 0  # under a wall there is none: between two storeys it would show
			var alone: bool = there and slopes.has(Vector2i(x, y))
			if from >= 0 and (not there or alone or stands[row] != stands[row - 1]):
				add.call(Vector2(from, y), Vector2(x, y + 1), 0.01)
				from = -1
			if alone:
				add.call(Vector2(x, y), Vector2(x + 1, y + 1), 0.001)
			elif there and from < 0:
				from = x
	ground.polygon = corners
	ground.uv = uv
	ground.vertex_colors = heights
	ground.polygons = parts
	ground.material.set_shader_parameter("storey", STOREY)


## How many tiles of solid earth lie between each tile and open ground, up to 5, counted like a king moves. 0 is open
## ground. Once over the world from the top and once from the bottom: each tile knows it from those before it.
func _depths_in_banks(closed := false) -> PackedByteArray:
	var wide: int = world.level.size.x
	var high: int = world.level.size.y
	var tiles := _kinds().duplicate()
	if closed:
		for tile: Vector2i in world.level.hollows:
			tiles[tile.y * wide + tile.x] = Level.WALL
	var depths := PackedByteArray()
	depths.resize(tiles.size())
	depths.fill(5)
	var within := _within()
	for y in range(within.position.y, within.end.y):
		for x in range(within.position.x, within.end.x):
			var at := y * wide + x
			if tiles[at] != Level.WALL and tiles[at] != Level.HARD:
				depths[at] = 0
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
	for y in range(within.end.y - 1, within.position.y - 1, -1):
		for x in range(within.end.x - 1, within.position.x - 1, -1):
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
	return world.level.tile_at(tile) == Level.WALL or not _is_lit(tile) or (closed and world.level.hollows.has(tile))


## Cuts the earth banks along their smooth outline into small pieces. How they look depends on the view, see _lay_bank().
func _shape_banks() -> void:
	var level = world.level
	_dark_ends.clear()
	_raw_heights.clear()
	_heights.clear()
	for i in 16:
		_raw_heights.append({})
		_heights.append({})
	var cells := _wall_cells() if level.straight else _cells_within()
	banks = _cut_banks(cells, false)
	if level.hollows.is_empty():
		lids.clear()
		return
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


## `anew`: some of them were there before, and the paint goes on where it did.
func _cut_banks(cells: Array[Vector2i], closed: bool, anew := false) -> Dictionary:
	var made := {}
	var level = world.level
	var starts := {}  # end of a face -> [bank, face] that goes on from there
	if level.straight:
		for cell in cells:
			var bank := _house_bank(cell, _inner)
			if bank == null:
				continue
			bank.heights.clear()
			bank.broken.clear()
			bank.covers.clear()
			bank.hides.clear()
			bank.shapes.clear()
			bank.parts.clear()
			bank.meshes.clear()
			bank.drawn = -1
			bank.storeys.clear()
			for k in bank.faces.size():
				starts[bank.faces[k][2]] = [bank, k]
				bank.storeys.append(_storeys.keys().find(_floor_before((bank.flats[bank.faces[k][0]] + bank.flats[bank.faces[k][1]]) / 2.0 + bank.outs[k] * 8.0)))
			made[cell] = bank
		if anew:
			_go_on_painting(starts)
		else:
			_measure_outlines(starts)
		return made
	var field: PackedFloat32Array = level.lids if closed else level.banks
	var inner := _depths_in_banks(true) if closed else _inner
	var wide: int = level.size.x
	var regions: PackedByteArray = level.regions
	var tints: Array = level.strata.regions.map(func(region): return _earth_tint(region))
	var tiles := _kinds()
	for cell in cells:
		var at := cell.y * wide + cell.x
		var most := maxi(maxi(inner[at], inner[at + 1]), maxi(inner[at + wide], inner[at + wide + 1]))
		if most == 0 or (not closed and mini(mini(inner[at], inner[at + 1]), mini(inner[at + wide], inner[at + wide + 1])) > 4):
			continue
		var bank := Bank.new()
		bank.closed = closed
		var hards := 0
		var others := 0
		for i in 4:
			var kind: int = tiles[at + CELL[i].y * wide + CELL[i].x]
			hards += 1 if kind == Level.HARD else 0
			others += 1 if kind == Level.WALL else 0
		if hards + others == 4 and hards > 0 and others > 0:
			made[cell] = _cut_seam(cell, inner, tints)
			continue
		bank.hard = hards > 0 and hards >= others
		if bank.hard:
			for i in 4:
				bank.torn = bank.torn or level.tunnels.has(cell + CELL[i])
		var part: Bank = null  # both kinds and open ground in one cell: the outline goes to the kind there is more of, this is the rest
		if hards > 0 and others > 0:
			part = Bank.new()
			part.hard = not bank.hard
		var ends := PackedInt32Array()  # for points on the outline, the name of the edge they lie on; otherwise -1
		for i in 4:
			var a: Vector2i = cell + CELL[i]
			var b: Vector2i = cell + CELL[(i + 1) % 4]
			var at_a: int = a.y * level.size.x + a.x
			var at_b: int = b.y * level.size.x + b.x
			var odd_a := part != null and field[at_a] > 0.5 and (tiles[at_a] == Level.HARD) != bank.hard
			var odd_b := part != null and field[at_b] > 0.5 and (tiles[at_b] == Level.HARD) != bank.hard
			if odd_a:
				_add_point(part, a, at_a, at_a, 0.0, _bank_shade(inner[at_a], HARD_TINT if part.hard else tints[regions[at_a]]))
			elif field[at_a] > 0.5:
				_add_point(bank, a, at_a, at_a, 0.0, _bank_shade(inner[at_a], HARD_TINT if bank.hard else tints[regions[at_a]]))
				ends.append(-1)
			if odd_a != odd_b and field[at_a] > 0.5 and field[at_b] > 0.5:
				var here := _hardness(a)
				var on := (0.5 - here) / (_hardness(b) - here)
				for half: Bank in [bank, part]:
					var tint: Color = HARD_TINT if half.hard else tints[regions[at_a]]
					_add_point(half, Vector2(a).lerp(b, on), at_a, at_b, on, _bank_shade(inner[at_a], tint).lerp(_bank_shade(inner[at_b], tint), on))
					half.seam.append(half.flats.size() - 1)
				ends.append(-1)
			if (field[at_a] > 0.5) != (field[at_b] > 0.5):
				var share := (0.5 - field[at_a]) / (field[at_b] - field[at_a])
				_add_point(bank, Vector2(a).lerp(b, share), at_a, at_b, share, HARD_TINT if bank.hard else tints[regions[at_a]])
				ends.append(mini(at_a, at_b) * 2 + (1 if a.x == b.x else 0))
				if odd_a or odd_b:  # the seam comes out where the outline does
					_add_point(part, Vector2(a).lerp(b, share), at_a, at_b, share, HARD_TINT if part.hard else tints[regions[at_a]])
					for half: Bank in [bank, part]:
						half.seam.append(half.flats.size() - 1)
		if bank.flats.size() < 3:
			continue
		var centre := Vector2.ZERO
		for point in bank.flats:
			centre += point / bank.flats.size()
		bank.spot = centre
		for i in bank.flats.size():
			var j := (i + 1) % bank.flats.size()
			var out := bank.flats[i].direction_to(bank.flats[j]).orthogonal()
			if ends[i] < 0 or ends[j] < 0:
				continue
			starts[ends[i]] = [bank, bank.faces.size()]
			bank.faces.append(PackedInt32Array([i, j, ends[i], ends[j]]))
			bank.outs.append(out if out.dot(bank.flats[i] - centre) > 0.0 else -out)
			bank.ends.append(Vector2.ZERO)
			bank.spot = (bank.flats[i] + bank.flats[j]) / 2.0
		if part != null and part.flats.size() > 2:
			part.spot = bank.spot
			bank.beside = part
		made[cell] = bank
	_look_round_corners(made, cells, anew or closed)
	if closed:  # painted like the open ones, wherever both have the same face
		for name: int in starts:
			starts[name][0].ends[starts[name][1]] = _painted.get(name, Vector2(0, 0.13))
	elif anew:
		_go_on_painting(starts)
	else:
		_measure_outlines(starts)
	return made


## On which floor a wall is that looks at this place. Where the light does not reach it goes on as it was before the corner.
func _floor_before(at: Vector2) -> String:
	var tile := Level.tile_of(at)
	if _is_lit(tile) and world.level.tile_at(tile) != Level.WALL:
		return world.level.floor_near(tile)
	if _dark_ends.has(tile):
		return _dark_ends[tile]
	var least := INF
	var nearest := tile
	for y in range(-3, 4):
		for x in range(-3, 4):
			var there := tile + Vector2i(x, y)
			var far := (Level.middle(there) - at).length_squared()
			if far < least and world.level.inside(there) and _is_lit(there) and world.level.tile_at(there) != Level.WALL:
				least = far
				nearest = there
	_dark_ends[tile] = world.level.floor_near(nearest)
	return _dark_ends[tile]


## A piece of wall in a house: straight, and a corner is a corner. Null where there is none, or nothing but the dark. It is cut once for
## every way the light can lie on it; how high it is and its paint come later.
func _house_bank(cell: Vector2i, inner: PackedByteArray) -> Bank:
	var wide: int = world.level.size.x
	var at := cell.y * wide + cell.x
	var rows := [at, at + 1, at + wide + 1, at + wide]
	var deep := [inner[rows[0]], inner[rows[1]], inner[rows[2]], inner[rows[3]]]
	if deep.max() == 0 or deep.min() > 4:
		return null
	var name: int = ((((at << 3) + deep[0] << 3) + deep[1] << 3) + deep[2] << 3) + deep[3]
	if _cut_ones.has(name):
		return _cut_ones[name]
	var bank := Bank.new()
	var ends := PackedInt32Array()  # for points on the outline, the name of the edge they lie on; otherwise -1
	var is_corner := deep.count(0) in [1, 3]
	for i in 4:
		var k := (i + 1) % 4
		var a: Vector2i = cell + CELL[i]
		var b: Vector2i = cell + CELL[k]
		if deep[i] > 0:
			bank.tiles.append(rows[i])
			_add_point(bank, a, rows[i], rows[i], 0.0, _bank_shade(deep[i], HOUSE_TOP))
			ends.append(-1)
		if (deep[i] > 0) != (deep[k] > 0):
			_add_point(bank, Vector2(a).lerp(b, 0.5), rows[i], rows[k], 0.5, HOUSE_TOP)
			ends.append(mini(rows[i], rows[k]) * 2 + (1 if a.x == b.x else 0))
			if is_corner and deep[i] > 0:
				_add_point(bank, Vector2(cell) + Vector2(0.5, 0.5), rows[i], rows[k], 0.5, HOUSE_TOP)
				ends.append(inner.size() * 2 + at)
	var many := bank.flats.size()
	bank.takes = Rect2(bank.flats[0], Vector2.ZERO)
	for point in bank.flats:
		bank.spot += point / many
		bank.takes = bank.takes.expand(point)
	for i in many:
		var j := (i + 1) % many
		var out := bank.flats[i].direction_to(bank.flats[j]).orthogonal()
		if ends[i] < 0 or ends[j] < 0:
			bank.borders.append([i, j, cell + Vector2i(out.round()), HOUSE_LIGHT[maxi(inner[bank.from[i]], inner[bank.from[j]])]])
			continue
		bank.faces.append(PackedInt32Array([i, j, ends[i], ends[j]]))
		bank.outs.append(out)
		bank.ends.append(Vector2.ZERO)
	if not bank.faces.is_empty():
		var last := bank.faces[-1]
		bank.spot = (bank.flats[last[0]] + bank.flats[last[1]]) / 2.0
	_cut_ones[name] = bank
	return bank


## Hard earth beside the other kind, solid all over: cut in two where they meet, so that the seam runs as smoothly as an outline.
func _cut_seam(cell: Vector2i, inner: PackedByteArray, tints: Array) -> Bank:
	var level = world.level
	var wide: int = level.size.x
	var halves: Array[Bank] = [Bank.new(), Bank.new()]
	halves[1].hard = true
	for i in 4:
		var a: Vector2i = cell + CELL[i]
		var b: Vector2i = cell + CELL[(i + 1) % 4]
		var at_a := a.y * wide + a.x
		var at_b := b.y * wide + b.x
		var here := _hardness(a)
		var there := _hardness(b)
		var mine := halves[1 if here > 0.5 else 0]
		_add_point(mine, a, at_a, at_a, 0.0, _bank_shade(inner[at_a], HARD_TINT if mine.hard else tints[level.regions[at_a]]))
		if (here > 0.5) != (there > 0.5):
			var share := (0.5 - here) / (there - here)
			for half in halves:
				var tint: Color = HARD_TINT if half.hard else tints[level.regions[at_a]]
				_add_point(half, Vector2(a).lerp(b, share), at_a, at_b, share, _bank_shade(inner[at_a], tint).lerp(_bank_shade(inner[at_b], tint), share))
				half.seam.append(half.flats.size() - 1)
	for half in halves:
		half.spot = (Vector2(cell) + Vector2.ONE) * TILE
	if halves[1].flats.size() < 3:
		return halves[0]
	halves[0].beside = halves[1]
	return halves[0]


## 1 for hard earth among its own kind, 0 for the other kind among its own.
func _hardness(tile: Vector2i) -> float:
	var level = world.level
	var share := 0.0
	var all := 0.0
	for y in range(-1, 2):
		for x in range(-1, 2):
			var kind: int = level.tile_at(tile + Vector2i(x, y))
			var weight := (2.0 - absi(x)) * (2.0 - absi(y))
			if kind == Level.HARD or kind == Level.WALL:
				all += weight
				share += weight if kind == Level.HARD else 0.0
	share = share / maxf(all, 1.0) + (_scatter(tile) % 100 - 50) * 0.003
	return clampf(share, 0.6, 1.0) if level.tile_at(tile) == Level.HARD else clampf(share, 0.0, 0.4)


## A face has to know where those look that meet it: where all of them turn away from us, the earth ends in the picture. `beside`: what
## was not cut now lies around it, and goes on from there.
func _look_round_corners(made: Dictionary, cells: Array[Vector2i], beside: bool) -> void:
	var meet := {}  # name of an end -> where the faces look that have it
	var all: Array = made.values()
	if beside:
		var cut := {}
		for cell in cells:
			cut[cell] = true
		for cell: Vector2i in made:
			for side: Vector2i in Level.SIDES:
				if not cut.has(cell + side) and banks.has(cell + side):
					cut[cell + side] = true
					all.append(banks[cell + side])
	for bank: Bank in all:
		for k in bank.faces.size():
			for end in [2, 3]:
				var name := bank.faces[k][end]
				if meet.has(name):
					meet[name].append(bank.outs[k])
				else:
					meet[name] = [bank.outs[k]]
	for bank: Bank in made.values():
		for k in bank.faces.size():
			for end in [2, 3]:
				var others: Array = meet[bank.faces[k][end]].duplicate()
				others.erase(bank.outs[k])
				bank.around.append(others)


## Whether the earth ends in the picture at the first end of this face, and at its second.
func _ends_here(bank: Bank, face: int) -> Array[bool]:
	var ends: Array[bool] = [false, false]
	if not bank.around.is_empty():
		for i in 2:
			var others := bank.around[face * 2 + i]
			ends[i] = not others.is_empty()
			for out: Vector2 in others:
				if out.dot(_nearer) > 0.02:
					ends[i] = false
	return ends


## Where the earth ends the shadow at its foot fades out sideways too: [three corners] for each such end.
func _shadow_ends(side: PackedVector2Array, ends: Array) -> Array[PackedVector2Array]:
	var fades: Array[PackedVector2Array] = []
	var aside := Vector2(signf(side[0].x - side[1].x) * FOOT * 0.8, 0)
	if ends[0]:
		fades.append(PackedVector2Array([side[3], side[3] + aside, side[3] + Vector2(0, FOOT)]))
	if ends[1]:
		fades.append(PackedVector2Array([side[2], side[2] - aside, side[2] + Vector2(0, FOOT)]))
	return fades


## The outline runs on into what was not cut: there its paint begins, and runs along the new part.
func _go_on_painting(starts: Dictionary) -> void:
	const PICTURE := 362.0
	var reached := {}
	for link: Array in starts.values():
		reached[link[0].faces[link[1]][3]] = true
	var firsts := starts.keys().filter(func(name): return not reached.has(name)) + starts.keys()
	for first: int in firsts:
		var end := first
		var at: float = _ends_at.get(first, 0.0)
		while starts.has(end):
			var link: Array = starts[end]
			starts.erase(end)
			var bank: Bank = link[0]
			var face := bank.faces[link[1]]
			var long := bank.flats[face[0]].distance_to(bank.flats[face[1]]) / PICTURE
			bank.ends[link[1]] = Vector2(at, at + long)
			bank.tally = bank.hard and _tallies.has(face[2])
			at += long
			end = face[3]
			_ends_at[end] = at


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
	_ends_at.clear()
	_tallies.clear()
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
			_ends_at[link[0].faces[link[1]][3]] = link[0].ends[link[1]].y
		if _in_cave():
			_cut_tally(chain)


## Lines scratched into hard earth, five at a time: at most once on every stretch of it, and only where there is room for all of them.
func _cut_tally(chain: Array) -> void:
	const HALF := 0.11  # of the paint, to either side of its middle
	var room := {}  # which width of the paint -> the faces under its middle; null if one of them is not hard earth
	var ends_here := {}  # and where a stretch ends
	var last := 0
	for link: Array in chain:
		var bank: Bank = link[0]
		var lies := bank.ends[link[1]]
		var which := floori(lies.x)
		last = maxi(last, which)
		if not bank.hard:
			ends_here[which] = true
		if lies.y < which + 0.5 - HALF or lies.x > which + 0.5 + HALF:
			continue
		if not bank.hard or bank.torn:
			room[which] = null
		elif room.get(which, []) != null:
			room[which] = room.get(which, []) + [link]
	var may := true
	for which in last + 1:
		may = may or ends_here.has(which)
		if may and room.get(which) != null:
			may = false
			for link: Array in room[which]:
				link[0].tally = true
				_tallies[link[0].faces[link[1]][2]] = true


func _bank_shade(inner: int, tint: Color) -> Color:
	var light: float = (HOUSE_LIGHT if world.level.straight else [1.0, 0.97, 0.76, 0.4, 0.0, 0.0])[inner]
	return Color(tint * light, 1.0)


## Floors differ a lot in brightness, and the top of a bank has to be clearly darker than its own floor without turning
## into a black hole: so its tint is worked out from the two pictures.
func _earth_tint(region: String) -> Color:
	if world.level.straight:
		return HOUSE_TOP
	var floor_ := _ground_in(region)
	if not earths.has(floor_):
		var light := func(paint: Texture2D) -> float:
			var picture := paint.get_image()
			var sum := 0.0
			for i in 400:
				sum += picture.get_pixel(i * 37 % picture.get_width(), i * 53 % picture.get_height()).get_luminance() / 400.0
			return sum
		var share: float = BANK_SHARE * light.call(_texture(floor_, Content.REGIONS[region].map)) / light.call(_wall_paint("top"))
		earths[floor_] = Color(BANK_COOL * share, 1.0)
	return earths[floor_]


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


## The wall a door or a rope hangs on stays high, whatever lies behind it, or they would hang there on nothing.
func _frames_a_door(tile: Vector2i, eighth: int) -> bool:
	var rope = world.level.behind_ropes.get(tile)
	var jamb = world.level.jambs.get(tile)
	if rope == null and jamb == null:
		return false
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	var nearer := Vector2(lies.x.y, lies.y.y)
	if rope != null:
		return -Vector2(rope[1]).dot(nearer) > 0.02 and _is_lit(rope[0])
	if jamb[0] == _doorway:
		return false
	var gate: Dictionary = world.level.gates[jamb[0]]
	var out := Vector2(gate.along) * (-1.0 if jamb[1] else 1.0)
	return out.dot(nearer) > 0.02 and _is_lit(gate.front if jamb[1] else gate.back)


## A doorway hides nobody as long as he is not in it, so the wall it is in stays high. Only seen from its side the wall would cover it.
func _is_far_passage(tile: Vector2i, eighth: int) -> bool:
	var gate: int = world.level.passages.get(tile, _doorway)
	if gate == _doorway:
		return false
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	return absf(Vector2(world.level.gates[gate].along).dot(Vector2(lies.x.y, lies.y.y))) > 0.02


func _raw_height(eighth: int, tile: Vector2i) -> float:
	var known = _raw_heights[eighth].get(tile)
	if known != null:
		return known
	var raw := 0.0
	var closed := eighth > 7
	var hard: bool = world.level.tile_at(tile) == Level.HARD
	if world.level.straight:
		raw = _house_height(eighth, tile)
		if raw > 12.0 and not _frames_a_door(tile, eighth) and not _is_long(eighth, tile):
			raw = 12.0
	elif hard or _is_earth(tile, closed):
		raw = HARD_TALL if hard else 74.0
		for behind: Vector2i in BEHIND[eighth % 2]:
			for quarter in eighth % 8 / 2:
				behind = Vector2i(behind.y, -behind.x)
			if world.level.inside(tile + behind) and not _is_earth(tile + behind, closed) and world.level.tile_at(tile + behind) != Level.HARD:
				raw = HARD_LOW if hard else 24.0
			elif not world.level.inside(tile - behind * 2):  # the last earth before the dark: tall, it would not reach down to it
				raw = HARD_LOW if hard else 24.0
		raw += _scatter(tile) % (5 if hard else 19)
	_raw_heights[eighth][tile] = raw
	return raw


## Whether a tall wall of a house goes on for three tiles this way or that. What is left of one between two openings would stand there like a
## chimney.
func _is_long(eighth: int, tile: Vector2i) -> bool:
	for along: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
		var many := 1
		for side: int in [1, -1]:
			for i in range(1, 3):
				if _house_height(eighth, tile + along * i * side) <= 12.0:
					break
				many += 1
		if many > 2:
			return true
	return false


## The same in a house: low before a lit floor, and tall everywhere else.
func _house_height(eighth: int, tile: Vector2i) -> float:
	var known = _raw_heights[eighth + 8].get(tile)  # nothing is hidden in a house, so their place is free
	if known == null:
		known = _work_out_height(eighth, tile)
		_raw_heights[eighth + 8][tile] = known
	return known


func _work_out_height(eighth: int, tile: Vector2i) -> float:
	var wide: int = world.level.size.x
	if not world.level.inside(tile):
		return LOOKS[world.level.kind].tall
	if _inner[tile.y * wide + tile.x] == 0:
		return 0.0
	if _frames_a_door(tile, eighth):
		return LOOKS[world.level.kind].tall
	var all := Rect2i(Vector2i.ZERO, world.level.size)
	for behind: Vector2i in BEHIND_FAR[eighth % 2]:
		for quarter in eighth / 2:
			behind = Vector2i(behind.y, -behind.x)
		var to := tile + behind
		if world.level.passages.has(to) and _is_far_passage(to, eighth):
			continue
		if all.has_point(to) and _inner[to.y * wide + to.x] == 0 or not all.has_point(tile - behind * 2):
			return 12.0
	return LOOKS[world.level.kind].tall

func _bank_heights(bank: Bank, eighth: int) -> PackedFloat32Array:
	if not bank.heights.has(eighth):
		var tall := PackedFloat32Array()
		if not bank.tiles.is_empty():
			var wide: int = world.level.size.x
			var least := INF
			for tile in bank.tiles:
				least = minf(least, _raw_height(eighth, Vector2i(tile % wide, tile / wide)))
			tall.resize(bank.flats.size())
			tall.fill(least + _foot_of(bank))
			bank.heights[eighth] = tall
			return tall
		var known := eighth + 8 if bank.closed else eighth
		for i in bank.flats.size():
			tall.append(lerpf(_height(known, bank.from[i]), _height(known, bank.to[i]), bank.share[i]))
		bank.heights[eighth] = tall
	return bank.heights[eighth]


## What a piece of wall in a house stands on: the highest floor beside it, and beside a staircase the highest step before it. Otherwise
## its upper edge would lie below its foot there.
func _foot_of(bank: Bank) -> float:
	var most := -INF
	for row in bank.tiles:
		most = maxf(most, stands[row])
	for k in bank.faces.size():
		var from := bank.flats[bank.faces[k][0]]
		var to := bank.flats[bank.faces[k][1]]
		var before := bank.outs[k] * 4.0
		most = maxf(most, maxf(lift_at(from + before), lift_at(to + before)))
		var along := from.direction_to(to)
		if absf(lift_at((from + to) / 2.0 - along + before) - lift_at((from + to) / 2.0 + along + before)) > 4.0:
			bank.broken[k] = true
	return most if most > -INF else 0.0


## Where the outline of a bank meets the floor.
func _feet_of(bank: Bank) -> PackedVector2Array:
	var feet := laid * bank.flats
	if not stands.is_empty() and not bank.faces.is_empty():
		var facing := {}
		for k in bank.faces.size():
			for i in 2:
				facing[bank.faces[k][i]] = bank.outs[k]
		for i in feet.size():
			feet[i].y -= lift_at(bank.flats[i] + (facing[i] * 4.0 if facing.has(i) else Vector2.ZERO))
	return feet


## A face runs from the middle of one tile to that of the next. Where the floor before it is higher from one tile to the next, its foot does
## not climb: it is cut in two there. Returns the pieces: [how far along they begin and end, their feet].
func _parts_of(bank: Bank, k: int, feet: PackedVector2Array) -> Array:
	var i := bank.faces[k][0]
	var j := bank.faces[k][1]
	if not bank.broken.has(k):
		return [[0.0, 1.0, feet[i], feet[j]]]
	var half := (feet[j] - feet[i] + Vector2(0, lift_at(bank.flats[j] + bank.outs[k] * 4.0) - lift_at(bank.flats[i] + bank.outs[k] * 4.0))) / 2.0
	return [[0.0, 0.5, feet[i], feet[i] + half], [0.5, 1.0, feet[j] - half, feet[j]]]


## Works out what a bank looks like from here: its top, and those faces that look towards us.
func _lay_bank(bank: Bank) -> void:
	bank.drawn = step
	var tall := _bank_heights(bank, step)
	var feet := _feet_of(bank)
	bank.top = laid * bank.flats
	for i in tall.size():
		bank.top[i].y -= tall[i]
	bank.rims.clear()
	bank.sides.clear()
	var full: float = HARD_PAINT if bank.hard else LOOKS[world.level.kind].tall if world.level.straight else 104.0
	var foot_there := 1.0 if _in_cave() else 0.7  # out in the world one sees a little of the floor through the foot of a wall
	for border in bank.borders:
		var next: Bank = banks.get(border[2])
		var i: int = border[0]
		var j: int = border[1]
		if next == null or border[3] < 0.2 or bank.flats[i].direction_to(bank.flats[j]).orthogonal().dot(_nearer) <= 0.02:
			continue
		var low := _bank_heights(next, step)[0]
		if low < tall[i]:
			var dark := Color(BANK_FACE * 0.5 * border[3], 1.0)
			var foot := [bank.top[j] + Vector2(0, tall[j] - low), bank.top[i] + Vector2(0, tall[i] - low)]
			bank.rims.append(PackedVector2Array([bank.top[i], bank.top[j]]))
			bank.sides.append([PackedVector2Array([bank.top[i], bank.top[j], foot[0], foot[1]]), PackedColorArray([dark, dark, dark, dark]),
				PackedVector2Array([Vector2(0, 0), Vector2(0.06, 0), Vector2(0.06, 0.6), Vector2(0, 0.6)]), PackedVector2Array([foot[1], foot[0], foot[0], foot[1]]), border[3] * border[3], _storeys.keys().find(_floor_before((bank.flats[i] + bank.flats[j]) / 2.0)), Vector2(0, -3), Vector2(0, -3), [false, false]])
	if bank.seam.size() == 2:
		bank.rims.append(PackedVector2Array([bank.top[bank.seam[0]], bank.top[bank.seam[1]]]))
	for k in bank.faces.size():
		var i := bank.faces[k][0]
		var j := bank.faces[k][1]
		bank.rims.append(PackedVector2Array([bank.top[i], bank.top[j]]))
		var out := bank.outs[k]
		if out.dot(_nearer) <= 0.02:
			continue
		var light := clampf(0.8 - laid.basis_xform(out).x * 0.22, 0.5, 1.0)
		var bright := Color(BANK_FACE * light, 1.0)
		var rise := Vector2(0, -3)  # how far the bright line lies in from the edge
		if world.level.straight:  # along the joint to the next piece: straight up it would end on that one, which may be drawn later
			var edge := bank.top[j] - bank.top[i]
			var inward := laid.basis_xform(-out)
			rise = inward * edge.cross(rise) / edge.cross(inward)
		for part: Array in _parts_of(bank, k, feet):
			var from := bank.top[i].lerp(bank.top[j], part[0])
			var to := bank.top[i].lerp(bank.top[j], part[1])
			var begins := lerpf(bank.ends[k].x, bank.ends[k].y, part[0])
			var goes_to := lerpf(bank.ends[k].x, bank.ends[k].y, part[1])
			bank.sides.append([PackedVector2Array([from, to, part[3], part[2]]), PackedColorArray([bright, bright, Color(bright * 0.7, foot_there), Color(bright * 0.7, foot_there)]),
				PackedVector2Array([Vector2(begins, 0), Vector2(goes_to, 0), Vector2(goes_to, minf((part[3].y - to.y) / full, 1.0)), Vector2(begins, minf((part[2].y - from.y) / full, 1.0))]),
				PackedVector2Array([part[2], part[3], part[3] + Vector2(0, FOOT), part[2] + Vector2(0, FOOT)]), 1.0, bank.storeys[k] if world.level.straight else 0,
				rise if part[0] > 0.0 or not _is_corner(bank, k, i) else Vector2(0, -3), rise if part[1] < 1.0 or not _is_corner(bank, k, j) else Vector2(0, -3), _ends_here(bank, k)])


## Whether two faces of a piece of wall meet at this point of it.
func _is_corner(bank: Bank, face: int, point: int) -> bool:
	for k in bank.faces.size():
		if k != face and (bank.flats[bank.faces[k][0]].is_equal_approx(bank.flats[point]) or bank.flats[bank.faces[k][1]].is_equal_approx(bank.flats[point])):
			return true
	return false


func _draw_bank(bank: Bank) -> void:
	if way != 0:
		_draw_turning(bank)
		return
	if bank.clear == 0.0:
		if not bank.meshes.has(step) and (_to_build > 0 or bank.parts.has(step) or not _covers(bank).is_empty()):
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
	if bank.beside != null:
		_draw_bank(bank.beside)
	for side in bank.sides:
		draw_primitive(side[3], [Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)], [])
		for fade in _shadow_ends(side[0], side[8]):
			draw_primitive(fade, [Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)], [])
		draw_primitive(side[0], side[1] if there == 1.0 else _faded(side[1], there), side[2], _face_paint(bank, side[5]))
		draw_line(side[0][3], side[0][2], Color(0.07, 0.04, 0.05, 0.55 * there), 3.0)
		for end in 2:
			if side[8][end]:
				draw_line(side[0][end], side[0][3 - end], Color(0.07, 0.04, 0.05, 0.9 * there), 2.5)
	var shades := bank.shades if there == 1.0 else _faded(bank.shades, there)
	if bank.top.size() <= 4:
		draw_primitive(bank.top, shades, bank.paint, _over_paint(bank))
	else:
		draw_polygon(bank.top, shades, bank.paint, _over_paint(bank))
	for rim in bank.rims:
		draw_line(rim[0], rim[1], Color(0.07, 0.04, 0.05, 0.9 * there), 2.5)
	_draw_wires(bank, bank.top)
	for side in bank.sides:  # the edge towards you catches the light
		draw_line(side[0][0] + side[6], side[0][1] + side[7], Color(BANK_RIM, 0.75 * there * side[4]), 2.5)


## The same between two steps of the view. Every bank on the screen comes through here in every frame of a turn, so it
## keeps nothing and draws lines of one colour together.
func _draw_turning(bank: Bank) -> void:
	var here := _bank_heights(bank, step)
	var next := _bank_heights(bank, posmod(step + way, 8))
	var there := 1.0 - bank.clear
	var feet := _feet_of(bank)
	var top := laid * bank.flats
	for i in here.size():
		top[i].y -= lerpf(here[i], next[i], glide)
	var rims := PackedVector2Array()
	var edges := PackedVector2Array()
	var full: float = HARD_PAINT if bank.hard else LOOKS[world.level.kind].tall if world.level.straight else 104.0
	if bank.beside != null:
		_draw_turning(bank.beside)
	for point in bank.seam:
		rims.append(top[point])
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
		var low := Color(bright * 0.7, 1.0 if _in_cave() else 0.7)
		if there < 1.0:
			bright.a = there
			low.a = there
		for part: Array in _parts_of(bank, k, feet):
			var from := top[i].lerp(top[j], part[0])
			var to := top[i].lerp(top[j], part[1])
			var ends := Vector2(lerpf(bank.ends[k].x, bank.ends[k].y, part[0]), lerpf(bank.ends[k].x, bank.ends[k].y, part[1]))
			draw_primitive([part[2], part[3], part[3] + Vector2(0, FOOT), part[2] + Vector2(0, FOOT)], [Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)], [])
			var over := _ends_here(bank, k)
			if over[0] or over[1]:
				for fade in _shadow_ends(PackedVector2Array([from, to, part[3], part[2]]), over):
					draw_primitive(fade, [Color(0.03, 0.02, 0.05, 0.6 * there), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)], [])
			draw_primitive([from, to, part[3], part[2]], [bright, bright, low, low],
				[Vector2(ends.x, 0), Vector2(ends.y, 0), Vector2(ends.y, minf((part[3].y - to.y) / full, 1.0)), Vector2(ends.x, minf((part[2].y - from.y) / full, 1.0))], _face_paint(bank, bank.storeys[k] if world.level.straight else 0))
			draw_line(part[2], part[3], Color(0.07, 0.04, 0.05, 0.55 * there), 3.0)
			if over[0]:
				rims.append_array([from, part[2]])
			if over[1]:
				rims.append_array([to, part[3]])
	var shades := bank.shades if there == 1.0 else _faded(bank.shades, there)
	if top.size() <= 4:
		draw_primitive(top, shades, bank.paint, _over_paint(bank))
	else:
		draw_polygon(top, shades, bank.paint, _over_paint(bank))
	if not rims.is_empty():
		draw_multiline(rims, Color(0.07, 0.04, 0.05, 0.9 * there), 2.5)
	_draw_wires(bank, top)
	if not edges.is_empty():  # the edge towards you catches the light
		draw_multiline(edges, Color(BANK_RIM, 0.75 * there), 2.5)


func _draw_wires(bank: Bank, top: PackedVector2Array) -> void:
	for wire: Array in _wires_of(bank, top) if not _wires.is_empty() else []:
		draw_line(wire[0], wire[1], Color("17100f"), 4.0)
		draw_line(wire[0], wire[1], wire[2], 2.0)


func _wire_name(tile: Vector2i, wall: Vector2i) -> int:
	return (tile.y * world.level.size.x + tile.x) * 4 + (0 if wall.x > 0 else 1 if wall.x < 0 else 2 if wall.y > 0 else 3)


## The wire of every bell rope runs along the walls to the bell over its door, the shortest way, over doorways and round corners.
func _lay_wires() -> void:
	_wires.clear()
	if not world.level.straight:
		return
	var level = world.level
	var is_open := func(tile: Vector2i) -> bool: return level.passages.has(tile) or level.tile_at(tile) not in [Level.WALL, Level.SHUT]
	for rope: Dictionary in level.ropes:
		var gate: Dictionary = level.gates[rope.gate]
		var along := Vector2(gate.along)
		var out: Vector2i = -gate.along if along.dot(Level.middle(rope.tile) - Level.middle(gate.tiles[0])) < 0.0 else gate.along
		var foot := _door_foot(gate, Vector2(out))
		var first := [rope.tile, rope.wall, 0]
		var came := {_wire_name(rope.tile, rope.wall): null}
		var next := [first]
		var end = null
		while not next.is_empty() and end == null:
			var later := []
			for one: Array in next:
				var tile: Vector2i = one[0]
				var wall: Vector2i = one[1]
				if wall == -out and (Level.middle(tile) + Vector2(wall) * Level.TILE * 0.5).distance_to(foot) < 0.8 * Level.TILE:
					end = one
					break
				for way: Vector2i in [Vector2i(wall.y, wall.x), -Vector2i(wall.y, wall.x)]:
					var on := [tile + way, wall, 0]
					if not is_open.call(tile + way):  # into a corner
						on = [tile, way, 0]
					elif is_open.call(tile + way + wall):
						if one[2] == 0 and not is_open.call(tile + wall):  # round one ...
							var round_it := [tile + way + wall, -way, 0]
							if not came.has(_wire_name(round_it[0], round_it[1])):
								came[_wire_name(round_it[0], round_it[1])] = one
								later.append(round_it)
						on[2] = one[2] + 1  # ... or over a doorway
						if on[2] > 5:
							continue
					var name := _wire_name(on[0], on[1])
					if not came.has(name):
						came[name] = one
						later.append(on)
			next = later
		if end == null:
			continue
		var takes := []
		var middles := []  # of the pieces of wall it runs along
		while end != null:
			takes.append(_wire_name(end[0], end[1]))
			middles.append(Level.middle(end[0]) + Vector2(end[1]) * Level.TILE * 0.5)
			end = came[takes[-1]]
		var lane := 0
		while takes.any(func(name): return _wires.get(name, []).any(func(other): return other[1] == lane)):
			lane += 1
		for k in takes.size():
			var name: int = takes[k]
			if not _wires.has(name):
				_wires[name] = []
			var ends := []  # [where it ends, which way it goes from there]
			if k == 0 and takes.size() > 1:
				ends.append([foot, middles[1] - foot])
			if k == takes.size() - 1 and k > 0:
				ends.append([middles[k], middles[k - 1] - middles[k]])
			_wires[name].append([ROPES[rope.colour], lane, ends])


## The pieces of wire on a piece of wall: [from, to, colour]. Along its face, or on top of it where that looks away from us or is low.
func _wires_of(bank: Bank, top: PackedVector2Array) -> Array:
	var found := []
	if _wires.is_empty() or bank.tiles.is_empty():
		return found
	var feet := PackedVector2Array()
	for k in bank.faces.size():
		var out := bank.outs[k]
		var i := bank.faces[k][0]
		var j := bank.faces[k][1]
		for half in 2:  # a face runs from the middle of one tile to that of the next
			var spot := bank.flats[i].lerp(bank.flats[j], 0.25 + 0.5 * half) + out * 4.0
			for wire: Array in _wires.get(_wire_name(Level.tile_of(spot), -Vector2i(out.round())), []):
				if feet.is_empty():
					feet = _feet_of(bank)
				var ends := []
				var shares := [0.5 * half, 0.5 + 0.5 * half]
				for stop: Array in wire[2]:
					var from: float = (bank.flats[i].lerp(bank.flats[j], shares[0]) - stop[0]).dot(stop[1])
					var to: float = (bank.flats[i].lerp(bank.flats[j], shares[1]) - stop[0]).dot(stop[1])
					if from <= 0.0 and to <= 0.0:
						shares = []
						break
					if from < 0.0:
						shares[0] = lerpf(shares[0], shares[1], from / (from - to))
					elif to < 0.0:
						shares[1] = lerpf(shares[1], shares[0], to / (to - from))
				if shares.is_empty():
					continue
				for share: float in shares:
					var at := top[i].lerp(top[j], share)
					var tall := feet[i].lerp(feet[j], share).y - at.y
					if out.dot(_nearer) > 0.02 and tall > 60.0:
						at.y += maxf(tall - WIRE * TILE, 5.0) + wire[1] * 5.0
					else:
						at -= laid.basis_xform(out) * (4.0 + wire[1] * 6.0)
					ends.append(at)
				found.append([ends[0], ends[1], wire[0]])
	return found


## Puts the banks into strips for one step of the view: rows as deep as a tile, from the back to the front, cut into
## lengths. Those over hidden places stay alone, because they come and go with every turn. A sealed room opens once: it
## has strips of its own, for before and after.
func _cut_strips(eighth: int) -> void:
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	var nearer := Vector2(lies.x.y, lies.y.y) * 2.0
	var by_place := {}
	var mends := _in_cave()  # nowhere else is the earth dug away
	if mends:
		_strip_of[eighth] = {}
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
		var at := lies * bank.spot - Vector2(0, lift_at(bank.spot))
		var place := [_row_of(depth), floori(at.x / 800.0), one[2], one[3]]
		var strip: Strip = by_place.get(place)
		if strip == null:
			strip = Strip.new()
			strip.row = place[0]
			strip.owner = one[2]
			strip.lid = one[3]
			strip.spots = Rect2(at, Vector2.ZERO)
			by_place[place] = strip
		if mends:
			_strip_of[eighth][one[0]] = strip
		strip.banks.append(bank)
		strip.low = minf(strip.low, depth)
		strip.high = maxf(strip.high, depth)
		strip.spots = strip.spots.expand(at)
	for strip: Strip in by_place.values():
		strip.banks.sort_custom(func(a, b): return a.spot.dot(nearer) < b.spot.dot(nearer))
		strip.from = strip.low - 0.01
	_strips[eighth] = by_place.values()


func _cut_up(strip: Strip, at: Array, sent: Dictionary) -> void:
	strip.cut_at = at
	strip.sent = sent
	strip.pieces.clear()
	var next := 0
	for bank in strip.banks:
		var depth := _depth(bank.spot)
		if sent.has(bank):
			continue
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
	for bank: Bank in sent:
		var piece := Strip.new()
		piece.row = strip.row
		piece.from = sent[bank]
		piece.spots = Rect2(iso(bank.spot), Vector2.ZERO)
		piece.banks.append(bank)
		strip.pieces.append(piece)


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
	if depth < strip.low - 0.1 or depth > strip.high + 0.1 or strip.apart == _frame:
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
	if bank.beside != null:
		_build_parts(bank.beside)
		points.append_array(bank.beside.parts[step][0])
		shades.append_array(bank.beside.parts[step][1])
		paint.append_array(bank.beside.parts[step][2])
	var side_lies: Rect2i = PAINT_TORN if bank.torn else PAINT_TALLY if bank.tally else PAINT_HARD_SIDE if bank.hard else PAINT_SIDE
	var top_lies := PAINT_HARD_TOP if bank.hard else PAINT_TOP
	for side in bank.sides:
		plain.call(side[3], Color(0.03, 0.02, 0.05, 0.6), Color(0.03, 0.02, 0.05, 0.0))
		for fade in _shadow_ends(side[0], side[8]):
			var white := Vector2(6, PAINT_WHITE + 6)
			add.call(fade, PackedColorArray([Color(0.03, 0.02, 0.05, 0.6), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)]), PackedVector2Array([white, white, white]))
		if world.level.straight:
			side_lies = PAINT_FLOORS[side[5]]
		var whole := floorf(minf(side[2][0].x, side[2][1].x))
		add.call(side[0], side[1], Transform2D(0.0, Vector2(side_lies.size), 0.0, Vector2(side_lies.position) - Vector2(whole * side_lies.size.x, 0)) * side[2])
		line.call(side[0][3], side[0][2], Color(0.07, 0.04, 0.05, 0.55), 3.0)
		for end in 2:
			if side[8][end]:
				line.call(side[0][end], side[0][3 - end], Color(0.07, 0.04, 0.05, 0.9), 2.5)
	var least := bank.paint[0]
	for spot in bank.paint:
		least = least.min(spot)
	add.call(bank.top, bank.shades, Transform2D(0.0, Vector2(top_lies.size), 0.0, Vector2(top_lies.position) - least.floor() * Vector2(top_lies.size)) * bank.paint)
	for rim in bank.rims:
		line.call(rim[0], rim[1], Color(0.07, 0.04, 0.05, 0.9), 2.5)
	for wire: Array in _wires_of(bank, bank.top):
		line.call(wire[0], wire[1], Color("17100f"), 4.0)
		line.call(wire[0], wire[1], wire[2], 2.0)
	for side in bank.sides:
		line.call(side[0][0] + side[6], side[0][1] + side[7], Color(BANK_RIM, 0.75 * side[4]), 2.5)
	if not bank.tiles.is_empty():
		var before := _covers(bank)
		if not before.is_empty():
			var left := _cut_out(points, shades, paint, before)
			points = left[0]
			shades = left[1]
			paint = left[2]
			if points.is_empty():
				for i in 3:
					points.append(laid * bank.spot)
					shades.append(Color.TRANSPARENT)
					paint.append(Vector2.ZERO)
	var box := Rect2(points[0], Vector2.ZERO)
	for point in points:
		box = box.expand(point)
	bank.parts[step] = [points, shades, paint, box]


## What hides some of a piece of wall in a house, see below. Worked out once for every step of the view.
func _covers(bank: Bank) -> Array[PackedVector2Array]:
	if not bank.covers.has(step):
		var low := INF
		for row in bank.tiles:
			low = minf(low, stands[row])
		var none: Array[PackedVector2Array] = []
		var tile := Level.tile_of(bank.spot)
		bank.covers[step] = _floors_before(bank.spot, low) if not bank.tiles.is_empty() and low + 4.0 < _around[tile.y * stands_wide + tile.x] else none
	return bank.covers[step]


## How high the highest floor within three tiles of every tile lies.
func _look_around() -> void:
	var level = world.level
	var wide: int = level.size.x
	var high: int = level.size.y
	_around = level.heights.duplicate()
	for row in _around.size():
		_around[row] = _around[row] * STOREY if level.tiles[row] != Level.WALL else -INF
	for pair: Array in [[1, wide, high, wide], [wide, high, wide, 1]]:  # along the rows, then down the columns
		var last := _around.duplicate()
		for line in pair[2]:
			for i in pair[1]:
				var at: int = line * pair[3] + i * pair[0]
				var most := last[at]
				for k in range(maxi(i - 3, 0), mini(i + 4, pair[1])):
					most = maxf(most, last[at + (k - i) * pair[0]])
				_around[at] = most


## Those tiles of a higher floor that may lie before a wall which stands lower and further back, as they are on the screen.
func _floors_before(spot: Vector2, low: float) -> Array[PackedVector2Array]:
	var found: Array[PackedVector2Array] = []
	var tile := Level.tile_of(spot)
	for y in range(maxi(tile.y - 3, 0), mini(tile.y + 4, stands.size() / stands_wide)):
		for x in range(maxi(tile.x - 3, 0), mini(tile.x + 4, stands_wide)):
			var row := y * stands_wide + x
			if stands[row] < low + 4.0 or _inner[row] > 0:
				continue
			var middle := Vector2(x + 0.5, y + 0.5) * TILE
			if (middle - spot).dot(_nearer) <= 1.0:
				continue
			var corners := PackedVector2Array()
			for corner: Vector2 in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0.5, 0.5), Vector2(-0.5, 0.5)]:
				corners.append(laid * (middle + corner * TILE * 1.01) - Vector2(0, lift_at(middle + corner * TILE * 0.99)))
			found.append(corners)
	return found


## What is left of a list of triangles once these shapes are taken out of it.
static func _cut_out(points: PackedVector2Array, shades: PackedColorArray, paint: PackedVector2Array, shapes: Array[PackedVector2Array]) -> Array:
	var left := [PackedVector2Array(), PackedColorArray(), PackedVector2Array()]
	for at in range(0, points.size(), 3):
		var a := points[at]
		var b := points[at + 1] - a
		var c := points[at + 2] - a
		var twice := b.cross(c)
		if absf(twice) < 0.01:
			continue
		var pieces: Array[PackedVector2Array] = [points.slice(at, at + 3)]
		var box := Rect2(a, Vector2.ZERO).expand(points[at + 1]).expand(points[at + 2])
		var whole := true
		for shape in shapes:
			if not Rect2(shape[0], Vector2.ZERO).expand(shape[1]).expand(shape[2]).expand(shape[3]).intersects(box):
				continue
			var next: Array[PackedVector2Array] = []
			for piece in pieces:
				next.append_array(Geometry2D.clip_polygons(piece, shape))
			pieces = next
			whole = false
		if whole:
			left[0].append_array(points.slice(at, at + 3))
			left[1].append_array(shades.slice(at, at + 3))
			left[2].append_array(paint.slice(at, at + 3))
			continue
		for piece in pieces:
			for i in Geometry2D.triangulate_polygon(piece):
				var to := piece[i] - a
				var u := to.cross(c) / twice
				var v := b.cross(to) / twice
				left[0].append(piece[i])
				left[1].append(shades[at] * (1.0 - u - v) + shades[at + 1] * u + shades[at + 2] * v)
				left[2].append(paint[at] * (1.0 - u - v) + paint[at + 1] * u + paint[at + 2] * v)
	return left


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
	var hard: bool = _in_cave()
	var mixed := Image.create_empty(PAINT_TOP.size.x + 256, PAINT_TALLY.end.y + 2 if hard else PAINT_WHITE + 12, false, Image.FORMAT_RGBA8)
	var pictures := [[_wall_paint("top"), PAINT_TOP, Vector2i(256, 128)], [_wall_paint("side"), PAINT_SIDE, Vector2i(256, 2)]]
	if world.level.straight:
		for i in range(1, _storeys.size()):
			pictures.append([_storeys.values()[i], PAINT_FLOORS[i], Vector2i(256, 2)])
	elif hard:
		pictures.append_array([[_hard_paint("top"), PAINT_HARD_TOP, Vector2i(256, 128)], [_hard_paint("side"), PAINT_HARD_SIDE, Vector2i(256, 2)], [_hard_paint("torn"), PAINT_TORN, Vector2i(256, 2)], [_hard_paint("tally"), PAINT_TALLY, Vector2i(256, 2)]])
	for pair: Array in pictures:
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


func _in_cave() -> bool:
	return world.level is DungeonLevel


static var _plain: Texture2D


static func _plain_paint() -> Texture2D:
	if _plain == null:
		var white := Image.create_empty(8, 8, false, Image.FORMAT_RGBA8)
		white.fill(Color.WHITE)
		_plain = ImageTexture.create_from_image(white)
	return _plain


## The walls of a dungeon have a paint of their own, if there is one.
func _wall_paint(part: String, storey := "") -> Texture2D:
	if _in_cave():
		if LOOKS[world.level.kind][part] == "":
			return _plain_paint()
		var own: String = "res://art/dungeon/%s.png" % (LOOKS[world.level.kind][part] + ("_" + storey if storey != "" else ""))
		if ResourceLoader.exists(own):
			return load(own)
	return _texture("cliff_" + part, Color("5b4234") if part == "side" else Color("3c2f2a"))


func _hard_paint(part: String) -> Texture2D:
	if not textures.has("hard_" + part):
		textures["hard_" + part] = load("res://art/dungeon/hard_%s.png" % part) if part != "tally" else _paint_tally()
	return textures["hard_" + part]


## The side of hard earth with the lines in the middle of it, a little above half its height.
func _paint_tally() -> Texture2D:
	var side: Image = _hard_paint("side").get_image()
	var lines: Image = load("res://art/dungeon/hard_scrapes.png").get_image()
	side.convert(Image.FORMAT_RGBA8)
	lines.convert(Image.FORMAT_RGBA8)
	lines.resize(195, 144)
	side.clear_mipmaps()
	side.blend_rect(lines, Rect2i(Vector2i.ZERO, lines.get_size()), Vector2i(512 - 97, 98 - 72))
	return ImageTexture.create_from_image(side)


func _face_paint(bank: Bank, storey: int) -> Texture2D:
	if world.level.straight:
		return _storeys.values()[storey]
	return _hard_paint("torn" if bank.torn else "tally" if bank.tally else "side") if bank.hard else _side_paint


func _over_paint(bank: Bank) -> Texture2D:
	return _hard_paint("top") if bank.hard else _top_paint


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
	return index >= 0 and shut[index] > 0.5 or not _is_seen(Level.tile_of(at))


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
	area = area.intersection(_within())
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var tile := Vector2i(x, y)
			var roll := _scatter(tile)
			var at := Level.middle(tile) + Vector2(roll % 41 - 20, roll % 37 - 18)
			if roll % 9 < 2 and _is_lit(tile) and world.level.tile_at(tile) == Level.FLOOR and world.level.depth_at(world.level.ponds, at) < 0.3:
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
	lantern.energy = move_toward(lantern.energy, 0.6 if _pull_time() >= 0.0 else 0.55 if player.lying else (CAVE_LAMP if _in_cave() else LAMP)[1], delta * 2.0)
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
	Model.fetch(["crack", "grab_" + Content.STRATA[world.progress.strata + 1].boss])
	for id: String in ["crack", "grab_" + Content.STRATA[world.progress.strata + 1].boss]:
		if sheets.has(id) or not art.characters.has(id) or Model.has(id):
			continue
		var files := _files(art.characters[id]).map(_page)
		for file: String in files:  # one step a frame, so that none of them is felt
			if not fetched.has(file):
				Beside.read(file)
				fetched[file] = null
				return
			if fetched[file] == null:
				if Beside.is_read(file):
					fetched[file] = Beside.take(file)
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
	if _before_for != [turn, world.level.straight]:
		_before_for = [turn, world.level.straight]
		_trees_before.clear()
		_before.clear()  # tiles that lie before another, as seen from here
		for y in range(-4, 5):
			for x in range(-4, 5):
				var gap := laid.basis_xform(Vector2(x, y) * TILE)
				if gap.y > -36.0 and gap.y < 170.0 and absf(gap.x) < (190.0 if world.level.straight else 130.0):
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
			if gap.y > -2.0 and gap.y < prop.anchor[1] * ART_SCALE * (0.45 if wall[1] == "bed" and spot != player else 1.0) and absf(gap.x) < prop.size[0] * ART_SCALE * 0.4 + 14.0:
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
	if world.level.straight:
		_light_rooms(false)
	elif not world.level.fresh.is_empty():
		var tiles: Array[Vector2i] = world.level.fresh.duplicate()
		world.level.fresh.clear()
		dug(tiles)
	for body in world.enemies + [world.player]:
		_follow(body, delta)
	if world.level.straight and world.level.pans.size() > 1 and world.dungeon != null and world.dungeon.get("tilt") != null:
		_tip_pans(world.dungeon.tilt)
		var both: Dictionary = world.dungeon.scale() if world.dungeon.has_method("scale") else {}
		_needles.more = world.dungeon.tilt  # as the pans hang
		_needles.lie = Vector3i(both.get("yours", 0), both.get("his", 0), both.get("of", 0))
		_needles.shakes = 0.1 * both.get("near", 0.0) * sin(world.time * 41.0)  # with his pan
		var apart: float = iso(world.dungeon.pan(1).get_center()).x - iso(world.dungeon.pan(0).get_center()).x
		if absf(apart) > TILE or not _needles.has("side"):  # you are on the side of the face where your pan hangs
			_needles.side = -signf(apart) if apart != 0.0 else -1.0
		_scale_shows = move_toward(_scale_shows, 0.16 if world.dungeon.won else 1.0, delta)
	his_floor = lift_at(world.player.position)
	for thing: Dictionary in world.piles + world.allies:
		thing.was = thing.get("now", thing.pos)
		thing.now = thing.pos
	_follow_perkins(delta)
	effects.follow(delta)


## `tilt` of the rules, for one side of the scale. His trembles, the closer he is to falling the more.
func _tilts(side: float) -> float:
	var tilt = world.dungeon.get("tilt")
	if tilt == null:
		return 0.0
	return tilt + (0.15 * world.dungeon.scale().get("near", 0.0) * sin(world.time * 41.0) if side > 0.0 and world.dungeon.has_method("scale") else 0.0)


## The two pans of the Great Scale: the lower one lies a hand's breadth under the floor, the other as much above it.
func _tip_pans(tilt: float) -> void:
	for i in 2:
		tilt = _tilts(1.0 if i == 1 else -1.0)
		var pan: Rect2i = world.level.pans[i]
		var at: float = world.level.height_at(Level.middle(pan.get_center())) * STOREY + PAN_SINKS * tilt * (-1.0 if i == 0 else 1.0)
		if stands[pan.get_center().y * stands_wide + pan.get_center().x] != at:
			for y in range(pan.position.y, pan.end.y):
				for x in range(pan.position.x, pan.end.x):
					stands[y * stands_wide + x] = at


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
	if world.dungeon != null:  # before the marks: no carpet and no pan may hide a warning
		_draw_lying()
	draw_set_transform_matrix(laid)
	_draw_ground_marks()
	draw_set_transform_matrix(Transform2D.IDENTITY)
	if world.dungeon == null:
		_draw_plate_outside()
	if world.dungeon != null:
		for hole: Dictionary in world.dungeon.holes:
			if hole.state == "stirs" and _shows(hole.pos):
				standing.append([_depth(hole.pos) + 12.0, _draw_stirring, hole])
		for post: Dictionary in world.level.posts:
			if not post.whole and _shows(post.pos):
				standing.append([_depth(post.pos), _draw_stand, {"id": "post_broken", "pos": post.pos}])
		if world.level.straight:
			_hang_fronts(standing)
		for stand: Dictionary in world.level.stands + world.dungeon.stands:
			if _shows(stand.pos):
				standing.append([_depth(stand.pos), _draw_stand, stand])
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
			standing.append([_depth(thing.pos) + _before_rock(thing), _draw_thing, thing])
	for thing: Dictionary in world.things:  # its hills show long before the door does
		if thing.kind == "door" and thing.to == "night":
			for hill: Dictionary in _hills(thing.pos):
				if _shows(hill.pos):
					standing.append([_depth(hill.pos), _draw_hill, hill])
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
		standing.append([_depth(_in_view[enemy]) if not _bulges(enemy) else _depth(_nose(enemy)) + Level.TILE, _draw_enemy, enemy])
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
	for cloud in world.clouds if world.level.straight else []:
		if cloud.has("embers") and _shows(cloud.pos):
			standing.append([_depth(cloud.pos) - 12.0, func(lies): _draw_prop("hall_embers%d" % (int(world.time * 5.0 + lies.pos.x) % 2), lies.pos, Color(1, 1, 1, minf(lies.left * 2.0, 1.0))), cloud])
	for enemy in _in_view:
		if enemy.kind == "suet" and not enemy.chain.is_empty():
			standing.append([_depth(enemy.position) + 6.0, _draw_medal, enemy])
	for gourd in world.gourds:
		standing.append([_depth(gourd.to) + 40.0, _draw_gourd, gourd])
	for coat in world.coats:
		standing.append([_depth(coat.pos), _draw_spare_coat, coat])
	if not world.bell.is_empty():
		standing.append([_depth(world.bell.pos), _draw_lure.bind("relic_bell"), world.bell])
	if not _bell_rope.is_empty() and world.time > _bell_rope.seen:
		if world.time - _bell_rope.seen < ROPE_GOES and world.dungeon != null:
			if world.dungeon.delve == null or world.dungeon.delve.mode != "reach":
				_bell_rope.gone = true
				standing.append([_depth(_bell_rope.pos) + (1.0 if _is_before_him() else -1.0), _draw_rope_going.unbind(1), _bell_rope])
		else:
			_bell_rope = {}
	if not _perkins.is_empty():
		var at := _dug_at(_perkins)
		if _shows(at):
			standing.append([_depth(at), _draw_perkins, at])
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
	standing.append([_depth(_shown(world.player)) + _before_door(_shown(world.player)), _draw_player, world.player])
	if not world.player.loads.is_empty() and not world.player.lying:
		standing.append([_depth(_shown(world.player)) + (30.0 if iso(world.player.aim).y > 0.0 else -1.0), _draw_loads, world.player])
	effects.gather(standing)
	_part_strips(standing)
	var next := 0  # what never moves is in order already: it goes in between
	_order = _in_order(standing)
	for item in _order:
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
	if world.level.straight:
		var hung := _hang_behind(standing)
		var early := _early.duplicate() if way == 0 else {}
		var many := standing.size() if way == 0 else 1000000
		for item: Array in _fixed:
			standing.append(item.duplicate())
		_send_back(standing, early, many, hung)
		if way != 0:
			for item in standing:
				if item[2] is Bank and early.has(item[2]):
					item[0] = early[item[2]]
			return
		for bank: Bank in early:
			var strip: Strip = _strip_with.get(bank)
			if strip != null and strip.apart != _frame and early[bank] < _early.get(bank, INF):
				strip.apart = _frame
				for other in strip.banks:
					standing.append([early.get(other, _depth(other.spot)), _draw_bank, other])
	if way != 0:
		return
	for i in standing.size():
		var item: Array = standing[i]
		for strip: Strip in _strip_rows.get(_row_of(item[0]), []):
			if strip.apart != _frame and _is_among(strip, item[0], _room_of(item[2])):
				strip.apart = _frame
				for bank in strip.banks:
					standing.append([_depth(bank.spot), _draw_bank, bank])


## In which row of strips something lies. In houses nearly everything stands right between two of them, and no two sums end on the same digit.
static func _row_of(depth: float) -> int:
	return floori((depth + 0.5) / TILE)


## Two strips of one row begin equally far away. Where a piece of the first hides one of the other, the first is cut there, so that this
## end of it comes after the other.
func _cut_beside(strip: Strip, other: Strip, cuts: Dictionary) -> void:
	for bank in strip.banks:
		var at := iso(bank.spot)
		if not other.spots.grow(100.0).has_point(at):  # some are exactly 60 away
			continue
		var depth := _depth(bank.spot)
		for behind in other.banks:
			if _depth(behind.spot) < depth - 1.0 and absf(iso(behind.spot).x - at.x) < 100.0 and _hides(bank).has(behind):
				var list: Array = cuts.get_or_add(strip, [])
				if depth - 0.02 not in list:
					list.append(depth - 0.02)
				break


const ROUNDS := 8  # how often things and walls may send each other back in one picture, see _send_back()


## A piece of wall is as near as its middle. Where a wall runs slantwise over the screen, the next piece of it is nearer than whatever
## stands right before this one, and would be drawn over its side. So whatever stands before a wall sends the pieces it reaches back
## behind itself, and with them goes what they hide. `early` takes the pieces, with the depth they are drawn at.
## Two things at one corner can each stand before the wall that hides the other. No order is right then and the search would never end:
## it stops after ROUNDS, or after as many pieces as the house has, and one side is drawn wrong.
## What the things after the first `many` need is in there already.
func _send_back(standing: Array, early: Dictionary, many: int, hung := {}) -> void:
	var places := []  # [item, where it stands, the pieces of wall before which it stands, those that hide it, the room it takes]
	var sent: Array[Bank] = []
	for i in standing.size():
		var item: Array = standing[i]
		var at := _foot_of_it(item[2])
		if item[2] is Dictionary and item[2].has("wall") and hung.has(item[2].pos) and -item[2].wall.dot(_nearer) > 0.02:  # it lies over the wall along all of its width
			var room := _room_on_wall(item[2])
			for end: float in [-1.0, 0.0, 1.0]:
				var there: Vector2 = item[2].pos - item[2].wall * 4.0 + item[2].wall.orthogonal() * end * _half_of_it(item[2]) * TILE
				var walls_there := _walls_before(there, room)
				if not walls_there.is_empty():
					places.append([item, there, walls_there, [], room])
					if i < many:
						_send_from(places[-1], early, sent)
		elif at != Vector2.INF:
			var near := _walls_by_tile(Level.tile_of(at))
			if not near[0].is_empty() or not near[1].is_empty():
				places.append([item, at, near[0], near[1], _narrow_room_of(item[2], at)])
				if i < many:
					_send_from(places[-1], early, sent)
	var left := banks.size()
	for again in ROUNDS:
		while not sent.is_empty():
			left -= 1
			if left < 0:
				return
			var bank: Bank = sent.pop_back()
			for other in _hides(bank):
				if early.get(other, _depth(other.spot)) > early[bank] - 0.001:
					early[other] = early[bank] - 0.002
					sent.append(other)
		if early.is_empty() or again == ROUNDS - 1:
			return
		for place: Array in places:
			var item: Array = place[0]
			var least: float = item[0]
			for one: Array in place[3]:
				if early.get(one[0], INF) < least and one[1] >= item[0] - 0.1 and one[2].intersects(place[4]) and not _stands_before(place[1], one[0]):
					least = early[one[0]] - 0.002
			if least < item[0]:
				item[0] = least
				_send_from(place, early, sent)
		if sent.is_empty():
			return


## The pieces of wall around that somebody there stands before, however much farther away they are. _walls_by_tile() knows only those that are
## nearer than the tile, and that is not enough for a door that has moved back, see _hang_behind().
func _walls_before(at: Vector2, room: Rect2) -> Array:
	var tile := Level.tile_of(at)
	_walls_by_tile(tile)
	var found := []
	for bank: Bank in _walls_by[-1 - tile.y * stands_wide - tile.x]:
		var box := _box_of(bank)
		if box.intersects(room) and _stands_before(at, bank):
			found.append([bank, _depth(bank.spot), box])
	return found


func _send_from(place: Array, early: Dictionary, sent: Array[Bank]) -> void:
	var from: float = place[0][0]
	for one: Array in place[2]:
		if one[1] >= from - 0.1 and one[2].intersects(place[4]) and early.get(one[0], INF) >= from and _stands_before(place[1], one[0]):
			early[one[0]] = from - 0.002
			sent.append(one[0])


## Whatever hangs on a wall is behind everything that stands on this side of that wall. On a slanting view its nearer end is nearer than whoever
## stands at its farther end, so its own depth is not enough. All parts of one door move together, and _send_back() takes the walls along.
## Gives back which doors had to move.
func _hang_behind(standing: Array) -> Dictionary:
	var moved := {}
	var doors := {}  # where it hangs -> its parts
	var others := []
	for item: Array in standing:
		var what = item[2]
		if what is Dictionary and what.has("wall"):
			if -what.wall.dot(_nearer) > 0.02:
				doors.get_or_add([what.pos, what.wall], []).append(item)
			continue
		var at := _foot_of_it(what)
		if at != Vector2.INF:
			others.append([item, at, _narrow_room_of(what, at).grow(40.0)])
	for door: Array in doors:
		var parts: Array = doors[door]
		var last: float = parts.map(func(part): return part[0]).max()
		var room := _room_on_wall(parts[0][2])
		var least := last
		for other: Array in others:
			if other[0][0] - 0.01 < least and (door[0] - other[1]).dot(door[1]) > 2.0 and other[2].intersects(room):
				least = other[0][0] - 0.01
		if least == last:
			continue
		moved[door[0]] = true
		for part: Array in parts:
			part[0] -= last - least
		for other: Array in others:  # and who is behind the wall stays behind the door
			if other[0][0] >= least and other[0][0] < last and (door[0] - other[1]).dot(door[1]) < -2.0 and other[2].intersects(room):
				other[0][0] = least - 0.01
	return moved


## Half as wide as what hangs there, in tiles.
func _half_of_it(what: Dictionary) -> float:
	if what.has("gate"):
		return what.gate.wide * 0.5
	return flats[what.id].tiles[0] * 0.5 if flats.has(what.get("id", "")) else 1.0


func _room_on_wall(what: Dictionary) -> Rect2:
	var half: Vector2 = what.wall.orthogonal() * (_half_of_it(what) + 0.15) * TILE
	var room := Rect2(iso(what.pos - half), Vector2.ZERO).expand(iso(what.pos + half))
	return room.grow_side(SIDE_TOP, 2.7 * TILE)


## How much of the screen something in a house takes: no more than it needs, or one piece of wall would send the next.
func _narrow_room_of(what, at: Vector2) -> Rect2:
	if what is Array and what[1] is Rect2:
		return what[1]
	if what is Dictionary and what.get("id") is String and art.props.has(what.id):
		var prop: Dictionary = art.props[what.id]
		var size: float = ART_SCALE * what.get("size", 1.0)
		return Rect2(iso(at) - Vector2(prop.anchor[0], prop.anchor[1]) * size, Vector2(prop.size[0], prop.size[1]) * size)
	if what is Node2D and what == world.boss:
		return Rect2(iso(at) - Vector2(150, 230), Vector2(300, 260))
	return Rect2(iso(at) - Vector2(56, 130), Vector2(112, 140))


func _box_of(bank: Bank) -> Rect2:
	if way == 0 and bank.parts.has(step):
		return bank.parts[step][3]
	if way == 0:
		return _outlines(bank, step)[0]
	if bank.boxed == _frame:
		return bank.box
	var tall := maxf(_bank_heights(bank, step)[0], _bank_heights(bank, posmod(step + way, 8))[0])
	var box := Rect2(iso(bank.flats[0]), Vector2.ZERO)
	for point in bank.flats:
		box = box.expand(iso(point)).expand(laid * point - Vector2(0, tall))
	bank.box = box
	bank.boxed = _frame
	return box


## The pieces of wall that are farther away than this one and that it is drawn over. While the view turns: before it, half way, or after it.
func _hides(bank: Bank) -> Array:
	if way == 0:
		return _hides_at(bank, step)
	var depth := _depth(bank.spot)
	return (_hides_at(bank, step) + _hides_at(bank, fposmod(step + way * 0.5, 8.0)) + _hides_at(bank, posmod(step + way, 8))).filter(func(other): return _depth(other.spot) < depth)


func _hides_at(bank: Bank, eighth: float) -> Array:
	if bank.hides.has(eighth):
		return bank.hides[eighth]
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	var nearer := Vector2(lies.x.y, lies.y.y) * 2.0
	var found := []
	var depth := bank.spot.dot(nearer)
	var tile := Level.tile_of(bank.spot)
	var shapes := _outlines(bank, eighth)
	for y in range(-4, 5):
		for x in range(-4, 5):
			var other: Bank = banks.get(tile + Vector2i(x, y))
			if other == null or other.spot.dot(nearer) >= depth:
				continue
			var its := _outlines(other, eighth)
			if its[0].intersects(shapes[0]) and its[1].any(func(shape): return shapes[1].any(func(before): return _overlap(shape, before))):
				found.append(other)
	bank.hides[eighth] = found
	return found


## The room it takes, and its top and those faces that look towards us, as seen from one step of the view.
func _outlines(bank: Bank, eighth: float) -> Array:
	if bank.shapes.has(eighth):
		return bank.shapes[eighth]
	var lies := GROUND * Transform2D(eighth * PI / 4.0, Vector2.ZERO)
	var nearer := Vector2(lies.x.y, lies.y.y) * 2.0
	var tall := _bank_heights(bank, floori(eighth))
	var next := _bank_heights(bank, ceili(eighth) % 8)
	var top := lies * bank.flats
	for i in tall.size():
		top[i].y -= (tall[i] + next[i]) / 2.0
	var shapes := [top]
	var box := Rect2(top[0], Vector2.ZERO)
	for point in top:
		box = box.expand(point)
	for k in bank.faces.size():
		if bank.outs[k].dot(nearer) > 0.02:
			var i := bank.faces[k][0]
			var j := bank.faces[k][1]
			var feet := [lies * bank.flats[j] - Vector2(0, lift_at(bank.flats[j] + bank.outs[k] * 4.0)), lies * bank.flats[i] - Vector2(0, lift_at(bank.flats[i] + bank.outs[k] * 4.0))]
			shapes.append(PackedVector2Array([top[i], top[j], feet[0], feet[1]]))
			box = box.expand(feet[0]).expand(feet[1])
	if eighth == floorf(eighth):  # and the cut where the next piece is lower, see _lay_bank()
		for border in bank.borders:
			var other: Bank = banks.get(border[2])
			var i: int = border[0]
			var j: int = border[1]
			if other == null or border[3] < 0.2 or bank.flats[i].direction_to(bank.flats[j]).orthogonal().dot(nearer) <= 0.02:
				continue
			var low := _bank_heights(other, int(eighth))[0]
			if low < tall[i]:
				shapes.append(PackedVector2Array([top[i], top[j], top[j] + Vector2(0, tall[j] - low), top[i] + Vector2(0, tall[i] - low)]))
				box = box.expand(shapes[-1][2]).expand(shapes[-1][3])
	bank.shapes[eighth] = [box, shapes]
	return bank.shapes[eighth]


static func _overlap(a: PackedVector2Array, b: PackedVector2Array) -> bool:
	for piece in Geometry2D.intersect_polygons(a, b):
		var twice := 0.0
		for i in piece.size():
			twice += (piece[i] - piece[0]).cross(piece[(i + 1) % piece.size()] - piece[0])
		if absf(twice) > 20.0:
			return true
	return false


## The pieces of wall within four tiles that are nearer than this tile: those that somebody there may stand before, and those that may hide
## somebody there. Each with its depth and the room it takes.
func _walls_by_tile(tile: Vector2i) -> Array:
	var name := step * 100000 + tile.y * stands_wide + tile.x
	if way == 0 and _walls_by.has(name):
		return _walls_by[name]
	var before := []
	var behind := []
	var middle := Level.middle(tile)
	var least := _depth(middle) - (absf(_nearer.x) + absf(_nearer.y)) * TILE * 0.5 - 0.1
	var nearest := middle + _nearer.sign() * TILE * 0.5
	var room := Rect2(iso(middle) - Vector2(190, 270), Vector2(380, 310))
	var around := -1 - tile.y * stands_wide - tile.x  # the same list from every side
	if not _walls_by.has(around):
		var all := []
		for y in range(-4, 5):
			for x in range(-4, 5):
				var bank: Bank = banks.get(tile + Vector2i(x, y))
				if bank != null and bank.spot.distance_to(middle) < 4.0 * TILE:
					all.append(bank)
		_walls_by[around] = all
	for bank: Bank in _walls_by[around]:
		var depth := _depth(bank.spot)
		if depth < least:
			continue
		var box := _box_of(bank)
		if not box.intersects(room):
			continue
		if _stands_before(nearest, bank):
			before.append([bank, depth, box])
		if not _stands_before(2.0 * middle - nearest, bank):
			behind.append([bank, depth, box])
	if way == 0:
		_walls_by[name] = [before, behind]
	return [before, behind]


## Whether a piece of wall in a house can hide nothing of what stands here: it lies all on the far side of a line through this spot.
func _stands_before(at: Vector2, bank: Bank) -> bool:
	if bank.tiles.size() == 3:  # the corner of a room: before both of its walls
		var looks := false
		for k in bank.faces.size():
			if bank.outs[k].dot(_nearer) > 0.02:
				looks = true
				if (at - bank.flats[bank.faces[k][0]]).dot(bank.outs[k]) < -1.0:
					return false
		if looks:
			return true
	return _nearer.x > 0.02 and at.x >= bank.takes.end.x - 1.0 or _nearer.x < -0.02 and at.x <= bank.takes.position.x + 1.0 \
		or _nearer.y > 0.02 and at.y >= bank.takes.end.y - 1.0 or _nearer.y < -0.02 and at.y <= bank.takes.position.y + 1.0


## Where whatever is drawn stands on the ground, or INF if it does not stand anywhere.
func _foot_of_it(what) -> Vector2:
	if what is Vector2:
		return what
	if what is Dictionary:
		if what.has("pos"):
			return _dug_at(what)
		if what.has("hook"):
			return what.hook
		if what.has("a"):
			return (what.a + what.b) / 2.0
	elif what is Node2D:
		return _shown(what)
	elif what is Array:  # something of a house that never moves, or smoke
		return what[0] if what[0] is Vector2 else what[1] if what[1] is Vector2 else what[3] if what.size() > 3 else Vector2.INF
	return Vector2.INF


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
	elif what is Array and what[1] is Rect2:
		return what[1]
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
		if window.has_point(iso(wall[0])) and not (wall[2] == Level.TREE and _is_covered(wall[0])):
			# The clue to a sealed room stands in front of the earth around it, but not in front of whoever stands before it.
			var out: float = 0.0 if wall[4] == Vector2.ZERO else 60.0 if wall[4].dot(_nearer) > -0.3 else 24.0
			standing.append([_depth(wall[0]) + out, _draw_wall, wall])
	if way != 0:
		_gather_banks(standing, window if stands.is_empty() else window.grow(STOREY))
		if world.level.straight:
			_fixed = standing.duplicate()
			standing.clear()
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
	if not _strips.has(step):
		_cut_strips(step)
	for strip: Strip in _strips[step]:
		if not soon.intersects(strip.spots, true) or strip.owner != 0 and shut[strip.owner] != (1.0 if strip.lid else 0.0):
			continue
		if window.intersects(strip.spots, true):
			if not _strip_rows.has(strip.row):
				_strip_rows[strip.row] = []
			_strip_rows[strip.row].append(strip)
		elif strip.mesh == null and strip.pieces.is_empty():
			_soon.append(strip)
	# A strip with something still in the middle of it is cut there.
	var cuts := {}
	for item: Array in standing.duplicate():
		var room: Rect2
		if item[2] is Bank:
			room = Rect2(iso(item[2].spot) - Vector2(80, 150), Vector2(160, 210))
		else:
			room = Rect2(iso(item[2][0]) - Vector2(130, 260), Vector2(260, 300))
		var row: Array = _strip_rows.get(_row_of(item[0]), [])
		for strip: Strip in row.duplicate():
			if _is_among(strip, item[0], room):
				if not cuts.has(strip):
					cuts[strip] = []
				if item[0] not in cuts[strip]:
					cuts[strip].append(item[0])
	_early.clear()
	_strip_with.clear()
	var sent := {}
	if world.level.straight:
		for row: Array in _strip_rows.values():
			for strip: Strip in row:
				for other: Strip in row:
					if strip != other and strip.spots.grow(100.0).intersects(other.spots):
						_cut_beside(strip, other, cuts)
		_send_back(standing, _early, standing.size())
		for row: Array in _strip_rows.values():
			for strip: Strip in row:
				for bank in strip.banks:
					_strip_with[bank] = strip
		for bank: Bank in _early:
			var strip: Strip = _strip_with.get(bank)
			if strip != null:
				sent.get_or_add(strip, {})[bank] = _early[bank]
				if not cuts.has(strip):
					cuts[strip] = []
	for strip: Strip in cuts:
		cuts[strip].sort()
		if strip.pieces.is_empty() or strip.cut_at != cuts[strip] or strip.sent != sent.get(strip, {}):
			_cut_up(strip, cuts[strip], sent.get(strip, {}))
		_strip_rows[strip.row].erase(strip)
		_strip_rows[strip.row].append_array(strip.pieces)
		for piece in strip.pieces if world.level.straight else []:
			for bank in piece.banks:
				_strip_with[bank] = piece
	for item: Array in standing:
		if item[2] is Array and item[2][2] == Level.TREE and art.props.has(item[2][1]) and not world.level.faces.has(item[2][3]) and item[2][1] not in LONG and not (world.heap != null and item[2][1] in ["host", "table", "weight", "clock"]) and item[2][1] != "eye":
			var prop: Dictionary = art.props[item[2][1]]
			item[1] = _draw_tree
			item[2] = [textures[item[2][1]], Rect2(iso(item[2][0]) - Vector2(prop.anchor[0], prop.anchor[1]) * ART_SCALE, Vector2(prop.size[0], prop.size[1]) * ART_SCALE), item[2][3], item[2][0]]
	for row: Array in _strip_rows.values():
		for strip: Strip in row:
			standing.append([strip.from, _draw_strip, strip])
	if world.level.straight:  # it may have to make room for whoever walks about, see _send_back()
		_fixed = standing.filter(func(item): return item[2] is Array)
		standing.assign(standing.filter(func(item): return item[2] is Strip))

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
	var tint := _cloth(world.level.props.get(tree[2], "")) if world.level.straight else Color.WHITE
	draw_texture_rect(tree[0], tree[1], false, Color(tint, 1.0 - 0.6 * veils.get(tree[2], 0.0)))


## White cloth right under the lamp would outshine him.
static func _cloth(id: String) -> Color:
	return Color(0.72, 0.7, 0.78) if id.begins_with("dust_sheet") or id == "hall_sofa" else Color.WHITE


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
	if wall[2] == Level.SHUT and world.level.straight:  # a door, and that is drawn on its wall
		return
	if world.level.straight and world.level.rails.has(wall[3]):
		_draw_rail(wall[3])
		return
	if wall[1] == "nothing" and (wall[2] == Level.TREE or wall[2] == Level.FENCE):  # part of what stands beside it
		return
	if wall[2] == Level.TREE and world.level.faces.has(wall[3]):
		_draw_facing(wall[1], wall[0], world.level.faces[wall[3]], Color(_cloth(wall[1]), 1.0 - (0.3 if wall[1] == "bed" else 0.6) * veils.get(wall[3], 0.0)))
		return
	if wall[2] == Level.TREE and wall[1] in LONG:
		_draw_long(wall[1], wall[0], world.level.runs.has(wall[3]), Color(1, 1, 1, 1.0 - 0.6 * veils.get(wall[3], 0.0)))
		return
	if wall[2] == Level.TREE:
		_draw_prop(wall[1], wall[0], Color(_cloth(wall[1]), 1.0 - 0.6 * veils.get(wall[3], 0.0)))
		return
	if wall[3] == world.level.portrait.get("door"):
		_draw_pale_patch(wall[3], wall[4])
		return
	_draw_prop(wall[1], wall[0], Color(1.35, 1.25, 0.8) if wall[2] == Level.CRACKED and world.player.grew("worm") else Color.WHITE)


## A piece of the railing: from the middle of its tile to that of the next one, and a post where it ends or turns. Beside a staircase it
## stands on the edge of the steps and climbs with them.
func _draw_rail(tile: Vector2i) -> void:
	var rails: Dictionary = world.level.rails
	var id := "hall_rail" if world.level.kind == "dampley_hall" else "weigh_rail"
	var steps := _steps_beside(tile)
	var middle := Level.middle(tile)
	var at := middle + Vector2(steps) * TILE * 0.42
	var foot := func(spot: Vector2) -> Vector2:
		return laid * spot - Vector2(0, lift_at(middle if steps == Vector2i.ZERO else spot + Vector2(steps) * TILE * 0.2))
	var pieces := []  # [from, to], never longer than half a tile
	var posts := []
	var goes_on := Level.SIDES.filter(func(side): return rails.has(tile + side) and _steps_beside(tile + side) == steps)
	for side: Vector2i in goes_on:
		pieces.append([at, at + Vector2(side) * TILE * 0.49])
	if steps != Vector2i.ZERO:
		for side: Vector2i in Level.SIDES:
			if side not in goes_on and side.x * steps.x + side.y * steps.y == 0:
				var up_there: bool = rails.has(tile + side)  # there it meets the railing of the gallery, and that one has the post
				pieces.append([at, at + Vector2(side) * TILE * (0.49 if up_there else 0.46)])
				if not up_there:
					posts.append(pieces[-1][1])
	else:
		var corners := 0
		for side: Vector2i in Level.SIDES:
			var beside := _steps_beside(tile + side) if rails.has(tile + side) else Vector2i.ZERO
			if beside != Vector2i.ZERO:  # along the staircase it goes on down
				var corner := middle + Vector2(beside) * TILE * 0.42
				pieces.append_array([[middle, corner], [corner, corner + Vector2(side) * TILE * 0.49]])
				posts.append(corner)
				corners += 1
		if corners == 0 and goes_on.size() == 1:  # as far as the wall
			pieces.append([middle, middle - Vector2(goes_on[0]) * TILE * 0.46])
			posts.append(pieces[-1][1])
	var all := pieces.map(func(piece): return [(piece[0] + piece[1]).dot(_nearer) / 2.0, piece]) + posts.map(func(spot): return [spot.dot(_nearer), spot])
	all.sort_custom(func(one, two): return one[0] < two[0])
	for one: Array in all:
		if one[1] is Vector2:
			var takes := Vector2(flats[id + "_post"].tiles[0], flats[id + "_post"].tiles[1]) * TILE
			draw_texture_rect(textures[id + "_post"], Rect2(foot.call(one[1]) - Vector2(takes.x / 2.0, takes.y - 4.0), takes), false)
			continue
		var way_on: Vector2 = one[1][1] - one[1][0]
		var forth := way_on.x + way_on.y > 0.0
		var from: Vector2 = foot.call(one[1][0 if forth else 1])
		var to: Vector2 = foot.call(one[1][1 if forth else 0])
		var size: Vector2 = textures[id].get_size()
		var tall: float = flats[id].tiles[1] * TILE
		if absf(to.x - from.x) < 3.0:  # end on there is nothing to see but its handrail
			var up := Vector2(0, -tall * 0.9)
			draw_line(from + up - Vector2(0, 1), to + up + Vector2(0, 1), Color("1d1218"), 10.0)
			draw_line(from + up - Vector2(0, 1), to + up + Vector2(0, 1), Color("7d5c43"), 5.5)
			continue
		draw_set_transform_matrix(Transform2D((to - from) / (0.5 * TILE), Vector2.DOWN, from))
		draw_texture_rect_region(textures[id], Rect2(0, -tall, 0.5 * TILE, tall), Rect2(size.x * (0.5 if forth else 0.0), 0, size.x * 0.5, size.y))
		draw_set_transform_matrix(Transform2D.IDENTITY)


## Where the steps are, for a railing that runs along a staircase.
func _steps_beside(tile: Vector2i) -> Vector2i:
	for side: Vector2i in Level.SIDES:
		if slopes.has(tile + side) and Vector2(slopes[tile + side][2]).dot(Vector2(side)) == 0.0:
			return side
	return Vector2i.ZERO


## Painted along the x of the map, as it lies before the view is turned. What runs the other way is its mirror picture.
func _draw_long(id: String, at: Vector2, other: bool, tint: Color) -> void:
	if not art.props.has(id):
		return
	var mirror := other != (step / 2 % 2 == 1)
	draw_set_transform(iso(at), 0.0, Vector2(-1.0 if mirror else 1.0, 1.0))
	_draw_sprite(id, Vector2.ZERO, tint)
	draw_set_transform(Vector2.ZERO)


## Furniture with a front has eight pictures: _0 looks to the lower left, _1 at us, _2 to the lower right, and so on.
func _draw_facing(id: String, at: Vector2, face: Vector2, tint: Color, size := 1.0) -> void:
	_draw_prop(_facing(id, face), at, tint, size)


func _facing(id: String, face: Vector2) -> String:
	return "%s_%d" % [id, posmod(2 - step - roundi(face.angle() / (PI / 4.0)), 8)]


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
			draw_arc(risen(_shown(enemy)), enemy.stats.radius + 12.0, enemy.guard.angle() - 1.4, enemy.guard.angle() + 1.4, 20, Color(0.75, 0.72, 0.8, 0.6), 5.0)
	if world.heap != null:
		_draw_heap_marks()
	if world.dungeon != null:
		for shadow: Dictionary in world.dungeon.shadows:
			draw_circle(risen(shadow.pos), shadow.radius, Color(0.03, 0.02, 0.04, shadow.dark))
		for fall: Dictionary in world.dungeon.falls:  # the roof: red, like all that comes down on a place; hers stays a plain shadow
			_danger_circle(fall.pos, world.dungeon.ROOF, 1.0 - fall.left / world.dungeon.ROOF_WAIT)
	if not art.props.has("unmade_bed"):
		for bed in world.sprouts.beds:
			_draw_bed(bed.pos)
	for cloud in world.clouds:
		if world.level.straight and not _is_seen(Level.tile_of(cloud.pos)):  # in a room one does not see yet
			continue
		if cloud.get("tea", false):
			_lay_discs()
			draw_circle(risen(cloud.pos), cloud.radius, Color(0.42, 0.2, 0.06, 0.5 * minf(cloud.left * 2.0, 1.0)))
			draw_arc(risen(cloud.pos), cloud.radius, 0, TAU, 32, Color(0.95, 0.66, 0.35, 0.7 * minf(cloud.left * 2.0, 1.0)), 2.5)
			continue
		if cloud.has("steam"):
			_disc(cloud.pos, cloud.radius, Color(0.34, 0.3, 0.1, 0.45 * minf(cloud.left * 2.0, 1.0)))
			_disc(cloud.pos, cloud.radius * (0.5 + 0.4 * fmod(world.time * 0.9, 1.0)), Color(0.9, 0.92, 0.8, 0.25 * (1.0 - fmod(world.time * 0.9, 1.0))))
			continue
		if cloud.has("embers"):
			_disc(cloud.pos, cloud.radius, Color(0.95, 0.34, 0.1, 0.4 * minf(cloud.left * 2.0, 1.0)))
			continue
		var color := Color(0.72, 0.8, 0.2, 0.3) if cloud.hurts == "player" else Color(0.35, 0.9, 0.6, 0.25)
		_disc(cloud.pos, cloud.radius, color)
	_lay_discs()
	for blast in world.blasts:
		_danger_circle(blast.pos, blast.radius, 1.0 - blast.left / blast.time)
		if blast.has("from") and blast.left < (world.FRONT_LATE if "front" in player.relics else player.held.late):  # now it can be sent back
			draw_arc(risen(blast.pos), 30.0, 0, TAU, 24, Color(1.0, 0.85, 0.4, 0.9), 4.0)
	for enemy in world.enemies:
		if _in_view.has(enemy):
			_disc(_in_view[enemy], enemy.stats.radius * 0.95, Color(0, 0, 0, 0.28))
		if world.level.straight and not _is_seen(Level.tile_of(enemy.position)):  # in a room one does not see
			continue
		if enemy.windup_left > 0.0 and not _is_covered(_shown(enemy)):  # may reach the screen from outside it
			_lay_discs()
			_draw_warning(enemy, 1.0 - enemy.windup_left / enemy.stats.windup)
	_lay_discs()
	if world.gerald != null and world.gerald.mode in ["idle", "lie", "offended"]:
		draw_circle(risen(world.gerald.pos), 17.0, Color(0, 0, 0, 0.28))
	if _pull_time() < PULL_GRAB + 0.4:  # until his feet leave the floor
		draw_circle(risen(_shown(player)), 17.0, Color(0, 0, 0, 0.32))
	if player.bloated and not player.lying and world.pulled() == 0.0:
		draw_circle(risen(_shown(player)), player.gas_reach(), Color(0.6, 0.8, 0.2, 0.2))
	effects.draw_ground()
	if player.scooping:
		draw_arc(risen(_shown(player)), player.scoop_reach(), 0, TAU, 48, Color(0.95, 0.88, 0.6, 0.4), 2.5)
	for truffle in world.truffles:
		draw_circle(risen(truffle.pos), 9.0, Color("3a2a22"))
		draw_arc(risen(truffle.pos), 13.0, 0, TAU, 16, Color(0.95, 0.8, 0.4, 0.7), 2.0)
	if player.seed_left > 0.0:
		for ring in 3:
			draw_arc(risen(world.soil), 14.0 + fmod(world.time * 30.0 + ring * 16.0, 48.0), 0, TAU, 32, Color(1.0, 0.9, 0.4, 0.8), 4.0)
		draw_circle(risen(world.soil), 18.0, Color("7a4c28"))
	if player.glow > 0.0 and world.pulled() == 0.0:
		draw_circle(risen(_shown(player)), 110.0 * (1.0 - player.glow / 0.8) + 16.0, Color(0.6, 1.0, 0.5, player.glow * 0.5))


## draw_circle(), but all that follow each other go to the graphics card as one piece. Call _lay_discs() before anything
## else is drawn over them.
func _disc(at: Vector2, radius: float, color: Color) -> void:
	const CORNERS := 64
	if _round.is_empty():
		for i in range(1, CORNERS - 1):
			for corner: int in [0, i, i + 1]:
				_round.append(Vector2.from_angle(corner * TAU / CORNERS))
	_shape(_round, Transform2D(Vector2(radius, 0), Vector2(0, radius), risen(at)), color)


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
	draw_arc(risen(at), radius, 0, TAU, 40, Color(DANGER, 0.7), 2.5)


## The same for a blow that only lands on the side somebody looks at.
func _danger_half(at: Vector2, radius: float, way: Vector2, filled: float) -> void:
	const CORNERS := 24
	var rim := PackedVector2Array()
	for i in CORNERS + 1:
		rim.append(way.rotated(PI * (float(i) / CORNERS - 0.5)) * radius)
	_lay_discs()
	at = risen(at)
	draw_colored_polygon(Transform2D(0.0, at) * rim, Color(DANGER, 0.2))
	if filled > 0.02:
		draw_colored_polygon(Transform2D(0.0, Vector2(filled, filled), 0.0, at) * rim, Color(DANGER, 0.3))
	rim.append(rim[0])
	draw_polyline(Transform2D(0.0, at) * rim, Color(DANGER, 0.7), 2.5)


func _draw_warning(enemy: Node2D, filled: float) -> void:
	if enemy.stats.reach <= 0.0:  # what she throws has rings of its own, where it lands
		return
	match enemy.stats.attack:
		"slam" when enemy.get("mode") == "hands":
			_danger_half(_shown(enemy), enemy.stats.reach, enemy.rush_direction, filled)
		"slam":
			_danger_circle(_shown(enemy), enemy.stats.reach, filled)
		"lunge", "charge":
			var path: Vector2 = enemy.rush_direction * enemy.stats.rush * minf(enemy.stats.rush_time, 0.6)
			var from := risen(_shown(enemy))
			draw_line(from, from + path, Color(DANGER, 0.22), enemy.stats.reach * 1.6)
			draw_line(from, from + path * filled, Color(DANGER, 0.4), enemy.stats.reach * 1.6)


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
	if pile.has("lump"):  # fat: he threw it, and it weighs
		var tint := Color.WHITE
		if world.dungeon != null and world.dungeon.has_method("scale") and world.dungeon.scale().get("lumps", false) and world.dungeon.pan(0).has_point(pile.pos):  # and it is what holds him down
			var glows := 0.5 + 0.5 * sin(world.time * 5.0)
			draw_set_transform(iso(_dug_at(pile)), 0.0, Vector2(1.0, 0.5))
			draw_arc(Vector2.ZERO, 46.0 + 7.0 * glows, 0.0, TAU, 40, Ink.INK, 9.0, true)
			draw_arc(Vector2.ZERO, 46.0 + 7.0 * glows, 0.0, TAU, 40, Ink.BONE, 5.0, true)
			draw_set_transform(Vector2.ZERO)
			tint = Color.WHITE.lerp(Color(1.22, 1.18, 1.1), glows)
		_draw_prop("weigh_lump_lies%d" % (_scatter(Level.tile_of(pile.pos)) % 2), _dug_at(pile), tint, 1.1)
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
	_draw_prop("lamp", mark.pos, Color(0.62, 0.66, 0.62) if not _in_cave() else Color(0.86, 0.72, 0.66))  # it stands in its own light


## The way out of a cave stands against the wall, and is wider than the bit of wall behind it: whatever rock would hide it, it is drawn over that.
func _before_rock(thing: Dictionary) -> float:
	if world.dungeon == null or world.level.straight or thing.kind != "door" or not world.level.spots[0].room.has_point(Level.tile_of(thing.pos)):
		return 0.0
	return (3.0 if _door_faces(thing).normalized().dot(_nearer.normalized()) > 0.5 else 7.0) * Level.TILE  # from the side and from behind more rock lies before it


## And whoever stands before it goes along.
func _before_door(at: Vector2) -> float:
	if world.dungeon != null:
		for thing: Dictionary in world.things:
			if thing.kind == "door" and thing.pos.distance_to(at) < 3.0 * Level.TILE and _depth(at) >= _depth(thing.pos):
				return _before_rock(thing)
	return 0.0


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
	if thing.kind == "door":
		_draw_door(thing)
		if thing.open:
			return
		var id: String = _facing(DOORS.get(thing.to, ""), _door_faces(thing))
		if not art.props.has(id):
			_draw_lock(iso(thing.pos) + LOCK_AT.get(thing.to, Vector2.ZERO))
		elif art.props[id].has("lock"):  # it hangs on the leaf, and from behind there is none to be seen
			var prop: Dictionary = art.props[id]
			_draw_lock(iso(thing.pos) + Vector2(prop.lock[0] - prop.anchor[0], prop.lock[1] - prop.anchor[1]) * ART_SCALE)
		return
	if thing.kind == "tool":
		_draw_lying_tool(thing)
		return
	_draw_prop("pedestal", thing.pos, Color(1.0, 0.7, 0.75) if thing.cursed else Color.WHITE)
	_draw_prop("relic_" + thing.id, thing.pos, Color.WHITE, 1.0, 30.0 + sin(world.time * 3.0) * 3.0)


## Fresh molehills, straight as somebody going to work. They stop at the rock.
func _hills(door: Vector2) -> Array:
	if _hills_of != door:
		_hills_of = door
		_hill_list.clear()
		var level = world.level
		var front := _door_faces({"to": "night", "pos": door}).normalized()
		var best := front  # whichever way there is most room; best the one that comes to the front of the door
		var most := -1
		for i in 8:
			var way := front.rotated(TAU * i / 8.0)
			var free := 0
			while free < HILLS and level.tile_at(Level.tile_of(door + way * _hill_at(free))) == Level.FLOOR:
				free += 1
			if free > most:
				most = free
				best = way
		for i in most:
			var at := door + best * _hill_at(i) + best.orthogonal() * 14.0 * sin(i * 1.9)
			_hill_list.append({"pos": at, "id": "mound%d" % (1 if i == 5 else 0), "size": 0.95 + 0.12 * (i % 3)})
	return _hill_list


static func _hill_at(i: int) -> float:
	return 150.0 + i * 58.0


func _draw_hill(hill: Dictionary) -> void:
	_draw_prop(hill.id if art.props.has(hill.id) else "earth_heap", hill.pos, Color.WHITE, hill.size)


## Two chains across the door and a padlock where they meet: somebody has the key.
func _draw_lock(at: Vector2) -> void:
	for side: float in [-1.0, 1.0]:
		for up: float in [-1.0, 1.0]:
			_draw_chain(at + Vector2(side * 27.0, up * 21.0), at)
	draw_circle(at + Vector2(0, 2), 15.0, Color(Ink.INK, 0.5))
	Ink.draw(self, "lock", at - Vector2(16, 17), 0.62)


## Where the front of a dungeon's door looks: out of a cave into its first room, or to the middle of the Dome, and out in the worlds to the trail.
func _door_faces(door: Dictionary) -> Vector2:
	var key := [door.to, door.pos]
	if not _faces.has(key):
		var level = world.level
		if door.to == "out":
			_faces[key] = level.towards_us()[0] if door.pos == level.door else door.pos.direction_to(world.dungeon.heart)
		else:
			_faces[key] = trail_from(level, door.pos)
	return _faces.get(key, Vector2.DOWN)


## The way to the trail from there. Where that would show whoever comes along the back of the door, it may be a bit of trail a little further off.
static func trail_from(level: Level, at: Vector2) -> Vector2:
	const US := Vector2(1, 1) / sqrt(2.0)  # where we stand as long as nobody turns the view
	var best := Vector2.ZERO
	for tile: Vector2i in level.trail:
		var away := Level.middle(tile) - at
		if away != Vector2.ZERO and (best == Vector2.ZERO or away.length() < best.length()):
			best = away
	if best.normalized().dot(US) > -0.38:
		return best
	var most := best.length() + 1.5 * TILE
	for tile: Vector2i in level.trail:
		var away := Level.middle(tile) - at
		if away.length() < most and away.normalized().dot(US) > best.normalized().dot(US):
			best = away
	return best


func _draw_door(door: Dictionary) -> void:
	if world.level is DungeonLevel and world.level.straight:
		if door.pos == world.level.way_out.get("pos"):  # see _hang_way_out()
			return
		var out: Vector2 = -Vector2(world.level.towards_us()[0])
		var way_out := {"pos": Level.middle(Level.tile_of(door.pos)) + out * TILE * 0.5, "wall": out, "gate": {"wide": 2, "open": true}}
		if out.dot(_nearer) < -0.02:
			_lean_on(way_out.pos, out)
			_draw_on_wall("hall_door_open", Vector2(2, 2.3), 0.0, Color("100c10"))
			draw_set_transform_matrix(Transform2D.IDENTITY)
		else:
			_draw_door_behind(way_out)
		return
	if door.to == "weigh_house":  # its door is a plate in the ground, see _draw_plate_outside()
		_draw_facing("weigh_sign", door.pos + SIGN_AT, _door_faces(door), Color.WHITE)
		return
	var turns: String = DOORS.get(door.to, "")
	if art.props.has(turns + "_0"):
		_draw_facing(turns, door.pos, _door_faces(door), Color.WHITE, DOOR_WIDE / (float(art.props.door_night.size[0]) * ART_SCALE) if door.to == "out" else 1.0)
		return
	if art.props.has("door_" + door.to):
		_draw_prop("door_" + door.to, door.pos)
		return
	if art.props.has("door_night"):
		var id := "door_outside" if door.to != "out" and art.props.has("door_outside") else "door_night"
		_draw_prop(id, door.pos, Color.WHITE, 1.0 if id == "door_outside" else DOOR_WIDE / (float(art.props.door_night.size[0]) * ART_SCALE))
		return
	var foot := iso(door.pos)
	for part: Array in [[Color("4a3a30"), 44.0, 116.0], [Color("0d090c"), 32.0, 100.0]]:
		var arch := PackedVector2Array([foot + Vector2(-part[1], 0)])
		for i in 13:
			arch.append(foot + Vector2(0, part[1] - part[2]) + Vector2.from_angle(PI + PI * i / 12.0) * part[1])
		arch.append(foot + Vector2(part[1], 0))
		draw_colored_polygon(arch, part[0])


func _follow_perkins(delta: float) -> void:
	var perkins: Dictionary = world.perkins
	if perkins.is_empty():
		_perkins = {}
		return
	var at: Vector2 = perkins.pos
	if _perkins.is_empty() or _perkins.now.distance_to(at) > JUMP:  # he has just come, or gone through a door with him
		_perkins = {"was": at, "now": at, "facing": rad_to_deg(perkins.way.angle()), "walked": 0.0, "moving": false, "phase": 0.0, "pose": "", "changed": -1.0, "sweeps": 0.0}
	_perkins.was = _perkins.now
	_perkins.now = at
	_perkins.moving = _perkins.was.distance_to(at) > 12.0 * delta
	_perkins.facing = rad_to_deg(perkins.way.angle())
	_perkins.sweeps = move_toward(_perkins.sweeps, 1.0 if perkins.does == "sweeps" else 0.0, delta * 5.0)


## Perkins, the last servant of Dampley Hall: an old coat with nobody in it, and a broom. Small, and faded to brown, so that nobody takes him for one of the others.
func _draw_perkins(at: Vector2) -> void:
	var way := Vector2.from_angle(_perkins.get("turned", deg_to_rad(_perkins.facing)))
	var stroke: float = sin(world.time * 9.0) * _perkins.sweeps
	var before: bool = way.dot(_nearer) > -0.15  # the broom is on our side of him
	if not before:
		_draw_broom(at, way, stroke)
	_draw_character("tailcoat", at, _perkins, "fly", -1.0, Color(1.28, 1.04, 0.66), Color("7a5a44"), 30.0, 5.0 + 3.0 * sin(world.time * 2.6), 0.0, PERKINS)
	if before:
		_draw_broom(at, way, stroke)


## `stroke`: how far to the side it has swept, from -1 to 1. At rest it stands beside him.
func _draw_broom(at: Vector2, way: Vector2, stroke: float) -> void:
	var foot := iso(at + way * lerpf(14.0, 21.0, _perkins.sweeps) + way.orthogonal() * (11.0 + stroke * 13.0))
	var hand := iso(at + way * 7.0 + way.orthogonal() * (12.0 + stroke * 2.0)) + Vector2(0, -25.0)
	var long := (foot - hand).normalized()
	var neck := foot - long * 11.0
	var side := long.orthogonal()
	draw_line(hand - long * 13.0, neck, Ink.INK, 5.0, true)
	draw_line(hand - long * 12.0, neck, Color("9a7046"), 2.4, true)
	var lag := side * stroke * -3.5  # the bristles come after
	var head := PackedVector2Array([neck - side * 3.5, neck + side * 3.5, foot + side * 8.5 + lag, foot - side * 8.5 + lag])
	draw_colored_polygon(head, Color("b99a58"))
	for i in 3:
		draw_line(neck + side * (i - 1) * 2.0, foot + side * (i - 1) * 4.5 + lag, Color("7f6636"), 1.4, true)
	draw_polyline(head + PackedVector2Array([head[0]]), Ink.INK, 2.0, true)
	draw_line(neck - side * 4.5, neck + side * 4.5, Color("7d2f2b"), 3.0, true)


## What stands or lies in a dungeon, as dungeon.gd lists it. Whatever has no picture yet is a plain lump.
func _draw_stand(stand: Dictionary) -> void:
	var tint: Color = stand.get("tint", Color.WHITE)
	var floats := 30.0 + sin(world.time * 3.0) * 3.0  # as every relic does that may be taken
	var prize: Array = PRIZES.get(stand.id, [])
	var ware: Texture2D = null if art.props.has(stand.id) or not prize.is_empty() else Ink.picture(stand.id)
	if not prize.is_empty() or ware != null:  # on a stone, like everything one may take
		_draw_prop("pedestal", stand.pos)
	if not prize.is_empty():
		_draw_prop(prize[0], stand.pos, tint, prize[1], floats + prize[2])
	elif art.props.has(stand.id):
		_draw_prop(stand.id, stand.pos, tint, stand.get("size", 1.0), stand.get("lift", 0.0))
	elif ware != null:  # out of the shop, as it hangs there
		var wide := ware.get_size() * 62.0 / ware.get_height()
		draw_texture_rect(ware, Rect2(iso(stand.pos) - Vector2(wide.x / 2.0, wide.y + floats), wide), false, tint)
	else:
		draw_circle(iso(stand.pos) - Vector2(0, 16.0 + stand.get("lift", 0.0)), 16.0 * stand.get("size", 1.0), Color("8a7050") * tint)


## Somebody is coming up here, and that is the way he will go: the earth heaves and spits along it.
func _draw_stirring(hole: Dictionary) -> void:
	var ripe := 1.0 - clampf(hole.left / world.dungeon.STIR, 0.0, 1.0)
	var at: Vector2 = hole.pos + hole.way * lerpf(4.0, 20.0, ripe) + hole.way.orthogonal() * sin(world.time * 34.0) * 2.5
	_draw_prop("earth_heap", at, Color.WHITE, lerpf(0.5, 1.15, ripe))
	_draw_spitting(at, hole.way, lerpf(0.7, 1.25, ripe))


## Does it dig through hard earth just now? Its own tunnel would hide it from most sides, so one sees the top heave before its nose.
func _bulges(enemy: Node2D) -> bool:
	return enemy is Digger and enemy.digging and [0.5, 1.0, 1.5].any(func(far): return world.level.tile_at(Level.tile_of(enemy.position + enemy.way * Level.TILE * far)) == Level.HARD)


func _nose(enemy: Node2D) -> Vector2:
	return _shown(enemy) + (enemy.way * Level.TILE if _bulges(enemy) else Vector2.ZERO)


func _draw_spitting(from: Vector2, along: Vector2, hard: float, lift := 0.0) -> void:
	for i in 11:
		var throw: float = world.time * 1.9 + i * 0.391
		var age := fmod(throw, 1.0)
		var dice := _scatter(Vector2i(i, int(throw)))
		var out := along.rotated((dice % 100 - 50) * 0.008)
		var at := iso(from + out * age * (60.0 + dice % 70) * hard) - Vector2(0, sin(age * PI) * (20.0 + dice % 26) * hard + 4.0 + lift)
		var wide := (1.8 + dice % 4 * 0.8) * hard * (1.0 - 0.4 * age)
		draw_circle(at, wide + 1.0, Color("1c1214"))
		draw_circle(at, wide, Color("a08a68") if dice % 3 > 0 else Color("4a3626"))


## What hangs on the walls of a house or stands in them, if its wall looks towards us and its room is lit.
func _hang_fronts(standing: Array) -> void:
	var level = world.level
	for i in level.gates.size():
		var gate: Dictionary = level.gates[i]
		_swings[i] = move_toward(_swings.get(i, float(gate.open)), float(gate.open), get_process_delta_time() * 4.0)
		for side: Vector2 in [Vector2(gate.along), -Vector2(gate.along)]:
			var foot := _door_foot(gate, side)
			if not _shows(foot + side * 8.0):
				continue
			var leaf := {"pos": foot, "wall": -side, "gate": gate, "swing": _swings[i], "faint": _doorway == i}
			if absf(side.dot(_nearer)) <= 0.02:
				if not gate.open:
					standing.append([_depth(foot) + 3.0, _draw_door_edge, leaf])
				continue
			if side.dot(_nearer) < 0.0:
				standing.append([_depth(foot) + 3.0, _draw_door_behind, leaf])
				continue
			standing.append([_depth(foot) + 3.0, _draw_door_frame, leaf])
			var id := "hall_gate" if gate.name == "bedroom" else "hall_door"
			if world.level.kind == "dampley_hall" and textures.has(id):
				for hung: Array in LEAVES[id].leaves:
					standing.append([_depth(foot - side * sin(_swings[i] * PI / 2.0) * 0.7 * TILE) + 2.0, _draw_leaf, leaf.merged({"id": id, "hung": hung})])
	if not level.scale.is_empty() and _is_seen(level.scale.foot):
		var foot := Level.middle(level.scale.foot)
		var across := Vector2(level.scale.across)
		standing.append([_depth(foot) + 0.6 * TILE, _draw_scale_post, foot])  # broader than the piece of wall behind it
		# Exactly from the side the wall runs on towards us beside it, and is as high as the dial for some tiles more.
		standing.append([_depth(foot) + (3.6 if absf(across.normalized().dot(_nearer.normalized())) > 0.98 else 0.6) * TILE + 0.5, _draw_scale_dial, foot])
		for i in 2:
			var side := -1.0 if i == 0 else 1.0
			for k in 3:
				var hook := Level.middle(world.level.pans[i].get_center()) + Vector2.from_angle(TAU * k / 3.0 + 0.3) * PAN * TILE
				standing.append([_depth(hook), _draw_pan_chain, {"end": foot + across * side * 4.0 * TILE, "side": side, "hook": hook}])
		standing.append([maxf(_depth(foot + across * 4.0 * TILE), _depth(foot - across * 4.0 * TILE)) + 4.0, _draw_scale, {"pos": foot, "across": across}])
	for weight: Dictionary in level.weights:  # what opens the end: a brass weight on its chain, or a cord with a moon on it
		var at := Level.middle(weight.tile)
		if _shows(at):
			standing.append([_depth(at), _draw_weight, {"pos": at, "down": weight.get("down", false)}])
	for rope: Dictionary in level.ropes:
		_hang_front(standing, rope, "rope_" + rope.colour, _draw_rope)
	for front: Dictionary in level.fronts + _patches:
		if range(-1, 2).all(func(i): return _raw_height(step, front.tile + front.wall + Vector2i(front.wall.y, front.wall.x) * i) > 60.0):  # not where the wall is cut off low
			_hang_front(standing, front, front.id, _draw_picture)
	for mat: Dictionary in level.mats:
		_hang_front(standing, mat, "hall_door", _draw_mat_door)
		if Vector2(mat.wall).dot(_nearer) > 0.02 and _shows(Level.middle(mat.tile)):
			var foot := Level.middle(mat.tile) + Vector2(mat.wall) * TILE * 0.5
			standing.append([_depth(foot) + 3.0, _draw_door_behind, {"pos": foot, "wall": Vector2(mat.wall), "gate": mat.merged({"wide": 2, "open": false})}])
	if not level.way_out.is_empty():
		_hang_way_out(standing, level.way_out)


# ---------------------------------------------------------------- the way out of the last room

const DAY := Color("a9b8a6")  # what falls in from up there, before the lamp shines on it too: nothing else down here has this colour

## The door in the wall of the last room: nailed up as long as the big one lives. Then the boards come off, it swings open, and light falls in.
func _hang_way_out(standing: Array, door: Dictionary) -> void:
	_swings.out = move_toward(_swings.get("out", float(door.open)), float(door.open), get_process_delta_time() * 1.1)
	var wall := Vector2(door.wall)
	var foot: Vector2 = Level.middle(door.tile) + wall * TILE * 0.5
	if not _shows(foot - wall * 8.0):
		return
	var right := wall.orthogonal()
	if laid.basis_xform(right).x < 0.0:
		right = -right
	var way_out := {"pos": foot, "wall": wall, "right": right, "swing": _swings.out}
	var facing := -wall.dot(_nearer)
	standing.append([maxf(_depth(foot - right * TILE), _depth(foot + right * TILE)) + 2.0, _draw_way_out if facing > 0.02 else _draw_way_out_low, way_out])


func way_out_opens() -> void:
	var door: Dictionary = world.level.way_out
	_add_glow(Level.middle(door.tile) - Vector2(door.wall) * TILE * 0.4, Color("dfeadb"), 0.45, 0.8)


func _draw_way_out(door: Dictionary) -> void:
	var picture: Texture2D = textures.hall_door
	var size := picture.get_size()
	var scaled: float = flats.hall_door.tiles[0] * TILE / size.x
	var leaf: Rect2 = LEAVES.hall_door.leaves[0][0]
	var hole := Rect2((leaf.position - Vector2(size.x / 2.0, size.y)) * scaled, leaf.size * scaled)
	hole.end.y = 0.0
	_lean_on(door.pos, door.wall)
	if door.swing > 0.0:  # steps up into the light
		draw_rect(hole, DAY)
		for i in 5:
			var high: float = hole.size.y * (0.62 - 0.125 * i)
			var in_from: float = hole.size.x * (0.2 - 0.045 * i)
			var tread := Rect2(hole.position.x + in_from, -high, hole.size.x - in_from * 2.0, high)
			draw_rect(tread, DAY.darkened(0.12 + 0.1 * i))
			draw_line(tread.position, tread.position + Vector2(tread.size.x, 0), Color(Ink.INK, 0.75), 2.0)
			for x: float in [tread.position.x, tread.end.x]:
				draw_line(Vector2(x, -high), Vector2(x, 0), Color(Ink.INK, 0.45), 1.5)
	var angle: float = smoothstep(0.0, 1.0, maxf(0.0, door.swing * 1.5 - 0.5)) * PI * 0.45  # it swings away from us: all of it stays in its frame
	draw_texture_rect_region(picture, Rect2(hole.position, Vector2(hole.size.x * cos(angle), hole.size.y)), leaf, Color.WHITE.darkened(0.45 * sin(angle)))
	if angle > 0.0:
		draw_line(Vector2(hole.position.x + hole.size.x * cos(angle), hole.position.y), Vector2(hole.position.x + hole.size.x * cos(angle), 0), Ink.INK, 3.0)
	for part: Rect2 in LEAVES.hall_door.frame:
		draw_texture_rect_region(picture, Rect2((part.position - Vector2(size.x / 2.0, size.y)) * scaled, part.size * scaled), part)
	var falls: float = door.swing * 3.0  # the boards come off first
	if falls < 1.0:
		for i in 2:
			_draw_board(Vector2(0, -36.0 - 34.0 * i + 90.0 * falls * falls), [0.13, -0.1][i] + falls * [0.5, -0.7][i], 104.0, 1.0 - falls)
	draw_set_transform_matrix(Transform2D.IDENTITY)


## Onto what is set just now: a board with a nail at either end.
func _draw_board(at: Vector2, askew: float, long: float, shows: float) -> void:
	var along := Vector2.from_angle(askew)
	var up := along.orthogonal() * 7.5
	var shape := PackedVector2Array([at - along * long / 2.0 - up, at + along * (long / 2.0 - 3.0) - up, at + along * long / 2.0 + up, at - along * (long / 2.0 - 4.0) + up])
	draw_colored_polygon(shape, Color(Color("8a6a48"), shows))
	draw_line(at - along * long * 0.4, at + along * long * 0.33, Color(Color("5c422d"), shows), 1.5)
	shape.append(shape[0])
	draw_polyline(shape, Color(Ink.INK, shows), 3.0, true)
	for side: float in [-1.0, 1.0]:
		draw_circle(at + along * side * long * 0.43, 2.6, Color(Ink.INK, shows))


## Its wall is cut off low, or one looks along it: its two posts, and between them the boards or the light.
func _draw_way_out_low(door: Dictionary) -> void:
	var half: Vector2 = door.right * 0.95 * TILE
	var lift := Vector2(0, lift_at(door.pos - door.wall * 8.0))
	var a: Vector2 = laid * (door.pos - half) - lift
	var b: Vector2 = laid * (door.pos + half) - lift
	var up := Vector2(0, -44)
	if absf(b.x - a.x) < 30.0:  # along the wall: a little into the room, or the wall would cover it
		var inward: Vector2 = laid.basis_xform(-door.wall).normalized() * 9.0
		a += inward
		b += inward
		if door.swing < 1.0:
			for thick: Array in [[14.0, Ink.INK], [8.0, Color("9a7048")]]:
				draw_line(a + up * 0.8, b + up * 0.8, Color(thick[1], 1.0 - door.swing), thick[0])
	elif door.swing < 1.0:
		draw_colored_polygon(PackedVector2Array([a, b, b + up * 0.62, a + up * 0.62]), Color(Color("4a3029"), 1.0 - door.swing))
	if door.swing > 0.0:
		draw_line(a, b, Color(Ink.INK, door.swing), 9.0)
		draw_line(a, b, Color(DAY, door.swing), 4.0)
	for at: Vector2 in [a, b]:
		draw_rect(Rect2(at + up - Vector2(8, 0), Vector2(16, 46)), Ink.INK)
		draw_rect(Rect2(at + up - Vector2(5, -3), Vector2(10, 40)), Color("7a5638"))
		draw_rect(Rect2(at + up - Vector2(5, -3), Vector2(10, 7)), Color("9a7048"))
	if door.swing < 0.33 and absf(b.x - a.x) > 30.0:
		draw_set_transform_matrix(Transform2D((b - a).normalized(), Vector2.DOWN, (a + b) / 2.0))
		_draw_board(Vector2(0, -24), 0.12, a.distance_to(b) + 16.0, 1.0 - door.swing * 3.0)
		draw_set_transform_matrix(Transform2D.IDENTITY)


## The light on the floor before it, wider the further in.
func _draw_way_out_light() -> void:
	var door: Dictionary = world.level.way_out
	var swing := smoothstep(0.3, 1.0, _swings.get("out", 0.0))
	if door.is_empty() or swing == 0.0 or not _shows(door.pos):
		return
	var wall := Vector2(door.wall)
	var foot: Vector2 = Level.middle(door.tile) + wall * TILE * 0.5
	var across := wall.orthogonal() * TILE
	draw_polygon(PackedVector2Array([foot - across * 0.75, foot + across * 0.75, foot + across * 1.35 - wall * 3.2 * TILE, foot - across * 1.35 - wall * 3.2 * TILE].map(func(at): return iso(at))),
		PackedColorArray([Color(DAY, 0.55 * swing), Color(DAY, 0.55 * swing), Color(DAY, 0.0), Color(DAY, 0.0)]))


func _draw_weight(weight: Dictionary) -> void:
	if world.level.kind == "weigh_house":
		_draw_prop("weigh_counterweight_down" if weight.down else "weigh_counterweight", weight.pos)
	else:
		_draw_prop("hall_night_cord", weight.pos, Color(0.6, 0.6, 0.7) if weight.down else Color.WHITE)


## Where the wall ends in which this door hangs, on the side that points this way.
func _door_foot(gate: Dictionary, side: Vector2) -> Vector2:
	var middle := Vector2.ZERO
	for tile: Vector2i in gate.tiles:
		middle += Level.middle(tile) / gate.tiles.size()
	var before: Vector2i = gate.front if side.dot(gate.along) < 0.0 else gate.back
	return middle + side * (absf((Level.middle(before) - middle).dot(gate.along)) - 0.5 * TILE)


## A piece of wall runs from the middle of one tile to that of the next, and what hangs before two of them is drawn in two parts, each right
## after its own: the nearer one would hide the other half.
func _hang_front(standing: Array, what: Dictionary, id: String, draws: Callable) -> void:
	var foot := Level.middle(what.tile) + Vector2(what.wall) * TILE * 0.5
	if not _shows(foot - Vector2(what.wall) * 8.0):
		return
	if -Vector2(what.wall).dot(_nearer) <= 0.02:
		return
	var right := Vector2(what.wall).orthogonal()
	if laid.basis_xform(right).x <= 0.0:
		right = -right
	var parts: Array = [_depth(foot - right * TILE * 0.5) + 2.0, _depth(foot + right * TILE * 0.5) + 2.0]
	if draws != _draw_picture:
		standing.append([minf(maxf(parts[0], parts[1]), _depth(Level.middle(what.tile)) - 6.0), draws, {"pos": foot, "wall": Vector2(what.wall), "id": id, "what": what}])
		return
	for half in 2:
		standing.append([parts[half], draws, {"pos": foot, "wall": Vector2(what.wall), "id": id, "half": half}])


## What has come through the walls of a house, or off them: only where there is room for all of it, and never on a corner. The rules know
## nothing about it.
func _find_patches() -> void:
	var level = world.level
	var id := "hall_tear" if level.kind == "dampley_hall" else "weigh_earth"
	var many := 0
	while flats.has(id + str(many)):
		many += 1
	if many == 0:
		return
	var hung: Array = level.fronts + level.ropes + level.mats + ([level.way_out] if not level.way_out.is_empty() else []) + level.gates.map(func(gate): return {"tile": gate.tiles[0], "wall": Vector2i.ZERO})
	for room: Dictionary in level.rooms:
		if room.floor != "":  # the other floors have walls of another kind
			continue
		for y in range(room.area.position.y, room.area.end.y):
			for x in range(room.area.position.x, room.area.end.x):
				var tile := Vector2i(x, y)
				for side: Vector2i in Level.SIDES:
					var along := Vector2i(side.y, side.x)
					if level.tile_at(tile + side) != Level.WALL or _scatter(tile * 3 + side) % 3 > 0:
						continue
					if not range(-1, 2).all(func(i): return level.tile_at(tile + side + along * i) == Level.WALL and not level.jambs.has(tile + side + along * i) and level.tile_at(tile + along * i) != Level.WALL and level.floor_near(tile + along * i) == "" and absf(level.height_at(Level.middle(tile + along * i)) - level.height_at(Level.middle(tile))) < 0.01 and not level.ramps.has(tile + along * i)):
						continue
					if (hung + _patches).any(func(one): return one.wall in [side, Vector2i.ZERO] and one.tile.distance_squared_to(tile) < 10):
						continue
					_patches.append({"id": id + str(_scatter(tile + side * 7) % many), "tile": tile, "wall": side})


## A flat picture leaned onto its wall: from every side the same one. `up`: how high its lower edge hangs; both sizes in tiles.
func _lean_on(foot: Vector2, wall: Vector2) -> void:
	draw_set_transform_matrix(_leaning(foot, wall))


func _leaning(foot: Vector2, wall: Vector2) -> Transform2D:
	var along := laid.basis_xform(wall.orthogonal())
	return Transform2D(along if along.x > 0.0 else -along, Vector2.DOWN, laid * foot - Vector2(0, lift_at(foot - wall * 8.0)))


func _draw_on_wall(id: String, takes: Vector2, up: float, plain: Color, across := 0.0, half := -1) -> void:
	if textures.has(id) and flats.has(id):  # nothing hangs higher than its wall
		takes = Vector2(flats[id].tiles[0], flats[id].tiles[1])
		up = clampf(flats[id].up, 0.0, maxf(0.0, LOOKS[world.level.kind].tall / TILE - takes.y))
	var place := Rect2(Vector2(across - takes.x / 2.0, -up - takes.y) * TILE, takes * TILE)
	if half >= 0:
		place = Rect2(place.position + Vector2(place.size.x / 2.0 * half, 0), place.size * Vector2(0.5, 1.0))
	if textures.has(id) and half >= 0:
		var size: Vector2 = textures[id].get_size() * Vector2(0.5, 1.0)
		draw_texture_rect_region(textures[id], place, Rect2(Vector2(size.x * half, 0), size))
	elif textures.has(id):
		draw_texture_rect(textures[id], place, false)
	else:
		draw_rect(place, Color("17100f"))
		draw_rect(place.grow(-3.0), plain)


## The frame of a door, flush with the wall, and while it is open the piece of wall over it.
func _draw_door_frame(leaf: Dictionary) -> void:
	var gate: Dictionary = leaf.gate
	var tall: float = LOOKS[world.level.kind].tall
	if gate.open and not leaf.faint:
		var half: Vector2 = leaf.wall.orthogonal() * (gate.wide / 2.0 + 0.1) * TILE
		var up := Vector2(0, -tall)
		up.y -= lift_at(leaf.pos - leaf.wall * 8.0)
		var over := PackedVector2Array([laid * (leaf.pos - half) + up, laid * (leaf.pos + half) + up, laid * (leaf.pos + half + leaf.wall * TILE) + up, laid * (leaf.pos - half + leaf.wall * TILE) + up])
		var on_map := [leaf.pos - half, leaf.pos + half, leaf.pos + half + leaf.wall * TILE, leaf.pos - half + leaf.wall * TILE]
		var from: Vector2 = on_map[0].min(on_map[2])
		draw_polygon(over, [HOUSE_TOP if LOOKS[world.level.kind].top == "" else Color(1.5, 1.5, 1.5)], PackedVector2Array(on_map.map(func(point): return (point - from) / 362.0)), _top_paint)
		draw_line(over[0], over[1], Color("7a5638"), 2.5)
	_lean_on(leaf.pos, leaf.wall)
	if gate.open and not leaf.faint:
		draw_rect(Rect2(Vector2(-gate.wide / 2.0 * TILE, 2.0 - tall), Vector2(gate.wide * TILE, tall - 2.2 * TILE)), Color("4a332c"))
	var great: bool = gate.name == "bedroom"
	var id := "hall_gate" if great else "hall_door"
	if world.level.kind == "weigh_house":
		_draw_on_wall("weigh_gate_up" if gate.open else "weigh_gate", Vector2(gate.wide, 0.35 if gate.open else 2.0), 1.75 if gate.open else 0.0, Color("4a4348"))
	elif textures.has(id):
		var picture := _door_picture(id, gate)
		var size := picture.get_size()
		var scaled: float = flats[id].tiles[0] * TILE / size.x
		for part: Rect2 in LEAVES[id].frame:
			draw_texture_rect_region(picture, Rect2((part.position - Vector2(size.x / 2.0, size.y)) * scaled, part.size * scaled), part)
	else:
		_draw_on_wall(id, Vector2(gate.wide, 2.3), 0.0, Color("100c10") if gate.open else Color("5e3b2c"))
	if gate.has("colour"):
		_draw_bell(gate)
	draw_set_transform_matrix(Transform2D.IDENTITY)


## The leaf and its frame may be narrower than the way through the wall.
func _door_wide(gate: Dictionary) -> float:
	return minf(gate.wide, flats.hall_door.tiles[0]) if gate.has("colour") and flats.has("hall_door") else float(gate.wide)


func _door_picture(id: String, gate: Dictionary) -> Texture2D:
	return textures["hall_door_lit"] if id == "hall_door" and gate.get("lit", false) and textures.has("hall_door_lit") else textures[id]


## A leaf on its hinge. It swings into the wall, away from us; a door with one leaf hangs on the side where it hides nobody.
func _draw_leaf(leaf: Dictionary) -> void:
	var picture := _door_picture(leaf.id, leaf.gate)
	var size := picture.get_size()
	var scaled: float = flats[leaf.id].tiles[0] * TILE / size.x
	var right: Vector2 = leaf.wall.orthogonal()
	if laid.basis_xform(right).x < 0.0:
		right = -right
	var part: Rect2 = leaf.hung[0]
	var on_left: bool = leaf.hung[1] < 0 or leaf.hung[1] == 0 and right.dot(_nearer) >= 0.0
	var angle := smoothstep(0.0, 1.0, leaf.swing) * PI * 0.47
	var hinge: Vector2 = leaf.pos + right * ((part.position.x if on_left else part.end.x) - size.x / 2.0) * scaled
	var way: Vector2 = right * cos(angle) + leaf.wall * sin(angle) * (1.0 if on_left else -1.0)
	draw_set_transform_matrix(Transform2D(laid.basis_xform(way), Vector2.DOWN, laid * hinge - Vector2(0, lift_at(leaf.pos - leaf.wall * 8.0))))
	var place := Rect2(Vector2(0.0 if on_left else -part.size.x, part.position.y - size.y) * scaled, part.size * scaled)
	var shade := 1.0 - 0.35 * sin(angle)
	draw_texture_rect_region(picture, place, part, Color(shade, shade, shade, 0.3 if leaf.faint and right.dot(_nearer) * (-1.0 if on_left else 1.0) > 0.02 else 1.0))
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw_bell(of: Dictionary) -> void:
	_draw_on_wall("hall_bell_%s_rings" % of.colour if of.get("rings", false) else "hall_bell_" + of.colour, Vector2(0.3, 0.3), 2.32, ROPES[of.colour])


## The button for the rope or cord within reach hangs beside it, also where the wall it is on looks away from us.
func _draw_rope_button() -> void:
	var thing: Dictionary = world.usable()
	if thing.get("kind") != "rope":
		return
	var hangs := iso(thing.pos) + Vector2(0, -1.3 * TILE)
	var away := 1.0 if hangs.x >= iso(_shown(world.player)).x - 4.0 else -1.0  # on the side where the undertaker does not stand
	var at: Vector2 = get_canvas_transform() * hangs + Vector2(34.0 if away > 0.0 else -34.0 - Ink.hint_width("use"), 0)
	Ink.hint(front, "use", at, 30, Ink.on_pad, Color.WHITE)


## Whoever pulls a rope sees its door outlined in its colour for a moment, through walls and from every side. The outline of the door his
## lordship rings for stays until it has opened.
func _draw_door_glows() -> void:
	var level = world.level
	if not level.straight:
		return
	shine.draw_set_transform_matrix(get_canvas_transform())
	var shows: Dictionary = world.dungeon.shows if world.level.kind == "dampley_hall" and world.dungeon != null else {}
	for index: int in shows:
		var gate: Dictionary = level.gates[index]
		var there := clampf(shows[index] / 0.5, 0.0, 1.0)  # it fades at the end
		if there > 0.0:
			var out := Vector2(gate.along) if Vector2(gate.along).dot(_shown(world.player) - Level.middle(gate.tiles[0])) > 0.0 else -Vector2(gate.along)
			_draw_door_glow(gate, _door_foot(gate, out), -out, _door_wide(gate), there)
	for mat: Dictionary in level.mats:
		if (mat.get("lit", false) or mat.get("rings", false)) and not mat.get("open", false):
			_draw_door_glow(mat, Level.middle(mat.tile) + Vector2(mat.wall) * TILE * 0.5, Vector2(mat.wall), 2.0, 1.0)


func _draw_door_glow(of: Dictionary, foot: Vector2, wall: Vector2, wide: float, there: float) -> void:
	var color: Color = ROPES[of.colour]
	var half := wall.orthogonal() * wide * TILE / 2.0
	var ground := iso(foot - wall * 8.0) - iso(foot) + laid.basis_xform(wall) * 8.0  # it stands on the floor before it
	var up := Vector2(0, -2.35 * TILE)
	var corners := PackedVector2Array([iso(foot - half) + ground, iso(foot - half) + ground + up, iso(foot + half) + ground + up, iso(foot + half) + ground])
	corners.append(corners[0])
	there *= 0.85 + 0.15 * sin(world.time * 6.0)
	if absf(corners[2].x - corners[0].x) > 4.0:
		shine.draw_colored_polygon(corners.slice(0, 4), Color(color, 0.13 * there))
	for line: Array in [[34.0, 0.10], [24.0, 0.16], [15.0, 0.30], [6.0, 1.0]]:
		shine.draw_polyline(corners, Color(color, line[1] * there), line[0], true)


## A door only the servants use, behind its mat in the Bedroom.
func _draw_mat_door(front: Dictionary) -> void:
	_lean_on(front.pos, front.wall)
	var mat: Dictionary = front.what
	_draw_on_wall("hall_door_open" if mat.get("open", false) else "hall_door_lit" if mat.get("lit", false) else "hall_door", Vector2(2, 2.3), 0.0, Color("5e3b2c"))
	_draw_bell(mat)
	draw_set_transform_matrix(Transform2D.IDENTITY)


## A shut door exactly from its side: its upper edge and the narrow side that looks towards us.
func _draw_door_edge(leaf: Dictionary) -> void:
	var half: Vector2 = leaf.wall.orthogonal() * leaf.gate.wide * TILE / 2.0
	if half.dot(_nearer) < 0.0:
		half = -half
	var thick: Vector2 = leaf.wall * TILE * 0.18
	var up := Vector2(0, -2.3 * TILE)
	var wood: Color = Color("5a545e") if world.level.kind == "weigh_house" else Color("7a4c30")
	var over := PackedVector2Array([iso(leaf.pos - half) + up, iso(leaf.pos + half) + up, iso(leaf.pos + half + thick) + up, iso(leaf.pos - half + thick) + up])
	var end := PackedVector2Array([over[1], over[2], over[2] - up, over[1] - up])
	for face: Array in [[end, wood.darkened(0.35)], [over, wood]]:
		draw_colored_polygon(face[0], face[1])
		draw_polyline(face[0] + PackedVector2Array([face[0][0]]), Color("17100f"), 2.5)


## Its wall is cut off low, so that one sees the room: all that is left of the door are its posts and its sill, and nothing while it is open.
func _draw_door_behind(leaf: Dictionary) -> void:
	if leaf.gate.open:
		return
	_lean_on(leaf.pos, leaf.wall)
	var half: float = _door_wide(leaf.gate) * TILE / 2.0
	var color: Color = ROPES[leaf.gate.colour] if leaf.gate.has("colour") else Color("6a6470")
	if not leaf.gate.open:
		draw_rect(Rect2(-half, -26, half * 2.0, 26), Color("17100f"))
		draw_rect(Rect2(-half + 3, -23, half * 2.0 - 6, 20), Color("4a3029"))
		draw_rect(Rect2(-half + 3, -23, half * 2.0 - 6, 5), color if leaf.gate.has("colour") else color.darkened(0.3))  # the wire goes on along it
	for side: float in [-1.0, 1.0]:
		draw_rect(Rect2(side * half - 6.0, -42, 12, 44), Color("17100f"))
		draw_rect(Rect2(side * half - 4.0, -40, 8, 40), Color("5a4034"))
		draw_rect(Rect2(side * half - 4.0, -33, 8, 9), color.darkened(0.2))
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw_picture(front: Dictionary) -> void:
	_lean_on(front.pos, front.wall)
	_draw_on_wall(front.id, Vector2(0.7, 0.9), 1.25, Color("8a6a3a"), 0.0, front.half)
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw_scale_post(foot: Vector2) -> void:
	_draw_prop("weigh_scale_post", foot)


func _draw_scale_dial(foot: Vector2) -> void:
	draw_set_transform(iso(foot) + DIAL, 0.0, Vector2.ONE * 0.75)
	draw_dial(self, _scale_shows)
	draw_set_transform(Vector2.ZERO)


## The face of the Great Scale around the pin of its needle: that leans to whoever is heavier, and his side is lit. Every lump of fat fills one of
## the places on the side where it lies, and once all of a side are full, that pan is down. It hangs on the post and, during the fight, at the jar.
func draw_dial(on: CanvasItem, shows := 1.0) -> void:
	var tint := Color(1, 1, 1, shows)
	var more: float = _needles.get("more", 0.0)
	var yours: float = _needles.get("side", -1.0)
	Ink.draw(on, "weigh_dial", Vector2(-78, -84), 1.0, tint)
	for side: float in [-1.0, 1.0]:
		on.draw_circle(Vector2(51 * side, 2), 25.0, Color(LIT if more * yours * side > 0.03 else UNLIT, shows), true, -1.0, true)
		Ink.draw(on, "weigh_you" if side == yours else "weigh_him", Vector2(51 * side - 28, -26), 1.0, tint)
	var lie: Vector3i = _needles.get("lie", Vector3i.ZERO)
	for side: float in [-1.0, 1.0]:
		for i in lie.z:
			var at := Vector2.from_angle(-PI / 2.0 + LEANS * side * (i + 1) / lie.z) * 47.0
			var full: bool = i < (lie.x if side == yours else lie.y)
			on.draw_circle(at, 7.5 if full else 5.5, Color(Ink.INK, shows), true, -1.0, true)
			on.draw_circle(at, 5.3 if full else 3.4, Color((NEEDLE if side == yours else LIT) if full else UNLIT, shows), true, -1.0, true)
	_draw_needle(on, -PI / 2.0 + LEANS * more * yours + _needles.get("shakes", 0.0), 54.0 if lie.z == 0 else 37.0, NEEDLE, shows)
	on.draw_circle(Vector2.ZERO, 6.5, Color(Ink.INK, shows), true, -1.0, true)


static func _draw_needle(on: CanvasItem, angle: float, long: float, color: Color, shows := 1.0) -> void:
	var along := Vector2.from_angle(angle)
	var side := along.orthogonal()
	var shape := PackedVector2Array([along * long + side * 1.2, side * 6.0 - along * 12.0, -side * 6.0 - along * 12.0, along * long - side * 1.2])
	on.draw_colored_polygon(shape, Color(color, shows))
	shape.append(shape[0])
	on.draw_polyline(shape, Color(Ink.INK, shows), 2.8, true)


## How much lies on a plate, and with how much it goes down: the same needle as on the Great Scale, but flat.
func _draw_plate_dial(plate: Dictionary) -> void:
	var share := 1.0 if plate.get("down", false) else clampf(plate.get("on", 0.0) / world.dungeon.HEAVY, 0.0, 1.0)
	_needles[plate.tile] = move_toward(_needles.get(plate.tile, 0.0), share, get_process_delta_time() * 1.8)
	draw_set_transform_matrix(laid * Transform2D(turn_back(), risen(Level.middle(plate.tile))))
	draw_arc(Vector2.ZERO, 0.8 * TILE, deg_to_rad(150), deg_to_rad(390), 40, Ink.INK, 7.0, true)
	draw_arc(Vector2.ZERO, 0.8 * TILE, deg_to_rad(152), deg_to_rad(388), 40, Color("7d7264"), 4.0, true)
	var now: float = _needles[plate.tile]
	if now > 0.01:  # filled as far as the needle, for whoever stands on it hides most of that
		draw_arc(Vector2.ZERO, 0.8 * TILE, deg_to_rad(152), deg_to_rad(152 + 236 * now), 40, Color("c99b48") if share >= 1.0 else NEEDLE, 5.0, true)
	for k in 5:
		var out := Vector2.from_angle(deg_to_rad(150 + 60 * k))
		draw_line(out * 0.62 * TILE, out * 0.88 * TILE, Ink.INK, 9.0 if k == 4 else 5.0, true)
		draw_line(out * 0.65 * TILE, out * 0.85 * TILE, Color("c99b48") if k == 4 else Color("9a8d77"), 5.0 if k == 4 else 2.0, true)
	_draw_needle(self, deg_to_rad(150.0 + 240.0 * now), 0.72 * TILE, Color("c99b48") if share >= 1.0 else NEEDLE)
	draw_circle(Vector2.ZERO, 6.0, Ink.INK, true, -1.0, true)


## So that what lies flat still stands upright for whoever looks at it, from every side.
static func turn_back() -> float:
	return -turn - PI / 4.0


## What hangs on the post at the end of the rim: the beam and the chains. `tilt` belongs to the rules: 1 when your pan is all the way down.
func _draw_scale(post: Dictionary) -> void:
	var lean := 0.0
	var top := iso(post.pos) + Vector2(0, -180)
	var ends := []
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		lean = _tilts(side)
		var end := iso(post.pos + post.across * side * 4.0 * TILE) + Vector2(0, -180 - side * lean * 34.0)
		ends.append(end)
	var beam: Vector2 = ends[1] - ends[0] if ends[1].x > ends[0].x else ends[0] - ends[1]
	var wide := 617.0  # of the picture, from knob to knob
	draw_set_transform_matrix(Transform2D(beam / wide, Vector2.DOWN * maxf(0.75, beam.length() / wide), top))
	draw_texture(_texture("weigh_scale_beam", Color.WHITE), Vector2(-316, -65), Color(1, 1, 1, _scale_shows))
	draw_set_transform_matrix(Transform2D.IDENTITY)


## One of the three chains of a pan. Each has its own depth: those at the back run behind whoever stands on it.
func _draw_pan_chain(chain: Dictionary) -> void:
	var lean := _tilts(chain.side)
	_draw_chain(iso(chain.end) + Vector2(0, -180 - chain.side * lean * 34.0), iso(chain.hook), _scale_shows)


func _draw_chain(from: Vector2, to: Vector2, shows := 1.0) -> void:
	var picture: Texture2D = _texture("weigh_chain", Color.WHITE)
	var size := picture.get_size() * 0.5
	var long := from.distance_to(to)
	draw_set_transform(from, from.angle_to_point(to) - PI / 2.0)
	var done := 0.0
	while done < long:
		var part := minf(size.y, long - done)
		draw_texture_rect_region(picture, Rect2(-size.x / 2.0, done, size.x, part), Rect2(0, 0, size.x * 2.0, part * 2.0), Color(1, 1, 1, shows))
		done += part
	draw_set_transform(Vector2.ZERO)


## A bell rope. It gives way when it is pulled.
func _draw_rope(rope: Dictionary) -> void:
	var what: Dictionary = rope.what
	var since: float = world.time - what.get("tugged", -INF)
	var gives := 12.0 * sin(PI * since / 0.45) if since < 0.45 else 0.0
	draw_set_transform_matrix(_leaning(rope.pos, rope.wall) * Transform2D(0.0, Vector2(0.0, gives)))
	_draw_on_wall(rope.id, Vector2(0.14, 1.6), 0.85, ROPES[what.colour])
	draw_set_transform_matrix(Transform2D.IDENTITY)


## The floor of a house, in the tiles of the map: carpet, plates, grates, and boards that give way.
func _draw_house_floor() -> void:
	var level = world.level
	_draw_edges()
	draw_set_transform_matrix(laid)
	var folds := []
	for run: Rect2i in level.runners:
		var long := maxi(run.size.x, run.size.y)
		var along := Vector2(1, 0) if run.size.x > run.size.y else Vector2(0, 1)
		for i in long:
			var middle := (Vector2(run.position) + along * (i + 0.5) + Vector2(absf(along.y), absf(along.x))) * TILE
			if _shows(middle - Vector2(along.y, along.x) * 2.0):
				var last := i == long - 1
				var fold := i % 11 == 7 and _scatter(Vector2i(middle)) % 2 == 0
				_draw_on_floor("hall_runner_end" if i == 0 or last else "hall_runner", middle, Vector2(1, 2), Color("5a1f2b"), 1.0, -along if last else along)
				if fold:
					folds.append([middle, along])
	for fold: Array in folds:
		_draw_on_floor("hall_runner_fold", fold[0], Vector2(1, 2), Color.TRANSPARENT, 1.0, fold[1])
	for spill: Dictionary in level.spills:
		if _shows(Level.middle(spill.tile)):
			_draw_on_floor(spill.id, Level.middle(spill.tile), Vector2(1.5, 1.5), Color.TRANSPARENT)
	for i in level.mats.size():
		if _shows(Level.middle(level.mats[i].tile)):
			_draw_strip_of_carpet(i)
	for mat: Dictionary in level.mats:
		if _shows(Level.middle(mat.tile)):
			_draw_on_floor("hall_mat_" + mat.colour, Level.middle(mat.tile), Vector2(1.7, 1.0), ROPES[mat.colour], 1.0, Vector2(mat.wall).orthogonal())
			if mat.get("lit", false):
				_draw_waiting_mat(mat)
	for flight: Dictionary in level.stairs:
		var middle := (Vector2(flight.area.position) + Vector2(flight.area.size) / 2.0) * TILE
		if _is_seen(flight.area.position):
			var takes := Vector2(flight.area.size if flight.down.y != 0 else Vector2i(flight.area.size.y, flight.area.size.x))
			_draw_on_floor("hall_stairs" if level.kind == "dampley_hall" else "weigh_stairs", middle, takes, Color("4a3626"), 1.0, Vector2(flight.down).orthogonal(), takes)
			if level.kind == "weigh_house":  # brown on brown: the worn edge of every step
				var down := Vector2(flight.down)
				var wide := down.orthogonal() * takes.x * TILE * 0.41
				for k in range(1, 10):
					var edge := middle + down * (k / 9.0 - 0.5) * takes.y * TILE * 0.98
					draw_line(risen(edge - wide), risen(edge + wide), Color(0.05, 0.03, 0.03, 0.55), 5.0)
					draw_line(risen(edge - wide) - down * 6.0, risen(edge + wide) - down * 6.0, Color(0.85, 0.66, 0.42, 0.28), 3.0)
	for tile: Vector2i in level.boards:
		if _shows(Level.middle(tile)):
			_draw_on_floor("weigh_boards%d" % [0, 2, 3, 0, 2, 3, 1][_scatter(tile) % 7], Level.middle(tile), Vector2(1, 1), Color("8a6446"))
	for tile: Vector2i in level.gone:
		if _shows(Level.middle(tile)):
			_draw_on_floor("weigh_boards_gone%d" % (_scatter(tile) % 2), Level.middle(tile), Vector2(1, 1), Color("0b080a"))
	for plate: Dictionary in level.plates:
		if _shows(Level.middle(plate.tile)):
			_draw_on_floor("weigh_plate_down" if plate.get("down", false) else "weigh_plate", Level.middle(plate.tile), Vector2(2, 2), Color("5d5a62"))
			_draw_plate_dial(plate)
	for pan: Rect2i in level.pans:
		var middle := (Vector2(pan.get_center()) + Vector2(0.5, 0.5)) * TILE
		if _is_seen(pan.get_center()):
			var base: float = level.height_at(middle) * STOREY
			var rises := lift_at(middle) - base
			draw_circle(middle + _upward * base, (PAN + 0.12) * TILE, Color("17100f"))  # the hole it hangs in
			if rises > 0.0:  # and its side, as far as it stands out of it
				for k in int(rises):
					draw_circle(middle + _upward * (base + k), PAN * TILE, Color("5e4522") if k > 1 else Color("17100f"))
			for ring: Array in [] if textures.has("weigh_pan_floor") else [[PAN + 0.1, "17100f"], [PAN, "8f6c34"], [PAN - 0.18, "5e4522"], [PAN - 0.3, "85642f"], [PAN - 1.4, "8c6a33"]]:
				draw_circle(risen(middle), ring[0] * TILE, Color(ring[1]))
			_draw_on_floor("weigh_pan_floor", middle, Vector2.ZERO, Color.TRANSPARENT)
	for tile in level.vents:
		if _shows(Level.middle(tile)):
			_draw_on_floor("weigh_vent_hot" if level.hot.has(tile) else "weigh_vent", Level.middle(tile), Vector2(1.0, 1.0), Color("3a363c"))
	if not level.grates.is_empty():  # five tiles by five, laid with three by three
		var first := Vector2(level.grates.keys()[0])
		for tile: Vector2i in level.grates:
			first = first.min(Vector2(tile))
		for i in 9:
			var at := (first + Vector2(i % 3 + 0.5, i / 3 + 0.5) * 5.0 / 3.0) * TILE
			if _shows(at):
				_draw_on_floor("weigh_grate", at, Vector2(1.6, 1.6), Color("3a363c"), 0.95)
	draw_set_transform_matrix(Transform2D.IDENTITY)


## His lordship has rung for this door. Two of the four doors stand on walls that are cut low, so it is the mat that shines, as far as one counts
## as standing on it, and its ring runs out until the door opens.
func _draw_waiting_mat(mat: Dictionary) -> void:
	var lord: Node2D = world.dungeon.delve
	if lord == null:
		return
	var left: float = 1.0 if lord.bell.is_empty() else clampf(lord.bell.left / lord.rings_for(), 0.0, 1.0)
	var at := Level.middle(mat.tile)
	var glows := 0.5 + 0.5 * sin(world.time * 6.0)
	draw_set_transform_matrix(laid)
	var color: Color = ROPES[mat.colour].lightened(0.3)  # the same as the outline of its door
	draw_circle(at, lord.ON_MAT, Color(color, 0.22 + 0.2 * glows), true, -1.0, true)
	draw_arc(at, lord.ON_MAT, 0.0, TAU, 48, Ink.INK, 9.0, true)
	draw_arc(at, lord.ON_MAT, -PI / 2.0, -PI / 2.0 + TAU * left, 48, color, 5.0, true)


## From a mat to the bed. When he pulls at it, a fold runs along it and it slides off under your feet.
func _draw_strip_of_carpet(index: int) -> void:
	var mat: Dictionary = world.level.mats[index]
	var way := -Vector2(mat.wall)
	var long := 0
	while long < 8 and world.level.tile_at(mat.tile + Vector2i(way) * (long + 1)) == Level.FLOOR:
		long += 1
	var lord: Node2D = world.dungeon.delve
	var held: bool = lord != null and lord.get("strip") == index
	var since: float = 1.0 - clampf(lord.clock / (lord.FOLD if lord.mode == "fold" else lord.PULL_TIME), 0.0, 1.0) if held else 0.0
	var slides: float = 0.0
	if held:
		slides = 0.15 * since if lord.mode == "fold" else 0.15 + 0.85 * since
	for i in range(1, long + 1):
		var share := i + slides * long
		if share > long + 0.4:
			break
		_draw_on_floor("hall_runner_end" if i == 1 else "hall_runner", Level.middle(mat.tile) + way * share * TILE, Vector2(1, 2), Color("5a1f2b"), 1.0, way)
	if held and lord.mode == "fold":
		_draw_on_floor("hall_runner_fold", Level.middle(mat.tile) + way * (1.0 + (long - 1) * (1.0 - since)) * TILE, Vector2(1, 2), Color.TRANSPARENT, 1.0, way)


## The side of a gallery or a staircase, as far as it looks towards us.
func _draw_edges() -> void:
	var tall: float = LOOKS[world.level.kind].tall
	for edge: Dictionary in _edges_before if _light_up_next > 0 else _edges:
		if edge.out.dot(_nearer) <= 0.02 or not _shows(Level.middle(edge.tile)):
			continue
		var side_paint: Texture2D = _storeys[world.level.floor_near(edge.tile + Vector2i(edge.out))]
		var foot := []
		var top := []
		for i in 2:
			var at: Vector2 = laid * edge.ends[i]
			foot.append(at - Vector2(0, edge.low[i]))
			top.append(at - Vector2(0, edge.high[i]))
		var bright := Color(BANK_FACE * clampf(0.8 - laid.basis_xform(edge.out).x * 0.22, 0.5, 1.0), 1.0)
		var along: float = (edge.ends[0].x + edge.ends[0].y) / TILE
		var paint := PackedVector2Array([Vector2(along, 0.0), Vector2(along + 1.0, 0.0), Vector2(along + 1.0, (edge.high[1] - edge.low[1]) / tall), Vector2(along, (edge.high[0] - edge.low[0]) / tall)])
		for i in 4:
			paint[i].x = paint[i].x * TILE / 512.0
		if not edge.left.has(step) and way == 0:
			var before := _floors_before((edge.ends[0] + edge.ends[1]) / 2.0, minf(edge.low[0], edge.low[1]))
			var order := [0, 1, 2, 0, 2, 3]
			var corners := [top[0], top[1], foot[1], foot[0]]
			var low := bright.darkened(0.3)
			var tints := [bright, bright, low, low]
			edge.left[step] = [] if before.is_empty() else _cut_out(PackedVector2Array(order.map(func(i): return corners[i])), PackedColorArray(order.map(func(i): return tints[i])), PackedVector2Array(order.map(func(i): return paint[i])), before)
		if way == 0 and not edge.left[step].is_empty():  # a higher floor lies before some of it
			var left: Array = edge.left[step]
			for i in range(0, left[0].size(), 3):
				draw_primitive(left[0].slice(i, i + 3), left[1].slice(i, i + 3), left[2].slice(i, i + 3), side_paint)
			draw_line(top[0], top[1], Color(0.07, 0.04, 0.05, 0.9), 2.5)
			continue
		draw_polygon([foot[0], foot[1], foot[1] + Vector2(0, FOOT), foot[0] + Vector2(0, FOOT)], [Color(0.03, 0.02, 0.05, 0.6), Color(0.03, 0.02, 0.05, 0.6), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0)])
		if edge.high[0] - edge.low[0] > 1.0 and edge.high[1] - edge.low[1] > 1.0:
			draw_polygon([top[0], top[1], foot[1], foot[0]], [bright, bright, bright.darkened(0.3), bright.darkened(0.3)], paint, side_paint)
		else:  # beside the lowest step it is a triangle
			draw_primitive([top[0], top[1], foot[1] if edge.high[1] - edge.low[1] > 1.0 else foot[0]], [bright, bright, bright], [paint[0], paint[1], paint[2]], side_paint)
		draw_line(foot[0], foot[1], Color(0.07, 0.04, 0.05, 0.6), 3.0)
		draw_line(top[0], top[1], Color(0.07, 0.04, 0.05, 0.9), 2.5)


## `right`: where its right side points on the map. `fits`: made to fill this many tiles, whatever size it was drawn for.
func _draw_on_floor(id: String, at: Vector2, takes: Vector2, plain: Color, size := 1.0, right := Vector2(1, 0), fits := Vector2.ZERO) -> void:
	if textures.has(id) and flats.has(id):
		takes = fits if fits != Vector2.ZERO else Vector2(flats[id].tiles[0], flats[id].tiles[1]) * size
	var place := Rect2(-takes * TILE / 2.0, takes * TILE)
	var down := Vector2(-right.y, right.x)
	if not slopes.is_empty() and slopes.has(Level.tile_of(at)):  # on the stairs it lies as they do
		var ramp: Array = slopes[Level.tile_of(at)]
		var climbs: Vector2 = _upward * (ramp[1] * STOREY / TILE)
		draw_set_transform_matrix(laid * Transform2D(right + climbs * right.dot(Vector2(ramp[2])), down + climbs * down.dot(Vector2(ramp[2])), risen(at)))
	else:
		draw_set_transform_matrix(laid * Transform2D(right, down, risen(at)))
	if textures.has(id):
		draw_texture_rect(textures[id], place, false)
	elif plain.a > 0.0:
		draw_rect(place, Color("17100f"))
		draw_rect(place.grow(-4.0), plain)
	draw_set_transform_matrix(laid)


## The way into the Weigh House: an iron plate in the ground. It sinks with whoever stands on it.
func _draw_plate_outside() -> void:
	for thing: Dictionary in world.things:
		if thing.kind == "door" and thing.to == "weigh_house" and _screen.has_point(iso(thing.pos)):
			for id: String in ["weigh_door", "weigh_door_down"]:
				if not textures.has(id):
					textures[id] = load("res://art/dungeon/%s.png" % id)
			_draw_on_floor("weigh_door" if world.crossing.is_empty() else "weigh_door_down", thing.pos, Vector2(2.2, 2.2), Color.TRANSPARENT)
			draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw_lying() -> void:
	if world.level.straight:
		_draw_house_floor()
		_draw_way_out_light()
	for tile: Vector2i in world.level.tunnels:
		var at := Level.middle(tile)
		if _screen.has_point(iso(at)):
			_draw_prop("mole_clods%d" % (_scatter(tile) % 2), at, Color.WHITE, 0.8 + 0.05 * (_scatter(tile) % 5))
	for tile: Vector2i in _bits:
		var at := Level.middle(tile)
		if _screen.has_point(iso(at)):
			effects.draw_bits(self, at, _bits[tile], _scatter(tile))
	for thing: Dictionary in world.level.lies + world.dungeon.lies:
		if _screen.has_point(iso(thing.pos)):
			if art.props.has(thing.id):
				_draw_prop(thing.id, thing.pos, thing.get("tint", Color.WHITE), thing.get("size", 1.0))
			else:
				draw_set_transform(iso(thing.pos), 0.0, Vector2(1.0, 0.5))
				draw_circle(Vector2.ZERO, 34.0 * thing.get("size", 1.0), Color("120c0e"))
				draw_set_transform(Vector2.ZERO)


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
	if gourd.has("lump") or art.props.has("gourd"):
		_draw_sprite("weigh_lump" if gourd.has("lump") else "gourd", Vector2.ZERO)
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
	if blast.by == "delve":  # a shovelful of earth, and it comes apart on the way
		for i in 4:
			_draw_sprite("earth_heap" if i == 0 else "boulder", at + Vector2.from_angle(i * 2.1 + way * 5.0) * (0.0 if i == 0 else 20.0 + 14.0 * way), Color.WHITE if i == 0 else Color("a08468"), 0.55 if i == 0 else 0.42)
		return
	if blast.has("lump") or blast.by == "suet":
		draw_set_transform(at, way * 7.0, Vector2.ONE)
		_draw_sprite("weigh_lump", Vector2.ZERO, Color.WHITE, 1.1 if blast.has("lump") else 0.6)
		draw_set_transform(Vector2.ZERO)
		return
	if art.props.has("shell"):
		_draw_sprite("shell", at)
		return
	draw_circle(at, 15.0, Color(0.08, 0.05, 0.05))
	draw_circle(at, 12.5, Color("c9692a"))
	draw_circle(at + Vector2(-4, -4), 4.0, Color("f0a050"))


## His chain of office flies along its stripe, with the medal in front.
func _draw_medal(suet: Node2D) -> void:
	var out: float = smoothstep(0.55, 1.0, 1.0 - suet.windup_left / suet.stats.windup)
	var from := iso(suet.chain.from) - Vector2(0, 60)
	var to: Vector2 = from.lerp(iso(suet.chain.to) - Vector2(0, 14), out)
	if out > 0.02:
		_draw_chain(from, to)
		draw_set_transform(to, from.angle_to_point(to))
		_draw_sprite("weigh_medal", Vector2.ZERO)
		draw_set_transform(Vector2.ZERO)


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
		var strikes: bool = enemy is Digger and enemy.windup_left > 0.0  # a blind mole has no eyes for you, but it lashes out
		if strikes:  # his arms are up already, so it stands above them
			for part: Rect2 in [Rect2(-7, -66, 14, 27), Rect2(-7, -34, 14, 12)]:
				draw_rect(Rect2(top + part.position, part.size).grow(3.0), Color("17100f"))
				draw_rect(Rect2(top + part.position, part.size), Color("f0503a"))
			continue
		var mark := "!" if enemy.alert else ("?" if enemy.search_left > 0.0 else "")
		if enemy.stats.sighted and mark != "":
			draw_string_outline(ThemeDB.fallback_font, top + Vector2(-5, -4), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 6, Color(0, 0, 0, 0.7))
			draw_string(ThemeDB.fallback_font, top + Vector2(-5, -4), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("ff6a4d") if mark == "!" else Color("ffe08a"))


func _draw_front() -> void:
	var boss: Node2D = world.boss
	if not world.crossing.is_empty():
		front.draw_rect(Rect2(Vector2.ZERO, get_viewport_rect().size), Color(0.05, 0.03, 0.05, world.between_doors()))
	if boss != null and boss.awake:
		if boss.kind == "count" and boss.order != "":
			_draw_words(boss.order, iso(_shown(boss)) + Vector2(0, -285.0 * boss.size()))
		elif boss.kind == "morell" and boss.order != "" and boss.act_left > 0.0:
			_draw_words(boss.order, iso(_shown(boss)) + Vector2(0, -150))
	shine.queue_redraw()
	if world.over == "" and world.dungeon != null:
		_draw_rope_button()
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
	if player.burrowing:  # The Short Cut: only the earth moves
		_draw_prop("earth_heap", _shown(player) + player.dash_direction.orthogonal() * sin(world.time * 34.0) * 2.5, Color.WHITE, 0.8)
		_draw_spitting(_shown(player), player.dash_direction, 0.9)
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
	elif player.sore_left > player.HIT_GRACE - 0.2:
		pose = "hurt"
	elif player.tug_left > 0.0:  # at a bell rope: up and up, and down
		pose = "scoop"
		progress = ([6, 7, 8, 8, 4, 3, 3, 4][clampi(int((1.0 - player.tug_left / player.TUG) * 8.0), 0, 7)] + 0.5) / 12.0
	elif player.spraying or player.breathing:
		pose = "spray"
	elif player.scooping:
		pose = "scoop"
	elif seen.moving:
		pose = "walk"
	seen.facing = rad_to_deg(player.facing.angle())
	var tint := Color.WHITE
	if player.sore_left > 0.0:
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
					Beside.read(_page(file))
					_sprouting.append(_page(file))


## One is picked: it is taken, the rest may go.
func sprouted() -> void:
	var taken := _sprouting.map(func(file): return Beside.take(file))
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
	if enemy.thrown or enemy.toppled > 0.0:  # through the air, head over heels, or bowled over by The Brass Weight
		pose = "hurt"
		progress = 0.5
	elif enemy.sleep_left > 0.0:  # frame 12 of standing about is where they all blink: that, for as long as it takes
		pose = "idle"
		progress = 0.7
	if enemy.kind == "morell" and enemy.mode == "honours":
		pose = "salute"
	if enemy.kind in ["suet", "dampley"]:  # every move of theirs has a name of its own
		pose = {"rest": "walk" if seen.moving else "idle", "waits": "walk" if seen.moving else "waits", "sits": "sit"}.get(enemy.mode, enemy.mode)
		progress = clampf(1.0 - enemy.clock / enemy.stats.windup, 0.0, 1.0) if pose in ["help", "lean", "stamp", "chain", "pull", "diet", "reach", "pan", "fold", "nobody"] else -1.0
		if enemy.kind == "suet" and enemy.act == "attack" and enemy.act_left > 0.0 and enemy.mode == "rest":
			pose = "throw"
			progress = 1.0 - enemy.act_left / enemy.ACT_TIME
		elif pose == "fallen" and progress < 0.0 and enemy.clock > enemy.stats.windup - 0.45:
			pose = "fall"
			progress = (enemy.stats.windup - enemy.clock) / 0.45
		seen.facing = rad_to_deg(enemy.rush_direction.angle())
		if not _has_model(enemy.kind):  # until they are there
			id = "grub" if enemy.kind == "suet" else "tailcoat"
			pose = {"help": "windup", "lean": "windup", "stamp": "windup", "chain": "windup", "pull": "attack", "hang": "attack", "fall": "hurt", "fallen": "hurt", "throw": "attack", "waits": "idle", "diet": "windup", "reach": "windup", "pan": "windup", "fold": "windup", "lid": "attack", "nobody": "hurt", "sit": "idle"}.get(pose, pose)
		elif enemy.get("thin") == true and pose != "diet" and _has_model("suet_thin"):
			id = "suet_thin"
	if enemy.flat:  # a heap again, as before it got up
		pose = "rise"
		progress = 0.0
	if enemy is Digger and enemy.alert and enemy.sniff_left > 0.0:  # nose first: there it will go
		seen.facing = rad_to_deg(enemy.way.angle())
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
	if enemy is Digger and enemy.under:
		if enemy.get("at_home") != true:  # at home she lies too deep for that
			var lift := _raw_height(step, Level.tile_of(_nose(enemy))) if _bulges(enemy) else 0.0
			_draw_prop("earth_heap", _nose(enemy) + Vector2(sin(world.time * 30.0) * 3.0, 0), Color.WHITE, 0.85 * sqrt(enemy.grown), lift)
			if enemy.digging:
				_draw_spitting(_nose(enemy), enemy.way, 0.8 * enemy.grown, lift)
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
		at += flat_way(Vector2(7.0 * sin(swing), 0))
	for i in enemy.quills:  # stuck in it: its body hides how deep
		var out := Vector2.from_angle(-PI / 2.0 + (i - (enemy.quills - 1) / 2.0) * 0.42)
		_draw_spike(iso(at) + (out * 1.5 + Vector2.UP) * enemy.stats.radius * enemy.grown, out, 1.0)
	if _is_round(enemy):
		_draw_round_turnip(enemy, at, seen, tint)
	else:
		if effects.blows.has(enemy):
			stretch = effects.squash(enemy)
		var rings: bool = enemy.kind == "dampley" and enemy.mode == "reach" and _bell_rope_for(enemy, at, seen, progress)
		if rings:
			_draw_bell_rope(false)
		_draw_character(id, at, seen, pose, progress, tint, Content.FAMILY_COLORS[enemy.stats.family], enemy.stats.radius * 2.2, lift, 0.0, enemy.size() * _breath(enemy) if enemy.kind == "count" else SIZES[id] if enemy.kind in ["suet", "dampley"] else enemy.grown)
		if rings:
			_draw_bell_rope(true)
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


func _has_model(_id: String) -> bool:
	return false


func _cuff(_id: String, _at: Vector2, _seen: Dictionary, _move: String, _frame: int, _size_share: float) -> Array:
	return []


## His lordship reaches up, and a rope in the colour of the door he rings for comes down out of the dark into his sleeve.
func _bell_rope_for(lord: Node2D, at: Vector2, seen: Dictionary, progress: float) -> bool:
	var frame := int(progress * ROPE_FRAMES)
	var held := frame >= ROPE_HELD
	var cuff := _cuff("dampley", at, seen, "reach", maxi(frame, ROPE_HELD), SIZES.dampley)
	if cuff.is_empty():
		return false
	if _bell_rope.is_empty() or _bell_rope.gone or not held:
		_bell_rope = {"pos": at, "from": cuff[0], "colour": world.level.mats[lord._last].colour}
	_bell_rope.merge({"at": cuff[0], "high": cuff[1], "opens": cuff[2], "held": held, "seen": world.time, "gone": false, "up": 0.0}, true)
	if not held:
		var falls := clampf(progress * ROPE_FRAMES / (ROPE_HELD - 0.5), 0.0, 1.0)
		_bell_rope.up = ROPE_LONG * pow(1.0 - falls, 2.0) - 7.0 * sin(PI * clampf(falls * 3.0 - 2.0, 0.0, 1.0))
	return true


## Let go of, it springs back up.
func _draw_rope_going() -> void:
	var since: float = world.time - _bell_rope.seen
	_bell_rope.held = false
	_bell_rope.up = 26.0 * sin(PI * minf(since / 0.24, 0.5)) + ROPE_LONG * pow(maxf(since - 0.12, 0.0) / (ROPE_GOES - 0.12), 2.0)
	_draw_bell_rope(_is_before_him())


func _is_before_him() -> bool:
	return (_bell_rope.at - _bell_rope.pos).dot(_nearer) > 0.0


## What of it is behind him is drawn before he is, and the rest after. In his sleeve one does not see it.
func _draw_bell_rope(after: bool) -> void:
	var rope := _bell_rope
	var color: Color = ROPES[rope.colour].darkened(0.2)  # as its tassel is painted: nothing on it shines
	var grip: Vector2 = iso(rope.at) - Vector2(0, rope.high + rope.up)
	var top: Vector2 = iso(rope.from) - Vector2(0, rope.high + rope.up + ROPE_LONG)
	top.x += (grip.x - top.x) * 0.5
	var into: bool = rope.opens > 0.0 and (_is_before_him() or absf(grip.x - iso(rope.pos).x) > 30.0)  # nearer to the middle his cap is before it
	if after == (into if rope.held else _is_before_him()):
		var line := PackedVector2Array()
		var ink := PackedColorArray()
		var paint := PackedColorArray()
		var light := PackedColorArray()
		for i in 9:
			var share := i / 8.0
			var shown := smoothstep(ROPE_LONG, ROPE_LONG * 0.35, share * ROPE_LONG + rope.up)
			line.append(grip.lerp(top, share))
			ink.append(Color(Ink.INK, shown))
			paint.append(Color(color, shown))
			light.append(Color(color.lightened(0.18), shown))
		draw_polyline_colors(line, ink, 12.0, true)
		draw_polyline_colors(line, paint, 7.5, true)
		draw_polyline_colors(Transform2D(0.0, Vector2(-1.8, 0.0)) * line, light, 1.8, true)
		for i in range(1, int(ROPE_LONG / 11.0)):  # how it is twisted
			var at := grip.lerp(top, i * 11.0 / ROPE_LONG)
			draw_line(at + Vector2(-3.4, 2.6), at + Vector2(3.4, -2.6), Color(color.darkened(0.45), smoothstep(ROPE_LONG, ROPE_LONG * 0.35, i * 11.0 + rope.up)), 1.5, true)
	if after == _is_before_him():
		var id: String = "rope_" + rope.colour
		var picture: Vector2 = textures[id].get_size()
		var size := Vector2(flats[id].tiles[0], flats[id].tiles[1]) * TILE * 1.5 * Vector2(1.0, 0.55)
		var hangs := grip + Vector2(-size.x / 2.0, 17.0 if rope.held else -2.0)
		draw_texture_rect_region(textures[id], Rect2(hangs, size), Rect2(0.0, picture.y * 0.45, picture.x, picture.y * 0.55), Color(1, 1, 1, smoothstep(ROPE_LONG * 1.2, ROPE_LONG * 0.6, rope.up)))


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
	var wax := head
	if enemy.home_place >= 0 and world.holds_key(world.level.places[enemy.home_place]):  # and the key to the dungeon, beside it
		wax.x -= 25.0
		var key := head + Vector2(25, 0)
		draw_circle(key, 23.0, Color(0.08, 0.05, 0.08, 0.55))
		draw_set_transform(key, -0.5)
		Ink.draw(self, "key", Vector2(-20, -9.5), 0.48)
		draw_set_transform(Vector2.ZERO)
		head.x += 25.0  # he snores behind both
	draw_circle(wax, 21.0, Color(0.08, 0.05, 0.08, 0.55))
	Ink.draw(self, "wax", wax - Vector2(13, 13), 1.0)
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
		draw_cut(_sheet(id)[page], box, source, tint, at)
	else:
		_draw_out_of(mouth, _sheet(id)[page], box, source, tint)


## Somebody who stands at `at`, without what a gallery in front of him hides.
func draw_cut(texture: Texture2D, box: Rect2, source: Rect2, tint: Color, at: Vector2) -> void:
	var hidden := _hidden(at)
	if hidden == Vector2.ZERO:
		draw_texture_rect_region(texture, box, source, tint)
		return
	var foot := iso(at)
	var edge := func(x: float) -> float: return foot.y - lerpf(hidden.x, hidden.y, (x - foot.x) / _cut_wide * 0.5 + 0.5)
	var left := clampf(edge.call(box.position.x), box.position.y, box.end.y)
	var right := clampf(edge.call(box.end.x), box.position.y, box.end.y)
	if left <= box.position.y + 0.5 and right <= box.position.y + 0.5:
		return
	var points := PackedVector2Array([box.position, Vector2(box.end.x, box.position.y), Vector2(box.end.x, right), Vector2(box.position.x, left)])
	var places := PackedVector2Array()
	for point in points:
		places.append((source.position + (point - box.position) / box.size * source.size) / texture.get_size())
	draw_primitive(points, [tint, tint, tint, tint], places, texture)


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
