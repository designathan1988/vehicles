"""Real people's movements, recorded with motion capture, on the 53 bones of the kit. read(clip, who) gives world turns and places at every picture,
in the kit's axes: +Y up, the actor starts at 0 looking along +Z, left is +X."""
import os, pickle
import numpy as np
import paths
from riders import Rider

AXES = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])  # Blender's to the kit's
PAIRS = dict(pelvis="Hips", spine_01="Spine", spine_02="Spine1", spine_03="Spine2", neck="Neck", head="Head")
for x, side in (("l", "Left"), ("r", "Right")):
    PAIRS.update({f"clavicle_{x}": side + "Shoulder", f"upperarm_{x}": side + "Arm", f"forearm_{x}": side + "ForeArm", f"hand_{x}": side + "Hand", f"thigh_{x}": side + "UpLeg", f"calf_{x}": side + "Leg", f"foot_{x}": side + "Foot", f"toe_{x}": side + "ToeBase"})
    for a in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        PAIRS.update({f"{a.lower()}_0{n}_{x}": f"{side}Hand{a}{n}" for n in (1, 2, 3)})
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def swing(a, b):
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / max(1 + c, 1e-6)


def frame(a, b):
    """Axes from a direction and a second one across it."""
    x = unit(a)
    z = unit(np.cross(x, b))
    return np.stack([x, np.cross(z, x), z], 1)


def read(book, clip, who, mirror=False):
    """book: file made by fbx_read.py. mirror: left becomes right, for the other side of the car."""
    d = pickle.load(open(book, "rb"))[clip]
    other = lambda n: n.replace("Left", "#").replace("Right", "Left").replace("#", "Right") if mirror else n
    at = {other(n): k for k, n in enumerate(d["names"])}
    r = Rider(who)
    i = r.index
    rest_s, pose = AXES @ d["rest"][:, :3, :3], np.einsum("ij,fnjk->fnik", AXES, d["pose"][:, :, :3, :3])
    size = lambda m: m / np.linalg.norm(m, axis=-2, keepdims=True)
    rest_s, pose = size(rest_s), size(pose)
    P0s, Ps = d["rest"][:, :3, 3] @ AXES.T, d["pose"][:, :, :3, 3] @ AXES.T
    if mirror:
        M = np.diag([-1.0, 1, 1])
        rest_s, pose, P0s, Ps = M @ rest_s @ M, M @ pose @ M, P0s @ M, Ps @ M
    R0, P0 = r.world(r.offset, r.rest)
    turn = np.einsum("fnij,nkj->fnik", pose, rest_s)  # how far each bone has turned from its rest
    F = len(pose)
    R = np.tile(R0, (F, 1, 1, 1))
    fix = {}
    for x in "lr":
        s = "Left" if x == "l" else "Right"
        way = lambda P, a, b: P[b] - P[a]
        for a, b, sa, sb in ((f"upperarm_{x}", f"forearm_{x}", s + "Arm", s + "ForeArm"), (f"forearm_{x}", f"hand_{x}", s + "ForeArm", s + "Hand"), (f"thigh_{x}", f"calf_{x}", s + "UpLeg", s + "Leg"), (f"calf_{x}", f"foot_{x}", s + "Leg", s + "Foot"), (f"clavicle_{x}", f"upperarm_{x}", s + "Shoulder", s + "Arm")):
            fix[a] = swing(way(P0, i[a], i[b]), way(P0s, at[sa], at[sb]))
        mine = frame(way(P0, i[f"hand_{x}"], i[f"middle_01_{x}"]), way(P0, i[f"pinky_01_{x}"], i[f"index_01_{x}"]))
        its = frame(way(P0s, at[s + "Hand"], at[s + "HandMiddle1"]), way(P0s, at[s + "HandPinky1"], at[s + "HandIndex1"]))
        hand = its @ mine.T
        fix[f"hand_{x}"] = hand
        # half of the wrist's twist belongs to the forearm
        f = fix[f"forearm_{x}"]
        rest = hand @ f.T
        axis = unit(way(P0s, at[s + "ForeArm"], at[s + "Hand"]))
        w = np.array([rest[2, 1] - rest[1, 2], rest[0, 2] - rest[2, 0], rest[1, 0] - rest[0, 1]]) @ axis / 2
        c = np.trace(rest) / 2 - .5
        half = np.arctan2(w, c) / 2
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        fix[f"forearm_{x}"] = (np.eye(3) + np.sin(half) * K + (1 - np.cos(half)) * K @ K) @ f
        for a in ("thumb", "index", "middle", "ring", "pinky"):
            for n in (1, 2, 3):
                b = f"{a}_0{n}_{x}"
                q = i.get(f"{a}_0{n + 1}_{x}")
                fix[b] = hand
    for bone, s in PAIRS.items():
        if bone in i:
            R[:, i[bone]] = turn[:, at[s]] @ fix.get(bone, np.eye(3)) @ R0[i[bone]]
    scale = P0[i["pelvis"]][1] / P0s[at["Hips"]][1]
    hips = Ps[:, at["Hips"]] * scale
    hips[:, [0, 2]] -= hips[0, [0, 2]]
    P = np.empty((F, 53, 3))
    local = np.empty((F, 53, 3, 3))
    for j in r.order:
        a = r.parent[j]
        local[:, j] = R[:, j] if a < 0 else np.swapaxes(R[:, a], 1, 2) @ R[:, j]
        P[:, j] = r.offset[j] if a < 0 else P[:, a] + R[:, a] @ r.offset[j]
        if j == i["pelvis"]:
            P[:, j] = hips
    return r, d["fps"], local, R, P, hips


def stand(hinge):
    """Where a person waits for a door that hangs on this hinge: x and z on the ground. The actor starts and ends there."""
    return np.sign(hinge[0]) * (abs(hinge[0]) + 1.22), hinge[2] - .69


class Take:
    """A recorded movement fitted to one seat of one vehicle. Has the pose() and the K that settle() works with: the recording rules the body, only the
    way of the hips, the feet and the hands is led to where this vehicle has its seat, floor and door.

    way 'enter': the actor walks up, pulls the door, gets in, shuts it. 'exit': opens, steps out, turns, shuts it and walks off."""

    # when things happen in the recordings, in seconds
    WHEN = dict(enter=dict(opens=1.12, shuts=3.62, end=5.0, down=(2.15, 3.15), foot_in=dict(n=(2.12, 2.50), o=(3.00, 3.30)), step=dict(o=(1.60, 1.95), n=(.30, .62))),
                exit=dict(opens=.98, shuts=3.38, end=5.8, down=(1.75, 2.65), foot_out=dict(o=(1.55, 1.95), n=(2.30, 2.80))))

    def __init__(self, book, way, pl, stand):
        """pl: boarding.Plan; stand: where the person stands on the ground, x and z."""
        from settle import SIZE, heading, vector_turn
        self.pl, self.way, s = pl, way, pl.s
        W = self.W = self.WHEN[way]
        r, fps, L, R, P, hips = read(book, dict(enter="Entering_Car", exit="Exiting_Car")[way], pl.b.who, mirror=s < 0)
        i = self.i = r.index
        self.r = r
        t = self.times = np.linspace(0, W["end"], int(round(W["end"] * 20)) + 1)
        self.n = len(t)
        from riders import mat_quat, quat_mat, slerp
        f = np.clip(t * fps, 0, len(P) - 1.001)
        a, w = f.astype(int), (f % 1)
        mix = lambda q: q[a] * (1 - w).reshape(-1, *[1] * (q.ndim - 1)) + q[a + 1] * w.reshape(-1, *[1] * (q.ndim - 1))
        turn = np.array([[0, 0, -s], [0, 1.0, 0], [s, 0, 0]]) if way == "enter" else np.eye(3)
        world = quat_mat(slerp(mat_quat(R[a]), mat_quat(R[a + 1]), w[:, None, None]))
        world = np.einsum("ij,nbjk->nbik", turn, world)
        seat_at = hips[-1] if way == "enter" else hips[0]
        P = (mix(P) - seat_at) @ turn.T
        P[:, i["root"]] = 0
        ground = seat_at[1]
        P = P + np.array([0, ground, 0])
        # where the recording has its seat, floor and handle, and where this vehicle has them
        ease = lambda k: smooth_(( t - k[0]) / (k[1] - k[0]))
        seat = pl.hip
        far = ease(W["down"]) if way == "enter" else 1 - ease(W["down"])        # 1: in the seat
        first = P[0 if way == "enter" else -1, i["pelvis"]]
        lead = np.array([stand[0] - seat[0], 0, stand[1] - seat[2]]) - first * [1, 0, 1]  # standing at this vehicle's own place
        self.K = K = {}
        away = np.array([seat[0], 0, seat[2]])
        hip = P[:, i["pelvis"]] + away + lead * (1 - far)[:, None] + np.array([0, seat[1] - ground, 0]) * far[:, None]
        self.hold = {}
        for x in "lr":
            side = "o" if x == pl.o else "n"
            q = P[:, i["foot_" + x]] + away
            u = ease(W["foot_in"][side]) if way == "enter" else 1 - ease(W["foot_out"][side])
            inside = pl.P1[i["foot_" + x]] - q[-1 if way == "enter" else 0]
            K["foot_" + x] = q + lead * (1 - u)[:, None] + inside * u[:, None]
        # the hands
        door = self.door = lambda T: smooth_((T - W["opens"]) / .9) - smooth_((T - W["shuts"]) / .9)
        o, n = pl.o, pl.n
        spot = lambda name: np.array([pl.door_point(getattr(pl, name), float(door(q))) for q in t])
        zero = np.zeros(self.n)
        for x in "lr":
            K["reach_" + x], K["curl_" + x], K["hand_" + x] = zero.copy(), zero.copy(), P[:, i["hand_" + x]] + away
        up = lambda a_, b_: smooth_((t - a_) / (b_ - a_))
        # which place of the door the outer hand holds, from when to when: it takes hold and lets go softly
        holds = dict(enter=(("handle", .70, .98, 1.40, 1.58, 1), ("edge", 1.60, 1.86, 2.60, 2.86, .8), ("pull", 3.28, 3.60, 4.20, 4.50, 1)),
                     exit=(("release", .10, .42, 1.30, 1.58, 1), ("skin", 3.12, 3.42, 4.10, 4.35, .15)))[way]
        total, place, curl = np.full(self.n, 1e-9), np.zeros((self.n, 3)), zero.copy()
        for name, a0, a1, b0, b1, grasp in holds:
            on = up(a0, a1) * (1 - up(b0, b1))
            total, place, curl = total + on, place + spot(name) * on[:, None], np.maximum(curl, on * grasp)
        some = total > 1e-6
        K["hand_" + o] = np.where(some[:, None], place / total[:, None], K["hand_" + o])
        K["reach_" + o], K["curl_" + o] = np.clip(total, 0, 1) * some, curl
        # both ends are the kit's own poses
        rot0, rot1 = pl.rot0.copy(), pl.rot1
        if way == "exit":  # walking off: the person looks away from the car
            rot0[i["pelvis"]] = mat_quat(heading(np.array([180.0]))[0] @ quat_mat(rot0[i["pelvis"]]))
        local = np.empty_like(world)
        for j in r.order:
            local[:, j] = world[:, j] if r.parent[j] < 0 else np.swapaxes(world[:, r.parent[j]], 1, 2) @ world[:, j]
        local[:, i["root"]] = np.eye(3)
        local[:, i["pelvis"]] = world[:, i["pelvis"]]
        q = mat_quat(local)
        e0, e1 = (1 - up(0, .40), up(W["end"] - .95, W["end"])) if way == "enter" else (up(W["end"] - .45, W["end"]), 1 - up(0, .55))
        q = slerp(q, np.broadcast_to(rot0, q.shape), e0[:, None, None])
        q = slerp(q, np.broadcast_to(rot1, q.shape), e1[:, None, None])
        self.L = quat_mat(q)
        place0 = np.array([stand[0], pl.start[1], stand[1]])
        self.hips = hip * (1 - e0 - e1)[:, None] + place0 * e0[:, None] + seat * e1[:, None]
        turned = quat_mat(rot0[i["pelvis"]])
        R0, P0 = r.world(np.where(np.arange(53)[:, None] == i["pelvis"], place0, pl.off0), rot0)
        self.foot_turn = {}
        for x in "lr":
            j = i["foot_" + x]
            K["foot_" + x] = K["foot_" + x] * (1 - e0 - e1)[:, None] + P0[j] * e0[:, None] + pl.P1[j] * e1[:, None]
            g = slerp(mat_quat(world[:, j]), np.broadcast_to(mat_quat(R0[j]), (self.n, 4)), e0[:, None])
            self.foot_turn[x] = quat_mat(slerp(g, np.broadcast_to(mat_quat(pl.R1[j]), (self.n, 4)), e1[:, None]))
        self.kids = {j: [] for j in range(53)}
        for j in r.order:
            a_ = r.parent[j]
            while a_ >= 0:
                self.kids[a_].append(j)
                a_ = r.parent[a_]
        self.kids = {j: [j] + v for j, v in self.kids.items()}

    def pose(self, X=None, curl=False):
        import settle as S
        pl, r, i = self.pl, self.r, self.i
        sets = 1 if X is None else len(X)
        N = sets * self.n
        rep = lambda v: np.tile(v, (sets,) + (1,) * (v.ndim - 1))
        X = np.zeros((N, len(S.SIZE))) if X is None else X.reshape(N, -1)
        shift = lambda name: X[:, S.AT[name]:S.AT[name] + S.WIDE[name]]
        L, hips, off = rep(self.L).copy(), rep(self.hips) + shift("hips"), np.asarray(pl.off0, float)
        pel = i["pelvis"]
        L[:, pel] = S.mul(S.heading(np.degrees(shift("yaw")[:, 0])), L[:, pel])
        R, P = np.empty((N, 53, 3, 3)), np.empty((N, 53, 3))
        def spread(joints):
            for j in joints:
                a = r.parent[j]
                if a < 0:
                    R[:, j], P[:, j] = L[:, j], off[j]
                else:
                    R[:, j], P[:, j] = S.mul(R[:, a], L[:, j]), P[:, a] + (S.act(R[:, a], hips) if j == pel else R[:, a] @ off[j])
        def world_turn(j, q):
            L[:, j] = S.mul(S.flip(R[:, r.parent[j]]), S.mul(q, R[:, j]))
            spread(self.kids[j])
        spread(r.order)
        for name in ("spine_01", "spine_02", "spine_03"):
            world_turn(i[name], S.vector_turn(shift("sway") / 3))
        for name in ("neck", "head"):
            world_turn(i[name], S.vector_turn(shift("head") / 2))
        lack = {}
        for x in "lr":
            a, c, f = i["thigh_" + x], i["calf_" + x], i["foot_" + x]
            knee = P[:, c] - (P[:, a] + P[:, f]) / 2
            ra, rc, lack["foot_" + x], _ = S.limb(R, P, a, c, f, rep(self.K["foot_" + x]) + shift("foot_" + x), S.unit(knee) + shift("knee_" + x))
            L[:, a], L[:, c] = S.mul(S.flip(R[:, pel]), ra), S.mul(S.flip(ra), rc)
            L[:, f] = S.mul(S.flip(rc), rep(self.foot_turn[x]))
            spread(self.kids[a])
        for x in "lr":
            a, c, h = i["upperarm_" + x], i["forearm_" + x], i["hand_" + x]
            up, w = r.parent[a], rep(self.K["reach_" + x])
            grip = rep(self.K["hand_" + x])
            palm = P[:, i["middle_01_" + x]] - P[:, h]
            to = P[:, h] * (1 - w)[:, None] + (grip - palm * .8) * w[:, None] + shift("hand_" + x)
            elbow = P[:, c] - (P[:, a] + P[:, h]) / 2
            ra, rc, miss, _ = S.limb(R, P, a, c, h, to, S.unit(elbow) + shift("elbow_" + x))
            lack["hand_" + x] = miss * S.smooth((w - .6) / .35)[:, None]
            hand = S.mul(S.vector_turn(shift("wrist_" + x)), R[:, h])
            L[:, a], L[:, c] = S.mul(S.flip(R[:, up]), ra), S.mul(S.flip(ra), rc)
            L[:, h] = S.mul(S.flip(rc), hand)
            if curl:
                g = rep(self.K["curl_" + x])
                for name in S.FINGERS:
                    for j, deg in (("_01_", 30), ("_02_", 40), ("_03_", 25)):
                        f = i[name + j + x]
                        L[:, f] = S.mul(L[:, f], S.about(np.tile(pl.finger_axis(f, x), (N, 1)), np.radians(deg * g)))
            spread(self.kids[a])
        return L, hips, R, P, lack


def smooth_(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)
