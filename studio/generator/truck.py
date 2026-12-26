"""Builds a cab-over truck and keeps it for export.py. python truck.py NAME [close] [near]"""
import importlib, pickle, sys, time
import paths
import panel


def make(name, level="close"):
    panel.COARSE = int(level == "near")
    from truck_parts import Cab
    return Cab(importlib.import_module("bodies." + name))


if __name__ == "__main__":
    t = time.time()
    name = sys.argv[1]
    for level in sys.argv[2:] or ["close", "near"]:
        b = make(name, level)
        b.build()
        b.model.lines = None
        pickle.dump(b.model, open(paths.WORK + name + ("_coarse" if level == "near" else "") + ".pkl", "wb"))
        print(level, "triangles", b.model.triangles(), round(time.time() - t, 1), "s")
