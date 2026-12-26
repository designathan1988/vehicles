"""Everything solid around one seat of a finished vehicle, sorted by how a body may meet it. Read from close.glb, so the solver and the test see what the player sees.

body: sheet metal, pillars, trim, roof lining. door: the person's own door with its glass. wheel: the steering wheel. seat: cushions, which give a little.
inside: dash, console, pedals, floor. pane: glass that stands still."""
import numpy as np
from boarding_check import SOLID, solids
from settle import Solid
from shade_fit import File

GIVE = .030  # how far a body sinks into a cushion
FREE = ("wheel", "wiper", "needle", "tyre", "carrier")


def pieces(path, door):
    out = {}
    for names, mat, p, n, f, _ in File(path).pieces():
        glass = mat.startswith("glass") or any(q.startswith("glass_") for q in names)
        if door and (door in names or door.replace("door", "glass") in names):
            kind = "leaf_pane" if glass else "door"
        elif any(q.startswith("steer") for q in names):
            kind = "wheel"
        elif any(q.startswith(FREE) for q in names) or mat.startswith("lamp"):
            continue
        elif glass:
            kind = "pane"
        elif mat in ("leather", "fabric") and not any(q.startswith("door_") for q in names):
            kind = "seat"
        elif mat in SOLID or any(q.startswith("door_") for q in names):
            kind = "body"
        else:
            kind = "inside"
        v, m, t, at = out.setdefault(kind, ([], [], [], [0]))
        v.append(p), m.append(n), t.append(f + at[0])
        at[0] += len(p)
    return {k: tuple(np.concatenate(q) for q in (v, m, t)) for k, (v, m, t, _) in out.items()}


def around(path, door, hip, density=7000):
    """For settle(): the solids within reach of the seat at hip."""
    out, rng, s = {}, np.random.default_rng(1), np.sign(hip[0]) or 1
    for kind, (v, n, t) in pieces(path, door).items():
        c = v[t]
        mid = c.mean(1)
        t = t[(np.abs(mid[:, 2] - hip[2]) < 1.5) & (mid[:, 0] * s > -.45)]
        if not len(t):
            continue
        c, m = v[t], n[t]
        a = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) / 2
        want = a * density
        i = np.repeat(np.arange(len(t)), (want + rng.random(len(t))).astype(int))
        w = rng.dirichlet((1, 1, 1), len(i))
        q, m = np.einsum("ij,ijk->ik", w, c[i]), np.einsum("ij,ijk->ik", w, m[i])
        m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
        out[kind] = Solid(q, m, soft=GIVE if kind == "seat" else 0.0, thick=dict(pane=0, leaf_pane=0, seat=.10).get(kind, .07), turns=kind in ("door", "leaf_pane"))
    return out
