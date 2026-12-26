"""medium.glb, far.glb and distant.glb: one mesh, one material, colours and marks at the corners. python fleet.py [body]"""
import paths
import importlib, sys, time
import numpy as np
import exterior
import panel as P
from forms import lathe
from glb import Glb
from model import facing, smooth
from skin import All, Any, Grow, Half, Line, Out, Skin, outline, plan_view, unit
from thin import mo

OUT = paths.VEHICLES
DARK, TYRE, RIM, CABIN = (.022, .022, .023), (.020, .020, .021), (.42, .43, .45), (.030, .030, .032)
BLACK = (.010, .010, .011)
LENS = {2: (.62, .65, .70), 3: (.32, .010, .010), 4: (.030, .036, .038), 7: BLACK, 8: (.75, .24, .015), 9: (.75, .24, .015), 12: (.75, .75, .75), 13: (.80, .80, .80), 1: (1, 1, 1), 0: DARK, 10: CABIN}


class Fleet:
    """Triangles with their colour, part, movement and what they move about."""

    def __init__(self):
        self.p, self.n, self.c, self.a, self.m, self.t, self.count = [], [], [], [], [], [], 0

    def add(self, p, n, t, part, limb=0, about=(0, 0), colour=None):
        p, n, t = np.asarray(p, float), np.asarray(n, float), np.asarray(t, int)
        self.p.append(p), self.n.append(n), self.t.append(t + self.count)
        self.c.append(np.tile([*(colour or LENS[part]), 1.0], (len(p), 1)) if colour is None or len(np.shape(colour)) == 1 else np.column_stack([colour, np.ones(len(p))]))
        self.a.append(np.tile(np.array(about, float), (len(p), 1))), self.m.append(np.tile([float(part), float(limb)], (len(p), 1)))
        self.count += len(p)

    def triangles(self):
        return sum(len(t) for t in self.t)

    def save(self, path):
        g = Glb()
        p, n, t = np.concatenate(self.p), unit(np.concatenate(self.n)), np.concatenate(self.t)
        prim = g.primitive("paint", p, n, t, np.concatenate(self.a), np.concatenate(self.m), np.concatenate(self.c).astype("f4"))
        g.node("vehicle", primitives=[prim])
        return g.save(path)


def quad(fl, corners, part, limb=0, about=(0, 0), colour=None):
    c = np.array(corners, float)
    n = unit(np.cross(c[1] - c[0], c[2] - c[0]))
    fl.add(c, np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]], part, limb, about, colour)


def car_zones(b, level, rear, front):
    """What lies where on a car with four doors and a gate or lid: (field, part) and (field, movement)."""
    L, d = b.L, b.design
    belt = b.belt
    corner, side, end = belt.at(*getattr(d, "CORNER_F", (.838, 1.70))), belt.at(*getattr(d, "CORNER_R", (.838, -1.62))), belt.far[-1]
    box = lambda u0, u1, y0, y1: Line(outline([(u0, y0), (u1, y0), (u1, y1), (u0, y1)]), belt)
    rest = []
    if level == "medium":
        ty0, ty1, ry0, ry1 = getattr(d, "FLEET_LAMPS", (.806, .846, .776, .806))  # heights of the rear turn and reversing lamps
        turn_f, turn_r, back = All(L["lamp_front"], box(corner + .015, 9, 0, 2), r=0), All(L["lamp_rear"], box(side + .06, end - .50, ty0, ty1), r=0), All(L["lamp_rear"], box(side + .06, end - .50, ry0, ry1), r=0)
        rest = [(turn_f, 8), (turn_r, 8), (back, 12), (L["lamp_front"], 2), (L["lamp_rear"], 3), (L["screen_f"], 4), (All(L["screen_r"], rear, r=0), 4), (L["pane_f"], 4), (L["pane_r"], 4), (L["pane_q"], 4), (L["dlo"], 7), (L["grille_slot"], 7), (L["intake"], 7), (L["vent"], 7),
                (All(L["lip_f"], Half((0, 0, -1), -1.0), r=0), 0), (All(L["diffuser"], Half((0, 0, 1), -1.0), r=0), 0), (All(L["sill"], Half((0, 0, 1), 1.0), Half((0, 0, -1), 1.0), r=0), 0)] + ([(L["clad"], 0)] if "clad" in L else [])
    else:
        rest = [(L["lamp_front"], 2), (L["lamp_rear"], 3), (L["screen_f"], 4), (All(L["screen_r"], rear, r=0), 4), (L["dlo"], 4), (L["intake"], 7)]
    limbs = [(All(L["hood"], front, r=0), 5), (All(L["tailgate"], rear, r=0), getattr(d, "LID_LIMB", 7)), (L["door_f"], 2)] if level == "medium" else []
    return rest, limbs


def zones(b, level):
    """The half skin cut into parts: list of (triangles kept, part, movement)."""
    L, d = b.L, b.design
    rear, front = Half((0, 0, 1), getattr(d, "BACK_FROM", -.9)), Half((0, 0, -1), -.5)
    if hasattr(d, "fleet_zones"):  # another kind of body says itself what lies where
        rest, limbs = d.fleet_zones(b, level)
    else:
        rest, limbs = car_zones(b, level, rear, front)
    s = Skin(b.base.b, b.base.m, b.base.t)
    arches = [L["arch_f"], L["arch_r"]] + ([L["bed"]] if "bed" in L else [])  # what is cut away
    for f in arches + [f for f, _ in rest] + [f for f, _ in limbs]:
        s.refine(f, .006 if level == "medium" else .02, .5, .05 if level == "medium" else .15, reach=.6, rounds=4)
        s.guard(f, 0.0, .02 if level == "medium" else .08, 4)
        s.cut(f)
    keep = np.ones(len(s.t), bool)
    for f in arches:
        keep &= ~s.below(f)
    part, limb = np.full(len(s.t), -1), np.zeros(len(s.t), int)
    for f, tag in rest:
        part[(part < 0) & s.below(f)] = tag
    part[part < 0] = 1
    for f, k in limbs:
        limb[(limb == 0) & s.below(f)] = k
    return s, keep, part, limb


def slim(s, keep, part, limb, target, bend, error):
    """One pass over the whole skin, its parts kept apart by doubled corners."""
    t, zone = s.t[keep], (part * 16 + limb)[keep]
    key = t.reshape(-1).astype(np.int64) * 1024 + np.repeat(zone, 3)
    u, inv = np.unique(key, return_inverse=True)
    v = u // 1024
    p, n = s.b[v], s.m[v]
    idx = inv.reshape(-1, 3)
    lock = (np.abs(p[:, 0]) < 1e-6).astype(np.uint8) * 0
    dst = np.zeros(idx.size, "u4")
    k = mo.simplify_with_attributes(dst, np.ascontiguousarray(idx.ravel(), "u4"), np.ascontiguousarray(p, "f4"), np.ascontiguousarray(n, "f4"), np.array([bend] * 3, "f4"), target_index_count=target * 3, target_error=error, options=4, vertex_lock=lock)
    t = dst[:k].reshape(-1, 3).astype(int)
    z = (u % 1024)[t[:, 0]]
    return p, n, t, z // 16, z % 16


def body(fl, b, level, target):
    s, keep, part, limb = zones(b, level)
    P_, N, T, Z, K = slim(s, keep, part, limb, target // 2, .05, .05 if level == "medium" else .25)
    d = b.design
    hx = d.HINGE_X
    for z in np.unique(Z):
        for k in np.unique(K[Z == z]):
            tri = T[(Z == z) & (K == k)]
            used, inv = np.unique(tri, return_inverse=True)
            p, n, t = P_[used], N[used], inv.reshape(-1, 3)
            for side in (1, -1):
                q, m, tt = p * [side, 1, 1], n * [side, 1, 1], t if side > 0 else t[:, ::-1]
                tag = int(z) if z != 8 or side > 0 else 9
                lim, about = int(k), (0, 0)
                if k == 2:
                    lim, about = (2, (-hx, d.HINGE["door_f"][0])) if side < 0 else (0, (0, 0))
                elif k == 5:
                    about = d.HOOD_PIVOT
                elif k in (6, 7, 8):
                    about = d.GATE_PIVOT
                elif k == 9:
                    about = (side * d.LEAF_PIVOT[0], d.LEAF_PIVOT[1])
                tag = getattr(d, "FLEET_SWAP", {}).get((tag, side), tag)
                own = getattr(d, "FLEET_COLOUR", {}).get(tag)  # a stripe with its own colour
                if own:
                    fl.add(q, m, tt, 0, lim, about, own)
                    continue
                if tag in (8, 9):  # each lens blinks around its own middle
                    for end in (1, -1):
                        c = q[tt].mean(1)[:, 2] * end > 0
                        if c.any():
                            u2, i2 = np.unique(tt[c], return_inverse=True)
                            mid = (q[u2].min(0) + q[u2].max(0)) / 2
                            fl.add(q[u2], m[u2], i2.reshape(-1, 3), tag, 4, mid[:2])
                    continue
                fl.add(q, m, tt, tag, lim, about)


def wheels(fl, d, sides, spokes, both_faces):
    radius, width, rim_r = d.TYRE
    base = d.WHEELS["wheel_fl"][2] - d.WHEELS["wheel_rl"][2]
    h = width / 2
    for node, hub in d.WHEELS.items():
        s = np.sign(hub[0])
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        ring = lambda r, x: np.column_stack([np.full(sides, x), r * np.cos(a), r * np.sin(a)])
        i, j = np.arange(sides), (np.arange(sides) + 1) % sides
        rows = [ring(rim_r * .98, h * .80), ring(radius * .985, h * .92), ring(radius, h * .6), ring(radius, -h * .8)]
        p, n, t, c = [], [], [], []
        at = 0
        for k in range(3):
            if k == 1 and sides < 9:
                continue
            q = np.concatenate([rows[k], rows[k + 1]])
            nx = np.array([1.0, 0, 0]) if k == 0 else np.zeros(3)
            m = np.concatenate([unit(rows[k] * [0, 1, 1]) * (.25 if k == 0 else 1) + nx, unit(rows[k + 1] * [0, 1, 1]) * (.25 if k == 0 else 1) + nx])
            tri = np.concatenate([np.stack([i, i + sides, j], 1), np.stack([j, i + sides, j + sides], 1)]) + at
            p.append(q), n.append(unit(m)), t.append(tri), c.append(np.tile(TYRE, (len(q), 1)))
            at += len(q)
        # the rim: bright and dark sectors stand for spokes
        for k in range(sides):
            col = (RIM if k % 2 == 0 else BLACK) if spokes else (.17, .17, .18)
            q = np.array([[h * .70, 0, 0], rows[0][k] * [.97, 1, 1], rows[0][(k + 1) % sides] * [.97, 1, 1]])
            p.append(q), n.append(np.tile([1.0, 0, 0], (3, 1))), t.append(np.array([[0, 1, 2]]) + at), c.append(np.tile(col, (3, 1)))
            at += 3
        p, n, t, c = np.concatenate(p), np.concatenate(n), np.concatenate(t), np.concatenate(c)
        f = facing(p, t)
        t = np.where(((f * n[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t)
        p, n, t = p * [s, 1, 1] + hub, n * [s, 1, 1], t if s > 0 else t[:, ::-1]
        steered = node[6] == "f"
        fl.add(p, n, t, hub[0] if steered else 0, -base if steered else 1, (hub[1], hub[2]), c)


def car_inside(fl, b, quad):
    """What the kerb door uncovers: a dark cabin and the door's own inner face; and the plates."""
    d = b.design
    z0, z1 = d.LATCH["door_f"][0] + .022, d.HINGE["door_f"][0] - .024
    x0, y0, y1 = getattr(d, "DOOR_HOLE", (.80, .30, .97))  # the kerb door's inner face: how far out, its foot, its belt
    quad(fl, [(-.60, y0 + .02, z0), (-.60, y0 + .02, z1), (-.60, y1 - .01, z1), (-.60, y1 - .01, z0)], 10)
    quad(fl, [(-x0 - .03, y0, z0), (-x0 - .03, y0, z1), (-.60, y0 + .02, z1), (-.60, y0 + .02, z0)], 10)
    quad(fl, [(-x0, y0, z0), (-x0, y1, z0), (-x0, y1, z1), (-x0, y0, z1)], 10, 2, (-d.HINGE_X, d.HINGE["door_f"][0]))
    # plates
    f, r = b.at(0, d.PLATE_F, b.belt, (0, 0, 1))[0], b.at(0, d.PLATE_R, exterior.front_view, (0, 0, -1))[0]
    y, z = f[1], f[2] + .014
    quad(fl, [(-.2, y - .065, z), (.2, y - .065, z), (.2, y + .065, z), (-.2, y + .065, z)], 13)
    y, z = r[1], r[2] - .006
    quad(fl, [(.2, y - .065, z), (-.2, y - .065, z), (-.2, y + .065, z + .012), (.2, y + .065, z + .012)], 13, *getattr(d, "PLATE_LIMB", (getattr(d, "LID_LIMB", 7), d.GATE_PIVOT)))  # the lid carries the plate, unless a design says otherwise


def medium(b, path):
    fl, d = Fleet(), b.design
    wheels(fl, d, 14, True, False)
    # mirrors
    for s in (1, -1):
        foot = b.at(*d.MIRROR)[0] * [s, 1, 1]
        from forms import brick
        p, n, t = brick((.10, .12, .09), .03)  # the game measures this level with its mirrors: they stay inside the slack
        limb = dict(limb=2, about=(-d.HINGE_X, d.HINGE["door_f"][0])) if s < 0 else {}
        fl.add(p + foot + [s * .060, .062, .02], n, t, 1, **limb)
    getattr(d, "fleet_inside", car_inside)(fl, b, quad)
    getattr(d, "fleet_extra", lambda *_: None)(fl, b, "medium")
    body(fl, b, "medium", 1960 - fl.triangles())
    print("medium", fl.triangles(), fl.save(path) // 1024, "KB")


def far(b, path):
    fl, d = Fleet(), b.design
    wheels(fl, d, 6, False, False)
    getattr(d, "fleet_extra", lambda *_: None)(fl, b, "far")
    body(fl, b, "far", 296 - fl.triangles())
    print("far", fl.triangles(), fl.save(path) // 1024, "KB")


def distant(b, path):
    """A hull by hand: four rings from the sill to the roof."""
    fl, d = Fleet(), b.design
    rings = d.HULL
    c = np.array([0, .7, 0])
    def face(q, part, colour=None):
        q = np.array(q, float)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ (q.mean(0) - c) < 0:
            q, n = q[::-1], -n
        k = len(q)
        # corners lean outward, so the light runs round the hull
        nn = unit(unit(n) * .75 + unit((q - c) * [1, 1.4, .5]) * .45)
        fl.add(q, nn, [[0, i, i + 1] for i in range(1, k - 1)], part, colour=colour)
    M = lambda p: (-p[0], p[1], p[2])
    low, wide, belt, roof = rings["low"], rings["wide"], rings["belt"], rings["roof"]
    for s in (lambda p: p, M):
        face([s(low[0]), s(low[1]), s(wide[1]), s(wide[0])], 1)
        face([s(wide[0]), s(wide[1]), s(belt[1]), s(belt[0])], 1)
        face([s(low[1]), s(wide[2]), s(wide[1])], 1)
        face([s(wide[1]), s(wide[2]), s(belt[2]), s(belt[1])], 1)
        face([s(belt[0]), s(belt[1]), s(roof[1]), s(roof[0])], 4)
        for hub in (d.HUBS[0], d.HUBS[1]):
            (r, high), x = getattr(d, "DISTANT_WHEEL", (.33, .47)), d.WHEELS["wheel_fl"][0] + d.TYRE[1] / 2 + .022
            face([s((x, 0, hub + r * .5)), s((x, high, hub + r * .95)), s((x, high, hub - r * .95)), s((x, 0, hub - r * .5))], 0, TYRE)
    pair = lambda a, b_, part, colour=None: face([a, b_, M(b_), M(a)], part, colour)
    pair(low[1], wide[2], 1)
    pair(wide[2], belt[2], 1)
    pair(belt[2], belt[1], 1)
    pair(belt[1], roof[1], 4)
    pair(roof[1], roof[0], 1)
    pair(roof[0], belt[0], 4)
    pair(belt[0], wide[0], 1)
    pair(wide[0], low[0], 1)
    for a, z0, part in ((belt[2], .012, 2), (belt[0], -.012, 3)):  # two lamps ahead, two behind
        other = wide[2] if part == 2 else wide[0]
        for s in (1, -1):
            top, low_ = np.array(a), np.array(other)
            y0, y1 = .16, .42
            edge = lambda k, x: (s * x, *(top + (low_ - top) * k)[1:] + [0, z0])
            face([edge(y0, top[0] * .55), edge(y0, top[0] * .96), edge(y1, top[0] * .96), edge(y1, top[0] * .55)], part)
    print("distant", fl.triangles(), fl.save(path) // 1024, "KB")


def main(name):
    d = importlib.import_module("bodies." + name)
    P.COARSE = 1
    b = exterior.Body(d)
    for f in (medium, far, distant):
        f(b, f"{OUT}models/{name}/{f.__name__}.glb")


if __name__ == "__main__":
    t = time.time()
    main(sys.argv[1] if len(sys.argv) > 1 else "caure_lume")
    print(round(time.time() - t, 1), "s")
