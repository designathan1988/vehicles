"""What makes a pickup: the gap behind the cab, the cab's back window, the open bed, its drop gate, upright rear lamps and the step bumper."""
import numpy as np
from closures import G, flip, lining
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from model import FLIP
from outside_parts import FRONT, emblem, plain, plate, run_flip, two_sided
from panel import Relief, contour, sweep, tube
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, unit

UP, BACK = (0, 1, 0), (0, 0, -1)


def _both(b):
    return lambda mat, q: b.model.both("vehicle", mat, *q, other="vehicle")


def skins(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    both, out = _both(b), getattr(d, "CLAD_OUT", .003)
    cab, behind = Half((0, 0, -1), -d.SPLIT + .0085 * -1), Half((0, 0, 1), d.SPLIT - .0085)
    clean = Out(Grow(L["clad"], .0008))
    bump = Any(o("bumper_f_top"), Half((0, 0, 1), d.HUBS[0]), r=0)
    rest = [cab, o("hood"), Out(L["cowl"]), o("door_f"), o("door_r"), o("arch_f", 0), o("arch_r", 0), o("lamp_front", .0018), o("screen_f", .0015), o("screen_r", .0015), o("dlo", 0), bump, Out(L["sill"])]
    fender = All(*rest, Grow(L["fender"], -G), Half((0, 0, -1), -0.60))
    side = All(*rest, Any(Grow(Out(L["fender"]), -G), Half((0, 0, 1), 0.60), r=0))
    holes = [o(k, 0) for k in ("grille_slot", "intake", "vent")]
    front = All(i("bumper_f_top"), o("hood"), o("lamp_front", .0018), o("arch_f", 0), *holes, Out(L["lip_f"]), Half((0, 0, -1), -d.HUBS[0]))
    bed = All(behind, o("arch_r", 0), o("lamp_rear", .0018), Out(L["bed"]), o("bumper_r_top"), Out(L["sill"]))
    for field in (fender, front, side):
        both("paint", b.panel(All(field, clean)))
        both("plastic", plain(b, All(field, L["clad"]), out, .010, .002))
    both("plastic", plain(b, All(bed, L["clad"]), out, .010, .002))
    m.add("vehicle", "paint", *b.panel(All(bed, clean)))
    p, n, t = b.panel(All(bed, clean, o("fuel")))
    m.add("vehicle", "paint", p * FLIP, n * FLIP, t[:, ::-1])
    p, n, t = b.panel(i("fuel"))
    m.add("vehicle", "paint", p * FLIP, n * FLIP, t[:, ::-1])
    lip = All(L["lip_f"], o("arch_f", 0), Half((0, 0, -1), -d.HUBS[0]))
    for field in (lip, All(L["sill"], o("arch_f", 0), cab, Half((0, 0, 1), 1.30)), All(L["sill"], o("arch_r", 0), behind, o("bumper_r_top"))):
        both("plastic", plain(b, field, -.0005, .012))
    # the bottom of the gap
    both("plastic", plain(b, All(Grow(L["gap"], .006), Out(L["bed"])), -.050, 0))
    for sign, edge in ((-1, cab), (1, behind)):
        runs = contour(b.base, All(edge, Out(L["bed"])), most=.09, sag=.0006, keep=lambda p: np.abs(p[:, 2] - d.SPLIT) < .03)
        both("paint", sweep(runs, [(0, -.012), (0, -.052)]))


def glazing(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    both = _both(b)
    for name, mat in (("screen_f", "glass_front"), ("screen_r", "glass_side")):
        both(mat, plain(b, i(name, .0015), -.001, .005, .001))
        both("gloss_black", two_sided(lining(b.base, All(i(name, .003), Out(Grow(L[name], -.032))), .0056, hem=0, r=.001)))
    both("gloss_black", plain(b, All(Grow(L["dlo"], -.0006), o("door_f"), o("door_r")), -.0025, .006))
    both("plastic", plain(b, All(o("hood", -.030), o("screen_f", -.012), L["cowl"]), -.022, .02, .002))
    for x in np.arange(.05, .60, .055):
        p, n = b.at(x, float(np.interp(x, [0, .3, .5, .64], d.COWL_VENTS)), plan_view, UP)
        both("gloss_black", move(brick((.034, .002, .012), .0008), p - n * .0212, aim((0, 0, 1), n)))


def hood_and_gate(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    m.node("hood", (0, *d.HOOD_PIVOT))
    m.both("hood", "paint", *b.panel(All(i("hood"), FRONT), hem=.010, back=.014), other="hood")
    m.tag = "out.under_hood"
    ribs = [Relief(Line(outline(q), plan_view), [(-.030, -.016), (-.010, -.013), (.002, 0)]) for q in d.HOOD_POCKETS]
    m.both("hood", "paint", *lining(b.base, All(Grow(L["hood"], -.014), FRONT), .021, ribs, hem=.010, bend=.012, error=.0006, sag=.0004), other="hood")
    felt = Line(outline(d.HOOD_PAD), plan_view)
    m.both("hood", "plastic", *lining(b.base, All(felt, FRONT), .0225, [Relief(felt, [(-.05, .006), (-.012, .004), (0, 0)])], hem=.003), other="hood")
    runs = contour(b.base, All(Grow(L["hood"], G), FRONT), most=.09, sag=.0006)
    m.both("vehicle", "paint", *sweep(runs, [(0, -.013), (0, -.040), (-.004, -.044), (-.026, -.044), (-.030, -.048), (-.034, -.11)], flip=True), other="vehicle")
    m.both("vehicle", "rubber", *tube(runs, .006, -.018, -.038, 5), other="vehicle")
    # drop gate: hangs at its foot
    m.tag = "out.hood_and_gate"
    g = m.node("dropgate", (0, *d.GATE_PIVOT))
    w, z0, z1, y = d.BED
    add = lambda mat, q: m.add(g, mat, *q)
    face = All(i("tailgate"), Half((0, 0, 1), z1))
    m.both(g, "paint", *b.panel(face), other=g)
    runs = contour(b.base, Grow(face, 0), most=.09, sag=.0006)
    m.both(g, "paint", *sweep(runs, [(0, -.0140), (-.004, -.0165), (-.004, -.036)]), other=g)
    top = d.RAIL_Y - .012
    add("plastic", box((w * 2 - .016, top - y - .010, .018), .005, 1, (0, (top + y) / 2, z1 - .006)))
    for x in np.linspace(-.56, .56, 8):
        add("plastic", box((.070, top - y - .080, .010), .004, 1, (x, (top + y) / 2, z1 + .006)))
    add("plastic", box((w * 2 - .020, .010, .060), .004, 1, (0, top + .010, z1 - .032)))
    # handle in its cup, mark
    q, n = b.at(0, 1.205, front_view, BACK)
    turn = aim(n)
    add("gloss_black", move(slab(rounded(.230, .072, .022), .006, .002, 1), q - n * .002, turn))
    add("plastic", move(slab(rounded(.170, .030, .012), .014, .005, 2), q + n * .003 + [0, .006, 0], turn))
    q, n = b.at(0, d.MARK_R, front_view, BACK)
    add("chrome", move(emblem(.180), q - n * .0004, aim(n)))
    for s in (1, -1):  # hinges and the cables that hold it level
        add("metal", rod((s * (w - .030), y - .036, z1 - .042), (s * (w - .110), y - .036, z1 - .042), .012, 10))
        add("metal", brick((.012, .050, .030), .003, (s * (w - .020), top - .060, z1 - .002)))


def box_(b):
    """The bed inside: ribbed floor, liner walls, caps on the rails, rings."""
    m, L, d = b.model, b.L, b.design
    both = _both(b)
    w, z0, z1, y = d.BED
    top = d.RAIL_Y
    crest = lambda x, z: b.at(x, z, plan_view, UP)[0][1] - .006  # under the skin, which climbs towards the cab
    ribs = [(-w, 0.0)]
    for x in np.linspace(-w + .075, w - .075, 9):
        ribs += [(x - .032, 0), (x - .024, .012), (x + .024, .012), (x + .032, 0)]
    ribs += [(w, 0.0)]
    rows = [[(x, y + h, z) for x, h in ribs] for z in (z0, z1 - .010)]
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=20)
    m.add("vehicle", "plastic", *((p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1])))
    wall = [[(x, yy, z) for yy, x in ((y - .004, w), (y + .10, w), (y + .115, w + .012), (top - .150, w + .012), (top - .135, w), (max(top - .004, crest(w + .006, z)), w))] for z in (z0, z0 - .06, z0 - .14, z0 - .25, z0 - .5, z1 - .012)]
    p, n, t = loft(wall, closed_across=False, caps=False, sharp=20)
    both("plastic", (p, n, t) if n[:, 0].mean() < 0 else (p, -n, t[:, ::-1]))
    head = [[(x, (y - .004) * (1 - k) + crest(min(abs(x), w - .01), z0 + .004) * k, z0) for x in np.linspace(-w, w, 9)] for k in (0, .5, 1)]
    p, n, t = loft(head, closed_across=False, caps=False)
    m.add("vehicle", "plastic", *((p, n, t) if n[:, 2].mean() < 0 else (p, -n, t[:, ::-1])))
    # posts beside the gate
    runs = contour(b.base, All(Grow(L["tailgate"], G), Half((0, 0, 1), z1 + .004)), most=.09, sag=.0006, keep=lambda p: p[:, 1] < top - .004)
    both("paint", sweep(runs, [(0, -.012), (0, -.075)], flip=True))
    # caps along the rails and across the front
    r = b.run([(w + .040, z0 - .012), (w + .042, (z0 + z1) / 2), (w + .040, z1 + .020)], plan_view, UP, .12)
    both("plastic", sweep(r, [(-.046, -.012), (-.045, .004), (-.036, .009), (.030, .009), (.042, .004), (.046, -.006)], "smooth", flip=False))
    r = b.run([(0, z0 - .010), (w * .5, z0 - .010), (w - .012, z0 - .010)], plan_view, UP, .10)
    both("plastic", sweep(r, [(-.026, -.010), (-.025, .004), (-.018, .009), (.012, .009), (.020, .004), (.022, -.006)], "smooth", flip=False))
    for z in (z0 + .10, z1 + .16):
        both("chrome", pipe([(w - .002, y + .17, z - .030), (w - .028, y + .165, z - .026), (w - .040, y + .150, z), (w - .028, y + .165, z + .026), (w - .002, y + .17, z + .030)], .0050, 6, .02))


def behind_the_seats(b):
    """The cab's back wall and what carries the high seats."""
    m, d = b.model, b.design
    f = d.FLOOR
    wall = [[(x, y, z) for x in (-.80, -.40, 0, .40, .80)] for y, z in ((f - .02, -.780), (f + .30, -.815), (f + .62, -.845), (1.405, -.868))]
    p, n, t = loft(wall, closed_across=False, caps=False)
    m.add("vehicle", "carpet", *((p, n, t) if n[:, 2].mean() > 0 else (p, -n, t[:, ::-1])))
    back = [[(x, y, z) for x in (-.84, 0, .84)] for y, z in ((f - .06, -.880), (1.33, -.892))]
    p, n, t = loft(back, closed_across=False, caps=False)
    m.add("vehicle", "metal_dark", *((p, n, t) if n[:, 2].mean() < 0 else (p, -n, t[:, ::-1])))
    x, y, z = d.HIP_F
    for s in (1, -1):
        h = y - .180 - f
        m.add("vehicle", "plastic", *box((.400, h, .380), .030, 2, (s * x, f + h / 2, z + .100)))
        m.add("vehicle", "gloss_black", *box((.300, h * .45, .006), .003, 1, (s * x, f + h * .5, z + .293)))
    x, y, z = d.HIP_R
    h = y - .150 - f
    m.add("vehicle", "carpet", *box((1.180, h, .300), .030, 2, (0, f + h / 2, z + .120)))


def tail(b):
    m, L, i, d = b.model, b.L, b.inside, b.design
    both, belt = _both(b), b.belt
    lens = All(i("lamp_rear", .0018), Half((0, 0, 1), -1.0))
    both("glass_lamp", plain(b, lens, 0, .004, .0012))
    runs = contour(b.base, Grow(lens, -.003), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.002, -.026), (-.006, -.030)], flip=True))
    both("gloss_black", flip(lining(b.base, Grow(lens, -.0085), .030, hem=0, r=.001)))
    for mat, field, depth in d.tail_guides(belt):
        q = plain(b, All(field, Grow(lens, -.012), r=.002), -depth, .012, .0025)
        both(mat, q)
        if mat == "lamp_turn_l":
            m.pieces[-1]["material"] = "lamp_turn_r"
    r = b.run([(-.14, d.STOP_Y), (0, d.STOP_Y), (.14, d.STOP_Y)], front_view, BACK, .05)
    m.add("vehicle", "lamp_brake", *sweep(r, [(-.0065, -.002), (-.006, .0025), (.006, .0025), (.0065, -.002)], flip=run_flip(r)))
    x, y, z = d.EXHAUST
    tip = curve([(np.cos(a) * .040, np.sin(a) * .040) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .012, closed=True)[:-1]
    rows = [np.column_stack([x + tip[:, 0] * k, y + tip[:, 1] * k, np.full(len(tip), zz)]) for k, zz in ((.86, z + .10), (.86, z + .012), (.90, z + .001), (1.0, z), (1.03, z + .006), (1.03, z + .14), (1.0, z + .16))]
    m.add("vehicle", "metal", *loft(rows, caps=False, sharp=50))
    m.node("exhaust_1", (x, y, z))


def bumper(b):
    m, L, i, d = b.model, b.L, b.inside, b.design
    both, belt = _both(b), b.belt
    back = Half((0, 0, 1), -1.0)
    bar = All(i("bumper_r_top"), Out(L["diffuser"]), b.outside("arch_r", 0), Out(L["fog_rear"]), back)
    both("metal", plain(b, bar, .0085, .030, .006))
    both("lamp_fog", plain(b, L["fog_rear"], .006, .010, .0015))
    both("plastic", plain(b, All(L["diffuser"], back, b.outside("arch_r", 0)), -.012, .040, .002))
    q, n = b.at(0, .786, front_view, BACK)
    m.add("vehicle", "plastic", *box((1.30, .012, .060), .004, 1, (0, .799, q[2] + .024)))
    q, n = b.at(0, d.PLATE_R, front_view, BACK)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.470, .170, .018), .004, .001, 1), q + n * .0065, aim(n)))
    plate(m, "vehicle", q + n * .0045, n, (.40, .13))
    m.node("plate_rear", q + n * .012)
    for x in (.12, -.12):
        m.add("vehicle", "lamp_plate", *box((.066, .014, .016), .003, 1, (x, d.PLATE_R + .080, q[2] - .012)))
    m.add("vehicle", "metal_dark", *box((.090, .070, .200), .006, 1, (0, .520, q[2] + .075)))
    # steps under the doors
    for s in (1, -1):
        m.add("vehicle", "gloss_black", *pipe([(s * .800, .350, 1.130), (s * .868, .348, 1.060), (s * .870, .348, 0.10), (s * .868, .348, -.760), (s * .800, .350, -.830)], .030, 12, .06))
        for z in (.86, -.02, -.60):
            m.add("vehicle", "rubber", *box((.050, .008, .240), .003, 1, (s * .866, .378, z)))


def cab_floor(b):
    """Flat floor with a low tunnel, a footwell ahead of the doors, mats, sills and pedals close to the feet of someone who sits upright."""
    from cabin import stitch
    m, d = b.model, b.design
    both = _both(b)
    y, (z_arch, z_wall) = d.FLOOR, d.FOOTWELL
    back, wide = -.790, .820
    rows = []
    for z, yy, tunnel, out in ((z_wall + .020, .930, .960, .625), (z_wall, y + .180, y + .24, .625), (z_wall - .100, y + .020, y + .15, .625), (z_arch, y, y + .10, .590), (z_arch - .010, y, y + .10, wide), (.40, y, y + .09, wide), (-.20, y, y + .06, wide), (back, y, y + .05, wide)):
        rows.append([(0, max(tunnel, yy), z), (.095, max(tunnel, yy), z), (.125, max(tunnel - .02, yy), z), (.150, yy + .010, z), (.165, yy, z), (out - .03, yy, z), (out - .008, yy + .008, z), (out, yy + .03, z)])
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=55)
    both("carpet", (p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1]))
    way = [(wide, z_arch - .012), (wide - .040, z_arch + .004), (.640, z_arch + .010), (.596, z_arch + .040), (.588, z_arch + .110), (.588, z_wall + .010)]
    wall = [[(x, yy, z) for yy in (y - .01, y + .22, y + .45, 1.000)] for x, z in way]
    p, n, t = loft(wall, closed_across=False, caps=False, sharp=50)
    both("carpet", (p, n, t) if (n * [1, 0, 1]).sum(0) @ np.array([-1, 0, -1.0]) > 0 else (p, -n, t[:, ::-1]))
    for x0, x1, a, c in ((.180, .575, .720, 1.260), (.180, .640, -.180, .180)):
        q = outline([(x0, -c, .04), (x1, -c, .04), (x1, -a, .05), (x0, -a, .05)])
        both("mat", move(slab(q, .008, .004, 1), (0, y, 0), spin("x", -90)))
        r = outline([(x0 + .018, -c + .018, .03), (x1 - .018, -c + .018, .03), (x1 - .018, -a - .018, .04), (x0 + .018, -a - .018, .04)])
        line = np.column_stack([r[:, 0], np.full(len(r), y + .0082), -r[:, 1]])
        for s in (1, -1):
            stitch(m, "vehicle", np.concatenate([line, line[:1]]) * [s, 1, 1], UP, material="carpet")
    for a, c in ((.110, 1.130), (-.760, .010)):
        both("plastic", box((.080, .018, c - a), .006, 1, (wide, y + .006, (a + c) / 2)))
        both("chrome", brick((.042, .003, (c - a) * .5), .001, (wide + .004, y + .0158, (a + c) / 2)))
    x, _, z = d.HIP_F
    for px, w, h, yy, zz in ((x - .150, .052, .150, y + .120, z + .560), (x - .040, .085, .062, y + .150, z + .545)):
        turn = spin("x", 30)
        m.add("vehicle", "metal", *move(box((w, h, .008), .003, 1), (px, yy, zz), turn))
        for k in np.linspace(-.36, .36, 4 if h > .1 else 3):
            m.add("vehicle", "rubber", *move(brick((w * .82, .009, .005), .002), np.array((px, yy, zz)) + turn @ np.array([0, h * k, -.006]), turn))
        m.add("vehicle", "metal_dark", *rod((px, yy + .02, zz + .008), (px, yy + .330, zz + .240), .009, 6))
    m.add("vehicle", "rubber", *move(box((.075, .190, .020), .006, 1), (x + .165, y + .100, z + .640), spin("x", 40)))
