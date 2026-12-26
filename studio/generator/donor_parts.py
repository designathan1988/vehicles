import sys, shot, look, numpy as np
from donor import Donor
from model import Model, smooth
# usage: file out name:mat1,mat2:minz:maxz:eye...
f, out = sys.argv[1], sys.argv[2]
d = list(Donor(f).pieces()); names = []
for a in sys.argv[3:]:
    name, mats, lo, hi, cam = a.split(":"); mats = mats.split(","); lo, hi, cam = float(lo), float(hi), [float(x) for x in cam.split(",")]
    shot.reset(20, (760, 560)); shot.studio_light(1.6); n = 0
    for k, q in enumerate(d):
        if not any(q["material"]["name"].startswith(m) for m in mats): continue
        c = q["p"][q["t"]].mean(1); keep = (c[:, 2] > lo) & (c[:, 2] < hi)
        if not keep.any(): continue
        col = q["material"].get("pbrMetallicRoughness", {}); b = col.get("baseColorFactor", [.6, .6, .6, 1])
        shot.add(f"p{k}", q["p"], q["t"][keep], shot.principled(f"m{k}", tuple(max(.05, x) for x in b[:3]), col.get("roughnessFactor", .5), min(.8, col.get("metallicFactor", 0))), q["n"]); n += keep.sum()
    print(name, n); shot.render(f"{out}_{name}.png", (cam[:3], cam[3:6], cam[6], None)); names.append(f"{out}_{name}.png")
shot.sheet(names, out + ".jpg", 2)
