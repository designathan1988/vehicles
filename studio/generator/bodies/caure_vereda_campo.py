"""Cauré Vereda Campo: the wagon. The sedan's front, a long roof with rails, an upright gate with lamps of its own."""
import numpy as np
from bodies import _vereda as V
from bodies import caure_lume as H
from bodies._vereda import *

BACK = ([-1.95, -1.870, -1.545, -1.240, -.850, -.420, -.020, .4], [-2.27, -2.190, -1.850, -1.460, -.950, -.360, .030, .45])  # the small car's rear half on this one
far = lambda z: np.interp(z, *BACK)


def cage():
    lines = V.stations([])
    drop = [.018, .018, .018, .018, .018, .016, .012, .010]
    for j in range(8):
        t = V.TOP[j][8:].copy()
        lines[j] = np.vstack([lines[j], np.column_stack([t[:, 0] * V.WIDER, t[:, 1] - drop[j], far(t[:, 2])])])
    rows = V.side_rows(lines[7], -1.32, lines[7][-1, 2], None)
    tail = np.array([np.array(r, float) for r in H.REAR])
    tail[..., 0] *= V.WIDER
    tail[..., 2] -= .312
    tail[:, 6, 1] -= .006
    return V.make_cage(lines, rows, tail)


def lines(belt):
    from skin import All, Line, front_view, outline, plan_view, side_view
    full = lambda half: half + [(-p[0],) + tuple(p[1:3]) for p in half[::-1]]
    L = V.outlines(belt)
    top = [(.800, .936, .012), (.762, .969, .05), (.380, 1.172, .30), (.020, 1.293, .9), (-.400, 1.312, 1.2), (-.950, 1.298, 1.5), (-1.420, 1.262, .9), (-1.655, 1.205, .08), (-1.765, 1.040, .025)]
    L["dlo"] = Line(outline(top + [(-1.690, 1.006, .10), (-1.100, .980, .9), (-.230, .957, 1.5)]), side_view)
    V.close_doors(L)
    L["pane_r"] = Line(outline([(-.262, .966, .012), (-.280, 1.286, .012), (-.500, 1.287, 1.5), (-.898, 1.272, .014), (-.945, .984, .012)]), side_view)
    L["pane_q"] = Line(outline([(-1.050, .998, .012), (-1.000, 1.264, .014), (-1.400, 1.237, .9), (-1.628, 1.182, .05), (-1.725, 1.036, .018), (-1.680, 1.023, .10)]), side_view)
    W, y = V.WIDER, -.016
    L["tailgate_rear"] = Line(outline(full([(.572 * W, .652, .05), (.604 * W, .800, .3), (.660 * W, .945, .20), (.672 * W, 1.010 + y, .15), (.622 * W, 1.180 + y, .5), (.583 * W, 1.290 + y, .3), (.572 * W, 1.8)])), front_view)
    L["tailgate_top"] = Line([(-1.5, -1.598), (1.5, -1.598)][::-1], plan_view, closed=False)
    L["tailgate"] = All(L["tailgate_rear"], L["tailgate_top"], r=.03)
    L["screen_r"] = Line(outline(full([(.540 * W, 1.052 + y, .045), (.558 * W, 1.10 + y, .15), (.482 * W, 1.268 + y, .035), (.25, 1.302 + y, .8)])), front_view)
    end, side = belt.far[-1], belt.at(*V.CORNER_R)
    L["lamp_rear"] = Line(outline([(end - .395, .872, .010), (end - .600, .846, .06), (end - .655, .690, .03), (side + .075, .690, .03), (side - .035, .800, .05), (side - .130, .900, .012), (side + .04, .912, .2), (end - .60, .914, .3), (end - .395, .908, .010)][::-1]), belt)
    L["fuel"] = Line(outline([(-1.500, .752, .03), (-1.500, .872, .03), (-1.632, .874, .03), (-1.632, .754, .03)]), side_view)
    L["plate_nook"] = Line(outline(full([(.270, .690, .02), (.255, .842, .02)])), front_view)
    return L


def tail_guides(belt):
    from skin import Line, outline
    end, side = belt.far[-1], belt.at(*V.CORNER_R)
    box = lambda u0, u1, y0, y1, r=.006: Line(outline([(u0, y0, r), (u1, y0, r), (u1, y1, r), (u0, y1, r)]), belt)
    hook = Line(outline([(side - .10, .896, .004), (side + .04, .9000, .2), (end - .60, .9020, .3), (end - .400, .8960, .004), (end - .400, .8830, .004), (end - .60, .8860, .3), (side + .05, .8840, .10), (side + .020, .8300, .03), (side + .098, .7060, .01), (side + .084, .7060, .004), (side + .004, .8260, .03), (side - .02, .8840, .02), (side - .09, .8840, .004)][::-1]), belt)
    return {"vehicle": [("lamp_tail", hook, .010), ("lamp_brake", box(side + .085, end - .610, .8180, .8720), .014), ("lamp_turn_l", box(side + .085, end - .640, .7680, .8080), .014), ("lamp_reverse", box(side + .105, end - .660, .7180, .7580), .014)],
            "tailgate": [("lamp_tail", hook, .010)]}


GATE_PIVOT = (1.383, -1.620)
FLEET_LAMPS = (.764, .812, .706, .764)
PLATE_R, STOP_Y = .766, 1.306
EXHAUST = (-.46, .245, -2.275)
AERIAL = -1.44
ROOF_SEAM = [(.578, .290), (.584, -.04), (.584, -.60), (.582, -1.15), (.578, -1.580)]
HIP_R = (.345, .488, -.570)  # as in the sedan: both cars share their boarding movements
CABIN = (1.030, -1.598)
HEADLINER = [(-.545, .37, .06), (.545, .37, .06), (.548, -1.68, .06), (-.548, -1.68, .06)]
GRABS = ((.17, 1.334), (-.53, 1.336))
BELTS = ((-.192, 1.085, .420), (-.950, 1.080))
BAY = (.600, -.850, -2.145)
NAME, BASE = "Vereda Campo", "wagon"
HULL = dict(low=[(.825, .17, -2.16), (.825, .17, 2.13)], wide=[(.892, .60, -2.27), (.892, .60, 1.95), (.47, .56, 2.312)], belt=[(.825, .940, -2.15), (.815, .935, .92), (.52, .795, 2.23)], roof=[(.575, 1.390, -1.83), (.572, 1.435, .28)])


CARD_DEPTH = .040


def gate_card():
    from panel import Relief
    from skin import Line, front_view, outline
    field = Line(outline([(-.50, .72, .05), (.50, .72, .05), (.56, .96, .06), (-.56, .96, .06)]), front_view)
    return [Relief(field, [(-.06, .016), (-.02, .012), (.0, 0)])]


def trim(b):
    """The small car's trim, and two rails on the roof."""
    from forms import curve, loft, move, box, slab, rounded
    from outside_parts import trim as plain_trim
    from skin import plan_view
    plain_trim(b)
    way = curve([(.560, .185), (.566, -.10), (.566, -.65), (.564, -1.15), (.558, -1.520)], .07)
    rows = []
    for k, (x, z) in enumerate(way):
        p, n = b.at(x, z, plan_view, (0, 1, 0))
        s = min(k, len(way) - 1 - k) / 3.0
        up = .006 + .030 * min(1.0, s) ** .6
        rows.append([p + n * up + [dx, dy, 0] for dx, dy in ((-.012, -.004), (-.011, .008), (-.004, .012), (.005, .011), (.012, .004), (.012, -.006), (0, -.008))])
    b.model.both("vehicle", "chrome", *loft(rows, sharp=60), other="vehicle")
    for k in (2, len(way) // 2, len(way) - 3):
        p, n = b.at(*way[k], plan_view, (0, 1, 0))
        b.model.both("vehicle", "gloss_black", *move(box((.022, .034, .090), .006, 1), p + n * .012), other="vehicle")


def load_bay(b):
    """Floor to the bench, trimmed sides over the wheels, a roller cover, sill, catch, rings, lamp."""
    from forms import box, brick, lathe, loft, move, pipe, rod, spin
    from lid import under_bench
    under_bench(b)
    V.scuttle(b)
    m, d = b.model, b.design
    add = lambda mat, q: m.add("vehicle", mat, *q)
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    y, z0, z1 = d.BAY
    add("carpet", box((1.10, .022, z0 - z1), .006, 1, (0, y - .011, (z0 + z1) / 2)))
    side = [[(x, yy, z) for yy, x in ((y - .02, x0), (y + .06, x0 + .002), (.80, x0 + .020), (.915, x0 + .050), (.922, x0 + w))] for z, x0, w in ((z0 + .06, .540, .15), (-1.40, .540, .15), (-1.80, .545, .15), (z1 + .055, .540, .11))]
    p, n, t = loft(side, closed_across=False, caps=False, sharp=50)
    both("carpet", (p, n, t) if n[:, 0].mean() < 0 else (p, -n, t[:, ::-1]))
    q = np.array([(.532, y - .02, z1 + .058), (.665, y - .02, z1 + .058), (.700, .800, z1 + .090), (.700, .925, z1 + .110), (.560, .925, z1 + .110)])  # between the side and the opening
    both("plastic", (q, np.tile([0, .15, -.99], (5, 1)), np.array([[0, 2, 1], [0, 3, 2], [0, 4, 3]])))
    add("carpet", box((1.150, .008, .940), .003, 1, (0, .936, -1.440)))
    add("plastic", move(lathe([(0, .575), (.030, .570), (.030, -.570), (0, -.575)], 14, 40), (0, .930, -.965)))
    add("plastic", box((1.10, .020, .030), .006, 1, (0, .934, -1.915)))
    add("plastic", box((1.02, .060, .055), .012, 1, (0, y + .015, z1 - .022)))
    add("metal", rod((-.018, y + .062, z1 - .018), (.018, y + .062, z1 - .018), .0045, 6))
    add("metal", brick((.060, .012, .030), .002, (0, y + .050, z1 - .018)))
    for z in (-1.10, -2.02):
        both("chrome", pipe([(.490, y + .002, z - .018), (.490, y + .026, z - .014), (.490, y + .030, z), (.490, y + .026, z + .014), (.490, y + .002, z + .018)], .0032, 5, .02))
    add("lamp_cabin", brick((.006, .026, .062), .002, (.553, .84, -1.85)))
