"""A light helicopter for five with skids, a three-bladed rotor and a sickle fin. python helicopter.py [close] [near] [fleet] [entry]"""
from shell import *
import levels as L

NAME = "tapera_guainumbi"
INKY, BONE, LIME = (.014, .018, .026), (.72, .72, .69), (.36, .46, .035)
FLOOR, HIP_F, HIP_R = .725, (.36, 1.200, 2.90), (.47, 1.220, 1.95)
MAST = np.array([0, 3.020, 2.02])
RADIUS, TAIL_HUB, TAIL_R = 4.85, np.array([.235, 2.02, -3.74]), .72

# z, top, bottom, half width, waist, exponents
HULL = Hull([(4.20, 1.17, 1.17, 0, 1.17, 2, 2), (4.12, 1.435, .930, .34, 1.18, 2.05, 2.2), (3.95, 1.655, .790, .520, 1.20, 2.1, 2.35), (3.70, 1.855, .685, .660, 1.23, 2.15, 2.6), (3.40, 2.030, .620, .750, 1.26, 2.2, 2.7), (3.00, 2.170, .600, .800, 1.29, 2.3, 2.6), (2.50, 2.235, .595, .825, 1.30, 2.35, 2.7), (1.90, 2.235, .595, .825, 1.31, 2.35, 2.7),
             (1.40, 2.200, .605, .800, 1.32, 2.3, 2.6), (.90, 2.120, .665, .715, 1.35, 2.25, 2.4), (.40, 2.000, .810, .560, 1.41, 2.15, 2.25), (-.15, 1.875, 1.040, .370, 1.49, 2.1, 2.1), (-.75, 1.795, 1.245, .235, 1.545, 2, 2), (-1.4, 1.755, 1.355, .180, 1.565, 2, 2), (-2.6, 1.725, 1.430, .142, 1.580, 2, 2), (-3.7, 1.700, 1.480, .108, 1.590, 2, 2)], soft=.09)
COWL = Hull([(3.06, 2.115, 2.115, 0, 2.115, 2.2, 2), (2.96, 2.265, 1.97, .165, 2.11, 2.2, 2), (2.70, 2.430, 1.90, .325, 2.10, 2.3, 2), (2.30, 2.570, 1.86, .430, 2.09, 2.4, 2), (1.85, 2.620, 1.84, .470, 2.08, 2.5, 2), (1.30, 2.605, 1.80, .460, 2.06, 2.5, 2), (.80, 2.520, 1.76, .400, 2.03, 2.4, 2), (.35, 2.385, 1.72, .305, 1.99, 2.3, 2), (.02, 2.260, 1.70, .215, 1.95, 2.2, 2)], soft=.07)
FIN = Wing([(0, 0, 1.13, -3.60, .22, .09, 0, 90), (.10, 0, 1.23, -3.47, .42, .11, 0, 90), (.45, 0, 1.58, -3.22, .74, .13, 0, 90), (.80, 0, 1.93, -3.30, .62, .13, 0, 90), (1.15, 0, 2.28, -3.50, .50, .12, 0, 90), (1.45, 0, 2.58, -3.74, .40, .11, 0, 90), (1.60, 0, 2.73, -3.93, .27, .09, 0, 90)], camber=0)
STAB = Wing([(.08, .08, 1.62, -2.62, .44, .12, -1, 0), (.98, .98, 1.62, -2.72, .36, .11, -1, 0)], camber=-.010)
PLATE = Wing([(0, 1.02, 1.42, -2.80, .30, .08, 0, 90), (.20, 1.02, 1.62, -2.70, .42, .09, 0, 90), (.52, 1.02, 1.94, -2.92, .24, .08, 0, 90)], camber=0)

POST, AXIS = .555, 2.55  # the posts of the wind screen stand on upright planes around this axis
SHARED = dict(front=[(2.615, .800, .07), (4.40, .815, .12), (4.40, 1.90, .20), (3.060, 2.060, .30), (2.615, 2.105, .07)], rear=[(1.760, .800, .10), (2.560, .800, .07), (2.560, 2.105, .07), (1.950, 2.090, .12), (1.760, 1.900, .12)])


def lines(s, lod):
    ahead = [(4.5, 1.030, 0), (3.115, 1.030, 0), (3.115, 2.5, 0), (4.5, 2.5, 0)]
    for k, sx in (("screen_l", -1), ("screen_r", 1)):
        s.pane(k, All(flat_line(ahead), slice_(POST, AXIS), Half((sx, 0, 0), -.020), r=.07), "glass_front")
    chin = lambda sx: All(flat_line([(sx * .10, 3.62, .05), (sx * .50, 3.56, .08), (sx * .40, 3.90, .10), (sx * .10, 4.03, .06)], plan_view), Half((0, 1, 0), .985), r=.01)
    s.pane("chin_l", chin(1), "glass_front"), s.pane("chin_r", chin(-1), "glass_front")
    roof = lambda sx: All(flat_line([(sx * .13, 3.08, .06), (sx * .13, 3.42, .05), (sx * .42, 3.26, .08), (sx * .56, 2.70, .07), (sx * .40, 2.70, .07)], plan_view), Half((0, -1, 0), -1.90), r=.01)
    s.pane("sky_l", All(roof(1), Out(Grow(flat_line(ahead), .05)), Out(Grow(flat_line(SHARED["front"]), .05)), r=.03), "glass_side"), s.pane("sky_r", All(roof(-1), Out(Grow(flat_line(ahead), .05)), Out(Grow(flat_line(SHARED["front"]), .05)), r=.03), "glass_side")
    s.pane("side_f", All(flat_line([(2.690, 1.130, .07), (4.30, 1.115, .10), (4.30, 1.90, .10), (3.045, 1.995, .30), (2.690, 2.035, .07)]), Out(slice_(POST + .175, AXIS)), r=.09), door="door_l1")
    s.pane("side_r", flat_line([(1.830, 1.140, .08), (2.485, 1.130, .07), (2.485, 2.035, .07), (1.975, 2.015, .10), (1.830, 1.870, .10)]), door="door_l2")
    s.pane("quarter", flat_line([(1.120, 1.340, .10), (1.670, 1.250, .07), (1.670, 1.880, .10), (1.500, 1.900, .12), (1.090, 1.600, .12)]))
    for sx, a, b in ((1, "door_l1", "door_l2"), (-1, "door_r1", "door_r2")):
        s.door(a, All(flat_line(SHARED["front"]), Out(slice_(POST + .105, AXIS)), r=.10), sx, HULL.side(3.54, 1.30, sx)[0] + [sx * .008, 0, 0], (0, -sx, 0), 74, 1.0, .040, "cockpit")
        s.door(b, flat_line(SHARED["rear"]), sx, HULL.side(2.56, 1.40, sx)[0] + [sx * .008, 0, 0], (0, -sx, 0), 74, 1.0, .040, "cockpit")
    for sx, nd in ((1, "cargo_l"), (-1, "cargo_r")):
        s.door(nd, flat_line([(.86, .90, .06), (1.60, .82, .07), (1.60, 1.16, .05), (.86, 1.20, .05)]), sx, HULL.side(1.23, 1.19, sx)[0] + [sx * .004, 0, 0], (0, 0, sx), 100, .9, .030, "well")
    end = lambda w: Line(np.concatenate([w, [(-6, 3), (-6, 0), (6, 0)]]), side_view)
    low = curve([(4.4, .93), (3.7, .905), (2.6, .95), (1.7, 1.10), (.9, 1.38), (.2, 1.62), (-.8, 1.74), (-2.4, 1.86), (-4.2, 2.0)], .10)
    s.colour("inky", end(low), INKY), s.colour("lime", end(low + [0, .030]), LIME), s.colour("bone", end(low + np.column_stack([np.zeros(len(low)), .030 + .075 * np.linspace(.4, 1, len(low))])), BONE)


def airframe(m):
    lod = m.lod
    zs = np.concatenate([nose_steps(4.20, .62, 6 if lod else 14), np.linspace(3.50, 1.0, 11 if lod else 34), np.linspace(.88, -.8, 7 if lod else 18), np.linspace(-1.1, -3.7, 4 if lod else 8)])
    s = Shell(m, HULL, HULL.skin(zs, 28 if lod else 84))
    m.tag = "skin"
    lines(s, lod)
    s.build(.004 if lod else .0005, .04 if lod else .05)
    m.tag = "lining"
    s.lining(lambda p: (p[:, 2] < 4.0) & (p[:, 2] > 1.62) & ((p[:, 1] > FLOOR) | (p[:, 2] > 3.5)), .036, "liner")
    s.lining(lambda p: (p[:, 2] < 1.62) & (p[:, 2] > .7), .012, "primer")
    for sx in (1, -1):
        for node, z0, z1, hz in (("door_l1", 2.70, 3.30, 3.545), ("door_l2", 1.86, 2.44, 2.56)):
            nd = node if sx > 0 else twin_door(node)
            p, n = HULL.side((z0 + z1) / 2, 1.02, sx)
            m.add(nd, "leather", *move(cushion_block((.055, .045, z1 - z0), 5, 7, .005), p - n * .062))
            if lod:
                continue
            m.add(nd, "bare", *move(box((.105, .020, .016), .006, 1), HULL.side(z0 + .10, 1.075, sx)[0] - np.array([sx * .052, 0, 0]), spin("y", 90)))
            p, n = HULL.side(z0 + .03, 1.055, sx)
            m.add(nd, "bare_dark", *move(box((.130, .042, .004), .0018, 1), p - n * .0006, aim(n))), m.add(nd, "bare", *move(box((.110, .020, .014), .005, 1), p + n * .008, aim(n)))
            for y in (1.02, 1.62) if node == "door_l2" else (1.12, 1.44):
                p, n = HULL.side(hz + (.02 if node == "door_l1" else 0), y, sx)
                m.add("vehicle", "strut", *rod(p + n * .006 + [0, -.028, 0], p + n * .006 + [0, .028, 0], .008, 8))
        if not lod:
            p, n = HULL.side(1.23, .90, sx)
            m.add("cargo_l" if sx > 0 else "cargo_r", "bare", *move(box((.09, .028, .008), .003, 1), p + n * .002, aim(n)))
    # wipers on both halves of the screen
    if not lod:
        for sx in (1, -1):
            q = []
            for z, x in ((4.13, .10), (3.96, .15), (3.76, .21)):
                p, n = HULL.deck(z, sx * x)
                q.append((p, n))
            m.node("wiper_l" if sx > 0 else "wiper_r", q[0][0])
            nd = "wiper_l" if sx > 0 else "wiper_r"
            m.add(nd, "dark", *pipe(np.array([p + n * .022 for p, n in q]), .006, 6, .05)), m.add(nd, "rubber", *sweep_line(curve([p + n * .009 for p, n in q], .05)[2:], rounded(.014, .012, .003), up=(0, 1, 0)))
            m.part(nd, "hinge", -q[0][1] * sx, open_deg=64, seconds=.7, only="close")


def engine_cowl(m):
    """Fairing of gearbox and engine: grilles, exhaust, a hatch on each side."""
    m.tag, lod = "cowl", m.lod
    zs = np.concatenate([nose_steps(3.06, .5, 5 if lod else 10), np.linspace(2.45, .02, 8 if lod else 26)])
    s = Shell(m, COWL, _upper(COWL, zs, 12 if lod else 44))
    vent = flat_line([(1.10, 2.120, .03), (1.52, 2.120, .03), (1.52, 2.400, .05), (1.16, 2.400, .05)])
    air = flat_line([(2.30, 2.180, .04), (2.62, 2.180, .04), (2.52, 2.370, .05), (2.30, 2.440, .05)])
    s.hole("vents", vent, .05), s.hole("airs", air, .06)
    for sx, nd in ((1, "engine_door_l"), (-1, "engine_door_r")):
        s.door(nd, flat_line([(.42, 2.02, .05), (1.02, 2.06, .05), (1.02, 2.40, .05), (.42, 2.30, .05)]), sx, COWL.side(.72, 2.35, sx)[0] + [sx * .004, .01, 0], (0, 0, sx), 100, .9, .020, "bare_dark")
    s.colour("bone", Line([(3.4, 2.10), (2.2, 2.14), (.9, 2.10), (-.5, 2.02), (-.5, 1), (3.4, 1)], side_view), BONE)
    s.build(.004 if lod else .0005, .04 if lod else .05)
    m.add("vehicle", "bare_dark", *move(box((.60, .34, 1.0), .05, 1), (0, 2.12, .95)))
    if not lod:
        for sx in (1, -1):
            for z0, z1, y0, y1 in ((1.12, 1.52, 2.13, 2.40), (2.30, 2.58, 2.19, 2.42)):
                for y in np.arange(y0 + .02, y1, .036):
                    zz = np.linspace(z0 + .01, z1 - .01, 5)
                    p, n = COWL.side(zz, np.full(5, y), sx)
                    m.add("vehicle", "bare_dark", *sweep_line(p - n * .022, np.array([(-.012, -.004), (.012, .004), (.012, .007), (-.012, -.001)]), up=(0, 1, 0)))
            m.add("vehicle", "steel", *pipe([(sx * .20, 2.06, .55), (sx * .20, 2.20, .75), (sx * .16, 2.10, .95)], .02, 8, .05))
            m.add("vehicle", "orange", *pipe([(sx * .27, 2.12, .5), (sx * .28, 2.24, .8), (sx * .27, 2.10, 1.0)], .008, 6, .05))
    way = curve([(0, 2.16, .30), (0, 2.26, .06), (0, 2.315, -.16)], .05)
    m.add("vehicle", "burnt", *sweep_line(way, ring(.098, m.n(26, 8)), caps=False)), m.add("vehicle", "dark", *_flip(sweep_line(way, ring(.090, m.n(26, 8)), caps=False)))
    m.add("vehicle", "dark", *move(lathe([(0, 0), (.09, 0)], m.n(20, 6)), (0, 2.27, .02), spin("y", 180) @ TO_Z))
    m.node("exhaust_1", (0, 2.33, -.20))


def _flip(q):
    return q[0], -q[1], q[2][:, ::-1]


def _upper(hull, zs, k):
    a = np.linspace(-.35, np.pi + .35, k)
    tip = zs[0]
    p = np.concatenate([hull.point(np.full(k, z), a) for z in zs[1:]])
    n = hull.normal(p)
    i = np.arange(len(p)).reshape(-1, k)
    q = np.stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], 1)
    p, n = np.concatenate([p, [[0, float(hull.sizes(tip)[3]), tip]]]), np.concatenate([n, [[0, .2, 1.0]]])
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]], np.stack([np.full(k - 1, len(p) - 1), i[0, :-1], i[0, 1:]], 1)])
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return Skin(p, unit(n), np.where(((f * n[t].sum(1)).sum(1) < 0)[:, None], t[:, ::-1], t))


def blade(r0, r1, chord, twist, rows, thick=.12, droop=0.0, tip=.05):
    """One blade along +Z from the hub, flat in XZ, its nose towards +X."""
    out = []
    c = .5 * (1 - np.cos(np.linspace(0, np.pi, 7)))
    w = Wing([(0, 0, 0, 0, 1, thick, 0, 0)], .01)
    up, low = w.bow(c) + w.half(c, thick), w.bow(c) - w.half(c, thick)
    outline_ = np.concatenate([np.column_stack([.28 - c[::-1], up[::-1]]), np.column_stack([.28 - c[1:-1], low[1:-1]])])
    for f in np.concatenate([np.linspace(0, 1 - tip, rows), [1 - tip * .3, 1.0]]):
        r = r0 + (r1 - r0) * f
        k = chord * (1 if f <= 1 - tip else .92 if f < 1 else .55)
        a = np.radians(twist[0] + (twist[1] - twist[0]) * f)
        x, y = outline_[:, 0] * k, outline_[:, 1] * k
        out.append(np.column_stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a) - droop * f ** 2, np.full(len(x), r)]))
    return ruled(out, 45)


def rotors(m):
    m.tag, lod = "rotors", m.lod
    m.node("rotor_main", MAST), m.part("rotor_main", "spin", (0, 1, 0), ratio=1.0)
    g = "rotor_main"
    m.add("vehicle", "strut", *lathe_up((0, 2.60, MAST[2]), [(.10, .16), (.13, .06), (.20, .01), (.24, -.05)], m.n(28, 8)))
    m.add(g, "steel", *rod((0, 2.55, MAST[2]), (0, 3.00, MAST[2]), .048, m.n(18, 6)))
    m.add(g, "bare_dark", *lathe_up(MAST, [(0, .085), (.055, .080), (.085, .055), (.105, .020), (.105, -.030), (.070, -.055)], m.n(28, 8)))
    if not lod:
        for y, r, k in ((2.765, .165, "bare"), (2.735, .175, "bare_dark")):  # swash plate
            m.add(g if k == "bare" else "vehicle", k, *lathe_up((0, y, MAST[2]), [(.05, .012), (r, .012), (r + .006, 0), (r, -.012), (.05, -.012)], 32))
        for a in (30, 150, 270):
            d = spin("y", a) @ np.array([0, 0, .19])
            m.add("vehicle", "steel", *rod(MAST * [1, 0, 1] + d + [0, 2.46, 0], MAST * [1, 0, 1] + d * .9 + [0, 2.735, 0], .014, 8))
    for k in range(3):
        r = spin("y", 120 * k + 60)
        put = lambda q: move(q, MAST, r)
        m.add(g, "bare_dark", *put(box((.085, .050, .46), .015, 1, (0, 0, .26))))
        m.add(g, "bare", *put(box((.135, .062, .20), .012, 1, (0, 0, .50))))
        m.add(g, "cockpit_dark", *put(move(blade(.58, RADIUS, .260, (7, -1), 3 if lod else 9, .11, .16, .03), (.01, 0, 0))))
        if not lod:
            m.add(g, "strut", *put(rod((.095, -.24, .165), (.115, -.01, .30), .010, 8))), m.add(g, "steel", *put(rod((.03, .0, .30), (.13, -.01, .30), .014, 8)))
            for x in (-.035, .035):
                m.add(g, "steel", *put(rod((x, -.045, .535), (x, .045, .535), .013, 8)))
            tip = blade(RADIUS - .32, RADIUS - .02, .266, (-.6, -1), 2, .125, 0, .03)
            m.add(g, "yellow", *put(move(tip, (.01, -.148, 0))))
    m.node("rotor_tail", TAIL_HUB), m.part("rotor_tail", "spin", (1, 0, 0), ratio=5.0)
    g = "rotor_tail"
    side = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]])  # the disc's axis from +Y to +X
    m.add("vehicle", "strut", *rod((.02, 2.02, -3.74), TAIL_HUB - [.03, 0, 0], .055, m.n(18, 6), .040))
    m.add(g, "bare_dark", *move(lathe([(0, .045), (.045, .040), (.055, .02), (.055, -.04)], m.n(18, 6), 40), TAIL_HUB))
    for k in range(2):
        r = spin("x", 180 * k + 25)
        m.add(g, "bare", *move(box((.030, .055, .16), .008, 1, (0, 0, .09)), TAIL_HUB, r))
        m.add(g, "cockpit_dark", *move(move(blade(.13, TAIL_R, .125, (9, 5), 2 if lod else 4, .12, 0, .04), turn=side.T), TAIL_HUB, r))
        if not lod:
            m.add(g, "red", *move(move(blade(TAIL_R - .14, TAIL_R - .06, .130, (5, 5), 2, .135, 0, .02), turn=side.T), TAIL_HUB, r))


def lathe_up(at, prof, sides):
    return move(lathe(prof, sides, 40), at, spin("z", 90))


def tail(m):
    m.tag, lod = "tail", m.lod
    n = 6 if lod else 14
    way = [0, .45, 1.15, 1.6] if lod else [0, .05, .10, .2, .32, .45, .6, .8, 1.0, 1.15, 1.3, 1.45, 1.54, 1.60]
    q = ruled([_smooth(FIN, s, n) for s in way], 45)
    c = Cutter(Skin(*q))
    f = Line([(-2, 2.30), (-3.5, 2.30), (-5, 2.50), (-5, 4), (-2, 4)], side_view), Line([(-2, 2.22), (-3.5, 2.22), (-5, 2.42), (-5, 4), (-2, 4)], side_view)
    for k, x in zip("ab", f):
        c.cut(k, x, sag=.002, most=.4, least=.04)
    zone = np.where(c.under("a"), 1, np.where(c.under("b"), 2, 0))
    for z, qq in slim(c.s, np.ones(len(zone), bool), zone, .004 if lod else .0006, .03).items():
        m.add("vehicle", "livery", *outer(qq), tint=(INKY, LIME, BONE)[z], keep=True)
    both = lambda mat, q, **k: m.both("vehicle", mat, *q, other="vehicle", **k)
    both("livery", ruled([STAB.whole(s, n) for s in (.08, .98)], 40), tint=INKY), both("livery", ruled([PLATE.whole(s, n) for s in ((0, .2, .52) if lod else (0, .04, .10, .20, .34, .46, .52))], 40), tint=LIME)
    m.add("vehicle", "livery", *move(lathe([(.112 * np.cos(a), .10 * np.sin(a)) for a in np.linspace(np.pi / 2, 0, 6)], m.n(28, 8), 60), (0, 1.590, -3.70), spin("y", 180) @ TO_Z), tint=INKY)
    m.add("vehicle", "strut", *pipe([(0, 1.50, -3.50), (0, 1.22, -3.72), (0, 1.12, -4.02)], .016, m.n(10, 4), .06))
    dome(m, "vehicle", "lamp_tail", (0, 1.90, -3.925), (0, 0, -1), .016, .022, STROBE)
    dome(m, "vehicle", "lamp_beacon", (0, 2.725, -4.04), (0, 1, 0), .030, .045, BEACON)
    dome(m, "vehicle", "lamp_beacon", HULL.deck(1.6, 0, False)[0], (0, -1, 0), .034, .05, BEACON)
    for sx, tint in ((1, NAV_RED), (-1, NAV_GREEN)):
        m.add("vehicle", "lamp_tail", *box((.022, .030, .075), .009, 2, (sx * 1.036, 1.62, -2.70)), mark=1.0, tint=tint)


def _smooth(w, s, n):
    """A section of a wing whose rows are joined by a curve instead of straight lines."""
    from scipy.interpolate import PchipInterpolator
    if not hasattr(w, "soft"):
        w.soft = PchipInterpolator(w.r[:, 0], w.r[:, 1:])
    v = Wing([(0, *w.soft(s))], w.m)
    return v.whole(0, n)


def skids(m):
    m.tag, lod = "skids", m.lod
    r = .040
    for sx in (1, -1):
        x = sx * 1.000
        m.add("vehicle", "strut", *pipe([(x, r, .78), (x, r, 1.2), (x, r, 3.2), (x, r + .004, 3.48), (x, .115, 3.74), (x, .245, 3.90)], r, m.n(16, 5), .5 if lod else .06))
        for z in (3.02, 1.28):
            way = [(x, .055, z), (sx * .955, .16, z), (sx * .80, .42, z), (sx * .56, .585, z), (0, .605, z)]
            m.add("vehicle", "strut", *pipe(way, .034, m.n(14, 5), .30 if lod else .05, squash=1.0, up=(0, 0, 1)))
            m.add("vehicle", "cockpit_dark", *box((.10, .092, .15), .02, 1, (x, .062, z)))
        if not lod:
            for z0, z1 in ((.90, 1.9), (2.2, 3.4)):
                m.add("vehicle", "bare_dark", *box((.050, .012, z1 - z0), .004, 1, (x, .006, (z0 + z1) / 2)))
            for z in (3.02, 2.10):  # steps
                m.add("vehicle", "strut", *box((.085, .016, .30), .006, 1, (sx * .985, .345, z + .02))) if z < 2.5 else m.add("vehicle", "strut", *box((.10, .016, .28), .006, 1, (sx * .905, .325, z)))
            m.add("vehicle", "strut", *rod((x, .06, 2.10), (sx * .985, .34, 2.12), .012, 8))
    # landing lamps under the nose, one looks ahead, one down
    for sx, mat in ((1, "lamp_low"), (-1, "lamp_high")):
        for e in (.0,):
            p, n = HULL.deck(3.42, sx * .16, False)
            lens(m, "vehicle", mat, p + [0, -.035, .055], (0, -.22, 1), .058, .045)
            m.add("vehicle", "cockpit_dark", *move(box((.13, .06, .10), .025, 2), p + [0, -.015, -.005]))
        m.node("light_low_l" if sx > 0 else "light_low_r", p + [0, -.035, .08])
    p, n = HULL.deck(3.80, 0, False)
    lens(m, "vehicle", "lamp_drl", p + [0, -.012, .03], (0, -.10, 1), .034, .03)


def cabin(m):
    m.tag, lod = "cabin", m.lod
    floor_plate(m, HULL, np.linspace(3.66, 1.62, 6), FLOOR, .075, "carpet")
    wall_across(m, HULL, 1.62, FLOOR - .02, 2.16, 1, mat="liner"), wall_across(m, HULL, .70, .74, 2.0, 1, mat="primer")
    for x, name in ((HIP_F[0], "seat_driver"), (-HIP_F[0], "seat_front")):
        hip = np.array([x, HIP_F[1], HIP_F[2]])
        pilot_seat(m, hip, FLOOR, half=.225, legs="column"), m.node(name, hip)
        pedals(m, x, FLOOR + .01, 3.485, .080)
        nd = "stick_l" if x > 0 else "stick_r"
        yoke(m, nd, hip + [0, .145, .41], 28, .140, .070, None, x > 0)
        m.parts[-1] = dict(node=nd, moves="hinge", axis=[1.0, 0.0, 0.0], open_deg=9.0, seconds=.4)
        foot = np.array([x, FLOOR + .02, HIP_F[2] + .44])
        top = hip + [0, .08, .425]
        m.add(nd, "cockpit_dark", *pipe([top, (top + foot) / 2 + [0, 0, .045], foot], .015, m.n(10, 4), .06))
        m.add("vehicle", "rubber", *lathe_up(foot, [(.02, .05), (.034, .03), (.050, .0), (.055, -.02)], m.n(16, 6)))
        m.nodes[nd] = (foot, "vehicle")
        # the lever at the left hand
        c = "collective_l" if x > 0 else "collective_r"
        a = hip + [.255, -.20, -.16]
        m.node(c, a), m.part(c, "hinge", (-1, 0, 0), open_deg=24, seconds=.6)
        b = a + [0, .20, .46]
        m.add(c, "steel", *rod(a, b, .013, m.n(10, 4))), m.add(c, "leather", *rod(a + (b - a) * .66, b, .021, m.n(12, 5)))
        if not lod:
            m.add(c, "cockpit_dark", *move(box((.05, .04, .06), .01, 1), b + [0, .01, .02], spin("x", -20))), m.add(c, "red", *move(brick((.012, .008, .012), .002), b + [0, .035, .02]))
    for x, name in ((HIP_R[0], "seat_rear_l"), (0, "seat_rear_c"), (-HIP_R[0], "seat_rear_r")):
        hip = np.array([x, HIP_R[1], HIP_R[2]])
        pilot_seat(m, hip, FLOOR, half=.205 if x else .20, sewn=bool(x)), m.node(name, hip)
    # the instruments stand on a slim stalk between the feet
    tilt = spin("x", 6) @ spin("y", 180)
    at = np.array([-.02, 1.335, 3.525])
    head = [(-.335, -.115), (.335, -.115), (.355, .085), (.26, .135), (-.26, .135), (-.355, .085)]
    m.add("vehicle", "cockpit", *move(slab(head, .10, .02, 2), at + [0, 0, .07], tilt))
    on = lambda x, y, d=.036: at + tilt @ np.array([-x, y, d])
    Panel(m, "vehicle", on(.195, .015, .046), tilt, (.235, .170)).flight(), Panel(m, "vehicle", on(-.195, .015, .046), tilt, (.235, .170)).map()
    for k, (y, needle, arcs) in enumerate(((.060, 60, ((-200, -20, "green"), (-20, 20, "red"))), (-.020, 100, ((-150, 20, "green"), (20, 45, "red"))))):
        Panel(m, "vehicle", on(0, y, .040), tilt, (.070, .070), .034).dial(needle, arcs=arcs)
    switches(m, on(0, -.092), tilt, (.58, .030), 1, 18, .2, 5)
    rows = [[(x + at[0], y, z) for x, y, z in ((-.375, 1.418, 3.48), (-.375, 1.440, 3.46), (.375, 1.440, 3.46), (.375, 1.418, 3.48))], [(x + at[0], y, z) for x, y, z in ((-.350, 1.465, 3.56), (-.350, 1.490, 3.56), (.350, 1.490, 3.56), (.350, 1.465, 3.56))], [(x + at[0], y, z) for x, y, z in ((-.24, 1.36, 3.76), (-.24, 1.385, 3.76), (.24, 1.385, 3.76), (.24, 1.36, 3.76))]]
    m.add("vehicle", "dash_pad", *ruled(rows, 50))
    stalk = [[(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((FLOOR, .125, 3.26, 3.66), (.95, .115, 3.36, 3.70), (1.24, .150, 3.51, 3.68))]
    m.add("vehicle", "cockpit", *ruled(stalk, 40))
    mid = [[(x, y, z) for x, y in ((-.095, FLOOR), (-.095, h), (.095, h), (.095, FLOOR))] for z, h in ((2.62, .93), (3.20, .95), (3.42, 1.03))]
    m.add("vehicle", "cockpit", *ruled(mid, 40))
    up = spin("x", -88)
    if not lod:
        switches(m, (0, .952, 3.10), up, (.15, .17), 4, 4, .25, 8), Panel(m, "vehicle", (0, .950, 2.93), up, (.14, .09), .006).text(4)
        for x in (-.20, .20):  # headsets hang behind the front seats
            q = np.array([x * 1.9, 1.70, 2.70])
            m.add("vehicle", "dark", *pipe([q + [-.075, 0, 0], q + [-.06, .075, 0], q + [0, .105, 0], q + [.06, .075, 0], q + [.075, 0, 0]], .007, 6, .03))
            for e in (-.075, .075):
                m.add("vehicle", "orange" if e < 0 else "dark", *move(lathe([(0, .02), (.028, .018), (.034, 0), (.030, -.018), (0, -.018)], 16, 50), q + [e, -.02, 0]))
        m.add("vehicle", "red", *rod((.16, 1.0, 1.70), (.16, 1.32, 1.70), .045, 16)), m.add("vehicle", "dark", *rod((.16, 1.32, 1.70), (.16, 1.38, 1.70), .018, 10))
        # bay behind the hatches
        m.add("vehicle", "well", *box((1.20, .02, .84), .005, 1, (0, .80, 1.18)))
        for s_, x, z, c_ in (((.42, .22, .32), .30, 1.35, "red"), ((.34, .20, .40), -.28, 1.15, "bin")):
            m.add("vehicle", c_, *box(s_, .04, 2, (x, .925, z)))
    m.add("vehicle", "cockpit", *box((.24, .05, .50), .02, 2, (0, 2.165, 2.72)))
    m.add("vehicle", "glow", *box((.12, .008, .06), .003, 1, (0, 2.138, 2.62))), m.add("vehicle", "glow", *box((.12, .008, .06), .003, 1, (0, 2.145, 2.05)))
    switches(m, (0, 2.139, 2.80), spin("x", 90), (.19, .20), 4, 5, .2, 12)


def marks(m):
    m.tag, lod = "marks", m.lod
    for s in (1, -1):
        sticker(m, HULL, "reg_heli", (-1.85, 1.585), .95, s, BONE, lift=.010 if lod else .004, cells=(4, 2) if lod else (20, 8))
        sticker(m, COWL, "wave", (1.86, 2.29), .24, s, INKY, lift=.003 if lod else .0015, cells=(3, 3))
    if not lod:
        for z, h in ((-.9, .22), (.9, -.20)):
            p, n = HULL.deck(z, 0, h > 0)
            m.add("vehicle", "strut", *_fin(p, h, .13))
        m.add("vehicle", "bare", *rod((.10, .90, 4.05), (.10, .885, 4.185), .008, 8))


def _fin(p, high, long):
    rows = [[p + [x, high * f, z - long * .5 * f] for x, z in ((0, long * k / 2), (.008, .0), (0, -long * k / 2), (-.008, 0))] for f, k in ((0, 1.0), (.8, .65), (1, .4))]
    return ruled(rows, 30)


def build(lod):
    m = Air(lod)
    airframe(m)
    engine_cowl(m), rotors(m), tail(m), skids(m), cabin(m), marks(m)
    for sx, a, b in ((1, "door_l1", "door_l2"), (-1, "door_r1", "door_r2")):
        m.node("enter_" + a, (sx * 1.42, 0, 2.50)), m.node("enter_" + b, (sx * 1.42, 0, 1.60))
    m.node("cargo", (0, .86, 1.20))
    return m


def write_entry(m):
    points = [n for n in m.nodes if n.startswith(("seat_", "enter_", "grip_", "light_", "exhaust")) or n == "cargo"]
    looks = dict(paints=[dict(name="Ember red", color=[.42, .030, .014], flake=.35), dict(name="Lagoon blue", color=[.010, .085, .230], flake=.50), dict(name="White", color=[.74, .75, .75], flake=.03), dict(name="Graphite", color=[.070, .075, .082], flake=.65), dict(name="Forest", color=[.020, .085, .050], flake=.45)],
                 rims=[dict(name="Grey", style="aircraft", color=[.62, .63, .65])], liveries=[],
                 interiors=[dict(name="Sand", leather=[.30, .23, .16], fabric=[.20, .17, .13], thread=[.55, .48, .38]), dict(name="Graphite", leather=[.026, .025, .026], fabric=[.055, .057, .063], thread=[.34, .33, .31]), dict(name="Terracotta", leather=[.20, .062, .030], fabric=[.055, .050, .050], thread=[.45, .16, .08])])
    L.entry(m, NAME, points, base="helicopter", name="Guainumbi", brand="Taperá", size=dict(length_m=8.40, width_m=2.09, height_m=2.77, tolerance_m=.03, outside=["rotor_main", "rotor_tail"]), rotor_m=2 * RADIUS,
            seat_clips=dict(seat_driver="cabDrive", seat_front="cabRide", seat_rear_l="cabRide", seat_rear_c="cabRide", seat_rear_r="cabRide"), lamps=["lamp_low", "lamp_high", "lamp_drl", "lamp_tail", "lamp_beacon", "lamp_cabin"], cabin_box=dict(middle=[0, 1.42, 2.85], half=[.83, .82, 1.33]), **looks, licences=L.OWN)


def fleet(level):
    f, med = L.Low(), level == "medium"
    zs = [4.20, 4.10, 3.85, 3.45, 3.0, 2.2, 1.4, .7, 0, -.8, -3.7] if med else [4.20, 3.95, 3.2, 1.6, .2, -.9, -3.7]
    sides = 14 if med else 7
    c = Cutter(HULL.skin(zs, sides, angles=np.linspace(0, 2 * np.pi, sides, endpoint=False) + (np.pi / sides if med else np.pi / 2)))
    ahead = flat_line([(4.5, 1.03), (3.115, 1.03), (3.115, 2.5), (4.5, 2.5)])
    panes = [All(ahead, slice_(POST, AXIS), r=0), All(flat_line([(2.69, 1.13), (4.3, 1.115), (4.3, 1.9), (3.045, 1.99), (2.69, 2.035)]), Out(slice_(POST + .175, AXIS)), r=0), flat_line([(1.83, 1.14), (2.485, 1.13), (2.485, 2.035), (1.975, 2.015), (1.83, 1.87)]), flat_line([(1.12, 1.34), (1.67, 1.25), (1.67, 1.88), (1.50, 1.90), (1.09, 1.60)])]
    if not med:
        panes = [flat_line([(4.5, 1.06), (1.2, 1.2), (1.2, 1.7), (1.9, 2.05), (3.1, 2.08), (3.10, 2.5), (4.5, 2.5)])]
    c.cut("glass", Any(*panes), sag=.02, most=1.0, least=.14, least_cross=.08)
    c.cut("inky", Line([(4.4, .93), (2.6, .95), (1.7, 1.10), (.2, 1.62), (-.8, 1.74), (-4.2, 2.0), (-6, 3), (-6, 0), (6, 0)], side_view), sag=9, most=9, least=2, least_cross=1)
    zone = np.where(c.under("glass"), 1, np.where(c.under("inky"), 2, 0))
    f.zones(c.s, np.ones(len(zone), bool), zone, {0: (1, None), 1: (4, None), 2: (0, INKY)}, 800 if med else 120, error=.012 if med else .2)
    k = 9 if med else 5
    f.part(ruled([COWL.point(np.full(k, z), np.linspace(-.2, np.pi + .2, k)) for z in ((2.99, 2.7, 2.2, 1.4, .6, .05) if med else (2.95, 1.8, .05))], 60, closed=False, caps=False), 1)
    n = 5 if med else 3
    f.part(ruled([_smooth(FIN, s, n) for s in ((0, .45, 1.15, 1.6) if med else (0, .45, 1.6))], 60, caps=med), 0, INKY)
    f.part(ruled([STAB.whole(s, n) for s in (.08, .98)], 60, caps=False), 0, INKY, mirror=True), f.part(ruled([PLATE.whole(s, 3) for s in ((0, .2, .52) if med else (0, .52))], 60, caps=False), 0, LIME, mirror=True)
    sd = 5 if med else 3
    f.part(rod((1.0, .04, .78), (1.0, .04, 3.5), .040, sd), 0, (.6, .6, .6), mirror=True)
    if med:
        f.part(rod((1.0, .04, 3.5), (1.0, .245, 3.90), .036, sd), 0, (.6, .6, .6), mirror=True)
    for z in (3.02, 1.28):
        f.part(rod((1.0, .05, z), (.45, .62, z), .034, sd), 0, (.6, .6, .6), mirror=True)
    f.part(rod((0, 2.5, MAST[2]), MAST + [0, .06, 0], .06, sd + 1), 0, (.2, .2, .2))
    for j in range(3):  # blades as thin plates seen from both sides
        r = spin("y", 120 * j + 60)
        a = np.array([[.07, .02, .3], [-.07, .02, .3], [-.18, -.145, RADIUS], [.08, -.145, RADIUS]]) @ r.T + MAST
        for g in (1, -1):
            f.add(a, np.tile([0, g * 1.0, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::-g], 0, colour=(.03, .03, .032))
    r = spin("x", 25)
    a = np.array([[0, .06, -TAIL_R], [0, -.06, -TAIL_R], [0, -.06, TAIL_R], [0, .06, TAIL_R]]) @ r.T + TAIL_HUB
    for g in (1, -1):
        f.add(a, np.tile([g * 1.0, 0, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::g], 0, colour=(.03, .03, .032))
    if med:
        f.part(rod((0, 2.02, -3.74), TAIL_HUB, .05, 5), 0, (.6, .6, .6)), f.part(sweep_line(np.array([(0, 2.20, .20), (0, 2.315, -.16)]), ring(.098, 7)), 0, (.16, .14, .12))
        for sx in (1, -1):
            f.part(brick((.10, .09, .03), .01, HULL.deck(3.42, sx * .16, False)[0] + [0, -.035, .06]), 2), f.part(brick((.03, .035, .09), .008, (sx * 1.034, 1.62, -2.70)), 3)
            for z0, z1, y0, y1 in ((1.12, 1.52, 2.13, 2.39), (2.30, 2.58, 2.19, 2.40)):
                q = [COWL.side(z, y, sx) for z, y in ((z0, y0), (z0, y1), (z1, y1), (z1, y0))]
                L.fleet_quad(f, [p + n * .012 for p, n in q][::sx], 7)
    f.put(NAME, level)


def distant():
    f = L.Low()
    sec = lambda z, k=4: HULL.point(np.full(k, float(z)), np.radians([45, 135, 225, 315]))
    f.part(ruled([sec(3.95), sec(2.9), sec(1.2)], 80), 1), f.part(ruled([sec(1.2, 4), sec(-3.7)], 80, caps=False), 0, INKY)
    for sx in (1, -1):
        q = np.array([HULL.side(z, y, sx)[0] + [sx * .02, 0, 0] for z, y in ((3.85, 1.12), (1.4, 1.25), (1.6, 1.95), (3.2, 2.02))])
        f.add(q, np.tile([sx * 1.0, .1, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::-sx], 4)
        q = np.array([[sx * 1.0, 0, .8], [sx * 1.0, 0, 3.8], [sx * 1.0, .10, 3.8], [sx * 1.0, .10, .8]])
        for g in (1, -1):
            f.add(q, np.tile([g * 1.0, 0, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::-g], 0, colour=(.5, .5, .5))
        q = np.array([FIN.place(s, [c_], 0)[0] + [sx * .03, 0, 0] for s, c_ in ((0, 0), (1.6, 0), (1.6, 1), (0, 1))])
        f.add(q, np.tile([sx * 1.0, 0, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::-sx], 0, colour=INKY)
    q = np.array([[-1.04, 1.63, -2.66], [1.04, 1.63, -2.66], [1.04, 1.63, -3.08], [-1.04, 1.63, -3.08]])
    f.add(q, np.tile([0, 1.0, 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], 0, colour=INKY)
    q = np.array([[0, 2.2, 3.0], [-.42, 2.1, 1.2], [.42, 2.1, 1.2], [0, 2.64, 1.8], [0, 2.3, .1]])
    n = unit(q - [0, 1.9, 1.6])
    f.add(q, n, [[0, 3, 1], [0, 2, 3], [1, 3, 4], [3, 2, 4]], 1)
    for j in range(3):
        r = spin("y", 120 * j + 60)
        a = np.array([[.02, .0, .1], [-.18, -.145, RADIUS], [.08, -.145, RADIUS]]) @ r.T + MAST
        f.add(a, np.tile([0, 1.0, 0], (3, 1)), [[0, 2, 1], [0, 1, 2]], 0, colour=(.03, .03, .032))
    f.put(NAME, "distant")


if __name__ == "__main__":
    todo = sys.argv[1:] or ["close", "near", "fleet", "entry"]
    os.makedirs(L.OUT + NAME, exist_ok=True)
    if "close" in todo or "entry" in todo:
        m = build(0)
        write_entry(m)
        if "close" in todo:
            L.close(m, NAME, share=.7, reach=.45, tags=dict(cabin=1.2))
    if "near" in todo:
        L.near(build(1), NAME, hi=.03, reach=.45)
    if "fleet" in todo:
        fleet("medium"), fleet("far"), distant()
