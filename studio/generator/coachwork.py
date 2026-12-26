"""The hull of a bus or coach: one smooth surface around the body, and panels cut out of it.
Places on it are (s, v): s runs round the waist from the middle of the nose (0) over the left side (+) and the right side (-) to the middle of the
tail (+-half); v is the height up to the roof's shoulder and goes on over the roof to its middle line. Regions are shapely polygons in (s, v)."""
import numpy as np
import mapbox_earcut as earcut
import shapely
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from scipy.interpolate import CubicSpline, PchipInterpolator
from model import facing
from panel import join
from skin import unit

COARSE = 0


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


class Hull:
    def __init__(self, length, width, height, bow=(9, 4), corner=(.78, .44), top=2.30, roundness=3.3, tuck=.022, tumble=.030, lean_f=((.28, .05), (.55, 0), (1.0, .02), (2.4, .20), (3.2, .34)), lean_r=((.28, .06), (.6, 0), (1.3, .015), (2.4, .10), (3.2, .2)), bottom=.28, wrap=.55):
        self.length, self.width, self.height, self.top, self.bottom = length, width, height, top, bottom
        self.half_w, self.tuck, self.tumble = width / 2, tuck, tumble
        # the outline in plan, by its turning angle
        ds = .002
        def end(bow_deg, arc):
            b = np.radians(bow_deg)
            def run(lb):
                a = np.arange(0, lb, ds)
                c = np.arange(0, arc + ds / 2, ds)
                th = np.concatenate([b * (a / lb) if lb > 0 else a, b + (np.pi / 2 - b) * ((c / arc) * .35 + .65 * ease(c / arc))])
                x = np.concatenate([[0], np.cumsum(np.cos((th[1:] + th[:-1]) / 2)) * ds])
                z = np.concatenate([[0], np.cumsum(np.sin((th[1:] + th[:-1]) / 2)) * ds])
                return x, z, th
            lo, hi = .1, self.half_w
            for _ in range(40):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if run(m)[0][-1] < self.half_w else (lo, m)
            return run(lo)
        xf, zf, tf = end(bow[0], corner[0])
        xr, zr, tr = end(bow[1], corner[1])
        self.z_a, self.z_b = length / 2 - zf[-1], -length / 2 + zr[-1]  # the straight side lies between
        self.s_a = (len(xf) - 1) * ds
        self.s_b = self.s_a + self.z_a - self.z_b
        self.half = self.s_b + (len(xr) - 1) * ds
        s = np.concatenate([np.arange(len(xf)) * ds, np.linspace(self.s_a, self.s_b, 200)[1:-1], self.s_b + np.arange(len(xr)) * ds])
        x = np.concatenate([xf, np.full(198, self.half_w), xr[::-1]])
        z = np.concatenate([length / 2 - zf, np.linspace(self.z_a, self.z_b, 200)[1:-1], -length / 2 + zr[::-1]])
        self._s, self._x, self._z = s, x, z
        pick = np.unique(np.concatenate([np.arange(0, len(s), 6), [len(s) - 1]]))
        self.fx, self.fz = CubicSpline(s[pick], x[pick]), CubicSpline(s[pick], z[pick])
        # the spine the roof runs to: blunt ends, joined softly to the straight part
        d = min(1.1, (self.z_a - self.z_b) / 4)
        q = np.linspace(0, self.half, 4001)
        rate = ease((q - self.s_a) / d) * (1 - ease((q - self.s_b + d) / d))
        m = np.concatenate([[0], np.cumsum((rate[1:] + rate[:-1]) / 2) * (q[1] - q[0])])
        self.fm = CubicSpline(q[::8], (self.z_a - d / 2 - m)[::8])
        # ahead: how much a place belongs to the nose or the tail
        self.nose = lambda a: 1 - ease((a - self.s_a * wrap) / (self.s_a * (1 - wrap)))
        self.tail = lambda a: ease((a - self.s_b) / ((self.half - self.s_b) * .6))
        self.lean_f, self.lean_r = PchipInterpolator(*zip(*lean_f)), PchipInterpolator(*zip(*lean_r))
        # the profile across: wall, then a superellipse over the roof
        a = np.linspace(0, np.pi / 2, 3000)
        e = 2 / roundness
        X, Y = np.maximum(np.cos(a), 0) ** e, top + (height - top) * np.sin(a) ** e
        way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X * self.half_w), np.diff(Y)))])
        self.v_top = top + way[-1]
        vv = np.linspace(0, way[-1], 1200)
        vv = np.concatenate([np.linspace(-.6, 0, 60)[:-1], vv])
        kx, ky = np.where(vv < 0, 1, np.interp(vv, way, X)), np.where(vv < 0, top + vv, np.interp(vv, way, Y))
        g = np.exp(-np.linspace(-2, 2, 25) ** 2)
        g /= g.sum()
        soft = lambda q: np.concatenate([q[:12], np.convolve(q, g, "valid"), q[-12:]])
        self.kx, self.ky = PchipInterpolator(top + vv, soft(kx)), PchipInterpolator(top + vv, soft(ky))
        self.lines()

    def lines(self):
        """Where cells of the skin end: close together where it bends."""
        k = 2.2 if COARSE else 1.0
        n = lambda a, b, step: np.linspace(a, b, max(2, int(np.ceil((b - a) / (step * k))) + 1))
        half = np.concatenate([n(0, self.s_a * .5, .11), n(self.s_a * .5, self.s_a, .032)[1:], n(self.s_a, self.s_a + 1.2, .2)[1:], n(self.s_a + 1.2, self.s_b - 1.2, .9)[1:], n(self.s_b - 1.2, self.s_b, .2)[1:], n(self.s_b, self.half - .72, .030)[1:] if self.half - .72 > self.s_b + .05 else [], []])
        half = np.concatenate([half, n(half[-1], self.half, .11)[1:]])
        half = np.unique(np.round(half, 6))
        one = np.unique(np.concatenate([-half, half]))
        self.u = np.unique(np.round(np.concatenate([one, one[1:] + 2 * self.half]), 6))
        self.v = np.unique(np.round(np.concatenate([n(self.bottom - .1, .80, .07), n(.80, self.top, .16), n(self.top, self.top + 1.0, .034), n(self.top + 1.0, self.v_top, .10)]), 6))

    def place(self, s, v):
        s, v = np.asarray(s, float), np.asarray(v, float)
        s = (s + self.half) % (2 * self.half) - self.half
        a, sign = np.abs(s), np.where(s < 0, -1.0, 1.0)
        over = v > self.top - .5
        k = np.where(over, self.kx(np.clip(v, self.top - .59, self.v_top)), 1.0)
        y = np.where(over, self.ky(np.clip(v, self.top - .59, self.v_top)), v)
        k = k * (1 - self.tuck * np.clip((.80 - y) / .5, 0, 2) ** 2 - self.tumble * ease((y - .9) / 2.6))
        x, z, m = self.fx(a), self.fz(a), self.fm(a)
        z = m + (z - self.nose(a) * self.lean_f(y) + self.tail(a) * self.lean_r(y) - m) * k  # the lean fades towards the spine, or the roof would fold
        return np.stack([x * k * sign, y, z], -1)

    def normal(self, s, v):
        h = .004
        v = np.minimum(np.asarray(v, float), self.v_top - .012)
        a = self.place(np.asarray(s) + h, v) - self.place(np.asarray(s) - h, v)
        b = self.place(s, v + h) - self.place(s, v - h)
        return unit(np.cross(a, b))

    def at(self, s, v, off=0.0):
        return self.place(s, v) + self.normal(s, v) * np.asarray(off, float)[..., None] if np.ndim(off) else self.place(s, v) + self.normal(s, v) * off

    # from places in space to s
    def sz(self, z, side=1):
        """A place on the straight side by its z."""
        return side * (self.s_a + self.z_a - z)

    def sx(self, x, rear=False):
        a = np.abs(x)
        if rear:
            t = np.interp(a, self._x[self._s >= self.s_b][::-1], (self.half - self._s[self._s >= self.s_b])[::-1])
            return self.half - np.sign(x) * t
        f = self._s <= self.s_a
        return np.sign(x) * np.interp(a, self._x[f], self._s[f])

    # skins
    def sheet(self, region, off=0.0, flip=False):
        """The surface over a region, off metres outside of the hull."""
        P, T, at = [], [], 0
        for poly in polygons(region):
            x0, y0, x1, y1 = poly.bounds
            u = np.concatenate([[x0], self.u[(self.u > x0 + 1e-6) & (self.u < x1 - 1e-6)], [x1]])
            v = np.concatenate([[y0], self.v[(self.v > y0 + 1e-6) & (self.v < y1 - 1e-6)], [y1]])
            a, b = np.meshgrid(np.arange(len(u) - 1), np.arange(len(v) - 1), indexing="ij")
            a, b = a.ravel(), b.ravel()
            boxes = shapely.box(u[a], v[b], u[a + 1], v[b + 1])
            shapely.prepare(poly)
            whole = shapely.contains_properly(poly, boxes) | shapely.covers(poly, boxes)
            some = ~whole & shapely.intersects(poly, boxes)
            i, j = a[whole], b[whole]
            if len(i):
                q = np.stack([np.stack([u[i], v[j]], 1), np.stack([u[i + 1], v[j]], 1), np.stack([u[i + 1], v[j + 1]], 1), np.stack([u[i], v[j + 1]], 1)], 1)
                P.append(q.reshape(-1, 2))
                k = np.arange(len(i))[:, None] * 4 + at
                T.append(np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]))
                at += len(i) * 4
            for piece in shapely.intersection(poly, boxes[some]):
                for q in polygons(piece):
                    rings = [np.array(q.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in q.interiors]
                    pts = np.concatenate(rings)
                    t = earcut.triangulate_float64(pts, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int)
                    if not len(t):
                        continue
                    c = pts[t]
                    area = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 1, 1] - c[:, 0, 1]) * (c[:, 2, 0] - c[:, 0, 0])
                    t = np.where((area > 0)[:, None], t, t[:, ::-1])[np.abs(area) > 1e-10]
                    P.append(pts), T.append(t + at)
                    at += len(pts)
        if not P:
            return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
        q, t = np.concatenate(P), np.concatenate(T)
        q, back = np.unique(np.round(q, 6), axis=0, return_inverse=True)
        t = back.reshape(-1)[t]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        self.last = q
        n = self.normal(q[:, 0], q[:, 1])
        p = self.place(q[:, 0], q[:, 1]) + n * off
        return (p, -n, t[:, ::-1]) if flip else (p, n, t)

    def ring(self, r):
        """The points of a ring with those where it crosses the cells' lines, so that edges and skins meet."""
        c = np.array(r.coords)
        out = []
        for a, b in zip(c[:-1], c[1:]):
            k = [0.0]
            for axis, lines in ((0, self.u), (1, self.v)):
                d = b[axis] - a[axis]
                if abs(d) > 1e-9:
                    f = (lines - a[axis]) / d
                    k += f[(f > 1e-6) & (f < 1 - 1e-6)].tolist()
            out += [a + (b - a) * q for q in sorted(k)]
        out = np.array(out)
        keep = np.linalg.norm(out - np.roll(out, 1, 0), axis=1) > 1e-6
        return out[keep]

    def rings(self, region):
        for poly in polygons(region):
            poly = shapely.geometry.polygon.orient(poly)
            yield self.ring(poly.exterior)
            for r in poly.interiors:
                yield self.ring(r)

    def walls(self, region, steps, flip=False, sharp=40):
        """Strips along the edge of a region. steps: (out of the region, off the hull), one after the other. Faces out of the region."""
        parts = []
        for q in self.rings(region):
            p, n = self.place(q[:, 0], q[:, 1]), self.normal(q[:, 0], q[:, 1])
            d = unit(np.roll(p, -1, 0) - p)
            e1 = unit(np.cross(d, n))
            e0 = np.roll(e1, 1, 0)
            e = unit(e0 + e1)
            e = e / np.maximum((e * e1).sum(1, keepdims=True), .5)
            m = len(q)
            rows = [p + e * a + n * b for a, b in steps]
            bend = (e0 * e1).sum(1) < np.cos(np.radians(sharp))
            i, j = np.arange(m), (np.arange(m) + 1) % m
            for k in range(len(rows) - 1):
                da, db = steps[k + 1][0] - steps[k][0], steps[k + 1][1] - steps[k][1]
                g = np.hypot(da, db)
                if g < 1e-9:
                    continue
                f = lambda ee: unit(ee * (-db / g) + n * (da / g))
                soft = unit(f(e0) + f(e1))
                left, right = np.where(bend[:, None], f(e1), soft), np.where(bend[:, None], f(e0), soft)  # at a corner each side keeps its own
                P = np.concatenate([rows[k], rows[k], rows[k + 1], rows[k + 1]])
                N = np.concatenate([left, right, left, right])
                A, B, C, D = i, j + m, j + 3 * m, i + 2 * m
                T = np.concatenate([np.stack([A, D, C], 1), np.stack([A, C, B], 1)])
                keep = np.linalg.norm(facing(P, T), axis=1) > 1e-12
                parts.append((P, N, T[keep]))
        if not parts:
            return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
        p, n, t = join(parts)
        bad = (facing(p, t) * n[t[:, 0]]).sum(1) < 0
        t = np.where(bad[:, None], t[:, ::-1], t)
        return (p, -n, t[:, ::-1]) if flip else (p, n, t)

    def panel(self, region, off=0.0, gap=.0025, r=.0025, hem=.018, back=None):
        """A plate cut from the hull with a rolled edge. back: thickness of a plate that is seen from both sides."""
        r = 0.0 if COARSE else r
        a = region.buffer(-gap - r, join_style="round", quad_segs=4) if gap + r > 0 else region
        ang = np.radians(np.linspace(0, 90, 4)) if r else [0.0]
        steps = [(r * np.sin(x), off - r + r * np.cos(x)) for x in ang]
        steps.append((r, off - (hem if back is None else back)))
        parts = [self.sheet(a, off), self.walls(a, steps)]
        if back is not None:
            parts.append(self.sheet(a.buffer(r * .99), off - back, flip=True))
        return join(parts)

    def reveal(self, region, off0, off1, grow=0.0):
        """The inner side of an opening, seen from within it."""
        return self.walls(region, [(grow, off0), (grow, off1)], flip=True)


def polygons(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g] if g.area > 1e-9 else []
    return [q for k in getattr(g, "geoms", []) for q in polygons(k)]


def rect(s0, s1, v0, v1, r=0.0):
    b = shapely.box(min(s0, s1), min(v0, v1), max(s0, s1), max(v0, v1))
    return rounded(b, r) if r else b


def rounded(g, r, segs=5):
    """Every corner of a region rounded, outer and inner ones."""
    return g.buffer(-r, quad_segs=segs).buffer(2 * r, quad_segs=segs).buffer(-r, quad_segs=segs)


def shape(points, r=0.0):
    p = Polygon(points)
    p = p if p.is_valid else p.buffer(0)
    return rounded(p, r) if r else p


def flow(points, closed=False, step=.03):
    """A soft line through points in (s, v)."""
    from forms import curve
    q = np.column_stack([np.array(points, float), np.zeros(len(points))])
    return curve(q, step, closed)[:, :2]


def mirror(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def cut(a, *others):
    for b in others:
        a = a.difference(b)
    return a


def circle(s, v, r, segs=16):
    return Point(s, v).buffer(r, quad_segs=segs)


def union(*g):
    return unary_union(list(g))
