extends RefCounted
## What the bosses say to you: a greeting when they have beaten you before, and their last words. Shown as a caption by hud.gd.

const Ledger := preload("res://ledger.gd")
const Sound := preload("res://sound.gd")

const SPEAKERS := {"duke": "The Duke", "widow": "The Widow", "morell": "The General", "count": "The Count"}

## For someone who lost to them the last time.
const GREETINGS := {
	"duke": ["You again. I had the gravel raked.", "I buried you. I was quite thorough.", "Back for seconds? There were barely firsts."],
	"widow": ["You left so early last time. Feet first.", "I wore black for you. I was wearing it anyway.", "You looked better lying down. Most people do."],
	"morell": ["You were reported dead. I wrote the report.", "On your feet? I gave no such order.", "The last man to try this was also you."],
	"count": ["I never forget a flavour.", "You disagreed with me last time. Briefly.", "Ah. The leftovers have walked back in."],
}
const THIRD_TIME := {
	"duke": "Three times. I am having a bench put in for you.",
	"widow": "Third funeral, same guest. I am out of handkerchiefs.",
	"morell": "Three defeats running. That is a career. Dismissed.",
	"count": "A third helping. I really shouldn't. I will.",
}
## For someone who then fell to vermin on the way back.
const NEVER_ARRIVED := {
	"duke": "The staff got you first, I hear. They have been promoted.",
	"widow": "I waited. I hear you found a cheaper funeral.",
	"morell": "Stopped by the rank and file, I hear. Good lads.",
	"count": "The small fry finished you first, I hear. No manners.",
}
const LAST := {
	"duke": "You can't bury me. I'm a root vegetable.",
	"widow": "Don't send flowers.",
	"morell": "This is not a retreat. I am advancing downward.",
	"count": "I was only resting.",
}


## "" for someone he has never beaten, or has beaten since.
static func greeting(boss: String) -> String:
	var lost: int = Ledger.grudges.get(boss, 0)
	if lost == 0:
		return ""
	if Ledger.stopped_before == boss:
		return NEVER_ARRIVED[boss]
	if lost == 3:
		return THIRD_TIME[boss]
	return GREETINGS[boss][(lost - 1 if lost < 3 else lost - 2) % 3]


## The voices and the humming: nothing happens while sound.gd has no such function. Returns the seconds a voice takes.
static func ask_sound(what: String, about) -> float:
	var sound: GDScript = Sound
	if sound.get_script_method_list().any(func(method): return method.name == what):
		var seconds = sound.call(what, about)
		return seconds if seconds is float else 0.0
	return 0.0
