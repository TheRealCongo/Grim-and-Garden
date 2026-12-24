# The wardrobe: what to make

Looks only. Ids, names and conditions live in `Ledger.TREATS` (ledger.gd); this list says what each piece looks like.
A pen drawing of every piece, front and back, follows as `ui/pictures/x_<id>.png`; model it after that, not after your own idea of the words.
Everything stays old, crooked and a little sad: dusty colours, a patch, a bent rim. Nothing jolly, nothing long and round.

| id | slot | name | what it looks like |
|---|---|---|---|
| (own) | hat | The Usual Hat | the battered top hat he has now |
| turnip_top | hat | Turnip Top | the top half of a hollowed turnip as a cap, plum fading to cream, three wilted leaves standing up |
| bee_bonnet | hat | Beekeeper's Bonnet | flat straw hat, wide brim, grey net down to the shoulders, one very small wasp sitting on top |
| halo | hat | Second-hand Halo | a dented brass ring on a bent wire that comes up from behind the collar; bare hair under it |
| nightcap | hat | The Nightcap | striped sleeping cap, plum and bone, broad at the base, folded over once, a moth-eaten bobble at ear height; never long and limp |
| nest | hat | The Tenant | an untidy bird's nest, one crow in it looking the other way, one speckled egg |
| duke_crown | hat | The Duke's Crown | iron crown of five uneven prongs, one bent, turnip leaves growing through it |
| widow_veil | hat | The Widow's Veil | small black pillbox hat, two uneven dead roses, torn lilac veil over the back of the head, face free |
| iron_cap | hat | The Iron Cap | a dented kitchen colander with a chin strap and a red brush on top; the General's idea of a helmet |
| count_topper | hat | The Count's Topper | absurdly tall silk hat, half again as tall as his own, crushed in three places, a fish bone and a fork in the band |
| gerald_bowler | hat | Gerald's Bowler | the same dark bowler with an ochre-brown band that Gerald wears, far too small, sitting on top of all that hair; a crossed plaster on it |
| (own) | coat | The Usual Coat | the plum tailcoat he has now |
| pumpkin_husk | coat | The Pumpkin Husk | a coat cut from pumpkin rind: rust-orange ribbed panels, a ragged green stalk collar, tails like peel |
| merchant | coat | The Seed Merchant | olive overcoat with too many pockets, a paper seed packet out of each, a string of keys at the belt |
| patchwork | coat | Patchwork of the Fallen | tailcoat sewn from eight different dull cloths with big uneven stitches, one square of floral curtain |
| shroud | coat | The Shroud | grey-mauve grave linen wound round the body and arms, loose ends trailing; NO hood and NO point anywhere on the head |
| dress_uniform | coat | The Dress Uniform | bandmaster's tailcoat, bottle green, frogged in tarnished brass, toadstool caps as shoulder pieces; no badges, no armband, no medals that mean anything real |
| skeleton_suit | coat | The Skeleton Suit | black tailcoat with ribs, spine and arm bones painted on by hand, slightly wrong |
| (own) | shovel | The Usual Shovel | the shovel he has now: teal in the 2D pictures, brass in the game |
| rib_shovel | shovel | The Rib Shovel | the handle a spine, clearly separate vertebrae, a bone across the top as grip; the blade a fan of ribs bound with twine |
| soup_ladle | shovel | The Soup Ladle | an enormous dented pewter ladle with a hook at its end |
| dinner_fork | shovel | The Dinner Fork | a silver dinner fork as long as he is, four tines, one bent |
| gilded_spade | shovel | The Gilded Spade | bright gold: a broad blade with scalloped shoulders, a gold grip, and teal cord wound round the handle |
| plain_truth | shovel | The Plain Truth | a rough square-edged plank, splintered at the end, one nail; nothing else |
| parasol | shovel | The Parasol | a dark violet mourning parasol, half open, two rows of lace, curved handle |

## How it goes over the undertaker's sheet

- `sprites.json` characters, same frame, anchor, anims, columns and `rects` as `undertaker`:
  `undertaker_bare` (no hat, no coat, no shovel; hair, shirt, trousers and hands stay), and one entry per piece named `wear_<id>`,
  plus `wear_hat`, `wear_coat`, `wear_shovel` for his own three.
- Each piece is rendered alone with the body as holdout (the coat with the body, the hat with the body, the shovel with body and coat),
  so the game only has to draw: bare, coat, hat, shovel, all with the same frame. Nothing worn: the usual `undertaker` sheet, as now.
- Until an entry exists the game draws what it has: the usual sheet.
