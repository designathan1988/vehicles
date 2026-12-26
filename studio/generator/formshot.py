import paths
import importlib, sys, numpy as np, shot
c = importlib.import_module("bodies.caure_lume").cage(); pos, nor, grid, q = c.limit(4)
style = sys.argv[1]; views = sys.argv[2:]
shot.reset(20 if style == "clay" else 5, (1280, 720))
shot.studio_light(0.8) if style == "zebra" else shot.sky(paths.SOURCES + "hdri/studio_small_09.hdr", 1.0)
m = shot.principled("clay", (0.35, 0.36, 0.38), 0.32, 0, 0.6) if style == "clay" else shot.zebra()
shot.add("b", np.concatenate([pos, pos * [-1, 1, 1]]), np.concatenate([q, q[:, ::-1] + len(pos)]), m, np.concatenate([nor, nor * [-1, 1, 1]]))
shot.add("f", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(3, 2, 1, 0)], shot.principled("f", (0.2, 0.2, 0.2), 0.8))
for v in views: shot.render(paths.SHOTS + f"form_{style}_{v}.png", v)
