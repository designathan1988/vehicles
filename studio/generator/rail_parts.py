"""Parts that vehicles on rails share: seats, bogies, couplers, gangways, roof units, pantograph, driver's desk, lamps, destination sign.
Every function returns [(material, (p, n, t[, uv]))], built around its own origin, looking to +Z."""
import numpy as np
import rail_kit as K
from forms import aim, box, brick, curve, face_out, lathe, loft, move, pipe, rod, rounded, slab, spin
from model import smooth
from panel import join
from rail_kit import bar, bent, flat, gather, put, tube_only
from skin import outline, unit

A = lambda *v: np.array(v, float)


def solid(size, at=(0, 0, 0), r=.006, k=1):
    """A block with rounded edges; plain when seen from afar."""
    if K.LOD:
        return plain(size, at)
    return brick(size, r, at) if k == 0 else box(size, r, k, at)


def plain(size, at=(0, 0, 0), skip=()):
    """Six faces, twelve triangles. skip: faces left out, as '+y'."""
    h = np.array(size, float) / 2
    p, n, t = [], [], []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (1, -1):
            if ("+" if s > 0 else "-") + "xyz"[a] in skip:
                continue
            q = np.zeros((4, 3))
            q[:, a], q[:, b], q[:, c] = s * h[a], np.array([-1, 1, 1, -1]) * h[b], np.array([-1, -1, 1, 1]) * h[c]
            m = np.zeros(3)
            m[a] = s
            k = len(p) * 4
            p.append(q), n.append(np.tile(m, (4, 1)))
            t += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if s > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)]
    return np.concatenate(p) + np.asarray(at, float), np.concatenate(n), np.array(t)


# ---------------------------------------------------------------- seats
def moulded(profile, wide, thick, dish=.0, columns=7, roll=.012, taper=None, rows=None):
    """A seat as one moulding: profile (z, y) from the front of the cushion to the top of the back, hips at the origin's height."""
    line = curve([(0, y, z) for z, y in profile], .05 if K.LOD == 0 else .16)[:, 1:]
    if rows:
        line = line[np.unique(np.round(np.linspace(0, len(line) - 1, rows)).astype(int))]
    d = unit(np.gradient(line, axis=0))
    nn = np.stack([d[:, 1], -d[:, 0]], 1)          # (y, z): up and ahead of the way
    nn = nn * np.sign(nn[0, 0] + 1e-9)
    n = len(line)
    s = np.linspace(-1, 1, columns)
    w = np.full(n, wide / 2) if taper is None else np.interp(np.linspace(0, 1, n), *np.array(taper).T) * wide / 2
    front, back = np.zeros((n, columns, 3)), np.zeros((n, columns, 3))
    for i in range(n):
        lift = dish * np.abs(s) ** 2.5
        for a, sign, dist in ((front, 1, lift), (back, -1, lift - thick)):
            a[i, :, 0] = s * w[i]
            a[i, :, 1] = line[i, 0] + nn[i, 0] * dist
            a[i, :, 2] = line[i, 1] + nn[i, 1] * dist
    m = n * columns
    p = np.concatenate([front.reshape(-1, 3), back.reshape(-1, 3)])
    i = np.arange(m).reshape(n, columns)
    a, b, c, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    edge = np.concatenate([i[0], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:-1]])
    j = np.roll(edge, -1)
    side = np.concatenate([np.stack([edge, edge + m, j], 1), np.stack([j, edge + m, j + m], 1)])
    t = np.concatenate([f, f[:, ::-1] + m, side])
    return face_out(smooth(p, t, 50))


def seat_bucket(wide=.44):
    """A light seat of a city train: plastic shell, thin cushions."""
    prof = [(.24, .425 - .54), (.215, .452 - .54), (.05, .440 - .54), (-.12, .432 - .54), (-.185, .475 - .54), (-.215, .62 - .54), (-.245, .80 - .54), (-.268, .915 - .54)]
    col = K.SIDES(7, 3)
    out = [("trim_light", moulded(prof, wide, .020, .020, col, rows=K.SIDES(None, 5)))]
    cushion = [(.205, .462 - .54), (.05, .456 - .54), (-.10, .449 - .54)]
    rest = [(-.170, .515 - .54), (-.195, .62 - .54), (-.224, .79 - .54), (-.236, .85 - .54)]
    for q in (cushion, rest):
        out.append(("fabric", move(moulded(q, wide - .055, .020, .012, K.SIDES(5, 2), rows=K.SIDES(4, 2)), (0, .004, .004))))
    return out


def seat_coach(wide=.46):
    """A seat for longer rides: thick cushions, winged headrest, shell behind."""
    h = -.54
    rows = K.SIDES(None, 4)
    out = [("fabric", moulded([(.25, .43 + h), (.235, .470 + h), (.06, .462 + h), (-.13, .448 + h)], wide, .085, .022, K.SIDES(7, 2), rows=K.SIDES(5, 2)))]
    out.append(("fabric", moulded([(-.140, .470 + h), (-.170, .60 + h), (-.200, .78 + h), (-.245, .98 + h), (-.262, 1.06 + h)], wide, .070, .034, K.SIDES(9, 3), rows=K.SIDES(8, 3), taper=[(0, .96), (.5, 1), (1, .94)])))
    out.append(("leather", moulded([(-.245, 1.066 + h), (-.256, 1.13 + h), (-.270, 1.22 + h), (-.300, 1.265 + h)], wide * .92, .070, .055, K.SIDES(9, 3), rows=K.SIDES(6, 2), taper=[(0, 1), (.7, 1), (1, .84)])))
    if K.LOD == 0:
        out.append(("plastic", moulded([(-.215, .44 + h), (-.250, .62 + h), (-.285, .82 + h), (-.330, 1.05 + h), (-.350, 1.20 + h)], wide * .97, .018, .010, 5, rows=8)))
        out.append(("plastic", plainish((wide * .72, .018, .10), (0, .78 + h, -.33))))
    return out


plainish = lambda size, at: brick(size, .004, at) if K.LOD == 0 else plain(size, at)


def armrest(at, long=.36):
    return [("plastic", move(solid((.050, .034, long), r=.012), at))]


# ---------------------------------------------------------------- running gear
def wheelset(radius=.42, gauge=1.435, discs=True, motor=True):
    """Two wheels on their axle, turning about X through the origin."""
    sides = K.SIDES(32, 12)
    inner = gauge / 2 - .0375  # back of the flange
    tread = [(.0, inner + .170), (.065, inner + .170), (.072, inner + .160), (.085, inner + .150), (.098, inner + .118), (.150, inner + .088), (radius - .085, inner + .080), (radius - .060, inner + .100), (radius - .058, inner + .131), (radius - .052, inner + .134),
             (radius - .006, inner + .134), (radius - .001, inner + .128), (radius, inner + .075), (radius + .004, inner + .040), (radius + .020, inner + .030), (radius + .029, inner + .017), (radius + .024, inner + .003), (radius - .010, inner), (radius - .060, inner + .002), (radius - .070, inner + .028),
             (.150, inner + .040), (.095, inner + .012), (.090, inner - .015)]
    if K.LOD:
        tread = [(.0, inner + .160), (.10, inner + .12), (radius - .06, inner + .085), (radius - .05, inner + .134), (radius, inner + .125), (radius, inner + .04), (radius + .028, inner + .02), (radius - .05, inner), (.09, inner + .01)]
    w = lathe(tread, sides, 28)
    out = [("metal", w), ("metal", (w[0] * [-1, 1, 1], w[1] * [-1, 1, 1], w[2][:, ::-1]))]
    out.append(("metal_dark", lathe([(.085, inner), (.085, -inner)], K.SIDES(16, 6))))
    if K.LOD == 0:
        for x in (.36, -.28) if discs else ():
            out.append(("brake", lathe([(.095, x + .055), (.29, x + .055), (.292, x + .050), (.292, x + .012), (.27, x + .010), (.27, x - .010), (.292, x - .012), (.292, x - .050), (.29, x - .055), (.095, x - .055)], 30, 30)))
        # axle ends in their boxes, with three bolts that show the turning
        for s in (1, -1):
            for k in range(3):
                a = np.radians(120 * k + 30)
                c = A(s * (inner + .172), .034 * np.cos(a), .034 * np.sin(a))
                out.append(("metal", rod(c, c + A(s * .012, 0, 0), .010, 6)))
    return out


def bogie(base=2.1, radius=.42, gauge=1.435, wide=2.0, spring_y=.86, low=False):
    """The frame that stays behind the wheels: origin on the rail level's height of the axles (y = 0 is the axle)."""
    out = []
    x = gauge / 2 + .24
    h = base / 2
    top = (lambda z: -.05) if low else (lambda z: .20 - .20 * np.exp(-(z / (h * .52)) ** 4))  # the side beam dips between the wheels
    side = []
    zs = np.linspace(-h - .34, h + .34, K.SIDES(19, 7))
    for z in zs:
        y, tall = top(z) + .02, .13 if low else .15 + .05 * np.exp(-(z / (h * .6)) ** 2)
        c = K.SIDES(.016, 0)
        w = .075
        sec = [(-w, -tall / 2 + c), (-w + c, -tall / 2), (w - c, -tall / 2), (w, -tall / 2 + c), (w, tall / 2 - c), (w - c, tall / 2), (-w + c, tall / 2), (-w, tall / 2 - c)] if c else [(-w, -tall / 2), (w, -tall / 2), (w, tall / 2), (-w, tall / 2)]
        side.append([(x + a, y + b, z) for a, b in sec])
    beam = loft(side, sharp=40)
    cross = [solid((2 * x, .10 if low else .16, .15), (0, -.05 if low else .02, z), .02) for z in (-.24, .24)]
    dark = [beam, (beam[0] * [-1, 1, 1], beam[1] * [-1, 1, 1], beam[2][:, ::-1])] + cross
    metal, rubber, yellow = [], [], []
    for s in (1, -1):
        for f in (1, -1):
            c = A(s * (x - .005), 0, f * h)
            if low:
                dark.append(solid((.16, .17, .22), c + A(0, -.04, 0), .03))
                if K.LOD == 0:
                    metal.append(rod(c + A(s * .075, -.02, 0), c + A(s * .095, -.02, 0), .045, 14))
                continue
            if K.LOD == 0:
                # axle box with its arm, primary springs, damper
                dark.append(move(lathe([(0, .085), (.075, .085), (.082, .078), (.105, .070), (.118, .060), (.120, -.055), (.105, -.075), (0, -.075)], 22, 30), c, None, (s, 1, 1)))
                arm = loft([[(s * (x - .045 + a), b * (1 - .35 * k) - .01, f * (h - .10 - .46 * k)) for a, b in ((-.0, -.07), (.09, -.07), (.09, .07), (-.0, .07))] for k in (0, .5, 1)], sharp=40)
                dark.append(arm)
                metal.append(move(lathe([(.0, .017), (.040, .017), (.046, .010), (.046, 0)], 14, 30), c + A(s * .084, 0, 0), None, (s, 1, 1)))
                for q in (-.115, .115):
                    coil = [(s * (x + .0) + .052 * np.cos(a), .075 + .012 * a / 2.2, f * h + q + .052 * np.sin(a)) for a in np.linspace(0, 2 * np.pi * 3.2, 36)]
                    metal.append(pipe(coil, .0115, 5, smooth_way=False))
                    rubber.append(rod((s * x, .06, f * h + q), (s * x, .075, f * h + q), .066, 14))
                metal.append(rod((s * (x + .10), -.02, f * (h + .19)), (s * (x + .10), .15, f * (h + .19)), .026, 10)), dark.append(rod((s * (x + .10), .10, f * (h + .19)), (s * (x + .10), .27, f * (h + .19)), .034, 10))
            else:
                dark.append(plain((.17, .22, .24), c))
        if low:
            rubber.append(solid((.12, .035, .20), (s * x, .022, 0), .012))
            continue
        # air spring under the body
        z0 = 0
        prof = [(0, .30), (.24, .30), (.265, .27), (.275, .22), (.255, .17), (.265, .14), (.27, .10), (.24, .07), (0, .07)]
        bell = lathe([(r, y * (spring_y / .86) - .0) for r, y in prof], K.SIDES(28, 8), 45)
        turn = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
        rubber.append(move(bell, (s * (x - .02), .0, z0), turn))
        if K.LOD == 0:
            metal.append(rod((s * (x + .10), .08, .42), (s * (x + .13), .40, .30), .022, 8))
    if low:
        dark += [solid((.42, .16, .40), (0, -.10, f * (h - .42)), .03) for f in (1, -1)]
    elif K.LOD == 0:
        for f in (1, -1):  # motors, gear cases, brake calipers and pipes
            dark.append(move(lathe([(0, .30), (.17, .30), (.19, .28), (.19, -.24), (.17, -.26), (0, -.26)], 20, 35), (-.12 * f, .03, f * (h - .46))))
            dark.append(solid((.17, .34, .46), (f * .52, .0, f * (h - .13)), .03))
            for q in (.36, -.28):
                metal.append(solid((.17, .11, .15), (q, .08, f * (h - .30)), .015, 0))
            rubber.append(pipe([(x * .7, .13, f * .2), (x * .4, .20, f * .45), (.1, .16, f * .55)], .014, 6, .08))
            for s in (1, -1):
                yellow.append(solid((.045, .10, .16), (s * (gauge / 2 + .02), .34 - radius, f * (h + radius + .10)), .01, 0)) if False else None
        metal.append(rod((0, .10, 0), (0, .36, 0), .09, 16))
        dark.append(solid((.42, .10, .42), (0, .06, 0), .02, 0))
    else:
        dark.append(plain((.8, .32, base * .72), (0, .02, 0)))
    out += [("metal_dark", join(dark)), ("rubber", join(rubber))]
    if metal:
        out.append(("metal", join(metal)))
    return out


# ---------------------------------------------------------------- couplers and gangways
def coupler(reach=.30, y=0.0):
    """An automatic coupler with a flat face, a cone and a cup; its face is at z = 0, its root at -reach - .25."""
    if K.LOD:
        return [("metal_dark", plain((.36, .30, .13), (0, y, -.065))), ("metal_dark", plain((.15, .15, reach + .20), (0, y, -.12 - (reach + .20) / 2), ("+z",)))]
    out = []
    face = outline([(-.17, -.15, .03), (.17, -.15, .03), (.19, .02, .03), (.15, .15, .03), (-.15, .15, .03), (-.19, .02, .03)], step=K.SIDES(.012, .2))
    head = slab(face, .12, .0 if K.LOD else .008, 1)
    out.append(("metal_dark", move(head, (0, y, -.12))))
    if K.LOD == 0:
        out.append(("metal", move(slab(face * .86, .006, .003, 1), (0, y, -.004))))
        turn = np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]])
        ax = lambda q, at: move(q, at, np.array([[0, 0, -1.0], [0, 1.0, 0], [1.0, 0, 0]]))
        out.append(("metal", ax(lathe([(0, .085), (.018, .083), (.034, .060), (.055, .0), (.060, -.01)], 22, 40), (.085, y - .01, .0))))
        out.append(("gloss_black", ax(lathe([(.0, -.06), (.040, -.05), (.056, .004), (.062, .004)], 22, 40), (-.085, y - .01, .0))))
        out.append(("metal_dark", solid((.30, .07, .10), (0, y - .19, -.06), .012)))
        for k in range(5):
            out.append(("metal", rod((-.10 + .05 * k, y - .19, -.012), (-.10 + .05 * k, y - .19, -.002), .012, 8)))
        out.append(("rubber", pipe([(.17, y + .10, -.14), (.24, y + .02, -.24), (.20, y + .05, -.42)], .016, 7, .06)))
    out.append(("metal_dark", move(loft([[(a * k, y + b * k, z) for a, b in rounded(.20, .20, .06, .05)[::K.SIDES(1, 3)]] for z, k in ((-reach - .30, .72), (-reach - .05, .72), (-.20, 1.0), (-.11, 1.25))], sharp=50))))
    return out


def bellows(outline_in, z0, z1, folds=5, deep=.055, material="rubber"):
    """Folds along Z round a closed outline (x, y): what joins two cars."""
    q = np.asarray(outline_in, float)
    c = q.mean(0)
    d = unit(q - c)
    n = folds * 2 + 1 if K.LOD == 0 else 2
    rows = []
    for k in range(n):
        grow = deep * (k % 2) if K.LOD == 0 else deep * .5
        e = q + d * grow
        rows.append(np.column_stack([e, np.full(len(e), z0 + (z1 - z0) * k / (n - 1))]))
    a = np.array(rows)
    m = a.shape[1]
    i = np.arange(n * m).reshape(n, m)
    a0, b0, c0, d0 = i[:-1].ravel(), i[1:].ravel(), np.roll(i[1:], -1, 1).ravel(), np.roll(i[:-1], -1, 1).ravel()
    t = np.concatenate([np.stack([a0, b0, c0], 1), np.stack([a0, c0, d0], 1)])
    p, nn, t = smooth(a.reshape(-1, 3), t, 20)
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if ((p[t].mean(1)[:, :2] - c) * f[:, :2]).sum() < 0:
        nn, t = -nn, t[:, ::-1]
    # the inner skin, a hand's width further in, is what passengers see
    q2 = c + (q - c) - d * .05
    p2, n2, t2 = K.edge_wall(q2, z0, z1)
    return [(material, (p, nn, t)), ("trim_light", (p2, n2, t2))]


# ---------------------------------------------------------------- on the roof
def roof_unit(long=3.0, wide=1.7, high=.32, y=0.0, fans=2):
    """Air conditioning in a rounded case with grilles and fans; y = 0 is where it meets the roof."""
    sec = lambda k, h: [(-wide / 2 * k, -.10), (-wide / 2 * k, h * .55), (-wide / 2 * k + .10, h * .9), (-wide / 2 * k + .24, h), (wide / 2 * k - .24, h), (wide / 2 * k - .10, h * .9), (wide / 2 * k, h * .55), (wide / 2 * k, -.10)]
    L = long / 2
    rows = [[(a, b, z) for a, b in sec(k, h)] for z, k, h in ((-L, .95, high * .55), (-L + .05, .985, high * .82), (-L + .16, 1, high), (L - .16, 1, high), (L - .05, .985, high * .82), (L, .95, high * .55))]
    out = [("paint_roof", loft(rows, sharp=40))]
    if K.LOD == 0:
        for k in range(fans):
            z = (k - (fans - 1) / 2) * long / fans * .8
            t = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
            out.append(("plastic", move(lathe([(0, -.05), (.262, -.05), (.262, .002), (.27, .018), (.29, .018), (.30, .012)], 28, 30), (0, high, z), t)))
            for r in (.07, .14, .21, .27):
                out.append(("metal_dark", move(lathe([(r - .004, .014), (r + .004, .014)], 24), (0, high, z), t)))
            for a in range(0, 180, 45):
                e = A(np.cos(np.radians(a)), 0, np.sin(np.radians(a))) * .27
                out.append(("metal_dark", plainrod(e * -1 + A(0, high + .012, z), e + A(0, high + .012, z), .004)))
        for s in (1, -1):  # side grilles
            for k in range(int(long / .07) - 6):
                out.append(("plastic", plain((.012, .085, .028), (s * (wide / 2 + .002), high * .30, -L + .24 + k * .07), ("-x" if s > 0 else "+x", "+z", "-z"))))
    return out


def plainrod(a, b, r, sides=5):
    return tube_only(a, b, r, sides)


def pantograph(reach=1.35, mat="metal_dark"):
    """Folded single-arm pantograph as four sets of parts around their own joints. Returns ({part: [(material, part)]}, {part: joint}, degrees).
    The base stays, `lower` turns up about its foot, `upper` about the elbow, `head` about the tip so that the strips stay level."""
    lower, upper = 1.55, 1.75
    foot, y0 = A(0, .22, .80), .22
    a0, b0 = np.radians(4.0), np.radians(3.2)
    elbow = foot + A(0, np.sin(a0) * lower, -np.cos(a0) * lower)
    tip = elbow + A(0, np.sin(b0) * upper, np.cos(b0) * upper)
    s = K.SIDES(10, 4)
    parts = {"base": [], "lower": [], "upper": [], "head": []}
    B = parts["base"]
    for x in (-.52, .52):
        B.append(("metal", tube_only((x, .11, -.95), (x, .11, .95), .028, s)))
    for z in (-.80, .80):
        B.append(("metal", tube_only((-.52, .11, z), (.52, .11, z), .028, s)))
        for x in (-.52, .52):  # ribbed insulators
            t = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
            prof = [(.0, .10), (.030, .10), (.055, .085), (.030, .075), (.055, .055), (.030, .045), (.055, .025), (.030, .015), (.045, .0), (.045, -.10)] if K.LOD == 0 else [(.045, .10), (.045, -.10)]
            B.append(("livery_red", move(lathe(prof, K.SIDES(14, 5), 60), (x, .0, z), t)))
    B.append((mat, tube_only((-.36, .22, .80), (.36, .22, .80), .040, s)))
    if K.LOD == 0:
        B.append((mat, solid((.24, .16, .30), (.12, .17, .62), .02)))
        B.append(("metal", rod((-.20, .19, .70), (-.20, .20, .15), .035, 12)))
        B.append(("metal", rod((-.20, .20, .15), (-.20, .21, -.10), .018, 8)))
    L = parts["lower"]
    L.append(("metal", loft([[(a * w, c[1] + b * w, c[2]) for a, b in K_ring(s)] for c, w in ((foot, .055), (foot * .35 + elbow * .65, .050), (elbow, .040))], sharp=60)))
    if K.LOD == 0:
        L.append((mat, tube_only(foot + A(.09, -.07, -.05), elbow + A(.09, -.05, .05), .013, 7)))
        L.append((mat, rod(elbow + A(-.13, 0, 0), elbow + A(.13, 0, 0), .035, 12)))
    U = parts["upper"]
    for f in (1, -1):
        U.append(("metal", tube_only(elbow + A(f * .08, 0, 0), tip + A(f * .34, 0, 0), .020, s)))
    if K.LOD == 0:
        for q in (.35, .7):
            c = elbow * (1 - q) + tip * q
            w = .08 + .26 * q
            U.append(("metal", tube_only(c - A(w, 0, 0), c + A(w, 0, 0), .012, 7)))
        U.append((mat, tube_only(elbow + A(0, .05, .05), tip + A(0, .02, -.03), .008, 6)))
    U.append(("metal", tube_only(tip - A(.40, 0, 0), tip + A(.40, 0, 0), .018, s)))
    H = parts["head"]
    for dz in (-.17, .17):
        horn = [(-.80, -.17), (-.74, -.07), (-.62, .035), (-.50, .06), (.50, .06), (.62, .035), (.74, -.07), (.80, -.17)]
        way = np.array([(x, tip[1] + y, tip[2] + dz) for x, y in horn])
        H.append(("metal", pipe(way, .014, K.SIDES(8, 4), smooth_way=False)))
        H.append(("gloss_black", solid((1.0, .022, .045), (0, tip[1] + .078, tip[2] + dz), .004, 0)))
    for f in (1, -1):
        H.append((mat, tube_only(tip + A(f * .36, .05, -.17), tip + A(f * .36, .05, .17), .014, K.SIDES(8, 4))))
        if K.LOD == 0:
            H.append((mat, tube_only(tip + A(f * .36, 0, 0), tip + A(f * .36, .05, 0), .016, 8)))
    return parts, dict(base=A(0, 0, 0), lower=foot, upper=elbow, head=tip), (lower, upper, np.degrees(a0), np.degrees(b0))


def raise_angles(arms, up):
    """Turns of lower arm, upper arm and head that lift the head by `up` metres and keep it over the same place, nearly."""
    lower, upper, a0, b0 = arms
    a0, b0 = np.radians(a0), np.radians(b0)
    x0 = -np.cos(a0) * lower + np.cos(b0) * upper
    y0 = np.sin(a0) * lower + np.sin(b0) * upper
    best = min(((abs(np.sin(a) * lower + np.sin(b) * upper - y0 - up) + .3 * abs(-np.cos(a) * lower + np.cos(b) * upper - x0), a, b) for a in np.linspace(a0, 1.45, 300) for b in np.linspace(b0, 1.45, 300)))
    a, b = np.degrees(best[1] - a0), np.degrees(best[2] - b0)
    return a, b  # lower turns about +X by a (its arm points to the rear), upper about -X by a + b, head about +X by b


def K_ring(n):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([np.cos(a), np.sin(a)], 1)


# ---------------------------------------------------------------- driver's place
def picture(corners, u0, v0, u1, v1):
    """A flat piece of a shared picture. corners: lower left, lower right, upper right, upper left as the viewer sees them."""
    c = np.array(corners, float)
    n = unit(np.cross(c[1] - c[0], c[3] - c[0]))
    return c, np.tile(n, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)], float)


def desk(wide=1.9, deep=.62, y=.80, screens=3):
    """Driver's desk: its front edge (towards the driver) at z = 0, it runs ahead to z = deep; y is its height over the floor (floor at y = 0)."""
    out = []
    n = K.SIDES(9, 4)
    rows = []
    for x in np.linspace(-1, 1, n):
        w = x * wide / 2
        bend = -.20 * abs(x) ** 2.2  # the desk wraps round the driver
        rows.append([(w, b, z + bend) for z, b in ((.02, y - .06), (.0, y - .035), (.012, y - .008), (.05, y), (deep * .48, y + .035), (deep * .62, y + .20), (deep * .80, y + .235), (deep, y + .20), (deep, y - .10), (.10, y - .10))])
    out.append(("dash_pad", loft(rows, sharp=38)))
    out.append(("trim_dark", solid((wide * .84, y - .10, .10), (0, (y - .10) / 2, deep - .14), .02)))
    for s in (1, -1):
        out.append(("trim_dark", solid((.24, y - .10, deep - .10), (s * (wide / 2 - .16), (y - .10) / 2, deep * .5 - .16), .025)))
    # screens lie in the slope
    a, b = A(0, y + .040, deep * .475), A(0, y + .200, deep * .615)
    up = unit(b - a)
    nn = unit(np.cross(A(-1, 0, 0), up))
    nn = nn if nn[2] < 0 else -nn
    gap = min(.40, wide * .8 / screens)
    for k in range(screens):
        x = (k - (screens - 1) / 2) * gap
        w, h = gap * .43, .070
        c = (a + b) / 2 + nn * .012 + A(-x, 0, 0) + A(0, 0, -.20 * abs(x / (wide / 2)) ** 2.2)
        q = [c + A(w, 0, 0) - up * h, c + A(-w, 0, 0) - up * h, c + A(-w, 0, 0) + up * h, c + A(w, 0, 0) + up * h]
        uv = [(.04, .02, .36, .98), (.0, .0, .66, 1.0), (.68, .03, .99, .97)][k % 3]
        out.append(("dash" if k % 3 == 0 else "screen", picture(q, *uv)))
        frame = [c - nn * .010 + A(sx * (w + .012), 0, 0) + up * sy * (h + .012) for sx, sy in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
        out.append(("gloss_black", picture(frame, 0, 0, 1, 1)[:3]))
    if K.LOD == 0:
        # power and brake handle at the left hand, radio at the right, buttons in rows
        for x, mat, tall in ((wide * .22, "gloss_black", .13), (-wide * .24, "metal", .07)):
            out.append(("plastic", solid((.09, .02, .16), (x, y + .025, .17), .008)))
            out.append((mat, rod((x, y + .02, .17), (x, y + tall - .02, .15), .010, 10)))
            out.append(("gloss_black", solid((.055, .035, .035), (x, y + tall, .147), .012)))
        rng = np.random.default_rng(3)
        for k in range(16):
            x = -.30 + .040 * k
            c = A(x, y + .022, .235)
            out.append((("lamp_turn_none", "lamp_brake_none", "metal", "lamp_blue_none")[rng.integers(0, 4)], rod(c, c + A(0, .014, 0), .010, 8)))
        out.append(("rubber", pipe([(-wide * .33, y + .05, .20), (-wide * .36, y + .16, .19), (-wide * .37, y + .24, .16)], .006, 6)))
        out.append(("plastic", rod((-wide * .37, y + .235, .16), (-wide * .37, y + .255, .15), .017, 12)))
        out.append(("metal", solid((.42, .02, .24), (0, .12, .36), .006)))
    return out


def driver_seat():
    """On its pillar; hips at the origin, floor .54 below."""
    out = [(("leather" if m == "fabric" else m), q) for m, q in seat_coach(.50)]
    if K.LOD == 0:
        t = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
        out.append(("rubber", move(lathe([(.10, .30), (.12, .25), (.10, .20), (.12, .15), (.10, .10), (.13, .05), (.20, .03), (.21, 0)], 18, 60), (0, -.54, -.02), t)))
        for s in (1, -1):
            out += armrest((s * .28, -.54 + .69, -.06), .30)
    else:
        out.append(("plastic", plain((.16, .36, .16), (0, -.36, -.02))))
    return out


# ---------------------------------------------------------------- lamps
def lens(points, z, material, depth=.012, r=.004):
    """A lens from an outline in the front view."""
    return material, move(slab(points, depth, 0 if K.LOD else r, 1), (0, 0, z))


def strap(x, y, z):
    """A hanging loop on a rail that runs along Z at (x, y)."""
    out = [("rubber", plain((.022, .16, .004), (x, y - .10, z)))]
    a = np.linspace(0, 2 * np.pi, 11)
    out.append(("trim_light", pipe([(x, y - .225 + .050 * np.cos(q), z + .046 * np.sin(q)) for q in a[:-1]] + [(x, y - .175, z)], .0065, 5, closed=True, smooth_way=False)))
    return out
