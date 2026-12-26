"""Inside a van: a cab for two at van height, a wall behind it and the load space."""
import numpy as np
from cabin import cushion_block, head_rest, interp_dir, pad, picture, seat_path, stitch
from closures import flip, lining
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from outside_parts import FRONT, run_flip
from panel import Relief, contour, join, sweep
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view, unit
from van_body import REAR, emblem, pressed, turned
from van_under import out_of, turn_to


def dress(b):
    d = b.design
    b.model.axes = getattr(b.model, "axes", {})
    steps = [("shell", shell), ("floor", floor), ("dash", dash), ("wheel", wheel), ("console", console), ("seat", lambda q: [seat(q, s) for s in (1, -1)]), ("door_cards", door_cards), ("roof_things", roof_things), ("belts", belts), ("load_bay", wall), ("load_bay", load)]
    for name, step in steps:
        b.model.tag = "cabin." + name
        step(b)
    if b.design.SERVICE:
        import van_service
        van_service.inside(b)


def shell(b):
    L, o, d = b.L, b.outside, b.design
    _, both = out_of(b)
    keep = [Out(Grow(L["door_f"], -.0235)), Half((0, 0, -1), -(d.BULKHEAD + .012)), Half((0, 0, 1), 1.80), o("screen_f", -.020)]
    head = Line(outline([(-.74, 1.05, .06), (.74, 1.05, .06), (.74, -.5, .06), (-.74, -.5, .06)]), plan_view)
    up = Half((0, -1, 0), -1.90)
    both("headliner", lining(b.base, All(*keep, head, up), .040, hem=.004, r=.003))
    both("trim_light", lining(b.base, All(*keep, Any(Out(head), Out(up), r=0), Half((0, -1, 0), -1.255)), .044, hem=.030, r=.004))
    both("plastic", lining(b.base, All(*keep, Half((0, 1, 0), 1.255), Half((0, -1, 0), -.36)), .048, hem=.030, r=.004))


def floor(b):
    m, d = b.model, b.design
    add, both = out_of(b)
    y = d.FLOOR
    rows = []
    for z, yy in ((1.735, 1.05), (1.735, .66), (1.665, .52), (1.560, y + .012), (1.52, y), (1.215, y), (1.205, y), (.80, y), (d.BULKHEAD + .015, y)):
        x1 = .672 if z > 1.21 else .955
        rows.append([(x, yy, z) for x in (0, .25, .50, x1 - .03)] + [(x1, yy + .01, z), (x1 + (.0 if z > 1.21 else .006), yy + (.10 if z > 1.21 else -.02), z)])
    both("mat", turn_to(loft(rows, closed_across=False, caps=False, sharp=50), (0, 1, -.4)))
    # the wheel's housing seen from the cab
    prof = [(.06, .676), (.375, .676), (.420, .690), (.440, .725), (.440, .962)]
    both("carpet", flip(move(lathe(prof, 20, 50, arc=150, start=104), (0, d.HUB_Y, d.HUBS[0]), spin("x", -180))))
    # step plate in the door
    both("plastic", box((.085, .018, .62), .006, 1, (.958, y + .004, .830)))
    both("chrome", brick((.050, .003, .40), .001, (.960, y + .0140, .830)))
    # rubber mats with ribs
    for z in np.arange(.60, 1.45, .055):
        both("rubber", brick((.40, .005, .012), .0015, (.4375, y + .002, z)))
    # pedals and the rest for the left foot
    x = d.HIP_F[0]
    for px, w, h, yy, z in ((x - .150, .052, .130, y + .130, 1.605), (x - .040, .080, .062, y + .150, 1.575), (x + .070, .080, .062, y + .150, 1.575)):
        turn = spin("x", 34)
        m.add("vehicle", "metal", *move(box((w, h, .008), .003, 1), (px, yy, z), turn))
        for k in np.linspace(-.36, .36, 4 if h > .1 else 3):
            m.add("vehicle", "rubber", *move(brick((w * .82, .009, .005), .002), np.array((px, yy, z)) + turn @ np.array([0, h * k, -.006]), turn))
        m.add("vehicle", "metal_dark", *rod((px, yy + .02, z + .008), (px, yy + .24, z + .100), .008, 6))


def dash_rows(xs, b=None):
    """Sections of the dash across the cab; with a body given, its ends stay inside the pillars."""
    prof = [(1.280, 1.818), (1.296, 1.765), (1.293, 1.705), (1.277, 1.660), (1.250, 1.646), (1.205, 1.651), (1.198, 1.660), (1.150, 1.657), (1.143, 1.666), (1.060, 1.670), (.980, 1.695), (.900, 1.725), (.780, 1.740)]
    rows = []
    for x in xs:
        a = abs(x)
        back = -.060 * max(0, (a - .60) / .32) ** 2.0  # the ends come back towards the doors, under the pillars
        drop = .050 * max(0, (a - .45) / .47) ** 2.0
        rows.append([(x, yy - drop * (yy > 1.19), z + back * (1.0 if z > 1.64 else .3) - (.035 * max(0, (a - .5) / .42) ** 2 if z > 1.75 else 0)) for yy, z in prof])
    rows = np.array(rows)
    if b is not None:
        for q in rows.reshape(-1, 3):
            most = b.at(q[2] + .01, q[1])[0][0] - .058
            q[0] = np.sign(q[0]) * min(abs(q[0]), most)
    return rows


def face(x, y):
    a = abs(x)
    return float(np.interp(y, [.98, 1.060, 1.143, 1.150, 1.198, 1.205, 1.250], [1.695, 1.670, 1.666, 1.657, 1.660, 1.651, 1.646])) - .060 * max(0, (a - .60) / .32) ** 2.0


def dash(b):
    m, d = b.model, b.design
    rows = dash_rows(np.array([-.915, -.86, -.76, -.60, -.42, -.24, 0, .24, .42, .60, .76, .86, .915]), b)
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=38)
    if n[np.argmax(p[:, 1])][1] < 0:
        n, t = -n, t[:, ::-1]
    col = np.array([np.abs(rows.reshape(-1, 3) - q).sum(1).argmin() % rows.shape[1] for q in p])
    band, top = np.isin(col[t], (6, 7)).all(1), np.isin(col[t], range(6)).all(1)
    m.add("vehicle", "dash_pad", p, n, t[top]), m.add("vehicle", "gloss_black", p, n, t[band]), m.add("vehicle", "plastic", p, n, t[~band & ~top])
    from mapbox_earcut import triangulate_float64
    for x in (-.915, .915):
        r = dash_rows([x], b)[0]
        c = triangulate_float64(r[:, 1:], np.array([len(r)], np.uint32)).reshape(-1, 3).astype(int)
        f = np.cross(r[c[:, 1]] - r[c[:, 0]], r[c[:, 2]] - r[c[:, 0]])
        m.add("vehicle", "plastic", r, np.tile([np.sign(x), 0, 0], (len(r), 1)), np.where(f[:, :1] * x > 0, c, c[:, ::-1]))  # closes each end
    turn = spin("y", 180)
    # air vents
    for x, w in ((.800, .110), (-.800, .110), (.205, .110), (-.205, .110)):
        y = 1.100
        z = face(x, y)
        m.add("vehicle", "gloss_black", *move(slab(rounded(w, .062, .014), .010, .003, 1), (x, y, z + .004), turn))
        edge = outline([(-w / 2 + .002, -.029, .012), (w / 2 - .002, -.029, .012), (w / 2 - .002, .029, .012), (-w / 2 + .002, .029, .012)])
        line = np.column_stack([x - edge[:, 0], y + edge[:, 1], np.full(len(edge), z - .0064)])
        m.add("vehicle", "chrome", *sweep_line(np.concatenate([line, line[:1]]), ring(.0014, 4), up=(0, 0, 1)))
        for k in (-.018, -.006, .006, .018):
            m.add("vehicle", "plastic", *move(brick((w - .014, .0018, .013), .0006), (x, y + k, z - .0065), spin("x", 14)))
    # climate row, switches, gear lever on its console
    z = face(0, 1.06)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.250, .048, .010), .006, .002, 1), (0, 1.060, z + .002), turn))
    for x in (-.095, 0, .095):
        m.add("vehicle", "chrome", *move(lathe([(0, .020), (.0155, .020), (.0175, .018), (.0182, 0)], 20, 40), (x, 1.060, z - .003), spin("y", 90)))
    for k in range(6):
        m.add("vehicle", "plastic", *brick((.024, .015, .006), .0015, (-.075 + .030 * k, 1.120, face(0, 1.12) - .002)))
    m.add("vehicle", "lamp_brake_none", *brick((.026, .012, .006), .0015, (0, 1.1735, face(0, 1.17) - .003)))
    m.add("vehicle", "plastic", *box((.230, .190, .150), .030, 2, (0, .965, 1.655)))
    at = np.array([0, 1.005, 1.580])
    m.add("vehicle", "leather", *move(loft([ring(r, 12)[:, [0, 1]] @ np.array([[1, 0, 0], [0, 0, 1.0]]) + [0, yy, 0] for r, yy in ((.040, .000), (.026, .030), (.012, .062))], caps=False, sharp=70), at, spin("x", -42)))
    m.add("vehicle", "chrome", *move(rod((0, .055, 0), (0, .125, 0), .0065, 8), at, spin("x", -30)))
    m.add("vehicle", "leather", *move(lathe([(0, .060), (.014, .057), (.023, .042), (.024, .022), (.015, .004), (.008, 0)], 14, 60), at + spin("x", -30) @ np.array([0, .115, 0]), spin("x", -30) @ spin("z", 90)))
    # glove box and an open shelf above it
    q = outline([(-.690, .965, .02), (-.320, .965, .02), (-.320, 1.135, .02), (-.690, 1.135, .02)])
    line = np.column_stack([q[:, 0], q[:, 1], [face(x, y) - .0006 for x, y in q]])
    m.add("vehicle", "gloss_black", *sweep_line(np.concatenate([line, line[:1]]), ring(.0018, 4), up=(0, 0, 1)))
    m.add("vehicle", "chrome", *brick((.070, .013, .008), .002, (-.505, 1.105, face(-.5, 1.105) - .004)))
    m.add("vehicle", "gloss_black", *move(slab(rounded(.46, .050, .014), .004, .0015, 1), (-.505, 1.228, face(-.5, 1.228) + .001), turn))
    # instruments
    cx, cy, cz = d.CLUSTER
    lean = spin("x", 18)
    turn = lean @ spin("y", 180)
    cw, ch = .300, .098
    hood = []
    for zz, k in ((-.020, 1.0), (.008, 1.05), (.034, .96), (.056, .74)):
        a = rounded(cw * k + .012, ch * (k if zz > .05 else 1) + .012, .030)
        hood.append(np.column_stack([-a[:, 0], a[:, 1], np.zeros(len(a))]) @ lean.T + np.array([cx, cy, cz]) + lean @ np.array([0, 0, zz]))
    m.add("vehicle", "plastic", *loft(hood, caps=False, sharp=50))
    inner = [np.column_stack([-a[:, 0], a[:, 1], np.zeros(len(a))]) for a in (rounded(cw + .012, ch + .012, .030), rounded(cw, ch, .026), rounded(cw - .004, ch - .004, .024))]
    p, n, t = loft([q @ lean.T + np.array([cx, cy, cz]) + lean @ np.array([0, 0, zz]) for q, zz in zip(inner, (-.020, -.019, .001))], caps=False, sharp=50)
    m.add("vehicle", "plastic", *((p, n, t) if ((p - np.array([cx, cy, cz])) * n).sum() < 0 else (p, -n, t[:, ::-1])))
    m.add("vehicle", "plastic", *box((.20, .06, .06), .012, 1, (cx, cy - .060, cz + .028)))
    picture(m, "vehicle", "dash", (cx, cy, cz), turn, (cw, ch), (0, 0, 1, 1), .024)
    axis = turn[:, 2]
    m.axes["needle_speed"] = m.axes["needle_rpm"] = axis
    for node, x in (("needle_speed", .090), ("needle_rpm", -.090)):
        at = np.array([cx, cy, cz]) + turn @ np.array([-x, -.0035, .0022])
        m.node(node, at)
        needle = move(slab([(-.0016, -.009), (.0016, -.009), (.0006, .032), (-.0006, .032)], .0010), at, turn @ spin("z", 125))
        m.add(node, "dash", needle[0], needle[1], needle[2], np.tile([.5, .985], (len(needle[0]), 1)))
        m.add(node, "gloss_black", *move(lathe([(0, .0035), (.0055, .003), (.0062, 0)], 12, 40), at, turn @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])))
    # screen in the middle
    turn = spin("x", 8) @ spin("y", 180)
    at = np.array(d.SCREEN)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.262, .158, .012), .011, .003, 1), at - turn[:, 2] * .0105, turn))
    m.add("vehicle", "plastic", *box((.14, .08, .040), .01, 1, at + [0, -.02, .026]))
    picture(m, "vehicle", "screen", at + turn[:, 2] * .0007, turn, (.248, .144), (0, 0, 1, 1), .006)


def wheel(b):
    m, d = b.model, b.design
    hub = np.array(d.HIP_F) + d.WHEEL_AT
    R = d.WHEEL_R
    turn = spin("x", np.degrees(d.WHEEL_TILT)) @ spin("y", 180)  # local +Z to the driver, +Y up the rim
    node = m.node("steering_wheel", hub)
    m.axes["steering_wheel"] = turn[:, 2]
    a = np.linspace(0, 2 * np.pi, 45)
    line = np.column_stack([R * np.cos(a), R * np.sin(a), np.zeros(45)])
    line[-1] = line[0]
    m.add(node, "leather", *move(sweep_line(line, ring(.0145, 9) * [1.0, 1.12], up=(0, 0, 1), sharp=80), hub, turn))
    stitch(m, node, (line * (R - .0148) / R) @ turn.T + hub, -(line @ turn.T) / R)
    middle = curve([(-.062, .034), (0, .046), (.062, .034), (.070, -.006), (.044, -.054), (0, -.064), (-.044, -.054), (-.070, -.006)], .018, closed=True)[:-1]
    m.add(node, "dash_pad", *move(slab(middle, .040, .014, 2), hub + turn @ np.array([0, 0, -.028]), turn))
    m.add(node, "chrome", *move(emblem(.040), hub + turn @ np.array([0, 0, .0121]), turn))
    for s in (1, -1):
        spoke = [[(s * .050, .024, -.012), (s * .050, -.022, -.012), (s * .050, -.022, -.024), (s * .050, .024, -.024)], [(s * .115, .016, -.010), (s * .115, -.016, -.010), (s * .115, -.016, -.022), (s * .115, .016, -.022)], [(s * (R - .006), .020, -.002), (s * (R - .006), -.016, -.002), (s * (R - .006), -.016, -.012), (s * (R - .006), .020, -.012)]]
        m.add(node, "gloss_black", *move(loft(spoke, sharp=40), hub, turn))
        for dx, dy in ((.090, .007), (.120, .007), (.090, -.009), (.120, -.009)):
            m.add(node, "plastic", *move(brick((.022, .012, .005), .0016), hub + turn @ np.array([s * dx, dy, -.0072]), turn))
        m.node("grip_l" if s < 0 else "grip_r", hub + turn @ np.array([s * R * .985, -.035, .012]), node)
    low = [[(-.024, -.050, -.012), (.024, -.050, -.012), (.024, -.050, -.022), (-.024, -.050, -.022)], [(-.020, -.120, -.010), (.020, -.120, -.010), (.020, -.120, -.020), (-.020, -.120, -.020)], [(-.030, -(R - .006), -.002), (.030, -(R - .006), -.002), (.030, -(R - .006), -.012), (-.030, -(R - .006), -.012)]]
    m.add(node, "gloss_black", *move(loft(low, sharp=40), hub, turn))
    shroud = [np.column_stack([a_[:, 0], a_[:, 1], np.full(len(a_), z)]) for a_, z in ((rounded(.090, .080, .03), -.034), (rounded(.125, .105, .035), -.075), (rounded(.130, .110, .03), -.200))]
    m.add("vehicle", "plastic", *move(loft(shroud, sharp=50), hub, turn))
    for s in (1, -1):
        way = curve([(s * .050, .012, -.062), (s * .110, .030, -.058), (s * .172, .042, -.052)], .03)
        m.add("vehicle", "plastic", *move(sweep_line(way, ring(.0070, 7) * [1.0, .7], up=(0, 0, 1), scale=np.linspace(.8, 1.35, len(way)), sharp=70), hub, turn))


def console(b):
    """A box between the seats: papers, bottles, a lid to rest the arm on."""
    m, d = b.model, b.design
    y = d.FLOOR
    m.add("vehicle", "plastic", *box((.250, .300, .420), .025, 2, (0, y + .150, .930)))
    m.add("vehicle", "leather", *move(cushion_block((.235, .055, .300), 5, 7, .012), (0, y + .325, .880)))
    for x in (-.058, .058):
        m.add("vehicle", "chrome", *move(lathe([(.036, .0035), (.0405, .003), (.042, 0)], 24, 40), (x, y + .301, 1.090), spin("z", 90)))
        m.add("vehicle", "rubber", *move(lathe([(0, .0012), (.036, .0012), (.0365, .0030)], 20, 40), (x, y + .300, 1.090), spin("z", 90)))


def seat(b, s):
    m, d = b.model, b.design
    hip = np.array(d.HIP_F) * [s, 1, 1]
    side = np.array([1.0, 0, 0])
    rows = [(.352, -.118, .92, .1, .030), (.346, -.088, .98, .35, .070), (.322, -.064, 1.0, .7, .095), (.262, -.046, 1.0, 1, .112), (.180, -.036, 1.0, 1, .116), (.095, -.036, 1.0, 1, .112), (.010, -.046, 1.0, .9, .100), (-.075, -.058, .97, .5, .085), (-.110, -.070, .93, .1, .050)]
    way = np.gradient(np.array([(z, y) for z, y, *_ in rows]), axis=0)
    cushion = []
    for (z, y, w, bs, th), (dz, dy) in zip(rows, way):
        nn = unit(np.array([0, dz, -dy]))
        cushion.append((hip + [0, y, z], nn if nn[1] > 0 else -nn, side, w, bs, th))
    _, back = seat_path(hip)
    back = [(c + [0, 0, -.012], n, w0, w, bs, th) for c, n, w0, w, bs, th in back]
    for path, bolster in ((cushion, .034), (back, .050)):
        sides, middle, lines = pad(path, .248, .1, bolster, None, None)
        m.add("vehicle", "leather", *sides)
        m.add("vehicle", "fabric", *middle)
        nn = np.array([r[1] for r in path])
        for line in lines:
            at = curve(line[1:-1], .03)
            stitch(m, "vehicle", curve(line[1:-1] + nn[1:-1] * .0012, .03), interp_dir(nn[1:-1], line[1:-1], at))
    head_rest(m, "vehicle", hip + [0, 0, -.012])
    # arm rest towards the middle, pedestal, lever
    m.add("vehicle", "leather", *move(cushion_block((.060, .055, .300), 5, 6, .008), hip + [-s * .275, .235, .055]))
    m.add("vehicle", "plastic", *rod(hip + [-s * .235, .230, -.075], hip + [-s * .300, .230, -.075], .028, 12))
    m.add("vehicle", "plastic", *box((.44, .060, .38), .012, 1, hip + [0, -.180, .115]))
    m.add("vehicle", "metal_dark", *loft([[(hip[0] + x, y, hip[2] + z) for x, z in ((-w, -l + .10), (w, -l + .10), (w, l + .10), (-w, l + .10))] for y, w, l in ((d.FLOOR - .01, .19, .19), (d.FLOOR + .10, .17, .16), (hip[1] - .205, .19, .18))], sharp=40))
    m.add("vehicle", "plastic", *move(box((.012, .020, .080), .004, 1), hip + [s * .262, -.120, .10]))
    m.add("vehicle", "plastic", *move(lathe([(0, .010), (.026, .010), (.030, .005), (.030, 0)], 16, 40), hip + [s * .258, -.060, -.075], np.eye(3) * [s, 1, s]))
    m.node("seat_driver" if s > 0 else "seat_front", hip)
    q = hip + [-s * .250, -.040, -.030]
    m.add("vehicle", "plastic", *move(box((.018, .075, .030), .005, 1), q, spin("x", 20)))
    m.add("vehicle", "lamp_brake_none", *move(brick((.012, .010, .020), .002), q + [0, .037, .013], spin("x", 20)))


def door_cards(b):
    m, L, d = b.model, b.L, b.design
    node = "door_fl"
    flat = lambda q: Line(outline(q), side_view)
    card = All(Grow(L["door_f"], -.0355), Half((0, 1, 0), 1.258))
    z1, z0 = 1.560, .520
    arm = flat([(1.40, .985, .03), (1.38, 1.040, .03), (.58, 1.040, .03), (.58, .965, .03)])
    upper = flat([(1.57, 1.155, .04), (1.57, 1.5, .01), (.45, 1.5, .01), (.45, 1.155, .04)])
    pocket = flat([(1.17, .400, .04), (1.17, .600, .05), (.60, .600, .06), (.60, .400, .04)])
    reliefs = [Relief(arm, [(-.030, .050), (-.012, .046), (.0, .010), (.012, 0)]), Relief(upper, [(-.06, .012), (-.012, .010), (.004, 0)]), Relief(pocket, [(-.05, .050), (-.014, .044), (.0, .004), (.006, 0)])]
    p, n, t = lining(b.base, card, .056, reliefs, hem=.022, r=.004, error=.0009)
    c, k = p[t].mean(1), unit(n[t].mean(1))
    soft = arm(c, k)[0] < -.004
    m.both(node, "leather", p, n, t[soft]), m.both(node, "plastic", p, n, t[~soft])
    def place(z, y, depth):
        q, k_ = b.at(z, y)
        return q - k_ * depth, -k_
    line = curve([(1.50, 1.135), (1.05, 1.135), (.55, 1.135)], .10)
    m.both(node, "chrome", *sweep_line(np.array([place(z, y, .0575)[0] for z, y in line]), np.array([(-.003, -.002), (.003, -.002), (.003, .002), (-.003, .002)]), up=(0, 1, 0)))
    places = b.model.places = getattr(b.model, "places", {})
    zh, yh = d.HANDLES[0]
    hq, hk = b.at(zh, yh)
    zc, yc = d.PULL_Z, d.PULL_Y
    spot = dict(handle=hq + hk * .022, pull=place(zc, yc + .045, .096)[0], release=place(d.RELEASE_Z, 1.090, .062)[0], edge=place(z0 - .010, 1.25, .030)[0])
    places[node], places["door_fr"] = spot, {a: v * [-1, 1, 1] for a, v in spot.items()}
    ends = [place(zc + q * .095, yc + .045, dd)[0] for q, dd in ((1, .055), (.72, .090), (0, .096), (-.72, .090), (-1, .055))]
    m.both(node, "gloss_black", *sweep_line(curve(ends, .03), ring(.0090, 7) * [.8, 1.5], up=(0, 1, 0), sharp=70))
    q, k = place(d.RELEASE_Z, 1.090, .0565)
    m.both(node, "gloss_black", *move(slab(rounded(.110, .042, .016), .006, .002, 1), q, aim(k)))
    m.both(node, "chrome", *move(box((.080, .016, .008), .003, 1), q + k * .013, aim(k)))
    for j in range(2):
        m.both(node, "gloss_black", *brick((.020, .006, .030), .002, place(1.02 - .045 * j, 1.028, .085)[0] + [0, .010, 0]))
    q, k = place(1.080, .760, .0565)
    turn = aim(k)
    m.both(node, "mesh", *move(lathe([(0, .004), (.055, .0045), (.066, .003), (.072, .006), (.078, .004), (.080, 0)], 26, 40), q, np.stack([turn[:, 2], turn[:, 0], turn[:, 1]], 1)))


def roof_things(b):
    m, d = b.model, b.design
    add, both = out_of(b)
    under = lambda x, z, depth: (lambda q: (q[0] - q[1] * depth, -q[1]))(b.at(x, z, plan_view, (0, 1, 0)))
    # sun visors, a shelf over the screen, lamp
    p, n = under(.400, .905, .066)
    turn = np.stack([np.array([1.0, 0, 0]), unit(np.cross(n, (1.0, 0, 0))), n], 1)
    turn[:, 1] = np.cross(turn[:, 2], turn[:, 0])
    both("headliner", move(slab(rounded(.420, .160, .030), .018, .007, 2), p - n * .004, turn))
    p, n = under(0, .640, .041)
    turn = np.stack([np.array([1.0, 0, 0]), np.cross(n, (1.0, 0, 0)), n], 1)
    add("trim_light", move(slab(rounded(.170, .120, .025), .012, .004, 1), p, turn))
    for x in (-.045, .045):
        add("lamp_cabin", move(slab(rounded(.060, .042, .010), .003, .001, 1), p + n * .0115 + [x, 0, 0], turn))
    # handles on the pillars of the screen, to climb in
    pts = []
    for z, y, depth in ((1.150, 1.560, .046), (1.130, 1.590, .078), (1.060, 1.660, .086), (.990, 1.720, .078), (.970, 1.750, .046)):
        q, k = b.at(z + .055, y + .055)
        pts.append(q - k * depth)
    both("plastic", sweep_line(curve(pts, .04), ring(.0110, 8), up=(1, 0, 0), sharp=70))


def belts(b):
    m = b.model
    _, both = out_of(b)
    d = b.design
    def inner(z, y, depth):
        q, k = b.at(z, y)
        return q - k * depth
    top, low = inner(.452, 1.640, .064), inner(.452, .62, .070)
    line = curve([top + [0, .010, 0], (top + low) / 2 - [.004, 0, 0], low], .12)
    both("belt", sweep_line(line, np.array([(-.023, -.0007), (.023, -.0007), (.023, .0007), (-.023, .0007)]), up=(1, .2, 0)))
    both("plastic", box((.022, .055, .062), .008, 1, top + [.004, .012, 0]))
    both("plastic", box((.030, .060, .085), .008, 1, low + [.006, -.010, 0]))


def section(b, z, inset, y0):
    """Half outline of the inside at z: from the floor up the wall and over the roof, (x, y)."""
    pts = []
    for y in np.linspace(y0, 2.02, 9):
        q, k = b.at(z, y)
        pts.append((q[0] - inset, y))
    for x in (.80, .70, .50, .25, 0):
        q, k = b.at(x, z, plan_view, (0, 1, 0))
        pts.append((x, q[1] - inset))
    return np.array(pts)


def wall(b):
    """The wall between cab and load, with a window."""
    d = b.design
    add, both = out_of(b)
    z = d.BULKHEAD
    half = section(b, z, .046, d.FLOOR)
    x0, y0, y1 = .560, 1.380, 1.860
    low = half[half[:, 1] <= y0 + 1e-6]
    e = lambda y: float(np.interp(y, half[:9, 1], half[:9, 0]))
    ring_low = np.concatenate([[(0, d.FLOOR)], low, [(e(y0), y0), (0, y0)]])
    ring_side = np.concatenate([[(x0, y0)], [(e(q), q) for q in np.linspace(y0, y1, 5)], [(x0, y1)]])
    ring_top = np.concatenate([[(0, y1), (e(y1), y1)], half[(half[:, 1] > y1 + .01)]])
    for q in (ring_low, ring_side, ring_top):
        part = slab(q, .018, 0)
        both("trim_light", move(part, (0, 0, z - .009)))
    p, n, t = slab(rounded(x0 * 2 + .004, y1 - y0 + .004, .0), .005, 0) if False else slab([(-x0, y0), (x0, y0), (x0, y1), (-x0, y1)], .005, 0)
    add("glass_side", (p + [0, 0, z - .0025], n, t))
    edge = np.array([(-x0, y0, z), (x0, y0, z), (x0, y1, z), (-x0, y1, z), (-x0, y0, z)])
    add("rubber", sweep_line(edge, np.array([(-.016, -.014), (.016, -.014), (.016, .014), (-.016, .014)]), up=(0, 0, 1)))
    # pressed ribs keep the sheet stiff
    for y in (.62, .84, 1.06, 1.26):
        both("trim_light", box((.80, .040, .034), .010, 1, (.44, y, z)))


def load(b):
    m, L, d = b.model, b.L, b.design
    add, both = out_of(b)
    y, z0, z1 = d.LOAD
    o = b.outside
    span = [Half((0, 0, 1), z0), Half((0, 0, -1), -z1 - .045), Out(Grow(All(L["leaf"], REAR, r=0), -.026)), Half((0, -1, 0), -y)]
    slide = Out(Grow(L["slide"], -.0235))
    low = Half((0, 1, 0), 1.235)
    for field, side in ((All(*span), 1), (All(*span, slide), -1)):
        f = (lambda q: q) if side > 0 else turned
        m.add("vehicle", "paint", *f(lining(b.base, field, .028, hem=.018, r=.003)))
        if d.SERVICE != "ambulance":
            m.add("vehicle", "trim_light", *f(lining(b.base, All(field, low), .044, hem=.012, r=.002)))
    # floor boards with ribs, the housings of the rear wheels, the lamp and the rings
    add("rubber" if d.SERVICE != "ambulance" else "headliner", box((1.90, .040, z0 - z1 - .03), .006, 1, (0, y - .020, (z0 + z1) / 2)))
    if d.SERVICE != "ambulance":
        for x in np.arange(-.60, .61, .10):
            add("rubber", brick((.022, .004, z0 - z1 - .14), .0015, (x, y + .0015, (z0 + z1) / 2)))
    both("metal_dark" if d.SERVICE != "ambulance" else "headliner", box((.28, .24, .92), .05, 2, (.845, y + .110, d.HUBS[1])))
    add("metal", box((1.70, .030, .060), .006, 1, (0, y + .004, z1 - .012)))
    if d.SERVICE != "ambulance":
        for z in (-.86 if False else -.90, -1.30, -1.72, -2.12):
            for side in (1, -1):
                pillar(b, z, side)
        for z in (.04, -.42):
            pillar(b, z, 1)
        for z in (.10, -.45, -1.02, -1.60, -2.18):
            pts = []
            for x in np.linspace(-.80, .80, 9):
                q, k = b.at(abs(x), z, plan_view, (0, 1, 0))
                pts.append((q - k * .040) * [np.sign(x) if x else 1, 1, 1])
            add("paint", sweep_line(np.array(pts), np.array([(-.026, -.012), (.026, -.012), (.020, .010), (-.020, .010)]), up=(0, -1, 0), sharp=40))
        for z in (.25, -.55, -2.25):
            both("chrome", pipe([(.86, y + .002, z - .022), (.86, y + .030, z - .018), (.86, y + .036, z), (.86, y + .030, z + .018), (.86, y + .002, z + .022)], .0045, 5, .02))
        for z in (-.20, -1.35):
            q, k = b.at(0, z, plan_view, (0, 1, 0))
            add("lamp_cabin", box((.260, .012, .060), .004, 1, q - k * .042))


def pillar(b, z, side):
    """A folded rib of the body's side."""
    pts = []
    for y in np.linspace(b.design.LOAD[0] + .05 if abs(z - b.design.HUBS[1]) > .48 else .82, 2.06, 8):
        q, k = b.at(z, y)
        pts.append(q - k * .040)
    part = sweep_line(np.array(pts), np.array([(-.034, -.012), (.034, -.012), (.026, .012), (-.026, .012)]), up=(-1, 0, 0), sharp=40)
    b.model.add("vehicle", "paint", *(part if side > 0 else turned(part)))
