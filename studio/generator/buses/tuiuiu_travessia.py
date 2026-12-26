"""Tuiuiú Travessia: a road coach of 13.2 m on three axles, high floor, luggage hatches, one door. Same invented maker as the Circular."""
import sys
import numpy as np
import shapely
import bus_parts as B
import coachwork as C
from bus_body import badge, driver_place, engine_room, floor_plate, inner_plate, inward, lid_inside, lid_pull, loop_face, open_strip, outline_in, pane, paint_all, riser, side_wall, stickers, wheel_boxes, wrap
from bus_fleet import whole_bus
from cabin import picture
from coachwork import circle, cut, flow, mirror, rect, rounded as soft, shape, union
from forms import aim, box, brick, lathe, loft, move, pipe, rod, rounded, slab, spin
from shapely import affinity
from signs import sign_uv
from skin import unit

NAME, BRAND, BASE = "Travessia", "Tuiuiú", "coach"
HULL = dict(length=13.17, width=2.60, height=3.60, bow=(10, 4), corner=(.86, .50), top=2.74, roundness=3.1, tuck=.020, tumble=.052, bottom=.27, wrap=.30,
            lean_f=((.27, .08), (.62, .0), (1.05, .015), (1.9, .13), (2.9, .36), (3.65, .50)), lean_r=((.27, .09), (.70, .0), (1.7, .02), (2.9, .13), (3.65, .27)))
SIZE = dict(length_m=13.2, width_m=2.60, height_m=3.63, outside=["roof_unit", "mirror_l", "mirror_r"])  # as the kit does with buses
WHEELS = {f"wheel_{a}{e}": (s * x, .5217, z) for a, x, z in (("f", 1.075, 4.05), ("m", .935, -2.25), ("r", 1.075, -3.60)) for s, e in ((1, "l"), (-1, "r"))}
SPECS = {"wheel_f": (.5217, .295, 0), "wheel_m": (.5217, .63, .335), "wheel_r": (.5217, .295, 0)}
AXLES = (4.05, -2.25, -3.60)
LOW, CAB, HIGH = .37, .80, 1.32
HIP = (.62, 1.275, 5.29)
SILL, TOP = 1.94, 2.95
DOOR = (5.84, 5.02)
DOORS = {"door_bus_1": DOOR}
LEAVES = {"door_bus_1_a": ((0, 1, 0), 84)}
LEFT = ((4.70, 3.08), (3.02, 1.40), (1.34, -.28), (-.34, -1.96), (-2.02, -3.64), (-3.70, -5.90))
HATCHES = ((3.32, 1.70), (1.66, .04), (0.0, -1.55))
PITCH, FIRST = .84, 3.98
SEATS = [(x, HIGH + .54, FIRST - PITCH * k, 0) for k in range(12) for x in (.955, .48, -.48, -.955) if k < 10 or x > 0]
STANDS = [(0, HIGH, z) for z in (3.4, 1.8, .2, -1.4, -3.0, -4.6)]
ENTER = {"driver": (-2.28, 5.24)}  # clear of the leaf that swings out
DOOR_Z, AISLE, GRAB = 5.42, .27, (-1.02, 1.24, 5.88)
WIPE = {"wiper_l": 76, "wiper_r": 76}
OPEN = {"engine_lid": 70}
LOOKS = dict(
    paints=[dict(name="Reef white", color=[.76, .77, .76], flake=.0), dict(name="Silver sand", color=[.42, .43, .44], flake=.6), dict(name="Pitanga red", color=[.42, .014, .012], flake=.2), dict(name="River blue", color=[.012, .085, .30], flake=.3),
            dict(name="Night black", color=[.012, .013, .016], flake=.4), dict(name="Ipê orange", color=[.68, .17, .012], flake=.0), dict(name="Mata green", color=[.012, .10, .045], flake=.3)],
    rims=[dict(name="Forged, bright", style="steel", color=[.70, .71, .73]), dict(name="Steel, silver", style="steel", color=[.50, .51, .53])],
    interiors=[dict(name="Wine", leather=[.045, .040, .040], fabric=[.16, .028, .032], thread=[.45, .30, .20]), dict(name="Blue", leather=[.030, .032, .038], fabric=[.028, .060, .16], thread=[.30, .36, .45]), dict(name="Sand", leather=[.20, .15, .10], fabric=[.24, .20, .15], thread=[.45, .38, .30]),
               dict(name="Graphite", leather=[.026, .025, .026], fabric=[.060, .062, .068], thread=[.34, .33, .31])], liveries=[])
CABIN_BOX = dict(middle=[0, 2.05, 0], half=[1.23, 1.40, 6.4])
BRIGHT, DEEP = (.62, .30, .02), (.030, .036, .050)
LINE = "EXPRESSO SERRA"


def ground(x):
    """The floor on the way from the kerb to the driver's seat."""
    return 0.0 if x < -1.26 else LOW if x < -.90 else .585 if x < -.62 else CAB


class Lines:
    """The regions of the skin, in (s, v)."""

    def __init__(self, h):
        S, half = h.sz, h.half
        q = lambda x: h.sx(x, True)
        side = lambda z0, z1, v0, v1, r, sign: rect(sign * S(z0), sign * S(z1), v0, v1, r)
        both = lambda g: np.concatenate([g, (g * [-1, 1])[::-1]])
        self.other = lambda g: affinity.scale(g, -1, 1, origin=(half, 0))
        def arch(z, r):
            c = S(z)
            return union(circle(c, .5217, r, 24), rect(c - r, c + r, 0, .5217))
        self.arch = {r: union(*[k for z in AXLES for k in (arch(z, r), mirror(arch(z, r)))]) for r in (.585, .625)}
        self.first, self.last = S(DOOR[0]), 2 * half - S(DOOR[0])
        f = self.first
        # the nose: one tall screen in a black mask that runs into the side glass
        low = flow([(0, 1.085), (.6, 1.095), (1.05, 1.13), (1.38, 1.21), (f, 1.33)])
        up = flow([(f, TOP), (1.42, 3.00), (1.05, 3.045), (.5, 3.06), (0, 3.063)])
        self.mask = shape(both(np.concatenate([low, up])))
        glass = [flow([(0, 1.15), (.6, 1.16), (1.05, 1.195), (1.42, 1.285)]), [(1.50, 2.62)], flow([(1.40, 2.87), (1.0, 2.955), (.5, 2.972), (0, 2.975)])]
        self.screen = shape(both(np.concatenate(glass)), .06)
        self.sign_f = rect(-.76, .76, 2.735, 2.925)
        # the glass of the sides
        tail = [(S(-5.70), SILL), (S(-6.02), SILL + .42), (S(-6.02), TOP - .16), (S(-5.88), TOP)]
        self.band_l = union(shape([(S(4.80), SILL), *tail, (S(4.80), TOP)]), shape([(f, 1.335), (S(4.96), 1.335), (S(4.66), 1.42), (S(4.36), 1.75), (S(4.12), SILL), (S(4.1), TOP), (f, TOP)]))
        self.band_r = mirror(union(shape([(S(4.80), SILL), *tail, (S(4.80), TOP)]), rect(f, S(4.7), 2.62, TOP), shape([(S(5.0), 1.335), (S(4.96), 1.335), (S(4.66), 1.42), (S(4.36), 1.75), (S(4.12), SILL), (S(4.1), TOP), (S(5.0), TOP)])))
        self.panes = {"driver": side(5.80, 4.90, 1.365, TOP - .03, .06, 1)}
        last = shape([(S(LEFT[-1][0]), SILL + .03), (S(-5.68), SILL + .03), (S(-5.985), SILL + .43), (S(-5.985), TOP - .17), (S(-5.87), TOP - .03), (S(LEFT[-1][0]), TOP - .03)], .05)
        for sign, name in ((1, "l"), (-1, "r")):
            for k, (z0, z1) in enumerate(LEFT[:-1]):
                self.panes[f"{name}{k}"] = side(z0, z1, SILL + .03, TOP - .03, .05, sign)
            self.panes[f"{name}5"] = last if sign > 0 else mirror(last)
        self.doorway = {"door_bus_1": side(DOOR[0] - .012, DOOR[1] + .012, .345, 2.60, .05, -1)}
        self.hatch = {f"luggage_{e}{k + 1}": side(z0, z1, .45, 1.32, .035, s) for s, e in ((1, "l"), (-1, "r")) for k, (z0, z1) in enumerate(HATCHES)}
        # lamps of the nose: a boomerang at the corner
        self.lamp_f = soft(shape(flow([(.52, .735), (.60, .665), (1.0, .655), (1.36, .70), (1.62, .82), (1.70, 1.02), (1.66, 1.10), (1.56, 1.03), (1.42, .89), (1.05, .815), (.70, .795)], True, .025)), .012)
        self.grille = shape([(-.82, .55), (-.70, .40), (.70, .40), (.82, .55)], .03)
        self.fog_f = shape([(.92, .41), (1.20, .43), (1.24, .53), (.98, .51)], .025)
        self.chin = rect(-S(5.0), S(5.0), h.bottom, .355)
        # the tail
        self.window_r = shape([(q(.88), 2.12), (q(-.88), 2.12), (q(-.98), 2.24), (q(-.98), 2.78), (q(-.90), 2.86), (q(.90), 2.86), (q(.98), 2.78), (q(.98), 2.24)], .06)
        self.tail_mask = shape([(q(.92), 1.99), (q(-.92), 1.99), (q(-1.10), 2.14), (q(-1.10), 2.88), (q(-1.0), 2.99), (q(1.0), 2.99), (q(1.10), 2.88), (q(1.10), 2.14)], .08)
        self.lid = shape([(q(.84), .70), (q(-.84), .70), (q(-.90), .80), (q(-.90), 1.60), (q(-.84), 1.68), (q(.84), 1.68), (q(.90), 1.60), (q(.90), .80)], .05)
        k0, k1 = q(1.265), q(1.02)
        self.lamp_r = soft(shape(flow([(k0 - .06, .92), (k1 - .01, .84), (k1 + .015, .92), (k1 - .02, 1.38), (k1 - .06, 1.80), (k0 - .10, 1.98), (k0 - .19, 1.94), (k0 - .11, 1.45)], True, .025)), .012)
        self.fog_r = rect(q(.92), q(.66), .46, .52, .02)
        self.chin_r = rect(S(-5.7), 2 * half - S(-5.7), h.bottom, .385)
        self.high_brake = rect(q(.26), q(-.26), 3.03, 3.055, .008)
        # the livery: a deep skirt that rises in a wave to the tail, edged by a bright line
        w = flow([(S(5.75), .26), (S(5.0), .33), (S(3.9), .66), (S(2.7), 1.12), (S(1.2), 1.38), (S(-1.0), 1.36), (S(-2.8), 1.44), (S(-4.2), 1.86), (S(-5.2), 2.46), (S(-6.0), 3.10), (S(-6.6), 3.6)])
        lift = np.interp(np.arange(len(w)), [0, len(w) * .3, len(w) * .75, len(w)], [.030, .045, .10, .30])
        left = rect(f, half, 0, 5)
        whole = lambda g: union(g.intersection(left), self.other(g.intersection(left)))
        self.dark = whole(shape(np.concatenate([w, [(S(-9), 3.6), (S(-9), 0), (S(5.75), 0)]])))
        self.line = whole(shape(np.concatenate([w, (w + np.column_stack([-lift * .5, lift]))[::-1]])))


def dress(m, h):
    L = Lines(h)
    for step in (skins, glazing, front, rear, doors, luggage, trims, marks, mirrors, wipers, sign, lid, lining, floor, engine_bay, seats, racks, cockpit, washroom, under, roof):
        m.tag = step.__name__
        step(m, h, L)


def colours(L, g):
    return [("paint", cut(g, L.dark, L.line), None), ("livery", g.intersection(L.line), BRIGHT), ("livery", cut(g.intersection(L.dark), L.line), DEEP)]


def skins(m, h, L):
    S, half, first, last = h.sz, h.half, L.first, L.last
    right = lambda g: wrap(g, h)
    gone = [L.band_l, right(L.band_r), L.arch[.625], right(L.arch[.625]), right(L.doorway["door_bus_1"]), L.tail_mask, L.lid, L.lamp_r, L.other(L.lamp_r), L.chin_r, L.fog_r, L.other(L.fog_r)]
    gone += [g if n[8] == "l" else right(g) for n, g in L.hatch.items()] + [L.lamp_f, L.other(L.lamp_f)]
    chin = [rect(first - 1, S(5.0), 0, .355), rect(2 * half - S(5.0), last + 1, 0, .355)]
    cap = rect(S(-5.80) - .003, S(-5.80) + .003, 0, SILL + .1)
    flaps = [rect(S(-4.40), S(-5.35), .45, 1.32, .035), rect(2 * half - S(-4.40), 2 * half - S(-5.35), .45, 1.32, .035), rect(S(4.96), S(4.76), .98, 1.20, .03)]
    joints = [f.buffer(.003).difference(f.buffer(-.0002)) for f in flaps]
    side = cut(rect(first, last, h.bottom, 2.965), *gone, *chin, cap, L.other(cap), *joints)
    paint_all(m, h, "vehicle", side, colours(L, side))
    for f in flaps:
        x0, y0, x1, y1 = f.bounds
        m.add("vehicle", "gloss_black", *h.sheet(circle((x0 + x1) / 2, y0 + .06, .016, 6), .0009))
    seams = rect(S(4.75) - .003, S(4.75) + .003, 2, 5)
    top = cut(rect(first, last, 2.97, h.v_top), L.high_brake, seams, L.other(seams), L.tail_mask)
    paint_all(m, h, "vehicle", top, colours(L, top))
    m.add("vehicle", "paint", *h.panel(cut(rect(-first, first, TOP - .1, h.v_top), L.mask), 0, .0, .002, .012))
    lamps = [L.lamp_f, mirror(L.lamp_f), L.fog_f, mirror(L.fog_f), L.grille]
    face = cut(rect(-first + .01, first, h.bottom, 1.345), L.mask, *lamps, L.chin)
    bump = flow([(0, .600), (.52, .600), (.95, .595), (1.35, .63), (first + .1, .74)])
    seam = union(*[shapely.LineString(bump * [k, 1]).buffer(.003, cap_style="flat") for k in (1, -1)])
    m.add("vehicle", "paint", *h.panel(cut(face, seam), 0, .0015, .003, .020))
    m.add("vehicle", "under_black", *h.sheet(cut(rect(-first, first, .30, 1.30), *lamps), -.018))
    m.add("vehicle", "under_black", *h.sheet(cut(rect(first, last, .30, 3.1), *gone), -.018))


def glazing(m, h, L):
    for band, side in ((L.band_l, 1), (L.band_r, -1)):
        holes = [p.buffer(-.012) for n, p in L.panes.items() if (n[0] in "dl") == (side > 0)]
        m.add("vehicle", "rubber", *h.sheet(cut(band.buffer(-.002), *holes, *L.doorway.values()), -.009))
        # black plates round the door and under the step of the glass
        plate = band.intersection(union(rect(side * h.sz(4.74), 0, 0, 9), rect(-99, 99, 0, SILL + .026)))
        m.add("vehicle", "gloss_black", *h.panel(cut(plate, *[g.buffer(.002) for g in [*L.panes.values(), *L.doorway.values()]]), 0, .002, .002, .014))
    for name, p in L.panes.items():
        pane(m, h, "vehicle", p, "glass_side")
        x0, y0, x1, y1 = p.bounds
        if name == "driver":
            mid = h.sz(5.28)
            m.add("vehicle", "gloss_black", *h.panel(rect(mid - .016, mid + .016, y0 + .03, y1 - .03), .003, 0, .002, .012, back=.016))
            m.add("vehicle", "gloss_black", *h.panel(rect(x0 + .03, x1 - .03, 2.36, 2.39), .003, 0, .002, .012, back=.016))
    pane(m, h, "vehicle", L.window_r, "glass_side", .05)
    pane(m, h, "vehicle", L.screen, "glass_front", .045, off=.001)


def front(m, h, L):
    m.add("vehicle", "gloss_black", *h.panel(cut(L.mask, L.screen.buffer(.004)), 0, .002, .002, .014))
    m.add("vehicle", "rubber", *h.sheet(L.screen.buffer(.010).difference(L.screen.buffer(-.012)), -.007))
    m.add("vehicle", "chrome", *move(badge(.36), h.at(0, .945, .002), aim(h.normal(0, .945))))
    B.pocket(m, h, "vehicle", L.grille, .055, "plastic", "under_black", None)
    for k in range(5):
        v = .418 + .027 * k
        s = np.linspace(-1, 1, 11) * (.70 + (v - .40) / .15 * .11)
        m.add("vehicle", "gloss_black", *B.bar(h.at(s, np.full(11, v), -.030), unit(h.normal(s, np.full(11, v)) + [0, .5, 0]), .013, .020))
    s = np.linspace(-.50, .50, 13)  # a bright line joins the lamps
    m.add("vehicle", "chrome", *B.bar(h.at(s, np.full(13, .765), .001), h.normal(s, np.full(13, .765)), .012, .006))
    for side, end in ((1, "l"), (-1, "r")):
        lamp, fog = (L.lamp_f, L.fog_f) if side > 0 else (mirror(L.lamp_f), mirror(L.fog_f))
        B.pocket(m, h, "vehicle", lamp, .085)
        line = lambda pts: flow(np.array(pts, float), step=.025) * [side, 1]
        B.strip_light(m, h, "vehicle", "lamp_drl", line([(.72, .772), (1.05, .792), (1.43, .868), (1.575, 1.005), (1.645, 1.072)]), .017, -.034, .012)
        B.strip_light(m, h, "vehicle", "lamp_turn_" + end, line([(1.20, .690), (1.36, .722), (1.585, .835), (1.665, 1.01)]), .015, -.034, .012)
        for x, r, mat in ((.665, .044, "lamp_high"), (.785, .050, "lamp_low"), (.910, .050, "lamp_low"), (1.030, .044, "lamp_high")):
            v = .717 + (x - .665) * .02
            at = h.at(side * x, v, -.058)
            B.projector(m, "vehicle", mat, at, unit(h.normal(side * x, v) * .35 + [0, 0, 1]), r)
            if x == .785:
                m.node("light_low_" + end, at + [0, 0, .03])
        for s in (1.14, 1.21, 1.28):
            m.add("vehicle", "lamp_position", *h.panel(shape([(side * (s - .016), .735), (side * (s + .014), .742), (side * (s + .022), .790), (side * (s - .008), .783)], .005), -.045, 0, .002, .02))
        B.pocket(m, h, "vehicle", fog, .045)
        B.projector(m, "vehicle", "lamp_drl", h.at(side * 1.08, .470, -.036), (side * .2, 0, 1), .036)
    B.number_plate(m, "vehicle", h.at(0, .685, .014), aim(h.normal(0, .685) * [0, .4, 1]), name="plate_front")


def rear(m, h, L):
    half = h.half
    m.add("vehicle", "gloss_black", *h.panel(cut(L.tail_mask, L.window_r.buffer(.004)), 0, .002, .002, .014))
    m.add("vehicle", "rubber", *h.sheet(L.window_r.buffer(.010).difference(L.window_r.buffer(-.012)), -.007))
    a, b = np.array([L.lamp_r.bounds[0], 0]), np.array([L.lamp_r.bounds[2], 0])
    for side, end in ((1, "l"), (-1, "r")):
        lamp = L.lamp_r if side > 0 else L.other(L.lamp_r)
        B.pocket(m, h, "vehicle", lamp, .055)
        # the middle line of the lamp carries, from below: reverse, turn, brake; a guide of light runs along both edges
        rows = np.linspace(.96, 1.90, 40)
        cuts = [L.lamp_r.intersection(shapely.LineString([(a[0] - 1, v), (b[0] + 1, v)])).bounds for v in rows]
        inner, outer = np.array([[c[2], v] for c, v in zip(cuts, rows)]), np.array([[c[0], v] for c, v in zip(cuts, rows)])
        put = lambda g: np.column_stack([g[:, 0] if side > 0 else 2 * half - g[:, 0], g[:, 1]])
        for edge, inset in ((inner, -.022), (outer, .022)):
            B.strip_light(m, h, "vehicle", "lamp_tail", put(edge + [inset, 0])[::2], .014, -.030, .012)
        mid = (inner + outer) / 2
        for v0, v1, mat in ((.98, 1.13, "lamp_reverse"), (1.16, 1.40, "lamp_turn_" + end), (1.43, 1.84, "lamp_brake")):
            pick = mid[(rows >= v0) & (rows <= v1)]
            wide = float(np.mean((inner - outer)[(rows >= v0) & (rows <= v1), 0])) - .135
            B.strip_light(m, h, "vehicle", mat, put(pick), max(wide, .03), -.046, .014)
            for k in range(0 if C.COARSE else int((v1 - v0) / .035)):  # facets
                c = pick[int((k + .5) / int((v1 - v0) / .035) * len(pick))]
                s_, v_ = put(c[None])[0]
                m.add("vehicle", mat, *move(brick((max(wide, .03) * .92, .016, .012), .004), h.at(s_, c[1], -.034), aim(h.normal(s_, c[1]))))
        m.add("vehicle", "lamp_fog" if side > 0 else "lamp_brake_none", *h.panel(L.fog_r if side > 0 else L.other(L.fog_r), .002, .002, .003, .012))
    m.add("vehicle", "lamp_brake", *h.panel(L.high_brake, .003, .0, .003, .012))
    at = h.at(half, .565, .016)
    B.number_plate(m, "vehicle", at, aim(h.normal(half, .565) * [0, .2, 1]), name="plate_rear")
    for x in (-.10, .10):
        m.add("vehicle", "gloss_black", *box((.060, .020, .034), .006, 1, at + [x, .092, -.006]))
        m.add("vehicle", "lamp_plate", *brick((.036, .004, .018), .001, at + [x, .081, -.010]))
    m.node("exhaust_1", (.90, .30, -6.45))
    m.add("vehicle", "chrome", *move(lathe([(.044, -.16), (.044, .02), (.038, .02), (.034, -.14)][::-1], 20 if not C.COARSE else 8, 30), (.90, .325, -6.47), B.to((0, 0, -1))))


def doors(m, h, L):
    """One wide leaf that swings out about its front edge: a painted lower half, glass above."""
    S, region = h.sz, L.doorway["door_bus_1"]
    m.node("door_bus_1", h.at(-S((DOOR[0] + DOOR[1]) / 2), .36, -.05))
    hinge = h.at(-S(DOOR[0] - .004), 1.3, .010) * [1, 0, 1] + [0, .36, 0]
    node = m.node("door_bus_1_a", hinge, "door_bus_1")
    body = region.buffer(-.002)
    x0, y0, x1, y1 = body.bounds
    glass = rect(x0 + .055, x1 - .055, 1.30, y1 - .060, .05)
    black = body.intersection(rect(x0 - 1, x1 + 1, 1.215, 9))
    paint = cut(body, black.buffer(.002))
    paint = wrap(paint, h)
    paint_all(m, h, node, paint, colours(L, paint), hem=.040)
    m.add(node, "gloss_black", *h.panel(cut(black, glass), 0, .001, .003, .040))
    m.add(node, "glass_side", *h.sheet(glass.buffer(.004), -.006))
    m.add(node, "wall_dark", *h.sheet(cut(body, glass), -.042, flip=True))
    m.add(node, "gloss_black", *h.reveal(glass, -.004, -.042, 0))
    m.add(node, "seat_shell", *inner_plate(h, rect(x0 + .06, x1 - .06, .62, 1.14, .04), -.042, .014))
    s0, s1 = x0 + .10, x1 - .10
    m.add(node, "pole", *pipe([h.at(s0, 1.18, -.044), h.at(s0 + .01, 1.20, -.105), h.at(s1 - .01, 1.42, -.105), h.at(s1, 1.44, -.044)], .0155, 10 if not C.COARSE else 4, .06))
    at, n = h.at(x0 + .12, 1.10, .001), h.normal(x0 + .12, 1.10)  # a flush pull outside
    m.add(node, "gloss_black", *move(slab(rounded(.17, .055, .016), .008, .003, 2), at, aim(n)))
    m.add(node, "chrome", *move(slab(rounded(.12, .020, .006), .006, .002, 1), at + n * .008, aim(n)))
    m.add("vehicle", "gloss_black", *h.reveal(region, -.002, -.075, 0))
    m.add("vehicle", "rubber", *h.walls(region.buffer(-.010), [(.010, -.050), (.004, -.046), (-.006, -.050), (-.006, -.062), (.010, -.066)], flip=True))


def luggage(m, h, L):
    """Hatches along the hold, hung at their upper edge, and what lies behind them."""
    X, y0, y1, za, zb = 1.215, .425, 1.255, 3.36, -1.59
    walls = [[(-X, y0, zb), (X, y0, zb), (X, y0, za), (-X, y0, za)], [(-X, y1, zb), (X, y1, zb), (X, y1, za), (-X, y1, za)], [(-X, y0, za), (X, y0, za), (X, y1, za), (-X, y1, za)], [(-X, y0, zb), (X, y0, zb), (X, y1, zb), (-X, y1, zb)]]
    inward(m, walls[:1], (0, .85, .9), "floor_grey"), inward(m, walls[1:], (0, .85, .9), "wall_dark")
    for z in (1.68, .02):
        for s in (1, -1):
            m.add("vehicle", "steel_grey", *box((.10, y1 - y0, .035), .006, 1, (s * (X - .05), (y0 + y1) / 2, z)))
    cases = [((.46, .30, .70), (.72, .15, 2.75), 4, "case_blue"), ((.42, .26, .62), (.70, .13, 1.95), -9, "case_red"), ((.50, .34, .74), (-.66, .17, 2.55), 6, "case_grey"), ((.60, .32, .40), (.62, .16, .95), 12, "case_green"), ((.44, .27, .64), (-.70, .135, .62), -5, "case_blue"), ((.46, .28, .66), (-.62, .14, -.75), 8, "case_red"), ((.42, .25, .60), (.72, .125, -.40), 0, "case_grey")]
    for name, c in (("case_blue", (.02, .045, .13)), ("case_red", (.20, .018, .016)), ("case_grey", (.06, .062, .066)), ("case_green", (.025, .070, .040))):
        B.MAP[name] = ("plastic", c)
    for size, at, deg, name in cases:
        c = np.array(at) + [0, y0, 0]
        turn = spin("y", deg)
        m.add("vehicle", name, *move(box(size, .045, 2), c, turn))
        if not C.COARSE:
            for k in (-.3, -.1, .1, .3):
                m.add("vehicle", name, *move(box((size[0] * .10, .012, size[2] * .90), .005, 1), c + turn @ np.array([size[0] * k, size[1] / 2, 0]), turn))
            m.add("vehicle", "plastic", *move(pipe([(-.08, 0, 0), (-.07, 0, .03), (.07, 0, .03), (.08, 0, 0)], .009, 7, .04), c + turn @ np.array([0, 0, size[2] / 2]), turn))
    for name, g in L.hatch.items():
        s = 1 if name[8] == "l" else -1
        x0, v0, x1, v1 = g.bounds
        node = m.node(name, h.at((x0 + x1) / 2, v1 - .004, -.010))
        body = g.buffer(-.002)
        w = body if s > 0 else wrap(body, h)
        paint_all(m, h, node, w, colours(L, w), hem=.030)
        m.add(node, "wall_dark", *h.sheet(body.buffer(-.002), -.030, flip=True))
        for v in (.56, 1.20):
            ss = np.linspace(x0 + .08, x1 - .08, 7)
            m.add(node, "steel_grey", *B.bar(h.at(ss, np.full(7, v), -.030), -h.normal(ss, np.full(7, v)), .045, .016))
        lid_pull(m, h, node, .56, (x0 + x1) / 2)
        way = g.buffer(-.010)
        m.add("vehicle", "under_black", *h.reveal(way, -.020, -.075, 0))
        m.add("vehicle", "rubber", *h.walls(way.buffer(-.010), [(.010, -.034), (.002, -.030), (-.006, -.034), (-.006, -.046), (.010, -.050)], flip=True))
        for q in (x0 + .10, x1 - .10):  # gas struts, folded
            m.add(node, "steel_grey", *rod(h.at(q, 1.16, -.050), h.at(q, .74, -.052), .011, 8 if not C.COARSE else 4))


def trims(m, h, L):
    S, half = h.sz, h.half
    put = lambda mat, region, off=.004, hem=.016, gap=.001, r=.003: m.add("vehicle", mat, *h.panel(region, off, gap, r, hem))
    put("plastic", cut(L.chin, L.arch[.625], *L.doorway.values()))
    put("plastic", cut(L.chin_r, L.fog_r))
    m.add("vehicle", "plastic", *h.panel(cut(L.arch[.625], L.arch[.585], rect(-half, half, -1, h.bottom)), .010, 0, .006, .026))
    for side, end in ((1, "l"), (-1, "r")):
        put("chrome", rect(side * S(4.05), side * S(-5.6), SILL - .038, SILL - .022, .004), .003, .008, 0, .002)
        for z in (4.86, -1.62):
            put("lamp_turn_" + end, rect(side * S(z + .06), side * S(z - .06), .80, .845, .015), .008, .010)
        for z in (3.38, 1.70, .04, -4.36, -5.40):
            put("lamp_turn_none", rect(side * S(z), side * S(z - .10), .385, .425, .008), .006, .008)
    for x in (-.62, -.22, .22, .62):
        m.add("vehicle", "gloss_black", *h.sheet(circle(h.sx(x, True), .43, .012, 6), .0002))


def marks(m, h, L):
    S, half = h.sz, h.half
    stickers(m, h, "rodoviario", S(1.35), 1.655, 3.3, DEEP)
    stickers(m, h, "rodoviario", -S(1.35), 1.655, 3.3, DEEP)
    stickers(m, h, "rodoviario", half, 1.855, 1.35, (.80, .80, .80))
    for s, v in ((S(-4.88), 1.05), (-S(-4.88), 1.05)):
        stickers(m, h, "frota:5310", s, v, .42, (.80, .80, .80))
    stickers(m, h, "frota:5310", h.sx(-.72), .985, .30, DEEP)


def mirrors(m, h, L):
    for s in (1, -1):
        root = h.at(s * 1.42, 2.95, .008)
        B.mirror_arm(m, s, root, root + [s * .13, .0, .36], (s * (h.half_w + .14), 2.22, root[2] + .33), (.245, .50), 9)


def wipers(m, h, L):
    B.wiper(m, h, 1, (.12, 1.115), (.70, 1.225), 1.0, "wiper_l", 76)
    B.wiper(m, h, -1, (-1.06, 1.150), (-.46, 1.225), 1.0, "wiper_r", 76)


def sign(m, h, L):
    B.sign_on(m, h, "vehicle", L.sign_f, -.030, sign_uv(LINE))
    m.add("vehicle", "under_black", *h.panel(L.sign_f.buffer(.015, join_style="mitre"), -.0305, 0, .003, .04, back=.06))


def lid(m, h, L):
    half = h.half
    node = m.node("engine_lid", h.at(half, 1.677, -.010))
    slots = union(*[rect(h.sx(x + .32, True), h.sx(x - .32, True), v, v + .020, .008) for x in (-.42, .42) for v in np.arange(.98, 1.30, .042)])
    body = L.lid.buffer(-.003)
    plate = cut(body, slots)
    paint_all(m, h, node, plate, colours(L, plate), hem=.024, gap=0)
    m.add(node, "under_black", *h.sheet(body.buffer(-.02), -.020))
    m.add(node, "plastic", *h.sheet(body.buffer(-.004), -.024, flip=True))
    lid_inside(m, h, node, (-.55, 0, .55), (.80, 1.58), .78)
    lid_pull(m, h, node, .80)
    m.add(node, "chrome", *move(badge(.28), h.at(half, 1.47, .002), aim(h.normal(half, 1.47))))


# ---------------------------------------------------------------- inside
def lining(m, h, L):
    S, half, D, first = h.sz, h.half, -.058, h.sz(4.86)
    windows = {n: p.buffer(-.016) for n, p in L.panes.items()}
    tail, screen, way = L.window_r.buffer(-.016), L.screen.buffer(-.010), L.doorway["door_bus_1"]
    holes = [p if n[0] in "dl" else wrap(p, h) for n, p in windows.items()] + [tail]
    wall = cut(rect(first, 2 * half - first, 1.28, 3.10), *holes, rect(h.sx(1.14, True), h.sx(-1.14, True), 0, 1.73))
    dado = rect(0, 9 * half, 0, SILL - .02)
    m.add("vehicle", "wall_dark", *h.sheet(wall.intersection(dado), D, flip=True))
    m.add("vehicle", "wall_light", *h.sheet(cut(wall, dado), D, flip=True))
    m.add("vehicle", "wall_dark", *h.sheet(cut(rect(-first, first, .36, 3.10), screen, windows["driver"], way), D, flip=True))
    m.add("vehicle", "ceiling", *h.sheet(rect(-half, half, 3.10, h.v_top), D, flip=True))
    for g in [*windows.values(), tail, screen]:
        m.add("vehicle", "wall_dark", *h.reveal(g, -.006, D, 0))
    for side in (1, -1):
        for a, b in zip(LEFT[:-1], LEFT[1:]):
            s = side * S((a[1] + b[0]) / 2)
            m.add("vehicle", "wall_light", *inner_plate(h, rect(s - .035, s + .035, SILL, 2.96), D, .020))
            for dz in (-.13, .13):  # curtains, drawn back
                q = np.linspace(-.075, .075, 25 if not C.COARSE else 5)
                line = h.at(s + dz + q, np.full(len(q), 1.97), -.075) - h.normal(s + dz + q, np.full(len(q), 1.97)) * (.012 * np.cos(q / .15 * 2 * np.pi * 5))[:, None]
                top = h.at(s + dz + q * .9, np.full(len(q), 2.90), -.080) - h.normal(s + dz + q, np.full(len(q), 2.90)) * (.010 * np.cos(q / .15 * 2 * np.pi * 5))[:, None]
                p, n, t = open_strip(np.array([line, top]), 80, (-side, 0, 0))
                m.add("vehicle", "fabric", p, n, t)


def floor(m, h, L):
    ZF, aisle = 4.78, .27
    floor_plate(m, cut(outline_in(h, 1.6, -.05, -6.30, ZF), shapely.box(-aisle, 4.22, aisle, ZF)), HIGH)
    # three steps up from the driver to the aisle
    ys, zs = (CAB, .973, 1.147, HIGH), (4.78, 4.50, 4.22)
    for k in range(3):
        riser(m, zs[k], ys[k], ys[k + 1], -aisle, aisle)
        if k < 2:
            floor_plate(m, shapely.box(-aisle, zs[k + 1], aisle, zs[k]), ys[k + 1])
        m.add("vehicle", "floor_edge", *box((2 * aisle, .012, .045), .004, 1, (0, ys[k + 1] + .001, zs[k] - .022)))
    for s in (1, -1):
        side_wall(m, "wall_dark", [(4.78, CAB), (4.78, HIGH), (4.22, HIGH), (4.22, 1.147), (4.50, 1.147), (4.50, .973), (4.78, .973)], s * aisle, -s)
        m.add("vehicle", "lamp_cabin", *brick((.004, .020, .10), .001, (s * (aisle - .002), 1.235, 4.36)))
    # the landing with the driver's place, and the steps down to the door
    way = shapely.box(-1.4, DOOR[1] - .02, -.62, DOOR[0] + .02)
    floor_plate(m, cut(outline_in(h, .82, -.05, ZF, 7), way), CAB)
    z0, z1 = DOOR[1] - .02, DOOR[0] + .02
    for x0, x1, y, above in ((-.90, -.62, .585, CAB), (-1.24, -.90, LOW, .585)):
        floor_plate(m, shapely.box(x0, z0, x1, z1), y)
        side_wall(m, "wall_dark", [(z0, y), (z1, y), (z1, above), (z0, above)], x1, -1)
        m.add("vehicle", "floor_edge", *box((.045, .012, z1 - z0), .004, 1, (x1 + .022, above + .001, (z0 + z1) / 2)))
    m.add("vehicle", "floor_edge", *box((.045, .012, z1 - z0 - .02), .004, 1, (-1.225, LOW + .001, (z0 + z1) / 2)))
    for z, f in ((z0, 1), (z1, -1)):
        loop_face(m, "wall_dark", [(-1.25, LOW), (-.90, LOW), (-.90, .585), (-.62, .585), (-.62, CAB), (-1.25, CAB)], z, f)
    for s in (1, -1):
        loop_face(m, "wall_dark", [(s * aisle, CAB), (s * 1.24, CAB), (s * 1.24, HIGH), (s * aisle, HIGH)], ZF, 1)
    m.add("vehicle", "mat", *box((.60, .012, .62), .005, 1, (HIP[0], CAB + .006, HIP[2] + .38)))
    m.add("vehicle", "mat", *box((.46, .006, 9.6), .002, 1, (0, HIGH + .003, -.70)))
    m.add("vehicle", "wall_dark", *box((2.40, 1.0, .03), .008, 1, (0, HIGH + .32, -6.02)))
    floor_plate(m, outline_in(h, 2.0, -.05, -8, -6.02), 1.98, "wall_dark")


def engine_bay(m, h, L):
    engine_room(m, h, L.lid.buffer(-.012), 1.14, -6.42, (.34, 1.24, 1.72), (-5.30, -5.98))
    B.engine(m, -6.36, .42)


def seats(m, h, L):
    m.node("seat_driver", HIP)
    B.driver_seat(m, HIP, CAB)
    for k, (x, y, z, _) in enumerate(SEATS):
        m.node(f"seat_{k + 1:02d}", (x, y, z))
        side = 1 if x > 0 else -1
        aisle = abs(x) < .7
        B.soft_seat(m, "vehicle", (x, y, z), .222, .76, 7, arms=(-side,) if aisle else ())
        if aisle:
            mid = x + side * .2375
            m.add("vehicle", "metal_dark", *box((.92, .040, .05), .006, 1, (mid, y - .215, z + .22)))
            m.add("vehicle", "metal_dark", *box((.92, .040, .05), .006, 1, (mid, y - .215, z - .02)))
            m.add("vehicle", "metal_dark", *box((.045, .33, .30), .010, 1, (x + side * .02, HIGH + .165, z + .10)))
            m.add("vehicle", "leather", *move(box((.040, .055, .32), .014, 1), (mid, y + .125, z + .04)))
            m.add("vehicle", "plastic", *box((.030, .30, .36), .010, 1, (x - side * .245, y - .10, z + .08)))
        # the back: a shell with a net and a folding tray
        lean = np.radians(18)
        turn = spin("x", -np.degrees(lean))
        at = np.array([x, y + .22, z - .275])
        m.add("vehicle", "seat_shell", *move(box((.41, .66, .030), .012, 1), at + [0, .05, 0], turn))
        m.add("vehicle", "plastic", *move(box((.36, .22, .022), .008, 1), at + turn @ np.array([0, .20, -.022]), turn))
        m.add("vehicle", "mesh", *move(box((.34, .20, .012), .005, 1), at + turn @ np.array([0, -.12, -.020]), turn))
    for k, at in enumerate(STANDS):
        m.node(f"stand_{k + 1:02d}", at)


def racks(m, h, L):
    """Racks for bags over the seats, with lights, vents and a rail; screens; hatches."""
    fine = not C.COARSE
    for s in (1, -1):
        z0, z1 = 4.55, -5.95 if s > 0 else -4.62
        prof = np.array([(1.200, 2.985), (1.10, 2.945), (.74, 2.925), (.665, 2.955), (.640, 3.06), (.655, 3.17), (.72, 3.215), (.74, 3.42)]) * [s, 1]
        m.add("vehicle", "wall_light", *open_strip(np.array([np.column_stack([prof, np.full(8, z)]) for z in (z0, z1)]), 38, (-s, -.6, 0)))
        for z, f in ((z0, 1), (z1, -1)):
            loop_face(m, "wall_light", np.concatenate([prof, [(s * .95, 3.34), (s * 1.10, 3.16), (s * 1.17, 3.02)]]), z, f)
        n = int((z0 - z1) / 1.68)
        for k in range(n):
            za, zb = z0 - .04 - 1.68 * k, z0 - .04 - 1.68 * (k + 1) + .03
            line = np.array([[s * .647, 3.115, z] for z in (za, (za + zb) / 2, zb)])
            m.add("vehicle", "lamp_cabin", *B.bar(line, np.tile([-s, .12, 0], (3, 1)), .030, .006))
            m.add("vehicle", "gloss_black", *brick((.006, .012, .16), .002, (s * .644, 3.03, (za + zb) / 2))) if fine else None
        m.add("vehicle", "chrome", *rod((s * .652, 2.93, z0 - .05), (s * .652, 2.93, z1 + .05), .011, 10 if fine else 4))
        for k in range(12 if s > 0 else 10) if fine else ():  # vents, reading lights, call button over each pair
            z = FIRST - PITCH * k + .14
            m.add("vehicle", "wall_dark", *box((.24, .014, .11), .005, 1, (s * .90, 2.928, z)))
            for x in (.84, .96):
                m.add("vehicle", "under_black", *move(lathe([(0, .012), (.016, .011), (.020, .004), (.020, 0)], 12, 40), (s * x, 2.922, z + .022), B.to((0, -1, 0))))
                m.add("vehicle", "lamp_cabin", *move(lathe([(0, .004), (.009, .003), (.011, 0)], 10, 50), (s * x, 2.922, z - .028), B.to((0, -1, 0))))
    for z in (2.6, -3.4):
        m.add("vehicle", "wall_light", *move(slab(rounded(.62, .62, .06), .030, .010, 2), (0, 3.545, z), spin("x", 90)))
        m.add("vehicle", "stop_red", *box((.14, .016, .025), .005, 1, (0, 3.507, z + .22)))
    for z in (4.30, -.40):
        m.add("vehicle", "gloss_black", *move(box((.56, .34, .035), .010, 2), (0, 3.30, z), spin("x", 12)))
        picture(m, "vehicle", "screen", np.array([0, 3.30, z]) + spin("x", 12) @ np.array([0, 0, -.0185]), spin("x", 12) @ spin("y", 180), (.52, .30), (.09, 0, .66, 1), .006)
        m.add("vehicle", "plastic", *rod((0, 3.46, z + .03), (0, 3.55, z + .03), .02, 8))
    s = np.linspace(h.sx(-1.16), h.sx(1.16), 13)
    m.add("vehicle", "wall_dark", *open_strip(np.array([h.at(s, np.full(13, v), o) for v, o in ((2.995, -.059), (3.0, -.14), (3.10, -.30), (3.24, -.34), (3.36, -.07))]), 40, (0, -.2, -1)))


def cockpit(m, h, L):
    fine = not C.COARSE
    driver_place(m, h, HIP, CAB, CAB, (-.50, -.46, -.30, -.05, .12, .22, .40, .62, .84, 1.00, 1.10, 1.155))
    # low walls behind the driver and behind the steps, with rails and a clear screen
    z = 4.74
    for x0, x1 in ((.29, 1.19), (-1.19, -.29)):
        c = (x0 + x1) / 2
        m.add("vehicle", "wall_dark", *box((x1 - x0, 1.30, .035), .014, 1, (c, CAB + .65, z)))
        m.add("vehicle", "glass_side", *move(slab(rounded(x1 - x0 - .06, .62, .05), .008, .002, 1), (c, 2.44, z - .004)))
        m.add("vehicle", "chrome", *rod((x0 + .02, 2.115, z), (x1 - .02, 2.115, z), .014, 10 if fine else 4))
    for x in (.285, -.285):
        B.pole(m, (x, CAB, z), (x, 3.40, z), .0165, "chrome")
    B.pole(m, (-.60, CAB, 4.99), (-.60, 1.72, 4.99), .0165, "chrome")
    m.add("vehicle", "chrome", *rod((-.60, 1.70, 4.99), (-.60, 1.70, 4.755), .0165, 10 if fine else 4))
    m.add("vehicle", "chrome", *pipe([(-1.20, 1.10, 5.88), (-1.10, 1.12, 5.90), (-.74, 1.52, 5.90), (-.66, 1.54, 5.92)], .015, 10 if fine else 4, .06))
    # guide's folding seat, fridge, inner mirror, blinds, a monitor for the cameras
    m.add("vehicle", "leather", *box((.40, .07, .36), .025, 2, (-.02, CAB + .46, 4.955)))
    m.add("vehicle", "metal_dark", *box((.10, .43, .10), .01, 1, (-.02, CAB + .215, 4.88)))
    at, turn = h.at(0, 2.62, -.20) * [0, 1, 1] + [.12, 0, 0], aim((.12, -.22, -1))
    m.add("vehicle", "plastic", *move(slab(rounded(.42, .16, .05), .030, .012, 2), at - turn[:, 2] * .032, turn))
    m.add("vehicle", "mirror", *move(slab(rounded(.40, .14, .045), .002, .0006, 1), at - turn[:, 2] * .001, turn))
    m.add("vehicle", "plastic", *rod(at + [0, .06, .01], at + [0, .24, .06], .010, 8))
    for a, b in ((.10, 1.10), (-1.10, -.10)):
        s, v = np.linspace(h.sx(a), h.sx(b), 9), np.full(9, 2.56)
        m.add("vehicle", "mesh", *B.bar(h.at(s, v, -.085), -h.normal(s, v), .26, .006))
        m.add("vehicle", "chrome", *B.bar(h.at(s, v - .135, -.083), -h.normal(s, v), .014, .012))


def washroom(m, h, L):
    """A small room in the last two rows of the kerb side."""
    x0, x1, z0, z1 = -1.20, -.30, -5.98, -4.70
    m.add("vehicle", "wall_light", *box((x1 - x0, 1.62, .030), .010, 1, ((x0 + x1) / 2, HIGH + .81, z1)))
    m.add("vehicle", "wall_light", *box((.030, 2.02, z1 - z0), .010, 1, (x1, HIGH + 1.01, (z0 + z1) / 2)))
    m.add("vehicle", "wall_dark", *box((.012, 1.82, .60), .004, 1, (x1 + .018, HIGH + .95, z1 - .40)))
    m.add("vehicle", "chrome", *box((.030, .022, .10), .006, 1, (x1 + .035, HIGH + 1.0, z1 - .62)))


def under(m, h, L):
    fine = not C.COARSE
    wheel_boxes(m, h, [(4.05, .5217, .640, CAB, .655), (-2.25, .5217, .625, HIGH, .545), (-3.60, .5217, .625, HIGH, .68)], cover=False)
    wells = [shapely.box(min(s * .54, s * 1.4), z - .60, max(s * .54, s * 1.4), z + .60) for s in (1, -1) for z in AXLES]
    gaps = [shapely.box(-.56, z - .30, .56, z + .30) for z in AXLES[1:]]
    floor_plate(m, cut(outline_in(h, .36, -.03), *wells, *gaps), .300, "under_black", down=True)
    put = lambda mat, part: m.add("vehicle", mat, *part)
    for z in AXLES[1:]:
        put("under_black", box((1.12, .02, .64), .004, 1, (0, 1.0, z)))
        for zz, f in ((z - .30, 1), (z + .30, -1)):
            riser(m, zz, .30, 1.0, -.56, .56, "under_black", f)
    B.axle(m, -2.25, .5217, .62)
    for z, x in ((4.05, .80), (-3.60, .85)):
        put("metal_dark", rod((-x, .48, z), (x, .48, z), .055, 12 if fine else 5))
    for s in (1, -1):
        for z in (-2.05, -3.42):
            put("rubber", rod((s * .48, .60, z), (s * .48, .98, z), .115, 16 if fine else 6, bevel=.02))
        put("rubber", box((.58, .30, .010), .002, 1, (s * .95, .28, -4.26)))
        put("rubber", box((.34, .26, .010), .002, 1, (s * 1.07, .27, 3.42)))
    put("steel_grey", rod((.90, .325, -5.7), (.90, .325, -6.44), .040, 12 if fine else 5))


def roof(m, h, L):
    B.roof_unit(m, -.60, h.height - .025, 2.75, 1.80, .20)
    for z in (2.6, -3.4):
        m.add("vehicle", "wall_light", *move(slab(rounded(.70, .70, .08), .028, .010, 2), (0, h.height - .024, z), spin("x", -90)))
    at = np.array([.0, h.height - .012, 4.0])
    m.node("roof_unit_antenna", at, "roof_unit")
    fin = [[(x * k, y, z) for x, z in ((-.018, .06), (.018, .06), (.026, -.06), (-.026, -.06))] for k, y in ((1.0, 0), (.6, .045))]
    m.add("roof_unit_antenna", "gloss_black", *move(loft(fin, sharp=40), at))


def parts(part, nodes, axes):
    return [part(n, "hinge", (0, 0, 1 if n[8] == "l" else -1), open_deg=80, seconds=1.4) for n in nodes if n.startswith("luggage_")]


def fleet(fl, h, level):
    L = Lines(h)
    whole_bus(fl, h, L, level, sys.modules[__name__], dict(
        colours=[(L.line, BRIGHT), (L.dark, DEEP)], turn=[(1.20, .68), (1.40, .71), (1.62, .84), (1.68, 1.0), (1.62, .99), (1.55, .86), (1.36, .745), (1.20, .715)], head=[(.55, .70), (1.18, .69), (1.36, .76), (1.58, .92), (1.62, 1.07), (1.36, .87), (.70, .795)],
        tail=[(1.43, 1.92, 3), (1.16, 1.43, 8), (.86, 1.16, 12)], top=TOP, door_top=2.60, door_glass=1.30, landing=CAB, out=True, ends=(DOOR[0], -6.0),
        mirror=(h.half_w - .010, 2.22, 6.30), unit=((1.72, 2.65), -.60), plates=(.685, .565)))
