"""Paints art/small: every character page at half its size, for weak graphics cards. Run it again when art/ changes, then
`godot --headless --path . --import`.

    python tests/half_size.py [folder of the game]
"""
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

ART = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "art"


def half(name: str) -> int:
    source, target = ART / name, ART / "small" / name
    if target.exists() and target.stat().st_mtime > source.stat().st_mtime:
        return 0
    page = np.asarray(Image.open(source).convert("RGBA")).astype(np.float32)
    page = np.pad(page, ((0, -page.shape[0] % 8), (0, -page.shape[1] % 8), (0, 0)))  # cards take blocks of four pixels
    page[..., :3] *= page[..., 3:] / 255.0  # or the edges would take on the colour of nothing
    small = (page[0::2, 0::2] + page[1::2, 0::2] + page[0::2, 1::2] + page[1::2, 1::2]) / 4.0
    small[..., :3] *= 255.0 / np.maximum(small[..., 3:], 1.0)
    Image.fromarray(np.clip(small + 0.5, 0, 255).astype(np.uint8)).save(target)
    return 1


if __name__ == "__main__":
    (ART / "small").mkdir(exist_ok=True)
    listed = json.loads((ART / "sprites.json").read_text(encoding="utf8"))["characters"]
    names = sorted({name for entry in listed.values() for name in entry.get("pages", [entry.get("file")]) if name})
    with ProcessPoolExecutor(3) as workers:
        print(sum(workers.map(half, names)), "of", len(names), "pages painted")
