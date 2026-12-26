"""Large pictures of a movement, one file for each moment, to be looked at one by one.
python boarding_frames.py ID CLIP TAKE.pkl 1.1,2.0,2.7 OUT      left: from outside; right: from inside, the shell taken away
python boarding_frames.py recording CLIP WHO 1.1,2.0,2.7 OUT    the untouched recording (Entering_Car, Exiting_Car, Driving), no vehicle
python boarding_frames.py seated ID SEAT WHO OUT                the kit's own seated pose in the seat, doors and roof away"""
import ctypes, importlib, json, pickle, sys
import numpy as np
from PIL import Image, ImageDraw
import boarding_check as C
import paths
from forms import spin
from quick import _lib
from riders import Rider, mat_quat
from shade_fit import File

SHADE = dict(leather=(.55, .38, .25), fabric=(.5, .5, .52), carpet=(.20, .20, .22), mat=(.16, .16, .17), rubber=(.10, .10, .11), tyre=(.12, .12, .12), chrome=(.75, .76, .78), plastic=(.34, .34, .36), gloss_black=(.09, .09, .11), trim_light=(.62, .60, .56), headliner=(.72, .70, .66), rim=(.6, .6, .62), screen=(.1, .2, .35))
SHELL = ("paint", "glass", "gloss", "chrome", "lamp", "headliner")
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)


def frame(pieces, body, eye, at, door=None, hinge=None, turn=None, size=(1000, 860), fov=34):
    """pieces: what File.pieces() gives; body: what Rider.skin() gives. Smooth shading, two lights, twice as fine and then halved."""
    V, N, T, K, n = [], [], [], [], 0
    def put(p, m, t, c):
        nonlocal n
        V.append(p), N.append(m), T.append(t + n), K.append(np.tile(c, (len(t), 1)))
        n += len(p)
    for names, mat, p, m, t, *_ in pieces:
        if door and (door in names or door.replace("door", "glass") in names):
            p, m = (p - hinge) @ turn.T + hinge, m @ turn.T
        put(p, m, t, (.60, .10, .09) if mat.startswith("paint") else SHADE.get(mat, (.4, .4, .42)))
    for name, p, m, t in body:
        put(p, m, t, dict(skin=(.86, .62, .48), hair=(.18, .12, .09)).get(name, (.22, .42, .80)))
    put(np.array([[-6, 0, -6], [6, 0, -6], [6, 0, 6], [-6, 0, 6.0]]), np.tile([0, 1.0, 0], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), (.62, .63, .62))
    v, m, t, k = (np.concatenate(q) for q in (V, N, T, K))
    w, h = size[0] * 2, size[1] * 2
    d = (at - eye) / np.linalg.norm(at - eye)
    r = np.cross(d, [0, 1, 0])
    r /= np.linalg.norm(r)
    u, far, q = np.cross(r, d), w / 2 / np.tan(np.radians(fov) / 2), v - eye
    z = q @ d
    s = np.where(np.abs(z) < 1e-6, 1e-6, z)
    scr = np.ascontiguousarray(np.stack([w / 2 + q @ r / s * far, h / 2 - q @ u / s * far, z], 1), "f4")
    m, t = np.ascontiguousarray(m, "f4"), np.ascontiguousarray(t, "i4")
    zb, out, who = np.full(w * h, 1e9, "f4"), np.zeros((w * h, 3), "f4"), np.full(w * h, -1, "i4")
    _lib.draw(_p(scr), _p(m), _p(t), _p(scr), ctypes.c_long(len(t)), w, h, _p(zb), _p(out), _p(who))
    hit = who >= 0
    g = out[hit] / np.maximum(np.linalg.norm(out[hit], axis=1, keepdims=True), 1e-6)
    g *= np.where(g @ -d < 0, -1, 1)[:, None]
    sun, fill = np.array([.45, .75, .35]), -d * .6 + [0, .6, 0]
    light = .30 + .45 * np.clip(g @ sun / np.linalg.norm(sun), 0, 1) + .38 * np.clip(g @ fill / np.linalg.norm(fill), 0, 1)
    im = np.full((w * h, 3), (.80, .84, .88))
    im[hit] = k[who[hit]] * light[:, None]
    return Image.fromarray((np.clip(im, 0, 1) ** (1 / 1.5) * 255).astype("u1").reshape(h, w, 3)).resize(size, Image.LANCZOS)


def pair(a, b, words, path):
    im = Image.new("RGB", (a.width + b.width, a.height))
    im.paste(a, (0, 0)), im.paste(b, (a.width, 0))
    ImageDraw.Draw(im).text((12, 10), words, fill=(0, 0, 0))
    im.save(path)
    print(path)


def movement(name, clip, take, moments, out):
    folder = f"{paths.VEHICLES}models/{name}/"
    e, pieces = json.load(open(folder + "entry.json")), File(folder + "close.glb").pieces()
    door = e["boarding"][clip]["door"]
    part = next(q for q in e["parts"] if q["node"] == door)
    places = C.solids(folder + "close.glb", door)[2]
    hinge, seat, s = places[door], places["seat_" + clip.split("_", 1)[1][:-2]], 1 if door.endswith("l") else -1
    outside = [q for q in pieces if not q[1].startswith("glass")]
    inside = []
    for q in outside:
        if door in q[0]:
            inside.append(q)
        elif not q[1].startswith(SHELL) and not any(n.startswith(("door_", "hood", "trunk", "tail", "lid")) for n in q[0]):
            c = q[2][q[4]]
            inside.append((*q[:4], q[4][(c[:, :, 1].max(1) < 1.15) & (s * c[:, :, 0].min(1) > -.2)]))
    r, (times, rots, hips, share) = Rider(clip[-1]), pickle.load(open(take, "rb"))
    off, _ = r.sample("idle", 0)
    for t in moments:
        k = int(np.abs(times - t).argmin())
        off[r.index["pelvis"]] = hips[k]
        R, P = r.world(off, rots[k] if rots.ndim == 3 else mat_quat(rots[k]))
        body, hip = r.skin(R, P), P[r.index["pelvis"]]
        how = dict(door=door, hinge=hinge, turn=spin("y", part["open_deg"] * part["axis"][1] * float(share[k])))
        at = np.array([hip[0], max(.8, hip[1]), hip[2] + .1])
        to = np.array([(hip[0] + seat[0]) / 2, .75, seat[2] + .2])
        pair(frame(outside, body, at + [s * 2.1, .55, -1.7], at, **how), frame(inside, body, to + [-s * 2.0, .75, .9], to, **how), f"{clip} {t:.2f} s", f"{out}_{t:.2f}.png")


def recording(clip, who, moments, out):
    import captured
    r, fps, _, R, P, _ = captured.read(paths.SOURCES + "mocap/car.pkl", clip, who)
    for t in moments:
        f = int(t * fps)
        body, at = r.skin(R[f], P[f]), np.array([P[f, r.index["pelvis"]][0], .8, P[f, r.index["pelvis"]][2]])
        pair(*(frame([], body, at + v, at) for v in ((2.2, .6, -2.2), (2.4, .6, 2.0))), f"recording {clip} {t:.2f} s", f"{out}_{t:.2f}.png")


def seated(name, seat, who, out):
    import boarding
    path = f"{paths.VEHICLES}models/{name}/close.glb"
    pieces, places = File(path).pieces(), C.solids(path, None)[2]
    pieces = [q for q in pieces if not any(n.startswith(("door", "glass")) for n in q[0]) and q[1] != "paint_roof" and not q[1].startswith("glass")]
    r, clip = Rider(who), getattr(importlib.import_module("bodies." + name), "CLIPS", boarding.CLIP)[seat]
    off, rot = r.sample(clip, 0)
    off = off.copy()
    off[r.index["pelvis"]] = places["seat_" + seat]
    body, at, s = r.skin(*r.world(off, rot)), places["seat_" + seat] + [0, .25, .1], np.sign(places["seat_" + seat][0]) or 1
    pair(*(frame(pieces, body, at + v, at) for v in ((s * 1.9, .35, .5), (s * 1.5, .9, -1.3))), f"{name} {seat} {who} {clip}", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    many = lambda q: [float(x) for x in q.split(",")]
    if a[0] == "recording":
        recording(a[1], a[2], many(a[3]), a[4])
    elif a[0] == "seated":
        seated(*a[1:5])
    else:
        movement(a[0], a[1], a[2], many(a[3]), a[4])
