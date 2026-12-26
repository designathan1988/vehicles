"""Cuts panels out of the one body surface. Every line is a signed distance on the surface, so gaps stay constant and edges round truly."""
import numpy as np
from fast import nearest


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# ---------------------------------------------------------------- outlines in a flat view
def outline(points, closed=True, step=0.012):
    """points: (x, y, corner radius, sagitta of the edge that leaves it, positive bulging to the right of the way it is drawn)."""
    pts = [tuple(p) + (0,) * (4 - len(p)) for p in points]
    n = len(pts)
    edges = []
    for i in range(n if closed else n - 1):
        a, b = np.array(pts[i][:2], float), np.array(pts[(i + 1) % n][:2], float)
        s, long = pts[i][3], np.linalg.norm(b - a)
        count = max(2, int(long / step) if s else 2)
        t = np.linspace(0, 1, count + 1)[:, None]
        side = np.array([(b - a)[1], -(b - a)[0]]) / long
        edges.append(a + (b - a) * t + side * (4 * s * t * (1 - t)))
    def walk(line, dist):
        seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
        far = np.concatenate([[0], np.cumsum(seg)])
        dist = min(dist, far[-1] * 0.49)
        k = np.searchsorted(far, dist, "right") - 1
        k = min(k, len(seg) - 1)
        d = unit(line[k + 1] - line[k])
        return np.concatenate([[line[k] + d * (dist - far[k])], line[k + 1:]]), d
    arcs = [None] * n
    for i in range(n):
        r = pts[i][2]
        if not r or (not closed and i in (0, n - 1)):
            continue
        before, after = edges[i - 1], edges[i]
        d0, d1 = unit(before[-1] - before[-2]), unit(after[1] - after[0])
        turn = np.arccos(np.clip(d0 @ d1, -1, 1))
        if turn < 1e-3:
            continue
        back = r * np.tan(turn / 2)
        b2, e0 = walk(before[::-1], back)
        a2, e1 = walk(after, back)
        edges[i - 1], edges[i] = b2[::-1], a2
        h = 4 / 3 * np.tan(turn / 4) * r
        p0, p3 = b2[0], a2[0]
        t = np.linspace(0, 1, max(4, int(np.degrees(turn) / 7)) + 1)[1:-1, None]
        arcs[i] = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * (p0 - e0 * h) + 3 * (1 - t) * t ** 2 * (p3 - e1 * h) + t ** 3 * p3
    out = []
    for i, e in enumerate(edges):
        if arcs[i] is not None:
            out.append(arcs[i])
        out.append(e if not closed and i == len(edges) - 1 else e[:-1] if arcs[(i + 1) % n] is None else e)
    out = np.concatenate(out)
    keep = np.linalg.norm(out - np.roll(out, 1, 0), axis=1) > 1e-6
    return out[keep] if closed else out


class Line:
    """The signed distance to an outline in a flat view: below zero inside (closed) or on its left (open)."""

    def __init__(self, points, view, closed=True):
        self.c, self.view, self.closed = np.asarray(points, float), view, closed
        a = self.c
        b = np.roll(a, -1, 0) if closed else a[1:]
        self.a, self.b = (a, b) if closed else (a[:-1], b)
        prev, nxt = np.roll(self.c, 1, 0), np.roll(self.c, -1, 0)
        u, v = self.c - prev, nxt - self.c
        turn = np.abs(np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1)))
        self.bend = turn / np.maximum((np.linalg.norm(u, axis=1) + np.linalg.norm(v, axis=1)) / 2, 1e-9)
        if not closed:
            self.bend[[0, -1]] = 0
        way = self.b - self.a
        area = (self.a[:, 0] * self.b[:, 1] - self.a[:, 1] * self.b[:, 0]).sum() if closed else 1
        self.out = unit(np.stack([way[:, 1], -way[:, 0]], 1)) * (1 if area > 0 else -1)

    def flat(self, q):
        dist, k, t, odd = nearest(q, self.a, self.b)
        d = self.b[k] - self.a[k]
        off = q - self.a[k] - t[:, None] * d
        if self.closed:
            sign = np.where(odd, -1.0, 1.0)
        else:
            sign = np.where((off * self.out[k]).sum(1) > 0, 1.0, -1.0)
        grad = off / np.maximum(dist, 1e-9)[:, None] * sign[:, None]
        on = dist < 2e-4
        grad[on] = self.out[k][on]
        return dist * sign, grad, np.maximum(self.bend[k], self.bend[(k + 1) % len(self.bend)])

    def __call__(self, p, n):
        q, jac = self.view(p)
        d, g, bend = self.flat(q)
        g3 = (jac * g[:, :, None]).sum(1)
        tangent = g3 - (g3 * n).sum(1, keepdims=True) * n
        long = np.linalg.norm(tangent, axis=1)
        return d / np.maximum(long, 0.3), tangent / np.maximum(long, 1e-9)[:, None], bend


def side_view(p):
    j = np.zeros((len(p), 2, 3)); j[:, 0, 2] = 1; j[:, 1, 1] = 1
    return p[:, [2, 1]], j


def plan_view(p):
    j = np.zeros((len(p), 2, 3)); j[:, 0, 0] = 1; j[:, 1, 2] = 1
    return p[:, [0, 2]], j


def front_view(p):
    j = np.zeros((len(p), 2, 3)); j[:, 0, 0] = 1; j[:, 1, 1] = 1
    return p[:, [0, 1]], j


class BeltView:
    """The body unrolled around its waist: (way along the plan curve from the middle of the nose, height)."""

    def __init__(self, curve):
        self.c = np.asarray(curve, float)
        self.d = np.diff(self.c, axis=0)
        self.long = np.linalg.norm(self.d, axis=1)
        self.far = np.concatenate([[0], np.cumsum(self.long)])

    def at(self, x, z):
        return float(self(np.array([[x, 0, z]]))[0][0, 0])

    def __call__(self, p):
        _, k, t, _ = nearest(p[:, [0, 2]], self.c[:-1], self.c[1:])
        u = self.far[k] + t * self.long[k]
        # signed run past the ends keeps the middle plane exact
        j = np.zeros((len(p), 2, 3))
        e = self.d[k] / self.long[k][:, None]
        j[:, 0, 0], j[:, 0, 2], j[:, 1, 1] = e[:, 0], e[:, 1], 1
        return np.stack([u, p[:, 1]], 1), j


class Grow:
    def __init__(self, field, by):
        self.f, self.by = field, by

    def __call__(self, p, n):
        d, g, b = self.f(p, n)
        return d - self.by, g, b


class Out:
    def __init__(self, field):
        self.f = field

    def __call__(self, p, n):
        d, g, b = self.f(p, n)
        return -d, -g, b


class Half:
    """A flat cut: below zero where (p . axis) < at."""

    def __init__(self, axis, at):
        self.axis, self.at = unit(np.asarray(axis, float)), at

    def __call__(self, p, n):
        d = p @ self.axis - self.at
        t = self.axis - (n @ self.axis)[:, None] * n
        long = np.linalg.norm(t, axis=1)
        return d / np.maximum(long, 0.3), t / np.maximum(long, 1e-9)[:, None], np.zeros(len(p))


class All:
    """Where every field is below zero, corners rounded by r. `which` tells the field that rules at each place."""

    def __init__(self, *fields, r=0.004):
        self.fields, self.r = fields, r

    def parts(self, p, n):
        return [f(p, n) for f in self.fields]

    def which(self, p, n):
        return np.argmax(np.stack([f(p, n)[0] for f in self.fields]), 0)

    def __call__(self, p, n):
        d, g, b = self.fields[0](p, n)
        d, g, b = d.copy(), g.copy(), b.copy()
        for f in self.fields[1:]:
            e, h, c = f(p, n)
            m = np.maximum(d, e)
            first = d > e
            ng, nb = np.where(first[:, None], g, h), np.where(first, b, c)
            if self.r:
                u, v = np.maximum(d + self.r, 0), np.maximum(e + self.r, 0)
                both = (u > 0) & (v > 0)
                cosine = (g * h).sum(1)
                both &= cosine < 0.9
                rr = np.sqrt(np.maximum(u * u + v * v + 2 * 0 * u * v, 1e-18))
                m = np.where(both, rr - self.r, m)
                ng = np.where(both[:, None], unit(g * u[:, None] + h * v[:, None]), ng)
                nb = np.where(both, np.maximum(nb, 1 / self.r), nb)
            d, g, b = m, ng, nb
        return d, g, b


class Any(All):
    """Where at least one field is below zero."""

    def __call__(self, p, n):
        d, g, b = self.fields[0](p, n)
        for f in self.fields[1:]:
            e, h, c = f(p, n)
            first = d < e
            d, g, b = np.where(first, d, e), np.where(first[:, None], g, h), np.where(first, b, c)
        return d, g, b


# ---------------------------------------------------------------- the surface as triangles
class Skin:
    """Triangles on the limit surface. b, m: place and normal on the smooth surface."""

    def __init__(self, b, m, t):
        self.b, self.m, self.t = b, m, t

    def pick(self, keep):
        t = self.t[keep]
        used, inv = np.unique(t, return_inverse=True)
        return Skin(self.b[used], self.m[used], inv.reshape(-1, 3))

    def along(self, i, j, s):
        """The place at share s of the curved edge from vertex i to j."""
        a, b, na, nb = self.b[i], self.b[j], self.m[i], self.m[j]
        d = b - a
        ta, tb = d - (d * na).sum(1, keepdims=True) * na, d - (d * nb).sum(1, keepdims=True) * nb
        s = np.asarray(s, float).reshape(-1, 1)
        p = (2 * s ** 3 - 3 * s ** 2 + 1) * a + (s ** 3 - 2 * s ** 2 + s) * ta + (-2 * s ** 3 + 3 * s ** 2) * b + (s ** 3 - s ** 2) * tb
        # edges on the middle plane stay there
        flat = (np.abs(a[:, 0]) < 1e-7) & (np.abs(b[:, 0]) < 1e-7)
        p[flat, 0] = 0
        return p, unit(na * (1 - s) + nb * s)

    def split(self, marked, s=None):
        """marked: (i, j) edges, i < j, with the share s of their new corner."""
        base = len(self.b)
        p, n = self.along(marked[:, 0], marked[:, 1], np.full(len(marked), 0.5) if s is None else s)
        self.b, self.m = np.concatenate([self.b, p]), np.concatenate([self.m, n])
        key = marked[:, 0].astype(np.int64) * (1 << 32) + marked[:, 1]
        order = np.argsort(key)
        key = key[order]
        t = self.t
        a, b = t, np.roll(t, -1, 1)
        k = np.minimum(a, b).astype(np.int64) * (1 << 32) + np.maximum(a, b)
        at = np.clip(np.searchsorted(key, k), 0, len(key) - 1)
        new = np.where(key[at] == k, base + order[at], -1)
        count = (new >= 0).sum(1)
        out = [t[count == 0]]
        for c in (1, 2, 3):
            tt, nn = t[count == c], new[count == c]
            if not len(tt):
                continue
            if c == 1:
                r = (nn >= 0).argmax(1)
            elif c == 2:
                r = (nn < 0).argmax(1)
            else:
                r = np.zeros(len(tt), int)
            idx = (np.arange(3)[None] + r[:, None]) % 3
            tt, nn = np.take_along_axis(tt, idx, 1), np.take_along_axis(nn, idx, 1)
            A, B, C, ab, bc, ca = tt[:, 0], tt[:, 1], tt[:, 2], nn[:, 0], nn[:, 1], nn[:, 2]
            if c == 1:
                out += [np.stack([A, ab, C], 1), np.stack([ab, B, C], 1)]
            elif c == 2:  # ab is whole; bc and ca are cut: C is alone
                short = np.linalg.norm(self.b[A] - self.b[bc], axis=1) < np.linalg.norm(self.b[B] - self.b[ca], axis=1)
                out.append(np.stack([ca, bc, C], 1))
                out.append(np.where(short[:, None], np.stack([A, B, bc], 1), np.stack([A, B, ca], 1)))
                out.append(np.where(short[:, None], np.stack([A, bc, ca], 1), np.stack([B, bc, ca], 1)))
            else:
                out += [np.stack([A, ab, ca], 1), np.stack([ab, B, bc], 1), np.stack([ca, bc, C], 1), np.stack([ab, bc, ca], 1)]
        self.t = np.concatenate(out)

    def edges(self):
        e = np.sort(np.concatenate([self.t[:, [0, 1]], self.t[:, [1, 2]], self.t[:, [2, 0]]]), 1).astype(np.int64)
        k = np.unique(e[:, 0] << 32 | e[:, 1])
        return np.stack([k >> 32, k & 0xffffffff], 1)

    def refine(self, field, sag=0.00025, most=0.06, least=0.005, reach=1.0, rounds=7, shift=0.0):
        """Shorter edges where the outline bends, so the cut follows it."""
        for _ in range(rounds):
            e = self.edges()
            long = np.linalg.norm(self.b[e[:, 0]] - self.b[e[:, 1]], axis=1)
            e, long = e[long > least], long[long > least]
            mid = (self.b[e[:, 0]] + self.b[e[:, 1]]) / 2
            d, _, bend = field(mid, unit(self.m[e[:, 0]] + self.m[e[:, 1]]))
            allowed = np.clip(np.sqrt(8 * sag / np.maximum(bend, 1e-6)), least, most)
            go = (np.abs(d - shift) < long * reach) & (long > allowed * 1.35)
            if not go.any():
                break
            self.split(e[go])
        return self

    def guard(self, field, level=0.0, least=0.0025, rounds=8):
        """Splits edges that cross the line more than once, so thin places are never skipped."""
        for _ in range(rounds):
            e = self.edges()
            long = np.linalg.norm(self.b[e[:, 0]] - self.b[e[:, 1]], axis=1)
            d = field(self.b, self.m)[0] - level
            e = e[(long > least) & (np.minimum(np.abs(d[e[:, 0]]), np.abs(d[e[:, 1]])) < long)]
            signs = [d[e[:, 0]] < 0]
            for s in (0.2, 0.4, 0.6, 0.8):
                p, n = self.along(e[:, 0], e[:, 1], np.full(len(e), s))
                f = field(p, n)[0] - level
                signs.append(np.where(np.abs(f) < 1e-5, signs[-1], f < 0))
            signs.append(np.where(np.abs(d[e[:, 1]]) < 1e-5, signs[-1], d[e[:, 1]] < 0))
            signs = np.array(signs)
            signs[0] = np.where(np.abs(d[e[:, 0]]) < 1e-5, signs[1], signs[0])
            go = (signs[1:] != signs[:-1]).sum(0) > 1
            if not go.any():
                break
            self.split(e[go])
        return self

    def cut(self, field, level=0.0):
        """New corners exactly where the field equals the level."""
        self.guard(field, level)
        d = field(self.b, self.m)[0] - level
        e = self.edges()
        d = np.where(np.abs(d) < 2e-5, 0, d)
        cross = d[e[:, 0]] * d[e[:, 1]] < 0
        c = e[cross]
        if not len(c):
            return self
        i, j = c[:, 0], c[:, 1]
        lo, hi, dl, dh = np.zeros(len(c)), np.ones(len(c)), d[i].copy(), d[j].copy()
        s = dl / (dl - dh)
        for _ in range(7):
            p, n = self.along(i, j, s)
            f = field(p, n)[0] - level
            same = f * dl > 0
            lo, dl = np.where(same, s, lo), np.where(same, f, dl)
            hi, dh = np.where(same, hi, s), np.where(same, dh, f)
            s = lo + (hi - lo) * np.clip(dl / np.where(np.abs(dl - dh) < 1e-15, 1e-15, dl - dh), 0.02, 0.98)
        self.split(c, s)
        return self

    def below(self, field, level=0.0):
        """Which triangles lie under the level: the corner farthest from the line decides."""
        d = field(self.b, self.m)[0][self.t] - level
        k = np.abs(d).argmax(1)
        far = d[np.arange(len(d)), k]
        flat = np.abs(far) < 4e-4
        if flat.any():
            t = self.t[flat]
            far[flat] = field(self.b[t].mean(1), unit(self.m[t].mean(1)))[0] - level
        return far < 0


def tessellate(cage, levels=5, angle=7.0, longest=0.13, least=1):
    """The whole half body with as few triangles as its curves allow: every strip of cage faces gets its own count."""
    pos, nor, grid, _ = cage.limit(levels)
    span, m = 2 ** levels, len(grid)
    corner = grid[:, [0, span, span, 0], [0, 0, span, span]]  # u0v0 u1v0 u1v1 u0v1
    parent = list(range(2 * m))  # chord ids: 2f along u, 2f + 1 along v
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    seen = {}
    for f in range(m):
        for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
            key = tuple(sorted((corner[f, a], corner[f, b])))
            c = 2 * f + (k % 2)
            if key in seen:
                parent[find(c)] = find(seen[key])
            else:
                seen[key] = c
    need = {}
    for f in range(m):
        g = grid[f]
        for k in (0, 1):
            lines = g[:, ::max(span // 4, 1)].T if k == 0 else g[::max(span // 4, 1), :]
            n = nor[lines]
            turn = np.degrees(np.arccos(np.clip((n[:, 1:] * n[:, :-1]).sum(2), -1, 1))).sum(1).max()
            long = np.linalg.norm(np.diff(pos[lines], axis=1), axis=2).sum(1).max()
            c = find(2 * f + k)
            need[c] = max(need.get(c, least), turn / angle, long / longest)
    tris = []
    for f in range(m):
        nu, nv = (min(span, 2 ** int(np.ceil(np.log2(max(1, need[find(2 * f + k)]))))) for k in (0, 1))
        g = grid[f][:: span // nu, :: span // nv]
        a, b, c, d = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
        flip = np.linalg.norm(pos[a] - pos[c], axis=1) > np.linalg.norm(pos[b] - pos[d], axis=1)
        tris.append(np.where(flip[:, None], np.stack([a, b, d], 1), np.stack([a, b, c], 1)))
        tris.append(np.where(flip[:, None], np.stack([b, c, d], 1), np.stack([a, c, d], 1)))
    t = np.concatenate(tris)
    used, inv = np.unique(t, return_inverse=True)
    b, n = pos[used], nor[used]
    zero = np.abs(b[:, 0]) < 1e-6
    b[zero, 0] = 0
    n[zero, 0] = 0
    return Skin(b, unit(n), inv.reshape(-1, 3))
