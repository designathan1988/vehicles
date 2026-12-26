"""What the vehicles on rails are built from: body shell cut from one surface, windows, plug doors, lining, seats, poles, bogies, couplers, roof things.
The body looks to +Z. y = 0 is the top of the rail. LOD 0 builds the close level, 1 the near one."""
import numpy as np
import panel as P
from forms import aim, box, brick, curve, face_out, lathe, loft, move, pipe, rod, rounded, slab, spin, sweep_line
from model import Model, smooth
from panel import contour, join, panel, rim, strip, sweep
from skin import All, Any, Grow, Half, Line, Out, Skin, front_view, outline, side_view, tessellate, unit
from surface import Cage
from thin import thin, thin_sheet

LOD = 0


def level(k):
    global LOD
    LOD = P.COARSE = k


# ---------------------------------------------------------------- the surface
def cage(section_top, section_side, stations, nose=None, end=-9.5, start=9.5):
    """section_top: (x, y) from the middle of the roof to the shoulder; section_side: (x, y) from the bottom up to the shoulder (the same point).
    stations: (z, share of the width, drop of the roof) front to rear. nose: dict(z=[(y, z)], round=[(y, metres the corner lies back)], power) or None for a flat end."""
    top_, side_ = np.array(section_top, float), np.array(section_side, float)
    y0, ys = side_[0, 1], side_[-1, 1]
    st = [tuple(s) for s in stations] + [(end, 1, 0)] if nose else [(start, 1, 0), (0, 1, 0), (end, 1, 0)]
    top, side = [], []
    for z, k, drop in st:
        lift = lambda y: y - drop * np.clip((y - 2.0) / (top_[0, 1] - 2.0), 0, 1) ** 1.0
        top.append([(x * k, lift(y), z) for x, y in top_])
        side.append([(x * k, lift(y), z) for x, y in side_])
    top, side = np.array(top), np.array(side)
    J, R = len(top_), len(side_)
    front, rear = np.zeros((J, R, 3)), np.zeros((J, R, 3))
    rear_z = st[-1][0]
    for j in range(J):
        for r in range(R):
            share = (side_[r, 1] - y0) / (ys - y0)
            x = top_[j, 0] / top_[-1, 0] * side_[r, 0]
            rear[j, r] = (x, y0 + share * (top[-1][j, 1] - y0), rear_z - .001)
            if nose:
                y = y0 + share * (top[0][j, 1] - y0)
                zc, back = np.interp(y, *np.array(nose["z"]).T), np.interp(y, *np.array(nose["round"]).T)
                k = np.interp(y, *np.array(nose["wide"]).T)
                front[j, r] = (x * k, y, zc - back * (top_[j, 0] / top_[-1, 0]) ** nose.get("power", 2.6))
            else:
                front[j, r] = (x, y0 + share * (top[0][j, 1] - y0), st[0][0] + .001)
    if nose:  # the front edge of the roof and of the sides lies on the nose
        for j in range(J):
            x, y = top[0][j, :2]
            zc, back = np.interp(y, *np.array(nose["z"]).T), np.interp(y, *np.array(nose["round"]).T)
            top[0][j] = (x, y, zc - back * (top_[j, 0] / top_[-1, 0]) ** nose.get("power", 2.6))
        for r in range(R):
            x, y = side[0][r, :2]
            zc, back = np.interp(y, *np.array(nose["z"]).T), np.interp(y, *np.array(nose["round"]).T)
            side[0][r] = (side_[r, 0] * np.interp(y, *np.array(nose["wide"]).T), y, zc - back)
        top[0][-1] = side[0][-1]
    return Cage(top, side, front, rear)


def skin(c, longest=.6, angle=None):
    return tessellate(c, angle=angle or (7.0 if LOD == 0 else 16.0), longest=longest)


def half_width(base, z=-3.0):
    """x of the body's side by height, at a place where it is straight, and the outline there."""
    runs = contour(Skin(base.b, base.m, base.t), Half((0, 0, 1), z), most=.05, slack=0)
    c = max((r[0] for r in runs), key=len)
    c = c[np.argsort(c[:, 1])] if c[0, 1] > c[-1, 1] else c
    side = c[c[:, 1] < c[np.argmax(c[:, 0]), 1] + .9]
    order = np.argsort(side[:, 1])
    return lambda y: float(np.interp(y, side[order, 1], side[order, 0])), c


def rect(z, y, w, h, r):
    """Outline in the side view, middle (z, y)."""
    rr = r if np.ndim(r) else (r,) * 4
    w, h = w / 2, h / 2
    return Line(outline([(z - w, y - h, rr[0]), (z + w, y - h, rr[1]), (z + w, y + h, rr[2]), (z - w, y + h, rr[3])], step=.012 if LOD == 0 else .05), side_view)


def poly(points, view=side_view):
    return Line(outline(points, step=.012 if LOD == 0 else .06), view)


def strip_of(z0, z1, y0, y1):
    return Line([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], side_view)


def patch(base, z0=-3.0, long=1.6):
    """The straight part of the body, brought to z = 0: whatever repeats is cut from it once."""
    s = Skin(base.b, base.m, base.t)
    for z, d in ((z0 + long, 1), (z0 - long, -1)):
        f = Half((0, 0, d), z * d)
        s.cut(f)
        s = s.pick(s.below(f))
    return Skin(s.b - [0, 0, z0], s.m, s.t)


# ---------------------------------------------------------------- sheets cut from it
def shell(base, holes, zones, hem=.030, r=.0035, sag=.0004, most=.45, offset=0.0, error=.0005, flip=False, edges=True, smooth_=False):
    """The surface without its holes: [(material, part)]. zones: (field, material), the last one with field None takes the rest. The edge of every hole is rounded and
    goes `hem` deep. Neighbour zones share their corners. smooth_: a hidden sheet that is looked at from near and is curved keeps its lean."""
    if LOD:
        r, sag, error = 0.0, .004, .0025
    s = Skin(base.b, base.m, base.t)
    fields = list(holes) + [f for f, _ in zones if f is not None]
    for f in fields:
        s.refine(f, sag, most, .006 if LOD == 0 else .05)
    for f in fields:
        s.cut(f)
    keep = np.ones(len(s.t), bool)
    for f in holes:
        keep &= ~s.below(f)
    s = Skin(s.b, s.m, s.t[keep])
    tag = np.full(len(s.t), -1)
    for k, (f, _) in enumerate(zones):
        tag[(tag < 0) & (np.ones(len(s.t), bool) if f is None else s.below(f))] = k
    out = []
    count = np.zeros(len(s.b), int)
    for k in range(len(zones)):
        count[np.unique(s.t[tag == k])] += 1
    lock = count > 1
    all_rim = rim(s.t)
    lock[all_rim.ravel()] = True
    p, n = s.b + s.m * offset, s.m
    sheets = {}
    for k, (_, mat) in enumerate(zones):
        t = s.t[tag == k]
        if len(t):
            t = thin_sheet(p, n, t, error, .02, lock.astype(np.uint8))
            sheets.setdefault(mat, []).append((p, -n if flip else n, t[:, ::-1] if flip else t))
    if edges:
        for k_hole, f in enumerate(holes):
            deep = hem[k_hole] if np.ndim(hem) else hem
            d, g, _ = f(s.b, s.m)
            on = np.abs(d) < 3e-3  # corners that later cuts brought in may lie a little beside the line
            # each edge takes the material of its triangle
            for k, (_, mat) in enumerate(zones):
                t = s.t[tag == k]
                if not len(t):
                    continue
                e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
                key = np.sort(e, 1).astype(np.int64)
                key = key[:, 0] << 32 | key[:, 1]
                rk = np.sort(all_rim, 1).astype(np.int64)
                e = e[np.isin(key, rk[:, 0] << 32 | rk[:, 1])]
                e = e[on[e].all(1)]
                if not len(e):
                    continue
                used, inv = np.unique(e, return_inverse=True)
                inv = inv.reshape(-1, 2)
                q, nn = p[used], -n[used] if flip else n[used]
                gg = -unit(g[used] - (g[used] * nn).sum(1, keepdims=True) * nn)  # into the hole
                rows = [(q, nn)]
                if r:
                    for a in (.6, 1.0):
                        drop = 1 - np.sqrt(1 - a * a)
                        rows.append((q + gg * a * r - nn * drop * r, unit(nn * np.sqrt(1 - a * a) + gg * a)))
                parts = [strip(rows, inv)] if r else []
                if deep:
                    a = q + gg * r - nn * r
                    parts.append(strip([(a, gg), (a - nn * deep, gg)], inv))
                if parts:
                    j = join(parts)
                    sheets.setdefault(mat, []).append((j[0], j[1], j[2][:, ::-1]) if flip else j)
    e, bend = ((.0005, .016) if offset == 0 or smooth_ else (.0010, .003)) if LOD == 0 else (.0035, .006)
    # sheet and edge apart, so that the lean of the rounded edge never leaks into the flat of the sheet
    return [(m, join([thin(*q, e, bend) for q in v if len(q[2])])) for m, v in sheets.items()]


def ring(base, field, profile, normals=None, flip=False):
    """A strip along an outline; profile in (metres away from the outline, metres above the skin)."""
    runs = contour(Skin(base.b, base.m, base.t), field, most=.4, sag=.0005)
    return thin(*sweep(runs, profile, normals, flip), .0008 if LOD == 0 else .004, .002)


def seal(base, field, deep=.0165):
    """The rubber that holds a pane: seen from outside and from inside, it also closes the gap between the two skins of the wall."""
    return ring(base, field, [(.020, -deep), (-.009, -deep), (-.011, -.013), (-.010, -.0045), (.006, -.0012)])


def pane(base, field, offset=-.010, thick=.005):
    """A pane that follows the body."""
    out = shell(base, [Out(field)], [(None, "g")], hem=0 if LOD else thick, r=0 if LOD else .0015, offset=offset)
    return out[0][1]


# ---------------------------------------------------------------- putting things in place
def put(m, node, parts, by=(0, 0, 0), turn=None, mirror=False, back=False, rename=None):
    """parts: [(material, part)] or {material: part}. mirror: to the other side (x). back: turned round to the rear (z), as in a mirror."""
    for mat, q in (parts.items() if isinstance(parts, dict) else parts):
        p, n, t = q[:3]
        uv = q[3] if len(q) > 3 else None
        f = np.array([-1.0 if mirror else 1, 1, -1.0 if back else 1])
        if turn is not None:
            p, n = p @ turn.T, n @ turn.T
        p, n = p * f, n * f
        t = t[:, ::-1] if mirror != back else t
        m.add(node, (rename or {}).get(mat, mat), p + np.asarray(by, float), n, t, uv)


def gather(parts):
    out = {}
    for mat, q in parts:
        out.setdefault(mat, []).append(q)
    done = {}
    for mat, v in out.items():
        done[mat] = join([q[:3] for q in v])
        if any(len(q) > 3 for q in v):  # pieces of a shared picture keep their place in it
            done[mat] += (np.concatenate([q[3] if len(q) > 3 else np.full((len(q[0]), 2), .985) for q in v if len(q[2])]),)
    return done


def thinner(parts, error=.0006, bend=.006):
    return {k: thin(*v, error, bend) if len(v) == 3 and len(v[2]) > 24 else v for k, v in parts.items()}


SIDES = lambda close, near: close if LOD == 0 else near


def bar(a, b, r, mat="metal"):
    return mat, rod(a, b, r, SIDES(12, 5)) if LOD == 0 else tube_only(a, b, r, 5)


def tube_only(a, b, r, sides):
    """A bar without its ends."""
    a, b = np.array(a, float), np.array(b, float)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    m = aim(b - a)
    w = m[:, 0] * np.cos(ang)[:, None] + m[:, 1] * np.sin(ang)[:, None]
    p, n = np.concatenate([a + w * r, b + w * r]), np.concatenate([w, w])
    i, j = np.arange(sides), (np.arange(sides) + 1) % sides
    return p, n, np.concatenate([np.stack([i, j, j + sides], 1), np.stack([i, j + sides, i + sides], 1)])


def bent(points, r, mat="metal", step=.05):
    return mat, pipe(points, r, SIDES(10, 5), SIDES(step, .25))


def flat(points, y_or_z, axis="y", up=1, holes=(), mat=None):
    """A flat sheet from an outline. axis y: points (x, z) at height; axis z: points (x, y) at z."""
    import mapbox_earcut as earcut
    rings = [np.array(points, float)] + [np.array(h, float) for h in holes]
    q = np.concatenate(rings)
    t = earcut.triangulate_float64(q, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int)
    c = np.full(len(q), float(y_or_z))
    if axis == "y":
        p, n = np.stack([q[:, 0], c, q[:, 1]], 1), np.array([0.0, up, 0])
    else:
        p, n = np.stack([q[:, 0], q[:, 1], c], 1), np.array([0.0, 0, up])
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) @ n
    t = np.where((f < 0)[:, None], t[:, ::-1], t)
    return p, np.tile(n, (len(p), 1)), t


def edge_wall(points, z0, z1, inward=True, closed=True):
    """The wall that an outline (x, y) leaves when it goes from z0 to z1."""
    q = np.array(points, float)
    q2 = np.roll(q, -1, 0) if closed else q[1:]
    q1 = q if closed else q[:-1]
    d = unit(q2 - q1)
    nn = np.stack([d[:, 1], -d[:, 0]], 1)
    area = (q1[:, 0] * q2[:, 1] - q1[:, 1] * q2[:, 0]).sum()
    nn = nn * (1 if area > 0 else -1) * (-1 if inward else 1)
    p, n, t = [], [], []
    for k, (a, b, m) in enumerate(zip(q1, q2, nn)):
        p += [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]
        n += [(m[0], m[1], 0)] * 4
        t += [(4 * k, 4 * k + 1, 4 * k + 2), (4 * k, 4 * k + 2, 4 * k + 3)]
    p, n, t = np.array(p), np.array(n, float), np.array(t)
    f = (np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) * n[t[:, 0]]).sum(1)
    return p, n, np.where((f < 0)[:, None], t[:, ::-1], t)


def hull_ring(line, scale=1.0, by=0.0):
    """Whole closed outline from the half one of half_width."""
    c = np.asarray(line)[:, :2]
    c = c[np.argsort(c[:, 1])] if False else c
    return np.concatenate([c, (c * [-1, 1])[::-1][1 if abs(c[-1, 0]) < 1e-6 else 0:]])
