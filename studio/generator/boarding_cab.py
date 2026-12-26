"""People climbing into a high cab and down again: boarding.glb of the cab-over trucks. Two steps before the wheel, a rail behind the door, a handle at the pillar.
python boarding_cab.py NAME [driver] [front]"""
import importlib, json, os, pickle, sys, time
import numpy as np
import paths
import boarding
import boarding_check
from boarding import DOOR, Body, Plan, Track, around, base_tracks, best, cloud, shell, smooth, write
from riders import Rider

WORK = paths.WORK
SEATS = {"driver": ("door_fl", "cabDrive"), "front": ("door_fr", "cabRide")}
boarding.CLIP.update({k: v[1] for k, v in SEATS.items()})
STEP_1, STEP_2, STEP_X, STEP_Z = .468, .706, .945, 3.720


class Ways:
    """Tracks for one person; x counts outward from the middle of the vehicle, z along it."""

    def __init__(self, pl, places):
        self.pl, s = pl, pl.s
        self.at = lambda x, y, z: np.array([s * x, y, z])
        self.foot = lambda x, P: P[pl.b.i["foot_" + x]]
        self.k = base_tracks(pl, 0, True)
        self.spots = {k: places[k] * [s, 1, 1] for k in ("grab", "grab_high", "pillar", "pillar_low")}
        self.near = places[SEATS[pl.seat][0]]["pull_near"]
        self.y0, self.a = pl.start[1], pl.ankle
        self.floor = pl.d.FLOOR + .008 + pl.ankle

    def rail(self, t):
        """The hand on the rail behind the door climbs along with the shoulders."""
        a, c = self.spots["grab"], self.spots["grab_high"]
        return a + (c - a) * np.clip((self.k["hips"](t)[1] + .36 * self.pl.size - a[1]) / (c[1] - a[1]), 0, 1)

    def pillar(self, t):
        return self.spots["pillar_low"] + (self.spots["pillar"] - self.spots["pillar_low"]) * smooth((self.k["hips"](t)[1] - 1.05) / .45)

    def pull(self, t, share):
        """On the inside of the door: ahead while it stands open, further back once it is shut."""
        p = self.pl
        return p.door_point(p.pull * share + self.near * (1 - share), share)

    def walk(self, x, first, *moves):
        """moves: (from when, until when, place, how high it is lifted)"""
        keys, last = [(0, first)], first
        for t0, t1, q, lift in moves:
            up = max(last[1], q[1]) + lift
            mid = (last * .5 + q * .5) * [1, 0, 1] + np.array([0, up, 0])
            keys += [(t0, last), ((t0 + t1) / 2, mid), (t1, q)]
            last = q
        self.k["foot_" + x] = Track(*keys, (9, last))

    def hand(self, x, end, places_, shares):
        """places_: function of time; shares: keys of reach and of curl"""
        self.k["hand_" + x] = Track(*[(t, places_(t)) for t in np.arange(0, end + .001, .05)])
        self.k["reach_" + x], self.k["curl_" + x] = Track(*shares[0]), Track(*shares[1])


def enter(pl, places):
    w = Ways(pl, places)
    k, at, s, o, n, H, y0 = w.k, w.at, pl.s, pl.o, pl.n, pl.hip, w.y0
    P0, P1, i = pl.P0, pl.P1, pl.b.i
    o0, c0, end = .70, 4.38, 5.9
    door = lambda t: smooth((t - o0) / DOOR) - smooth((t - c0) / DOOR)
    hx, hz = abs(H[0]), H[2]
    k["hips"] = Track((0, pl.start), (.60, pl.start + at(0, -.008, .02)), (1.15, pl.start + at(.02, -.010, .05)), (1.60, at(1.46, y0 * .985, 3.04)), (1.95, at(1.39, y0 * .975, 3.31)), (2.32, at(1.30, y0 * .975 + .02, 3.42)), (2.54, at(1.24, y0 * .98 + .16, 3.45)), (2.85, at(1.19, STEP_1 + y0 * .945, 3.46)),
                      (3.15, at(1.17, STEP_1 + y0 * .965, 3.46)), (3.52, at(1.13, STEP_2 + y0 * .935, 3.46)), (3.85, at(1.00, STEP_2 + y0 * .955, 3.42)), (4.20, at(.84, max(STEP_2 + y0 * .90, H[1] + .10), 3.36)), (4.60, at(.70, H[1] + .085, hz + .08)), (5.00, at(hx + .06, H[1] + .015, hz + .02)), (5.35, H), (end, H))
    k["yaw"] = Track((0, pl.face), (1.2, pl.face), (1.7, -70 * s), (2.2, pl.face), (3.6, pl.face), (4.05, -62 * s), (4.5, -22 * s), (4.95, 0), (end, 0))
    k["tilt"] = Track((0, 0), (3.9, 0), (4.85, 1), (end, 1))
    k["seated"] = Track((0, 0), (3.7, 0), (4.6, .72), (5.2, .95), (5.5, 1), (end, 1))
    k["same"] = Track((0, 1), (1.05, 1), (1.4, 0), (4.8, 0), (5.4, 1), (end, 1))
    far = 1 + 5.5 * max(0, 1 - pl.size)  # shorter arms lean out further for the door
    k["bow"] = Track((0, 0), (.5, 3), (1.4, 5), (2.1, 16), (2.7, 14), (3.2, 16), (3.6, 24), (3.95, 36), (4.25, 34), (4.6, 24 * far), (5.0, 13 * far), (5.55, 0), (end, 0))
    k["side"] = Track((0, 0), (3.9, 0), (4.35, 17 * s * far), (4.75, 20 * s * far), (5.1, 12 * s * far), (5.55, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.45, 10), (1.3, 8), (2.0, 14), (2.7, -4), (3.4, 4), (3.95, 22), (4.4, 12), (4.9, 4), (5.5, 0), (end, 0))
    k["head_side"] = Track((0, 0), (end, 0))
    w.walk(o, w.foot(o, P0), (1.28, 1.56, at(1.46, w.a, 3.34), .07), (1.98, 2.34, at(STEP_X, STEP_1 + w.a, STEP_Z + .075), .05), (3.10, 3.46, at(STEP_X, STEP_2 + w.a, STEP_Z + .075), .06), (3.98, 4.62, w.foot(o, P1), .13))
    w.walk(n, w.foot(n, P0), (1.54, 1.82, at(1.44, w.a, 3.10), .07), (2.36, 2.86, at(STEP_X, STEP_2 + w.a, STEP_Z - .075), .06), (3.62, 4.06, at(.56, w.floor, 3.52), .09), (4.42, 4.80, w.foot(n, P1), .03))
    for x, t0, t1 in ((o, 4.05, 4.65), (n, 3.7, 4.8)):
        k["turn_" + x] = Track((0, 0), (t0, 0), (t1, 1), (end, 1))
    k["foot_yaw_" + o] = Track((0, pl.face), (1.28, pl.face), (1.56, -78 * s), (1.98, pl.face), (3.98, pl.face), (4.62, 0), (end, 0))
    k["foot_yaw_" + n] = Track((0, pl.face), (3.62, pl.face), (4.06, -45 * s), (4.42, -45 * s), (4.80, 0), (end, 0))
    k["heel_" + o] = Track((0, 0), (1.22, 0), (1.36, 18), (1.56, 0), (1.92, 0), (2.08, 24), (2.34, 6), (3.0, 14), (3.2, 26), (3.46, 4), (3.85, 10), (4.12, 26), (4.62, 0), (end, 0))
    k["heel_" + n] = Track((0, 0), (1.48, 0), (1.62, 18), (1.82, 0), (2.28, 22), (2.52, 34), (2.86, 6), (3.5, 14), (3.74, 28), (4.06, 0), (end, 0))
    k["knees"] = Track((0, 0), (1.9, 0), (2.7, .15), (3.9, .20), (4.4, .30), (4.9, .05), (end, 0))

    def by_door(t):
        d = door(t)
        g, h = smooth((t - 1.52) / .62), smooth((t - 3.72) / .46)
        q = around(pl, pl.door_point(pl.handle, d), w.pillar(t), g, d)
        return q * (1 - h) + w.pull(t, d) * h
    w.hand(o, end, by_door, (((0, 0), (.12, 0), (.58, 1), (1.02, 1), (1.24, 0), (1.95, 0), (2.46, 1), (3.70, 1), (3.92, .8), (4.22, 1), (5.25, 1), (5.7, 0), (end, 0)), ((0, 0), (.42, 0), (.62, 1), (1.00, 1), (1.14, .1), (2.3, .1), (2.48, 1), (3.66, 1), (3.85, .1), (4.18, .9), (5.22, .9), (5.5, 0), (end, 0))))
    rest = P1[i["hand_" + n]]
    lap = lambda t: P0[i["hand_" + n]] * (1 - smooth((t - 1.6) / .5)) + w.rail(t) * smooth((t - 1.6) / .5) if t < 3 else w.rail(t) * (1 - smooth((t - 3.95) / .6)) + rest * smooth((t - 3.95) / .6)
    w.hand(n, end, lap, (((0, 0), (1.62, 0), (2.10, 1), (3.95, 1), (4.35, .5), (4.8, 0), (end, 0)), ((0, 0), (1.95, 0), (2.14, 1), (3.90, 1), (4.1, 0), (end, 0))))
    return k, end, o0, c0, door


def leave(pl, places):
    w = Ways(pl, places)
    k, at, s, o, n, H, y0 = w.k, w.at, pl.s, pl.o, pl.n, pl.hip, w.y0
    P0, P1, i = pl.P0, pl.P1, pl.b.i
    o0, c0, end = .55, 4.95, 6.6
    door = lambda t: smooth((t - o0) / DOOR) - smooth((t - c0) / DOOR)
    hx, hz = abs(H[0]), H[2]
    k["hips"] = Track((0, H), (.5, H + at(0, .002, .005) * [1, 1, 0] + [0, 0, .004]), (1.15, at(hx + .04, H[1] + .012, hz + .02)), (1.60, at(hx + .13, H[1] + .10, hz + .08)), (2.00, at(.80, max(STEP_2 + y0 * .92, H[1] + .12), 3.36)), (2.42, at(1.04, STEP_2 + y0 * .93, 3.43)), (2.80, at(1.15, STEP_2 + y0 * .84, 3.46)),
                      (3.12, at(1.18, STEP_1 + y0 * .92, 3.46)), (3.35, at(1.22, STEP_1 + y0 * .88, 3.45)), (3.70, at(1.32, y0 * .96 + .03, 3.42)), (4.05, at(1.44, y0 * .965, 3.26)), (4.42, pl.start * .6 + at(1.52, y0 * .97, 3.10) * .4), (4.85, pl.start + at(.05, -.012, .0)), (5.50, pl.start + at(.04, -.008, .0)), (6.0, pl.start), (end, pl.start))
    k["yaw"] = Track((0, 0), (1.1, 4 * s), (1.6, -24 * s), (2.1, -70 * s), (2.5, pl.face), (3.8, pl.face), (4.3, -66 * s), (4.9, -56 * s), (5.5, -60 * s), (6.1, pl.face), (end, pl.face))
    k["tilt"] = Track((0, 1), (1.2, 1), (2.3, 0), (end, 0))
    k["seated"] = Track((0, 1), (.4, 1), (1.3, .85), (1.8, .45), (2.4, 0), (end, 0))
    k["same"] = Track((0, 1), (.7, 1), (1.2, 0), (5.4, 0), (6.1, 1), (end, 1))
    k["bow"] = Track((0, 0), (.5, 6), (1.1, 10), (1.6, 24), (2.0, 36), (2.4, 36), (2.8, 24), (3.2, 15), (3.7, 14), (4.1, 6), (5.0, 7), (5.7, 0), (end, 0))
    k["side"] = Track((0, 0), (.55, 7 * s), (1.05, 9 * s), (1.6, 2 * s), (2.2, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.5, 6), (1.2, 4), (1.9, 18), (2.4, 20), (2.9, 16), (3.5, 24), (4.1, 8), (5.0, 8), (5.8, 0), (end, 0))
    k["head_side"] = Track((0, 0), (end, 0))
    w.walk(o, w.foot(o, P1), (1.18, 1.62, at(.84, w.floor, 3.62), .06), (2.05, 2.50, at(STEP_X, STEP_2 + w.a, STEP_Z + .075), .06), (3.30, 3.72, at(1.32, w.a, 3.50), .10), (4.42, 4.78, w.foot(o, P0), .07))
    w.walk(n, w.foot(n, P1), (1.55, 1.90, at(.58, w.floor, 3.50), .04), (2.62, 3.12, at(STEP_X, STEP_1 + w.a, STEP_Z - .075), .12), (3.74, 4.02, at(1.40, w.a, 3.24), .08), (4.06, 4.42, w.foot(n, P0), .07))
    for x, t0, t1 in ((o, 1.15, 1.7), (n, 1.5, 2.0)):
        k["turn_" + x] = Track((0, 1), (t0, 1), (t1, 0), (end, 0))
    k["foot_yaw_" + o] = Track((0, 0), (1.18, 0), (1.62, -40 * s), (2.05, -40 * s), (2.50, pl.face), (4.42, pl.face), (4.78, -62 * s), (5.7, -62 * s), (6.0, pl.face), (end, pl.face))
    k["foot_yaw_" + n] = Track((0, 0), (1.55, 0), (1.90, -60 * s), (2.62, -70 * s), (3.12, pl.face), (end, pl.face))
    k["heel_" + o] = Track((0, 0), (2.0, 10), (2.25, 24), (2.50, 14), (3.2, 20), (3.5, 24), (3.72, 0), (4.42, 0), (4.58, 18), (4.78, 0), (end, 0))
    k["heel_" + n] = Track((0, 0), (2.5, 12), (2.85, 26), (3.12, 14), (3.7, 18), (3.9, 22), (4.08, 0), (4.24, 16), (4.42, 0), (end, 0))
    k["knees"] = Track((0, 0), (1.2, .20), (1.8, .30), (2.4, .20), (3.4, .15), (3.9, 0), (end, 0))

    def by_door(t):
        d = door(t)
        g, h, q = smooth((t - .62) / .30), smooth((t - 1.30) / .55), smooth((t - 3.75) / .85)
        inner = pl.door_point(pl.release, d) * (1 - g) + w.pull(t, d) * g
        a = inner * (1 - h) + w.pillar(t) * h
        edge = pl.door_point(pl.edge + at(.03, -.18, .02), d)
        return a * (1 - q) + edge * q
    w.hand(o, end, by_door, (((0, 0), (.06, 0), (.48, 1), (.74, 1), (1.02, .45), (1.45, .5), (2.0, 1), (3.50, 1), (3.85, 0), (4.50, 0), (5.0, 1), (5.65, 1), (6.2, 0), (end, 0)), ((0, 0), (.35, .1), (.55, .8), (1.1, .8), (1.4, .1), (1.92, 1), (3.45, 1), (3.7, .1), (4.9, .1), (5.1, .3), (5.6, .2), (6.1, 0), (end, 0))))
    hold = P1[i["hand_" + n]]
    lap = lambda t: hold * (1 - smooth((t - 1.55) / .7)) + w.rail(t) * smooth((t - 1.55) / .7) if t < 3.4 else w.rail(t) * (1 - smooth((t - 3.75) / .6)) + P0[i["hand_" + n]] * smooth((t - 3.75) / .6)
    w.hand(n, end, lap, (((0, 0), (1.5, 0), (2.25, 1), (3.72, 1), (4.35, 0), (end, 0)), ((0, 0), (2.1, 0), (2.28, 1), (3.68, 1), (3.9, 0), (end, 0))))
    return k, end, o0, c0, door


def job(what):
    name, seat, who = what
    d = importlib.import_module("bodies." + name)
    nodes, groups = pickle.load(open(WORK + name + "_close.pkl", "rb"))[:2]
    places = pickle.load(open(WORK + name + "_places.pkl", "rb"))
    door, clip = SEATS[seat]
    own = (door, door.replace("door", "glass"))
    solid, corners = dict(body=shell(groups, 2500), door=cloud(groups, lambda n, m: n in own, 4000)), np.concatenate([q[0] for (n, _), q in groups.items() if n in own])
    pl = Plan(Body(who), d, seat, nodes, places)
    out, metal = [], boarding_check.solids(f"{paths.VEHICLES}models/{name}/close.glb", door)
    for way, plan in (("enter", enter), ("exit", leave)):
        t, r, h, info, worst = best(pl, lambda: plan(pl, places), way, solid, corners, metal, door, sill=False)
        out.append((f"{way}_{seat}_{who}", t, r, h, dict(door=door, door_opens_at=info["open"], door_closes_at=info["close"], length=info["length"], faces_deg=pl.face, seated=clip), worst))
    return out


def build(name, seats):
    """Each seat keeps its own share, so that the two can be made apart; the file is written from all that are there."""
    from multiprocessing import Pool
    with Pool(4) as pool:
        parts = pool.map(job, [(name, seat, who) for seat in seats for who in "mf"], chunksize=1)
    for k, seat in enumerate(seats):
        done = [c for part in parts[2 * k:2 * k + 2] for c in part]
        for clip, _, _, _, _, (hand, leg, touch) in done:
            print(f"{clip:18} hand short {hand * 100:4.1f}  leg short {leg * 100:4.1f}  touch {touch * 100:4.1f} cm")
        pickle.dump(done, open(f"{WORK}{name}_boarding_{seat}.pkl", "wb"))
    files = [f"{WORK}{name}_boarding_{seat}.pkl" for seat in SEATS]
    if all(os.path.exists(f) for f in files):
        done = [c for f in files for c in pickle.load(open(f, "rb"))]
        json.dump({c[0]: c[4] for c in done}, open(WORK + name + "_boarding.json", "w"))
        pickle.dump([c[:4] for c in done], open(WORK + name + "_clips.pkl", "wb"))
        write(name, Rider("m"), [c[:4] for c in done])


if __name__ == "__main__":
    t0 = time.time()
    build(sys.argv[1], sys.argv[2:] or list(SEATS))
    print(round(time.time() - t0, 1), "s")
