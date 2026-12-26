"""People getting in and out: boarding.glb. Poses are planned by hand (where hips, feet and hands are, and when) and solved with two-bone limbs.
python boarding.py [body]"""
import paths
import importlib, json, os, pickle, sys, time
import boarding_check
import captured
import surroundings
import numpy as np
from scipy.interpolate import PchipInterpolator
from forms import spin
from glb import Glb
from riders import Rider, mat_quat, quat_mat, slerp
from settle import Opening, Solid, settle
from skin import unit

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
OUT, WORK = paths.VEHICLES, paths.WORK
CLIP = dict(driver="carDrive", front="carRide", rear_l="carRearRide", rear_r="carRearRide")
FPS, DOOR = 20, .9
FINGERS = ("index", "middle", "ring", "pinky")


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Track:
    """A value that passes smoothly through its keys."""

    def __init__(self, *keys):
        k = sorted(keys, key=lambda q: q[0])
        self.t = np.array([q[0] for q in k], float)
        self.v = np.array([np.atleast_1d(np.asarray(q[1], float)) for q in k])
        self.f = PchipInterpolator(self.t, self.v, axis=0) if len(k) > 1 else None

    def __call__(self, t):
        t = float(np.clip(t, self.t[0], self.t[-1]))
        out = self.f(t) if self.f else self.v[0]
        return out if out.size > 1 else float(out[0])


def between(a, b):
    """The smallest turn that takes direction a to b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.9999:
        v = unit(np.cross(a, [1.0, 0.1, 0]))
        return 2 * np.outer(v, v) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def turn_y(deg):
    return spin("y", deg)


class Body:
    def __init__(self, who):
        self.who, self.r = who, Rider(who)
        self.i = self.r.index
        self.kids = {k: [c for c, p in enumerate(self.r.parent) if p == k] for k in range(53)}

    def local(self, clip):
        off, rot = self.r.sample(clip, 0.0)
        return off, rot

    def solve(self, off, rot, extra=None):
        return self.r.world(off, rot)


def limb(R, P, a, b, c, target, pole=None):
    """Bends joints a-b-c (world turns R, places P) so that c lands on the target. Returns the new world turns of a and b and what is missing."""
    A, B, C = P[a], P[b], P[c]
    u, l = np.linalg.norm(B - A), np.linalg.norm(C - B)
    d = target - A
    far = np.linalg.norm(d)
    reach = np.clip(far, abs(u - l) + .01, (u + l) * .9985)
    way = d / max(far, 1e-9)
    side = (B - A) - ((B - A) @ way) * way if pole is None else pole - (pole @ way) * way
    side = unit(side) if np.linalg.norm(side) > 1e-6 else unit(np.cross(way, [0, 0, 1.0]))
    x = (u * u - l * l + reach * reach) / (2 * reach)
    h = np.sqrt(max(u * u - x * x, 0))
    elbow = A + way * x + side * h
    end = A + way * reach
    r1 = between(B - A, elbow - A)
    ra = r1 @ R[a]
    c1 = elbow + r1 @ (C - B)
    r2 = between(c1 - elbow, end - elbow)
    return ra, r2 @ r1 @ R[b], max(0.0, far - reach)


class Plan:
    """Everything that is keyed for one movement. s: +1 left side, -1 right side. 'o' limbs are on the door's side, 'i' on the car's side."""

    def __init__(self, body, design, seat, nodes, places):
        self.b, self.d, self.seat = body, design, seat
        self.s = s = 1 if nodes["seat_" + seat][0][0] > 0 else -1
        self.o, self.n = ("l", "r") if s > 0 else ("r", "l")
        self.hip = nodes["seat_" + seat][0].copy()
        self.stand = nodes["enter_" + seat][0].copy()
        name = {"driver": "door_fl", "front": "door_fr", "rear_l": "door_rl", "rear_r": "door_rr"}[seat]
        self.hinge = nodes[name][0]
        self.handle, self.pull, self.release = (places[name][k] for k in ("handle", "pull", "release"))
        self.edge = places[name]["edge"]
        r = body.r
        self.off0, self.rot0 = r.sample("idle", 0.0)
        self.off1, self.rot1 = r.sample(getattr(design, "CLIPS", CLIP)[seat], 0.0)
        p = body.i["pelvis"]
        self.face = -90 * s  # looking at the car
        rot0 = self.rot0.copy()
        rot0[p] = mat_quat(turn_y(self.face) @ quat_mat(self.rot0[p]))
        self.rot0 = rot0
        pel0 = turn_y(self.face) @ self.off0[p]
        self.start = np.array([self.stand[0] + pel0[0], self.off0[p][1], self.stand[2] + pel0[2]])
        self.off0, self.off1 = self.off0.copy(), self.off1.copy()
        self.off0[p], self.off1[p] = self.start, self.hip
        self.R0, self.P0 = r.world(self.off0, self.rot0)
        self.R1, self.P1 = r.world(self.off1, self.rot1)
        i = body.i
        self.arm = np.linalg.norm(self.P0[i["forearm_l"]] - self.P0[i["upperarm_l"]]) + np.linalg.norm(self.P0[i["hand_l"]] - self.P0[i["forearm_l"]])
        self.size = self.start[1] / .95  # against the man's hip height
        self.ankle = self.P0[i["foot_l"]][1]

    def door_point(self, p, share):
        """A place on the closed door, where it is with the door open by share."""
        return spin("y", -66 * self.s * share) @ (p - self.hinge) + self.hinge

    def pose(self, t, k):
        """k: tracks. Returns local turns, pelvis place and the reach that was missing."""
        b, i, s = self.b, self.b.i, self.s
        w = np.clip(k["seated"](t), 0, 1)
        rot = slerp(self.rot0, self.rot1, np.full((53, 1), w))
        pel = i["pelvis"]
        hips = k["hips"](t)
        # the pelvis keeps the tilt of the blend and the heading of its own track
        yaw = k["yaw"](t)
        lean0, lean1 = turn_y(-self.face) @ self.R0[pel], self.R1[pel]
        tilt = quat_mat(slerp(mat_quat(lean0), mat_quat(lean1), np.array([smooth(k["tilt"](t))])))
        Rp = turn_y(yaw) @ tilt
        rot[pel] = mat_quat(Rp)
        off = self.off0.copy()
        off[pel] = hips
        # spine: bow ahead and lean to the side, shared by three joints
        bow, side = k["bow"](t), k["side"](t)
        ahead, across = turn_y(yaw) @ np.array([0, 0, 1.0]), turn_y(yaw) @ np.array([1.0, 0, 0])
        R, P = b.solve(off, rot)
        q = spin(across, bow / 3) @ spin(ahead, -side / 3)
        for name in ("spine_01", "spine_02", "spine_03"):
            self.world_turn(R, rot, i[name], q)
            R, P = b.solve(off, rot)
        if "sway" in k:
            v = k["sway"](t)
            a = np.linalg.norm(v)
            if a > 1e-5:
                for name in ("spine_01", "spine_02", "spine_03"):
                    self.world_turn(R, rot, i[name], spin(v / a, np.degrees(a) / 3))
                    R, P = b.solve(off, rot)
        hb, hs = k["head_bow"](t), k["head_side"](t)
        q = spin(across, hb / 2) @ spin(ahead, -hs / 2)
        for name in ("neck", "head"):
            self.world_turn(R, rot, i[name], q)
            R, P = b.solve(off, rot)
        missing, self.lack, self.leg = 0.0, np.zeros(3), 0.0
        # legs
        for x in "lr":
            a, c, f = i["thigh_" + x], i["calf_" + x], i["foot_" + x]
            foot = k["foot_" + x](t) + (k["foot_push_" + x](t) if "sway" in k else 0)
            base_knee = P[c] - (P[a] + P[f]) / 2
            pole = unit(base_knee) * .5 + ahead * .9 + np.array([0, .35 * w, 0]) + across * (s if x == self.o else -s) * k["knees"](t)
            still = k["same"](t)
            pole = base_knee * still + pole * (1 - still) if np.linalg.norm(base_knee) > .01 else pole
            if "sway" in k:
                pole = unit(pole) + k["knee_push_" + x](t) * 5
            ra, rc, lack = limb(R, P, a, c, f, foot, pole)
            self.leg = max(self.leg, lack)
            rot[a] = mat_quat(R[pel].T @ ra)
            rot[c] = mat_quat(ra.T @ rc)
            wf = np.clip(k["turn_" + x](t), 0, 1)
            fy = k["foot_yaw_" + x](t)
            flat0 = turn_y(fy - self.face) @ self.R0[f]
            rf = quat_mat(slerp(mat_quat(flat0), mat_quat(self.R1[f]), np.array([smooth(wf)])))
            rf = spin(turn_y(fy) @ np.array([1.0, 0, 0]), k["heel_" + x](t)) @ rf
            rot[f] = mat_quat(rc.T @ rf)
            R, P = b.solve(off, rot)
        # arms
        for x in "lr":
            wt = np.clip(k["reach_" + x](t), 0, 1)
            if wt > 1e-3:
                a, c, h = i["upperarm_" + x], i["forearm_" + x], i["hand_" + x]
                grip = k["hand_" + x](t)
                out = across * (1 if x == "l" else -1)
                pole = np.array([0, -1.0, 0]) + out * .55 - ahead * .25
                palm = .075 * self.size ** .5
                wrist = grip - unit(grip - P[a]) * palm
                for _ in range(2):
                    ra, rc, lack = limb(R, P, a, c, h, wrist, pole)
                    elbow = P[a] + ra @ R[a].T @ (P[c] - P[a])
                    wrist = grip - unit(unit(grip - elbow) * .8 + unit(grip - P[a]) * .2) * palm
                if lack * (wt > .9) > missing:
                    missing, self.lack = lack, (wrist - (P[a] + unit(wrist - P[a]) * (np.linalg.norm(wrist - P[a]) - lack)))
                la, lc = mat_quat(R[b.r.parent[a]].T @ ra), mat_quat(ra.T @ rc)
                rot[a], rot[c] = slerp(rot[a], la, np.array([wt])), slerp(rot[c], lc, np.array([wt]))
                curl = np.clip(k["curl_" + x](t), 0, 1)
                for name in FINGERS:
                    for j, deg in (("_01_", 38), ("_02_", 48), ("_03_", 30)):
                        f = i[name + j + x]
                        ax = self.finger_axis(f, x)
                        rot[f] = mat_quat(quat_mat(rot[f]) @ spin(ax, deg * curl))
                R, P = b.solve(off, rot)
        return rot, hips, missing, R, P

    def world_turn(self, R, rot, j, q):
        up = R[self.b.r.parent[j]]
        rot[j] = mat_quat(up.T @ q @ R[j])

    def finger_axis(self, f, x):
        """Curls towards the palm: the axis across the fingers, in the bone's own frame."""
        i = self.b.i
        along = self.P0[i["middle_02_" + x]] - self.P0[i["middle_01_" + x]]
        across = self.P0[i["pinky_01_" + x]] - self.P0[i["index_01_" + x]]
        down = np.cross(along, across) * (1 if x == "l" else -1)
        ax = np.cross(unit(along), unit(down))
        return self.R0[f].T @ unit(ax)


def base_tracks(pl, end, enter):
    """Tracks that hold still at both ends."""
    k = {}
    for x in "lr":
        k["reach_" + x], k["curl_" + x], k["heel_" + x] = Track((0, 0)), Track((0, 0)), Track((0, 0))
        k["hand_" + x] = Track((0, pl.P0[pl.b.i["hand_" + x]]))
    k["knees"] = Track((0, .0))
    return k


def around(pl, a, b, g, share):
    """From outside the door to its inside, round its rear edge."""
    mid = pl.door_point(pl.edge + np.array([pl.s * .02, .0, -.10]), share)
    c = 2 * mid - (a + b) / 2
    return a * (1 - g) ** 2 + c * 2 * g * (1 - g) + b * g * g


def enter(pl):
    s, o, n, i, z, sc = pl.s, pl.o, pl.n, pl.b.i, pl.hip[2], pl.size
    P0, P1, H = pl.P0, pl.P1, pl.hip
    sx = lambda x, y, zz: np.array([s * x, y, zz])
    k = base_tracks(pl, 0, True)
    o0, c0 = .70, 3.12  # the door starts to open, and to close
    rear = pl.seat.startswith("rear")
    door = lambda t: smooth((t - o0) / DOOR) - smooth((t - c0) / DOOR)
    end = 4.85
    f = lambda x, P: P[i["foot_" + x]]
    floor_y = pl.d.FLOOR + pl.ankle
    y0 = pl.start[1]
    low = .52 + .0 * sc
    out_z, step_z = z + (.0 if not rear else -.10), z + (.13 if not rear else -.05)
    # hips: at the door's side, then in under the roof, down on the seat
    k["hips"] = Track((0, pl.start), (.55, pl.start + sx(.0, -.012, .015)), (1.05, pl.start + sx(.02, -.02, .04)), (1.80, sx(1.06, y0 * .965, out_z - .04)), (2.20, sx(.98, y0 * .83, out_z)), (2.58, sx(.78, max(y0 * .62, H[1] + .09), z - .04 + (.0 if not rear else -.09))), (2.90, sx(.54, H[1] + .040, z - .02 + (.0 if not rear else -.03))), (3.20, H + sx(.13, .012, .0)), (3.60, H + sx(.05, .004, .0)), (4.1, H + sx(.01, .0, 0)), (4.5, H), (end, H))
    k["yaw"] = Track((0, pl.face), (1.0, pl.face), (1.80, -46 * s), (2.30, -14 * s), (2.80, (8 if not rear else 0) * s), (3.30, (14 if not rear else 6) * s), (3.9, 6 * s), (4.5, 0), (end, 0))
    k["tilt"] = Track((0, 0), (2.05, 0), (3.15, .92), (3.75, 1), (end, 1))
    k["seated"] = Track((0, 0), (1.95, 0), (3.25, .72), (4.35, .9), (4.6, 1), (end, 1))
    k["same"] = Track((0, 1), (.9, 1), (1.3, 0), (4.0, 0), (4.6, 1), (end, 1))
    duck = 1.0 if sc > .8 else .45
    low_roof = getattr(pl.d, "LOW_ROOF", None) if sc > .97 else None  # tall people bow more, sooner and longer: (share of the bow, of its ends)
    duck, late = (duck * low_roof[0], low_roof[1]) if low_roof else (duck, 1.0)
    k["bow"] = Track((0, 0), (.5, 4), (1.75, 8 * late), (2.30, 22 * duck), (2.65, 26 * duck), (2.95, 20 * duck), (3.25, 10), (3.7, 6), (4.4, 0), (end, 0))
    # positive: towards the person's left
    k["side"] = Track((0, 0), (2.0, 0), (2.42, -20 * s), (2.72, -34 * s * duck), (2.98, -14 * s), (3.22, 7 * s), (3.55, 10 * s), (3.95, 5 * s), (4.4, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.45, 14), (1.2, 10), (2.35, 22 * duck), (2.75, 20 * duck), (3.25, 0), (3.65, 6), (4.65, 0), (end, 0))
    k["head_side"] = Track((0, 0), (2.0, 0), (2.42, -10 * s), (2.72, -20 * s), (3.05, -14 * s), (3.4, -10 * s), (4.2, 0), (end, 0))
    # feet
    out_foot = sx(1.10 if not rear else 1.00, pl.ankle, step_z)
    k["foot_" + o] = Track((0, f(o, P0)), (1.14, f(o, P0)), (1.30, (f(o, P0) + out_foot) / 2 + [0, .085, 0]), (1.48, out_foot), (2.92, out_foot), (3.08, out_foot + sx(-.05, .13, .05)), (3.28, sx(.84, floor_y + .17, step_z + .17)), (3.50, sx(.64, floor_y + .10, (step_z + f(o, P1)[2]) / 2 + .10)), (3.82, f(o, P1) + [0, .012, -.02]), (3.96, f(o, P1)), (end, f(o, P1)))
    mid = sx(.40 if not rear else .42, floor_y, z + (.52 if not rear else .44) * min(1, sc + .1))
    near_foot = sx(1.10 if not rear else 1.04, pl.ankle, out_z - .16)
    k["foot_" + n] = Track((0, f(n, P0)), (1.40, f(n, P0)), (1.56, (f(n, P0) + near_foot) / 2 + [0, .07, 0]), (1.72, near_foot), (1.80, near_foot), (1.96, sx(1.03, floor_y + .11, mid[2] - .27)), (2.12, sx(.76, floor_y + .18, mid[2] - .23)), (2.30, mid + [0, .012, 0]), (2.38, mid), (3.40, mid), (3.57, (mid + f(n, P1)) / 2 + [0, .03, 0]), (3.77, f(n, P1)), (end, f(n, P1)))
    for x, t0, t1 in ((o, 2.92, 3.8), (n, 1.85, 3.75)):
        k["turn_" + x] = Track((0, 0), (t0, 0), (t1, 1), (end, 1))
    k["foot_yaw_" + o] = Track((0, pl.face), (1.14, pl.face), (1.48, -40 * s), (2.95, -20 * s), (3.65, 0), (end, 0))
    k["foot_yaw_" + n] = Track((0, pl.face), (1.40, pl.face), (1.72, -50 * s), (1.80, -46 * s), (2.3, -6 * s), (3.45, 0), (end, 0))
    k["heel_" + o] = Track((0, 0), (1.05, 0), (1.22, 18), (1.48, 0), (2.82, 0), (3.04, 26), (3.36, 4), (3.8, 0), (end, 0))
    k["heel_" + n] = Track((0, 0), (1.32, 0), (1.48, 20), (1.72, 0), (1.76, 0), (1.86, 34), (2.00, 14), (2.12, 6), (2.32, 0), (end, 0))
    k["knees"] = Track((0, 0), (1.5, .05), (2.35, .30), (3.05, .42), (3.55, .30), (4.05, .05), (end, 0))
    # the hand by the door: outer handle, then the pull inside, then to its place
    times = np.arange(0, end + .001, .05)
    h0 = P0[i["hand_" + o]]
    hand = []
    for t in times:
        a, b_ = pl.door_point(pl.handle, door(t)), pl.door_point(pl.pull, door(t))
        g = smooth((t - 1.38) / .60)
        hand.append((t, around(pl, a, b_, g, door(t))))
    k["hand_" + o] = Track(*hand)
    k["reach_" + o] = Track((0, 0), (.12, .0), (.58, 1), (1.02, 1), (1.24, 0), (1.90, 0), (2.25, .6), (2.70, .55), (3.06, 1), (3.98, 1), (4.60, 0), (end, 0))
    k["curl_" + o] = Track((0, 0), (.42, 0), (.62, 1), (1.00, 1), (1.14, .1), (2.85, .1), (3.04, .9), (3.95, .9), (4.3, 0), (end, 0))
    # the other hand steadies on the wheel or the seat, then goes to its place
    hold = P1[i["hand_" + n]] + (np.array([0, .0, .06]) if pl.seat == "driver" else np.array([0, .03, .05]))
    k["hand_" + n] = Track((0, P0[i["hand_" + n]]), (1.7, P0[i["hand_" + n]] + sx(-.15, .15, .3)), (2.35, hold), (end, hold))
    k["reach_" + n] = Track((0, 0), (1.55, 0), (2.35, .85), (3.0, .8), (4.2, 0), (end, 0))
    return k, end, o0, c0, door


def leave(pl):
    s, o, n, i, z, sc = pl.s, pl.o, pl.n, pl.b.i, pl.hip[2], pl.size
    P0, P1, H = pl.P0, pl.P1, pl.hip
    sx = lambda x, y, zz: np.array([s * x, y, zz])
    k = base_tracks(pl, 0, False)
    o0, c0 = .55, 4.10
    rear = pl.seat.startswith("rear")
    door = lambda t: smooth((t - o0) / DOOR) - smooth((t - c0) / DOOR)
    end = 5.6
    f = lambda x, P: P[i["foot_" + x]]
    floor_y = pl.d.FLOOR + pl.ankle
    y0 = pl.start[1]
    step_z = z + (.13 if not rear else -.05)
    duck = 1.0 if sc > .8 else .45
    low_roof = getattr(pl.d, "LOW_ROOF", None) if sc > .97 else None  # tall people bow more, sooner and longer: (share of the bow, of its ends)
    duck, late = (duck * low_roof[0], low_roof[1]) if low_roof else (duck, 1.0)
    k["hips"] = Track((0, H), (.4, H + sx(.01, .002, 0)), (1.2, H + sx(.05, .004, .0)), (1.75, H + sx(.14, .010, .0)), (2.15, sx(.62, H[1] + .040, z - .02 + (.0 if not rear else -.08))), (2.55, sx(.88, max(y0 * .62, H[1] + .09), z - .01 + (.0 if not rear else -.09))), (2.95, sx(1.08 + (.07 if low_roof else 0), y0 * (.75 if low_roof else .84), z + .03 + (.0 if not rear else -.05) * 2)), (3.38, sx(1.16 + (.03 if low_roof else 0), y0 * (.95 if low_roof else .985), z - .12 + (.0 if not rear else -.05) * 2)), (3.72, pl.start * .6 + sx(1.18, y0 * .98, z - .14) * .4), (4.05, pl.start + sx(.05, -.012, .0)), (4.60, pl.start + sx(.04, -.008, .0)), (5.10, pl.start), (end, pl.start))
    k["yaw"] = Track((0, 0), (.6, 4 * s), (1.3, 14 * s), (1.9, (24 if not rear else 12) * s), (2.4, (14 if not rear else 0) * s), (2.9, (-10 if not rear else -22) * s), (3.5, -46 * s), (4.05, -52 * s), (4.6, -58 * s), (5.2, pl.face), (end, pl.face))
    k["tilt"] = Track((0, 1), (1.5, 1), (2.7, 0), (end, 0))
    k["seated"] = Track((0, 1), (.4, 1), (1.4, .85), (2.2, .55), (2.9, 0), (end, 0))
    k["same"] = Track((0, 1), (.7, 1), (1.1, 0), (4.5, 0), (5.1, 1), (end, 1))
    less = .62 if rear else .85
    k["bow"] = Track((0, 0), (.5, 6), (1.3, 10), (1.9, 22 * duck * less), (2.3, 30 * duck * less), (2.7, 24 * duck * less), (3.2, 8 * late), (3.9, 5), (4.6, 6), (5.2, 0), (end, 0))
    k["side"] = Track((0, 0), (.5, 6 * s), (1.15, 9 * s), (1.6, 0), (2.05, -20 * s * duck), (2.48, -32 * s * duck), (2.80, -16 * s * duck), (3.05, -4 * s), (3.4, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.5, 8), (1.2, 4), (2.0, 18 * duck), (2.5, 14 * duck), (3.0, 4), (4.3, 10), (5.2, 0), (end, 0))
    k["head_side"] = Track((0, 0), (.8, -6 * s), (1.5, -8 * s), (2.1, -14 * s), (2.5, -18 * s), (3.0, 0), (end, 0))
    out_foot = sx(1.06 if not rear else 1.00, pl.ankle, step_z)
    back = lambda x: f(x, P0)
    k["foot_" + o] = Track((0, f(o, P1)), (1.15, f(o, P1)), (1.38, sx(.62, floor_y + .11, (step_z + f(o, P1)[2]) / 2 + .08)), (1.62, sx(.88, floor_y + .14, step_z + .05)), (1.92, out_foot + [0, .012, 0]), (2.0, out_foot), (3.60, out_foot), (3.80, (out_foot + back(o)) / 2 + [0, .10, -.02]), (4.02, back(o)), (end, back(o)))
    mid = sx(.44, floor_y, z + (.46 if not rear else .40) * min(1, sc + .1))
    side_foot = sx(1.02, pl.ankle, z - (.12 if not rear else .16))
    k["foot_" + n] = Track((0, f(n, P1)), (1.55, f(n, P1)), (1.85, (f(n, P1) + mid) / 2 + [0, .03, 0]), (2.08, mid), (2.62, mid), (2.82, sx(.76, floor_y + .17, z + .16)), (3.02, sx(.95, pl.ankle + .16, z + .02)), (3.22, side_foot), (3.32, side_foot), (3.48, (side_foot + back(n)) / 2 + [0, .07, 0]), (3.66, back(n)), (end, back(n)))
    for x, t0, t1 in ((o, 1.15, 1.95), (n, 1.6, 3.2)):
        k["turn_" + x] = Track((0, 1), (t0, 1), (t1, 0), (end, 0))
    k["foot_yaw_" + o] = Track((0, 0), (1.15, 0), (1.95, (24 if not rear else 6) * s), (3.60, 0), (4.02, -62 * s), (5.0, -62 * s), (5.3, pl.face), (end, pl.face))
    k["foot_yaw_" + n] = Track((0, 0), (2.62, 4 * s), (3.22, -40 * s), (3.32, -40 * s), (3.66, pl.face), (end, pl.face))
    k["heel_" + o] = Track((0, 0), (3.52, 0), (3.70, 20), (4.02, 0), (end, 0))
    k["heel_" + n] = Track((0, 0), (2.4, 0), (2.68, 26), (3.2, 0), (3.26, 0), (3.42, 18), (3.66, 0), (end, 0))
    k["knees"] = Track((0, 0), (.8, .05), (1.5, .34), (2.3, .40), (2.9, .12), (3.4, 0), (end, 0))
    times = np.arange(0, end + .001, .05)
    # release and pull inside while it opens; later the outside of the door to shut it
    edge, skin = pl.edge, pl.edge + sx(.075, -.02, .085)
    hand = []
    for t in times:
        u = smooth((t - c0 - .38) / .26)
        a, p_, b_ = (pl.door_point(q, door(t)) for q in (pl.release, pl.pull, edge * (1 - u) + skin * u))
        g, h = smooth((t - .72) / .35), smooth((t - 2.55) / 1.1)
        q = a * (1 - g) + p_ * g
        hand.append((t, q * (1 - h) + b_ * h + np.array([0, .10, -.04]) * np.sin(np.pi * h)))
    k["hand_" + o] = Track(*hand)
    k["reach_" + o] = Track((0, 0), (.06, 0), (.48, 1), (1.05, 1), (1.40, .3), (2.0, .0), (3.4, .0), (4.05, 1), (4.86, 1), (5.4, 0), (end, 0))
    k["curl_" + o] = Track((0, 0), (.35, .1), (.55, .8), (1.0, .8), (1.3, .1), (3.7, .1), (4.0, .25), (4.9, .25), (5.3, 0), (end, 0))
    hold = P1[i["hand_" + n]] + (np.array([0, .0, .05]) if pl.seat == "driver" else np.array([0, .04, .10]))
    k["hand_" + n] = Track((0, hold), (2.2, hold), (2.9, P0[i["hand_" + n]] + sx(-.1, .1, .2)), (end, P0[i["hand_" + n]]))
    k["reach_" + n] = Track((0, 0), (.5, 0), (1.4, .7), (2.1, .8), (2.8, 0), (end, 0))
    return k, end, o0, c0, door


def cloud(groups, keep, density=6000):
    """Places spread over some of the vehicle's surfaces."""
    from scipy.spatial import cKDTree
    rng, out = np.random.default_rng(1), []
    for (node, mat), q in groups.items():
        if keep(node, mat):
            c = q[0][q[2]]
            a = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) / 2
            i = np.repeat(np.arange(len(c)), np.maximum(1, (a * density).astype(int)))
            u, v = rng.random(len(i)), rng.random(len(i))
            f = u + v > 1
            u[f], v[f] = 1 - u[f], 1 - v[f]
            out.append(c[i, 0] + (c[i, 1] - c[i, 0]) * u[:, None] + (c[i, 2] - c[i, 0]) * v[:, None])
    return cKDTree(np.concatenate(out))


def shell(groups, density=6000):
    """The sheet metal a body can touch: not the small black things between the seats."""
    out = {}
    for (node, mat), q in groups.items():
        if node == "vehicle" and mat in ("paint", "glass_front", "gloss_black"):
            c = q[0][q[2]].mean(1)
            out[(node, mat)] = (q[0], q[1], q[2][(np.abs(c[:, 0]) > .5) | (c[:, 1] > 1.0) | (mat == "paint")])
    return cloud(out, lambda n, m: True, density)


def play(pl, plan, way, solid=None, corners=None, sill=True, **more):
    """solid: {"body": tree, "door": tree}; corners: every corner of the shut door. Returns times, turns, hips, the door's times and what is left: (hand short, leg short, touch)."""
    k, end, o0, c0, door = plan
    share = np.array([door(t) for t in np.linspace(0, end, int(round(end * FPS)) + 1)])
    rules = Opening(pl, corners, share, way, (solid["body"].tree if isinstance(solid["body"], Solid) else solid["body"]).data if sill else None) if corners is not None else None
    return settle(pl, plan, solid or {}, rules=rules, **more)


# shares of the bow and of the lean, how much lower and how much further back the hips pass the doorway
IDEAS = dict(front=(None, (.8, .5, .06, .02), (.75, 1.0, .03, .03), (1.2, 1.0, .02, .0)), rear=((.8, .5, .06, .02), None, (.75, 1.0, .03, .03), (.6, 1.25, .05, .06)))


def best(pl, plan, way, solid, corners, metal, door, **more):
    """Settles several ideas of one movement and keeps the most natural of those that nothing cuts, told by the real skin and the real sheet metal."""
    found = None
    for idea in IDEAS["rear" if pl.seat.startswith("rear") else "front"]:
        p = plan()
        out = play(pl, p, way, solid, corners, vary=idea, **more)
        T, share = out[0], np.array([p[4](t) for t in out[0]])
        deep = boarding_check.depth(boarding_check.rider(pl.b.who), T, out[1], out[2], share, metal, door, -66 * pl.s, way)[0].max()
        score = max(0, deep - .008) * 100 + max(0, out[4][0] - .01) * 60 + max(0, out[4][1] - .02) * 40 + out[3]["strain"] * 4
        if found is None or score < found[0]:
            found = score, out, deep
        if deep < .011 and out[4][0] < .015 and out[3]["strain"] < .75:
            break
    t, r, h, info, (hand, leg, _) = found[1]
    return t, r, h, info, (hand, leg, found[2])


DOORS = {"driver": "door_fl", "front": "door_fr", "rear_l": "door_rl", "rear_r": "door_rr"}


def job(what):
    name, seat, who = what
    d = importlib.import_module("bodies." + name)
    nodes, groups = pickle.load(open(WORK + name + "_close.pkl", "rb"))[:2]
    places = pickle.load(open(WORK + name + "_places.pkl", "rb"))
    door = DOORS[seat]
    own = (door, door.replace("door", "glass"))
    corners = np.concatenate([q[0] for (n, _), q in groups.items() if n in own])
    pl = Plan(Body(who), d, seat, nodes, places)
    solid, out = surroundings.around(f"{OUT}models/{name}/close.glb", door, pl.hip), []
    metal, rider = boarding_check.solids(f"{OUT}models/{name}/close.glb", door), boarding_check.rider(who)
    pl.skin = pl.edge + np.array([pl.s * .075, -.02, .085])
    for way in ("enter", "exit"):
        take = captured.Take(paths.SOURCES + "mocap/car.pkl", way, pl, captured.stand(pl.hinge))
        t, r, h, info, (hand, leg, _) = play(pl, (take, take.W["end"], take.W["opens"], take.W["shuts"], take.door), way, solid, corners)
        deep = boarding_check.depth(rider, t, r, h, np.array([take.door(q) for q in t]), metal, door, -66 * pl.s, way)[0].max()
        out.append((f"{way}_{seat}_{who}", t, r, h, dict(door=door, door_opens_at=info["open"], door_closes_at=info["close"], length=info["length"], faces_deg=pl.face if way == "enter" else -pl.face, seated=getattr(d, "CLIPS", CLIP)[seat]), (hand, leg, float(deep))))
    return out


def build(name, only=""):
    from multiprocessing import Pool
    seats = importlib.import_module("bodies." + name).ENTER  # a van has none behind
    jobs = [(name, seat, who) for seat in DOORS if seat in seats for who in "mfc" if not (seat == "driver" and who == "c") and f"{seat}_{who}".startswith(only)]  # only: driver, rear, front_m...
    with Pool(min(int(os.environ.get("BOARDING_JOBS", 4)), len(jobs))) as pool:
        done = [c for part in pool.map(job, jobs, chunksize=1) for c in part]
    for clip, _, _, _, _, (hand, leg, touch) in done:
        print(f"{clip:18} hand short {hand * 100:4.1f}  leg short {leg * 100:4.1f}  cut {touch * 100:4.1f} cm")
    if only:  # the other seats stay as they were
        old, book = pickle.load(open(WORK + name + "_clips.pkl", "rb")), json.load(open(WORK + name + "_boarding.json"))
        fresh = {c[0]: c for c in done}
        done = [fresh[c[0]] if c[0] in fresh else (*c, book[c[0]]) for c in old]
    json.dump({c[0]: c[4] for c in done}, open(WORK + name + "_boarding.json", "w"))
    clips = [c[:4] for c in done]
    pickle.dump(clips, open(WORK + name + "_clips.pkl", "wb"))
    write(name, Rider("m"), clips)


def write(name, r, clips):
    g = Glb()
    ids = list(range(53))
    for k, bone in enumerate(r.names):
        g.j["nodes"].append(dict(name=bone, translation=[float(v) for v in r.offset[k]], rotation=[float(v) for v in r.rest[k]]))
    for k in ids:
        kids = [c for c in ids if r.parent[c] == k]
        if kids:
            g.j["nodes"][k]["children"] = kids
    g.j["scenes"][0]["nodes"].append(0)
    g.j["skins"].append(dict(joints=ids, skeleton=0, inverseBindMatrices=g.data(r.inverse.transpose(0, 2, 1).reshape(-1, 16).astype("f4"))))
    pel = r.index["pelvis"]
    for clip, t, rot, hip in clips:
        full = g.data(t.astype("f4"))
        two = g.data(np.array([t[0], t[-1]], "f4"))
        samplers, channels = [], []
        for k in range(1, 53):
            still = np.abs(rot[:, k] - rot[:1, k]).max() < 1e-4
            samplers.append(dict(input=two if still else full, output=g.data(rot[[0, -1], k].astype("f4") if still else rot[:, k].astype("f4")), interpolation="LINEAR"))
            channels.append(dict(sampler=len(samplers) - 1, target=dict(node=k, path="rotation")))
        samplers.append(dict(input=full, output=g.data(hip.astype("f4")), interpolation="LINEAR"))
        channels.append(dict(sampler=len(samplers) - 1, target=dict(node=pel, path="translation")))
        g.j["animations"].append(dict(name=clip, samplers=samplers, channels=channels))
    print("boarding.glb", g.save(f"{OUT}models/{name}/boarding.glb") // 1024, "KB")
    entry, times = f"{OUT}models/{name}/entry.json", WORK + name + "_boarding.json"
    if os.path.exists(entry) and os.path.exists(times):  # when the doors move belongs to the movements
        e = json.load(open(entry))
        e["boarding"] = json.load(open(times))
        json.dump(e, open(entry, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    t0 = time.time()
    build(*(sys.argv[1:] or ["caure_lume"]))
    print(round(time.time() - t0, 1), "s")
