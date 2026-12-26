"""What the high cars add: cladding, a big upright grille, square lamps, roof rails."""
import numpy as np
from closures import G, flip, lining
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, slab, sweep_line
from model import FLIP
from outside_parts import FRONT, REAR, emblem, lamp_unit, plain, plate, run_flip
from panel import contour, sweep
from skin import All, Any, Grow, Half, Out, plan_view, unit


def skins(b):
    """As on the first car, with everything inside L["clad"] in plastic."""
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    arch = [o("arch_f", 0), o("arch_r", 0)]
    lamps = [o("lamp_front", .0018), o("lamp_rear", .0018)]
    ahead, behind = d.HUBS[0], -d.HUBS[1]
    bumpers = [Any(o("bumper_f_top"), Half((0, 0, 1), ahead), r=0), Any(o("bumper_r_top"), Half((0, 0, -1), behind), r=0)]
    rest = [o("hood"), Out(L["cowl"]), o("door_f"), o("door_r"), *arch, *lamps, o("screen_f", .0015), o("tailgate"), o("dlo", 0), *bumpers, Out(L["sill"])]
    fender = All(*rest, Grow(L["fender"], -G), Half((0, 0, -1), -0.60))
    side = All(*rest, Any(Grow(Out(L["fender"]), -G), Half((0, 0, 1), 0.60), r=0))
    holes = [o(k, 0) for k in ("grille_slot", "intake", "vent")]
    bump_f = All(i("bumper_f_top"), o("hood"), lamps[0], arch[0], *holes, Out(L["lip_f"]), Half((0, 0, -1), -1.0))
    bump_r = All(i("bumper_r_top"), o("tailgate"), lamps[1], arch[1], Out(L["diffuser"]), o("fog_rear", 0), Half((0, 0, 1), -1.0))
    clean = Out(Grow(L["clad"], .0008))
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    for field in (fender, bump_f, bump_r):
        both("paint", b.panel(All(field, clean)))
        both("plastic", plain(b, All(field, L["clad"]), getattr(d, "CLAD_OUT", .003), .010, .002))
    m.add("vehicle", "paint", *b.panel(All(side, clean)))
    both("plastic", plain(b, All(side, L["clad"]), getattr(d, "CLAD_OUT", .003), .010, .002))
    p, n, t = b.panel(All(side, clean, o("fuel")))
    m.add("vehicle", "paint", p * FLIP, n * FLIP, t[:, ::-1])
    p, n, t = b.panel(i("fuel"))
    m.add("vehicle", "paint", p * FLIP, n * FLIP, t[:, ::-1])
    lip = All(L["lip_f"], arch[0], Half((0, 0, -1), -1.0))
    diff = All(L["diffuser"], arch[1], Half((0, 0, 1), -1.0))
    sill = All(L["sill"], *arch, Half((0, 0, 1), 1.0), Half((0, 0, -1), 1.0))
    for field in (lip, diff, sill):
        both("plastic", plain(b, field, -.0005, .012))


def nose(b):
    m, L, i, d = b.model, b.L, b.inside, b.design
    belt, F = b.belt, (0, 0, 1)
    both = lambda mat, part: m.both("vehicle", mat, *part, other="vehicle")
    prof = lambda w, h: [(-w, -h), (-w, 0), (-w * .5, h * .6), (w * .5, h * .6), (w, 0), (w, -h)]
    # lamp
    both("glass_lamp", plain(b, i("lamp_front", .0018), 0, .004, .0012))
    runs = contour(b.base, Grow(L["lamp_front"], -.003), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.003, -.030), (-.010, -.034), (-.012, -.066)], flip=True))
    both("gloss_black", flip(lining(b.base, Grow(L["lamp_front"], -.0135), .066, hem=0, r=.001)))
    g = d.lamp_guides(belt)
    for mat, way, w in (("lamp_drl", g["drl"], .0052), ("lamp_turn_l", g["turn"], .0034)):
        for part_of in (way if isinstance(way[0], list) else [way]):
            r = b.run(part_of, belt, F, .02)
            part = sweep([(p - n * .020, n, s, c) for p, n, s, c in r], prof(w, .006), "smooth", flip=not run_flip(r))
            both(mat, part)
            if mat == "lamp_turn_l":
                m.pieces[-1]["material"] = "lamp_turn_r"
            both("chrome", sweep([(p - n * .026, n, s, c) for p, n, s, c in r], [(-w - .003, .002), (-w - .001, -.001), (w + .001, -.001), (w + .003, .002)], flip=run_flip(r)))
    for mat, (u, y), rad in (("lamp_low", g["low"], .0270), ("lamp_high", g["high"], .0250)):
        p, n = b.at(u, y, belt, F)
        lens, ringed, bowl = lamp_unit(p - n * .046, rad, unit(n * [.25, 0, 1]))
        both(mat, lens), both("chrome", ringed), both("gloss_black", bowl)
    # grille: frame, mesh, heavy bars, the mark
    slot = L["grille_slot"]
    runs = contour(b.base, Grow(slot, 0), most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.004, -.006), (-.014, -.006), (-.020, -.014), (-.024, -.060)], flip=True))
    both("mesh", plain(b, Grow(slot, -.020), -.058, 0))
    for y, half, mat in d.GRILLE_BARS:
        r = b.run([(0.0, y), (half * .5, y), (half, y)], belt, F, .05)
        both("gloss_black", sweep([(p - n * .020, n, s, c) for p, n, s, c in r], [(-.0115, -.022), (-.0130, .001), (-.0090, .0070), (.0090, .0070), (.0125, .001), (.0095, -.022)], "smooth", flip=not run_flip(r)))
        if mat:
            both(mat, sweep([(p - n * .0128, n, s, c) for p, n, s, c in r], prof(.0022, .0024), "smooth", flip=not run_flip(r)))
    y = d.MARK_F
    p, n = b.at(0.0, y, belt, F)
    turn = aim(n) @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])
    m.add("vehicle", "gloss_black", *move(lathe([(0, .0), (.050, -.002), (.056, -.008), (.056, -.030)], 36, 50), p + [0, 0, .001], turn))
    m.add("vehicle", "chrome", *move(getattr(d, "emblem", emblem)(.140), p + [0, 0, .0010], aim(n)))
    # lower intake and its blades
    runs = contour(b.base, Grow(L["intake"], 0), most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(.0, -.006), (-.006, -.010), (-.010, -.085)], flip=True))
    both("mesh", plain(b, Grow(L["intake"], -.008), -.052, 0))
    for y, half in d.INTAKE_BARS:
        r = b.run([(0.0, y), (half * .5, y), (half, y)], belt, F, .05)
        both("gloss_black", sweep([(p - n * .018, n, s, c) for p, n, s, c in r], [(-.0065, -.016), (-.0075, .002), (-.0045, .0062), (.0045, .0062), (.0060, .001), (.0035, -.016)], "smooth", flip=not run_flip(r)))
    # pods at the corners with the fog lamps
    runs = contour(b.base, Grow(L["vent"], 0), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.006), (-.006, -.012), (-.012, -.050)], flip=True))
    both("gloss_black", plain(b, Grow(L["vent"], -.010), -.048, 0))
    for u, y in d.fogs(belt):
        p, n = b.at(u, y, belt, F)
        lens, ringed, bowl = lamp_unit(p - n * .036, .0300, unit(n * [.25, 0, 1]))
        both("lamp_position", lens), both("chrome", ringed), both("gloss_black", bowl)
    # skid plate under the nose
    r = b.run([(0.0, d.SKID), (.25, d.SKID), (.42, d.SKID + .012)], belt, F, .05)
    both("metal", sweep([(p, n, s, c) for p, n, s, c in r], [(-.034, -.012), (-.032, .003), (-.020, .008), (.024, .008), (.034, .003), (.036, -.010)], "smooth", flip=not run_flip(r)))
    p, n = b.at(0.0, d.PLATE_F, belt, F)
    plate(m, "vehicle", p + [0, 0, .004], (0, 0, 1), (.40, .13))
    m.node("plate_front", p + [0, 0, .010])
    lens = b.at(*g["low"], belt, F)[0]
    for s, nd in ((1, "light_low_l"), (-1, "light_low_r")):
        m.node(nd, lens * [s, 1, 1])


def rails(b):
    """Two bars along the roof on three feet each."""
    m, d = b.model, b.design
    way = [b.at(x, z, plan_view, (0, 1, 0)) for x, z in curve(d.RAILS, .10)]
    foot = np.array([p for p, _ in way])
    line = foot + [0, d.RAIL_UP, 0]
    k = np.linspace(0, 1, len(line))
    line[:, 1] -= (d.RAIL_UP - .006) * np.clip(np.maximum((.07 - k) / .07, (k - .93) / .07), 0, 1) ** 1.6
    section = np.array([(-.012, -.006), (-.013, .002), (-.007, .0085), (.007, .0085), (.013, .002), (.012, -.006)])
    m.both("vehicle", "gloss_black", *sweep_line(line, section, up=(0, 1, 0), sharp=60), other="vehicle")
    for at in (.10, .50, .90):
        j = int(at * (len(line) - 1))
        h = line[j, 1] - foot[j, 1]
        m.both("vehicle", "gloss_black", *box((.018, h + .006, .080), .004, 1, (foot[j] + line[j]) / 2), other="vehicle")


def load_bay(b):
    """Carpeted floor and sides that lean with the tail, roller cover, sill, catch, rings and lamp."""
    m, d = b.model, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    y, z0, z1 = d.BAY
    x, ledge = d.BAY_SIDE
    top, s0, s1 = d.SHELF
    m.add("vehicle", "carpet", *box((x * 2 + .02, .022, z0 - z1), .006, 1, (0, y - .011, (z0 + z1) / 2)))
    lean = lambda yy, z: z + (.115 if z < z1 + .10 else 0) * max(0, (yy - y) / (top - y)) ** 1.3
    side = [[(xx, yy, lean(yy, z)) for yy, xx in ((y - .02, x), (y + .06, x + .002), (top - .13, x + .016), (top - .010, x + .045), (top, x + ledge))] for z in (z0 + .06, (z0 + z1) / 2, z1 + .30, z1 + .03)]
    p, n, t = loft(side, closed_across=False, caps=False, sharp=50)
    both("carpet", (p, n, t) if n[:, 0].mean() < 0 else (p, -n, t[:, ::-1]))
    m.add("vehicle", "plastic", *box((x * 2 + .06, .058, .072), .020, 2, (0, top + .004, s0)))  # the cover's roll
    m.add("vehicle", "carpet", *box((x * 2 + .02, .008, s0 - s1), .003, 1, (0, top + .010, (s0 + s1) / 2)))
    m.add("vehicle", "plastic", *box((x * 2 + .04, .022, .030), .007, 1, (0, top + .010, s1)))
    m.add("vehicle", "gloss_black", *box((.16, .012, .022), .004, 1, (0, top + .022, s1 + .006)))
    m.add("vehicle", "plastic", *box((x * 1.86, .060, .055), .012, 1, (0, y + .015, z1 - .022)))
    m.add("vehicle", "metal", *rod((-.018, y + .062, z1 - .018), (.018, y + .062, z1 - .018), .0045, 6))
    m.add("vehicle", "metal", *brick((.060, .012, .030), .002, (0, y + .050, z1 - .018)))
    for z in (z0 - .12, z1 + .11):
        both("chrome", pipe([(x - .06, y + .002, z - .018), (x - .06, y + .026, z - .014), (x - .06, y + .030, z), (x - .06, y + .026, z + .014), (x - .06, y + .002, z + .018)], .0032, 5, .02))
    m.add("vehicle", "lamp_cabin", *brick((.006, .026, .062), .002, (x + .008, top - .10, z1 + .36)))
