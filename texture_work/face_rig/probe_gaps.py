import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend")
dg=bpy.context.evaluated_depsgraph_get()
def wv(n):
    o=bpy.data.objects[n]; e=o.evaluated_get(dg); m=e.to_mesh(); co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); return co.reshape(-1,3)*1000.0
up=wv("FaceTeethUpper")
print("UP bbox x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]"%(up[:,0].min(),up[:,0].max(),up[:,1].min(),up[:,1].max(),up[:,2].min(),up[:,2].max()))
for z0 in (1573.0,1575.0,1578.0,1581.0):
    q=up[(up[:,2]>z0-0.5)&(up[:,2]<z0+0.5)&(up[:,0]>-27)&(up[:,0]<27)]
    xs=np.sort(q[:,0]); print("z=%.1f n=%d x range %.1f..%.1f"%(z0,len(xs),xs.min(),xs.max()))
    # gaps: sort unique x rounded and find gaps > 0.4mm
    ux=np.unique(np.round(xs,1)); d=np.diff(ux); big=[(ux[i],ux[i+1],d[i]) for i in np.where(d>0.5)[0]]
    print("   gaps>0.5mm:", [(round(a,1),round(b,1),round(c,1)) for a,b,c in big][:20])
    # teeth fronts: y min per x bin
    bins=np.linspace(-27,27,55); out=[]
    for i in range(len(bins)-1):
        s=q[(q[:,0]>=bins[i])&(q[:,0]<bins[i+1])]
        out.append("%5.1f"%(s[:,1].min() if len(s) else 0))
    print("   yfront per 1mm x bin:", " ".join(out[:27]))
