import bpy, numpy as np
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v4.blend")
arm=bpy.data.objects["track00"]; ob=bpy.data.objects["Mesh_0"]; me=ob.data
def evco():
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh()
    co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); return co.reshape(-1,3)
V0=evco()*1000.0
pock=[p for p in me.polygons if p.material_index==1]
ec=defaultdict(int)
for p in pock:
    vs=list(p.vertices)
    for i in range(len(vs)):
        a,b=vs[i],vs[(i+1)%len(vs)]; ec[(min(a,b),max(a,b))]+=1
bv=np.array(sorted({v for e,c in ec.items() if c==1 for v in e}))
P=V0[bv]
print("POCKET world bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f"%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max()))
order=bv[np.argsort(V0[bv,0])]
print("BOUNDARY LOOP (x order):")
for i in order: print("   v%5d  x=%6.1f y=%6.1f z=%7.1f"%(i,V0[i,0],V0[i,1],V0[i,2]))
# x-z profile of mouth area frontmost y along midline-ish x=+3mm, and x=+15, +24
for xc in [3.0,13.0,23.0]:
    m=(np.abs(V0[:,0]-xc)<2.0)&(V0[:,2]>1552)&(V0[:,2]<1592)&(V0[:,1]<-40)
    idx=np.where(m)[0]; print("PROFILE x~%.0f:"%xc)
    for z0 in np.arange(1554,1591,3.0):
        mm=idx[np.abs(V0[idx,2]-z0)<1.6]
        if len(mm): print("   z=%5.1f miny=%6.1f (ymin vert z=%6.1f) n=%d"%(z0,V0[mm,1].min(), V0[mm[np.argmin(V0[mm,1])],2], len(mm)))
# open=1
pb=arm.pose.bones["FACIAL_Jaw"]; pb["open"]=1.0; arm.update_tag(); bpy.context.view_layer.update()
V1=evco()*1000.0
d=V1-V0
print("JAW OPEN=1 (F_jawOpen=1, raw t24*1):")
def show(nm, idx):
    print("   %-22s rest(x%6.1f y%6.1f z%7.1f) d(x%+5.1f y%+5.1f z%+5.1f) -> (x%6.1f y%6.1f z%7.1f)"%(nm,V0[idx,0],V0[idx,1],V0[idx,2],d[idx,0],d[idx,1],d[idx,2],V1[idx,0],V1[idx,1],V1[idx,2]))
# chin bottom midline
m=(np.abs(V0[:,0]-3.0)<7)&(V0[:,1]<-35)&(V0[:,2]>1520)&(V0[:,2]<1558)
idx=np.where(m)[0]; show("chin bottom", idx[np.argmin(V0[idx,2])])
# lower lip: frontmost vertex z 1558..1572
m=(np.abs(V0[:,0]-3.0)<6)&(V0[:,2]>1558)&(V0[:,2]<1572)&(V0[:,1]<-50)
idx=np.where(m)[0]; show("lower lip front", idx[np.argmin(V0[idx,1])])
m=(np.abs(V0[:,0]-3.0)<6)&(V0[:,2]>1577)&(V0[:,2]<1588)&(V0[:,1]<-50)
idx=np.where(m)[0]; show("upper lip front", idx[np.argmin(V0[idx,1])])
# mouth corners: max |x| among lip verts near z 1574
m=(np.abs(V0[:,2]-1574)<5)&(np.abs(V0[:,0]-3.0)>20)&(np.abs(V0[:,0]-3.0)<36)&(V0[:,1]<-40)
for sgn in [1,-1]:
    idx=np.where(m&(np.sign(V0[:,0]-3.0)==sgn))[0]
    show("corner %s"%("L" if sgn>0 else "R"), idx[np.argmax(sgn*(V0[idx,0]-3.0))])
# pocket boundary displacement stats
dd=d[bv]; print("   pocket boundary: mean d (%.1f,%.1f,%.1f)  z range %.1f..%.1f -> %.1f..%.1f  y min %.1f -> %.1f"%(dd[:,0].mean(),dd[:,1].mean(),dd[:,2].mean(), V0[bv,2].min(),V0[bv,2].max(),V1[bv,2].min(),V1[bv,2].max(), V0[bv,1].min(), V1[bv,1].min()))
# pocket faces centers/bbox after opening
print("   local d on lower jaw side: max |d| %.1f mm"%(np.linalg.norm(d,axis=1).max()))
# tongue floor region: pocket lower boundary vs upper
lo=V0[bv,2]<V0[bv,2].mean(); print("   boundary lower half center %.1f,%.1f,%.1f -> open %.1f,%.1f,%.1f"%(V0[bv[lo],0].mean(),V0[bv[lo],1].mean(),V0[bv[lo],2].mean(),V1[bv[lo],0].mean(),V1[bv[lo],1].mean(),V1[bv[lo],2].mean()))
hi=~lo; print("   boundary upper half center %.1f,%.1f,%.1f -> open %.1f,%.1f,%.1f"%(V0[bv[hi],0].mean(),V0[bv[hi],1].mean(),V0[bv[hi],2].mean(),V1[bv[hi],0].mean(),V1[bv[hi],1].mean(),V1[bv[hi],2].mean()))
# print boundary at open sorted by x for mid
print("OPEN boundary sample (x order):")
for i in bv[np.argsort(V0[bv,0])][::3]: print("   v%5d rest z%7.1f -> open (x%6.1f y%6.1f z%7.1f) d(%+5.1f,%+5.1f,%+5.1f)"%(i,V0[i,2],V1[i,0],V1[i,1],V1[i,2],d[i,0],d[i,1],d[i,2]))
