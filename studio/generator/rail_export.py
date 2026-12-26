"""close.glb, near.glb and entry.json of a vehicle on rails, from what rail_build.py put together."""
import paths
import json, os, pickle
import numpy as np
import signs
from export import PICTURES, joined, plain_look
from fast import openness
from glb import Glb
from materials import LENS, MAP
from model import box_uv, weld
from thin import thin

OUT, WORK = paths.VEHICLES, paths.WORK
MOST = dict(close=120000, near=15000)
FEWER = dict(brake="metal", chrome="metal", mirror="metal", carpet="rubber", lamp_high="lamp_low", lamp_position="lamp_drl")
OURS = [dict(what="metro, train and tram: models, made by the generator in studio/generator (rail_*.py)", source="made for this delivery", licence="owned by the client", holder="the client")]


def fold(model, near):
    groups = {}
    for q in model.pieces:
        real, tint = MAP.get(q["material"], (q["material"], LENS.get(q["material"], (1, 1, 1))))
        if near:
            real = FEWER.get(real, real)
        p, n, t, uv = q["p"], q["n"], q["t"], q["uv"]
        if uv is None:
            uv = np.tile(signs.WHITE, (len(p), 1)) if real == "livery" else box_uv(p, n)
        groups.setdefault((q["node"], real), []).append((p, n, t, uv, np.zeros(len(p)), np.tile(np.array(tint, float), (len(p), 1))))
    return {k: list(joined(v)) for k, v in groups.items()}


def under(model, node):
    """The part of a node that moves away from the body, or None."""
    while node is not None:
        if node.startswith(("door_", "bogie_", "wheel_", "pantograph", "wiper", "gangway", "coupler_unit")):
            return node
        node = model.nodes[node][1]
    return None


def shade(model, groups, rays):
    """Openness of every corner. The insides are lit by their own lamps, so they never go quite dark."""
    glassy = lambda k: k[1].startswith(("glass", "lamp"))
    v, t, at = [], [], 0
    for k, q in groups.items():
        if not glassy(k):
            v.append(q[0]), t.append(q[2] + at)
            at += len(q[0])
    v, t = np.concatenate(v), np.concatenate(t)
    reach = 12.0
    v = np.concatenate([v, [[-reach, -.002, -reach], [reach, -.002, -reach], [reach, -.002, reach], [-reach, -.002, reach]]])
    n = len(v)
    t = np.concatenate([t, [[n - 4, n - 2, n - 3], [n - 4, n - 1, n - 2]]])
    out = {}
    for k, q in groups.items():
        out[k] = np.ones(len(q[0])) if glassy(k) else openness(q[0], q[1], v, t, rays, .45)
        if k[0].startswith("door_"):  # a leaf that has left its doorway is not dark at its edges
            out[k] = np.maximum(out[k], .55)
    return out


def write(path, model, groups, ao, name):
    g, ids, turns = Glb(), {}, getattr(model, "turns", {})
    def place(node):
        if node in ids:
            return ids[node]
        at, parent = model.nodes[node]
        above = place(parent) if parent else None
        base = model.nodes[parent][0] if parent else np.zeros(3)
        prims = []
        for (nd, mat), (p, n, t, uv, mark, tint) in groups.items():
            if nd == node and len(t):
                colour = np.uint8(np.clip(np.round(np.concatenate([np.clip(tint, 0, 1), ao[(nd, mat)][:, None]], 1) * 255), 0, 255))
                look = plain_look(mat)
                prims.append(g.primitive(mat, p - at, n, t, uv, np.zeros((len(p), 2)) if mat in ("leather", "carpet") else None, colour, look))
        ids[node] = g.node(node, at - base, above, prims or None)
        if node in turns:
            a = np.radians(turns[node]) / 2
            g.j["nodes"][ids[node]]["rotation"] = [0.0, float(np.sin(a)), 0.0, float(np.cos(a))]
        return ids[node]
    for node in model.nodes:
        place(node)
    g.j["asset"]["extras"] = dict(vehicle=name)
    return g.save(path)


def squeeze(model, step):
    """Takes corners away where they show least, only as far as the level's limit asks."""
    most = dict(close=118500, near=14800)[step]
    errors = (.0007, .0010, .0014, .0020, .0028) if step == "close" else (.004, .006, .008, .011, .015, .020, .028)
    first = list(model.pieces)
    for e in (0,) + errors:
        if e:
            model.pieces = [q if q["uv"] is not None or len(q["t"]) < 30 or q["material"].startswith("lamp") or q["material"] in ("paint", "gloss_black") and step == "close" else dict(q, **dict(zip("pnt", thin(q["p"], q["n"], q["t"], e, e * (4 if step == "close" else 1.5), options=4 if step == "close" else 12)))) for q in first]
        if model.triangles() <= most:
            break
    if e:
        print("squeezed by", e * 1000, "mm")


def level(car, name, step):
    m = car.m
    squeeze(m, step)
    groups = fold(m, step == "near")
    for k, q in groups.items():
        p, n, t, uv = weld(q[0], q[1], q[2], q[3])[:4] if k[1] not in PICTURES and len({tuple(c) for c in q[5][:: max(1, len(q[5]) // 50)]}) < 2 and (q[5] == q[5][0]).all() else (*q[:3], q[3])
        if len(p) != len(q[0]):
            groups[k] = [p, n, t, uv, np.zeros(len(p)), np.tile(q[5][0], (len(p), 1))]
        q = groups[k]
        lean = np.linalg.norm(q[1], axis=1, keepdims=True)
        q[1] = np.where(lean > 1e-6, q[1] / np.maximum(lean, 1e-9), [0, 1.0, 0])
    count = sum(len(q[2]) for q in groups.values())
    print(name, step, "triangles", count, "of", MOST[step], "| materials", len({k[1] for k in groups}), "| pieces", len(groups))
    ao = shade(m, groups, 40 if step == "close" else 24)
    size = write(f"{OUT}models/{name}/{step}.glb", m, groups, ao, name)
    print(f"{step}.glb", round(size / 1e6, 2), "MB")
    pickle.dump((m.nodes, groups, ao), open(WORK + f"{name}_{step}.pkl", "wb"))


def entry(car, name):
    d = car.d
    outside = [n for n in car.m.nodes if n.startswith(("gangway_f", "gangway_r", "coupler_unit")) or n == "pantograph"] + list(getattr(d, "OUTSIDE", []))
    e = dict(id=name, base=d.BASE, name=d.NAME, brand=d.BRAND, size=dict(d.SIZE, outside=outside), rail=dict(gauge_m=1.435, pitch_m=getattr(d, "PITCH", 18.0), floor_m=d.FLOOR, platform_m=d.PLATFORM, **getattr(d, "RAIL", {})),
             parts=car.parts, points=car.points, boarding={}, **d.LOOKS, licences=OURS)
    os.makedirs(f"{OUT}models/{name}", exist_ok=True)
    json.dump(e, open(f"{OUT}models/{name}/entry.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
