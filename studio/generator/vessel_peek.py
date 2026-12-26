"""A quick look at a vessel under construction without Blender: python vessel_peek.py OUT NAME "x,y,z,tx,ty,tz,lens" ... [--near] [--hide=node,node] [--both] (a few seconds, one thread)"""
import importlib, sys
import numpy as np
from PIL import Image


def soup(v, hide=()):
    q = {k: x for k, x in v.groups().items() if k[0] not in hide}
    P, N, C, G = [], [], [], []
    for (node, mat), (p, n, t, c, _) in q.items():
        if node in v.shared:
            continue
        col = c if mat not in ("paint", "leather", "fabric") else c * dict(paint=(.02, .08, .22), leather=(.5, .47, .4), fabric=(.06, .12, .2))[mat]
        P.append(p[t]), N.append(n[t]), C.append(col[t]), G.append(np.full(len(t), mat.startswith("glass")))
    for name, (at, _, m) in v.nodes.items():
        for (node, mat), (p, n, t, c, _) in q.items() if m else ():
            if node == m:
                P.append(p[t] + at), N.append(n[t]), C.append(c[t]), G.append(np.full(len(t), False))
    return (np.concatenate(x) for x in (P, N, C, G))


def draw(P, N, C, G, eye, at, lens, size=(700, 420), both=False):
    W, H = size
    eye, at = np.array(eye, float), np.array(at, float)
    f = (at - eye) / np.linalg.norm(at - eye)
    r = np.cross(f, [0, 1.0, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    q = (P - eye) @ np.stack([r, u, f], 1)
    k = lens / 36 * W
    ok = (q[:, :, 2] > .05).all(1)
    face = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    if both:  # as Cycles sees it: plates from behind too, in red
        back = ((eye - P[:, 0]) * face).sum(1) <= 0
        C = np.where(back[:, None, None], np.array([.8, .02, .02]), C)
    else:
        ok &= ((eye - P[:, 0]) * face).sum(1) > 0
    q, N, C, G = q[ok], N[ok], C[ok], G[ok]
    x, y = W / 2 + q[:, :, 0] / q[:, :, 2] * k, H / 2 - q[:, :, 1] / q[:, :, 2] * k
    w = 1 / q[:, :, 2]
    sun = np.array([.55, .65, .52])
    lit = .30 + .20 * N[:, :, 1:2] + .75 * np.clip((N @ sun)[:, :, None], 0, 1)
    col = C * lit
    im, zb = np.tile(np.array([.35, .45, .55]), (H, W, 1)), np.zeros((H, W))
    glass = np.zeros((H, W))
    x0, x1, y0, y1 = np.clip(np.floor(x.min(1)), 0, W).astype(int), np.clip(np.ceil(x.max(1)) + 1, 0, W).astype(int), np.clip(np.floor(y.min(1)), 0, H).astype(int), np.clip(np.ceil(y.max(1)) + 1, 0, H).astype(int)
    det = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])
    for i in np.where((x1 > x0) & (y1 > y0) & (np.abs(det) > 1e-6))[0]:
        X, Y = np.arange(x0[i], x1[i]) + .5, np.arange(y0[i], y1[i])[:, None] + .5
        b = ((X - x[i, 0]) * (y[i, 2] - y[i, 0]) - (x[i, 2] - x[i, 0]) * (Y - y[i, 0])) / det[i]
        c = ((x[i, 1] - x[i, 0]) * (Y - y[i, 0]) - (X - x[i, 0]) * (y[i, 1] - y[i, 0])) / det[i]
        a = 1 - b - c
        z = a * w[i, 0] + b * w[i, 1] + c * w[i, 2]
        s = np.s_[y0[i]:y1[i], x0[i]:x1[i]]
        m = (a >= 0) & (b >= 0) & (c >= 0) & (z > zb[s])
        if G[i]:
            glass[s] = np.where(m, np.maximum(glass[s], z), glass[s])
            continue
        zb[s] = np.where(m, z, zb[s])
        im[s] = np.where(m[..., None], a[..., None] * col[i, 0] + b[..., None] * col[i, 1] + c[..., None] * col[i, 2], im[s])
    im = np.where((glass > zb)[..., None], im * .6 + [.03, .05, .06], im)
    return Image.fromarray(np.uint8(np.clip(im, 0, 1) ** .4545 * 255))


if __name__ == "__main__":
    near = "--near" in sys.argv
    hide = [q for x in sys.argv if x.startswith("--hide=") for q in x[7:].split(",")]
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    s = list(soup(importlib.import_module("vessels." + a[1]).build(int(near)), hide))
    ims = []
    for c in a[2:]:
        c = [float(x) for x in c.split(",")]
        ims.append(draw(*s, c[:3], c[3:6], c[6], both="--both" in sys.argv))
    out = Image.new("RGB", (1400, 420 * -(-len(ims) // 2)))
    for k, im in enumerate(ims):
        out.paste(im, (k % 2 * 700, k // 2 * 420))
    out.save(a[0])
