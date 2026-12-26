"""A service car from the car it is based on: loads that one's built model and adds this one's stickers and roof unit. python relook.py BODY [close] [near]"""
import paths
import importlib, pickle, shutil, sys
import exterior
import panel as P

name = sys.argv[1]
d = importlib.import_module("bodies." + name)
for level in sys.argv[2:] or ("close", "near"):
    P.COARSE = int(level == "near")
    end = "_coarse.pkl" if P.COARSE else ".pkl"
    b = exterior.Body(d)
    b.model = pickle.load(open(paths.WORK + d.FROM + end, "rb"))
    d.service(b)
    b.model.lines = None
    pickle.dump(b.model, open(paths.WORK + name + end, "wb"))
    print(level, b.model.triangles())
# the same doors and seats: the same movements
shutil.copy(paths.VEHICLES + f"models/{d.FROM}/boarding.glb", paths.VEHICLES + f"models/{name}/boarding.glb")
for f in ("_boarding.json", "_clips.pkl"):
    shutil.copy(paths.WORK + d.FROM + f, paths.WORK + name + f)
