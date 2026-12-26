"""Quick looks without Blender, for finding faults: python peek.py BODY OUT.png [--zebra] [--open N] [--hide name,name] view[:ex,ey,ez,tx,ty,tz,lens] ...
Works on the pickle of build.py, or with --form on the bare cage."""
import paths
import ctypes, importlib, os, pickle, subprocess, sys
import numpy as np
from skin import unit

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "_peek.so")
if not os.path.exists(LIB) or os.path.getmtime(LIB) < os.path.getmtime(os.path.join(HERE, "peek.c")):
    subprocess.check_call(["gcc", "-O3", "-shared", "-fPIC", os.path.join(HERE, "peek.c"), "-o", LIB, "-lm"])
_lib = ctypes.CDLL(LIB)
VIEWS = dict(side=(11, 1.0, 0, 0, .8, 0, 80), front34=(4.6, 1.5, 6.2, 0, .75, .1, 60), rear34=(4.6, 1.7, -6.2, 0, .78, -.1, 60), front=(0, 1.1, 10, 0, .8, 0, 95), rear=(0, 1.2, -10, 0, .8, 0, 95), plan=(.01, 13, 0, 0, 0, 0, 80), high34=(4, 4.6, 5.5, 0, .7, 0, 58), long34=(5.6, 1.8, 7.2, 0, .85, 0, 58), long34r=(5.6, 2.3, -7.2, 0, .85, -.2, 58), longside=(13, 1.1, 0, 0, .9, 0, 80), bedview=(2.4, 3.2, -5.2, 0, .9, -1.2, 45), under=(3, -2.2, 4.5, 0, .4, 0, 50))
COLOUR = dict(paint=(.55, .03, .03), glass_front=(.10, .16, .20), glass_side=(.08, .13, .17), glass_lamp=(.5, .55, .6), gloss_black=(.03, .03, .035), chrome=(.75, .76, .78), rubber=(.03, .03, .03), tyre=(.04, .04, .04), rim=(.6, .61, .63), leather=(.35, .15, .07), fabric=(.2, .19, .19), headliner=(.6, .58, .54), trim_light=(.55, .53, .5), carpet=(.08, .08, .08), metal=(.4, .4, .42), metal_dark=(.15, .15, .16), lamp_tail=(.8, .05, .05), lamp_brake=(1, .1, .08), lamp_drl=(1, 1, 1), lamp_low=(1, 1, .9), lamp_high=(.9, .9, 1), lamp_reverse=(.95, .95, .95), plate=(.9, .9, .9), dash=(.1, .3, .5), screen=(.1, .4, .6), mirror=(.5, .6, .7), mesh=(.02, .02, .02), belt=(.05, .05, .05), bottle=(.8, .8, .8))


def raster(p, t, eye, target, lens, w, h):
    eye, target = np.array(eye, float), np.array(target, float)
    f = unit((target - eye)[None])[0]
    r = np.cross(f, [0, 1.0, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    q = (p - eye) @ np.stack([r, u, f], 1)
    k = lens / 36 * w
    s = np.column_stack([w / 2 + q[:, 0] / np.maximum(q[:, 2], 1e-3) * k, h / 2 - q[:, 1] / np.maximum(q[:, 2], 1e-3) * k, q[:, 2]])
    z, i, a, b = np.full(w * h, 1e9, "f4"), np.full(w * h, -1, "i4"), np.zeros(w * h, "f4"), np.zeros(w * h, "f4")
    s, t = np.ascontiguousarray(s, "f8"), np.ascontiguousarray(t, "i4")
    c = lambda x: x.ctypes.data_as(ctypes.c_void_p)
    _lib.raster(c(s), c(t), ctypes.c_long(len(t)), w, h, c(z), c(i), c(a), c(b))
    return i, a, b


def picture(p, n, t, col, cam, w=900, h=560, zebra=False):
    i, a, b = raster(p, t, cam[:3], cam[3:6], cam[6], w * 2, h * 2)
    out = np.tile(np.array([.55, .60, .66]), (len(i), 1))
    k = i >= 0
    tt, a, b = t[i[k]], a[k][:, None], b[k][:, None]
    m = unit(n[tt[:, 0]] * (1 - a - b) + n[tt[:, 1]] * a + n[tt[:, 2]] * b)
    q = p[tt[:, 0]] * (1 - a - b) + p[tt[:, 1]] * a + p[tt[:, 2]] * b
    e = unit(np.array(cam[:3]) - q)
    back = (m * e).sum(1) < 0
    m[back] *= -1
    r = 2 * (m * e).sum(1, keepdims=True) * m - e
    if zebra:
        c = np.repeat((np.sin(np.arcsin(np.clip(r[:, 1], -1, 1)) * 34) > 0)[:, None] * .85 + .08, 3, 1)
    else:
        sun = unit(np.array([[.5, .75, .45]]))[0]
        base = col[i[k]]
        lit = .38 + .25 * m[:, 1:2] + .55 * np.clip(m @ sun, 0, 1)[:, None]
        sky = np.clip(r[:, 1:2] * 3 + .3, 0, 1) * (.05 + .5 * (1 - np.abs((m * e).sum(1, keepdims=True))) ** 4)
        c = base * lit + sky * .8 + .5 * np.clip(r @ sun, 0, 1)[:, None] ** 60
        c[back] = c[back] * .3 + np.array([.5, 0, .5]) * .7  # faces seen from behind glare in violet
    out[k] = c
    out = out.reshape(h * 2, w * 2, 3).reshape(h, 2, w, 2, 3).mean((1, 3))
    return np.uint8(np.clip(out, 0, 1) ** (1 / 1.8) * 255)


def main():
    from PIL import Image
    args = sys.argv[1:]
    flag = lambda f: args.pop(args.index(f)) and True if f in args else False
    zebra, form = flag("--zebra"), flag("--form")
    val = lambda f, d: (args.pop(args.index(f) + 1), args.pop(args.index(f)))[0] if f in args else d
    hide, only, share = [x for x in val("--hide", "").split(",") if x], [x for x in val("--only", "").split(",") if x], float(val("--open", 0))
    body, out, views = args[0], args[1], args[2:] or ["front34", "rear34", "side", "front"]
    d = importlib.import_module("bodies." + body)
    if form:
        pos, nor, _, q = d.cage().limit(5)
        used = np.unique(q)
        lo, hi = pos[used].min(0), pos[used].max(0)
        print("half width", hi[0].round(4), "top", hi[1].round(4), "low", lo[1].round(3), "z", lo[2].round(4), hi[2].round(4))
        p, n = np.concatenate([pos, pos * [-1, 1, 1]]), np.concatenate([nor, nor * [-1, 1, 1]])
        q = np.concatenate([q, q[:, ::-1] + len(pos)])
        t = np.concatenate([q[:, :3], q[:, [0, 2, 3]]])
        col = np.tile([.42, .43, .45], (len(t), 1))
        from forms import lathe
        for x, y, z in d.WHEELS.values():
            wp, wn, wt = lathe([(0, d.TYRE[1] / 2), (d.TYRE[0], d.TYRE[1] / 2), (d.TYRE[0], -d.TYRE[1] / 2), (0, -d.TYRE[1] / 2)], 48, 40)
            t = np.concatenate([t, wt + len(p)]); p, n = np.concatenate([p, wp + [x, y, z]]), np.concatenate([n, wn]); col = np.concatenate([col, np.tile([.03, .03, .03], (len(wt), 1))])
    else:
        m = pickle.load(open(paths.WORK + body + ".pkl", "rb"))
        ps, ns, ts, cs, at = [], [], [], [], 0
        for k in m.pieces:
            if any(h in k["tag"] or h in k["node"] or h == k["material"] for h in hide) or (only and not any(h in k["tag"] or h in k["node"] for h in only)):
                continue
            ps.append(k["p"]), ns.append(k["n"]), ts.append(k["t"] + at)
            cs.append(np.tile(COLOUR.get(k["material"], (.12, .12, .125)), (len(k["t"]), 1)))
            at += len(k["p"])
        p, n, t, col = np.concatenate(ps), np.concatenate(ns), np.concatenate(ts), np.concatenate(cs)
    ims = []
    for v in views:
        name, _, cam = v.partition(":")
        cam = [float(x) for x in cam.split(",")] if cam else VIEWS[name]
        ims.append(picture(p, n, t, col, cam, zebra=zebra))
    while len(ims) % 2 and len(ims) > 1:
        ims.append(np.zeros_like(ims[0]))
    rows = [np.concatenate(ims[k:k + 2], 1) for k in range(0, len(ims), 2)]
    Image.fromarray(np.concatenate(rows)).save(out, quality=90)


if __name__ == "__main__":
    main()
