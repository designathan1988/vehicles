"""picture.py for motorcycles and bicycles: its views, its riders and its turning parts. Same options, plus --clip and --at (second) for the rider."""
import math, sys
import numpy as np
import picture
from forms import spin

picture.VIEWS.update(front34="2.05,1.10,3.05,0,.56,.06,64", rear34="2.05,1.15,-3.05,0,.56,-.06,64", profile="7.2,.86,0,0,.585,0,108", other="-7.2,.86,0,0,.585,0,108", front="0,.95,6,0,.6,0,95", rear="0,.95,-6,0,.6,0,95", right34="-2.05,1.10,3.05,0,.56,.06,64", rearright="-2.05,1.15,-3.05,0,.56,-.06,64",
                     engine="1.35,.55,.55,0,.46,.02,62", engineright="-1.35,.55,.55,0,.46,.02,62", bars="0,1.62,-.62,0,.96,.33,42", tail="1.0,.95,-1.75,0,.68,-.72,70", lampclose="-.75,1.02,1.75,0,.82,.45,75", wheelclose="1.05,.45,1.30,0,.32,.62,75", saddle="1.0,1.55,-1.05,0,.80,-.25,60", top="0.01,4.2,0,0,.5,0,70")
CLIP, AT = {}, [0.0]
_poses = picture.poses


def poses(g, parts, shares, steer=0.0, roll=0.0):
    """The wheels, bars and cranks as entry.json tells; the rest as in picture.py."""
    out = {}
    def mat(i):
        if i not in out:
            n = g.nodes[i]
            m = np.eye(4)
            m[:3, 3] = n.get("translation", [0, 0, 0])
            p, r = parts.get(n.get("name")), np.eye(3)
            if p:
                how = p["moves"]
                if how == "wheel":
                    r = spin("x", math.degrees(roll))
                elif how == "steer":
                    r = spin(p["axis"], math.degrees(steer) * p.get("ratio", 1))
                elif how == "crank":
                    r = spin("x", math.degrees(roll) * p["ratio"])
                elif how == "hinge":
                    r = spin(p["axis"], p["open_deg"] * shares.get(p["node"], 0))
            m[:3, :3] = r
            out[i] = (mat(g.parent[i]) @ m) if i in g.parent else m
        return out[i]
    for i in range(len(g.nodes)):
        mat(i)
    return out


def people(g, items):
    from riders import Rider
    at = {n["name"]: g.world(i)[:3, 3] for i, n in enumerate(g.nodes)}
    clothes = [(.10, .16, .27), (.35, .10, .08), (.30, .28, .24)]
    for k, item in enumerate(items):
        seat, who = item.split("=")
        body, _ = Rider(who).seated(CLIP["driver"], AT[0])
        for name, v, n, t in body:
            c = picture.SKIN[name] if name != "cloth" else (clothes[k % 3], .85, 0, 0)
            picture.shot.add(seat + name, v + at["seat_" + seat], t, picture.shot.principled(name + str(k), *c), n)


if __name__ == "__main__":
    args = sys.argv[1:]
    for flag, to in (("--clip", "clip"), ("--at", "at")):
        if flag in args:
            i = args.index(flag)
            if to == "clip":
                CLIP["driver"] = args[i + 1]
            else:
                AT[0] = float(args[i + 1])
            del args[i:i + 2]
    vid = args[args.index("--id") + 1]
    base = next(v["base"] for v in picture.json.load(open(picture.ROOT + "vehicles.json"))["vehicles"] if v["id"] == vid)
    look = next(v for v in picture.json.load(open(picture.ROOT + "vehicles.json"))["vehicles"] if v["id"] == vid)
    number = int(args[args.index("--rim") + 1]) if "--rim" in args else 0
    if "--rim" in args:
        del args[args.index("--rim"):args.index("--rim") + 2]
    make = picture.Look.__init__
    def dressed(self, *a, **k):
        make(self, *a, **k)
        self.interior = {**look["interiors"][0], **self.interior, "rim": look["rims"][number]["color"]}
    picture.Look.__init__ = dressed
    CLIP.setdefault("driver", "bikePedal" if base == "bicycle" else "motoRide")
    picture.poses, picture.people = poses, people
    sys.argv[1:] = args
    picture.main()
