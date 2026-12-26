"""Pieces of bodywork that buses and coaches share, laid on a Hull."""
import numpy as np
import shapely
from shapely import affinity
from scipy.spatial import cKDTree
import bus_parts as B
import coachwork as C
from cabin import picture
from forms import aim, box, brick, lathe, loft, move, rod, rounded, slab, spin
from panel import join
from signs import MARKS, W as SHEET, WHITE
from skin import unit


def wrap(g, h):
    """Regions of the right side (s below zero) moved one turn on, so that they join the tail."""
    return affinity.translate(g, 2 * h.half, 0)


def tinted(material, colour):
    """A name for a contract material in a colour of its own."""
    name = material + "_" + "_".join(f"{c:.3f}" for c in colour)
    B.MAP[name] = (material, tuple(colour))
    return name


def white(p):
    return np.tile(WHITE, (len(p), 1))


def paint_all(m, h, node, whole, zones, r=.003, hem=.018, gap=.0015):
    """One plate of several colours, which share the plate's rolled edge. zones: (material, region, colour or None for the paint)."""
    r = 0.0 if C.COARSE else r
    core = whole.buffer(-gap - r, quad_segs=4)
    names = [mat if colour is None else tinted(mat, colour) for mat, _, colour in zones]
    left = core
    for name, (mat, zone, colour) in list(zip(names, zones))[1:]:
        part = left.intersection(zone.buffer(gap + r + .001))
        left = left.difference(zone.buffer(gap + r + .001))
        p, n, t = h.sheet(part, 0.0)
        m.add(node, name, p, n, t, white(p))
    m.add(node, names[0], *h.sheet(left, 0.0))
    ang = np.radians(np.linspace(0, 90, 3)) if r else [0.0]
    p, n, t = h.walls(core, [(r * np.sin(a), -r + r * np.cos(a)) for a in ang] + [(r, -hem)])
    q = np.concatenate(list(h.rings(core)))
    pts = shapely.points(q[cKDTree(h.place(q[:, 0], q[:, 1])).query(p[t].mean(1))[1]])
    where = np.zeros(len(t), int)
    for k in range(len(zones) - 1, 0, -1):
        where[shapely.distance(zones[k][1], pts) < gap + r + .002] = k
    for k, name in enumerate(names):
        m.add(node, name, p, n, t[where == k], white(p) if k else None)


def pane(m, h, node, region, glass, frit=.045, off=-.001, thick=.006, inner=True):
    """A bonded pane: clear in the middle, a black border printed on it."""
    clear, edge = region.buffer(-.0025 - frit, quad_segs=5), region.buffer(-.0045, quad_segs=5)
    m.add(node, glass, *h.sheet(clear, off))
    m.add(node, "gloss_black", *h.sheet(edge.difference(clear), off))
    m.add(node, "gloss_black", *h.walls(edge, [(0, off), (.002, off - .002), (.002, off - thick)]))
    if inner:
        m.add(node, "gloss_black", *h.sheet(edge.difference(clear), off - thick, flip=True))


def badge(size):
    """The mark of the invented maker Tuiuiú: a stork in flight, long beak ahead and wing thrown back. size: from beak to feet."""
    body = [(1.00, -.02), (.62, .05), (.50, .115), (.36, .09), (.20, .045), (.04, .10), (-.14, .27), (-.46, .44), (-.40, .30), (-.60, .33), (-.44, .19), (-.62, .19), (-.34, .04), (-.62, .01), (-1.00, -.045), (-.60, -.045), (-.22, -.09), (.10, -.10), (.34, -.045), (.50, .01), (.62, -.005)]
    return slab(np.array(body) * size / 2, .005, .0015, 1, 20)


def stickers(m, h, name, s, v, wide, colour=(1, 1, 1), inside=None, node="vehicle", off=.0015):
    """A mark of the shared livery picture laid on the hull. frota:2047 writes a number with its figures. inside: so far in from the hull, read from the cabin."""
    was, m.tag = m.tag, "stickers"
    kind, _, figures = name.partition(":")
    x, y, w, high = MARKS[kind]
    boxes = [(x + 6 + (w - 12) / 10 * int(f), (w - 12) / 10) for f in figures] if figures else [(x, w)]
    total = sum(b[1] for b in boxes)
    tall = wide * high / total
    way = -1 if inside is not None else 1
    material = tinted("livery", colour)
    start = -wide / 2
    for bx, bw in boxes:
        part = wide * bw / total
        cells = max(1, int(np.ceil(part / .12)))
        a, b = np.meshgrid(np.linspace(0, 1, cells + 1), [0.0, 1.0])
        a, b = a.ravel(), b.ravel()
        ss, vv = np.full(len(a), 0.0) + s + way * (start + a * part), v + (.5 - b) * tall
        n = h.normal(ss, vv)
        p = h.place(ss, vv) + n * (off if inside is None else -inside - off)
        i = np.arange(cells)
        t = np.concatenate([np.stack([i, i + cells + 1, i + cells + 2], 1), np.stack([i, i + cells + 2, i + 1], 1)])
        m.add(node, material, p, n * way, t, np.column_stack([(bx + a * bw) / SHEET, (y + b * high) / SHEET]))
        start += part
    m.tag = was


# ---------------------------------------------------------------- inside
def inner_plate(h, region, off, thick, r=.006):
    """A plate that lies on the lining, seen from the cabin."""
    core = region.buffer(-r)
    steps = [(r * np.sin(a), off - thick + r - r * np.cos(a)) for a in np.radians(np.linspace(0, 90, 2 if C.COARSE else 3))] + [(r, off)]
    p, n, t = h.walls(core, steps)
    x0, y0, x1, y1 = region.bounds
    c = h.at((x0 + x1) / 2, (y0 + y1) / 2, off)
    if ((p - c) * n).sum() < 0:
        n, t = -n, t[:, ::-1]
    return join([h.sheet(core, off - thick, flip=True), (p, n, t)])


def outline_in(h, y, off, z0=None, z1=None):
    """The cabin's outline in plan at a height, as a polygon in (x, z)."""
    s = np.linspace(-h.half, h.half, 401)[:-1]
    g = shapely.Polygon(h.at(s, np.full(400, y), off)[:, [0, 2]]).buffer(0)
    return g if z0 is None else g.intersection(shapely.box(-3, z0, 3, z1))


def turned(p, n, t, want):
    """Triangles made to agree with the normal wanted."""
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) @ np.asarray(want, float)
    return p, n, np.where((f > 0)[:, None], t, t[:, ::-1])


def flat_face(m, material, region, lay, want, cell=.6):
    q, t = B.flat(region, cell if not C.COARSE else 3.0)
    p = lay(q)
    m.add("vehicle", material, *turned(p, np.tile(np.asarray(want, float), (len(p), 1)), t, want))


def floor_plate(m, region, y, material="floor_grey", down=False):
    flat_face(m, material, region, lambda q: np.column_stack([q[:, 0], np.full(len(q), y), q[:, 1]]), (0, -1 if down else 1, 0))


def side_wall(m, material, points, x, sign, cell=.6):
    """A flat face across x. points: (z, y)."""
    flat_face(m, material, shapely.Polygon(points).buffer(0), lambda q: np.column_stack([np.full(len(q), x), q[:, 1], q[:, 0]]), (sign, 0, 0), cell)


def loop_face(m, material, points, z, sign):
    """A flat face across z. points: (x, y)."""
    flat_face(m, material, shapely.Polygon(points).buffer(0), lambda q: np.column_stack([q, np.full(len(q), z)]), (0, 0, sign))


def riser(m, z, y0, y1, x0=-1.21, x1=1.21, material="wall_dark", face=1):
    loop_face(m, material, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, face)


def open_strip(rows, sharp, want):
    """A folded sheet through rows of points, its face turned to the way wanted."""
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=sharp)
    return (p, n, t) if (n @ np.asarray(want, float)).mean() > 0 else (p, -n, t[:, ::-1])


def wheel_boxes(m, h, places, outer=1.205, sides=(1, -1), cover=True):
    """Covers in the cabin and dark wells around the wheels. places: (z, y of the hub, radius, floor, inner x)."""
    n = 18 if not C.COARSE else 9
    def arch(z, y, r, low):
        a = np.linspace(np.pi, 0, n)
        q = np.column_stack([z + r * np.cos(a), y + r * np.sin(a)])
        q = q[q[:, 1] > low]
        return np.concatenate([[(q[0, 0], low)], q, [(q[-1, 0], low)]])
    for s in sides:
        for z, y, r, low, inner in places:
            q = arch(z, y, r, low if cover else .26)
            lay = lambda x, d, q: np.column_stack([np.full(len(q), s * x), q[:, 1] - d, q[:, 0]])
            c = np.array([s * (outer + inner) / 2, (y + low) / 2, z])
            if cover:
                p, nn, t = loft([lay(outer, 0, q), lay(inner + .02, 0, q), lay(inner + .006, .006, q), lay(inner, .02, q)], closed_across=False, caps=False, sharp=40)
                m.add("vehicle", "wall_dark", *((p, nn, t) if ((p - c) * nn).sum() > 0 else (p, -nn, t[:, ::-1])))
                side_wall(m, "wall_dark", q - np.where(q[:, 1:] > low, [0, .02], 0), s * inner, -s)
            q = arch(z, y, r - .02, .26)
            a, b = inner + .015, h.half_w - .030
            p, nn, t = loft([lay(x, 0, q) for x in (a, b)], closed_across=False, caps=False, sharp=40)
            m.add("vehicle", "under_black", *((p, nn, t) if ((p - [0, y, z]) * nn)[:, 1:].sum() < 0 else (p, -nn, t[:, ::-1])))
            side_wall(m, "under_black", q, s * a, s)


def engine_room(m, h, way, X, z0, ys, zs):
    """The opening of the tail's lid and the dark room behind it. ys: floor, step, top; zs: how deep it goes below and above the step."""
    m.add("vehicle", "under_black", *h.reveal(way, -.004, -.060, 0))
    m.add("vehicle", "rubber", *h.walls(way.buffer(-.012), [(.010, -.026), (.002, -.020), (-.006, -.026), (-.006, -.040), (.010, -.044)], flip=True))
    (y0, y1, y2), (za, zb) = ys, zs
    quads = [[(s * X, y0, z0), (s * X, y0, za), (s * X, y1, za), (s * X, y1, z0)] for s in (1, -1)] + [[(s * X, y1, z0), (s * X, y1, zb), (s * X, y2, zb), (s * X, y2, z0)] for s in (1, -1)]
    quads += [[(-X, a, z), (X, a, z), (X, b, w), (-X, b, w)] for a, z, b, w in ((y0, za, y1, za), (y1, zb, y2, zb), (y1, za, y1, zb), (y2, zb, y2, z0), (y0, z0, y0, za))]
    inward(m, quads, (0, (y0 + y2) / 2, (z0 + zb) / 2))
    around = C.rect(h.sx(X, True), h.sx(-X, True), y0, y2)
    m.add("vehicle", "under_black", *h.sheet(around.difference(way), -.060, flip=True))


def inward(m, quads, middle, material="under_black"):
    """Flat faces that look at a middle: the walls of a room."""
    for q in np.array(quads, float):
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        q, n = (q, n) if (np.array(middle) - q.mean(0)) @ n > 0 else (q[::-1], -n)
        m.add("vehicle", material, q, np.tile(n, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]))


def lid_inside(m, h, node, xs, vs, wide):
    """Stiffeners on the inner side of a lid in the tail."""
    for x in xs:
        s, v = np.full(7, h.sx(x, True)), np.linspace(vs[0] - .02, vs[1] + .02, 7)
        m.add(node, "steel_grey", *B.bar(h.at(s, v, -.024), -h.normal(s, v), .060, .022))
    for v in vs:
        s, v = np.linspace(h.sx(wide, True), h.sx(-wide, True), 9), np.full(9, v)
        m.add(node, "steel_grey", *B.bar(h.at(s, v, -.024), -h.normal(s, v), .045, .020))


def lid_pull(m, h, node, v, s=None):
    s = h.half if s is None else s
    at, n = h.at(s, v, .001), h.normal(s, v)
    m.add(node, "gloss_black", *move(slab(rounded(.20, .050, .018), .010, .004, 2), at, aim(n)))
    m.add(node, "chrome", *move(slab(rounded(.085, .018, .006), .004, .0015, 1), at + n * .010, aim(n)))


def driver_place(m, h, hip, cab, low, xs=(-.60, -.56, -.35, -.05, .12, .22, .40, .62, .84, 1.00, 1.10, 1.150)):
    """Steering wheel, dash with its instruments, screen and switches, pedals and the console along the wall. cab, low: the floors before the driver and at the door."""
    hip = np.array(hip, float)
    dx, dy, dz = hip - (.62, .975, 4.95)
    fine = not C.COARSE
    B.steering_wheel(m, hip)
    # the dash: a shelf along the screen, deep before the driver and shallow at the door
    rows = []
    for x in xs:
        zf = h.at(h.sx(x), 1.04 + dy, -.065)[2] - .012
        k = C.ease((x - dx + .02) / .24)  # 0 at the door's side, 1 before the driver
        face = min(5.86 + dz - .235 * k + .10 * max(0, x - .9), zf - .10)
        top = 1.005 + dy + .085 * k
        rows.append([(x, top - .05, zf), (x, top - .012, zf - .03), (x, top, zf - .07), (x, top + .006 * k, (zf + face) / 2), (x, top + .004 * k, face + .045), (x, top - .010, face + .010), (x, top - .045, face), (x, top - .19, face + .025), (x, top - .27, face + .085), (x, top - .30, face + .115), (x, cab if x > .15 else low, face + .14)])
    rows = np.array(rows)
    m.add("vehicle", "dash_grey", *open_strip(rows, 38, (0, 1, -1)))
    for r, s in ((rows[0], -1), (rows[-1], 1)):
        side_wall(m, "dash_grey", np.concatenate([r[:, [2, 1]], [(r[0, 2], r[-1, 1])]]), r[0, 0], s)
    # instruments in their hood
    c, turn = hip + [0, .195, .785], aim((0, .52, -.86))
    w, hh = .315, .118
    hood = [np.column_stack([q, np.full(len(q), z)]) @ turn.T + c for z, q in ((z, rounded(w * k + .02 * (k > 1), hh * k + .02 * (k > 1), .032)) for z, k in ((.018, 1.0), (.030, 1.02), (.028, 1.09), (-.02, 1.12), (-.09, 1.06), (-.16, .9)))]
    m.add("vehicle", "plastic", *loft(hood[::-1], caps=False, sharp=50))
    inner = [np.column_stack([q, np.full(len(q), z)]) @ turn.T + c for q, z in ((rounded(w, hh, .032), .018), (rounded(w - .006, hh - .006, .030), -.001))]
    p, n, t = loft(inner, caps=False, sharp=50)
    m.add("vehicle", "plastic", *((p, n, t) if ((p - c) * n).sum() < 0 else (p, -n, t[:, ::-1])))
    B.instruments(m, c, turn, (w - .004, hh - .004))
    # screen on the right of the wheel, turned to the driver
    at = hip + [-.355, .230, .750]
    turn = aim(hip + [0, .645, -.09] - at)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.262, .160, .012), .012, .003, 1), at - turn[:, 2] * .0115, turn))
    picture(m, "vehicle", "screen", at + turn[:, 2] * .0008, turn, (.248, .144), (0, 0, 1, 1), .006)
    m.add("vehicle", "plastic", *rod(at - [0, .10, -.05], at - [0, .0, -.012], .018, 10))
    # switches in two banks, vents
    for x0 in (.40, .80):
        for k in range(5):
            m.add("vehicle", "gloss_black" if k % 2 else "plastic", *move(brick((.030, .042, .012), .003), (x0 + dx - .06 + .034 * k, 1.005 + dy, 5.626 + dz), spin("x", 4)))
    for x in (.24, 1.02):
        a = np.array([x + dx, .985 + dy, 5.630 + dz])
        m.add("vehicle", "gloss_black", *move(lathe([(.050, .010), (.056, .012), (.060, .004), (.060, -.03)], 22 if fine else 8, 40), a, B.to((0, .1, -1))))
        for k in (-.024, -.008, .008, .024):
            m.add("vehicle", "plastic", *brick((.09 - abs(k), .003, .016), .001, a + [0, k, -.004]))
    # pedals, foot rest
    x, tilt = hip[0], spin("x", 38)
    for px, wide, long in ((x - .150, .075, .26), (x - .030, .095, .20)):
        a = np.array((px, cab + .13, 5.52 + dz))
        m.add("vehicle", "metal_dark", *move(box((wide, long, .014), .004, 1), a, tilt))
        for k in np.linspace(-.4, .4, 7 if fine else 2):
            m.add("vehicle", "rubber", *move(brick((wide * .86, .010, .006), .002), a + tilt @ np.array([0, long * k, -.0095]), tilt))
    m.add("vehicle", "rubber", *move(box((.10, .24, .03), .006, 1), (x + .17, cab + .115, 5.53 + dz), tilt))
    # console along the wall: door buttons, parking brake, tray
    rows = [[(1.005, cab, z + dz), (1.000, y - .03 + dy, z + dz), (1.012, y + dy, z + dz), (1.20, y + .012 + dy, z + dz), (1.20, cab, z + dz)] for z, y in ((4.42, .92), (4.45, .955), (5.20, .975), (5.55, 1.06), (5.66, 1.07))]
    m.add("vehicle", "dash_grey", *loft(rows, sharp=35))
    up = B.to((0, 1, 0))
    for k, colour in enumerate(("lamp_brake_none", "lamp_brake_none", "pole", "lamp_blue_none")):
        m.add("vehicle", colour, *move(lathe([(0, .012), (.013, .011), (.016, .004), (.016, -.002)], 16 if fine else 6, 40), (1.075 + .05 * (k % 2), .975 + dy + .004 * (k // 2), 5.02 + dz + .07 * (k // 2)), up))
    m.add("vehicle", "plastic", *move(lathe([(0, .055), (.020, .052), (.024, .040), (.014, .026), (.012, 0)], 18 if fine else 7, 50), (1.10, .970 + dy, 4.84 + dz), up))
    m.add("vehicle", "chrome", *move(lathe([(.026, .004), (.032, 0)], 18, 50), (1.10, .970 + dy, 4.84 + dz), up))
