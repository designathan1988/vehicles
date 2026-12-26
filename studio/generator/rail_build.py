"""Builds the vehicles on rails: close.glb, near.glb, the fleet levels and entry.json. python rail_build.py ID ... [--close] [--near] [--fleet] [--count]"""
import paths
import importlib, json, os, pickle, sys, time
import numpy as np
import rail_kit as K

TYPES = dict(metro_cab=("rail_metro", "Cab"), metro_middle=("rail_metro", "Drawing"), train_cab=("rail_train", "Cab"), train_middle=("rail_train", "Drawing"), tram=("rail_tram", "Drawing"))


def drawing(name):
    mod, cls = TYPES[name]
    return getattr(importlib.import_module(mod), cls)()


def built(name, lod):
    K.level(lod)
    return drawing(name).build()


def tally(m):
    out = {}
    for q in m.pieces:
        out[q["tag"]] = out.get(q["tag"], 0) + len(q["t"])
    return sorted(out.items(), key=lambda x: -x[1])


if __name__ == "__main__":
    import rail_export, rail_fleet
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = [a[2:] for a in sys.argv[1:] if a.startswith("--")]
    for name in names:
        t = time.time()
        for step, lod in (("close", 0), ("near", 1)):
            if only and step not in only:
                continue
            car = built(name, lod)
            print(name, step, "built", car.m.triangles(), round(time.time() - t, 1), "s")
            rail_export.level(car, name, step)
            if step == "close":
                rail_export.entry(car, name)
        if not only or "fleet" in only:
            rail_fleet.main(name)
        print(name, round(time.time() - t, 1), "s")
