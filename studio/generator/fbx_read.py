"""Reads the captured clips into plain arrays: names, parents, world turns and places at every frame, and of the rest pose."""
import bpy,sys,pickle,numpy as np
out={}
for f in sys.argv[2:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; act=arm.animation_data.action; s=bpy.context.scene
    names=[b.name.split(":")[-1] for b in arm.data.bones]; parent=[names.index(b.parent.name.split(":")[-1]) if b.parent else -1 for b in arm.data.bones]
    W=np.array(arm.matrix_world); rest=np.array([np.array(arm.matrix_world@b.matrix_local) for b in arm.data.bones])
    a,b=[int(x) for x in act.frame_range]; M=[]
    for k in range(a,b+1):
        s.frame_set(k); M.append([np.array(arm.matrix_world@arm.pose.bones[q.name].matrix) for q in arm.data.bones])
    M=np.array(M); out[f.split("/")[-1][:-4]]=dict(names=names,parent=parent,rest=rest,pose=M,fps=s.render.fps/s.render.fps_base)
    print(f,M.shape,s.render.fps); 
pickle.dump(out,open(sys.argv[1],"wb"))
d=out[list(out)[0]]; 
for n in ("Hips","Spine","Spine2","Neck","Head","HeadTop_End","LeftArm","LeftForeArm","LeftHand","LeftUpLeg","LeftLeg","LeftFoot","LeftToeBase","RightArm"): print(n,np.round(d["rest"][d["names"].index(n)][:3,3],3))
