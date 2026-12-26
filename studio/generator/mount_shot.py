"""Frames of getting on or off. python mount_shot.py NAME CLIP OUT second,second,... [eye x,y,z]"""
import paths
import pickle, sys
import numpy as np
import cycle_picture, picture, shot
from forms import spin
from riders import Rider

if __name__ == "__main__":
    name, clip, out, when = sys.argv[1:5]
    eye = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else [3.2, 1.25, 2.6]
    clips = {c[0]: c for c in pickle.load(open(paths.WORK + name + "_clips.pkl", "rb"))}
    _, t, rots, hips = clips[clip]
    r = Rider(clip[-1])
    entry = next(v for v in picture.json.load(open(picture.ROOT + "vehicles.json"))["vehicles"] if v["id"] == name)
    names = []
    for k, at in enumerate(float(v) for v in when.split(",")):
        shot.reset(6, (380, 440))
        shot.sky(paths.SOURCES + "hdri/potsdamer_platz_1k.hdr", 1.0, 40)
        make = picture.Look((.30, .06, .02), .3, (), {**entry["interiors"][0], "rim": entry["rims"][0]["color"]})
        picture.poses = cycle_picture.poses
        picture.load(name, "near", make)
        j = min(int(round(at * 20)), len(t) - 1)
        off = r.offset.copy()
        off[r.index["pelvis"]] = hips[j]
        for mat, v, n, tri in r.skin(*r.world(off, rots[j])):
            shot.add(mat, v, tri, shot.principled(mat, *picture.SKIN[mat]), n)
        shot.add("floor", [(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)], [(3, 2, 1, 0)], shot.principled("f", (.10, .10, .105), .9))
        shot.render(f"{out}_{k}.png", (eye, [.12, .82, -.18], 62, None))
        names.append(f"{out}_{k}.png")
    shot.sheet(names, out + ".jpg", 5)
