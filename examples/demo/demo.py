import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from pixcode import Canvas

t0 = time.time()
t = Canvas(400, 600, {"K": (10, 10, 18), "W": (250, 246, 232), "Y": (250, 196, 20), "R": (214, 40, 40), "B": (30, 60, 160)},
           bg="B", seed=3)
t.dither(None, "K", lambda x, y: 1 - y / 420)
t.ell(300, 120, 30, fill="W", outline="K", w=1)
t.dots([(0, 300), (400, 260), (400, 600), (0, 600)], "Y", step=3)
t.poly([(40, 600), (120, 330), (200, 600)], fill="K", outline="W", w=0.8)
t.hatch([(220, 600), (300, 360), (380, 600)], "R", angle=30, step=3, w=0.4)
t.line(t.bezier((0, 450), (200, 380), (400, 470)), "W", 1.2)
t.arc(200, 500, 60, 180, 360, "Y", 2)
t.rect(20, 20, 140, 60, fill="W", outline="K", w=1)
t.text(80, 34, "LAST STOP 23:58", "K", center=True)
t.text_ttf(200, 540, "LAST STOP", "W", size=40, center=True)
t.stipple_around("W", "K", radius=2, threshold=0.2)
t.save(os.path.join(HERE, "demo.png"))
print("ok", round(time.time() - t0, 2), "s")
