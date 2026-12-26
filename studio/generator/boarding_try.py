"""One recorded movement on one seat, nothing written into the game's files.
python boarding_try.py ID CLIP [--bare] [-v]        CLIP: enter_driver_m, exit_rear_l_f ...
--bare: only fitted (seat, floor, door), without the solver. Writes WORK/take_ID_CLIP.pkl; look at it with boarding_frames.py."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import importlib, pickle, sys, time
import numpy as np
import paths, boarding, boarding_exam, captured, surroundings
from riders import mat_quat


def attempt(name, clip, bare=False, told=False):
    way, rest = clip.split("_", 1)
    seat, who = rest[:-2], rest[-1]
    nodes, groups = pickle.load(open(f"{paths.WORK}{name}_close.pkl", "rb"))[:2]
    places = pickle.load(open(f"{paths.WORK}{name}_places.pkl", "rb"))
    pl = boarding.Plan(boarding.Body(who), importlib.import_module("bodies." + name), seat, nodes, places)
    pl.skin = pl.edge + np.array([pl.s * .075, -.02, .085])
    take = captured.Take(paths.SOURCES + "mocap/car.pkl", way, pl, captured.stand(pl.hinge))
    share = np.array([take.door(t) for t in take.times])
    if bare:
        turns, hips, *_ = take.pose(curl=True)
        return pl, take.times, mat_quat(turns), hips, share
    door = boarding.DOORS[seat]
    own = (door, door.replace("door", "glass"))
    corners = np.concatenate([q[0] for (n, _), q in groups.items() if n in own])
    solid = surroundings.around(f"{paths.VEHICLES}models/{name}/close.glb", door, pl.hip)
    W, t0 = take.W, time.time()
    times, turns, hips, info, left = boarding.play(pl, (take, W["end"], W["opens"], W["shuts"], take.door), way, solid, corners, told=told)
    print(f"hand short {left[0] * 100:.1f} cm, leg short {left[1] * 100:.1f} cm, strain {info['strain']:.2f}, {time.time() - t0:.0f} s")
    return pl, times, turns, hips, share


def numbers(pl, times, turns, hips):
    """Hip, head and lean of the trunk every 0.3 s: compare --bare with the solved one to see where the solver bends the body."""
    r = pl.b.r
    i = r.index
    for k in range(0, len(times), 6):
        off = pl.off0.copy()
        off[i["pelvis"]] = hips[k]
        _, P = r.world(off, turns[k])
        up = P[i["neck"]] - P[i["pelvis"]]
        print(f"{times[k]:4.1f} s  hip", np.round(P[i["pelvis"]], 2), " head", np.round(P[i["head"]], 2), f" lean {np.degrees(np.arccos(up[1] / np.linalg.norm(up))):3.0f} deg")


if __name__ == "__main__":
    name, clip = sys.argv[1:3]
    pl, *take = attempt(name, clip, "--bare" in sys.argv, "-v" in sys.argv)
    out = f"{paths.WORK}take_{name}_{clip}.pkl"
    pickle.dump(tuple(take), open(out, "wb"))
    numbers(pl, *take[:3])
    boarding_exam.exam(name, clip, *take)
    print(out)
