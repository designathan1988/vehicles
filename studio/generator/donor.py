"""Reads a donor .glb: every mesh in world places, with node path and material."""
import json, struct
import numpy as np

SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
KIND = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Donor:
    def __init__(self, path):
        raw = open(path, "rb").read()
        n = struct.unpack_from("<I", raw, 12)[0]
        self.j = json.loads(raw[20:20 + n])
        self.data = raw[28 + n:]
        self.nodes = self.j["nodes"]
        self.parent = {c: i for i, x in enumerate(self.nodes) for c in x.get("children", [])}

    def read(self, i):
        a = self.j["accessors"][i]
        v, w, k = self.j["bufferViews"][a["bufferView"]], WIDE[a["type"]], a["componentType"]
        start, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", w * SIZE[k])
        out = np.array(np.ndarray((a["count"], w), KIND[k], self.data, start, (step, SIZE[k])))
        if a.get("normalized") and k != 5126:
            out = out.astype("f4") / {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[k]
        return out

    def world(self, i):
        n = self.nodes[i]
        if "matrix" in n:
            m = np.array(n["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = n.get("rotation", [0, 0, 0, 1])
            m = np.eye(4)
            m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", [1, 1, 1]))
            m[:3, 3] = n.get("translation", [0, 0, 0])
        return self.world(self.parent[i]) @ m if i in self.parent else m

    def path(self, i):
        name = self.nodes[i].get("name", str(i))
        return self.path(self.parent[i]) + "/" + name if i in self.parent else name

    def pieces(self):
        for i, n in enumerate(self.nodes):
            if "mesh" not in n:
                continue
            m = self.world(i)
            for p in self.j["meshes"][n["mesh"]]["primitives"]:
                at = p["attributes"]
                v = self.read(at["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]
                nn = self.read(at["NORMAL"]).astype(float) @ np.linalg.inv(m[:3, :3]) if "NORMAL" in at else None
                if nn is not None:
                    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
                uv = self.read(at["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in at else None
                col = self.read(at["COLOR_0"]).astype(float) if "COLOR_0" in at else None
                t = self.read(p["indices"]).reshape(-1, 3).astype(int) if "indices" in p else np.arange(len(v)).reshape(-1, 3)
                if np.linalg.det(m[:3, :3]) < 0:
                    t = t[:, ::-1]
                mat = self.j["materials"][p["material"]] if "material" in p else {"name": "none"}
                yield dict(path=self.path(i), material=mat, p=v, n=nn, uv=uv, colour=col, t=t)
