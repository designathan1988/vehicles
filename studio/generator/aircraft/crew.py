"""Where the crew sits: seats, yokes, sticks, pedals, side by side in every aircraft."""
from aero import *
from cabin import cushion_block, head_rest, interp_dir, pad, seat_path, stitch


def pilot_seat(m, hip, floor, half=.235, sewn=True, legs="rails"):
    """A crew seat with bolsters, head rest, belts and a base down to the floor. hip: place of the hips."""
    hip = np.array(hip, float)
    if m.lod:
        m.add("vehicle", "leather", *box((half * 2, .13, .46), .03, 1, hip + [0, -.10, .13]))
        m.add("vehicle", "leather", *move(box((half * 2 * .96, .66, .11), .03, 1), hip + [0, .27, -.20], spin("x", -15)))
        m.add("vehicle", "leather", *box((.24, .16, .08), .02, 1, hip + [0, .70, -.33]))
        m.add("vehicle", "dark", *brick((.32, hip[1] - floor - .16, .32), .01, (hip[0], (hip[1] - .16 + floor) / 2, hip[2] + .08)))
        return
    cu, ba = seat_path(hip)
    for path, bolster in ((cu, .034), (ba, .046)):
        sides, middle, lines = pad(path, half, .1, bolster, None, None)
        m.add("vehicle", "leather", *sides)
        m.add("vehicle", "fabric", *middle)
        nn = np.array([r[1] for r in path])
        for line in lines if sewn else ():
            stitch(m, "vehicle", curve(line[1:-1] + nn[1:-1] * .0012, .05), interp_dir(nn[1:-1], line[1:-1], curve(line[1:-1], .05)))
    head_rest(m, "vehicle", hip)
    m.add("vehicle", "cockpit_dark", *box((half * 1.75, .05, .38), .012, 1, hip + [0, -.135, .12]))
    low = hip[1] - .16 - floor
    if legs == "column":
        m.add("vehicle", "cockpit_dark", *box((.26, low - .04, .26), .02, 1, (hip[0], floor + low / 2 + .02, hip[2] + .10)))
        m.add("vehicle", "cockpit_dark", *box((.40, .05, .56), .015, 1, (hip[0], floor + .025, hip[2] + .08)))
    else:
        for x in (-.17, .17):
            for z in (-.08, .30):
                m.add("vehicle", "steel", *rod(hip + [x, -.155, z], (hip[0] + x, floor + .02, hip[2] + z * 1.15), .012, 8))
            m.add("vehicle", "metal_dark", *brick((.034, .022, .60), .004, (hip[0] + x, floor + .012, hip[2] + .10)))
    # harness: two shoulder straps, a lap belt and its round lock
    for s in (1, -1):
        way = curve([(s * .055, .60, -.205), (s * .085, .45, -.150), (s * .075, .25, -.078), (s * .035, .05, .028)], .06) + hip
        m.add("vehicle", "belt", *ribbon(way, np.tile(unit(np.array([0, .25, 1.0])), (len(way), 1)), .042, .008))
        way = curve([(s * .235, -.06, -.04), (s * .16, .030, .035), (s * .04, .045, .075)], .05) + hip
        m.add("vehicle", "belt", *ribbon(way, np.tile(unit(np.array([0, .9, .45])), (len(way), 1)), .044, .004))
    m.add("vehicle", "belt_buckle", *move(lathe([(0, .012), (.026, .012), (.030, .006), (.030, 0)], 16, 40), hip + [0, .048, .078], aim((0, .8, .6)) @ TO_Z))
    # arm rests
    for s in (1, -1):
        m.add("vehicle", "leather", *move(cushion_block((.055, .040, .30), 5, 6, .004), hip + [s * (half + .045), .165, .05]))
        m.add("vehicle", "cockpit_dark", *rod(hip + [s * (half + .035), .155, -.10], hip + [s * half * .92, .06, -.16], .013, 8))


def yoke(m, node, hands, tilt=20, wide=.165, high=.085, column=None, grips=False):
    """A two-horned wheel. hands: the middle between both hands. Turns about its own shaft."""
    at = np.array(hands, float)
    turn = spin("x", tilt) @ spin("y", 180)
    m.node(node, at)
    s8 = m.n(9, 4)
    for s in (1, -1):
        way = [(0, -.045, -.018), (s * .07, -.050, -.012), (s * .13, -.045, 0), (s * wide, -.005, 0), (s * (wide - .006), high, .004)]
        m.add(node, "cockpit_dark", *move(pipe(way, .0135, s8, .10 if m.lod else .025, up=(0, 0, 1)), at, turn))
        if not m.lod:
            m.add(node, "leather", *move(pipe([(s * wide, -.012, 0), (s * (wide + .001), .03, 0), (s * (wide - .006), high - .008, .004)], .0175, 10, .02, up=(0, 0, 1)), at, turn))
            m.add(node, "red", *move(lathe([(0, .008), (.007, .007), (.008, 0)], 10, 40), at + turn @ np.array([s * (wide - .008), high + .012, .004]), turn @ spin("x", -90) @ TO_Z))
            m.add(node, "knob", *move(box((.022, .012, .014), .003, 1), at + turn @ np.array([s * (wide - .024), high - .004, .008]), turn))
        if grips:
            m.node("grip_l" if s < 0 else "grip_r", at + turn @ np.array([s * wide, .035, .012]), node)
    m.add(node, "cockpit_dark", *move(box((.115, .075, .042), .012, 1), at + turn @ np.array([0, -.045, -.022]), turn))
    if not m.lod:
        m.add(node, "chrome", *move(brick((.05, .012, .002), .0008), at + turn @ np.array([0, -.040, .0002]), turn))
    shaft = turn[:, 2]
    m.part(node, "steer", shaft, ratio=1.0)
    if column is not None:
        m.add("vehicle", "cockpit_dark", *rod(at + turn @ np.array([0, -.045, -.04]), column, .021, m.n(12, 5)))
    return shaft


def pedals(m, x, floor, z, gap=.095):
    for s in (1, -1):
        turn = spin("x", 32)
        at = np.array([x + s * gap, floor + .115, z])
        m.add("vehicle", "steel", *move(box((.095, .155, .012), .004, 1), at, turn))
        if m.lod:
            continue
        for k in np.linspace(-.38, .38, 5):
            m.add("vehicle", "rubber", *move(brick((.086, .010, .006), .002), at + turn @ np.array([0, .155 * k, -.009]), turn))
        m.add("vehicle", "metal_dark", *rod(at + [0, -.03, .012], (x + s * gap, floor + .02, z + .10), .011, 8))
        m.add("vehicle", "metal_dark", *rod((x + s * (gap - .04), floor + .03, z + .10), (x + s * (gap + .04), floor + .03, z + .10), .014, 8))


def lever(m, at, high, knob, size=(.034, .030, .022), lean=0, node="vehicle"):
    """A quadrant lever with its knob. at: foot."""
    d = spin("x", lean) @ np.array([0, 1.0, 0])
    at = np.array(at, float)
    m.add(node, "steel", *rod(at, at + d * high, .005, 6))
    m.add(node, knob, *move(box(size, .006, 1), at + d * high, spin("x", lean)))


def stud(size, sides=4):
    """A button that shows only what sticks out."""
    w, h, d = np.array(size, float) / [2, 2, 1]
    q = np.array([[-w, -h], [w, -h], [w, h], [-w, h]])
    p, n, t = ruled([np.column_stack([q * k, np.full(4, z)]) for k, z in ((1.0, 0), (.86, d))], 30, caps=False)
    top = np.column_stack([q * .86, np.full(4, d)])
    return join([(p, n, t), (top, np.tile([0, 0, 1.0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]))])


def switches(m, at, turn, size, rows, columns, lit=.15, seed=1):
    """A field of buttons and toggles on a plate."""
    if m.lod:
        return
    rng = np.random.default_rng(seed)
    parts, bright = [], []
    for r in range(rows):
        for c in range(columns):
            x, y = (c + .5) / columns * size[0] - size[0] / 2, (r + .5) / rows * size[1] - size[1] / 2
            k = rng.random()
            w = min(size[0] / columns, size[1] / rows)
            q = np.array(at) + turn @ np.array([x, y, 0])
            if k < lit:
                bright.append(move(stud((w * .62, w * .42, .004)), q, turn))
            elif k < .55:
                parts.append(move(stud((w * .5, w * .5, .005)), q, turn))
            elif k < .85:
                parts.append(move(stud((w * .20, w * .24, .015)), q, turn @ spin("x", -12)))
            else:
                parts.append(move(lathe([(0, .014), (w * .30, .013), (w * .34, 0)], 7, 40), q, turn @ TO_Z))
    if parts:
        m.add("vehicle", "knob", *join(parts))
    if bright:
        p, n, t = join(bright)
        m.add("vehicle", "screen", p, n, t, np.tile([.5, .5], (len(p), 1)), mark=1.0, tint=(.35, .42, .30))
