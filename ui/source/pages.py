"""The torn pages that hide in the hollows: small copies from making_of/ on torn paper: python ui/source/pages.py
Only our own work: nothing of the Widow's design rounds, nothing from making_of/not_for_showing, no concept pictures by others.
Every one was looked at in full size. The captions are in pages.gd."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
CUTS = {  # name: file, what to cut out (or all; several pieces go side by side), how wide the picture is on its page
    "gerald": ("art_clay_gerald.png", [(x - 98, 166, x + 98, 380) for x in (238, 706, 1200)], 640),
    "count": ("art_clay_count.png", [(x - 230, 150, x + 230, 730) for x in (404, 1231, 2043)], 640),
    "hog": ("art_clay_hog.png", [(x - 98, 126, x + 98, 310) for x in (214, 629, 1090)], 640),
    "heads": ("art_heads.png", (0, 0, 1200, 1020), 600),
    "hanging": ("undertaker_v1_hanging.png", None, 400),
    "lying": ("undertaker_v1_lying.png", None, 640),
    "tea": ("sitting_v1.png", None, 500),
    "hands": ("art_morell_hands_in_a_muddle.png", (0, 420, 1054, 880), 640),
    "thumb": ("art_count_hand_gives_a_thumbs_up.png", (0, 0, 1220, 399), 640),
    "under": ("art_undertaker_dragged_under_first_test.png", (0, 0, 1526, 616), 640),
    "shop": ("19_2208_ui_b_bench.png", None, 640),
    "topper": ("wardrobe_first_count_topper.png", None, 356),
}
EDGE = 46  # paper round the picture
sheet = Image.open(ROOT / "ui/pictures/sheet.png").convert("RGB")


def wobble(n, rng, rough):
    """A torn line: slow and quick bumps, in pixels."""
    line = np.zeros(n)
    for step, high in ((90, 7), (28, 4), (9, 2.4), (3, 1.2)):
        dots = rng.normal(0, high * rough, n // step + 3)
        line += np.interp(np.arange(n) / step, np.arange(len(dots)), dots)
    return line


for number, (name, (file, cut, wide)) in enumerate(CUTS.items()):
    rng = np.random.default_rng(number + 5)
    picture = Image.open(ROOT / "making_of" / file).convert("RGBA")
    pieces = [picture.crop(box) for box in (cut if isinstance(cut, list) else [cut])] if cut else [picture]
    picture = Image.new("RGBA", (sum(piece.width for piece in pieces), pieces[0].height))
    for i, piece in enumerate(pieces):
        picture.paste(piece, (sum(before.width for before in pieces[:i]), 0))
    picture = picture.resize((wide, round(picture.height * wide / picture.width)), Image.LANCZOS)
    drawn = picture.getextrema()[3][0] < 255  # on nothing: it goes straight onto the paper
    w, h = picture.width + EDGE * 2, picture.height + EDGE * 2
    corner = (int(rng.integers(130, 1200 - w)), int(rng.integers(110, max(111, 560 - min(h, 440)))))
    paper = sheet.crop((*corner, corner[0] + w, corner[1] + min(h, 440))).resize((w, h), Image.LANCZOS)
    if not drawn:
        ImageDraw.Draw(paper).rectangle((EDGE - 5, EDGE - 5, w - EDGE + 4, h - EDGE + 4), fill=(29, 22, 32))
    paper.paste(picture, (EDGE, EDGE), picture)
    # Three sides were cut once, one was torn out of the book.
    y, x = np.mgrid[0:h, 0:w]
    sides = [x - 12 - wobble(h, rng, 1.5)[:, None], w - 9 - x - wobble(h, rng, 0.45)[:, None], y - 9 - wobble(w, rng, 0.45)[None, :], h - 9 - y - wobble(w, rng, 0.9)[None, :]]
    inside = np.minimum.reduce(sides)
    fray = np.clip(1 - (np.minimum(sides[0], sides[3] + 2) / 9.0), 0, 1)[..., None] * (inside > 0)[..., None]  # pale where it tore
    art = np.asarray(paper, float) * (1 - fray * 0.75) + np.array([236, 222, 190]) * fray * 0.75
    alpha = np.clip(inside + 0.5, 0, 1) * 255
    page = Image.fromarray(np.dstack([art, alpha]).clip(0, 255).astype("uint8"))
    page.save(ROOT / "ui" / "pages" / f"{name}.png", optimize=True)
    print(name, page.size)
Image.open(ROOT / "ui/pages/hanging.png").resize((84, 112), Image.LANCZOS).save(ROOT / "ui/pages/found.png")  # as it lies on the ground
