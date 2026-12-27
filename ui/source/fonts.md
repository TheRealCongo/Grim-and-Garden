# Fonts: what we use, and what may go into a build

**Now:** two fonts of our own ship with the game, and nothing of ours is borrowed from the PC. Only what a player types in a script the hand has not got (Russian, Japanese) is: in the report form it would be boxes otherwise. `ui/source/fonts.py` makes them:

| Ours | For | Made out of | How it differs |
|---|---|---|---|
| `ui/fonts/grim_hand.ttf` | all plain text | Patrick Hand | 12 % larger, four arrows added |
| `ui/fonts/grim_headline.ttf` | headings, numbers, gravestone | Poller One | a fifth narrower |

Both originals stand under the SIL Open Font License 1.1: it may be bundled with a game, also a sold one, with the licence text beside it
(`LICENSES.txt`); only selling the font by itself is not allowed. A changed font may not be called "Poller" or "Poller One".
Both stand on lines as high as those of Tempus Sans and Britannic, with which every screen was laid out (up to BETA 1.2.2 they were
borrowed from the PC, and without Microsoft Office another font showed).

## The logo and the credits' logo

Painted once from Britannic Bold (`ui/source/paint.py`) and shipped as a picture. For fonts that come with Windows [Microsoft's FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq) allows a picture
of a word or phrase in a game, unless the product used is licensed for home, student or non-commercial use only. Britannic most likely
came with Office, which the FAQ does not cover. **To check before selling the game:** which Office licence this PC has, and what it says.
Redrawing the logo by hand, or from a free font, would settle it.
