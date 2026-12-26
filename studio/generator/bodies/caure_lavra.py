"""The double-cab pickup, Cauré Lavra. Cab and nose are drawn from stations (follow.py); behind the cab the body runs on as a bed whose top is cut open (bed.py)."""
import numpy as np
from bodies import caure_lume as first
from bed import behind_the_seats as load_bay, box_, bumper, cab_floor as floor, glazing, hood_and_gate, skins, tail  # this design's own steps
from follow import Follow
from rugged import nose
from surface import Cage

# (height, place) of the middle line and the shoulder: nose, hood, screen, roof, down the back of the cab
CENTRE = [(1.078, 2.590), (1.142, 2.500), (1.172, 2.250), (1.196, 1.920), (1.216, 1.620), (1.238, 1.460), (1.480, 1.080), (1.708, .705), (1.784, .330),
          (1.806, -.100), (1.804, -.420), (1.798, -.680), (1.788, -.850), (1.760, -.900), (1.690, -.914), (1.520, -.926), (1.372, -.940), (1.322, -1.000)]
SHOULDER = [(1.066, 2.440), (1.104, 2.330), (1.130, 2.090), (1.146, 1.780), (1.156, 1.490), (1.164, 1.240), (1.174, .880), (1.184, .530), (1.194, .200),
            (1.204, -.120), (1.212, -.400), (1.220, -.620), (1.226, -.760), (1.232, -.850), (1.238, -.900), (1.246, -.945), (1.254, -.995), (1.262, -1.060)]
NOSE = [(.345, 2.510), (.415, 2.590), (.530, 2.632), (.660, 2.654), (.820, 2.664), (.940, 2.662), (1.026, 2.644)]
TAIL = [(.45, -2.55)] * 7
ROWS = [(.350, .415, .520, .650, .810, .930, 0), (.415, .480, .590, .720, .880, 1.050, 0)]
F = Follow(first, CENTRE, SHOULDER, (1.066, 1.120, 1.175), ROWS, NOSE, TAIL, (.62, 1.0))

RAIL_Y = 1.318  # the top of the bed
BED_Z = (-1.45, -2.05, -2.50, -2.604, -2.624)


def tables():
    top, side = F.top[:17].copy(), F.side[:17].copy()
    # the back of the cab stands nearly square: its corners come back to the middle line
    for i in range(13, 17):
        for j in range(1, 6):
            top[i, j, 2] = CENTRE[i][1] + (.030, .030, .034, .060, .085)[j - 1] * (.5 if i > 14 else 1)
    xs = [0, .26, .52, .70, .775, .835, .868, .890]
    drop = [0, 0, 0, -.001, -.003, -.010, -.026, -.056]
    for i in range(11, 17):  # the flank runs straight on: the first car's tail closes in here
        side[i, :, 0] = np.maximum(side[i, :, 0], side[10, :, 0])
        side[i, :6, 1] = side[10, :6, 1]
        top[i, 6:, 0] = np.maximum(top[i, 6:, 0], top[10, 6:, 0])
    side[:17, 7] = top[:, 7]
    more_t, more_s = [], []
    for z in BED_Z:
        k = {-2.604: .010, -2.624: .026}.get(z, 0.0)
        more_t.append([(x - (k * .8 if x > .5 else 0), RAIL_Y + d - k * .5, z) for x, d in zip(xs, drop)])
        s = side[16].copy()
        s[:, 2] = z
        s[:7, 0] -= k * .8
        more_s.append(s)
    top[16, :, 1] = np.minimum(top[16, :, 1], [1.372, 1.372, 1.370, 1.362, 1.352, 1.330, 1.300, 1.262])
    top, side = np.concatenate([top, more_t]), np.concatenate([side, more_s])
    side[:, 7] = top[:, 7]
    for i in range(17, len(side)):
        side[i, 6, 1:] = (RAIL_Y - .072, side[i, 0, 2])
        side[i, 6, 0] = side[i, 7, 0] + .004
    rows = side[-1, :7, 1]
    face = [-2.640, -2.648, -2.650, -2.651, -2.651, -2.651, -2.648]
    bend = [0, 0, .001, .002, .004, .007, .011]
    rear = np.array([[(xs[j] * (.985 if j > 4 else 1), rows[r], face[r] + bend[j]) for r in range(7)] for j in range(7)], float)
    return top, side, F.front, rear


def cage():
    top, side, front, rear = tables()
    pad = lambda rows, edge: np.concatenate([np.concatenate([rows, edge[:7, None]], 1), np.zeros((1, 8, 3))])
    c = Cage(top, side, pad(front, top[0]), pad(rear, top[-1]))
    for a in (c.top, c.side, c.front, c.rear):
        a[..., 0] *= .982
    return c


HUBS, HUB_Y, ARCH, FLARE = (1.6775, -1.4075), .3876, .428, .012
TYRE, RIM = (.3876, .265, .2286), "five"
WHEELS = {"wheel_fl": (.775, .3876, 1.6775), "wheel_fr": (-.775, .3876, 1.6775), "wheel_rl": (.775, .3876, -1.4075), "wheel_rr": (-.775, .3876, -1.4075)}
CORNER_F, CORNER_R = (.885, 2.38), (.905, -2.62)
SPLIT, BED = -.934, (.722, -.990, -2.588, .848)  # the gap between cab and bed; the bed inside: half width, front, rear, floor


def lines(belt):
    from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view
    full = lambda half: half + [(-p[0],) + tuple(p[1:3]) for p in half[::-1]]
    L = {}
    circle = lambda z, y, r: [(z + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 97)[:-1]]
    L["arch_f"], L["arch_r"] = (Line(circle(z, HUB_Y, ARCH), side_view) for z in HUBS)
    L["dlo"] = Line(outline([(1.166, 1.212, .012), (1.120, 1.250, .05), (.686, 1.465, .30), (.270, 1.612, .9), (-.160, 1.637, 1.2), (-.560, 1.622, .9), (-.752, 1.600, .040), (-.775, 1.276, .025), (-.480, 1.268, .8), (.030, 1.250, 1.5)]), side_view)
    L["door_f_low"] = Line(outline([(1.180, 1.232, .015), (1.200, 1.060, .4), (1.180, .412, .055), (.064, .412, .012), (.060, 1.250, .5), (.022, 1.78), (.42, 1.78), (1.180, 1.38)]), side_view)
    L["door_r_low"] = Line(outline([(.060, 1.250, .5), (.064, .412, .012), (-.800, .412, .055), (-.812, .800, .5), (-.800, 1.270, .4), (-.775, 1.78), (.022, 1.78)]), side_view)
    frame_or_low = Any(L["dlo"], Line([(4, 1.202), (1.172, 1.205), (1.026, 1.268), (.850, 1.322), (.571, 1.372), (-3, 1.372)], side_view, closed=False))
    L["door_f"], L["door_r"] = All(L["door_f_low"], frame_or_low, r=.012), All(L["door_r_low"], frame_or_low, r=.012)
    L["pane_f"] = Line(outline([(.930, 1.235, .012), (.930, 1.318, .02), (.668, 1.446, .25), (.270, 1.590, .9), (.064, 1.606, .012), (.088, 1.258, .012)]), side_view)
    L["pane_r"] = Line(outline([(-.012, 1.261, .012), (-.030, 1.612, .012), (-.350, 1.617, 1.5), (-.708, 1.593, .030), (-.732, 1.283, .016)]), side_view)
    L["pane_q"] = Line([(60, 60), (61, 60), (61, 61), (60, 61)], side_view)  # a double cab has none
    L["screen_f"] = Line(outline(full([(.353, 1.407, .8), (.611, 1.315, .5), (.731, 1.202, .030), (.687, .886, .9), (.640, .577, .035), (.353, .650, .9)])), plan_view)
    L["hood"] = All(Line(outline(full([(.541, 2.540, .35, .040), (.752, 2.446, .10), (.810, 2.238, .5), (.826, 1.741, 1.5), (.812, 1.262, .030), (.752, 1.274, .15), (.447, 1.445, .6)][::-1])), plan_view), Half((0, -1, 0), -1.00), r=0)
    L["screen_r"] = All(Line(outline(full([(.560, 1.425, .045), (.545, 1.655, .060)])), front_view), Half((0, 0, 1), -.60), Half((0, 0, -1), .945), r=0)
    L["bed"] = Line(outline(full([(BED[0], BED[1], .045), (BED[0], -3.2, .01)])), plan_view)
    L["gap"] = All(Half((0, 0, 1), SPLIT + .0085), Half((0, 0, -1), -SPLIT + .0085), r=0)
    L["tailgate"] = All(Line(outline(full([(.7185, .808, .012), (.7185, 2.5)])), front_view), Half((0, 0, 1), -2.40), r=0)
    corner = belt.at(*CORNER_F)
    L["lamp_front"] = Line(outline([(.560, .885, .014), (.700, .878, .3), (corner + .000, .884, .14), (corner + .130, .902, .025), (corner + .110, 1.034, .030), (corner - .020, 1.040, .2), (.700, 1.040, .4), (.560, 1.038, .014)]), belt)
    L["bumper_f_top"] = Line([(-.5, 1.4), (.530, 1.4), (.552, .955), (corner - .08, .930), (corner + .005, .862), (corner + .07, .850), (corner + .55, .835)][::-1], belt, closed=False)
    L["grille_slot"] = Line(outline([(-.532, .800, .030), (-.470, .640, .040), (.470, .640, .040), (.532, .800, .030), (.528, 1.036, .020), (-.528, 1.036, .020)]), belt)
    L["intake"] = Line(outline([(-.560, .470, .030), (.560, .470, .030), (.520, .572, .030), (-.520, .572, .030)]), belt)
    L["vent"] = Line(outline([(corner - .240, .545, .022), (corner - .010, .560, .022), (corner + .005, .690, .022), (corner - .215, .690, .022)]), belt)
    L["lip_f"] = Line([(-4, .408), (9, .408)][::-1], side_view, closed=False)
    end, side = belt.far[-1], belt.at(*CORNER_R)
    # upright lamps on the bed's corners
    L["lamp_rear"] = Line(outline([(end - .7225, .842, .012), (side + .060, .836, .03), (side - .075, .842, .020), (side - .055, 1.236, .020), (side + .060, 1.246, .03), (end - .7225, 1.246, .012)][::-1]), belt)
    L["bumper_r_top"] = Line([(side - .165, -1), (side - .160, .690), (side - .100, .796), (end + .5, .796)][::-1], belt, closed=False)
    L["fog_rear"] = Line(outline([(side + .055, .720, .006), (side + .150, .720, .006), (side + .150, .748, .006), (side + .055, .748, .006)]), belt)
    L["plate_nook"] = Line([(60, 60), (61, 60), (61, 61), (60, 61)], side_view)
    L["cowl"] = Line(outline(full([(.447, 1.251), (.736, 1.166), (.808, 1.224), (.800, 1.304), (.705, 1.367), (.447, 1.508), (.176, 1.552)])), plan_view)
    L["fender"] = Line([(1.236, 4), (1.236, 1.205), (1.176, 1.190), (1.020, 1.190)], side_view, closed=False)
    L["fuel"] = Line(outline([(-2.020, .960, .03), (-2.020, 1.095, .03), (-2.160, 1.095, .03), (-2.160, .960, .03)]), side_view)
    L["sill"] = Line([(-4, .4085), (4, .4085)][::-1], side_view, closed=False)
    L["diffuser"] = Line([(side - .165, -1), (side - .160, .560), (end + 1, .560)][::-1], belt, closed=False)
    foot = Line([(-3, .598), (corner - .40, .598), (corner - .250, .712), (corner + .10, .716), (corner + .55, .500), (corner + 1.05, .500), (corner + 1.15, .30), (end + 9, .30)][::-1], belt, closed=False)
    L["clad"] = Any(Any(Grow(L["arch_f"], .052), Grow(L["arch_r"], .052), r=0), foot, r=.02)
    return L


HANDLES = [(.190, 1.108), (-.665, 1.120)]
HINGE = {"door_f": (1.190, .92), "door_r": (.055, .92)}
HINGE_Y, FRAME_Y = (.58, 1.04), 1.256
LATCH = {"door_f": (.060, 1.02), "door_r": (-.808, 1.02)}
GLASS_AXIS = (-.057, .920)
HOOD_PIVOT, GATE_PIVOT = (1.190, 1.262), (.812, -2.630)
PLATE_F, PLATE_R, STOP_Y, MARK_R = .735, .672, 1.692, 1.05
EXHAUST = (-.60, .430, -2.560)
MIRROR = (1.036, 1.240)
AERIAL = -.60
COWL_VENTS = [1.462, 1.436, 1.352, 1.257]
ROOF_SEAM = [(.658, .600), (.665, .226), (.665, -.252), (.664, -.557), (.660, -.780)]
HOOD_POCKETS = [[(.118, 2.272, .06), (.588, 2.215, .07), (.658, 1.864, .08), (.118, 1.942, .06)], [(.118, 1.873, .05), (.646, 1.794, .07), (.646, 1.586, .07), (.118, 1.684, .05)]]
HOOD_PAD = [(-.470, 2.122, .06), (.470, 2.122, .06), (.517, 1.635, .06), (-.517, 1.635, .06)]
WIPERS = {"wiper_l": ((.658, 1.320), [(.552, 1.329), (.235, 1.389), (-.118, 1.398)], .46), "wiper_r": ((-.059, 1.462), [(-.153, 1.398), (-.423, 1.367), (-.640, 1.270)], .46)}


def belt_way(name):
    return [(1.132, 1.2050), (.787, 1.2210), (.385, 1.2340), (.0655, 1.2415)] if name == "door_f" else [(.0540, 1.2418), (-.350, 1.2520), (-.792, 1.2640)]


def lamp_guides(belt):
    c = belt.at(*CORNER_F)
    return dict(drl=[[(.590, .9080), (.590, 1.0180), (.700, 1.0230), (c - .02, 1.0240), (c + .090, 1.0200)], [(.590, .9080), (.700, .9000), (c - .01, .9040), (c + .085, .9180)]], turn=[(.640, .9180), (c - .02, .9200), (c + .070, .9320)], low=(.705, .9720), high=(.815, .9720))


def tail_guides(belt):
    from skin import Line, outline
    end, side = belt.far[-1], belt.at(*CORNER_R)
    box = lambda u0, u1, y0, y1, r=.006: Line(outline([(u0, y0, r), (u1, y0, r), (u1, y1, r), (u0, y1, r)]), belt)
    u0, u1 = side - .035, end - .745
    return [("lamp_tail", box(u0, u0 + .022, .870, 1.215), .010), ("lamp_tail", box(u0 + .034, u1, 1.180, 1.215), .010), ("lamp_brake", box(u0 + .040, u1, 1.085, 1.165), .016), ("lamp_turn_l", box(u0 + .040, u1, .985, 1.070), .016), ("lamp_reverse", box(u0 + .040, u1, .905, .970), .016)]


GRILLE_BARS = [(.705, .490, None), (.790, .512, None), (.875, .516, "chrome"), (.960, .514, None)]
INTAKE_BARS = [(.505, .553), (.540, .540)]
MARK_F, SKID = .918, .430


def fogs(belt):
    return [(belt.at(*CORNER_F) - .115, .622)]


# ---------------------------------------------------------------- inside: people sit upright, as in a lorry (cabDrive, cabRide)
RISE, SILL_RISE, TRIM_RISE, AHEAD = .345, .150, .270, .390
CUTS = ("screen_r",)  # panes besides those of the first car
HIP_F, HIP_R, FLOOR = (.375, .895, .520), (.375, .895, -.440), .420
WHEEL = (.2340, .4955, 1.000, .2200, 2.217)
CABIN, HEADLINER = (1.478, -.900), [(-.620, .690, .06), (.620, .690, .06), (.630, -.800, .06), (-.630, -.800, .06)]
CLUSTER, SCREEN = (.375, 1.017, .772), (0.0, .950, .728)
FOOTWELL = (1.165, 1.420)  # the footwell's side walls: where the arch begins, and the front wall
CARD = {"door_f": (1.140, .100), "door_r": (.020, -.765)}
PULL, RELEASE, SPEAKER = {"door_f": .700, "door_r": -.300}, {"door_f": .880, "door_r": -.080}, {"door_f": .930, "door_r": -.200}
INNER_MIRROR, DOME, GRABS = (0.0, 1.600, .720), .480, ((.490, 1.645), (-.230, 1.655))
BELTS = ((.060, 1.420, .600), (-.790, 1.430))
BAY = (BED[3], BED[1], BED[2])
WELLS, WIDE, WELL_ARC = (.575, .590), 1.067, (180, 90)
CLIPS = dict(driver="cabDrive", front="cabRide", rear_l="cabRide", rear_r="cabRide")
SIT = np.tan(np.radians(12.6))


def _upright(hy, hz, dy, dz):
    """Turns the first car's reclined seat into an upright one around its hip (height, place), then carries it."""
    def move(p):
        p = np.array(p, float)
        y, z = p[:, 1] - hy, p[:, 2] - hz
        out = p.copy()
        out[:, 1] += dy - SIT * np.maximum(z + .05, 0) * (y > -.125)
        out[:, 2] += dz + SIT * np.maximum(y - .02, 0)
        return out
    return move


def _console(p):
    p = np.array(p, float)
    p[:, 1] = np.interp(p[:, 1], [.33, .50, .55, 1.0], [.41, .82, .885, 1.335])
    p[:, 2] += .355
    return p


FIT = dict(
    dash=dict(dx=.110, x0=.45, x1=.68, dy=.235, z=[(.740, 1.245), (.985, 1.500), (1.05, 1.525)]), console=dict(move=_console),
    seat=dict(move=_upright(HIP_F[1], HIP_F[2], 0, 0)), bench=dict(move=_upright(.500, -.640, .395, .200), use=dict(HIP_R=(.375, .500, -.640))),
    pan=dict(dx=.05, dy=.165, z=[(-2.10, -2.60), (-1.84, -2.46), (-1.66, -1.72), (1.50, 1.90), (1.90, 2.48), (2.10, 2.70)], use=dict(EXHAUST=(-.60, .265, -2.05))),
    suspension=dict(dx=.030, x0=.45, x1=.62, dy=.0692, use=dict(HUB_Y=.3184)),
    bay=dict(dx=.120, x0=.44, x1=.62, dy=.222, z=[(1.0, 1.420), (1.18, 1.660), (1.85, 2.430)], use=dict(HUBS=(1.1775, -1.3525))))

ENTER = {"driver": (1.300, -.080), "front": (-1.300, -.080), "rear_l": (1.300, -.970), "rear_r": (-1.300, -.970)}
BASE, BRAND, NAME = "pickup", "Cauré", "Lavra"
GLASS_DEG, WIPE = dict(f=27.5, r=26.5), (92.0, 88.0)
CABIN_BOX = dict(middle=[0, 1.130, .280], half=[.790, .700, 1.180])
LOOKS = dict(
    paints=[dict(name="Reef white", color=[.760, .770, .760], flake=.05), dict(name="Basalt grey", color=[.075, .080, .088], flake=.65), dict(name="Clay orange", color=[.420, .105, .020], flake=.45), dict(name="Night black", color=[.010, .011, .013], flake=.35),
            dict(name="Pitanga red", color=[.300, .012, .012], flake=.55), dict(name="Lagoon blue", color=[.010, .070, .220], flake=.60), dict(name="Silver sand", color=[.420, .430, .440], flake=.85), dict(name="Forest green", color=[.018, .075, .045], flake=.50)],
    rims=[dict(name="Five, graphite", style="five", color=[.09, .09, .10]), dict(name="Five, bright", style="five", color=[.62, .63, .65])],
    interiors=first.LOOKS["interiors"], liveries=[])
HINGE_X = .888
HULL = dict(low=[(.85, .35, -2.60), (.85, .35, 2.50)], wide=[(.925, .80, -2.655), (.925, .80, 2.34), (.52, .78, 2.655)], belt=[(.880, 1.300, -2.655), (.865, 1.190, 1.32), (.58, 1.080, 2.58)], roof=[(.690, 1.770, -.80), (.665, 1.780, .60)])
FLEET_LAMPS, DOOR_HOLE, DISTANT_WHEEL = (.985, 1.070, .905, .985), (.858, .440, 1.230), (.402, .570)
BACK_FROM, LID_LIMB, PLATE_LIMB = -.60, 8, ()  # the gate drops; the plate stays on the bumper
_w, _z0, _z1, _y = BED
_box = [([(-_w, _y, _z0), (_w, _y, _z0), (_w, _y, _z1), (-_w, _y, _z1)][::-1], 0), ([(-_w, _y, _z0), (_w, _y, _z0), (_w, 1.31, _z0), (-_w, 1.31, _z0)][::-1], 0)] + [([(s * _w, _y, _z0), (s * _w, _y, _z1), (s * _w, 1.31, _z1), (s * _w, 1.31, _z0)][::-s], 0) for s in (1, -1)]


def fleet_extra(fl, b, level):
    """The open bed of the levels far away."""
    from fleet import quad
    for q in _box:
        quad(fl, *q)


def parts(listed, part, axes, nodes):
    """A gate that drops instead of one that rises."""
    return [q for q in listed if q["node"] != "tailgate"] + [part("dropgate", "hinge", (-1, 0, 0), open_deg=90, seconds=1.2)]


MORE = (box_, bumper)
