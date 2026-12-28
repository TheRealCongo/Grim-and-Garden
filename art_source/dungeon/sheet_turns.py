"""All eight views of whatever turns with the map, their feet on one line, on the game's ground.
    python sheet_turns.py <out.png> name [name ...]     the cross is the anchor, the arrow is where the front looks"""
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art"); D = json.load(open(os.path.join(ART, "dungeon", "pieces.json")))
out, names = sys.argv[1], sys.argv[2:]; g = Image.open(os.path.join(ART, "dungeon", "ground_cave.png")).convert("RGB"); rows = []
f = ImageFont.truetype(os.path.join(ART, "..", "ui", "fonts", "grim_headline.ttf"), 26)
for n in names:
    P = [D["%s_%d" % (n, k)] for k in range(8)]; l = max(p["anchor"][0] for p in P) + 14; r = max(p["size"][0] - p["anchor"][0] for p in P) + 14; u = max(p["anchor"][1] for p in P) + 44; l, r = max(l, 112), max(r, 112); b = max(p["size"][1] - p["anchor"][1] for p in P) + 14; four = l + r > 300; c = 4 if four else 8
    im = Image.new("RGB", (c * (l + r), (8 // c) * (u + b)))
    for y in range(0, im.height, g.height):
        for x in range(0, im.width, g.width): im.paste(g, (x, y))
    d = ImageDraw.Draw(im)
    for k, p in enumerate(P):
        x, y = k % c * (l + r) + l, k // c * (u + b) + u; q = Image.open(os.path.join(ART, p["file"])); im.paste(q, (x - p["anchor"][0], y - p["anchor"][1]), q); d.line([x - 9, y, x + 9, y], fill=(255, 90, 60), width=2); d.line([x, y - 9, x, y + 9], fill=(255, 90, 60), width=2)
        a = math.radians(135 - 45 * k); X, Y = x - l + 30, y - u + 24; e = (X + 20 * math.cos(a), Y + 20 * math.sin(a)); d.line([X, Y, *e], fill=(255, 220, 90), width=4); d.ellipse([e[0] - 5, e[1] - 5, e[0] + 5, e[1] + 5], fill=(255, 220, 90)); d.text((X + 34, Y - 14), "%s_%d" % (n, k), font=f, fill=(255, 240, 200), stroke_width=3, stroke_fill=(30, 18, 26))
    rows.append(im)
W = max(i.width for i in rows); s = Image.new("RGB", (W, sum(i.height for i in rows)), (30, 18, 26)); y = 0
for i in rows: s.paste(i, (0, y)); y += i.height
s.save(out); print(s.size)
