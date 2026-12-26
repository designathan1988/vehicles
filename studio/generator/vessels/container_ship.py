"""Tucumã 900: a container ship of 140 m for the harbour of a city. y = 0 is the waterline at her draught."""
import numpy as np
from vessel import *  # noqa: F403
from vessel_parts import *  # noqa: F403
from vessel import unit

ID, NAME, BRAND, BASE = "tucuma_900", "Tucumã 900", "Estaleiro Guaraúna", "container_ship"
PORT = "PORTO VENTURA"
DRAUGHT, DECK_Y, FORE_Y, HOUSE_Z = 7.4, 4.2, 7.3, (-56.3, -45.6)
BAYS = [42.6 - 13.24 * i for i in range(7)]
ROWS = [6, 8, 8, 8, 8, 8, 8]
TIERS = [2, 3, 3, 4, 4, 4, 4]
BASE_Y = 6.62  # floor of the first tier
HULL = Hull(half=11.4, keel=-DRAUGHT, bilge=2.3,
            stem=[(-7.4, 61.5), (-6.2, 63.6), (-3, 64.5), (0, 64.6), (4.2, 66.4), (7.5, 68.6), (9.5, 70)],
            stern=[(-7.4, -57.6), (-6, -58.3), (-3.2, -58.9), (-1.6, -61), (-.5, -64.5), (.4, -68.4), (1.2, -69.8), (1.8, -70), (10, -70)],
            entry=[(-7.4, 54), (-4, 60), (0, 60), (2, 48), (4.2, 36), (7.5, 28), (9.5, 24)], run=[(-7.4, 54), (-4, 50), (-1, 42), (1, 34), (4.2, 26), (10, 24)],
            full_f=[(-7.4, .9), (0, .95), (4.2, .74), (9.5, .56)], full_a=[(-7.4, 1.05), (-3, .92), (0, .62), (4.2, .55), (10, .55)],
            transom=[(-7.4, 0), (-.5, 0), (.3, .22), (1.2, .60), (2.5, .80), (4.2, .87), (10, .87)], bulb=(-4.25, 3.1, 60.0, 7.9, 1.75))
TOP = table([47.0, 48.0, 49.0, 50.2, 51.5, 53.0, 60, 70.1], [4.2, 4.5, 5.6, 7.1, 7.9, 8.25, 8.55, 9.3])
FORE = lambda z: FORE_Y + np.maximum(np.asarray(z, float) - 50, 0) * .040  # the raised deck ahead climbs a little
RED, STRIPE = steel(.24, .035, .022), steel(.74, .75, .74)
HATCH, MAST = steel(.20, .045, .030), steel(.72, .73, .72)
UP = (0, 1, 0)


def hull(v):
    near = v.lod > 0
    v.node("hull")
    cols = 24 if near else 90
    bands = [(-DRAUGHT, .55, (12 if near else 30), RED, None, None), (.55, .85, 2, STRIPE, None, None), (.85, DECK_Y, (3 if near else 8), PAINT, None, None), (DECK_Y, 0, (4 if near else 9), PAINT, 47.0, TOP)]
    for y0, y1, rows, look, z0, top in bands:
        if y0 == -DRAUGHT:  # rows gather at the bilge and at the counter
            r = np.unique(np.concatenate([np.linspace(0, .28, rows // 3 + 1) ** 1.3 * .28 ** -.3, np.linspace(.28, 1, rows - rows // 3)]))
        else:
            r = rows
        g = HULL.band(y0, y1, r, cols if top is None else (14 if near else 40), z0, top)
        p, n, t = skin(g, sharp=70)
        p, n, t = thin(p, n, t, .08 if near else .010, .02 if near else .04, options=4 | 1)
        if look is PAINT:
            tint = weathered(p, (1, 1, 1), .05) * (1 - .12 * np.clip((1.9 - p[:, 1]) / 1.2, 0, 1))[:, None]
        else:
            tint = weathered(p, look[1], .10 if look is RED else .04)
        v.add("hull", look, (p, n, t), tint)
    z = np.linspace(-58, 63, 16 if near else 40)
    bottom = np.stack([HULL.half(-DRAUGHT, z), np.full(len(z), -DRAUGHT), z], 1)
    v.add("hull", RED, deck_plate(bottom, up=False))
    for y0, y1, look, k in ((-.45, .55, RED, 6), (.55, .85, STRIPE, 2), (.85, DECK_Y, PAINT, 5)):  # transom
        y = np.linspace(y0, y1, min(k, 3) if near else k)
        b, z = HULL.half(y, HULL.stern(y) + 1e-6), HULL.stern(y)
        g = np.stack([np.stack([b * q, y, z], 1) for q in (-1, 0, 1)])
        part = sheet(g)
        v.add("hull", look, part if part[1][:, 2].sum() < 0 else sheet(g, flip=True))
    v.add("hull", DECK, deck_plate(HULL.edge(DECK_Y, -70, 50.3, 14 if near else 44)))
    q = 1 - (1 - np.linspace(0, 1, 8 if near else 20)) ** 1.4
    def fore_line(high, z0):  # from z0 to the stem at a height that changes with z
        z = z0 + 0 * q
        for _ in range(20):
            z = z0 + (HULL.stem(high(z)) - z0) * q
        return np.stack([HULL.half(high(z), z), high(z), z], 1)
    fore = fore_line(FORE, 50.0)
    fore[:, 0] = np.maximum(fore[:, 0] - .10, 0)
    fore[:, 2] -= .10 * (fore[:, 0] < 1.5)
    v.add("hull", DECK, deck_plate(fore))
    b = HULL.half(DECK_Y, 50.2)
    v.add("hull", WHITE, quads([(b, DECK_Y, 50.0), (-b, DECK_Y, 50.0), (-b, FORE_Y, 50.0), (b, FORE_Y, 50.0)]))
    # bulwark: inner face, cap and stays
    outer, foot = fore_line(TOP, 51.2), fore_line(FORE, 51.2)
    shrink = lambda e, k: np.stack([np.maximum(e[:, 0] - k, 0), e[:, 1], e[:, 2] - k * .5 * (e[:, 0] < 1.5)], 1)
    inner, foot = shrink(outer, .16), shrink(foot, .12)
    for a, c, axis, sign in ((inner, foot, 0, -1), (outer, inner, 1, 1)):
        g = np.stack([a, c], 1)
        part = sheet(g)
        if part[1][:, axis].sum() * sign < 0:
            part = sheet(g, flip=True)
        v.both("hull", WHITE, part)
    if not near:
        for i in range(1, 17):
            a, c = inner[i], foot[i]
            d = c - [min(.55, c[0]), 0, 0]
            tri = np.array([a, c, d, d])
            v.both("hull", WHITE, leaf(tri[[0, 1, 2, 2]]))
    v.both("hull", PAINT, way(HULL.edge(DECK_Y - .03, -69.9, 48.5, 8 if near else 40), .075, 3 if near else 5))  # rolled edge of the deck
    marks(v)


def on_hull(q, t, z, y, side, uv=None):
    """Lays flat things on the shell around a place; q in metres as one reads them."""
    p = np.zeros((len(q), 3))
    p[:, 1], p[:, 2] = y + q[:, 1], z - q[:, 0] * side
    b, e = HULL.half(p[:, 1], p[:, 2]), 1e-2
    n = unit(np.stack([np.ones(len(q)), -(HULL.half(p[:, 1] + e, p[:, 2]) - b) / e, -(HULL.half(p[:, 1], p[:, 2] + e) - b) / e], 1))
    p[:, 0] = b
    p = p + n * .025
    if side < 0:
        p, n = p * [-1, 1, 1], n * [-1, 1, 1]
    g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    t = np.where(((g * n[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t)
    return (p, n, t) if uv is None else (p, n, t, uv)


def marks(v):
    import signs
    ink, near = steel(.74, .75, .74), v.lod > 0
    for s in (1, -1):
        p, n, t, uv = signs.quad((0, 0, 0), (1, 0, 0), UP, 8.6, signs.mark("navio"), across=6 if near else 16, along=1 if near else 3)
        v.add("hull", ("livery", (.74, .75, .74)), on_hull(p[:, :2], t, 57.4, 6.35, s, uv))
        p, n, t, uv = signs.quad((0, 0, 0), (1, 0, 0), UP, 21.0, signs.mark("carga"), across=4)
        v.add("hull", ("livery", (.74, .75, .74)), on_hull(p[:, :2], t, 0, 2.45, s, uv))
    v.add("hull", ("livery", (.74, .75, .74)), sticker(Frame((0, 3.10, -70.0), (-1, 0, 0), UP), "navio", 7.0, z=.02))
    if near:
        return
    v.add("hull", ink, write(Frame((0, 2.05, -70.0), (-1, 0, 0), UP), PORT, .36, z=.02, fine=1))
    lines = []  # welded seams of the plating
    for z in np.arange(-63, 50, 9.0):
        y = np.linspace(.9, DECK_Y - .12, 4)
        lines += [((-.012, a, z), (.012, a, z), (.012, b, z), (-.012, b, z)) for a, b in zip(y[:-1], y[1:])]
    for z0 in np.arange(-63, 52, 4.5):
        lines.append(((-2.25, 2.55, z0 + 2.25), (2.25, 2.55, z0 + 2.25), (2.25, 2.572, z0 + 2.25), (-2.25, 2.572, z0 + 2.25)))
    for q in lines:
        q = np.array(q)
        for s in (1, -1):
            p, m, t = on_hull(np.stack([q[:, 0], q[:, 1]], 1), np.array([[0, 1, 2], [0, 2, 3]]), q[0, 2], 0, s)
            v.add("hull", ("paint", (.72, .72, .72)), (p - m * .015, m, t))
    n = 20
    ring = np.array([(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)])
    i, j = np.arange(n), (np.arange(n) + 1) % n
    hoop = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    bar = lambda w, h: (np.array([(-w, -h), (w, -h), (w, h), (-w, h)]), np.array([[0, 1, 2], [0, 2, 3]]))
    for s in (1, -1):
        for z, lo in ((61.0, 1), (3.4, 1), (-56.6, 2)):  # draught marks, one figure a metre
            for m in range(lo, 10):
                q, t = words(str(m) + "M", .22, fine=0)
                v.add("hull", ink, on_hull(q, t, z, m - DRAUGHT + .11, s))
        v.add("hull", ink, on_hull(np.concatenate([ring * .30, ring * .24]), hoop, -14, 1.35, s)), v.add("hull", ink, on_hull(*bar(.46, .025), -14, 1.35, s))  # load line
        v.add("hull", ink, on_hull(np.concatenate([ring * .42, ring * .35]), hoop, 52.2, 1.75, s))  # sign over the thruster
        for a in (45, 135):
            c, d = np.cos(np.radians(a)), np.sin(np.radians(a))
            q, t = bar(.38, .035)
            v.add("hull", ink, on_hull(q @ np.array([[c, d], [-d, c]]), t, 52.2, 1.75, s))
        y, z = -5.1, 52.2
        b = HULL.half(y, z)
        ring_plate(v, "hull", (s * (b + .02), y, z), (s, -.15, .25), .85, RED, .05)
        for h in (-.45, -.15, .15, .45):
            w = np.sqrt(.8 ** 2 - h ** 2)
            v.add("hull", RED, tubes([(s * (HULL.half(y + h, z - w) + .03), y + h, z - w)], [(s * (HULL.half(y + h, z + w) + .03), y + h, z + w)], .03, 4))
        for z, y in ((-50, 1.6), (-47.5, 1.5), (-52.8, 1.9), (30, 2.4)):  # outlets
            b = HULL.half(y, z)
            v.add("hull", IRON, tubes([(s * (b - .1), y, z)], [(s * (b + .10), y - .02, z)], .11, 8, True))
        for z in np.arange(-50, 50, 9.0):  # zinc anodes
            v.add("hull", STEEL, block((s * (HULL.half(-6.0, z) + .02), -6.0, z), (.10, .14, .9)))


def below(v):
    propeller(v, "propeller", (0, -4.75, -60.3), 2.45, 4 if v.lod else 5, pitch=.9)
    p, n, t = lathe([(0, 1.0), (.47, .95), (.52, .3), (.75, -1.8), (.9, -4)], 8 if v.lod else 20)
    v.add("hull", RED, (np.stack([p[:, 1], p[:, 2] - 4.75, p[:, 0] * -1 - 58.9], 1), np.stack([n[:, 1], n[:, 2], -n[:, 0]], 1), t[:, ::-1]))
    rudder(v, "rudder", (0, -4.0, -63.9), -7.0, -1.55, 1.25, 2.55, .62, RED)
    v.add("hull", RED, tubes([(0, -1.6, -63.9)], [(0, .5, -63.9)], .34, 6 if v.lod else 14))
    v.add("hull", RED, cube((-.34, -1.5, -65.1), (.34, .3, -62.7)))
    if v.lod == 0:  # bilge keels
        for z0 in np.arange(-24, 24, 8.0):
            a = HULL.half(-6.35, np.array([z0, z0 + 8]))
            q = np.array([(a[0] - .08, -6.35, z0), (a[1] - .08, -6.35, z0 + 8), (a[1] + .38, -6.75, z0 + 8), (a[0] + .38, -6.75, z0)])
            v.both("hull", RED, leaf(q))


def hatches(v):
    n, near = v.node("cargo_deck"), v.lod > 0
    lid = steel(.27, .065, .045)
    for zc, rows in zip(BAYS, ROWS):
        w = rows * 1.25 - (1.95 if rows == 8 else .6)
        z0, z1 = zc - 6.05, zc + 6.05
        v.add(n, HATCH, cube((-w, DECK_Y, z0), (w, 5.78, z1), "-y +y"))
        v.add(n, HATCH, cube((-w - .22, 5.62, z0 - .12), (w + .22, 5.78, z1 + .12), "-y" if near else ""))
        if near:
            v.add(n, lid, cube((-w - .1, 5.78, z0 - .05), (w + .1, 6.45, z1 + .05), "-y"))
        else:
            m = 4 if rows == 8 else 3
            for j in range(m):  # pontoon lids, side by side
                a, b = -w - .1 + (2 * w + .2) * j / m, -w - .1 + (2 * w + .2) * (j + 1) / m
                v.add(n, lid, cube((a + .02, 5.82, z0 - .05), (b - .02, 6.45, z1 + .05), "-y"))
            v.add(n, BLACK, cube((-w - .05, 5.78, z0), (w + .05, 5.82, z1), "-y +y"))
            for s in (1, -1):
                k = np.array([(s * w, DECK_Y, 0), (s * (w + .38), DECK_Y, 0), (s * (w + .20), 5.62, 0), (s * w, 5.62, 0)])
                for zz in np.arange(z0 + .8, z1, 1.5):
                    v.add(n, HATCH, leaf(k + [0, 0, zz]))
                for zz in (z0 + 1.2, zc, z1 - 1.2):  # cleats
                    v.add(n, DARK, block((s * (w + .14), 5.95, zz), (.10, .34, .16)))
            feet = [((r - (rows - 1) / 2) * 2.5 + e * 1.13, 6.53, zc + f * 6.0) for r in range(rows) for e in (-1, 1) for f in (-1, 1)]
            v.add(n, IRON, cubes([q for q in feet if abs(q[0]) < w], (.18, .17, .18), "-y"))
        if rows == 8:  # pillars that carry the outer stacks over the walkway
            for zz in (zc - 6.0, zc + 6.0) + (() if near else (zc - .1, zc + .1)):
                for x in (9.75, 8.62):
                    v.both(n, HATCH, cube((x - .11, DECK_Y, zz - .13), (x + .11, 6.45, zz + .13), "-y"))
                v.both(n, HATCH, cube((8.45, 6.25, zz - .15), (9.95, 6.60, zz + .15)))
    for a, b, rows in zip(BAYS[:-1], BAYS[1:], ROWS[:-1]):  # lashing bridges
        zc, w, y = (a + b) / 2, rows * 1.25, 9.05
        x = np.linspace(-w, w, 3 if near else 5)
        v.add(n, MAST, join([cube((q - .13, DECK_Y if abs(q) > w - .3 else 5.8, zc - .22), (q + .13, y, zc + .22), "-y") for q in x]))
        v.add(n, MAST, cube((-w - .3, y, zc - .42), (w + .3, y + .10, zc + .42)))
        for s in (.40,) if near else (.40, -.40):
            railing(v, n, [(-w - .28, y + .10, zc + s), (w + .28, y + .10, zc + s)], 1.0, MAST, 2.5, bars=(.5,))
        if not near:
            for s in (1, -1):
                ladder(v, n, (s * (w - .02), DECK_Y, zc + .24), y + 1.0 - DECK_Y, (0, 0, 1), look=MAST)
                v.add(n, MAST, tubes([(s * (w - .1), 5.9, zc)], [(s * (w * .5 + .1), 8.9, zc)], .06, 5))


def places(seed=11):
    """All places of the cargo and what lies there: (name, place, feet, colour or None)."""
    r = np.random.default_rng(seed)
    names, weight = list(COLOURS), np.array([.20, .20, .10, .12, .10, .10, .10, .08])
    out = []
    for i, (zc, rows, tiers) in enumerate(zip(BAYS, ROWS, TIERS)):
        height = np.clip(r.integers(tiers - 1, tiers + 1, rows), 1, 4) if i else np.full(rows, 1)
        height[[0, -1]] = np.minimum(height[[0, -1]], max(tiers - 1, 1))
        if i == 3:
            height[2:4] = 1
        halves = r.random(rows) < .13
        for j in range(rows):
            for k in range(4):
                x, y = ((rows - 1) / 2 - j) * 2.5, BASE_Y + k * (HIGH + .012)
                for part, dz in ((("a", 3.07), ("b", -3.07)) if halves[j] else (("", 0.0),)):
                    colour = names[r.choice(len(names), p=weight)]
                    out.append((f"container_{i + 1}{part}_{j + 1}_{k + 1}", (x, y, zc + dz), 20 if halves[j] else 40, colour if k < height[j] else None))
    return out


def cargo(v):
    meshes = {}
    for name, at, feet, colour in places():
        if colour:
            mesh = f"box_{feet}_{colour}"
            meshes[mesh] = (feet, colour)
            v.node(name, at, "cargo_deck", mesh)
    for mesh, (feet, c) in sorted(meshes.items()):
        container(v, mesh, feet, c)


def house(v):
    """The living quarters: five decks and the bridge."""
    n, near = v.node("superstructure"), v.lod > 0
    z0, z1 = HOUSE_Z
    w, step = 7.4, 2.75
    decks = [DECK_Y + step * i for i in range(6)]
    for i in range(5):
        y0, y1 = decks[i], decks[i + 1]
        ww = 9.4 if i == 0 else w
        a, b = (z0, z1) if i else (z0 - 1.4, z1)
        ahead = Frame((0, y0, b), (1, 0, 0), UP)
        spots = [(x, 1.62, .52, .72, .12) for x in np.linspace(-ww + 1.3, ww - 1.3, 7)] if i else []
        if near and i < 2:
            spots = []  # behind the stacks
        wall(v, n, ahead, [(-ww, 0), (ww, 0), (ww, step), (-ww, step)], panes(v, n, ahead, [q for k, q in enumerate(spots) if (k + i) % 4 != 1 or i == 4]))
        astern = Frame((0, y0, a), (-1, 0, 0), UP)
        h = panes(v, n, astern, [(x, 1.62, .52, .72, .12) for x in ((-ww + 1.2, -ww + 2.9, ww - 2.9, ww - 1.2) if i else (-ww + 1.2, ww - 1.2))])
        if i:
            h.append(door(v, "", astern, 3.05, .16, parent=n, moving=False))
        wall(v, n, astern, [(-ww, 0), (ww, 0), (ww, step), (-ww, step)], h)
        for s in (1, -1):
            f, l = Frame((s * ww, y0, (a + b) / 2), (0, 0, -s), UP), (b - a) / 2
            at = lambda z: -(z - (a + b) / 2) * s
            q = [(at(z), 1.62, .52, .72, .12) for z in np.linspace(b - 1.4, a + 4.4, 4)] if i else [(at(z), 1.62, .40, .40, .199) for z in np.linspace(b - 1.5, a + 5.5, 3)]
            h = panes(v, n, f, q, lit=(i + (s > 0)) % 3 != 0 or i == 0)
            z, name = a + 2.2, "door_house_" + ("l" if s > 0 else "r")
            h.append(door(v, name if i == 0 else "", f, at(z), .16, parent=n, moving=i == 0))
            wall(v, n, f, [(-l, 0), (l, 0), (l, step), (-l, step)], h)
            if i == 0:
                v.node("enter_" + name, (s * (ww + .75), y0, z))
        x, back = 9.4, z0 - 1.4
        if i:  # decks run out past the walls: walkways with rails
            v.add(n, DECK, cube((-x, y0 - .10, back), (x, y0, z1), "-y"))
            v.add(n, WHITE, cube((-x - .03, y0 - .20, back - .03), (x + .03, y0 - .005, z1 + .03), "+y"))
            railing(v, n, [(s * (x - .06), y0, z) for s, z in ((-1, z1 - .06), (-1, back + .06), (1, back + .06), (1, z1 - .06))], 1.05, WHITE, 1.7)
            for s in (1, -1):
                railing(v, n, [(s * (x - .06), y0, z1 - .06), (s * w, y0, z1 - .06)], 1.05, WHITE, 1.7)
                if i < 4:  # stairs that turn about from deck to deck
                    fa = (z1 - 5.6, z1 - 3.1) if i % 2 else (z1 - 3.1, z1 - 5.6)
                    stairs(v, n, (s * 8.45, y0, fa[0]), (s * 8.45, y1, fa[1]), .72)
        if not near:
            for s in (1, -1):  # lamps over the doors, buoys, hoses
                v.add(n, CEILING, block((s * (ww + .06), y0 + 2.25, a + 2.2), (.12, .10, .30)))
                if i in (0, 1, 3):
                    lifebuoy(v, n, (s * (ww + .07), y0 + 1.15, a + 3.75), (s, 0, 0))
                v.add(n, steel(.50, .02, .015), block((s * (ww + .11), y0 + 1.2, a + 4.75), (.22, .72, .62)))
                if i == 0:
                    v.add(n, ("livery", (1, 1, 1)), sticker(Frame((s * ww, y0 + 1.5, a + 1.35), (0, 0, -s), UP), "no_smoking", .30, z=.006))
    for s in (1, -1):
        stairs(v, n, (s * 8.6, DECK_Y, z0 - 4.6), (s * 8.6, decks[1], z0 - 1.9), .78)
    bridge(v, n, decks[5], z1)


def bridge(v, n, y, z1):
    near = v.lod > 0
    w, h, back = 7.4, 2.75, z1 - 7.4
    fore = z1 + .35
    v.add(n, DECK, cube((-11.35, y - .12, back - 1.2), (11.35, y, fore), "-y"))
    v.add(n, WHITE, cube((-11.40, y - .30, back - 1.25), (11.40, y - .005, fore + .04), "+y"))
    for s in (1, -1):  # knees under the wings
        q = np.array([(s * 7.4, y - .28, fore - .5), (s * 11.3, y - .28, fore - .5), (s * 7.4, y - 2.6, fore - .5)])
        v.add(n, WHITE, leaf(q[[0, 1, 2, 2]]))
    lean = np.tan(np.radians(12))
    lo, hi, k = .95, 2.15, np.sqrt(1 + lean ** 2)
    f = Frame((0, y, fore), (1, 0, 0), (0, 1, lean))  # a row of leaning panes
    x = np.linspace(-w, w, 10)
    q = [((a + b) / 2, (lo + hi) / 2 * k, b - a - .14, (hi - lo) * k, .06) for a, b in zip(x[:-1], x[1:])]
    front = [(-w, 0), (w, 0), (w, h * k), (-w, h * k)]
    if near:
        band = [(-w + .1, lo * k), (w - .1, lo * k), (w - .1, hi * k), (-w + .1, hi * k)]
        v.add(n, DARK, flat(f, band, z=.004)), v.add(n, PANE, flat(f, band, z=.03))
        wall(v, n, f, front)
    else:
        holes = panes(v, n, f, q, glass=PANE, trim=DARK, room=False, rim=.045)
        wall(v, n, f, front, holes)
        v.add(n, CREAM, flat(f, front, holes, z=-.09, back=True))
        for i, c in enumerate(q[1:9:2]):
            wiper(v, f"wiper_{i + 1}", f.at((c[0], (hi + .05) * k), .02), f.at((c[0] - .42, (lo + .42) * k), .02), f.n, n)
            v.parts.append(dict(node=f"wiper_{i + 1}", moves="hinge", axis=[round(float(e), 4) + 0.0 for e in f.n], open_deg=78, seconds=.8, only="close"))
    ahead = h * lean
    for s in (1, -1):
        g, u = Frame((s * w, y, 0), (0, 0, -s), UP), lambda z: -z * s
        a, b = back, fore
        shape = [(u(b), 0), (u(b + ahead), h), (u(a), h), (u(a), 0)]
        name = "door_bridge_" + ("l" if s > 0 else "r")
        holes = panes(v, n, g, [(u(z), (lo + hi) / 2, q_, hi - lo, .06) for z, q_ in ((b - 1.05, 1.5), (b - 2.75, 1.5), (b - 4.35, 1.4))], room=False)
        holes.append(door(v, name, g, u(a + 1.15), .12, .78, 1.9, parent=n, deep=0))
        v.node("enter_" + name, (s * (w + .7), y, a + 1.15))
        wall(v, n, g, shape, holes)
        if not near:
            v.add(n, CREAM, flat(g, shape, holes, z=-.08, back=True))
    g = Frame((0, y, back), (-1, 0, 0), UP)
    holes = panes(v, n, g, [(q_, (lo + hi) / 2, 1.3, hi - lo, .06) for q_ in (-5.6, -3.4, 3.4, 5.6)], room=False)
    wall(v, n, g, [(-w, 0), (w, 0), (w, h), (-w, h)], holes)
    if not near:
        v.add(n, CREAM, flat(g, [(-w, 0), (w, 0), (w, h), (-w, h)], holes, z=-.08, back=True))
        v.add(n, ("carpet", (.10, .15, .20)), cube((-w + .05, y, back + .05), (w - .05, y + .012, fore - .02), "-y"))
        v.add(n, steel(.76, .76, .74), cube((-w, y + h - .06, back), (w, y + h - .05, fore + .4), "+y"))
        for x in (-4.8, -1.6, 1.6, 4.8):
            for z in (back + 2, back + 5):
                v.add(n, CEILING, block((x, y + h - .07, z), (1.2, .03, .3)))
        console(v, n, y, fore)
    else:
        v.add(n, DARK, cube((-w + .3, y + .5, back + .3), (w - .3, y + .9, fore - .2), "-y"))
        v.node("steering_wheel", (0, y + .98, fore - 1.42), n), v.add("steering_wheel", DARK, torus((0, y + .98, fore - 1.42), .15, .014, (0, .5, -1), 8, 3))
        v.parts.append(dict(node="steering_wheel", moves="steer", axis=[0, .4472, -.8944], ratio=6.0))
    v.node("grip_l", (.15, y + .98, fore - 1.42), "steering_wheel"), v.node("grip_r", (-.15, y + .98, fore - 1.42), "steering_wheel")
    v.node("seat_driver", (.0, y + .78, fore - 1.86)), v.node("enter_driver", (.9, y, fore - 2.1))
    t = y + h  # roof
    v.add(n, WHITE, cube((-w - .25, t, back - .3), (w + .25, t + .16, fore + ahead + .35)))
    v.add(n, DECK, cube((-w - .2, t + .16, back - .25), (w + .2, t + .165, fore + ahead + .3), "-y"))
    railing(v, n, [(-w - .15, t + .16, back - .2), (w + .15, t + .16, back - .2), (w + .15, t + .16, fore + .5), (-w - .15, t + .16, fore + .5)], 1.0, WHITE, 1.8, closed=True)
    v.node("masts")
    for s in (1, -1):  # wings: a solid breast ahead, rails behind, side lamps on their boards
        a, b = s * (w + .02), s * 11.32
        v.add(n, WHITE, cube((a, y, fore - .06), (b, y + 1.12, fore))), v.add(n, WHITE, cube((b - s * .06, y, fore - 2.4), (b, y + 1.12, fore)))
        railing(v, n, [(b - s * .04, y, fore - 2.4), (b - s * .04, y, back - 1.1), (a, y, back - 1.1)], 1.1, WHITE, 1.6)
        v.add(n, GREY, tubes([(b, y + 1.14, fore - .03), (b - s * .03, y + 1.14, fore - 2.4)], [(a, y + 1.14, fore - .03), (b - s * .03, y + 1.14, fore)], .045, 5))
        nav_lamp(v, "masts", (s * 11.52, y + .62, fore - .75), (s, 0, .3), RED_SIDE if s > 0 else GREEN_SIDE, 1.6)
        v.add(n, steel(.35, .01, .008) if s > 0 else steel(.005, .16, .05), cube((s * 11.33, y + .24, fore - 1.6), (s * 11.38, y + 1.02, fore - .2)))
        if not near:
            v.add(n, WHITE, tubes([(s * 10.6, y, fore - .5)], [(s * 10.6, y + 1.25, fore - .5)], .06, 8)), v.add(n, GREY, block((s * 10.6, y + 1.32, fore - .5), (.62, .30, .44)))
            v.add(n, ("screen", (1, 1, 1)), display(Frame((s * 10.6, y + 1.475, fore - .5), (-1, 0, 0), (0, 0, 1)), .5, .3))
            lifebuoy(v, "masts", (s * 11.40, y + .60, fore - 2.9), (s, 0, 0))
    # the main mast with scanners, lamps and aerials
    n = "masts"
    m, lean_ = np.array([0, t + .16, back + 2.2]), -.6
    legs = [(-.9, 0, .0), (.9, 0, 0), (0, 0, -1.7)]
    head = m + [0, 6.8, lean_]
    v.add(n, MAST, tubes([m + q for q in legs], [head + np.array(q) * [.35, 0, .25] for q in legs], .13, 4 if near else 8))
    for h_, x in ((2.6, 1.7), (4.6, 1.4), (6.6, 1.9)):
        c = m + [0, h_, lean_ * h_ / 6.8]
        v.add(n, MAST, cube(c + [-x, -.06, -.7], c + [x, .02, .75]))
        if not near:
            railing(v, n, [c + [-x + .04, .02, .7], c + [x - .04, .02, .7]], .8, MAST, 1.2, bars=(.4,))
    radar(v, "radar", m + [0, 3.15, .55], n, 3.4), radar(v, "radar_2", m + [-.5, 5.1, .45], n, 2.1)
    v.add(n, MAST, tubes([head], [head + [0, 3.0, 0]], .07, 4 if near else 8))
    nav_lamp(v, n, head + [0, 1.5, .28], (0, 0, 1), WHITE_LAMP, 1.6), nav_lamp(v, n, head + [0, 2.95, 0], (0, 0, 0), RED_SIDE, 1.2)
    for s in (1, -1):
        nav_lamp(v, n, head + [s * 1.75, .35, 0], (0, 0, 0), RED_SIDE if s > 0 else WHITE_LAMP, 1.2)
        v.add(n, WHITE, tubes([m + [s * 5.2, 0, -.6], m + [s * 6.6, 0, .9]], [m + [s * 5.2, 4.6, -.6], m + [s * 6.6, 3.4, .9]], .02, 3 if near else 5))
        v.add(n, WHITE, ball(m + [s * 4.0, 1.35, .3], .55 if s > 0 else .38, 8 if near else 16, 4 if near else 9)), v.add(n, WHITE, tubes([m + [s * 4.0, 0, .3]], [m + [s * 4.0, .95, .3]], .12, 4 if near else 8))
        flood(v, n, (s * 5.6, t + .55, fore + .75), (s * .15, -.45, 1), size=1.6), flood(v, n, (s * 2.6, t + .55, fore + .75), (0, -.45, 1), size=1.6)
        v.node("light_low_" + ("l" if s > 0 else "r"), (s * 5.6, t + .55, fore + .8))
    v.add(n, MAST, tubes([m + [0, 0, 3.0]], [m + [0, 1.1, 3.0]], .13, 6 if near else 10)), v.add(n, BRONZE, ball(m + [0, 1.25, 3.0], .22, 8, 5))  # the compass


def console(v, n, y, fore):
    """The helmsman's desk with screens, two chairs, and a chart table behind."""
    desk, dark, z = steel(.10, .11, .12), ("gloss_black", (.012, .013, .015)), fore - 1.05
    for x0, x1, zz in ((-3.3, -1.0, z), (-1.0, 1.0, z + .10), (1.0, 3.3, z)):
        v.add(n, desk, cube((x0, y, zz - .32), (x1, y + .78, zz + .40), "-y +y"))
        top = np.array([(x0, y + .78, zz - .42), (x1, y + .78, zz - .42), (x1, y + 1.06, zz + .40), (x0, y + 1.06, zz + .40)])
        v.add(n, desk, cube((x0, y + .70, zz - .42), (x1, y + .78, zz + .40), "+y")), v.add(n, desk, quads(top[::-1])), v.add(n, desk, quads([(x0, y + .78, zz + .40), (x1, y + .78, zz + .40), (x1, y + 1.06, zz + .40), (x0, y + 1.06, zz + .40)]))
        for x in (x0, x1):
            v.add(n, desk, leaf([(x, y + .74, zz - .42), (x, y + .74, zz + .40), (x, y + 1.06, zz + .40), (x, y + .79, zz - .42)], .02))
        f = Frame(top.mean(0), (-1, 0, 0), top[3] - top[0])
        k = 2 if x1 - x0 > 2.1 else 1
        for i in range(k):
            c = (0 if k == 1 else (-.55 + 1.1 * i), .12)
            v.add(n, dark, flat(f, rrect(.86, .50, .03, 1, c), z=.008)), v.add(n, ("screen", (1, 1, 1)), display(f, .80, .44, c, .012, CHART if i == 0 else CARD))
        r = np.random.default_rng(int(x0 * 10) + 99)
        for i in range(10):
            c = f.at((r.uniform(-.9, .9) * (x1 - x0) / 2, -.26 + .06 * (i % 2)), .012)
            v.add(n, (STEEL, steel(.5, .02, .015), steel(.02, .3, .08), steel(.6, .4, .03))[i % 4], tubes([c - f.n * .01], [c + f.n * .018], .012, 6, True))
    for x, zz in ((0, fore - 1.86), (-2.1, fore - 2.0)):
        chair(v, n, (x, y + .78, zz)), v.add(n, STEEL, tubes([(x, y, zz)], [(x, y + .6, zz)], .06, 8)), v.add(n, DARK, tubes([(x, y, zz)], [(x, y + .03, zz)], .30, 12, True))
    v.add(n, STEEL, tubes([(-6.9, y + .88, fore - .16)], [(6.9, y + .88, fore - .16)], .02, 6))  # hand rail under the panes
    v.add(n, steel(.50, .02, .015), tubes([(6.9, y + .25, fore - 6.6)], [(6.9, y + .75, fore - 6.6)], .08, 10, True))
    for x in (-6.6, -5.4):
        v.add(n, steel(.30, .31, .32), cube((x - .55, y, fore - 7.55), (x + .55, y + 1.9, fore - 7.05), "-y -z"))
    c = np.array([0, y + .98, fore - 1.42])
    w = v.node("steering_wheel", c, n)
    v.add(w, DARK, torus(c, .15, .014, (0, .5, -1), 16, 6)), v.add(w, STEEL, tubes([c] * 3, [c + [0, .13, .065], c + [.13, -.06, -.03], c + [-.13, -.06, -.03]], .009, 5))
    v.add(n, STEEL, tubes([c + [0, -.08, .17]], [c], .02, 6))
    v.parts.append(dict(node="steering_wheel", moves="steer", axis=[0, .4472, -.8944], ratio=6.0))
    v.add(n, steel(.23, .13, .06), cube((3.2, y, fore - 6.3), (5.8, y + .92, fore - 5.2), "-y")), v.add(n, steel(.70, .70, .62), cube((3.35, y + .92, fore - 6.2), (5.6, y + .925, fore - 5.3), "-y"))
    v.add(n, CREAM, cube((-5.6, y, fore - 6.9), (-2.6, y + 1.0, fore - 6.4), "-y"))


def funnel(v):
    n, near = "superstructure", v.lod > 0
    z0, z1, y1 = -64.4, -57.9, 15.2
    v.add(n, WHITE, cube((-3.3, DECK_Y, z0), (3.3, y1, z1), "-y")), v.add(n, WHITE, cube((-3.42, y1 - .12, z0 - .12), (3.42, y1 + .02, z1 + .12))), v.add(n, DECK, cube((-3.40, y1 + .02, z0 - .10), (3.40, y1 + .03, z1 + .10), "-y"))
    railing(v, n, [(-3.35, y1, z0 - .05), (3.35, y1, z0 - .05), (3.35, y1, z1 + .05), (-3.35, y1, z1 + .05)], 1.05, WHITE, 1.7, closed=True)
    for s in (1, -1):  # louvres
        for y in (6.6, 10.6):
            g = Frame((s * 3.3, y, -61.2), (0, 0, -s), UP)
            v.add(n, DARK, flat(g, rrect(3.0, 1.8, 0), z=.01))
            if not near:
                v.add(n, WHITE, between(g, rrect(3.0, 1.8, 0), rrect(3.2, 2.0, 0), .05, .05)), v.add(n, WHITE, side_of(g, rrect(3.2, 2.0, 0), 0, .05))
                for k in np.linspace(-.80, .80, 9):
                    v.add(n, GREY, quads([g.at((-1.5, k - .10), .10), g.at((1.5, k - .10), .10), g.at((1.5, k), .015), g.at((-1.5, k), .015)]))
    # the funnel: rounded, a little raked
    cz, a = -61.0, np.linspace(0, 2 * np.pi, 13 if near else 33)
    form = lambda k: np.stack([np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .7 * 1.65 * k, np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .7 * 2.35 * k], 1)
    for y_, k_, yb, kb, look in ((y1, 1.0, 18.0, .97, PAINT), (18.0, .972, 19.6, .955, WHITE), (19.6, .957, 20.9, .94, PAINT), (20.9, .945, 22.0, .93, BLACK)):
        g = np.stack([np.stack([r[:, 0], np.full(len(a), y), r[:, 1] + cz - (y - y1) * .10], 1) for r, y in ((form(k_), y_), (form(kb), yb))])
        part = sheet(g)
        if (part[1][:, 0] * part[0][:, 0]).sum() < 0:
            part = sheet(g, flip=True)
        v.add(n, look, part)
    v.add(n, BLACK, flat(Frame((0, 21.75, cz - .67), (0, 0, 1), (1, 0, 0)), form(.93)[:-1, ::-1]))
    for x, z, r, h in ((.55, .5, .36, 1.3), (-.55, .5, .36, 1.3), (.45, -.7, .20, 1.0), (-.45, -.7, .20, 1.0), (0, -1.4, .14, .8)):
        p0 = np.array([x, 21.7, cz - .67 + z])
        v.add("masts", IRON, way([p0, p0 + [0, h * .7, 0], p0 + [0, h, -.32]], r, 6 if near else 12)), v.add("masts", BLACK, way([p0 + [0, h * .7, 0], p0 + [0, h, -.325]], r * .9, 6 if near else 12, caps=True))
    for s in (1, -1):  # the owners' sign
        v.add(n, ("livery", (.02, .10, .22)), sticker(Frame((s * 1.60, 18.8, cz - .36), (0, 0, -s), UP), "wave", 1.35, z=.03))
    if not near:
        ladder(v, n, (1.0, y1, cz - 2.95), 5.6, (0, 0, -1), look=WHITE, cage=True)
        door(v, "", Frame((0, DECK_Y, z0), (-1, 0, 0), UP), 1.8, .16, parent=n, moving=False)
        for x in (-2.4, 2.4):
            vent(v, n, (x, y1, z1 - .9), .26, 1.0)


def stern(v):
    n, near, y = v.node("stern"), v.lod > 0, DECK_Y
    feet = drop_boat(v, n, (6.6, 10.6, -63.6), 33)
    for q in feet:
        v.add(n, WHITE, tubes([(q[0], y, q[2])], [q], .14, 4 if near else 8))
    v.add(n, WHITE, tubes([(feet[0][0], y, feet[0][2]), (feet[2][0], y, feet[2][2])], [feet[1], feet[3]], .08, 4 if near else 6))
    top = max(q[1] for q in feet)
    v.add(n, DECK, cube((5.1, top + .15, -60.3), (8.1, top + .25, -59.4)))
    railing(v, n, [(5.15, top + .25, -60.3), (5.15, top + .25, -59.45), (8.05, top + .25, -59.45), (8.05, top + .25, -60.3)], 1.0, WHITE, 1.5)
    ladder(v, n, (5.05, y, -59.9), top + 1.2 - y, (-1, 0, 0), cage=True)
    for x, z in ((-6.6, -61.2), (-6.6, -65.0)):
        winch(v, n, (x, y, z), (0, 0, 1), size=1.0)
    winch(v, n, (0, y, -66.6), (1, 0, 0))
    for x, z in ((9.0, -67.6), (-9.0, -67.6), (3.6, -68.9), (-3.6, -68.9), (-9.6, -58.6), (9.6, -58.6)):
        bitts(v, n, (x, y, z), (0, 0, 1) if abs(x) > 8 else (1, 0, 0), look=IRON)
    for x in (-5.6, -1.6, 1.6, 5.6):
        fairlead(v, n, (x, y + .36, -69.85), (0, 0, -1), size=1.3)
    for z in (-65.5, -56.5):
        for s in (1, -1):
            fairlead(v, n, (s * (float(HULL.half(y, z)) - .10), y + .36, z), (s, 0, 0), size=1.3)
    v.add(n, WHITE, tubes([(0, y, -69.6)], [(0, y + 5.2, -69.9)], .05, 4 if near else 8))
    nav_lamp(v, n, (0, y + 3.4, -69.95), (0, 0, -1), WHITE_LAMP, 1.4)
    for s in (1, -1):
        flood(v, n, (s * 3.0, 14.6, -64.6), (s * .2, -.8, -1), size=1.5), gooseneck(v, n, (s * 10.0, y, -61.5), (-s, 0, 0))
    if not near:
        coil(v, n, (2.6, y, -65.6)), coil(v, n, (-3.9, y, -66.4)), locker(v, n, (-4.6, y, -58.2), (1.6, .9, .8)), locker(v, n, (9.0, y, -63.6), (.8, 1.0, 1.6))
        for i in range(3):
            raft(v, n, (10.0, y, -50.0 + 1.6 * i), (0, 0, 1)), raft(v, n, (-10.0, y, -50.0 + 1.6 * i), (0, 0, 1))
    base = np.array([-7.6, y, -58.9])  # the provision crane
    v.add(n, YELLOW, tubes([base], [base + [0, 5.2, 0]], .28, 6 if near else 14))
    v.node("crane", base + [0, 5.2, 0], n)
    a, b = base + [0, 6.0, 0], base + [0, 7.4, -7.2]
    v.add("crane", YELLOW, tubes([base + [0, 5.2, 0]], [base + [0, 6.4, 0]], .34, 6 if near else 14, True)), v.add("crane", YELLOW, tubes([a], [b], .17, 4 if near else 8, True)), v.add("crane", STEEL, tubes([a + [0, .4, .3]], [a + (b - a) * .55 + [0, -.05, 0]], .07, 4 if near else 8))
    v.add("crane", DARK, tubes([b], [b - [0, 2.2, 0]], .02, 3)), v.add("crane", YELLOW, block(b - [0, 2.4, 0], (.22, .45, .16)))
    v.parts.append(dict(node="crane", moves="hinge", axis=[0, 1, 0], open_deg=-100, seconds=9))


def forecastle(v):
    n, near = v.node("forecastle"), v.lod > 0
    d = lambda z: float(FORE(z))
    for s in (1, -1):  # breakwater
        q = np.array([(0, d(52.4), 52.9), (s * 7.6, d(51), 51.0), (s * 7.6, d(51) + 1.9, 51.25), (0, d(52.4) + 1.9, 53.15)])
        v.add(n, WHITE, leaf(q))
        for k in () if near else (.15, .4, .65, .9):
            a = q[0] + (q[1] - q[0]) * k
            t = np.array([a, a - [0, 0, .9], a + [0, 1.75, .2]])
            v.add(n, WHITE, leaf(t[[0, 1, 2, 2]]))
    for s in (1, -1):  # windlass, chain, stopper and pipe
        winch(v, n, (s * 3.4, d(58.2), 58.2), (s, 0, 0), chain=True, size=1.05)
        a, b = np.array([s * 2.5, d(58) + .65, 58.5]), np.array([s * 2.75, d(62.6) + .25, 62.6])
        links = 6 if near else 16
        for i in range(links):
            v.add(n, IRON, tubes([a + (b - a) * i / links], [a + (b - a) * (i + .82) / links], .085 if i % 2 else .055, 3 if near else 5))
        v.add(n, IRON, block((s * 2.68, d(61) + .22, 61.0), (.55, .44, .7), "-y"))
        ring_plate(v, n, (s * 2.75, d(62.7) + .08, 62.7), (0, 1, .35), .34, IRON, .09)
        y, z, e = 5.2, 61.6, .05
        b0 = float(HULL.half(y, z))
        out = unit(np.array([1, -(HULL.half(y + e, z) - b0) / e, -(HULL.half(y, z + e) - b0) / e], float)) * [s, 1, 1]
        c = np.array([s * b0, y, z]) + out * .06
        ring_plate(v, "hull", c, out, .52, PAINT, .13), anchor(v, "hull", c + out * .14 - [s * .36, 1.15, 0], out, DARK, 1.15)
        for q in (53.8, 60.3, 64.3):
            bitts(v, n, (s * (float(HULL.half(d(q), q)) - 1.25), d(q), q), (-float(HULL.half(d(q), q - .5) - HULL.half(d(q), q + .5)) * s, 0, 1.0), look=IRON)
        for q in (55.6, 62.4, 66.3):
            o = unit(np.array([1, 0, float(HULL.half(d(q), q - .5) - HULL.half(d(q), q + .5))])) * [s, 1, 1]
            fairlead(v, n, np.array([s * (float(HULL.half(d(q) + .5, q)) - .02), d(q) + .5, q]), o, size=1.5)
        vent(v, n, (s * 6.4, d(54), 54.6), .28, 1.1), gooseneck(v, n, (s * 5.2, d(54), 53.6), (0, 0, 1))
    f = d(56)
    v.add(n, WHITE, cube((-1.2, d(55.0) - .1, 54.4), (1.2, f + 1.35, 56.4), "-y"))  # the store's hatch house
    m = np.array([0, f + 1.35, 55.4])
    v.add(n, MAST, tubes([m], [m + [0, 5.0, 0]], .20, 6 if near else 12)), v.add(n, MAST, tubes([m + [0, 5.0, 0]], [m + [0, 8.4, 0]], .11, 5 if near else 10)), v.add(n, MAST, block(m + [0, 5.0, 0], (1.7, .10, 1.1)))
    nav_lamp(v, n, m + [0, 6.4, .30], (0, 0, 1), WHITE_LAMP, 1.6)
    if not near:
        door(v, "", Frame((0, d(54.4), 54.4), (-1, 0, 0), UP), 0, .05, .7, 1.2, n, moving=False, glass=False, dogs=False)
        coil(v, n, (.9, d(60), 60.4)), coil(v, n, (-1.0, d(63), 65.2), .36), locker(v, n, (0, d(66), 66.4), (1.3, .8, .7))
        ladder(v, n, m + [0, 0, -.24], 5.4, (0, 0, -1), look=MAST)
        railing(v, n, [m + [-.8, 5.05, -.5], m + [-.8, 5.05, .5], m + [.8, 5.05, .5], m + [.8, 5.05, -.5]], .9, MAST, 1.0)
        for s in (1, -1):
            flood(v, n, m + [s * .7, 4.8, .5], (s * .4, -.6, .5), size=1.3), flood(v, n, m + [s * .7, 4.8, -.5], (s * .3, -.5, -1), size=1.3)
    v.add(n, WHITE, tubes([(0, d(68.8), 68.7)], [(0, d(68.8) + 2.9, 68.95)], .045, 6)), nav_lamp(v, n, (0, d(68.8) + 2.95, 68.95), (0, 0, 0), WHITE_LAMP, 1.1)
    for s in (1, -1):
        stairs(v, n, (s * 6.2, DECK_Y, 47.2), (s * 6.2, FORE_Y, 49.95), .75)
    for a, b in ((-8.6, -6.65), (-5.75, 5.75), (6.65, 8.6)):
        railing(v, n, [(a, FORE_Y, 50.1), (b, FORE_Y, 50.1)], 1.05)


def rails(v):
    """Along the ship's sides, with a gap for the gangway on starboard."""
    v.node("rails")
    e = HULL.edge(DECK_Y, -69.8, 47.6, 16 if v.lod else 40)
    e[:, 0] -= .14
    railing(v, "rails", e, 1.05, WHITE, 1.65)
    cut = lambda z0, z1: np.array([(-float(HULL.half(DECK_Y, z)) + .14, DECK_Y, z) for z in np.linspace(z0, z1, 6 if z1 - z0 < 30 else (12 if v.lod else 28))])
    railing(v, "rails", cut(-69.8, -44.5), 1.05, WHITE, 1.65), railing(v, "rails", cut(-43.0, 47.6), 1.05, WHITE, 1.65)
    b = float(HULL.half(DECK_Y, -69.8)) - .14
    railing(v, "rails", [(-b, DECK_Y, -69.8), (b, DECK_Y, -69.8)], 1.05, WHITE, 1.65)
    v.both("rails", steel(.35, .02, .015), tubes([(10.0, DECK_Y + .30, -45)], [(10.0, DECK_Y + .30, 34)], .07, 3 if v.lod else 6)), v.both("rails", GREY, tubes([(9.8, DECK_Y + .30, -45)], [(9.8, DECK_Y + .30, 34)], .05, 3 if v.lod else 6))
    if v.lod == 0:
        for q in (1, -1):
            for z in np.arange(-33.4, 34, 13.24):
                v.add("rails", steel(.50, .02, .015), block((q * 10.3, DECK_Y + .55, z), (.22, .75, .62))), v.add("rails", steel(.50, .02, .015), tubes([(q * 10.0, DECK_Y + .3, z)], [(q * 10.3, DECK_Y + .3, z)], .05, 6))
            for z in (36.0, 9.5, -17.0):
                bitts(v, "rails", (q * (float(HULL.half(DECK_Y, z)) - .85), DECK_Y, z), (0, 0, 1), .8, IRON)


def gangway(v):
    """The accommodation ladder on starboard: stowed level along the side, it swings down to the quay."""
    y, z, x = DECK_Y + .12, -43.4, -(float(HULL.half(DECK_Y, -43.4)) + .55)
    n, near, long, w = v.node("ramp_gangway", (x, y, z + .3)), v.lod > 0, 9.4, .72
    v.node("gangway_landing"), v.add("gangway_landing", STEEL, cube((x - w / 2 - .05, y - .14, z - 1.0), (x + w / 2 + .35, y - .03, z + .3)))  # the upper landing
    railing(v, "gangway_landing", [(x + w / 2, y - .03, z - .95), (x - w / 2, y - .03, z - .95), (x - w / 2, y - .03, z + .2)], 1.0, STEEL, 1.2)
    a, b = np.array([x, y, z + .35]), np.array([x, y, z + .35 + long])
    for s in (1, -1):
        o = np.array([s * w / 2, 0, 0])
        v.add(n, STEEL, cube(a + o - [.03, .13, 0], b + o + [.03, .09, 0]))
        c = a + o + (b - a) * np.linspace(0, 1, 4 if near else 9)[:, None]
        v.add(n, STEEL, tubes(c, c + [0, 1.0, 0], .016, 3 if near else 5)), v.add(n, STEEL, tubes([c[0] + [0, 1.0, 0], c[0] + [0, .55, 0]], [c[-1] + [0, 1.0, 0], c[-1] + [0, .55, 0]], .018, 3 if near else 5))
    if near:
        v.add(n, GREY, cube(a - [w / 2, .02, 0], b + [w / 2, 0, 0], "+x -x +z -z"))
    else:
        v.add(n, GREY, cubes(a + (b - a) * np.linspace(.03, .97, 32)[:, None], (w - .06, .035, .20))), v.add(n, RUBBER, tubes([b + [-w / 2 - .06, -.10, -.05]], [b + [w / 2 + .06, -.10, -.05]], .11, 12, True))
    v.parts.append(dict(node="ramp_gangway", moves="hinge", axis=[1, 0, 0], open_deg=30, seconds=14))
    v.node("enter_gangway", (x, 0, z + 8.8)), v.node("enter_ship", (x + 1.1, DECK_Y, z - .4))


def build(lod):
    v = Vessel(lod)
    v.big = True
    for f in (hull, below, hatches, cargo, house, funnel, stern, forecastle, rails, gangway):
        f(v)
    for s, c in ((1, "l"), (-1, "r")):
        for z, name in ((63.5, "fore"), (54.5, "fore_spring"), (-56.5, "aft_spring"), (-67.5, "aft")):
            y = float(FORE(z)) + .5 if z > 50 else DECK_Y + .4
            v.node(f"mooring_{name}_{c}", (s * float(HULL.half(y, z)), y, z))
    return v


def entry(out, made):
    (lo, hi), (low, high) = made["box"], made["whole"]
    hidden = {n: at for n, at in made["points"].items() if n.startswith(("seat_", "enter_", "mooring_", "light_", "grip_"))}
    entry_file(out + "entry.json", id=ID, base=BASE, name=NAME, brand=BRAND, length_m=round(high[2] - low[2], 2), width_m=round(hi[0] - lo[0], 2), height_m=round(high[1], 2), waterline_y=0, draught_m=DRAUGHT,
               size=dict(length_m=round(hi[2] - lo[2], 3), width_m=round(hi[0] - lo[0], 3), height_m=round(hi[1], 3), lowest_m=round(lo[1], 3), middle_z_m=round((hi[2] + lo[2]) / 2, 3), outside=list(OUTSIDE), tolerance_m=.05),
               levels_m=dict(close=90, near=400, medium=1200, far=2500, distant=6000), parts=made["parts"], points=sorted(hidden), navigation=NAVIGATION,
               cargo=dict(unit_m=dict(wide=WIDE, high=HIGH, long_40=LONG[40], long_20=LONG[20]), about="Each container is a node of its own that shares its mesh with others of its colour. `at` is the middle of its floor. Hide a node to unload it; the free places may take any of the shared meshes box_40_* and box_20_*.",
                          places=[dict(node=n, at=[round(float(q), 3) for q in at], feet=f, loaded=bool(c)) for n, at, f, c in places()]),
               paints=[dict(name=a, color=c, flake=0.0) for a, c in (("Deep blue", [.010, .050, .13]), ("Bottle green", [.008, .075, .045]), ("Black", [.012, .013, .015]), ("Oxide red", [.22, .030, .020]), ("Sea grey", [.17, .19, .21]))],
               rims=[], interiors=[dict(name="Bridge blue", leather=[.030, .035, .045], fabric=[.05, .07, .11], thread=[.3, .3, .3])], liveries=[],
               licences=[dict(what="vessel models (container ship, ferry, motor boat)", source="made for this delivery by studio/generator/vessel*.py and vessels/", licence="owned by the client", holder="the client"),
                         dict(what="figures and port names on the hulls: outlines of the letters of Inter", source="https://github.com/rsms/inter", licence="SIL OFL 1.1 (use in models is free)", holder="The Inter Project Authors")])


OUTSIDE = ("ramp_gangway", "gangway_landing", "masts", "radar", "radar_2")
NAVIGATION = {"lamp_position": "masthead lamps ahead, stern lamp, anchor lamps: steady white; the starboard side lamp has a green lens and glows in the colour of its lens", "lamp_tail": "port side lamp and the all-round red lamps of the mast: steady red",
              "lamp_low": "floodlights of deck and bridge", "lamp_cabin": "rooms behind the panes and lamps over the doors", "lamp_turn_l": "not used", "lamp_turn_r": "not used", "under way": "TAIL", "at the quay by night": "TAIL + LOW + CABIN"}


def fleet(out):
    for level, most in (("medium", 2000), ("far", 300), ("distant", 60)):
        f = Few()
        (medium if level == "medium" else far if level == "far" else distant)(f)
        f.save(out + level + ".glb", most)


def few_hull(f, cols, low, upper):
    """The shell from a handful of waterlines."""
    for y0, y1, r, tint, tag in [(a, b, 2, RED[1], 0) for a, b in zip(low[:-1], low[1:])] + [(.55, DECK_Y, 2, (1, 1, 1), 1)]:
        f.add(skin(HULL.band(y0, y1, r, cols)), tint, tag)
    f.add(skin(HULL.band(DECK_Y, 0, 2, upper, 47.0, TOP)), (1, 1, 1), 1)
    b0, b1 = float(HULL.half(1.0, -69.99)), float(HULL.half(DECK_Y, -69.99))
    f.add(quads([(b0, .6, -70), (-b0, .6, -70), (-b1, DECK_Y, -70), (b1, DECK_Y, -70)]), (1, 1, 1), 1)
    e = HULL.edge(DECK_Y, -70, 50, max(cols // 2, 4))
    f.add(quads(np.stack([e[:-1] * [-1, 1, 1], e[1:] * [-1, 1, 1], e[1:], e[:-1]], 1)), DECK[1])
    e = HULL.edge(FORE, 50, 69, max(upper // 2, 3))
    f.add(quads(np.stack([e[:-1] * [-1, 1, 1], e[1:] * [-1, 1, 1], e[1:], e[:-1]], 1)), DECK[1])
    b = float(HULL.half(FORE_Y, 50))
    f.add(quads([(b, DECK_Y, 50), (-b, DECK_Y, 50), (-b, FORE_Y, 50), (b, FORE_Y, 50)]), WHITE[1])


def medium(f):
    few_hull(f, 16, (-DRAUGHT, -5.6, -1.5, .55), 7)
    loaded = {n: (at, feet, c) for n, at, feet, c in places() if c}
    high = {}
    for n in loaded:
        i, j, k = n.split("_")[1:]
        high[(int(i.strip("ab")), int(j))] = max(high.get((int(i.strip("ab")), int(j)), 0), int(k))
    for n, (at, feet, c) in loaded.items():
        i, j, k = n.split("_")[1:]
        i, j, k = int(i.strip("ab")), int(j), int(k)
        x, y, z = at
        lo, hi = (x - WIDE / 2, y, z - LONG[feet] / 2), (x + WIDE / 2, y + HIGH, z + LONG[feet] / 2)
        skip = "-y" + ("" if k == high[(i, j)] else " +y") + ("" if high.get((i, j - 1), 0) < k else " +x") + ("" if high.get((i, j + 1), 0) < k else " -x")
        f.add(cube(lo, hi, skip), np.array(COLOURS[c]) * .9)
    for zc, rows in zip(BAYS, ROWS):
        w = rows * 1.25 - (1.95 if rows == 8 else .6)
        f.add(cube((-w, DECK_Y, zc - 6.1), (w, 6.5, zc + 6.1), "-y"), HATCH[1])
    for zc, rows in zip(np.array(BAYS[:-1]) - 6.62, ROWS[:-1]):
        for s in (1, -1):
            f.add(cube((s * (rows * 1.25 + .1), DECK_Y, zc - .2), (s * (rows * 1.25 - .2), 10.1, zc + .2), "-y"), MAST[1])
    house_few(f, True)
    a = np.linspace(0, 2 * np.pi, 9)
    for y0, y1, tint, tag in ((15.2, 18, (1, 1, 1), 1), (18, 19.6, WHITE[1], 0), (19.6, 21, (1, 1, 1), 1), (21, 22, BLACK[1], 0)):
        g = np.stack([np.stack([1.6 * np.sin(a), np.full(9, y), -61 + 2.3 * np.cos(a)], 1) for y in (y0, y1)])
        p = sheet(g)
        f.add(p if (p[1][:, 0] * p[0][:, 0]).sum() > 0 else sheet(g, flip=True), tint, tag)
    f.add(quads([(1.2, 22, -62.8), (-1.2, 22, -62.8), (-1.2, 22, -59.4), (1.2, 22, -59.4)][::-1]), BLACK[1])
    # boat on its slide, winches, masts, crane, buoys of colour
    w = Vessel(1)
    drop_boat(w, "vehicle", (6.6, 10.6, -63.6), 33)
    for q in w.pieces[:1]:
        p, n, t = thin(q[2], q[3], q[4], .25, .02, options=4)
        f.add((p, n, t), ORANGE[1])
    for x in (5.98, 7.22):
        f.add(cube((x - .12, DECK_Y, -66.9), (x + .12, 7.4, -66.6), "-y"), WHITE[1]), f.add(cube((x - .12, DECK_Y, -61.2), (x + .12, 10.6, -60.9), "-y"), WHITE[1])
    for at, size in (((-6.6, 4.9, -61.2), (1.3, 1.3, 3.0)), ((-6.6, 4.9, -65), (1.3, 1.3, 3.0)), ((0, 4.9, -66.6), (3.0, 1.3, 1.3)), ((3.4, 8.2, 58.2), (3.0, 1.3, 1.3)), ((-3.4, 8.2, 58.2), (3.0, 1.3, 1.3))):
        f.add(block(at, size, "-y"), (.05, .13, .085))
    f.add(cube((-.18, 7.5, 55.2), (.18, 17.2, 55.6), "-y"), MAST[1]), f.add(cube((-1.2, 7.5, 54.4), (1.2, 8.9, 56.4), "-y"), WHITE[1]), f.add(block((0, 13.9, 55.4), (1.7, .9, 1.1)), MAST[1])
    f.add(block((0, 15.3, 55.75), (.3, .4, .2)), (.7, .7, .7), 2)
    f.add(tubes([(-7.6, 4.2, -58.9), (-7.6, 10.2, -58.9)], [(-7.6, 10.4, -58.9), (-7.6, 11.6, -66.1)], .26, 4), YELLOW[1])


def house_few(f, full):
    z0, z1 = HOUSE_Z
    y5 = DECK_Y + 2.75 * 5
    f.add(cube((-9.4, DECK_Y, z0 - 1.4), (9.4, DECK_Y + 2.75, z1), "-y"), WHITE[1]), f.add(cube((-7.4, DECK_Y + 2.75, z0), (7.4, y5, z1), "-y"), WHITE[1])
    f.add(cube((-3.3, DECK_Y, -64.4), (3.3, 15.2, -57.9), "-y"), WHITE[1])
    f.add(cube((-11.47, y5 - .3, z1 - 8.6), (11.47, y5, z1 + .39)), WHITE[1])
    f.add(cube((-7.4, y5, z1 - 7.4), (7.4, y5 + 2.9, z1 + .5), "-y"), WHITE[1])
    pane = lambda frame, x, y, w, h, tag=4, tint=SEEN: f.add(flat(frame, rrect(w, h, 0, at=(x, y)), z=.03), tint, tag)
    ahead, astern = Frame((0, 0, z1 + .5), (1, 0, 0), UP), Frame((0, 0, z1 - 7.4), (-1, 0, 0), UP)
    sides = [Frame((s * 7.4, 0, z1 - 3.0), (0, 0, -s), UP) for s in (1, -1)]
    if not full:
        pane(ahead, 0, y5 + 1.55, 14.2, 1.2)
        for g in sides:
            pane(g, 0, y5 + 1.55, 5.6, 1.1)
        return
    for k in range(9):
        pane(ahead, -6.6 + 1.65 * k, y5 + 1.55, 1.45, 1.2)
    for g in sides:
        for k in range(3):
            pane(g, -1.8 + 1.8 * k, y5 + 1.55, 1.5, 1.15)
    for q in (-4.5, 4.5):
        pane(astern, q, y5 + 1.55, 3.4, 1.15)
    for i in range(1, 5):
        y = DECK_Y + 2.75 * i
        f.add(cube((-9.43, y - .2, z0 - 1.43), (9.43, y, z1 + .03), "" if i < 4 else ""), WHITE[1])
        for s in (1, -1):
            g = Frame((s * 7.4, y, (z0 + z1) / 2), (0, 0, -s), UP)
            for k in range(4):
                pane(g, -3.9 + 2.0 * k if s > 0 else 3.9 - 2.0 * k, 1.62, .6, .8, 11 if (k + i) % 3 else 4, LIT)
        g = Frame((0, y, z1), (1, 0, 0), UP)
        for k in range(6) if i > 2 else ():
            pane(g, -5.9 + 2.36 * k, 1.62, .6, .8, 11 if (k + i) % 3 else 4, LIT)
        g = Frame((0, y, z0), (-1, 0, 0), UP)
        for k in (-6, -4.5, 4.5, 6):
            pane(g, k, 1.62, .6, .8, 11, LIT)
    for s in (1, -1):
        f.add(cube((s * 7.42, y5, z1 + .30), (s * 11.35, y5 + 1.1, z1 + .36), "-y"), WHITE[1]), f.add(block((s * 11.5, y5 + .6, z1 - .4), (.3, .5, .9)), (.35, .01, .01) if s > 0 else (.01, .25, .07), 3 if s > 0 else 0)
        f.add(block((s * 5.6, y5 + 3.4, z1 + 1.1), (.6, .4, .3)), (.6, .6, .6), 2)
        f.add(ball((s * 4.0, y5 + 4.3, z1 - 4.9), .5, 6, 3), WHITE[1])
    f.add(tubes([(.9, y5 + 2.9, z1 - 5.2), (-.9, y5 + 2.9, z1 - 5.2), (0, y5 + 2.9, z1 - 6.9)], [(.2, y5 + 12.4, z1 - 5.8), (-.2, y5 + 12.4, z1 - 5.8), (0, y5 + 9.8, z1 - 6.2)], .14, 3), MAST[1])
    for h, x in ((5.6, 1.7), (7.6, 1.4), (9.6, 1.9)):
        f.add(block((0, y5 + h, z1 - 5.4), (2 * x, .16, 1.0)), MAST[1])


def far(f):
    few_hull(f, 7, (-DRAUGHT, -4, .55), 4)
    r = np.random.default_rng(2)
    c = list(COLOURS.values())
    mean = {}
    for n, at, feet, colour in places():
        if colour:
            mean.setdefault(int(n.split("_")[1].strip("ab")), []).append(at[1] + HIGH)
    for i, (zc, rows) in enumerate(zip(BAYS, ROWS)):
        w, top = rows * 1.25, float(np.mean(mean[i + 1]) + .8)
        mid = (6.6 + top) / 2 + .5
        a, b, d = (np.array(c[r.integers(len(c))]) for _ in range(3))
        f.add(cube((-w, 5.0, zc - 6.3), (w, mid, zc + 6.3), "-y +y -z" if i < 6 else "-y +y"), a), f.add(cube((-w, mid, zc - 6.3), (w, top, zc + 6.3), "-y -z" if i < 6 else "-y"), b)
        del d
    house_few(f, False)
    f.add(cube((-1.5, 15.2, -63.2), (1.5, 21, -58.8), "-y"), (1, 1, 1), 1), f.add(cube((-1.4, 21, -63), (1.4, 22.2, -59), "-y"), BLACK[1])
    f.add(block((6.6, 10.6, -63.6), (2.4, 2.2, 6), "-y"), ORANGE[1])
    f.add(tubes([(0, 7, 55.4), (0, 20, -51)], [(0, 17, 55.4), (0, 30, -51.4)], .25, 3), MAST[1])


def distant(f):
    z = np.array([-70, -45, 45, 60, 69.95])
    b = np.array([9.2, 11.47, 11.0, 6.2, 0])
    for y0, y1, k, tint, tag in ((.55, DECK_Y, .97, (1, 1, 1), 1),):
        top = np.stack([b, np.array([4.2, 4.2, 4.2, 8.4, 9.2]), z], 1)
        low = np.stack([b * [.6, 1, .82, .35, 0], np.full(5, -.5), z - [0, 0, 0, 0, 5]], 1)
        f.add(skin(np.stack([low, top], 1)), tint, tag)
    f.add(quads([(9.2, 4.2, -70), (-9.2, 4.2, -70), (-11.4, 4.2, -45), (11.4, 4.2, -45)][::-1]), DECK[1]), f.add(quads([(5.5, 0, -70), (-5.5, 0, -70), (-9.2, 4.2, -70), (9.2, 4.2, -70)]), (1, 1, 1), 1)
    f.add(quads([(11, 5.8, 48), (-11, 5.8, 48), (0, 9, 69), (0, 9, 69)]), DECK[1])
    f.add(cube((-9.8, 4.5, 3), (9.8, 13.5, 48), "-y -z"), (.17, .06, .04)), f.add(cube((-9.8, 4.5, -43), (9.8, 15.8, 3), "-y"), (.10, .10, .13))
    f.add(cube((-8.4, 4.2, -57), (8.4, 20.9, -45.6), "-y"), WHITE[1]), f.add(cube((-2.6, 4.2, -64), (2.6, 22.0, -57), "-y +z"), WHITE[1])
