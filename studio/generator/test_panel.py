import numpy as np
from skin import *; from panel import *; from model import facing
g=np.linspace(-1,1,9); X,Z=np.meshgrid(g,g,indexing='ij'); b=np.stack([X.ravel(),0*X.ravel(),Z.ravel()],1); I=np.arange(81).reshape(9,9)
a,bb,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel()
t=np.concatenate([np.stack([a,c,bb],1),np.stack([a,d,c],1)])
s=Skin(b,np.tile([0,1.,0],(81,1)),t)
L=Line(outline([(-.5,-.5,.1),(.5,-.5,.1),(.5,.5,.1),(-.5,.5,.1)]),plan_view)
p,n,t=panel(s,L); f=facing(p,t); print('panel agree',((f*n[t].mean(1)).sum(1)>-1e-12).mean(), len(t), p.min(0),p.max(0))
r=contour(s,L); print(len(r), [len(x[0]) for x in r], r[0][3], 'outward', (r[0][2]*r[0][0]).sum(1).min())
p,n,t=tube(r,.02); f=facing(p,t); print('tube agree',((f*n[t].mean(1)).sum(1)>0).mean())
p,n,t=sweep(r,[(0,0),(0,-.1)]); f=facing(p,t); print('sweep down agree',((f*n[t].mean(1)).sum(1)>0).mean(),'faces outward', (n*p).sum(1).mean())
