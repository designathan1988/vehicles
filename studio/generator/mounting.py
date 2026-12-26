"""Getting on and off a motorcycle or a bicycle: boarding.glb. The rider comes from the left, takes the bars and swings the right leg over.
python mounting.py NAME"""
import paths
import importlib, json, pickle, sys
import numpy as np
import boarding as B
import boarding_check
from boarding import FPS, Body, Plan, Track, base_tracks, turn_y
from riders import Rider, mat_quat, quat_mat
from settle import settle

WORK = paths.WORK
CLIPS = dict(moto="motoRide", bicycle="bikePedal")


class Ride(Plan):
    """Like the plan of a car seat, without doors. The left side is the outer one."""

    def __init__(self, body, design, nodes, over):
        self.b, self.d, self.seat, self.s, self.o, self.n = body, design, "driver", 1, "l", "r"
        self.clip, self.over = CLIPS[design.BASE], np.array(over, float)
        self.through = getattr(design, "STEP", None)  # a scooter: the foot crosses the floor ahead of the seat
        self.hip, self.stand = nodes["seat_driver"][0].copy(), nodes["enter_driver"][0].copy()
        r = body.r
        self.off0, self.rot0 = r.sample("idle", 0.0)
        self.off1, self.rot1 = r.sample(self.clip, 0.0)
        p = body.i["pelvis"]
        self.face = -90
        self.rot0 = self.rot0.copy()
        self.rot0[p] = mat_quat(turn_y(self.face) @ quat_mat(self.rot0[p]))
        pel0 = turn_y(self.face) @ self.off0[p]
        self.start = np.array([self.stand[0] + pel0[0], self.off0[p][1], self.stand[2] + pel0[2]])
        self.off0, self.off1 = self.off0.copy(), self.off1.copy()
        self.off0[p], self.off1[p] = self.start, self.hip
        self.R0, self.P0 = r.world(self.off0, self.rot0)
        self.R1, self.P1 = r.world(self.off1, self.rot1)
        i = body.i
        self.size = self.start[1] / .95
        self.ankle = self.P0[i["foot_l"]][1]
        # the palm lies on the grip; it keeps the place along the bar that the seated movement has
        knuckle = {x: self.P1[i["hand_" + x]] + (self.P1[i["middle_01_" + x]] - self.P1[i["hand_" + x]]) * .70 for x in "lr"}
        self.palm = {x: np.array([knuckle[x][0], nodes["grip_" + x][0][1] + .026, knuckle[x][2] * .5 + nodes["grip_" + x][0][2] * .5 - .008]) for x in "lr"}


def common(pl, k):
    """What both ways share: places on the ground, over the seat and on the pegs."""
    i, z = pl.b.i, pl.hip[2]
    f = lambda x, P: P[i["foot_" + x]]
    y0 = pl.start[1]
    a = pl.ankle
    left = np.array([.205, a, z + .09])     # the foot that carries the weight, beside the machine
    right = np.array([-.205, a, z + .10])
    astride = np.array([.012, max(min(y0 * .955, y0 - .02), pl.hip[1] + .012), z + .035])
    return f, y0, a, left, right, astride, z


def on(pl):
    k = base_tracks(pl, 0, True)
    f, y0, a, left, right, astride, z = common(pl, k)
    P0, P1, H, O = pl.P0, pl.P1, pl.hip, pl.over
    end = 4.4
    beside = np.array([.335, y0 * .985, z + .02])
    k["hips"] = Track((0, pl.start), (.35, pl.start + [-.02, -.006, .02]), (.85, (pl.start + beside) / 2 + [0, -.012, .02]), (1.25, beside), (1.60, [.270, y0 * .975, z + .055]), (2.00, [.205, y0 * .975, z + .075]), (2.35, [.115, y0 * .965, z + .060]), (2.70, astride), (2.95, astride + [-.006, -.008, -.005]), (3.35, H + [0, .010, .012]), (3.60, H), (end, H))
    k["yaw"] = Track((0, pl.face), (.35, pl.face), (1.15, -28), (1.55, -14), (2.1, -26), (2.65, -4), (3.2, 0), (end, 0))
    k["tilt"] = Track((0, 0), (2.60, 0), (3.55, 1), (end, 1))
    k["seated"] = Track((0, 0), (2.60, 0), (3.40, .75), (3.95, 1), (end, 1))
    k["same"] = Track((0, 1), (.35, 1), (.7, 0), (3.30, 0), (4.0, 1), (end, 1))
    k["bow"] = Track((0, 0), (.6, 5), (1.30, 14), (1.85, 30), (2.15, 32), (2.55, 20), (2.95, 14), (3.5, 4), (4.0, 0), (end, 0))
    k["side"] = Track((0, 0), (1.35, 0), (1.85, 13), (2.15, 13), (2.60, 2), (3.0, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.4, 14), (1.4, 14), (2.1, 2), (2.9, 6), (3.7, 0), (end, 0))
    k["head_side"] = Track((0, 0), (1.8, -4), (2.6, 0), (end, 0))
    # the left foot: two steps, then it stands until the rider is seated
    p0 = f("l", P0)
    mid = np.array([.42, a, z + .12])
    k["foot_l"] = Track((0, p0), (.40, p0), (.56, (p0 + mid) / 2 + [0, .07, 0]), (.74, mid), (1.10, mid), (1.24, (mid + left) / 2 + [0, .055, 0]), (1.40, left), (3.62, left), (3.78, left * .55 + f("l", P1) * .45 + [.055, .070, .02]), (4.00, f("l", P1) + [.004, .010, 0]), (4.12, f("l", P1)), (end, f("l", P1)))
    # the right one: a step, then back, up and over
    p0 = f("r", P0)
    step = np.array([.300, a, z - .10])
    k["foot_r"] = Track((0, p0), (.70, p0), (.88, (p0 + step) / 2 + [0, .08, 0]), (1.08, step), (1.42, step), (1.60, [.315, a + .22, z - .20]), (1.82, [.260, O[1] * .74, O[2] - .02]), (2.02, [.120, O[1] + .02, O[2]]), (2.16, O + [-.02, .035, .01]), (2.32, [-.170, O[1] - .03, O[2] + .08]), (2.52, [-.265, O[1] * .50, z + .00]), (2.74, right + [-.02, .03, -.01]), (2.84, right), (3.36, right), (3.54, right * .5 + f("r", P1) * .5 + [-.060, .075, .02]), (3.76, f("r", P1) + [-.004, .010, 0]), (3.86, f("r", P1)), (end, f("r", P1)))
    k["turn_l"], k["turn_r"] = Track((0, 0), (3.60, 0), (4.05, 1), (end, 1)), Track((0, 0), (3.34, 0), (3.80, 1), (end, 1))
    k["foot_yaw_l"] = Track((0, pl.face), (.40, pl.face), (.74, -40), (1.10, -40), (1.40, -6), (end, 0))
    k["foot_yaw_r"] = Track((0, pl.face), (.70, pl.face), (1.08, -30), (1.42, -30), (1.9, -50), (2.3, -46), (2.8, 4), (end, 0))
    k["heel_l"] = Track((0, 0), (.34, 0), (.50, 18), (.74, 0), (1.04, 0), (1.18, 16), (1.40, 0), (3.52, 0), (3.70, 20), (4.05, 0), (end, 0))
    k["heel_r"] = Track((0, 0), (.62, 0), (.80, 18), (1.08, 0), (1.34, 0), (1.56, 34), (2.0, 48), (2.35, 30), (2.74, 6), (2.86, 0), (3.28, 0), (3.46, 18), (3.82, 0), (end, 0))
    k["knees"] = Track((0, 0), (1.45, 0), (1.95, -.75), (2.25, -.80), (2.50, -.70), (2.80, -.10), (3.1, .25), (3.6, .15), (4.0, 0), (end, 0))
    if pl.through:
        q = pl.through
        p0, p1 = f("r", P0), f("r", P1)
        k["foot_r"] = Track((0, p0), (.70, p0), (.88, (p0 + step) / 2 + [0, .08, 0]), (1.08, step), (1.42, step), (1.62, [.290, a + .17, z + .06]), (1.86, [.185, q[1] - .02, q[2] - .03]), (2.04, [.040, q[1] + .015, q[2]]), (2.20, [-.110, q[1] - .01, q[2] - .02]), (2.42, [-.225, a + .20, z + .23]), (2.66, right + [-.005, .012, .01]), (2.76, right), (3.36, right), (3.54, right * .5 + p1 * .5 + [-.030, .045, .02]), (3.76, p1 + [-.004, .010, 0]), (3.86, p1), (end, p1))
        k["bow"], k["side"] = Track((0, 0), (.6, 5), (1.30, 12), (1.95, 15), (2.55, 12), (3.0, 10), (3.5, 4), (4.0, 0), (end, 0)), Track((0, 0), (1.35, 0), (1.90, 6), (2.45, 1), (3.0, 0), (end, 0))
        k["heel_r"] = Track((0, 0), (.62, 0), (.80, 18), (1.08, 0), (1.34, 0), (1.52, 26), (1.90, 10), (2.40, 8), (2.72, 0), (3.28, 0), (3.46, 14), (3.82, 0), (end, 0))
        k["knees"] = Track((0, 0), (1.45, 0), (1.95, .10), (2.35, -.15), (2.8, .10), (3.6, .15), (4.0, 0), (end, 0))
        k["foot_yaw_r"] = Track((0, pl.face), (.70, pl.face), (1.08, -30), (1.42, -30), (2.0, -34), (2.6, 0), (end, 0))
    hands(k, pl, end, ((0, 0), (.55, 0), (1.30, 1), (3.45, 1), (4.15, 0), (end, 0)), ((0, 0), (.80, 0), (1.55, 1), (3.45, 1), (4.15, 0), (end, 0)))
    tiptoe(k, pl, (2.20, 2.60, 3.60, 3.76), (2.60, 2.84, 3.34, 3.52))
    return k, end, dict(over=2.16, stand_folds_at=3.1)


def off(pl):
    k = base_tracks(pl, 0, False)
    f, y0, a, left, right, astride, z = common(pl, k)
    P0, P1, H, O = pl.P0, pl.P1, pl.hip, pl.over
    end = 4.6
    beside = np.array([.345, y0 * .980, z + .03])
    k["hips"] = Track((0, H), (.75, H + [.006, .002, .004]), (1.15, astride + [.010, -.020, 0]), (1.45, astride + [.030, 0, .015]), (1.80, [.150, y0 * .965, z + .070]), (2.15, [.225, y0 * .975, z + .085]), (2.55, [.290, y0 * .970, z + .050]), (2.95, beside), (3.45, (beside + pl.start) / 2 + [0, -.012, .02]), (4.05, pl.start), (end, pl.start))
    k["yaw"] = Track((0, 0), (1.3, 0), (1.85, -22), (2.2, -24), (2.7, -30), (3.2, -58), (3.9, pl.face), (end, pl.face))
    k["tilt"] = Track((0, 1), (.55, 1), (1.35, 0), (end, 0))
    k["seated"] = Track((0, 1), (.15, 1), (.75, .65), (1.40, 0), (end, 0))
    k["same"] = Track((0, 1), (.10, 1), (.5, 0), (3.85, 0), (4.25, 1), (end, 1))
    k["bow"] = Track((0, 0), (.6, 8), (1.10, 20), (1.55, 24), (2.05, 32), (2.45, 20), (2.95, 10), (3.6, 5), (4.3, 0), (end, 0))
    k["side"] = Track((0, 0), (1.3, 0), (1.80, 12), (2.15, 13), (2.6, 3), (3.1, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.35, 12), (1.0, 8), (2.0, 4), (2.9, 14), (3.8, 6), (4.4, 0), (end, 0))
    k["head_side"] = Track((0, 0), (.45, 4), (1.2, 0), (end, 0))
    p1 = f("l", P1)
    mid = np.array([.46, a, z + .11])
    back = f("l", P0)
    k["foot_l"] = Track((0, p1), (.12, p1), (.30, p1 * .55 + left * .45 + [.060, .050, .02]), (.52, left + [0, .010, 0]), (.58, left), (2.98, left), (3.14, (left + mid) / 2 + [0, .06, 0]), (3.32, mid), (3.62, mid), (3.80, (mid + back) / 2 + [0, .06, 0]), (3.98, back), (end, back))
    p1 = f("r", P1)
    step = np.array([.300, a, z - .13])
    back = f("r", P0)
    k["foot_r"] = Track((0, p1), (.34, p1), (.52, p1 * .55 + right * .45 + [-.060, .050, .02]), (.74, right + [0, .010, 0]), (.80, right), (1.42, right), (1.60, [-.250, a + .26, z - .06]), (1.80, [-.200, O[1] * .86, O[2] + .05]), (1.96, O + [-.03, .035, .01]), (2.12, [.130, O[1] + .01, O[2]]), (2.32, [.270, O[1] * .66, O[2] - .02]), (2.55, [.315, a + .15, z - .20]), (2.74, step + [0, .010, 0]), (2.80, step), (3.30, step), (3.48, (step + back) / 2 + [0, .07, 0]), (3.68, back), (end, back))
    k["turn_l"], k["turn_r"] = Track((0, 1), (.12, 1), (.52, 0), (end, 0)), Track((0, 1), (.34, 1), (.74, 0), (end, 0))
    k["foot_yaw_l"] = Track((0, 0), (2.98, -4), (3.32, -45), (3.62, -45), (3.98, pl.face), (end, pl.face))
    k["foot_yaw_r"] = Track((0, 0), (1.42, 0), (1.85, -34), (2.15, -46), (2.74, -34), (3.30, -34), (3.68, pl.face), (end, pl.face))
    k["heel_l"] = Track((0, 0), (.30, 14), (.56, 0), (2.90, 0), (3.08, 18), (3.32, 0), (3.56, 0), (3.72, 16), (3.98, 0), (end, 0))
    k["heel_r"] = Track((0, 0), (.52, 14), (.78, 0), (1.34, 0), (1.54, 30), (1.95, 46), (2.3, 36), (2.72, 4), (2.82, 0), (3.22, 0), (3.40, 18), (3.68, 0), (end, 0))
    k["knees"] = Track((0, 0), (.5, .20), (1.1, .10), (1.45, -.45), (1.90, -.75), (2.2, -.70), (2.7, 0), (end, 0))
    if pl.through:
        q = pl.through
        p1 = f("r", P1)
        k["foot_r"] = Track((0, p1), (.34, p1), (.52, p1 * .55 + right * .45 + [-.030, .040, .02]), (.74, right + [0, .010, 0]), (.80, right), (1.38, right), (1.58, [-.225, a + .20, z + .23]), (1.80, [-.110, q[1] - .01, q[2] - .02]), (1.96, [.040, q[1] + .015, q[2]]), (2.14, [.185, q[1] - .02, q[2] - .03]), (2.40, [.290, a + .15, z + .04]), (2.62, step + [0, .010, .02]), (2.72, step), (3.30, step), (3.48, (step + back) / 2 + [0, .07, 0]), (3.68, back), (end, back))
        k["bow"], k["side"] = Track((0, 0), (.6, 8), (1.10, 16), (1.95, 15), (2.50, 10), (3.2, 6), (4.2, 0), (end, 0)), Track((0, 0), (1.3, 0), (1.90, 6), (2.5, 1), (3.0, 0), (end, 0))
        k["heel_r"] = Track((0, 0), (.52, 12), (.78, 0), (1.30, 0), (1.50, 22), (1.95, 8), (2.62, 2), (2.74, 0), (3.22, 0), (3.40, 18), (3.68, 0), (end, 0))
        k["knees"] = Track((0, 0), (.5, .15), (1.4, 0), (1.70, -.15), (2.05, .10), (2.7, 0), (end, 0))
    hands(k, pl, end, ((0, 0), (.25, 0), (.75, 1), (2.85, 1), (3.55, 0), (end, 0)), ((0, 0), (.25, 0), (.75, 1), (2.40, 1), (3.05, 0), (end, 0)))
    tiptoe(k, pl, (.36, .54, 1.45, 1.80), (.58, .76, 1.40, 1.56))
    return k, end, dict(over=1.96, stand_drops_at=1.1)


def tiptoe(k, pl, left, right):
    """Shorter legs do not reach the ground flat astride: the heels come up. left, right: (up from, up at, down from, down at)"""
    lift = .058 * min(1.0, max(0.0, (1 - pl.size) / .07))
    for x, (a, b, c, d) in (("l", left), ("r", right)):
        share = lambda t, a=a, b=b, c=c, d=d: float(B.smooth((t - a) / (b - a)) - B.smooth((t - c) / (d - c)))
        foot, heel = k["foot_" + x], k["heel_" + x]
        k["foot_" + x] = lambda t, foot=foot, share=share: foot(t) + np.array([0, lift * share(t), 0])
        k["heel_" + x] = lambda t, heel=heel, share=share: heel(t) + np.degrees(lift / .135) * share(t)


def hands(k, pl, end, l, r):
    for x, keys in (("l", l), ("r", r)):
        k["hand_" + x] = Track((0, pl.palm[x]), (end, pl.palm[x]))
        k["reach_" + x] = Track(*keys)
        k["curl_" + x] = Track(*((t, v * .80) for t, v in keys))


def play(pl, plan, solid, vary=None):
    """Settled against the machine: nothing of a leg passes through the tank, the seat's sides or the fairing."""
    k, end, info = plan
    times, rots, hips, more, left = settle(pl, (k, end, 0.0, 0.0, lambda t: 0.0), dict(body=solid), vary=vary)
    return times, rots, hips, info, left, more["strain"]


# how much higher the leg swings over the seat, how much wider the knees stand astride, and the shares that settle() varies
IDEAS = ((0, 0, None), (.05, .30, None), (.09, .15, (.8, .8, 0, 0)), (.03, .55, (1.1, 1.0, -.02, 0)))


def job(what):
    name, who, way = what
    d = importlib.import_module("riding." + name)
    nodes, groups = pickle.load(open(WORK + name + "_close.pkl", "rb"))[:2]
    sheet = B.cloud(groups, lambda n, m: not n.startswith(("mirror", "stand", "steer", "bar", "wheel", "crank")) and m in ("paint", "gloss_black", "glass_front", "plastic", "metal", "metal_dark", "chrome"))
    metal = boarding_check.solids(f"{paths.VEHICLES}models/{name}/close.glb", None)
    body, found = Body(who), None
    for up, wide, vary in IDEAS:
        pl = Ride(body, d, nodes, np.array(d.OVER, float) + [0, up, 0])
        if pl.through:
            pl.through = tuple(np.array(pl.through, float) + [0, up, 0])
        plan = (on if way == "enter" else off)(pl)
        knees, end = plan[0]["knees"], plan[1]
        plan[0]["knees"] = lambda t: knees(t) + wide * float(B.smooth(t / .4) * B.smooth((end - t) / .5))
        out = play(pl, plan, sheet, vary)
        deep, bones, _ = boarding_check.depth(boarding_check.rider(who), out[0], out[1], out[2], np.zeros(len(out[0])), metal, None, 0, way)
        thigh = np.isin(bones, [pl.b.i[x] for x in ("thigh_l", "thigh_r", "pelvis")])  # these hold the tank and the seat
        worst, held = float(deep[:, ~thigh].max()), float(deep[:, thigh].max())
        score = max(0, worst - .008) * 100 + max(0, held - .015) * 45 + max(0, out[4][0] - .01) * 60 + max(0, out[4][1] - .015) * 40 + out[5] * 4
        if found is None or score < found[0]:
            found = score, out, max(worst, held), pl
        if worst < .011 and held < .021 and out[4][1] < .02:
            break
    _, (t, r, h, info, (hand, leg, _), _), deep, pl = found
    clip = f"{way}_driver_{who}"
    book = dict(length=round(float(t[-1]), 2), faces_deg=pl.face, seated=pl.clip, leg_over_at=info["over"], **{a: b for a, b in info.items() if a.startswith("stand")})
    return clip, t, r, h, book, (hand, leg, deep)


def main(name):
    from multiprocessing import Pool
    with Pool(4) as pool:
        done = pool.map(job, [(name, who, way) for who in "mf" for way in ("enter", "exit")], chunksize=1)
    for clip, _, _, _, _, (hand, leg, deep) in done:
        print(f"{clip:16} hand short {hand * 100:4.1f}  leg short {leg * 100:4.1f}  cut {deep * 100:4.1f} cm")
    json.dump({c[0]: c[4] for c in done}, open(WORK + name + "_boarding.json", "w"))
    clips = [c[:4] for c in done]
    pickle.dump(clips, open(WORK + name + "_clips.pkl", "wb"))
    B.write(name, Rider("m"), clips)


if __name__ == "__main__":
    main(sys.argv[1])
