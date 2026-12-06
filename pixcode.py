"""pixcode: draw pixel art in code, with no image model.

How it works:
- Draw at SCALE times the final size (3 by default), using pure numbered inks.
- At the end, each SCALE x SCALE block takes the ink that covers most of it (a vote, not an average).
- The result has sharp pixels, no blended colors and no blur.

All coordinates are in FINAL pixels (floats are allowed): x from 0 to W, y from 0 to H, y points down.
A stroke width w is also in final pixels. w = 1 gives a clean line. w < 0.6 gives a broken line
(the vote keeps it only in some places, which is useful for hatching and texture).

Example:
    from pixcode import Canvas
    t = Canvas(400, 600, {"K": (0, 0, 0), "W": (255, 255, 255), "Y": (245, 200, 0)}, bg="K", seed=7)
    t.dither(None, "Y", lambda x, y: y / 600)       # ordered-dither gradient
    t.poly([(0, 600), (200, 380), (400, 600)], fill="W", outline="K", w=1)
    t.text(200, 580, "HELLO", "W", center=True)
    t.save("poster.png")

Review tools (command line):
    python3 pixcode.py sheet a.png b.png c.png -o sheet.png
    python3 pixcode.py zoom poster.png X0 Y0 X1 Y1 [FACTOR] -o zoom.png
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# 8x8 Bayer matrix (thresholds 0..1) for ordered dithering.
_B2 = np.array([[0, 2], [3, 1]])
def _bayer(n):
    m = _B2
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / m.size
BAYER8 = _bayer(8)

# 5x7 bitmap font (capitals, digits, common punctuation). One cell = one final pixel * size.
_G = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#", "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.", "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####", "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####", "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.", "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.", "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.", "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.", "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####", "3": "#####|...#.|..#..|...#.|....#|#...#|.###.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": "..##.|.#...|#....|####.|#...#|#...#|.###.", "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|...#.|.##..",
    " ": ".....|.....|.....|.....|.....|.....|.....", ".": ".....|.....|.....|.....|.....|.##..|.##..",
    ",": ".....|.....|.....|.....|.##..|..#..|.#...", ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..", "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "-": ".....|.....|.....|#####|.....|.....|.....", "'": "..#..|..#..|.#...|.....|.....|.....|.....",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....", "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.", ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    '"': ".#.#.|.#.#.|.....|.....|.....|.....|.....", "=": ".....|.....|#####|.....|#####|.....|.....",
    "#": ".#.#.|#####|.#.#.|.#.#.|.#.#.|#####|.#.#.", "%": "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
}
FONT_5X7 = {k: [[c == "#" for c in row] for row in v.split("|")] for k, v in _G.items()}


class Canvas:
    def __init__(self, W, H, inks, bg=None, scale=3, seed=0):
        """inks: dict name -> (r, g, b), in PRIORITY ORDER (on a tie in the vote, the first ink wins,
        so put the line ink, often black, first). bg: ink name (default: the first one)."""
        if len(inks) > 255:
            raise ValueError("too many inks")
        self.W, self.H, self.s = W, H, scale
        self.names = list(inks)
        self.rgb = [tuple(inks[n]) for n in self.names]
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.rng = random.Random(seed)
        self.img = Image.new("L", (W * scale, H * scale), self.idx[bg or self.names[0]])
        self.d = ImageDraw.Draw(self.img)

    # ---------- conversions ----------
    def _i(self, ink):
        if ink is None:
            return None
        if isinstance(ink, int):
            return ink
        return self.idx[ink]

    def _p(self, pts):
        s = self.s
        return [(x * s, y * s) for x, y in pts]

    def _w(self, w):
        return max(1, int(round(w * self.s)))

    # ---------- shapes ----------
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=1):
        s = self.s
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
        self.d.rectangle([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], fill=self._i(fill), outline=self._i(outline),
                         width=self._w(w) if outline is not None else 0)

    def poly(self, pts, fill=None, outline=None, w=1):
        if len(pts) < 3:
            return
        self.d.polygon(self._p(pts), fill=self._i(fill), outline=self._i(outline),
                       width=self._w(w) if outline is not None else 1)

    def line(self, pts, ink, w=1):
        if len(pts) < 2:
            return
        self.d.line(self._p(pts), fill=self._i(ink), width=self._w(w), joint="curve")

    def ell(self, cx, cy, r, fill=None, outline=None, w=1):
        """r: radius, or (rx, ry)."""
        rx, ry = (r, r) if not isinstance(r, (tuple, list)) else r
        s = self.s
        self.d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=self._i(fill),
                       outline=self._i(outline), width=self._w(w) if outline is not None else 1)

    def arc(self, cx, cy, r, a0, a1, ink, w=1):
        """Angles in degrees, 0 = right, clockwise (as in PIL)."""
        rx, ry = (r, r) if not isinstance(r, (tuple, list)) else r
        s = self.s
        self.d.arc([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], a0, a1, fill=self._i(ink),
                   width=self._w(w))

    def bezier(self, p0, p1, p2, p3=None, n=24):
        """Points of a Bezier curve (quadratic if p3 is None). Pass them to line() or poly()."""
        out = []
        for k in range(n + 1):
            t = k / n
            if p3 is None:
                a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
                out.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
            else:
                a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
                out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
        return out

    # ---------- exact pixels (a whole block, survives the vote) ----------
    def px(self, x, y, ink):
        x, y, s = int(x), int(y), self.s
        if 0 <= x < self.W and 0 <= y < self.H:
            self.d.rectangle([x * s, y * s, x * s + s - 1, y * s + s - 1], fill=self._i(ink))

    def blocks(self, mask, ink):
        """mask: boolean array (H, W) in final pixels. Fills those whole pixels."""
        big = np.array(self.img)
        m = np.repeat(np.repeat(np.asarray(mask, bool), self.s, 0), self.s, 1)
        big[m] = self._i(ink)
        self._set(big)

    # ---------- regions and dithering ----------
    def region(self, shape=None):
        """Boolean mask (H, W) in final pixels. shape: None (whole canvas), a list of points (polygon),
        or a function f(draw, s) that draws in white on an L layer at scale s (final pixels * s)."""
        if shape is None:
            return np.ones((self.H, self.W), bool)
        layer = Image.new("L", (self.W * self.s, self.H * self.s), 0)
        dd = ImageDraw.Draw(layer)
        if callable(shape):
            shape(dd, self.s)
        else:
            dd.polygon(self._p(shape), fill=255)
        a = np.array(layer).reshape(self.H, self.s, self.W, self.s).mean(axis=(1, 3))
        return a >= 128

    def dither(self, shape, ink, density, matrix=None, offset=(0, 0)):
        """Ordered dither (Bayer 8x8) inside a region. density: 0..1, or a function f(x, y) -> 0..1
        (x, y in final pixels, called on numpy arrays). Use it for sky gradients, shadows and lamp light."""
        m = self.region(shape)
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        dens = density(xx + 0.5, yy + 0.5) if callable(density) else np.full(m.shape, float(density))
        B = BAYER8 if matrix is None else np.asarray(matrix, float)
        n = B.shape[0]
        thr = B[(yy + offset[1]) % n, (xx + offset[0]) % n]
        self.blocks(m & (np.asarray(dens) > thr), ink)

    def dots(self, shape, ink, step=3, size=1, offset=(0, 0)):
        """Regular dot screen (halftone): one dot of size x size every `step` pixels."""
        m = self.region(shape)
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        g = (((xx + offset[0]) % step) < size) & (((yy + offset[1]) % step) < size)
        self.blocks(m & g, ink)

    def hatch(self, shape, ink, angle=45, step=4, w=1):
        """Parallel lines (angle in degrees) clipped to the region."""
        m = self.region(shape)
        yy, xx = np.mgrid[0:self.H * self.s, 0:self.W * self.s] / self.s
        a = math.radians(angle)
        u = xx * math.sin(a) - yy * math.cos(a)
        band = (np.mod(u, step) < max(w, 1.0 / self.s))
        big = np.array(self.img)
        mb = np.repeat(np.repeat(m, self.s, 0), self.s, 1)
        big[mb & band] = self._i(ink)
        self._set(big)

    def stipple_around(self, source_ink, ink, radius=2.0, threshold=0.25, shape=None, density=0.5):
        """Dark stipple near the strokes of one ink (blurred mask, thresholded, crossed with a dither)."""
        a = np.array(self.vote()) == self._i(source_ink)
        im = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
        f = np.array(im) / 255.0
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        thr = BAYER8[yy % 8, xx % 8]
        m = (f > threshold) & (~a) & (thr < density) & self.region(shape)
        self.blocks(m, ink)

    # ---------- text ----------
    def text(self, x, y, string, ink, size=1, spacing=1, center=False, right=False, leading=2):
        """5x7 bitmap font (lowercase is converted). y = top of the text. Returns the width."""
        lines = string.upper().split("\n")
        width = 0
        for li, l in enumerate(lines):
            Lw = (len(l) * (5 + spacing) - spacing) * size
            width = max(width, Lw)
            x0 = x - Lw / 2 if center else (x - Lw if right else x)
            y0 = y + li * (7 + leading) * size
            for ci, ch in enumerate(l):
                g = FONT_5X7.get(ch, FONT_5X7["?"])
                for r, row in enumerate(g):
                    for c, on in enumerate(row):
                        if on:
                            for a in range(size):
                                for b in range(size):
                                    self.px(x0 + (ci * (5 + spacing) + c) * size + a, y0 + r * size + b, ink)
        return width

    def text_ttf(self, x, y, string, ink, font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  size=24, center=False):
        """Large title with a vector font, without anti-aliasing (size in final pixels)."""
        if not os.path.exists(font):
            font = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "rubik-900.ttf")
        f = ImageFont.truetype(font, int(size * self.s))
        self.d.fontmode = "1"
        bb = self.d.textbbox((0, 0), string, font=f)
        X = x * self.s - ((bb[2] - bb[0]) / 2 if center else 0) - bb[0]
        self.d.text((X, y * self.s - bb[1]), string, fill=self._i(ink), font=f)
        return (bb[2] - bb[0]) / self.s

    # ---------- direct access ----------
    def as_array(self):
        """Copy of the large layer (H*s, W*s) of ink indices, for per-pixel tests."""
        return np.array(self.img)

    def from_array(self, big):
        self._set(big)

    def _set(self, big):
        self.img = Image.fromarray(np.asarray(big, np.uint8), "L")
        self.d = ImageDraw.Draw(self.img)

    # ---------- output ----------
    def vote(self):
        """Vote per s x s block: the most present ink wins (tie = the first ink in the order)."""
        H, W, s = self.H, self.W, self.s
        b = np.array(self.img).reshape(H, s, W, s).transpose(0, 2, 1, 3).reshape(H, W, s * s)
        n = len(self.names)
        counts = np.stack([(b == k).sum(-1) for k in range(n)])
        return counts.argmax(0).astype(np.uint8)

    def save(self, path, x2=True):
        """Write the final PNG (W x H, pure inks) and, if x2, a 2x copy without smoothing for review."""
        ind = self.vote()
        pal = np.array(self.rgb, np.uint8)
        im = Image.fromarray(pal[ind], "RGB")
        im.save(path)
        if x2:
            im.resize((self.W * 2, self.H * 2), Image.NEAREST).save(path.rsplit(".", 1)[0] + "-x2.png")
        return im


# ---------- review tools ----------
def sheet(paths, dest, margin=10, bg=(30, 30, 30)):
    ims = [Image.open(c).convert("RGB") for c in paths]
    W = sum(i.width for i in ims) + margin * (len(ims) + 1)
    H = max(i.height for i in ims) + 2 * margin
    img = Image.new("RGB", (W, H), bg)
    x = margin
    for i in ims:
        img.paste(i, (x, margin)); x += i.width + margin
    img.save(dest)


def zoom(path, x0, y0, x1, y1, factor, out):
    im = Image.open(path).convert("RGB").crop((x0, y0, x1, y1))
    im.resize((im.width * factor, im.height * factor), Image.NEAREST).save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] in ("sheet", "zoom") and "-o" in a:
        o = a[a.index("-o") + 1]
        rest = [v for i, v in enumerate(a[1:], 1) if v != "-o" and a[i - 1] != "-o"]
        if a[0] == "sheet":
            sheet(rest, o)
        else:
            c, x0, y0, x1, y1 = rest[0], *map(int, rest[1:5])
            zoom(c, x0, y0, x1, y1, int(rest[5]) if len(rest) > 5 else 4, o)
        print(o)
    else:
        print(__doc__)
