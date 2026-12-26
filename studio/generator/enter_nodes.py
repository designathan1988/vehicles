"""Moves the enter_ nodes of finished cars and vans to where the recorded movements start: only those numbers change in close.glb and near.glb.
python enter_nodes.py ID...      Run it only together with boarding.py: node and movement must agree."""
import json, struct, sys
import captured
from paths import VEHICLES
DOOR=dict(driver="door_fl",front="door_fr",rear_l="door_rl",rear_r="door_rr")
for name in sys.argv[1:]:
    for level in ("close","near"):
        p=f"{VEHICLES}models/{name}/{level}.glb"; b=open(p,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); rest=b[20+n:]
        at={q.get("name"):q for q in j["nodes"]}; done=[]
        for seat,door in DOOR.items():
            if "enter_"+seat in at and door in at:
                x,z=captured.stand(at[door]["translation"]); at["enter_"+seat]["translation"]=[round(float(x),4),0.0,round(float(z),4)]; done.append(seat)
        t=json.dumps(j,separators=(",",":"),ensure_ascii=False).encode(); t+=b" "*(-len(t)%4)
        out=b[:8]+struct.pack("<I",12+8+len(t)+len(rest))+struct.pack("<I",len(t))+b"JSON"+t+rest; open(p,"wb").write(out)
        print(name,level,done)
