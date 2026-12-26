"""What the sedan and the wagon of the Vereda family share: the front half, the lower side, the face, the lines of the doors, the cabin's place."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from bodies import caure_lume as H
from surface import Cage

WIDER = 1.0325
TOP = [np.array(t, float) for t in (H.CENTRE, H.INNER, H.OUTER, H.PILLAR_IN, H.RAIL, H.GLASS, H.BELT, H.SHOULDER)]
ROWS = [np.array(t, float) for t in (H.R0, H.R1, H.R2, H.R3, H.R4, H.R5, H.R6)]
# the first eight stations: where they stand along the car, and how much lower than on the small car
FRONT_Z = [2.3075, 2.205, 1.930, 1.590, 1.290, 1.120, .765, .395]
FRONT_DROP = [-.012, -.014, -.022, -.026, -.026, -.024, -.028, -.028]


def place(z):
    """Along the car: a place of the small car's front half on this one."""
    return np.interp(z, [-.60, .315, .650, .985, 1.085, 1.1775, 1.340, 1.640, 1.880, 1.985, 2.6], [-.53, .395, .765, 1.120, 1.290, 1.380, 1.590, 1.930, 2.205, 2.3075, 2.9225])


def stations(rear):
    """The top from nose to tail. rear: one dict a station: z and y of the middle, x of the eight lines, how far each lies ahead of the middle and under it."""
    lines = []
    for j in range(8):
        t = TOP[j][:8].copy()
        c = TOP[0][:8]
        far = np.array([1.05, 1.05, 1.03, 1.0, 1.0, 1.0, 1.0, 1.0])
        z = np.array(FRONT_Z) + (t[:, 2] - c[:, 2]) * far
        y = t[:, 1] + np.array(FRONT_DROP) * (1.0 if j < 6 else .8)
        x = t[:, 0] * WIDER
        lines.append(np.column_stack([x, y, z]))
    for r in rear:
        for j in range(8):
            lines[j] = np.vstack([lines[j], [r["x"][j] * WIDER, r["y"] + r["down"][j], r["z"] + r["ahead"][j]]])
    return lines


def side_rows(shoulder, tail_from, tail_to, rise):
    """The rows under the shoulder: the small car's, spread along this one. rise(z): how much its tail is lifted."""
    ref = TOP[7][:, 2]
    order = np.argsort(ref)
    s = np.interp(shoulder[:, 2], [tail_to, -1.66, -1.32, -.60, .20, .92, 1.380, shoulder[0, 2]], [ref.min(), -1.46, -1.33, -.60, .13, .78, 1.1775, ref.max()])
    out = []
    for q in ROWS:
        f = PchipInterpolator(ref[order], np.column_stack([q[order, 0], q[order, 1], q[order, 2] - ref[order]]))(s)
        out.append(np.column_stack([f[:, 0] * WIDER, f[:, 1], shoulder[:, 2] + f[:, 2]]))
    # the row under the shoulder keeps its distance to it
    gap = np.interp(s, ref[order], (TOP[7][:, 1] - ROWS[6][:, 1])[order])
    out[6][:, 1] = shoulder[:, 1] - gap
    out[5][:, 1] = out[5][:, 1] + (shoulder[:, 1] - np.interp(s, ref[order], TOP[7][order, 1])) * .6
    return out


def nose_rows():
    rows = np.array([np.array(r, float) for r in H.FRONT])
    rows[..., 0] *= WIDER
    rows[..., 2] += .3075
    rows[..., 1] -= .018 * np.clip((rows[..., 1] - .30) / .45, 0, 1)
    # a more upright face with a soft fold where the grille ends
    rows[:5, 5, 2] += .006
    rows[:5, 6, 2] += .008
    return rows


def make_cage(lines, rows, rear):
    top = np.array(lines).transpose(1, 0, 2)
    side = np.array(rows + [lines[7]]).transpose(1, 0, 2)
    pad = lambda q, edge: np.array([list(r) + [edge[j]] for j, r in enumerate(q)] + [[(0, 0, 0)] * 8], float)
    c = Cage(top, side, pad(nose_rows(), top[0]), pad(rear, top[-1]))
    for a in (c.top, c.side, c.front, c.rear):
        a[..., 0] *= .982  # arch flares stand proud of this
    return c


HUBS, HUB_Y, ARCH = (1.380, -1.320), .3298, .372
TYRE, RIM = (.3298, .225, .2286), "blade"  # radius, width, radius of the rim's seat
WHEELS = {"wheel_fl": (.7675, .3298, 1.380), "wheel_fr": (-.7675, .3298, 1.380), "wheel_rl": (.770, .3298, -1.320), "wheel_rr": (-.770, .3298, -1.320)}
CORNER_F, CORNER_R = (.862, 2.005), (.862, -1.940)  # where the waist turns into the nose and the tail


def outlines(belt):
    """The lines both cars share. The side glass, the pane behind, the lid and the rear lamps are the body's own."""
    from skin import All, Half, Line, outline, plan_view, side_view
    full = lambda half: half + [(-p[0],) + tuple(p[1:3]) for p in half[::-1]]
    L = {}
    circle = lambda z, y, r: [(z + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 97)[:-1]]
    L["arch_f"], L["arch_r"] = (Line(circle(z, HUB_Y, ARCH), side_view) for z in HUBS)
    L["door_f_low"] = Line(outline([(.818, .963, .015), (.830, .780, .4), (.788, .262, .055), (-.188, .262, .012), (-.192, .968, .5), (-.230, 1.40), (.17, 1.40), (.818, 1.08)]), side_view)
    L["door_r_low"] = Line(outline([(-.192, .968, .5), (-.188, .262, .012), (-.862, .262, .055), (-.888, .440, .35), (-.965, .640, .40), (-.992, .965, .4), (-.935, 1.40), (-.230, 1.40)]), side_view)
    L["pane_f"] = Line(outline([(.590, .950, .012), (.590, 1.028, .02), (.355, 1.155, .25), (.010, 1.268, .9), (-.188, 1.281, .012), (-.162, .963, .012)]), side_view)
    L["screen_f"] = Line(outline(full(plan([(.30, .938, .8), (.520, .855, .5), (.622, .752, .030), (.585, .480, .9), (.545, .205, .035), (.30, .268, .9)]))), plan_view)
    L["hood"] = Line(outline(full(plan([(.46, 1.890, .35, .054), (.640, 1.772, .10), (.702, 1.600, .5), (.712, 1.200, 1.5), (.694, .800, .030), (.640, .815, .15), (.38, .962, .6)])[::-1])), plan_view)
    L["hood"] = All(L["hood"], Half((0, -1, 0), -.60), r=0)
    L["cowl"] = Line(outline(full(plan([(.38, .800), (.626, .720), (.688, .768), (.688, .836), (.60, .892), (.38, 1.005), (.15, 1.04)]))), plan_view)
    # the face, unrolled around the waist
    c = belt.at(*CORNER_F)
    L["lamp_front"] = Line(outline([(.505, .628, .014), (.66, .608, .3), (.84, .606, .25), (c + .03, .646, .25), (c + .185, .750, .010), (c + .11, .764, .2), (c - .05, .744, .3), (.63, .728, .4), (.517, .722, .014)]), belt)
    L["bumper_f_top"] = Line([(-.5, .825), (.475, .825), (.510, .690), (c - .05, .670), (c + .055, .640), (c + .45, .612)][::-1], belt, closed=False)
    L["grille_slot"] = Line(outline([(-.400, .548, .040), (.400, .548, .040), (.472, .716, .022), (.2, .722, .5), (-.2, .722, .5), (-.472, .716, .022)]), belt)
    L["intake"] = Line(outline([(-.62, .276, .030), (.62, .276, .030), (.560, .362, .025), (-.560, .362, .025)]), belt)
    L["vent"] = Line(outline([(.735, .292, .020), (.885, .306, .028), (.912, .478, .016), (.874, .484, .016), (.835, .388, .035), (.722, .362, .018)]), belt)
    L["lip_f"] = Line([(-3, .262), (9, .262)][::-1], side_view, closed=False)
    L["fender"] = Line([(.872, 3), (.872, .952), (.812, .922), (.68, .922)], side_view, closed=False)
    L["sill"] = Line([(-3, .2585), (3, .2585)][::-1], side_view, closed=False)
    end, side = belt.far[-1], belt.at(*CORNER_R)
    L["bumper_r_top"] = Line([(side - .45, .565), (side - .06, .618), (side + .05, .646), (end - .5, .652), (end + .5, .652)][::-1], belt, closed=False)
    L["fog_rear"] = Line(outline([(side + .09, .420, .008), (side + .33, .436, .008), (side + .33, .456, .008), (side + .09, .444, .008)]), belt)
    L["diffuser"] = Line([(side - .6, .2), (side - .02, .290), (end - .55, .345), (end + 1, .345)][::-1], belt, closed=False)
    return L


def close_doors(L):
    from skin import All, Any, Line, side_view
    frame = Any(L["dlo"], Line([(3, .928), (.805, .931), (.67, .988), (.52, 1.038), (.27, 1.078), (-3, 1.078)], side_view, closed=False))
    L["door_f"], L["door_r"] = All(L["door_f_low"], frame, r=.012), All(L["door_r_low"], frame, r=.012)


def plan(points):
    """Points of the small car's front, in plan, on this one."""
    return [(p[0] * WIDER, float(place(p[1])), *p[2:]) for p in points]


HANDLES = [(-.065, .836), (-.862, .848)]
HINGE = {"door_f": (.822, .69), "door_r": (-.198, .69)}
HINGE_Y = (.42, .78)
LATCH = {"door_f": (-.192, .78), "door_r": (-.974, .78)}
GLASS_AXIS = (-.036, .780)
HOOD_PIVOT = (.930, .930)
PLATE_F = .452
MIRROR = (.682, .962)
COWL_VENTS = [1.112, 1.090, 1.018, .925]
HOOD_POCKETS = [plan([(.10, 1.66, .06), (.50, 1.60, .07), (.56, 1.30, .08), (.10, 1.36, .06)]), plan([(.10, 1.30, .05), (.55, 1.24, .07), (.55, 1.06, .07), (.10, 1.14, .05)])]
HOOD_PAD = plan([(-.40, 1.52, .06), (.40, 1.52, .06), (.44, 1.10, .06), (-.44, 1.10, .06)])
WIPERS = {"wiper_l": (plan([(.560, .858)])[0], plan([(.470, .868), (.20, .922), (-.10, .930)]), .46), "wiper_r": (plan([(-.050, .952)])[0], plan([(-.130, .930), (-.36, .902), (-.545, .815)]), .46)}
WIPE = (90.0, 86.0)


def belt_way(name):
    return [(.770, .9270), (.47, .9360), (.12, .9445), (-.1865, .9510)] if name == "door_f" else [(-.1980, .9513), (-.53, .9575), (-.983, .9680)]


def lamp_guides(belt):
    c = belt.at(*CORNER_F)
    return dict(drl=[(.538, .6340), (.68, .6260), (.84, .6260), (c - .01, .6560), (c + .120, .7440)], turn=[(.540, .7060), (.66, .7110), (.84, .7180), (c - .02, .7330)], low=(.660, .6720), high=(.790, .6760))


def nose(b):
    """Wide grille of thin fins between two lamps, a low intake and an L at each corner."""
    from closures import flip, lining
    from forms import aim, brick, lathe, loft, move, rounded, slab
    from outside_parts import emblem, plain, plate, run_flip
    from panel import contour, sweep
    from skin import Grow, unit
    m, L, i = b.model, b.L, b.inside
    belt, F, d = b.belt, (0, 0, 1), b.design
    both = lambda mat, part: m.both("vehicle", mat, *part, other="vehicle")
    prof = lambda w, h: [(-w, -h), (-w, 0), (-w * .5, h * .6), (w * .5, h * .6), (w, 0), (w, -h)]
    both("glass_lamp", plain(b, i("lamp_front", .0018), 0, .004, .0012))
    runs = contour(b.base, Grow(L["lamp_front"], -.003), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.004), (-.003, -.030), (-.010, -.034), (-.012, -.066)], flip=True))
    both("gloss_black", flip(lining(b.base, Grow(L["lamp_front"], -.0135), .066, hem=0, r=.001)))
    g = d.lamp_guides(belt)
    for mat, way, w in (("lamp_drl", g["drl"], .0050), ("lamp_turn_l", g["turn"], .0032)):
        r = b.run(way, belt, F, .02)
        both(mat, sweep([(p - n * .018, n, s, c) for p, n, s, c in r], prof(w, .006), "smooth", flip=not run_flip(r)))
        if mat == "lamp_turn_l":
            m.pieces[-1]["material"] = "lamp_turn_r"
        both("chrome", sweep([(p - n * .024, n, s, c) for p, n, s, c in r], [(-w - .003, .002), (-w - .001, -.001), (w + .001, -.001), (w + .003, .002)], flip=run_flip(r)))
    # square projectors: a lens in a bright cell
    for mat, (u, y), w in (("lamp_low", g["low"], .076), ("lamp_high", g["high"], .068)):
        p, n = b.at(u, y, belt, F)
        turn = aim(unit(n * [.35, 0, 1]))
        at = p - n * .052
        both(mat, move(slab(rounded(w, .040, .013), .012, .006, 2), at, turn))
        ringed = [rounded(w + q, .040 + q, .015) for q in (.002, .004, .014, .017, .018)]
        both("chrome", move(loft([np.column_stack([a, np.full(len(a), z)]) for a, z in zip(ringed, (0, .010, .024, .024, .004))], caps=False, sharp=40), at, turn))
        for k in (-1, 1):
            both("gloss_black", move(brick((.0022, .036, .006), .0008), at + turn @ np.array([k * w * .17, 0, .0125]), turn))
    # the grille: bright frame, dark throat, fins, a bar with the mark
    runs = contour(b.base, Grow(L["grille_slot"], 0), most=.05, sag=.0005)
    both("chrome", sweep(runs, [(.0060, -.004), (.0056, .0030), (.0005, .0042), (-.0040, .0016), (-.0045, -.012)], "smooth", flip=True))
    both("gloss_black", sweep(runs, [(-.0040, -.010), (-.008, -.016), (-.012, -.060)], flip=True))
    both("mesh", plain(b, Grow(L["grille_slot"], -.009), -.056, 0))
    for k in range(18):
        u = .0125 + k * .025
        lo, hi = max(.5555, float(np.interp(u, [.400, .472], [.5555, .716])) + .004), .7135
        if hi - lo < .03:
            continue
        pn = [b.at(u, y, belt, F) for y in np.linspace(lo, hi, 5)]
        p, n = np.array([a for a, _ in pn]), np.array([a for _, a in pn])
        s = unit(np.cross(unit(np.gradient(p, axis=0)), n))
        both("gloss_black", sweep([(p - n * .016, n, s, False)], [(-.0036, -.030), (-.0036, -.004), (-.0014, .0035), (.0014, .0035), (.0036, -.004), (.0036, -.030)], "smooth", flip=False))
    p, n = b.at(0.0, .636, belt, F)
    m.add("vehicle", "gloss_black", *move(lathe([(0, .0), (.044, -.001), (.050, -.007), (.050, -.020)], 36, 50), p + [0, 0, .006], aim(n) @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])))
    m.add("vehicle", "chrome", *move(emblem(.126), p + [0, 0, .0056], aim(n)))
    # low intake and the corners
    runs = contour(b.base, Grow(L["intake"], 0), most=.06, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.006, -.014), (-.010, -.055)], flip=True))
    both("mesh", plain(b, Grow(L["intake"], -.008), -.052, 0))
    for y, half in ((.304, .585), (.333, .565)):
        r = b.run([(0.0, y), (half * .5, y), (half, y)], belt, F, .05)
        both("gloss_black", sweep([(p - n * .018, n, s, c) for p, n, s, c in r], [(-.0050, -.016), (-.0060, .002), (-.0035, .0062), (.0035, .0062), (.0050, .001), (.0030, -.016)], "smooth", flip=not run_flip(r)))
    runs = contour(b.base, Grow(L["vent"], 0), most=.05, sag=.0005)
    both("gloss_black", sweep(runs, [(0, -.010), (-.004, -.013), (-.010, -.045)], flip=True))
    both("mesh", plain(b, Grow(L["vent"], -.008), -.042, 0))
    r = b.run([(.750, .316), (.850, .326), (.873, .350), (.890, .462)], belt, F, .03)
    both("chrome", sweep([(p - n * .008, n, s, c) for p, n, s, c in r], prof(.0036, .004), "smooth", flip=not run_flip(r)))
    p, n = b.at(0.0, d.PLATE_F, belt, F)
    plate(m, "vehicle", p + [0, 0, .004], (0, 0, 1), (.40, .13))
    m.node("plate_front", p + [0, 0, .010])
    lens = b.at(*g["low"], belt, F)[0]
    for s, nd in ((1, "light_low_l"), (-1, "light_low_r")):
        m.node(nd, lens * [s, 1, 1])


# ---------------------------------------------------------------- inside
WIDE, WELLS, FINE, WHOLE = 1.032, (.560, .575), 1.25, 1
CABIN_AT = (0.0, .070, .023)  # up, along, wider at each side: where the furniture of the small hatch goes
HIP_F, FLOOR = (.335, .483, .240), .300
CLUSTER, SCREEN = (.335, 1.017, .842), (0.0, .950, .798)
CARD = {"door_f": (.780, -.155), "door_r": (-.235, -.937)}
PULL, RELEASE, SPEAKER = {"door_f": .340, "door_r": -.540}, {"door_f": .550, "door_r": -.340}, {"door_f": .570, "door_r": -.440}
INNER_MIRROR, DOME = (0.0, 1.276, .405), .200
NOSE_Z, TAIL_Z = 2.190, -2.140
BAY_WARP = (([.95, 1.13, 1.30, 1.845], [1.085, 1.270, 1.500, 2.140]), 1.03)
ENTER = {"driver": (1.262, -.350), "front": (-1.262, -.350), "rear_l": (1.242, -1.100), "rear_r": (-1.242, -1.100)}
LOW_ROOF = (1.25, 2.6)
GLASS_DEG = dict(f=27.0, r=26.0)
HINGE_X = .857
BRAND = "Cauré"
PAINTS = [dict(name="Night black", color=[.010, .011, .013], flake=.35), dict(name="Silver sand", color=[.420, .430, .440], flake=.85), dict(name="Reef white", color=[.760, .770, .760], flake=.05), dict(name="Basalt grey", color=[.075, .080, .088], flake=.65),
          dict(name="Lagoon blue", color=[.010, .070, .220], flake=.60), dict(name="Jatobá brown", color=[.090, .038, .018], flake=.70), dict(name="Pitanga red", color=[.300, .012, .012], flake=.55), dict(name="Forest green", color=[.018, .075, .045], flake=.50)]
LOOKS = dict(paints=PAINTS,
             rims=[dict(name="Blade, bright", style="blade", color=[.62, .63, .65]), dict(name="Blade, graphite", style="blade", color=[.09, .09, .10])],
             interiors=H.LOOKS["interiors"], liveries=[])


def scuttle(b):
    """Dark trim between the dash and the foot of the windscreen, so no painted metal shows inside."""
    from forms import loft
    from skin import plan_view
    rows = []
    for x in np.linspace(-.655, .655, 13):
        a = abs(x) / WIDER
        z = float(place(np.interp(a, [0, .30, .52, .62, .70], [.930, .926, .842, .744, .66])))
        half = np.array([1.0 if x >= 0 else -1.0, 1, 1])  # the surface is known on the left half
        (p, n), (q, k) = b.at(abs(x), z, plan_view, (0, 1, 0)), b.at(abs(x), z + .035, plan_view, (0, 1, 0))
        rows.append([(p - n * .010) * half, (q - k * .030) * half, [x, .900, z + .010], [x, .900, min(1.04, z - .06)]])
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=60)
    b.model.add("vehicle", "dash_pad", p, n, t), b.model.add("vehicle", "dash_pad", p, -n, t[:, ::-1])
