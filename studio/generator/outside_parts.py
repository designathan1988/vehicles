"""Everything seen from outside a five-door hatch, part by part."""
import numpy as np
from closures import G, door_edge, flip, hinge, jamb, latch, lining, striker
from forms import aim, box, brick, curve, face_out, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from model import FLIP, smooth
from panel import Relief, contour, join, panel, sweep, tube
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view, unit

REAR, FRONT = Half((0, 0, 1), -0.9), Half((0, 0, -1), -0.5)


def dress(b):
    for step in (skins, doors, glazing, hood_and_gate, nose, tail, trim, mirrors, wipers):
        b.model.tag = "out." + step.__name__
        getattr(b.design, step.__name__, step)(b)  # a design may bring its own
    for more in getattr(b.design, "MORE", ()):  # what only this design has
        b.model.tag = "out." + more.__name__
        more(b)


def plain(b, field, offset=0.0, hem=0.006, r=0.0012, **k):
    return panel(b.base, field, b.near(field), offset=offset, r=r, hem=hem, back=0, **k)


def skins(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    arch = [o("arch_f", 0), o("arch_r", 0)]
    lamps = [o("lamp_front", .0018), o("lamp_rear", .0018)]
    doors_ = [o("door_f"), o("door_r")]
    zf, zr = b.design.HUBS
    bumpers = [Any(o("bumper_f_top"), Half((0, 0, 1), zf - .0075), r=0), Any(o("bumper_r_top"), Half((0, 0, -1), -zr - .0075), r=0)]
    rest = [o("hood"), Out(L["cowl"]), *doors_, *arch, *lamps, o("screen_f", .0015), o("tailgate"), o("dlo", 0), *bumpers, Out(L["sill"]), *[o(n, .0015) for n in getattr(b.design, "CUTS", ())]]
    fender = All(*rest, Grow(L["fender"], -G), Half((0, 0, -1), -0.60))
    side = All(*rest, Any(Grow(Out(L["fender"]), -G), Half((0, 0, 1), 0.60), r=0))
    bump_f = All(i("bumper_f_top"), o("hood"), lamps[0], arch[0], o("grille_slot", 0), o("intake", 0), o("vent", 0), Out(L["lip_f"]), Half((0, 0, -1), -1.0))
    bump_r = All(i("bumper_r_top"), o("tailgate"), lamps[1], arch[1], Out(L["diffuser"]), o("fog_rear", 0), Half((0, 0, 1), -1.0))
    for name, field in (("fender", fender), ("bumper_f", bump_f), ("bumper_r", bump_r)):
        m.both("vehicle", "paint", *b.panel(field), other="vehicle")
    m.add("vehicle", "paint", *b.panel(side))
    p, n, t = b.panel(All(side, o("fuel")))
    m.add("vehicle", "paint", p * FLIP, n * FLIP, t[:, ::-1])
    p, n, t = b.panel(i("fuel"))
    m.add("vehicle", "paint", p * FLIP, n * FLIP, t[:, ::-1])
    lip = All(L["lip_f"], arch[0], Half((0, 0, -1), -1.0))
    diff = All(L["diffuser"], arch[1], Half((0, 0, 1), -1.0))
    sill = All(L["sill"], *arch, Half((0, 0, 1), 1.0), Half((0, 0, -1), 1.0))
    for field in (lip, diff, sill):
        m.both("vehicle", "plastic", *plain(b, field, -.0015, .012), other="vehicle")


def frame_from(d):
    """The height where the doors' window frames begin."""
    return getattr(d, "FRAME_Y", .985)


def doors(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    d = b.design
    for name, node, glass, pane in (("door_f", "door_fl", "glass_fl", "pane_f"), ("door_r", "door_rl", "glass_rl", "pane_r")):
        hz, hy = d.HINGE[name]
        hp, hn = b.at(hz - 0.004, hy)
        pivot = hp + [-0.012, 0, 0.004]
        for s, nd in ((1, node), (-1, node[:-1] + "r")):
            m.node(nd, pivot * [s, 1, 1])
        axis = np.array(d.GLASS_AXIS)
        for s, nd in ((1, glass), (-1, glass[:-1] + "r")):
            m.node(nd, [axis[0] * s, axis[1], pivot[2]], node if s > 0 else node[:-1] + "r")
        m.tag = "out.doors"
        inside = i(name)
        skin = All(inside, Out(L["dlo"]))
        if "clad" in L:  # plastic along the foot of the door
            m.both(node, "plastic", *plain(b, All(skin, L["clad"]), getattr(d, "CLAD_OUT", .003), .010, .002))
            skin = All(skin, Out(Grow(L["clad"], .0008)))
        m.both(node, "paint", *b.panel(skin))
        m.both(node, "gloss_black", *plain(b, All(inside, Grow(L["dlo"], -.0006), o(pane, .0006)), -.0025, .008))
        m.tag = "out.edge"
        shell, seal = door_edge(b.base, L[name], None)
        m.both(node, "paint", *shell)
        m.both(node, "rubber", *seal)
        js, jr = jamb(b.base, L[name])
        m.both("vehicle", "paint", *js, other="vehicle")
        m.both("vehicle", "rubber", *jr, other="vehicle")
        m.tag = "out.doors"
        # the pane, and the rubber channel it runs in
        m.both(glass, "glass_side", *plain(b, i(pane, -.004), -.009, .004, .0006))
        runs = contour(b.base, Grow(L[pane], 0.0), most=.09, sag=.0006, keep=lambda p: p[:, 1] > frame_from(d) + .015)
        m.both(node, "rubber", *sweep(runs, [(-.0015, -.050), (-.0015, -.0135), (0.0, -.0035)]))
        upper = All(Grow(L[name], -.0355), o(pane, -.001), Half((0, -1, 0), -frame_from(d)))
        m.both(node, "plastic", *lining(b.base, upper, .050, hem=.012, r=.002))
        belt = d.belt_way(name)
        run = b.run(belt)
        m.both(node, "gloss_black", *sweep(run, [(-.001, -.004), (0, .0012), (.0035, .0030), (.011, .0026), (.0135, .0006), (.0135, -.004)], "smooth", flip=not run_flip(run)))
        m.both(node, "rubber", *sweep(run, [(-.004, -.0125), (-.004, -.0045), (0.001, -.002)], flip=not run_flip(run)))
        # handle
        z, y = d.HANDLES[0 if name == "door_f" else 1]
        m.both(node, "paint", *handle(b, z, y))
        m.both(node, "rubber", *join([box((.003, .010, .010), .001, 1, b.at(z + s, y)[0] + b.at(z + s, y)[1] * .0005) for s in (.088, -.104)]))
        m.tag = "out.edge"
        # hinges, check strap, latch, striker
        for y in d.HINGE_Y:
            q, _ = b.at(hz - 0.004, y)
            m.both("vehicle", "metal", *hinge(q + [-0.030, 0, 0.006], None, 1), other="vehicle")
        edge = d.LATCH[name]
        q, n = b.at(edge[0], edge[1])
        body, bite = latch(q + [-0.030, 0, 0.012])
        m.both(node, "metal", *body)
        m.both(node, "gloss_black", *bite)
        m.both("vehicle", "metal", *move(striker((0, 0, 0)), q + [-0.034, 0, -0.016], None), other="vehicle")


def two_sided(part):
    return join([part, flip(part)])


def run_flip(run):
    """Profiles are written for a way whose outward side looks up."""
    return bool(np.mean(run[0][2][:, 1]) < 0)


def handle(b, z, y):
    way = [(z + .092, .001), (z + .076, .010), (z + .045, .0165), (z, .0185), (z - .050, .0165), (z - .088, .009), (z - .106, .001)]
    rows = []
    for zz, off in curve(way, .018):
        p, n = b.at(zz, y)
        up = unit(np.cross(np.array([0, 0, 1.0]), n))
        k = min(1.0, .55 + off / .03)
        rows.append([p + n * (off + dy) + up * dx for dx, dy in ((.0105 * k, -.004), (.0125 * k, .001), (.0095 * k, .0062), (.002, .0075), (-.006 * k, .0066), (-.0120 * k, .002), (-.0110 * k, -.004), (0, -.0065))])
    return loft(rows, sharp=70)


def glazing(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    m.both("vehicle", "glass_front", *plain(b, i("screen_f", .0015), -.001, .005, .001), other="vehicle")
    band = lambda name, w, extra=(): All(i(name, .003), Out(Grow(L[name], -w)), *extra)
    m.both("vehicle", "gloss_black", *two_sided(lining(b.base, band("screen_f", .032), .0056, hem=0, r=.001)), other="vehicle")
    m.both("vehicle", "gloss_black", *plain(b, All(Grow(L["dlo"], -.0006), o("door_f"), o("door_r"), o("pane_q", .0006), Half((0, 0, 1), -.9)), -.0025, .006), other="vehicle")
    m.both("vehicle", "gloss_black", *plain(b, All(Grow(L["dlo"], -.0006), o("door_f"), o("door_r"), Half((0, 0, -1), .9)), -.0025, .006), other="vehicle")
    m.both("vehicle", "glass_side", *plain(b, i("pane_q", .0006), -.004, .004, .0006), other="vehicle")
    m.both("vehicle", "gloss_black", *two_sided(lining(b.base, band("pane_q", .014), .0085, hem=0, r=.001)), other="vehicle")
    # a bright line around the side glass
    runs = contour(b.base, Grow(L["dlo"], .0), most=.09, sag=.0005, keep=lambda p: p[:, 1] > 1.02)
    # cowl under the wipers
    cowl = All(o("hood", -.030), o("screen_f", -.012), L["cowl"])
    m.both("vehicle", "plastic", *plain(b, cowl, -.022, .02, .002), other="vehicle")
    for x in np.arange(.05, .60, .055):
        p, n = b.at(x, float(np.interp(x, [0, .3, .5, .64], getattr(b.design, "COWL_VENTS", [.985, .962, .888, .800]))), plan_view, (0, 1, 0))
        m.both("vehicle", "gloss_black", *move(brick((.034, .002, .012), .0008), p - n * .0212, aim((0, 0, 1), n)), other="vehicle")


def hood_and_gate(b):
    hood(b)
    gate(b)


def hood(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    d = b.design
    m.node("hood", (0, *d.HOOD_PIVOT))
    field = All(i("hood"), FRONT)
    m.both("hood", "paint", *b.panel(field, hem=.010, back=.014), other="hood")
    m.tag = "out.under_hood"
    ribs = [Relief(Line(outline(q), plan_view), [(-.030, -.016), (-.010, -.013), (.002, 0)]) for q in d.HOOD_POCKETS]
    m.both("hood", "paint", *lining(b.base, All(Grow(L["hood"], -.014), FRONT), .021, ribs, hem=.010, bend=.012, error=.0006, sag=.0004), other="hood")
    m.both("hood", "plastic", *lining(b.base, All(Line(outline(d.HOOD_PAD), plan_view), FRONT), .0225, [Relief(Line(outline(d.HOOD_PAD), plan_view), [(-.05, .006), (-.012, .004), (0, 0)])], hem=.003), other="hood")
    runs = contour(b.base, All(Grow(L["hood"], G), FRONT), most=.09, sag=.0006)
    m.both("vehicle", "paint", *sweep(runs, [(0, -.013), (0, -.040), (-.004, -.044), (-.026, -.044), (-.030, -.048), (-.034, -.11)], flip=True), other="vehicle")
    m.both("vehicle", "rubber", *tube(runs, .006, -.018, -.038, 5), other="vehicle")


def gate(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    d = b.design
    m.tag = "out.hood_and_gate"
    m.node("tailgate", (0, *d.GATE_PIVOT))
    gate = All(i("tailgate"), REAR)
    m.both("tailgate", "paint", *b.panel(All(gate, o("screen_r", .001), o("lamp_rear", .0018))), other="tailgate")
    m.both("tailgate", "glass_side", *plain(b, All(i("screen_r", .001), REAR), -.001, .004, .001), other="tailgate")
    m.both("tailgate", "gloss_black", *two_sided(lining(b.base, All(i("screen_r", .003), Out(Grow(L["screen_r"], -.030)), REAR), .0048, hem=0, r=.001)), other="tailgate")
    runs = contour(b.base, Grow(gate, 0), most=.09, sag=.0006)
    m.both("tailgate", "paint", *sweep(runs, [(0, -.0140), (-.004, -.0165), (-.004, -.026), (-.008, -.030), (-.034, -.030)]), other="tailgate")
    m.both("tailgate", "plastic", *lining(b.base, All(Grow(gate, -.030), o("screen_r", -.020)), getattr(d, "CARD_DEPTH", .032), d.gate_card(), hem=.012, r=.003), other="tailgate")
    m.both("tailgate", "rubber", *sweep(contour(b.base, Grow(All(L["screen_r"], REAR), -.022), most=.09, sag=.0006), [(0, -.034), (0, -.006)]), other="tailgate")
    runs = contour(b.base, All(Grow(L["tailgate"], G), REAR), most=.09, sag=.0006)
    m.both("vehicle", "paint", *sweep(runs, [(0, -.0140), (0, -.042), (-.004, -.046), (-.024, -.046), (-.028, -.050), (-.030, -.075)], flip=True), other="vehicle")
    m.both("vehicle", "rubber", *tube(runs, .0070, -.0265, -.0425, 5), other="vehicle")
    if getattr(d, "SILL_LIP", 0):  # runs on under the bumper's edge, so the gap over it has a floor
        runs = contour(b.base, All(Grow(L["tailgate"], G), REAR), most=.09, sag=.0006, keep=lambda p: p[:, 1] < .70)
        m.both("vehicle", "paint", *sweep(runs, [(d.SILL_LIP, -.0130), (0, -.0130)], flip=True), other="vehicle")


def emblem(size):
    """Two swept wings around a drop: the mark of the invented maker Cauré."""
    wing = curve([(.10, .02), (.42, .26), (.78, .36), (1.0, .34), (.86, .16), (.60, -.02), (.34, -.22), (.12, -.40)], .12, closed=True)[:-1]
    k = size / 2
    right = slab(wing * k, .0032, .0011, 1)
    left = move(right, scale=(-1, 1, 1))
    drop = slab(curve([(0, .30), (.075, .08), (0, -.52), (-.075, .08)], .1, closed=True)[:-1] * k, .0040, .0012, 1)
    return join([right, left, drop])


def lamp_unit(at, radius, toward=(0, 0, 1), depth=.035):
    """A projector: lens, bright ring, dark bowl."""
    m = aim(toward)
    turn = np.stack([m[:, 2], m[:, 0], m[:, 1]], 1)
    dome = [(0, radius * .42)] + [(radius * np.sin(a), radius * .42 * np.cos(a)) for a in np.radians((22, 45, 68, 90))]
    lens = lathe(dome, 24, 60)
    ringed = lathe([(radius * 1.0, -.001), (radius * 1.02, .003), (radius * 1.12, .004), (radius * 1.18, .001), (radius * 1.20, -depth * .5)], 24, 60)
    bowl = lathe([(radius * 1.19, -.002), (radius * 1.15, -depth)], 24, 60)
    return tuple(move(q, at, turn) for q in (lens, ringed, bowl))


def nose(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    belt, F = b.belt, (0, 0, 1)
    d = b.design
    body = ("vehicle",)
    both = lambda mat, part: m.both("vehicle", mat, *part, other="vehicle")
    # lamp: lens, housing, step, guides, projectors
    both("glass_lamp", plain(b, i("lamp_front", .0018), 0, .004, .0012))
    runs = contour(b.base, Grow(L["lamp_front"], -.003), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.003, -.030), (-.010, -.034), (-.012, -.062)], flip=True))
    back = Grow(L["lamp_front"], -.0135)
    both("gloss_black", flip(lining(b.base, back, .062, hem=0, r=.001)))
    g = d.lamp_guides(belt)
    prof = lambda w, h: [(-w, -h), (-w, 0), (-w * .5, h * .6), (w * .5, h * .6), (w, 0), (w, -h)]
    for mat, way, w in (("lamp_drl", g["drl"], .0042), ("lamp_turn_l", g["turn"], .0034)):
        r = b.run(way, belt, F, .02)
        part = sweep([(p - n * .020, n, s, c) for p, n, s, c in r], prof(w, .006), "smooth", flip=not run_flip(r))
        if mat == "lamp_turn_l":
            m.both("vehicle", mat, *part, other="vehicle")
            m.pieces[-1]["material"] = "lamp_turn_r"
        else:
            both(mat, part)
        both("chrome", sweep([(p - n * .026, n, s, c) for p, n, s, c in r], [(-w - .003, .002), (-w - .001, -.001), (w + .001, -.001), (w + .003, .002)], flip=run_flip(r)))
    for mat, (u, y), rad in (("lamp_low", g["low"], .0245), ("lamp_high", g["high"], .0215)):
        p, n = b.at(u, y, belt, F)
        lens, ringed, bowl = lamp_unit(p - n * .046 + [0, 0, 0], rad, unit(n * [.25, 0, 1]))
        both(mat, lens), both("chrome", ringed), both("gloss_black", bowl)
    # slot between the lamps, with the mark
    both("gloss_black", plain(b, L["grille_slot"], -.012, 0))
    runs = contour(b.base, Grow(L["grille_slot"], 0), most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.001, -.0125)], flip=True))
    r = b.run([(0.0, .7085), (.20, .7085), (.455, .7165)], belt, F, .05)
    both("chrome", sweep([(p - n * .0105, n, s, c) for p, n, s, c in r], prof(.0016, .002), "smooth", flip=not run_flip(r)))
    p, n = b.at(0.0, .727, belt, F)
    m.add("vehicle", "gloss_black", *move(lathe([(0, .0), (.032, -.001), (.036, -.006), (.036, -.012)], 32, 50), p + [0, 0, .003], aim(n) @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])))
    m.add("vehicle", "chrome", *move(emblem(.092), p + [0, 0, .0025], aim(n)))
    # lower intake: frame, blades, dark mesh behind
    runs = contour(b.base, Grow(L["intake"], 0), most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.006, -.014), (-.010, -.055)], flip=True))
    both("mesh", plain(b, Grow(L["intake"], -.008), -.052, 0))
    for k, y in enumerate(np.linspace(.328, .532, 6)):
        half = .60 - (y - .30) / .26 * .10 - .022
        r = b.run([(0.0, y), (half * .5, y), (half, y)], belt, F, .05)
        both("gloss_black", sweep([(p - n * .020, n, s, c) for p, n, s, c in r], [(-.0065, -.016), (-.0075, .002), (-.0045, .0062), (.0045, .0062), (.0060, .001), (.0035, -.016)], "smooth", flip=not run_flip(r)))
    # side vents
    runs = contour(b.base, Grow(L["vent"], 0), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.004, -.013), (-.010, -.050)], flip=True))
    both("mesh", plain(b, Grow(L["vent"], -.008), -.048, 0))
    r = b.run([(.768, .352), (.792, .455), (.822, .560)], belt, F, .03)
    both("chrome", sweep([(p - n * .012, n, s, c) for p, n, s, c in r], prof(.0030, .004), "smooth", flip=False))
    # plate and its frame
    p, n = b.at(0.0, d.PLATE_F, belt, F)
    plate(m, "vehicle", p + [0, 0, .004], (0, 0, 1), (.40, .13))
    m.node("plate_front", p + [0, 0, .010])
    lens = b.at(*g["low"], belt, F)[0]
    for s, nd in ((1, "light_low_l"), (-1, "light_low_r")):
        m.node(nd, lens * [s, 1, 1])


def plate(m, node, at, toward, size):
    w, h = size
    turn = aim(toward)
    m.add(node, "plastic", *move(slab(rounded(w + .018, h + .018, .008), .006, .002, 1), at, turn))
    q = rounded(w, h, .010)
    p, n, t = slab(q, .0012, 0)
    top = np.abs(n[:, 2] - 1) < .01
    p, n, t = p, n, t[top[t].all(1)]
    used, inv = np.unique(t, return_inverse=True)
    p, n = p[used], n[used]
    uv = np.stack([p[:, 0] / w + .5, .5 - p[:, 1] / h], 1)
    p, n, _ = move((p, n, inv.reshape(-1, 3)), np.array(at) + turn[:, 2] * .0062, turn)
    m.add(node, "plate", p, n, inv.reshape(-1, 3), uv)


def tail(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    belt, B, d = b.belt, (0, 0, -1), b.design
    g = d.tail_guides(belt)
    prof = lambda w, h: [(-w, -h), (-w, 0), (-w * .5, h * .6), (w * .5, h * .6), (w, 0), (w, -h)]
    for node, part in (("vehicle", o("tailgate")), ("tailgate", i("tailgate"))):
        both = lambda mat, q: m.both(node, mat, *q, other=node)
        lens = All(i("lamp_rear", .0018), part, REAR)
        both("glass_lamp", plain(b, lens, 0, .004, .0012))
        runs = contour(b.base, Grow(lens, -.003), most=.05, sag=.0005)
        both("gloss_black", sweep(runs, [(0, -.004), (-.002, -.024), (-.006, -.027)], flip=True))
        both("gloss_black", flip(lining(b.base, Grow(lens, -.0085), .027, hem=0, r=.001)))
        for mat, field, depth in g[node]:
            q = plain(b, All(field, Grow(lens, -.012), r=.002), -depth, .012, .0025)
            if mat == "lamp_turn_l":
                m.both(node, mat, *q, other=node)
                m.pieces[-1]["material"] = "lamp_turn_r"
            else:
                both(mat, q)
    # number, mark, names, plate lamps
    p, n = b.at(0.0, d.PLATE_R, front_view, B)
    p = p - n * .020
    plate(m, "tailgate", p, n, (.40, .13))
    m.node("plate_rear", p + n * .008, "vehicle")
    for x in (.11, -.11):
        q, k = b.at(x, d.PLATE_R + .079, front_view, B)
        m.add("tailgate", "lamp_plate", *move(box((.040, .006, .012), .002, 1), q - k * .010))
    q, k = b.at(0.0, getattr(d, "MARK_R", .905), front_view, B)
    m.add("tailgate", "chrome", *move(emblem(.110), q - k * .0004, aim(k)))
    # third brake lamp under the spoiler
    r = b.run([(-.14, d.STOP_Y), (0, d.STOP_Y), (.14, d.STOP_Y)], front_view, B, .05)
    m.add("tailgate", "lamp_brake", *sweep(r, [(-.005, -.002), (-.0045, .0015), (.0045, .0015), (.005, -.002)], flip=run_flip(r)))
    # rear fog and reflector in the bumper
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("lamp_fog", plain(b, L["fog_rear"], -.002, .006, .0015))
    # exhaust
    x, y, z = d.EXHAUST
    tip = curve([(np.cos(a) * .046, np.sin(a) * .030) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .012, closed=True)[:-1]
    rows = [np.column_stack([x + tip[:, 0] * k, y + tip[:, 1] * k, np.full(len(tip), zz)]) for k, zz in ((.86, z + .10), (.86, z + .012), (.90, z + .001), (1.0, z), (1.03, z + .006), (1.03, z + .14), (1.0, z + .16))]
    part = loft(rows, caps=False, sharp=50)
    m.add("vehicle", "chrome", *part)
    m.add("vehicle", "plastic", *move(box((.076, .046, .004), .001, 1), (x, y, z + .095)))
    m.node("exhaust_1", (x, y, z))


def trim(b):
    m, L = b.model, b.L
    d = b.design
    # roof seams from the windscreen's corner to the tailgate
    r = b.run(d.ROOF_SEAM, plan_view, (0, 1, 0), .08)
    m.both("vehicle", "rubber", *sweep(r, [(-.0060, -.0006), (-.0048, .0010), (.0048, .0010), (.0060, -.0006)], "smooth", flip=False), other="vehicle")
    # aerial on the roof
    m.node("roof_unit", b.at(0.0, d.AERIAL, plan_view, (0, 1, 0))[0])
    base, n = b.at(0.0, d.AERIAL, plan_view, (0, 1, 0))
    rows = []
    for s in np.linspace(0, 1, 7):
        h = .058 * s ** .8
        long, back = .080 * (1 - s) ** .75 + .012, -.022 * s
        wide = .024 * (1 - s) ** .8 + .0025
        a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        rows.append(np.column_stack([wide * np.cos(a), np.full(14, h - .002), back + long * np.sin(a) * np.where(np.sin(a) > 0, 1.15, .8)]))
    m.add("roof_unit", "gloss_black", *move(loft(rows, sharp=70), base, aim((0, n[1], n[2]) if False else np.cross((1.0, 0, 0), n), n)))
    # side marker and the maker's plate stay off: Brazil needs none on a car this short


def mirrors(b):
    m, d = b.model, b.design
    z, y = d.MIRROR
    p, n = b.at(z, y)
    foot = p + [-.004, 0, 0]
    for s, nd in ((1, "mirror_l"), (-1, "mirror_r")):
        m.node(nd, foot * [s, 1, 1], "door_fl" if s > 0 else "door_fr")
    rows, low = [], []
    # sections from the inner end outward; u across, each a rounded D (front round, rear flat)
    for s in np.linspace(0, 1, 11):
        bulge = np.sqrt(max(0.0, 1 - abs(2 * s - .92) ** 3.2 / (1.0 if s < .5 else 1.35)))
        h, deep = .036 + .034 * bulge, .024 + .058 * bulge
        x = .042 + .205 * s
        zc = -.030 * s ** 1.6
        yc = .062 + .010 * s
        a = np.linspace(-np.pi / 2, np.pi / 2, 11)
        front = [(x, yc + h * np.sin(t) * (1 if np.sin(t) > 0 else .92), zc + deep * np.cos(t) ** .75 + .008) for t in a]
        rear = [(x, yc + h * k, zc + .000 - .004 * (1 - abs(k))) for k in (.93, .5, 0, -.5, -.86)]
        rows.append(front + rear)
    ring_ = np.array(rows).reshape(-1, 3)
    p0, n0, t0 = loft(rows, sharp=50)
    from scipy.spatial import cKDTree
    column = cKDTree(ring_).query(p0)[1] % len(rows[0])
    k = np.sort(column[t0], 1)
    span = np.where(k[:, 2] - k[:, 0] > 8, 99, k[:, 0])  # which band between two lines of the shell; 99 closes the ring underneath
    c = p0[t0].mean(1)
    glassy = (c[:, 2] < -.0290 * ((c[:, 0] - .042) / .205).clip(0, 1) ** 1.6 + .006) & (n0[t0].mean(1)[:, 2] < -.7)
    dark = (span < 3) | (span == 99) | (span >= 14) | glassy
    p0 = p0 + foot
    m.both("mirror_l", "paint", p0, n0, t0[~dark])
    m.both("mirror_l", "gloss_black", p0, n0, t0[dark])
    # arm
    arm = [(0, .000, .002), (.022, .010, .004), (.050, .028, .010), (.085, .040, .014)]
    m.both("mirror_l", "gloss_black", *move(sweep_line(curve(arm, .02), ring(1, 10) * [.024, .013], up=(0, 1, 0), sharp=70), foot))
    # the glass, a little toed in
    q = rounded(.158, .096, .030)
    face = slab(q, .0025, 0)
    turn = aim(unit((-.20, .02, -1.0)))
    m.both("mirror_l", "mirror", *move(face, foot + [.146, .066, -.0205], turn))
    # repeater along the outer front edge
    way = [(.118, .052, .075), (.165, .056, .066), (.205, .060, .046), (.232, .064, .016)]
    line = curve(way, .02) + foot
    part = sweep_line(line, ring(1, 6) * [.006, .0032], sharp=70)
    m.both("mirror_l", "lamp_turn_l", *part)
    m.pieces[-1]["material"] = "lamp_turn_r"


def wipers(b):
    m, d = b.model, b.design
    up = (0, 1, 0)
    for node, (pivot, way, reach) in d.WIPERS.items():
        at, axis = b.at(*pivot, plan_view, up)
        m.node(node, at)
        m.axes = getattr(m, "axes", {})
        m.axes[node] = axis
        r = b.run(way, plan_view, up, .04)[0]
        p, n, g, _ = r
        blade = [(p, n, g, False)]
        m.add(node, "rubber", *sweep(blade, [(-.0014, .0005), (-.0014, .012), (.0014, .012), (.0014, .0005)], flip=False))
        m.add(node, "gloss_black", *sweep(blade, [(-.005, .010), (-.0085, .014), (-.004, .021), (.004, .021), (.0085, .014), (.005, .010)], "smooth", flip=False))
        k = int(len(p) * reach)
        hold = p[k] + n[k] * .024
        elbow = at + axis * .030 + (hold - at) * .22
        m.add(node, "gloss_black", *sweep_line(np.array([at + axis * .022, elbow, (elbow + hold) / 2 + axis * .006, hold]), np.array([(-.009, -.003), (.009, -.003), (.007, .004), (-.007, .004)]), up=axis, sharp=40, scale=[1.25, 1.1, .85, .6]))
        m.add(node, "gloss_black", *rod(at - axis * .02, at + axis * .030, .0125, 14, .010, .002))
        m.add(node, "plastic", *move(box((.016, .010, .040), .003, 1), hold - n[k] * .002, aim(p[min(k + 1, len(p) - 1)] - p[k - 1], n[k])))
