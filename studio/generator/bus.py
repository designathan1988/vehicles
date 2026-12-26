"""Builds a bus or coach from its design in buses/. python bus.py NAME [build | fine | coarse] [close] [near] [fleet] [entry]"""
import paths
import importlib, json, os, pickle, struct, sys, time
import numpy as np
import bus_parts as B
import coachwork as C
import export as E
from bus_body import white
from fast import openness
from materials import LENS, MAP
from model import Model, box_uv
from thin import thin

OUT, WORK = paths.VEHICLES, paths.WORK


def wheels(m, d, near):
    for node, hub in d.WHEELS.items():
        s = 1 if hub[0] > 0 else -1
        turn = np.array([s, 1, s], float)  # half a turn on the right, so that words stay readable
        m.node(node, hub)
        for mat, parts in B.truck_wheel(d.SPECS[node[:7]], near).items():
            for p, n, t, uv in parts:
                m.add(node, mat, p * turn + hub, n * turn, t, uv)


def build(name, coarse):
    d = importlib.import_module("buses." + name)
    C.COARSE = int(coarse)
    m = Model()
    m.axes, m.turned = {}, {}
    d.dress(m, C.Hull(**d.HULL))
    m.tag = "wheels"
    wheels(m, d, coarse)
    for seat, (x, z) in d.ENTER.items():
        m.node("enter_" + seat, (x, 0, z))
    pickle.dump((m, dict(MAP)), open(WORK + name + ("_coarse" if coarse else "") + ".pkl", "wb"))
    print("coarse" if coarse else "fine", "triangles", m.triangles())


# close: how far a corner may move, and how much its lean counts, by material
CARE = dict(paint=(.00045, .008), livery=(.00045, .008), glass_front=(.0004, .010), glass_side=(.0004, .010), glass_lamp=(.0004, .010), gloss_black=(.0005, .006), chrome=(.0004, .004), plastic=(.0008, .005), rubber=(.0009, .002), leather=(.0010, .004), fabric=(.0010, .004),
            carpet=(.0015, .004), metal=(.0007, .003), rim=(.0004, .006), brake=(.0006, .004), lamp_low=(.0002, .010), lamp_high=(.0002, .010), lamp_drl=(.0003, .006), default=(.0006, .004))
HIDDEN = ("engine_bay", "under", "lining", "floor", "boxes")
MOVES = ("door_", "engine_lid", "luggage", "mirror_", "hatch_")
PICTURES = {"plate", "dash", "screen", "tyre", "sign"}


FEWER = dict(E.FEWER, carpet="plastic")  # near: 26 materials at most


def gather(m, near):
    raw = {}
    for q in m.pieces:
        real, tint = MAP.get(q["material"], (q["material"], LENS.get(q["material"], (1, 1, 1))))
        real = FEWER.get(real, real) if near else real
        uv = q["uv"] if q["uv"] is not None else box_uv(q["p"], q["n"])
        raw.setdefault((q["node"], real), {}).setdefault((q["tag"], tuple(tint), bool(q.get("mark"))), []).append((q["p"], q["n"], q["t"], uv))
    return raw


def merge(same):
    at = np.cumsum([0] + [len(p[0]) for p in same[:-1]])
    return tuple(np.concatenate([p[k] + (a if k == 2 else 0) for p, a in zip(same, at)]) for k in range(4))


def shade(groups, rays):
    """Openness at the corners: shut, and for what lies behind a door also with it away."""
    keys = list(groups)
    glassy = lambda k: k[1].startswith(("glass", "lamp", "sign", "screen", "dash"))
    moving = lambda k: k[0].startswith(MOVES)
    def soup(keep):
        v, t, at = [], [], 0
        for k in keys:
            if keep(k) and not glassy(k):
                v.append(groups[k][0]), t.append(groups[k][2] + at)
                at += len(groups[k][0])
        return np.concatenate(v), np.concatenate(t)
    road = np.array([[-9, -.002, -9], [9, -.002, -9], [9, -.002, 9], [-9, -.002, 9.0]])
    def with_road(v, t):
        return np.concatenate([v, road]), np.concatenate([t, np.array([[0, 2, 1], [0, 3, 2]]) + len(v)])
    whole, body = with_road(*soup(lambda k: True)), with_road(*soup(lambda k: not moving(k)))
    out = {}
    for k in keys:
        p, n = groups[k][0], groups[k][1]
        if glassy(k):
            out[k] = np.ones(len(p))
            continue
        shut = openness(p, n, *whole, rays, .42)
        free = openness(p, n, *(soup(lambda q: q[0] == k[0]) if moving(k) else body), rays, .42)
        out[k] = np.maximum(shut, free * .80)
    return out


def assemble(raw, trim):
    groups, tally = {}, {}
    for key, sets in raw.items():
        done = []
        for (tag, tint, mark), same in sets.items():
            p, n, t, uv = merge(same)
            if len(t) > 12 and not (key[1] in PICTURES - {"tyre"} or mark or tag == "stickers"):
                p, n, t, uv = trim(key, tag, p, n, t, uv)
            if len(t):
                done.append((p, n, t, uv, np.full(len(p), float(mark)), np.tile(np.array(tint, float), (len(p), 1))))
                tally[(tag, key[1])] = tally.get((tag, key[1]), 0) + len(t)
        if done:
            groups[key] = E.joined(done)
    return groups, tally


def lay(key, p, n):
    return white(p) if key[1] == "livery" else box_uv(p, n)


def finish(m, groups, name, level, rays):
    for k, q in groups.items():
        assert len(q[0]) < 65000, (k, len(q[0]))
    path = f"{OUT}models/{name}/{level}.glb"
    E.write(path, m, groups, shade(groups, rays), None, name)
    turn_back(path, m.turned)
    print(level, "MB", round(os.path.getsize(path) / 1e6, 2), "materials", len({k[1] for k in groups}), "pieces", len(groups))
    if level == "close":
        pickle.dump((m.nodes, {k: q[:3] for k, q in groups.items()}, m.axes), open(WORK + name + "_solid.pkl", "wb"))


def turn_back(path, turned):
    """Seats that look back: their empty nodes are turned."""
    raw = open(path, "rb").read()
    size = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20:20 + size])
    for node in j["nodes"]:
        if node["name"] in turned:
            a = np.radians(turned[node["name"]]) / 2
            node["rotation"] = [0.0, float(np.sin(a)), 0.0, round(float(np.cos(a)), 9) + 0.0]
    out = json.dumps(j, separators=(",", ":")).encode()
    out += b" " * (-len(out) % 4)
    rest = raw[20 + size:]
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 20 + len(out) + len(rest)) + struct.pack("<I4s", len(out), b"JSON") + out + rest)


def load(name, coarse):
    m, names = pickle.load(open(WORK + name + ("_coarse" if coarse else "") + ".pkl", "rb"))
    MAP.update(names)
    return m


def close(name, most=157000):
    m = load(name, False)
    raw, scale = gather(m, False), 1.0
    for _ in range(8):
        def trim(key, tag, p, n, t, uv):
            if key[1] == "tyre":
                return p, n, t, uv
            e, bend = CARE.get(key[1], CARE["default"])
            if tag in HIDDEN:
                e, bend = max(e * 2.5, .0018), min(bend, .003)
            if tag == "seats":  # there are dozens of them
                e, bend = max(e, .0014), min(bend, .003)
            p, n, t = thin(p, n, t, e * scale, bend)
            return p, n, t, lay(key, p, n)
        groups, tally = assemble(raw, trim)
        count = sum(tally.values())
        print("close triangles", count, "error x", round(scale, 2))
        if count <= most:
            break
        scale *= 1.35
    print(sorted(tally.items(), key=lambda x: -x[1])[:24])
    finish(m, groups, name, "close", 40)


# near: share of the allowed error by group of parts
SHARE = dict(skins=1.0, glazing=1.4, front=1.2, rear=1.2, doors=1.6, trims=2.0, mirrors=1.4, wipers=1.6, sign=2.0, lid=2.0, lining=3.0, floor=3.0, boxes=3.5, engine_bay=5.0, seats=2.6, rails=1.8, cockpit=2.6, ceiling=3.0, turnstile=2.6, under=4.0, roof=1.6, wheels=1.2, luggage=2.0)


def keep_near(q):
    """What still shows from twelve metres."""
    size = np.ptp(q["p"][np.unique(q["t"])], axis=0)
    if q["material"].startswith("lamp_") and not q["material"].endswith("_none"):
        return size.max() > .07 or q["material"] == "lamp_plate"
    if q["node"].startswith("needle") or q.get("mark"):
        return False
    if q["node"].startswith(("wiper", "steering")):
        return size.max() > .05
    if q["tag"] == "engine_bay" and q["material"] not in ("under_black", "engine_red", "metal_dark", "stop_red"):
        return size.max() > .3
    if q["material"] == "rubber" and q["tag"] != "under":
        return False
    return size.max() > .15


def near(name, most=19600):
    m = load(name, True)
    m.pieces = [q for q in m.pieces if len(q["t"]) and keep_near(q)]
    m.nodes = {k: v for k, v in m.nodes.items() if not k.startswith("needle")}
    raw = gather(m, True)
    lo, hi = .0004, .012
    for _ in range(10):
        e = (lo * hi) ** .5
        def trim(key, tag, p, n, t, uv):
            if key[1] == "tyre":
                return thin(p, n, t, e * 2, .004, uv=uv)
            k = SHARE.get(tag, 1.5)
            p, n, t = thin(p, n, t, e * k, .010 if k < 1.3 else .004, options=4 | 8)
            return p, n, t, lay(key, p, n)
        groups, tally = assemble(raw, trim)
        count = sum(tally.values())
        lo, hi = (lo, e) if count <= most else (e, hi)
        if most * .96 <= count <= most:
            break
    print("near triangles", count, "error mm", round(e * 1000, 2))
    by = {}
    for (tag, _), v in tally.items():
        by[tag] = by.get(tag, 0) + v
    print(sorted(by.items(), key=lambda x: -x[1]))
    finish(m, groups, name, "near", 24)


def fleet(name):
    from bus_fleet import Far
    d = importlib.import_module("buses." + name)
    C.COARSE = 1
    for level in ("medium", "far", "distant"):
        fl = Far()
        d.fleet(fl, C.Hull(**d.HULL), level)
        size = fl.save(f"{OUT}models/{name}/{level}.glb")
        print(level, fl.triangles(), size // 1024, "KB")


def entry(name):
    from book import round_
    d = importlib.import_module("buses." + name)
    nodes, _, axes = pickle.load(open(WORK + name + "_solid.pkl", "rb"))
    part = lambda node, moves, axis, **k: dict(node=node, moves=moves, axis=round_(axis), **k)
    parts = d.parts(part, nodes, axes) if hasattr(d, "parts") else []
    for n in d.DOORS:
        leaves = [k for k in nodes if k.startswith(n + "_")]
        parts.append(part(n, "group", (0, 1, 0), leaves=leaves, seconds=1.8))
        for k in leaves:  # inward about the outer edges, unless the design says otherwise
            axis, deg = getattr(d, "LEAVES", {}).get(k) or ((0, -1 if k.endswith("_f") else 1, 0), d.OPEN["leaf"])
            parts.append(part(k, "hinge", axis, open_deg=deg, seconds=1.8))
    if "engine_lid" in nodes:
        parts.append(part("engine_lid", "hinge", (1, 0, 0), open_deg=d.OPEN["engine_lid"], seconds=1.6))
    parts.append(part("steering_wheel", "steer", axes["steering_wheel"], ratio=16.0))
    parts += [part(w, "wheel", (1, 0, 0), steers=w[6] == "f") for w in d.WHEELS]
    parts += [part(w, "hinge", axes[w], open_deg=d.WIPE[w], seconds=1.0) for w in ("wiper_l", "wiper_r")]
    parts += [part(n, "hinge", -axes[n], open_deg=250, seconds=.4, at_full=f, only="close") for n, f in (("needle_speed", 200), ("needle_rpm", 8000)) if n in axes]
    f = WORK + name + "_boarding.json"
    times = json.load(open(f)) if os.path.exists(f) else {}
    if d.BASE != "bus":  # bases unknown to the kit tell their size and points themselves, see check_transport.py
        points = sorted(n for n in nodes if n.startswith(("seat_", "stand_", "enter_", "grip_", "light_low_", "plate_", "exhaust_")))
        extra = dict(size=d.SIZE, points=points, triangles_most=dict(close=160000, near=20000, medium=3000, far=600, distant=200),  # what the kit allows a bus
                     licences=[dict(what=f"vehicle model {name} and its movements", source="made for this delivery by the generator in studio/generator (bus.py)", licence="owned by the client", holder="the client")])
    else:
        extra = {}
    e = dict(id=name, base=d.BASE, name=d.NAME, brand=d.BRAND, parts=parts, boarding=times, cabin_box=d.CABIN_BOX, **d.LOOKS, **extra)
    json.dump(e, open(f"{OUT}models/{name}/entry.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print("entry", len(parts), "parts,", len(times), "movements")


if __name__ == "__main__":
    t = time.time()
    name, steps = sys.argv[1], sys.argv[2:] or ["build", "close", "near", "fleet", "entry"]
    os.makedirs(f"{OUT}models/{name}", exist_ok=True)
    for s in steps:
        if s in ("build", "fine", "coarse"):
            for k in ((False, True) if s == "build" else (s == "coarse",)):
                build(name, k)
        else:
            dict(close=close, near=near, fleet=fleet, entry=entry)[s](name)
        print(s, round(time.time() - t, 1), "s")
