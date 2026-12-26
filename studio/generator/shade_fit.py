"""shade_fit.py [ID...] [--level close,near]: bakes the openness of the corners again so that large faces stay clean.

A corner that hides behind a strip or a sticker is dark, and on a large triangle that darkness runs across the whole panel. Here the openness is
measured at many places inside every large face, and the corners get the values whose blend comes closest to those measures (least squares).
Only the shading byte of COLOR_0 changes: every other byte of the file stays as it was. Run it after every export; running it twice does no harm.
"""
import json, os, struct, sys
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import cg
from fast import openness
from paths import VEHICLES

SIZE = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
LARGE, STEP, MOST = .05, .075, 30    # a face with an edge over LARGE metres is measured every STEP metres, at most MOST places
LIFT = .006                          # rays start this far off the face: a sticker does not shade what lies under it
REACH = dict(metro=.45, train=.45, tram=.45, airliner=.8, light_plane=.5, helicopter=.4, moto=.30, bicycle=.30)


def turn(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class File:
    def __init__(self, path):
        self.path, self.b = path, bytearray(open(path, "rb").read())
        n = struct.unpack("<I", self.b[12:16])[0]
        self.j, self.start = json.loads(self.b[20:20 + n]), 20 + n + 8

    def place(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        kind, wide = np.dtype(SIZE[a["componentType"]]), WIDE[a["type"]]
        return self.start + v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or kind.itemsize * wide, a["count"], kind, wide

    def read(self, i):
        at, stride, n, kind, wide = self.place(i)
        raw = np.frombuffer(self.b, "u1", count=stride * (n - 1) + kind.itemsize * wide, offset=at)
        rows = np.lib.stride_tricks.as_strided(raw, (n, kind.itemsize * wide), (stride, 1))
        return np.ascontiguousarray(rows).view(kind).reshape(n, wide).copy()

    def pieces(self):
        """Every primitive in the vehicle's own space: node names from the root down, material, places, normals, faces, accessor of the colour."""
        j, out = self.j, []
        def walk(k, r, t, names):
            n = j["nodes"][k]
            t = t + r @ np.array(n.get("translation", (0, 0, 0)), float)
            r = r @ turn(n["rotation"]) if "rotation" in n else r
            names = names + [n.get("name", "")]
            for p in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:
                a = p["attributes"]
                mat = j["materials"][p["material"]]["name"] if "material" in p else ""
                if "COLOR_0" in a and "indices" in p:
                    out.append((names, mat, self.read(a["POSITION"]) @ r.T + t, self.read(a["NORMAL"]) @ r.T, self.read(p["indices"]).reshape(-1, 3).astype(np.int64), a["COLOR_0"]))
            for c in n.get("children", []):
                walk(c, r, t, names)
        for root in j["scenes"][j.get("scene", 0)]["nodes"]:
            walk(root, np.eye(3), np.zeros(3), [])
        return out


def soup(pieces, keep, ground):
    v, t, at = [], [], 0
    for q in pieces:
        if keep(q) and not q[1].startswith(("glass", "lamp")):
            v.append(q[2]), t.append(q[4] + at)
            at += len(q[2])
    if ground:
        v.append(np.array([[-60, -.002, -60], [60, -.002, -60], [60, -.002, 60], [-60, -.002, 60.]])), t.append(np.array([[0, 2, 1], [0, 3, 2]]) + at)
    return (np.concatenate(v), np.concatenate(t)) if v else (np.zeros((3, 3)), np.array([[0, 1, 2]]))


def measure(p, t, most=MOST):
    """Places inside the faces: (face, weights of its three corners, area each place stands for)."""
    e = np.linalg.norm(p[t] - p[np.roll(t, -1, 1)], axis=2).max(1)
    area = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) / 2
    many = np.where(e > LARGE, np.clip(np.ceil(np.maximum(area / STEP ** 2, e / STEP)), 3, most), 1).astype(int)
    f = np.repeat(np.arange(len(t)), many)
    k = np.arange(len(f)) - np.repeat(np.cumsum(many) - many, many)
    u, v = (k + .5) / many[f], (k * .7548776662466927 + .5 * (many[f] > 1) + (many[f] == 1) / 3) % 1   # an even spread
    s = np.sqrt(np.where(many[f] == 1, 4 / 9, u))
    v = np.where(many[f] == 1, .5, v)
    return f, np.stack([1 - s, s * (1 - v), s * v], 1), area[f] / many[f]


def fit(path, base, moving, rays=24):
    g = File(path)
    pieces = g.pieces()
    reach, ground = REACH.get(base, .38), True
    def carrier(names):
        return next((n for n in reversed(names) if n in moving), None)
    whole, still = soup(pieces, lambda q: True, ground), soup(pieces, lambda q: carrier(q[0]) is None, ground)
    jobs, spots, ways, owners = [], [], [], []
    for names, mat, p, n, t, colour in pieces:
        if mat.startswith(("glass", "lamp")):
            continue
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        large = np.linalg.norm(p[t] - p[np.roll(t, -1, 1)], axis=2).max(1) > LARGE
        if not large.any():
            continue
        # corners that are one place of one smooth face share their value
        _, same = np.unique(np.round(np.column_stack([p * 5000, n * 12])).astype(np.int64), axis=0, return_inverse=True)
        same = same.ravel()
        touched = np.zeros(same.max() + 1, bool)
        touched[same[t[large]].ravel()] = True
        faces = t[touched[same[t]].any(1)]
        f, w, area = measure(p, faces)
        way = np.einsum("ij,ijk->ik", w, n[faces[f]])
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        ask = large[touched[same[t]].any(1)][f]  # small faces keep what their corners say
        spots.append((np.einsum("ij,ijk->ik", w, p[faces[f]]) + way * LIFT)[ask]), ways.append(way[ask]), owners.append(carrier(names))
        jobs.append((colour, same, touched, faces, f, w, area, ask))
    if not jobs:
        return 0, 0.0
    # all places in as few calls as possible: each call sorts the whole vehicle first
    cut = np.cumsum([0] + [len(q) for q in spots])
    at, way = np.concatenate(spots), np.concatenate(ways)
    value = openness(at, way, *whole, rays, reach)
    for me in dict.fromkeys(owners):
        mine = np.concatenate([np.arange(cut[k], cut[k + 1]) for k in range(len(jobs)) if owners[k] == me])
        around = still if me is None else soup(pieces, lambda q: carrier(q[0]) == me, False)
        value[mine] = np.maximum(value[mine], .80 * openness(at[mine], way[mine], *around, rays, reach))
    value = iter(np.split(value, cut[1:-1]))
    changed, worst, file = 0, 0.0, np.asarray(memoryview(g.b))  # writes go into the file's own bytes
    for colour, same, touched, faces, f, w, area, ask in jobs:
        start, stride, many, kind, wide = g.place(colour)
        assert kind == np.uint8 and wide == 4
        where, count = start + 3 + np.arange(many) * stride, len(touched)
        a = file[where].astype(float) / 255
        was = np.zeros(count)
        np.maximum.at(was, same, a)
        told = (w * a[faces[f]]).sum(1)
        told[ask] = next(value)
        A = coo_matrix((w.ravel(), (np.repeat(np.arange(len(f)), 3), same[faces[f]].ravel())), (len(f), count)).tocsr()
        # neighbours should not differ without a reason, and a corner no place speaks for keeps its value
        i, j = same[faces].ravel(), same[np.roll(faces, -1, 1)].ravel()
        weight = np.repeat(np.bincount(f, area, len(faces)), 3) * .02
        L = coo_matrix((np.concatenate([weight, weight, -weight, -weight]), (np.concatenate([i, j, i, j]), np.concatenate([i, j, j, i]))), (count, count)).tocsr()
        hold = np.where(touched, 1e-7, 1e3)
        M = (A.T @ diags(area) @ A + L + diags(hold)).tocsr()
        x, _ = cg(M, A.T @ (area * told) + hold * was, x0=was, rtol=1e-6, maxiter=400, M=diags(1 / M.diagonal()))
        new = np.where(touched[same], np.clip(x, 0, 1)[same], a)
        worst = max(worst, float(np.abs(new - a).max()))
        byte = np.uint8(np.round(new * 255))
        changed += int((np.abs(byte.astype(int) - file[where]) > 2).sum())
        file[where] = byte
    del file
    open(path, "wb").write(g.b)
    return changed, worst


if __name__ == "__main__":
    args = sys.argv[1:]
    levels = args.pop(args.index("--level") + 1).split(",") if "--level" in args else ["close", "near"]
    ids = [a for a in args if not a.startswith("--")] or sorted(os.listdir(VEHICLES + "models"))
    for name in ids:
        folder = f"{VEHICLES}models/{name}/"
        if not os.path.exists(folder + "entry.json"):
            continue
        e = json.load(open(folder + "entry.json"))
        if e["base"] in ("ferry", "motor_boat", "container_ship"):  # vessel.py measures these its own way
            continue
        moving = {q["node"] for q in e["parts"] if q["moves"] in ("hinge", "slide")}
        for level in levels:
            c, w = fit(folder + level + ".glb", e["base"], moving)
            print(f"{name} {level}: {c} corners changed, by {w:.2f} at most", flush=True)
