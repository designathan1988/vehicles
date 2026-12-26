"""Saíra Orla: a city bicycle of today with a chain in a half guard, disc brakes, mudguards, rack and lamps. All of it is made here."""
import numpy as np
from forms import brick, curve, lathe, move, pipe as oval, rod, slab, spin
from panel import join
from skin import outline, unit
from two_wheels import aim, block, chain, light_tyre, half_ring, prism, ribbon, shell, solid, tube, turned, tyre, wrap

BASE, BRAND, NAME = "bicycle", "Saíra", "Orla"
R, HF, HR = .3294, np.array([0, .3294, .525]), np.array([0, .3294, -.525])
HIP = np.array([0, .942, -.215])
BB, CRANK = np.array([0, .285, -.075]), .170
SEAT_R = .306  # rim's edge under the tyre
LEAN = np.radians(19.5)
UP = np.array([0, np.cos(LEAN), -np.sin(LEAN)])  # the steering axis
FOOT = HF + .047 * np.array([0, -np.sin(LEAN), -np.cos(LEAN)])  # the axis at the front hub's height
ax = lambda s, x=0.0: FOOT + UP * s + [x, 0, 0]
GRIP = HIP + [.275, .100, .530]
FRAME, SILVER = "paint", "alu"


def wheel(k, node, hub, rear):
    near = k.near
    p, n, t, uv = tyre(R, .040, SEAT_R, 60, .75, 6, 6) if not near else light_tyre(R, .040, SEAT_R, 26, 6)
    k.put(node, "tyre", (p + hub, n, t, uv), "tyre", share=0 if near else 1.2)
    rim = [(SEAT_R - .001, .0125), (SEAT_R + .002, .0125), (SEAT_R + .002, .0112), (SEAT_R - .007, .0105), (SEAT_R - .007, -.0105), (SEAT_R + .002, -.0112), (SEAT_R + .002, -.0125), (SEAT_R - .001, -.0125), (SEAT_R - .013, -.0105), (SEAT_R - .021, -.005), (SEAT_R - .021, .005), (SEAT_R - .013, .0105), (SEAT_R - .001, .0125)]
    if near:
        rim = [(SEAT_R - .021, .006), (SEAT_R + .003, .0135)][::-1] + [(SEAT_R - .021, -.004), (SEAT_R + .003, -.0135)]
    q = lathe(rim, 26 if near else 60, 30)
    k.put(node, "rim", (q[0] + hub, q[1], q[2]), "rim", share=0 if near else 1)
    w = .032
    body = [(0, w + .010), (.007, w + .010), (.007, w + .004), (.0225, w), (.0225, w - .003), (.014, w - .008), (.014, -w + .008), (.0225, -w + .003), (.0225, -w), (.007, -w - .004), (.007, -w - .010), (0, -w - .010)]
    if rear:  # a gear hub is thicker
        body = [(0, w + .012), (.009, w + .012), (.012, w + .004), (.038, w), (.038, w - .004), (.033, w - .007), (.033, -w + .007), (.038, -w + .004), (.038, -w), (.012, -w - .004), (.009, -w - .012), (0, -w - .012)]
    q = lathe(body, 10 if near else 28, 30)
    k.put(node, SILVER if rear else "graphite", (q[0] + hub, q[1], q[2]), "hub")
    fl = .036 if rear else .0205
    count, sides = (12, 3) if near else (32, 5)
    for j in range(count):
        a = 2 * np.pi * j / count
        s = 1 if j % 2 else -1
        turn = (1 if (j // 2) % 2 else -1) * np.radians(58)
        u = lambda q: np.array([0, np.cos(q), np.sin(q)])
        A, B = hub + u(a + turn) * fl + [s * (w - .0015), 0, 0], hub + u(a) * (SEAT_R - .018) + [s * .002, 0, 0]
        q = prism(A, B, .0016 if near else .0011, sides)
        k.put(node, "steel", q, "spokes", share=0)
    # reflectors between the spokes, the valve
    for a in (0, np.pi):
        c = hub + np.array([.0, np.cos(a + .1), np.sin(a + .1)]) * .215
        k.put(node, "amber", move(brick((.010, .022, .062), .002), c, spin("x", np.degrees(a + .1))), "bits", near=False)
    c = hub + np.array([0, np.cos(1.7), np.sin(1.7)]) * (SEAT_R - .020)
    k.put(node, "rubber", rod(c, c - np.array([0, np.cos(1.7), np.sin(1.7)]) * .034, .0030, 7), "bits", near=False)
    # the brake disc, on the left
    x = .046 if not rear else .050
    r0, r1, arms = .062, .080, 6
    k.put(node, "brake", move(lathe([(r0, x + .001), (r1, x + .001), (r1, x - .001), (r0, x - .001), (r0, x + .001)] if not near else [(.018, x + .001), (r1, x + .001), (r1 - .002, x - .001), (.018, x - .001)], 11 if near else 48, 30), hub), "disc")
    for j in range(arms):
        a = 2 * np.pi * j / arms
        P = lambda r, b: hub + np.array([x, np.cos(a + b) * r, np.sin(a + b) * r])
        k.put(node, "brake", ribbon([P(.020, 0), P(.042, .20), P(.064, .55)], .010, .0018, across=np.cross([1, 0, 0], P(.064, .55) - P(.020, 0)), step=.02), "disc", near=False)
    k.put(node, "graphite", move(lathe([(0, x + .003), (.020, x + .003), (.024, x), (.024, x - .008), (0, x - .008)], 8 if near else 20, 30), hub), "disc")


def sprocket(teeth, r, x, hub, tone, k, node, holes=0):
    a = np.linspace(0, 2 * np.pi, teeth * 4, endpoint=False)
    q = np.arange(teeth * 4) % 4
    rr = np.where(q == 0, r + .0045, np.where(q == 2, r - .0035, r + .0008))
    if k.near:
        a, rr = np.linspace(0, 2 * np.pi, 11, endpoint=False), np.full(11, r)
    ring = np.stack([rr * np.sin(a), rr * np.cos(a)], 1)
    turn = np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])
    k.put(node, tone, move(slab(ring, .0022), hub + [x - .0011, 0, 0], turn), "sprocket", share=0)


def build(k):
    near = k.near
    N = lambda hi, lo: lo if near else hi
    pipe = lambda pts, r, r2=None, s=12, **kw: tube(pts, r, N(s, 6), N(.015, .09), r2, **kw)
    # ------------------------------------------------------------ frame
    top_head, low_head = ax(.535), ax(.395)
    seat_top = BB + np.array([0, np.cos(np.radians(17)), -np.sin(np.radians(17))]) * .455
    seat_up = unit(seat_top - BB)
    k.put("vehicle", FRAME, turned([(0, .142), (.0215, .142), (.0225, .139), (.0225, .128), (.0205, .122), (.0205, .020), (.0225, .014), (.0225, .003), (.0215, 0), (0, 0)], low_head, UP, N(28, 8)), "frame")
    ell = lambda pts, r, sq, sides: oval(pts, r, sides, N(.02, .3), squash=sq, up=(1, 0, 0), caps=not near)
    k.put("vehicle", FRAME, ell([ax(.425), ax(.425) * .5 + BB * .5 + [0, -.004, 0], BB + [0, .012, .010]], .0255, .80, N(18, 6)), "frame")
    joint = BB + seat_up * .385
    k.put("vehicle", FRAME, ell([ax(.512), ax(.512) * .5 + joint * .5 + [0, .012, 0], joint], .0185, .86, N(16, 6)), "frame")
    k.put("vehicle", FRAME, pipe([BB, seat_top], .0172, s=18), "frame")
    k.put("vehicle", FRAME, turned([(0, .036), (.020, .036), (.0215, .034), (.0215, -.034), (.020, -.036), (0, -.036)], BB, (1, 0, 0), N(24, 8)), "frame")
    for s in (1, -1):
        drop = HR + [s * .064, 0, 0]
        k.put("vehicle", FRAME, pipe([BB + [s * .024, -.002, -.012], BB + [s * .032, -.001, -.090], HR + [s * .054, .000, .19], drop + [0, 0, .030]], .0108, .0078, s=12), "frame")
        k.put("vehicle", FRAME, pipe([joint + seat_up * -.006 + [s * .014, 0, -.012], joint + [s * .034, -.055, -.055], drop + [-s * .006, .16, .100], drop + [0, .022, .012]], .0085, .0065, s=10), "frame")
        k.put("vehicle", FRAME, move(slab(outline([(-.034, -.014, .008), (.020, -.018, .010), (.024, .014, .010), (-.006, .034, .010), (-.030, .012, .010)]), .006), drop + [-.003, 0, 0], np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])), "frame", near=False)
        k.put("vehicle", "steel", turned([(0, .012), (.0055, .012), (.0085, .010), (.0085, .003), (0, .003)], drop, (s, 0, 0), N(10, 6)), "bits", near=False)
    # welds: a soft bead where tubes meet
    k.put("vehicle", FRAME, turned([(.0170, .010), (.0192, .006), (.0192, -.004), (.0170, -.008)], joint, seat_up, 24), "frame", near=False)
    # seat clamp and post
    k.put("vehicle", "graphite", turned([(0, .012), (.0195, .012), (.0205, .010), (.0205, -.008), (.0195, -.010), (0, -.010)], seat_top, seat_up, N(20, 8)), "post")
    post = seat_top + seat_up * .075
    k.put("vehicle", "graphite", rod(seat_top, post, .0136, N(18, 6)), "post")
    k.put("vehicle", "graphite", block((.034, .018, .052), .006, 2, post + [0, .006, -.002]), "post", near=False)
    saddle(k, N)
    # ------------------------------------------------------------ steering: everything that turns with the bars
    grip = GRIP
    k.node("handlebar", ax(.45))
    k.node("wheel_f", HF, "handlebar"), k.node("wheel_r", HR)
    h = "handlebar"
    crown = ax(.378)
    k.put(h, FRAME, turned([(0, .022), (.0215, .020), (.0235, .012), (.0235, .002), (.018, -.010), (0, -.012)], crown, UP, N(24, 8)), "fork")
    for s in (1, -1):
        foot = HF + [s * .054, 0, 0]
        k.put(h, FRAME, pipe([crown + [s * .010, .004, 0], crown + [s * .036, -.010, .004], crown + [s * .047, -.050, .018], foot + [0, .10, -.030], foot + [0, .010, -.002]], .0155, .0100, s=16), "fork")
        k.put(h, FRAME, turned([(0, .007), (.0125, .007), (.0140, .004), (.0140, -.004), (.0125, -.007), (0, -.007)], foot, (1, 0, 0), N(16, 6)), "fork")
        k.put(h, "steel", turned([(0, .013), (.005, .013), (.0080, .011), (.0080, .006), (0, .006)], foot, (s, 0, 0), N(10, 6)), "bits", near=False)
    for a, b, r in ((.539, .546, .0215), (.546, .572, .0185), (.574, .590, .0175)):
        k.put(h, "graphite", rod(ax(a), ax(b), r, N(20, 8), bevel=.0015), "stem")
    clamp = np.array([0, .986, GRIP[2] + .012])
    k.put(h, "graphite", pipe([ax(.572), ax(.640), ax(.672) + [0, .004, .008], clamp + [0, -.012, -.026], clamp], .0170, .0165, s=18), "stem")
    k.put(h, "graphite", turned([(0, .024), (.0195, .024), (.0210, .022), (.0210, -.022), (.0195, -.024), (0, -.024)], clamp, (1, 0, 0), N(22, 8)), "stem")
    for x in (.015, -.015):
        for y in (.012, -.012):
            k.put(h, "steel", rod(clamp + [x, y, .014], clamp + [x, y, .0235], .003, 6), "bits", near=False)
    bar = [clamp, clamp + [.045, .002, 0], clamp + [.095, .036, .004], [.185, grip[1] - .002, grip[2] + .006], [.315, grip[1], grip[2] - .010]]
    k.both(h, "black", pipe(bar, .0112, s=14), tag="bar")
    along = unit(np.array(bar[-1]) - bar[-2])
    hand = np.array([.186, grip[1] - .002, grip[2] + .006])
    for s in (1, -1):
        f = np.array([s, 1, 1])
        prof = [(0, .130), (.0150, .130), (.0165, .127)] + [q for j in range(N(6, 0)) for q in ((.0162, .120 - j * .0185), (.0150, .1165 - j * .0185), (.0150, .1140 - j * .0185), (.0162, .1105 - j * .0185))] + [(.0162, .006), (.0180, .004), (.0180, 0), (0, 0)]
        k.put(h, "rubber", turned(prof, hand * f, along * f, N(14, 7), 40), "grips", share=.6)
        # lever, its clamp and its hose
        root = hand + along * -.030
        k.put(h, "graphite", turned([(0, .009), (.0165, .009), (.0165, -.009), (0, -.009)], root * f, along * f, N(18, 6)), "levers")
        k.put(h, "graphite", block((.030, .016, .034), .005, 2, (root + [-.004, -.004, .024]) * f), "levers")
        k.put(h, SILVER, tube([(root + v) * f for v in ([-.004, -.004, .036], [.020, -.006, .054], [.060, -.010, .060], [.100, -.013, .054], [.118, -.012, .056])], .0062, N(9, 4), N(.010, .05), .0048), "levers")
        end = ax(.44) + [s * .028, 0, .030] if s < 0 else ax(.40) + [.030, 0, .034]
        k.put(h, "rubber", tube([(root + [-.006, -.006, .030]) * f, (root + [-.050, -.020, .070]) * f, np.array([s * .060, .900, .420]), np.array([s * .034, .800, .400]), end], .0025, 6, .018), "hoses", near=False)
        k.node("grip_l" if s > 0 else "grip_r", grip * f, h)
    # bell and lamp
    k.put(h, "chrome", turned([(0, .026), (.010, .025), (.018, .019), (.022, .010), (.0225, .004), (.019, .004), (.019, .002), (0, .002)], clamp + [-.052, .012, -.004], (0, 1, -.2), 24), "bits", near=False, share=.25)
    lamp = clamp + [0, -.052, .046]
    k.node("light_low", lamp + [0, 0, .030], h)
    k.put(h, "black", ribbon([clamp + [0, -.004, .018], clamp + [0, -.020, .034], lamp + [0, .008, -.010]], .016, .003, across=(1, 0, 0)), "lamp", near=False)
    ring = N(28, 8)
    k.put(h, "gloss", turned([(.0275, .032), (.0290, .031), (.0295, .026), (.0270, .004), (.0180, -.020), (.008, -.026), (0, -.026)], lamp, (0, -.06, 1), ring), "lamp")
    k.put(h, "reflector", turned([(.006, .006), (.012, .009), (.020, .016), (.0268, .029)][::-1], lamp, (0, -.06, 1), ring), "lamp", near=False)
    k.pieces[-1:] = [flipped(q) for q in k.pieces[-1:]] if not near else k.pieces[-1:]
    k.put(h, "lamp_low", turned([(0, .020), (.006, .019), (.0095, .014), (.0095, .008), (0, .008)] if not near else [(0, .031), (.0268, .030), (.0268, .026)], lamp, (0, -.06, 1), N(16, 8)), "lamp", share=0)
    k.put(h, "glass_lamp", turned([(0, .0335), (.016, .0330), (.0270, .0305), (.0270, .0295)], lamp, (0, -.06, 1), 28), "lamp", near=False)
    # ------------------------------------------------------------ wheels, brakes
    wheel(k, "wheel_f", HF, False), wheel(k, "wheel_r", HR, True)
    for node, hub, x, a in ((h, HF, .046, -52), ("vehicle", HR, .050, 38)):
        c = hub + spin("x", a) @ np.array([x, .070, 0])
        k.put(node, "graphite", move(block((.034, .026, .046), .006, 2), c + [.002, 0, 0], spin("x", a)), "caliper")
        k.put(node, "steel", move(rod((-.016, -.004, -.016), (.0205, -.004, -.016), .004, 7), c, spin("x", a)), "caliper", near=False)
        if node == "vehicle":
            k.put(node, "rubber", tube([c + [.010, .012, .010], c + [0, .040, .050], joint * .4 + (HR + [.045, .20, .10]) * .6, joint + [.022, -.03, -.02], joint * .55 + ax(.43) * .45 + [.022, -.055, 0], ax(.43) + [.030, .012, -.010]], .0025, 6, .03), "hoses", near=False)
    # ------------------------------------------------------------ mudguards and stays
    def guard(node, hub, a0, a1, r=.3475, wide=.0265):
        a = np.radians(np.linspace(a0, a1, N(15, 9)))
        rows = [[hub + [x, np.cos(q) * (r - d), np.sin(q) * (r - d)] for x, d in (((0, 0), (wide * .55, .0015), (wide * .92, .008), (wide, .016)) if not near else ((0, 0), (wide, .010)))] for q in a]
        k.put(node, "gloss", shell(rows, N(1, 0), 0 if near else .0016, out=None if not near else None), "guards", share=1.6)
        if near:  # its inner face
            p, n, t = shell(rows, 0, 0)
            k.put(node, "gloss", (p - n * .004, -n, t[:, ::-1]), "guards", share=1.6)
    guard(h, HF, 30, -84), guard("vehicle", HR, -106, 42)
    for node, hub, spots in ((h, HF, (-80, -36)), ("vehicle", HR, (-98, -52))):
        for a in spots:
            for s in (1, -1):
                q = np.radians(a)
                k.put(node, "black", rod(hub + [s * .058, .012, -.004], hub + [s * .026, np.cos(q) * .340, np.sin(q) * .340], .0022, N(6, 3)), "stays", share=0, near=a < -60)
    k.put(h, "black", brick((.012, .030, .003), .001, HF + np.array([0, .3475 * np.cos(-.55), .3475 * np.sin(-.55)]) + [0, .012, .002]), "stays", near=False)
    flap = [(HR + np.array([0, np.cos(q) * .3475, np.sin(q) * .3475])) for q in np.radians([-103, -108, -113])]
    k.put("vehicle", "rubber", ribbon(flap, .050, .003, across=(1, 0, 0)), "stays", near=False)
    # ------------------------------------------------------------ the drive
    x = -.040
    r_ring, r_cog = 42 * .0127 / 2 / np.pi, 18 * .0127 / 2 / np.pi
    way = wrap(HR[1:], r_cog, BB[1:], r_ring, x, .006)
    for tone, part in chain(way, .0127, .0078, .0085, near):
        k.put("vehicle", tone, part, "chain", share=0)
    sprocket(18, r_cog, x, HR, "steel", k, "wheel_r")
    k.node("crank", BB)
    sprocket(42, r_ring, x, BB, "graphite", k, "crank")
    turn = np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])
    k.put("crank", "graphite", move(join([slab(outline([(np.sin(a) * r, np.cos(a) * r, .004) for a, r in ((q - .30, .030), (q - .10, r_ring - .004), (q + .10, r_ring - .004), (q + .30, .030))]), .004, .0) for q in np.radians([18, 90, 162, 234, 306])]), BB + [x - .006, 0, 0], turn), "crank", near=False)
    k.put("crank", "steel", rod(BB + [-.055, 0, 0], BB + [.055, 0, 0], .0090, N(12, 6)), "crank", near=False)
    for s, name in ((1, "pedal_l"), (-1, "pedal_r")):
        at = BB + np.array([s * .088, 0, s * CRANK])
        a = BB + [s * .056, 0, 0]
        b = BB + [s * .072, 0, s * CRANK]
        rows = []
        for q, wz, wx in ((-.10, .012, .006), (0, .017, .0095), (.25, .0145, .0085), (.6, .0125, .0070), (.94, .0125, .0065), (1.06, .010, .005)):
            c = a + (b - a) * q
            rows.append([c + [ex * wx, ey * wz, 0] for ex, ey in ((1, 0), (.75, .75), (0, 1), (-.75, .75), (-1, 0), (-.75, -.75), (0, -1), (.75, -.75))])
        k.put("crank", "graphite", solid(rows, N(2, 0)), "crank")
        k.node(name, at, "crank")
        c = at + [s * .045, 0, 0]
        k.put(name, "steel", rod(b + [s * .004, 0, 0], c + [s * .035, 0, 0], .0055, N(10, 5)), "pedals")
        for z in (.041, -.041):
            k.put(name, "black", block((.088, .017, .010), .003, 1, c + [0, 0, z]), "pedals")
            k.put(name, "amber", brick((.050, .010, .003), .0008, c + [0, 0, z * 1.13]), "pedals", near=False)
        for e in (.041, -.041, 0):
            k.put(name, "rubber" if e else "black", block((.012 if e else .030, .021 if e else .018, .084), .003, 1, c + [e, 0, 0]), "pedals", near=bool(e))
    # half guard over the chain
    a0, a1 = BB[1:], HR[1:]
    d = unit(np.array(a1) - a0)
    up = np.array([-d[1], d[0]]) * (1 if -d[1] * 0 + d[0] > 0 else 1)
    up = up if up[0] > 0 else -up
    P = lambda s, h: a0 + d * s + up * h
    edge = [P(.30, .034), P(.18, .075)] + [np.array(a0) + (r_ring + .016) * np.array([np.cos(q), np.sin(q)]) for q in np.radians([-8, 20, 48, 78, 104])]
    rows = []
    for q in curve(np.array([[e[0], e[1], 0] for e in edge]), .02 if not near else .07)[:, :2]:
        c = np.array(a0) + d * np.clip((q - a0) @ d, 0, 1)
        inw = unit(c - q) if np.linalg.norm(c - q) > 1e-6 else -up
        rows.append([(x - .017, *(q + inw * .030)), (x - .0165, *(q + inw * .004)), (x - .010, *q), (x + .009, *q), (x + .011, *(q + inw * .010))])
    k.put("vehicle", "gloss", shell(rows, 2, 0 if near else .0016, mirror=False), "chain guard")
    # ------------------------------------------------------------ rack, rear lamp, stand
    y0, z0, z1 = .728, -.330, -.745
    w = .056
    deck = [(-w * .45, y0 + .002, z0 + .010), (-w, y0, z0 - .030), (-w, y0, z1 + .040), (-w * .6, y0, z1), (w * .6, y0, z1), (w, y0, z1 + .040), (w, y0, z0 - .030), (w * .45, y0 + .002, z0 + .010)]
    k.put("vehicle", "black", tube(deck, .0052, N(9, 4), N(.012, .06)), "rack")
    k.put("vehicle", "black", rod((-w * .45, y0 + .002, z0 + .010), (w * .45, y0 + .002, z0 + .010), .0052, N(9, 4)), "rack", share=0)
    for z in (-.42, -.52, -.62):
        k.put("vehicle", "black", rod((-w, y0, z), (w, y0, z), .0040, N(7, 4)), "rack", share=0)
    k.put("vehicle", "black", rod((0, y0 + .003, z0 + .010), joint + seat_up * -.010 + [0, 0, -.014], .0045, N(8, 4)), "rack", share=0)
    k.put("vehicle", "black", rod((0, y0, z0 - .02), (0, y0, z1), .0040, N(7, 4)), "rack", near=False)
    for s in (1, -1):
        for z in (-.46, -.64):
            k.put("vehicle", "black", tube([(s * w, y0, z), (s * (w + .010), y0 - .06, z * .9 - .055), HR + [s * .068, .036, -.006]], .0044, N(8, 4), .05), "rack")
    c = np.array([0, y0 - .012, z1 - .012])
    k.put("vehicle", "gloss", block((.094, .036, .024), .007, 3, c), "lamp")
    k.put("vehicle", "red", block((.084, .026, .006), .003, 1, c + [0, 0, -.0125]), "lamp", near=False)
    k.put("vehicle", "lamp_tail", block((.056, .010, .006), .002, 1, c + [0, .002, -.0145]), "lamp", share=0)
    k.node("stand", HR + [.066, -.030, .110])
    q = HR + [.066, -.030, .110]
    k.put("stand", "black", tube([q, q + [.006, .000, -.055], q + [.010, .012, -.225], q + [.022, .016, -.262]], .0068, N(10, 4), .03, .0058), "stand")
    k.put("vehicle", "graphite", block((.022, .030, .040), .005, 1, q + [-.002, .012, .004]), "stand", near=False)
    # ------------------------------------------------------------ points
    k.node("seat_driver", HIP), k.node("enter_driver", (.56, 0, -.16)), k.node("cargo", (0, y0 + .008, -.53))


def flipped(q):
    q["n"], q["t"] = -q["n"], q["t"][:, ::-1]
    return q


def saddle(k, N):
    top, zc = HIP[1] - .098, HIP[2] - .020
    # stations from the nose to the tail: half width, how the top lies, how deep the flank goes
    rows = []
    for z, w, y, deep in ((.150, .006, -.008, .012), (.146, .017, -.003, .022), (.110, .021, .002, .028), (.045, .027, .003, .032), (-.010, .042, .001, .036), (-.055, .066, .002, .038), (-.095, .080, .008, .040), (-.120, .070, .012, .036), (-.128, .040, .010, .028), (-.130, .012, .006, .020)):
        rows.append(half_ring([(0, top + y - .004, zc + z), (w * .45, top + y, zc + z), (w * .86, top + y - .006, zc + z), (w, top + y - deep * .5, zc + z), (w * .90, top + y - deep, zc + z), (w * .4, top + y - deep * .92, zc + z), (0, top + y - deep * .90, zc + z)]))
    k.put("vehicle", "leather", solid(rows, 2), "saddle", share=.5)
    for s in (1, -1):
        k.put("vehicle", "steel", tube([(s * .020, top - .026, zc + .110), (s * .022, top - .044, zc + .070), (s * .022, top - .046, zc - .035), (s * .036, top - .030, zc - .095)], .0035, 7, .02), "saddle", near=False)


PARTS = [dict(node="handlebar", moves="steer", axis=UP, ratio=1.0), dict(node="wheel_f", moves="wheel", axis=(1, 0, 0), steers=False), dict(node="wheel_r", moves="wheel", axis=(1, 0, 0), steers=False),
         dict(node="crank", moves="crank", axis=(1, 0, 0), ratio=.4286), dict(node="pedal_l", moves="crank", axis=(1, 0, 0), ratio=-.4286), dict(node="pedal_r", moves="crank", axis=(1, 0, 0), ratio=-.4286), dict(node="stand", moves="hinge", axis=(1, 0, .12), open_deg=-82, seconds=.5)]
LOOKS = dict(
    paints=[dict(name="Tide green", color=[.030, .150, .125], flake=.25), dict(name="Sand", color=[.560, .470, .340], flake=.05), dict(name="Coral", color=[.560, .095, .045], flake=.10), dict(name="Night black", color=[.012, .013, .015], flake=.30), dict(name="Reef white", color=[.720, .725, .710], flake=.05), dict(name="Lagoon blue", color=[.012, .085, .230], flake=.35)],
    rims=[dict(name="Black", style="double wall", color=[.020, .020, .021]), dict(name="Silver", style="double wall", color=[.62, .63, .65])],
    interiors=[dict(name="Black", leather=[.022, .021, .021], fabric=[.05, .05, .05], thread=[.30, .30, .30]), dict(name="Honey", leather=[.230, .095, .032], fabric=[.05, .05, .05], thread=[.50, .36, .20])],
    liveries=[])


def fleet(f, level, k):
    from two_wheels import BLACK_, STEEL_
    n = dict(medium=18, far=9, distant=6)[level]
    for hub in (HF, HR):
        if level == "distant":
            f.wheel(hub[1:], R, .034, SEAT_R - .018, 1.05, 7, (.02, .02, .021), STEEL_, open_=True, bed=False)
        else:
            f.wheel(hub[1:], R, .036, SEAT_R - .012, 1.05, n, (.02, .02, .021), STEEL_, open_=True, spokes=8 if level == "medium" else 3)
    a, joint = ax(.425), BB + np.array([0, .955, -.292]) * .40
    s = 5 if level == "medium" else 3
    clamp_ = np.array([0, .99, GRIP[2]])
    f.bar(a, BB, .026, s, 1), f.bar(ax(.512), joint, .019, s, 1), f.bar(BB, joint + [0, .16, -.05], .017, s, 1)
    f.bar(ax(.30), ax(.62) if level != "distant" else clamp_, .022, s, 1)
    clamp = np.array([0, .99, GRIP[2]])
    f.bar(GRIP * [-1, 1, 1] * [1.12, 1, 1], GRIP * [1.12, 1, 1], .016, s, 0, BLACK_)
    f.hull(k.corners("saddle"), 40 if level == "medium" else 14 if level == "far" else 8, 0, (.022, .021, .021))
    if level == "distant":
        f.bar(HF, ax(.36), .016, 3, 1), f.bar(HR, joint, .012, 3, 1)
        return
    f.bar(ax(.60), clamp, .017, s, 0, BLACK_)
    for x in (1, -1):
        f.bar(HF + [x * .054, 0, 0], ax(.37, x * .04), .013, s if level == "medium" else 3, 1)
        f.bar(HR + [x * .06, 0, 0], BB + [x * .02, 0, 0], .010, 3, 1)
        if level == "medium" or x > 0:
            f.bar(HR + [x * .06, 0, 0], joint, .009, 3, 1)
        f.bar(BB + [x * .072, 0, 0], BB + [x * .072, 0, x * CRANK], .012, 3, 0, STEEL_)
    f.ball((0, .93, .36), (.026, .026, .03), 2)
    f.ball((0, .716, -.757), (.045, .018, .010), 3)
    if level == "far":
        f.bar(joint, (0, .722, -.745), .012, 3, 0, BLACK_)
    if level == "medium":
        f.bar((0, .728, -.33), (0, .728, -.745), .05, 4, 0, BLACK_, squash=.12)
        for x in (1, -1):
            f.bar((x * .055, .728, -.56), HR + [x * .066, .03, 0], .005, 3, 0, BLACK_)
            f.ball(BB + [x * .133, 0, x * CRANK], (.045, .012, .045), 0, BLACK_)
        for hub, a0, a1 in ((HF, 30, -84), (HR, 42, -106)):
            q = np.radians(np.linspace(a0, a1, 7))
            for u, v in zip(q[:-1], q[1:]):
                f.bar(hub + [0, np.cos(u) * .346, np.sin(u) * .346], hub + [0, np.cos(v) * .346, np.sin(v) * .346], .024, 4, 0, BLACK_, squash=.25)
OVER = (0, 1.02, -.55)  # where the right foot passes when the rider gets on
