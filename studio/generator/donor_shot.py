import sys, bpy, shot, numpy as np
f, out = sys.argv[1], sys.argv[2]
shot.reset(16, (900, 560)); shot.studio_light(1.1)
bpy.ops.import_scene.gltf(filepath=f)
for a in sys.argv[3:]:
    name, *v = a.split(":"); v = [float(x) for x in v[0].split(",")]
    shot.render(f"{out}_{name}.png", (v[:3], v[3:6], v[6], None))
shot.sheet([f"{out}_{a.split(':')[0]}.png" for a in sys.argv[3:]], out + ".jpg", 2)
