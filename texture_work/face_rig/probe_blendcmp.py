import bpy, numpy as np, os
outdir=r"C:\Users\user\AvatarProject\texture_work\face_rig\probe_blendcmp"
os.makedirs(outdir,exist_ok=True)
def snap(path,tag):
    bpy.ops.wm.open_mainfile(filepath=path)
    ob=bpy.data.objects["Mesh_0"]
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh(); co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear()
    info={"co":co.reshape(-1,3).copy(),"nverts":len(ob.data.vertices),"npolys":len(ob.data.polygons),"mats":[mm.name for mm in ob.data.materials],"keys":len(ob.data.shape_keys.key_blocks) if ob.data.shape_keys else 0,
          "images":[], "mods":[(md.type, md.object.name if getattr(md,'object',None) else None) for md in ob.modifiers]}
    for img in bpy.data.images:
        if img.name in ("Render Result","Viewer Node"): continue
        info["images"].append((img.name, tuple(img.size), img.packed_file is not None, img.filepath))
        if img.packed_file is not None:
            p=os.path.join(outdir, tag+"__"+img.name.replace(".","_").replace(" ","_")+".png")
            try:
                img.filepath_raw=p; img.file_format="PNG"; img.save(); 
            except Exception as ex:
                print("save fail",img.name,ex)
    return info
A=snap(r"C:\Users\user\AvatarProject\results\front_textured_v7_rebuild.blend","rebuild")
B=snap(r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend","facefix")
print("A verts",A["nverts"],"polys",A["npolys"],"mats",A["mats"],"keys",A["keys"],"mods",A["mods"])
print("B verts",B["nverts"],"polys",B["npolys"],"mats",B["mats"],"keys",B["keys"],"mods",B["mods"])
print("A images",A["images"]); print("B images",B["images"])
d=np.linalg.norm(A["co"]-B["co"],axis=1)
print("neutral eval diff mm: max %.3f mean %.4f moved>0.05mm %d"%(d.max()*1000,d.mean()*1000,int((d>0.00005).sum())))
if d.max()>0:
    mv=d>0.00005; R=B["co"][mv]
    print("moved region bbox mm", np.round(R.min(0)*1000,1), np.round(R.max(0)*1000,1))
    # moved verts in neck/collar region?
    q=B["co"][mv]*1000
    for (z0,z1) in ((0,1400),(1400,1470),(1470,1500),(1500,1530),(1530,1560),(1560,1600),(1600,1800)):
        print("   z[%d,%d): moved %d"%(z0,z1,int(((q[:,2]>=z0)&(q[:,2]<z1)).sum())))
