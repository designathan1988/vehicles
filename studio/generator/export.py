"""From the built model to close.glb and near.glb. python export.py [body] [close] [near]"""
import paths
import importlib, os, pickle, sys, time
import numpy as np
from fast import openness
from glb import Glb
from materials import LAMP, LENS, MAP, TABLE
from model import box_uv, weld
from thin import thin

OUT = paths.VEHICLES
WORK = paths.WORK
PICTURES = {"dash", "screen", "plate", "tyre", "sign", "livery"}
# close: how far a corner may move, and how much its lean counts, by material
CARE = dict(paint=(.00030, .012), glass_front=(.0004, .010), glass_side=(.0004, .010), glass_lamp=(.0004, .010), gloss_black=(.0007, .004), chrome=(.0005, .003), plastic=(.0009, .004), rubber=(.0010, .0015), leather=(.0008, .008), fabric=(.0008, .008),
            carpet=(.0015, .004), metal=(.0008, .002), rim=(.0004, .005), brake=(.0006, .004), lamp_low=(.00015, .012), lamp_high=(.00015, .012), lamp_drl=(.0003, .006), default=(.0006, .004))
# seen only through an open door or lid, or from below
HIDDEN = ("out.edge", "cabin.shell", "cabin.load_bay", "under.housings", "under.pan", "under.suspension", "under.bay", "cabin.floor")
FEWER = dict(chrome="metal", brake="metal", rubber="plastic", mirror="metal", lamp_fog="gloss_black", lamp_position="lamp_drl")


def fold(model):
    """{(node, contract material): (p, n, t, uv, mark, colour)}"""
    groups = {}
    for q in model.pieces:
        name = q["material"]
        real, tint = MAP.get(name, (name, LENS.get(name, (1, 1, 1))))
        uv = q["uv"] if q["uv"] is not None else box_uv(q["p"], q["n"])
        groups.setdefault((q["node"], real), []).append((q["p"], q["n"], q["t"], uv, np.full(len(q["p"]), q.get("mark", 0.0)), np.tile(np.array(tint, float), (len(q["p"]), 1)), q.get("tag", "")))
    return groups


def joined(parts):
    at = np.cumsum([0] + [len(q[0]) for q in parts[:-1]])
    return [np.concatenate([q[k] + (a if k == 2 else 0) for q, a in zip(parts, at)]) for k in range(6)]


def wheels(design, model, style, near=False):
    """The wheels, turning parts in their nodes and calipers in the hub carriers."""
    if hasattr(design, "wheels"):  # a design with wheels of its own (twin tyres...)
        return design.wheels(model, style, near)
    import wheels as w
    w.BARREL_IN = bool(getattr(design, "WHOLE", 0))
    turning, fixed = w.wheel(design.TYRE, style, near)
    for node, hub in design.WHEELS.items():
        s = np.sign(hub[0])
        turn = np.array([1.0, 1, 1]) if s > 0 else np.array([-1.0, 1, -1])  # half a turn, so that words stay readable
        model.node(node, hub)
        for mat, q in turning.items():
            if near and mat in ("rubber", "metal"):
                continue
            model.add(node, mat, q[0] * turn + hub, q[1] * turn, q[2], q[3])
        if near:
            continue
        carrier = model.node(node.replace("wheel", "carrier"), hub)
        for mat, q in fixed.items():
            flip = np.array([s, 1, 1])
            model.add(carrier, mat, q[0] * flip + hub, q[1] * flip, q[2] if s > 0 else q[2][:, ::-1])


def points(design, model):
    """The empty nodes the game asks for."""
    d = design
    for seat, (x, z) in d.ENTER.items():
        model.node("enter_" + seat, (x, 0, z))
    model.node("cargo", (0, d.BAY[0], (d.BAY[1] + d.BAY[2]) / 2))
    model.node("needle_speed_zero", (0, 0, 0)) if False else None


def occlusion(solid, shut, opened):
    """solid: all pieces shut. Openings count three quarters when their doors are away."""
    return np.maximum(shut, opened * .80)


def shade(groups, rays=40):
    keys = list(groups)
    glassy = lambda k: k[1].startswith(("glass", "lamp"))
    moving = lambda k: k[0].startswith(("door_", "glass_", "hood", "tailgate", "trunk", "mirror_", "cargo_"))
    def soup(keep):
        v, t, at = [], [], 0
        for k in keys:
            if keep(k) and not glassy(k):
                v.append(groups[k][0]), t.append(groups[k][2] + at)
                at += len(groups[k][0])
        return np.concatenate(v), np.concatenate(t)
    all_v, all_t = soup(lambda k: True)
    body_v, body_t = soup(lambda k: not moving(k))
    ground = np.array([[-6, -.002, -6], [6, -.002, -6], [6, -.002, 6], [-6, -.002, 6.0]])
    quad = np.array([[0, 2, 1], [0, 3, 2]])
    all_t, all_v = np.concatenate([all_t, quad + len(all_v)]), np.concatenate([all_v, ground])
    body_t, body_v = np.concatenate([body_t, quad + len(body_v)]), np.concatenate([body_v, ground])
    out = {}
    for k in keys:
        p, n = groups[k][0], groups[k][1]
        if glassy(k):
            out[k] = np.ones(len(p))
            continue
        shut = openness(p, n, all_v, all_t, rays, .38)
        if moving(k):
            v, t, at = [], [], 0
            for q in keys:
                if q[0] == k[0] and not glassy(q):
                    v.append(groups[q][0]), t.append(groups[q][2] + at)
                    at += len(groups[q][0])
            free = openness(p, n, np.concatenate(v), np.concatenate(t), rays, .30)
        else:
            free = openness(p, n, body_v, body_t, rays, .38)
        out[k] = np.maximum(shut, free * .80)
    return out


def write(path, model, groups, ao, design, name):
    g = Glb()
    ids = {}
    def place(node):
        if node in ids:
            return ids[node]
        at, parent = model.nodes[node]
        up = place(parent) if parent else None
        base = model.nodes[parent][0] if parent else np.zeros(3)
        prims = []
        for (nd, mat), q in groups.items():
            if nd != node or not len(q[2]):
                continue
            p, n, t, uv, mark, tint = q
            colour = np.uint8(np.clip(np.round(np.concatenate([np.clip(tint, 0, 1) ** (1 / 1.0), ao[(nd, mat)][:, None]], 1) * 255), 0, 255))
            uv2 = np.column_stack([mark, np.zeros(len(mark))])
            look = plain_look(mat)
            prims.append(g.primitive(mat, p - at, n, t, uv, uv2 if mark.any() or mat in ("leather", "carpet") else None, colour, look))
        ids[node] = g.node(node, at - base, up, prims or None)
        return ids[node]
    for node in model.nodes:
        place(node)
    g.j["asset"]["extras"] = dict(vehicle=name)
    return g.save(path)


def plain_look(mat):
    """What a viewer without our shaders shows."""
    if mat in LAMP:
        return dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.12))
    e = TABLE.get(mat, {})
    look = dict(pbrMetallicRoughness=dict(baseColorFactor=[*e.get("color", (1, 1, 1)), 1], metallicFactor=float(e.get("metallic", 0)), roughnessFactor=float(e.get("roughness", .6))))
    if mat == "paint":
        look["pbrMetallicRoughness"]["baseColorFactor"] = [.30, .012, .012, 1]
    if mat.startswith("glass"):
        look["pbrMetallicRoughness"]["baseColorFactor"] = [*[c * .1 for c in e["tint"]], 1 - e["through"]]
        look.update(alphaMode="BLEND", doubleSided=True)
    return look


def close(b, design, name):
    m = b.model
    wheels(design, m, design.RIM)
    points(design, m)
    groups = {}
    before = after = 0
    spent = {}
    for key, parts in fold(m).items():
        done = []
        for part in parts:
            p, n, t, uv, mark, tint, was = part
            before += len(t)
            skin = key[1] == "paint" and was in ("out.skins", "out.doors", "out.hood_and_gate")  # already as light as its reflections allow
            if key[1] not in PICTURES and len(t) > 24 and not mark.any() and not skin:
                e, bend = CARE.get(key[1], CARE["default"])
                if was in HIDDEN:
                    e, bend = max(e * 2.8, .0018), min(bend, .002)
                if was.startswith("under."):
                    e, bend = max(e, .0030), min(bend, .0015)
                if was == "out.bumpers":  # large dull panels that show every dent
                    e, bend = .0005, .020
                if key[0].startswith(("wheel", "carrier")):  # round things, looked at from very near
                    e, bend = .00022, .008
                e *= getattr(design, "FINE", 1.0) if not key[0].startswith("wheel") else 1.0  # a long car spends its triangles more thinly
                p, n, t = thin(p, n, t, e, bend)
                uv, mark, tint = box_uv(p, n), np.zeros(len(p)), np.tile(tint[0], (len(p), 1))
            after += len(t)
            spent[(was, key[1])] = spent.get((was, key[1]), 0) + len(t)
            done.append((p, n, t, uv, mark, tint))
        groups[key] = joined(done)
    print("triangles", before, "->", after)
    print("most:", sorted(spent.items(), key=lambda x: -x[1])[:30])
    ao = shade(groups)
    size = write(f"{OUT}models/{name}/close.glb", m, groups, ao, design, name)
    print("close.glb", round(size / 1e6, 2), "MB")
    pickle.dump(m.places, open(WORK + name + "_places.pkl", "wb"))
    pickle.dump((m.nodes, groups, ao, getattr(m, "axes", {})), open(WORK + name + "_close.pkl", "wb"))


# near: the same vehicle for 12 to 95 metres
ODD = ("lamp_turn_none", "lamp_brake_none", "lamp_blue_none", "bottle")
# share of the allowed error by group of parts; None leaves the group out
NEAR_SHARE = {"out.skins": 1.0, "out.doors": 1.0, "out.glazing": 1.0, "out.hood_and_gate": 1.0, "out.nose": 1.1, "out.tail": 1.1, "out.trim": 1.6, "out.mirrors": 1.4, "out.wipers": 2.0, "out.edge": 3.2, "out.under_hood": 5.0, "under.housings": 5.0, "under.pan": 7.0,
              "under.suspension": None, "under.bay": 6.0, "cabin.shell": 3.0, "cabin.floor": 5.0, "cabin.dash": 2.6, "cabin.wheel": 2.4, "cabin.console": 4.0, "cabin.seat": 3.0, "cabin.bench": 3.6, "cabin.door_cards": 3.2, "cabin.roof_things": 4.0, "cabin.belts": None, "cabin.load_bay": 5.0, "wheels": 1.3}


def near(b, design, name, most=14800):
    m = b.model
    share, fewer = {**NEAR_SHARE, **getattr(design, "NEAR_SHARE", {})}, {**FEWER, **getattr(design, "FEWER_NEAR", {})}
    m.pieces = [q for q in m.pieces if not q.get("mark") and share.get(q["tag"], 1) is not None and keep_near(q)]
    m.tag = "wheels"
    wheels(design, m, design.RIM, near=True)
    points(design, m)
    m.nodes = {k: v for k, v in m.nodes.items() if not k.startswith(("needle", "carrier"))}
    raw = {}
    for q in m.pieces:
        real, tint = MAP.get(q["material"], (q["material"], LENS.get(q["material"], (1, 1, 1))))
        real = fewer.get(real, real)
        uv = q["uv"] if q["uv"] is not None else box_uv(q["p"], q["n"])
        raw.setdefault((q["node"], real), {}).setdefault((q["tag"], tuple(tint)), []).append((q["p"], q["n"], q["t"], uv))
    lo, hi = .0004, .006
    for _ in range(10):
        e = (lo * hi) ** .5
        groups, count, tally = {}, 0, {}
        for key, sets in raw.items():
            done = []
            for (tag, tint), same in sets.items():
                at = np.cumsum([0] + [len(p[0]) for p in same[:-1]])
                p, n, t, uv = np.concatenate([p[0] for p in same]), np.concatenate([p[1] for p in same]), np.concatenate([p[2] + a for p, a in zip(same, at)]), np.concatenate([p[3] for p in same])
                k = share.get(tag, 1.5)
                if key[1] == "tyre":
                    p, n, t, uv = thin(p, n, t, e * 2.0, .004, uv=uv, options=4)
                elif key[1] not in PICTURES and len(t) > 12:
                    whole = p, n, t
                    p, n, t = thin(p, n, t, e * k, .012 if k < 1.2 else .004, options=4 | 8)
                    if not len(t) and key[1].startswith("lamp_"):  # a lamp never goes, however small
                        p, n, t = whole
                    uv = box_uv(p, n)
                if len(t):
                    done.append((p, n, t, uv, np.zeros(len(p)), np.tile(np.array(tint, float), (len(p), 1))))
                    count += len(t)
                    tally[tag] = tally.get(tag, 0) + len(t)
            if done:
                groups[key] = joined(done)
        lo, hi = (lo, e) if count <= most else (e, hi)
        if most * .97 <= count <= most:
            break
    print("near triangles", count, "error mm", round(e * 1000, 2), "materials", len({k[1] for k in groups}), "pieces", len(groups))
    print(sorted(tally.items(), key=lambda x: -x[1]))
    ao = shade(groups, 24)
    size = write(f"{OUT}models/{name}/near.glb", m, groups, ao, design, name)
    print("near.glb", round(size / 1e6, 2), "MB")
    pickle.dump((m.nodes, groups, ao), open(WORK + name + "_near.pkl", "wb"))


def keep_near(q):
    """What still shows from twelve metres."""
    p = q["p"][np.unique(q["t"])]
    size = np.ptp(p, axis=0)
    if q["material"].startswith(("lamp_", "livery", "sign")) and q["material"] not in ODD:
        return True
    if q["material"] in ODD or q["node"].startswith(("needle", "carrier")):
        return False
    if q["node"] in ("wiper_l", "wiper_r", "mirror_l", "mirror_r", "steering_wheel"):
        return size.max() > .05
    if q["material"] == "rubber":
        return False
    if q["tag"] == "out.skins":
        return True
    return size.max() > .16 or (size.max() > .09 and q["material"] in ("chrome", "gloss_black", "plate"))


if __name__ == "__main__":
    t0 = time.time()
    args = [a for a in sys.argv[1:] if a not in ("close", "near")]
    which = [a for a in sys.argv[1:] if a in ("close", "near")] or ["close", "near"]
    body = args[0] if args else "caure_lume"
    design = importlib.import_module("bodies." + body)
    for step in which:
        class B:
            model = pickle.load(open(WORK + body + ("_coarse" if step == "near" else "") + ".pkl", "rb"))
        (close if step == "close" else near)(B, design, body)
    print(round(time.time() - t0, 1), "s")
