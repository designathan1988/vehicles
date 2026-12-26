import sys, importlib, numpy as np, paths, shot, rail_kit as K
K.level(0)
mod, cls, style = sys.argv[1:4]
d = getattr(importlib.import_module(mod), cls)()
f = K.tessellate(K.cage(d.TOP, d.SIDE, d.STATIONS, d.NOSE, d.BACK-.7), angle=2, longest=.1, levels=5)
print(len(f.t), f.b.min(0), f.b.max(0))
shot.reset(8, (900, 460)); shot.studio_light(.8) if style=='zebra' else shot.sky(paths.SOURCES + "hdri/studio_small_09.hdr", 1.0)
m = shot.principled("c", (.35,.36,.38), .3, 0, .6) if style!='zebra' else shot.zebra()
shot.add("b", np.concatenate([f.b, f.b*[-1,1,1]]), np.concatenate([f.t, f.t[:, ::-1]+len(f.b)]), m, np.concatenate([f.m, f.m*[-1,1,1]]))
names=[]
for n, v in dict(a=((5.5,2.2,14.5),(0,2.1,7.4),50,None), b=((12,2.2,8),(0,2.1,7),50,None), c=((0,2.2,18),(0,2.2,0),60,None), t=((7,6,13),(0,2.2,6),50,None)).items():
    shot.render(f"{paths.SHOTS}try_{n}.png", v); names.append(f"{paths.SHOTS}try_{n}.png")
shot.sheet(names, paths.SHOTS+"try.jpg", 2)
