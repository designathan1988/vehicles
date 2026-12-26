"""Pictures of the vessels on the water, from their .glb files. python vessel_shot.py OUT ID "name:x,y,z,tx,ty,tz,lens[,ortho]" ... [--level close] [--open part=share] [--lamps low,cabin] [--dry] [--paint r,g,b] [--sky name,turn] [--light x] [--size w,h] [--n 24] [--seat seat=clip]"""
import paths
import argparse, json, math
import numpy as np
import bpy
import picture, shot
from forms import spin


class Look(picture.Look):
    def make(self, name):
        m = super().make(name)
        if name == "lamp_position" and "position" in self.lamps:  # this lamp glows in the colour of its lens (white, or green on starboard)
            t = m.node_tree
            t.links.new(next(n for n in t.nodes if n.type == "VERTEX_COLOR").outputs[0], t.nodes["Principled BSDF"].inputs["Emission Color"])
        return m


def entry_of(vid):
    return json.load(open(f"{paths.VEHICLES}models/{vid}/entry.json", encoding="utf8"))


def poses(g, parts, shares, steer=0.0, roll=0.0):
    out = {}
    def mat(i):
        if i not in out:
            n = g.nodes[i]
            m = np.eye(4)
            m[:3, 3] = n.get("translation", [0, 0, 0])
            p, s = parts.get(n.get("name")), shares.get(n.get("name"), 0)
            if p and s:
                if "open_m" in p:
                    m[:3, 3] += np.array(p["axis"]) * p["open_m"] * s
                else:
                    m[:3, :3] = spin(p["axis"], p.get("open_deg", 360) * s)
            out[i] = (mat(g.parent[i]) @ m) if i in g.parent else m
        return out[i]
    for i in range(len(g.nodes)):
        mat(i)
    return out


def water():
    m = bpy.data.materials.new("water")
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.010, .035, .042, 1), .06
    tc, n1, n2, add, bump = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeBump"))
    n1.inputs["Scale"].default_value, n2.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n2.inputs["Detail"].default_value = .22, 1.3, 5, 3
    mul = t.nodes.new("ShaderNodeMath")
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", .18
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .55, .5
    for a, c in ((tc.outputs["Object"], n1.inputs[0]), (tc.outputs["Object"], n2.inputs[0]), (n1.outputs[0], add.inputs[0]), (n2.outputs[0], mul.inputs[0]), (mul.outputs[0], add.inputs[1]), (add.outputs[0], bump.inputs["Height"]), (bump.outputs[0], b.inputs["Normal"])):
        t.links.new(a, c)
    shot.add("water", [(-4000, 0, -4000), (4000, 0, -4000), (4000, 0, 4000), (-4000, 0, 4000)], [(3, 2, 1, 0)], m)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("out"), a.add_argument("id"), a.add_argument("views", nargs="*")
    for k, v in dict(level="close", open="", lamps="", paint="", sky="kloofendal_48d_partly_cloudy_puresky,150", size="700,420", seat="", cabin="", hide="").items():
        a.add_argument("--" + k, default=v)
    a.add_argument("--n", type=int, default=10), a.add_argument("--light", type=float, default=.8), a.add_argument("--power", type=float, default=1.0), a.add_argument("--exposure", type=float, default=0.0), a.add_argument("--dry", action="store_true"), a.add_argument("--columns", type=int, default=2)
    o = a.parse_args()
    e = entry_of(o.id)
    parts = {p["node"]: p for p in e["parts"]}
    picture.parts_of, picture.poses = (lambda vid: (parts, e)), poses
    shares = {k: float(v) for k, v in (x.split("=") for x in o.open.split(",") if x)}
    if "all" in shares:
        shares = {k: shares["all"] for k, p in parts.items() if k.startswith(("door", "ramp", "hatch", "crane"))}
    picture.plate_picture("CLM4E27")
    shot.reset(o.n, tuple(int(x) for x in o.size.split(",")))
    bpy.context.scene.cycles.use_denoising = True
    bpy.context.scene.view_settings.exposure = o.exposure
    sky, turn = o.sky.split(",")
    shot.sky(paths.SOURCES + f"hdri/{sky}.hdr", o.light, float(turn))
    paint = tuple(float(x) for x in o.paint.split(",")) if o.paint else tuple(e["paints"][0]["color"])
    look = Look(paint, e["paints"][0].get("flake", 0), o.lamps.split(","), interior=next((c for c in e["interiors"] if c["name"].lower() == o.cabin.lower()), e["interiors"][0]), power=o.power)
    g, _ = picture.load(o.id, o.level, look, shares, hide=set(o.hide.split(",")))
    from riders import Rider
    at = {n["name"]: g.world(i) for i, n in enumerate(g.nodes)}
    for k, x in enumerate(q for q in o.seat.split(",") if q):  # seat=clip:body
        seat, clip = x.split("=")
        clip, _, who = clip.partition(":")
        body, _ = Rider(who or "mf"[k % 2]).seated(clip)
        m = at[seat]
        for name, v, n, t in body:
            c = picture.SKIN[name] if name != "cloth" else ([(.10, .16, .27), (.35, .10, .08), (.30, .28, .24), (.06, .20, .14)][k % 4], .85, 0, 0)
            shot.add(seat + name, v @ m[:3, :3].T + m[:3, 3], t, shot.principled(name, *c), n @ m[:3, :3].T)
    if not o.dry:
        water()
    names = []
    for v in o.views:
        name, _, cam = v.partition(":")
        c = [float(x) for x in cam.split(",")]
        shot.render(f"{o.out}_{name}.png", (c[:3], c[3:6], c[6], c[7] if len(c) > 7 else None))
        names.append(f"{o.out}_{name}.png")
    if len(names) > 1:
        shot.sheet(names, o.out + ".jpg", o.columns)


if __name__ == "__main__":
    main()
