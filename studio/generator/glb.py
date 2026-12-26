"""A small glTF 2.0 writer: nodes, meshes with several materials, skins and movements."""
import json, os, struct
import numpy as np

KIND = {"f4": 5126, "u4": 5125, "u2": 5123, "u1": 5121}
WIDE = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}


class Glb:
    def __init__(self, maker="vehicle studio"):
        self.j = dict(asset=dict(version="2.0", generator=maker), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], animations=[], skins=[])
        self.b = bytearray()

    def data(self, a, target=None, normalized=False):
        a = np.ascontiguousarray(a)
        self.b += b"\0" * (-len(self.b) % 4)
        view = dict(buffer=0, byteOffset=len(self.b), byteLength=a.nbytes)
        if target:
            view["target"] = target
        self.j["bufferViews"].append(view)
        self.b += a.tobytes()
        d = dict(bufferView=len(self.j["bufferViews"]) - 1, componentType=KIND[a.dtype.str[1:]], count=len(a), type=WIDE[1 if a.ndim == 1 else a.shape[1]])
        if normalized:
            d["normalized"] = True
        if a.dtype.str[1:] == "f4" and a.size:
            flat = a.reshape(len(a), -1)
            d.update(min=[float(v) for v in flat.min(0)], max=[float(v) for v in flat.max(0)])
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def material(self, name, look=None):
        for i, m in enumerate(self.j["materials"]):
            if m["name"] == name:
                return i
        self.j["materials"].append(dict(name=name, **(look or dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=0.6)))))
        return len(self.j["materials"]) - 1

    def primitive(self, material, p, n, t, uv=None, uv2=None, colour=None, look=None):
        at = dict(POSITION=self.data(np.asarray(p, "f4"), 34962), NORMAL=self.data(np.asarray(n, "f4"), 34962))
        if uv is not None:
            at["TEXCOORD_0"] = self.data(np.asarray(uv, "f4"), 34962)
        if uv2 is not None:
            at["TEXCOORD_1"] = self.data(np.asarray(uv2, "f4"), 34962)
        if colour is not None:
            at["COLOR_0"] = self.data(np.asarray(colour), 34962, np.asarray(colour).dtype != np.float32)
        t = np.asarray(t).reshape(-1)
        return dict(attributes=at, material=self.material(material, look), indices=self.data(t.astype("u2" if len(p) < 65535 else "u4"), 34963))

    def node(self, name, at=(0, 0, 0), parent=None, primitives=None):
        n = dict(name=name, translation=[float(v) for v in at])
        if primitives:
            self.j["meshes"].append(dict(name=name, primitives=primitives))
            n["mesh"] = len(self.j["meshes"]) - 1
        self.j["nodes"].append(n)
        i = len(self.j["nodes"]) - 1
        (self.j["scenes"][0]["nodes"] if parent is None else self.j["nodes"][parent].setdefault("children", [])).append(i)
        return i

    def save(self, path):
        self.b += b"\0" * (-len(self.b) % 4)
        self.j["buffers"] = [dict(byteLength=len(self.b))]
        j = json.dumps({k: v for k, v in self.j.items() if v != []}, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(self.b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(self.b), b"BIN\0") + bytes(self.b))
        return os.path.getsize(path)
