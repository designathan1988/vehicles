"""Wheels: tyre, rim, brake. Built for the left side, the outside of the wheel looking to +X, the axle on the X axis."""
import numpy as np
from forms import box, brick, curve, face_out, lathe, loft, move, rod, slab, rounded, spin
from model import smooth
from panel import join
from skin import outline, unit


def tyre(radius, width, rim_r, sides=60, grooves=4, crown=0.006, near_side_only=True):
    h = width / 2
    side = radius - rim_r
    ribs, half = [], h - 0.030
    if grooves:
        edges = np.linspace(-half, half, grooves + 2)[1:-1]
        for c in edges[::-1]:
            ribs += [(c + 0.0045, 0), (c + 0.0035, 0.0065), (c - 0.0035, 0.0065), (c - 0.0045, 0)]
    lay = lambda x: radius - crown * (x / half) ** 2 * 0.45
    prof = [(rim_r + 0.002, h * 0.80), (rim_r + 0.010, h * 0.90), (rim_r + side * 0.32, h * 0.985), (rim_r + side * 0.52, h), (rim_r + side * 0.72, h * 0.985),
            (radius - 0.012, h * 0.90), (lay(half) - 0.0008, half + 0.005)]
    prof += [(lay(x) - d, x) for x, d in ribs]
    prof += [(r, -x) for r, x in (prof[:7][::-1] if near_side_only is None else [prof[k] for k in (6, 4, 0)])]  # the inner side is hardly seen
    prof = np.array(prof)
    p, n, t = lathe(prof, sides, 32)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])
    way /= way[-1]
    # corner order follows lathe: for every segment two rings of sides + 1
    u = np.tile(np.linspace(0, 2, sides + 1), 2 * (len(prof) - 1))
    v = np.concatenate([np.repeat([way[k], way[k + 1]], sides + 1) for k in range(len(prof) - 1)])
    return p, n, t, np.stack([u, v], 1)


def arm(inner, outer, wide, deep, rows=5, flare=0.5):
    """One spoke arm from (radius, angle, x) to (radius, angle, x). Returns its bright face and its dark sides."""
    face, dark, sect = [], [], []
    for s in np.linspace(0, 1, rows):
        r = inner[0] + (outer[0] - inner[0]) * s
        a = np.radians(inner[1] + (outer[1] - inner[1]) * s ** 1.25)
        x = inner[2] + (outer[2] - inner[2]) * s ** 2.0
        w = wide[0] + (wide[1] - wide[0]) * s + flare * 0.012 * max(0, s - 0.8) / 0.2
        d = deep[0] + (deep[1] - deep[0]) * s
        radial, side = np.array([0, np.cos(a), np.sin(a)]), np.array([0, -np.sin(a), np.cos(a)])
        c = radial * r
        X = np.array([1.0, 0, 0])
        hw, ch = w / 2, 0.0028
        sect.append([c + X * x - side * (hw - ch), c + X * x + side * (hw - ch), c + X * (x - ch) + side * hw, c + X * (x - d) + side * hw * 0.72, c + X * (x - d) - side * hw * 0.72, c + X * (x - ch) - side * hw])
    a = np.array(sect)
    i = np.arange(rows * 6).reshape(rows, 6)
    def band(cols):
        t = []
        for j in cols:
            k = (j + 1) % 6
            t += [np.stack([i[:-1, j], i[1:, j], i[1:, k]], 1), np.stack([i[:-1, j], i[1:, k], i[:-1, k]], 1)]
        return np.concatenate(t)
    p = a.reshape(-1, 3)
    out = []
    whole = band(range(6))
    v = np.einsum("ij,ij->i", p[whole[:, 0]], np.cross(p[whole[:, 1]], p[whole[:, 2]])).sum()
    for cols in ((0,), (1, 2, 3, 4, 5)):
        t = band(cols)
        out.append(smooth(p, t if v > 0 else t[:, ::-1], 30))
    return out


BARREL_IN = False  # True: the barrel looks at the axle, where the eye is


def star(rim_r, half, style, sides=60, near=False):
    """The rim. half: half the tyre's width. Returns {material: part}."""
    lip, bed = rim_r + 0.0075, rim_r - 0.012
    out = {"rim": [], "gloss_black": [], "chrome": [], "metal": []}
    bright = [(rim_r + 0.001, half * 0.80), (lip, half * 0.82), (lip + 0.0005, half * 0.845), (lip - 0.004, half * 0.862), (bed, half * 0.80), (bed - 0.004, half * 0.70)]
    out["rim"].append(lathe(bright[::-1], sides, 40))
    out["gloss_black"].append(lathe([(bed - 0.004, half * 0.70), (bed - 0.008, half * 0.30), (bed - 0.004, -half * 0.55), (lip - 0.004, -half * 0.80), (lip, -half * 0.86), (rim_r + 0.001, -half * 0.80)], max(20, sides * 2 // 5), 40))
    if BARREL_IN:
        q = out["gloss_black"][-1]
        out["gloss_black"][-1] = (q[0], -q[1], q[2][:, ::-1])
    face_x, hub_x, hub_r = half * 0.73, half * 0.60, 0.060
    kinds = {"twin": (5, ((-7.0, -13.5), (7.0, 13.5)), (0.026, 0.017), (0.030, 0.020)), "blade": (10, ((-3, 6),), (0.022, 0.026), (0.030, 0.018)), "steel": (0, (), (0, 0), (0, 0)), "five": (5, ((0, 0),), (0.050, 0.040), (0.036, 0.024))}
    count, arms, wide, deep = kinds[style]
    for k in range(count):
        c = 90 + 360 / count * k
        for a, b in arms:
            f, d = arm((hub_r * 0.62, c + a, hub_x), (bed - 0.0035, c + b, face_x), wide, deep, 3 if near else 6)
            out["rim"].append(f), out["gloss_black"].append(d)
    if count:
        out["rim"].append(lathe([(0.0, hub_x - 0.004), (0.031, hub_x - 0.004), (0.033, hub_x + 0.0005), (hub_r - 0.004, hub_x + 0.0005), (hub_r, hub_x - 0.004)], 20 if near else 60, 30))
        out["gloss_black"].append(lathe([(hub_r, hub_x - 0.004), (hub_r + 0.004, hub_x - 0.040), (0.035, hub_x - 0.044)], 20 if near else 60, 30))
        out["gloss_black"].append(lathe([(0.0, hub_x + 0.0035), (0.024, hub_x + 0.003), (0.0285, hub_x + 0.0005), (0.0295, hub_x - 0.004)], 16 if near else 44, 50))
        for k in range(0 if near else 5):
            a = np.radians(90 + 36 + 72 * k)
            at = np.array([0, np.cos(a), np.sin(a)]) * 0.0455
            out["metal"].append(rod(at + [hub_x - 0.016, 0, 0], at + [hub_x - 0.0025, 0, 0], 0.0088, 6))
            out["gloss_black"].append(move(lathe([(0.0088, hub_x + 0.0008), (0.0120, hub_x + 0.0008)], 16), at))
    else:
        out["rim"].append(lathe([(0, half * .62), (0.03, half * .62), (0.036, half * .55), (0.075, half * .52), (0.085, half * .60), (0.125, half * .66), (0.150, half * .50), (bed - .01, half * .42), (bed - .004, half * .30)], sides, 40))
    out["rubber"] = [rod(np.array([half * 0.70, 0, 0]) + np.array([0, np.cos(a), np.sin(a)]) * (bed - 0.006), np.array([half * 0.86, 0, 0]) + np.array([0, np.cos(a), np.sin(a)]) * (bed - 0.016), 0.0032, 7) for a in [np.radians(54)]]
    return {k: join(v) for k, v in out.items() if v}


def disc(radius=0.138, x=0.012, sides=52):
    t = 0.011
    brake = [(0.074, x + t), (radius - 0.0015, x + t), (radius, x + t - 0.0015), (radius, x + 0.004), (radius - 0.012, x + 0.003), (radius - 0.012, x - t), (0.060, x - t)]
    hat = [(0.0, x + 0.050), (0.060, x + 0.050), (0.066, x + 0.045), (0.070, x + t), (0.074, x + t)]
    return {"brake": lathe(brake, sides, 30), "metal": lathe(hat, 22, 40)}


def caliper(radius=0.138, x=0.012, angle=150, colour="metal"):
    """Fixed to the hub carrier, straddles the disc. angle: degrees from up towards the front."""
    r = radius - 0.018
    body = []
    outer = outline([(-0.078, -0.030, .010), (-0.050, -0.038, .02), (0.050, -0.038, .02), (0.078, -0.030, .010), (0.070, 0.030, .012), (0.045, 0.040, .02), (-0.045, 0.040, .02), (-0.070, 0.030, .012)])
    turn = np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])  # slab's z to x
    front = move(slab(outer, 0.026, 0.007, 3), turn=turn)
    body.append(move(front, (x + 0.016, r, 0)))
    body.append(move(slab(outer * [0.86, 0.9], 0.040, 0.0), (x - 0.056, r, 0), turn))
    body.append(brick((0.080, 0.018, 0.118), 0.004, (x - 0.004, r + 0.034, 0)))
    pads = [brick((0.010, 0.046, 0.108), 0.002, (x + s * 0.0165, r - 0.004, 0)) for s in (1, -1)]
    a = np.radians(angle)
    m = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    hose = rod((x - 0.05, r + 0.02, -0.03), (x - 0.12, r + 0.06, -0.05), 0.005, 7)
    return {"brake_paint": move(join(body), turn=m), "metal": move(join(pads), turn=m), "rubber": move(hose, turn=m)}


def wheel(spec, style="twin", near=False):
    """spec: radius, width, rim radius. Returns ({material: (p, n, t, uv or None)}, fixed parts)."""
    radius, width, rim_r = spec
    p, n, t, uv = tyre(radius, width, rim_r, 20 if near else 52, 0 if near else 3)
    turning = {"tyre": (p, n, t, uv)}
    for k, v in star(rim_r, width / 2, style, 20 if near else 80, near).items():
        turning[k] = v + (None,)
    d = disc(sides=14 if near else 48)
    for k, v in d.items():
        turning[k] = (join([turning[k][:3], v]) if k in turning else v) + (None,)
    return turning, caliper()
