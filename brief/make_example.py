"""Writes a tiny delivery that follows the contract: one vehicle made of plain boxes. It shows the names, the pivots, the points, the
fleet's marks and the boarding movements, never the quality wanted. Usage: python make_example.py OUT [base ...] (sedan when none)"""
import json, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = json.load(open(os.path.join(HERE, "reference", "vehicles.json"), encoding="utf8"))
SKELETON = json.load(open(os.path.join(HERE, "reference", "skeleton.json"), encoding="utf8"))
REST_BODY = {"m": 8, "f": 0, "c": 14}


class Writer:
    def __init__(self):
        self.j = dict(asset=dict(version="2.0", generator="make_example.py"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], animations=[], skins=[])
        self.b = bytearray()

    def data(self, a, target=None):
        a = np.ascontiguousarray(a)
        self.b += b"\0" * (-len(self.b) % 4)
        self.j["bufferViews"].append(dict(buffer=0, byteOffset=len(self.b), byteLength=a.nbytes, **(dict(target=target) if target else {})))
        self.b += a.tobytes()
        d = dict(bufferView=len(self.j["bufferViews"]) - 1, componentType={"f4": 5126, "u4": 5125}[a.dtype.str[1:]], count=len(a), type={1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}[1 if a.ndim == 1 else a.shape[1]])
        if a.dtype.str[1:] == "f4":
            flat = a.reshape(len(a), -1)
            d.update(min=[float(v) for v in flat.min(0)], max=[float(v) for v in flat.max(0)])
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def material(self, name):
        names = [m["name"] for m in self.j["materials"]]
        if name not in names:
            self.j["materials"].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0)))
            return len(names)
        return names.index(name)

    def node(self, name, at=(0, 0, 0), parent=None, boxes=()):
        n = dict(name=name, translation=[float(v) for v in at])
        if boxes:
            self.j["meshes"].append(dict(name=name, primitives=[self.piece([b[:2] for b in boxes if b[2] == m], m) for m in dict.fromkeys(b[2] for b in boxes)]))
            n["mesh"] = len(self.j["meshes"]) - 1
        self.j["nodes"].append(n)
        i = len(self.j["nodes"]) - 1
        (self.j["scenes"][0]["nodes"] if parent is None else self.j["nodes"][parent].setdefault("children", [])).append(i)
        return i

    def piece(self, boxes, material, marks=None):
        p, n, t = zip(*[box(*b) for b in boxes])
        at = np.cumsum([0] + [len(x) for x in p[:-1]])
        d = dict(POSITION=self.data(np.concatenate(p).astype("f4"), 34962), NORMAL=self.data(np.concatenate(n).astype("f4"), 34962))
        if marks:
            uv, tag = (np.concatenate([np.tile(np.array(m[k], "f4"), (24, 1)) for m in marks]) for k in (0, 1))
            d.update(TEXCOORD_0=self.data(uv, 34962), TEXCOORD_1=self.data(tag, 34962), COLOR_0=self.data(np.ones((len(uv), 4), "f4"), 34962))
        return dict(attributes=d, material=self.material(material), indices=self.data(np.concatenate([x + a for x, a in zip(t, at)]).reshape(-1).astype("u4"), 34963))

    def save(self, path):
        self.j["buffers"] = [dict(byteLength=len(self.b))]
        j = json.dumps({k: v for k, v in self.j.items() if v != []}).encode()
        j += b" " * (-len(j) % 4)
        self.b += b"\0" * (-len(self.b) % 4)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(self.b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(self.b), b"BIN\0") + bytes(self.b))


def box(low, high):
    low, high, p, n, t = np.array(low, float), np.array(high, float), [], [], []
    for axis in range(3):
        for side in (0, 1):
            u, v = [k for k in range(3) if k != axis]
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                c = np.empty(3)
                c[axis], c[u], c[v] = (low, high)[side][axis], (low, high)[a][u], (low, high)[b][v]
                p.append(c)
                n.append(np.eye(3)[axis] * (2 * side - 1))
            k = len(p) - 4
            quad = [[k, k + 1, k + 2], [k, k + 2, k + 3]] if (side == 1) == (axis != 1) else [[k, k + 2, k + 1], [k, k + 3, k + 2]]
            t += quad
    return np.array(p), np.array(n), np.array(t)


def seats_of(base):
    """The hip points of this example: where today's cars seat people, or a plain guess for the others."""
    today, hw = base["today"], base["width_m"] / 2
    if "driver_hip_m" in today:
        return {"seat_driver": today["driver_hip_m"]}
    x, y, z = today.get("driver_hip_about_m", [hw * 0.45, base["floor_m"] + 0.475, base["length_m"] / 2 - 1.35])
    out = {"seat_driver": [x, y, z], "seat_front": [-x, y, z]}
    back = today.get("rear_row_hip_z_about_m") or z - 0.85
    out.update(seat_rear_l=[x, y, back], seat_rear_c=[0, y, back], seat_rear_r=[-x, y, back])
    return {s: out[s] for s in base["seats"]}


def detailed(base, path):
    g, L, W, H, seats = Writer(), base["length_m"], base["width_m"], base["height_m"], seats_of(base)
    root = g.node("vehicle")
    two, lamps = base["family"] in ("moto", "bicycle"), []
    lamp = lambda name, x, y, z: lamps.append(((x - 0.03, y - 0.03, z - 0.01), (x + 0.03, y + 0.03, z + 0.01), "lamp_" + name))
    belt, sill, skin = H * 0.6, base["clearance_m"], 0.05
    y = 0.75 if two else belt - 0.15
    for name, x, z in (("low", 0.1, 1), ("high", 0.2, 1), ("drl", 0.3, 1), ("turn_l", 0.35, 1), ("turn_r", -0.35, 1), ("tail", 0.1, -1), ("brake", 0.2, -1), ("reverse", 0.3, -1), ("plate", 0, -1), ("cabin", 0, 0)):
        lamp(name, x * (0.5 if two else W), y, z * (L / 2 - 0.02))
    if two:
        g.node("body", parent=root, boxes=[((-0.1, 0.4, -L / 2), (0.1, 0.9, L / 2), "paint")] + lamps)
    else:
        g.node("body", parent=root, boxes=[((-W / 2, sill, -L / 2), (W / 2, sill + 0.1, L / 2), "paint"), ((-W / 2 + skin, H - 0.05, -L / 4), (W / 2 - skin, H, L / 6), "paint_roof")] + lamps)
        for side, name in ((1, "mirror_l"), (-1, "mirror_r")):
            g.node(name, (side * W / 2, belt, L / 5), root, [((min(0, side * 0.2), 0, 0), (max(0, side * 0.2), 0.12, 0.08), "mirror")])
            g.node(name.replace("mirror", "wiper"), (side * 0.3, belt, L / 4), root, [((-0.2, 0, 0), (0.2, 0.01, 0.01), "rubber")])
    for w in base["wheels"]:
        r, half = w["radius_m"], w["width_m"] / 2
        g.node(w["node"], w["hub_m"], root, [((-half, -r, -r * 0.7), (half, r, r * 0.7), "tyre")])
    hinges = {"door_fl": (1, 0.2), "door_fr": (-1, 0.2), "door_rl": (1, -0.03), "door_rr": (-1, -0.03), "door_slide_r": (-1, 0.05), "door_bus_1": (-1, 0.42), "door_bus_2": (-1, 0.05)}
    for d in base["doors"]:
        side, z = hinges[d]
        i = g.node(d, (side * W / 2, sill + 0.1, z * L), root, [((min(0, -side * skin), 0, -0.9), (max(0, -side * skin), belt - sill - 0.1, 0), "paint")])
        g.node(d.replace("door", "glass", 1), (0, belt - sill - 0.1, 0), i, [((min(0, -side * 0.01), 0, -0.9), (max(0, -side * 0.01), 0.35, 0), "glass_side")])
    for name in base["panels"]:
        side = {"cargo_l": 1, "cargo_r": -1}.get(name, 0)
        at, low, high = {"hood": ((0, belt, L / 4), (-0.6, -0.03, 0), (0.6, 0, L / 5)), "engine_lid": ((0, belt, -L / 2 + 0.05), (-0.6, -0.5, -0.03), (0.6, 0, 0)), "dropgate": ((0, 0.8, -L / 2 + 0.05), (-0.6, 0, -0.05), (0.6, 0.4, 0))}.get(name, ((side * (W / 2 - 0.05), 0.9, -L / 2 + 0.05), (min(0, -side * 0.6) if side else -0.6, -0.3, -0.05), (max(0, -side * 0.6) if side else 0.6, 0.3, 0)))
        g.node(name, at, root, [(low, high, "paint")])
    hip = np.array(seats["seat_driver"])
    if base["family"] != "bicycle":
        wheel = g.node("handlebar" if two else "steering_wheel", hip + [0, 0.234, 0.46], root, [((-0.18, -0.02, -0.02), (0.18, 0.02, 0.02), "plastic")])
    for side, name in ((1, "grip_l"), (-1, "grip_r")):
        g.node(name, (side * 0.17, 0.05, 0), wheel) if base["family"] != "bicycle" else g.node(name, hip + [side * 0.27, 0.1, 0.52], root)
    for s, at in seats.items():
        g.node(s, at, root)
        if s != "seat_rear_c":
            g.node("enter_" + s[5:], (np.sign(at[0] or 1) * (W / 2 + 0.45), 0, at[2] + 0.1), root)
    for name, at in ({"light_low": (0, 0.75, L / 2)} if two else {"light_low_l": (0.6, belt, L / 2), "light_low_r": (-0.6, belt, L / 2), "plate_front": (0, 0.4, L / 2)}).items():
        g.node(name, at, root)
    g.node("plate_rear", (0, 0.5, -L / 2), root)
    g.save(path)


def fleet(base, level, path):
    g, L, W, H, boxes, marks = Writer(), base["length_m"], base["width_m"], base["height_m"], [], []
    def add(low, high, tag, limb=0, at=(0, 0)):
        boxes.append((low, high)), marks.append((at, (tag, limb)))
    two = base["family"] in ("moto", "bicycle")
    half = 0.1 if two else W / 2
    add((-half, base["clearance_m"], -L / 2), (half, H, L / 2), 1)
    if level == "medium":
        for w in base["wheels"]:
            (x, y, z), r = w["hub_m"], w["radius_m"]
            steered = z > 0 and base["family"] != "bicycle"
            add((x - w["width_m"] / 2, 0, z - r * 0.7), (x + w["width_m"] / 2, 2 * r, z + r * 0.7), x if steered else 0, -(base["wheels"][0]["hub_m"][2] - base["wheels"][-1]["hub_m"][2]) if steered else 1, (y, z))
        for tag, x, z in ((2, 0.3, 1), (3, 0.3, -1), (12, 0.1, -1), (8, 0.4, 1), (9, -0.4, 1), (5, 0, 1), (4, 0.2, 1)):
            x *= half * 2
            add((x - 0.02, 0.7, z * L / 2 - 0.01), (x + 0.02, 0.8, z * L / 2 + 0.01), tag, 4 if tag in (8, 9) else 0, (x, 0.75) if tag in (8, 9) else (0, 0))
        if base["doors"]:
            add((-half, 0.4, -0.4), (-half + 0.05, 0.9, 0.5), 1, 2, (-half, 0.5))
        if base["family"] == "truck":
            add((0.02, 1, -L / 2), (half, 2, -L / 2 + 0.05), -1.5708, 2, (half, -L / 2))
    root = g.node("vehicle")
    g.j["meshes"].append(dict(primitives=[g.piece(boxes, "paint", marks)]))
    g.j["nodes"][root]["mesh"] = 0
    g.save(path)


def boarding(base, path):
    g, bones = Writer(), SKELETON["bones"]
    rest = {k: SKELETON["bodies"][b]["joints_m"] for k, b in REST_BODY.items()}
    at = np.array([rest["m"][b["name"]] for b in bones])
    ids = []
    for i, b in enumerate(bones):
        ids.append(len(g.j["nodes"]))
        g.j["nodes"].append(dict(name=b["name"], translation=[float(v) for v in (at[i] - (at[b["parent"]] if b["parent"] > 0 else 0))]))
    for i, b in enumerate(bones):
        kids = [ids[k] for k, c in enumerate(bones) if c["parent"] == i]
        if kids:
            g.j["nodes"][ids[i]]["children"] = kids
    g.j["scenes"][0]["nodes"].append(ids[0])
    inverse = np.tile(np.eye(4, dtype="f4").reshape(1, 16), (len(bones), 1))
    inverse[:, 12:15] = -at
    g.j["skins"].append(dict(joints=ids, skeleton=ids[0], inverseBindMatrices=g.data(inverse)))
    pelvis = next(i for i, b in enumerate(bones) if b["name"] == "pelvis")
    for seat, hip in seats_of(base).items():
        if seat == "seat_rear_c":
            continue
        for body in "mfc" if base["family"] == "car" and seat != "seat_driver" else "mf":
            stand = np.array([np.sign(hip[0] or 1) * (base["width_m"] / 2 + 0.45), rest[body]["pelvis"][1], hip[2] + 0.1])
            for way, path_ in (("enter", (stand, hip)), ("exit", (hip, stand))):
                g.j["animations"].append(dict(name=f"{way}_{seat[5:]}_{body}", samplers=[dict(input=g.data(np.array([0, 2.5], "f4")), output=g.data(np.array(path_, "f4")), interpolation="LINEAR")], channels=[dict(sampler=0, target=dict(node=ids[pelvis], path="translation"))]))
    g.save(path)


def main(out, names):
    for name in names:
        base = next(b for b in RULES["bases"] if b["base"] == name)
        folder = os.path.join(out, "models", "example_" + name)
        for level in ("close", "near"):
            detailed(base, os.path.join(folder, level + ".glb"))
        for level in ("medium", "far", "distant"):
            fleet(base, level, os.path.join(folder, level + ".glb"))
        boarding(base, os.path.join(folder, "boarding.glb"))
    book = dict(vehicles=[dict(id="example_" + n, base=n, name="Example", parts=[dict(node="door_fr", moves="hinge", axis=[0, 1, 0], open_deg=66, seconds=0.9)] if n != "bicycle" else []) for n in names], licences=[dict(what="example boxes", source="make_example.py", licence="CC0-1.0", holder="none")])
    json.dump(book, open(os.path.join(out, "vehicles.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or ["sedan"])
