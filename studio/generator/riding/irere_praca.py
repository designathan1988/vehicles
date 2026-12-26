"""Irerê Praça 160: a city scooter with big wheels, a flat floor to step through and a covered engine at the back wheel. All of it is made here."""
import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from forms import lathe, move, rod, slab, spin
from moto_parts import console, controls, disc_holes, guard, indicator, lens_bowl, mirror, pads, plate_set, road_guard, side_plate, tail_lamp
from skin import unit
from two_wheels import BLACK_, STEEL_, aim, block, half_ring, light_tyre, prism, ribbon, shell, solid, spring, tube, turned, tyre

BASE, BRAND, NAME = "moto", "Irerê", "Praça 160"
HF, HR = np.array([0, .3136, .6640]), np.array([0, .3096, -.6555])
RF, RR, SEAT_R = .3186, .3096, .2260
HIP = np.array([0, .862, -.335])
GRIP = HIP + [.300, .200, .530]
RAKE = np.radians(26.5)
UP = np.array([0, np.cos(RAKE), -np.sin(RAKE)])
HEAD = np.array([0, .800, .377])  # on the steering axis
PARTS = [dict(node="handlebar", moves="steer", axis=UP, ratio=1.0), dict(node="wheel_f", moves="wheel", axis=(1, 0, 0), steers=False), dict(node="wheel_r", moves="wheel", axis=(1, 0, 0), steers=False), dict(node="stand", moves="hinge", axis=(1, 0, .15), open_deg=-84, seconds=.5)]
STEP = (0, .50, .02)  # the right foot goes over the floor, not over the seat
OVER = STEP


def wheel(k, node, hub, radius, width):
    near = k.near
    q = tyre(radius, width, SEAT_R, 72, .60, 7, 3) if not near else light_tyre(radius, width, SEAT_R, 24)
    k.put(node, "tyre", (q[0] + hub, *q[1:]), "tyres", share=0 if near else 1)
    b = width * .37
    rim = [(SEAT_R + .004, b), (SEAT_R + .006, b - .002), (SEAT_R - .004, b - .006), (SEAT_R - .012, b * .6), (SEAT_R - .022, b * .42), (SEAT_R - .024, 0), (SEAT_R - .022, -b * .42), (SEAT_R - .012, -b * .6), (SEAT_R - .004, -b + .006), (SEAT_R + .006, -b + .002), (SEAT_R + .004, -b)] if not near else [(SEAT_R + .004, b), (SEAT_R - .022, b * .3), (SEAT_R - .022, -b * .3), (SEAT_R + .004, -b)]
    q = lathe(rim, 24 if near else 72, 40)
    k.put(node, "rim", (q[0] + hub, *q[1:]), "rims", share=0 if near else 1)
    # five spokes that part in two towards the rim
    for j in range(5):
        a0 = 2 * np.pi * j / 5 + .3
        for side in (1, -1):
            if near:
                P = lambda r, a: hub + [0, np.cos(a) * r, np.sin(a) * r]
                k.put(node, "rim", prism(P(.04, a0), P(SEAT_R - .02, a0 + side * .20), .011, 4), "rims", share=0)
                continue
            rows = []
            for r, turn, wide, deep in ((.030, .00, .013, .017), (.060, .02, .0125, .015), (.105, .06, .0105, .0125), (.150, .13, .0095, .0110), (.190, .19, .0105, .0105), (SEAT_R - .018, .23, .0150, .0115)):
                a = a0 + side * turn
                u, v = np.array([0, np.cos(a), np.sin(a)]), np.array([0, -np.sin(a), np.cos(a)])
                rows.append([hub + u * r + v * wide * y + [deep * x, 0, 0] for x, y in ((1, .55), (1, -.55), (.55, -1), (-.55, -1), (-1, -.55), (-1, .55), (-.55, 1), (.55, 1))])
            k.put(node, "rim", solid(rows, 1), "rims", share=.8)
    k.put(node, "graphite", move(lathe([(0, .052), (.012, .052), (.014, .046), (.034, .044), (.040, .038), (.040, -.038), (.034, -.044), (.014, -.046), (.012, -.052), (0, -.052)], 8 if near else 30, 30), hub), "hubs")


def front_body():
    rings = []
    for y, front, wide, back in ((.300, .262, .150, .205), (.318, .276, .172, .212), (.380, .290, .190, .226), (.470, .312, .198, .230), (.550, .350, .198, .226), (.615, .418, .194, .220), (.655, .482, .186, .214), (.700, .520, .178, .210), (.765, .532, .170, .206), (.840, .514, .158, .206), (.905, .474, .140, .210), (.952, .424, .116, .216), (.976, .384, .088, .224), (.984, .340, .050, .240)):
        deep = front - back
        rings.append(half_ring([(0, y, front), (wide * .42, y, front - deep * .035), (wide * .74, y, front - deep * .16), (wide * .94, y, front - deep * .40), (wide, y, back + deep * .34), (wide * .95, y, back + deep * .08), (wide * .60, y, back), (0, y, back - .002)]))
    return rings


def back_body():
    rings = []
    for yf, zf, yr, zr, w, tail in ((.330, -.150, .340, -.320, .078, .9), (.352, -.142, .362, -.330, .082, .9), (.420, -.136, .440, -.350, .084, .9), (.490, -.132, .540, -.420, .090, .9), (.555, -.134, .655, -.580, .108, .9), (.612, -.140, .702, -.790, .138, .80), (.660, -.148, .738, -.910, .152, .70), (.705, -.158, .772, -.945, .150, .66), (.738, -.170, .798, -.945, .136, .66), (.752, -.186, .806, -.925, .112, .66)):
        P = lambda x, t: (x, yf + (yr - yf) * t, zf + (zr - zf) * t)
        rings.append(half_ring([P(0, 0), P(w * .55, .008), P(w * .90, .10), P(w, .38), P(w * (.55 + .45 * tail), .72), P(w * tail * .86, .94), P(w * tail * .50, .995), P(0, 1)]))
    return rings


def build(k):
    near = k.near
    N = lambda hi, lo: lo if near else hi
    ax = lambda y, ahead=0.0, x=0.0: HEAD + UP * ((y - HEAD[1]) / UP[1]) + np.array([x, 0, 0]) + ahead * np.array([0, np.sin(RAKE), np.cos(RAKE)])
    h = k.node("handlebar", HEAD)
    k.node("wheel_f", HF, h), k.node("wheel_r", HR)
    wheel(k, "wheel_f", HF, RF, .090), wheel(k, "wheel_r", HR, RR, .104)
    # ------------------------------------------------------------ the body: nose and shield, floor, back
    nose = solid(front_body(), N(3, 1))
    k.put("vehicle", "paint", nose, "nose", share=.45)
    p, n, _ = solid(front_body(), 3)
    face_ = (n[:, 2] > .12) & (p[:, 2] > .3)
    line, close_ = LinearNDInterpolator(p[face_][:, :2], p[face_][:, 2]), NearestNDInterpolator(p[face_][:, :2], p[face_][:, 2])
    def skin(x, y, out=.003):
        z = line(x, y)
        return np.array([x, y, float(close_(x, y) if np.isnan(z) else z) + out])
    back = solid(back_body(), N(3, 1))
    k.put("vehicle", "paint", back, "back", share=.45)
    floor = [half_ring([(0, .333, z), (w * .55, .333, z), (w * .88, .332, z), (w, .320, z), (w * .985, .296, z), (w * .84, .268, z), (w * .5, .258, z), (0, .256, z)]) for z, w in ((.268, .130), (.262, .168), (.200, .190), (.060, .196), (-.120, .196), (-.280, .192), (-.380, .178), (-.432, .150), (-.440, .110))]
    k.put("vehicle", "plastic", solid(floor, N(2, 1)), "floor", share=.7)
    # painted skirts and the rubber mat with its ribs
    skirt = [[(x + .0025, y, z) for x, y in ((w, .320), (w * 1.012, .305), (w * .985, .288), (w * .93, .276))] for z, w in ((.235, .180), (.150, .1945), (.0, .197), (-.200, .196), (-.330, .186))]
    pads(k, "vehicle", "paint", skirt, tag="floor", share=.6)
    mat = [[(x * w, .3352, z) for x in (0, .5, .9, 1.0)] for z, w in ((.205, .160), (.190, .172), (.0, .176), (-.120, .176))]
    k.put("vehicle", "rubber", shell(mat, N(1, 0), 0 if near else .003, out=(0, 1, 0)), "floor")
    for s in (1, -1):
        side_mat = [[(s * x, .3352, z) for x in (a, .135, b)] for z, a, b in ((-.122, .092, .176), (-.250, .092, .174), (-.340, .096, .164), (-.360, .110, .150))]
        k.put("vehicle", "rubber", shell(side_mat, N(1, 0), 0 if near else .003, mirror=False, out=(0, 1, 0)), "floor")
        for j in range(N(7, 0)):
            z = -.140 - j * .030
            k.put("vehicle", "rubber", move(block((.066, .0035, .010), .0015, 1), (s * .134, .3375, z)), "floor")
    for j in range(N(9, 0)):
        k.put("vehicle", "rubber", move(block((.300, .0035, .010), .0015, 1), (0, .3375, .170 - j * .032)), "floor")
    # the rider's side of the shield: a dark panel, a box with a lid, a hook, the lock
    inner = [[(x * w, y, z - .0035) for x in (0, .5, .82, .95)] for y, z, w in ((.350, .220, .176), (.430, .2275, .194), (.530, .226, .198), (.640, .215, .189), (.760, .205, .170), (.860, .206, .154), (.930, .212, .128))]
    k.put("vehicle", "plastic", shell(inner, N(2, 0), 0 if near else .003, out=(0, 0, -1)), "shield", share=.8)
    k.put("vehicle", "grey", move(block((.200, .170, .016), .012, 3), (0, .640, .208), spin("x", 4)), "shield", share=.7)
    k.put("vehicle", "gloss", move(block((.060, .012, .010), .004, 2), (0, .700, .198)), "shield", near=False)
    k.put("vehicle", "alu", tube([(0, .815, .200), (0, .800, .176), (0, .776, .172), (0, .768, .186)], .0045, 8, .008), "shield", near=False)
    k.put("vehicle", "alu", turned([(0, .008), (.012, .008), (.0155, .005), (.0165, 0)], (-.095, .870, .2035), (0, 0, -1), 22), "shield", near=False)
    k.put("vehicle", "gloss", move(block((.003, .012, .002), .0005, 1), (-.095, .870, .1950)), "shield", near=False)
    # the dark hollow behind the front wheel
    hollow = [[(x, y, z) for x in (0, .060, .110, .135)] for y, z in ((.320, .2835), (.420, .3015), (.520, .3370), (.580, .3850), (.620, .4310), (.640, .4660))]
    k.put("vehicle", "plastic", shell(hollow, N(2, 0), 0, out=(0, -.2, 1)), "nose", share=1.2)
    # ------------------------------------------------------------ face: a dark band with three lamps, light guides under it, turn lamps at the corners
    band = [[skin(w * u, y - .030 * u * u, .0035) for u in (0, .3, .6, .85, 1.0)] for y, w in ((.822, .098), (.812, .112), (.785, .122), (.752, .122), (.730, .110), (.722, .094))]
    k.put("vehicle", "gloss", shell(band, N(2, 1), 0, out=(0, .1, 1)), "headlamp", share=.5)
    for s in (1, -1):
        q = skin(s * .062, .762, .0035)
        lens_bowl(k, "vehicle", q, (s * .10, .02, 1), .0265, .026, "lamp_low", ring="graphite", cell=.54)
        way = [skin(s * x, y, .0055) for x, y in ((.012, .708), (.045, .706), (.080, .714), (.108, .732), (.126, .760), (.133, .792))]
        k.put("vehicle", "lamp_drl", tube(way, .0036, N(8, 3), N(.008, .05)), "headlamp", share=0)
        name = "lamp_turn_l" if s > 0 else "lamp_turn_r"
        lens = [[skin(s * x, y, .0045) for x, y in row] for row in (((.096, .868), (.106, .866), (.114, .862)), ((.098, .852), (.112, .848), (.122, .842)), ((.104, .834), (.118, .830), (.128, .822)), ((.114, .820), (.124, .816), (.131, .808)))]
        rim_ = [[q_ - [0, 0, .0020] + (q_ - np.mean([a for r_ in lens for a in r_], 0)) * [.16, .16, 0] for q_ in r_] for r_ in lens]
        k.put("vehicle", "gloss", shell(rim_, N(2, 0), 0, mirror=False, out=(0, 0, 1)), "turns", near=False)
        k.put("vehicle", name, shell(lens, N(2, 0), 0, mirror=False, out=(0, 0, 1)), "turns", share=0)
    lens_bowl(k, "vehicle", skin(0, .766, .0035), (0, .02, 1), .0225, .024, "lamp_high", ring="graphite", cell=.56)
    k.node("light_low", skin(0, .766, .02))
    for j in range(N(3, 1)):
        y = .672 - j * .013
        k.put("vehicle", "gloss", ribbon([skin(x, y, .001) for x in (-.050, -.025, 0, .025, .050)], .006, .005, across=(0, 1, .2)), "nose", near=False)
    # ------------------------------------------------------------ fork, mudguard, brake
    for s in (1, -1):
        foot = HF + [s * .070, 0, 0]
        t0, t1 = foot + UP * .215, foot + UP * .400
        k.put(h, "alu", turned([(0, .222), (.0175, .222), (.0215, .216), (.0215, .020), (.0190, .004), (.0190, -.020), (.0120, -.028), (0, -.028)], foot, UP, N(22, 7)), "fork")
        k.put(h, "rubber", turned([(.0165, .012), (.0225, .008), (.0225, -.004), (.0190, -.006)], t0, UP, 20), "fork", near=False)
        k.put(h, "chrome", rod(t0, t1, .0150, N(18, 6)), "fork")
        k.put(h, "steel", turned([(0, .013), (.0085, .012), (.0110, .008), (.0110, -.012), (0, -.012)], foot, (s, 0, 0), N(12, 6)), "axles", near=False)
        side_plate(k, h, "graphite", [(HF[2] - .128, .645, .01), (HF[2] - .020, .650, .01), (HF[2] - .066, .556, .01), (HF[2] - .118, .570, .01)], s * .0740, .009, "front guard", near=False)
    k.put(h, "graphite", block((.190, .030, .060), .010, 2, HF + UP * .385 + [0, 0, -.012]), "fork")
    road_guard(k, h, "paint", HF, RF, 82, 66, .060)
    disc_holes(k, "wheel_f", HF, -.0480, .070, .110, 18)
    for j in range(N(5, 0)):
        a = 2 * np.pi * j / 5
        P = lambda r, b: HF + np.array([-.0480 + (.003 if r < .05 else 0), np.cos(a + b) * r, np.sin(a + b) * r])
        k.put("wheel_f", "graphite", ribbon([P(.036, 0), P(.056, .16), P(.078, .42)], .012, .004, across=np.cross([1, 0, 0], P(.078, .42) - P(.036, 0)), step=.012), "disc")
    c, m = HF + spin("x", -62) @ np.array([-.0490, .096, 0]), spin("x", -62)
    k.put(h, "gloss", move(block((.044, .040, .074), .009, 3), c, m), "caliper", colour=(.20, .15, .06))
    for z in (.020, -.020):
        k.put(h, "steel", move(turned([(0, .004), (.0075, .004), (.0090, .001), (.0090, -.004)], (-.022, .002, z), (-1, 0, 0), 14), c, m), "caliper", near=False)
    k.put(h, "rubber", tube([c + [-.006, .030, -.020], c + [-.010, .130, -.090], (-.060, .600, .470), (-.050, .690, .440)], .0036, 7, .02), "hoses", near=False)
    # ------------------------------------------------------------ bars, their cover, gauge
    cover = [half_ring([(0, a, z), (w * .55, a - .001, z), (w * .90, a - (a - b) * .20, z), (w, (a + b) / 2, z), (w * .90, b + (a - b) * .16, z), (w * .5, b, z), (0, b, z)]) for z, w, a, b in ((.356, .024, 1.046, 1.024), (.350, .056, 1.062, 1.010), (.322, .094, 1.080, .996), (.280, .116, 1.088, .990), (.236, .116, 1.084, .996), (.212, .096, 1.074, 1.006), (.206, .050, 1.060, 1.020))]
    k.put(h, "paint", solid(cover, N(3, 1)), "bar cover", share=.5)
    k.put(h, "lamp_drl", tube([(-.040, 1.046, .3530), (-.020, 1.049, .3575), (.020, 1.049, .3575), (.040, 1.046, .3530)], .0030, N(8, 3), .02), "headlamp", share=0)
    k.put(h, "plastic", turned([(.036, .115), (.040, .085), (.048, .030), (.054, 0)], ax(.940), UP, N(26, 8)), "bar cover")
    console(k, h, (0, 1.090, .252), (0, .80, -.60), .104, .050)
    clamp, bend = (0, 1.040, .262), [(.060, 1.040, .262), (.115, 1.047, .246), (.165, 1.057, .220)]
    for s in (1, -1):
        a, b, root = controls(k, h, clamp, bend, GRIP.copy(), s, reservoir=True)
        k.node("grip_l" if s > 0 else "grip_r", GRIP * [s, 1, 1], h)
        mirror(k, h, root + [-.030, .010, .006], s, rise=.150, reach=.085, half=(.058, .042), tone="chrome")
    # ------------------------------------------------------------ seat, handle, tail
    seat = []
    for z, w, y, d in ((-.140, .036, .772, .030), (-.147, .064, .781, .044), (-.200, .090, .778, .052), (-.290, .120, .768, .054), (-.380, .137, .768, .052), (-.450, .138, .779, .050), (-.505, .131, .803, .054), (-.580, .124, .819, .054), (-.700, .110, .830, .048), (-.790, .092, .834, .042), (-.812, .068, .832, .034), (-.818, .030, .827, .024)):
        seat.append(half_ring([(0, y, z), (w * .50, y - .001, z), (w * .84, y - .007, z), (w, y - .022, z), (w * .98, y - d + .006, z), (w * .80, y - d, z), (0, y - d, z)]))
    k.put("vehicle", "leather", solid(seat, N(3, 1)), "seat", share=.5)
    for s in (1, -1):  # a cord along the seat's edge
        k.put("vehicle", "leather", tube([(s * (w + .0005), y - .023, z) for z, w, y in ((-.165, .078, .780), (-.290, .120, .768), (-.380, .137, .768), (-.450, .138, .779), (-.505, .131, .803), (-.580, .124, .819), (-.700, .110, .830), (-.780, .094, .834))], .0026, 6, .02), "seat", near=False, colour=(2.2, 2.2, 2.2))
    rail = [(.098, .786, -.640), (.126, .806, -.700), (.128, .842, -.820), (.100, .860, -.915), (.045, .866, -.950), (0, .867, -.955)]
    k.put("vehicle", "alu", tube(rail + [(-x, y, z) for x, y, z in rail[-2::-1]], .0100, N(14, 5), N(.012, .09)), "handles")
    k.put("vehicle", "graphite", block((.150, .008, .100), .003, 2, (0, .852, -.880)), "handles")
    tail_lamp(k, "vehicle", (0, .770, -.9460), (0, .08, -1), .150, .038)
    for s in (1, -1):
        indicator(k, "vehicle", (.070, .728, -.900), s, False)
    # ------------------------------------------------------------ engine and gear case, all on the swinging arm
    case = [(-.175, .300, .03), (-.180, .372, .04), (-.260, .412, .05), (-.420, .404, .05), (-.600, .392, .06), (-.715, .372, .06), (-.742, .300, .05), (-.700, .242, .04), (-.560, .244, .04), (-.330, .218, .05), (-.215, .228, .05)]
    side_plate(k, "vehicle", "engine", case, .128, .070, "engine", r=.007, share=.6)
    grow = lambda q, s_: [(-.455 + (z + .455) * s_, .315 + (y - .315) * (s_ - .05), r) for z, y, r in q]
    side_plate(k, "vehicle", "plastic", grow(case, .93), .143, .016, "engine", r=.006, share=.6)
    for z, r in ((-.275, .070), (-.640, .062)):  # the two wheels of the belt show through the cover
        k.put("vehicle", "graphite", turned([(0, .004), (r * .30, .004), (r * .34, .001), (r * .86, .001), (r * .92, .0045), (r, .0045), (r * 1.04, 0)], (.143, .312, z), (1, 0, 0), N(36, 9)), "engine", share=.6)
    for j in range(N(6, 0)):
        k.put("vehicle", "plastic", move(block((.006, .006, .150), .002, 1), (.1445, .280 + j * .013, -.455)), "engine")
    for z, y in ((-.190, .330), (-.285, .392), (-.470, .386), (-.620, .376), (-.715, .330), (-.660, .258), (-.480, .250), (-.300, .234)):
        k.put("vehicle", "steel", turned([(0, .005), (.0060, .005), (.0072, .002), (.0072, -.004)], (.143, y, z), (1, 0, 0), 10), "bolts", near=False)
    k.put("vehicle", "engine", block((.150, .170, .200), .022, N(3, 1), (-.012, .330, -.290)), "engine")
    k.put("vehicle", "engine", block((.120, .110, .090), .012, 2, (0, .345, -.160)), "engine", near=False)
    for j in range(N(7, 0)):
        k.put("vehicle", "engine", block((.140, .128, .0035), .001, 0, (0, .345, -.125 - j * .011)), "engine")
    k.put("vehicle", "plastic", turned([(0, .012), (.030, .012), (.034, .006), (.070, .006), (.082, 0), (.086, -.030), (.080, -.045)], (-.098, .335, -.290), (-1, 0, 0), N(34, 9)), "engine", share=.7)
    for j in range(N(12, 0)):
        a = 2 * np.pi * j / 12
        k.put("vehicle", "graphite", ribbon([(-.1045, .335 + np.cos(a) * .038, -.290 + np.sin(a) * .038), (-.1045, .335 + np.cos(a + .35) * .064, -.290 + np.sin(a + .35) * .064)], .006, .003, across=(0, -np.sin(a), np.cos(a))), "engine")
    side_plate(k, "vehicle", "black", [(-.360, .372, .02), (-.560, .352, .02), (-.680, .345, .03), (-.700, .300, .03), (-.655, .272, .02), (-.540, .292, .02), (-.360, .270, .02)], -.110, .022, "swing arm")
    k.put("vehicle", "steel", rod((-.128, HR[1], HR[2]), (.150, HR[1], HR[2]), .0095, N(12, 5)), "axles")
    k.put("vehicle", "steel", turned([(0, .012), (.012, .012), (.0155, .008), (.0155, -.004)], (-.112, HR[1], HR[2]), (-1, 0, 0), 6), "axles", near=False)
    # shocks
    for s in (1, -1):
        a, b = np.array([s * .132, .660, -.640]), np.array([s * (.136 if s > 0 else .124), .392 if s > 0 else .345, -.690])
        d = unit(a - b)
        k.put("vehicle", "graphite", turned([(0, .135), (.0150, .135), (.0165, .128), (.0165, .010), (.0100, -.004), (.0100, -.016), (0, -.016)], b, d, N(16, 6)), "shocks")
        k.put("vehicle", "chrome", rod(b + d * .12, a, .0062, N(12, 5)), "shocks")
        if near:
            k.put("vehicle", "red", tube([b + d * .06, a - d * .03], .024, 6, .4), "springs", colour=(.030, .030, .032))
        else:
            k.put("vehicle", "graphite", spring(b + d * .050, a - d * .028, .0225, .0040, 8.5, 6, 12), "springs")
        k.put("vehicle", "graphite", turned([(0, .030), (.0255, .030), (.0265, .026), (.0265, .020), (.0120, .012), (.0120, -.012), (0, -.012)], a, -d, N(20, 7)), "shocks")
    # exhaust on the right
    way = [(-.045, .262, -.215), (-.070, .238, -.280), (-.120, .246, -.350), (-.148, .280, -.405)]
    k.put("vehicle", "header", tube(way, .0170, N(16, 6), N(.012, .08), .0210), "exhaust")
    c0, c1 = np.array([-.158, .300, -.415]), np.array([-.172, .392, -.800])
    d = unit(c1 - c0)
    m, L = aim(d, (0, 1, 0)), np.linalg.norm(c1 - c0)
    def ring_(q, a_, b_, skew=.0):
        g = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        u, v = np.cos(g), np.sin(g)
        sq = (np.abs(u) ** 4 + np.abs(v) ** 4) ** -.25
        return [c0 + d * (q - skew * y * b_) + m @ np.array([x_ * a_, y * b_, 0]) for x_, y in zip(u * sq, v * sq)]
    k.put("vehicle", "graphite", solid([ring_(-.012, .018, .020), ring_(.004, .028, .034), ring_(.060, .040, .055), ring_(.100, .042, .060), ring_(L - .050, .042, .060, .2), ring_(L - .020, .040, .056, .2), ring_(L, .028, .040, .2), ring_(L + .002, .016, .024, .2)], N(2, 0)), "exhaust", share=.6)
    end = c0 + d * L + m @ np.array([0, -.012, 0])
    k.put("vehicle", "dark", turned([(.0110, .030), (.0135, .030), (.0135, -.006), (0, -.006)], end, d, N(18, 6)), "exhaust")
    outward = -1.0 if m[0, 0] > 0 else 1.0
    shield = [[c0 + d * z + m @ np.array([outward * x, y, 0]) for x, y in ((.038, .046), (.0475, .026), (.0490, 0), (.0475, -.026), (.040, -.044))] for z in (.105, .125, .200, .280, .320, .336)]
    k.put("vehicle", "alu", shell(shield, N(2, 0), 0 if near else .002, mirror=False, out=(-1, 0, 0)), "exhaust", share=.7)
    k.node("exhaust_1", end)
    # ------------------------------------------------------------ rear mudguard, hanger and plate
    guard(k, "vehicle", "plastic", HR, [(36, .334, .044, .010), (24, .332, .058, .020), (4, .334, .062, .028), (-18, .338, .062, .026), (-36, .344, .056, .016), (-46, .348, .040, .008)], share=1.3)
    k.put("vehicle", "plastic", ribbon([(0, .705, -.850), (0, .690, -.920), (0, .650, -.975), (0, .550, -1.012)], .110, .010, across=(1, 0, 0), step=N(.02, .1)), "plate")
    plate_set(k, "vehicle", (0, .585, -1.0228), np.array([0, .34, -1.0]))
    # side stand
    q = np.array([.150, .240, -.300])
    k.node("stand", q)
    k.put("stand", "black", tube([q, q + [.006, .000, -.055], q + [.016, .004, -.190], q + [.026, .010, -.214]], .0090, N(12, 5), .03, .0075), "stand")
    # ------------------------------------------------------------ points
    k.node("seat_driver", HIP), k.node("enter_driver", (.62, 0, -.28)), k.node("cargo", (0, .640, .160))


LOOKS = dict(
    paints=[dict(name="Sea mist", color=[.215, .335, .315], flake=.10), dict(name="Shell white", color=[.660, .640, .580], flake=.05), dict(name="Clay", color=[.300, .100, .060], flake=.10), dict(name="Ink blue", color=[.010, .035, .110], flake=.40), dict(name="Basalt", color=[.050, .054, .060], flake=.55), dict(name="Guava", color=[.480, .130, .120], flake=.10)],
    rims=[dict(name="Silver", style="five split", color=[.48, .49, .50]), dict(name="Black", style="five split", color=[.022, .022, .024])],
    interiors=[dict(name="Cocoa", leather=[.125, .052, .026], fabric=[.05, .05, .05], thread=[.40, .28, .16]), dict(name="Black", leather=[.022, .021, .021], fabric=[.05, .05, .05], thread=[.05, .05, .05])],
    liveries=[])


def fleet(f, level, k):
    m, far = level == "medium", level == "far"
    c = k.corners
    seat = (.060, .032, .020)
    if not m:
        for hub, r, w in ((HF, RF, .086), (HR, RR, .100)):
            f.lens(hub[1:], r, w, HF[2] - HR[2], 9 if far else 6, (.02, .02, .021), STEEL_)
        f.bar((0, .690, .58), (0, .390, 1.018), .056, 3, 1, squash=.4), f.bar((0, .760, -.88), (0, .515, -1.050), .055, 3, 0, BLACK_, squash=.3)
        if far:
            f.plank([(.42, .62), (.525, .76), (.36, .99), (.21, .97), (.20, .34), (-.13, .34), (-.15, .74), (-.94, .79), (-.88, .70), (-.56, .62), (-.38, .26), (.27, .26)], .150, 1)
            f.hull(c("seat"), 10, 0, seat), f.bar((-.36, 1.06, .20), (.36, 1.06, .20), .020, 3, 0, BLACK_), f.ball((0, .765, .530), (.090, .030, .014), 2), f.ball((0, .770, -.946), (.070, .020, .012), 3), f.bar((.10, .32, -.28), HR + [.10, 0, 0], .06, 3, 0, BLACK_)
        else:
            f.plank([(.50, .70), (.34, .99), (.20, .34), (-.13, .34), (-.16, .80), (-.94, .79), (-.44, .27), (.27, .26)], .145, 1), f.bar(HF, (0, 1.06, .24), .035, 3, 0, STEEL_)
        return
    for hub, r, w in ((HF, RF, .084), (HR, RR, .098)):
        f.wheel(hub[1:], r, w, .216, HF[2] - HR[2], 14, (.02, .02, .021), STEEL_, spokes=5)
    p = c("nose")
    f.hull(p[p[:, 1] > .64], 56, 1), f.hull(p[(p[:, 1] < .68) & (p[:, 2] < .33)], 30, 1), f.hull(c("floor"), 34, 0, BLACK_)
    p = c("back")
    f.hull(p[(p[:, 1] < .60)], 24, 1), f.hull(p[(p[:, 1] > .56)], 50, 1), f.hull(c("seat"), 44, 0, seat)
    f.hull(np.concatenate([c("engine"), c("swing arm")]), 40, 0, (.06, .06, .063)), f.hull(c("exhaust")[c("exhaust")[:, 2] < -.42], 24, 0, (.16, .16, .165)), f.hull(c("bar cover"), 30, 1)
    f.arc(HF, RF + .030, .059, [82, 58, 34, 10, -16, -40, -64], 1), f.bar((0, .700, -.86), (0, .600, -1.02), .055, 4, 0, BLACK_, squash=.2)
    x = np.array([[-.10, .668, -.990], [.10, .668, -.990], [.10, .504, -1.050], [-.10, .504, -1.050]])
    f.add(x, np.tile([0, .3, -.95], (4, 1)), [[0, 1, 2], [0, 2, 3]], 13)
    f.bar((-.36, 1.06, .20), (.36, 1.06, .20), .017, 4, 0, BLACK_), f.ball((0, .765, .534), (.092, .024, .014), 2), f.ball((0, .770, -.950), (.074, .018, .012), 3)
    for s in (1, -1):
        f.bar(HF + [s * .070, 0, 0], HF + UP * .38 + [s * .070, 0, 0], .021, 4, 0, STEEL_), f.bar((s * .132, .660, -.640), (s * .130, .37, -.690), .022, 4, 0, BLACK_)
        f.ball((s * .335, 1.225, .200), (.056, .040, .016), 7), f.bar((s * .20, 1.06, .22), (s * .310, 1.21, .20), .006, 3, 0, STEEL_)
        t = 8 if s > 0 else 9
        f.ball((s * .116, .842, .455), (.016, .026, .030), t, limb=4), f.ball((s * .130, .732, -.905), (.030, .012, .018), t, limb=4)
