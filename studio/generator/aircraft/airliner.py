"""A twin-jet with one aisle, 38 m long, in the colours of an invented airline. python airliner.py [close] [near] [fleet] [entry]"""
from crew import *
import levels as L

NAME = "jacana_tapajos"
TEAL, CORAL, AMBER, SAND = (.004, .085, .115), (.62, .085, .035), (.80, .30, .025), (.74, .66, .50)
GREY, BELLY = (.43, .45, .47), (.40, .42, .44)
BEND = 16.905  # where the wing begins to turn up

# z, top, bottom, half width, waist, exponents
HULL = Hull([(19.0, 3.10, 3.10, 0, 3.10, 2, 2), (18.8, 3.59, 2.64, .51, 3.11, 2, 2), (18.4, 3.94, 2.35, .87, 3.14, 2, 2), (17.8, 4.28, 2.13, 1.17, 3.20, 2, 2), (17.1, 4.62, 1.97, 1.41, 3.29, 2, 2), (16.4, 4.98, 1.87, 1.58, 3.40, 2.02, 2), (15.7, 5.33, 1.79, 1.73, 3.52, 2.04, 2),
             (14.9, 5.58, 1.735, 1.845, 3.62, 2.04, 2), (13.9, 5.72, 1.71, 1.92, 3.70, 2.02, 2), (12.8, 5.765, 1.70, 1.955, 3.74, 2, 2), (11.5, 5.77, 1.70, 1.96, 3.75, 2, 2), (-6.2, 5.77, 1.70, 1.96, 3.75, 2, 2), (-8.0, 5.77, 1.80, 1.95, 3.78, 2, 2), (-10, 5.76, 2.10, 1.88, 3.88, 2, 2),
             (-12, 5.73, 2.58, 1.70, 4.10, 2, 2), (-14, 5.66, 3.14, 1.39, 4.37, 2, 2), (-16, 5.53, 3.74, 1.00, 4.62, 2, 2), (-17.6, 5.36, 4.24, .63, 4.79, 2, 2), (-18.6, 5.21, 4.55, .37, 4.88, 2, 2), (-19.0, 5.13, 4.66, .25, 4.895, 2, 2)], soft=.45)
BELT = Hull([(8.6, 3.2, 1.86, 1.0, 2.55, 2.2, 2.2), (7.4, 3.25, 1.70, 1.52, 2.55, 2.2, 2.3), (6.0, 3.3, 1.55, 1.92, 2.55, 2.2, 2.5), (4.0, 3.3, 1.48, 2.10, 2.55, 2.2, 2.6), (0.5, 3.3, 1.48, 2.10, 2.55, 2.2, 2.6), (-1.5, 3.3, 1.53, 1.98, 2.55, 2.2, 2.5), (-3.2, 3.25, 1.66, 1.62, 2.55, 2.2, 2.3), (-4.8, 3.2, 1.84, 1.0, 2.55, 2.2, 2.2)], soft=.5)

FLOOR, WINDOW, PITCH = 3.02, 4.09, .533
DOORS = {"door_l1": (12.98, 12.12), "door_l2": (-10.92, -11.74)}
SILL, HEAD = 3.03, 4.96
EXIT = (1.72, 1.14, 3.44, 4.52)
HATCH = {"cargo_f": (9.9, 8.1), "cargo_r": (-5.5, -7.1)}
WINDOWS = [z for z in np.arange(11.55, -10.6, -PITCH)]
ROWS = [z for z in np.arange(11.0, -10.4, -.80)]
NOSE_GEAR, MAIN_GEAR = (0, 2.28, 13.30), (3.50, 2.52, 1.20)
ENGINE = np.array([5.75, 1.72, 0.0])


def main_wing():
    """The leading edge runs straight; the tip turns up in one bend to 18 m from the middle."""
    le = lambda x: 6.0 - (x - 1.9) * .525
    y = lambda x: 2.55 + (x - 1.9) * .090
    rows = [(1.0, y(1.0) - .02, le(1.0), 7.15, .145, 2.5, 5.1), (1.9, y(1.9), le(1.9), 6.60, .142, 2.3, 5.1), (6.3, y(6.3), le(6.3), 3.94, .118, .8, 5.1), (BEND, y(BEND), le(BEND), 1.62, .105, -1.6, 5.1)]
    x0, y0, z0, chord, *_ = rows[-1]
    a, s = np.radians(5.1), 0.0
    for k in range(1, 9):
        b = np.radians(5.1 + 69 * k / 8)
        step = .78 * (b - a)
        x0, y0, s = x0 + step * np.cos((a + b) / 2), y0 + step * np.sin((a + b) / 2), s + step
        z0, chord, a = z0 - step * (.55 + .5 * k / 8), chord - step * .42, b
        rows.append((x0, y0, z0, chord, .105 - .02 * k / 8, -1.6 + 1.2 * k / 8, np.degrees(b)))
    for k in range(3):
        x0, y0, z0, chord = x0 + .47 * np.cos(a), y0 + .47 * np.sin(a), z0 - .47 * 1.08, chord - .205
        rows.append((x0, y0, z0, chord, .084, 0, np.degrees(a)))
    x0, y0, z0, chord = x0 + .07 * np.cos(a), y0 + .07 * np.sin(a), z0 - .13, chord * .72
    rows.append((x0, y0, z0, chord, .07, 0, np.degrees(a)))
    way = np.concatenate([[0], np.cumsum([np.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(rows, rows[1:])])]) + rows[0][0]
    return Wing([(w, *r) for w, r in zip(way, rows)]), way[-1], x0


WING, TIP, TIP_X = main_wing()
AT = lambda x: float(np.interp(x, WING.r[:, 1], WING.r[:, 0]))  # way along the span over a place x
FLAPS = {"flap_l1": (2.12, 5.35, .755), "flap_l2": (6.35, 12.35, .735), "aileron_l": (12.75, 16.55, .745)}
TAIL = Wing([(.2, .2, 4.74, -14.05, 3.75, .11, -1, 6), (6.05, 6.02, 5.33, -17.55, 1.42, .09, -1, 6), (6.2, 6.2, 5.35, -17.80, 1.05, .07, -1, 6)], camber=-.006)
ELEVATOR = (.95, 5.85, .70)
FIN = Wing([(0, 0, 4.9, -10.9, 7.35, .055, 0, 90), (.85, 0, 5.75, -12.15, 5.75, .085, 0, 90), (1.6, 0, 6.5, -13.02, 4.72, .105, 0, 90), (6.85, 0, 11.75, -17.05, 1.86, .10, 0, 90), (7.1, 0, 12.0, -17.42, 1.36, .08, 0, 90)], camber=0)
RUDDER = (1.05, 6.75, .69)


# ------------------------------------------------------------------------------------------------ lines
def lines(c, lod):
    """All lines of the fuselage. Order matters: the first name that holds a place gives it its looks."""
    front = Round(15.15, 1.0)
    pane = lambda q: Line(outline([(a, y, r) for a, y, r in q], step=.05), front)
    fine = dict(sag=.004 if lod else .0012, most=.25, least=.05 if lod else .012, least_cross=.03 if lod else .006)
    c.cut("pane_1", pane([(.035, 4.545, .03), (.640, 4.500, .05), (.625, 5.075, .05), (.035, 5.105, .03)]), **fine)
    c.cut("pane_2", pane([(.705, 4.495, .05), (1.165, 4.470, .05), (1.150, 5.035, .06), (.690, 5.070, .05)]), **fine)
    c.cut("pane_3", pane([(1.230, 4.465, .05), (1.720, 4.520, .04), (1.60, 4.80, .10), (1.215, 5.025, .08)]), **fine)
    c.cut("mask", pane([(-.2, 4.470, 0), (.5, 4.425, 0), (1.25, 4.385, .2), (1.95, 4.500, .03), (1.66, 4.86, .25), (1.20, 5.10, .3), (.62, 5.150, .1), (-.2, 5.185, 0)]), **fine)
    row = dict(sag=.010 if lod else .0022, most=.5, least=.09 if lod else .03, least_cross=.05 if lod else .02)
    c.cut("windows", Boxes([(z, WINDOW) for z in WINDOWS if not EXIT[1] - .22 < z < EXIT[0] + .22], (.24, .35), .105), **row)
    box_ = lambda z1, z0, y0, y1, r: Line(outline([(z0, y0, r), (z1, y0, r), (z1, y1, r), (z0, y1, r)], step=.1), side_view)
    c.cut("peep", Boxes([((a + b) / 2, WINDOW + .10) for a, b in DOORS.values()], (.16, .24), .07), **row)
    c.cut("exit_pane", Boxes([((EXIT[0] + EXIT[1]) / 2, WINDOW)], (.24, .35), .105), **row)
    edge = dict(sag=.004 if lod else .0015, most=.5, least=.08 if lod else .025, least_cross=.05 if lod else .02)
    g = .012 if lod else .007
    for name, f in [("doors", Any(*[box_(a, b, SILL, HEAD, .14) for a, b in DOORS.values()])), ("exits", box_(*EXIT[:2], *EXIT[2:], .10)), ("hatches", All(Any(*[box_(a, b, 1.98, 3.02, .10) for a, b in HATCH.values()]), RIGHT, r=0)),
                    ("gear_doors", All(Line(outline([(-.36, 13.05, .06), (.36, 13.05, .06), (.36, 15.72, .10), (-.36, 15.72, .10)], step=.1), plan_view), Half((0, 1, 0), 2.6), r=0))]:
        c.cut(name + "_in", Grow(f, -g), **edge)
        c.cut(name, Grow(f, g), **edge)
    if not lod:
        c.cut("gear_split", All(Boxes([(0, 14.4)], (.010, 2.6), .004, plan_view), Half((0, 1, 0), 2.6), r=0), **edge)
    # colours: the tail burns like a sunrise, its edge leans forward under the belly
    slope = dict(sag=.004 if lod else .002, most=.6, least=.10 if lod else .05, least_cross=.05 if lod else .02)
    for name, dz in (("teal", 0.0), ("coral", .95), ("amber", 1.55), ("sand", 1.85)):
        way = curve([(-6.2 + dz * 1.5, 1.2), (-7.4 + dz * 1.35, 2.2), (-9.9 + dz * 1.15, 3.7), (-12.0 + dz, 5.0), (-13.2 + dz * .9, 6.2)], .35)
        c.cut(name, Line(np.concatenate([way, [(-30, 6.2), (-30, 1.2)]]), side_view), **slope)
    c.cut("radome", Half((0, 0, -1), -18.02), **slope)


COLOURS = [("mask", "gloss_black", None), ("teal", "livery", TEAL), ("coral", "livery", CORAL), ("amber", "livery", AMBER), ("sand", "livery", SAND)]


def dress_skin(m, c, error, bend, keep_open=True):
    """Shares the cut skin out over nodes and colours."""
    s, count = c.s, len(c.s.t)
    mid = s.b[s.t].mean(1)
    colour, node, gone = np.zeros(count, int), np.zeros(count, int), np.zeros(count, bool)
    for k, (name, *_) in reversed(list(enumerate(COLOURS, 1))):
        colour[c.under(name)] = k
    nodes = ["vehicle", "door_l1", "door_r1", "door_l2", "door_r2", "exit_l", "exit_r", "cargo_f", "cargo_r", "gear_door_nose_l", "gear_door_nose_r"]
    for name, pick in (("doors", lambda q: np.where(q[:, 2] > 0, 1, 3) + (q[:, 0] < 0)), ("exits", lambda q: 5 + (q[:, 0] < 0)), ("hatches", lambda q: np.where(q[:, 2] > 0, 7, 8)), ("gear_doors", lambda q: 9 + (q[:, 0] < 0))):
        inside, around = c.under(name + "_in"), c.under(name)
        node[inside] = pick(mid[inside])
        gone |= around & ~inside
    if not m.lod:
        gone |= c.under("gear_split")
    glass = {"pane": c.under("pane_1") | c.under("pane_2") | c.under("pane_3"), "windows": c.under("windows") | c.under("exit_pane") | c.under("peep")}
    hole = glass["pane"] | glass["windows"]
    for z, q in slim(s, ~gone & ~hole, node * 16 + colour, error, bend).items():
        k = z % 16
        m.add(nodes[z // 16], *((COLOURS[k - 1][1],) if k else ("paint",)), *outer(q), tint=COLOURS[k - 1][2] if k else None, keep=True)
    for name, mat, depth in (("pane", "glass_front", .012), ("windows", "glass_side", .030)):
        for z, q in slim(s, glass[name], node, error, bend).items():
            m.add(nodes[z], mat, *outer(q, -depth), keep=True)
    return nodes


def fuselage(m):
    lod = m.lod
    zs = np.concatenate([nose_steps(19.0, 5.6, 9 if lod else 20), np.arange(13.0, -5.9, -1.9 if lod else -.63), np.arange(-6.4, -18.7, -1.5 if lod else -.62), [-19.0]])
    skin = HULL.skin(zs, 22 if lod else 60)
    c = Cutter(skin)
    lines(c, lod)
    for name, (z1, z0) in DOORS.items():
        at = HULL.side(z1, 3.9)[0]
        m.node(name, at + [.006, 0, 0]), m.node(name.replace("_l", "_r"), (at + [.006, 0, 0]) * FLIP)
        m.part(name, "hinge", (0, -1, 0), open_deg=112, seconds=4.0), m.part(name.replace("_l", "_r"), "hinge", (0, 1, 0), open_deg=112, seconds=4.0)
    top = HULL.side((EXIT[0] + EXIT[1]) / 2, EXIT[3])[0] + [.01, .01, 0]
    m.pair("exit_l", top), m.part_pair("exit_l", "hinge", (0, 0, 1), open_deg=95, seconds=1.2)
    for name, (z1, z0) in HATCH.items():
        m.node(name, HULL.side((z1 + z0) / 2, 3.03, -1)[0] + [-.02, .01, 0])
        m.part(name, "hinge", (0, 0, -1), open_deg=118, seconds=8.0)
    m.pair("gear_door_nose_l", (.36, HULL.deck(14.4, .36, False)[0][1], 14.4))
    m.tag = "skin"
    dress_skin(m, c, .013 if lod else .0012, .06 if lod else .035)
    m.tag = "openings"
    base = c.s
    clear = 0 if lod else 1
    if clear:
        f, lv = c.f["windows"]
        m.add("vehicle", "wall", *wall_of(runs_of(skin, f, sag=.003, least=.04), [(0, 0), (-.006, -.035), (-.002, -.10)]))
        for k in (1, 2, 3):
            m.add("vehicle", "dark", *wall_of(runs_of(skin, c.f[f"pane_{k}"][0], sag=.002, least=.03), [(0, 0), (-.012, -.014), (-.012, -.07)]))
        for name, wall, deep in (("doors", "strut", .13), ("exits", "strut", .10), ("hatches", "strut", .10), ("gear_doors", "strut", .06)):
            runs = runs_of(skin, c.f[name][0])
            m.add("vehicle", wall, *wall_of(runs, [(0, 0), (0, -deep), (-.035, -deep)]))
            m.add("vehicle", "dark", *wall_of(runs, [(-.002, -.035), (-.010, -.040), (-.010, -.055), (-.002, -.060)]))
    door_insides(m, c, clear)
    return c


def door_insides(m, c, clear):
    """Edges, inner skins and handles of what opens."""
    s = c.s
    mid = s.b[s.t].mean(1)
    for name, deep, kinds in (("doors", .115, [("door_l1", mid[:, 2] > 0, 1), ("door_r1", mid[:, 2] > 0, -1), ("door_l2", mid[:, 2] < 0, 1), ("door_r2", mid[:, 2] < 0, -1)]), ("exits", .09, [("exit_l", mid[:, 2] < 9, 1), ("exit_r", mid[:, 2] < 9, -1)]),
                              ("hatches", .09, [("cargo_f", mid[:, 2] > 0, -1), ("cargo_r", mid[:, 2] < 0, -1)])):
        inside, f = c.under(name + "_in"), c.f[name + "_in"][0]
        glass = c.under("peep") | c.under("exit_pane")
        runs = runs_of(c.s, f, slack=.02 if m.lod else .0015)
        for node, where, side in kinds:
            pick = inside & where & (mid[:, 0] * side > 0) & ~glass
            q = slim(s, pick, np.zeros(len(s.t), int), .02 if m.lod else .004, .01)[0]
            m.add(node, "wall" if name != "hatches" else "strut", *inner(q, deep), keep=True)
            here = [r for r in runs if r[0][:, 0].mean() * side > 0 and (r[0][:, 2].mean() > 0) == (mid[where][:, 2].mean() > 0 if name != "exits" else True)]
            m.add(node, "strut", *wall_of(here, [(0, 0), (0, -deep)], into=False))
            z, y = q.b[:, 2].mean(), q.b[:, 1].mean()
            if name == "doors":
                if clear:
                    p, n = HULL.side(z, 3.42, side)  # the slide's box and the big handle
                    m.add(node, "bin", *move(box((.56, .52, .16), .05, 2), p - n * (deep + .075), aim(-n)))
                    p, n = HULL.side(z - .26, 4.02, side)
                    m.add(node, "red", *move(box((.045, .20, .030), .012, 1), p - n * (deep + .05), aim(-n) @ spin("z", 62)))
                    m.add(node, "steel", *rod(p - n * deep, p - n * (deep + .06), .022, 10))
                    for h in (.16, -.16):  # outside: the handle in its tray, and the hinge arm
                        p, n = HULL.side(z - .24, 3.86, side)
                    m.add(node, "bare_dark", *move(box((.22, .06, .006), .002, 1), p - n * .0005, aim(n)))
                    m.add(node, "bare", *move(box((.17, .026, .012), .004, 1), p + n * .003, aim(n)))
                    a = m.nodes[node][0]
                    m.add(node, "steel", *rod(a + [-side * .05, .12, -.02], np.array([a[0] - side * .16, 4.02, z + .10]), .032, 8))
                    m.add(node, "steel", *rod(a + [-side * .05, -.10, -.02], np.array([a[0] - side * .16, 3.80, z + .10]), .032, 8))
            elif clear and name == "hatches":
                for k in (-.55, 0, .55):
                    r = [HULL.side(z + k, y_, side) for y_ in np.linspace(2.06, 2.94, 6)]
                    line = np.array([a - b * (deep + .02) for a, b in r])
                    m.add(node, "primer", *sweep_line(line, rounded(.05, .04, .008), up=(0, 0, 1)))
                p, n = HULL.side(z, 2.12, side)
                m.add(node, "bare", *move(box((.24, .05, .010), .003, 1), p + n * .001, aim(n)))
    # nose gear doors hang open while the gear is down
    inside = c.under("gear_doors_in") & (~c.under("gear_split") if not m.lod else True)
    for node, side in (("gear_door_nose_l", 1), ("gear_door_nose_r", -1)):
        q = slim(s, inside & (mid[:, 0] * side > 0), np.zeros(len(s.t), int), .02 if m.lod else .003, .01)[0]
        m.add(node, "strut", *inner(q, .035), keep=True)
    turn_open(m)


def turn_open(m, deg=88):
    """The model rests with the gear down, so its doors rest open: every piece of theirs is turned about its hinge."""
    for q in m.pieces:
        if q["node"].startswith("gear_door_nose") and not q.get("turned"):
            s = 1 if q["node"].endswith("_l") else -1
            at, r = m.nodes[q["node"]][0], spin("z", s * deg)
            q["p"], q["n"], q["turned"] = (q["p"] - at) @ r.T + at, q["n"] @ r.T, True
    m.part_pair("gear_door_nose_l", "hinge", (0, 0, -1), open_deg=deg, seconds=2.0)


def small_things(m):
    """Aerials, probes, lamps, the names, wipers."""
    m.tag = "marks"
    cells = (6, 3) if m.lod else (16, 6)
    for s in (1, -1):
        sticker(m, HULL, "aerea", (6.9, 4.90), 3.9, s, TEAL, lift=.010 if m.lod else .004, cells=cells)
        sticker(m, HULL, "wing", (9.75 if s > 0 else 9.55, 4.92), 1.10, s, CORAL, lift=.010 if m.lod else .004, cells=(3, 3))
        if not m.lod:
            sticker(m, HULL, "aerea_long", (-9.3, 3.42), 1.7, s, (1, 1, 1), cells=(8, 2))
    m.tag = "small"
    if not m.lod:
        for z, h, l in ((7.6, .30, .34), (-3.6, .30, .34)):
            p, n = HULL.deck(z)
            m.add("vehicle", "strut", *_blade(p - [0, .02, 0], h, l))
            p, n = HULL.deck(z - 2.0, 0, False)
            m.add("vehicle", "strut", *_blade(p + [0, .02, 0], -h, l))
        p, _ = HULL.deck(4.6)  # satellite dome
        a = np.linspace(0, np.pi / 2, 7)
        m.add("vehicle", "paint", *move(lathe([(1.0 * np.sin(x), .34 * np.cos(x)) for x in a], 36, 60), p - [0, .07, 0], np.diag([.45, 1, 1.5]) @ spin("x", -90) @ TO_Z))
        for s in (1, -1):
            for z, y in ((17.35, 3.05), (17.2, 2.86)):  # pitots
                p, n = HULL.side(z, y, s)
                m.add("vehicle", "bare", *rod(p - n * .01, p + n * .12, .012, 8)), m.add("vehicle", "bare", *rod(p + n * .12 + [0, 0, -.04], p + n * .13 + [0, 0, .20], .014, 10, .006))
            p, n = HULL.side(16.2, 3.3, s)
            m.add("vehicle", "bare_dark", *move(lathe([(0, .004), (.10, .004), (.105, 0)], 20, 40), p, aim(n) @ TO_Z))
            for z in np.arange(-13.3, -14.6, -.24):  # outflow and service panels
                p, n = HULL.side(z, 3.75, s)
                m.add("vehicle", "bare_dark", *move(box((.10, .012, .004), .001, 1), p, aim(n)))
    for s, node in ((1, "wiper_l"), (-1, "wiper_r")):
        f, r = Round(15.15, 1.0), []
        for a, y in ((.46, 4.42), (.40, 4.60), (.33, 4.80)):
            r.append(on_nose(a * s, y))
        m.node(node, r[0][0])
        way = np.array([p + n * .022 for p, n in r])
        m.add(node, "dark", *pipe(way, .011, m.n(6, 3), .08))
        m.part(node, "hinge", -s * r[0][1], open_deg=62, seconds=.7)
        q = [on_nose(a * s, y) for a, y in ((.42, 4.53), (.33, 4.80), (.26, 5.03))]
        m.add(node, "rubber", *sweep_line(np.array([p + n * .012 for p, n in q]), rounded(.026, .016, .004), up=(0, 0, 1)))
    # lamps: beacons on the back and the belly, strobe and white lamp at the tail
    p, n = HULL.deck(1.6)
    dome(m, "vehicle", "lamp_beacon", p, n, .075, .10, BEACON)
    p, n = BELT.deck(-.6, 0, False)
    dome(m, "vehicle", "lamp_beacon", p, n, .075, .10, BEACON)
    m.add("vehicle", "bare_dark", *move(lathe([(.10, -.35), (.155, -.10), (.205, .002), (.246, .010), (.252, -.02)], m.n(24, 8), 50), (0, 4.895, -19.0 + .02), spin("y", 180) @ TO_Z))
    m.add("vehicle", "dark", *move(lathe([(0, 0), (.155, 0)], m.n(16, 6), 50), (0, 4.895, -18.82), spin("y", 180) @ TO_Z))
    dome(m, "vehicle", "lamp_tail", HULL.deck(-18.55, 0)[0], (0, .4, -1), .035, .06, STROBE)
    # titles of the emergency exits, frames drawn round the doors
    if not m.lod:
        for a, b, y0, y1 in [(z1, z0, SILL, HEAD) for z1, z0 in DOORS.values()] + [EXIT]:
            q = outline([(b - .09, y0 - .07, .20), (a + .09, y0 - .07, .20), (a + .09, y1 + .09, .22), (b - .09, y1 + .09, .22)], step=.2)
            q = curve(np.concatenate([q, q[:1]]), .10)
            for s in (1, -1):
                p, n = HULL.side(q[:, 0], q[:, 1], s)
                m.add("vehicle", "livery", *ribbon(p, n, .035, .003), tint=TEAL if a > 0 else (.75, .75, .74), keep=True)


def _blade(p, high, long):
    s = np.sign(high)
    rows = []
    for f, k in ((0, 1.0), (.8, .62), (1, .38)):
        c = long * k
        z = -long * .55 * f
        rows.append([p + [x, high * f, z + dz] for x, dz in ((0, c / 2), (.014, c * .1), (0, -c / 2), (-.014, c * .1))])
    return ruled(rows, 30)


def on_nose(a, y):
    """The skin at an angle about the cockpit's axis and a height."""
    lo, hi = .02, 5.0
    s, c = np.sin(a), np.cos(a)
    for _ in range(50):
        r = (lo + hi) / 2
        lo, hi = (r, hi) if HULL.value(np.array(r * s), np.array(y), np.array(15.15 + r * c)) < 0 else (lo, r)
    p = np.array([lo * s, y, 15.15 + lo * c])
    return p, HULL.normal(p)


# ------------------------------------------------------------------------------------------------ wings
def wings(m):
    m.tag, lod = "wings", m.lod
    n = 7 if lod else 13
    spans = lambda a, b, k: np.linspace(AT(a), AT(b), k)
    both = lambda node, mat, q, **k: m.both(node, mat, *q, other=twin(node) if node != "vehicle" else "vehicle", **k)
    last = 1.0
    for name, (a, b, h) in FLAPS.items():
        if a > last:
            both("vehicle", "grey", ruled([WING.whole(s, n) for s in spans(last, a, 2 if lod or a < 3 else 3)], 35))
        k = 2 if lod else max(3, int((b - a) * 1.2))
        inner_ = [s for s in spans(a, b, k)]
        if a < 6.3 < b and lod:
            inner_ = sorted(set(inner_ + [AT(6.3)]))
        both("vehicle", "grey", ruled([WING.front_part(s, h, n) for s in inner_], 35))
        last = b
        g = .012
        p0, p1, ax = WING.hinge(AT(a), AT(b), h, .16 if "flap" in name else 0)
        node = name
        other = name.replace("_l", "_r")
        m.node(node, (p0 + p1) / 2), m.node(other, (p0 + p1) / 2 * FLIP)
        both_ = lambda mat, q: m.both(node, mat, *q, other=other)
        both_("grey", ruled([WING.rear_part(s, h) for s in np.linspace(AT(a) + g, AT(b) - g, k)], 35))
        deg = 34 if "flap" in name else 22
        for nd, x in ((node, ax), (other, ax * [1, -1, -1])):
            m.part(nd, "hinge", x, open_deg=deg, seconds=6.0 if "flap" in name else .6)
    both("vehicle", "grey", ruled([WING.whole(s, n) for s in spans(last, BEND, 2)], 35))
    tip = WING.r[WING.r[:, 1] >= BEND - 1e-6, 0]
    up = tip[::3] if lod else tip
    up = np.unique(np.concatenate([up, tip[-1:]]))
    cut = 5 if not lod else 1
    both("vehicle", "grey", ruled([WING.whole(s, n) for s in up[:cut + 1]], 40))
    both("vehicle", "livery", ruled([WING.whole(s, n) for s in up[cut:]], 40), tint=TEAL)
    # navigation lamps in the bend of the tip, strobes behind
    s0 = AT(17.25)
    for s, tint in ((1, NAV_RED), (-1, NAV_GREEN)):
        p = [WING.place(s0 + d, [c_], 1 if e else -1)[0] * [s, 1, 1] for d in (0, .28) for c_, e in ((0, 1), (.07, 1), (.07, 0))]
        way = [np.array(p[:3]) + [0, .004, .012], np.array(p[3:]) + [0, .004, .012]]
        q = ruled(way, 50)
        m.add("vehicle", "lamp_tail", *q, mark=1.0, tint=tint)
        e = WING.place(s0 + .1, [.99], 0)[0] * [s, 1, 1]
        m.add("vehicle", "lamp_beacon", *box((.05, .03, .08), .01, 1, e + [0, 0, -.02]), mark=1.0, tint=STROBE)
    # landing lamps where the wing leaves the body
    for s, nd in ((1, "light_low_l"), (-1, "light_low_r")):
        p = WING.place(AT(2.28), [0.0], 0)[0] * [s, 1, 1]
        lens(m, "vehicle", "lamp_low", p + [0, .01, .05], (s * .05, -.05, 1), .11, .06), lens(m, "vehicle", "lamp_high", p + [s * .30, .035, -.10], (s * .05, -.05, 1), .11, .06)
        m.node(nd, p + [0, 0, .1])
    # fairings of the flap tracks
    for x, long, r in ((4.15, 2.6, .20), (7.6, 2.5, .17), (9.8, 2.2, .15), (12.0, 1.9, .125)):
        a = WING.place(AT(x), [.56], -1)[0]
        chord = WING.row(AT(x))[3]
        k = m.n(9, 5)
        rows = []
        for f in np.linspace(0, 1, m.n(9, 5)):
            rr = r * np.sin(np.pi * min(f * .92 + .04, 1)) ** .6
            g_ = np.linspace(0, 2 * np.pi, k, endpoint=False)
            c_ = a + [0, .06 - .16 * np.sin(f * np.pi * .75) - .10 * f, .25 - long * f]
            rows.append(np.column_stack([c_[0] + rr * .75 * np.cos(g_), c_[1] + rr * 1.15 * np.sin(g_), np.full(k, c_[2])]))
        both("vehicle", "grey", ruled(rows, 50))
    if not lod:  # drawn joints: slats, spoilers, panels under the tanks
        for ways, side in (([(2.6, .125), (5.1, .15)], 1), ([(2.6, .125), (2.6, .0)], 1), ([(5.1, .15), (5.1, 0)], 1), ([(6.5, .15), (16.6, .17)], 1), ([(6.5, .15), (6.5, 0)], 1), ([(9.8, .155), (9.8, 0)], 1), ([(13.2, .16), (13.2, 0)], 1), ([(16.6, .17), (16.6, 0)], 1), ([(6.5, .05), (16.6, .06)], -1),
                           ([(2.6, .60), (5.2, .60), (5.2, .745)], 1), ([(2.6, .60), (2.6, .745)], 1), ([(6.6, .58), (12.2, .58), (12.2, .725)], 1), ([(6.6, .58), (6.6, .725)], 1), ([(8.0, .58), (8.0, .725)], 1), ([(9.4, .58), (9.4, .725)], 1), ([(10.8, .58), (10.8, .725)], 1), ([(3.0, .22), (16.4, .24)], -1), ([(3.0, .56), (16.4, .56)], -1)):
            both("vehicle", "line", wing_line(WING, [(AT(a), b) for a, b in ways], side, .018), keep=True)
        for x in (14.2, 15.2, 16.2):  # static wicks
            p = WING.place(AT(x), [1.0], 0)[0]
            both("vehicle", "dark", rod(p + [0, 0, .02], p + [0, -.02, -.16], .005, 4))


def tail(m):
    m.tag, lod = "tail", m.lod
    n = 6 if lod else 12
    a, b, h = ELEVATOR
    both = lambda node, mat, q, **k: m.both(node, mat, *q, other=twin(node) if node != "vehicle" else "vehicle", **k)
    both("vehicle", "white", ruled([TAIL.whole(s, n) for s in (.2, a)], 35))
    both("vehicle", "white", ruled([TAIL.front_part(s, h, n) for s in np.linspace(a, b, 2 if lod else 6)], 35))
    both("vehicle", "white", ruled([TAIL.whole(s, n) for s in (b, 6.05, 6.2)], 35))
    p0, p1, ax = TAIL.hinge(a, b, h)
    m.pair("elevator_l", (p0 + p1) / 2)
    both("elevator_l", "white", ruled([TAIL.rear_part(s, h) for s in np.linspace(a + .012, b - .012, 2 if lod else 6)], 35))
    m.part_pair("elevator_l", "hinge", ax, open_deg=24, seconds=.6)
    # fin and rudder wear the sunrise
    a, b, h = RUDDER
    front = [FIN.whole(s, n) for s in (0, .85, a)], [FIN.front_part(s, h, n) for s in ([a, 1.6, b] if lod else np.concatenate([[a, 1.6], np.linspace(2.6, b, 6)]))], [FIN.whole(s, n) for s in (b, 6.85, 7.1)]
    p0, p1, ax = FIN.hinge(a, b, h)
    m.node("rudder", (p0 + p1) / 2)
    m.part("rudder", "hinge", ax, open_deg=25, seconds=.6)
    sunrise(m, "vehicle", [ruled(q, 35) for q in front]), sunrise(m, "rudder", [ruled([FIN.rear_part(s, h) for s in np.linspace(a + .012, b - .012, 2 if lod else 7)], 35)])


def rings():
    sun = np.array([-16.55, 8.05])
    disc_ = lambda r: Line(sun + r * np.column_stack([np.cos(np.linspace(0, 2 * np.pi, 72, endpoint=False)), np.sin(np.linspace(0, 2 * np.pi, 72, endpoint=False))]), side_view)
    return [("sun", disc_(1.02), AMBER), ("gap_1", disc_(1.22), TEAL), ("ring_1", disc_(1.52), CORAL), ("gap_2", disc_(1.84), TEAL), ("ring_2", disc_(2.04), CORAL), ("gap_3", disc_(2.46), TEAL), ("ring_3", disc_(2.58), SAND)]


def sunrise(m, node, parts):
    p, n, t = join(parts)
    c = Cutter(Skin(p, n, t))
    todo = rings()[::2] if m.lod else rings()
    for name, f, _ in todo:
        c.cut(name, f, sag=.02 if m.lod else .004, most=.8, least=.15 if m.lod else .04, least_cross=.10 if m.lod else .03)
    zone = np.zeros(len(c.s.t), int)
    for k, (name, _, _) in reversed(list(enumerate(todo, 1))):
        zone[c.under(name)] = k
    if m.lod:
        zone[zone > 1] = 0
    for z, q in slim(c.s, np.ones(len(zone), bool), zone, .012 if m.lod else .0012, .03).items():
        m.add(node, "livery", *outer(q), tint=todo[z - 1][2] if z else TEAL, keep=True)


# ------------------------------------------------------------------------------------------------ engines
def engines(m):
    m.tag, lod = "engines", m.lod
    sides = 16 if lod else 56
    both = lambda node, mat, q, **k: m.both(node, mat, *q, other=twin(node) if node != "vehicle" else "vehicle", **k)
    put = lambda prof, k=None, sharp=35: move(lathe(prof, k or sides, sharp), ENGINE, TO_Z)
    lip = [(.905, 7.70), (.915, 7.86), (.945, 7.96), (.985, 8.00), (1.030, 7.975), (1.075, 7.90), (1.105, 7.80)]
    cowl = [(1.105, 7.80), (1.165, 7.55), (1.215, 7.20), (1.245, 6.75), (1.250, 6.20), (1.235, 5.65), (1.195, 5.10), (1.130, 4.55), (1.055, 4.10), (.985, 3.75)]
    if lod:
        lip, cowl = lip[::2], cowl[::3]
    both("vehicle", "bare", _engine_out(put(lip, sharp=60)))
    both("vehicle", "livery", _engine_out(put(cowl[:3 if not lod else 2], sharp=60)), tint=TEAL), both("vehicle", "livery", _engine_out(put(cowl[2 if not lod else 1:], sharp=60)), tint=TEAL)
    inside = [(.905, 7.70), (.905, 7.2), (.900, 6.75), (.880, 6.55), (.86, 6.0)]
    both("vehicle", "duct", _engine_in(put(inside[::2] if lod else inside, sharp=60)))
    both("vehicle", "bare_dark", _engine_in(put([(.985, 3.75), (.970, 3.76), (.955, 4.3), (.93, 5.2)], sharp=60)))
    core = [(.55, 5.2), (.70, 4.55), (.68, 4.0), (.60, 3.45), (.50, 3.02)]
    both("vehicle", "bare", _engine_out(put(core[1::2] if lod else core, sharp=60)))
    both("vehicle", "burnt", _engine_in(put([(.50, 3.02), (.485, 3.03), (.47, 3.6)], sharp=60)))
    both("vehicle", "burnt", _engine_out(put([(.36, 3.7), (.33, 3.05), (.21, 2.60), (.06, 2.28), (0, 2.25)][::2 if lod else 1], sharp=60)))
    m.pair("fan_l", ENGINE + [0, 0, 6.62])
    if lod:
        both("fan_l", "blade", move(lathe([(0, 7.05), (.13, 6.92), (.27, 6.66), (.88, 6.60)], 14, 40), ENGINE, TO_Z))
    else:
        blades = move(fan(20, .25, .885, (.17, .34), (28, 60), .014, .06, 7), ENGINE + [0, 0, 6.62])
        both("fan_l", "blade", blades)
        spin_ = [(0, 7.12), (.05, 7.09), (.14, 6.95), (.235, 6.72), (.275, 6.52)]
        both("fan_l", "bare_dark", put(spin_, 28, 60))
        # the white comma that shows that it turns
        a = np.linspace(0, 1, 16)
        r = np.interp(a, [0, 1], [.03, .215])
        q = np.column_stack([r * np.cos(a * 4.4), r * np.sin(a * 4.4), np.interp(r, [0, .05, .14, .235], [7.12, 7.09, 6.95, 6.72])]) + ENGINE
        nn = unit(np.column_stack([np.cos(a * 4.4), np.sin(a * 4.4), np.full(16, .9)]))
        both("fan_l", "white", ribbon(q, nn, .045, .006))
        # stator vanes behind the fan
        both("vehicle", "duct", move(fan(26, .50, .875, (.24, .24), (12, 12), .010, 0, 2), ENGINE + [0, 0, 6.08]))
    both("vehicle", "dark", put([(0, 5.95), (.90, 5.95)], None, 30))
    m.part("fan_l", "spin", (0, 0, 1), ratio=1.0), m.part("fan_r", "spin", (0, 0, 1), ratio=1.0)
    # pylon: from the cowl's back up into the wing
    rows = []
    for z, y0, y1, w in ((7.05, 2.90, 2.955, .05), (6.4, 2.90, 3.06, .13), (5.2, 2.80, 3.13, .19), (4.15, 2.55, 3.10, .21), (3.1, 2.25, 2.95, .20), (2.1, 2.30, 2.80, .14), (1.35, 2.55, 2.78, .03)):
        rows.append([(ENGINE[0] + x * w, y, z) for x, y in ((-1, y0), (1, y0), (1, y1 - .04), (.5, y1), (-.5, y1), (-1, y1 - .04))])
    both("vehicle", "white", ruled(rows, 35))
    if not lod:
        for z in (7.22, 5.62):
            r = float(np.interp(z, [q[1] for q in cowl[::-1]], [q[0] for q in cowl[::-1]]))
            both("vehicle", "line", put([(r + .0025, z + .009), (r + .0025, z - .009)]))
        a = np.linspace(7.22, 5.62, 8)
        for deg in (-90, 35, 145):
            r = np.interp(a, [q[1] for q in cowl[::-1]], [q[0] for q in cowl[::-1]])
            u = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg)), 0])
            both("vehicle", "line", ribbon(ENGINE + r[:, None] * u + np.outer(a, [0, 0, 1]), np.tile(u, (8, 1)), .016, .0025))


def _engine_out(q):
    p, n, t = q
    return q if ((p - ENGINE)[:, :2] * n[:, :2]).sum() > 0 else (p, -n, t[:, ::-1])


def _engine_in(q):
    p, n, t = q
    return q if ((p - ENGINE)[:, :2] * n[:, :2]).sum() < 0 else (p, -n, t[:, ::-1])


# ------------------------------------------------------------------------------------------------ gear
def link(m, node, a, b, r, mat="steel", k=10):
    m.add(node, mat, *rod(a, b, r, m.n(k, 4)))


def gear(m):
    m.tag, lod = "gear", m.lod
    x, y, z = NOSE_GEAR
    top, r = np.array([x, y, z]), .38
    m.node("gear_nose", top), m.node("wheel_nose", (0, r, z), "gear_nose")
    m.part("gear_nose", "hinge", (-1, 0, 0), open_deg=94, seconds=7.0), m.part("wheel_nose", "wheel", (1, 0, 0), steers=True)
    g = "gear_nose"
    link(m, g, (0, y, z), (0, 1.02, z), .085, "strut", 16), link(m, g, (0, 1.04, z), (0, .36, z), .052, "chrome", 14), link(m, g, (-.24, y, z), (.24, y, z), .06, "strut", 12)
    link(m, "wheel_nose", (-.26, r, z), (.26, r, z), .042, "steel", 10)
    for s in (1, -1):
        put_wheel(m, "wheel_nose", np.array([s * .225, r, z]), r, .20, .20, s)
    if not lod:
        link(m, g, (0, .50, z - .05), (0, .74, z - .20), .025), link(m, g, (0, 1.02, z - .06), (0, .74, z - .20), .025)
        link(m, g, (-.10, 1.78, z + .02), (-.13, 2.05, z + .62), .034, "strut"), link(m, g, (.10, 1.78, z + .02), (.13, 2.05, z + .62), .034, "strut")
        m.add(g, "strut", *lathe_up((0, 1.0, z), [(.11, .06), (.115, .04), (.115, -.04), (.11, -.06)], 20))
        for s in (1, -1):
            m.add(g, "dark", *pipe([(s * .075, 1.9, z - .06), (s * .09, 1.3, z - .08), (s * .06, .95, z - .10), (s * .04, .5, z - .06)], .010, 6, .10))
    for s in (1, -1):
        link(m, g, (s * .06, 1.36, z + .05), (s * .15, 1.36, z + .10), .02)
        lens(m, g, "lamp_drl", (s * .17, 1.36, z + .16), (0, -.04, 1), .075, .05)
    well(m, "vehicle", (-.37, .37), (13.05, 15.72), lambda x, zz: HULL.deck(zz, .36, False)[0][1] + .01, 2.62)
    # main legs
    x, y, z = MAIN_GEAR
    r = .565
    m.pair("gear_l", (x, y, z)), m.node("wheel_l", (x, r, z), "gear_l"), m.node("wheel_r", (-x, r, z), "gear_r")
    m.part_pair("gear_l", "hinge", (0, 0, -1), open_deg=89, seconds=8.0), m.part("wheel_l", "wheel", (1, 0, 0), steers=False), m.part("wheel_r", "wheel", (1, 0, 0), steers=False)
    for s, g, w in ((1, "gear_l", "wheel_l"), (-1, "gear_r", "wheel_r")):
        c = s * x
        link(m, g, (c, y + .12, z), (c, 1.18, z), .135, "strut", 18), link(m, g, (c, 1.20, z), (c, r - .06, z), .082, "chrome", 16), link(m, g, (c, y, z - .42), (c, y, z + .42), .085, "strut", 14)
        link(m, w, (c - .46, r, z), (c + .46, r, z), .065, "steel", 12)
        for e in (1, -1):
            put_wheel(m, w, np.array([c + e * .335, r, z]), r, .40, .27, e)
        link(m, g, (c - s * .06, 1.55, z), (c - s * 1.05, 2.42, z + .05), .050, "strut"), link(m, g, (c, 1.45, z + .05), (c, y + .02, z + .40), .036, "strut")
        if not lod:
            link(m, g, (c, .62, z - .08), (c, .92, z - .32), .034), link(m, g, (c, 1.22, z - .10), (c, .92, z - .32), .034)
            m.add(g, "strut", *lathe_up((c, 1.20, z), [(.155, .07), (.165, .05), (.165, -.05), (.155, -.07)], 22))
            for dz in (.10, -.10):
                m.add(g, "dark", *pipe([(c + s * .10, 2.3, z + dz), (c + s * .15, 1.6, z + dz * 1.4), (c + s * .11, 1.1, z + dz * 1.6), (c + s * .06, .72, z + dz)], .013, 6, .12))
            for e in (1, -1):  # brakes
                m.add(g, "burnt", *move(lathe([(.10, .06), (.235, .055), (.245, .04), (.245, -.04), (.235, -.055), (.10, -.06)], 24, 40), (c + e * .16, r, z)))
        # the door that rides on the leg and closes the wing over it
        rows = []
        for yy, w2 in ((2.42, .40), (2.0, .44), (1.5, .44), (1.10, .34)):
            xx = c + s * (.215 + .03 * (yy - 1.1))
            rows.append([(xx, yy, z + w2), (xx + s * .012, yy, z), (xx, yy, z - w2), (xx - s * .03, yy, z - w2), (xx - s * .022, yy, z), (xx - s * .03, yy, z + w2)])
        m.add(g, "grey", *ruled(rows, 40))
    # belly: the fairing, its two big doors over the wheel wells
    m.tag = "belly"
    zs = np.concatenate([np.linspace(8.6, -4.8, 12 if lod else 30)])
    ang = np.linspace(np.pi * .80, np.pi * 2.20, 13 if lod else 37)
    c = Cutter(_open_skin(BELT, zs, ang))
    e = dict(sag=.004 if lod else .0015, most=.6, least=.08 if lod else .03, least_cross=.05 if lod else .02)
    f = All(Any(Line(outline([(.10, .42, .10), (1.72, .42, .22), (1.72, 1.98, .22), (.10, 1.98, .10)], step=.1), plan_view), Line(outline([(-.10, .42, .10), (-1.72, .42, .22), (-1.72, 1.98, .22), (-.10, 1.98, .10)], step=.1), plan_view)), Half((0, 1, 0), 2.3), r=0)
    c.cut("in", Grow(f, -.008), **e), c.cut("out", Grow(f, .008), **e)
    s, mid = c.s, c.s.b[c.s.t].mean(1)
    zone = np.where(c.under("in"), np.where(mid[:, 0] > 0, 1, 2), 0)
    door = BELT.deck(1.2, .10, False)[0]
    m.pair("gear_door_l", door), m.part_pair("gear_door_l", "hinge", (0, 0, -1), open_deg=84, seconds=2.5)
    for zz, q in slim(s, (zone > 0) | ~c.under("out"), zone, .010 if lod else .0012, .02).items():
        m.add(("vehicle", "gear_door_l", "gear_door_r")[zz], "livery", *outer(q), tint=BELLY, keep=True)
        if zz:
            m.add(("vehicle", "gear_door_l", "gear_door_r")[zz], "strut", *inner(q, .05), keep=True)
    runs, runs_in = runs_of(c.s, c.f["out"][0]), runs_of(c.s, c.f["in"][0])
    if not lod:
        m.add("vehicle", "strut", *wall_of(runs, [(0, 0), (0, -.09)]))
        for s_, nd in ((1, "gear_door_l"), (-1, "gear_door_r")):
            m.add(nd, "strut", *wall_of([q for q in runs_in if q[0][:, 0].mean() * s_ > 0], [(0, 0), (0, -.05)], into=False))
    for s_ in (1, -1):
        a, b = sorted((s_ * .10, s_ * 1.70))
        well(m, "vehicle", (a, b), (.42, 1.98), lambda x, zz: float(BELT.deck(zz, x, False)[0][1]) + .03, 2.90)


def _open_skin(hull, zs, a):
    """A hull's lower part only."""
    k = len(a)
    p = np.concatenate([hull.point(np.full(k, z), a) for z in zs])
    n = hull.normal(p)
    i = np.arange(len(p)).reshape(-1, k)
    q = np.stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], 1)
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return Skin(p, n, np.where(((f * n[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t))


def lathe_up(at, prof, sides):
    return move(lathe(prof, sides, 40), at, spin("z", 90))


def well(m, node, xs, zs, low, high, mat="primer"):
    """A box of thin walls that looks inward: the bay behind a gear door, with frames and pipes."""
    x0, x1, z0, z1 = *xs, *zs
    c = np.array([(x0 + x1) / 2, high, (z0 + z1) / 2])
    quads = [[(x0, low(x0, z0), z0), (x0, low(x0, z1), z1), (x0, high, z1), (x0, high, z0)], [(x1, low(x1, z0), z0), (x1, low(x1, z1), z1), (x1, high, z1), (x1, high, z0)], [(x0, low(x0, z0), z0), (x1, low(x1, z0), z0), (x1, high, z0), (x0, high, z0)], [(x0, low(x0, z1), z1), (x1, low(x1, z1), z1), (x1, high, z1), (x0, high, z1)], [(x0, high, z0), (x1, high, z0), (x1, high, z1), (x0, high, z1)]]
    parts = []
    for q in quads:
        q = np.array(q, float)
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        t = np.array([[0, 1, 2], [0, 2, 3]])
        if n @ (c - [0, .4, 0] - q.mean(0)) < 0:
            n, t = -n, t[:, ::-1]
        parts.append((q, np.tile(n, (4, 1)), t))
    m.add(node, mat, *join(parts))
    if not m.lod:
        for z in np.arange(z0 + .25, z1, .42):
            for x, s in ((x0, 1), (x1, -1)):
                y = low(x, z) + .06
                m.add(node, mat, *brick((.04, high - y, .05), .004, (x + s * .02, (high + y) / 2, z)))
            m.add(node, mat, *brick((x1 - x0, .05, .05), .004, ((x0 + x1) / 2, high - .025, z)))
        for k, x in enumerate(np.linspace(x0 + .12, x1 - .12, 3)):
            m.add(node, ("steel", "dark", "orange")[k], *rod((x, high - .07, z0 + .02), (x, high - .07, z1 - .02), .014, 6))


# ------------------------------------------------------------------------------------------------ cabin
def ring_at(z, depth, y0, y1, n=9, side=1):
    """Places on the cabin's wall at one station."""
    p, k = HULL.side(np.full(n, float(z)), np.linspace(y0, y1, n), side)
    return p - k * depth


def bulkhead(m, z, x0, x1, y0=FLOOR, y1=None, mat="wall", thick=.05, depth=.11):
    """A wall across the cabin from x0 to x1 (None: up to the skin)."""
    y1 = y1 or 5.52
    ys = np.linspace(y0, y1, 4 if m.lod else 10)
    wall = lambda s: HULL.side(np.full(len(ys), float(z)), ys, s)[0][:, 0] - s * depth
    a = np.maximum(wall(-1), x0 if x0 is not None else -9)
    b = np.minimum(wall(1), x1 if x1 is not None else 9)
    ok = b > a
    q = np.concatenate([np.column_stack([b[ok], ys[ok]]), np.column_stack([a[ok], ys[ok]])[::-1]])
    m.add("vehicle", mat, *move(slab(q, thick), (0, 0, z - thick / 2)))


def cabin(m, c):
    m.tag, lod = "cabin", m.lod
    # floor
    zs = np.array([14.55, 13.0, 6, 0, -6, -8.5, -10.5, -13.4]) if lod else np.concatenate([[14.55, 13.6], np.arange(12.6, -13.5, -1.6), [-13.45]])
    w = HULL.side(zs, np.full(len(zs), FLOOR))[0][:, 0] - .06
    rows = [[(-b, FLOOR, z), (-.27, FLOOR, z), (.27, FLOOR, z), (b, FLOOR, z)] for z, b in zip(zs, w)]
    p, n, t = ruled(rows, closed=False, caps=False)
    if n[:, 1].mean() < 0:
        n, t = -n, t[:, ::-1]
    m.add("vehicle", "floor", p, n, t)
    m.add("vehicle", "primer", p - [0, .06, 0], -n, t[:, ::-1])
    # the lining with its window openings
    s, mid = c.s, c.s.b[c.s.t].mean(1)
    if not lod:
        here = (mid[:, 2] < 14.5) & (mid[:, 2] > -13.4) & (mid[:, 1] > FLOOR - .05) & (mid[:, 1] < 4.72) & ~c.under("windows") & ~c.under("doors") & ~c.under("exits")
        q = slim(s, here, np.zeros(len(here), int), .004, .008)[0]
        m.add("vehicle", "wall", *inner(q, .10), keep=True)
    else:
        for side in (1, -1):
            rows = [ring_at(z, .10, FLOOR, WINDOW - .24, 3, side) for z in (14.5, 12.98)], [ring_at(z, .10, FLOOR, WINDOW - .24, 3, side) for z in (12.1, 6, 0, -6, -8.5, -10.9)]
            for r in rows:
                m.add("vehicle", "wall", *toward(ruled(r, closed=False, caps=False), (0, 3.6, 0)))
            r = [ring_at(z, .10, WINDOW + .20, 4.72, 3, side) for z in (12.1, 6, 0, -6, -8.5, -10.9)]
            m.add("vehicle", "wall", *toward(ruled(r, closed=False, caps=False), (0, 3.9, 0)))
    # bins, ceiling, light strips
    k = m.n(9, 4)
    face = curve([(.98, 4.63), (.905, 4.69), (.90, 4.80), (.96, 4.95), (1.10, 5.06)], .5 if lod else .05)
    for z1, z0 in ((11.95, -10.75),):
        steps = np.arange(z1, z0 - .01, -(z1 - z0) / (4 if lod else 14))
        for side in (1, -1):
            sec = [np.concatenate([[(1.745 * side, 4.60, z)], np.column_stack([face[:, 0] * side, face[:, 1], np.full(len(face), z)]), [(1.30 * side, 5.10, z)]]) for z in (z1, z0)]
            m.add("vehicle", "bin", *toward(ruled(sec, 45, closed=False, caps=False), (0, 4.0, 0)))
            if not lod:
                for z in steps:  # joints and catches of the lids
                    q = np.column_stack([face[:, 0] * side, face[:, 1], np.full(len(face), z)])
                    d = np.gradient(q, axis=0)
                    nn = unit(np.column_stack([-d[:, 1] * side, d[:, 0] * side, np.zeros(len(face))]))
                    m.add("vehicle", "line", *ribbon(q, nn, .010, .003), keep=True)
                    m.add("vehicle", "knob", *box((.02, .03, .12), .006, 1, (side * .902, 4.715, z - .80)))
                for z in ROWS:  # reading lamps and vents over each row
                    m.add("vehicle", "knob", *box((.42, .018, .16), .006, 1, (side * 1.30, 4.600, z + .28)))
                    m.add("vehicle", "glow", *join([move(lathe([(0, .004), (.020, .002), (.022, 0)], 8, 40), (side * x, 4.588, z + .28), spin("z", -90)) for x in (1.16, 1.30, 1.44)]))
            p, n, t = brick((.10, .02, z1 - z0), .006, (side * 1.17, 5.098, (z1 + z0) / 2))
            m.add("vehicle", "glow", p, n, t)
            p, n, t = brick((.02, .055, z1 - z0), .005, (side * 1.735, 4.555, (z1 + z0) / 2))
            m.add("vehicle", "glow", p, n, t)
    ceil = [[(x * k_, y, z) for x, y in ((-1.30, 5.10), (-.95, 5.20), (-.45, 5.255), (.45, 5.255), (.95, 5.20), (1.30, 5.10))] for z, k_ in ((14.5, 1.0), (-11.8, 1.0), (-13.4, .8))]
    m.add("vehicle", "wall", *toward(ruled(ceil, 50, closed=False, caps=False), (0, 4, 0)))
    for z in (13.6, 12.5, -11.3, -12.6) if not lod else (12.5, -11.3):
        m.add("vehicle", "glow", *box((.9, .015, .22), .006, 1, (0, 5.245, z)))
    # partitions, lavatory, galleys
    bulkhead(m, 12.02, .42, None, mat="bin"), bulkhead(m, 12.02, None, -.42, mat="bin")
    bulkhead(m, 13.20, .45, None), bulkhead(m, 13.20, None, -.45), bulkhead(m, -10.84, .42, None, mat="bin"), bulkhead(m, -10.84, None, -.42, mat="bin")
    bulkhead(m, 14.52, .32, None, mat="cockpit"), bulkhead(m, 14.52, None, -.32, mat="cockpit"), bulkhead(m, 14.52, -.33, .33, 5.0, mat="cockpit"), bulkhead(m, -13.42, None, None, mat="wall_low")
    m.add("vehicle", "wall", *box((.035, 1.92, .66), .01, 1, (.34, FLOOR + .97, 14.16)))  # the cockpit's door stands open
    m.add("vehicle", "steel", *box((.02, .16, .03), .005, 1, (.31, FLOOR + 1.02, 13.90)))
    for s in (1, -1):
        m.add("vehicle", "wall", *box((.05, 2.02, 1.20), .008, 1, (s * .47, FLOOR + 1.03, 13.82)))
        m.add("vehicle", "steel", *box((.02, .14, .03), .005, 1, (s * .435, FLOOR + 1.0, 13.45)))
    # galley at the back: a wall of steel boxes
    def galley(z, x0, x1, face_):
        for x in np.arange(x0, x1 - .2, .32):
            for y, h in ((FLOOR + .02, .95), (FLOOR + 1.22, .30), (FLOOR + 1.54, .30)):
                m.add("vehicle", "galley", *box((.30, h - .02, .40), .012, 1, (x + .16, y + h / 2, z)))
                if not lod:
                    m.add("vehicle", "red", *box((.05, .022, .012), .003, 1, (x + .16, y + h - .09, z + face_ * .205)))
                    m.add("vehicle", "dark", *box((.20, .03, .010), .003, 1, (x + .16, y + h * .5, z + face_ * .203)))
        m.add("vehicle", "steel", *box((x1 - x0, .03, .46), .006, 1, ((x0 + x1) / 2, FLOOR + 1.03, z)))
    galley(-13.1, -1.02, 1.05, 1)
    if not lod:
        for s in (1, -1):  # folding seats of the crew by the doors
            for z in (13.12, -10.95):
                f = -1 if z > 0 else -1
                m.add("vehicle", "fabric", *box((.40, .62, .07), .03, 1, (s * .85, FLOOR + 1.02, z + f * .07)))
                m.add("vehicle", "fabric", *box((.40, .36, .06), .03, 1, (s * .85, FLOOR + .55, z + f * .09)))
    # holds behind the hatches
    for name, (z1, z0) in HATCH.items():
        hold(m, z1 + .5, z0 - .5)
    seats(m)


def hold(m, z1, z0):
    ys = np.linspace(1.86, 2.90, 4 if m.lod else 7)
    rows = []
    for z in (z1, z0):
        b = np.maximum(HULL.side(np.full(len(ys), z), ys)[0][:, 0] - .10, .05)
        a = [(-.6, 1.86, z)] + [(-x, y, z) for x, y in zip(b, ys)] + [(x, y, z) for x, y in zip(b[::-1], ys[::-1])]
        rows.append([q for q in a])
    sec = [np.array(r)[1:] for r in rows]
    # open on the hatch's side between the jambs: that wall is left out
    left = [r[len(ys):] for r in sec]
    m.add("vehicle", "well", *toward(ruled([np.concatenate([r, [[0, 1.86, r[0][2]], [-.9, 1.86, r[0][2]]]]) for r in left], 40, closed=False, caps=False), (0, 2.4, (z1 + z0) / 2)))
    m.add("vehicle", "well", *toward(ruled([[(-1.7, 2.90, z), (1.7, 2.90, z)] for z in (z1, z0)], 40, closed=False, caps=False), (0, 2.4, (z1 + z0) / 2)))
    for z in (z1, z0):
        r = sec[0] if z == z1 else sec[1]
        m.add("vehicle", "well", *move(slab(np.array(r)[:, :2], .03), (0, 0, z - .015)))
    if not m.lod:
        for x in (-.55, 0, .55):
            m.add("vehicle", "steel", *brick((.08, .02, z1 - z0 - .1), .004, (x, 1.875, (z1 + z0) / 2)))
        for x, y, z, s in ((.45, 2.18, z0 + .75, (.8, .55, .8)), (.35, 2.14, z1 - .9, (.7, .48, .6)), (-.35, 2.10, z0 + .8, (.55, .40, .7))):  # suitcases
            m.add("vehicle", ("red", "cockpit", "bare_dark")[int(x * 100) % 3], *box(s, .05, 2, (x, y, z)))


def seat_block(lod):
    """Three seats of the economy class around the middle hip: [(material, part)]."""
    out = []
    if lod:
        out.append(("fabric", cuboid((1.46, .12, .44), (0, -.115, .15)))), out.append(("fabric", move(cuboid((1.46, .76, .09)), (0, .30, -.20), spin("x", -13))))
        return out
    cushion_, back, cap, shell = [], [], [], []
    for x in (-.5, 0, .5):
        cushion_.append(brick((.455, .13, .47), .038, (x, -.110, .165)))
        rows = []
        for y, z, w, th in ((-.10, -.045, .43, .07), (.06, -.055, .455, .105), (.34, -.120, .455, .090), (.56, -.170, .43, .080), (.72, -.205, .36, .060), (.755, -.215, .30, .025)):
            a = rounded(w, th, min(th * .45, .03))[::2]
            rows.append(np.column_stack([a[:, 0] + x, np.full(len(a), y), a[:, 1] + z - th / 2]))
        back.append(loft(rows, sharp=70))
        cap.append(ribbon(np.array([(x, .50, -.153), (x, .66, -.186), (x, .757, -.212), (x, .757, -.236), (x, .60, -.262)]), np.array([(0, .1, 1.0), (0, .2, 1), (0, 1, .3), (0, 1, -.3), (0, .1, -1)]), .30, .008))
        shell.append(box((.36, .20, .022), .006, 1, (x, .235, -.225)))  # the folded table
    out += [("fabric", join(cushion_)), ("fabric", join(back)), ("wall_low", join(shell)), ("cap", join(cap))]
    arms = [move(rod((x, .165, -.12), (x, .165, .24), .026, 4)) for x in (-.75, -.25, .25, .75)] + [rod((x, -.05, -.08), (x, .16, -.08), .022, 4) for x in (-.75, -.25, .25, .75)]
    out.append(("cockpit_dark", join(arms)))
    legs = [rod((-.71, -.195, .16), (.71, -.195, .16), .034, 4)]
    for x in (-.42, .42):
        legs += [rod((x, -.19, .30), (x, -.53, .33), .016, 5), rod((x, -.19, .02), (x, -.53, -.06), .016, 5), rod((x, -.53, -.12), (x, -.53, .38), .020, 4)]
    out.append(("steel", join(legs)))
    out.append(("belt", join([ribbon(np.array([(x + s * .20, -.03, -.03), (x + s * .12, -.035, .06), (x, -.036, .12)]), np.tile([0, 1.0, .1], (3, 1)), .045, .006) for x in (-.5, 0, .5) for s in (1, -1)])))
    return out


def seats(m):
    m.tag = "seats"
    places = [np.array([s * 1.055, FLOOR + .54, z]) for z in ROWS for s in (1, -1)]
    for mat, q in seat_block(m.lod):
        if not m.lod:  # one block is thinned well, then set many times
            q = thin(*q, *dict(fabric=(.0070, .012), belt=(.004, .001), steel=(.006, .002), wall_low=(.004, .002)).get(mat, (.0040, .003)))
        p, n, t = copies(q, places)
        if mat == "cap":
            m.add("vehicle", "livery", p, n, t, tint=CORAL, keep=not m.lod)
        else:
            m.add("vehicle", mat, p, n, t, keep=not m.lod)
    k = 1
    for z in ROWS:
        for x in (1.555, 1.055, .555, -.555, -1.055, -1.555):
            m.node(f"seat_{k:02d}", (x, FLOOR + .54, z))
            k += 1
    m.seats = k - 1


# ------------------------------------------------------------------------------------------------ cockpit
def cockpit(m, c):
    m.tag, lod = "cockpit", m.lod
    low, hip = 3.40, np.array([.53, 4.02, 15.55])
    s, mid = c.s, c.s.b[c.s.t].mean(1)
    here = (mid[:, 2] > 14.55) & (mid[:, 1] > 3.35) & (mid[:, 2] < 17.35) & ~c.under("pane_1") & ~c.under("pane_2") & ~c.under("pane_3")
    q = slim(s, here, np.zeros(len(here), int), .03 if lod else .004, .01)[0]
    m.add("vehicle", "cockpit", *inner(q, .07), keep=True)
    zs = (14.52, 15.4, 16.2, 16.9, 17.3)
    w = HULL.side(np.array(zs), np.full(5, low))[0][:, 0] - .07
    p, n, t = ruled([[(-b, low, z), (b, low, z)] for z, b in zip(zs, w)], closed=False, caps=False)
    m.add("vehicle", "mat", *((p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1])))
    m.add("vehicle", "mat", *box((.9, .19, .30), .01, 1, (0, low - .19, 14.45)))
    for x, name in ((hip[0], "seat_driver"), (-hip[0], "seat_front")):
        pilot_seat(m, hip * [np.sign(x), 1, 1], low, legs="column")
        m.node(name, hip * [np.sign(x), 1, 1])
        pedals(m, x, low, 16.30)
        yoke(m, "yoke_l" if x > 0 else "yoke_r", (x, hip[1] + .125, hip[2] + .41), 24, column=(x, low + .02, 16.12), grips=x > 0)
    # main panel: six screens under the glare shield, a face that leans forward at its top
    lean = 14
    face = lambda x, y, d=0.0: np.array([x, y, 16.335 + (4.30 - y) * .249 - .020 * abs(x) - d])
    turn = lambda x: spin("y", 180) @ spin("x", lean * 0) @ np.eye(3)
    tilt = spin("x", lean) @ spin("y", 180)
    q = np.array([(-1.10, 3.86), (1.10, 3.86), (1.13, 4.40), (-1.13, 4.40)])
    m.add("vehicle", "cockpit", *move(slab(q - [0, 4.13], .03), (0, 4.13, 16.41), tilt))
    P = lambda x, y, w, h, f=None: Panel(m, "vehicle", np.array([x, y, 16.41 + (y - 4.13) * -.249]) + tilt[:, 2] * .046, tilt, (w, h))
    for sx in (1, -1):
        P(sx * .81, 4.165, .268, .300).flight()
        P(sx * .52, 4.165, .268, .300).map()
    P(.0, 4.255, .205, .200).engine(), P(.0, 4.025, .205, .190).text(6)
    at = np.array([.25, 4.165, 16.41 - .009]) + tilt[:, 2] * .032
    m.add("vehicle", "cockpit_dark", *move(slab(rounded(.12, .26, .01), .010, .002, 1), at, tilt)), switches(m, at + tilt[:, 2] * .012, tilt, (.10, .24), 6, 3, .1, 3)
    m.add("vehicle", "cockpit_dark", *move(slab(rounded(.12, .26, .01), .010, .002, 1), at * [-1, 1, 1], tilt)), switches(m, (at + tilt[:, 2] * .012) * [-1, 1, 1], tilt, (.10, .24), 6, 3, .1, 4)
    # glare shield with the autopilot's row
    rows = []
    for x in np.linspace(-1.16, 1.16, 5 if lod else 13):
        back = .055 * (abs(x) / 1.16) ** 3
        rows.append([(x, 4.385, 16.22 - back), (x, 4.410, 16.17 - back), (x, 4.455, 16.17 - back), (x, 4.480, 16.22 - back), (x, 4.44 - .02 * abs(x), BEND - .33 * abs(x) ** 2), (x, 4.36, 17.0 - .33 * abs(x) ** 2)])
    m.add("vehicle", "dash_pad", *ruled(rows, 45))
    back_ = spin("y", 180)
    m.add("vehicle", "cockpit", *box((.92, .062, .05), .008, 1, (0, 4.435, 16.165)))
    if not lod:
        for k, x in enumerate(np.linspace(-.36, .36, 5)):
            pn = Panel(m, "vehicle", (x, 4.447, 16.1395), back_, (.085, .024), .003, frame=False)
            pn.up()
            for j in range(3):
                pn.rect(-.72 + j * .5, -.6, -.40 + j * .5, .6, "amber")
        switches(m, (0, 4.418, 16.140), back_, (.86, .022), 1, 22, .3, 7)
    # pedestal with thrust levers, trim wheels, radios
    ped = [[(x, y, z) for x, y in ((-.215, low), (-.215, h - .02), (-.195, h), (.195, h), (.215, h - .02), (.215, low))] for z, h in ((14.98, 3.80), (15.30, 3.84), (15.85, 3.92), (16.12, 4.00), (16.40, 4.02))]
    m.add("vehicle", "cockpit", *ruled(ped, 40))
    for x, k in ((-.045, "knob"), (.045, "knob"), (-.145, "strut"), (.145, "strut")):
        lever(m, (x, 3.95, 15.98), .17, k, lean=-14)
    for x in (-.215, .215):
        m.add("vehicle", "dark", *move(lathe([(.04, .016), (.125, .016), (.13, .010), (.13, -.010), (.125, -.016), (.04, -.016)], m.n(28, 8), 40), (x * 1.05, 3.90, 15.92)))
    up = spin("x", -90 + 8)
    if not lod:
        switches(m, (0, 3.868, 15.50), up, (.36, .40), 8, 8, .22, 5), switches(m, (0, 3.832, 15.14), up, (.36, .22), 4, 7, .2, 6)
        for x in (-.10, .10):
            Panel(m, "vehicle", (x, 3.903, 15.76), up, (.16, .10), .006).text(4, "white")
    # overhead panel and side consoles
    down = spin("x", 78)
    m.add("vehicle", "cockpit", *move(box((.62, .92, .05), .015, 1), (0, 5.09, 15.45), down))
    if not lod:
        for k, x in enumerate((-.20, 0, .20)):
            switches(m, np.array((x, 5.09, 15.45)) + down @ np.array([0, .0, .027]), down, (.17, .84), 15, 5, .18, 11 + k)
    for sx in (1, -1):
        way = [[(sx * x, y, z) for x, y in ((HULL.side(z, 3.85)[0][0] - .06, 3.40), (HULL.side(z, 3.95)[0][0] - .06, 3.98), (.98, 3.98), (.96, 3.95), (.96, 3.42))] for z in (15.05, 16.15)]
        m.add("vehicle", "cockpit", *ruled(way, 35))
        if not lod:
            switches(m, (sx * 1.18, 3.984, 15.9), up @ spin("x", -8), (.26, .30), 4, 5, .2, 21)
            m.add("vehicle", "dark", *pipe([(sx * 1.36, 4.42, 15.2), (sx * 1.40, 4.12, 15.3), (sx * 1.32, 4.02, 15.45)], .008, 5))


# ------------------------------------------------------------------------------------------------ together
def build(lod):
    m = Air(lod)
    m.tag = "skin"
    c = fuselage(m)
    small_things(m), wings(m), tail(m), engines(m), gear(m), cabin(m, c), cockpit(m, c)
    for name, (z1, z0) in DOORS.items():
        z = (z1 + z0) / 2
        x = HULL.side(z, FLOOR + .3)[0][0] + .55
        m.node("enter_" + name, (x, FLOOR, z)), m.node("enter_" + name.replace("_l", "_r"), (-x, FLOOR, z))
    m.node("cargo", (-.6, 1.90, sum(HATCH["cargo_f"]) / 2)), m.node("cargo_rear", (-.6, 1.90, sum(HATCH["cargo_r"]) / 2))
    m.node("exhaust_1", ENGINE + [0, 0, 2.2]), m.node("exhaust_2", (ENGINE + [0, 0, 2.2]) * FLIP)
    return m


def write_entry(m):
    points = [n for n in m.nodes if n.startswith(("seat_", "enter_", "grip_", "light_", "exhaust")) or n in ("cargo", "cargo_rear")]
    looks = dict(paints=[dict(name="Cloud white", color=[.74, .75, .75], flake=.03), dict(name="Pearl grey", color=[.44, .46, .48], flake=.25), dict(name="Sand", color=[.62, .55, .42], flake=.05), dict(name="Ice blue", color=[.42, .56, .64], flake=.10)],
                 rims=[dict(name="Grey", style="aircraft", color=[.62, .63, .65])], liveries=[],
                 interiors=[dict(name="Atlantic", leather=[.030, .034, .042], fabric=[.040, .125, .165], thread=[.40, .38, .34]), dict(name="Graphite", leather=[.026, .025, .026], fabric=[.050, .052, .058], thread=[.34, .33, .31]), dict(name="Terracotta", leather=[.16, .055, .03], fabric=[.20, .060, .032], thread=[.45, .30, .20])])
    clips = {"seat_driver": "cabDrive", "seat_front": "cabRide", **{f"seat_{k:02d}": "chairSit" for k in range(1, m.seats + 1)}}
    L.entry(m, NAME, points, base="airliner", name="Tapajós", brand="Jaçanã", size=dict(length_m=38.0, width_m=36.0, height_m=12.0, tolerance_m=.03), seat_clips=clips, lamps=["lamp_low", "lamp_high", "lamp_drl", "lamp_tail", "lamp_beacon", "lamp_cabin"],
            cabin_box=dict(middle=[0, 4.1, 1.8], half=[1.95, 1.65, 15.6]), **looks, licences=L.OWN)


def fleet(level):
    f = L.Low()
    med, far = level == "medium", level == "far"
    sides = {"medium": 16, "far": 8}[level]
    zs = {"medium": [19.0, 18.8, 18.3, 17.5, 16.4, 15.0, 13.0, 6, 0, -6.4, -9, -11.5, -14, -16.5, -18.4, -19.0], "far": [19.0, 18.5, 16.9, 14.2, -6.4, -12.5, -19.0]}[level]
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False) + (np.pi / sides if med else 0)
    c = Cutter(HULL.skin(zs, sides, angles=ang))
    near_ = dict(sag=.03, most=3, least=.4, least_cross=.25)
    front = Round(15.15, 1.0)
    glass = Line([(-.3, 4.52), (1.35, 4.47), (1.80, 4.52), (1.55, 4.90), (1.2, 5.08), (-.3, 5.12)], front)
    c.cut("glass", glass, **near_)
    for name, dz in (("teal", 0.0), ("coral", .95)) if med else (("teal", .3),):
        c.cut(name, Line([(-6.2 + dz * 1.5, 1.2), (-9.9 + dz * 1.15, 3.7), (-13.2 + dz * .9, 6.2), (-30, 6.2), (-30, 1.2)], side_view), sag=9, most=9, least=2, least_cross=1)
    zone = np.zeros(len(c.s.t), int)
    if med:
        zone[c.under("coral")] = 3
    zone[c.under("teal")] = 2
    zone[c.under("glass")] = 1
    f.zones(c.s, np.ones(len(zone), bool), zone, {0: (1, None), 1: (4, None), 2: (0, TEAL), 3: (0, CORAL)}, 330 if med else 78, error=.06 if med else .4)
    spans = [AT(1.4), AT(6.3), AT(BEND), WING.r[-6, 0], TIP] if med else [AT(1.4), AT(6.3), AT(BEND), TIP]
    n = 6 if med else 3
    f.part(ruled([WING.whole(s, n) for s in spans[:-1]], 60, caps=False), 0, GREY, mirror=True)
    f.part(ruled([WING.whole(s, n) for s in spans[-2:]], 60, caps=med), 0, TEAL, mirror=True)
    f.part(ruled([TAIL.whole(s, 5 if med else 3) for s in (.2, 6.2)], 60, caps=med), 0, (.62, .63, .63), mirror=True)
    f.part(ruled([FIN.whole(s, 5 if med else 3) for s in ((0, 1.6, 7.1) if med else (.4, 7.1))], 60, caps=med), 0, TEAL)
    k = 11 if med else 5
    put = lambda prof: move(lathe(prof, k, 60), ENGINE, TO_Z)
    f.part(_engine_out(put([(.96, 7.98), (1.24, 6.9), (1.20, 5.1), (.98, 3.75)] if med else [(1.05, 7.98), (1.25, 6.3), (.95, 3.75)])), 0, TEAL, mirror=True)
    f.part(move(lathe([(0, 7.4), (.95, 7.9)] if not med else [(0, 7.1), (.86, 6.8), (.93, 7.92)], k, 60), ENGINE, TO_Z), 0, (.05, .05, .055), mirror=True)
    f.part(move(lathe([(.97, 3.76), (0, 3.9)], k, 60), ENGINE, spin("y", 0) @ TO_Z), 0, (.05, .05, .05), mirror=True)
    if med:
        f.part(_engine_out(put([(.70, 4.3), (.50, 3.0), (.05, 2.3)])), 0, (.30, .29, .28), mirror=True)
        for s in (1, -1):  # windows, doors, the name as a bar of colour, the wheel wells
            for z in WINDOWS:
                p, nn = HULL.side(z, WINDOW, s)
                r = aim(nn)
                L.fleet_quad(f, [p + nn * .02 + r @ np.array([x, y, 0]) for x, y in ((-.12, -.17), (.12, -.17), (.12, .17), (-.12, .17))], 11, colour=(.035, .040, .045))
            for z1, z0 in DOORS.values():
                for a, b, y0, y1 in ((z1, z1 - .06, SILL, HEAD), (z0 + .06, z0, SILL, HEAD), (z1, z0, HEAD - .06, HEAD)):
                    q = [HULL.side(z, y, s) for z, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
                    q = [u + v * .02 for u, v in q]
                    L.fleet_quad(f, q if s > 0 else q[::-1], 0, colour=TEAL if z1 > 0 else (.6, .6, .6))
        name_bars(f)
        f.part(ruled(rows_pylon(), 60), 0, (.6, .6, .6), mirror=True)
    # belly
    f.part(ruled([BELT.point(np.full(6, z), np.linspace(np.pi, 2 * np.pi, 6)) for z in ((8.6, 5.5, 0.0, -4.8) if med else (8.0, 2.0, -4.6))], 60, closed=False, caps=False), 0, BELLY)
    # wheels and legs
    k = 9 if med else 4
    for x in ((.225, -.225) if med else ()):
        f.wheel((x, .38, NOSE_GEAR[2]), .38, .20, k)
    if far:
        f.wheel((0, .38, NOSE_GEAR[2]), .38, .5, k)
    x, y, z = MAIN_GEAR
    for e in ((.335, -.335) if med else (0,)):
        f.wheel((x + e, .565, z), .565, .40 if med else 1.0, k, mirror=True)
    if med:
        f.part(rod((0, .38, NOSE_GEAR[2]), (0, 2.2, NOSE_GEAR[2]), .08, 5), 0, (.6, .6, .6)), f.part(rod((x, .565, z), (x, 2.5, z), .13, 5), 0, (.6, .6, .6), mirror=True)
        f.part(brick((.03, 1.2, .8), .01, (x + .24, 1.8, z)), 0, GREY, mirror=True)
        for s in (1, -1):
            f.part(brick((.02, .60, 2.5), .005, (s * .40, 1.55, 14.4)), 0, GREY)
        for s in (1, -1):
            p = WING.place(AT(2.28), [0.0], 0)[0] * [s, 1, 1] + [0, .01, .06]
            L.fleet_quad(f, [p + [a, b, 0] for a, b in ((-.12, -.12), (.42, -.12), (.42, .12), (-.12, .12))], 2) if s > 0 else L.fleet_quad(f, [p + [a, b, 0] for a, b in ((-.42, -.12), (.12, -.12), (.12, .12), (-.42, .12))], 2)
            f.part(brick((.10, .10, .22), .02, HULL.deck(-18.7, 0)[0] + [s * .06, -.02, 0]), 3)
    f.put(NAME, level)


def rows_pylon():
    return [[(ENGINE[0] + x * w, y, z) for x, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))] for z, y0, y1, w in ((6.9, 2.90, 2.96, .05), (4.6, 2.65, 3.12, .20), (1.4, 2.5, 2.78, .04))]


def name_bars(f):
    """The airline's name, as five upright letters of plain colour."""
    for s in (1, -1):
        for k, (w, h, y) in enumerate(((.62, .72, 4.62), (.36, .52, 4.62), (.50, .52, 4.62), (.42, .52, 4.62), (.50, .70, 4.62))):
            z = 6.9 + s * (1.75 - k * .82)
            q = [HULL.side(z - s * a, y + b * h, s) for a, b in ((0, 0), (w, 0), (w + .14, 1), (.14, 1))]
            q = [u + v * .03 for u, v in q]
            L.fleet_quad(f, q, 0, colour=TEAL)


def distant():
    f = L.Low()
    ring_ = lambda z: [HULL.point(np.array(float(z)), np.array(a)) for a in (np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3)]
    sec = lambda z: HULL.point(np.full(4, float(z)), np.radians([90, 180, 270, 360]))
    f.part(ruled([sec(14.5), sec(-7.5)], 80, caps=False), 1)
    f.part(ruled([sec(-7.5), sec(-19.0)], 80, caps=False), 0, TEAL)
    tip = np.array([0, 3.02, 19.0])
    a = sec(14.5)
    for k in range(4):
        q = np.array([a[k], a[(k + 1) % 4], tip])
        n = np.cross(q[1] - q[0], q[2] - q[0])
        t = [[0, 1, 2]] if n @ (q.mean(0) - [0, 3.6, 12]) > 0 else [[0, 2, 1]]
        f.add(q, unit(np.array([[*(v[:2] - [0, 3.7]), .4 if i < 2 else 3] for i, v in enumerate(q)])), t, 1)
    def flat(w, s0, s1, part, colour, mirror=True, tip=None):
        q = np.array([w.place(s0, [0.0], 0)[0], w.place(s1, [0.0], 0)[0], w.place(s1, [1.0], 0)[0], w.place(s0, [1.0], 0)[0]])
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        for k in (1, -1):
            f.part((q + n * k * .02, np.tile(n * k, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]])[:, ::k]), part, colour, mirror=mirror)
    flat(WING, AT(1.4), AT(BEND), 0, GREY), flat(WING, AT(BEND), TIP, 0, TEAL)
    flat(TAIL, .2, 6.2, 0, (.6, .6, .6))
    flat(FIN, .4, 7.1, 0, TEAL, mirror=False)
    f.part(ruled([[ENGINE + [r * np.cos(b), r * np.sin(b), z] for b in np.radians([90, 210, 330])] for z, r in ((8.0, 1.2), (3.8, 1.2))], 80, caps=False), 0, TEAL, mirror=True)
    f.put(NAME, "distant")


if __name__ == "__main__":
    todo = sys.argv[1:] or ["close", "near", "fleet", "entry"]
    print("tip at", round(TIP_X, 3))
    if "close" in todo or "entry" in todo:
        m = build(0)
        write_entry(m)
        if "close" in todo:
            L.close(m, NAME, tags=dict(cockpit=1.3, gear=1.8, cabin=2.5, openings=2.2))
    if "near" in todo:
        L.near(build(1), NAME)
    if "fleet" in todo:
        fleet("medium"), fleet("far"), distant()
