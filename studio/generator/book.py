"""Writes vehicles.json. python book.py"""
import paths
import importlib, json, os, pickle
import numpy as np

ROOT = paths.VEHICLES
LICENCES = [
    dict(what="vehicle models, movements between standing and seated poses, pictures of the instruments, screen, tyre and plate", source="made for this delivery by the generator in studio/generator", licence="owned by the client", holder="the client"),
    *[dict(what=f"materials/{n}_detail.jpg and {n}_normal.jpg", source=f"https://ambientcg.com/a/{a}", licence="CC0-1.0", holder="ambientCG (Lennart Demes)") for n, a in (("leather", "Leather037"), ("fabric", "Fabric061"), ("carpet", "Carpet012"), ("plastic", "Plastic012A"), ("rubber", "Rubber004"), ("metal", "Metal009"))],
    dict(what="letters in the pictures: DejaVu Sans, Liberation Sans", source="https://dejavu-fonts.github.io, https://github.com/liberationfonts", licence="Bitstream Vera licence, SIL OFL 1.1 (use in pictures is free)", holder="Bitstream, Red Hat"),
    dict(what="demo/sky/street.hdr and the skies of the page: Wide Street 01, Studio Small 09, Qwantani Dusk 2", source="https://polyhaven.com/hdris", licence="CC0-1.0", holder="Poly Haven (Sergej Majboroda, Greg Zaal, Jarod Guest)"),
    dict(what="page library three.js 0.180", source="https://threejs.org", licence="MIT", holder="three.js authors"),
    dict(what="demo/people/rider_*.glb: reference people, not for the final game", source="the kit's reference folder", licence="CC0-1.0 (MakeHuman bodies) and MIT (Microsoft Rocketbox movements)", holder="MakeHuman; Microsoft Corporation 2020"),
    dict(what="skeleton, standing and seated movements that boarding.glb starts from and ends in", source="reference/rider_*.glb of the kit", licence="CC0-1.0 (MakeHuman bodies) and MIT (Microsoft Rocketbox movements)", holder="MakeHuman; Microsoft Corporation 2020"),
]


def round_(v):
    return [round(float(x), 4) + 0.0 for x in v]


def vehicle(name):
    d = importlib.import_module("bodies." + name)
    nodes, _, _, axes = pickle.load(open(paths.WORK + f"{name}_close.pkl", "rb"))
    part = lambda node, moves, axis, **k: dict(node=node, moves=moves, axis=round_(axis), **k)
    parts = [part(n, "hinge", (0, s, 0), open_deg=66, seconds=.9) for n, s in (("door_fl", -1), ("door_fr", 1), ("door_rl", -1), ("door_rr", 1))]
    parts += [part(n, "hinge", (0, 0, s), open_deg=d.GLASS_DEG[n[6]], seconds=3.0) for n, s in (("glass_fl", -1), ("glass_fr", 1), ("glass_rl", -1), ("glass_rr", 1))]
    parts += [part("hood", "hinge", (-1, 0, 0), open_deg=66, seconds=1.4), part("tailgate", "hinge", (1, 0, 0), open_deg=90, seconds=1.6)]
    parts += [part("steering_wheel", "steer", axes["steering_wheel"], ratio=14.0)]
    parts += [part(w, "wheel", (1, 0, 0), steers=w[6] == "f") for w in d.WHEELS]
    parts += [part("carrier_fl", "steer", (0, 1, 0), ratio=1.0), part("carrier_fr", "steer", (0, 1, 0), ratio=1.0)]
    parts += [part("wiper_l", "hinge", -axes["wiper_l"], open_deg=d.WIPE[0], seconds=.7), part("wiper_r", "hinge", -axes["wiper_r"], open_deg=d.WIPE[1], seconds=.7)]
    parts += [part("needle_speed", "hinge", -axes["needle_speed"], open_deg=250, seconds=.4, at_full=200), part("needle_rpm", "hinge", -axes["needle_rpm"], open_deg=250, seconds=.4, at_full=8000)]
    times = json.load(open(paths.WORK + f"{name}_boarding.json")) if os.path.exists(paths.WORK + f"{name}_boarding.json") else {}
    if hasattr(d, "parts"):  # a design may add, drop or replace parts
        parts = d.parts(parts, part, axes, nodes)
    return dict(id=name, base=d.BASE, name=d.NAME, brand=d.BRAND, parts=parts, boarding=times, cabin_box=getattr(d, "CABIN_BOX", dict(middle=[0, .92, -.13], half=[.735, .625, 1.07])), **d.LOOKS)


def main():
    """Each vehicle keeps its own models/<id>/entry.json; vehicles.json joins them all. An entry may be written by hand for models made from a
    ready-made one. Its optional `licences` go to the common list. Bases that the kit does not know (rail, air, water) go under `transport`."""
    kit = {q["base"]: q for q in json.load(open(paths.REFERENCE + "vehicles.json", encoding="utf8"))["bases"]}
    for f in sorted(os.listdir("bodies")):
        n = f[:-3]
        if f.endswith(".py") and not f.startswith("_") and os.path.exists(paths.WORK + f"{n}_close.pkl"):
            made, at = vehicle(n), ROOT + f"models/{n}/entry.json"
            if os.path.exists(at):  # what other steps wrote there stays
                made = {**{k: q for k, q in json.load(open(at, encoding="utf8")).items() if k in ("shadow", "licences")}, **made}
            json.dump(made, open(at, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    entries, licences = [], list(LICENCES)
    for n in sorted(os.listdir(ROOT + "models"), key=lambda n: (n != "caure_lume", n)):
        if os.path.exists(ROOT + f"models/{n}/entry.json"):
            e = json.load(open(ROOT + f"models/{n}/entry.json", encoding="utf8"))
            if e["base"] in kit:
                e.setdefault("seat_clips", kit[e["base"]]["seat_clips"])
            licences += [q for q in e.pop("licences", []) if q not in licences]
            entries.append(e)
    book = dict(units="metres, degrees and seconds; Y up, +Z ahead, +X left", about="A part turns about `axis` through its node's origin by open_deg, or moves along it by open_m, when it is fully open.",
                vehicles=[e for e in entries if e["base"] in kit], transport=[e for e in entries if e["base"] not in kit], licences=licences)
    json.dump(book, open(ROOT + "vehicles.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(book["vehicles"]), "vehicles,", len(book["transport"]), "of rail, air and water")


if __name__ == "__main__":
    main()
