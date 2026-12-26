"""What stands on the truck's chassis: the box, and in the other functions the bodies of the services."""
import numpy as np
from forms import box, brick, lathe, loft, move, pipe, ring, rounded, slab, spin, sweep_line
from signs import mark as sticker_box, quad
from skin import outline, plan_view, unit
from truck_parts import beam, rod, turning

KINDS = dict(box=("cargo_box", "cargo_doors"), garbage=("compactor", "hopper", "hopper_leaves", "warning_lamps"), fire=("lockers", "rear_locker", "roof_deck", "light_bar"))
GUARD = dict(box=(2.00, -.98), garbage=(2.00, -.98))  # where the side guards begin and end (z)
BACK = spin("y", 180)


def adders(b, node="vehicle"):
    m = b.model
    add = lambda mat, q, n=node: m.add(n, mat, *q)
    both = lambda mat, q, n=node: m.both(n, mat, *q, other=n if n == "vehicle" or n == "roof_unit" else None)
    return m, add, both


def side_plate(points, x, thick=.0015):
    """A flat outline (z, y) lying on the left side."""
    return move(slab([(-z, y) for z, y in points], thick), (x, 0, 0), spin("y", 90))


def sticker(b, name, middle, width, side, tint, node="vehicle"):
    """A word or a mark of the shared picture; side: 'left', 'right', 'front', 'rear'. tint: material of the sticker's colour."""
    right = dict(left=(0, 0, -1), right=(0, 0, 1), front=(1, 0, 0), rear=(-1, 0, 0))[side]
    p, n, t, uv = quad(middle, right, (0, 1, 0), width, sticker_box(name))
    b.model.add(node, tint, p, n, t, uv)


def tapes(both, x, y, z0, z1, high=.050, long=.300):
    """Red and white reflecting strips along the side."""
    k, z = 0, z0
    while z - long > z1:
        both("tape_red" if k % 2 == 0 else "tape_white", side_plate([(z, y), (z - long, y), (z - long, y + high), (z, y + high)], x, .0006))
        k, z = k + 1, z - long * (1.0 if k % 2 == 0 else 2.0)


def side_lamps(b, x, y, zs):
    import panel as P
    for z in zs:
        if P.COARSE:
            turning(b.model, brick((.010, .026, .080), .002, (x + .002, y, z)))
            continue
        b.model.both("vehicle", "gloss_black", *move(slab(rounded(.092, .034, .010), .004, .002, 1), (x, y, z), spin("y", 90)), other="vehicle")
        turning(b.model, move(slab(rounded(.076, .022, .008), .0075, .003, 2), (x, y, z), spin("y", 90)))


def cargo_box(b):
    m, add, both = adders(b)
    d = b.design.BOX
    h, zf, z0, y0, y1 = d["half"], d["front"], -4.205, d["bottom"], d["top"]
    long, mid = zf - z0, (zf + z0) / 2
    # bearers under the floor
    import panel as P
    both("frame", box((.060, .036, long - .10), .005, 1, (.400, .863, mid)))
    for z in np.arange(zf - .12, z0 + .1, -1.05 if P.COARSE else -.42):
        if abs(z + 1.6175) > .22:
            add("frame", box((2.08, .105, .045), .006, 1, (0, .934, z)))
    # rails, posts, skins
    both("alu", box((.040, .140, long - .155), .006, 1, (h - .020, y0 + .070, mid - .008)))
    both("alu", box((.045, .090, long - .155), .016, 2, (h - .0225, y1 - .045, mid - .008)))
    both("alu", box((.090, y1 - y0 - .002, .090), .036, 3, (h - .045, (y0 + y1) / 2, zf - .045)))
    add("alu", box((2.05, .110, .050), .010, 1, (0, y1 - .055, zf - .030)))
    add("alu", box((2.05, .130, .050), .008, 1, (0, y0 + .065, zf - .030)))
    both("box_white", brick((.010, y1 - y0 - .22, long - .13), .001, (h - .013, (y0 + y1) / 2 + .025, mid)))
    add("box_white", brick((2.03, y1 - y0 - .22, .010), .001, (0, (y0 + y1) / 2 + .01, zf - .013)))
    add("box_white", box((2.12, .016, long - .06), .004, 1, (0, y1 - .014, mid)))
    for z in np.arange(zf - 1.05, z0 + .4, -1.05):
        both("frame", brick((.0012, y1 - y0 - .23, .004), .0004, (h - .0076, (y0 + y1) / 2 + .025, z)))
        add("alu", brick((2.12, .004, .040), .001, (0, y1 - .005, z)))
    if not P.COARSE:
        for z in np.arange(zf - .16, z0 + .08, -.175):
            for y in (y0 + .125, y1 - .078):
                both("alu", rod((h - .002, y, z), (h + .0012, y, z), .0060, 6))
    # inside
    both("box_inside", brick((.010, y1 - y0 - .20, long - .10), .001, (h - .044, (y0 + y1) / 2, mid - .01)))
    add("box_inside", brick((2.08, y1 - y0 - .20, .010), .001, (0, (y0 + y1) / 2, zf - .070)))
    add("box_inside", brick((2.08, .010, long - .10), .001, (0, y1 - .080, mid)))
    add("wood", box((2.08, .030, long - .08), .003, 1, (0, 1.015, mid)))
    for x in np.arange(-.91, .92, .26):
        add("frame", brick((.005, .0016, long - .10), .0005, (x, 1.0302, mid)))
    both("wood", box((.014, .240, long - .16), .004, 1, (h - .055, 1.150, mid)))
    for y in (1.66, 2.34):
        both("alu", box((.014, .110, long - .16), .003, 1, (h - .055, y, mid)))
        for z in np.arange(zf - .40, z0 + .2, -.42):
            both("frame", brick((.004, .050, .018), .001, (h - .0625, y, z)))
    for z in (.70, -2.60):
        add("lamp_cabin", box((.36, .018, .070), .006, 1, (0, y1 - .094, z)))
    # the maker's colour comes over from the cab, then a slanted line
    x = h - .0081
    both("paint", side_plate([(2.018, 1.026), (.05, 1.026), (.95, 3.004), (2.018, 3.004)], x))
    both("stripe", side_plate([(-.03, 1.026), (-.15, 1.026), (.75, 3.004), (.87, 3.004)], x))
    add("paint", move(slab([(-1.0, 1.02), (1.0, 1.02), (1.0, 3.0), (-1.0, 3.0)], .0015), (0, 0, zf - .0081)))
    for s, side in ((1, "left"), (-1, "right")):
        sticker(b, "entregas", (s * (x + .0015), 2.12, -1.86), 3.30, side, "stripe")
    tapes(both, h + .0002, y0 + .012, 1.90, z0 + .06)
    side_lamps(b, h - .001, y0 + .095, (1.66, .30, -2.40, -3.90))
    # white lamps at the front corners, red ones at the rear
    both("gloss_black", box((.080, .030, .014), .005, 1, (h - .100, y1 - .050, zf - .002)))
    both("lamp_position", box((.060, .018, .012), .004, 1, (h - .100, y1 - .050, zf + .006)))


def cargo_doors(b):
    """The frame of the opening and its two leaves, hung at the corner posts."""
    m, add, both = adders(b)
    z = -4.170
    both("alu", box((.073, 1.952, .069), .006, 1, (1.0585, 2.003, z)))
    add("steel", box((2.190, .148, .070), .010, 1, (0, .954, z)))
    add("alu", box((2.190, .122, .070), .010, 1, (0, 3.039, z)))
    both("rubber", brick((.012, 1.930, .020), .003, (1.016, 2.000, z + .030)))
    for y in (1.032, 2.974):
        add("rubber", brick((2.03, .010, .020), .003, (0, y, z + .030)))
    for x in (.18, .90):
        both("lamp_tail", box((.070, .024, .012), .005, 1, (x, 3.052, z - .037)))
    for k in range(3):
        both("rubber", box((.090, .100, .024), .010, 1, (.30 + .34 * k, .945, z - .030)))
    hx, hz = 1.032, -4.214
    for s, nd in ((1, "cargo_l"), (-1, "cargo_r")):
        m.node(nd, (s * hx, 2.000, hz))
    leaf = lambda mat, q: m.both("cargo_l", mat, *q)
    x0, x1, y0, y1 = .003, 1.015, 1.038, 2.970
    mx, my, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    leaf("alu", box((w, .046, .034), .004, 1, (mx, y0 + .023, z - .016)))
    leaf("alu", box((w, .046, .034), .004, 1, (mx, y1 - .023, z - .016)))
    for x in (x0 + .023, x1 - .023):
        leaf("alu", box((.046, h, .034), .004, 1, (x, my, z - .016)))
    leaf("box_white", brick((w - .080, h - .080, .010), .001, (mx, my, z - .0260)))
    leaf("box_inside", brick((w - .080, h - .080, .010), .001, (mx, my, z - .0060)))
    leaf("rubber", box((.014, h - .02, .040), .004, 1, (x0 + .005, my, z - .010)))
    for y in (1.18, 1.72, 2.30, 2.84):
        leaf("steel", box((.150, .040, .006), .002, 1, (x1 - .068, y, z - .0355)))
        leaf("steel", rod((hx, y - .030, hz), (hx, y + .030, hz), .009, 10))
        both("steel", box((.046, .050, .010), .002, 1, (1.058, y, z - .0385)))
        for x in (x1 - .11, x1 - .05):
            leaf("steel", rod((x, y, z - .037), (x, y, z - .042), .007, 6))
    # lock bars with their cams, keepers on the frame, handles
    for x, reach in ((.170, .30), (.680, .30)):
        zb = -4.2245
        leaf("steel", rod((x, y0 - .085, zb), (x, y1 + .055, zb), .0125, 12))
        for y in (y0 - .070, y1 + .040):
            leaf("cast", box((.050, .026, .022), .005, 1, (x + .012, y, zb + .003)))
            both("cast", box((.080, .034, .012), .003, 1, (x + .005, y, z - .040)))
        for y in (1.16, 1.62, 2.20, 2.80):
            leaf("cast", box((.052, .034, .018), .005, 1, (x, y, zb + .010)))
        leaf("steel", box((reach, .030, .008), .003, 1, (x + reach / 2 + .004, 1.415, zb - .008)))
        leaf("cast", box((.050, .060, .016), .004, 1, (x, 1.415, zb - .001)))
        leaf("cast", box((.060, .044, .020), .004, 1, (x + reach - .030, 1.415, zb + .008)))
    for k in range(3):
        leaf("tape_red" if k % 2 == 0 else "tape_white", move(slab([(-.150, 0), (.150, 0), (.150, .050), (-.150, .050)], .0006), (.20 + .305 * k, y0 + .055, z - .0310), BACK))
    sticker(b, "entregas", (-.43, 2.05, z - .0325), .40, "rear", "stripe", "cargo_r")


def on_door(b, name, z, y, width, tint):
    """A mark on both cab doors, laid on the curved skin."""
    p, n = b.at(z, y)
    for s, nd in ((1, "door_fl"), (-1, "door_fr")):
        k = n * [s, 1, 1]
        right = np.array([0, 0, -s], float)
        q = quad(p * [s, 1, 1] + k * .0022, right - k * (right @ k), np.cross(k, right), width, sticker_box(name))
        b.model.add(nd, tint, *q)


def ridged(z0, z1, y0, y1, x, pitch=.046, deep=.007):
    """A roller shutter: slats one over the other."""
    import panel as P
    if P.COARSE:
        pitch *= 4
    way, count = [], int(round((y1 - y0) / pitch))
    pitch = (y1 - y0) / count
    for k in range(count):
        y = y0 + pitch * k
        way += [(x - deep, y + .002), (x, y + .010), (x, y + pitch - .010), (x - deep, y + pitch - .002)]
    p, n, t = loft([[(a, y, z) for a, y in way] for z in (z0, z1)], closed_across=False, caps=False, sharp=20)
    return (p, n, t) if n[:, 0].mean() > 0 else (p, -n, t[:, ::-1])


# ---------------------------------------------------------------- refuse collection
def compactor(b):
    m, add, both = adders(b)
    z0, z1 = 1.930, -2.330

    def section(w, y0, y1, r):
        q = outline([(-w, y0, .06), (w, y0, .06), (w + .012, (y0 + y1) / 2, .8), (w, y1, r), (-w, y1, r), (-w - .012, (y0 + y1) / 2, .8)])
        return q
    rows = [np.column_stack([section(w, .905, top, .16), np.full(len(section(w, .905, top, .16)), z)]) for z, w, top in ((z0, 1.000, 2.800), (z0 - .02, 1.018, 2.820), (z1, 1.018, 2.820))]
    import mapbox_earcut as earcut
    p, n, t = loft(rows, sharp=35)
    add("paint", (p, n, t[~(p[t][:, :, 2] < z1 + .001).all(1)]))   # open behind: the hopper closes it
    inner = [np.column_stack([q[:, 0] * .965, 1.862 + (q[:, 1] - 1.862) * .965, q[:, 2]]) for q in rows[1:]]
    inner[0][:, 2] = z1 + .90
    p, n, t = loft(inner, caps=False, sharp=35)
    add("worn", (p, -n, t[:, ::-1]))
    q = inner[0]
    t = earcut.triangulate_float64(q[:, :2], np.array([len(q)], np.uint32)).reshape(-1, 3).astype(int)
    f = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])
    add("worn", (q, np.tile([0, 0, -1.0], (len(q), 1)), np.where(f[:, 2:] < 0, t, t[:, ::-1])))   # the plate that pushes the load out
    k = np.arange(len(q))
    ring_ = np.concatenate([rows[-1], inner[1]])
    edge = np.concatenate([np.stack([k, np.roll(k, -1), k + len(q)], 1), np.stack([np.roll(k, -1), np.roll(k, -1) + len(q), k + len(q)], 1)])
    f = np.cross(ring_[edge[:, 1]] - ring_[edge[:, 0]], ring_[edge[:, 2]] - ring_[edge[:, 0]])
    add("rubber", (ring_, np.tile([0, 0, -1.0], (len(ring_), 1)), np.where(f[:, 2:] < 0, edge, edge[:, ::-1])))
    # ribs: uprights, belts, the roof's bows
    for z in np.linspace(z0 - .09, z1 + .06, 6):
        both("paint", box((.048, 1.660, .085), .010, 1, (1.052, 1.800, z)))
        add("paint", box((1.760, .040, .085), .010, 1, (0, 2.832, z)))
    for y in (.960, 2.640):
        both("paint", box((.052, .110, z0 - z1 - .02), .012, 1, (1.051, y, (z0 + z1) / 2)))
    both("frame", box((.070, .040, z0 - z1), .006, 1, (.420, .868, (z0 + z1) / 2)))
    for z in np.arange(1.6, -2.2, -.62):
        if abs(z + 1.6175) > .22:
            add("frame", box((1.96, .060, .060), .008, 1, (0, .885, z)))
    # front: oil tank, valve block, pipes to the hopper, service ladder
    add("paint", box((.62, .62, .150), .040, 2, (-.42, 1.330, 2.010)))
    add("chrome", move(lathe([(0, .020), (.034, .019), (.038, .012), (.038, 0)], 16, 40), (-.42, 1.640, 2.010), spin("z", 90)))
    add("steel", box((.30, .22, .110), .010, 1, (.38, 1.120, 2.000)))
    for k in range(4):
        add("steel", rod((.28 + .066 * k, 1.23, 2.02), (.28 + .066 * k, 1.36, 2.03), .008, 7))
        add("hose_red" if k == 0 else "rubber", move(lathe([(0, .014), (.012, .010), (.014, 0), (.010, -.010), (0, -.012)], 10, 60), (.28 + .066 * k, 1.37, 2.03), spin("z", 90)))
    for x in (.70, .74, .78):
        add("steel", pipe([(x - .20, 1.18, 1.985), (x, 1.40, 1.985), (x, 2.60, 1.975), (x, 2.862, 1.90), (x, 2.872, 1.2), (x, 2.872, -2.20)], .011, 7, .12))
    for z in (-1.9, -.9, .1, 1.1):
        add("steel", box((.150, .014, .030), .003, 1, (.74, 2.862, z)))
    for x in (-.98, -.66):
        add("steel", rod((x, 1.75, 2.010), (x, 2.800, 1.990), .013, 8))
    for y in (1.80, 2.08, 2.36, 2.64):
        add("steel", rod((-.98, y, 2.008), (-.66, y, 2.008), .011, 7))
    for s, side in ((1, "left"), (-1, "right")):
        sticker(b, "limpeza", (s * 1.0815, 2.200, -.180), 2.65, side, "sticker")
    x = 1.0800
    both("paint", side_plate([(1.50, 1.98), (-1.86, 1.98), (-1.86, 2.44), (1.50, 2.44)], x - .001))
    both("frame", box((.030, .44, 3.34), .006, 1, (1.062, 2.21, -.18)))
    both("tape_white", side_plate([(1.86, 1.30), (-2.27, 1.30), (-2.27, 1.40), (1.86, 1.40)], 1.0772))
    tapes(both, 1.0776, .930, 1.86, z1 + .05)
    side_lamps(b, 1.076, 1.090, (1.62, -.10, -2.02))
    on_door(b, "limpeza", 3.44, 1.190, .56, "sticker")


HOPPER = [(-2.345, 2.905, .03), (-2.62, 3.075, .10), (-3.05, 3.100, .20), (-3.42, 3.020, .20), (-3.98, 2.330, .14), (-4.055, 1.975, .05), (-3.965, 1.930, .02), (-3.700, 1.700, .10), (-3.740, 1.200, .10), (-4.090, 1.045, .03), (-4.140, .985, .03), (-4.080, .890, .06), (-3.55, .852, .20), (-2.70, .870, .20), (-2.345, .925, .04)]


def hopper(b):
    """The part behind that lifts to empty the body: cheeks, trough, press blade, rams."""
    m, _, _ = adders(b)
    N = m.node("tailgate", (0, 2.860, -2.360))
    add = lambda mat, q: m.add(N, mat, *q)
    both = lambda mat, q: m.both(N, mat, *q, other=N)
    cheek = outline(HOPPER)
    both("paint", move(slab([(-z, y) for z, y in cheek], .045, .006, 1), (1.012, 0, 0), spin("y", 90)))
    # stiffeners on the cheeks
    for a, c in (((-2.48, 1.02), (-2.48, 2.88)), ((-2.62, 2.92), (-3.30, 2.90)), ((-2.62, 1.04), (-3.62, .98)), ((-3.36, 2.88), (-3.88, 2.24))):
        both("paint", beam((1.066, a[1], a[0]), (1.066, c[1], c[0]), .030, .080, .008))
    # skins between the cheeks: back slope, roof, the trough that holds the load, the lip
    def skin(way, w=1.014, flip_=False):
        p, n, t = loft([[(x, y, z) for z, y in way] for x in (-w, w)], closed_across=False, caps=False, sharp=30)
        return (p, -n, t[:, ::-1]) if flip_ else (p, n, t)
    up = lambda q, look: q if (q[1].mean(0) @ np.array(look, float)) > 0 else (q[0], -q[1], q[2][:, ::-1])
    outer = outline([(-2.36, 2.890, 0), (-2.64, 3.052, .10), (-3.05, 3.078, .20), (-3.40, 2.998, .20), (-3.955, 2.315, .14), (-4.030, 1.985, 0)], closed=False)
    add("paint", up(skin(outer), (0, .7, -1)))
    inner = outline([(-4.010, 1.985, 0), (-3.930, 2.290, .10), (-3.40, 2.940, .10), (-2.70, 2.980, 0)], closed=False)
    add("worn", up(skin(inner), (0, -.7, 1)))
    trough = outline([(-4.100, 1.020, 0), (-4.000, .990, .10), (-3.55, .885, .55), (-2.95, .985, .40), (-2.62, 1.350, 0)], closed=False)
    add("worn", up(skin(trough), (0, 1, .1)))
    # the floor from below, painted, with its ribs; seen when the hopper is up
    low = [(-4.100, .985), (-4.060, .905), (-3.55, .866), (-2.70, .882), (-2.36, .935)]
    under = outline([(*low[0], 0), (*low[1], .05), (*low[2], .30), (*low[3], .20), (*low[4], 0)], closed=False)
    add("paint", up(skin(under), (0, -1, 0)))
    floor_at = lambda z: float(np.interp(z, [q[0] for q in low], [q[1] for q in low]))
    for z in (-3.86, -3.48, -3.10, -2.72):
        add("paint", box((2.00, .030, .070), .006, 1, (0, floor_at(z) + .002, z)))
    import panel as P
    for x in () if P.COARSE else (-.66, 0, .66):
        for za, zb in ((-3.86, -3.48), (-3.48, -3.10), (-3.10, -2.72), (-2.72, -2.40)):
            add("paint", beam((x, floor_at(za) + .002, za), (x, floor_at(zb) + .002, zb), .060, .026, .005))
    # its open front: the sill over which the load goes into the body, a rim all round with its rubber
    add("worn", up(skin([(-2.360, .930), (-2.400, 1.060), (-2.620, 1.352)]), (0, .6, 1)))
    both("paint", box((.075, 1.880, .050), .010, 1, (.975, 1.890, -2.372)))
    add("paint", box((1.90, .090, .050), .010, 1, (0, 2.845, -2.372)))
    add("paint", box((1.90, .070, .050), .010, 1, (0, .965, -2.372)))
    both("rubber", box((.024, 1.830, .012), .004, 1, (.975, 1.890, -2.342)))
    for y in (2.845, .965):
        add("rubber", box((1.90, .024, .012), .004, 1, (0, y, -2.342)))
    add("steel", box((2.02, .070, .060), .014, 1, (0, 1.010, -4.100)))
    add("paint", box((2.02, .090, .070), .014, 1, (0, 1.985, -4.015)))
    # the press blade, its carrier and the rams on it
    add("worn", loft([[(x, y, z) for z, y in ((-2.90, 2.55), (-2.98, 2.60), (-3.42, 1.86), (-3.72, 1.44), (-3.66, 1.40), (-3.30, 1.80))] for x in (-1.0, 1.0)], sharp=25))
    for x in (-.70, -.23, .23, .70):
        add("steel", beam((x, 2.46, -3.045), (x, 1.56, -3.605), .050, .060, .006))
    both("steel", rod((.90, 2.86, -2.86), (.90, 2.20, -3.18), .046, 14))
    both("chrome", rod((.90, 2.20, -3.18), (.90, 1.86, -3.35), .026, 12))
    # rams that lift the hopper
    both("steel", rod((1.082, 1.42, -2.42), (1.082, 2.30, -2.42), .0125, 8))
    # places to stand and to hold for the crew, control box, hazard marks
    both("sign_yellow", pipe([(1.050, 1.105, -3.80), (1.078, 1.110, -3.85), (1.078, 1.20, -3.93), (1.078, 1.30, -3.945), (1.078, 1.80, -3.90), (1.078, 1.86, -3.86), (1.050, 1.86, -3.80)], .0120, 9, .04))
    add("plastic", box((.030, .200, .130), .010, 1, (-1.072, 1.560, -3.560)))
    for y, mat in ((1.620, "hose_red"), (1.570, "lamp_turn_none"), (1.515, "rubber")):
        add(mat, move(lathe([(0, .010), (.014, .009), (.017, .004), (.017, 0)], 14, 40), (-1.0865, y, -3.560), np.diag([-1.0, 1, -1])))
    p, n, t, uv = quad((0, 2.000, -4.0515), (-1, 0, 0), (0, 1, 0), .30, sticker_box("hazard"), .066)
    for k in range(-3, 4):
        m.add(N, "sign_yellow", p + [k * .290, -.015, 0], n, t, uv)
    look = unit(np.array([0, 3.955 - 3.40, 2.315 - 2.998]))  # square to the back slope
    q = np.array([0, 2.6565, -3.6775])
    m.add(N, "sticker", *quad(q + look * .0016, (-1, 0, 0), np.cross(look, (-1.0, 0, 0)), 1.30, sticker_box("limpeza")))
    both("lamp_tail", move(slab(rounded(.090, .040, .010), .012, .004, 1), (.92, 2.075, -4.0500), BACK))
    both("lamp_brake", move(slab(rounded(.090, .040, .010), .012, .004, 1), (.80, 2.075, -4.0500), BACK))


def hopper_leaves(b):
    """Two low swing gates that keep the load in the mouth while driving."""
    m, _, _ = adders(b)
    for s, nd in ((1, "cargo_l"), (-1, "cargo_r")):
        m.node(nd, (s * .996, 1.330, -4.118), "tailgate")
    leaf = lambda mat, q: m.both("cargo_l", mat, *q)
    # the posts they hang on, held by the sill and by a stay to the cheek
    post = lambda mat, q: m.both("tailgate", mat, *q, other="tailgate")
    post("paint", box((.052, .690, .060), .008, 1, (1.028, 1.335, -4.090)))
    post("paint", beam((1.028, 1.610, -4.090), (1.028, 1.610, -3.690), .046, .056, .006))
    post("paint", beam((1.028, 1.250, -4.090), (1.028, 1.250, -3.700), .046, .056, .006))
    for y in (1.14, 1.50):
        post("steel", box((.052, .060, .012), .003, 1, (1.022, y, -4.1235)))
    y0, y1, z = 1.055, 1.620, -4.104
    q = outline([(.006, y0, .015), (.975, y0, .015), (.975, y1, .03), (.70, y1, .10), (.40, y1 - .11, .20), (.006, y1 - .13, .02)])
    leaf("paint", move(slab(q, .012), (0, 0, z - .012)))
    for a, c in (((.03, y0 + .025), (.955, y0 + .025)), ((.955, y0 + .02), (.955, y1 - .03)), ((.03, y0 + .30), (.955, y0 + .30))):
        leaf("paint", beam((*a, z - .018), (*c, z - .018), .036, .020, .004))
    leaf("rubber", box((.012, y1 - y0 - .14, .030), .003, 1, (.004, (y0 + y1) / 2 - .065, z - .008)))
    for y in (1.14, 1.50):
        leaf("steel", rod((.996, y - .03, -4.118), (.996, y + .03, -4.118), .011, 10))
        leaf("steel", box((.090, .034, .010), .002, 1, (.950, y, z - .032)))
    leaf("steel", pipe([(.10, 1.40, z - .012), (.10, 1.405, z - .050), (.10, 1.33, z - .056), (.10, 1.265, z - .050), (.10, 1.26, z - .012)], .008, 8, .02))
    for k in range(3):
        leaf("tape_red" if k % 2 == 0 else "tape_white", move(slab([(-.140, 0), (.140, 0), (.140, .050), (-.140, .050)], .0006), (.20 + .285 * k, 1.170, z - .0125), BACK))


def warning_lamps(b):
    """Amber lamps that blink with the hazard lights: they turn with the turn lamps, not with the blue beacon."""
    m = b.model
    y = b.at(0, 3.10, plan_view, (0, 1, 0))[0][1]
    N = m.node("roof_unit", (0, y, 3.10))
    m.add(N, "plastic", *box((1.10, .030, .150), .010, 1, (0, y + .035, 3.10)))
    for s in (1, -1):
        m.add(N, "plastic", *box((.050, .050, .100), .008, 1, (s * .42, y + .008, 3.10)))
        x = s * .40
        m.add(N, "gloss_black", *move(lathe([(.066, .030), (.066, 0), (0, 0)], 20, 40), (x, y + .050, 3.10), spin("z", 90)))
        m.add(N, "lamp_turn_l" if s > 0 else "lamp_turn_r", *move(lathe([(0, .125), (.030, .120), (.050, .100), (.058, .060), (.060, .030)], 22, 60), (x, y + .050, 3.10), spin("z", 90)))
    m.add(N, "sign_yellow", *box((.46, .070, .110), .012, 1, (0, y + .085, 3.10)))


# ---------------------------------------------------------------- fire engine
BAYS = ((1.880, .640), (.520, -.960), (-1.080, -2.320), (-2.440, -3.960))


def lockers(b):
    m, add, both = adders(b)
    h, z0, z1, zr, r = 1.095, 2.030, -4.095, b.design.HUB_R, .505
    # lower side with the arch cut out
    a = np.radians(np.linspace(178, 2, 25))
    yb = lambda g: b.design.HUB_Y + r * np.sin(g)
    arch = [(zr + r * np.cos(g), yb(g)) for g in a if yb(g) > .43]
    low = [(z1, 1.045), (z1, .560), (-3.55, .430)] + arch + [(z0, .430), (z0, 1.045)]
    both("paint", move(slab([(-z, y) for z, y in low], .020, .004, 1), (h - .020, 0, 0), spin("y", 90)))
    way = np.array([(h - .004, y, z) for z, y in arch])
    both("frame", sweep_line(way, [(-.012, -.010), (.012, -.010), (.012, .006), (-.012, .006)], up=(1, 0, 0), sharp=40))
    for zz in (.62, -.50, 1.55):
        both("frame", brick((.0014, .46, .005), .0004, (h, .70, zz)))
        both("steel", box((.010, .040, .080), .003, 1, (h + .0001, .900, zz + .14)))
    # uprights between the bays, sill, head beam
    edges = [z0] + [q for bay in BAYS for q in bay] + [z1]
    for za, zb in zip(edges[::2], edges[1::2]):
        both("paint", box((.070, 1.640, za - zb), .008, 1, (h - .035, 1.835, (za + zb) / 2)))
    both("paint", box((.080, .200, z0 - z1), .020, 2, (h - .040, 2.710, (z0 + z1) / 2)))
    both("alu", box((.090, .030, z0 - z1), .006, 1, (h - .047, 1.052, (z0 + z1) / 2)))
    add("paint", box((2.10, 1.900, .040), .015, 1, (0, 1.860, z0 - .020)))
    add("frame", box((2.00, .150, z0 - z1 - .1), .010, 1, (0, .940, (z0 + z1) / 2)))
    both("frame", box((.070, .040, z0 - z1), .006, 1, (.420, .866, (z0 + z1) / 2)))
    for za, zb in BAYS:
        both("alu", ridged(za, zb, 1.068, 2.560, h - .022))
        both("frame", box((.020, .055, za - zb), .004, 1, (h - .018, 2.588, (za + zb) / 2)))
        both("steel", box((.022, .050, za - zb - .02), .006, 1, (h - .018, 1.094, (za + zb) / 2)))
        both("steel", rod((h + .000, 1.150, (za + zb) / 2 + .16), (h + .000, 1.150, (za + zb) / 2 - .16), .0110, 10))
        for q in (.14, -.14):
            both("steel", rod((h - .024, 1.150, (za + zb) / 2 + q), (h, 1.150, (za + zb) / 2 + q), .008, 8))
        both("lamp_cabin", box((.014, .014, za - zb - .20), .004, 1, (h - .010, 2.618, (za + zb) / 2)))
    # white band with the brigade's name, reflecting line, marks
    x = h + .0004
    both("tape_white", side_plate([(z0 - .02, 2.660), (z1 + .02, 2.660), (z1 + .02, 2.675), (z0 - .02, 2.675)], x))
    both("tape_white", side_plate([(z0 - .02, .960), (z1 + .02, .960), (z1 + .02, 1.020), (z0 - .02, 1.020)], x))
    for s, side in ((1, "left"), (-1, "right")):
        sticker(b, "bombeiros", (s * (x + .0012), 2.742, -.700), .92, side, "sticker")
        sticker(b, "193", (s * (x + .0012), .690, 1.180), .44, side, "sticker")
        sticker(b, "193", (s * (x + .0012), .760, -3.150), .40, side, "sticker")
    on_door(b, "flame", 3.500, 1.200, .27, "sticker")
    side_lamps(b, h + .0005, .925, (1.80, -.40, -2.60, -3.90))
    # wings under the body, behind the wheels, and the tank under the floor
    add("steel", box((1.40, .30, 1.30), .05, 1, (0, .52, .30)))
    m.node("exhaust_1", (-1.00, .36, 1.20))
    add("steel", pipe([(-.40, .50, 2.2), (-.44, .42, 1.6), (-.70, .37, 1.3), (-1.00, .36, 1.20)], .040, 12, .08))


def dial(at, r, turn):
    ring_ = lathe([(r * .86, .010), (r * .90, .018), (r * 1.02, .014), (r, 0)], 24, 40)
    fix = turn @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])
    parts = [("chrome", move(ring_, at, fix)), ("tape_white", move(lathe([(0, .009), (r * .88, .009)], 24, 40), at, fix))]
    parts.append(("gloss_black", move(slab([(-.002, -r * .15), (.002, -r * .15), (.001, r * .68), (-.001, r * .68)], .001), np.array(at) + turn @ np.array([0, 0, .011]), turn @ spin("z", 60))))
    return parts


def rear_locker(b):
    """The rear wall, the pump's panel behind two leaves, the ladder to the roof."""
    m, add, both = adders(b)
    z, w, y0, y1 = -4.095, .640, 1.070, 2.520
    both("paint", box((1.090 - w, 1.900, .040), .010, 1, ((1.090 + w) / 2, 1.860, z)))
    add("paint", box((2 * w - .003, 2.810 - y1, .040), .006, 1, (0, (2.810 + y1) / 2, z)))
    add("paint", box((2 * w - .003, .170, .040), .006, 1, (0, .980, z)))
    # the hollow
    both("sheet", box((.014, y1 - y0, .62), .003, 1, (w + .004, (y0 + y1) / 2, z + .310)))
    for y in (y0 - .006, y1 + .006):
        add("sheet", box((2 * w, .014, .62), .003, 1, (0, y, z + .310)))
    add("alu", box((2 * w, y1 - y0, .016), .003, 1, (0, (y0 + y1) / 2, z + .600)))
    add("lamp_cabin", box((.60, .014, .030), .004, 1, (0, y1 - .012, z + .10)))
    face = z + .592
    for k, (x, y, r) in enumerate(((-.40, 2.300, .070), (-.20, 2.300, .070), (.02, 2.300, .052), (.17, 2.300, .052), (.32, 2.300, .052), (.47, 2.300, .052))):
        for mat, q in dial((x, y, face), r, BACK):
            add(mat, q)
    for x in (-.42, -.14, .14, .42):   # valves with hand wheels over the outlets
        a = np.linspace(0, 2 * np.pi, 25)
        line = np.column_stack([.060 * np.cos(a), .060 * np.sin(a), np.zeros(25)])
        line[-1] = line[0]
        add("hose_red", move(sweep_line(line, ring(.008, 7), up=(0, 0, 1), sharp=80), (x, 2.050, face - .070)))
        for g in (0, 60, 120):
            c, s = .058 * np.cos(np.radians(g)), .058 * np.sin(np.radians(g))
            add("hose_red", rod((x - c, 2.050 - s, face - .070), (x + c, 2.050 + s, face - .070), .005, 6))
        add("steel", rod((x, 2.050, face), (x, 2.050, face - .078), .010, 8))
        add("chrome", rod((x, 1.830, face), (x, 1.800, face - .110), .044, 20, .040))
        add("steel", rod((x, 1.802, face - .100), (x, 1.794, face - .135), .052, 8))
    for k in range(5):
        add("plastic", box((.040, .024, .012), .004, 1, (-.44 + .075 * k, 2.180, face - .004)))
        add("lamp_turn_none" if k % 2 else "lamp_brake_none", box((.018, .012, .008), .003, 1, (-.44 + .075 * k, 2.180, face - .012)))
    # rolled hoses on the floor
    for x, mat in ((-.40, "hose_cloth"), (0.0, "hose_red"), (.40, "hose_cloth")):
        for k in range(6):
            r = .040 + .024 * k
            add(mat, move(lathe([(r, .032), (r + .020, .036), (r + .022, 0), (r + .020, -.036), (r, -.032)], 26, 50), (x, y0 + .170, z + .120), spin("y", 90)))
        add("chrome", move(lathe([(0, .045), (.034, .045), (.038, .036), (.038, -.036), (.034, -.045), (0, -.045)], 20, 40), (x, y0 + .170, z + .120), spin("y", 90)))
    # leaves
    zl = z - .024
    for s, nd in ((1, "cargo_l"), (-1, "cargo_r")):
        m.node(nd, (s * (w + .006), 1.800, zl - .014))
    leaf = lambda mat, q: m.both("cargo_l", mat, *q)
    mid, hh, ww = (y0 + y1) / 2, y1 - y0 - .010, w - .008
    leaf("paint", box((ww, hh, .030), .010, 2, (ww / 2 + .002, mid, zl)))
    leaf("sheet", box((ww - .05, hh - .05, .006), .002, 1, (ww / 2 + .002, mid, zl + .017)))
    leaf("rubber", box((.010, hh, .030), .003, 1, (.004, mid, zl + .004)))
    for y in (1.24, 1.80, 2.36):
        leaf("steel", rod((w + .006, y - .035, zl - .014), (w + .006, y + .035, zl - .014), .010, 10))
        leaf("steel", box((.090, .036, .008), .002, 1, (w - .040, y, zl - .018)))
        both("steel", box((.050, .036, .008), .002, 1, (w + .036, y, z - .023)))
    leaf("gloss_black", move(slab(rounded(.075, .160, .015), .010, .003, 1), (.085, 1.560, zl - .014), BACK))
    leaf("chrome", box((.022, .110, .014), .005, 1, (.085, 1.560, zl - .032)))
    for k, (ya, tint) in enumerate(((1.130, "sign_yellow"),)):
        for s, nd in ((1, "cargo_l"), (-1, "cargo_r")):
            for j in (0, 1):
                q = quad((s * (.160 + .300 * j), ya, zl - .0168), (-1, 0, 0), (0, 1, 0), .290, sticker_box("hazard"), .080)
                m.add(nd, tint, *q)
    sticker(b, "flame", (.33, 2.060, zl - .0168), .30, "rear", "sticker", "cargo_l")
    sticker(b, "flame", (-.33, 2.060, zl - .0168), .30, "rear", "sticker", "cargo_r")
    sticker(b, "bombeiros", (0, 2.660, z - .0215), 1.10, "rear", "sticker")
    # ladder on the left, rail on the right
    for x in (.740, 1.010):
        add("alu", pipe([(x, .900, z - .015), (x, .930, z - .080), (x, 1.0, z - .085), (x, 2.700, z - .085), (x, 2.900, z - .075), (x, 2.950, z - .02), (x, 2.955, z + .10)], .015, 9, .06))
    for y in np.arange(1.02, 2.75, .285):
        add("alu", rod((.740, y, z - .085), (1.010, y, z - .085), .0125, 8))
    add("sign_yellow", pipe([(-.86, 1.10, z - .015), (-.86, 1.13, z - .070), (-.86, 1.20, z - .075), (-.86, 1.90, z - .075), (-.86, 1.97, z - .070), (-.86, 2.00, z - .015)], .015, 9, .05))
    both("lamp_tail", move(slab(rounded(.070, .070, .012), .014, .004, 1), (.880, 2.760, z - .018), BACK))
    both("lamp_brake", move(slab(rounded(.070, .070, .012), .014, .004, 1), (.790, 2.760, z - .018), BACK))


def roof_deck(b):
    m, add, both = adders(b)
    z0, z1, y = 2.030, -4.095, 2.810
    add("alu", box((2.05, .016, z0 - z1 - .04), .004, 1, (0, y - .012, (z0 + z1) / 2)))
    both("paint", box((.040, .090, z0 - z1), .012, 1, (1.070, y + .030, (z0 + z1) / 2)))
    add("paint", box((2.14, .090, .040), .012, 1, (0, y + .030, z0 - .020)))
    # the ladder on its rack
    for x in (.300, .720):
        add("alu", box((.028, .075, 5.10), .006, 1, (x, 3.0625, -1.050)))
    for z in np.arange(1.40, -3.55, -.30):
        add("alu", rod((.300, 3.060, z), (.720, 3.060, z), .0140, 8))
    for z in (1.20, -1.05, -3.30):
        add("steel", box((.60, .030, .050), .006, 1, (.510, 3.005, z)))
        for x in (.24, .78):
            add("steel", box((.026, .200, .050), .005, 1, (x, 2.905, z)))
    # suction hoses, locker, monitor
    for x in (-.02, .13):
        add("rubber", rod((x, 2.905, -.10), (x, 2.905, -3.70), .056, 14))
        for z in (-.10, -3.70):
            add("steel", rod((x, 2.905, z - .05), (x, 2.905, z + .05), .066, 14))
    add("paint", box((.66, .200, 2.30), .020, 2, (-.62, 2.910, -2.500)))
    add("alu", box((.68, .020, 2.32), .006, 1, (-.62, 3.012, -2.500)))
    for z in (-1.70, -3.30):
        add("steel", box((.012, .050, .080), .003, 1, (-.282, 2.960, z)))
    add("hose_red", rod((-.50, y, .95), (-.50, 2.930, .95), .058, 16))
    add("hose_red", rod((-.50, 2.930, .95), (-.50, 2.965, .95), .078, 16))
    add("hose_red", rod((-.50, 2.990, .82), (-.50, 3.030, 1.42), .040, 16, .030))
    add("chrome", rod((-.50, 3.030, 1.42), (-.50, 3.042, 1.58), .034, 16, .040))
    add("steel", pipe([(-.62, 2.98, .84), (-.66, 3.00, .60), (-.50, 3.01, .52), (-.34, 3.00, .60), (-.38, 2.98, .84)], .011, 8, .04))


def light_bar(b):
    """Blue beacons: the bar over the cab and two lamps at the rear corners."""
    m = b.model
    y = b.at(0, 3.24, plan_view, (0, 1, 0))[0][1]
    N = m.node("roof_unit", (0, y, 3.240))
    add = lambda mat, q: m.add(N, mat, *q)
    add("plastic", box((1.56, .034, .260), .014, 2, (0, y + .052, 3.240)))
    for s in (1, -1):
        add("plastic", box((.060, .060, .160), .010, 1, (s * .56, y + .010, 3.240)))
        rows = []
        for x, k in ((.200, .92), (.215, 1.0), (.700, 1.0), (.760, .90), (.782, .60)):
            q = outline([(-.125 * k, 0, .012), (.125 * k, 0, .012), (.112 * k, .085 * k, .035), (-.112 * k, .085 * k, .035)])
            rows.append(np.column_stack([np.full(len(q), s * x), q[:, 1] + y + .069, q[:, 0] + 3.240]))
        add("lamp_beacon", loft(rows, sharp=50))
        add("gloss_black", move(lathe([(.062, .020), (.062, 0), (0, 0)], 18, 40), (s * .97, 2.860, -3.960), spin("z", 90)))
        add("lamp_beacon", move(lathe([(0, .125), (.030, .120), (.048, .100), (.056, .060), (.058, .020)], 22, 60), (s * .97, 2.860, -3.960), spin("z", 90)))
    add("tape_white", box((.40, .080, .230), .014, 2, (0, y + .108, 3.240)))
    m.add("vehicle", "gloss_black", *move(lathe([(0, .16), (.030, .155), (.050, .12), (.075, .02), (.078, 0)], 20, 40), (.52, y + .062, 3.545), spin("y", -90)))
