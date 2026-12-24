"""The timelapse's pictures: small copies from making_of/, cut to what matters: python ui/source/dug.py
Every one was looked at in full size: no names, no addresses, no paths. Nothing is retouched."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CUTS = {  # name: file, what to cut out (or all), how wide it becomes
    "hero": ("concepts/ac96f37a-image.jpg", None, 1100),
    "lantern": ("01_1937_render_sheet.png", (0, 0, 800, 433), 800),
    "room": ("02_1956_shots_f22.png", None, 1280),
    "maps": ("08_2044_worlds_worlds.png", (0, 0, 1180, 590), 1180),
    "squares": ("11_2128_shots_shot_30.png", None, 1280),
    "storybook": ("storybook_test2.png", None, 2000),
    "nose": ("nose.png", (0, 0, 1412, 700), 1200),
    "gui_a": ("17_2207_ui_a_title.png", None, 960),
    "gui_b": ("16_2207_ui_b_title.png", None, 960),
    "sheet": ("24_2302_._smooth_sheet.png", (0, 0, 1704, 1124), 1200),
    "pen": ("undertaker_v1_standing.png", None, 500),
    "itself": ("timelapse_itself.png", None, 1280),
    "now": ("35_0109_world1_duke.png", None, 1280),
}

for name, (file, cut, wide) in CUTS.items():
    if not (ROOT / "making_of" / file).exists():
        print("missing:", file)
        continue
    image = Image.open(ROOT / "making_of" / file)
    image = image.crop(cut) if cut else image
    if wide != image.width:
        image = image.resize((wide, round(image.height * wide / image.width)), Image.LANCZOS)
    if image.mode == "RGBA" and image.getextrema()[3][0] < 255:
        image.save(ROOT / "ui" / "dug" / f"{name}.png", optimize=True)
    else:
        image.convert("RGB").save(ROOT / "ui" / "dug" / f"{name}.jpg", quality=90)
