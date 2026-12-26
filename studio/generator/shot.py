"""Quick pictures in Blender's Cycles, on the processor."""
import math, os
import bpy, numpy as np
from mathutils import Matrix, Vector

UP = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Y up to Blender's Z up


def reset(samples=16, size=(960, 540)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", samples
    s.cycles.use_denoising = samples > 16
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transparent_max_bounces = 4, 2, 2, 8
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = size
    s.render.film_transparent = False
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("w")
    return s


def add(name, points, faces, material=None, normals=None, parent=None):
    me = bpy.data.meshes.new(name)
    points = np.asarray(points, float)
    me.from_pydata([(x, -z, y) for x, y, z in points.tolist()], [], np.asarray(faces).tolist())
    if normals is not None:
        n = np.asarray(normals)
        me.normals_split_custom_set_from_vertices([(x, -z, y) for x, y, z in n.tolist()])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if material:
        me.materials.append(material)
    if parent:
        ob.parent = parent
    return ob


def zebra(count=22):
    m = bpy.data.materials.new("zebra")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new = t.nodes.new
    tex, sep, mul, fr, ramp = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeMath"), new("ShaderNodeMath"), new("ShaderNodeValToRGB")
    asin = new("ShaderNodeMath")
    asin.operation = "ARCSINE"
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", count / math.pi
    fr.operation = "FRACT"
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.47, 0.53
    e, out = new("ShaderNodeEmission"), new("ShaderNodeOutputMaterial")
    t.links.new(tex.outputs["Reflection"], sep.inputs[0])
    t.links.new(sep.outputs["Z"], asin.inputs[0])
    t.links.new(asin.outputs[0], mul.inputs[0])
    t.links.new(mul.outputs[0], fr.inputs[0])
    t.links.new(fr.outputs[0], ramp.inputs[0])
    t.links.new(ramp.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], out.inputs[0])
    return m


def principled(name, colour, rough=0.4, metal=0.0, coat=0.0, emit=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = coat, 0.02
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*colour, 1), emit
    return m


def studio_light(strength=1.0):
    w = bpy.context.scene.world
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    new = t.nodes.new
    tex, sep, ramp, bg, out = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeValToRGB"), new("ShaderNodeBackground"), new("ShaderNodeOutputWorld")
    r = ramp.color_ramp
    r.elements[0].position, r.elements[0].color = 0.0, (0.05, 0.05, 0.055, 1)
    r.elements[1].position, r.elements[1].color = 1.0, (1.1, 1.12, 1.15, 1)
    for pos, c in ((0.49, 0.10), (0.51, 0.55), (0.62, 0.32), (0.80, 0.9)):
        e = r.elements.new(pos)
        e.color = (c, c, c * 1.03, 1)
    mapr = new("ShaderNodeMapRange")
    mapr.inputs[1].default_value = -1
    t.links.new(tex.outputs["Generated"], sep.inputs[0])
    t.links.new(sep.outputs["Z"], mapr.inputs[0])
    t.links.new(mapr.outputs[0], ramp.inputs[0])
    t.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    t.links.new(bg.outputs[0], out.inputs[0])


def sky(path, strength=1.0, turn=0.0, show=True):
    w = bpy.context.scene.world
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    new = t.nodes.new
    tc, mp, env, bg, out = new("ShaderNodeTexCoord"), new("ShaderNodeMapping"), new("ShaderNodeTexEnvironment"), new("ShaderNodeBackground"), new("ShaderNodeOutputWorld")
    env.image = bpy.data.images.load(path)
    mp.inputs["Rotation"].default_value[2] = math.radians(turn)
    for a, b in ((tc.outputs["Generated"], mp.inputs[0]), (mp.outputs[0], env.inputs[0]), (env.outputs[0], bg.inputs[0]), (bg.outputs[0], out.inputs[0])):
        t.links.new(a, b)
    bg.inputs[1].default_value = strength


def camera(eye, target, lens=50, ortho=None):
    cam = bpy.data.cameras.new("c")
    ob = bpy.data.objects.new("c", cam)
    bpy.context.collection.objects.link(ob)
    a, b = Vector((eye[0], -eye[2], eye[1])), Vector((target[0], -target[2], target[1]))
    ob.location = a
    ob.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.type, cam.ortho_scale = "ORTHO", ortho
    cam.lens = lens
    cam.clip_start = 0.01
    bpy.context.scene.camera = ob
    return ob


VIEWS = dict(side=((8, 0.75, 0), (0, 0.75, 0), 50, 4.5), front=((0, 0.75, 8), (0, 0.75, 0), 50, 2.9), rear=((0, 0.75, -8), (0, 0.75, 0), 50, 2.9), plan=((0.0001, 9, 0), (0, 0, 0), 50, 4.5),
             front34=((3.6, 1.35, 5.0), (0, 0.65, 0.15), 62, None), rear34=((3.6, 1.45, -5.0), (0, 0.68, -0.1), 62, None), low34=((2.6, 0.6, 4.6), (0, 0.6, 0.6), 50, None), high34=((3.4, 3.0, 4.4), (0, 0.6, 0.1), 60, None))


def render(path, view):
    cam = camera(*VIEWS[view][:2], VIEWS[view][2], VIEWS[view][3]) if isinstance(view, str) else camera(*view)
    bpy.context.scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def sheet(paths, out, columns=3):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in paths]
    w, h = ims[0].size
    rows = (len(ims) + columns - 1) // columns
    s = Image.new("RGB", (w * columns, h * rows))
    for k, im in enumerate(ims):
        s.paste(im, (k % columns * w, k // columns * h))
    s.save(out, quality=92)
