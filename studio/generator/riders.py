"""The reference people: skinning and forward kinematics, in numpy."""
import paths
import os
import numpy as np
from donor import Donor

KIT = paths.REFERENCE
FILES = dict(m="rider_man.glb", f="rider_woman.glb", c="rider_child.glb")


def quat_mat(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def mat_quat(m):
    m = np.asarray(m, float)
    out = np.empty(m.shape[:-2] + (4,))
    t = np.stack([1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1)
    k = t.argmax(-1)
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    d, e, f = m[..., 0, 1] + m[..., 1, 0], m[..., 0, 2] + m[..., 2, 0], m[..., 1, 2] + m[..., 2, 1]
    cases = np.stack([np.stack([t[..., 0], d, e, a], -1), np.stack([d, t[..., 1], f, b], -1), np.stack([e, f, t[..., 2], c], -1), np.stack([a, b, c, t[..., 3]], -1)], -2)
    out = np.take_along_axis(cases, k[..., None, None], -2)[..., 0, :]
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


def slerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (a * b).sum(-1, keepdims=True)
    b = np.where(d < 0, -b, b)
    d = np.abs(d).clip(0, 1)
    ang = np.arccos(d)
    s = np.sin(ang)
    near = s < 1e-5
    s = np.where(near, 1, s)
    r = np.where(near, a + (b - a) * t, (np.sin((1 - t) * ang) * a + np.sin(t * ang) * b) / s)
    return r / np.linalg.norm(r, axis=-1, keepdims=True)


class Rider:
    def __init__(self, who):
        g = self.g = Donor(KIT + FILES[who])
        j = g.j
        self.joints = j["skins"][0]["joints"]
        self.names = [j["nodes"][i]["name"] for i in self.joints]
        self.index = {n: k for k, n in enumerate(self.names)}
        self.inverse = g.read(j["skins"][0]["inverseBindMatrices"]).astype(float).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.parent = [self.joints.index(g.parent[i]) if g.parent.get(i) in self.joints else -1 for i in self.joints]
        self.order = sorted(range(len(self.joints)), key=self.depth)
        self.offset = np.array([j["nodes"][i].get("translation", [0, 0, 0]) for i in self.joints], float)
        self.rest = np.array([j["nodes"][i].get("rotation", [0, 0, 0, 1]) for i in self.joints], float)
        self.clips = {}
        for a in j["animations"]:
            tracks = {}
            for c in a["channels"]:
                s = a["samplers"][c["sampler"]]
                tracks.setdefault(self.joints.index(c["target"]["node"]), {})[c["target"]["path"]] = (g.read(s["input"]).ravel().astype(float), g.read(s["output"]).astype(float))
            self.clips[a["name"]] = tracks
        self.mesh = []
        for p in j["meshes"][0]["primitives"]:
            at = p["attributes"]
            self.mesh.append(dict(name=j["materials"][p["material"]]["name"], p=g.read(at["POSITION"]).astype(float), n=g.read(at["NORMAL"]).astype(float), j=g.read(at["JOINTS_0"]).astype(int), w=g.read(at["WEIGHTS_0"]).astype(float), t=g.read(p["indices"]).reshape(-1, 3).astype(int)))

    def depth(self, k):
        d = 0
        while self.parent[k] >= 0:
            k, d = self.parent[k], d + 1
        return d

    def sample(self, clip, t):
        """Local offsets and turns of the 53 bones."""
        off, rot = self.offset.copy(), self.rest.copy()
        for k, tr in self.clips[clip].items():
            for path, (times, vals) in tr.items():
                i = int(np.clip(np.searchsorted(times, t, "right") - 1, 0, len(times) - 1))
                n = min(i + 1, len(times) - 1)
                f = 0 if n == i else np.clip((t - times[i]) / (times[n] - times[i]), 0, 1)
                if path == "translation":
                    off[k] = vals[i] * (1 - f) + vals[n] * f
                elif path == "rotation":
                    rot[k] = slerp(vals[i], vals[n], f)
        return off, rot

    def world(self, off, rot):
        """World turn and place of every bone."""
        r, p = np.empty((len(off), 3, 3)), np.empty((len(off), 3))
        local = quat_mat(rot)
        for k in self.order:
            a = self.parent[k]
            if a < 0:
                r[k], p[k] = local[k], off[k]
            else:
                r[k], p[k] = r[a] @ local[k], p[a] + r[a] @ off[k]
        return r, p

    def skin(self, r, p):
        """[(material, places, normals, triangles)] in the pose."""
        m = np.tile(np.eye(4), (len(p), 1, 1))
        m[:, :3, :3], m[:, :3, 3] = r, p
        m = m @ self.inverse
        out = []
        for q in self.mesh:
            b = (m[q["j"]] * q["w"][:, :, None, None]).sum(1)
            v = np.einsum("nij,nj->ni", b[:, :3, :3], q["p"]) + b[:, :3, 3]
            n = np.einsum("nij,nj->ni", b[:, :3, :3], q["n"])
            out.append((q["name"], v, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), q["t"]))
        return out

    def seated(self, clip, t=0.0):
        """The body around its hip point."""
        off, rot = self.sample(clip, t)
        r, p = self.world(off, rot)
        hip = p[self.index["pelvis"]].copy()
        return [(a, v - hip, n, q) for a, v, n, q in self.skin(r, p)], p - hip


if __name__ == "__main__":
    for clip in ("carDrive", "carRide", "carRearRide"):
        print("==", clip)
        for who in "mfc":
            R = Rider(who)
            body, joints = R.seated(clip)
            v = np.concatenate([q[1] for q in body])
            low, high = v.min(0), v.max(0)
            print(who, "low", np.round(low, 2), "high", np.round(high, 2))
            c = v[np.abs(v[:, 0]) < .22]
            under = [round(float(c[(np.abs(c[:, 2] - z) < .025) & (c[:, 1] < .35)][:, 1].min(initial=9)), 3) for z in np.arange(-.20, .75, .1)]
            behind = [round(float(c[np.abs(c[:, 1] - y) < .025][:, 2].min(initial=9)), 3) for y in np.arange(-.1, .8, .1)]
            knee = v[(v[:, 1] > .05) & (v[:, 1] < .5)]
            print("  underside at z -.2...:", under); print("  back at y -.1...:", behind)
            print("  knee front z by height:", [round(float(v[(np.abs(v[:, 1] - y) < .03) & (v[:, 2] > .1)][:, 2].max(initial=0)), 2) for y in np.arange(-.2, .4, .1)], "hand", np.round(joints[R.index["hand_l"]], 3), "toe", np.round(joints[R.index["toe_l"]], 3), "elbow", np.round(joints[R.index["forearm_l"]], 2))
