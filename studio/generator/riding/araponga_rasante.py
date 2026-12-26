"""Araponga Rasante 700: a street motorcycle with one round lamp. Engine, frame, swing arm, fork, brakes, rims and hand controls start from a
ready-made model (LICENCES below); tank, wings, seat, tail, face, mudguards, exhaust, pegs, chain, tyres and mirrors are made here."""
import numpy as np
from forms import lathe, move, rod, spin
from moto_parts import console, disc_holes, donors, guard, indicator, lens_bowl, mirror, pads, peg, plate_set, road_guard, side_plate, tail_lamp
from riding.jandaia_lida import cog
from skin import unit
from two_wheels import BLACK_, STEEL_, aim, block, chain, half_ring, hulled, light_tyre, prism, ribbon, shell, solid, spring, tube, turned, tyre, wrap

BASE, BRAND, NAME = "moto", "Araponga", "Rasante 700"
DONOR = "0897a975845647919728095d117a6255"
LICENCES = [dict(what="araponga_rasante: engine, frame, swing arm, fork, brakes, rims and hand controls, reworked from the model 'Three Cylinder Naked Street Bike'", source="https://sketchfab.com/3d-models/0897a975845647919728095d117a6255", licence="CC-BY-4.0", holder="Jamie Hamel-Smith", changed="only the mechanical parts are kept; scaled, warped to other wheel places, thinned, given other materials; tank, wings, seat, tail, lamps, mudguards, exhaust, pegs, tyres, chain and mirrors are new")]
RF, RR = .3186, .3096
HF, HR = np.array([0, .3136, .6640]), np.array([0, .3096, -.6555])
S, LIFT = .0058, .0319
HIP = np.array([0, .858, -.286])
SHIFT_F, SHIFT_R, RISE = HF[2] - 117.2 * S, HR[2] + 117.4 * S, HF[1] - 47.7 * S - LIFT

# donor's names -> (tone, group, share)
FORK = {"fork pinch bolt": ("steel", "bits", 1), "front axle": ("steel", "axles", 1), "lower recievers": ("black", "fork", .6), "fork_tube.004": ("rubber", "fork", 1), "fork_tube.005": ("chrome", "fork", 1), "fork_tube": ("graphite", "fork", .6), "fork_tube.006": ("black", "fork", 1), "fork_tube.003": ("black", "clamps", 1), "fork_tube.002": ("black", "clamps", 1),
        "upper triple clamp bolts": ("steel", "bits", 1), "front caliper banjo bolts": ("steel", "bits", 1), "front caliper fittings": ("steel", "caliper", 1), "front caliper bolts": ("steel", "caliper", 1), "front calipers": ("caliper", "caliper", .7), "front brake pads": ("dark", "caliper", 2), "front brake line capture": ("plastic", "hoses", 2), "front brake lines": ("rubber", "hoses", 1.5),
        "lower head bearings": ("dark", "clamps", 1), "top head bearings": ("alu", "clamps", 1), "head nut": ("alu", "clamps", 1), "head stem": ("steel", "clamps", 1), "adjustment_screw": ("alu", "clamps", 1), "ignition switch": ("gloss", "clamps", 1),
        "bar clamps": ("black", "clamps", 1), "bars bolts": ("steel", "bits", 1), "handlebars": ("black", "bar", .6), "grips": ("rubber", "grips", .6), "bar ends": ("graphite", "grips", 1), "handlebar ties": ("plastic", "hoses", 2), "reach adjuster": ("alu", "bits", 1), "reach adjuster.001": ("alu", "bits", 1), "front brake lever": ("alu", "levers", .6), "clutch lever": ("alu", "levers", .6), "clutch cable adjuster": ("alu", "bits", 1),
        "clutch lever mount": ("black", "levers", 1), "front brake master cylinder": ("black", "levers", 1), "front brake master cylinder.001": ("grey", "levers", 1), "master cylinder bolts": ("steel", "bits", 1), "banjo bolt": ("steel", "bits", 1), "banjo fitting": ("steel", "bits", 1), "clutch pivot bolt": ("steel", "bits", 1), "throttle cables housing": ("plastic", "switches", 1), "throttle cables boot": ("rubber", "switches", 1),
        "right controls": ("plastic", "switches", .5), "left controls": ("plastic", "switches", .5), "starter kill switch": ("red", "switches", 1), "headlights switch": ("grey", "switches", 1), "traction control switch": ("grey", "switches", 1), "horn button": ("grey", "switches", 1), "hazard lights": ("grey", "switches", 1), "turn signal switch": ("grey", "switches", 1), "headlight flasher": ("grey", "switches", 1), "ride mode": ("grey", "switches", 1), "right side head cables": ("rubber", "hoses", 1.5)}
BODY = {"frame": ("black", "frame", .7), "crank case": ("engine", "engine", 1.12), "cylinders": ("engine", "engine", 1.12), "valve cover": ("cover", "engine", 1.12), "clutch cover": ("engine", "engine", 0.7), "stator cover": ("engine", "engine", 0.7), "water pump cover": ("cover", "engine", 0.7), "timing cover": ("bronze", "engine", 0.7), "cap": ("bronze", "engine", 1.4), "oil pan": ("engine", "engine", 1.4), "oil filter": ("gloss", "engine", 1.4), "cylinder gasket": ("steel", "engine", 2.1),
        "clutch cover bolts": ("steel", "bolts", 1), "stator cover bolts": ("steel", "bolts", 1), "water pump bolts": ("steel", "bolts", 1), "timing cover bolts": ("steel", "bolts", 1), "cylinder bolts": ("steel", "bolts", 1), "engine mounting bolt": ("steel", "bolts", 1), "oil cap": ("plastic", "bolts", 1), "oil window": ("gloss", "bolts", 1), "drain plug": ("steel", "bolts", 1),
        "sprocket cover": ("plastic", "engine", 1.12), "sprocket cover bolts": ("steel", "bolts", 1), "cam chain tensioner": ("dark", "engine", 1.4), "cct": ("dark", "engine", 1.4), "thermostat": ("plastic", "engine", 1.4), "starter motor": ("steel", "engine", 2.1), "coilpacks": ("plastic", "engine", 2.8), "clutch actuator": ("black", "engine", 1.4), "clutch spring": ("steel", "bits", 1), "clutch cable lower": ("rubber", "hoses", 1), 
        "headers and pipe": ("header", "exhaust", .5), "header nuts": ("steel", "bits", 1), "o2 sensor": ("steel", "bits", 1), "raditator": ("dark", "radiator", 1), "radiator fan": ("plastic", "radiator", 2.5), "radiator hoses": ("rubber", "hoses", .7), "radiator cap": ("black", "bits", 1), "radiator overflow": ("rubber", "hoses", 1.5), "coolant resovoir": ("white", "engine", 1.4), "coolant bottle guard": ("plastic", "engine", 1.4),
        "airbox": ("plastic", "airbox", 3), "throttle bodies": ("dark", "intake", 3), "ecu": ("plastic", "airbox", 1), "harness": ("rubber", "hoses", 3), 
        "rough_swingarn": ("black", "swing arm", .6), "swingarm pivot": ("alu", "axles", 1), "swingarm linkage": ("steel", "shock", 1), "shock linkage": ("dark", "shock", 1), "shock base": ("steel", "shock", 1), "shock tip": ("alu", "shock", 1), 
        "rear wheel adjusters": ("alu", "axles", 1), "left chain tensioner": ("alu", "axles", 1), "right chain tensioner": ("alu", "axles", 1), "rear axle assembly": ("steel", "axles", 1), "rear caliper": ("caliper", "caliper", .8), "rear caliper mount": ("steel", "caliper", 1), "rear brake lines": ("rubber", "hoses", 1.5), "rear brake line capture": ("plastic", "hoses", 2)}
# the near level has hulls of so many triangles in the place of these; 0 leaves the part out
LIGHTER = {"crank case": 70, "cylinders": 50, "valve cover": 40, "clutch cover": 40, "stator cover": 40, "water pump cover": 24, "timing cover": 20, "cap": 0, "oil pan": 30, "oil filter": 16, "cylinder gasket": 0, "sprocket cover": 24, "cam chain tensioner": 0, "cct": 0, "thermostat": 0, "starter motor": 0, "coilpacks": 0, "clutch actuator": 0, "coolant resovoir": 0, "coolant bottle guard": 20,
           "front calipers": 24, "front brake pads": 0, "front caliper bolts": 0, "front caliper fittings": 0, "rear caliper": 24, "rear caliper mount": 0, "airbox": 40, "ecu": 0, "radiator fan": 0, "raditator": 28, "fork_tube.003": 40, "fork_tube.002": 40, "lower head bearings": 0, "top head bearings": 0, "head nut": 0, "head stem": 12, "adjustment_screw": 0, "ignition switch": 0, "bar clamps": 16,
           "lower recievers": 24, "fork_tube": 20, "fork_tube.006": 0, "fork_tube.004": 0, "swingarm linkage": 0, "shock linkage": 16, "shock base": 0, "shock tip": 0, "front rim": 0, "rear wheel geometry": 0, "fromt rotor inner": 0, "clutch lever mount": 12, "front brake master cylinder": 14, "front brake master cylinder.001": 0, "kickstand spring": 0, "kickstand spring cover": 0}
SMALL = ("bits", "bolts", "hoses", "intake", "switches", "axles")


def warp(p):
    """The donor's metres to ours: the wheels come 2 cm nearer to each other and the rear axle 1 cm lower."""
    p = p.copy()
    z = p[:, 2]
    f, r = np.clip((z + .058) / .377, 0, 1), np.clip((-.17 - z) / .43, 0, 1)
    p[:, 2] = z + f * SHIFT_F + r * SHIFT_R
    p[:, 1] -= (.0319 + 49.6 * S - HR[1]) * np.clip((-.35 - z) / .28, 0, 1)
    return p


def build(k):
    near = k.near
    N = lambda hi, lo: lo if near else hi
    _, all_ = donors(DONOR)
    lean = unit(np.array([0, 115.0, -51.0]))  # the way of the fork, from its foot up
    head = np.array([0, 140 * S + LIFT, 62 * S + SHIFT_F])
    global PARTS
    PARTS = [dict(node="handlebar", moves="steer", axis=lean, ratio=1.0), dict(node="wheel_f", moves="wheel", axis=(1, 0, 0), steers=False), dict(node="wheel_r", moves="wheel", axis=(1, 0, 0), steers=False), dict(node="stand", moves="hinge", axis=(1, 0, .2), open_deg=-78, seconds=.5)]
    h = k.node("handlebar", head)
    k.node("wheel_f", HF, h), k.node("wheel_r", HR), k.node("stand", (19 * S, 42 * S + LIFT, -19 * S))
    pipe_end = None
    for q in all_:
        name = q["path"].split("/")[-2]
        p, n = q["p"] * [-S, S, -S] + [0, LIFT, 0], q["n"] * [-1, 1, -1]
        if name in FORK:
            tone, tag, share = FORK[name]
            node, p = h, p + [0, RISE, SHIFT_F]
        elif name in BODY:
            tone, tag, share = BODY[name]
            node, p = "vehicle", warp(p)
        elif name in ("kickstand", "kickstand spring", "kickstand spring cover"):
            (tone, tag, share), node, p = ("black" if name == "kickstand" else "steel", "stand", 1), "stand", warp(p)
        elif name in ("front rim", "fromt rotor inner", "rear wheel geometry"):
            front = name[0] == "f"
            hub, g = (HF, RF / (48.2 * S)) if front else (HR, RR / (49.5 * S))
            c = np.array([0, 47.6 * S + LIFT, 117.2 * S]) if front else np.array([0, 49.6 * S + LIFT, -117.4 * S])
            g = 1.0 if "rotor" in name else g
            p = (p - c) * [1.0 if "rotor" in name else .93 if front else .84, g, g] + hub
            node, (tone, tag, share) = "wheel_f" if front else "wheel_r", ("graphite", "disc", 1.2) if "rotor" in name else ("rim", "rims", .8)
        elif name == "shock spring":
            continue
        else:
            continue
        if name == "headers and pipe":
            e = p[p[:, 2] < p[:, 2].min() + .012]
            pipe_end = (e.min(0) + e.max(0)) / 2
        if tone == "caliper":
            tone, colour = "gloss", (.30, .012, .010)
        else:
            colour = None
        size = np.ptp(p, axis=0).max()
        if near and name in LIGHTER:
            if size > .10 and tag not in SMALL and LIGHTER[name]:
                for s in (1, -1) if name in ("front calipers", "lower recievers", "fork_tube", "fork_tube.006") else (0,):
                    k.put(node, tone, hulled(p[p[:, 0] * s >= 0], LIGHTER[name]), tag, share=0, colour=colour)
            continue
        k.put(node, tone, (p, n, q["t"]), tag, share=share * (2.6 if tag in ("bits", "bolts") else 1), colour=colour, near=size > .10 and tag not in SMALL)
    # ------------------------------------------------------------ wheels
    for node, hub, r, w, seat in (("wheel_f", HF, RF, .104, .2385), ("wheel_r", HR, RR, .134, .2300)):
        q = tyre(r, w, seat, 72, .66, 8, 3) if not near else light_tyre(r, w, seat, 24)
        k.put(node, "tyre", (q[0] + hub, *q[1:]), "tyres", share=0 if near else 1)
        b = w * .36
        if near:  # the rim's bed, so that the wheel is closed
            q = lathe([(seat + .004, b), (seat - .021, b * .3), (seat - .021, -b * .3), (seat + .004, -b)], 24, 40)
            k.put(node, "rim", (q[0] + hub, *q[1:]), "rims", share=0)
            for j in range(10):
                u = 2 * np.pi * (j + .5) / 10
                k.put(node, "rim", prism(hub + [0, np.cos(u) * .04, np.sin(u) * .04], hub + [0, np.cos(u) * .212, np.sin(u) * .212], .011, 4), "rims", share=0)
            k.put(node, "rim", move(lathe([(0, .045), (.045, .040), (.045, -.040), (0, -.045)], 8, 60), hub), "rims", share=0)
    for x in (.0590, -.0590):
        disc_holes(k, "wheel_f", HF, x, .104, .148, 22)
    disc_holes(k, "wheel_r", HR, -.0610, .080, .118, 18)
    for j in range(N(5, 0)):
        a = 2 * np.pi * j / 5
        P = lambda r, b: HR + np.array([-.0600, np.cos(a + b) * r, np.sin(a + b) * r])
        k.put("wheel_r", "graphite", ribbon([P(.040, 0), P(.064, .16), P(.088, .40)], .016, .004, across=np.cross([1, 0, 0], P(.088, .40) - P(.040, 0)), step=.012), "disc")
    k.put("wheel_r", "graphite", move(lathe([(0, .108), (.020, .108), (.046, .100), (.052, .070), (.040, -.060), (.020, -.075), (0, -.075)], N(28, 8), 30), HR), "hubs")
    # ------------------------------------------------------------ chain
    x = 17.4 * S
    a = np.array([[0, 63.2 * S + LIFT, -16.6 * S]])
    a = warp(a)[0]
    for tone, part in chain(wrap(HR[1:], 19.5 * S * .98, a[1:], 7.0 * S, x, .006), .0155, .0125, .0145, near):
        k.put("vehicle", tone, part, "chain", share=0, colour=(.36, .30, .13) if tone == "steel" else None)
    cog(k, "wheel_r", HR, x, 19.5 * S * .98, 45)
    # ------------------------------------------------------------ shock spring
    top, foot = np.array([0, 97 * S + LIFT, -14 * S]), np.array([0, 80 * S + LIFT, -46 * S])
    k.put("vehicle", "red", spring(foot * .9 + top * .1, top * .92 + foot * .08, .034, .0055, 6, 7, 16) if not near else tube([foot, top], .036, 6, .4), "springs", colour=(.42, .012, .010))
    # ------------------------------------------------------------ tank and wings
    k.put("vehicle", "paint", solid([half_ring(r) for r in tank_rows()], N(3, 1)), "tank", share=.4)
    cap = np.array([0, .9845, .165])
    k.put("vehicle", "alu", turned([(0, .012), (.022, .012), (.0300, .010), (.0340, .005), (.0355, -.004), (0, -.004)], cap, (0, 1, -.03), N(36, 10)), "tank", near=False, share=.4)
    k.put("vehicle", "gloss", turned([(0, .0135), (.0150, .0132), (.0165, .0115)], cap, (0, 1, -.03), 24), "tank", near=False, share=.4)
    for j in range(N(6, 0)):
        c = cap + [np.cos(j * np.pi / 3) * .0258, .0110, np.sin(j * np.pi / 3) * .0258]
        k.put("vehicle", "steel", turned([(0, .002), (.0028, .002), (.0034, 0)], c, (0, 1, 0), 8), "tank", share=0)
    wing = [[(.104, .852, -.040), (.114, .832, -.044), (.114, .802, -.044), (.102, .780, -.040)], [(.142, .876, .070), (.166, .838, .066), (.168, .782, .062), (.146, .734, .060)], [(.154, .888, .180), (.190, .842, .182), (.198, .764, .180), (.168, .684, .172)], [(.150, .880, .285), (.198, .830, .296), (.216, .732, .302), (.188, .624, .290)], [(.142, .862, .350), (.188, .812, .372), (.216, .704, .386), (.200, .580, .372)], [(.138, .850, .364), (.180, .800, .388), (.206, .696, .402), (.194, .590, .388)]]
    pads(k, "vehicle", "paint", wing, tag="wings", share=.5, levels=3)
    inset = [[(.176, .800, .120), (.180, .778, .116), (.176, .752, .118)], [(.198, .806, .210), (.2055, .768, .206), (.199, .728, .206)], [(.2105, .790, .300), (.2215, .738, .304), (.2105, .684, .300)], [(.2080, .768, .372), (.2200, .712, .384), (.2100, .652, .378)]]
    pads(k, "vehicle", "gloss", inset, tag="wings", share=.6, thick=.004)
    low = [[(.146, .738, .060), (.150, .712, .066), (.132, .690, .080)], [(.170, .690, .172), (.170, .660, .176), (.146, .636, .186)], [(.190, .630, .290), (.188, .594, .294), (.160, .566, .300)], [(.200, .584, .370), (.196, .552, .370), (.170, .530, .362)]]
    pads(k, "vehicle", "plastic", low, tag="wings", share=.8)
    # side panels under the seat
    side = [[(.092, .772, -.060), (.104, .750, -.066), (.106, .706, -.072), (.094, .672, -.070)], [(.106, .778, -.160), (.122, .744, -.166), (.122, .682, -.164), (.106, .634, -.156)], [(.110, .784, -.280), (.126, .752, -.290), (.122, .702, -.290), (.104, .662, -.280)], [(.108, .796, -.390), (.120, .772, -.400), (.114, .740, -.402), (.098, .716, -.394)]]
    pads(k, "vehicle", "plastic", side, tag="covers", share=.7)
    # ------------------------------------------------------------ seat and tail
    seat = []
    for z, w, y, d in ((-.108, .034, .792, .036), (-.116, .062, .800, .048), (-.170, .082, .780, .058), (-.240, .104, .768, .062), (-.320, .124, .768, .060), (-.390, .128, .780, .056), (-.440, .120, .806, .058), (-.462, .110, .838, .064), (-.490, .102, .852, .062), (-.580, .092, .866, .054), (-.660, .078, .876, .044), (-.690, .058, .876, .036), (-.696, .028, .872, .028)):
        seat.append(half_ring([(0, y - .002, z), (w * .50, y, z), (w * .84, y - .008, z), (w, y - .024, z), (w * .97, y - d + .006, z), (w * .80, y - d, z), (0, y - d, z)]))
    k.put("vehicle", "leather", solid(seat, N(3, 1)), "seat", share=.5)
    tail = [[(.106, .776, -.360), (.118, .756, -.364), (.116, .728, -.366), (.100, .708, -.362)], [(.110, .800, -.450), (.128, .774, -.456), (.122, .736, -.456), (.100, .706, -.448)], [(.102, .822, -.560), (.124, .796, -.570), (.114, .756, -.570), (.090, .728, -.558)], [(.088, .842, -.670), (.106, .818, -.686), (.096, .784, -.686), (.072, .762, -.670)], [(.068, .856, -.760), (.080, .838, -.778), (.072, .812, -.776), (.052, .796, -.756)], [(.052, .858, -.785), (.060, .842, -.800), (.054, .820, -.798), (.040, .806, -.782)]]
    pads(k, "vehicle", "paint", tail, tag="tail", share=.5, levels=3)
    top = [[(x_, y - x_ * x_ * 3.0, z) for x_ in (0, .030, .054, w)] for y, z, w in ((.852, -.660, .088), (.866, -.710, .080), (.868, -.760, .068), (.862, -.795, .056))]
    k.put("vehicle", "gloss", shell(top, N(2, 0), 0 if near else .003, out=(0, 1, 0)), "tail")
    under = [[(x_, y + x_ * x_ * 1.5, z) for x_ in (0, .045, .072, w)] for y, z, w in ((.690, -.350, .098), (.706, -.450, .098), (.728, -.560, .088), (.762, -.670, .070), (.796, -.765, .050))]
    k.put("vehicle", "plastic", shell(under, N(1, 0), 0, out=(0, -1, 0)), "tail")
    for s in (1, -1):  # handles for who rides behind
        k.put("vehicle", "graphite", tube([(s * .098, .800, -.500), (s * .134, .822, -.530), (s * .134, .846, -.630), (s * .092, .850, -.690)], .0095, N(12, 5), N(.012, .06)), "handles")
    tail_lamp(k, "vehicle", (0, .832, -.800), (0, .18, -1), .096, .040)
    # hanger, plate and rear turn lamps
    k.put("vehicle", "plastic", ribbon([(0, .775, -.720), (0, .752, -.800), (0, .716, -.900), (0, .660, -.978), (0, .570, -1.018)], .056, .012, across=(1, 0, 0), step=N(.02, .1)), "plate")
    plate_set(k, "vehicle", (0, .604, -1.0228), np.array([0, .34, -1.0]))
    for s in (1, -1):
        indicator(k, "vehicle", (.022, .706, -.930), s, False)
    guard(k, "vehicle", "plastic", HR, [(34, .328, .050, .010), (22, .326, .066, .022), (0, .326, .070, .034), (-22, .328, .066, .026), (-36, .332, .052, .012)], share=1.3, tag="mudguard")
    for s in (1, -1):
        k.put("vehicle", "plastic", ribbon([HR + [s * .062, .312, .070], HR + [s * .074, .262, .120], HR + [s * .096, .150, .200]], .026, .006, across=(0, .55, 1), step=N(.02, .1)), "mudguard")
    # ------------------------------------------------------------ the front mudguard and its stays
    r = road_guard(k, h, "paint", HF, RF, 82, 62, .062)
    for s in (1, -1):
        for a in (-30, 4):
            q = np.radians(a)
            edge = HF + [s * .0605, np.cos(q) * (r(a) - .026), np.sin(q) * (r(a) - .026)]
            k.put(h, "graphite", tube([edge, edge * .5 + np.array([s * .088, .560, .545]) * .5 + [0, .004, 0], (s * .104, .545, .565)], .0050, N(9, 3), .02), "front guard", near=a > 0)
        k.put(h, "graphite", move(block((.012, .044, .030), .004, 2), (s * .1005, .545, .566), spin("x", 24)), "front guard", near=False)
    face(k, h, N)
    # ------------------------------------------------------------ mirrors, grips' points
    for s in (1, -1):
        k.node("grip_l" if s > 0 else "grip_r", (s * 49 * S, 177 * S + LIFT + RISE, 45.5 * S + SHIFT_F), h)
        mirror(k, h, (29.5 * S, 178.5 * S + LIFT + RISE, 57 * S + SHIFT_F), s, rise=.135, reach=.135, half=(.066, .038))
    # ------------------------------------------------------------ pegs and foot levers
    P = HIP + [0, -.520, .100]
    for s in (1, -1):
        side_plate(k, "vehicle", "graphite", [(-.120, .420, .010), (-.215, .425, .012), (-.330, .610, .010), (-.375, .600, .010), (-.262, .372, .014), (-.224, .318, .014), (-.160, .322, .012)], s * .138, .010, "pegs", share=.8)
        side_plate(k, "vehicle", "plastic", [(-.216, .440, .010), (-.300, .580, .010), (-.340, .575, .010), (-.262, .420, .010)], s * .1405, .005, "pegs", near=False)
        peg(k, "vehicle", (.138, P[1], P[2]), s, .092)
        peg(k, "vehicle", (.132, .592, -.352), s, .075, thick=.0095)
        for z, y in ((-.165, .400), (-.200, .345), (-.345, .590)):
            k.put("vehicle", "steel", turned([(0, .004), (.0060, .004), (.0072, .002), (.0072, 0), (0, 0)], (s * .138, y, z), (s, 0, 0), 12), "bits", near=False)
    tip = np.array([.168, P[1] + .002, P[2] + .168])
    k.put("vehicle", "alu", tube([(.146, P[1] - .004, P[2] + .012), (.150, P[1] - .002, P[2] + .080), (.152, P[1], P[2] + .160), tip], .0062, N(9, 4), .02), "pegs")
    k.put("vehicle", "rubber", turned([(0, .034), (.0095, .032), (.0105, .028), (.0105, .002), (0, 0)], tip, (1, 0, 0), N(12, 5)), "pegs")
    k.put("vehicle", "alu", tube([(.146, P[1] + .010, P[2] + .100), (.142, .395, -.090), (.135, .455, -.080)], .0045, 7, .03), "pegs", near=False)
    tip = np.array([-.166, P[1] - .016, P[2] + .165])
    k.put("vehicle", "alu", tube([(-.146, P[1] - .006, P[2] - .002), (-.150, P[1] - .020, P[2] + .070), (-.152, P[1] - .022, P[2] + .150), tip], .0070, N(9, 4), .02), "pegs")
    k.put("vehicle", "alu", block((.046, .009, .028), .003, 2, tip + [-.008, .004, 0]), "pegs")
    # ------------------------------------------------------------ exhaust: a short box on the right
    mouth, out_ = np.array([-.0717, .2570, -.2598]), np.array([-.445, .431, -.785])  # where the donor's pipe ends, and its way
    c0, c1 = np.array([-.170, .322, -.398]), np.array([-.186, .432, -.690])
    way = [mouth - out_ * .012, mouth + out_ * .020, (-.128, .302, -.336), c0 - (c1 - c0) * .06, c0 + (c1 - c0) * .02]
    k.put("vehicle", "header", tube(way, .0455, N(20, 7), N(.010, .06), .0345), "exhaust")
    k.put("vehicle", "steel", turned([(.0465, .008), (.0500, .006), (.0500, -.006), (.0465, -.008)], mouth + out_ * .006, out_, 26), "exhaust", near=False)
    d = unit(c1 - c0)
    m = aim(d, (0, 1, 0))
    def ring_(q, a_, b_, back=0.0):
        g = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        u, v = np.cos(g), np.sin(g)
        sq = (np.abs(u) ** 5 + np.abs(v) ** 5) ** -.2
        return [c0 + d * (q - back * y * b_) + m @ np.array([x_ * a_, y * b_, 0]) for x_, y in zip(u * sq, v * sq)]
    L = np.linalg.norm(c1 - c0)
    k.put("vehicle", "black", solid([ring_(-.004, .032, .032), ring_(.002, .036, .037), ring_(.045, .045, .056), ring_(.075, .046, .061), ring_(L - .050, .046, .062, .35), ring_(L - .034, .046, .062, .35)], N(2, 0)), "exhaust", share=.7)
    k.put("vehicle", "alu", solid([ring_(L - .040, .0440, .0600, .35), ring_(L - .038, .0475, .0635, .35), ring_(L - .010, .0475, .0635, .35), ring_(L - .002, .0440, .0600, .35), ring_(L - .001, .0400, .0550, .35), ring_(L - .008, .0380, .0530, .35), ring_(L - .009, .0300, .0400, .35)], N(2, 0)), "exhaust", share=.7)
    end = c0 + d * (L + .002)
    k.put("vehicle", "dark", turned([(.0225, .010), (.0245, .010), (.0245, -.004), (0, -.004)], end, d + [0, .02, 0], N(22, 7)), "exhaust")
    k.put("vehicle", "plastic", turned([(0, -.002), (.0224, -.002), (.0224, .0095)], end, d + [0, .02, 0], 22), "exhaust", near=False, colour=(.004, .004, .004))
    k.put("vehicle", "alu", move(block((.004, .070, .150), .002, 2), c0 + d * .19 + m @ np.array([-.0475 if m[0, 0] > 0 else .0475, 0, 0]), m), "exhaust", near=False)
    k.put("vehicle", "graphite", tube([c0 + d * .20 + [.030, .050, 0], (-.146, .470, -.420), (-.136, .560, -.340)], .0075, N(9, 4), .03), "exhaust", near=False)
    k.node("exhaust_1", end)
    # ------------------------------------------------------------ points
    k.node("seat_driver", HIP), k.node("enter_driver", (.62, 0, -.24)), k.node("cargo", (0, .88, -.60))


def tank_rows():
    return [[(x, y, z) for x, y in r] for z, r in (
        (.342, [(0, .884), (.022, .883), (.038, .870), (.042, .848), (.034, .826), (0, .820)]), (.334, [(0, .918), (.044, .914), (.074, .888), (.082, .846), (.066, .800), (0, .786)]), (.262, [(0, .964), (.064, .957), (.112, .914), (.130, .850), (.108, .770), (0, .745)]), (.155, [(0, .984), (.074, .976), (.134, .924), (.156, .850), (.128, .752), (0, .715)]),
        (.045, [(0, .972), (.070, .964), (.126, .912), (.144, .842), (.116, .742), (0, .705)]), (-.040, [(0, .926), (.056, .919), (.094, .874), (.106, .810), (.096, .738), (0, .705)]), (-.100, [(0, .862), (.044, .858), (.076, .826), (.088, .782), (.084, .738), (0, .715)]), (-.138, [(0, .806), (.034, .804), (.062, .788), (.076, .764), (.076, .738), (0, .724)]), (-.144, [(0, .782), (.018, .781), (.034, .774), (.042, .760), (.040, .746), (0, .740)]))]


def face(k, h, N):
    """One round lamp in a painted bowl: a projector in the middle, a bar of light across, two small high beams below it; a small screen above."""
    near = k.near
    at, way, r = np.array([0, .902, .578]), np.array([0, -.02, 1.0]), .084
    m = aim(unit(way), (0, 1, 0))
    P = lambda x, y, d: at + m @ np.array([x, y, d])
    n = N(44, 12)
    k.put(h, "paint", turned([(r * 1.045, -.012), (r * 1.050, -.018), (r * 1.040, -.045), (r * .96, -.078), (r * .74, -.108), (r * .40, -.126), (0, -.130)], at, way, n), "headlamp", share=.5)
    k.put(h, "graphite", turned([(r * .965, .004), (r * .990, .0065), (r * 1.020, .004), (r * 1.045, -.004), (r * 1.045, -.013)], at, way, n), "headlamp", share=.5)
    if near:
        k.put(h, "gloss", turned([(0, -.002), (r, .003)], at, way, n), "headlamp", share=0)
    else:
        p, q, t = turned([(r * .97, .003), (r * .93, -.020), (r * .84, -.034), (0, -.040)], at, way, n)
        k.put(h, "gloss", (p, -q, t[:, ::-1]), "headlamp", share=.5)
        for j in range(18):  # fine ribs in the bowl
            u = 2 * np.pi * j / 18
            k.put(h, "graphite", rod(P(np.cos(u) * r * .52, np.sin(u) * r * .52, -.0385), P(np.cos(u) * r * .86, np.sin(u) * r * .86, -.031), .0012, 5), "headlamp")
    lift = .006 if near else -.012
    lens_bowl(k, h, P(0, 0, lift), way, .0300, .026, "lamp_low", ring="graphite", cell=.56)
    for s in (1, -1):
        lens_bowl(k, h, P(s * .0400, -.0420, lift - .004), way, .0155, .020, "lamp_high", glass=False, ring="graphite", cell=.62)
        k.put(h, "lamp_drl", tube([P(s * .036, 0, lift - .002), P(s * .058, 0, lift - .003), P(s * .0775, 0, lift - .006)], .0036, N(8, 3), N(.008, .05)), "headlamp", share=0)
    if not near:
        k.put(h, "glass_lamp", turned([(0, .0165), (r * .35, .0150), (r * .68, .0105), (r * .90, .0055), (r * .975, .0025)], at, way, n), "headlamp", share=.5)
    screen = [[(w * u, y, z - b * w * 4) for u, b in ((0, 0), (.5, .03), (.85, .12), (1.0, .22))] for y, z, w in ((.990, .536, .060), (1.022, .520, .070), (1.060, .494, .070), (1.086, .472, .058), (1.094, .462, .042))]
    k.put(h, "gloss", shell(screen, N(2, 0), 0 if near else .003, out=(0, .3, 1)), "headlamp", share=.8)
    if near:
        p, n_, t = shell(screen, 0, 0, out=(0, .3, 1))
        k.put(h, "gloss", (p - n_ * .005, -n_, t[:, ::-1]), "headlamp")
    k.node("light_low", P(0, 0, .02), h)
    for s in (1, -1):
        k.put(h, "black", tube([(s * .083, .902, .530), (s * .098, .898, .490), (s * .108, .880, .440)], .0085, N(12, 4), .015), "headlamp")
        k.put(h, "steel", turned([(0, .005), (.0065, .004), (.0080, 0), (.0080, -.004)], (s * .0885, .902, .530), (s, 0, 0), 14), "headlamp", near=False)
        indicator(k, h, (.100, .850, .440), s, True)
    console(k, h, (0, 1.040, .418), (0, .84, -.62), .118, .062)
    k.put(h, "black", tube([(0, 1.026, .424), (0, .990, .412), (0, .965, .385)], .016, N(12, 5), .02), "gauge", near=False)


PARTS = []
LOOKS = dict(
    paints=[dict(name="Mata green", color=[.008, .078, .066], flake=.45), dict(name="Deep lagoon", color=[.006, .060, .150], flake=.55), dict(name="Chalk", color=[.560, .565, .550], flake=.05), dict(name="Basalt", color=[.050, .054, .060], flake=.60), dict(name="Wet sand", color=[.330, .245, .150], flake=.30), dict(name="Ember red", color=[.260, .008, .012], flake=.45)],
    rims=[dict(name="Black", style="ten", color=[.020, .020, .022]), dict(name="Bronze", style="ten", color=[.260, .150, .060]), dict(name="Graphite", style="ten", color=[.10, .10, .11])],
    interiors=[dict(name="Black", leather=[.022, .021, .021], fabric=[.05, .05, .05], thread=[.05, .05, .05]), dict(name="Tobacco", leather=[.120, .050, .022], fabric=[.05, .05, .05], thread=[.40, .30, .18])],
    liveries=[])


def fleet(f, level, k):
    m, far = level == "medium", level == "far"
    c = k.corners
    if not m:
        for hub, r, w in ((HF, RF, .092), (HR, RR, .124)):
            f.lens(hub[1:], r, w, HF[2] - HR[2], 9 if far else 6, (.02, .02, .021), STEEL_)
        dark = (.050, .050, .053)
        if far:
            f.plank([(.37, .80), (.33, .93), (.15, .985), (-.10, .84), (-.30, .77), (-.50, .85), (-.80, .86), (-.78, .80), (-.36, .70), (.10, .70)], .125, 1)
            f.plank([(.36, .70), (.10, .72), (-.36, .72), (-.66, .34), (-.62, .27), (-.15, .22), (.18, .20), (.32, .42)], .120, 0, dark)
            f.hull(c("headlamp"), 8, 2), f.ball((0, .832, -.806), (.048, .020, .012), 3), f.bar((-.33, 1.06, .245), (.33, 1.06, .245), .020, 3, 0, BLACK_), f.bar(HF, (0, 1.05, .30), .055, 3, 0, STEEL_)
        else:
            f.plank([(.36, .80), (.30, .95), (.02, .93), (-.30, .78), (-.80, .86), (-.36, .70)], .130, 1), f.plank([(.36, .84), (.66, .31), (.05, .20), (-.64, .30), (-.36, .72)], .110, 0, dark)
        f.bar((0, .690, .58), (0, .390, 1.018), .058, 3, 1, squash=.4), f.bar((0, .800, -.70), (0, .54, -1.052), .05, 3, 0, BLACK_, squash=.3)
        return
    for hub, r, w in ((HF, RF, .092), (HR, RR, .124)):
        f.wheel(hub[1:], r, w, .225, HF[2] - HR[2], 14, (.02, .02, .021), STEEL_, spokes=5)
    f.hull(c("tank"), 60, 1), f.hull(c("seat"), 44, 0, BLACK_), f.hull(c("engine"), 60, 0, (.09, .09, .095)), f.hull(c("tail"), 36, 1), f.arc(HF, RF + .030, .061, [80, 58, 34, 10, -16, -40, -60], 1)
    for s in (1, -1):
        q = lambda t: c(t)[c(t)[:, 0] * s > 0]
        f.hull(q("wings"), 30, 1), f.hull(q("covers"), 16, 0, BLACK_)
        f.bar(HF + [s * .10, 0, 0], (s * .10, .96, .385), .023, 4, 0, STEEL_)
        f.bar((s * .11, .40, -.17), HR + [s * .11, 0, 0], .030, 4, 0, BLACK_)
        f.ball((s * .300, 1.215, .305), (.060, .036, .016), 7), f.bar((s * .19, 1.07, .30), (s * .290, 1.20, .305), .006, 3, 0, BLACK_)
        t = 8 if s > 0 else 9
        f.ball((s * .160, .853, .440), (.030, .012, .018), t, limb=4), f.ball((s * .080, .709, -.935), (.030, .012, .018), t, limb=4)
    e = c("exhaust")
    f.hull(e[e[:, 2] < -.38], 28, 0, (.06, .06, .062)), f.bar((-.10, .24, -.30), (-.02, .19, .20), .040, 4, 0, STEEL_), f.bar((-.02, .19, .20), (0, .46, .24), .060, 4, 0, STEEL_)
    f.hull(c("radiator"), 12, 0, BLACK_), f.bar((0, .775, -.76), (0, .60, -1.02), .035, 4, 0, BLACK_, squash=.3)
    x = np.array([[-.10, .690, -1.0], [.10, .690, -1.0], [.10, .520, -1.055], [-.10, .520, -1.055]])
    f.add(x, np.tile([0, .3, -.95], (4, 1)), [[0, 1, 2], [0, 2, 3]], 13)
    f.hull(c("headlamp"), 40, 1), f.ball((0, .902, .580), (.060, .060, .020), 2), f.ball((0, .832, -.806), (.048, .020, .012), 3)
    f.bar((-.33, 1.06, .245), (.33, 1.06, .245), .017, 4, 0, BLACK_), f.hull(c("gauge"), 12, 0, BLACK_)


OVER = (0, 1.06, -.60)  # where the right foot passes when the rider gets on
