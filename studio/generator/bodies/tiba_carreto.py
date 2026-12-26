"""The van: one box, high roof, sliding door on the kerb side, two leaves behind. The cage is drawn by a few laws instead of tables: metres, Y up, +Z ahead."""
import numpy as np
from surface import Cage

BASE, BRAND, NAME = "van", "Tiba", "Carreto"
STEPS = ("van_under", "van_cabin")  # besides the outside, which van_body dresses
DRESS = "van_body"
SERVICE = None  # or ambulance, courier: see van_service

# along the car: middle line (z, y), the side's z, half width in plan, height of the shoulder, share of greenhouse
ZC = [2.440, 2.360, 2.235, 2.085, 1.955, 1.860, 1.560, 1.240, .985, .740, .300, -.400, -1.200, -1.900, -2.260, -2.400, -2.478, -2.500]
YC = [1.012, 1.052, 1.102, 1.158, 1.206, 1.250, 1.540, 1.852, 2.092, 2.212, 2.288, 2.306, 2.306, 2.305, 2.292, 2.266, 2.204, 2.110]
ZS = [2.215, 2.125, 2.005, 1.865, 1.725, 1.620, 1.360, 1.085, .845, .620, .240, -.440, -1.220, -1.900, -2.250, -2.385, -2.463, -2.490]
PLAN = [.905, .950, .982, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, .998, .990, .965, .925]
SHOULDER = [.868, .905, .950, 1.000, 1.040, 1.066, 1.106, 1.134, 1.150, 1.160, 1.168, 1.170, 1.170, 1.170, 1.166, 1.162, 1.158, 1.154]
GREEN = [0, 0, 0, 0, 0, .10, .50, .82, .97, 1, 1, 1, 1, 1, 1, 1, 1, 1]
# across: half widths of the lines and how far they lie under the middle, on the hood and on the roof
X_HOOD, X_ROOF = [0, .32, .60, .765, .850, .912, .970, 1.012], [0, .34, .62, .775, .868, .924, .984, 1.018]
D_HOOD, D_ROOF = [0, -.004, -.018, -.040, -.066], [0, -.004, -.022, -.054, -.122]
LEAN = [0, .04, .17, .42, .62, .82, .94, 1]
# the wall under the shoulder: share of the height and half width
WALL_Y = [0, .10, .235, .41, .61, .79, .905]
WALL_X = [.962, 1.000, 1.018, 1.024, 1.025, 1.024, 1.021]
NOSE = [.018, .068, .092, .094, .084, .064, .036]  # how far the nose stands ahead of the hood's edge, bottom up
SILL_Y = .262
TAIL_Y = [0, .07, .17, .36, .62, .85, .955]


def cage():
    top, side = np.zeros((18, 8, 3)), np.zeros((18, 8, 3))
    for i in range(18):
        g, w = GREEN[i], PLAN[i]
        x = np.array(X_HOOD) * (1 - g) + np.array(X_ROOF) * g
        d = np.array(D_HOOD) * (1 - g) + np.array(D_ROOF) * g
        rail, low = YC[i] + d[4], SHOULDER[i]
        y = np.concatenate([YC[i] + d[:4], [rail, rail + (low - rail) * (.28 * (1 - g) + .14 * g), rail + (low - rail) * (.62 * (1 - g) + .54 * g), low]])
        z = ZC[i] + (ZS[i] - ZC[i]) * np.array(LEAN)
        top[i] = np.column_stack([x * w, y, z])
        for r in range(7):
            side[i, r] = (WALL_X[r] * w, SILL_Y + (low - SILL_Y) * WALL_Y[r], ZS[i])
        side[i, 7] = top[i, 7]
    front, rear = np.zeros((8, 8, 3)), np.zeros((8, 8, 3))
    for j in range(7):
        e, q = top[0, j], top[17, j]
        t = LEAN[j]
        for r in range(7):
            front[j, r] = (e[0] * [.97, .99, 1, 1, 1, 1, 1][r], .245 + (e[1] - .245) * WALL_Y[r], e[2] + NOSE[r] * (1 - t * t * .75))
            rear[j, r] = (q[0] * .985, .440 + (q[1] - .440) * TAIL_Y[r], q[2] - [-.03, .0, .010, .012, .012, .010, .006][r])
    side[17, :7, 1] = SILL_Y + (SHOULDER[17] - SILL_Y) * np.array(WALL_Y)
    c = Cage(top, side, front, rear)
    return c



HUBS, HUB_Y, ARCH = (1.644, -1.538), .3494, .405
SLIDE = (.4756, -.790)  # front and rear edge of the sliding door (z)


def lines(belt):
    """Outlines in flat views. Side: (z, y). Plan: (x, z). Front and rear: (x, y). Belt: (way from the middle of the nose, height)."""
    from skin import All, Half, Line, front_view, outline, plan_view, side_view
    full = lambda half: half + [(-p[0],) + tuple(p[1:3]) for p in half[::-1]]
    side = lambda pts: Line(outline(pts), side_view)
    L = {}
    circle = lambda z, y, r: [(z + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 97)[:-1]]
    L["arch_f"], L["arch_r"] = Line(circle(HUBS[0], HUB_Y, ARCH), side_view), Line(circle(HUBS[1], HUB_Y, ARCH), side_view)
    # front door: along the wheel arch, up the pillar of the screen, under the roof's edge
    bow = [(1.644 - .455 * np.sin(np.radians(a)), .349 + .455 * np.cos(np.radians(a)), .10) for a in (16, 30, 45, 60, 74)]
    L["door_f"] = side([(1.592, 1.205, .05), (1.600, .835, .05), *bow, (1.190, .345, .05), (.4796, .345, .02), (.4796, 2.050, .05), (.640, 2.036, .10), (.800, 1.972, .15), (1.000, 1.822, .3), (1.200, 1.634, .3), (1.400, 1.436, .2), (1.540, 1.296, .06)])
    L["pane_f"] = side([(1.488, 1.262, .035), (.545, 1.262, .035), (.545, 1.988, .06), (.655, 1.972, .10), (.810, 1.904, .15), (1.000, 1.758, .3), (1.200, 1.570, .3), (1.400, 1.374, .2)])
    L["slide"] = side([(SLIDE[0], .345, .02), (SLIDE[1], .345, .06), (SLIDE[1], 2.075, .07), (SLIDE[0], 2.056, .05)])
    L["pane_s"] = side([(.385, 1.262, .06), (-.700, 1.262, .06), (-.700, 1.990, .07), (.385, 1.988, .07)])
    # where a window could be: pressed fields in the blind panels
    L["blank_1"] = side([(.330, 1.262, .06), (-.760, 1.262, .06), (-.760, 1.985, .07), (.330, 1.985, .07)])
    L["blank_2"] = side([(-.925, 1.262, .06), (-2.215, 1.262, .06), (-2.180, 1.960, .07), (-.925, 1.985, .07)])
    L["rail"] = side([(-.830, 1.128, .012), (-2.260, 1.128, .012), (-2.260, 1.166, .012), (-.830, 1.166, .012)])
    L["fuel"] = side([(.395, .600, .03), (.235, .600, .03), (.235, .760, .03), (.395, .760, .03)])
    ahead = Half((0, 0, -1), -.5)
    L["screen_f"] = Line(outline(full([(0, 1.872), (.45, 1.842), (.812, 1.712, .050), (.785, 1.10), (.742, .842, .07), (.40, .915), (0, .948)][1:-1])), plan_view)
    L["hood"] = All(Line(outline(full([(.50, 2.384, .5, .020), (.752, 2.266, .16), (.858, 2.085, .3), (.880, 1.890, .3), (.846, 1.782, .040), (.45, 1.902, .6)][::-1])), plan_view), Half((0, -1, 0), -.80), r=0)
    L["cowl"] = Line(outline(full([(.45, 1.93), (.856, 1.80), (.860, 1.69), (.70, 1.60), (.35, 1.74)])), plan_view)
    L["fender"] = Line([(3, 1.208), (1.50, 1.208)], side_view, closed=False)
    # nose
    u = belt.at
    L["lamp_front"] = Line(outline([(.560, .812, .014), (.80, .800, .3), (1.000, .796, .20), (1.300, .838, .020), (1.225, .892, .06), (1.05, .926, .25), (.80, .946, .3), (.572, .944, .014)]), belt)
    L["grille_slot"] = Line(outline([(-.544, .812, .012), (.544, .812, .012), (.556, .944, .012), (-.556, .944, .012)]), belt)
    L["bumper_f_top"] = Line([(-.5, .688), (.62, .688), (.78, .664), (3, .664)][::-1], belt, closed=False)
    L["intake"] = Line(outline([(-.640, .365, .03), (.640, .365, .03), (.590, .560, .04), (-.590, .560, .04)]), belt)
    L["vent"] = Line(outline([(.760, .400, .03), (.985, .420, .03), (.965, .555, .03), (.745, .560, .03)]), belt)
    # tail
    L["leaf"] = Line(outline(full([(.888, .560, .035), (.893, 1.150), (.872, 1.600), (.842, 1.920), (.812, 2.072, .060), (.30, 2.096)])), front_view)
    L["pane_l"] = Line(outline([(.085, 1.262, .05), (.798, 1.262, .05), (.768, 1.940, .06), (.085, 1.962, .05)]), front_view)
    L["lamp_rear"] = Line(outline([(5.600, .985, .02), (6.2, .985, .01), (6.2, 1.560, .01), (5.625, 1.560, .03)]), belt)
    L["bumper_r_top"] = Line([(4.9, .545), (9, .545)][::-1], belt, closed=False)
    L["sill"] = Line([(-3, .338), (3, .338)][::-1], side_view, closed=False)
    L["plate_nook"] = Line(outline([(8, 8), (9, 8), (9, 9), (8, 9)]), front_view)  # its plate sits on the bumper
    L["roof_ribs"] = [Line(outline([(-.600, z - .115, .05), (.600, z - .115, .05), (.600, z + .115, .05), (-.600, z + .115, .05)]), plan_view) for z in (.24, -.30, -.84, -1.38, -1.92)]
    return L


HANDLES = [(.600, 1.060)]
SLIDE_HANDLE = (.365, 1.060)
HINGE = {"door_f": (1.588, .95)}
HINGE_Y = (.905, 1.140)
LATCH = (.4796, 1.050)
HOOD_PIVOT = (1.236, 1.858)
LEAF_PIVOT = (.899, -2.5045)  # x, z
PLATE_F, PLATE_R = .470, .425
EXHAUST = (-.62, .255, -2.300)
MIRROR = (1.455, 1.300)
AERIAL = .560
PULL_Y = 1.055

# ---------------------------------------------------------------- inside
HIP_F, FLOOR = (.4375, .875, 1.031), .400
BULKHEAD = .420  # z of the wall behind the seats
CLUSTER, SCREEN = (.4375, 1.298, 1.648), (0.0, 1.222, 1.633)
WHEEL_AT, WHEEL_TILT, WHEEL_R = (0, .240, .452), .72, .195  # hub from the hip; fitted to the hands of the man and the woman in cabDrive
LOAD = (.560, .395, -2.440)  # load floor: height, front, rear
INNER_MIRROR = None

TYRE, RIM = (.3494, .225, .2032), "steel"
WHEELS = {"wheel_fl": (.875, .3494, 1.644), "wheel_fr": (-.875, .3494, 1.644), "wheel_rl": (.875, .3494, -1.538), "wheel_rr": (-.875, .3494, -1.538)}
ENTER = {"driver": (1.420, .360), "front": (-1.420, .360)}
CLIPS, BOARDING = dict(driver="cabDrive", front="cabRide"), "van_boarding"
FEWER_NEAR = dict(carpet="plastic")  # the near level has to make do with 26 materials
PULL_Z, RELEASE_Z = 1.190, 1.400
BAY = (.560, .395, -2.440)
CABIN_BOX = dict(middle=[0, 1.36, .98], half=[.93, .84, .62])
GLASS_DEG = dict(f=4.95, r=0)
GLASS_AXIS = (-4.290, 1.042)  # the panes ride on a barrel around this line (x, y)
WIPE = (84.0, 84.0)
# pivot (x, z), the blade's way on the glass (x, z), share of the blade where the arm holds it
WIPERS = {"wiper_l": ((.640, 1.838), [(.590, 1.822), (.24, 1.848), (-.06, 1.842)], .48), "wiper_r": ((-.080, 1.898), [(-.130, 1.845), (-.42, 1.822), (-.690, 1.732)], .48)}
LOOKS = dict(
    paints=[dict(name="Salt white", color=[.760, .770, .760], flake=.05), dict(name="Silver sand", color=[.420, .430, .440], flake=.85), dict(name="Basalt grey", color=[.075, .080, .088], flake=.65), dict(name="Lagoon blue", color=[.010, .070, .220], flake=.60),
            dict(name="Pitanga red", color=[.300, .012, .012], flake=.40), dict(name="Night black", color=[.010, .011, .013], flake=.35), dict(name="Courier yellow", color=[.640, .360, .012], flake=.05)],
    rims=[dict(name="Steel, silver", style="steel", color=[.42, .43, .45]), dict(name="Steel, black", style="steel", color=[.030, .030, .032])],
    interiors=[dict(name="Graphite", leather=[.026, .025, .026], fabric=[.060, .062, .068], thread=[.340, .330, .310]), dict(name="Navy", leather=[.022, .024, .032], fabric=[.030, .048, .085], thread=[.30, .34, .42])],
    liveries=[])



def parts(parts, part, axes, nodes):
    """What opens on a van: two doors, the sliding door that first steps out of its frame, two leaves behind and the hood."""
    parts = [p for p in parts if p["node"] not in ("door_rl", "door_rr", "glass_rl", "glass_rr", "tailgate")]
    parts += [part("door_slide_r", "slide", (0, 0, -1), open_m=1.20, first=[-.080, 0, 0], seconds=1.5)]
    parts += [part("cargo_l", "hinge", (0, -1, 0), open_deg=90, seconds=1.4), part("cargo_r", "hinge", (0, 1, 0), open_deg=90, seconds=1.4)]
    return parts


HINGE_X = 1.012  # half width at the doors' hinges
# the hull of the farthest level, left half: (x, y, z) at the tail, the wing and the nose
HULL = dict(low=[(.98, .27, -2.44), (.98, .27, 2.20)], wide=[(1.022, .80, -2.49), (1.022, .80, 2.02), (.60, .70, 2.50)], belt=[(1.010, 1.24, -2.49), (1.005, 1.24, 1.64), (.60, 1.03, 2.38)], roof=[(.86, 2.27, -2.42), (.84, 2.22, .80)])



FLEET_SWAP = {(14, 1): 1, (14, -1): 4}  # the sliding door's pane is on the kerb side alone


def fleet_zones(b, level):
    """(field, part) and (field, movement) for the levels drawn far away."""
    from skin import All, Grow, Half, Line, Out, outline
    L = b.L
    rear, front = Half((0, 0, 1), -1.9), Half((0, 0, -1), -1.6)
    box = lambda u0, u1, y0, y1: Line(outline([(u0, y0), (u1, y0), (u1, y1), (u0, y1)]), b.belt)
    lamp = All(L["lamp_rear"], Out(All(L["leaf"], rear, r=0)), r=0)
    dark = [(All(L["bumper_f_top"], front, r=0), 0), (All(L["bumper_r_top"], Half((0, 0, 1), -1.6), r=0), 0)]
    if level != "medium":
        return [(L["lamp_front"], 2), (lamp, 3), (L["screen_f"], 4), (L["pane_f"], 4), (All(L["pane_l"], rear, r=0), 4), *dark], []
    rest = [(All(L["lamp_front"], box(1.080, 3, 0, 2), r=0), 8), (All(lamp, box(4, 9, 1.163, 1.297), r=0), 8), (All(lamp, box(4, 9, 1.066, 1.163), r=0), 12), (L["lamp_front"], 2), (lamp, 3), (L["screen_f"], 4), (Grow(L["pane_f"], .008), 4), (L["pane_s"], 14), (All(L["pane_l"], rear, r=0), 4),
            (L["grille_slot"], 7), *dark, (All(L["sill"], Half((0, 0, 1), 1.6), Half((0, 0, -1), 1.6), r=0), 0)]
    return rest, [(All(L["hood"], front, r=0), 5), (All(L["leaf"], rear, r=0), 9), (L["door_f"], 2)]


def fleet_inside(fl, b, quad):
    """What the open kerb door and the open leaves uncover, and the plates."""
    z0, z1, x = .48, 1.54, .86
    hinge = (-HINGE_X, HINGE["door_f"][0])
    quad(fl, [(-.40, .42, z0), (-.40, .42, z1), (-.40, 1.95, z1 - .50), (-.40, 1.95, z0)], 10)
    quad(fl, [(-1.0, .41, z0), (-1.0, .41, z1), (-.40, .42, z1), (-.40, .42, z0)], 10)
    quad(fl, [(-.985, .37, z0), (-.985, 1.22, z0), (-.985, 1.22, z1), (-.985, .37, 1.22)], 10, 2, hinge)
    z = LOAD[1] - .10
    quad(fl, [(x, .58, z), (-x, .58, z), (-x, 2.05, z), (x, 2.05, z)], 10)
    quad(fl, [(x, .58, -2.42), (-x, .58, -2.42), (-x, .58, z), (x, .58, z)], 10)
    for s in (1, -1):
        quad(fl, [(s * x, .58, -2.42), (s * x, .58, z), (s * x * .92, 2.05, z), (s * x * .92, 2.05, -2.42)][::s], 10)
        quad(fl, [(s * .02, .58, -2.462), (s * .86, .58, -2.462), (s * .82, 1.24, -2.462), (s * .02, 1.24, -2.462)][::s], 10, 9, (s * LEAF_PIVOT[0], LEAF_PIVOT[1]))
    f = b.at(0, PLATE_F, b.belt, (0, 0, 1))[0]
    y, z = f[1], f[2] + .012
    quad(fl, [(-.2, y - .065, z), (.2, y - .065, z), (.2, y + .065, z), (-.2, y + .065, z)], 13)
    y, z = PLATE_R - .012, -2.526
    quad(fl, [(.2, y - .065, z), (-.2, y - .065, z), (-.2, y + .065, z), (.2, y + .065, z)], 13)


if __name__ == "__main__":
    c = cage()
    p, n, g, q = c.limit(4)
    u = np.unique(q)
    print("half width", p[u, 0].max().round(4), "height", p[u, 1].max().round(4), "z", p[u, 2].min().round(4), p[u, 2].max().round(4), "low", p[u, 1].min().round(3))
