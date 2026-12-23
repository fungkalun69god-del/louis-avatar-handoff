import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v4.blend")
arm=bpy.data.objects["track00"]; ob=bpy.data.objects["Mesh_0"]; me=ob.data; kb=me.shape_keys.key_blocks
n=len(me.vertices)
def evco():
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh()
    co=np.empty(n*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); return co.reshape(-1,3)*1000.0
# ensure all keys zero and pose neutral
for pb in arm.pose.bones:
    if pb.name.startswith("FACIAL_"):
        for k in pb.keys():
            if not k.startswith("_") and isinstance(pb[k],(int,float)): pb[k]=0.0
arm.update_tag(); bpy.context.view_layer.update()
V0=evco(); X,Y,Z=V0[:,0],V0[:,1],V0[:,2]
def box(x0,x1,z0,z1,y1=-25.0,y0=-200):
    return (X>x0)&(X<x1)&(Z>z0)&(Z<z1)&(Y<y1)&(Y>y0)
def sym(lo,hi,z0,z1,y1=-25):
    return {"L":box(lo,hi,z0,z1,y1),"R":box(-hi,-lo,z0,z1,y1)}
# symmetric regions around x=0? head center x maybe ~2mm; use 2.5 center shift? keep 0 for symmetry
R={}
R.update({"lidUpL":box(22,54,1653,1668),"lidLoL":box(22,54,1630,1651),"lidUpR":box(-54,-22,1653,1668),"lidLoR":box(-54,-22,1630,1651)})
R.update({"browL":box(14,60,1666,1686),"browR":box(-60,-14,1666,1686)})
R.update({"browInL":box(8,32,1666,1686),"browOutL":box(40,62,1666,1684),"browInR":box(-32,-8,1666,1686),"browOutR":box(-62,-40,1666,1684)})
R.update({"corL":box(24,40,1568,1582,-30),"corR":box(-40,-24,1568,1582,-30)})
R.update({"ulip":box(-18,24,1577,1588,-40),"llip":box(-18,24,1558,1572,-40)})
R.update({"chin":box(-15,20,1528,1554,-30),"jawL":box(34,70,1522,1568,-25),"jawR":box(-70,-34,1522,1568,-25)})
R.update({"cheekL":box(36,70,1592,1632,-25),"cheekR":box(-70,-36,1592,1632,-25)})
R.update({"alarL":box(12,28,1596,1612,-40),"alarR":box(-28,-12,1596,1612,-40)})
R.update({"noseBig":box(-10,16,1590,1625,-40),"cheekPufL":box(30,60,1580,1612,-20)})
order=list(R); RM={k:V0[v].mean(0) for k,v in R.items()}
print("REGION COUNTS", {k:int(v.sum()) for k,v in R.items()})
# print compact per-target: main moved regions
for k in kb[1:]:
    k.value=1.0; arm.update_tag(); bpy.context.view_layer.update()
    V1=evco(); k.value=0.0
    D=V1-V0; mag=np.linalg.norm(D,axis=1)
    rows=[]
    for nm in order:
        m=R[nm]; d=D[m].mean(0); mg=np.linalg.norm(D[m],axis=1).mean()
        rows.append((nm,mg,d))
    top=sorted(rows,key=lambda t:-t[1])[:5]
    print("%-9s max%5.1f mv%5d | "%(k.name,mag.max(),int((mag>0.3).sum()))+" ".join("%s %.1f[%+.1f,%+.1f,%+.1f]"%(a,b,d[0],d[1],d[2]) for a,b,d in top))
# reset
arm.update_tag(); bpy.context.view_layer.update()
