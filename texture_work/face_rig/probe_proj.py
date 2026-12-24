import bpy, numpy as np, math
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend")
arm=bpy.data.objects["track00"]
def wv(n):
    dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects[n]; e=o.evaluated_get(dg); m=e.to_mesh(); co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); return co.reshape(-1,3)*1000.0
def proj(V):
    d=V[:,1]+340.0
    return 450+V[:,0]/d*3750.0, 450-(V[:,2]-1565.0)/d*3750.0
def clear():
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in list(pb.keys()):
                if not k.startswith("_") and isinstance(pb[k],(int,float)): pb[k]=0.0
    arm.update_tag(); bpy.context.view_layer.update()
for tag,sets in (("REST",[]),("LAUGH",[("FACIAL_Presets","laugh",1.0)]),("OPEN50",[("FACIAL_Jaw","open",0.50)]),("OPEN50+UP",[("FACIAL_Jaw","open",0.50),("FACIAL_Lips","upperLip.L",0.36),("FACIAL_Lips","upperLip.R",0.34)]),("SMILEOPEN",[("FACIAL_Mouth","smile",0.75),("FACIAL_Jaw","open",0.45),("FACIAL_Eyes","squint.L",0.35),("FACIAL_Eyes","squint.R",0.35)])):
    clear()
    for b,p,v in sets: arm.pose.bones[b][p]=float(v)
    arm.update_tag(); bpy.context.view_layer.update()
    U=wv("FaceTeethUpper"); Ux,Uy=proj(U)
    print("==",tag,"UPPER teeth z[%.1f,%.1f] y[%.1f,%.1f] px x[%.0f,%.0f] y[%.0f,%.0f]"%(U[:1792,2].min(),U[:1792,2].max(),U[:1792,1].min(),U[:1792,1].max(),Ux[:1792].min(),Ux[:1792].max(),Uy[:1792].min(),Uy[:1792].max()))
    for k in (7,0,8,1,9,2,10,3,11,4,12,5,13,6):
        s=slice(k*128,(k+1)*128)
        print("   tooth%2d side%+d x[%6.1f,%6.1f] y[%6.1f,%6.1f] z[%6.1f,%6.1f] -> px x[%4.0f,%4.0f] y[%4.0f,%4.0f]"%(k,1 if k<7 else -1,U[s,0].min(),U[s,0].max(),U[s,1].min(),U[s,1].max(),U[s,2].min(),U[s,2].max(),Ux[s].min(),Ux[s].max(),Uy[s].min(),Uy[s].max()))
    G=U[1792:]; Gx,Gy=proj(G)
    print("   GUM z[%.1f,%.1f] y[%.1f,%.1f] -> px x[%.0f,%.0f] y[%.0f,%.0f]"%(G[:,2].min(),G[:,2].max(),G[:,1].min(),G[:,1].max(),Gx.min(),Gx.max(),Gy.min(),Gy.max()))
    # skin/mouth interior projected: find skin verts with material 1 (pocket) via mesh eval
    ob=bpy.data.objects["Mesh_0"]; dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh()
    co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); V=co.reshape(-1,3)*1000.0
    me=ob.data; pock=[p.index for p in me.polygons if p.material_index==1]
    idx=sorted({v for i in pock for v in me.polygons[i].vertices}); P=V[idx]
    # lip silhouette: front-most y among skin verts near each x/z? print upper lip inner edge: min z of skin verts with |x-3|<8, y<-45 and z>1575
    s=V[(np.abs(V[:,0]-3.0)<8)&(V[:,1]<-45)&(V[:,2]>1570)&(V[:,2]<1600)]
    if len(s): print("   skin |x-3|<8 z>1570: zmin %.1f (at y %.1f) n=%d"%(s[:,2].min(), s[np.argmin(s[:,2]),1], len(s)))
clear()
