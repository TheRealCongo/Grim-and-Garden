# Fonts: what we use, and what may go into a build

Checked on 2026-12-24: the copyright, licence and embedding fields inside the font files on this PC, and
[Microsoft's font redistribution FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq). This is a reading of those
sources, not legal advice.

**Now:** no font file is in the project. `ui/ink.gd` asks the PC for fonts by name and takes the first one it has. That is allowed.
**The catch:** the two we designed with, Tempus Sans and Britannic, normally arrive with Microsoft Office, not with Windows. A player
without Office sees the next name in the list, so the game looks plainer there. Not tried on such a PC yet.

## In use, in the order they are tried

| Font | For | Usually comes with | Rights (from the file) | Ship the file in a build? |
|---|---|---|---|---|
| Tempus Sans ITC | all plain text | Office | (c) International Typeface Corporation 1996, portions Microsoft | **No** |
| Papyrus | if missing | Office | (c) Esselte Corporation 1997, portions Microsoft | **No** |
| Segoe Print | if missing | Windows | (c) The Monotype Corporation 2008, supplied by Microsoft | **No** |
| Trebuchet MS | if missing | Windows | (c) Microsoft Corporation 2016 | **No** |
| Britannic Bold | headings, numbers, gravestone | Office | (c) Stephenson Blake 1992, data URW, portions Microsoft | **No** |
| Bernard MT Condensed | if missing | Office | (c) The Monotype Corporation 1993, Microsoft | **No** |
| Cooper Black | if missing | Office | data (c) URW, additional data Monotype, Microsoft 1994 | **No** |
| Rockwell | if missing | Office | (c) The Monotype Corporation 1992-1997 | **No** |
| Georgia | if missing | Windows | (c) Microsoft Corporation 2016 | **No** |

"Usually comes with" is from general knowledge; the files do not say. All nine carry the flag "editable embedding" (fsType 8). That is for
documents only: the FAQ says plainly that it does not cover games, and that turning a font into a bitmap font is not allowed either.

## The logo and the credits' logo

Painted once from Britannic Bold (`ui/source/paint.py`) and shipped as a picture. For fonts that come with Windows the FAQ allows a picture
of a word or phrase in a game, unless the product used is licensed for home, student or non-commercial use only. Britannic most likely
came with Office, which the FAQ does not cover. **To check before selling the game:** which Office licence this PC has, and what it says.
Redrawing the logo by hand, or from a free font, would settle it.

## What we could ship instead

All of these are under the SIL Open Font License 1.1: they may be bundled with a game, also a sold one, with the licence text beside them;
only selling the font by itself is not allowed. Nothing has been downloaded, and none has been tried in the game.

| Instead of | Closest free font | How close (my judgement, not compared side by side) |
|---|---|---|
| Tempus Sans ITC | **Patrick Hand** (Patrick Wagesreiter) | as legible and as handwritten, but rounder and less old-fashioned |
| Britannic Bold | **Poller One** (Yvonne Schüttler) | the same fat and thin strokes, a little wider |
| Britannic Bold, lighter | **Federo** (Cyreal) | the same period feeling, but only a regular weight; needs thickening |

Already on this PC and under the same licence, but further away in style: Almendra (Ana Sanfelippo), Lora (Cyreal), Montserrat.

## Suggestion

Before a build leaves this PC: get Patrick Hand and Poller One, put both files and their licence texts into `ui/fonts/`, name them first in
`ui/ink.gd`, and run `tests/ui_shots.gd`, which checks that every epitaph still fits its stone. Then every player sees the same game.
