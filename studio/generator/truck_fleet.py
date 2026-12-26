"""medium.glb, far.glb and distant.glb of the cab-over trucks: one mesh, one material, colours and marks at the corners. python truck_fleet.py NAME"""
import importlib, sys, time
import numpy as np
import paths
from fleet import BLACK, DARK, RIM, TYRE, Fleet, slim
from forms import brick, loft
from model import facing
from skin import All, Half, Line, Out, Skin, outline, side_view, unit
from truck import make

LEAF = -1.5708
WHITE, ALU, INSIDE, STRIPE, RED, WOOD = (.70, .71, .70), (.42, .43, .44), (.46, .45, .42), (.010, .060, .200), (.42, .008, .010), (.17, .105, .055)
DOOR = None  # where the kerb door hangs (x, z), told by main


def face(fl, corners, out, part, limb=0, about=(0, 0), colour=None):
    """A flat piece that looks towards `out`."""
    c = np.array(corners, float)
    n = np.cross(c[1] - c[0], c[2] - c[0])
    n = unit(n) if np.linalg.norm(n) > 1e-12 else unit(np.cross(c[2] - c[0], c[3] - c[0]))
    if n @ np.asarray(out, float) < 0:
        c, n = c[::-1], -n
    fl.add(c, np.tile(n, (len(c), 1)), [[0, i, i + 1] for i in range(1, len(c) - 1)], part, limb, about, colour)


def both(fl, corners, out, part, limb=0, about=(0, 0), colour=None):
    for s in (1, -1):
        face(fl, np.array(corners, float) * [s, 1, 1], np.array(out, float) * [s, 1, 1], part, limb, about, colour)


def block(fl, low, high, part, colour=None, skip="", limb=0, about=(0, 0), twin=False):
    """A box from corner to corner; skip names faces that nobody sees: x X y Y z Z (small: the lower side)."""
    a, b = np.array(low, float), np.array(high, float)
    for s in (1, -1) if twin else (1,):
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for end, name in ((a, "xyz"[ax]), (b, "XYZ"[ax])):
                if name in skip:
                    continue
                q = np.zeros((4, 3))
                q[:, ax] = end[ax]
                q[:, u], q[:, v] = [a[u], b[u], b[u], a[u]], [a[v], a[v], b[v], b[v]]
                out = np.zeros(3)
                out[ax] = 1 if end is b else -1
                face(fl, q * [s, 1, 1], out * [s, 1, 1], part, limb, about, colour)


def lens(fl, x, y, w, h, z, look, part):
    """A lamp on the front or the rear, on both sides; turn lamps blink around their own middle."""
    for s in (1, -1):
        q = [(s * (x - w / 2), y - h / 2, z), (s * (x + w / 2), y - h / 2, z), (s * (x + w / 2), y + h / 2, z), (s * (x - w / 2), y + h / 2, z)]
        face(fl, q, (0, 0, look), part if part != 8 or s > 0 else 9, 4 if part == 8 else 0, (s * x, y) if part == 8 else (0, 0))


# ---------------------------------------------------------------- cab
def zones(b, level):
    L = b.L
    c, belt = L["corner"], b.belt
    fine = level == "medium"
    if fine:
        amber = All(L["lamp"], Line(outline([(.70, .60), (c + .02, .60), (c + .02, .772), (.70, .772)]), belt), r=0)
        parts = [(amber, 8), (L["lamp"], 2), (L["screen"], 4), (L["pane"], 4), (L["pane_q"], 4), (L["dlo"], 7), (L["grille"], 7), (L["cowl"], 7), (All(L["lip"], Half((0, 0, -1), -3.5), r=0), 0), (L["skirt"], 0), (L["intake"], 7)]
        limbs = [(L["door"], 2)]
    else:
        parts, limbs = [(L["lamp"], 2), (L["screen"], 4), (L["dlo"], 4), (L["grille"], 7), (L["skirt"], 0)], []
    s = Skin(b.base.b, b.base.m, b.base.t)
    under = Out(Line(outline([(2.0, .900), (2.62, .900), (3.38, .600), (3.38, .370), (5, .370), (5, 3), (2.0, 3)]), side_view))
    cuts = [L["arch_f"], under]
    for f in cuts + [f for f, _ in parts] + [f for f, _ in limbs]:
        s.refine(f, .008 if fine else .03, .6, .08 if fine else .25, reach=.6, rounds=4)
        s.guard(f, 0.0, .03 if fine else .12, 4)
        s.cut(f)
    keep = np.ones(len(s.t), bool)
    for f in cuts:
        keep &= ~s.below(f)
    part, limb = np.full(len(s.t), -1), np.zeros(len(s.t), int)
    for f, tag in parts:
        part[(part < 0) & s.below(f)] = tag
    part[part < 0] = 1
    for f, k in limbs:
        limb[s.below(f)] = k
    return s, keep, part, limb


def cab(fl, b, level, target):
    s, keep, part, limb = zones(b, level)
    p_, n_, t_, z_, k_ = slim(s, keep, part, limb, target // 2, .04, .06 if level == "medium" else .30)
    for z in np.unique(z_):
        for k in np.unique(k_[z_ == z]):
            used, inv = np.unique(t_[(z_ == z) & (k_ == k)], return_inverse=True)
            p, n, t = p_[used], n_[used], inv.reshape(-1, 3)
            for side in (1, -1):
                q, m, tt = p * [side, 1, 1], n * [side, 1, 1], t if side > 0 else t[:, ::-1]
                if z == 8:
                    mid = (q.min(0) + q.max(0)) / 2
                    fl.add(q, m, tt, 8 if side > 0 else 9, 4, mid[:2])
                else:
                    fl.add(q, m, tt, int(z), 2 if k == 2 and side < 0 else 0, DOOR if k == 2 and side < 0 else (0, 0))


def wheels(fl, d, sides, spokes):
    radius, width, rim_r = d.TYRE
    base = d.WHEELS["wheel_fl"][2] - d.WHEELS["wheel_rl"][2]
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = lambda r, x: np.column_stack([np.full(sides, x), r * np.cos(a), r * np.sin(a)])
    i, j = np.arange(sides), (np.arange(sides) + 1) % sides
    for node, hub in d.WHEELS.items():
        s, rear = np.sign(hub[0]), node[6] == "r"
        h = (width + d.TWIN) / 2 if rear else width / 2
        dish, proud = (.05, .14) if rear else (h * .60, .13)
        rows = [(ring(rim_r * 1.02, h * .97), 1), (ring(radius * .985, h * .96), .3), (ring(radius, h * .8), 0), (ring(radius, -h), 0)]
        if not spokes:
            rows.pop(1)
        p, n, t, c, at = [], [], [], [], 0
        def put(pp, nn, tt, cc):
            nonlocal at
            p.append(pp), n.append(np.asarray(nn, float)), t.append(np.asarray(tt) + at), c.append(np.tile(cc, (len(pp), 1)))
            at += len(pp)
        for (r0, x0), (r1, x1) in zip(rows[:-1], rows[1:]):
            q = np.concatenate([r0, r1])
            lean = lambda r, x: unit(unit(r * [0, 1, 1]) * (1 - x * .8) + np.array([x, 0, 0]))
            put(q, np.concatenate([lean(r0, x0), lean(r1, x1)]), np.concatenate([np.stack([i, i + sides, j], 1), np.stack([j, i + sides, j + sides], 1)]), TYRE)
        edge, deep = rows[0][0], ring(rim_r * .92, dish)
        if spokes:
            put(np.concatenate([deep, edge]), np.tile(unit(-edge * [0, 1, 1] + [.12, 0, 0]), (2, 1)), np.concatenate([np.stack([i, i + sides, j], 1), np.stack([j, i + sides, j + sides], 1)]), np.array(RIM) * .8)
            put(np.concatenate([[[dish, 0, 0]], deep]), np.tile([1.0, 0, 0], (sides + 1, 1)), np.stack([np.zeros(sides, int), i + 1, j + 1], 1), RIM)
            hole, big = ring(.150, dish + .004), ring(.192, dish + .004)
            for k in range(0, sides, 2):
                put(np.array([hole[k], big[k], big[j[k]], hole[j[k]]]), np.tile([1.0, 0, 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], BLACK)
            q = np.linspace(0, 2 * np.pi, 7)[:-1]
            hubcap = np.column_stack([np.full(6, dish + proud), .055 * np.cos(q), .055 * np.sin(q)])
            foot = hubcap * [0, 1.5, 1.5] + [dish, 0, 0]
            w = np.arange(6)
            put(np.concatenate([hubcap, foot]), np.tile(unit(hubcap * [0, 1, 1] + [.03, 0, 0]), (2, 1)), np.concatenate([np.stack([w, w + 6, (w + 1) % 6], 1), np.stack([(w + 1) % 6, w + 6, (w + 1) % 6 + 6], 1)]), (.10, .10, .105))
            put(hubcap, np.tile([1.0, 0, 0], (6, 1)), [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]], (.10, .10, .105))
        else:
            put(np.concatenate([[[h * .7, 0, 0]], edge]), np.tile([1.0, 0, 0], (sides + 1, 1)), np.stack([np.zeros(sides, int), i + 1, j + 1], 1), (.24, .245, .25))
        pp, nn, tt, cc = np.concatenate(p), np.concatenate(n), np.concatenate(t), np.concatenate(c)
        f = facing(pp, tt)
        tt = np.where(((f * nn[tt[:, 0]]).sum(1) < 0)[:, None], tt[:, ::-1], tt)
        fl.add(pp * [s, 1, 1] + hub, nn * [s, 1, 1], tt if s > 0 else tt[:, ::-1], 0 if rear else hub[0], 1 if rear else -base, (hub[1], hub[2]), cc)


def cabin(fl, d):
    """What the kerb door uncovers, and the door's own inner face."""
    z0, z1, x = 2.90, 3.94, -.78
    face(fl, [(x, 1.0, z0), (x, 1.0, z1), (x, 1.60, z1), (x, 1.60, z0)], (-1, 0, 0), 10)
    face(fl, [(-1.03, 1.0, z0), (-1.03, 1.0, z1), (x, 1.0, z1), (x, 1.0, z0)], (0, 1, 0), 10)
    face(fl, [(-1.0, .98, z0), (-1.0, 1.66, z0), (-1.0, 1.60, z1 - .02), (-1.0, .98, z1 - .02)], (1, 0, 0), 10, 2, DOOR)
    for s in (1, -1):  # seat backs behind the glass
        block(fl, (s * .52 - .24, 1.60, 2.86), (s * .52 + .24, 2.20, 2.98), 11, (.050, .050, .055), "yz")


def mirrors(fl):
    for s in (1, -1):
        p, n, t = brick((.115, .50, .09), .02)
        limb = dict(limb=2, about=DOOR) if s < 0 else {}
        fl.add(p + [s * 1.078, 1.88, 3.985], n, t, 0, colour=BLACK, **limb)  # drawn in a little: the game measures this level with its mirrors


def deflector(fl, b, steps):
    rows = []
    for s in np.linspace(0, 1, steps):
        z = 3.40 - 1.12 * s
        roof = 2.50
        high, w = roof - .020 + .52 * s ** .82 * (1 - .06 * s), .74 + .10 * s
        half = [(w * .60, high, z), (w * .985, high - .045 * min(1, .3 + s), z), (w + .012, roof - .055, z)]
        rows.append([(-x, y, zz) for x, y, zz in half[::-1]] + half)
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=50)
    n, t = (n, t) if n[:, 1].mean() > 0 else (-n, t[:, ::-1])
    fl.add(p, n, t, 1)
    r = np.array(rows[-1])
    face(fl, r, (0, 0, -1), 0)


# ---------------------------------------------------------------- bodies
def under(fl, d, level):
    """Frame, tank, guards, bumper bar and the lamps behind."""
    zb = getattr(d, "TAIL", -4.150)
    from truck_bodies import GUARD
    g0, g1 = GUARD.get(d.KIND, (2.00, -.98))
    block(fl, (-.43, .62, -4.05), (.43, .88, 2.6), 0, DARK, "YZz" if level != "medium" else "YZ")
    if level == "medium" and d.KIND != "fire":
        block(fl, (.51, .376, .35), (1.01, .805, 1.62), 0, ALU, "xY")
        block(fl, (-1.0, .400, .20), (-.53, .840, 1.97), 0, (.05, .05, .052), "XY")
        for y in (.470, .700):
            block(fl, (1.052, y - .045, g1), (1.078, y + .045, g0), 0, ALU, "xyz", twin=True)
    if level == "medium":
        block(fl, (-1.04, .41, zb - .03), (1.04, .53, zb + .03), 0, (.10, .10, .105), "")
        for k in range(7):
            both(fl, [(.149 * k, .43, zb - .032), (.149 * (k + 1), .43, zb - .032), (.149 * (k + 1), .51, zb - .032), (.149 * k, .51, zb - .032)], (0, 0, -1), 0, colour=RED if k % 2 == 0 else (.80, .80, .78))
        block(fl, (.65, .626, zb - .055), (1.05, .754, zb + .02), 7, BLACK, "Z", twin=True)
        for x, w, h, tag, dz in ((.990, .088, .092, 8, .064), (.708, .084, .092, 12, .064), (.849, .158, .100, 3, .064)):
            lens(fl, x, .690, w, h, zb - dz, -1, tag)
        face(fl, [(-.2, .625, zb - .012), (.2, .625, zb - .012), (.2, .755, zb - .012), (-.2, .755, zb - .012)], (0, 0, -1), 13)
        face(fl, [(-.2, .480, 4.262), (.2, .480, 4.262), (.2, .610, 4.262), (-.2, .610, 4.262)], (0, 0, 1), 13)
    else:
        block(fl, (-1.04, .41, zb - .03), (1.04, .53, zb + .03), 0, (.10, .10, .105), "xXyYZ")
        lens(fl, .85, .690, .38, .12, zb - .06, -1, 3)
        block(fl, (.55, .40, -.95), (1.06, .80, 2.0), 0, (.06, .06, .062), "xyY", twin=True)


def box_body(fl, d, level):
    b = d.BOX
    h, zf, zr, y0, y1 = b["half"], b["front"], -4.2425, b["bottom"], b["top"]
    lo, hi = y0 + .140, y1 - .09
    x = h - .004
    side = lambda za, zb_, ya, yb, part, colour=None: both(fl, [(x, ya, za[0]), (x, ya, zb_[0]), (x, yb, zb_[1]), (x, yb, za[1])], (1, 0, 0), part, colour=colour)
    if level == "medium":
        both(fl, [(h, y0, zf), (h, y0, zr), (h, lo, zr), (h, lo, zf)], (1, 0, 0), 0, colour=ALU)
        both(fl, [(h, hi, zf), (h, hi, zr), (h, y1, zr), (h, y1, zf)], (1, 0, 0), 0, colour=ALU)
        side((zf, zf), (.05, .95), lo, hi, 1)
        side((.05, .95), (-.03, .87), lo, hi, 0, WHITE)
        side((-.03, .87), (-.15, .75), lo, hi, 0, STRIPE)
        side((-.15, .75), (zr, zr), lo, hi, 0, WHITE)
        for k, z in enumerate(np.arange(1.90, -4.0, -.60)):
            both(fl, [(h + .003, y0 + .012, z), (h + .003, y0 + .012, z - .30), (h + .003, y0 + .062, z - .30), (h + .003, y0 + .062, z)], (1, 0, 0), 0, colour=RED if k % 2 == 0 else (.8, .8, .78))
        face(fl, [(-h, y0, zf), (h, y0, zf), (h, y1, zf), (-h, y1, zf)], (0, 0, 1), 1)
        face(fl, [(-h, y1, zf), (h, y1, zf), (h, y1, zr), (-h, y1, zr)], (0, 1, 0), 0, colour=WHITE)
        face(fl, [(-h, y0, zf), (h, y0, zf), (h, y0, zr), (-h, y0, zr)], (0, -1, 0), 0)
        # the opening's frame, the hollow, the two leaves
        z = zr + .03
        face(fl, [(-h, y0, z), (h, y0, z), (h, 1.03, z), (-h, 1.03, z)], (0, 0, -1), 0, colour=(.20, .20, .21))
        face(fl, [(-h, 2.975, z), (h, 2.975, z), (h, y1, z), (-h, y1, z)], (0, 0, -1), 0, colour=ALU)
        both(fl, [(1.02, 1.03, z), (h, 1.03, z), (h, 2.975, z), (1.02, 2.975, z)], (0, 0, -1), 0, colour=ALU)
        a, c = 1.02, 2.0
        face(fl, [(-a, 1.03, z), (a, 1.03, z), (a, 1.03, c), (-a, 1.03, c)], (0, 1, 0), 0, colour=WOOD)
        face(fl, [(-a, 2.975, z), (a, 2.975, z), (a, 2.975, c), (-a, 2.975, c)], (0, -1, 0), 0, colour=INSIDE)
        face(fl, [(-a, 1.03, c), (a, 1.03, c), (a, 2.975, c), (-a, 2.975, c)], (0, 0, -1), 0, colour=INSIDE)
        both(fl, [(a, 1.03, z), (a, 1.03, c), (a, 2.975, c), (a, 2.975, z)], (-1, 0, 0), 0, colour=INSIDE)
        for s in (1, -1):
            hinge = (s * 1.032, -4.214)
            for zz, look, colour in ((zr + .025, -1, WHITE), (zr + .062, 1, INSIDE)):
                face(fl, [(s * .003, 1.038, zz), (s * 1.015, 1.038, zz), (s * 1.015, 2.97, zz), (s * .003, 2.97, zz)], (0, 0, look), LEAF, 2, hinge, colour)
            for xx in (.170, .680):
                face(fl, [(s * (xx - .014), .96, zr + .005), (s * (xx + .014), .96, zr + .005), (s * (xx + .014), 3.02, zr + .005), (s * (xx - .014), 3.02, zr + .005)], (0, 0, -1), LEAF, 2, hinge, (.24, .25, .26))
    else:
        side((zf, zf), (.0, .85), y0, y1, 1)
        side((.0, .85), (zr, zr), y0, y1, 0, WHITE)
        face(fl, [(-h, y0, zf), (h, y0, zf), (h, y1, zf), (-h, y1, zf)], (0, 0, 1), 1)
        face(fl, [(-h, y1, zf), (h, y1, zf), (h, y1, zr), (-h, y1, zr)], (0, 1, 0), 0, colour=WHITE)
        face(fl, [(-h, y0, zr), (h, y0, zr), (h, y1, zr), (-h, y1, zr)], (0, 0, -1), 0, colour=(.62, .63, .62))
        if level == "far":
            face(fl, [(-h, y0, zf), (h, y0, zf), (h, y0, zr), (-h, y0, zr)], (0, -1, 0), 0)


def prism(fl, way, w, part, colour=None, sides=None, closed=False, limb=0, about=(0, 0)):
    """A strip over the vehicle's width along way [(z, y)], its cheeks where `sides` gives their outline."""
    c = np.mean(way, 0)
    for (z0, y0), (z1, y1) in zip(way[:-1], way[1:]):
        look = np.array([0, -(z1 - z0), (y1 - y0)], float)
        mid = np.array([0, (y0 + y1) / 2 - c[1], (z0 + z1) / 2 - c[0]])
        face(fl, [(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)], look if look @ mid > 0 else -look, part, limb, about, colour)
    if sides:
        both(fl, [(w, y, z) for z, y in sides], (1, 0, 0), part, limb, about, colour)


def refuse_body(fl, d, level):
    """The press body and the hopper that lifts."""
    fine = level == "medium"
    w, z0, z1 = 1.095, 1.93, -2.345
    lift = dict(limb=7, about=(2.860, -2.360)) if fine else {}
    block(fl, (-1.045, .905, z1), (1.045, 2.830, z0), 1, None, "z")
    if fine:
        for z in np.linspace(z0 - .09, z1 + .06, 6):
            block(fl, (1.03, .97, z - .042), (1.078, 2.63, z + .042), 1, None, "xyY", twin=True)
        for y in (.960, 2.640):
            block(fl, (1.03, y - .055, z1), (1.080, y + .055, z0), 1, None, "xzZ", twin=True)
        both(fl, [(1.0815, 1.30, 1.86), (1.0815, 1.30, -2.27), (1.0815, 1.40, -2.27), (1.0815, 1.40, 1.86)], (1, 0, 0), 0, colour=(.80, .80, .78))
        both(fl, [(1.0815, 2.05, 1.10), (1.0815, 2.05, -1.46), (1.0815, 2.35, -1.46), (1.0815, 2.35, 1.10)], (1, 0, 0), 0, colour=(.55, .55, .53))
        block(fl, (-.73, 1.02, 1.93), (-.11, 1.64, 2.085), 1, None, "z")
    shape = [(z1, 2.89), (-2.64, 3.05), (-3.05, 3.09), (-3.40, 3.00), (-3.96, 2.32), (-4.05, 1.95)]
    if not fine:
        shape = [shape[0], shape[2], shape[4], shape[5]]

    prism(fl, shape, w, 1, **lift)
    # the hopper stands proud of the body: its front rim
    both(fl, [(1.03, .92, z1), (w, .92, z1), (w, 2.89, z1), (1.03, 2.89, z1)], (0, 0, 1), 1, **lift)
    face(fl, [(-w, 2.82, z1), (w, 2.82, z1), (w, 2.89, z1), (-w, 2.89, z1)], (0, 0, 1), 1, **lift)
    if level == "distant":
        both(fl, [(w, y, z) for z, y in [shape[0], shape[1], shape[2], shape[3], (-4.12, 1.0), (-3.6, .855), (z1, .92)]], (1, 0, 0), 1)
        face(fl, [(-w, 1.02, -4.12), (w, 1.02, -4.12), (w, 1.95, -4.05), (-w, 1.95, -4.05)], (0, 0, -1), 0, colour=(.05, .05, .05))
    else:  # the cheek is hollow towards the mouth: two convex pieces
        both(fl, [(w, y, z) for z, y in shape + [(-3.72, 1.62), (z1, 1.62)]], (1, 0, 0), 1, **lift)
        both(fl, [(w, y, z) for z, y in [(z1, 1.62), (-3.72, 1.62), (-3.74, 1.20), (-4.12, 1.02), (-4.08, .89), (-3.55, .855), (z1, .92)]], (1, 0, 0), 1, **lift)
        dark = (.16, .155, .145)
        prism_in = [(-4.10, 1.02), (-3.55, .90), (-2.90, 1.10), (-3.45, 1.90), (-4.03, 2.0)]
        for (za, ya), (zb, yb) in zip(prism_in[:-1], prism_in[1:]):
            mid = np.array([0, (ya + yb) / 2, (za + zb) / 2])
            n = np.array([0, -(zb - za), yb - ya], float)
            face(fl, [(-w, ya, za), (w, ya, za), (w, yb, zb), (-w, yb, zb)], n if n @ (np.array([0, 1.5, -3.7]) - mid) > 0 else -n, 0, colour=dark, **lift)
    prism(fl, [(-4.12, 1.02), (-4.08, .89), (-3.55, .855), (z1, .92)], w, 1, **lift)
    if fine:
        for s in (1, -1):
            block(fl, (s * 1.028 - .026, 1.0, -4.12), (s * 1.028 + .026, 1.68, -4.06), 1, None, "y", **lift)  # the post and the stay of each gate
            face(fl, [(s * 1.054, 1.58, -4.09), (s * 1.054, 1.64, -4.09), (s * 1.054, 1.64, -3.70), (s * 1.054, 1.58, -3.70)], (s, 0, 0), 1, **lift)
            for zz, look, part in ((-4.112, -1, 0), (-4.100, 1, 0)):
                face(fl, [(s * .006, 1.055, zz), (s * .975, 1.055, zz), (s * .975, 1.62, zz), (s * .70, 1.62, zz), (s * .40, 1.51, zz), (s * .006, 1.49, zz)], (0, 0, look), LEAF, 2, (s * .996, -4.118), (.30, .30, .30))
        lens(fl, .92, 2.075, .09, .04, -4.065, -1, 3)
        for s in (1, -1):  # the lamps on the roof
            block(fl, (s * .40 - .055, 2.565, 3.045), (s * .40 + .055, 2.690, 3.155), 8 if s > 0 else 9, None, "y", 4, (s * .40, 2.63))
        block(fl, (-.55, 2.53, 3.03), (.55, 2.565, 3.17), 0, None, "y")
    elif level == "far":
        block(fl, (-.55, 2.53, 3.03), (.55, 2.66, 3.17), 0, (.45, .16, .012), "yz")


def fire_body(fl, d, level):
    fine = level == "medium"
    h, z0, z1, zr = 1.095, 2.03, -4.115, d.HUB_R
    if fine:
        r = [(zr + .505 * np.cos(a), d.HUB_Y + .505 * np.sin(a)) for a in np.radians((176, 145, 115, 90, 65, 35, 4))]
        for part_ in ([(z1, 1.045), (z1, .56), (-3.55, .43), r[0], r[1], r[2], r[3], (zr, 1.045)], [(zr, 1.045), r[3], r[4], r[5], r[6], (z0, .43), (z0, 1.045)]):
            mid = [(z, y) for z, y in part_]
            for a, b_ in zip(mid[1:-1], mid[2:]):  # a fan from the upper corner stays inside the plate
                top = mid[0] if part_[0][0] == z1 else mid[-1]
                if (a[0] - top[0]) * (b_[1] - top[1]) - (a[1] - top[1]) * (b_[0] - top[0]) != 0:
                    both(fl, [(h, top[1], top[0]), (h, a[1], a[0]), (h, b_[1], b_[0])], (1, 0, 0), 1)
        from truck_bodies import BAYS
        edges = [z0] + [q for bay in BAYS for q in bay] + [z1]
        for za, zb in zip(edges[::2], edges[1::2]):
            both(fl, [(h, 1.045, za), (h, 1.045, zb), (h, 2.61, zb), (h, 2.61, za)], (1, 0, 0), 1)
        for za, zb in BAYS:
            both(fl, [(h - .02, 1.045, za), (h - .02, 1.045, zb), (h - .02, 2.61, zb), (h - .02, 2.61, za)], (1, 0, 0), 0, colour=(.34, .35, .36))
            both(fl, [(h - .004, 1.12, za - .03), (h - .004, 1.12, zb + .03), (h - .004, 1.17, zb + .03), (h - .004, 1.17, za - .03)], (1, 0, 0), 0, colour=(.16, .16, .17))
        both(fl, [(h, 2.61, z0), (h, 2.61, z1), (h, 2.885, z1), (h, 2.885, z0)], (1, 0, 0), 1)
        both(fl, [(h + .002, .960, z0), (h + .002, .960, z1), (h + .002, 1.020, z1), (h + .002, 1.020, z0)], (1, 0, 0), 0, colour=(.8, .8, .78))
        both(fl, [(h + .002, 2.69, -.26), (h + .002, 2.69, -1.14), (h + .002, 2.79, -1.14), (h + .002, 2.79, -.26)], (1, 0, 0), 0, colour=(.62, .60, .58))
    else:
        both(fl, [(h, .95, z0), (h, .95, z1), (h, 2.885, z1), (h, 2.885, z0)], (1, 0, 0), 1)
        both(fl, [(h + .004, 1.06, 1.88), (h + .004, 1.06, -3.96), (h + .004, 2.60, -3.96), (h + .004, 2.60, 1.88)], (1, 0, 0), 0, colour=(.30, .30, .31))
        both(fl, [(h, .43, z0), (h, .43, -1.08), (h, .95, -1.08), (h, .95, z0)], (1, 0, 0), 1)
        both(fl, [(h, .48, -2.15), (h, .56, z1), (h, .95, z1), (h, .95, -2.15)], (1, 0, 0), 1)
    face(fl, [(-h, .43, z0), (h, .43, z0), (h, 2.885, z0), (-h, 2.885, z0)], (0, 0, 1), 1)
    face(fl, [(-h, 2.82, z0), (h, 2.82, z0), (h, 2.82, z1), (-h, 2.82, z1)], (0, 1, 0), 0, colour=(.30, .30, .31))
    if fine:
        w = .640
        both(fl, [(w, .90, z1), (h, .90, z1), (h, 2.885, z1), (w, 2.885, z1)], (0, 0, -1), 1)
        face(fl, [(-w, 2.52, z1), (w, 2.52, z1), (w, 2.885, z1), (-w, 2.885, z1)], (0, 0, -1), 1)
        face(fl, [(-w, .90, z1), (w, .90, z1), (w, 1.07, z1), (-w, 1.07, z1)], (0, 0, -1), 1)
        deep = z1 + .60
        face(fl, [(-w, 1.07, deep), (w, 1.07, deep), (w, 2.52, deep), (-w, 2.52, deep)], (0, 0, -1), 0, colour=(.30, .30, .31))
        both(fl, [(w, 1.07, z1), (w, 1.07, deep), (w, 2.52, deep), (w, 2.52, z1)], (-1, 0, 0), 0, colour=(.25, .25, .26))
        for y, look in ((1.07, 1), (2.52, -1)):
            face(fl, [(-w, y, z1), (w, y, z1), (w, y, deep), (-w, y, deep)], (0, look, 0), 0, colour=(.25, .25, .26))
        for s in (1, -1):
            for zz, look, colour in ((z1 - .020, -1, (.42, .012, .010)), (z1 + .010, 1, (.38, .39, .40))):
                face(fl, [(s * .004, 1.075, zz), (s * .635, 1.075, zz), (s * .635, 2.515, zz), (s * .004, 2.515, zz)], (0, 0, look), LEAF, 2, (s * .646, -4.133), colour)
        for x in (.740, 1.010):
            block(fl, (x - .014, .95, -4.195), (x + .014, 2.90, -4.170), 0, ALU, "yYZ")
        for y in np.arange(1.02, 2.75, .285):
            face(fl, [(.74, y - .012, -4.188), (1.01, y - .012, -4.188), (1.01, y + .012, -4.188), (.74, y + .012, -4.188)], (0, 0, -1), 0, colour=ALU)
        for x in (.300, .720):
            block(fl, (x - .014, 3.025, -3.60), (x + .014, 3.100, 1.50), 0, ALU, "y")
        for z in np.arange(1.40, -3.55, -.60):
            face(fl, [(.30, 3.06, z - .02), (.72, 3.06, z - .02), (.72, 3.06, z + .02), (.30, 3.06, z + .02)], (0, 1, 0), 0, colour=ALU)
        block(fl, (-.95, 2.82, -3.65), (-.29, 3.02, -1.35), 1, None, "y")
        block(fl, (-.58, 2.82, .85), (-.42, 3.03, 1.45), 0, (.25, .012, .012), "y")
        lens(fl, .88, 2.76, .07, .07, z1 - .02, -1, 3)
        block(fl, (.20, 2.585, 3.115), (.78, 2.670, 3.365), 0, (.02, .07, .42), "y", twin=True)
        block(fl, (-.20, 2.57, 3.125), (.20, 2.70, 3.355), 0, (.7, .7, .68), "y")
    else:
        face(fl, [(-h, .56, z1), (h, .56, z1), (h, 2.885, z1), (-h, 2.885, z1)], (0, 0, -1), 1)
        block(fl, (.29, 2.95, -3.60), (.73, 3.10, 1.50), 0, ALU, "y")
        block(fl, (-.78, 2.58, 3.115), (.78, 2.68, 3.365), 0, (.02, .07, .42), "y")


BODIES = dict(box=box_body, garbage=refuse_body, fire=fire_body)


# ---------------------------------------------------------------- levels
def medium(b, d, path):
    fl = Fleet()
    wheels(fl, d, 14, True)
    mirrors(fl), cabin(fl, d), under(fl, d, "medium")
    if d.KIND == "box":
        deflector(fl, b, 5)
    BODIES[d.KIND](fl, d, "medium")
    cab(fl, b, "medium", 2440 - fl.triangles())
    return fl


def far(b, d, path):
    fl = Fleet()
    wheels(fl, d, 6, False)
    under(fl, d, "far")
    if d.KIND == "box":
        deflector(fl, b, 2)
    BODIES[d.KIND](fl, d, "far")
    cab(fl, b, "far", 396 - fl.triangles())
    return fl


def distant(b, d, path):
    """A hull by hand: the cab's outline drawn in, the body as at `far`, wheels as plates."""
    fl = Fleet()
    # (z, y, half width) down the nose from the roof
    line = [(2.25, 2.46, .92), (3.55, 2.50, .90), (3.80, 2.36, .93), (4.13, 1.44, 1.03), (4.235, .95, 1.05), (4.23, .40, 1.02)]
    parts = [1, 1, 4, 1, 1]
    for (z0, y0, w0), (z1, y1, w1), part in zip(line[:-1], line[1:], parts):
        face(fl, [(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)], (0, y0 + y1 - 2.6, z0 + z1 - 5.6), part)
    both(fl, [(.92, 2.46, 2.25), (.90, 2.50, 3.55), (.93, 2.36, 3.80), (1.03, 1.44, 4.13), (1.045, 1.44, 2.25)], (1, 0, 0), 1)
    both(fl, [(1.045, 1.44, 2.25), (1.03, 1.44, 4.13), (1.05, .95, 4.235), (1.05, .95, 2.25)], (1, 0, 0), 1)
    both(fl, [(1.05, .95, 3.45), (1.05, .95, 4.235), (1.02, .40, 4.23), (1.03, .40, 3.45)], (1, 0, 0), 0)
    both(fl, [(1.062, 1.62, 2.95), (1.062, 1.58, 3.82), (.985, 2.20, 3.62), (.985, 2.22, 2.95)], (1, .1, 0), 4)
    face(fl, [(-1.05, .95, 2.25), (1.05, .95, 2.25), (.92, 2.46, 2.25), (-.92, 2.46, 2.25)], (0, 0, -1), 1)
    face(fl, [(-.55, .72, 4.245), (.55, .72, 4.245), (.58, 1.14, 4.225), (-.58, 1.14, 4.225)], (0, 0, 1), 7)
    lens(fl, .88, .82, .26, .15, 4.246, 1, 2)
    if d.KIND == "box":
        face(fl, [(-.74, 2.49, 3.40), (.74, 2.49, 3.40), (.82, 2.96, 2.28), (-.82, 2.96, 2.28)], (0, 1, 1), 1)
        both(fl, [(.74, 2.49, 3.40), (.82, 2.96, 2.28), (.84, 2.46, 2.28)], (1, 0, 0), 1)
    BODIES[d.KIND](fl, d, "distant")
    block(fl, (-.80, .45, -1.05), (.80, .88, 2.4), 0, (.05, .05, .052), "YZz")
    zb = getattr(d, "TAIL", -4.150)
    lens(fl, .85, .690, .38, .12, zb - .06, -1, 3)
    face(fl, [(-1.04, .41, zb - .03), (1.04, .41, zb - .03), (1.04, .87, zb - .03), (-1.04, .87, zb - .03)], (0, 0, -1), 0)
    r = .3985
    for z in (d.HUB_F, d.HUB_R):
        both(fl, [(1.093, .0, z + .20), (1.093, .30, z + .39), (1.093, .66, z + .30), (1.093, .797, z), (1.093, .66, z - .30), (1.093, .30, z - .39), (1.093, 0, z - .20)], (1, 0, 0), 0, colour=TYRE)
        for look, q in ((1, .39), (-1, -.39)):
            both(fl, [(.60, 0, z + q * .5), (1.093, 0, z + q * .5), (1.093, .42, z + q), (.60, .42, z + q)], (0, 0, look), 0, colour=TYRE)
    return fl


def main(name):
    global DOOR
    d = importlib.import_module("bodies." + name)
    b = make(name, "near")
    hinge = b.at(d.HINGE["door"][0] - .004, d.HINGE["door"][1])[0] + [-.012, 0, .004]
    DOOR = (-hinge[0], hinge[2])
    for f in (medium, far, distant):
        path = f"{paths.VEHICLES}models/{name}/{f.__name__}.glb"
        fl = f(b, d, path)
        print(f.__name__, fl.triangles(), fl.save(path) // 1024, "KB")


if __name__ == "__main__":
    t = time.time()
    main(sys.argv[1])
    print(round(time.time() - t, 1), "s")
