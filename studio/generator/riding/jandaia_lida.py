"""Jandaia Lida 160: the working motorcycle of the city, with a delivery box. Engine, frame, fork, exhaust and wheels start from a ready-made
model (LICENCES below); tank, covers, seat, tail, mudguards, lamps, controls, box and everything that gives it a face are made here."""
import numpy as np
from forms import curve, lathe, move, rod, spin
from moto_parts import console, controls, disc_holes, donors, guard, indicator, lens_bowl, mirror, pads, peg, plate_set, road_guard, side_plate, tail_lamp
from skin import unit
from two_wheels import BLACK_, STEEL_, aim, block, chain, half_ring, light_tyre, picture, ribbon, shell, solid, spring, tube, turned, tyre, wrap

BASE, BRAND, NAME = "moto", "Jandaia", "Lida 160"
DONOR = "c8c2a4c00c464c99969b1fc7503b14d2"
LICENCES = [dict(what="jandaia_lida: engine, frame, fork legs, swing arm, exhaust and wheel spokes, reworked from the model '125cc Naked Motorcycle'", source="https://sketchfab.com/3d-models/c8c2a4c00c464c99969b1fc7503b14d2", licence="CC-BY-4.0", holder="drydoctoregg", changed="only the mechanical parts are kept; scaled, straightened, thinned, given other materials; tank, covers, seat, tail, lamps, mudguards, controls, tyres, chain and box are new")]
HF, HR = np.array([0, .3136, .6640]), np.array([0, .3096, -.6600])
RF, RR = .3186, .3096
HIP = np.array([0, .862, -.355])
GRIP = HIP + [.300, .200, .530]
# what is taken from the donor: number of the piece -> (tone, group, share)
TAKE = {8: ("rim", "rims", 1), 9: ("graphite", "hubs", 1), 11: ("rim", "rims", 1), 13: ("graphite", "hubs", 1), 16: ("graphite", "caliper", 1), 17: ("steel", "caliper", 1), 18: ("graphite", "caliper", 1), 19: ("steel", "caliper", 1), 20: ("steel", "caliper", 1),
        25: ("steel", "bits", 1), 26: ("steel", "bits", 1), 27: ("steel", "bits", 1), 28: ("steel", "bits", 1), 34: ("steel", "bits", 1), 41: ("rubber", "hoses", 2), 44: ("dark", "intake", 1), 45: ("dark", "intake", 1), 46: ("rubber", "intake", 1), 47: ("dark", "intake", 1), 48: ("cover", "intake", 1), 49: ("plastic", "battery", 1),
        50: ("steel", "bits", 1), 51: ("steel", "bits", 1), 52: ("cover", "engine", 1), 53: ("steel", "bits", 1), 54: ("steel", "bits", 1), 55: ("cover", "engine", 1), 56: ("cover", "engine", 1), 57: ("steel", "bits", 1), 58: ("steel", "bits", 1), 59: ("cover", "engine", 1), 65: ("steel", "bits", 1), 66: ("steel", "bits", 1), 67: ("graphite", "caliper", 1),
        74: ("steel", "bits", 1), 75: ("steel", "bits", 1), 76: ("steel", "bits", 1), 78: ("steel", "bits", 1), 79: ("steel", "bits", 1), 80: ("steel", "bits", 1), 81: ("steel", "bits", 1), 82: ("steel", "bits", 1), 89: ("steel", "bits", 1), 90: ("steel", "bits", 1), 91: ("steel", "bits", 1), 92: ("steel", "bits", 1), 93: ("steel", "bits", 1),
        94: ("steel", "axles", 1), 103: ("graphite", "exhaust", 1), 104: ("dark", "exhaust", .6), 107: ("black", "swing arm", 1), 108: ("dark", "engine", 2), 109: ("black", "frame", 1), 110: ("steel", "axles", 1), 111: ("steel", "axles", 1), 112: ("rubber", "hoses", 2), 116: ("steel", "axles", 1), 118: ("plastic", "tail frame", 2), 123: ("graphite", "shocks", 1), 125: ("black", "frame", 1),
        126: ("cover", "engine", 1), 127: ("steel", "axles", 1), 128: ("steel", "axles", 1), 129: ("steel", "axles", 1), 130: ("steel", "axles", 1), 131: ("steel", "axles", 1), 132: ("engine", "engine", .6), 133: ("rubber", "intake", 1), 134: ("engine", "cylinder", .5), 135: ("black", "frame", 1), 136: ("black", "frame", 1), 137: ("black", "frame", 1),
        139: ("plastic", "airbox", 2), 140: ("plastic", "airbox", 1.5), 146: ("graphite", "clamps", 1), 148: ("graphite", "fork", .5)}
STEERED = {16, 17, 18, 19, 20, 65, 66, 67, 94, 146, 148}


def pieces():
    S = 1.311 / np.hypot(10017.3, 714)
    R = spin("x", np.degrees(np.arctan2(714, 10017.3)))
    _, all_ = donors(DONOR)
    q = [p for p in all_ if p["material"]["name"] != "ground" and "Sphere" not in p["path"]]
    for p in q:
        p["p"], p["n"] = p["p"] * S @ R.T, unit(p["n"] @ R.T)
    c = np.mean([(p["p"].min(0) + p["p"].max(0)) / 2 for p in q if len(p["t"]) == 1664], 0)
    for p in q:
        p["p"] = p["p"] - c + [0, .310, 0]
    return q


def build(k):
    near = k.near
    N = lambda hi, lo: lo if near else hi
    Q = pieces()
    legs = Q[148]["p"]
    legs = legs[(legs[:, 0] > 0) & (legs[:, 1] > .36)]
    m = legs.mean(0)
    axis = np.linalg.svd(legs - m)[2][0]
    axis = axis * np.sign(axis[1])
    axis = unit(axis * [0, 1, 1])
    head = Q[135]["p"]
    head = (head.min(0) + head.max(0)) / 2 * [0, 1, 1]
    global PARTS
    PARTS = [dict(node="handlebar", moves="steer", axis=axis, ratio=1.0), dict(node="wheel_f", moves="wheel", axis=(1, 0, 0), steers=False), dict(node="wheel_r", moves="wheel", axis=(1, 0, 0), steers=False),
             dict(node="stand", moves="hinge", axis=(1, 0, .15), open_deg=-86, seconds=.5), dict(node="box_lid", moves="hinge", axis=(1, 0, 0), open_deg=100, seconds=.8)]
    h = k.node("handlebar", head)
    k.node("wheel_f", HF, h), k.node("wheel_r", HR)
    for i, (tone, tag, share) in TAKE.items():
        q = Q[i]
        node = "wheel_f" if i in (11, 13) else "wheel_r" if i in (8, 9) else h if i in STEERED else "vehicle"
        p = q["p"].copy()
        if i in (11, 13) or i in (8, 9):
            c = (p.min(0) + p.max(0)) / 2
            p = p - [c[0], .310, .6555 * (1 if i in (11, 13) else -1)] + (HF if i in (11, 13) else HR)
        elif i in STEERED:
            p = p + [0, HF[1] - .310, HF[2] - .6555]
        size = np.ptp(p, axis=0).max()
        k.put(node, tone, (p, q["n"], q["t"]), tag, share=share, near=size > .10 and tag not in ("bits", "hoses", "axles"))
    # ------------------------------------------------------------ wheels
    for node, hub, r, w in (("wheel_f", HF, RF, .084), ("wheel_r", HR, RR, .096)):
        seat = .2360
        q = tyre(r, w, seat, 72, .62, 7, 3) if not near else light_tyre(r, w, seat, 24)
        k.put(node, "tyre", (q[0] + hub, *q[1:]), "tyres", share=0 if near else 1)
        b = w * .37
        rim = [(seat + .004, b), (seat + .006, b - .002), (seat - .004, b - .006), (seat - .012, b * .55), (seat - .020, b * .40), (seat - .022, 0), (seat - .020, -b * .40), (seat - .012, -b * .55), (seat - .004, -b + .006), (seat + .006, -b + .002), (seat + .004, -b)] if not near else [(seat + .004, b), (seat - .021, b * .3), (seat - .021, -b * .3), (seat + .004, -b)]
        q = lathe(rim, N(72, 24), 40)
        k.put(node, "rim", (q[0] + hub, *q[1:]), "rims", share=0 if near else 1)
        q = lathe([(seat - .030, .0135), (seat - .020, .0135), (seat - .020, -.0135), (seat - .030, -.0135), (seat - .034, 0), (seat - .030, .0135)], 60, 40)
        k.put(node, "rim", (q[0] + hub, *q[1:]), "rims", near=False)
    disc_holes(k, "wheel_f", HF, -.0475, .078, .120, 20)
    for j in range(N(5, 0)):
        a = 2 * np.pi * j / 5
        P = lambda r, b: HF + np.array([-.0475 + (.003 if r < .06 else 0), np.cos(a + b) * r, np.sin(a + b) * r])
        k.put("wheel_f", "graphite", ribbon([P(.045, 0), P(.066, .16), P(.086, .42)], .014, .004, across=np.cross([1, 0, 0], P(.086, .42) - P(.045, 0)), step=.012), "disc")
    # ------------------------------------------------------------ chain, cogs, guard
    x = .058
    for tone, part in chain(wrap(HR[1:], .0905, (.353, -.105), .0330, x, .006), .0127, .0105, .0115, near):
        k.put("vehicle", tone, part, "chain", share=0)
    cog(k, "wheel_r", HR, x, .0905, 44)
    pads_guard(k, x)
    # ------------------------------------------------------------ shocks
    for s in (1, -1):
        a, b = np.array([s * .110, .632, -.505]), np.array([s * .113, .452, -.584])
        if not near:
            k.put("vehicle", "red", spring(a, b, .0215, .0042, 9.5, 6, 12), "springs", colour=(.40, .012, .010))
        else:
            k.put("vehicle", "red", tube([a, b], .024, 6, .3), "springs", colour=(.22, .008, .007))
    # ------------------------------------------------------------ the tank
    rows = [half_ring(r) for r in tank_rows()]
    k.put("vehicle", "paint", solid(rows, N(3, 1)), "tank", share=.45)
    cap = np.array([0, .9385, .130])
    k.put("vehicle", "alu", turned([(0, .011), (.020, .011), (.0300, .009), (.0330, .005), (.0345, -.002), (0, -.002)], cap - [0, .004, 0], (0, 1, .02), N(36, 10)), "tank", near=False)
    k.put("vehicle", "gloss", move(block((.012, .003, .030), .001, 1), cap + [0, .0075, 0]), "tank", near=False)
    # wings beside the tank
    wing = [[(.118, .812, -.085), (.126, .797, -.090), (.126, .775, -.092), (.114, .760, -.090)], [(.136, .845, .010), (.150, .818, .004), (.152, .775, .000), (.134, .738, .004)], [(.146, .856, .110), (.166, .818, .108), (.170, .758, .104), (.146, .700, .104)], [(.140, .850, .210), (.166, .808, .214), (.172, .735, .214), (.146, .664, .206)], [(.126, .832, .282), (.152, .790, .296), (.160, .715, .300), (.138, .640, .286)], [(.114, .812, .312), (.134, .772, .334), (.143, .705, .336), (.128, .640, .312)]]
    pads(k, "vehicle", "gloss", wing, tag="wings", share=.8)
    # a painted blade on each wing
    blade = [[(.1405 + d, .820 - e, .000) for d, e in ((0, 0), (.0040, .010), (.0030, .022))], [(.158 + d, .836 - e, .110) for d, e in ((0, 0), (.0085, .016), (.0110, .036))], [(.158 + d, .826 - e, .212) for d, e in ((0, 0), (.0105, .020), (.0150, .046))], [(.146 + d, .800 - e, .302) for d, e in ((0, 0), (.0090, .024), (.0135, .054))], [(.139 + d, .776 - e, .330) for d, e in ((0, 0), (.0060, .022), (.0080, .050))]]
    pads(k, "vehicle", "paint", blade, tag="wings", share=.6, thick=.004)
    # side covers
    cover = [[(.096, .748, -.045), (.108, .720, -.048), (.106, .680, -.052), (.094, .650, -.052)], [(.106, .756, -.140), (.124, .716, -.142), (.122, .640, -.140), (.102, .580, -.134)], [(.108, .750, -.270), (.130, .708, -.272), (.128, .612, -.262), (.104, .540, -.250)], [(.108, .748, -.395), (.128, .712, -.398), (.124, .640, -.388), (.104, .585, -.372)], [(.106, .756, -.500), (.118, .732, -.505), (.114, .694, -.500), (.102, .664, -.488)]]
    pads(k, "vehicle", "paint", cover, tag="covers", share=.6)
    pads(k, "vehicle", "gloss", [[(.1255 + a, .690, z), (.1295 + a, .672, z), (.1270 + a, .652, z)] for a, z in ((-.004, -.165), (.0015, -.230), (.0025, -.300), (.000, -.370))], tag="covers", thick=.003, levels=1, near=False)
    # ------------------------------------------------------------ seat and tail
    seat = []
    for z, w, y, d in ((-.150, .040, .786, .040), (-.158, .072, .792, .052), (-.215, .090, .778, .060), (-.300, .112, .766, .062), (-.385, .126, .768, .060), (-.455, .128, .782, .058), (-.505, .122, .806, .062), (-.560, .116, .822, .062), (-.680, .108, .832, .056), (-.790, .098, .840, .050), (-.812, .080, .838, .044), (-.816, .040, .834, .036)):
        seat.append(half_ring([(0, y, z), (w * .50, y - .001, z), (w * .84, y - .008, z), (w, y - .026, z), (w * .98, y - d + .006, z), (w * .80, y - d, z), (0, y - d, z)]))
    k.put("vehicle", "leather", solid(seat, N(3, 1)), "seat", share=.6)
    tail = [[(.100, .770, -.480), (.112, .752, -.478), (.110, .728, -.476), (.096, .708, -.470)], [(.108, .784, -.580), (.122, .758, -.578), (.118, .716, -.572), (.100, .686, -.560)], [(.104, .794, -.700), (.120, .766, -.704), (.114, .722, -.698), (.094, .694, -.684)], [(.094, .802, -.820), (.106, .778, -.826), (.100, .742, -.818), (.080, .718, -.802)], [(.078, .806, -.905), (.084, .788, -.915), (.078, .760, -.908), (.060, .742, -.892)]]
    pads(k, "vehicle", "paint", tail, tag="tail", share=.6)
    top = [[(x, y - x * x * 2.5, z) for x in (0, .05, .085, .102)] for y, z in ((.800, -.780), (.812, -.840), (.814, -.900), (.804, -.925))]
    k.put("vehicle", "gloss", shell(top, N(2, 0), 0 if near else .003, out=(0, 1, 0)), "tail")
    under = [[(x, y, z) for x in (0, .05, .080, .094)] for y, z in ((.690, -.560), (.700, -.700), (.728, -.820), (.760, -.905))]
    k.put("vehicle", "plastic", shell(under, N(1, 0), 0, out=(0, -1, 0)), "tail")
    tail_lamp(k, "vehicle", (0, .782, -.922), (0, .10, -1), .130, .040)
    # rear mudguard and plate
    guard(k, "vehicle", "plastic", HR, [(-8, .372, .052, .012), (-30, .374, .058, .016), (-52, .385, .060, .018), (-66, .397, .058, .016), (-76, .398, .050, .012)], share=1.5)
    way = np.array([0, .36, -1.0])
    plate_set(k, "vehicle", (0, .610, -1.020), way)
    k.put("vehicle", "plastic", ribbon([(0, .735, -.885), (0, .700, -.955), (0, .640, -.998), (0, .560, -1.024)], .070, .008, across=(1, 0, 0), step=N(.02, .1)), "plate")
    for s in (1, -1):
        indicator(k, "vehicle", (s * .088, .752, -.880) if s > 0 else (.088, .752, -.880), s, False)
    # ------------------------------------------------------------ front: mudguard, lamp, gauge
    road_guard(k, h, "paint", HF, RF, 82, 70, .058)
    for s in (1, -1):
        side_plate(k, h, "graphite", [(HF[2] - .118, .655, .01), (HF[2] - .020, .650, .01), (HF[2] - .062, .565, .01), (HF[2] - .112, .580, .01)], s * .0730, .010, "front guard", near=False)
    face(k, h, N)
    # ------------------------------------------------------------ bar
    clamp = np.array([0, .985, .268])
    k.put(h, "black", block((.150, .022, .070), .008, 3, (0, .956, .300)), "clamps")
    for s in (1, -1):
        k.put(h, "black", tube([(s * .035, .955, .288), (s * .035, .985, .268)], .013, N(14, 6), .03), "clamps")
    bend = [(.055, .985, .268), (.105, 1.012, .262), (.165, 1.056, .228)]
    along = unit(np.array([1.0, -.05, -.20]))
    hand = GRIP.copy()
    for s in (1, -1):
        a, b, root = controls(k, h, clamp, bend, hand, s, reservoir=s < 0)
        k.node("grip_l" if s > 0 else "grip_r", GRIP * [s, 1, 1], h)
        mirror(k, h, root + [-.004, .018, .004], s, rise=.150, reach=.062)
        k.put(h, "rubber", tube([(root + [-.005, -.012, .030]) * [s, 1, 1], (root + [-.060, -.050, .060]) * [s, 1, 1], (s * .050, .950, .395), (s * .050, .840, .385), (s * .055, .700, .420)], .0036, 7, .02), "hoses", near=False)
    k.put(h, "rubber", tube([(-.055, .700, .420), (-.082, .560, .500), (-.080, .450, .545), (-.062, .415, .560)], .0036, 7, .02), "hoses", near=False)
    # ------------------------------------------------------------ pegs, levers, stand
    P = HIP + [0, -.522, .095]
    for s in (1, -1):
        peg(k, "vehicle", (.100, P[1], P[2]), s, .098)
        k.put("vehicle", "black", tube([(s * .085, P[1] - .004, P[2] - .010), (s * .104, P[1], P[2])], .012, N(12, 5), .02), "pegs", near=False)
        peg(k, "vehicle", (.118, .455, -.455), s, .075, thick=.0095)
    tip = np.array([.150, P[1] + .008, P[2] + .168])
    k.put("vehicle", "steel", tube([(.085, .300, -.170), (.112, .302, -.150), (.118, .322, -.115), tip * [.8, 1, 1], tip], .0062, N(9, 4), .02), "pegs")
    k.put("vehicle", "rubber", turned([(0, .034), (.0095, .032), (.0105, .028), (.0105, .002), (0, 0)], tip, (1, 0, 0), N(12, 5)), "pegs")
    tip = np.array([-.158, P[1] - .012, P[2] + .165])
    k.put("vehicle", "steel", tube([(-.098, .300, -.240), (-.122, .285, -.180), (-.128, .300, -.125), tip], .0072, N(9, 4), .02), "pegs")
    k.put("vehicle", "steel", block((.052, .010, .030), .003, 2, tip + [-.012, .004, 0]), "pegs")
    q = np.array([.086, .270, -.205])
    k.node("stand", q)
    k.put("stand", "black", tube([q, q + [.012, -.010, -.060], q + [.030, -.012, -.200], q + [.040, -.006, -.232]], .0095, N(12, 5), .03, .0080), "stand")
    k.put("stand", "steel", spring(q + [-.008, .020, -.020], q + [.006, -.006, -.130], .0065, .0016, 14, 4, 6), "stand", near=False)
    # engine guard: a bent bar on each side
    for s in (1, -1):
        k.put("vehicle", "black", tube([(s * .050, .640, .235), (s * .120, .640, .262), (s * .235, .600, .245), (s * .270, .500, .225), (s * .235, .395, .200), (s * .110, .345, .185), (s * .046, .345, .175)], .0125, N(14, 5), N(.012, .09)), "engine guard")
        k.put("vehicle", "rubber", turned([(0, .070), (.0165, .068), (.0175, .060), (.0175, -.060), (.0165, -.068), (0, -.070)], (s * .2695, .500, .225), (0, 1, .1), N(14, 6)), "engine guard", near=False)
    cargo(k, N)
    # the kite-string cutter that every courier carries
    k.put(h, "steel", rod((.150, 1.066, .222), (.150, 1.560, .150), .0028, N(8, 3)), "aerial", share=0)
    k.put(h, "gloss", block((.018, .030, .024), .004, 1, (.150, 1.070, .222)), "aerial", near=False)
    k.put(h, "steel", tube([(.150, 1.560, .150), (.150, 1.578, .154), (.150, 1.580, .172), (.150, 1.566, .180)], .0028, 6, .008), "aerial", near=False)
    # ------------------------------------------------------------ points
    k.node("seat_driver", HIP), k.node("enter_driver", (.62, 0, -.30)), k.node("exhaust_1", (-.195, .395, -.880)), k.node("cargo", (0, 1.08, -.82))


def tank_rows():
    """From the steering head to the seat: (x, y) from the top middle down to the bottom middle."""
    return [[(x, y, z) for x, y in r] for z, r in (
        (.318, [(0, .846), (.022, .845), (.040, .830), (.044, .800), (.036, .770), (0, .760)]), (.310, [(0, .872), (.036, .869), (.064, .842), (.070, .796), (.056, .748), (0, .738)]), (.262, [(0, .910), (.050, .904), (.092, .868), (.104, .806), (.088, .736), (0, .720)]), (.165, [(0, .936), (.064, .929), (.120, .888), (.136, .812), (.114, .722), (0, .704)]),
        (.055, [(0, .934), (.064, .927), (.118, .886), (.134, .808), (.110, .716), (0, .698)]), (-.050, [(0, .902), (.054, .895), (.096, .856), (.108, .792), (.092, .716), (0, .700)]), (-.135, [(0, .842), (.044, .838), (.078, .812), (.090, .770), (.084, .722), (0, .708)]), (-.182, [(0, .794), (.036, .791), (.066, .778), (.080, .754), (.078, .726), (0, .714)]), (-.190, [(0, .770), (.020, .769), (.036, .762), (.044, .748), (.042, .734), (0, .728)]))]


def cog(k, node, hub, x, r, teeth):
    from forms import slab
    n = teeth * 4 if not k.near else 16
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    q = np.arange(n) % 4
    rr = np.where(q == 0, r + .0055, np.where(q == 2, r - .0040, r + .001)) if not k.near else np.full(n, r)
    p, m, t = slab(np.stack([rr * np.sin(a), rr * np.cos(a)], 1), .0045)
    T = np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])
    k.put(node, "steel", (p @ T.T + hub + [x - .0022, 0, 0], m @ T.T, t), "chain", share=0 if not k.near else 1)


def pads_guard(k, x):
    """The half guard over the chain."""
    rows = [[(x + a, y + b, z) for a, b in ((-.014, -.004), (-.012, .006), (.012, .006), (.020, 0), (.021, -.026))] for y, z in ((.400, -.160), (.408, -.260), (.414, -.380), (.424, -.500), (.428, -.620), (.418, -.720), (.392, -.775))]
    k.put("vehicle", "plastic", shell(rows, 1 if not k.near else 0, 0 if k.near else .002, mirror=False, out=(.3, 1, 0)), "chain guard")


def face(k, h, N):
    """Head lamp in a small painted cowl, and the gauge behind it."""
    near = k.near
    X = (0, .045, .082, .100, .104)
    def band(ys, bulge, tone, back=.0, levels=2, tag="headlamp", x=X, **kw):
        rows = []
        for y, z, w in ys:
            rows.append([(u * w, y - .10 * u * u * (1 if y > .93 else .3), z - bulge * (u / .1) ** 2 - (.055 if j == 4 else 0) - back) for j, u in enumerate(x)])
        k.put(h, tone, shell(rows, N(levels, 0 if len(rows) > 3 else 1), 0 if near else .003, out=(0, .1, 1)), tag, **kw)
    band([(1.062, .418, .62), (1.040, .450, .80), (1.000, .492, .94), (.962, .524, 1.02), (.944, .536, 1.03)], .040, "paint", share=.6)
    band([(.828, .548, 1.00), (.806, .540, .94), (.780, .520, .80), (.762, .496, .60)], .036, "paint", share=.6)
    # housing behind the lens, open to the front
    band([(.946, .470, 1.02), (.920, .474, 1.03), (.850, .476, 1.02), (.826, .472, 1.0)], .030, "gloss")
    for s in (1, -1):
        k.put(h, "gloss", block((.006, .124, .070), .002, 1, (s * .1045, .886, .468)), "headlamp")
    lens_bowl(k, h, (0, .900, .5270), (0, .02, 1), .043, .050, "lamp_low", glass=False, ring="gloss", cell=.42)
    lens_bowl(k, h, (0, .8485, .5320), (0, .02, 1), .0195, .030, "lamp_high", glass=False, ring="gloss", cell=.55)
    for s in (1, -1):
        way = [(s * .058, .934, .520), (s * .078, .924, .510), (s * .086, .890, .506), (s * .074, .850, .514), (s * .036, .840, .528)]
        k.put(h, "lamp_drl", tube(way, .0036, N(8, 3), N(.008, .05)), "headlamp", share=0)
    if not near:
        band([(.944, .537, 1.03), (.915, .546, 1.04), (.860, .551, 1.03), (.828, .549, 1.0)], .040, "glass_lamp", share=.7)
    k.node("light_low", (0, .900, .545), h)
    for s in (1, -1):
        k.put(h, "plastic", block((.012, .060, .150), .004, 2, (s * .078, .880, .430)), "headlamp", near=False)
        indicator(k, h, (.096, .838, .462), s, True)
    console(k, h, (0, 1.018, .372), (0, .80, -.70), .112, .056)
    k.put(h, "plastic", block((.066, .056, .050), .012, 2, (0, .978, .384)), "gauge", near=False)


def cargo(k, N):
    """Rack and box. The lid turns on its front edge... the couriers open it from behind."""
    near = k.near
    w, y = .150, .872
    ring = [(-w, y, -.640), (-w, y, -1.000), (-w * .8, y, -1.030), (w * .8, y, -1.030), (w, y, -1.000), (w, y, -.640), (w * .8, y, -.615), (-w * .8, y, -.615), (-w, y, -.640)]
    k.put("vehicle", "black", tube(ring, .0095, N(12, 5), N(.014, .12), smooth_way=True), "rack")
    for z in (-.72, -.82, -.92):
        k.put("vehicle", "black", rod((-w, y, z), (w, y, z), .007, N(8, 4)), "rack", share=0, near=z != -.82)
    for s in (1, -1):
        k.put("vehicle", "black", tube([(s * w, y, -.700), (s * .134, .800, -.660), (s * .124, .735, -.610)], .0095, N(12, 4), .03), "rack")
        k.put("vehicle", "black", tube([(s * w, y, -.950), (s * .134, .800, -.830), (s * .116, .735, -.690)], .0095, N(12, 4), .03), "rack")
    W, D, z0 = .218, .205, -.832
    y0, y1 = .885, 1.250
    r = .030
    def ring_(y, grow=0.0, cut=r):
        a, b = W + grow, D + grow
        pts = [(-a + cut, b), (0, b), (a - cut, b), (a - cut * .3, b - cut * .3), (a, b - cut), (a, 0), (a, -b + cut), (a - cut * .3, -b + cut * .3), (a - cut, -b), (0, -b), (-a + cut, -b), (-a + cut * .3, -b + cut * .3), (-a, -b + cut), (-a, 0), (-a, b - cut), (-a + cut * .3, b - cut * .3)]
        return [(x, y, z + z0) for x, z in pts]
    lv = N(2, 0)
    inside = [ring_(y1 - .002, -.017), ring_(y1 - .016, -.021), ring_(y0 + .040, -.021), ring_(y0 + .026, -.026), ring_(y0 + .022, -.050)] if not near else [ring_(y1 - .01, -.021), ring_(y0 + .024, -.024)]
    k.put("vehicle", "white", solid(([ring_(y0, -.030), ring_(y0 + .002, -.012), ring_(y0 + .014, -.001), ring_(y0 + .05), ring_(y1 - .012), ring_(y1 - .004), ring_(y1, -.004)] if not near else [ring_(y0, -.008), ring_(y1)]) + inside, lv), "box", share=.8)
    hinge = np.array([0, y1 + .004, z0 + D + .006])
    k.node("box_lid", hinge)
    k.put("box_lid", "white", solid([ring_(y1 + .040, -.060), ring_(y1 + .036, -.030), ring_(y1 + .010, -.018), ring_(y1 + .003, -.012), ring_(y1 + .003, .000), ring_(y1 + .006, .006), ring_(y1 + .040, .006), ring_(y1 + .056, -.004), ring_(y1 + .062, -.030), ring_(y1 + .064, -.080)] if not near else [ring_(y1 + .020, -.022), ring_(y1 + .003, .004), ring_(y1 + .045, .004), ring_(y1 + .062, -.020)], lv), "box", share=.8)
    # corner guards, latches, reflective bands
    for sx in (1, -1):
        for sz in (1, -1):
            c = np.array([sx * W, 0, z0 + sz * D])
            p = [(c[0] - sx * .040, c[2] + sz * .002), (c[0] - sx * .012, c[2] + sz * .001), (c[0] + sx * .001, c[2] - sz * .012), (c[0] + sx * .002, c[2] - sz * .040)]
            rows = [[(x, yy, z) for x, z in p] for yy in (y0 + .030, (y0 + y1) / 2, y1 - .012)]
            k.put("vehicle", "plastic", shell(rows, 1, 0 if near else .003, mirror=False, out=(sx, 0, sz)), "box", near=False)
    band = lambda y_, tone, hh, col=None: [k.put("vehicle", tone, block((.004, hh, .24), .001, 1, (s * (W + .001), y_, z0)), "bands", colour=col, share=0 if near else 1) for s in (1, -1)] + [k.put("vehicle", tone, block((.26, hh, .004), .001, 1, (0, y_, z0 - D - .001)), "bands", colour=col, share=0 if near else 1)]
    band(y0 + .062, "red", .024, (.42, .010, .008)), band(y0 + .088, "white", .024, (.66, .66, .65))
    # the courier's sign: two arrows ahead, on both sides and behind
    from forms import slab
    arrow = lambda o: [(o, -.055), (o + .034, -.055), (o + .078, 0), (o + .034, .055), (o, .055), (o + .044, 0)]
    for o in (-.085, -.020):
        p, n, t = slab(arrow(o), .0012)
        for s in (1, -1):  # drawn as (ahead, up), laid on the side
            q, m = np.stack([p[:, 2] * s, p[:, 1], p[:, 0]], 1), np.stack([n[:, 2] * s, n[:, 1], n[:, 0]], 1)
            k.put("vehicle", "red", (q + [s * W, (y0 + y1) / 2 + .035, z0], m, t[:, ::-1] if s > 0 else t), "bands", colour=(.42, .010, .008), share=0)
        q, m = np.stack([p[:, 0], p[:, 1], -p[:, 2]], 1), np.stack([n[:, 0], n[:, 1], -n[:, 2]], 1)
        k.put("vehicle", "red", (q + [0, (y0 + y1) / 2 + .035, z0 - D], m, t[:, ::-1]), "bands", colour=(.42, .010, .008), share=0)
    for x in (.10, -.10):
        k.put("vehicle", "graphite", block((.034, .060, .010), .003, 2, (x, y1 - .018, z0 - D - .006)), "box", near=False)
        k.put("box_lid", "graphite", block((.026, .022, .010), .003, 2, (x, y1 + .024, z0 - D - .010)), "box", near=False)
        k.put("vehicle", "graphite", rod((x - .03, y1 + .002, z0 + D + .010), (x + .03, y1 + .002, z0 + D + .010), .006, 10), "box", near=False)
    k.put("box_lid", "plastic", tube([(-.055, y1 + .063, z0), (-.050, y1 + .086, z0), (.050, y1 + .086, z0), (.055, y1 + .063, z0)], .0075, 9, .02), "box", near=False)


PARTS = []
LOOKS = dict(
    paints=[dict(name="Jandaia red", color=[.330, .010, .010], flake=.35), dict(name="Work black", color=[.011, .012, .014], flake=.35), dict(name="River blue", color=[.010, .060, .240], flake=.45), dict(name="Lead grey", color=[.085, .090, .098], flake=.60), dict(name="Fair white", color=[.700, .705, .695], flake=.05)],
    rims=[dict(name="Black", style="five", color=[.022, .022, .024]), dict(name="Silver", style="five", color=[.50, .51, .53])],
    interiors=[dict(name="Black", leather=[.022, .021, .021], fabric=[.05, .05, .05], thread=[.05, .05, .05]), dict(name="Red thread", leather=[.022, .021, .021], fabric=[.05, .05, .05], thread=[.45, .03, .02])],
    liveries=[])


def fleet(f, level, k):
    m, far = level == "medium", level == "far"
    c = k.corners
    if not m:
        for hub, r, w in ((HF, RF, .084), (HR, RR, .096)):
            f.lens(hub[1:], r, w, 1.3225, 9 if far else 6, (.02, .02, .021), STEEL_)
        dark = (.045, .045, .048)
        f.hull(c("box"), 12, 0, (.55, .55, .54)), f.bar((0, .690, .58), (0, .390, 1.018), .055, 3, 1, squash=.4)
        if far:
            f.plank([(.32, .76), (.28, .92), (.06, .92), (-.30, .77), (-.62, .89), (-.96, .89), (-.90, .74), (-.50, .64), (-.10, .62)], .120, 1)
            f.plank([(.32, .78), (-.10, .70), (-.40, .68), (-.66, .34), (-.62, .27), (-.15, .22), (.18, .22), (.24, .45)], .110, 0, dark)
            f.hull(c("headlamp"), 8, 2), f.ball((0, .782, -.930), (.065, .022, .012), 3), f.bar(HF, (0, 1.05, .30), .05, 3, 0, STEEL_), f.bar((-.36, 1.06, .16), (.36, 1.06, .16), .020, 3, 0, BLACK_), f.bar((0, .765, -.86), (0, .535, -1.054), .050, 3, 0, BLACK_, squash=.3)
        else:
            f.plank([(.34, .76), (.28, .92), (.02, .91), (-.30, .77), (-.92, .88), (-.36, .60)], .125, 1), f.plank([(.36, .84), (.66, .31), (.05, .20), (-.64, .30), (-.36, .64)], .105, 0, dark)
        return
    for hub, r, w in ((HF, RF, .080), (HR, RR, .092)):
        f.wheel(hub[1:], r, w, .225, 1.3225, 14, (.02, .02, .021), STEEL_, spokes=5)
    f.hull(c("tank"), 60 if m else 14, 1), f.hull(c("seat"), 44 if m else 10, 0, BLACK_), f.hull(c("box"), 60 if m else 12, 0, (.55, .55, .54))
    f.hull(np.concatenate([c("engine"), c("cylinder")]), 50 if m else 10, 0, (.09, .09, .095))
    f.hull(c("tail"), 36 if m else 8, 1)
    if m:
        for s in (1, -1):
            q = lambda t: c(t)[c(t)[:, 0] * s > 0]
            f.hull(q("wings"), 26, 7), f.hull(q("covers"), 20, 1)
            f.bar(q("shocks").min(0) * [0, 1, 0] + [s * .112, 0, -.655], (s * .11, .66, -.50), .022, 4, 0, BLACK_)
            f.bar(HF + [s * .07, 0, 0], (s * .07, .94, .345), .020, 4, 0, STEEL_)
            f.bar((s * .10, .345, -.10), HR + [s * .09, .0, 0], .022, 4, 0, BLACK_)
            f.ball((s * .345, 1.23, .20), (.055, .036, .016), 7)
            f.bar((s * .20, 1.06, .24), (s * .325, 1.23, .20), .006, 3, 0, BLACK_)
            t = 8 if s > 0 else 9
            f.ball((s * .155, .842, .46), (.030, .012, .018), t, limb=4), f.ball((s * .150, .756, -.885), (.030, .012, .018), t, limb=4)
        e = c("exhaust")
        f.hull(e[e[:, 2] < -.36], 28, 0, (.05, .05, .052)), f.bar((-.10, .27, -.33), (-.05, .27, .19), .024, 4, 0, STEEL_), f.bar((-.05, .27, .19), (-.03, .50, .20), .024, 4, 0, STEEL_)
        f.bar((-.045, .32, .14), (0, .86, .30), .030, 4, 0, BLACK_)
        f.arc(HF, RF + .030, .057, [80, 58, 34, 10, -16, -42, -68], 1)
        f.bar(HR + [0, .372, -.05], (0, .56, -1.03), .045, 4, 0, BLACK_, squash=.2)
        x = np.array([[-.10, .695, -1.0], [.10, .695, -1.0], [.10, .525, -1.055], [-.10, .525, -1.055]])
        f.add(x, np.tile([0, .3, -.95], (4, 1)), [[0, 1, 2], [0, 2, 3]], 13)
        f.hull(c("headlamp"), 40, 1), f.ball((0, .885, .545), (.075, .045, .020), 2), f.ball((0, .782, -.930), (.065, .022, .012), 3)
        f.bar((-.36, 1.06, .16), (.36, 1.06, .16), .017, 4, 0, BLACK_), f.hull(c("gauge"), 12, 0, BLACK_)


OVER = (0, 1.03, -.52)  # where the right foot passes when the rider gets on: between the seat and the box
