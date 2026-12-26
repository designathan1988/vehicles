"""What aircraft are made of: smooth hulls, wings with parts that move, fans, gear, marks, displays."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import paths
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from forms import aim as _aim, box, brick, curve, face_out, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from materials import LENS, MAP
from model import FLIP, Model, box_uv, smooth, twin, weld
from panel import contour, join, strip, sweep
from signs import WHITE, mark, quad
from skin import All, Any, Grow, Half, Line, Out, Skin, front_view, outline, plan_view, side_view, unit
from thin import mo, thin



def aim(z, up=None):
    """Turns local +Z to z, local +Y near up; what points straight up or down takes the nose as its up."""
    z = unit(np.array(z, float))
    return _aim(z, up if up is not None else (0, 1, 0) if abs(z[1]) < .98 else (0, 0, 1))


LEFT, RIGHT = Half((-1, 0, 0), 0.0), Half((1, 0, 0), 0.0)
TO_Z = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])  # a lathe's axis (+X) turned to +Z

# pieces of aircraft: contract material and linear colour
AIR = dict(
    grey=("livery", (.43, .45, .47)), white=("livery", (.74, .75, .75)), bare=("metal", (.66, .67, .69)), bare_dark=("metal", (.17, .165, .16)), duct=("livery", (.30, .31, .33)), burnt=("metal", (.21, .18, .155)),
    blade=("metal", (.115, .12, .13)), strut=("livery", (.70, .71, .71)), primer=("plastic", (.30, .33, .24)), well=("plastic", (.40, .41, .40)), dark=("plastic", (.020, .020, .021)), wall=("plastic", (.62, .61, .58)), wall_low=("plastic", (.44, .43, .41)), bin=("plastic", (.70, .69, .66)),
    cockpit=("plastic", (.185, .195, .205)), cockpit_dark=("plastic", (.048, .051, .055)), knob=("plastic", (.34, .34, .33)), liner=("plastic", (.42, .41, .39)), steel=("metal", (.50, .50, .51)), galley=("metal", (.46, .47, .48)), curtain=("fabric", (1, 1, 1)), line=("plastic", (.075, .078, .082)), floor=("carpet", (.050, .056, .070)),
    red=("gloss_black", (.42, .012, .010)), yellow=("gloss_black", (.75, .42, .015)), orange=("gloss_black", (.70, .17, .012)), boot=("rubber", (.022, .022, .022)), belt_buckle=("metal", (.55, .55, .56)), glow=("lamp_cabin", LENS["lamp_cabin"]))
NAV_RED, NAV_GREEN, STROBE, BEACON = (.55, .010, .008), (.010, .50, .12), (.80, .82, .85), (.60, .012, .010)


class Air(Model):
    """A model whose pieces already carry their contract material and colour, and that keeps the list of what moves."""

    def __init__(self, lod=0):
        super().__init__()
        self.lod, self.parts, self.skip = lod, [], ()

    def add(self, node, material, p, n, t, uv=None, mark=0.0, tint=None, keep=False):
        if not len(t) or self.tag in self.skip:
            return
        real, own = AIR.get(material) or MAP.get(material) or (material, LENS.get(material, (1, 1, 1)))
        if real == "livery" and uv is None:
            uv = np.tile(WHITE, (len(p), 1))
        self.pieces.append(dict(node=node, material=real, p=np.asarray(p, float), n=np.asarray(n, float), t=np.asarray(t, int), uv=uv, mark=mark, tag=self.tag, tint=tuple(tint or own), keep=keep))

    def both(self, node, material, p, n, t, uv=None, other=None, mark=0.0, tint=None, keep=False):
        self.add(node, material, p, n, t, uv, mark, tint, keep)
        self.add(other or twin(node), material, p * FLIP, n * FLIP, t[:, ::-1], uv, mark, tint, keep)

    def pair(self, name, at, parent="vehicle"):
        self.node(name, at, parent)
        self.node(twin(name), np.array(at, float) * FLIP, parent if parent == "vehicle" else twin(parent))
        return name

    def part(self, node, moves, axis, **k):
        a = unit(np.array(axis, float))
        if node.startswith(("gear_", "stick_", "collective_")):
            k["apart"] = True  # "open everything" leaves it alone: a parked aircraft keeps its gear down
        self.parts.append(dict(node=node, moves=moves, axis=[round(float(v), 4) + 0.0 for v in a], **k))

    def part_pair(self, node, moves, axis, **k):
        self.part(node, moves, axis, **k)
        self.part(twin(node), moves, np.array(axis, float) * [1, -1, -1], **k)

    def n(self, fine, coarse=None):
        """A count of sides for this level."""
        return fine if not self.lod else (coarse if coarse is not None else max(4, int(fine * .45)))


# ---------------------------------------------------------------- hulls
class Hull:
    """A smooth body from readable numbers. rows: z, top, bottom, half width, height of the waist, upper and lower exponent.
    The squares of the sizes run along z, so a closed end is truly round."""

    def __init__(self, rows, soft=.25, n=1500):
        r = np.array(rows, float)
        r = r[np.argsort(r[:, 0])]
        z, top, low, w, c = r[:, :5].T
        q = np.stack([(top - c) ** 2, (c - low) ** 2, w ** 2, c, r[:, 5], r[:, 6]], 1)
        self.lo, self.hi = z[0], z[-1]
        zz = np.linspace(z[0], z[-1], n)
        f, k = PchipInterpolator(z, q)(zz), soft / (zz[1] - zz[0])
        m = min(int(4 * k) + 2, n - 1)
        ext = np.concatenate([2 * f[:1] - f[m:0:-1], f, 2 * f[-1:] - f[-2:-m - 2:-1]])
        self.f = CubicSpline(zz, gaussian_filter1d(ext, k, axis=0)[m:-m])

    def sizes(self, z):
        q = self.f(np.clip(z, self.lo, self.hi))
        return np.sqrt(np.maximum(q[..., 0], 1e-9)), np.sqrt(np.maximum(q[..., 1], 1e-9)), np.sqrt(np.maximum(q[..., 2], 1e-9)), q[..., 3], q[..., 4], q[..., 5]

    def value(self, x, y, z):
        up, dn, w, c, eu, ed = self.sizes(z)
        above = y >= c
        e, h = np.where(above, eu, ed), np.where(above, up, dn)
        return np.abs(x / w) ** e + np.abs((y - c) / h) ** e - 1

    def normal(self, p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        up, dn, w, c, eu, ed = self.sizes(z)
        above = y >= c
        e, h = np.where(above, eu, ed), np.where(above, up, dn)
        d = np.minimum(.004, np.minimum(self.hi - z, z - self.lo) * .3 + 1e-6)
        gx = e * np.abs(x / w) ** (e - 1) / w * np.sign(x)
        gy = e * np.abs((y - c) / h) ** (e - 1) / h * np.sign(y - c)
        a, b = np.minimum(z + d, self.hi), np.maximum(z - d, self.lo)
        gz = (self.value(x, y, a) - self.value(x, y, b)) / np.maximum(a - b, 1e-9)
        return unit(np.stack([gx, gy, gz], -1))

    def point(self, z, a):
        up, dn, w, c, eu, ed = self.sizes(z)
        co, si = np.cos(a), np.sin(a)
        e, h = np.where(si >= 0, eu, ed), np.where(si >= 0, up, dn)
        return np.stack([w * np.sign(co) * np.abs(co) ** (2 / e), c + h * np.sign(si) * np.abs(si) ** (2 / e), np.broadcast_to(z, np.shape(co))], -1)

    def side(self, z, y, s=1):
        """The place on the flank at a height, and its normal."""
        z, y = np.asarray(z, float), np.asarray(y, float)
        up, dn, w, c, eu, ed = self.sizes(z)
        above = y >= c
        e, h = np.where(above, eu, ed), np.where(above, up, dn)
        x = w * np.maximum(1 - np.minimum(np.abs((y - c) / h), 1) ** e, 1e-9) ** (1 / e)
        p = np.stack(np.broadcast_arrays(s * x, y, z), -1).astype(float)
        return p, self.normal(p)

    def deck(self, z, x=0.0, up=True):
        z, x = np.asarray(z, float), np.asarray(x, float)
        u, d, w, c, eu, ed = self.sizes(z)
        e, h = (eu, u) if up else (ed, d)
        y = c + (1 if up else -1) * h * np.maximum(1 - np.minimum(np.abs(x / w), 1) ** e, 1e-9) ** (1 / e)
        p = np.stack(np.broadcast_arrays(x, y, z), -1).astype(float)
        return p, self.normal(p)

    def skin(self, zs, sides, front=True, rear=False, angles=None):
        """Triangles all round. zs from the nose back; a closed end becomes one corner."""
        zs = np.asarray(zs, float)
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False) if angles is None else np.asarray(angles, float)
        sides = len(a)
        body = zs[(1 if front else 0):(-1 if rear else None)]
        p = np.concatenate([self.point(np.full(sides, z), a) for z in body])
        n = self.normal(p)
        i = np.arange(len(p)).reshape(-1, sides)
        j = np.roll(i, -1, 1)
        q = np.stack([i[:-1].ravel(), i[1:].ravel(), j[1:].ravel(), j[:-1].ravel()], 1)
        t = [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        for closed, z, k, s in ((front, zs[0], 0, 1), (rear, zs[-1], -1, -1)):
            if closed:
                tip = np.array([[0, float(self.sizes(z)[3]), z]])
                p, n = np.concatenate([p, tip]), np.concatenate([n, [[0, 0, s]]])
                t.append(np.stack([np.full(sides, len(p) - 1), i[k], j[k]], 1))
        t = np.concatenate(t)
        f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        t = np.where(((f * n[t].sum(1)).sum(1) < 0)[:, None], t[:, ::-1], t)
        return Skin(p, n, t)


def nose_steps(z0, long, count):
    """Stations that crowd towards a round tip."""
    return z0 - long * np.linspace(0, 1, count + 1) ** 1.9


class Round:
    """The nose unrolled around an upright axis at z: (way along the ring in metres at radius r, height). Both sides fold onto one."""

    def __init__(self, z, r):
        self.z, self.r = z, r

    def __call__(self, p):
        x, z = p[:, 0], p[:, 2] - self.z
        q = np.maximum(x * x + z * z, 1e-6)
        j = np.zeros((len(p), 2, 3))
        s = np.where(x < 0, -1.0, 1.0)
        j[:, 0, 0], j[:, 0, 2], j[:, 1, 1] = s * self.r * z / q, -self.r * np.abs(x) / q, 1
        return np.stack([self.r * np.arctan2(np.abs(x), z), p[:, 1]], 1), j


class Boxes(Line):
    """Many equal rounded rectangles in one field: rows of windows."""

    def __init__(self, middles, size, r, view=side_view):
        self.c, self.h, self.r, self.view, self.closed = np.asarray(middles, float), np.array(size, float) / 2, r, view, True
        from scipy.spatial import cKDTree
        self.tree = cKDTree(self.c)

    def flat(self, q):
        k = self.tree.query(q)[1]
        off = q - self.c[k]
        s, a = np.where(off >= 0, 1.0, -1.0), np.abs(off) - (self.h - self.r)
        out = np.maximum(a, 0)
        far = np.linalg.norm(out, axis=1)
        d = far + np.minimum(a.max(1), 0) - self.r
        g = np.where(far[:, None] > 1e-9, out / np.maximum(far, 1e-9)[:, None], np.eye(2)[a.argmax(1)]) * s
        return d, g, np.where((a > -1e-3).all(1), 1 / self.r, 0.0)


def sticker(m, hull, name, at, wide, side=1, tint=(1, 1, 1), node="vehicle", lift=.004, cells=(12, 5), slope=0.0):
    """A shared mark laid on a hull's flank. at: (z, y) of its middle. On the left flank words run to the tail, on the right to the nose."""
    box_ = mark(name)
    high = wide * (box_[3] - box_[1]) / (box_[2] - box_[0])
    p, n, t, uv = quad((0, 0, 0), (1, 0, 0), (0, 1, 0), wide, box_, across=cells[0], along=cells[1])
    z = at[0] - side * p[:, 0]
    ys = np.linspace(at[1] - high, at[1] + high, 160)
    out = np.empty_like(p)
    for zz in np.unique(z):
        k = z == zz
        q = hull.side(np.full(len(ys), zz), ys, side)[0]
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))])
        middle = np.interp(at[1] + slope * (at[0] - zz) * side, ys, way)
        out[k] = hull.side(np.full(k.sum(), zz), np.interp(middle + p[k, 1], way, ys), side)[0]
    nn = hull.normal(out)
    f = np.cross(out[t[:, 1]] - out[t[:, 0]], out[t[:, 2]] - out[t[:, 0]])
    t = t if (f * nn[t[:, 0]]).sum() > 0 else t[:, ::-1]
    m.add(node, "livery", out + nn * lift, nn, t, uv, tint=tint, keep=True)


# ---------------------------------------------------------------- cutting and thinning
class Cutter:
    """One skin, many lines. Every line is cut first; what lies under which line is asked afterwards."""

    def __init__(self, skin):
        self.s, self.f = skin, {}

    def cut(self, name, field, sag=.002, most=.4, least=.02, least_cross=.01, level=0.0):
        self.s.refine(field, sag, most, least, reach=.6, rounds=6, shift=level)
        self.s.guard(field, level, least_cross, 6)
        self.s.cut(field, level)
        self.f[name] = (field, level)
        return self

    def under(self, name):
        return self.s.below(*self.f[name])


def slim(s, keep, zone, error=.001, bend=.03, target=0):
    """Thins a whole skin at once; zones stay joined because their shared corners are doubled. {zone: Skin}"""
    t, z = s.t[keep], np.asarray(zone)[keep].astype(np.int64)
    key = t.reshape(-1).astype(np.int64) * 4096 + np.repeat(z, 3)
    u, inv = np.unique(key, return_inverse=True)
    p, n, idx = s.b[u // 4096], s.m[u // 4096], inv.reshape(-1, 3)
    dst = np.zeros(idx.size, "u4")
    k = mo.simplify_with_attributes(dst, np.ascontiguousarray(idx.ravel(), "u4"), np.ascontiguousarray(p, "f4"), np.ascontiguousarray(n, "f4"), np.array([bend] * 3, "f4"), target_index_count=target * 3, target_error=error, options=4, vertex_lock=None)
    t = dst[:k].reshape(-1, 3).astype(int)
    of, out = (u % 4096)[t[:, 0]], {}
    for a in np.unique(of):
        used, i = np.unique(t[of == a], return_inverse=True)
        out[int(a)] = Skin(p[used], n[used], i.reshape(-1, 3))
    return out


def inner(s, depth):
    """The same triangles seen from inside, `depth` under the skin."""
    return s.b - s.m * depth, -s.m, s.t[:, ::-1]


def outer(s, off=0.0):
    return s.b + s.m * off, s.m, s.t


def runs_of(skin, field, level=0.0, most=.4, sag=.002, least=.02, slack=.0015):
    return contour(skin, field, level, most=most, sag=sag, least=least, slack=slack)


def wall_of(runs, profile, into=True):
    """A wall along a cut: profile of (outward along the skin, along its normal). into: it looks into the opening."""
    return sweep(runs, profile, flip=into)


# ---------------------------------------------------------------- wings
class Wing:
    """rows: way along the span, leading edge x, y, z, chord, thickness, twist (nose up), roll (0 lies flat, 90 stands)."""

    def __init__(self, rows, camber=.012):
        self.r, self.m = np.array(rows, float), camber

    def row(self, s):
        return np.array([np.interp(s, self.r[:, 0], self.r[:, k]) for k in range(1, 8)])

    def half(self, c, t):
        c = np.clip(c, 0, 1)
        return 5 * t * (.2969 * np.sqrt(c) - .1260 * c - .3516 * c ** 2 + .2843 * c ** 3 - .1021 * c ** 4)

    def bow(self, c):
        p = .45
        return np.where(c < p, self.m / p ** 2 * (2 * p * c - c * c), self.m / (1 - p) ** 2 * (1 - 2 * p + 2 * p * c - c * c))

    def place(self, s, c, side):
        """side: 1 the upper face, -1 the lower, 0 between."""
        x, y, z, chord, t, tw, ro = self.row(s)
        tw, ro = np.radians(tw), np.radians(ro)
        back, span = np.array([0, -np.sin(tw), -np.cos(tw)]), np.array([np.cos(ro), np.sin(ro), 0])
        up = unit(np.cross(span, back))
        c = np.atleast_1d(np.asarray(c, float))
        return np.array([x, y, z]) + chord * (c[:, None] * back + ((self.bow(c) + side * self.half(c, t))[:, None]) * up)

    def up(self, s):
        _, _, _, _, _, tw, ro = self.row(s)
        tw, ro = np.radians(tw), np.radians(ro)
        return unit(np.cross([np.cos(ro), np.sin(ro), 0], [0, -np.sin(tw), -np.cos(tw)]))

    def whole(self, s, n=12):
        c = .5 * (1 - np.cos(np.linspace(0, np.pi, n)))
        return np.concatenate([self.place(s, c[::-1], 1), self.place(s, c[1:], -1)])

    def front_part(self, s, h, n=11, lip=.03, nose=5):
        """The wing ahead of a flap: ends in a hollow, its upper skin reaches a little over the flap."""
        c = .5 * (1 - np.cos(np.linspace(0, np.pi, n)))
        cu, cl = c[c < h - .03], c[c < h - .03]
        top = self.place(s, np.concatenate([[h + lip], [h], cu[::-1]]), 1)
        low = self.place(s, np.concatenate([cl[1:], [h]]), -1)
        a, b = self.place(s, [h + lip], 1)[0] - self.up(s) * self.row(s)[3] * .0022, low[-1]
        back = unit(self.place(s, [1.0], 0)[0] - self.place(s, [0.0], 0)[0])
        deep = np.linalg.norm(b - self.place(s, [h], 1)[0]) * .55
        f = np.linspace(0, 1, nose)[1:-1, None]
        cove = b + (a - b) * f - back * deep * np.sin(f * np.pi) ** .7 - back * np.linalg.norm(a - b) * .15 * f
        return np.concatenate([top, low, cove, a[None]])

    def rear_part(self, s, h, n=6, gap=.006, nose=5):
        """The flap, aileron, elevator or rudder behind it: a round nose and a thin end."""
        c = np.linspace(1, h + gap + .02, n)
        top, low = self.place(s, c, 1), self.place(s, c[::-1], -1)
        a, b = top[-1], low[0]
        fwd = -unit(self.place(s, [1.0], 0)[0] - self.place(s, [0.0], 0)[0])
        g = np.linspace(0, np.pi, nose + 2)[1:-1, None]
        arc = (a + b) / 2 + (a - b) / 2 * np.cos(g) + fwd * np.linalg.norm(a - b) * .48 * np.sin(g)
        return np.concatenate([top, arc, low])

    def hinge(self, s0, s1, h, drop=0.0):
        """Two places of the hinge line and the way between them; drop lowers it by a share of the chord."""
        a, b = (self.place(s, [h + .012], 0)[0] - self.up(s) * self.row(s)[3] * drop for s in (s0, s1))
        return a, b, unit(b - a)


def ribbon(line, normals, width, lift=.0015):
    """A drawn line: a flat strip a little above a face."""
    line, normals = np.asarray(line, float), np.asarray(normals, float)
    d = unit(np.gradient(line, axis=0))
    s = unit(np.cross(d, normals)) * width / 2
    k = len(line)
    p = np.concatenate([line - s, line + s]) + np.tile(normals * lift, (2, 1))
    i = np.arange(k - 1)
    t = np.concatenate([np.stack([i, i + k, i + 1], 1), np.stack([i + 1, i + k, i + k + 1], 1)])
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return p, np.tile(normals, (2, 1)), t[:, ::-1] if (f * np.tile(normals, (2, 1))[t[:, 0]]).sum() < 0 else t


def wing_line(w, ways, side, width):
    """A panel line on a wing: ways of (span, chord share)."""
    q = np.array(ways, float)
    f = np.concatenate([np.linspace(0, 1, 7)[:-1] + k for k in range(len(q) - 1)] + [[len(q) - 1]])
    s, c = np.interp(f, np.arange(len(q)), q[:, 0]), np.interp(f, np.arange(len(q)), q[:, 1])
    p = np.array([w.place(a, [b], side)[0] for a, b in zip(s, c)])
    n = []
    for a, b in zip(s, c):
        u = w.place(a, [min(b + .01, 1)], side)[0] - w.place(a, [max(b - .01, 0)], side)[0]
        v = w.place(a + .02, [b], side)[0] - w.place(a - .02, [b], side)[0]
        k = unit(np.cross(v, u))
        n.append(k if k @ w.up(a) * side > 0 else -k)
    return ribbon(p, np.array(n), width)


# ---------------------------------------------------------------- wheels, fans, lamps, displays
def wheel(r, wide, rim, lod=0, face=1):
    """Tyre with rings and a dished hub, around the X axis; the side to look at is +X."""
    h, sides = wide / 2, 14 if lod else 32
    half = [(rim * .985, h * .62), (rim * 1.03, h * .78), (rim + (r - rim) * .42, h * .99), (r - (r - rim) * .30, h * .97), (r - (r - rim) * .09, h * .76)]
    cut = r * .022
    crown = [(r, h * .34), (r - cut, h * .30), (r, h * .26), (r, h * .05), (r - cut, 0), (r, -h * .05), (r, -h * .26), (r - cut, -h * .30), (r, -h * .34)]
    if lod:
        half, crown = [half[0], half[2], half[4]], []
    prof = half + crown + [(a, -b) for a, b in half[::-1]]
    p, n, t = lathe(prof, sides, 35)
    ang = np.arctan2(p[:, 2], p[:, 1]) / np.pi
    # the seam of the lathe: the last column of every ring closes at one full turn
    col = np.tile(np.arange(sides + 1), len(p) // (sides + 1))
    uv = np.column_stack([col * 2 / sides, .018 + .024 * (p[:, 0] / wide + .5)])
    out = {"tyre": (p, n, t, uv)}
    hub = [(0, h * .50), (rim * .20, h * .50), (rim * .24, h * .44), (rim * .30, h * .20), (rim * .72, h * .14), (rim * .86, h * .34), (rim * .93, h * .66), (rim * .985, h * .66), (rim * .99, h * .60)][::-1]
    parts = [lathe(hub, sides, 30)]
    back = [(rim * .99, -h * .60), (rim * .93, -h * .66), (rim * .84, -h * .30), (0, -h * .26)]
    parts.append(lathe(back, sides, 30))
    out["rim_paint"] = join([_outward(q) for q in parts]) + (None,)
    if not lod:
        holes = []
        for k in range(9):
            a = 2 * np.pi * k / 9
            c = np.array([0, np.cos(a), np.sin(a)]) * rim * .52
            holes.append(rod(c + [h * .10, 0, 0], c + [h * .178, 0, 0], rim * .085, 8))
        out["dark"] = join(holes) + (None,)
        bolts = []
        for k in range(9):
            a = 2 * np.pi * (k + .5) / 9
            c = np.array([0, np.cos(a), np.sin(a)]) * rim * .80
            bolts.append(rod(c + [h * .15, 0, 0], c + [h * .30, 0, 0], .010, 6))
        out["steel"] = join(bolts) + (None,)
    if face < 0:
        turn = np.array([-1.0, 1, -1])
        out = {k: (q[0] * turn, q[1] * turn, q[2], q[3]) for k, q in out.items()}
    return out


def _outward(part):
    """Discs of a wheel face away from its middle."""
    p, n, t = part
    s = np.sign((n[:, 0] * p[:, 0]).sum())
    return part if s >= 0 else (p, -n, t[:, ::-1])


AIR["rim_paint"] = ("livery", (.62, .63, .64))


def put_wheel(m, node, hub, r, wide, rim, face=1):
    for mat, q in wheel(r, wide, rim, m.lod, face).items():
        m.add(node, mat, q[0] + hub, q[1], q[2], q[3], keep=mat == "tyre")


def fan(count, r0, r1, chord, stagger, thick=.012, sweep_=.0, rows=6):
    """Blades around +Z that would push air to -Z. chord, stagger: (root, tip)."""
    out = []
    for k in range(count):
        rr = []
        for f in np.linspace(0, 1, rows):
            r = r0 + (r1 - r0) * f
            c = chord[0] + (chord[1] - chord[0]) * f + (chord[1] + chord[0]) * .10 * np.sin(f * np.pi)
            a = np.radians(stagger[0] + (stagger[1] - stagger[0]) * f)
            way, flat = np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])  # along the chord, across it
            mid = np.array([0, r, sweep_ * np.sin(f * np.pi * .9) - sweep_ * f * .8])
            th = thick * (1 - .7 * f)
            rr.append([mid + way * c * .5, mid + way * c * .1 + flat * (th + c * .05), mid - way * c * .5, mid - way * c * .1 + flat * (c * .05 - th)])
        out.append(move(loft(rr, sharp=40), turn=spin("z", 360 / count * k)))
    return join(out)


def lens(m, node, material, at, toward, r, deep=.03, tint=None, ringed=True):
    """A round lamp in a bowl with a clear cover."""
    turn = aim(toward) @ TO_Z
    s = m.n(20, 8)
    m.add(node, material, *move(lathe([(0, -deep * .35), (r * .55, -deep * .45), (r * .82, -deep * .8)], s, 60), at, turn), tint=tint, mark=1.0 if tint else 0.0)
    if m.lod:
        return
    m.add(node, "chrome", *_flip(move(lathe([(r * .82, -deep * .8), (r * .98, -deep * .1)], s, 60), at, turn)))
    if ringed:
        m.add(node, "steel", *move(lathe([(r * .98, 0.0), (r * 1.10, .002), (r * 1.14, -deep)], s, 40), at, turn))
    m.add(node, "glass_lamp", *move(lathe([(0, r * .12), (r * .6, r * .08), (r * .98, 0)], s, 60), at, turn))


def _flip(part):
    p, n, t = part
    return p, -n, t[:, ::-1]


def dome(m, node, material, at, up, r, high, tint, squash=1.0):
    """A small lamp under a glass cap that stands on the skin."""
    turn = aim(up) @ TO_Z
    a = np.linspace(0, np.pi / 2, 5)
    prof = [(r * np.sin(x), high * np.cos(x)) for x in a]
    m.add(node, material, *move(lathe(prof, m.n(16, 6), 60), at, turn), tint=tint, mark=1.0)
    m.add(node, "dark", *move(lathe([(r * 1.02, .002), (r * 1.18, 0), (r * 1.22, -.02)], m.n(16, 6), 60), at, turn))


INK = dict(sky=(.02, .16, .62), earth=(.24, .10, .02), white=(.85, .88, .9), green=(.05, .75, .12), cyan=(.03, .62, .80), magenta=(.75, .05, .60), amber=(.90, .42, .02), red=(.85, .03, .02), grey=(.10, .11, .12), dim=(.035, .042, .050), black=(.003, .003, .004), yellow=(.9, .75, .03))


class Panel:
    """Instruments drawn with flat glowing shapes. Places run from -1 to 1 across and up; the picture stays crisp at any distance."""

    def __init__(self, m, node, at, turn, size, r=.008, material="screen", frame=True):
        self.m, self.node, self.at, self.turn, self.size, self.mat, self.k = m, node, np.array(at, float), turn, np.array(size, float), material, 0
        if frame:
            m.add(node, "cockpit_dark" if frame is True else frame, *move(slab(rounded(size[0] + .022, size[1] + .022, r + .004), .012, .003, 1), self.at - turn[:, 2] * .0125, turn))
        self.poly(rounded(size[0], size[1], r) / (self.size / 2), "black")

    def poly(self, pts, ink):
        import mapbox_earcut as earcut
        q = np.array(pts, float) * self.size / 2
        c = earcut.triangulate_float64(q, np.array([len(q)], np.uint32)).reshape(-1, 3).astype(int)
        p = np.column_stack([q, np.full(len(q), .0004 + .00025 * self.k)])
        f = np.cross(p[c[:, 1]] - p[c[:, 0]], p[c[:, 2]] - p[c[:, 0]])
        c = np.where(f[:, 2:] > 0, c, c[:, ::-1])
        self.m.add(self.node, self.mat, p @ self.turn.T + self.at, np.tile(self.turn[:, 2], (len(p), 1)), c, np.tile([.5, .5], (len(p), 1)), mark=1.0, tint=INK[ink], keep=True)

    def up(self):
        self.k += 1
        return self

    def rect(self, x0, y0, x1, y1, ink):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ink)

    def line(self, a, b, wide, ink):
        a, b = np.array(a, float), np.array(b, float)
        s = (self.size[0] / self.size[1])
        d = unit((b - a) * [s, 1])
        o = np.array([-d[1], d[0]]) * wide / 2 / np.array([s, 1])
        self.poly([a - o, b - o, b + o, a + o], ink)

    def arc(self, c, r, a0, a1, wide, ink, n=14):
        s = self.size[1] / self.size[0]
        a = np.radians(np.linspace(a0, a1, n))
        o = np.column_stack([np.cos(a) * s, np.sin(a)])
        self.poly(np.concatenate([np.array(c) + o * r, (np.array(c) + o * (r - wide))[::-1]]), ink)

    def disc(self, c, r, ink, n=18):
        s = self.size[1] / self.size[0]
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        self.poly(np.array(c) + np.column_stack([np.cos(a) * s, np.sin(a)]) * r, ink)

    def flight(self):
        """Horizon, speed and height."""
        if self.m.lod:
            self.up().rect(-.55, .02, .55, .72, "sky"), self.rect(-.55, -.72, .55, .02, "earth")
            return
        self.up().poly([(-.52, .06), (.52, -.02), (.52, .62), (.44, .74), (-.44, .74), (-.52, .62)], "sky")
        self.poly([(-.52, .06), (.52, -.02), (.52, -.56), (.44, -.68), (-.44, -.68), (-.52, -.56)], "earth")
        self.up().line((-.52, .06), (.52, -.02), .014, "white")
        for k, w in ((-.36, .16), (-.24, .08), (-.12, .16), (.14, .16), (.26, .08), (.38, .16)):
            self.line((-w, k + .035), (w, k + .005), .010, "white")
        self.arc((0, 0), .70, 35, 145, .012, "white")
        self.rect(-.92, -.72, -.64, .74, "dim"), self.rect(.62, -.72, .90, .74, "dim")
        self.up().line((-.34, -.01), (-.12, -.01), .035, "yellow"), self.line((.12, -.01), (.34, -.01), .035, "yellow"), self.rect(-.02, -.03, .02, .01, "yellow")
        for k in range(-5, 6):
            self.line((-.70, k * .13), (-.64, k * .13), .010, "white"), self.line((.62, k * .13), (.68, k * .13), .010, "white")
        self.up().rect(-.94, -.07, -.66, .07, "black"), self.rect(.64, -.07, .96, .07, "black")
        for x in (-.88, -.82, -.76, .70, .76, .82, .88):
            self.rect(x - .018, -.035, x + .018, .035, "green")
        self.rect(-.5, .82, -.2, .90, "green"), self.rect(-.1, .82, .14, .90, "cyan"), self.rect(.24, .82, .5, .90, "green")
        self.arc((0, -1.42), .66, 50, 130, .014, "white")
        for a in range(55, 130, 15):
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
            self.line((c * .60 * self.size[1] / self.size[0], -1.42 + s * .60), (c * .65 * self.size[1] / self.size[0], -1.42 + s * .65), .012, "white")

    def map(self):
        if self.m.lod:
            self.up().arc((0, -.5), 1.15, 40, 140, .03, "white", 6), self.line((0, -.5), (0, .6), .04, "magenta")
            return
        self.up().poly([(-.75, .15), (-.40, .30), (-.18, .10), (-.36, -.20), (-.78, -.10)], "dim"), self.poly([(.2, -.05), (.55, .05), (.72, -.25), (.34, -.4)], "dim")
        for r in (1.25, .84, .42):
            self.arc((0, -.55), r, 30, 150, .010 if r < 1.2 else .016, "white" if r > 1.2 else "grey")
        for a in range(36, 150, 12):
            c, s, k = np.cos(np.radians(a)), np.sin(np.radians(a)), self.size[1] / self.size[0]
            self.line((c * 1.17 * k, -.55 + s * 1.17), (c * 1.235 * k, -.55 + s * 1.235), .012, "white")
        self.up().line((0, -.55), (0, .05), .016, "magenta"), self.line((0, .05), (.30, .42), .016, "magenta"), self.line((.30, .42), (.22, .70), .016, "magenta")
        for x, y in ((0, .05), (.30, .42), (-.42, .32), (.5, .1)):
            self.poly([(x - .03, y), (x, y - .045), (x + .03, y), (x, y + .045)], "cyan")
        self.poly([(-.05, -.62), (0, -.50), (.05, -.62), (0, -.585)], "yellow")
        self.rect(-.92, .80, -.55, .88, "green"), self.rect(.55, .80, .92, .88, "green"), self.rect(-.12, .84, .12, .94, "white")

    def engine(self):
        if self.m.lod:
            self.up()
            for x in (-.4, .4):
                self.arc((x, .3), .34, -30, 210, .06, "green", 6)
            return
        self.up()
        for x in (-.45, .45):
            for y, r in ((.52, .32), (-.12, .26)):
                self.arc((x, y), r, -30, 210, .022, "white")
                self.arc((x, y), r, -30, 0, .040, "red", 5)
                self.line((x, y), (x + r * .82 * np.cos(np.radians(110)) * self.size[1] / self.size[0], y + r * .82 * np.sin(np.radians(110))), .024, "green")
                self.rect(x + .06, y - .10, x + .24, y - .02, "green")
        for k, ink in enumerate(("green", "green", "cyan", "amber")):
            self.rect(-.80, -.52 - k * .11, -.80 + .5 - .06 * k, -.46 - k * .11, ink), self.rect(.20, -.52 - k * .11, .60 + .05 * k, -.46 - k * .11, "white")

    def text(self, rows, ink="green"):
        self.up()
        for k in range(rows):
            y, rng = .78 - k * 1.56 / max(rows - 1, 1), (k * 37 % 11) / 11
            self.rect(-.85, y - .035, -.85 + .4 + .5 * rng, y + .035, ink if k % 3 else "white")
            if not self.m.lod:
                self.rect(.45 + .3 * rng, y - .035, .85, y + .035, "cyan")

    def dial(self, needle=60, ink="white", span=(-225, 45), marks=10, arcs=()):
        """A round gauge of the old kind."""
        self.up()
        if self.m.lod:
            self.arc((0, 0), .9, span[0], span[1], .10, "grey", 8)
            return
        for a0, a1, c in arcs:
            self.arc((0, 0), .92, a0, a1, .05, c, 8)
        for a in np.linspace(span[0], span[1], marks):
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
            self.line((c * .74, s * .74), (c * .90, s * .90), .045, ink)
        self.up().line((0, 0), (np.cos(np.radians(needle)) * .74, np.sin(np.radians(needle)) * .74), .07, "white")
        self.up().disc((0, 0), .10, "grey", 10)


def cuboid(size, at=(0, 0, 0)):
    """Twelve triangles: what far things are made of."""
    h, parts = np.array(size, float) / 2, []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (1, -1):
            q = np.zeros((4, 3))
            q[:, a], q[:, b], q[:, c] = s * h[a], np.array([-1, 1, 1, -1]) * h[b], np.array([-1, -1, 1, 1]) * h[c]
            n = np.zeros((4, 3))
            n[:, a] = s
            parts.append((q + at, n, np.array([[0, 1, 2], [0, 2, 3]])[:, ::s]))
    return join(parts)


def ruled(rows, sharp=40, caps=True, closed=True):
    return loft(np.array(rows, float), closed_across=closed, caps=caps, sharp=sharp)


def away(part, frm):
    """Turns a sheet so that it faces away from a place."""
    p, n, t = part
    return part if ((p - np.asarray(frm, float)) * n).sum() > 0 else (p, -n, t[:, ::-1])


def toward(part, to):
    p, n, t = part
    return part if ((p - np.asarray(to, float)) * n).sum() < 0 else (p, -n, t[:, ::-1])


def copies(part, places, flips=None):
    """The same piece at many places."""
    p, n, t = part
    k, m = len(places), len(p)
    at = np.asarray(places, float)
    return (p[None] + at[:, None]).reshape(-1, 3), np.tile(n, (k, 1)), (t[None] + np.arange(k)[:, None, None] * m).reshape(-1, 3)
