"""Settles a planned movement against the bodywork: small, smooth shifts of hips, spine, head, feet, knees, elbows and hands, found for all pictures at once.

The planned tracks stay the aim. The body is a chain of balls fitted to the skin of the reference people; the solver (Gauss-Newton over splines in time) keeps
every ball out of the sheet metal, the hands on what they hold, standing feet where they stand, and the shifts small and smooth."""
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, diags, vstack
from scipy.sparse.linalg import spsolve
from forms import spin
from riders import mat_quat, quat_mat, slerp

FINGERS = ("index", "middle", "ring", "pinky")
KNOT = .22          # seconds between the knots of a shift
MARGIN = .009       # metres of air that the balls keep
DIMS = [("hips", .16), ("sway", .22), ("head", .35), ("yaw", .4), ("foot_l", .12), ("foot_r", .12), ("knee_l", .8), ("knee_r", .8), ("hand_l", .15), ("hand_r", .15), ("elbow_l", .8), ("elbow_r", .8), ("wrist_l", .45), ("wrist_r", .45)]
WIDE = {n: 1 if n == "yaw" else 3 for n, _ in DIMS}
SIZE = np.concatenate([np.full(WIDE[n], s) for n, s in DIMS])
AT = dict(zip([n for n, _ in DIMS], np.cumsum([0] + [WIDE[n] for n, _ in DIMS[:-1]])))
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
mul = lambda a, b: np.einsum("nij,njk->nik", a, b)
act = lambda m, v: np.einsum("nij,nj->ni", m, v)
flip = lambda m: np.swapaxes(m, -1, -2)


class Solid:
    """Places on the surface of something solid, and which way is out there. A place straight behind the surface, not deeper than thick, is inside;
    one past the rim of an open sheet of trim is not. soft: how far a body may sink in. turns: moves with the person's door."""

    def __init__(self, places, normals, soft=0.0, thick=.07, turns=False):
        from scipy.spatial import cKDTree
        self.tree, self.n, self.soft, self.thick, self.turns = places if normals is None else cKDTree(places), normals, soft, thick, turns

    def __call__(self, c, bound=.25):
        far, k = self.tree.query(c, distance_upper_bound=bound)
        ok = np.isfinite(far)
        n = np.zeros((len(far), 3))
        way = c[ok] - self.tree.data[k[ok]]
        out = way / np.maximum(far[ok], 1e-6)[:, None] if self.n is None else self.n[k[ok]]  # places alone have no inside
        side = np.where(((way * out).sum(1) < -.7 * far[ok]) & (far[ok] < self.thick), -1.0, 1.0)
        near = far[ok] < .004  # on the surface itself: straight out
        n[ok] = np.where(near[:, None], out, way * side[:, None] / np.maximum(far[ok], 1e-6)[:, None])
        d = np.full(len(far), bound)
        d[ok] = far[ok] * side
        return d + self.soft, n


def about(axis, angle):
    """Turns by angles (radians) about unit axes."""
    x, y, z = np.moveaxis(axis, -1, 0)
    c, s = np.cos(angle), np.sin(angle)
    k = 1 - c
    return np.stack([np.stack([c + x * x * k, x * y * k - z * s, x * z * k + y * s], -1), np.stack([y * x * k + z * s, c + y * y * k, y * z * k - x * s], -1), np.stack([z * x * k - y * s, z * y * k + x * s, c + z * z * k], -1)], -2)


def vector_turn(v):
    a = np.linalg.norm(v, axis=-1)
    return about(np.where(a[:, None] > 1e-9, v / np.maximum(a, 1e-9)[:, None], np.array([0, 1.0, 0])), a)


def heading(deg):
    return about(np.tile([0, 1.0, 0], (len(deg), 1)), np.radians(deg))


def between(a, b):
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), np.maximum((a * b).sum(-1), -.9995)
    k = np.zeros((len(a), 3, 3))
    k[:, 0, 1], k[:, 0, 2], k[:, 1, 0], k[:, 1, 2], k[:, 2, 0], k[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]
    return np.eye(3) + k + mul(k, k) / (1 + c)[:, None, None]


def limb(R, P, a, b, c, target, pole):
    A, B, C = P[:, a], P[:, b], P[:, c]
    u, l = np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1)
    d = target - A
    far = np.linalg.norm(d, axis=1)
    reach = np.clip(far, np.abs(u - l) + .01, (u + l) * .9985)
    way = d / np.maximum(far, 1e-9)[:, None]
    side = unit(pole - (pole * way).sum(1, keepdims=True) * way)
    x = (u * u - l * l + reach * reach) / (2 * reach)
    h = np.sqrt(np.maximum(u * u - x * x, 0))
    elbow = A + way * x[:, None] + side * h[:, None]
    end = A + way * reach[:, None]
    r1 = between(B - A, elbow - A)
    c1 = elbow + act(r1, C - B)
    r2 = between(c1 - elbow, end - elbow)
    return mul(r1, R[:, a]), mul(r2, mul(r1, R[:, b])), way * np.maximum(0, far - reach)[:, None], elbow


class Motion:
    """The poses of a plan at all times at once. Does what boarding.Plan.pose does for one, and adds the shifts."""

    def __init__(self, pl, k, times):
        self.pl, self.r, self.i, self.times, self.n = pl, pl.b.r, pl.b.i, times, len(times)
        self.K = {name: np.array([np.atleast_1d(track(t)) for t in times], float) for name, track in k.items() if callable(track)}
        for name, v in self.K.items():
            if v.shape[1] == 1:
                self.K[name] = v[:, 0]
        r = self.r
        self.kids = {j: [] for j in range(53)}
        for j in r.order:
            a = r.parent[j]
            while a >= 0:
                self.kids[a].append(j)
                a = r.parent[a]
        self.kids = {j: [j] + v for j, v in self.kids.items()}

    def pose(self, X=None, curl=False):
        """X: shifts, shape (sets, pictures, dims) or None. Returns local turns, hips, turns, places and what the limbs lack, sets x pictures in one row."""
        pl, r, i, s = self.pl, self.r, self.i, self.pl.s
        sets = 1 if X is None else len(X)
        N = sets * self.n
        get = lambda name: np.tile(self.K[name], (sets,) + (1,) * (self.K[name].ndim - 1))
        X = np.zeros((N, len(SIZE))) if X is None else X.reshape(N, -1)
        shift = lambda name: X[:, AT[name]:AT[name] + WIDE[name]]
        w = np.clip(get("seated"), 0, 1)
        rot = slerp(np.broadcast_to(pl.rot0, (N, 53, 4)), np.broadcast_to(pl.rot1, (N, 53, 4)), w[:, None, None])
        L = quat_mat(rot)
        pel = i["pelvis"]
        hips, yaw = get("hips") + shift("hips"), get("yaw") + np.degrees(shift("yaw")[:, 0])
        turn = heading(yaw)
        lean0, lean1 = mat_quat(spin("y", -pl.face) @ pl.R0[pel]), mat_quat(pl.R1[pel])
        L[:, pel] = mul(turn, quat_mat(slerp(np.broadcast_to(lean0, (N, 4)), np.broadcast_to(lean1, (N, 4)), smooth(get("tilt"))[:, None])))
        off = np.asarray(pl.off0, float)
        R, P = np.empty((N, 53, 3, 3)), np.empty((N, 53, 3))
        def spread(joints):
            for j in joints:
                a = r.parent[j]
                if a < 0:
                    R[:, j], P[:, j] = L[:, j], off[j]
                elif j == pel:
                    R[:, j], P[:, j] = mul(R[:, a], L[:, j]), P[:, a] + act(R[:, a], hips)
                else:
                    R[:, j], P[:, j] = mul(R[:, a], L[:, j]), P[:, a] + R[:, a] @ off[j]
        def world_turn(j, q):
            L[:, j] = mul(flip(R[:, r.parent[j]]), mul(q, R[:, j]))
            spread(self.kids[j])
        spread(r.order)
        ahead, across = turn[:, :, 2], turn[:, :, 0]
        q = mul(about(across, np.radians(get("bow")) / 3), about(ahead, -np.radians(get("side")) / 3))
        sway = vector_turn(shift("sway") / 3)
        for name in ("spine_01", "spine_02", "spine_03"):
            world_turn(i[name], mul(sway, q))
        q = mul(vector_turn(shift("head") / 2), mul(about(across, np.radians(get("head_bow")) / 2), about(ahead, -np.radians(get("head_side")) / 2)))
        for name in ("neck", "head"):
            world_turn(i[name], q)
        lack = {}
        for x in "lr":
            a, c, f = i["thigh_" + x], i["calf_" + x], i["foot_" + x]
            base = P[:, c] - (P[:, a] + P[:, f]) / 2
            sign = s if x == pl.o else -s
            pole = unit(base) * .5 + ahead * .9 + np.stack([0 * w, .35 * w, 0 * w], 1) + across * (sign * get("knees"))[:, None]
            still = get("same")[:, None]
            pole = np.where(np.linalg.norm(base, axis=1, keepdims=True) > .01, base * still + pole * (1 - still), pole)
            pole = unit(pole) + shift("knee_" + x)
            ra, rc, lack["foot_" + x], _ = limb(R, P, a, c, f, get("foot_" + x) + shift("foot_" + x), pole)
            L[:, a], L[:, c] = mul(flip(R[:, pel]), ra), mul(flip(ra), rc)
            wf, fy = np.clip(get("turn_" + x), 0, 1), get("foot_yaw_" + x)
            hy = heading(fy)
            flat = mat_quat(mul(heading(fy - pl.face), np.broadcast_to(pl.R0[f], (N, 3, 3))))
            rf = quat_mat(slerp(flat, np.broadcast_to(mat_quat(pl.R1[f]), (N, 4)), smooth(wf)[:, None]))
            L[:, f] = mul(flip(rc), mul(about(hy[:, :, 0], np.radians(get("heel_" + x))), rf))
            spread(self.kids[a])
        for x in "lr":
            a, c, h = i["upperarm_" + x], i["forearm_" + x], i["hand_" + x]
            up = r.parent[a]
            wt = np.clip(get("reach_" + x), 0, 1)
            grip = get("hand_" + x) + shift("hand_" + x)
            out = across * (1 if x == "l" else -1)
            pole = np.array([0, -1.0, 0]) + out * .55 - ahead * .25 + shift("elbow_" + x)
            palm = .075 * pl.size ** .5
            wrist = grip - unit(grip - P[:, a]) * palm
            for _ in range(2):
                ra, rc, miss, elbow = limb(R, P, a, c, h, wrist, pole)
                wrist = grip - unit(unit(grip - elbow) * .8 + unit(grip - P[:, a]) * .2) * palm
            lack["hand_" + x] = miss * smooth((wt - .6) / .35)[:, None]
            on = wt[:, None] > 1e-3
            la, lc = slerp(mat_quat(L[:, a]), mat_quat(mul(flip(R[:, up]), ra)), wt[:, None]), slerp(mat_quat(L[:, c]), mat_quat(mul(flip(ra), rc)), wt[:, None])
            L[:, a], L[:, c] = np.where(on[..., None], quat_mat(la), L[:, a]), np.where(on[..., None], quat_mat(lc), L[:, c])
            spread(self.kids[a])
            # an arm that holds nothing can be moved too
            free = 1 - wt
            give = shift("hand_" + x) * free[:, None]
            bend = shift("elbow_" + x) * free[:, None]
            mid = P[:, c] - (P[:, a] + P[:, h]) / 2
            ra, rc, _, _ = limb(R, P, a, c, h, P[:, h] + give, unit(mid) + bend)
            use = (np.abs(give).sum(1) + np.abs(bend).sum(1) > 1e-9)[:, None, None]
            hand = R[:, h].copy()
            L[:, a] = np.where(use, mul(flip(R[:, up]), ra), L[:, a])
            L[:, c] = np.where(use, mul(flip(ra), rc), L[:, c])
            L[:, h] = np.where(use, mul(flip(rc), hand), L[:, h])
            if curl:
                g = np.clip(get("curl_" + x), 0, 1) * wt
                for name in FINGERS:
                    for j, deg in (("_01_", 38), ("_02_", 48), ("_03_", 30)):
                        f = i[name + j + x]
                        ax = pl.finger_axis(f, x)
                        L[:, f] = mul(L[:, f], about(np.tile(ax, (N, 1)), np.radians(deg * g)))
            spread(self.kids[a])
        return L, hips, R, P, lack


def balls(r, size):
    """The body as balls: (bone, place in the bone's own frame, radius). Fitted to the skin of the person standing."""
    off, rot = r.sample("idle", 0)
    R, P = r.world(off, rot)
    out, i = [], r.index
    skin = [(v, q["j"][np.arange(len(q["j"])), q["w"].argmax(1)]) for (name, v, _, _), q in zip(r.skin(R, P), r.mesh) if name not in ("hair", "eye", "eyes")]
    rng = np.random.default_rng(5)
    dense = []
    for (v, b), q in zip(skin, [q for q in r.mesh if q["name"] not in ("hair", "eye", "eyes")]):
        t = q["t"]
        area = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1)
        f = rng.choice(len(t), 9000, p=area / area.sum())
        w = rng.dirichlet((1, 1, 1), len(f))
        dense.append((np.einsum("ij,ijk->ik", w, v[t[f]]), b[t[f, w.argmax(1)]]))
    V, B = np.concatenate([a for a, _ in dense]), np.concatenate([b for _, b in dense])
    side = unit(P[i["upperarm_l"]] - P[i["upperarm_r"]])
    front = unit(np.cross(side, [0, 1.0, 0]))
    def slab(centre, along, bones, thick=.018):
        v = V[np.isin(B, [i[b] for b in bones])]
        return v[np.abs((v - centre) @ along) < thick * size]
    def add(owner, centre, radius):
        out.append((i[owner], R[i[owner]].T @ (centre - P[i[owner]]), float(radius)))
    # the trunk is wider than deep: three balls side by side at every height
    trunk = ("pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "thigh_l", "thigh_r")
    low, high = P[i["pelvis"]] - [0, .06 * size, 0], P[i["neck"]] - [0, .05 * size, 0]
    owners = ("pelvis", "pelvis", "spine_01", "spine_02", "spine_02", "spine_03", "spine_03")
    for n, owner in enumerate(owners):
        c = low + (high - low) * n / (len(owners) - 1)
        v = slab(c, np.array([0, 1.0, 0]), trunk)
        x, z = (v - c) @ side, (v - c) @ front
        x0, x1, z0, z1 = *np.percentile(x, (1, 99)), *np.percentile(z, (2, 98))
        wide, deep, mid = (x1 - x0) / 2, (z1 - z0) / 2, c + side * (x0 + x1) / 2 + front * (z0 + z1) / 2
        for k in (-1, 0, 1):
            add(owner, mid + side * k * max(0, wide - deep * .92), deep * .97)
    head = V[B == i["head"]]
    h0, h1 = head.min(0), head.max(0)
    mid, half = (h0 + h1) / 2, (h1 - h0) / 2
    for dy, dz in ((.35, 0), (-.25, .18), (-.1, -.2)):
        add("head", mid + half * [0, dy, dz], half[0] * 1.03)
    add("neck", (P[i["neck"]] + P[i["head"]]) / 2, .062 * size)
    for x in "lr":
        for a, b, at, bones in (("upperarm", "forearm", (.08, .4, .75), ("upperarm",)), ("forearm", "hand", (.05, .35, .65, .9), ("forearm", "upperarm")), ("thigh", "calf", (.2, .42, .62, .82), ("thigh",)), ("calf", "foot", (0, .2, .4, .6, .8), ("calf", "thigh"))):
            j, e = i[a + "_" + x], i[b + "_" + x]
            along = unit(P[e] - P[j])
            for t in at:
                c = P[j] + (P[e] - P[j]) * t
                v = slab(c, along, [q + "_" + x for q in bones])
                if len(v) < 12:
                    continue
                q = v - np.outer((v - c) @ along, along)
                m = (q.min(0) + q.max(0)) / 2
                add(a + "_" + x, m, np.percentile(np.linalg.norm(q - m, axis=1), 70))
        foot = V[np.isin(B, [i["foot_" + x], i["toe_" + x]])]
        toe = unit((P[i["toe_" + x]] - P[i["foot_" + x]]) * [1, 0, 1])
        z = (foot - P[i["foot_" + x]]) @ toe
        for t, owner in ((.14, "foot_"), (.45, "foot_"), (.76, "toe_"), (.95, "toe_")):
            v = foot[np.abs(z - (z.min() + (z.max() - z.min()) * t)) < .02 * size]
            m = (v.min(0) + v.max(0)) / 2
            add(owner + x, m, min((v.max(0) - v.min(0))[1] / 2, .05 * size))
    # the hands: a palm of three balls, the fingers of one ball a joint
    for x in "lr":
        palm = [P[i[a + "_01_" + x]] for a in FINGERS]
        for q in (.25, .85):
            for a in (palm[0], palm[-1]):
                add("hand_" + x, P[i["hand_" + x]] + (a - P[i["hand_" + x]]) * q, .015 * size)
        for a in FINGERS + ("thumb",):
            j = [P[i[f"{a}_0{n}_{x}"]] for n in (1, 2, 3)]
            add(f"{a}_02_{x}", j[1], .009 * size)
            add(f"{a}_03_{x}", j[2] + (j[2] - j[1]) * .7, .008 * size)
    return out


class Opening:
    """What a doorway forbids that a thin sheet of metal cannot tell: nobody passes through the roof's edge, nor through the leaf while it swings.
    Every rule gives how deep a ball is in the forbidden space and the shortest way out."""

    def __init__(self, pl, corners, share, way, metal=None):
        """corners: every corner of the shut door with its glass; share: how far the door is open at each picture; way: 'enter' or 'exit'."""
        self.s, self.h, self.share = pl.s, np.asarray(pl.hinge, float), share
        x, y, z = np.abs(corners[:, 0]), corners[:, 1], corners[:, 2]
        self.z = np.linspace(z.min() + .02, z.max() - .02, 24)
        near = [np.abs(z - q) < .05 for q in self.z]
        self.top = np.array([y[n].max() for n in near])
        self.edge = np.array([x[n][y[n] > y[n].max() - .05].max() for n in near])
        self.reach = np.hypot(x - abs(self.h[0]), z - self.h[2]).max()
        self.low, self.high = y.min(), y.max()
        self.back, self.tall = z.min(), np.linspace(y.min() + .03, y.max() - .03, 24)
        last = z < z.min() + .35
        self.side = np.array([x[last & (np.abs(y - q) < .06)].max() for q in self.tall])
        self.fall = np.gradient(self.top, self.z)
        self.sill = None
        if metal is not None:  # the sill under the door: feet go over it, not through
            m = np.abs(metal) * [1, 0, 0] + metal * [0, 1, 1]
            mid = self.z[5:-5]
            k = (m[:, 0] > self.edge.min() - .16) & (m[:, 1] < self.low + .22) & (m[:, 1] > self.low - .2) & (m[:, 2] > mid[0]) & (m[:, 2] < mid[-1])
            if k.sum() > 40:
                self.sill = float(np.percentile(m[k, 1], 97)), float(np.percentile(m[k, 0], 3)), float(np.percentile(m[k, 0], 97))
        turning = np.gradient(share)
        opens, shuts = turning > 1e-4, turning < -1e-4
        # outside while it opens before getting in and shuts after getting out; inside the other two times
        opens, shuts = opens & (share < .92), shuts & (share < .97)
        self.outside, self.inside = (opens, shuts) if way == "enter" else (shuts, opens)

    def __call__(self, c, rad):
        n, b, _ = c.shape
        out = []
        # the roof: above the opening's upper edge nothing may be nearer than the edge
        x, y, z = np.abs(c[..., 0]), c[..., 1], c[..., 2]
        side = np.sign(c[..., 0]) * 1.0
        edge = np.interp(z, self.z, self.edge)
        top = np.interp(z, self.z, self.top) - .012 + np.maximum(0, edge - x) * .22
        up, inn = y + rad - top, edge + rad - x
        deep = np.where((up > 0) & (inn > 0), np.minimum(up, inn), 0)
        # straight out of the slanting edge: down, and backwards where it falls to the windscreen
        fall = np.clip(np.interp(z, self.z, self.fall), -1.2, .3)
        down = np.stack([0 * x, -np.ones_like(x), fall], -1) / np.sqrt(1 + fall * fall)[..., None]
        way = np.where((up < inn)[..., None], down, np.stack([side, 0 * x, 0 * x], -1))
        out.append((deep, way))
        # the side of the car behind the opening: an arm goes round it, not through it
        behind, inn = self.back + rad - z, np.interp(y, self.tall, self.side) + rad - x
        deep = np.where((behind > 0) & (behind < .6) & (inn > 0) & (inn < .32) & (y > self.low) & (y < self.high + .1), np.minimum(behind, inn), 0)
        out.append((deep, np.where((behind < inn)[..., None], np.array([0, 0, 1.0]), np.stack([side, 0 * x, 0 * x], -1))))
        # the leaf: angle and distance about the hinge, 0 where it is shut
        dx, dz = c[..., 0] * self.s - self.h[0] * self.s, c[..., 2] - self.h[2]
        far, angle = np.hypot(dx, dz), np.arctan2(dx, -dz)
        now = np.radians(66) * self.share[:, None]
        tall = (y + rad > self.low) & (y - rad < self.high)
        radial = np.stack([dx * self.s, 0 * dx, dz], -1) / np.maximum(far, 1e-6)[..., None]
        around_ = np.stack([-dz * self.s, 0 * dx, dx], -1) / np.maximum(far, 1e-6)[..., None]  # towards a wider opening
        a, o = (now - angle) * far + rad, self.reach + rad - far
        deep = np.where(tall & self.outside[:, None] & (a > 0) & (a < 2 * rad + .22) & (o > 0) & (angle > -.35), np.minimum(a, o), 0)  # once it has swept past, behind it is free
        out.append((deep, np.where((a < o)[..., None], around_, radial)))
        a = (angle - now) * far + rad
        deep = np.where(tall & self.inside[:, None] & (a > 0) & (a < 2 * rad + .22) & (far < self.reach + rad) & (dx > -.12), a, 0)
        out.append((deep, -around_))
        if self.sill:
            top, x0, x1 = self.sill
            up, half = top + rad - y, (x1 - x0) / 2
            across = x - (x0 + x1) / 2
            away = half + rad - np.abs(across)
            deep = np.where((up > 0) & (away > 0) & (y + rad > self.low - .25), np.minimum(up, away), 0)
            out.append((deep, np.where((up < away + .05)[..., None], np.array([0, 1.0, 0]), np.stack([side * np.sign(across), 0 * x, 0 * x], -1))))
        return out


def springs(count, end):
    """Spline weights: pictures x knots."""
    m = max(6, int(round(end / KNOT)) + 1)
    t = np.linspace(0, m - 1, count)[:, None] - np.arange(-1, m + 1)[None]
    a = np.abs(t)
    b = np.where(a < 1, 2 / 3 - a * a + a ** 3 / 2, np.where(a < 2, (2 - a) ** 3 / 6, 0))
    return b


def settle(pl, plan, solid, rounds=26, told=False, still=(), rules=None, vary=None):
    """solid: {"body": tree, "door": tree}. still: balls' bones that may touch. Returns times, turns, hips, info and (hand short, leg short, touch)."""
    k, end, o0, c0, door = plan
    solid = {w: q if isinstance(q, Solid) else Solid(q, None, thick=0, turns=w == "door") for w, q in solid.items()}
    fps = 20
    count = int(round(end * fps)) + 1
    times = np.linspace(0, end, count)
    M = k if hasattr(k, "pose") else Motion(pl, k, times)
    if vary:  # another idea of the same movement: shares of the bow and the lean, and how much lower and further back the hips pass the doorway
        bow, lean, down, back = vary
        out = np.abs(M.K["hips"][:, 0])
        way = np.clip((out - out.min()) / max(out.max() - out.min(), 1e-6), 0, 1)
        through = np.sin(np.pi * smooth(way)) ** 2
        for name, share in (("bow", bow), ("side", lean)):
            M.K[name] = M.K[name] * (1 + (share - 1) * through)
        M.K["hips"] = M.K["hips"] + through[:, None] * np.array([0, -down * pl.size, -back])
    D, B = len(SIZE), springs(count, end)
    fade = smooth(np.minimum(times, end - times) / .40)
    B = B * fade[:, None]
    m = B.shape[1]
    ball = balls(pl.b.r, pl.size)
    ball = [q for q in ball if pl.b.r.names[q[0]].split("_")[0] not in still]
    bone, place, rad = np.array([q[0] for q in ball]), np.array([q[1] for q in ball]), np.array([q[2] for q in ball])
    turned = np.array([spin("y", -66 * pl.s * door(t)) for t in times])
    centres = lambda R, P: P[:, bone] + np.einsum("nbij,bj->nbi", R[:, bone], place)
    # what touches in the seated pose of the kit, or standing at its place, is not our business
    def gaps(c):
        d = {}
        for what, tree in solid.items():
            q = c if not tree.turns else np.einsum("nji,nbj->nbi", turned, c - pl.hinge) + pl.hinge
            far, n = tree(q.reshape(-1, 3))
            n = n.reshape(c.shape)
            if tree.turns:
                n = np.einsum("nij,nbj->nbi", turned, n)
            d[what] = far.reshape(c.shape[:2]), n
        for e, (deep, n) in enumerate(rules(c, rad + MARGIN * .5) if rules else ()):
            d["rule" + str(e)] = -deep, n
        return d
    L, hips, R, P, lack = M.pose()
    first = gaps(centres(R, P))
    for w in [w for w in first if w.startswith("rule")]:
        first[w] = first[w][0] + 0, first[w][1]
    most = {w: (0 * rad if w.startswith("rule") else rad + MARGIN) for w in first}
    allow = {w: np.tile(most[w], (count, 1)) for w in first}
    seat = count - 1 if hips[-1][1] < hips[0][1] + .3 and np.abs(hips[-1] - pl.hip).sum() < 1e-6 else 0
    for w, (g, _) in first.items():
        for j in (0, count - 1):  # near either end the first pose sets the measure
            near = smooth(1 - np.abs(times - times[j]) / (1.1 if j == seat else .5))[:, None]
            allow[w] = np.minimum(allow[w], most[w] * (1 - near) + np.minimum(most[w], g[j]) * near)
        if w == "seat":  # who sits presses the cushion as deep as in the kit's own seated pose, all the time
            sits = np.isin(bone, [pl.b.i[q] for q in ("pelvis", "thigh_l", "thigh_r", "spine_01", "spine_02", "spine_03")])
            allow[w][:, sits] = np.minimum(allow[w], np.minimum(most[w], g[seat]))[:, sits]
    rest = {}
    for x in "lr":
        f = M.K["foot_" + x]
        v = np.linalg.norm(np.diff(f, axis=0), axis=1) * fps
        rest[x] = v < .02
    hold = {x: np.clip(M.K["reach_" + x], 0, 1) * np.clip(M.K["curl_" + x], 0, 1) for x in "lr"}
    eye = np.arange(m * D).reshape(m, D)
    # neighbours in time do not share a colour
    colours = [(d, q) for d in range(D) for q in range(4)]
    eps = SIZE * 1e-3
    wide = lambda X: B @ X
    def residuals(X, R, P, lack, near=None):
        """Rows of (value, per-picture gradients) in one unit: 1 is a centimetre of touch."""
        c = centres(R, P)
        g = gaps(c) if near is None else near
        return c, g
    def total(X):
        L, hips, R, P, lack = M.pose(wide(X)[None])
        c = centres(R, P)
        g = gaps(c)
        rows = []
        for w, (d, n) in g.items():
            rows.append((np.maximum(0, allow[w] + air - d) * 100).ravel())
        for x in "lr":
            rows += [(lack["hand_" + x] * 60).ravel(), (lack["foot_" + x] * 90).ravel()]
        S = wide(X)
        for x in "lr":
            a = AT["foot_" + x]
            rows += [((S[1:, a:a + 3] - S[:-1, a:a + 3]) * rest[x][:, None] * 220).ravel(), S[:, a + 1] * np.append(rest[x], rest[x][-1]) * 80]
            h = AT["hand_" + x]
            rows.append((S[:, h:h + 3] * hold[x][:, None] * 90).ravel())
        rows += [(np.diff(X, 2, axis=0) / SIZE * .9).ravel(), (X / SIZE * .22).ravel()]
        return np.concatenate(rows), (R, P, lack, c, g, hips, L)
    X = np.zeros((m, D))
    for air in (.012, 0.0):
        damp = 1e-2
        val, state = total(X)
        cost = val @ val
        for turn in range(rounds):
            R, P, lack, c, g, _, _ = state
            base = wide(X)
            # each dim moved by itself: every picture tells its own row
            sets = np.repeat(base[None], D, 0)
            sets[np.arange(D), :, np.arange(D)] += eps[:, None]
            _, _, R2, P2, lack2 = M.pose(sets)
            c2 = centres(R2, P2).reshape(D, count, len(ball), 3)
            dc = (c2 - c[None]) / eps[:, None, None, None]
            H, b = np.zeros((count, D, D)), np.zeros((count, D))
            for w, (d, n) in g.items():
                v = np.maximum(0, allow[w] + air - d) * 100
                dv = -np.einsum("dnbi,nbi->ndb", dc, n) * 100 * (v > 0)[:, None]
                H += np.einsum("nab,ncb->nac", dv, dv)
                b += np.einsum("nab,nb->na", dv, v)
            for name, wgt in (("hand_l", 60), ("hand_r", 60), ("foot_l", 90), ("foot_r", 90)):
                v = lack[name] * wgt
                dv = (lack2[name].reshape(D, count, 3) - lack[name][None]) / eps[:, None, None] * wgt
                H += np.einsum("ani,cni->nac", dv, dv)
                b += np.einsum("ani,ni->na", dv, v)
            for x in "lr":
                a, h = AT["foot_" + x], AT["hand_" + x]
                q = (np.append(rest[x], rest[x][-1]) * 80.0) ** 2
                H[:, a + 1, a + 1] += q
                b[:, a + 1] += q * base[:, a + 1]
                q = (hold[x] * 90) ** 2
                for e in range(3):
                    H[:, h + e, h + e] += q
                    b[:, h + e] += q * base[:, h + e]
            # from pictures to knots
            A = np.zeros((m, D, m, D))
            for p in range(m):
                for q in range(max(0, p - 3), min(m, p + 4)):
                    ww = B[:, p] * B[:, q]
                    if ww.any():
                        A[p, :, q, :] = np.tensordot(ww, H, 1)
            G = B.T @ b
            A = A.reshape(m * D, m * D)
            for x in "lr":
                a = AT["foot_" + x]
                E = (B[1:] - B[:-1]) * rest[x][:, None] * 220
                EE, Eb = E.T @ E, E.T @ (E @ X[:, a:a + 3])
                for e in range(3):
                    k_ = eye[:, a + e]
                    A[np.ix_(k_, k_)] += EE
                    G[:, a + e] += Eb[:, e]
            D2 = np.diff(np.eye(m), 2, axis=0) * .9
            DD = D2.T @ D2 + np.eye(m) * .22 ** 2
            for e in range(D):
                k_ = eye[:, e]
                A[np.ix_(k_, k_)] += DD / SIZE[e] ** 2
                G[:, e] += DD @ X[:, e] / SIZE[e] ** 2
            done = False
            for _ in range(9):
                step = np.linalg.solve(A + np.diag((damp / np.tile(SIZE, m) ** 2)), -G.ravel()).reshape(m, D)
                step *= min(1, .9 / max(np.abs(step / SIZE).max(), 1e-9))
                new, fresh = total(X + step)
                if new @ new < cost:
                    gain, cost, X, state = cost - new @ new, new @ new, X + step, fresh
                    damp, done = max(damp * .4, 1e-4), True
                    break
                damp *= 6
            if told:
                print(turn, round(float(cost), 2), "touch", round(max(float(np.maximum(0, allow[w] - (0 if w.startswith('rule') else MARGIN) - d).max()) for w, (d, _) in state[4].items()) * 100, 1), "cm")
            if not done or gain < cost * 3e-3 + .03:
                break

    L, hips, R, P, lack = M.pose(wide(X)[None], curl=True)
    g = gaps(centres(R, P))
    touch = max(float(np.maximum(0, allow[w] - (0 if w.startswith('rule') else MARGIN) - d).max()) for w, (d, _) in g.items())
    if told:  # where it still touches
        for w, (d, _) in g.items():
            deep = np.maximum(0, allow[w] - (0 if w.startswith('rule') else MARGIN) - d)
            for q in np.argsort(-deep.max(0))[:7]:
                if deep[:, q].max() > .008:
                    j = deep[:, q].argmax()
                    print("  ", w, pl.b.r.names[bone[q]], f"{deep[j, q] * 100:.1f} cm at {times[j]:.2f} s ({(deep[:, q] > .008).sum() / fps:.2f} s long) at", np.round(centres(R, P)[j, q], 2))
    hand = max(float(np.linalg.norm(lack["hand_" + x], axis=1).max()) for x in "lr")
    leg = max(float(np.linalg.norm(lack["foot_" + x], axis=1).max()) for x in "lr")
    rots = mat_quat(L)
    for j in range(1, count):
        turn_ = (rots[j] * rots[j - 1]).sum(1) < 0
        rots[j][turn_] *= -1
    return times, rots, hips, dict(open=o0, close=c0, length=end, strain=float(np.sqrt(np.mean((wide(X) / SIZE)[:, :10] ** 2)))), (hand, leg, touch)
