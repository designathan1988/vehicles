"""The body of a small aircraft: panes, doors, hatches, openings and colours, all cut from one hull."""
from crew import *


class Fold:
    """A field drawn on the left side that holds on both."""

    def __init__(self, field):
        self.f = field

    def __call__(self, p, n):
        s = np.where(p[:, :1] < 0, [-1.0, 1, 1], [1.0, 1, 1])
        d, g, b = self.f(p * s, n * s)
        return d, g * s, b


def slice_(a, z):
    """Both sides: below zero nearer to straight ahead than the angle a, seen from the upright axis at z."""
    return Fold(Half((np.cos(a), 0, -np.sin(a)), -np.sin(a) * z))


class Shell:
    def __init__(self, m, hull, skin):
        self.m, self.hull, self.raw, self.c = m, hull, skin, Cutter(skin)
        self.panes, self.doors, self.colours, self.holes = [], [], [], []
        self.fine = dict(sag=.004, most=.25, least=.05, least_cross=.03) if m.lod else dict(sag=.0007, most=.12, least=.009, least_cross=.005)
        self.gap = .006 if m.lod else .0028

    def pane(self, name, field, material="glass_side", door=None, rim=.020):
        """door: the left door that carries it; its twin carries the other side."""
        self.c.cut(name, field, **self.fine)
        if rim:
            self.c.cut(name + "_rim", Grow(field, rim), **self.fine)
        self.panes.append((name, material, door, rim))

    def door(self, node, line, side, at, axis, deg=70, seconds=1.0, deep=.045, inside="cockpit", half=True):
        f = All(line, (LEFT if side > 0 else RIGHT), r=0) if half else line
        self.c.cut(node + "_in", Grow(f, -self.gap), **self.fine), self.c.cut(node, Grow(f, self.gap), **self.fine)
        self.m.node(node, at)
        self.m.part(node, "hinge", axis, open_deg=deg, seconds=seconds)
        self.doors.append((node, f, side, deep, inside))

    def colour(self, name, field, tint, material="livery"):
        self.c.cut(name, field, **{**self.fine, "sag": .006 if self.m.lod else .001, "most": .4})
        self.colours.append((name, material, tint))

    def hole(self, name, field, deep, material="dark", lean=0.0):
        self.c.cut(name, field, **self.fine)
        self.holes.append((name, field, deep, material, lean))

    def build(self, error=.0006, bend=.02, base="paint", tint=None):
        m, c, s = self.m, self.c, self.c.s
        count, self.mid = len(s.t), s.b[s.t].mean(1)
        colour, node, gone = np.zeros(count, int), np.zeros(count, int), np.zeros(count, bool)
        for k, (name, *_) in reversed(list(enumerate(self.colours, 1))):
            colour[c.under(name)] = k
        glass = {}
        for name, _, _, rim in self.panes:
            glass[name] = c.under(name)
            if rim:
                colour[c.under(name + "_rim")] = 60
        self.glass = np.any(list(glass.values()), 0) if glass else gone.copy()
        for name, *_ in self.holes:
            gone |= c.under(name)
        nodes, self.of = ["vehicle"], {}
        for name, _, _, deep, inside in self.doors:
            nodes.append(name)
            within = c.under(name + "_in")
            node[within] = len(nodes) - 1
            gone |= c.under(name) & ~within
            self.of[name] = within
        self.node, self.gone = node, gone
        looks = lambda k: ("gloss_black", None) if k == 60 else (base, tint) if not k else self.colours[k - 1][1:]
        for z, q in slim(s, ~gone & ~self.glass, node * 64 + colour, error, bend).items():
            mat, own = looks(z % 64)
            m.add(nodes[z // 64], mat, *outer(q), tint=own, keep=True)
        for name, mat, door, _ in self.panes:
            for z, q in slim(s, glass[name], node, error, bend).items():
                m.add(nodes[z], mat, *outer(q, -.0015), keep=True)
        self.edges()

    def runs(self, field):
        return runs_of(self.raw, field, sag=.004 if self.m.lod else .0008, most=.25, least=.05 if self.m.lod else .010, slack=.010 if self.m.lod else .0006)

    def edges(self):
        m, c, s = self.m, self.c, self.c.s
        for name, field, side, deep, inside in self.doors:
            pick = self.of[name] & ~self.glass
            low = slim(s, pick, np.zeros(len(s.t), int), .012 if m.lod else .0015, .01).get(0)
            m.add(name, inside, *inner(low, deep), keep=True)
            lip = 0.0 if m.lod else -.012
            own = self.runs(Grow(field, -self.gap))
            m.add(name, "cockpit", *wall_of(own, [(0, lip), (0, -deep)], into=False))
            if m.lod:
                continue
            m.add(name, "dark", *wall_of(own, [(0, 0), (0, lip)], into=False))
            runs = self.runs(Grow(field, self.gap))
            m.add("vehicle", "dark", *wall_of(runs, [(0, 0), (0, lip)]))
            m.add("vehicle", "cockpit", *wall_of(runs, [(0, lip), (0, -.050), (-.020, -.052), (-.020, -.075)]))
            m.add("vehicle", "boot", *sweep([(p, n, g, k) for p, n, g, k in runs], [(-.010 + .0065 * np.cos(a), -.046 + .0065 * np.sin(a)) for a in np.linspace(0, -2 * np.pi, 7)], "smooth"))
        for name, mat, door, rim in self.panes:
            for r in self.runs(c.f[name][0]):
                nd = "vehicle"
                if door:
                    nd = door if r[0][:, 0].mean() > 0 or door not in m.nodes else twin_door(door)
                m.add(nd, "dark", *wall_of([r], [(0, 0), (-.005, -.012), (-.005, -.045)]))
        for name, field, deep, mat, lean in self.holes:
            m.add("vehicle", mat, *wall_of(self.runs(field), [(0, 0), (lean, -deep * .4), (lean, -deep)]))

    def lining(self, where, depth=.035, material="cockpit", error=.0015):
        """The cabin's inner skin on the triangles for which where(mid) holds."""
        pick = where(self.mid) & ~self.glass & ~self.gone & (self.node == 0)
        q = slim(self.c.s, pick, np.zeros(len(pick), int), .02 if self.m.lod else error, .008)
        if 0 in q:
            self.m.add("vehicle", material, *inner(q[0], depth), keep=True)


def twin_door(name):
    return name.replace("_l", "_r")


def flat_line(points, view=side_view, step=.03):
    return Line(outline(points, step=step), view)


def fold(d0, d1, e0, e1):
    """The one turn that takes a leg from d0 to d1 and brings the axle e0 as near to e1 as it can: axis and degrees."""
    def frame(d, e):
        d = unit(np.array(d, float))
        e = unit(np.array(e, float) - (np.array(e, float) @ d) * d)
        return np.stack([d, e, np.cross(d, e)], 1)
    r = frame(d1, e1) @ frame(d0, e0).T
    a = np.degrees(np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1)))
    return unit(np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]])), float(round(a, 2))


def floor_plate(m, hull, zs, y, inset=.045, mat="carpet", xs=None):
    w = hull.side(np.array(zs, float), np.full(len(zs), y))[0][:, 0] - inset
    p, n, t = ruled([[(-b, y, z), (b, y, z)] for z, b in zip(zs, w)], closed=False, caps=False)
    m.add("vehicle", mat, *((p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1])))


def wall_across(m, hull, z, y0, y1, face, inset=.04, mat="cockpit", thick=.02):
    ys = np.linspace(y0, y1, 5 if m.lod else 14)
    w = np.maximum(hull.side(np.full(len(ys), float(z)), ys)[0][:, 0] - inset, .01)
    q = np.concatenate([np.column_stack([w, ys]), np.column_stack([-w, ys])[::-1]])
    m.add("vehicle", mat, *move(slab(q, thick), (0, 0, z - thick / 2)))
