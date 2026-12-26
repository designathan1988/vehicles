"""medium.glb, far.glb and distant.glb of the vehicles on rails, from the same drawings. python rail_fleet.py ID"""
import paths
import sys
import numpy as np
import rail_kit as K
import rail_parts as R
from fleet import BLACK, DARK, LENS, TYRE, Fleet, quad, slim
from model import facing
from skin import All, Any, Grow, Half, Line, Out, Skin, front_view, side_view, unit

STEEL = (.16, .16, .165)
MOST = dict(medium=1990, far=298, distant=60)
box_ = lambda z, y, w, h: K.strip_of(z - w / 2, z + w / 2, y - h / 2, y + h / 2)


def skin_part(fl, base, zones, target, error, place, holes=()):
    """zones: (field or None, part, colour, limb), the first that holds a triangle takes it."""
    s = Skin(base.b.copy(), base.m.copy(), base.t.copy())
    for f, *_ in zones:
        if f is not None:
            s.cut(f)
    for f in holes:
        s.cut(f)
    keep = np.ones(len(s.t), bool)
    for f in holes:
        keep &= ~s.below(f)
    part = np.full(len(s.t), -1)
    for k, (f, *_) in enumerate(zones):
        part[(part < 0) & (np.ones(len(s.t), bool) if f is None else s.below(f))] = k
    p, n, t, z, _ = slim(s, keep, part, np.zeros(len(s.t), int), max(target // 2, 20), .06, error)
    for k, (_, tag, colour, *limb) in enumerate(zones):
        tri = t[z == k]
        if not len(tri):
            continue
        used, inv = np.unique(tri, return_inverse=True)
        for side in (1, -1):
            q, m, tt = p[used] * [side, 1, 1], n[used] * [side, 1, 1], inv.reshape(-1, 3) if side > 0 else inv.reshape(-1, 3)[:, ::-1]
            tg = {8: 9, 9: 8}.get(tag, tag) if side < 0 else tag
            q, m = place(q, m)
            if tg in (8, 9):
                x = q[:, 0].mean()
                tg = 8 if x > 0 else 9
                mid = (q.min(0) + q.max(0)) / 2
                fl.add(q, m, tt, tg, 4, mid[:2], colour)
            else:
                fl.add(q, m, tt, tg, 0, (0, 0), colour)


def block(fl, size, at, part=0, colour=None, place=lambda p, n: (p, n), skip=()):
    p, n, t = R.plain(size, at, skip)
    p, n = place(p, n)
    fl.add(p, n, t, part, 0, (0, 0), colour)


def wheels(fl, hubs, radius, x, sides, wide=.12):
    """Each wheel shows its outer face and a little of its tread."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False) + np.pi / sides
    ring = np.column_stack([np.cos(a), np.sin(a)]) * radius
    i = np.arange(sides)
    j = (i + 1) % sides
    for y, z in hubs:
        for s in (1, -1):
            face = np.column_stack([np.full(sides, s * x), ring[:, 0] + y, ring[:, 1] + z])
            fan = np.array([[0, k, k + 1] for k in range(1, sides - 1)])
            nn = np.tile([float(s), 0, 0], (sides, 1))
            f = facing(face, fan)
            fan = fan if f[0, 0] * s > 0 else fan[:, ::-1]
            colour = np.array([STEEL if k % 3 else DARK for k in range(sides)]) if sides > 6 else STEEL
            fl.add(face, nn, fan, 0, 1, (y, z), colour)
            if sides > 6:
                back = face - [s * wide, 0, 0]
                p, n = np.concatenate([face, back]), np.concatenate([np.column_stack([np.zeros(sides), np.cos(a), np.sin(a)])] * 2)
                t = np.concatenate([np.stack([i, j, j + sides], 1), np.stack([i, j + sides, i + sides], 1)])
                f = (facing(p, t) * n[t[:, 0]]).sum(1)
                fl.add(p, n, np.where((f < 0)[:, None], t[:, ::-1], t), 0, 1, (y, z), STEEL)


def body(fl, car, level, target, place):
    """The shell with windows, doors, bands and lamps as its parts."""
    d, before = car.d, fl.triangles()
    f, (w, h) = d.FLOOR, d.DOOR
    zones, glass = [], LENS[4]
    door_colour = getattr(d, "DOOR_COLOUR", (.42, .010, .014))
    if d.NOSE:
        d.fields()
        zones += [(q, tag, colour) for q, tag, colour in d.fleet_front(level)]
    if level == "medium":
        for z in d.DOORS:
            for s in (1, -1):
                zones.append((box_(z + s * w / 4, f + 1.24, .36, 1.12), 4, glass))
            zones.append((box_(z, f + h / 2, w, h), 0, door_colour))
        for z, y, a, b, *_ in d.WINDOWS:
            zones += [(box_(z, y + b / 2 - .09, a - .06, .14), 11, (.10, .10, .095)), (box_(z, y, a, b), 4, glass)]
        zones += [(K.strip_of(-20, 20, *d.BAND), 7, BLACK)]
        zones += [(K.strip_of(-20, 20, *q), 0, c) for q, c in getattr(d, "STRIPES", [])]
    else:
        zones += [(K.strip_of(*getattr(d, "FAR_BAND", (-20, 20)), *d.BAND), 4, glass)]
        if hasattr(d, "LOW"):
            zones += [(Half((0, 1, 0), d.LOW[0]), 0, d.LOW[1])]
        if max(door_colour) > .05:  # coloured doors are what one knows the train by
            for z in d.DOORS:
                x = car.wide(f + 1.0) + .012
                for s in (1, -1):
                    c = np.array([(s * x, f, z + s * w / 2), (s * x, f, z - s * w / 2), (s * (x - .02), f + h, z - s * w / 2), (s * (x - .02), f + h, z + s * w / 2)])
                    quad(fl, place(c, np.zeros((4, 3)))[0], 0, colour=door_colour)
    zones += [(Half((0, -1, 0), -d.ROOF_LINE), 6, (1, 1, 1)), (None, 1, (1, 1, 1))]
    skin_part(fl, car.base, zones, target - fl.triangles() + before, .02 if level == "medium" else .12, place, d.fleet_holes(level) if hasattr(d, "fleet_holes") else ())


def ring_of(car, count):
    q = np.asarray(car.ring)[:, :2]
    q = q if q[0, 1] < q[-1, 1] else q[::-1]
    want = {1: [], 4: [0, .24, .62, .86, 1], 6: [0, .10, .5, .68, .80, .90, 1]}[count]
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    way /= way[-1]
    half = np.array([[np.interp(s, way, q[:, 0]), np.interp(s, way, q[:, 1])] for s in want])
    return np.concatenate([half, (half * [-1, 1])[::-1][1:]])


def caps(fl, car, place, level):
    from rail_kit import flat
    d = car.d
    q = ring_of(car, 6 if level == "medium" else 4)
    for z, s in [(d.BACK, -1)] + ([] if d.NOSE else [(d.FRONT, 1)]):
        p, n, t = flat(q, z, "z", s)
        p, n = place(p, n)
        fl.add(p, n, t, 1, 0, (0, 0), (1, 1, 1))
        if level == "medium" or getattr(d, "CAP", True):
            y0, y1 = d.FLOOR, d.FLOOR + 1.98
            c = [(-.72, y0, z + s * .01), (.72, y0, z + s * .01), (.72, y1, z + s * .01), (-.72, y1, z + s * .01)]
            c, _ = place(np.array(c if s > 0 else c[::-1]), np.zeros((4, 3)))
            quad(fl, c, 0, colour=DARK)


def hull(fl, car, place, back_cap=True, lamps=True):
    """Sixty triangles or fewer for the whole: rings of seven corners along the body."""
    d = car.d
    q = np.asarray(car.ring)[:, :2]
    y = [d.SIDE[0][1], d.BAND[0], d.BAND[1], getattr(d, "HULL_TOP", d.TOP[0][1])]
    both = hasattr(d, "HULL_BACK")  # a nose at each end
    x = [car.wide(d.SIDE[2][1]), car.wide(d.BAND[0]), car.wide(d.BAND[1] - .02), .80]
    parts = [1, 4, 1]
    low = getattr(d, "LOW", None)
    if low:  # the coloured skirt
        x, y, parts = [x[0], car.wide(low[0]), *x[1:]], [y[0], low[0], *y[1:]], [0, *parts]
    m_ = len(x)
    rings = [getattr(d, "HULL_BACK", (d.BACK, 1, 0))] + d.HULL
    rows = []
    for z, k, drop in rings:
        half = [(a * k, b - drop * max(0, (b - 1.2) / 2.6), z) for a, b in zip(x, y)]
        rows.append(np.array(half + [(-a, b, c) for a, b, c in half[::-1]]))
    parts = [*parts, 6, *parts[::-1]]
    lean = lambda p: unit(np.column_stack([p[:, 0], (p[:, 1] - 2.1) * .9, np.zeros(len(p))]))
    c = np.array([0, 2.2, 0])
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(2 * m_ - 1):
            corners = np.array([a[k], b[k], b[k + 1], a[k + 1]])
            n = unit(np.cross(corners[1] - corners[0], corners[2] - corners[0])[None])[0]
            if n @ (corners.mean(0) - [0, 2.2, corners[:, 2].mean()]) < 0:
                corners, n = corners[::-1], -n
            p, m = place(corners, unit(n * .7 + lean(corners) * .5))
            fl.add(p, m, [[0, 1, 2], [0, 2, 3]], parts[k], colour=(1, 1, 1) if parts[k] == 6 else low[1] if parts[k] == 0 else None)
    for row, s, on in ((rows[0], -1, back_cap), (rows[-1], 1, True)):
        if not on:
            continue
        for lo, hi, tag in (*(((0, 1, 0),) if low else ()), (m_ - 4, m_ - 3, 1), (m_ - 3, m_ - 2, 4 if (s > 0 or both) and d.NOSE else 1), (m_ - 2, m_ - 1, 1)):
            corners = np.array([row[lo], row[2 * m_ - 1 - lo], row[2 * m_ - 1 - hi], row[hi]])
            n = unit(np.cross(corners[1] - corners[0], corners[2] - corners[0])[None])[0]
            if n[2] * s < 0:
                corners, n = corners[::-1], -n
            p, m = place(corners, np.tile(n, (4, 1)))
            fl.add(p, m, [[0, 1, 2], [0, 2, 3]], tag, colour=low[1] if tag == 0 else None)
    if both:
        for s, tag in ((1, 2), (-1, 3)):
            quad(fl, [(s * a, b, s * 8.73) for a, b in ((-.95, .62), (.95, .62), (.95, .84), (-.95, .84))], tag)
    elif d.NOSE and lamps:
        z = rows[-1][0][2] + .03
        for s in (1, -1):
            x0, x1, y0, y1 = getattr(d, "LAMP_AT", (.55, 1.10, 1.42, 1.70))
            c_, _ = place(np.array([(s * a, b, z) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))][::s]), np.zeros((4, 3)))
            quad(fl, c_, 2 if lamps is True else lamps)


SAME = lambda p, n: (p, n)
TURNED = lambda p, n: (p * [-1, 1, -1], n * [-1, 1, -1])


def main(name):
    import rail_build
    from rail_car import Car
    K.level(1)
    for level in ("medium", "far", "distant"):
        fl = Fleet()
        d = rail_build.drawing(name)
        bodies = d.bodies(level) if hasattr(d, "bodies") else [(d, SAME, True)]
        d.fleet_things(fl, level)
        left = MOST[level] - fl.triangles()
        for k, (q, place, lamps) in enumerate(bodies):
            car = Car(q)
            if level == "distant":
                hull(fl, car, place, lamps=lamps)
                continue
            before = fl.triangles()
            if level == "medium" or getattr(d, "CAP", True):
                caps(fl, car, place, level)
            share = (MOST[level] - fl.triangles()) // (len(bodies) - k)
            body(fl, car, level, share, place)
        size = fl.save(f"{paths.VEHICLES}models/{name}/{level}.glb")
        print(name, level, fl.triangles(), "of", MOST[level], size // 1024, "KB")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        main(n)
