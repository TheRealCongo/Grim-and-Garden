"""Makes the game's icon from Congo's picture: the white corners become clear, the letters brighter. For the small sizes the
letters are a little larger and lose their hatching, which only turns to dirt there.

    python make_icon.py <folder for the result>
"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE)
TILE = np.array([8, 6, 9.])
DARK, LINE = np.array([39, 26, 39.]), np.array([116, 91, 113.])  # the letters as they came
RUST = np.array([156, 61, 34.])
PURPLE, PALE, ORANGE = np.array([150, 104, 160.]), np.array([224, 200, 226.]), np.array([232, 104, 48.])

a = np.asarray(Image.open(HERE / "icon_from_congo.jpg").convert("RGB")).astype(float)
light = a.mean(2)
n = a.shape[0]
y, x = np.mgrid[0:n, 0:n]
# the tile: outside is whatever white hangs together with a corner
flood = light > 60
seen = np.zeros_like(flood)
stack = [(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)]
while stack:
    j, i = stack.pop()
    if 0 <= j < n and 0 <= i < n and flood[j, i] and not seen[j, i]:
        seen[j, i] = True
        stack += [(j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)]
near = np.asarray(Image.fromarray(seen).convert("L").filter(ImageFilter.MaxFilter(7))) > 0
clear = np.where(near, np.clip((255 - light) / (255 - 24), 0, 1), 1.0)

inside = (x > 60) & (x < 965) & (y > 240) & (y < 805)
orange = inside & (x > 395) & (x < 625)
violet = inside & ~orange
body = np.clip((light - 10) / (34.7 - 10), 0, 1) * violet  # how much of a letter is here
lines = np.clip((light - 42) / (106.7 - 42), 0, 1) * violet
rust = np.clip((a[..., 0] - 20) / (RUST[0] - 20), 0, 1) * orange

def picture(size, zoom=1.0, hatched=True):
    ink = PURPLE + (PALE - PURPLE) * (lines[..., None] if hatched else 0)
    letters = np.dstack([ink * body[..., None] + ORANGE * rust[..., None], 255 * np.clip(body + rust, 0, 1)])
    cover = letters[..., 3:] / 255
    letters[..., :3] = np.where(cover > 0, letters[..., :3] / np.maximum(cover, 1e-6), 0)
    ground = np.dstack([np.where(near[..., None], [23, 21, 24], np.where(inside[..., None], TILE, a)), 255 * clear])
    top = Image.fromarray(np.clip(letters, 0, 255).astype("uint8"), "RGBA")
    if zoom != 1:
        w = round(n * zoom)
        top = top.resize((w, w), Image.LANCZOS).crop(((w - n) // 2,) * 2 + ((w - n) // 2 + n,) * 2)
    whole = Image.alpha_composite(Image.fromarray(np.clip(ground, 0, 255).astype("uint8"), "RGBA"), top)
    # shrink with the colour weighed by its cover, so that no white creeps in at the rim
    p = np.asarray(whole).astype(float); p[..., :3] *= p[..., 3:] / 255
    if size == n: return whole
    s = np.dstack([np.asarray(Image.fromarray(p[..., c].astype("float32"), "F").resize((size, size), Image.BOX if size < 64 else Image.LANCZOS)) for c in range(4)])
    s[..., :3] = np.where(s[..., 3:] > 0, s[..., :3] / np.maximum(s[..., 3:] / 255, 1e-6), 0)
    return Image.fromarray(np.clip(s + .5, 0, 255).astype("uint8"), "RGBA")

if __name__ == "__main__":
    sizes = [picture(s, 1.06 if s <= 48 else 1.0, s > 48) for s in (16, 20, 24, 32, 40, 48, 64, 128, 256)]
    sizes[-1].save(OUT / "grim_garden.ico", sizes=[i.size for i in sizes], append_images=sizes[:-1], bitmap_format="bmp")
    picture(1024).save(OUT / "icon_1024.png")
