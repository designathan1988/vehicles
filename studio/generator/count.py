import paths
import pickle
m=pickle.load(open(paths.WORK + "caure_lume.pkl","rb")); g={}
for q in m.pieces: g[(q["node"][:9],q["material"])]=g.get((q["node"][:9],q["material"]),0)+len(q["t"])
for k,v in sorted(g.items(),key=lambda x:-x[1])[:40]: print(v,*k,end=" | ")
