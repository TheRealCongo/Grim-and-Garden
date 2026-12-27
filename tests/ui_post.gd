extends "res://tests/ui_shots.gd"
## The report form, the name on the headstone and the newspaper, with real key, mouse and pad events. The form sends to
## tests/fake_relay.mjs on this PC, which has to run already:
##   godot --path . --fixed-fps 60 --disable-vsync -s tests/ui_post.gd -- <picture folder> <port of the fake relay> <its file>

const Report := preload("res://ui/report.gd")
const Seeds := preload("res://seeds.gd")
const NameCard := preload("res://ui/name_card.gd")
const News := preload("res://ui/news.gd")
const UpdateCard := preload("res://ui/update_card.gd")
const Updater := preload("res://updater.gd")
const BOOKS := "user://test_post_ledger.json"
const Letters := preload("res://ui/letters.gd")
const Tools := preload("res://tools.gd")
const TEXT := "I hit @Gerald and he said: https://nothing.example"

var relay := ""
var noted := ""


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	relay = "http://127.0.0.1:%s" % words[1]
	noted = words[2]
	_sweep()
	seed(5)
	await process_frame
	if words.size() < 4 or words[3] == "form":
		await _form()
		await _form_in_a_run()
	if words.size() < 4 or words[3] == "names":
		await _names()
	if words.size() < 4 or words[3] == "news":
		await _news()
	if words.size() < 4 or words[3] == "update":
		await _update()
		await _asks()
	if words.size() < 4 or words[3] in ["update", "look_now"]:
		await _look_now()
	_sweep()
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d POST CHECKS PASSED" % passed)
	quit(1 if failures else 0)


func fresh_title() -> Control:
	var progress = load("res://progress.gd").new()
	progress.path = ""
	progress.seeds = 29
	progress.runs = 9
	progress.keys.assign(["duke", "widow", "morell"])
	var title := _open_title(progress)
	Settings.open(SETTINGS)
	Settings.change("pause_away", false)
	return title


## Types like a person: every letter is a key with its sign.
func type(text: String) -> void:
	for letter in text:
		var event := InputEventKey.new()
		event.unicode = letter.unicode_at(0)
		event.keycode = OS.find_keycode_from_string(letter.to_upper())
		event.physical_keycode = event.keycode
		event.pressed = true
		Input.parse_input_event(event)
		await process_frame
		event = event.duplicate()
		event.pressed = false
		Input.parse_input_event(event)
	await wait(0.05)


## In real seconds: the network does not keep to the frames.
func answer(form: Control, longest := 20.0) -> void:
	var from := Time.get_ticks_msec()
	while form.state == "sending" and Time.get_ticks_msec() - from < longest * 1000.0:
		await process_frame


func _form() -> void:
	Report.dev = false
	check(Report.ADDRESS.begins_with("https://") and Report.is_open(), "a release knows where to send it")
	Report.address = ""
	var title := fresh_title()
	await wait(0.2)
	check(not title.planks.has("report"), "a release without an address has no button")
	title.queue_free()
	await wait(0.1)
	Report.dev = true
	title = fresh_title()
	await wait(1.2)
	await picture("p_title")
	title.planks.greenhouse.grab_focus()
	await key(KEY_D)
	check(focus() == title.planks.report, "right of the greenhouse, in the corner, hangs this one")
	await pad(JOY_BUTTON_DPAD_DOWN)
	check(focus() == title.planks.dig, "and down leads back")
	await click(middle(title.planks.report))
	await wait(0.4)
	var form: Control = title.screen
	check(form.get_script() == Report and focus() == form.field, "a click opens the form, ready to write")
	await picture("p_form_empty")
	await click(middle(form.send))
	check(form.state == "writing" and form.said != "", "an empty one is not sent")
	await click(middle(form.field))
	await point(middle(form.back))
	check(focus() == form.field, "a mouse that lies on a button does not take the pen away")
	await type(TEXT)
	check(form.field.text == TEXT, "wasd, f, p and r are only letters here: " + form.field.text)
	await key(KEY_ENTER)
	await type("The end.")
	check(form.field.text == TEXT + "\nThe end.", "Enter begins a new line")
	await key(KEY_BACKSPACE)
	check(form.field.text.ends_with("The end"), "Backspace takes one back")
	await key(KEY_TAB)
	check(focus() == form.send, "Tab leads on")
	await key(KEY_W)
	check(focus() == form.field, "and up goes back")
	var visited := {}
	await key(KEY_ESCAPE)
	check(title.screen == form and focus() == form.send, "Escape leaves the writing, not the form")
	for way in [KEY_D, KEY_D, KEY_S, KEY_D, KEY_A, KEY_W, KEY_W]:
		visited[focus()] = true
		await key(way)
		check(form.is_ancestor_of(focus()), "the keys stay on the form")
	check(visited.size() >= 4, "and reach everything")
	await click(middle(form.kinds.idea))
	check(Report.kind == "idea" and focus() == form.field, "an idea instead of a bug")
	await picture("p_form")
	# no network, and the words stay
	Report.address = "http://127.0.0.1:8792/ok"
	await click(middle(form.send))
	await wait(0.05)
	check(form.state == "sending" or form.said != "", "it is on its way")
	await answer(form)
	check("cannot be reached" in form.said and form.field.text.begins_with(TEXT) and form.state == "writing", "no network: " + form.said)
	await wait(0.6)
	await picture("p_form_offline")
	for pair in [["/limit", "Too many"], ["/broken", "bad day (502)"], ["/rubbish", "bad day (200)"]]:
		Report.address = relay + pair[0]
		await click(middle(form.send))
		await answer(form)
		check(pair[1] in form.said and form.state == "writing" and form.field.text.begins_with(TEXT), pair[0] + ": " + form.said)
	Report.address = relay + "/silent"
	form._post.timeout = 1.5
	await click(middle(form.send))
	await wait(0.1)
	await click(middle(form.send))
	check(form.state == "sending", "a second press while it is on its way does nothing")
	await answer(form)
	check("Nobody answered" in form.said and form.field.text.begins_with(TEXT), "timeout: " + form.said)
	await key(KEY_ESCAPE)
	await key(KEY_ESCAPE)
	check(title.screen == null and focus() == title.planks.report, "Escape closes it")
	await key(KEY_ENTER)
	await wait(0.2)
	form = title.screen
	check(form.field.text.begins_with(TEXT), "and the words are still there the next time")
	Report.address = relay + "/ok"
	await click(middle(form.send))
	await answer(form)
	check(form.state == "sent" and "number 41" in form.said and Report.draft == "", "it arrived: " + form.said)
	await wait(0.4)
	await picture("p_form_sent")
	var got: Array = JSON.parse_string(FileAccess.get_file_as_string(noted))
	var issue: Dictionary = got[-1].issue
	check(issue.title.begins_with("Idea: I hit (at)Gerald") and "://" not in issue.body and "@" not in issue.body, "GitHub gets it without names and links: " + issue.title)
	check("BETA" in issue.body and "OpenGL" in issue.body and "on the title" in issue.body, "with what the form said")
	for secret: String in [OS.get_environment("USERNAME"), OS.get_environment("COMPUTERNAME"), "Users", "127.0.0.1"]:
		check(secret == "" or secret.to_lower() not in JSON.stringify(got).to_lower(), "and without " + ("a name" if secret != "Users" else "a path"))
	await key(KEY_ENTER)
	check(title.screen == null, "Close closes it")
	await click(middle(title.planks.report))
	await wait(0.1)
	form = title.screen
	await type("One more thing, quickly")
	await click(middle(form.send))
	check("One report a minute" in form.said and form.field.text == "One more thing, quickly" and form.state == "writing", "two in a row: " + form.said)
	# too long
	form.field.text = "y".repeat(990)
	form.field.set_caret_column(990)
	await click(middle(form.field))
	await type("abcdefghijklmnop")
	check(form.field.text.length() == 1000, "it ends at 1000 letters")
	await wait(0.1)
	await picture("p_form_full")
	# with a pad
	form.field.text = ""
	form.field.text_changed.emit()
	await pad(JOY_BUTTON_A)
	await wait(0.1)
	var board: Control = focus()
	check(board is Letters, "A on the paper opens the letters")
	await pad(JOY_BUTTON_A)
	await pad(JOY_BUTTON_DPAD_RIGHT)
	await pad(JOY_BUTTON_A)
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_DPAD_RIGHT)
	await pad(JOY_BUTTON_A)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	check(form.field.text.begins_with("Ab ") and form.field.text.length() == 4, "letters, one after the other: [%s]" % form.field.text)
	await wait(0.3)
	await picture("p_form_letters")
	await pad(JOY_BUTTON_X)
	check(form.field.text == "Ab ", "X takes one back")
	await pad(JOY_BUTTON_B)
	check(focus() == form.field and title.screen == form, "B puts the letters away")
	await pad(JOY_BUTTON_B)
	await pad(JOY_BUTTON_B)
	check(title.screen == null, "and then the form")
	# the developers' version without an address
	Report.address = ""
	Report._sent_at = -1.0
	Report.draft = "For the drawer, this one."
	Ink.lay_over(title, Report.new())
	form = title.get_child(-1)
	await wait(0.1)
	await click(middle(form.send))
	check(form.state == "sent" and "nothing was sent" in form.said, form.said)
	await wait(0.4)
	await picture("p_form_dev")
	var files := DirAccess.get_files_at(Report.FOLDER)
	check(files.size() == 1 and "For the drawer" in FileAccess.get_file_as_string(Report.FOLDER.path_join(files[0])), "it is in the save folder")
	for file in files:
		DirAccess.remove_absolute(Report.FOLDER.path_join(file))
	DirAccess.remove_absolute(Report.FOLDER)
	title.queue_free()
	await wait(0.1)


func _form_in_a_run() -> void:
	Report.address = relay + "/ok"
	var world := Bot.open(self)
	await wait(0.2)
	Seeds.next = "BIGWORM7"
	world.start()
	await wait(0.3)
	await key(KEY_ESCAPE)
	await wait(0.4)
	var hud: Control = world.get_node("HudLayer/Hud")
	var pause: Control = hud.screen
	await picture("p_pause")
	check(pause.planks.values().all(func(plank): return plank.position.y + plank.size.y <= 712.0), "all the coffins fit in the earth")
	Report._sent_at = -1.0
	await click(middle(pause.planks.report))
	await wait(0.3)
	var form: Control = pause.get_child(-1)
	check(form.get_script() == Report and paused, "the pause screen has the form too")
	check(form.about.world == world.strata.name and form.about.seed == "BIGWORM7", "and it knows the world and its seed")
	await type("pppr Pressing p here, and r.")
	check(form.field.text == "pppr Pressing p here, and r." and hud.screen == pause, "p does not end the pause while you write")
	await picture("p_form_run")
	await click(middle(form.send))
	await answer(form)
	check(form.state == "sent", "it sends while the game is paused: " + form.said)
	await key(KEY_ENTER)
	await wait(0.1)
	check(hud.screen == pause and focus() == pause.planks.report, "back to the pause screen")
	await key(KEY_ESCAPE)
	check(not paused and hud.screen == null, "and Escape still ends the pause")
	# the seed makes the same land again
	var tiles: PackedByteArray = world.level.tiles.duplicate()
	world.start(99)
	check(world.level.tiles != tiles, "another grave is another land")
	Seeds.next = "BIGWORM7"
	world.start()
	check(world.level.tiles == tiles, "the seed in the report digs the same land again")
	world.free()
	paused = false
	Report.address = ""


func _names() -> void:
	Report.dev = true
	DirAccess.remove_absolute(BOOKS)
	Ledger.open("")
	var title := fresh_title()
	await wait(0.1)
	check(title.get_children().all(func(child): return child.get_script() != NameCard), "tests are not asked for a name")
	title.queue_free()
	var old := FileAccess.open(BOOKS, FileAccess.WRITE)  # a book from before there were names
	old.store_string('{"counts": {"runs": 12, "deaths": 9}, "difficulty": "hard"}')
	old.close()
	Ledger.open(BOOKS)
	Ledger.paper_read = Ledger.version()
	title = fresh_title()
	await wait(0.7)
	var card: Control = title.get_child(-2)
	check(card.get_script() == NameCard and focus() == card.field, "an old book is asked for a name")
	await picture("p_name")
	await type("w")
	await type("Mildred Aftermath the Third")
	check(card.field.text == "wMildred Afterma", "sixteen letters and no more: " + card.field.text)
	card.field.text = ""
	await type("Jo\u2603s\u00e9 \u4e16")
	check(card.field.text == "Jos\u00e9 ", "only letters that the fonts have: " + card.field.text)
	await key(KEY_TAB)
	check(focus() == card.carve, "Tab leads to the chisel")
	await key(KEY_D)
	check(focus() == card.back, "and right to the other one")
	await key(KEY_W)
	check(focus() == card.field, "and up to the name")
	await picture("p_name_written")
	await key(KEY_ENTER)
	check(Ledger.called == "Jos\u00e9" and Ledger.asked, "Enter carves it: " + Ledger.called)
	title.queue_free()
	Ledger.open(BOOKS)
	check(Ledger.called == "Jos\u00e9" and Ledger.count("runs") == 12 and Ledger.difficulty == "hard", "it is kept, and so is the old book")
	title = fresh_title()
	await wait(0.3)
	check(focus() == title.planks.dig, "nobody is asked twice")
	title._choose("settings")
	var book: Control = title.screen
	book.show_tab("playing")
	await wait(0.4)
	await picture("p_name_settings")
	check(book.lines.playing.all(func(line): return line.position.y + line.size.y <= 594.0), "all the lines fit on the page")
	await click(middle(book.lines.playing[6]))
	card = book.get_child(-1)
	check(card.get_script() == NameCard and card.field.text == "Jos\u00e9", "the settings change it")
	await type("p")
	check(title.screen == book and card.field.text == "Jos\u00e9p", "and p is only a letter")
	await key(KEY_ESCAPE)
	await wait(0.05)
	check(Ledger.called == "Jos\u00e9" and title.screen == book and focus() == book.lines.playing[6], "Escape changes nothing")
	await pad(JOY_BUTTON_A)
	await wait(0.1)
	card = book.get_child(-1)
	card.field.text = ""
	await pad(JOY_BUTTON_A)
	await wait(0.1)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_A)
	await wait(0.2)
	await picture("p_name_letters")
	await pad(JOY_BUTTON_B)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await wait(0.05)
	check(Ledger.called == "Ma", "with a pad too: " + Ledger.called)
	title.queue_free()
	Ledger.name_him("Wolfgang Mowwood")
	check(Ledger.called.length() == 16, "a long one")
	for line: String in ["%s takes nap", "%s digs own grave", "%s undertaken"]:
		var headline := line % Ledger.called
		check(Ink.fitting(headline.to_upper(), 312, 40, Ink.tall) >= 26 or Ending.column_size(headline) >= 24, "'%s' fits into the paper" % headline)
	var ending: Control = Ending.new({"gave_up": false, "killer": "turnip", "line": "Turnip beats spade.", "number": 7, "difficulty": "hard", "seeds": 14, "headline": "%s digs own grave" % Ledger.called, "facts": [["Time below", "4:12"], ["Growths", "3"]], "hook": "3 more seeds buy the Whetted Shovel at the potting bench.", "family": "rotten", "spend": false})
	root.add_child(ending)
	await wait(4.0)
	await picture("p_name_stone")
	ending.queue_free()
	title = fresh_title()
	title._choose("ledger")
	await wait(1.0)
	await picture("p_name_ledger")
	title.queue_free()
	await wait(0.1)
	Ledger.open("")
	DirAccess.remove_absolute(BOOKS)


func _news() -> void:
	Report.dev = true
	Report.address = ""
	DirAccess.remove_absolute(BOOKS)
	Ledger.open(BOOKS)  # somebody new
	Ledger.name_him("")
	var title := fresh_title()
	await wait(0.2)
	check(focus() == title.planks.dig, "whoever is new gets no newspaper")
	title.queue_free()
	Ledger.open("")
	var old := FileAccess.open(BOOKS, FileAccess.WRITE)
	old.store_string('{"counts": {"runs": 12, "deaths": 9}}')
	old.close()
	Ledger.open(BOOKS)
	title = fresh_title()
	await wait(0.2)
	await key(KEY_ENTER)
	await wait(0.6)
	var paper: Control = title.get_child(-2)
	check(paper.get_script() == News and focus() == paper.buttons.close, "after an update: first the name, then the paper")
	check(paper.issues[paper.open].version == Ledger.version(), "this version's issue")
	await picture("p_news_0")
	while not paper.buttons.back.disabled:  # the version being made lies on top, here and never for players
		await click(middle(paper.buttons.back))
	for i in paper.issues.size():
		check(paper.open == i, "issue %d is open" % i)
		await wait(0.1)
		await picture("p_news_page_%d" % i)
		check(paper.ends.max() <= News.BOTTOM, "%s ends on its page (%s)" % [paper.issues[i].version, paper.ends])
		for story in paper.issues[i].stories:
			check(Ink.fitting(story.title, News.COLUMN, 23, Ink.tall) >= 18, "'%s' is large enough" % story.title)
		if i + 1 < paper.issues.size():
			await click(middle(paper.buttons.on))
	await wait(0.4)
	await picture("p_news_1")
	check(paper.buttons.on.disabled and focus() == paper.buttons.close, "nothing is older than the oldest")
	await key(KEY_A)
	check(focus() == paper.buttons.back, "keys lead to the newer one")
	await key(KEY_ENTER)
	check(paper.open == paper.issues.size() - 2, "and turn to it")
	await _changes(paper)
	await key(KEY_ESCAPE)
	await wait(0.05)
	check(focus() == title.planks.dig, "Escape folds it up")
	title.queue_free()
	Ledger.open(BOOKS)
	title = fresh_title()
	await wait(1.0)
	check(focus() == title.planks.dig, "it comes once")
	await click(middle(title.planks.news))
	await wait(0.2)
	paper = title.get_child(-2)
	check(paper.get_script() == News, "a click on the version brings it back")
	await pad(JOY_BUTTON_B)
	await wait(0.3)
	check(focus() == title.planks.news, "B folds it up")
	await picture("p_news_corner")
	await pad(JOY_BUTTON_DPAD_DOWN)
	check(focus() == title.planks.report, "below the version hangs Bugs and ideas")
	await pad(JOY_BUTTON_DPAD_UP)
	check(focus() == title.planks.news, "and above it the version")
	Report.dev = false
	paper = News.new()
	title.add_child(paper)
	await wait(0.1)
	check(paper.ends.max() <= News.BOTTOM, "it fits without the form too")
	News.published = true
	paper = News.new()
	title.add_child(paper)
	await wait(0.1)
	check((paper.issues + paper.sheets).all(func(page): return not page.get("waiting", false)) and paper.open == 0 and paper.issues[0].version == Ledger.version(), "players do not see what is still being made")
	News.published = false
	Report.dev = true
	title.queue_free()
	await wait(0.1)
	Ledger.open("")
	DirAccess.remove_absolute(BOOKS)


## The back of the paper: what changed, in plain words.
func _changes(paper: Control) -> void:
	paper.open = 0
	paper.leaf(0)
	await click(middle(paper.buttons.turn))
	await wait(0.1)
	check(paper.turned and paper.sheet == 0 and focus() == paper.buttons.turn, "What really changed turns it over, at the newest")
	check(paper.buttons.turn.label == "Front page", "and says how to get back")
	var printed: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(News.FILE))
	for issue: Dictionary in printed.issues:
		check(printed.changes.any(func(entry): return entry.version == issue.version and entry.has("waiting") == issue.has("waiting")), issue.version + " has its list")
	var waiting: Array = printed.changes.filter(func(entry): return entry.has("waiting"))
	check(waiting.size() <= 1 and (waiting.is_empty() or printed.changes[0] == waiting[0]), "at most one is still being made, and lies on top")
	for entry: Dictionary in printed.changes:
		for section: Dictionary in entry.sections.filter(func(it): return it.title == "Tool shed"):
			for id: String in Tools.TOOLS:
				var line: String = section.lines.filter(func(it): return it.begins_with(Tools.TOOLS[id].name.trim_prefix("the ") + ":"))[0]
				check(Tools.TOOLS[id].steps.all(func(step): return "(%d" % step.seeds in line) and (id in Tools.FIRST.values() or "%d damage" % Tools.TOOLS[id].damage in line), "the list and the shed agree about " + id)
	while not paper.buttons.back.disabled:
		await click(middle(paper.buttons.back))
	var shown := []
	for i in paper.sheets.size():
		check(paper.sheet == i, "page %d of the list is open" % i)
		await wait(0.1)
		await picture("p_news_list_%d" % i)
		for column: Array in paper.sheets[i].columns:
			for line: Dictionary in column:
				check(line.has("title") or line.end <= News.BOTTOM, "it ends on its page: " + str(line.get("text")))
				if line.has("text"):
					shown.append(line.text)
			check(column.is_empty() or column[-1].has("text"), "no heading stands alone at the bottom")
		if i + 1 < paper.sheets.size():
			await click(middle(paper.buttons.on))
	var written := []
	for entry: Dictionary in printed.changes:
		for section: Dictionary in entry.sections:
			written.append_array(section.lines)
	check(shown == written, "every line of the list is printed, once and in order (%d of %d)" % [shown.size(), written.size()])
	await pad(JOY_BUTTON_DPAD_RIGHT)
	check(focus() == paper.buttons.turn, "the pad finds the way back")
	await pad(JOY_BUTTON_A)
	check(not paper.turned and paper.issues[paper.open].version == paper.sheets[-1].version, "and it opens the front page of the same version")


## How it looks. That it works can only be seen with exported games, and was.
func _update() -> void:
	for pair: Array in [["BETA-1.2", "BETA 1.1", true], ["BETA-1.1", "BETA 1.1", false], ["BETA-1.0", "BETA 1.1", false], ["BETA-1.10", "BETA 1.9", true], ["1.0", "BETA 1.9", true], ["v1.0.1", "1.0", true], ["BETA-2.0", "1.0", false],
			["nightly", "BETA 1.1", false], ["BETA-1.2-test", "BETA 1.1", false], ["", "BETA 1.1", false], ["BETA 1.1.1", "BETA 1.1", true]]:
		check(Updater.is_newer(pair[0], pair[1]) == pair[2], "'%s' after '%s': %s" % pair)
	check(not Updater.active, "the developers' version never looks")
	var title := fresh_title()
	await wait(0.5)
	check(not title.planks.has("update") and title.updater._ask == null, "so it asks nobody")
	title.updater.found = {"version": "BETA 1.2", "size": 1.08e9, "url": "", "digest": ""}
	await wait(0.6)
	check(title.planks.has("update") and focus() == title.planks.dig, "a note appears, and gets in nobody's way")
	await picture("p_update_note")
	await click(middle(title.planks.news))
	await wait(0.1)
	await key(KEY_ESCAPE)
	await key(KEY_S)
	await key(KEY_S)
	check(focus() == title.planks.update, "below the version and Bugs and ideas hangs the note")
	await pad(JOY_BUTTON_A)
	await wait(0.4)
	var card: Control = title.get_child(-2)
	check(card.get_script() == UpdateCard and focus() == card.yes, "which opens the card")
	await picture("p_update_ask")
	await key(KEY_D)
	check(focus() == card.no, "right is the other answer")
	await key(KEY_A)
	await key(KEY_ENTER)
	check(title.updater.state == "idle", "and even yes does nothing in the developers' version")
	title.updater.set_process(false)
	title.updater.state = "loading"
	title.updater.part = 0.43
	await wait(0.5)
	check(focus() == card.no and not card.yes.visible, "while it loads you can only stop")
	await picture("p_update_loading")
	title.updater.state = "starting"
	await wait(0.4)
	check(not card.no.visible, "and at the end not even that")
	await key(KEY_ESCAPE)
	check(is_instance_valid(card), "not with Escape either")
	await picture("p_update_starting")
	title.updater.state = "failed"
	title.updater.why = "The game may not write in its own folder."
	title.updater.by_hand = true
	await wait(0.5)
	await picture("p_update_failed")
	await key(KEY_ESCAPE)
	await wait(0.1)
	check(focus() == title.planks.update, "back to the note")
	title.queue_free()
	await wait(0.1)


## When the game asks GitHub: at every launch, once, and again after an answer that was none. Asks a server of its own.
func _asks() -> void:
	var before := [Updater.active, Updater.source, Updater.notes, Updater.heard]
	var server := TCPServer.new()
	server.listen(0, "127.0.0.1")
	Updater.active = true
	Updater.source = "http://127.0.0.1:%d/" % server.get_local_port()
	Updater.notes = "user://test_updates.json"
	Updater.heard = false
	var release := func(tag: String) -> String:
		return JSON.stringify([{"tag_name": tag, "assets": [{"name": "game.zip", "size": 5.0, "digest": "sha256:" + "a".repeat(64), "browser_download_url": Updater.home + "releases/download/x/game.zip"}]}])
	var now := Updater.version().replace(" ", "-")
	check(await _one_look(server, "200 OK", release.call(now)) == [true, ""], "a launch asks, and the same version is nothing new")
	check(await _one_look(server, "200 OK", release.call("BETA-9.1")) == [false, ""], "back on the title it does not ask again")
	Updater.heard = false
	check(await _one_look(server, "200 OK", release.call("BETA-9.1")) == [true, "BETA 9.1"], "the next launch asks again at once, and finds the new one")
	Updater.heard = false
	check(await _one_look(server, "403 Forbidden", "{}") == [true, "BETA 9.1"], "turned away: what is known stays")
	check(await _one_look(server, "200 OK", release.call("BETA-9.2")) == [true, "BETA 9.2"], "and that was no answer, so the next title asks again")
	Updater.heard = false
	check(await _one_look(server, "200 OK", release.call(now)) == [true, ""], "a version that was taken back is not offered any more")
	DirAccess.remove_absolute(Updater.notes)
	server.stop()
	Updater.active = before[0]
	Updater.source = before[1]
	Updater.notes = before[2]
	Updater.heard = before[3]


## [whether it asked, the version it knows of then]
func _one_look(server: TCPServer, code: String, body: String) -> Array:
	var updater := Updater.new()
	root.add_child(updater)
	updater.look()
	var early := not updater.found.is_empty()
	var line: StreamPeerTCP = null
	var until := Time.get_ticks_msec() + 1500
	while line == null and Time.get_ticks_msec() < until:
		await process_frame
		if server.is_connection_available():
			line = server.take_connection()
	if line != null:
		until = Time.get_ticks_msec() + 5000
		while line.get_available_bytes() == 0 and Time.get_ticks_msec() < until:
			await process_frame
			line.poll()
		line.get_data(line.get_available_bytes())
		line.put_data(("HTTP/1.1 %s\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n%s" % [code, body.length(), body]).to_utf8_buffer())
		while is_instance_valid(updater._ask) and Time.get_ticks_msec() < until:
			await process_frame
	var said := [line != null, str(updater.found.get("version", ""))]
	if early and line != null:
		said[1] = "offered before the answer was there"
	updater.queue_free()
	return said


## Seconds of the clock on the wall: another program has to answer.
func real(seconds: float) -> void:
	var end := Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < end:
		await process_frame


## "Look now" in the settings, with mouse, keys and pad.
func _look_now() -> void:
	var before := [Updater.source, Updater.notes, Updater.active, Updater.heard]
	Updater.notes = "user://test_post_updates.json"
	Updater.active = true
	Updater.heard = true
	# the button, with the switch off
	Updater.source = relay + "/newest"
	var title := fresh_title()
	Settings.change("updates", false)
	title._choose("settings")
	var book: Control = title.screen
	var tick: Control = book.lines.playing[-2]
	var button: Control = book.lines.playing[-1]
	check(button == book.ask_now, "it is the last thing on the page")
	await click(middle(book.tabs.playing))
	await wait(0.3)
	check(button.visible and tick.label == "Look for updates" and not Settings.now.updates, "the button is there, also with the switch off")
	check(tick.position.x + tick.size.x <= button.position.x and book.lines.playing.all(func(line): return line.position.y + line.size.y <= 594.0 and line.position.x + line.size.x <= 1144.0), "beside the switch, and on the page")
	await picture("p_updates_off")
	await click(middle(button))
	await real(1.5)
	check(title.updater.answer == "newest" and not Settings.now.updates, "the mouse asks at once, although this launch has asked already")
	await picture("p_updates_newest")
	await key(KEY_A)
	check(focus() == tick, "left is the switch")
	await key(KEY_W)
	check(focus() == book.lines.playing[-3], "above it the name")
	await key(KEY_S)
	check(focus() == tick, "down is the switch again")
	await key(KEY_D)
	check(focus() == button, "right is the button")
	Updater.source = relay + "/refused"
	await key(KEY_ENTER)
	await real(1.5)
	check(title.updater.answer == "unreached", "Enter asks too, and a refusal is said")
	await picture("p_updates_unreached")
	Updater.source = "http://127.0.0.1:9/"
	await pad(JOY_BUTTON_A)
	await real(4.0)
	check(title.updater.answer == "unreached", "so is no GitHub at all: " + title.updater.answer)
	Updater.source = relay + "/silent"
	await key(KEY_ENTER)
	await key(KEY_ENTER)
	await real(0.5)
	check(title.updater.answer == "asking" and title.updater.get_children().filter(func(node): return node is HTTPRequest and not node.is_queued_for_deletion()).size() == 1, "pressed twice, it asks once and says that it is asking")
	await picture("p_updates_asking")
	title.updater.hush()
	check(title.updater.answer == "", "and it can be stopped")
	Updater.source = relay + "/newer"
	title.updater.found = {"version": "BETA 98.0", "size": 1e9, "url": "", "digest": ""}  # an older answer hangs there already
	await wait(0.1)
	check(title.planks.update.label == "BETA 98.0 is out", "one note: " + title.planks.update.label)
	await pad(JOY_BUTTON_A)
	await real(1.5)
	check(title.planks.update.label == "BETA 99.0 is out", "the note follows the newer answer: " + title.planks.update.label)
	check(title.updater.answer == "newer" and title.planks.has("update"), "the controller finds a new one, and the note hangs on the title")
	await picture("p_updates_newer")
	await click(middle(book.tabs.sound))
	await click(middle(book.tabs.playing))
	check(not book._looking, "the answer goes when you leaf on")
	await key(KEY_ESCAPE)
	await key(KEY_ESCAPE)
	await wait(0.3)
	await click(middle(title.planks.update))
	await wait(0.3)
	check(title.get_child(-2).get_script() == UpdateCard, "the note opens the card")
	await key(KEY_ESCAPE)
	title.queue_free()
	await wait(0.1)
	# nobody could fetch one there
	Updater.active = false
	title = fresh_title()
	title._choose("settings")
	title.screen.show_tab("playing")
	await wait(0.1)
	check(not title.screen.ask_now.visible, "no button in the developers' version")
	title.queue_free()
	await wait(0.1)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Updater.notes))
	Updater.heard = before[3]
	Updater.source = before[0]
	Updater.notes = before[1]
	Updater.active = before[2]
