"""From a built aircraft to close.glb and near.glb, and the pieces of its three fleet levels."""
from aero import *
from export import plain_look, write
from fast import openness
from fleet import Fleet, quad as fleet_quad

OUT = paths.VEHICLES + "models/"
FEWER = dict(chrome="metal", brake="metal", rubber="plastic", mirror="metal", lamp_fog="gloss_black", lamp_position="lamp_drl", steel="metal")
CARE = dict(paint=(.0008, .02), livery=(.0008, .02), glass_front=(.0006, .01), glass_side=(.0008, .01), glass_lamp=(.0005, .008), leather=(.0012, .006), fabric=(.0014, .006), carpet=(.002, .004), plastic=(.0012, .004), rubber=(.0010, .003), metal=(.0009, .004))


def gather(m, near):
    """{(node, material): {(tag, tint): [pieces]}}"""
    raw = {}
    for q in m.pieces:
        real = FEWER.get(q["material"], q["material"]) if near else q["material"]
        uv = q["uv"] if q["uv"] is not None else box_uv(q["p"], q["n"])
        raw.setdefault((q["node"], real), {}).setdefault((q["tag"], q["tint"], bool(q["keep"]), float(q["mark"])), []).append((q["p"], q["n"], q["t"], uv))
    return raw


def thinned(raw, care, options):
    groups, count, tally = {}, 0, {}
    for key, sets in raw.items():
        done = []
        for (tag, tint, keep, mark_), same in sets.items():
            at = np.cumsum([0] + [len(q[0]) for q in same[:-1]])
            p, n, t, uv = np.concatenate([q[0] for q in same]), np.concatenate([q[1] for q in same]), np.concatenate([q[2] + a for q, a in zip(same, at)]), np.concatenate([q[3] for q in same])
            if not keep and len(t) > 12:
                flat = key[1] == "livery" or (mark_ and key[1].startswith("lamp")) or mark_ == 1 and key[1] == "screen"
                was = uv[0]
                if mark_ and key[1] in ("leather", "carpet"):
                    pass  # seams carry their own way
                else:
                    p, n, t = thin(p, n, t, *care(key[1], tag), options=options)
                    uv = np.tile(was, (len(p), 1)) if flat else box_uv(p, n)
            if len(t):
                done.append((p, n, t, uv, np.full(len(p), mark_), np.tile(np.array(tint, float), (len(p), 1))))
                count += len(t)
                tally[tag] = tally.get(tag, 0) + len(t)
        if done:
            at = np.cumsum([0] + [len(q[0]) for q in done[:-1]])
            groups[key] = [np.concatenate([q[k] + (a if k == 2 else 0) for q, a in zip(done, at)]) for k in range(6)]
    return groups, count, sorted(tally.items(), key=lambda x: -x[1])


def shade(m, groups, rays, reach):
    """Occlusion at the corners. What hangs on a moving node also counts as free, so an open door is not black."""
    glassy = lambda k: k[1].startswith(("glass", "lamp"))
    moves = {q["node"] for q in m.parts}
    def carrier(node):
        while node is not None:
            if node in moves:
                return node
            node = m.nodes[node][1]
        return None
    def soup(keep):
        v, t, at = [], [], 0
        for k, q in groups.items():
            if keep(k) and not glassy(k):
                v.append(q[0]), t.append(q[2] + at)
                at += len(q[0])
        g = np.array([[-60, -.002, -60], [60, -.002, -60], [60, -.002, 60], [-60, -.002, 60.0]])
        return np.concatenate(v + [g]), np.concatenate(t + [np.array([[0, 2, 1], [0, 3, 2]]) + at])
    whole, still, out = soup(lambda k: True), soup(lambda k: carrier(k[0]) is None), {}
    for k, q in groups.items():
        if glassy(k):
            out[k] = np.ones(len(q[0]))
            continue
        shut = openness(q[0], q[1], *whole, rays, reach)
        me = carrier(k[0])
        free = openness(q[0], q[1], *(still if me is None else soup(lambda a: carrier(a[0]) == me)), rays, reach)
        out[k] = np.maximum(shut, free * .80)
    return out


def close(m, name, share=1.0, reach=.6, most=119000, tags=None):
    """tags: {tag: how many times the usual error it may take}"""
    raw, tags = gather(m, False), tags or {}
    before = sum(len(q["t"]) for q in m.pieces)
    while True:
        groups, count, tally = thinned(raw, lambda mat, tag: (CARE.get(mat, (.0009, .005))[0] * share * tags.get(tag, 1.0), CARE.get(mat, (.0009, .005))[1] / max(tags.get(tag, 1.0), 1) ** .5), 4)
        if count <= most or share > 12:
            break
        share *= 1.15
    print(f"close: {before} -> {count} triangles, share {share:.2f}", tally[:24])
    ao = shade(m, groups, 36, reach)
    print("close.glb", round(write(f"{OUT}{name}/close.glb", m, groups, ao, None, name) / 1e6, 2), "MB,", len({k[1] for k in groups}), "materials")


def near(m, name, most=14900, hi=.05, reach=.6, share=None):
    raw = gather(m, True)
    lo = .0005
    for _ in range(12):
        e = (lo * hi) ** .5
        groups, count, tally = thinned(raw, lambda mat, tag: (e * (share or {}).get(tag, 1.0), .02), 4 | 8)
        lo, hi = (lo, e) if count <= most else (e, hi)
        if most * .97 <= count <= most or hi / lo < 1.03 and count <= most:
            break
    print(f"near: {count} triangles, error {e * 1000:.1f} mm", tally[:24])
    ao = shade(m, groups, 24, reach)
    print("near.glb", round(write(f"{OUT}{name}/near.glb", m, groups, ao, None, name) / 1e6, 2), "MB,", len({k[1] for k in groups}), "materials")


class Low(Fleet):
    """A fleet level: also takes ready parts and thins skins that carry several colours."""

    def add(self, p, n, t, *a, **k):
        p, n = np.asarray(p, float), np.asarray(n, float)
        lost = np.linalg.norm(n, axis=1) < .5  # corners of slivers: they lean away from the middle
        super().add(p, np.where(lost[:, None], unit(p - p.mean(0) + [0, 1e-6, 0]), unit(n)), t, *a, **k)

    def part(self, q, part, colour=None, limb=0, about=(0, 0), mirror=False):
        for s in (1, -1) if mirror else (1,):
            self.add(q[0] * [s, 1, 1], q[1] * [s, 1, 1], q[2] if s > 0 else q[2][:, ::-1], part, limb, about, colour)

    def zones(self, skin, keep, zone, looks, target, bend=.05, error=.4):
        """looks: {zone: (part, colour)}"""
        for z, s in slim(skin, keep, zone, error, bend, target).items():
            self.add(s.b, s.m, s.t, looks[z][0], colour=looks[z][1])

    def wheel(self, hub, r, wide, sides, mirror=False, dark=(.020, .020, .021), rim=(.40, .41, .42)):
        for s in (1, -1) if mirror else (1,):
            a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
            c, h = np.column_stack([np.zeros(sides), np.cos(a) * r, np.sin(a) * r]), wide / 2
            i, j = np.arange(sides), np.roll(np.arange(sides), -1)
            at = np.array(hub, float) * [s, 1, 1]
            p = np.concatenate([c + [h, 0, 0], c - [h, 0, 0]])
            t = np.concatenate([np.stack([i, i + sides, j], 1), np.stack([j, i + sides, j + sides], 1)])
            f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
            n = unit(p * [0, 1, 1])
            t = np.where(((f * n[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t)
            self.add(p + at, n, t, 0, 1, at[1:], dark)
            for e in (1, -1):
                q = np.concatenate([[[e * h * .8, 0, 0]], c + [e * h, 0, 0]])
                t = np.stack([np.zeros(sides, int), i + 1, j + 1], 1)
                f = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])
                t = t if f[0, 0] * e > 0 else t[:, ::-1]
                col = np.concatenate([[rim], np.tile(np.array(dark) * 2.0, (sides, 1))])
                self.add(q + at, np.tile([e, 0, 0.0], (sides + 1, 1)), t, 0, 1, at[1:], col)

    def put(self, name, level):
        print(level, self.triangles(), "triangles", self.save(f"{OUT}{name}/{level}.glb") // 1024, "KB")


def tube_wing(w, spans, n=6, whole=True):
    """A plain wing of few sections."""
    return ruled([w.whole(s, n) for s in spans], sharp=60)


def entry(m, vid, points, **k):
    """entry.json: what the checker of rail, air and water asks for."""
    book = dict(id=vid, **k, parts=m.parts, points=points)
    json.dump(book, open(f"{OUT}{vid}/entry.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)


OWN = [dict(what="aircraft models: hulls, wings, engines, cabins and instruments", source="made for this delivery by the generator in studio/generator/aircraft", licence="owned by the client", holder="the client")]
