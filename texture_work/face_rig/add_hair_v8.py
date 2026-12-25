"""Append the friend's Louis_VII hairstyle (9 curve grooms + materials + Inertia node group) onto the v8
face rig, fit it to our skull and parent it to the head bone (bone_113).

Fit (v2, 2026-12-25): the first attempt squashed the whole groom in Z (k=0.72) which turned the top into a
short puffy quiff ("airplane head").  Now the crown keeps its natural volume and only the hair that hangs
below the crown is shortened/lifted (piecewise Z remap, k=0.66 below z=1.708), the front fringe is pulled
slightly back toward the forehead (Y x0.64 in front of y=-0.062) and the whole groom is raised 17 mm so the
fringe ends at brow level (eyes visible) and the crown covers our skull (1.777 m).  The friend's dark
'Scalp | undercut' cap pokes through the back and is hidden; our own painted dark undercut scalp already
gives the two-block look.
"""
import bpy, os, numpy as np
from mathutils import Matrix
SRC=r"C:\Users\user\AvatarProject\results\front_textured_v7_facerig_v8.blend"
OUT=r"C:\Users\user\AvatarProject\results\front_textured_v7_facerig_v8_hair.blend"
LIB=r"C:\Users\user\Downloads\Louis_VII.blend"
NAMES9=["01 | Taper & nape","02 | Crown & overhang","03 | Fringe foundation","04 | Swept violet fringe","05 | Part and fine strands","06 | Diagonal veil","07 | Temple taper","08 | Side blend","09 | Crown ribbons"]
ZC, K, DZ, DY, FY, Y0 = 1.708, 0.66, 0.017, 0.009, 0.64, -0.062
def ss(x,a,b):
    t=np.clip((x-a)/(b-a),0.0,1.0); return t*t*(3.0-2.0*t)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene; arm=bpy.data.objects["track00"]
for o in list(bpy.data.objects):
    if o.type=="CURVES" or o.name.startswith("Scalp"):
        bpy.data.objects.remove(o, do_unlink=True)
with bpy.data.libraries.load(LIB, link=False) as (df, dt):
    dt.objects = NAMES9 + ["Scalp | undercut"]
    dt.materials = [n for n in df.materials if "Amethyst" in n or "Root shadow" in n]
    dt.node_groups = [n for n in df.node_groups if "Inertia" in n]
new=[o for o in dt.objects if o is not None]
print("appended", [(o.name,o.type) for o in new], "mats", [m.name for m in dt.materials if m], "ng", [g.name for g in dt.node_groups if g])
M = Matrix.Translation((0.0, DY, DZ))
for o in new:
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    for c in list(o.users_collection):
        if c != sc.collection: c.objects.unlink(o)
    if o.type == "CURVES":
        a = o.data.attributes["position"]; n = len(a.data)
        buf = np.empty(n*3, np.float32); a.data.foreach_get("vector", buf); P = buf.reshape(-1,3).astype(np.float64)
        x,y,z = P[:,0],P[:,1],P[:,2]
        t = ss(z, ZC-0.025, ZC+0.025)
        z2 = z + (1.0-t)*(1.0-K)*np.maximum(0.0, ZC-z)          # lift/shorten only the hanging part
        w = ss(Y0-y, 0.0, 0.02)
        y2 = y + (FY-1.0)*(y-Y0)*w                               # pull the fringe back toward the forehead
        Q = np.stack([x,y2,z2],1).astype(np.float32)
        a.data.foreach_set("vector", Q.ravel()); o.data.update_tag()
        print("  fit %-24s pts %7d  z %.3f..%.3f -> %.3f..%.3f" % (o.name, n, z.min(), z.max(), z2.min(), z2.max()))
    o.parent = arm; o.parent_type = "BONE"; o.parent_bone = "bone_113"
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_world = M
    o.hide_render = False; o.hide_viewport = False
for o in bpy.data.objects:
    if o.name in ("Hair","HairCap"):
        o.hide_render = True; o.hide_viewport = True
cap = bpy.data.objects.get("Scalp | undercut")
if cap is not None:
    cap.hide_render = True; cap.hide_viewport = True
bpy.context.view_layer.update()
for o in new:
    print("  ", o.name, "world loc", [round(v,4) for v in o.matrix_world.translation], "mods", [(m.name, m.type) for m in o.modifiers])
print("old hair hidden:", [(o.name,o.hide_render,o.hide_viewport) for o in bpy.data.objects if o.name in ("Hair","HairCap","Scalp | undercut")])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT, "%.1f MB"%(os.path.getsize(OUT)/1e6))
