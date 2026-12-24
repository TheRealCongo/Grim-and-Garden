"""Spectrogram pictures for checking by eye. Usage: python pictures.py out.png file[@start-end] ..."""
import sys
from synth import *
from PIL import Image, ImageDraw


def spec(x, w=620, h=230, fmax=12000, floor=-75):
    n = 1024
    x = np.pad(x, n)
    hop = max(1, (len(x) - n) // w)
    F = np.array([np.abs(np.fft.rfft(x[i * hop:i * hop + n] * np.hanning(n))) for i in range(w) if i * hop + n <= len(x)]).T
    D = 20 * np.log10(F + 1e-9); D -= D.max()
    fr = 50 * (fmax / 50) ** (np.arange(h)[::-1] / (h - 1))       # log frequency, 50 Hz to 12 kHz
    img = np.clip((D[np.clip((fr * n / SR).round().astype(int), 0, n // 2)] - floor) / -floor, 0, 1)
    rgb = np.clip(np.stack([img * 2.2 - .5, np.clip(img * 1.8 - .9, 0, 1) + .1 * img, .7 * np.sin(img * np.pi) + (img > .9) * .6], -1), 0, 1)
    im = Image.fromarray((rgb * 255).astype("u1"))
    d = ImageDraw.Draw(im)
    for f in (100, 300, 1000, 3000, 10000):
        yy = int((h - 1) * (1 - np.log(f / 50) / np.log(fmax / 50)))
        d.line([(0, yy), (6, yy)], fill="white"); d.text((9, yy - 6), str(f), fill="white")
    return im


def wavepic(x, w=620, h=60):
    im = Image.new("RGB", (w, h), "#181420"); d = ImageDraw.Draw(im)
    x = x / np.abs(x).max()
    for i, c in enumerate(np.array_split(x, w)):
        d.line([(i, h / 2 - c.max() * h / 2), (i, h / 2 - c.min() * h / 2)], fill="#d8b878")
    return im


if __name__ == "__main__":
    cells = []
    for a in sys.argv[2:]:
        p = a.split("@")
        x = (np.load(p[0]) if p[0].endswith(".npy") else load(p[0])).mean(0)
        if len(p) > 1:
            s, e = map(float, p[1].split("-")); x = x[int(s * SR):int(e * SR)]
        im = Image.new("RGB", (630, 312), "#302838")
        im.paste(wavepic(x), (4, 16)); im.paste(spec(x), (4, 78))
        ImageDraw.Draw(im).text((6, 2), f"{os.path.basename(p[0])} {p[1] if len(p) > 1 else ''}  {len(x)/SR:.2f} s", fill="white")
        cells.append(im)
    sheet = Image.new("RGB", (1260, 312 * ((len(cells) + 1) // 2)))
    for i, c in enumerate(cells):
        sheet.paste(c, (630 * (i % 2), 312 * (i // 2)))
    sheet.save(sys.argv[1])
