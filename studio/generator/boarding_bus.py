"""The driver of a bus gets in by the front door, walks to the seat and sits down, and walks out again: boarding.glb.
python boarding_bus.py NAME"""
import paths
import importlib, json, pickle, sys, time
import numpy as np
import boarding as G
from boarding import Body, Plan, Track, base_tracks, play, turn_y
from riders import Rider, mat_quat, quat_mat

WORK = paths.WORK


class Walk(Plan):
    """A plan whose doors open by themselves. face: where the person looks when standing outside, about Y from +Z."""

    def __init__(self, body, design, nodes, face):
        self.b, self.d, self.seat, self.s, self.face = body, design, "driver", 1, face
        self.o, self.n = "l", "r"
        self.hip, self.stand = nodes["seat_driver"][0].copy(), nodes["enter_driver"][0].copy()
        r, p = body.r, body.i["pelvis"]
        self.off0, self.rot0 = r.sample("idle", 0.0)
        self.off1, self.rot1 = r.sample("cabDrive", 0.0)
        self.off0, self.off1, self.rot0 = self.off0.copy(), self.off1.copy(), self.rot0.copy()
        self.rot0[p] = mat_quat(turn_y(face) @ quat_mat(self.rot0[p]))
        pel = turn_y(face) @ self.off0[p]
        self.start = np.array([self.stand[0] + pel[0], self.off0[p][1], self.stand[2] + pel[2]])
        self.off0[p], self.off1[p] = self.start, self.hip
        self.R0, self.P0 = r.world(self.off0, self.rot0)
        self.R1, self.P1 = r.world(self.off1, self.rot1)
        self.size, self.ankle = self.start[1] / .95, self.P0[body.i["foot_l"]][1]


def feet(pl, k, x, first, falls, end):
    """falls: (lifts at, lands at, place, heading, height of the swing). first: (place, heading)."""
    place, yaw = np.array(first[0], float), first[1]
    way, turn, heel = [(0, place)], [(0, yaw)], [(0, 0)]
    for t0, t1, to, deg, lift in falls:
        to = np.array(to, float)
        way += [(t0, place), (t0 * .5 + t1 * .5, (place + to) / 2 + [0, lift + abs(to[1] - place[1]) * .35, 0]), (t1, to)]
        turn += [(t0, yaw), (t1, deg)]
        heel += [(t0 - .10, 0), (t0 + .06, 24), (t1 - .10, -4), (t1, 0)]
        place, yaw = to, deg
    k["foot_" + x] = Track(*way, (end, place))
    k["foot_yaw_" + x] = Track(*turn, (end, yaw))
    k["heel_" + x] = Track(*[q for q in heel if q[0] >= 0], (end, 0))


def shifted(by):
    """Tracks whose keys after the first half second come later: the extra steps of somebody who waits farther from the door."""
    return lambda *keys: Track(*[(t + by if t > .5 else t, v) for t, v in keys])


def enter(pl):
    P0, P1, H, i, sc, a, d = pl.P0, pl.P1, pl.hip, pl.b.i, pl.size, pl.ankle, pl.d
    far = pl.stand[0] < -2.0
    by = 1.0 if far else 0.0
    T, end, face, side, z = shifted(by), 6.4 + by, pl.face, d.AISLE, d.DOOR_Z
    k = base_tracks(pl, end, True)
    f, g, hand = (lambda x: P0[i["foot_" + x]]), (lambda x: P1[i["foot_" + x]]), (lambda x, P: P[i["hand_" + x]])
    on = lambda x, zz: (x, d.ground(x) + a, zz)
    y0, y1, y2, y3 = pl.start[1], d.ground(-1.02), d.ground(-.72), d.ground(-.16)
    late = lambda falls: [(t0 + by, t1 + by, *rest) for t0, t1, *rest in falls]
    feet(pl, k, "r", (f("r"), face), ([(.85, 1.35, (-1.72, a, z + .09), 90, .07)] if far else []) + late([(1.05, 1.50, on(-1.02, z + .09), 90, .10), (2.05, 2.50, on(-.16, z + .06), 85, .09), (3.10, 3.55, on(side - .02, H[2] + .06), 25, .10), (4.55, 5.05, g("r"), 0, .06)]), end)
    feet(pl, k, "l", (f("l"), face), ([(1.40, 1.90, (-1.66, a, z - .10), 90, .07)] if far else []) + late([(1.55, 2.00, on(-.72, z - .09), 90, .12), (2.60, 3.05, on(side + .03, H[2] + .34), 45, .10), (3.70, 4.35, on(H[0] + .14, H[2] + .43), 5, .09), (4.75, 5.10, g("l"), 0, .02)]), end)
    k["hips"] = T((0, pl.start), (.85, (max(pl.start[0], -1.76) + .02, y0 - .01, z)), (1.50, (-1.42, y0 + .16, z)), (2.0, (-.92, y0 + (y1 + y2) / 2 - .03, z)), (2.5, (-.42, y0 + (y2 + y3) / 2 - .01, z + .02)), (3.05, (.04, y0 + y3 + .02, H[2] + .20)), (3.55, (side + .04, y0 + d.CAB - .04, H[2] + .14)),
                  (4.05, (H[0] - .20, H[1] + .22 * sc, H[2] + .05)), (4.45, (H[0] - .06, H[1] + .055, H[2] + .015)), (4.85, H + [-.01, .006, .0]), (5.3, H), (6.4, H))
    k["yaw"] = T((0, face), (2.4, face), (3.05, 58), (3.55, 26), (4.1, 8), (4.7, 2), (5.2, 0), (6.4, 0))
    k["tilt"] = T((0, 0), (3.5, 0), (4.55, .9), (5.0, 1), (6.4, 1))
    k["seated"] = T((0, 0), (3.3, 0), (4.4, .65), (5.3, 1), (6.4, 1))
    k["same"] = T((0, 1), (.9, 1), (1.2, .3), (3.3, .3), (3.8, 0), (4.6, .3), (5.2, 1), (6.4, 1))
    k["knees"] = T((0, 0), (3.5, .05), (4.1, .22), (4.7, .08), (5.2, 0), (6.4, 0))
    k["bow"] = T((0, 0), (1.0, 5), (1.6, 9), (2.6, 4), (3.5, 7), (4.0, 21), (4.45, 14), (5.1, 2), (5.5, 0), (6.4, 0))
    k["side"] = T((0, 0), (3.5, 0), (4.05, -6), (4.6, 2), (5.2, 0), (6.4, 0))
    k["head_bow"] = T((0, 0), (.6, 6), (1.3, 14), (2.2, 6), (3.3, 16), (4.2, 12), (5.2, 0), (6.4, 0))
    k["head_side"] = T((0, 0), (6.4, 0))
    for x, t0, t1 in (("l", 3.9, 5.1), ("r", 4.6, 5.1)):
        k["turn_" + x] = T((0, 0), (t0, 0), (t1, 1), (6.4, 1))
    # the right hand takes the rail by the door, the left one goes ahead to the wheel
    grab = np.array(d.GRAB)
    k["hand_r"] = T((0, hand("r", P0)), (1.0, grab), (1.9, grab), (2.6, grab * .3 + hand("r", P1) * .7 + [0, .1, 0]), (4.3, hand("r", P1)), (6.4, hand("r", P1)))
    k["reach_r"] = T((0, 0), (.75, 0), (1.25, 1), (1.75, 1), (2.15, 0), (4.0, 0), (4.6, .8), (5.4, .5), (6.0, 0), (6.4, 0))
    k["curl_r"] = T((0, 0), (1.1, 0), (1.3, .9), (1.7, .9), (2.0, 0), (6.4, 0))
    k["hand_l"] = T((0, hand("l", P1)), (6.4, hand("l", P1)))
    k["reach_l"] = T((0, 0), (2.9, 0), (3.5, 1), (4.6, 1), (5.8, 0), (6.4, 0))
    k["curl_l"] = T((0, 0), (3.3, 0), (3.55, .8), (4.6, .8), (5.6, 0), (6.4, 0))
    return k, end, 0.0, 4.9 + by, lambda t: 0.0


def leave(pl):
    P0, P1, H, i, sc, a, d = pl.P0, pl.P1, pl.hip, pl.b.i, pl.size, pl.ankle, pl.d
    far = pl.stand[0] < -2.0
    side, z, face, end = d.AISLE, d.DOOR_Z, pl.face, 7.2 if far else 6.2  # face -90: out of the door
    k = base_tracks(pl, end, False)
    f, g, hand = (lambda x: P0[i["foot_" + x]]), (lambda x: P1[i["foot_" + x]]), (lambda x, P: P[i["hand_" + x]])
    on = lambda x, zz: (x, d.ground(x) + a, zz)
    y0, y1, y2, y3 = pl.start[1], d.ground(-1.18), d.ground(-.74), d.ground(-.28)
    last_l = [(3.95, 4.45, (-1.68, a, z - .10), -90, .06), (5.05, 5.50, f("l"), face, .06)] if far else [(3.95, 4.45, f("l"), face, .06)]
    last_r = [(4.50, 5.00, (-2.05, a, z + .09), -90, .07), (5.55, 5.95, f("r"), face, .05)] if far else [(4.50, 5.00, f("r"), face, .06)]
    feet(pl, k, "r", (g("r"), 0), [(.75, 1.25, on(side, H[2] + .22), -28, .07), (2.40, 2.85, on(-.28, z + .08), -88, .08), (3.45, 3.90, on(-1.18, z + .09), -90, .08)] + last_r, end)
    feet(pl, k, "l", (g("l"), 0), [(1.45, 2.05, on(side + .03, H[2] + .02), -50, .10), (2.92, 3.37, on(-.74, z - .09), -90, .08)] + last_l, end)
    k["hips"] = Track((0, H), (.5, H + [0, .003, .01]), (1.1, H + [-.06, .035, .02]), (1.55, (H[0] - .20, H[1] + .23 * sc, H[2] + .09)), (2.05, (side, y0 + d.CAB - .05, H[2] + .10)), (2.45, (side - .10, y0 + d.CAB - .06, H[2] + .10)), (2.90, (-.26, y0 + y3 - .02, z)), (3.40, (-.68, y0 + (y2 + y3) / 2 - .02, z)), (3.90, (-1.12, y0 + (y1 + y2) / 2 - .04, z)),
                      (4.45, (-1.52, y0 + .09, z)), *([(5.0, (-1.88, y0 - .01, z)), (5.5, pl.start + [.10, 0, 0]), (6.0, pl.start)] if far else [(4.80, pl.start + [.12, .0, 0]), (5.2, pl.start)]), (end, pl.start))
    k["yaw"] = Track((0, 0), (.9, -3), (1.4, -20), (2.0, -48), (2.7, -86), (3.2, -90), (end, face))
    k["tilt"] = Track((0, 1), (.8, 1), (1.7, .1), (2.0, 0), (end, 0))
    k["seated"] = Track((0, 1), (.6, 1), (1.4, .6), (2.2, 0), (end, 0))
    k["same"] = Track((0, 1), (.6, 1), (1.1, .2), (2.2, .2), (4.4, .3), (end - 1.2, 1), (end, 1))
    k["knees"] = Track((0, 0), (1.2, .15), (1.8, .10), (2.4, 0), (end, 0))
    k["bow"] = Track((0, 0), (.7, 8), (1.3, 24), (1.8, 16), (2.4, 5), (3.8, 8), (4.5, 6), (5.2, 0), (end, 0))
    k["side"] = Track((0, 0), (1.4, -4), (2.2, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (1.5, 10), (2.3, 14), (3.3, 8), (4.0, 18), (4.8, 6), (5.4, 0), (end, 0))
    k["head_side"] = Track((0, 0), (end, 0))
    for x, t0, t1 in (("r", .75, 1.25), ("l", 1.45, 2.05)):
        k["turn_" + x] = Track((0, 1), (t0, 1), (t1, 0), (end, 0))
    grab = np.array(d.GRAB)  # now at the left hand
    k["hand_l"] = Track((0, hand("l", P1)), (2.0, hand("l", P1)), (3.0, grab), (end, grab))
    k["reach_l"] = Track((0, 0), (.6, .6), (1.5, .8), (2.1, 0), (2.9, 0), (3.35, 1), (4.0, 1), (4.45, 0), (end, 0))
    k["curl_l"] = Track((0, 0), (.6, .7), (1.5, .7), (2.0, 0), (3.2, .1), (3.4, .9), (3.95, .9), (4.2, 0), (end, 0))
    k["hand_r"] = Track((0, hand("r", P1)), (end, hand("r", P1)))
    k["reach_r"] = Track((0, 0), (.4, .4), (1.0, 0), (end, 0))
    return k, end, .6, end - 1.2, lambda t: 0.0


def job(what):
    name, who = what
    d = importlib.import_module("buses." + name)
    nodes = pickle.load(open(WORK + name + "_solid.pkl", "rb"))[0]
    body, out = Body(who), []
    for way, plan, face in (("enter", enter, 90), ("exit", leave, -90)):
        pl = Walk(body, d, nodes, face)
        pl.R_rest = None
        t, r, hips, info, worst = play(pl, plan(pl), way)
        out.append((f"{way}_driver_{who}", t, r, hips, dict(door="door_bus_1", door_opens_at=info["open"], door_closes_at=info["close"], length=info["length"], faces_deg=face, seated="cabDrive"), worst))
    return out


if __name__ == "__main__":
    t0, name = time.time(), sys.argv[1]
    done = [c for who in "mf" for c in job((name, who))]
    for clip, _, _, _, _, (hand, leg, _) in done:
        print(f"{clip:18} hand short {hand * 100:4.1f}  leg short {leg * 100:4.1f} cm")
    json.dump({c[0]: c[4] for c in done}, open(WORK + name + "_boarding.json", "w"))
    pickle.dump([c[:4] for c in done], open(WORK + name + "_clips.pkl", "wb"))
    G.write(name, Rider("m"), [c[:4] for c in done])
    print(round(time.time() - t0, 1), "s")
