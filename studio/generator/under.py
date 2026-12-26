"""Wheel housings, floor from below, suspension and the engine bay."""
import numpy as np
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from outside_parts import emblem
from panel import join
from skin import outline, unit


def dress(b):
    from fit import fitted
    for step in (housings, pan, suspension, bay):
        b.model.tag = "under." + step.__name__
        step(fitted(b, step.__name__))


def coil(at, top, r, wire, turns, per=11, sides=4):
    a, c = np.array(at, float), np.array(top, float)
    t = np.linspace(0, 1, int(turns * per) + 1)
    m = aim(c - a, (0, 0, 1))
    ang = 2 * np.pi * turns * t
    line = a + np.outer(t, c - a) + r * (np.outer(np.cos(ang), m[:, 0]) + np.outer(np.sin(ang), m[:, 1]))
    return sweep_line(line, ring(wire, sides), up=c - a, sharp=80)


def housings(b):
    m, d = b.model, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    for z, wall in zip(d.HUBS, getattr(d, "WELLS", (.545, .560))):
        prof = [(.06, wall), (.31, wall), (.352, wall + .012), (.372, wall + .045), (.372, .800), (.3640, .8280)]
        k = d.ARCH / .360
        prof = [(r * k, x * (getattr(d, "WIDE", 1.0) if x > .7 else 1.0)) for r, x in prof]
        p, n, t = lathe(prof, 22, 50, **dict(zip(("arc", "start"), getattr(d, "WELL_ARC", (204, 78)))))  # from below the front edge, over the top, to below the rear edge
        # lathe turns from +Y to +Z; the arc is centred on the top
        p, n, t = move((p, n, t), (0, d.HUB_Y, z), spin("x", -180))
        if getattr(d, "CLEAR_WELLS", 0):  # its rim stays inside the body where that narrows
            for k in np.where(p[:, 0] > .75)[0]:
                p[k, 0] = min(p[k, 0], b.at(p[k, 2], p[k, 1])[0][0] - .004)
        both("plastic", (p, n, t))


def pan(b):
    m, d = b.model, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    zf, zr = d.HUBS
    # flat floor with a tunnel and two long ribs, seen from below
    way = [(0, .250), (.105, .250), (.150, .178), (.300, .172), (.318, .160), (.395, .160), (.412, .172), (.700, .176), (.775, .205)]
    rows = [[(x, y + (0.0 if z < .9 else .015), z) for x, y in way] for z in (zf - .40, .40, -.20, zr + .40)]
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=40)
    if n[:, 1].mean() > 0:
        n, t = -n, t[:, ::-1]
    both("metal_dark", (p, n, t))
    shield = [[(x, .178 + (.02 if x > .5 else 0) + up, z) for x in (0, .30, .54)] for z, up in ((getattr(d, "NOSE_Z", 1.90), .010), (getattr(d, "NOSE_Z", 1.90) - .40, -.002), (zf - .40, .012))]
    p, n, t = loft(shield, closed_across=False, caps=False)
    both("plastic", (p, -n, t[:, ::-1]) if n[:, 1].mean() > 0 else (p, n, t))
    tail = [[(x, y, z) for x in (0, .30, .55, .70)] for y, z in ((.215, zr + .40), (.30, zr + .18), (.31, zr - .25), (.235, getattr(d, "TAIL_Z", -1.84)))]
    p, n, t = loft(tail, closed_across=False, caps=False)
    both("metal_dark", (p, -n, t[:, ::-1]) if n[:, 1].mean() > 0 else (p, n, t))
    m.add("vehicle", "plastic", *box((.90, .13, .42), .035, 1, (0, .245, zr + .52)))  # tank
    x, y, z = d.EXHAUST
    m.add("vehicle", "metal", *pipe([(0, .205, .75), (0, .205, 0), (0, .20, -.55), (-.10, .20, -.80), (-.40, .215, -.98)], .026, 8, .20))
    m.add("vehicle", "metal", *pipe([(-.44, .215, zr + .18), (-.44, .27, zr - .02), (-.40, .26, zr - .22)], .024, 8, .10))
    m.add("vehicle", "metal", *move(lathe([(0, .19), (.060, .185), (.075, .17), (.075, -.17), (.060, -.185), (0, -.19)], 16, 40), (-.24, .25, getattr(d, "TAIL_Z", -1.84) + .08), None, (1, .8, 1)))
    m.add("vehicle", "metal", *rod((-.40, y, z + .13), (x, y, z + .15), .022, 8))


def suspension(b):
    m, d = b.model, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    zf, zr = d.HUBS
    y = d.HUB_Y
    # front: strut, spring, knuckle, wishbone, track rod
    both("metal", rod((.600, y + .02, zf), (.545, .690, zf - .02), .024, 10))
    both("chrome", rod((.553, .600, zf - .017), (.535, .800, zf - .025), .010, 8))
    both("plastic", coil((.572, .505, zf - .01), (.541, .765, zf - .022), .062, .0072, 3.6))
    both("metal", lathe([(0, .012), (.074, .010), (.080, 0), (.050, -.004)], 16) if False else move(lathe([(0, .006), (.070, .004), (.078, -.004), (.030, -.010)], 16, 50), (.572, .505, zf - .01), aim(np.cross((0, 0, 1.0), unit((-.12, 1, 0))), unit((-.12, 1, 0))) @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.0]])))
    both("metal_dark", brick((.050, .190, .075), .012, (.630, y + .005, zf)))
    both("metal", rod((.590, y, zf), (.668, y, zf), .034, 12))
    both("metal_dark", loft([[(.250, .215 + dy, zf - .22 + dz) for dy, dz in ((-.012, -.03), (-.012, .03), (.012, .03), (.012, -.03))], [(.450, .205 + dy, zf - .09 + dz) for dy, dz in ((-.012, -.045), (-.012, .045), (.012, .045), (.012, -.045))], [(.628, .205 + dy, zf + dz) for dy, dz in ((-.012, -.025), (-.012, .025), (.012, .025), (.012, -.025))]], sharp=40))
    both("metal_dark", rod((.27, .205, zf + .10), (.62, .205, zf + .01), .016, 6))
    both("metal", rod((.30, .29, zf - .13), (.630, .29, zf - .125), .008, 6))
    both("rubber", lathe([(0, .30), (.018, .30), (.030, .32), (.022, .335), (.036, .352), (.028, .37), (.044, .39), (.044, .42), (0, .42)][::-1], 12, 60) if False else rod((.32, y - .01, zf), (.59, y, zf), .013, 8))
    # rear: beam, trailing arms, spring, damper
    m.add("vehicle", "metal_dark", *sweep_line([(-.56, .30, zr + .17), (.56, .30, zr + .17)], np.array([(-.045, -.03), (.045, -.03), (.03, .035), (-.03, .035)])))
    both("metal_dark", loft([[(.53 + dx, y0 + dy, z0) for dx, dy in ((-.025, -.03), (.025, -.03), (.025, .03), (-.025, .03))] for y0, z0 in ((.275, zr + .42), (.30, zr + .17), (y, zr - .03))], sharp=40))
    both("metal", rod((.545, y, zr), (.668, y, zr), .036, 12))
    both("plastic", coil((.46, .300, zr + .10), (.46, .520, zr + .10), .052, .0070, 3.2))
    both("metal", rod((.545, .29, zr - .09), (.535, .56, zr - .05), .021, 8))


def bay(b):
    m, d = b.model, b.design
    warp = getattr(d, "BAY_WARP", None)  # this bay was drawn for the small hatch: places along it and where they lie here, and how much wider it is
    if warp:
        def fit(q):
            p = np.array(q[0], float)
            p[:, 2] = np.interp(p[:, 2], *warp[0]) + np.where(p[:, 2] > warp[0][0][-1], p[:, 2] - warp[0][0][-1], 0)
            return (p * [warp[1], 1, 1], *q[1:])
    else:
        fit = lambda q: q
    add = lambda mat, q: m.add("vehicle", mat, *fit(q))
    both = lambda mat, q: m.both("vehicle", mat, *fit(q), other="vehicle")
    zf = 1.1775 if warp else d.HUBS[0]
    # painted inner wings with the strut towers, front panel, bulkhead
    wing = []
    for z, xt, yt, xb in ((1.84, .575, .745, .50), (1.60, .605, .800, .50), (1.36, .625, .842, .505), (1.20, .628, .862, .47), (1.125, .628, .872, .47)):
        wing.append([(xt, yt, z), (xt - .035, yt - .030, z), (xb + (.03 if abs(z - 1.18) > .1 else 0), yt - .055, z), (xb, .55, z), (xb - .01, .30, z)])
    p, n, t = loft(wing, closed_across=False, caps=False, sharp=40)
    both("paint", (p, n, t) if n[:, 0].mean() < 0 else (p, -n, t[:, ::-1]))
    both("metal", move(lathe([(0, .012), (.024, .012), (.030, .004), (.056, .003), (.060, -.004), (.062, -.02)], 18, 40), (.535, .8180, zf - .025), spin("z", 90)))
    for k in range(3):
        a = 2 * np.pi * k / 3 + .4
        both("metal", rod((.535 + .044 * np.cos(a), .818, zf - .025 + .044 * np.sin(a)), (.535 + .044 * np.cos(a), .834, zf - .025 + .044 * np.sin(a)), .0065, 6))
    low = .553 if getattr(d, "CLEAR_WELLS", 0) else .63  # beside the wheels the bulkhead ends at their housings
    wall = [[(x, y, z) for x in (-w, -.30, 0, .30, w)] for y, z, w in ((.30, 1.13, low), (.62, 1.13, low), (.78, 1.085, .63), (.885, 1.065, .63), (.905, .98, .63))]
    p, n, t = loft(wall, closed_across=False, caps=False, sharp=50)
    add("metal_dark", (p, n, t) if n[:, 2].mean() > 0 else (p, -n, t[:, ::-1]))
    clear = getattr(d, "CLEAR_WELLS", 0)
    if warp or clear:  # from the inner wings out to the opening, over the wheels
        rows = [[(xt - .004, yt - .003, z), (xt + .100, yt + .002, z)] for z, xt, yt in ((1.84, .575, .745), (1.60, .605, .800), (1.36, .625, .842), (1.20, .628, .862), (1.10, .628, .872))]
        p, n, t = loft(rows, closed_across=False, caps=False, sharp=50)
        both("paint", (p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1]))
    if warp or clear:  # closes the bulkhead up to the scuttle and out to the wings
        rows = ((.30, 1.122, low), (.69, 1.082, low), (.885, 1.060, .68), (.905, 1.020, .68), (.912, .97, .66)) if clear else ((.30, 1.122, .70), (.885, 1.060, .70), (.915, 1.020, .70), (.925, .97, .70))
        lid_ = [[(x, y, z) for x in (-w, -.35, 0, .35, w)] for y, z, w in rows]
        p, n, t = loft(lid_, closed_across=False, caps=False, sharp=50)
        add("metal_dark", (p, n, t) if n[:, 2].mean() > 0 else (p, -n, t[:, ::-1]))
    add("paint", box((.84, .045, .075), .012, 1, (0, .735, 1.838)))
    both("paint", box((.20, .040, .060), .010, 1, (.500, .732, 1.790)))
    add("metal", box((.070, .012, .050), .004, 1, (0, .762, 1.845)))
    add("metal", rod((-.018, .775, 1.835), (.018, .775, 1.835), .0045, 6))
    # radiator, fan and its shroud
    add("metal_dark", box((.84, .40, .030), .006, 1, (0, .505, 1.845)))
    add("plastic", box((.80, .36, .035), .012, 1, (0, .50, 1.800)))
    add("plastic", move(lathe([(.050, .02), (.050, -.012), (.170, -.012), (.178, .012)], 24, 40), (.13, .50, 1.775), spin("y", 90)))
    for k in range(7):
        blade = slab([(-.018, .045), (.022, .045), (.038, .165), (-.020, .165)], .003)
        add("plastic", move(blade, (.13, .50, 1.773), spin("z", 360 / 7 * k)))
    # engine: block, head, cover with the mark, intake, alternator and belt
    add("metal", box((.46, .32, .30), .02, 1, (-.10, .46, 1.46)))
    add("metal", box((.48, .10, .27), .015, 1, (-.10, .66, 1.45)))
    cover = outline([(-.255, -.150, .04), (.255, -.150, .04), (.255, .080, .03), (.140, .150, .05), (-.140, .150, .05), (-.255, .080, .03)])
    lay = spin("x", -90)
    add("plastic", move(slab(cover, .060, .014, 2), (-.10, .725, 1.455), lay))
    for x in (-.17, -.057, .057, .17):
        add("plastic", move(slab(rounded(.070, .150, .018), .010, .004, 1), (-.10 + x, .783, 1.475), lay))
    add("chrome", move(emblem(.105), (-.10, .7855, 1.590), lay @ spin("z", 0)))
    add("lamp_turn_none", move(lathe([(0, .030), (.012, .030), (.022, .026), (.024, 0)], 12, 40), (.10, .780, 1.36), spin("z", 90)))  # oil cap
    add("metal", pipe([(-.38, .70, 1.62), (-.35, .60, 1.68), (-.20, .56, 1.69), (-.02, .57, 1.69), (.13, .60, 1.67)], .021, 8, .07))
    for x in (-.28, -.16, -.04, .08):
        add("metal", pipe([(x, .665, 1.565), (x, .650, 1.625), (x, .590, 1.672)], .018, 7, .05))
    add("metal", move(lathe([(0, .055), (.052, .050), (.062, .03), (.062, -.045), (.040, -.055), (0, -.055)], 16, 40), (-.375, .52, 1.60)))
    add("rubber", pipe([(-.438, .575, 1.60), (-.438, .50, 1.665), (-.438, .35, 1.52), (-.438, .36, 1.36), (-.438, .60, 1.40)], .010, 4, .06, closed=True, squash=2.2))
    # gearbox, battery, filter box, bottles, fuse box, booster, hoses
    add("metal", box((.30, .24, .30), .05, 1, (.28, .42, 1.46)))
    add("gloss_black", box((.245, .185, .175), .008, 1, (.350, .665, 1.640)))
    add("plastic", box((.255, .030, .185), .008, 1, (.350, .748, 1.640)))
    add("lamp_brake_none", move(box((.050, .024, .050), .006, 1), (.430, .772, 1.690)))
    add("rubber", pipe([(.430, .775, 1.665), (.40, .795, 1.55), (.26, .770, 1.46), (.16, .74, 1.42)], .008, 6, .06))
    add("plastic", box((.23, .20, .24), .025, 1, (.330, .690, 1.350)))
    add("plastic", box((.24, .035, .25), .012, 1, (.330, .775, 1.350)))
    hose = [(.215, .735, 1.350), (.16, .775, 1.315), (.05, .765, 1.285), (-.03, .715, 1.300)]
    line = curve(hose, .022)
    add("rubber", sweep_line(line, ring(.034, 10), scale=[1.0 if k % 2 else .90 for k in range(len(line))], sharp=70))
    add("bottle", box((.145, .165, .125), .030, 1, (-.440, .705, 1.330)))
    add("gloss_black", move(lathe([(0, .025), (.026, .025), (.030, .018), (.030, 0)], 14, 40), (-.440, .787, 1.330), spin("z", 90)))
    add("bottle", box((.090, .075, .120), .015, 1, (.400, .790, 1.135)))
    add("gloss_black", move(lathe([(0, .020), (.024, .020), (.026, 0)], 12, 40), (.400, .827, 1.150), spin("z", 90)))
    add("gloss_black", move(lathe([(0, .06), (.09, .055), (.120, .02), (.120, -.02), (.09, -.05), (0, -.05)], 20, 40), (.400, .700, 1.150), spin("y", -90)))
    add("plastic", box((.150, .095, .210), .010, 1, (-.460, .760, 1.105)))
    add("lamp_blue_none", move(lathe([(0, .018), (.024, .018), (.028, .010), (.028, 0)], 12, 40), (-.500, .765, 1.720), spin("z", 90)))
    add("plastic", rod((-.500, .55, 1.720), (-.500, .765, 1.720), .017, 8))
    add("lamp_turn_none", move(pipe([(0, 0, 0), (0, .022, 0), (.012, .040, 0), (0, .058, 0), (-.012, .040, 0), (0, .022, 0)], .0028, 5, .02), (-.31, .735, 1.600)))
    add("rubber", pipe([(.27, .70, 1.795), (.20, .71, 1.72), (.13, .66, 1.64), (.10, .64, 1.58)], .019, 8, .05))
    add("rubber", pipe([(-.440, .64, 1.390), (-.40, .60, 1.50), (-.36, .58, 1.70), (-.34, .56, 1.79)], .012, 6, .06))
    add("metal", rod((.555, .780, 1.700), (.40, .772, 1.838), .0045, 5))
