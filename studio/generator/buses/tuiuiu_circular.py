"""Tuiuiú Circular: a low-entry city bus of 12.5 m with two double doors. An invented maker, named after the stork of the Pantanal."""
import sys
import numpy as np
import shapely
import bus_parts as B
import coachwork as C
from bus_body import badge, driver_place, engine_room, inner_plate, lid_inside, lid_pull, loop_face, open_strip, outline_in, floor_plate, pane, paint_all, riser, stickers, wheel_boxes, wrap
from bus_fleet import whole_bus
from cabin import picture
from coachwork import circle, cut, flow, mirror, rect, rounded as soft, shape, union
from forms import aim, box, brick, lathe, loft, move, pipe, rod, rounded, slab, spin
from shapely import affinity
from signs import sign_uv
from skin import unit

NAME, BRAND, BASE = "Circular", "Tuiuiú", "bus"
HULL = dict(length=12.47, width=2.545, height=2.99)
WHEELS = {"wheel_fl": (1.0505, .5217, 3.407), "wheel_fr": (-1.0505, .5217, 3.407), "wheel_rl": (.9105, .5217, -2.543), "wheel_rr": (-.9105, .5217, -2.543)}
SPECS = {"wheel_f": (.5217, .295, 0), "wheel_r": (.5217, .63, .335)}
LOW, HIGH, CAB = .37, .90, .50
STEPS = ((-1.30, .547), (-1.55, .723), (-1.80, .90))
HIP = (.62, .975, 4.95)
SILL, TOP = 1.26, 2.42
DOORS = {"door_bus_1": (5.62, 4.50), "door_bus_2": (.02, -1.14)}
LEFT = ((4.44, 3.02), (2.96, 1.54), (1.48, .06), (0.0, -1.42), (-1.48, -2.90), (-2.96, -4.38), (-4.44, -5.46))
RIGHT = ((4.44, 3.02), (2.96, 1.54), (1.48, .10), (-1.22, -2.62), (-2.68, -4.08), (-4.14, -5.46))
SEATS = [(x, LOW + .54, z, 0) for z in (2.08, 1.32, .56, -.20, -.96) for x in (.965, .515)] + [(x, LOW + .54, 2.08, 0) for x in (-.965, -.515)] \
    + [(s * x, HIGH + .54, z, back) for z, back in ((-2.42, 0), (-3.02, 1), (-4.50, 0)) for s in (1, -1) for x in (.965, .515)] + [(x, HIGH + .54, -5.28, 0) for x in (.94, .47, 0, -.47, -.94)]
STANDS = [(.0, LOW, z) for z in (2.5, 1.8, 1.1, .4, -.3, -.95)] + [(-.55, LOW, z) for z in (1.35, .75)] + [(.0, HIGH, z) for z in (-2.5, -3.3, -4.1, -4.7)]
ENTER = {"driver": (-1.86, 5.06)}
DOOR_Z, AISLE, GRAB = 5.06, .27, (-.98, 1.02, 5.53)  # the way in; beside the driver's seat; the rail of the open front leaf
WIPE = {"wiper_l": 74, "wiper_r": 74}
OPEN = {"leaf": 86, "engine_lid": 66}
LOOKS = dict(
    paints=[dict(name="Canary yellow", color=[.72, .38, .015], flake=.0), dict(name="Reef white", color=[.76, .77, .76], flake=.0), dict(name="River blue", color=[.012, .085, .30], flake=.1), dict(name="Forest green", color=[.015, .13, .055], flake=.1),
            dict(name="Pitanga red", color=[.42, .014, .012], flake=.1), dict(name="Silver sand", color=[.42, .43, .44], flake=.6), dict(name="Ipê orange", color=[.68, .17, .012], flake=.0), dict(name="Lilac", color=[.22, .10, .38], flake=.1)],
    rims=[dict(name="Steel, silver", style="steel", color=[.55, .56, .58]), dict(name="Steel, white", style="steel", color=[.72, .72, .71]), dict(name="Steel, black", style="steel", color=[.04, .04, .042])],
    interiors=[dict(name="Blue", leather=[.026, .025, .026], fabric=[.030, .075, .20], thread=[.34, .33, .31]), dict(name="Green", leather=[.026, .025, .026], fabric=[.025, .13, .075], thread=[.34, .33, .31]),
               dict(name="Graphite", leather=[.026, .025, .026], fabric=[.060, .062, .068], thread=[.34, .33, .31]), dict(name="Wine", leather=[.030, .022, .022], fabric=[.17, .025, .030], thread=[.34, .33, .31])], liveries=[])
CABIN_BOX = dict(middle=[0, 1.62, .0], half=[1.21, 1.26, 6.05])
WHITE_BAND, DARK_BAND = (.86, .87, .86), (.010, .060, .19)
LINE = "104 CENTRO"


def ground(x):
    """The floor on the way from the kerb to the driver's seat."""
    return 0.0 if x < -1.24 else LOW if x < .21 else CAB


class Lines:
    """The regions of the skin, in (s, v)."""

    def __init__(self, h):
        S, X, half = h.sz, h.sx, h.half
        self.h = h
        side = lambda z0, z1, v0, v1, r, sign: rect(sign * S(z0), sign * S(z1), v0, v1, r)
        def arch(z, r):
            c = S(z)
            return union(circle(c, .5217, r, 24), rect(c - r, c + r, 0, .5217))
        self.arch = {r: union(*[k for z in (3.407, -2.543) for k in (arch(z, r), mirror(arch(z, r)))]) for r in (.585, .625)}
        # the nose: a black mask with the screen and the sign
        low = [(0, .93), (.55, .935), (1.0, .955), (1.30, .99), (1.48, 1.035), (S(5.62), 1.08)]
        up = [(S(5.62), TOP - .01), (1.45, 2.50), (1.20, 2.585), (.80, 2.625), (0, 2.64)]
        both = lambda q: np.concatenate([q, (q * [-1, 1])[::-1]])
        self.mask = shape(both(np.concatenate([flow(low), flow(up)])))
        self.screen = shape(both(np.concatenate([flow([(0, .985), (.55, .99), (1.0, 1.01), (1.36, 1.075)]), [(1.385, 2.05)], flow([(1.36, 2.235), (1.0, 2.285), (.5, 2.30), (0, 2.302)])])), .05)
        self.sign_pane = shape(both(np.array([(1.02, 2.335), (1.04, 2.545), (.8, 2.588), (0, 2.60)])[[0, 1, 2, 3]]), .03)
        self.sign_f = rect(-.80, .80, 2.356, 2.556)
        # the bands of glass
        end = lambda s0: shape([(s0, SILL), (S(-5.60), SILL), (S(-5.80), SILL + .22), (S(-5.80), TOP - .10), (S(-5.70), TOP), (s0, TOP)])
        self.band_l = union(end(S(4.10)), shape([(S(5.62), 1.08), (S(4.42), 1.08), (S(4.26), 1.11), (S(4.10), SILL), (S(4.05), TOP), (S(5.62), TOP)]))
        self.band_r = cut(mirror(end(S(4.50) + .012)), side(.008, -1.128, 0, 3, 0, -1))
        last = shape([(S(-4.44), SILL + .025), (S(-5.585), SILL + .025), (S(-5.77), SILL + .235), (S(-5.77), TOP - .11), (S(-5.685), TOP - .025), (S(-4.44), TOP - .025)], .045)
        self.panes = {"driver": side(5.595, 4.50, 1.105, TOP - .025, .045, 1)}
        for sign, name, row in ((1, "l", LEFT), (-1, "r", RIGHT)):
            for k, (z0, z1) in enumerate(row[:-1]):
                self.panes[f"{name}{k}"] = side(z0, z1, SILL + .025, TOP - .025, .045, sign)
        self.panes["l6"] = last
        self.panes["r5"] = mirror(soft(last.union(rect(S(-4.14), S(-4.6), SILL + .025, TOP - .025)), .04))
        self.doorway = {n: side(z0 + .012, z1 - .012, .335, TOP, .035, -1) for n, (z0, z1) in DOORS.items()}
        # nose below the mask
        self.lamp_f = soft(shape(flow([(.60, .655), (.655, .60), (1.02, .595), (1.30, .625), (1.475, .70), (1.50, .80), (1.44, .845), (1.10, .80), (.72, .765), (.625, .74)], True)), .012)
        self.fog_f = shape([(.80, .395), (1.16, .41), (1.20, .505), (.84, .485)], .025)
        self.grille = shape([(-.60, .515), (-.52, .395), (.52, .395), (.60, .515)], .02)
        self.chin = rect(-S(5.0), S(5.0), h.bottom, .365)
        # tail
        q = lambda x: X(x, True)
        self.other = lambda g: affinity.scale(g, -1, 1, origin=(half, 0))  # the same on the right, across the tail's middle
        self.tail_mask = shape([(q(1.03), 1.565), (q(-1.03), 1.565), (q(-1.09), 1.70), (q(-1.09), 2.34), (q(-1.0), 2.42), (q(1.0), 2.42), (q(1.09), 2.34), (q(1.09), 1.70)], .06)
        self.window_r = shape([(q(.98), 1.60), (q(-.98), 1.60), (q(-1.03), 1.71), (q(-1.03), 2.20), (q(-.96), 2.255), (q(.96), 2.255), (q(1.03), 2.20), (q(1.03), 1.71)], .05)
        self.sign_r = rect(q(.42), q(-.42), 2.283, 2.397)
        self.lid = shape([(q(.80), .69), (q(-.80), .69), (q(-.86), .80), (q(-.86), 1.46), (q(-.80), 1.515), (q(.80), 1.515), (q(.86), 1.46), (q(.86), .80)], .04)
        k0, k1 = q(1.215), q(.97)
        self.lamp_r = shape([(k0 - .03, .80), (k1 - .01, .745), (k1 + .02, .80), (k1 + .02, 1.40), (k1 - .03, 1.475), (k0 - .02, 1.44), (k0 - .05, 1.36), (k0 - .05, .87)], .03)
        self.fog_r = rect(q(.90), q(.70), .44, .505, .02)
        self.chin_r = rect(S(-5.5), 2 * half - S(-5.5), h.bottom, .385)
        self.high_brake = rect(q(.22), q(-.22), 2.49, 2.515, .008)
        # the livery: two sweeps that rise towards the tail
        w0 = flow([(S(1.9), .28), (S(.2), .50), (S(-1.6), .98), (S(-3.4), 1.62), (S(-4.9), 2.30), (S(-5.75), 2.80), (S(-6.0), 3.3)])
        w1 = flow([(S(-6.0), 2.62), (S(-5.55), 2.30), (S(-4.4), 1.66), (S(-3.0), 1.10), (S(-1.6), .74), (S(-.2), .47), (S(1.2), .28)])
        x0 = flow([(S(.7), .28), (S(-.6), .42), (S(-2.0), .72), (S(-3.3), 1.05), (S(-4.6), 1.60), (S(-5.5), 2.10), (S(-6.0), 2.48)])
        left = rect(0, half, 0, 4)
        whole = lambda g: union(g.intersection(left), self.other(g.intersection(left)))
        self.sweep = whole(shape(np.concatenate([w0, [(S(-8), 3.3), (S(-8), 2.62)], w1])))
        self.dark = whole(shape(np.concatenate([x0, [(S(-9), 2.48), (S(-9), .28)]])))
        self.first, self.last = S(5.62), 2 * half - S(5.62)


def dress(m, h):
    L = Lines(h)
    for step in (skins, glazing, front, rear, doors, trims, marks, mirrors, wipers, sign, lid, lining, floor, boxes, engine_bay, seats, rails, cockpit, ceiling, turnstile, under, roof):
        m.tag = step.__name__
        step(m, h, L)


def skins(m, h, L):
    """Everything painted, as one loop round the tail: s runs from the door's post on the left over the tail to the right."""
    S, half, first, last = h.sz, h.half, L.first, L.last
    right = lambda g: wrap(g, h)
    gone = [L.band_l, right(L.band_r), L.arch[.625], right(L.arch[.625]), *map(right, L.doorway.values()), L.tail_mask, L.lid, L.lamp_r, L.other(L.lamp_r), L.chin_r, L.fog_r, L.other(L.fog_r)]
    chin = [rect(first - 1, S(5.0), 0, .365), rect(2 * half - S(5.0), last + 1, 0, .365)]
    # joints between the plates, flaps in the skirts
    cap = rect(S(-5.72) - .003, S(-5.72) + .003, 0, SILL + .1)
    flaps = [rect(S(z0), S(z1), .40, .80, .03) for z0, z1 in ((2.55, 1.70), (1.62, .60), (.52, -.60), (-3.45, -4.35))] + [rect(2 * half - S(z0), 2 * half - S(z1), .40, .80, .03) for z0, z1 in ((2.55, 1.60), (1.50, .40), (-3.45, -4.35))]
    fuel = rect(2 * half - S(2.40), 2 * half - S(2.16), .90, 1.12, .03)
    joints = [f.buffer(.003).difference(f.buffer(-.0002)) for f in flaps + [fuel]]
    side = cut(rect(first, last, h.bottom, 2.44), *gone, *chin, cap, L.other(cap), *joints)
    colours = lambda g: [("paint", cut(g, L.sweep, L.dark), None), ("livery", g.intersection(L.sweep), WHITE_BAND), ("livery", cut(g.intersection(L.dark), L.sweep), DARK_BAND)]
    paint_all(m, h, "vehicle", side, colours(side))
    for f in flaps + [fuel]:
        x0, y0, x1, y1 = f.bounds
        s = (x0 + x1) / 2 if f is not fuel else x1 - .035
        m.add("vehicle", "gloss_black", *h.sheet(circle(s, y1 - .06, .016, 6), .0009))
        m.add("vehicle", "chrome", *h.sheet(rect(s - .010, s + .010, y1 - .0625, y1 - .0575), .0016))
    # the roof, the cap of the nose, the panel of the nose
    seams = rect(S(4.95) - .003, S(4.95) + .003, 2, 4)
    top = cut(rect(first, last, 2.445, h.v_top), L.high_brake, seams, L.other(seams))
    paint_all(m, h, "vehicle", top, colours(top)[:2])
    m.add("vehicle", "paint", *h.panel(cut(rect(-first, first, TOP - .01, h.v_top), L.mask), 0, .0, .002, .012))
    lamps = [L.lamp_f, mirror(L.lamp_f), L.fog_f, mirror(L.fog_f), L.grille]
    face = cut(rect(-first + .01, first, h.bottom, 1.08), L.mask, *lamps, L.chin)
    bump = flow([(0, .565), (.45, .565), (.64, .578), (1.0, .572), (1.35, .60), (first + .1, .70)])
    seam = union(*[shapely.LineString(bump * [k, 1]).buffer(.003, cap_style="flat") for k in (1, -1)])
    m.add("vehicle", "paint", *h.panel(cut(face, seam), 0, .0015, .003, .020))
    m.add("vehicle", "under_black", *h.sheet(cut(rect(-first, first, .30, 1.1), *lamps), -.018))
    m.add("vehicle", "under_black", *h.sheet(cut(rect(first, last, .30, 2.6), *gone), -.018))


def glazing(m, h, L):
    S = h.sz
    for band, side in ((L.band_l, 1), (L.band_r, -1)):
        holes = [p.buffer(-.012) for n, p in L.panes.items() if (n[0] in "dl") == (side > 0)]
        m.add("vehicle", "rubber", *h.sheet(cut(band.buffer(-.002), *holes), -.009))
    for name, p in L.panes.items():
        pane(m, h, "vehicle", p, "glass_side")
        x0, y0, x1, y1 = p.bounds
        if name == "driver":  # a sliding half
            mid = S(5.02)
            m.add("vehicle", "gloss_black", *h.panel(rect(mid - .016, mid + .016, y0 + .03, y1 - .03), .003, 0, .002, .012, back=.016))
            m.add("vehicle", "plastic", *h.panel(rect(mid + .03, mid + .05, 1.62, 1.72, .006), -.010, 0, .002, .010, back=.012))
        elif name in ("l0", "l2", "l3", "l5", "r0", "r1", "r4"):  # the upper part tilts
            m.add("vehicle", "gloss_black", *h.panel(rect(x0 + .046, x1 - .046, 2.045, 2.075), .0035, 0, .002, .010, back=.014))
            mid = (x0 + x1) / 2
            m.add("vehicle", "plastic", *h.panel(rect(mid - .05, mid + .05, 2.082, 2.104, .006), -.008, 0, .002, .010, back=.018))
    pane(m, h, "vehicle", L.window_r, "glass_side", .05)
    pane(m, h, "vehicle", L.screen, "glass_front", .040, off=.001)


def front(m, h, L):
    m.add("vehicle", "gloss_black", *h.panel(cut(L.mask, L.screen.buffer(.004), L.sign_pane.buffer(.003)), 0, .002, .002, .014))
    m.add("vehicle", "rubber", *h.sheet(L.screen.buffer(.010).difference(L.screen.buffer(-.012)), -.007))
    m.add("vehicle", "chrome", *move(badge(.30), h.at(0, .855, .002), aim(h.normal(0, .855))))
    B.pocket(m, h, "vehicle", L.grille, .055, "plastic", "under_black", None)
    for k in range(5):
        v = .412 + .022 * k
        w = .515 + (v - .395) / .12 * .075
        s = np.linspace(-w, w, 9)
        m.add("vehicle", "gloss_black", *B.bar(h.at(s, np.full(9, v), -.030), unit(h.normal(s, np.full(9, v)) + [0, .5, 0]), .012, .020))
    for side, end in ((1, "l"), (-1, "r")):
        lamp, fog = (L.lamp_f, L.fog_f) if side > 0 else (mirror(L.lamp_f), mirror(L.fog_f))
        B.pocket(m, h, "vehicle", lamp, .085)
        line = lambda pts: flow(np.array(pts, float), step=.03) * [side, 1]
        B.strip_light(m, h, "vehicle", "lamp_drl", line([(.665, .737), (.76, .748), (1.10, .778), (1.30, .806), (1.425, .822)]), .016, -.034, .012)
        B.strip_light(m, h, "vehicle", "lamp_turn_" + end, line([(.665, .628), (.78, .617), (1.02, .614), (1.28, .642), (1.42, .698)]), .014, -.034, .012)
        for x, r, mat in ((.815, .052, "lamp_high"), (.965, .058, "lamp_low"), (1.115, .052, "lamp_low")):
            v = .686 + (x - .815) * .03
            at = h.at(side * x, v, -.060)
            B.projector(m, "vehicle", mat, at, unit(h.normal(side * x, v) * .35 + [0, 0, 1]), r)
            if x == .965:
                m.node("light_low_" + end, at + [0, 0, .03])
        for s in (1.245, 1.305, 1.365):
            m.add("vehicle", "lamp_position", *h.panel(shape([(side * (s - .018), .705), (side * (s + .014), .708), (side * (s + .024), .770), (side * (s - .008), .764)], .006), -.045, 0, .002, .02))
        B.pocket(m, h, "vehicle", fog, .045)
        for x in (.90, 1.02):
            B.projector(m, "vehicle", "lamp_drl", h.at(side * x, .448, -.036), (side * .1, 0, 1), .032)
    B.number_plate(m, "vehicle", h.at(0, .685, .014), aim(h.normal(0, .685) * [0, .4, 1]), name="plate_front")


def rear(m, h, L):
    half = h.half
    m.add("vehicle", "gloss_black", *h.panel(cut(L.tail_mask, L.window_r.buffer(.004), L.sign_r.buffer(.003)), 0, .002, .002, .014))
    m.add("vehicle", "rubber", *h.sheet(L.window_r.buffer(.010).difference(L.window_r.buffer(-.012)), -.007))
    many = 30 if not C.COARSE else 10
    for side, end in ((1, "l"), (-1, "r")):
        pick = (lambda g: g) if side > 0 else L.other
        B.pocket(m, h, "vehicle", pick(L.lamp_r), .060)
        x0, _, x1, _ = L.lamp_r.bounds
        mid = (x0 + x1) / 2 + .008
        s, r = mid if side > 0 else 2 * half - mid, .062
        for v, inner, outer in ((1.355, "lamp_brake", "lamp_tail"), (1.205, "lamp_brake", "lamp_tail"), (1.055, "lamp_turn_" + end, None), (.90, "lamp_reverse", None)):
            at, turn = h.at(s, v, -.045), B.to(h.normal(s, v))
            m.add("vehicle", outer or "chrome", *move(lathe([(r * .74, .010), (r * .80, .022), (r * .94, .022), (r, .010)], many, 40), at, turn))
            m.add("vehicle", inner, *move(lathe([(0, .020), (r * .4, .0185), (r * .72, .008), (r * .74, 0)], many, 60), at, turn))
            for k in range(0 if C.COARSE else 7):  # the points of the lamp behind its lens
                a = 2 * np.pi * k / 6
                q = np.array([.0165, np.cos(a) * r * .42 * (k < 6), np.sin(a) * r * .42 * (k < 6)])
                m.add("vehicle", inner, *move(lathe([(0, .008), (.006, .005), (.008, 0)], 8, 60), at + turn @ q, turn))
        m.add("vehicle", "lamp_fog" if side > 0 else "lamp_brake_none", *h.panel(pick(L.fog_r), .002, .002, .003, .012))
    m.add("vehicle", "lamp_brake", *h.panel(L.high_brake, .003, .0, .003, .012))
    at = h.at(half, .545, .016)
    B.number_plate(m, "vehicle", at, aim(h.normal(half, .545) * [0, .2, 1]), name="plate_rear")
    for x in (-.10, .10):
        m.add("vehicle", "gloss_black", *box((.060, .020, .034), .006, 1, at + [x, .092, -.006]))
        m.add("vehicle", "lamp_plate", *brick((.036, .004, .018), .001, at + [x, .081, -.010]))
    m.node("exhaust_1", (.86, .30, -6.10))
    m.add("vehicle", "steel_grey", *move(lathe([(.040, -.16), (.040, .02), (.034, .02), (.030, -.14)][::-1], 20 if not C.COARSE else 8, 30), (.86, .315, -6.13), B.to((0, 0, -1))))


def leaf(m, h, node, region, hinge, lead):
    """One leaf of a door: a black frame with thickness, its pane, rubber along the closing edge, a grab rail and the turning post."""
    body = region.buffer(-.0025)
    hole = body.buffer(-.052, join_style="mitre")
    x0, y0, x1, y1 = hole.bounds
    hole = rect(x0, x1, .60, y1, .03)
    core = cut(body, hole).buffer(-.003, quad_segs=4)
    n = 12 if not C.COARSE else 5
    m.add(node, "gloss_black", *h.sheet(core, 0))
    m.add(node, "gloss_black", *h.walls(core, [(.003 * np.sin(a), -.003 + .003 * np.cos(a)) for a in np.radians(np.linspace(0, 90, 2 if C.COARSE else 4))] + [(.003, -.038)]))
    m.add(node, "plastic", *h.sheet(core.buffer(.002), -.038, flip=True))
    m.add(node, "glass_side", *h.sheet(hole.buffer(.004), -.006))
    m.add(node, "rubber", *h.panel(rect(lead - .010, lead + .010, .35, TOP - .02), -.012, 0, .003, .010, back=.018))
    a, b = (h.at(s, .99, -.085) for s in (x0 + .03, x1 - .03))
    for q, s in ((a, x0 + .03), (b, x1 - .03)):
        m.add(node, "pole", *rod(h.at(s, .99, -.030), q, .0125, 8 if not C.COARSE else 4))
    m.add(node, "pole", *rod(a, b, .0155, n))
    s = lead + (.045 if hinge > lead else -.045)
    m.add(node, "pole", *pipe([h.at(s, 1.10, -.036), h.at(s, 1.13, -.090), h.at(s, 1.45, -.092), h.at(s, 1.48, -.036)], .0125, 8 if not C.COARSE else 4, .06))
    at = m.nodes[node][0]
    m.add(node, "metal", *rod(at, at + [0, 2.03, 0], .017, n))


def doors(m, h, L):
    S = h.sz
    for name, (z0, z1) in DOORS.items():
        a, b = -S(z0) - .012, -S(z1) + .012  # a is the front edge (nearer to zero), b the rear one
        mid = (a + b) / 2
        m.node(name, h.at(mid, .36, -.05))
        for tail, s0, s1, hinge, lead in (("_f", mid + .005, a, a, mid + .004), ("_r", b, mid - .005, b, mid - .004)):
            node = m.node(name + tail, h.at(hinge + (-.022 if tail == "_f" else .022), 1.3, -.052) * [1, 0, 1] + [0, .36, 0], name)
            leaf(m, h, node, rect(s0, s1, .345, TOP - .008, .012), hinge, lead)
        way = L.doorway[name]
        m.add("vehicle", "gloss_black", *h.reveal(way, -.002, -.072, 0))
        m.add("vehicle", "rubber", *h.walls(way.buffer(-.010), [(.010, -.044), (.004, -.040), (-.004, -.044), (-.004, -.056), (.010, -.060)], flip=True))
        m.add("vehicle", "floor_edge", *box((.055, .010, z0 - z1 - .03), .003, 1, (-h.half_w + .057, LOW + .003, (z0 + z1) / 2)))
    s = -S(4.30)  # the emergency tap outside
    m.add("vehicle", "gloss_black", *h.panel(rect(s - .06, s + .06, 1.10, 1.22, .02), .003, 0, .003, .008))
    m.add("vehicle", "stop_red", *move(lathe([(0, .010), (.020, .009), (.026, .004), (.026, 0)], 18, 40), h.at(s, 1.16, .002), B.to(h.normal(s, 1.16))))


def trims(m, h, L):
    S, half = h.sz, h.half
    put = lambda mat, region, off=.004, hem=.016, gap=.001, r=.003: m.add("vehicle", mat, *h.panel(region, off, gap, r, hem))
    put("plastic", cut(L.chin, L.arch[.625], *L.doorway.values()))
    put("plastic", cut(L.chin_r, L.fog_r))
    m.add("vehicle", "plastic", *h.panel(cut(L.arch[.625], L.arch[.585], rect(-half, half, -1, h.bottom)), .010, 0, .006, .026))
    for side, end in ((1, "l"), (-1, "r")):
        # a rubbing strake low on the sides, repeaters, reflectors
        for z0, z1 in ((2.70, -1.86), (-3.24, -5.40)) if side > 0 else ((2.70, .09), (-1.21, -1.86), (-3.24, -5.40)):
            put("plastic", rect(side * S(z0), side * S(z1), .845, .885, .012), .011, .012, 0, .006)
        for z in (4.24, -1.68):
            put("lamp_turn_" + end, rect(side * S(z + .06), side * S(z - .06), .93, .975, .015), .008, .010)
        for z in (2.30, .30 if side > 0 else 1.0, -1.45, -4.90):
            put("lamp_turn_none", rect(side * S(z), side * S(z - .10), .905, .945, .008), .006, .008)
    for z0, z1 in DOORS.values():  # rain gutters over the doors
        s = np.linspace(-S(z1 - .06), -S(z0 + .02), 9)
        v = np.full(9, TOP + .030)
        m.add("vehicle", "rubber", *B.bar(h.at(s, v, .001), h.normal(s, v), .012, .014))
    for x in (-.62, -.22, .22, .62):  # parking sensors
        m.add("vehicle", "gloss_black", *h.sheet(circle(h.sx(x, True), .43, .012, 6), .0002))
    for x in (-.40, .40):  # covers of the towing eyes
        m.add("vehicle", "gloss_black", *h.panel(circle(h.sx(x), .335, .030, 6), .0062, 0, .001, .003))


def marks(m, h, L):
    S = h.sz
    put = lambda *a, **k: stickers(m, h, *a, **k)
    put("viacao", S(1.45), 1.055, 1.95, DARK_BAND)
    put("viacao", -S(1.24), 1.055, 1.55, DARK_BAND)
    put("wheelchair", -S(-1.32), 1.09, .20)
    for s, v, wide in ((S(4.62), .985, .30), (-S(4.26), .80, .26), (h.sx(-.62), .885, .24), (h.sx(-.62, True), .61, .24)):
        put("frota:2047", s, v, wide, WHITE_BAND if s > S(-6.0) else DARK_BAND)


def mirrors(m, h, L):
    for s in (1, -1):
        root = h.at(s * 1.36, 2.47, .008)
        B.mirror_arm(m, s, root, root + [s * .13, -.02, .24], (s * (h.half_w + .16), 1.83, root[2] + .21), (.235, .43), 9)


def wipers(m, h, L):
    B.wiper(m, h, 1, (.16, .955), (.70, 1.055), .86, "wiper_l", 74)
    B.wiper(m, h, -1, (-.98, .975), (-.42, 1.055), .86, "wiper_r", 74)


def sign(m, h, L):
    S = h.sz
    B.pocket(m, h, "vehicle", L.sign_pane, .030, "under_black", "under_black", None)
    pane(m, h, "vehicle", L.sign_pane, "glass_front", .022, inner=False)
    B.sign_on(m, h, "vehicle", L.sign_f, -.026, sign_uv(LINE))
    B.pocket(m, h, "vehicle", L.sign_r, .022, "under_black", "under_black", None)
    B.sign_on(m, h, "vehicle", L.sign_r.buffer(-.007, join_style="mitre"), -.018, sign_uv(LINE))
    side = rect(-S(4.24), -S(3.28), 2.215, 2.335)  # behind the first pane beside the front door
    B.sign_on(m, h, "vehicle", side, -.014, sign_uv(LINE))
    m.add("vehicle", "under_black", *h.panel(side.buffer(.012, join_style="mitre"), -.0145, 0, .003, .03, back=.05))


def lid(m, h, L):
    half = h.half
    node = m.node("engine_lid", h.at(half, 1.512, -.010))
    slots = union(*[rect(h.sx(x + .31, True), h.sx(x - .31, True), v, v + .020, .008) for x in (-.40, .40) for v in np.arange(.98, 1.36, .042)])
    body = L.lid.buffer(-.003)
    plate = cut(body, slots)
    paint_all(m, h, node, plate, [("paint", cut(plate, L.sweep, L.dark), None), ("livery", plate.intersection(L.sweep), WHITE_BAND), ("livery", cut(plate.intersection(L.dark), L.sweep), DARK_BAND)], hem=.024, gap=0)
    m.add(node, "under_black", *h.sheet(body.buffer(-.02), -.020))
    m.add(node, "plastic", *h.sheet(body.buffer(-.004), -.024, flip=True))
    lid_inside(m, h, node, (-.55, 0, .55), (.78, 1.44), .74)
    lid_pull(m, h, node, .775)
    m.add(node, "chrome", *move(badge(.22), h.at(half, 1.42, .002), aim(h.normal(half, 1.42))))


# ---------------------------------------------------------------- inside
def lining(m, h, L):
    S, half = h.sz, h.half
    D, first = -.058, S(4.95)
    windows = {n: p.buffer(-.016) for n, p in L.panes.items()}
    tail, screen = L.window_r.buffer(-.016), L.screen.buffer(-.010)
    holes = [p if n[0] in "dl" else wrap(p, h) for n, p in windows.items()] + [tail] + [wrap(g, h) for g in L.doorway.values()]
    arches = L.arch[.625].buffer(.012)
    wall = cut(rect(first, 2 * half - first, .37, TOP + .10), *holes, arches, wrap(arches, h), rect(h.sx(1.12, True), h.sx(-1.12, True), 0, 1.54))
    dado = rect(0, 9 * half, 0, SILL - .02)
    m.add("vehicle", "wall_dark", *h.sheet(wall.intersection(dado), D, flip=True))
    m.add("vehicle", "wall_light", *h.sheet(cut(wall, dado), D, flip=True))
    m.add("vehicle", "wall_dark", *h.sheet(cut(rect(-first, first, .37, TOP + .10), screen, windows["driver"], *L.doorway.values()), D, flip=True))
    m.add("vehicle", "ceiling", *h.sheet(rect(-half, half, TOP + .10, h.v_top), D, flip=True))
    for g in [*windows.values(), tail, screen]:
        m.add("vehicle", "wall_dark", *h.reveal(g, -.006, D, 0))
    for side, gaps in ((1, [(a[1] + b[0]) / 2 for a, b in zip(LEFT[:-1], LEFT[1:])]), (-1, [2.99, 1.51, -2.65, -4.11])):
        for z in gaps:
            s = side * S(z)
            m.add("vehicle", "wall_light", *inner_plate(h, rect(s - .035, s + .035, SILL, TOP + .06), D, .020))


def floor(m, h, L):
    over = lambda z, r, x: [shapely.box(min(a, b), z - r, max(a, b), z + r) for a, b in ((x, 2), (-2, -x))]  # nothing across the wheels
    floor_plate(m, cut(outline_in(h, LOW, -.05, STEPS[0][0], 7), *over(3.407, .635, .66)), LOW)
    ys, zs = [LOW] + [y for _, y in STEPS], [z for z, _ in STEPS] + [-5.62]
    for k, (z, y) in enumerate(STEPS):
        floor_plate(m, cut(outline_in(h, .8, -.05, zs[k + 1], z), *over(-2.543, .490, .55)), y)
        riser(m, z, ys[k], y)
        m.add("vehicle", "floor_edge", *box((2.36, .012, .045), .004, 1, (0, y + .001, z - .022)))
        for x in np.arange(-.45, .46, .15) if not C.COARSE else ():
            m.add("vehicle", "rubber", *brick((.11, .003, .012), .001, (x, y + .0085, z - .022)))
    # the driver's platform
    m.add("vehicle", "floor_grey", *box((.98, CAB - LOW, 1.52), .012, 1, (.70, (CAB + LOW) / 2, 4.84)))
    m.add("vehicle", "floor_edge", *box((.030, .008, 1.10), .003, 1, (.228, CAB + .001, 4.70)))
    m.add("vehicle", "mat", *box((.60, .012, .62), .005, 1, (.62, CAB + .004, 5.33)))
    for x in np.arange(-.24, .25, .08) if not C.COARSE else ():
        m.add("vehicle", "wall_dark", *brick((.012, .003, 5.4), .001, (x, LOW + .0012, 1.45)))
    for z0, z1 in DOORS.values():
        m.add("vehicle", "floor_edge", *brick((.05, .004, z0 - z1), .001, (-.64, LOW + .0015, (z0 + z1) / 2)))
    # wall behind the last row and the shelf over the engine
    m.add("vehicle", "wall_dark", *box((2.36, .70, .03), .008, 1, (0, HIGH + .33, -5.605)))
    floor_plate(m, outline_in(h, 1.55, -.05, -7, -5.59), 1.555, "wall_dark")
    m.add("vehicle", "wall_dark", *box((2.36, .035, .06), .012, 2, (0, 1.560, -5.60)))


def boxes(m, h, L):
    wheel_boxes(m, h, [(3.407, .5217, .640, LOW, .655), (-2.543, .5217, .625, HIGH - .02, .545)])
    # a tray for bags and a rail over the kerb-side box
    m.add("vehicle", "seat_shell", *box((.50, .030, .86), .012, 1, (-.95, 1.165, 3.407)))
    m.add("vehicle", "pole", *pipe([(-.68, 1.16, 3.86), (-.68, 1.36, 3.84), (-.68, 1.38, 3.70), (-.68, 1.38, 3.10), (-.68, 1.36, 2.97), (-.68, 1.16, 2.95)], .0155, 10 if not C.COARSE else 4, .08))
    m.add("vehicle", "seat_shell", *box((.52, .035, .90), .012, 1, (.94, 1.165, 3.36)))


def engine_bay(m, h, L):
    """The opening of the lid and the dark room behind it."""
    way = L.lid.buffer(-.012)
    engine_room(m, h, way, 1.12, -6.06, (.34, .86, 1.53), (-5.18, -5.62))
    B.engine(m, -6.02, .40)


def seats(m, h, L):
    m.node("seat_driver", HIP)
    B.driver_seat(m, HIP, CAB)
    for k, (x, y, z, back) in enumerate(SEATS):
        m.node(f"seat_{k + 1:02d}", (x, y, z))
        if back:
            m.turned[f"seat_{k + 1:02d}"] = 180
    for k, at in enumerate(STANDS):
        m.node(f"stand_{k + 1:02d}", at)
    rows = {}
    for x, y, z, back in SEATS[:-5]:
        rows.setdefault((np.sign(x), y, z, back), []).append(x)
    for (side, y, z, back), xs in rows.items():
        xs = sorted(xs, key=abs, reverse=True)
        B.seat_pair(m, (xs[0], y, z), (xs[1], y, z), side, LOW if y < 1.2 else HIGH, bool(back))
    for x, y, z, _ in SEATS[-5:]:
        B.city_seat(m, "vehicle", (x, y, z))
    m.add("vehicle", "wall_dark", *box((2.32, .40, .26), .02, 1, (0, HIGH + .22, -5.33)))
    # the bay for a wheelchair: a padded back rest and a rail
    z = 1.62
    m.add("vehicle", "seat_shell", *box((.40, .90, .045), .02, 2, (-.80, 1.10, z)))
    m.add("vehicle", "fabric", *box((.34, .74, .040), .018, 2, (-.80, 1.12, z - .034)))
    for x, top in ((-1.0, 1.55), (-.62, 2.86)):
        B.pole(m, (x, LOW, z + .03), (x, top, z + .03))
    a, b = h.at(-h.sz(1.40), 1.16, -.14), h.at(-h.sz(.30), 1.16, -.14)
    m.add("vehicle", "pole", *rod(a, b, .016, 10 if not C.COARSE else 4))
    for q in (a, (a + b) / 2, b):
        m.add("vehicle", "pole", *rod(q, q - [.09, 0, 0], .011, 8 if not C.COARSE else 4))
    stickers(m, h, "wheelchair", -h.sz(.85), .85, .22, inside=.060)


def rails(m, h, L):
    n = 12 if not C.COARSE else 5
    low, high, roof_y = 2.21, 2.60, 2.86
    def rail(x, z0, z1, y):
        m.add("vehicle", "pole", *rod((x, y, z0), (x, y, z1), .0165, n))
        for z in np.linspace(z0 + .15, z1 - .15, max(2, int(abs(z1 - z0) / 1.3) + 1)):
            m.add("vehicle", "pole", *rod((x, y, z), (x, roof_y, z), .012, 8 if not C.COARSE else 4))
    for s in (1, -1):
        rail(s * .34, 2.55, -1.30, low), rail(s * .30, -1.95, -4.95, high)
        for z in (2.55, 1.74):
            B.pole(m, (s * .34, LOW, z), (s * .34, roof_y, z))
        for z in (-1.95, -2.72, -4.86):
            B.pole(m, (s * .30, HIGH, z), (s * .30, roof_y, z))
    for z in (.20, -1.24):
        B.pole(m, (.34, LOW, z), (.34, roof_y, z))
    # beside the doors: a pole, a rail to the wall and a clear screen
    for z in (.12, -1.235, 4.40):
        B.pole(m, (-.64, LOW, z), (-.64, roof_y, z))
        m.add("vehicle", "pole", *rod((-.64, 1.25, z), (-1.17, 1.25, z), .0145, n))
        m.add("vehicle", "glass_side", *move(slab(rounded(.46, .66, .04), .008, .002, 1), (-.91, .87, z - .004)))
    for x, z in ((-.64, .12), (-.64, -1.235), (.34, 1.74), (.34, .20)):
        B.stop_button(m, (x, 1.42, z + .022))
    for s in (1, -1):
        for z in np.arange(2.25, -1.1, -.42 if not C.COARSE else -.84):
            if min(abs(z - q) for q in (1.74, .20)) > .10:
                B.strap(m, (s * .34, low, z))
        for z in np.arange(-2.25, -4.8, -.46) if not C.COARSE else ():
            if abs(z + 2.72) > .1:
                B.strap(m, (s * .30, high, z))


def cockpit(m, h, L):
    fine = not C.COARSE
    driver_place(m, h, HIP, CAB, LOW)
    # behind the driver: a panel with a clear screen above
    z = 4.29
    m.add("vehicle", "wall_dark", *box((1.0, .92, .035), .012, 1, (.705, CAB + .46, z)))
    m.add("vehicle", "glass_side", *move(slab(rounded(.96, .92, .05), .008, .002, 1), (.70, 1.90, z - .004)))
    B.pole(m, (.205, LOW, z), (.205, 2.86, z))
    m.add("vehicle", "alu", *rod((.205, 1.425, z), (1.19, 1.425, z), .014, 8 if fine else 4))
    # inner mirror, sun blind, ticket reader by the door
    at, turn = np.array([.10, 2.20, 5.86]), aim((.12, -.12, -1))
    m.add("vehicle", "plastic", *move(slab(rounded(.42, .16, .05), .030, .012, 2), at - turn[:, 2] * .032, turn))
    m.add("vehicle", "mirror", *move(slab(rounded(.40, .14, .045), .002, .0006, 1), at - turn[:, 2] * .001, turn))
    m.add("vehicle", "plastic", *rod(at + [0, .06, .01], at + [0, .22, .05], .010, 8))
    s, v = np.linspace(h.sx(.12), h.sx(1.06), 9), np.full(9, 2.18)
    m.add("vehicle", "plastic", *B.bar(h.at(s, v, -.085), -h.normal(s, v), .20, .010))
    m.add("vehicle", "dash_grey", *box((.34, .20, .14), .02, 2, (-.10, 1.09, 5.86)))
    m.add("vehicle", "reader_blue", *move(box((.12, .17, .05), .014, 2), (-.42, 1.10, 5.84), spin("x", 25)))
    picture(m, "vehicle", "screen", np.array([-.42, 1.125, 5.806]), aim((0, .42, -.9)), (.09, .055), (.68, .04, .98, .46), .006)


def ceiling(m, h, L):
    """Air ducts over the windows with strips of light, hatches, loudspeakers, the sign's cover, the doors' motors."""
    z0, z1 = 4.28, -5.55
    for s in (1, -1):
        prof = np.array([(1.175, 2.435), (1.12, 2.425), (1.06, 2.440), (.80, 2.690), (.770, 2.735), (.765, 2.87)]) * [s, 1]
        m.add("vehicle", "ceiling", *open_strip(np.array([np.column_stack([prof, np.full(6, z)]) for z in (z0, z1)]), 38, (-s, -1, 0)))
        for z, f in ((z0, 1), (z1, -1)):
            loop_face(m, "ceiling", np.concatenate([prof, [(s * .86, 2.84), (s * .99, 2.76), (s * 1.13, 2.62)]]), z, f)
        slope = unit(np.array([-s * .25, -.26, 0]))
        a, b = np.array([s * 1.06, 2.440]), np.array([s * .80, 2.690])
        for k in range(6):  # lights in the slope
            za = z0 - .10 - 1.62 * k
            line = np.array([[*(a * .40 + b * .60), z] for z in (za, za - .75, za - 1.50)]) + slope * .001
            m.add("vehicle", "lamp_cabin", *B.bar(line, np.tile(slope, (3, 1)), .075, .010))
        for k in range(12 if not C.COARSE else 0):  # vents
            at, turn = np.array([*(a * .80 + b * .20), z0 - .45 - .78 * k]), aim(slope, (0, 0, 1))
            m.add("vehicle", "wall_dark", *move(slab(rounded(.055, .10, .012), .006, .002, 1), at, turn))
            for d in (-.020, .020):
                m.add("vehicle", "under_black", *move(lathe([(0, .010), (.0145, .009), (.017, .003), (.017, 0)], 12, 40), at + [0, 0, d], B.to(slope)))
    for z in (1.95, -3.30):  # hatches
        m.add("vehicle", "wall_light", *move(slab(rounded(.62, .62, .06), .030, .010, 2), (0, 2.935, z), spin("x", 90)))
        m.add("vehicle", "stop_red", *box((.14, .016, .025), .005, 1, (0, 2.897, z + .22)))
    s = np.linspace(h.sx(-1.10), h.sx(1.10), 13)
    m.add("vehicle", "wall_dark", *open_strip(np.array([h.at(s, np.full(13, v), o) for v, o in ((2.325, -.059), (2.33, -.12), (2.42, -.16), (2.62, -.17), (2.78, -.07))]), 40, (0, -.2, -1)))
    for (z0, z1), lamp_x in zip(DOORS.values(), (-1.08, -1.06)):
        zc = (z0 + z1) / 2
        if z0 > 4.6:
            m.add("vehicle", "wall_dark", *box((.20, .24, z0 - z1), .03, 2, (-1.08, 2.545, zc)))
        m.add("vehicle", "lamp_cabin", *box((.05, .012, .5), .004, 1, (lamp_x, 2.420, zc)))


def turnstile(m, h, L):
    """The catraca: body with a card reader, three arms, and a rail that closes the rest of the way."""
    at, fine = np.array([-.41, LOW, 3.52]), not C.COARSE
    m.add("vehicle", "steel_grey", *box((.20, .98, .34), .03, 2, at + [-.10, .49, 0]))
    m.add("vehicle", "wall_dark", *box((.22, .05, .38), .02, 2, at + [-.10, 1.00, 0]))
    m.add("vehicle", "reader_blue", *move(box((.15, .22, .09), .02, 2), at + [-.10, 1.12, .05], spin("x", -25)))
    picture(m, "vehicle", "screen", at + [-.10, 1.150, .098], aim((0, .42, .9)), (.10, .065), (.68, .04, .98, .46), .006)
    hub, way = at + [.02, .84, 0], unit(np.array([1.0, -.62, 0]))
    m.add("vehicle", "metal_dark", *move(lathe([(0, .075), (.045, .070), (.058, .045), (.062, 0)], 22 if fine else 8, 50), hub - way * .02, B.to(way)))
    e = unit(np.array([.62, 1.0, 0]))
    for k in range(3):
        a = np.radians(90 + 120 * k)
        d = unit(way * .60 + (e * np.sin(a) + np.array([0, 0, 1.0]) * np.cos(a)) * .80)
        m.add("vehicle", "chrome", *rod(hub + way * .03, hub + way * .03 + d * .44, .0175, 14 if fine else 5, bevel=.006))
    for y in (.95, .60):
        m.add("vehicle", "pole", *rod((.64, y, 3.52), (.17, y, 3.52), .0165, 10 if fine else 4))
    B.pole(m, (.17, LOW, 3.52), (.17, 2.86, 3.52))


def under(m, h, L):
    fine, q = not C.COARSE, -2.543
    wells = [shapely.box(min(s * .54, s * 1.4), z - .60, max(s * .54, s * 1.4), z + .60) for s in (1, -1) for z in (3.407, q)]
    floor_plate(m, cut(outline_in(h, .36, -.03), *wells, shapely.box(-.56, q - .32, .56, q + .32)), .300, "under_black", down=True)
    put = lambda mat, part: m.add("vehicle", mat, *part)
    put("under_black", box((1.12, .02, .68), .004, 1, (0, .86, q)))
    for z, f in ((q - .32, 1), (q + .32, -1)):
        riser(m, z, .30, .86, -.56, .56, "under_black", f)
    B.axle(m, q, .5217, .62)
    put("metal_dark", rod((-.80, .47, 3.407), (.80, .47, 3.407), .055, 12 if fine else 5))
    for s in (1, -1):
        put("rubber", rod((s * .48, .60, q + .20), (s * .48, .84, q + .20), .115, 16 if fine else 6, bevel=.02))
        put("rubber", box((.60, .30, .010), .002, 1, (s * .92, .28, q - .66)))
        put("rubber", box((.34, .26, .010), .002, 1, (s * 1.05, .27, 2.77)))
    put("steel_grey", rod((.86, .315, -5.4), (.86, .315, -6.10), .038, 12 if fine else 5))


def roof(m, h, L):
    B.roof_unit(m, .20, h.height - .025, 2.35, 1.78, .235)
    for z in (1.95, -3.30):
        m.add("vehicle", "wall_light", *move(slab(rounded(.70, .70, .08), .028, .010, 2), (0, h.height - .024, z), spin("x", -90)))
    at = np.array([.0, h.height - .010, 3.9])
    m.node("roof_unit_antenna", at, "roof_unit")
    fin = [[(x * k, y, z) for x, z in ((-.018, .06), (.018, .06), (.026, -.06), (-.026, -.06))] for k, y in ((1.0, 0), (.6, .045))]
    m.add("roof_unit_antenna", "gloss_black", *move(loft(fin, sharp=40), at))


# ---------------------------------------------------------------- the levels for far away
def fleet(fl, h, level):
    L = Lines(h)
    whole_bus(fl, h, L, level, sys.modules[__name__], dict(
        colours=[(L.sweep, WHITE_BAND), (L.dark, DARK_BAND)], turn=[(.66, .605), (1.30, .635), (1.44, .70), (.66, .645)], head=[(.62, .66), (1.46, .715), (1.46, .83), (.72, .765)],
        tail=[(1.12, 1.45, 3), (.985, 1.12, 8), (.76, .985, 12)], top=TOP, door_top=TOP, door_glass=.60, landing=LOW, out=False, ends=(5.62, -5.80),
        mirror=(h.half_w - .010, 1.85, 5.95), unit=((1.70, 2.25), .20), plates=(.685, .545)))
