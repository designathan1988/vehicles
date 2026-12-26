"""Boto 33: a double-ended ferry of 33 m, 40 m with her ramps down, for cars and people. Both ends are alike: she never turns round. y = 0 is the waterline."""
import numpy as np
from vessel import *  # noqa: F403
from vessel_parts import *  # noqa: F403
from vessel import unit

ID, NAME, BRAND, BASE = "boto_33", "Boto 33", "Estaleiro Guaraúna", "ferry"
DRAUGHT, CARS_Y, FOLK_Y, ROOF_Y = 1.75, 1.40, 6.05, 8.75
HULL = DoubleHull(half=5.6, keel=-DRAUGHT, bilge=.75, end=[(-1.75, -8.4), (-1.3, -10.0), (-.7, -11.9), (0, -13.6), (.7, -14.6), (1.45, -15.1)], run=[(-1.75, 5.5), (0, 6), (1.45, 5.5)], full=[(-1.75, .6), (1.45, .5)], blunt=[(-1.75, .72), (0, .74), (1.45, .78)])
RED, NAVY, STRIPE = steel(.24, .035, .022), steel(.012, .045, .11), steel(.74, .75, .74)
TREAD, UP = steel(.055, .058, .06), (0, 1, 0)
END, OUT = 15.1, 5.6  # where the ramps hang; half breadth
OUTSIDE = ("mast", "radar", "propeller", "propeller_fore", "rudder", "rudder_fore")
ends = lambda part: (part, about(part))


def twice(v, node, look, part, tint=None):
    """A thing and its image at the other end."""
    v.add(node, look, part, tint), v.add(node, look, about(part), tint)


def four(v, node, look, part):
    twice(v, node, look, part), twice(v, node, look, mirror(part))


def hull(v):
    n, near = v.node("hull"), v.lod > 0
    cols = 16 if near else 56
    for y0, y1, rows, look in ((-DRAUGHT, .28, 6 if near else 16, RED), (.28, .42, 2, STRIPE), (.42, CARS_Y, 3 if near else 6, PAINT)):
        p, m, t = skin(HULL.band(y0, y1, rows, cols), sharp=60)
        p, m, t = thin(p, m, t, .03 if near else .004, .03 if near else .05, options=4 | 1)
        v.add(n, look, (p, m, t), weathered(p, look[1], .08 if look is RED else .04))
        twice(v, n, look, HULL.end(y0, y1, max(2, rows // 2), 3 if near else 9))
    z = np.linspace(-8.4, 8.4, 8 if near else 24)
    v.add(n, RED, deck_plate(np.stack([HULL.half(-DRAUGHT, z), np.full(len(z), -DRAUGHT), z], 1), up=False))
    v.add(n, TREAD, deck_plate(HULL.edge(CARS_Y, -END, END, 10 if near else 36), inner=.5))
    # rubber fender all along
    e = HULL.edge(CARS_Y - .22, -14.6, 14.6, 10 if near else 40)
    v.both(n, RUBBER, way(e + [.05, 0, 0], .15, 4 if near else 8))
    # bulwark: outer plate goes on in the paint, inner white, a wide cap
    for z0, z1 in ((-14.9, -8.9), (-4.1, 4.1), (8.9, 14.9)):
        k = 3 if near else 9
        o = HULL.edge(CARS_Y, z0, z1, k)
        o[:, 0] -= .04
        i, up = o - [.10, 0, 0], np.array([0, 1.12, 0])
        for a, b, look, sign, axis in ((o, o + up, PAINT, 1, 0), (i, i + up, WHITE, -1, 0), (o + up, i + up, GREY, 1, 1)):
            g = np.stack([a, b], 1)
            part = sheet(g)
            v.both(n, look, part if part[1][:, axis].sum() * sign > 0 else sheet(g, flip=True))
        for q, s in ((0, -1), (-1, 1)):
            part = quads([o[q], o[q] + up, i[q] + up, i[q]])
            v.both(n, WHITE, part if part[1][0][2] * s > 0 else quads([i[q], i[q] + up, o[q] + up, o[q]]))
        if not near:
            z = np.arange(z0 + .6, z1, 1.2)
            b = HULL.half(CARS_Y, z) - .14
            for zz, bb in zip(z, b):
                v.both(n, WHITE, leaf([(bb, CARS_Y, zz), (bb - .22, CARS_Y, zz), (bb - .02, CARS_Y + 1.08, zz), (bb, CARS_Y + 1.08, zz)]))
    # lanes on the car deck, hazard bands at the ramps
    white, yellow = ("livery", (.72, .72, .70)), ("livery", (.75, .48, .03))
    import signs
    def patch(x0, x1, z0, z1, look):
        p, m, t = quads([(x0, CARS_Y + .006, z1), (x1, CARS_Y + .006, z1), (x1, CARS_Y + .006, z0), (x0, CARS_Y + .006, z0)])
        v.add(n, look, (p, m, t, np.tile(signs.WHITE, (4, 1))))
    for x in (-1.45, 1.45):
        for z in np.arange(-13.2, 13, 2.4) if not near else (-13.2,):
            patch(x - .05, x + .05, z, z + (1.4 if not near else 26), white)
    for x in (-4.32, 4.32):
        patch(x - .05, x + .05, -13.6, 13.6, yellow)
    f = Frame((0, CARS_Y + .008, 14.55), (-1, 0, 0), (0, 0, 1))
    for i in range(2 if near else 6):
        w = 7.2 / (2 if near else 6)
        twice(v, n, yellow, sticker(Frame(f.o + [3.6 - w * (i + .5), 0, 0], f.u, f.v), "hazard", w, z=0))
    if near:
        return
    for s in (1, -1):
        for x in (3.0, -3.0):
            pass
        q, t = words("BOTO II", .42, fine=0)
    ink = ("livery", (.74, .75, .74))
    for s in (1, -1):  # name and wave on the bows
        for e in (1, -1):
            z = 11.2 * e
            b = float(HULL.half(1.9, z))
            d = unit(np.array([0, 0, 1.0]) * -s + np.array([float(HULL.half(CARS_Y, z - .5 * s) - HULL.half(CARS_Y, z + .5 * s)), 0, 0]) * s * -1 * -1)
            fr = Frame((s * (b - .015), CARS_Y + .55, z), (-(float(HULL.half(CARS_Y, z + .5) - HULL.half(CARS_Y, z - .5))) * 1.0, 0, -s), UP)
            v.add(n, ink, sticker(fr, "wave", .7, (0, 0), .03))
            del d
    for z, x in ((-14.35, 4.55), (14.35, 4.55), (-9.6, 5.0), (9.6, 5.0)):
        v.both(n, IRON, block((x - .30, CARS_Y + .03, z), (.45, .06, .9), "-y"))
        for o in (-.25, .25):
            v.both(n, IRON, tubes([(x - .30, CARS_Y + .05, z + o)], [(x - .30, CARS_Y + .50, z + o)], .085, 12, True)), v.both(n, IRON, tubes([(x - .30, CARS_Y + .50, z + o)], [(x - .30, CARS_Y + .54, z + o)], .11, 12, True))
    for z in np.arange(-7.5, 7.6, 2.5):  # anodes and lashing eyes
        v.both(n, STEEL, block((float(HULL.half(-1.1, z)) + .01, -1.1, z), (.06, .12, .5)))
    eyes = [(x, CARS_Y + .008, z) for x in (-2.9, 0, 2.9) for z in np.arange(-12, 12.1, 3)]
    v.add(n, IRON, cubes(eyes, (.16, .016, .16), "-y"))


def below(v):
    for e, name in ((-1, ""), (1, "_fore")):
        at = (0, -1.28, e * 11.35)
        propeller(v, "propeller" + name, at, .62, 4, pitch=.95, turn=-e)
        v.add("hull", RED, tubes([(0, -1.28, e * 11.25), (0, -1.28, e * 9.2)], [(0, -1.28, e * 9.0), (0, -1.30, e * 8.0)], .13, 6 if v.lod else 12, True))
        v.add("hull", RED, leaf([(0, -1.4, e * 9.9), (0, -1.74, e * 8.0), (0, -1.6, e * 7.5), (0, -.9, e * 10.8)], .16))
        rudder(v, "rudder" + name, (0, -1.0, e * 12.25), -1.72, -.62, .22, .58, .14, RED)
        v.add("hull", RED, tubes([(0, -.75, e * 12.25)], [(0, .1, e * 12.25)], .07, 6 if v.lod else 10))


def ramps(v):
    """Raised at rest, leaning a little outward; down, they lie on the slip."""
    lean, long, w = np.radians(12), 4.9, 3.75
    near = v.lod > 0
    for e, name in ((1, "ramp_fore"), (-1, "ramp_aft")):
        foot = np.array([0, CARS_Y - .06, e * (END + .06)])
        v.node(name, foot)
        up, out = np.array([0, np.cos(lean), e * np.sin(lean)]), np.array([0, -np.sin(lean), e * np.cos(lean)])
        r = np.array([1.0, 0, 0]) * -e  # seen from the deck
        f, g = Frame(foot - out * .02, -r if np.cross(-r, up) @ out < 0 else r, up), None
        # deck side faces -out when raised
        f = Frame(foot, np.array([e * -1.0, 0, 0]), up)
        inner = f if f.n @ out < 0 else Frame(foot, np.array([e * 1.0, 0, 0]), up)
        outer = Frame(foot, -inner.u, up)
        shape = [(-w, .05), (w, .05), (w - .25, long), (-w + .25, long)]
        flip = [(-x, y) for x, y in shape]
        v.add(name, TREAD, flat(inner, shape, z=.05)), v.add(name, NAVY, flat(outer, flip, z=.19 if near else .11))
        v.add(name, YELLOW, side_of(outer, shape, -.05, .19 if near else .11))
        if not near:
            for y in np.arange(.4, long - .2, .32):  # raised treads for tyres
                k = w - .25 * y / long - .12
                v.add(name, GREY, join([flat(inner, [(-k, y), (k, y), (k, y + .05), (-k, y + .05)], z=.07), side_of(inner, [(-k, y), (k, y), (k, y + .05), (-k, y + .05)], .05, .07)]))
            for x in np.linspace(-w + .5, w - .5, 5):  # ribs outside
                a, b = outer.at((x - .05, .15), .11), outer.at((x + .05, long - .15), .24)
                q = [outer.at((x - .05, .15), .11), outer.at((x - .05, long - .15), .11), outer.at((x - .05, long - .15), .20), outer.at((x - .05, .15), .26)]
                v.add(name, NAVY, join([side_of(outer, [(x - .05, .15), (x + .05, .15), (x + .05, long - .15), (x - .05, long - .15)], .11, .22), flat(outer, [(x - .05, .15), (x + .05, .15), (x + .05, long - .15), (x - .05, long - .15)], z=.22)]))
                del a, b, q
            v.add(name, NAVY, join([side_of(outer, [(-w + .2, y), (w - .2, y), (w - .2, y + .12), (-w + .2, y + .12)], .11, .18) for y in (1.4, 2.8)] + [flat(outer, [(-w + .2, y), (w - .2, y), (w - .2, y + .12), (-w + .2, y + .12)], z=.18) for y in (1.4, 2.8)]))
            v.add(name, IRON, tubes([foot + [x - .22, 0, 0] for x in np.linspace(-3.3, 3.3, 6)], [foot + [x + .22, 0, 0] for x in np.linspace(-3.3, 3.3, 6)], .07, 10, True))
        v.add(name, ("livery", (.75, .48, .03)), sticker(Frame(inner.at((0, long - .45), 0), inner.u, inner.v), "hazard", 2.4, z=.075))
        for s in (1, -1):  # hoisting eyes, and warning lamps on the posts
            v.add(name, IRON, block(inner.at((s * (w - .35), long * .72), .10), (.12, .16, .12)))
        axis = [float(-e) * -1 if False else float(e), 0.0, 0.0]
        v.parts.append(dict(node=name, moves="hinge", axis=axis, open_deg=86, seconds=12))
        v.node("enter_" + name, (0, .55, e * (END + 5.6)))
        # goal posts beside the ramp, with the rams
        for s in (1, -1):
            x = s * 4.02
            v.add("house", WHITE, cube((x - .16, CARS_Y, e * (END - .85)), (x + .16, CARS_Y + 4.72, e * (END - .50)), "-y"))
            a, b = np.array([x - s * .0, CARS_Y + 3.9, e * (END - .6)]), inner.at((0, long * .72), .1) * [0, 1, 1] + [s * (w - .35), 0, 0]
            v.add("house", STEEL, tubes([a], [b], .035, 5 if near else 8))
            look = lamp("turn_r" if e > 0 else "turn_l")
            c = np.array([x, CARS_Y + 4.86, e * (END - .67)])
            v.add("house", look, ball(c, (.11, .15, .11), 6 if near else 12, 3 if near else 6, 0, 90)), v.add("house", DARK, tubes([c - [0, .12, 0]], [c], .12, 6 if near else 12, True))


def casings(v):
    """What stands on the car deck: machinery and stores along the sides, pillars, stairs."""
    n, near = v.node("house"), v.lod > 0
    y0, y1 = CARS_Y, FOLK_Y - .22
    for s in (1, -1):
        for z0, z1 in ((-8.9, -4.1), (4.1, 8.9)):
            o, i = 5.52, 4.45
            f = Frame((s * o, y0, (z0 + z1) / 2), (0, 0, -s), UP)
            l = (z1 - z0) / 2
            h = panes(v, n, f, [(x, 2.55, .62, .62, .309) for x in (-1.45, 0, 1.45)])
            wall(v, n, f, [(-l, 0), (l, 0), (l, y1 - y0), (-l, y1 - y0)], h, PAINT)
            if not near:
                for x in (-1.45, 1.45):
                    v.add(n, DARK, flat(f, rrect(.95, .62, 0, at=(x, 1.15)), z=.012))
                    for k in np.linspace(-.24, .24, 6):
                        v.add(n, GREY, quads([f.at((x - .47, 1.15 + k - .05), .05), f.at((x + .47, 1.15 + k - .05), .05), f.at((x + .47, 1.15 + k + .03), .014), f.at((x - .47, 1.15 + k + .03), .014)]))
            f = Frame((s * i, y0, (z0 + z1) / 2), (0, 0, s), UP)
            z = z1 - 1.0 if z0 > 0 else z0 + 1.0
            name = f"door_{'engine' if z0 < 0 else 'store'}_{'l' if s > 0 else 'r'}"
            u = (z - (z0 + z1) / 2) * s
            h = [door(v, name, f, u, .12, .80, 1.9, parent=n, deep=.85, glass=False)]
            v.node("enter_" + name, (s * (i - .7), y0, z))
            wall(v, n, f, [(-l, 0), (l, 0), (l, y1 - y0), (-l, y1 - y0)], h)
            for z, e in ((z0, -1), (z1, 1)):
                f = Frame((s * (o + i) / 2, y0, z), (e, 0, 0), UP)
                w = (o - i) / 2
                wall(v, n, f, [(-w, 0), (w, 0), (w, y1 - y0), (-w, y1 - y0)])
            v.add(n, ("livery", (.75, .48, .03)), sticker(Frame((s * (i - .004), y0 + .55, (z0 + z1) / 2 - .9 * np.sign(z0)), (0, 0, s), UP), "hazard", 1.6, z=.004))
            if not near:
                f, g = Frame((s * i, y0, (z0 + z1) / 2), (0, 0, s), UP), s * np.sign(z0)
                v.add(n, steel(.55, .02, .015), join([side_of(f, rrect(.62, .72, .05, 1, (-.2 * g, 1.55)), 0, .18), flat(f, rrect(.62, .72, .05, 1, (-.2 * g, 1.55)), z=.18)]))
                v.add(n, ("livery", (1, 1, 1)), sticker(Frame(f.at((-.95 * g, 2.0), 0), f.u, f.v), "no_smoking", .42, z=.006))
                lifebuoy(v, n, f.at((.55 * g, 2.35), .07), f.n)
                for x in (-1.6, 0, 1.6):  # pipes along the wall
                    v.add(n, WHITE, tubes([f.at((x + .75, 0), .05)], [f.at((x + .75, y1 - y0), .05)], .028, 6))
    for z in (-3.9, 0, 3.9) if near else (-3.95, -1.35, 1.35, 3.95):  # pillars in the side openings
        v.both(n, WHITE, cube((5.18, y0, z - .11), (5.42, y1, z + .11), "-y"))
    for z in (9.3, 12.0):
        v.both(n, WHITE, cube((3.98 + .16, y0, z - .13), (4.42, y1, z + .13), "-y")) if z < 10 else four(v, n, WHITE, cube((4.0, y0, 12.0), (4.3, y1, 12.3), "-y"))
    v.both(n, WHITE, cube((4.14, y0, -9.43), (4.42, y1, -9.17), "-y"))
    # stairs to the passengers' deck, two at each end
    for e in (1, -1):
        for s in (1, -1):
            stairs(v, n, (s * 4.95, CARS_Y, e * 14.05), (s * 4.95, FOLK_Y, e * 9.95), .86, look=WHITE)
    # under the upper deck: beams, strip lamps
    v.add(n, WHITE, cube((-5.55, y1, -9.9), (5.55, y1 + .02, 9.9), "+y"))
    for z in np.arange(-9, 9.1, 3.0) if not near else ():
        v.add(n, WHITE, cube((-5.5, y1 - .22, z - .06), (5.5, y1, z + .06), "+y"))
    for x in (-2.9, 0, 2.9):
        for z in np.arange(-7.5, 7.6, 3.0) if not near else (-6, 0, 6):
            v.add(n, CEILING, block((x, y1 - .05, z), (.22, .07, 1.3), "+y"))


def folk_deck(v):
    """The passengers' deck: a saloon with panes all round, open decks at both ends."""
    n, near, y = "house", v.lod > 0, FOLK_Y
    v.add(n, DECK, join([cube((-5.6, y - .22, -9.95), (5.6, y, 9.95), "-y"), cube((-4.42, y - .22, 9.95), (4.42, y, 12.45), "-z"), cube((-4.42, y - .22, -12.45), (4.42, y, -9.95), "+z")]))
    band = NAVY
    for e in (1, -1):
        v.add(n, band, cube((-4.45, y - .34, e * 12.45), (4.45, y + .02, e * 12.50))), v.both(n, band, cube((4.42, y - .34, e * 9.97), (4.46, y + .02, e * 12.5)))
    v.both(n, band, cube((5.60, y - .34, -9.97), (5.65, y + .02, 9.97)))
    w, l, h = 4.55, 8.6, ROOF_Y - y
    # long sides
    for s in (1, -1):
        f = Frame((s * w, y, 0), (0, 0, -s), UP)
        q = [(-l + 1.02 + 1.895 * k, 1.52, 1.62, 1.16, .10) for k in range(9)]
        holes = panes(v, n, f, q, room=False, trim=("gloss_black", (.012, .013, .014)), rim=.05)
        if near:
            for x, yy, ww, hh, _ in q[::-1][:0]:
                pass
        wall(v, n, f, [(-l, 0), (l, 0), (l, h), (-l, h)], holes)
        v.add(n, PAINT, join([flat(f, [(-l, .34), (l, .34), (l, .60), (-l, .60)], z=.004)]))
        if not near:
            v.add(n, CREAM, flat(f, [(-l, 0), (l, 0), (l, h), (-l, h)], holes, z=-.07, back=True))
        v.add(n, ("livery", (.02, .10, .22)), sticker(Frame((s * 5.66, y - .16, 0), (0, 0, -s), UP), "balsa", .1, z=.004)) if False else None
    # ends with sliding doors
    for e, end in ((1, "fore"), (-1, "aft")):
        f = Frame((0, y, e * l), (e, 0, 0), UP)
        q = [(x, 1.52, 1.35, 1.16, .10) for x in (-3.35, 3.35)] + [(x, 1.52, .62, 1.16, .10) for x in (-1.95, 1.95)]
        holes = panes(v, n, f, q, room=False, trim=("gloss_black", (.012, .013, .014)), rim=.05)
        gap = rrect(1.9, 2.06, .06, 1, (0, 1.05))
        holes = holes + ([gap] if not near else [])
        wall(v, n, f, [(-w, 0), (w, 0), (w, h), (-w, h)], holes)
        if near:
            v.add(n, DARK, flat(f, gap, z=.01))
        else:
            v.add(n, CREAM, flat(f, [(-w, 0), (w, 0), (w, h), (-w, h)], holes, z=-.07, back=True)), v.add(n, STEEL, side_of(f, gap, -.07, .02, inward=True))
        for s, side in ((1, "l"), (-1, "r")):  # two leaves that slide apart
            name = f"door_saloon_{end}_{side}"
            x0 = s * e * .475
            m = v.node(name, f.at((x0, .02), .06), n)
            out, hole = rrect(.95, 2.05, .03, 1, (x0, 1.045)), rrect(.74, 1.72, .04, 1, (x0, 1.10))
            v.add(m, STEEL, flat(f, out, [hole], z=.075)), v.add(m, STEEL, flat(f, out, [hole], z=.035, back=True)), v.add(m, STEEL, side_of(f, out, .035, .075))
            v.add(m, GLASS, flat(f, hole, z=.055))
            if not near:
                v.add(m, STEEL, side_of(f, hole, .035, .075, inward=True))
                hx = x0 - s * e * .40
                v.add(m, CHROME, tubes([f.at((hx, .75), .11)], [f.at((hx, 1.35), .11)], .014, 6, True)), v.add(m, CHROME, tubes([f.at((hx, .80), .07), f.at((hx, 1.30), .07)], [f.at((hx, .80), .11), f.at((hx, 1.30), .11)], .010, 5))
            v.parts.append(dict(node=name, moves="slide", axis=[float(s), 0.0, 0.0], open_m=.86, seconds=1.6))
        v.add(n, STEEL, f.put(cube((-1.95, 2.10, .02), (1.95, 2.20, .11))))
        v.node(f"enter_door_saloon_{end}", (0, y, e * (l + .75)))
        g = Frame((0, y + 2.42, e * l), (e, 0, 0), UP)
        v.add(n, DARK, g.put(cube((-1.30, -.17, 0), (1.30, .17, .07))))
        from signs import sign_uv
        p, m_, t = quads([(-1.24, -.155, 0), (1.24, -.155, 0), (1.24, .155, 0), (-1.24, .155, 0)])
        u0, v0, u1, v1 = sign_uv("PORTO VELHO")
        v.add(n, ("sign", (1, 1, 1)), (*g.put((p + [0, 0, .075], m_, t)), np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)])))
        # open deck: benches back to the wall and along the rail
        for x in (-3.0, 3.0):
            bench(v, n, (x, y + .54, e * (l + .45)), 5, e, ("plastic", (.02, .10, .22)), floor=.54)
        s_ = 1
        del s_
    # roof with a soft edge, and the walkway's awning
    v.add(n, WHITE, cube((-5.45, ROOF_Y, -9.7), (5.45, ROOF_Y + .16, 9.7))), v.add(n, band, cube((-5.50, ROOF_Y + .02, -9.75), (5.50, ROOF_Y + .13, 9.75)))
    v.add(n, DECK, cube((-5.35, ROOF_Y + .16, -9.6), (5.35, ROOF_Y + .165, 9.6), "-y"))
    for z in (-9.4, -4.7, 0, 4.7, 9.4):
        v.both(n, WHITE, tubes([(5.35, y, z)], [(5.35, ROOF_Y, z)], .05, 4 if near else 8))
    r = .06
    for s in (1, -1):
        railing(v, n, [(s * (5.6 - r), y, -9.9), (s * (5.6 - r), y, 9.9)], 1.1, WHITE, 1.35, bars=(.25, .46, .67, .88) if not near else (.4, .75))
        for e in (1, -1):
            railing(v, n, [(s * 4.38, y, e * 9.98), (s * 4.38, y, e * 12.40)], 1.1, WHITE, 1.3, bars=(.25, .46, .67, .88) if not near else (.4, .75))
    for e in (1, -1):
        railing(v, n, [(-4.38, y, e * 12.40), (4.38, y, e * 12.40)], 1.1, WHITE, 1.3, bars=(.25, .46, .67, .88) if not near else (.4, .75))
        # breast panel with the owners' name
        f = Frame((0, y + .58, e * 12.45), (e, 0, 0), UP)
        v.add(n, WHITE, leaf([f.at((-2.6, -.36), .03), f.at((2.6, -.36), .03), f.at((2.6, .36), .03), f.at((-2.6, .36), .03)], .03)), v.add(n, ("livery", (.012, .07, .19)), sticker(f, "balsa", 4.4, z=.05))
    for s in (1, -1):
        f = Frame((s * 5.60, y + .58, 0), (0, 0, -s), UP)
        v.add(n, WHITE, leaf([f.at((-3.4, -.36), .0), f.at((3.4, -.36), .0), f.at((3.4, .36), .0), f.at((-3.4, .36), .0)], .03)), v.add(n, ("livery", (.012, .07, .19)), sticker(f, "balsa", 4.4, (.55, 0), z=.02)), v.add(n, ("livery", (.02, .30, .50)), sticker(f, "wave", .62, (-2.45, 0), z=.02))
        if not near:
            for z in (-7.2, 7.2):
                lifebuoy(v, n, (s * 5.64, y + .62, z), (s, 0, 0))
    saloon(v, w, l, h)


def saloon(v, w, l, h):
    n, near, y = "house", v.lod > 0, FOLK_Y
    floor = ("carpet", (.17, .19, .22))
    if near:
        v.add(n, floor, quads([(-w, y + .02, l), (w, y + .02, l), (w, y + .02, -l), (-w, y + .02, -l)]))
        v.add(n, CREAM, quads([(-w, ROOF_Y - .05, -l), (w, ROOF_Y - .05, -l), (w, ROOF_Y - .05, l), (-w, ROOF_Y - .05, l)]))
    else:
        v.add(n, floor, cube((-w + .07, y, -l + .07), (w - .07, y + .015, l - .07), "-y"))
        v.add(n, steel(.76, .76, .74), cube((-w, ROOF_Y - .05, -l), (w, ROOF_Y - .04, l), "+y"))
        for s in (1, -1):  # luggage rails and a skirting along the panes
            v.add(n, STEEL, tubes([(s * (w - .22), y + 2.22, -l + .4)], [(s * (w - .22), y + 2.22, l - .4)], .018, 6)), v.add(n, steel(.16, .17, .19), cube((s * (w - .07), y, -l + .1), (s * (w - .13), y + .78, l - .1), "-y"))
            for z in np.arange(-7.6, 7.7, 1.9):
                v.add(n, STEEL, tubes([(s * (w - .22), y + 2.22, z)], [(s * (w - .10), ROOF_Y - .05, z)], .012, 5))
        for x in (-1.72, 1.72):
            v.add(n, STEEL, tubes([(x, ROOF_Y - .42, -l + .8)], [(x, ROOF_Y - .42, l - .8)], .017, 6))  # hand rails over the aisles
            for z in np.arange(-7.4, 7.5, 1.85):
                v.add(n, STEEL, tubes([(x, ROOF_Y - .42, z)], [(x, ROOF_Y - .05, z)], .012, 5))
    for x in (-2.7, 0, 2.7):
        for z in (-5.6, 0, 5.6) if near else np.arange(-7, 7.1, 2.0):
            v.add(n, CEILING, block((x, ROOF_Y - .065, z), (.20, .03, 1.3), "+y"))
    look, k = ("fabric", (1, 1, 1)), 0
    for i in range(16):  # half of the rows look ahead, half astern: a table of friends in the middle
        z = -7.35 + .98 * i
        face = 1 if i < 8 else -1
        for x, seats in ((-3.02, 5), (0, 5) if False else (0, 6), (3.02, 5)):
            wide = {5: 5, 6: 5}[seats]
            wide = 5 if x == 0 else 4
            x_ = x if x == 0 else np.sign(x) * 3.32
            pitch = .50
            if x == 0:
                pitch = .50
            bench(v, n, (x_, y + .54, z), wide, face, look, pitch)
            for j in range(wide):
                k += 1
                v.node(f"seat_{k:03d}", (x_ - pitch * wide / 2 + pitch * (j + .5), y + .54, z), turned=face < 0)
    v.seats = k


def wheelhouse(v):
    n, near = "house", v.lod > 0
    y, w, l, h = ROOF_Y + .62, 2.3, 2.15, 2.35
    v.add(n, WHITE, cube((-w - .5, ROOF_Y + .16, -l - .5), (w + .5, y - .1, l + .5), "-y")), v.add(n, NAVY, cube((-w - .52, y - .24, -l - .52), (w + .52, y - .09, l + .52)))
    v.add(n, DECK, cube((-w - .48, y - .09, -l - .48), (w + .48, y - .085, l + .48), "-y"))
    lean = np.tan(np.radians(11))
    k = np.sqrt(1 + lean ** 2)
    lo, hi = .92, 1.98
    for e in (1, -1):
        f = Frame((0, y - .09, e * l), (e, 0, 0), (0, 1, e * lean))
        q = [(x, (lo + hi) / 2 * k, 1.02, (hi - lo) * k, .06) for x in (-1.68, -.56, .56, 1.68)]
        holes = panes(v, n, f, q, glass=PANE, room=False, rim=.045)
        wall(v, n, f, [(-w, 0), (w, 0), (w, h * k), (-w, h * k)], holes)
        if not near:
            v.add(n, CREAM, flat(f, [(-w, 0), (w, 0), (w, h * k), (-w, h * k)], holes, z=-.07, back=True))
            for i, c in enumerate(q[1:3]):
                name = f"wiper_{'fore' if e > 0 else 'aft'}_{i + 1}"
                wiper(v, name, f.at((c[0], (hi + .05) * k), .02), f.at((c[0] - .36, (lo + .36) * k), .02), f.n, n)
                v.parts.append(dict(node=name, moves="hinge", axis=[round(float(q_), 4) + 0.0 for q_ in f.n], open_deg=80, seconds=.8, only="close"))
    for s in (1, -1):
        f = Frame((s * w, y - .09, 0), (0, 0, -s), UP)
        a = h * lean
        shape = [(-l, 0), (l, 0), (l + a, h), (-l - a, h)]
        q = [(x, (lo + hi) / 2, 1.0, hi - lo, .06) for x in (-1.45, 1.45)]
        holes = panes(v, n, f, q, room=False, rim=.045)
        name = "door_bridge_" + ("l" if s > 0 else "r")
        holes.append(door(v, name, f, 0, .10, .74, 1.88, parent=n, deep=0, dogs=False))
        v.node("enter_" + name, (s * (w + .30), y, 0))
        wall(v, n, f, shape, holes)
        if not near:
            v.add(n, CREAM, flat(f, shape, holes, z=-.07, back=True))
        look = RED_SIDE if s > 0 else GREEN_SIDE
        v.node("mast"), nav_lamp(v, "mast", (s * (w + .42), y + 2.62, 0), (s, 0, 0), look, 1.2)
        v.add(n, WHITE, cube((s * w, y + 2.42, -.10), (s * (w + .52), y + 2.46, .10)))
        railing(v, n, [(s * (w + .46), y - .09, -l - .4), (s * (w + .46), y - .09, -.55)], 1.05, WHITE, 1.2), railing(v, n, [(s * (w + .46), y - .09, .55), (s * (w + .46), y - .09, l + .4)], 1.05, WHITE, 1.2)
        stairs(v, n, (s * (w + 1.35), ROOF_Y + .16, 0), (s * (w + .55), y - .09, 0), .8, rail=False)
    top = y - .09 + h
    v.add(n, WHITE, cube((-w - .22, top, -l - .82), (w + .22, top + .12, l + .82))), v.add(n, NAVY, cube((-w - .25, top + .02, -l - .85), (w + .25, top + .10, l + .85)))
    # inside: a desk at each end, one chair that serves the fore end, one for the aft end
    f0 = y - .085
    if near:
        v.add(n, DARK, cube((-1.8, f0, -l + .15), (1.8, f0 + .85, l - .15), "-y"))
        v.node("steering_wheel", (0, y + .90, 1.30), n), v.add("steering_wheel", DARK, torus((0, y + .90, 1.30), .19, .016, (0, .5, -1), 8, 3))
    else:
        v.add(n, ("carpet", (.13, .15, .18)), cube((-w + .07, f0, -l + .07), (w - .07, f0 + .012, l - .07), "-y")), v.add(n, steel(.76, .76, .74), cube((-w, top - .05, -l - .3), (w, top - .04, l + .3), "+y"))
        for z in (-1, 1):
            v.add(n, CEILING, block((0, top - .06, z), (.9, .03, .2), "+y"))
        desk = steel(.12, .125, .13)
        for e in (1, -1):
            t = (lambda q: q) if e > 0 else about
            v.add(n, desk, t(cube((-1.9, f0, 1.62), (1.9, f0 + .76, 2.02), "-y +y")))
            slope = np.array([(-1.9, f0 + .76, 1.50), (1.9, f0 + .76, 1.50), (1.9, f0 + .98, 2.02), (-1.9, f0 + .98, 2.02)])
            v.add(n, desk, t(quads(slope[::-1]))), v.add(n, desk, t(cube((-1.9, f0 + .70, 1.50), (1.9, f0 + .76, 1.64), "+y")))
            for x in (-1.9, 1.9):
                v.add(n, desk, t(leaf([(x, f0 + .70, 1.50), (x, f0 + .70, 2.02), (x, f0 + .98, 2.02), (x, f0 + .77, 1.50)], .02)))
            f = Frame(slope.mean(0), (-1, 0, 0), slope[3] - slope[0])
            for i, x in enumerate((-1.25, -.02, 1.25)):
                v.add(n, ("gloss_black", (.012, .013, .015)), t(flat(f, rrect(.66, .42, .03, 1, (x, .04)), z=.008))), v.add(n, ("screen", (1, 1, 1)), t(display(f, .60, .36, (x, .04), .012, CHART if i != 1 else CARD)))
            for i, x in enumerate((-.62, -.55, .55, .62, .78, 1.72, -1.72)):
                c = f.at((x, -.12 + .08 * (i % 3)), .0)
                v.add(n, (STEEL, steel(.5, .02, .015), steel(.02, .3, .08))[i % 3], t(tubes([c], [c + f.n * .025], .014, 6, True)))
            for x in (-.50, .50):  # throttles
                c = f.at((x, -.10), 0)
                v.add(n, STEEL, t(tubes([c], [c + [0, .14, .03]], .010, 6))), v.add(n, BLACK, t(ball(c + [0, .15, .03], .026, 8, 5)))
            chair(v, n, (0, y + .70, .86 * e), face=e)
            v.add(n, STEEL, tubes([(0, f0, .86 * e)], [(0, y + .52, .86 * e)], .05, 8)), v.add(n, DARK, tubes([(0, f0, .86 * e)], [(0, f0 + .03, .86 * e)], .27, 12, True))
        c = np.array([0, y + .90, 1.30])
        v.node("steering_wheel", c, n)
        v.add("steering_wheel", DARK, torus(c, .19, .016, (0, .5, -1), 18, 6)), v.add("steering_wheel", STEEL, tubes([c] * 3, [c + [0, .168, .084], c + [.16, -.075, -.038], c + [-.16, -.075, -.038]], .010, 5)), v.add(n, STEEL, tubes([c + [0, -.12, .24]], [c], .02, 6))
    v.parts.append(dict(node="steering_wheel", moves="steer", axis=[0, .4472, -.8944], ratio=5.0))
    v.node("seat_driver", (0, y + .70, .86)), v.node("seat_driver_aft", (0, y + .70, -.86), turned=True), v.node("enter_driver", (.75, f0, .3))
    v.node("grip_l", (.17, y + .92, 1.29), "steering_wheel"), v.node("grip_r", (-.17, y + .92, 1.29), "steering_wheel")
    mast(v, top + .12)


def mast(v, y):
    n, near = v.node("mast"), v.lod > 0
    legs = [(-.45, 0, -.35), (.45, 0, -.35), (0, 0, .45)]
    head = np.array([0, y + 3.0, 0])
    v.add(n, WHITE, tubes([np.array(q) + [0, y, 0] for q in legs], [head + np.array(q) * [.25, 0, .25] for q in legs], .055, 4 if near else 8))
    v.add(n, WHITE, block((0, y + 1.45, .15), (1.5, .05, .8))), v.add(n, WHITE, block((0, y + 2.3, 0), (1.9, .05, .30)))
    radar(v, "radar", (0, y + 1.85, .22), n, 1.9)
    v.add(n, WHITE, tubes([head], [head + [0, 1.1, 0]], .035, 4 if near else 8))
    for e in (1, -1):
        nav_lamp(v, n, head + [0, .35, e * .16], (0, 0, e), WHITE_LAMP, 1.1)
    nav_lamp(v, n, head + [0, 1.1, 0], (0, 0, 0), WHITE_LAMP, .9)
    for s in (1, -1):
        nav_lamp(v, n, (s * .82, y + 2.48, 0), (0, 0, 0), RED_SIDE if s > 0 else WHITE_LAMP, .9)
        v.add(n, WHITE, tubes([(s * 1.9, y, -1.6)], [(s * 1.9, y + 3.2, -1.6)], .014, 3 if near else 5)), v.add(n, WHITE, ball((s * 1.7, y + .42, 1.2), .24 if s > 0 else .17, 6 if near else 14, 4 if near else 8)), v.add(n, WHITE, tubes([(s * 1.7, y, 1.2)], [(s * 1.7, y + .3, 1.2)], .05, 4 if near else 8))
    for e in (1, -1):
        for x in (-1.9, 1.9):
            flood(v, n, (x, y + .22, e * 2.85), (0, -.35, e), size=.9)
    for s in (1, -1):
        horn = lathe([(.02, .30), (.05, .22), (.07, .12), (.15, 0), (.13, .0), (.03, .1)], 6 if near else 14)
        v.add(n, CHROME, (np.stack([horn[0][:, 1], horn[0][:, 2], -horn[0][:, 0]], 1) + [s * .5, y + .22, 2.55], np.stack([horn[1][:, 1], horn[1][:, 2], -horn[1][:, 0]], 1), horn[2][:, ::-1]))


def roof(v):
    """Funnels, rafts, lockers and rails on the saloon's roof."""
    n, near, y = "house", v.lod > 0, ROOF_Y + .165
    r = 9.45
    for s in (1, -1):
        railing(v, n, [(s * 5.25, y, -r), (s * 5.25, y, r)], 1.0, WHITE, 1.6)
        z = -5.6 * s
        f = [(-.62, -.95), (.62, -.95), (.62, .95), (-.62, .95)]
        c = np.array([s * 3.4, y, z])
        base, top = rrect(1.25, 1.9, .35, 1 if near else 4), rrect(1.05, 1.6, .30, 1 if near else 4)
        g = Frame(c, (0, 0, 1) if False else (1, 0, 0), (0, 0, -1))
        v.add(n, PAINT, between(g, top * .0 + top, base, 0, 0) if False else quads(np.stack([g.at(base, 0), g.at(np.roll(base, -1, 0), 0), g.at(np.roll(top, -1, 0), 1.9), g.at(top, 1.9)], 1)))
        v.add(n, BLACK, side_of(g, top * 1.03, 1.55, 1.95)), v.add(n, BLACK, flat(g, top * 1.03, z=1.95))
        for q in (-.35, .35):
            v.add(n, IRON, way([c + [0, 1.9, q], c + [0, 2.3, q], c + [0, 2.5, q - .16 * s]], .13, 6 if near else 12))
        v.add(n, ("livery", (.74, .75, .74)), sticker(Frame(c + [s * .60, .95, 0], (0, 0, -s), (-.06 * s, 1, 0)), "wave", .95, z=.02))
        for i in range(3):
            raft(v, n, (s * 4.35, y, 2.4 * s + 1.0 * i * s + 1.2 * s), (0, 0, 1), 1.2, .30)
        locker(v, n, (s * 2.6, y, 6.6 * s), (1.6, .75, .7))
        if not near:
            vent(v, n, (s * 1.2, y, 6.0 * s), .18, .7), vent(v, n, (-s * 1.2, y, 7.6 * s), .18, .7)
        del f
    for e in (1, -1):
        railing(v, n, [(-5.25, y, e * r), (5.25, y, e * r)], 1.0, WHITE, 1.6)
        for x in (-3.0, 3.0):
            flood(v, n, (x, ROOF_Y - .20, e * 9.72), (0, -1.1, e), size=1.0)
        v.node("light_low_" + ("l" if e > 0 else "aft"), (3.0, ROOF_Y - .2, e * 9.75))
    v.node("light_low_r", (-3.0, ROOF_Y - .2, 9.75))
    ladder(v, n, (3.6, FOLK_Y, -8.75), ROOF_Y - FOLK_Y + 1.1, (0, 0, -1))


def build(lod):
    v = Vessel(lod)
    v.node("house")
    for f in (hull, below, casings, ramps, folk_deck, wheelhouse, roof):
        f(v)
    for s, c in ((1, "l"), (-1, "r")):
        for z, name in ((14.35, "fore"), (9.6, "fore_spring"), (-9.6, "aft_spring"), (-14.35, "aft")):
            v.node(f"mooring_{name}_{c}", (s * 4.7, CARS_Y + .5, z))
    k = 0
    for x in (2.9, 0, -2.9):  # places for cars, all looking ahead
        for i in range(5):
            k += 1
            v.node(f"car_{k:02d}", (x, CARS_Y, 11.2 - 5.6 * i))
    for i, (x, z) in enumerate([(x, e * 11.6) for e in (1, -1) for x in (-3.6, -1.8, 0, 1.8, 3.6)] + [(s * 5.1, z) for s in (1, -1) for z in (-6, -2, 2, 6)]):
        v.node(f"stand_{i + 1:02d}", (x, FOLK_Y, z))
    return v


def entry(out, made):
    (lo, hi), whole = made["box"], made["whole"]
    keep = [n for n in made["points"] if n.startswith(("seat_", "enter_", "mooring_", "light_", "car_", "stand_", "grip_"))]
    L = [round(float(hi[k] - lo[k]), 3) for k in range(3)]
    entry_file(out + "entry.json", id=ID, base=BASE, name=NAME, brand=BRAND, length_m=L[2], width_m=L[0], height_m=round(whole[1][1], 2), waterline_y=0, draught_m=DRAUGHT,
               size=dict(length_m=L[2], width_m=L[0], height_m=round(hi[1], 3), lowest_m=round(lo[1], 3), middle_z_m=round((hi[2] + lo[2]) / 2, 3), outside=list(OUTSIDE), tolerance_m=.05),
               levels_m=dict(close=45, near=200, medium=600, far=1300, distant=3500), parts=made["parts"], points=sorted(keep), navigation=NAVIGATION, double_ended=True,
               deck=dict(cars=15, clear_height_m=4.2, lanes=3, lane_width_m=2.9, ramp_width_m=7.5, about="car_01 to car_15 are the middles of the places on the car deck; ramps reach 0.55 m over the water when down"), passengers=len([k for k in keep if k.startswith("seat_0") or k.startswith("seat_1") or k.startswith("seat_2")]),
               paints=[dict(name=a, color=c, flake=0.0) for a, c in (("Lagoon blue", [.008, .11, .26]), ("Mangrove green", [.010, .13, .075]), ("Coral", [.42, .055, .030]), ("Navy", [.010, .030, .080]), ("Sun yellow", [.62, .34, .02]))],
               rims=[], interiors=[dict(name="Sea", leather=[.030, .035, .045], fabric=[.030, .13, .30], thread=[.3, .3, .3]), dict(name="Sand", leather=[.05, .045, .04], fabric=[.26, .20, .13], thread=[.4, .35, .3]), dict(name="Leaf", leather=[.03, .035, .03], fabric=[.03, .12, .07], thread=[.3, .3, .3])], liveries=[],
               licences=[dict(what="vessel models (container ship, ferry, motor boat)", source="made for this delivery by studio/generator/vessel*.py and vessels/", licence="owned by the client", holder="the client")])


NAVIGATION = {"lamp_position": "masthead lamps at both ends, all-round lamp: steady white; the starboard side lamp has a green lens and glows in the colour of its lens", "lamp_tail": "port side lamp and all-round red lamp: steady red",
              "lamp_low": "floodlights over the ramps", "lamp_cabin": "saloon, wheelhouse and car deck", "lamp_turn_l": "amber lamps that blink while the aft ramp moves", "lamp_turn_r": "amber lamps that blink while the fore ramp moves", "under way": "TAIL + CABIN", "at the slip": "TAIL + CABIN + LOW"}


def fleet(out):
    for f_, name, most in ((medium, "medium", 2000), (far, "far", 300), (distant, "distant", 60)):
        f = Few()
        f_(f)
        f.save(out + name + ".glb", most)


WIDER = np.array([5.8 / 5.6, 1, 1])  # the far levels are as wide as her fender


def shell_few(f, cols, rows):
    for y0, y1, tint, tag in rows:
        p = skin(HULL.band(y0, y1, 2, cols))
        f.add((p[0] * WIDER, *p[1:]), tint, tag)
        p = HULL.end(y0, y1, 2, 2)
        p = (p[0] * WIDER, *p[1:])
        f.add(p, tint, tag), f.add(about(p), tint, tag)


def ramp_few(f, thick):
    for e in (1, -1):
        a, b = np.array([3.75, 1.34, e * 15.16]), np.array([3.5, 6.13, e * 16.18])
        q = np.array([a * [-1, 1, 1], a, b, b * [-1, 1, 1]])
        for s, tint in ((.12, NAVY[1]), (-.02, TREAD[1])):
            c = q + [0, 0, e * s]
            k = quads(c)
            want = e if s > 0 else -e
            f.add(k if k[1][0][2] * want > 0 else quads(c[::-1]), tint)
        if thick:
            for s in (1, -1):
                f.add(cube((s * 4.02 - .16, 1.4, e * 14.25), (s * 4.02 + .16, 6.12, e * 14.6), "-y"), WHITE[1]), f.add(block((s * 4.02, 6.25, e * 14.43), (.22, .22, .22), "-y"), (.75, .22, .012), 9 if e > 0 else 8)
                f.add(cube((s * 3.56, 1.5, e * 15.1), (s * 3.76, 6.1, e * 15.3), "-y"), YELLOW[1])


def upper_few(f, full):
    y1 = FOLK_Y - .22
    skip = "" if full else "-y"
    f.add(cube((-5.62, y1, -9.95), (5.62, FOLK_Y, 9.95)), NAVY[1])
    for e in (1, -1):
        f.add(cube((-4.44, y1, e * 9.95), (4.44, FOLK_Y, e * 12.5), "-z" if e > 0 else "+z"), NAVY[1] if not full else DECK[1])
    f.add(cube((-4.55, FOLK_Y, -8.6), (4.55, ROOF_Y, 8.6), "-y +y"), WHITE[1])
    f.add(cube((-5.5, ROOF_Y, -9.75), (5.5, ROOF_Y + .16, 9.75), skip if full else ""), WHITE[1])
    for s in (1, -1):
        g = Frame((s * 4.55, FOLK_Y, 0), (0, 0, -s), UP)
        if full:
            for k in range(9):
                f.add(flat(g, rrect(1.62, 1.16, 0, at=(-7.58 + 1.895 * k, 1.52)), z=.03), (.045, .050, .055), 11)
        else:
            f.add(flat(g, rrect(16.4, 1.16, 0, at=(0, 1.52)), z=.03), (.045, .050, .055), 11)
        h = Frame((0, FOLK_Y, s * 8.6), (s, 0, 0), UP)
        f.add(flat(h, rrect(8.4, 1.16 if full else 1.3, 0, at=(0, 1.52)), z=.03), (.045, .050, .055), 11)
    f.add(cube((-2.3, ROOF_Y + .16, -2.2), (2.3, 11.6, 2.2), "-y"), WHITE[1])
    for s in (1, -1):
        g, h = Frame((s * 2.3, 9.3, 0), (0, 0, -s), UP), Frame((0, 9.3, s * 2.2), (s, 0, 0), UP)
        f.add(flat(g, rrect(3.9, 1.05, 0, at=(0, 1.45)), z=.03), SEEN, 4), f.add(flat(h, rrect(4.3, 1.05, 0, at=(0, 1.45)), z=.03), SEEN, 4)
        z = -5.6 * s
        f.add(cube((s * 3.4 - .58, ROOF_Y + .16, z - .88), (s * 3.4 + .58, 10.6, z + .88), "-y"), (1, 1, 1), 1), f.add(cube((s * 3.4 - .5, 10.6, z - .8), (s * 3.4 + .5, 11.2, z + .8), "-y"), BLACK[1])


def medium(f):
    shell_few(f, 14, ((-DRAUGHT, -.6, RED[1], 0), (-.6, .35, RED[1], 0), (.35, CARS_Y, (1, 1, 1), 1)))
    e = HULL.edge(CARS_Y, -15.1, 15.1, 10) * WIDER
    f.add(quads(np.stack([e[:-1] * [-1, 1, 1], e[1:] * [-1, 1, 1], e[1:], e[:-1]], 1)), TREAD[1])
    for s in (1, -1):
        o = HULL.edge(CARS_Y, -14.9, 14.9, 14) - [.04, 0, 0]
        q = np.stack([o[:-1], o[1:], o[1:] + [0, 1.12, 0], o[:-1] + [0, 1.12, 0]], 1) * [s, 1, 1]
        for sg, tint, tag in ((1, (1, 1, 1), 1), (-1, WHITE[1], 0)):
            p = quads(q - [s * .1 * (sg < 0), 0, 0])
            f.add(p if (p[1][:, 0] * s * sg).sum() > 0 else quads((q - [s * .1 * (sg < 0), 0, 0])[:, ::-1]), tint, tag)
        for z0, z1 in ((-8.9, -4.1), (4.1, 8.9)):
            f.add(cube((s * 5.54, CARS_Y, z0), (s * 4.45, FOLK_Y - .2, z1), "-y +y"), (1, 1, 1), 1)
            for z in (-1.45, 0, 1.45):
                f.add(flat(Frame((s * 5.54, CARS_Y, (z0 + z1) / 2), (0, 0, -s), UP), rrect(.6, .6, .2, 1, (z, 2.55)), z=.02), SEEN, 4)
        for z in (-3.95, -1.35, 1.35, 3.95):
            f.add(cube((s * 5.18, 2.5, z - .11), (s * 5.42, 5.9, z + .11), "-y +y"), WHITE[1])
        for q in (1, -1):
            f.add(cube((s * 4.0, CARS_Y, q * 12.0), (s * 4.3, 5.9, q * 12.3), "-y +y"), WHITE[1]), f.add(cube((s * 4.15, CARS_Y, q * 9.2), (s * 4.4, 5.9, q * 9.45), "-y +y"), WHITE[1])
            a, b = np.array([s * 4.95, CARS_Y, q * 14.05]), np.array([s * 4.95, FOLK_Y, q * 9.95])
            f.add(leaf([a - [.43, 0, 0], a + [.43, 0, 0], b + [.43, 0, 0], b - [.43, 0, 0]], .16), GREY[1])
            for k in (.43, -.43):
                f.add(leaf([a + [k, .5, 0], a + [k, .95, 0], b + [k, .95, 0], b + [k, .5, 0]], .03), WHITE[1])
    ramp_few(f, True), upper_few(f, True)
    # rails as thin bands, breast panels, benches, rafts, mast, lamps
    band = lambda a, b, lo, hi, tint=WHITE[1]: f.add(leaf([(*a[:1], lo, a[1]), (*b[:1], lo, b[1]), (*b[:1], hi, b[1]), (*a[:1], hi, a[1])], .04), tint)
    for lo, hi in ((.42, .50), (1.04, 1.12)):
        for s in (1, -1):
            band((s * 5.54, -9.9), (s * 5.54, 9.9), FOLK_Y + lo, FOLK_Y + hi), band((s * 4.38, s * 9.98), (s * 4.38, s * 12.4), FOLK_Y + lo, FOLK_Y + hi), band((s * 4.38, -s * 9.98), (s * 4.38, -s * 12.4), FOLK_Y + lo, FOLK_Y + hi), band((-4.38, s * 12.4), (4.38, s * 12.4), FOLK_Y + lo, FOLK_Y + hi)
            band((s * 5.25, -9.45), (s * 5.25, 9.45), ROOF_Y + .16 + lo, ROOF_Y + .16 + hi), band((-5.25, s * 9.45), (5.25, s * 9.45), ROOF_Y + .16 + lo, ROOF_Y + .16 + hi)
    for s in (1, -1):
        band((s * 5.62, -3.4), (s * 5.62, 3.4), FOLK_Y + .2, FOLK_Y + .95), band((-2.6, s * 12.5), (2.6, s * 12.5), FOLK_Y + .2, FOLK_Y + .95)
        for z in (-9.4, -4.7, 0, 4.7, 9.4):
            f.add(tubes([(s * 5.35, FOLK_Y, z)], [(s * 5.35, ROOF_Y, z)], .06, 3), WHITE[1])
        f.add(tubes([(s * 4.35, ROOF_Y + .6, s * 3.0)], [(s * 4.35, ROOF_Y + .6, s * 6.2)], .32, 6, True), WHITE[1]), f.add(cube((s * 2.6 - .8, ROOF_Y + .16, s * 6.6 - .35), (s * 2.6 + .8, ROOF_Y + .95, s * 6.6 + .35), "-y"), WHITE[1])
        f.add(block((s * 2.72, 12.0, 0), (.22, .30, .22)), (.35, .01, .01) if s > 0 else (.01, .25, .07), 3 if s > 0 else 0)
        for x in (-3, 3):
            f.add(block((x, ROOF_Y - .15, s * 9.72), (.42, .28, .16)), (.62, .62, .62), 2), f.add(cube((x - 1.2, FOLK_Y + .4, s * 8.7), (x + 1.2, FOLK_Y + 1.15, s * 9.3), "-y"), (.02, .10, .22))
        g = Frame((0, FOLK_Y + 2.42, s * 8.68), (s, 0, 0), UP)
        f.add(flat(g, rrect(2.5, .32, 0)), (.03, .03, .03), 5)
    f.add(cube((-2.55, 11.58, -3.0), (2.55, 11.75, 3.0)), WHITE[1])
    f.add(tubes([(-.45, 11.7, -.35), (.45, 11.7, -.35), (0, 11.7, .45)], [(-.1, 14.7, -.1), (.1, 14.7, -.1), (0, 15.9, 0)], .06, 3), WHITE[1]), f.add(block((0, 13.65, .22), (1.9, .2, .22)), WHITE[1]), f.add(block((0, 14.05, 0), (1.9, .08, .3)), WHITE[1])


def far(f):
    shell_few(f, 7, ((-DRAUGHT, .35, RED[1], 0), (.35, 2.4, (1, 1, 1), 1)))
    e = HULL.edge(CARS_Y, -15.1, 15.1, 5) * WIDER
    f.add(quads(np.stack([e[:-1] * [-1, 1, 1], e[1:] * [-1, 1, 1], e[1:], e[:-1]], 1)), TREAD[1])
    for z0, z1 in ((-8.9, -4.1), (4.1, 8.9)):
        f.both(cube((5.54, CARS_Y, z0), (4.45, 5.9, z1), "-y +y"), (1, 1, 1), 1)
    for e in (1, -1):
        f.both(quads(np.array([(4.95 - .4, CARS_Y, e * 14.05), (4.95 + .4, CARS_Y, e * 14.05), (4.95 + .4, FOLK_Y, e * 9.95), (4.95 - .4, FOLK_Y, e * 9.95)])[:: e]), GREY[1])
    ramp_few(f, False), upper_few(f, False)
    f.add(tubes([(0, 11.6, 0)], [(0, 15.9, 0)], .16, 3), WHITE[1])


def distant(f):
    z, b = np.array([-15.1, -11, 11, 15.1]), np.array([4.4, 5.8, 5.8, 4.4])
    f.add(skin(np.stack([np.stack([b * .92, 0 * z - .2, z * .92], 1), np.stack([b, 0 * z + 2.4, z], 1)], 1)), (1, 1, 1), 1)
    f.add(cube((-5.0, 2.2, -8.9), (5.0, 5.9, 8.9), "-y +y"), (.25, .35, .45), 1), f.add(cube((-5.4, 5.8, -9.9), (5.4, ROOF_Y + .1, 9.9)), (.42, .44, .46)), f.add(cube((-2.3, ROOF_Y, -2.2), (2.3, 11.8, 2.2), "-y"), (.5, .5, .5))
    ramp_few(f, False)
