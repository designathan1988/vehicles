"""Under a van: wheel housings, floor, axles and the short engine bay."""
import numpy as np
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from panel import join
from skin import outline, unit
from under import coil


def dress(b):
    for step in (housings, pan, suspension, bay):
        b.model.tag = "under." + step.__name__
        step(b)


def out_of(b):
    m = b.model
    return (lambda mat, q: m.add("vehicle", mat, *q)), (lambda mat, q: m.both("vehicle", mat, *q, other="vehicle"))


def turn_to(part, way):
    """Faces an open sheet towards `way`."""
    p, n, t = part
    return (p, n, t) if (n @ np.array(way, float)).mean() > 0 else (p, -n, t[:, ::-1])


def housings(b):
    d = b.design
    _, both = out_of(b)
    for z, wall in ((d.HUBS[0], .690), (d.HUBS[1], .715)):
        prof = [(.06, wall), (.36, wall), (.405, wall + .012), (.424, wall + .045), (.424, .985), (.4085, 1.012)]
        both("plastic", move(lathe(prof, 22, 50, arc=204, start=78), (0, d.HUB_Y, z), spin("x", -180)))


def pan(b):
    d = b.design
    add, both = out_of(b)
    zf, zr = d.HUBS
    way = [(0, .300), (.24, .300), (.27, .262), (.36, .262), (.39, .300), (.62, .300), (.66, .268), (.92, .268), (.985, .300)]
    both("metal_dark", turn_to(loft([[(x, y, z) for x, y in way] for z in (zf - .42, .40, -.45, zr + .42)], closed_across=False, caps=False, sharp=40), (0, -1, 0)))
    both("plastic", turn_to(loft([[(x, y, z) for x in (0, .40, .70)] for z, y in ((2.44, .262), (2.05, .250), (zf - .42, .268))], closed_across=False, caps=False), (0, -1, 0)))
    both("metal_dark", turn_to(loft([[(x, y, z) for x in (0, .40, .72)] for z, y in ((zr + .42, .300), (zr + .20, .43), (zr - .30, .44), (-2.44, .330))], closed_across=False, caps=False), (0, -1, 0)))
    add("plastic", box((.95, .17, .56), .04, 1, (.10, .330, -.62)))  # tank
    add("metal", pipe([(-.30, .275, 1.10), (-.32, .270, .30), (-.40, .270, -.60), (-.52, .275, -1.02)], .030, 8, .25))
    add("metal", move(lathe([(0, .30), (.080, .29), (.095, .27), (.095, -.27), (.080, -.29), (0, -.30)], 16, 40), (-.42, .285, -.10), spin("y", 90), (1, .8, 1)))
    x, y, z = d.EXHAUST
    add("metal", pipe([(-.52, .275, -1.02), (-.56, .36, zr + .05), (-.58, .34, zr - .30), (x, y, z + .06)], .026, 8, .10))
    add("rubber", move(lathe([(.17, .10), (.32, .10), (.335, .07), (.335, -.07), (.32, -.10), (.17, -.10)], 20, 40), (.10, .345, -2.06), spin("z", 90)))  # spare wheel
    add("metal", move(lathe([(0, .02), (.16, .02), (.17, .09)], 18, 40), (.10, .345, -2.06), spin("z", -90)))


def suspension(b):
    d = b.design
    add, both = out_of(b)
    zf, zr = d.HUBS
    y = d.HUB_Y
    both("metal", rod((.715, y + .02, zf), (.665, .780, zf - .02), .027, 10))
    both("plastic", coil((.690, .560, zf - .01), (.664, .820, zf - .022), .066, .0080, 3.4))
    both("metal_dark", brick((.055, .200, .080), .012, (.742, y + .005, zf)))
    both("metal", rod((.700, y, zf), (.782, y, zf), .038, 12))
    both("metal_dark", loft([[(.330, .255 + dy, zf - .22 + dz) for dy, dz in ((-.014, -.03), (-.014, .03), (.014, .03), (.014, -.03))], [(.560, .235 + dy, zf - .09 + dz) for dy, dz in ((-.014, -.05), (-.014, .05), (.014, .05), (.014, -.05))], [(.740, .230 + dy, zf + dz) for dy, dz in ((-.014, -.028), (-.014, .028), (.014, .028), (.014, -.028))]], sharp=40))
    both("rubber", rod((.40, y - .01, zf), (.70, y, zf), .014, 8))
    # behind: rigid axle on leaf springs
    add("metal_dark", rod((-.72, y, zr), (.72, y, zr), .042, 12))
    both("metal", rod((.70, y, zr), (.785, y, zr), .040, 12))
    for k, (half, yy) in enumerate(((.62, .300), (.46, .288), (.30, .276))):
        both("metal_dark", sweep_line(curve([(.56, yy + .055, zr + half), (.56, yy, zr), (.56, yy + .055, zr - half)], .20), np.array([(-.032, -.005), (.032, -.005), (.032, .005), (-.032, .005)]), up=(0, 1, 0)))
    both("metal", rod((.48, .33, zr - .05), (.44, .60, zr - .22), .024, 8))


def bay(b):
    d = b.design
    add, both = out_of(b)
    zf = d.HUBS[0]
    wing = [[(xt, yt, z), (xt - .05, yt - .03, z), (xb, yt - .06, z), (xb - .01, .70, z), (xb - .02, .42, z)] for z, xt, yt, xb in ((2.30, .735, .895, .60), (2.18, .800, .975, .62), (2.02, .820, 1.020, .60), (1.90, .820, 1.050, .58), (1.83, .815, 1.065, .58))]
    both("paint", turn_to(loft(wing, closed_across=False, caps=False, sharp=40), (-1, 0, 0)))
    wall = [[(x, y, z) for x in (-.82, -.40, 0, .40, .82)] for y, z in ((.42, 1.80), (.90, 1.80), (1.06, 1.815), (1.135, 1.83))]
    add("metal_dark", turn_to(loft(wall, closed_across=False, caps=False, sharp=50), (0, 0, 1)))
    add("paint", box((1.02, .046, .060), .012, 1, (0, .955, 2.322)))
    add("metal", box((.070, .012, .040), .004, 1, (0, .982, 2.318)))
    add("metal_dark", box((1.00, .42, .030), .006, 1, (0, .70, 2.345)))
    add("plastic", box((.94, .40, .040), .012, 1, (0, .72, 2.305)))
    # engine across the car: block, cover, intake
    add("metal", box((.60, .40, .30), .02, 1, (-.08, .70, 2.06)))
    cover = outline([(-.270, -.125, .04), (.270, -.125, .04), (.270, .090, .03), (.150, .130, .05), (-.150, .130, .05), (-.270, .090, .03)])
    lay = spin("x", -90)
    add("plastic", move(slab(cover, .060, .014, 2), (-.08, .965, 2.045), lay))
    for x in (-.18, -.06, .06, .18):
        add("plastic", move(slab(rounded(.075, .130, .018), .009, .004, 1), (-.08 + x, 1.0225, 2.055), lay))
    from van_body import emblem
    add("chrome", move(emblem(.080), (-.08, 1.0245, 2.148), lay))
    add("lamp_turn_none", move(lathe([(0, .030), (.012, .030), (.022, .026), (.024, 0)], 12, 40), (.11, 1.020, 1.970), spin("z", 90)))
    for x in (-.28, -.14, 0, .14):
        add("metal", pipe([(x - .02, .90, 2.18), (x - .02, .87, 2.225), (x - .02, .80, 2.250)], .021, 7, .05))
    add("rubber", pipe([(-.405, .82, 2.16), (-.405, .70, 2.22), (-.405, .56, 2.10), (-.405, .60, 1.97), (-.405, .84, 2.00)], .010, 4, .07, closed=True, squash=2.2))
    # battery, filter box, bottles, fuses, hoses
    add("gloss_black", box((.245, .185, .175), .008, 1, (.440, .905, 2.190)))
    add("plastic", box((.255, .030, .185), .008, 1, (.440, .990, 2.190)))
    add("lamp_brake_none", box((.050, .024, .050), .006, 1, (.520, 1.014, 2.235)))
    add("plastic", box((.25, .19, .19), .025, 1, (.430, .955, 1.945)))
    add("plastic", box((.26, .035, .20), .012, 1, (.430, 1.050, 1.945)))
    line = curve([(.31, 1.00, 1.945), (.24, 1.035, 1.925), (.14, 1.02, 1.905), (.06, .96, 1.930)], .022)
    add("rubber", sweep_line(line, ring(.034, 10), scale=[1.0 if k % 2 else .90 for k in range(len(line))], sharp=70))
    add("bottle", box((.160, .165, .140), .030, 1, (-.500, .945, 1.950)))
    add("gloss_black", move(lathe([(0, .025), (.026, .025), (.030, .018), (.030, 0)], 14, 40), (-.500, 1.027, 1.950), spin("z", 90)))
    add("bottle", box((.100, .080, .110), .015, 1, (.300, 1.035, 1.865) if False else (.180, 1.050, 1.862)))
    add("gloss_black", move(lathe([(0, .020), (.024, .020), (.026, 0)], 12, 40), (.180, 1.088, 1.862), spin("z", 90)))
    add("plastic", box((.150, .090, .180), .010, 1, (-.500, .985, 2.180)))
    add("lamp_blue_none", move(lathe([(0, .018), (.024, .018), (.028, .010), (.028, 0)], 12, 40), (-.585, .965, 2.280), spin("z", 90)))
    add("rubber", pipe([(.27, .90, 2.29), (.20, .93, 2.23), (.12, .90, 2.18), (.08, .86, 2.14)], .020, 8, .05))
    add("rubber", pipe([(-.500, .87, 2.02), (-.46, .84, 2.12), (-.42, .82, 2.22), (-.40, .80, 2.30)], .013, 6, .06))
