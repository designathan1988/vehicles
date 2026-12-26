"""The first SUV: upright, square-shouldered, clad in plastic round the arches. Drawn from stations (follow.py); its face is in rugged.py."""
import numpy as np
from bodies import caure_lume as first
from follow import Follow
from rugged import load_bay, nose, rails, skins  # this design's own steps

# (height, place along the car) at the 18 stations, nose to tail: the middle line and the shoulder
CENTRE = [(.932, 2.150), (1.012, 2.060), (1.052, 1.800), (1.078, 1.490), (1.100, 1.235), (1.126, 1.130), (1.370, .790), (1.592, .455), (1.658, .090),
          (1.676, -.420), (1.670, -.900), (1.650, -1.380), (1.630, -1.810), (1.594, -1.868), (1.566, -1.808), (1.375, -1.905), (1.190, -2.005), (1.125, -2.065)]
SHOULDER = [(.925, 1.985), (.972, 1.890), (.998, 1.670), (1.014, 1.390), (1.024, 1.120), (1.032, .900), (1.042, .590), (1.050, .270), (1.058, -.020),
            (1.066, -.420), (1.074, -.760), (1.080, -1.100), (1.084, -1.400), (1.084, -1.600), (1.082, -1.750), (1.072, -1.880), (1.056, -1.965), (1.036, -2.005)]
NOSE = [(.245, 2.105), (.310, 2.178), (.420, 2.202), (.540, 2.210), (.690, 2.212), (.800, 2.208), (.880, 2.194)]
TAIL = [(.285, -2.095), (.360, -2.170), (.500, -2.204), (.660, -2.200), (.712, -2.140), (.880, -2.118), (1.060, -2.086)]
ROWS = [(.250, .312, .410, .530, .680, .800, 0), (.285, .362, .505, .652, .715, .870, 0)]
F = Follow(first, CENTRE, SHOULDER, (1.058, 1.118, 1.185), ROWS, NOSE, TAIL, (.80, .85))


def cage():
    return F.cage()


HUBS, HUB_Y, ARCH, FLARE = (1.322, -1.314), .3705, .414, .0185
TYRE, RIM = (.3705, .235, .2413), "five"
WHEELS = {"wheel_fl": (.7925, .3705, 1.322), "wheel_fr": (-.7925, .3705, 1.322), "wheel_rl": (.7925, .3705, -1.314), "wheel_rr": (-.7925, .3705, -1.314)}
CORNER_F, CORNER_R = (.885, 1.93), (.905, -1.84)  # of the waist (x, z)


def lines(belt):
    """As in the first design: side (z, y), plan (x, z), front and rear (x, y), belt (way from the middle of the nose, height)."""
    from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view
    full = lambda half: half + [(-p[0],) + tuple(p[1:3]) for p in half[::-1]]
    L = {}
    circle = lambda z, y, r: [(z + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 97)[:-1]]
    L["arch_f"], L["arch_r"] = (Line(circle(z, HUB_Y, ARCH), side_view) for z in HUBS)
    top = [(.846, 1.082, .012), (.806, 1.117, .05), (.412, 1.346, .30), (.036, 1.484, .9), (-.482, 1.505, 1.2), (-.932, 1.493, .9), (-1.330, 1.470, .35), (-1.600, 1.345, .070), (-1.575, 1.180, .030)]
    L["dlo"] = Line(outline(top + [(-1.430, 1.166, .10), (-1.040, 1.136, .8), (-.268, 1.114, 1.5)]), side_view)
    L["door_f_low"] = Line(outline([(.860, 1.110, .015), (.872, .930, .4), (.838, .362, .055), (-.146, .362, .012), (-.150, 1.118, .5), (-.188, 1.62), (.212, 1.62), (.860, 1.24)]), side_view)
    L["door_r_low"] = Line(outline([(-.150, 1.118, .5), (-.146, .362, .012), (-.805, .362, .055), (-.822, .480, .30), (-.915, .680, .35), (-1.012, .880, .4), (-1.030, 1.120, .4), (-.975, 1.62), (-.188, 1.62)]), side_view)
    frame_or_low = Any(L["dlo"], Line([(3, 1.072), (.853, 1.075), (.716, 1.137), (.562, 1.194), (.31, 1.240), (-3, 1.240)], side_view, closed=False))
    L["door_f"], L["door_r"] = All(L["door_f_low"], frame_or_low, r=.012), All(L["door_r_low"], frame_or_low, r=.012)
    L["pane_f"] = Line(outline([(.634, 1.102, .012), (.634, 1.186, .02), (.400, 1.324, .25), (.036, 1.460, .9), (-.146, 1.474, .012), (-.122, 1.122, .012)]), side_view)
    L["pane_r"] = Line(outline([(-.222, 1.125, .012), (-.240, 1.478, .012), (-.560, 1.483, 1.5), (-.935, 1.470, .014), (-.962, 1.143, .012)]), side_view)
    L["pane_q"] = Line(outline([(-1.062, 1.158, .012), (-1.034, 1.464, .014), (-1.320, 1.446, .25), (-1.574, 1.330, .050), (-1.555, 1.198, .025), (-1.430, 1.185, .10)]), side_view)
    L["screen_f"] = Line(outline(full([(.355, 1.078, .8), (.616, .986, .5), (.737, .876, .030), (.693, .600, .9), (.646, .323, .035), (.355, .399, .9)])), plan_view)
    L["hood"] = Line(outline(full([(.545, 2.096, .35, .050), (.758, 2.004, .10), (.814, 1.804, .5), (.830, 1.347, 1.5), (.819, .922, .030), (.758, .939, .15), (.450, 1.102, .6)][::-1])), plan_view)
    L["hood"] = All(L["hood"], Half((0, -1, 0), -.86), r=0)
    L["tailgate_rear"] = Line(outline(full([(.620, .722, .05), (.650, .880, .3), (.758, 1.075, .20), (.775, 1.150, .15), (.735, 1.366, .5), (.690, 1.500, .3), (.680, 2.0)])), front_view)
    L["tailgate_top"] = Line([(-1.5, -1.620), (1.5, -1.620)][::-1], plan_view, closed=False)
    L["tailgate"] = All(L["tailgate_rear"], L["tailgate_top"], r=.03)
    L["screen_r"] = Line(outline(full([(.632, 1.185, .045), (.655, 1.262, .15), (.590, 1.480, .035), (.296, 1.520, .8)])), front_view)
    # the face, unrolled around the waist
    corner = belt.at(*CORNER_F)
    L["lamp_front"] = Line(outline([(.500, .800, .012), (.680, .792, .3), (corner + .010, .800, .14), (corner + .150, .842, .018), (corner + .125, .914, .025), (corner - .020, .908, .2), (.700, .901, .4), (.500, .900, .012)]), belt)
    L["bumper_f_top"] = Line([(-.5, 1.0), (.470, 1.0), (.492, .855), (corner - .08, .845), (corner + .005, .778), (corner + .07, .764), (corner + .50, .738)][::-1], belt, closed=False)
    L["grille_slot"] = Line(outline([(-.476, .742, .020), (-.410, .574, .035), (.410, .574, .035), (.476, .742, .020), (.468, .898, .014), (-.468, .898, .014)]), belt)
    L["intake"] = Line(outline([(-.500, .392, .030), (.500, .392, .030), (.470, .474, .030), (-.470, .474, .030)]), belt)
    L["vent"] = Line(outline([(corner - .245, .455, .022), (corner - .010, .470, .022), (corner + .010, .600, .022), (corner - .200, .600, .030)]), belt)
    L["lip_f"] = Line([(-3, .322), (9, .322)][::-1], side_view, closed=False)
    # the tail
    end, side = belt.far[-1], belt.at(*CORNER_R)
    L["lamp_rear"] = Line(outline([(end - .350, .962, .010), (end - .560, .955, .08), (end - .615, .800, .03), (side + .100, .776, .03), (side - .045, .800, .04), (side - .075, .985, .012), (side + .060, 1.004, .2), (end - .560, 1.008, .3), (end - .350, 1.006, .010)][::-1]), belt)
    L["bumper_r_top"] = Line([(side - .50, .690), (side - .06, .700), (side + .05, .710), (end - .5, .7165), (end + .5, .7165)][::-1], belt, closed=False)
    L["fog_rear"] = Line(outline([(side + .090, .520, .008), (side + .330, .532, .008), (side + .330, .556, .008), (side + .090, .548, .008)]), belt)
    L["plate_nook"] = Line(outline(full([(.285, .786, .02), (.270, .938, .02)])), front_view)
    L["cowl"] = Line(outline(full([(.450, .935), (.742, .843), (.815, .889), (.805, .961), (.711, 1.022), (.450, 1.148), (.178, 1.187)])), plan_view)
    L["fender"] = Line([(.908, 3), (.908, 1.092), (.845, 1.066), (.708, 1.066)], side_view, closed=False)
    L["fuel"] = Line(outline([(-1.235, .880, .03), (-1.235, 1.010, .03), (-1.370, 1.014, .03), (-1.370, .884, .03)]), side_view)
    L["sill"] = Line([(-3, .3585), (3, .3585)][::-1], side_view, closed=False)
    L["diffuser"] = Line([(side - .6, .28), (side - .02, .350), (end - .55, .405), (end + 1, .405)][::-1], belt, closed=False)
    # plastic round the arches and along the foot of the body; it climbs to the corners of the bumpers
    foot = Line([(-3, .455), (corner - .40, .500), (corner - .235, .628), (corner + .10, .640), (corner + .60, .470), (side - .60, .470), (side - .10, .600), (end - .60, .590), (end + 3, .590)][::-1], belt, closed=False)
    L["clad"] = Any(Any(Grow(L["arch_f"], .064), Grow(L["arch_r"], .064), r=0), foot, r=.02)
    return L


HANDLES = [(-.022, .978), (-.888, .990)]
HINGE = {"door_f": (.862, .80), "door_r": (-.156, .80)}
HINGE_Y, FRAME_Y = (.50, .92), 1.118
LATCH = {"door_f": (-.150, .90), "door_r": (-1.010, .90)}
GLASS_AXIS = (-.057, .800)
HOOD_PIVOT, GATE_PIVOT = (1.076, .916), (1.606, -1.640)
PLATE_F, PLATE_R, STOP_Y, MARK_R = .640, .862, 1.548, 1.040
EXHAUST = (-.52, .305, -2.150)
MIRROR = (.724, 1.114)
AERIAL = -1.44
COWL_VENTS = [1.130, 1.102, 1.024, .930]
ROOF_SEAM = [(.664, .333), (.671, -.008), (.671, -.611), (.669, -1.056), (.664, -1.610)]
HOOD_POCKETS = [[(.119, 1.824, .06), (.593, 1.776, .07), (.664, 1.451, .08), (.119, 1.511, .06)], [(.119, 1.450, .05), (.652, 1.389, .07), (.652, 1.203, .07), (.119, 1.290, .05)]]
HOOD_PAD = [(-.474, 1.686, .06), (.474, 1.686, .06), (.521, 1.246, .06), (-.521, 1.246, .06)]
WIPERS = {"wiper_l": ((.664, .987), [(.557, 1.001), (.237, 1.064), (-.119, 1.073)], .46), "wiper_r": ((-.059, 1.130), [(-.154, 1.073), (-.427, 1.039), (-.646, .944)], .46)}


def belt_way(name):
    return [(.814, 1.0735), (.502, 1.0885), (.140, 1.0985), (-.1445, 1.1050)] if name == "door_f" else [(-.1560, 1.1053), (-.602, 1.1140), (-1.020, 1.1265)]


def lamp_guides(belt):
    c = belt.at(*CORNER_F)
    return dict(drl=[(.515, .8130), (.515, .8860), (.700, .8880), (c - .02, .8950), (c + .105, .9000)], turn=[(.560, .8090), (.700, .8070), (c - .01, .8130), (c + .110, .8460)], low=(.665, .8480), high=(.790, .8490))


def tail_guides(belt):
    from skin import Line, outline
    end, side = belt.far[-1], belt.at(*CORNER_R)
    box = lambda u0, u1, y0, y1, r=.006: Line(outline([(u0, y0, r), (u1, y0, r), (u1, y1, r), (u0, y1, r)]), belt)
    bow = Line(outline([(side - .06, .982, .01), (end - .36, .982, .01), (end - .36, 1.000, .01), (side - .06, 1.000, .01)]), belt)
    hook = Line(outline([(side - .030, .800, .01), (side - .005, .795, .01), (side - .025, .975, .01), (side - .052, .975, .01)]), belt)
    return {"vehicle": [("lamp_tail", bow, .010), ("lamp_tail", hook, .010), ("lamp_brake", box(side + .030, end - .30, .9150, .9620), .014), ("lamp_turn_l", box(side + .040, end - .30, .8620, .9000), .014), ("lamp_reverse", box(side + .055, end - .30, .8130, .8470), .014)],
            "tailgate": [("lamp_tail", bow, .010)]}


def gate_card():
    from panel import Relief
    from skin import Line, front_view, outline
    grip = Line(outline([(.10, .825, .02), (.26, .825, .02), (.26, .885, .02), (.10, .885, .02)]), front_view)
    field = Line(outline([(-.54, .84, .05), (.54, .84, .05), (.62, 1.09, .06), (-.62, 1.09, .06)]), front_view)
    return [Relief(field, [(-.06, .016), (-.02, .012), (.0, 0)]), Relief(grip, [(-.02, -.022), (-.008, -.016), (.002, 0)])]


# ---------------------------------------------------------------- inside: the first cabin, higher, longer and wider
RISE, TRIM_RISE, AHEAD = .120, .135, .125
HIP_F, HIP_R, FLOOR = (.365, .603, .295), (.365, .620, -.550), .420
CABIN, HEADLINER = (1.140, -1.600), [(-.620, .420, .06), (.620, .420, .06), (.630, -1.690, .06), (-.630, -1.690, .06)]
CLUSTER, SCREEN = (.365, 1.017, .772), (0.0, .950, .728)  # in the first cabin's own space, as FIT carries them
CARD = {"door_f": (.812, -.110), "door_r": (-.195, -.970)}
PULL, RELEASE, SPEAKER = {"door_f": .390, "door_r": -.500}, {"door_f": .600, "door_r": -.300}, {"door_f": .600, "door_r": -.430}
INNER_MIRROR, DOME, GRABS = (0.0, 1.475, .455), .250, ((.225, 1.515), (-.495, 1.525))
BELTS = ((-.150, 1.290, .530), (-1.020, 1.300))
BAY = (.720, -.810, -2.040)
BAY_SIDE, SHELF = (.605, .150), (1.045, -.965, -1.700)  # inner wall and ledge (x); the cover: height, front, rear
_CABIN = dict(dx=.055, x0=.45, x1=.68, dy=.120, z=[(0, .125)])
FIT = dict(
    floor=dict(_CABIN, dx=.075, use=dict(FLOOR=.300)), dash=dict(dx=.085, x0=.45, x1=.68, dy=.143, z=[(.740, .872), (.985, 1.165)]), console=dict(_CABIN, dx=0),
    bench=dict(dx=0, dy=.120, z=[(0, .090)], use=dict(HIP_R=(.365, .500, -.640))),
    pan=dict(dx=.05, dy=.065, z=[(-2.10, -2.30), (-1.84, -2.03), (-1.60, -1.62), (1.50, 1.52), (1.90, 2.08), (2.10, 2.28)], use=dict(EXHAUST=(-.52, .240, -1.960))),
    suspension=dict(dx=.035, x0=.45, x1=.62, dy=.0521, use=dict(HUB_Y=.3184)),
    bay=dict(dx=.120, x0=.44, x1=.62, dy=.118, z=[(1.0, 1.125), (1.18, 1.322), (1.85, 2.010)], use=dict(HUBS=(1.1775, -1.3525))))
WELLS, WIDE = (.605, .620), 1.067

ENTER = {"driver": (1.300, -.295), "front": (-1.300, -.295), "rear_l": (1.280, -1.080), "rear_r": (-1.280, -1.080)}
BASE, BRAND, NAME = "suv", "Cauré", "Serra"
GLASS_DEG, WIPE = dict(f=27.5, r=26.5), (92.0, 88.0)
CABIN_BOX = dict(middle=[0, 1.060, -.050], half=[.790, .690, 1.130])
LOOKS = dict(
    paints=[dict(name="Forest green", color=[.018, .075, .045], flake=.50), dict(name="Clay orange", color=[.420, .105, .020], flake=.45), dict(name="Reef white", color=[.760, .770, .760], flake=.05), dict(name="Basalt grey", color=[.075, .080, .088], flake=.65),
            dict(name="Dune beige", color=[.330, .270, .190], flake=.40), dict(name="Night black", color=[.010, .011, .013], flake=.35), dict(name="Lagoon blue", color=[.010, .070, .220], flake=.60), dict(name="Silver sand", color=[.420, .430, .440], flake=.85)],
    rims=[dict(name="Five, graphite", style="five", color=[.09, .09, .10]), dict(name="Five, bright", style="five", color=[.62, .63, .65])],
    interiors=first.LOOKS["interiors"], liveries=[])
HINGE_X = .888
HULL = dict(low=[(.85, .25, -2.05), (.85, .25, 2.05)], wide=[(.925, .70, -2.17), (.925, .70, 1.88), (.52, .66, 2.20)], belt=[(.865, 1.090, -2.02), (.865, 1.080, .98), (.58, .950, 2.13)], roof=[(.665, 1.615, -1.80), (.660, 1.655, .30)])


GRILLE_BARS = [(.625, .415, None), (.690, .440, None), (.755, .458, "chrome"), (.820, .455, None), (.872, .452, None)]
INTAKE_BARS = [(.415, .498), (.450, .486)]
MARK_F, SKID = .800, .345
RAILS, RAIL_UP = [(.655, .170), (.668, -.40), (.668, -1.00), (.660, -1.560)], .040


def fogs(belt):
    c = belt.at(*CORNER_F)
    return [(c - .150, .530), (c - .060, .534)]
FLEET_LAMPS, DOOR_HOLE = (.855, .905, .800, .855), (.858, .420, 1.100)
DISTANT_WHEEL = (.384, .545)
MORE = (rails,)
