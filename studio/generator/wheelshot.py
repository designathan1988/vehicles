import paths
import sys, shot, look, wheels, numpy as np
shot.reset(33, (900, 560)); shot.sky(paths.SOURCES + 'hdri/studio_small_09.hdr', 1.2)
M = dict(tyre=((.018,.018,.018),.85,0,0), rim=((.62,.62,.64),.22,1,.5), gloss_black=((.012,.012,.013),.12,0,1), chrome=((.8,.8,.8),.08,1,0), metal=((.35,.35,.36),.38,1,0), rubber=((.015,.015,.015),.7,0,0), brake=((.42,.41,.40),.28,1,0), brake_paint=((.35,.02,.02),.35,0,.6))
for k, (style, z) in enumerate((("twin", .4), ("blade", -.4))):
    w, fixed = wheels.wheel((.3184, .205, .2159), style); n = 0
    for part in (w, fixed):
        for m, q in part.items():
            shot.add(m, q[0] + [0, .3184, z], q[2], shot.principled(m, *M[m]), q[1]); n += len(q[2])
    print(style, {m: len(q[2]) for m, q in list(w.items()) + list(fixed.items())}, n)
shot.add("f", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(3, 2, 1, 0)], shot.principled("f", (0.2, 0.2, 0.2), 0.7))
shot.render(paths.SHOTS + "wheel.png", ((1.5, .62, .55), (0, .31, 0), 45, None))
