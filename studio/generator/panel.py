"""Panels with a rounded edge, a hem and a thickness; profiles swept along any cut."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from skin import Skin, unit
from thin import thin_sheet

R_EDGE = 0.0026
WHOLE = 0  # 1: a contour keeps the edges whose corner lies a little inside the line (set by a design's WHOLE)
COARSE = 0  # 1 while the near level is being built: flat edges and longer strips


def bevel(s, r=R_EDGE):
    """Drop and outward lean of the rounded edge at s metres from it."""
    k = np.clip((r - s) / r, 0, 1)
    return r * (1 - np.sqrt(1 - k * k)), k


class Relief:
    """Local forms pressed into the surface: height by distance to an outline, knots from the inside out."""

    def __init__(self, field, knots, only=None, curve=None):
        self.field, self.d, self.h, self.only = field, np.array([k[0] for k in knots], float), np.array([k[1] for k in knots], float), only
        if curve:  # height and slope as exact functions; the knots then only say where the mesh gets its lines
            self.curve, self.lean = curve
        else:
            self.curve = PchipInterpolator(self.d, self.h)
            self.lean = self.curve.derivative()

    def height(self, b, m):
        d, g, _ = self.field(b, m)
        c = np.clip(d, self.d[0], self.d[-1])
        h, slope = self.curve(c), np.where(c == d, self.lean(c), 0.0)
        if self.only is not None:
            w = self.only(b)
            h, slope = h * w, slope * w
        return h, slope[:, None] * g


def shape(b, m, reliefs):
    h, s = np.zeros(len(b)), np.zeros((len(b), 3))
    for r in reliefs:
        dh, ds = r.height(b, m)
        h, s = h + dh, s + ds
    return b + m * h[:, None], unit(m - s)


def carve(base, field, reliefs=(), sag=0.00025, most=0.07, levels=(0.0,), margin=0.2, least=0.005):
    """The part of the base inside the field, with lines wherever a relief bends."""
    d = field(base.b, base.m)[0]
    s = base.pick(d[base.t].min(1) < margin)
    for r in reliefs:
        dr = r.field(s.b, s.m)[0]
        near = (dr[s.t].min(1) < r.d[-1] + 0.02) & (dr[s.t].max(1) > r.d[0] - 0.02)
        if not near.any():
            continue
        s.refine(r.field, sag, most * 1.4, least * 1.4, shift=float(r.d[len(r.d) // 2]))
        for k in r.d:
            s.cut(r.field, float(k))
    s.refine(field, sag, most, least)
    for lv in levels:
        s.cut(field, lv)
    return s.pick(s.below(field, levels[0]))


def rim(t):
    """Edges that belong to one triangle, as (i, j) in the triangle's own order."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    k = np.sort(e, 1).astype(np.int64)
    _, first, count = np.unique(k[:, 0] << 32 | k[:, 1], return_index=True, return_counts=True)
    return e[first[count == 1]]


def strip(rows, edges, flip=False):
    """Triangles between rows of equal corner lists; edges index into one row."""
    n = len(rows[0][0])
    p, m = np.concatenate([r[0] for r in rows]), np.concatenate([r[1] for r in rows])
    t = []
    for k in range(len(rows) - 1):
        a, b = edges[:, 0] + k * n, edges[:, 1] + k * n
        c, d = b + n, a + n
        t += [np.stack([a, d, b], 1), np.stack([b, d, c], 1)]
    t = np.concatenate(t)
    return p, m, t[:, ::-1] if flip else t


def panel(base, field, reliefs=(), offset=0.0, hem=0.012, back=0.010, r=R_EDGE, most=0.07, sag=0.0004, least=0.006, error=0.0004, bend=0.005):
    """Skin of a panel. Returns (p, n, t) with the rounded edge and the hem that gives it thickness."""
    if COARSE:
        r, hem, back, error, bend, sag, least = 0.0, min(hem, .008) if hem > .008 else 0.0, 0, max(error, .0016), .009, .0030, .03
        reliefs = [q for q in reliefs if np.abs(q.h).max() < .0165]
    s = carve(base, field, reliefs, sag, most, (-r,), least=least)
    none = np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
    if not len(s.t):
        return none
    p, n = shape(s.b, s.m, reliefs)
    p = p + s.m * offset
    lean = (n * s.m).sum(1)
    steep = (lean < 0.93)[s.t].any(1)  # around a deep hollow the flat ring stays too, or its shade leaks into the panel
    lock = lean < 0.9695
    lock[s.t[steep].ravel()] = True
    t = thin_sheet(p, n, s.t, error, bend=bend, lock=lock.astype(np.uint8))
    out = [(p, n, t)]
    d, g, _ = field(s.b, s.m)
    e = rim(t)
    off = np.abs(d + r)[e]
    middle = np.abs(s.b[e][..., 0]).max(1) < 1e-4  # where the two halves of the car meet there is no edge
    e = e[(off.min(1) < 3e-4) & (off.max(1) < (3e-4 if COARSE else .0024)) & ~middle]  # a corner may lie a little inside its outline
    if len(e) and (r or hem):
        used, inv = np.unique(e, return_inverse=True)
        inv = inv.reshape(-1, 2)
        q, nn, m0 = p[used], n[used], s.m[used]
        gg = unit(g[used] - (g[used] * nn).sum(1, keepdims=True) * nn)
        rows = [(q, nn)]
        if r:
            for a in (0.55, 1.0):
                drop = 1 - np.sqrt(1 - a * a)
                rows.append((q + gg * a * r - nn * drop * r, unit(nn * np.sqrt(1 - a * a) + gg * a)))
        if hem:
            low = q + gg * r - m0 * (r + hem)
            rows.append((low, gg))
        out.append(strip(rows, inv))
        if hem and back:
            out.append(strip([(low, -m0), (low - gg * back, -m0)], inv))
    return join(out)


def join(parts):
    parts = [q for q in parts if len(q[2])]
    if not parts:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
    at = np.cumsum([0] + [len(q[0]) for q in parts[:-1]])
    return np.concatenate([q[0] for q in parts]), np.concatenate([q[1] for q in parts]), np.concatenate([q[2] + a for q, a in zip(parts, at)])


def contour(base, field, level=0.0, most=0.05, sag=0.0003, keep=None, least=0.006, slack=0.0009):
    """Ordered corners along a line of the surface: list of (places, normals, outward) runs."""
    if COARSE and slack:
        slack, sag, least = max(slack, .0045), .003, .03
    d = field(base.b, base.m)[0]
    s = base.pick((d[base.t].min(1) < level + 0.12) & (d[base.t].max(1) > level - 0.12)) if slack else Skin(base.b, base.m, base.t)
    s.refine(field, sag, most, least, shift=level)
    s.cut(field, level)
    inside = s.pick(s.below(field, level))
    contour.last = inside
    d, g, _ = field(inside.b, inside.m)
    e = rim(inside.t)
    off = np.abs(d - level)[e]
    e = e[(off < 3e-4).all(1) | bool(WHOLE and not COARSE and slack > 0) & ((off.min(1) < 3e-4) & (off.max(1) < .0024) & (np.abs(inside.b[e][..., 0]).max(1) > 1e-4))]
    if keep is not None and len(e):
        e = e[keep(inside.b[e].mean(1))]
    runs = []
    after = {int(a): int(b) for a, b in e}
    starts = set(after) - set(after.values())
    left = dict(after)
    while left:
        a = next((x for x in starts if x in left), next(iter(left)))
        run = [a]
        while run[-1] in left:
            run.append(left.pop(run[-1]))
        runs.append(fewer(inside.b[run], inside.m[run], unit(g[run]), run[0] == run[-1], slack))
    return runs


def fewer(p, m, g, closed, slack, turn=18.0):
    """Drops corners of a way that its neighbours already tell."""
    if slack <= 0 or len(p) < 4:
        return p, m, g, closed
    turn = 38.0 if COARSE else turn
    keep, i, n = [0], 0, len(p)
    limit = np.cos(np.radians(turn))
    while i < n - 1:
        j = i + 1
        while j + 1 < n:
            k = j + 1
            d = p[k] - p[i]
            long = np.linalg.norm(d)
            if long < 1e-9 or long > (0.9 if COARSE else 0.30):
                break
            w = p[i + 1:k] - p[i]
            off = np.linalg.norm(w - (w @ d / long ** 2)[:, None] * d, axis=1).max()
            if off > slack or g[k] @ g[i] < limit:
                break
            j = k
        keep.append(j)
        i = j
    return p[keep], m[keep], g[keep], closed


def sweep(runs, profile, normals=None, flip=False):
    """profile: (a, b): a metres outward along the surface, b metres along its normal."""
    prof = np.array(profile, float)
    d = np.diff(prof, axis=0)
    seg = unit(np.stack([-d[:, 1], d[:, 0]], 1))  # left of the way
    parts = []
    for p, m, g, closed in runs:
        e = np.stack([np.arange(len(p) - 1), np.arange(1, len(p))], 1)
        for k in range(len(prof) - 1):
            rows = []
            for c in (k, k + 1):
                nn = seg[k]
                if normals == "smooth":
                    near = [seg[q] for q in (c - 1, c) if 0 <= q < len(seg)]
                    nn = unit(np.mean(near, 0))
                rows.append((p + g * prof[c, 0] + m * prof[c, 1], unit(g * nn[0] + m * nn[1]) * (-1 if flip else 1)))
            parts.append(strip(rows, e, flip=flip))
    return join(parts)


def tube(runs, radius, a=0.0, b=0.0, sides=8, squash=1.0):
    ang = np.linspace(0, -2 * np.pi, sides + 1)
    prof = [(a + radius * np.cos(x), b + radius * squash * np.sin(x)) for x in ang]
    return sweep(runs, prof, "smooth")
