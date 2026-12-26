"""Pictures of a model under construction."""
import paths
import sys
import numpy as np
import shot

MATS = dict(paint=((.42, .03, .025), .28, .35, 1), gloss_black=((.006, .006, .007), .08, 0, .5), plastic=((.018, .018, .019), .55, 0, 0), glass_front=((.02, .025, .025), .03, 0, 1), glass_side=((.02, .025, .025), .03, 0, 1),
            glass_lamp=((.25, .27, .3), .05, .6, 1), tyre=((.018, .018, .018), .85, 0, 0), rim=((.62, .62, .64), .22, 1, .5), rubber=((.015, .015, .015), .7, 0, 0),
            chrome=((.8, .8, .8), .08, 1, 0), metal=((.35, .35, .36), .38, 1, 0), brake=((.42, .41, .40), .28, 1, 0), brake_paint=((.35, .02, .02), .35, 0, .6), mesh=((.008, .008, .008), .6, 0, 0), mirror=((.85, .87, .9), .02, 1, 0), plate=((.75, .75, .75), .4, 0, 0),
            lamp_tail=((.35, .008, .008), .1, 0, 1), lamp_brake=((.45, .01, .01), .1, 0, 1), lamp_fog=((.4, .01, .01), .1, 0, 1), lamp_turn_l=((.8, .28, .02), .12, 0, 1), lamp_turn_r=((.8, .28, .02), .12, 0, 1), lamp_low=((.75, .8, .85), .03, .2, 1), lamp_high=((.75, .8, .85), .03, .2, 1),
            leather=((.030, .029, .030), .42, 0, 0), fabric=((.10, .10, .105), .85, 0, 0), carpet=((.022, .022, .023), .95, 0, 0), mat=((.016, .016, .017), .9, 0, 0), dash=((.05, .30, .45), .2, 0, 0), screen=((.05, .15, .40), .1, 0, 0), dash_pad=((.022, .022, .023), .55, 0, 0), headliner=((.50, .49, .47), .9, 0, 0), trim_light=((.46, .45, .43), .7, 0, 0), belt=((.02, .02, .021), .6, 0, 0), lamp_cabin=((.8, .8, .75), .3, 0, 0),
            metal_dark=((.035, .036, .038), .5, .6, 0), bottle=((.75, .74, .68), .35, 0, 0), lamp_turn_none=((.75, .55, .02), .4, 0, 0), lamp_brake_none=((.5, .02, .02), .4, 0, 0), lamp_blue_none=((.02, .12, .5), .4, 0, 0),
            lamp_drl=((.85, .87, .9), .15, 0, 1), lamp_reverse=((.8, .8, .8), .15, 0, 1), lamp_plate=((.8, .8, .8), .2, 0, 0))
GLASS = dict(glass_front=((.90, .95, .93), .62), glass_side=((.55, .60, .58), .50), glass_lamp=((.95, .97, 1), .93))


SKY, TURN = 'potsdamer_platz', 40


def scene(model, zebra=False, samples=24, size=(960, 540), mats=None):
    shot.reset(samples, size)
    shot.studio_light(1.0) if zebra else shot.sky(paths.SOURCES + 'hdri/' + SKY + '.hdr', 1.0, TURN)
    made = {}
    z = shot.zebra() if zebra else None
    for node, mat, p, n, t, uv in model.merged():
        if mat not in made:
            c = (mats or MATS).get(mat, ((.3, .3, .3), .5, 0, 0))
            made[mat] = glass(mat) if mat in GLASS and not zebra else z if zebra and mat in ("paint", "glass_front", "glass_side", "glass_lamp", "lamp_tail", "gloss_black") else shot.principled(mat, *c)
        shot.add(f"{node}:{mat}", p, t, made[mat], n)
    shot.add("floor", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(3, 2, 1, 0)], shot.principled("f", (0.16, 0.16, 0.165), 0.6))


def glass(name):
    """A thin pane: tinted light passes straight, the coat reflects."""
    bpy = shot.bpy
    colour, through = GLASS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new = t.nodes.new
    clear, gloss, mix, fres, out = new("ShaderNodeBsdfTransparent"), new("ShaderNodeBsdfGlossy"), new("ShaderNodeMixShader"), new("ShaderNodeFresnel"), new("ShaderNodeOutputMaterial")
    clear.inputs[0].default_value = (*[c * through for c in colour], 1)
    gloss.inputs["Roughness"].default_value = 0.01
    geo, ior = new("ShaderNodeNewGeometry"), new("ShaderNodeMapRange")
    ior.inputs[3].default_value, ior.inputs[4].default_value = 1.5, 1 / 1.5
    t.links.new(geo.outputs["Backfacing"], ior.inputs[0])
    t.links.new(ior.outputs[0], fres.inputs[0])
    for a, b in ((fres.outputs[0], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (gloss.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        t.links.new(a, b)
    return m


def wheels_on(hubs, spec, style="twin"):
    import wheels
    turning, fixed = wheels.wheel(spec, style)
    made = {}
    for hub in hubs:
        s = np.sign(hub[0])
        for part in (turning, fixed):
            for mat, q in part.items():
                made.setdefault(mat, shot.principled(mat, *MATS[mat]))
                shot.add(mat, q[0] * [s, 1, 1] + hub, q[2] if s > 0 else q[2][:, ::-1], made[mat], q[1] * [s, 1, 1])


def simple_wheels(hubs, r, w):
    bpy = shot.bpy
    dark, rim = shot.principled("ty", (.012, .012, .012), .8), shot.principled("ri", (.45, .45, .47), .25, 1)
    for x, y, z in hubs:
        for rr, ww, m in ((r, w, dark), (r * .70, w + .004, rim)):
            bpy.ops.mesh.primitive_cylinder_add(radius=rr, depth=ww, vertices=96, location=(x, -z, y), rotation=(0, np.pi / 2, 0))
            bpy.context.object.data.materials.append(m)


def fill(model, poses, zebra=False, hide=(), only=()):
    made, z = {}, shot.zebra() if zebra else None
    for node, mat, p, n, t, uv in model.merged():
        if node in hide or mat in hide or (only and node not in only and mat not in only):
            continue
        if mat not in made:
            made[mat] = glass(mat) if mat in GLASS and not zebra else z if zebra and mat in ("paint", "glass_front", "glass_side", "glass_lamp", "gloss_black") else shot.principled(mat, *MATS.get(mat, ((.3, .3, .3), .5, 0, 0)))
        r, d = poses[node]
        shot.add(f"{node}:{mat}", p @ r.T + d, t, made[mat], n @ r.T)
    shot.add("floor", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(3, 2, 1, 0)], shot.principled("f", (0.16, 0.16, 0.165), 0.6))
