"""Finds surfaces that face the wrong way: eyes in the seats, at the open doors, over the engine and around the car see their backs.
python sides.py [body]"""
import paths
import pickle, sys
import numpy as np
from fast import visible
from model import facing
from skin import unit

name = sys.argv[1] if len(sys.argv) > 1 else "caure_lume"
m = pickle.load(open(paths.WORK + f"{name}.pkl", "rb"))
LIDS = ("door_", "glass_", "hood", "tailgate", "mirror_")


def soup(keep):
    v, t, at = [], [], 0
    for q in m.pieces:
        if keep(q) and not q["material"].startswith("glass"):
            v.append(q["p"]), t.append(q["t"] + at)
            at += len(q["p"])
    return np.concatenate(v), np.concatenate(t)


shut, free = soup(lambda q: True), soup(lambda q: not q["node"].startswith(LIDS))
inside = [np.array(m.nodes[s][0]) + [0, .66, -.05] for s in m.nodes if s.startswith("seat_")] + [np.array([0, 1.1, .1]), np.array([0, .8, -1.3])]
ring = [np.array([6 * np.sin(a), h, 7 * np.cos(a)]) for a in np.linspace(0, 2 * np.pi, 13)[:-1] for h in (.5, 1.6, 4)] + [np.array([.5, 7, 0]), np.array([0, .03, 0]), np.array([0, .03, 1.4])]
door = [np.array([s * 1.5, h, z]) for s in (1, -1) for h in (.8, 1.2) for z in (.2, -.6)] + [np.array([0, 1.7, 2.4]), np.array([.4, 1.5, 1.5]), np.array([-.4, 1.5, 1.5]), np.array([0, 1.2, -2.8])]
C, N, A, K = [], [], [], []
for k, q in enumerate(m.pieces):
    if q["material"].startswith("glass"):
        continue
    f = facing(q["p"], q["t"])
    a = np.linalg.norm(f, axis=1) / 2
    big = np.argsort(-a)[:80]
    C.append(q["p"][q["t"][big]].mean(1)), N.append(unit(f[big])), A.append(a[big]), K.append(np.full(len(big), k))
C, N, A, K = np.concatenate(C), np.concatenate(N), np.concatenate(A), np.concatenate(K)
own = np.array([q["node"].startswith(LIDS) for q in m.pieces])[K]
good, bad = np.zeros(len(m.pieces)), np.zeros(len(m.pieces))
for eyes, scene, use in ((inside, shut, None), (ring, shut, None), (door, free, ~own)):
    for e in eyes:
        side = ((e - C) * N).sum(1)
        hit = visible(C + N * np.sign(side)[:, None] * .001, e, *scene)
        if use is not None:
            hit &= use
        w = A * np.minimum(1, 1 / np.maximum(np.linalg.norm(e - C, axis=1), .3) ** 2)
        good += np.bincount(K, w * (hit & (side > 0)), len(good))
        bad += np.bincount(K, w * (hit & (side < 0)), len(bad))
seen = {}
for k in np.where((bad > good * .5) & (bad > 2e-4))[0]:
    q = m.pieces[k]
    seen.setdefault((q["tag"], q["node"], q["material"]), []).append((round(good[k] * 1e4), round(bad[k] * 1e4), len(q["t"]), np.round(q["p"].mean(0), 2).tolist()))
for k, r in sorted(seen.items()):
    print(*k, r[:4])
