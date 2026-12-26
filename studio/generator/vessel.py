"""The kit of the vessels: flat plates with holes, tubes, hulls from tables, letters, and the writers of close.glb, near.glb and the fleet levels.
Every part is (p, n, t). `v.add(node, LOOK, part)` hangs it on a node; LOOK is (material of the contract, linear tint)."""
import paths
import json, os, pickle
import mapbox_earcut as earcut
import numpy as np
from fast import openness
from forms import curve, lathe, move, rod, spin  # noqa: F401 (handed on to the designs)
from glb import Glb
from materials import LAMP, LENS, TABLE
from model import box_uv, smooth, weld
from panel import join
from thin import thin

unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

# ------------------------------------------------------------------------------------------------ looks
steel = lambda *c: ("plastic", c)  # painted steel: the one material whose colour is free, in the corners
WHITE, CREAM, OXIDE, DECK, DARK, GREY = steel(.72, .73, .72), steel(.62, .58, .48), steel(.20, .035, .022), steel(.085, .10, .095), steel(.022, .023, .025), steel(.24, .25, .26)
YELLOW, ORANGE, BLACK, ROPE = steel(.72, .42, .02), steel(.72, .13, .012), steel(.010, .010, .011), steel(.36, .30, .20)
IRON, STEEL, BRONZE, CHROME = ("metal", (.16, .16, .165)), ("metal", (.50, .51, .52)), ("metal", (.55, .33, .12)), ("chrome", (.80, .81, .82))
RUBBER, PAINT, GLASS, PANE = ("rubber", (.016, .016, .017)), ("paint", (1, 1, 1)), ("glass_side", (1, 1, 1)), ("glass_front", (1, 1, 1))
lamp = lambda n, c=None: ("lamp_" + n, c or LENS["lamp_" + n])
ROOM = lamp("cabin", (.060, .052, .042))  # the room behind a pane: dark by day, lit with the cabin lamps
CEILING = lamp("cabin")
RED_SIDE, GREEN_SIDE, WHITE_LAMP = lamp("tail", (.42, .010, .008)), lamp("position", (.004, .34, .10)), lamp("position")


# ------------------------------------------------------------------------------------------------ solids
def quads(q):
    q = np.asarray(q, float).reshape(-1, 4, 3)
    n = unit(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]))
    k = np.arange(len(q))[:, None] * 4
    return q.reshape(-1, 3), np.repeat(n, 4, 0), np.concatenate([k + [0, 1, 2], k + [0, 2, 3]], 1).reshape(-1, 3)


def leaf(q, thick=.012):
    """A thin plate seen from both sides."""
    q = np.asarray(q, float).reshape(-1, 4, 3)
    n = unit(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]))[:, None] * thick / 2
    faces = [q + n, (q - n)[:, ::-1]]
    if thick > .025:  # thick enough to show its edges
        a, b = q, np.roll(q, -1, 1)
        rim = np.stack([a - n, b - n, b + n, a + n], 2).reshape(-1, 4, 3)
        faces.append(rim[np.linalg.norm(rim[:, 1] - rim[:, 0], axis=1) > 1e-6])
    return quads(np.concatenate(faces))


FACES = {"+x": ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), "-x": ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), "+y": ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)),
         "-y": ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), "+z": ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), "-z": ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0))}


def cube(lo, hi, skip=""):
    """A plain box between two corners. skip: faces that nobody sees, as "-y +x"."""
    a, b = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
    return quads([[a + (b - a) * np.array(c) for c in f] for k, f in FACES.items() if k not in skip])


def block(at, size, skip=""):
    at, h = np.array(at, float), np.array(size, float) / 2
    return cube(at - h, at + h, skip)


def cubes(at, size, skip=""):
    """Many equal boxes."""
    p, n, t = block((0, 0, 0), size, skip)
    at = np.asarray(at, float).reshape(-1, 3)
    k = np.arange(len(at))[:, None, None]
    return (at[:, None] + p).reshape(-1, 3), np.tile(n, (len(at), 1)), (t[None] + k * len(p)).reshape(-1, 3)


def tubes(a, b, r, sides=6, caps=False):
    """Straight round bars from each a to each b."""
    a, b = np.asarray(a, float).reshape(-1, 3), np.asarray(b, float).reshape(-1, 3)
    d = unit(b - a)
    up = np.where(np.abs(d[:, 1:2]) > .9, [[1.0, 0, 0]], [[0, 1.0, 0]])
    s = unit(np.cross(up, d))
    u = np.cross(d, s)
    w = np.linspace(0, 2 * np.pi, sides, endpoint=False) + np.pi / sides
    out = s[:, None] * np.cos(w)[None, :, None] + u[:, None] * np.sin(w)[None, :, None]
    p = np.stack([a[:, None] + out * r, b[:, None] + out * r], 1).reshape(-1, 3)
    n = np.stack([out, out], 1).reshape(-1, 3)
    i, j = np.arange(sides), (np.arange(sides) + 1) % sides
    t = np.concatenate([np.stack([i, j, j + sides], 1), np.stack([i, j + sides, i + sides], 1)])
    parts = [(p, n, (t[None] + np.arange(len(a))[:, None, None] * 2 * sides).reshape(-1, 3))]
    if caps:
        fan = np.stack([np.zeros(sides - 2, int), np.arange(1, sides - 1), np.arange(2, sides)], 1)
        k = np.arange(len(a))[:, None, None] * sides
        parts += [((a[:, None] + out * r).reshape(-1, 3), np.repeat(-d, sides, 0), (fan[None, :, ::-1] + k).reshape(-1, 3)), ((b[:, None] + out * r).reshape(-1, 3), np.repeat(d, sides, 0), (fan[None] + k).reshape(-1, 3))]
    return join(parts)


def way(points, r, sides=6, closed=False, caps=False):
    """A tube through points with straight pieces, mitred at each bend."""
    q = np.asarray(points, float)
    m = len(q)
    prev, nxt = np.roll(q, 1, 0), np.roll(q, -1, 0)
    a, b = unit(q - prev), unit(nxt - q)
    if not closed:
        a[0], b[-1] = b[0], a[-1]
    d = unit(a + b)
    open_ = np.minimum(1 / np.maximum((d * b).sum(1), .5), 2)
    v = np.array([0, 1.0, 0]) if abs(d[0][1]) < .9 else np.array([1.0, 0, 0])
    s = np.empty_like(q)
    for i in range(m):
        v = unit(v - (v @ d[i]) * d[i])
        s[i] = v
    side = np.cross(s, d)
    w = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    bend = unit(b - a)
    out = side[:, None] * np.cos(w)[None, :, None] + s[:, None] * np.sin(w)[None, :, None]
    wide = out + bend[:, None] * ((out * bend[:, None]).sum(2, keepdims=True) * (open_ - 1)[:, None, None])
    p = (q[:, None] + wide * r).reshape(-1, 3)
    i = np.arange(m * sides).reshape(m, sides)
    e, f = (i, np.roll(i, -1, 0)) if closed else (i[:-1], i[1:])
    k = np.stack([e.ravel(), np.roll(e, -1, 1).ravel(), np.roll(f, -1, 1).ravel(), f.ravel()], 1)
    t = np.concatenate([k[:, [0, 1, 2]], k[:, [0, 2, 3]]])
    n = out.reshape(-1, 3)
    g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if (g * n[t[:, 0]]).sum() < 0:
        t = t[:, ::-1]
    parts = [(p, n, t)]
    if caps and not closed:
        for k_, sgn in ((0, -1), (m - 1, 1)):
            ring = p.reshape(m, sides, 3)[k_]
            fan = np.stack([np.zeros(sides - 2, int), np.arange(1, sides - 1), np.arange(2, sides)], 1)
            g = np.cross(ring[1] - ring[0], ring[2] - ring[0]) @ (d[k_] * sgn)
            parts.append((ring, np.tile(d[k_] * sgn, (sides, 1)), fan if g > 0 else fan[:, ::-1]))
    return join(parts)


def rrect(w, h, r, k=2, at=(0, 0)):
    """A rounded rectangle, counter-clockwise."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    if r <= 0:
        return np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]) + at
    out = []
    for i, (x, y) in enumerate(((w / 2 - r, -h / 2 + r), (w / 2 - r, h / 2 - r), (-w / 2 + r, h / 2 - r), (-w / 2 + r, -h / 2 + r))):
        a = np.radians(-90 + 90 * i + np.linspace(0, 90, k + 1))
        out.append(np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1))
    return np.concatenate(out) + at


class Frame:
    """A flat place: origin, right, up; it faces right x up."""

    def __init__(self, o, u, v):
        self.o, self.u = np.array(o, float), unit(np.array(u, float))
        self.v = unit(np.array(v, float) - (np.array(v, float) @ self.u) * self.u)
        self.n = np.cross(self.u, self.v)

    def at(self, q, z=0.0):
        q = np.asarray(q, float)
        return self.o + q[..., :1] * self.u + q[..., 1:2] * self.v + self.n * np.asarray(z)[..., None] if np.ndim(z) else self.o + q[..., :1] * self.u + q[..., 1:2] * self.v + self.n * z

    def put(self, part):
        """A part drawn around the origin with x right, y up, z out."""
        p, n, t = part
        m = np.stack([self.u, self.v, self.n])
        return p @ m + self.o, n @ m, t


def flat(frame, outer, holes=(), z=0.0, back=False):
    """A flat polygon with holes."""
    ccw = lambda r: r if ((r[:, 0] * np.roll(r[:, 1], -1) - r[:, 1] * np.roll(r[:, 0], -1)).sum() > 0) else r[::-1]
    rings = [ccw(np.asarray(outer, float))] + [ccw(np.asarray(h, float)) for h in holes]
    q = np.concatenate(rings)
    t = earcut.triangulate_float64(q, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int)
    a, b, c = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t = np.where((s < 0)[:, None], t[:, ::-1], t)[np.abs(s) > 1e-9]
    return frame.at(q, z), np.tile(-frame.n if back else frame.n, (len(q), 1)), t[:, ::-1] if back else t


def side_of(frame, ring, z0, z1, inward=False):
    """The band between two depths along a closed outline; inward: seen from inside the outline."""
    z0, z1 = min(z0, z1), max(z0, z1)
    r = np.asarray(ring, float)
    if (r[:, 0] * np.roll(r[:, 1], -1) - r[:, 1] * np.roll(r[:, 0], -1)).sum() < 0:
        r = r[::-1]
    a, b = r, np.roll(r, -1, 0)
    q = np.stack([frame.at(a, z0), frame.at(b, z0), frame.at(b, z1), frame.at(a, z1)], 1)
    return quads(q[:, ::-1] if inward else q)


def between(frame, inner, outer, z0, z1):
    """A flat or leaning ring from one outline to another of the same count."""
    a, b = np.asarray(inner, float), np.asarray(outer, float)
    return quads(np.stack([frame.at(a, z0), frame.at(b, z1), frame.at(np.roll(b, -1, 0), z1), frame.at(np.roll(a, -1, 0), z0)], 1))


def torus(at, r, tube, axis=(0, 0, 1), around=16, sides=6):
    z = unit(np.array(axis, float))
    x = unit(np.cross((0, 1, 0), z)) if abs(z[1]) < .9 else np.array([1.0, 0, 0])
    y = np.cross(z, x)
    a, b = np.linspace(0, 2 * np.pi, around, endpoint=False), np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
    n = ring[:, None] * np.cos(b)[None, :, None] + z * np.sin(b)[None, :, None]
    p = np.array(at, float) + ring[:, None] * r + n * tube
    i = np.arange(around * sides).reshape(around, sides)
    k = np.stack([i, np.roll(i, -1, 0), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 1)], 2).reshape(-1, 4)
    return p.reshape(-1, 3), n.reshape(-1, 3), np.concatenate([k[:, [0, 1, 2]], k[:, [0, 2, 3]]])


def sheet(g, flip=False, sharp=None):
    """A grid of places [i, j] as a smooth skin; it faces d/di x d/dj."""
    g = np.asarray(g, float)
    i = np.arange(g.shape[0] * g.shape[1]).reshape(g.shape[:2])
    k = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], 2).reshape(-1, 4)
    t = np.concatenate([k[:, [0, 1, 2]], k[:, [0, 2, 3]]])
    p = g.reshape(-1, 3)
    t = t[:, ::-1] if flip else t
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    keep = np.linalg.norm(f, axis=1) > 1e-9
    return smooth(p, t[keep], sharp)


def ball(at, r, around=12, rows=6, low=-90, high=90):
    a, b = np.linspace(0, 2 * np.pi, around + 1), np.radians(np.linspace(low, high, rows + 1))
    d = np.stack([np.cos(b)[:, None] * np.sin(a), np.sin(b)[:, None] * np.ones_like(a), np.cos(b)[:, None] * np.cos(a)], 2)
    i = np.arange(d.shape[0] * d.shape[1]).reshape(d.shape[:2])
    k = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4)
    p = d.reshape(-1, 3) * np.array(r, float) + at
    t = np.concatenate([k[:, [0, 1, 2]], k[:, [0, 2, 3]]])
    f = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1)
    return p, unit(d.reshape(-1, 3) / np.array(r, float) * np.ones(3)), t[f > 1e-9]


def about(part):
    """The part turned by half a turn about the upright axis: the other end of a double-ended vessel."""
    return (part[0] * [-1, 1, -1], part[1] * [-1, 1, -1], *part[2:])


def mirror(part):
    return (part[0] * [-1, 1, 1], part[1] * [-1, 1, 1], part[2][:, ::-1], *part[3:])


_words = None


def words(text, high, font="/usr/share/fonts/opentype/inter/Inter-Bold.otf", wide=1.0, fine=1):
    """Letters as flat triangles, middle at the origin: (q, t). Made once by Blender and kept in the work folder."""
    global _words
    file = paths.WORK + "words.pkl"
    if _words is None:
        _words = pickle.load(open(file, "rb")) if os.path.exists(file) else {}
    key = (text, font, fine)
    if key not in _words:
        import bpy
        c = bpy.data.curves.new("w", "FONT")
        c.body, c.resolution_u, c.fill_mode = text, fine, "FRONT"
        c.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new("w", c)
        me = o.to_mesh()
        me.calc_loop_triangles()
        q = np.array([v.co[:2] for v in me.vertices], float)
        t = np.array([x.vertices[:] for x in me.loop_triangles], int)
        a, b, d = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]
        s = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (d[:, 0] - a[:, 0])
        t = np.where((s < 0)[:, None], t[:, ::-1], t)
        q -= (q.min(0) + q.max(0)) / 2
        _words[key] = (q / np.ptp(q[:, 1]), t)
        pickle.dump(_words, open(file, "wb"))
    q, t = _words[key]
    return q * [high * wide, high], t


def sticker(frame, name, wide, at=(0, 0), z=.004, cells=1):
    """A mark of the shared livery picture on a flat place."""
    import signs
    p, n, t, uv = signs.quad((0, 0, 0), (1, 0, 0), (0, 1, 0), wide, signs.mark(name), across=cells)
    q = frame.put((p + [at[0], at[1], z], n, t))
    return (*q, uv)


CHART, CARD = (.09, 0, .66, 1), (.66, 0, 1, 1)  # parts of the shared screen picture


def display(frame, wide, high, at=(0, 0), z=.004, box=CHART):
    p, n, t = quads([[(-wide / 2, -high / 2, 0), (wide / 2, -high / 2, 0), (wide / 2, high / 2, 0), (-wide / 2, high / 2, 0)]])
    q = frame.put((p + [at[0], at[1], z], n, t))
    u0, v0, u1, v1 = box
    return (*q, np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)]))


def write(frame, text, high, z=.004, **k):
    q, t = words(text, high, **k)
    return frame.at(q, z), np.tile(frame.n, (len(q), 1)), t


# ------------------------------------------------------------------------------------------------ hull
def table(xs, ys, soft=True):
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(xs, ys, extrapolate=False)
    lo, hi = xs[0], xs[-1]
    return lambda x: f(np.clip(x, lo, hi))


class Hull:
    """Half breadths from tables over the height: where each waterline starts and ends, how long its ends are and how full."""

    def __init__(self, half, keel, bilge, stem, stern, entry, run, full_f, full_a, transom, m=1.8, m2=2.0, bulb=None):
        self.B, self.keel, self.bilge, self.m, self.m2, self.bulb = half, keel, bilge, m, m2, bulb
        self.stem_, self.stern, self.entry, self.run, self.kf, self.ka, self.transom = (table(*zip(*q)) for q in (stem, stern, entry, run, full_f, full_a, transom))

    def mid(self, y):
        d = np.clip(y - self.keel, 0, self.bilge)
        return self.B - self.bilge + np.sqrt(np.maximum(self.bilge ** 2 - (self.bilge - d) ** 2, 0))

    def nose(self, y):
        if not self.bulb:
            return np.full(np.shape(y), -1e9)
        yc, hy, z0, long, _ = self.bulb
        q = 1 - ((y - yc) / hy) ** 2
        return np.where(q > 0, z0 + long * np.sqrt(np.maximum(q, 0)), -1e9)

    def stem(self, y):
        return np.maximum(self.stem_(y), self.nose(y))

    def half(self, y, z):
        y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))
        u = np.clip((self.stem_(y) - z) / self.entry(y), 0, 1)
        w = np.clip((z - self.stern(y)) / self.run(y), 0, 1)
        f = np.maximum(1 - (1 - u) ** self.m, 0) ** self.kf(y)
        bt = self.transom(y)
        g = bt + (1 - bt) * np.maximum(1 - (1 - w) ** self.m2, 0) ** self.ka(y)
        b = self.mid(y) * f * g
        if self.bulb:
            yc, hy, z0, long, r = self.bulb
            q = 1 - ((y - yc) / hy) ** 2 - np.where(z > z0, ((z - z0) / long) ** 2, ((z - z0) / (long * 3)) ** 2)
            c = r * np.sqrt(np.maximum(q, 0))
            b = (b ** 4 + c ** 4) ** .25
        return b

    def band(self, y0, y1, rows, cols, z0=None, top=None):
        """Port side between two heights. y1 may be a function of z when top is given (from z0 forward). Returns the grid [column, row]."""
        s = (1 - np.cos(np.linspace(0, np.pi, cols))) / 2
        s = s * .55 + np.linspace(0, 1, cols) * .45
        r = np.linspace(0, 1, rows) if np.ndim(rows) == 0 else np.asarray(rows)
        if top is None:
            y = np.repeat((y0 + (y1 - y0) * r)[None], cols, 0)
            a = self.stern(y) if z0 is None else np.full_like(y, z0)
            z = a + (self.stem(y) - a) * s[:, None]
        else:
            s = np.linspace(0, 1, cols) ** .8
            y = np.repeat((y0 + 0 * r)[None], cols, 0)
            for _ in range(12):
                z = z0 + (self.stem(y) - z0) * s[:, None]
                y = y0 + (top(z) - y0) * r
        return np.stack([self.half(y, z), y, z], 2)

    def edge(self, y, z0, z1, count):
        """The outline at one height (y may be a function of z): places on the port side."""
        z = np.linspace(z0, z1, count)
        h = y(z) if callable(y) else np.full(count, float(y))
        return np.stack([self.half(h, z), h, z], 1)


class DoubleHull(Hull):
    """The same at both ends: the tables tell the aft half, and each waterline ends as wide as `transom` says."""

    def __init__(self, half, keel, bilge, end, run, full, blunt, m=2.0):
        far = [(-99, 999), (99, 999)]
        super().__init__(half, keel, bilge, far, end, [(-99, 1), (99, 1)], run, [(-99, 1), (99, 1)], full, blunt, m2=m)

    def half(self, y, z):
        return super().half(y, -np.abs(z))

    def stem(self, y):
        return -self.stern(y)

    def end(self, y0, y1, rows, across=5):
        """The leaning plate that closes the aft end."""
        y = np.linspace(y0, y1, rows)
        z = self.stern(y)
        b = self.half(y, z + 1e-6)
        part = sheet(np.stack([np.stack([b * q, y, z], 1) for q in np.linspace(-1, 1, across)]))
        return part if part[1][:, 2].sum() < 0 else sheet(np.stack([np.stack([b * q, y, z], 1) for q in np.linspace(-1, 1, across)]), flip=True)


def skin(grid, sharp=None):
    """A hull band [column aft to fore, row low to high] on both sides, facing outward."""
    a = sheet(grid, flip=False, sharp=sharp)
    if (a[1][:, 0]).sum() < 0:
        a = sheet(grid, flip=True, sharp=sharp)
    return join([a, mirror(a)])


def deck_plate(edge, up=True, inner=None):
    """Plating across the ship between the port outline and its mirror image, with a strip along the edge."""
    e = np.asarray(edge, float)
    x = np.stack([e[:, 0], np.maximum(e[:, 0] - (inner or 1.2), 0), -np.maximum(e[:, 0] - (inner or 1.2), 0), -e[:, 0]], 1)
    g = np.stack([x, np.repeat(e[:, 1:2], 4, 1), np.repeat(e[:, 2:3], 4, 1)], 2)
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], 2).reshape(-1, 4, 3)
    q = q[np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1) > 1e-6]
    p, n, t = quads(q)
    if (n[:, 1].sum() > 0) != up:
        n, t = -n, t[:, ::-1]
    return p, n, t


# ------------------------------------------------------------------------------------------------ the vessel and its files
class Vessel:
    def __init__(self, lod=0):
        self.lod, self.nodes, self.pieces, self.shared, self.turned, self.parts = lod, {"vehicle": (np.zeros(3), None, None)}, [], {}, {}, []

    def node(self, name, at=(0, 0, 0), parent="vehicle", mesh=None, turned=False):
        """turned: a seat that looks aft (True), or by how many degrees it is turned about Y."""
        if turned:
            self.turned[name] = 180.0 if turned is True else float(turned)
        self.nodes[name] = (np.array(at, float), parent, mesh)
        return name

    def add(self, node, look, part, tint=None):
        """tint: one colour for each corner, instead of the look's. part may bring its own places in a picture as a fourth."""
        p, n, t = (np.asarray(q) for q in part[:3])
        if len(t):
            f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
            whole = np.linalg.norm(f, axis=1) > 1e-10  # no empty triangles, and a true normal where a fold left none
            t, f = t[whole], f[whole]
            lost = np.linalg.norm(n, axis=1) < .9
            if lost.any():
                n = np.array(n, float)
                for k in range(3):
                    n[t[lost[t[:, k]], k]] = unit(f[lost[t[:, k]]])
                n[np.linalg.norm(n, axis=1) < .9] = (0, 1, 0)
            c = np.tile(np.array(look[1], float), (len(p), 1)) if tint is None else tint
            self.pieces.append((node, look[0], np.asarray(p, float), np.asarray(n, float), np.asarray(t, int), c, np.asarray(part[3], float) if len(part) > 3 else np.zeros((len(p), 2))))

    def both(self, node, look, part):
        self.add(node, look, part)
        self.add(node, look, mirror(part))

    def triangles(self):
        own = sum(len(q[4]) for q in self.pieces if q[0] in self.nodes)
        size = {k: sum(len(q[4]) for q in self.pieces if q[0] == k) for k in self.shared}
        return own + sum(size[m] for _, _, m in self.nodes.values() if m)

    def tally(self):
        out = {}
        for q in self.pieces:
            k = q[0]
            times = sum(1 for _, _, m in self.nodes.values() if m == k) if k in self.shared else 1
            out[k] = out.get(k, 0) + len(q[4]) * times
        return dict(sorted(out.items(), key=lambda x: -x[1]))

    def box(self, outside=()):
        """Lowest and highest corner of the whole, without the nodes in `outside`."""
        p = [q[2] for q in self.pieces if q[0] not in self.shared and q[0] not in outside]
        for name, (at, _, m) in self.nodes.items():
            p += [q[2] + at for q in self.pieces if m and q[0] == m and name not in outside]
        p = np.concatenate(p)
        return p.min(0).tolist(), p.max(0).tolist()

    def groups(self):
        out = {}
        for node, mat, p, n, t, c, uv in self.pieces:
            out.setdefault((node, mat), []).append((p, n, t, c, uv))
        done = {}
        for k, parts in out.items():
            at = np.cumsum([0] + [len(q[0]) for q in parts[:-1]])
            p, n, c, uv = (np.concatenate([q[j] for q in parts]) for j in (0, 1, 3, 4))
            t = np.concatenate([q[2] + a for q, a in zip(parts, at)])
            key = np.concatenate([np.round(p, 4), np.round(n, 2), np.round(c, 3), np.round(uv, 4)], 1)
            _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
            t = back.reshape(-1)[t]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            done[k] = (p[first], n[first], t, c[first], uv[first])
        return done

    def save(self, path, name, reach=1.6, rays=32):
        groups = self.groups()
        glassy = lambda k: k[1].startswith(("glass", "lamp"))
        solid = [q for k, q in groups.items() if not glassy(k) and k[0] not in self.shared]
        at = np.cumsum([0] + [len(q[0]) for q in solid[:-1]])
        sv, st = np.concatenate([q[0] for q in solid]), np.concatenate([q[2] + a for q, a in zip(solid, at)])
        g, ids, meshes = Glb(), {}, {}
        def prims(node, base):
            out = []
            for (nd, mat), (p, n, t, c, own) in groups.items():
                if nd != node or not len(t):
                    continue
                if glassy((nd, mat)):
                    ao = np.ones(len(p))
                else:
                    q = quads_soup(groups, node) if node in self.shared else (sv, st)
                    ao = openness(p, n, q[0], q[1], rays, reach if node not in self.shared else .5)
                    e = np.linalg.norm(p[t] - p[np.roll(t, -1, 1)], axis=2).mean(1)
                    big, many = np.zeros(len(p)), np.zeros(len(p))
                    for k in range(3):
                        np.add.at(big, t[:, k], e), np.add.at(many, t[:, k], 1)
                    ao = 1 - (1 - ao) * np.clip(1.8 / np.maximum(big / np.maximum(many, 1), 1e-3), .12, 1) * .85  # a corner speaks only for its neighbourhood
                colour = np.uint8(np.clip(np.round(np.column_stack([np.clip(c, 0, 1), ao]) * 255), 0, 255))
                uv = own if "picture" in TABLE.get(mat, {}) else box_uv(p, n) if "detail" in TABLE.get(mat, {}) or mat.startswith(("paint", "lamp")) else None
                for q in chunks(t):  # no piece over 65,535 corners
                    used, inv = np.unique(q, return_inverse=True)
                    out.append(g.primitive(mat, p[used] - base, n[used], inv.reshape(-1, 3), None if uv is None else uv[used], None, colour[used], plain(mat)))
            return out
        def place(node):
            if node in ids:
                return ids[node]
            where, parent, mesh = self.nodes[node]
            up = place(parent) if parent else None
            base = self.nodes[parent][0] if parent else np.zeros(3)
            ids[node] = g.node(node, where - base, up, prims(node, where) or None)
            if node in self.turned:
                g.j["nodes"][ids[node]]["rotation"] = [0, float(np.sin(np.radians(self.turned[node] / 2))), 0, float(np.cos(np.radians(self.turned[node] / 2)))]
            if mesh:
                if mesh not in meshes:
                    g.j["meshes"].append(dict(name=mesh, primitives=prims(mesh, np.zeros(3))))
                    meshes[mesh] = len(g.j["meshes"]) - 1
                g.j["nodes"][ids[node]]["mesh"] = meshes[mesh]
            return ids[node]
        for node in self.nodes:
            place(node)
        g.j["asset"]["extras"] = dict(vehicle=name)
        size = g.save(path)
        print(os.path.basename(path), self.triangles(), "triangles", len({k[1] for k in groups}), "materials", round(size / 1e6, 2), "MB")


def quads_soup(groups, node):
    q = [x for k, x in groups.items() if k[0] == node and not k[1].startswith(("glass", "lamp"))]
    at = np.cumsum([0] + [len(x[0]) for x in q[:-1]])
    return np.concatenate([x[0] for x in q]), np.concatenate([x[2] + a for x, a in zip(q, at)])


def chunks(t, most=20000):
    return [t[i:i + most] for i in range(0, len(t), most)]


def plain(mat):
    """What a viewer without our shaders shows."""
    if mat in LAMP:
        return dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.12))
    e = TABLE.get(mat, {})
    look = dict(pbrMetallicRoughness=dict(baseColorFactor=[*e.get("color", (1, 1, 1)), 1], metallicFactor=float(e.get("metallic", 0)), roughnessFactor=float(e.get("roughness", .6))))
    if mat == "paint":
        look["pbrMetallicRoughness"]["baseColorFactor"] = [.012, .055, .14, 1]
    if mat.startswith("glass"):
        look["pbrMetallicRoughness"]["baseColorFactor"] = [*[c * .1 for c in e["tint"]], 1 - e["through"]]
        look.update(alphaMode="BLEND", doubleSided=True)
    return look


def weathered(p, base, amount=.10, seed=3, streak=.35):
    """Soft blotches and streaks that run down, as a colour for each corner."""
    r = np.random.default_rng(seed)
    a, b = r.uniform(0, 6.28, 8), r.uniform(.15, 1.6, 8)
    c = np.zeros(len(p))
    for k in range(8):
        c += np.sin(p[:, 2] * b[k] + p[:, 1] * b[k] * streak + a[k]) * np.sin(p[:, 1] * b[7 - k] * streak + a[7 - k])
    return np.array(base, float) * (1 + amount * np.clip(c / 2.5, -1, 1))[:, None]


def entry_file(path, **k):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(k, open(path, "w", encoding="utf8"), indent=1, ensure_ascii=False)


# ------------------------------------------------------------------------------------------------ the levels of the fleet
class Few:
    """medium, far and distant: one mesh of one material; each corner tells its part (0 own colour, 1 paint, 2 lamps ahead, 3 red lamps, 4 glass, 11 lit at night)."""

    def __init__(self):
        from fleet import Fleet
        self.f = Fleet()

    def add(self, part, colour=(1, 1, 1), tag=0):
        p, n, t = part[:3]
        if len(t):
            self.f.add(p, n, t, tag, colour=tuple(colour) if np.ndim(colour) == 1 else np.asarray(colour))

    def both(self, part, colour=(1, 1, 1), tag=0):
        self.add(part, colour, tag), self.add(mirror(part), colour, tag)

    def save(self, path, most):
        n = self.f.triangles()
        assert n <= most, f"{path}: {n} triangles, {most} at most"
        print(os.path.basename(path), n, "triangles", self.f.save(path) // 1024, "KB")


SEEN, LIT = (.030, .038, .042), (.055, .055, .055)  # a pane at a distance; one that is lit at night
