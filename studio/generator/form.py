"""Pictures of the bare form: clay and zebra. python form.py bodies.caure_lume OUT [view ...]"""
import paths
import importlib, sys, time
import numpy as np
import shot

def main(module, out, views):
    d = importlib.import_module(module)
    c = d.cage()
    pos, nor, grid, q = c.limit(4)
    used = np.unique(q); lo, hi = pos[used].min(0), pos[used].max(0)
    print("size", np.round([2 * hi[0], hi[1], hi[2] - lo[2]], 3), "z", round(lo[2], 3), round(hi[2], 3), "low", round(lo[1], 3))
    full_p = np.concatenate([pos, pos * [-1, 1, 1]]); full_n = np.concatenate([nor, nor * [-1, 1, 1]])
    full_q = np.concatenate([q, q[:, ::-1] + len(pos)])
    names = []
    for style in ("clay", "zebra"):
        shot.reset(17 if style == "clay" else 6, (800, 450))
        shot.studio_light(0.8) if style == 'zebra' else shot.sky(paths.SOURCES + 'hdri/studio_small_09.hdr', 1.0)
        bpy = shot.bpy
        m = shot.principled("clay", (0.35, 0.36, 0.38), 0.32, 0, 0.6) if style == "clay" else shot.zebra()
        dark = shot.principled("dark", (0.02, 0.02, 0.02), 0.6)
        shot.add("body", full_p, full_q, m, full_n)
        for x, y, z in d.WHEELS.values():
            bpy.ops.mesh.primitive_cylinder_add(radius=d.TYRE[0], depth=d.TYRE[1], vertices=64, location=(x, -z, y), rotation=(0, np.pi / 2, 0))
            bpy.context.object.data.materials.append(dark)
        shot.add("floor", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(3, 2, 1, 0)], shot.principled("f", (0.2, 0.2, 0.2), 0.8))
        for v in views:
            p = f"{out}_{style}_{v}.png"; shot.render(p, v); names.append(p)
    shot.sheet(names, f"{out}_sheet.jpg", len(views) if len(views) < 4 else 4)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:] or ["side", "front34", "rear34", "low34", "front", "rear", "plan", "high34"])
