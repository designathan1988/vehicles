"""Builds one vehicle and keeps it on disk for the pictures. python build.py [body] """
import paths
import importlib, pickle, sys, time
import exterior

CACHE = paths.WORK


def make(name="caure_lume", steps=("outside",)):
    b = exterior.Body(importlib.import_module("bodies." + name))
    b.build()
    for s in getattr(b.design, "STEPS", ("under", "cabin")):
        try:
            mod = importlib.import_module(s)
        except ModuleNotFoundError:
            continue
        mod.dress(b)
    return b


if __name__ == "__main__":
    t = time.time()
    name = sys.argv[1] if len(sys.argv) > 1 else "caure_lume"
    import panel
    for level in (sys.argv[2:] or ["close", "near"]):
        panel.COARSE = int(level == "near")
        b = make(name)
        b.model.lines = None
        pickle.dump(b.model, open(CACHE + name + ("_coarse" if panel.COARSE else "") + ".pkl", "wb"))
        print(level, "triangles", b.model.triangles(), round(time.time() - t, 1), "s")
