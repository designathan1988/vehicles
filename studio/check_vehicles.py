"""Checks a delivery of vehicles against the game's contract (PROMPT.md, section 5). Usage: python check_vehicles.py path/to/vehicles
Prints one line per fault and exits with 1 when there is any. Needs numpy."""
import json, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = json.load(open(os.path.join(HERE, "reference", "vehicles.json"), encoding="utf8"))
BONES = [b["name"] for b in json.load(open(os.path.join(HERE, "reference", "skeleton.json"), encoding="utf8"))["bones"]]
BASES = {b["base"]: b for b in RULES["bases"]}
DETAILED, FLEET = ("close", "near"), ("medium", "far", "distant")
LAMPS = {f"lamp_{n}" for n in "low high drl position tail brake turn_l turn_r reverse fog plate cabin beacon".split()}
MATERIALS = LAMPS | set("paint paint_roof glass_front glass_side glass_lamp gloss_black chrome plastic rubber tyre rim brake metal fabric leather carpet dash screen mirror plate sign livery".split())
ALL_LAMPS = {f"lamp_{n}" for n in "low high drl tail brake turn_l turn_r reverse plate cabin".split()}
NEEDED_LAMPS = {"car": ALL_LAMPS, "bus": ALL_LAMPS, "truck": ALL_LAMPS, "moto": {f"lamp_{n}" for n in "low high tail brake turn_l turn_r plate".split()}, "bicycle": {"lamp_low", "lamp_tail"}}
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
KIND = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(self, path):
        raw = open(path, "rb").read()
        magic, version, _ = struct.unpack_from("<4sII", raw)
        assert magic == b"glTF" and version == 2, "not a glTF 2.0 binary"
        size = struct.unpack_from("<I", raw, 12)[0]
        self.json = json.loads(raw[20:20 + size])
        self.data = raw[28 + size:]
        self.nodes = self.json.get("nodes", [])
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.at = {n.get("name"): i for i, n in enumerate(self.nodes)}

    def read(self, index):
        a = self.json["accessors"][index]
        v, wide, kind = self.json["bufferViews"][a["bufferView"]], WIDE[a["type"]], a["componentType"]
        start, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", wide * SIZE[kind])
        out = np.array(np.ndarray((a["count"], wide), KIND[kind], self.data, start, (step, SIZE[kind])))
        if a.get("normalized") and kind != 5126:
            out = out.astype("f4") / {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[kind]
        return out

    def world(self, i):
        n = self.nodes[i]
        if "matrix" in n:
            m = np.array(n["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = n.get("rotation", [0, 0, 0, 1])
            m = np.eye(4)
            m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", [1, 1, 1]))
            m[:3, 3] = n.get("translation", [0, 0, 0])
        return self.world(self.parent[i]) @ m if i in self.parent else m

    def place(self, name):
        return self.world(self.at[name])[:3, 3]

    def pieces(self):
        """(node, primitive, corners in the vehicle's axes)"""
        for i, n in enumerate(self.nodes):
            if "mesh" in n:
                m = self.world(i)
                for p in self.json["meshes"][n["mesh"]]["primitives"]:
                    yield i, p, self.read(p["attributes"]["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]

    def under(self, i, name):
        while i is not None:
            if self.nodes[i].get("name") == name:
                return True
            i = self.parent.get(i)
        return False

    def triangles(self):
        return sum((self.json["accessors"][p["indices"]]["count"] if "indices" in p else len(c)) // 3 for _, p, c in self.pieces())


def moving(base):
    return [w["node"] for w in base["wheels"]] + base["doors"] + base["panels"]


def common(g, path, level, base, say):
    for thing in g.json.get("buffers", []) + g.json.get("images", []):
        if "uri" in thing:
            say(f"{path}: points outside itself ({thing['uri'][:60]})")
    count, most = g.triangles(), base["triangles_most"][level]
    if count > most:
        say(f"{path}: {count} triangles ({most} at most)")
    whole, tall = [], []
    for i, p, corners in g.pieces():
        if len(corners) > 65535:
            say(f"{path}: {g.nodes[i].get('name')} has {len(corners)} vertices in one piece (65,535 at most)")
        if not np.isfinite(corners).all():
            say(f"{path}: {g.nodes[i].get('name')} holds places that are no number")
        if not any(g.under(i, n) for n in ("mirror_l", "mirror_r")):
            whole.append(corners)
            if not g.under(i, "roof_unit"):
                tall.append(corners)
    if not whole:
        return say(f"{path}: has no mesh")
    whole, tall, near = np.concatenate(whole), np.concatenate(tall), RULES["tolerance_m"]
    slack = 1 if level in DETAILED else 3
    low, high = whole.min(0), whole.max(0)
    if abs(high[2] - low[2] - base["length_m"]) > near["length"] * slack:
        say(f"{path}: {high[2] - low[2]:.3f} m long, the {base['base']} is {base['length_m']}")
    if abs(high[2] + low[2]) > near["length"] * slack:
        say(f"{path}: its middle stands {(high[2] + low[2]) / 2:.3f} m off the origin along Z")
    if base["family"] in ("moto", "bicycle"):
        if high[0] - low[0] > base["width_m"] + near["width"]:
            say(f"{path}: {high[0] - low[0]:.3f} m wide, {base['width_m']} at most")
    else:
        if abs(high[0] - low[0] - base["width_m"]) > near["width"] * slack:
            say(f"{path}: {high[0] - low[0]:.3f} m wide without its mirrors, the {base['base']} is {base['width_m']}")
        if abs(tall.max(0)[1] - base["height_m"]) > near["height"] * slack:
            say(f"{path}: {tall.max(0)[1]:.3f} m tall, the {base['base']} is {base['height_m']}")
    if level in DETAILED and abs(low[1]) > 0.012:
        say(f"{path}: its lowest point is at y = {low[1]:.3f} m: the tyres stand on 0")


def detailed(g, path, level, base, say):
    names = moving(base) + ([] if base["family"] == "bicycle" else ["steering_wheel" if base["family"] != "moto" else "handlebar"])
    names += [d.replace("door", "glass", 1) for d in base["doors"] if d.startswith("door_") and "bus" not in d]
    names += ["wiper_l", "wiper_r", "mirror_l", "mirror_r"] if base["family"] in ("car", "bus", "truck") else []
    points = base["seats"] + ["enter_" + s[5:] for s in base["seats"] if s != "seat_rear_c"] + ["grip_l", "grip_r"]
    points += ["light_low_l", "light_low_r", "plate_front", "plate_rear"] if base["family"] in ("car", "bus", "truck") else ["light_low"] + (["plate_rear"] if base["family"] == "moto" else [])
    for name in names + points:
        if name not in g.at:
            say(f"{path}: lacks the node {name}")
    for name in names:
        if name in g.at:
            n = g.nodes[g.at[name]]
            if "matrix" in n or any(abs(v) > 1e-4 for v in n.get("rotation", [0, 0, 0, 1])[:3]) or any(abs(v - 1) > 1e-4 for v in n.get("scale", [1, 1, 1])):
                say(f"{path}: {name} is turned or scaled at rest: a moving part rests with neither")
    for w in base["wheels"]:
        if w["node"] in g.at and np.linalg.norm(g.place(w["node"]) - w["hub_m"]) > RULES["tolerance_m"]["hub"]:
            say(f"{path}: {w['node']} turns about {np.round(g.place(w['node']), 3).tolist()}, its hub is {w['hub_m']}")
    local = {}
    for i, _, corners in g.pieces():
        for name in base["doors"] + base["panels"]:
            if name in g.at and g.under(i, name):
                local.setdefault(name, []).append(corners - g.place(name))
    for name, parts in local.items():
        c = np.concatenate(parts)
        if name in ("door_fl", "door_fr", "door_rl", "door_rr") and c[:, 2].max() > 0.15:
            say(f"{path}: {name} must hang at its front edge ({c[:, 2].max():.2f} m of it lies ahead of its hinge)")
        if name == "hood" and c[:, 2].min() < -0.15:
            say(f"{path}: the hood must hang at its back edge")
        if name in ("trunk", "tailgate") and c[:, 2].max() > 0.15:
            say(f"{path}: {name} must hang at its front, upper edge")
    for d in base["doors"]:
        pane = d.replace("door", "glass", 1)
        if pane in g.at and d in g.at and not g.under(g.at[pane], d):
            say(f"{path}: {pane} must hang from {d}")
    if "light_low_l" in g.at and (g.place("light_low_l")[2] < 0 or g.place("light_low_l")[0] < 0):
        say(f"{path}: the left headlamp must be at +X, +Z: the vehicle looks to +Z and its left is +X")
    for s in base["seats"]:
        if s in g.at and base["family"] in ("car", "bus", "truck") and g.place(s)[1] + 0.84 > base["height_m"]:
            say(f"{path}: whoever sits at {s} goes through the roof (0.84 m over the hip point)")
    used = {g.json["materials"][p["material"]]["name"] if "material" in p else None for _, p, _ in g.pieces()}
    for name in sorted(used - MATERIALS, key=str):
        say(f"{path}: material {name!r} is not one of the contract's")
    for name in sorted(NEEDED_LAMPS[base["family"]] - used):
        say(f"{path}: has no {name}")
    if level == "near" and len(used) > 26:
        say(f"{path}: {len(used)} materials (26 at most)")


def fleet(g, path, level, base, say):
    pieces = list(g.pieces())
    if len(pieces) != 1:
        return say(f"{path}: is {len(pieces)} pieces: a fleet's level is one mesh of one material")
    at = pieces[0][1]["attributes"]
    missing = {"NORMAL", "TEXCOORD_0", "TEXCOORD_1", "COLOR_0"} - set(at)
    if missing or g.json.get("images"):
        return say(f"{path}: lacks {sorted(missing)}" if missing else f"{path}: carries a picture: a fleet's level has colours alone")
    corners, hinge, mark = pieces[0][2], g.read(at["TEXCOORD_0"]), g.read(at["TEXCOORD_1"])
    steered = mark[:, 1] < -0.5
    leaf = (base["family"] == "truck") & (np.abs(mark[:, 0] + 1.5708) < 0.01) & (mark[:, 1] == 2)  # a truck's rear doors
    plain = mark[~steered & ~leaf]
    if (np.abs(plain - np.round(plain)) > 1e-3).any() or (len(plain) and (plain.min() < 0 or plain[:, 0].max() > 13 or plain[:, 1].max() > 9)):
        return say(f"{path}: TEXCOORD_1 must hold a whole part (0 to 13) and a whole movement (0 to 9)")
    limb = np.where(steered, 1, np.round(mark[:, 1]))
    for h in np.unique(np.round(hinge[limb == 1], 3), axis=0):
        if min(np.hypot(h[0] - w["hub_m"][1], h[1] - w["hub_m"][2]) for w in base["wheels"]) > 0.02:
            say(f"{path}: a wheel turns about y, z = {h.tolist()}, where no axle is")
    opens = np.isin(limb, (2, 3)) & ~leaf
    if (opens & (corners[:, 0] > 0)).any():
        say(f"{path}: only the kerb side (-X) may carry the movements 2 and 3: the game opens all that carry them at once")
    if base["family"] == "car" and len(np.unique(np.round(hinge[opens], 2), axis=0)) > 1:
        say(f"{path}: only the front door of the kerb side may carry the movement 2")
    if level == "medium":
        tags = set(np.round(plain[:, 0]).astype(int))
        want = {"car": {2, 3, 4, 8, 9, 12}, "bus": {2, 3, 4, 5, 8, 9, 12}, "truck": {2, 3, 4, 8, 9, 12}, "moto": {2, 3, 8, 9}, "bicycle": set()}[base["family"]]
        for t in sorted(want - tags):
            say(f"{path}: has no {RULES['fleet_tags'][str(t)]} (part {t})")
        if not (limb == 1).any():
            say(f"{path}: its wheels do not turn (movement 1)")


def boarding(g, path, close, base, say):
    skins = g.json.get("skins", [])
    if len(skins) != 1 or [g.nodes[i].get("name") for i in skins[0]["joints"]] != BONES:
        return say(f"{path}: needs one skeleton with the 53 names of skeleton.json, in its order")
    clips = {a["name"]: a for a in g.json.get("animations", [])}
    for seat in base["seats"]:
        if seat == "seat_rear_c":
            continue
        for way in ("enter", "exit"):
            for body in "mfc" if base["family"] == "car" and seat != "seat_driver" else "mf":
                name = f"{way}_{seat[5:]}_{body}"
                if name not in clips:
                    say(f"{path}: lacks the movement {name}")
                    continue
                pelvis = [c for c in clips[name]["channels"] if g.nodes[c["target"]["node"]].get("name") == "pelvis" and c["target"]["path"] == "translation"]
                if not pelvis or close is None or seat not in close.at or "enter_" + seat[5:] not in close.at:
                    continue
                track = g.read(clips[name]["samplers"][pelvis[0]["sampler"]]["output"])
                sits, stands = (track[-1], track[0]) if way == "enter" else (track[0], track[-1])
                if np.linalg.norm(sits - close.place(seat)) > 0.015:
                    say(f"{path}: {name} sits {np.linalg.norm(sits - close.place(seat)) * 100:.0f} cm off {seat}")
                if np.hypot(*(stands - close.place("enter_" + seat[5:]))[[0, 2]]) > 0.15:
                    say(f"{path}: {name} stands away from enter_{seat[5:]}")


def main(folder):
    faults = []
    book = os.path.join(folder, "vehicles.json")
    if not os.path.exists(book):
        sys.exit(f"{book} does not exist")
    book = json.load(open(book, encoding="utf8"))
    for v in book["vehicles"]:
        if v.get("base") not in BASES:
            faults.append(f"{v.get('id')}: base must be one of {sorted(BASES)}")
            continue
        base, close = BASES[v["base"]], None
        for level in DETAILED + FLEET + ("boarding",):
            path = os.path.join(folder, "models", v["id"], level + ".glb")
            if not os.path.exists(path):
                faults.append(f"{path} does not exist")
                continue
            try:
                g = Glb(path)
                if level == "boarding":
                    boarding(g, path, close, base, faults.append)
                    continue
                close = g if level == "close" else close
                common(g, path, level, base, faults.append)
                (detailed if level in DETAILED else fleet)(g, path, level, base, faults.append)
            except Exception as fault:
                faults.append(f"{path}: cannot be read ({type(fault).__name__}: {fault})")
    for source in book.get("licences", []) or [{}]:
        if not all(source.get(k) for k in ("what", "source", "licence", "holder")):
            faults.append("vehicles.json: each licence needs what, source, licence and holder")
    print("\n".join(faults) or f"{len(book['vehicles'])} vehicles, no fault")
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main(sys.argv[1])
