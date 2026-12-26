"""The strict test of a movement: the whole skin, hands and fingers too, against everything solid (sheet metal, door, seats, wheel, dash, trim).
python boarding_exam.py ID CLIP TAKE.pkl     TAKE.pkl is what boarding_try.py writes: times, turns, hips, how far the door is open.

It prints, for every kind of thing, each bone that is cut, how deep, when it is worst, and from when to when. 14 cm means 14 or more.
It is a helper. A person who looks at the pictures of boarding_frames.py has the last word."""
import json, pickle, sys
import numpy as np
import boarding_check as C
import surroundings
from fast import visible
from forms import spin
from riders import Rider, mat_quat

FINGERS = ("thumb", "index", "middle", "ring", "pinky")


def person(who):
    """More places of the skin than boarding_check takes, and the hands."""
    r, rng = Rider(who), np.random.default_rng(3)
    r.few = []
    for q in r.mesh:
        if q["name"] in ("hair", "eye", "eyes"):
            continue
        top = q["j"][np.arange(len(q["j"])), q["w"].argmax(1)]
        k = rng.choice(len(top), min(len(top), 2200), replace=False)
        r.few.append((q["p"][k], q["j"][k], q["w"][k], top[k]))
    for x in "lr":
        C.NEXT["hand_" + x] = "middle_01_" + x
        C.NEXT.update({f"{a}_0{n}_{x}": f"{a}_0{n + 1}_{x}" for a in FINGERS for n in (1, 2)})
    return r


def cut(v, inner, solid, most=.14):
    """How deep each place of the skin is cut: something solid lies between it and the bone below it."""
    deep, way = np.zeros(len(v)), v - inner
    long = np.linalg.norm(way, axis=1)
    low, high = solid[0].min(0) - .2, solid[0].max(0) + .2
    k = np.where((long > .004) & (v > low).all(1) & (v < high).all(1))[0]
    k = k[~visible(inner[k], v[k], *solid)] if len(k) else k
    for pull in (.004, .01, .015, .02, .03, .04, .05, .07, .10, most):
        if not len(k):
            break
        deep[k] = pull
        k = k[long[k] > pull + .004]
        k = k[~visible(inner[k], v[k] - way[k] / long[k, None] * pull, *solid)] if len(k) else k
    return deep


def exam(name, clip, times, rots, hips, share, told=True, step=2):
    folder = f"{C.VEHICLES}models/{name}/"
    e = json.load(open(folder + "entry.json"))
    door = e["boarding"][clip]["door"]
    part = next(q for q in e["parts"] if q["node"] == door)
    kinds = {k: (v, t) for k, (v, _, t) in surroundings.pieces(folder + "close.glb", door).items()}
    h, r = C.solids(folder + "close.glb", door)[2][door], person(clip[-1])
    off, _ = r.sample("idle", 0)
    found = {}
    for j in range(0, len(times), step):
        off[r.index["pelvis"]] = hips[j]
        v, top, inner, _ = C.skin(r, off, rots[j] if rots.ndim == 3 else mat_quat(rots[j]))
        back = spin("y", part["open_deg"] * part["axis"][1] * float(share[j]))
        for kind, solid in kinds.items():
            turns = kind in ("door", "leaf_pane")
            deep = cut((v - h) @ back + h, (inner - h) @ back + h, solid) if turns else cut(v, inner, solid)
            for bone in np.unique(top[deep > 0]):
                found.setdefault((kind, r.names[bone]), []).append((float(deep[top == bone].max()), float(times[j])))
    if told:
        for kind in kinds:
            rows = sorted(((*max(x), b, x[0][1], x[-1][1]) for (k, b), x in found.items() if k == kind), reverse=True)
            print(f"{kind:9}", "; ".join(f"{b} {d * 100:.0f} cm at {t:.1f} s ({a:.1f}-{z:.1f})" for d, t, b, a, z in rows if d > .009) or "free")
    return found


if __name__ == "__main__":
    exam(sys.argv[1], sys.argv[2], *pickle.load(open(sys.argv[3], "rb")))
