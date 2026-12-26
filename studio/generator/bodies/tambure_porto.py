"""Tamburé Porto 11: a medium cab-over truck with a box. The cab is one smooth surface; rows run up the face, stations run back along the side."""
import numpy as np
from surface import Cage

# rows from the bumper's lower edge up to the roof's rim:
# height, nose on the middle, how far it falls back towards the corner, half width, height added on the middle, foot of the back wall
ROWS = [(.330, 4.070, .060, .930, .000, 2.330), (.385, 4.205, .062, 1.020, .000, 2.262), (.520, 4.252, .064, 1.056, .000, 2.246), (.690, 4.262, .066, 1.064, .000, 2.244), (.900, 4.258, .070, 1.066, .000, 2.244),
        (1.140, 4.240, .076, 1.066, .000, 2.244), (1.330, 4.212, .084, 1.064, .000, 2.244), (1.470, 4.172, .094, 1.058, .000, 2.244), (1.760, 4.076, .112, 1.036, .004, 2.246), (2.060, 3.970, .128, 1.006, .010, 2.250),
        (2.270, 3.884, .136, .978, .020, 2.258), (2.390, 3.800, .136, .938, .030, 2.300)]
ACROSS = (0, .30, .56, .755, .885)     # the lines of the face, share of the half width
BACK = (0, .13, .33, .56, .78, .915)   # stations of the side between the corner and the back wall, share of the way


def cage():
    front, side, rear = [], [], []
    for y, z, fall, w, up, back in ROWS:
        f = [(a * w, y + up * (1 - a ** 2), z - fall * (a / .885) ** 2.3) for a in ACROSS]
        nose = f[-1][2]
        corner = (w - .042, y, nose - .062)
        front.append(f + [corner])
        long = corner[2] - back
        s = [corner] + [(w - (.004 if k == 1 else 0), y, corner[2] - long * BACK[k] - (.045 if k == 1 else 0)) for k in range(1, 6)] + [(w - .020, y, back + .010)]
        side.append(s)
        rear.append([(a * w, y + up * (1 - a ** 2), back) for a in ACROSS] + [s[-1]])
    front, side, rear = (np.array(q, float) for q in (front, side, rear))   # by rows first
    # the roof: stations from its front rim to the back wall, lines from the middle to the rim
    rim = side[-1]
    lift = (0, .066, .094, .100, .094, .070, 0)
    top = []
    for i, r in enumerate(rim):
        w = r[0]
        if i == 0:
            top.append(front[-1])
            continue
        if i == len(rim) - 1:
            top.append(rear[-1])
            continue
        ahead = front[-1][:5, 2] - front[-1][4, 2] if i == 1 else np.zeros(5)
        top.append([(a * ROWS[-1][3], r[1] + .030 + lift[i] * (1 - .55 * a ** 2.6), r[2] + ahead[k] * .8) for k, a in enumerate(ACROSS)] + [tuple(r)])
    return Cage(np.array(top, float), side.transpose(1, 0, 2), front.transpose(1, 0, 2), rear.transpose(1, 0, 2))


HUB_F, HUB_R, HUB_Y, ARCH = 2.9825, -1.6175, .3985, .500
HUBS = (HUB_F,)


def lines(belt):
    """Side: (z, y). Face and back: (x, y). Belt: (way from the middle of the nose, height)."""
    from skin import All, Grow, Half, Line, Out, front_view, outline, side_view
    full = lambda half: half + [(-p[0],) + tuple(p[1:3]) for p in half[::-1]]
    ahead, behind = Half((0, 0, -1), -3.40), Half((0, 0, 1), 2.60)
    L = {}
    L["arch_f"] = Line([(HUB_F + ARCH * np.cos(a), HUB_Y + ARCH * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 121)[:-1]], side_view)
    L["door"] = Line(outline([(3.955, .966, .035), (3.952, 1.420, .06), (3.930, 1.520, .30), (3.668, 2.256, .055), (2.898, 2.286, .050), (2.880, .966, .045)]), side_view)
    L["dlo"] = Line(outline([(3.885, 1.565, .020), (3.655, 2.205, .040), (2.930, 2.232, .035), (2.924, 1.660, .020), (3.40, 1.632, .30), (3.62, 1.575, .16)]), side_view)
    L["pane"] = Line(outline([(3.815, 1.598, .016), (3.622, 2.172, .030), (2.966, 2.196, .030), (2.962, 1.692, .016), (3.41, 1.664, .30), (3.63, 1.607, .16)]), side_view)
    L["pane_q"] = Line(outline([(2.800, 1.700, .045), (2.800, 2.165, .045), (2.450, 2.150, .045), (2.450, 1.718, .045)]), side_view)
    L["screen_line"] = Line(outline(full([(.935, 1.488, .070), (.902, 1.80, .5), (.840, 2.232, .080), (.42, 2.262, .9)])), front_view)
    L["screen"] = All(L["screen_line"], ahead, r=0)
    # what lies ahead of the door, by height
    L["cowl"] = Line(outline([(3.5, 1.402), (5, 1.402), (5, 1.75), (3.90, 1.560), (3.5, 1.560)]), side_view)
    L["cheek"] = Line(outline([(3.9575, .672), (5, .672), (5, 1.398), (3.9575, 1.398)]), side_view)
    L["bumper"] = Line(outline([(3.932, .300), (5, .300), (5, .668), (3.932, .668)]), side_view)
    L["lip"] = Line(outline([(3.932, .300), (5, .300), (5, .432), (3.932, .432)]), side_view)
    L["skirt"] = Line(outline([(2.20, .962), (2.20, .912), (2.44, .912, .03), (2.475, .740, .02), (2.60, .37), (3.928, .37), (3.928, .962)]), side_view)
    L["well"] = Line(outline([(3.880, .440, .030), (3.880, .905, .035), (3.560, .905, .060), (3.548, .440, .030)]), side_view)
    L["low"] = Line([(-9, .966), (9, .966)][::-1], side_view, closed=False)   # the shell is above
    L["flap"] = All(Line(outline(full([(.700, .672, .02), (.800, .930, .15), (.835, 1.398, .02)])), front_view), ahead, r=0)
    L["grille"] = All(Line(outline(full([(.505, .705, .030), (.625, .905, .060), (.560, 1.145, .045)])), front_view), ahead, r=0)
    u = belt.at
    c = u(1.0, 4.09)
    L["corner"] = c
    L["lamp"] = Line(outline([(.770, .742, .018), (c - .02, .722, .10), (c + .100, .742, .05), (c + .150, .838, .020), (c + .120, .912, .030), (c - .06, .900, .20), (.835, .862, .020)]), belt)
    L["intake"] = Line(outline([(-.560, .470, .030), (.560, .470, .030), (.500, .615, .030), (-.500, .615, .030)]), belt)
    L["fog"] = Line(outline([(.690, .488, .020), (c - .085, .496, .020), (c - .060, .575, .020), (.660, .588, .020)]), belt)
    return L


# ---------------------------------------------------------------- the cab
FLOOR = 1.000
HIP = (.520, 1.475, 3.215)
HANDLES = [(2.995, 1.375)]
HINGE = {"door": (3.948, 1.20)}
HINGE_Y, LATCH = (1.10, 1.42), (2.886, 1.30)
CLUSTER, SCREEN = (.520, 1.560, 3.885), (-.045, 1.505, 3.835)
WIPERS = {"wiper_l": ((.690, 1.452), [(.600, 1.520), (.18, 1.530), (-.16, 1.528)], .50), "wiper_r": ((-.060, 1.452), [(-.160, 1.520), (-.50, 1.522), (-.865, 1.516)], .52)}
WIPE = (92.0, 88.0)
GLASS_DEG = dict(f=0, r=0)
GLASS_DOWN = .560
HINGE_X = 1.055

TYRE, RIM = (.3985, .235, .2223), "steel"
WHEELS = {"wheel_fl": (.8915, .3985, 2.9825), "wheel_fr": (-.8915, .3985, 2.9825), "wheel_rl": (.8375, .3985, -1.6175), "wheel_rr": (-.8375, .3985, -1.6175)}
TWIN = .280
ENTER = {"driver": (1.450, 2.660), "front": (-1.450, 2.660)}
BOX = dict(front=2.095, rear=-4.2425, bottom=.880, top=3.100, half=1.095)
BAY = (1.030, 2.00, -4.10)

KIND = "box"
BASE, BRAND, NAME = "truck", "Tamburé", "Porto 11"
CABIN_BOX = dict(middle=[0, 1.70, 3.15], half=[1.02, .78, .92])
LOOKS = dict(
    paints=[dict(name="Sand white", color=[.740, .745, .730], flake=.05), dict(name="Harbour blue", color=[.012, .075, .240], flake=.40), dict(name="Guava red", color=[.330, .016, .016], flake=.35), dict(name="Basalt grey", color=[.085, .090, .098], flake=.60),
            dict(name="Cane green", color=[.020, .105, .055], flake=.40), dict(name="Ipê yellow", color=[.640, .350, .020], flake=.20), dict(name="Silver river", color=[.420, .430, .440], flake=.85), dict(name="Clay orange", color=[.520, .130, .018], flake=.25)],
    rims=[dict(name="Steel, silver", style="steel", color=[.56, .57, .58]), dict(name="Steel, white", style="steel", color=[.78, .78, .76]), dict(name="Steel, graphite", style="steel", color=[.10, .10, .11])],
    interiors=[dict(name="Graphite", leather=[.030, .030, .032], fabric=[.070, .075, .085], thread=[.30, .32, .36]), dict(name="Earth", leather=[.075, .055, .042], fabric=[.150, .120, .090], thread=[.45, .36, .26]), dict(name="Blue night", leather=[.026, .030, .042], fabric=[.040, .065, .120], thread=[.22, .34, .55])],
    liveries=[])
NEAR_SHARE = {"under.frame": 6.0, "under.axles": 7.0, "truck.tanks": 5.0, "truck.rear_end": 2.4, "out.trim": 5.0, "out.grab": 1.0, "out.mirrors": 2.6, "wheels": 2.6, "body.cargo_box": 6.0, "body.cargo_doors": 2.0, "body.lockers": 2.5, "body.rear_locker": 3.0, "body.roof_deck": 2.5, "body.compactor": 2.5, "body.hopper": 4.0, "body.hopper_leaves": 3.0, "out.edge": 4.5}
FEWER_NEAR = {}


def wheels(model, style, near=False):
    import truck_parts
    truck_parts.wheels(model, WHEELS, TYRE, TWIN, near)


def parts(usual, part, axes, nodes):
    import truck_parts
    return truck_parts.entry_parts(usual, part, axes, nodes, GLASS_DOWN)
