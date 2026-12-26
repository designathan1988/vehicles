"""Finds surfaces of the vehicles on rails that show their back: eyes around the car, in the saloon and in the cab. python rail_sides.py ID [lod]"""
import sys
import numpy as np
import rail_build
from fast import visible
from model import facing
from skin import unit


def main(name, lod=0):
    m = rail_build.built(name, lod).m
    solid = [q for q in m.pieces if len(q["t"]) and not q["material"].startswith("glass")]
    at = np.cumsum([0] + [len(q["p"]) for q in solid[:-1]])
    v, t = np.concatenate([q["p"] for q in solid]), np.concatenate([q["t"] + a for q, a in zip(solid, at)])
    f = facing(v, t)
    area = np.linalg.norm(f, axis=1) / 2
    owner = np.repeat(np.arange(len(solid)), [len(q["t"]) for q in solid])
    pick = area > 2e-5
    c, n, area, owner = v[t[pick]].mean(1), unit(f[pick]), area[pick], owner[pick]
    seats = [np.asarray(p, float) + [0, .67, 0] for k, (p, _) in m.nodes.items() if k.startswith("seat_")][::5]
    stands = [np.asarray(p, float) + [0, 1.6, 0] for k, (p, _) in m.nodes.items() if k.startswith("stand_")]
    drivers = [np.asarray(p, float) + d for k, (p, _) in m.nodes.items() if k.startswith("seat_driver") for d in ([0, .67, .05], [-.6, .9, -.2], [.6, .9, -.2], [0, .3, .3])]
    ring = [np.array([x, y, z]) for x in (-6, 6) for y in (.4, 2.0, 5.5) for z in (-9, -3, 3, 9)] + [np.array([x, y, z]) for z in (-14, 14) for y in (.5, 2.0, 5.0) for x in (-2, 0, 2)]
    front, back = np.zeros(len(c)), np.zeros(len(c))
    for e in seats + stands + drivers + ring:
        side = ((e - c) * n).sum(1)
        hit = visible(c + n * np.sign(side)[:, None] * .001, e, v, t)
        w = area / np.maximum(((e - c) ** 2).sum(1), .2)
        front += w * (hit & (side > 0))
        back += w * (hit & (side < 0))
    wrong = (front == 0) & (back > 1e-6)  # never seen from its right side: turned the wrong way, or the back of a sheet behind a gap
    seen = {}
    for k in np.where(wrong)[0]:
        q = solid[owner[k]]
        a = seen.setdefault((q["tag"], q["node"], q["material"]), [0.0, 0.0, 0, []])
        a[0] += area[k]
        a[1] += back[k]
        a[2] += 1
        a[3].append(c[k])
    print(name, "level", "near" if lod else "close")
    for key, (a, b, count, where) in sorted(seen.items(), key=lambda x: -x[1][1])[:12]:
        w = np.array(where)
        print("  ", *key, f"{a:.3f} m2, weight {b * 1e4:.1f}, {count} triangles, from", np.round(w.min(0), 2).tolist(), "to", np.round(w.max(0), 2).tolist())


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
