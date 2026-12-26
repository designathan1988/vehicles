"""Motorcycles and bicycles: what they share. A design in riding/NAME.py has build(k) and fleet(f, level); python two_wheels.py NAME [close] [near] [fleet] [entry]"""
import paths
import importlib, json, os, pickle, sys, time
import numpy as np
from scipy.spatial import ConvexHull
from fast import openness
from forms import aim, curve, face_out, lathe, move, rod, spin, sweep_line
from glb import Glb
from materials import LAMP, LENS, TABLE
from model import box_uv, smooth
from panel import join
from skin import unit
from surface import subdivide
from thin import mo, thin
import fleet as cars
import forms

OUT, WORK = paths.VEHICLES, paths.WORK
RULES = {b["base"]: b for b in json.load(open(paths.REFERENCE + "vehicles.json", encoding="utf8"))["bases"]}
PICTURES = {"dash", "screen", "plate"}
LIGHT = False  # while the near level is being built, tubes have no ends
BLACK_, STEEL_ = (.014, .014, .015), (.16, .16, .17)  # colours of the far levels

# names used while building -> (material of the contract, linear colour)
TONES = dict(
    paint=("paint", (1, 1, 1)), gloss=("gloss_black", (.010, .010, .011)), black=("metal", (.045, .046, .050)), graphite=("metal", (.105, .108, .115)), engine=("metal", (.150, .152, .158)), cover=("metal", (.24, .24, .25)), alu=("metal", (.56, .56, .57)),
    steel=("metal", (.33, .33, .34)), dark=("metal", (.085, .080, .078)), bronze=("metal", (.20, .125, .075)), header=("metal", (.50, .42, .34)), gold=("metal", (.62, .40, .12)), chrome=("chrome", (.78, .79, .80)), plastic=("plastic", (.022, .022, .023)), grey=("plastic", (.09, .09, .095)),
    rubber=("rubber", (.018, .018, .018)), tyre=("tyre", (.020, .020, .021)), rim=("rim", (1, 1, 1)), brake=("brake", (.42, .41, .40)), leather=("leather", (1, 1, 1)), fabric=("fabric", (1, 1, 1)), mirror=("mirror", (.86, .88, .90)), dash=("dash", (1, 1, 1)), screen=("screen", (1, 1, 1)), plate=("plate", (1, 1, 1)),
    livery=("livery", (1, 1, 1)), glass_lamp=("glass_lamp", (1, 1, 1)), glass_side=("glass_side", (1, 1, 1)), reflector=("chrome", (.80, .81, .83)), amber=("plastic", (.62, .20, .010)), red=("plastic", (.36, .008, .008)), white=("plastic", (.62, .62, .61)),
    **{n: (n, c) for n, c in LENS.items()})


class Cycle:
    """Nodes with a pivot and pieces of one material each. near: the build for 12 to 95 metres."""

    def __init__(self, near=False):
        global LIGHT
        LIGHT = near
        self.near, self.nodes, self.pieces, self.places = near, {"vehicle": (np.zeros(3), None)}, [], {}

    def node(self, name, at=(0, 0, 0), parent="vehicle"):
        self.nodes[name] = (np.array(at, float), parent)
        return name

    def put(self, node, tone, part, tag="", uv=None, share=1.0, near=True, colour=None):
        """share: how much more (or less) than the others this part may be simplified; 0 keeps it as it is. near: whether the near level has it."""
        if self.near and not near:
            return
        p, n, t = part[:3]
        uv = part[3] if len(part) > 3 and uv is None else uv
        if len(t):
            material, c = TONES[tone]
            self.pieces.append(dict(node=node, material=material, tint=np.array(colour or c, float), p=np.asarray(p, float), n=np.asarray(n, float), t=np.asarray(t, int), uv=uv, tag=tag, share=share))

    def both(self, node, tone, part, **k):
        """The part and its mirror image."""
        self.put(node, tone, part, **k)
        p, n, t = part[:3]
        self.put(node, tone, (p * [-1, 1, 1], n * [-1, 1, 1], t[:, ::-1]) + tuple(part[3:]), **k)

    def corners(self, *tags):
        return np.concatenate([q["p"] for q in self.pieces if q["tag"] in tags])


# ---------------------------------------------------------------- forms

def shell(rows, levels=3, thick=.0024, mirror=True, out=None, edge=2, sharp=48):
    """A panel from a control net. rows[i][j]: with mirror, each row runs from the middle line (x = 0) outward. The panel gets a thickness and a rolled edge."""
    a = np.array(rows, float)
    if mirror:
        a = np.concatenate([(a * [-1, 1, 1])[:, :0:-1], a], 1)
    n, m = a.shape[:2]
    i = np.arange(n * m).reshape(n, m)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    p, nn, _, q = subdivide(a.reshape(-1, 3), q, levels)
    middle = p.mean(0) if out is None else None
    way = (p - middle) if out is None else np.tile(np.array(out, float), (len(p), 1))
    if (nn * way).sum() < 0:
        nn, q = -nn, q[:, ::-1]
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if not thick:
        return p, nn, t
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
    key = np.sort(e, 1)
    _, first, count = np.unique(key[:, 0] * len(p) + key[:, 1], return_index=True, return_counts=True)
    e = e[first[count == 1]]
    # the rolled edge: half a round of the sheet's thickness
    away = np.zeros_like(p)
    d = p[e[:, 1]] - p[e[:, 0]]
    s = unit(np.cross(d, nn[e[:, 0]] + nn[e[:, 1]]))
    np.add.at(away, e[:, 0], s), np.add.at(away, e[:, 1], s)
    away = unit(away)
    used, inv = np.unique(e, return_inverse=True)
    inv = inv.reshape(-1, 2)
    r = thick / 2
    ring_p, ring_n = [], []
    for ang in np.linspace(0, np.pi, edge + 1):
        ring_n.append(nn[used] * np.cos(ang) + away[used] * np.sin(ang))
        ring_p.append(p[used] - nn[used] * r + ring_n[-1] * r)
    k = len(used)
    rt = []
    for j in range(edge):
        x, y = inv[:, 0] + j * k, inv[:, 1] + j * k
        rt += [np.stack([x, x + k, y], 1), np.stack([y, x + k, y + k], 1)]
    return join([(p, nn, t), (np.concatenate(ring_p), np.concatenate(ring_n), np.concatenate(rt)), (p - nn * thick, -nn, t[:, ::-1])])


def solid(rows, levels=2, closed=True):
    """A soft closed body: rings of equal length from one end to the other, ends capped by the net itself."""
    a = np.array(rows, float)
    n, m = a.shape[:2]
    i = np.arange(n * m).reshape(n, m)
    j = np.roll(i, -1, 1)
    q = [np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)]
    for ring, flip in ((i[0], True), (i[-1], False)):  # caps as strips of quads
        h = m // 2
        for k in range(h - 1):
            f = [ring[k], ring[k + 1], ring[m - 2 - k], ring[m - 1 - k]]
            q.append(np.array([f[::-1] if flip else f]))
    p, nn, _, q = subdivide(a.reshape(-1, 3), np.concatenate(q), levels)
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    return face_out((p, nn, t))


def half_ring(points):
    """A closed ring from its left half: (x, y, z) from the top middle, out and down to the bottom middle."""
    a = np.array(points, float)
    return np.concatenate([a, (a * [-1, 1, 1])[-2:0:-1]])


def tube(points, r, sides=12, step=.02, r2=None, smooth_way=True, caps=True):
    line = curve(points, step) if smooth_way else np.asarray(points, float)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    k = None
    if r2 is not None:
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        k = 1 + (r2 / r - 1) * s / s[-1]
    return sweep_line(line, np.stack([r * np.cos(a), r * np.sin(a)], 1), caps=caps and not LIGHT, sharp=60, scale=k)


def turned(profile, at, way, sides=24, sharp=35):
    """A lathe form along a direction: profile (radius, how far along)."""
    p, n, t = lathe(profile, sides, sharp)
    m = aim(way)
    b = np.stack([m[:, 2], m[:, 0], m[:, 1]], 1)
    return p @ b.T + np.asarray(at, float), n @ b.T, t


def ribbon(points, width, thick, ups=None, across=None, step=.01):
    """A flat bar bent along a line; across: the way of its width."""
    line = curve(points, step)
    d = unit(np.gradient(line, axis=0))
    w = np.tile(unit(np.array(across, float)), (len(line), 1))
    h = unit(np.cross(d, w))
    s = [line + w * width / 2 * x + h * thick / 2 * y for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    a = np.stack(s, 1)
    i = np.arange(len(line) * 4).reshape(-1, 4)
    j = np.roll(i, -1, 1)
    q = np.stack([i[:-1].ravel(), j[:-1].ravel(), j[1:].ravel(), i[1:].ravel()], 1)
    q = np.concatenate([q, [i[0][::-1]], [i[-1]]])
    return face_out(smooth(a.reshape(-1, 3), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), 30))


_words = None


def plain_bands():
    """Where the shared tyre picture has the tread, and a stretch of sidewall without words."""
    global _words
    if _words is None:
        from wheels import tyre as car
        p, _, _, uv = car(.3184, .205, .2159, 8, 3)
        r, x = np.hypot(p[:, 1], p[:, 2]), p[:, 0]
        edge = lambda s: uv[(r > .3184 - .0125) & (x * s > 0), 1]
        _words = float(edge(1).min()), float(edge(-1).max())
    return _words


def tyre(radius, width, seat, sides=64, crown=.42, rows=9, turns=3, wall=.72):
    """A round tyre of a two-wheeler about the X axis. seat: radius of the rim's edge; crown: how round the tread is; wall: share of the half round that is tread."""
    v0, v1 = plain_bands()
    h, tall = width / 2, radius - seat
    ang = np.linspace(-1, 1, rows * 2 + 1) * np.pi * .5
    prof = []
    for a in ang[::-1]:
        x, y = np.sin(a), np.cos(a)
        prof.append((radius - tall * crown + tall * crown * np.abs(y) ** .9, h * np.sign(x) * np.abs(x) ** .92, a / (np.pi / 2)))
    foot = lambda s: [(seat + .001, s * h * .74, s * 1.45), (seat + tall * .30, s * h * .93, s * 1.25)]
    prof = foot(1) + prof + foot(-1)[::-1]
    pr = np.array([q[:2] for q in prof])
    way = np.array([q[2] for q in prof])  # +-1 at the shoulder, more on the wall
    p, n, t = lathe(pr, sides, 40)
    v = np.where(np.abs(way) <= wall, (v0 + v1) / 2 - way / wall * (v1 - v0) / 2 * .98, np.where(way > 0, v0 * (.27 - .20 * (way - wall) / (1.45 - wall)), 1 - (1 - v1) * (.27 - .20 * (-way - wall) / (1.45 - wall))))
    u = np.tile(np.linspace(0, turns, sides + 1), 2 * (len(prof) - 1))
    # a corner on the border between tread and wall takes the picture of its own strip
    side = lambda k, a: v[a]
    vv = np.concatenate([np.repeat([side(k, k), side(k, k + 1)], sides + 1) for k in range(len(prof) - 1)])
    return p, n, t, np.stack([u, vv], 1)


def block(size, r=.004, k=2, at=(0, 0, 0)):
    """box() with rounded edges; a plain one in the near level."""
    if not LIGHT:
        return forms.box(size, r, k, at) if k else forms.brick(size, r, at)
    p = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * np.array(size, float) + np.asarray(at, float)
    q = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    return smooth(p, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), 30)


def light_tyre(radius, width, seat, sides=26, turns=3):
    """The tyre of the near level: two walls and the tread."""
    v0, v1 = plain_bands()
    h = width / 2
    rows = [(seat, h * .92, .02 * v0, (1, .2)), (radius, h * .52, v0 * 1.1, (.5, .85)), (radius, -h * .52, v1 * .99, (-.5, .85)), (seat, -h * .92, 1 - .02 * (1 - v1), (-1, .2))]
    a = np.linspace(0, 2 * np.pi, sides + 1)
    p = np.concatenate([np.stack([np.full(sides + 1, x), r * np.cos(a), r * np.sin(a)], 1) for r, x, _, _ in rows])
    n = unit(np.concatenate([np.stack([np.full(sides + 1, m[0]), m[1] * np.cos(a), m[1] * np.sin(a)], 1) for *_, m in rows]))
    uv = np.concatenate([np.stack([np.linspace(0, turns, sides + 1), np.full(sides + 1, v)], 1) for _, _, v, _ in rows])
    i = np.arange(sides)
    t = []
    for k in range(len(rows) - 1):
        o, q = k * (sides + 1), (k + 1) * (sides + 1)
        t += [np.stack([i + o, i + 1 + o, i + 1 + q], 1), np.stack([i + o, i + 1 + q, i + q], 1)]
    t = np.concatenate(t)
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if (f * n[t[:, 0]]).sum() < 0:
        t = t[:, ::-1]
    return p, n, t, uv


def prism(a, b, r, sides=3):
    """The lightest bar: no ends."""
    a, b = np.array(a, float), np.array(b, float)
    m = aim(b - a, (0, 1, .2))
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False) + .5
    ring = np.cos(ang)[:, None] * m[:, 0] + np.sin(ang)[:, None] * m[:, 1]
    i = np.arange(sides)
    j = (i + 1) % sides
    return np.concatenate([a + ring * r, b + ring * r]), np.concatenate([ring, ring]), np.concatenate([np.stack([i, j, j + sides], 1), np.stack([i, j + sides, i + sides], 1)])


def chain(path, pitch, wide, tall, near=False):
    """A roller chain along a closed line in the plane x = const. path: (n, 3)."""
    line = np.asarray(path, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    if near:
        k = np.linspace(0, s[-1], 27)
        q = np.stack([np.interp(k, s, line[:, a]) for a in range(3)], 1)
        q[-1] = q[0]
        sec = np.array([(-wide / 2, -tall * .42), (wide / 2, -tall * .42), (wide / 2, tall * .42), (-wide / 2, tall * .42)])
        return [("steel", sweep_line(q, sec, up=(0, 1, 0), caps=False, sharp=30))]
    n = int(round(s[-1] / pitch / 2)) * 2
    k = np.linspace(0, s[-1], n + 1)[:-1]
    c = np.stack([np.interp(k, s, line[:, a]) for a in range(3)], 1)
    outer, rolls = [], []
    r = tall / 2
    a6 = np.radians([90, 150, 210, 270])
    for j in range(n):
        a, b = c[j], c[(j + 1) % n]
        z = unit(b - a)
        y = np.cross(z, [1.0, 0, 0])
        ring = np.concatenate([a + r * (np.cos(a6)[:, None] * z + np.sin(a6)[:, None] * y), b - r * (np.cos(a6)[:, None] * z + np.sin(a6)[:, None] * y)])
        w = wide / 2 - (0 if j % 2 else .0012)
        for sx in (1, -1):
            face = ring + [sx * w, 0, 0]
            back = ring + [sx * (w - .0012), 0, 0]
            m = len(ring)
            f = [[0, i, i + 1] for i in range(1, m - 1)]
            e = [[i, (i + 1) % m, (i + 1) % m + m] for i in (3, 7)] + [[i, (i + 1) % m + m, i + m] for i in (3, 7)]
            fp = np.cross(face[2] - face[0], face[4] - face[0]) @ [sx, 0, 0] > 0
            t = np.array(f + e)
            t[:len(f)] = t[:len(f)] if fp else t[:len(f)][:, ::-1]
            t[len(f):] = t[len(f):][:, ::-1] if fp else t[len(f):]
            outer.append(smooth(np.concatenate([face, back]), t, 30))
        rolls.append(prism(a - [wide / 2 - .001, 0, 0], a + [wide / 2 - .001, 0, 0], r * .55, 5))
    return [("steel", join(outer)), ("dark", join(rolls))]


def wrap(a, ra, b, rb, x, step=.012):
    """The way of a belt round two wheels: a behind (y, z), b ahead (y, z)."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = np.hypot(*d)
    base = np.arctan2(d[0], d[1])  # lift of the line that joins them
    off = np.arcsin((ra - rb) / L)
    up, down = np.pi / 2 + base + off * 1, -np.pi / 2 + base - off * 1
    arc = lambda c, r, t0, t1: [(c[0] + r * np.sin(t), c[1] + r * np.cos(t)) for t in np.linspace(t0, t1, max(6, int(abs(t1 - t0) * r / step)))]
    pts = arc(b, rb, down, up)  # round the front one, from below to above
    pts += arc(a, ra, up, down + 2 * np.pi)
    pts = np.array(pts + pts[:1])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    k = np.linspace(0, s[-1], int(s[-1] / step))
    out = np.stack([np.full(len(k), x), np.interp(k, s, pts[:, 0]), np.interp(k, s, pts[:, 1])], 1)
    out[-1] = out[0]
    return out


def spring(a, b, r, wire, turns, sides=6, per=10):
    a, b = np.array(a, float), np.array(b, float)
    m = aim(b - a, (0, 0, 1))
    t = np.linspace(0, 1, int(turns * per) + 1)
    ang = t * turns * 2 * np.pi
    line = a + (b - a) * t[:, None] + r * (np.cos(ang)[:, None] * m[:, 0] + np.sin(ang)[:, None] * m[:, 1])
    ring = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    return sweep_line(line, np.stack([wire * np.cos(ring), wire * np.sin(ring)], 1), up=b - a, sharp=80)


def moto_plate(at, way, up, wide=.20, tall=.17):
    """The Mercosul plate of motorcycles, in two rows, laid with the shared picture: the band, the first three signs, the last four."""
    z = unit(np.array(way, float))
    y = unit(np.array(up, float) - z * (np.array(up, float) @ z))
    x = np.cross(y, z)
    rows = [(.0, .165, .22, .78, 0, .245), (.165, .575, .040, .443, .292, .985), (.575, 1.0, .428, .963, .292, .985)]  # from, to (share from the top), u from, u to, v from, v to
    p, n, t, uv = [], [], [], []
    for k, (a, b, u0, u1, v0, v1) in enumerate(rows):
        for s, u in ((-1, u0), (1, u1)):
            for q, v in ((a, v0), (b, v1)):
                p.append(np.asarray(at, float) + x * s * wide / 2 + y * tall * (.5 - q)), n.append(z), uv.append((u, v))
        i = k * 4
        t += [[i, i + 1, i + 3], [i, i + 3, i + 2]]
    return np.array(p), np.array(n), np.array(t), np.array(uv)


def picture(corners, box):
    """A flat picture: corners (upper left, upper right, lower right, lower left) and its box in the picture (u0, v0, u1, v1)."""
    c = np.array(corners, float)
    n = unit(np.cross(c[3] - c[0], c[1] - c[0]))
    u0, v0, u1, v1 = box
    return c, np.tile(n, (4, 1)), np.array([[0, 3, 2], [0, 2, 1]]), np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], float)


def dial(at, way, up, r, middle, half, sides=28):
    """A round cut of a picture; middle and half are in its shares (u, v)."""
    z = unit(np.array(way, float))
    y = unit(np.array(up, float) - z * (np.array(up, float) @ z))
    x = np.cross(y, z)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    p = np.concatenate([[np.asarray(at, float)], np.asarray(at, float) + r * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y)])
    uv = np.concatenate([[middle], np.stack([middle[0] + half[0] * np.cos(a), middle[1] - half[1] * np.sin(a)], 1)])
    i = np.arange(sides)
    return p, np.tile(z, (len(p), 1)), np.stack([np.zeros(sides, int), 1 + i, 1 + (i + 1) % sides], 1), uv


def hulled(points, target, sharp=38):
    """A closed hull round places, with at most so many triangles: the farthest places in evenly spread ways."""
    p = np.asarray(points, float)
    size = np.maximum(np.ptp(p, axis=0), 1e-6)
    for m in range(target // 2 + 2, 3, -1):
        i = np.arange(m) + .5
        a, z = np.pi * (1 + 5 ** .5) * i, 1 - 2 * i / m
        r = np.sqrt(1 - z * z)
        d = np.stack([r * np.cos(a), z, r * np.sin(a)], 1)
        q = p[np.unique((p / size @ d.T).argmax(0))]
        if len(q) < 4:
            break
        h = ConvexHull(q, qhull_options="QJ")
        if len(h.simplices) <= target:
            break
    t = h.simplices
    used, inv = np.unique(t, return_inverse=True)
    q, t = q[used], inv.reshape(-1, 3).copy()
    out = np.einsum("ij,ij->i", np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]), q[t].mean(1) - q.mean(0)) < 0
    t[out] = t[out][:, ::-1]
    return smooth(q, t, sharp)


# ---------------------------------------------------------------- the levels

def spend(k, most, start, bend, floor=.97, prune=False):
    """Simplifies every piece by one common error until the whole fits. Returns the groups to write."""
    soups = {}
    for q in k.pieces:
        soups.setdefault((q["node"], q["material"], tuple(q["tint"]), q["tag"], q["share"], q["uv"] is None), []).append(q)
    lo, hi = start
    best = None
    for turn in range(12):
        e = (lo * hi) ** .5 if turn else lo
        groups, count, tally = {}, 0, {}
        for (node, mat, tint, tag, share, plain), qs in soups.items():
            at = np.cumsum([0] + [len(q["p"]) for q in qs[:-1]])
            p, n, t = np.concatenate([q["p"] for q in qs]), np.concatenate([q["n"] for q in qs]), np.concatenate([q["t"] + a for q, a in zip(qs, at)])
            uv = None if plain else np.concatenate([q["uv"] for q in qs])
            if share and mat not in PICTURES:
                r = thin(p, n, t, e * share, bend / max(share, 1) ** 1.5, uv=uv, options=4 | (8 if prune else 0))
                p, n, t, uv = r if len(r) == 4 else (*r, None)
            if not len(t):
                continue
            uv = box_uv(p, n) if uv is None else uv
            groups.setdefault((node, mat), []).append((p, n, t, uv, np.zeros(len(p)), np.tile(tint, (len(p), 1))))
            count += len(t)
            tally[tag] = tally.get(tag, 0) + len(t)
        if count <= most:
            best = (groups, count, tally, e)
            if turn == 0 or count >= most * floor:
                break
            hi = e
        else:
            lo = e
    if best is None:
        sys.exit(f"{count} triangles are more than {most}: {sorted(tally.items(), key=lambda x: -x[1])}")
    groups, count, tally, e = best
    out = {}
    for key, parts in groups.items():
        at = np.cumsum([0] + [len(q[0]) for q in parts[:-1]])
        out[key] = [np.concatenate([q[j] + (a if j == 2 else 0) for q, a in zip(parts, at)]) for j in range(6)]
    print(f"{count} triangles, error {e * 1000:.2f} mm, {len({m for _, m in out})} materials, {len(out)} pieces;", sorted(tally.items(), key=lambda x: -x[1])[:26])
    return out


def shade(groups, rays=32):
    glassy = lambda key: key[1].startswith(("glass", "lamp"))
    v, t, at = [], [], 0
    for key, q in groups.items():
        if not glassy(key):
            v.append(q[0]), t.append(q[2] + at)
            at += len(q[0])
    v.append(np.array([[-4, -.002, -4], [4, -.002, -4], [4, -.002, 4], [-4, -.002, 4.0]])), t.append(np.array([[0, 2, 1], [0, 3, 2]]) + at)
    v, t = np.concatenate(v), np.concatenate(t)
    return {key: np.ones(len(q[0])) if glassy(key) else openness(q[0], q[1], v, t, rays, .30) for key, q in groups.items()}


def detailed(design, name, near):
    from export import write
    k = Cycle(near)
    design.build(k)
    most = design.MOST["near" if near else "close"]
    if near:
        groups = spend(k, most, getattr(design, "NEAR_ERROR", (.0006, .012)), .006, prune=True)
    else:
        groups = spend(k, most, getattr(design, "CLOSE_ERROR", (.00010, .0020)), .008)
    z = np.concatenate([q[0][:, 2] for (node, _), q in groups.items() if not node.startswith("mirror")])
    print(f"from {z.min():.4f} to {z.max():.4f} m")
    ao = shade(groups, 24 if near else 40)
    level = "near" if near else "close"
    size = write(f"{OUT}models/{name}/{level}.glb", k, groups, ao, design, name)
    print(level, round(size / 1e6, 2), "MB")
    pickle.dump((k.nodes, groups, ao), open(WORK + f"{name}_{level}.pkl", "wb"))
    if not near:
        pickle.dump(k.pieces, open(WORK + f"{name}_pieces.pkl", "wb"))
        pickle.dump(design.PARTS, open(WORK + f"{name}_parts.pkl", "wb"))  # some axes are only known once it is built


class Fleet(cars.Fleet):
    """The far levels: hulls round groups of parts, bars and wheels."""

    def hull(self, points, target, part=0, colour=None, limb=0, about=(0, 0), sharp=38):
        self.add(*hulled(points, target, sharp), part, limb, about, colour)

    def bar(self, a, b, r, sides=3, part=0, colour=None, squash=1.0):
        a, b = np.array(a, float), np.array(b, float)
        m = aim(b - a, (0, 1, .2))
        ang = np.linspace(0, 2 * np.pi, sides, endpoint=False) + .5
        ring = r * (np.cos(ang)[:, None] * m[:, 0] + np.sin(ang)[:, None] * m[:, 1] * squash)
        p, i = np.concatenate([a + ring, b + ring]), np.arange(sides)
        j = (i + 1) % sides
        n = unit(np.concatenate([ring, ring]))
        self.add(p, n, np.concatenate([np.stack([i, j, j + sides], 1), np.stack([i, j + sides, i + sides], 1)]), part, colour=colour)

    def arc(self, hub, radius, half, angles, part, colour=None):
        """A mudguard: flat bars from angle to angle, in degrees from straight up."""
        a = np.radians(angles)
        for u, v in zip(a[:-1], a[1:]):
            self.bar(hub + [0, np.cos(u) * radius, np.sin(u) * radius], hub + [0, np.cos(v) * radius, np.sin(v) * radius], half, 4, part, colour, squash=.16)

    def ball(self, at, half, part, colour=None, limb=0):
        """A small double pyramid: lamps and mirrors."""
        h = np.array(half, float)
        d = np.concatenate([np.eye(3), -np.eye(3)])
        t = [(0, 1, 2), (1, 3, 2), (3, 4, 2), (4, 0, 2), (1, 0, 5), (3, 1, 5), (4, 3, 5), (0, 4, 5)]
        self.add(d * h + at, d, t, part, limb, tuple(at[:2]) if limb == 4 else (0, 0), colour)

    def plank(self, outline_zy, half, part, colour=None):
        """A side view given width: the body of the farthest levels in one piece, a little narrower at its corners."""
        import mapbox_earcut as earcut
        q = np.array(outline_zy, float)
        if ((q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum()) < 0:
            q = q[::-1]
        m = len(q)
        c = earcut.triangulate_float64(q, np.array([m], np.uint32)).reshape(-1, 3).astype(int)
        mid = q.mean(0)
        way = unit(np.column_stack([np.zeros(m), q[:, 1] - mid[1], q[:, 0] - mid[0]]))
        p = np.concatenate([np.column_stack([np.full(m, s * half), q[:, 1], q[:, 0]]) for s in (1, -1)])
        n = unit(np.concatenate([way * .8 + [s, 0, 0] for s in (1, -1)]))
        i = np.arange(m)
        j = (i + 1) % m
        t = np.concatenate([c, c[:, ::-1] + m, np.stack([i, j, j + m], 1), np.stack([i, j + m, i + m], 1)])
        f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        out = (f * n[t].mean(1)).sum(1) < 0
        t[out] = t[out][:, ::-1]
        self.add(p, n, t, part, colour=colour)

    def lens(self, hub, radius, width, base, sides, colour, rim):
        """The lightest wheel: two cones back to back."""
        y, z = hub
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False) + np.pi
        i, j = np.arange(sides), (np.arange(sides) + 1) % sides
        for s in (1, -1):
            p = np.concatenate([[[s * width / 2, y, z]], np.column_stack([np.zeros(sides), radius * np.cos(a) + y, radius * np.sin(a) + z])])
            n = unit(np.concatenate([[[s, 0, 0]], np.column_stack([np.full(sides, s * .5), np.cos(a), np.sin(a)])]))
            t = np.stack([np.zeros(sides, int), 1 + i, 1 + j], 1)
            f = np.cross(p[t[0, 1]] - p[0], p[t[0, 2]] - p[0])[0] * s > 0
            c = np.concatenate([[np.array(rim) * .6], np.tile(colour, (sides, 1))])
            self.add(p, n, t if f else t[:, ::-1], 0, -base if z > 0 else 1, (y, z), c)

    def wheel(self, hub, radius, width, seat, base, sides, colour, rim, open_=False, spokes=0, bed=True):
        """hub (y, z). The front one carries the wheelbase as the sign that it steers."""
        y, z = hub
        front = z > 0
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        ring = lambda r, x: np.column_stack([np.full(sides, x), r * np.cos(a) + y, r * np.sin(a) + z])
        out = np.column_stack([np.zeros(sides), np.cos(a), np.sin(a)])
        i, j = np.arange(sides), (np.arange(sides) + 1) % sides
        limb = dict(part=0, limb=-base if front else 1, about=(y, z))
        def band(r0, x0, n0, r1, x1, n1, c):
            p, n = np.concatenate([ring(r0, x0), ring(r1, x1)]), np.concatenate([n0, n1])
            t = np.concatenate([np.stack([i, j, j + sides], 1), np.stack([i, j + sides, i + sides], 1)])
            f = np.cross(p[t[0, 1]] - p[t[0, 0]], p[t[0, 2]] - p[t[0, 0]]) @ (n[t[0]].sum(0))
            self.add(p, unit(n), t if f > 0 else t[:, ::-1], colour=c, **limb)
        h = width / 2
        side = np.tile([1.0, 0, 0], (sides, 1))
        for s in (1, -1):
            band(radius, 0, out, seat, s * h, side * s + out * .15, colour)
        if open_ and bed:
            band(seat, h, -out, seat, -h, -out, rim)
        for s in (1, -1):
            if spokes:
                for q in range(spokes):
                    b = np.pi * 2 * q / spokes + .2
                    u, v = np.array([0, np.cos(b), np.sin(b)]), np.array([0, -np.sin(b), np.cos(b)])
                    c, w = np.array([0, y, z]), seat * .055 if open_ else seat * .13
                    p = np.array([c + v * w + [s * h * .5, 0, 0], c - v * w + [s * h * .5, 0, 0], c + u * seat + [s * h * .5, 0, 0]])
                    f = np.cross(p[1] - p[0], p[2] - p[0])[0] * s > 0
                    self.add(p, np.tile([float(s), 0, 0], (3, 1)), [[0, 1, 2] if f else [0, 2, 1]], colour=rim, **limb)
            if not open_:
                p = np.concatenate([[[s * h * .3, y, z]], ring(seat, s * h * .7)])
                t = np.stack([np.zeros(sides, int), 1 + i, 1 + j], 1)
                f = np.cross(p[t[0, 1]] - p[0], p[t[0, 2]] - p[0])[0] * s > 0
                self.add(p, np.tile([float(s), 0, 0], (sides + 1, 1)), t if f else t[:, ::-1], colour=(.016, .016, .017), **limb)

    def save(self, path):
        # the steered wheel says so with its hub's x and minus the wheelbase: `part` 0 is that x
        return super().save(path)


def fleet(design, name):
    pieces = pickle.load(open(WORK + f"{name}_pieces.pkl", "rb"))
    k = Cycle()
    k.pieces = pieces
    for level in ("medium", "far", "distant"):
        f = Fleet()
        design.fleet(f, level, k)
        print(level, f.triangles(), "of", design.MOST[level], f.save(f"{OUT}models/{name}/{level}.glb") // 1024, "KB")


def entry(design, name):
    """entry.json, in the shape the others have."""
    nodes = pickle.load(open(WORK + f"{name}_close.pkl", "rb"))[0]
    times = json.load(open(WORK + f"{name}_boarding.json")) if os.path.exists(WORK + f"{name}_boarding.json") else {}
    r = lambda v: [round(float(x), 4) + 0.0 for x in v]
    parts = []
    for q in pickle.load(open(WORK + f"{name}_parts.pkl", "rb")):
        assert q["node"] in nodes, q["node"]
        parts.append({k: r(v) if k == "axis" else v for k, v in q.items()})
    e = dict(id=name, base=design.BASE, name=design.NAME, brand=design.BRAND, parts=parts, boarding=times, **design.LOOKS)
    if getattr(design, "LICENCES", None):
        e["licences"] = design.LICENCES
    json.dump(e, open(OUT + f"models/{name}/entry.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)


def main():
    name, which = sys.argv[1], sys.argv[2:] or ["close", "near", "fleet", "entry"]
    design = importlib.import_module("riding." + name)
    design.MOST = {a: int(b * .985) if a in ("close", "near") else b for a, b in RULES[design.BASE]["triangles_most"].items()}
    t = time.time()
    if "close" in which:
        detailed(design, name, False)
    if "near" in which:
        detailed(design, name, True)
    if "fleet" in which:
        fleet(design, name)
    if "entry" in which:
        entry(design, name)
    print(round(time.time() - t, 1), "s")


if __name__ == "__main__":
    import two_wheels  # the designs import this file too: both must be the same module
    two_wheels.main()
