"""Plain solids and strips that the parts are built from. Everything returns (p, n, t)."""
import mapbox_earcut as earcut
import numpy as np
from model import smooth
from panel import join, strip
from skin import outline, unit


def move(part, by=(0, 0, 0), turn=None, scale=None):
    p, n, t = part
    if scale is not None:
        s = np.array(scale, float) * np.ones(3)
        p, n = p * s, unit(n / s)
        if np.prod(s) < 0:
            t = t[:, ::-1]
    if turn is not None:
        p, n = p @ turn.T, n @ turn.T
    return p + np.asarray(by, float), n, t


def spin(axis, deg):
    a = unit(np.array({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis, float))
    r = np.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(r) * k + (1 - np.cos(r)) * k @ k


UPRIGHT = True  # False: what points straight up keeps no width, as when the first car was delivered (set by a design's UPRIGHT)


def aim(z, up=(0, 1, 0)):
    """Turns local +Z to z, local +Y near up."""
    z = unit(np.array(z, float))
    x = np.cross(up, z)
    x = unit(x if x @ x > 1e-12 or not UPRIGHT else np.cross((0, 0, 1.0), z))  # straight up or down: any side will do
    return np.stack([x, np.cross(z, x), z], 1)


def box(size, r=0.004, k=1, at=(0, 0, 0)):
    """A box with rounded edges, middle at `at`."""
    h = np.array(size, float) / 2
    r = min(r, h.min() * 0.999)
    a = np.tan(np.radians(np.linspace(0, 45, k + 1)))
    line = np.concatenate([-a[::-1], a])
    sign = np.concatenate([-np.ones(k + 1), np.ones(k + 1)])
    m = len(line)
    parts = []
    u, v = np.meshgrid(line, line, indexing="ij")
    su, sv = np.meshgrid(sign, sign, indexing="ij")
    i = np.arange(m * m).reshape(m, m)
    q = np.stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], 1)
    for ax in range(3):
        b, c = (ax + 1) % 3, (ax + 2) % 3
        for s in (1, -1):
            d, core = np.zeros((m * m, 3)), np.zeros((m * m, 3))
            d[:, ax], d[:, b], d[:, c] = s, u.ravel(), v.ravel()
            core[:, ax], core[:, b], core[:, c] = s * (h[ax] - r), su.ravel() * (h[b] - r), sv.ravel() * (h[c] - r)
            d = unit(d)
            t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
            parts.append((core + d * r + at, d, t if s > 0 else t[:, ::-1]))
    return join(parts)


def brick(size, r=0.002, at=(0, 0, 0)):
    """A box with cut edges: the cheap one."""
    h = np.array(size, float) / 2
    r = min(r, h.min() * 0.95)
    s = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    p = np.concatenate([s * (h - r) + s * np.eye(3)[a] * r for a in range(3)])  # corner c on face a: 8 a + c
    t = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for v in (-1, 1):
            f = [int(np.where((s[:, a] == v) & (s[:, b] == i) & (s[:, c] == j))[0][0]) + 8 * a for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            t += [[f[0], f[1], f[2]], [f[0], f[2], f[3]]] if v > 0 else [[f[0], f[2], f[1]], [f[0], f[3], f[2]]]
        for i in (-1, 1):
            for j in (-1, 1):
                k0, k1 = (int(np.where((s[:, a] == w) & (s[:, b] == i) & (s[:, c] == j))[0][0]) for w in (-1, 1))
                q = [k0 + 8 * b, k1 + 8 * b, k1 + 8 * c, k0 + 8 * c]
                q = q if i * j < 0 else q[::-1]
                t += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    for k in range(8):
        q = [k, k + 8, k + 16]
        t.append(q if np.prod(s[k]) > 0 else q[::-1])
    part = smooth(p + np.asarray(at, float), np.array(t), 50)
    return part


def lathe(profile, sides=32, sharp=35, arc=360.0, start=0.0):
    """profile: (radius, x) drawn from +x to -x for a skin that faces outward; turns about the X axis."""
    pr = np.array(profile, float)
    ang = np.radians(start + np.linspace(0, arc, sides + 1))
    d = np.diff(pr, axis=0)
    seg = unit(np.stack([-d[:, 1], d[:, 0]], 1))
    rows_t, parts = [], []
    c, s = np.cos(ang), np.sin(ang)
    edges = np.stack([np.arange(sides), np.arange(1, sides + 1)], 1)
    cos_sharp = np.cos(np.radians(sharp))
    def ring(k, nn):
        r, x = pr[k]
        return np.stack([np.full(sides + 1, x), r * c, r * s], 1), np.stack([np.full(sides + 1, nn[1]), nn[0] * c, nn[0] * s], 1)
    for k in range(len(pr) - 1):
        ends = []
        for j, other in ((k, k - 1), (k + 1, k + 1)):
            nn = seg[k]
            if 0 <= other < len(seg) and seg[other] @ seg[k] > cos_sharp:
                nn = unit(seg[other] + seg[k])
            ends.append(ring(j, nn))
        p, n, t = strip(ends, edges)
        f = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1)
        parts.append((p, n, t[f > 1e-12]))
    return join(parts)


def curve(points, step=0.02, closed=False, tension=0.5):
    """A smooth way through points (centripetal Catmull-Rom)."""
    q = np.array(points, float)
    if len(q) < 3 and not closed:
        return q
    ext = np.concatenate([q[-1:], q, q[:2]]) if closed else np.concatenate([2 * q[:1] - q[1:2], q, 2 * q[-1:] - q[-2:-1]])
    out = []
    for i in range(1, len(ext) - 2):
        a, b, c, d = ext[i - 1:i + 3]
        k = [0.0]
        for u, v in ((a, b), (b, c), (c, d)):
            k.append(k[-1] + max(np.linalg.norm(v - u) ** tension, 1e-6))
        n = max(1, int(np.ceil(np.linalg.norm(c - b) / step)))
        t = np.linspace(k[1], k[2], n + 1)[:-1, None]
        a1, a2, a3 = ((k[j + 1] - t) / (k[j + 1] - k[j]) * u + (t - k[j]) / (k[j + 1] - k[j]) * v for j, (u, v) in enumerate(((a, b), (b, c), (c, d))))
        b1 = (k[2] - t) / (k[2] - k[0]) * a1 + (t - k[0]) / (k[2] - k[0]) * a2
        b2 = (k[3] - t) / (k[3] - k[1]) * a2 + (t - k[1]) / (k[3] - k[1]) * a3
        out.append((k[2] - t) / (k[2] - k[1]) * b1 + (t - k[1]) / (k[2] - k[1]) * b2)
    out = np.concatenate(out)
    return np.concatenate([out, out[:1] if closed else q[-1:]])


def frames(line, up=(0, 1, 0), closed=False):
    """Side and up directions carried along a line without twist."""
    d = np.gradient(line, axis=0)
    if closed:
        d[0] = d[-1] = line[1] - line[-2]
    d = unit(d)
    u = np.empty_like(d)
    v = np.array(up, float)
    if abs(v @ d[0]) > 0.95:
        v = np.array([1.0, 0, 0])
    for i in range(len(d)):
        v = unit(v - (v @ d[i]) * d[i])
        u[i] = v
    return np.cross(u, d), u, d


def sweep_line(line, section, up=(0, 1, 0), caps=True, sharp=40, scale=None, fixed_up=False):
    """section: closed outline (side, up) counter-clockwise seen against the way."""
    line = np.asarray(line, float)
    closed = np.linalg.norm(line[0] - line[-1]) < 1e-9
    s, u, d = frames(line, up, closed)
    if fixed_up:
        s = unit(np.cross(np.array(up, float), d))
        u = np.cross(d, s)
    sec = np.array(section, float)
    m = len(sec)
    k = np.ones(len(line)) if scale is None else np.asarray(scale, float)
    p = line[:, None] + (s[:, None] * sec[None, :, :1] + u[:, None] * sec[None, :, 1:]) * k[:, None, None]
    i = np.arange(len(line) * m).reshape(-1, m)
    a, b = i[:-1], i[1:]
    q = np.stack([a.ravel(), b.ravel(), np.roll(b, -1, 1).ravel(), np.roll(a, -1, 1).ravel()], 1)
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])[:, ::-1]
    if caps and not closed:
        c = earcut.triangulate_float64(sec, np.array([m], np.uint32)).reshape(-1, 3).astype(int)
        area = (sec[:, 0] * np.roll(sec[:, 1], -1) - sec[:, 1] * np.roll(sec[:, 0], -1)).sum()
        c = c if signed(sec, c) > 0 else c[:, ::-1]
        t = np.concatenate([t if area > 0 else t[:, ::-1], c[:, ::-1] + i[0, 0], c + i[-1, 0]])
    p = p.reshape(-1, 3)
    return face_out(smooth(p, t, sharp))


def signed(q, t):
    a, b, c = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]
    return ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum()


def face_out(part):
    """Turns a closed solid so that its skin faces outward."""
    p, n, t = part
    v = np.einsum("ij,ij->i", p[t[:, 0]], np.cross(p[t[:, 1]], p[t[:, 2]])).sum()
    return (p, n, t) if v >= 0 else (p, -n, t[:, ::-1])


def ring(r, sides=8, squash=1.0):
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    return np.stack([r * np.cos(a), r * squash * np.sin(a)], 1)


def pipe(points, r, sides=8, step=0.03, closed=False, smooth_way=True, squash=1.0, up=(0, 1, 0), caps=True):
    line = curve(points, step, closed) if smooth_way else np.asarray(points, float)
    return sweep_line(line, ring(r, sides, squash), up, caps, sharp=60)


def rod(a, b, r, sides=12, r2=None, bevel=0.0):
    """A round bar from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    h = np.linalg.norm(b - a)
    r2 = r if r2 is None else r2
    prof = [(0, h), (r2 - bevel, h)] + ([(r2, h - bevel)] if bevel else []) + ([(r, bevel)] if bevel else []) + [(r - bevel, 0), (0, 0)]
    p, n, t = lathe(prof, sides)
    m = aim(b - a)
    turn = np.stack([m[:, 2], m[:, 0], m[:, 1]], 1)
    return p @ turn.T + a, n @ turn.T, t


def slab(points, depth, r=0.0, k=2, sharp=35):
    """A flat outline (x, y) given thickness from z = 0 up to z = depth, upper edge rounded by r."""
    q = np.array(points, float)
    if (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum() < 0:
        q = q[::-1]
    d = unit(np.roll(q, -1, 0) - q)
    out = np.stack([d[:, 1], -d[:, 0]], 1)
    o = unit(out + np.roll(out, 1, 0))
    o = o / np.maximum((o * out).sum(1, keepdims=True), 0.4)
    m = len(q)
    levels = [(0.0, 0.0)]
    if r:
        for a in np.linspace(0, 90, k + 1):
            levels.append((r - r * np.cos(np.radians(a)), depth - r + r * np.sin(np.radians(a))))
    else:
        levels.append((0.0, depth))
    p = np.concatenate([np.concatenate([q - o * i, np.full((m, 1), z)], 1) for i, z in levels])
    t = []
    e, f = np.arange(m), np.roll(np.arange(m), -1)
    for j in range(len(levels) - 1):
        a, b, c, g = e + j * m, f + j * m, f + (j + 1) * m, e + (j + 1) * m
        t += [np.stack([a, b, c], 1), np.stack([a, c, g], 1)]
    for j, flip in ((0, True), (len(levels) - 1, False)):
        qq = p[j * m:(j + 1) * m, :2]
        c = earcut.triangulate_float64(qq, np.array([m], np.uint32)).reshape(-1, 3).astype(int)
        c = c if signed(qq, c) > 0 else c[:, ::-1]
        t.append((c[:, ::-1] if flip else c) + j * m)
    return smooth(p, np.concatenate(t), sharp)


def rounded(w, h, r, step=None):
    """Outline of a rounded rectangle around the origin."""
    return outline([(-w / 2, -h / 2, r), (w / 2, -h / 2, r), (w / 2, h / 2, r), (-w / 2, h / 2, r)])


def loft(rows, closed_across=True, caps=True, sharp=60):
    """rows: equal-length closed sections in space."""
    a = np.array(rows, float)
    n, m = a.shape[:2]
    i = np.arange(n * m).reshape(n, m)
    c, d = (np.roll(i, -1, 1) if closed_across else i[:, 1:]), (i if closed_across else i[:, :-1])
    q = np.stack([d[:-1].ravel(), d[1:].ravel(), c[1:].ravel(), c[:-1].ravel()], 1)
    t = [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    p = a.reshape(-1, 3)
    if caps:
        for k in (0, n - 1):
            mid = len(p)
            p = np.concatenate([p, a[k].mean(0)[None]])
            e, f = i[k], np.roll(i[k], -1)
            tri = np.stack([np.full(m, mid), e, f], 1)
            t.append(tri if k == 0 else tri[:, ::-1])
    part = smooth(p, np.concatenate(t), sharp)
    return face_out(part) if closed_across else part


def cushion(points, quads, levels=2, crease=None):
    """A soft form from a coarse cage of quads."""
    from surface import subdivide
    p, n, _, q = subdivide(np.array(points, float), np.array(quads, int), levels)
    return p, n, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
