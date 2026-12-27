Received in full (directly from Congo while the floors were being made, and again relayed by the coordinator). Congo's message:
> Please keep in mind this is the original description of the art style, but incorporate my 2D/3D zombie style request
> Dark, whimsical 2D hand-drawn watercolor-gothic (reminiscent of Foster’s Home for Imaginary Friends meets Edward Gorey and Don't Starve—bold ink lines, rich autumn & bruised purples, earthy rotting greens, playful bouncy animation, and oversized whimsical shapes).

- **2D that looks 3D (Project Zomboid):** every asset is an original 3D model with real light and shadow, rendered from one fixed isometric camera to flat 2D sprites.
- **Watercolor:** colours pool and vary inside each shape, light falls in soft washes instead of smooth gradients, and there is fine paper grain.
- **Bold ink lines:** every part has a dark outline of uneven thickness; it was made about 18% thicker after this message.
- **Edward Gorey:** pen hatching in the shaded areas, plus drawn ink strokes for wrinkles, cracks and engraving.
- **Foster's / Don't Starve, oversized whimsical shapes:** big heads, hats and eyes; giant toadstools, curling branches, a pumpkin wider than its tile.
- **Rich autumn and bruised purples:** orange, rust and ochre leaves and leaf mould; plum coat, turnip, tilled soil; shadows are tinted purple, not grey.
- **Earthy rotting greens:** moss, sour grass, sludge pools and mulch.
- **Playful bouncy animation:** characters squash and stretch in every move; hat, hair and leaves lag behind. The walk was redone with a bigger hop.

## The decided style (2026-12-23)

Congo, after seeing the old and the storybook look side by side, relayed by the coordinator:
> I'm not gonna lie, both of these are cool but I think somewhere balanced between is what we want. Old is too jolly cartoony, new is too dark and creepy

And then the decision:
> Matter of fact let's do like the coloring a half way between this so it's kinda dull but still clearly different colors rather than just shades of grey, model wise let's keep the old models, just texture them a smidge spookier, not the character tho. Also please shrink the characters nose a bit. His nose and eyes resemble a weiner and nuts

- **Models:** the first ones. Round, readable, slightly bouncy.
- **Colour:** halfway. Dusty, a little dull, brightness as before, every thing keeps its own hue.
- **Texture (not the undertaker):** uneven ink line, light cross-hatching in deep shadow, damp stains, a few hairline cracks, stitches on turnip and Duke, brown spots on leaves. Small touches only.
- **Undertaker:** first model and surface. Only the face changed: nose about half as long, thinner and pointed; eyes further apart, cut by heavy slanted lids above and flat lids below (`nose.png`).
- **Faces in general:** nothing long and rounded between or under two round eyes. The Duke's nose is a small stub; the beetle's horn forks into two points.
- **Families keep more colour, players read them:** rotten sickly green, bloom magenta-purple, burrow bone-ochre.
- **Regions:** litter umber, fungal teal-grey, garden plum, roots ochre, grave sour green, path pale bone, pool black-green.

Scripts of this look: `art_source/final/` (they write straight into `art/`). First look: scripts in `art_source/`, pictures in `first_look/`. Tried and dropped: `storybook/`, `middle/`, `dark_look/`.

## Second world: the Bramble Catacombs (2026-12-23)

Same look and same rules. Scripts: `world2.py` (grounds, trees, cocoon, gourds), `briarling.py`, `needler.py`, `mole.py`, `pallbearer.py`, `widow.py` in `art_source/final/`.

- **Regions:** briar olive-brown with thorny canes, veil grey-lilac with lace drifts, bones pale with small bones, crypt wet blue-black stone, rose dried-blood red with petals.
- **Widow:** the veil is closed (pale lilac, heart only a faint glimmer) in every pose except `dazed`, where it hangs in rags and the heart is large, bright and bare from all eight sides. `slam` is her landing, `attack` is her in the air.
- **Pallbearer:** coffin in front, pale soft tail coiled to one side behind (a straight hanging tail looked wrong). Backs of the eyes are coloured, so its direction reads.
- **Mole:** always waist-deep in its own hole; angular sockets and a short toothed snout, so it reads as a skull.
- **Patterns to avoid:** two roses and a third below them look like a face; keep roses uneven.

## Smooth motion (2026-12-23)

Congo: "Also can we smooth the game animations? [...] at least 15fps or something so it isn't like reading a sprite sheet". After the test: "Animations look great".

- Idle 18, walk 16, wind-up 10, strikes 10, dazed 16, hurt 4 frames; nothing below 15 a second. A pose list is a curve (`track`), loose things (leaves, hats, veils, crests) hang on springs (`lag`, `follow`), a strike runs on from its wind-up without a break.
- **Files:** `<name>_0.png ...` hold trimmed pieces; `rects` in `sprites.json` says which piece belongs to which frame (`gg.render_char`). A character with one drawn direction has all 8 rows pointing at the same pieces. The old grids are in `grid_sheets/`.
- Render, then pack without Blender: `GG_NOPACK=1 blender ... <name>.py`, `python packer.py <name>`. `GG_CLAY=1` shows the bare model.

## Third world: the Spore Barracks (2026-12-23)

Scripts: `world3.py` (grounds, trees, props), `private.py`, `mortar.py`, `hog.py`, `sergeant.py`, `morell.py`.

- An army of mushrooms, drilled by a pompous general. Toy-soldier uniforms gone mouldy. Funny first, creepy second.
- **Morell:** a pear in a bottle-green dress coat, cream face with mould side-whiskers and a monocle, no nose and no moustache. Cap ON: grey steel with a red crest. Cap OFF (`salute`, `dazed`): a tall ochre honeycomb, soft and bruised, bare from all eight sides.
- **Barrels and trumpets:** short, wide, flared, always held up or to the side with coils and valves; never between the legs or from the hip.

## The way down (2026-12-24)

Scripts: `grabs.py` (crack and three hands), `heaps.py` (what is left of each boss), move `grabbed` in `undertaker.py`.

- The crack is irregular splinters, never an even row (that reads as teeth). The hand comes up behind him and closes over him; the hat goes last.
- **Hands:** the Widow's glove is bramble with a paper ruffle, Morell sends five small white gloves in green sleeves, the Count one huge lilac glove on an arm of compost.
- **Never a raised straight arm with a flat hand, on anybody, and never a row of them:** it reads as the Nazi salute (the first version of Morell's hands did). Elbows bent, fingers clawed, each at its own height and time. A salute is a bared head, or a hand at the brim with a bent elbow.
- The Count's hand rises as a claw, fingers spread and hooked. Flat and open it looked like waving.
- **Close-up sheets:** the crack is drawn at 4 times and the hands at 3 times the normal size (`sharp` in `sprites.json`; `GG_SCALE=3 GG_BASE=<folder with the normal-size sprites.json>`). Ink and texture grow with it, the pale edge light must not: wide and hard it looks like a strip of glass.
- **Heaps:** a steaming compost heap already in flower, with one unmistakable thing of theirs on top. Steam is see-through and wound; white and solid it looked like horns.

## Gerald (2026-12-24)

Script: `gerald.py`. Model to follow: the drawn Gerald in the menus.

- Harmless at a glance: two legs, two arms, no teeth, no fork, small smile, heavy lids. Paler plum than the turnips with a clear edge to the cream. Bowler (dark plum, ochre-brown band, plaster), cup and saucer, red folding stool that must stay visible under him.
- First try had six roots for legs and looked like an octopus. A closed lid lies flat; a round one looks like a ball.

## Fourth world: the Heap (2026-12-24)

Scripts: `world4.py` (grounds, trees, party props), `count.py`, `vermin4.py` (heapling, teapot, tailcoat, butler).

- A dinner party held by rubbish: good china, silver and velvet, all of it rotting.
- **Count:** his face is plainly compost: olive and brown lumps, clods, leaves and peel sticking out all round, a sprouting potato for a nose, moss moustache, gold monocle. NEVER a smooth dark or round head with only eyes and mouth under a top hat, in no light and from no side. The same goes for everyone: heapling is mossy green, the butler pale green with silver hair, the tailcoat has no head at all.
- **Court ground:** one dark dusty tone with large soft patches, darker and greyer than all three mulch colours, because the fight depends on seeing mulch.
- Boulders come in four shapes (`rock`, `rock1`, `rock2`, `rock3`). No tall stone with round ones at its foot.

## Wardrobe (2026-12-24)

Scripts: `wardrobe.py` (layers, own clothes, first pieces), `wardrobe2.py` (the rest), `wardrobe_pack.py` (packing, draw order).

- Each piece is its own sheet, `wear_<id>`, same frame, anchor and columns as `undertaker`, already cut out where his body covers it. `undertaker_bare` is him in shirt, trousers and spray tank.
- `order` in `undertaker_bare`: one digit per frame and direction, who is drawn over whom (see `wardrobe_pack.py`).
- **Lying down** he holds the hat to his chest, a hand on each side of the brim, crown tilted to his chin. Standing upright on his hips it looked wrong.
- **Every new shovel** is looked at in idle, walk, scoop, spray, swing and lying down, from all eight sides, before the full render. In `scoop` it hangs between his legs: never a dark, plain, tapering thing. The parasol is half open with a pale lace hem for that reason.
- Hats sit on the hair, not on the skull. The nightcap stays short and plump; the shroud has no hood and no point on the head; the dress uniform has no badges, armband or medals.
- **Patchwork** is seven big plain pieces with thick light stitches. Eight small mottled ones looked like camouflage at game size. **Skeleton suit:** the hip bone is one butterfly, never two round balls under the breastbone, and not a crescent (it smiles). **Gilded spade:** bright gold, one hard highlight, teal wrapping, no round chips (two of them are eyes).
- All 22 pieces at game size: `wardrobe_sheet.png`.

## Tools of the shed (2026-12-25)

Scripts: `wardrobe4.py` (rake, scythe, trowel, Old Wheezer), `wardrobe_order.py` (who is drawn over whom), `shed_props.py` (the lying rake), `tools_check.py` (looks at them on him). Menu pictures: `ui/source/shed.py`.

- Order of work: `wardrobe.py rake,scythe,trowel,wheezer`, `wardrobe_order.py rake,scythe,trowel,shovel`, `wardrobe_pack.py wear_<id>`.
- `wear_rake`, `wear_scythe` and `wear_trowel` bring their own `order`; it replaces the one of `undertaker_bare`. `back` says where Old Wheezer goes in that list: 1 straight over the body, 2 after the first, 3 after the second, 4 over everything. With the shovel, `back` of `wear_wheezer` counts.
- **Old Wheezer** covers the spray tank that is painted on the body. Make nothing on it smaller without `tools_check.py`, tested together with the piece `tank_alone`.
- The rake leans about 30 degrees forward and as much out to his left; straight up its teeth lie across his face from one side and its head floats over the hat from the other. The scythe stays upright: tilted, its curve is lost from the front. The scythe's blade points away from his head, in `scoop` too.
- The trowel needs its pale edge: rust on brown earth is not seen.
- `x_shed_back` takes paper, earth and irons from `bench_back.png` and paints the boards itself: worn like the bench, but duller than the tools.
- Two knots on one level in the shed wall are eyes.

## The next ten growths (2026-12-25)

Scripts: `wardrobe5.py` (the ten), `growth_props.py` (the long quill, the puffs, the flower bed), `relics.py` (all relics), `wardrobe_order.py over`, `tools_check.py`.

- Order of work: `wardrobe.py hedgehog,boiling,...`, `wardrobe_order.py over hedgehog,boiling,...`, `wardrobe_pack.py grow_<id>`.
- **Where a growth goes:** only the body and a slim coat are cut out of these sheets, because hats, coats and tools differ. So a growth is laid *between* his layers. `over` in `sprites.json` has one digit per picture, like `order`: straight over the body (0), the coat (1), the hat (2) or the tool (3). A growth on his back (hedgehog, boiling, volunteers) also never goes under Old Wheezer. This needs him drawn in layers: with one of the ten he is drawn from `undertaker_bare`, `wear_coat`, `wear_hat`, `wear_shovel` even in his usual clothes. Laid on top of everything they lie over his hat from the front.
- **Quills:** `grow_hedgehog` itself is the short bristles. The long ones are one picture, the prop `quill` (upright, anchor = root). `quills` in the entry has one line of numbers per row: for every column eight times `root x, root y, tip x, tip y, over`, from his anchor, in sheet pixels (number `(column * 8 + quill) * 5`). Turn the picture from root to tip and stretch it in length only (root to tip is 65 px in the picture); `over` 1 = after everything, 0 = before the body. The first five are tier 1. The same picture flies and sticks in vermin.
- Every growth starts inside him, under cloth or hair. That is why there is no edge.
- Growths on his head sit on one side only, opposite the shovel: so the whole layer is before or behind any hat.
- **Steam:** not in the sheets of `grow_boiling` and `grow_puncture`, so that it can show only while he boils or leaks. One picture, the prop `puffs`: three clouds side by side, 64 px each (`cells`), anchor = middle of a cloud. `puffs` in the entry has one line of numbers per row: for every column and every column of steam (Boiling Over two, the larger first; Slow Puncture one) `start x, start y, end x, end y, over`, from his anchor, in sheet pixels (number `(column * n + k) * 5`). End minus start is the way it leaves and how far. `over` 1 = after everything, 0 = before the body.
- How the check pictures lay it (`puffs()` in `tools_check.py`): three clouds one behind the other, u = 0..1 from start to end. Size 0.15 at the start, 0.95 at half way, 1 at 0.85, then quickly gone, times 1 and 0.78 for Boiling Over, 0.68 for Slow Puncture. Sideways it slows down (`1-(1-u)^1.6`), upwards it gets faster (`u^1.25`), with a small sway. No turning: the light stays top left. The clouds further on are drawn first.
- Steam made of single balls is a string of pearls, steam made of a tube is a trunk. Clouds of five balls, small at the start.
- Good Arm is a badger's paw that holds the tool: dark fur, one pale stripe, four short claws round the handle that all bend the same way, a dark sleeve that ends above the elbow. The shovel is cut out of this sheet, so it is laid over the tool (`over`) and the handle still runs through the grip; checked with rake, scythe and trowel too. Claws spread out sideways and pale strips of cloth made it a bird's wing.
- Clear pixels of these sheets carry no colour (`small()` in `wardrobe_pack.py`), which makes the files a tenth to a quarter smaller. Godot adds the edge colour on import.
- Caps with stripes and no stalk are a jester's hat. The stalk has to be seen.
- **As models (Dec 26):** `models/export.py -- wear:hedgehog,...` writes `models/grow_<name>.mdl`. The two heads of Snapdragons and the eight long quills are models of their own (`grow_snapdragons_1`, `_2`, `grow_quill_1` to `_8`), so that he wears as many as he has. The sheets, `over` and `quills` are not in the game: real depth does that. Lying down needed three changes: daisies on his soles, Undertow's left claw on the shovel, Good Arm's paw outside his hat.

## The Greenhouse (2026-12-24)

Scripts: `room.py` (builds and renders the room), `room_light.py` (night, glass, lamp light, the lit things, the keys).

- His home between graves: Victorian glass on a brick wall, half in the ground, roots through a broken pane (over the bench since the shed stands there). Iron and glass dull, only lamps and brass are warm. Nothing hangs straight.
- What can be pressed is large, has a paper label at its foot and stands clear of its neighbours. Nothing else may look like a way out or a thing to press: a ladder and a hatch were taken out for that reason.
- **A thing has moved:** `room_light.py` prints where each piece lies. Those numbers go into `ui/greenhouse.gd`.
- The shed is narrow and low, so that the keys hang free above it. Gerald moved to the corner on the right for it.
- Gerald's bowler sits level and low in front. Tipped back, the turned-up brim looks like horns.
