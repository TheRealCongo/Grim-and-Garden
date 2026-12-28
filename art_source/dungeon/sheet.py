"""The finished pieces side by side at the size of the game, on the floor they stand on.
    python sheet.py <picture.png> <floor paint> <name ...>"""
import sys, os, json
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art"); O = os.path.join(A, "dungeon")
f = Image.open(os.path.join(A, sys.argv[2] + ".png")).convert("RGB").resize((768, 384)).point(lambda v: int(v * .72)); im = Image.new("RGB", (1536, 4000))
for y in range(0, 4000, 384):
    for x in (0, 768): im.paste(f, (x, y))
x = y = 10; row = 0
for n in sys.argv[3:]:
    p = Image.open(os.path.join(O, n + ".png")).convert("RGBA"); p = p.resize((p.width * 3 // 4, p.height * 3 // 4), Image.LANCZOS)
    if x + p.width > 1526: x = 10; y += row + 12; row = 0
    im.paste(p, (x, y), p); x += p.width + 14; row = max(row, p.height)
im.crop((0, 0, 1536, y + row + 10)).save(sys.argv[1])
