"""The five levels side by side, close up and at the distance where each begins."""
import paths
import sys, numpy as np, bpy, shot, picture
from donor import Donor
def fleet(vid, level, root, paint):
    q = next(iter(Donor(f"{picture.ROOT}models/{vid}/{level}.glb").pieces()))
    g = Donor(f"{picture.ROOT}models/{vid}/{level}.glb"); at = g.j["meshes"][0]["primitives"][0]["attributes"]
    col, tag = g.read(at["COLOR_0"])[:, :3].astype(float), g.read(at["TEXCOORD_1"])
    col = np.where((np.abs(tag[:, :1] - 1) < .01) & (tag[:, 1:] >= -.5), col * paint, col)
    ob = shot.add(level, q["p"] @ root[:3, :3].T + root[:3, 3], q["t"], None, q["n"] @ root[:3, :3].T)
    c = ob.data.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.column_stack([col, np.ones(len(col))]).ravel())
    m = shot.principled("fleet", (1, 1, 1), .35, .2, .8); n = m.node_tree.nodes.new("ShaderNodeVertexColor"); n.layer_name = "tint"
    m.node_tree.links.new(n.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); ob.data.materials.append(m)
def main(out, vid="caure_lume"):
    picture.plate_picture(); shot.reset(24, (1500, 420)); shot.sky(paths.SOURCES + "hdri/potsdamer_platz.hdr", 1.0, 40)
    look = picture.Look()
    for k, level in enumerate(("close", "near", "medium", "far", "distant")):
        root = np.eye(4); root[:3, :3] = picture.spin("y", 35); root[:3, 3] = [-9 + 4.4 * k, 0, 0]
        picture.load(vid, level, look, root=root) if k < 2 else fleet(vid, level, root, np.array(look.paint))
    picture.ground(); shot.render(out, ((0, 2.2, 17), (-.2, .55, 0), 27, None))
main(sys.argv[1])
