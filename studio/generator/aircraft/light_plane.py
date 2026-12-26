"""A light aircraft for four with one propeller: a high wing without struts, a T tail, a gear that folds. python light_plane.py [close] [near] [fleet] [entry]"""
from shell import *
import levels as L

NAME = "jacana_sanhaco"
NAVY, SKY, MINT = (.010, .035, .110), (.075, .260, .420), (.42, .56, .55)
FLOOR, HIP_F, HIP_R = .800, (.285, 1.265, .93), (.280, 1.275, -.02)
HUB = np.array([0, 1.42, 3.90])

# z, top, bottom, half width, waist, exponents
HULL = Hull([(3.795, 1.43, 1.43, 0, 1.43, 2.2, 2.2), (3.780, 1.66, 1.17, .33, 1.43, 2.3, 2.3), (3.72, 1.725, 1.085, .405, 1.42, 2.3, 2.3), (3.5, 1.79, .985, .475, 1.41, 2.4, 2.4), (3.0, 1.865, .865, .545, 1.40, 2.45, 2.5), (2.35, 1.935, .775, .600, 1.39, 2.5, 2.6),
             (2.05, 1.985, .745, .620, 1.40, 2.45, 2.6), (1.75, 2.085, .725, .632, 1.40, 2.4, 2.65), (1.40, 2.205, .715, .640, 1.40, 2.4, 2.7), (1.05, 2.285, .710, .642, 1.40, 2.45, 2.7), (.70, 2.315, .710, .642, 1.40, 2.5, 2.7), (-.45, 2.310, .715, .635, 1.41, 2.45, 2.7), (-1.0, 2.255, .770, .590, 1.43, 2.35, 2.6),
             (-1.6, 2.120, .895, .490, 1.48, 2.25, 2.4), (-2.3, 1.955, 1.090, .350, 1.54, 2.1, 2.2), (-3.0, 1.850, 1.275, .230, 1.59, 2.05, 2.1), (-3.6, 1.800, 1.420, .150, 1.625, 2, 2), (-3.86, 1.775, 1.500, .110, 1.645, 2, 2)], soft=.07)

WING = Wing([(.3, .3, 2.330, .985, 1.62, .150, 1.8, 1.6), (.62, .62, 2.339, .96, 1.58, .150, 1.8, 1.6), (2.55, 2.55, 2.393, .865, 1.36, .140, 1.0, 1.6), (4.95, 4.95, 2.462, .690, 1.03, .125, -.8, 1.6), (5.10, 5.098, 2.472, .665, .985, .122, -.8, 8), (5.22, 5.212, 2.499, .625, .92, .118, -.8, 22), (5.33, 5.308, 2.553, .565, .83, .115, -.8, 40), (5.43, 5.378, 2.625, .490, .72, .112, -.8, 58), (5.53, 5.424, 2.715, .400, .59, .108, 0, 68), (5.60, 5.448, 2.782, .315, .44, .09, 0, 72)], camber=.020)
FLAP, AILERON = (.72, 2.78, .735), (2.90, 4.86, .76)
FIN = Wing([(0, 0, 1.66, -1.95, 1.86, .045, 0, 90), (.20, 0, 1.86, -2.38, 1.46, .075, 0, 90), (.38, 0, 2.04, -2.66, 1.21, .10, 0, 90), (1.18, 0, 2.83, -3.19, .86, .10, 0, 90)], camber=0)
RUDDER = (.16, 1.08, .64)
TAIL = Wing([(0, 0, 2.86, -3.17, .90, .10, 0, 0), (.10, .10, 2.86, -3.18, .885, .10, 0, 0), (1.50, 1.50, 2.86, -3.40, .60, .09, 0, 0), (1.60, 1.60, 2.86, -3.46, .47, .07, 0, 0)], camber=-.004)
ELEVATOR = (.13, 1.46, .60)
NOSE_PIVOT, NOSE_AXLE, NOSE_R = np.array([0, 1.000, 2.96]), np.array([0, .185, 2.84]), .185
MAIN_PIVOT, MAIN_AXLE, MAIN_R = np.array([.40, .800, -.38]), np.array([1.22, .215, -.46]), .215
MAIN_END = np.array([-.125, .315, -.95])


def lines(s):
    """Panes first, then doors, openings and colours."""
    s.pane("windscreen", flat_line([(2.20, 1.90, 0), (1.985, 1.925, .10), (1.60, 1.735, .05), (1.515, 1.735, .04), (1.075, 2.195, .05), (1.075, 2.5, 0), (2.20, 2.5, 0)]), "glass_front")
    s.pane("side_f", flat_line([(1.335, 1.600, .05), (1.345, 1.690, .05), (.985, 2.075, .06), (.500, 2.085, .06), (.480, 1.560, .06)]), door="door_l1")
    s.pane("side_r", flat_line([(.280, 1.555, .06), (.285, 2.085, .06), (-.420, 2.070, .07), (-.545, 1.900, .08), (-.545, 1.545, .06)]), door="door_l2")
    s.pane("quarter", flat_line([(-.720, 1.560, .05), (-.700, 2.030, .06), (-.900, 2.020, .07), (-1.400, 1.660, .05), (-1.360, 1.585, .04)]))
    front = [(.405, .860, .07), (1.26, .860, .09), (1.435, 1.06, .10), (1.435, 1.700, .05), (1.030, 2.140, .07), (.405, 2.150, .07)]
    rear = [(-.46, .860, .12), (.355, .860, .07), (.355, 2.150, .07), (-.440, 2.135, .09), (-.625, 1.900, .10), (-.625, 1.10, .12)]
    for sx, a, b in ((1, "door_l1", "door_l2"), (-1, "door_r1", "door_r2")):
        s.door(a, flat_line(front), sx, HULL.side(1.435, 1.40, sx)[0] + [sx * .006, 0, 0], (0, -sx, 0), 72, 1.0, inside="leather")
        s.door(b, flat_line(rear), sx, HULL.side(.355, 1.40, sx)[0] + [sx * .006, 0, 0], (0, -sx, 0), 72, 1.0, inside="leather")
    s.door("cargo_l", flat_line([(-2.12, 1.36, .05), (-1.62, 1.34, .05), (-1.62, 1.68, .05), (-2.12, 1.68, .05)]), 1, HULL.side(-1.87, 1.685)[0] + [.004, 0, 0], (0, 0, 1), 95, .9, inside="well")
    s.door("oil_door", All(flat_line([(-.40, 2.92, .03), (-.12, 2.92, .03), (-.12, 3.16, .03), (-.40, 3.16, .03)], plan_view), Half((0, -1, 0), -1.4), r=0), -1, HULL.deck(3.04, -.115)[0] + [0, .002, 0], (0, 0, -1), 80, .6, .02, "bare_dark", half=False)
    # air for the engine: two mouths beside the spinner, one below; warm air leaves under the firewall
    ahead = Half((0, 0, -1), -3.4)
    s.hole("mouths", All(Boxes([(.262, 1.455), (-.262, 1.455)], (.185, .150), .070, front_view), ahead, r=0), .16, "dark", -.01)
    s.hole("mouth_low", All(Boxes([(0, 1.150)], (.250, .075), .036, front_view), ahead, r=0), .16, "dark", -.006)
    under = Half((0, 1, 0), 1.2)
    s.hole("outlet", All(flat_line([(-.30, 2.36, .03), (-.155, 2.36, .02), (-.155, 2.52, .02), (-.30, 2.52, .03)], plan_view), under, r=0), .05)
    s.hole("outlet_r", All(flat_line([(.30, 2.36, .03), (.155, 2.36, .02), (.155, 2.52, .02), (.30, 2.52, .03)], plan_view), under, r=0), .05)
    s.hole("bay_nose", All(flat_line([(-.12, 1.98, .05), (.12, 1.98, .05), (.12, 3.06, .04), (-.12, 3.06, .04)], plan_view), under, r=0), .04, "strut")
    for k, sx in (("bay_l", 1), ("bay_r", -1)):
        q = [(.28, -.27, .05), (.50, -.27, .05), (.435, -1.025, .06), (.20, -1.025, .06)]
        s.hole(k, All(flat_line([(sx * x, z, r) for x, z, r in q], plan_view), under, r=0), .03, "strut")
        # the wheel's own door is shut while the gear is down, and again when it is up
        lid = All(flat_line([(sx * .075, -1.05, .05), (sx * .475, -1.05, .06), (sx * .475, -1.51, .08), (sx * .075, -1.51, .05)], plan_view), Half((0, 1, 0), 1.35), LEFT if sx > 0 else RIGHT, r=0)
        s.door("gear_door_" + k[-1], lid, sx, HULL.deck(-1.28, sx * .078, False)[0], (0, 0, -sx), 86, 1.2, .018, "strut", half=False)
    # colours: a dark belly line that climbs into the fin, a light stripe over it
    low = curve([(3.95, 1.20), (3.0, 1.255), (1.4, 1.275), (-.2, 1.33), (-1.6, 1.50), (-2.6, 1.72), (-3.3, 1.98), (-4.0, 2.30)], .12)
    high = low + np.array([0, .055]) + np.column_stack([np.zeros(len(low)), .045 * np.linspace(0, 1, len(low))])
    top = high + np.array([0, .022])
    peak = high + np.array([0, .060])
    end = lambda w: Line(np.concatenate([w, [(-6, 3), (-6, 0), (6, 0)]]), side_view)
    s.colour("navy", end(low), NAVY), s.colour("gap", end(high), (.80, .81, .80)), s.colour("sky", end(peak), SKY)


def airframe(m):
    lod = m.lod
    zs = np.concatenate([[3.795, 3.793, 3.788, 3.78, 3.765, 3.74, 3.70], np.linspace(3.62, 2.2, 7 if lod else 16), np.linspace(2.1, 1.0, 8 if lod else 22), np.linspace(.9, -.9, 5 if lod else 16), np.linspace(-1.05, -3.86, 9 if lod else 26)])
    s = Shell(m, HULL, HULL.skin(zs, 28 if lod else 84))
    m.tag = "skin"
    lines(s)
    s.build(.004 if lod else .0005, .04 if lod else .05)
    m.tag = "lining"
    s.lining(lambda p: (p[:, 2] < 1.98) & (p[:, 2] > -2.24) & (p[:, 1] > np.where(p[:, 2] > -.62, FLOOR, 1.29)), .045, "headliner")
    s.lining(lambda p: (p[:, 2] > -3.7) & (p[:, 2] < 3.76) & ((p[:, 2] > 2.0) | (p[:, 2] < -2.24)), .012, "primer")
    m.add("vehicle", "strut", *move(lathe([(0, .025), (.07, .022), (.105, .004), (.112, -.03)], m.n(24, 8), 50), (0, 1.645, -3.86), spin("y", 180) @ TO_Z))
    door_cards(m, s)
    return s


def door_cards(m, s):
    """Arm rests, handles in and out, hinges."""
    for sx in (1, -1):
        for node, z0, z1 in (("door_l1", .50, 1.18), ("door_l2", -.42, .24)):
            nd = node if sx > 0 else twin_door(node)
            z = (z0 + z1) / 2
            p, n = HULL.side(z, 1.36, sx)
            m.add(nd, "leather", *move(cushion_block((.060, .050, z1 - z0), 5, 7, .006), p - n * .070))
            if m.lod:
                continue
            m.add(nd, "fabric", *_panel_on(sx, z0 - .02, z1 + .04, .98, 1.26, .047))
            m.add(nd, "bare", *move(box((.115, .022, .016), .006, 1), HULL.side(z1 - .10, 1.475, sx)[0] - np.array([sx * .058, 0, 0]), spin("y", 90)))
            zz = z0 - .045
            p, n = HULL.side(zz, 1.46, sx)
            r = aim(n)
            m.add(nd, "bare_dark", *move(box((.135, .042, .004), .0018, 1), p - n * .0006, r)), m.add(nd, "bare", *move(box((.115, .022, .014), .005, 1), p + n * .008, r))
            hz = {"door_l1": 1.435, "door_l2": .355}[node]
            for y in (1.12, 1.60):
                p, n = HULL.side(hz, y, sx)
                m.add("vehicle", "strut", *rod(p + n * .006 + [0, -.03, 0], p + n * .006 + [0, .03, 0], .009, 8))
    if not m.lod:
        p, n = HULL.side(-2.05, 1.42)
        m.add("cargo_l", "bare", *move(box((.05, .030, .008), .003, 1), p + n * .002, aim(n)))


def _panel_on(sx, z0, z1, y0, y1, depth):
    zs, ys = np.linspace(z0, z1, 7), np.linspace(y0, y1, 5)
    rows = []
    for z in zs:
        p, n = HULL.side(np.full(5, z), ys, sx)
        rows.append(p - n * depth)
    return toward(ruled(rows, 60, closed=False, caps=False), (0, 1.2, (z0 + z1) / 2))


def flying(m):
    """Wing, tail, what moves on them, lamps of the tips."""
    m.tag, lod = "wings", m.lod
    n = 7 if lod else 16
    both = lambda node, mat, q, **k: m.both(node, mat, *q, other=twin(node) if node != "vehicle" else "vehicle", **k)
    f0, f1, fh = FLAP
    a0, a1, ah = AILERON
    k = 2 if lod else 6
    both("vehicle", "paint", ruled([WING.whole(s, n) for s in (.30, f0)], 35)), both("vehicle", "paint", ruled([WING.front_part(s, fh, n) for s in np.linspace(f0, f1, k)], 35))
    both("vehicle", "paint", ruled([WING.whole(s, n) for s in (f1, a0)], 35)), both("vehicle", "paint", ruled([WING.front_part(s, ah, n) for s in np.linspace(a0, a1, k)], 35))
    both("vehicle", "paint", ruled([WING.whole(s, n) for s in (a1, 4.95, 5.10)], 40)), both("vehicle", "livery", ruled([WING.whole(s, n) for s in ((5.10, 5.33, 5.60) if lod else (5.10, 5.22, 5.33, 5.43, 5.53, 5.60))], 40), tint=NAVY)
    # the wing sits on a saddle that runs smoothly into the roof
    for node, (s0, s1, h), drop, deg in (("flap_l", FLAP, .13, 35), ("aileron_l", AILERON, 0, 22)):
        p0, p1, ax = WING.hinge(s0, s1, h, drop)
        m.pair(node, (p0 + p1) / 2), m.part_pair(node, "hinge", ax, open_deg=deg, seconds=3.0 if drop else .4)
        both(node, "paint", ruled([WING.rear_part(s, h) for s in np.linspace(s0 + .006, s1 - .006, k)], 35))
        if drop and not lod:
            for x in (1.0, 2.45):
                q, up = WING.place(x, [h], -1)[0], WING.up(x)
                both("vehicle", "strut", ruled([[q + np.array([dx, dy, dz]) for dx, dy in ((-.012, .02), (.012, .02), (.012, -hh), (-.012, -hh))] for dz, hh in ((.16, .0), (.05, .075), (-.05, .085), (-.10, .05))], 40))
    if not lod:
        for ways, side in (([(.72, .62), (4.86, .64)], 1), ([(2.84, 0.0), (2.84, .62)], 1), ([(2.0, .10), (2.0, .60)], -1), ([(.72, .60), (4.86, .62)], -1), ([(1.2, .24), (1.2, .5)], 1), ([(1.9, .24), (1.9, .5)], 1), ([(1.2, .24), (1.9, .24)], 1), ([(1.2, .5), (1.9, .5)], 1)):
            both("vehicle", "line", wing_line(WING, ways, side, .005), keep=True)
        p = WING.place(1.55, [.37], 1)[0]
        both("vehicle", "bare", move(lathe([(0, .006), (.038, .006), (.042, 0)], 24, 40), p, aim(WING.up(1.55)) @ TO_Z))
        q = WING.place(3.3, [.12], -1)[0]  # pitot
        m.add("vehicle", "bare", *pipe([q, q + [0, -.10, .01], q + [0, -.11, .04], q + [0, -.11, .22]], .008, 8, .02))
    for sx, tint in ((1, NAV_RED), (-1, NAV_GREEN)):
        way = []
        for d in (5.16, 5.30):
            way.append([WING.place(d, [c_], e)[0] * [sx, 1, 1] + [0, .002, .006] for c_, e in ((.09, 1), (.03, 1), (0, 1), (.03, -1), (.09, -1))])
        m.add("vehicle", "lamp_tail", *ruled(way, 60), mark=1.0, tint=tint)
        e = WING.place(5.22, [.985], 0)[0] * [sx, 1, 1]
        m.add("vehicle", "lamp_beacon", *box((.028, .022, .035), .006, 1, e), mark=1.0, tint=STROBE)
        for s, mat, nd in ((3.55, "lamp_low", "light_low"), (3.80, "lamp_high", None)):
            p = WING.place(s, [0.0], 0)[0] * [sx, 1, 1]
            lens(m, "vehicle", mat, p + [0, .004, .012], (0, -.04, 1), .052, .03)
            if nd:
                m.node(f"{nd}_{'l' if sx > 0 else 'r'}", p + [0, 0, .05])
    m.tag = "tail"
    s0, s1, h = ELEVATOR
    both("vehicle", "paint", ruled([TAIL.whole(s, n) for s in (0, s0)], 35)), both("vehicle", "paint", ruled([TAIL.front_part(s, h, n) for s in np.linspace(s0, s1, k)], 35)), both("vehicle", "paint", ruled([TAIL.whole(s, n) for s in (s1, 1.50, 1.60)], 40))
    p0, p1, ax = TAIL.hinge(s0, s1, h)
    m.pair("elevator_l", (p0 + p1) / 2), m.part_pair("elevator_l", "hinge", ax, open_deg=24, seconds=.4)
    both("elevator_l", "livery", ruled([TAIL.rear_part(s, h) for s in np.linspace(s0 + .006, s1 - .006, k)], 35), tint=NAVY)
    s0, s1, h = RUDDER
    parts = [ruled([FIN.whole(s, n) for s in (0, s0)], 35), ruled([FIN.front_part(s, h, n) for s in np.unique(np.concatenate([np.linspace(s0, s1, k), [.20, .38]]))], 35), ruled([FIN.whole(s, n) for s in (s1, 1.18)], 35)]
    p0, p1, ax = FIN.hinge(s0, s1, h)
    m.node("rudder", (p0 + p1) / 2), m.part("rudder", "hinge", ax, open_deg=25, seconds=.4)
    for node, q in (("vehicle", join(parts)), ("rudder", ruled([FIN.rear_part(s, h) for s in np.linspace(s0 + .006, s1 - .006, k)], 35))):
        c = Cutter(Skin(*q))
        fields = [("cap", Line([(-1, 2.56), (-3.2, 2.56), (-5, 2.74), (-5, 4), (-1, 4)], side_view), NAVY), ("bar", Line([(-1, 2.50), (-3.2, 2.50), (-5, 2.68), (-5, 4), (-1, 4)], side_view), (.80, .81, .80)), ("low", Line([(-1, 2.36), (-3.2, 2.36), (-5, 2.54), (-5, 4), (-1, 4)], side_view), SKY)]
        for nm, f, _ in fields:
            c.cut(nm, f, sag=.002, most=.5, least=.05)
        zone = np.zeros(len(c.s.t), int)
        for i, (nm, _, _) in reversed(list(enumerate(fields, 1))):
            zone[c.under(nm)] = i
        for z, qq in slim(c.s, np.ones(len(zone), bool), zone, .004 if lod else .0006, .03).items():
            m.add(node, "livery", *outer(qq), tint=fields[z - 1][2] if z else NAVY, keep=True)
    # the bullet where both tails meet
    rows = []
    for z, r in ((-3.02, .004), (-3.06, .030), (-3.16, .055), (-3.45, .066), (-3.80, .058), (-4.02, .034), (-4.10, .010)):
        a = np.linspace(0, 2 * np.pi, m.n(16, 6), endpoint=False)
        rows.append(np.column_stack([r * np.cos(a), 2.862 + r * .95 * np.sin(a), np.full(len(a), z)]))
    m.add("vehicle", "livery", *ruled(rows, 60), tint=NAVY)
    dome(m, "vehicle", "lamp_beacon", (0, 2.918, -3.50), (0, 1, 0), .028, .045, BEACON)
    dome(m, "vehicle", "lamp_tail", (0, 2.862, -4.082), (0, 0, -1), .013, .018, STROBE)


def saddle(m):
    """Fairing between roof and wing."""
    m.tag = "wings"
    rows = []
    for z, w, y in ((1.10, .20, 2.255), (1.00, .42, 2.290), (.80, .60, 2.325), (.3, .66, 2.345), (-.35, .62, 2.325), (-.75, .44, 2.292), (-1.05, .16, 2.235)):
        rows.append([(w, y - .11, z), (w * .97, y - .02, z), (w * .8, y + .012, z), (0, y + .02, z), (-w * .8, y + .012, z), (-w * .97, y - .02, z), (-w, y - .11, z)])
    m.add("vehicle", "paint", *away(ruled(rows, 60, closed=False, caps=False), (0, 1.5, 0)))


def nose(m):
    """Spinner, blades, what is seen through the mouths, exhaust."""
    m.tag, lod = "nose", m.lod
    m.node("propeller", HUB), m.part("propeller", "spin", (0, 0, 1), ratio=1.0)
    prof = [(0, 4.100), (.022, 4.093), (.062, 4.055), (.105, 3.99), (.140, 3.915), (.158, 3.845), (.160, 3.812), (.150, 3.808)]
    m.add("propeller", "livery", *_axis(prof, m.n(40, 12)), tint=(.62, .63, .65))
    n = 9 if not lod else 4
    for k in range(3):
        rows = []
        for f in np.linspace(0, 1, n):
            r = .10 + .845 * f
            c = np.interp(f, [0, .08, .20, .45, .75, .93, 1], [.060, .068, .100, .122, .106, .074, .034])
            a = np.radians(np.interp(f, [0, .15, .5, 1], [38, 44, 62, 73]))
            th = np.interp(f, [0, .1, .3, 1], [.030, .020, .010, .004])
            way, flat = np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])
            mid = np.array([0, r, 0])
            rows.append([mid + way * c * .46, mid + way * c * .16 + flat * th, mid - way * c * .22 + flat * th * .8, mid - way * c * .54, mid - way * c * .22 - flat * th * .3, mid + way * c * .16 - flat * th * .4])
        blade = move(ruled(rows, 50), HUB + [0, 0, -.015], spin("z", 120 * k + 30))
        m.add("propeller", "cockpit_dark", *blade)
        if not lod:  # yellow tips
            t = [np.array(r_) for r_ in rows[-2:]]
            m.add("propeller", "yellow", *move(ruled([t[0] + (t[1] - t[0]) * .35 + (t[0] - t[0].mean(0)) * .06, t[1] + (t[1] - t[1].mean(0)) * .10 + [0, .002, 0]], 50), HUB + [0, 0, -.015], spin("z", 120 * k + 30)))
    m.add("vehicle", "bare_dark", *_axis([(.05, 3.815), (.135, 3.815), (.135, 3.77)], m.n(24, 8)))
    if not lod:
        engine(m)
    for sx in (1, -1):
        m.add("vehicle", "burnt", *pipe([(sx * .24, 1.00, 2.72), (sx * .245, .88, 2.62), (sx * .25, .800, 2.50), (sx * .25, .745, 2.36)], .030, m.n(14, 5), .03, caps=False))
    m.node("exhaust_1", (-.25, .745, 2.35))
    lens(m, "vehicle", "lamp_drl", HULL.deck(3.62, 0, False)[0] + [0, .055, .06], (0, -.10, 1), .036, .025)


def _axis(prof, sides):
    q = move(lathe(prof, sides, 40), (0, HUB[1], 0), TO_Z)
    p, n, t = q
    return q if ((p - [0, HUB[1], 3.7]) * n).sum() > 0 else (p, -n, t[:, ::-1])


def engine(m):
    """A flat four with its baffles: seen through the mouths and the oil door."""
    m.add("vehicle", "bare_dark", *box((.30, .26, .62), .03, 1, (0, 1.42, 3.32)))
    for sx in (1, -1):
        for z in (3.16, 3.46):
            for k in range(7):
                m.add("vehicle", "bare_dark", *brick((.012, .17, .19), .003, (sx * (.17 + .026 * k), 1.43, z)))
            m.add("vehicle", "strut", *box((.05, .13, .17), .015, 1, (sx * .365, 1.43, z)))
            m.add("vehicle", "orange", *pipe([(sx * .33, 1.50, z), (sx * .26, 1.60, z - .02), (sx * .08, 1.62, 3.0)], .006, 5, .05))
    m.add("vehicle", "dark", *box((.74, .010, .58), .004, 1, (0, 1.60, 3.24)))
    m.add("vehicle", "steel", *move(slab(rounded(1.00, .92, .22), .012), (0, 1.35, 2.30)))
    m.add("vehicle", "yellow", *rod((-.26, 1.70, 3.04), (-.26, 1.74, 3.04), .022, 12))


def gear(m):
    m.tag, lod = "gear", m.lod
    # nose leg folds back into the tunnel between the feet
    p, a = NOSE_PIVOT, NOSE_AXLE
    m.node("gear_nose", p), m.node("wheel_nose", a, "gear_nose")
    end = np.array([0, .955, 2.12]) - p
    was = a - p
    deg = np.degrees(np.arctan2(end[1], -end[2]) - np.arctan2(was[1], -was[2]))
    m.part("gear_nose", "hinge", (1, 0, 0), open_deg=round(float(abs(deg)), 2), seconds=6.0), m.part("wheel_nose", "wheel", (1, 0, 0), steers=True)
    d = unit(a - p)
    g = "gear_nose"
    fork = a - d * .30
    m.add(g, "strut", *rod(p, p + d * .36, .034, m.n(14, 5))), m.add(g, "chrome", *rod(p + d * .35, fork, .023, m.n(14, 5))), m.add(g, "strut", *rod(p + [-.10, 0, 0], p + [.10, 0, 0], .024, m.n(12, 4)))
    for sx in (1, -1):
        m.add(g, "strut", *pipe([fork + [sx * .012, 0, 0], fork + [sx * .062, -.03, 0], fork + [sx * .078, -.10, 0] + d * .02, a + [sx * .078, 0, 0]], .014, m.n(9, 4), .04, squash=1.0))
    m.add("wheel_nose", "steel", *rod(a - [.085, 0, 0], a + [.085, 0, 0], .012, 8))
    put_wheel(m, "wheel_nose", a, NOSE_R, .118, .078)
    if not lod:
        m.add(g, "steel", *rod(fork + [0, .01, -.03], fork + [0, .11, -.10], .010, 8)), m.add(g, "steel", *rod(fork + [0, .20, -.03], fork + [0, .11, -.10], .010, 8))
    for sx, nd in ((1, "gear_door_nose_l"), (-1, "gear_door_nose_r")):  # two leaves that hang open beside the leg
        zs = np.linspace(2.02, 3.03, 2 if lod else 6)
        top = np.array([HULL.deck(z, .12, False)[0] for z in zs])
        rows = [[(sx * (.121 + e), y - f, z) for e, f in ((0, 0), (.012, 0), (.016, .112), (.004, .112))] for (x, y, _), z in zip(top, zs)]
        m.node(nd, (sx * .122, float(top[:, 1].mean()), 2.52))
        m.add(nd, "paint", *ruled(rows, 40))
        m.part(nd, "hinge", (0, 0, -sx), open_deg=88, seconds=1.5)
    box_well(m, (-.12, .12), (1.98, 3.06), 1.19)
    # main legs: sprung blades that turn back and in, wheels lie flat under the bags
    axis, deg = fold(MAIN_AXLE - MAIN_PIVOT, MAIN_END, (1, 0, 0), (0, 1, 0))
    m.pair("gear_l", MAIN_PIVOT), m.part_pair("gear_l", "hinge", axis, open_deg=deg, seconds=6.0)
    for sx, g, w in ((1, "gear_l", "wheel_l"), (-1, "gear_r", "wheel_r")):
        f = np.array([sx, 1, 1])
        p, a = MAIN_PIVOT * f, MAIN_AXLE * f
        m.node(w, a, g), m.part(w, "wheel", (1, 0, 0), steers=False)
        way = curve([MAIN_PIVOT, MAIN_PIVOT + [.18, -.055, -.015], MAIN_PIVOT + [.50, -.28, -.05], MAIN_AXLE + [-.12, .075, 0], MAIN_AXLE + [-.085, .0, 0]], .20 if lod else .05) * f
        m.add(g, "paint", *sweep_line(way, rounded(.030, .092, .013)[::2 if lod else 1], up=(0, 0, 1), scale=np.linspace(1.15, .72, len(way))))
        m.add(g, "strut", *rod(p + [0, 0, .09], p - [0, 0, .09], .036, m.n(14, 5)))
        m.add(w, "steel", *rod(a - np.array([.09, 0, 0]) * f, a + np.array([.055, 0, 0]) * f, .014, 8))
        put_wheel(m, w, a, MAIN_R, .150, .090, sx)
        if not lod:
            m.add(g, "burnt", *move(lathe([(.03, .010), (.080, .010), (.080, -.002), (.03, -.002)], 24, 40), a - np.array([.082, 0, 0]) * f)), m.add(g, "bare_dark", *box((.045, .060, .050), .008, 1, a + np.array([-.085, .065, -.02]) * f))
        box_well(m, tuple(sorted((sx * .070, sx * .480))), (-1.51, -.63), 1.32), box_well(m, tuple(sorted((sx * .19, sx * .505))), (-.63, -.26), .99)


def box_well(m, xs, zs, high):
    """The bay over an opening of the belly."""
    x0, x1, z0, z1 = *xs, *zs
    c = np.array([(x0 + x1) / 2, .9, (z0 + z1) / 2])
    low = lambda x, z: float(HULL.deck(z, x, False)[0][1]) + .010
    parts = []
    for q in ([(x0, low(x0, z0), z0), (x0, low(x0, z1), z1), (x0, high, z1), (x0, high, z0)], [(x1, low(x1, z0), z0), (x1, low(x1, z1), z1), (x1, high, z1), (x1, high, z0)], [(x0, low(x0, z0), z0), (x1, low(x1, z0), z0), (x1, high, z0), (x0, high, z0)], [(x0, low(x0, z1), z1), (x1, low(x1, z1), z1), (x1, high, z1), (x0, high, z1)],
              [(x0, high, z0), (x1, high, z0), (x1, high, z1), (x0, high, z1)]):
        q = np.array(q, float)
        n, t = unit(np.cross(q[1] - q[0], q[2] - q[0])), np.array([[0, 1, 2], [0, 2, 3]])
        parts.append((q, np.tile(n, (4, 1)), t) if n @ (c - q.mean(0)) > 0 else (q, np.tile(-n, (4, 1)), t[:, ::-1]))
    m.add("vehicle", "primer", *join(parts))


def cabin(m):
    m.tag, lod = "cabin", m.lod
    floor_plate(m, HULL, np.linspace(2.0, -.62, 5), FLOOR), floor_plate(m, HULL, np.linspace(-.62, -2.24, 5), 1.33)
    wall_across(m, HULL, 2.0, FLOOR - .02, 1.93, -1, mat="cockpit_dark"), wall_across(m, HULL, -2.24, 1.30, 1.90, 1, mat="headliner"), wall_across(m, HULL, -.62, FLOOR, 1.33, 1, mat="carpet")
    for x, z, name in ((HIP_F[0], HIP_F[2], "seat_driver"), (-HIP_F[0], HIP_F[2], "seat_front")):
        hip = np.array([x, HIP_F[1], z])
        pilot_seat(m, hip, FLOOR, half=.222), m.node(name, hip)
        pedals(m, x, FLOOR - .02, 1.60, .085)
        yoke(m, "yoke_l" if x > 0 else "yoke_r", hip + [0, .165, .41], 12, .150, .075, None, x > 0)
        m.add("vehicle", "cockpit_dark", *rod(hip + [0, .125, .43], hip + [0, .175, .72], .015, m.n(12, 5)))
    for sx, name in ((1, "seat_rear_l"), (-1, "seat_rear_r")):
        hip = np.array(HIP_R) * [sx, 1, 1]
        pilot_seat(m, hip, FLOOR, half=.235, legs="column"), m.node(name, hip)
    # panel: a face that leans forward, two large screens, spare dials, radios
    tilt = spin("x", 8) @ spin("y", 180)
    at = np.array([0, 1.565, 1.545])
    face = [(-.555, -.150), (.555, -.150), (.575, .120), (.42, .175), (-.42, .175), (-.575, .120)]
    m.add("vehicle", "cockpit", *move(slab(face, .03, .006, 1), at, tilt))
    on = lambda x, y, d=.0335: at + tilt @ np.array([-x, y, d])
    Panel(m, "vehicle", on(.300, .020, .046), tilt, (.265, .195)).flight(), Panel(m, "vehicle", on(-.150, .020, .046), tilt, (.265, .195)).map()
    for k, (y, needle) in enumerate(((.085, 70), (.015, -30), (-.055, 160))):
        Panel(m, "vehicle", on(.090, y, .040), tilt, (.062, .062), .030).dial(needle, arcs=((-120, 20, "green"), (20, 45, "red")) if k == 0 else ())
    Panel(m, "vehicle", on(-.395, .070, .040), tilt, (.150, .055), .006).text(3, "amber"), Panel(m, "vehicle", on(-.395, -.005, .040), tilt, (.150, .055), .006).text(3, "cyan")
    switches(m, on(.33, -.112), tilt, (.26, .045), 1, 9, .1, 2), switches(m, on(-.33, -.112), tilt, (.26, .045), 1, 9, .1, 9), switches(m, on(-.395, -.060), tilt, (.15, .03), 1, 6, .4, 3)
    if not lod:
        for x in (-.49, .49):  # air for the crew
            m.add("vehicle", "knob", *move(lathe([(.030, .004), (.034, .008), (.040, .006), (.042, 0)], 20, 40), on(x, .055), tilt @ TO_Z)), m.add("vehicle", "dark", *move(lathe([(0, .002), (.030, .004)], 16, 40), on(x, .055), tilt @ TO_Z))
    rows = []
    for x in np.linspace(-.575, .575, 5 if lod else 13):
        b = .05 * (abs(x) / .575) ** 3
        y = 1.752 - .075 * (abs(x) / .575) ** 3.5
        rows.append([(x, y - .022, 1.500 + b), (x, y - .002, 1.470 + b), (x, y + .018, 1.480 + b), (x, y + .020, 1.70), (x, y + .035, 1.985), (x, y - .05, 1.985)])
    m.add("vehicle", "dash_pad", *ruled(rows, 50))
    # quadrant with throttle, propeller and mixture, trim wheel, flap switch
    ped = [[(x, y, z) for x, y in ((-.075, FLOOR), (-.075, h), (.075, h), (.075, FLOOR))] for z, h in ((1.03, 1.02), (1.30, 1.09), (1.42, 1.33), (1.545, 1.41))]
    m.add("vehicle", "cockpit", *ruled(ped, 40))
    for x, k in ((.040, "dark"), (0, "yellow"), (-.040, "red")):
        lever(m, (x, 1.24, 1.375), .13, k, (.026, .026, .026), -38)
    m.add("vehicle", "dark", *move(lathe([(.03, .012), (.070, .012), (.074, 0), (.070, -.012), (.03, -.012)], m.n(24, 8), 40), (0, 1.075, 1.19)))
    # sun visors, dome lamp, compass on the post, bags behind
    if not lod:
        for sx in (1, -1):
            m.add("vehicle", "headliner", *move(box((.34, .012, .13), .005, 1), (sx * .27, 2.165, 1.06), spin("x", 20)))
        m.add("vehicle", "dark", *box((.055, .055, .050), .012, 2, (0, 1.99, 1.63))), m.add("vehicle", "dark", *rod((0, 1.99, 1.64), (0, 2.09, 1.60), .006, 6))
        for s_, x, y, z, c_ in (((.46, .30, .24), .10, 1.485, -.90, "red"), ((.32, .24, .30), -.12, 1.455, -1.32, "bin"), ((.24, .18, .36), .10, 1.425, -1.85, "orange")):
            m.add("vehicle", c_, *box(s_, .045, 2, (x, y, z)))
        for sx in (1, -1):
            m.add("vehicle", "wall_low", *box((.012, .05, .16), .005, 1, (sx * .515, 2.10, .37)))
    m.add("vehicle", "glow", *box((.16, .012, .08), .005, 1, (0, 2.222, .36)))
    for sx in (1, -1):
        m.add("vehicle", "glow", *move(lathe([(0, .006), (.016, .005), (.018, 0)], m.n(12, 6), 40), (sx * .17, 2.213, .10), spin("z", -90)))


def marks(m):
    m.tag = "marks"
    for s in (1, -1):
        sticker(m, HULL, "reg_plane", (-1.99, 1.835), .80, s, NAVY, lift=.006 if m.lod else .003, cells=(4, 2) if m.lod else (20, 8))
        if not m.lod:
            sticker(m, HULL, "wing", (2.86, 1.62), .20, s, SKY, lift=.0015, cells=(3, 3))
    if not m.lod:
        for z, h in ((-1.25, .26), (-1.75, .20)):
            p, n = HULL.deck(z)
            m.add("vehicle", "dark", *rod(p, p + [0, h, -h * .45], .004, 6, .0015)), m.add("vehicle", "dark", *move(lathe([(0, .012), (.012, .008), (.02, 0)], 12, 40), p, aim(n) @ TO_Z))
        for sx in (1, -1):  # step under the front doors
            p, n = HULL.side(.72, .84, sx)
            m.add("vehicle", "strut", *pipe([p + n * -.02, p + n * .07 + [0, -.10, 0], p + n * .10 + [0, -.17, 0]], .010, 8, .03)), m.add("vehicle", "rubber", *box((.075, .014, .13), .005, 1, p + n * .10 + [sx * .02, -.178, 0]))


def build(lod):
    m = Air(lod)
    airframe(m)
    flying(m), saddle(m), nose(m), gear(m), cabin(m), marks(m)
    for sx, a, b in ((1, "door_l1", "door_l2"), (-1, "door_r1", "door_r2")):
        m.node("enter_" + a, (sx * 1.10, 0, .30)), m.node("enter_" + b, (sx * 1.12, 0, -.86))
    m.node("cargo", (0, 1.34, -1.55))
    return m


def write_entry(m):
    points = [n for n in m.nodes if n.startswith(("seat_", "enter_", "grip_", "light_", "exhaust")) or n == "cargo"]
    looks = dict(paints=[dict(name="White", color=[.74, .75, .75], flake=.03), dict(name="Cream", color=[.70, .64, .50], flake=.03), dict(name="Silver", color=[.42, .43, .45], flake=.80), dict(name="Signal yellow", color=[.72, .40, .02], flake=.05)],
                 rims=[dict(name="Grey", style="aircraft", color=[.62, .63, .65])], liveries=[],
                 interiors=[dict(name="Sand", leather=[.30, .23, .16], fabric=[.20, .17, .13], thread=[.55, .48, .38]), dict(name="Graphite", leather=[.026, .025, .026], fabric=[.055, .057, .063], thread=[.34, .33, .31]), dict(name="Navy", leather=[.022, .034, .060], fabric=[.12, .13, .15], thread=[.45, .45, .44])])
    L.entry(m, NAME, points, base="light_plane", name="Sanhaço", brand="Jaçanã", size=dict(length_m=8.2, width_m=10.92, height_m=2.96, tolerance_m=.03), seat_clips=dict(seat_driver="cabDrive", seat_front="cabRide", seat_rear_l="cabRide", seat_rear_r="cabRide"),
            lamps=["lamp_low", "lamp_high", "lamp_drl", "lamp_tail", "lamp_beacon", "lamp_cabin"], cabin_box=dict(middle=[0, 1.52, .2], half=[.64, .78, 1.85]), **looks, licences=L.OWN)


def fleet(level):
    f, med = L.Low(), level == "medium"
    zs = [3.795, 3.76, 3.5, 2.9, 2.05, 1.7, 1.05, -.45, -1.2, -2.0, -3.0, -3.86] if med else [3.795, 3.70, 2.05, 1.05, -.8, -3.86]
    sides = 14 if med else 8
    c = Cutter(HULL.skin(zs, sides, angles=np.linspace(0, 2 * np.pi, sides, endpoint=False) + (np.pi / sides if med else 0)))
    way = dict(sag=.02, most=1.5, least=.18, least_cross=.10)
    glass = [flat_line([(2.20, 1.90), (1.985, 1.925), (1.60, 1.735), (1.515, 1.735), (1.075, 2.195), (1.075, 2.5), (2.20, 2.5)]), flat_line([(1.345, 1.60), (1.345, 1.69), (.985, 2.08), (.49, 2.08), (.48, 1.56)]), flat_line([(.28, 1.555), (.285, 2.085), (-.42, 2.07), (-.545, 1.9), (-.545, 1.545)]), flat_line([(-.72, 1.56), (-.70, 2.03), (-.90, 2.02), (-1.40, 1.66), (-1.36, 1.585)])]
    if not med:
        glass = [flat_line([(2.2, 1.90), (1.985, 1.90), (1.55, 1.66), (-1.35, 1.60), (-.90, 2.06), (1.05, 2.12), (1.075, 2.5), (2.2, 2.5)])]
    c.cut("glass", Any(*glass), **way)
    c.cut("navy", Line([(4, 1.20), (1.4, 1.275), (-.2, 1.33), (-1.6, 1.50), (-2.6, 1.72), (-4.0, 2.30), (-6, 3), (-6, 0), (6, 0)], side_view), sag=9, most=9, least=2, least_cross=1)
    zone = np.where(c.under("glass"), 1, np.where(c.under("navy"), 2, 0))
    f.zones(c.s, np.ones(len(zone), bool), zone, {0: (1, None), 1: (4, None), 2: (0, NAVY)}, 900 if med else 112, error=.012 if med else .3)
    n = 6 if med else 3
    f.part(ruled([WING.whole(s, n) for s in ((.3, 2.55, 4.95, 5.10) if med else (.3, 5.10))], 60, caps=med), 1, mirror=True)
    f.part(ruled([WING.whole(s, n) for s in ((5.10, 5.33, 5.60) if med else (5.10, 5.60))], 60, caps=med), 0, NAVY, mirror=True)
    f.part(ruled([TAIL.whole(s, 5 if med else 3) for s in (0, 1.6)], 60, caps=med), 1, mirror=True)
    f.part(ruled([FIN.whole(s, 5 if med else 3) for s in ((0, .38, 1.18) if med else (0, 1.18))], 60, caps=med), 0, NAVY)
    if med:
        f.part(ruled([np.column_stack([r * np.cos(a := np.linspace(0, 2 * np.pi, 6, endpoint=False)), 2.862 + r * np.sin(a), np.full(6, z)]) for z, r in ((-3.03, .02), (-3.45, .066), (-4.10, .012))], 60), 0, NAVY)
        f.part(_axis([(0, 4.10), (.11, 3.98), (.16, 3.81)], 10), 0, (.5, .5, .52))
        for sx in (1, -1):
            f.part(brick((.19, .15, .02), .02, (sx * .262, 1.455, 3.782)), 7)
            e = WING.place(5.24, [.02], 0)[0] * [sx, 1, 1]
            f.part(brick((.05, .05, .06), .01, e), 3)
            p = WING.place(3.67, [0.0], 0)[0] * [sx, 1, 1] + [0, .004, .012]
            L.fleet_quad(f, [p + [a, b, 0] for a, b in ((-.17, -.045), (.17, -.045), (.17, .045), (-.17, .045))], 2)
    else:
        f.part(_axis([(0, 4.10), (.17, 3.80)], 5), 0, (.5, .5, .52))
    for k in range(3):
        r = spin("z", 120 * k + 30)
        a = np.array([[-.05, .10, .03], [.05, .10, -.03], [.045, .92, -.012], [-.045, .92, .012]]) @ r.T + HUB
        for g in (1, -1):
            f.add(a, np.tile([0, 0, g * 1.0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::g], 0, colour=(.03, .03, .032))
    k = 12 if med else 5
    f.wheel(NOSE_AXLE, NOSE_R, .118, k), f.wheel(MAIN_AXLE, MAIN_R, .15, k, mirror=True)
    side = 5 if med else 3
    f.part(rod(NOSE_PIVOT, NOSE_AXLE + [0, .15, 0], .035, side), 0, (.6, .6, .6))
    f.part(rod(MAIN_PIVOT, MAIN_AXLE, .045, side), 1, mirror=True)
    f.put(NAME, level)


def distant():
    f = L.Low()
    sec = lambda z, k=4: HULL.point(np.full(k, float(z)), np.radians([45, 135, 225, 315]))
    f.part(ruled([sec(3.6), sec(1.0)], 80), 1), f.part(ruled([sec(1.0), sec(-3.8)], 80, caps=False), 1)
    def flat(w, s0, s1, part, colour=None, mirror=True):
        q = np.array([w.place(s0, [0.0], 0)[0], w.place(s1, [0.0], 0)[0], w.place(s1, [1.0], 0)[0], w.place(s0, [1.0], 0)[0]])
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        for k in (1, -1):
            f.part((q + n * k * .03, np.tile(n * k, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::k]), part, colour, mirror=mirror)
    flat(WING, .3, 5.6, 1), flat(TAIL, 0, 1.6, 1), flat(FIN, 0, 1.18, 0, NAVY, False)
    for sx in (1, -1):
        q = np.array([HULL.side(z, y, sx)[0] + [sx * .03, 0, 0] for z, y in ((1.7, 1.72), (-1.2, 1.62), (-.7, 2.05), (1.1, 2.12))])
        f.add(q, np.tile([sx * 1.0, 0, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::-sx], 4)
        f.add(np.array([[sx * .5, .75, -.38], [sx * 1.3, 0, -.25], [sx * 1.3, 0, -.65]]), np.tile([sx * .7, .7, 0], (3, 1)), [[0, 1, 2]], 0, colour=(.03, .03, .03))
    f.add(np.array([[0, .8, 2.9], [0, 0, 3.0], [0, 0, 2.65]]), np.tile([1.0, 0, 0], (3, 1)), [[0, 1, 2], [0, 2, 1]], 0, colour=(.03, .03, .03))
    for s in (1, -1):
        f.add(np.array([[-.12, 1.42, 4.1 * 1.0], [.12, 1.42, 4.1], [.05, 1.42 + s * .94, 3.95], [-.05, 1.42 + s * .94, 3.95]]), np.tile([0, 0, 1.0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::s], 0, colour=(.03, .03, .03))
    f.put(NAME, "distant")


if __name__ == "__main__":
    todo = sys.argv[1:] or ["close", "near", "fleet", "entry"]
    os.makedirs(L.OUT + NAME, exist_ok=True)
    if "close" in todo or "entry" in todo:
        m = build(0)
        write_entry(m)
        if "close" in todo:
            L.close(m, NAME, share=.7, reach=.45, tags=dict(gear=.6, cabin=1.2))
    if "near" in todo:
        L.near(build(1), NAME, hi=.03, reach=.45)
    if "fleet" in todo:
        fleet("medium"), fleet("far"), distant()
