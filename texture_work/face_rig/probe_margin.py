import bpy, numpy as np
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend")
arm=bpy.data.objects["track00"]; ob=bpy.data.objects["Mesh_0"]; me=ob.data
pock=[p.index for p in me.polygons if p.material_index==1]
ec=defaultdict(int)
for fi in pock:
    vs=list(me.polygons[fi].vertices)
    for a,b in zip(vs,vs[1:]+vs[:1]): ec[tuple(sorted((a,b)))]+=1
rim=sorted({v for e,c in ec.items() if c==1 for v in e})
def setp(sets):
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in list(pb.keys()):
                if not k.startswith("_") and isinstance(pb[k],(int,float)): pb[k]=0.0
    for b,p,v in sets: arm.pose.bones[b][p]=float(v)
    arm.update_tag(); bpy.context.view_layer.update()
def wv(n):
    dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects[n]; e=o.evaluated_get(dg); m=e.to_mesh(); co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); return co.reshape(-1,3)*1000.0
GUM0=2490-1210  # first 1280 verts are teeth? teeth 10*128=1280, then gums
for tag,sets in (("SMILEOPEN",[("FACIAL_Mouth","smile",0.75),("FACIAL_Jaw","open",0.45),("FACIAL_Eyes","squint.L",0.35),("FACIAL_Eyes","squint.R",0.35)]),("SURPRISE",[("FACIAL_Presets","surprise",1.0)]),("LAUGH",[("FACIAL_Presets","laugh",1.0)]),("SMILE",[("FACIAL_Mouth","smile",1.0)])):
    setp(sets); V=wv("Mesh_0"); R=V[rim]; U=wv("FaceTeethUpper"); T=U[:1280]; G=U[1280:]
    print("== %s POCKET rim x[%.1f,%.1f] (rel centre 3: %.1f/%.1f)  TEETH x[%.1f,%.1f] GUM x[%.1f,%.1f]"%(tag,R[:,0].min(),R[:,0].max(),R[:,0].min()-3,R[:,0].max()-3,T[:,0].min(),T[:,0].max(),G[:,0].min(),G[:,0].max()))
    # rim at the corners: for +x side, rim verts with x>R[:,0].max()-3: their y,z; teeth verts near max x: y,z
    c=R[R[:,0]>R[:,0].max()-3]; print("   +corner rim y[%.1f,%.1f] z[%.1f,%.1f] | -corner rim y[%.1f,%.1f] z[%.1f,%.1f]"%(c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max(),R[R[:,0]<R[:,0].min()+3,1].min(),R[R[:,0]<R[:,0].min()+3,1].max(),R[R[:,0]<R[:,0].min()+3,2].min(),R[R[:,0]<R[:,0].min()+3,2].max()))
    # do any teeth/gum verts project OUTSIDE the opening rim on x while being in front (y < rim y - 1)? check teeth x beyond rim max-1.5 & y < c y max
    for side,arr,lim in (("+",T,T[:,0].max()),("+G",G,G[:,0].max() if len(G) else 0),("-",T,T[:,0].min())):
        q=arr[arr[:,0]>lim-0.5] if side.startswith("+") else arr[arr[:,0]<lim+0.5]
        print("   %s extreme verts x=%.1f y=%.1f z=%.1f"%(side,q[0,0],q[0,1],q[0,2]))
