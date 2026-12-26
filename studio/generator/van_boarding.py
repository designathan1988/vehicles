"""Into and out of a cab at van height: open, a foot on the floor behind the wheel, up and sideways onto the seat, legs round its front edge, shut."""
import numpy as np
from boarding import DOOR, Track, around, base_tracks, smooth


def enter(pl):
    s, o, n, i, H, sc = pl.s, pl.o, pl.n, pl.b.i, pl.hip, pl.size
    P0, P1, z = pl.P0, pl.P1, pl.hip[2]
    sx = lambda x, y, zz: np.array([s * x, y, zz])
    k = base_tracks(pl, 0, True)
    o0, c0 = .70, 3.25
    door = lambda t: smooth((t - o0) / DOOR) - smooth((t - c0) / DOOR)
    end = 5.2
    f = lambda x, P: P[i["foot_" + x]]
    floor_y, y0 = pl.d.FLOOR + pl.ankle, pl.start[1]
    up = max(y0 * 1.02, H[1] + .085)
    k["hips"] = Track((0, pl.start), (.55, pl.start + sx(.0, -.012, .015)), (1.10, pl.start + sx(.01, -.015, .06)), (1.75, sx(1.27, y0 * .985, z - .24)), (2.15, sx(1.19, y0 * .97, z - .10)), (2.62, sx(1.00, up, z - .03)), (2.95, sx(.80, H[1] + .105, z)), (3.25, sx(.62, H[1] + .055, z + .005)), (3.65, H + sx(.055, .012, .0)), (4.2, H + sx(.01, .0, 0)), (4.7, H), (end, H))
    k["yaw"] = Track((0, pl.face), (1.05, pl.face), (1.80, -52 * s), (2.40, -26 * s), (2.95, -4 * s), (3.40, 12 * s), (4.0, 6 * s), (4.6, 0), (end, 0))
    k["tilt"] = Track((0, 0), (2.35, 0), (3.40, .92), (3.95, 1), (end, 1))
    k["seated"] = Track((0, 0), (2.30, 0), (3.50, .72), (4.55, .9), (4.8, 1), (end, 1))
    k["same"] = Track((0, 1), (.9, 1), (1.3, 0), (4.2, 0), (4.8, 1), (end, 1))
    k["bow"] = Track((0, 0), (.5, 4), (1.75, 8), (2.35, 18), (2.70, 22), (3.05, 16), (3.40, 8), (3.9, 4), (4.6, 0), (end, 0))
    k["side"] = Track((0, 0), (2.1, 0), (2.60, -8 * s), (2.90, -12 * s), (3.15, 4 * s), (3.55, 14 * s), (4.0, 6 * s), (4.6, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.45, 14), (1.2, 10), (2.35, 16), (2.75, 14), (3.35, 0), (3.75, 6), (4.85, 0), (end, 0))
    k["head_side"] = Track((0, 0), (2.1, 0), (2.60, -8 * s), (3.0, -8 * s), (3.5, 0), (end, 0))
    ground, step = sx(1.18, pl.ankle, z - .02), sx(.815, floor_y, z + .085)
    k["foot_" + o] = Track((0, f(o, P0)), (1.14, f(o, P0)), (1.32, (f(o, P0) + ground) / 2 + [0, .085, 0]), (1.52, ground), (2.72, ground), (2.90, ground + sx(-.06, .20, .04)), (3.10, sx(.96, floor_y + .16, z + .07)), (3.32, sx(.76, floor_y + .15, z + .20)), (3.58, sx(.62, floor_y + .09, z + .345)), (3.90, f(o, P1) + [0, .012, -.02]), (4.05, f(o, P1)), (end, f(o, P1)))
    near = sx(1.25, pl.ankle, z - .25)
    k["foot_" + n] = Track((0, f(n, P0)), (1.42, f(n, P0)), (1.60, (f(n, P0) + near) / 2 + [0, .07, 0]), (1.78, near), (1.86, near), (2.06, near * .5 + step * .5 + [s * .04, .16, 0]), (2.22, step + sx(.07, .12, -.02)), (2.40, step), (3.15, step), (3.32, sx(.70, floor_y + .11, z + .30)), (3.52, sx(.50, floor_y + .09, z + .42)), (3.80, f(n, P1)), (end, f(n, P1)))
    for x, t0, t1 in ((o, 2.80, 3.9), (n, 2.0, 3.8)):
        k["turn_" + x] = Track((0, 0), (t0, 0), (t1, 1), (end, 1))
    k["foot_yaw_" + o] = Track((0, pl.face), (1.14, pl.face), (1.52, -46 * s), (2.80, -30 * s), (3.70, 0), (end, 0))
    k["foot_yaw_" + n] = Track((0, pl.face), (1.42, pl.face), (1.78, -56 * s), (1.90, -50 * s), (2.40, -24 * s), (3.40, 0), (end, 0))
    k["heel_" + o] = Track((0, 0), (1.05, 0), (1.24, 18), (1.52, 0), (2.60, 0), (2.84, 30), (3.30, 4), (3.9, 0), (end, 0))
    k["heel_" + n] = Track((0, 0), (1.34, 0), (1.52, 20), (1.78, 0), (1.82, 0), (1.98, 30), (2.24, 6), (2.42, 0), (end, 0))
    k["knees"] = Track((0, 0), (1.5, .05), (2.35, .20), (3.05, .30), (3.55, .25), (4.15, .05), (end, 0))
    hand = []
    for t in np.arange(0, end + .001, .05):
        a, b_ = pl.door_point(pl.handle, door(t)), pl.door_point(pl.pull, door(t))
        hand.append((t, around(pl, a, b_, smooth((t - 1.38) / .60), door(t))))
    k["hand_" + o] = Track(*hand)
    k["reach_" + o] = Track((0, 0), (.12, .0), (.58, 1), (1.02, 1), (1.24, 0), (2.00, 0), (2.45, .8), (2.80, .9), (3.10, 1), (4.12, 1), (4.75, 0), (end, 0))
    k["curl_" + o] = Track((0, 0), (.42, 0), (.62, 1), (1.00, 1), (1.14, .1), (2.30, .1), (2.50, .9), (4.10, .9), (4.4, 0), (end, 0))
    hold = P1[i["hand_" + n]] + (np.array([0, .0, .06]) if pl.seat == "driver" else np.array([0, .10, .20]))
    k["hand_" + n] = Track((0, P0[i["hand_" + n]]), (1.7, P0[i["hand_" + n]] + sx(-.15, .15, .3)), (2.45, hold + sx(.10, .05, 0)), (3.1, hold), (end, hold))
    k["reach_" + n] = Track((0, 0), (1.65, 0), (2.45, .85), (3.2, .8), (4.4, 0), (end, 0))
    return k, end, o0, c0, door


def leave(pl):
    s, o, n, i, H, sc = pl.s, pl.o, pl.n, pl.b.i, pl.hip, pl.size
    P0, P1, z = pl.P0, pl.P1, pl.hip[2]
    sx = lambda x, y, zz: np.array([s * x, y, zz])
    k = base_tracks(pl, 0, False)
    o0, c0 = .55, 4.10
    door = lambda t: smooth((t - o0) / DOOR) - smooth((t - c0) / DOOR)
    end = 5.6
    f = lambda x, P: P[i["foot_" + x]]
    floor_y, y0 = pl.d.FLOOR + pl.ankle, pl.start[1]
    k["hips"] = Track((0, H), (.4, H + sx(.01, .002, 0)), (1.2, H + sx(.04, .006, .0)), (1.70, H + sx(.17, .045, .0)), (2.10, sx(.82, H[1] + .085, z - .01)), (2.50, sx(1.04, max(y0 * .97, H[1] + .02), z - .06)), (2.90, sx(1.20, y0 * .93, z - .14)), (3.35, sx(1.27, y0 * .985, z - .28)), (3.72, pl.start * .6 + sx(1.32, y0 * .98, z - .45) * .4), (4.05, pl.start + sx(.05, -.012, 0)), (4.60, pl.start + sx(.04, -.008, 0)), (5.10, pl.start), (end, pl.start))
    k["yaw"] = Track((0, 0), (.6, 4 * s), (1.3, 12 * s), (1.9, 6 * s), (2.4, -12 * s), (2.9, -30 * s), (3.5, -52 * s), (4.05, -56 * s), (4.6, -60 * s), (5.2, pl.face), (end, pl.face))
    k["tilt"] = Track((0, 1), (1.4, 1), (2.6, 0), (end, 0))
    k["seated"] = Track((0, 1), (.4, 1), (1.4, .85), (2.1, .5), (2.8, 0), (end, 0))
    k["same"] = Track((0, 1), (.7, 1), (1.1, 0), (4.5, 0), (5.1, 1), (end, 1))
    k["bow"] = Track((0, 0), (.5, 5), (1.3, 8), (1.9, 16), (2.4, 20), (2.8, 16), (3.3, 7), (3.9, 5), (4.6, 6), (5.2, 0), (end, 0))
    k["side"] = Track((0, 0), (.5, 6 * s), (1.15, 10 * s), (1.6, 2 * s), (2.1, -10 * s), (2.5, -10 * s), (3.0, 0), (end, 0))
    k["head_bow"] = Track((0, 0), (.5, 8), (1.2, 4), (2.0, 14), (2.5, 14), (3.0, 6), (4.3, 10), (5.2, 0), (end, 0))
    k["head_side"] = Track((0, 0), (.8, -6 * s), (1.5, -6 * s), (2.1, -8 * s), (2.6, -6 * s), (3.0, 0), (end, 0))
    ground, step = sx(1.18, pl.ankle, z - .03), sx(.815, floor_y, z + .085)
    k["foot_" + o] = Track((0, f(o, P1)), (1.10, f(o, P1)), (1.36, sx(.63, floor_y + .11, z + .33)), (1.60, sx(.76, floor_y + .16, z + .10)), (1.84, sx(1.00, floor_y + .12, z - .08)), (2.08, ground * .6 + step * .4 + sx(.12, .02, -.04)), (2.36, ground + [0, .012, 0]), (2.44, ground), (3.60, ground), (3.80, (ground + f(o, P0)) / 2 + [0, .10, -.02]), (4.02, f(o, P0)), (end, f(o, P0)))
    side_foot = sx(1.22, pl.ankle, z - .28)
    k["foot_" + n] = Track((0, f(n, P1)), (1.35, f(n, P1)), (1.60, sx(.50, floor_y + .09, z + .42)), (1.82, sx(.70, floor_y + .10, z + .29)), (2.04, step), (2.62, step), (2.80, sx(1.00, floor_y + .10, z - .02)), (3.02, sx(1.18, pl.ankle + .14, z - .20)), (3.22, side_foot), (3.32, side_foot), (3.48, (side_foot + f(n, P0)) / 2 + [0, .07, 0]), (3.66, f(n, P0)), (end, f(n, P0)))
    for x, t0, t1 in ((o, 1.10, 2.2), (n, 1.4, 3.1)):
        k["turn_" + x] = Track((0, 1), (t0, 1), (t1, 0), (end, 0))
    k["foot_yaw_" + o] = Track((0, 0), (1.10, 0), (2.36, -24 * s), (3.60, -30 * s), (4.02, -62 * s), (5.0, -62 * s), (5.3, pl.face), (end, pl.face))
    k["foot_yaw_" + n] = Track((0, 0), (1.6, 0), (2.04, -14 * s), (2.62, -20 * s), (3.22, -52 * s), (3.32, -52 * s), (3.66, pl.face), (end, pl.face))
    k["heel_" + o] = Track((0, 0), (2.0, 0), (2.2, 18), (2.44, 0), (3.52, 0), (3.70, 20), (4.02, 0), (end, 0))
    k["heel_" + n] = Track((0, 0), (2.4, 0), (2.68, 26), (3.2, 0), (3.26, 0), (3.42, 18), (3.66, 0), (end, 0))
    k["knees"] = Track((0, 0), (.8, .05), (1.5, .28), (2.3, .25), (2.9, .10), (3.4, 0), (end, 0))
    edge, skin = pl.edge, pl.edge + sx(.075, -.02, .085)
    hand = []
    for t in np.arange(0, end + .001, .05):
        u = smooth((t - c0 - .38) / .26)
        a, p_, b_ = (pl.door_point(q, door(t)) for q in (pl.release, pl.pull, edge * (1 - u) + skin * u))
        g, h = smooth((t - .72) / .35), smooth((t - 2.55) / 1.1)
        hand.append((t, (a * (1 - g) + p_ * g) * (1 - h) + b_ * h + np.array([0, .10, -.04]) * np.sin(np.pi * h)))
    k["hand_" + o] = Track(*hand)
    k["reach_" + o] = Track((0, 0), (.06, 0), (.48, 1), (1.05, 1), (1.45, .3), (2.0, 0), (3.4, 0), (4.05, 1), (4.86, 1), (5.4, 0), (end, 0))
    k["curl_" + o] = Track((0, 0), (.35, .1), (.55, .8), (1.1, .8), (1.6, .3), (3.7, .1), (4.0, .25), (4.9, .25), (5.3, 0), (end, 0))
    hold = P1[i["hand_" + n]] + (np.array([0, .0, .05]) if pl.seat == "driver" else np.array([0, .10, .18]))
    k["hand_" + n] = Track((0, hold), (2.3, hold + sx(.06, .03, 0)), (2.9, P0[i["hand_" + n]] + sx(-.1, .1, .2)), (end, P0[i["hand_" + n]]))
    k["reach_" + n] = Track((0, 0), (.5, 0), (1.4, .7), (2.3, .8), (2.9, 0), (end, 0))
    return k, end, o0, c0, door
