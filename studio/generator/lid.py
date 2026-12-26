"""For cars with a boot: the lid, the rear window, the tail lamps across it, the boot."""
import numpy as np
from closures import G, flip, lining
from forms import aim, box, brick, curve, loft, move, pipe, rod, rounded, slab, spin
from outside_parts import emblem, plain, plate, run_flip, two_sided
from panel import Relief, contour, sweep, tube
from skin import All, Grow, Half, Line, Out, front_view, outline, plan_view

REAR = Half((0, 0, 1), -.9)


def lid(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    both = lambda node, mat, q: m.both(node, mat, *q, other=node)
    m.tag = "out.hood_and_gate"
    m.node("trunk", (0, *d.GATE_PIVOT))
    gate = All(i("tailgate"), REAR)
    both("trunk", "paint", b.panel(All(gate, o("lamp_rear", .0018))))
    runs = contour(b.base, Grow(gate, 0), most=.09, sag=.0006)
    both("trunk", "paint", sweep(runs, [(0, -.0140), (-.004, -.0165), (-.004, -.026), (-.008, -.030), (-.034, -.030)]))
    ribs = [Relief(Line(outline(q), plan_view), [(-.030, -.012), (-.010, -.010), (.002, 0)], lambda p: (p[:, 1] > .985).astype(float)) for q in getattr(d, "LID_POCKETS", ([(.09, -2.02, .05), (.52, -2.02, .06), (.52, -1.84, .06), (.09, -1.84, .05)],))]
    both("trunk", "plastic", lining(b.base, Grow(gate, -.030), .040, ribs, hem=.012, r=.003))
    runs = contour(b.base, All(Grow(L["tailgate"], G), REAR), most=.09, sag=.0006)
    both("vehicle", "paint", sweep(runs, [(0, -.0140), (0, -.042), (-.004, -.046), (-.024, -.046), (-.028, -.050), (-.030, -.075)], flip=True))
    both("vehicle", "rubber", tube(runs, .0070, -.0265, -.0425, 5))
    # two goose necks carry the lid
    y, z = d.GATE_PIVOT
    m.tag = "out.edge"
    both("trunk", "metal", pipe([(.545, y - .035, z - .060), (.545, y - .040, z + .010), (.545, y - .110, z + .060), (.545, y - .190, z + .020)], .009, 7, .03))
    both("vehicle", "metal", brick((.006, .070, .080), .002, (.557, y - .175, z + .030)))
    window(b)


def window(b):
    """A rear window that stays shut."""
    m, L, i = b.model, b.L, b.inside
    m.tag = "out.glazing"
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("glass_side", plain(b, i("screen_r", .0015), -.001, .005, .001))
    both("gloss_black", two_sided(lining(b.base, All(i("screen_r", .003), Out(Grow(L["screen_r"], -.034))), .0056, hem=0, r=.001)))


def tail(b, node="trunk"):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    belt, B, d = b.belt, (0, 0, -1), b.design
    g = d.tail_guides(belt)
    for nd, part in (("vehicle", o("tailgate")), (node, i("tailgate"))):
        both = lambda mat, q: m.both(nd, mat, *q, other=nd)
        lens = All(i("lamp_rear", .0018), part, REAR)
        both("glass_lamp", plain(b, lens, 0, .004, .0012))
        runs = contour(b.base, Grow(lens, -.003), most=.05, sag=.0005)
        both("gloss_black", sweep(runs, [(0, -.004), (-.002, -.024), (-.006, -.027)], flip=True))
        both("gloss_black", flip(lining(b.base, Grow(lens, -.0085), .027, hem=0, r=.001)))
        for mat, field, depth in g[nd]:
            both(mat, plain(b, All(field, Grow(lens, -.010), r=.002), -depth, .012, .0025))
            if mat == "lamp_turn_l":
                m.pieces[-1]["material"] = "lamp_turn_r"
    p, n = b.at(0.0, d.PLATE_R, front_view, B)
    p = p - n * .018
    plate(m, node, p, n, (.40, .13))
    m.node("plate_rear", p + n * .008, "vehicle")
    for x in (.11, -.11):
        q, k = b.at(x, d.PLATE_R + .079, front_view, B)
        m.add(node, "lamp_plate", *move(box((.040, .006, .012), .002, 1), q - k * .010))
    q, k = b.at(0.0, getattr(d, "MARK_R", .938), front_view, B)
    m.add(node, "chrome", *move(emblem(.110), q - k * .0004, aim(k)))
    r = b.run([(-.16, d.STOP_Y), (0, d.STOP_Y), (.16, d.STOP_Y)], front_view, B, .05)
    m.add(node, "lamp_brake", *sweep(r, [(-.004, -.002), (-.0035, .0015), (.0035, .0015), (.004, -.002)], flip=run_flip(r)))
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("lamp_fog", plain(b, L["fog_rear"], -.002, .006, .0015))
    x, y, z = d.EXHAUST
    tip = curve([(np.cos(a) * .052, np.sin(a) * .030) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .012, closed=True)[:-1]
    for s in ((1, -1) if getattr(d, "TWO_TIPS", True) else (1,)):
        rows = [np.column_stack([x * s + tip[:, 0] * k, y + tip[:, 1] * k, np.full(len(tip), zz)]) for k, zz in ((.86, z + .10), (.86, z + .012), (.90, z + .001), (1.0, z), (1.03, z + .006), (1.03, z + .14), (1.0, z + .16))]
        m.add("vehicle", "chrome", *loft(rows, caps=False, sharp=50))
        m.add("vehicle", "plastic", *move(box((.084, .046, .004), .001, 1), (x * s, y, z + .095)))
    m.node("exhaust_1", (x, y, z))


def boot(b):
    """Floor, sides, the back of the bench, the shelf under the window, catch and lamp."""
    m, d = b.model, b.design
    add = lambda mat, q: m.add("vehicle", mat, *q)
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    y, z0, z1 = d.BAY
    add("carpet", box((1.10, .022, z0 - z1), .006, 1, (0, y - .011, (z0 + z1) / 2)))
    side = [[(x, yy, z) for yy, x in ((y - .02, x0), (y + .06, x0 + .002), (.74, x0 + .012), (.895, x0 + .030), (.915, .665))] for z, x0 in ((z0 + .04, .540), (-1.40, .535), (-1.80, .545), (z1 + .048, .540))]
    p, n, t = loft(side, closed_across=False, caps=False, sharp=50)
    both("carpet", (p, n, t) if n[:, 0].mean() < 0 else (p, -n, t[:, ::-1]))
    q = [(x_, yy, z1 + .050) for x_, yy in ((.530, y - .02), (.662, y - .02), (.662, .800), (.560, .800))]  # between the side and the opening
    both("plastic", (np.array(q), np.tile([0, 0, -1.0], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]])))
    # behind the bench, then the shelf from the backrest to the window
    wall = [[(x, yy, z) for x in (-.60, .60)] for yy, z in ((y - .02, z0 + .03), (.75, z0 + .01), (.925, z0 - .02))]
    p, n, t = loft(wall, closed_across=False, caps=False)
    add("carpet", (p, n, t)), add("carpet", (p, -n, t[:, ::-1]))
    under_bench(b)
    ends = [(.60, -.905, .955), (.60, -1.25, .952), (.585, -1.56, .955), (.45, -1.690, .957)]
    rows = [[(-x, yy, z), (-x * .5, yy + .004, z - .010), (0, yy + .005, z - .014), (x * .5, yy + .004, z - .010), (x, yy, z)] for x, z, yy in ends]
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=50)
    n, t = (n, t) if n[:, 1].mean() > 0 else (-n, t[:, ::-1])
    add("carpet", (p, n, t)), add("carpet", (p - [0, .014, 0], -n, t[:, ::-1]))
    q = [(x_, yy, zz) for x_, yy, zz in ((-.64, .934, -1.704), (.64, .934, -1.704), (.64, 1.016, -1.736), (-.64, 1.016, -1.736))]
    add("plastic", (np.array(q), np.tile([0, -.5, -.86], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]])))
    for x in (.34, -.34):
        add("mesh", move(slab(rounded(.20, .13, .03), .003, .001, 1), (x, .961, -1.18), spin("x", -90)))
    # lip of the opening, catch, rings, lamp
    add("plastic", box((1.04, .070, .050), .012, 1, (0, .668, z1 - .015)))
    add("plastic", box((1.04, .160, .016), .006, 1, (0, .590, z1 + .006)))
    add("metal", rod((-.018, .722, z1 - .012), (.018, .722, z1 - .012), .0045, 6))
    add("metal", brick((.060, .012, .030), .002, (0, .708, z1 - .012)))
    for z in (z0 - .10, z1 + .12):
        both("chrome", pipe([(.480, y + .002, z - .018), (.480, y + .026, z - .014), (.480, y + .030, z), (.480, y + .026, z + .014), (.480, y + .002, z + .018)], .0032, 5, .02))
    add("lamp_cabin", brick((.006, .026, .062), .002, (.548, .82, -1.75)))


def under_bench(b, floor=.784, side=.790, back=(-.330, -.370), riser=False):
    """The floor steps up under the rear bench and runs on to the back."""
    m, d = b.model, b.design
    z, y = d.HIP_R[2] + .155, d.FLOOR
    rows = [[(x, yy, zz) for x in (-floor, floor)] for yy, zz in ((y - .010, z + .010), (y + .110, z - .010), (y + .125, z - .030), (y + .125, z - .52))]
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=40)
    m.add("vehicle", "carpet", *((p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1])))
    if riser:  # the side of the step, over the sill
        r = np.array([(floor, y - .010, z - .005), (floor, y + .125, z - .030), (floor, y + .125, z - .52), (floor, y - .010, z - .52)])
        m.both("vehicle", "carpet", r, np.tile([1.0, 0, 0], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]]), other="vehicle")
    # beside the backrest, up to the shelf: closes the way to the load space
    z0, z1 = d.HIP_R[2] + back[0], d.HIP_R[2] + back[1]
    q = np.array([(.500, y + .10, z0), (side, y + .10, z0), (side, .930, z1), (.500, .930, z1)], float)
    c, f = np.tile([0, .06, 1.0], (4, 1)) / np.hypot(.06, 1), np.array([[0, 1, 2], [0, 2, 3]])
    m.both("vehicle", "carpet", q, c, f, other="vehicle")
    m.both("vehicle", "carpet", q - [0, 0, .004], -c, f[:, ::-1], other="vehicle")
