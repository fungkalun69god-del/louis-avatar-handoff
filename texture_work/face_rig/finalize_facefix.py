import bpy, os
SRC = r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend"
DST = r"C:\Users\user\AvatarProject\results\front_textured_v7_facefix.blend"
assert os.path.exists(SRC)
bpy.ops.wm.open_mainfile(filepath=SRC)
print("IMAGES BEFORE:", [(i.name, i.filepath, i.packed_file is not None, tuple(i.size), i.users) for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")])
for i in list(bpy.data.images):
    if i.name.startswith("front_diffuse_v7_facefix"):
        i.name = "front_diffuse_v7_facefix.png"
        i.filepath = "//front_diffuse_v7_facefix.png"
        if i.packed_file is None:
            i.pack()
im = bpy.data.images.get("front_diffuse_v7_facefix.png")
print("IMAGES AFTER:", [(i.name, i.filepath, i.packed_file is not None, tuple(i.size), i.users) for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")])
# make sure the two materials still reference their images
for mat in bpy.data.materials:
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                print("MAT", mat.name, "->", n.image.name, tuple(n.image.size), n.image.packed_file is not None)
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=True)
print("SAVED", DST, os.path.getsize(DST))
