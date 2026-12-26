import numpy as np
from forms import *; from model import facing
def check(name, part):
    p, n, t = part; f = facing(p, t); a = np.linalg.norm(f, axis=1); agree = ((f * n[t].mean(1)).sum(1) > 0)[a > 1e-10].mean()
    v = np.einsum("ij,ij->i", p[t[:, 0]], np.cross(p[t[:, 1]], p[t[:, 2]])).sum() / 6
    print(f"{name:10} tris {len(t):5} agree {agree:.3f} volume {v:.6f}"); assert agree > .99 and v > 0, name
check("brick", brick((.2, .1, .3), .01)); check("box", box((.2, .1, .3), .01, 2)); check("lathe", lathe([(0, .1), (.05, .1), (.06, .09), (.06, 0), (0, 0)], 24))
check("pipe", pipe([(0, 0, 0), (.1, .1, 0), (.2, 0, .1)], .01)); check("rod", rod((0, 0, 0), (.1, .2, .1), .01, bevel=.002))
check("slab", slab(rounded(.1, .05, .01), .01, .003)); check("aimed", move(box((.1, .1, .2)), turn=aim((1, .2, .3))))
print(np.round(aim((0, 0, 1)), 3).tolist())
