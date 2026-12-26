"""What shows when a door, the hood or the tailgate opens: edges, jambs, seals, hinges, latches and inner skins."""
import numpy as np
from forms import brick, move, rod, spin
from panel import contour, join, panel, sweep, tube
from skin import All, Grow, Half, Out, unit

G = 0.002  # half a gap


def flip(part):
    p, n, t = part
    return p, -n, t[:, ::-1]


def lining(base, field, depth, reliefs=(), hem=0.02, r=0.003, **k):
    """A skin that looks into the cabin, `depth` metres under the body's surface. Reliefs above zero come out towards the cabin."""
    from panel import Relief, carve, rim, shape, strip
    from thin import thin_sheet
    import panel as P
    if P.COARSE:
        r, hem = 0.0, 0.0
        k = dict(k, sag=.004, error=.0040, most=.2, bend=.005)
    s = carve(base, field, reliefs, k.get("sag", 0.0008), k.get("most", 0.10), (-r,), least=0.03 if P.COARSE else 0.008)
    if not len(s.t):
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
    p, n = shape(s.b, -s.m, [Turned(q) for q in reliefs])
    p = p - s.m * depth
    t = thin_sheet(p, n, s.t[:, ::-1], k.get("error", 0.0007), bend=k.get("bend", 0.005))
    out = [(p, n, t)]
    d, g, _ = field(s.b, s.m)
    e = rim(t)
    e = e[(np.abs(d + r) < 4e-4)[e].all(1)]
    if len(e) and hem:
        used, inv = np.unique(e, return_inverse=True)
        inv = inv.reshape(-1, 2)
        q, nn, gg = p[used], n[used], unit(g[used])
        rows = [(q, nn), (q + gg * r * 0.7 - nn * r * 0.3, unit(nn + gg)), (q + gg * r - nn * r, gg), (q + gg * r - nn * hem, gg)]
        out.append(strip(rows, inv))
    return join(out)


class Turned:
    """A relief seen from the cabin: the height adds along the inward normal."""

    def __init__(self, relief):
        self.r, self.d, self.field = relief, relief.d, relief.field

    def height(self, b, m):
        return self.r.height(b, -m)


def door_edge(base, contour_field, upper):
    """The painted shell of the door behind its skin. upper(p): 1 where the thin window frame is."""
    runs = contour(base, Grow(contour_field, -G), most=0.09, sag=0.0006)
    shell = sweep(runs, [(0.0, -0.0140), (-0.004, -0.0165), (-0.004, -0.029), (-0.008, -0.033), (-0.031, -0.033), (-0.034, -0.036), (-0.034, -0.052)])
    seal = tube(runs, 0.0055, -0.021, -0.0375, 5)
    return shell, seal


def jamb(base, contour_field):
    """The body's side of the same opening."""
    runs = contour(base, Grow(contour_field, G), most=0.09, sag=0.0006)
    shell = sweep(runs, [(0.0, -0.0140), (0.0, -0.045), (-0.004, -0.049), (-0.022, -0.049), (-0.025, -0.052), (-0.025, -0.080)], flip=True)
    seal = tube(runs, 0.0065, -0.0245, -0.0475, 5)
    return shell, seal


def hinge(at, out, side):
    """Two leaves and a pin; `at` on the hinge line, `out` the body's outward direction."""
    parts = [rod(np.array(at) + [0, -0.026, 0], np.array(at) + [0, 0.026, 0], 0.0062, 8)]
    parts.append(brick((0.008, 0.046, 0.050), 0.002, np.array(at) + [-0.004, 0, 0.026]))
    parts.append(brick((0.008, 0.046, 0.044), 0.002, np.array(at) + [-0.004, 0, -0.024]))
    for dz in (0.036, -0.034):
        parts.append(rod(np.array(at) + [-0.001, 0, dz], np.array(at) + [0.005, 0, dz], 0.0065, 6))
    return join(parts)


def striker(at):
    """The loop on the body that the latch bites."""
    a = np.array(at, float)
    return join([brick((0.046, 0.058, 0.004), 0.0015, a), rod(a + [-0.012, 0.012, 0.002], a + [-0.012, 0.012, 0.022], 0.0042, 6), rod(a + [-0.012, -0.012, 0.002], a + [-0.012, -0.012, 0.022], 0.0042, 6), rod(a + [-0.012, -0.016, 0.022], a + [-0.012, 0.016, 0.022], 0.0042, 6)])


def latch(at):
    """The lock in the door's edge, looking back (-Z)."""
    a = np.array(at, float)
    return brick((0.040, 0.070, 0.006), 0.002, a), brick((0.012, 0.030, 0.007), 0.002, a + [0.004, 0, -0.0005])
