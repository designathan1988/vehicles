"""Whose faces are seen from behind: python whose.py BODY view:x,y,z,tx,ty,tz,fov [--open ..]. Lists the pieces by their share of the picture."""
import ctypes, importlib, pickle, sys
import numpy as np
import quick, paths

def main(name, views, opened):
    m = pickle.load(open(paths.WORK + name + ".pkl", "rb"))
    d = importlib.import_module("bodies." + name)
    if not any(q["node"].startswith("wheel") for q in m.pieces):
        import export
        export.wheels(d, m, d.RIM)
    AX = dict(door_fl=((0, -1, 0), 66), door_rl=((0, -1, 0), 66), door_fr=((0, 1, 0), 66), door_rr=((0, 1, 0), 66), hood=((-1, 0, 0), 66), tailgate=((1, 0, 0), 90), trunk=((1, 0, 0), 66))
    P, N, T, tag, at = [], [], [], [], 0
    for k, q in enumerate(m.pieces):
        p, n, node = q["p"], q["n"], q["node"]
        while node:
            if opened and node in AX:
                p, r = quick.turned(p, *AX[node], m.nodes[node][0]); n = n @ r.T
            node = m.nodes[node][1] if node in m.nodes else None
        P.append(p), N.append(n), T.append(q["t"] + at), tag.append(np.full(len(q["t"]), k)); at += len(p)
    P, N, T, tag = map(np.concatenate, (P, N, T, tag))
    for v in views:
        key, _, cam = v.partition(":")
        x = [float(a) for a in cam.split(",")]
        eye, to = np.array(x[:3]), np.array(x[3:6])
        f = to - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f)
        w, h = 960, 560; k = w / 2 / np.tan(np.radians(x[6]) / 2); q = P - eye; z = q @ f; s = np.maximum(z, .05)
        scr = np.column_stack([w / 2 + k * (q @ r) / s, h / 2 - k * (q @ u) / s, z]).astype("f4")
        zb, out, who = np.full(w * h, 1e9, "f4"), np.zeros((w * h, 3), "f4"), np.full(w * h, -1, "i4")
        A = lambda a: a.ctypes.data_as(ctypes.c_void_p)
        n4, t4 = np.ascontiguousarray(N, "f4"), np.ascontiguousarray(T, "i4")
        quick._lib.draw(A(scr), A(n4), A(t4), A(n4), ctypes.c_long(len(t4)), w, h, A(zb), A(out), A(who))
        j, i = np.mgrid[0:h, 0:w]
        dd = f + np.outer((i.ravel() + .5 - w / 2) / k, r) - np.outer((j.ravel() + .5 - h / 2) / k, u)
        dd /= np.linalg.norm(dd, axis=1, keepdims=True)
        bad = ((out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)) * dd).sum(1) > .05
        c = np.bincount(tag[who[bad & (who >= 0)]], minlength=len(m.pieces))
        print(key)
        for g in np.argsort(-c)[:7]:
            if c[g] > 60:
                q = m.pieces[g]; px = np.where(bad & (who >= 0))[0]; px = px[tag[who[px]] == g]
                hit = (eye + dd[px] * (zb[px] / (dd[px] @ f))[:, None])
                print("  ", c[g], q["tag"], q["material"], q["node"], "at", np.median(hit, 0).round(2))

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], [x for x in a[1:] if ":" in x], "--open" in a)
