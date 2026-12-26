"""The outside of a car with four doors, cut from its one surface."""
import numpy as np
from scipy.spatial import cKDTree
from model import Model
from panel import Relief, carve, contour, join, panel, shape, strip, sweep, tube
from skin import All, Any, BeltView, Grow, Half, Line, Out, Skin, front_view, plan_view, side_view, tessellate, unit

GAP = 0.0040


def belt_view(base, height=0.65):
    s = Skin(base.b, base.m, base.t)
    runs = contour(s, Half((0, 1, 0), height), most=0.03, slack=0.0001)
    c = max((r[0] for r in runs), key=len)
    c = c[::-1] if c[0, 2] < c[-1, 2] else c
    c[0, 0] = c[-1, 0] = 0
    return BeltView(c[:, [0, 2]])


# The arch flare leaves the body and reaches its lip in one smooth curve: any corner in it would break the reflections.
FLARE_ROWS = (0.0, .004, .014, .025, .036, .047, .058, .068, .080)


def flare_height(d, high=.011):
    s = np.clip((d - .004) / .064, 0, 1)
    return high * (1 - s * s * (3 - 2 * s))


def flare_slope(d, high=.011):
    s = np.clip((d - .004) / .064, 0, 1)
    return -high * 6 * s * (1 - s) / .064


CUP_ROWS = (-.014, -.0112, -.0075, -.0045, -.0010, .002)


def cup_height(d, deep=.015):
    """The hollow behind a door handle."""
    s = np.clip((d + .014) / .016, 0, 1)
    return -deep * (1 - s * s * (3 - 2 * s))


def cup_slope(d, deep=.015):
    s = np.clip((d + .014) / .016, 0, 1)
    return deep * 6 * s * (1 - s) / .016


class Body:
    def __init__(self, design, angle=9.0):
        import panel as P
        if P.COARSE:
            angle = 17.0
        self.design = design
        P.WHOLE = getattr(design, "WHOLE", 0)
        import forms
        forms.UPRIGHT = getattr(design, "UPRIGHT", True)
        self.base = tessellate(design.cage(), angle=angle, longest=0.40 if P.COARSE else 0.095)
        self.fine = tessellate(design.cage(), angle=2.0, longest=0.03, levels=5)
        self.belt = belt_view(self.base)
        self.L = design.lines(self.belt)
        self.model = Model()
        self.front, self.back = Half((0, 0, -1), 0.0), Half((0, 0, 1), 0.0)
        self.flat = {}
        for z in design.HUBS:
            self.ring(z, design.HUB_Y, design.ARCH, (.062, .030, .002, -.012) if P.COARSE else FLARE_ROWS[::-1] + (-.012,))
        self.reliefs = self.make_reliefs()

    def ring(self, z, y, radius, rows):
        """Lays the triangles around a wheel arch in rings, so its flare reflects cleanly."""
        from skin import outline
        circle = Line([(z + (radius + rows[0]) * np.cos(a), y + (radius + rows[0]) * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 97)[:-1]], side_view)
        s = Skin(self.base.b, self.base.m, self.base.t)
        runs = contour(s, Out(circle), most=.05, sag=.004 if len(rows) < 5 else .0006, slack=0, least=.03 if len(rows) < 5 else .006)
        run = max(runs, key=lambda r: len(r[0]))
        cut = getattr(contour, "last")
        b, m = [run[0]], [run[1]]
        ang = np.arctan2(run[0][:, 1] - y, run[0][:, 2] - z)
        for q in rows[1:]:
            pn = [self.at(z + (radius + q) * np.cos(a), y + (radius + q) * np.sin(a)) for a in ang]
            b.append(np.array([p for p, _ in pn])), m.append(np.array([n for _, n in pn]))
        n = len(ang)
        i = np.arange(n * len(rows)).reshape(len(rows), n)
        q = np.stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], 1)
        t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        bb, mm = np.concatenate(b), np.concatenate(m)
        f = np.cross(bb[t[:, 1]] - bb[t[:, 0]], bb[t[:, 2]] - bb[t[:, 0]])
        if (f * mm[t[:, 0]]).sum() < 0:
            t = t[:, ::-1]
        both_b, both_t = np.concatenate([cut.b, bb]), np.concatenate([cut.t, t + len(cut.b)])
        both_m = np.concatenate([cut.m, mm])
        _, first, back = np.unique(np.round(both_b, 6), axis=0, return_index=True, return_inverse=True)
        tt = back.reshape(-1)[both_t]
        tt = tt[(tt[:, 0] != tt[:, 1]) & (tt[:, 1] != tt[:, 2]) & (tt[:, 0] != tt[:, 2])]
        self.base = Skin(both_b[first], both_m[first], tt)

    def inside(self, name, by=GAP / 2):
        return Grow(self.L[name], -by)

    def outside(self, name, by=GAP / 2):
        return Grow(Out(self.L[name]), -by)

    def make_reliefs(self):
        L = self.L
        import panel as P
        flare = [(d, flare_height(d)) for d in ((0.0, .014, .036, .058, .068, .080) if P.COARSE else FLARE_ROWS)]
        high = getattr(self.design, "FLARE", .011)
        if high != .011:
            flare = [(d, h * high / .011) for d, h in flare]
        out = [Relief(L[k], flare, curve=(lambda d: flare_height(d, high), lambda d: flare_slope(d, high))) for k in ("arch_f", "arch_r")]
        rear = lambda b: (b[:, 2] < 0).astype(float)
        out.append(Relief(L["plate_nook"], [(-.030, -.020), (-.004, -.020), (.012, -.001), (.016, 0)], rear))
        for z, y in self.design.HANDLES:
            from skin import outline
            # the wall is narrower than the corners are round, so it never folds into a crease
            cup = Line(outline([(z - .075, y - .030, .025), (z + .055, y - .030, .025), (z + .055, y + .022, .025), (z - .075, y + .022, .025)]), side_view)
            out.append(Relief(cup, [(d, cup_height(d)) for d in ((-.014, -.006, .002) if P.COARSE else CUP_ROWS)], curve=(cup_height, cup_slope)))
        return out

    def near(self, field, margin=0.03):
        """Reliefs that touch this panel."""
        d = field(self.base.b, self.base.m)[0]
        keep = d[self.base.t].min(1) < margin
        s = self.base.pick(keep)
        out = []
        if not len(s.t):
            return out
        for r in self.reliefs:
            v = r.field(s.b, s.m)[0]
            if r.only is not None:
                v = np.where(r.only(s.b) > 0, v, 9)
            if v[s.t].min() < r.d[-1] + 0.08:
                out.append(r)
        return out

    def panel(self, field, **k):
        return panel(self.base, field, self.near(field), **{"bend": 0.060, "error": 0.0003 * getattr(self.design, "FINE", 1.0), "back": 0, **k})

    # ------------------------------------------------------------ places on the surface
    def at(self, u, v, view=side_view, toward=(1, 0, 0)):
        """The surface point under a flat place, and its normal."""
        key = (id(view), tuple(toward))
        if key not in self.flat:
            q = view(self.fine.b)[0]
            t = self.fine.t[(self.fine.m[self.fine.t].mean(1) @ np.array(toward, float)) > 0.02]
            self.flat[key] = q, t, cKDTree(q[t].mean(1))
        q, t, tree = self.flat[key]
        t = t[tree.query((u, v), 160)[1]]
        a, b, c = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]
        det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        det = np.where(np.abs(det) < 1e-14, 1e-14, det)
        w1 = ((u - a[:, 0]) * (c[:, 1] - a[:, 1]) - (v - a[:, 1]) * (c[:, 0] - a[:, 0])) / det
        w2 = ((b[:, 0] - a[:, 0]) * (v - a[:, 1]) - (b[:, 1] - a[:, 1]) * (u - a[:, 0])) / det
        low = np.minimum(np.minimum(w1, w2), 1 - w1 - w2)
        hit = np.where(low > -4e-3)[0]
        if not len(hit):
            hit = np.array([low.argmax()])
        w = np.stack([1 - w1[hit] - w2[hit], w1[hit], w2[hit]], 1)
        if low[hit].max() < -4e-3:  # off the surface: its nearest edge
            w = np.clip(w, 0, 1)
            w /= w.sum(1, keepdims=True)
        p, n = (self.fine.b[t[hit]] * w[..., None]).sum(1), unit((self.fine.m[t[hit]] * w[..., None]).sum(1))
        k = (p @ np.array(toward, float)).argmax()
        return p[k], n[k]

    def run(self, points, view=side_view, toward=(1, 0, 0), step=0.03, closed=False, smooth_way=True):
        """A way drawn on the surface, ready for `sweep`."""
        from forms import curve
        line = curve(points, step, closed) if smooth_way else np.asarray(points, float)
        pn = [self.at(x, y, view, toward) for x, y in line]
        p, m = np.array([a for a, _ in pn]), np.array([b for _, b in pn])
        d = np.gradient(p, axis=0)
        if closed:
            d[0] = d[-1] = p[1] - p[-2]
        return [(p, m, unit(np.cross(unit(d), m)), closed)]

    # ------------------------------------------------------------ the build
    def build(self):
        import importlib
        importlib.import_module(getattr(self.design, "DRESS", "outside_parts")).dress(self)  # a design may bring its own way of dressing
        return self.model
