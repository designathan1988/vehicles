"""The five levels of a motorcycle or a bicycle side by side. python cycle_levels.py OUT.png NAME r,g,b"""
import paths
import sys
import numpy as np
import cycle_picture, picture, shot


def fleet_from(vid, level, root, paint):
    """The mesh of a far level with its own colours."""
    from donor import Donor
    g = Donor(f"{picture.ROOT}models/{vid}/{level}.glb")
    q, at = next(iter(g.pieces())), g.j["meshes"][0]["primitives"][0]["attributes"]
    col, tag = g.read(at["COLOR_0"])[:, :3].astype(float), g.read(at["TEXCOORD_1"])
    col = np.where((np.abs(tag[:, :1] - 1) < .01) & (tag[:, 1:] >= -.5), col * paint, col)
    m = shot.principled("fleet" + level, (1, 1, 1), .35, .2, .8)
    n = m.node_tree.nodes.new("ShaderNodeVertexColor")
    n.layer_name = "tint"
    m.node_tree.links.new(n.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob = shot.add(level, q["p"] @ root[:3, :3].T + root[:3, 3], q["t"], m, q["n"] @ root[:3, :3].T)
    c = ob.data.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    c.data.foreach_set("color", np.column_stack([col, np.ones(len(col))]).ravel())


if __name__ == "__main__":
    out, vid, paint = sys.argv[1], sys.argv[2], tuple(float(v) for v in sys.argv[3].split(","))
    entry = next(v for v in picture.json.load(open(picture.ROOT + "vehicles.json"))["vehicles"] if v["id"] == vid)
    picture.poses = cycle_picture.poses
    picture.plate_picture()
    shot.reset(20, (1600, 420))
    shot.sky(paths.SOURCES + "hdri/potsdamer_platz_1k.hdr", 1.3, 40)
    look = picture.Look(paint, interior={**entry["interiors"][0], "rim": entry["rims"][0]["color"]})
    for k, level in enumerate(("close", "near", "medium", "far", "distant")):
        root = np.eye(4)
        root[:3, :3], root[:3, 3] = picture.spin("y", 38), [-3.9 + 1.95 * k, 0, 0]
        picture.load(vid, level, look, root=root) if k < 2 else fleet_from(vid, level, root, np.array(paint))
    picture.ground()
    shot.render(out, ((0, 1.5, 9), (0, .60, 0), 33, None))
