"""Fits a step written for the first car's cabin or underbody into another car: its pieces and nodes move, the code stays.
A design says FIT = {step: dict(dx=, x0=, x1=, dy=, z=[(old, new), ...], use={constant: value})}, or move=its own function of the points."""
import numpy as np


class _Model:
    def __init__(self, model, move):
        self.__dict__.update(_m=model, _f=move)

    def __getattr__(self, k):
        return getattr(self._m, k)

    def __setattr__(self, k, v):
        setattr(self._m, k, v)

    def node(self, name, at=(0, 0, 0), parent="vehicle"):
        return self._m.node(name, self._f(np.array(at, float)[None])[0], parent)

    def add(self, node, material, p, *a, **k):
        self._m.add(node, material, self._f(p), *a, **k)

    def both(self, node, material, p, *a, **k):
        self._m.both(node, material, self._f(p), *a, **k)


class _Design:
    def __init__(self, design, use):
        self.__dict__.update(_d=design, **use)

    def __getattr__(self, k):
        return getattr(self._d, k)


class _Body:
    def __init__(self, body, model, design):
        self.__dict__.update(_b=body, model=model, design=design)

    def __getattr__(self, k):
        return getattr(self._b, k)


def mover(dx=0.0, x0=.45, x1=.70, dy=0.0, z=((0, 0),), use=None):
    z = np.array(sorted(z), float)
    def move(p):
        p = np.array(p, float)
        s = np.clip((np.abs(p[:, 0]) - x0) / (x1 - x0), 0, 1)
        out = p.copy()
        out[:, 0] += np.sign(p[:, 0]) * dx * s * s * (3 - 2 * s)
        out[:, 1] += dy
        shift = z[:, 1] - z[:, 0]
        out[:, 2] += np.interp(p[:, 2], z[:, 0], shift)
        return out
    return move


FURNITURE = ("floor", "dash", "wheel", "console", "seat", "bench")  # drawn in the small hatch's cabin


def carried(design):
    """CABIN_AT = (up, along, side): the furniture of the small hatch carried as a whole, up, along, and out to wider sides."""
    up, along, side = design.CABIN_AT
    def move(p):
        p = np.array(p, float) + [0, up, along]
        p[..., 0] = np.sign(p[..., 0]) * np.interp(np.abs(p[..., 0]), [0, .62, .75, 2], [0, .62, .75 + side, 2 + side])
        return p
    back = {k: (v[0], v[1] - up, v[2] - along) for k in ("HIP_F", "HIP_R", "CLUSTER", "SCREEN") for v in [getattr(design, k)]}
    return dict(move=move, use=back)


def fitted(b, step):
    """The body as a step should see it: with FIT for each step on its own, or CABIN_AT for all the furniture at once."""
    how = getattr(b.design, "FIT", {}).get(step)
    if not how and step in FURNITURE and hasattr(b.design, "CABIN_AT"):
        how = carried(b.design)
    if not how:
        return b
    return _Body(b, _Model(b.model, how.get("move") or mover(**how)), _Design(b.design, how.get("use", {})))
