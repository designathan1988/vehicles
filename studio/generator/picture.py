"""Pictures of the delivered .glb files with the shared textures, in Cycles.
python picture.py OUT "name[:camera]" ... [--id caure_lume] [--level close] [--open part=share,..] [--lamps low,tail,..] [--people driver=m,..] [--paint r,g,b] [--sky name,turn] [--light x] [--steer rad]"""
import paths
import argparse, json, math, os
import numpy as np
import bpy
import shot
from donor import Donor
from forms import spin
from skin import unit

ROOT = paths.VEHICLES
BOOK = json.load(open(ROOT + "materials/materials.json"))
from view import VIEWS

VIEWS = dict(VIEWS, front34="4.1,1.30,5.6,.0,.64,.12,60", rear34="4.1,1.45,-5.6,.0,.66,-.12,60", profile="11,1.05,0,0,.74,0,80", lampclose="1.55,.98,3.1,.58,.70,1.72,80", wheelclose="2.35,.55,2.15,.82,.34,1.18,85",
             backseat="0,1.21,-.40,.03,.86,.9,15", dooropen="2.35,1.28,-.05,.30,.76,.26,36", allopen="4.4,2.5,5.2,0,.75,0,60", allopenrear="4.2,2.3,-5.4,0,.75,-.2,60")


def image(name, colour=False):
    im = bpy.data.images.load(ROOT + "materials/" + name, check_existing=True)
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return im


class Look:
    def __init__(self, paint=(.30, .012, .012), flake=.55, lamps=(), interior=None, power=1.0):
        self.paint, self.flake, self.lamps, self.made, self.interior, self.power = paint, flake, set(lamps), {}, interior or {}, power

    def get(self, name):
        if name not in self.made:
            self.made[name] = self.make(name)
        return self.made[name]

    def make(self, name):
        e = BOOK["materials"].get(name, {})
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        t = m.node_tree
        N, link = t.nodes.new, t.links.new
        if name.startswith("glass"):
            t.nodes.clear()
            clear, gloss, mix, fres, out, geo, ior = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeMixShader"), N("ShaderNodeFresnel"), N("ShaderNodeOutputMaterial"), N("ShaderNodeNewGeometry"), N("ShaderNodeMapRange")
            clear.inputs[0].default_value = (*[c * e["through"] for c in e["tint"]], 1)
            gloss.inputs["Roughness"].default_value = .012
            ior.inputs[3].default_value, ior.inputs[4].default_value = 1.5, 1 / 1.5
            for a, b in ((geo.outputs["Backfacing"], ior.inputs[0]), (ior.outputs[0], fres.inputs[0]), (fres.outputs[0], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (gloss.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
                link(a, b)
            return m
        b = t.nodes["Principled BSDF"]
        col = N("ShaderNodeVertexColor")
        col.layer_name = "tint"
        rgb = lambda c: (*c, 1)
        def times(x, y):
            q = N("ShaderNodeMix")
            q.data_type, q.blend_type = "RGBA", "MULTIPLY"
            q.inputs[0].default_value = 1
            for s, v in ((q.inputs[6], x), (q.inputs[7], y)):
                link(v, s) if hasattr(v, "is_linked") or hasattr(v, "node") else setattr(s, "default_value", rgb(v))
            return q.outputs[2]
        base = e.get("color", (1, 1, 1))
        if name in ("paint", "paint_roof"):
            base = self.paint
        elif name in self.interior:
            base = self.interior[name]
        colour = times(col.outputs[0], base)
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = e.get("roughness", .5), e.get("metallic", 0)
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = e.get("coat", 0), e.get("coat_roughness", .03)
        uv = N("ShaderNodeUVMap")
        uv.uv_map = "uv"
        def tex(file, scale=1.0, is_colour=False):
            q, mp = N("ShaderNodeTexImage"), N("ShaderNodeMapping")
            q.image = image(file, is_colour)
            mp.inputs["Scale"].default_value = (scale, scale, 1)
            link(uv.outputs[0], mp.inputs[0]), link(mp.outputs[0], q.inputs[0])
            return q
        def bump(file, scale, strength):
            nm = N("ShaderNodeNormalMap")
            nm.uv_map = "uv"
            nm.inputs[0].default_value = strength
            link(tex(file, scale).outputs[0], nm.inputs[1])
            link(nm.outputs[0], b.inputs["Normal"])
        if name in ("paint", "paint_roof"):
            b.inputs["Metallic"].default_value = self.flake * .75
            nm = N("ShaderNodeNormalMap")
            nm.uv_map = "uv"
            nm.inputs[0].default_value = self.flake * .55
            link(tex(BOOK["textures"]["flakes"], 28).outputs[0], nm.inputs[1])
            link(nm.outputs[0], b.inputs["Normal"])
        if "detail" in e:
            d = tex(e["detail"], 1 / e["tile"])
            sep, two, r2 = N("ShaderNodeSeparateColor"), N("ShaderNodeMath"), N("ShaderNodeMath")
            link(d.outputs[0], sep.inputs[0])
            two.operation = r2.operation = "MULTIPLY"
            two.inputs[1].default_value, r2.inputs[1].default_value = 2, 2 * e["roughness"]
            link(sep.outputs[0], two.inputs[0]), link(sep.outputs[1], r2.inputs[0])
            comb = N("ShaderNodeCombineColor")
            for k in range(3):
                link(two.outputs[0], comb.inputs[k])
            colour = times(colour, comb.outputs[0])
            link(r2.outputs[0], b.inputs["Roughness"])
            bump(e["normal"], 1 / e["tile"], .8)
        if name == "tyre":
            k = tex(e["mask"])
            sep, comb = N("ShaderNodeSeparateColor"), N("ShaderNodeCombineColor")
            link(k.outputs[0], sep.inputs[0])
            for q in range(3):
                link(sep.outputs[0], comb.inputs[q])
            colour = times(colour, comb.outputs[0])
            bump(e["normal"], 1, 1.0)
        if name in ("leather", "carpet"):  # seams of thread
            mark, wave, mixc, xy, dash_ = N("ShaderNodeUVMap"), N("ShaderNodeMath"), N("ShaderNodeMix"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeSeparateXYZ")
            mark.uv_map = "mark"
            link(mark.outputs[0], xy.inputs[0]), link(uv.outputs[0], dash_.inputs[0])
            fr, gt, both, mid, near = (N("ShaderNodeMath") for _ in range(5))
            fr.operation, gt.operation, both.operation, mid.operation, near.operation = "FRACT", "LESS_THAN", "MULTIPLY", "SUBTRACT", "COMPARE"
            wave.operation = "MULTIPLY"
            wave.inputs[1].default_value = 1 / .0075
            link(dash_.outputs[0], wave.inputs[0]), link(wave.outputs[0], fr.inputs[0]), link(fr.outputs[0], gt.inputs[0])
            gt.inputs[1].default_value = .66
            near.inputs[1].default_value, near.inputs[2].default_value = .5, .24
            link(dash_.outputs[1], near.inputs[0])
            link(gt.outputs[0], both.inputs[0]), link(near.outputs[0], both.inputs[1])
            both2 = N("ShaderNodeMath")
            both2.operation = "MULTIPLY"
            link(both.outputs[0], both2.inputs[0]), link(xy.outputs[0], both2.inputs[1])
            mixc.data_type = "RGBA"
            link(both2.outputs[0], mixc.inputs[0]), link(colour, mixc.inputs[6])
            mixc.inputs[7].default_value = rgb(self.interior.get("thread", BOOK["materials"]["leather"]["thread"]))
            colour = mixc.outputs[2]
        if name == "plate":
            q = tex("plate_now.png" if os.path.exists(ROOT + "materials/plate_now.png") else "plate.png", 1, True)
            q.image = bpy.data.images.load(paths.WORK + "plate_now.png", check_existing=True)
            colour = q.outputs[0]
        elif name == "livery":  # stickers: a picture with holes, coloured by the corners
            q = tex(e["picture"], 1, True)
            colour = times(colour, q.outputs[0])
            link(q.outputs[1], b.inputs["Alpha"])
        elif "picture" in e:
            q = tex(e["picture"], 1, True)
            q.extension = "EXTEND"
            vv = N("ShaderNodeVectorMath")
            colour = times((.02, .02, .02), (1, 1, 1))
            link(q.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = e.get("glow", 1) * (.9 if "off" not in self.lamps else 0) * self.power
        kind = name[5:]
        if name.startswith("lamp_"):
            on = kind in self.lamps
            if on:
                b.inputs["Emission Color"].default_value = rgb(e["emission"])
                b.inputs["Emission Strength"].default_value = e["power"] * .8 * self.power
        link(colour, b.inputs["Base Color"])
        return m


OPENING = None


def parts_of(vid):
    book = json.load(open(ROOT + "vehicles.json"))
    entry = next(v for v in book["vehicles"] + book.get("transport", []) if v["id"] == vid)
    return {p["node"]: p for p in entry["parts"]}, entry


def poses(g, parts, shares, steer=0.0, roll=0.0):
    """World matrix of every node with its parts moved."""
    out = {}
    def mat(i):
        if i in out:
            return out[i]
        n = g.nodes[i]
        m = np.eye(4)
        m[:3, 3] = n.get("translation", [0, 0, 0])
        name = n.get("name")
        p = parts.get(name)
        r = np.eye(3)
        if name and (name.startswith("wheel_f") or name.startswith("carrier_f")):
            r = spin("y", math.degrees(steer)) @ (spin("x", math.degrees(roll)) if name.startswith("wheel") else np.eye(3))
        elif name and name.startswith("wheel_r"):
            r = spin("x", math.degrees(roll))
        elif name == "steering_wheel":
            r = spin(p["axis"], math.degrees(steer) * p["ratio"])
        elif p and name in shares:
            if p["moves"] == "hinge":
                r = spin(p["axis"], p["open_deg"] * shares[name])
            else:  # a sliding door first steps out of its frame
                k = shares[name] if "first" not in p else max(0.0, (shares[name] - .06) / .94)
                m[:3, 3] += np.array(p["axis"]) * p["open_m"] * k + np.array(p.get("first", (0, 0, 0))) * min(1.0, shares[name] / .14)
        m[:3, :3] = r
        out[i] = (mat(g.parent[i]) @ m) if i in g.parent else m
        return out[i]
    for i in range(len(g.nodes)):
        mat(i)
    return out


def load(vid, level, look, shares=None, steer=0.0, roll=0.0, root=np.eye(4), hide=()):
    g = Donor(f"{ROOT}models/{vid}/{level}.glb")
    parts, _ = parts_of(vid)
    place = poses(g, parts, shares or {}, steer, roll)
    for i, n in enumerate(g.nodes):
        if "mesh" not in n or n["name"] in hide:
            continue
        w = root @ place[i]
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            at = p["attributes"]
            v = g.read(at["POSITION"]) @ w[:3, :3].T + w[:3, 3]
            nn = g.read(at["NORMAL"]) @ w[:3, :3].T
            t = g.read(p["indices"]).reshape(-1, 3)
            name = g.j["materials"][p["material"]]["name"]
            ob = shot.add(f"{n['name']}:{name}", v, t, look.get(name), nn)
            me = ob.data
            loops = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", loops)
            for key, layer in (("TEXCOORD_0", "uv"), ("TEXCOORD_1", "mark")):
                l = me.uv_layers.new(name=layer)
                if key in at:
                    q = g.read(at[key]).astype(float).copy()
                    if layer == "uv":
                        q[:, 1] = 1 - q[:, 1]
                    l.data.foreach_set("uv", q[loops].ravel())
            c = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
            q = g.read(at["COLOR_0"]).astype(float)
            c.data.foreach_set("color", np.column_stack([q[:, :3], np.ones(len(q))]).ravel())
    return g, place


def plate_picture(text="CLM4E27"):
    from PIL import Image
    a = Image.open(ROOT + "materials/plate.png").convert("RGB")
    W, H = a.width, a.height // 2
    out = a.crop((0, 0, W, H))
    for k, ch in enumerate(text):
        i = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789".index(ch)
        cell = a.crop((i % 18 * W // 18 + 2, H + i // 18 * H // 2 + 4, (i % 18 + 1) * W // 18 - 2, H + (i // 18 + 1) * H // 2 - 4))
        w = 158
        out.paste(cell.resize((w, 300)), (74 + k * 186, 142))
    out.save(paths.WORK + "plate_now.png")


def ground(colour=(.060, .060, .062), rough=.85, y=0.0):
    m = shot.principled("ground", colour, rough)
    t = m.node_tree
    n, r, tc = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeMapRange"), t.nodes.new("ShaderNodeTexCoord")
    n.inputs["Scale"].default_value = 120
    r.inputs[3].default_value, r.inputs[4].default_value = .72, 1.25
    mul = t.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1
    mul.inputs[6].default_value = (*colour, 1)
    t.links.new(tc.outputs["Object"], n.inputs[0]), t.links.new(n.outputs[0], r.inputs[0]), t.links.new(r.outputs[0], mul.inputs[7]), t.links.new(mul.outputs[2], t.nodes["Principled BSDF"].inputs["Base Color"])
    shot.add("ground", [(-60, y, -60), (60, y, -60), (60, y, 60), (-60, y, 60)], [(3, 2, 1, 0)], m)


SKIN = dict(cloth=((.10, .16, .27), .85, 0, 0), skin=((.50, .29, .20), .5, 0, 0), hair=((.025, .018, .012), .6, 0, 0), eye=((.8, .8, .8), .2, 0, 0))
CLIPS = dict(driver="carDrive", front="carRide", rear_l="carRearRide", rear_c="carRearRide", rear_r="carRearRide")


def sitting(entry):
    """The movement of who sits in each seat: as the kit says for the base, or as boarding.glb ends."""
    return {**CLIPS, **{k[5:]: v for k, v in entry.get("seat_clips", {}).items()}, **{k[6:-2]: v["seated"] for k, v in (entry.get("boarding") or {}).items() if k.startswith("enter_")}}


def people(g, items, clips=None):
    from riders import Rider
    at = {n["name"]: g.world(i) for i, n in enumerate(g.nodes)}
    clothes = [(.10, .16, .27), (.35, .10, .08), (.30, .28, .24), (.06, .20, .14), (.4, .3, .08)]
    for k, item in enumerate(items):
        seat, who = item.split("=")
        body, _ = Rider(who).seated((clips or CLIPS).get(seat, "chairSit"))
        turn, place = at["seat_" + seat][:3, :3], at["seat_" + seat][:3, 3]
        for name, v, n, t in body:
            c = SKIN[name] if name != "cloth" else (clothes[k % 5], .85, 0, 0)
            shot.add(seat + name, v @ turn.T + place, t, shot.principled(name, *c), n @ turn.T)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("out"); a.add_argument("views", nargs="*"); a.add_argument("--id", default="caure_lume"); a.add_argument("--level", default="close"); a.add_argument("--open", default=""); a.add_argument("--lamps", default=""); a.add_argument("--people", default="")
    a.add_argument("--paint", default=".30,.012,.012"); a.add_argument("--flake", type=float, default=.55); a.add_argument("--sky", default="potsdamer_platz,40"); a.add_argument("--light", type=float, default=1.0); a.add_argument("--steer", type=float, default=0); a.add_argument("--size", default="1200,720")
    a.add_argument("--n", type=int, default=32); a.add_argument("--columns", type=int, default=2); a.add_argument("--plate", default="CLM4E27"); a.add_argument("--exposure", type=float, default=0); a.add_argument("--hide", default=""); a.add_argument("--power", type=float, default=1.0); a.add_argument("--cabin", default="")
    o = a.parse_args()
    shares = {k: float(v) for k, v in (x.split("=") for x in o.open.split(",") if x)}
    parts, entry = parts_of(o.id)
    if "all" in shares:
        shares = {k: shares["all"] for k, p in parts.items() if not k.startswith(("glass", "wiper", "steer", "needle", "wheel"))}
    for k, p in parts.items():  # the doors of a bus open all their leaves
        if k in shares and "leaves" in p:
            shares.update({leaf: shares[k] for leaf in p["leaves"]})
            del shares[k]
    plate_picture(o.plate)
    shot.reset(o.n, tuple(int(x) for x in o.size.split(",")))
    bpy.context.scene.view_settings.exposure = o.exposure
    sky, turn = o.sky.split(",")
    shot.sky(paths.SOURCES + f"hdri/{sky}.hdr", o.light, float(turn))
    look = Look(tuple(float(x) for x in o.paint.split(",")), o.flake, o.lamps.split(","), interior=next((c for c in entry['interiors'] if c['name'].lower() == o.cabin.lower()), None), power=o.power)
    g, _ = load(o.id, o.level, look, shares, o.steer, hide=set(o.hide.split(",")))
    people(g, [x for x in o.people.split(",") if x], sitting(entry))
    ground()
    names = []
    for v in o.views:
        name, _, cam = v.partition(":")
        cam = [float(x) for x in (cam or VIEWS[name]).split(",")]
        shot.render(f"{o.out}_{name}.png", (cam[:3], cam[3:6], cam[6], None)); names.append(f"{o.out}_{name}.png")
    if len(names) > 1:
        shot.sheet(names, o.out + ".jpg", o.columns)


if __name__ == "__main__":
    main()
