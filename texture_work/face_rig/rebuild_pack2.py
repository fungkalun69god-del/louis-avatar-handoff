"""Pack a re-projected 4096 atlas PNG into the AvatarDiffuse material of a COPY of a blend.
Run: blender41 -b --factory-startup --python rebuild_pack2.py -- <src.blend> <atlas.png> <out.blend> [image_name] [filepath_rel]
Does not touch HairCapAtlas (keeps its old image) and leaves the source file untouched."""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, NEW_PNG, OUT = argv[0], argv[1], argv[2]
IMG_NAME = argv[3] if len(argv) > 3 else "front_diffuse_v7_facefix.png"
IMG_REL = argv[4] if len(argv) > 4 else "//../texture_work/face_rig/rebuild/atlas_rebuild2.png"
bpy.ops.wm.open_mainfile(filepath=SRC)
mat = bpy.data.materials["AvatarDiffuse"]; nt = mat.node_tree
tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"]; assert len(tex) == 1, len(tex)
old = tex[0].image; print("old AvatarDiffuse image:", old.name, "users", old.users)
img = bpy.data.images.load(NEW_PNG, check_existing=False); img.name = IMG_NAME
img.colorspace_settings.name = "sRGB"; img.alpha_mode = old.alpha_mode; img.reload(); img.pack()
tex[0].image = img
img.filepath = IMG_REL
print("new image:", img.name, img.size[:], "packed", img.packed_file is not None, img.packed_file.size if img.packed_file else 0)
if old.users == 0: bpy.data.images.remove(old)
else: print("old image still used by:", old.users, "- kept", old.name)
for i in bpy.data.images: print("  IMG", i.name, "users", i.users, "packed", i.packed_file is not None, i.size[:])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, os.path.getsize(OUT))
