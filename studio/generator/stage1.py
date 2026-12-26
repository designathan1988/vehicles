import sys, time, importlib, os
import numpy as np
import exterior, look, shot
def main(out, views, zebra):
    d = importlib.import_module("bodies.caure_lume"); t = time.time()
    b = exterior.Body(d); m = b.build(); print("triangles", m.triangles(), round(time.time() - t, 1), "s")
    names = []
    for z in ((False, True) if zebra else (False,)):
        look.scene(m, z, 4 if z else 17, (880, 495)); look.wheels_on([(s * .7425, .3184, k) for s in (1, -1) for k in (1.1775, -1.3525)], (.3184, .205, .2159))
        for v in views:
            p = f"{out}_{'z' if z else 'c'}_{v}.png"; shot.render(p, v); names.append(p)
    shot.sheet(names, out + ".jpg", 2 if len(names) < 7 else 4)
if __name__ == "__main__":
    main(sys.argv[1], sys.argv[3:] or ["front34", "rear34", "side", "low34"], sys.argv[2] == "z")
