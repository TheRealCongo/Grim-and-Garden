extends RefCounted
## What is done beside the game on another thread: digging, and reading files ahead. Always begun and waited for in here, because the game must
## not end before it: whatever still digs or reads while everything is taken down ends in a crash now and then.

static var _jobs := {}  # task -> what it does
static var _files := {}  # file -> true: being read, and nobody has taken it yet


## A job must not load() anything: the engine makes a second job of that, may do it twice when the threads wait for each other, and leaves one of
## the two running with nobody to wait for it. Ask for the file with read() instead.
static func begin(what: Callable) -> int:
	_mind_the_end()
	var job := WorkerThreadPool.add_task(what)
	_jobs[job] = what
	return job


static func is_done(job: int) -> bool:
	return not _jobs.has(job) or WorkerThreadPool.is_task_completed(job)


## Every job once, or its memory is never given back. Whoever asks a second time need not wait.
static func wait(job: int) -> void:
	if _jobs.erase(job):
		WorkerThreadPool.wait_for_task_completion(job)


static func read(file: String) -> void:
	_mind_the_end()
	ResourceLoader.load_threaded_request(file)
	_files[file] = true


static func is_read(file: String) -> bool:
	return ResourceLoader.load_threaded_get_status(file) != ResourceLoader.THREAD_LOAD_IN_PROGRESS


## Waits for it if need be. To be asked for once, like the engine's own.
static func take(file: String) -> Resource:
	_files.erase(file)
	return ResourceLoader.load_threaded_get(file)


## Every way out of the game leads past here: the cross of the window, Quit, the updater, another renderer. Later than anything in the game itself,
## or the title would begin the next file while we wait for the last.
static func _mind_the_end() -> void:
	var root := (Engine.get_main_loop() as SceneTree).root
	if not root.tree_exiting.is_connected(_end):
		root.tree_exiting.connect(_end)


static func _end() -> void:
	for what: Callable in _jobs.values():
		var who := what.get_object()
		if who != null and "unwanted" in who:  # a land need not be finished any more
			who.unwanted = true
	for job: int in _jobs.keys():
		wait(job)
	for file: String in _files.keys():
		take(file)
