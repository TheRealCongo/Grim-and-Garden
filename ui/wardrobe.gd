extends Control
## The wardrobe: hats, coats and tools that long hours in the ground have earned. Looks only. The figure on the left tries on
## what you choose; what is still locked is a shape, and says what to do for it.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Peg := preload("res://ui/peg.gd")
const Outfit := preload("res://ui/outfit.gd")
const Ledger := preload("res://ledger.gd")

const FEET := Vector2(215, 563)
const SIZE := 0.62
const STAGE := Rect2(20, 90, 390, 500)
const ROWS := {"hat": Rect2(480, 113, 746, 88), "coat": Rect2(480, 226, 746, 154), "shovel": Rect2(480, 394, 746, 188)}
const OWN := {"hat": ["The Usual Hat", "It has seen things. Mostly dirt."], "coat": ["The Usual Coat", "Smells of work."], "shovel": ["The Usual Shovel", "The one Accounting keeps asking about."]}
const WORDS := {
	"turnip_top": "It still hums a little.", "bee_bonnet": "One of them stayed.", "halo": "Returned by its previous owner.", "nightcap": "Professional equipment.",
	"nest": "The tenant pays in eggs.", "duke_crown": "Heavy. Mostly the crown.", "widow_veil": "She had eight. She will not miss one.", "iron_cap": "Drains well.",
	"count_topper": "Smells of old lunch.", "gerald_bowler": "He has others.", "pumpkin_husk": "Seasonal. Once.", "merchant": "The pockets are full. The wallet is not.",
	"patchwork": "Every square was somebody's Sunday best.", "shroud": "Slightly used.", "dress_uniform": "For conduct. It does not say which.", "skeleton_suit": "Saves time later.",
	"gardener_smock": "The knees went first.", "groom_tails": "Never been to the altar.", "cook_apron": "Do not ask what the stains were called.", "old_livery": "It still expects a tip.",
	"rib_shovel": "There were some to spare.", "soup_ladle": "Serves one.", "dinner_fork": "The small one is for dessert.", "gilded_spade": "Digs exactly as well.",
	"plain_truth": "It is a plank.", "parasol": "In case of weather. Or moles.",
}

var rows := {}  # slot -> its pegs
var back: Plank
var picked: Peg
var characters := {}  # what the game has sprites for
var turned := 0.0  # how far the figure has turned, 0 its front, PI its back
var _aim := 0.0  # and where it is going
var _held := false  # by the mouse
var _dragged := 0.0
var _hop := 0.0
var _clock := 0.0


func _init() -> void:
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	characters = JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json")).characters
	for slot: String in Ledger.SLOTS:
		var pieces: Array = [""] + Ledger.TREATS.keys().filter(func(id): return Ledger.TREATS[id].slot == slot)
		var row: Rect2 = ROWS[slot]
		var step := row.size.x / pieces.size()
		rows[slot] = []
		for i in pieces.size():
			var peg := Peg.new(slot, pieces[i], Rect2(row.position + Vector2(step * i, 0), Vector2(step, row.size.y)).grow_individual(-1, 0, -1, 0))
			peg.pressed.connect(_choose.bind(peg))
			peg.focus_entered.connect(_pick.bind(peg))
			add_child(peg)
			rows[slot].append(peg)
	back = Plank.new("Back", Rect2(1088, 640, 158, 58), 0.025)
	back.pressed.connect(leave.emit)
	add_child(back)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var lists: Array = rows.values()
	for r in lists.size():
		var row: Array = lists[r]
		for i in row.size():
			_lead(row[i], row[i - 1], row[(i + 1) % row.size()], back if r == 0 else _over(row[i], lists[r - 1]), back if r == 2 else _over(row[i], lists[r + 1]))
	_lead(back, back, back, lists[2][-1], lists[0][-1])
	var fresh: Array = lists.reduce(func(all, row): return all + row, []).filter(func(peg): return peg.treat in Ledger.fresh)
	(fresh[0] if not fresh.is_empty() else rows.hat.filter(func(peg): return peg.is_worn())[0]).grab_focus()


func _lead(from: Control, left: Control, right: Control, up: Control, down: Control) -> void:
	from.focus_neighbor_left = from.get_path_to(left)
	from.focus_neighbor_right = from.get_path_to(right)
	from.focus_neighbor_top = from.get_path_to(up)
	from.focus_neighbor_bottom = from.get_path_to(down)


## The peg in another row that is closest above or below.
func _over(peg: Peg, row: Array) -> Peg:
	var best: Peg = row[0]
	for other: Peg in row:
		if absf(other.position.x + other.size.x / 2.0 - peg.position.x - peg.size.x / 2.0) < absf(best.position.x + best.size.x / 2.0 - peg.position.x - peg.size.x / 2.0):
			best = other
	return best


func _exit_tree() -> void:
	if picked != null and picked.treat != "":
		Ledger.looked_at(picked.treat)
	Ink.put_away()


func _pick(peg: Peg) -> void:
	if picked != null and picked != peg and picked.treat != "":
		Ledger.looked_at(picked.treat)  # it was new until you looked at the next one
	picked = peg


func can_wear(peg: Peg) -> bool:
	return peg.treat == "" or (peg.is_open() and Outfit.is_sewn(characters, peg.treat))


func _choose(peg: Peg) -> void:
	if not can_wear(peg):
		peg.shudder = 1.0
		Ink.sound("menu_refused")
		return
	Ledger.wear(peg.slot, "" if peg.is_worn() else peg.treat)
	Ink.sound("menu_confirm")
	_aim += TAU
	_hop = 1.0


func turn() -> void:
	_aim += PI
	Ink.sound("page_turn", 1.3)


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()
	elif event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()  # whoever is below this screen would start digging
	elif event.is_action_pressed("spin"):
		get_viewport().set_input_as_handled()
		turn()


## The figure can be taken by the shoulders.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed and STAGE.has_point(event.position):
			_held = true
			_dragged = 0.0
		elif _held and not event.pressed:
			_held = false
			if _dragged < 6.0:
				turn()
			else:
				_aim = roundf(turned / PI) * PI
	elif event is InputEventMouseMotion and _held:
		_dragged += absf(event.relative.x)
		turned += event.relative.x * 0.013
		_aim = turned


func _process(delta: float) -> void:
	_clock += delta
	turned = lerpf(turned, _aim, 1.0 - exp(-delta * 7.0))
	_hop = move_toward(_hop, 0.0, delta * 2.6)
	queue_redraw()


func _draw() -> void:
	Ink.draw(self, "x_wardrobe_back", Vector2.ZERO)
	Ink.poster(self, "The Wardrobe", Vector2(34, 58), 46)
	var mine := Ledger.TREATS.keys().filter(Ledger.has).size()
	var kept := "%d of %d pieces" % [mine, Ledger.TREATS.size()]
	Ink.write(self, kept, Vector2(1246 - Ink.width(kept, 22), 52), 22)
	Outfit.doll(self, Ledger.wearing, FEET - Vector2(0, sin(_hop * PI) * 26.0), SIZE, turned, 0.018 * sin(_clock * 1.1))
	Ink.write(self, "turn", Vector2(344 + Ink.hint(self, "spin", Vector2(336, 530), 30), 537), 20)
	_draw_bar()


## The writing in the ink below: what it is, or what to do for it.
func _draw_bar() -> void:
	if back.has_focus() or picked == null:
		Ink.poster(self, "Decent enough", Vector2(36, 656), 38, Ink.OCHRE)
		Ink.write(self, "The worms do not mind what you wear", Vector2(38, 692), 21, Ink.BONE)
		return
	var treat := picked.treat
	if treat == "":
		Ink.poster(self, OWN[picked.slot][0], Vector2(36, 656), 38, Ink.OCHRE)
		Ink.write(self, OWN[picked.slot][1], Vector2(38, 692), 21, Ink.BONE)
	elif picked.is_open():
		Ink.poster(self, Ledger.TREATS[treat].name, Vector2(36, 656), 38, Ink.OCHRE)
		Ink.write(self, WORDS[treat], Vector2(38, 692), 21, Ink.BONE)
	else:
		_draw_task(Ledger.TREATS[treat])
		return
	if not can_wear(picked):
		Ink.write(self, "Yours, but still at the tailor's", Vector2(720, 676), 21, Ink.PALE)
	elif treat != "" or not picked.is_worn():
		var x := 760.0 + Ink.hint(self, "take", Vector2(752, 668), 34)
		Ink.write(self, "take it off" if picked.is_worn() else "put it on", Vector2(x + 4, 677), 24, Ink.BONE)
	else:
		Ink.write(self, "you are wearing it", Vector2(752, 676), 21, Ink.PALE)


func _draw_task(info: Dictionary) -> void:
	Ink.write(self, "?  ?  ?", Vector2(38, 652), 34, Ink.PALE, Ink.tall)
	Ink.write(self, info.hint, Vector2(38, 692), Ink.fitting(info.hint, 600, 25), Ink.BONE)
	var part := 60 if info.has("minutes") else 1
	var have: int = mini(Ledger.count(info.count), info.need) / part
	var need: int = info.need / part
	var text := "%d of %d%s" % [have, need, " minutes" if part == 60 else ""] if need > 1 else "not yet"
	Ink.write(self, text, Vector2(690, 658), 25, Ink.OCHRE, Ink.tall)
	if need > 1:  # a grave being filled in
		var box := Rect2(690, 674, 340, 16)
		draw_rect(box, Color("4a3a48"))
		draw_rect(Rect2(box.position, Vector2(box.size.x * have / need, box.size.y)), Ink.RUST)
		draw_polyline(PackedVector2Array([box.position + Vector2(-3, 1), box.position + Vector2(box.size.x + 2, -2), box.end + Vector2(3, 1), box.position + Vector2(-1, box.size.y + 2), box.position + Vector2(-3, 1)]), Ink.BONE, 2.2, true)
