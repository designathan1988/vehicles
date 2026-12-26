"""Builds a vessel: close.glb, near.glb, medium.glb, far.glb, distant.glb and entry.json. python vessel_build.py NAME [close near fleet entry]"""
import paths
import importlib, pickle, sys, time

if __name__ == "__main__":
    t = time.time()
    d = importlib.import_module("vessels." + sys.argv[1])
    out = f"{paths.VEHICLES}models/{d.ID}/"
    for level in sys.argv[2:] or ["close", "near", "fleet", "entry"]:
        if level in ("close", "near"):
            v = d.build(int(level == "near"))
            print(v.tally())
            v.save(out + level + ".glb", d.ID)
            pickle.dump(dict(parts=v.parts, points={k: q[0].tolist() for k, q in v.nodes.items()}, box=v.box(getattr(d, "OUTSIDE", ())), whole=v.box()), open(paths.WORK + f"{d.ID}_{level}.pkl", "wb"))
        elif level == "fleet":
            d.fleet(out)
        elif level == "entry":
            d.entry(out, pickle.load(open(paths.WORK + f"{d.ID}_close.pkl", "rb")))
    print(round(time.time() - t, 1), "s")
