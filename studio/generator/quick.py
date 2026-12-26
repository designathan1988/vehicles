"""Previews without Blender, in a second: python quick.py form BODY OUT [view ...] | python quick.py built BODY OUT [view ...] [--open node=share,..] [--hide a,b] [--zebra] [--coarse]
A view is a name or name:x,y,z,tx,ty,tz,fov_deg."""
import paths
import ctypes, importlib, os, pickle, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "_quick.so")
if not os.path.exists(LIB) or os.path.getmtime(LIB) < os.path.getmtime(os.path.join(HERE, "quick.c")):
    subprocess.check_call(["gcc", "-O3", "-ffast-math", "-shared", "-fPIC", os.path.join(HERE, "quick.c"), "-o", LIB, "-lm"])
_lib = ctypes.CDLL(LIB)
VIEWS = dict(side=(11, .8, 0, 0, .72, 0, 25), front=(0, .9, 10, 0, .72, 0, 14), rear=(0, 1.0, -10, 0, .72, 0, 14), plan=(.01, 11, 0, 0, 0, 0, 25), front34=(4.3, 1.35, 6.2, 0, .62, .2, 34), rear34=(4.3, 1.55, -6.2, 0, .66, -.2, 34),
             nose=(1.3, .95, 4.6, .25, .60, 2.0, 32), tail=(1.4, 1.1, -4.6, .25, .72, -2.0, 32))
COLOURS = dict(paint=(.62, .10, .09), glass_front=(.12, .16, .19), glass_side=(.10, .13, .16), glass_lamp=(.55, .60, .66), gloss_black=(.03, .03, .035), chrome=(.80, .82, .85), plastic=(.09, .09, .095), rubber=(.045, .045, .05), tyre=(.05, .05, .055), rim=(.6, .62, .64), metal=(.45, .46, .48),
               metal_dark=(.14, .14, .15), leather=(.42, .22, .12), fabric=(.25, .26, .28), carpet=(.10, .10, .11), mat=(.13, .13, .14), headliner=(.70, .68, .64), trim_light=(.62, .60, .56), dash_pad=(.12, .12, .13), mesh=(.05, .05, .06), plate=(.85, .85, .88), mirror=(.5, .55, .6), belt=(.12, .12, .13), sign=(.9, .85, .6), livery=(.85, .85, .87),
               lamp_low=(.95, .95, .9), lamp_high=(.9, .9, .9), lamp_drl=(1, 1, 1), lamp_tail=(.75, .04, .04), lamp_brake=(.95, .1, .06), lamp_turn_l=(1, .5, .05), lamp_turn_r=(1, .5, .05), lamp_reverse=(.9, .9, .95), lamp_fog=(.6, .05, .05), lamp_plate=(1, 1, .9), lamp_cabin=(1, .95, .85), lamp_beacon=(.1, .2, 1), brake_paint=(.7, .1, .1))


def picture(p, n, t, colour, view, size=(960, 560), zebra=False):
    eye, to, fov = np.array(view[:3], float), np.array(view[3:6], float), view[6]
    f = to - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0) if abs(f[1]) < .99 else (0, 0, 1))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    w, h = size[0] * 2, size[1] * 2
    q = p - eye
    k = w / 2 / np.tan(np.radians(fov) / 2)
    z = q @ f
    s = np.maximum(z, .05)
    scr = np.column_stack([w / 2 + k * (q @ r) / s, h / 2 - k * (q @ u) / s, z]).astype("f4")
    zb, out, who = np.full(w * h, 1e9, "f4"), np.zeros((w * h, 3), "f4"), np.full(w * h, -1, "i4")
    P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    n4, t4 = np.ascontiguousarray(n, "f4"), np.ascontiguousarray(t, "i4")
    _lib.draw(P(scr), P(n4), P(t4), P(n4), ctypes.c_long(len(t4)), w, h, P(zb), P(out), P(who))
    j, i = np.mgrid[0:h, 0:w]
    d = f + np.outer((i.ravel() + .5 - w / 2) / k, r) - np.outer((j.ravel() + .5 - h / 2) / k, u)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    nn = out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
    back = (nn * d).sum(1) > .05  # seen from behind: shown in magenta, a fault
    ref = d - 2 * (d * nn).sum(1, keepdims=True) * nn
    sky = lambda v: np.where(v[:, 1:2] > 0, np.array([.62, .70, .80]) + (1 - v[:, 1:2].clip(0, 1)) ** 3 * .35, np.array([.24, .23, .22]))
    img = np.array([.80, .82, .85]) * np.ones((w * h, 3))
    hit = who >= 0
    if zebra:
        a = np.arcsin(ref[:, 1].clip(-1, 1)) * 22 / np.pi
        v = np.clip((np.abs((a % 1) - .5) - .25) * 12 + .5, 0, 1)
        img[hit] = np.repeat(v[hit][:, None], 3, 1)
    else:
        sun = np.array([.45, .75, .48])
        lit = (.34 + .22 * nn[:, 1] + .62 * (nn @ sun).clip(0, 1))[:, None]
        fres = (.05 + .5 * (1 - np.abs((nn * d).sum(1))) ** 4)[:, None]
        c = colour[np.maximum(who, 0)]
        img[hit] = (c * lit + sky(ref) * fres + ((ref @ sun).clip(0, 1) ** 60)[:, None] * .5)[hit]
        img[hit & back] = (1, 0, 1)
    img = img.reshape(h, w, 3)
    return (img.reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3)).clip(0, 1) * 255).astype("u1")


def turned(p, axis, deg, at):
    a, c, s = np.asarray(axis, float), np.cos(np.radians(deg)), np.sin(np.radians(deg))
    a = a / np.linalg.norm(a)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return (p - at) @ (np.eye(3) + s * k + (1 - c) * k @ k).T + at, (np.eye(3) + s * k + (1 - c) * k @ k)


def built(name, coarse=False, opened=None, hide=()):
    m = pickle.load(open(paths.WORK + name + ("_coarse" if coarse else "") + ".pkl", "rb"))
    design = importlib.import_module("bodies." + name)
    if not any(q["node"].startswith("wheel") for q in m.pieces):
        import export
        export.wheels(design, m, design.RIM, near=coarse)
    AXES = dict(door_fl=((0, -1, 0), 66), door_rl=((0, -1, 0), 66), door_fr=((0, 1, 0), 66), door_rr=((0, 1, 0), 66), hood=((-1, 0, 0), 66), tailgate=((1, 0, 0), 90), trunk=((1, 0, 0), 66))
    P, N, T, C, at = [], [], [], [], 0
    for q in m.pieces:
        if q["node"] in hide or q["material"] in hide or q["tag"] in hide or q["tag"].split(".")[0] in hide:
            continue
        p, n, node = q["p"], q["n"], q["node"]
        while node:
            if opened and node in AXES and opened.get(node, opened.get("all")):
                p, r = turned(p, AXES[node][0], AXES[node][1] * opened.get(node, opened.get("all")), m.nodes[node][0])
                n = n @ r.T
            node = m.nodes[node][1] if node in m.nodes else None
        P.append(p), N.append(n), T.append(q["t"] + at), C.append(np.tile(COLOURS.get(q["material"], (.5, .5, .5)), (len(q["t"]), 1)))
        at += len(p)
    return np.concatenate(P), np.concatenate(N), np.concatenate(T), np.concatenate(C)


def main():
    a = sys.argv[1:]
    get = lambda k: a.pop(a.index(k) + 1) if k in a else ""
    opened, hide, size = get("--open"), get("--hide"), get("--size")
    zebra, coarse = "--zebra" in a, "--coarse" in a
    kind, name, out, *views = [x for x in a if not x.startswith("--")]
    if kind == "form":
        d = importlib.import_module("bodies." + name)
        pos, nor, grid, q = d.cage().limit(4)
        lo, hi = pos.min(0), pos.max(0)
        print("size", np.round([2 * hi[0], hi[1], hi[2] - lo[2]], 3), "z", round(lo[2], 3), round(hi[2], 3))
        t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        p, n = np.concatenate([pos, pos * [-1, 1, 1]]), np.concatenate([nor, nor * [-1, 1, 1]])
        t = np.concatenate([t, t[:, ::-1] + len(pos)])
        c = np.tile((.45, .46, .48), (len(t), 1))
        from forms import lathe
        r, w, _ = d.TYRE if hasattr(d, "TYRE") else (.33, .225, .2)
        for hub in d.WHEELS.values():
            wp, wn, wt = lathe([(0, w / 2), (r, w / 2), (r, -w / 2), (0, -w / 2)], 40, 30)
            c = np.concatenate([c, np.tile((.05, .05, .05), (len(wt), 1))])
            t, p, n = np.concatenate([t, wt + len(p)]), np.concatenate([p, wp + hub]), np.concatenate([n, wn])
    else:
        p, n, t, c = built(name, coarse, {k: float(v) for k, v in (x.split("=") for x in opened.split(",") if x)}, set(hide.split(",")) if hide else ())
    from PIL import Image
    size = tuple(int(x) for x in size.split(",")) if size else (960, 560)
    ims = []
    for v in views or ["side", "front34", "rear34", "plan"]:
        key, _, cam = v.partition(":")
        for z in ((False, True) if kind == "form" else (zebra,)):
            ims.append(Image.fromarray(picture(p, n, t, c, [float(x) for x in cam.split(",")] if cam else VIEWS[key], size, z)))
    k = 2 if len(ims) > 1 else 1
    s = Image.new("RGB", (size[0] * k, size[1] * -(-len(ims) // k)))
    for i, im in enumerate(ims):
        s.paste(im, (i % k * size[0], i // k * size[1]))
    s.save(out, quality=90)


if __name__ == "__main__":
    main()
