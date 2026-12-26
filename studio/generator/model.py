"""What a vehicle is made of while it is being built: nodes with a pivot, and pieces of one material each."""
import numpy as np
from skin import unit

FLIP = np.array([-1.0, 1, 1])


def facing(p, t):
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return n


def smooth(p, t, angle=None):
    """Normals of a mesh; with an angle, corners sharper than it get their own."""
    f = facing(p, t)
    if angle is None:
        n = np.zeros_like(p)
        for k in range(3):
            np.add.at(n, t[:, k], f)
        return p, unit(n), t
    u = unit(f)
    key, back = np.unique(np.round(p, 6), axis=0, return_inverse=True)
    back = back.reshape(-1)
    corner = back[t]
    order = np.argsort(corner.ravel(), kind="stable")
    tri = np.repeat(np.arange(len(t)), 3)[order]
    start = np.searchsorted(corner.ravel()[order], np.arange(len(key) + 1))
    limit, out = np.cos(np.radians(angle)), np.zeros((len(t) * 3, 3))
    for v in range(len(key)):
        s, e = start[v], start[v + 1]
        tr = tri[s:e]
        near = (u[tr] @ u[tr].T) > limit
        out[order[s:e]] = near @ f[tr]
    return weld(p[t].reshape(-1, 3), unit(out), np.arange(len(t) * 3).reshape(-1, 3))


def weld(p, n, t, uv=None):
    key = [np.round(p, 5), np.round(n, 2)] + ([np.round(uv, 4)] if uv is not None else [])
    _, first, back = np.unique(np.concatenate(key, 1), axis=0, return_index=True, return_inverse=True)
    t = back.reshape(-1)[t]
    good = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    out = (p[first], n[first], t[good])
    return out + (uv[first],) if uv is not None else out


class Model:
    def __init__(self):
        self.tag = ""
        self.nodes, self.pieces = {"vehicle": (np.zeros(3), None)}, []

    def node(self, name, at=(0, 0, 0), parent="vehicle"):
        self.nodes[name] = (np.array(at, float), parent)
        return name

    def add(self, node, material, p, n, t, uv=None, mark=0.0):
        if len(t):
            self.pieces.append(dict(node=node, material=material, p=np.asarray(p, float), n=np.asarray(n, float), t=np.asarray(t, int), uv=uv, mark=mark, tag=self.tag))

    def both(self, node, material, p, n, t, uv=None, other=None, mark=0.0):
        """The piece and its mirror image; `node` ending in _l or l goes to its right twin unless told."""
        self.add(node, material, p, n, t, uv, mark)
        self.add(other or twin(node), material, p * FLIP, n * FLIP, t[:, ::-1], uv, mark)

    def merged(self):
        """One piece for each node and material."""
        groups = {}
        for q in self.pieces:
            groups.setdefault((q["node"], q["material"]), []).append(q)
        for (node, material), qs in groups.items():
            at = np.cumsum([0] + [len(q["p"]) for q in qs[:-1]])
            uv = [q["uv"] if q["uv"] is not None else box_uv(q["p"], q["n"]) for q in qs]
            self.marks = np.concatenate([np.full(len(q["p"]), q.get("mark", 0.0)) for q in qs])
            yield node, material, np.concatenate([q["p"] for q in qs]), np.concatenate([q["n"] for q in qs]), np.concatenate([q["t"] + a for q, a in zip(qs, at)]), np.concatenate(uv)

    def triangles(self):
        return sum(len(q["t"]) for q in self.pieces)


def twin(node):
    for a, b in (("_fl", "_fr"), ("_rl", "_rr"), ("_l", "_r"), ("_1", "_2")):
        if node.endswith(a):
            return node[: -len(a)] + b
    return node


def box_uv(p, n):
    """Metres on the side each corner faces: shared textures tile by their real size."""
    a = np.abs(n).argmax(1)
    u = np.where(a == 0, p[:, 2], p[:, 0])
    v = np.where(a == 1, p[:, 2], p[:, 1])
    return np.stack([u, v], 1)
