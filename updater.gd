extends Node
## Looks for a newer version on the game's GitHub page, every time the game is launched, and tells nobody anything about the player. Only when
## fetch() is called does it get one: download beside the game, check against the SHA-256 that GitHub names, unpack, swap the files
## and start the new game. Until the swap nothing of the old game is touched, and a swap that goes wrong is taken back.
## Knows nothing about the rest of the game. ui/update_card.gd shows what it is doing.

const STALLED := 45.0  # seconds without a single byte
const PATIENCE := 90.0  # seconds the new game may take to say that it is there
const ROOM := 3.5  # times the size of the download has to be free on the disk
const FOLDER := "grim_garden_update"  # beside the game while it works; nothing else is ever deleted
const OLD := ".before_update"
const PIECE := 1 << 20

static var home := "https://github.com/TheRealCongo/Grim-and-Garden/"
static var source := "https://api.github.com/repos/TheRealCongo/Grim-and-Garden/releases?per_page=10"
static var notes := "user://updates.json"  # what GitHub said the last time
static var sign_file := "user://update_arrived"  # the new game leaves it for the old one
static var active := OS.has_feature("template") and OS.get_name() == "Windows"  # never in the developers' version

static var heard := false  # since this launch GitHub has answered; coming back to the title does not ask again

var found := {}  # {version, url, size, digest} of a newer release
var state := "idle"  # "loading", "checking", "unpacking", "swapping", "starting", "failed", "done"
var part := 0.0  # 0..1 of the present state
var why := ""  # it failed
var by_hand := false  # and only the download page can help
var answer := ""  # what became of the last question: "asking", "newer", "newest" or "unreached"
var _ask: HTTPRequest = null
var _load: HTTPRequest = null
var _thread: Thread = null
var _stop := false
var _last := [0, 0.0]  # [bytes, seconds since there were more]
var _child := 0
var _swapped: Array = []  # [the game's file, what it is called now, where the new one came from]
var _waited := 0.0
var _still: Array = []  # [who holds still while the files change places, the process mode it had]


static func version() -> String:
	return str(ProjectSettings.get_setting("application/config/version"))


## [beta or not, numbers], or nothing if this is not one of our version names. "BETA 1.1" and the tag "BETA-1.1" are the same.
static func read_version(text: String) -> Array:
	var pattern := RegEx.create_from_string("(?i)^\\s*(?:v|(beta)[ _-]*)?(\\d+(?:\\.\\d+){0,3})\\s*$")
	var hit := pattern.search(text)
	if hit == null:
		return []
	var numbers := []
	for number in hit.get_string(2).split("."):
		numbers.append(int(number))
	numbers.resize(4)
	return [0 if hit.get_string(1) != "" else 1, numbers.map(func(number): return 0 if number == null else number)]


static func is_newer(one: String, than: String) -> bool:
	var a := read_version(one)
	var b := read_version(than)
	if a.is_empty() or b.is_empty():
		return false
	return a[0] > b[0] or a[0] == b[0] and a[1] > b[1]


## The game has started. Says so to an old one that may be waiting, and clears away what an update left.
static func arrived() -> void:
	if not active or not OS.has_feature("template"):  # there the folder is not ours, but Godot's
		return
	var file := FileAccess.open(sign_file, FileAccess.WRITE)
	if file != null:
		file.store_string(version())
		file.close()
	_sweep()


## Only ever our own folder and the files we put aside. What is still in use goes the next time.
static func _sweep() -> void:
	var beside := OS.get_executable_path().get_base_dir()
	_clear(beside.path_join(FOLDER))
	for file in DirAccess.get_files_at(beside):
		if file.ends_with(OLD) and FileAccess.file_exists(beside.path_join(file.trim_suffix(OLD))):
			DirAccess.remove_absolute(beside.path_join(file))


static func _clear(folder: String) -> void:
	if not DirAccess.dir_exists_absolute(folder):
		return
	for file in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder.path_join(file))
	for inside in DirAccess.get_directories_at(folder):
		_clear(folder.path_join(inside))
	DirAccess.remove_absolute(folder)


func _init() -> void:
	process_mode = PROCESS_MODE_ALWAYS


## Asks GitHub, once for each launch of the game.
func look() -> void:
	if not active or _ask != null:
		return
	if heard:
		_recall()
		return
	answer = "asking"
	_ask = HTTPRequest.new()
	_ask.timeout = 15.0
	_ask.body_size_limit = 1 << 21
	_ask.request_completed.connect(_heard)
	add_child(_ask)
	if _ask.request(source, ["User-Agent: grim-and-garden", "Accept: application/vnd.github+json"]) != OK:
		hush()
		answer = "unreached"
		_recall()


## Asks again, because somebody wants to know now.
func ask() -> void:
	heard = false
	look()


## Somebody is about to act on what was found: it must not change under their nose any more.
func hush() -> void:
	if _ask != null:
		_ask.cancel_request()
		_ask.queue_free()
		_ask = null
		answer = ""


## What GitHub said the last time. Not while a question is on its way: the note on the title would keep the old answer.
func _recall() -> void:
	var known: Variant = JSON.parse_string(FileAccess.get_file_as_string(notes)) if FileAccess.file_exists(notes) else null
	if known is Dictionary and known.get("found") is Dictionary and _is_good(known.found) and is_newer(known.found.version, version()):
		found = known.found


func _heard(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	_ask.queue_free()
	_ask = null
	var parser := JSON.new()
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or parser.parse(body.get_string_from_utf8()) != OK or not parser.data is Array:
		answer = "unreached"
		_recall()  # offline or turned away: that is no answer, so the last one holds and the next title asks again
		return
	heard = true
	found = _newest(parser.data)
	answer = "newest" if found.is_empty() else "newer"
	_remember()


## The newest release that is newer than this game and has a zip with a checksum.
func _newest(releases: Array) -> Dictionary:
	var best := {}
	for release: Variant in releases:
		if not release is Dictionary or release.get("draft") == true or not is_newer(str(release.get("tag_name")), str(best.get("version", version()))):
			continue
		var assets: Variant = release.get("assets")
		for asset: Variant in assets if assets is Array else []:
			if not asset is Dictionary or not str(asset.get("name")).to_lower().ends_with(".zip"):
				continue
			var one := {"version": str(release.tag_name).replace("-", " "), "url": str(asset.get("browser_download_url")), "size": float(asset.get("size", 0.0)), "digest": str(asset.get("digest")).to_lower()}
			if _is_good(one):
				best = one
				break
	return best


static func _is_good(one: Dictionary) -> bool:
	return str(one.get("url")).begins_with(home + "releases/download/") and RegEx.create_from_string("^sha256:[0-9a-f]{64}$").search(str(one.get("digest"))) != null and float(one.get("size", 0.0)) > 0.0 and not read_version(str(one.get("version"))).is_empty()


func _remember() -> void:
	var file := FileAccess.open(notes, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify({"found": found}))


# ---------------------------------------------------------------- getting it

static func beside() -> String:
	return OS.get_executable_path().get_base_dir()


func is_busy() -> bool:
	return state not in ["idle", "failed"]


## Up to here nothing has happened to the old game.
func can_stop() -> bool:
	return state in ["loading", "checking", "unpacking"]


func fetch() -> void:
	if not OS.has_feature("template") or is_busy() or found.is_empty():
		return
	why = ""
	by_hand = false
	_stop = false
	part = 0.0
	var folder := beside().path_join(FOLDER)
	_clear(folder)
	DirAccess.make_dir_absolute(folder)
	var trial := FileAccess.open(folder.path_join("trial"), FileAccess.WRITE)
	if trial == null:
		_fail("The game may not write in its own folder.", true)
		return
	trial.close()
	var free := DirAccess.open(folder).get_space_left()
	if free < found.size * ROOM:
		_fail("There is not enough room on the disk. It needs %.1f GB for a moment." % (found.size * ROOM / 1e9))
		return
	_load = HTTPRequest.new()
	_load.use_threads = true
	_load.download_chunk_size = PIECE
	_load.download_file = folder.path_join("new.zip")
	_load.request_completed.connect(_loaded)
	add_child(_load)
	_last = [0, 0.0]
	state = "loading"
	if _load.request(found.url, ["User-Agent: grim-and-garden"]) != OK:
		_fail("The download did not start.")


## Before the swap only: puts everything back as it was.
func stop() -> void:
	if not can_stop():
		return
	_end_work()
	_clear(beside().path_join(FOLDER))
	state = "idle"


func _end_work() -> void:
	_stop = true
	if _load != null:
		_load.cancel_request()
		_load.queue_free()
		_load = null
	if _thread != null:
		_thread.wait_to_finish()
		_thread = null


func _fail(reason: String, only_by_hand := false) -> void:
	_end_work()
	_clear(beside().path_join(FOLDER))
	_go_on()
	state = "failed"
	why = reason
	by_hand = only_by_hand


func _exit_tree() -> void:
	if can_stop():
		stop()


func _loaded(result: int, code: int, _headers: PackedStringArray, _body: PackedByteArray) -> void:
	if state != "loading":
		return
	if result != HTTPRequest.RESULT_SUCCESS:
		_fail("The download broke off.")
	elif code != 200:
		found.size = 0.0  # it has been taken down: ask again the next time
		heard = false
		DirAccess.remove_absolute(notes)
		_fail("The new version is not there any more. (%d)" % code)
	else:
		_load.queue_free()
		_load = null
		state = "checking"
		part = 0.0
		_thread = Thread.new()
		_thread.start(_work.bind(beside().path_join(FOLDER), str(found.digest).trim_prefix("sha256:"), int(found.size)))


func _process(delta: float) -> void:
	match state:
		"loading":
			var bytes := _load.get_downloaded_bytes()
			part = clampf(bytes / float(found.size), 0.0, 1.0)
			_last = [bytes, 0.0 if bytes != _last[0] else _last[1] + delta]
			if _last[1] > STALLED:
				_fail("The download has stopped moving.")
		"checking", "unpacking":
			if not _thread.is_alive():
				var said: String = _thread.wait_to_finish()
				_thread = null
				if said != "":
					_fail(said)
				else:
					state = "swapping"  # one picture that says so, then it happens
					_waited = 0.0
		"swapping":
			_waited += delta
			if _waited > 0.2:
				if _still.is_empty():
					_hold_still()  # what this picture still asks for comes out of the old files
				else:
					_swap()
		"starting":
			_waited += delta
			if FileAccess.file_exists(sign_file):
				state = "done"
				get_tree().quit()
			elif not OS.is_process_running(_child):
				_swap_back()
				_fail("The new version did not start, so the old one is back.")
			elif _waited > PATIENCE:  # it runs, but slowly
				state = "done"
				get_tree().quit()


# ---------------------------------------------------------------- in the thread

func _work(folder: String, digest: String, size: int) -> String:
	var path := folder.path_join("new.zip")
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_length() != size:
		return "The download did not arrive whole."
	var sum := HashingContext.new()
	sum.start(HashingContext.HASH_SHA256)
	while file.get_position() < size:
		if _stop:
			return "Stopped."
		sum.update(file.get_buffer(mini(PIECE * 4, size - file.get_position())))
		set_deferred("part", file.get_position() / float(size))
	if sum.finish().hex_encode() != digest:
		return "The download is not what GitHub says it should be. It was thrown away."
	set_deferred("state", "unpacking")
	set_deferred("part", 0.0)
	var into := folder.path_join("new")
	DirAccess.make_dir_absolute(into)
	var said := unpack(file, into)
	file.close()
	if said == "":
		DirAccess.remove_absolute(path)
	return said


## Writes the files of a zip into a folder, all side by side and piece by piece, for they are larger than anybody's memory should
## have to be. The zip's own folder names are dropped. Gives what went wrong, or nothing.
func unpack(zip: FileAccess, into: String) -> String:
	const BROKEN := "The new version cannot be unpacked."
	var end := maxi(zip.get_length() - 65557, 0)
	zip.seek(end)
	var tail := zip.get_buffer(zip.get_length() - end)
	var at := tail.size() - 22
	while at >= 0 and tail.decode_u32(at) != 0x06054b50:
		at -= 1
	if at < 0:
		return BROKEN
	var count := tail.decode_u16(at + 10)
	zip.seek(tail.decode_u32(at + 16))
	var files := []
	for i in count:
		var head := zip.get_buffer(46)
		if head.size() < 46 or head.decode_u32(0) != 0x02014b50:
			return BROKEN
		var name_of := zip.get_buffer(head.decode_u16(28)).get_string_from_utf8()
		zip.seek(zip.get_position() + head.decode_u16(30) + head.decode_u16(32))
		if not name_of.ends_with("/"):
			files.append({"name": name_of.get_file(), "way": head.decode_u16(10), "crc": head.decode_u32(16), "packed": head.decode_u32(20), "size": head.decode_u32(24), "at": head.decode_u32(42)})
	for one: Dictionary in files:
		if not one.name.is_valid_filename() or one.way not in [0, 8] or 0xffffffff in [one.packed, one.size, one.at] or files.any(func(other): return other != one and other.name.to_lower() == one.name.to_lower()):
			return BROKEN
	var whole: float = maxf(files.reduce(func(sum, one): return sum + one.size, 0.0), 1.0)
	var done := 0.0
	for one: Dictionary in files:
		zip.seek(one.at)
		var head := zip.get_buffer(30)
		if head.size() < 30 or head.decode_u32(0) != 0x04034b50:
			return BROKEN
		zip.seek(one.at + 30 + head.decode_u16(26) + head.decode_u16(28))
		var out := FileAccess.open(into.path_join(one.name), FileAccess.WRITE)
		if out == null:
			return "The new version could not be written down."
		var left: int = one.packed
		var got := 0
		var stream := StreamPeerGZIP.new()
		if one.way == 8:  # the zip holds the bare stream; in front of it goes what a .gz file begins with
			stream.start_decompression(false, PIECE * 4)
			stream.put_data(PackedByteArray([0x1f, 0x8b, 8, 0, 0, 0, 0, 0, 0, 255]))
		while left > 0 or got < one.size:
			if _stop:
				return "Stopped."
			var piece := zip.get_buffer(mini(PIECE, left))
			if piece.is_empty() and left > 0:
				return BROKEN
			left -= piece.size()
			var before := got
			if one.way == 0:
				got += piece.size()
				out.store_buffer(piece)
			else:
				if left == 0:  # and behind it what one ends with, so that the sum gets checked
					piece.resize(piece.size() + 8)
					piece.encode_u32(piece.size() - 8, one.crc)
					piece.encode_u32(piece.size() - 4, one.size)
				while true:
					var gave := stream.put_partial_data(piece)
					if gave[0] != OK:
						return BROKEN
					piece = piece.slice(gave[1])
					var some := stream.get_available_bytes()
					if some > 0:
						out.store_buffer(stream.get_data(some)[1])
						got += some
					if piece.is_empty() or gave[1] == 0 and some == 0:
						break
				if not piece.is_empty() or left == 0 and got != one.size:
					return BROKEN
			if out.get_error() != OK or got > one.size:
				return "The new version could not be written down."
			if left == 0 and got == before and got < one.size:
				return BROKEN
			done += got - before
			set_deferred("part", done / whole)
		out.close()
	return ""


# ---------------------------------------------------------------- the swap

## The whole game, menus and sounds too, so that nobody loads anything any more. Only the updater goes on.
func _hold_still() -> void:
	for child in get_tree().root.get_children():
		_still.append([child, child.process_mode])
		child.process_mode = PROCESS_MODE_DISABLED


func _go_on() -> void:
	for one: Array in _still:
		if is_instance_valid(one[0]):
			one[0].process_mode = one[1]
	_still.clear()


## Everything into its place at once, or everything back. From here on the running game must not load anything any more: its
## files are other ones now, and a picture it does not find ends in a crash. That is why it holds still, and this is the last thing it does.
func _swap() -> void:
	var new := beside().path_join(FOLDER).path_join("new")
	var exe := OS.get_executable_path().get_file()
	var files := DirAccess.get_files_at(new)
	var exes := Array(files).filter(func(file): return file.get_extension().to_lower() == "exe" and file.get_basename() + ".pck" in files)
	if exes.size() != 1:
		_fail("The new version is not packed the way we know.")
		return
	var name_of: String = exes[0].get_basename()
	_swapped.clear()
	for file in files:  # whoever has renamed the game keeps the name
		var here := beside().path_join(exe.get_basename() + "." + file.get_extension() if file.get_basename() == name_of and file.get_extension().to_lower() in ["exe", "pck"] else file)
		if not _put(here, new.path_join(file)):
			_swap_back()
			_fail("The game's files are in use. Nothing was changed.", true)
			return
	DirAccess.remove_absolute(sign_file)
	_child = OS.create_process(OS.get_executable_path(), ["--audio-driver", "Dummy"] if AudioServer.get_driver_name() == "Dummy" else [])  # what was silent stays silent
	if _child <= 0:
		_swap_back()
		_fail("The new version did not start, so the old one is back.")
		return
	state = "starting"
	_waited = 0.0


func _put(here: String, from: String) -> bool:
	var aside := ""
	if FileAccess.file_exists(here):
		aside = here + OLD
		DirAccess.remove_absolute(aside)
		if not _move(here, aside):
			return false
	_swapped.append([here, aside, from])
	return _move(from, here)


## A virus scanner may hold a new file for a moment.
static func _move(from: String, to: String) -> bool:
	for i in 20:
		if DirAccess.rename_absolute(from, to) == OK:
			return true
		OS.delay_msec(100)
	return false


func _swap_back() -> void:
	_swapped.reverse()
	for one: Array in _swapped:
		if one[1] == "":
			DirAccess.remove_absolute(one[0])
		elif FileAccess.file_exists(one[1]):
			_move(one[0], one[2])
			_move(one[1], one[0])
	_swapped.clear()
