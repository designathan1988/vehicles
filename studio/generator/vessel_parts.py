"""What ships carry: rails, stairs, doors, panes, bitts, winches, anchors, propellers, boats, seats, containers. Sizes are those of people."""
import numpy as np
from vessel import *  # noqa: F403
from vessel import unit


def railing(v, node, path, high=1.05, look=WHITE, step=1.6, closed=False, bars=(.38, .72), r=.019):
    """Posts and bars along a line of feet."""
    q = np.asarray(path, float)
    q = np.concatenate([q, q[:1]]) if closed else q
    near, big = v.lod > 0, getattr(v, "big", False)  # a big ship is seen from farther away: fewer posts, fewer sides
    step = step * (1.35 if big else 1)
    feet = [q[0]]
    for a, b in zip(q[:-1], q[1:]):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / (step * ((3.2 if big else 2.2) if near else 1)))))
        feet += [a + (b - a) * i / k for i in range(1, k + 1)]
    feet = np.array(feet[:-1] if closed else feet)
    up = np.array([0, high, 0])
    v.add(node, look, tubes(feet, feet + up, r * (1.4 if near else 1), 3 if near else 4 if big else 5))
    line = q[:-1] if closed else q
    v.add(node, look, way(line + up, r * (1.7 if near else 1.25), 3 if near else 5 if big else 6, closed))
    for b in bars[1:] if near else bars:
        v.add(node, look, way(line + [0, b, 0], r * (1.2 if near else .62), 3 if near or big else 4, closed))


def stairs(v, node, foot, head, wide=.75, look=WHITE, rail=True, across=None, tread=GREY):
    """A steel stair from foot to head; both are the middle of its ends."""
    a, b = np.array(foot, float), np.array(head, float)
    run = (b - a) * [1, 0, 1]
    d = unit(run) if np.linalg.norm(run) > .01 else np.array([0, 0, 1.0])
    s = np.cross([0, 1.0, 0], d) if across is None else np.array(across, float)
    n = max(2, int(round((b[1] - a[1]) / .21)))
    if v.lod == 0:
        for i in range(1, n + 1):
            c = a + (b - a) * (i / n) - d * .12
            v.add(node, tread, leaf([c + s * k * (wide / 2 - .03) + d * h for k, h in ((1, -.125), (1, .125), (-1, .125), (-1, -.125))], .024))
            v.add(node, tread, quads([c - d * .125 + s * k * (wide / 2 - .03) + [0, h, 0] for k, h in ((1, -.012), (-1, -.012), (-1, .012), (1, .012))]))
    else:
        e = [a + s * wide / 2, a - s * wide / 2, b - s * wide / 2, b + s * wide / 2]
        v.add(node, tread, leaf(e))
    for k in (1, -1):
        o = s * k * wide / 2
        e = np.array([a + o - [0, .16, 0], b + o - [0, .16, 0], b + o + [0, .08, 0], a + o + [0, .08, 0]])
        v.add(node, look, leaf(e))
        if rail:
            up = np.array([0, .95, 0])
            r = .019
            posts = [0, .5, 1] if v.lod == 0 else [0, 1]
            v.add(node, look, tubes([a + o + (b - a) * q for q in posts], [a + o + (b - a) * q + up for q in posts], r, 4))
            v.add(node, look, tubes([a + o + up], [b + o + up], r * 1.2, 5 if v.lod == 0 else 3))
            if v.lod == 0:
                v.add(node, look, tubes([a + o + up * .5], [b + o + up * .5], r * .7, 4))


def ladder(v, node, foot, high, out=(0, 0, 1), wide=.42, look=WHITE, cage=False):
    a, o = np.array(foot, float), unit(np.array(out, float))
    s = np.cross([0, 1.0, 0], o)
    k = 3 if v.lod else 5
    v.add(node, look, tubes([a + s * wide / 2, a - s * wide / 2], [a + s * wide / 2 + [0, high, 0], a - s * wide / 2 + [0, high, 0]], .022, k))
    if v.lod == 0:
        y = np.arange(.3, high - .05, .3)
        c = a + np.array([0, 1.0, 0]) * y[:, None]
        v.add(node, look, tubes(c + s * wide / 2, c - s * wide / 2, .012, 4))
        if cage and high > 3:
            w = np.radians(np.linspace(0, 180, 7))
            hoops = np.arange(2.3, high + .9, .9)
            for h in hoops:
                v.add(node, look, way([a + [0, h, 0] + s * .36 * np.cos(x) + o * .70 * np.sin(x) for x in w], .016, 4))
            v.add(node, look, tubes([a + [0, hoops[0], 0] + s * .36 * np.cos(x) + o * .70 * np.sin(x) for x in w[1:-1:2]], [a + [0, hoops[-1], 0] + s * .36 * np.cos(x) + o * .70 * np.sin(x) for x in w[1:-1:2]], .014, 4))


def panes(v, node, frame, list_, wall=.10, rim=.055, glass=GLASS, trim=DARK, lit=True, deep=.45, corner=2, room=True):
    """Windows on a flat wall: (x, y, width, height, corner radius). Returns the holes that the wall needs."""
    holes = []
    for x, y, w, h, r in list_:
        if v.lod:
            q = rrect(w + rim, h + rim, 0, at=(x, y))
            v.add(node, ROOM if lit and room else trim, flat(frame, q, z=.004))
            v.add(node, glass, flat(frame, q, z=.02))
            continue
        hole, edge = rrect(w, h, r, corner, (x, y)), rrect(w + 2 * rim, h + 2 * rim, r + rim * .8, corner, (x, y))
        v.add(node, trim, between(frame, hole, edge, .014, .014))
        v.add(node, trim, side_of(frame, edge, 0, .014))
        v.add(node, trim, side_of(frame, hole, .014, -.05, inward=True))
        v.add(node, glass, flat(frame, hole, z=-.045))
        if room:
            back = rrect(w + .5, h + .3, 0, at=(x, y))
            v.add(node, ROOM if lit else DARK, flat(frame, back, z=-deep))
            v.add(node, steel(.10, .095, .085), between(frame, back, rrect(w, h, 0, at=(x, y)), -deep, -.05))
        holes.append(hole)
    return holes


def wall(v, node, frame, outer, holes=(), look=WHITE):
    v.add(node, look, flat(frame, outer, () if v.lod else holes))


def door(v, name, frame, x, y, w=.80, h=1.85, parent="vehicle", look=WHITE, hinge=-1, glass=True, moving=True, node=None, dogs=True, deep=1.1, deg=100):
    """A steel door with rounded corners on a flat wall, its sill at height y. hinge: -1 left or 1 right, seen from outside. Returns the hole it needs."""
    here = node or parent
    cy = y + h / 2
    hole = rrect(w, h, .13, 2, (x, cy))
    if v.lod and not moving:
        v.add(here, steel(*(np.array(look[1]) * .82)), flat(frame, rrect(w, h, 0, at=(x, cy)), z=.02))
        return hole
    if v.lod == 0 and not moving:  # a door that stays shut: leaf, frame and lever
        v.add(here, look, between(frame, rrect(w - .02, h - .02, .12, 2, (x, cy)), rrect(w + .14, h + .14, .2, 2, (x, cy)), .03, .05)), v.add(here, DARK, between(frame, rrect(w - .05, h - .05, .11, 2, (x, cy)), rrect(w - .02, h - .02, .12, 2, (x, cy)), .012, .03))
        v.add(here, look, flat(frame, rrect(w - .05, h - .05, .11, 2, (x, cy)), z=.02))
        if glass:
            c = (x, y + h * .76)
            v.add(here, STEEL, between(frame, rrect(.30, .30, .149, 3, c), rrect(.40, .40, .199, 3, c), .04, .024)), v.add(here, ("gloss_black", (.02, .025, .028)), flat(frame, rrect(.30, .30, .149, 3, c), z=.03))
        p0 = frame.at((x - hinge * (w / 2 - .11), y + .98), .03)
        v.add(here, CHROME, tubes([p0, p0 + frame.n * .055], [p0 + frame.n * .055, p0 + frame.n * .055 + frame.u * .17 * hinge], .013, 5))
        return hole
    if v.lod == 0:
        rim = rrect(w + .14, h + .14, .2, 2, (x, cy))
        v.add(here, look, between(frame, hole, rim, .05, .05))
        v.add(here, look, side_of(frame, rim, 0, .05))
        v.add(here, look, side_of(frame, hole, .05, -.10, inward=True))
        if deep and moving:
            back = rrect(w + 1.0, h + .1, 0, at=(x, cy))
            v.add(here, CREAM, between(frame, back, rrect(w, h, 0, at=(x, cy)), -deep, -.10))
            v.add(here, CREAM, flat(frame, back, z=-deep))
            v.add(here, CEILING, flat(frame, rrect(.5, .12, 0, at=(x, y + h - .12)), z=-deep + .01))
    else:
        v.add(here, DARK, flat(frame, hole, z=.004))
    n = v.node(name, frame.at((x + hinge * (w / 2 + .02), y + .02), .07), parent) if moving else here
    leaf = rrect(w - .02, h - .02, .12, 2, (x, cy))
    if v.lod == 0:
        soft = rrect(w - .05, h - .05, .105, 2, (x, cy))
        v.add(n, look, flat(frame, soft, z=.095))
        v.add(n, look, between(frame, soft, leaf, .095, .08))
        v.add(n, look, side_of(frame, leaf, .035, .08))
        v.add(n, steel(.55, .54, .50), flat(frame, soft, z=.035, back=True)), v.add(n, RUBBER, between(frame, leaf, soft, .035, .035) if False else side_of(frame, leaf, .025, .035))
        if glass:
            c = (x, y + h * .76)
            ring, pane = rrect(.40, .40, .199, 4, c), rrect(.30, .30, .149, 4, c)
            v.add(n, STEEL, between(frame, pane, ring, .115, .10)), v.add(n, STEEL, side_of(frame, ring, .094, .10))
            v.add(n, ("gloss_black", (.02, .025, .028)), flat(frame, pane, z=.108))
        s = -hinge
        a = frame.at((x + s * (w / 2 - .11), y + .98), .10)
        for z, back in ((.10, 1), (.035, -1)):
            f0, f1 = frame.at((x + s * (w / 2 - .11), y + .98), z), frame.at((x + s * (w / 2 - .11), y + .98), z + back * .055)
            v.add(n, CHROME, tubes([f0], [f1], .016, 6))
            v.add(n, CHROME, tubes([f1], [frame.at((x + s * (w / 2 - .27), y + .97), z + back * .055)], .012, 6, True))
        for k in (.22, .78):
            p0 = frame.at((x + hinge * (w / 2 + .01), y + h * k), .07)
            v.add(n, STEEL, tubes([p0 - frame.v * .07], [p0 + frame.v * .07], .022, 6, True))
        if dogs:
            for k in (.16, .5, .84):
                p0 = frame.at((x + s * (w / 2 + .035), y + h * k), .055)
                v.add(here, STEEL, tubes([p0, p0 + frame.n * .045], [p0 + frame.n * .05, p0 + frame.n * .045 + frame.v * .13], .013, 5, True))
        del a
    else:
        v.add(n, look, flat(frame, leaf, z=.08)), v.add(n, look, side_of(frame, leaf, .03, .08)), v.add(n, GREY, flat(frame, leaf, z=.03, back=True))
        if glass:
            v.add(n, ("gloss_black", (.02, .025, .028)), flat(frame, rrect(.3, .3, .1, 1, (x, y + h * .76)), z=.09))
    if moving:
        axis = frame.v * (1 if hinge > 0 else -1)
        v.parts += [dict(node=name, moves="hinge", axis=[round(float(c), 4) + 0.0 for c in axis], open_deg=deg, seconds=1.2)]
    return hole


def bitts(v, node, at, along=(0, 0, 1), size=1.0, look=DARK):
    """A pair of mooring posts."""
    at, d = np.array(at, float), unit(np.array(along, float))
    k = 5 if v.lod else 10
    s = np.cross([0, 1.0, 0], d)
    f = Frame(at + [0, .03, 0], d, -s if np.cross(d, -s)[1] > 0 else s)
    v.add(node, look, flat(f, rrect(1.15 * size, .5 * size, .06, 1)))
    v.add(node, look, side_of(f, rrect(1.15 * size, .5 * size, .06, 1), -.03, 0))
    for o in (-.33, .33):
        c = at + d * o * size
        r, h = .125 * size, .62 * size
        prof = [(0, h), (r * 1.18, h), (r * 1.25, h - .025), (r * 1.25, h - .06), (r, h - .085), (r, .02)]
        if v.lod:
            prof = [(0, h), (r * 1.2, h), (r, .02)]
        p, n, t = lathe(prof, k)
        turn = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.0]]).T  # x to y
        v.add(node, look, (p @ turn.T[:, :] if False else np.stack([p[:, 1], p[:, 0], -p[:, 2]], 1) + c, np.stack([n[:, 1], n[:, 0], -n[:, 2]], 1), t))


def fairlead(v, node, at, out, look=DARK, size=1.0):
    """A closed chock in a bulwark or at the deck's edge."""
    if v.lod:
        return
    f = Frame(np.array(at, float), np.cross([0, 1.0, 0], unit(np.array(out, float))), (0, 1, 0))
    inner, mid, outer = rrect(.34 * size, .22 * size, .10 * size, 3), rrect(.46 * size, .34 * size, .16 * size, 3), rrect(.60 * size, .46 * size, .2 * size, 3)
    for z, back in ((1, 1), (-1, -1)):
        q = [between(f, inner, mid, .05, .14), between(f, mid, outer, .14, .03)]
        for part in q:
            if back < 0:
                g = Frame(f.o, -f.u, f.v)
                part = between(g, inner, mid, .05, .14) if part is q[0] else between(g, mid, outer, .14, .03)
            v.add(node, look, part)
    v.add(node, look, side_of(f, inner, -.05, .05, inward=True))
    v.add(node, look, side_of(f, outer, -.03, .03))


def winch(v, node, at, along=(1, 0, 0), look=steel(.05, .16, .10), drums=2, chain=False, size=1.0):
    """A mooring winch: drums with rope on one shaft, side frames, motor and gear."""
    at, d = np.array(at, float), unit(np.array(along, float))
    s = np.cross(d, [0, 1.0, 0])
    m = np.stack([d, [0, 1.0, 0], -s])  # local x along the shaft
    if np.linalg.det(m) < 0:
        m[2] = -m[2]
    put = lambda q: (q[0] * size @ m + at, q[1] @ m, q[2])
    k = 5 if v.lod else 14
    x = -(.95 * drums + .75) / 2
    v.add(node, look, put(block((0, .06, 0), (.95 * drums + 1.5, .12, 1.25), "-y")))
    for i in range(drums):
        a = x + i * .95
        for e in (a, a + .80):
            v.add(node, look, put(move(lathe([(0, .02), (.46, .02), (.46, -.02)][:: 1] if v.lod else [(0, .02), (.46, .02), (.46, -.02), (0, -.02)], k), (e, .66, 0))))
        v.add(node, ROPE if not chain or i else IRON, put(move(lathe([(.20 + .10 * ((i + 1) % 2), .78), (.27 + .06 * ((i * 7) % 3) / 2, .02)], k), (a, .66, 0))))
        if v.lod == 0:
            for e in (a - .06, a + .86):
                v.add(node, look, put(cube((e - .025, .1, -.32), (e + .025, .72, .32), "-y")))
    g = x + drums * .95 + .02
    v.add(node, look, put(block((g + .20, .55, 0), (.36, .9, .80), "-y")))
    v.add(node, look, put(move(lathe([(0, .62), (.17, .62), (.19, .58), (.19, 0)], max(6, k - 4)), (g + .38, .66, 0))))
    v.add(node, look, put(move(lathe([(0, .30), (.21, .30), (.24, .27), (.15, .16), (.15, .08), (.24, .0), (0, 0)], k), (x - .42, .66, 0))))  # warping head


def anchor(v, node, at, out, look=IRON, size=1.0):
    """A stockless anchor drawn up into its pipe: flukes against the plating. out: the plating's outward way."""
    o = unit(np.array(out, float))
    f = Frame(np.array(at, float), np.cross([0, 1.0, 0], o), (0, 1, 0))
    b = lambda lo, hi: move(cube(lo, hi), scale=size)
    q = [b((-.13, .05, -.12), (.13, 1.45, .14)), b((-.62, -.18, -.16), (.62, .12, .22))]
    for s in (1, -1):
        g = np.array([[(s * .28, .0, -.10), (s * .28, .0, .20)], [(s * .60, .0, -.10), (s * .60, .0, .20)], [(s * .62, .55, .0), (s * .62, .55, .22)], [(s * .42, 1.22, .16), (s * .42, 1.22, .26)], [(s * .28, .55, .0), (s * .28, .55, .22)]], float) * size
        loop = np.concatenate([g, g[:1]])
        side = quads(np.stack([loop[:-1, 0], loop[1:, 0], loop[1:, 1], loop[:-1, 1]], 1))
        faces = [side, quads([g[0, 1], g[1, 1], g[2, 1], g[4, 1]]), quads([g[4, 1], g[2, 1], g[3, 1], g[3, 1]]), quads([g[4, 0], g[2, 0], g[1, 0], g[0, 0]])]
        faces = join(faces)
        if s < 0:
            faces = (faces[0], -faces[1], faces[2][:, ::-1])
        q.append(faces)
    for part in q:
        v.add(node, look, f.put(part))


def ring_plate(v, node, at, out, r, look, tube=.09, dark=True):
    """The rolled lip of a pipe that comes out through the plating."""
    o = unit(np.array(out, float))
    v.add(node, look, torus(at, r, tube, o, 8 if v.lod else 18, 4 if v.lod else 7))
    if dark:
        f = Frame(np.array(at, float), np.cross([0, 1.0, 0], o), (0, 1, 0))
        v.add(node, BLACK, flat(f, rrect(2 * r, 2 * r, r * .99, 3), z=.02))


def propeller(v, name, at, r, blades=4, look=BRONZE, pitch=.95, turn=1, parent="vehicle"):
    """Blades with twist, sweep and a real section; it turns about Z."""
    v.node(name, at, parent)
    at = np.array(at, float)
    hub = .19 * r
    k = 8 if v.lod else 18
    p, n, t = lathe([(0, r * .34), (hub * .45, r * .33), (hub * .85, r * .20), (hub, 0), (hub, -r * .22), (0, -r * .22)], k)
    tz = lambda q: np.stack([q[:, 1], q[:, 2], q[:, 0]], 1)
    v.add(name, look, (tz(p) * [1, 1, -1] + at, tz(n) * [1, 1, -1], t[:, ::-1]))
    span, chord = (3, 3) if v.lod else (9, 7)
    s = 1 - .88 * np.linspace(1, 0, span) ** 1.35
    c = np.linspace(-1, 1, chord)
    for b in range(blades):
        g = []
        for f in (1, -1):
            rows = []
            for q in s:
                rad = q * r
                wide = r * .37 * np.sqrt(max(1 - ((q - .62) / (.75 if q < .62 else .383)) ** 2, .012))
                slope = np.arctan2(pitch * 2 * r, 2 * np.pi * rad)
                thick = r * .035 * (1.15 - q) * np.sqrt(np.maximum(1 - c ** 2, 0)) * f
                along = c * wide + r * .10 * (q - .3) ** 2
                a = 2 * np.pi * b / blades + (along * np.cos(slope) - thick * np.sin(slope)) / max(rad, .15 * r) * turn
                z = -r * .10 + along * np.sin(slope) + thick * np.cos(slope)
                rows.append(np.stack([rad * np.cos(a), rad * np.sin(a), z], 1))
            g.append(sheet(np.array(rows), flip=(f * turn > 0)))
        turned = sum(np.einsum("ij,ij->i", p[t[:, 0]], np.cross(p[t[:, 1]], p[t[:, 2]])).sum() for p, n, t in g) < 0  # a closed blade tells by its volume which way is out
        for p, n, t in g:
            v.add(name, look, (p + at, -n, t[:, ::-1]) if turned else (p + at, n, t))
    v.parts += [dict(node=name, moves="spin", axis=[0, 0, 1], ratio=float(turn))]


def rudder(v, name, stock, low, high, ahead, behind, thick, look=OXIDE, parent="vehicle", rake=0.0):
    """A blade with a foil section; it turns about its upright stock."""
    v.node(name, stock, parent)
    st = np.array(stock, float)
    m = 5 if v.lod else 11
    c = (1 - np.cos(np.linspace(0, np.pi, m))) / 2
    foil = lambda q: 2.97 * np.sqrt(q) - 1.26 * q - 3.52 * q ** 2 + 2.84 * q ** 3 - 1.03 * q ** 4
    long = ahead + behind
    side = np.stack([foil(c) * thick / 2, ahead - c * long], 1)
    ring = np.concatenate([side, (side * [-1, 1])[-2:0:-1]])
    rows = []
    for y, k in ((low, .86), (low + .06 * (high - low), .94), (high, 1.0)):
        rows.append(np.stack([ring[:, 0] * k, np.full(len(ring), y), ring[:, 1] * k + rake * (high - y)], 1))
    g = np.array(rows + []) + [st[0], 0, st[2]]
    g = np.concatenate([g, g[:, :1]], 1)
    part = sheet(g, sharp=50)
    mid = part[0].mean(0)
    if ((part[0] - mid) * part[1])[:, 0].sum() < 0:
        part = sheet(g, flip=True, sharp=50)
    v.add(name, look, part)
    for j, up in ((0, False), (2, True)):
        r = g[j, :-1]
        f = Frame((0, r[0, 1], 0), (0, 0, 1), (1, 0, 0))
        v.add(name, look, flat(f, r[:, [2, 0]], back=not up))
    v.parts += [dict(node=name, moves="steer", axis=[0, 1, 0], ratio=1.0)]


def lifebuoy(v, node, at, out, r=.30):
    o = unit(np.array(out, float))
    p, n, t = torus(at, r, .055, o, 8 if v.lod else 16, 3 if v.lod else 6)
    z = o
    x = unit(np.cross((0, 1, 0), z))
    d = p - np.array(at, float)
    a = np.degrees(np.arctan2(d @ np.cross(z, x), d @ x)) % 90
    c = np.where(((a > 33) & (a < 57))[:, None], WHITE[1], ORANGE[1])
    v.add(node, ORANGE, (p, n, t), c)


def raft(v, node, at, along=(1, 0, 0), long=1.25, r=.32):
    """A life raft in its white drum on a cradle."""
    at, d = np.array(at, float), unit(np.array(along, float))
    k = 7 if v.lod else 11
    p, n, t = lathe([(0, long / 2), (r * .82, long / 2), (r, long / 2 - .08), (r, -long / 2 + .08), (r * .82, -long / 2), (0, -long / 2)], k)
    s = np.cross([0, 1.0, 0], d)
    m = np.stack([d, [0, 1.0, 0], -s])
    m[2] *= np.sign(np.linalg.det(m))
    v.add(node, WHITE, (p @ m + at + [0, r + .16, 0], n @ m, t))
    if v.lod == 0:
        for e in (-.32, .32):
            v.add(node, DARK, torus(at + d * e * long + [0, r + .16, 0], r + .008, .014, d, 11, 3))
            c = at + d * e * long
            v.add(node, GREY, tubes([c + s * .30, c - s * .30], [c + s * .22 + [0, .26, 0], c - s * .22 + [0, .26, 0]], .025, 5))


def drop_boat(v, node, at, down=32.0, long=6.4, wide=2.5, look=ORANGE):
    """A free-fall lifeboat on its slide, nose down towards -Z. at: the middle of the boat."""
    a = np.radians(down)
    f, up = np.array([0, -np.sin(a), -np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)])
    m = np.stack([np.cross(up, f), up, f])
    at = np.array(at, float)
    put = lambda q: (q[0] @ m + at, q[1] @ m, q[2])
    near = v.lod > 0
    z = np.linspace(-1, 1, 7 if near else 17)
    w = np.radians(np.linspace(0, 360, 11 if near else 25)[:-1])
    rows = []
    for q in z:
        full = (1 - abs(q) ** (3.4 if q < 0 else 2.6)) ** .5 if abs(q) < 1 else 0.02
        sx, sy = np.cos(w), np.sin(w)
        x = np.sign(sx) * np.abs(sx) ** .8 * wide / 2 * full
        y = np.where(sy > 0, np.abs(sy) ** .75 * 1.05, -np.abs(sy) ** .85 * 1.0) * (full * .8 + .2) * (1 - .10 * (q > .5) * (sy > 0))
        rows.append(np.stack([x, y, np.full(len(w), q * long / 2)], 1))
    g = np.array(rows)
    g = np.concatenate([g, g[:, :1]], 1)
    part = sheet(g)
    if (part[0][:, 0] * part[1][:, 0]).sum() < 0:
        part = sheet(g, flip=True)
    v.add(node, look, put(part))
    # rubbing band, tower of the helmsman, panes and hatch
    v.add(node, steel(.55, .55, .53), put(way([(s * wide * .505 * np.sqrt(max(1 - abs(q) ** 2.8, .02)), 0, q * long / 2) for s in (1,) for q in np.linspace(-.97, .97, 5 if near else 15)], .05, 4)))
    v.add(node, steel(.55, .55, .53), put(way([(-wide * .505 * np.sqrt(max(1 - abs(q) ** 2.8, .02)), 0, q * long / 2) for q in np.linspace(-.97, .97, 5 if near else 15)], .05, 4)))
    tower = join([block((0, 1.22, -long * .27), (1.0, .55, 1.2), "-y")])
    v.add(node, look, put(tower))
    glass = ("gloss_black", (.015, .02, .024))
    v.add(node, glass, put(join([block((0, 1.27, -long * .27), (1.02, .26, .9)), block((0, 1.27, -long * .27), (.8, .26, 1.22))])))
    for q in (-.05, .25, .5):
        v.add(node, glass, put(join([block((s * wide * .437, .52, q * long / 2), (.10, .22, .46)) for s in (1, -1)])))
    # the slide
    bottom = -1.08
    beam = steel(.60, .61, .60)
    for s in (.62, -.62):
        v.add(node, beam, put(cube((s - .08, bottom - .26, -long * .60), (s + .08, bottom - .02, long * .56))))
    if not near:
        for q in np.linspace(-.5, .5, 6):
            v.add(node, beam, put(block((0, bottom - .20, q * long), (1.2, .10, .12))))
    return [at + np.array([s * .62, bottom - .2, q * long]) @ m for s in (1, -1) for q in (-.50, .35)]


def radar(v, name, at, parent="vehicle", wide=2.2, look=WHITE):
    """A scanner that turns on its gearbox."""
    at, k = np.array(at, float), min(1.0, max(.5, wide / 2.2))
    v.add(parent if parent in v.nodes else "vehicle", look, join([block(at - [0, .20 * k, 0], (.34 * k, .30 * k, .44 * k)), tubes([at - [0, .06 * k, 0]], [at + [0, .02, 0]], .07 * k, 8)]))
    v.node(name, at)
    x = wide / 2
    ring = np.array([(-.09, .02), (.09, .02), (.11, .08), (.06, .20), (-.06, .20), (-.11, .08)]) * k
    a = np.stack([np.stack([np.full(6, s * x), ring[:, 1], ring[:, 0]], 1) for s in (-1, 1)])
    a = np.concatenate([a, a[:, :1]], 1)
    part = sheet(a, sharp=30)
    if (part[1][:, 1] * (part[0][:, 1] - .1 * k)).sum() < 0:
        part = sheet(a, flip=True, sharp=30)
    v.add(name, look, (part[0] + at, part[1], part[2]))
    for s in (1, -1):
        e = Frame(at + [s * x, 0, 0], (0, 0, -s), (0, 1, 0))
        v.add(name, look, flat(e, ring * [-s, 1]))
    v.parts += [dict(node=name, moves="spin", axis=[0, 1, 0], ratio=1.0)]


def nav_lamp(v, node, at, out, look, size=1.0, shade=DARK):
    """A navigation lamp: a drum of glass between two caps, with its screen behind."""
    at, o = np.array(at, float), np.array(out, float)
    k = 5 if v.lod else 12
    s = size
    up = lambda q: (np.stack([q[0][:, 1], q[0][:, 0], -q[0][:, 2]], 1) * s + at, np.stack([q[1][:, 1], q[1][:, 0], -q[1][:, 2]], 1), q[2])
    v.add(node, look, up(lathe([(.075, .09), (.085, .05), (.085, -.05), (.075, -.09)], k)))
    v.add(node, shade, up(lathe([(0, .15), (.09, .12), (.09, .09), (.0, .09)], k)))
    v.add(node, shade, up(lathe([(0, -.09), (.09, -.09), (.09, -.14), (0, -.14)], k)))
    if np.linalg.norm(o) > 0 and not v.lod:
        o = unit(o)
        side = np.cross([0, 1.0, 0], o)
        c = at - o * .12 * s
        e = Frame(c, side, (0, 1, 0))
        v.add(node, shade, join([flat(e, rrect(.34 * s, .40 * s, 0)), flat(e, rrect(.34 * s, .40 * s, 0), z=-.02, back=True)]))


def flood(v, node, at, to, look=lamp("low"), size=1.0):
    """A deck floodlight on a bracket."""
    at, d = np.array(at, float), unit(np.array(to, float))
    f = Frame(at, np.cross([0, 1.0, 0], d), (0, 1, 0))
    q, b = rrect(.42 * size, .30 * size, .04, 1), rrect(.26 * size, .18 * size, .03, 1)
    v.add(node, look, flat(f, rrect(.37 * size, .25 * size, .03, 1), z=.012))
    v.add(node, DARK, between(f, rrect(.37 * size, .25 * size, .03, 1), q, .012, .02))
    v.add(node, DARK, between(f, q, b, .02, -.18)), v.add(node, DARK, flat(f, b, z=-.18, back=True))


def vent(v, node, at, r=.22, high=.95, look=WHITE):
    """A mushroom ventilator."""
    k = 7 if v.lod else 14
    p, n, t = lathe([(0, high + .10), (r * 1.1, high + .05), (r * 1.6, high - .05), (r * 1.6, high - .16), (r * 1.05, high - .16), (r, high - .16), (r, 0)], k)
    v.add(node, look, (np.stack([p[:, 1], p[:, 0], -p[:, 2]], 1) + at, np.stack([n[:, 1], n[:, 0], -n[:, 2]], 1), t))


def gooseneck(v, node, at, out=(1, 0, 0), r=.07, high=.8, look=WHITE):
    if v.lod:
        return
    at, o = np.array(at, float), unit(np.array(out, float))
    a = np.radians(np.linspace(0, 180, 7))
    v.add(node, look, way([at, *[at + [0, high, 0] + o * (.16 - .16 * np.cos(x)) + np.array([0, .16, 0]) * np.sin(x) for x in a], at + [0, high - .12, 0] + o * .32], r, 7))


def locker(v, node, at, size=(1.2, .9, .6), look=WHITE):
    v.add(node, look, block(np.array(at, float) + [0, size[1] / 2, 0], size, "-y"))
    if v.lod == 0:
        v.add(node, look, block(np.array(at, float) + [0, size[1] + .02, 0], (size[0] + .06, .05, size[2] + .06), "-y"))


def coil(v, node, at, r=.42, turns=4, look=ROPE):
    if v.lod:
        v.add(node, look, torus(np.array(at, float) + [0, .10, 0], r * .8, .10, (0, 1, 0), 9, 4))
        return
    for i in range(turns):
        v.add(node, look, torus(np.array(at, float) + [0, .04 + .06 * i, 0], r - .05 * (i % 2), .038, (0, 1, 0), 14, 4))


def chair(v, node, at, look=("leather", (1, 1, 1)), face=1, arms=True):
    """A helmsman's chair. at: the hip point."""
    x, y, z = at
    b = lambda lo, hi: cube((lo[0], lo[1], lo[2] * face), (hi[0], hi[1], hi[2] * face))
    from forms import box
    k = 0 if v.lod else 1
    soft = (lambda size, a, r: block(a, size)) if v.lod else (lambda size, a, r: box(size, r, 1 if getattr(v, 'big', False) else 2, a))
    v.add(node, look, move(soft((.52, .13, .52), (0, -.13, .12 * face), .05), (x, y, z)))
    p, n, t = soft((.50, .74, .12), (0, .30, 0), .05)
    r = spin("x", -10 * face)
    v.add(node, look, (p @ r.T + [x, y - .02, z - .17 * face], n @ r.T, t))
    p, n, t = soft((.30, .20, .10), (0, .78, 0), .04)
    v.add(node, look, (p @ r.T + [x, y - .02, z - .17 * face], n @ r.T, t))
    if arms and k:
        for s in (1, -1):
            v.add(node, DARK, move(soft((.07, .05, .38), (s * .31, .10, .06 * face), .02), (x, y, z)))
            v.add(node, STEEL, tubes([(x + s * .31, y - .16, z + .05 * face)], [(x + s * .31, y + .08, z + .05 * face)], .016, 6))
    if k:  # a foot rest at the height that the seated pose needs
        v.add(node, STEEL, way([(x - .20, y - .50, z + .02 * face), (x - .20, y - .50, z + .52 * face), (x + .20, y - .50, z + .52 * face), (x + .20, y - .50, z + .02 * face)], .016, 6))
    return b


def bench(v, node, at, seats=3, face=1, look=("fabric", (1, 1, 1)), pitch=.48, frame_look=steel(.46, .47, .48), floor=.54):
    """A row of joined passenger seats. at: the hip point of the row's middle; floor: how far below the hips the floor is."""
    x, y, z = at
    wide = pitch * seats
    if v.lod:
        v.add(node, look, join([cube((x - wide / 2, y - .13, z - .22 * face), (x + wide / 2, y - .05, z + .26 * face), "-y"), cube((x - wide / 2, y - .1, z - .28 * face), (x + wide / 2, y + .62, z - .20 * face), "-y")]))
        return
    for i in range(seats):
        c = x - wide / 2 + pitch * (i + .5)
        w = pitch - .03
        # one bent shell: seat and back in one line, soft edges by the normals
        line = np.array([(.30, -.12), (.285, -.055), (.24, -.035), (.05, -.06), (-.14, -.075), (-.205, -.03), (-.235, .10), (-.29, .55), (-.315, .74), (-.335, .79), (-.36, .77)])
        g = np.array([[(c + s * w / 2 * k, y + q[1] - (.02 if abs(s) > .9 else 0), z + q[0] * face) for s, k in ((-1, 1), (-.82, 1), (0, 1), (.82, 1), (1, 1))] for q in line])
        part = sheet(g, flip=face < 0)
        if part[1][len(part[1]) // 3][1] < 0 and part[1][:, 1].sum() < 0:
            part = sheet(g, flip=face > 0)
        v.add(node, look, part)
        back = line + np.array([(-.03, -.02)])
        back[-2], back[-1] = line[-1] + (0, -.02), line[-1]
        g = np.array([[(c + s * w / 2, y + q[1], z + q[0] * face) for s in (-1, 1)] for q in back])
        part = sheet(g, flip=face > 0)
        if part[1][:, 1].sum() > 0:
            part = sheet(g, flip=face < 0)
        v.add(node, frame_look, part)
        for s in (1, -1):  # the edges between the two
            e = [np.array([(c + s * w / 2, y + q[1] - (.02 if k == 0 else 0), z + q[0] * face) for q in l]) for k, l in enumerate((line, back))]
            q = np.stack([e[0][:-1], e[0][1:], e[1][1:], e[1][:-1]], 1)
            v.add(node, frame_look, quads(q if quads(q)[1][:, 0].sum() * s > 0 else q[:, ::-1]))
    v.add(node, frame_look, cube((x - wide / 2, y - .20, z - .06), (x + wide / 2, y - .14, z + .04)))
    legs = np.array([(x + s * wide * .36, y - floor, z - .01) for s in (1, -1)])
    v.add(node, frame_look, tubes(legs, legs + [0, floor - .17, 0], .028, 6))
    v.add(node, frame_look, cubes(legs + [0, .01, 0], (.10, .02, .34), "-y"))


def wiper(v, name, foot, tip, out, parent="vehicle"):
    a, b, o = (np.array(q, float) for q in (foot, tip, out))
    v.node(name, a, parent)
    if v.lod:
        return
    v.add(name, DARK, tubes([a, a + (b - a) * .45 + o * .02], [b, b], .010, 4))
    v.add(name, DARK, tubes([a - o * .05], [a + o * .02], .03, 6, True))


# ------------------------------------------------------------------------------------------------ containers
COLOURS = {"oxide": (.23, .045, .028), "ocean": (.012, .070, .19), "leaf": (.020, .13, .050), "orange": (.60, .13, .012), "cream": (.62, .60, .53), "slate": (.075, .085, .095), "teal": (.010, .15, .16), "yellow": (.60, .34, .02)}
SIGNS = {"oxide": ("carga", (.72, .73, .72), 7.2, 5.0), "ocean": ("carga_c", (.70, .71, .70), 6.2, 3.9), "orange": ("carga_b", (.72, .73, .72), 3.0, 2.2), "cream": ("carga_c", (.02, .08, .22), 6.2, 3.9), "teal": ("carga_b", (.72, .72, .66), 3.0, 2.2)}
WIDE, HIGH, LONG = 2.438, 2.591, {40: 12.192, 20: 6.058}


def container(v, mesh, feet, colour):
    """One shared mesh: origin at the middle of its floor, doors towards -Z."""
    c = np.array(COLOURS[colour])
    look, dark = steel(*c), steel(*(c * .62))
    X, H, L = WIDE / 2, HIGH, LONG[feet] / 2
    v.shared[mesh] = True
    if v.lod:
        n = {40: 5, 20: 3}[feet]
        z = np.linspace(-L, L, n + 1)
        for s in (1, -1):
            q = [[(s * X, y0, a if s < 0 else b), (s * X, y0, b if s < 0 else a), (s * X, y1, b if s < 0 else a), (s * X, y1, a if s < 0 else b)] for y0, y1 in ((0, H),) for a, b in zip(z[:-1], z[1:])]
            p, m, t = quads(q)
            v.add(mesh, look, (p, m, t), np.repeat(np.where(np.arange(n)[:, None] % 2, c, c * .72), 4, 0))
            if colour in SIGNS:
                name, ink, w40, w20 = SIGNS[colour]
                v.add(mesh, ("livery", ink), sticker(Frame((s * X, H * .62, 0), (0, 0, -s), (0, 1, 0)), name, w40 if feet == 40 else w20, z=.02))
        v.add(mesh, look, cube((-X, 0, -L), (X, H, L), "+x -x -y -z"))
        v.add(mesh, dark, cube((-X, 0, -L), (X, H, L), "+x -x -y +z +y"))
        return
    post, sill, top, inset = .11, .15, .07, .036
    def ridged(frame, wide, y0, y1, periods, deep):
        """Folded plate between two posts: the shade of a trapezoid from two leaning faces and smooth corners."""
        x = np.linspace(-wide / 2, wide / 2, periods * 2 + 1)
        z = np.where(np.arange(len(x)) % 2, -deep, 0) - .008
        g = np.stack([frame.at(np.stack([x, np.full(len(x), y)], 1), z) for y in (y0, y1)], 1)
        k = np.stack([g[:-1, 0], g[1:, 0], g[1:, 1], g[:-1, 1]], 1)
        p, n, t = quads(k)
        n = unit(n * .8 + frame.n * .2)
        shade = np.where((np.arange(len(x)) % 2)[:, None], c * .55, c)
        s = np.stack([shade[:-1], shade[1:], shade[1:], shade[:-1]], 1).reshape(-1, 3)
        return (p, n, t), s
    def rimmed(frame, wide, look_):
        w, h = rrect(wide, H, 0, at=(0, H / 2)), rrect(wide - 2 * post, H - sill - top, 0, at=(0, sill + (H - sill - top) / 2))
        v.add(mesh, look_, flat(frame, w, [h]))
    for s in (1, -1):
        f = Frame((s * X, 0, 0), (0, 0, -s), (0, 1, 0))
        rimmed(f, 2 * L, look)
        part, tint = ridged(f, 2 * (L - post), sill, H - top, {40: 27, 20: 13}[feet], inset)
        v.add(mesh, look, part, tint)
        if colour in SIGNS:
            name, ink, w40, w20 = SIGNS[colour]
            v.add(mesh, ("livery", ink), sticker(Frame(f.o + [0, H * .62, 0], f.u, f.v), name, w40 if feet == 40 else w20, z=.003))
    f = Frame((0, 0, L), (1, 0, 0), (0, 1, 0))
    rimmed(f, 2 * X, look)
    part, tint = ridged(f, 2 * (X - post), sill, H - top, 6, inset)
    v.add(mesh, look, part, tint)
    v.add(mesh, look, cube((-X, H - .02, -L), (X, H, L), "+x -x -y +z -z"))
    v.add(mesh, dark, cube((-X, 0, -L), (X, .02, L), "+x -x +y +z -z"))
    # doors
    f = Frame((0, 0, -L), (-1, 0, 0), (0, 1, 0))
    rimmed(f, 2 * X, look)
    for s in (1, -1):
        w = X - post
        v.add(mesh, look, flat(f, rrect(w - .015, H - sill - top - .02, 0, at=(s * w / 2, sill + (H - sill - top) / 2)), z=-.02))
        for k in (.28, .72):
            x = s * w * k
            v.add(mesh, steel(.40, .41, .42), join([side_of(f, [(x - .02, sill - .04), (x + .02, sill - .04), (x + .02, H - top + .02), (x - .02, H - top + .02)], -.02, .03), flat(f, [(x - .02, sill - .04), (x + .02, sill - .04), (x + .02, H - top + .02), (x - .02, H - top + .02)], z=.03)]))
            v.add(mesh, steel(.40, .41, .42), flat(f, rrect(.34, .035, 0, at=(x - s * .10, 1.15)), z=.034))
    v.add(mesh, BLACK, flat(f, rrect(.02, H - sill - top, 0, at=(0, sill + (H - sill - top) / 2)), z=-.015))
    v.add(mesh, steel(.70, .70, .68), flat(f, rrect(.42, .09, 0, at=(-X * .52, H - .50)), z=-.01))
