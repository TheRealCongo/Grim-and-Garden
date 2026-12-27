# Decision record: Grim & Garden (Dec 23, evening)

```text
REQUIREMENTS (Congo's asks)
- "Not just one rectangular area": a world to explore, with loot choices, little secrets and
  challenging mini dungeons that reward the player.
- "Open world-ish, almost Don't Starve feel", not sectioned-off rooms. Different every run.
- One world per strata. Replay it, buying upgrades, until you can beat the boss; his key opens
  the next strata for good.
- "Punishing until you get the upgrades", and upgrades rewarding "but not instantly".
- 2D that looks 3D (Project Zomboid), watercolor-gothic ink style, Foster's shapes,
  "Tim Burton energy", "creepy storybook". No visible tiles; polygonal land is fine.
- Main menu, upgrades menu and GUI. The team runs the play tests.
- Work split, set by Congo: a lead who plans, reviews and reports; under the lead an artist
  (art/, art_source/), a UX specialist (hud.gd, ui/) and a gameplay developer (rules, worlds, tests).
- Art, decided by Congo from a side-by-side test: the first set's models; colours halfway to the
  dark version, "kinda dull but still clearly different colors"; textures "a smidge spookier, not
  the character tho"; a smaller nose for the undertaker.
MINIMUM COMPONENTS NEEDED
- level.gd   makes the land: regions, trails, landmarks, secrets, smooth earth banks and ponds.
- world.gd   runs one attempt: loot, seals, mini dungeons, hazards.
- player.gd, enemy.gd, boss.gd, widow.gd   the undertaker, the vermin, the bosses.
- progress.gd   the one saved file: seeds, upgrades, keys.
- view.gd, ground.gdshader, page.gdshader   the world on screen. No game rules in here.
- hud.gd, ui/   HUD, title, potting bench, pause, settings.
- tests/   rule checks, hundreds of generated worlds, a bot that plays whole runs, a clip recorder.
REJECTED/NEEDS CLARIFICATION BEFORE ACTION
- Second currency (Gilded Worms): one permanent currency is enough.
- Physics engine, plugins, tile maps: not needed.
- Not built yet: strata 4, wiring the sound, the extras below, a Windows build (needs a 1.29 GB
  download; ask first).
PRIMARY RISKS
- Difficulty is tuned against a bot, not a person.
- The lettering ships with the game since BETA 1.3; no text of ours is borrowed from the PC any more, only letters a player types that the hand has not got.
REQUEST INTERPRETATION
- "Polygonal, voxel based sounds like it could be the right wording. Just not tiles": one
  continuous surface with faceted, polygon-shaped banks. The rules still use a hidden grid.
UNDERSTANDING OF THE OVERALL TASK IN A BRIEF SUMMARY
- Good-looking worlds, one per strata, that you lose, learn, upgrade for and finally beat.
```

# Strata 4: The Heap (last part of the base game)

From the spec sheet: "Count Compost dynamically absorbs the leftover mulch and debris from the arena.
His attacks adapt based on whichever biological path the player has utilized most during the run."
"A colossal, swirling, gelatinous amalgamation of Victorian refuse, black soil, and fungal royalty,
topped with an absurdly oversized silk top hat."

Everything the Empire threw away ended up down here, and it has manners. Names are fixed (code, art and
sound all use them); how things play may change in testing.
- Rule of this world: MULCH DOES NOT LIE STILL. A pile left on the ground too long gets up as a heapling.
- Regions: parlour "The Sunken Parlour" (bloom), cutlery "The Cutlery Drifts" (burrow), peel "The
  Peelings" (rotten), clocks "The Clockwork Midden" (burrow), court "The Rotten Court" (bloom).
- Vermin: heapling (small crawling handful of refuse, rotten), teapot (cracked china on crab legs,
  spits scalding tea that leaves a puddle, bloom), tailcoat (an empty evening coat that swoops, blind,
  burrow), elite butler (a very tall, very thin one; his silver tray turns blows from the front, rotten).
- Mini dungeons: banquet "The Dinner Party" (sit among the dead guests; lie still when the host looks
  up), pendulum "The Grandfather Clock" (great swinging pendulums, timed). Plus the usual three.
- Boss: count, Count Compost, Lord of the Heap. Sucks in mulch left in the arena and grows by it, so
  scoop it first. Attacks follow your most used family: rotten = spore clouds, bloom = roots and thorns,
  burrow = digs under and comes up beneath you. Beating him ends the game and rolls the credits.

# The descent (base game; Congo, Dec 23)

"Beating a level boss shouldn't end the game, the player should transition into the next strata,
something like a crack opens on the arena floor and the next bosses hand or minions grab the player and
pull them down. The in between would let them return to menu or keep going."
1. ARENA: the boss collapses into a steaming compost heap with their things sticking out. Key and seeds are
   yours and SAVED at that moment. A few quiet seconds to scoop and breathe, then the floor cracks open.
2. GRABBED, in the game itself, no cut to a menu: the next boss reaches up. After the Duke: the Widow's
   long thorny arm. After the Widow: a row of white-gloved mushroom hands, pulling in step to a whistle.
   After Morell: the Count's huge hand of refuse in an evening glove. The hat goes last.
   About 3 s, skippable. Nothing can hurt you.
3. THE IN-BETWEEN: you hang in the dark between two worlds, held by that hand. How the world went, the key,
   and two choices. KEEP GOING: down into the next strata at once, as the same run; growths, relics and
   carried mulch stay with you. RETURN: home to the title or the potting bench; the run ends as a WIN, and the
   next strata can be dug into from the title any time, starting fresh as now.
   No model sprites on the lost, in-between and won screens (Congo): every figure is drawn by hand in the
   GUI's pen style.
4. Count Compost is the last: no crack. The golden victory scene, then the credits.
Death after keeping going is a normal death; the keys and seeds already won stay (not in hardcore).

# The turning camera (base game; Congo, Dec 23)

"Can we also have left Ctrl rotate the camera? ... I think Don't starve does something like that. It'd be good for
hiding those mini dungeons I asked about."
- Left Ctrl turns the view 45 degrees (hold to keep turning); D-pad left and right on a pad. View only, no rules.
- Some secrets and ONE extra hidden mini dungeon per world stand behind tall banks and show only from another side.
  There is always a small clue. Winning never needs a turn. Danger is never hidden.
- A camera developer owns view.gd, ground.gdshader and the camera from now on.

# Gerald the Turnip (base game; Congo, Dec 23)

"If we name Gerald in the credits we have to incorporate him in some small, silly, but almost unmissable
way to the gameplay loop."
One turnip who wants no part in this. Bowler hat, teacup, folding stool. Small: one helper, one drawing.
- Every run, in every world, he sits right beside the first stretch of trail out of the start, always doing
  something else (tea, a newspaper, fishing in a puddle, knitting, waiting for a bus).
- PLAY DEAD NEXT TO HIM and he sets down his cup and plays dead too, very badly, one eye open. Then he gets up and
  leaves you a small present: a little mulch, sometimes one heirloom seed. Once a run. It teaches the game's
  main trick in the first minute without a lesson.
- Hit him and nothing happens to him: the hat pops off, he puts it back on and looks at you. The third time
  he folds his stool and leaves; no present, and next run he sits a little further away, with a plaster.
- Vermin ignore him. He never blocks the way, never helps in a fight, cannot die.
- He falls past in the in-between, still sitting, still drinking tea.
- The sleeping turnip on the title screen is Gerald. His hat is a wardrobe piece: play dead with him in 10 runs.
- Credits: "Gerald the Turnip - Appears as himself".

# Extras, after the base game (Congo, Dec 23, at bedtime)

- STATS TRACKER, seen between runs ("The Ledger"): counts everything the wardrobe needs and more.
- WARDROBE: free treats, looks only, never stronger. Three slots: hat, coat, shovel. Locked pieces are
  greyed-out silhouettes with question marks; selecting one shows a short "do this" hint. Unlocked by
  finishing levels, the whole game, and thresholds: so many of one vermin slain, deaths, times played
  dead, bosses beaten with only the shovel.
- DIFFICULTY: easy, medium, hard. Medium is the tuning we have. Hardcore: progress does not carry over
  after death. It has its own save, so it can never wipe the normal one. Ledger and wardrobe are kept.
- CREDITS, a cheeky scroll after the final boss, and from the title. Congo is Creative Director; funny
  names for the lead and the team; a FEW made-up people ("Danny Donuts - Brought the donuts one time").
- "Only the shovel" means every point of damage to that boss came from the shovel. Things batted back
  with it count.

# How work gets judged while Congo is away (learned Dec 23)

Nothing is "spot on" on the first pass. The lead looks at the real thing, large, next to the last version Congo
liked, and names what is wrong with it before saying what is good. At least one round of fixes for anything new to look at.
- Drawings: would a stranger call it professional? Line weight, hands, hair, real poses, clear silhouette. 60% Burton,
  40% Foster's. The scenery must be as good as the figure in it.
- Colour: dull but clearly different colours. Not jolly, not grey.
- Shapes: check everything for unfortunate resemblances. Twice. That includes caricatures of real people or groups:
  no smooth black faces with only eyes and mouth, no real-world insignia, no straight raised arms with flat hands (salutes only at the hat brim, elbow bent).
  The Count's face is plainly compost.
- Sound: nothing that sounds 8-bit. Full quality files, no clean beeps, no machine-even timing.
- Motion: at least 15 drawn frames a second.
- World: no visible tiles, no boxed-in rooms.
- Difficulty: punishing first, rewarding later, never unfair.
- Text: dry, short, silly. Fits the moment it appears in.
- Say what was not tested. Bots are not people.

# Ideas (Congo, Dec 23)

"If any work produced along the way gives you ideas, or you just have an idea during a turn, add it to the roadmaps
Ideas card and we can explore it further." So: ideas are written down, not built. Everyone on the team puts theirs under
"Ideas" in their next report, two sentences each; the lead adds them to the roadmap, marked as the team's own. Nothing from
that list is started before Congo says so.

## Lessons from the night of Dec 23 to 24
- How hard the game is gets measured on at least 48 fresh seeds. The fixed 24 are only for comparing two settings: they happen to be hard worlds.
- Before a hand-over, start the game once in real time from an empty save (own APPDATA) and time title > run, Dig again, R and landings. The fixed-clock tests can't see a frozen screen.
- ui_shots and ui_extras count frames: run them with --fixed-fps 60 --disable-vsync.
- The Duke stays at 7600 health until Congo has played. If he falls too early, try 10000.

# Secret rooms and How to Play (Congo, Dec 24)

- "A secret room had two pedestal sets in it." One pair of relics per secret room; a second find becomes a jar.
  "The secret rooms aren't very secret since they can be seen before the rock/thorns is broken." The room is solid earth, also on the
  map, until its rock or thorns are gone. The rock and the thorns themselves always stay visible (`level.vaults`, `level.is_found`).
- "Maybe on the first play there's some sort of How to Play, not necessarily a tutorial, but picture cards, 2-3 per slide." "Slightly worn
  white framed pictures with descriptions of the mechanics under each picture." "So it looks like Polaroids thrown on a table."
  `ui/how_to.gd`: five slides, 14 snapshots. Before the first grave ever, once; can be skipped; always on the title and the pause screen.
- The snapshots are real pictures of the game, taken by `tests/how_shots.gd`. Take them again when the art changes.
- The old "How to dig" page is called Controls now.

# Settings and graphics presets (Congo, Dec 24)

- "Maybe a graphics preset low medium high, our current level being high and the default? It'd be good if players on integrated graphics
  can play it." "Do all of the settings you recommended." "Monitor output and graphics output." "An audio settings section."
- Low: world at 55 %, half-size drawings (`art/small`), colours and border only, flat ponds, lantern only. Medium: 75 %, no fog, simpler ponds,
  the four nearest lights. High: everything. Menus and text are sharp on all three. `picture.gd` does it; at full size it does nothing at all.
- Below 100 % the world is stretched smoothly and sharpened (`sharpen.gdshader`). That is the "DLSS/AMD" part: those two themselves
  need 3D depth and motion, which a flat picture has not got.
- `art/small` is made by `tests/half_size.py`. Run it again when character art changes, then `--import`.
- Another graphics engine or card needs a restart. The game always comes up with OpenGL first and hands over from there, so an engine that does
  not start on somebody's PC costs them one start and not the game. The button for it is only on the title, where there is no run to lose.
- DirectX 11 takes 16 pictures per shader, Godot's own included. That is why the ground lies in one stack (`paints`). Look at all four engines
  after touching a shader: `tests/preset_shots.gd`.
- Escape always pauses and Enter always picks, whatever the keys are set to, so nobody can lock themselves out.
- Left out, not asked for: separate switches for fog and grain, dead zones, rumble, PlayStation names, text size, colour-blind help.

# Wax seals and mini-bosses (Congo, Dec 24)

- "The seals should also be obtained through intentional mini-bosses. I don't understand the current seals mechanic nor does my brother."
- One rule for every world: five seals, any three open the gate. Three are carried by mini-bosses, two lie in the two trick places. So
  you can get there by fighting alone, or by two tricks and one fight.
- A mini-boss has a name, a health bar and the seal over its head. One sleeps beside the free relics until you hit it. One stands guard
  (the old elite). One is the last to climb out of the graveyard. Nobody has to fight one by accident.
- The eight new ones are the locals at 1.7 times the size (`champion.gd`, `guards` in content.gd): their own attack from afar, a stamp up
  close, tired after the stamp, and at half health three of the strata's small fry, once.
- The game says it: the first line of every world, the line when you enter a place ("Mini-boss: ..." or "For a wax seal: ..."), red wax on the map where a
  seal is left, "seals 1/3" under the map, and the How to Play card. The one that sleeps is on the map from the start.
- Seals beyond three still pay seeds.

# What you carry is a table (Congo, Dec 24)

- "Instead of being a list, it should be a table of all the upgrades with the ones you don't have greyed out. And when you hover over, it
  gives you the description. It should also show how many of an upgrade you have." `ui/cell.gd`, `_fill_carry` in ui/book.gd.
- Growths and relics work once each. Only the Potting Bench has levels that add up. The page says so for each.

# Mutations: pick one of three, three tiers, and vermin that keep up (Congo, Dec 24)

- "A mutation chooser, so when the green bar fills up the player gets the option of 3 mutations that pop up on the screen, decorate the look
  with vines, vegetation, and decomposition." `ui/sprouting.gd` + `ui/growth_card.gd`. Two of the three come from the mulch you composted
  most, so what you scoop still matters. The world waits; for 0.65 s nothing can be picked, because you arrive with a finger on a button.
- "My brother felt like he got to a point where he stopped gaining mutations so can we add tiers." Every mutation grows three times
  (`more` in content.gd says what each tier does). The price of the next one stops rising after six (165 mulch); before, it rose forever,
  and that is why he stopped. Tiers two and three add half the general bonus of a new mutation.
- "Enemy scaling, something like if I have 3 or more tier 3 mutations, enemies get harder or unlock new abilities." `world.stir()`: at 3, 6 and 9
  mutations of tier 3 the threat rises: +25 % health and +12 % damage each. From the first step they have a new move by kind of attack
  (`_learned` in enemy.gd): lungers rush twice, slams crack the ground again, needles come in threes, clouds, shells and tea land where you
  dodge to. From the second step one in five is overgrown. Bosses only get tougher, and never in the middle of their fight. It lasts for the run.
- "We need the boss fights to be challenging and dynamic." No fixed order of moves, and walking away is not an answer.

# The title, tidied up (Congo, Dec 24)

- "Our main menu is getting bloated, we're gonna have to think about how to shuffle it and keep it cleaner." On the title: Dig a Grave, The Greenhouse,
  Settings, Extras, Quit, the Daily Grave, the version, Bugs and ideas ("keep bugs and ideas on the main menu").
- The Greenhouse (`ui/greenhouse.gd`) holds the Potting Bench, the Wardrobe, the Ledger and the gramophone. Keys and seeds hang and stand there for real.
  No way down in the room: "Players can go back to the main menu for that." No greenhouse in the title's picture either.
- Extras (`ui/extras.gd`): How to Play, How it was dug, Credits.
- The Daily Grave changes at the player's own midnight, not at Greenwich's. In the evening the leaf used to show tomorrow.
