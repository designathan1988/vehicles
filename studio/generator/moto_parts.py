"""Parts that motorcycles share: controls, mirrors, lamps, pegs, mudguards, pictures. Built for the left side (s = 1) or the right one (s = -1)."""
import json, io
import numpy as np
import paths
from donor import Donor
from forms import curve, lathe, move, rod, slab, spin
from panel import join
from skin import outline, unit
from two_wheels import aim, block, dial, half_ring, moto_plate, picture, prism, ribbon, shell, solid, spring, tube, turned

FLAT = np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])  # a slab drawn as (minus z, y) becomes a plate across x


def donors(uid):
    """The pieces of a ready-made model, as they are in its file."""
    g = Donor(f"{paths.SOURCES}donors/{uid}/{uid}.glb")
    return g, list(g.pieces())


def side_plate(k, node, tone, outline_zy, x, thick, tag, r=.0015, **kw):
    """A flat plate seen from the side: outline (z, y) with corner radii, its outer face at x, growing towards the middle."""
    q = outline([(-a[0], a[1], *a[2:]) for a in outline_zy])
    p, n, t = slab(q, thick, 0 if k.near else r)
    s = np.sign(x)
    p, n = p @ FLAT.T, n @ FLAT.T  # now it grows along +x
    if s < 0:
        p, n, t = p * [-1, 1, 1], n * [-1, 1, 1], t[:, ::-1]
    k.put(node, tone, (p + [x - s * thick, 0, 0], n, t), tag, **kw)


def controls(k, node, clamp, bend, hand, s, reservoir=False, tone="black", lever="alu", length=.128, r=.0112):
    """One half of the bar with its grip, switches and lever. clamp: middle of the bar; bend: points up to the grip; hand: middle of the grip."""
    near = k.near
    N = lambda hi, lo: lo if near else hi
    f = np.array([s, 1, 1])
    along = unit(np.array(hand, float) - bend[-1])
    a, b = hand - along * length / 2, hand + along * length / 2
    k.put(node, tone, tube([q * f for q in [np.array(clamp, float), *map(np.array, bend), a, b]], r, N(14, 6), N(.012, .06)), "bar")
    ribs = [q for j in range(N(7, 0)) for q in ((.0172, length - .010 - j * .0158), (.0160, length - .0125 - j * .0158), (.0160, length - .0150 - j * .0158), (.0172, length - .0175 - j * .0158))]
    k.put(node, "rubber", turned([(0, length), (.0160, length), (.0172, length - .003)] + ribs + [(.0172, .008), (.0205, .006), (.0205, 0), (0, 0)], a * f, along * f, N(18, 7), 40), "grips", share=.7)
    k.put(node, tone, turned([(0, .022), (.0125, .021), (.0150, .016), (.0150, 0), (0, 0)], b * f, along * f, N(18, 7)), "grips")
    # switches: a rounded box round the bar, with real buttons
    c = a - along * .024
    back = np.array([0, .10, -1.0])
    m = aim(along * f, (0, 1, 0))
    k.put(node, "plastic", move(block((.034, .042, .036), .009, 3), c * f, m), "switches")
    k.put(node, "plastic", move(block((.030, .018, .026), .006, 2), c * f + [0, .022, .010], m), "switches", near=False)
    for j, (dy, dz, tint) in enumerate((((.012, -.0175, "grey"), (-.002, -.0185, "grey"), (-.014, -.0175, "amber")) if s > 0 else ((.012, -.0175, "red"), (-.004, -.0185, "grey")))):
        k.put(node, tint, move(block((.012, .006, .012), .002, 1), c * f + [0, dy, dz], m), "switches", near=False)
    # lever: perch, pivot and blade
    root = a - along * .058
    k.put(node, tone, turned([(0, .013), (.0180, .013), (.0190, .010), (.0190, -.010), (.0180, -.013), (0, -.013)], root * f, along * f, N(18, 7)), "levers")
    k.put(node, tone, move(block((.030, .018, .040), .006, 2), (root + [0, -.003, .030]) * f, aim(np.array([0, -.10, 1.0]), (0, 1, 0))), "levers")
    knee = root + np.array([.004, -.006, .050])
    way = [knee, knee + along * .030 + [0, -.002, .012], knee + along * .080 + [0, -.008, .008], knee + along * .135 + [0, -.012, -.004], knee + along * .172 + [0, -.012, -.004]]
    k.put(node, lever, tube([q * f for q in way], .0066, N(10, 4), N(.010, .06), .0052), "levers")
    k.put(node, lever, turned([(0, .0085), (.004, .0080), (.0078, .004), (.0078, -.004), (.004, -.0080), (0, -.0085)], way[-1] * f, along * f, 12), "levers", near=False)
    k.put(node, "steel", rod((knee + [0, .012, 0]) * f, (knee + [0, -.014, 0]) * f, .0050, 8), "levers", near=False)
    if reservoir:
        c = (root + [.004, .034, .026]) * f
        k.put(node, "grey", move(block((.052, .024, .034), .005, 2), c, aim(along * f, (0, 1, 0))), "levers")
        k.put(node, tone, move(block((.056, .006, .038), .002, 1), c + [0, .014, 0], aim(along * f, (0, 1, 0))), "levers", near=False)
    return a, b, root


def mirror(k, parent, root, s, rise=.135, reach=.085, half=(.062, .040), tone="black", name=True):
    """A mirror on its stalk; its node turns about the foot."""
    N = lambda hi, lo: lo if k.near else hi
    f = np.array([s, 1, 1])
    node = k.node("mirror_l" if s > 0 else "mirror_r", np.array(root) * f, parent) if name else parent
    root = np.array(root, float)
    c = root + [reach, rise, -.004]
    k.put(node, tone, tube([q * f for q in (root, root + [.004, rise * .35, .010], c + [-.030, -.030, .020], c + [-.004, -.004, .014])], .0052, N(10, 4), N(.012, .08), .0046), "mirror", share=.5)
    k.put(node, tone, turned([(0, .016), (.0085, .016), (.0095, .012), (.0095, 0), (0, 0)], root * f - [0, .004, 0], (0, 1, 0), N(12, 5)), "mirror", near=False)
    w, h = half
    def ring(k_, z, drop=0.0):
        a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        x, y = np.cos(a), np.sin(a)
        sq = (np.abs(x) ** 4 + np.abs(y) ** 4) ** -.25  # between a circle and a square
        sq = 1 + (sq - 1) * .55
        return [(c + [w * k_ * u * q + .010 * v, h * k_ * v * q, z]) * f for u, v, q in zip(x, y, sq)]
    k.put(node, "gloss", solid([ring(.55, .030), ring(.86, .022), ring(1.0, .004), ring(1.0, -.006), ring(.97, -.009), ring(.93, -.007), ring(.92, -.005)], N(2, 0)), "mirror", share=.3)
    a = np.linspace(0, 2 * np.pi, N(40, 10), endpoint=False)
    x, y = np.cos(a), np.sin(a)
    sq = 1 + ((np.abs(x) ** 4 + np.abs(y) ** 4) ** -.25 - 1) * .5
    p = np.concatenate([[c + [0, 0, -.0095]], np.stack([c[0] + w * .905 * x * sq + .009 * y, c[1] + h * .905 * y * sq, np.full(len(a), c[2] - .0072 - (0 if not k.near else .003))], 1)]) * f
    i = np.arange(len(a))
    t = np.stack([np.zeros(len(a), int), 1 + i, 1 + (i + 1) % len(a)], 1)
    k.put(node, "mirror", (p, np.tile([0, 0, -1.0], (len(p), 1)), t[:, ::-1] if s > 0 else t), "mirror", share=0)
    return node


def indicator(k, node, at, s, ahead, long=.062):
    """A slim turn lamp on a rubber stalk: smoked body, amber lens with depth."""
    N = lambda hi, lo: lo if k.near else hi
    at, f, z = np.array(at, float), np.array([s, 1, 1]), 1.0 if ahead else -1.0
    a = at + [.030, .004, 0]
    k.put(node, "rubber", tube([at * f, a * f], .0075, N(10, 4), .02, .0062), "turns", near=False)
    rows = []
    for x, h, d0, d1 in ((0, .008, -.012, .010), (.008, .0125, -.016, .014), (.030, .0130, -.016, .016), (long - .010, .0105, -.014, .012), (long, .005, -.010, .004)):
        rows.append([(a + [x, u * h, (d1 if v > 0 else d0) * abs(v) ** .8 * z - x * .28 * z]) * f for u, v in ((1, 0), (.75, .7), (0, 1), (-.75, .7), (-1, 0), (-.75, -.7), (0, -1), (.75, -.7))])
    k.put(node, "gloss", solid(rows, N(2, 0)), "turns")
    rows = []
    for x, h, d in ((.004, .0085, .0115), (.012, .0098, .0165), (.030, .0098, .0180), (long - .012, .0078, .0140), (long - .004, .0045, .0070)):
        rows.append([(a + [x, u * h, d * (1 - .25 * abs(u) ** 3) * z - x * .28 * z]) * f for u in (1, .5, 0, -.5, -1)])
    p, n, t = shell(rows, N(2, 0), 0, mirror=False, out=(0, 0, z))
    k.put(node, "lamp_turn_l" if s > 0 else "lamp_turn_r", (p, n, t), "turns", share=0)


def peg(k, node, at, s, long=.095, tone="alu", thick=.011):
    """A foot peg with a ribbed rubber, from its hinge outward."""
    f = np.array([s, 1, 1])
    at = np.array(at, float)
    k.put(node, tone, turned([(0, .012), (.013, .012), (.013, -.012), (0, -.012)], at * f, (0, 1, 0), 6 if k.near else 14), "pegs", near=False)
    k.put(node, tone, tube([at * f, (at + [long, 0, 0]) * f], thick * .8, 5 if k.near else 12, .05), "pegs")
    for j in range(0 if k.near else 6):
        x = .022 + j * (long - .026) / 6
        k.put(node, "rubber", turned([(0, .0045), (thick * 1.12, .0045), (thick * 1.25, .003), (thick * 1.25, -.003), (thick * 1.12, -.0045), (0, -.0045)], (at + [x, 0, 0]) * f, (1, 0, 0), 12), "pegs")
    if k.near:
        k.put(node, "rubber", tube([(at + [.018, 0, 0]) * f, (at + [long, 0, 0]) * f], thick * 1.25, 5, .05), "pegs")


def guard(k, node, tone, hub, spots, share=1.0, near=True, tag="mudguard", inner=True):
    """A mudguard over a wheel. spots: (degrees from straight up, ahead is positive; radius; half width; how deep its flanks hang)."""
    rows = []
    for a, r, w, d in spots:
        u = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))])
        cols = ((0, .0), (.45, .04), (.80, .18), (.97, .50), (1.0, 1.0)) if not k.near else ((0, 0), (.80, .18), (1.0, 1.0))
        rows.append([np.asarray(hub) + u * (r - d * q) + [w * x, 0, 0] for x, q in cols])
    way = unit(np.mean([np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]) for a, *_ in spots], 0))
    k.put(node, tone, shell(rows, 1 if k.near else 2, 0 if k.near else .0026, out=way), tag, share=share, near=near)
    if k.near and inner:
        p, n, t = shell(rows, 1, 0, out=way)
        k.put(node, "plastic", (p - n * .006, -n, t[:, ::-1]), tag, share=share * 1.5)


def road_guard(k, node, tone, hub, radius, front, back, half, gap=(.026, .038), hang=.030, tag="front guard", share=.6, ends=17):
    """A mudguard that follows the tyre: gap metres over it at the top and at its front end, both ends rounded. front, back: where its middle ends, in
    degrees from straight up. Returns the radius of its outer face at an angle."""
    r = lambda a: radius + .0030 + gap[0] + (gap[1] - gap[0]) * np.clip(a / front, 0, 1) ** 1.5 + .004 * np.clip(-a / back, 0, 1)
    inner = np.linspace(-back + ends, front - ends, 5 if k.near else 9)
    tips = np.array([.35, .62, .82, .95, 1.0]) if not k.near else np.array([.55, .85, 1.0])
    at = [(a, 1.0) for a in inner]
    round_ = lambda q: np.sqrt(max(0.0, 1 - q ** 2.2))
    at = [(-back + ends * (1 - q), round_(q)) for q in tips[::-1]] + at + [(front - ends * (1 - q), round_(q)) for q in tips]
    spots = [(a, r(a), max(half * w, .004), hang * (.25 + .75 * w) * w + .001) for a, w in at]
    guard(k, node, tone, hub, spots, share=share, tag=tag)
    # a bead round the front end stiffens it
    u = lambda a: np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))])
    side = [np.asarray(hub) + u(a) * (rr - d) + [w, 0, 0] for a, rr, w, d in spots if a > front - ends * 1.6]
    line = side + [np.asarray(hub) + u(front) * (r(front) - .0008)] + [q * [-1, 1, 1] for q in side[::-1]]
    k.put(node, tone, tube(line, .0042, 3 if k.near else 8, .05 if k.near else .010), tag, share=0 if k.near else 1)
    return r


def console(k, node, at, way, wide=.125, tall=.062, tone="plastic"):
    """A flat display with its hood: the shared picture of instruments, lit."""
    z = unit(np.array(way, float))
    m = aim(z, (0, 1, 0))
    at = np.array(at, float)
    P = lambda x, y, d: at + m @ np.array([x, y, d])
    k.put(node, tone, move(block((wide + .022, tall + .022, .024), .008, 3), at - z * .0125, m), "gauge")
    k.put(node, "gloss", move(block((wide + .008, tall + .008, .003), .001, 1), at + z * .0002, m), "gauge", near=False)
    w, h = wide / 2, tall / 2
    c = [P(w, h, .0025), P(-w, h, .0025), P(-w, -h, .0025), P(w, -h, .0025)]
    c = [c[1], c[0], c[3], c[2]] if (np.cross(c[3] - c[0], c[1] - c[0]) @ z) < 0 else c
    k.put(node, "dash", picture(c, (.02, .02, .98, .98)), "gauge", share=0)
    return P


def lens_bowl(k, node, at, way, r, deep, lamp, glass=True, cell=.36, ring="gloss", tag="headlamp"):
    """A round lamp: bezel, bright bowl, the lamp itself and a clear cover."""
    N = lambda hi, lo: lo if k.near else hi
    n = N(32, 9)
    if ring:
        k.put(node, ring, turned([(r * .99, .001), (r * 1.06, .001), (r * 1.10, -.003), (r * 1.10, -deep), (r * .5, -deep * 1.15), (0, -deep * 1.2)], at, way, n), tag)
    if not k.near:
        p, q, t = turned([(r * .99, 0), (r * .86, -deep * .30), (r * .62, -deep * .62), (r * .36, -deep * .82), (0, -deep * .88)], at, way, n)
        k.put(node, "reflector", (p, -q, t[:, ::-1]), tag, share=.6)
        k.put(node, lamp, turned([(0, -deep * .30), (r * cell * .55, -deep * .33), (r * cell * .9, -deep * .42), (r * cell, -deep * .56), (r * cell, -deep * .86), (0, -deep * .86)], at, way, 22), tag, share=0)
        k.put(node, "graphite", turned([(r * cell, -deep * .50), (r * cell * 1.22, -deep * .50), (r * cell * 1.30, -deep * .58), (r * cell * 1.30, -deep * .80)], at, way, 22), tag)
        if glass:
            k.put(node, "glass_lamp", turned([(0, r * .16), (r * .5, r * .125), (r * .85, r * .045), (r, 0)], at, way, n), tag, share=.6)
    else:
        k.put(node, lamp, turned([(0, r * .05), (r, -.001)], at, way, n), tag, share=0)


def tail_lamp(k, node, at, way, wide, tall, tag="tail"):
    """A lens with a ring of light for the tail and a heart for the brake."""
    m = aim(unit(np.array(way, float)), (0, 1, 0))
    at = np.array(at, float)
    B = lambda w, h, d, r, c, tone, **kw: k.put(node, tone, move(block((w, h, d), r, 2), at + m @ np.array(c, float), m), tag, **kw)
    B(wide + .012, tall + .012, .030, .007, (0, 0, -.012), "gloss")
    B(wide, tall, .004, .0015, (0, 0, .0035), "red", near=False)
    if k.near:
        B(wide, tall * .46, .004, .001, (0, tall * .25, .005), "lamp_tail", share=0)
        B(wide * .8, tall * .46, .004, .001, (0, -tall * .25, .005), "lamp_brake", share=0)
        return
    for x, y, w, h in ((0, tall * .40, wide * .96, tall * .13), (0, -tall * .40, wide * .96, tall * .13), (wide * .455, 0, wide * .05, tall * .66), (-wide * .455, 0, wide * .05, tall * .66)):
        B(w, h, .004, .0012, (x, y, .0055), "lamp_tail", share=0)
    for j in range(5):
        B(wide * .13, tall * .34, .004, .0012, ((j - 2) * wide * .155, 0, .0055), "lamp_brake", share=0)


def plate_set(k, node, at, way, up=(0, 1, 0), tone="plastic"):
    """Plate, its carrier and its lamp above. at: the middle of the plate."""
    z = unit(np.array(way, float))
    m = aim(z, up)
    at = np.array(at, float)
    k.put(node, tone, move(block((.206, .176, .004), .0015, 1), at - z * .003, m), "plate")
    k.put(node, "plate", moto_plate(at, z, up), "plate", share=0)
    k.node("plate_rear", at, node)
    for x in (.055, -.055):
        k.put(node, "steel", turned([(0, .0025), (.004, .002), (.005, 0)], at + m @ np.array([x, .068, 0]), z, 10), "plate", near=False)
    k.put(node, tone, move(block((.050, .014, .030), .004, 2), at + m @ np.array([0, .098, .012]), m), "plate", near=False)
    k.put(node, "lamp_plate", move(block((.034, .004, .014), .001, 1), at + m @ np.array([0, .0900, .016]), m), "plate", share=0)


def pads(k, node, tone, rows, levels=2, thick=.0026, **kw):
    """A panel and its twin on the other side."""
    lv = max(0, levels - (1 if k.near else 0))
    out = kw.pop("out", (1, 0, 0))
    p, n, t = shell(rows, lv, 0 if k.near else thick, mirror=False, out=out)
    k.both(node, tone, (p, n, t), **kw)


def disc_holes(k, node, hub, x, r0, r1, holes=18, sides=56, tone="brake", tag="disc", wave=0):
    """A drilled brake disc: the holes are dark dimples, the ring is flat."""
    if k.near:
        for s in (1, -1):
            a = np.linspace(0, 2 * np.pi, 13)[:-1]
            p = np.concatenate([np.stack([np.full(12, x + s * .0025), r * np.cos(a), r * np.sin(a)], 1) for r in (r0, r1)]) + hub
            i = np.arange(12)
            j = (i + 1) % 12
            t = np.concatenate([np.stack([i, i + 12, j + 12], 1), np.stack([i, j + 12, j], 1)])
            f = np.cross(p[t[0, 1]] - p[t[0, 0]], p[t[0, 2]] - p[t[0, 0]])[0] * s > 0
            k.put(node, tone, (p, np.tile([float(s), 0, 0], (24, 1)), t if f else t[:, ::-1]), tag, share=0)
        return
    k.put(node, tone, move(lathe([(r0, x + .0025), (r1 - .0006, x + .0025), (r1, x + .0019), (r1, x - .0019), (r1 - .0006, x - .0025), (r0, x - .0025), (r0, x + .0025)], sides, 40), hub), tag)
    pts = [(r0 + (r1 - r0) * (.24 + .26 * (j % 3)), 2 * np.pi * j / holes / 1.0 + .12 * (j % 3)) for j in range(holes * 1)] + [(r0 + (r1 - r0) * (.24 + .26 * ((j + 1) % 3)), 2 * np.pi * (j + .5) / holes) for j in range(holes)]
    parts = []
    for r, a in pts:
        c = np.asarray(hub) + [0, r * np.cos(a), r * np.sin(a)]
        for s in (1, -1):
            u = np.linspace(0, 2 * np.pi, 7)[:-1]
            p = np.concatenate([[c + [x + s * .0027, 0, 0]], np.stack([np.full(6, c[0] + x + s * .0027), c[1] + .0032 * np.cos(u), c[2] + .0032 * np.sin(u)], 1)])
            i = np.arange(6)
            t = np.stack([np.zeros(6, int), 1 + i, 1 + (i + 1) % 6], 1)
            parts.append((p, np.tile([float(s), 0, 0], (7, 1)), t if np.cross(p[1] - p[0], p[2] - p[0])[0] * s > 0 else t[:, ::-1]))
    k.put(node, "plastic", join(parts), tag, share=0, colour=(.012, .012, .012))
