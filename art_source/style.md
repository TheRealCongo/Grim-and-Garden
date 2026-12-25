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

## The Greenhouse (2026-12-24)

Scripts: `room.py` (builds and renders the room), `room_light.py` (night, glass, lamp light, the lit things, the keys).

- His home between graves: Victorian glass on a brick wall, half in the ground, roots through a broken pane (over the bench since the shed stands there). Iron and glass dull, only lamps and brass are warm. Nothing hangs straight.
- What can be pressed is large, has a paper label at its foot and stands clear of its neighbours. Nothing else may look like a way out or a thing to press: a ladder and a hatch were taken out for that reason.
- **A thing has moved:** `room_light.py` prints where each piece lies. Those numbers go into `ui/greenhouse.gd`.
- The shed is narrow and low, so that the keys hang free above it. Gerald moved to the corner on the right for it.
- Gerald's bowler sits level and low in front. Tipped back, the turned-up brim looks like horns.
