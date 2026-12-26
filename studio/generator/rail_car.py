"""A car body on rails, put together from its drawing: shell, doors, windows, lining, floor, ceiling, ends."""
import numpy as np
from scipy.spatial import cKDTree
import rail_kit as K
import rail_parts as R
from forms import box, brick, lathe, loft, move, pipe, rod, rounded, slab
from materials import MAP
from model import Model, smooth
from panel import contour, join
from rail_kit import flat, outline, pane, put
from skin import All, Any, Grow, Half, Line, Out, Skin, front_view, side_view, unit

MAP.update(trim_dark=("plastic", (.050, .053, .058)), cab_wall=("plastic", (.20, .207, .218)), cab_top=("plastic", (.52, .52, .51)), livery_red=("plastic", (.30, .050, .030)), floor=("rubber", (.19, .195, .20)), floor_light=("rubber", (.23, .235, .24)), sill=("metal", (.62, .62, .63)), tactile=("rubber", (.62, .40, .02)),
           trim_white=("plastic", (.60, .605, .60)), handle=("plastic", (.70, .36, .012)), tail_off=("glass_lamp", (.50, .03, .03)), steel=("metal", (.55, .55, .56)), seat_shell=("plastic", (.30, .31, .325)), body_low=("plastic", (.035, .037, .041)))


class Car:
    """d: the drawing, an object with the constants of one type (see rail_metro.py)."""

    def __init__(self, d):
        self.d, self.m = d, Model()
        self.cage = K.cage(d.TOP, d.SIDE, d.STATIONS, d.NOSE, *([d.BACK - .7] + ([] if d.NOSE else [d.FRONT + .7])))
        s = K.skin(self.cage, .5 if K.LOD == 0 else 2.0)
        self.whole = Skin(s.b, s.m, s.t)
        ends = [Half((0, 0, -1), -d.BACK)] + ([] if d.NOSE else [Half((0, 0, 1), d.FRONT)])
        for f in ends:
            s.cut(f)
            s = s.pick(s.below(f))
        self.base = s
        self.wide, self.ring = K.half_width(self.whole, getattr(d, "STRAIGHT", -3.0))
        self.straight = K.patch(self.whole, getattr(d, "STRAIGHT", -3.0), 1.7)
        self.parts, self.points = [], []
        if d.NOSE:
            f = K.tessellate(self.cage, angle=1.6, longest=.03, levels=5)
            keep = f.b[:, 2] > d.FACE
            self.front_p, self.front_n = f.b[keep], f.m[keep]
            self.tree = cKDTree(self.front_p[:, :2])

    # ---- help
    def add(self, node, parts, both=False, **k):
        parts = K.gather(parts) if isinstance(parts, list) else parts
        put(self.m, node, parts, **k)
        if both:
            put(self.m, node, parts, **dict(k, mirror=True, by=np.asarray(k.get("by", (0, 0, 0)), float) * [-1, 1, 1]))

    def front(self, x, y):
        """Place and normal on the nose."""
        d, i = self.tree.query([abs(x), y], 6)
        w = 1 / np.maximum(d, 1e-6) ** 2
        p, n = (self.front_p[i] * w[:, None]).sum(0) / w.sum(), unit((self.front_n[i] * w[:, None]).sum(0)[None])[0]
        s = np.array([-1.0 if x < 0 else 1, 1, 1])
        return np.array([abs(x), y, p[2]]) * s, n * s

    def part(self, node, moves, axis, **k):
        a = np.array(axis, float)
        self.parts.append(dict(node=node, moves=moves, axis=[round(float(v), 4) + 0.0 for v in a / np.linalg.norm(a)], **k))

    def point(self, name, at, turn=0.0, parent="vehicle"):
        """turn: degrees about Y; a person at the point looks to +Z when it is 0, to +X at 90."""
        self.m.node(name, at, parent)
        if turn:
            self.m.turns = getattr(self.m, "turns", {})
            self.m.turns[name] = turn
        self.points.append(name)

    def belt(self, y, z0, z1, inset=0.0):
        """Outline (x, z) of the body at one height between two places, for floors and bellies that follow the nose."""
        if not hasattr(self, "_belts"):
            self._belts = {}
        if y not in self._belts:
            runs = contour(Skin(self.whole.b, self.whole.m, self.whole.t), Half((0, 1, 0), y), most=.2, slack=0)
            c = max((r[0] for r in runs), key=len)[:, [0, 2]]
            self._belts[y] = c[np.argsort(-c[:, 1], kind="stable")]
        c = self._belts[y]
        at = lambda z: float(np.interp(-z, -c[:, 1], c[:, 0])) - inset
        bend = c[(c[:, 1] > z0 + .02) & (c[:, 1] < z1 - .02) & (c[:, 1] > self.d.STATIONS[-1][0] if self.d.NOSE else False)]
        half = [(at(z0), z0)] + [(max(a - inset, 0), b) for a, b in bend[::-1]] + [(max(at(z1), 0), z1)]
        half = list(slim_ring(np.array(half), .004 if K.LOD == 0 else .03)) if len(half) > 2 else half
        return np.array([tuple(q) for q in half] + [(-a, b) for a, b in half[::-1]])

    # ---- the drawing in fields
    def door(self, z=0.0):
        d = self.d
        w, h = d.DOOR
        return K.rect(z, d.FLOOR + h / 2, w, h, (.02, .02, .09, .09))

    def window(self, z, y, w, h, r=.09):
        return K.rect(z, y, w, h, r)

    # ---- outside
    def body(self):
        d = self.d
        self.m.tag = "rail.shell"
        extra = list(d.holes(self))
        holes = [self.door(z) for z in d.DOORS] + [self.window(*w) for w in d.WINDOWS] + [f for f, _ in extra]
        hems = [.045] * len(d.DOORS) + [.012] * len(d.WINDOWS) + [h for _, h in extra]
        self.add("vehicle", K.shell(self.base, holes, d.zones(self), hems), both=True)
        self.m.tag = "rail.glass"
        for w in d.WINDOWS:
            z, rest = w[0], w[1:]
            f = Grow(self.window(0, *rest), -.004)
            q = [("glass_side", pane(self.straight, f, -.008))]
            if K.LOD == 0:
                q += [("rubber", K.seal(self.straight, f))]
            self.add("vehicle", q, both=True, by=(0, 0, z))

    def lining(self, z0, z1, colour="trim_white", low=None):
        """The inner skin from the floor up to the cove, with reveals round windows and doors."""
        d = self.d
        self.m.tag = "rail.lining"
        t = d.WALL
        inside = [Half((0, 1, 0), d.FLOOR), Half((0, -1, 0), -d.COVE), Half((0, 0, 1), z0), Half((0, 0, -1), -z1)]
        doors = [self.door(z) for z in d.DOORS if z0 < z < z1]
        panes = [Grow(self.window(*w), .012) for w in d.WINDOWS if z0 < w[0] < z1]
        zones = ([(Half((0, 1, 0), low[0]), low[1])] if low else []) + [(None, colour)]
        self.add("vehicle", K.shell(self.base, inside + doors + panes, zones, [0] * 4 + [t - .050] * len(doors) + [t - .016] * len(panes), offset=-t, flip=True, error=.002), both=True)

    def cove(self, z0, z1, colour="trim_white"):
        """Ceiling: from the lining over the slanted panel to the middle."""
        d = self.d
        self.m.tag = "rail.ceiling"
        line = np.array([(self.wide(d.COVE) - d.WALL, d.COVE)] + list(d.CEILING))
        self.add("vehicle", [(colour, extrude(line, z0, z1, down=True))], both=True)

    def floor(self, z0, z1, colour="floor", y=None):
        d = self.d
        self.m.tag = "rail.floor"
        x = self.wide(d.FLOOR + .05) - d.WALL + .004
        self.add("vehicle", [(colour, flat([(-x, z0), (x, z0), (x, z1), (-x, z1)], d.FLOOR))])
        sill = []
        for z in d.DOORS:
            if z0 < z < z1:
                w = d.DOOR[0] / 2
                sill.append(("sill", R.solid((d.WALL + .026, .012, 2 * w - .012), (x + (d.WALL + .026) / 2 - .032, d.FLOOR + .004, z), .003, 0)))
                sill.append(("tactile", R.plain((.05, .003, 2 * w), (x - .06, d.FLOOR + .002, z), ("-y",))))
                if K.LOD == 0:
                    for k in range(4):
                        sill.append(("rubber", R.plain((.008, .003, 2 * w - .03), (x - .015 + .022 * k, d.FLOOR + .0112, z), ("-y",))))
        if sill:
            self.add("vehicle", sill, both=True)

    def room(self):
        """Outline (x, y) of the inside, counter-clockwise from the floor's left corner."""
        d = self.d
        x = self.wide(d.FLOOR + .05) - d.WALL + .004
        half = [(x, d.FLOOR)] + [(self.wide(y) - d.WALL, y) for y in np.linspace(d.FLOOR + .3, d.COVE, 5)[:-1]] + [(self.wide(d.COVE) - d.WALL, d.COVE)] + list(d.CEILING)
        return half + [(-a, b) for a, b in half[::-1] if a > 1e-6]

    def end(self, z, sign, opening=None, inner="trim_white", outer="trim_dark"):
        """The flat end wall: sheet outside, sheet inside, reveal of the way through."""
        self.m.tag = "rail.end"
        ring = slim_ring(whole(self.ring), .0008 if K.LOD == 0 else .012)
        holes = [opening] if opening is not None else []
        parts = [(outer, flat(ring, z, "z", sign, holes))]
        zi = z - sign * .10
        if inner:
            parts.append((inner, flat(self.room(), zi, "z", -sign, holes)))
        if opening is not None:
            parts.append((inner or outer, K.edge_wall(opening, min(z, zi), max(z, zi))))
        self.add("vehicle", parts)

    def belly(self, z0, z1, y=None):
        self.m.tag = "rail.belly"
        y = y or self.d.SIDE[0][1] + .014
        self.add("vehicle", [("metal_dark", flat(self.belt(y, z0, z1, .005), y, up=-1))])

    # ---- doors that move
    def doors(self, colour="livery", glass=(.36, 1.12, 1.24), parent="vehicle"):
        """Two leaves to a doorway, flush with the body. A leaf moves on one straight way: along the body and, by OUT, out of it, so it stands clear of the skin when open."""
        d = self.d
        self.m.tag = "rail.doors"
        w, h = d.DOOR
        leaf = All(Grow(self.door(0), -.005), Half((0, 0, 1), -.012), r=.0)  # the rear leaf: z below zero
        gw, gh, gy = glass
        hole = K.rect(-w / 4 - .004, d.FLOOR + gy, gw, gh, .05)
        patch = self.straight
        parts = K.shell(patch, [Out(leaf), hole], [(None, colour)], [.036, .010])
        parts += K.shell(patch, [Out(Grow(leaf, -.003)), Grow(hole, .010)], [(None, "trim_light")], [0, .020], offset=-.040, flip=True, error=.002)
        parts += [("glass_side", pane(patch, Grow(hole, -.003), -.006))]
        x = self.wide(d.FLOOR + 1.0)
        if K.LOD == 0:
            parts += [("rubber", K.seal(patch, Grow(hole, -.003), .0205))]
            ys = np.linspace(d.FLOOR + .02, d.FLOOR + h - .02, 9)
            parts += [("rubber", loft([[(self.wide(y) + a, y, b) for a, b in ((-.004, -.016), (-.004, -.0005), (-.038, -.0005), (-.038, -.016))] for y in ys], sharp=40))]
            parts += [("handle", brick((.012, .16, .05), .004, (x - .046, d.FLOOR + 1.02, -.09)))]
        parts = K.gather(parts)
        for k, z in enumerate(d.DOORS):
            for side, sx in (("l", 1), ("r", -1)):
                at = (sx * x, d.FLOOR, z)
                way = self.m.node(f"door_{side}{k + 1}", at, parent)
                for letter, sz in (("a", 1), ("b", -1)):  # a: the leaf ahead
                    n = self.m.node(way + letter, at, way)
                    put(self.m, n, parts, by=(0, 0, z), mirror=sx < 0, back=sz > 0)
                    go = np.array([sx * d.OUT, 0, sz * (w / 2 + .012)])
                    self.part(n, "slide", go, open_m=round(float(np.linalg.norm(go)), 4), seconds=2.2, door=way)
                self.point(f"enter_{way}", (sx * (x + .38), d.PLATFORM, z), -90 * sx)

    def bogies(self, z_list, base=2.1, radius=.42, names=("f", "r"), parents=None, spring=.86):
        self.m.tag = "rail.bogie"
        frame, wheels = K.gather(R.bogie(base, radius, spring_y=spring, low=radius < .35)), K.gather(R.wheelset(radius, discs=radius > .35))
        if K.LOD == 0:
            frame, wheels = K.thinner(frame, .0030, .002), K.thinner(wheels, .0022, .003)
        for i, (z, name) in enumerate(zip(z_list, names)):
            at = np.array([0, radius, z])
            b = self.m.node(f"bogie_{name}", at, parents[i] if parents else "vehicle")
            put(self.m, b, frame, by=at, back=z < 0)
            self.part(b, "steer", (0, 1, 0), ratio=(1.0 if z > 0 else -1.0) * (1.0 if radius > .35 else .2))  # in a bend the two bogies turn against each other
            for k, s in ((1, 1), (2, -1)):
                hub = at + [0, 0, s * base / 2]
                n = self.m.node(f"wheel_{name}{k}", hub, b)
                put(self.m, n, wheels, by=hub)
                self.part(n, "wheel", (1, 0, 0), steers=False)


def extrude(line, z0, z1, down=False, sharp=30):
    """A strip from a line (x, y), going along Z."""
    q = np.array(line, float)
    d = unit(np.diff(q, axis=0))
    nn = np.stack([-d[:, 1], d[:, 0]], 1)
    if down and nn[:, 1].sum() > 0:
        nn = -nn
    p, n, t = [], [], []
    for k in range(len(q) - 1):
        for c, at in ((k, k - 1), (k + 1, k + 1)):
            m = nn[k]
            if 0 <= at < len(nn) and nn[at] @ nn[k] > np.cos(np.radians(sharp)):
                m = unit((nn[at] + nn[k])[None])[0]
            for z in (z0, z1):
                p.append((q[c, 0], q[c, 1], z)), n.append((m[0], m[1], 0))
        i = 4 * k
        t += [(i, i + 1, i + 3), (i, i + 3, i + 2)]
    p, n, t = np.array(p, float), np.array(n, float), np.array(t)
    f = (np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) * n[t[:, 0]]).sum(1)
    return p, n, np.where((f < 0)[:, None], t[:, ::-1], t)


def whole(ring):
    """The full outline (x, y) from the half one."""
    c = np.asarray(ring)[:, :2]
    c = c if c[0, 1] < c[-1, 1] else c[::-1]
    other = (c * [-1, 1])[::-1]
    return np.concatenate([c, other[1:] if abs(c[-1, 0]) < 1e-6 else other])


def slim_ring(q, slack):
    """Drops corners that lie on the way between their neighbours."""
    keep = [0]
    for i in range(1, len(q) - 1):
        a, b = q[keep[-1]], q[i + 1]
        d, w = b - a, q[keep[-1] + 1:i + 1] - a
        if (np.abs(w[:, 0] * d[1] - w[:, 1] * d[0]) / max(np.linalg.norm(d), 1e-9)).max() > slack:
            keep.append(i)
    return q[keep + [len(q) - 1]]
