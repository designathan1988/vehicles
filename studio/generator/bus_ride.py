"""All the steps of getting in or out in one picture, the bus cut open. python bus_ride.py NAME OUT clip t,t,.. eye,target,lens [clip t,t,.. camera ...]"""
import paths
import pickle, sys
import numpy as np
import picture, shot
from donor import Donor
from riders import Rider

name, out, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
clips = {c[0]: c for c in pickle.load(open(paths.WORK + name + "_clips.pkl", "rb"))}
g = Donor(f"{paths.VEHICLES}models/{name}/near.glb")
COATS = [(.45, .10, .06), (.50, .28, .04), (.10, .30, .12), (.05, .25, .35), (.10, .12, .40), (.35, .08, .30), (.30, .30, .30), (.55, .45, .30)]
for clip, times, cam in zip(rest[::3], rest[1::3], rest[2::3]):
    shot.reset(17, (900, 640))
    shot.sky(paths.SOURCES + "hdri/potsdamer_platz.hdr", 1.8, 40)
    look = picture.Look(paint=(.72, .38, .015), flake=0)
    for i, n in enumerate(g.nodes):
        if "mesh" not in n or n["name"].startswith(("door_", "mirror")):
            continue
        w = g.world(i)
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            v = g.read(p["attributes"]["POSITION"]) @ w[:3, :3].T + w[:3, 3]
            t = g.read(p["indices"]).reshape(-1, 3).astype(int)
            c, mat = v[t].mean(1), g.j["materials"][p["material"]]["name"]
            t = t[(v[t][:, :, 1].min(1) < 1.6) & (c[:, 2] > 2.6) & ~((c[:, 0] < -1.05) & (c[:, 1] > .42))]
            if len(t) and not mat.startswith("glass"):
                shot.add(n["name"] + mat, v, t, shot.principled(mat, *{"paint": ((.72, .38, .015), .4), "leather": ((.03, .03, .03), .5)}.get(mat, ((.16, .16, .17), .6))))
    r = Rider(clip[-1])
    off, _ = r.sample("idle", 0)
    _, tt, rot, hip = clips[clip]
    for k, t in enumerate(float(x) for x in times.split(",")):
        j = int(np.argmin(np.abs(tt - t)))
        off[r.index["pelvis"]] = hip[j]
        for part, v, n, q in r.skin(*r.world(off, rot[j])):
            shot.add(part, v, q, shot.principled(part, *(((COATS[k % 8]), .8, 0, 0) if part == "cloth" else picture.SKIN[part])), n)
    picture.ground()
    c = [float(x) for x in cam.split(",")]
    shot.render(f"{out}_{clip}.png", (c[:3], c[3:6], c[6], None))
