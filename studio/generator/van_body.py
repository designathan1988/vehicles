"""The outside of a one-box van: a driver's and a kerb door, a sliding door on the kerb side, two leaves behind, a short hood."""
import numpy as np
from closures import G, door_edge, flip, hinge, jamb, latch, lining, striker
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from model import FLIP
from outside_parts import FRONT, handle, lamp_unit, plain, plate, run_flip, two_sided
from panel import Relief, contour, join, sweep, tube
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view, unit

REAR = Half((0, 0, 1), -1.9)
HALF = Half((-1, 0, 0), -.0022)  # each leaf ends just short of the middle


def dress(b):
    m = b.model
    m.axes = getattr(m, "axes", {})
    for name, step in (("skins", skins), ("doors", front_doors), ("doors", sliding_door), ("glazing", glazing), ("hood_and_gate", hood), ("hood_and_gate", leaves), ("nose", nose), ("tail", tail), ("trim", trim), ("mirrors", mirrors), ("wipers", wipers)):
        m.tag = "out." + name
        step(b)
    if b.design.SERVICE:
        import van_service
        van_service.outside(b)


def turned(part):
    p, n, t = part[:3]
    return p * FLIP, n * FLIP, t[:, ::-1]


def pressed(field, deep=.007, wide=.022, only=None, rows=(-1, -.68, -.34, 0)):
    """A pressed field: its floor `deep` metres in, its wall one smooth curve `wide` metres long."""
    def height(d):
        s = np.clip((d + wide) / wide, 0, 1)
        return -deep * (1 - s * s * (3 - 2 * s))
    def slope(d):
        s = np.clip((d + wide) / wide, 0, 1)
        return deep * 6 * s * (1 - s) / wide
    return Relief(field, [(d, height(d)) for d in np.array(rows) * wide], only, curve=(height, slope))


def skin_with(b, field, extra=(), **k):
    from panel import panel
    return panel(b.base, field, b.near(field) + list(extra), **{"bend": 0.040, "error": 0.0005, "back": 0, **k})


def emblem(size):
    """A jaguar's three marks: the sign of the invented maker Tiba."""
    k = size / 2
    return join([slab(np.array([(x - .20, -h * .75), (x + .06, -h * .95), (x + .24, h * .55), (x + .02, h)]) * k, .0040, .0012, 1) for x, h in ((-.62, .62), (0, .95), (.62, .62))])


def skins(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    arch = [o("arch_f", 0), o("arch_r", 0)]
    nose_low, tail_low = Any(o("bumper_f_top"), Half((0, 0, 1), 1.60), r=0), Any(o("bumper_r_top"), Half((0, 0, -1), 1.60), r=0)
    leaf = Out(All(L["leaf"], REAR, r=0))
    common = [o("hood"), Out(L["cowl"]), *arch, o("lamp_front", .0018), Grow(Out(All(L["lamp_rear"], leaf, r=0)), -.0018), o("screen_f", .0015), o("door_f"), nose_low, tail_low, Out(L["sill"]), Grow(leaf, -G)]
    m.both("vehicle", "paint", *skin_with(b, All(*common, Grow(L["fender"], -G), Half((0, 0, -1), -1.0), o("grille_slot", 0))), other="vehicle")
    side = All(*common, Any(Grow(Out(L["fender"]), -G), Half((0, 0, 1), 1.0), r=0))
    ribs = [pressed(q, .0065, .030, lambda p: (p[:, 1] > 2.0).astype(float), (-1, -.5, 0)) for q in L["roof_ribs"]]
    m.add("vehicle", "paint", *skin_with(b, All(side, o("fuel")), ribs + [pressed(L["blank_1"]), pressed(L["blank_2"])]))
    m.add("vehicle", "paint", *b.panel(i("fuel")))
    m.add("vehicle", "paint", *turned(skin_with(b, All(side, o("slide"), o("rail", 0)), ribs + [pressed(L["blank_2"])])))
    # dark cladding: bumpers and sills
    low_f = All(i("bumper_f_top"), arch[0], o("intake", 0), o("vent", 0), Half((0, 0, -1), -1.60))
    low_r = All(i("bumper_r_top"), arch[1], Grow(leaf, -G), Half((0, 0, 1), -1.60))
    sill = All(L["sill"], *arch, Half((0, 0, 1), 1.64), Half((0, 0, -1), 1.60))
    m.tag = "out.bumpers"
    for field, lift, hem in ((low_f, .0010, .022), (low_r, .0010, .022), (sill, -.0010, .030)):
        m.both("vehicle", "plastic", *plain(b, field, lift, hem, bend=.030, error=.0005), other="vehicle")
    m.tag = "out.skins"

    def strip(z0, z1, sides=(1, -1), node="vehicle", y=.640):
        """A rubbing strip along the side."""
        way = b.run([(z1, y), ((z0 + z1) / 2, y), (z0, y)], step=.10)
        part = sweep(way, [(-.046, -.002), (-.042, .0055), (-.030, .0082), (.030, .0082), (.042, .0055), (.046, -.002)], "smooth", flip=not run_flip(way))
        ends = [box((.010, .088, .006), .002, 1, b.at(z, y)[0] + b.at(z, y)[1] * .0036) for z in (z0 + .003, z1 - .003)]
        part = join([part, *ends])
        for s in sides:
            m.add(node if s > 0 or node == "vehicle" or node.endswith("_r") else node[:-1] + "r", "plastic", *(part if s > 0 else turned(part)))
    b.strip = strip
    strip(-1.130, .4650, (1,))
    strip(-1.130, -.8050, (-1,))
    strip(-2.330, -1.955)


def closing(b, field, node, only_right=False):
    """The folded edge and seal of a moving panel, and the frame it shuts against."""
    m = b.model
    put = (lambda n, mat, q: m.add(n, mat, *turned(q))) if only_right else (lambda n, mat, q: m.both(n, mat, *q, other="vehicle" if n == "vehicle" else None))
    tag, m.tag = m.tag, "out.edge"
    shell, seal = door_edge(b.base, field, None)
    put(node, "paint", shell), put(node, "rubber", seal)
    js, jr = jamb(b.base, field)
    put("vehicle", "paint", js), put("vehicle", "rubber", jr)
    m.tag = tag


def front_doors(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    hz, hy = d.HINGE["door_f"]
    pivot = b.at(hz - .004, hy)[0] + [-.012, 0, .004]
    axis = np.array(d.GLASS_AXIS)
    for s, k in ((1, "l"), (-1, "r")):
        m.node("door_f" + k, pivot * [s, 1, 1])
        m.node("glass_f" + k, [axis[0] * s, axis[1], pivot[2]], "door_f" + k)
    edge = Grow(L["pane_f"], .020)
    m.both("door_fl", "paint", *skin_with(b, All(i("door_f"), Grow(Out(edge), -.0004))))
    m.both("door_fl", "gloss_black", *plain(b, All(edge, o("pane_f", .0006)), -.0022, .008))
    closing(b, L["door_f"], "door_fl")
    m.both("glass_fl", "glass_side", *plain(b, i("pane_f", -.004), -.009, .004, .0006))
    runs = contour(b.base, L["pane_f"], most=.09, sag=.0006, keep=lambda p: p[:, 1] > 1.29)
    m.both("door_fl", "rubber", *sweep(runs, [(-.0015, -.050), (-.0015, -.0135), (0.0, -.0035)]))
    upper = All(Grow(L["door_f"], -.0355), o("pane_f", -.001), Half((0, -1, 0), -1.255))
    m.both("door_fl", "plastic", *lining(b.base, upper, .050, hem=.012, r=.002))
    way = b.run([(1.490, 1.250), (1.0, 1.250), (.530, 1.250)], step=.12)
    m.both("door_fl", "rubber", *sweep(way, [(-.006, -.004), (-.005, .0030), (.005, .0042), (.0125, .0010), (.0135, -.010)], "smooth", flip=not run_flip(way)))
    z, y = d.HANDLES[0]
    m.both("door_fl", "plastic", *handle(b, z, y))
    b.strip(.4950, 1.262, (1, -1), "door_fl")
    m.tag = "out.edge"
    for y in d.HINGE_Y:
        q, _ = b.at(hz - .004, y)
        m.both("vehicle", "metal", *hinge(q + [-.036, 0, .006], None, 1), other="vehicle")
    q, n = b.at(*d.LATCH)
    body, bite = latch(q + [-.030, 0, .012])
    m.both("door_fl", "metal", *body), m.both("door_fl", "gloss_black", *bite)
    m.both("vehicle", "metal", *move(striker((0, 0, 0)), q + [-.034, 0, -.016]), other="vehicle")
    m.tag = "out.doors"


def sliding_door(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    right = lambda node, mat, q: m.add(node, mat, *turned(q))
    pivot = b.at((d.SLIDE[0] + d.SLIDE[1]) / 2, 1.10)[0] * [-1, 1, 1]
    m.node("door_slide_r", pivot)
    m.node("glass_slide_r", pivot + [0, .52, 0], "door_slide_r")
    edge = Grow(L["pane_s"], .020)
    zh, yh = d.SLIDE_HANDLE
    from exterior import CUP_ROWS, cup_height, cup_slope
    cup = Line(outline([(zh - .075, yh - .030, .025), (zh + .055, yh - .030, .025), (zh + .055, yh + .022, .025), (zh - .075, yh + .022, .025)]), side_view)
    hollow = Relief(cup, [(q, cup_height(q)) for q in CUP_ROWS], curve=(cup_height, cup_slope))
    right("door_slide_r", "paint", skin_with(b, All(i("slide"), Grow(Out(edge), -.0004)), [hollow]))
    right("door_slide_r", "gloss_black", plain(b, All(edge, o("pane_s", .0006)), -.0022, .008))
    right("glass_slide_r", "glass_side", plain(b, i("pane_s", .0006), -.0030, .004, .0006))
    right("glass_slide_r", "gloss_black", two_sided(lining(b.base, All(i("pane_s", .003), Out(Grow(L["pane_s"], -.022))), .0078, hem=0, r=.001)))
    closing(b, L["slide"], "door_slide_r", True)
    right("door_slide_r", "plastic", handle(b, zh, yh))
    b.strip(-.7740, .4600, (-1,), "door_slide_r")
    # inner skin: a plain card with a grip
    card = All(Grow(L["slide"], -.0355), o("pane_s", -.004))
    field = Line(outline([(.40, .46, .08), (-.71, .46, .08), (-.71, 1.16, .08), (.40, 1.16, .08)]), side_view)
    right("door_slide_r", "trim_light", lining(b.base, card, .050, [pressed(field, .012, .030)], hem=.014, r=.003))
    line = [b.at(z, y)[0] - b.at(z, y)[1] * q for z, y, q in ((.33, .92, .046), (.33, .95, .085), (.33, 1.08, .085), (.33, 1.11, .046))]
    right("door_slide_r", "gloss_black", sweep_line(curve(line, .03), ring(.010, 7) * [.9, 1.4], up=(0, 0, 1), sharp=70))
    # the rail behind it, with its carriage
    runs = contour(b.base, L["rail"], most=.09, sag=.0006)
    right("vehicle", "gloss_black", sweep(runs, [(0, -.006), (-.001, -.034), (-.004, -.036)], flip=True))
    right("vehicle", "gloss_black", plain(b, Grow(L["rail"], -.001), -.034, 0))
    way = b.run([(-.86, 1.147), (-1.5, 1.147), (-2.235, 1.147)], step=.25)
    right("vehicle", "metal", sweep([(p - n * .028, n, s, c) for p, n, s, c in way], [(-.006, -.006), (-.006, .008), (.006, .008), (.006, -.006)], flip=not run_flip(way)))
    q, n = b.at(-.772, 1.147)
    right("door_slide_r", "metal", box((.030, .034, .085), .004, 1, q - n * .040 + [0, 0, -.018]))


def glazing(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    m.both("vehicle", "glass_front", *plain(b, i("screen_f", .0015), -.001, .005, .001), other="vehicle")
    band = All(i("screen_f", .003), Out(Grow(L["screen_f"], -.050)))
    m.both("vehicle", "gloss_black", *two_sided(lining(b.base, band, .0056, hem=0, r=.001)), other="vehicle")
    cowl = All(o("hood", -.030), o("screen_f", -.012), L["cowl"], o("door_f"))
    m.both("vehicle", "plastic", *plain(b, cowl, -.014, .02, .002), other="vehicle")
    for x in np.arange(.07, .62, .075):
        p, n = b.at(x, float(np.interp(x, [0, .45, .80], [1.905, 1.876, 1.760])), plan_view, (0, 1, 0))
        m.both("vehicle", "gloss_black", *move(brick((.050, .002, .016), .0008), p - n * .0125, aim((0, 0, 1), n)), other="vehicle")


def hood(b):
    m, L, i, d = b.model, b.L, b.inside, b.design
    m.node("hood", (0, *d.HOOD_PIVOT))
    m.both("hood", "paint", *b.panel(All(i("hood"), FRONT), hem=.010, back=.014), other="hood")
    m.tag = "out.under_hood"
    rib = [Relief(Line(outline(q), plan_view), [(-.030, -.012), (-.010, -.010), (.002, 0)]) for q in ([(.08, 2.29, .05), (.56, 2.23, .06), (.60, 2.12, .05), (.08, 2.15, .05)], [(.08, 2.10, .05), (.64, 2.07, .06), (.64, 1.93, .05), (.08, 1.98, .05)])]
    m.both("hood", "paint", *lining(b.base, All(Grow(L["hood"], -.014), FRONT), .021, rib, hem=.010, bend=.012, error=.0006, sag=.0004), other="hood")
    runs = contour(b.base, All(Grow(L["hood"], G), FRONT), most=.09, sag=.0006)
    m.both("vehicle", "paint", *sweep(runs, [(0, -.013), (0, -.040), (-.004, -.044), (-.026, -.044), (-.030, -.048), (-.034, -.11)], flip=True), other="vehicle")
    m.both("vehicle", "rubber", *tube(runs, .006, -.018, -.038, 5), other="vehicle")


def leaves(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    x, z = d.LEAF_PIVOT
    m.node("cargo_l", (x, 1.30, z)), m.node("cargo_r", (-x, 1.30, z))
    leaf = All(i("leaf"), REAR, HALF)
    edge = Grow(L["pane_l"], .020)
    only = lambda p: (p[:, 2] < 0).astype(float)
    low = pressed(Line(outline([(.090, .640, .05), (.800, .640, .05), (.800, 1.135, .05), (.090, 1.135, .05)]), front_view), .007, .022, only)
    both = lambda mat, q: m.both("cargo_l", mat, *q)
    both("paint", skin_with(b, All(leaf, Grow(Out(edge), -.0004)), [low]))
    both("gloss_black", plain(b, All(edge, o("pane_l", .0006), REAR), -.0022, .008))
    both("glass_side", plain(b, All(i("pane_l", .0006), REAR), -.0030, .004, .0006))
    both("gloss_black", two_sided(lining(b.base, All(i("pane_l", .003), Out(Grow(L["pane_l"], -.022)), REAR), .0078, hem=0, r=.001)))
    m.tag = "out.edge"
    runs = contour(b.base, Grow(All(L["leaf"], REAR, Half((-1, 0, 0), .0018)), -G), most=.09, sag=.0006)
    both("paint", sweep(runs, [(0, -.014), (-.004, -.0165), (-.004, -.029), (-.008, -.036), (-.036, -.036)]))
    runs = contour(b.base, All(Grow(L["leaf"], G), REAR), most=.09, sag=.0006)
    m.both("vehicle", "paint", *sweep(runs, [(0, -.0140), (0, -.045), (-.004, -.049), (-.024, -.049), (-.028, -.053), (-.030, -.085)], flip=True), other="vehicle")
    m.both("vehicle", "rubber", *tube(runs, .0070, -.0265, -.0475, 5), other="vehicle")
    m.tag = "out.hood_and_gate"
    card = All(Grow(L["leaf"], -.030), Half((-1, 0, 0), -.030), o("pane_l", -.004), REAR)
    both("trim_light", lining(b.base, card, .038, [pressed(Line(outline([(.10, .66, .05), (.79, .66, .05), (.79, 1.13, .05), (.10, 1.13, .05)]), front_view), .010, .026, only)], hem=.010, r=.003))
    # hinges, bolt, the grips
    B = (0, 0, -1)
    for y in (.74, 1.32, 1.92):
        q, n = b.at(.880, y, front_view, B)
        m.both("vehicle", "plastic", *rod(q + [.019, -.045, -.006], q + [.019, .045, -.006], .0085, 10), other="vehicle")
        both("plastic", box((.070, .060, .008), .003, 1, q + [-.022, 0, -.004]))
    q, n = b.at(.110, 1.200, front_view, B)
    m.add("cargo_l", "plastic", *move(slab(rounded(.150, .052, .014), .012, .004, 1), q - n * .002, aim(n)))
    m.add("cargo_l", "gloss_black", *move(box((.120, .030, .012), .005, 1), q + n * .016 + [0, -.004, 0], aim(n)))
    q = b.at(.055, .80, front_view, B)[0]
    both("metal", rod(q + [-.030, -.13, .046], q + [-.030, 1.25, .046], .007, 7))
    q, n = b.at(.16, 1.02, front_view, B)
    both("gloss_black", pipe([q - n * .034 + [0, -.10, 0], q - n * .070 + [0, -.07, 0], q - n * .070 + [0, .07, 0], q - n * .034 + [0, .10, 0]], .009, 7))


def nose(b):
    m, L, i, d = b.model, b.L, b.inside, b.design
    belt, F = b.belt, (0, 0, 1)
    both = lambda mat, part: m.both("vehicle", mat, *part, other="vehicle")
    prof = lambda w, h: [(-w, -h), (-w, 0), (-w * .5, h * .6), (w * .5, h * .6), (w, 0), (w, -h)]
    # lamp: lens, housing, light guides, projectors
    both("glass_lamp", plain(b, i("lamp_front", .0018), 0, .004, .0012))
    runs = contour(b.base, Grow(L["lamp_front"], -.003), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.003, -.034), (-.012, -.038), (-.014, -.070)], flip=True))
    both("gloss_black", flip(lining(b.base, Grow(L["lamp_front"], -.0155), .070, hem=0, r=.001)))
    for mat, way, w in (("lamp_drl", [(.590, .926), (.590, .832), (.630, .822), (.80, .8175), (1.000, .8130), (1.150, .8270)], .0052), ("lamp_turn_l", [(.640, .9240), (.80, .9240), (1.03, .9060), (1.185, .8800)], .0044)):
        r = b.run(way, belt, F, .02)
        part = sweep([(p - n * .020, n, s, c) for p, n, s, c in r], prof(w, .006), "smooth", flip=not run_flip(r))
        if mat == "lamp_turn_l":
            m.both("vehicle", mat, *part, other="vehicle")
            m.pieces[-1]["material"] = "lamp_turn_r"
            both("chrome", sweep([(p - n * .026, n, s, c) for p, n, s, c in r], [(-w - .003, .002), (-w - .001, -.001), (w + .001, -.001), (w + .003, .002)], flip=run_flip(r)))
        else:  # it turns a corner: both faces, so that no light looks away
            both(mat, two_sided(part))
    for mat, u, rad in (("lamp_low", .845, .036), ("lamp_high", .715, .034)):
        p, n = b.at(u, .871, belt, F)
        lens, ringed, bowl = lamp_unit(p - n * .052, rad, unit(n * [.35, 0, 1]))
        both(mat, lens), both("chrome", ringed), both("gloss_black", bowl)
    for u in (.965, 1.030, 1.090):  # reflector steps beside the projectors
        p, n = b.at(u, .862, belt, F)
        both("chrome", move(box((.034, .040, .010), .003, 1), p - n * .052, aim(unit(n * [.6, 0, 1]))))
    # the band between the lamps with the mark
    both("gloss_black", plain(b, L["grille_slot"], -.016, 0))
    runs = contour(b.base, L["grille_slot"], most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.001, -.0165)], flip=True))
    for y in (.838, .876, .914):
        r = b.run([(0.0, y), (.28, y), (.535, y)], belt, F, .06)
        both("gloss_black", sweep([(p - n * .012, n, s, c) for p, n, s, c in r], prof(.0075, .006), "smooth", flip=not run_flip(r)))
    r = b.run([(0.0, .9370), (.28, .9370), (.545, .9370)], belt, F, .06)
    both("chrome", sweep([(p - n * .010, n, s, c) for p, n, s, c in r], prof(.0030, .004), "smooth", flip=not run_flip(r)))
    p, n = b.at(0.0, .876, belt, F)
    m.add("vehicle", "gloss_black", *move(slab(rounded(.190, .100, .022), .012, .004, 2), p - n * .012, aim(n)))
    m.add("vehicle", "chrome", *move(emblem(.120), p + n * .0005, aim(n)))
    # lower intake, lamps' places in the bumper
    runs = contour(b.base, L["intake"], most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.006, -.012), (-.010, -.055)], flip=True))
    both("mesh", plain(b, Grow(L["intake"], -.008), -.052, 0))
    for y in np.linspace(.392, .534, 4):
        half = .640 - (y - .365) / .195 * .05 - .022
        r = b.run([(0.0, y), (half * .5, y), (half, y)], belt, F, .06)
        both("plastic", sweep([(p - n * .022, n, s, c) for p, n, s, c in r], [(-.0085, -.016), (-.0095, .002), (-.0060, .0072), (.0060, .0072), (.0080, .001), (.0050, -.016)], "smooth", flip=not run_flip(r)))
    runs = contour(b.base, L["vent"], most=.05, sag=.0005)
    both("plastic", sweep(runs, [(0, -.004), (-.006, -.012), (-.012, -.045)], flip=True))
    both("mesh", plain(b, Grow(L["vent"], -.010), -.043, 0))
    p, n = b.at(.865, .486, belt, F)
    lens, ringed, bowl = lamp_unit(p - n * .034, .038, unit(n * [.4, 0, 1]))
    both("bottle", lens), both("chrome", ringed), both("gloss_black", bowl)
    p, n = b.at(0.0, d.PLATE_F, belt, F)
    m.add("vehicle", "plastic", *box((.46, .165, .030), .008, 1, p + [0, 0, -.012]))
    plate(m, "vehicle", p + [0, 0, .004], (0, 0, 1), (.40, .13))
    m.node("plate_front", p + [0, 0, .010])
    lens = b.at(.845, .871, belt, F)[0]
    for s, nd in ((1, "light_low_l"), (-1, "light_low_r")):
        m.node(nd, lens * [s, 1, 1])


def tail(b):
    m, L, d = b.model, b.L, b.design
    belt, B = b.belt, (0, 0, -1)
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    lens = All(b.inside("lamp_rear", .0018), Grow(Out(All(L["leaf"], REAR, r=0)), -G - .0012), REAR)
    both("glass_lamp", plain(b, lens, 0, .004, .0012))
    runs = contour(b.base, Grow(lens, -.003), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.002, -.026), (-.006, -.029)], flip=True))
    both("gloss_black", flip(lining(b.base, Grow(lens, -.0085), .029, hem=0, r=.001)))
    box_ = lambda y0, y1: Line(outline([(5.0, y0), (7, y0), (7, y1), (5.0, y1)]), belt)
    for mat, y0, y1, deep in (("lamp_tail", 1.445, 1.545, .012), ("lamp_brake", 1.305, 1.430, .015), ("lamp_turn_l", 1.170, 1.290, .015), ("lamp_reverse", 1.075, 1.155, .015), ("lamp_fog", 1.000, 1.060, .015)):
        q = plain(b, All(box_(y0, y1), Grow(lens, -.012), r=.003), -deep, .012, .0025)
        if mat == "lamp_turn_l":
            m.both("vehicle", mat, *q, other="vehicle")
            m.pieces[-1]["material"] = "lamp_turn_r"
        else:
            both(mat, q)
    # step bumper with the plate
    zb = -2.5235
    prof = lambda q: ((.300, zb + q + .100), (.300, zb + q + .012), (.312, zb + q), (.500, zb + q), (.516, zb + q + .010), (.520, zb + q + .100))
    rows = [[(x, y, z) for y, z in prof(0)] for x in (0, .30, .62, .80)] + [[(.905, y, z) for y, z in prof(.028)]]
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=35)
    both("plastic", (p, n, t) if n[:, 2].mean() < 0 else (p, -n, t[:, ::-1]))
    for x in np.arange(.06, .80, .12):
        both("rubber", brick((.085, .004, .050), .0015, (x, .5205, zb + .050)))
    plate(m, "vehicle", (0, d.PLATE_R - .012, zb + .0050), B, (.40, .13))
    m.node("plate_rear", (0, d.PLATE_R - .012, zb - .004))
    for x in (.11, -.11):
        m.add("vehicle", "lamp_plate", *box((.040, .008, .014), .002, 1, (x, .5085, zb + .004)))
        m.add("vehicle", "gloss_black", *box((.056, .012, .020), .003, 1, (x, .5135, zb + .006)))
    both("lamp_brake_none", box((.150, .030, .006), .002, 1, (.62, .345, zb)))
    # third brake lamp over the leaves
    r = b.run([(-.16, 2.128), (0, 2.130), (.16, 2.128)], front_view, B, .05)
    m.add("vehicle", "gloss_black", *sweep(r, [(-.013, -.004), (-.011, .006), (.011, .006), (.013, -.004)], flip=run_flip(r)))
    m.add("vehicle", "lamp_brake", *sweep(r, [(-.006, .0050), (-.0055, .0085), (.0055, .0085), (.006, .0050)], flip=run_flip(r)))
    x, y, z = d.EXHAUST
    m.add("vehicle", "metal", *move(lathe([(.024, .20), (.027, .20), (.027, 0), (.024, -.001), (.023, .10)], 14, 40), (x, y, z), spin("y", -90)))
    m.node("exhaust_1", (x, y, z))


def trim(b):
    m, d = b.model, b.design
    r = b.run([(.805, .690), (.812, .30), (.812, -.60), (.812, -1.50), (.800, -2.380)], plan_view, (0, 1, 0), .10)
    m.both("vehicle", "rubber", *sweep(r, [(-.0085, -.0008), (-.0065, .0016), (.0065, .0016), (.0085, -.0008)], "smooth", flip=False), other="vehicle")
    top, n = b.at(0.0, d.AERIAL, plan_view, (0, 1, 0))
    m.node("roof_unit", top)
    if d.SERVICE != "ambulance":
        m.add("roof_unit", "rubber", *move(lathe([(0, .018), (.014, .017), (.022, .004), (.024, -.004)], 16, 50), top, spin("z", 90)))
        m.add("roof_unit", "gloss_black", *rod(top + [0, .010, 0], top + [0, .165, -.085], .0032, 7, .0018))


def mirrors(b):
    """Tall mirrors on two arms, a wide-angle glass under the main one."""
    m, d = b.model, b.design
    z, y = d.MIRROR
    foot = b.at(z, y - .06)[0] + [-.004, 0, 0]
    for s, nd in ((1, "mirror_l"), (-1, "mirror_r")):
        m.node(nd, foot * [s, 1, 1], "door_fl" if s > 0 else "door_fr")
    out = lambda mat, q: m.both("mirror_l", mat, *q)
    for y0, y1 in ((-.010, .045), (.085, .150)):
        line = curve([(0, y0, .004), (.040, (y0 + y1) / 2 - .004, .008), (.100, y1, .004)], .03)
        out("plastic", move(sweep_line(line, ring(1, 10) * [.020, .013], up=(0, 1, 0), sharp=70), foot))
    out("plastic", move(slab(rounded(.080, .200, .020), .010, .004, 1), foot + [.000, .065, .004], aim((1, 0, 0))))
    rows = []  # the shell: rounded sections from bottom to top
    for t in np.linspace(0, 1, 11):
        k = (1 - abs(2 * t - 1) ** 3.4) ** .5 if 0 < t < 1 else 0.0
        w, deep = .050 + .058 * k, .012 + .078 * k
        a = np.linspace(0, np.pi, 11)
        yy, lead = -.060 + .330 * t, .018 * np.sin(np.pi * t)
        rows.append([(.170 + w * np.cos(q), yy, .006 + lead + deep * np.sin(q) ** .72) for q in a] + [(.170 - w * u, yy, .000) for u in (.90, .45, 0, -.45, -.90)])
    out("plastic", move(loft(rows, sharp=50), foot))
    turn = aim(unit((-.16, .02, -1.0)))
    out("gloss_black", move(slab(rounded(.196, .292, .040), .010, .002, 1), foot + [.170, .105, .004], turn))
    out("mirror", move(slab(rounded(.170, .180, .026), .0020, 0), foot + [.169, .152, -.0062], turn))
    out("mirror", move(slab(rounded(.170, .072, .020), .0020, 0), foot + [.169, .010, -.0062], aim(unit((-.24, -.06, -1.0)))))
    line = curve([(.270, .020, .050), (.283, .075, .034), (.283, .140, .034)], .03) + foot
    m.both("mirror_l", "lamp_turn_l", *sweep_line(line - [.004, 0, 0], ring(1, 6) * [.0055, .006], sharp=70))
    m.pieces[-1]["material"] = "lamp_turn_r"


def wipers(b):
    m = b.model
    up = (0, 1, 0)
    for node, (pivot, way, reach) in b.design.WIPERS.items():
        at, axis = b.at(*pivot, plan_view, up)
        m.node(node, at)
        m.axes[node] = axis
        p, n, g, _ = b.run(way, plan_view, up, .05)[0]
        blade = [(p, n, g, False)]
        m.add(node, "rubber", *sweep(blade, [(-.0014, .0005), (-.0014, .012), (.0014, .012), (.0014, .0005)], flip=False))
        m.add(node, "gloss_black", *sweep(blade, [(-.006, .010), (-.0095, .014), (-.004, .022), (.004, .022), (.0095, .014), (.006, .010)], "smooth", flip=False))
        k = int(len(p) * reach)
        hold = p[k] + n[k] * .026
        elbow = at + axis * .034 + (hold - at) * .22
        m.add(node, "gloss_black", *sweep_line(np.array([at + axis * .024, elbow, (elbow + hold) / 2 + axis * .008, hold]), np.array([(-.010, -.0035), (.010, -.0035), (.008, .0045), (-.008, .0045)]), up=axis, sharp=40, scale=[1.25, 1.1, .85, .6]))
        m.add(node, "gloss_black", *rod(at - axis * .02, at + axis * .034, .0140, 14, .011, .002))
