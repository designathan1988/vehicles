"""medium, far and distant of buses and coaches: the hull in few cells, cut into the parts the game knows."""
import numpy as np
import shapely
from coachwork import cut, mirror, rect, union
from fleet import Fleet, RIM, TYRE, quad
from forms import brick
from model import facing
from skin import unit


class Far(Fleet):
    """One mesh; patches of the hull with their part and movement."""

    def patch(self, h, region, part, limb=0, about=(0, 0), colour=None, off=0.0):
        p, n, t = h.sheet(region, off)
        if len(t):
            self.add(p, n, t, part, limb, about, colour)


def coarse(h, nose, tail, v):
    """Few lines for the cells. nose, tail: places from the middle of the nose and of the tail outward."""
    half = np.array([*nose, *(h.half - np.array(tail))])
    one = np.unique(np.round(np.concatenate([-half, half]), 6))
    h.u = np.unique(np.round(np.concatenate([one, one + 2 * h.half]), 6))
    h.v = np.array([*v, h.v_top])


def wheels(fl, places, specs, sides, spokes, flush=None):
    """flush: where the outer faces lie, just outside a skin that has no arches cut into it."""
    base = places["wheel_fl"][2] - places["wheel_rl"][2]
    for node, hub in places.items():
        radius, width, twin = specs[node[:7]]
        s, h, rim = np.sign(hub[0]), width / 2, radius * .56
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False) + (np.pi / 2 if sides < 9 else 0)
        ring = lambda r, x: np.column_stack([np.full(sides, x), r * np.cos(a), r * np.sin(a)])
        i, j = np.arange(sides), (np.arange(sides) + 1) % sides
        rows = [ring(rim, h * .92), ring(radius * .985, h * .97), ring(radius, h * .8), ring(radius, -h * .9)]
        P, N, T, K, at = [], [], [], [], 0
        def put(p, n, t, colour):
            nonlocal at
            P.append(p), N.append(n), T.append(np.asarray(t) + at), K.append(np.tile(colour, (len(p), 1)))
            at += len(p)
        for k in (0, 1, 2) if spokes else (2,):
            out = unit(ring(1, 0)) + (np.array([3.0, 0, 0]) if k == 0 else 0)
            put(np.concatenate([rows[k], rows[k + 1]]), unit(np.concatenate([out, out])), np.concatenate([np.stack([i, i + sides, j], 1), np.stack([j, i + sides, j + sides], 1)]), TYRE)
        if spokes:
            for k in range(sides):
                p = np.array([[h * (.55 if twin else 1.0), 0, 0], rows[0][k] * [.98, 1, 1], rows[0][(k + 1) % sides] * [.98, 1, 1]])
                put(p, np.tile([1.0, 0, 0], (3, 1)), [[0, 1, 2]], RIM if k % 2 == 0 else (.20, .20, .21))
        else:
            x = flush - abs(hub[0])
            for r, d, colour in ((radius, 0, TYRE), (rim, .006, (.26, .26, .27)))[:2 if sides > 6 else 1]:
                put(ring(r, x + d), np.tile([1.0, 0, 0], (sides, 1)), [[0, k, k + 1] for k in range(1, sides - 1)], colour)
        p, n, t, c = (np.concatenate(q) for q in (P, N, T, K))
        f = (facing(p, t) * n[t[:, 0]]).sum(1) < 0
        t = np.where(f[:, None], t[:, ::-1], t)
        steered = node[6] == "f"
        fl.add(p * [s, 1, 1] + hub, n * [s, 1, 1], t if s > 0 else t[:, ::-1], hub[0] if steered else 0, -base if steered else 1, (hub[1], hub[2]), c)


def block(fl, size, at, part, cut_=.03, **k):
    p, n, t = brick(size, cut_)
    fl.add(p + at, n, t, part, **k)


def lens(fl, h, region, part):
    """A turn lamp: it blinks around its own middle."""
    p, n, t = h.sheet(region, 0.0)
    fl.add(p, n, t, part, 4, ((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2))


def bottom(fl, h, y, z0, z1, x=1.2):
    quad(fl, [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)], 0, colour=(.02, .02, .02))


def whole_bus(fl, h, L, level, d, far):
    """far: what the design tells for these levels: colours [(region, colour)], turn and head (regions of the left nose lamp), tail [(v0, v1, part)],
    top (the glass's upper edge), ends (z where the side glass begins and ends), landing (floor inside a door), out (does a door's leaf turn about its front edge alone),
    mirror (place on the left), unit (size and middle z of the machine on the roof), plates (v ahead, v behind)."""
    S, half, first = h.sz, h.half, L.first
    used = []

    def zone(region, part, **k):
        region = cut(region, *used)
        fl.patch(h, region, part, **k)
        used.append(region)

    slim = lambda g, e=.03: g.simplify(e)
    turn = lambda g: union(g.intersection(rect(0, half, 0, 9)), shapely.affinity.translate(g, -2 * half, 0).intersection(rect(-half, 0, 0, 9)))  # from the loop round the tail to -half..half
    lamp = L.lamp_r.bounds
    if level == "medium":
        coarse(h, (0, .60, 1.05, 1.30, 1.48, first), (0, .75, .98, 1.12, 1.26), (h.bottom, .82, far["top"], far["top"] + .16, far["top"] + .30, far["top"] + .46, far["top"] + .63))
        for z in sorted({w[2] for w in d.WHEELS.values()}):
            for s in (1, -1):
                a = np.linspace(np.pi, 0, 8)
                used.append(shapely.Polygon(np.concatenate([[(s * S(z) - .60, .1)], np.column_stack([s * S(z) + .60 * np.cos(a), .5217 + .60 * np.sin(a)]), [(s * S(z) + .60, .1)]])))
        # doors: every leaf turns about its own edge
        top = far["door_top"]
        for z0, z1 in d.DOORS.values():
            mid = (z0 + z1) / 2
            for a, b, limb, edge in ((z0, z1, 2, z0),) if far["out"] else ((z0, mid, 2, z0), (mid, z1, 3, z1)):
                region, about = rect(-S(a), -S(b), .345, top), (-h.half_w + .03, edge)
                glass = rect(-S(a - .06), -S(b + .06), far["door_glass"], top - .06)
                fl.patch(h, glass, 4, limb=limb, about=about)
                fl.patch(h, region.difference(glass), 1 if far["out"] else 7, limb=limb, about=about)
                used.append(region)
            y = far["landing"]
            quad(fl, [(-.62, y, z1), (-.62, y, z0), (-.62, top, z0), (-.62, top, z1)], 11, colour=(.16, .16, .165))
            quad(fl, [(-1.24, .36, z1), (-1.24, .36, z0), (-.62, y, z0), (-.62, y, z1)], 10)
            for z, w in ((z0, -1), (z1, 1)):
                c = [(-1.24, .36, z), (-.62, y, z), (-.62, top, z), (-1.24, top, z)]
                quad(fl, c if w > 0 else c[::-1], 10)
        for s, end in ((1, 8), (-1, 9)):
            side = (lambda g: g) if s > 0 else mirror
            amber = side(shapely.Polygon(far["turn"]))
            lens(fl, h, amber, end)
            used.append(amber)
            zone(side(shapely.Polygon(far["head"])), 2)
            for v0, v1, part in far["tail"]:
                k = rect(s * lamp[0], s * lamp[2], v0, v1)
                if part == 8:
                    lens(fl, h, k, end)
                    used.append(k)
                else:
                    zone(k, part)
        zone(L.sign_f, 5, colour=(.20, .11, .015))
        zone(slim(L.screen), 4), zone(slim(L.grille), 7), zone(slim(L.mask), 7)
        for p in L.panes.values():
            x0, y0, x1, y1 = p.bounds
            zone(rect(x0 + .05, x1 - .05, y0 + .05, y1 - .05), 4)
        zone(slim(L.band_l), 7), zone(slim(L.band_r), 7)
        zone(turn(slim(L.window_r)), 4), zone(turn(slim(L.tail_mask)), 7)
        zone(rect(-half, half, h.bottom, .36), 0)
        for region, colour in far["colours"]:
            zone(turn(slim(region, .02)), 0, colour=colour)
        zone(rect(-half, half, h.bottom, h.v_top), 1)
        wheels(fl, d.WHEELS, d.SPECS, 14, True)
        (wide, long), z = far["unit"]
        block(fl, (wide, .20, long), (0, h.height - .022, z), 0, .05, colour=(.62, .62, .61))
        x, y, z = far["mirror"]  # the game measures this level with its mirrors: they stay inside the slack
        for s in (1, -1):
            block(fl, (.10, .40, .20), (s * x, y, z), 7)
            block(fl, (.05, .05, .30), (s * (x - .065), y + .55, z), 7)
        bottom(fl, h, .30, -h.length / 2 + .35, h.length / 2 - .35)
        va, vb = far["plates"]
        z = h.at(0, va)[2] + .012
        quad(fl, [(-.2, va - .065, z), (.2, va - .065, z), (.2, va + .065, z), (-.2, va + .065, z)], 13)
        z = h.at(half, vb)[2] - .012
        quad(fl, [(.2, vb - .065, z), (-.2, vb - .065, z), (-.2, vb + .065, z), (.2, vb + .065, z)], 13)
        return
    z0, z1 = far["ends"]
    if level == "far":
        coarse(h, (0, .95, 1.36, first), (0, .90, 1.20), (h.bottom, far["top"], far["top"] + .28, far["top"] + .58))
    else:
        coarse(h, (0, 1.30, first), (0, 1.12), (h.bottom, far["top"], far["top"] + .38))
    x0, y0, x1, y1 = shapely.Polygon(far["head"]).bounds
    for s in (1, -1):
        zone(rect(s * x0, s * x1, y0, max(y1, y0 + (.20 if level == "far" else .30))), 2)
        zone(rect(s * lamp[0], s * lamp[2], lamp[1] + .06, lamp[3] - .06), 3)
        for a, b in d.DOORS.values() if s < 0 and level == "far" else ():
            zone(rect(-S(a), -S(b), .36, far["top"]), 4)
        zone(rect(s * S(z0), s * S(z1), d.SILL, far["top"]), 4)
    if level == "far":
        zone(L.sign_f, 5, colour=(.20, .11, .015))
        a, b = L.window_r.bounds[1], L.window_r.bounds[3]
        zone(rect(half - .95, half, a, b), 4), zone(rect(-half, -half + .95, a, b), 4)
    zone(rect(-first, first, L.screen.bounds[1], far["top"]), 4)
    for region, colour in far["colours"] if level == "far" else ():
        zone(turn(slim(region, .10)).intersection(rect(-half, half, h.bottom, far["top"] + .28)), 0, colour=colour)
    zone(rect(-half, half, h.bottom, h.v_top), 1)
    wheels(fl, d.WHEELS, d.SPECS, 8 if level == "far" else 5, False, h.half_w + .012)
