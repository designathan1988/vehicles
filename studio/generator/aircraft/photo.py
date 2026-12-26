"""Pictures of an aircraft: picture.py with the parts, seats and coloured lamps of `transport`.
python photo.py OUT "name:eye,target,lens" ... --id ID [the options of picture.py]"""
from aero import *
import bpy
import picture

base_look = picture.Look


class Look(base_look):
    def make(self, name):
        """A lamp or screen whose corners carry the mark 1 glows in its own colour."""
        m = super().make(name)
        if not (name.startswith("lamp_") or name in ("screen", "dash")):
            return m
        t = m.node_tree
        N, link, b = t.nodes.new, t.links.new, t.nodes["Principled BSDF"]
        col, uv, sep, mix, up = N("ShaderNodeVertexColor"), N("ShaderNodeUVMap"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMix"), N("ShaderNodeVectorMath")
        col.layer_name, uv.uv_map, mix.data_type = "tint", "mark", "RGBA"
        link(uv.outputs[0], sep.inputs[0]), link(sep.outputs[0], mix.inputs[0])
        e = b.inputs["Emission Color"]
        if e.is_linked:
            link(e.links[0].from_socket, mix.inputs[6])
        else:
            mix.inputs[6].default_value = e.default_value
        up.operation = "SCALE"
        up.inputs[3].default_value = 1.0 if name in ("screen", "dash") else 1.7
        link(col.outputs[0], up.inputs[0]), link(up.outputs[0], mix.inputs[7]), link(mix.outputs[2], e)
        return m


def parts_of(vid):
    e = json.load(open(f"{picture.ROOT}models/{vid}/entry.json", encoding="utf8"))
    picture.CLIPS.update({k[5:]: v for k, v in e.get("seat_clips", {}).items()})
    return {p["node"]: p for p in e["parts"]}, e


def poses(g, parts, shares, steer=0.0, roll=0.0):
    out = {}
    def mat(i):
        if i not in out:
            n, m = g.nodes[i], np.eye(4)
            m[:3, 3] = n.get("translation", [0, 0, 0])
            p, s = parts.get(n.get("name")), shares.get(n.get("name"))
            if p and s:
                if p["moves"] == "slide":
                    m[:3, 3] += np.array(p["axis"]) * p["open_m"] * s
                else:
                    m[:3, :3] = spin(p["axis"], p.get("open_deg", 360) * s)
            out[i] = mat(g.parent[i]) @ m if i in g.parent else m
        return out[i]
    for i in range(len(g.nodes)):
        mat(i)
    return out


picture.Look, picture.parts_of, picture.poses = Look, parts_of, poses
if __name__ == "__main__":
    picture.main()
