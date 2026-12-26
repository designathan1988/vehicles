"""The inside of a five-seat car: trim, dash, wheel, pedals, console, seats, belts, load bay."""
import numpy as np
from closures import flip, lining
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from model import smooth
from outside_parts import FRONT, emblem, run_flip
from panel import Relief, contour, join, panel, sweep
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view, unit


def dress(b):
    from fit import fitted
    for step in (shell, floor, dash, wheel, console, lambda q: [front_seat(q, s) for s in (1, -1)], bench, door_cards, roof_things, belts, load_bay):
        name = step.__name__ if step.__name__ != "<lambda>" else "seat"
        b.model.tag = "cabin." + name
        getattr(b.design, name, step)(fitted(b, name))  # a design may bring its own


def stitch(m, node, line, up, mirror=False, width=.0050, material="leather"):
    """A seam: a narrow ribbon the shader draws as thread."""
    line = np.asarray(line, float)
    up = np.asarray(up, float) * np.ones_like(line)
    d = unit(np.gradient(line, axis=0))
    s = unit(np.cross(d, up)) * width / 2
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    p = np.concatenate([line - s, line + s]) + np.tile(unit(up) * .0006, (2, 1))
    n = np.tile(unit(up), (2, 1))
    k = len(line)
    i = np.arange(k - 1)
    t = np.concatenate([np.stack([i, i + k, i + 1], 1), np.stack([i + 1, i + k, i + k + 1], 1)])
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if (f * n[t[:, 0]]).sum() < 0:
        t = t[:, ::-1]
    uv = np.concatenate([np.column_stack([way, np.zeros(k)]), np.column_stack([way, np.ones(k)])])
    (m.both if mirror else m.add)(node, material, p, n, t, uv, **({"other": None if mirror and node.startswith("door") else node} if mirror else {}), mark=1.0)


def shell(b):
    m, L, o = b.model, b.L, b.outside
    d = b.design
    keep = [Out(Grow(L["door_f"], -.0235)), Out(Grow(L["door_r"], -.0235))]
    span = [Half((0, 0, 1), d.CABIN[0]), Half((0, 0, -1), -d.CABIN[1])]
    clear = [Out(Grow(L[n], .016)) for n in ("arch_f", "arch_r")] if getattr(d, "CLEAR_WELLS", 0) else []  # the lining stops at the wheel housings
    glassy = [o("screen_f", -.020), o("pane_q", -.010), Out(Grow(L["tailgate"], -.026)), *[o(n, -.020) for n in getattr(d, "CUTS", ())]]
    roof = Line(outline(d.HEADLINER), plan_view)
    rise = getattr(d, "TRIM_RISE", 0.0)  # how much higher the windows begin than on the first car
    up = Half((0, -1, 0), -1.05 - rise)
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("headliner", lining(b.base, All(*keep, *span, *glassy, roof, up), .040, hem=.004, r=.003))
    both("trim_light", lining(b.base, All(*keep, *span, *glassy, Any(Out(roof), Out(up), r=0), Half((0, -1, 0), -1.00 - rise)), .043, hem=.030, r=.004))
    both("plastic", lining(b.base, All(*keep, *span, *glassy, Half((0, 1, 0), 1.000 + rise), Half((0, -1, 0), -.24 - getattr(d, "SILL_RISE", getattr(d, "RISE", 0.0))), *clear), .048, hem=.030, r=.004))
    if clear:  # the rear housing seen from the cabin
        wall, k = getattr(d, "WELLS", (.545, .560))[1], d.ARCH / .360
        p, n, t = lathe([(r * k, x) for r, x in ((.06, wall - .004), (.312, wall - .004), (.356, wall + .008), (.376, wall + .041), (.376, .792))], 22, 50, arc=204, start=78)
        both("carpet", flip(move((p, n, t), (0, d.HUB_Y, d.HUBS[1]), spin("x", -180))))


def floor(b):
    m, d = b.model, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    y = d.FLOOR
    # carpet: along the car, each row from the tunnel out to the sill
    rows = []
    for z, yy, tunnel in ((1.052, .66, .70), (1.060, .50, .56), (1.040, .385, .46), (.965, y, .43), (.60, y, .42), (.10, y, .42), (-.28, y, .42), (-.470, y + .004, .42), (-.485, y + .090, .42), (-.50, y + .10, .42)):
        out = .545 if z > .86 else .742
        rows.append([(0, max(tunnel, yy), z), (.085, max(tunnel, yy), z), (.112, max(tunnel - .03, yy), z), (.135, yy + .010, z), (.150, yy, z), (out - .03, yy, z), (out - .008, yy + .008, z), (out, yy + .03 if z <= .86 else yy + .10, z)])
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=55)
    both("carpet", (p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1]))
    # carpet over the wheel housings, up to the dash
    way = [(.742, .775), (.700, .795), (.590, .800), (.553, .845), (.546, .95), (.546, 1.062)]
    wall = [[(x, yy, z) for yy in (y - .01, y + .15, .60, .745)] for x, z in way]
    p, n, t = loft(wall, closed_across=False, caps=False, sharp=50)
    both("carpet", (p, n, t) if (n * [1, 0, 1]) .sum(0) @ np.array([-1, 0, -1.0]) > 0 else (p, -n, t[:, ::-1]))
    # mats
    for (x0, x1, z0, z1) in ((.165, .525, .36, .93), (.165, .60, -.42, -.10)):
        q = outline([(x0, -z1, .04), (x1, -z1, .04), (x1, -z0, .05), (x0, -z0, .05)])
        both("mat", move(slab(q, .008, .004, 1), (0, y, 0), spin("x", -90)))
        r = outline([(x0 + .018, -z1 + .018, .03), (x1 - .018, -z1 + .018, .03), (x1 - .018, -z0 - .018, .04), (x0 + .018, -z0 - .018, .04)])
        line = np.column_stack([r[:, 0], np.full(len(r), y + .0082), -r[:, 1]])
        for s in (1, -1):
            stitch(m, "vehicle", np.concatenate([line, line[:1]]) * [s, 1, 1], (0, 1, 0), material="carpet")
    # scuff plates on the sills
    for z0, z1 in ((-.215, .60), (-.88, -.33)):
        both("plastic", loft([[(.700, y + .012, z), (.735, y + .020, z), (.772, y + .010, z), (.778, y - .030, z)] for z in (z0, (z0 + z1) / 2, z1)], closed_across=False, caps=False, sharp=50) if False else box((.075, .016, z1 - z0), .006, 1, (.742, y + .006, (z0 + z1) / 2)))
        both("chrome", brick((.040, .003, (z1 - z0) * .55), .001, (.746, y + .0148, (z0 + z1) / 2)))
    # pedals and the rest for the left foot
    x = d.HIP_F[0]
    for px, w, h, yy, z in ((x - .140, .052, .130, .400, .985), (x - .040, .085, .062, .428, .965)):
        turn = spin("x", 28)
        m.add("vehicle", "metal", *move(box((w, h, .008), .003, 1), (px, yy, z), turn))
        for k in np.linspace(-.36, .36, 4 if h > .1 else 3):
            m.add("vehicle", "rubber", *move(brick((w * .82, .009, .005), .002), np.array((px, yy, z)) + turn @ np.array([0, h * k, -.006]), turn))
        m.add("vehicle", "metal_dark", *rod((px, yy + .02, z + .008), (px, yy + .20, z + .070), .008, 6))
    m.add("vehicle", "rubber", *move(box((.075, .19, .020), .006, 1), (x + .165, .405, .985), spin("x", 32)))


def dash_rows(xs, face=0.0):
    prof = [(.985, .925), (.900, .957), (.800, .969), (.752, .960), (.737, .942), (.741, .908), (.752, .903), (.748, .862), (.757, .857), (.762, .800), (.790, .742), (.862, .692), (.962, .655), (1.050, .645)]
    rows = []
    for x in xs:
        a = abs(x)
        back = .055 * max(0, (a - .36) / .34) ** 2.0 - .010 * max(0, 1 - a / .30)  # the ends sweep forward to the doors
        rows.append([(x, yy - .010 * (a / .70) ** 2 * (yy > .9), z + back * (1.0 if z < .95 else .2)) for z, yy in prof])
    return np.array(rows)


def dash(b):
    m, d = b.model, b.design
    xs = np.array([-.690, -.655, -.56, -.42, -.24, -.10, .10, .24, .42, .56, .655, .690])
    rows = dash_rows(xs)
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=38)
    if n[np.argmax(p[:, 1])][1] < 0:
        n, t = -n, t[:, ::-1]
    # the strip across the middle of the face is its own material
    col = np.array([np.abs(rows.reshape(-1, 3) - q).sum(1).argmin() % rows.shape[1] for q in p])
    strip_ = np.isin(col[t], (6, 7)).all(1)
    top = np.isin(col[t], (0, 1, 2, 3, 4, 5)).all(1)
    m.add("vehicle", "dash_pad", p, n, t[top])
    m.add("vehicle", "gloss_black", p, n, t[strip_])
    m.add("vehicle", "plastic", p, n, t[~strip_ & ~top])
    seam = dash_rows(np.linspace(-.66, .66, 25))[:, 3]
    stitch(m, "vehicle", seam + [0, .0004, -.002], (0, .8, -.6))
    for x in (-.690, .690):
        r = dash_rows([x])[0]
        from mapbox_earcut import triangulate_float64
        c = triangulate_float64(r[:, 1:], np.array([len(r)], np.uint32)).reshape(-1, 3).astype(int)
        f = np.cross(r[c[:, 1]] - r[c[:, 0]], r[c[:, 2]] - r[c[:, 0]])
        c = np.where((f[:, :1] * x > 0), c, c[:, ::-1])
        m.add("vehicle", "plastic", r, np.tile([np.sign(x), 0, 0], (len(r), 1)), c)
    lean = spin("x", 0)
    face_z = lambda x, y: float(np.interp(y, [.80, .857, .862, .903, .942], [.762, .757, .748, .752, .737])) + (.055 * max(0, (abs(x) - .36) / .34) ** 2.0 - .010 * max(0, 1 - abs(x) / .30))
    # air vents
    turn = spin("y", 180)
    for x, w in ((.600, .105), (-.600, .105), (.068, .118), (-.068, .118)):
        y = .826
        z = face_z(x, y)
        tilt = turn @ spin("y", 0)
        frame = slab(rounded(w, .046, .012), .010, .003, 1)
        m.add("vehicle", "gloss_black", *move(frame, (x, y, z + .004), tilt))
        ringed = outline([(-w / 2 + .002, -.021, .010), (w / 2 - .002, -.021, .010), (w / 2 - .002, .021, .010), (-w / 2 + .002, .021, .010)])
        line = np.column_stack([x - ringed[:, 0], y + ringed[:, 1], np.full(len(ringed), z - .0064)])
        m.add("vehicle", "chrome", *sweep_line(np.concatenate([line, line[:1]]), ring(.0014, 4), up=(0, 0, 1)))
        for k in (-.011, -.0035, .004, .0115):
            m.add("vehicle", "plastic", *move(brick((w - .014, .0018, .013), .0006), (x, y + k, z - .0065), spin("x", 14)))
        m.add("vehicle", "chrome", *brick((.012, .006, .006), .0015, (x, y, z - .015)))
    # climate row
    z = face_z(0, .80)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.225, .040, .010), .006, .002, 1), (0, .768, z + .010), turn @ spin("x", -14)))
    for x in (-.085, .085):
        m.add("vehicle", "chrome", *move(lathe([(0, .020), (.0145, .020), (.0165, .018), (.0172, 0)], 20, 40), (x, .768, z + .004), spin("y", 90) @ spin("z", -14)))
        m.add("vehicle", "plastic", *move(lathe([(.0178, .014), (.0190, .012), (.0190, .003), (.0178, .001)], 20, 40), (x, .768, z + .004), spin("y", 90) @ spin("z", -14)))
    for k in range(5):
        m.add("vehicle", "plastic", *move(brick((.020, .013, .006), .0015), (-.048 + .024 * k, .768, z + .002), spin("x", 14)))
    # hazard switch
    m.add("vehicle", "lamp_brake_none", *brick((.026, .012, .006), .0015, (0, .793, z - .0035)))
    # glove box: a drawn line and a catch
    q = outline([(-.565, .690, .02), (-.170, .690, .02), (-.170, .790, .02), (-.565, .790, .02)])
    zz = np.interp(q[:, 1], [.655, .692, .742, .800], [.962, .862, .790, .762]) + np.array([face_z(x, .80) - .762 for x in q[:, 0]])
    line = np.column_stack([q[:, 0], q[:, 1], zz - .0004])
    m.add("vehicle", "gloss_black", *sweep_line(np.concatenate([line, line[:1]]), ring(.0016, 4), up=(0, 0, 1)))
    m.add("vehicle", "chrome", *move(brick((.060, .012, .008), .002), (-.365, .772, .772), spin("x", 30)))
    # instrument binnacle
    cx, cy, cz = d.CLUSTER
    turn = spin("x", 14) @ spin("y", 180)
    cw, ch = .300, .098
    hood = []
    for zz, k in ((-.020, 1.0), (.008, 1.05), (.048, .92), (.075, .66)):
        a = rounded(cw * k + .012, ch * (k if zz > .05 else 1) + .012, .030)
        hood.append(np.column_stack([-a[:, 0], a[:, 1], np.full(len(a), 0.0)]) + [0, 0, 0])
        hood[-1] = hood[-1] @ spin("x", 14).T + np.array([cx, cy, cz]) + spin("x", 14) @ np.array([0, 0, zz])
    m.add("vehicle", "plastic", *loft(hood, caps=False, sharp=50))
    inner = [np.column_stack([-a[:, 0], a[:, 1], np.zeros(len(a))]) for a in (rounded(cw + .012, ch + .012, .030), rounded(cw, ch, .026), rounded(cw - .004, ch - .004, .024))]
    r = [q @ spin("x", 14).T + np.array([cx, cy, cz]) + spin("x", 14) @ np.array([0, 0, zz]) for q, zz in zip(inner, (-.020, -.019, .001))]
    p, n, t = loft(r, caps=False, sharp=50)
    m.add("vehicle", "plastic", *((p, n, t) if ((p - np.array([cx, cy, cz])) * n).sum() < 0 else (p, -n, t[:, ::-1])))
    m.add("vehicle", "plastic", *box((.18, .05, .07), .012, 1, (cx, cy - .058, cz + .030)))
    picture(m, "vehicle", "dash", (cx, cy, cz), turn, (cw, ch), (0, 0, 1, 1), .024)
    axis = turn[:, 2]
    m.axes["needle_speed"] = m.axes["needle_rpm"] = axis
    for node, x in (("needle_speed", .090), ("needle_rpm", -.090)):
        at = np.array([cx, cy, cz]) + turn @ np.array([-x, -.0035, .0022])
        m.node(node, at)
        needle = slab([(-.0016, -.009), (.0016, -.009), (.0006, .032), (-.0006, .032)], .0010)
        needle = move(needle, at, turn @ spin("z", 125))
        m.add(node, "dash", needle[0], needle[1], needle[2], np.tile([.5, .985], (len(needle[0]), 1)))
        m.add(node, "gloss_black", *move(lathe([(0, .0035), (.0055, .003), (.0062, 0)], 12, 40), at, turn @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])))
    # screen in the middle
    sx, sy, sz = d.SCREEN
    turn = spin("x", 10) @ spin("y", 180)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.262, .158, .012), .011, .003, 1), np.array([sx, sy, sz]) - turn[:, 2] * .0105, turn))
    m.add("vehicle", "plastic", *box((.12, .06, .050), .01, 1, (sx, sy - .045, sz + .034)))
    picture(m, "vehicle", "screen", np.array([sx, sy, sz]) + turn[:, 2] * .0007, turn, (.248, .144), (0, 0, 1, 1), .006)


def picture(m, node, material, at, turn, size, uv, r):
    q = rounded(size[0], size[1], r)
    from mapbox_earcut import triangulate_float64
    c = triangulate_float64(q, np.array([len(q)], np.uint32)).reshape(-1, 3).astype(int)
    p = np.column_stack([q, np.zeros(len(q))])
    f = np.cross(p[c[:, 1]] - p[c[:, 0]], p[c[:, 2]] - p[c[:, 0]])
    c = np.where(f[:, 2:] > 0, c, c[:, ::-1])
    u = np.column_stack([uv[0] + (q[:, 0] / size[0] + .5) * (uv[2] - uv[0]), uv[1] + (.5 - q[:, 1] / size[1]) * (uv[3] - uv[1])])
    m.add(node, material, p @ turn.T + at, np.tile(turn[:, 2], (len(p), 1)), c, u)


def wheel(b):
    m, d = b.model, b.design
    up_, ahead, tilt, R, hold = getattr(d, "WHEEL", (.2920, .4770, .170, .1845, np.pi / 4))  # fitted to the hands and knees of the man and the woman in carDrive
    hub = np.array(d.HIP_F) + [0, up_, ahead]
    turn = spin("x", np.degrees(tilt)) @ spin("y", 180)  # local +Z to the driver, +Y up the rim
    node = m.node("steering_wheel", hub)
    m.axes["steering_wheel"] = turn[:, 2]
    a = np.linspace(0, 2 * np.pi, 45)
    flat = np.where(np.sin(a) < -.80, .955, 1.0)
    line = np.column_stack([R * np.cos(a), R * np.sin(a) * flat, np.zeros(45)])
    line[-1] = line[0]
    m.add(node, "leather", *move(sweep_line(line, ring(.0145, 9) * [1.0, 1.12], up=(0, 0, 1), sharp=80), hub, turn))
    inner = line * (R - .0148) / R
    stitch(m, node, inner[::1] @ turn.T + hub, -(line @ turn.T) / R)
    pad = curve([(-.058, .032), (0, .044), (.058, .032), (.066, -.006), (.040, -.052), (0, -.062), (-.040, -.052), (-.066, -.006)], .018, closed=True)[:-1]
    m.add(node, "dash_pad", *move(slab(pad, .040, .014, 2), hub + turn @ np.array([0, 0, -.028]), turn))
    m.add(node, "chrome", *move(emblem(.046), hub + turn @ np.array([0, 0, .0121]), turn))
    for s in (1, -1):
        spoke = [[(s * .050, .024, -.012), (s * .050, -.022, -.012), (s * .050, -.022, -.024), (s * .050, .024, -.024)], [(s * .110, .016, -.010), (s * .110, -.016, -.010), (s * .110, -.016, -.022), (s * .110, .016, -.022)], [(s * (R - .006), .020, -.002), (s * (R - .006), -.016, -.002), (s * (R - .006), -.016, -.012), (s * (R - .006), .020, -.012)]]
        m.add(node, "gloss_black", *move(loft(spoke, sharp=40), hub, turn))
        for k, (dx, dy) in enumerate(((.088, .007), (.116, .007), (.088, -.009), (.116, -.009))):
            m.add(node, "plastic", *move(brick((.022, .012, .005), .0016), hub + turn @ np.array([s * dx, dy, -.0075 + .0015 * (k % 2)]), turn))
        m.add(node, "metal", *move(loft([[(s * .070, .012, -.034), (s * .070, -.020, -.034), (s * .070, -.020, -.038), (s * .070, .012, -.038)], [(s * .125, .050, -.030), (s * .135, -.010, -.030), (s * .135, -.010, -.034), (s * .125, .050, -.034)]], sharp=40), hub, turn))
        m.node("grip_l" if s < 0 else "grip_r", hub + turn @ np.array([s * R * np.sin(hold), R * np.cos(hold), .012]), node)
    low = [[(-.024, -.050, -.012), (.024, -.050, -.012), (.024, -.050, -.022), (-.024, -.050, -.022)], [(-.020, -.110, -.010), (.020, -.110, -.010), (.020, -.110, -.020), (-.020, -.110, -.020)], [(-.030, -(R * .955 - .006), -.002), (.030, -(R * .955 - .006), -.002), (.030, -(R * .955 - .006), -.012), (-.030, -(R * .955 - .006), -.012)]]
    m.add(node, "gloss_black", *move(loft(low, sharp=40), hub, turn))
    # column, shroud and stalks stay with the car
    back = -turn[:, 2]
    shroud = [np.column_stack([a_[:, 0], a_[:, 1], np.full(len(a_), z)]) for a_, z in ((rounded(.090, .080, .03), -.034), (rounded(.125, .105, .035), -.075), (rounded(.120, .100, .03), -.19))]
    m.add("vehicle", "plastic", *move(loft(shroud, sharp=50), hub, turn))
    for s in (1, -1):
        way = [(s * .050, .012, -.062), (s * .110, .030, -.058), (s * .165, .042, -.052)]
        m.add("vehicle", "plastic", *move(sweep_line(curve(way, .03), ring(.0070, 7) * [1.0, .7], up=(0, 0, 1), scale=np.linspace(.8, 1.35, len(curve(way, .03))), sharp=70), hub, turn))


def console(b):
    m, d = b.model, b.design
    # body of the console: along the car, section over the tunnel
    rows = []
    for z, y, w in ((.850, .700, .098), (.740, .610, .092), (.640, .560, .085), (.300, .545, .080), (.120, .545, .080), (.115, .600, .080), (-.110, .600, .080), (-.130, .585, .078)):
        rows.append([(-w, .33, z), (-w - .001, y - .030, z), (-w + .006, y - .008, z), (-w + .016, y, z), (w - .016, y, z), (w - .006, y - .008, z), (w + .001, y - .030, z), (w, .33, z)])
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=45)
    v = ((p - [0, .45, .3]) * n * [1, 1, 0]).sum()
    m.add("vehicle", "plastic", *((p, n, t) if v > 0 else (p, -n, t[:, ::-1])))
    m.add("vehicle", "plastic", *box((.156, .255, .014), .005, 1, (0, .458, -.127)))
    # its bright deck, selector, cup holders, switches, arm rest, vents for the back
    m.add("vehicle", "gloss_black", *move(slab(rounded(.118, .330, .012), .006, .002, 1), (0, .5475, .445), spin("x", -92.0)))
    at = np.array([0, .553, .500])
    m.add("vehicle", "chrome", *move(lathe([(.020, .004), (.024, .003), (.025, 0)], 20, 40), at, spin("z", 90)))
    m.add("vehicle", "leather", *move(loft([ring(r, 12)[:, [0, 1]] @ np.array([[1, 0, 0], [0, 0, 1.0]]) + [0, y, 0] for r, y in ((.019, .002), (.013, .022), (.010, .038))], caps=False, sharp=70), at))
    knob = loft([np.column_stack([a[:, 0], np.full(len(a), y), a[:, 1]]) for a, y in ((rounded(.026, .034, .010), .036), (rounded(.034, .052, .014), .050), (rounded(.036, .058, .015), .078), (rounded(.028, .046, .012), .092), (rounded(.012, .022, .005), .096))], sharp=70)
    m.add("vehicle", "leather", *move(knob, at, spin("x", -8)))
    m.add("vehicle", "chrome", *move(brick((.022, .003, .034), .001), at + [0, .097, -.012], spin("x", -8)))
    for z in (.345, .255):
        m.add("vehicle", "chrome", *move(lathe([(.034, .0035), (.0385, .003), (.040, 0)], 24, 40), (0, .552, z), spin("z", 90)))
        cup = lathe([(0, -.050), (.032, -.050), (.034, -.045), (.0345, .003)], 20, 40)
        m.add("vehicle", "rubber", *move(cup, (0, .552, z), spin("z", 90)))
    for x in (-.036, 0, .036):
        m.add("vehicle", "plastic", *brick((.026, .007, .018), .002, (x, .5555, .430)))
    top = cushion_block((.150, .050, .235), 5, 7, .014)
    m.add("vehicle", "leather", *move(top, (0, .622, 0.000)))
    for s in (1, -1):
        line = np.column_stack([np.full(9, s * .058), .6478 - .003 * np.linspace(-1, 1, 9) ** 4, np.linspace(-.105, .105, 9)])
        stitch(m, "vehicle", line, (0, 1, 0))
    for x in (-.034, .034):
        m.add("vehicle", "gloss_black", *move(slab(rounded(.060, .036, .008), .005, .0015, 1), (x, .520, -.132), spin("y", 180)))
        for k in (-.009, 0, .009):
            m.add("vehicle", "plastic", *brick((.050, .0016, .008), .0005, (x, .520 + k, -.139)))


def cushion_block(size, nx, nz, crown):
    """A soft slab: crowned on top, round at the rim."""
    w, h, l = size
    r = min(h * .46, .022)
    rows = []
    for v in np.linspace(-1, 1, nz):
        e = np.sqrt(max(0.0, 1 - max(0, (abs(v) - (1 - 2 * r / l)) / (2 * r / l)) ** 2))
        zz = v * l / 2
        a = rounded(w * (1 - (1 - e) * 2 * r / w), h * (.40 + .60 * e), min(r, h * (.40 + .60 * e) * .48))
        y = a[:, 1] + np.where(a[:, 1] > 0, crown * (1 - (2 * a[:, 0] / w) ** 2) * (1 - v ** 4) * .4, 0)
        rows.append(np.column_stack([a[:, 0], y, np.full(len(a), zz)]))
    return loft(rows, sharp=70)


def pad(rows_path, half, thick, bolster, insert, seams, columns=None):
    """A seat cushion or backrest. rows_path: (place, forward normal, share of width, bolster share) along the seat.
    Returns the bolsters, the insert between the seams, and the seam lines."""
    u = np.array([-1, -.985, -.93, -.84, -.74, -.655, -.60, -.575, -.50, -.25, 0, .25, .50, .575, .60, .655, .74, .84, .93, .985, 1])
    rows = []
    for c, nn, side, w, bs, th in rows_path:
        c, nn = np.asarray(c, float), np.asarray(nn, float)
        x = np.abs(u)
        lift = np.where(x > .60, np.sin(np.clip((x - .60) / .40, 0, 1) * np.pi * .62) / np.sin(np.pi * .62) * bolster * bs, 0.0)
        lift = lift * np.where(x > .93, np.clip((1.0 - x) / .07, 0, 1) ** .5 * .55 + .45, 1)
        lift = lift - .0045 * np.exp(-((x - .587) / .016) ** 2) - .005 * (1 - np.clip(x / .5, 0, 1) ** 2) * 1.0
        front = c + np.outer(u * half * w, side) + np.outer(lift, nn)
        back = c - nn * th
        around = [back + side * half * w * k for k in (.93, .5, -.5, -.93)]
        mid = [c - nn * th * .45 + side * half * w * 1.0]
        mid2 = [c - nn * th * .45 - side * half * w * 1.0]
        rows.append(np.array(list(front) + mid + around + mid2))
    rows = np.array(rows)
    p, n, t = loft(rows, sharp=62)
    k = rows.shape[1]
    flat = rows.reshape(-1, 3)
    from scipy.spatial import cKDTree
    col = cKDTree(flat).query(p)[1] % k
    inner = np.isin(col[t], range(7, 14)).all(1)
    lines = [rows[:, j] for j in (7, 13)]
    return (p, n, t[~inner]), (p, n, t[inner]), lines


def seat_path(hip, back_top=.600):
    """Middle lines of cushion and backrest, measured on the reference people."""
    hip = np.array(hip, float)
    s = np.array([1.0, 0, 0])
    cushion, back = [], []
    for z, y, w, bs, th in ((.372, -.052, .90, .1, .030), (.366, -.012, .97, .35, .070), (.345, .016, 1.0, .7, .100), (.300, .026, 1.0, 1, .118), (.200, .010, 1.0, 1, .118), (.100, -.014, 1.0, 1, .110), (.010, -.036, 1.0, .9, .100), (-.075, -.052, .97, .5, .085), (-.110, -.066, .93, .1, .050)):
        cushion.append((hip + [0, y, z], (z, y), s, w, bs, th))
    for y, z, w, bs, th in ((-.050, -.062, .92, .15, .050), (.010, -.052, .97, .7, .080), (.100, -.072, 1.0, 1, .098), (.200, -.102, 1.0, 1, .102), (.300, -.140, 1.0, 1, .098), (.400, -.180, .97, .9, .088), (.490, -.206, .90, .7, .078), (.555, -.226, .80, .4, .068), (.590, -.243, .70, .1, .050), (.602, -.262, .62, 0, .022)):
        back.append((hip + [0, y, z], (z, y), s, w, bs, th))
    import panel as P
    if not P.COARSE:  # rounder shoulders: their outline is seen against the light
        from scipy.interpolate import PchipInterpolator
        flat = np.array([[c[1] - hip[1], c[2] - hip[2], w, bs, th] for c, _, _, w, bs, th in back])
        ways = np.unique(np.concatenate([np.arange(len(flat)), np.arange(5, len(flat) - 1) + .5]))
        back = [(hip + [0, y, z], (z, y), s, w, bs, th) for y, z, w, bs, th in PchipInterpolator(np.arange(len(flat)), flat)(ways)]
    def normals(rows, up):
        pts = np.array([r[1] for r in rows])
        d = np.gradient(pts, axis=0)
        out = []
        for (c, _, s_, w, bs, th), (dz, dy) in zip(rows, d):
            nn = unit(np.array([0, dz, -dy]))
            nn = nn if nn @ up > 0 else -nn
            out.append((c, nn, s_, w, bs, th))
        return out
    return normals(cushion, np.array([0, 1.0, .1])), normals(back, np.array([0, .1, 1.0]))


def head_rest(m, node, hip, width=.235, mirror=None):
    hip = np.array(hip, float)
    rows = []
    for y, dz, w, th in ((.632, -.268, .80, .028), (.642, -.262, .93, .060), (.690, -.258, 1.0, .088), (.745, -.260, 1.0, .090), (.790, -.268, .94, .066), (.803, -.282, .80, .028)):
        a = rounded(width * w, th, min(th * .46, .032))
        rows.append(np.column_stack([a[:, 0] + hip[0], np.full(len(a), y + hip[1]), a[:, 1] + dz - th / 2 + hip[2] - .010 * (2 * a[:, 0] / width) ** 2 * -1]))
    m.add(node, "leather", *loft(rows, sharp=70))
    for x in (-.055, .055):
        m.add(node, "chrome", *rod(hip + [x, .56, -.285], hip + [x, .645, -.300], .0055, 7))


def quilt(m, node, rows, half, material="leather", count=5):
    """Cross seams on the insert."""


def front_seat(b, s):
    m, d = b.model, b.design
    hip = np.array(d.HIP_F) * [s, 1, 1]
    cu, ba = seat_path(hip)
    for path, bolster in ((cu, .040), (ba, .058)):
        sides, middle, lines = pad(path, .252, .1, bolster, None, None)
        m.add("vehicle", "leather", *sides)
        m.add("vehicle", "fabric", *middle)
        nn = np.array([r[1] for r in path])
        for line in lines:
            stitch(m, "vehicle", curve(line[1:-1] + nn[1:-1] * .0012, .03), interp_dir(nn[1:-1], line[1:-1], curve(line[1:-1], .03)))
    head_rest(m, "vehicle", hip)
    # base, rails, lever, side trim, map pocket
    m.add("vehicle", "plastic", *box((.44, .055, .36), .012, 1, hip + [0, -.128, .135]))
    for x in (-.205, .205):
        m.add("vehicle", "metal_dark", *brick((.034, .028, .50), .004, hip + [x, -.168, .10]))
        m.add("vehicle", "plastic", *box((.022, .085, .36), .008, 1, hip + [x * 1.235, -.075, .120]))
    m.add("vehicle", "plastic", *move(box((.012, .020, .080), .004, 1), hip + [s * .268, -.070, .10]))
    m.add("vehicle", "plastic", *move(lathe([(0, .010), (.026, .010), (.030, .005), (.030, 0)], 16, 40), hip + [s * .262, -.045, -.075], np.eye(3) * [s, 1, s]))
    m.add("vehicle", "leather", *move(box((.30, .20, .012), .005, 1), hip + [0, .215, -.222], spin("x", 18)))
    m.node("seat_driver" if s > 0 else "seat_front", hip)
    # buckle
    q = hip + [-s * .252, -.020, -.030]
    m.add("vehicle", "plastic", *move(box((.018, .075, .030), .005, 1), q, spin("x", 20)))
    m.add("vehicle", "lamp_brake_none", *move(brick((.012, .010, .020), .002), q + [0, .037, .013], spin("x", 20)))


def interp_dir(nn, at, line):
    from scipy.spatial import cKDTree
    d, k = cKDTree(at).query(line, 2)
    w = 1 / np.maximum(d, 1e-6)
    return unit((nn[k] * (w / w.sum(1, keepdims=True))[..., None]).sum(1))


def bench(b):
    m, d = b.model, b.design
    for name, x in (("seat_rear_l", d.HIP_R[0]), ("seat_rear_r", -d.HIP_R[0]), ("seat_rear_c", 0.0)):
        m.node(name, (x, d.HIP_R[1], d.HIP_R[2]))
    for x, half, bol in ((d.HIP_R[0], .225, 1.0), (-d.HIP_R[0], .225, 1.0), (0.0, .118, .25)):
        cu, ba = seat_path((x, d.HIP_R[1], d.HIP_R[2]))
        cu = [(c - [0, 0, .015 * (k < 3)], n, s, w, bs * .7, min(th, .11)) for k, (c, n, s, w, bs, th) in enumerate(cu)]
        for path, bolster in ((cu, .024), (ba, .034)):
            sides, middle, lines = pad([(c, n, s, 1 - (1 - w) * .45, bs, th) for c, n, s, w, bs, th in path], half, .1, bolster * bol, None, None)
            m.add("vehicle", "leather", *sides)
            m.add("vehicle", "fabric", *middle)
            if half > .2:
                nn = np.array([r[1] for r in path])
                for line in lines:
                    stitch(m, "vehicle", curve(line[1:-1] + nn[1:-1] * .0012, .04), interp_dir(nn[1:-1], line[1:-1], curve(line[1:-1], .04)))
        head_rest(m, "vehicle", (x, d.HIP_R[1] - (.030 if half > .2 else .055), d.HIP_R[2]), .235 if half > .2 else .19)
    m.add("vehicle", "carpet", *box((1.10, .085, .36), .02, 1, (0, d.HIP_R[1] - .150, d.HIP_R[2] + .160)))
    # carpeted back, seen from the load bay
    top = np.array([0, d.HIP_R[1], d.HIP_R[2]])
    back = [[(x, y, z) for x in (-.57, .57)] for y, z in ((.40, -.80), (.60, -.815), (.90, -.905), (1.075, -.965))]
    p, n, t = loft(back, closed_across=False, caps=False)
    m.add("vehicle", "carpet", *((p, n, t) if n[:, 2].mean() < 0 else (p, -n, t[:, ::-1])))
    if getattr(d, "CLEAR_WELLS", 0):  # its other side shows beside the backrest
        m.add("vehicle", "carpet", *((p + [0, 0, .003], -n, t[:, ::-1]) if n[:, 2].mean() < 0 else (p + [0, 0, .003], n, t)))
    for x in (.34, .115, -.115, -.34):
        m.add("vehicle", "gloss_black", *move(box((.018, .055, .026), .004, 1), (x * 1.02, d.HIP_R[1] - .015, d.HIP_R[2] + .010), spin("x", 25)))


def door_cards(b):
    m, L, o = b.model, b.L, b.outside
    d = b.design
    up_ = getattr(d, "RISE", 0.0)
    for name, node in (("door_f", "door_fl"), ("door_r", "door_rl")):
        z1, z0 = d.CARD[name]  # front and rear ends (z)
        card = All(Grow(L[name], -.0355), Half((0, 1, 0), .990 + getattr(d, "TRIM_RISE", 0.0)))
        flat = lambda q: Line(outline([(a, c + up_, r) for a, c, r in q]), side_view)
        mid = (z0 + z1) / 2
        arm = flat([(z1 - .10, .640, .03), (z1 - .12, .700, .03), (z0 + .05, .722, .03), (z0 + .05, .660, .03)])
        upper = flat([(z1 - .01, .860, .04), (z1 - .01, 1.2, .01), (z0 - .02, 1.2, .01), (z0 - .02, .880, .04)])
        pocket = flat([(z1 - .05, .310, .04), (z1 - .07, .440, .05), (z0 + .16, .440, .06), (z0 + .16, .310, .04)])
        cup = flat([(mid - .075, .7000, .012), (mid + .075, .6965, .012), (mid + .075, .7120, .008), (mid - .075, .7160, .008)])
        reliefs = [Relief(arm, [(-.030, .046), (-.012, .042), (.0, .010), (.012, 0)]), Relief(upper, [(-.06, .012), (-.012, .010), (.004, 0)]), Relief(pocket, [(-.05, .034), (-.014, .028), (.0, .003), (.006, 0)])]
        p, n, t = lining(b.base, card, .056, reliefs, hem=.022, r=.004, error=.0009)
        c = p[t].mean(1)
        up = upper(c, unit(n[t].mean(1)))[0] < -.004
        soft = (arm(c, unit(n[t].mean(1)))[0] < -.004) | up
        other = None
        m.both(node, "leather", p, n, t[soft], other=other)
        m.both(node, "plastic", p, n, t[~soft], other=other)
        def place(z, y, depth):
            q, k = b.at(z, y + up_)
            return q - k * depth, -k
        # seam and bright line along the upper pad
        way = [(z1 - .03, .872), (mid, .884), (z0 + .02, .893)]
        q = np.array([place(z, y, .0685)[0] for z, y in curve(way, .06)])
        k = np.array([place(z, y, .0685)[1] for z, y in curve(way, .06)])
        stitch(m, node, q, k, mirror=True)
        way = [(z1 - .03, .846), (mid, .858), (z0 + .02, .867)]
        q = np.array([place(z, y, .0575)[0] for z, y in curve(way, .08)])
        m.both(node, "chrome", *sweep_line(q, np.array([(-.003, -.002), (.003, -.002), (.003, .002), (-.003, .002)]), up=(0, 1, 0)), other=other)
        # pull handle, release, switches, speaker, lamp
        zc = d.PULL[name]
        reach = b.model.places = getattr(b.model, "places", {})
        zh, yh = d.HANDLES[0 if name == "door_f" else 1]
        hq, hk = b.at(zh, yh)
        spot = dict(handle=hq + hk * .022, pull=place(zc, .790, .096)[0], release=place(d.RELEASE[name], .815, .062)[0], edge=place(z0 - .055, 1.00, .030)[0])
        reach[node], reach[node[:-1] + "r"] = spot, {k_: v_ * [-1, 1, 1] for k_, v_ in spot.items()}
        ends = [place(zc + s_ * .085, .790, dd) for s_, dd in ((1, .055), (.72, .090), (0, .096), (-.72, .090), (-1, .055))]
        line = curve([e[0] for e in ends], .03)
        m.both(node, "gloss_black", *sweep_line(line, ring(.0085, 7) * [.8, 1.5], up=(0, 1, 0), sharp=70), other=other)
        zr = d.RELEASE[name]
        q, k = place(zr, .815, .0565)
        m.both(node, "gloss_black", *move(slab(rounded(.110, .042, .016), .006, .002, 1), q, aim(k)), other=other)
        m.both(node, "chrome", *move(box((.080, .016, .008), .003, 1), q + k * .013, aim(k)), other=other)
        q, k = place(mid + .10, .712, .098)
        for j in range(2 if name == "door_f" else 1):
            m.both(node, "gloss_black", *move(brick((.020, .006, .030), .002), place(mid + .14 - .045 * j, .7075, .085)[0] + [0, .006, 0]), other=other)
        q, k = place(d.SPEAKER[name], .515 if name == "door_f" else .530, .0565)
        turn = aim(k)
        dish = lathe([(0, .004), (.055, .0045), (.066, .003), (.072, .006), (.078, .004), (.080, 0)], 26, 40)
        m.both(node, "mesh", *move(dish, q, np.stack([turn[:, 2], turn[:, 0], turn[:, 1]], 1)), other=other)
        q, k = place(z0 + .10, .345, .058)
        m.both(node, "lamp_cabin", *move(brick((.045, .014, .005), .002), q, aim(k)), other=other)


def roof_things(b):
    m, d = b.model, b.design
    ahead = getattr(d, "AHEAD", 0.0)  # how much farther ahead the visors hang
    under = lambda x, z, depth: (lambda q: (q[0] - q[1] * depth, -q[1]))(b.at(x, z, plan_view, (0, 1, 0)))
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    # sun visors
    p, n = under(.300, .160 + ahead, .062)
    turn = np.stack([np.array([1.0, 0, 0]), unit(np.cross(n, (1.0, 0, 0))), n], 1)
    turn[:, 1] = np.cross(turn[:, 2], turn[:, 0])
    both("headliner", move(slab(rounded(.360, .150, .030), .018, .007, 2), p - n * .004, turn))
    both("plastic", rod(under(.500, .235 + ahead, .050)[0], under(.500, .235 + ahead, .072)[0], .008, 8))
    # inner mirror on its foot
    mx, my, mz = d.INNER_MIRROR
    turn = aim(unit((.12, -.10, -1)))
    glass_foot = b.at(0, mz + .045, plan_view, (0, 1, 0))[0] - [0, .008, 0]
    m.add("vehicle", "plastic", *move(box((.235, .066, .024), .010, 1), (mx, my, mz), turn))
    m.add("vehicle", "mirror", *move(slab(rounded(.222, .054, .018), .0015, 0), np.array([mx, my, mz]) + turn[:, 2] * .0115, turn))
    m.add("vehicle", "plastic", *rod((mx, my, mz + .010), glass_foot, .010, 8, .016))
    # reading lamps, grab handles
    p, n = under(0, d.DOME, .041)
    turn = np.stack([np.array([1.0, 0, 0]), np.cross(n, (1.0, 0, 0)), n], 1)
    m.add("vehicle", "trim_light", *move(slab(rounded(.170, .120, .025), .012, .004, 1), p, turn))
    for x in (-.045, .045):
        m.add("vehicle", "lamp_cabin", *move(slab(rounded(.060, .042, .010), .003, .001, 1), p + n * .0115 + [x, 0, 0], turn))
        m.add("vehicle", "plastic", *move(brick((.020, .012, .005), .001), p + n * .013 + [x, 0, .038], turn))
    for z, high in getattr(d, "GRABS", ((.10, 1.355), (-.62, 1.360))):
        pts = []
        for dz, depth in ((.095, .042), (.085, .066), (0, .078), (-.085, .066), (-.095, .042)):
            q, k = b.at(z + dz, high)
            pts.append(q - k * depth)
        both("trim_light", sweep_line(curve(pts, .035), ring(.0085, 7), up=(0, 1, 0), sharp=70))


def belts(b):
    m, d = b.model, b.design
    both = lambda mat, q, **k: m.both("vehicle", mat, *q, other="vehicle", **k)
    def strap(points, width=.046, material="belt"):
        line = curve(points, .10)
        both(material, sweep_line(line, np.array([(-width / 2, -.0007), (width / 2, -.0007), (width / 2, .0007), (-width / 2, .0007)]), up=(1, .2, 0)))
    def inner(z, y, depth):
        q, k = b.at(z, y)
        return q - k * depth
    (z1, y1, y0), (z2, y2) = getattr(d, "BELTS", ((-.262, 1.105, .420), (-1.02, 1.085)))
    top, low = inner(z1, y1, .060), inner(z1, y0, .066)
    strap([top + [0, .010, 0], (top + low) / 2 - [.004, 0, 0], low])
    both("plastic", box((.022, .055, .062), .008, 1, top + [.004, .012, 0]))
    both("metal", brick((.004, .034, .054), .001, top + [-.012, 0, 0]))
    both("plastic", box((.030, .060, .085), .008, 1, low + [.006, -.010, 0]))
    both("metal", brick((.003, .030, .040), .001, (top + low) / 2 - [.006, .06, 0]))
    top, low = inner(z2, y2, .064), np.array([.555, d.HIP_R[1] - .05, d.HIP_R[2] - .07])
    strap([top, top * .55 + low * .45 + [0, 0, -.02], low])
    both("plastic", box((.022, .05, .062), .008, 1, top + [.004, .010, 0]))


def load_bay(b):
    m, L, d = b.model, b.L, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    y, z0, z1 = d.BAY
    m.add("vehicle", "carpet", *box((1.06, .022, z0 - z1), .006, 1, (0, y - .011, (z0 + z1) / 2)))
    if getattr(d, "CLEAR_WELLS", 0):  # no way to see past the bench from the rear door
        from lid import under_bench
        under_bench(b, .755, .760, riser=True)
    end, shelf = getattr(d, "BAY_END", (-.02, .150))  # how far ahead of the opening the side trim ends, and how wide its top is there
    side = [[(x, yy, z) for yy, x in ((y - .02, x0), (y + .06, x0 + .002), (.80, x0 + .020), (.915, x0 + .055), (.922, x0 + w))] for z, x0, w in ((z0 + .06, .520, .150), (-1.15, .520, .150), (-1.62, .520, .150), (z1 + end, .515, shelf))]
    if end > 0:  # between the side trim and the opening
        q = np.array([(.507, y - .02, z1 + end - .003), (.588, y - .02, z1 + end - .003), (.614, .800, z1 + end + .004), (.632, .925, z1 + end + .016), (.535, .925, z1 + end - .003)])
        both("plastic", (q, np.tile([0, .15, -.989], (5, 1)), np.array([[0, 2, 1], [0, 3, 2], [0, 4, 3]])))
    p, n, t = loft(side, closed_across=False, caps=False, sharp=50)
    both("carpet", (p, n, t) if n[:, 0].mean() < 0 else (p, -n, t[:, ::-1]))
    if end > 0:  # its other side, seen from the rear door
        both("carpet", (p + [.003, 0, 0], -n, t[:, ::-1]) if n[:, 0].mean() < 0 else (p + [.003, 0, 0], n, t))
    # shelf over the load
    m.add("vehicle", "carpet", *box((1.150, .018, .560), .007, 1, (0, .932, -1.250)))
    m.add("vehicle", "plastic", *box((1.02, .020, .026), .006, 1, (0, .934, -1.530)))
    # sill of the opening, catch, tie rings, lamp
    m.add("vehicle", "plastic", *box((.98, .060, .055), .012, 1, (0, y + .015, z1 - .022)))
    m.add("vehicle", "metal", *rod((-.018, y + .062, z1 - .018), (.018, y + .062, z1 - .018), .0045, 6))
    m.add("vehicle", "metal", *brick((.060, .012, .030), .002, (0, y + .050, z1 - .018)))
    for z in (-1.02, -1.74):
        both("chrome", pipe([(.470, y + .002, z - .018), (.470, y + .026, z - .014), (.470, y + .030, z), (.470, y + .026, z + .014), (.470, y + .002, z + .018)], .0032, 5, .02))
    m.add("vehicle", "lamp_cabin", *brick((.006, .026, .062), .002, (.533, .84, -1.55)))
