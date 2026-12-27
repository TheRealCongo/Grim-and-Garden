extends RefCounted
## How strong you get and how strong they get: every number of it, in one place. tests/strength.py measures it.

const NUMBERS := {
	"power": 0.06, "power_more": 0.03,  # damage for a growth, and for its second and third time
	"health": 6.0, "health_more": 3.0,
	"first": 45.0, "step": 17.0,  # mulch for the next growth, and so much more for each one after
	"dear_from": 8, "dear": 90.0,  # beyond so many each one costs this much more on top: a run ends with about 16 of them, so nobody has everything
	"full": 200.0,  # and with nothing left to grow, for something else in its place
	"nail": 0.25, "tooth": 0.6, "weeds": 0.6, "claw": [1.0, 0.72, 0.6, 0.5],  # shovel damage, added to the general bonus, and the time between swings at each tier
	"venom": [0.0, 0.45, 0.8, 1.15],  # Festering Shovel: this share of each blow again as poison, on top of its old poison
	"venom_time": 1.5,  # the larger part of that is done in so many seconds
	"sick": [1.0, 0.9, 0.8, 0.7],  # and whoever has it in him hits with only this share of his strength, at each tier
	"arm": [1.0, 1.3, 1.55, 1.8], "bed_heals": 1.4,  # Good Arm: so many times as hard with the shovel, or it is no match for the Claw; Unmade Bed: so many times the health for whoever composts in it
	"burn": 30.0, "wet_venom": 1.5,  # the Black Candle's fire a second; Fermented Sap: poison works so many times as well on whoever is wet
	"sap": [0.0, 0.6, 1.0, 1.5], "sap_cost": [1.0, 0.7, 0.5, 0.35],  # Pressurised Sap: so much more damage, and this share of the tea does
	"tea_tank": 4.0, "tea_share": [0.4, 0.52, 0.64, 0.76, 0.88, 1.0], "tea_start": 0.5,  # seconds of spray in the right tank; the share of them that 100 mulch give, at each level of the Stronger Brew; and of the tank, what a grave begins with
	"wake": [0.0, 60.0, 100.0, 150.0], "cap_cloud": 80.0, "splinter": 80.0, "mole_bite": 7.0,  # Pumpkin Wake; a second in the clouds of Fungal Cap and Splinter Truffles; a bite of the Skeleton Crew
	"gob": 25.0, "puddle": 15.0, "wave": 60.0,  # Boiling Over: a gob, a second in what it leaves, and all of it at once
	"bite": 18.0, "helper_bite": 7.0, "thrown": 40.0, "quill": 20.0,  # a Snapdragon, a Volunteer, whoever the Good Arm sends off (to him and to each he hits), one of the Hedgehog's quills
	"body": 25.0, "brawl": 25.0, "purse": 60.0,  # The Second Funeral, Wrong Side of the Bed; the most all pairs of pairs.gd together do to a boss in a second
	"veil": 0.4,  # what gets through the Widow's veil
	"cap": 0.75, "gourd_bares": 1.0,  # what gets through the General's cap, and for how many seconds a gourd takes it off him
	"fall_hp": [1.0, 1.2, 1.35, 1.55], "fall_damage": [1.0, 1.18, 1.3, 1.5],  # after so many worlds in one run
	"vermin_hp": [1.0, 1.6, 1.3, 1.5],  # and ordinary vermin so much more again: a blow and a half more is a fight, on a boss it is a chore
	"angry_at": [3, 6, 9], "angry_hp": 0.05, "angry_damage": 0.03,  # growths at tier 3 that make them grow too, and by how much each time
	"boss_damage": {"duke": 0.9, "widow": 0.7, "morell": 0.65, "count": 1.25},
}

static var now := NUMBERS  # the test tries others


static func anger(at_last_tier: int) -> int:
	return now.angry_at.filter(func(need): return at_last_tier >= need).size()
