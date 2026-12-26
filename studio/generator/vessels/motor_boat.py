"""Pirajuba 12: an open motor yacht of 12 m: helm under a hard top, a small cabin ahead, a bathing platform. y = 0 is the waterline."""
import numpy as np
from vessel import *  # noqa: F403
from vessel_parts import *  # noqa: F403
from vessel import unit

ID, NAME, BRAND, BASE = "pirajuba_12", "Pirajuba 12", "Náutica Saíra", "motor_boat"
GEL = ("gloss_black", (.70, .71, .70))  # smooth gelcoat: the glossy material whose colour is free
SHADE, INK, TEAK, SEAM = ("gloss_black", (.45, .46, .46)), ("gloss_black", (.012, .014, .016)), steel(.30, .165, .075), steel(.020, .018, .016)
BOTTOM, STRIPE, HIDE = steel(.018, .030, .055), ("gloss_black", (.62, .63, .62)), ("leather", (1, 1, 1))
FLOOR, UP, BULK = .42, (0, 1, 0), 1.2
KEEL = [(0, -.62, -5.40), (0, -.66, -2.4), (0, -.64, .8), (0, -.50, 2.9), (0, -.18, 4.2), (0, .38, 5.05), (0, 1.02, 5.55), (0, 1.52, 5.90)]
CHINE = [(1.50, -.13, -5.43), (1.56, -.13, -2.4), (1.46, -.08, .6), (1.14, .06, 2.6), (.74, .32, 4.0), (.36, .72, 4.95), (.10, 1.16, 5.55), (0, 1.52, 5.90)]
SHEER = [(1.70, 1.00, -5.52), (1.86, 1.06, -2.4), (1.85, 1.18, .6), (1.58, 1.33, 2.9), (1.12, 1.46, 4.4), (.62, 1.55, 5.30), (.22, 1.60, 5.80), (0, 1.62, 6.0)]


def line(points, k):
    """k places along a smooth way, by its own length; more of them where it bends ahead."""
    c = curve(points, .03)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    s = np.linspace(0, 1, k) ** .85 * far[-1]
    return np.stack([np.interp(s, far, c[:, a]) for a in range(3)], 1)


_z = curve(SHEER, .02)
hs = lambda z: np.interp(z, _z[:, 2], _z[:, 0])
ys = lambda z: np.interp(z, _z[:, 2], _z[:, 1])
wt = table([-5.6, .9, 1.2, 2.5, 3.8, 4.6, 5.0], [1.52, 1.50, 1.42, 1.22, .80, .32, .05])
ht = table([-5.6, -3.0, -1.0, .2, 1.2, 2.3, 3.4, 4.4, 5.0], [.05, .07, .10, .20, .48, .46, .30, .09, 0])


def deck_y(x, z):
    """Height of the moulded deck: camber, and the trunk of the cabin rising out of it with soft sides."""
    x = np.abs(x)
    s = np.clip((wt(z) - x) / .16 + .5, 0, 1)
    return ys(z) + .015 + .05 * (1 - (x / np.maximum(hs(z), .05)) ** 2) + ht(z) * s * s * (3 - 2 * s)


def deck_part(g):
    """The moulding with the exact slope of its form, so that no seam shows where two sheets of it meet."""
    p, _, t = sheet(g)
    x, z, e = np.abs(p[:, 0]), p[:, 2], .008
    n = unit(np.stack([-(deck_y(x + e, z) - deck_y(np.maximum(x - e, 0), z)) / (2 * e), np.ones(len(p)), -(deck_y(x, np.minimum(z + e, 5.96)) - deck_y(x, z - e)) / (2 * e)], 1))
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return p, n, t if f[:, 1].sum() > 0 else t[:, ::-1]


def shell(v, k):
    keel, chine, sheer = line(KEEL, k), line(CHINE, k), line(SHEER, k)
    inner = chine * [.93, 1, 1] - [0, .012, 0]
    return keel, inner, chine, sheer


def side(t, s, rows):
    """A place on the topside: t from aft (0) to the stem (1), s from the chine (0) to the sheer (1); hollow ahead, a little full aft."""
    keel, inner, chine, sheer = rows
    q = np.linspace(0, 1, len(chine))
    a, b = (np.stack([np.interp(t, q, c[:, i]) for i in range(3)], -1) for c in (chine, sheer))
    p = a + (b - a) * np.asarray(s)[..., None]
    p[..., 0] += np.sin(np.pi * np.asarray(s)) * np.interp(t, [0, .45, .75, 1], [.045, .03, -.05, 0]) * np.minimum(1, b[..., 0] / .5)
    return p


def hull(v):
    n, near = v.node("hull"), v.lod > 0
    k = 28 if near else 44
    rows = keel, inner, chine, sheer = shell(v, k)
    t = np.linspace(0, 1, k)
    def skin2(g, look, axis=0, sign=1):
        part = sheet(g)
        v.both(n, look, part if part[1][:, axis].sum() * sign > 0 else sheet(g, flip=True))
    m = 3 if near else 5
    s = np.linspace(0, 1, m)
    skin2(keel[:, None] + (inner - keel)[:, None] * s[None, :, None] + np.stack([0 * s, -.03 * np.sin(np.pi * s), 0 * s], 1), BOTTOM, 1, -1)
    skin2(np.stack([inner, chine], 1), BOTTOM, 1, -1)
    for a, b, look, r in ((0, .20, BOTTOM, 2), (.20, .245, STRIPE, 2), (.245, 1, PAINT, 6 if near else 10)):
        skin2(side(np.repeat(t[:, None], r, 1), np.repeat(np.linspace(a, b, r)[None], k, 0), rows), look)
    if not near:  # spray rails
        for q in (.42, .70):
            c = keel + (inner - keel) * q - [0, .03 * np.sin(np.pi * q), 0]
            c = c[(c[:, 2] > -5.3) & (c[:, 2] < 4.4)]
            v.both(n, BOTTOM, way(c, .026, 5))
    # transom, with a notch for the way to the platform on port
    e = [q[0] for q in (keel, inner, chine)] + [side(np.array(0.0), np.array(x), rows) for x in (.3, .6, 1.0)] + [(x, float(deck_y(x, -5.5)), 0) for x in (1.60, 1.50, 1.38)]
    f = Frame((0, 0, -5.447), (-1, 0, 0), (0, 1, -.0741))  # it leans as the ends of the shell do
    low = [tuple((keel[0] + (inner[0] - keel[0]) * q)[:2] - [0, .03 * np.sin(np.pi * q)]) for q in np.linspace(0, 1, m)[1:-1]]
    right = low + [(q[0], q[1]) for q in e[1:]]
    top = [(1.36, .94), (-.74, .94), (-.74, FLOOR), (-1.36, FLOOR), (-1.36, .94)]
    v.add(n, PAINT, flat(f, np.array([(0, e[0][1])] + right + top + [(-a, b) for a, b in right[::-1]])))
    low = low + [(q[0], q[1]) for q in (inner[0], chine[0], side(np.array(0.0), np.array(.18), rows))]
    v.add(n, BOTTOM, flat(f, np.array([(0, e[0][1])] + low + [(-a, b) for a, b in low[::-1]]), z=.004))
    v.add(n, STRIPE, flat(f, np.array([low[-1], (low[-1][0] + .006, low[-1][1] + .05), (-low[-1][0] - .006, low[-1][1] + .05), (-low[-1][0], low[-1][1])]), z=.004))
    # rubbing strake with a bright cap, and the toe of the deck
    v.both(n, SHADE, way(sheer - [0, .02, 0] + [.012, 0, 0], .040, 4 if near else 8)), v.both(n, CHROME, way(sheer + [.045, -.02, 0], .016, 3 if near else 6))
    # panes in the topsides, dark and flush
    if True:
        g = lambda a, b, lo, hi, c: (side(np.repeat(np.linspace(a, b, c)[:, None], 2, 1), np.stack([np.linspace(lo[0], lo[1], c), np.linspace(hi[0], hi[1], c)], 1), rows) + [.010 if near else .006, 0, 0])
        skin2(g(.56, .74, (.60, .62), (.80, .80), 6 if near else 8), INK), skin2(g(.765, .80, (.62, .63), (.79, .79), 2 if near else 3), INK)
    if near:
        return rows
    for x, word, high in ((.13, "PIRAJUBA", .15),):
        for sgn in (1, -1):
            c = side(np.array(x), np.array(.62), rows)
            d = side(np.array(x + .02), np.array(.62), rows) - side(np.array(x - .02), np.array(.62), rows)
            u = side(np.array(x), np.array(.72), rows) - side(np.array(x), np.array(.52), rows)
            fr = Frame(c * [sgn, 1, 1], -d * [sgn, 1, 1] * sgn, u * [sgn, 1, 1])
            v.add(n, ("chrome", (.7, .7, .7)), write(fr, word, high, z=.010))
            v.add(n, ("livery", (.74, .75, .74)), sticker(fr, "wave", .20, (-.62, 0), .008))
    for sgn in (1, -1):  # outlets and exhausts
        for x, r in ((1.1, .055), (.86, .055)):
            c = np.array([sgn * x, .22, -5.45])
            v.add(n, CHROME, torus(c, r, .012, (0, 0, -1), 14, 6)), v.add(n, BLACK, flat(Frame(c, (-1, 0, 0), UP), rrect(2 * r, 2 * r, r * .99, 3), z=.006))
    return rows


def below(v):
    for s, tail in ((1, ""), (-1, "_2")):
        at = np.array([s * .72, -.72, -4.62])
        propeller(v, "propeller" + tail, at, .27, 4, pitch=1.1, turn=s)
        v.add("hull", STEEL, tubes([at + [0, 0, .05]], [(s * .72, -.38, -2.6)], .025, 5 if v.lod else 10))
        v.add("hull", BRONZE, leaf([(s * .72, -.40, -4.42), (s * .72, -.40, -4.22), (s * .72, -.70, -4.36), (s * .72, -.70, -4.48)], .04))
        rudder(v, "rudder" + tail, (s * .72, -.6, -5.05), -.98, -.40, .10, .24, .05, BRONZE)
        v.add("hull", BRONZE, tubes([(s * .72, -.42, -5.05)], [(s * .72, -.2, -5.05)], .025, 6))


def deck(v, rows):
    n, near = v.node("deck"), v.lod > 0
    # the foredeck with the trunk, in one moulding
    z = np.linspace(BULK, 5.93, 24 if near else 46)
    u = []
    for q in z:
        w, b = float(wt(q)), float(hs(q)) - .01
        w = min(w, b - .06)
        soft = [w + .09, w + .05, w, w - .05, w - .09] if not near else [w + .08, w - .08]
        c = np.array([b, (b + w + .09) / 2, *soft, *(np.linspace(max(w - .09, 0), 0, 3 if near else 7)[1:])])
        u.append(np.clip(c, 0, b))
    x = np.array(u)
    g = np.stack([x, deck_y(x, z[:, None]), np.repeat(z[:, None], x.shape[1], 1)], 2)
    g[:, 0, 1] = ys(z)
    v.both(n, GEL, deck_part(g))
    # side decks and the coaming round the cockpit
    z = np.linspace(-5.46, BULK, 14 if near else 26)
    b, w = hs(z) - .01, np.minimum(wt(z), hs(z) - .07)
    soft = (.08, -.08) if near else (.09, .05, 0, -.05, -.09)  # the same columns as the foredeck has where the two meet
    x = np.stack([b, (b + w + .09) / 2] + [w + d for d in soft] + [np.minimum(1.36, w + soft[-1])], 1)
    g = np.stack([x, deck_y(x, z[:, None]), np.repeat(z[:, None], x.shape[1], 1)], 2)
    g[:, 0, 1] = ys(z)
    v.both(n, GEL, deck_part(g))
    a = np.stack([g[:, -1], g[:, -1] * [1, 0, 1] + [0, FLOOR - .02, 0]], 1)
    part = sheet(a)
    v.both(n, GEL, part if part[1][:, 0].sum() < 0 else sheet(a, flip=True))
    # cockpit floor and its planks
    v.add(n, TEAK, quads([(-1.36, FLOOR, BULK), (1.36, FLOOR, BULK), (1.36, FLOOR, -5.44), (-1.36, FLOOR, -5.44)]))
    planks(v, n, -1.34, 1.34, -3.55, BULK, FLOOR)
    # the bulkhead with the way down
    f = Frame((0, 0, BULK), (-1, 0, 0), UP)
    q = np.linspace(1.36, -1.36, 9 if near else 19)
    top = [(-a, float(deck_y(a, BULK)) - .012) for a in q]
    hole = rrect(.64, 1.16, .05, 2, (-.30, 1.03))
    v.add(n, GEL, flat(f, np.array([(1.36, FLOOR), *top[::-1], (-1.36, FLOOR)])[::-1], [] if near else [hole]))
    d = v.node("door_cabin", (.30, 1.03, BULK - .03), n)
    v.add(d, INK, flat(f, rrect(.70, 1.22, .05, 1 if near else 2, (-.30, 1.03)), z=.045)), v.add(d, SHADE, side_of(f, rrect(.70, 1.22, .05, 1 if near else 2, (-.30, 1.03)), .02, .045)), v.add(d, SHADE, flat(f, rrect(.70, 1.22, .05, 1, (-.30, 1.03)), z=.02, back=True))
    if not near:
        v.add(d, CHROME, tubes([f.at((-.03, .95), .085)], [f.at((-.03, 1.15), .085)], .011, 6, True)), v.add(d, CHROME, tubes([f.at((-.03, .98), .04), f.at((-.03, 1.12), .04)], [f.at((-.03, .98), .085), f.at((-.03, 1.12), .085)], .008, 5))
        v.add(n, CHROME, f.put(cube((-.95, 1.655, .0), (.38, 1.685, .055))))
        cabin(v, rows)
    v.parts.append(dict(node="door_cabin", moves="slide", axis=[1.0, 0.0, 0.0], open_m=.62, seconds=1.4))
    v.node("enter_door_cabin", (.30, FLOOR, BULK - .65))
    fittings(v, n, near)


def planks(v, n, x0, x1, z0, z1, y):
    if v.lod:
        return
    x = np.arange(x0 + .06, x1, .066)
    v.add(n, SEAM, quads(np.stack([np.stack([x - .0028, 0 * x + y + .002, 0 * x + z1], 1), np.stack([x + .0028, 0 * x + y + .002, 0 * x + z1], 1), np.stack([x + .0028, 0 * x + y + .002, 0 * x + z0], 1), np.stack([x - .0028, 0 * x + y + .002, 0 * x + z0], 1)], 1)))


def inside(y, z, rows):
    """Half the room inside the shell at a height and a station."""
    keel, inner, chine, sheer = rows
    q = np.linspace(0, 1, len(chine))
    best = []
    for s in np.linspace(0, 1, 9):
        c = side(q, np.full(len(q), s), rows)
        best.append((np.interp(z, c[:, 2], c[:, 1]), np.interp(z, c[:, 2], c[:, 0])))
    low = [np.interp(z, keel[:, 2], keel[:, a]) for a in (1, 0)]
    best = np.array([low] + best)
    return float(np.interp(y, best[:, 0], best[:, 1]))


def cabin(v, rows):
    """The small cabin ahead: steps, two berths, cushions, lamps."""
    from forms import box
    n, y0, seat = "deck", -.10, .34
    lining, wood = steel(.62, .60, .55), steel(.26, .14, .065)
    z = np.linspace(BULK, 3.2, 6)
    w = np.array([min(.56, inside(y0 - .03, q, rows) - .06) for q in z])
    v.add(n, wood, quads(np.stack([np.stack([-w[:-1], 0 * w[1:] + y0, z[1:]], 1) * [1, 1, 1], np.stack([w[:-1], 0 * w[1:] + y0, z[1:]], 1), np.stack([w[:-1], 0 * w[1:] + y0, z[:-1]], 1), np.stack([-w[:-1], 0 * w[1:] + y0, z[:-1]], 1)], 1)))
    for s in (1, -1):  # fronts of the berths
        g = np.stack([np.stack([s * w, 0 * w + y0, z], 1), np.stack([s * w, 0 * w + seat - .06, z], 1)], 1)
        part = sheet(g)
        v.add(n, wood, part if (part[1][:, 0] * s).sum() < 0 else sheet(g, flip=True))
    for i in range(2):
        v.add(n, TEAK, cube((.02, y0 + .18 * (2 - i) - .03, BULK + .02 + .24 * i), (.54, y0 + .18 * (2 - i), BULK + .26 + .24 * i)))
    z = np.linspace(BULK + .01, 4.7, 14)
    foot, high = np.array([inside(seat - .06, q, rows) - .05 for q in z]).clip(0), np.array([inside(ys(q) - .16, q, rows) - .06 for q in z]).clip(0)
    crown = (np.minimum(wt(z), hs(z) - .07) - .15).clip(.02)
    roof_ = deck_y(0, z) - .09
    for s in (1, -1):  # lining: up the side, in under the side deck, up the trunk
        g = np.stack([np.stack([s * a, y, z], 1) for a, y in ((foot, 0 * z + seat - .06), (high, ys(z) - .16), (np.minimum(crown, high), ys(z) - .08), (np.minimum(crown, high), np.maximum(roof_, ys(z) - .07)))], 1)
        part = sheet(g, sharp=40)
        v.add(n, lining, part if (part[1][:, 0] * s).sum() < 0 else sheet(g, flip=True, sharp=40))
    crown = np.minimum(crown, high)
    g = np.stack([np.stack([-crown, roof_, z], 1), np.stack([crown, roof_, z], 1)], 1)
    part = sheet(g)
    v.add(n, steel(.70, .69, .66), part if part[1][:, 1].sum() < 0 else sheet(g, flip=True))
    aisle = np.interp(z, [BULK, 3.2, 3.201], [float(w[0]), float(w[-1]), 0])
    for s in (1, -1):  # what the cushions lie on
        g = np.stack([np.stack([s * np.minimum(aisle, foot), 0 * z + seat - .06, z], 1), np.stack([s * foot, 0 * z + seat - .06, z], 1)], 1)
        part = sheet(g)
        v.add(n, wood, part if part[1][:, 1].sum() > 0 else sheet(g, flip=True))
    v.add(n, wood, quads([(w[-1], y0, 3.2), (-w[-1], y0, 3.2), (-w[-1], seat - .06, 3.2), (w[-1], seat - .06, 3.2)]))
    q = [(max(inside(h, 4.68, rows) - .03, 0), h) for h in np.linspace(.27, float(ys(4.68)) - .10, 6)] + [(float(crown[-1]) + .10, float(roof_[-1]) + .03)]
    v.add(n, lining, flat(Frame((0, 0, 4.68), (-1, 0, 0), UP), np.array(q + [(-x, h) for x, h in q[::-1]])))
    for s in (1, -1):
        for i in range(3):
            c = 1.95 + .70 * i
            out = min(inside(seat - .05, c + .34, rows), inside(seat - .05, c - .34, rows)) - .06
            low = float(np.interp(c, np.linspace(BULK, 3.2, 6), w)) if i < 2 else .02
            if out - low > .1:
                v.add(n, HIDE, move(box((out - low, .12, .68), .04, 1), (s * (out + low) / 2, seat, c)))
        v.add(n, ("fabric", (1, 1, 1)), move(box((.34, .26, .10), .04, 1), (s * .24, seat + .20, 3.92)))
        v.add(n, CEILING, block((s * .45, float(deck_y(0, 2.2)) - .105, 2.2), (.16, .02, .16)))


def fittings(v, n, near):
    # foredeck: hatch, rail, anchor, cleats, sun mattress
    from forms import box
    h = float(deck_y(0, 3.35))
    dz = .22
    slope = float(deck_y(0, 3.35 + dz) - deck_y(0, 3.35 - dz)) / (2 * dz)
    m = v.node("hatch_deck", (0, float(deck_y(0, 3.66)) + .02, 3.66), n)
    f = Frame((0, h + .012, 3.35), (-1, 0, 0), (0, slope, 1))
    v.add(m, SHADE, between(f, rrect(.44, .44, .07, 1 if near else 3), rrect(.56, .56, .10, 1 if near else 3), .035, .02)), v.add(m, SHADE, side_of(f, rrect(.56, .56, .10, 1 if near else 3), -.02, .02)), v.add(m, INK, flat(f, rrect(.44, .44, .07, 1 if near else 3), z=.034)), v.add(m, SHADE, flat(f, rrect(.56, .56, .10, 1), z=-.0, back=True))
    v.parts.append(dict(node="hatch_deck", moves="hinge", axis=[-1.0, 0.0, 0.0], open_deg=60, seconds=1.5))
    for s in (1, -1):
        for i in range(2):  # sun mattress on the trunk
            z = 2.28 + .46 * i
            k = float(deck_y(.55, z + .1) - deck_y(.55, z - .1)) / .2
            p, nn, t = (box((.98, .07, .44), .03, 1) if not near else block((0, 0, 0), (.98, .07, .44)))
            r = spin("x", -np.degrees(np.arctan(k)))
            v.add(n, HIDE, (p @ r.T + [s * .52, float(deck_y(.55, z)) + .045, z - .15], nn @ r.T, t))
    z = np.concatenate([np.linspace(1.7, 5.2, 5 if near else 9), [5.62, 5.86]])
    x = np.maximum(hs(z) - .07, .0)
    x[-1] = .10
    feet = np.stack([x, ys(z) + .02, z], 1)
    up = feet + np.stack([-.03 + 0 * z, np.interp(z, [1.7, 2.6, 6], [.12, .56, .62]), 0 * z + .02], 1)
    rail = np.concatenate([[feet[0] + [0, 0, -.45]], up, (up * [-1, 1, 1])[::-1], [(feet[0] + [0, 0, -.45]) * [-1, 1, 1]]])
    v.add(n, CHROME, way(rail, .0145, 3 if near else 8))
    v.both(n, CHROME, tubes(feet[1:], up[1:], .0115, 3 if near else 6))
    if not near:
        mid = (feet + up) / 2
        v.add(n, CHROME, way(np.concatenate([mid[1:], (mid[1:] * [-1, 1, 1])[::-1]]), .006, 5))
        v.both(n, CHROME, tubes(feet[1:] - [0, .02, 0], feet[1:] + [0, .008, 0], .028, 8, True))
    # anchor on its roller
    v.add(n, CHROME, cube((-.06, 1.60, 5.55), (.06, 1.645, 6.22))), v.add(n, CHROME, leaf([(-.055, 1.64, 5.95), (-.055, 1.64, 6.22), (-.055, 1.74, 6.22), (-.055, 1.70, 5.95)])), v.add(n, CHROME, leaf([(.055, 1.64, 5.95), (.055, 1.64, 6.22), (.055, 1.74, 6.22), (.055, 1.70, 5.95)]))
    v.add(n, STEEL, cube((-.018, 1.66, 5.45), (.018, 1.70, 6.24)))
    p = np.array([(0, 1.68, 6.30), (.19, 1.42, 6.10), (0, 1.40, 5.98), (-.19, 1.42, 6.10)])
    v.add(n, STEEL, leaf(p[[0, 1, 2, 2]], .02)), v.add(n, STEEL, leaf(p[[0, 2, 3, 3]], .02))
    if not near:
        v.add(n, CHROME, tubes([(0, 1.66, 5.18)], [(0, 1.78, 5.18)], .06, 12, True)), v.add(n, CHROME, tubes([(-.10, 1.72, 5.18)], [(.10, 1.72, 5.18)], .035, 10, True))
    for z in (5.0, 1.0, -4.9):  # cleats
        x, y = float(hs(z)) - .13, float(deck_y(hs(z) - .13, z))
        for s in (1, -1):
            c = np.array([s * x, y, z])
            v.add(n, CHROME, tubes([c + [0, .055, -.13]], [c + [0, .055, .13]], .013, 4 if near else 8, True))
            if not near:
                v.add(n, CHROME, tubes([c + [0, -.01, -.045], c + [0, -.01, .045]], [c + [0, .055, -.045], c + [0, .055, .045]], .012, 6))
    # aft: engine cover with sun bed, gate and platform
    z0, z1 = -5.42, -3.62
    v.add(n, GEL, cube((-1.36, FLOOR, z0), (.72, .94, z1), "-y -x"))
    soft = (lambda size, r=.05: box(size, r, 2)) if not near else (lambda size, r=0: block((0, 0, 0), size, "-y"))
    for i in range(2):
        v.add(n, HIDE, move(soft((1.00, .11, 1.62)), (-.82 + 1.03 * i - .0, .995, -4.55)))
    v.add(n, GEL, cube((1.36, .0, -5.44), (.72, FLOOR - .001, -5.40), "+y"))
    v.add(n, GEL, cube((-1.62, .20, -6.42), (1.62, .30, -5.45)))
    v.add(n, TEAK, quads([(-1.52, .305, -5.50), (1.52, .305, -5.50), (1.52, .305, -6.34), (-1.52, .305, -6.34)])), planks(v, n, -1.50, 1.50, -6.33, -5.51, .305)
    v.add(n, RUBBER, way([(-1.62, .25, -5.5), (-1.62, .25, -6.36), (-1.56, .25, -6.42), (1.56, .25, -6.42), (1.62, .25, -6.36), (1.62, .25, -5.5)], .035, 4 if near else 7))
    g = v.node("door_transom", (1.33, FLOOR + .02, -5.30), n)
    v.add(g, GEL, cube((.76, FLOOR + .04, -5.325), (1.32, .92, -5.275))), v.add(g, CHROME, tubes([(.82, .965, -5.30)], [(1.28, .965, -5.30)], .014, 4 if near else 8, True)), v.add(g, CHROME, tubes([(.82, .90, -5.30), (1.28, .90, -5.30)], [(.82, .965, -5.30), (1.28, .965, -5.30)], .010, 4 if near else 6))
    v.parts.append(dict(node="door_transom", moves="hinge", axis=[0.0, 1.0, 0.0], open_deg=-95, seconds=1.2))
    v.node("enter_door_transom", (1.04, .305, -5.85))
    if not near:  # bathing ladder, shower, stern eyes
        v.add(n, CHROME, way([(1.30, .31, -6.18), (1.30, .85, -6.10), (1.30, .85, -5.75), (1.30, .31, -5.68)], .014, 7))
        for x in (.86, 1.16):
            v.node("fenders"), v.add("fenders", CHROME, way([(x, .31, -6.30), (x, .33, -6.47), (x, .10, -6.50), (x, -.55, -6.50)], .014, 7))
        v.add("fenders", CHROME, tubes([(.86, y, -6.50) for y in (-.5, -.22, .06)], [(1.16, y, -6.50) for y in (-.5, -.22, .06)], .016, 6))
        for s in (1, -1):  # fenders at the quarter
            c = np.array([s * (float(hs(-1.0)) + .10), .56, -1.0])
            p, nn, t = lathe([(0, .33), (.06, .31), (.115, .22), (.12, .1), (.12, -.1), (.115, -.22), (.06, -.31), (0, -.33)], 14)
            v.node("fenders"), v.add("fenders", steel(.70, .70, .69), (np.stack([p[:, 1], p[:, 0], -p[:, 2]], 1) + c, np.stack([nn[:, 1], nn[:, 0], -nn[:, 2]], 1), t)), v.add("fenders", ROPE, tubes([c + [0, .33, 0]], [(s * 1.80, 1.14, -1.0)], .008, 5))
    v.node("enter_platform", (0, .305, -5.95))


def helm(v):
    from forms import box
    n, near = v.node("helm"), v.lod > 0
    # the pod with the instruments, on starboard
    x0, x1 = -1.36, -.10
    sec = [(BULK, FLOOR), (.86, FLOOR), (.80, 1.02), (.66, 1.12), (.70, 1.17), (1.02, 1.42), (BULK, 1.46)]
    g = np.array([[(x, y, z) for z, y in sec] for x in (x0, x1)])
    part = sheet(g, sharp=20)
    v.add(n, GEL, part if part[1][:, 2].sum() < 0 else sheet(g, flip=True, sharp=20))
    f = Frame((x1, 0, 0), (0, 0, -1), UP)
    v.add(n, GEL, flat(f, np.array([(-z, y) for z, y in sec])))
    a, b = np.array([(x0 + x1) / 2, 1.17, .70]), np.array([(x0 + x1) / 2, 1.42, 1.02])
    f = Frame((a + b) / 2, (-1, 0, 0), b - a)
    v.add(n, INK, flat(f, rrect(1.16, .36, .05, 1 if near else 3), z=.006))
    v.add(n, ("screen", (1, 1, 1)), display(f, .40, .25, (-.32, .02), .011, CHART)), v.add(n, ("screen", (1, 1, 1)), display(f, .40, .25, (.14, .02), .011, CARD))
    c = np.array([-.86, 1.09, .60])  # the wheel
    ax = unit(np.array([0, .42, -.91]))
    w = v.node("steering_wheel", c, n)
    v.add(w, DARK, torus(c, .185, .016, ax, 9 if near else 26, 3 if near else 8))
    side_, up_ = np.array([1.0, 0, 0]), np.cross(ax, [1.0, 0, 0])
    if up_[1] < 0:
        up_ = -up_
    v.add(w, STEEL, tubes([c - ax * .03] * 3, [c + up_ * .18, c + (side_ * .87 - up_ * .5) * .18, c + (-side_ * .87 - up_ * .5) * .18], .010, 3 if near else 6))
    v.add(w, CHROME, tubes([c - ax * .05], [c - ax * .015], .035, 6 if near else 12, True)), v.add(n, DARK, tubes([c - ax * .16], [c - ax * .04], .035, 6 if near else 12))
    v.parts.append(dict(node="steering_wheel", moves="steer", axis=[round(float(q), 4) + 0.0 for q in ax], ratio=4.0))
    v.node("grip_l", c + side_ * .185, w), v.node("grip_r", c - side_ * .185, w)
    if not near:
        for i, x in enumerate((-.50, -.44)):  # throttles, switches
            p = np.array([x, 1.17, .72])
            v.add(n, CHROME, tubes([p], [p + [0, .15, -.05]], .009, 6)), v.add(n, INK, ball(p + [0, .16, -.053], .024, 10, 6))
        for i in range(8):
            q = f.at((.42 + .035 * (i % 4), .06 - .07 * (i // 4)), .008)
            v.add(n, (STEEL, steel(.5, .02, .015))[i == 3], tubes([q], [q + f.n * .012], .010, 6, True))
        v.add(n, INK, ball((-.86, 1.475, 1.10), (.075, .05, .075), 12, 5, 0, 90))  # compass
    y = FLOOR + .50
    for x in (-.86, -.30):  # a double helm seat on a cast pedestal
        soft = (lambda size, r=.05: box(size, r, 2)) if not near else (lambda size, r=0: block((0, 0, 0), size))
        v.add(n, HIDE, move(soft((.54, .14, .50)), (x, y - .10, .22)))
        r = spin("x", -9)
        for size, at in (((.52, .58, .11), (0, .27, -.10)), ((.40, .17, .10), (0, .66, -.17))):
            p, nn, t = soft(size)
            v.add(n, HIDE, (p @ r.T + np.array([x, y, 0]) + at, nn @ r.T, t))
    v.add(n, GEL, cube((-1.08, FLOOR, -.05), (-.08, y - .165, .36), "-y"))
    v.node("seat_driver", (-.86, y, .17)), v.node("seat_front", (-.30, y, .17)), v.node("enter_front", (.45, FLOOR, .15))
    v.node("enter_driver", (.30, FLOOR, -.35))
    # sofa: along port and across the stern, with a table
    soft = (lambda size, r=.05: box(size, r, 2)) if not near else (lambda size, r=0: block((0, 0, 0), size, "-y"))
    v.add(n, GEL, cube((.78, FLOOR, -2.75), (1.36, .74, -.35), "-y +x")), v.add(n, GEL, cube((-1.36, FLOOR, -3.62), (.72, .74, -3.0), "-y -z -x"))
    for i in range(3):
        z = -.76 - .79 * i
        v.add(n, HIDE, move(soft((.60, .13, .77)), (1.05, .80, z))), v.add(n, HIDE, move(soft((.12, .40, .77)), (1.31, 1.04, z)))
    for i in range(3):
        x = -1.01 + .69 * i
        v.add(n, HIDE, move(soft((.67, .13, .62)), (x, .80, -3.30))), v.add(n, HIDE, move(soft((.67, .36, .12)), (x, 1.04, -3.60)))
    k = 0
    for i in range(3):
        k += 1
        v.node(f"seat_{k:02d}", (-1.01 + .69 * i, FLOOR + .54, -3.26))
    for i in range(2):
        k += 1
        v.node(f"seat_{k:02d}", (1.02, FLOOR + .54, -.80 - .8 * i), turned=-90)
    t = np.array([.05, FLOOR + .70, -2.15])
    f = Frame(t, (1, 0, 0), (0, 0, -1))
    top = rrect(1.05, .72, .12, 1 if near else 5)
    v.add(n, TEAK, flat(f, top, z=.02)), v.add(n, TEAK, side_of(f, top, -.02, .02)), v.add(n, TEAK, flat(f, top, z=-.02, back=True)), v.add(n, CHROME, tubes([t - [0, .70, 0]], [t], .04, 5 if near else 12)), v.add(n, CHROME, tubes([t - [0, .70, 0]], [t - [0, .68, 0]], .15, 6 if near else 16, True))
    # a small galley opposite, behind the helm
    v.add(n, GEL, cube((-1.36, FLOOR, -1.75), (-.78, 1.18, -.42), "-y -x")), v.add(n, INK, quads([(-1.34, 1.184, -.46), (-.80, 1.184, -.46), (-.80, 1.184, -1.72), (-1.34, 1.184, -1.72)]))
    if not near:
        v.add(n, STEEL, torus((-1.06, 1.19, -.85), .15, .010, UP, 18, 5)), v.add(n, IRON, tubes([(-1.06, 1.186, -.85)], [(-1.06, 1.188, -.85)], .145, 18, True)), v.add(n, CHROME, way([(-1.27, 1.18, -.85), (-1.27, 1.36, -.85), (-1.14, 1.40, -.85), (-1.10, 1.36, -.85)], .010, 7))
        g = Frame((-.78, .80, -1.08), (0, 0, -1), UP)
        for q in (-.32, .32):
            v.add(n, SHADE, flat(g, rrect(.56, .60, .03, 1, (q, 0)), z=.006)), v.add(n, CHROME, tubes([g.at((q - .1, .22), .02)], [g.at((q + .1, .22), .02)], .007, 6, True))


def screen_(v):
    """The windscreen, the hard top on its frame, scanner and lamps."""
    n, near = v.node("top"), v.lod > 0
    v.node("mast")
    k = 17 if near else 33
    base = curve([(1.44, 0, -.55), (1.43, 0, .25), (1.30, 0, 1.15), (.98, 0, 1.78), (.50, 0, 2.06), (0, 0, 2.14)], .02)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))])
    s = np.linspace(0, far[-1], (k + 1) // 2)
    b = np.stack([np.interp(s, far, base[:, i]) for i in range(3)], 1)
    b[:, 1] = deck_y(b[:, 0], b[:, 2]) + .01
    rise = np.interp(s / far[-1], [0, .12, .4, 1], [.10, .34, .62, .66])
    t = b + np.stack([-.10 * rise / .66, rise, -np.interp(s / far[-1], [0, .4, 1], [.03, .30, .62]) * rise / .66], 1)
    full = lambda c: np.concatenate([c, (c[:-1] * [-1, 1, 1])[::-1]])
    B, T = full(b), full(t)
    g = np.stack([B, T], 1)
    part = sheet(g)
    out = part if (part[1] * (part[0] - [0, 1.5, 0]) * [1, 0, 1]).sum() > 0 else sheet(g, flip=True)
    v.add(n, PANE, out)
    v.add(n, CHROME, way(T, .018, 3 if near else 8)), v.add(n, INK, way(B, .020, 3 if near else 6)), v.add(n, CHROME, tubes([B[0]], [T[0]], .018, 6)), v.add(n, CHROME, tubes([B[-1]], [T[-1]], .018, 6))
    m = len(b)
    for i in (int(m * .62), int(m * .30)):
        v.both(n, CHROME, tubes([b[i]], [t[i]], .015, 4 if near else 7))
    if not near:
        for sgn, name in ((1, "wiper_l"), (-1, "wiper_r")):
            i = m - 3
            p, q = b[i] * [sgn, 1, 1], (b[i - 2] + (t[i - 2] - b[i - 2]) * .82) * [sgn, 1, 1]
            o = unit(np.cross(t[i] - b[i], np.array([1.0, 0, 0])))
            o = o if o[2] > 0 else -o
            wiper(v, name, p + o * .025, q + o * .025, o, n)
            v.parts.append(dict(node=name, moves="hinge", axis=[round(float(e), 4) + 0.0 for e in o], open_deg=-62.0 * sgn, seconds=.8, only="close"))
    # hard top: a thin moulded wing
    y, z0, z1, w = 2.74, -2.75, 1.15, 1.42
    q = rrect(2 * w, z1 - z0, .42, 2 if near else 7)
    c = (z0 + z1) / 2
    e = q * [.955, .97]
    camber = lambda r, h: np.stack([r[:, 0], y + h - .05 * (r[:, 0] / w) ** 2 - .035 * ((r[:, 1]) / 1.95) ** 2, r[:, 1] + c], 1)
    levels = [camber(e, -.045), camber(q, -.005), camber(q, .02), camber(e, .055)]
    for lo, hi in zip(levels[:-1], levels[1:]):
        g = np.stack([np.concatenate([lo, lo[:1]]), np.concatenate([hi, hi[:1]])], 1)
        part = sheet(g)
        mid = np.array([0, y, c])
        v.add(n, GEL, part if (part[1] * (part[0] - mid)).sum() > 0 else sheet(g, flip=True))
    f = Frame((0, 0, c), (1, 0, 0), (0, 0, -1))
    inner = np.stack([e[:, 0], -e[:, 1]], 1)
    for h, back, look in ((.055, False, GEL), (-.045, True, SHADE)):
        rows_ = 3 if near else 7
        g = np.stack([camber(e * [1, 1] * np.array([r, r]), h) for r in np.linspace(0, 1, rows_)])
        g = np.concatenate([g, g[:, :1]], 1)
        part = sheet(g)
        v.add(n, look, part if (part[1][:, 1].sum() < 0) == back else sheet(g, flip=True))
    del inner, f
    if not near:
        v.add(n, INK, flat(Frame((0, y + .062, -.35), (1, 0, 0), (0, 0, -1)), rrect(1.25, 1.1, .12, 4)))
    for z in (-1.9, -.4):
        for x in (-.6, .6):
            v.add(n, CEILING, tubes([(x, y - .055, z)], [(x, y - .048, z)], .05, 5 if near else 12, True))
    for s in (1, -1):  # frame: raked arch behind, struts ahead
        a = np.array([s * 1.47, float(deck_y(1.47, -2.9)), -2.95])
        v.add(n, GEL, leaf([a + [0, -.02, -.20], a + [0, -.02, .20], (s * 1.22, y - .03, -1.62), (s * 1.22, y - .03, -2.12)], .075))
        ridge = [(a + [0, -.02, -.20], (s * 1.22, y - .03, -2.12)), (a + [0, -.02, .20], (s * 1.22, y - .03, -1.62))]
        v.add(n, GEL, tubes([np.array(q[0]) for q in ridge], [np.array(q[1]) for q in ridge], .037, 4 if near else 8))
        i = int(m * .42)
        v.add(n, CHROME, way([t[i] * [s, 1, 1], (s * 1.18, y - .02, .62)], .020, 4 if near else 8)), v.add(n, CHROME, way([t[int(m * .62)] * [s, 1, 1], (s * 1.05, y - .02, .85)], .016, 4 if near else 8))
        nav_lamp(v, "mast", (s * 1.44, y - .02 + .05, .35), (s, 0, .35), RED_SIDE if s > 0 else GREEN_SIDE, .42, CHROME)
        if not near:
            v.add("mast", WHITE, tubes([(s * .95, y + .03, -2.3)], [(s * .98, y + 2.0, -2.9)], .009, 5))
            flood(v, "mast", (s * .55, y + .11, 1.02), (0, -.15, 1), size=.45)
            flood(v, n, (s * .8, y - .01, -2.66), (0, -.9, -1), size=.42)
        v.node("light_low_" + ("l" if s > 0 else "r"), (s * .55, y + .11, 1.05))
    v.add("mast", WHITE, cube((-.16, y + .03, -1.72), (.16, y + .16, -1.32), "-y"))
    radar(v, "radar", (0, y + .46, -1.52), "mast", 1.15)
    v.add("mast", GEL, tubes([(0, y + .0, -2.35)], [(0, y + .75, -2.50)], .018, 5 if near else 9)), nav_lamp(v, "mast", (0, y + .80, -2.51), (0, 0, 0), WHITE_LAMP, .45, CHROME)
    v.add("mast", WHITE, ball((-.62, y + .14, -2.05), (.17, .13, .17), 6 if near else 14, 3 if near else 7, -40, 90))
    nav_lamp(v, "deck", (-1.52, 1.12, -5.42), (0, 0, -1), WHITE_LAMP, .42, CHROME)
    if not near:
        horn = lathe([(.01, .22), (.02, .15), (.03, .08), (.055, 0), (.045, .0), (.012, .08)], 14)
        v.add("mast", CHROME, (np.stack([horn[0][:, 1], horn[0][:, 2], -horn[0][:, 0]], 1) + [.0, y + .10, 1.12], np.stack([horn[1][:, 1], horn[1][:, 2], -horn[1][:, 0]], 1), horn[2][:, ::-1]))


def build(lod):
    v = Vessel(lod)
    rows = hull(v)
    below(v), deck(v, rows), helm(v), screen_(v)
    for s, c in ((1, "l"), (-1, "r")):
        for z, name in ((5.0, "fore"), (1.0, "spring"), (-4.9, "aft")):
            v.node(f"mooring_{name}_{c}", (s * (float(hs(z)) - .13), float(deck_y(hs(z) - .13, z)) + .055, z))
    return v


OUTSIDE = ("mast", "radar", "fenders")


def entry(out, made):
    (lo, hi), whole = made["box"], made["whole"]
    keep = [n for n in made["points"] if n.startswith(("seat_", "enter_", "mooring_", "light_", "grip_"))]
    L = [round(float(hi[k] - lo[k]), 3) for k in range(3)]
    entry_file(out + "entry.json", id=ID, base=BASE, name=NAME, brand=BRAND, length_m=L[2], width_m=L[0], height_m=round(whole[1][1], 2), waterline_y=0, draught_m=round(-lo[1], 2),
               size=dict(length_m=L[2], width_m=L[0], height_m=round(hi[1], 3), lowest_m=round(lo[1], 3), middle_z_m=round((hi[2] + lo[2]) / 2, 3), outside=list(OUTSIDE)),
               levels_m=dict(close=18, near=95, medium=260, far=525, distant=1200), parts=made["parts"], points=sorted(keep), navigation=NAVIGATION,
               paints=[dict(name=a, color=c, flake=f) for a, c, f in (("Night blue", [.010, .026, .070], .15), ("Shell white", [.70, .71, .70], 0.0), ("Coral red", [.38, .022, .018], .1), ("Sea green", [.030, .16, .15], .1), ("Graphite", [.050, .054, .060], .3), ("Sand", [.46, .39, .28], .1))],
               rims=[], interiors=[dict(name="Ivory", leather=[.56, .53, .46], fabric=[.06, .12, .20], thread=[.30, .28, .24]), dict(name="Ice", leather=[.60, .61, .60], fabric=[.05, .07, .10], thread=[.10, .16, .24]), dict(name="Tobacco", leather=[.23, .115, .055], fabric=[.40, .36, .28], thread=[.5, .4, .3]), dict(name="Storm", leather=[.085, .090, .10], fabric=[.35, .35, .33], thread=[.4, .4, .4])], liveries=[],
               licences=[dict(what="vessel models (container ship, ferry, motor boat)", source="made for this delivery by studio/generator/vessel*.py and vessels/", licence="owned by the client", holder="the client"),
                         dict(what="names on the hulls: outlines of the letters of Inter", source="https://github.com/rsms/inter", licence="SIL OFL 1.1 (use in models is free)", holder="The Inter Project Authors")])


NAVIGATION = {"lamp_position": "all-round lamp over the hard top, stern lamp: steady white; the starboard side lamp has a green lens and glows in the colour of its lens", "lamp_tail": "port side lamp: steady red", "lamp_low": "search lamps on the hard top, cockpit flood lamps", "lamp_cabin": "cabin and hard top lamps", "under way": "TAIL"}


def fleet(out):
    for f_, name, most in ((medium, "medium", 2000), (far, "far", 300), (distant, "distant", 60)):
        f = Few()
        f_(f)
        f.save(out + name + ".glb", most)


WIDER = 3.89 / 3.77  # the far levels are as wide as the shell with its strake


def shell_few(f, k, fine):
    rows = keel, inner, chine, sheer = shell(None, k)
    t = np.linspace(0, 1, k)
    def two(g, tint, tag, axis=0, sign=1):
        p = sheet(g)
        f.both(p if p[1][:, axis].sum() * sign > 0 else sheet(g, flip=True), tint, tag)
    two(np.stack([keel, chine], 1), BOTTOM[1], 0, 1, -1)
    for a, b, tint, tag in (((0, .22, BOTTOM[1], 0), (.22, .6, (1, 1, 1), 1), (.6, 1, (1, 1, 1), 1)) if fine else ((0, 1, (1, 1, 1), 1),)):
        two(side(np.repeat(t[:, None], 2, 1), np.repeat(np.array([[a, b]]), k, 0), rows) * [WIDER, 1, 1], tint, tag)
    e = [q[0] for q in (keel, chine, sheer)]
    left = [(-q[0] * WIDER, q[1]) for q in e]
    f.add(flat(Frame((0, 0, -5.45), (-1, 0, 0), UP), np.array([left[0]] + [(-a, b) for a, b in left[1:]] + left[1:][::-1])), (1, 1, 1), 1)
    return rows


def deck_few(f, k, across):
    z = np.linspace(BULK, 5.93, k)
    x = np.stack([hs(z) - .01, *[np.minimum(wt(z), hs(z) - .06).clip(0) + d for d in ((.08, -.08) if across > 2 else (-.05,))], 0 * z], 1).clip(0)
    g = np.stack([x, deck_y(x, z[:, None]), np.repeat(z[:, None], x.shape[1], 1)], 2)
    g[:, 0, 1] = ys(z)
    p = sheet(g)
    f.both(p if p[1][:, 1].sum() > 0 else sheet(g, flip=True), GEL[1])
    z = np.linspace(-5.5, BULK, max(k // 2, 2))
    x = np.stack([hs(z) - .01, 0 * z + 1.40], 1)
    g = np.stack([x, np.stack([ys(z), deck_y(0 * z + 1.42, z)], 1), np.repeat(z[:, None], 2, 1)], 2)
    p = sheet(g)
    f.both(p if p[1][:, 1].sum() > 0 else sheet(g, flip=True), GEL[1])
    a = g[:, -1]
    q = np.stack([a[:-1], a[1:], a[1:] * [1, 0, 1] + [0, FLOOR, 0], a[:-1] * [1, 0, 1] + [0, FLOOR, 0]], 1)
    p = quads(q)
    f.both(p if p[1][:, 0].sum() < 0 else quads(q[:, ::-1]), GEL[1])
    f.add(quads([(-1.4, FLOOR, BULK), (1.4, FLOOR, BULK), (1.4, FLOOR, -5.5), (-1.4, FLOOR, -5.5)]), TEAK[1])
    f.add(quads([(1.4, FLOOR, BULK), (-1.4, FLOOR, BULK), (-1.4, float(deck_y(0, BULK)), BULK), (1.4, float(deck_y(0, BULK)), BULK)]), GEL[1])


def glass_few(f, k):
    base = np.array([(1.44, 0, -.55), (1.30, 0, 1.15), (.98, 0, 1.78), (.50, 0, 2.06), (0, 0, 2.14)])
    base = base if k > 3 else base[[0, 1, 4]]
    base[:, 1] = deck_y(base[:, 0], base[:, 2])
    rise = np.linspace(.2, .66, len(base)) if k > 3 else np.array([.15, .55, .66])
    top = base + np.stack([-.10 * rise / .66, rise, -np.linspace(.03, .62, len(base))], 1)
    q = np.stack([base, top], 1)
    p = sheet(q)
    p = p if p[1][:, 2].sum() > 0 else sheet(q, flip=True)
    f.both(p, SEEN, 4), f.both((p[0], -p[1], p[2][:, ::-1]), SEEN, 4)
    f.add(cube((-1.4, 2.70, -2.75), (1.4, 2.79, 1.15)), GEL[1])


def medium(f):
    rows = shell_few(f, 14, True)
    deck_few(f, 12, 4), glass_few(f, 5)
    for lo, hi, a, b in ((.60, .80, .56, .74), (.63, .79, .765, .80)):
        t = np.linspace(a, b, 4)
        p = sheet(side(np.repeat(t[:, None], 2, 1), np.repeat(np.array([[lo, hi]]), 4, 0), rows) * [WIDER, 1, 1] + [.045, 0, 0])
        f.both(p if p[1][:, 0].sum() > 0 else (p[0], -p[1], p[2][:, ::-1]), SEEN, 4)
    f.add(cube((-1.62, .20, -6.45), (1.62, .30, -5.45)), GEL[1]), f.add(quads([(-1.52, .305, -5.50), (1.52, .305, -5.50), (1.52, .305, -6.34), (-1.52, .305, -6.34)]), TEAK[1])
    hide = (.50, .48, .43)
    f.add(cube((-1.36, FLOOR, -5.42), (.72, .94, -3.62), "-y"), GEL[1]), f.add(cube((-1.3, .94, -5.3), (.68, 1.04, -3.75), "-y"), hide)
    f.add(cube((-1.36, FLOOR, -3.62), (.72, .86, -3.0), "-y -z"), hide), f.add(cube((-1.36, .86, -3.66), (.72, 1.22, -3.5), "-y"), hide), f.add(cube((.76, FLOOR, -2.75), (1.38, .86, -.35), "-y +x"), hide)
    f.add(cube((-1.38, FLOOR, -1.75), (-.78, 1.18, -.42), "-y -x"), GEL[1]), f.add(cube((-1.38, FLOOR, .72), (-.10, 1.40, BULK), "-y -x +z"), GEL[1]), f.add(quads([(-.2, 1.2, .715), (-1.25, 1.2, .715), (-1.25, 1.41, .9), (-.2, 1.41, .9)][::1]), (.02, .05, .09))
    for x in (-.86, -.30):
        f.add(cube((x - .26, .72, -.03), (x + .26, .89, .45), "-y"), hide), f.add(cube((x - .25, .86, -.10), (x + .25, 1.66, .02), "-y"), hide)
    f.add(cube((-1.0, FLOOR, -.02), (-.15, .72, .36), "-y +y"), GEL[1]), f.add(cube((-.48, 1.09, -2.5), (.58, 1.14, -1.8)), TEAK[1]), f.add(tubes([(.05, FLOOR, -2.15)], [(.05, 1.1, -2.15)], .05, 4), STEEL[1])
    f.add(flat(Frame((0, 0, BULK - .01), (-1, 0, 0), UP), rrect(.66, 1.18, 0, at=(-.30, 1.03)), z=.01), INK[1], 11)
    for s in (1, -1):
        a = np.array([s * 1.47, float(deck_y(1.47, -2.9)), -2.95])
        f.add(leaf([a + [0, -.02, -.33], a + [0, -.02, .31], (s * 1.22, 2.71, -1.52), (s * 1.22, 2.71, -2.18)], .08), GEL[1])
        f.add(tubes([(s * 1.22, 2.02, .72)], [(s * 1.16, 2.72, .62)], .025, 3), STEEL[1])
        f.add(block((s * 1.46, 2.77, .35), (.08, .10, .12)), (.35, .01, .01) if s > 0 else (.01, .25, .07), 3 if s > 0 else 0), f.add(block((s * .55, 2.85, 1.02), (.2, .14, .12)), (.62, .62, .62), 2)
        f.add(block((s * .52, float(deck_y(.55, 2.45)) + .05, 2.35), (.98, .08, .9), "-y"), hide)
    z = np.concatenate([np.linspace(1.7, 5.2, 5), [5.75]])
    foot = np.stack([(hs(z) - .07).clip(0), ys(z), z], 1)
    up = foot + np.stack([0 * z - .03, np.interp(z, [1.7, 2.6, 6], [.12, .56, .62]), 0 * z], 1)
    f.both(tubes(up[:-1], up[1:], .022, 3), STEEL[1]), f.both(tubes(foot, up, .016, 3), STEEL[1]), f.add(tubes(up[-1:], up[-1:] * [-1, 1, 1], .022, 3), STEEL[1])
    f.add(block((0, 3.24, -1.52), (1.15, .13, .16)), WHITE[1]), f.add(block((0, 2.95, -1.52), (.30, .40, .38), "-y"), WHITE[1]), f.add(tubes([(0, 2.75, -2.35)], [(0, 3.55, -2.5)], .025, 3), WHITE[1]), f.add(ball((-.62, 2.88, -2.05), .17, 6, 3), WHITE[1])
    f.add(block((0, 1.67, 5.98), (.12, .10, .65)), STEEL[1])


def far(f):
    shell_few(f, 8, False), deck_few(f, 6, 2), glass_few(f, 3)
    f.add(cube((-1.62, .2, -6.45), (1.62, .3, -5.45), "+z -y"), TEAK[1]), f.add(cube((-.06, 1.62, 5.8), (.06, 1.72, 6.30), "-z -y"), STEEL[1]), f.add(cube((-1.36, FLOOR, -5.42), (.72, 1.04, -3.4), "-y -x"), (.5, .48, .43)), f.add(cube((-1.1, FLOOR, -.1), (-.05, 1.6, .45), "-y"), (.5, .48, .43)), f.add(cube((-1.38, FLOOR, .72), (-.10, 1.40, BULK), "-y -x +z"), GEL[1])
    for s in (1, -1):
        a = np.array([s * 1.47, 1.1, -2.95])
        f.add(leaf([a + [0, 0, -.33], a + [0, 0, .31], (s * 1.22, 2.71, -1.52), (s * 1.22, 2.71, -2.18)], .08), GEL[1])
    f.add(block((0, 3.0, -1.6), (.9, .5, .3), "-y"), WHITE[1])


def distant(f):
    rows = [q * [WIDER, 1, 1] for q in shell(None, 5)]
    rows[3][-1] += [0, .04, .28]
    f.add(cube((-1.62, .2, -6.45), (1.62, .3, -5.45), "+z -y +x -x"), TEAK[1])
    g = np.stack([rows[0], rows[3]], 1)
    p = sheet(g)
    f.both(p if p[1][:, 0].sum() > 0 else sheet(g, flip=True), (1, 1, 1), 1)
    f.add(quads([(1.7, 1.0, -5.5), (-1.7, 1.0, -5.5), (0, -.6, -5.4), (0, -.6, -5.4)]), (1, 1, 1), 1)
    e = rows[3]
    f.add(quads(np.stack([e[:-1] * [-1, 1, 1], e[1:] * [-1, 1, 1], e[1:], e[:-1]], 1)), (.42, .38, .32))
    f.add(cube((-1.3, 1.1, 0), (1.3, 2.2, 2.3), "-y"), (.12, .13, .14)), f.add(cube((-1.4, 2.6, -2.7), (1.4, 2.9, 1.1), "-y"), GEL[1])
    f.add(quads([(-1.3, 1.0, -2.6), (1.3, 1.0, -2.6), (1.2, 2.7, -1.9), (-1.2, 2.7, -1.9)]), GEL[1]), f.add(quads([(1.3, 1.0, -2.6), (-1.3, 1.0, -2.6), (-1.2, 2.7, -1.9), (1.2, 2.7, -1.9)]), GEL[1])
