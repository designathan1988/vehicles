"""Runs one step of a body again and puts its pieces in place of the old ones: python patch_step.py BODY MODULE.STEP TAG [close] [near]"""
import paths
import importlib, pickle, sys
import exterior
import panel as P

name, step, tag = sys.argv[1:4]
d = importlib.import_module("bodies." + name)
module, fn = step.split(".")
for level in sys.argv[4:] or ("close", "near"):
    P.COARSE = int(level == "near")
    path = paths.WORK + name + ("_coarse.pkl" if P.COARSE else ".pkl")
    b = exterior.Body(d)
    b.model = pickle.load(open(path, "rb"))
    b.model.pieces = [q for q in b.model.pieces if q["tag"] != tag]
    b.model.tag = tag
    getattr(d, fn, getattr(importlib.import_module(module), fn))(b)
    b.model.lines = None
    pickle.dump(b.model, open(path, "wb"))
    print(name, level, tag, b.model.triangles())
