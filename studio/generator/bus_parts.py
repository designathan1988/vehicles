"""What every bus and coach is made of besides its hull: wheels, seats, driver's place, lamps, mirrors, wipers, signs, engine, poles."""
import mapbox_earcut as earcut
import numpy as np
import shapely
import coachwork as C
from cabin import cushion_block, picture, stitch
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from materials import MAP
from model import facing, smooth
from outside_parts import emblem
from panel import join
from skin import unit

for name, real, colour in (("pole", "gloss_black", (.80, .50, .012)), ("seat_shell", "plastic", (.060, .066, .078)), ("floor_grey", "plastic", (.115, .118, .125)), ("floor_edge", "plastic", (.78, .52, .02)), ("wall_light", "plastic", (.44, .45, .45)), ("wall_dark", "plastic", (.085, .090, .10)),
                           ("dash_grey", "plastic", (.034, .035, .038)), ("under_black", "plastic", (.014, .014, .015)), ("engine_red", "metal", (.22, .045, .03)), ("stop_red", "plastic", (.62, .02, .015)), ("grip_grey", "rubber", (.05, .05, .055)), ("reader_blue", "plastic", (.03, .16, .42)),
                           ("steel_grey", "metal", (.30, .31, .32)), ("ceiling", "plastic", (.60, .60, .59)), ("alu", "metal", (.62, .63, .64)), ("white_part", "plastic", (.70, .70, .69))):
    MAP.setdefault(name, (real, colour))

SPIN_X = np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])  # turns +Z to +X


def to(direction, up=(0, 1, 0)):
    """Turns the X axis of a lathe to a direction."""
    m = aim(direction, up if abs(unit(np.array(direction, float)) @ np.array(up, float)) < .95 else (0, 0, 1))
    return np.stack([m[:, 2], m[:, 0], m[:, 1]], 1)


def flat(region, cell=.05):
    """A flat region cut into cells: 2D points and triangles, counter-clockwise."""
    P, T, at = [], [], 0
    x0, y0, x1, y1 = region.bounds
    u, v = (np.linspace(a, b, max(2, int((b - a) / cell) + 2)) for a, b in ((x0, x1), (y0, y1)))
    a, b = (k.ravel() for k in np.meshgrid(np.arange(len(u) - 1), np.arange(len(v) - 1), indexing="ij"))
    for piece in shapely.intersection(region, shapely.box(u[a], v[b], u[a + 1], v[b + 1])):
        for q in C.polygons(piece):
            rings = [np.array(q.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in q.interiors]
            pts = np.concatenate(rings)
            t = earcut.triangulate_float64(pts, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int)
            if len(t):
                c = pts[t]
                area = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 1, 1] - c[:, 0, 1]) * (c[:, 2, 0] - c[:, 0, 0])
                P.append(pts), T.append(np.where((area > 0)[:, None], t, t[:, ::-1])[np.abs(area) > 1e-10] + at)
                at += len(pts)
    q, back = np.unique(np.round(np.concatenate(P), 6), axis=0, return_inverse=True)
    t = back.reshape(-1)[np.concatenate(T)]
    return q, t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]


def plate_of(region, thick, cell=.2, r=0.0):
    """A flat region given thickness from z = 0 to z = thick; holes welcome."""
    parts = []
    q, t = flat(region.buffer(-r) if r else region, cell)
    up = np.tile([0, 0, 1.0], (len(q), 1))
    parts += [(np.column_stack([q, np.full(len(q), thick)]), up, t)]
    q, t = flat(region, cell)
    parts += [(np.column_stack([q, np.zeros(len(q))]), -np.tile([0, 0, 1.0], (len(q), 1)), t[:, ::-1])]
    for poly in C.polygons(region):
        poly = shapely.geometry.polygon.orient(poly)
        for rg in [poly.exterior, *poly.interiors]:
            a = np.array(rg.coords)[:-1]
            d = unit(np.roll(a, -1, 0) - a)
            o1 = np.stack([d[:, 1], -d[:, 0]], 1)
            o0 = np.roll(o1, 1, 0)
            o = unit(o0 + o1)
            o = o / np.maximum((o * o1).sum(1, keepdims=True), .5)
            bend = (o0 * o1).sum(1) < .8
            n1, n0 = np.where(bend[:, None], o1, unit(o0 + o1)), np.where(bend[:, None], o0, unit(o0 + o1))
            m = len(a)
            i, j = np.arange(m), (np.arange(m) + 1) % m
            rows = [(0, 0, 0), (0, thick - r, 0)] + ([(r, thick, .7)] if r else [])
            for (i0, z0, k0), (i1, z1, k1) in zip(rows[:-1], rows[1:]):
                P = np.concatenate([np.column_stack([a - o * i0, np.full(m, z0)])] * 2 + [np.column_stack([a - o * i1, np.full(m, z1)])] * 2)
                lift = .7 if i1 else 0
                N = unit(np.concatenate([np.column_stack([n1, np.full(m, lift)]), np.column_stack([n0, np.full(m, lift)])] * 2))
                T = np.concatenate([np.stack([i, j + m, j + 3 * m], 1), np.stack([i, j + 3 * m, i + 2 * m], 1)])
                f = (facing(P, T) * N[T[:, 0]]).sum(1) < 0
                parts.append((P, N, np.where(f[:, None], T[:, ::-1], T)))
    return join(parts)


# ---------------------------------------------------------------- wheels
def wheel_disc(face, holes=10, hole_r=.0225, ring_r=.212, outer=.262, inner=.0, near=False):
    """The pressed face of a truck wheel: face(r) -> x. Returns the skin with its holes."""
    segs = 6 if near else 24
    region = shapely.Point(0, 0).buffer(outer, quad_segs=segs)
    if inner:
        region = region.difference(shapely.Point(0, 0).buffer(inner, quad_segs=segs))
    cuts = []
    if not near:
        for k in range(holes):
            a = 2 * np.pi * (k + .5) / holes
            hole = shapely.affinity.rotate(shapely.affinity.scale(shapely.Point(0, 0).buffer(hole_r, quad_segs=4), 1.0, 1.45), np.degrees(a), origin=(0, 0))
            cuts.append(shapely.affinity.translate(hole, ring_r * np.cos(a), ring_r * np.sin(a)))
        region = region.difference(shapely.union_all(cuts))
    q, t = flat(region, .10 if near else .030)
    r = np.hypot(q[:, 0], q[:, 1])
    p = np.column_stack([face(r), q[:, 0], q[:, 1]])
    p, n, t = smooth(p, t)
    if n[:, 0].mean() < 0:
        n, t = -n, t[:, ::-1]
    parts = [(p, n, t)]
    for c in cuts:  # the holes' walls
        a = np.array(c.exterior.coords)
        rows = [np.column_stack([face(np.hypot(a[:, 0], a[:, 1])) - d, a]) for d in (0, .014)]
        w = loft(rows, closed_across=False, caps=False, sharp=80)
        mid = rows[0].mean(0)
        flipped = ((w[0] - mid) * w[1]).sum() > 0
        parts.append((w[0], -w[1], w[2][:, ::-1]) if flipped else w)
    return join(parts)


def truck_wheel(spec, near=False):
    """spec: radius, width, twin distance. Outside looks to +X. Returns ({material: parts}, fixed parts)."""
    import wheels as W
    radius, width, twin = spec
    rim_r, h = .2915, width / 2 if not twin else (width - twin) / 2
    sides = 22 if near else 52
    out = {}
    def put(mat, part, uv=None):
        out.setdefault(mat, []).append((part[0], part[1], part[2], uv))
    middles = [twin / 2, -twin / 2] if twin else [0.0]
    for c in middles:
        seen = c == middles[0]  # the inner one of a pair hides behind its twin
        p, n, t, uv = W.tyre(radius, 2 * h, rim_r, sides if seen else sides // 2, 0 if near or not seen else 3, crown=.010)
        put("tyre", (p + [c, 0, 0], n, t), uv)
        lip = [(rim_r - .020, h * .30), (rim_r - .022, h * .62), (rim_r - .014, h * .78), (rim_r + .004, h * .82), (rim_r + .0085, h * .85), (rim_r + .0075, h * .90), (rim_r - .002, h * .895), (rim_r - .006, h * .80)][::-1]
        if seen:
            put("rim", move(lathe(lip, sides, 50), (c, 0, 0)))
        put("under_black", move(lathe([(rim_r - .020, h * .30), (rim_r - .024, -h * .6), (rim_r + .006, -h * .86)], sides // 2, 40), (c, 0, 0)))
    c = middles[0]
    many = 24 if near else 48
    if twin:  # the disc sits deep, the axle's hub comes out of it
        x0 = c + h * .05
        face = lambda r: x0 + np.interp(r, [0, .165, .180, .215, .262], [-.052, -.052, -.048, -.020, .022])
        put("rim", wheel_disc(face, near=near, ring_r=.222, hole_r=.018, outer=.2695, inner=.118))
        f = x0 - .052
        put("rim", lathe([(0, f + .150), (.060, f + .148), (.092, f + .138), (.100, f + .124), (.104, f + .030), (.118, f + .018), (.121, f - .01)], many, 35))
        for k in range(0 if near else 8):
            a = 2 * np.pi * k / 8
            put("steel_grey", rod((f + .140, .076 * np.cos(a), .076 * np.sin(a)), (f + .153, .076 * np.cos(a), .076 * np.sin(a)), .0075, 6))
    else:
        x0 = h * .30
        face = lambda r: x0 + np.interp(r, [0, .165, .178, .205, .240, .262], [.066, .066, .062, .040, .010, .002])
        put("rim", wheel_disc(face, near=near, outer=.2695, inner=.080))
        f = x0 + .066
        put("rim", lathe([(0, f + .050), (.045, f + .048), (.066, f + .040), (.074, f + .026), (.080, f + .004), (.083, f - .01)], many, 35))
    for k in range(10):
        a = 2 * np.pi * k / 10
        at = np.array([0, np.cos(a), np.sin(a)]) * .1425
        if not near:
            put("chrome", rod(at + [f - .002, 0, 0], at + [f + .026, 0, 0], .0150, 6, bevel=.003))
            put("chrome", rod(at + [f + .020, 0, 0], at + [f + .038, 0, 0], .0085, 8, bevel=.002))
            put("rim", rod(at + [f - .002, 0, 0], at + [f + .0045, 0, 0], .0190, 10))
    put("metal_dark", lathe([(.0, c - .06), (.17, c - .06), (.215, c - .075), (.222, c - .10), (.222, c - .25), (.0, c - .25)], 24 if near else 40, 30))  # the drum
    if not near:
        put("rubber", rod((f + .01, .245, 0), (f + .035, .200, 0), .005, 7))
    return out


# ---------------------------------------------------------------- seats
def slab_along(path, width, thick, r, inset=lambda k: 0.0, nx=1):
    """A cushion that follows a line in the side plane. path: (z, y) with the surface on its upper side; thick below it."""
    q = np.array(path, float)
    d = unit(np.gradient(q, axis=0))
    up = np.stack([d[:, 1], -d[:, 0]], 1)
    up = up if up[0, 1] > 0 or up[-1, 0] > 0 else -up
    rows = []
    way = np.linspace(0, 1, len(q))
    for k, (c, u, t) in enumerate(zip(q, up, way)):
        w = width - 2 * inset(t)
        a = np.array([(-w, -thick), (w, -thick), (w, thick), (-w, thick)]) / 2 if C.COARSE else rounded(w, thick, min(r, thick * .48))
        rows.append(np.column_stack([a[:, 0], c[1] + u[1] * (a[:, 1] - thick / 2), c[0] + u[0] * (a[:, 1] - thick / 2)]))
    return loft(rows, sharp=62)


PAN = [(.335, -.108), (.315, -.090), (.270, -.079), (.18, -.078), (.08, -.083), (.0, -.090), (-.050, -.092)]
BACK = [(-.074, -.075), (-.086, .0), (-.098, .10), (-.122, .20), (-.152, .30), (-.182, .40), (-.206, .49), (-.220, .55), (-.231, .585)]


def city_seat(m, node, hip, half=.215, facing_back=False, handle=0, wall=0, floor=-.54):
    """A moulded seat with padded inserts. handle: +1 or -1, the side of the grip at the aisle; wall: the side of the wall it hangs from."""
    turn = spin("y", 180) if facing_back else np.eye(3)
    put = lambda mat, part: m.add(node, mat, *move(part, hip, turn))
    line = np.array(PAN + BACK)
    fine = curve(np.column_stack([line, np.zeros(len(line))]), .06 if not C.COARSE else .12)[:, :2]
    d = unit(np.gradient(fine, axis=0))
    nn = np.stack([d[:, 1], -d[:, 0]], 1)
    end = lambda t: .040 * max(0, 1 - t / .07) ** 2 + .050 * max(0, (t - .90) / .10) ** 2
    put("seat_shell", slab_along(fine - nn * .016, 2 * half, .022, .010, end))
    for part, w in ((PAN[1:-1], half - .022), (BACK[1:-1], half - .026)):
        q = curve(np.column_stack([np.array(part), np.zeros(len(part))]), .07 if not C.COARSE else .2)[:, :2]
        put("fabric", slab_along(q, 2 * w, .024, .011, lambda t: .018 * (max(0, 1 - t / .1) ** 2 + max(0, (t - .9) / .1) ** 2)))
    s = -1 if facing_back else 1
    if handle:
        x = handle * s * (half - .035)
        top = np.array([[x, .43, -.225], [x, .56, -.258], [x + 0, .640, -.262], [x - handle * s * .05, .668, -.262], [x - handle * s * .14, .660, -.258], [x - handle * s * .19, .60, -.250]])
        put("pole", pipe(top, .0125, 8 if not C.COARSE else 5, .05))


def seat_pair(m, hip_a, hip_b, wall, floor_y, facing_back=False, m_node="vehicle"):
    """Two seats on one frame, fixed to the wall and to one foot at the aisle."""
    for hip, h in ((hip_a, 0), (hip_b, -wall)):
        city_seat(m, m_node, np.array(hip, float), handle=h, facing_back=facing_back)
    a, b = np.array(hip_a, float), np.array(hip_b, float)
    s = -1 if facing_back else 1
    y = a[1] - .150
    for dz in (.20, .0):
        m.add(m_node, "metal_dark", *brick((abs(a[0] - b[0]) + .36, .030, .040), .006, ((a[0] + b[0]) / 2, y, a[2] + s * dz)))
    foot = b[0] - wall * .02
    m.add(m_node, "metal_dark", *box((.040, y - floor_y, .055), .010, 1, (foot, (y + floor_y) / 2, b[2] + s * .10)))
    m.add(m_node, "metal_dark", *box((.090, .012, .20), .004, 1, (foot, floor_y + .006, b[2] + s * .10)))


def soft_seat(m, node, hip, half=.235, back_h=.72, recline=0.0, arms=(1, -1)):
    """A thick coach seat or driver's seat: cushion, backrest with side bolsters and a head cushion."""
    from cabin import pad
    hip = np.array(hip, float)
    side = np.array([1.0, 0, 0])
    lean = np.tan(np.radians(recline))
    if C.COARSE:  # two plain cushions stand for it from twelve metres on
        for path, thick in (([(.345, -.115), (.29, -.075), (.0, -.090), (-.10, -.105)], .11), ([(-.070, -.10), (-.135, .28), (-.205, .54), (-.262, back_h + .02)], .10)):
            m.add(node, "fabric", *move(slab_along([(z - lean * max(0, y), y) for z, y in path], 2 * half, thick, .02), hip))
        for s in arms:
            m.add(node, "leather", *brick((.050, .040, .30), .008, hip + [s * (half + .028), .135, .055]))
        return
    cushion = [((.355, -.150), .90, .1, .030), ((.352, -.105), .97, .35, .070), ((.325, -.078), 1.0, .7, .095), ((.260, -.066), 1.0, 1, .11), ((.150, -.074), 1.0, 1, .11), ((.050, -.084), 1.0, 1, .105), ((-.040, -.092), .98, .7, .095), ((-.105, -.100), .94, .1, .06)]
    back = [((-.045, -.110), .92, .15, .050), ((-.062, -.03), .97, .7, .085), ((-.080, .08), 1.0, 1, .105), ((-.108, .19), 1.0, 1, .110), ((-.142, .30), 1.0, 1, .108), ((-.176, .41), 1.0, .9, .102), ((-.205, .51), .98, .8, .098), ((-.222, .585), .95, 1.2, .100), ((-.232, .66), .93, 1.3, .100), ((-.250, back_h), .84, .8, .080), ((-.272, back_h + .025), .72, 0, .025)]
    for rows, up, bolster in ((cushion, np.array([0, 1.0, .1]), .026), (back, np.array([0, .1, 1.0]), .042)):
        pts = np.array([[y, z - lean * max(0, y)] for (z, y), *_ in rows])
        d = np.gradient(pts, axis=0)
        path = []
        for (c, w, bs, th), (y, z), (dy, dz) in zip(rows, pts, d):
            nn = unit(np.array([0, dz, -dy]))
            path.append((hip + [0, y, z], nn if nn @ up > 0 else -nn, side, w, bs, th))
        sides, middle, seams = pad(path, half, .1, bolster, None, None)
        m.add(node, "leather", *sides)
        m.add(node, "fabric", *middle)
        nn = np.array([q[1] for q in path])
        for line in seams:
            stitch(m, node, line[1:-1] + nn[1:-1] * .0014, nn[1:-1], mirror=False)
    for s in arms:
        x = s * (half + .028)
        m.add(node, "metal_dark", *box((.022, .05, .06), .006, 1, hip + [x - s * .01, .085, -.09]))
        m.add(node, "leather", *move(cushion_block((.050, .040, .30), 0, 7, .006), hip + [x, .135, .055]))


def driver_seat(m, hip, floor_y):
    """An air seat on its bellows, with arm rests, a belt and levers."""
    hip = np.array(hip, float)
    soft_seat(m, "vehicle", hip, .245, .70, 3)
    m.add("vehicle", "plastic", *box((.46, .070, .44), .018, 1, hip + [0, -.205, .10]))
    y0, y1 = floor_y + .035, hip[1] - .235
    n = 5
    prof = []
    for k in range(n * 2 + 1):
        prof.append((.175 if k % 2 else .195, y1 - (y1 - y0) * k / (n * 2)))
    rows = [np.column_stack([a[:, 0], np.full(len(a), y), a[:, 1]]) + [hip[0], 0, hip[2] + .10] for a, y in ((rounded(2 * r, 2 * r, .05), y) for r, y in prof)]
    m.add("vehicle", "rubber", *loft(rows, sharp=30))
    m.add("vehicle", "metal_dark", *box((.44, .035, .50), .008, 1, (hip[0], floor_y + .0175, hip[2] + .10)))
    if C.COARSE:
        return
    for z in (.02, .12):
        m.add("vehicle", "plastic", *rod(hip + [-.235, -.19, z], hip + [-.285, -.185, z + .02], .010, 8, bevel=.003))
    belt = curve([hip + [.225, .60, -.27], hip + [.215, .62, -.20], hip + [.17, .50, -.115], hip + [.06, .30, -.035], hip + [-.10, .08, .015], hip + [-.215, -.06, .02]], .05)
    m.add("vehicle", "belt", *sweep_line(belt, [(-.0011, -.023), (.0011, -.023), (.0011, .023), (-.0011, .023)], up=(1, .4, 0)))
    m.add("vehicle", "plastic", *box((.022, .075, .035), .006, 1, hip + [-.255, -.075, .02]))
    m.add("vehicle", "stop_red", *brick((.014, .012, .022), .003, hip + [-.255, -.034, .02]))


def steering_wheel(m, hip, tilt=1.0, R=.22, ahead=.4955, up=.234):
    hub = np.array(hip, float) + [0, up, ahead]
    turn = spin("x", np.degrees(tilt)) @ spin("y", 180)
    node = m.node("steering_wheel", hub)
    m.axes["steering_wheel"] = turn[:, 2]
    n = 49 if not C.COARSE else 19
    a = np.linspace(0, 2 * np.pi, n)
    line = np.column_stack([R * np.cos(a), R * np.sin(a), np.zeros(n)])
    line[-1] = line[0]
    m.add(node, "leather", *move(sweep_line(line, ring(.0155, 9 if not C.COARSE else 5), up=(0, 0, 1), sharp=80), hub, turn))
    pad_ = curve([(-.075, .040), (0, .055), (.075, .040), (.082, -.012), (.050, -.066), (0, -.076), (-.050, -.066), (-.082, -.012)], .022, closed=True)[:-1]
    m.add(node, "dash_pad", *move(slab(pad_, .042, .014, 2), hub + turn @ np.array([0, 0, -.052]), turn))
    m.add(node, "chrome", *move(emblem(.050), hub + turn @ np.array([0, 0, -.0098]), turn))
    for s in (1, -1):
        for y0, y1 in ((.012, .045), (-.030, -.105)):
            x1 = np.sqrt(max(R * R - y1 * y1, 0)) - .006
            spoke = [[(s * .060, y0 + .014, -.026), (s * .060, y0 - .014, -.026), (s * .060, y0 - .014, -.040), (s * .060, y0 + .014, -.040)], [(s * x1, y1 + .013, -.001), (s * x1, y1 - .013, -.001), (s * x1, y1 - .013, -.012), (s * x1, y1 + .013, -.012)]]
            m.add(node, "gloss_black", *move(loft(spoke, sharp=40), hub, turn))
        for dx, dy in ((.095, .022), (.122, .028)):
            m.add(node, "plastic", *move(brick((.020, .013, .006), .002), hub + turn @ np.array([s * dx, dy, -.0135]), turn))
        m.node("grip_l" if s < 0 else "grip_r", hub + turn @ np.array([s * R * np.cos(np.radians(20)), R * np.sin(np.radians(20)), .012]), node)
    shroud = [np.column_stack([q[:, 0], q[:, 1], np.full(len(q), z)]) for q, z in ((rounded(.095, .095, .035), -.050), (rounded(.150, .135, .045), -.095), (rounded(.150, .140, .045), -.300))]
    m.add("vehicle", "plastic", *move(loft(shroud, sharp=50), hub, turn))
    for s in (1, -1):
        way = curve([(s * .060, .012, -.085), (s * .130, .030, -.078), (s * .200, .040, -.066)], .03)
        m.add("vehicle", "plastic", *move(sweep_line(way, ring(.0085, 7) * [1, .7], up=(0, 0, 1), scale=np.linspace(.8, 1.4, len(way)), sharp=70), hub, turn))
    return hub, turn


# ---------------------------------------------------------------- lamps
def projector(m, node, material, at, toward, r, bezel="chrome", dome=.35):
    """A round lamp module: reflector ring, dark cup and a domed lens that lights."""
    turn = to(toward)
    n = 26 if not C.COARSE else 10
    a = np.linspace(0, np.pi / 2, 5 if not C.COARSE else 3)
    lens = [(r * .80 * np.sin(q), r * dome * np.cos(q)) for q in a]
    m.add(node, material, *move(lathe(lens, n, 60), at, turn))
    m.add(node, bezel, *move(lathe([(r * .80, .002), (r * .86, r * .16), (r * .98, r * .30), (r * 1.06, r * .28), (r * 1.08, -.01)], n, 40), at, turn))


def strip_light(m, hull, node, material, line, width, off, thick=.008):
    """A light guide on the hull: line in (s, v)."""
    s, v = np.array(line, float).T
    p, n = hull.place(s, v) + hull.normal(s, v) * off, hull.normal(s, v)
    m.add(node, material, *bar(p, n, width, thick))


def bar(p, n, width, thick, r=.3):
    """A bar along points p with its face turned to n."""
    d = unit(np.gradient(p, axis=0))
    side = unit(np.cross(d, n))
    h, t, c = width / 2, thick, min(width, thick) * r
    prof = [(-h, 0), (h, 0), (h, t - c), (h - c, t), (-h + c, t), (-h, t - c)]
    rows = [[q + sd * a + nn * b for a, b in prof] for q, sd, nn in zip(p, side, n)]
    return loft(rows, sharp=30)


def pocket(m, hull, node, region, depth, wall="gloss_black", floor="gloss_black", cover="glass_lamp", grow=.0, cover_off=-.001):
    """A lamp's housing: walls in from the skin, a floor, and a clear cover."""
    m.add(node, wall, *hull.reveal(region, -.003, -depth, grow))
    m.add(node, floor, *hull.sheet(region.buffer(grow + .001), -depth))
    if cover:
        m.add(node, cover, *hull.panel(region, cover_off, .0015, .002, .008))


# ---------------------------------------------------------------- mirrors, wipers
def mirror_arm(m, s, root, elbow, head, size=(.25, .44), toe=8, small=True, node=None):
    """A bus mirror: a bent tube from the roof's corner with a head and one or two glasses that look back."""
    name = node or ("mirror_l" if s > 0 else "mirror_r")
    m.node(name, root)
    root, elbow, head = (np.array(q, float) for q in (root, elbow, head))
    way = curve([root, (root + elbow) / 2 + [0, .015, .02], elbow, elbow * .35 + (head + [0, size[1] / 2, 0]) * .65, head + [0, size[1] / 2 - .02, .0]], .05 if not C.COARSE else .15)
    m.add(name, "gloss_black", *sweep_line(way, ring(.026, 12 if not C.COARSE else 6) * [1.0, .72], sharp=70, scale=np.linspace(1.35, .95, len(way))))
    m.add(name, "gloss_black", *move(box((.11, .085, .05), .018, 2, (0, 0, 0)), root - [s * .010, 0, .012]))
    w, h = size
    turn = spin("y", 180 + s * toe) @ spin("x", 0)
    shell = []
    for z, k in ((.0, 1.0), (.012, 1.03), (.045, 1.02), (.080, .90), (.100, .66), (.106, .40)):
        q = rounded(w * k, h * (k * .5 + .5) if k < 1 else h * k, .055 * min(1, k + .1), None)
        shell.append(np.column_stack([-q[:, 0], q[:, 1], np.full(len(q), -z)]))
    m.add(name, "gloss_black", *move(loft(shell, sharp=50), head, turn))
    big = h * (.66 if small else .94)
    for y, hh in ((h * .47 - big / 2, big - .012),) + (((-h * .47 + h * .14, h * .27),) if small else ()):
        q = rounded(w - .028, hh, .035)
        m.add(name, "mirror", *move(slab(q, .004, .0015, 1), head + turn @ np.array([0, y, -.0005]), turn))
    return name


def wiper(m, hull, s, pivot, tip, blade, name, sweep, off=.022, offset_arm=.0):
    """pivot, tip: (s, v) on the hull; blade: length. Rests along the lower edge of the screen."""
    p0, n0 = hull.at(*pivot, .010), hull.normal(*pivot)
    p1, n1 = hull.at(*tip, off + .006), hull.normal(*tip)
    m.node(name, p0)
    m.axes[name] = n0
    m.add(name, "plastic", *move(lathe([(0, .030), (.017, .028), (.022, .020), (.024, -.012)], 18 if not C.COARSE else 8, 40), p0, to(n0)))
    for d in (-.011, .011):
        up = unit(np.cross(n0, p1 - p0)) * d
        way = [p0 + n0 * .018 + up, p0 * .55 + p1 * .45 + n0 * .034 + up, p1 + n1 * .010 + up * .6]
        m.add(name, "plastic", *pipe(way, .0052, 6 if not C.COARSE else 4, .1))
    a = np.linspace(-.5, .5, 13 if not C.COARSE else 5) * blade
    along = unit(np.array(tip) - np.array(pivot)) if abs(tip[1] - pivot[1]) > abs(tip[0] - pivot[0]) else np.array([1.0, 0])
    q = np.array(tip) + np.outer(a, along)
    pts, nn = hull.at(q[:, 0], q[:, 1], .0025), hull.normal(q[:, 0], q[:, 1])
    m.add(name, "rubber", *bar(pts, nn, .006, .012))
    k = 1 - .45 * np.abs(2 * a / blade) ** 2
    m.add(name, "plastic", *sweep_line(pts + nn * .017, [(-.010, -.004), (.010, -.004), (.004, .007), (-.004, .007)], up=n0, scale=k))
    m.add(name, "plastic", *move(box((.030, .024, .018), .005, 1), p1 - n1 * .004, aim(n1)))


# ---------------------------------------------------------------- plates, signs
def number_plate(m, node, at, turn, size=(.40, .13), name=None):
    turn = np.array(turn, float)
    m.add(node, "plastic", *move(slab(rounded(size[0] + .016, size[1] + .016, .010), .010, .003, 1), np.array(at) - turn[:, 2] * .010, turn))
    picture(m, node, "plate", np.array(at) + turn[:, 2] * .0012, turn, size, (0, 0, 1, 1), .008)
    m.node(name, at) if name else None


def sign_on(m, hull, node, region, off, uv, rear=False):
    """The lit sign: a sheet on the hull with the picture's part uv = (u0, v0, u1, v1) laid over the region's bounds."""
    p, n, t = hull.sheet(region, off)
    q = hull.last
    x0, y0, x1, y1 = region.bounds
    u = np.column_stack([uv[0] + (q[:, 0] - x0) / (x1 - x0) * (uv[2] - uv[0]), uv[3] - (q[:, 1] - y0) / (y1 - y0) * (uv[3] - uv[1])])
    m.add(node, "sign", p, n, t, u)


# ---------------------------------------------------------------- poles and grips
def pole(m, a, b, r=.0165, material="pole", node="vehicle", flange=True):
    m.add(node, material, *rod(a, b, r, 12 if not C.COARSE else 5))
    if flange and not C.COARSE:
        a, b = np.array(a, float), np.array(b, float)
        d = unit(b - a)
        for q, e in ((a, d), (b, -d)):
            m.add(node, material, *rod(q, q + e * .012, .034, 14, bevel=.004))


def strap(m, at, y=.0):
    """A hanging grip on a rail along z."""
    at = np.array(at, float)
    m.add("vehicle", "grip_grey", *box((.006, .150, .026), .002, 1, at - [0, .085, 0]))
    m.add("vehicle", "grip_grey", *box((.046, .030, .034), .008, 1, at))
    n = 17 if not C.COARSE else 7
    a = np.linspace(0, 2 * np.pi, n)
    tri = 1 + .10 * np.cos(3 * a)
    loop = np.column_stack([np.zeros(n), at[1] - .205 + .056 * tri * np.cos(a), at[2] + .060 * tri * np.sin(a)])
    loop[:, 0] = at[0]
    loop[-1] = loop[0]
    m.add("vehicle", "pole", *sweep_line(loop, ring(.0075, 7 if not C.COARSE else 4), up=(1, 0, 0), sharp=80))


def stop_button(m, at, turn=np.eye(3)):
    at = np.array(at, float)
    m.add("vehicle", "pole", *move(box((.052, .080, .030), .012, 2), at, turn))
    m.add("vehicle", "stop_red", *move(lathe([(0, .010), (.012, .009), (.0155, .004), (.0155, 0)], 16, 40), at + turn @ np.array([0, -.006, .015]), turn @ to((0, 0, 1))))


# ---------------------------------------------------------------- engine
def engine(m, z, y0, node="vehicle"):
    """An upright diesel set across the tail, its fan and belts to the right, as seen through the open lid. z: its rear face."""
    put = lambda mat, part: m.add(node, mat, *part)
    put("engine_red", box((.90, .42, .40), .03, 1, (.08, y0 + .30, z + .24)))
    put("steel_grey", box((.94, .10, .46), .025, 1, (.08, y0 + .07, z + .25)))
    put("metal_dark", box((.86, .13, .26), .03, 1, (.08, y0 + .575, z + .22)))
    for k in range(6):
        x = -.27 + .14 * k
        put("steel_grey", rod((x, y0 + .56, z + .05), (x, y0 + .56, z - .012), .014, 8, bevel=.003))
        put("steel_grey", pipe([(x, y0 + .56, z - .004), (x + .01, y0 + .50, z - .016), (x + .03, y0 + .36, z - .010), (x + .03, y0 + .27, z + .03)], .0045, 5, .05))
        put("metal_dark", pipe([(x, y0 + .47, z + .04), (x, y0 + .47, z - .05), (x - .02, y0 + .42, z - .075)], .024, 8, .04))
    put("metal_dark", rod((-.33, y0 + .40, z - .085), (.50, y0 + .40, z - .085), .034, 12, bevel=.008))
    put("steel_grey", move(lathe([(.02, .10), (.055, .10), (.095, .05), (.105, .0), (.095, -.05), (.05, -.09)], 24, 50), (.62, y0 + .42, z - .02)))
    put("steel_grey", move(lathe([(.02, .06), (.07, .06), (.085, .0), (.07, -.05)], 24, 50), (.76, y0 + .42, z - .02)))
    put("alu", pipe([(.76, y0 + .50, z - .02), (.78, y0 + .66, z - .02), (.60, y0 + .74, z + .02), (.20, y0 + .74, z + .06), (.0, y0 + .70, z + .10)], .038, 12, .05))
    put("rubber", pipe([(.62, y0 + .34, z - .02), (.62, y0 + .14, z - .02), (.55, y0 + .06, z + .05)], .034, 10, .05))
    for x, y, r in ((-.52, .16, .085), (-.52, .44, .060), (-.52, .62, .045)):  # belt drive at the right end
        put("metal_dark", move(lathe([(.0, .03), (r * .5, .03), (r, .024), (r - .006, .012), (r - .006, -.012), (r, -.024), (.02, -.03)], 24, 30), (x, y0 + y, z + .12)))
    loop = curve([(-.515, y0 + .072, z + .12), (-.515, y0 + .16, z + .204), (-.515, y0 + .62, z + .164), (-.515, y0 + .666, z + .12), (-.515, y0 + .62, z + .076), (-.515, y0 + .16, z + .036)], .06, closed=True)
    put("rubber", sweep_line(loop, [(-.014, -.004), (.014, -.004), (.014, .004), (-.014, .004)], up=(1, 0, 0)))
    # radiator on the left with its fan, expansion tank, filter, battery box
    put("metal_dark", box((.10, .72, .52), .015, 1, (1.02, y0 + .40, z + .28)))
    for k in range(0 if C.COARSE else 16):
        put("steel_grey", brick((.012, .66, .006), .002, (.964, y0 + .40, z + .06 + .029 * k)))
    put("bottle", box((.26, .17, .15), .03, 2, (-.86, y0 + .78, z + .16)))
    put("stop_red", rod((-.86, y0 + .86, z + .16), (-.86, y0 + .895, z + .16), .030, 12, bevel=.006))
    put("plastic", rod((-1.02, y0 + .36, z + .22), (-.66, y0 + .36, z + .22), .125, 20, bevel=.02))
    put("rubber", pipe([(-.66, y0 + .36, z + .22), (-.56, y0 + .40, z + .24), (-.50, y0 + .55, z + .30), (-.30, y0 + .60, z + .32)], .05, 10, .06))
    put("plastic", box((.30, .20, .30), .012, 1, (-.86, y0 + .09, z + .24)))


def roof_unit(m, z, y, length=2.35, width=1.75, height=.235):
    """The air conditioner on the roof: a hood with two fans and side grilles. Its height is not the vehicle's."""
    node = m.node("roof_unit", (0, y, z))
    rows = []
    for t in np.linspace(-1, 1, 17 if not C.COARSE else 7):
        e = (1 - abs(t) ** 6) ** (1 / 2.6)
        k = .82 + .18 * e
        h = height * (.16 + .84 * e)
        a = np.linspace(0, np.pi, 17 if not C.COARSE else 7)
        x, yy = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / 4.2) * width / 2 * k, np.abs(np.sin(a)) ** (2 / 4.2) * h
        rows.append(np.column_stack([np.append(x, [x[-1], x[0]]), np.append(yy, [-.09, -.09]) + y, np.full(len(a) + 2, z + t * length / 2)]))
    m.add(node, "white_part", *loft(rows, sharp=50))
    n = 36 if not C.COARSE else 12
    for dz in (-.52, .52):
        at = np.array([0, y + height, z + dz])
        up = to((0, 1, 0))
        m.add(node, "plastic", *move(lathe([(.225, .010), (.245, .016), (.262, .010), (.266, -.02)], n, 40), at, up))
        m.add(node, "under_black", *move(lathe([(0, .003), (.225, .003)], n, 40), at, up))
        if C.COARSE:
            continue
        for r in (.06, .11, .16, .205):
            m.add(node, "plastic", *move(lathe([(r - .003, .012), (r + .003, .012)], n, 40), at, up))
        for k in range(8):
            a = np.pi * k / 8
            d = np.array([np.cos(a), 0, np.sin(a)]) * .225
            m.add(node, "plastic", *rod(at - d + [0, .009, 0], at + d + [0, .009, 0], .0028, 4))
    for s in (1, -1):
        for k in range(5):
            m.add(node, "under_black", *brick((.008, .012, length * .52), .003, (s * (width / 2 - .004), y + .055 + .026 * k, z)))
    return node


def instruments(m, c, turn, size):
    """The shared picture of the dials with its two needles, whose places are those of the picture."""
    picture(m, "vehicle", "dash", c, turn, size, (0, 0, 1, 1), .028)
    m.axes["needle_speed"] = m.axes["needle_rpm"] = turn[:, 2]
    k = size[0] / .300
    for node, x in (("needle_speed", -.090 * k), ("needle_rpm", .090 * k)):
        at = np.array(c) + turn @ np.array([x, -.0035, .0022])
        m.node(node, at)
        p, n, t = move(slab([(-.0018, -.010), (.0018, -.010), (.0007, .035), (-.0007, .035)], .001), at, turn @ spin("z", 125))
        m.add(node, "dash", p, n, t, np.tile([.5, .985], (len(p), 1)))
        m.add(node, "gloss_black", *move(lathe([(0, .0035), (.0058, .003), (.0065, 0)], 12, 40), at, turn @ to((0, 0, 1))))


def axle(m, z, y, half):
    """A driven axle with its differential."""
    m.add("vehicle", "metal_dark", *rod((-half, y, z), (half, y, z), .085, 14 if not C.COARSE else 6))
    m.add("vehicle", "metal_dark", *move(lathe([(0, .20), (.10, .18), (.19, .08), (.21, 0), (.19, -.08), (.10, -.18), (0, -.20)], 22 if not C.COARSE else 8, 50), (0, y, z), spin("y", 90)))
