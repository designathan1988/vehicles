"""Pictures of a built vehicle. python view.py OUT "name:eye,target,lens[:ortho]" ... [--open part=share,...] [--zebra] [--size w,h] [--n samples] [--sky name,turn] [--hide node,...] [--only node]"""
import paths
import argparse, importlib, pickle, sys
import numpy as np
import look, shot
from forms import spin
from skin import unit

OPEN = dict(door_fl=((0, 1, 0), -66), door_fr=((0, 1, 0), 66), door_rl=((0, 1, 0), -66), door_rr=((0, 1, 0), 66), hood=((1, 0, 0), -66), tailgate=((1, 0, 0), 90), glass_fl=((0, 0, 1), -28), glass_fr=((0, 0, 1), 28), glass_rl=((0, 0, 1), -28), glass_rr=((0, 0, 1), 28))
VIEWS = dict(front34="3.6,1.35,5.0,0,.65,.15,62", rear34="3.6,1.45,-5.0,0,.68,-.1,62", side="9,1.0,0,0,.72,0,72", low34="2.6,.6,4.6,0,.6,.6,50", front="0,.9,8,0,.72,0,72", rear="0,1.0,-8,0,.72,0,72",
             lamp="1.5,.95,3.2,.55,.68,1.6,70", tail="1.9,1.1,-3.2,.5,.8,-1.7,70", door="3.0,1.35,1.4,.55,.75,.1,45", cabin="0,1.13,-.45,0,.80,.8,18", bay="1.3,1.9,3.1,0,.75,1.4,50", boot="1.2,1.5,-3.6,0,.8,-1.5,50", wheel="2.3,.5,1.9,.8,.33,1.18,70", high="3.4,3.0,4.4,0,.6,.1,60")


def posed(model, shares):
    """World matrices of every node with parts opened."""
    out = {}
    def mat(name):
        if name in out:
            return out[name]
        at, parent = model.nodes[name]
        up = mat(parent) if parent else (np.eye(3), np.zeros(3))
        r, d = up
        if name in shares and name in OPEN:
            ax, deg = OPEN[name]
            k = spin(ax, deg * shares[name])
        elif name in shares and name.startswith("wiper"):
            k = spin(model.axes[name], shares[name] * (100 if name == "wiper_l" else 95))
        else:
            k = np.eye(3)
        # x -> at + k (x - at), then the parent's
        out[name] = (r @ k, r @ (at - k @ at) + d)
        return out[name]
    for n in model.nodes:
        mat(n)
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("out"); a.add_argument("views", nargs="*"); a.add_argument("--open", default=""); a.add_argument("--zebra", action="store_true"); a.add_argument("--size", default="960,600")
    a.add_argument("--n", type=int, default=20); a.add_argument("--sky", default="potsdamer_platz,40"); a.add_argument("--hide", default=""); a.add_argument("--only", default=""); a.add_argument("--body", default="caure_lume"); a.add_argument("--columns", type=int, default=2); a.add_argument("--light", type=float, default=1.0); a.add_argument("--nowheels", action="store_true"); a.add_argument("--people", default="")
    o = a.parse_args()
    m = pickle.load(open(paths.WORK + o.body + ".pkl", "rb"))
    shares = {k: float(v) for k, v in (x.split("=") for x in o.open.split(",") if x)}
    if "all" in shares:
        shares = {k: 1.0 for k in OPEN if not k.startswith("glass")}
    shot.reset(o.n, tuple(int(x) for x in o.size.split(",")))
    sky, turn = o.sky.split(",")
    shot.studio_light(1.0) if o.zebra else shot.sky(paths.SOURCES + f"hdri/{sky}.hdr", o.light, float(turn))
    look.fill(m, posed(m, shares), o.zebra, set(filter(None, o.hide.split(","))), set(filter(None, o.only.split(","))))
    if not o.nowheels:
        look.wheels_on([(s * .7425, .3184, k) for s in (1, -1) for k in (1.1775, -1.3525)], (.3184, .205, .2159))
    from riders import Rider
    clips = dict(seat_driver="carDrive", seat_front="carRide", seat_rear_l="carRearRide", seat_rear_c="carRearRide", seat_rear_r="carRearRide")
    skin = dict(cloth=((.16, .22, .33), .8, 0, 0), skin=((.55, .33, .24), .5, 0, 0), hair=((.03, .02, .015), .6, 0, 0), eye=((.8, .8, .8), .2, 0, 0))
    for item in filter(None, o.people.split(",")):
        seat, who = item.split("=")
        body, _ = Rider(who).seated(clips["seat_" + seat])
        for name, v, n, t in body:
            shot.add(seat + name, v + m.nodes["seat_" + seat][0], t, shot.principled(name, *skin[name]), n)
    names = []
    for v in o.views:
        name, _, cam = v.partition(":")
        cam = [float(x) for x in (cam or VIEWS[name]).split(",")]
        shot.render(f"{o.out}_{name}.png", (cam[:3], cam[3:6], cam[6], None)); names.append(f"{o.out}_{name}.png")
    shot.sheet(names, o.out + ".jpg", o.columns if len(names) > 1 else 1)


if __name__ == "__main__":
    main()
