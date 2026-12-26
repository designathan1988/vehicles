"""Checks the vehicles of rail, air and water, whose bases the kit does not know. Usage: python check_transport.py path/to/vehicles [id ...]
Prints one line per fault and exits with 1 when there is any. Needs numpy. The reading of the files is that of check_vehicles.py.

What a models/<id>/entry.json of `transport` needs, beyond id, base, name, brand:
  size      {length_m, width_m, height_m} of the level files, in metres. Optional: lowest_m, the y of the lowest point (0: it stands on the ground or on the
            rails; a hull reaches below the water line, y = 0); middle_z_m, where its middle lies along Z (0); outside, the nodes that the size does not
            count, with all that hangs from them (couplers, mirrors, pantograph, propellers); tolerance_m (0.03, three times that for medium to distant).
  parts     what moves: node, moves (hinge, slide, wheel, steer or spin), axis (unit length), open_deg or open_m for hinge and slide. Each node must be in close and near,
            at rest without turn or scale; with "only": "close" it may lack in near.
  points    names of the empty nodes that must be in close and near (seat_..., enter_..., stand_..., coupler_...).
  licences  each with what, source, licence and holder: at least one.
  lamps     optional, the lamp materials that close and near must have; else those of its base below.
  triangles_most  optional, {level: count} where a vehicle needs more than the brief allows; it is printed as a note, never silent."""
import json, os, sys
import numpy as np
from check_vehicles import BASES, DETAILED, FLEET, MATERIALS, RULES, Glb

MOST = dict(close=120000, near=15000, medium=2000, far=300, distant=60)
KINDS = ("hinge", "slide", "wheel", "steer", "spin", "crank", "group")
LAMPS = dict(metro=("lamp_low", "lamp_tail"), train=("lamp_low", "lamp_tail"), tram=("lamp_low", "lamp_tail", "lamp_brake", "lamp_turn_l", "lamp_turn_r"))
NEAR_MATERIALS = 26


def size(g, path, level, entry, say):
    s = entry["size"]
    slack = s.get("tolerance_m", .03) * (1 if level in DETAILED else 3)
    outside = s.get("outside", [])
    # the fleet levels are one mesh: there the outside parts cannot be told apart, so they may only make it larger by what they are in close
    pieces = [c for i, _, c in g.pieces() if not any(g.under(i, n) for n in outside)]
    if not pieces:
        return say(f"{path}: has no mesh")
    low, high = np.min([c.min(0) for c in pieces], 0), np.max([c.max(0) for c in pieces], 0)
    if level in DETAILED:
        whole = [c for _, _, c in g.pieces()]
        entry.setdefault("_whole", {})[level] = np.min([c.min(0) for c in whole], 0), np.max([c.max(0) for c in whole], 0)
    wide, lowest, middle = high - low, s.get("lowest_m", 0.0), s.get("middle_z_m", 0.0)
    want = dict(long=(2, s["length_m"], wide[2]), wide=(0, s["width_m"], wide[0]), high=(1, s["height_m"], high[1]))
    most = entry.get("_whole", {}).get("close")
    for word, (axis, told, is_) in want.items():
        over = slack
        if level in FLEET and most is not None:
            reach = most[1][1] if axis == 1 else most[1][axis] - most[0][axis]
            over = max(slack, reach - told + slack)
        if not told - slack <= is_ <= told + over:
            say(f"{path}: {is_:.3f} m {word}, entry.json says {told}")
    if level in DETAILED:
        if abs(low[1] - lowest) > max(.012, s.get("tolerance_m", 0)):
            say(f"{path}: its lowest point is at y = {low[1]:.3f}, not {lowest}")
        if abs((high[2] + low[2]) / 2 - middle) > slack:
            say(f"{path}: its middle stands at z = {(high[2] + low[2]) / 2:.3f}, not {middle}")
        if abs(high[0] + low[0]) / 2 > slack:
            say(f"{path}: its middle stands {(high[0] + low[0]) / 2:.3f} m off the origin along X")


def common(g, path, level, entry, say, note):
    for thing in g.json.get("buffers", []) + g.json.get("images", []):
        if "uri" in thing:
            say(f"{path}: points outside itself ({thing['uri'][:60]})")
    if g.json.get("images"):
        say(f"{path}: carries a picture: textures are shared, in materials/")
    asked, count = entry.get("triangles_most", {}).get(level), g.triangles()
    if asked and asked > MOST[level]:
        note(f"note: {entry['id']} asks for {asked} triangles in {level} instead of {MOST[level]}")
    if count > (asked or MOST[level]):
        say(f"{path}: {count} triangles ({asked or MOST[level]} at most)")
    for i, p, corners in g.pieces():
        name = g.nodes[i].get("name")
        if len(corners) > 65535:
            say(f"{path}: {name} has {len(corners)} vertices in one piece (65,535 at most)")
        if not np.isfinite(corners).all():
            say(f"{path}: {name} holds places that are no number")
        if "NORMAL" not in p["attributes"] or "COLOR_0" not in p["attributes"]:
            say(f"{path}: {name} lacks NORMAL or COLOR_0")
        elif not .98 < np.linalg.norm(g.read(p["attributes"]["NORMAL"]).astype(float), axis=1).mean() < 1.02:
            say(f"{path}: {name} has normals that are not of unit length")
    size(g, path, level, entry, say)
    return count


def detailed(g, path, level, entry, say):
    for q in entry["parts"]:
        name = q["node"]
        if name not in g.at:
            if q.get("only") != "close" or level == "close":
                say(f"{path}: lacks the node {name}")
            continue
        n = g.nodes[g.at[name]]
        if "matrix" in n or any(abs(v) > 1e-4 for v in n.get("rotation", [0, 0, 0, 1])[:3]) or any(abs(v - 1) > 1e-4 for v in n.get("scale", [1, 1, 1])):
            say(f"{path}: {name} is turned or scaled at rest: a moving part rests with neither")
        if not any(g.under(i, name) for i, _, _ in g.pieces()):
            say(f"{path}: {name} moves, but holds no mesh")
    for name in entry.get("points", []):
        if name not in g.at:
            say(f"{path}: lacks the node {name}")
        elif "mesh" in g.nodes[g.at[name]]:
            say(f"{path}: {name} is a point and must hold no mesh")
    for i, n in enumerate(g.nodes):
        name = n.get("name", "")
        if name.startswith("seat_") and name not in entry.get("points", []):
            say(f"{path}: {name} is not in the points of entry.json")
    used = {g.json["materials"][p["material"]]["name"] if "material" in p else None for _, p, _ in g.pieces()}
    for name in sorted(used - MATERIALS, key=str):
        say(f"{path}: material {name!r} is not one of the contract's")
    for name in sorted(set(entry.get("lamps", LAMPS.get(entry["base"], ()) if "seat_driver" in entry.get("points", []) else ())) - used):
        say(f"{path}: has no {name}")
    if level == "near" and len(used) > NEAR_MATERIALS:
        say(f"{path}: {len(used)} materials ({NEAR_MATERIALS} at most)")


def fleet(g, path, level, entry, hubs, say):
    pieces = list(g.pieces())
    if len(pieces) != 1 or len(g.json.get("materials", [])) != 1:
        return say(f"{path}: is {len(pieces)} pieces of {len(g.json.get('materials', []))} materials: a fleet's level is one mesh of one material")
    at = pieces[0][1]["attributes"]
    missing = {"NORMAL", "TEXCOORD_0", "TEXCOORD_1", "COLOR_0"} - set(at)
    if missing:
        return say(f"{path}: lacks {sorted(missing)}")
    about, mark = g.read(at["TEXCOORD_0"]), g.read(at["TEXCOORD_1"])
    steered = mark[:, 1] < -.5
    plain = mark[~steered]
    if len(plain) and ((np.abs(plain - np.round(plain)) > 1e-3).any() or plain.min() < 0 or plain[:, 0].max() > 13 or plain[:, 1].max() > 9):
        return say(f"{path}: TEXCOORD_1 must hold a whole part (0 to 13) and a whole movement (0 to 9)")
    rolls = steered | (np.round(mark[:, 1]) == 1)
    if hubs:
        for h in np.unique(np.round(about[rolls], 3), axis=0):
            if min(np.hypot(h[0] - q[1], h[1] - q[2]) for q in hubs) > .02:
                say(f"{path}: a wheel turns about y, z = {h.tolist()}, where no axle is")
        if level == "medium" and not rolls.any():
            say(f"{path}: its wheels do not turn (movement 1)")
    tags = set(np.round(plain[:, 0]).astype(int))
    if level == "medium" and not tags & {1, 6}:
        say(f"{path}: nothing in it takes the paint (parts 1 and 6)")


def entry_whole(entry, path, say):
    good = True
    for key in ("id", "base", "name", "brand", "size", "parts", "licences"):
        if not entry.get(key) and not (key == "parts" and key in entry):
            say(f"{path}: lacks {key}")
            good = good and key not in ("size", "parts")
    for key in ("length_m", "width_m", "height_m"):
        if good and not isinstance(entry["size"].get(key), (int, float)):
            say(f"{path}: size lacks {key}")
            good = False
    for q in entry.get("parts", []):
        if q.get("moves") not in KINDS:
            say(f"{path}: {q.get('node')} moves by {q.get('moves')!r}: one of {', '.join(KINDS)}")
        if len(q.get("axis", [])) != 3 or abs(np.linalg.norm(q["axis"]) - 1) > 2e-3:
            say(f"{path}: the axis of {q.get('node')} is not of unit length")
        if q.get("moves") == "hinge" and not q.get("open_deg") or q.get("moves") == "slide" and not q.get("open_m"):
            say(f"{path}: {q.get('node')} does not say how far it opens")
    names = [q.get("node") for q in entry.get("parts", [])] + entry.get("points", [])
    for name in sorted({n for n in names if names.count(n) > 1}, key=str):
        say(f"{path}: {name} is listed twice")
    for q in entry.get("licences", []):
        if not all(q.get(k) for k in ("what", "source", "licence", "holder")):
            say(f"{path}: each licence needs what, source, licence and holder ({str(q.get('what'))[:40]})")
    return good


def main(folder, only=()):
    faults, notes, counts = [], [], {}
    models = os.path.join(folder, "models")
    for name in sorted(os.listdir(models)):
        path = os.path.join(models, name, "entry.json")
        if only and name not in only or not os.path.isdir(os.path.join(models, name)):
            continue
        if not os.path.exists(path):
            if only:
                faults.append(f"{path} does not exist")
            continue
        entry = json.load(open(path, encoding="utf8"))
        if entry.get("base") in BASES:  # the kit's own checker looks after these
            continue
        counts[name] = {}
        if entry.get("id") != name:
            faults.append(f"{path}: its id is {entry.get('id')!r}, its folder {name}")
        if not entry_whole(entry, path, faults.append):
            continue
        hubs = []
        for level in DETAILED + FLEET:
            file = os.path.join(models, name, level + ".glb")
            if not os.path.exists(file):
                faults.append(f"{file} does not exist")
                continue
            try:
                g = Glb(file)
                counts[name][level] = common(g, file, level, entry, faults.append, notes.append)
                if level in DETAILED:
                    detailed(g, file, level, entry, faults.append)
                    hubs = hubs or [g.place(q["node"]) for q in entry["parts"] if q["moves"] == "wheel" and q["node"] in g.at]
                else:
                    fleet(g, file, level, entry, hubs, faults.append)
            except Exception as fault:
                faults.append(f"{file}: cannot be read ({type(fault).__name__}: {fault})")
    for name, c in counts.items():
        print(f"{name}: " + ", ".join(f"{k} {v}" for k, v in c.items()))
    for line in notes:
        print(line)
    print("\n".join(faults) or f"{len(counts)} transport vehicles, no fault")
    sys.exit(1 if faults or not counts else 0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
