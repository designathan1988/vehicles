"""Flat wireframe of one panel, to find holes. python wire.py field out.png z0 z1 y0 y1"""
import importlib, sys
import numpy as np
from PIL import Image, ImageDraw
import exterior
from panel import panel
from skin import *

def draw(p, t, out, a, box, size=1400):
    u0, u1, v0, v1 = box; k = size / (u1 - u0); im = Image.new("RGB", (size, int((v1 - v0) * k)), "white"); d = ImageDraw.Draw(im)
    q = np.stack([(p[:, a[0]] - u0) * k, (v1 - p[:, a[1]]) * k], 1)
    for tri in t: d.polygon([tuple(q[i]) for i in tri], fill=(190, 215, 240), outline=(40, 40, 60))
    im.save(out)

if __name__ == "__main__":
    b = exterior.Body(importlib.import_module("bodies.caure_lume")); L, i, o = b.L, b.inside, b.outside
    f = eval(sys.argv[1]); p, n, t = panel(b.base, f, b.near(f), r=.0012, hem=0)
    draw(p, t, sys.argv[2], (2, 1), [float(x) for x in sys.argv[3:7]])
