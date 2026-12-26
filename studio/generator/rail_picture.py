"""Pictures of the vehicles on rails on their track. python rail_picture.py OUT "id@z[r]+id@z" "name:x,y,z,tx,ty,tz,lens" ... [the options of picture.py]
r turns a car round. An eighth number of a view is its own exposure. Reads models/<id>/entry.json, so vehicles.json need not be up to date."""
import paths
import argparse, json
import numpy as np
import bpy
import picture as P
import shot
from forms import spin


def parts_of(vid):
    e = json.load(open(f"{paths.VEHICLES}models/{vid}/entry.json", encoding="utf8"))
    return {p["node"]: p for p in e["parts"]}, e


P.parts_of = parts_of


def track(z0, z1, street=False, platform=None):
    ballast = shot.principled("ballast", (.12, .11, .10), .95)
    rail_, side, sleeper = shot.principled("rail", (.5, .49, .47), .22, 1), shot.principled("rail_side", (.10, .06, .04), .8), shot.principled("sleeper", (.30, .29, .27), .9)
    def block(name, x0, x1, y0, y1, a, b, m):
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (a, b)]
        shot.add(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    for s in (1, -1):
        c = s * (1.435 / 2 + .036)
        block("head", c - .036, c + .036, -.03, 0, z0, z1, rail_)
        if not street:
            block("web", c - .012, c + .012, -.14, -.03, z0, z1, side)
            block("foot", c - .07, c + .07, -.17, -.14, z0, z1, side)
    if street:
        P.ground((.13, .13, .13), .9, -.004)
        return
    rng = np.random.default_rng(5)
    for z in np.arange(z0, z1, .62):
        block("sleeper", -1.3, 1.3, -.30, -.17, z - .12, z + .12, sleeper)
    P.ground((.085, .078, .070), .98, -.215)
    if platform:
        y, x = platform
        block("platform", -x - 6, -x, y - .5, y, z0, z1, shot.principled("platform", (.33, .32, .31), .7))
        block("line", -x - .75, -x - .45, y, y + .002, z0, z1, shot.principled("line", (.6, .42, .02), .6))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("out"); a.add_argument("cars"); a.add_argument("views", nargs="*"); a.add_argument("--level", default="close"); a.add_argument("--open", default=""); a.add_argument("--lamps", default="cabin,drl"); a.add_argument("--paint", default="")
    a.add_argument("--sky", default="potsdamer_platz,40"); a.add_argument("--light", type=float, default=1.0); a.add_argument("--size", default="700,420"); a.add_argument("--n", type=int, default=10); a.add_argument("--columns", type=int, default=2)
    a.add_argument("--exposure", type=float, default=0); a.add_argument("--power", type=float, default=1.0); a.add_argument("--street", action="store_true"); a.add_argument("--platform", type=float, default=0); a.add_argument("--people", default=""); a.add_argument("--rear", default=""); a.add_argument("--roll", type=float, default=0.0)
    o = a.parse_args()
    shot.reset(o.n, tuple(int(x) for x in o.size.split(",")))
    s = bpy.context.scene
    s.cycles.use_denoising = True
    s.cycles.max_bounces, s.cycles.transparent_max_bounces = 5, 12
    s.view_settings.exposure = o.exposure
    sky, turn = o.sky.split(",")
    shot.sky(paths.SOURCES + f"hdri/{sky}.hdr", o.light, float(turn))
    looks = {}
    for k, item in enumerate(o.cars.split("+")):
        vid, _, at = item.partition("@")
        back = at.endswith("r")
        root = np.eye(4)
        root[:3, :3] = spin("y", 180) if back else np.eye(3)
        root[2, 3] = float(at.rstrip("r") or 0)
        parts, entry = parts_of(vid)
        c = [float(x) for x in o.paint.split(",")] + [.4] if o.paint else entry["paints"][0]["color"] + [entry["paints"][0].get("flake", .3)]
        lit = o.rear if (o.rear and back) else o.lamps
        look = looks.setdefault((vid, lit), P.Look(tuple(c[:3]), c[3], lit.split(","), entry["interiors"][0], o.power))
        shares = {}
        for x in o.open.split(","):
            if x:
                name, _, v = x.partition("=")
                shares.update({n: float(v or 1) for n, q in parts.items() if (n.startswith(name) or name == "all" and q["moves"] in ("hinge", "slide") and not n.startswith("wiper")) and q["moves"] in ("hinge", "slide")})
        g, place = P.load(vid, o.level, look, shares, roll=o.roll, root=root)
        if o.people and k == 0:
            people(g, o.people)
    track(-62, 34, o.street, (o.platform, 1.52) if o.platform else None)
    names = []
    for v in o.views:
        name, _, cam = v.partition(":")
        cam = [float(x) for x in cam.split(",")]
        s.view_settings.exposure = cam[7] if len(cam) > 7 else o.exposure
        file = f"{o.out}{'' if o.out.endswith(('/', '_')) else '_'}{name}.png"
        shot.render(file, (cam[:3], cam[3:6], cam[6], None)); names.append(file)
    if len(names) > 1 and not o.out.endswith("/"):
        shot.sheet(names, o.out + ".jpg", o.columns)


def people(g, spec):
    from riders import Rider
    clothes = [(.10, .16, .27), (.35, .10, .08), (.30, .28, .24), (.06, .20, .14), (.4, .3, .08)]
    at = {n.get("name"): g.world(i) for i, n in enumerate(g.nodes)}
    for k, item in enumerate(spec.split(",")):
        seat, who, clip = (item.split("=") + ["m"])[0], *(item.split("=")[1].split(":") + ["chairSit"])[:2]
        body, _ = Rider(who).seated(clip)
        m = at[seat]
        if seat.startswith("stand"):  # the point is under the feet
            low = min(v[:, 1].min() for _, v, _, _ in body)
            body = [(a, v - [0, low, 0], n, t) for a, v, n, t in body]
        for name, v, n, t in body:
            c = P.SKIN[name] if name != "cloth" else (clothes[k % 5], .85, 0, 0)
            shot.add(seat + name, v @ m[:3, :3].T + m[:3, 3], t, shot.principled(name, *c), n @ m[:3, :3].T)


if __name__ == "__main__":
    main()
