# pixcode

A small Python kit that lets a coding agent draw pixel art posters in pure code. The poster below was drawn by an AI coding agent in pure Python, with no image model.

![LAST STOP poster](examples/last-stop/poster-x2.png)

The poster is 400 x 600 pixels and uses 7 inks. One Python script of about 700 lines makes it. The agent wrote it in 4 passes in about 20 minutes. After each pass it looked at the result and fixed what was wrong.

![Passes 1 to 4](examples/last-stop/passes.png)

From left to right: pass 1, 2, 3 and 4. Pass 4 is the final poster.

## How it works

- Every shape is drawn at 3 times the final size. You can change this with `scale`.
- Colors are numbered inks from a fixed palette. There is no blending and no anti-aliasing.
- At the end, each 3 x 3 block becomes one pixel. The ink that covers most of the block wins. This is a vote, not an average.
- The vote gives sharp pixels. A thin line (width below 0.6) survives only in some blocks, so it looks broken. This is useful for hatching.
- On a tie, the ink listed first wins. Put the line ink first.
- `dither` fills a region with ordered Bayer 8 x 8 dithering. The density can be a number or a function of x and y.
- `dots` and `hatch` fill a region with a dot screen or with parallel lines.
- `text` uses a built-in 5 x 7 bitmap font. `text_ttf` uses a TTF font without anti-aliasing.

## Usage

```python
from pixcode import Canvas

inks = {"K": (0, 0, 0), "W": (255, 255, 255), "Y": (245, 200, 0)}
t = Canvas(400, 600, inks, bg="K", seed=7)
t.dither(None, "Y", lambda x, y: y / 600)          # gradient from the top to the bottom
t.poly([(0, 600), (200, 380), (400, 600)], fill="W", outline="K", w=1)
t.text(200, 580, "HELLO", "W", center=True)
t.save("poster.png")                               # also writes poster-x2.png
```

Coordinates are in final pixels. The y axis points down.

Two command line tools help to review an image:

```
python3 pixcode.py sheet a.png b.png c.png -o sheet.png
python3 pixcode.py zoom poster.png 100 100 200 200 4 -o zoom.png
```

## Run the examples

From the repository root:

```
python3 examples/demo/demo.py
python3 examples/last-stop/poster.py
```

The demo writes `examples/demo/demo.png`. The poster script writes `examples/last-stop/poster.png` and `poster-x2.png`.

## Requirements

Python 3, Pillow and NumPy.

## Method notes

- Put the dark subject on the largest light shape. The silhouette is then easy to read.
- Write the character in a local coordinate system. Then you can scale it with one change.
- Build limbs as the hull of two discs. Use the same drawing function for the mask and for the ink. This gives automatic rim light.
- A dark detail on a dark background is lost. Put it in front of a light source.
- Judge the image at its real size after each pass. Composition errors show up there. Zoom only shows drawing errors.

## Fonts

`fonts/rubik-900.ttf` is the Rubik font under the SIL Open Font License. The license is in `fonts/OFL-rubik.txt`.
