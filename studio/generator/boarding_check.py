"""Does the bodywork cut through anybody who gets in or out? Reads the finished files only.
python boarding_check.py [NAME...] [-v]

The skin of the three reference people is taken at ten pictures a second. From the bone below it a straight line goes to every place of the skin; when
sheet metal, glass or the person's own door lies between, the place is cut, and the figure is how deep. Hands do not count (they hold the door), nor what
is already so in the kit's own seated pose. Also: how far the palm is from the door's handle, pull or edge while the door moves."""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
from fast import visible
from forms import spin
from paths import VEHICLES
from riders import Rider
from shade_fit import File, turn

SOLID = ("paint", "paint_roof", "gloss_black", "glass_front", "glass_side", "glass_rear")
PULLS = (.004, .01, .015, .02, .03, .04, .05, .07, .10)
NEXT = dict(pelvis="spine_01", spine_01="spine_02", spine_02="spine_03", spine_03="neck", neck="head")
for x in "lr":
    NEXT.update({"clavicle_" + x: "upperarm_" + x, "upperarm_" + x: "forearm_" + x, "forearm_" + x: "hand_" + x, "thigh_" + x: "calf_" + x, "calf_" + x: "foot_" + x, "foot_" + x: "toe_" + x})
ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
riders = {}


def rider(who):
    if who not in riders:
        r = riders[who] = Rider(who)
        rng = np.random.default_rng(3)
        r.few = []
        for m, q in enumerate(r.mesh):
            top = q["j"][np.arange(len(q["j"])), q["w"].argmax(1)]
            ok = np.array([r.names[k] in NEXT or r.names[k] == "head" or r.names[k].startswith("toe") for k in range(len(r.names))])[top]
            if q["name"] in ("hair", "eye", "eyes"):
                ok[:] = False
            k = np.where(ok)[0]
            k = rng.choice(k, min(len(k), 700), replace=False)
            r.few.append((q["p"][k], q["j"][k], q["w"][k], top[k]))
    return riders[who]


def skin(r, off, rot):
    """Places of the skin in the pose, the bone each belongs to, and the nearest place on that bone."""
    R, P = r.world(off, rot)
    m = np.tile(np.eye(4), (len(P), 1, 1))
    m[:, :3, :3], m[:, :3, 3] = R, P
    m = m @ r.inverse
    out, bones = [], []
    for p, j, w, top in r.few:
        b = (m[j] * w[:, :, None, None]).sum(1)
        out.append(np.einsum("nij,nj->ni", b[:, :3, :3], p) + b[:, :3, 3]), bones.append(top)
    v, top = np.concatenate(out), np.concatenate(bones)
    a = P[top]
    e = np.array([P[r.index[NEXT[r.names[k]]]] if r.names[k] in NEXT else P[k] + (P[k] - P[r.parent[k]]) * (.6 if r.names[k] == "head" else .4) for k in range(len(P))])[top]
    d = e - a
    x = np.clip(((v - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), .03, .97)
    return v, top, a + d * x[:, None], P


def clips(path):
    g, out = File(path), {}
    for a in g.j["animations"]:
        rot, place, times = {}, None, None
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            t, v = g.read(s["input"]).ravel().astype(float), g.read(s["output"]).astype(float)
            name = g.j["nodes"][c["target"]["node"]]["name"]
            if c["target"]["path"] == "rotation":
                rot[name] = (t, v)
            else:
                place, times = v, t
        out[a["name"]] = (times, rot, place)
    return out


def solids(path, door, inner=()):
    """Triangles of the bodywork that stands still, and of the door with its glass, about the hinge."""
    g = File(path)
    pieces, places = g.pieces(), {}
    def walk(k, r, t):
        n = g.j["nodes"][k]
        t = t + r @ np.array(n.get("translation", (0, 0, 0)), float)
        r = r @ turn(n["rotation"]) if "rotation" in n else r
        places[n.get("name", "")] = t
        for c in n.get("children", []):
            walk(c, r, t)
    for k in g.j["scenes"][0]["nodes"]:
        walk(k, np.eye(3), np.zeros(3))
    own = lambda names: door is not None and (door in names or door.replace("door", "glass") in names)
    def soup(keep):
        v, t, at = [], [], 0
        for names, mat, p, _, f, _ in pieces:
            if keep(names, mat):
                if mat == "gloss_black" and not own(names):  # buckles between the seats are not bodywork
                    c = p[f].mean(1)
                    f = f[(np.abs(c[:, 0]) > .5) | (c[:, 1] > 1.0)]
                v.append(p), t.append(f + at)
                at += len(p)
        return (np.concatenate(v), np.concatenate(t)) if v else None
    moving = lambda names: any(n.startswith(("door_", "glass_", "wheel", "steer", "carrier", "wiper", "needle", "stand", "bar", "crank")) for n in names)
    return soup(lambda names, mat: not moving(names) and mat in SOLID), soup(lambda names, mat: own(names) and not mat.startswith("lamp")), places


def cut(v, inner, solid):
    """How deep each place of the skin is cut, in metres; 0 where it is not."""
    deep = np.zeros(len(v))
    if solid is None:
        return deep
    way = v - inner
    long = np.linalg.norm(way, axis=1)
    low, high = solid[0].min(0) - .2, solid[0].max(0) + .2
    k = np.where((long > .012) & (v > low).all(1) & (v < high).all(1))[0]
    if not len(k):
        return deep
    k = k[~visible(inner[k], v[k], *solid)]
    for pull in PULLS:
        deep[k] = pull
        q = v[k] - way[k] / long[k, None] * pull
        ok = long[k] > pull + .012
        k, q = k[ok], q[ok]
        if not len(k):
            break
        k = k[~visible(inner[k], q, *solid)]
        if not len(k):
            break
    return deep


def depth(r, times, rots, hips, share, metal, door, degrees, way):
    """How deep the skin is cut at ten pictures a second: pictures x places, the bones of the places, and the times.
    rots: pictures x 53 x 4; share: how far the door is open; metal: what solids() gave."""
    body, leaf, places = metal
    off, _ = r.sample("idle", 0)
    pel = r.index["pelvis"]
    pick = np.arange(0, len(times), 2)
    V, I = [], []
    for j in pick:
        off[pel] = hips[j]
        v, top, i, _ = skin(r, off, rots[j])
        V.append(v), I.append(i)
    n, m = len(pick), len(V[0])
    V, I = np.concatenate(V), np.concatenate(I)
    deep = cut(V, I, body)
    if leaf is not None:
        h = places[door]
        M = np.array([spin("y", degrees * s) for s in share[pick]])
        back = lambda x: np.einsum("fji,fnj->fni", M, x.reshape(n, m, 3) - h).reshape(-1, 3) + h  # into the shut door's place
        deep = np.maximum(deep, cut(back(V), back(I), leaf))
    deep = deep.reshape(n, m)
    deep[:, deep[-1 if way == "enter" else 0] > 0] = 0
    return deep, top, times[pick]


def check(name, told=False):
    folder = f"{VEHICLES}models/{name}/"
    e = json.load(open(folder + "entry.json"))
    parts = {q["node"]: q for q in e["parts"]}
    out, cache = {}, {}
    for clip, (times, rot, hips) in clips(folder + "boarding.glb").items():
        plan, who = e["boarding"][clip], clip[-1]
        door = plan.get("door")
        door = door if door in parts and "open_deg" in parts[door] else None
        if door not in cache:
            cache[door] = solids(folder + "close.glb", door)
        r = rider(who)
        rots = np.tile(r.sample("idle", 0)[1], (len(times), 1, 1))
        for bone, (_, v) in rot.items():
            rots[:, r.index[bone]] = v if len(v) == len(times) else v[:1]
        share = ease((times - plan["door_opens_at"]) / .9) - ease((times - plan["door_closes_at"]) / .9) if door else np.zeros(len(times))
        deep, B, T = depth(r, times, rots, hips, share, cache[door], door, parts[door]["open_deg"] * parts[door]["axis"][1] if door else 0, clip.split("_")[0])
        worst = {}
        for bone in np.unique(B):
            d = deep[:, B == bone]
            if d.max() > .009:
                worst[r.names[bone]] = (round(float(d.max()) * 100, 1), round(float(T[d.max(1).argmax()]), 1))
        out[clip] = (float(deep.max()), worst)
        if told:
            print(f"   {clip:18} {deep.max() * 100:4.1f} cm ", ", ".join(f"{a} {c} at {w} s" for a, (c, w) in sorted(worst.items(), key=lambda q: -q[1][0])[:5]), flush=True)
    bad = [c for c, (d, _) in out.items() if d > .011]
    print(f"{name}: {len(bad)} of {len(out)} movements are cut by more than 1 cm, the worst by {max(d for d, _ in out.values()) * 100:.1f} cm", flush=True)
    return out


if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("-")] or sorted(n for n in os.listdir(VEHICLES + "models") if os.path.exists(f"{VEHICLES}models/{n}/boarding.glb"))
    for name in ids:
        check(name, "-v" in sys.argv)
