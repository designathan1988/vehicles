"""Frames of one movement in the car. python ride_shot.py OUT clip who t,t,.. eye..target,lens"""
import paths
import json, pickle, sys
import numpy as np
import bpy, picture, shot
from riders import Rider
out, clip, times, cam = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")], [float(x) for x in sys.argv[4].split(",")]
size = tuple(int(x) for x in sys.argv[5].split(",")) if len(sys.argv) > 5 else (520, 420)
who = clip[-1]; info = json.load(open(paths.WORK + "caure_lume_boarding.json"))[clip]
_, tt, rot, hip = next(c for c in pickle.load(open(paths.WORK + "caure_lume_clips.pkl", "rb")) if c[0] == clip)
r = Rider(who); off0, _ = r.sample("idle", 0); pel = r.index["pelvis"]
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
picture.plate_picture(); names = []
for k, t in enumerate(times):
    shot.reset(17 if size[0] < 800 else 28, size); shot.sky(paths.SOURCES + "hdri/potsdamer_platz.hdr", 1.6, 40)
    share = float(smooth((t - info["door_opens_at"]) / .9) - smooth((t - info["door_closes_at"]) / .9)); j = int(np.argmin(np.abs(tt - t)))
    look = picture.Look(); picture.load("caure_lume", "close" if size[0] > 800 else "near", look, {info["door"]: share})
    off = off0.copy(); off[pel] = hip[j]; R, P = r.world(off, rot[j])
    for name, v, n, q in r.skin(R, P):
        shot.add(name, v, q, shot.principled(name, *picture.SKIN[name]), n)
    picture.ground(); f = f"{out}_{k}.png"; shot.render(f, (cam[:3], cam[3:6], cam[6], None)); names.append(f)
if len(names) > 1: shot.sheet(names, out + ".jpg", 5)
