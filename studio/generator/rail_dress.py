"""What goes on and into the car bodies: nose with its lamps, cab, saloon, roof, underframe, ends. Methods work on a rail_car.Car."""
import numpy as np
import rail_kit as K
import rail_parts as R
import signs
from forms import box, brick, lathe, loft, move, pipe, rod, rounded, slab, spin
from materials import MAP
from model import smooth
from panel import contour, join, sweep
from rail_kit import bar, bent, flat, pane, put, tube_only
from rail_parts import plain, solid
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, side_view, unit

MAP.update(sign_card=("livery", (.78, .78, .77)), sign_ink=("livery", (.02, .02, .025)), line_a=("livery", (.50, .012, .016)), metro_red=("livery", (.42, .010, .014)), word_white=("livery", (.85, .85, .85)), word_dark=("livery", (.045, .05, .06)))
A = lambda *v: np.array(v, float)
TO_Z = np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]]).T  # a lathe about X, turned so that +x looks to +Z
TO_Y = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
if (TO_Z @ A(1, 0, 0))[2] < 0:
    TO_Z = np.array([[0, 0, -1.0], [0, 1.0, 0], [1.0, 0, 0]])


def on_front(car, x0, x1, y, high, box_uv, up=.0015, cells=14):
    """A sticker that follows the nose."""
    p, n, t, uv = signs.quad(((x0 + x1) / 2, y, 0), (1, 0, 0), (0, 1, 0), x1 - x0, box_uv, high, across=cells if K.LOD == 0 else 3, along=2 if K.LOD == 0 else 1)
    q = [car.front(a, b) for a, b, _ in p]
    return np.array([a + b * up for a, b in q]), np.array([b for _, b in q]), t, uv


def on_side(car, sx, z, y, width, box_uv, up=.0015, high=None, at=None):
    x = (at or car.wide(y)) + up
    return signs.quad((sx * x, y, z), (0, 0, -sx), (0, 1, 0), width, box_uv, high)


def projector(at, r=.050, mat="lamp_low"):
    out = [(mat, move(lathe([(0, .020), (r * .6, .014), (r * .9, .002), (r * .94, -.006)], K.SIDES(24, 7), 60), at, TO_Z))]
    if K.LOD == 0:
        out += [("chrome", move(lathe([(r * .94, -.004), (r, .004), (r * 1.10, .002), (r * 1.35, -.020), (r * 1.45, -.045)], 24, 40), at, TO_Z))]
    return out


def lamps(car, unit_, low, high, drl, tail, lit=("lamp_low", "lamp_high", "lamp_drl", "lamp_tail"), deep=.055, node="vehicle"):
    """A lamp unit cut into the nose: bowl, lenses, bars and cover. unit_: field; low, high: (x, y); drl, tail: lines [(x, y)...], each with its height."""
    car.m.tag = "rail.lamps"
    bowl = K.shell(car.base, [Out(unit_)], [(None, "gloss_black")], 0, r=0, offset=-deep, error=.001, most=.12)
    parts = bowl + [("glass_lamp", pane(car.base, Grow(unit_, -.0025), -.003))]
    for q, mat, r in ((low, lit[0], .050), (high, lit[1], .046)):
        if q:
            p, _ = car.front(*q)
            parts += projector(p + A(0, 0, -deep * .95 + .012), r, mat)
    for line, mat in ((drl, lit[2]), (tail, lit[3])):
        if line:
            pts, tall = line
            rows = []
            for x, y in K.curve([(a, b, 0) for a, b in pts], K.SIDES(.05, .3))[:, :2]:
                p, n = car.front(x, y)
                c = p - n * .020
                rows.append([c + A(0, tall / 2, 0), c + n * .008 + A(0, tall * .28, 0), c + n * .008 - A(0, tall * .28, 0), c - A(0, tall / 2, 0), c - n * .02 - A(0, tall / 2, 0), c - n * .02 + A(0, tall / 2, 0)] if K.LOD == 0 else
                            [c + A(0, tall / 2, 0) + n * .004, c - A(0, tall / 2, 0) + n * .004, c - n * .01])
            parts.append((mat, loft(rows, sharp=50)))
    car.add(node, parts, both=True)


def windscreen(car, field, parent="vehicle"):
    car.m.tag = "rail.glass"
    parts = [("glass_front", pane(car.base, Grow(field, -.004), -.006))]
    if K.LOD == 0:
        parts.append(("rubber", K.seal(car.base, Grow(field, -.004))))
    car.add(parent, parts, both=True)


def front_sign(car, words, y, width=1.36, back=.045, node="vehicle"):
    """The lit destination panel behind the top of the windscreen, leaning with it."""
    car.m.tag = "rail.sign"
    a, b = car.front(0, y - .08)[0], car.front(0, y + .08)[0]
    up = unit((b - a)[None])[0]
    if up[1] < .95:  # a flat windscreen: the panel stands steeper than the glass, or nobody could read it
        up = unit(np.array([[0, 1, -.28]]))[0]
        a = b = car.front(0, y + width / 16 + .03)[0] * [1, 0, 1] + [0, y, 0]
    n = np.cross(A(1, 0, 0), up)
    # the glass falls away towards its sides: the panel stands behind its ends, too
    sag = max(car.front(0, q)[0][2] - car.front(width / 2 + .04, q)[0][2] for q in (y - width / 16 - .03, y, y + width / 16 + .03))
    c = (a + b) / 2 - n * back - A(0, 0, sag)
    car.add(node, [("sign", signs.quad(c, (1, 0, 0), up, width, signs.sign_uv(words), width / 8))])
    h = width / 8
    m = np.stack([A(1, 0, 0), up, n], 1)
    car.add(node, [("gloss_black", move(solid((width + .07, h + .06, .05), r=.01), c - n * .029, m))])


def side_sign(car, z, words, y=2.80, width=.86):
    car.m.tag = "rail.sign"
    for sx in (1, -1):
        x = car.wide(y) - .020
        car.add("vehicle", [("sign", signs.quad((sx * x, y, z), (0, 0, -sx), (0, 1, 0), width, signs.sign_uv(words), width / 8))])
        car.add("vehicle", [("gloss_black", plain((.030, width / 8 + .03, width + .04), (sx * (x - .017), y, z)))])


def wipers(car, feet, long=.72, lean=8, sweep=78):
    """Arms that rest low on the glass; feet: [(name, x, y, side)], side: the way the arm points at rest."""
    car.m.tag = "rail.wipers"
    for name, x, y, s in feet:
        p, n = car.front(x, y)
        ang = np.radians(lean)
        pts = [car.front(x + s * np.cos(ang) * long * k, y + np.sin(ang) * long * k) for k in (0, .12, .55)]
        arm = [p + n * .020] + [q + m * (.034 if k == 0 else .026) for k, (q, m) in enumerate(pts[1:])]
        node = car.m.node(name, p, "vehicle")
        parts = [("gloss_black", pipe(arm, .0085, K.SIDES(6, 3), K.SIDES(.10, .5)))]
        blade = [car.front(x + s * np.cos(ang) * long * k, y + np.sin(ang) * long * k) for k in np.linspace(.18, 1.0, K.SIDES(8, 3))]
        parts.append(("rubber" if K.LOD == 0 else "gloss_black", pipe([q + m * .012 for q, m in blade], .0075, K.SIDES(5, 3), smooth_way=False)))
        if K.LOD == 0:
            parts.append(("gloss_black", R.move(lathe([(0, .030), (.020, .028), (.026, .018), (.028, -.01)], 14, 40), p, TO_Z)))
        car.add(node, parts)
        car.part(name, "hinge", n * s, open_deg=sweep, seconds=.9)


def cab(car, wall, seat, desk_z, desk_y=.74, wide=2.0, screens=3, side_x=0.0, door=True, ceiling=None, dark="cab_wall"):
    """Bulkhead, desk, seat, sun blind and the driver's point. wall: z of the bulkhead's saloon face; None for a cab open to the saloon."""
    d = car.d
    car.m.tag = "rail.cab"
    f = d.FLOOR
    if wall is not None:
        room = car.room()
        c = d.CEILING[-1][1]
        w = [(-.36, f + .02), (.36, f + .02), (.36, f + 1.92), (-.36, f + 1.92)]
        pane_ = [(-.24, f + 1.02), (.24, f + 1.02), (.24, f + 1.78), (-.24, f + 1.78)]
        # towards the driver the wall goes up to the skin, for the cab is taller than the saloon
        from rail_car import slim_ring, whole
        tall = slim_ring(whole(car.ring), .004 if K.LOD == 0 else .02) * [.985, 1] - [0, .02]
        for z, s, m, sheet in ((wall, -1, "trim_white", room), (wall + .05, 1, dark, tall)):
            car.add("vehicle", [(m, flat(sheet, z, "z", s, [pane_]))])
        parts = [("glass_side", (lambda q: (q[0], q[1], q[2]))(flat(pane_, wall + .025, "z", -1)))]
        if K.LOD == 0:
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
                p, q = w[a], w[b]
                parts.append(("rubber", tube_only((*p, wall - .002), (*q, wall - .002), .006, 4)))
            parts.append(("rubber", K.edge_wall(pane_, wall, wall + .05)))
            parts.append(("handle", solid((.03, .14, .035), (.29, f + .98, wall - .03), .008)))
        car.add("vehicle", parts)
    x = side_x
    car.add("vehicle", R.desk(wide, .72, desk_y, screens), by=(0, f, desk_z))
    car.add("vehicle", R.driver_seat(), by=(x, f + .54, seat))
    car.point("seat_driver", (x, f + .54, seat))
    if wall is not None:
        for z in (wall + .45, wall + 1.10):
            car.add("vehicle", [("lamp_cabin", solid((.80, .024, .15), (0, roof_at(car, z) - d.WALL - .016, z), .006, 0))])


def roof_at(car, z):
    """Height of the skin over the middle of the car."""
    b = car.whole.b
    b = b[(np.abs(b[:, 0]) < 1e-5) & (b[:, 1] > 1.8)]
    b = b[np.argsort(b[:, 2])]
    return float(np.interp(z, b[:, 2], b[:, 1]))


def cab_lining(car, wall, screen, panes, split, doors=()):
    """The cab's inner skin with a padded frame round the windscreen and each side pane. doors: holes for the driver's own doors."""
    d = car.d
    f, t = d.FLOOR, d.WALL
    holes = [Half((0, 0, 1), wall + .05), Half((0, 1, 0), f), Grow(screen, .012), *[Grow(p, .012) for p in panes], *doors]
    deep = [0, 0] + [0] * (1 + len(panes)) + [t - .045] * len(doors)
    car.add("vehicle", K.shell(car.base, holes, [(Half((0, 1, 0), split), "cab_wall"), (None, "cab_top")], deep, offset=-t, flip=True, error=.0008, smooth_=True), both=True)
    b0, b1 = -.016, -t - .014
    prof = [(-.008, b0), (-.008, b1 + .012), (-.004, b1 + .004), (.004, b1), (.052, b1), (.060, b1 + .003), (.064, -t + .004)] if K.LOD == 0 else [(-.008, b0), (-.004, b1), (.060, b1)]
    for field in (screen, *panes):
        car.add("vehicle", [("trim_dark", K.ring(car.base, Grow(field, .012), prof, "smooth", flip=True))], both=True)


def bench(car, z, count, pitch=.48, seat=None, first=1, under="trim_dark", hip=.305, node="vehicle", floor=None):
    """Seats along both walls, looking inward. Returns the number of the next seat point."""
    d = car.d
    f = floor or d.FLOOR
    car.m.tag = "rail.seats"
    seat = K.gather(seat or R.seat_bucket(pitch - .035))
    if K.LOD == 0:
        seat = K.thinner(seat, .0010, .005)
    x = car.wide(f + .9) - d.WALL - hip
    k = first
    for sx in (1, -1):
        turn = spin("y", -90 * sx)
        for q in range(count):
            at = (sx * x, f + .54, z + (q - (count - 1) / 2) * pitch)
            car.add(node, seat, turn=turn, by=at, rename=dict(trim_light="seat_shell"))
            car.point(f"seat_{k:02d}", at, -90 * sx, node)
            k += 1
    long = count * pitch
    xw = car.wide(f + .3) - d.WALL
    car.add(node, [(under, solid((.24, .27, long - .06), (xw - .115, f + .135, z), .015, 0))], both=True)
    if K.LOD == 0:
        car.add(node, [("metal", solid((.30, .025, long - .02), (xw - .17, f + .40, z), .006, 0))], both=True)
    return k


def screens(car, places, node="vehicle", x_pole=.84, floor=None, high=1.45):
    """A glass wing with its pole at the end of a bench."""
    d = car.d
    f = floor or d.FLOOR
    car.m.tag = "rail.poles"
    xw = car.wide(f + .9) - d.WALL
    top = ceiling_at(d, x_pole)
    for z in places:
        parts = [("metal", tube_only((x_pole, f, z), (x_pole, top, z), .017, K.SIDES(12, 5)))]
        w = xw - x_pole - .05
        parts.append(("glass_lamp", plain((w, high - .55, .010), (x_pole + .03 + w / 2, f + .28 + (high - .55) / 2 + .25, z))))
        if K.LOD == 0:
            for y in (f + .54, f + high - .04):
                parts.append(("metal", tube_only((x_pole, y, z), (xw, y, z), .011, 8)))
            parts.append(("metal", move(lathe([(.017, .035), (.034, .030), (.036, 0)], 14, 40), (x_pole, f, z), TO_Y)))
        car.add(node, parts, both=True)


def ceiling_at(d, x):
    q = np.array([(1.4, d.COVE)] + list(d.CEILING))[::-1]
    return float(np.interp(x, q[:, 0], q[:, 1]))


def poles(car, places, node="vehicle", floor=None):
    """Poles in the middle: (x, z)."""
    d = car.d
    f = floor or d.FLOOR
    car.m.tag = "rail.poles"
    for x, z in places:
        parts = [("metal", tube_only((x, f, z), (x, ceiling_at(d, abs(x)), z), .0175, K.SIDES(12, 5)))]
        if K.LOD == 0:
            for y, t in ((f, 1), (ceiling_at(d, abs(x)), -1)):
                q = lathe([(.017, .040), (.036, .034), (.040, 0)], 14, 40)
                parts.append(("metal", move(q, (x, y, z), TO_Y if t > 0 else TO_Y * [[1], [-1], [1]]) if t > 0 else move((q[0] * [-1, 1, 1], q[1] * [-1, 1, 1], q[2][:, ::-1]), (x, y, z), TO_Y)))
        car.add(node, parts)


def rails(car, x, z0, z1, y=1.90, straps=.52, node="vehicle", floor=None, skip=()):
    """Overhead rail with brackets and loops."""
    d = car.d
    f = floor or d.FLOOR
    car.m.tag = "rail.poles"
    y = f + y
    top = ceiling_at(d, x)
    parts = [("metal", tube_only((x, y, z0), (x, y, z1), .0165, K.SIDES(10, 4)))]
    for z in np.linspace(z0 + .05, z1 - .05, max(2, int((z1 - z0) / 1.7) + 1)):
        parts.append(("metal", tube_only((x, y, z), (x, top, z), .012, K.SIDES(8, 3))))
    if straps and K.LOD == 0:
        z = z0 + straps
        while z < z1 - .1:
            if not any(a < z < b for a, b in skip):
                parts += R.strap(x, y, z)
            z += straps
    car.add(node, parts, both=True)


def lights(car, z0, z1, x=.52, wide=.15, long=1.9, gap=.16, node="vehicle"):
    d = car.d
    car.m.tag = "rail.lights"
    n = max(1, round((z1 - z0) / (long + gap)))
    step = (z1 - z0) / n
    y = ceiling_at(d, x)
    parts = []
    for k in range(n):
        z = z0 + (k + .5) * step
        parts.append(("lamp_cabin", solid((wide, .022, step - gap), (x, y - .006, z), .008, 0)))
        if K.LOD == 0:
            parts.append(("trim_light", solid((wide + .05, .014, step - gap + .05), (x, y - .003, z), .005, 0)))
    car.add(node, parts, both=True)
    mid = ceiling_at(d, 0)
    vents = [("trim_dark", plain((.16, .008, (z1 - z0) - .3), (0, mid - .003, (z0 + z1) / 2), ("+y",)))]
    if K.LOD == 0:
        for s in (1, -1):
            vents.append(("trim_light", solid((.02, .02, (z1 - z0) - .28), (s * .09, mid - .008, (z0 + z1) / 2), .004, 0)))
    car.add(node, vents)


def line_map(car, z, colour=(.55, .03, .03), stops=9, node="vehicle"):
    """A strip map on the slanted panel over a door."""
    d = car.d
    if K.LOD:
        return
    car.m.tag = "rail.notices"
    (x0, y0), (x1, y1) = d.CEILING[0], d.CEILING[1]
    a, b = A(x0, y0, z), A(x1, y1, z)
    up = unit((b - a)[None])[0]
    for sx in (1, -1):
        s = A(sx, 1, 1)
        c, u = ((a + b) / 2) * s, up * s
        right = A(0, 0, -sx) * -1
        n = np.cross(right, u)
        base = signs.quad(c + n * .004, right, u, 1.14, (*signs.WHITE, *signs.WHITE), .15)
        line = signs.quad(c + n * .006 - u * .012, right, u, 1.02, (*signs.WHITE, *signs.WHITE), .014)
        car.m.add(node, "sign_card", *base)
        car.m.add(node, "line_a", *line)
        for k in range(stops):
            q = c + n * .008 - u * .012 + right * (k - (stops - 1) / 2) * .122
            car.m.add(node, "sign_ink", *signs.quad(q, right, u, .030, (*signs.WHITE, *signs.WHITE), .030))
            car.m.add(node, "sign_card", *signs.quad(q + n * .001, right, u, .018, (*signs.WHITE, *signs.WHITE), .018))
            car.m.add(node, "sign_ink", *signs.quad(q + u * .038 + right * .004, right, u, .072 - .02 * (k % 3), (*signs.WHITE, *signs.WHITE), .009))


def underframe(car, boxes, y0=.55, x=1.28, node="vehicle"):
    """Equipment under the floor: (z0, z1, kind)."""
    car.m.tag = "rail.under"
    top = car.d.SIDE[0][1] + .01
    for z0, z1, kind in boxes:
        z, long, tall = (z0 + z1) / 2, z1 - z0, top - y0
        parts = [("metal_dark" if kind != "light" else "steel", solid((.62, tall, long), (x - .31, y0 + tall / 2, z), .02, 0))]
        if K.LOD == 0:
            n = max(1, int(long / .55))
            for k in range(n):
                c = z0 + (k + .5) * long / n
                w = long / n - .06
                if kind == "grille":
                    parts.append(("plastic", plain((.012, tall - .10, w), (x + .004, y0 + tall / 2, c), ("-x",))))
                    for q in range(6):
                        parts.append(("metal_dark", plain((.014, .012, w - .03), (x + .014, y0 + .08 + q * (tall - .16) / 5, c), ("-x",))))
                else:
                    parts.append(("metal_dark" if kind != "light" else "steel", solid((.016, tall - .09, w), (x + .004, y0 + tall / 2, c), .006, 0)))
                    for q in (-1, 1):
                        parts.append(("metal", solid((.02, .05, .025), (x + .016, y0 + tall / 2, c + q * (w / 2 - .06)), .005, 0)))
        car.add(node, parts, both=True)
    if K.LOD == 0:
        pipes = []
        z0, z1 = min(b[0] for b in boxes) - .3, max(b[1] for b in boxes) + .3
        for k, (a, r) in enumerate(((.52, .03), (.44, .022), (.36, .022))):
            pipes.append(("metal", tube_only((a, top - .09, z0), (a, top - .09, z1), r, 7)))
        car.add(node, pipes, both=True)


def ends(car, sign, coupler_y=.78, way=(1.30, 1.98), face=9.0, parent="vehicle", reach=.25, bellow=True):
    """End wall with the way through, half of the bellows, coupler."""
    d = car.d
    z = d.BACK if sign < 0 else d.FRONT
    word = "rear" if sign < 0 else "front"
    if way:
        w, h = way
        hole = outline([(-w / 2, d.FLOOR + .002, .01), (w / 2, d.FLOOR + .002, .01), (w / 2, d.FLOOR + h, .16), (-w / 2, d.FLOOR + h, .16)], step=K.SIDES(.03, .2))
        car.end(z, sign, hole)
        car.m.tag = "rail.gangway"
        node = car.m.node(f"gangway_{word}", (0, d.FLOOR, z))
        b = rounded(w + .24, h + .22, .22, )[::K.SIDES(1, 4)] + [0, d.FLOOR + h / 2 - .03]
        car.add(node, R.bellows(b, z + sign * .005, sign * face, 3 if bellow else 1))
        car.add(node, [("sill", solid((w - .06, .016, abs(face - abs(z)) + .12), (0, d.FLOOR + .008, sign * (abs(z) + face) / 2 - sign * .03), .004, 0))])
    car.m.tag = "rail.coupler"
    node = car.m.node(f"coupler_unit_{word}", (0, coupler_y, sign * face))
    q = K.gather(R.coupler(reach))
    car.add(node, q if sign > 0 else {k: (v[0] * [-1, 1, -1], v[1] * [-1, 1, -1], v[2]) for k, v in q.items()}, by=(0, coupler_y, sign * face))
    car.point(f"coupler_{word}", (0, coupler_y, sign * face), 0 if sign > 0 else 180)


def panto(car, at, up=1.45, facing=1):
    """Pantograph on the roof: base and three joints that open together."""
    car.m.tag = "rail.pantograph"
    parts, joint, arms = R.pantograph()
    at = np.asarray(at, float)
    f = A(1, 1, facing)
    names = dict(base="pantograph", lower="pantograph_lower", upper="pantograph_upper", head="pantograph_head")
    before = None
    for key in ("base", "lower", "upper", "head"):
        node = car.m.node(names[key], at + joint[key] * f, names[before] if before else "vehicle")
        put(car.m, node, K.gather(parts[key]), by=at, back=facing < 0)
        before = key
    a, b = R.raise_angles(arms, up)
    for key, axis, deg in (("lower", 1, a), ("upper", -1, a + b), ("head", 1, b)):
        car.part(names[key], "hinge", (axis * facing, 0, 0), open_deg=round(float(deg), 2), seconds=4.0, group="pantograph")


def deflector(car, z, y0=.17, y1=.86, wide=2.3, node="vehicle"):
    """The plate before the first wheels that pushes things off the rails."""
    car.m.tag = "rail.under"
    rows = []
    for x in np.linspace(-1, 1, K.SIDES(9, 5)):
        zz = z - .42 * abs(x) ** 1.8
        rows.append([(x * wide / 2, y0 + .03 * abs(x), zz), (x * wide / 2, y0 + .28, zz + .06), (x * wide / 2, y1, zz - .10), (x * wide / 2, y1, zz - .14), (x * wide / 2, y0 + .28, zz + .03), (x * wide / 2, y0 + .03 * abs(x), zz - .03)])
    car.add(node, [("metal_dark", loft(rows, sharp=30))])


def light_points(car, x, y):
    for s, n in ((1, "l"), (-1, "r")):
        car.point(f"light_low_{n}", car.front(s * x, y)[0])


def nose_hatch(car, field, top, colour, y, z, chamber=(.42, .70, 1.28), squash=(.9, .72), face=9.0):
    """The lid in the nose, hung at its upper edge, with the coupler behind it that comes out to `face`."""
    car.m.tag = "rail.coupler"
    parts = K.gather(K.shell(car.base, [Out(Grow(field, -.004))], [(None, colour)], .022))
    p, n = car.front(0, top)
    node = car.m.node("nose_hatch", p - n * .02)
    car.add(node, parts, both=True)
    car.part(node, "hinge", (-1, 0, 0), open_deg=100, seconds=3.0)
    at = (0, y, z)
    node = car.m.node("coupler_unit_front", at)
    q = K.gather(R.coupler(.30))
    car.add(node, {k: (v[0] * [*squash, 1], v[1], v[2]) for k, v in q.items()}, by=at)
    car.part(node, "slide", (0, 0, 1), open_m=round(face - z, 3), seconds=5.0)
    car.point("coupler_front", (0, y, face))
    w, y0, y1 = chamber
    ring = [(-w, y0), (w, y0), (w, y1), (-w, y1)]
    car.add("vehicle", [("metal_dark", K.edge_wall(ring, z - .52, z + .06)), ("metal_dark", flat(ring, z - .52, "z", 1))])
    f = car.d.FLOOR
    if y1 > f:  # it stands above the cab's floor: a step at the driver's feet covers it
        car.add("vehicle", [("cab_wall", plain((2 * w + .04, y1 + .015 - f, .62), (0, (f + y1 + .015) / 2, z - .23), ("-y", "+z")))])
