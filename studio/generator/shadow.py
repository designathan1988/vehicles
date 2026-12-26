"""The soft shadow each vehicle leaves on the ground, as a picture for the page, and its size in entry.json. python shadow.py [id ...]"""
import paths
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, paths.PROJECT + "studio")
from check_vehicles import Glb
from fast import openness

for name in sys.argv[1:] or sorted(os.listdir(paths.VEHICLES + "models")):
    g = Glb(paths.VEHICLES + f"models/{name}/near.glb")
    v, t, at = [], [], 0
    for _, p, corners in g.pieces():
        v.append(corners), t.append(g.read(p["indices"]).reshape(-1, 3).astype(int) + at)
        at += len(corners)
    v, t = np.concatenate(v), np.concatenate(t)
    low, high = v.min(0), v.max(0)
    reach = max(2.2, (high[1] - low[1]) * .8)
    wide, long = 2 * max(-low[0], high[0]) + reach * 1.5, 2 * max(-low[2], high[2]) + reach * 1.35
    dot = max(.025, max(wide, long) / 512)
    W, H = int(wide / dot), int(long / dot)
    x, z = np.meshgrid(np.linspace(-wide / 2, wide / 2, W), np.linspace(-long / 2, long / 2, H))
    p = np.stack([x.ravel(), np.full(W * H, .001), z.ravel()], 1)
    o = openness(p, np.tile([0, 1.0, 0], (len(p), 1)), v, t, 96, reach).reshape(H, W)
    a = np.clip(1 - o, 0, 1) ** .9
    edge = np.minimum(np.minimum(np.arange(H), np.arange(H)[::-1])[:, None], np.minimum(np.arange(W), np.arange(W)[::-1])[None])
    a = np.uint8(a * np.clip(edge / 8, 0, 1) * 255)
    Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a])).save(paths.PROJECT + f"studio/page/shadow_{name}.png")
    at = paths.VEHICLES + f"models/{name}/entry.json"
    e = json.load(open(at, encoding="utf8"))
    e["shadow"] = [round(wide, 3), round(long, 3)]
    json.dump(e, open(at, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print("shadow", name, W, H, a.max())
