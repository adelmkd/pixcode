"""LAST STOP poster, 400 x 600, drawn in code with the pixcode kit (no image model).

Idea: the big station clock shows 23:57 and everything is frozen. The hero hangs in mid-jump in front of
the dial, a kunai floats in front of him, and the rain stays in the air as round pearls.
Back to front: sky, city, station hall, clock, canopy and doors, wet forecourt, drops, hero, title.
"""
import math
import os
import sys

import numpy as np
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, ROOT)
from pixcode import Canvas  # noqa: E402

W, H = 400, 600
RUBIK = os.path.join(ROOT, "fonts", "rubik-900.ttf")
ENCRES = {
    "K": (9, 11, 26),       # ink: blue black
    "N": (25, 36, 76),      # night
    "B": (54, 88, 142),     # wet steel
    "L": (134, 176, 208),   # lit rain
    "P": (245, 235, 207),   # cream: dial, title
    "A": (243, 166, 50),    # sodium: doors, LED, windows
    "R": (226, 60, 46),     # accent: scarf, second hand
}
t = Canvas(W, H, ENCRES, bg="K", seed=2357)
rng = t.rng

C = (238, 190)      # dial center
R = 142             # dial radius
RA = R + 30         # radius of the hall arch
SOL = 461           # start of the forecourt
HOR = 425           # horizon line (low camera)
PF = (238, HOR)     # vanishing point


def pol(a, r, c=C):
    """Point on the dial: a in degrees, 0 = noon, clockwise."""
    a = math.radians(a)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a))


def cap(p0, p1, w0, w1, n=7):
    """Polygon of a limb: the hull of two discs (diameters w0, w1)."""
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pts = []
    for k in range(n + 1):
        b = a + math.pi / 2 + math.pi * k / n
        pts.append((p0[0] + w0 / 2 * math.cos(b), p0[1] + w0 / 2 * math.sin(b)))
    for k in range(n + 1):
        b = a - math.pi / 2 + math.pi * k / n
        pts.append((p1[0] + w1 / 2 * math.cos(b), p1[1] + w1 / 2 * math.sin(b)))
    return pts


def dpoly(d, s, pts, f):
    d.polygon([(x * s, y * s) for x, y in pts], fill=f)


def dell(d, s, cx, cy, rx, ry, f):
    d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=f)


def silhouette(dessin, encre="K", rim="L"):
    """Draw a solid shape, then add a light rim on its top edges where the background is not cream."""
    avant = t.vote()
    m = t.region(lambda d, s: dessin(d, s, 255))
    dessin(t.d, t.s, t.idx[encre])
    if rim:
        haut = m & ~np.roll(m, 1, axis=0)
        fond_haut = np.roll(avant, 1, axis=0)
        ok = (fond_haut != t.idx["P"]) & (fond_haut != t.idx["A"]) & (fond_haut != t.idx["L"])
        t.blocks(haut & ok, rim)
    return m


def grossir(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


# ============================================================ 1. SKY
t.dither(None, "N", lambda x, y: np.clip((y - 150) / 480, 0, 0.6))

# ============================================================ 2. CITY (left strip)
# far tower: its only lit windows spell RUN from top to bottom
from pixcode import FONT_5X7  # noqa: E402

t.rect(5, 118, 34, 440, fill="N")
t.rect(9, 111, 30, 118, fill="N")
t.line([(5, 118), (5, 440)], "K", 1)
t.line([(33.5, 118), (33.5, 440)], "B", 1)
t.line([(9, 111), (30, 111)], "B", 1)
t.line([(19.5, 111), (19.5, 86)], "B", 1)
t.px(19, 85, "R")
allume = {}
for li, ch in enumerate("RUN"):
    for r_, row in enumerate(FONT_5X7[ch]):
        for c_, on in enumerate(row):
            if on:
                allume[(6 + li * 9 + r_, c_)] = True
for r_ in range(62):
    for c_ in range(5):
        x, y = 8 + c_ * 5, 123 + r_ * 5
        if y + 3 > 436:
            continue
        enc = "K"
        if (r_, c_) in allume:
            enc = "A"
        elif r_ > 36 and rng.random() < 0.07:
            enc = "B"
        t.rect(x, y, x + 3, y + 3, fill=enc)

# nearer building, windows in a loop
t.rect(36, 236, 66, 440, fill="K")
t.line([(36, 236), (66, 236)], "B", 1)
t.rect(41, 228, 50, 236, fill="K")
t.line([(41, 228), (50, 228)], "B", 1)
for r_ in range(19):
    for c_ in range(4):
        x, y = 39 + c_ * 7, 243 + r_ * 9
        u = rng.random()
        enc = "A" if u < 0.2 else ("L" if u < 0.26 else "N")
        t.rect(x, y, x + 4, y + 6, fill=enc)
        if enc != "N" and rng.random() < 0.5:      # blind half down
            t.rect(x, y, x + 4, y + rng.choice([2, 3]), fill="N")
        if enc == "A" and rng.random() < 0.3:       # someone at the window
            t.rect(x + 1, y + 3, x + 3, y + 6, fill="K")
            t.px(x + 1, y + 2, "K")
# vertical bar sign (the alley from the opening)
t.rect(26, 298, 35, 329, fill="K", outline="R", w=1)
for i, ch in enumerate("BAR"):
    t.text(28, 301 + i * 9, ch, "R")

# night market: a stall with a striped tarp, string lights, red gas bottles
for i in range(11):
    x = i * 5
    t.poly([(x, 404), (x + 5, 404), (x + 5, 413), (x, 413)], fill="P" if i % 2 == 0 else "R")
    t.ell(x + 2.5, 413, 2.5, fill="P" if i % 2 == 0 else "R")
t.line([(0, 403.5), (55, 403.5)], "K", 1)
t.rect(0, 416, 53, 432, fill="A")
t.dither([(0, 416), (53, 416), (53, 432), (0, 432)], "P", 0.3)
for x in range(3, 52, 6):                           # jars and fruit on the stall
    t.rect(x, 426, x + 3, 430, fill=rng.choice(["K", "R", "N", "K"]))
    t.px(x + 1, 425, "K")
t.line([(0, 421.5), (53, 421.5)], "K", 1)
t.rect(0, 432, 55, 441, fill="N")
t.line([(53.5, 413), (53.5, 441)], "B", 1)
for x in (57, 62):                                  # gas bottles
    t.rect(x, 431, x + 4, 441, fill="R")
    t.px(x + 1, 430, "K"); t.px(x + 2, 430, "K"); t.px(x + 1, 429, "B")
    t.px(x, 434, "P")
gu = t.bezier((0, 384), (33, 399), (66, 380))
t.line(gu, "B", 1)
for k, (x, y) in enumerate(gu[1::2]):
    t.px(x, y + 1, ["A", "P", "R", "A", "P"][k % 5])

# ============================================================ 3. STATION HALL
arche = [(66, SOL - 9), (66, C[1])] + [pol(a, RA) for a in np.linspace(-90, 90, 70)] + [(W + 12, SOL - 9)]
zone_pav = t.region(arche)
t.poly(arche, fill="N")
# stonework: courses and staggered joints
yy, xx = np.mgrid[0:H, 0:W]
pierre = (yy % 9 == 3) | (((xx + (yy // 9 % 2) * 9) % 18 == 4) & (yy % 9 != 3))
t.blocks(pierre & zone_pav, "K")
# dial light spilling onto the stone
dist = np.hypot(xx + 0.5 - C[0], yy + 0.5 - C[1])
t.dither(arche, "B", lambda x, y: np.clip(1 - (np.hypot(x - C[0], y - C[1]) - R - 14) / 16, 0, 1) * 0.5)
# arch molding
moul = [(66, SOL - 9), (66, C[1])] + [pol(a, RA) for a in np.linspace(-90, 90, 70)]
t.line(moul, "B", 2)
t.line([(67.5, C[1])] + [pol(a, RA - 2) for a in np.linspace(-90, -8, 40)], "L", 1)
# keystone
t.poly([pol(-3.2, RA + 4), pol(3.2, RA + 4), pol(2.4, RA - 12), pol(-2.4, RA - 12)], fill="B", outline="K", w=1)
# enamel station sign
t.rect(74, 322, 132, 336, fill="B", outline="K", w=1)
t.rect(76, 324, 130, 334, outline="P", w=1)
t.text(80, 326, "DOWNTOWN", "P")
t.px(75, 323, "L"); t.px(130, 323, "L")

# ============================================================ 4. CLOCK
t.ell(*C, R + 15, fill="K")
t.ell(*C, R + 13, fill="B")
t.arc(*C, R + 11, 170, 285, "L", 2)
t.arc(*C, R + 6, 350, 100, "N", 3)
t.ell(*C, R + 4, fill="K")
t.ell(*C, R, fill="P")
for k in range(40):                                  # bolts of the ring
    x, y = pol(k * 9 + 4.5, R + 8.5)
    t.px(x, y, "K"); t.px(x - 1, y - 1, "L")
# shadow of the ring on the dial, top left
def _ombre(x, y):
    dx, dy = x - C[0], y - C[1]
    d = np.hypot(dx, dy) + 1e-6
    return np.clip((d - (R - 20)) / 20, 0, 1) * np.clip((-dx - dy) / (1.2 * d), 0, 1) * 0.75
t.dither((lambda d, s: d.ellipse([(C[0] - R) * s, (C[1] - R) * s, (C[0] + R) * s, (C[1] + R) * s], fill=255)), "L", _ombre)
# ticks: 60 minutes, 12 hours
t.arc(*C, R - 5, 0, 360, "K", 1)
for m in range(60):
    if m % 5:
        t.line([pol(m * 6, R - 13), pol(m * 6, R - 6)], "K", 1)
    elif m == 25:
        pass                                             # 5 o'clock index: hidden by the leg, it stood out like an object
    elif m % 15:
        a = m * 6
        t.poly([pol(a - 1.3, R - 6), pol(a + 1.3, R - 6), pol(a + 1.6, R - 24), pol(a - 1.6, R - 24)], fill="K")
    else:
        a = m * 6
        t.poly([pol(a - 1.6, R - 6), pol(a + 1.6, R - 6), pol(a + 1.8, R - 18), pol(a - 1.8, R - 18)], fill="K")
for h_, a in ((12, 0), (3, 90), (9, 270)):
    x, y = pol(a, R - 38)
    t.text(round(x), round(y) - 7, str(h_), "K", size=2, center=True)
t.arc(*C, R * 0.44, 0, 360, "L", 1)
# kunai stuck in the clock ring, exactly at minute 58 (hidden detail)
ka = 58 * 6
p_t, p_b, p_r = pol(ka, R + 3), pol(ka - 0.6, R + 11), pol(ka - 1.4, R + 19)
t.line([p_b, p_r], "K", 3)
t.line([p_b, p_r], "L", 1)
t.poly([p_t, pol(ka - 1.5, R + 8), p_b, pol(ka + 0.9, R + 9)], fill="P", outline="K", w=1)
p_a = pol(ka - 1.7, R + 22)
t.ell(*p_a, 3.2, fill="K"); t.ell(*p_a, 1.6, fill="P")
t.line(t.bezier((p_a[0] - 2, p_a[1] + 2), (p_a[0] - 7, p_a[1] + 5), (p_a[0] - 4, p_a[1] + 12)), "R", 1.5)


def aiguille(a, l_av, l_ar, w_base, w_pointe, encre="K"):
    t.poly([pol(a - 90, w_base / 2), pol(a, l_av * 0.7) if False else pol(a - math.degrees(math.atan2(w_pointe / 2, l_av)), l_av),
            pol(a + math.degrees(math.atan2(w_pointe / 2, l_av)), l_av), pol(a + 90, w_base / 2),
            pol(a + 180 - 12, l_ar), pol(a + 180 + 12, l_ar)], fill=encre)


A_H = (11 + 57 / 60) / 12 * 360      # 23:57
A_M = 57 * 6
A_S = 12 * 6                          # 23:57:12, frozen second hand
aiguille(A_H, R * 0.50, 15, 12, 5)
t.line([pol(A_H, 18), pol(A_H, R * 0.40)], "P", 1.4)          # daylight in the hour hand
aiguille(A_M, R * 0.74, 17, 8, 3)
t.line([pol(A_S + 180, 30), pol(A_S, R * 0.86)], "R", 1.5)
t.ell(*pol(A_S + 180, 24), 4, outline="R", w=1.6)
t.ell(*C, 7, fill="K")
t.ell(*C, 3, fill="R")
t.px(C[0] - 1, C[1] - 1, "P")

# ============================================================ 5. CANOPY, LED BAND, DOORS
# shadow under the canopy
t.dither([(96, 374), (W, 374), (W, 392), (96, 392)], "K", lambda x, y: np.clip(1 - (y - 374) / 18, 0, 1) * 0.8)
for x in (104, 196, 288, 380):                      # tie rods
    t.line([(x, 374), (x + 9, 340)], "K", 1)
    t.line([(x + 1, 374), (x + 10, 340)], "B", 1)
t.rect(96, 354, W, 374, fill="K")
t.line([(96, 354.5), (W, 354.5)], "L", 1)
t.line([(96, 373.5), (W, 373.5)], "B", 1)
t.dots([(100, 358), (W - 2, 358), (W - 2, 371), (100, 371)], "N", step=2)
t.rect(194, 358, 306, 371, fill="K")
t.text(250, 361, "LAST TRAIN 23:58", "A", center=True)
for x in (188, 310):                                 # arrows of the band
    for k in range(3):
        t.px(x + (k if x < 200 else -k), 362 + k, "A"); t.px(x + (k if x < 200 else -k), 366 - k, "A")
t.text(104, 361, "PLATFORM 1", "B")
t.text(330, 361, "00:01", "R")

PORTES = [(118, 174), (210, 266), (302, 358)]
for i, (x0, x1) in enumerate(PORTES):
    cx = (x0 + x1) / 2
    def _porte(d, s, e=0, x0=x0, x1=x1, cx=cx):
        d.rectangle([(x0 - e) * s, 404 * s, (x1 + e) * s, (SOL - 9) * s], fill=255)
        d.ellipse([(x0 - e) * s, (393 - e) * s, (x1 + e) * s, 415 * s], fill=255)
    cadre = t.region(lambda d, s: _porte(d, s, 3))
    dedans = t.region(_porte)
    t.blocks(cadre, "K")
    t.blocks(grossir(cadre, 1) & ~cadre & zone_pav, "B")
    t.blocks(dedans, "A")
    t.dither(_porte, "P", lambda x, y, cx=cx: np.clip(1 - np.hypot((x - cx) / 22, (y - 418) / 16), 0, 1) * 0.9)
    # tiled hall floor, in perspective
    sol_hall = dedans & (yy >= 432)
    for k in range(-7, 8):
        xb = PF[0] + k * 52
        zz = t.region(lambda d, s, xb=xb: d.line([(PF[0] * s, PF[1] * s), ((PF[0] + (xb - PF[0]) * 3) * s, (PF[1] + 81) * s)],
                                                fill=255, width=3))
        t.blocks(zz & sol_hall, "P")
    for y in (436, 442):
        t.blocks(dedans & (yy == y), "P")
    t.blocks(dedans & (yy == 431), "K")

# hall, right door: turnstiles
for k in range(5):
    x = 308 + k * 11
    t.rect(x, 419, x + 4, 432, fill="K")
    t.px(x + 1, 420, "R" if k == 2 else "L")
    t.line([(x + 4, 424.5), (x + 9, 424.5)], "K", 1)
# hall, middle door: hanging sign, arrow toward the platforms
t.rect(226, 404, 250, 413, fill="K")
t.line([(229, 400), (229, 404)], "K", 1); t.line([(246.5, 400), (246.5, 404)], "K", 1)
for k in range(3):
    t.px(238 - k, 409 - k, "A"); t.px(238 + k, 409 - k, "A")
t.rect(238, 405, 239, 410, fill="A")
t.line([(229, 406.5), (233, 406.5)], "L", 1); t.line([(229, 409.5), (233, 409.5)], "L", 1)
t.line([(243, 406.5), (247, 406.5)], "L", 1); t.line([(243, 409.5), (247, 409.5)], "L", 1)
# hall, left door: the big guy, backlit, far away
def costaud(d, s, f):
    x, b = 146, 451
    dpoly(d, s, [(x - 6, b), (x - 7, b - 13), (x - 2, b - 13), (x - 1, b)], f)
    dpoly(d, s, [(x + 1, b), (x + 2, b - 13), (x + 7, b - 13), (x + 6, b)], f)
    dpoly(d, s, [(x - 8, b - 12), (x - 11, b - 27), (x + 11, b - 27), (x + 8, b - 12)], f)
    dpoly(d, s, cap((x - 11, b - 25), (x - 13, b - 11), 6, 5), f)
    dpoly(d, s, cap((x + 11, b - 25), (x + 13, b - 11), 6, 5), f)
    dell(d, s, x, b - 31, 4, 4.5, f)
silhouette(costaud, rim=None)
# wall lamps between the doors
for x in (192, 284, 100, 376):
    t.rect(x - 1, 405, x + 2, 411, fill="A")
    t.px(x, 406, "P"); t.px(x, 407, "P")
    t.line([(x - 2, 404.5), (x + 3, 404.5)], "K", 1)
    t.dither((lambda d, s, x=x: d.ellipse([(x - 9) * s, 399 * s, (x + 10) * s, 421 * s], fill=255)), "A",
            lambda xx_, yy_, x=x: np.clip(1 - np.hypot(xx_ - x - 0.5, (yy_ - 409) * 0.9) / 10, 0, 1) * 0.45)
    t.rect(x - 1, 405, x + 2, 411, fill="A"); t.px(x, 406, "P"); t.px(x, 407, "P")

# steps
t.rect(66, SOL - 9, W, SOL - 4, fill="B")
t.line([(66, SOL - 8.5), (W, SOL - 8.5)], "L", 1)
t.rect(60, SOL - 4, W, SOL + 1, fill="N")
t.line([(60, SOL - 3.5), (W, SOL - 3.5)], "B", 1)
t.line([(60, SOL + 0.5), (W, SOL + 0.5)], "K", 1)
for x0, x1 in PORTES:
    t.line([(x0, SOL - 8.5), (x1, SOL - 8.5)], "P", 1)
    t.line([(x0 - 2, SOL - 3.5), (x1 + 2, SOL - 3.5)], "A", 1)
    t.dither([(x0, SOL - 8), (x1, SOL - 8), (x1, SOL - 4), (x0, SOL - 4)], "A", 0.5)

# ============================================================ 6. WET FORECOURT
t.rect(0, SOL + 1, W, H, fill="N")
t.rect(0, 441, 60, SOL + 1, fill="N")
t.line([(0, 441.5), (60, 441.5)], "B", 1)
# paving in perspective
for k in range(-22, 23):
    xb = PF[0] + k * 46
    t.line([(PF[0] + (xb - PF[0]) * (SOL + 1 - HOR) / 175, SOL + 1), (xb, H)], "K", 1)
y = SOL + 6.0
pas = 7.0
while y < H:
    t.line([(0, y), (W, y)], "K", 1)
    y += pas
    pas *= 1.33
# door reflections: a column of amber ripples under each door, narrower with distance
for x0, x1 in PORTES:
    cx, demi = (x0 + x1) / 2, (x1 - x0) / 2
    y = SOL + 2
    while y < SOL + 52:
        u = (y - SOL) / 52
        l_ = demi * (1 - 0.72 * u) * rng.uniform(0.55, 1.0)
        dx = rng.uniform(-3, 3)
        t.rect(cx + dx - l_, y, cx + dx + l_, y + 1, fill="A")
        if u < 0.45 and rng.random() < 0.6:
            t.rect(cx + dx - l_ * 0.35, y, cx + dx + l_ * 0.35, y + 1, fill="P")
        y += 2 if u < 0.3 else (3 if u < 0.7 else 4)
# a few cold glints, near the steps only
for k in range(46):
    u = rng.random() ** 1.4
    y = int(SOL + 3 + u * 36)
    x = rng.uniform(0, W)
    l_ = rng.randint(2, 5) + u * 4
    t.rect(x, y, x + l_, y + 1, fill="L" if rng.random() < 0.5 else "B")
# the foreground falls back to black (room for the title)
t.dither([(0, 484), (W, 484), (W, H), (0, H)], "K", lambda x, y: np.clip((y - 484) / 56, 0, 1) ** 0.8)

# low fountain: the jets hang in the air, pearl by pearl
FX, FY = 192, 487
t.ell(FX, FY + 7, (47, 7.5), fill="K")
t.rect(FX - 47, FY, FX + 47, FY + 7, fill="K")
t.ell(FX, FY + 6, (45, 6.5), fill="B")
t.rect(FX - 45, FY + 1, FX + 45, FY + 6, fill="B")
t.dither([(FX - 45, FY + 1), (FX + 45, FY + 1), (FX + 45, FY + 13), (FX - 45, FY + 13)], "N",
        lambda x, y: np.clip(0.25 + abs(x - FX + 14) / 40, 0, 1))
t.ell(FX, FY, (47, 7.5), fill="K")
t.ell(FX, FY, (45.5, 6.3), fill="L")
t.ell(FX, FY + 0.6, (41.5, 4.6), fill="K")
t.ell(FX, FY + 0.8, (40.5, 3.9), fill="N")
for k in range(15):                                  # ripples on the basin
    a = rng.uniform(0, 2 * math.pi); r_ = rng.uniform(0.2, 0.9)
    x, y = FX + math.cos(a) * 36 * r_, FY + 0.8 + math.sin(a) * 3 * r_
    t.rect(x, y, x + rng.randint(2, 5), y + 1, fill="L" if rng.random() < 0.5 else "B")
t.rect(FX - 3, FY - 4, FX + 3, FY + 1, fill="K")
t.line([(FX - 3, FY - 3.5), (FX + 3, FY - 3.5)], "L", 1)
perles_fontaine = []
for dx, h_, n in ((-36, 14, 13), (-19, 21, 13), (0, 25, 9), (19, 21, 13), (36, 14, 13)):
    for k in range(n):
        u = (k + 0.5) / n
        if dx == 0:
            x, y = FX, FY - 5 - h_ * u
        else:
            x, y = FX + dx * u, FY - 5 - 4 * h_ * u * (1 - u)
        perles_fontaine.append((x, y, u))

# planter on the right
JX0, JX1, JY = 318, 396, 478
_r2 = __import__("random").Random(11)
touffes = [(JX0 + 6 + k * 5.2 + _r2.uniform(-1.5, 1.5), JY - 5 - _r2.uniform(0, 6), _r2.uniform(5, 7.5), _r2.uniform(4.5, 6))
           for k in range(14)]
def _buis(d, s, f):
    for x, y, rx, ry in touffes:
        dell(d, s, x, y, rx, ry, f)
m_buis = silhouette(_buis, encre="K", rim=None)
for x, y, rx, ry in touffes:                         # volume: each tuft lit from the top left
    t.ell(x - 1.2, y - 1.4, (rx - 1.8, ry - 1.8), fill="N")
t.dither(_buis_z := (lambda d, s: [dell(d, s, x - 1.5, y - 2, rx - 3, ry - 3, 255) for x, y, rx, ry in touffes]), "B", 0.4)
for k in range(30):                                  # light leaves and berries
    x, y = _r2.uniform(JX0 + 2, JX1 - 4), JY - _r2.uniform(3, 15)
    if m_buis[int(y), int(x)]:
        t.px(x, y, "L" if _r2.random() < 0.75 else "R")
t.rect(JX0, JY - 1, JX1 + 4, JY + 12, fill="K")
t.rect(JX0 + 1, JY, JX1 + 4, JY + 11, fill="B")
t.dither([(JX0 + 1, JY + 2), (JX1 + 4, JY + 2), (JX1 + 4, JY + 11), (JX0 + 1, JY + 11)], "N",
        lambda x, y: np.clip((y - JY) / 12, 0, 1))
t.line([(JX0 + 1, JY + 0.5), (JX1 + 4, JY + 0.5)], "L", 1)
for x in range(JX0 + 7, JX1 + 4, 9):
    t.line([(x + 0.5, JY + 2), (x + 0.5, JY + 11)], "K", 1)

# street lamp left of the hall
LX = 84
t.rect(LX - 1, 386, LX + 2, SOL - 3, fill="K")
t.line([(LX - 0.5, 388), (LX - 0.5, SOL - 4)], "B", 1)
t.rect(LX - 3, SOL - 8, LX + 4, SOL - 3, fill="K")
t.dither((lambda d, s: d.ellipse([(LX - 13) * s, 366 * s, (LX + 14) * s, 394 * s], fill=255)), "A",
        lambda x, y: np.clip(1 - np.hypot(x - LX - 0.5, y - 380) / 13, 0, 1) * 0.5)
t.ell(LX + 0.5, 380, 4.5, fill="A", outline="K", w=1)
t.rect(LX - 1, 378, LX + 2, 381, fill="P")
t.poly([(LX - 4, 375), (LX + 5, 375), (LX + 0.5, 371)], fill="K")
t.rect(LX - 2, 384, LX + 3, 387, fill="K")

# car caught mid-run: it enters from the left, headlights on, frozen spray behind the wheel
zone_phare = [(50, 450), (122, 437), (122, 474), (50, 458)]
t.dither(zone_phare, "A", lambda x, y: np.clip(1 - (x - 50) / 74, 0, 1) * 0.44)
t.poly([(-10, 448), (30, 447), (44, 450), (50, 454), (50, 461), (-10, 461)], fill="B", outline="K", w=1)
t.poly([(-10, 436), (12, 436), (27, 447), (-10, 448)], fill="B", outline="K", w=1)
t.poly([(-10, 439), (10, 439), (20, 446), (-10, 446)], fill="K")
t.line([(2, 445), (8, 440)], "L", 1); t.line([(-2, 445), (3, 441)], "B", 1)
t.line([(-10, 448.5), (29, 447.5), (43, 450.5)], "L", 1)
t.line([(13, 448), (13, 460)], "K", 1)
t.rect(47, 453, 50, 457, fill="P")
t.px(46, 454, "A"); t.px(46, 455, "A")
t.rect(-10, 459, 51, 462, fill="K")
t.ell(33, 461, 6.5, fill="K")
t.ell(33, 461, 3, fill="B"); t.px(32, 460, "L")
t.ell(-3, 461, 6.5, fill="K")
for k in range(12):                                  # suspended water spray
    u = k / 11
    x = 26 - u * 22 + rng.uniform(-1, 1)
    y = 466 - 13 * math.sin(u * math.pi * 0.85) + rng.uniform(-1, 1)
    t.px(x, y, "L" if k % 3 else "P")
    if k % 4 == 1:
        t.px(x + 1, y, "L")
for k in range(5):
    t.px(40 + k * 3 + rng.uniform(-1, 1), 467 - rng.uniform(0, 3), "L")

# two dogs frozen mid-stride, backlit in front of the middle door
def chien(d, s, f, x=0, y=0, k=1.0):
    dell(d, s, x, y, 8 * k, 3.2 * k, f)                                                    # body
    dpoly(d, s, cap((x + 6 * k, y - 1 * k), (x + 11.5 * k, y - 4 * k), 4.6 * k, 3.6 * k), f)  # neck
    dpoly(d, s, [(x + 10 * k, y - 7 * k), (x + 17.5 * k, y - 4.2 * k), (x + 16.5 * k, y - 2.6 * k), (x + 10.5 * k, y - 1.8 * k)], f)
    dpoly(d, s, [(x + 9.5 * k, y - 6 * k), (x + 7.5 * k, y - 10.5 * k), (x + 12 * k, y - 6.8 * k)], f)   # ear
    dpoly(d, s, cap((x + 5.5 * k, y + 1 * k), (x + 13.5 * k, y + 3.2 * k), 2.8 * k, 1.8 * k), f)        # front legs
    dpoly(d, s, cap((x + 4.5 * k, y + 1.5 * k), (x + 10.5 * k, y + 6 * k), 2.8 * k, 1.8 * k), f)
    dpoly(d, s, cap((x - 5.5 * k, y + 0.5 * k), (x - 13.5 * k, y + 3 * k), 3.2 * k, 1.8 * k), f)        # back legs
    dpoly(d, s, cap((x - 5 * k, y + 1.5 * k), (x - 11 * k, y + 6 * k), 3.2 * k, 1.8 * k), f)
    dpoly(d, s, cap((x - 7.5 * k, y - 1.5 * k), (x - 14 * k, y - 6 * k), 2 * k, 1 * k), f)              # tail
silhouette(lambda d, s, f: chien(d, s, f, 250, 443, 1.12))
silhouette(lambda d, s, f: chien(d, s, f, 206, 444, 1.05))

# ============================================================ 7. HERO (posed by hand)
HX, HY, HS, HROT = 186, 288, 1.42, math.radians(4)


def h(x, y):
    dx, dy = (x - 190) * HS, (y - 290) * HS
    return (HX + dx * math.cos(HROT) - dy * math.sin(HROT), HY + dx * math.sin(HROT) + dy * math.cos(HROT))


MEMBRES = [
    # torso
    ((221, 262), (192, 288), 25, 19),
    ((230, 251), (225, 258), 10, 11),
    # front arm (just released the kunai)
    ((225, 260), (252, 264), 10, 8.5), ((252, 264), (276, 271), 8.5, 6.5),
    # back arm, short blade in reverse grip
    ((215, 259), (190, 256), 10, 8.5), ((190, 256), (167, 265), 8.5, 6.5),
    # front leg thrown forward
    ((197, 290), (236, 284), 16, 12), ((236, 284), (267, 301), 12, 7.5), ((266, 302), (284, 298), 8, 4.5),
    # back leg stretched behind
    ((187, 292), (157, 309), 16, 12), ((157, 309), (129, 295), 12, 7.5), ((130, 296), (114, 290), 8, 4.5),
]
LAME = [(163, 262.5), (146, 267), (125, 280.5), (146, 274.5), (163, 270.5)]


def heros(d, s, f):
    for a, b, w0, w1 in MEMBRES:
        dpoly(d, s, cap(h(*a), h(*b), w0 * HS, w1 * HS), f)
    # head: profile turned toward the kunai, hair laid back by speed
    hx, hy = h(243, 239)
    dell(d, s, hx, hy, 12.5 * HS, 12 * HS, f)
    dpoly(d, s, [h(236, 228), h(219, 226), h(229, 232), h(214, 235), h(228, 238), h(218, 244), h(234, 247)], f)
    dpoly(d, s, [h(253, 234), h(259.5, 242.5), h(254, 245), h(255, 250), h(246, 252)], f)   # nose, chin
    # open front hand
    dell(d, s, *h(278, 272), 4.2 * HS, 3.8 * HS, f)
    for q in ((286.5, 269.5), (287, 273.5), (284.5, 277.5)):
        dpoly(d, s, cap(h(279, 272), h(*q), 2.8, 2), f)
    dpoly(d, s, cap(h(277, 270), h(279.5, 264.5), 2.8, 2), f)
    # back fist, guard
    dell(d, s, *h(165, 266), 5 * HS, 4.6 * HS, f)
    dpoly(d, s, cap(h(161.5, 259.5), h(165, 273.5), 3, 3), f)
    # jacket flap in the wind
    dpoly(d, s, [h(204, 274), h(183, 279), h(169, 288), h(180, 289), h(172, 297), h(192, 296)], f)
    # kunai rings in the thigh holster
    for kx in (209, 216, 223):
        dpoly(d, s, cap(h(kx + 1.5, 284), h(kx, 276.5), 2.6, 2.6), f)
        dell(d, s, *h(kx - 0.4, 275), 2.6, 2.6, f)


def ruban(p0, p1, p2, p3, l0, n=34):
    """Scarf tail: a ribbon around a curve that narrows to a point."""
    axe = t.bezier(h(*p0), h(*p1), h(*p2), h(*p3), n=n)
    haut, bas = [], []
    for k, (x, y) in enumerate(axe):
        a, b = axe[max(0, k - 1)], axe[min(n, k + 1)]
        ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
        u = k / n
        w = l0 * HS / 2 * (1 - u ** 2.2) * (0.8 + 0.2 * math.sin(u * 9))
        haut.append((x + math.cos(ang) * w, y + math.sin(ang) * w))
        bas.append((x - math.cos(ang) * w, y - math.sin(ang) * w))
    t.poly(haut + bas[::-1], fill="R")
    return axe


ax1 = ruban((228, 251), (203, 231), (176, 249), (137, 232), 7.5)
ax2 = ruban((228, 253), (206, 248), (172, 229), (121, 250), 6.5)
t.line(ax2[6:20], "K", 1)                              # fold between the two flaps
m_heros = silhouette(heros)
# short blade: light steel outlined with ink
t.poly([h(*p) for p in LAME], fill="L", outline="K", w=1)
t.line([h(160, 268.5), h(132, 277.5)], "K", 1)
t.ell(*h(229, 253), 5.5 * HS, fill="R")                # scarf knot
t.line([h(226, 249), h(232, 257)], "K", 1)
# details inside the silhouette (loops): arm and shin bands, belt, seams
def bandes(a, b, w0, w1, n, u0=0.2, u1=0.9, encre="B"):
    a, b = h(*a), h(*b)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    for k in range(n):
        u = u0 + (u1 - u0) * k / max(1, n - 1)
        x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        w = (w0 + (w1 - w0) * u) * HS / 2 - 1.6
        t.line([(x - math.cos(ang) * w, y - math.sin(ang) * w), (x + math.cos(ang) * w, y + math.sin(ang) * w)], encre, 1)
bandes((252, 264), (276, 271), 8.5, 6.5, 5, 0.2, 0.85)
bandes((190, 256), (167, 265), 8.5, 6.5, 5, 0.2, 0.85)
bandes((236, 284), (267, 301), 12, 7.5, 6, 0.4, 0.95)
bandes((157, 309), (129, 295), 12, 7.5, 6, 0.4, 0.95)
t.line([h(184, 279), h(203, 297)], "B", 2)              # belt
bx, by = h(189, 281)
t.rect(bx, by, bx + 5, by + 5, fill="L"); t.rect(bx + 1, by + 1, bx + 4, by + 4, fill="K")
t.line([h(205, 281), h(230, 278.5)], "B", 1.4)          # holster strap
t.line([h(205, 281), h(203, 297)], "B", 1)
t.line([h(229, 281), h(232, 291)], "B", 1)
t.line([h(233, 232), h(239, 245), h(247, 250.5)], "B", 1)  # mask edge
t.line([h(247, 238.5), h(252.5, 239.5)], "P", 1.6)       # the eye
t.line([h(267, 305.5), h(285, 301)], "L", 1)             # soles
t.line([h(116, 294.5), h(130, 300)], "L", 1)

# the kunai, stopped in mid-air in front of the hand
KX, KY, KA, KS = 363, 279, math.radians(8), 1.4


def kpt(u, v=0.0):
    u, v = u * KS, v * KS
    return (KX + u * math.cos(KA) - v * math.sin(KA), KY + u * math.sin(KA) + v * math.cos(KA))


rub = t.bezier(kpt(-19), kpt(-23, -8), kpt(-26, 4), kpt(-31, -5))
t.line(rub, "K", 3.4)
t.line(rub, "R", 1.8)


def kunai_vol(d, s, f):
    dpoly(d, s, [kpt(21), kpt(6, -5.2), kpt(0, -1.7), kpt(-12, -1.7), kpt(-12, 1.7), kpt(0, 1.7), kpt(6, 5.2)], f)
    dell(d, s, *kpt(-16), 4.4 * KS, 4.4 * KS, f)


m_k = t.region(lambda d, s: kunai_vol(d, s, 255))        # ink outline all around: readable on cream and on night
t.blocks(grossir(m_k, 1), "K")
t.blocks(m_k, "L")                                       # light steel, like the hero's blade
t.blocks(m_k & t.region([kpt(21), kpt(6, -5.2), kpt(0, -0.2), kpt(20, 0.2)]), "P")
for u in (-3.5, -6.5, -9.5):
    t.line([kpt(u, -1.7), kpt(u, 1.7)], "K", 1)
t.ell(*kpt(-16), 2.1 * KS, fill="K")

# ============================================================ 8. FROZEN RAIN
fond = t.vote()
iP, iA, iL = t.idx["P"], t.idx["A"], t.idx["L"]
interdit = grossir(m_heros, 6)
interdit |= grossir(fond == t.idx["R"], 4)
for (x0, y0, x1, y1) in ((186, 355, 314, 374), (72, 320, 134, 338), (0, 500, W, H), (318, 258, 398, 300), (190, 428, 276, 456),
                         (C[0] - 10, C[1] - 10, C[0] + 10, C[1] + 10), (24, 296, 37, 331),
                         (224, 86, 252, 106), (124, 180, 144, 200), (330, 180, 350, 200), (196, 20, 222, 56)):
    interdit[y0:y1, x0:x1] = True
chaud = t.region(zone_phare) | t.region([(108, 386), (368, 386), (380, 478), (96, 478)]) | \
    t.region(lambda d, s: d.ellipse([(LX - 16) * s, 362 * s, (LX + 17) * s, 398 * s], fill=255))
SPR = {
    2: [".L", "LL"],
    3: [".L.", "LPL", "LLB", ".B."],
    5: ["..L..", "..L..", ".LLL.", "LPLLL", "LPLLB", "LLLLB", ".BBB."],
}
poses = []


def libre(x, y, ecart, marge=7):
    if not (2 <= x < W - marge and 2 <= y < H - marge - 2):
        return False
    if interdit[max(0, int(y) - marge + 5):int(y) + marge, max(0, int(x) - marge + 5):int(x) + marge].any():
        return False
    return all((x - a) ** 2 + (y - b) ** 2 > (ecart + e) ** 2 for a, b, e in poses)


def goutte(x, y, taille):
    x, y = int(x), int(y)
    clair = fond[y, x] in (iP, iL)
    tiede = bool(chaud[y, x]) and not clair
    if taille == 1:
        t.px(x, y, "L" if clair else ("A" if tiede else "B"))
        return
    table = {"L": "L", "P": "P", "B": "B"}
    if clair:
        table = {"L": "B", "P": "P", "B": "K"}
    elif tiede:
        table = {"L": "A", "P": "P", "B": "B"}
    for j, row in enumerate(SPR[taille]):
        for i, ch in enumerate(row):
            if ch != ".":
                t.px(x + i, y + j, table[ch])


def grosse(x, y, r, scene=False):
    """Close drop: a full tear, or a small lens where the world is upside down."""
    t.poly([(x - r * 0.66, y - r * 0.74), (x - r * 0.05, y - r * 1.95), (x + r * 0.66, y - r * 0.74)], fill="K")
    t.ell(x, y, r + 1, fill="K")
    t.poly([(x - r * 0.52, y - r * 0.7), (x - r * 0.05, y - r * 1.68), (x + r * 0.52, y - r * 0.7)], fill="B")
    t.ell(x, y, r, fill="B")
    t.ell(x, y + r * 0.12, r * 0.82, fill="L")
    t.ell(x, y - r * 0.18, r * 0.8, fill="B")
    if scene:                                         # the dial upside down, hands pointing down
        t.rect(x - r * 0.75, y - r * 0.22, x + r * 0.75, y - r * 0.02, fill="A")
        t.ell(x + r * 0.05, y + r * 0.36, r * 0.36, fill="P")
        t.line([(x + r * 0.05, y + r * 0.36), (x + r * 0.05, y + r * 0.62)], "K", 1)
        t.line([(x + r * 0.05, y + r * 0.36), (x + r * 0.16, y + r * 0.66)], "K", 1)
    t.ell(x - r * 0.36, y - r * 0.42, (max(0.7, r * 0.2), max(0.9, r * 0.3)), fill="P")
    if r >= 5:
        t.px(x + r * 0.45, y + r * 0.5, "P")


# three layers: water dust far away, tears in the middle, lenses in front
grosses = [(38, 62, 12, True), (387, 250, 8, False), (20, 352, 6.5, False), (300, 34, 6, False), (366, 448, 5.5, False),
           (172, 118, 5, False), (318, 236, 4.5, False), (385, 584, 9, False), (14, 497, 7, False)]
for gx, gy, gr, _ in grosses:
    poses.append((gx, gy, gr + 6))
for taille, nombre, ecart in (("G", 16, 34), (5, 44, 20), (3, 90, 10), (2, 90, 7), (1, 90, 4)):
    essais = faits = 0
    while faits < nombre and essais < nombre * 80:
        essais += 1
        x, y = rng.uniform(0, W), rng.uniform(0, 500)
        sur_cadran = dist[int(y), int(x)] < R
        if sur_cadran and rng.random() < {"G": 0.5, 5: 0.45, 3: 0.6, 2: 0.8, 1: 0.9}[taille]:
            continue
        if taille == "G":
            r_ = rng.uniform(3.2, 4.6)
            if libre(x, y, ecart, marge=12):
                poses.append((x, y, ecart * 0.5))
                grosses.append((x, y, r_, False))
                faits += 1
        elif libre(x, y, ecart):
            poses.append((x, y, ecart * 0.5))
            goutte(x, y, taille)
            faits += 1

# fountain pearls
for x, y, u in perles_fontaine:
    t.px(x, y, "P")
    if 0.25 < u < 0.75:
        t.px(x, y + 1, "L")

# frozen splash crowns on the ground
for (x, y) in ((104, 492), (286, 494), (30, 484), (128, 474)):
    t.arc(x, y, (5, 1.6), 0, 360, "L", 1)
    for dx, dy in ((-5, -3), (-2, -5), (2, -6), (5, -3), (0, -9)):
        t.px(x + dx, y + dy, "L" if dy > -6 else "P")

for g in grosses:
    grosse(*g)

# ============================================================ 9. TITLE AND CAPTION
size = 70
while ImageFont.truetype(RUBIK, size * 3).getbbox("LAST STOP")[2] / 3 > 366:
    size -= 1
TY = 512
t.text_ttf(202, TY + 2, "LAST STOP", "B", font=RUBIK, size=size, center=True)
t.text_ttf(200, TY, "LAST STOP", "P", font=RUBIK, size=size, center=True)
t.text(200, 578, "STAND STILL. THE RAIN WAITS.", "L", spacing=3, center=True)

t.save(os.path.join(HERE, "poster.png"))
print("ok, title size", size)
