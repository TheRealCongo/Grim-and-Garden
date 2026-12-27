"""The game's two fonts, made out of two open ones (SIL Open Font License 1.1, texts beside them and in LICENSES.txt):
  ui/fonts/grim_hand.ttf      Patrick Hand, 12 % larger, with four arrows for the names of the keys
  ui/fonts/grim_headline.ttf  Poller One, a fifth narrower, with S and Z as Czechs and Croats write them, for names. Its licence keeps the name "Poller" for the original, so ours has its own.
Both stand on lines as high as those of the fonts every screen was laid out with. Needs nothing but Python: python fonts.py"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
ARROW = [(178, 0), (172, 520), (84, 425), (35, 475), (208, 672), (385, 468), (336, 420), (243, 522), (250, 4)]  # upwards, clockwise
TURNS = {0x2191: lambda x, y: (x, y), 0x2192: lambda x, y: (y, 520 - x), 0x2193: lambda x, y: (420 - x, 672 - y), 0x2190: lambda x, y: (672 - y, 100 + x)}


def s16(b, o): return struct.unpack_from(">h", b, o)[0]
def u16(b, o): return struct.unpack_from(">H", b, o)[0]


def read(path):
    d = open(path, "rb").read()
    tables = {}
    for i in range(u16(d, 4)):
        name, _, at, long = struct.unpack_from(">4sIII", d, 12 + 16 * i)
        tables[name.decode()] = bytearray(d[at:at + long])
    return tables


def glyphs(T):
    """Every glyph as bytes, and its [advance, left side]."""
    count, long, many = u16(T["maxp"], 4), s16(T["head"], 50), u16(T["hhea"], 34)
    at = [struct.unpack_from(">I", T["loca"], 4 * i)[0] if long else 2 * u16(T["loca"], 2 * i) for i in range(count + 1)]
    shapes = [bytes(T["glyf"][at[i]:at[i + 1]]) for i in range(count)]
    room = [[u16(T["hmtx"], 4 * i), s16(T["hmtx"], 4 * i + 2)] if i < many else [u16(T["hmtx"], 4 * many - 4), s16(T["hmtx"], 4 * many + 2 * (i - many))] for i in range(count)]
    return shapes, room


def outline(contour_ends, flags, xs, ys):
    delta = lambda v: b"".join(struct.pack(">h", a - z) for a, z in zip(v, [0] + v))
    return struct.pack(">5h", len(contour_ends), min(xs), min(ys), max(xs), max(ys)) + b"".join(struct.pack(">H", e) for e in contour_ends) \
        + b"\0\0" + bytes(f & 1 for f in flags) + delta(xs) + delta(ys)


def narrower(b, wide):
    if not b:
        return b
    contours = s16(b, 0)
    if contours < 0:  # put together out of other glyphs: only their places move
        h, p = bytearray(b), 10
        for o in (2, 6):
            struct.pack_into(">h", h, o, round(s16(b, o) * wide))
        while True:
            f = u16(b, p)
            if f & 1:
                struct.pack_into(">h", h, p + 4, round(s16(b, p + 4) * wide))
            else:
                struct.pack_into(">b", h, p + 4, round(struct.unpack_from(">b", b, p + 4)[0] * wide))
            p += (8 if f & 1 else 6) + (2 if f & 8 else 4 if f & 64 else 8 if f & 128 else 0)
            if not f & 32:
                return bytes(h)
    ends = [u16(b, 10 + 2 * i) for i in range(contours)]
    p, points, flags = 10 + 2 * contours, ends[-1] + 1, []
    p += 2 + u16(b, p)
    while len(flags) < points:
        f = b[p]
        p += 1
        flags.append(f)
        if f & 8:
            flags += [f] * b[p]
            p += 1
    axes = []
    for short, same in ((2, 16), (4, 32)):
        v, line = 0, []
        for f in flags:
            if f & short:
                v += b[p] if f & same else -b[p]
                p += 1
            elif not f & same:
                v += s16(b, p)
                p += 2
            line.append(v)
        axes.append(line)
    return outline(ends, flags, [round(x * wide) for x in axes[0]], axes[1])


def letters(T):
    """Which letter is which glyph, out of the table for Windows."""
    c = T["cmap"]
    for i in range(u16(c, 2)):
        platform, kind, at = struct.unpack_from(">HHI", c, 4 + 8 * i)
        if (platform, kind) == (3, 1):
            break
    n, found = u16(c, at + 6) // 2, {}
    for k in range(n):
        end, start = u16(c, at + 14 + 2 * k), u16(c, at + 16 + 2 * n + 2 * k)
        step, far_at = u16(c, at + 16 + 4 * n + 2 * k), at + 16 + 6 * n + 2 * k
        for code in range(start, min(end, 0xFFFE) + 1):
            far = u16(c, far_at)
            g = (code + step) & 0xFFFF if not far else u16(c, far_at + far + 2 * (code - start))
            if far and g:
                g = (g + step) & 0xFFFF
            if g:
                found[code] = g
    return found


def hooked(shapes, known, letter):
    """The letter with a hook on it (a caron): the font's own circumflex, upside down."""
    box = lambda g: struct.unpack_from(">4h", shapes[g], 2)
    under, roof, low, both = known[ord(letter)], known[0x2C6], known[ord("e")], known[0xEA]
    left, _, right, top = box(under)
    a, _, b, high = box(roof)
    deep = high - box(roof)[1]
    gap = box(both)[3] - box(low)[3] - deep  # as far above it as over the e
    x, y = round((left + right - a - b) / 2), top + gap + high
    return struct.pack(">5h", -1, min(left, a + x), box(under)[1], max(right, b + x), top + gap + deep) \
        + struct.pack(">2H2h", 0x23, under, 0, 0) + struct.pack(">2H4h", 0x1043, roof, x, y, 0x4000, -0x4000)


def make(source, to, name, up, down, wide=1.0, size=1.0, arrows=False, hooks=""):
    T = read(os.path.join(HERE, source))
    shapes, room = glyphs(T)
    known = letters(T)
    if wide != 1.0:
        shapes = [narrower(b, wide) for b in shapes]
        room = [[round(a * wide), round(l * wide)] for a, l in room]
        for t in ("fpgm", "prep", "cvt "):  # made for the old widths
            T.pop(t, None)
    if arrows:
        for code, turn in TURNS.items():
            points = [turn(x, y) for x, y in ARROW]
            left = min(x for x, y in points) - 30
            xs, ys = [x - left for x, y in points], [y for x, y in points]
            known[code] = len(shapes)
            shapes.append(outline([len(points) - 1], [1] * len(points), xs, ys))
            room.append([max(xs) + 30, min(xs)])
    for plain, with_hook in zip("SsZz", hooks):
        known[ord(with_hook)] = len(shapes)
        shapes.append(hooked(shapes, known, plain))
        room.append([room[known[ord(plain)]][0], struct.unpack_from(">h", shapes[-1], 2)[0]])
    for t in ("DSIG", "FFTM", "hdmx", "VDMX", "LTSH"):
        T.pop(t, None)

    units = round(u16(T["head"], 18) / size)
    struct.pack_into(">H", T["head"], 18, units)
    up, down = round(up * units), round(down * units)
    struct.pack_into(">3h", T["hhea"], 4, up, -down, 0)
    struct.pack_into(">3h2H", T["OS/2"], 68, up, -down, 0, up, down)

    body, places = b"", [0]
    for b in shapes:
        body += b + b"\0" * (-len(b) % 4)
        places.append(len(body))
    T["glyf"], T["loca"] = body, b"".join(struct.pack(">I", v) for v in places)
    struct.pack_into(">h", T["head"], 50, 1)
    struct.pack_into(">H", T["maxp"], 4, len(shapes))
    struct.pack_into(">H", T["hhea"], 34, len(shapes))
    struct.pack_into(">H", T["hhea"], 10, max(a for a, l in room))
    T["hmtx"] = b"".join(struct.pack(">Hh", a, l) for a, l in room)
    groups = b"".join(struct.pack(">3I", c, c, g) for c, g in sorted(known.items()))
    table = struct.pack(">HHIII", 12, 0, 16 + len(groups), 0, len(known)) + groups
    T["cmap"] = struct.pack(">HHHHI", 0, 1, 3, 10, 12) + table
    T["post"] = struct.pack(">I", 0x00030000) + bytes(T["post"][4:32])

    old, said = T["name"], {}
    for i in range(u16(old, 2)):
        platform, _, _, what, long, at = struct.unpack_from(">6H", old, 6 + 12 * i)
        if platform == 3:
            said[what] = bytes(old[u16(old, 4) + at:u16(old, 4) + at + long]).decode("utf-16-be")
    ours = {0: said[0], 1: name, 2: "Regular", 3: name + " for Grim & Garden", 4: name, 5: "Version 1.0", 6: name.replace(" ", ""),
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.", 14: "https://openfontlicense.org"}
    rows, words = b"", b""
    for what, text in sorted(ours.items()):
        raw = text.encode("utf-16-be")
        rows += struct.pack(">6H", 3, 1, 0x409, what, len(raw), len(words))
        words += raw
    T["name"] = struct.pack(">3H", 0, len(ours), 6 + len(rows)) + rows + words

    struct.pack_into(">I", T["head"], 8, 0)
    total = lambda b: sum(struct.unpack(">%dI" % ((len(b) + 3) // 4), bytes(b) + b"\0" * (-len(b) % 4))) & 0xFFFFFFFF
    near = 1
    while near * 2 <= len(T):
        near *= 2
    head, body, start = struct.pack(">I4H", 0x00010000, len(T), near * 16, near.bit_length() - 1, (len(T) - near) * 16), b"", 12 + 16 * len(T)
    for t in sorted(T):
        if t == "head":
            place = start + len(body)
        head += struct.pack(">4sIII", t.encode(), total(T[t]), start + len(body), len(T[t]))
        body += bytes(T[t]) + b"\0" * (-len(T[t]) % 4)
    done = bytearray(head + body)
    struct.pack_into(">I", done, place + 8, (0xB1B0AFBA - total(done)) & 0xFFFFFFFF)
    path = os.path.join(HERE, "..", "fonts", to)
    open(path, "wb").write(done)
    print(to, len(shapes), "glyphs", len(known), "letters", len(done), "bytes")


if __name__ == "__main__":
    make("PatrickHand-Regular.ttf", "grim_hand.ttf", "Grim Hand", 0.9639, 0.3408, size=1.12, arrows=True)
    make("PollerOne.ttf", "grim_headline.ttf", "Grim Headline", 0.8335, 0.1665, wide=0.8, hooks="ŠšŽž")
